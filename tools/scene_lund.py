"""Lund. A cobbled lane climbs past hollyhocks to Domkyrkan and Lundagård.

The west front of the cathedral faces us and its choir lies in the east, 23.5 degrees left of
the view, so the camera looks east-south-east, about 114 degrees. North is on the left: Lundagård
with Kungshuset, the university and AF-borgen, then Allhelgonakyrkan, the hospital and the brick
campus of LTH, MAX IV and ESS out in the fields. South is on the right: Liberiet, the market hall
on Mårtenstorget, Stadshallen. Dalbyvägen runs out to Linero, the plain with its white churches
and Romeleåsen. The evening sun stands on the right.

Camera and architecture use the same miniature metres in both orientations.
"""
from math import ceil, hypot, radians, tan
from random import Random
from city_districts import District
from civic import lathe, rings
from hillside import aim_camera, foliage, key, moments

angle = 11.2
sight = radians(angle)
distance = focus*1.065
# The short dashboard needs a sliver of landscape between the finials and the time.
aim_camera(xyz(0, -distance*cos(sight), 3.45+distance*sin(sight)), angle, 480)
import backdrop as bd  # reads the camera above


def masonry(name, light, dark, course, *, brick=False):
    m = surface(name, light, .8, texture=(dark,(3.7,3.7,6.3),.007))
    city_bond(m, not brick)
    bond = next(node for node in m.node_tree.nodes if node.type == 'TEX_BRICK')
    for slot, size in [('Brick Width',course*2.36), ('Row Height',course),
                       ('Mortar Size',course*(.043 if brick else .024))]:
        bond.inputs[slot].default_value = size
    return m


masonry('Höör sandstone', 'e0d6c8', '988e83', .113)
masonry('Sockel', 'bfb6a8', '847d76', .14)
masonry('Lund brick', 'cc6441', '98412f', .063, brick=True)
surface('Cut stone', 'f0dfc9', .7, texture=('c0ac9a',(5,5,7),.006))
surface('Drip course', 'b6a59a', .8, texture=('766562',(6,5,8),.007))
surface('Belfry', '302431', .78)
surface('Window recess', '523c37', .76)
surface('Old glass', '735442', .26, .37, ('292337',(7,5,7),.001), .78)
surface('Portal', '5d5342', .52, .42, ('29342e',(4,6,12),.006))
surface('Rolled lead', '9298a5', .38, .48, ('53566a',(8,8,6),.006))
surface('Roof seam', 'a0a6af', .39, .56)
surface('Weather vane', 'ffca57', .31, .69, glow=.26)
surface('Gneiss flags', 'c6b6a5', .78, texture=('96877d',(4.2,4.8,5.6),.016))


def local(x, d, angle, u, v):
    return x+u*cos(angle)-v*sin(angle), d+u*sin(angle)+v*cos(angle)


def face(b, corners, tone):
    b.add(corners, [tuple(range(len(corners)))], tone)


class Wall:
    """An elevation of a building. Positive relief goes out into the street."""
    def __init__(self, b, x, y, angle=0):
        self.b = b
        self.o = Vector((x, y, 0))
        self.across = Vector((cos(angle), sin(angle), 0))
        self.out = Vector((sin(angle), -cos(angle), 0))

    def p(self, x, z, relief=0):
        return self.o + self.across*x + self.out*relief + up*z

    def panel(self, outline, front, tone, back=None):
        vs = [self.p(x,z,front) for x,z in outline]
        if back is None:
            face(self.b, vs, tone)
            return
        n = len(vs)
        vs.extend(self.p(x,z,back) for x,z in outline)
        fs = [tuple(range(n)), tuple(reversed(range(n,2*n)))]
        fs.extend((i, i+n, (i+1)%n+n, (i+1)%n) for i in range(n))
        self.b.add(vs, fs, tone)

    def band(self, x, z, w, h, front, tone, back=None):
        self.panel([(x-w/2,z), (x+w/2,z), (x+w/2,z+h), (x-w/2,z+h)], front, tone, back)

    def line(self, a, b, radius, tone, n=5):
        self.b.tube(self.p(*a), self.p(*b), radius, tone, n=n)

    def arc(self, x, z, r, thickness, front, tone, back=None, segments=10, flat=None):
        # Ring of voussoirs or full spandrel above the opening. The intrados
        # sweeps back into the recess so it reads from either side of a tower.
        last = None
        for i in range(segments+1):
            a = pi*(1-i/segments)
            u, v = cos(a), sin(a)
            edge = self.p(x+r*u, z+r*v, front)
            rim = self.p(x+r*u, flat, front) if flat is not None else self.p(
                x+(r+thickness)*u, z+(r+thickness)*v, front)
            inside = self.p(x+r*u, z+r*v, back) if back is not None else None
            if last:
                face(self.b, [last[0], edge, rim, last[1]], tone)
                if back is not None:
                    face(self.b, [last[2], inside, edge, last[0]], tone)
            last = edge, rim, inside

    def arch(self, x, z, r, h, front, tone, segments=10):
        spring = z+h-r
        self.band(x, z, 2*r, h-r, front, tone)
        self.panel([(x+r*cos(pi*i/segments),spring+r*sin(pi*i/segments))
                    for i in range(segments+1)], front, tone)


def arcade(f, x, z, length, count, depth=.045):
    """Lombard cornice linking the west towers to the aisles."""
    step = length/count
    start = x-length/2
    for j in range(count):
        c = start+step*(j+.5)
        f.arc(c, z, .405*step, .095*step, depth, 'Cut stone', depth-.024, 6)
        f.band(c-step/2, z-.38*step, .19*step, .4*step, depth, 'Cut stone', depth-.028)
    f.band(x, z+.43*step, length, .042, depth+.015, 'Drip course', depth-.038)


def church_window(f, x, z, w, h, front=.007, door=False, simple=False):
    r = w/2
    spring = z+h-r
    f.arch(x, z, r, h, front, 'Window recess')
    f.arc(x, spring, r, .072*w, front+.043, 'Cut stone', front)
    f.arc(x, spring, .814*r, .116*r, front+.018, 'Drip course', front, 8)
    for side in (-1,1):
        u = x+side*(r+.036*w)
        f.band(u, z, .072*w, h-r, front+.043, 'Cut stone', front-.018)
        if not simple:
            f.band(u, spring-.041, .15*w, .058, front+.065, 'Cut stone', front)
    if not door:
        f.arch(x, z+.039, .755*r, h-.039-.245*r, front+.004, 'Old glass')
        f.band(x, z-.052, w*1.21, .067, front+.062, 'Cut stone', front-.026)
        f.band(x, z, .035*w, h-.297*r, front+.012, 'iron')
        for row in (.34,.68):
            f.band(x, z+row*(h-r), w*.747, .032*w, front+.012, 'iron')
        return

    # Two leaves, each with twelve raised bronze reliefs. The tympanum
    # sits beneath receding archivolts, above the level lintel.
    f.arch(x, spring-.054, .731*r, .054+.731*r, front+.011, 'Drip course')
    f.band(x, spring-.066, 1.59*r, .077, front+.039, 'Cut stone', front)
    f.band(x, z, 1.48*r, h-r-.066, front+.013, 'Portal')
    for sign in (-1,1):
        for layer in range(2):
            u = x+sign*r*(.856+layer*.114)
            f.line((u,z,front+.043), (u,spring,front+.043), .049*w, 'Cut stone', 7)
            f.band(u,spring-.07,.126*w,.075,front+.118,'Cut stone',front)
        for i in range(3):
            for j in range(4):
                u = x+sign*r*(i+.5)*.24
                f.band(u, z+(j+.16)*(h-r-.07)/4, .189*r, (h-r-.09)*.189,
                       front+.026, 'bronze', front+.012)
        f.band(x+sign*.062, z+.329*(h-r), .023, .18, front+.045, 'Weather vane')
    f.arc(x, spring, 1.18*r, .096*r, front+.064, 'Cut stone', front, 16)


def belfry(f, level):
    base = 4.04 + .966*level
    top = base+.901
    spring = base+.483
    # An open tunnel on each side of the pier, with the two smaller
    # arches on the upper galleries carried by a slender shaft.
    for x in (-.369,.369):
        f.arc(x, spring, .307, 0, 0, 'Höör sandstone', -.138, 12, top)
        f.arc(x, spring, .309, .059, .034, 'Cut stone', 0, 12)
        if level:
            for side in (-1,1):
                u = x+side*.142
                f.arc(u, spring-.044, .124, .043, -.018, 'Cut stone', -.101, 7)
            f.line((x,base,-.062), (x,spring,-.062), .028, 'Cut stone', 7)
            for z in (base+.014,spring-.113):
                f.band(x,z,.102,.069,.004,'Cut stone',-.118)
        else:
            f.band(x,base+.047,.598,.053,-.026,'Cut stone',-.159)
    f.band(0,base,.124,.901,0,'Höör sandstone',-.158)
    for x in (-.738,0,.738):
        f.band(x, spring-.055, .18, .068, .051, 'Cut stone', -.136)
        f.band(x, base, .16, .053, .041, 'Cut stone', -.14)


def tent_roof(b):
    eaves, apex, r = 6.97, 9.23, .921
    tip = (0,0,apex)
    for i in range(4):
        f = Wall(b, 0, 0, i*pi/2)
        def lead(u, v, h=0):
            return f.p(u*(1-v)*r, eaves+(apex-eaves)*v+h, r*(1-v))
        face(b, [lead(-1,0), lead(1,0), tip], 'Rolled lead')
        b.tube(lead(-1,0), tip, .018, 'Roof seam', n=6)
        for a in range(1,8):
            u = a/4-1
            b.tube(lead(u,0), lead(u,.957), .0076, 'Roof seam', .004, 4)
        for row in range(1,10):
            v = row/10
            face(b, [lead(-1,v,.008), lead(1,v,.008),
                     lead(1,v+.007,.008), lead(-1,v+.007,.008)], 'Roof seam')
        f.line((-r,eaves,r),(r,eaves,r),.024,'Rolled lead')
    b.vertical(0,0,apex-.104,apex+.024,.061,'Rolled lead',.024,8)
    b.vertical(0,0,apex,apex+.285,.018,'bronze',.009,7)
    for z, size in [(apex+.064,.038),(apex+.208,.053)]:
        b.vertical(0,0,z-size,z,.009,'Weather vane',size,8)
        b.vertical(0,0,z,z+size,size,'Weather vane',.009,8)


def tower(x):
    b = city_parts()
    for base, top, w, mat in [(0, .259, 1.81,'Sockel'), (.246, 1.88, 1.646,'Höör sandstone'),
                              (1.88, 4.04, 1.626,'Höör sandstone'), (4, 6.933, 1.04,'Belfry')]:
        b.block(0,0,(base+top)/2,w,w,top-base,mat)
    for z, width, height in [(.327,1.695,.078), (1.95,1.73,.084), (3.392,1.698,.064),
                             (4.003,1.731,.078), (4.962,1.709,.099), (5.928,1.709,.099),
                             (6.884,1.747,.119), (6.961,1.829,.059)]:
        b.block(0, 0, z, width, width, height, 'Cut stone')
        b.block(0, 0, z-height*.65, width-.036, width-.036, .036, 'Drip course')
    for i in (-1,1):
        for j in (-1,1):
            b.block(i*.744,j*.744,3.548,.136,.136,6.602,'Höör sandstone')
    for k in range(4):
        rot = k*pi/2
        f = Wall(b,.813*sin(rot),-.813*cos(rot),rot)
        if k != 2:
            arcade(f,0,1.718,1.554,8)
            church_window(f,0,2.134,.669,1.126,.008)
            f.band(0,.569,.118,.37,.016,'Window recess')
            for u in (-.45,0,.45):
                for r, y, m in [(.146,.016,'Cut stone'),(.085,.022,'Belfry')]:
                    f.panel([(u-r,3.71),(u,3.71-r),(u+r,3.71),(u,3.71+r)],y,m)
        for level in range(3):
            belfry(f, level)
        for j in range(9):
            f.band((j-4)*.182, 6.719, .094, .113, .061, 'Cut stone', -.024)
    tent_roof(b)
    return b.draw('Domkyrkan • bell tower', *local(west_x,west_d,church_rot,x,0),
                  cathedral_floor, church_rot)


