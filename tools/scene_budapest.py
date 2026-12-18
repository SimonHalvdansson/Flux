"""Budapest across the Danube. Parliament, Pest quays and the Chain Bridge.

The river has its own axes. u runs downstream, v runs from Buda towards
Pest and v=0 is the outer edge of Parliament's central projection. All
masonry, lamps, little boats and rails share this one coordinate system.
"""
from math import hypot, radians
from random import Random
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers, tricolour
from city_districts import District, ridge
from hillside import aim_camera, foliage, key, moments

pitch = 10.31
distance = focus*1.277
sight = radians(pitch)
aim_camera(xyz(0,-distance*cos(sight),1.78+distance*sin(sight)),pitch,301)
axis = radians(-35.3)
river = -.789
quay = -3.216
buda = -41.974


def rotate(x,d,a,u,v):
    return x+u*cos(a)-v*sin(a), d+u*sin(a)+v*cos(a)


def bank(u,v):
    return rotate(-1.476,.179,axis,u,v)


def place(b,label,u,v,z=0,a=0):
    return b.draw(label,*bank(u,v),z,axis+a)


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
        arch_stones(b,x,y-.043,spring,opening,rise,.056*bay,.277)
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


def shore():
    group('11  •  Danube')
    water(river,-74,21.3,38)
    for i,back in ((quay,1),(buda,-1)):
        def vertex(j,k):
            u = back*(j*4.39-75.04)
            v = i+back*k*3.24
            x,d = bank(u,v)
            return xyz(x,d,ground(d))
        grid_mesh('Road bed',35,27,vertex,'Pest paving' if back>0 else 'Buda paving')
        b = city_parts()
        b.block(0,.229*back,-.612,117,.493,1.142,'Danube ashlar')
        b.block(0,.08*back,-.806,117,.246,.302,'Running rail')
        b.block(0,.138*back,-.011,117,.389,.118,weathered)
        place(b,'Rakpart • river wall',0,i)


def ground(d):
    # Drop the last rows under the treeline. The quays stay level.
    return -.168*max(0,d-18.75)-.338*max(0,d-35)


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


def tram_body(u,turn):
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
    place(b,'Villamos • yellow carriage',u,track,.022,turn).scale = car_scale


def tram():
    group('10  •  Villamos')
    tram_body(tram_x+.951*car_scale[0],0)
    tram_body(tram_x-.951*car_scale[0],pi)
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
    place(b,'Villamos • gangway and pantograph',tram_x,track).scale = car_scale
    lamp('Tram headlights',xyz(*bank(tram_x+2.043*car_scale[0],track),.271),.951,.146,'ffc571')


def tramway():
    group('10  •  Pesti alsó rakpart')
    for a,end in [(-44.,bridge-1.365),(bridge+1.365,47.)]:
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
        b.tube((-44.,track+line,wire_z),(47.,track+line,wire_z),.008,'Cast iron',n=4)
    for i in range(-9,11):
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
        b.block(0,-.061-i*.116,(top-.94)*.5,1.661,.152,top+.94,'Course cap')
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
    for u in (-9.76,12.488,-23.978):
        stairs(u)
    for a,b in [(-37.698,-24.878),(-23.078,-10.66),(-8.86,11.588),
                (13.388,bridge-1.468),(bridge+1.468,39.413)]:
        rail(a,b,quay+.096,'Cast iron')
    for i in range(-39,44):
        if abs(i-bridge)<1.48:
            continue
        u = i+.18*sin(2.721*i)
        p.block(u,quay-.016,-.494,.103,.131,.951,'Danube ashlar')
        for v in (-.048,.008):
            p.block(u,quay+v,-.138,.126,.076,.056,weathered)
    for j in range(-10,13):
        x = 1.742+j*3.733
        if abs(x-bridge)>1.533 and not 3.041<x<7.3:
            x += {-7:-.582,-3:-1.328,3:.611}.get(j,0)
            standard(x,quay+.326,.02,.839,power=.87)
    for side in (-1,1):
        for k in (1,4,9,13,17,21,25,29,34,37):
            v = bridge_ends[0]+k*1.023
            if min(abs(v-t) for t in portals)>.841:
                standard(bridge+side*1.211,v,deck_z(v)+.072,
                         .769,turn=pi/2,power=.81)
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
        for i in range(6 if side>0 else 8):
            if side>0 and i==3:
                edge += 3.535
            if i<3:
                w = (2.293,2.405,1.991)[i] if side>0 else (2.758,2.961,2.695)[i]
            else:
                w = r.uniform(2.476,3.493)
            u = side*(edge+w/2)
            dep = r.uniform(1.814,2.416)
            v = r.uniform(1.716,2.237)
            h = r.uniform(1.924,2.503)
            if side>0 or i<4:
                pest_house(u,v,w,dep,h,(1,2,0,2,1,0)[i])
            else:
                x,d = bank(u,v)
                near_blocks.house(x,d,ground(d),w,dep,h,4,r.choice(town_walls),
                                  r.choice(town_roofs),axis,style='hip',bays=6,dormers=True)
            edge += w+r.uniform(.079,.194)


