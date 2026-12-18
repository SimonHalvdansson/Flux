"""Cologne. The twin spires and the three through arches at Hohenzollern.

u follows the Altstadt bank towards the station. v runs inland from the
river steps. The cathedral has its own axis within that street plan.
"""
from math import hypot, radians
from random import Random
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from city_districts import District, ridge
from hillside import aim_camera, foliage, key, moments

pitch = 9.84
sight = radians(pitch)
distance = focus*1.295
aim_camera(xyz(0,-distance*cos(sight),2.376+distance*sin(sight)),pitch,312)

bank_angle = radians(21.43)
choir_angle = radians(17.56)
choir_scale = 1.107
dom_level = .746
water_level = -.61
crossing = 4.911
deutz = -31.916


def rotate(x,y,a,u,v):
    return x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)


def bank(u,v):
    return rotate(-1.424,-5.717,bank_angle,u,v)


def choir(x,y):
    return rotate(-1.087,10.763,choir_angle,x*choir_scale,y*choir_scale)


def place(b,label,u,v,z=0,a=0):
    return b.draw(label,*bank(u,v),z,bank_angle+a)


def cathedral_part(b,label,x=0,y=0,a=0):
    ob = place(b,'Dom • '+label,*choir(x,y),dom_level,choir_angle+a)
    ob.scale = (choir_scale,choir_scale,1.)
    return ob


def panel(b,vs,m):
    b.add(vs,[tuple(range(len(vs)))],m)