def saddle(b, x, y, angle, a, eave, peak, length, material='Rolled lead', ribs=0):
    """Gable roof with seams running from the ridge to each eave."""
    f = Wall(b,x,y,angle)
    f.line((0,peak,length/2), (0,peak,-length/2), .025, 'Roof seam')
    for side in (-1,1):
        corners = [f.p(0,peak,v) for v in (length/2,-length/2)]
        corners += [f.p(side*a,eave,v) for v in (-length/2,length/2)]
        face(b, corners if side < 0 else corners[::-1], material)
        for j in range(ribs):
            v = ((j+.5)/ribs-.5)*length
            f.line((0,peak,v),(side*a,eave,v),.009,'Roof seam',4)


west_x, west_d, church_rot = 1.04, 1.1, radians(23.5)
cathedral_floor = .157


def west_front(b):
    f = Wall(b,0,-.694)
    f.band(0,0,2.286,4.066,0,'Höör sandstone',-1.345)
    f.panel([(-1.168,4.044),(1.168,4.044),(0,5.23)],.042,'Höör sandstone',-.174)
    for side in (-1,1):
        f.line((0,5.253,.067), (side*1.185,4.055,.067), .058,'Cut stone',6)
    church_window(f,0,.004,1.238,1.592,.021,True)
    for x in (-.618,0,.618):
        church_window(f,x,2.14,.448,1.132,.012)
    for j in range(-2,3):
        church_window(f,j*.407,3.535,.269,.379,.014,simple=True)
    church_window(f,0,4.247,.264,.45,.057,simple=True)
    arcade(f,0,1.72,2.235,11)
    for z in (1.919,3.362,4.016):
        f.band(0,z,2.334,.067,.079,'Cut stone',-.03)
    for j in range(5):
        b.block(0,-.731-(j+.5)*.125,-.0165*(j+1),2.716+.18*j,.129,.033*(j+1),'Gneiss flags')


def nave(b):
    # A tall clerestory, eight bays on each side and lower single-slope aisle roofs.
    b.block(0,5.835,2.013,2.195,11.67,4.026,'Höör sandstone')
    saddle(b,0,5.561,0,1.15,4.027,5.177,12.38,ribs=61)
    start, stop = .745, 8.46
    length, mid = stop-start, (stop+start)/2
    for side in (-1,1):
        x = 2.418*side
        b.block(1.729*side,mid,.956,1.384,length,1.912,'Höör sandstone')
        aisle = Wall(b,x,mid,side*pi/2)
        upper = Wall(b,1.097*side,mid,side*pi/2)
        for wall,z in [(aisle,1.705),(upper,3.842)]:
            arcade(wall,0,z,length,32)
        lip = [aisle.p(u,z,v) for u,z,v in ((-length/2,1.95,.078),
                 (length/2,1.95,.078),(length/2,2.72,-1.345),(-length/2,2.72,-1.345))]
        face(b,lip,'Rolled lead')
        for j in range(41):
            u = length*(j/40-.5)
            aisle.line((u,1.958,.078),(u,2.728,-1.345),.009,'Roof seam',4)
        for j in range(8):
            u = (j-3.5)*length*side/8
            if j == 5:
                church_window(aisle,u,.01,.652,1.442,.04,True)
            else:
                church_window(aisle,u,.502,.389,1.001,.021,simple=True)
            church_window(upper,u,2.824,.352,.874,.023,simple=True)
            for f, z, h in [(aisle,0,1.74),(upper,2.699,1.18)]:
                f.band(u-.5*length*side/8,z,.088,h,.057,'Cut stone',-.015)


def transept(b):
    b.block(0,9.778,2.008,6.278,2.95,4.016,'Höör sandstone')
    saddle(b,0,9.778,pi/2,1.534,4.03,5.191,6.363,ribs=29)
    for side in (-1,1):
        f = Wall(b,3.139*side,9.778,side*pi/2)
        f.panel([(-1.476,4.013),(1.476,4.013),(0,5.161)],0,'Höör sandstone',-.075)
        for sign in (-1,1):
            f.line((0,5.234,.018),(sign*1.523,4.052,.018),.063,'Cut stone')
        for j in (-1,0,1):
            church_window(f,j*.793,1.173,.478,1.64)
        for j in range(-3,4):
            church_window(f,j*.365,3.082,.242,.691,simple=True)
        for z in (.351,1.016,2.894,3.989):
            f.band(0,z,3.049,.072,.084,'Cut stone',-.086)
    # The east end terminates in a round choir and a gallery of narrow windows.
    b.block(0,12.1,1.842,2.112,2.02,3.684,'Höör sandstone')
    saddle(b,0,12.1,0,1.103,3.699,4.962,2.132,ribs=12)
    b.vertical(0,13.06,0,3.2,1.03,'Höör sandstone',n=24)
    b.vertical(0,13.06,3.2,4.134,1.11,'Rolled lead',.03,24)
    for j in range(-5,6):
        a = pi+j*pi/12
        f = Wall(b,1.027*sin(a),13.06-1.027*cos(a),a)
        church_window(f,0,2.502,.146,.503,.008,simple=True)
        if j%2 == 0:
            church_window(f,0,.911,.299,1.236,.012,simple=True)


def cathedral():
    group('09  •  Lunds domkyrka')
    for x in (-1.92,1.92):
        tower(x)
    b = city_parts()
    west_front(b)
    nave(b)
    transept(b)
    b.block(0,.05,-.079,5.794,1.921,.158,'Sockel')
    b.block(0,5,-.079,4.898,9.1,.158,'Sockel')
    b.block(0,9.838,-.079,6.392,3.284,.158,'Sockel')
    b.block(0,12.14,-.079,2.234,2.117,.158,'Sockel')
    b.vertical(0,13.06,-.157,0,1.095,'Sockel',n=24)
    b.draw('Domkyrkan • nave and chancel', west_x, west_d, cathedral_floor, church_rot)
    for u in (-1.92,1.92):
        lamp('Cathedral wash', xyz(*local(west_x,west_d,church_rot,u,-2.11),.398),
             31, .89, 'ffc483', xyz(*local(west_x,west_d,church_rot,u,-.811),3.881))
        # Lights at the upper gallery switch on as the sunlight falls away.
        wash = lamp('Gallery light', xyz(*local(west_x,west_d,church_rot,u-.214,-3.638),4.463),
                    42, 1.633, 'ffd09a', xyz(*local(west_x,west_d,church_rot,u,-.728),6.029))
        for frame, phase in moments:
            level = {'night':1.,'dawn':.354,'day':0.,'evening':.094,'dusk':.78}[phase]
            key(wash.data,'energy',42*level,frame)
    lamp('In the porch', xyz(*local(west_x,west_d,church_rot,0,-1.19),1.26),
         4.2, .39, 'ffbb79')


def clump(b, x, d, z, r, height, tone, sides=7):
    """Small irregular stand of trees on the edge of a field."""
    vs = [(x,d,z+height)]
    for scale, t in ((.72,.834),(1.,.479),(.785,.069)):
        for i in range(sides):
            a = (i+t*.71)*2*pi/sides
            w = r*scale*(1+.113*sin(a*5+x))
            vs.append((x+w*cos(a), d+w*sin(a), z+height*(t+.057*cos(4*a+d))))
    fs = []
    for i in range(sides):
        a, c = i+1,(i+1)%sides+1
        fs.extend([(0,a,c), (c,a,a+sides,c+sides),
                   (c+sides,a+sides,a+2*sides,c+2*sides)])
    b.add(vs,fs,tone)


# The park and the square lie north of the cathedral, on our left.
UNIVERSITET = -14.6, 4.8, radians(8.5)


surface('University white', 'fff3d9', .65, texture=('e2cbaa',(4,5,3),.006))
surface('Swedish blue', '0066ab', .44)
surface('Swedish gold', 'ffc417', .44)
surface('Garden pool', '6c999a', .18, .39, ('335c64',(4,19,9),.022))
surface('Fountain spray', 'addde4', .23, .39, glow=.31)
surface('Garden paths', 'e8cba6', .86, texture=('baa080',(9,11,7),.009))
surface('Garden lawn', 'a9b646', .92, texture=('506321',(2.1,2.6,1),.016))


def light_window(f, x, z, w, h, glass, frame, y=0, sash=None, casing=True):
    bar = sash or frame
    t = w*.076
    f.band(x,z-t,w+2*t,h+2*t,y+.008,'reveal')
    f.band(x,z,w,h,y+.012,glass)
    f.band(x,z,w*.049,h,y+.028,bar)
    f.band(x,z+h*.537,w,t*.619,y+.029,bar)
    if casing:
        for sign in (-1,1):
            f.band(x+sign*(w+t)*.5,z,t,h,y+.044,frame,y+.006)
        f.band(x,z+h,w+t*2.401,t,y+.046,frame,y-.009)
        f.band(x,z-.997*t,w+t*3.1,t,y+.057,frame,y-.009)


def pediment(f, x, z, w, rise, relief, stone='University white'):
    f.panel([(x-w/2,z),(x+w/2,z),(x,z+rise)],relief,stone,relief-.227)
    f.band(x,z-.081,w+.044,.081,relief+.062,stone,relief-.106)
    f.band(x,z-.169,w-.044,.085,relief+.018,'Cut stone',relief-.086)
    for side in (-1,1):
        f.line((x,z+rise+.01,relief+.044),(x+side*w/2,z,relief+.044),.048,stone,6)
        f.line((x,z+rise-.071,relief+.009),(x+side*(w/2-.18),z,relief+.009),
               .019,'Drip course',5)
    for i in range(19):
        f.band(x+(.5-(i+.5)/19)*w,z-.152,.047,.072,relief+.059,stone,relief-.032)


def university_sphinx(b, x, y, z):
    for base, w, h, m in [(0,.504,.067,'University white'),(.067,.421,.39,'Cut stone'),
                          (.457,.532,.069,'University white')]:
        b.block(x,y,z+base+h*.5,w,w,h,m)
    b.block(x,y,z+.571,.259,.432,.096,'Cut stone')
    b.tube((x,y+.154,z+.669),(x,y-.106,z+.727),.096,'Cut stone',.081,7)
    b.vertical(x,y-.138,z+.656,z+.891,.076,'University white',.059,7)
    b.vertical(x,y-.144,z+.831,z+.933,.068,'University white',.044,7)
    for side in (-1,1):
        u = side*.073+x
        b.tube((u,y-.111,z+.691),(u,y-.239,z+.629),.032,'Cut stone',n=5)
        wing = Wall(b,u,y,side*pi/2)
        wing.panel([(-.122,.679+z),(.05,.65+z),(.27,.959+z),(.056,.908+z)],
                   .032,'Cut stone',-.028)


