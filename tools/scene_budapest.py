"""Budapest across the Danube. Parliament, Pest quays and the Chain Bridge.

The river has its own axes. u runs downstream, v runs from Buda towards
Pest and v=0 is the outer edge of Parliament's central projection. All
masonry, lamps, little boats and rails share this one coordinate system.

The camera looks east-north-east, about 55 degrees, across Pest to the hills
of Gödöllő and the Mátra. Upstream the river bends away from the viewer
behind Margaret Bridge. The near bank is the Víziváros: a brick church with
glazed tiles, the tram along the quay and a street of steps down to it.
"""
from math import atan2, hypot, radians
from random import Random
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour
from city_districts import District
from hillside import TreeSpan, aim_camera, foliage, key, moments

pitch = 13.5
distance = focus*1.4
sight = radians(pitch)
aim_camera(xyz(0,-distance*cos(sight),.43+distance*sin(sight)),pitch,480)
import backdrop as bd

axis = radians(-35.3)
river = -.789
quay = -3.216
buda = -41.974
# Upstream of this corner the Pest quay turns away from the viewer.
bend = -21.9
town = bd.City('Pest',1896,start=-24.,near=15.,far=105.,level=-.03,top=.391,turn=axis,
               cell=(9.8,8.3),storey=.48,pitch=.4,haze=(.04,.44),paint=75.)


def rotate(x,d,a,u,v):
    return x+u*cos(a)-v*sin(a), d+u*sin(a)+v*cos(a)


def bank(u,v):
    return rotate(-1.476,.179,axis,u,v)


def place(b,label,u,v,z=0,a=0):
    return b.draw(label,*bank(u,v),z,axis+a)


def local(x,d):
    a,b = x+1.476,d-.179
    return a*cos(axis)+b*sin(axis),b*cos(axis)-a*sin(axis)


def seen(u,v,h):
    """Whether something h tall enters the frame, with room for the tabs and the tilt."""
    x,t = town.lens.see(*bank(u,v),h)
    return -25.5 < x < 29. and t < 1.05


def panel(b,vs,m):
    b.add(vs,[tuple(range(len(vs)))],m)


def pane(b,x,y,z,w,h,m):
    panel(b,[(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],m)


def lamp_wash(name,source,target,size,lumens,tone='ffca80'):
    def point(u,v,z):
        return xyz(*bank(u,v),z)
    ob = lamp(name,point(*source),lumens,size,tone,point(*target))
    for frame, phase in moments:
        fraction = dict(night=1.,dawn=.36,day=.013,evening=.16,dusk=.773)[phase]
        key(ob.data,'energy',lumens*fraction,frame)


# Limestone picks up the colour of the low sun. Glazed tile has a much
# darker cut edge, which makes each ridge legible against the next roof.
ashlar = 'Piszke limestone'
carving = 'Limestone relief'
weathered = 'Sóskút stone'
recess = 'Gallery recess'
copper = 'Dark copper'
roof = 'Carpathian tile'
red = 'Dome enamel'
gilt = 'Gilt leaf'
city_bond(surface(ashlar,'f7ecd8',.72,texture=('d7ba99',(7,7,9),.004)),True)
surface(carving,'fff9e6',.64,texture=('e9d3b4',(5.2,5.6,5.7),.004))
city_bond(surface(weathered,'d8bb97',.69,texture=('ae8b6a',(7,7,8),.009)),True)
surface(recess,'48333a',.72)
surface('Tarnished bronze','947651',.49,.48,('493634',(7,9,6),.007))
surface(copper,'3d4752',.43,.42,('212735',(2.4,2.5,3.6),.006))
surface(roof,'ae4334',.68,texture=('67232b',(6.7,7.3,9.1),.006))
surface(red,'cb4934',.42,.19,('8b2933',(11,12,14),.004))
surface('Oxblood edging','631d2c',.57)
surface(gilt,'ffce61',.34,.61,glow=.44)
surface('Pest ruby','d72c47',.62,glow=.17)
surface('Pest ivory','fffcf1',.65,glow=.22)
surface('Pest green','20755a',.66,glow=.124)
surface('Gold glass','fba040',.29,.28,('a63d1d',(29,32,.72),.002),.94)
city_bond(surface('Danube ashlar','ac9886',.7,texture=('786d65',(4.7,4.6,7.3),.011)),True)
surface('Pest paving','c4ae99',.71,texture=('96837d',(4.2,4.2,5.1),.011))
surface('Buda paving','ac998b',.78,texture=('786f6d',(5.3,5.1,5.6),.014))
panes = ('smoke','cool','honey','curtain','cool','Gold glass','smoke','amber')
flag = ('Pest ruby','Pest ivory','Pest green')


def ogive(x,z,w,h):
    """Paired circular arcs meet at an acute crown."""
    r = w*.5
    c = (h*h-r*r)/w
    radius = r+c
    theta = atan2(h,c)
    side = [(radius*cos(theta*i/4)-c,radius*sin(theta*i/4)) for i in range(5)]
    return [(x+t,z+v) for t,v in side]+[(x-t,z+v) for t,v in side[-2::-1]]


def arch_stones(b,x,y,z,w,rise,border,depth,tone=carving):
    """The arch has an intrados as well as a front face, even at a rake."""
    inner = ogive(x,z,w,rise)
    outer = ogive(x,z,w+2*border,rise+border*1.38)
    vs = []
    fs = []
    for p,q in zip(inner,outer):
        k = len(vs)
        vs.extend([(p[0],y,p[1]),(q[0],y,q[1]),
                   (q[0],y+depth,q[1]),(p[0],y+depth,p[1])])
        if k:
            fs.extend((k-4+j,k-4+(j+1)%4,k+(j+1)%4,k+j) for j in range(4))
    fs.extend([(3,2,1,0),tuple(range(len(vs)-4,len(vs)))])
    b.add(vs,fs,tone)


def lancet(b,x,y,z,w,h,m,*,trim=True,pair=False):
    rise = min(.726*w,.51*h)
    spring = z+h-rise
    outline = [(x-w/2,z),(x+w/2,z)]+ogive(x,spring,w,rise)
    panel(b,[(u,y-.007,v) for u,v in outline],recess)
    rim = w*.089
    foot = z+.067*w
    pane_width = .77*w
    inner = [(x-pane_width/2,foot),(x+pane_width/2,foot)]
    inner.extend(ogive(x,spring,pane_width,rise*.844))
    panel(b,[(u,y-.013,v) for u,v in inner],m)
    if trim:
        arch_stones(b,x,y-.059,spring,w,rise,rim,.068)
        for sign in (-1,1):
            b.block(x+sign*(w+rim)*.5,y-.019,(z+spring)/2,rim,.072,spring-z,carving)
        b.block(x,y-.037,z,w*1.313,.094,rim*1.336,weathered)
    if pair:
        b.block(x,y-.027,(foot+spring)/2,.073*w,.059,spring-foot,ashlar)
        for sign in (-1,1):
            if trim:
                arch_stones(b,x+sign*.197*w,y-.042,spring-.052*w,.326*w,
                            .22*w,.063*w,.043,ashlar)
        b.block(x,y-.029,.528*spring+.472*z,.84*w,.059,.055*w,weathered)


def pinnacle(b,x,y,z,h,m=carving,*,detail=True):
    """Short square tabernacles and tapering finials on the parapets."""
    w = .171*h
    frieze(b,x,y,[(z,w,w),(z+.28*h,.894*w,.894*w),(z+.316*h,1.192*w,1.192*w),
                   (z+.356*h,.867*w,.867*w),(z+.901*h,.194*w,.194*w)],m)
    if detail:
        b.vertical(x,y,z+.877*h,z+.937*h,.239*w,m,.283*w,5)
        b.vertical(x,y,z+.933*h,z+h,.193*w,m,.058*w,5)
        b.block(x,y-.469*w,z+.147*h,.456*w,.056*w,.197*h,weathered)


def traceried_peak(b,x,y,z,w,h,*,detail=False):
    polygon(b,[(x-.51*w,z),(x+.51*w,z),(x,z+h)],y,.144,ashlar)
    panel(b,[(x-.334*w,y-.004,z),(x+.334*w,y-.004,z),(x,y-.004,z+h*.736)],weathered)
    for side in (-1,1):
        b.tube((x+.508*w*side,y,z),(x,y,z+h),.049*w,carving,.037*w,4)
    if detail:
        b.tube((x,y,z+h*.25),(x,y-.039,z+h*.25),.138*w,recess,n=8)
        for i in range(4):
            a = i*pi/2
            b.tube((x+.129*w*cos(a),y-.051,z+h*.25+.129*w*sin(a)),
                   (x,y-.051,z+h*.25),.019*w,carving,n=4)
        pinnacle(b,x,y,z+.962*h,h*.49,detail=False)


drum_y = 3.39


def dome():
    group('09  •  Országház • Cupola')
    b = city_parts()
    start = -pi/16
    lathe(b,0,0,[(1.494,1.569),(3.043,1.557),(3.245,1.414),
                 (4.763,1.414),(4.91,1.442),(5.094,1.386)],ashlar,16,start)
    for z,r,h,tone in [(3.242,1.535,.111,weathered),(3.358,1.557,.067,carving),
                       (4.767,1.47,.071,weathered),(4.835,1.514,.059,carving),
                       (5.096,1.527,.081,carving),(5.17,1.467,.057,copper)]:
        lathe(b,0,0,[(z,r),(z+h,r)],tone,16,start)
    # Sixteen enamel facets. The change in curvature from a steep foot
    # to the lantern is visible both in the roof and in its raised ribs.
    cap = [(5.181,1.469),(5.278,1.411),(5.591,1.367),(5.961,1.289),
           (6.316,1.152),(6.6,.973),(6.875,.767),(7.104,.524),(7.286,.288)]
    lathe(b,0,0,cap,red,16,start)
    for j in range(16):
        a = start+j*pi/8
        c,s = cos(a),sin(a)
        for (u,r),(v,t) in zip(cap,cap[1:]):
            b.tube((r*c,r*s,u),(t*c,t*s,v),.031,copper,n=5)
        for z,r,h in [(5.164,1.471,.369),(7.161,.474,.278)]:
            b.vertical(c*r,s*r,z,z+h*.41,.036,copper,.047,6)
            b.vertical(c*r,s*r,z+h*.412,z+h,.044,copper,.008,6)
        b.vertical(1.589*c,1.589*s,3.165,4.731,.083,ashlar,.061,7)
        pinnacle(b,1.589*c,1.589*s,4.604,.719)
    lathe(b,0,0,[(7.199,.409),(7.264,.436),(7.303,.333),(7.348,.357),
                 (7.409,.249),(7.469,.222)],copper,16,start)
    b.vertical(0,0,7.411,7.653,.121,'Gold glass',n=12)
    for j in range(8):
        a = j*pi/4
        b.vertical(.183*cos(a),.183*sin(a),7.414,7.663,.025,copper,n=5)
    lathe(b,0,0,[(7.625,.228),(7.687,.263),(7.739,.162),(7.832,.082),
                 (8.05,.043),(8.177,.021)],copper,8)
    for h,r in [(7.686,.253),(7.834,.096),(8.084,.063),(8.228,.046)]:
        lathe(b,0,0,[(h-.021,r*.81),(h,r),(h+.022,.721*r)],gilt,8)
    b.vertical(0,0,8.157,8.34,.018,copper,.009,6)
    place(b,'Országház • ribbed dome',0,drum_y)
    r = Random(4297)
    for j in range(16):
        a = j*pi/8
        # Every facet has its own recessed light, column and stone gable.
        b = city_parts()
        lancet(b,0,0,3.426,.337,1.231,r.choice(panes),pair=True)
        traceried_peak(b,0,-.086,4.575,.534,.341,detail=j>=7)
        for n in range(4):
            pane(b,(n-1.5)*.129,-.045,4.904,.075,.182,recess)
        place(b,'Országház • clerestory',1.391*cos(a),drum_y+1.391*sin(a),0,a+pi/2)
        a += start
        b = city_parts()
        frieze(b,1.898,0,[(2.193,.346,.197),(3.198,.303,.197),
                         (3.496,.246,.161),(3.811,.169,.141)],ashlar)
        profile = [(1.426,3.587),(1.803,3.163),(1.913,3.559),(1.552,4.542),
                   (1.421,4.768),(1.463,4.417),(1.612,3.827)]
        polygon(b,profile,-.059,.118,ashlar)
        b.tube((1.933,0,3.498),(1.512,0,4.706),.041,carving,n=5)
        pinnacle(b,1.933,0,3.761,1.036)
        place(b,'Országház • flying buttress',0,drum_y,0,a)
    for side in (-1,1):
        lamp_wash('Drum lights',(side*2.692,-.682,5.337),(0,drum_y,4.794),2.341,113.4)
    lamp_wash('Copper roof',(2.453,.013,7.151),(0,drum_y,6.014),1.576,58.1,'ffac63')


def spire(u,v):
    """Flanking towers taper in three stages. Freestanding stone needles
    rise around the slender central octagon."""
    b = city_parts()
    frieze(b,0,0,[(0,.853,.853),(3.34,.853,.853),(3.62,.72,.72)],ashlar)
    lathe(b,0,0,[(3.532,.457),(3.598,.43),(3.729,.356),(4.394,.356),
                 (4.434,.385),(4.64,.283),(5.236,.259)],ashlar,8,pi/8)
    for h,w in [(3.481,.494),(3.581,.469),(4.379,.391),(4.482,.363),(5.184,.288)]:
        lathe(b,0,0,[(h,w),(h+.053,w*1.063),(h+.067,w)],carving,8,pi/8)
    for i in range(8):
        a = (i+.5)*pi/4
        c,s = cos(a),sin(a)
        b.vertical(c*.397,s*.397,3.591,4.513,.057,carving,.043,5)
        pinnacle(b,c*.397,s*.397,4.446,.833)
        b.vertical(c*.252,s*.252,4.617,5.372,.034,carving,.029,5)
        pinnacle(b,c*.252,s*.252,5.209,.601,detail=False)
        b.tube((c*.208,s*.208,5.301),(c*.031,s*.031,6.251),.026,carving,.009,4)
    lathe(b,0,0,[(5.222,.236),(5.377,.2),(6.183,.024)],weathered,8,pi/8)
    for i in range(6):
        z = i*.141+5.359
        w = .209-.027*i
        b.vertical(0,0,z,z+.043,w,carving,w+.021,8)
    b.vertical(0,0,6.129,6.421,.019,'Tarnished bronze',.013,6)
    b.vertical(0,0,6.229,6.329,.044,gilt,.021,6)
    place(b,'Országház • river towers',u,v)
    for i in range(8):
        a = i*pi/4
        b = city_parts()
        lancet(b,0,-.333,3.71,.166,.588,recess,trim=i>=4 or i==0)
        lancet(b,0,-.252,4.62,.132,.504,'Gold glass' if i%3 else 'smoke',trim=False)
        place(b,'Országház • tower lancets',u,v,0,a+pi/2)
    lamp_wash('Pinnacle lights',(u+1.095,v-1.84,3.721),(u,v,4.715),1.03,22.6)


def arcade(b,n,width,y,z,h,r,*,library=False):
    """An open gallery. Each span has its own vault and glazing behind."""
    bay = width/n
    opening = bay*.758
    rise = opening*.688
    spring = z+h-rise-.124
    depth = .428 if library else .32
    b.block(0,y+depth/2,z-.034,width+.089,depth+.142,.097,weathered)
    b.block(0,y+depth/2,z+h,width+.112,depth+.171,.071,carving)
    for i in range(n):
        x = (i+.5)*bay-width/2
        head = list(reversed(ogive(x,spring,opening,rise)))
        polygon(b,head+[(x+bay*.5,z+h),(x-bay*.5,z+h)],y,.231,ashlar)
        arch_stones(b,x,y-.043,spring,opening-.01,rise-.005,.056*bay,.277)
        lancet(b,x,y+depth,z+.075,opening*.927,h-.162,r.choice(panes),trim=False,pair=True)
        if library:
            b.block(x,y-.053,z+.187,bay+.037,.095,.048,carving)
            for k in range(6):
                b.vertical(x+(k-2.5)*.132*bay,y-.047,z,z+.183,.019,carving,n=5)
    for i in range(n+1):
        x = i*bay-width/2
        w = .252*bay
        frieze(b,x,y+.108,[(z,w+.058,.318),(z+.143,w+.058,.318),
                          (z+.191,w,.256),(spring+.015,w,.257),
                          (z+h-.121,w,.233),(z+h,w+.019,.243)],ashlar)
        b.vertical(x,y-.018,z+.135,spring,.054*bay,carving,n=7)
        b.block(x,y+.073,spring,w+.062,.377,.058,carving)
        if library:
            b.vertical(x,y-.062,spring-.05,spring+.06,.11*bay,weathered,.163*bay,6)


def clerestory_crest(b,x,y,z,h):
    """Raised tabernacles at the corners of the reading room."""
    b.block(x,y+.121,.469*h,.274,.345,.938*h,ashlar)
    b.block(x,y+.028,.467*h,.148,.288,.934*h,carving)
    for k in (.172,.463,.791,.938):
        b.block(x,y+.021,k*h,.302,.328,.066,carving)
    pinnacle(b,x,y+.071,z+h-.322,1.491)


def library():
    group('09  •  Országház • Reading room')
    b,r = city_parts(),Random(6152)
    width = 4.107
    # A deep base course and two rows of mullioned windows below the loggia.
    b.block(0,1.638,.723,width,3.104,1.446,ashlar)
    b.block(0,2.096,2.394,width,3.325,1.942,ashlar)
    b.block(0,1.557,3.112,width,3.023,.599,ashlar)
    for z,w,h,tone in [(.052,.027,.137,weathered),(.203,.035,.063,carving),
                       (.655,.089,.081,weathered),(1.334,.128,.068,carving),
                       (1.406,.172,.069,weathered),(2.891,.127,.058,weathered),
                       (3.296,.137,.076,carving),(3.414,.22,.068,carving)]:
        b.block(0,1.417,z,width+w,2.947+w,h,tone)
    for i in range(7):
        x = (i-3)*width/7
        lancet(b,x,.079,.289,.286,.33,r.choice(panes),trim=False)
        lancet(b,x,.079,.717,.279,.58,r.choice(panes),pair=True)
        traceried_peak(b,x,-.093,3.357,.571,.501,detail=True)
        lancet(b,x,.043,2.948,.24,.319,'Gold glass',trim=False)
    arcade(b,7,width,0,1.436,1.421,r,library=True)
    for i in range(8):
        x = (i-3.5)*width/7
        b.vertical(x,.014,.272,1.389,.044,carving,n=6)
        b.vertical(x,-.055,2.477,3.481,.049,carving,n=6)
        pinnacle(b,x,-.039,3.373,.763)
    for side in (-1,1):
        clerestory_crest(b,side*width/2,-.128,0,3.618)
        b.block(1.996*side,1.11,1.889,.173,2.233,2.898,ashlar)
    frieze(b,0,1.716,[(3.448,4.164,3.326),(4.166,2.642,1.547)],roof)
    place(b,'Országház • library loggia',0,0)
    for side in (-1,1):
        b = city_parts()
        for i in range(3):
            x = (i-1)*.61
            for z in (.776,1.584,2.476):
                lancet(b,x,0,z,.262,.654,r.choice(panes),pair=True)
        for i in range(4):
            x = (i-1.5)*.61
            # The tall, layered side buttresses meet the street at an angle.
            frieze(b,x,-.12,[(.015,.192,.591),(.491,.192,.543),
                            (.673,.169,.414),(1.318,.167,.377),
                            (2.116,.137,.144),(3.348,.122,.128)],ashlar)
            b.tube((x,-.324,1.227),(x,-.042,2.619),.062,carving,.04,5)
            pinnacle(b,x,-.12,3.264,.846)
        place(b,'Országház • library returns',side*2.087,1.081,0,side*pi/2)
    for sign in (-1,1):
        lamp_wash('Library lights',(sign*1.121,-1.624,.817),
                  (sign*1.164,0,2.106),1.511,39.7)


def wing(u,v,width,bays,turn=0,*,depth=1.641,detail=True):
    b = city_parts()
    r = Random(round((u+v)*716))
    bay = width/bays
    eave = 2.638
    # Preserve the void behind the low arcades. The upper storey projects
    # over them and ends in a succession of carved stone gables.
    b.block(0,(depth+.329)/2,.521,width,depth-.322,1.042,ashlar)
    b.block(0,depth/2,1.846,width,depth,1.603,ashlar)
    if detail:
        arcade(b,bays,width,0,.073,1.004,r)
    else:
        b.block(0,depth/2,.518,width,depth,1.036,ashlar)
    for z,w,h,tone in [(.05,.063,.117,weathered),(1.132,.077,.047,weathered),
                       (2.059,.054,.034,carving),(2.529,.031,.048,weathered),
                       (2.599,.084,.071,carving)]:
        b.block(0,depth/2,z,width+w,depth+w,h,tone)
    for i in range(bays):
        x = (i+.5)*bay-width/2
        if not detail:
            lancet(b,x,0,.225,.44*bay,.662,r.choice(panes),trim=False)
        lancet(b,x,0,1.247,.457*bay,.724,r.choice(panes),trim=detail,pair=detail)
        lancet(b,x,0,2.117,.354*bay,.348,r.choice(panes),trim=False)
        if detail:
            traceried_peak(b,x,-.086,2.548,bay*.954,.527)
    for i in range(bays+1):
        x = i*bay-width/2
        b.block(x,-.019,1.931,.072,.108,1.704,carving)
        pinnacle(b,x,-.019,2.626,.819,detail=False)
    frieze(b,0,depth/2,[(eave,width+.044,depth+.069),
                       (eave+.771,width-.443,.083)],roof)
    b.block(0,depth/2,eave+.777,width-.365,.082,.067,'Oxblood edging')
    for i in range(bays):
        x = (i+.5)*bay-width/2
        b.tube((x,.072,2.729),(x,depth/2,3.421),.019,'Oxblood edging',n=4)
    place(b,'Országház • riverside gallery' if detail else 'Országház • courts',
          u,v,0,turn)


def roof_turret(b,x,y,z,h):
    """Pointed roof on a white octagonal corner lantern."""
    lathe(b,x,y,[(z,.228),(z+h*.248,.189),(z+h*.296,.196),
                 (z+h*.339,.167)],ashlar,8,pi/8)
    for i in range(6):
        a = (i+.5)*pi/3
        b.vertical(x+.181*cos(a),y+.181*sin(a),z+.078,z+.256*h,.025,recess,n=5)
    lathe(b,x,y,[(z+h*.327,.217),(z+h*.425,.129),(z+h*.852,.029)],copper,8,pi/8)
    b.vertical(x,y,z+h*.806,z+h*.954,.031,gilt,.012,6)
    b.vertical(x,y,z+h*.89,z+h,.034,copper,.004,5)
    for t,w in ((.329,.234),(.464,.14),(.741,.064)):
        b.vertical(x,y,z+h*t,z+h*(t+.021),w,'Tarnished bronze',n=8)


def pavilion(u,v,width,depth,*,chamber):
    """The debating chambers break above the lower roofs of the offices."""
    b = city_parts()
    r = Random(round(u*167))
    eave, rise = (3.466,1.394) if chamber else (2.896,.961)
    height = eave+rise
    b.block(0,0,eave/2,width,depth,eave,ashlar)
    for z,w,h,tone in [(.084,.063,.173,weathered),(.259,.102,.067,carving),
                       (1.117,.117,.074,weathered),(2.196,.099,.086,carving),
                       (eave-.212,.09,.06,weathered),(eave-.098,.182,.081,carving),
                       (eave,.191,.066,weathered)]:
        b.block(0,0,z,width+w,depth+w,h,tone)
    frieze(b,0,0,[(eave+.023,width+.141,depth+.138),
                 (eave+.166,width-.145,depth-.156),
                 (height,width-.919,depth-1.067)],roof)
    b.block(0,0,height,width-.834,depth-.979,.072,copper)
    frieze(b,0,0,[(height+.012,width-.907,depth-1.027),
                  (height+.283,width-1.468,depth-1.652)],roof)
    for side in (-1,1):
        x = side*(width*.5-.721)
        b.block(x,0,height+.291,.056,depth-1.542,.062,copper)
        for sign in (-1,1):
            b.vertical(x,sign*(depth*.5-.808),height+.216,height+.537,
                       .039,copper,.009,5)
        if chamber:
            for j in range(3):
                y = (j-1)*.762
                b.block(x*1.593,y,eave+.723,.458,.339,.431,ashlar)
                b.block(x*1.92,y,eave+.709,.044,.224,.269,r.choice(panes))
                frieze(b,x*1.587,y,[(eave+.907,.526,.43),(eave+1.129,.472,.048)],roof)
    b.block(0,0,height+.271,width-1.439,.05,.072,copper)
    for side in (-1,1):
        for j in range(5):
            x = (j-2)*(width-.98)*.227
            b.tube((x,side*depth*.5,eave+.111),(x,side*(depth-1.017)*.5,height),
                   .017,'Oxblood edging',n=4)
        for end in (-1,1):
            x,y = side*width*.5,end*depth*.5
            b.block(x,y,eave/2,.217,.219,eave,carving)
            for z in (.259,1.117,2.196,eave-.216):
                b.block(x,y,z,.294,.291,.103,weathered)
            roof_turret(b,x,y,eave-.165,2.116 if chamber else 1.571)
    place(b,'Országház • debating chamber' if chamber else 'Országház • office wing',
          u,v+depth/2)
    for side in (0,1):
        span = width if not side else depth
        bays = round(span/.581)
        bay = (span-.181)/bays
        face = city_parts()
        for j in range(bays):
            x = (j+.5-bays*.5)*bay
            lancet(face,x,0,.355,bay*.386,.613,r.choice(panes),trim=False)
            lancet(face,x,0,1.253,bay*.501,.829,r.choice(panes),pair=True)
            lancet(face,x,0,2.289,bay*.454,eave-2.641,r.choice(panes),trim=chamber)
            traceried_peak(face,x,-.092,eave-.124,bay*.968,
                          .503 if chamber else .442,detail=not side)
        for j in range(1,bays):
            x = (j-bays*.5)*bay
            face.block(x,-.047,eave*.49,.074,.134,eave-.143,carving)
            if not side:
                frieze(face,x,-.073,[(.063,.189,.397),(.5,.189,.386),
                         (1.1,.148,.308),(1.813,.134,.193),(2.266,.095,.142)],ashlar)
            pinnacle(face,x,-.054,eave-.204,1.077 if chamber else .792)
        place(face,'Országház • tracery',u+side*width/2,v+abs(side)*depth/2,0,side*pi/2)
    if chamber:
        # Flagpoles stand on the ridge, clear of the stone corner turrets.
        p = city_parts()
        p.vertical(0,0,height,5.699,.016,copper,.011,7)
        p.vertical(0,0,5.68,5.759,.046,gilt,.017,6)
        place(p,'Országház • flagpole',u,v+1.077)
        tricolour('Magyarország',*bank(u,v+1.077),5.653,.892,flag,.024)
    lamp_wash('Limestone floodlights',(u,v-1.541,.237),(u,v,2.316),1.53,
              34.5 if chamber else 24.66)


def parliament():
    library()
    dome()
    for side in (-1,1):
        group('09  •  Országház • Chambers')
        spire(2.364*side,2.737)
        pavilion(6.119*side,.842,2.818,4.37,chamber=True)
        pavilion(10.487*side,.566,2.068,2.716,chamber=False)
        wing(3.345*side,1.394,2.766,5)
        wing(8.483*side,1.456,1.966,4)
        wing(11.466*side,5.227,4.073,7,side*pi/2,detail=side>0)
        pavilion(10.487*side,7.181,2.068,2.716,chamber=False)
        wing(6.79*side,9.731,5.71,9,pi,detail=False)
        wing(2.614*side,9.459,2.769,5,pi,detail=False)
        wing(4.284*side,5.927,4.18,6,detail=False)
        lamp_wash('Arcades and spires',(6.149*side,-3.358,3.188),
                  (6.192*side,1.631,3.193),2.618,128.8,'ffbd68')
    lamp_wash('South gallery',(14.374,2.947,.81),(11.496,4.447,2.471),2.795,95.779)
    b = city_parts()
    b.block(0,7.297,1.478,2.759,5.61,2.956,ashlar)
    frieze(b,0,7.297,[(2.934,2.842,5.691),(3.796,.777,4.407)],roof)
    place(b,'Országház • grand staircase',0,0)


def ground(d):
    """The quays are level. Behind them Pest recedes with the kit's city."""
    return town.base(d)-town.level


def reach(d):
    """The upstream quay on the Pest side, x at depth d."""
    x,near = bank(bend,quay)
    return x-.1414*(d-near)


# The centre of the upstream reach, 12 m wide. It leaves the picture in front of the hills.
course = [(reach(d)-6.06,d) for d in (-4.5,15.,40.,62.,80.)]+[(-50.,95.),(-70.,99.)]


def danube(near,far):
    """The swell of water(), on a grid that follows the frame. Beyond the bend it takes on haze."""
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .042
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .105
    nx,nd = 112,round((far-near)/.3)

    def ease(t):
        t = min(1.,max(0.,t))
        return t*t*(3-2*t)

    def swell(x,d):
        shear = .54*cos(x*.68+d*.33)+.42*sin(.51*x-.43*d)
        gust = .68+.19*sin(.72*x+.6*d)+.13*sin(.33*x-.78*d)
        z = .023*sin(.39*x+1.64*d+shear)+.012*sin(1.17*x-2.36*d+.81*sin(.48*d))
        z += gust*(.011*sin(1.03*x+5.3*d+2*shear)+.005*sin(2.21*x-4.4*d+cos(x*2)+shear))
        # Still at the joint with the far water, so that both edges are level.
        return z*ease(abs(d-far)/3)

    def wave(i,j):
        d = near+(far-near)*j/nd
        # The last tab looks past the near right corner.
        x = (2*i/nx-1)*(town.lens.reach(d)+.08*max(0,-d))
        return xyz(x,d,river+swell(x,d))
    grid_mesh('Inlet',nx,nd,wave,'Fjord')

    far_water = material('Fjord').copy()
    far_water.name = 'Duna • haze'
    bd._fade(far_water,(far,0.,town.far,town.haze[3]),town.sky)

    def level(d):
        return river+(town.base(d)-.76*town.size(d)-river)*ease((d-far)/5)

    def upstream(i,j):
        d = far+(town.paint+.6-far)*j/120
        x = reach(d)-6.06+(i/16-.5)*12.7
        return xyz(x,d,level(d)+.7*swell(x,d))
    grid_mesh('Duna • felső ág',16,120,upstream,far_water)
    way = [p for p in bd._walk(course,.5) if town.paint < p[1] < town.far]

    def past_the_bend(i,j):
        x,d,a,b = way[j]
        o = (i/16-.5)*12.5
        x,d = x+b*o,d-a*o
        return xyz(x,d,level(d)+.7*swell(x,d))
    grid_mesh('Valley • Duna',16,len(way)-1,past_the_bend,far_water)


def river_wall(x,d,length,a,back):
    b = city_parts()
    b.block(0,.229*back,-.612,length,.493,1.142,'Danube ashlar')
    b.block(0,.08*back,-.806,length,.246,.302,'Running rail')
    b.block(0,.138*back,-.011,length,.389,.118,weathered)
    b.draw('Rakpart • river wall',x,d,0,a)


def shore():
    group('11  •  Danube')
    x,d = bank(bend,quay)
    danube(-74.,town.near+.5)

    def pest(j,k):
        v = quay+k*3.24
        # The left edge follows the bend.
        first = bend-.945*k*3.24
        x,d = bank(first+(58.6-first)*j/18,v)
        return xyz(x,d,ground(d))
    grid_mesh('Road bed',18,4,pest,'Pest paving')

    def castle_side(j,k):
        x,d = bank(92.-j*1.6,buda-k*1.75)
        return xyz(x,d,hill(d))
    grid_mesh('Road bed',70,40,castle_side,'Buda paving')
    river_wall(*bank((58.5+bend)/2,quay),58.5-bend,axis,1)
    river_wall(*bank(0,buda),117,axis,-1)
    end = town.near+.6
    river_wall((x+reach(end))/2,(d+end)/2,hypot(reach(end)-x,end-d),atan2(end-d,reach(end)-x),-1)
    b = city_parts()
    for z,w,h,m in ((-.58,.86,1.18,'Danube ashlar'),(.05,.98,.14,weathered),(.2,.5,.2,ashlar),(.32,.58,.06,weathered)):
        b.block(0,0,z,w,w,h,m)
    b.draw('Rakpart • corner',x+.21,d+.1,0,.8)


# The two masonry portals stand in the river. Continuous suspension chains
# run from the anchorage behind one quay to the anchorage behind the other.
bridge = 21.362
portals = (-30.128,-12.861)
bridge_ends = (buda-.518,quay+.58)
verdigris = 'Bridge iron'
granite = 'Bridge bolster'
bulb = 'Festoon lights'
surface(verdigris,'47716a',.52,.37,('213f42',(3,8,4),.005))
surface('Chased edge','74968a',.43,.39,('476566',(5,7,3),.007))
city_bond(surface(granite,'c4b094',.72,texture=('958379',(7,7,9),.008)),True)
surface('Course cap','daceb3',.74,texture=('ab927f',(4,4,4),.007))
surface(bulb,'ffda75',.33,glow=5.72)
surface('Bridge roadway','79787a',.8,texture=('46454b',(8.1,8.2,6.7),.009))


def deck_z(v):
    a,b = bridge_ends
    t = (v-a)/(b-a)
    return .072+1.659*t*(1-t)


def bridge_pylon(v):
    b = city_parts()
    deck = deck_z(v)
    spring = deck+1.575
    # Taper both ends of each cutwater into the river current.
    contours = []
    for z,w,d in [(-1.234,1.941,.857),(-.468,1.863,.796),
                  (-.407,1.894,.848),(-.301,1.843,.784),(.021,1.652,.678)]:
        contours.append([(u*w,y*d,z) for u,y in
                         [(-1,0),(-.939,-.601),(-.81,-1),(.813,-1),
                          (.942,-.591),(1,0),(.947,.571),(.806,1),(-.813,1),(-.942,.574)]])
    rings(b,contours,granite)
    lathe(b,0,0,[(-.014,1.844),(.128,1.846)],'Course cap',12,stretch=.46)
    b.block(0,0,.181,3.166,1.334,.234,weathered)
    b.block(0,0,.334,3.047,1.416,.097,'Course cap')
    radius = .687
    # The passage is open on both sides, including beneath the arch voussoirs.
    for side in (-1,1):
        cx = side*1.053
        w = (abs(cx)-radius)*2
        b.block(cx,0,(spring+.328)/2,w,1.122,spring-.328,granite)
        for j in range(5):
            z = deck+.231+j*.263
            b.block(cx,0,z,w+.026,1.146,.231,weathered if j==1 else 'Course cap')
        b.block(side*1.294,0,(spring+.332)/2,.204,1.192,spring-.282,ashlar)
        for z,h,d,m in [(deck+.142,.148,1.294,weathered),
                        (deck+.25,.093,1.246,'Course cap'),
                        (spring-.104,.1,1.261,weathered),
                        (spring-.037,.058,1.34,carving)]:
            b.block(cx,0,z,w+.164,d,h,m)
    head = [(.687*cos(i*pi/20),spring+.852*sin(i*pi/20)) for i in range(20,-1,-1)]
    polygon(b,[(-1.409,spring),*head,(1.409,spring),(1.409,spring+1.175),
               (-1.409,spring+1.175)],-.561,1.122,granite)
    for i in range(17):
        a = i*pi/17
        archivolt(b,0,-.599,spring,.693,.854,.153,1.198,
                  'Course cap' if i%2 else ashlar,2,a+.006,a+pi/17-.006)
    for z,w,d,h,m in [(.988,2.901,1.181,.074,'Course cap'),
                      (1.065,3.018,1.292,.084,ashlar),
                      (1.145,3.163,1.428,.095,'Course cap'),
                      (1.242,3.218,1.522,.103,carving),
                      (1.304,2.889,1.261,.077,weathered),
                      (1.492,2.679,1.189,.338,'Course cap'),
                      (1.681,2.759,1.283,.072,carving),
                      (1.743,2.884,1.372,.058,ashlar)]:
        b.block(0,0,spring+z,w,d,h,m)
    for i in range(-9,10):
        for face in (-1,1):
            b.block(i*.154,face*.685,spring+1.099,.084,.111,.147,carving)
    for sign in (-1,1):
        b.block(sign*1.305,0,spring+.491,.207,1.226,.991,'Course cap')
        for j in range(8):
            b.block(sign*1.37,j*.138-.483,spring+1.097,.143,.079,.148,carving)
        # Paired relief shields by the keystone.
        cx = sign*.874
        polygon(b,[(cx-.147,spring+.864),(cx-.179,spring+.606),
                   (cx,spring+.472),(cx+.179,spring+.606),
                   (cx+.147,spring+.864)],-.623,.069,ashlar)
        polygon(b,[(cx-.123,spring+.806),(cx-.119,spring+.621),
                   (cx,spring+.543),(cx+.126,spring+.621),
                   (cx+.114,spring+.806)],-.636,.071,'Tarnished bronze')
        b.tube((cx,-.647,spring+.594),(cx,-.647,spring+.813),.019,gilt,n=5)
        b.block(cx,-.647,spring+.717,.158,.026,.034,gilt)
        for face in (-1,1):
            b.block(sign*.886,face*.6,spring+1.432,.254,.075,.187,verdigris)
    place(b,'Lánchíd • stone portal',bridge,v)
    for side in (-1,1):
        lamp_wash('Bridge floodlights',(bridge+side*1.176,v-1.283,.828),
                  (bridge+side*.913,v-.566,2.117),1.266,18.27)
    lamp('Light below the arch',xyz(*bank(bridge,v),spring+.409),4.168,.414,'ffbf73')


def girder(b,x,v0,v1,z,w,h,tone):
    rows = []
    for v in (v0,v1):
        rows.append([(x+.5*w*i,v,deck_z(v)+z+.5*h*j)
                     for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]])
    rings(b,rows,tone)