near_blocks = District('Lipótváros • blocks',707,.081)
suburbs = [near_blocks,
           District('Pest • inner district',708,.169),
           District('Pest • roofs',709,.265),
           District('Pest • rooftops in haze',710,.414)]


def city_blocks():
    group('12  •  Roofscape')
    for row in range(15):
        v = 5.317+3.211*row
        r = Random(1637+row)
        a = -.183+r.uniform(-1.07,1.07)
        for side in (-1,1):
            edge = a+side*.27 if row>=2 else side*12.632
            while abs(edge)<51:
                w = r.uniform(1.862,3.216)
                u = edge+side*w*.5
                edge += side*(w+r.uniform(.275,.719))
                y = v+r.uniform(-.142,.146)
                x,d = bank(u,y)
                if d>37.6 or abs(x)>31.76+max(0,d)*.092:
                    continue
                if 11.21<y<21.61 and 2.147<u<10.44:
                    continue
                if row==2 and abs(u)<11.884:
                    continue
                if y<10.173 and u>19.397 and abs(u-bridge)<2.59:
                    continue
                depth = r.uniform(1.689,2.419)
                z = ground(d+.52*hypot(w,depth))
                k = int(d>8)+int(d>16)+int(d>25)
                floors = r.randint(3,5)
                h = r.uniform(1.387,2.296)-k*.138+ground(d)-z
                angle = axis+r.uniform(-.086,.086)
                roof_style = r.choice(('hip','hip','gable','flat','hip','gable'))
                suburbs[k].house(x,d,z-.072,w,depth,h+.072,floors,r.choice(town_walls),
                                 r.choice(town_roofs),angle,style=roof_style,
                                 bays=r.randint(4,6),chimneys=r.randint(1,2),
                                 rise=r.uniform(.401,.651),dormers=k<2 and r.random()<.46)
    outskirts()


def outskirts():
    group('08  •  Beyond Pest')
    h = ridge('Pest plain',2901,47.,-3.393,.56,.39,('51645f','475456'),trees=164)
    ridge('Pest hills',2797,54.,-3.656,.552,.386,('585c79','516078'),trees=89)
    ridge('Gödöllő',2907,61.,-3.841,.801,.566,('586491','596893'),trees=27)
    district = District('Valley • distant terraces',887,.43)
    r = district.rng
    b = city_parts()
    for d in (43.46,45.367,46.943):
        x = -48.
        while x<48:
            w = r.uniform(.493,1.126)
            y = d+r.uniform(-.339,.349)
            z = h(x,y)-.388
            tall = r.uniform(.834,1.748)
            wall = r.choice(('e3bf9c','d7b18c','c39c83','bbc1bf','c3a49f'))
            tiles = r.choice(('986453','765755','725558','75565f','995748'))
            b.block(x,y,z+tall/2,w,.641,tall,wall)
            frieze(b,x,y,[(z+tall,w+.061,.709),(z+tall+.183,w-.181,.073)],tiles)
            for j in range(3):
                pane(b,x+(j-1)*.29*w,y-.325,z+tall-.175,.096,.103,
                     'honey' if r.random()<.193 else 'smoke')
            x += w+r.uniform(.089,.717)
    district.finish(b,0,0,0)