def university():
    group('10  •  Universitetshuset')
    x, d, rot = UNIVERSITET
    white = 'University white'
    b = city_parts()
    b.block(0,1.351,1.482,10.112,2.702,2.98,white)
    b.block(0,1.347,2.989,10.26,2.77,.107,'Cut stone')
    saddle(b,0,1.365,pi/2,1.4,3.024,3.408,10.138,'zinc',29)
    for u in (-4.243,0,4.243):
        central = u == 0
        width, front = (3.644,.34) if central else (1.779,.34)
        b.block(u,1.147,1.542,width,2.967,3.088,white)
        pediment(Wall(b,0,0),u,3.273 if central else 3.219,width+.242,
                 .592 if central else .391,.849 if central else front+.169)
        if central:
            b.block(0,1.204,2.996,3.823,3.96,.171,white)
            saddle(b,0,.967,0,1.879,3.248,3.852,3.473,'zinc',9)
        for side in (-1,1):
            v = u+side*(width*.5-.088)
            b.block(v,-front,1.573,.176,.158,2.874,'Cut stone')
            for z in (.206,1.175,2.938):
                b.block(v,-front,z,.263,.239,.099,white)
            if central:
                university_sphinx(b,side*1.671,-.373,3.205)
        f = Wall(b,0,-front)
        for z in (.169,1.142,2.972):
            f.band(u,z,width+.104,.096,.118,'Cut stone',-.149)
        for j in (-1,0,1):
            c = u+j*(.843 if central else .456)
            if central:
                light_window(f,c,.247,.436,.794,'Portal','Cut stone',.085,white)
            else:
                light_window(f,c,.319,.263,.676,'smoke','Cut stone')
            light_window(f,c,1.548,.39 if central else .287,1.092,
                         'honey' if j or central else 'smoke',white,.058,'reveal')
    for side in (-1,1):
        f = Wall(b,0,0)
        for i in range(3):
            u = (i*.45+2.137)*side
            for j in range(2):
                light_window(f,u,.341+1.156*j,.287,.668+.414*j,
                             'honey' if (i+j)%3==0 else 'smoke','Cut stone',.006,'bronze')
        f.band(side*2.588,1.182,1.559,.087,.103,'Cut stone',-.014)
        g = Wall(b,side*5.134,1.235,side*pi/2)
        for i in range(-2,3):
            for j in range(2):
                light_window(g,i*.536,.336+j*1.173,.311,.669+j*.447,'smoke','Cut stone')
    # Tall fluted columns stand on a projecting portico over the doors.
    b.block(0,-.509,.663,3.196,.637,.988,'Cut stone')
    f = Wall(b,0,-.829)
    for i in (-1,0,1):
        light_window(f,i*.837,.239,.477,.821,'Portal','Cut stone',.038,'bronze')
    for i in range(4):
        u, v = (i-1.5)*.834, -.632
        b.vertical(u,v,1.216,2.912,.113,white,.087,12)
        for z,r,h in [(1.211,.161,.081),(1.288,.125,.066),
                      (2.761,.119,.057),(2.815,.15,.073),(2.887,.166,.056)]:
            b.vertical(u,v,z,z+h,r,'Cut stone',n=12)
    for i in range(6):
        b.block(0,-.827-i*.095,.0215*(6-i),3.487+.092*i,.126,.043*(6-i),'Gneiss flags')
    b.draw('Universitetshuset • portico and sphinxes',x,d,0,rot)
    for side in (-1,1):
        lamp('Light on the colonnade',xyz(*local(x,d,rot,.863*side,-1.517),.514),
             8.4,.715,'ffcf93',xyz(*local(x,d,rot,side*.87,-.35),2.242))

    # Reflecting pool, bronze bowls and five little parabolae of water.
    b = city_parts()
    b.vertical(0,0,0,.112,1.152,'Cut stone',n=40)
    b.vertical(0,0,.104,.119,1.017,'Garden pool',n=40)
    b.vertical(0,0,.117,.241,.278,'Portal',.23,12)
    b.vertical(0,0,.231,.332,.238,'Portal',.397,16)
    b.vertical(0,0,.332,.623,.14,'Portal',.079,12)
    b.vertical(0,0,.607,.68,.112,'Portal',.229,16)
    b.vertical(0,0,.654,.841,.063,'Portal',.022,12)
    for i in range(5):
        a = i*2*pi/5
        for j in range(9):
            def fountain(t):
                return .894*t*cos(a),.894*t*sin(a),.834+.64*t-1.354*t*t
            b.tube(fountain(j/9),fountain((j+1)/9),.008,'Fountain spray',n=4)
    b.draw('Lundagård • fountain',*local(x,d,rot,0,-3.448),0,rot)
    # The hoist occupies exactly five of the sixteen units before the cross.
    px, pd = local(x,d,rot,4.9,-2.2)
    rod(xyz(px,pd,0), xyz(px,pd,5.288), .022, white, .013, 8)
    ball(xyz(px,pd,5.322),(.037,)*3,'Weather vane')
    def silk(i,j):
        u, v = i/16, j/10
        wave = sin(u*9.76+v*.97)*(.31+u*.69)
        return xyz(px+.959*u,pd+.165*u*wave,5.198-.626*(1-v)-u*(.23+wave*.08))
    flag = grid_mesh('Lundagård • Svenska flaggan',16,10,silk,['Swedish blue','Swedish gold'])
    flag['breeze'] = 1.
    for panel in flag.data.polygons:
        i, j = divmod(panel.index,10)
        panel.material_index = int(5 <= i < 7 or 4 <= j < 6)
    garden = city_parts()
    garden.block(0,-3.612,.007,10.33,5.788,.012,'Garden paths')
    for side in (-1,1):
        garden.block(side*3.383,-3.811,.02,3.105,4.769,.026,'Garden lawn')
    garden.draw('Ground cover • Lundagård',x,d,0,rot)
    # Lawn and gravel under the limes between Kungshuset and the north aisle.
    park = city_parts()
    face(park,[(u,v,.02) for u,v in ((-5.5,1.35),(-2.55,1.75),(-4.8,7.),(-5.7,6.8))],'Garden paths')
    for corners in (((-5.35,1.55),(-3.5,1.8),(-4.5,4.1),(-5.4,3.9)),((-5.42,4.4),(-4.55,4.6),(-5.,6.7),(-5.6,6.5))):
        face(park,[(u,v,.032) for u,v in corners],'Garden lawn')
    park.draw('Ground cover • Lundagård',0,0,0)


def kings_house(x,d,rot):
    # The stepped brick ends of Kungshuset, seen over the lime trees.
    b = city_parts()
    lathe(b,1.12,-.95,[(0,.64),(3.62,.64)],'Lund brick',20)
    lathe(b,1.12,-.95,[(3.56,.71),(3.7,.71),(3.78,.66),(4.72,.03)],'Patina',20)
    for z in (.92,1.85,2.78):
        lathe(b,1.12,-.95,[(z,.67),(z+.06,.67)],'Cut stone',20)
    for i,a in enumerate((.35,pi/2,2.79)):
        f = Wall(b,1.12+.62*sin(a),-.95-.62*cos(a),a)
        for j in range(3):
            light_window(f,0,.42+j*.93+.14*i,.2,.46,'honey' if (i+j)%3 == 0 else 'smoke','Cut stone',.03,casing=False)
    b.block(0,0,1.475,2.061,4.354,2.951,'Lund brick')
    saddle(b,0,0,0,1.039,2.932,4.322,4.356,'redtile',14)
    for side in (-1,1):
        f = Wall(b,0,2.174*side,(1+side)*pi/2)
        for j in range(6):
            w = 2.184-.352*j
            f.band(0,2.898+.241*j,w,.278,.091,'Lund brick',-.053)
            f.band(0,3.159+.241*j,w+.045,.078,.126,'Cut stone',-.065)
        for j in range(3):
            for i in (-1,0,1):
                light_window(f,i*.562,.239+j*.926,.269,.533,'smoke','joinery',.018)
            f.band(0,.891+j*.926,2.085,.055,.061,'Cut stone',-.021)
        g = Wall(b,side*1.031,0,side*pi/2)
        for i in range(-3,4):
            for j in range(3):
                light_window(g,i*.587,.239+j*.926,.317,.53,
                             'honey' if (i+j)%4==1 else 'smoke','Cut stone',.032,casing=False)
    b.draw('Kungshuset • crow steps',x,d,0,rot)
    lamp('Wash on Kungshuset',xyz(*local(x,d,rot,2.7,-1.7),.6),9.,.7,'ffbe78',xyz(*local(x,d,rot,1.1,-.4),2.6))


surface('Mortar bed', '847367', .85, texture=('554e4d',(9,9,7),.01))
for i, tone in enumerate(('d2b9a2','b89986','ac9481','8f8682','aa988b','927d70','b2a49b')):
    surface('Granite '+str(i),tone,.76,texture=('74685f',(21,21,21),.005))
for name, light, shade in [('Yellow limewash','ffc855','d88423'), ('Arpeggio pink','efa48b','c86b63'),
                           ('Pale straw','ffdf9e','ebb05e'), ('Lime white','ffefdb','dfc5a8'),
                           ('Celadon','a5b68a','6d8e7b'), ('Falun red','b63b24','7c241f')]:
    surface(name,light,.74,texture=(shade,(2.64,2.84,4.8),.011))

roof_tiles = ('Höganäs','Pan red','Autumn red','Old pantile')
for name, tone, shade in zip(roof_tiles, ('db7644','bf5533','cd633d','b85b3b'),
                              ('b44122','9a3526','ad3b1b','893927')):
    surface(name,tone,.64,texture=(shade,(5.64,4.63,4.9),.009))


def lane(t):
    return 2.036*sin((t-26)*.193)-.34*sin((t+.14)*.387)


def half_width(t):
    return .763+.0247*t


def pavement(t):
    return .337+.0087*t


def doorstep(t, side):
    return lane(t)+side*(half_width(t)+pavement(t)+.23+.009*t), -t