def span(a,b,sections):
    part = city_parts()
    step = (b-a)/sections
    for j in range(sections):
        p = a+j*step
        q = p+step
        girder(part,0,p,q,-.116,2.416,.194,verdigris)
        girder(part,0,p,q,-.002,1.44,.039,'Bridge roadway')
        for side in (-1,1):
            x = 1.256*side
            girder(part,side*.988,p,q,.033,.561,.081,'Buda paving')
            girder(part,x,p,q,-.203,.064,.051,'Chased edge')
            girder(part,x,p,q,.047,.068,.06,verdigris)
            for r,t in ((p,q),(q,p)):
                part.tube((x,r,deck_z(r)-.197),(x,t,deck_z(t)+.029),.021,verdigris,n=4)
            if min(abs((p+q)/2-v) for v in portals)>1.394:
                girder(part,x,p,q,.131,.036,.027,verdigris)
                girder(part,x,p,q,.259,.046,.032,'Chased edge')
                part.block(x,p,deck_z(p)+.146,.039,.038,.227,verdigris)
                for k in (1,2,3):
                    y = p+k*(q-p)/4
                    part.block(x,y,deck_z(y)+.195,.016,.016,.126,verdigris)
            part.block(side*.761,p,deck_z(p)+.072,.109,.162,.116,verdigris)
    place(part,'Lánchíd • suspended deck',bridge,0)


def suspension(a,b,left,right,sections):
    p = city_parts()
    # The suspenders have individual heights, terminating on both forged
    # chains. The side spans continue into low granite anchorages.
    def height(t):
        h0 = deck_z(a)+(2.991 if left else .157)
        h1 = deck_z(b)+(2.991 if right else .157)
        bow = 2.238 if left and right else .729
        return h0*(1-t)+h1*t-4*bow*t*(1-t)
    for side in (-1,1):
        x = side*.801
        for i in range(sections):
            t,w = i/sections,(i+1)/sections
            v,u = a*(1-t)+b*t,a*(1-w)+b*w
            z,h = height(t),height(w)
            p.tube((x,v,z),(x,u,h),.073,verdigris,n=4)
            p.tube((x,v,z+.133),(x,u,h+.133),.053,'Chased edge',n=4)
            p.block(x,v,z+.061,.126,.117,.231,verdigris)
            p.tube((x-.093,v,z),(x+.093,v,z),.041,'Tarnished bronze',n=6)
            p.vertical(x,v,deck_z(v)+.093,z,.018,verdigris,n=5)
            p.vertical(x,v,z+.157,z+.226,.036,bulb,.024,6)
            if left and right:
                p.vertical(x,(v+u)*.5,(z+h)*.5+.163,(z+h)*.5+.224,.03,bulb,.023,6)
    place(p,'Lánchíd • chains and suspenders',bridge,0)