def basilica():
    """St Stephen's dome and its two square bell towers, above the eastern roofs."""
    group('12  •  Lipótváros • Basilica')
    district = District('Szent István-bazilika',315,.123)
    b = city_parts()
    x,d = bank(6.177,16.067)
    a = axis+.271
    m = 'eed6ae'
    roof_m = '6b7e75'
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
    district.finish(b,x,d,0,a)


leaf_tones = (('35432e','526528','829034','a9b845','dfbd45'),
              ('264730','47652a','72852f','95ab42','b8ac3c'),
              ('284238','36553c','607f33','809944','c2b53d'),
              ('534720','776726','9a8626','d1a536','eac24b'))
for colors in leaf_tones:
    for tone in colors:
        foliage('Plane leaf '+tone,tone)
leaf_haze = [District('Plane trees • inner Pest '+str(k),2182+k,.073+.071*k)
             for k in range(4)]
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
    x,d = bank(u,v)
    palette = ['Plane leaf '+tone for tone in leaf_tones[shade]]
    r = Random(round(771*u+569*v))
    b,crown = city_parts(),city_parts()
    if well:
        b.vertical(0,0,.006,.076,h*.147,weathered,n=12)
        b.vertical(0,0,.073,.083,h*.117,'earth',n=12)
    split = Vector((h*.019,0,h*.421))
    b.tube((0,0,-.067),split,h*.022,'Plane bark',h*.017,8)
    for i in range(8):
        a = i*2.398+r.uniform(-.368,.368)
        radial = Vector((cos(a),sin(a),0))
        w = (.176 if i<4 else .113 if i<7 else .013)*h*spread
        bend = split.lerp(split+radial*w,.527)+up*h*r.uniform(.069,.183)
        top = split+radial*w+up*h*(.156+i*.038)
        b.tube(split,bend,.013*h,'Plane bark',.008*h,5)
        b.tube(bend,top,.008*h,'Plane bark',.003*h,5)
        for j in range(2 if detail>0 else 1):
            t = j*pi+r.uniform(-.289,.273)+a+1.248
            center = top+h*Vector((.054*cos(t),.054*sin(t),r.uniform(-.062,.047)))
            radius = h*r.uniform(.117,.183)*spread
            leaf_clump(crown,center,radius,palette,r,detail)
    b.draw('Platanus • branches',x,d,ground(d))
    if d>8:
        ob = leaf_haze[min(3,int((d-8)/6.5))].finish(crown,x,d,ground(d))
    else:
        ob = crown.draw('Plane trees • riverfront',x,d,ground(d))
    ob['breeze'] = .32