def paving():
    group('11  •  Cobblestones and footways')
    b, r = city_parts(), Random(622)
    t = 4.17
    row = 0
    while t < 81:
        next_t = t+.138+.00204*t
        span = 2*half_width(t)
        n = round(span/(.187+.0028*t))

        def stone(u, v, z):
            depth = t+(next_t-t)*(v+.247*sin(pi*u))
            return lane(depth)+(u*2-1)*half_width(depth), -depth, z

        face(b,[stone(u,v,.014) for u,v in [(0,0),(0,1.27),(1,1.27),(1,0)]],'Mortar bed')
        for i in range(n+row%2):
            u = max(0.,(i-.5*(row%2))/n)+.023/n
            v = min(1.,(i+1-.5*(row%2))/n)-.023/n
            a, q = .089/n,.124
            outline = ((u+a,.972),(v-a,.972),(v,.974-q),(v,.03+q),
                       (v-a,.03),(u+a,.03),(u,.03+q),(u,.974-q))
            z = r.uniform(.026,.033)
            top = [stone(x,y,z) for x,y in outline]
            face(b,top,'Granite '+str(r.choice([1,2,3,4,4,4,5,6])))
            # Bevels are small enough to retain on the continuous road chart.
            for k in (0,2,4,6):
                du, dv = ((0,.022),(.016/n,0),(0,-.022),(-.016/n,0))[k//2]
                c, d = outline[k],outline[k+1]
                face(b,[top[k+1],top[k],stone(c[0]+du,c[1]+dv,.013),
                        stone(d[0]+du,d[1]+dv,.013)],'Granite 2')
        t = next_t
        row += 1

    for side in (-1,1):
        t = 4.23
        while t < 81:
            end = t+(.31+.004*t)*r.uniform(.76,1.19)
            def point(a, q, z):
                return (lane(a)+side*(half_width(a)+pavement(a)*q),-a,z)
            for u,v,h in [(-.04,.271,.072),(.302,1.91,.064)]:
                corners = [point(depth,x,h) for depth,x in
                           [(t,u),(end-.011,u),(end-.011,v),(t,v)]]
                face(b,corners if side>0 else corners[::-1],
                     'Granite '+str(r.choice((0,0,1,2,6))))
                face(b,[corners[0],corners[1],point(end-.011,u,.007),point(t,u,.007)],
                     'Granite 4')
            t = end
    b.draw('Ground cover • Lund granite setts',0,0,0)


def pan_roof(b, w, depth, eave, rise, scale, r, lead=False):
    a, lip = w/2+.047*scale, .096*scale
    rows = max(4,round(rise/(.124*scale)))
    n = max(9,round(w/(.157*scale)))
    tone = 'slate' if lead else r.choice(roof_tiles)
    b.tube((-a,depth/2,eave+rise),(a,depth/2,eave+rise),.059*scale,tone,n=7)
    for side in (-1,1):
        def p(u, v, dh=0):
            return (a*(2*u-1), depth/2+side*(depth/2+lip)*(1-v), eave+v*rise+dh*scale)
        verts = [p(0,0),p(1,0),p(1,1),p(0,1)]
        face(b,verts if side<0 else verts[::-1],tone)
        # Each course laps over the row below. The rounded vertical ribs
        # catch the sunset along the bend, including at the open roof edges.
        for j in range(rows if not lead else 0):
            v, top = j/rows,(j+1)/rows
            for k in range(n):
                start, end = k/n,(k+1)/n
                vs = [p(start,v,.021),p(end,v,.021),p(end,top,.003),p(start,top,.003)]
                face(b,vs if side<0 else vs[::-1],tone if r.random()<.75 else r.choice(roof_tiles))
            face(b,[p(0,v),p(1,v),p(1,v,.021),p(0,v,.021)],tone)
        ribs = n if not lead else max(3,n//3)
        for j in range(ribs+1):
            u = j/ribs
            b.add([p(u+offset/ribs,v,h) for v in (0,1)
                   for offset,h in ((-.146,.004),(0,.037),(.146,.004))],
                  [(0,1,4,3),(1,2,5,4)] if side<0 else [(3,4,1,0),(4,5,2,1)],tone)
        end = side*(depth/2+lip)+depth/2
        b.block(0,end,eave-.024*scale,a*2,.057*scale,.074*scale,'earth')
        b.tube((-a,end,eave),(a,end,eave),.039*scale,'iron',n=6)


def lamp_bracket(f, u, z, scale):
    def at(x, h, y):
        return f.p(u+x*scale,z+h*scale,y*scale)
    f.b.tube(at(0,0,0),at(0,0,.259),.014*scale,'iron',n=6)
    f.b.tube(at(0,-.161,0),at(0,0,.224),.012*scale,'iron',n=5)
    for low, high, r, tip, tone in [(-.246,-.221,.066,.069,'iron'),
                                    (-.221,-.072,.052,.086,'opal'),
                                    (-.072,-.012,.108,.012,'iron')]:
        f.b.tube(at(0,low,.218),at(0,high,.218),r*scale,tone,tip*scale,6)
    for sign in (-1,1):
        f.b.tube(at(.048*sign,-.221,.229),at(.082*sign,-.072,.229),.007*scale,'iron',n=4)


def cottage(x, d, rot, w, depth, s, wall, door, lead, index, side):
    r = Random((index+12)*527+side)
    floors = 2 if index in (0,3,7) else 1
    eave = s*(1.886 if floors==2 else r.uniform(1.32,1.54))
    rise = depth*r.uniform(.358,.508)
    frame = 'joinery' if wall not in ('Yellow limewash','Lime white') else 'bottle'
    b = city_parts()
    b.block(0,depth/2,eave/2,w,depth,eave,wall)
    b.block(0,depth/2,s*.093,w+.042,depth+.054,s*.187,'Sockel')
    b.block(0,depth/2,eave-s*.037,w+.061,depth+.061,s*.074,'Cut stone')
    f = Wall(b,0,0)
    bays = max(3,round(w/(.775*s)))
    entrance = r.choice((1,bays//2,bays-2))
    for i in range(bays):
        u = w*((i+.5)/bays-.5)
        ww = min(.426*s,.548*w/bays)
        for j in range(floors):
            if j==0 and i==entrance:
                h = (.834 if floors==2 else .993)*s
                f.band(u,.084,ww*1.328,h,.053,'Cut stone',-.012)
                f.band(u,.084,ww*1.139,h*.962,.057,door)
                for sign in (-1,1):
                    for k in range(2):
                        f.band(u+sign*.25*ww,.084+h*(.076+k*.322),
                               .404*ww,.28*h,.066,door,.052)
                f.band(u,.084+h*.761,ww*.942,.139*h,.071,'honey')
                f.band(u-h*.133,.084+h*.355,.034*s,h*.097,.097,'bronze',.071)
                f.band(u,.036,ww*1.629,.098*s,.214*s,'stone',-.044)
                lamp_bracket(f,u+ww*.882,h+.022,s)
            else:
                y = j*eave/floors
                wh = eave*(.564 if floors==1 else .265)
                glass = r.choice(('smoke','cool','amber','honey','curtain'))
                light_window(f,u,y+eave*.242/floors,ww,wh,glass,frame)
        if wall=='Lund brick' and i%2:
            f.band(u,eave-.192*s,ww*1.183,.061*s,.027,'Cut stone',-.007)
    for end in (-1,1):
        g = Wall(b,end*w/2,depth/2,end*pi/2)
        g.panel([(-depth/2,eave),(depth/2,eave),(0,eave+rise)],0,wall)
        if end==side:
            light_window(g,0,eave+.113*s,.389*s,min(.411*s,rise*.53),
                         r.choice(('smoke','amber','honey')),'joinery')
            for j in range(floors):
                for i in (-1,1):
                    light_window(g,depth*i*.224,(j+.242)*eave/floors,
                                 .424*s,.532*eave/floors,r.choice(('smoke','amber','honey')),frame)
        for sign in (-1,1):
            g.line((0,eave+rise,.042),(sign*(depth/2+.084*s),eave,.042),.032*s,'earth')
    for u in (-w*.464,w*.464):
        f.line((u,.071,.064),(u,eave,.064),s*.022,'iron')
    pan_roof(b,w,depth,eave,rise,s,r,lead)
    cx = w*r.choice((-.354,.341))
    cd = depth*r.uniform(.395,.537)
    high = eave+rise+s*r.uniform(.224,.412)
    b.block(cx,cd,(eave+high)*.5,s*.274,s*.321,high-eave,'Lund brick')
    b.block(cx,cd,high,s*.337,s*.383,.064*s,'Cut stone')
    b.block(cx,cd,high+.043*s,s*.237,s*.283,.011*s,'Belfry')
    b.draw('Adelgatan • cottages',x,d,0,rot)
    lamp_x = w*((entrance+.5)/bays-.5)+ww*.882
    lx, ld = local(x,d,rot,lamp_x,-.274*s)
    if index<9:
        lamp('Door light',xyz(lx,ld,.776*s),(3.32 if index in (1,3,6,8) else 2.04)*s*s,.17*s,'ffbe78')


def cottages():
    group('09  •  Adelgatan')
    tones = ('Yellow limewash','Lund brick','Lime white','Arpeggio pink',
             'Pale straw','Lund brick','Falun red','Pale straw','Celadon',
             'Lund brick','Arpeggio pink','Yellow limewash')
    sills = ('bottle','bronze','slate','bottle','Falun red')
    for side in (-1,1):
        stations = [4.871,8.212,12.194,16.974,22.524,27.813,33.2,39.65,46.388,
                    53.963,61.376,70.375,81.2]
        if side > 0:
            stations = [t+.77*sin(i*1.579)+.23 for i,t in enumerate(stations)]
        edges = [doorstep(t,side) for t in stations]
        angles = [atan2((d2-d1)*side,(x2-x1)*side)
                  for (x1,d1),(x2,d2) in zip(edges,edges[1:])]
        for i,rot in enumerate(angles):
            t = (stations[i]+stations[i+1])*.5
            s = .774+.0173*t
            depth = 2.344*s
            # At an inside corner the back walls close up sooner than the
            # shopfronts. Meet the angle bisector, allowing for both eaves.
            gate = (.532 if i%4==3 else .187)+.00225*t
            before = rot-angles[max(0,i-1)]
            after = angles[min(i+1,len(angles)-1)]-rot
            a,c = [max(gate,.141+depth*tan(side*turn/2)) for turn in (before,after)]
            x1,d1 = edges[i]
            x2,d2 = edges[i+1]
            length = hypot(x2-x1,d2-d1)
            x, d = local((x1+x2)*.5,(d1+d2)*.5,rot,side*(a-c)*.5,0)
            wall = tones[i if side<0 else (i*5+1)%len(tones)]
            cottage(x,d,rot,length-a-c,depth,s,wall,sills[(i+side)%len(sills)],
                    i+side in (3,8),i,side)


AF = -17.3, 12.4, radians(9)


def borgen():
    group('10  •  AF-borgen')
    x, d, rot = AF
    wall = 'Lund brick'
    b = city_parts()
    b.block(0,0,1.461,8.267,2.638,2.922,wall)
    saddle(b,0,0,pi/2,1.376,2.91,3.824,8.378,'Patina',29)
    for side in (-1,1):
        front = Wall(b,0,-1.312)
        for i in range(5):
            u = side*(1.169+i*.629)
            for j in range(3):
                glass = 'honey' if (i*2+j)%3==1 else 'smoke'
                light_window(front,u,.246+j*.923,.322,.541,glass,'Cut stone',.014)
            front.band(u+.314*side,.069,.048,2.868,.059,'Clinker',-.02)
        front.band(side*2.277,1.009,3.842,.076,.083,'Cut stone',-.021)
        front.band(side*2.487,2.833,3.51,.091,.073,'Cut stone',-.01)
        front.band(side*3.811,2.917,.623,.024,.046,'brick')
        g = Wall(b,side*4.135,0,side*pi/2)
        g.panel([(-1.343,2.917),(1.343,2.917),(0,3.818)],.011,wall,-.083)
        for j in range(3):
            for i in range(-1,2):
                light_window(g,i*.698,.246+j*.923,.344,.548,'honey','Cut stone',.029)
        for k in range(5):
            w = 2.684-k*.517
            g.band(0,2.903+.187*k,w,.187,.046,wall,-.062)
            g.band(0,3.073+.187*k,w+.066,.057,.073,'Cut stone',-.074)
    # Round entrance tower with brick machicolations and a crenellated crown.
    cy = -1.026
    b.vertical(0,cy,0,4.504,.898,wall,n=40)
    for z, radius, tone in [(.138,.949,'Sockel'), (1.486,.932,'Cut stone'),
                             (3.742,.919,'Cut stone'),(4.275,.966,'Clinker'),
                             (4.459,.989,'Cut stone')]:
        b.vertical(0,cy,z,z+.065,radius,tone,n=40)
    for j in range(20):
        a = j*pi/10
        f = Wall(b,.893*sin(a),cy-.893*cos(a),a)
        f.band(0,4.041,.094,.256,.076,'brick',-.017)
        if not j%2:
            f.band(0,4.481,.317,.269,.083,wall,-.139)
            f.band(0,4.724,.336,.058,.096,'Cut stone',-.143)
            for z in (1.831,2.796):
                church_window(f,0,z,.208,.649,.028,simple=True)
    front = Wall(b,0,cy-.889)
    church_window(front,0,.074,.753,1.221,.052,True)
    b.draw('AF-borgen • students’ union',x,d,0,rot)


def edge_of_block(t,side):
    return side*doorstep(t,side)[0]+2.344*(.774+.0173*t)


def garden_wall(x,d,w,depth,rot):
    """An old kitchen garden filling the plot between two pitched roofs."""
    wall = city_parts()
    a, b = w*.468,depth*.453
    wall.block(0,0,.015,a*2,b*2,.036,'Lund leaf 617d37')
    for side in (-1,1):
        wall.block(side*a,0,.228,.112,b*2,.475,'Lund brick')
        wall.block(side*a,0,.47,.122,b*2,.045,'Cut stone')
        wall.block(0,side*b,.228,2*a,.116,.475,'Lund brick')
        wall.block(0,side*b,.47,2*a,.133,.045,'Cut stone')
    for u in (-.72,-.49,-.26):
        wall.block(u*a,0,.068,.173*a,1.61*b,.11,'earth')
        for i in range(6):
            clump(wall,u*a,b*(i-2.5)*.274,.113,.072*a,.19,
                  'Lund leaf '+leaf_sets[i%4][2],5)
    wall.block(0,0,.049,.243*a,1.88*b,.041,'Gneiss flags')
    wall.draw('Adelgatan • walled kitchen garden',x,d,0,rot)
    for side in (-1,1):
        p, q = local(x,d,rot,a*(.53+.13*side),side*b*.43)
        linden(p,q,2.566+.298*side,1 if side<0 else 2,detail=1,spread=.89)


def taken(x, d):
    """Plots of the university with its garden, AF-borgen and Palaestra."""
    return -26.6 < x < -11.4 and 9.8 < d < 14. or -21.9 < x < -9. and -3.2 < d < 9.


class Quarter(District):
    """Leaves out the houses on those plots. The dice roll on, so that all the others stay as they are."""
    def finish(self, parts, x, d, z, rot=0):
        if not taken(x,d):
            super().finish(parts,x,d,z,rot)


def side_streets():
    group('12  •  Side streets and walled gardens')
    street = Quarter('Kvarteren',812,.014)
    r = street.rng
    stucco = ('Lime white','Celadon','Yellow limewash','Pale straw','Arpeggio pink',
              'Lund brick','Lund brick','Falun red','cream','ochre')
    tiles = ('redtile','tile','Höganäs','slate','Autumn red','Pan red','redtile')
    courts = []

    def row(left, right, d, size, rot, elaborate=False):
        x = left
        while right-x > 1.89*size:
            width = min(right-x,r.uniform(2.593,4.122)*size)
            mid = x+width/2
            twist = rot+.063*sin(mid*.735)
            back = d+sin(rot)*(mid-(left+right)/2)+.128*cos(x*1.641)
            depth = size*r.uniform(1.801,2.342)
            n = r.choice((2,2,2,3,3))
            h = size*r.uniform(.592,.716)*n
            wall, mat = r.choice(stucco), r.choice(tiles)
            style = r.choice(('gable','gable','front','hip'))
            bays = max(3,round(width/(.645*size)))
            if 10.61 < mid < 17.61 and -17.1 < d < -11.7:
                garden_wall(mid,back,width,depth,twist)
            elif elaborate:
                if not taken(mid,back):
                    city_house(mid,back,0,width,depth,h,wall,style,twist,floors=n,bays=bays,
                               detail=1,roof_mat=mat,roof_h=.386*depth,dormers=2)
            else:
                street.house(mid,back,0,width,depth,h,n,wall,mat,twist,style=style,
                             rise=depth*.403,bays=bays,
                             dormers=style=='gable' and (round(mid*1.76+d)%3==1))
            alley = .223*size
            if r.random()<.31 and x+width<right-1.3:
                alley = r.uniform(.974,1.862)*size
                courts.append((x+width+alley/2,back-.844*size,r.uniform(1.745,2.632)*size))
            x += width+alley

    for a,c,d,size,rot,rich in [
            (-38,-7.669,12.119,1.022,-.047,False), (8.7,37,12.,.987,.027,False),
            (-37,-18.316,6.396,1.214,.066,False), (17.436,35.52,6.61,1.183,.078,False),
            (-34,-20,1.238,1.229,-.078,False), (17.3,35,1.015,1.196,.095,False),
            (-19.86,-8.9,-1.872,.969,-.074,True), (17.71,26.7,-3.617,1.243,-.106,True),
            (-24.7,-16.2,-4.117,1.037,.038,False), (-14.75,-5.69,-6.834,1.067,.187,True)]:
        row(a,c,d,size,rot,rich)

    for side in (-1,1):
        t = 12.5 if side<0 else 8.891
        while t < 79:
            scale = 1.093+.0084*t
            edge = max(edge_of_block(t+v,side) for v in (-1.9,0,1.9))+.711
            # Separate rows turn gently about their own centres. Leave
            # breathing room for the back gardens of the little lane.
            stop = 33.4-.076*t
            u = edge
            while u < stop-2.5:
                length = min(stop-u,r.uniform(6.34,11.768))
                a,c = sorted((u*side,(u+length)*side))
                row(a,c,-t+r.uniform(-.265,.265),scale,r.uniform(-.161,.161))
                if r.random()<.66:
                    courts.append((side*(u+length+.426),-t,r.uniform(2.387,3.336)*scale))
                u += length+r.uniform(.791,2.263)
            setback = .233 if t<22 else .397
            courts.append((side*(edge-setback),-t-.621,r.uniform(2.366,3.659)*scale))
            t += r.uniform(3.783,4.497)*scale
    return courts


leaf_sets = [
    ('354e20','567125','839333','9eab39','c9bc42'),
    ('365331','47642b','617d37','888f33','b8af3f'),
    ('344527','5b6a23','84902c','b5a629','e4bb37'),
    ('243f24','3e5e23','547d34','7c9837','a0ab42')
]
for shades in leaf_sets:
    for shade in shades:
        foliage('Lund leaf '+shade,shade)


def linden(x,d,h,kind=0,*,spread=1,detail=0):
    r = Random(round(1251*x+7841*d+117*h))
    bark, crown = city_parts(), city_parts()
    shades = ['Lund leaf '+s for s in leaf_sets[kind]]
    fork = Vector((.044*r.uniform(-1,1),.013,h*.446))
    bark.tube((0,0,-.025),fork,.024*h,'Bark',.013*h,7)
    for i in range(8 if detail else 6):
        a = i*2.391+r.uniform(-.16,.16)
        out = Vector((cos(a),sin(a),0))
        size = h*spread*(.161 if i<4 else .079 if i<7 else .018)
        end = fork+out*size+up*h*(.134+i*.031)
        bark.tube(fork,end,.011*h,'Bark',.004*h,5)
        for j in range(3 if detail else 2):
            a = (i*3+j)*2.457
            axis = Vector((cos(a),sin(a),r.uniform(.377,1.13)))
            bud = end+axis*(h*.076*spread)+up*h*.056
            if detail:
                bark.tube(fork.lerp(end,.768),bud,h*.004,'Bark',.0014*h,4)
            w = h*r.uniform(.096,.137)*spread
            shade = r.choice((0,1,1,2)) if i<6 else r.choice((1,2,2,3))
            clump(crown,bud.x,bud.y,bud.z-w,w*.879,w*1.937,shades[shade])
            # Small sprays of leaves soften each crown. Broader dark leaves
            # hide the branch joints, finer yellow-green ones catch the sun.
            count = (29,68,134)[detail]
            for k in range(count):
                a = k*2.401+r.uniform(-.33,.33)
                slope = r.uniform(-.888,1)
                lateral = sqrt(1-slope*slope)
                v = Vector((cos(a)*lateral,sin(a)*lateral,slope))
                length = h*r.uniform(.027,.066)
                start = bud+v*w*r.uniform(.594,.993)
                tip = start+v*length-up*h*r.uniform(.009,.041)
                side = Vector((-sin(a),cos(a),r.uniform(-.57,.57)))*length*.389
                rib = start.lerp(tip,.5)+up*h*.008
                index = r.choice((0,1,1,2)) if slope<-.24 else r.choice((1,2,2,3,3,4))
                face(crown,[start,rib+side,tip,rib-side],shades[index])
    bark.draw('Lundagård • trunks',x,d,0)
    canopy = crown.draw('Linden canopy • Lund',x,d,0)
    canopy['breeze'] = .344


def gardens(courts):
    group('12  •  Lindens, lilacs and courtyard orchards')
    r = Random(8283)
    for x,d,h in courts:
        kind, spread = r.randrange(4), r.uniform(.736,1.13)
        if not taken(x,d):
            linden(x,d,h,kind,spread=spread)
    for i in range(58):
        x = r.uniform(-34,34)
        d = r.uniform(14.15,14.91) if i%3 else r.uniform(9.19,9.662)
        if 3<x<8 or -6<x<2 or abs(x)>28:
            continue
        h, kind, spread = r.uniform(2.461,4.769), r.randrange(4), r.uniform(.79,1.149)
        # The far row made way for the town beyond, some others for the park and the market.
        if i%3 == 0 and not taken(x,d) and not 5<x<17:
            linden(x,d,h,kind,spread=spread)
    for i,(x,d,h,spread) in enumerate([
            (-5.35,-1.51,4.62,1.03),(-6.3,1.996,3.758,.939),(-11.6,10.3,4.387,1.158),
            (-6.1,10.6,4.576,.957),(-10.9,.3,3.4,.812),(-12.4,10.1,3.9,.89),
            (-21.6,1.146,3.418,1.062),(-21.9,5.4,4.463,.972),
            (4.883,.757,3.312,.829),(4.536,4.342,3.899,.961),(2.59,7.873,4.296,.799),
            (15.184,2.38,3.611,.853),(16.371,.431,3.093,1.039),(16.825,4.543,4.374,.913),
            (8.941,9.532,4.69,.907),(14.64,9.611,4.95,1.017),(-5.171,11.977,4.127,1.074),
            (-7.081,-4.222,5.523,1.071),(7.213,-3.782,4.652,1.032),(5.491,-6.006,3.716,.935),
            (-4.95,-10.618,3.81,.911),(5.6,-15.881,4.336,.835),
            (-7.598,-23.337,5.397,.883),(8.813,-21.676,4.381,1.024),
            (-6.483,-28.966,4.447,1.095),(8.446,-37.396,5.201,.847),
            (-7.216,-40.468,5.514,.934),(7.226,-49.124,5.142,1.083),
            (-9.154,-54.071,6.544,1.08),(9.383,-60.343,6.216,1.13)]):
        linden(x,d,h,i%4,spread=spread,detail=2 if abs(x)<9 else 1)


surface('Tyre', '292129', .88)
surface('Chrome', 'b1bdbe', .29, .57)
surface('Racing green', '16716a', .28, .33)
surface('Burgundy frame', 'a43023', .29, .38)
surface('Bicycle blue', '396598', .31, .48)
surface('Wicker', 'c48b51', .64, texture=('89542d',(11,13,53),.008))


def bicycle(x,d,rot,s,tone,basket=False,z=.087):
    """City bicycle with spoked wheels, mudguards and a step-through frame."""
    b = city_parts()
    def line(a,c,r,mat):
        b.tube(a,c,r,mat,n=5)
    for u in (-.332,.332):
        def rim(a, radius, y):
            return u+radius*cos(a),y,.213+radius*sin(a)
        for j in range(22):
            a, c = j*pi/11,(j+1)*pi/11
            for inner, outer, y, mat in ((.19,.217,-.013,'Tyre'),(.18,.189,-.014,'Chrome')):
                face(b,[rim(a,inner,y),rim(a,outer,y),rim(c,outer,y),rim(c,inner,y)],mat)
            face(b,[rim(a,.217,-.013),rim(a,.217,.013),rim(c,.217,.013),rim(c,.217,-.013)],'Tyre')
            if j%2:
                face(b,[rim(a-.019,.182,0),rim(a+.019,.182,0),(u,-.009,.213)],'Chrome')
            if 3<=j<=9:
                face(b,[rim(a,.228,-.026),rim(a,.228,.026),rim(c,.228,.026),
                        rim(c,.228,-.026)],tone)
        b.tube((u,-.034,.213),(u,.033,.213),.024,'Chrome',n=7)
    pedal = (-.073,-.022,.167)
    for a,c in [((-.332,0,.213),pedal),((-.332,0,.213),(-.171,0,.422)),
                (pedal,(-.191,0,.548)),(pedal,(.246,0,.414)),
                ((-.141,0,.33),(.244,0,.471)),((.332,0,.213),(.21,0,.579))]:
        line(a,c,.014,tone)
    line((.21,0,.579),(.186,0,.653),.012,'Chrome')
    line((.186,-.162,.653),(.186,.162,.653),.013,'Chrome')
    for side in (-1,1):
        line((.186,side*.15,.653),(.109,side*.167,.629),.016,'earth')
    b.block(-.203,0,.554,.147,.094,.036,'earth')
    b.tube((-.073,-.049,.167),(-.073,-.026,.167),.067,'Chrome',n=10)
    line((-.073,-.053,.167),(-.147,-.061,.119),.011,'iron')
    b.block(-.147,-.075,.118,.046,.058,.025,'earth')
    line((-.127,.026,.153),(-.246,.166,.004),.009,'iron')
    if basket:
        b.vertical(.353,0,.451,.598,.087,'Wicker',.139,8)
        b.vertical(.353,0,.597,.615,.145,'timber',n=8)
        b.vertical(.353,0,.614,.619,.127,'earth',n=8)
        for i in range(7):
            a = i*2.39
            clump(b,.353+.087*cos(a),.087*sin(a),.602,.048,.099,
                  ('f53e64','57742e','f99eb9','c71d53')[i%4],5)
    ob = b.draw('Cyklar • city bicycle',x,d,z,rot)
    ob.scale = (s,s,s)


floral = ('425923','57782b','849436','a3b948','f43a7b','ffc5ce','fff6ca',
          'd51e4b','eb6ca3','ecf1e7','ff8d9e','a365bd','f2ba4a')
for i,tone in enumerate(floral):
    if i<4:
        foliage('Alcea '+tone,tone)
    else:
        surface('Alcea '+tone,tone,.51,glow=.118)
petals = ['Alcea '+tone for tone in floral]


def blossom(b, p, width, a, shade, small=False):
    """Cupped petals around a yellow eye, turned along the flower spike."""
    axis = Vector((cos(a),sin(a),.264)).normalized()
    u = Vector((-sin(a),cos(a),0))
    v = axis.cross(u)
    centre = p+axis*(.18*width)
    def point(angle, r, height):
        return p+width*(r*(cos(angle)*u+sin(angle)*v)+height*axis)
    if small:
        # Distinct, wind-swayed flowers on the exposed bends. A shallow
        # fluted cup reads well even at the size of a few display pixels.
        rim = [point(i*pi/3,.93,.38 if i%2 else .28) for i in range(6)]
        b.add([p]+rim,[(0,1,2,3),(0,3,4,5),(0,5,6,1)],petals[shade])
        face(b,[centre+width*.319*(cos(i*pi/2)*u+sin(i*pi/2)*v) for i in range(4)],petals[12])
        return
    for k in range(5):
        t = k*pi*.4
        face(b,[p,point(t-.74,.584,.354),point(t-.27,.994,.477),
                point(t+.314,.983,.416),point(t+.716,.561,.256)],petals[shade])
    face(b,[centre+width*.316*(cos(i*pi/3)*u+sin(i*pi/3)*v) for i in range(6)],petals[12])


def hollyhocks(b, x, d, h, r, tones, count=5, stem=False):
    for _ in range(count):
        base = Vector((x+r.uniform(-.137,.137)*h,d+r.uniform(-.13,.13)*h,.061))
        top = base+Vector((r.uniform(-.13,.13)*h,r.uniform(-.162,.162)*h,h*r.uniform(.72,1.15)))
        b.tube(base,top,.009*h,petals[1],.004*h,4)
        shade = r.choice(tones)
        phase = r.uniform(0,5.6)
        for i in range(19):
            a = phase+i*2.399
            stem = base.lerp(top,(i+.81)/20)
            direction = Vector((cos(a),sin(a),r.uniform(-.21,.31)))
            mid = stem+direction*h*(.142-.0052*i)
            side = Vector((-sin(a),cos(a),.26))*h*(.068-.0025*i)
            face(b,[stem,mid+side,mid+direction*h*.063-up*h*.041,mid-side],petals[r.randrange(4)])
            if i>7:
                p = stem+direction*(.033*h)
                blossom(b,p,h*(.086-.00241*i),a,shade,stem)
        for i in range(5):
            a = phase+i*2.399
            tip = base+Vector((.211*cos(a),.211*sin(a),r.uniform(.13,.279)))*h
            wing = Vector((-sin(a),cos(a),.147))*h*.07
            q = base.lerp(tip,.63)+up*h*.079
            face(b,[base,q+wing,tip,q-wing],petals[r.randrange(4)])


def hollyhock_lane():
    group('10  •  Stockrosor and bicycles')
    b, stalks, r = city_parts(), city_parts(), Random(1763)
    tints = ((4,5,7),(6,9,10),(4,7,8),(5,8,9),(4,6,10))
    for side in (-1,1):
        for i,t in enumerate([5.294,7.97,12.398,15.979,19.73,22.878,27.664,29.614,33.48,
                              37.581,39.886,43.86,46.437,49.216,53.749,58.703,61.819,64.705]):
            t += .618*sin(i*1.564) if side>0 else -.089
            h = (.673+.0168*t)*r.uniform(.924,1.436)
            offset = half_width(t)+pavement(t)*r.uniform(.634,.963)
            main = 8.4 < t < 48.
            hollyhocks(stalks if main else b,lane(t)+side*offset,-t,h,r,tints[(i+side)%5],stem=main)
        for i in range(73):
            t = r.uniform(5,61)
            offset = half_width(t)+pavement(t)*r.uniform(.832,1.176)
            h = (.672+.0176*t)*r.uniform(.279,.562)
            hollyhocks(b,lane(t)+side*offset,-t,h,r,tints[i%5],2)

    for x,d,h in [(-5.33,-2.08,.553),(-3.96,-2.878,.672),(-1.717,-3.881,.824),
                  (3.893,-3.674,.729),(4.686,-2.539,.713),(5.553,-1.698,.746),
                  (-8.29,-.36,.675),(-9.575,-.281,.773),(-14.5,-.675,.671)]:
        hollyhocks(b,x,d,h,r,r.choice(tints),7)
    for side in (-1,1):
        for i in range(15):
            x, d = local(*UNIVERSITET,side*(2.011+i*.201),-5.947)
            hollyhocks(b,x,d,r.uniform(.219,.48),r,(4,5,6,11),3)
    blooms = stalks.draw('Adelgatan • hollyhocks',0,0,0)
    blooms['breeze'] = .165
    clumps = b.draw('Crown clusters • hollyhocks',0,0,0)
    clumps['breeze'] = .338

    for t,side,angle,color,basket in [(8.498,-1,.172,'Racing green',True),
                                      (13.074,1,-.384,'Bicycle blue',False),
                                      (21.209,-1,-.336,'Burgundy frame',True),
                                      (26.68,1,-.513,'Racing green',True),
                                      (32.705,-1,.346,'Bicycle blue',False),
                                      (37.821,1,.692,'Burgundy frame',True),
                                      (44.275,-1,.461,'Racing green',True),
                                      (51.82,1,-.356,'Bicycle blue',False),
                                      (56.733,-1,-.576,'Racing green',True)]:
        x = lane(t)+side*(half_width(t)+.429*pavement(t))
        bicycle(x,-t,angle,.684+.0151*t,color,basket)
    for i in range(3):
        bicycle(-.938+i*.311,-2.89+i*.107,-.802,.61,
                ('Racing green','Burgundy frame','iron')[i],i==0,.022)


def bench(x,d,angle):
    b = city_parts()
    for u in (-.312,.312):
        b.block(u,0,.229,.034,.226,.032,'iron')
        for v in (-.083,.083):
            b.tube((u,v*1.38,0),(u,v,.236),.021,'iron',.016,5)
        b.tube((u,.081,.211),(u,.154,.478),.018,'iron',n=5)
    for j in range(4):
        b.block(0,(j-1.5)*.063,.246,.907,.056,.036,'timber')
    for j in range(2):
        b.block(0,.12+j*.016,.359+j*.078,.927,.036,.064,'timber')
    b.draw('Domkyrkoplan • painted benches',x,d,0,angle)


def lantern(x,d,h,power):
    b = city_parts()
    for base,top,r,q in [(0,.052,.084,.081),(.052,.183,.058,.042),(.183,.226,.049,.049),
                         (.223,.743,.028,.017),(.742,.781,.037,.041),(.774,.812,.035,.062),
                         (.923,.94,.094,.096),(.94,.989,.096,.018)]:
        b.vertical(0,0,base*h,top*h,h*r,'iron',h*q,8)
    b.vertical(0,0,.81*h,.922*h,.051*h,'opal',.081*h,6)
    b.vertical(0,0,.989*h,1.026*h,.019*h,'bronze',.009*h,6)
    for j in range(6):
        a = j*pi/3
        b.tube((.051*h*cos(a),.051*h*sin(a),.8*h),
               (.082*h*cos(a),.082*h*sin(a),.928*h),.007*h,'iron',n=4)
    b.draw('Domkyrkoplan • lanterns',x,d,0)
    lamp('Garden lantern',xyz(x,d,.865*h),power,.142*h,'ffbd73')


def parasol(x,d,tone,s):
    b = city_parts()
    b.vertical(0,0,0,1.164,.019,'timber',n=6)
    b.vertical(0,0,.388,.439,.36,'Cut stone',n=12)
    b.vertical(0,0,.021,.088,.163,'iron',n=8)
    for i in range(12):
        def outer(j,z):
            return .691*cos(j*pi/6),.691*sin(j*pi/6),z
        mat = tone if i%2 else 'Lime white'
        face(b,[outer(i,.978),outer(i+1,.978),(0,0,1.171)],mat)
        face(b,[outer(i,.904),outer(i+1,.904),outer(i+1,.978),outer(i,.978)],mat)
    for i in range(4):
        a = i*pi*.5
        u,v = .477*cos(a),.477*sin(a)
        b.vertical(u,v,.207,.241,.119,'timber',n=8)
        b.vertical(u,v,0,.216,.033,'iron',n=6)
        b.vertical(u*1.167,v*1.167,.23,.424,.022,'iron',n=5)
        b.vertical(u*1.191,v*1.191,.363,.436,.089,'timber',n=6)
    ob = b.draw('Kyrkogatan • pavement café',x,d,0,.311)
    ob.scale = (s,s,s)


def student(x,d,angle,s,coat,hair,bag,pace=1.,skirt=False):
    """Small independent figures with shoes on the curved lane."""
    b = city_parts()
    for side in (-1,1):
        u = .039*side
        hip = (u,0,.364)
        knee = (u,.041*side*pace+.016,.185)
        heel = (u,.104*side*pace,.029)
        b.tube(hip,knee,.043,'slate',.031,6)
        b.tube(knee,heel,.032,'slate',.021,6)
        b.block(u,heel[1]+.025,.016,.061,.113,.041,'Tyre')
        shoulder = (.088*side,.004,.548)
        elbow = (.109*side,-.054*side*pace,.451)
        wrist = (.11*side,.035-.11*side*pace,.363)
        b.tube(shoulder,elbow,.032,coat,.029,6)
        b.tube(elbow,wrist,.03,coat,.018,6)
        b.vertical(wrist[0],wrist[1],.334,.37,.02,'e6aa7b',n=6)
    if skirt:
        b.vertical(0,0,.172,.398,.133,'bottle',.072,9)
    b.vertical(0,0,.329,.407,.091,coat,.083,8)
    b.vertical(0,0,.407,.566,.083,coat,.106,8)
    b.vertical(0,0,.566,.596,.106,coat,.052,8)
    b.vertical(0,.013,.579,.677,.041,'e6aa7b',n=7)
    b.vertical(0,.017,.617,.699,.048,'e6aa7b',.064,8)
    b.vertical(0,.004,.684,.728,.068,hair,.049,8)
    b.vertical(0,-.025,.631,.707,.049,hair,.051,7)
    b.block(0,-.094,.468,.153,.086,.183,bag)
    b.block(0,-.138,.448,.121,.017,.07,'Wicker')
    for side in (-1,1):
        b.tube((side*.056,-.12,.54),(side*.068,.019,.591),.011,bag,n=5)
    ob = b.draw('Kyrkogatan • students',x,d,.032,angle)
    ob.scale = (s,s,s)


def evening_walk():
    # Keep the route through the square open and the pair below the
    # cathedral. Their spacing and stride follow the bend in the street.
    for t,offset,angle,coat,hair,bag,pace,skirt in [
            (13.52,-.349,-.297,'Celadon','earth','Falun red',.79,False),
            (13.693,.158,-.416,'Arpeggio pink','Wicker','earth',.48,True),
            (28.77,.577,3.489,'Yellow limewash','earth','bottle',1.,False)]:
        student(lane(t)+offset,-t,angle,.794+.0163*t,coat,hair,bag,pace,skirt)


def square():
    group('10  •  Domkyrkoplan')
    b, r = city_parts(), Random(265)
    # Flat granite flags lead up the cathedral steps. Keep their joints
    # with the mortar on the same continuous road surface.
    for i in range(32):
        for j in range(16):
            x, d = (i+.5)*.406-6.811, (j+.5)*.297-3.811
            b.block(x,d,.006,.396,.289,.011,'Granite '+str(r.choice((0,0,0,1,2,6))))
    b.draw('Ground cover • cathedral paving',0,0,0)
    for x,d,h,power in [
            (.369,-1.462,1.129,2.83), (2.391,-.807,1.128,2.83),
            (-4.469,-2.537,1.262,2.81),(-8.673,.116,1.444,3.94),
            (-13.713,2.594,1.336,3.12),(-16.484,1.808,1.584,3.41),
            (7.546,.271,1.286,3.18),(11.49,-.419,1.263,3.18),
            (13.977,2.316,1.38,3.91),(16.876,-.693,1.376,3.376)]:
        lantern(x,d,h,power)
    for x,d,a in [(-1.738,-2.172,.238),(3.966,-1.976,-.16),(-6.738,-1.554,.392),
                  (7.263,-.084,-.181),(12.736,-.524,-.184),(-13.918,2.476,.218)]:
        bench(x,d,a)
    for x,d,tone,s in [(13.1,.35,'Yellow limewash',1.),(14.6,.75,'Falun red',.924),
                       (13.9,-1.0,'Lime white',.871),(-3.697,-3.392,'Falun red',.81),
                       (-2.51,-3.954,'Lime white',.938)]:
        parasol(x,d,tone,s)
    lamp('Wash on AF-borgen',xyz(*local(*AF,.67,-3.2),2.1),12.,1.276,'ffba71',
         xyz(*local(*AF,.28,-1.6),3.6))
    lamp('Fountain lights',xyz(*local(*UNIVERSITET,-.046,-3.633),.414),1.62,.364,'ffd196')


# --- South of the cathedral ----------------------------------------------------------------

def crow_steps(f, x, z, w, rise, n, relief, wall='Lund brick', cap='Cut stone', thick=.17):
    """The stepped gables of Scania, on a wall that ends at z."""
    h = rise/n
    for j in range(n):
        s = w*(1-j/n)
        f.band(x,z+j*h-.004,s,h+.004,relief,wall,relief-thick)
        f.band(x,z+(j+1)*h-.022,s+.05,.05,relief+.03,cap,relief-thick-.03)


def round_window(f, x, z, w, h, relief, glass='honey'):
    r = w/2
    f.arch(x,z,r,h,relief+.004,'reveal')
    f.arch(x,z+.04,.86*r,h-.04-.14*r,relief+.009,glass)
    f.arc(x,z+h-r,r,.16*r,relief+.034,'Cut stone',relief,8)
    f.band(x,z-.03,w*1.16,.05,relief+.05,'Cut stone',relief-.01)
    f.band(x,z,.05*w,h-.2*r,relief+.02,'joinery')
    f.band(x,z+h-r-.02,.84*w,.035,relief+.021,'joinery')


def saluhallen(x, d, rot):
    """The covered market on Mårtenstorget: brick, tall arched windows and three stepped gables."""
    b = city_parts()
    brick, w, deep, eave = 'Lund brick', 8.8, 2.9, 1.52
    b.block(0,deep/2,eave/2,w,deep,eave,brick)
    b.block(0,deep/2,.09,w+.09,deep+.09,.18,'Sockel')
    saddle(b,0,deep/2,pi/2,deep/2+.1,eave,eave+1.06,w-.1,'Pan red')
    f = Wall(b,0,0)
    f.band(0,eave-.09,w+.05,.1,.05,'Cut stone',-.03)
    for u,g,rise in ((0,2.7,1.5),(-3.45,1.9,1.12),(3.45,1.9,1.12)):
        b.block(u,.42,(eave+.12)/2,g,1.1,eave+.12,brick)
        saddle(b,u,1.,0,g/2-.05,eave+.1,eave+.1+.86*rise,1.9,'Pan red')
        crow_steps(f,u,eave+.12,g,rise,6,.13)
        f.band(u,eave+.05,g+.04,.07,.16,'Cut stone',.09)
        f.arch(u,eave+.34*rise,.13*g/1.9,.4*rise,.136,'Cut stone')
    for k in (-1,0,1):
        round_window(f,k*.82,.16,.6,1.34 if k == 0 else 1.2,.13)
        for side in (-1,1):
            round_window(f,3.45*side+k*.57,.34,.38,.98,.13,'honey' if k else 'amber')
    for side in (-1,1):
        for k in range(3):
            round_window(f,side*(1.62+.33*k+.02),.4,.25,.86,0.)
        g = Wall(b,side*w/2,deep/2,side*pi/2)
        crow_steps(g,0,eave,deep,1.3,6,.03)
        for k in (-1,0,1):
            round_window(g,k*.8,.34,.42,1.,.01)
    lathe(b,0,deep/2,[(eave+.95,.3),(eave+1.42,.3)],'Cut stone',8,pi/8)
    lathe(b,0,deep/2,[(eave+1.42,.38),(eave+1.56,.3),(eave+1.8,.1),(eave+2.2,.015)],'Patina',8,pi/8)
    b.draw('Mårtenstorget • Saluhallen',x,d,0,rot)
    for u in (-2.4,2.4):
        lamp('Light on the market hall',xyz(*local(x,d,rot,u,-1.5),.5),6.4,.6,'ffcb8c',xyz(*local(x,d,rot,u,0),1.6))


def liberiet(x, d, rot):
    """The medieval library of the chapter, a small brick house with stepped gables."""
    b = city_parts()
    w, l, eave, rise = 1.72, 3.1, 1.5, 1.35
    b.block(0,0,eave/2,w,l,eave,'Lund brick')
    b.block(0,0,.08,w+.1,l+.1,.16,'Sockel')
    saddle(b,0,0,0,w/2+.04,eave,eave+rise,l-.1,'Autumn red')
    for turn in (0,pi):
        f = Wall(b,l/2*sin(turn),-l/2*cos(turn),turn)
        crow_steps(f,0,eave,w,rise,6,.03)
        for u in (-.4,.4):
            f.arch(u,.42,.17,.8,.036,'Cut stone')
            f.arch(u,.46,.12,.7,.042,'amber')
        f.arch(0,eave+.24,.15,.62,.036,'Cut stone')
    for side in (-1,1):
        f = Wall(b,side*w/2,0,side*pi/2)
        for k in (-1,0,1):
            f.arch(k*.86,.42,.18,.8,.012,'Cut stone')
            f.arch(k*.86,.46,.13,.7,.018,'amber' if k else 'smoke')
        for k in (-1.5,-.5,.5,1.5):
            f.band(k*.9,0,.15,1.2,.13,'Lund brick',-.02)
    b.draw('Domkyrkoplatsen • Liberiet',x,d,0,rot)


def palaestra(x, d, rot):
    b = city_parts()
    white, w, deep, eave = 'University white', 4.3, 2.1, 1.95
    b.block(0,deep/2,eave/2,w,deep,eave,white)
    b.block(0,deep/2,eave+.05,w+.16,deep+.16,.1,'Cut stone')
    saddle(b,0,deep/2,pi/2,deep/2+.02,eave+.1,eave+.44,w,'zinc')
    b.block(0,.3,1.12,1.7,.84,2.24,white)
    f = Wall(b,0,-.12)
    pediment(f,0,2.36,1.84,.36,.05)
    for k in (-1,0,1):
        round_window(f,k*.5,.3,.34,1.36,.0)
    f = Wall(b,0,0)
    for side in (-1,1):
        for k in range(2):
            round_window(f,side*(1.18+.56*k),.46,.32,1.1,0.,'smoke' if k else 'honey')
    b.draw('Universitetsplatsen • Palaestra',x,d,0,rot)


def torgstand(x, d, rot, tone, r):
    """A stall of the daily market with flowers, fruit and a striped awning."""
    b = city_parts()
    for u in (-.5,.5):
        for v,h in ((-.27,.74),(.27,.93)):
            b.vertical(u,v,0,h,.014,'timber',n=4)
    for i in range(7):
        a, c = ((i+t)/7*1.16-.58 for t in (0,1))
        mat = tone if i%2 == 0 else 'Lime white'
        face(b,[(a,-.4,.73),(c,-.4,.73),(c,.32,.98),(a,.32,.98)],mat)
        face(b,[(a,-.4,.65),(c,-.4,.65),(c,-.4,.73),(a,-.4,.73)],mat)
    b.block(0,-.05,.3,1.,.42,.05,'timber')
    b.block(0,-.24,.17,.98,.03,.24,'Falun red')
    for i in range(6):
        clump(b,-.41+.164*i,-.07+.05*(i%2),.31,.075,.12,r.choice(('f53e64','ffc83d','7fa33a','e8742c','b03a5e','f7ead0')),5)
    b.draw('Mårtenstorget • market stalls',x,d,0,rot)


def market():
    group('10  •  Mårtenstorget')
    r = Random(1909)
    saluhallen(11.1,7.3,radians(-7))
    liberiet(5.9,9.6,.72)
    for x,d,rot,tone in ((7.9,4.2,-.2,'Falun red'),(9.5,3.95,-.08,'bottle'),(11.1,3.65,-.16,'Yellow limewash'),
                         (12.8,3.5,-.1,'Falun red'),(9.1,1.75,.1,'Yellow limewash'),(10.7,1.5,-.05,'Falun red')):
        torgstand(x,d,rot,tone,r)
    for x,d,angle,coat,hair,bag in ((8.6,3.1,2.6,'Pale straw','earth','Falun red'),(10.2,2.9,3.4,'Celadon','Wicker','bottle'),
                                    (11.9,2.7,.4,'Arpeggio pink','earth','Falun red'),(8.1,1.2,-.7,'Falun red','Wicker','earth'),
                                    (12.3,.9,1.3,'Yellow limewash','earth','bottle')):
        student(x,d,angle,.78,coat,hair,bag,.7)


# --- The town beyond -----------------------------------------------------------------------

NEAR = 15.6
lens = bd.Lens()
town = bd.City('Östra Lund',1666,near=NEAR,far=76.,top=.4605,level=-.035,turn=.36,shrink=.42,cell=(9.,7.4),
               storey=.55,pitch=.41,haze=(.03,.3))


def on(u, top):
    return town.spot(u,top)


def village_church(h):
    """Whitewashed, a broad west tower with stepped gables, red tiles. They stand all over the plain."""
    b = city_parts()
    w, l, t = .42*h, .86*h, .36*h
    white, tile = 'f6f1e6', 'b2583f'
    b.block(0,.18*h+l/2-.02*h,.19*h,w,l,.38*h,white)
    def roof(y, w, l, z, rise):
        b.add([(s*.54*w,y+e*l/2,z) for e in (-1,1) for s in (-1,1)]+[(0,y+e*l/2,z+rise) for e in (-1,1)],
              [(0,4,5,2),(1,3,5,4),(0,1,4),(3,2,5)],tile)
    roof(.18*h+l/2,w,l,.38*h,.25*h)
    b.block(0,0,.33*h,t,t,.66*h,white)
    roof(0,t*.9,t*.9,.66*h,.26*h)
    for y in (-.47*t,.47*t):
        for j in range(5):
            b.block(0,y,(.66+.064*(j+.5))*h,t*(1-j/5),.05*h,.066*h,white)
            b.block(0,y,(.66+.064*(j+1))*h,t*(1-j/5)+.02*h,.07*h,.014*h,tile)
    for u in (-.09,.09):
        b.block(u*h,-.5*t-.004*h,.53*h,.07*h,.014*h,.13*h,'smoke')
    for k in range(3):
        b.block(w/2,(.38+.22*k)*h,.2*h,.014*h,.08*h,.16*h,'honey')
    return b


def farm(s):
    """Four white wings round a yard, tiled or thatched."""
    b = city_parts()
    for x,y,w,l,mat in ((0,-.42,1.,.24,'9a5f47'),(0,.42,1.,.24,'b2583f'),(-.4,0,.24,.66,'a98f63'),(.4,0,.24,.66,'b2583f')):
        b.block(x*s,y*s,.08*s,w*s,l*s,.16*s,'f4eee1')
        a, c = w*s*.52, l*s*.54
        if w > l:
            vs = [(x*s+p,y*s+q,.16*s+t) for p in (-a,a) for q,t in ((-c,0),(0,.15*s),(c,0))]
        else:
            vs = [(x*s-q,y*s+p,.16*s+t) for p in (-c,c) for q,t in ((-a,0),(0,.15*s),(a,0))]
        b.add(vs,[(0,3,4,1),(1,4,5,2),(0,1,2),(3,5,4)],mat)
    return b


def max_iv(r):
    """The storage ring of the synchrotron, a flat white ring in the fields."""
    b = city_parts()
    def ring(s, z):
        return [(r*s*cos(k*pi/24),r*s*sin(k*pi/24),z*r) for k in range(48)]
    rings(b,[ring(1.,0),ring(1.,.17)],'f2efe8',False)
    rings(b,[ring(1.004,.07),ring(1.004,.11)],'honey',False)
    rings(b,[ring(1.03,.17),ring(.98,.215),ring(.66,.215),ring(.62,.16)],'dfe3e4',False)
    rings(b,[ring(.62,.16),ring(.62,0)],'e4e0d8',False)
    b.block(1.5*r,.1*r,.09*r,.8*r,.36*r,.18*r,'e8e5de')
    return b


def ess(l):
    """The spallation source: a long, low accelerator hall that ends in the high curved target hall."""
    b = city_parts()
    b.block(-.2*l,0,.016*l,.62*l,.034*l,.032*l,'dcdfe0')
    b.block(-.2*l,-.03*l,.007*l,.64*l,.03*l,.014*l,'8f9c58')
    for x,w,deep,h in ((.2,.2,.2,.075),(.345,.13,.26,.055),(.08,.1,.12,.042)):
        shell = [(x*l+w*l*(k/12-.5),h*l*(.55+.45*sin(pi*k/12))) for k in range(13)]
        for y,way in ((-deep*l/2,1),(deep*l/2,-1)):
            b.face([(shell[0][0],y,0),(shell[-1][0],y,0)][::way]+[(u,y,z) for u,z in shell[::-1]][::way],'d3d8da')
        b.add([(u*1.0,y,z+.002*l) for u,z in shell for y in (-deep*l/2-.006*l,deep*l/2+.006*l)],
              [(2*k,2*k+1,2*k+3,2*k+2) for k in range(12)],'f0f1ee')
        b.block(x*l,-deep*l/2-.003*l,.012*l,.8*w*l,.004*l,.01*l,'honey')
    return b


def water_tower(h):
    """The tank on Lund's highest hill: a white drum on a ring of strong pillars."""
    b = city_parts()
    for k in range(12):
        a = k*pi/6
        b.vertical(.5*h*cos(a),.5*h*sin(a),0,.6*h,.05*h,'ece8df',n=5)
    b.vertical(0,0,0,.6*h,.17*h,'d6d1c6',n=12)
    lathe(b,0,0,[(.58*h,.56*h),(.64*h,.78*h),(.92*h,.8*h),(1.*h,.7*h),(1.02*h,.05*h)],'f6f3ec',28)
    lathe(b,0,0,[(.7*h,.796*h),(.73*h,.798*h)],'b9b4a8',28,caps=False)
    return b


def campus(w, l, floors):
    """A long brick institute with ribbons of windows and plant rooms on the roof."""
    b = bd.skyscraper(.36*floors,w,l,style='ribbon',tone='a34f3a',pitch=.3,storey=.36,lit=.4,podium=False)
    b.block(.2*w,0,.36*floors+.1,.3*w,.5*l,.2,'8d4333')
    return b


def stadshallen():
    """The low modern hall and the old white town hall beside it on Stortorget."""
    b = city_parts()
    glass = bd.facade('d8d2c4',.34,.8,pane=(.86,.8),frame='6e675e',glass=('3f5560','a7bcc2'),lit=.7)
    b.block(-1.7,0,.8,3.6,2.4,1.6,glass)
    b.block(-1.7,.1,1.72,3.8,2.7,.22,'b8b2a6')
    b.block(-1.5,.3,2.1,1.7,1.3,.6,'a5583f')
    wall = bd.facade('f3ead6',.42,.8,pane=(.44,.56),lit=.5)
    b.block(1.9,0,1.2,2.94,2.1,2.4,wall)
    b.add([(1.9+s*1.56,e*1.14,2.4) for e in (-1,1) for s in (-1,1)]+[(1.9+s*.9,0,3.2) for s in (-1,1)],
          [(0,1,5,4),(2,4,5,3)[::-1],(0,4,2),(1,3,5)],'5e6470')
    b.block(1.9,-.2,3.35,.5,.5,.9,'f3ead6')
    lathe(b,1.9,-.2,[(3.8,.4),(3.95,.34),(4.2,.12),(4.7,.02)],'copper',8,pi/8)
    return b


def tram(l):
    b = city_parts()
    for k in range(4):
        b.block((k-1.5)*l/4,0,.075*l,.236*l,.09*l,.12*l,'f3f1ea')
        b.block((k-1.5)*l/4,0,.09*l,.2*l,.094*l,.05*l,'honey')
        b.block((k-1.5)*l/4,0,.03*l,.238*l,.092*l,.03*l,'3f7f6b')
    return b


group('08  •  Stan österut')
town.reserve(*AF[:2],9.4,4.2,AF[2])
town.reserve(11.6,14.6,6.,2.4,0.)
# Left to right as they stand from north-east to south.
for u,top,h,w,l in ((-13.8,.472,3.5,2.7,.9),(-12.2,.4695,3.,2.1,.9),(-13.,.4745,1.2,2.6,1.2)):
    town.put(bd.skyscraper(h,w,l,style='slab',tone='d9ddd6',storey=.24,pitch=.26,lit=.5),*on(u,top),.16)
town.put(bd.church(6.,1,wall='redbrick',trim='stone',roof='slate',cap='copper',head='needle',slim=.86,nave=.66),*on(-10.9,.474),-.5,flood=.3)
town.put(bd.tower(3.4,1.1,wall='redbrick',head='dome',cap='copper',top=1.24,sides=16,storeys=3,clock=False,share=.62),*on(-9.1,.4665),.2,flood=.22)
for u,top,w,l,floors,turn in ((-8.3,.463,2.6,.8,4,.3),(-6.9,.4655,2.2,.8,3,.3),(-7.1,.4622,1.,1.,7,.3),(-5.8,.463,2.,.8,4,.3),(-9.9,.4625,2.4,.8,3,.3)):
    town.put(campus(w,l,floors),*on(u,top),turn)
town.put(stadshallen(),*on(13.6,.489),-.2,flood=.12,scale=.9)
town.avenue([on(4.6,.497),on(5.,.479),on(5.8,.468),on(6.4,.462)],1.05)


def quarters(x, d):
    """The old town, then villas and gardens, slabs of the sixties and workshops at the edge."""
    u, top = x*lens.scale(d,town.base(d)), lens.see(x,d,town.base(d))[1]
    pick = town.rng.choice
    if -11. < u < -5.2 and top < .482:
        return pick(('park','villas'))
    if top > .487:
        return 'old'
    if top > .476:
        return pick(('old','quarter','villas') if u > 0 else ('villas','villas','quarter','park'))
    if u > 12.5:
        return pick(('industry','villas','estate','copse'))
    return pick(('estate','estate','villas') if 0 < u < 9.5 else ('villas','villas','estate','park','copse'))


town.fill(kinds=quarters,walls=('f3e2bd','e7b98a','d98f6c','f4ecdd','b8573f','c96a4c','dcc39a'),
          roofs=('b4573f','a24a37','c0654a','8c4437','6a5a5c'),old=('gable','gable','gabled'),
          lamps=5,lit=.34,slabs=(3,3,4,6),leafy=1.1,apron=.5,trees=('4d6638','6b8245','3c5736','87954a'))
town.stats()

group('08  •  Vångar utanför Lund')
PLAIN = 75.
slatt = bd.plain('Skåneslätten',9,near=PLAIN,far=168.,level=town.base(PLAIN)-.05,top=.4105,turn=.3,cell=(19.,7.),paint=PLAIN-9,
                 haze=(.07,.26),sky=.04,fill=False)


def out(u, top):
    return slatt.spot(u,top)


slatt.put(ess(9.5),*out(-19.3,.4243),-.05,haze=.12)
slatt.put(max_iv(1.65),*out(-18.4,.4372),0.,haze=.1)
slatt.put(water_tower(1.3),*out(-16.9,.4335),0.,haze=.08)
# The tram runs from the campus out to the two laboratories.
slatt.avenue([out(-6.4,.4565),out(-9.4,.4465),out(-12.6,.4405),out(-15.6,.4345),out(-18.4,.4305)],.6,trees=False)
slatt.put(tram(1.9),*out(-9.95,.4452),2.62,haze=.04)
for u,top,h in ((-6.7,.4365,1.8),(4.7,.4265,1.75),(7.,.4445,2.3),(16.9,.4345,2.)):
    slatt.put(village_church(h),*out(u,top),-.5,haze=.08,flood=.3)
wind = Random(48)
for u,top,h in ((12.6,.4215,4.),(13.9,.4195,3.9),(15.2,.421,4.),(16.4,.4192,3.8),(-5.9,.4185,3.4),(-7.6,.418,3.4),(-9.1,.4188,3.4)):
    slatt.put(bd.turbine(h,angle=wind.uniform(0,2)),*out(u,top),.3,haze=.14)
for u,top in ((-8.,.4292),(-5.6,.4505),(-4.9,.43),(5.,.4495),(8.6,.4375),(8.3,.4235),(11.4,.4395),(13.2,.4515),(14.4,.432),(19.4,.446),(20.4,.426),(-15.4,.4475),(-20.8,.4485)):
    x, d = out(u,top)
    slatt.put(farm(wind.uniform(1.1,1.5)),x,d,wind.uniform(-.5,.5),haze=.12)
    # A row of pollard willows along the lane.
    way = wind.choice((-1,1))
    for k in range(9):
        slatt.tree(x+way*(1.1+.5*k),d-.5+.12*k,.17)
slatt.fill(kinds=lambda x,d: wind.choices(('field','copse','villas'),(.84,.1,.06))[0],paving='a89a63',lamps=0,glow=.12,leafy=.8,
           crops=('f0b41f','d9921f','74963a','f4c936','56862f','c79a2c','93a83c'),
           roofs=('b2583f','8c4c3a','74504a'),walls=('f4eee1','efe6d6','c9694c'))

group('07  •  Romeleåsen')
bd.hills('Skrylle',[(-31,.5),(-25,.34),(-20,.44),(-15,.5),(-11,.36),(-7,.2),(-2,.1),(3,.04),(31,.04)],d=176.,foot=.4102,haze=.24,seed=3,lights=10)
bd.hills('Romeleåsen',[(-31,.1),(-12,.22),(-5,.42),(0,.66),(4,.98),(7.5,1.4),(10,1.62),(13,1.54),(16,1.34),(20,1.),(25,.62),(31,.4)],
         d=190.,foot=.4102,haze=.4,woods=('3d5653','6f8a68'),rugged=.16,seed=8,lights=26)
bd.hills('Linderödsåsen',[(-31,.95),(-24,1.08),(-17,.9),(-10,1.12),(-4,.98),(3,.9),(12,.8),(31,.7)],d=208.,foot=.4102,haze=.62,seed=5)


group('11  •  Kyrkogatan')
grid_mesh('Road bed',16,30,lambda i,j:xyz(i*6-48,j*(90+NEAR)/30-90,-.004),'Gneiss flags')
cathedral()
university()
kings_house(-8.1,6.6,-.86)
paving()
cottages()
borgen()
palaestra(-22.4,11.6,.2)
market()
gardens(side_streets())
hollyhock_lane()
evening_walk()
square()