def footway(v):
    b = city_parts()
    for side in (-1,1):
        # The path leaves the main deck to pass around each pylon.
        bends = [(-1.722,1.265),(-1.44,1.273),(-.746,1.925),(.746,1.925),
                 (1.44,1.273),(1.722,1.265)]
        for (r,x0),(t,x1) in zip(bends,bends[1:]):
            rows = []
            for u,x in ((r,x0),(t,x1)):
                rows.append([(side*(x-i),v+u,deck_z(v+u)+j)
                            for i,j in [(0,-.079),(.502,-.079),(.502,.077),(0,.077)]])
            rings(b,rows if side>0 else rows[::-1],'Course cap')
            rail_a = (side*x0,v+r,deck_z(v+r)+.261)
            rail_b = (side*x1,v+t,deck_z(v+t)+.261)
            b.tube(rail_a,rail_b,.026,verdigris,n=5)
            b.tube((side*x0,v+r,deck_z(v+r)+.074),rail_a,.021,verdigris,n=5)
            for i in range(1,6):
                top = Vector(rail_a).lerp(Vector(rail_b),i/6)
                b.tube(top-up*.192,top,.009,verdigris,n=4)
    place(b,'Lánchíd • footways',bridge,0)


def chain_bridge():
    group('13  •  Széchenyi lánchíd')
    left,right = portals
    for v in portals:
        bridge_pylon(v)
        footway(v)
    for a,b,n in [(bridge_ends[0],left,23),(left,right,34),(right,bridge_ends[1],21)]:
        span(a,b,n)
        suspension(a,b,a in portals,b in portals,n)


surface('Ganz yellow','ffb307',.57,.095,('ee8101',(12,9,8),.002),.224)
surface('Coach stripe','bb3e23',.57)
surface('Coach light','555464',.32,.27,('2b303a',(14,3,1.2),.003))
coach = material('Coach light').node_tree.nodes['Principled BSDF']
coach.inputs['Emission Color'].default_value = (1.,.511,.172,1.)
for frame, phase in moments:
    amount = dict(night=1.73,dawn=.377,day=.012,evening=.061,dusk=.821)[phase]
    key(coach.inputs['Emission Strength'],'default_value',amount,frame)
surface('Running rail','776d67',.35,.57)
surface('Concrete sleeper','a08977',.67,texture=('77685f',(9,7,8),.007))
surface('Lamp glass','ffe19d',.26,glow=7.516)
surface('Cast iron','3a3b39',.41,.29,('23212a',(2,2,4),.003))
tram_x = 4.996
track = -2.134
car_scale = (1.146,1.037,1.191)
wire_z = .893*car_scale[2]


def tram_body(u,turn,v=track,k=1.):
    b = city_parts()
    yellow = 'Ganz yellow'
    # The chamfered front carries a dark route board, the rear vestibule
    # meets the other car at a short concertina gangway.
    def shell(z0,z1,w,reach,tone):
        shape = [(-.888,-w),(reach-.119,-w),(reach,-.696*w),
                 (reach,.696*w),(reach-.119,w),(-.888,w)]
        rings(b,[[(x,y,z) for x,y in shape] for z in (z0,z1)],tone)
    b.block(0,0,.126,1.774,.318,.127,'Cast iron')
    shell(.129,.284,.208,.975,yellow)
    shell(.284,.308,.211,.979,'Coach stripe')
    shell(.308,.521,.209,.976,'joinery')
    shell(.521,.558,.214,.967,'Running rail')
    for sign in (-1,1):
        y = sign*.211
        for i,w in enumerate((.137,.173,.178,.179,.178,.173,.161,.108)):
            x = (i-3.5)*.219
            if i in (1,6):
                b.block(x,y,.322,.201,.031,.378,'Cast iron')
                for side in (-1,1):
                    b.block(x+side*.049,y*1.086,.32,.081,.019,.36,yellow)
                    b.block(x+side*.049,y*1.147,.389,.053,.008,.157,'cool')
            else:
                b.block(x,y,.414,w,.016,.159,'cool' if i in (3,7) else 'Coach light')
                b.block(x,y*1.058,.447,w,.009,.009,'iron')
        b.block(.979,.068*sign,.418,.014,.121,.176,'cool')
        b.block(.981,.089*sign,.224,.019,.042,.041,'opal')
        b.block(.972,.211*sign,.417,.057,.021,.049,'Cast iron')
        b.tube((.872,y,.484),(.979,.211*sign,.431),.009,'Cast iron',n=4)
        for x in (-.671,-.437,.421,.655):
            b.tube((x,sign*.116,.09),(x,sign*.167,.09),.074,'Cast iron',n=10)
            b.tube((x,sign*.164,.09),(x,sign*.179,.09),.039,'Running rail',n=8)
    b.block(.96,0,.138,.081,.32,.061,'Cast iron')
    b.block(.995,0,.243,.02,.123,.063,'opal')
    b.block(.929,0,.525,.118,.23,.069,'Cast iron')
    b.block(.991,0,.525,.008,.117,.031,'honey')
    for x in (-.759,.119,.516):
        b.block(x,0,.579,.219,.242,.072,'stone')
        for k in (-1,0,1):
            b.block(x+.057*k,0,.616,.021,.223,.011,'Running rail')
    place(b,'Villamos • yellow carriage',u,v,.022,turn).scale = [k*t for t in car_scale]


def tram(u=tram_x,v=track,k=1.):
    group('10  •  Villamos')
    tram_body(u+.951*car_scale[0]*k,0,v,k)
    tram_body(u-.951*car_scale[0]*k,pi,v,k)
    b = city_parts()
    for j in range(5):
        b.block((j-2)*.029,0,.336,.033,.371+.027*(j%2),.354,'Cast iron')
    for side in (-1,1):
        y = side*.086
        start = (.562,y,.556)
        elbow = (.866,y,.737)
        top = (.587,y,.882)
        b.tube(start,elbow,.016,'Cast iron',n=5)
        b.tube(elbow,top,.016,'Cast iron',n=5)
    b.block(.591,0,.881,.046,.41,.021,'Cast iron')
    place(b,'Villamos • gangway and pantograph',u,v).scale = [k*t for t in car_scale]
    lamp('Tram headlights',xyz(*bank(u+2.043*car_scale[0]*k,v),.271*k),.951*k*k,.146,'ffc571')


def tramway():
    group('10  •  Pesti alsó rakpart')
    for a,end in [(bend+.7,bridge-1.365),(bridge+1.365,47.)]:
        width = end-a
        b = city_parts()
        b.block(0,.246,.007,width,1.032,.019,'Concrete sleeper')
        for line in (0,.493):
            for sign in (-1,1):
                b.block(0,line+sign*.121,.026,width,.023,.029,'Running rail')
        for sign in (-1,1):
            b.block(0,.238+.575*sign,.019,width,.069,.041,'Course cap')
        place(b,'Villamos • double track',(a+end)/2,track)
    b = city_parts()
    b.block(bridge,track+.246,.009,2.73,1.056,.024,'Buda paving')
    for sign in (-1,1):
        b.block(bridge,track+.121*sign,.027,2.73,.019,.017,'Running rail')
        b.block(bridge,track+.493+.121*sign,.027,2.73,.019,.017,'Running rail')
    for line in (0,.493):
        b.tube((bend+.9,track+line,wire_z),(47.,track+line,wire_z),.008,'Cast iron',n=4)
    for i in range(-4,11):
        u = 2.479+4.978*i
        if abs(u-bridge)<1.619:
            continue
        v = track+.953
        b.vertical(u,v,.007,.081,.077,'Cast iron',.06,7)
        b.vertical(u,v,.077,1.149,.031,'Cast iron',.021,6)
        b.tube((u,v,wire_z+.016),(u,track-.16,wire_z+.016),.021,'Cast iron',n=4)
        b.tube((u,v,1.146),(u,track-.117,wire_z+.016),.012,'Cast iron',n=4)
        b.vertical(u,v,1.132,1.191,.044,gilt,.017,5)
    place(b,'Villamos • overhead line',0,0)
    tram()


def standard(u,v,z,h,*,double=False,power=.96,turn=0):
    if not seen(u,v,z+h):
        return
    b = city_parts()
    m = 'Cast iron'
    lathe(b,0,0,[(0,.079),(.043,.071),(.078,.053),(.237,.042),(.261,.053),
                 (.293,.028),(.601,.018),(.631,.03),(.692,.019)],m,8)
    b.vertical(0,0,.643,.667,.031,gilt,n=6)
    if double:
        b.vertical(0,0,.684,.83,.021,m,.011,6)
        b.vertical(0,0,.822,.866,.033,gilt,.007,5)
        for side in (-1,1):
            b.tube((0,0,.625),(side*.157,0,.727),.012,m,n=5)
            b.tube((side*.156,0,.722),(side*.156,0,.784),.019,m,n=5)
            b.tube((0,0,.71),(side*.156,0,.766),.016,m,n=5)
    else:
        b.vertical(0,0,.691,.761,.028,m,.019,5)
    for x in (-.157,.157) if double else (0,):
        b.vertical(x,0,.748,.789,.029,m,.068,6)
        b.vertical(x,0,.789,.899,.057,'Lamp glass',.084,6)
        for j in range(6):
            a = j*pi/3
            b.tube((x+.058*cos(a),.058*sin(a),.779),(x+.089*cos(a),.089*sin(a),.903),
                   .006,m,n=4)
        lathe(b,x,0,[(.894,.099),(.923,.094),(.956,.041),(.997,.019)],m,6)
        b.vertical(x,0,.972,1.03,.023,gilt,.004,5)
    place(b,'Rakpart • gas lamps',u,v,z,turn).scale = (h,)*3
    if power:
        lamp('A pool of gold',xyz(*bank(u,v),z+.843*h),power*h*h*(4.8 if double else 3.1),
             h*.182,'ffbd6d')


def rail(a,b,v,m):
    q = city_parts()
    width = b-a
    n = round(width/.849)
    for i in range(n+1):
        x = a+i*width/n
        q.vertical(x,v,.022,.208,.021,m,n=5)
        q.vertical(x,v,.193,.236,.032,'Tarnished bronze',.024,5)
        if i<n:
            for j in range(1,5):
                p = x+j*width/(5*n)
                q.block(p,v,.131,.013,.014,.141,m)
    for z in (.187,.082):
        q.block((a+b)/2,v,z,width,.027,.021,m)
    place(q,'Pesti rakpart • iron rail',0,0)


def stairs(u):
    b = city_parts()
    for i in range(12):
        top = .017-.066*i
        b.block(0,-.061-i*.116,(top-.94)*.5,1.661-.01*(i%2),.152,top+.94,'Course cap')
    for sign in (-1,1):
        b.tube((sign*.858,-.044,.054),(sign*.858,-1.427,-.723),
               .081,weathered,n=4)
        for v in (-.07,-.976):
            z = v*.576
            b.vertical(sign*.739,v,z,z+.206,.021,'Cast iron',n=5)
        b.tube((sign*.739,-.07,.176),(sign*.739,-.976,-.346),.022,'Cast iron',n=5)
    place(b,'Pesti rakpart • landing steps',u,quay)


def embankment():
    group('10  •  Danube promenade')
    p = city_parts()
    for u in (-9.76,12.488):
        stairs(u)
    for a,b in [(bend+.3,-10.66),(-8.86,11.588),
                (13.388,bridge-1.468),(bridge+1.468,39.413)]:
        rail(a,b,quay+.096,'Cast iron')
    for i in range(-21,44):
        if abs(i-bridge)<1.48:
            continue
        u = i+.18*sin(2.721*i)
        p.block(u,quay-.016,-.494,.103,.131,.951,'Danube ashlar')
        for v in (-.048,.008):
            p.block(u,quay+v,-.138,.126,.076,.056,weathered)
    for j in range(-6,10):
        x = 1.742+j*3.733
        if abs(x-bridge)>1.533 and not 3.041<x<7.3:
            x += {-7:-.582,-3:-1.328,3:.611}.get(j,0)
            standard(x,quay+.326,.02,.839,power=.87)
    for side in (-1,1):
        for j,k in enumerate((1,4,9,13,17,21,25,29,34,37)):
            v = bridge_ends[0]+k*1.023
            if min(abs(v-t) for t in portals)>.841:
                # Lanterns on the two sides take turns to light the deck.
                standard(bridge+side*1.211,v,deck_z(v)+.072,
                         .769,turn=pi/2,power=1.62*((j+(side>0))%2))
    for v,sign in [(bridge_ends[0],-1),(bridge_ends[1],1)]:
        rings(p,[[(bridge+x,v+sign*y,h+z) for x,z in
                  [(-1.271,-.168),(-1.271,0),(1.271,0),(1.271,-.168)]]
                 for y,h in ((0,.083),(.291,.021))],'Bridge roadway')
        for side in (-1,1):
            p.block(bridge+side*.812,v,.117,.277,.348,.159,granite)
            p.block(bridge+side*.812,v,.21,.304,.369,.069,'Course cap')
            standard(bridge+side*1.287,v-.201*sign,.096,1.253,double=True,turn=pi/2)
    place(p,'Rakpart • bollards and anchorages',0,0)


town_walls = ('ochre','cream','rose','d4bba3','cf966d','bca47d','c4c7b7',
              'ebc58a','e6c099','f1dfbd','ead7af','e4a775','b6a9a7')
town_roofs = ('tile','slate','redtile','97716a','8a5446','a54236','937475','a4775c')


def pest_house(u,v,width,depth,h,style):
    b = city_parts()
    r = Random(round(552*u))
    wall = r.choice(town_walls)
    tiles = r.choice(town_roofs)
    bays = max(4,round(width/.487))
    dx = width/bays
    floor = h/4
    b.block(0,0,h/2,width,depth,h,wall)
    for z,m,w,dz in [(.036,weathered,.034,.069),(floor,ashlar,.08,.073),
                     (h*.748,'joinery',.04,.032),(h-.061,weathered,.11,.081),
                     (h,carving,.183,.043)]:
        b.block(0,0,z,width+w,depth+w,dz,m)
    front = -depth*.5
    for i in range(bays):
        x = (i+.5)*dx-width/2
        arch(b,x,front-.014,.044,dx*.624,floor*.767,dx*.23,r.choice(panes),6)
        archivolt(b,x,front-.034,.044+floor*.767-dx*.23,
                  dx*.312,dx*.23,.029,.071,ashlar,6)
        for j in range(1,4):
            z = floor*(j+.195)
            w = dx*(.44 if j<3 else .36)
            pane(b,x,front-.008,z-.019,w+.039,.665*floor,ashlar)
            pane(b,x,front-.017,z,w,.56*floor,r.choice(panes))
            b.block(x,front-.026,z+.259*floor,.014,.027,.517*floor,'joinery')
            b.block(x,front-.022,z,w+.072,.057,.026,'Course cap')
            if j==1:
                polygon(b,[(x-w*.659,z+.59*floor),(x+w*.659,z+.59*floor),
                           (x,z+.821*floor)],front-.05,.056,ashlar)
        if i==0 or i==bays-1 or style==2 and i%2:
            b.block(x,front-.096,floor+.061,dx*.851,.224,.067,ashlar)
            b.block(x,front-.186,floor+.236,dx*.818,.024,.021,'Cast iron')
            for k in range(5):
                b.block(x+(k-2)*dx*.182,front-.186,floor+.166,.012,.016,.151,'Cast iron')
    for side in (-1,1):
        b.block(side*(width/2-.056),front-.031,h*.51,.089,.068,h*.941,ashlar)
        for i in range(4):
            y = (i-1.5)*depth*.247
            for j in range(4):
                b.block(side*width*.5,y,(j+.522)*floor,.019,.166,.542*floor,r.choice(panes))
    rise = (.593,.765,.469)[style]
    frieze(b,0,0,[(h+.021,width+.147,depth+.139),
                 (h+rise*.675,width-.087,depth*.577),
                 (h+rise,width-.546,.14)],tiles)
    b.block(0,0,h+rise,width-.457,.156,.073,copper)
    for i in range(bays-1):
        x = (i+.975)*dx-width/2
        y = -.411*depth
        b.block(x,y,h+.19,.226,.321,.236,ashlar)
        b.block(x,y-.163,h+.19,.166,.036,.171,r.choice(panes))
        frieze(b,x,y,[(h+.307,.283,.378),(h+.434,.079,.232)],'slate')
    if style==1:
        # Octagonal roof of a corner salon.
        x = .326*width
        lathe(b,x,front+.317,[(h-.184,.403),(h+.427,.374),(h+.489,.413)],
              ashlar,8,pi/8)
        lathe(b,x,front+.317,[(h+.487,.458),(h+.771,.336),(h+1.03,.108),
                            (h+1.216,.019)],'copper',8,pi/8)
        for k in range(8):
            a = k*pi/4
            b.vertical(x+.349*cos(a),front+.317+.349*sin(a),h+.094,h+.337,
                       .064,'cool' if k%2 else 'honey',n=5)
    place(b,'Lipótváros • mansion blocks',u,v,ground(bank(u,v)[1]))


def river_blocks():
    group('11  •  Lipótváros')
    r = Random(1134)
    for side in (-1,1):
        edge = 12.831
        for i in range(6 if side>0 else 3):
            if side>0 and i==3:
                edge += 3.535
            if i<3:
                w = ((2.293,2.405,1.991) if side>0 else (2.758,2.961,2.695))[i]
            else:
                w = r.uniform(2.476,3.493)
            u = side*(edge+w/2)
            dep = r.uniform(1.814,2.416)
            v = r.uniform(1.716,2.237)
            h = r.uniform(1.924,2.503)
            pest_house(u,v,w,dep,h,(1,2,0,2,1,0)[i])
            edge += w+r.uniform(.079,.194)


def basilica():
    """St Stephen's dome and its two square bell towers."""
    b = city_parts()
    m = 'eed6ae'
    roof_m = '5a6970'
    b.block(0,0,1.061,2.342,4.67,2.122,m)
    b.block(0,0,1.068,3.233,1.221,2.136,m)
    for z,h,t in ((.273,.157,weathered),(1.772,.076,ashlar),(2.149,.127,ashlar)):
        b.block(0,0,z,2.391,4.717,h,t)
    frieze(b,0,0,[(2.209,2.501,4.741),(2.973,.137,3.629)],roof_m)
    frieze(b,0,0,[(2.155,3.268,1.303),(2.621,3.178,.037)],roof_m)
    b.block(0,-2.237,1.986,3.186,.697,.387,m)
    for i in range(6):
        u = (i-2.5)*.298
        b.vertical(u,-2.571,.086,1.843,.069,carving,.051,7)
        b.vertical(u,-2.571,1.652,1.817,.081,ashlar,.112,7)
    polygon(b,[(-1.087,1.973),(1.087,1.973),(0,2.581)],-2.614,.421,ashlar)
    polygon(b,[(-.826,2.064),(.826,2.064),(0,2.497)],-2.632,.024,weathered)
    for side in (-1,1):
        for i in range(6):
            b.block(side*1.168,(i-2.5)*.583,1.358,.053,.186,.419,'cool')

    def cross(u,v,z,h):
        b.vertical(u,v,z,z+h,h*.038,gilt,n=5)
        b.tube((u-.252*h,v,z+.667*h),(u+.252*h,v,z+.667*h),h*.039,gilt,n=5)

    def bell(u,v,z,h,w):
        for j in range(8):
            a = j*pi/4
            b.vertical(u+w*cos(a),v+w*sin(a),z,z+h,.139*w,ashlar,n=5)
        b.vertical(u,v,z,z+h,.71*w,'honey',n=8)
        lathe(b,u,v,[(z+h,w*1.296),(z+h+.178*w,w*1.266),
                    (z+h+.767*w,w*.781),(z+h+1.177*w,.023)],roof_m,8)

    for side in (-1,1):
        u,v = side*1.243,-2.141
        b.block(u,v,1.523,.701,.762,3.046,m)
        for z,w in ((1.748,.761),(2.106,.842),(2.972,.738),(3.091,.814)):
            b.block(u,v,z,w,w,.089,ashlar)
        for end in (-1,1):
            b.block(u+.291*end,v-.377,1.728,.069,.119,2.436,ashlar)
        for i in range(2):
            arch(b,u+i*.161-.081,v-.388,2.21,.125,.407,.087,'smoke',6)
        b.tube((u,v-.383,2.819),(u,v-.421,2.819),.099,'Gold glass',n=12)
        bell(u,v,3.101,.549,.243)
        lathe(b,u,v,[(3.929,.078),(4.041,.124),(4.168,.019)],roof_m,8)
        cross(u,v,4.133,.26)
    lathe(b,0,0,[(2.122,1.106),(2.655,1.112),(2.831,.841),
                 (3.534,.841),(3.655,.941)],m,24)
    for i in range(16):
        t = i*pi/8
        b.vertical(.848*cos(t),.848*sin(t),2.791,3.596,.061,ashlar,n=6)
        b.vertical(.783*cos(t+.196),.783*sin(t+.196),2.864,3.388,.112,
                   'honey' if i%3==1 else 'smoke',n=6)
    dome_cap = [(3.611,.984),(3.685,.987),(3.814,.896),(4.122,.814),
                (4.423,.633),(4.623,.414),(4.717,.249)]
    lathe(b,0,0,dome_cap,roof_m,24)
    for i in range(12):
        t = i*pi/6
        for (z,r),(h,w) in zip(dome_cap,dome_cap[1:]):
            b.tube((r*cos(t),r*sin(t),z),(w*cos(t),w*sin(t),h),.021,'copper',n=4)
    bell(0,0,4.694,.358,.141)
    cross(0,0,5.191,.431)
    return b


