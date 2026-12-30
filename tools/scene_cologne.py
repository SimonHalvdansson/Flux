"""Cologne. The twin spires and the three through arches at Hohenzollern.

u follows the Altstadt bank towards the station. v runs inland from the
river steps. The cathedral has its own axis within that street plan.
"""
from math import hypot, radians
from random import Random
import bmesh
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from city_districts import District
from hillside import Batch, C, S, TreeSpan, aim_camera, color, foliage, key, moments

pitch = 12.6
sight = radians(pitch)
distance = focus*1.295
aim_camera(xyz(0,-distance*cos(sight),2.5+distance*sin(sight)),pitch,500)
# The backdrop kit reads the camera, so it has to be in place.
import backdrop as bd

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


bd.air(evening='b7a2b2',day='a8c2de',night='243560')
koeln = bd.City('Köln',4711,near=12.,far=112.,top=.4375,level=-.03,start=-8.,turn=bank_angle,cell=(8.8,7.4),
                storey=.5,pitch=.37,shrink=.42,haze=(.04,.5),sky=.08,paint=78.)


def inland(x,d):
    """Distance from the quay of the Altstadt."""
    return (d+5.717)*cos(bank_angle)-(x+1.424)*sin(bank_angle)


def ground(d):
    return koeln.base(d)+.03


def shoreline(u):
    # The Deutz promenade curves out from below the rail embankment.
    return deutz-19.314*(1-exp(-(max(0.,1.62-u)/12.8)**2))


def meadow(u,s):
    rise = min(max((s-4.)*.131,0.),1.)
    edge = min(max((abs(u-crossing)-2.44)*.521,0.),1.)
    return rise*edge*(.251+.324*sin(u*.37+s*.144)+.283*cos(s*.481-u*.122))


def gravel(u):
    return 10.77+2.18*sin(u*.299)+3.314*cos(u*.099)


def ease(t):
    t = min(max(t,0.),1.)
    return t*t*(3-2*t)


def esplanade(u):
    """How far the terrace above the river steps reaches out from the old line of the bank."""
    return 3.8*ease((-11.5-u)/11.)


def tread(u):
    # Narrow stairs at the bridge head widen into tiers to sit on.
    return .22+.38*ease((-2.5-u)/5.5)


def inland_edge(u):
    # A bay behind the kiosk makes room for its tables.
    return 2.014+1.9*ease((u+30.4)/1.6)*ease((-21.2-u)/1.6)


riser = .092


def outward(u,off):
    """The point off metres out from the old line of the bank, at right angles to it."""
    slope = (shoreline(u+.01)-shoreline(u-.01))/.02
    n = hypot(slope,1.)
    return u-slope/n*off,shoreline(u)+off/n


def heading(u):
    """Bearing of the shore at u, seen from the axis of the bank."""
    return atan2(shoreline(u+.05)-shoreline(u-.05),.1)


def on_step(u,j,t=.5):
    """A place on tier j, with t running from the back of the tread to its edge."""
    return (*outward(u,esplanade(u)+tread(u)*(j+t)),.021-riser*j)


def note(ob,label,values):
    """Hand each vertex its place in the plan, for the joints and paths of the shader."""
    ob.data.attributes.new(label,'FLOAT_VECTOR','POINT').data.foreach_set(
        'vector',[w for v in values for w in v])


class Figure:
    """A number in a material, so that a plan can be written as plain arithmetic."""
    def __init__(self,tree,socket):
        self.tree,self.socket = tree,socket

    def do(self,op,*rest,clamp=False):
        n = self.tree.nodes.new('ShaderNodeMath')
        n.operation,n.use_clamp = op,clamp
        for slot,v in zip(n.inputs,(self,*rest)):
            if isinstance(v,Figure):
                self.tree.links.new(v.socket,slot)
            else:
                slot.default_value = v
        return Figure(self.tree,n.outputs[0])

    def __add__(self,v): return self.do('ADD',v)
    def __sub__(self,v): return self.do('SUBTRACT',v)
    def __mul__(self,v): return self.do('MULTIPLY',v)
    __radd__,__rmul__ = __add__,__mul__
    def __rsub__(self,v): return self*-1.+v
    def below(self,edge,soft=.03):
        """1 below the edge, 0 above it, with a soft change of the given width."""
        return ((edge-self)*(1./soft)).do('ADD',.5,clamp=True)
    def above(self,edge,soft=.03): return 1.-self.below(edge,soft)
    def reach(self,v,x,y):
        """Distance from a point of the plan."""
        a,b = self-x,v-y
        return (a*a+b*b).do('SQRT')


class Plan:
    """Draws on the ground of a material, in the coordinates that note() stored."""
    def __init__(self,mat,label):
        self.tree = mat.node_tree
        self.shader = self.tree.nodes['Principled BSDF']
        n = self.tree.nodes.new('ShaderNodeAttribute')
        n.attribute_name = label
        self.place = n.outputs['Vector']
        split = self.tree.nodes.new('ShaderNodeSeparateXYZ')
        self.tree.links.new(self.place,split.inputs[0])
        self.axes = [Figure(self.tree,s) for s in split.outputs]
        self.tone = self.shader.inputs['Base Color'].links[0].from_socket

    def scaled(self,x,y):
        n = self.tree.nodes.new('ShaderNodeVectorMath')
        n.operation = 'MULTIPLY'
        self.tree.links.new(self.place,n.inputs[0])
        n.inputs[1].default_value = (x,y,0.)
        return n.outputs[0]

    def noise(self,x,y,detail=2.):
        n = self.tree.nodes.new('ShaderNodeTexNoise')
        self.tree.links.new(self.scaled(x,y),n.inputs['Vector'])
        n.inputs['Scale'].default_value,n.inputs['Detail'].default_value = 1.,detail
        return Figure(self.tree,n.outputs[0])

    def cells(self,x,y):
        """Distance to the nearest of many scattered points, and three random figures of that point."""
        n = self.tree.nodes.new('ShaderNodeTexVoronoi')
        self.tree.links.new(self.scaled(x,y),n.inputs['Vector'])
        n.inputs['Scale'].default_value = 1.
        split = self.tree.nodes.new('ShaderNodeSeparateColor')
        self.tree.links.new(n.outputs['Color'],split.inputs[0])
        return Figure(self.tree,n.outputs['Distance']),[Figure(self.tree,s) for s in split.outputs]

    def paint(self,tone,share,blend='MIX'):
        n = self.tree.nodes.new('ShaderNodeMixRGB')
        n.blend_type = blend
        self.tree.links.new(share.socket,n.inputs[0])
        self.tree.links.new(self.tone,n.inputs[1])
        n.inputs[2].default_value = color(tone)
        self.tone = n.outputs[0]

    def finish(self):
        self.tree.links.new(self.tone,self.shader.inputs['Base Color'])


def paving(name,wide,deep):
    """Joints between large slabs that follow the curve of the bank, no two slabs quite alike."""
    p = Plan(material(name),'Slabs')
    u,v,edge = p.axes
    a,b = u*(1./wide),v*(1./deep)
    grain = p.tree.nodes.new('ShaderNodeTexWhiteNoise')
    cell = p.tree.nodes.new('ShaderNodeCombineXYZ')
    for slot,w in zip(cell.inputs,(a.do('FLOOR'),b.do('FLOOR'))):
        p.tree.links.new(w.socket,slot)
    p.tree.links.new(cell.outputs[0],grain.inputs['Vector'])
    p.paint('8f7f6d',Figure(p.tree,grain.outputs['Value'])*.32)
    for w,size in ((a,wide),(b,deep)):
        p.paint('7d6f60',((w.do('FRACT')-.5).do('ABSOLUTE')*size).above(size/2-.014,.02)*.6)
    # A pale strip along the edge of each tread, worn stone behind it.
    p.paint('fff3dc',edge.above(.83,.05)*.75)
    p.paint('6f6152',edge.below(.07,.1)*edge.above(.0001,.0001)*.55)
    p.finish()


surface('Boulevard stone','dfcdb2',.71,texture=('c2ae93',(3,2.6,3),.006))
surface('Boulevard flags','d5c3a9',.72,texture=('b7a48c',(2.4,2.6,3),.006))
paving('Boulevard stone',.93,9.)
paving('Boulevard flags',.62,.62)


def trail(u):
    """Where the middle of the old gravel path runs, inland of the bank."""
    return gravel(u)+.484


def footpath(s):
    """The new path from the landing stage up through the park, u for a distance from the bank."""
    return -17.1+.9*sin(s*.19)-.0045*s*s


# Places in the park: along the bank, then inland from its old line.
crossing_u,crossing_s = -17.24,12.74
gate_u,gate_s = -20.6,5.9
play_u,play_s = -11.9,8.7
garden = (.35,2.95,4.8,16.6)


def park_plan():
    """Paths, mown bands, long grass and flowers, drawn into the one rolling surface of the park."""
    p = Plan(material('Deutz green'),'Park')
    u,v,s = p.axes
    fine,broad = p.noise(3.1,3.1),p.noise(.23,.23,3.)
    edge = (fine-.5)*.34
    # Bands of the mower, and the long grass that it leaves to the insects.
    band = ((u*.93+v*.37)*4.3).do('SINE')
    path = s-(u*.299).do('SINE')*2.18-(u*.099).do('COSINE')*3.314-11.254
    way = u+17.1-(s*.19).do('SINE')*.9+s*s*.0045
    meadow_ = (broad+(path.above(1.5,2.)-.5)*.09).above(.545,.05)
    p.paint('90ab4d',band.above(0.,.5)*.55)
    p.paint('5f7f31',(broad.below(.42,.12))*.5)
    p.paint('b0a45c',meadow_*(fine*.75+.15))
    p.paint('55722c',meadow_*p.noise(9.,3.).below(.44,.1)*.6)
    for size,share,radius,tones in ((5.2,.36,.21,('fbf3e2','f3ca35','fbf3e2')),(3.7,.3,.19,('d6452f','8f6fb5','f3ca35'))):
        away,(a,c,e) = p.cells(size,size)
        for k,tone in enumerate(tones):
            p.paint(tone,away.below(radius,.1)*meadow_*c.above(1-share,.01)*a.above(k/3,.01)*a.below((k+1)/3,.01))
    # Gravel, with a trodden margin in the grass on both sides.
    for line,wide in ((path+edge*.3,.47),(way+edge*.3,.3)):
        off = line.do('ABSOLUTE')
        beside = s.above(1.6,.2)
        p.paint('8f8450',off.below(wide+.13,.24)*beside*.75)
        p.paint('d3c3a5',off.below(wide,.05)*beside)
        p.paint('a8977a',off.below(wide,.05)*beside*p.noise(6.,6.).below(.45,.12)*.45)
    # Sand under the playground, gravel in the beer garden, slabs where the two paths meet.
    x,y = play_u,shoreline(play_u)-play_s
    sand = u.reach(v,x-.05,y+.05)+edge*1.2
    p.paint('8f8450',sand.below(2.12,.3)*.8)
    p.paint('d8bd8a',sand.below(1.98,.1))
    p.paint('b99a68',sand.below(1.98,.1)*fine.below(.46,.12)*.5)
    u0,u1,s0,s1 = garden
    yard = (u+edge*.6).above(u0-.35,.12)*(u+edge*.6).below(u1+.5,.12)*(s+edge).above(s0-.5,.2)*(s+edge).below(s1+.4,.2)
    p.paint('cdb892',yard)
    p.paint('a18d6b',yard*fine.below(.47,.14)*.5)
    x,y = crossing_u,shoreline(crossing_u)-crossing_s
    ring = u.reach(v,x,y)
    p.paint('dccbb0',ring.below(1.62,.05))
    p.paint('94836e',(ring*3.7).do('FRACT').below(.12,.06)*ring.below(1.62,.05)*.6)
    p.finish()


def deutz_steps():
    """The broad river steps of Deutz, and the level terrace on top of them."""
    b = city_parts()
    plan = []
    for j in range(7):
        z = .021-riser*j
        low = -1.05 if j==6 else z-riser
        for t0,t1,z0,z1 in ((0,1,z,z),(1,1,z,low)):
            for i in range(103):
                u = i*.814-51.834
                rim = [(*outward(w,esplanade(w)+tread(w)*(j+t)),h)
                       for w,t,h in ((u,t0,z0),(u+.814,t0,z0),(u+.814,t1,z1),(u,t1,z1))]
                panel(b,rim,'Boulevard stone' if t0<t1 else 'Eifel stone')
                plan.extend((w+.31*j,.5,t) for w,t in ((u,t0),(u+.814,t0),(u+.814,t1),(u,t1)))
    note(place(b,'Bank',0,0),'Slabs',plan)

    # The level promenade meets the stairs at the two abutments.
    def point(i,j):
        u = 32.008-i*.814
        x,y = outward(u,-inland_edge(u) if j else esplanade(u))
        return xyz(*bank(x,y),.023)
    walk = grid_mesh('Towpath',103,1,point,'Boulevard flags')
    note(walk,'Slabs',[(32.008-i*.814,(-inland_edge(32.008-i*.814) if j else esplanade(32.008-i*.814)),0.)
                       for i in range(104) for j in range(2)])
    for edge in (lambda u: esplanade(u)-.43,lambda u: .12-inland_edge(u)):
        b = city_parts()
        for i in range(103):
            u = i*.814-51.834
            panel(b,[(*outward(w,edge(w)+t),.032)
                     for w,t in ((u,0),(u+.814,0),(u+.814,.11),(u,.11))],'Eifel stone')
        place(b,'Ground cover • paving course',0,0)


def trim_water():
    """Cut the shared sheet of water where it runs on below the two banks."""
    sheet = sc.objects['Inlet'].data
    b = bmesh.new()
    b.from_mesh(sheet)
    away = []
    for f in b.faces:
        p = f.calc_center_median()
        x,d = C*p.x-S*p.y,S*p.x+C*p.y
        u = (x+1.424)*cos(bank_angle)+(d+5.717)*sin(bank_angle)
        if not shoreline(u)-1.6<inland(x,d)<1.2:
            away.append(f)
    bmesh.ops.delete(b,geom=away,context='FACES')
    b.to_mesh(sheet)
    b.free()


def banks():
    group('10  •  Rhine')
    water(water_level,-73,14,36)
    trim_water()

    def altstadt(i,j):
        x,d = bank(i*3.25-64.78,j*3.2)
        return xyz(x,d,ground(d))
    grid_mesh('Road bed',40,5,altstadt,'Rheingarten')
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
    lawn = grid_mesh('Road bed',128,61,park,'Deutz green')
    note(lawn,'Park',[(u,shoreline(u)-s,s) for u in (32.008-i*.814 for i in range(129))
                      for s in (gravel(u)*j/10 if j<=10 else gravel(u)+.967+(j-11)*1.209 for j in range(62))])
    park_plan()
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
            District('Köln • inner city',6132,.161)]


rooflines = []


def city():
    group('12  •  Altstadt and beyond')
    # Streets perpendicular to the Rhine become smaller blocks further
    # inland. Leave the cathedral terrace and station compound open.
    for row in range(3):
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
                if -13.5<u< -6.27 and 5.944<y<13.732:
                    continue
                if y<7.35 and 7.32<u<16.993:
                    continue
                depth = r.uniform(1.556,2.139)
                k = int(d>7)
                district = quarters[k]
                base = ground(d+.51*hypot(width,depth))
                h = r.uniform(1.411,2.259)-k*.142
                if abs(x+5.7)<3.1 or abs(x+1.63)<2.18:
                    h *= .851
                typ = r.choice(('hip','gable','front','hip','flat','flat','gable'))
                # Houses beside the picture only use up their numbers.
                build = district.house if abs(x)<koeln.lens.reach(d)+1.4 else lambda *a,**k: None
                rooflines.append((d,x,.5*width,ground(d)+h))
                build(x,d,base-.051,width,depth,h+.051+ground(d)-base,
                               r.randint(3,5),r.choice(walls),r.choice(roofs),
                               bank_angle+r.uniform(-.082,.087),
                               style=typ,rise=r.uniform(.331,.626),bays=r.choice((4,5)),
                               dormers=r.random()<.53,chimneys=int(typ!='flat'))


surface('Tuff','d0ac7e',.69,texture=('a08361',(9,9,8),.01))
surface('Gallery trim','e1c49c',.74,texture=('b8a380',(9,9,8),.005))
surface('Martin roof','625b56',.57,.17,('343947',(8,8,6),.005))


def great_st_martin():
    """The three rounded apses and the four little turret roofs by the market."""
    group('12  •  Groß St. Martin')
    u,v = -10.014,9.651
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


group('12  •  Skyline')
surface('Weibern tuff','e0d2b9',.72,texture=('b9a98f',(9,9,8),.005))
surface('Tracery shade','6d6560',.6)
# The Rhine churches were built of yellow tuff, the high-rises follow the ring roads.
# Everything here fades and shrinks with the ground of the inner city.


def opening(b,a,out,u,z,w,h,m,pointed=False):
    """A flat window on a wall that faces the angle a. Zero faces the Rhine."""
    def at(p,q):
        return p*cos(a)+out*sin(a),p*sin(a)-out*cos(a),q
    vs = [(u-w/2,z),(u+w/2,z),(u+w/2,z+h-.5*w)]
    vs += [(u+.27*w,z+h-.13*w),(u,z+h+(.2*w if pointed else 0)),(u-.27*w,z+h-.13*w)]
    panel(b,[at(p,q) for p,q in vs+[(u-w/2,z+h-.5*w)]],m)