def trees():
    group('12  •  Plane trees')
    r = Random(27782)
    for j,u in enumerate((-36.1,-33.4,-31.9,-29.6,-28.4,-25.7,-23.8,-22.7,
                          -20.9,-19.3,-16.4,-14.5,-13.1,-11.72,-9.09,-7.73,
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
    for j in range(10):
        v = 3.809+3.211*j
        for i in range(27):
            u = i*2.937-41.186+r.uniform(-.727,.727)
            x,d = bank(u,v)
            if abs(x)>30 or d>32.39 or abs(u)<12.85 and v<10.66:
                continue
            if 2.9<u<9.67 and 11.36<v<20.28 or abs(u-bridge)<2.386:
                continue
            plane(u,v,r.uniform(1.414,2.715),r.randrange(3),
                  r.uniform(.742,1.144),detail=0)
    for j,u in enumerate((3.621,5.764,9.418,11.234,14.035,16.229,17.736,18.721,
                          26.285,28.468,30.671,33.658,35.383,37.361,40.718,
                          43.493,45.758,49.671,51.927,54.65)):
        plane(u,buda-r.uniform(.41,.844),r.uniform(1.714,2.671),
              r.choice((0,0,1,2,3)),r.uniform(.89,1.133),detail=2,well=True)
        if j%3:
            plane(u+.714,buda-r.uniform(2.976,3.52),r.uniform(2.058,3.166),
                  r.choice((0,1,1,2,3)),r.uniform(.937,1.32),detail=2,well=True)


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


def river_traffic():
    group('13  •  Duna')
    excursion_boat(2.27,-9.73,.868,.239)
    excursion_boat(-17.044,-5.273,.658,pi,canopy=False)
    excursion_boat(30.248,-19.274,1.076,pi-.123)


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


surface('Promenade flags','d0c2aa',.77,texture=('a69789',(9,9,8),.008))
surface('Promenade cobbles','898889',.81,texture=('73696a',(13,12,9),.014))


def buda_quay():
    group('14  •  Clark Ádám tér')
    for side in (-1,1):
        lion(bridge+side*1.697,buda-1.413,0,1.)
        lion(bridge+side*1.873,-.36,pi,.792)
    for a,b in [(4.05,bridge-1.549),(bridge+1.549,53.077)]:
        rail(a,b,buda-.166,'Cast iron')
    for j in range(-4,10):
        u = bridge+2.233+j*3.17+{-3:.431,7:.592}.get(j,0)
        if abs(u-bridge)>1.42:
            standard(u,buda-.314,.016,1.078,turn=0)
    # Flagstones fan out from the bridge entrance. Individual setts are
    # carried in the ground chart with the pale curb surrounding the plaza.
    b,r = city_parts(),Random(2705)
    b.block(bridge,buda-10.235,.007,2.604,19.191,.02,'Promenade cobbles')
    b.block(bridge+6,buda-5.842,.008,57.,2.753,.021,'Promenade cobbles')
    for side in (-1,1):
        for x0,x1 in [(4.32,bridge-1.336),(bridge+1.336,54.718)]:
            b.block((x0+x1)/2,buda-5.842+side*1.38,.026,x1-x0,.172,.051,'Course cap')
        for y0,y1 in [(buda-4.455,buda-.657),(buda-19.882,buda-7.228)]:
            b.block(bridge+1.356*side,(y0+y1)/2,.026,.132,y1-y0,.046,'Course cap')
    for j in range(5):
        y = buda-1.285-j*.561
        for i in range(-19,48):
            x = bridge+i*.714+.365*(j%2)
            if abs(x-bridge)<1.687:
                continue
            b.block(x,y,.011,.689,.536,.022,r.choice(('Promenade flags','Buda paving')))
    for i in range(5):
        b.block(bridge+(i-2)*.491,buda-3.784,.019,.243,.582,.009,'Promenade flags')
    place(b,'Ground cover • Buda paving',0,0)


surface('Buda lawns','9f9d48',.73,texture=('53763c',(2,2,1),.019))
surface('Garden track','e0c794',.76,texture=('c0ae8f',(8,9,9),.014))
surface('Wine petal','d92d48',.69,glow=.103)
surface('Blush petal','ffc1ae',.64,glow=.221)


def jardin(a,b,v0,v1,seed):
    """A low lawn with a gravel border and two drifts of roses."""
    r = Random(seed)
    p = city_parts()
    mid = (a+b)/2
    width = b-a
    front = (v0+v1)/2
    dep = v1-v0
    for z,m,offset in [(.011,'Garden track',.393),(.024,'Buda lawns',0)]:
        block = []
        for x,y,t in ((a,v0,pi),(b,v0,pi*1.5),(b,v1,0),(a,v1,pi*.5)):
            for i in range(5):
                theta = t+i*pi/8
                q = .663+offset
                block.append((x+(.663 if x==a else -.663)+q*cos(theta),
                              y+(.663 if y==v0 else -.663)+q*sin(theta),z))
        panel(p,block,m)
    p.block(mid,front,.026,width,.413,.009,'Garden track')
    p.block(mid,front,.028,.583,dep,.009,'Garden track')
    place(p,'Ground cover • Danube garden',0,0)
    for j in range(2):
        x = mid+width*(j-.5)*.45
        v = v1-.717 if j else v0+.73
        b = city_parts()
        lathe(b,x,v,[(.024,1.397),(.086,1.396)],'earth',14,stretch=.332)
        place(b,'Ground cover • rose beds',0,0)
        b = city_parts()
        for i in range(117):
            t = i*pi*2.39996
            rr = sqrt(r.random())
            u,y = x+1.33*rr*cos(t),v+.416*rr*sin(t)
            top = (.246-.107*rr)*r.uniform(.799,1.236)
            b.vertical(u,y,.044,top,.031,'Plane leaf 526528',.116,5)
            b.vertical(u,y,top-.041,top+.011,.091,
                       r.choice(('Wine petal','Blush petal','Wine petal','Plane leaf 829034')),
                       .053,5)
        place(b,'Terrace flowers • Buda roses',0,0)['breeze'] = .29


def gardens():
    group('14  •  Buda gardens')
    r = Random(1164)
    strips = [(8.26,18.473),(24.066,36.477),(38.416,48.268),(50.731,63.275)]
    for i,(a,b) in enumerate(strips):
        mid = (a+b)/2
        jardin(a,b,-58.929,-51.161,i+713)
        for j in range(5):
            u = a+.453+(b-a-.913)*j/4
            plane(u,-50.083,r.uniform(1.937,2.663),r.randrange(3),
                  r.uniform(.918,1.127),well=True,detail=2)
        clusters = [(.81,-52.048),(.412,-53.751),(.693,-56.184),(.396,-57.716),
                    (.215,-53.442),(.317,-56.719),(.613,-56.914),(.727,-53.892),
                    (.917,-57.682),(.926,-53.293),(.114,-51.889)]
        for u,v in clusters:
            x = a+(u if i%2 else 1-u)*(b-a)+r.uniform(-.143,.143)
            y = v+r.uniform(-.114,.123)
            plane(x,y,r.uniform(1.927,3.671),r.choice((0,0,1,2,2,3)),r.uniform(.797,1.214))
        for side in (-1,1):
            standard(mid+side*1.901,-50.464,.019,1.193,double=True)
            standard(mid+side*2.961,-59.947,.017,1.227)


surface('Buda pantile','c86744',.69,texture=('873c2a',(12,21,7),.014))
surface('Vermilion tile','b9573c',.68,texture=('793327',(14,20,7),.009))
surface('Clay and moss','a0705c',.76,texture=('744941',(15,13,8),.011))
surface('Friary slate','5e6674',.61,texture=('323547',(6,14,8),.009))


def buda_house(u,v,width,depth,h,a,seed):
    """Low eaves on the near hillside. Chimney pots and the slight return
    of each dormer are most apparent in the lower corners of the tall crop."""
    r = Random(seed)
    b = city_parts()
    tone = r.choice(('Buda pantile','Vermilion tile','Friary slate','Clay and moss',
                     'Vermilion tile','Friary slate','Buda pantile'))
    wall = r.choice(town_walls)
    b.block(0,0,h/2,width,depth,h,wall)
    for z,w,m in ((.143,.066,weathered),(h*.464,.072,ashlar),
                  (h-.119,.081,weathered),(h-.03,.148,ashlar)):
        b.block(0,0,z,width+w,depth+w,.085,m)
    dx,dy = width/2,depth/2
    rise = r.uniform(.967,1.441)
    ridge_w = width-r.uniform(1.163,1.71)
    peak = h+rise
    frieze(b,0,0,[(h+.011,width+.296,depth+.28),(peak,ridge_w,.073)],tone)
    b.block(0,0,peak+.009,ridge_w+.087,.117,.083,tone)
    for side in (-1,1):
        for end in (-1,1):
            b.tube(((dx+.142)*side,(dy+.133)*end,h+.021),
                   (ridge_w*.5*side,0,peak+.018),.047,tone,n=6)
    for i in range(1,10):
        t = i/10
        w = (width+.297)*(1-t)+ridge_w*t
        y = (dy+.141)*(1-t)+.037*t
        z = h+.027+rise*t
        b.block(0,-y,z,w,.028,.029,tone)
    style = r.choice(('gable','arched','shed','bare','gable','shed'))
    bays = r.choice((2,3,4)) if style!='bare' else 0
    for i in range(bays):
        x = ridge_w*((i+.5)/bays-.5)
        y = -.692*dy
        b.block(x,y,h+.414,.477,.728,.583,wall)
        b.block(x,y-.371,h+.454,.293,.032,.342,r.choice(panes))
        b.block(x,y-.388,h+.455,.024,.038,.359,carving)
        if style=='gable':
            polygon(b,[(x-.239,h+.69),(x+.239,h+.69),(x,h+.923)],y-.361,.716,ashlar)
            frieze(b,x,y,[(h+.698,.626,.861),(h+.947,.047,.722)],'slate')
        elif style=='arched':
            arch(b,x,y-.367,h+.507,.47,.411,.229,ashlar,8)
            archivolt(b,x,y-.414,h+.689,.206,.192,.061,.806,'Friary slate',8)
        else:
            b.block(x,y+.132,h+.73,.582,1.09,.079,'Friary slate')
            b.block(x,y-.394,h+.68,.537,.063,.031,ashlar)
    for side in r.choice(((-1,),(-1,1),(1,))):
        x = side*dx*r.uniform(.376,.594)
        y = r.uniform(.221,.591)
        z = peak+r.uniform(.164,.531)
        b.block(x,y,(z+h)/2,.364,.431,z-h,'brick')
        b.block(x,y,z,.457,.493,.117,'Course cap')
        for end in (-1,1):
            b.vertical(x,y+end*.098,z+.043,z+.229,.071,'redbrick',n=8)
            b.vertical(x,y+end*.098,z+.182,z+.244,.086,'brick',n=8)
    for j in range(2):
        z = h*(.093+.513*j)
        for i in range(6):
            x = width*(i-2.5)/6
            pane(b,x,-dy-.005,z-.039,.386,.333*h,ashlar)
            pane(b,x,-dy-.018,z,.312,.286*h,r.choice(panes))
            b.block(x,-dy-.034,z+.143*h,.032,.039,.286*h,ashlar)
            b.block(x,-dy-.036,z+.166*h,.312,.039,.023,ashlar)
        for i in range(4):
            y = depth*(i-1.5)/4
            b.block(dx,y,z+.143*h,.042,.369,.316*h,ashlar)
            b.block(dx+.022,y,z+.143*h,.044,.296,.288*h,r.choice(panes))
    place(b,'Víziváros • dormers and chimneys',u,v,0,a)


def buda_hill():
    group('14  •  Víziváros')
    r = Random(1679)
    for row in range(5):
        v = -64.271-row*6.601
        edge = 13.173+row*4.327
        while edge<73.737:
            w = r.uniform(4.236,5.621)
            y = v+r.uniform(-.592,.728)
            depth = r.uniform(3.832,4.196)
            if edge<bridge+1.651 and edge+w>bridge-1.651:
                edge = bridge+1.862
            u = edge+w/2
            x,d = bank(u,y)
            edge += w+r.uniform(.504,1.139)
            if abs(x)>23.121 or d< -109.077:
                continue
            height = r.uniform(1.794,2.582)+row*.337
            buda_house(u,y,w,depth,height,r.uniform(-.064,.063),r.randrange(9999))
            if r.random()<.712:
                plane(u+r.uniform(-1.26,1.183),v+3.264,r.uniform(2.183,3.67),
                      r.randrange(3),r.uniform(.813,1.121),detail=2)


outfits = ('507795','f1bd4e','375756','f9ecdc','b53926','867452','b68d66',
           '633643','2c425a','df5142','f2d7c5','51545b','387b88','695987')


def walkers():
    group('14  •  An afternoon by the river')
    r = Random(46771)
    promenades = []
    for j in range(42):
        u = (j-21)*1.496+r.uniform(-.483,.414)
        if abs(u-bridge)<1.497:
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
    quay_paths = []
    for j in range(24):
        u = 7.772+j*1.913+r.uniform(-.31,.277)
        if abs(u-bridge)<2.569:
            continue
        quay_paths.append((*bank(u,buda-1.879+r.uniform(-.289,.241)),
                           .031,r.choice((1,2,2,2,3))))
    for u,v,n in [(13.387,-53.19,2),(24.07,-59.72,2),(26.16,-59.82,1),
                  (28.38,-55.11,2),(30.313,-54.09,3),(30.204,-57.44,2),
                  (35.521,-54.983,2),(38.119,-54.816,2),(41.68,-55.05,3),
                  (43.374,-51.809,2),(43.394,-57.286,1),(46.274,-55.11,2),
                  (49.73,-59.97,3),(53.167,-55.118,1)]:
        quay_paths.append((*bank(u,v),.046,n))
    strollers('Buda • public gardens',7197,quay_paths,outfits,.347)


parliament()
shore()
chain_bridge()
tramway()
embankment()
river_blocks()
city_blocks()
basilica()
trees()
river_traffic()
buda_quay()
gardens()
buda_hill()
walkers()