def station():
    """Nyugati, the iron hall of the Eiffel company between two brick towers."""
    b = bd.hall(2.5,4.,1.75,wall='d8b48c',roof='6d7b84')
    for side in (-1,1):
        b.block(side*1.72,-1.35,.62,.98,1.3,1.24,'d2a079')
        b.block(side*1.72,-1.35,1.26,1.08,1.4,.07,'ece0c6')
        frieze(b,side*1.72,-1.35,[(1.29,.94,1.26),(1.78,.3,.34)],'66727a')
        for i in (-1,0,1):
            pane(b,side*1.72+i*.27,-2.01,.7,.15,.34,'honey')
            pane(b,side*1.72+i*.27,-2.01,.14,.17,.38,'smoke')
    return b


def heroes():
    """The Millennium column with its two colonnades."""
    b = bd.column(1.95)
    for side in (-1,1):
        for i in range(6):
            a = .35+i*.2
            b.vertical(side*(.34+1.7*sin(a)),.95-1.1*cos(a),0,.62,.05,'stone',n=5)
        b.tube((side*.92,-.08,.67),(side*1.93,.72,.67),.075,'ece4d4',n=4)
    return b


def horizon():
    """Pest by true bearing from the Buda side. Angyalföld and Újpest lie on the left, the City Park
    straight ahead, Zugló and the stadiums on the right. The river leaves on the far left. The MOL
    tower stands to the south, beside the viewer, and stays out of the picture."""
    group('12  •  Pest to the Mátra')

    def along(u,d):
        return u/town.lens.scale(d,town.base(d)),d

    def skyline(u,d,parts,turn=.35*axis,**look):
        town.put(parts,*along(u,d),turn,**look)

    # Parliament with Kossuth tér, and the square at the head of the Chain Bridge.
    town.reserve(*bank(0,5.6),26.9,14.6,axis)
    town.reserve(*bank(bridge,6.6),4.8,5.6,axis)
    # Only water between the quays, and only trees on Margaret Island.
    town.river(course,12.,drop=1.)
    for x,d,a,b in bd._walk(course,3.)[2:-2]:
        town.reserve(x,d,11.3,3.6,atan2(-a,b))
    island = reach(37.)-5.5,37.
    town.island(*island,4.7,31.,.14,trees=0)
    r = Random(1838)
    for _ in range(78):
        a,q = r.uniform(0,2*pi),sqrt(r.random())*.86
        x,d = rotate(*island,.14,2.35*q*cos(a),15.5*q*sin(a))
        if hypot(x-reach(33.)+5.6,d-33.) > .7:
            town.trees.append((x,d,town.base(d)+.05,.48*town.size(d)*r.uniform(.8,1.35)))
    town.put(bd.tower(2.7,.5,wall='e8dcc2',head='tent',cap='8f4d3c',sides=8,top=1.25,clock=False),
             reach(33.)-5.6,33.,name='Margitszigeti víztorony',flood=.4)
    x,d = reach(19.)+.5,19.
    bd.put(bd.bridge(25.,1.05,'stone',width=1.5,stone='dcc899',spans=5),'Margit híd',
           x-12.5*cos(.14),d-12.5*sin(.14),river,.14,haze=.07,flood=.35)
    # The quay of Óbuda under the last arches. It comes into view when the picture tilts.
    b = city_parts()
    stone,paving = (bd._matter(t,town.haze,town.sky) for t in ('9f9282','a59a90'))
    edge = [(d,-town.lens.reach(d)-2,reach(d)-12.1,town.base(d)-.04) for d in (15.2,17.,19.,21.5,24.)]
    d,w,x,z = edge[0]
    b.face([(w,d,-1.2),(x,d,-1.2),(x,d,z),(w,d,z)],stone)
    for (d,w,x,z),(D,W,X,Z) in zip(edge,edge[1:]):
        b.face([(x,d,z-1.2),(X,D,Z-1.2),(X,D,Z),(x,d,z)],stone)
        b.face([(w,d,z),(x,d,z),(X,D,Z),(W,D,Z)],paving)
    b.draw('Óbudai rakpart',0,0,0)
    town.trees.extend((reach(15.7)-12.1-o,15.7,town.base(15.7)-.04,.42) for o in (.8,2.9,5.2,7.4))
    x,d = reach(84.)-5.4,84.
    bd.put(bd.bridge(10.,2.3,'stayed',tone='e8e5de',deck=.2),'Megyeri híd',
           x,d,town.base(d)-.76*town.size(d),.12,haze=town.air(d),paint=True)

    # Andrássy út runs along the line of sight to Heroes' Square.
    town.avenue([along(4.6,d) for d in (19.,34.,52.,71.)],1.9)
    skyline(4.6,73.2,heroes(),name='Hősök tere',flood=.5)
    park = along(4.6,85.)
    skyline(2.5,83.,bd.domed(1.75,2.2,wall='f0c869',cap='6f9a86',turrets=2,wings=1.9,portico=False),
            name='Széchenyi fürdő',flood=.4)
    skyline(6.5,81.,bd.castle(1.9,2.3,wall='d9c3a0',roof='a4543c'),.3,name='Vajdahunyad vára',flood=.35)

    town.reserve(*along(7.3,22.5),4.2,7.,axis)
    skyline(7.3,27.5,basilica(),axis+.271,name='Szent István-bazilika',flood=.55,scale=.94)
    town.reserve(*along(2.3,30.5),3.2,8.,.35*axis)
    skyline(2.3,36.5,station(),name='Nyugati pályaudvar',flood=.45)
    town.reserve(*along(-6.8,34.),3.6,7.,.35*axis)
    skyline(-6.8,40.,bd.church(4.,2,wall='e3d2ae',trim='f4ead4',roof='9a4f3c',cap='8f4a3a',head='pyramid',slim=1.05),
            -.5,name='Lehel téri templom',flood=.5)
    town.reserve(*along(15.1,12.5),3.6,5.,axis)
    skyline(15.1,17.5,bd.church(4.3,2,wall='c98d62',trim='ead2a0',roof='8a5a48',cap='3f4650',head='onion',slim=1.1),
            -.45,name='Dohány utcai zsinagóga',flood=.5)
    town.reserve(*along(17.4,37.),2.6,7.,.35*axis)
    skyline(17.4,43.,bd.hall(2.5,3.8,2.1,wall='dcc097',roof='74828a'),name='Keleti pályaudvar',flood=.45)
    town.reserve(*along(13.4,49.),5.4,11.,.35*axis)
    skyline(13.4,58.,bd.stadium(5.8,4.6,1.6,masts=0,tone='cfcac2'),name='Puskás Aréna')

    office = dict(pitch=.14,storey=.16)
    for u,d,h,w,l,style in ((-8.7,50.,3.1,1.1,.9,'glass'),(-9.9,53.,2.5,1.4,.8,'ribbon'),(-11.1,49.,3.4,1.,1.,'fins'),
                            (-12.4,54.,2.9,1.,1.3,'glass'),(-13.6,50.,2.3,1.5,.9,'ribbon')):
        skyline(u,d,bd.skyscraper(h,w,l,style=style,**office),name='Váci út')
    skyline(-2.9,90.,bd.skyscraper(1.75,.7,.6,style='slab',tone='e5dccb',pitch=.1,storey=.11),name='Újpalotai víztoronyház')
    skyline(-5.1,88.,bd.chimney(2.1,r=.062,steam=.9),name='Rákospalotai hulladékhasznosító')
    for u in (-13.1,-12.5):
        skyline(u,91.,bd.chimney(1.8,r=.06),name='Újpesti erőmű')

    r = Random(1872)

    def kinds(x,d):
        u = x*town.lens.scale(d)
        if hypot((x-park[0])/13.5,(d-park[1])/9.) < 1:
            return 'park'
        if d < 54.+.2*x:
            return r.choice(('quarter',)*8+('square','park'))
        if d < 70.:
            return r.choice(('quarter','quarter','quarter','villas','industry' if x < 0 else 'park'))
        # Panel housing in Újpalota and along Füredi út, gardens between them.
        if -6. < u < -1. or 11. < u < 16. or u < -15.:
            return r.choice(('estate','estate','park','villas'))
        return r.choice(('villas','villas','industry' if u < 0 else 'park','quarter'))

    town.fill(kinds=kinds,where=lambda x,d: local(x,d)[1] > 4.65 if x > reach(d)-6. else d > 18.,
              walls=('ecd9b0','e2bf87','d8b08a','f0e4c8','cdbfa9','d7a488','c5cabd','e9cfa6'),
              roofs=('85604f','9a6a52','6f5c52','6b6c74','7d766f','5f656c','8c7060'),floors=(4,5,5,5),
              roof=('gable','hip','mansard'),rise=.3,slabs=(6,8),lit=.46,glow=1.1,lamps=5)
    town.stats()

    # The Mátra stands far behind the hills of Gödöllő. To its right lies the Great Plain.
    bd.mountains('Mátra',[(-34,.5),(-24,.6),(-20.4,.75),(-18.4,1.3),(-17.1,1.1),(-14,.6),(-10,.5),(-7.6,.55),(-6,.8),
                          (-4.5,1.02),(-2.6,1.34),(-1.4,1.22),(.2,1.5),(1.6,1.38),(3,1.52),(3.9,1.7),(4.8,1.46),(5.8,1.2),
                          (7.2,.9),(9,.56),(11,.34),(16,.2),(34,.16)],d=205.,foot=.3875,haze=.69,sky=.27,rugged=.55,
                 treeline=1.4,cover=('4f6258','66745a'),seed=5)
    bd.hills('Gödöllői-dombság',[(-34,.8),(-24,.92),(-20,.7),(-16,.55),(-11,.66),(-8.6,.72),(-5.6,.76),(-2.5,.9),(1,1.),
                                 (4,.86),(7,.84),(10.5,.74),(14,.66),(19,.58),(24,.5),(34,.45)],
             d=180.,foot=.3885,haze=.5,sky=.1,seed=3)
    bd.hills('Fóti-Somlyó',[(-34,.3),(-22,.36),(-14,.28),(-10.4,.34),(-8.9,.55),(-8.,.95),(-7.5,1.02),(-6.5,.62),(-4.4,.3),
                            (0,.34),(6,.24),(13,.42),(20,.3),(34,.3)],d=160.,foot=.3897,haze=.42,seed=8,lights=60,spread=2.4)


leaf_tones = (('35432e','526528','829034','a9b845','dfbd45'),
              ('264730','47652a','72852f','95ab42','b8ac3c'),
              ('284238','36553c','607f33','809944','c2b53d'),
              ('534720','776726','9a8626','d1a536','eac24b'))
for colors in leaf_tones:
    for tone in colors:
        foliage('Plane leaf '+tone,tone)
leaf_haze = District('Plane trees • Újlipótváros',2182,.073)
surface('Plane bark','705744',.79,texture=('493b2d',(9.3,8.7,1.2),.012))


def leaf_clump(b,p,r,palette,rng,detail):
    rows = []
    for j,(z,radius) in enumerate(((-.916,.283),(-.26,1.),(.53,.813),(.973,.263))):
        row = []
        for i in range(7):
            a = (i+j*.284)*pi*2/7
            w = rng.uniform(.833,1.106)*r*radius
            row.append(p+Vector((w*cos(a),w*sin(a),(z+.103*sin(3*a))*r)))
        rows.append(row)
    rings(b,rows,palette[rng.choice((0,1,1,1,2))])
    for k in range((9,35,81)[detail]):
        a = k*2.399+rng.uniform(-.171,.171)
        z = rng.uniform(-.963,.984)
        w = sqrt(1-z*z)
        out = Vector((w*cos(a),w*sin(a),z))
        side = Vector((-sin(a),cos(a),rng.uniform(-.614,.614)))
        root = p+out*r*rng.uniform(.633,.981)
        tip = root+(out+up*rng.uniform(-.561,.136))*r*rng.uniform(.29,.47)
        mid = root.lerp(tip,.574)+up*r*.076
        offset = side*r*rng.uniform(.117,.205)
        i = rng.choice((0,1,1,2,2)) if z<-.35 else rng.choice((1,2,2,2,3,3,4))
        panel(b,[root,mid+offset,tip,mid-offset],palette[i])


def plane(u,v,h,shade,spread=1.,*,detail=1,well=False):
    if not seen(u,v,1.1*h):
        return
    x,d = bank(u,v)
    palette = ['Plane leaf '+tone for tone in leaf_tones[shade]]
    r = Random(round(771*u+569*v))
    b,crown = city_parts(),city_parts()
    if well:
        b.vertical(0,0,.006,.076,h*.147,weathered,n=12)
        b.vertical(0,0,.073,.083,h*.117,'earth',n=12)
    split = Vector((h*.019,0,h*.421))
    n = 5 if detail==2 else 3
    b.tube((0,0,-.067),split,h*.022,'Plane bark',h*.017,n+2)
    for i in range(8):
        a = i*2.398+r.uniform(-.368,.368)
        radial = Vector((cos(a),sin(a),0))
        w = (.176 if i<4 else .113 if i<7 else .013)*h*spread
        bend = split.lerp(split+radial*w,.527)+up*h*r.uniform(.069,.183)
        top = split+radial*w+up*h*(.156+i*.038)
        b.tube(split,bend,.013*h,'Plane bark',.008*h,n)
        b.tube(bend,top,.008*h,'Plane bark',.003*h,3)
        for j in range(2 if detail>0 else 1):
            t = j*pi+r.uniform(-.289,.273)+a+1.248
            center = top+h*Vector((.054*cos(t),.054*sin(t),r.uniform(-.062,.047)))
            radius = h*r.uniform(.117,.183)*spread
            leaf_clump(crown,center,radius,palette,r,detail)
    b.draw('Platanus • branches',x,d,ground(d))
    if d>8:
        ob = leaf_haze.finish(crown,x,d,ground(d))
    else:
        ob = crown.draw('Plane trees • riverfront',x,d,ground(d))
    ob['breeze'] = .32


def trees():
    group('12  •  Plane trees')
    r = Random(27782)
    for j,u in enumerate((-22.7,-20.9,-19.3,-16.4,-14.5,-13.1,-11.72,-9.09,-7.73,
                          -5.393,-3.989,-2.583,1.957,3.476,4.896,6.452,8.892,
                          10.693,11.985,13.366,15.481,16.882,18.132,24.681,
                          25.796,27.228,29.676,31.336,32.779,35.983,37.423)):
        h = r.uniform(.926,1.389) if abs(u)<11.9 else r.uniform(1.387,1.783)
        v = r.uniform(-.784,-.604)
        plane(u,v,h,r.choice((0,0,1,1,2)),r.uniform(.872,1.103),well=True)
    for side in (-1,1):
        for i in range(8):
            plane(side*(12.145+.11*cos(2*i)),.784+1.382*i,
                  r.uniform(1.124,1.939),i%3,r.uniform(.894,1.165))
    # Jászai Mari tér, where the quay turns.
    for u,v in ((-24.1,.55),(-25.2,1.98),(-23.05,3.71),(-26.6,3.84),(-28.1,5.6)):
        plane(u,v,r.uniform(1.31,1.78),r.randrange(3),r.uniform(.84,1.09))


surface('Packet blue','123954',.44,.39,('102839',(11,7,4),.004))
surface('Gloss white','fff5df',.37,.12,('ddd5c5',(8,9,4),.002))
surface('Life ring','ee4424',.53,glow=.291)


def excursion_boat(u,v,s,heading,*,canopy=True):
    """A low Danube sightseeing boat with an open sun deck and wheelhouse."""
    b = city_parts()
    hull = 'Packet blue'
    paint = 'Gloss white'
    path = [(-1.924,0),(-1.878,-.308),(-1.671,-.448),(1.323,-.448),
            (1.716,-.374),(2.061,-.233),(2.357,0),
            (2.061,.233),(1.716,.374),(1.323,.448),(-1.671,.448),(-1.878,.308)]

    def shell(z0,h,w0,w1,m):
        rings(b,[[(x*k,y*k,z) for x,y in path] for z,k in ((z0,w0),(z0+h,w1))],m)

    shell(-.162,.256,.848,1.,hull)
    shell(.076,.091,1.,1.014,paint)
    shell(.149,.037,1.013,1.032,'Pest ruby')
    shell(.181,.039,1.042,1.042,paint)
    b.block(-.046,0,.381,3.406,.816,.328,paint)
    b.block(-.051,0,.537,3.649,.928,.063,paint)
    b.block(-.051,0,.578,3.587,.862,.027,'Café deck')
    for side in (-1,1):
        for i in range(13):
            x = (i-6)*.249-.044
            glass = 'Coach light' if i%4 else 'cool'
            b.block(x,side*.411,.392,.206,.031,.193,glass)
            b.block(x,side*.443,.211,.012,.019,.139,hull)
        for i in range(17):
            b.vertical(-1.849+i*.217,.427*side,.584,.756,.012,paint,n=4)
        for z in (.66,.761):
            b.block(-.087,side*.427,z,3.538,.021,.022,paint)
        for i in (2,9,14):
            archivolt(b,-1.849+i*.217,.451*side-.011,.697,.068,.068,.029,.036,
                      'Life ring',12,0,2*pi)
        for x in (-1.407,-.581,.259,1.131):
            b.vertical(x,side*.178,.591,.676,.023,'Tarnished bronze',n=5)
            b.vertical(x,side*.178,.671,.694,.126,'linen',n=8)
            for t in (-1,1):
                b.block(x+.192*t,side*.197,.642,.105,.114,.115,'Pest ruby')
        b.block(1.846,side*.071,.236,.123,.079,.046,hull)
    for sign in (-1,1):
        for k in (-1,0,1):
            b.block(-.046+sign*1.702,k*.238,.382,.029,.217,.197,'Coach light')
    if canopy:
        # A scalloped roof protects the aft deck.
        for i in range(4):
            for side in (-1,1):
                b.vertical(-1.669+.414*i,.384*side,.563,.919,.016,paint,n=4)
        b.block(-1.073,0,.913,1.603,.879,.049,paint)
        for i in range(8):
            b.block(-1.734+i*.198,0,.883,.106,.891,.044,
                    'Pest ruby' if i%2 else paint)
    b.block(1.213,0,.727,.629,.623,.297,paint)
    for side in (-1,1):
        b.block(1.213,.321*side,.776,.547,.028,.142,'Coach light')
        b.block(1.536,.142*side,.776,.043,.26,.146,'cool')
    b.block(1.221,0,.879,.727,.729,.066,paint)
    b.vertical(1.38,0,.917,1.117,.021,hull,n=5)
    b.vertical(.368,0,.598,1.28,.016,'Cast iron',.01,5)
    b.block(.368,0,1.173,.039,.279,.034,paint)
    b.vertical(.368,0,1.269,1.313,.029,'opal',n=6)
    for i in range(2):
        b.vertical(.168,.142*(i-.5),.696,.926,.054,copper,n=7)
        b.vertical(.168,.142*(i-.5),.907,.961,.061,'Pest ruby',n=7)
    b.vertical(-1.829,0,.189,.819,.013,'Tarnished bronze',n=5)
    place(b,'Duna • pleasure boat',u,v,river,heading).scale = (s,)*3
    x,d = bank(u,v)
    a = axis+heading
    tricolour('Duna • ensign',*rotate(x,d,a,-1.829*s,0),river+.817*s,.346*s,flag,pi+a)
    for t in (-1.218,.656):
        lamp('Cabin lights',xyz(*rotate(x,d,a,t*s,-.344*s),river+.671*s),
             .643*s*s,.136*s,'ffc467')


surface('Café deck','b27e52',.68,texture=('76432a',(1,14,7),.006))


surface('Bridge lion','ded2b8',.71,texture=('b09d87',(9.1,8.9,8.6),.009))