def square_tower(b,x,y,w,top,h,*,storeys=4,head='pyramid'):
    """Storeys of tuff with blind arches, under a slate roof that ends at h."""
    b.block(x,y,top/2,w,w,top,'Tuff')
    step = top/storeys
    for j in range(storeys):
        b.block(x,y,(j+1)*step,1.1*w,1.1*w,.06*w,'Gallery trim')
        for face in range(4):
            for u in ((-.24,.24) if j>storeys-3 else (0,)):
                a = face*pi/2
                part = city_parts()
                opening(part,a,.51*w,u*w,(j+.3)*step,.2*w,.52*step,dark)
                b.add([(p[0]+x,p[1]+y,p[2]) for p in part.vs],part.fs,dark)
    if head=='rhombic':
        # Four gables carry the folded roof of the Rhineland.
        g = .42*w
        for face in range(4):
            c,s = cos(face*pi/2),sin(face*pi/2)
            def at(u,v,z):
                return x+u*c-v*s,y+u*s+v*c,z
            panel(b,[at(-.52*w,-.52*w,top),at(.52*w,-.52*w,top),at(0,-.52*w,top+g)],'Tuff')
            panel(b,[at(0,-.54*w,top+g),at(.54*w,-.54*w,top),(x,y,h)],'Martin roof')
            panel(b,[at(-.54*w,-.54*w,top),at(0,-.54*w,top+g),(x,y,h)],'Martin roof')
    elif head=='crown':
        lathe(b,x,y,[(top,.62*w),(top+.3*(h-top),.5*w),(top+.42*(h-top),.24*w),(top+.52*(h-top),.24*w),
                     (top+.62*(h-top),.3*w),(top+.84*(h-top),.1*w),(h,.01*w)],'Martin roof',8,pi/8)
        b.vertical(x,y,h-.02*w,h+.3*w,.07*w,bronze,.03*w,6)
    else:
        frieze(b,x,y,[(top,1.14*w,1.14*w),(h,.03*w,.03*w)],'Martin roof')


def romanesque(h,*,pair=0.,west=0.,dome=0.,sides=8,nave=.8,head='pyramid'):
    """A church with its choir toward the Rhine. pair, west and dome are shares of h."""
    b = city_parts()
    w,long = .36*h,nave*h
    b.block(0,long/2,.15*h,.6*w,long,.3*h,'Tuff')
    frieze(b,0,long/2,[(.3*h,.66*w,1.01*long),(.44*h,.02*w,1.01*long)],'Martin roof')
    b.block(0,long/2,.085*h,w,long,.17*h,'Tuff')
    frieze(b,0,long/2,[(.17*h,1.04*w,1.01*long),(.23*h,.6*w,1.01*long)],'Martin roof')
    for s in (-1,1):
        for i in range(6):
            opening(b,s*pi/2,.505*w,s*(i+.5)*long/6,.04*h,.03*h,.09*h,dark)
            opening(b,s*pi/2,.305*w,s*(i+.5)*long/6,.2*h,.03*h,.075*h,dark)
    lathe(b,0,0,[(0,.3*w),(.26*h,.3*w)],'Tuff',14)
    for z,r in ((.115,.315),(.2,.315),(.255,.33)):
        lathe(b,0,0,[(z*h,r*w),((z+.014)*h,r*w)],'Gallery trim',14)
    lathe(b,0,0,[(.268*h,.34*w),(.41*h,.02*w)],'Martin roof',14)
    for i in range(5):
        a = (i-2)*.55
        opening(b,a,.306*w,0,.125*h,.032*h,.062*h,'honey' if i%2 else dark)
        for u in (-.03,.03):
            opening(b,a,.306*w,u*h,.216*h,.022*h,.034*h,dark)
    if dome:
        y,r = .4*long,(.5 if sides>8 else .4)*w
        lathe(b,0,y,[(.1*h,r),(.74*dome*h,r)],'Tuff',sides,pi/sides)
        for z in (.45,.72):
            lathe(b,0,y,[(z*dome*h,1.05*r),((z+.02)*dome*h,1.05*r)],'Gallery trim',sides,pi/sides)
        lathe(b,0,y,[(.745*dome*h,1.1*r),(dome*h,.02*r)],'Martin roof',sides,pi/sides)
        for i in range(sides):
            part = city_parts()
            opening(part,i*2*pi/sides,.975*r,0,.5*dome*h,.3*r,.19*dome*h,dark,True)
            b.add([(p[0],p[1]+y,p[2]) for p in part.vs],part.fs,dark)
    if pair:
        for s in (-1,1):
            square_tower(b,.42*w*s,.16*w,.12*h,.74*pair*h,pair*h,head=head)
    if west:
        square_tower(b,0,long,.18*h,.72*west*h,west*h,storeys=5,head='pyramid' if head=='rhombic' else head)
    return b


def town_hall_tower(h):
    """Three square storeys of tracery and saints, two octagonal ones and a slate spire."""
    b = city_parts()
    w = .2*h
    pale,shade = 'Weibern tuff','Tracery shade'
    for k,s in enumerate((1.,.95,.9)):
        z = .19*h*k
        b.block(0,0,z+.095*h,s*w,s*w,.19*h,pale)
        b.block(0,0,z+.184*h,1.13*s*w,1.13*s*w,.012*h,'Gallery trim')
        for face in range(4):
            for u in (-.3,0,.3):
                opening(b,face*pi/2,.505*s*w,u*s*w,z+.05*h,.13*s*w,.1*h,'honey' if k==1 and not u else shade,True)
            for u in (-.5,.5):
                a = face*pi/2+pi/4
                b.vertical(.7*s*w*cos(a),.7*s*w*sin(a),z,z+.2*h,.06*w,pale,n=6)
    for k,(z,r) in enumerate(((.57,.47),(.7,.42))):
        lathe(b,0,0,[(z*h,r*w),((z+.13)*h,r*w)],pale,8,pi/8)
        lathe(b,0,0,[((z+.118)*h,1.13*r*w),((z+.13)*h,1.13*r*w)],'Gallery trim',8,pi/8)
        for i in range(8):
            opening(b,i*pi/4,.935*r*w,0,(z+.026)*h,.3*r*w,.078*h,'honey' if k else shade,True)
            a = (i+.5)*pi/4
            b.vertical(1.06*r*w*cos(a),1.06*r*w*sin(a),(z+.1)*h,(z+.165)*h,.05*w,pale,.004*w,5)
    lathe(b,0,0,[(.83*h,.46*w),(.85*h,.37*w),(.9*h,.19*w),(.975*h,.03*w)],'Martin roof',8,pi/8)
    b.vertical(0,0,.96*h,h,.03*w,bronze,.008*w,6)
    return b


def glazed(tone,frame,low,high,*,pane=(.92,.8),pitch=.24,storey=.24,lit=.24):
    return bd.facade(tone,pitch,storey,pane=pane,frame=frame,glass=(low,high),lit=lit,glow=1.15)


def upright(b,plan,z,top,m,cap='Roof zinc'):
    """Straight walls over a counterclockwise plan."""
    for (x,y),(p,q) in zip(plan,plan[1:]+plan[:1]):
        panel(b,[(x,y,z),(p,q,z),(p,q,top),(x,y,top)],m)
    panel(b,[(x,y,top) for x,y in plan],cap)


def koelnturm(h):
    """Mediapark. A slab of glass with one bowed face, and its two thin masts."""
    b = city_parts()
    w = .2*h
    glass = glazed('86a3b8','a9c0cf','2f5876','7fa9c4')
    bow = [(.62*w*sin(t),.26*w-.72*w*cos(t)) for t in [(i-4)*.24 for i in range(9)]]
    upright(b,bow+[(.5*w,.36*w),(-.5*w,.36*w)],0,.9*h,glass)
    upright(b,[(-.5*w,.1*w),(.36*w,.1*w),(.36*w,.5*w),(-.5*w,.5*w)],0,.955*h,glass)
    b.block(-.06*w,.3*w,.94*h,.82*w,.36*w,.012*h,'Station lantern')
    for x in (-.36,.2):
        b.vertical(x*w,.3*w,.95*h,h,.022*w,'Enamel',.012*w,5)
    b.block(-.36*w,.3*w,h,.05*w,.05*w,.05*w,'Train marker')
    return b


def herkules(h):
    """The high-rise in Ehrenfeld whose panels change from blue to red and orange."""
    b = city_parts()
    w = .27*h
    skin = glazed('3c6da3','e9e2d4','b8372c','eda33c',pane=(.8,.74),pitch=.23,storey=.21,lit=.12)
    b.block(0,0,.48*h,w,.62*w,.96*h,skin)
    b.block(.44*w,.2*w,.42*h,.5*w,.5*w,.84*h,skin)
    b.block(0,0,.98*h,.5*w,.4*w,.04*h,'Lead seam')
    return b


def central_mosque(h):
    """Ehrenfeld. Shells of pale concrete open like a bud between two slender minarets."""
    b = city_parts()
    r = .27*h
    b.block(0,0,.09*h,1.9*r,2.1*r,.18*h,'d9d0c4')
    lathe(b,0,0,[(.17*h,.93*r),(.33*h,.96*r),(.47*h,.78*r),(.58*h,.42*r),(.61*h,.04*r)],'7d95a6',14)
    for i in range(6):
        # Each shell leans outward from the glass and ends at a height of its own.
        a,tall = i*pi/3+.2,1.+.07*(i%3)
        rows = []
        for t in (0.,.3,.58,.82,1.):
            out,z = r*(1.03*cos(1.38*t)+.05),.17*h+tall*.47*h*sin(1.38*t)
            rows.append([(out*cos(a+k),out*sin(a+k),z) for k in (-.4,-.13,.13,.4)])
        for low,high in zip(rows,rows[1:]):
            for k in range(3):
                panel(b,[low[k],low[k+1],high[k+1],high[k]],'ddd6cc')
    for s in (-1,1):
        x = 1.35*r*s
        b.vertical(x,-.5*r,0,.8*h,.036*h,'e2dbd1',.028*h,8)
        b.vertical(x,-.5*r,.8*h,.84*h,.04*h,'c9c1b7',.038*h,8)
        b.vertical(x,-.5*r,.84*h,h,.028*h,'e2dbd1',.004*h,8)
    return b


def plain_block(h,w,l,m,*,top='Roof zinc',cut=0.):
    b = city_parts()
    b.block(0,0,h*(1-cut)/2,w,l,h*(1-cut),m)
    if cut:
        b.block(-.2*w,0,h/2,.6*w,l,h,m)
    b.block(0,0,h*(1-cut)+.05,.5*w,.5*l,.1,top)
    return b


def colonius(wide):
    """The television tower in the green belt, a slim shaft with its restaurant."""
    b = city_parts()
    concrete = 'c1b3ac'
    deck = '84808a'
    b.vertical(0,0,-.316,3.723,.216,concrete,.119,16)
    for z,r,h,t in [(2.934,.176,.076,deck),(3.326,.196,.073,concrete),
                    (3.677,.241,.073,deck),(3.872,.421,.082,concrete),
                    (4.123,.553,.076,concrete)]:
        b.vertical(0,0,z,z+h,r,t,n=16)
    lathe(b,0,0,[(3.694,.217),(3.884,.428),(4.084,.561)],deck,24)
    lathe(b,0,0,[(4.199,.517),(4.304,.528)],'Station lantern',24)
    lathe(b,0,0,[(4.297,.569),(4.353,.573),(4.422,.336)],concrete,24)
    for i in range(3):
        z = 4.438+i*.129
        b.vertical(0,0,z,z+.132,.09,concrete,n=8)
        b.vertical(0,0,z,z+.033,.237-i*.033,deck,n=10)
    for i in range(8):
        b.vertical(0,0,4.824+i*.104,4.935+i*.104,.044-.003*i,
                   'Train marker' if i==7 else 'a53929' if i%2 else concrete,n=7)
    b.vs = [(wide*x,wide*y,z) for x,y,z in b.vs]
    return b


def stand(name,parts,u,d,turn=0.,*,top=None,size=None,**options):
    """Place something at u in the frame. With top it is scaled to end at that height."""
    x = koeln.lens.x+u/koeln.lens.scale(d,koeln.base(d))
    if top:
        size = (koeln.lens.at(u,top,d)[1]-koeln.base(d))/max(v[2] for v in parts.vs)
    koeln.put(parts,x,d,turn,name=name,scale=size or 1.,**options)


def skyline():
    # The tower of the old town hall stands far enough back to catch the evening sun
    # behind the shadow of the cathedral. The other churches lie on the roads that
    # lead inland, the towers of offices along the rings.
    stand('Rathausturm',town_hall_tower(6.),-8.3,10.8,bank_angle,top=.4315,flood=.22,haze=.02)
    for name,u,d,top,turn,church in [
            ('St. Gereon',-7.2,34.,.4135,.2,romanesque(4.,pair=1.,dome=.86,sides=10,nave=.9)),
            ('St. Aposteln',-15.6,27.,.4125,.5,romanesque(5.,pair=.8,west=1.,dome=.66)),
            ('St. Severin',-20.6,31.,.4115,.4,romanesque(5.,pair=.72,west=1.)),
            ('St. Pantaleon',-18.3,50.,.4205,.2,romanesque(4.,pair=.8,west=1.,nave=1.)),
            ('St. Mariä Himmelfahrt',.55,24.,.4255,-.2,bd.church(5.,2,wall='cream',trim='sandstone',roof='slate',cap='slate',head='onion')),
            ('St. Ursula',4.75,25.,.4125,-.35,romanesque(5.,west=1.,head='crown',nave=.9)),
            ('St. Kunibert',16.6,17.,.4085,.45,romanesque(6.,pair=.8,west=1.,head='rhombic')),
            ('St. Agnes',13.2,40.,.4175,-.4,bd.church(4.4,1,wall='stone',roof='slate',cap='slate',head='tent',slim=1.4)),
            ('St. Michael',-12.6,52.,.4165,.3,bd.church(4.,2,wall='sandstone',roof='slate',cap='slate',head='pyramid')),
            ('Herz Jesu',-10.7,42.,.4055,.2,bd.church(5.,1,wall='brick',roof='slate',cap='slate',head='needle')),
            ('Lutherkirche',11.3,50.,.4225,.3,bd.church(4.,1,wall='cream',roof='slate',cap='slate',head='spire')),
            ('St. Joseph',1.55,60.,.4105,.2,bd.church(4.,1,wall='brick',roof='slate',cap='slate',head='spire'))]:
        stand(name,church,u,d,turn,top=top,flood=.25)
    stand('Colonius',colonius(1.25),5.95,76.8,top=.3765,haze=.27)
    stand('Herkules-Hochhaus',herkules(5.),7.15,76.6,.35,top=.4015,haze=.31)
    stand('KölnTurm',koelnturm(6.),8.3,60.,-.25,top=.3855,haze=.2)
    stand('Zentralmoschee',central_mosque(3.),3.3,72.,.3,top=.4055,flood=.2,haze=.22)
    # Only the wide Innere Kanalstraße lies in front of the mosque.
    koeln.reserve(koeln.lens.x+3.3/koeln.lens.scale(66.5,koeln.base(66.5)),66.5,4.6,7.6)
    office = glazed('d8d2c6','ece7dc','3b4d5e','7e93a2',pane=(1.1,.5),storey=.26)
    clinker = glazed('9a5a45','b98a72','33343d','7c8088',pane=(.5,.6),storey=.27)
    pale = glazed('e0d3bc','efe6d4','3a4552','8493a0',pane=(.5,.6),storey=.27)
    for name,u,d,top,w,l,m,cut in [
            ('Hansahochhaus',10.4,45.,.4155,1.3,1.1,clinker,.16),('Gerling',-9.4,54.,.4145,1.1,1.6,pale,0),
            ('Ringturm',12.1,52.,.4125,1.2,1.2,office,.08),
            ('Mediapark',9.45,68.,.4215,2.2,1.3,pale,.2),('Justizzentrum',-19.5,64.,.4065,2.6,1.2,office,.1),
            ('Uni-Center',-21.6,72.,.4035,3.,1.6,pale,.12),('Uni-Center',-20.6,74.,.4125,2.2,1.6,pale,0),
            ('Uniklinik',-13.9,76.,.4095,2.2,1.4,office,0),('Colonia-Haus',18.9,62.,.3905,1.15,.7,office,.05),
            ('Ebertplatz',14.8,54.,.4145,1.6,1.4,pale,0)]:
        stand(name,plain_block(4.,w,l,m,cut=cut),u,d,.35,top=top)
    stand('Kraftwerk Merkenich',bd.chimney(5.,steam=1.5),20.4,72.,top=.405)


def ville():
    """Lignite country in the west: a wooded ridge, turbines and the steam of two power stations."""
    group('08  •  Rhine plain')
    far = bd.hills('Glessener Höhe',[(-34,.8),(-27,1.15),(-21.5,.95),(-16.5,1.35),(-12.2,1.1),(-7.5,1.4),(-3.2,1.2),(.6,1.62),
                   (2.6,1.75),(5.2,1.42),(9.4,1.5),(13.5,1.12),(18,1.3),(23.5,.9),(34,.65)],
                   d=192.,foot=.4362,haze=.55,sky=.14,rugged=.3,seed=14,spread=3.4)
    near = bd.hills('Ville',[(-34,.95),(-26,.62),(-20,1.),(-14.5,.68),(-9.6,.94),(-5,.62),(-.6,.8),(4.4,.52),(9.2,.82),
                    (14.2,.6),(19,.86),(25,.5),(34,.45)],d=164.,foot=.4369,haze=.42,sky=.06,seed=9,lights=70,spread=2.4)
    # The oldest blocks stand idle, so only some of the towers steam.
    for name,u,towers in [('Niederaußem',-9.7,((-2.1,1.6,0,0),(-1.2,1.6,2.3,.8),(.1,2.7,4.,.6),(1.25,1.6,0,0))),
                          ('Neurath',2.9,((-1.45,1.7,0,0),(-.5,2.5,4.2,.6),(.75,2.5,3.1,.8)))]:
        x,d,z = far.crest(u)
        z -= .35
        b = city_parts()
        for k,(w,h) in enumerate(((1.3,1.5),(1.1,1.75))):
            b.block(3.9+1.7*k,1.,h/2,w,1.2,h,'c4bdb6')
            b.vertical(4.6+1.7*k,1.,0,h+1.1,.09,'d8d2ca',.06,8)
        bd.put(b,name+' boilers',x,d,z,haze=.5,paint=True)
        for k,(p,h,steam,lean) in enumerate(towers):
            bd.put(bd.cooling_tower(h),name+' cooling tower',x+2.*p,d+.4*k,z,haze=.5,paint=True)
            if steam:
                bd.plume(name+f' {k}',x+2.*p,d+.4*k,z+h,steam,mouth=.27*h,lean=-lean,wide=.23,haze=.3,seed=3+k+len(name))
    for i,u in enumerate((-20.4,-19.1,-17.7,-14.2,-13.1,11.8,12.9,14.1,16.4,17.6,18.8,20.2)):
        x,d,z = near.crest(u)
        bd.put(bd.turbine(2.1+.3*(i%3),angle=.3+.8*i),'Ville turbine',x,d,z-.06,.25,haze=.4,paint=True)