def pane(b,x,y,z,w,h,m):
    panel(b,[(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],m)


def wash(label,src,target,power,size,tone='ffc276',*,church=False):
    def locate(x,y,z):
        if church:
            x,y = choir(x,y)
            z += dom_level
        return xyz(*bank(x,y),z)
    ob = lamp(label,locate(*src),power,size,tone,locate(*target))
    for frame,phase in moments:
        dim = dict(night=1.,dawn=.37,day=.019,evening=.241,dusk=.821)[phase]
        key(ob.data,'energy',dim*power,frame)


stone = 'Drachenfels trachyte'
soot = 'Westphalian sandstone'
cream = 'Obernkirchen stone'
umber = 'Bannberg stone'
dark = 'Recess'
slate = 'Lead roofing'
bronze = 'Gilt fleuron'
city_bond(surface(stone,'827262',.76,texture=('423d40',(11,9,12),.008)),True)
surface(soot,'423c3b',.74,texture=('22232b',(14,14,6),.005))
surface(cream,'bba687',.7,texture=('837469',(11,11,11),.006))
surface(umber,'80634c',.77,texture=('59433c',(13,12,12),.009))
surface(dark,'20212b',.61)
surface(slate,'9cabc0',.42,.37,('5a697e',(4.9,5.1,7.2),.004))
surface('Lead seam','4f6176',.42,.47)
surface(bronze,'e9aa43',.42,.48,glow=.574)
surface('Choir glass','e9953b',.39,.27,('7d331c',(17,12,.957),.003),1.295)
surface('Sapphire glass','6386a1',.23,.26,('2f3040',(8,11,1.12),.003),.148)
surface('Rose glass','ad3729',.37,.19,('402532',(11,12,1.43),.003),.376)
glasses = ('Sapphire glass','cool','Choir glass','smoke','curtain','Rose glass')


def head(x,z,w,h):
    radius = .5*w
    shift = (h*h-radius*radius)/w
    a = atan2(h,shift)
    side = [((radius+shift)*cos(a*i/5)-shift,(radius+shift)*sin(a*i/5))
            for i in range(6)]
    return [(x+t,z+v) for t,v in side]+[(x-t,z+v) for t,v in side[-2::-1]]


def vault(b,x,y,z,w,rise,band,depth,tone):
    """Corresponding points on the two Gothic profiles form the reveal."""
    rows = []
    for (u,v),(p,q) in zip(head(x,z,w,rise),head(x,z,w+2*band,rise+1.416*band)):
        rows.append([(u,y,v),(p,y,q),(p,y+depth,q),(u,y+depth,v)])
    rings(b,rows,tone)


def quatrefoil(b,x,y,z,r,m):
    b.tube((x,y+.008,z),(x,y-.006,z),r,dark,n=12)
    for j in range(4):
        a = j*pi/2
        t = (x+.497*r*cos(a),z+.497*r*sin(a))
        b.tube((t[0],y,t[1]),(t[0],y-.011,t[1]),.369*r,m,n=6)
    b.tube((x,y-.006,z),(x,y-.013,z),.213*r,cream,n=6)


def lancet(b,x,y,z,w,h,m,*,ornate=False,frame=True):
    rise = min(.77*w,.476*h)
    spring = z+h-rise
    def outline(width,top,low):
        return [(x-width/2,low),(x+width/2,low)]+head(x,spring,width,top)
    panel(b,[(p,y-.006,q) for p,q in outline(w,rise,z)],dark)
    panel(b,[(p,y-.015,q) for p,q in outline(.784*w,.824*rise,z+.083*w)],m)
    if frame:
        band = w*.081
        vault(b,x,y-.061,spring,w,rise,band,.083,cream)
        for side in (-1,1):
            b.vertical(x+side*(w+band)*.5,y-.024,z,spring,.669*band,cream,n=5)
        b.block(x,y-.033,z,w+.071,.103,.072*w,stone)
    if ornate:
        # Two smaller arches and a quatrefoil fit inside the main light.
        for side in (-1,1):
            u = x+side*w*.211
            vault(b,u,y-.041,spring-.057*w,.379*w,.27*w,.046*w,.043,stone)
            b.block(u,y-.018,(z+spring)/2,.031*w,.026,spring-z,soot)
        b.block(x,y-.028,(z+spring)/2,.062*w,.039,spring-z,cream)
        for k in range(1,4):
            b.block(x,y-.018,z+(spring-z)*k/4,w*.829,.019,.041*w,soot)
        quatrefoil(b,x,y-.049,spring+.353*w,w*.123,'Choir glass')


def finial(b,x,y,z,h,m=cream):
    w = .168*h
    frieze(b,x,y,[(z,w,w),(z+h*.274,.93*w,.93*w),
                  (z+h*.312,1.163*w,1.163*w),(z+h*.342,.815*w,.815*w),
                  (z+h*.852,.163*w,.163*w)],m)
    b.vertical(x,y,z+.812*h,z+h,.048*h,m,.008*h,5)


def pinnacle(b,x,y,z,w,h,*,plain=False):
    """A crocketed spirelet on a dark shaft with lighter corner fillets."""
    frieze(b,x,y,[(z,w,w),(z+.37*h,w*.844,w*.844),
                  (z+.433*h,w*1.02,w*1.02),(z+.484*h,w*.796,w*.796),
                  (z+.929*h,w*.125,w*.125)],stone)
    if not plain:
        for sign in (-1,1):
            b.block(x+sign*.411*w,y-.433*w,z+.201*h,.076*w,.13*w,.393*h,cream)
        for i in range(3):
            t = .478+i*.123
            b.vertical(x,y,z+t*h,z+(t+.036)*h,w*(.641-i*.108),cream,
                       w*(.536-i*.107),5)
    b.vertical(x,y,z+.901*h,z+h,.166*w,cream,.051*w,5)


tower_gap = 1.146
south_height = 8.699


def open_spire(b):
    """Eight ribs describe the profile. The diagonal stone bars between
    them leave the background visible through each tapered bay."""
    z0,z1 = 5.377,8.408
    rows = (0,.107,.214,.317,.416,.515,.611,.704,.793,.873,.942,1.)

    def point(i,t):
        r = .032+.501*(1.-t)**1.073
        a = (i+.5)*pi/4
        return Vector((r*cos(a),r*sin(a),z0+(z1-z0)*t))

    # Central stair and the deep core below the open lantern.
    b.vertical(0,0,z0,6.918,.171,soot,.068,8)
    b.vertical(0,0,6.861,z1,.059,soot,.013,8)
    for j,(t,u) in enumerate(zip(rows,rows[1:])):
        thick = .038-.022*t
        for i in range(8):
            a,c = point(i,t),point(i+1,t)
            p,q = point(i,u),point(i+1,u)
            b.tube(a,p,thick,stone,thick*.944,6)
            b.tube(a,c,thick*.688,umber,n=4)
            if j<9:
                b.tube(a,q,.012,soot,.009,4)
                b.tube(c,p,.012,soot,.009,4)
                b.tube(a.lerp(c,.5),p.lerp(q,.5),.011,stone,.008,4)
                b.tube(a.lerp(p,.427),p.lerp(q,.5),.012,cream,.008,4)
                b.tube(c.lerp(q,.427),p.lerp(q,.5),.012,cream,.008,4)
            # Each boss sits proud of the taper, casting a tiny scalloped
            # shadow against the sky at the edges of the spire.
            out = Vector((a.x,a.y,0)).normalized()
            k = a.lerp(p,.636)
            b.tube(k,k+out*thick*2.113+up*.047,thick*1.072,cream,thick*.699,5)
        if j in (0,4,8,10):
            alt = point(0,t).z
            r = hypot(point(0,t).x,point(0,t).y)
            lathe(b,0,0,[(alt-.019,r+.032),(alt+.037,r+.054),
                         (alt+.068,r+.021)],stone,8,pi/8)
    lathe(b,0,0,[(8.327,.092),(8.414,.057),(8.453,.106),(8.505,.056),
                 (8.556,.094),(8.624,.026),(south_height,.009)],stone,8)
    for i in range(4):
        a = i*pi/2
        b.tube((0,0,8.497),(.139*cos(a),.139*sin(a),8.533),.038,stone,.021,5)
    b.vertical(0,0,8.654,south_height,.017,bronze,.007,5)


def gable(b,x,y,z,w,h,*,m=stone):
    polygon(b,[(x-.51*w,z),(x+.51*w,z),(x,z+h)],y,.109,m)
    panel(b,[(x-.378*w,y-.006,z),(x+.378*w,y-.006,z),(x,y-.006,z+.787*h)],soot)
    for s in (-1,1):
        p,q = Vector((x+s*.525*w,y,z)),Vector((x,y,z+h))
        b.tube(p,q,w*.041,cream,w*.022,5)
        for j in range(1,5):
            c = p.lerp(q,j/5)
            b.tube(c,c+Vector((s*.047*w,0,.051*w)),.027*w,cream,.014*w,4)
    quatrefoil(b,x,y-.024,z+h*.245,w*.159,'Sapphire glass')
    finial(b,x,y,z+h*.92,.324*h)


def tower(x):
    group('09  •  Kölner Dom • Bell towers')
    b = city_parts()
    b.block(0,0,1.833,1.109,1.194,3.666,stone)
    for z,w,h,tone in [(.086,1.307,.187,soot),(.241,1.284,.119,stone),
                       (1.521,1.223,.096,cream),(1.646,1.277,.097,stone),
                       (3.039,1.193,.087,cream),(3.144,1.298,.077,soot),
                       (3.476,1.228,.061,cream),(3.577,1.34,.103,stone)]:
        b.block(0,0,z,w,w+.046,h,tone)
    # Square lower stages give way to an octagonal belfry and gallery.
    lathe(b,0,0,[(3.584,.667),(3.714,.648),(4.894,.598),(5.019,.611),
                 (5.102,.688),(5.211,.674),(5.327,.584)],stone,8,pi/8)
    for z,r,h,m in [(3.721,.673,.047,cream),(4.866,.649,.055,cream),
                    (5.003,.691,.081,soot),(5.123,.728,.058,stone),
                    (5.271,.667,.059,cream)]:
        lathe(b,0,0,[(z,r),(z+h,r+.016)],m,8,pi/8)
    for sign in (-1,1):
        for end in (-1,1):
            px,py = sign*.542,end*.596
            frieze(b,px,py,[(0,.327,.343),(.314,.329,.313),
                             (1.481,.256,.274),(1.719,.207,.223),
                             (3.641,.167,.183),(4.163,.099,.093)],stone)
            for k in (-1,1):
                b.vertical(px+.101*k,py,0,3.682,.034,cream,.021,5)
                b.vertical(px,py+.116*k,0,3.718,.036,umber,.023,5)
            pinnacle(b,px,py,3.683,.193,1.34)
            for z in (1.74,3.24):
                pinnacle(b,px*1.197,py*1.144,z,.139,.821,plain=True)
                b.block(px*1.086,py*1.079,z,.292,.305,.077,cream)
    for i in range(8):
        a = (i+.5)*pi/4
        c,s = cos(a),sin(a)
        b.vertical(.683*c,.683*s,3.577,5.132,.068,umber,.036,5)
        b.vertical(.702*c,.702*s,3.699,5.116,.027,cream,.021,5)
        pinnacle(b,.688*c,.688*s,4.851,.153,1.192)
    open_spire(b)
    ob = cathedral_part(b,'openwork spire',x)
    if x>0:
        ob.scale.z = 157.18/157.22

    for i in range(4):
        b = city_parts()
        a = i*pi/2
        depth = -.606 if i%2==0 else -.558
        lancet(b,0,depth,.176,.713,1.172,'Choir glass',ornate=True)
        gable(b,0,depth-.094,1.157,.876,.666)
        lancet(b,0,depth,1.825,.729,1.124,'Sapphire glass',ornate=True)
        for j in range(5):
            lancet(b,(j-2)*.153,depth,3.207,.093,.234,'smoke',frame=False)
        for side in (-1,1):
            b.vertical(side*.453,depth,.086,3.632,.038,cream,.027,5)
            b.vertical(side*.374,depth-.038,1.745,3.027,.035,umber,n=6)
            pinnacle(b,side*.436,depth-.041,2.614,.108,.687,plain=True)
        cathedral_part(b,'tower lancets',x,0,a)
    for j in range(8):
        a = j*pi/4
        b = city_parts()
        lancet(b,0,-.606,3.808,.344,1.031,dark,ornate=True)
        for n in range(8):
            b.block(0,-.628,3.853+n*.079,.263,.028,.036,umber)
        for i in range(3):
            pane(b,(i-1)*.117,-.644,5.176,.079,.087,dark)
        gable(b,0,-.644,4.787,.433,.576)
        cathedral_part(b,'belfry tracery',x,0,a)
    wash('Gothic tower',(x-1.662,-2.248,3.581),(x,0,4.224),42.67,1.851,church=True)
    wash('Crockets',(x-.931,-1.317,5.383),(x,0,6.119),25.347,1.297,church=True)
    wash('Openwork',(x-.684,-.974,7.013),(x,0,7.143),13.847,1.034,church=True)


cross_y = -3.179
chevet_y = -5.791


def flying_arch(b,x,*,simple=False):
    """A pair of flyers, with an open gap under the upper thrust line."""
    frieze(b,x,-1.458,[(.047,.179,.361),(.414,.184,.336),
                       (.687,.154,.246),(1.565,.125,.209),(1.933,.112,.143)],stone)
    for z,w,h in ((.157,.226,.108),(.664,.181,.044),(1.341,.181,.059),
                  (1.551,.185,.044),(1.926,.139,.056)):
        b.block(x,-1.512,z,w,.279,h,cream)
    b.vertical(x,-1.629,.163,1.448,.038,umber,.019,6)
    pinnacle(b,x,-1.558,1.764,.146,.919,plain=simple)
    for level,r in ((1.214,.134),(1.576,.089)):
        row = []
        for i in range(8):
            t = i/7
            y = -1.457+t*1.033
            z = level+.832*t
            inner = z-r-.096*(1-t)**3
            row.append([(x-.046,y,inner),(x-.046,y,z),(x+.046,y,z),(x+.046,y,inner)])
        rings(b,row,stone)
        b.tube((x,-1.493,level-.022),(x,-.408,level+.889),.032,cream,n=5)
    for i in range(1,5):
        t = i/5
        b.vertical(x,-1.45+t,1.201+.802*t,1.501+.819*t,.019,soot,n=5)
    b.vertical(x,-.517,1.372,2.611,.044,cream,.028,5)
    finial(b,x,-.521,2.516,.621)


def aisle(width,bays,x,y,rot):
    """The same aisle and high gallery continue into the transepts."""
    b = city_parts()
    r = Random(round(x*151+y*213+rot*173))
    dx = width/bays
    b.block(0,-.863,.638,width,.818,1.276,stone)
    panel(b,[(i*width/2,j,k) for i,j,k in
             [(-1,-1.338,1.219),(1,-1.338,1.219),(1,-.451,1.672),(-1,-.451,1.672)]],slate)
    b.block(0,-1.284,.174,width+.036,.159,.264,soot)
    b.block(0,-1.282,1.237,width+.023,.117,.076,cream)
    b.block(0,-.447,2.576,width+.036,.156,.097,stone)
    b.block(0,-.47,2.52,width+.027,.128,.043,cream)
    for i in range(bays):
        u = (i+.5)*dx-width/2
        lancet(b,u,-1.279,.349,.664*dx,.823,r.choice(glasses),ornate=True)
        lancet(b,u,-.469,1.711,.644*dx,.755,r.choice(glasses),ornate=True)
        gable(b,u,-1.334,1.113,dx*.829,.41)
    for j in range(bays+1):
        flying_arch(b,j*dx-width/2,simple=abs(y)<1.1)
    cathedral_part(b,'flying buttresses',x,y,rot)


def nave():
    group('09  •  Kölner Dom • Nave')
    b = city_parts()
    length = .437-chevet_y
    y = .437-length*.5
    b.block(0,y,1.298,.919,length,2.597,stone)
    frieze(b,0,y,[(2.609,1.174,length+.105),(3.743,.036,length+.062)],slate)
    b.block(0,y,3.749,.067,length+.171,.057,soot)
    # The transverse roofs intersect along valleys around the crossing.
    b.block(0,cross_y,1.289,4.766,.997,2.578,stone)
    frieze(b,0,cross_y,[(2.598,4.78,1.251),(3.735,4.791,.056)],slate)
    b.block(0,cross_y,3.753,4.859,.068,.064,soot)
    for side in (-1,1):
        for i in range(24):
            t = chevet_y+i*length/23
            b.tube((.593*side,t,2.611),(.016*side,t,3.769),.013,'Lead seam',n=4)
        for j in range(17):
            u = (j-8)*.282
            b.tube((u,cross_y+.633*side,2.602),(u,cross_y+.016*side,3.751),
                   .012,'Lead seam',n=4)
    for j in range(17):
        u = chevet_y+j*length/16
        b.vertical(0,u,3.734,3.826,.025,bronze,.012,5)
    # West portal between the two towers.
    b.block(0,.186,1.271,1.177,.817,2.542,stone)
    cathedral_part(b,'lead roofs')
    b = city_parts()
    lancet(b,0,-.609,.097,.771,1.187,'Choir glass',ornate=True)
    lancet(b,0,-.609,1.429,.816,1.058,'Sapphire glass',ornate=True)
    gable(b,0,-.637,2.436,1.224,1.481)
    cathedral_part(b,'west portal',0,0,pi)
    for side in (-1,1):
        # Rotating the façade's outward normal aligns every width with
        # the bays beneath it without reflecting the winding of its faces.
        rot = side*pi/2
        aisle(1.583,3,0,-1.301,rot)
        aisle(1.588,3,0,-4.991,rot)
        aisle(1.036,2,1.392*side,cross_y,0)
        aisle(1.036,2,1.392*side,cross_y,pi)


def transept(side):
    b = city_parts()
    b.block(0,.196,1.286,2.189,.412,2.572,stone)
    for z,w,h,m in [(.071,2.284,.154,soot),(.179,2.267,.057,cream),
                   (1.213,2.241,.094,umber),(2.488,2.273,.081,cream),
                   (2.561,2.243,.058,soot)]:
        b.block(0,.133,z,w,.421,h,m)
    for sign in (-1,1):
        x = sign*.911
        b.block(x,.073,1.377,.341,.479,2.754,stone)
        for level in (.357,1.27,2.227):
            b.block(x,.013,level,.367,.538,.084,cream)
        lancet(b,x,-.171,1.415,.186,.699,'smoke')
        pinnacle(b,x,-.071,2.608,.254,1.298)
        b.block(sign*.642,-.068,1.572,.149,.209,2.727,stone)
        b.vertical(.629*sign,-.185,.157,2.596,.026,cream,n=5)
        pinnacle(b,.634*sign,-.089,2.637,.164,1.144)
    for j in (-1,0,1):
        x = j*.428
        lancet(b,x,-.018,.137,.311,.744,'Choir glass',ornate=True)
        gable(b,x,-.109,.734,.411,.479)
    # The great glazed window is divided into four lights below the rose.
    lancet(b,0,-.018,1.338,1.046,1.124,'Sapphire glass',ornate=True)
    for i in range(4):
        lancet(b,(i-1.5)*.213,-.061,1.39,.166,.618,
               'Choir glass' if i%2 else 'Rose glass',frame=False)
    gable(b,0,-.073,2.541,1.607,1.253)
    for j in range(7):
        u = (j-3)*.117
        h = .568-abs(u)*.906
        lancet(b,u,-.092,2.593,.077,h,'Sapphire glass',frame=False)
    if side<0:
        for k in range(5):
            b.block(0,-.217-k*.104,.137-k*.03,1.437,.141,.043,cream)
    cathedral_part(b,'transept entrance',side*2.389,cross_y,side*pi/2)
    wash('Transept portals',(side*3.481,cross_y-1.406,.744),
         (side*2.277,cross_y,1.431),20.126,1.071,church=True)


def chevet():
    """Seven chapels wrap the polygonal choir at the river end."""
    b = city_parts()
    lathe(b,0,0,[(0,1.172),(1.217,1.159)],stone,14)
    lathe(b,0,0,[(1.187,1.227),(1.693,.476)],slate,14)
    lathe(b,0,0,[(1.673,.445),(2.598,.461)],stone,14)
    lathe(b,0,0,[(2.59,.559),(3.748,.027)],slate,14)
    cathedral_part(b,'choir',0,chevet_y)
    for i in range(7):
        a = (i-3)*pi/7
        b = city_parts()
        lathe(b,0,-1.131,[(0,.321),(.116,.351),(.193,.298),
                          (1.152,.298),(1.248,.327)],stone,8,pi/8)
        lathe(b,0,-1.131,[(1.211,.381),(1.471,.169),(1.648,.068)],slate,8,pi/8)
        finial(b,0,-1.131,1.569,.421)
        lancet(b,0,-1.427,.268,.186,.838,glasses[i%len(glasses)])
        lancet(b,0,-.457,1.697,.135,.722,'Choir glass' if i%3 else 'cool')
        b.tube((0,-.567,2.597),(0,-.014,3.751),.014,'Lead seam',n=4)
        b.tube((0,-1.409,1.264),(0,-1.141,1.664),.014,'Lead seam',n=4)
        cathedral_part(b,'radial chapels',0,chevet_y,a)
        b = city_parts()
        flying_arch(b,0)
        cathedral_part(b,'radial buttresses',0,chevet_y,a+pi/14)
    wash('Choir lights',(.339,chevet_y-2.711,.744),
         (0,chevet_y-.984,1.539),45.773,1.579,church=True)
    wash('Fliers',(-1.916,chevet_y-1.887,.838),(-.816,chevet_y,1.683),
         28.539,1.319,church=True)


def crossing_tower():
    b = city_parts()
    lathe(b,0,0,[(3.476,.379),(3.782,.341),(3.899,.293),
                 (3.941,.338),(4.078,.214)],'Lead seam',8,pi/8)
    b.vertical(0,0,4.018,4.387,.136,'Choir glass',n=8)
    for i in range(8):
        a = (i+.5)*pi/4
        u,v = cos(a),sin(a)
        b.vertical(.189*u,.189*v,4.017,4.443,.024,soot,n=5)
        pinnacle(b,.291*u,.291*v,3.772,.092,.734,plain=True)
        b.tube((.233*u,.233*v,4.39),(.016*u,.016*v,5.754),.013,stone,n=4)
    lathe(b,0,0,[(4.369,.241),(4.432,.217),(4.576,.137),
                 (4.827,.096),(5.823,.021)],slate,8,pi/8)
    for z,r in ((4.421,.263),(4.734,.149),(5.342,.091),(5.795,.063)):
        b.vertical(0,0,z,z+.049,r,soot,.875*r,7)
    b.vertical(0,0,5.782,6.042,.021,bronze,.012,6)
    b.tube((-.071,0,5.934),(.071,0,5.934),.014,bronze,n=5)
    cathedral_part(b,'crossing tower',0,cross_y)


def cathedral():
    for side in (-1,1):
        tower(side*tower_gap)
        transept(side)
    nave()
    chevet()
    crossing_tower()
    wash('Cathedral light',(-3.097,-5.372,1.559),(-.531,-3.714,2.447),
         56.37,2.611,church=True)
    wash('Nave light',(3.381,-3.867,1.212),(.842,-4.287,2.289),
         45.191,2.161,church=True)
    wash('Crossing',(-1.633,-5.927,3.849),(.031,-3.179,3.726),
         28.659,2.193,'ffa758',church=True)


city_bond(surface('Eifel stone','a18c76',.73,texture=('736358',(8,7,7),.011)),True)
surface('Domplatte','d7c4b3',.73,texture=('9d8f87',(9,8,8),.01))
surface('Rheingarten','b9aa95',.7,texture=('908275',(12,10,6),.008))
surface('Deutz green','769039',.79,texture=('435d2e',(2,2,3),.023))


def ground(d):
    return -.157*max(0,d-19.866)-.285*max(0,d-32)


def shoreline(u):
    # The Deutz promenade curves out from below the rail embankment.
    return deutz-19.314*(1-exp(-(max(0.,1.62-u)/12.8)**2))


def meadow(u,s):
    rise = min(max((s-4.)*.131,0.),1.)
    edge = min(max((abs(u-crossing)-2.44)*.521,0.),1.)
    return rise*edge*(.251+.324*sin(u*.37+s*.144)+.283*cos(s*.481-u*.122))


def gravel(u):
    return 10.77+2.18*sin(u*.299)+3.314*cos(u*.099)


def deutz_steps():
    # Each tread follows the curve of the river. Separate faces along
    # the rim keep sunlight off the risers on the shaded side.
    b = city_parts()
    for j in range(7):
        v = .22*j
        for dy,dz,m in ((.22,0,'Domplatte'),(0,-.114,'Eifel stone')):
            z = .021-.114*j
            for i in range(103):
                u = i*.814-51.834
                p,q = shoreline(u)+v,shoreline(u+.814)+v
                panel(b,[(u,p,z),(u+.814,q,z),(u+.814,q+dy,z+dz),(u,p+dy,z+dz)],m)
            v += dy
    place(b,'Bank',0,0)

    # The level promenade meets the stairs at the two abutments.
    def point(i,j):
        u = 32.008-i*.814
        return xyz(*bank(u,shoreline(u)-j*2.014),.023)
    grid_mesh('Towpath',103,1,point,'Rheingarten')
    for j in range(2):
        b = city_parts()
        for i in range(103):
            u = i*.814-51.834
            v = shoreline(u)-(.636+1.25*j)
            q = shoreline(u+.814)-(.636+1.25*j)
            panel(b,[(u,v,.032),(u+.814,q,.032),
                     (u+.814,q+.079,.032),(u,v+.079,.032)],'Domplatte')
        place(b,'Ground cover • paving course',0,0)


def banks():
    group('10  •  Rhine')
    water(water_level,-82,16,36)

    def altstadt(i,j):
        x,d = bank(i*3.25-64.78,j*3.2)
        return xyz(x,d,ground(d))
    grid_mesh('Road bed',40,35,altstadt,'Rheingarten')
    b = city_parts()
    b.block(0,.119,-.426,98,.273,.816,'Eifel stone')
    b.block(0,.089,-.021,98,.274,.076,'Domplatte')
    place(b,'Rhein • embankment',0,0)

    # The gravel path occupies a strip of the same rolling mesh, so it
    # remains flush with the turf as the slope and camera angle change.
    def park(i,j):
        u = 32.008-i*.814
        if j<=10:
            s = gravel(u)*j/10
        else:
            s = gravel(u)+.967+(j-11)*1.209
        return xyz(*bank(u,shoreline(u)-s),meadow(u,s))
    lawn = grid_mesh('Road bed',128,61,park,'Deutz green').data
    lawn.materials.append(material('Rheingarten'))
    for i in range(128):
        lawn.polygons[i*61+10].material_index = 1
    deutz_steps()
    # Upper cathedral precinct meets the rail approach on the north side.
    b = city_parts()
    b.block(0,0,.362,7.664,11.083,.717,'Eifel stone')
    b.block(0,0,.709,7.716,11.145,.074,'Domplatte')
    place(b,'Domplatte • terrace',-.588,7.679)


# The three consecutive spans each carry three paired-track steel bridges.
# Their trusses share the masonry piers. The fourth and fifth tracks are
# still present behind the train, with all rails running into the station.
spans = (0.,-9.272,-22.365,deutz)
track_z = 1.362
truss = 'Rhenish green'
highlight = 'Riveted iron'
rail = 'Rail head'
girder = 'Dark girder'
brass = 'Copper rivets'
bulb = 'Bridge light'
surface(truss,'71835f',.48,.47,('3d523f',(6,6,4),.004))
surface(highlight,'a1ae7e',.44,.37,('748558',(4,6,7),.004))
surface(girder,'3a5045',.49,.44,('212c34',(8,5,7),.006))
surface(brass,'b39856',.39,.46,glow=.214)
surface(bulb,'ffdb84',.31,glow=5.611)
surface(rail,'95877b',.32,.67,('534b49',(3,7,8),.004))
surface('Ballast','897865',.77,texture=('493b34',(13,17,12),.018))
city_bond(surface('Pier granite','907863',.79,texture=('625248',(9,7,9),.01)),True)
surface('Tramway walkway','827060',.77,texture=('685745',(7,10,7),.008))


def bridge_part(b,label):
    return place(b,'Hohenzollernbrücke • '+label,crossing,0)


def bar(b,p,q,w,h,m):
    """A square-edged rolled iron member, with its narrow face outwards."""
    p,q = Vector(p),Vector(q)
    axis = (q-p).normalized()
    perp = axis.cross(Vector((1,0,0)))
    if perp.length<.1:
        perp = axis.cross(Vector((0,1,0)))
    perp.normalize()
    side = perp.cross(axis)
    corners = [side*w*.5*i+perp*h*.5*j for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    rings(b,[[center+c for c in corners] for center in (p,q)],m)


def cutwater(v):
    b = city_parts()
    rows = []
    for z,a,r in [(-1.138,2.158,.748),(-.277,2.059,.679),(-.178,2.067,.686),
                  (-.128,1.973,.599),(.806,1.853,.504),(.872,1.924,.537)]:
        ring = []
        for sign in (1,-1):
            for j in range(9):
                t = -pi*.5+j*pi/8
                ring.append(((a-r+r*cos(t))*sign,r*sin(t)*sign,z))
        rows.append(ring)
    rings(b,rows,'Pier granite')
    for z,a,r,h,m in [(-.278,1.402,.742,.126,'Eifel stone'),
                      (.797,1.397,.559,.083,'Domplatte'),
                      (.875,1.397,.614,.118,'Eifel stone')]:
        b.block(0,0,z+h/2,a*2,r*2,h,m)
        for side in (-1,1):
            b.vertical(side*a,0,z,z+h,r,m,n=14)
    for side in (-1,1):
        for j in range(5):
            b.vertical(side*1.597,0,.034+j*.151,.159+j*.151,
                       .287-j*.013,'Eifel stone',.281-j*.013,8)
    for lane in (-.914,0,.914):
        b.block(lane,0,1.047,.919,.847,.143,'Pier granite')
        for sign in (-1,1):
            b.block(lane+sign*.421,0,1.141,.173,.264,.116,girder)
    place(b,'Hohenzollernbrücke • cutwater',crossing,v)
    wash('Rhine floodlight',(crossing-2.144,v-.629,.319),
         (crossing-1.094,v,.778),6.528,.916)


def trusses(v0,v1,height,steps):
    b = city_parts()
    def top(t):
        return track_z+.049+4*t*(1-t)*height
    def depth(t):
        return .233+.335*t*(1.-t)
    def arc(x,t,h):
        return Vector((x,v0+(v1-v0)*t,top(t)+depth(t)*h))
    for lane in (-.914,0,.914):
        for side in (-1,1):
            x = lane+.419*side
            # A broad flange, a narrow flange and a zigzag web. Placing
            # the verticals on the lower flange leaves the train visible.
            for j in range(steps):
                p,q = j/steps,(j+1)/steps
                lower0,lower1 = arc(x,p,0),arc(x,q,0)
                upper0,upper1 = arc(x,p,1),arc(x,q,1)
                bar(b,lower0,lower1,.087,.074,truss)
                bar(b,upper0,upper1,.098,.084,highlight)
                bar(b,upper0 if j%2 else lower0,lower1 if j%2 else upper1,
                    .046,.047,truss)
                bar(b,lower0,upper0,.062,.061,truss)
                if j:
                    bar(b,(x,lower0.y,track_z-.043),lower0,.039,.044,truss)
                    if side<0 and lane<0:
                        b.tube(lower0+Vector((-.062,0,0)),lower0,.046,brass,n=7)
                    if j%4==0:
                        bar(b,(x,lower0.y,track_z-.056),
                            (x,lower0.y,track_z+.238),.087,.107,girder)
            bar(b,arc(x,1,0),arc(x,1,1),.062,.061,truss)
        for j in range(steps):
            p,q = j/steps,(j+1)/steps
            if min(top(p),top(q))<track_z+.704:
                continue
            sign = 1 if j%2 else -1
            a,c = lane-sign*.412,lane+sign*.412
            bar(b,arc(a,p,.897),arc(c,p,.897),.038,.048,truss)
            bar(b,arc(a,p,.893),arc(c,q,.893),.029,.047,truss)
        for j in range(0,steps,3):
            p = (j+.5)/steps
            y = v0+(v1-v0)*p
            if top(p)>track_z+.781:
                b.block(lane,y,top(p)+.063,.787,.046,.048,girder)
    bridge_part(b,'arched trusses')


def tracks(b,v0,v1):
    length = abs(v1-v0)
    mid = (v1+v0)/2
    for lane in (-.914,0,.914):
        b.block(lane,mid,track_z-.059,.847,length,.091,'Ballast')
        for offset in (-.199,.199):
            for side in (-1,1):
                b.block(lane+offset+.059*side,mid,track_z+.016,.014,length,.029,rail)
    for j in range(max(1,round(length/.199))):
        y = v0+(v1-v0)*(j+.5)/round(length/.199)
        b.block(0,y,track_z-.003,2.618,.068,.027,'earth')


def bridge_deck():
    b = city_parts()
    b.block(0,deutz/2,track_z-.163,3.242,-deutz,.154,girder)
    tracks(b,0,deutz)
    for side in (-1,1):
        x = side*1.587
        b.block(x,deutz/2,track_z-.192,.128,-deutz,.152,truss)
        b.block(x,deutz/2,track_z-.057,.106,-deutz,.077,highlight)
        b.block(x-.102*side,deutz/2,track_z-.057,.331,-deutz,.104,'Tramway walkway')
        for h in (.037,.114,.169):
            b.block(x,deutz/2,track_z+h,.022,-deutz,.017,girder)
        for j in range(97):
            y = deutz*j/96
            b.block(x,y,track_z+.029,.034,.033,.342,girder)
            if j%2:
                b.vertical(x,y,track_z+.171,track_z+.217,.026,bulb,.014,6)
    for j in range(47):
        y = deutz*j/46
        b.block(0,y,track_z-.241,3.382,.068,.074,truss)
        for side in (-1,1):
            b.block(side*1.641,y,track_z-.144,.074,.093,.231,highlight)
    bridge_part(b,'track bed')


def hohenzollern():
    group('11  •  Hohenzollernbrücke')
    for v in spans[1:-1]:
        cutwater(v)
    bridge_deck()
    for i,(v,w) in enumerate(zip(spans,spans[1:])):
        height = (2.526,3.126,2.593)[i]
        trusses(v,w,height,(18,26,18)[i])
        for t in (.283,.717):
            y = v+(w-v)*t
            wash('Arch lights',(crossing-2.496,y,2.121),(crossing-.931,y,track_z+.81*height),
                 31.274,2.361,'ffd18f')
        y = (v+w)*.5
        wash('Bridge crown',(crossing-3.037,y,3.549),(crossing-1.108,y,track_z+height),
             24.318,2.042,'ffe0ac')


surface('Rhein red','ff3026',.44,.13,('c91b23',(9,8,11),.002),.669)
surface('Train cream','fff3d7',.49,.07,('d5c9ae',(7,7,4),.004))
surface('Coach glazing','486074',.21,.42,('192538',(6,7,4),.002))
surface('Train marker','ff7853',.37,glow=4.944)
glass = material('Coach glazing').node_tree.nodes['Principled BSDF']
glass.inputs['Emission Color'].default_value = (1.,.584,.215,1.)
for frame,phase in moments:
    dim = dict(night=1.364,dawn=.54,day=.007,evening=.063,dusk=.957)[phase]
    key(glass.inputs['Emission Strength'],'default_value',dim,frame)


def carriage(v,cab,reverse,pickup):
    """Red commuter unit. The last side window tapers into the cab."""
    b = city_parts()
    red = 'Rhein red'
    white = 'Train cream'
    glazing = 'Coach glazing'
    length = 1.239

    def section(layers,m):
        rows = []
        for z,r,reach in layers:
            front = reach if cab else length
            w = .116 if cab else .039
            rows.append([(-r*.803,-front,z),(r*.803,-front,z),(r,-front+w,z),
                         (r,length-.041,z),(r*.77,length,z),
                         (-r*.77,length,z),(-r,length-.041,z),(-r,-front+w,z)])
        rings(b,rows,m)

    b.block(0,0,.093,.249,2.342,.099,'iron')
    for side in (-1,1):
        for axle in (-.986,-.716,.696,.967):
            b.tube((.064*side,axle,.071),(.111*side,axle,.071),.056,'iron',n=9)
            b.tube((.103*side,axle,.071),(.134*side,axle,.071),.036,'zinc',n=7)
    section([(.121,.163,1.218),(.167,.179,1.309),(.256,.181,1.266)],red)
    section([(.248,.182,1.269),(.284,.182,1.241)],white)
    section([(.283,.174,1.246),(.453,.174,1.089)],red)
    section([(.452,.178,1.091),(.487,.138,1.024)],white)
    for side in (-1,1):
        # The near side is interrupted by two sets of sliding doors.
        for j in range(10):
            y = (j-4.5)*.219+.054
            if j in (1,8):
                b.block(side*.18,y,.277,.019,.229,.339,white)
                for sign in (-1,1):
                    b.block(side*.195,y+.051*sign,.351,.011,.077,.119,glazing)
                b.block(side*.195,y,.279,.011,.011,.327,'iron')
            else:
                b.block(side*.176,y,.356,.019,.186,.123,glazing)
        b.block(side*.16,0,.113,.033,2.231,.019,white)
    if cab:
        panel(b,[(-.141,-1.26,.276),(.141,-1.26,.276),
                 (.139,-1.103,.446),(-.139,-1.103,.446)],'cool')
        b.block(0,-1.122,.427,.203,.032,.032,'honey')
        for sign in (-1,1):
            b.block(.092*sign,-1.288,.209,.053,.032,.043,
                    'Train marker' if reverse else 'opal')
        b.block(0,-1.322,.145,.164,.062,.059,'iron')
    else:
        b.block(0,-1.252,.262,.236,.059,.303,'iron')
    b.block(0,1.246,.268,.241,.054,.292,'iron')
    for y in (-.694,.46,.869):
        b.block(0,y,.495,.208,.301,.074,'zinc')
        for k in range(3):
            b.block(0,y+.071*(k-1),.531,.172,.024,.014,'Running board')
    if pickup:
        for side in (-1,1):
            a = (side*.071,-.168,.486)
            b.tube(a,(side*.071,.139,.621),.012,'iron',n=5)
            b.tube((side*.071,.139,.621),(side*.071,-.093,.769),.013,'iron',n=5)
        b.block(0,-.093,.769,.283,.041,.025,'iron')
    # More headroom in the saloon while preserving the wheel diameter.
    b.vs = [(x,y,z+.298*max(0,z-.116)) for x,y,z in b.vs]
    place(b,'Regionalzug • coach',crossing-1.113,v,track_z,pi if reverse else 0)


surface('Running board','565052',.48,.34)


def train():
    group('11  •  Regionalzug')
    for i in range(4):
        carriage(-14.078+i*2.531,i in (0,3),i==3,i==1)
    b = city_parts()
    for lane in (-.914,0,.914):
        for side in (-1,1):
            b.block(lane+.199*side,deutz/2,track_z+.974,.009,-deutz,.012,'iron')
        for v in (-3.931,-6.763,-12.671,-16.821,-19.864,-25.282,-28.347):
            b.block(lane,v,track_z+1.142,.833,.052,.038,girder)
            for side in (-1,1):
                b.vertical(lane+.199*side,v,track_z+.967,track_z+1.143,.009,'iron',n=4)
    bridge_part(b,'contact wires')
    lamp('Head lamps',xyz(*bank(crossing-1.113,-15.553),track_z+.184),1.726,.199,'ffda98')


surface('Station glazing','9cabbb',.291,.467,('435a6d',(5,6,3),.007))
surface('Station canopy','b2bdbc',.43,.32,('6b817a',(6,4,5),.009))
surface('Station rib','536963',.47,.51,('273339',(4,5,7),.004))
surface('Station lantern','ffde9f',.33,glow=3.769)
surface('Train shed','7f4230',.73,texture=('4b312c',(7,9,7),.006))


def station():
    group('11  •  Hauptbahnhof')
    rib = 'Station rib'
    glass = 'Station glazing'
    roof = 'Station canopy'
    b = city_parts()
    eave = 2.213
    y0,y1 = 6.984,21.037
    width,rise = 1.674,1.052

    def barrel(t,y,z=0):
        return width*cos(t*pi),y,eave+rise*sin(t*pi)+z

    for col in range(20):
        for j in range(5):
            a,stop = j/5,(j+1)/5
            y,w = y0+a*(y1-y0),y0+stop*(y1-y0)
            panel(b,[barrel(k/20,v) for k,v in
                     [(col,y),(col,w),(col+1,w),(col+1,y)]],
                  glass if col in (4,5,9,10,14,15) else roof)
        bar(b,barrel(col/20,y0,.015),barrel(col/20,y1,.015),.023,.033,rib)
    for j in range(11):
        y = y0+(y1-y0)*j/10
        archivolt(b,0,y-.061,eave,width,rise,.071,.122,rib,24)
        b.block(0,y,eave,3.477,.087,.073,rib)
        if j in (0,10):
            arch(b,0,y,eave-.044,3.318,rise-.013,rise-.057,glass,32)
            for k in range(1,20):
                t = k/20
                p = barrel(t,y-.074,-.016)
                bar(b,p,(p[0],p[1],eave),.02,.027,rib)
            archivolt(b,0,y-.091,eave,.587,.476,.058,.109,rib,16)
            b.block(0,y-.068,eave+.034,3.39,.063,.032,'Station lantern')
        for sign in (-1,1):
            x = width*sign
            b.block(x,y,1.843,.093,.148,.899,'Station rib')
            if j<10:
                b.block(x,y+.66,1.752,.081,1.314,.913,glass)
                b.block(x,y+.669,1.578,.181,1.312,.509,'Train shed')
                b.block(x,y+.661,eave-.064,.14,1.331,.067,roof)
    b.block(0,20.916,1.742,3.21,.228,1.181,'Train shed')
    for lane in (-.914,0,.914):
        arch(b,lane,20.79,track_z,.779,.776,.223,dark)
    for j in range(6):
        b.block(0,y0+.272+j*2.329,eave-.039,2.984,.029,.038,'Station lantern')
    bridge_part(b,'barrel-vaulted train shed')
    lamp('Platforms',xyz(*bank(crossing,7.041),2.096),6.132,.667,'ffbf67')


def railway_arch(v0,v1,side):
    b = city_parts()
    radius = .598
    n = round(abs(v1-v0)/1.703)
    span = abs(v1-v0)/n
    for j in range(n):
        x = (j+.5-n*.5)*span
        spring = .598
        arch(b,x,-.018,.023,radius*2,.983,.407,'Train shed',8)
        archivolt(b,x,-.053,spring,radius,.407,.097,.119,'Eifel stone',8)
        for k in (-1,1):
            b.block(x+k*.648,-.021,.334,.099,.086,.551,'Eifel stone')
            b.block(x+k*.648,-.059,spring,.197,.118,.084,'Domplatte')
        b.block(x,-.031,.337,.912,.073,.556,'smoke')
        for k in range(4):
            b.block(x+(k-1.5)*.287,-.079,.316,.046,.06,.532,girder)
    place(b,'Rhein • viaduct arches',crossing+1.593*side,(v0+v1)/2,0,side*pi/2)


def bridgehead(v,side):
    b = city_parts()
    b.block(0,.349,.282,3.548,.811,1.769,'Pier granite')
    b.block(0,.286,1.132,3.696,.916,.166,'Eifel stone')
    b.block(0,.247,1.211,3.733,.941,.057,'Domplatte')
    b.block(0,.226,.044,3.834,.872,.129,'Domplatte')
    for end in (-1,1):
        x = end*1.989
        frieze(b,x,.571,[(-.177,.839,1.228),(.714,.779,1.12),
                         (.788,.824,1.18),(1.349,.761,1.107)],'Pier granite')
        b.block(x,.574,1.373,.834,1.165,.086,'Domplatte')
        arch(b,x,-.039,.163,.357,.431,.177,'Train shed',8)
        for i in range(6):
            b.block(x,-.044,.151+i*.058,.308,.031,.023,girder)
    place(b,'Rhein • abutment',crossing,v,0,0 if side>0 else pi)
    # Each end of the viaduct continues onto real land. The stairs are
    # parallel to the line and clear of the path below the statues.
    for sign in (-1,1):
        b = city_parts()
        upper = side>0 and sign<0
        run = .12 if upper else .157
        for i in range(8 if upper else 17):
            y = side*(1.233+i*run)
            z = 1.391-i*.082
            b.block(0,y,z/2,.698,run+.006,z,'Eifel stone')
            b.block(0,y,z,.713,run+.017,.027,'Domplatte')
            b.block(sign*.356,y,(z+.123)/2,.089,run+.008,z+.126,'Pier granite')
        place(b,'Bridgehead • embankment steps',crossing+sign*1.986,v)


def approaches():
    b = city_parts()
    for a,c in [(0.,21.037),(deutz,-65.713)]:
        b.block(0,(a+c)/2,.529,3.188,abs(c-a),1.263,'Pier granite')
        b.block(0,(a+c)/2,1.209,3.322,abs(c-a),.147,'Eifel stone')
        tracks(b,a,c)
        for side in (-1,1):
            b.block(side*1.489,(a+c)/2,1.31,.299,abs(c-a),.093,'Tramway walkway')
            for z in (1.461,1.532):
                b.block(side*1.609,(a+c)/2,z,.031,abs(c-a),.027,girder)
            for j in range(round(abs(c-a)*2)):
                b.block(side*1.609,a+j*.5*(1 if c>a else -1),1.442,.041,.039,.217,girder)
            railway_arch(a,c,side)
    bridge_part(b,'rail approaches')
    bridgehead(0,1)
    bridgehead(deutz,-1)
    station()


walls = ('f0dbc1','e4c295','f7e1ae','f2d4b4','b7bbc1','d0c7bd','d3b39f',
         'c6c8c7','e8d9bf','d7aa83','d2bfa9')
roofs = ('7e5e52','68616a','a35b46','6e6970','6e7784','905341','8b6663')
quarters = [District('Altstadt • side streets',6131,.083),
            District('Köln • inner city',6132,.161),
            District('Köln • beyond the station',6133,.271),
            District('Köln • northern roofs',6134,.376)]


def city():
    group('12  •  Altstadt and beyond')
    # Streets perpendicular to the Rhine become smaller blocks further
    # inland. Leave the cathedral terrace and station compound open.
    for row in range(18):
        r = Random(9082+row)
        v = 5.384+2.762*row
        for side in (-1,1):
            edge = r.uniform(.216,.773)*side
            while abs(edge)<49:
                width = r.uniform(1.588,2.739)
                y = v+r.uniform(-.128,.122)
                u = edge+side*width/2
                edge += side*(width+r.uniform(.217,.553))
                x,d = bank(u,y)
                if abs(x)>35.449+.126*max(d,0) or d>39.77:
                    continue
                if y<15.3 and -5.882<u<7.831:
                    continue
                if y<22.481 and 1.979<u<7.991:
                    continue
                if 17.613<u<22.396 and 18.358<y<23.665:
                    continue
                if -16.105<u< -8.87 and 5.944<y<13.732:
                    continue
                if y<7.35 and 7.32<u<16.993:
                    continue
                depth = r.uniform(1.556,2.139)
                k = int(d>7)+int(d>16)+int(d>25.44)
                district = quarters[k]
                base = ground(d+.51*hypot(width,depth))
                h = r.uniform(1.411,2.259)-k*.142
                if abs(x+5.7)<3.1 or abs(x+1.63)<2.18:
                    h *= .851
                typ = r.choice(('hip','gable','front','hip','flat','flat','gable'))
                if k>1 and abs(x)>6 and r.random()<.143:
                    typ = 'flat'
                    h += r.uniform(.442,1.083)
                district.house(x,d,base-.051,width,depth,h+.051+ground(d)-base,
                               r.randint(3,5),r.choice(walls),r.choice(roofs),
                               bank_angle+r.uniform(-.082,.087),
                               style=typ,rise=r.uniform(.331,.626),bays=r.choice((4,5)),
                               dormers=k<2 and r.random()<.53,chimneys=int(typ!='flat'))


def horizon():
    group('08  •  Rhine plain')
    h = ridge('Stadtwald',911,48.,-3.834,.381,.449,('536c6a','37545c'),trees=143)
    ridge('Ville hills',1132,66.,-4.857,.872,.658,('516885','7981a4'),trees=78)
    r = Random(2864)
    outer = District('Valley • Köln',3916,.45)
    b = city_parts()
    for i in range(3):
        x = -51.
        while x<51:
            w = r.uniform(.509,1.331)
            d = 43.611+i*1.646+r.uniform(-.336,.336)
            z = h(x,d)-.519
            height = r.uniform(.836,1.408)+(.492 if r.random()<.101 else 0)
            tone = r.choice(('c8baa2','b09283','aa958f','c6b8ac','a6a4a1','b59e94'))
            b.block(x,d,z+height/2,w,.698,height,tone)
            b.block(x,d,z+height,w+.068,.736,.116,r.choice(roofs))
            for j in range(4):
                pane(b,x+(j-1.5)*w/4,d-.354,z+height-.276,.127*w,.119,
                     'honey' if r.random()<.191 else 'cool')
            x += w+r.uniform(.12,.493)
    outer.finish(b,0,0,0)


def colonius():
    group('12  •  Colonius')
    x,d = bank(19.681,21.219)
    b = city_parts()
    concrete = 'c1b3ac'
    deck = '84808a'
    b.vertical(0,0,-.316,3.723,.216,concrete,.119,16)
    for z,r,h,t in [(2.934,.176,.076,deck),(3.326,.196,.073,concrete),
                    (3.677,.241,.073,deck),(3.872,.421,.082,concrete),
                    (4.123,.553,.076,concrete)]:
        b.vertical(0,0,z,z+h,r,t,n=16)
    lathe(b,0,0,[(3.694,.217),(3.884,.428),(4.084,.561)],deck,24)
    lathe(b,0,0,[(4.199,.517),(4.304,.528)],'Sapphire glass',24)
    lathe(b,0,0,[(4.297,.569),(4.353,.573),(4.422,.336)],concrete,24)
    for i in range(17):
        a = i*pi*2/17
        b.vertical(.514*cos(a),.514*sin(a),4.16,4.326,.014,'honey' if i%3==1 else deck,n=5)
    for i in range(3):
        z = 4.438+i*.129
        b.vertical(0,0,z,z+.132,.09,concrete,n=8)
        b.vertical(0,0,z,z+.033,.237-i*.033,deck,n=10)
    for i in range(8):
        b.vertical(0,0,4.824+i*.104,4.935+i*.104,.044-.003*i,
                   'Train marker' if i==7 else 'a53929' if i%2 else concrete,n=7)
    quarters[2].finish(b,x,d,ground(d))


surface('Tuff','d0ac7e',.69,texture=('a08361',(9,9,8),.01))
surface('Gallery trim','e1c49c',.74,texture=('b8a380',(9,9,8),.005))
surface('Martin roof','625b56',.57,.17,('343947',(8,8,6),.005))


def great_st_martin():
    """The three rounded apses and the four little turret roofs by the market."""
    group('12  •  Groß St. Martin')
    u,v = -12.614,9.751
    wall = 'Tuff'
    trim = 'Gallery trim'
    roof = 'Martin roof'
    b = city_parts()
    b.block(0,.927,1.147,1.336,2.213,2.368,wall)
    frieze(b,0,.927,[(2.322,1.489,2.256),(3.176,.048,2.256)],roof)
    b.block(0,-.189,2.168,1.392,1.392,4.449,wall)
    for z,w in ((2.916,1.471),(3.367,1.482),(4.149,1.453),(4.369,1.594)):
        b.block(0,-.189,z,w,w,.079,trim)
    frieze(b,0,-.189,[(4.391,1.649,1.649),(4.561,1.387,1.387),
                       (6.039,.066,.066)],roof)
    b.vertical(0,-.189,6.004,6.271,.026,bronze,.011,6)
    b.tube((-.111,-.189,6.162),(.111,-.189,6.162),.021,bronze,n=6)
    for side in (-1,1):
        x = .886*side
        b.block(x,1.24,.846,.572,1.666,1.701,wall)
        frieze(b,x,1.24,[(1.689,.689,1.704),(1.964,.069,1.704)],roof)
        for y in (-.884,.506):
            x = side*.694
            lathe(b,x,y,[(.017,.149),(3.307,.153),(3.385,.192),
                         (3.762,.178),(4.583,.182)],wall,8)
            lathe(b,x,y,[(4.569,.219),(4.655,.219),(4.672,.198)],trim,8)
            lathe(b,x,y,[(4.666,.264),(4.703,.25),(5.376,.014)],roof,8)
            b.vertical(x,y,5.321,5.494,.019,bronze,.009,6)
            for angle in range(8):
                t = (angle+.5)*pi/4
                w,h = .052,.168
                p = Vector((x+h*cos(t),y+h*sin(t),4.256))
                r = Vector((-w*sin(t),w*cos(t),0))
                panel(b,[p-r,p+r,p+r+.284*up,p-r+.284*up],dark)
    place(b,'Groß St. Martin • crossing',u,v)
    for face in range(4):
        rot = face*pi/2
        b = city_parts()
        for i in range(3):
            x = (i-1)*.348
            y = -.706
            for z,h in ((3.017,.219),(3.477,.586)):
                arch(b,x,y,z,.274,h,.136,dark,8)
                archivolt(b,x,y-.061,z+h-.136,.141,.136,.033,.074,trim,8)
                if h<.336:
                    continue
                for j in (-1,1):
                    arch(b,x+.068*j,y-.019,z,.085,h-.104,.041,
                         'curtain' if (i+j)%2 else 'honey',6)
                b.vertical(x,y-.017,z,z+h-.118,.023,trim,n=6)
            b.block(x+.169,y-.016,3.752,.052,.079,.716,trim)
        place(b,'Groß St. Martin • triforium',u,v-.189,0,rot)
        if face==2:
            continue
        b = city_parts()
        cy = -.894
        lathe(b,0,cy,[(-.02,.727),(.207,.753),(.268,.697),(1.625,.701),
                      (1.739,.731),(2.087,.743)],wall,18,pi/18)
        for z,r in [(1.682,.756),(2.092,.784)]:
            b.vertical(0,cy,z,z+.078,r,trim,n=18)
        lathe(b,0,cy,[(2.147,.812),(2.217,.796),(2.849,.038)],roof,18)
        for i in range(9):
            t = (i-4)*pi/9
            r = Vector((sin(t),-cos(t),0))
            step = Vector((cos(t),sin(t),0))
            center = Vector((0,cy,0))
            for z,w,h,radius in [(.74,.066,.645,.703),(1.788,.081,.261,.738)]:
                p = center+z*up+radius*r
                panel(b,[p-w*step,p+w*step,p+w*step+h*up,p-w*step+h*up],
                      'honey' if i%3==2 and z<1 else dark)
            p = center+.709*r+.119*step
            b.vertical(p.x,p.y,.253,2.098,.047,trim,n=6)
        place(b,'Groß St. Martin • conch',u,v-.189,0,rot)
    wash('Martin lantern',(u-2.913,v-3.407,1.847),(u,v,3.69),49.372,1.828)
    wash('Martin cone',(u+1.838,v-1.986,4.112),(u,v,4.443),19.318,1.076)


surface('Markt rose','e8795e',.69,texture=('ba4c39',(8,8,12),.007))
surface('Markt saffron','ffd373',.69,texture=('e59b32',(8,8,12),.007))
surface('Markt mint','a7d1bd',.69,texture=('6aa594',(8,8,12),.007))
surface('Markt pearl','f6e4c6',.69,texture=('edc49e',(8,8,12),.007))
surface('Markt coral','d9563b',.69,texture=('a63725',(8,8,12),.007))


def fish_market():
    """Narrow gables side by side on the old commercial waterfront."""
    group('13  •  Fischmarkt')
    r = Random(2216)
    edge = -4.622
    row = [('pearl',1.07,1.639,'front'),('saffron',1.251,1.956,'front'),
           ('rose',1.336,1.868,'step'),('mint',1.092,1.943,'front'),
           ('pearl',1.252,1.831,'front'),('coral',1.189,2.027,'front'),
           ('saffron',1.267,2.161,'step'),('pearl',1.433,1.788,'gable'),
           ('rose',1.119,1.958,'front'),('mint',1.361,2.228,'front'),
           ('pearl',1.477,1.875,'hip'),('coral',1.144,2.117,'step')]
    for j,(color,width,h,form) in enumerate(row):
        depth = r.uniform(1.656,1.883)
        u = edge-width/2
        front = 1.892+.114*cos(j*1.383)
        v = front+depth/2
        edge -= width+(.438 if j in (5,8) else .038)
        wall = 'Markt '+color
        tiles = ('zinc','slate','slate','tile','slate','slate')[j%6]
        height = width*(.643 if form in ('front','step') else .37)
        floors = 3 if h<1.857 else 4
        story = h/floors
        city_house(*bank(u,v),0,width,depth,h,wall,form,bank_angle,
                   floors=floors,bays=3,roof_mat=tiles,roof_h=height,
                   trim_mat='sandstone' if color=='pearl' else 'joinery',
                   shutters=j in (0,1,4,7,8,10),detail=1,seed=771+j)
        b = city_parts()
        if form=='front':
            for sign in (-1,1):
                bar(b,(sign*width*.503,-.037,h),(0,-.037,h+height),
                    .049,.044,'joinery')
            b.vertical(0,-.016,h+height-.031,h+height+.121,.018,'iron',.009,5)
            b.vertical(0,-.016,h+height+.09,h+height+.13,.032,bronze,.017,6)
        for side in (-1,1):
            x = side*width*.307
            z = .838*story
            fabric = ('bottle','terracotta','rose','bottle','brick')[j%5]
            for k in range(7):
                a = x+(k-3.5)*width*.044
                m = fabric if k%2==0 else 'joinery'
                panel(b,[(a,-.237,z-.107),(a+width*.044,-.237,z-.107),
                         (a+width*.044,0,z),(a,0,z)],m)
                pane(b,a+.022*width,-.237,z-.172,width*.044,.067,m)
            b.tube((x,0,z+.017),(x,-.257,z-.106),.009,'iron',n=4)
        b.block(0,-.034,.902*story,width*.273,.038,.061,'earth')
        b.block(0,-.057,.902*story,width*.206,.013,.024,'honey')
        place(b,'Fischmarkt • canvas awnings',u,front)
    for side in (-1,1):
        t = abs(edge)+.422 if side<0 else 16.455
        while t<39.:
            width = r.uniform(1.465,2.393)
            u = side*(t+width/2)
            typ = r.choice(('front','front','hip','gable'))
            t += width+r.uniform(.113,.516)
            quarters[0].house(*bank(u,2.827),0,width,r.uniform(1.472,1.804),
                              r.uniform(1.752,2.609),r.choice((4,5)),r.choice(walls),
                              r.choice(roofs),bank_angle,style=typ,rise=r.uniform(.437,.762),
                              bays=4,dormers=True)


surface('Roof zinc','93a5ae',.43,.32,('5d7387',(6,6,7),.008))
surface('Rhine clinker','b96543',.71,texture=('874131',(7,7,9),.005))


def ludwig():
    """North-facing clerestories in a sequence of curved zinc roofs."""
    group('13  •  Museum Ludwig')
    b = city_parts()
    copper = 'Roof zinc'
    glass = 'Station glazing'
    u,v = 12.517,4.317
    b.block(0,0,.491,6.281,4.074,.982,'Rhine clinker')
    b.block(0,0,.744,6.309,4.111,.082,'Domplatte')
    for j in range(7):
        x = (j-3)*.874
        h = (1.373,1.732,1.816,1.726,1.192,1.467,1.421)[j]
        f = -2.033+(.513 if j in (0,4,5) else 0.)
        b.block(x,(2.031+f)/2,(h+.791)/2,.867,2.031-f,h-.787,'Rhine clinker')
        b.block(x,f-.019,.561,.791,.053,.329,glass)
        b.block(x,-2.044,.356,.751,.071,.487,'cool' if j%3 else 'curtain')
        for i in range(5):
            b.block(x+(i-2)*.19,-2.083,.347,.018,.021,.515,'iron')
        def arc(t,y):
            return x-.451+.868*sin(pi*t/2),y,h+.654*(1-cos(pi*t/2))
        for i in range(7):
            low,high = i/7,(i+1)/7
            a,c = arc(low,f-.013),arc(high,f-.013)
            panel(b,[a,c,arc(high,2.07),arc(low,2.07)],copper)
            panel(b,[(a[0],a[1],h-.04),(c[0],c[1],h-.04),c,a],copper)
            for y in (f-.032,f+.572,f+1.157,f+1.662,f+2.228,f+2.816,2.066):
                bar(b,arc(low,y),arc(high,y),.014,.019,'Lead seam')
        b.block(x+.406,(2.051+f)/2,h+.321,.028,2.065-f,.654,glass)
        b.block(x+.411,(2.051+f)/2,h+.651,.056,2.059-f,.057,'Domplatte')
        for i in range(8):
            b.block(x+.429,f+i*(2.051-f)/7,h+.317,.024,.029,.653,'Lead seam')
        pane(b,x,f-.056,h-.194,.787,.169,'cool' if j%3 else 'honey')
    place(b,'Ludwig • zinc lanterns',u,v)
    b = city_parts()
    b.block(0,0,.131,.579,.549,.262,'Domplatte')
    for p,q in [((.26,0,.257),(-.39,0,.973)),((-.25,0,.264),(.511,0,1.066)),
                ((-.33,-.053,.472),(.233,-.053,1.337))]:
        bar(b,p,q,.096,.114,'Rhein red')
    place(b,'Ludwig • painted steel',8.638,2.593)
    lamp('Gallery entrance',xyz(*bank(11.647,1.975),.581),1.886,.266,'ffcb93')


surface('Cast bronze','605948',.38,.61,('324136',(9,9,9),.002))


def equestrian():
    """Small cast figures above the four flights of stairs."""
    bronze = 'Cast bronze'
    for side in (-1,1):
        for sign in (-1,1):
            b = city_parts()
            frieze(b,0,0,[(0,.56,.946),(.057,.557,.948),(.119,.473,.846),
                          (.282,.432,.787),(.32,.534,.871)],'Eifel stone')
            b.block(0,0,.348,.493,.821,.058,bronze)
            lathe(b,0,.032,[(.588,.042),(.632,.085),(.744,.107),(.802,.06)],
                  bronze,9,stretch=2.487)
            for a in (-1,1):
                # Bent knee on the leading leg, rear hock tilted back.
                p = (.054*a,-.147,.707)
                q = (.071*a,-.243 if a<0 else -.147,.554)
                r = (.074*a,-.154 if a<0 else -.202,.444 if a<0 else .376)
                b.tube(p,q,.037,bronze,.023,6)
                b.tube(q,r,.021,bronze,.014,6)
                b.vertical(r[0],r[1],r[2]-.028,r[2]+.019,.031,bronze,.018,6)
                b.tube((.051*a,.189,.727),(.073*a,.252,.524),.056,bronze,.017,7)
                b.tube((.073*a,.252,.524),(.066*a,.181+a*.083,.374),.022,bronze,.015,6)
                b.tube((.059*a,0,.852),(.104*a,-.094,.721),.042,bronze,.027,6)
                b.tube((.104*a,-.094,.721),(.097*a,-.054,.607),.031,bronze,.024,6)
                b.tube((.071*a,.003,.951),(.072*a,-.175,.862),.029,bronze,.021,6)
                b.tube((.029*a,-.241,.917),(.033*a,-.259,1.022),.021,bronze,.004,5)
            b.tube((0,.228,.751),(0,.369,.553),.044,bronze,.018,7)
            b.tube((0,-.144,.705),(0,-.231,.933),.093,bronze,.051,7)
            b.tube((0,-.244,.927),(0,-.362,.851),.064,bronze,.031,7)
            b.vertical(0,.017,.771,.983,.067,bronze,.088,7)
            b.vertical(0,-.013,.958,1.073,.037,bronze,.052,7)
            b.vertical(0,-.013,1.059,1.094,.074,bronze,.056,8)
            b.vertical(0,-.013,1.091,1.142,.024,bronze,.006,6)
            v = (.572 if side==1 else deutz-.572)
            u = crossing+1.989*sign
            place(b,'Hohenzollernbrücke • bronze horseman',u,v,1.416,0 if side==1 else pi)
            wash('Abutments',(u-sign*.088,v-side*.71,.913),(u,v,1.78),4.721,.553)


surface('Enamel','ffeed3',.37,.12,('eee0ce',(6,7,9),.004))
surface('Boot stripe','152a37',.38,.33)
surface('Paddle red','c92a23',.461,.14,('9e3223',(8,7,1),.004))
surface('Rhine yellow','ffb135',.34,.32,('d17018',(9,7,2),.004),.323)


def ship_hull(b,w,h):
    # Broader stern to the left, pointed bow to the right. The sheer
    # lifts the last few metres of railing above the saloon floor.
    white = 'Enamel'
    outline = [(-1.,-.36),(-.941,-.81),(-.737,-.98),(-.435,-1.),(.486,-1.),
               (.674,-.96),(.811,-.788),(.929,-.446),(.989,-.094)]
    outline += [(x,-y) for x,y in reversed(outline)]

    def edge(x,y,z,scale=1.):
        sheer = .51*max(0,x-.586)**2
        return x*w*scale,y*h*scale,z+sheer
    def hull(z,scale):
        return [edge(x,y,z,scale) for x,y in outline]

    for low,high,a,c,m in [(-.186,.045,.873,.981,'Paddle red'),
                           (.045,.091,.981,.986,'Boot stripe'),
                           (.091,.237,.982,.997,white),
                           (.237,.283,.998,1.,'Boot stripe'),
                           (.283,.292,.989,.988,'timber')]:
        rings(b,[hull(low,a),hull(high,c)],m)
    rail = hull(.442,.989)
    for j,a in enumerate(rail):
        b.tube(rail[j-1],a,.012,white,n=5)
        b.vertical(a[0],a[1],a[2]-.167,a[2],.009,white,n=5)
    for side in (-1,1):
        for x in (-.754,-.663,-.562,.533,.632,.742):
            y = side*h*(.88 if abs(x)>.72 else .952)
            b.tube((w*x,y*.944,.17),(w*x,y*1.051,.17),.038,'Boot stripe',n=8)


def sun_deck(b,x,z,w,depth,m=11):
    b.block(x,0,z,w,depth,.041,'Enamel')
    b.block(x,0,z+.021,w-.044,depth-.028,.022,'timber')
    for side in (-1,1):
        y = side*(depth*.5-.014)
        for i in range(m):
            b.vertical(x+w*(i/(m-1)-.5),y,z,z+.158,.008,'Enamel',n=5)
        for height in (.084,.152):
            b.block(x,y,z+height,w,.015,.014,'Enamel')
            b.block(x+w*side*.5,0,z+height,.017,depth,.013,'Enamel')


def saloon(b,x,z,w,depth,h,n,r):
    b.block(x,0,z+h*.5,w,depth,h,'Enamel')
    b.block(x,0,z+h*.168,w+.012,depth+.027,h*.181,'Paddle red')
    for side in (-1,1):
        for i in range(n):
            u = x+(i+.5-n/2)*w/n
            pane(b,u,side*(depth/2+.014),z+h*.286,w*.761/n,h*.651,
                 r.choice(('honey','Coach glazing','curtain','Coach glazing')))
        for j in range(4):
            b.block(x+side*w/2,(j-1.5)*depth/4,z+h*.588,.028,.199*depth,h*.598,
                    'Coach glazing' if j!=1 else 'honey')


def flag(b,x,z):
    b.vertical(x,0,z-.531,z+.021,.009,'iron',.006,5)
    for j,c in enumerate(('Rhine yellow','Rhein red','iron')):
        h = z-.155+j*.053
        panel(b,[(x,0,h),(x,0,h+.053),(x-.168,-.044,h+.046),(x-.168,-.044,h-.007)],c)
        panel(b,[(x-.168,-.044,h-.007),(x-.168,-.044,h+.046),
                 (x-.285,-.009,h+.019),(x-.285,-.009,h-.034)],c)


def paddle_steamer():
    """A white excursion steamer passing in front of the old town."""
    u,v = -4.235,-3.658
    b = city_parts()
    ship_hull(b,2.32,.457)
    r = Random(1337)
    saloon(b,-.071,.289,3.176,.724,.326,16,r)
    sun_deck(b,-.124,.619,3.412,.935,18)
    saloon(b,.704,.642,.821,.531,.243,5,r)
    b.block(.704,0,.906,.946,.624,.067,'Enamel')
    b.block(.704,0,.931,.921,.591,.027,'Boot stripe')
    for x in (-1.478,-1.249,-1.013,-.758):
        for sign in (-1,1):
            b.block(x,sign*.221,.696,.12,.271,.073,'timber')
            b.block(x-.077,sign*.221,.742,.034,.277,.144,'Paddle red')
    for side in (-1,1):
        x = -.281
        y = side*.494
        b.block(x,y,.418,.986,.314,.399,'Enamel')
        b.block(x,y,.597,1.068,.363,.051,'Boot stripe')
        b.tube((x,y,.231),(x,y*1.361,.231),.314,'Paddle red',n=24)
        b.tube((x,y*1.353,.231),(x,y*1.374,.231),.257,'Enamel',n=24)
        b.tube((x,y*1.356,.231),(x,y*1.418,.231),.069,brass,n=12)
        for j in range(12):
            a = j*pi/6
            u0 = x+.233*cos(a)
            z0 = .231+.233*sin(a)
            b.tube((x,y*1.38,.231),(u0,y*1.38,z0),.015,'Paddle red',n=5)
        for k in range(5):
            b.vertical(x+.21*(k-2),y*1.263,.619,.774,.011,'Enamel',n=5)
        b.block(x,y*1.263,.768,1.033,.019,.017,'Enamel')
        b.vertical(1.015,side*.309,.923,.972,.028,bulb,n=6)
    for z,w,h,m in [(.642,.191,.108,'Boot stripe'),(.75,.137,.483,'Rhine yellow'),
                    (1.233,.143,.07,'Paddle red'),(1.302,.144,.112,'Boot stripe'),
                    (1.404,.158,.032,'iron')]:
        b.vertical(-.29,0,z,z+h,w,m,n=16)
    b.vertical(1.438,0,.592,1.498,.021,'timber',.012,6)
    b.vertical(1.438,0,1.479,1.54,.027,bulb,n=7)
    b.tube((1.438,0,1.383),(2.221,0,.469),.006,'iron',n=4)
    b.tube((1.438,0,1.297),(-.291,0,1.054),.006,'iron',n=4)
    b.tube((1.438,-.268,1.241),(1.438,.268,1.241),.011,'timber',n=5)
    flag(b,-2.142,.843)
    place(b,'Rhine • paddle steamer',u,v,water_level,radians(-4.53))
    lamp('Saloon',xyz(*bank(u+.487,v-.658),water_level+.643),1.127,.285,'ffba65')
    lamp('Paddles',xyz(*bank(u-.841,v-.804),water_level+.633),.914,.263,'ffb958')


def river_boats():
    group('14  •  Excursion boats')
    paddle_steamer()
    for j,(u,v,a) in enumerate(((-20.66,-1.891,-.063),(18.714,-6.548,.051))):
        b = city_parts()
        ship_hull(b,1.667,.36)
        saloon(b,-.112,.283,2.416,.592,.28,11,Random(2922+j))
        sun_deck(b,-.167,.557,2.679,.686,10)
        saloon(b,.662,.579,.568,.487,.209,3,Random(1532+j))
        b.block(.662,0,.797,.627,.561,.04,'Enamel')
        b.vertical(.677,0,.809,1.137,.016,'iron',.009,6)
        b.vertical(.677,0,1.111,1.156,.026,bulb,n=6)
        flag(b,-1.461,.841)
        place(b,'Rhine • passenger launch',u,v,water_level,a+pi*j)
        lamp('Cabin',xyz(*bank(u,v-.531),water_level+.443),.87,.219,'ffc580')


def terrace():
    """Open flight from the quayside into the cathedral close."""
    group('13  •  Domplatte')
    b = city_parts()
    u = -1.369
    run = .111
    for i in range(11):
        z = dom_level*(i+1)/11
        y = (i-10)*run
        b.block(0,y,(z-.021)/2,3.17,run+.002,z-.021,'Eifel stone')
        b.block(0,y-.003,z-.014,3.177,run+.021,.028,'Domplatte')
        for side in (-1,1):
            x = side*1.636
            b.block(x,y,(z+.112)/2,.136,run+.007,z+.112,'Pier granite')
            b.block(x,y,z+.127,.171,run+.023,.038,'Domplatte')
            if i in (0,5,10):
                b.vertical(x*.322,y,z-.028,z+.184,.013,girder,n=5)
    for side in (-1,1):
        x = side*.524
        b.tube((x,-1.194,.197),(x,.076,.987),.014,girder,n=5)
    place(b,'Domplatte • stair',u,2.104)
    b = city_parts()
    for x in (-3.998,-3.398,.72,1.324,1.928):
        arch(b,x,2.123,.073,.464,.521,.232,dark,8)
        archivolt(b,x,2.061,.362,.232,.232,.059,.089,'Gallery trim',8)
        for side in (-1,1):
            b.block(x+side*.262,2.084,.184,.064,.062,.383,'Gallery trim')
            pane(b,x+side*.106,2.115,.044,.169,.306,'curtain' if x<0 else 'honey')
        b.block(x,2.079,.125,.043,.041,.367,girder)
    for x,count in ((-4.342,7),(.414,11)):
        w = (count-1)*.199
        for k in range(count):
            b.vertical(x+k*.199,2.229,.744,.937,.017,girder,n=5)
        for z in (.819,.933):
            b.block(x+w/2,2.229,z,w,.029,.021,girder)
    place(b,'Domplatte • arcades',0,0)
    b = city_parts()
    for i in range(41):
        u0 = (i-20)*2.184
        for side in (-1,1):
            b.vertical(u0+side*.146,.148,.008,.112,.034,'iron',.026,6)
            b.vertical(u0+side*.146,.148,.093,.126,.046,'iron',n=6)
        for z in (-.086,-.497):
            b.block(u0,-.051,z,.126,.067,.121,'Pier granite')
        b.block(u0,-.064,-.29,.112,.049,.433,'timber')
    place(b,'Rhein • bollards',0,0)
    for x in (-1.395,1.24):
        wash('Quay lights',(x,.252,.211),(x,1.891,.442),3.927,.767)


leaf_tones = [('333e2a','4a672c','809733','adba3e','d9c351'),
              ('293d30','455c28','729132','93a83e','bec54a'),
              ('213e39','3e6231','597935','839846','aab563'),
              ('493d23','816322','b48527','daac3c','edc364')]
for colors in leaf_tones:
    for tone in colors:
        foliage('Linden '+tone,tone)
leaf_haze = [District('Linden canopy • interior',3186+k,.094+.067*k)
             for k in range(4)]
surface('Linden bark','745744',.77,texture=('3b3023',(9,8,.86),.012))


def plume(b,p,r,tall,colors,rng,detail):
    """A rounded clump, with a spray of fine leaves crossing the silhouette."""
    rows = []
    for j,(z,rad) in enumerate(((-.87,.322),(-.181,.968),(.614,.793),(.983,.237))):
        row = []
        for i in range(7):
            a = (i+j*.271)*2*pi/7
            w = rad*r*rng.uniform(.624,.837)
            row.append(p+Vector((w*cos(a),w*sin(a),r*tall*(.816*z+.083*sin(a*3)))))
        rows.append(row)
    rings(b,rows,colors[rng.choice((0,1,1,2))])
    for i in range((14,52,146)[detail]):
        a = i*2.399+rng.uniform(-.191,.184)
        z = rng.uniform(-.934,.973)
        u = sqrt(1-z*z)
        normal = Vector((u*cos(a),u*sin(a),z*tall))
        cross = Vector((-sin(a),cos(a),rng.uniform(-.321,.483)))
        stem = p+normal*r*rng.uniform(.533,.792)
        tip = stem+(normal-up*.213)*r*rng.uniform(.331,.598)
        pad = cross*r*rng.uniform(.107,.182)
        mid = stem.lerp(tip,.479)+up*.081*r
        color = rng.choice((0,1,1,2,2)) if z<-.24 else rng.choice((1,2,2,2,3,3,4))
        panel(b,[stem,mid-pad,tip,mid+pad],colors[color])


def linden(u,v,z,h,tone,spread,*,detail=1,pit=False):
    r = Random(round(887*u+811*v))
    colors = ['Linden '+t for t in leaf_tones[tone]]
    x,d = bank(u,v)
    shade = city_parts()
    trunk = city_parts()
    wood = 'Linden bark'
    if pit:
        trunk.vertical(0,0,0,.076,.129*h,'Eifel stone',n=12)
        trunk.vertical(0,0,.074,.081,.114*h,'earth',n=12)
    base = Vector((r.uniform(-.033,.033)*h,0,h*.364))
    trunk.tube((0,0,-.118),base,.024*h,wood,.016*h,7)
    count = 8 if detail else 6
    for j in range(count):
        a = j*2.399+r.uniform(-.174,.185)
        t = j/(count-1)
        w = (.187-.166*t*t)*h*spread
        reach = Vector((w*cos(a),w*sin(a),(.173+.339*t)*h))
        p = base+reach
        if detail:
            branch = base+.514*reach
            branch.z -= r.uniform(.023,.073)*h
            trunk.tube(base,branch,.014*h,wood,.008*h,5)
            trunk.tube(branch,p,.008*h,wood,.004*h,5)
        else:
            trunk.tube(base,p,.012*h,wood,.004*h,4)
        for k in range(2 if detail else 1):
            c = a+pi*(.43+k)
            w = .066*h if detail else .017*h
            center = p+Vector((w*cos(c),w*sin(c),h*r.uniform(-.044,.031)))
            radius = h*spread*r.uniform(.136,.193)
            plume(shade,center,radius,1.139/spread,colors,r,detail)
    trunk.draw('Köln • lime branches',x,d,z)
    if d>5.14:
        ob = leaf_haze[min(3,int((d-5.14)/7.))].finish(shade,x,d,z)
    else:
        ob = shade.draw('Linden canopy • Köln',x,d,z)
    faces = ob.data.polygons
    faces.foreach_set('use_smooth',[True]*len(faces))
    ob['breeze'] = .32


street_trees = (-37.3,-35.7,-33.7,-31.4,-29.5,-27.4,-24.4,-23.12,-21.876,
                -19.42,-17.24,-15.915,-14.09,-12.21,-10.471,-8.73,-7.41,
                -5.411,-4.269,-2.661,.453,1.921,8.082,9.671,11.141,13.246,
                14.869,16.993,18.607,21.262,23.781,25.173,27.983,29.017,
                31.883,33.472,35.182,36.727,38.882)


def trees():
    group('15  •  Street trees')
    r = Random(9483)
    for i,u in enumerate(street_trees):
        small = -3.871<u<2.947
        h = r.uniform(1.084,1.342) if small else r.uniform(1.268,1.969)
        v = .729 if small else r.uniform(.547,.736)
        linden(u,v,0,h,r.choice((0,0,1,1,2)),r.uniform(.793,1.196),pit=True)
    for j in range(11):
        v = 4.009+2.762*j
        for i in range(28):
            u = (i-12)*2.813+r.uniform(-.743,.696)
            x,d = bank(u,v)
            if abs(x)>30.83 or d>34.631:
                continue
            if -4.862<u<7.422 and v<14.1 or abs(u-crossing)<2.032 and v<22.36:
                continue
            if -14.948<u< -10.347 and 6.9<v<12.18 or 8.049<u<16.383 and v<6.82:
                continue
            if 18.37<u<20.931 and 19.52<v<22.551:
                continue
            linden(u,v,ground(d),r.uniform(1.249,2.621),r.choice((0,1,1,2)),
                   r.uniform(.718,1.238),detail=0)

    group('15  •  Deutzer Ufer')
    # Small groups along the promenade, with breaks between the branches
    # for the train and water. Leave both stair approaches unobstructed.
    for i in range(30):
        u = -49.128+i*2.141+r.uniform(-.591,.624)
        if abs(u-crossing)<3.211:
            continue
        s = r.uniform(2.302,3.947)
        h = r.uniform(1.762,3.11) if u< -11.41 else r.uniform(1.552,2.392)
        linden(u,shoreline(u)-s,0,h,r.randrange(3),r.uniform(.886,1.132),detail=2)
    for row in range(9):
        for i in range(19):
            u = -51.727+i*3.417+r.uniform(-.867,.781)
            s = 5.817+row*3.822+r.uniform(-1.214,1.685)
            if abs(u-crossing)<2.713 or abs(s-gravel(u)-.48)<1.361:
                continue
            v = shoreline(u)-s
            x,d = bank(u,v)
            if abs(x)>26.274 or d< -100.38 or r.random()<.242:
                continue
            z = meadow(u,s)
            h = r.uniform(1.574,3.738)
            linden(u,v,z,h,r.choice((0,0,1,1,2,2,3)),r.uniform(.869,1.216),
                   detail=2 if -84<d< -48 else 1)


surface('China silk','fff5d4',.59,texture=('e9c799',(7,7,3),.004),glow=.111)
surface('Raspberry','c13b28',.63,texture=('932720',(7,7,3),.004))


def lantern(u,v,z,h,light):
    b = city_parts()
    lathe(b,0,0,[(0,.059),(.071,.049),(.147,.026),(h-.172,.014),
                 (h-.151,.065)],girder,7)
    b.vertical(0,0,h-.145,h-.038,.046,bulb,.063,8)
    lathe(b,0,0,[(h-.039,.087),(h+.015,.034),(h+.067,.011)],girder,8)
    place(b,'Rhein • lamps',u,v,z)
    if light:
        lamp('Walkway',xyz(*bank(u,v-.112),z+h-.273),4.129*h,.177,'ffbe67')


def cafe(u,v,r,canopy):
    b = city_parts()
    b.vertical(0,0,0,.121,.021,'iron',.013,6)
    b.vertical(0,0,.117,.146,.127,'timber',n=10)
    for side in (-1,1):
        for y in (-.043,.043):
            b.block(side*.182,y,.056,.017,.015,.114,'iron')
        b.block(side*.178,0,.088,.106,.124,.023,'timber')
        b.block(side*.229,0,.151,.021,.118,.129,'timber')
        b.vertical(side*.076,.013,.145,.197,.019,'China silk',n=6)
    if canopy:
        b.vertical(0,0,.141,.578,.011,'timber',n=6)
        b.vertical(0,0,.578,.608,.023,brass,.007,6)
        color = r.choice(('Raspberry','China silk','China silk','Markt saffron'))
        for i in range(10):
            a,c = i*.2*pi,(i+1)*.2*pi
            mat = color if i%2==0 else 'China silk'
            p = Vector((.365*cos(a),.365*sin(a),.446))
            q = Vector((.365*cos(c),.365*sin(c),.446))
            panel(b,[p,q,(0,0,.578)],mat)
            panel(b,[p-up*.037,q-up*.037,q,p],mat)
    place(b,'Fischmarkt • bistro',u,v,0,r.uniform(-.276,.276))


def bench(u):
    angle = atan2(shoreline(u+.137)-shoreline(u-.137),.274)
    b = city_parts()
    for side in (-1,1):
        x = .191*side
        b.block(x,0,.077,.032,.168,.151,girder)
        b.block(x,-.087,.149,.029,.038,.243,girder)
    for j in range(3):
        b.block(0,.053*(j-1),.144,.534,.043,.041,'timber')
        b.block(0,-.056,.166+.058*j,.553,.031,.044,'timber')
    place(b,'Deutz • park bench',u,shoreline(u)-1.634,.023,angle)


def promenades():
    group('15  •  Rheinpromenade')
    r = Random(7763)
    people = []
    def walk(u,v,n,z=0):
        people.append((*bank(u,v),z,n))
    for i,(a,b) in enumerate(zip(street_trees,street_trees[1:])):
        u = (a+b)*.5
        if 2.317<u<7.619:
            continue
        if i%2==0 or -8.423<u<2.166:
            lantern(u,.293,0,r.uniform(.631,.784),abs(u)<24.51)
        if -22.61<u< -4.5 or 9.064<u<13.767:
            cafe(u,1.179,r,True)
            if b-a>1.857:
                cafe(u-.651,1.211,r,False)
        if not -3.153<u<.39:
            walk(u+r.uniform(-.152,.242),.714,r.choice((1,1,2,2,3)))
        if b-a>1.6:
            walk(u-.416,.369,r.choice((1,2)))
    for u,v,n in ((-3.969,2.563,2),(-3.24,3.821,1),(-3.709,4.186,3),
                  (-2.597,2.853,2),(-2.018,2.313,2),(-1.274,2.866,3),
                  (-.454,2.632,2),(.819,2.688,1),(1.741,2.526,2)):
        walk(u,v,n,dom_level)
    for u in (-2.312,-1.167,-.183):
        i = r.randint(1,7)
        walk(u,2.104+(i-10)*.111,1,dom_level*(i+1)/11)
    for i in range(13):
        v = -1.546-i*2.382+r.uniform(-.472,.334)
        walk(crossing-1.461,v,1,track_z)
        if i%3:
            walk(crossing-1.461,v+.159,1,track_z)
    for i in range(22):
        u = -48.731+i*3.103
        if abs(u-crossing)<2.986:
            continue
        v = shoreline(u)
        lantern(u,v-1.756,.023,r.uniform(.78,.957),i%3!=1)
        if i%3:
            bench(u+.782)
        walk(u,v-.739,r.choice((1,2,2,3)),.023)
        if i%2:
            c = u-.887
            walk(c,shoreline(c)-1.129,r.choice((1,2)),.023)
    clothes = ('c98540','b5321f','e8b035','f2e4c8','f8ebda','335a82','92574c',
               '2d5053','444c62','566777','bc6351')
    strollers('Rhein • evening walk',977,people,clothes,.243)
    for x in (-19.332,-15.482,-11.71,-7.638,-4.935):
        wash('Fischmarkt', (x,.721,.216),(x,1.917,.983),9.347,.831,'ffba72')
    for j in range(11):
        x = -20.295+3.874*j
        if abs(x-crossing)<1.771:
            continue
        wash('Riverside',(x,-.647,.363),(x,.259,-.113),2.894,.789,'ffbb72')
    for u in (crossing-2.417,crossing+2.417):
        wash('Stair lights',(u,deutz-3.823,.568),(u,deutz-1.622,1.118),5.949,.681)


rose_tones = [('9e213f','dc3d5c','ed7588','ffb199'),
              ('d3892d','f7bb36','ffda61','ffe797'),
              ('69304e','b05379','cf7499','f390c5'),
              ('9eaa75','d2d783','fff8d7','ffffff')]
for colors in rose_tones:
    for tone in colors:
        foliage('Rose '+tone,tone)


def shrub(u,v,z,h,flower,r):
    # Offset groups of blooms on a dark mass of leaves. Use the same depth
    # rows as the overstorey so the park canopy can pass in front of them.
    b = city_parts()
    palette = ['Linden '+c for c in leaf_tones[r.choice((0,1,2))]]
    for i in range(7):
        a = i*2.399
        radius = h*r.uniform(.286,.439)
        p = Vector((h*.452*cos(a),h*.319*sin(a),h*r.uniform(.224,.479)))
        plume(b,p,radius,1.163,palette,r,1)
        if flower is None:
            continue
        blooms = ['Rose '+c for c in rose_tones[flower]]
        for j in range(6):
            t = j*2.399+r.uniform(-.516,.517)
            w = r.uniform(.441,1.119)
            center = p+Vector((radius*w*cos(t),radius*w*sin(t),radius*(1.469-.583*w)))
            flower_r = radius*r.uniform(.151,.327)
            for k in range(4):
                a = t+k*pi/2
                step = Vector((cos(a),sin(a),.417))*flower_r
                cross = Vector((-sin(a),cos(a),.173))*flower_r*.771
                panel(b,[center,center+step-cross,center+1.528*step,center+step+cross],
                      r.choice(blooms))
    ob = place(b,'Linden canopy • rose beds',u,v,z)
    ob['breeze'] = .361


def gardens():
    group('15  •  Riverside planting')
    r = Random(2229)
    # Larger beds at the bends and scattered shrubs between the mature
    # trees. The trail itself and the views toward the bridge stay open.
    for i,(u0,count,side) in enumerate(((-40.794,8,-1),(-35.663,12,1),
                                      (-26.417,11,-1),(-22.174,8,1),
                                      (-15.66,12,1),(-9.489,7,-1),
                                      (-5.628,8,1),(-1.317,6,-1))):
        flower = (0,1,None,2,0,None,1,2)[i]
        for j in range(count):
            u = u0+.467*j
            s = gravel(u)+.463+side*r.uniform(1.176,1.381)
            z = meadow(u,s)
            shrub(u,shoreline(u)-s,z-.063,r.uniform(.473,.821),flower,r)
    for i in range(80):
        u = r.uniform(-48.,1.217)
        s = r.uniform(3.736,29.271)
        if abs(s-gravel(u)-.483)<2.6:
            continue
        v = shoreline(u)-s
        x,d = bank(u,v)
        if abs(x)>22.1 or d< -94.023:
            continue
        z = meadow(u,s)
        shrub(u,v,z-.066,r.uniform(.581,1.067),r.choice((None,None,None,0,1,3)),r)
    for j,u in enumerate((-15.893,-12.22,-7.412,-4.226,-3.513,.86,1.835,9.612,12.883)):
        b = city_parts()
        lathe(b,0,0,[(0,.139),(.148,.182),(.169,.189)],'Eifel stone',9)
        place(b,'Promenade • planter',u,1.123)
        shrub(u,1.123,.134,.264,(0,3,0,1)[j%4],r)


cathedral()
banks()
hohenzollern()
train()
approaches()
city()
horizon()
colonius()
great_st_martin()
fish_market()
ludwig()
equestrian()
river_boats()
terrace()
trees()
promenades()
gardens()