def lion(u,v,a,s):
    """Marschalkó's reclining stone lions guard both approaches."""
    b = city_parts()
    m = 'Bridge lion'
    frieze(b,0,0,[(0,.911,1.959),(.11,.918,1.963),(.16,.846,1.869),
                   (.208,.806,1.83),(.603,.773,1.793),(.667,.861,1.857)],granite)
    b.block(0,0,.715,.941,1.973,.119,'Course cap')
    b.block(0,0,.779,.882,1.881,.061,weathered)
    for side in (-1,1):
        for j in range(5):
            b.block(side*.404,(j-2)*.327,.416,.051,.207,.253,'Course cap')

    def carve(x,y,z,w,d,h,tone=m,n=10):
        rows = []
        for i,alt in enumerate((-.947,-.518,.187,.728,.978)):
            rr = sqrt(1.-alt*alt)
            rows.append([(x+w*rr*cos(j*pi*2/n),y+d*rr*sin(j*pi*2/n),z+alt*h)
                         for j in range(n)])
        rings(b,rows,tone)

    carve(0,.181,1.001,.261,.607,.224)
    for side in (-1,1):
        carve(side*.174,.482,.971,.149,.253,.189)
        carve(side*.209,.22,.881,.106,.268,.082)
        carve(side*.153,-.498,.904,.097,.331,.088)
        carve(side*.149,-.776,.878,.109,.109,.081)
        for i in (-1,0,1):
            carve(side*.151+i*.059,-.846,.852,.037,.091,.044,n=6)
    carve(0,-.246,1.169,.329,.394,.368)
    carve(0,-.418,1.432,.312,.267,.317)
    for side in (-1,1):
        carve(side*.183,-.454,1.629,.097,.074,.113)
        carve(side*.079,-.634,1.34,.091,.078,.064)
        carve(side*.105,-.616,1.487,.035,.033,.027,'Tarnished bronze',n=7)
        carve(side*.109,-.596,1.531,.117,.047,.036)
        for j in range(6):
            x = side*(.179+.116*sin(j*.576))
            y = -.514+j*.107
            z = 1.507+.112*cos(j*1.051)
            p,q = (x*.85,y,z),(x*1.124,y-.038,z-.223)
            b.tube(p,q,.081,m,.067,7)
            b.tube(q,(x*.851,y-.116,z-.412),.069,m,.006,7)
    carve(0,-.623,1.411,.092,.111,.098)
    carve(0,-.712,1.398,.071,.043,.042,weathered,n=8)
    carve(0,-.593,1.284,.127,.094,.058)
    tail = [(.008,.662,1.095),(.224,.754,1.007),(.324,.586,.871),
            (.349,.253,.851),(.304,.043,.863)]
    for p,q in zip(tail,tail[1:]):
        b.tube(p,q,.038,m,n=6)
    carve(.304,.049,.866,.057,.088,.052)
    place(b,'Lánchíd • stone lion',u,v,.021,a).scale = (s,)*3
    lamp_wash('Lion lights',(u+.665,v-.841,.457),(u,v,1.073),.683,5.581)


# --- The river and the near bank -----------------------------------------------------------
paint,wood = 'Gloss white','Café deck'
surface('Broken water','cfdcdc',.31,.04)
surface('Promenade flags','dccdb3',.77,texture=('b5a792',(9,9,8),.008))
surface('Promenade cobbles','8d8c8c',.81,texture=('75706f',(13,12,9),.014))
surface('Buda lawns','93b255',.78,texture=('668f3e',(2,2,1),.019))
surface('Garden track','e0c794',.76,texture=('c0ae8f',(8,9,9),.014))
for name,tone,shade in (('Zsolnay amber','dd9a35','b8701f'),('Zsolnay green','4b8a55','2c5f3c'),('Zsolnay cream','f6e8bd','d8c48e'),('Zsolnay rust','a8452c','7d2d1f')):
    surface(name,tone,.36,.05,(shade,(9,9,9),.004))
tiles = [city_pantiles(name,tone,shade,rib=.12,course=.075) for name,tone,shade in
         (('Buda clay','cc6741','98432d'),('Buda old clay','b95a3f','83392a'),('Buda pale clay','d9835a','a5583a'))]
stair = 9.5,-90.,.35


def hill(d):
    """The foot of Castle Hill: the houses next to the viewer stand on it."""
    t = min(1.,max(0.,(-67.-d)/19.))
    return 1.7*t*t*(3-2*t)


def lane(u,v):
    """The street of steps has its own axes. v runs down to the river, straight towards Parliament."""
    return rotate(*stair[:2],stair[2],u,v)


class Corner(city_parts):
    """Local axes inside a shared set of parts."""
    def __init__(self,into,x=0.,y=0.,z=0.,a=0.,k=1.):
        super().__init__()
        self.into,self.o,self.k = into,(x,y,z),k
        self.c,self.s = cos(a)*k,sin(a)*k
        self.size = k*getattr(into,'size',1.)

    def at(self,u,v,w=0.):
        x,y,z = self.o
        p = x+self.c*u-self.s*v,y+self.s*u+self.c*v,z+self.k*w
        return self.into.at(*p) if isinstance(self.into,Corner) else p

    def add(self,vs,fs,m):
        x,y,z = self.o
        self.into.add([(x+self.c*u-self.s*v,y+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def on(b,u=0.,v=0.,z=0.,a=0.,k=1.):
    """A frame along the river inside parts that are drawn at the origin."""
    return Corner(b,*bank(u,v),z,axis+a,k)


# People, legs, trunk and arms in units of the body's height, looking along x.
crowd = Random(1896)
skins = ('a36643','c1845a','ebad87','875644','dca07a')
hairs = ('49342a','322a23','c9a279','6b4a30','8f8a84')
coats = ('f4efe2','e9e4da','d3dfe6','8fb0c6','456981','b3383a','e58a9a','efbb68','f0d9a8','7d5a8c','3e7d68','d2603f','6fa3a8','9c1323')
trousers = ('293445','443b3a','4a595f','594236','c9bda4','5b7a94','e4dccb')
poses = {
    'stand':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.04,.165,.47)]),
    'walk':([(0,.04,.48),(.13,.045,0)],(0,.46,.01,.81),[(0,.13,.79),(.1,.16,.49)]),
    'point':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.2,.14,.72)]),
    'lean':([(0,.045,.48),(-.05,.055,0)],(0,.46,.1,.8),[(.09,.13,.78),(.27,.13,.6)]),
    'sit':([(0,.06,.06),(.24,.08,.2),(.41,.08,.02)],(0,.02,-.06,.39),[(-.05,.13,.37),(.14,.13,.17)]),
    'chair':([(0,.06,.27),(.25,.07,.27),(.26,.07,0)],(0,.25,-.03,.62),[(-.02,.13,.6),(.16,.12,.33)]),
    'lie':([(0,.05,.05),(.46,.06,.04)],(0,.05,-.36,.07),[(-.33,.13,.07),(-.08,.18,.04)]),
    'row':([(0,.06,.08),(.2,.08,.2),(.36,.08,.06)],(0,.04,-.05,.42),[(-.03,.13,.4),(.2,.08,.26)]),
    'kneel':([(0,.05,.36),(.2,.06,.3),(.2,.06,.04)],(0,.34,.09,.72),[(.09,.12,.7),(.27,.07,.5)]),
    'ride':([(-.13,.05,.53),(.07,.06,.4),(-.02,.06,.13)],(-.14,.5,.04,.83),[(.02,.13,.8),(.21,.12,.57)])}


def person(f,u,v,w=0.,a=0.,pose='stand',h=.4,top=None,legs=None):
    g = Corner(f,u,v,w,a,h*crowd.uniform(.93,1.07)/getattr(f,'size',1.))
    leg,(x0,z0,x1,z1),(p,q) = poses[pose]
    top,legs,skin = top or crowd.choice(coats),legs or crowd.choice(trousers),crowd.choice(skins)
    for s in (-1,1):
        k = s if pose=='walk' else 1
        for i,j in zip(leg,leg[1:]):
            g.tube((i[0]*k,i[1]*s,i[2]),(j[0]*k,j[1]*s,j[2]),.044,legs,n=4)
        g.tube((p[0],p[1]*s,p[2]),(q[0]*(-k if pose=='walk' else 1),q[1]*s,q[2]),.03,skin,n=3)
    t,e = Vector((x1-x0,0,z1-z0)).normalized(),Vector((x1,0,z1))
    g.tube((x0,0,z0),e,.1,top,.122,n=6)
    g.tube(e+t*.01,e+t*.15,.06,skin,.075,n=5)
    g.tube(e+t*.125,e+t*.2,.084,crowd.choice(hairs),.05,n=5)


def party(f,u,v,w,a,count,pose='walk',spread=.19):
    """A few people side by side, a child among them now and then."""
    for i in range(count):
        t = (i-(count-1)/2)*spread
        person(f,u-t*sin(a)+crowd.uniform(-.05,.05),v+t*cos(a)+crowd.uniform(-.05,.05),w,a+crowd.uniform(-.2,.2),pose,.26 if i==2 else .4)


def chat(f,u,v,w,count,r=.2):
    a = crowd.uniform(0,2*pi)
    for i in range(count):
        t = a+i*2*pi/count+crowd.uniform(-.3,.3)
        person(f,u+r*cos(t),v+r*sin(t),w,t+pi,crowd.choice(('stand','stand','point')))


def blanket(f,u,v,w,a,count=3):
    m,s = crowd.choice((('c8402f','f4e6cf'),('3f7f96','f2ead6'),('e9b44c','fff3da'),('b65a7a','f6e2d8')))
    g = Corner(f,u,v,w,a)
    g.block(0,0,.006,.62,.5,.012,m)
    for k in (-1,0,1):
        g.block(.19*k,0,.0145,.05,.48,.005,s)
    for k,(i,j) in enumerate([(-.19,.02),(.17,.08),(0,-.2)][:count]):
        person(g,i,j,.018,crowd.uniform(0,2*pi),'lie' if k==1 and crowd.random()<.45 else 'sit')


def dog(f,u,v,w,a,m='8a5a34',k=.2):
    g = Corner(f,u,v,w,a,k)
    g.tube((-.4,0,.5),(.35,0,.56),.16,m,.18,n=6)
    for x in (-.32,.27):
        for y in (-.09,.09):
            g.tube((x,y,.48),(x+.02,y,0),.055,m,.04,n=3)
    g.tube((.34,0,.68),(.72,0,.76),.14,m,.07,n=5)
    g.tube((-.42,0,.6),(-.72,0,.86),.045,m,.02,n=3)


def parasol(f,u,v,w,r,h,m,s=None):
    f.vertical(u,v,w,w+h,.013,'e9e2d2',n=5)
    ring = [(u+r*cos(k*pi/4),v+r*sin(k*pi/4)) for k in range(9)]
    for k in range(8):
        p,q,c = ring[k],ring[k+1],m if k%2 else s or m
        f.face([(*p,w+h-.3*r),(*q,w+h-.3*r),(u,v,w+h+.02)],c)
        f.face([(*p,w+h-.3*r-.045),(*q,w+h-.3*r-.045),(*q,w+h-.3*r),(*p,w+h-.3*r)],c)


def table(f,u,v,w,count=3,cloth='fbf3e2',a=0.):
    """A small round table with four chairs and a candle."""
    f.vertical(u,v,w,w+.15,.016,'iron',n=5)
    f.vertical(u,v,w+.145,w+.158,.13,cloth,n=9)
    f.vertical(u+.03,v-.03,w+.158,w+.2,.018,bulb,.02,n=5)
    for k in range(4):
        t = a+k*pi/2
        g = Corner(f,u+.235*cos(t),v+.235*sin(t),w,t+pi)
        g.block(-.01,0,.082,.1,.11,.012,'7c5233')
        g.block(-.062,0,.15,.012,.11,.07,'7c5233')
        for j in (-.05,.05):
            g.block(-.01,j,.038,.09,.008,.076,'iron')
        if k<count:
            person(g,-.02,0,0,0,'chair')


def seat(f,u,v,w,a,count=2,l=.66):
    """A bench looking along x."""
    g = Corner(f,u,v,w,a)
    g.block(0,0,.084,.13,l,.018,'8a5a35')
    g.block(-.075,0,.165,.018,l,.075,'80502f')
    for s in (-1,1):
        g.block(-.02,.4*l*s,.038,.12,.024,.074,'iron')
    for k in range(count):
        person(g,-.01,(k-(count-1)/2)*.21+.03,0,crowd.uniform(-.3,.3),'chair')


def bicycle(f,u,v,w,a,m,rider=True):
    g = Corner(f,u,v,w,a,.38)
    for x in (-.3,.3):
        archivolt(g,x,-.01,.2,.15,.15,.034,.02,'2b2d33',9,0,2*pi)
    for p,q in [((-.3,0,.2),(-.04,0,.18)),((-.04,0,.18),(-.14,0,.5)),((-.04,0,.18),(.23,0,.47)),
                ((-.13,0,.45),(.23,0,.47)),((.3,0,.2),(.2,0,.57)),((.2,-.12,.57),(.2,.12,.57))]:
        g.tube(p,q,.02,m,n=4)
    g.block(-.15,0,.51,.13,.07,.03,'2b2d33')
    if rider:
        person(f,u,v,w,a,'ride')


def bulbs(f,p,q,count,sag,r=.03):
    """A string of bulbs that glow at night."""
    last = p
    for k in range(1,count+1):
        t = k/count
        now = tuple(i+(j-i)*t for i,j in zip(p,q))
        now = (*now[:2],now[2]-4*sag*t*(1-t))
        f.tube(last,now,.006,'iron',n=3)
        if k<count:
            lathe(f,now[0],now[1],[(now[2]-1.9*r,.4*r),(now[2]-r,r),(now[2]-.2*r,.4*r)],bulb,5)
        last = now


# --- Boats. The bow is at +u and the waterline at zero. ---
foam = Random(610)
cabin = ('Coach light','Coach light','cool','honey','curtain','honey')


def hull(f,l,w,rows,bow=.3,stern=.8,sheer=0.,n=5):
    """Shells stacked along the height: rows of (height and size pairs, colour)."""
    side = [(-.5*l,.5*w*stern),(-.36*l,.5*w)]
    side += [((.5-bow+bow*k/n)*l,.5*w*(1-(k/n)**2.1)) for k in range(n)]
    shape = [(x,-y) for x,y in side]+[(.5*l,0)]+[(x,y) for x,y in side[::-1]]
    for profile,m in rows:
        rings(f,[[(x*k,y*k,z+sheer*max(0,x/l+.1)**2*(z>.05)) for x,y in shape] for z,k in profile],m)


def wake(f,l,w,reach,power=1.):
    """Two arms of broken water from the bow and a wash behind the stern."""
    count = [0]

    def fleck(x,y,a,long,wide):
        count[0] += 1                                    # neighbours never share a level
        c,s,z = cos(a),sin(a),.02+.03*(count[0]*.618034%1)
        f.face([(x+i*c-j*s,y+i*s+j*c,z) for i,j in
                ((-.5*long,0),(-.05*long,-.5*wide),(.5*long,0),(.05*long,.5*wide))],'Broken water')
    n = round(17*power*reach**.5)
    for s in (-1,1):
        for k in range(n):
            t = ((k+foam.random())/n)**1.35
            y = s*(.5*w*min(1,.25+5*t)+.34*t*reach+foam.uniform(-.05,.05)*(1+4*t))
            fleck(.47*l-t*reach,y,s*-.36+foam.uniform(-.12,.12),(.62-.34*t)*foam.uniform(.6,1.2)*w**.4,.1*(1-.62*t)*foam.uniform(.6,1.3))
    n = round(30*power*reach**.5)
    for k in range(n):
        t = ((k+foam.random())/n)**1.2
        fleck(-.5*l-t*reach,foam.gauss(0,.2*w*(1+1.1*t)),foam.uniform(-.16,.16),
              (.66-.3*t)*foam.uniform(.5,1.2)*w**.4,(.13-.07*t)*foam.uniform(.6,1.4))


def railing(f,x0,x1,y,z,h=.17,step=.3,m=paint):
    """A rail on both sides of a deck."""
    n = max(2,round((x1-x0)/step))
    for s in (-1,1):
        for t in (.55*h,h):
            f.block((x0+x1)/2,s*y,z+t,x1-x0,.014,.014,m)
        for k in range(n+1):
            f.block(x0+(x1-x0)*k/n,s*y,z+.5*h-.004,.015,.015,h,m)


def steamer(f,l=7.6,w=1.14):
    """An old paddle steamer: varnished saloons, side wheels in fanned boxes, a tall funnel."""
    hull(f,l,w,[([(-.14,.95),(.03,.985)],'8c2f28'),([(.025,.99),(.1,1.)],'20262c'),([(.095,1.),(.31,1.02)],paint),
                ([(.3,1.035),(.33,1.035)],gilt),([(.325,.97),(.335,.96)],wood)],.3,.5,.25)
    for x,a,n in ((-1.8,2.5,9),(1.4,1.7,6)):
        f.block(x,0,.53,a,.8*w,.4,'9a5a34')
        for s in (-1,1):
            for k in range(n):
                f.block(x+((k+.52)/n-.5)*(a-.1),s*(.4*w+.004),.56,(a-.1)/n-.07,.02,.2,foam.choice(cabin))
    f.block(-.3,0,.748,5.6,1.06*w,.036,paint)
    f.block(-.3,0,.773,5.5,1.02*w,.014,wood)
    railing(f,-3.05,2.45,.52*w,.78)
    f.block(0,0,.5,1.1,.9*w,.46,paint)
    for s in (-1,1):
        g = Corner(f,.05,s*(.5*w+.02),0,0 if s<0 else pi)
        arc = [(.55*cos(k*pi/12),.3+.5*sin(k*pi/12)) for k in range(13)]
        polygon(g,[(-.55,.06),(.55,.06)]+arc,-.32,.33,paint)
        archivolt(g,0,-.335,.3,.44,.39,.06,.02,'Pest ruby',12)
        for k in range(1,8):
            a = k*pi/8
            g.tube((.14*cos(a),-.33,.3+.13*sin(a)),(.4*cos(a),-.33,.3+.36*sin(a)),.022,'Pest ruby' if k%2 else 'Pest green',n=4)
        g.tube((0,-.32,.3),(0,-.345,.3),.1,gilt,n=10)
        g.block(0,-.33,.13,1.12,.03,.05,'20262c')
    for z,h,r,m in ((.77,.14,.2,'20262c'),(.9,.6,.14,'e3b34c'),(1.49,.08,.146,'Pest ruby'),(1.56,.08,.146,paint),
                    (1.63,.08,.146,'Pest green'),(1.7,.36,.14,'20262c'),(2.04,.04,.165,'20262c')):
        f.vertical(-.42,0,z,z+h,r,m,n=12)
    f.block(.62,0,.94,.5,.66,.34,'9a5a34')
    f.block(.64,0,1.0,.49,.68,.14,'Coach light')
    f.block(.62,0,1.125,.66,.8,.04,paint)
    for x in (-2.9,-2.3,-1.7,-1.1):
        for s in (-1,1):
            f.vertical(x,s*.46*w,.78,1.24,.014,paint,n=4)
    for k in range(6):
        f.block(-2.96+.33*k+.165,0,1.25+.004*(k%2),.33,1.02*w,.024,'f7ecd2' if k%2 else 'c4513a')
    for x,z in ((2.85,1.75),(-3.5,1.5)):
        f.vertical(x,0,.34,z,.018,wood,.011,n=5)
    bulbs(f,(2.85,0,1.72),(-.42,0,2.02),11,.12)
    bulbs(f,(-.42,0,2.02),(-3.5,0,1.47),10,.12)
    for x,y in ((-2.7,-.3),(-2.45,.25),(-2.1,-.36),(-1.75,.1),(-1.45,-.34),(-.95,-.4),(.1,-.42),(1.1,-.38),(1.35,-.3),(1.6,.2),(1.95,-.36),(2.2,.1),(2.75,-.1),(3.0,.08)):
        person(f,x,y,.78 if x<2.5 else .4,-pi/2+crowd.uniform(-.7,.7),crowd.choice(('stand','lean','point')),.33)