def inner_city():
    """Streets from the third row of the Altstadt to the green belt and Ehrenfeld."""
    for u,v,w,l in ((-.588,8.4,9.2,14.6),(crossing,14.4,4.6,16.),(-10.014,9.9,6.,6.4)):
        koeln.reserve(*bank(u,v),w,l,bank_angle)
    skyline()
    mood = Random(1288)

    def quarter(x,d):
        v = inland(x,d)
        if v<25:
            return mood.choice(('old','old','old','old','square'))
        if 78<d<88:
            return mood.choice(('park','park','copse','villas'))
        if d<48:
            return mood.choice(('quarter','quarter','old','quarter','park'))
        if d<78:
            return mood.choice(('quarter','quarter','quarter','villas','quarter','park'))
        # No tall slabs behind the mosque, the television tower and the KölnTurm.
        clear = .8<koeln.lens.see(x,d,ground(d))[0]<9.6
        return mood.choice(('villas' if clear else 'estate','villas','villas','quarter','industry','park'))

    # The ring roads follow the old city wall in a half circle.
    ring = [(-44.,27.),(-27.,40.),(-6.,47.),(16.,47.),(34.,39.),(52.,24.)]
    koeln.avenue(ring,1.5,trees=False)
    # Planes on the rings and the old trees of the green belt stand above the roofs.
    grove = Random(415)
    for i in range(96):
        k = min(4,i//19)
        t = i/19-k
        (x,d),(p,q) = ring[k:k+2]
        x,d = x+(p-x)*t,d+(q-d)*t+(.95 if i%2 else -.95)
        koeln.tree(x,d,grove.uniform(.55,.75),ground(d)+.65)
    for i in range(170):
        u = grove.uniform(-24.,24.)
        d = 81.+grove.uniform(-4.,4.)
        x = koeln.lens.x+u/koeln.lens.scale(d,ground(d))
        if koeln.plots.fits(x,d,.9,.9):
            koeln.tree(x,d,grove.uniform(.42,.8),ground(d)+.3)
    koeln.fill(kinds=quarter,where=lambda x,d:inland(x,d)>13.4,walls=['f0dbc1','e4c295','f2d4b4','d0c7bd','d3b39f','e8d9bf','d7aa83'],
               roofs=['7e5e52','68616a','a35b46','6e7784','5f6470','8b6663','7a6c62'],roof=('gable','hip','gable','mansard','flat'),
               leafy=.7,lamps=3,lit=.3)
    koeln.stats()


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
    for i in range((14,52)[detail]):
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
            if not pit:
                trunk.tube(base,branch,.014*h,wood,.008*h,5)
                trunk.tube(branch,p,.008*h,wood,.004*h,5)
        # Across the river only the first metre below the crown can be made out.
        if pit:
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
        tone,spread = r.choice((0,0,1,1,2)),r.uniform(.793,1.196)
        if -30.<bank(u,v)[0]<33.5:
            linden(u,v,0,h,tone,spread,pit=True)
    # The park across the river keeps its own run of numbers.
    r.getrandbits(32*1944)
    lime = Random(6120)
    for j in range(4):
        v = 4.009+2.762*j
        for i in range(28):
            u = (i-12)*2.813+lime.uniform(-.743,.696)
            x,d = bank(u,v)
            if abs(x)>30.83 or d>34.631:
                continue
            if -4.862<u<7.422 and v<14.1 or abs(u-crossing)<2.032 and v<22.36:
                continue
            if -12.35<u< -7.75 and 6.9<v<12.18 or 8.049<u<16.383 and v<6.82:
                continue
            h,tone,spread = lime.uniform(1.249,2.421),lime.choice((0,1,1,2)),lime.uniform(.718,1.238)
            # Leave out whatever the houses of the Altstadt hide.
            a,top = koeln.lens.see(x,d,ground(d)+h)
            for q,p,w,eave in rooflines:
                k,wall = koeln.lens.see(p,q,eave)
                if q<d and abs(a-k)<.7*w-.15 and top>wall:
                    break
            else:
                linden(u,v,ground(d),h,tone,spread,detail=0)


def sun_leaves(label,tones,power):
    """Foliage with a little light of its own, so that no crown turns into a dark lump."""
    result = [foliage(label+' '+tone,tone) for tone in tones]
    for m,tone in zip(result,tones):
        shader = m.node_tree.nodes['Principled BSDF']
        shader.inputs['Emission Color'].default_value = color(tone)
        for frame,phase in moments:
            gain = dict(day=.24,evening=.44,dawn=.31,night=.02,dusk=.09)[phase]
            key(shader.inputs['Emission Strength'],'default_value',power*gain,frame)
    return result


# Middle of the crown, half its width and half its height as shares of the tree, boughs,
# leaves on each and their size, bark, then the tones from the shade up to the light.
kinds = {
    'lime':   (.63,.255,.36,42,46,.030,'Linden bark',('3c5a22','4f7029','658434','7f9a3d','9db04b')),
    'plane':  (.65,.355,.315,58,48,.029,'Plane bark',('49682a','63832f','7f9a3a','9caf47','b9c25c')),
    'birch':  (.60,.185,.385,34,36,.025,'Birch bark',('5d7d33','7a993f','95ae4c','b3c161','c9cf7c')),
    'poplar': (.55,.105,.455,44,42,.021,'Linden bark',('3f6029','56772f','6e8d38','87a045','a2b355')),
    'maple':  (.62,.265,.345,42,46,.030,'Linden bark',('8a5a21','ad7a26','c9962f','dcae40','ebc75f')),
}
surface('Plane bark','a89a7c',.8,texture=('786b50',(9,9,5),.006))
surface('Birch bark','ddd5c6',.7,texture=('6d655c',(5,5,22),.003))


def tree(leaf,wood,u,v,z,h,kind,r):
    """One tree of many small leaves on boughs in a loose shell. Little grows inside, where no light reaches."""
    mid,wide,tall,boughs,per,size,bark,_ = kinds[kind]
    x,d = bank(u,v)
    span = TreeSpan(x,d,z,leaf)
    root,foot = xyz(x,d,z),Vector((u,v,z))
    fork = foot+Vector((r.uniform(-.025,.025),r.uniform(-.025,.025),mid-.7*tall))*h
    wood.tube(foot-up*.04,foot.lerp(fork,.12),.027*h,bark,.02*h,8)
    wood.tube(foot.lerp(fork,.12),fork,.02*h,bark,.015*h,7)
    for i in range(7):
        a = 2.399*i+r.uniform(-.2,.2)
        end = foot+Vector((.66*wide*cos(a),.66*wide*sin(a),mid+tall*(.13*i-.38)))*h
        knee = fork.lerp(end,.5)+up*.02*h
        wood.tube(fork,knee,.01*h,bark,.007*h,3)
        wood.tube(knee,end,.007*h,bark,.002*h,3)
    turn = r.uniform(0,6.)
    for i in range(boughs):
        t = 1-2*(i+.5)/boughs
        a = 2.399*i+turn
        ring = sqrt(1-t*t)*(1-.22*max(0.,t))
        f = r.uniform(.72,1.)
        c = root+Vector((wide*f*ring*cos(a),wide*f*ring*sin(a),mid+f*tall*t))*h
        shades = (2,3,3,4,4) if t>.45 else (1,2,3,3,4) if t>-.1 else (0,1,1,2) if t>-.6 else (0,0,1)
        for j in range(per):
            angle = r.uniform(0,2*pi)
            way = Vector((cos(angle),sin(angle),r.uniform(-.8,1.05)))
            stem = c+way*h*r.uniform(.006,.05+.1*wide)
            tip = stem+way*h*size*r.uniform(.75,1.1)-up*h*.006
            leaf.leaf(stem,tip,r.uniform(.4,.55)*size*h,angle+pi/2,r.choice(shades),h*.008)
    span.finish()


# Where the trees of Deutz stand: along the bank, inland from its old line, their height.
grove = (
    ('plane',-43.4,4.6,3.3),('lime',-41.5,6.7,2.5),('lime',-45.2,7.9,2.8),
    ('lime',-34.9,4.3,2.7),('birch',-33.3,5.5,2.3),('birch',-35.9,6.1,2.0),
    ('lime',-42.6,12.4,2.9),('plane',-40.2,14.6,3.4),('birch',-38.2,14.0,2.4),
    ('lime',-31.6,13.9,2.2),('maple',-29.9,15.2,1.9),('lime',-32.6,17.6,3.4),
    ('plane',-22.6,16.8,2.5),('lime',-20.9,18.1,2.2),('plane',-25.4,22.8,4.1),('lime',-22.8,24.2,3.7),
    ('lime',-13.4,17.4,2.9),('plane',-11.4,18.9,3.5),('birch',-13.9,20.2,2.5),
    ('lime',-7.4,5.6,2.5),('plane',-6.1,7.3,2.8),('birch',-8.4,7.4,2.1),
    ('maple',-3.4,8.2,1.9),('birch',-2.0,4.3,1.8),
    ('plane',-8.2,19.2,3.1),('lime',-6.6,21.2,2.8),
    ('poplar',-1.7,22.6,4.7),('poplar',-.5,23.8,4.2),('poplar',-2.8,24.4,4.4),
    ('lime',1.6,27.4,3.2),('plane',-6.7,28.1,3.6),('lime',-4.4,30.4,3.),('birch',-5.6,25.9,2.6),('maple',-9.1,31.8,2.6),
    ('lime',-12.1,27.6,2.9),('birch',-11.0,29.3,2.6),('plane',-14.8,30.2,4.),
    ('plane',-1.2,35.4,3.9),('lime',1.4,33.6,3.4),('birch',-2.9,34.2,2.8),
    ('lime',12.9,3.5,2.4),('plane',14.3,2.7,2.7),('lime',17.4,6.2,2.6),('birch',11.7,9.2,2.2),('lime',10.1,12.4,2.7),('plane',8.6,14.2,2.9),
)
# Low shrubs that tie the groups to the ground: place, height, and the tones of their flowers.
thicket = (
    (-42.4,5.9,.62,0),(-44.1,6.2,.7,None),(-34.2,6.2,.55,2),(-41.2,13.2,.72,3),(-39.0,15.0,.66,0),(-31.1,14.9,.52,3),
    (-24.1,23.2,.8,None),(-23.6,17.7,.5,1),(-12.6,18.4,.62,None),(-13.0,19.6,.66,0),(-10.4,19.9,.58,3),
    (-7.0,6.7,.52,3),(-7.4,20.4,.62,2),(-6.1,20.1,.5,None),(-2.6,23.4,.6,3),(-1.1,24.6,.66,None),(-6.0,29.4,.68,0),(-5.2,28.8,.6,None),
    (.4,28.4,.6,1),(-11.6,28.6,.62,3),(.1,34.8,.7,0),(-2.1,35.3,.66,None),(13.5,3.7,.5,0),(9.5,13.4,.56,3),
)
# Trees that grow in the tiers of the steps: along the bank, the tier, their height.
set_in_steps = (
    ('plane',-40.2,1,2.5),('lime',-38.6,2,2.1),('lime',-33.2,1,2.4),('birch',-31.9,3,2.1),
    ('plane',-24.7,1,2.3),('birch',-23.1,2,2.1),('birch',-9.7,2,1.9),
)


def near_trees():
    """Loose groups of several kinds. Between them the park opens towards the river and the cathedral."""
    group('15  •  Deutzer Ufer')
    r = Random(6215)
    leaves = {kind: Batch(sun_leaves('Deutz '+kind,row[-1],.5)) for kind,row in kinds.items()}
    wood = city_parts()
    for kind,u,s,h in grove:
        tree(leaves[kind],wood,u,shoreline(u)-s,meadow(u,s),h,kind,r)
    for kind,u,j,h in set_in_steps:
        x,y,z = on_step(u,j,.52)
        tree(leaves[kind],wood,x,y,z,h,kind,r)
    place(wood,'Deutz • trunks and boughs',0,0)
    for u,s,h,flower in thicket:
        shrub(u,shoreline(u)-s,meadow(u,s)-.05,h,flower,r)
    for kind,batch in leaves.items():
        batch.flush('Linden canopy • Deutz '+kind)['breeze'] = .31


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
    # The planters keep the flowers they had when a hundred shrubs of the
    # park across the river were drawn before them.
    r.getrandbits(32*793456)
    for j,u in enumerate((-15.893,-12.22,-7.412,-4.226,-3.513,.86,1.835,9.612,12.883)):
        b = city_parts()
        lathe(b,0,0,[(0,.139),(.148,.182),(.169,.189)],'Eifel stone',9)
        place(b,'Promenade • planter',u,1.123)
        shrub(u,1.123,.134,.264,(0,3,0,1)[j%4],r)


# --- Life on the bank of Deutz and on the river ---
# People are drawn larger the nearer they stand, from a quarter of a metre on the quay of the
# Altstadt to .42 m on the steps of Deutz. Everything below is laid out on the axes of the bank.

idle = Random(50679)
coats = ('f5efe0','c93f30','2d5f92','e4ab3a','3f7e6c','d88b98','5c6d8c','e9dcbd','b44e70','35425f','84a9bd','dc6c39','fbf6ea')
trousers = ('2a3546','453c3b','4b5a5a','5a4336','6f8094','c9b48c')
skins = ('ecb088','ecb088','da9c74','c2865b','885846')
hairs = ('4a352b','332b24','caa37a','8b5b36','d9c49b','a9a39b','4a352b')

surface('Ship white','f4efe6',.42,.08)
surface('Rhine blue','2b5a94',.45,.1)
surface('Deck plank','c99d6c',.68,texture=('98704a',(9,1.4,3),.004))
surface('Barge hull','27384b',.5,.2)
surface('Barge deck','8f4d3d',.65)
surface('Hold steel','8b979b',.55,.3)
surface('Rhine gravel','bda584',.86,texture=('7f6c55',(7,7,7),.03))
surface('Galvanised','a9b0b1',.45,.5)
surface('Lifebuoy','e2522b',.55)
surface('Rubber','25272c',.7)
surface('Kiosk timber','a9703f',.66,texture=('7a4826',(9,9,1.2),.004))
surface('Tent white','f7f2e6',.62,glow=.13)
surface('Roman stone','b39d80',.8,texture=('7f6e5a',(6,6,8),.012))
for name,tone in (('Wash white','eef6f4'),('Wash pale','b5d3da'),('Wash thin','7ba7b8')):
    surface(name,tone,.5)


def evening_glass(name,glass,light,**levels):
    """Panes that keep their own colour by day and warm up from dusk."""
    shader = surface(name,light,.24,.2,glow=1.).node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = color(glass)
    for frame,phase in moments:
        key(shader.inputs['Emission Strength'],'default_value',levels[phase],frame)


evening_glass('River saloon','35617a','ffa94f',day=.01,evening=.1,dusk=1.1,night=1.05,dawn=.12)
evening_glass('Kiosk pane','6b7f80','ffb65c',day=.04,evening=.55,dusk=1.5,night=1.5,dawn=.4)
# Flat colours need few texels. The houses behind keep their share of the texture.
for name,share in (('Ship white',.6),('Rhine blue',.5),('Deck plank',.6),('Barge hull',.5),('Barge deck',.5),('Hold steel',.5),
                   ('Galvanised',.4),('Rubber',.3),('Tent white',.5),('River saloon',.6),('Wash white',.3),('Wash pale',.3),('Wash thin',.3)):
    material(name)['bake_density'] = share


class Spot(city_parts):
    """Local axes inside a shared batch: u ahead, v to the left, w up, at scale k."""
    def __init__(self,into,u=0.,v=0.,w=0.,turn=0.,k=1.):
        super().__init__()
        self.into,self.origin,self.k = into,(u,v,w),k
        self.c,self.s = cos(turn)*k,sin(turn)*k
        self.scale = k*(into.scale if isinstance(into,Spot) else 1.)

    def where(self,u,v,w=0.):
        x,y,z = self.origin
        p = x+self.c*u-self.s*v,y+self.s*u+self.c*v,z+self.k*w
        return self.into.where(*p) if isinstance(self.into,Spot) else p

    def add(self,vs,fs,m):
        x,y,z = self.origin
        self.into.add([(x+self.c*u-self.s*v,y+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def strip(self,rows,m,closed=False):
        n = len(rows[0])
        self.add([p for row in rows for p in row],
                 [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
                  for j in range(len(rows)-1) for i in range(n if closed else n-1)],m)

    def pipe(self,path,r,m,n=4):
        thread(self,path,r,m,n)


def thread(q,path,r,m,n=3):
    for a,b in zip(path,path[1:]):
        q.tube(a,b,r,m,n=n)


def rounds(q,rows,m,n=5):
    """An upright round body through rings of (u, v, w, radius along u, radius along v), from below."""
    disc = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    rings(q,[[(u+a*c,v+b*s,w) for c,s in disc] for u,v,w,a,b in rows],m)


def spindle(q,rows,m,n=6):
    """A round body that lies along u, through rings of (u, v, w, half width, half height), from the tail."""
    disc = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    rings(q,[[(u,v+a*c,w+b*s) for c,s in disc] for u,v,w,a,b in rows],m)


def folk(q,u,v,w,turn,pose='stand',h=.42,coat=None,legs=None,hat=None,hands=None,r=idle):
    """Somebody who stands at height w, or sits on an edge or on the ground at that height, looking along turn."""
    f = Spot(q,u,v,w,turn,h*r.uniform(.93,1.07)/(q.scale if isinstance(q,Spot) else 1.))
    coat,legs,skin = coat or r.choice(coats),legs or r.choice(trousers),r.choice(skins)
    z = 0. if pose=='stand' else -.42
    step = r.uniform(-.1,.1)
    for s in (-1,1):
        if pose=='stand':
            f.tube((s*step,s*.055,0),(0,s*.05,.48),.042,legs,.06,4)
        elif pose=='ride':
            f.tube((0,s*.055,.03),(.2,s*.06,-.12+.1*s),.052,legs,.04,4)
            f.tube((.2,s*.06,-.12+.1*s),(.06,s*.06,-.42+.1*s),.04,legs,.03,4)
        else:
            f.tube((0,s*.055,.045),(.25,s*.07,.05),.056,legs,.046,4)
            f.tube((.25,s*.07,.07),(.47,s*.09,.035) if pose=='ground' else (.28,s*.065,-.2),.043,legs,.03,4)
    rounds(f,[(0,0,z+.44,.08,.104),(0,0,z+.6,.068,.09),(.005,0,z+.77,.074,.126),(0,0,z+.835,.034,.05)],coat,4)
    for i,s in enumerate((-1,1)):
        x,y,g = hands[i] if hands else (r.uniform(.03,.2),s*.145,.5)
        f.tube((0,s*.122,z+.79),(x,y,z+g),.035,coat if r.random()<.6 else skin,.025,3)
    rounds(f,[(.012,0,z+.81,.034,.036),(.02,0,z+.9,.06,.056),(.014,0,z+.96,.046,.043)],skin,4)
    rounds(f,[(-.014,0,z+.88,.06,.06),(-.004,0,z+.955,.066,.063),(0,0,z+1.005,.03,.03)],hat or r.choice(hairs),4)
    return f


def guest(q,u,v,w,turn,h=.42,r=idle,arms=False):
    """The part of a seated person that shows above a table, a bench or a gunwale, or from behind."""
    f = Spot(q,u,v,w,turn,h*r.uniform(.94,1.07)/(q.scale if isinstance(q,Spot) else 1.))
    coat = r.choice(coats)
    rounds(f,[(0,0,0,.09,.105),(0,0,.32,.074,.128),(0,0,.41,.035,.05)],coat,4)
    if arms:
        for s in (-1,1):
            f.tube((0,s*.122,.36),(r.uniform(-.05,.2),s*r.uniform(.12,.2),.07),.035,coat,.026,3)
    rounds(f,[(.015,0,.4,.047,.045),(.018,0,.52,.052,.048)],r.choice(skins),4)
    rounds(f,[(-.012,0,.47,.06,.06),(0,0,.59,.034,.034)],r.choice(hairs),4)


def dog(q,u,v,w,turn,tone,k=.235):
    f = Spot(q,u,v,w,turn,k)
    spindle(f,[(-.36,0,.42,.05,.05),(-.3,0,.42,.11,.11),(.12,0,.42,.12,.14),(.3,0,.5,.07,.09),(.42,0,.68,.08,.09),(.66,0,.66,.035,.035)],tone,5)
    for a in (-.26,.2):
        for s in (-1,1):
            f.tube((a,s*.07,.38),(a+.02,s*.07,0),.034,tone,.026,3)
    f.tube((-.34,0,.46),(-.54,0,.7),.028,tone,.012,3)


def bicycle(q,u,v,w,turn,tone,lean=.1,rider=None,k=.235):
    """A bicycle on its stand, or with somebody in the saddle."""
    f = Spot(q,u,v,w,turn,k)
    if rider:
        lean = 0.
    p = lambda x,z,y=0.: (x,y+lean*z,z)
    for c in (-.53,.53):
        f.strip([[p(c+a*cos(i*pi/4),.345+a*sin(i*pi/4),y) for i in range(8)]
                 for a,y in ((.28,-.025),(.35,-.025),(.35,.025),(.28,.025))],'Rubber',True)
    for a,b,r in (((-.53,.345),(-.06,.3),.024),((-.06,.3),(-.2,.88),.028),((-.06,.3),(.36,.78),.03),
                  ((-.12,.55),(.34,.86),.026),((-.53,.345),(-.15,.7),.022),((.53,.345),(.32,1.05),.028)):
        f.tube(p(*a),p(*b),r,tone,n=3)
    f.tube(p(.27,1.08,-.27),p(.27,1.08,.27),.024,'Rubber',n=3)
    f.block(*p(-.22,.93),.28,.17,.08,'Rubber')
    if rider:
        folk(f,-.2,0,.97,0,'ride',.42,rider,hands=((.27,-.13,.49),(.27,.13,.49)))
    else:
        f.block(*p(.55,.92),.3,.34,.24,'timber')


def parasol(q,u,v,w,r,h,tones):
    q.vertical(u,v,w,w+h,.012,'timber',n=4)
    for i in range(8):
        a,c = i*pi/4+.2,(i+1)*pi/4+.2
        e,f = ((u+r*cos(t),v+r*sin(t)) for t in (a,c))
        m = tones[i%2]
        q.face([(*e,w+.8*h),(*f,w+.8*h),(u,v,w+1.03*h)],m)
        q.face([(*e,w+.73*h),(*f,w+.73*h),(*f,w+.8*h),(*e,w+.8*h)],m)


def festoon(q,a,b,sag,n):
    """Bulbs on a wire between two poles."""
    a,b = Vector(a),Vector(b)
    at = lambda t: a.lerp(b,t)-up*4*sag*t*(1-t)
    thread(q,[at(i/6) for i in range(7)],.006,'Rubber')
    for i in range(n):
        p = at((i+.5)/n)-up*.026
        q.add([p+up*.026,p-up*.026,*(p+Vector((.023*cos(t*pi/2),.023*sin(t*pi/2),0)) for t in range(4))],
              [(0,2+t,2+(t+1)%4) for t in range(4)]+[(1,2+(t+1)%4,2+t) for t in range(4)],bulb)


def lifebuoy(q,u,v,w,turn=0.,k=1.):
    """A ring that hangs upright, seen along the v axis of its frame."""
    f = Spot(q,u,v,w,turn,k)
    for i in range(8):
        a,c = i*pi/4,(i+1)*pi/4
        f.strip([[(R*cos(t),y,R*sin(t)) for t in (a,c)] for R,y in ((.04,-.008),(.06,-.02),(.08,-.008),(.06,.012))],
                'Ship white' if i%2 else 'Lifebuoy')


def seat(q,u,v,w,turn,long=.56):
    """A bench whose sitters look along turn."""
    f = Spot(q,u,v,w,turn-pi/2)
    for i in range(3):
        f.block(0,-.055+.055*i,.1,long,.045,.018,'timber')
    for i in range(2):
        f.block(0,-.1-.012*i,.15+.055*i,long,.016,.04,'timber')
    for s in (-1,1):
        f.block(s*long*.38,-.02,.047,.022,.15,.094,girder)


def mast(q,u,v,w,h=1.08):
    """A slender light on the terrace. Only the head glows."""
    q.vertical(u,v,w,w+.09*h,.034,'Galvanised',.024,6)
    q.vertical(u,v,w+.09*h,w+.9*h,.017,'Galvanised',.011,5)
    q.vertical(u,v,w+.87*h,w+.955*h,.04,bulb,.05,7)
    q.vertical(u,v,w+.955*h,w+h,.075,'Galvanised',.02,7)


def turf(u,s):
    """Height of the lawn's own faces, which run a little flatter than the slope they follow."""
    i = (32.008-u)/.814
    k = int(i)
    def column(w):
        rows = [gravel(w)*j/10 for j in range(11)]+[gravel(w)+.967+1.209*j for j in range(51)]
        j = next(n for n in range(61) if rows[n+1]>=s)
        t = (s-rows[j])/(rows[j+1]-rows[j])
        return meadow(w,rows[j])*(1-t)+meadow(w,rows[j+1])*t
    a,b = (column(32.008-n*.814) for n in (k,k+1))
    return a+(b-a)*(i-k)


def lawn(q,u,s,turn=0.,k=1.,lift=0.):
    """A frame on the grass, s metres inland from the old line of the bank."""
    return Spot(q,u,shoreline(u)-s,turf(u,s)+lift,turn,k)


walk_z = .023


flights = (-36.6,-28.3,-18.7,-12.5,-5.4)
stage_u = -16.


def beside(u,off):
    """A place on the terrace, off metres out from the old line of the bank."""
    return (*outward(u,off),walk_z)


def shore_frame(q,u,off,w=walk_z,turn=0.,k=1.):
    return Spot(q,*outward(u,off),w,heading(u)+turn,k)


def on_the_steps():
    """An evening on the river steps: pairs and groups in the sun, all looking over at the cathedral."""
    group('16  •  River steps')
    b = city_parts()
    for c in flights:
        # Half steps between the tiers make a stair of them.
        for j in range(6):
            t = tread(c)
            off = esplanade(c)+t*(j+1)
            z = .021-riser*(j+.5)
            ring = [outward(c+s,o) for s,o in ((-.52,off-.02),(.52,off-.02),(.52,off+.5*t),(-.52,off+.5*t))]
            top,low = [(*p,z) for p in ring],[(*p,z-riser*.52) for p in ring]
            for f in (top,[top[1],low[1],low[2],top[2]],[top[2],low[2],low[3],top[3]],[top[3],low[3],low[0],top[0]]):
                b.face(f,'Domplatte')
        a,e = (*outward(c,esplanade(c)-.08),walk_z),(*outward(c,esplanade(c)+7*tread(c)-.06),.021-6*riser)
        for i in range(4):
            p = Vector(a).lerp(Vector(e),i/3)
            b.vertical(p.x,p.y,p.z-.03,p.z+.21,.009,'Galvanised',n=4)
        b.tube(Vector(a)+up*.21,Vector(e)+up*.21,.011,'Galvanised',n=4)
    place(b,'Deutz • stairs between the tiers',0,0)

    b = city_parts()
    r = Random(508)
    trunks = [(u,j) for _,u,j,_ in set_in_steps]
    for j in range(6):
        u = -45.5+r.uniform(0,1.5)
        while u<-1.6:
            n = r.choice((1,2,2,2,3,3,4,5,6))
            crowd = 2.3 if -29.<u<-5. else 1.25
            if u>-3.4 and j%2:
                break
            for _ in range(n):
                u += r.uniform(.17,.215)
                blocked = any(abs(u-c)<.72 for c in flights) or abs(u-stage_u)<.5 or any(k in (j,j+1) and abs(u-c)<.3 for c,k in trunks)
                if blocked:
                    continue
                x,y,z = on_step(u,j,1-.075/tread(u))
                child = r.random()<.13
                guest(b,x,y,z,heading(u)+pi/2+r.uniform(-.45,.45),.29 if child else .42,r,True)
                if r.random()<.14:
                    q = Spot(b,*on_step(u+.1,j,.62),r.uniform(0,3))
                    q.block(0,0,.03,.07,.05,.06,r.choice(('b5532f','33415c','e4ab3a','4d6b4a')))
            u += r.uniform(.35,3.1)/crowd
    # A few who come and go, two readers on their backs, and a guitar.
    for c,j,a in ((-36.5,1.4,-pi/2),(-28.1,3.4,pi/2),(-18.6,.6,pi/2),(-18.8,4.4,-pi/2),(-12.4,2.5,-pi/2),(-12.65,2.6,-pi/2),(-5.5,1.5,pi/2)):
        x,y,z = on_step(c,int(j),j%1)
        folk(b,x,y,z+.005,heading(c)+a+r.uniform(-.2,.2),r=r)
    for c,j in ((-21.4,3),(-9.2,1),(-34.6,2)):
        x,y,z = on_step(c,j,.45)
        lie(b,x,y,z+.01,heading(c)+r.uniform(-.1,.1),r)
    for c,j in ((-26.2,4),(-14.6,1)):
        x,y,z = on_step(c,j,.6)
        guitar(b,x,y,z,heading(c)+pi/2+.3)
    place(b,'Deutz • evening on the steps',0,0)

    # Kerbs round the trees that grow out of the tiers.
    b = city_parts()
    for _,u,j,_ in set_in_steps:
        x,y,z = on_step(u,j,.52)
        q = Spot(b,x,y,z,heading(u))
        for s in (-1,1):
            q.block(s*.17,0,.012,.03,.37,.03,'Domplatte')
            q.block(0,s*.17,.0135,.31,.03,.03,'Domplatte')
        q.face([(-.15,-.15,.007),(.15,-.15,.007),(.15,.15,.007),(-.15,.15,.007)],'earth')
    place(b,'Deutz • tree grates',0,0)


def lie(q,u,v,w,turn,r=idle):
    """Somebody stretched out on the warm stone or in the grass, head at +u."""
    f = Spot(q,u,v,w,turn,.42/(q.scale if isinstance(q,Spot) else 1.))
    skin,coat = r.choice(skins),r.choice(coats)
    for s in (-1,1):
        f.tube((-.5,s*.07,.03),(-.04,s*.05,.055),.035,r.choice(trousers),.055,4)
        f.tube((.3,s*.12,.05),(.5,s*.17,.04),.03,skin,.024,3)
    spindle(f,[(-.1,0,.06,.09,.055),(.3,0,.065,.12,.06),(.4,0,.06,.05,.04)],coat,5)
    spindle(f,[(.41,0,.06,.045,.045),(.48,0,.07,.055,.058),(.55,0,.065,.03,.035)],r.choice(hairs),5)


def guitar(q,u,v,w,turn):
    f = folk(q,u,v,w+.09,turn,'sit',.42,'f5efe0',hands=((.2,-.1,.52),(.17,.27,.62)))
    f.block(-.02,0,-.12,.3,.3,.2,'timber')
    rounds(f,[(.15,-.05,.05,.03,.12),(.16,-.05,.17,.03,.08),(.17,-.04,.24,.03,.09),(.175,-.03,.28,.02,.05)],'c98a45',6)
    f.tube((.17,.05,.16),(.17,.36,.26),.016,'Kiosk timber',n=3)


tables = ((-28.9,-2.6),(-28.3,-1.2),(-27.5,.3),(-26.0,.9),(-24.3,.6),(-22.9,-.5),(-22.4,-2.2),(-29.4,.9),(-21.9,1.2))


def cafe_table(q,x,y,turn,r,shade=None,guests=3):
    """A small round table on the terrace with its chairs."""
    f = Spot(q,x,y,0,turn)
    f.vertical(0,0,0,.155,.014,'Galvanised',n=4)
    f.vertical(0,0,.155,.17,.14,'Ship white',n=8)
    for i in range(4):
        g = Spot(f,0,0,0,i*pi/2+r.uniform(-.2,.2))
        g.block(.24,0,.1,.12,.12,.014,'timber')
        g.block(.3,0,.16,.014,.12,.11,'timber')
        g.block(.24,0,.048,.09,.09,.09,'Rubber')
        if i<guests:
            guest(g,.24,0,.107,pi+r.uniform(-.3,.3),r=r)
        if i%2:
            g.vertical(.06,.03,.17,.215,.014,('e9b04a','f5efe0')[i//2],n=4)
    if shade:
        parasol(f,0,0,0,.42,.62,shade)


def kiosk():
    """A glazed kiosk with a striped awning, its tables under parasols and strings of bulbs."""
    group('16  •  River kiosk')
    b = city_parts()
    u = -25.7
    q = Spot(b,u,shoreline(u)-2.45,walk_z,heading(u))
    q.block(0,0,.02,2.02,1.14,.04,'Eifel stone')
    q.block(0,0,.33,1.56,.74,.58,'Kiosk timber')
    # Panes on all four sides, a counter in the middle of the long ones.
    for s in (-1,1):
        for x,w in ((-.57,.33),(0,.62),(.57,.33)):
            y = s*.377
            pts = [(x-w/2,y,.2 if x else .26),(x+w/2,y,.2 if x else .26),(x+w/2,y,.56),(x-w/2,y,.56)]
            q.face(pts if s<0 else pts[::-1],'Kiosk pane')
        q.block(0,s*.42,.235,.74,.12,.022,'Ship white')
        pts = [(s*.787,-.27,.2),(s*.787,.27,.2),(s*.787,.27,.56),(s*.787,-.27,.56)]
        q.face(pts if s>0 else pts[::-1],'Kiosk pane')
        for i in range(11):
            a,c = -.85+1.7*i/11,-.85+1.7*(i+1)/11
            m = 'Raspberry' if i%2 else 'China silk'
            y0,y1 = s*.4,s*.82
            top = [(a,y1,.47),(c,y1,.47),(c,y0,.6),(a,y0,.6)]
            rim = [(a,y1,.43),(c,y1,.43),(c,y1,.47),(a,y1,.47)]
            for f in (top,rim):
                q.face(f if s<0 else f[::-1],m)
    q.block(0,0,.65,1.98,1.12,.055,'Ship white')
    q.block(0,0,.694,1.8,.94,.033,'Hold steel')
    q.block(.45,.12,.75,.3,.3,.08,'Galvanised')
    q.vertical(-.5,.1,.71,.87,.05,'Galvanised',n=7)
    q.vertical(-.5,.1,.87,.89,.075,'Galvanised',n=7)
    for i in range(12):
        x = -.9+1.8*i/11
        q.block(x,-.573,.645,.05,.02,.03,bulb)
    # Menu board, a chest of ice cream, crates.
    q.block(-1.12,-.42,.15,.2,.03,.3,'35443a')
    q.block(1.17,-.2,.11,.24,.4,.22,'Ship white')
    q.block(1.17,-.2,.226,.22,.38,.014,'84a9bd')
    for x,y,z,m in ((1.16,.2,.05,'c93f30'),(1.16,.2,.15,'e4ab3a'),(1.2,.42,.05,'2d5f92')):
        q.block(x,y,z,.2,.18,.092,m)
    folk(q,-.02,-.66,0,pi/2,coat='f5efe0')
    folk(q,.05,-.98,0,pi/2+.2)
    folk(q,-.07,-1.16,0,pi/2-.1,h=.28)
    folk(q,.02,-1.38,0,pi/2)
    folk(q,.95,-.72,0,2.6)
    place(b,'Deutz • kiosk',0,0)

    b = city_parts()
    r = Random(91)
    for i,(x,off) in enumerate(tables):
        q = shore_frame(b,x,off)
        cafe_table(q,0,0,r.uniform(0,1.5),r,(('Raspberry','China silk'),('China silk','China silk'),('Raspberry','China silk'))[i%3] if i not in (3,7) else None,(3,2,4,3,2,3,3,2,4)[i])
    # Bulbs from pole to pole, and back to the roof of the kiosk.
    poles = [beside(x,off) for x,off in ((-30.3,-2.9),(-29.9,1.55),(-26.3,1.75),(-22.4,1.6),(-21.2,-1.9))]
    tops = []
    for x,y,z in poles:
        b.vertical(x,y,z,z+.94,.016,'timber',.011,5)
        b.vertical(x,y,z,z+.07,.07,'Domplatte',.055,7)
        tops.append((x,y,z+.92))
    for a,c in zip(tops,tops[1:]):
        festoon(b,a,c,.1,10)
    q = Spot(b,u,shoreline(u)-2.45,walk_z,heading(u))
    for x,k in ((-.95,0),(-.6,1),(0,2),(.6,3),(.95,4)):
        festoon(b,q.where(x,.5 if 0<k<4 else 0.,.7),tops[k],.1,7)
    place(b,'Deutz • tables by the kiosk',0,0)
    lamp('Kiosk light',xyz(*bank(*q.where(0,-.75)[:2]),.5),3.1,.2,'ffbe72')
    lamp('Bulbs',xyz(*bank(*beside(-26.2,.6)[:2]),1.),3.4,.3,'ffc27c')


def on_the_terrace():
    """Who walks, rides and rests between the park and the steps."""
    group('16  •  Rheinboulevard')
    r = Random(3307)
    b = city_parts()
    for u in (-42.6,-37.9,-33.0,-19.6,-14.3,-9.9,-6.6,-1.4,9.2,13.3):
        off = min(-1.15,esplanade(u)-1.5) if u>-14. else esplanade(u)-1.25
        q = shore_frame(b,u,off)
        seat(q,0,0,0,pi/2)
        for x in ((-.13,.07),(.1,),(-.17,.0,.16),(-.1,.09),(),(.05,),(-.12,.06),(-.05,))[int(u*7)%8]:
            folk(q,x,-.01,.114,pi/2+r.uniform(-.3,.3),'sit',r=r)
    for u in (-39.9,-34.2,-20.6,-13.4,-8.2,-3.4,8.6,12.2):
        x,y,z = beside(u,esplanade(u)-.75 if u<-14. else -.6)
        mast(b,x,y,z)
    # Low beds with a stone rim to sit on.
    for u,off,n in ((-36.2,-.55,7),(-31.9,1.1,6)):
        q = shore_frame(b,u,off)
        q.block(0,0,.045,1.5,.56,.09,'Domplatte')
        q.block(0,0,.0935,1.34,.4,.012,'earth')
        for i in range(34):
            x,y = r.uniform(-.62,.62),r.uniform(-.16,.16)
            bloom(q,x,y,.125+r.uniform(0,.05),.038,r.choice(('c23b57','e98a9c','fbf0df','8ea34a','6d8a35','8ea34a')))
        for x,y,a in ((-.4,-.25,-pi/2),(.1,-.25,-pi/2+.2),(.45,.25,pi/2)):
            folk(q,x,y,.095,a,'sit',r=r)
    walkers = ((-44.2,.4,0,2),(-41.4,1.9,pi,2),(-39.2,-.4,0,1),(-38.4,2.3,pi,3),(-35.0,1.7,0,2),(-33.8,-.9,pi,2),(-31.1,2.6,0,1),
               (-30.9,-1.5,.2,2),(-20.4,2.2,pi,2),(-19.8,-1.0,0,2),(-18.1,.9,pi,3),(-17.0,-.5,0,1),(-14.9,.1,pi,2),(-13.0,-.9,0,2),
               (-11.6,-1.2,pi,1),(-10.6,-.5,pi,2),(-7.9,-1.1,0,2),(-5.1,-.8,pi,2),(-3.0,-1.1,0,1),(-1.0,-.7,pi,2),(.8,-1.2,0,2),(1.9,-.6,pi,1),
               (8.4,-.8,pi,2),(9.9,-.4,0,2),(11.2,-1.1,pi,1),(12.4,-.5,0,3),(14.1,-.9,pi,2),(15.6,-.4,0,2))
    for u,off,a,n in walkers:
        q = shore_frame(b,u,off,turn=a)
        for i in range(n):
            folk(q,r.uniform(-.05,.05),.16*(i-(n-1)/2),0,r.uniform(-.15,.15),h=.28 if i==2 else .42,r=r)
    # Riders, a cargo bike with two children, and machines left by the beds.
    for u,off,a,tone,coat in ((-42.9,-1.3,0,'2d5f92','e4ab3a'),(-34.6,-1.75,pi,'c93f30','f5efe0'),(-20.9,-1.75,0,'3f7e6c','c93f30'),(-10.0,-1.55,pi,'35425f','84a9bd'),(-4.2,-1.6,0,'e4ab3a','2d5f92'),(10.6,-1.5,pi,'3f7e6c','f5efe0')):
        q = shore_frame(b,u,off,turn=a)
        bicycle(q,0,0,0,0,tone,rider=coat)
    q = shore_frame(b,-15.7,-1.5,turn=pi)
    cargo_bike(q)
    for i,u in enumerate((-31.5,-31.38,-31.24,-21.0,-20.86,-37.4)):
        q = shore_frame(b,u,(.62,.62,.62,-2.9,-2.9,-.1)[i],turn=pi/2-.25)
        bicycle(q,0,0,0,0,('2d5f92','e9dcbd','c93f30','3f7e6c','35425f','dc6c39')[i],.14)
    for u,off,a,tone in ((-38.0,1.9,pi,'8a5a35'),(-18.5,1.35,pi,'3a302c'),(-7.6,-.75,.2,'d9c49b'),(-40.8,1.6,pi-.3,'e9dcbd')):
        q = shore_frame(b,u,off,turn=a)
        dog(q,0,0,0,0,tone)
    place(b,'Deutz • walkers on the terrace',0,0)
    for u in (-39.9,-34.2,-13.4,-3.4):
        x,y,z = beside(u,esplanade(u)-.75 if u<-14. else -.6)
        lamp('Walkway',xyz(*bank(x,y),z+.9),8.5,.16,'ffc27a')


def bloom(q,u,v,w,r,m):
    """One round flower head or a clipped tuft."""
    q.add([(u,v,w+.8*r),(u,v,w-.8*r),*((u+r*cos(i*pi/2+w*9),v+r*sin(i*pi/2+w*9),w) for i in range(4))],
          [(0,2+i,2+(i+1)%4) for i in range(4)]+[(1,2+(i+1)%4,2+i) for i in range(4)],m)


def cargo_bike(q):
    """A long delivery bicycle with two children in its box."""
    bicycle(q,-.09,0,0,0,'2f6b58',rider='dc6c39')
    q.add([(x,y*(1 if z>.1 else .7),z) for z in (.06,.17) for x,y in ((.12,-.07),(.4,-.07),(.4,.07),(.12,.07))],
          [(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'timber')
    q.face([(.13,-.045,.12),(.39,-.045,.12),(.39,.045,.12),(.13,.045,.12)],'Rubber')
    for x in (.2,.31):
        guest(q,x,0,.1,0,.26)
    q.tube((.47,-.012,.06),(.47,.012,.06),.06,'Rubber',n=7)


def hull(q,plan,lines,floor,deck,rake=lambda u,w: 0.):
    """Bow at +u. plan lists (u, half beam), lines run up from the keel as (share of the beam, height, strake above)."""
    lines = [(k,z if callable(z) else (lambda u,z=z: z),m) for k,z,m in lines]
    rows = [[[(u+rake(u,z(u)),s*k*b,z(u)) for u,b in plan] for s in (-1,1)] for k,z,_ in lines]
    for a,b,(_,_,m) in zip(rows,rows[1:],lines):
        q.strip([a[0],b[0]],m)
        q.strip([b[1],a[1]],m)
        for i in (0,-1):
            q.face([a[0][i],b[0][i],b[1][i],a[1][i]][::-1 if i else 1],m)
    k = lines[-1][0]
    q.strip([[(u+rake(u,floor),s*k*b,floor) for u,b in plan] for s in (-1,1)],deck)


def outline(L,B,full=.16,fine=2.3,stern=.3,round_=.1):
    """Half beam at t, from -.5 at the stern to .5 at the bow."""
    def half(t):
        if t>full:
            return B/2*max(.03,1-((t-full)/(.5-full))**fine)**.78
        return B/2*(1-stern*(max(0.,round_-.5-t)/round_)**2)
    return half


def wash_behind(name,u,v,turn,L,B,n=50,k=1.,bow=1.,trail_=1.):
    """Broken water at the stem, two waves that open out and a churned trail, in slivers that thin out astern."""
    b,r = city_parts(),Random(round(100*L+n))
    q = Spot(b,u,v,water_level,turn)
    laid = []
    def sliver(x,y,t,l,w,a):
        # Slivers that cross lie at heights of their own.
        taken = {h for p,s,e,h in laid if hypot(p-x,s-y)<l+e}
        level = next(h for h in range(99) if h not in taken)
        laid.append((x,y,l,level))
        c,s,z = cos(a),sin(a),.042+.0044*level
        q.face([(x-l*c,y-l*s,z),(x+w*s,y-w*c,z),(x+l*c,y+l*s,z),(x-w*s,y+w*c,z)],
               ('Wash white','Wash pale','Wash thin')[min(2,int(3*t))])
    for s in (-1,1):
        for i in range(n):
            t = (i+.8*r.random())/n
            e = (1-.45*t)*r.uniform(.7,1.3)*k
            sliver((.47-(.95+.6*trail_)*t)*L,s*B*(.24+1.35*t**.85)*bow+r.uniform(-.14,.14)*t*B,1.1*t,.42*e,(.034+.02*t)*e,
                   pi-s*atan2(1.35*B*bow,1.6*L))
    for i in range(round(1.6*n)):
        t = r.random()**1.5
        e = (1-.35*t)*r.uniform(.6,1.25)*k
        sliver(-.49*L-.9*trail_*L*t,B*r.uniform(-.34,.34)*(1+.5*t),t*r.uniform(.6,1.25),.38*e,.05*e,r.uniform(-.1,.1))
    foam = place(b,name,0,0)
    foam.visible_shadow = foam.visible_glossy = False


def cloth(name,p,long,high,turn,paint,n=6):
    """A flag with its hoist at p, blown out along turn. paint gives the colour of a square."""
    b = city_parts()
    c,s = cos(turn),sin(turn)
    def at(i,j):
        t = i/n
        fold = .075*long*t*sin(6.6*t+.8*j/n)
        return p[0]+c*long*t-s*fold,p[1]+s*long*t+c*fold,p[2]-high*j/n-.12*long*t*t
    for i in range(n):
        for j in range(n):
            b.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],paint(i,j))
    place(b,name,0,0)['breeze'] = 1.


def german(i,j): return ('25272c','c3322b','f0b52f')[j//2]
def colognes(i,j): return 'c93f30' if j<3 else 'f8f2e6'


def railing(q,path,h,r=.007,m='Ship white'):
    """Posts and two rails along a path of deck points."""
    for a,c in zip(path,path[1:]):
        for t in (h,.52*h):
            q.tube(Vector(a)+up*t,Vector(c)+up*t,r,m,n=3)
        n = max(1,round((Vector(c)-Vector(a)).length/.42))
        for i in range(n):
            p = Vector(a).lerp(Vector(c),i/n)
            q.vertical(p.x,p.y,p.z,p.z+h,r,m,n=3)


def storey(q,a,e,wide,z0,z1,bays,glass,front=3,m='Ship white'):
    """One glazed deck, each pane on the wall behind it and clear of its neighbours."""
    h = z1-z0
    q.block((a+e)/2,0,(z0+z1)/2,e-a,2*wide,h,m)
    w = (e-a)/bays
    for s in (-1,1):
        for i in range(bays):
            u,y = a+w*(i+.5),s*(wide+.006)
            pts = [(u-.41*w,y,z0+.27*h),(u+.41*w,y,z0+.27*h),(u+.41*w,y,z1-.12*h),(u-.41*w,y,z1-.12*h)]
            q.face(pts if s<0 else pts[::-1],glass)
        for i in range(front):
            c,k,x = 2*wide*((i+.5)/front-.5),.42*2*wide/front,(e+.006 if s>0 else a-.006)
            pts = [(x,c-k,z0+.27*h),(x,c+k,z0+.27*h),(x,c+k,z1-.12*h),(x,c-k,z1-.12*h)]
            q.face(pts if s>0 else pts[::-1],glass)


def excursion_ship(q,r):
    """The big white excursion ship: two glazed decks, an open one on top, full of people on a warm evening."""
    L,B,h = 8.4,1.56,.315
    half = outline(L,B)
    rise = lambda u: .2*max(0.,(u/L-.12)/.38)**2
    rake = lambda u,w: .42*(w+.1)*max(0.,(u/L-.3)/.2)**2
    plan = [(t*L,half(t)) for t in (-.5,-.485,-.45,-.4,-.2,0.,.16,.24,.31,.37,.42,.46,.485,.5)]
    hull(q,plan,[(.8,-.18,'Paddle red'),(.94,.035,'Boot stripe'),(.955,.09,'Ship white'),(.985,lambda u: .24+rise(u),'Rhine blue'),
                 (.99,lambda u: .285+rise(u),'Ship white'),(1.,lambda u: .4+rise(u),'Ship white'),(.965,lambda u: .4+rise(u),'Ship white'),(.955,.27,'')],
         .27,'Deck plank',rake)
    for i in range(15):
        for s in (-1,1):
            t = -.4+.043*i
            y = s*(half(t)*.972+.004)
            q.tube((t*L,y,.165),(t*L,y+s*.006,.165),.026,'River saloon',n=6)
    storey(q,-3.35,2.45,.655,.27,.64,17,'River saloon',4)
    q.block(-.5,0,.658,6.6,1.5,.036,'Ship white')
    q.block(-.5,0,.679,6.5,1.42,.012,'Deck plank')
    storey(q,-2.55,2.05,.62,.68,1.05,14,'River saloon',4)
    q.block(-.32,0,1.068,5.35,1.46,.036,'Ship white')
    q.block(-.32,0,1.089,5.25,1.38,.012,'Deck plank')
    for z,d in ((.658,1.512),(1.068,1.472)):
        q.block(-.4,0,z,5.2 if z>1 else 6.44,d,.014,'Rhine blue')
    top = 1.097
    railing(q,[(-2.95,.7,top),(-2.95,-.7,top),(1.55,-.7,top),(2.3,-.42,top),(2.3,.42,top),(1.55,.7,top),(-2.95,.7,top)],.17)
    railing(q,[(-3.76,.7,.687),(-3.76,-.7,.687),(-2.6,-.72,.687)],.17)
    railing(q,[(-2.6,.72,.687),(-3.76,.7,.687)],.17)
    # Wheelhouse forward, mast behind it, two low funnels aft.
    q.block(1.78,0,top+.06,.66,.92,.12,'Ship white')
    q.block(1.78,0,top+.215,.62,.88,.2,'Ship white')
    for i in range(4):
        y = -.44+.22*(i+.5)
        q.face([(2.096,y-.092,top+.13),(2.096,y+.092,top+.13),(2.096,y+.092,top+.3),(2.096,y-.092,top+.3)],'River saloon')
    for s in (-1,1):
        for i in range(3):
            u = 1.47+.207*(i+.5)
            pts = [(u-.085,s*.446,top+.13),(u+.085,s*.446,top+.13),(u+.085,s*.446,top+.3),(u-.085,s*.446,top+.3)]
            q.face(pts if s<0 else pts[::-1],'River saloon')
    q.block(1.8,0,top+.334,.84,1.06,.036,'Ship white')
    q.block(1.8,0,top+.358,.66,.9,.014,'Rhine blue')
    q.vertical(1.32,0,top,top+1.02,.02,'Ship white',.012,5)
    q.tube((1.32,-.26,top+.72),(1.32,.26,top+.72),.011,'Ship white',n=4)
    q.block(1.36,0,top+.56,.05,.34,.035,'Hold steel')
    q.vertical(1.32,0,top+1.02,top+1.07,.024,bulb,n=5)
    for s in (-1,1):
        q.vertical(-1.42,s*.48,top,top+.3,.075,'Rhine blue',n=7)
        q.vertical(-1.42,s*.48,top+.3,top+.36,.079,'Rhine yellow',n=7)
        for u in (-.9,.2,1.1):
            lifebuoy(q,u,s*.725,top+.1,0 if s<0 else pi)
        for u in (-2.1,-1.82):
            q.tube((u-.1,s*.62,top+.05),(u+.1,s*.62,top+.05),.045,'Tent white',n=6)
    # The awning over the after end, with tables under it.
    for i in range(9):
        a,c = -2.92+.145*i,-2.92+.145*(i+1)
        m = 'Rhine blue' if i%2 else 'China silk'
        vs = (-.72,-.36,0.,.36,.72)
        q.strip([[(u,v,top+.36+.05*(1-(v/.72)**2)) for u in (a,c)] for v in vs],m)
        for s in (-1,1):
            pts = [(a,s*.72,top+.31),(c,s*.72,top+.31),(c,s*.72,top+.36),(a,s*.72,top+.36)]
            q.face(pts if s<0 else pts[::-1],m)
    for u in (-2.86,-2.3,-1.68):
        for s in (-1,1):
            q.vertical(u,s*.69,top,top+.36,.01,'Ship white',n=4)
    for u in (-2.55,-2.0):
        for s in (-1,1):
            q.block(u,s*.36,top+.13,.24,.24,.015,'Ship white')
            for x,a in ((-.18,0),(.18,pi)):
                guest(q,u+x,s*.36,top+.08,a,h,r)
    # Rows of benches, most of the seats taken.
    for i in range(7):
        u = -1.02+.36*i
        for s in (-1,1):
            q.block(u,s*.35,top+.075,.12,.5,.018,'timber')
            q.block(u-.07,s*.35,top+.15,.016,.5,.09,'timber')
            for k in (-1,0,1):
                if r.random()<.72:
                    guest(q,u,s*.35+.155*k,top+.084,r.uniform(-.6,.6),h,r)
    for u,s,a in ((-1.55,1,pi/2),(-1.2,-1,-pi/2),(.35,1,pi/2),(1.35,-1,-pi/2),(1.2,1,pi/2+.3),(2.17,-1,-.4),(2.2,1,.3)):
        folk(q,u,s*(.62 if u<1.5 else .24),top,a+r.uniform(-.2,.2),h=h,r=r)
    for u,v,a in ((-3.5,.3,pi),(-3.45,-.12,pi+.4),(-3.1,-.5,-2.),(-2.85,.5,2.2),(-3.2,.12,.3)):
        folk(q,u,v,.687,a,h=h,r=r)
    for u,v,a in ((-3.75,.25,pi),(-3.7,-.2,pi),(2.75,.3,.4),(3.0,-.14,-.2),(3.25,.1,.1),(2.8,-.35,-.6)):
        folk(q,u,v,.27,a,h=h,r=r)
    q.block(3.45,0,.33,.22,.2,.1,'Hold steel')
    # Strings of bulbs over all from stem to stern.
    q.vertical(4.02,0,.42,.98,.012,'Ship white',n=4)
    q.vertical(-4.05,0,.4,1.3,.012,'Ship white',.008,4)
    festoon(q,(4.02,0,.97),(1.32,0,top+.98),.1,13)
    festoon(q,(1.32,0,top+.98),(-2.95,0,top+.44),.16,19)
    return q.where(-4.06,0,1.28)


def barge(q,r):
    """A loaded gravel barge, long and low, with the skipper's house, wheelhouse and car aft."""
    L,B,h = 9.9,1.18,.35
    half = outline(L,B,.36,2.6,.25,.07)
    top = lambda u: .17+.2*max(0.,(u/L-.32)/.18)**2+.07*max(0.,(-.34-u/L)/.16)
    rake = lambda u,w: .35*w*max(0.,(u/L-.42)/.08)**2
    plan = [(t*L,half(t)) for t in (-.5,-.485,-.45,-.36,-.2,0.,.2,.36,.4,.435,.465,.485,.5)]
    hull(q,plan,[(.9,-.16,'Barge deck'),(.985,.03,'Barge hull'),(.995,lambda u: top(u)-.035,'Ship white'),(1.01,top,'Ship white'),
                 (.975,top,'Barge deck'),(.965,.12,'')],.12,'Barge deck',rake)
    # Coaming and load. The heaps lie one behind the other, as the crane left them.
    a,e,w = -2.55,3.95,.45
    for s in (-1,1):
        q.block((a+e)/2,s*w,.21,e-a+.06,.035,.18,'Hold steel')
        q.block((a+e)/2,s*w,.306,e-a+.1,.06,.018,'Ship white')
    for u in (a,e):
        q.block(u,0,.212,.035,2*w,.184,'Hold steel')
    us = [a+.03+(e-a-.06)*i/26 for i in range(27)]
    heap = lambda u,t: .26+(1-t*t)*(.13+.075*sin(3.05*u+.6)+.03*sin(7.3*u))
    q.strip([[(u,t*(w-.02),heap(u,t)) for u in us] for t in (-1,-.62,-.2,.2,.62,1)],'Rhine gravel')
    for i in range(1,13):
        for s in (-1,1):
            q.block(a+(e-a)*i/13,s*(w+.028),.2,.03,.02,.15,'Hold steel')
    # The house with its terrace, then the wheelhouse on its column.
    q.block(-3.72,0,.27,1.66,.94,.3,'Ship white')
    for s in (-1,1):
        for i in range(5):
            u = -4.38+.33*i
            pts = [(u-.09,s*.476,.24),(u+.09,s*.476,.24),(u+.09,s*.476,.37),(u-.09,s*.476,.37)]
            q.face(pts if s<0 else pts[::-1],'River saloon')
    q.block(-3.72,0,.434,1.78,1.04,.028,'Hold steel')
    q.block(-3.12,0,.53,.36,.6,.17,'Ship white')
    storey(q,-3.36,-2.84,.35,.61,.86,3,'River saloon',3)
    q.block(-3.1,0,.876,.66,.82,.032,'Ship white')
    q.vertical(-3.22,0,.89,1.42,.014,'Ship white',.009,5)
    q.block(-3.18,0,1.2,.03,.26,.03,'Hold steel')
    q.vertical(-3.22,0,1.42,1.46,.02,bulb,n=5)
    # The skipper's small red car on the roof aft, two bicycles, pots of geraniums.
    f = Spot(q,-4.17,0,.448,pi/2)
    f.block(0,0,.075,.62,.25,.085,'c93f30')
    f.add([(x,y,z) for z,l,w_ in ((.117,.4,.232),(.19,.27,.19)) for x,y in ((-l/2-.03,-w_/2),(l/2-.03,-w_/2),(l/2-.03,w_/2),(-l/2-.03,w_/2))],
          [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Boot stripe')
    f.block(-.03,0,.196,.28,.2,.014,'c93f30')
    for x in (-.19,.19):
        for s in (-1,1):
            f.tube((x,s*.09,.045),(x,s*.128,.045),.045,'Rubber',n=7)
    bicycle(q,-3.62,.4,.448,0,'2d5f92',k=.17)
    for i in range(6):
        bloom(q,-4.4+.13*i,-.5,.49,.035,('d8402f','f0a4a8','6d8a35')[i%3])
    folk(q,-3.5,-.28,.448,-pi/2-.3,h=h,coat='f5efe0',r=r)
    folk(q,1.9,-.515,.13,0.,h=h,coat='dc6c39',r=r)
    dog(q,1.5,-.515,.13,0.,'8a5a35',.18)
    # Winch, anchor light and spare hatch forward.
    q.block(4.35,0,.2,.2,.34,.14,'Hold steel')
    q.vertical(4.62,0,.2,.82,.012,'Ship white',n=4)
    q.vertical(4.62,0,.82,.86,.02,bulb,n=5)
    for s in (-1,1):
        q.vertical(4.12,s*.3,.12,.23,.03,'Rubber',n=6)
        lifebuoy(q,-2.96,s*.362,.7,0 if s<0 else pi,.9)
    q.vertical(-4.82,0,.2,.88,.01,'Ship white',n=4)
    return q.where(-4.83,0,.87)


def ferry(q,r):
    """The small passenger ferry that runs across to Deutz."""
    L,B,h = 2.9,.92,.28
    half = outline(L,B,.2,2.4,.2,.12)
    top = lambda u: .23+.09*max(0.,2*u/L)**2
    plan = [(t*L,half(t)) for t in (-.5,-.46,-.3,0.,.2,.32,.41,.46,.5)]
    hull(q,plan,[(.75,-.12,'Paddle red'),(.92,.03,'2f6b58'),(.98,lambda u: top(u)-.07,'Rhine yellow'),(.985,lambda u: top(u)-.045,'Ship white'),
                 (1.,top,'Ship white'),(.94,top,'Ship white'),(.93,.13,'')],.13,'Deck plank',lambda u,w: .3*w*max(0.,2*u/L-.5)**2)
    storey(q,-.55,.62,.35,.13,.5,5,'River saloon',2)
    q.block(-.2,0,.516,2.05,.9,.034,'Ship white')
    q.block(-.2,0,.54,1.9,.78,.014,'2f6b58')
    for s in (-1,1):
        for u in (-1.12,-.8):
            q.vertical(u,s*.4,.13,.5,.01,'Ship white',n=4)
        lifebuoy(q,-.68,s*.42,.33,0 if s<0 else pi)
        q.block(-.94,s*.27,.2,.62,.14,.02,'timber')
        for x in (-.18,.0,.18):
            if r.random()<.85:
                guest(q,-.94+x,s*.27,.21,-s*pi/2,h,r)
    q.vertical(.42,0,.55,.86,.012,'Ship white',n=4)
    q.vertical(.42,0,.86,.9,.02,bulb,n=5)
    for u,v,a in ((.86,.16,.2),(.9,-.17,-.3),(1.08,.02,0.),(-1.3,.05,pi)):
        folk(q,u,v,.13,a,h=h,r=r)
    q.vertical(-1.4,0,.23,.62,.009,'Ship white',n=4)
    return q.where(-1.41,0,.61)


def eight(q,blade='c93f30',r=idle):
    """A racing eight between two strokes: arms out, knees up, the blades feathered over the water."""
    L,B = 17.2,.62
    plan = [(t*L,B/2*max(.04,1-abs(2*t)**2.2)**.8) for t in (-.5,-.46,-.38,-.3,-.1,.1,.3,.38,.46,.5)]
    rim = lambda u: .21+.02*abs(2*u/L)**3
    end = lambda z: lambda u: z+(.19-z)*abs(2*u/L)**7
    hull(q,plan,[(.6,end(-.12),'Ship white'),(.97,end(.06),'Ship white'),(1.,end(.145),blade),(1.,rim,'Ship white'),
                 (.84,rim,'Rubber'),(.8,.13,'')],.13,'Rubber')
    for part in (plan[:4],plan[6:]):
        q.strip([[(u,s*.9*b,rim(u)+.012) for u,b in part] for s in (-1,1)],'Ship white')
    for i in range(8):
        # The crew looks astern.
        f = Spot(q,4.55-1.26*i,0,.15,pi)
        e,skin = (-1)**i,r.choice(skins)
        rounds(f,[(0,0,0,.12,.17),(.12,0,.27,.11,.15),(.27,0,.55,.12,.21),(.33,0,.67,.06,.09)],'f8f2e6')
        rounds(f,[(.36,0,.66,.05,.055),(.4,0,.79,.095,.085),(.4,0,.91,.075,.07)],skin)
        rounds(f,[(.355,0,.78,.1,.1),(.37,0,.9,.105,.1),(.38,0,.985,.05,.05)],r.choice(hairs))
        hand,lock = Vector((.92,-e*.06,.3)),Vector((.42,e*.86,.2))
        for t in (-1,1):
            f.tube((.06,t*.09,.08),(.5,t*.11,.36),.085,'2a3546',.07,4)
            f.tube((.5,t*.11,.36),(.9,t*.09,.02),.065,skin,.045,4)
            f.tube((.28,t*.2,.54),tuple(hand+Vector((0,t*.12,0))),.05,skin,.036,4)
            f.tube((.42+.36*t,e*.27,.06),tuple(lock),.022,'Galvanised',n=3)
        reach = lambda t: hand.lerp(lock,t)
        f.tube(tuple(reach(0)),tuple(reach(2.62)),.038,'e9dcbd',n=4)
        side = Vector((.92,e*.5,0)).normalized()*.14
        for a,c,m in ((2.45,2.8,blade),(2.8,3.05,'f8f2e6')):
            p = [tuple(reach(t)+side*s) for t,s in ((a,-.8 if a<2.5 else -1),(c,-1),(c,1),(a,.8 if a<2.5 else 1))]
            f.face(p if e>0 else p[::-1],m)
    f = Spot(q,-6.1,0,.05,0.)
    rounds(f,[(0,0,.02,.13,.17),(-.04,0,.3,.11,.15),(-.03,0,.55,.11,.2),(0,0,.66,.05,.08)],'35425f')
    rounds(f,[(.02,0,.65,.05,.055),(.04,0,.78,.095,.085),(.03,0,.89,.075,.07)],'ecb088')
    rounds(f,[(0,0,.78,.1,.1),(.01,0,.89,.11,.1),(.02,0,.97,.05,.05)],blade)


def coach_boat(q,r=idle):
    """The coach's low launch, an outboard at the stern."""
    L,B = 5.,1.9
    top = lambda u: .52+.2*max(0.,2*u/L)**2
    half = outline(L,B,.05,2.4,.12,.4)
    hull(q,[(t*L,half(t)) for t in (-.5,-.3,-.1,.08,.24,.36,.44,.48,.5)],
         [(.7,-.15,'Ship white'),(.92,.08,'Ship white'),(.98,.36,'Rhine blue'),(1.,top,'Ship white'),
          (1.04,lambda u: top(u)+.06,'Ship white'),(.88,lambda u: top(u)+.06,'Ship white'),(.84,.2,'')],.2,'Hold steel')
    q.block(-.35,.32,.62,.4,.5,.84,'Ship white')
    q.block(-1.25,.3,.42,.46,.7,.44,'35425f')
    q.block(1.35,0,.5,.5,1.1,.08,'35425f')
    q.block(-L/2-.16,0,.62,.36,.34,.5,'Rubber')
    folk(q,-1.2,.3,.66,.05,'sit',.34,'2d5f92',hands=((.36,-.08,.62),(.36,.1,.62)),r=r)
    f = folk(q,.35,-.2,.2,.25,h=.34,coat='c93f30',hat='f5efe0',hands=((.17,-.03,.86),(.02,.16,.5)),r=r)
    spindle(f,[(.12,-.02,.88,.018,.018),(.27,-.03,.885,.06,.06)],'f5efe0',5)


def kayak(q,paint,coat,side=1,r=idle):
    """A river kayak with its paddler, one blade in the water."""
    spindle(q,[(u*2.5,0,.1+.18*u*u,.32*max(.05,1-u*u)**.7,.18*max(.15,1-u*u)**.5) for u in (-1.,-.8,-.5,-.15,.2,.55,.82,1.)],paint,7)
    rounds(q,[(-.1,0,.23,.34,.25),(-.1,0,.32,.32,.23)],'Rubber',8)
    f = Spot(q,-.15,0,-.44,0.,1.76)
    skin = r.choice(skins)
    rounds(f,[(0,0,.42,.074,.1),(.01,0,.6,.066,.09),(.02,0,.77,.07,.122),(.015,0,.835,.034,.05)],coat)
    rounds(f,[(.03,0,.82,.03,.032),(.035,0,.89,.055,.05),(.03,0,.96,.043,.04)],skin)
    rounds(f,[(0,0,.88,.06,.06),(.01,0,.955,.063,.06),(.015,0,1.01,.03,.03)],r.choice(('f5efe0','2d5f92','4a352b')))
    a,c = (.45,-1.05*side,1.05),(.5,1.05*side,.12)
    q.tube(a,c,.028,'Rubber',n=4)
    for p,g in ((a,.12),(c,-.12)):
        q.face([(p[0]-.12,p[1],p[2]),(p[0]+.12,p[1],p[2]),(p[0]+.1,p[1]*1.34,p[2]+g*1.1),(p[0]-.1,p[1]*1.34,p[2]+g*1.1)],'e4ab3a')
    for t in (-1,1):
        f.tube((.02,t*.12,.79),(.3,t*.3,.62-.1*t*side),.03,coat,.022,4)


def motor_yacht(q,r):
    """A white cabin cruiser on its way downstream."""
    L,B = 2.5,.82
    half = outline(L,B,.02,2.2,.12,.3)
    top = lambda u: .2+.12*max(0.,2*u/L)**2
    hull(q,[(t*L,half(t)) for t in (-.5,-.3,0.,.14,.27,.36,.43,.47,.5)],
         [(.7,-.1,'Paddle red'),(.9,.03,'Rhine blue'),(.93,.06,'Ship white'),(1.,top,'Ship white'),(.94,top,'Ship white'),(.93,.12,'')],
         .12,'Deck plank',lambda u,w: .4*w*max(0.,2*u/L-.2)**2)
    rings(q,[[(u+x*(.8 if u>0 else 0),y*w,z) for u,y in ((-.42,-1),(.72,-1),(.72,1),(-.42,1))] for z,w,x in ((.14,.32,0),(.34,.3,-.12))],'Ship white')
    rings(q,[[(u+x*(1 if u>0 else 0),y*w,z) for u,y in ((-.42,-1),(.72,-1),(.72,1),(-.42,1))] for z,w,x in ((.34,.3,-.1),(.5,.26,-.4))],'River saloon')
    q.block(-.08,0,.512,.94,.6,.024,'Ship white')
    q.vertical(-.3,0,.52,.8,.01,'Ship white',n=4)
    q.vertical(-.3,0,.8,.83,.016,bulb,n=5)
    for u,v,a in ((-.72,.12,.1),(-.8,-.14,.4)):
        guest(q,u,v,.17,a,.27,r)
    return q.where(-1.24,0,.52)


def buoy(q):
    """A red river buoy that leans in the current, with the water breaking round it."""
    f = Spot(q,0,0,-.05)
    lean = lambda z: .42*z
    for z0,z1,r0,r1,m in ((-.1,.12,.17,.17,'Paddle red'),(.12,.16,.17,.05,'Paddle red'),(.16,.46,.045,.04,'Paddle red'),(.46,.6,.1,.1,'Paddle red'),(.6,.64,.1,.02,'Paddle red')):
        f.tube((lean(z0),0,z0),(lean(z1),0,z1),r0,m,r1,9)
    f.tube((lean(.24),0,.24),(lean(.34),0,.34),.052,'Ship white',.05,9)


def swan(q,u,v,turn,k=.3):
    f = Spot(q,u,v,water_level,turn,k)
    spindle(f,[(-.42,0,.24,.02,.02),(-.33,0,.17,.1,.07),(-.12,0,.12,.17,.14),(.1,0,.1,.155,.125),(.26,0,.12,.07,.08)],'fbf8f0',7)
    f.pipe([(.2,0,.14),(.31,0,.25),(.29,0,.41),(.275,0,.55),(.32,0,.63),(.39,0,.62)],.04,'fbf8f0',5)
    f.tube((.38,0,.625),(.51,0,.58),.034,'dc6c39',.008,5)


def duck(q,u,v,turn,drake,k=.3):
    f = Spot(q,u,v,water_level,turn,k)
    spindle(f,[(-.3,0,.12,.015,.015),(-.18,0,.07,.09,.07),(.03,0,.06,.105,.085),(.19,0,.075,.045,.055)],'b5a996' if drake else '6d5a45',6)
    f.tube((.14,0,.08),(.18,0,.23),.04,'2c6149' if drake else '5a4936',.05,5)
    f.tube((.18,0,.225),(.31,0,.2),.032,'e4ab3a',.018,4)


def gull(q,u,v,w,turn,k=.2):
    f = Spot(q,u,v,w,turn,k)
    spindle(f,[(-.3,0,.02,.02,.02),(-.1,0,0,.08,.07),(.14,0,.02,.07,.07),(.26,0,.04,.04,.04)],'fbf8f0',6)
    f.tube((.26,0,.04),(.36,0,.02),.02,'e4ab3a',.006,4)
    for s in (-1,1):
        for (u0,v0,w0),(u1,v1,w1),b0,b1,m in (((.1,.05,.04),(.14,.36,.16),.2,.18,'fbf8f0'),((.14,.36,.16),(-.1,.78,.1),.18,.04,'aab2ba')):
            f.face([(u0,s*v0,w0),(u0-b0,s*v0,w0),(u1-b1,s*v1,w1),(u1,s*v1,w1)][::s],m)


def cormorant(q,u,v,w,turn,drying=False,k=.3):
    """On its post after the hunt, some with the wings hung out to dry."""
    f = Spot(q,u,v,w,turn,k)
    dark_,sheen = '20242a','39434a'
    rounds(f,[(-.12,0,.0,.05,.05),(-.06,0,.14,.12,.11),(.02,0,.34,.11,.11),(.09,0,.48,.05,.055)],dark_,6)
    f.pipe([(.09,0,.46),(.15,0,.6),(.12,0,.74),(.17,0,.82)],.036,dark_,5)
    f.tube((.16,0,.82),(.34,0,.84),.032,'d6b04a',.01,4)
    f.tube((-.1,0,.06),(-.3,0,-.06),.06,dark_,.03,4)
    if drying:
        for s in (-1,1):
            f.face([(.06,s*.06,.44),(.1,s*.42,.52),(0,s*.46,.2),(-.02,s*.1,.16)][::s],sheen)
            f.face([(.1,s*.42,.52),(.02,s*.78,.4),(-.05,s*.7,.12),(0,s*.46,.2)][::s],dark_)


def line(q,a,b,sag=.08,r=.008):
    a,b = Vector(a),Vector(b)
    thread(q,[a.lerp(b,i/5)-up*sag*sin(pi*i/5) for i in range(6)],r,'e9dcbd')


def landing_stage():
    """A steel pontoon below the steps, a gangway down to it and a few boats on its lines."""
    group('17  •  Landing stage')
    deck = water_level+.17
    b = city_parts()
    c = -16.05
    q = Spot(b,*outward(c,7.5),0,heading(c))
    q.block(0,0,water_level+.02,3.5,1.,.28,'Hold steel')
    q.block(0,0,deck-.004,3.56,1.06,.026,'Deck plank')
    for s in (-1,1):
        for i in range(8):
            q.tube((-1.55+.44*i,s*.54,water_level+.09),(-1.4+.44*i,s*.54,water_level+.09),.045,'Rubber',n=6)
    railing(q,[(-1.72,-.5,deck),(-.32,-.5,deck)],.2,.008,'Galvanised')
    railing(q,[(.32,-.5,deck),(1.72,-.5,deck),(1.72,.5,deck)],.2,.008,'Galvanised')
    railing(q,[(-1.72,-.5,deck),(-1.72,.5,deck)],.2,.008,'Galvanised')
    # Shelter with a glowing ceiling, a ring, a board of sailings.
    for x in (-1.5,-.62):
        q.block(x,-.3,deck+.27,.03,.03,.5,'Rhine blue')
        q.block(x,.06,deck+.27,.03,.03,.5,'Rhine blue')
    q.block(-1.06,-.12,deck+.54,1.1,.62,.035,'Rhine blue')
    q.block(-1.06,-.12,deck+.516,.8,.24,.012,'Kiosk pane')
    q.block(-1.06,-.31,deck+.3,.8,.012,.36,'Kiosk pane')
    q.block(-1.06,-.2,deck+.11,.78,.12,.016,'timber')
    for x,a in ((-1.3,.1),(-1.08,-.1),(-.8,.2)):
        folk(q,x,-.18,deck+.118,pi/2+a,'sit')
    lifebuoy(q,.78,-.525,deck+.13,0,1.2)
    q.block(1.3,-.46,deck+.3,.26,.02,.22,'Rhine blue')
    for x in (1.2,1.4):
        q.vertical(x,-.44,deck,deck+.4,.01,'Galvanised',n=4)
    for x,y,a,k in ((-.25,.2,pi/2,.42),(-.06,.1,pi/2+.3,.42),(.3,.28,pi/2,.42),(.47,.3,pi/2-.2,.29),(.92,.05,pi/2+.1,.42),(1.12,.1,pi-.3,.42),(-.42,-.2,.2,.42)):
        folk(q,x,y,deck,a,h=k)
    bicycle(q,1.45,-.12,deck,pi/2+.2,'c93f30')
    # Piles that hold the pontoon as the river rises and falls. Cormorants like them.
    for x,y in ((-1.92,.25),(1.92,.25),(-1.92,-.4),(1.92,-.4)):
        q.vertical(x,y,water_level-.3,.36,.06,'Galvanised',n=8)
        q.vertical(x,y,.36,.4,.072,'Rhine yellow',.03,8)
        q.vertical(x,y,water_level-.3,water_level+.09,.0635,'Rubber',n=8)
    cormorant(q,-1.92,.25,.4,2.4,True)
    cormorant(q,1.92,.25,.4,.4)
    # Truss gangway from the edge of the terrace.
    a,e = Vector((*outward(c,esplanade(c)-.35),walk_z+.03)),Vector((*q.where(0,-.42)[:2],deck+.04))
    along = (e-a).normalized()
    side = along.cross(up).normalized()*.2
    n = 11
    for i in range(n):
        p,t = a.lerp(e,i/n),a.lerp(e,(i+1)/n)
        b.face([p-side,t-side,t+side,p+side][::-1],'Deck plank' if i%2 else 'timber')
        for s in (-1,1):
            k = side*s
            for h in (.0,.23):
                b.tube(p+k+up*h,t+k+up*h,.012,'Galvanised',n=3)
            b.tube(p+k+up*(.23*(i%2)),t+k+up*(.23*(1-i%2)),.009,'Galvanised',n=3)
    for t,a_ in ((.35,0),(.62,pi)):
        p = a.lerp(e,t)
        folk(b,p.x,p.y,p.z+.004,atan2(along.y,along.x)+a_)
    place(b,'Deutz • landing stage',0,0)

    b = city_parts()
    q = Spot(b,*outward(c,7.5),water_level,heading(c))
    r = Random(44)
    f = Spot(q,.2,.98,0,pi+.04,.2)
    sloop(f,r)
    for x,to in ((-.36,-1.05),(.74,1.6)):
        line(q,(x,.84,.13),(to,.5,.17),.02)
    for x,t,tone in ((-2.62,.35,'c98a45'),(-3.1,.6,'Rhine blue')):
        rowing_boat(Spot(q,x,-.55,0,t+pi/2,.21),tone)
    line(q,(-2.45,-.2,.1),(-1.92,-.3,.4),.05)
    place(b,'Deutz • boats at the landing stage',0,0)
    q = Spot(city_parts(),*outward(c,7.5),0,heading(c))
    lamp('Landing light',xyz(*bank(*q.where(-1.06,.1)[:2]),deck+.42),3.2,.18,'ffbf74')


def sloop(q,r):
    """An open boat of varnished wood with a picnic going round."""
    L,B = 6.2,2.
    half = outline(L,B,.0,2.3,.25,.4)
    top = lambda u: .55+.22*max(0.,2*u/L)**2
    hull(q,[(t*L,half(t)) for t in (-.5,-.4,-.2,0.,.16,.3,.4,.46,.5)],
         [(.6,-.2,'Kiosk timber'),(.88,.06,'Kiosk timber'),(.98,lambda u: top(u)-.1,'Ship white'),(1.,top,'timber'),(.9,top,'timber'),(.86,.2,'')],.2,'Deck plank')
    q.block(-.4,0,.5,1.5,.6,.06,'timber')
    for u in (-.9,-.3,.3):
        for s in (-1,1):
            if r.random()<.8:
                guest(q,u,s*.62,.42,-s*pi/2,.36,r)
    guest(q,-2.1,.1,.45,0,.36,r)


def rowing_boat(q,tone):
    L,B = 3.9,1.35
    half = outline(L,B,.0,2.2,.4,.45)
    top = lambda u: .36+.18*max(0.,2*u/L)**2
    hull(q,[(t*L,half(t)) for t in (-.5,-.3,0.,.2,.35,.45,.5)],
         [(.6,-.14,tone),(.88,.05,tone),(1.,top,'timber'),(1.02,lambda u: top(u)+.05,'timber'),(.88,lambda u: top(u)+.05,'timber'),(.8,.1,'')],.1,'Deck plank')
    for t in (-.3,.05,.3):
        q.block(t*L,0,.28,.22,B*(.8 if t<.2 else .6),.05,'timber')


def on_the_river():
    """What is under way between the two banks, each with a wake as strong as its speed."""
    group('17  •  Boats on the Rhine')
    r = Random(1814)
    def launch(label,build,u,v,turn,k=1.,*rest):
        b = city_parts()
        p = build(Spot(b,u,v,water_level,turn,k),*rest)
        place(b,'Rhine • '+label,0,0)
        return p
    u,v,a = -9.3,-21.9,radians(174)
    p = launch('excursion ship',excursion_ship,u,v,a,1.,r)
    cloth('Rhine • ensign of the excursion ship',p,.44,.27,.25,german)
    wash_behind('Rhine • wash of the excursion ship',u,v,a,8.4,1.56,62,1.05,.9,.5)
    for x in (-1.6,1.5):
        q = Spot(city_parts(),u,v,0,a)
        lamp('Ship lights',xyz(*bank(*q.where(x,1.05)[:2]),water_level+.75),2.6,.4,'ffb763')
    u,v,a = -26.2,-23.7,radians(-4)
    p = launch('gravel barge',barge,u,v,a,1.,r)
    cloth('Rhine • ensign of the barge',p,.34,.21,pi-.4,german)
    wash_behind('Rhine • wash of the barge',u,v,a,9.9,1.18,46,.8,.8,.42)
    u,v,a = 1.5,-6.9,radians(192)
    p = launch('passenger ferry',ferry,u,v,a,1.,r)
    cloth('Rhine • ensign of the ferry',p,.2,.13,.3,colognes)
    wash_behind('Rhine • wash of the ferry',u,v,a,2.9,.92,24,.55,.8,.6)
    u,v,a = -16.6,-34.9,radians(6)
    launch('rowing eight',eight,u,v,a,.2)
    wash_behind('Rhine • wash of the eight',u,v,a,3.4,.3,16,.36,.9,.6)
    u,v,a = -19.9,-36.3,radians(3)
    launch('launch of the coach',coach_boat,u,v,a,.2)
    wash_behind('Rhine • wash of the coach',u,v,a,1.,.38,18,.34,1.1,1.1)
    for u,v,a,paint,coat,side in ((-9.3,-34.2,radians(163),'dc6c39','2d5f92',1),(-7.2,-32.9,radians(172),'e4ab3a','c93f30',-1)):
        launch('kayak',kayak,u,v,a,.21,paint,coat,side)
        wash_behind('Rhine • wash of a kayak',u,v,a,1.05,.13,7,.26,.9,.7)
    u,v,a = 19.,-18.3,radians(188)
    p = launch('motor yacht',motor_yacht,u,v,a,1.,r)
    cloth('Rhine • ensign of the yacht',p,.17,.11,.2,german)
    wash_behind('Rhine • wash of the yacht',u,v,a,2.5,.82,28,.6,1.,.9)
    b = city_parts()
    buoy(Spot(b,-22.8,-33.1,water_level))
    place(b,'Rhine • river buoy',0,0)
    wash_behind('Rhine • water at the buoy',-22.8,-33.1,pi,.5,.34,7,.24,1.2,1.4)
    b = city_parts()
    for u,off,a,k in ((-12.6,5.4,2.9,.31),(-13.5,6.1,2.7,.3),(-11.7,6.3,3.4,.29),(-33.6,9.2,.4,.31),(-34.7,9.7,.1,.3)):
        swan(b,*outward(u,off),a,k)
    for i,(u,off,a) in enumerate(((-9.9,4.6,2.6),(-9.4,5.0,2.9),(-10.3,5.3,2.4),(-6.1,3.4,1.9),(-5.7,3.9,2.2),(-29.4,8.9,.2),(-28.8,9.4,.5))):
        duck(b,*outward(u,off),a,i%2==0)
    for u,v,w,a in ((-15.4,-27.3,1.3,.6),(-12.1,-29.6,1.75,2.7),(-21.7,-27.9,1.5,.2),(-4.1,-30.1,1.2,2.3),(-27.4,-17.6,1.9,.9)):
        gull(b,u,v,w,a)
    place(b,'Rhine • water birds',0,0)
    q = Spot(city_parts(),-26.2,-23.7,0,radians(-4))
    lamp('Wheelhouse',xyz(*bank(*q.where(-3.1,-.75)[:2]),water_level+.7),1.3,.25,'ffb763')


def blanket(q,wide,deep,tone,trim=None):
    """A cloth on the grass. Its corners follow the slope."""
    def corner(x,y,lift):
        u,v,_ = q.where(x,y)
        return x,y,(turf(u,shoreline(u)-v)-q.origin[2]+lift)/q.k
    def sheet(w,d,lift,m):
        q.face([corner(x*w/2,y*d/2,lift) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))],m)
    sheet(wide,deep,.02,tone)
    if trim:
        sheet(wide*.72,deep*.68,.026,trim)


def picnic(b,u,s,turn,people,tone,trim,r,extra=''):
    q = lawn(b,u,s,turn)
    blanket(q,.62+.12*(people>3),.5,tone,trim)
    for i in range(people):
        a = i*2*pi/people+r.uniform(-.3,.3)
        x,y = .27*cos(a),.2*sin(a)
        folk(q,x,y,.03,a+pi+r.uniform(-.5,.5),'ground',.29 if i==people-1 and people>2 else .42,r=r)
    q.block(.03,.02,.055,.1,.07,.06,'c98a45')
    q.vertical(-.06,.05,.03,.1,.012,'2f6b58',.006,5)
    q.vertical(.0,-.07,.03,.045,.04,'f5efe0',n=6)
    if 'dog' in extra:
        dog(q,.52,-.12,0,2.6,'d9c49b')
    if 'bike' in extra:
        bicycle(q,-.68,.1,0,1.2,'2d5f92')


def rose_bed(b,u0,u1,s,tones,r):
    """A long, low bed beside the path, clipped box round it."""
    n = round((u1-u0)/.33)
    for i in range(n):
        u = u0+(u1-u0)*(i+.5)/n
        w = s(u)
        q = lawn(b,u,w,atan2((shoreline(u+.1)-s(u+.1))-(shoreline(u-.1)-s(u-.1)),.2),1.,-.01)
        for y in (-.2,.2):
            q.block(0,y,.05,.36,.06,.12,'4f7029')
        for k in range(5):
            bloom(q,r.uniform(-.15,.15),r.uniform(-.13,.13),r.uniform(.075,.13),.05,r.choice(tones+('5f7f31',)))


def roman_gate():
    """Foundations of the river gate of the Roman fort: two round towers and the road between them."""
    group('18  •  Roman gate of Deutz')
    b = city_parts()
    r = Random(310)
    turn = heading(gate_u)
    q = lawn(b,gate_u,gate_s,turn)
    base = lambda x,y: turf(*(lambda p: (p[0],shoreline(p[0])-p[1]))(q.where(x,y)))-q.origin[2]
    def stone(x,y,a,long,thick,h,k):
        # Neighbours end at least 8 mm apart, no two tops lie in one plane.
        h = .024*round((base(x,y)+h)/.024)+.008*(k%3)-base(x,y)
        f = Spot(q,x,y,base(x,y),a+r.uniform(-.05,.05))
        f.block(0,0,h/2-.05,long,thick,h+.1,r.choice(('Roman stone','Roman stone','Eifel stone')))
    for c in (-1.12,1.12):
        for k in range(17):
            # Each tower is a round front towards the river and two walls that run back from it.
            t = k/16
            if t<.62:
                a = pi*(t/.62)
                x,y,way = c+.72*cos(a),.2+.72*sin(a),a+pi/2
            else:
                side = -1 if k%2 else 1
                x,y,way = c+side*.72,.12-.3*((k-10)//2),pi/2
            h = .12+.17*abs(sin(1.7*k+c))+r.uniform(0,.05)
            stone(x,y,way,.31,.17,h,k%2)
        for k in range(5):
            stone(c-.58+.29*k,-.98,0,.28,.16,.1+.12*r.random(),2)
    for k in range(7):
        # Worn slabs of the road through the gate.
        q.block(r.uniform(-.06,.06),-.95+.33*k,base(0,-.95+.33*k)+.004,.62,.28,.03,'Domplatte')
    for x,y,a in ((.12,-.3,pi/2),(-.14,-.36,pi/2+.4),(-2.25,.1,-.2),(2.2,-.7,2.8)):
        folk(q,x,y,base(x,y)+.02,a,r=r)
    folk(q,2.28,-.45,base(2.28,-.45),2.9,h=.25,r=r)
    q.block(-2.05,-.9,base(-2.05,-.9)+.2,.3,.02,.2,'35425f')
    for s in (-1,1):
        q.vertical(-2.05+s*.12,-.9,base(-2.05,-.9)-.03,base(-2.05,-.9)+.14,.01,'Galvanised',n=4)
    place(b,'Deutz • Roman gate',0,0)
    x,y,z = q.where(0,-.1,.0)
    lamp('Gate light',xyz(*bank(x,y),z+.42),1.7,.2,'ffb865')


def playground():
    """Slide, swings, a seesaw and a sand pit, with parents on the benches."""
    group('18  •  Playground')
    b = city_parts()
    r = Random(77)
    q = lawn(b,play_u,play_s,.35)
    at = lambda x,y: turf(*(lambda p: (p[0],shoreline(p[0])-p[1]))(q.where(x,y)))-q.origin[2]
    # A tower with a red roof, its slide and a ladder.
    f = Spot(q,-.95,.35,at(-.95,.35),.5)
    for x in (-.17,.17):
        for y in (-.17,.17):
            f.vertical(x,y,-.05,.86,.016,'timber',n=4)
    f.block(0,0,.4,.4,.4,.03,'timber')
    for y in (-.18,.18):
        f.block(0,y,.52,.36,.016,.16,'2d5f92')
    rings(f,[[(-.25,-.25,.82),(.25,-.25,.82),(.25,.25,.82),(-.25,.25,.82)],[(-.02,-.02,1.08),(.02,-.02,1.08),(.02,.02,1.08),(-.02,.02,1.08)]],'c93f30')
    f.strip([[(.2+.85*t,s*.09,.415-.4*t**.8+(.05 if abs(s)>.99 else 0)) for t in (0,.25,.5,.75,.92,1.)] for s in (-1.15,-1.,1.,1.15)],'e4ab3a')
    for i in range(4):
        f.block(-.24-.06*(3-i)/3,0,.08+.1*i,.03,.26,.02,'timber')
    folk(f,.42,0,.29,0,'ground',.25,r=r)
    folk(f,-.02,.03,.415,.2,h=.25,r=r)
    # Swings on a steel frame.
    f = Spot(q,.55,.75,at(.55,.75),.15)
    for x in (-.62,.62):
        for y in (-.24,.24):
            f.tube((x,y,-.04),(x,0,.72),.014,'c93f30',n=4)
    f.tube((-.64,0,.72),(.64,0,.72),.016,'c93f30',n=4)
    for x,s in ((-.3,.03),(.28,-.02)):
        for e in (-.06,.06):
            f.tube((x+e,0,.71),(x+e,s,.2),.005,'Rubber',n=3)
        f.block(x,s,.19,.15,.07,.014,'Rubber')
        folk(f,x,s,.2,pi/2 if s>0 else -pi/2,'sit',.26,r=r)
    folk(f,-.3,-.3,0,pi/2,r=r)
    # Seesaw, spring horse and the rim of the sand pit.
    f = Spot(q,1.35,-.35,at(1.35,-.35),.9)
    f.vertical(0,0,-.03,.12,.03,'Galvanised',n=5)
    f.tube((-.5,0,.07),(.5,0,.19),.022,'2d5f92',n=4)
    for x,z,a in ((-.42,.09,0),(.42,.2,pi)):
        folk(f,x,0,z,a,'ride',.26,r=r)
    for k in range(14):
        a = k*2*pi/14
        x,y = -.12+.62*cos(a),-.62+.46*sin(a)
        Spot(q,x,y,at(x,y),a+pi/2).block(0,0,.03,.27,.07,.1,'timber')
    for x,y,a in ((-.32,-.55,.4),(.05,-.72,2.),(.1,-.42,4.)):
        folk(q,x,y,at(x,y)+.03,a,'ground',.24,r=r)
    rounds(q,[(-.1,-.62,at(-.1,-.62)+.02,.1,.1),(-.1,-.62,at(-.1,-.62)+.11,.03,.03)],'d9b77c',6)
    for x,y,a in ((-1.45,-.75,.7),(1.1,-1.15,1.9)):
        g = Spot(q,x,y,at(x,y),0)
        seat(g,0,0,0,a)
        for e in (-.13,.12):
            folk(g,-e*sin(a),e*cos(a),.114,a+r.uniform(-.2,.2),'sit',r=r)
    for x,y,a,h in ((.95,.3,2.6,.42),(-.35,.05,.6,.26),(-.2,1.35,-1.4,.27),(-1.75,.2,.2,.42)):
        folk(q,x,y,at(x,y),a,h=h,r=r)
    bicycle(q,1.75,-.95,at(1.75,-.95),1.9,'dc6c39',k=.17)
    place(b,'Deutz • playground',0,0)


def beer_garden():
    """Long tables under parasols and bulbs beside the lit arches of the railway."""
    group('18  •  Beer garden')
    b = city_parts()
    r = Random(4)
    u0,u1,s0,s1 = garden
    n = 0
    for i in range(6):
        for j in range(2):
            u,s = u0+.62+1.28*j,s0+1.15+1.86*i+.5*j
            if i==5 and j:
                continue
            q = lawn(b,u,s,pi/2+r.uniform(-.06,.06))
            q.block(0,0,.168,1.02,.25,.018,'c98a45')
            for e in (-.38,.38):
                q.block(e,0,.08,.03,.2,.16,'2f6b58')
            for y in (-.24,.24):
                q.block(0,y,.1,1.02,.1,.016,'c98a45')
                for e in (-.38,.38):
                    q.block(e,y,.045,.03,.08,.09,'2f6b58')
                for x in (-.38,-.13,.13,.38):
                    if r.random()<.62:
                        guest(q,x,y,.108,(pi/2 if y<0 else -pi/2)+r.uniform(-.4,.4),.4,r)
            for x in (-.3,-.05,.22):
                q.vertical(x,.05*(-1)**n,.177,.225,.013,'e9b04a',n=5)
            if (i+j)%2==0:
                parasol(q,0,0,0,.56,.74,('Raspberry','China silk') if n%3 else ('China silk','China silk'))
            n += 1
    # The bar: a timber hut with a striped roof over the hatch.
    q = lawn(b,.55,s1-.3,pi/2+.1)
    q.block(0,0,.27,1.1,.62,.6,'Kiosk timber')
    pts = [(-.4,.316,.24),(.4,.316,.24),(.4,.316,.48),(-.4,.316,.48)]
    q.face(pts[::-1],'Kiosk pane')
    rings(q,[[(x,-.42,.57),(x,0,.78),(x,.52,.53),(x,.52,.56),(x,0,.82),(x,-.42,.6)] for x in (-.64,.64)],'c93f30')
    for x in (-.42,.42):
        q.vertical(x,.52,0,.22,.075,'timber',n=7)
    for x,y,a in ((-.1,.72,-pi/2),(.22,.78,-pi/2+.2)):
        folk(q,x,y,0,a,h=.4,r=r)
    folk(b,1.55,shoreline(1.55)-s0-6.1,turf(1.55,s0+6.1),2.,h=.4,coat='f5efe0',r=r)
    folk(b,1.7,shoreline(1.7)-s0-.5,turf(1.7,s0+.5),1.2,h=.4,r=r)
    folk(b,1.5,shoreline(1.5)-s0-.55,turf(1.5,s0+.55),1.6,h=.4,r=r)
    poles = []
    for u,s in ((u0,s0+.2),(u1-.1,s0+3.4),(u0,s0+6.2),(u1-.1,s0+9.),(u0+.1,s1-1.1)):
        q = lawn(b,u,s)
        q.vertical(0,0,-.05,1.02,.016,'timber',.011,5)
        poles.append(q.where(0,0,1.))
    for a,c in zip(poles,poles[1:]):
        festoon(b,a,c,.12,13)
    place(b,'Deutz • beer garden',0,0)
    for s in (s0+2.6,s0+7.9):
        lamp('Beer garden',xyz(*bank(1.6,shoreline(1.6)-s),1.25),3.6,.3,'ffbe72')


def dance_fountain():
    """The white star of canvas over the dance floor north of the bridge."""
    group('18  •  Star tent')
    b = city_parts()
    q = lawn(b,11.4,4.7,.2)
    q.vertical(0,0,-.1,.03,1.55,'Eifel stone',n=24)
    q.vertical(0,0,.03,.05,1.2,'Domplatte',n=24)
    n,rows = 36,5
    def cloth_(i,j):
        a,t = i*2*pi/n,j/(rows-1)
        wave = cos(6*a)
        far = 1.62+.26*wave
        return (.34+(far-.34)*t)*cos(a),(.34+(far-.34)*t)*sin(a),.74+(.05+.36*wave)*t**1.25-.09*sin(pi*t)
    q.add([cloth_(i,j) for i in range(n) for j in range(rows)],
          [(i*rows+j,i*rows+j+1,(i+1)%n*rows+j+1,(i+1)%n*rows+j) for i in range(n) for j in range(rows-1)],'Tent white')
    for i in range(6):
        a = i*pi/3
        q.tube((2.1*cos(a),2.1*sin(a),-.05),(1.88*cos(a),1.88*sin(a),1.17),.02,'Galvanised',n=5)
        q.tube((2.34*cos(a),2.34*sin(a),-.02),(1.88*cos(a),1.88*sin(a),1.14),.006,'Galvanised',n=3)
        c = a+pi/6
        q.tube((1.7*cos(c),1.7*sin(c),-.02),(1.36*cos(c),1.36*sin(c),.44),.008,'Galvanised',n=3)
    r = Random(9)
    for i in range(7):
        a,w = 2.4*i,r.uniform(.4,1.)
        folk(q,w*cos(a),w*sin(a),.05,a+pi/2,h=.35,r=r)
        folk(q,(w+.1)*cos(a),(w+.1)*sin(a),.05,a-pi/2,h=.35,r=r)
    place(b,'Deutz • star tent',0,0)
    lamp('Star tent',xyz(*bank(11.4,shoreline(11.4)-4.7),.5),4.6,.4,'ffcf94')


def park_life():
    """Who spends the evening on the grass and along the paths."""
    group('18  •  Deutz park life')
    r = Random(1306)
    b = city_parts()
    for u,s,a,n,tone,trim,extra in (
            (-14.6,3.9,.4,4,'c93f30','f5efe0','dog'),(-13.1,5.6,1.7,3,'2d5f92','84a9bd',''),(-9.0,5.3,.9,3,'e4ab3a','f5efe0','bike'),
            (-15.3,8.6,2.3,2,'3f7e6c','f5efe0',''),(-24.6,8.1,.3,3,'d88b98','f5efe0',''),(-31.0,6.9,.2,4,'2d5f92','f5efe0','bike'),
            (-39.0,6.0,1.1,3,'c93f30','e4ab3a',''),(-9.3,11.9,.5,2,'f5efe0','c93f30',''),(-4.6,6.6,1.4,3,'84a9bd','f5efe0','dog'),
            (-20.2,15.4,.8,3,'e4ab3a','c93f30',''),(-26.9,13.2,.1,2,'84a9bd',None,''),(-14.9,16.0,1.9,4,'c93f30','f5efe0',''),
            (-4.9,17.2,.3,3,'3f7e6c','e9dcbd',''),(9.3,8.8,.6,3,'e4ab3a','f5efe0',''),(13.0,8.2,2.,2,'c93f30','f5efe0','')):
        picnic(b,u,s,a,n,tone,trim,r,extra)
    for u,s,a in ((-13.9,7.0,.6),(-22.3,7.3,2.5),(-6.6,10.4,1.1),(-35.6,8.4,.3)):
        lie(lawn(b,u,s,a),0,0,.01,0,r)
    # Children after a ball, a kite flier's friends, two at badminton.
    for u,s,a,h in ((-11.2,4.7,.4,.3),(-10.7,4.2,2.9,.31),(-10.4,5.0,2.2,.28),(-23.0,5.2,.3,.42),(-24.1,5.5,.1,.3),(-6.9,12.5,.5,.42),(-5.9,12.2,3.3,.42),(-37.2,4.9,.2,.3),(-36.6,5.3,2.8,.29)):
        folk(lawn(b,u,s),0,0,0,a,h=h,r=r)
    q = lawn(b,-10.95,4.55)
    bloom(q,.05,.0,.034,.034,'f5efe0')
    # Along the gravel, at its own bearing.
    way = lambda u: atan2((shoreline(u+.1)-trail(u+.1))-(shoreline(u-.1)-trail(u-.1)),.2)
    for u,a,n in ((-38.6,0,2),(-33.2,pi,1),(-27.8,0,2),(-22.6,pi,2),(-20.9,0,1),(-14.4,pi,3),(-10.8,0,2),(-6.2,pi,2),(-2.1,0,2),(1.2,pi,1)):
        q = lawn(b,u,trail(u),way(u)+a)
        for i in range(n):
            folk(q,r.uniform(-.06,.06),.15*(i-(n-1)/2),.0,r.uniform(-.2,.2),h=.28 if i==2 else .42,r=r)
    for u,a,tone,coat in ((-35.4,pi,'c93f30','84a9bd'),(-24.9,0,'2d5f92','f5efe0'),(-24.1,0,'e4ab3a','c93f30'),(-12.7,pi,'35425f','e4ab3a'),(-3.9,0,'3f7e6c','f5efe0')):
        q = lawn(b,u,trail(u)+.14*(1 if a else -1),way(u)+a)
        bicycle(q,0,0,0,0,tone,rider=coat)
    for s,a,n in ((3.4,0,2),(6.4,pi,2),(9.6,0,1),(16.2,pi,2),(19.1,0,2)):
        u = footpath(s)
        q = lawn(b,u,s,heading(u)+pi/2+a)
        for i in range(n):
            folk(q,0,.15*(i-(n-1)/2),0,r.uniform(-.2,.2),r=r)
    # The little round place where the two paths meet.
    q = Spot(b,crossing_u,shoreline(crossing_u)-crossing_s,turf(crossing_u,crossing_s))
    for i in range(18):
        a = i*pi/9
        Spot(q,.62*cos(a),.62*sin(a),0,a+pi/2).block(0,0,.045,.23,.07,.13,'Domplatte')
    for i in range(46):
        a,w = i*2.399,.55*sqrt((i+.5)/46)
        bloom(q,w*cos(a),w*sin(a),.1+.09*(1-w/.55)+r.uniform(0,.03),.058,('c23b57','f0b53c','fbf0df','6d8a35')[min(3,int(w/.55*3.2))])
    for i in range(5):
        a = .5+i*2*pi/5
        g = Spot(q,1.28*cos(a),1.28*sin(a),0)
        seat(g,0,0,0,a+pi)
        for e in ((-.12,.1),(.05,),(-.15,.0,.15),(),(-.1,.08))[i]:
            folk(g,-e*sin(a+pi),e*cos(a+pi),.114,a+pi+r.uniform(-.2,.2),'sit',r=r)
    place(b,'Deutz • life on the grass',0,0)

    b = city_parts()
    for u0,u1,off,tones in ((-31.6,-26.9,-1.05,('c23b57','e98a9c','fbf0df')),(-24.0,-19.3,-1.0,('f0b53c','fbf0df','dc6c39')),
                            (-14.6,-11.2,1.05,('8f6fb5','c9a2d8','fbf0df')),(-7.6,-3.6,-.98,('c23b57','f0b53c','fbf0df'))):
        rose_bed(b,u0,u1,lambda u,off=off: trail(u)+off,tones,r)
    place(b,'Deutz • beds along the path',0,0)
    b = city_parts()
    for u,s in ((-22.9,None),(-15.2,None),(footpath(8.3)+.55,8.3),(-6.0,None)):
        q = lawn(b,u,trail(u)-.72 if s is None else s)
        mast(q,0,0,-.02)
        if s or u==-6.:
            x,y,z = q.where(0,0,.93)
            lamp('Park light',xyz(*bank(x,y),z),3.4,.16,'ffc27a')
    place(b,'Deutz • park lights',0,0)


cathedral()
banks()
hohenzollern()
train()
approaches()
city()
inner_city()
ville()
great_st_martin()
fish_market()
ludwig()
equestrian()
river_boats()
terrace()
trees()
promenades()
gardens()
near_trees()
on_the_steps()
kiosk()
on_the_terrace()
landing_stage()
on_the_river()
roman_gate()
playground()
beer_garden()
dance_fountain()
park_life()