def hotel_ship(f,l=13.4,w=1.9):
    """A long river cruiser: two rows of cabins below a sun deck."""
    navy = '22365c'
    hull(f,l,w,[([(-.14,.975),(.07,.99)],navy),([(.06,.992),(.115,.997)],'b3312b'),
                ([(.105,.99),(.36,1.),(.5,1.004)],paint),([(.455,1.007),(.485,1.007)],navy)],.15,.84)

    def house(x0,x1,y,z0,z1,m,rake=0.):
        rings(f,[[(x0,-y,z),(x1-.34-r,-y,z),(x1-r,-.55*y,z),(x1-r,.55*y,z),(x1-.34-r,y,z),(x0,y,z)]
                 for z,r in ((z0,0),(z1,rake))],m)
    house(-.482*l,.392*l,.465*w,.49,.93,paint)
    house(-.488*l,.4*l,.488*w,.925,.965,'e7e2d6')
    house(-.482*l,.372*l,.462*w,.96,1.37,paint,.05)
    house(-.49*l,.378*l,.492*w,1.365,1.41,navy)
    house(-.485*l,.372*l,.474*w,1.4,1.418,wood)
    for s in (-1,1):
        for z,h,step,wide,out in ((.72,.27,.455,.3,.466),(1.17,.27,.455,.33,.462),(.3,.1,.62,.17,.502)):
            for k in range(round(.82*l/step)):
                f.block(-.462*l+.012+(k+.5)*step,s*(out*w+.004),z,wide,.022,h,foam.choice(cabin))
    railing(f,-.475*l,.36*l,.47*w,1.415,.18,.5)
    for z in (.72,1.17):
        for y in (-.3,.03,.32):
            f.block(.392*l-(.02 if z<1 else .285),y*w,z,.03,.24*w,.2,foam.choice(cabin))
    for x in (-1.9,-.6,.7,2.):
        for y in (-.4,.4):
            f.vertical(x,y*w,1.41,1.84,.016,paint,n=4)
    for k in range(4):
        f.block(-1.9+1.3*k+(-.31 if k else 0),0,1.855+.004*k,1.28,.9*w,.03,'f3ead6' if k%2 else 'cfe0ea')
    f.block(.262*l,0,1.52,.95,.62*w,.22,paint)
    f.block(.262*l,0,1.7,.97,.63*w,.15,'Coach light')
    f.block(.262*l,0,1.8,1.12,.72*w,.05,navy)
    f.vertical(.25*l,.1,1.82,2.2,.014,paint,n=4)
    f.block(.25*l,.1,2.22,.05,.05,.05,bulb)
    for k in range(12):
        g = Corner(f,-.465*l+.42*k,(-.26 if k%2 else .2)*w,1.42,-pi/2+.3)
        g.block(.05,0,.05,.32,.14,.02,'e9dfc8' if k%3 else 'd98b5f')
        g.tube((-.1,0,.06),(-.2,0,.17),.05,'e9dfc8' if k%3 else 'd98b5f',n=4)
        if k%3!=1:
            person(g,-.02,0,.05,0,'lie',.34)
    for x,y,t in ((-1.3,-.36,-1.4),(-1.05,-.38,-1.8),(.2,-.25,1.),(1.4,-.4,-1.5),(1.62,-.38,-1.2),(2.5,-.36,-1.7),(-.2,.3,4.),(4.4,-.2,-.6),(4.5,.1,.2)):
        person(f,x,y*w,1.42,t,crowd.choice(('stand','lean')),.34)
    for k in range(7):
        archivolt(Corner(f,-.44*l+k*.115*l,-.476*w,1.27),0,-.012,.21,.05,.05,.022,.02,'Life ring',8,0,2*pi)


def restaurant(f,l=10.4,w=2.2):
    """A retired ship at the near quay: a glazed saloon, tables on its roof and bulbs from mast to mast. The quay is at -y."""
    hull(f,l,w,[([(-.16,.95),(.05,.985)],'7d2b27'),([(.045,.99),(.4,1.02)],'1d3a5c'),([(.395,1.03),(.44,1.03)],paint),
                ([(.435,.97),(.445,.96)],wood)],.26,.72,.3)
    f.block(-.45,0,.73,7.2,1.72,.6,paint)
    for s in (-1,1):
        for k in range(14):
            f.block(-.45+(k-6.5)*.5,s*.864,.75,.4,.02,.36,'honey' if k%5 else 'amber')
    f.block(-.45,0,1.052,7.6,2.12,.05,paint)
    f.block(-.45,0,1.082,7.5,2.06,.014,wood)
    railing(f,-4.2,3.3,1.04,1.09,.18,.34)
    for k in range(7):
        for s in (-1,1):
            x = -3.75+1.05*k+.2*s
            if not (k==6 and s>0):
                table(f,x,.5*s,1.09,crowd.choice((2,3,3,4)),a=k*.7)
                parasol(f,x+.02,.5*s+.02,1.09,.4,.62,*(('c4392f','fbf3e2') if (k+(s>0))%2 else ('fbf3e2','fbf3e2')))
    f.block(3.0,.45,1.25,.4,.9,.32,'9a5a34')                    # the bar and its cook
    f.block(3.0,.45,1.42,.48,1.,.03,paint)
    person(f,2.68,.4,1.09,pi,'stand',top='fbf8f0')
    for x,y,t in ((3.0,-.6,.4),(3.75,-.25,.2),(3.95,.2,1.),(-4.6,-.3,-2.),(-4.55,.35,3.),(1.6,-.02,pi),(-1.1,.02,0.)):
        person(f,x,y,1.09 if -4.2<x<3.3 else .46,t)
    masts = ((4.35,0,.5,2.35),(-.45,0,1.08,2.75),(-4.75,0,.45,2.25))
    for x,y,z,h in masts:
        f.vertical(x,y,z,h,.024,paint,.015,n=6)
    for (x,_,_,h),(X,_,_,H) in zip(masts,masts[1:]):
        for s in (-1,1):
            bulbs(f,(x,0,h-.03),((x+X)/2,s*1.02,1.95),7,.05)
            bulbs(f,((x+X)/2,s*1.02,1.95),(X,0,H-.03),7,.05)
    for x in (1.95,-2.6):
        for s in (-1,1):
            f.vertical(x,s*1.02,1.08,1.96,.014,paint,n=4)
    f.block(-3.1,-1.42,.62,.62,1.,.04,wood)                     # gangway
    for s in (-1,1):
        f.tube((-3.1+.3*s,-1.92,.84),(-3.1+.3*s,-.95,.84),.012,paint,n=4)
    for x,X in ((4.2,4.9),(-4.7,-5.4)):
        f.tube((x,-.75,.42),(X,-1.95,.92),.014,'d8cbb0',n=4)


def river_bus(f,l=3.4,w=.96):
    """The small white and yellow boat of the city's transport company."""
    hull(f,l,w,[([(-.12,.9),(.05,.97)],'2b3a4c'),([(.045,.98),(.2,1.01)],paint),([(.195,1.02),(.27,1.03)],'Ganz yellow'),([(.265,.96),(.28,.95)],wood)],.34,.8,.3)
    f.block(-.05,0,.47,1.9,.8,.4,paint)
    f.block(-.05,0,.5,1.92,.814,.22,'Coach light')
    for k in range(6):
        for s in (-1,1):
            f.block(-.05+(k-2.5)*.33,s*.409,.5,.035,.014,.24,paint)
    f.block(-.15,0,.69,2.3,.92,.04,'Ganz yellow')
    f.block(-.15,0,.717,2.2,.84,.02,paint)
    f.block(.72,0,.8,.42,.5,.16,'Coach light')
    f.block(.72,0,.895,.52,.6,.03,paint)
    f.vertical(.5,0,.9,1.25,.012,paint,n=4)
    f.block(.5,0,1.26,.04,.04,.04,bulb)
    railing(f,-1.6,-1.05,.4,.28,.17,.2)
    for x,y,t in ((-1.4,-.25,-1.6),(-1.2,.2,2.),(-1.5,.12,3.),(1.3,.05,.2),(1.25,-.18,-.6)):
        person(f,x,y,.29,t,'stand',.32)


def barge(f,l=10.,w=1.26):
    """A long, low barge under way with gravel, the skipper's house aft."""
    hull(f,l,w,[([(-.16,.96),(.03,.985)],'7a2d26'),([(.025,.99),(.24,1.)],'26333c'),([(.235,1.01),(.29,1.01)],paint),([(.285,.97),(.295,.96)],'5d6670')],.13,.9,.3)
    for x,m in ((2.35,'d9b878'),(-.75,'b9a58c')):
        f.block(x,0,.37,2.9,.96,.16,'4a5560')
        for k in range(5):
            lathe(f,x-1.1+.55*k,0,[(.44,.43),(.6,.24),(.7,.03)],m,8)
    f.block(-3.5,0,.52,1.5,.9,.46,paint)
    for s in (-1,1):
        for k in range(4):
            f.block(-4.05+.37*k,s*.454,.56,.2,.014,.16,foam.choice(cabin))
    f.block(-3.5,0,.765,1.66,1.04,.03,'Pest ruby')
    f.block(-3.15,0,.92,.56,.66,.28,'Coach light')
    f.block(-3.15,0,1.07,.72,.8,.03,paint)
    f.vertical(-3.75,0,.77,1.3,.014,paint,n=4)
    f.block(-3.75,0,1.31,.045,.045,.045,bulb)
    f.tube((3.9,0,.36),(4.1,0,.36),.13,'2b2f36',n=8)
    person(f,-2.55,.2,.3,.3,'stand',.32,'d9612e')


def shell(f,l,w,m,crew,step,top,cox=False):
    """A racing shell. Its crew look aft."""
    hull(f,l,w,[([(-.02,.86),(.045,1.),(.07,.88)],m)],.43,.08)
    for k in range(crew):
        x = (k-(crew-1)/2)*step+(.15 if cox else 0)
        person(f,x,0,.03,pi,'row',.35,top,'2a3350')
        s = 1 if k%2 else -1
        f.tube((x-.1,.04*s,.17),(x+.09,.74*s,.035),.009,'e8dcc0',n=3)
        f.block(x+.1,.78*s,.03,.06,.15,.012,'Pest ruby')
    if cox:
        person(f,-(crew-1)/2*step-.36,0,.03,0,'sit',.3,'f6cf52')


def kayak(f,m,crew=1,top=None,canoe=False):
    """A racing kayak with double blades, or a canoe whose paddlers kneel."""
    l = 1.15+.42*(crew-1)
    hull(f,l,.17,[([(-.04,.7),(.03,1.),(.065,.8)],m)],.46,.1)
    for k in range(crew):
        g = Corner(f,(k-(crew-1)/2)*.42-.05,0,0)
        s = -1 if k%2 else 1
        if canoe:
            person(g,0,0,.03,0,'kneel',.36,top)
            g.tube((.12,.03*s,.32),(.2,.16*s,-.02),.009,'c79a4e',n=3)
            g.block(.2,.165*s,.02,.05,.012,.09,'c79a4e')
        else:
            person(g,0,0,.03,0,'row',.35,top)
            g.tube((.13,-.27,.25),(.13,.27,.11),.009,'2b2d33',n=3)
            for t,z in ((-1,.26),(1,.1)):
                g.block(.13,.3*t,z,.05,.1,.013,'f4efe2')


def launch(f,l=1.9):
    """The coach's launch."""
    hull(f,l,.62,[([(-.1,.86),(.05,.97)],'Pest ruby'),([(.045,.98),(.2,1.03)],paint),([(.195,.88),(.21,.86)],wood)],.44,.8,.3)
    f.block(.12,0,.27,.2,.36,.14,paint)
    f.block(.2,0,.39,.02,.4,.12,'Coach light')
    f.block(-.98,0,.2,.14,.16,.3,'2b2d33')
    person(f,-.2,-.1,.2,0,'stand',.36,'d9612e')
    person(f,-.45,.12,.2,.5,'point',.38,'2d5f92')


def rowing_boat(f,m='4c7a55'):
    """An angler at anchor."""
    hull(f,1.5,.5,[([(-.06,.84),(.1,1.),(.15,1.03)],m),([(.145,.9),(.152,.89)],wood)],.34,.8,.1)
    for x in (-.36,.08):
        f.block(x,0,.17,.1,.44,.02,'c99a63')
    person(f,-.3,0,.17,.9,'chair',.38)
    person(f,.15,.02,.17,2.6,'chair',.38)
    f.tube((-.16,.1,.4),(.55,.85,.66),.007,'3b2f28',.003,n=3)


def swan(f,u,v,a,k=1.):
    g = Corner(f,u,v,0,a,k)
    g.tube((-.15,0,.05),(.1,0,.07),.065,'fbf7ec',.075,n=7)
    g.tube((-.14,0,.075),(-.26,0,.14),.055,'fbf7ec',.012,n=5)
    g.tube((.09,0,.09),(.17,0,.25),.026,'fbf7ec',.018,n=5)
    g.tube((.155,0,.262),(.225,0,.24),.026,'fbf7ec',.016,n=5)
    g.tube((.222,0,.241),(.262,0,.228),.012,'e2743a',.005,n=3)


def afloat(name,draw,u,v,a,k=1.,trail=None,**more):
    """Put a boat on the river, with its wake if it is under way."""
    b = city_parts()
    f = on(b,u,v,river,a,k)
    draw(f,**more)
    if trail:
        wake(f,*trail)
    b.draw(name,0,0,0)
    return f


def colours(f,x,z,span=.34):
    """The flag at the stern."""
    p,q = f.at(x,0,0),f.at(x+1,0,0)
    tricolour('Duna • ensign',p[0],p[1],f.at(x,0,z)[2],span,flag,atan2(q[1]-p[1],q[0]-p[0])+pi)


def glow(name,f,x,y,z,power,size=.2,tone='ffc37c'):
    lamp(name,xyz(*f.at(x,y,z)),power,size,tone)


def river_traffic():
    group('13  •  Duna')
    excursion_boat(8.6,-5.9,.82,.2)
    excursion_boat(-17.044,-5.273,.658,pi,canopy=False)
    f = afloat('Duna • lapátkerekes gőzös',steamer,2.7,-13.6,.1,1.04,(7.6,1.7,6.5,1.1))
    colours(f,-3.52,1.47)
    glow('Steamer',f,-1.9,-.5,1.05,1.2)
    f = afloat('Duna • szállodahajó',hotel_ship,32.8,-21.9,.03,1.,(13.4,1.9,5.,.9))
    colours(f,-6.5,1.92,.42)
    f.vertical(-6.5,0,.5,1.95,.014,paint,n=4)
    for x in (-3.,2.4):
        glow('Hotel ship',f,x,-1.25,.95,1.5,.3)
    f = afloat('Duna • étteremhajó',restaurant,43.4,-40.45,0,1.)
    for x in (-2.6,1.7):
        glow('Restaurant ship',f,x,0,1.75,2.2,.3,'ffb866')
    colours(f,-5.05,1.75,.4)
    f.vertical(-5.05,0,.4,1.78,.016,paint,n=4)
    afloat('Duna • vízibusz',river_bus,24.9,-10.9,pi+.06,1.05,(3.4,.96,4.4,1.1))
    afloat('Duna • uszály',barge,-15.6,-11.9,pi+.03,1.,(10.,1.26,4.,.8))
    afloat('Duna • nyolcas',shell,-6.,-28.,.22,1.12,(4.4,.2,2.2,.5),l=4.4,w=.2,m='fbf3e2',crew=8,step=.38,top='fbf8f0',cox=True)
    # The flat-water racers train between the bridges, their coach a length behind them.
    for u,v,a,m,crew,top,canoe in ((44.6,-29.3,pi+.24,'Pest ruby',4,'f4efe2',False),(47.4,-27.6,pi+.16,'f2efe4',1,'2d5f92',False),
                                   (47.9,-31.2,pi+.3,'e9b53a',2,'c93f30',True),(50.6,-29.4,pi+.2,'3f8f7a',1,'e9b53a',False),
                                   (42.4,-32.2,pi+.34,'f2efe4',1,'c93f30',True)):
        afloat('Duna • kajakok',kayak,u,v,a,1.1,(1.15+.42*crew,.22,1.6,.35),m=m,crew=crew,top=top,canoe=canoe)
    afloat('Duna • edzőmotoros',launch,53.4,-31.6,pi+.2,1.1,(1.9,.6,3.,.8))
    afloat('Duna • horgászok',rowing_boat,13.2,-34.6,.7,1.05)
    b = city_parts()
    for u,v,a,k in ((5.6,-38.6,.5,1.1),(6.5,-38.,1.2,1.05),(4.4,-37.4,.1,1.1),(3.2,-38.9,2.4,1.),(27.8,-39.6,.3,1.1),(28.8,-39.9,2.7,1.05),(26.9,-38.8,1.,1.1)):
        swan(on(b,0,0,river),u,v,a,k)
    b.draw('Duna • hattyúk',0,0,0)
    landing_stage()


def landing_stage():
    """The stop of the river bus: a pontoon with a shelter, a gangway and a few people waiting."""
    b = city_parts()
    f = on(b,9.6,-39.9,river)
    f.block(0,0,.2,5.2,1.7,.5,'5d6670')
    f.block(0,0,.46,5.3,1.8,.03,wood)
    f.block(0,.92,.4,5.32,.05,.16,'Ganz yellow')
    for x in (-1.,1.6):
        for y in (-.45,.45):
            f.vertical(x,y,.47,1.3,.022,paint,n=5)
    f.block(.3,0,1.32,3.1,1.3,.05,'Ganz yellow')
    f.block(.3,0,1.352,2.96,1.16,.02,paint)
    f.block(.3,.46,.86,2.5,.02,.5,'Coach light')
    for s in (-1,1):
        f.block(-1.9+.33*s,-1.3,.98,.02,1.2,.02,paint)
        f.vertical(2.5*s,.84,.45,1.1,.05,'2b3a4c',n=7)
    f.block(-1.9,-1.4,.76,.7,1.5,.04,wood)
    for x,y,t in ((-.6,-.1,1.2),(-.3,.1,1.7),(.5,-.2,2.2),(.9,.12,1.4),(1.3,-.15,1.9),(2.1,.3,1.5),(2.3,.1,.8),(-2.1,.4,1.6),(-1.9,-.7,1.4)):
        person(f,x,y,.48,t,'stand')
    b.draw('Duna • hajóállomás',0,0,0)


# --- Szilágyi Dezső tér ---
def glazed(b,p,q,r,s,nx,ny,turn=0):
    """A pitch of coloured tiles from the eaves p q to the ridge r s: lozenges of cream and green on amber."""
    p,q,r,s = map(Vector,(p,q,r,s))
    def at(i,j):
        return p.lerp(q,i/nx).lerp(s.lerp(r,i/nx),j/ny)
    for i in range(nx):
        for j in range(ny):
            k,n = (i+j+turn)%6,(i-j)%6
            m = 'Zsolnay cream' if 0 in (k,n) else 'Zsolnay green' if (k,n) in ((3,3),(2,4),(4,2),(2,2),(4,4)) else 'Zsolnay amber' if (k+n)%2 else 'Zsolnay rust'
            b.face([tuple(at(i,j)),tuple(at(i+1,j)),tuple(at(i+1,j+1)),tuple(at(i,j+1))],m)


def church(u,v):
    """The brick church on the embankment: a cross of steep gables under glazed tiles and a needle of a spire."""
    group('14  •  Szilágyi Dezső tér')
    b = city_parts()
    f = on(b,u,v)
    eave,ridge,half,arm = 2.1,3.95,1.12,1.86
    brick,trim = 'redbrick','Limestone relief'
    f.block(0,0,.15,4.1,4.1,.3,weathered)
    f.block(0,0,eave/2,2*half,2*arm,eave,brick)
    f.block(0,0,eave/2-.01,2*arm,2*half,eave-.02,brick)
    for a in range(4):
        g = Corner(f,0,0,0,a*pi/2)
        polygon(g,[(-half,eave-.02),(half,eave-.02),(0,ridge)],-arm,.22,brick)
        if a>1:
            continue
        # The two gables that show: a tall traceried window between buttresses, a rose above it.
        lancet(g,0,-arm,.62,.98,1.95,'Gold glass',pair=True)
        for s in (-1,1):
            lancet(g,.77*s,-arm,.72,.32,1.1,'honey')
            g.block(1.08*s,-arm-.06,1.,.2,.2,2.,brick)
            g.block(1.08*s,-arm-.07,2.03,.26,.26,.07,trim)
            pinnacle(g,1.08*s,-arm-.06,2.05,.95,detail=False)
            g.tube((1.24*s,-arm-.02,eave-.02),(0,-arm-.02,ridge+.12),.05,trim,n=4)
        archivolt(g,0,-arm-.03,2.94,.2,.2,.06,.06,trim,16,0,2*pi)
        g.tube((0,-arm-.02,2.94),(0,-arm+.05,2.94),.2,'Gold glass',n=14)
        g.block(0,-arm-.012,.5,2*half,.04,.07,trim)
        g.block(0,-arm-.012,eave+.01,1.9,.04,.06,trim)
        g.vertical(0,-arm+.05,ridge+.1,ridge+.44,.035,trim,.01,5)
    # Low chapels in the corners of the cross, each with a pointed cap.
    for i in (-1,1):
        for j in (-1,1):
            x,y = 1.5*i,1.5*j
            f.block(x,y,.7,.86,.86,1.4,brick)
            f.block(x,y,1.41,.96,.96,.06,trim)
            for a,(p,q) in enumerate((((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1)))):
                o = [(x+.48*m,y+.48*n,1.44) for m,n in (p,q)]
                t = [(x+.02*m,y+.02*n,2.5) for m,n in (q,p)]
                glazed(f,*o,*t,5,6)
            for a in (0,pi/2):
                g = Corner(f,x,y,0,a)
                lancet(g,0,-.43,.45,.34,.72,'amber')
    over = half+.13
    for a in range(4):
        g = Corner(f,0,0,0,a*pi/2)
        # Both pitches of this arm, from the gable to the crossing.
        for s in (-1,1):
            e,t = (s*over,-arm-.06,eave-.1),(0,-arm-.06,ridge)
            E,T = (s*over,0,eave-.1),(0,0,ridge)
            glazed(g,*((e,E,T,t) if s>0 else (E,e,t,T)),12,13,2*a)
        g.tube((0,-arm-.05,ridge),(0,0,ridge),.04,copper,n=5)
    f.vertical(0,0,ridge-.35,ridge+.35,.2,copper,n=8)
    lathe(f,0,0,[(ridge+.35,.26),(ridge+.42,.17),(ridge+1.75,.012)],copper,8)
    # The tower: brick with stone corners, a clock, a belfry, then the tiled needle.
    x,y,w,top = 2.75,1.55,1.16,3.85
    f.block(x,y,.16,w+.16,w+.16,.32,weathered)
    f.block(x,y,top/2,w,w,top,brick)
    for z in (1.15,2.3,top-.05):
        f.block(x,y,z,w+.08,w+.08,.07,trim)
    for i in (-1,1):
        for j in (-1,1):
            f.block(x+.53*i,y+.53*j,1.6,.2,.2,3.2,brick)
            f.block(x+.53*i,y+.53*j,3.22,.25,.25,.06,trim)
            pinnacle(f,x+.5*i,y+.5*j,top,1.15,detail=False)
    for a in range(4):
        g = Corner(f,x,y,0,a*pi/2)
        polygon(g,[(-.4,top-.02),(.4,top-.02),(0,top+.72)],-.53,.3,brick)
        for s in (-1,1):
            g.tube((.43*s,-.545,top-.02),(0,-.545,top+.78),.035,trim,n=4)
        for t in (-1,1):
            lancet(g,.2*t,-w/2,2.42,.26,1.0,'smoke')
        lancet(g,0,-w/2,.5,.34,.6,'honey')
        lancet(g,0,-w/2,1.32,.3,.8,'smoke')
        g.tube((0,-.55,top+.2),(0,-.56,top+.2),.16,'opal',n=14)
        archivolt(g,0,-.575,top+.2,.15,.15,.035,.03,trim,14,0,2*pi)
    levels = 17
    for j in range(levels):
        (z0,r0),(z1,r1) = ((top+.05+3.75*t,.6*(1-t)+.012) for t in (j/levels,(j+1)/levels))
        for i in range(8):
            p,q = ((i+.5)*pi/4,(i+1.5)*pi/4)
            m = 'Zsolnay cream' if j%4==3 else ('Zsolnay green','Zsolnay amber')[(i+j//4)%2] if j%4!=1 else 'Zsolnay rust'
            f.face([(x+r0*cos(p),y+r0*sin(p),z0),(x+r0*cos(q),y+r0*sin(q),z0),(x+r1*cos(q),y+r1*sin(q),z1),(x+r1*cos(p),y+r1*sin(p),z1)],m)
    lathe(f,x,y,[(top+3.72,.05),(top+3.8,.075),(top+3.88,.03),(top+4.2,.012)],gilt,8)
    f.vertical(x,y,top+4.1,top+4.19,.06,gilt,n=8)
    b.draw('Szilágyi Dezső téri templom',0,0,0)
    lamp_wash('Brick church',(u+.6,v-5.2,.7),(u+.8,v+.2,2.6),1.6,62.,'ffc182')


def builders_fountain(f,u,v):
    """The master builder in medieval dress on the fountain of the square."""
    lathe(f,u,v,[(0,1.),(.07,1.),(.08,.9),(.24,.86),(.27,.92),(.3,.92)],weathered,16)
    lathe(f,u,v,[(.3,.8),(.305,.8)],'5f9fb4',16)
    lathe(f,u,v,[(.3,.3),(.62,.26),(.66,.34),(.72,.34),(.74,.24),(1.05,.2),(1.1,.28),(1.15,.28)],ashlar,8)
    g = Corner(f,u,v,1.15,-2.2)
    for z,Z,r,R in ((0,.42,.13,.09),(.38,.62,.1,.13),(.63,.76,.06,.07),(.74,.83,.1,.03)):
        g.vertical(0,0,z,Z,r,'Tarnished bronze',R,8)
    g.tube((.03,.12,.58),(.18,.1,.36),.035,'Tarnished bronze',n=5)
    g.tube((.2,-.02,.3),(.2,.2,.42),.02,'Tarnished bronze',n=4)
    for k in range(4):
        a = k*pi/2+pi/4
        f.tube((u+.3*cos(a),v+.3*sin(a),.55),(u+.55*cos(a),v+.55*sin(a),.32),.02,'d8ecf0',.03,n=4)


def bed(f,ring,tones,step=.2,height=.17):
    """Flowers inside an outline in the frame f."""
    xs,ys = zip(*ring)
    n = len(ring)
    y = min(ys)+step/2
    while y<max(ys):
        x = min(xs)+step/2
        while x<max(xs):
            u,v = x+wood_.uniform(-.4,.4)*step,y+wood_.uniform(-.4,.4)*step
            inside = sum((ring[i][1]>v)!=(ring[(i+1)%n][1]>v) and u<(ring[(i+1)%n][0]-ring[i][0])*(v-ring[i][1])/(ring[(i+1)%n][1]-ring[i][1])+ring[i][0] for i in range(n))%2
            if inside:
                p = f.at(u,v)
                blossom(xyz(p[0],p[1],hill(p[1])+.03),height,wood_.choice(tones))
            x += step
        y += step


def square():
    """The café on the square, the fountain, flower beds, and the walk along the quay."""
    group('14  •  Kávéház a téren')
    b = city_parts()
    f = on(b)
    builders_fountain(f,24.4,-54.9)
    # A glazed pavilion with a striped awning. Its tables look back at the church and up to the castle.
    g = on(b,31.2,-51.55,0)
    g.block(0,0,.06,4.5,1.5,.12,weathered)
    g.block(0,.05,.56,4.3,1.3,.9,paint)
    for k in range(8):
        g.block((k-3.5)*.53,-.61,.55,.42,.03,.72,('honey','amber','honey','cool')[k%4])
    for k in range(2):
        g.block(2.16,(k-.5)*.6,.55,.03,.44,.72,'honey')
    g.block(0,.05,1.05,4.7,1.7,.09,'Pest green')
    g.block(0,.05,1.13,4.2,1.2,.08,paint)
    for k in range(17):
        x = (k-8)*.27
        g.face([(x-.135,-.8,1.),(x-.135,-1.5,.74),(x+.135,-1.5,.74),(x+.135,-.8,1.)],'c4392f' if k%2 else 'fbf3e2')
        g.face([(x-.135,-1.5,.74),(x-.135,-1.5,.66),(x+.135,-1.5,.66),(x+.135,-1.5,.74)],'c4392f' if k%2 else 'fbf3e2')
    for j,(v,n) in enumerate(((-53.75,5),(-54.95,6),(-56.15,5))):
        for k in range(n):
            u = 28.35+1.2*k+.6*(n==5)+crowd.uniform(-.1,.1)
            table(f,u,v,.03,crowd.choice((2,3,3,4)),a=crowd.uniform(0,1.5))
            parasol(f,u+.02,v+.02,.03,.47,.82,*(('c4392f','fbf3e2') if (j+k)%2 else ('fbf3e2','fbf3e2')))
    for u,v,t in ((30.4,-53.1,-1.5),(33.7,-54.3,2.6),(29.5,-55.6,.4)):
        person(f,u,v,.03,t,'walk',top='fbf8f0',legs='293445')
    for (u,v),(U,V) in (((27.7,-52.9),(27.5,-57.)),((27.5,-57.),(35.2,-57.)),((35.2,-57.),(35.,-52.9))):
        f.vertical(u,v,.0,1.62,.022,'iron',n=5)
        bulbs(f,(u,v,1.6),(U,V,1.6),max(8,round(hypot(U-u,V-v)/.36)),.13)
    f.vertical(35.,-52.9,0,1.62,.022,'iron',n=5)
    b.draw('Kávéház • terasz',0,0,0)
    glow('Café',f,31.2,-55.,1.5,3.4,.3,'ffbe73')


def walk(d):
    """Centre of the garden walk from the lower edge up to the café."""
    return -4.7-1.1*cos((d+72.)/7.)


def garden_edge(d):
    """Where the lawn right of the walk meets the terraced garden and the house with the roof terrace."""
    return min(-1.75,-4.45+.35*max(0.,-74.-d))


def quayside():
    """Paving, lawns, the tram line and the road, painted on the ground of the near bank."""
    group('14  •  Bem rakpart')
    for side in (-1,1):
        lion(bridge+side*1.697,buda-1.413,0,1.)
        lion(bridge+side*1.873,-.36,pi,.792)
    for a,b in [(4.05,bridge-1.549),(bridge+1.549,53.077)]:
        rail(a,b,buda-.166,'Cast iron')
    for j in range(-4,10):
        u = bridge+2.233+j*3.17+{-3:.431,7:.592}.get(j,0)
        if abs(u-bridge)>1.42:
            standard(u,buda-.314,.016,1.078,turn=0,power=.96*(j%3!=1))
    b,r = city_parts(),Random(2705)
    for j in range(4):
        y = buda-.95-j*.561
        for i in range(-19,60):
            x = bridge+i*.714+.365*(j%2)
            if abs(x-bridge)>1.687:
                at = [bank(x+s*.344,y+t*.268) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
                b.face([(*p,.022) for p in at],r.choice(('Promenade flags','Buda paving','Promenade flags')))
    patch(b,bank,bridge-1.3,bridge+1.3,-49.3,buda-.66,.024,'Promenade cobbles')
    patch(b,bank,-14.,84.,-49.3,-47.15,.02,'Promenade cobbles')
    for v in (-49.38,-47.07):
        patch(b,bank,-14.,84.,v-.08,v+.08,.028,'Course cap')
    # Two lines of rails in worn setts, level with the walk.
    patch(b,bank,-14.,84.,-46.85,-45.2,.016,'Concrete sleeper')
    for v in (-45.62,-46.25):
        for s in (-1,1):
            patch(b,bank,-14.,84.,v+.15*s-.022,v+.15*s+.022,.034,'Running rail')
    patch(b,bank,12.,38.6,-61.5,-49.5,.02,'Promenade flags')
    patch(b,bank,38.6,43.6,-55.6,-49.5,.02,'Promenade flags')
    for u in (25.2,40.9):
        for k in range(6):
            patch(b,bank,u-.55,u+.55,-49.12+.33*k,-48.95+.33*k,.03,paint)
    # Lawns with a gravel edge.
    for at,u0,u1,v0,v1 in ((bank,34.9+.9,38.4,-54.9,-50.3),(bank,20.2,23.,-60.6,-57.),(bank,44.2,71.,-55.6,-50.3),(lane,-7.4,-2.5,9.4,19.6)):
        patch(b,at,u0-.22,u1+.22,v0-.22,v1+.22,.03,'Garden track',1.2)
        patch(b,at,u0,u1,v0,v1,.044,'Buda lawns',1.2)
    # The garden between the old houses and the steps, on both sides of its walk.
    rows = [-73.4-.8*i for i in range(30)]
    for lo,hi,z,m in ((lambda d: -10.1,garden_edge,.026,'Garden track'),(lambda d: -9.9,lambda d: walk(d)-.7,.042,'Buda lawns'),
                      (lambda d: walk(d)+.7,lambda d: max(walk(d)+.72,garden_edge(d)-.2),.042,'Buda lawns')):
        for d,D in zip(rows,rows[1:]):
            for i in range(5):
                q = [(lo(e)+(hi(e)-lo(e))*k/5,e,hill(e)+z) for e,k in ((D,i),(D,i+1),(d,i+1),(d,i))]
                b.face(q,m)
    b.draw('Ground cover • Buda paving',0,0,0)
    # The line keeps to the quay, its wires on arms from the kerb.
    b = city_parts()
    f = on(b)
    k = 1.16
    for v in (-45.62,-46.25):
        f.tube((-10.,v,wire_z*k),(70.,v,wire_z*k),.008,'Cast iron',n=4)
    for i in range(12):
        u = 1.6+5.6*i
        if abs(u-bridge)>1.6:
            f.vertical(u,-46.95,0,1.42,.034,'Cast iron',.022,6)
            f.tube((u,-46.95,wire_z*k+.02),(u,-45.5,wire_z*k+.02),.018,'Cast iron',n=4)
            f.tube((u,-46.95,1.4),(u,-45.8,wire_z*k+.03),.01,'Cast iron',n=4)
    b.draw('Villamos • budai felsővezeték',0,0,0)
    tram(35.4,-45.62,k)
    # The stop at the foot of the steps.
    b = city_parts()
    f = on(b,41.6,-44.75)
    f.block(0,.12,1.06,1.7,.6,.04,'Ganz yellow')
    f.block(0,.36,.55,1.6,.02,.7,'Coach light')
    for s in (-1,1):
        f.vertical(.8*s,.36,0,1.05,.022,'Cast iron',n=5)
        f.vertical(.8*s,-.1,0,1.05,.018,'Cast iron',n=5)
    f.block(-.1,.22,.18,1.2,.14,.03,wood)
    for x,y,t in ((-.4,.2,-1.6),(.1,.2,-1.4)):
        person(f,x,y,.0,t,'chair')
    for x,y,t in ((-1.2,-.1,-2.),(1.1,-.1,-1.),(1.45,.1,-1.4),(.55,-.2,-1.7),(-1.6,.1,-1.2)):
        person(f,x,y,.02,t)
    b.draw('Villamos • megálló',0,0,0)


def patch(b,at,u0,u1,v0,v1,z,m,step=2.4):
    """A flat piece of paving or lawn that follows the ground."""
    nu,nv = max(1,round((u1-u0)/step)),max(1,round((v1-v0)/step))
    def p(i,j):
        x,d = at(u0+(u1-u0)*i/nu,v0+(v1-v0)*j/nv)
        return x,d,hill(d)+z
    for i in range(nu):
        for j in range(nv):
            b.face([p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)],m)


# --- The street of steps and the houses ---
def staircase():
    group('14  •  Lépcső a Dunához')
    b = city_parts()
    f = Corner(b,*stair[:2],0,stair[2])
    def slope(v):
        return hill(lane(0,v)[1])
    n,first,run = 57,-4.6,.5
    for i in range(n):
        v = first+run*i
        z = slope(v+run/2)+.07
        f.block(0,v+run/2,z-.3,3.9,run,.6,('Promenade flags','Course cap')[i%2])
        f.block(0,v+.03,z+.004,3.86,.05,.01,'Danube ashlar')
    def sweep(u,w,z0,z1,m,v0,v1,step=1.):
        k = max(1,round((v1-v0)/step))
        rings(f,[[(u-w/2,v,slope(v)+z0),(u-w/2,v,slope(v)+z1),(u+w/2,v,slope(v)+z1),(u+w/2,v,slope(v)+z0)]
                 for v in (v0+(v1-v0)*j/k for j in range(k+1))],m)
    end = first+run*n
    for s in (-1,1):
        sweep(2.06*s,.2,-.1,.36,'Danube ashlar',first,end)
        sweep(2.06*s,.27,.36,.42,'Course cap',first-.03,end+.03)
        for i in range(8):
            v = first+1.4+3.6*i+(1.2 if s>0 else 0)
            if v<end:
                x,d = lane(2.06*s,v)
                standard(*local(x,d),slope(v)+.42,1.12,turn=stair[2],power=.95*((i+(s>0))%2))
    sweep(0,.03,.5,.53,'Cast iron',first+.2,end-.2)
    for i in range(28):
        v = first+.3+1.04*i
        f.vertical(0,v,slope(v)+.05,slope(v)+.51,.014,'Cast iron',n=5)
    b.draw('Lépcső • fokok és mellvéd',0,0,0)
    b = city_parts()
    f = Corner(b,*stair[:2],0,stair[2])
    r = Random(77)
    for i in range(20):
        v,s = first+3.6+1.24*i,r.choice((-1,1))
        party(f,s*r.uniform(.5,1.5),v,slope(v)+.075,(pi/2 if r.random()<.6 else -pi/2)+r.uniform(-.2,.2),r.choice((1,1,2,2,3)))
    for u,v in ((-1.4,9.),(1.3,17.6)):
        chat(f,u,v,slope(v)+.075,3)
    dog(f,.9,12.3,slope(12.3)+.075,1.3)
    b.draw('Lépcső • járókelők',0,0,0)


def home(x,d,w,l,h,a,wall,roof,tile,rise=1.1,**more):
    """A house whose floor lies on the lowest corner of its plot."""
    look = dict(floors=max(2,round(h/.86)),bays=max(2,round(w/.92)),detail=2)
    look.update(more)
    z = min(hill(d+.5*(i*w*sin(a)+j*l*cos(a))) for i in (-1,1) for j in (-1,1))-.04
    city_house(x,d,z,w,l,hill(d)+h-z,wall,roof,a,roof_h=rise,roof_mat=tile,seed=round(97*x-31*d),**look)


def houses():
    group('14  •  Víziváros')
    clay,old,pale = tiles
    # Rows along the river on the left, houses along the steps on the right.
    for u,v,w,l,h,wall,roof,tile,more in (
            (6.3,-53.6,4.4,3.6,2.5,'ochre','hip',old,{}),
            (22.2,-66.9,4.1,3.9,2.3,'ochre','gable',clay,dict(dormers=3)),
            (26.8,-66.4,4.4,3.7,2.7,'cream','hip',old,{}),
            (31.4,-67.1,4.2,3.8,2.2,'rose','gable',pale,dict(dormers=2,shutters=True)),
            (25.4,-73.2,4.6,3.9,2.5,'sage','hip',clay,{}),
            (30.2,-73.5,4.3,3.8,2.9,'white','gable',old,dict(dormers=3)),
            (35.1,-73.,4.6,3.7,2.1,'ochre','gable',clay,dict(dormers=0,shutters=True)),
            (29.6,-79.8,4.4,3.9,2.4,'rose','hip',pale,{}),
            (34.3,-79.7,4.2,3.9,2.8,'blue','gable',clay,dict(dormers=3)),
            (39.1,-79.2,4.5,3.8,2.2,'cream','hip',old,{}),
            (34.2,-86.4,4.6,4.,2.6,'ochre','gable',old,{}),
            (39.2,-86.2,4.4,4.,2.4,'sage','hip',clay,{}),
            (44.,-85.9,4.4,4.,2.6,'white','gable',pale,{})):
        home(*bank(u,v),w,l,h,axis,wall,roof,tile,**more)
    for u,v,w,l,h,wall,roof,tile,more in (
            (4.7,2.4,4.6,4.2,2.5,'rose','gable',clay,dict(dormers=2)),
            (4.7,7.2,4.4,4.2,2.9,'ochre','gable',old,dict(dormers=2,shutters=True)),
            (4.7,11.7,4.2,4.1,2.4,'sage','gable',pale,dict(dormers=2))):
        home(*lane(u,v),w,l,h,stair[2]-pi/2,wall,roof,tile,**more)
    for u,v,w,l,h,wall,roof,tile in ((9.9,-1.,4.5,4.6,2.3,'cream','hip',old),(9.8,4.9,4.4,4.6,2.6,'white','gable',clay),
                                     (14.7,1.2,4.4,4.6,2.4,'blue','hip',pale),(14.8,7.1,4.5,4.6,2.2,'ochre','gable',old),
                                     (19.5,3.4,4.4,4.6,2.5,'rose','hip',clay),(4.8,-3.2,4.4,5.2,2.4,'cream','hip',clay)):
        home(*lane(u,v),w,l,h,stair[2],wall,roof,tile)


def roof_terrace(u,v):
    """A flat roof next to the steps: tables under parasols, a pergola with bulbs and vines, guests at the parapet."""
    group('14  •  Tetőterasz')
    x,d = lane(u,v)
    w,l,h = 5.4,5.4,2.2
    home(x,d,w,l,h,stair[2],'cream','flat','Course cap',.1,shutters=True,bays=5)
    top = hill(d)+h+.12
    b = city_parts()
    f = Corner(b,x,d,top,stair[2])
    f.block(0,0,.03,w-.2,l-.2,.05,wood)
    for s in (-1,1):
        f.block(0,s*(l/2-.05),.13,w+.1,.14,.3,'cream')
        f.block(0,s*(l/2-.05),.295,w+.18,.2,.05,'Course cap')
        f.block(s*(w/2-.05),0,.128,.14,l-.2,.296,'cream')
        f.block(s*(w/2-.05),0,.29,.2,l-.26,.05,'Course cap')
    z = .056
    for i,(p,q) in enumerate(((-1.75,-1.7),(-.5,-1.75),(.75,-1.7),(-1.15,-.55),(.15,-.5))):
        table(f,p,q,z,(4,3,4,3,2)[i],a=i*.8)
        parasol(f,p+.02,q+.02,z,.52,.86,*(('fbf3e2','fbf3e2') if i%2 else ('e9b44c','fbf3e2')))
    # The pergola stands on the river side.
    for p in (-2.35,-.85,.65):
        for q in (.75,2.3):
            f.vertical(p,q,z,1.05,.035,wood,n=5)
    for q in (.75,2.3):
        f.block(-.85,q,1.07,3.3,.07,.06,wood)
    for k in range(9):
        f.block(-2.4+.39*k,1.52,1.125,.05,1.8,.05,wood)
    for q in (.75,1.52,2.3):
        bulbs(f,(-2.35,q,1.02),(.65,q,1.02),9,.05)
    f.block(-.85,1.95,.24,2.2,.3,.05,'c99a63')
    f.block(-.85,2.16,.36,2.2,.06,.24,'c99a63')
    f.block(-.85,1.3,.2,1.7,.36,.03,'c99a63')
    for s in (-1,1):
        f.block(-.85+.7*s,1.3,.11,.05,.3,.18,wood)
        f.block(-.85+.9*s,1.95,.13,.06,.28,.2,wood)
    for p in (-1.6,-1.1,-.4,.1):
        person(f,p,1.95,z-.02,-pi/2+crowd.uniform(-.2,.2),'chair')
    # The way up, a chimney, loungers.
    f.block(1.95,1.75,.5,1.1,1.3,.95,'white')
    f.block(1.95,1.75,.99,1.24,1.44,.06,'Course cap')
    f.block(1.95,1.09,.38,.42,.03,.66,'honey')
    f.block(1.7,2.1,1.3,.24,.24,.6,'brick')
    f.block(1.7,2.1,1.62,.3,.3,.05,'Course cap')
    for k,m in enumerate(('e9dfc8','d98b5f')):
        g = Corner(f,1.55+.55*k,-.3,z,pi/2+.1)
        g.block(.05,0,.07,.46,.2,.02,m)
        g.tube((-.16,0,.08),(-.3,0,.22),.07,m,n=4)
        person(g,-.02,0,.07,0,'lie')
    for p,q,t in ((2.,-2.35,-1.4),(1.6,-2.32,-1.7),(-2.35,-.2,2.9),(-2.35,.15,3.3),(1.2,.55,2.),(1.45,.75,-2.4),(1.05,.85,-.8),(2.3,.6,.4)):
        person(f,p,q,z,t,'lean' if abs(p)>2.2 or q<-2 else 'stand')
    person(f,.1,.25,z,-1.4,'walk',top='fbf8f0',legs='293445')
    for p,q in ((-2.4,-2.4),(2.4,-1.2),(-2.4,.6),(1.2,2.35),(2.4,.3)):
        lathe(f,p,q,[(z,.12),(z+.24,.17),(z+.26,.17)],'terracotta',9)
        at = f.at(p,q,z+.24)
        bush(at[0],at[1],.26,bloom=wood_.choice((16,18,14)),z=at[2])
    b.draw('Tetőterasz • vendégek',0,0,0)
    # Vines on the pergola.
    for k in range(26):
        at = f.at(-2.4+3.1*wood_.random(),.7+1.7*wood_.random(),1.14)
        spray(xyz(*at),.2,.07,vine,7,.16)
    glow('Roof terrace',f,-.6,-.6,1.15,2.6,.25,'ffbe73')


# --- Planes and gardens: a spray of small leaves at the end of every branch, the light ones on top ---
tints = ('5f9240','86b44e','abcc62','cfe482','7fa565','a1c278','c0d892','e2edbe','4f8242','6ea553','92c068','b8d67e','5d8a48','fbf4e6','f2c9d2','8fae62',
         'd8323c','f0923f','f0a7bb','f6cf52','b4cc6c')
linden,platan,chestnut,vine = (0,1,2,3),(4,5,6,7),(8,9,10,11),(12,15,20,6)


def leaf_tone(tone):
    """Leaves of the near trees let more of the low sun through."""
    m = foliage('Rakpart • '+tone,tone)
    for node in m.node_tree.nodes:
        if node.type=='MIX_SHADER':
            node.inputs[0].default_value = .47
    return m


crowns = Batch([leaf_tone(h) for h in tints])
twigs,wood_ = city_parts(),Random(5038)


def spray(p,w,h,tint,n,size=.2):
    """Leaves round the end of a branch, each about size metres long with two small ones beside it."""
    for j in range(n):
        a,u = 2.4*j+wood_.uniform(-.4,.4),wood_.uniform(-.9,1.)
        out,side = xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        end = p+out*w*sqrt(1-.8*u*u)*wood_.uniform(.72,1.08)+up*h*u
        way = (out*.8+side*wood_.uniform(-.7,.7)+up*wood_.uniform(-.55,.45)).normalized()*size*wood_.uniform(.75,1.2)
        shade = tint[1:] if u>.02 else tint[:2]
        base,t = end-way,way.cross(up).normalized()*size*wood_.uniform(.2,.28)
        mid = base.lerp(end,.5)+up*.07*size
        crowns.face([base,mid-t,end,mid+t],wood_.choice(shade))
        for s in (-1,1):
            q = p.lerp(end,wood_.uniform(.45,1.1))
            e = q+(out*.3+side*.5*s+up*wood_.uniform(-.3,.3)).normalized()*size*.72
            t = (e-q).cross(up).normalized()*size*.17
            m = q.lerp(e,.55)+up*.05*size
            crowns.face([q,m-t,e,m+t],wood_.choice(shade))


def tree(x,d,h,tint=platan,wide=1.,ends=46,n=9,low=.34):
    """A broad crown of separate clouds on a forked trunk."""
    z = hill(d)
    row = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.45*h),.026*h,'Plane bark',.016*h,7)
    for j in range(ends):
        t,a = (j+.5)/ends,2.4*j+wood_.uniform(-.2,.2)
        w = wide*h*.33*sin(pi*(.22+.71*t))*(1. if j%3 else .5)*wood_.uniform(.9,1.1)
        c = x+w*cos(a),d+w*sin(a),z+h*(low+.04+(.87-low)*t)
        if j%3==1:
            twigs.tube((x,d,z+(low+.05)*h),c,.012*h,'Plane bark',.003*h,4)
        spray(xyz(*c),.125*h*wide**.5,.1*h,tint,n,.045*h+.07)
    for j in range(64):                                  # broad leaves in the shade close the gaps
        a,t = 2.4*j,(j+.5)/64
        w = .26*wide*h*sin(pi*(.16+.74*t))*wood_.uniform(.2,1.)
        size = .052*h
        p = xyz(x+w*cos(a),d+w*sin(a),z+h*(low+.06+(.8-low)*t))
        out,side = xyz(cos(a),sin(a),0)*size,xyz(-sin(a),cos(a),wood_.uniform(-.5,.5))*.72*size
        crowns.face([p-out,p-side+up*.4*size,p+out-up*.4*size,p+side+up*.4*size],wood_.choice(tint[:2]))
    row.finish()


def bush(x,d,r,tint=chestnut,bloom=None,z=None):
    """A round shrub, in flower if bloom names a tint."""
    z = hill(d) if z is None else z
    row = TreeSpan(x,d,z,crowns)
    for j in range(7):
        a,w = 2.4*j,r*.66*sqrt((j+.3)/7)
        spray(xyz(x+w*cos(a),d+w*sin(a),z+r*(.72-.5*(w/r)**2)),.44*r,.42*r,tint,8,.07+.14*r)
    if bloom:
        for j in range(round(20+60*r)):
            a,e = 2.4*j,wood_.uniform(.1,1.35)
            p = xyz(x+r*1.02*cos(a)*cos(e),d+r*1.02*sin(a)*cos(e),z+r*(.3+.86*sin(e)))
            s,t = xyz(.045,0,0),xyz(0,.018,.04)
            crowns.face([p-s,p-t,p+s,p+t],bloom)
    row.finish()


def blossom(p,h,bloom):
    """A garden flower: three blades and two heads turned to the walk."""
    for k in range(3):
        a = wood_.uniform(0,pi)
        s = xyz(cos(a),sin(a),0)
        tip = p+up*h*wood_.uniform(.7,1.)+s*h*wood_.uniform(-.4,.4)
        crowns.face([p-s*.016,p.lerp(tip,.55)+s*.03,tip,p.lerp(tip,.55)-s*.03],wood_.choice((1,2,9,10)))
    for k in range(2):
        q = p+up*h*wood_.uniform(.8,1.12)+xyz(wood_.uniform(-.06,.06),wood_.uniform(-.05,.05),0)
        s,t = xyz(wood_.uniform(.034,.05),0,0),xyz(0,.022,wood_.uniform(.034,.05))
        crowns.face([q-s,q-t,q+s,q+t],bloom)


def planting():
    group('14  •  Platánok')
    for u,v,h,tint,wide in ((25.3,-43.5,2.5,platan,.95),(30.8,-43.6,2.8,platan,1.),(51.8,-43.5,2.6,platan,1.),(57.6,-43.6,2.8,platan,.95),(63.5,-43.5,2.6,platan,1.),
                            (6.6,-43.5,2.5,platan,1.),(13.2,-43.6,2.4,platan,.9),(1.2,-43.5,2.6,platan,1.),
                            (37.,-51.6,2.7,linden,.95),(36.7,-53.9,2.3,linden,1.),(46.6,-52.,2.8,platan,1.),(49.2,-54.3,2.5,linden,.95),(55.6,-51.4,2.9,platan,1.),(61.,-53.8,2.7,linden,1.),
                            (21.1,-58.2,2.8,chestnut,1.05),(22.2,-60.,2.3,linden,.95),(26.4,-60.9,2.7,platan,1.),(12.2,-57.8,2.6,linden,1.)):
        tree(*bank(u,v),h,tint,wide)
    for u,v,h,tint in ((-3.9,17.6,2.3,linden),(-6.4,14.4,2.7,chestnut),(-3.6,11.4,2.1,linden),(7.4,15.8,2.5,platan),(12.4,10.6,2.7,linden),(12.2,4.1,2.4,chestnut)):
        tree(*lane(u,v),h,tint)
    for x,d,h,tint in ((-9.2,-74.8,2.7,linden),(-8.6,-78.4,2.3,platan),(-9.3,-84.4,2.9,chestnut),(-6.9,-88.6,2.4,linden),(-2.6,-81.6,2.6,platan),(-2.4,-88.3,2.4,linden),(-9.1,-92.,2.7,platan)):
        tree(x,d,h,tint)
    b = city_parts()
    f = on(b)
    rose,mixed = (16,16,18,14),(16,17,19,18,13)
    bed(f,[(36.,-54.8),(38.3,-54.8),(38.3,-54.4),(36.,-54.4)],rose)
    bed(f,[(44.4,-50.9),(53.6,-50.9),(53.6,-50.45),(44.4,-50.45)],mixed)
    bed(f,[(57.4,-50.9),(66.,-50.9),(66.,-50.45),(57.4,-50.45)],rose)
    ring = [(24.4+1.5*cos(k*pi/8),-54.9+1.5*sin(k*pi/8)) for k in range(17)]+[(24.4+1.12*cos(k*pi/8),-54.9+1.12*sin(k*pi/8)) for k in range(16,-1,-1)]
    bed(f,ring,mixed,.17,.15)
    g = Corner(b,*stair[:2],0,stair[2])
    bed(g,[(-2.95,10.),(-2.55,10.),(-2.55,19.2),(-2.95,19.2)],mixed)
    h = Corner(b)
    for s,far in ((-1,(-75.,-81.,-86.,-94.)),(1,(-78.5,-83.,-84.5,-94.))):
        for d0,d1 in (far[:2],far[2:]):
            edge = [d0+(d1-d0)*k/8 for k in range(9)]
            bed(h,[(walk(e)+.78*s,e) for e in edge]+[(walk(e)+1.12*s,e) for e in edge[::-1]],rose if s<0 else mixed)
    for x,d,r_,bloom in ((-9.6,-80.9,.34,18),(-9.5,-82.,.3,13),(-9.4,-88.4,.36,13),(-7.2,-76.4,.3,18),(-2.3,-85.,.32,13),(-4.9,-95.2,.4,18)):
        bush(x,d,r_,bloom=bloom)
    for u,v,r_,bloom in ((-7.,18.8,.34,18),(-5.4,19.1,.3,13),(-7.1,10.4,.36,13),(-7.1,16.6,.3,None),(-5.2,9.9,.32,18)):
        bush(*lane(u,v),r_,bloom=bloom)


def finish_planting():
    twigs.draw('Crown clusters • ágak',0,0,0)
    crowns.flush('Crown clusters • rakpart')


outfits = ('507795','f1bd4e','375756','f9ecdc','b53926','867452','b68d66',
           '633643','2c425a','df5142','f2d7c5','51545b','387b88','695987')


def walkers():
    group('14  •  An afternoon by the river')
    r = Random(46771)
    promenades = []
    for j in range(42):
        u = (j-21)*1.496+r.uniform(-.483,.414)
        if abs(u-bridge)<1.497 or u<bend+.8:
            continue
        n = r.choice((1,2,2,3,3))
        # The outer walk lies between the railings and both tram tracks.
        promenades.append((*bank(u,r.uniform(-2.801,-2.693)),.022,n))
    for u in (-21.34,-19.147,-18.837,-16.314,-14.762,-12.883,-10.754,-8.374,-6.575,
              -4.771,-3.311,-1.571,-.734,.683,1.51,2.93,4.315,5.634,8.723,
              9.561,11.316,12.938,14.171,15.13,17.916,24.06,25.229,29.177):
        v = -.391 if abs(u)<2 else -1.06
        promenades.append((*bank(u,v),.006,r.choice((1,2,2,3))))
    strollers('Pest • promenades',1177,promenades,outfits,.267)
    bridge_paths = []
    for side in (-1,1):
        for j in range(17):
            v = bridge_ends[0]+1.26+2.26*j+r.uniform(-.626,.332)
            if min(abs(v-t) for t in portals)<1.812:
                continue
            for i in range(r.choice((1,1,2,2,3))):
                t = v+.211*i
                bridge_paths.append((*bank(bridge+side*1.013,t),deck_z(t)+.079,1))
    strollers('Lánchíd • foot traffic',1124,bridge_paths,outfits,.256)


def buda_life():
    """People on the near bank: on the walk, the squares and the lawns."""
    group('14  •  An afternoon in Buda')
    b,r = city_parts(),Random(415)
    f = on(b)
    for j in range(30):
        u = .8+j*2.05+r.uniform(-.5,.5)
        if abs(u-bridge)>2.7:
            party(f,u,-43.25-r.random()*1.25,.024,r.choice((0,0,pi))+r.uniform(-.15,.15),r.choice((1,2,2,2,3)))
    for u in (10.4,16.3,27.9,33.7,37.4,48.6,54.6,60.6):
        seat(f,u,-44.35,.022,pi/2,r.choice((1,2,2)))
    for u,t in ((9.,0),(14.8,pi),(29.4,0),(33.,0),(47.2,pi),(56.,0)):
        bicycle(f,u,-44.72,.024,t,r.choice(('c93f30','2d5f92','e9b53a','3f7f6a')))
    for u,v,n in ((18.6,-56.4,3),(26.3,-51.6,3),(22.6,-52.6,2),(26.9,-58.6,3),(33.4,-58.7,4),(37.2,-56.9,2),(41.2,-52.8,3),(42.6,-51.,2),(15.6,-57.2,2),(30.2,-59.6,2)):
        chat(f,u,v,.024,n)
    for u,v,a,n in ((19.4,-54.6,.3,2),(20.6,-51.2,1.5,2),(24.9,-49.9,.1,2),(23.,-58.6,2.4,3),(28.6,-58.4,3.,2),(35.6,-59.6,.4,2),(39.6,-54.2,1.9,3),(40.9,-50.3,1.6,2),(38.9,-51.,.2,1),(31.9,-60.4,3.3,3),(17.,-59.6,.7,2),
                    (25.2,-48.3,1.6,2),(40.9,-48.4,1.6,3)):
        party(f,u,v,.028,a,n)
    for u,v,a in ((26.6,-53.4,pi+.3),(22.2,-54.4,.2),(24.2,-57.3,pi/2),(44.05,-52.6,pi),(35.55,-52.4,pi)):
        seat(f,u,v,.024,a,2)
    for u,v,n in ((45.9,-53.9,3),(47.9,-52.6,2),(51.2,-52.4,3),(52.6,-54.4,2),(54.2,-53.4,3),(57.8,-52.6,3),(59.2,-54.6,2),(63.,-52.2,3),(65.,-54.2,2)):
        blanket(f,u,v,.05,r.uniform(0,3),n)
    for u,v,a in ((47.3,-54.6,1.),(56.2,-54.4,2.4),(34.5,-57.9,.4),(19.8,-43.9,.2)):
        dog(f,u,v,.03,a,r.choice(('8a5a34','e9dfc8','3b332c')))
    g = Corner(b,*stair[:2],0,stair[2])
    for u,v,n in ((-5.2,12.6,3),(-4.4,15.4,2),(-6.2,17.4,3)):
        at = lane(u,v)
        blanket(g,u,v,hill(at[1])+.05,r.uniform(0,3),n)
    h = Corner(b)
    for x,d,n in ((-7.6,-81.,3),(-8.2,-86.4,3),(-7.4,-91.4,2),(-6.9,-78.9,2),(-3.1,-84.6,2),(-2.9,-91.,3)):
        blanket(h,x,d,hill(d)+.05,r.uniform(0,3),n)
    for d,a,n in ((-75.4,1.5,2),(-78.2,-1.6,2),(-81.6,1.4,3),(-85.,-1.7,1),(-87.6,1.5,2),(-90.6,1.6,3),(-93.6,-1.5,2)):
        party(h,walk(d)+r.uniform(-.2,.2),d,hill(d)+.035,a,n)
    for d,s in ((-79.8,-1),(-83.8,1),(-90.,-1)):
        seat(h,walk(d)+.6*s,d,hill(d)+.035,0 if s<0 else pi,2)
    dog(h,walk(-82.6)+.3,-82.6,hill(-82.6)+.035,1.5,'3b332c')
    for d,a,n in ((-71.6,1.6,2),(-74.6,-1.5,3),(-79.6,1.5,2),(-84.,1.6,2),(-88.6,-1.6,1)):
        party(h,-10.9+r.uniform(-.3,.3),d,hill(d)+.01,a,n)
    bicycle(h,-10.6,-77.2,hill(-77.2)+.01,1.6,'2d5f92')
    seat(g,-3.3,13.2,hill(lane(-3.3,13.2)[1])+.05,pi,2)
    b.draw('Buda • járókelők',0,0,0)
    for u,v,a,m,cab in ((5.4,-47.75,0,'e9e4da',False),(15.2,-48.75,pi,'b3383a',False),(29.6,-47.7,0,'Ganz yellow',True),(47.6,-48.75,pi,'3f6f8f',False),(56.4,-47.75,0,'e9e4da',False),(66.,-48.7,pi,'Ganz yellow',True)):
        saloon('Rakpart • autók',*bank(u,v),.03,1.05,axis+a,m,taxi=cab)


parliament()
shore()
chain_bridge()
tramway()
embankment()
river_blocks()
horizon()
trees()
river_traffic()
quayside()
church(15.6,-53.4)
square()
staircase()
houses()
roof_terrace(-6.3,3.4)
planting()
finish_planting()
walkers()
buda_life()
