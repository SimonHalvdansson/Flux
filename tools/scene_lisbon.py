"""Lisbon • a Remodelado climbing the calçada in Alfama.

The street follows a crest, then bends below the camera. The houses run
along the tracks and the neighbourhood slopes down towards the Tagus.
"""
from random import Random
from city_districts import District
from country_homes import Frame, finish
from hillside import aim_camera, bevel, foliage, key, moments

# Look down the hill from well above the crossing. The long lens keeps the
# church and the south bank legible behind the tram and its overhead wires.
incline = 16.1
range_to_square = 365
aim_camera(xyz(0,-range_to_square*cos(incline*pi/180),
               1.75+range_to_square*sin(incline*pi/180)),incline)
before_district = set(sc.objects)


def level(d):
    # Constant under the wheels. Vertical curves ease into straight grades
    # either side, all the way to the quays and the lower street.
    return (-.967-.088*(d+13)
            -.0057*(max(0,-13-d)**2-max(0,-33-d)**2)
            -.0024*(max(0,d)**2-max(0,d-10)**2))


class Pieces:
    """Batch the smaller fittings of each craft in their own local axes."""
    def __init__(self, point=xyz):
        self.pt = point
        self.vs, self.fs, self.ma, self.idx = [], [], {}, []

    def add(self, vs, fs, mat):
        base = len(self.vs)
        self.vs.extend(vs)
        self.fs.extend(tuple(base + i for i in f) for f in fs)
        self.idx.extend([self.ma.setdefault(mat, len(self.ma))] * len(fs))

    def face(self, pts, mat):
        self.add([self.pt(*p) for p in pts], [range(len(pts))], mat)

    def block(self, x, d, z, w, l, h, m):
        self.add([self.pt(x+i*w/2, d+j*l/2, z+k*h/2)
                  for k in (-1,1) for j in (-1,1) for i in (-1,1)],
                 [(0,2,3,1), (4,5,7,6), (0,1,5,4), (1,3,7,5), (3,2,6,7), (2,0,4,6)], m)

    def shaft(self, p1, p2, r, mat, tip=None, n=7):
        a, b = self.pt(*p1), self.pt(*p2)
        u = (b-a).normalized()
        v = u.orthogonal().normalized()
        w = u.cross(v)
        self.add([p+t*(v*cos(i*2*pi/n)+w*sin(i*2*pi/n))
                  for p,t in [(a,r), (b,r if tip is None else tip)] for i in range(n)],
                 [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
                 + [reversed(range(n)),range(n,2*n)], mat)

    def line(self, pts, r, m, n=6):
        for a,b in zip(pts, pts[1:]):
            self.shaft(a, b, r, m, n=n)

    def tuft(self, p, r, mat, aspect=1):
        # Loose, irregular facets catch slivers of sunlight along the eaves.
        v = self.pt(*p)
        t = rand(0, 1.57)
        self.add([v + Vector((cos(t+j*pi/2),sin(t+j*pi/2),rand(-.21,.21)*aspect))*r
                  for j in range(4)] + [v + up*(r*aspect*i) for i in (-.83,.97)],
                 [(j,(j+1)%4,5) for j in range(4)] + [((j+1)%4,j,4) for j in range(4)],mat)

    def finish(self, label, edge=0):
        if self.vs:
            ob = mesh(label, self.vs, self.fs, list(self.ma), False, self.idx)
            return bevel(ob, edge)


iron = surface('Lamp black', '253038', .33, .36)
bronze = surface('Bell brass', 'dc9755', .24, .59)
enamel = surface('Tram yellow', 'ffc707', .302, .08)
sunny = surface('Sunflower', 'ffdc16', .325, .08)
cream = surface('Old ivory', 'fff3d9', .37)
teak = surface('Varnished teak', '864426', .33, .08, ('462219',(3,3,12),.006))
frame = surface('Carriage red', '792c1d', .38, .27)
tin = surface('Canvas roof', 'a69584', .39, .18, ('6c5d55',(3,4,6),.009))
bulb = surface('Filament', 'ffe699', glow=8)
stop = surface('Marker light', 'ff6519', glow=2.75)
cabin = surface('Saloon interior', '7a4930', .21, .38, glow=.68)
saloon = surface('Saloon windows', 'eca45c', .26, .18, glow=1.36)
blinds = surface('Buttercup lamp', 'ffb651', glow=3.3)
steel = surface('Nickel rail', 'b4aea0', .21, .73)
ground = surface('Setts', '685b54', .45, .1, ('312e2d',(4,5,4),.022))

# Remodelado. The waist follows a rounded three-pane front. Place the
# undercarriage and side windows on the same incline as the rails.
front = -13
offset = -.34
tangent = .179
turn = atan2(tangent,1)
rail_head = .064
length = 11.4
# The original coachwork was drawn in a separate set of local units.
# Fit a 3.71 m clerestory and a 7.75 m body to this street's 3.8 m floors.
coach_scale = .54
stretch = 1.26
coach_middle = length/2
coach_axis = front+cos(turn)*coach_middle
coach_pivot = xyz(offset+sin(turn)*coach_middle,coach_axis,level(coach_axis)+rail_head)


def tram(x, l, z):
    l = coach_middle + stretch*(l-coach_middle)
    d = front + cos(turn)*l - sin(turn)*x
    return xyz(offset + sin(turn)*l + cos(turn)*x, d, level(front)-.088*(d-front)+z)


def nose(x):
    return .048*x*x + .18*(abs(x)/2.23)**8


def surround(x, end):
    return [(-x, length-end-.43)] + [(x*i/8, end+nose(2.23*i/8)) for i in range(-8,9)] + [(x,length-end-.43)]


def shell(label, profile, mat, radius=.022):
    rings = [surround(x,d) for x,d,z in profile]
    n = len(rings[0])
    vs = [tram(x,l,z) for ring,(_,_,z) in zip(rings, profile) for x,l in ring]
    fs = [tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))]
    for j in range(0,len(vs)-n,n):
        fs.extend((j+i,j+(i+1)%n,j+(i+1)%n+n,j+i+n) for i in range(n))
    return bevel(mesh(label,vs,fs,mat),radius)


group('09  •  Ascending tram')
before_coach = set(sc.objects)
shell('Skirt', [(2.13,.09,1.05), (2.2,.03,1.34), (2.2,.03,3.28)], enamel, .055)
shell('Saloon', [(2.09,3.7,3.27), (2.09,3.7,5.76)], cabin)
shell('Clerestory', [(2.3,-.075,5.74), (2.31,-.09,6.16), (2.15,.06,6.34)], cream, .047)
shell('Cambered roof', [(2.37,-.14,6.28), (2.26,-.12,6.42), (1.76,.28,6.73),
                         (1.02,.63,6.84), (.46,.82,6.87)], tin, .041)
group('10  •  Brass and coachwork')
shell('Bumper', [(2.1,.041,.8), (2.19,-.025,.91), (2.2,-.04,1.16)], frame)
shell('Rub strip', [(2.22,-.022,1.15), (2.22,-.022,1.56)], sunny)
shell('Window ledge', [(2.23,-.045,3.21), (2.23,-.045,3.34)], frame)
shell('Sill', [(2.23,-.045,3.31), (2.23,-.045,3.43)], cream)
shell('Cantrail', [(2.39,-.17,6.21), (2.39,-.17,6.32)], iron)
shell('Rain gutter', [(2.22,-.02,1.53), (2.22,-.02,1.59)], enamel)

car = Pieces(tram)
car.block(0,5.5,.77,3.42,10.54,.66,iron)
for z, d in ((.29,-.48),(.47,-.37),(.67,-.26)):
    car.block(0,d,z,2.73,.092,.079,frame)
for x in (-1.25,0,1.25):
    car.shaft((x,-.49,.23),(x,-.18,.78),.053,frame)
    car.shaft((x,-.24,.73),(x,.5,.82),.043,iron)
for sign in (-1,1):
    for y in (3.09,7.98):
        axle = rail_head+.61
        rod(tram(sign*.91,y,axle),tram(sign*1.22,y,axle),.61,iron,n=28)
        rod(tram(sign*1.21,y,axle),tram(sign*1.24,y,axle),.42,'534e41',n=20)
    car.block(sign*1.83,5.6,.72,.13,8.48,.16,iron)
    car.block(sign*2.18,5.5,2.1,.06,9.9,.085,sunny)
    car.block(sign*2.061,1.25,4.53,.101,1.95,2.32,teak)
    car.block(sign*2.062,6.371,4.53,.106,8.44,2.32,cabin)
    car.block(sign*2.084,.472,4.54,.174,.178,2.47,cream)
# Pair of folding doors with a narrow footboard.
for d in (1.33,10.04):
    car.block(2.21,d,3.27,.092,1.65,4.52,teak)
    car.block(2.48,d,.84,.57,1.76,.12,iron)
    car.block(2.49,d,.91,.54,1.74,.043,steel)
    for sign in (-1,1):
        car.block(2.263,d+sign*.381,4.45,.042,.61,1.86,cabin)
        car.block(2.276,d+sign*.381,2.17,.044,.62,1.88,frame)
        car.shaft((2.39,d+sign*.76,1.09),(2.39,d+sign*.76,4.63),.04,bronze)

# Transoms, sash windows and reflection strips.
for i in range(7):
    l = 2.2+(i+.5)
    car.block(2.13,l,4.57,.12,.97,2.25,teak)
    car.block(2.205,l,4.56,.05,.84,2.06,saloon)
    car.block(2.241,l,5.22,.05,.81,.44,'aa794b' if i%3 else 'b58161')
    if i in (0,1,3,6):
        # Heads and shoulders in silhouette, inside the brass mullions.
        h=4.267+.21*sin(5*i)
        car.face([(2.239,l-.349,3.516),(2.239,l+.349,3.516),(2.239,l+.283,h-.207),
                  (2.239,l+.178,h-.128),(2.239,l-.178,h-.128),(2.239,l-.283,h-.207)],'513632')
        car.shaft((2.24,l-.039,h+.021),(2.251,l-.039,h+.021),.209,'493031',n=9)
    car.block(2.25,l-.5,4.61,.092,.095,2.36,cream)
    car.block(2.26,l,4.96,.075,.98,.061,bronze)
    car.block(2.26,l+.32,4.32,.026,.043,1.12,'976749')
    car.block(2.221,l,5.815,.052,.68,.12,iron)
    for j in (-1,0,1):
        car.block(2.25,l+j*.18,5.81,.035,.045,.115,cream)

# Visible through lightly reflective flat panes, the cab has a timber
# partition, handrails, sprung seats and an overhead luggage rack.
for sign in (-1,1):
    car.block(sign*1.393,2.63,4.517,1.338,.129,2.38,teak)
    car.block(sign*1.394,2.51,4.623,1.083,.145,1.808,cabin)
    car.block(sign*.571,2.53,4.521,.101,.159,2.36,teak)
    car.shaft((sign*.673,2.046,3.274),(sign*.673,2.046,5.699),.042,bronze)
    car.shaft((sign*1.604,1.595,3.269),(sign*1.604,1.595,5.682),.036,bronze)
    car.block(sign*1.852,1.426,4.74,.111,.177,.604,blinds)
    car.block(sign*1.851,1.43,5.087,.206,.241,.102,bronze)
    car.block(sign*1.851,1.43,4.392,.206,.241,.102,bronze)
    for x in (.893,1.67):
        car.block(sign*x,2.31,3.751,.526,.143,.871,'472b21')
        car.block(sign*x,2.227,3.769,.482,.04,.748,'784738')
        car.shaft((sign*(x-.214),2.237,4.139),(sign*(x+.214),2.237,4.139),.036,bronze)
    for j in range(5):
        car.block(sign*1.331,2.402,5.066+j*.096,1.134,.052,.056,teak)
car.block(0,2.506,5.391,1.23,.154,.378,teak)
car.block(0,2.414,5.391,1.062,.066,.279,blinds)
car.block(0,.489,3.519,1.006,.394,.265,iron)
car.shaft((.031,.437,3.637),(.043,.687,3.856),.067,bronze)
car.shaft((-.243,.687,3.856),(.213,.687,3.856),.039,teak)
car.shaft((-1.86,1.678,5.208),(1.86,1.678,5.208),.027,bronze)
for x in (-1.236,-.452,.488,1.146):
    car.line([(x,1.678,5.206),(x,1.674,4.913),(x-.092,1.674,4.732),
              (x+.092,1.674,4.732),(x,1.674,4.913)],.014,'685134')

def pane(u, v, z):
    return tram(u,nose(u)+v,z)


for i in (-1,0,1):
    x = i*1.406
    sash = Pieces(pane)
    sash.face([(x-.642,-.026,3.501),(x+.642,-.026,3.501),
               (x+.642,-.026,5.741),(x-.642,-.026,5.741)],glazing)
    sash.block(x,-.039,5.638,1.317,.109,.124,teak)
    sash.block(x,-.026,3.524,1.328,.123,.171,teak)
    sash.block(x,-.064,3.609,1.32,.095,.039,bronze)
    sash.block(x,-.023,4.964,1.24,.067,.064,teak)
    for s in (-1,1):
        sash.block(x+s*.573,-.027,4.568,.098,.138,2.174,teak)
        sash.block(x+s*.52,-.072,4.572,.027,.033,2.091,bronze)
        sash.block(x+s*.68,.012,4.57,.134,.162,2.43,cream)
        sash.block(x+s*.396,-.107,3.504,.078,.031,.037,bronze)
    if i:
        sash.block(x,-.027,4.558,.052,.107,2.025,teak)
    else:
        sash.shaft((x-.431,-.116,3.563),(x+.134,-.116,4.365),.021,iron)
        sash.shaft((x-.152,-.122,4.365),(x+.415,-.122,4.365),.022,iron)
        sash.shaft((x-.432,-.094,3.564),(x-.432,-.148,3.564),.052,iron)
    sash.finish('Mahogany sash',.011)
    for j in range(9):
        a,b = x-.67+j*.149, x-.67+(j+1)*.149
        za = 5.587+.097*(1-((a-x)/.67)**2)
        zb = 5.587+.097*(1-((b-x)/.67)**2)
        car.face([(a,nose(a)-.05,za),(b,nose(b)-.05,zb),(b,nose(b)-.05,5.84),
                  (a,nose(a)-.05,5.84)], cream)
        car.shaft((a,nose(a)-.064,za),(b,nose(b)-.064,zb),.027,bronze)
for x in (-2.11,-1.41,1.41,2.11):
    car.block(x,nose(x)+.012,2.375,.043,.086,1.61,'e5a117')
    for z in (1.68,3.08):
        car.shaft((x,nose(x),z),(x,nose(x)-.05,z),.032,bronze)
# Coach trim, step lighting and the central coupler.
for x in (-1.756,1.756):
    car.shaft((x,nose(x)-.039,2.761),(x,nose(x)-.074,2.761),.062,bronze)
    car.line([(x,nose(x)-.037,2.866),(x,nose(x)-.117,2.81),
              (x,nose(x)-.117,2.465),(x,nose(x)-.03,2.422)],.022,bronze)
for j in range(-6,7):
    x = j*.318
    car.shaft((x,nose(x)-.047,.956),(x,nose(x)-.082,.956),.034,bronze)
car.block(0,-.074,.937,.301,.123,.182,iron)
car.shaft((0,-.122,.921),(0,-.394,.845),.079,iron)
car.shaft((0,-.373,.848),(0,-.451,.826),.117,bronze)
for x in (-1.34,1.34,0):
    y = nose(x)-.012
    z,r = (1.374,.134) if x else (2.074,.351)
    for d,scale,m in ((-.055,1.11,iron),(-.106,1,bronze),(-.137,.838,iron),(-.148,.779,cream),(-.161,.664,bulb if not x else stop),(-.182,.344,bulb)):
        rod(tram(x,y,z),tram(x,y+d,z),r*scale,m,n=32)
lamp('Headlamp',tram(0,-.37,2.08),39*coach_scale**2,.36*coach_scale,'ffca6c')
lamp('Pool of light',tram(0,-.55,2.07),570*coach_scale**2,1.1*coach_scale,'ffb15d',tram(-.81,-6,.07))
car.block(0,5.38,6.939,3.16,8.41,.383,iron)
car.block(0,5.38,7.21,3.32,8.64,.17,tin)
car.block(0,1.1,6.9,2.24,.37,.56,cream)
car.block(0,.905,6.94,1.88,.047,.32,iron)
# Mount the 28 above the camber so the roof doesn't cut through both
# lower strokes when seen from the elevated camera.
board = 7.08
car.block(0,.38,board,1.53,.29,.929,cream)
car.block(0,.203,board,1.391,.09,.799,iron)
for x in (-.292,.292):
    for z in (-.281,0,.281):
        car.block(x,.137,board+z,.418,.055,.076,cream)
    for sign in (-1,1):
        car.block(x+.173*sign,.136,board+.14*sign,.072,.059,.281,cream)
        if x>0:
            car.block(x-.173*sign,.136,board+.14*sign,.072,.059,.281,cream)
for j in range(5):
    car.block(1.605,2.04+j*1.59,6.95,.05,1.04,.22,bronze)
for j in (-1,1):
    car.shaft((j*1.1,3.15,7.31),(j*.93,3.15,7.56),.09,iron)
car.block(0,3.15,7.58,2.16,.41,.12,iron)
car.shaft((2.169,1.812,5.868),(2.596,1.526,5.868),.037,iron)
car.shaft((2.596,1.526,5.868),(2.596,1.526,5.441),.029,iron)
car.block(2.599,1.529,5.363,.232,.139,.33,iron)
car.block(2.599,1.446,5.372,.166,.041,.243,steel)
car.shaft((0,1.134,7.222),(0,1.134,7.511),.181,bronze,.063)
car.shaft((0,1.134,7.522),(0,1.134,7.585),.071,iron)
for j in range(7):
    car.block(1.516,1.947+j*1.041,7.302,.054,.918,.051,'4b4541')
for x in (-1.21,1.21):
    car.shaft((x,.831,6.849),(x,10.103,6.849),.019,'594c42')
# The driver leans towards the controller under the split front sash.
car.shaft((0,1.32,3.28),(.044,1.177,4.249),.427,'203945',.486,n=10)
car.shaft((.024,1.133,4.187),(.018,1.087,4.744),.246,'c47b50',.28,n=10)
car.shaft((.018,1.087,4.597),(.018,1.087,4.816),.305,'173444',.332,n=10)
car.block(0,.861,4.616,.581,.347,.062,iron)
for s in (-1,1):
    car.line([(.405*s,1.137,4.161),(.51*s,1.061,3.769),(.191*s,.675,3.836)],.142,'203945')
    car.shaft((s*.19,.741,3.836),(s*.174,.581,3.882),.115,'cb8c64')
# Short brass guard and a pair of corner lamps pick out the yellow bow.
for s in (-1,1):
    car.shaft((s*1.964,.126,1.83),(s*1.964,.126,3.147),.036,bronze)
    car.shaft((s*1.946,.133,2.558),(s*1.946,.026,2.558),.102,blinds)
car.finish('Tram • details',.016)
lamp('Remodelado • vestibule',tram(0,1.321,5.302),35*coach_scale**2,.531*coach_scale,'ffc471')
for ob in set(sc.objects)-before_coach:
    ob.location = coach_pivot+coach_scale*(ob.location-coach_pivot)
    if ob.type == 'MESH':
        ob.scale *= coach_scale

# A double bend in granite cobbles. The rail heads are continuous polished
# bands above a dark groove. The stone courses follow the curves.
def centre(d):
    if d < front:
        bend = min(1, max(0,(-d-38)/48))
        return offset + 1.87*sin(.096*(d-front)) + 12*bend*bend*(3-2*bend)
    return offset + (d-front)*tangent - .012*(max(0,d+2)**2-max(0,d-21)**2)


def rail(x,d,z):
    # Measure gauge perpendicular to the tangent, even in the double bend.
    slope = (centre(d+.01)-centre(d-.01))/.02
    return xyz(centre(d)+x*sqrt(1+slope*slope),d,level(d)+z)


def curb(d):
    return 3.35+.61*(1-exp(-(max(0,-d-3)/8)**2))


def square(x,d,z):
    return xyz(x,d,level(d)+z)


def path(s,d):
    return centre(d)+s*curb(d)


def cobble(batch, xa, xb, xc, xd, d, e, z, m):
    # chamfered upper face, shared bottom concealed by mortar
    a = min(.04, (xb-xa)*.17)
    batch.add([batch.pt(x, y, z+dz) for x,y,dz in [
        (xa,d,-a), (xb,d,-a), (xd,e,-a), (xc,e,-a),
        (xa+a,d+a,0), (xb-a,d+a,0), (xd-a,e-a,0), (xc+a,e-a,0)]],
        [(4,5,6,7),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)], m)


stones = Random(421)


def sett(batch, a, b, d, e, z, m):
    # Weathered edges follow the curve of each course. Stagger the joints
    # and give the polished stone crowns a little individual camber.
    r = min(.124,(b-a)*curb(d)*.341)
    x0,y0 = path(a,d)+.01,path(a,e)+.01
    x1,y1 = path(b,d)-.01,path(b,e)-.01
    outline = [(x0+r,d),(x1-r,d),(x1,d+r),(y1,e-r),
               (y1-r,e),(y0+r,e),(y0,e-r),(x0,d+r)]
    dx = stones.uniform(-.02,.02)
    dy = stones.uniform(-.013,.013)
    u,v = (x0+y0+x1+y1)/4,(d+e)/2
    slope = stones.uniform(-.073,.073)
    vs = [batch.pt(x,y,z-.059) for x,y in outline]
    vs += [batch.pt(u+(x-u)*.825+dx,v+(y-v)*.831+dy,z+slope*(y-v)) for x,y in outline]
    batch.add(vs,[(k,(k+1)%8,(k+1)%8+8,k+8) for k in range(8)]+[range(8,16)],m)


group('09  •  Street grade')
street_start = -121
courses = 344
base = Pieces(square)
for i in range(courses):
    d = street_start+i*.46
    base.face([(-72,d,-.043),(72,d,-.043),(72,d+.46,-.043),(-72,d+.46,-.043)],ground)
base.finish('Setts • mortar')
group('11  •  Calçada')
road = Pieces(square)
setts = [surface('Granite %s'%i,c,.173+i*.023,.12) for i,c in enumerate(
    ('685f61','746d67','918274','655c59','9b8c7c','8a7a6a','737479','645e5c'))]
limestone = [surface('Limestone %s'%i,c,.56) for i,c in enumerate(
    ('e4d3b7','d3bfa7','ecd6bc','c7b7a8','ceb69d'))]
basalt = ['645c56','635c59','726762']
for j in range(courses):
    d, e = street_start+j*.46, street_start+(j+1)*.46
    n = round(curb(d+.23)*4.31)
    edges = [0] + [(k+.5*(j%2)+stones.uniform(-.102,.102))/n for k in range(1,n)]+[1]
    for a,b in zip(edges,edges[1:]):
        sett(road,2*a-1,2*b-1,d,e-.01,rand(-.011,.009),choose(setts))
    for sign in (-1,1):
        a,b = path(sign,d),path(sign,e)
        road.face([(a,d,.156),(b,e,.156),(72*sign,e,.156),(72*sign,d,.156)],'a89988')
        road.face([(a,d,-.08),(b,e,-.08),(b,e,.158),(a,d,.158)],'a19281')
        if j%2 == 0:
            c = path(sign,e+.46)
            l,r = sorted((a,a+sign*.47))
            s,t = sorted((c,c+sign*.47))
            cobble(road,l,r,s,t,d,e+.435,.218,choose(limestone))
        width = min(44,10+int(2.3*max(0,min(-d-14,d+66))))
        for k in range(width):
            l,r = sorted((a+sign*(.49+k*.377),a+sign*(.85+k*.377)))
            s,t = sorted((b+sign*(.49+k*.377),b+sign*(.85+k*.377)))
            black = k % 12==0 or abs((k%12)-5.5-2.06*sin(.266*j))<1.13
            cobble(road,l,r,s,t,d,e-.016,.18,choose(basalt if black else limestone))
road.finish('Calçada portuguesa • basalt in limestone')
tracks = Pieces(rail)
for sign in (-1,1):
    for x,w,z,m in [(1.097,.302,.031,iron),(1.143,.128,rail_head,steel),(.986,.043,.052,'c69763')]:
        for i in range(375):
            d = street_start + i*.4
            a,b = sign*x*coach_scale-w*.36,sign*x*coach_scale+w*.36
            tracks.face([(a,d,z),(b,d,z),(b,d+.4,z),(a,d+.4,z)],m)
            if m==steel:
                tracks.face([(a-.018,d,.036),(a,d,z),(a,d+.4,z),(a-.018,d+.4,.036)],steel)
                tracks.face([(b,d,z),(b+.018,d,.036),(b+.018,d+.4,.036),(b,d+.4,z)],steel)
tracks.finish('Grooved rails')

# Street at the foot of the stairs. Let the paving of the square overlap
# the return kerb, with a band of darker cobbles along the crossing.
lane = Pieces(square)
for k in range(27):
    d = -59.18+k*.363
    for sign in (-1,1):
        a = path(sign,d)+sign*4.26
        b = path(sign,d+.359)+sign*4.26
        lane.face([(a,d,.162),(b,d+.359,.162),(61*sign,d+.359,.162),
                   (61*sign,d,.162)],choose(basalt if 6<=k<19 else limestone))
lane.finish('Largo • travessa')

# Warm limewash, tile, stone and painted joinery.
plinth = surface('Lioz', 'e4ceb4', .64, texture=('ad8c70',(2,2,4),.022))
mould = surface('Carved limestone', 'fff2d8', .58, texture=('d2b597',(4,4,4),.018))
plaster = surface('Limewash', 'ffe8c6', texture=('d8bda0',(3,3,3),.041))
ochre = surface('Gamboge', 'ffcc6f', texture=('da883a',(2,2,3),.051))
rose = surface('Salmon pink', 'ffc8ac', texture=('cc6c5d',(1.2,1,2),.044))
glaze = surface('Azulejos', 'e2ebed', .32, texture=('b3c4cd',(4,4,3),.008))
ink = surface('Cobalt', '103e94', .32)
wash = surface('Frit', '2e6aa7', .42)
terracotta = surface('Barrel tile', 'b9542d', texture=('732c16',(3,4,2),.01))
roof_tiles = city_bond(terracotta.copy(),course=.157)
tile_clay = [terracotta,'c7704b','a2452e','cb5631','d66a39','b94d2c']
olive = surface('Shutter green', '275849', .34)
lit = surface('Lamp-lit apartments', 'e78630', .225, .24, glow=1.14)
warm = surface('Candle-lit apartments', 'b56623', .26, .28, glow=.76)
shade = surface('Shaded apartments', '345167', .23, .27)
linen = surface('Voile curtains', 'e4bc97', .52, texture=('b18158',(9,12,.34),.004), glow=.395)
rosewood = surface('Cedar', '592c18', .43)
greens = ['30481b','5f771e','66822a','405125','578427','79982f','375122']
geranium = ['cf102a','ff1f29','ff4654','d9173d','f4474d','ffb58c']
purple = ['e11b99','f71c9a','ff64bc','eb0875','df2180','b1006f','cc1888','ff5bb9']


def flowers(p, x, d, z, count, radius=.09, petals=geranium):
    for i in range(count):
        a = i*2.4
        u, v = x+radius*1.14*cos(a), d+radius*1.39*sin(a)
        h = z+rand(-.58,.71)*radius
        p.tuft((u,v,h),rand(.67,1.42)*radius,choose(greens),rand(.55,1.73))
        if i%2:
            p.tuft((u,v-.046,h+radius*.88),rand(.49,.97)*radius,choose(petals))


def pattern(tiles, u0, u1, lo, hi):
    # A repeated cobalt quatrefoil on glazed white tiles. Separate decoration
    # planes keep the edge of each painted petal sharp at oblique angles.
    n = round((u1-u0)/1.067)
    dx, dz = (u1-u0)/n, 1.067
    def mark(shape, shift, color):
        tiles.face([(x+i*dx,y+shift,z+j*dz) for i,j in shape],color)
    for row in range(int((hi-lo)/dz)):
        z, y = hi-(row+.5)*dz, -.016
        for j in range(n):
            x = u0+(j+.5)*dx
            mark([(0,-.48),(.48,0),(0,.48),(-.48,0)],0,ink)
            mark([(0,-.38),(.38,0),(0,.38),(-.38,0)],-.002,glaze)
            for sx in (-1,1):
                for sz in (-1,1):
                    mark([(sx*i,sz*k) for i,k in ((.146,.495),(.495,.133),(.495,.495))],0,wash)
                    mark([(sx*i,sz*k) for i,k in ((0,.04),(.17,.03),(.233,.233),(.03,.17))],-.004,ink)
            mark([(0,-.069),(.067,0),(0,.069),(-.067,0)],-.005,wash)


def arc(x, v, z, r, h, a=0, b=pi, count=16):
    return [(x+r*cos(a+(b-a)*j/count),v,z+h*sin(a+(b-a)*j/count)) for j in range(count+1)]


def doorway(p, x, sill, w, h):
    rise = w*.91
    z = sill+h-rise
    for m,v,f in ((mould,-.15,1.24),(iron,-.195,1.02),(olive,-.207,.94)):
        p.block(x,v+.033,(z+sill)/2,w*f,.066,z-sill,m)
        p.face(arc(x,v,z,w*f/2,rise*f),m)
    for i in range(11):
        a, b = i*pi/11+.008,(i+1)*pi/11-.008
        p.face(arc(x,-.24,z,w*.625,rise*1.25,a,b,3)+arc(x,-.24,z,w*.518,rise*1.03,b,a,3),plinth)
    for s in (-1,1):
        p.block(x+s*w*.565,-.18,z,.177,.194,.126,plinth)
        p.block(x+s*w*.213,-.237,(z+sill)*.5,w*.342,.051,z-sill-.16,'173735')
        p.block(x+s*w*.213,-.275,(z+sill)*.5,w*.298,.046,z-sill-.26,olive)
        p.block(x+s*w*.213,-.311,sill+.91,w*.33,.04,.09,'254439')
        p.shaft((x+s*w*.062,-.275,sill+1.3),(x+s*w*.062,-.357,sill+1.3),.064,bronze)
        for k in range(3):
            p.shaft((x,-.232,z),(x+s*w*.44*cos(.51*k),-.234,z+rise*.91*sin(.51*k)),.025,iron)
    p.block(x,-.22,z,w,.124,.106,teak)
    p.block(x,-.294,sill,w*1.28,.55,.164,mould)
    p.block(x,-.439,sill-.14,w*1.35,.818,.139,plinth)
    p.block(x,-.417,sill-.89,w*1.34,.813,1.399,plinth)


def balcony(p, flowers_p, x, sill, w, planted):
    width = w+.51
    p.block(x,-.427,sill-.064,width,.846,.156,mould)
    p.block(x,-.388,sill-.178,width-.12,.78,.083,plinth)
    n = max(7, int(width/.152))
    for s in (-1,1):
        u = x+s*(width/2-.13)
        p.block(u,-.362,sill-.329,.125,.593,.202,plinth)
        p.shaft((u,-.704,sill-.21),(u,-.057,sill-.714),.079,iron)
        for j in range(4):
            v = -.221-j*.194
            p.shaft((x+s*width/2,v,sill),(x+s*width/2,v,sill+1.184),.027,iron)
        p.shaft((x+s*width/2,-.854,sill+1.187),(x+s*width/2,0,sill+1.187),.037,iron)
    for z in (.165,.926,1.18):
        p.block(x,-.83,sill+z,width+.079,.065,.063,iron)
    for j in range(n+1):
        u = x-width/2+width*j/n
        p.block(u,-.83,sill+.611,.027,.045,1.203,iron)
        p.block(u,-.837,sill+.936,.042,.071,.083,bronze)
        if j<n:
            p.line([(u,-.84,sill+.55),(u+width/n*.5,-.84,sill+.18),
                    (u+width/n,-.84,sill+.55),(u+width/n*.5,-.84,sill+.91),
                    (u,-.84,sill+.55)],.014,iron,n=4)
    if planted:
        for j in (-1,0,1):
            p.shaft((x+j*.417,-.608,sill+.085),(x+j*.417,-.608,sill+.584),.178,terracotta,.268,n=11)
            flowers(flowers_p,x+j*.417,-.599,sill+.708,21,.155)
        p.block(x,-.798,sill+1.125,width*.93,.249,.238,olive)
        for j in range(18):
            u = x+(j/17-.5)*width
            flowers(flowers_p,u,-.85,sill+1.31+rand(-.031,.19),15,.136)
            if j%4==0:
                for k in range(6):
                    flowers(flowers_p,u,-.96,sill+1.21-k*.096,3,.071)


def french_window(p, flowers_p, x, sill, w, h, railing, planted, shutters, glass):
    z = sill+h/2
    p.block(x,-.067,z,w+.243,.132,h+.312,mould)
    p.block(x,-.14,z,w+.033,.069,h+.106,rosewood)
    p.block(x,-.179,z,w-.06,.041,h-.08,glass)
    for s in (-1,1):
        p.block(x+s*(w/2+.07),-.138,z,.072,.132,h+.22,plinth)
        p.block(x+s*(w/2-.032),-.189,z,.066,.07,h,cream)
        if shutters:
            u = x+s*w*.792
            p.block(u,-.127,z,w*.326,.12,h,olive)
            p.block(u,-.194,z,w*.249,.022,h*.92,'132d2e')
            for k in range(14):
                p.block(u,-.216,z+(k-6.5)*h/15,w*.266,.052,.101,olive)
    # Thin drapes taper towards their ties and fall across the lower sash.
    for s in (-1,1):
        edge = x+s*w*.443
        for k in range(3):
            g = (linen,warm if glass==lit else '795743',linen)[k]
            u0 = edge-s*w*.067*k
            u1 = edge-s*w*.026*k
            v = -.203-k*.0017
            p.face([(u0,v,z+.478*h),(u0-s*w*.067,v,z+.478*h),
                    (u1-s*w*.026,v,z-.095*h),(u1,v,z-.095*h)],g)
            p.face([(u1,v,z-.095*h),(u1-s*w*.026,v,z-.095*h),
                    (u0-s*w*.035,v,z-.474*h),(u0,v,z-.474*h)],g)
        p.block(edge-s*.051,-.212,z-.095*h,.116,.018,.049,bronze)
    p.face([(x+i*w*.43,-.216,z+j*h*.471) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],glazing)
    p.block(x,-.209,z,.103,.049,h,teak)
    p.block(x,-.244,z,.058,.061,h,cream)
    for pos in (-.5,-.17,.196,.5):
        p.block(x,-.222,z+h*pos,w,.04,.081,teak)
        p.block(x,-.247,z+h*pos,w,.05,.043,cream)
    p.block(x,-.107,sill+h+.149,w+.438,.227,.154,mould)
    p.block(x,-.12,sill+h+.276,w+.278,.184,.088,plinth)
    if railing:
        balcony(p,flowers_p,x,sill,w,planted)
    else:
        p.block(x,-.148,sill-.079,w+.352,.299,.142,mould)
        if planted:
            p.block(x,-.29,sill+.068,w+.07,.3,.242,terracotta)
            for j in range(12):
                flowers(flowers_p,x+(j/11-.5)*w,-.329,sill+.286+rand(-.063,.078),9,.098)


def hipped_roof(p, a, b, length, top):
    # Four pitches, a mitred ridge, and rows of overlapping canal tiles.
    v0, v1, mid = -.587, 5.94, 2.676
    lo, hi = top+.106, top+1.361
    inset = (b-a)*min(.308,3/length)
    left, right = a+inset,b-inset
    ridge_a, ridge_b = (left,mid,hi),(right,mid,hi)

    def pitch(points):
        # The two sides of the street use mirrored building axes.
        vs = [p.pt(*point) for point in points]
        if (vs[1]-vs[0]).cross(vs[2]-vs[0]).z < 0:
            vs.reverse()
        p.add(vs,[range(len(vs))],roof_tiles)

    for near in (v0,v1):
        pitch([(a,near,lo),(b,near,lo),ridge_b,ridge_a])
        p.shaft((a,near,lo),ridge_a,.133,terracotta,n=10)
        p.shaft((b,near,lo),ridge_b,.133,terracotta,n=10)
    for end,ridge in ((a,ridge_a),(b,ridge_b)):
        pitch([(end,v0,lo),(end,v1,lo),ridge])
    p.shaft(ridge_a,ridge_b,.156,'d67b4a',n=11)
    # On the front pitch the barrels project slightly past the stone fascia.
    count = round(length/.252)
    for i in range(count):
        u = a+(b-a)*(i+.5)/count
        extent = min(1,(u-a)/inset,(b-u)/inset)
        for k in range(8):
            start,stop = k/8,min((k+1)/8+.018,extent)
            if start>=stop: break
            def pos(t):
                return (u,v0+(mid-v0)*t,lo+(hi-lo)*t+.024)
            p.shaft(pos(start),pos(stop),.124,choose(tile_clay),.091,n=8)
            if k==0:
                p.shaft(pos(-.005),pos(-.009),.085,'7b3520',n=8)
    if length > 15:
        u = (a+b)*.5
        p.block(u,mid,hi+.227,.234,.619,.822,plaster)
        p.block(u,mid,hi+.618,.277,.71,.086,mould)
        for v in (-.175,.175):
            p.shaft((u,mid+v,hi+.651),(u,mid+v,hi+.944),.129,terracotta,.103,n=8)


def stone_bands(p, mid, span, z0, top):
    p.block(mid,-.047,z0-4.248,span,.105,10.96,plinth)
    p.block(mid,-.081,z0+1.227,span,.179,.171,mould)
    for dz,w,h,mat in ((-.383,.228,.181,plinth),(-.194,.359,.249,mould),
                       (-.023,.47,.131,plinth),(.071,.559,.095,cream)):
        p.block(mid,-w/2+.017,top+dz,span+.137*w,w,h,mat)


def corner_windows(side, wall, span, z0, stories, floor_h, title):
    # The two nearest houses turn the corner into a side street. Carry the
    # stone courses around the return, with narrower sashes facing down it.
    def end(u,v,z):
        return wall(span-v,u,z)
    p, f = Pieces(end), Pieces(end)
    top = z0+stories*floor_h
    stone_bands(p,3,6,z0,top)
    for i in range(int((top-z0+2)/.799)):
        p.block(.107,-.071,z0-1.68+i*.799,.209,.15,.779,mould)
    for i in range(3):
        u = 1.093+i*1.934
        for j in range(stories):
            ledge = i==0 and j>0 and (j+(side>0))%2==0
            sill = z0+(.185+j)*floor_h
            h = .586*floor_h
            if ledge:
                sill -= .37
                h += .37
            french_window(p,f,u,sill,1.054,h,ledge,i==0 and j%3!=1,
                          not ledge,choose([lit,shade,warm,shade]))
    p.finish(title+' • side street')
    f.finish(title+' • flower boxes')


facades = []


def frontage(side, x0, x1, da, db, stories, floor_h, bays, paint, title, entry=0, corner=False):
    # Run the bays along the street, with balconies normal to the wall.
    # This keeps the windows, tiles and roof ridges square from other angles.
    facades.append((side,x0,x1,da,db))
    span = sqrt((x1-x0)**2+(db-da)**2)
    ux,ud = (x1-x0)/span,(db-da)/span
    def depth(u):
        return da+ud*u
    def wall(u,v,h):
        return xyz(side*(x0+ux*u-ud*v),depth(u)+ux*v,h)
    a,b,mid = 0,span,span*.5
    z0 = level(da*.72+db*.28)+.212
    top = z0+stories*floor_h
    shade_street = side < 0 or x0 > 12
    group('09  •  '+title)
    mass = Pieces(wall)
    for k in range(4):
        mass.block(a+(k+.5)*span/4,3,(top-12)*.5,span/4,6,top+12,paint)
    mass.finish(title).visible_shadow = shade_street
    group('12  •  '+title)
    p = Pieces(wall)
    f = Pieces(wall)
    if paint==glaze:
        pattern(p,a,b,z0+1.2,top)
    # plinth, quoin blocks and cornices
    stone_bands(p,mid,span,z0,top)
    # Stand the quoins slightly proud of the plinth at the return.
    for x in (a+.079,b-.079):
        for j in range(int((top-z0+2)/.799)):
            p.block(x,-.063,z0-1.68+j*.799,.182,.152,.779,mould)
    hipped_roof(p, a, b, span, top)
    # Downspout with spigot at the elbow
    x = b-.107 if side<0 else a+.126
    p.line([(x,-.26,z0-1.73),(x,-.26,top-.722),(x,-.527,top-.381),(x,-.527,top+.058)],.065,'665249')
    for i in range(stories*2):
        p.block(x,-.213,z0+.289+i*floor_h/2,.088,.269,.113,iron)
    for i in range(bays):
        x = a+(i+.5)*span/bays
        width = min(2.183,(.453 if paint==glaze else .518)*span/bays)
        for j in range(stories):
            h = .586*floor_h
            sill = z0+.185*floor_h+j*floor_h
            lit_glass = choose([lit,warm,shade,lit,shade])
            railing = j>0 and (i+j)%2==1
            if j==0 and i==entry:
                doorway(p,x,level(depth(x))+.343,width, .836*floor_h)
            else:
                if railing or j==0:
                    sill -= .37
                    h += .37
                french_window(p,f,x,sill,width,h,railing,
                              j==1 or (j+i+1)%3==0 or (paint==glaze and j==3),
                              paint==rose or (paint!=glaze and i%2==1),
                              lit if paint==glaze and i==0 and j in (1,3) else shade if i==0 and j==2 else lit_glass)
        if side<0 and (paint==glaze and i>1 or paint==plaster and i<2):
            # Canvas shades share the rhythm of the shop windows below.
            z = z0+floor_h-.26
            for j in range(11):
                l,r = x+(j-5.5)*.306,x+(j-4.5)*.306
                m = cream if j%2 else olive
                p.face([(l,-.08,z),(l,-1.621,z-.72),(r,-1.621,z-.72),(r,-.08,z)],m)
                p.face([(l,-1.621,z-.72),(l,-1.621,z-.972),
                        (r,-1.621,z-.972),(r,-1.621,z-.72)],m)
            for sign in (-1,1):
                u = x+sign*1.51
                p.shaft((u,-.063,z-1.16),(u,-1.613,z-.761),.044,bronze)
    p.finish(title+' • joinery').visible_shadow = shade_street
    boxes = f.finish(title+' • geraniums')
    boxes.visible_shadow = shade_street
    boxes['breeze'] = .28
    if corner:
        # Keep the street and skyline's scatter independent of the return.
        state = rng.getstate()
        corner_windows(side,wall,span,z0,stories,floor_h,title)
        rng.setstate(state)


frontage(-1,5.96,10.88,-13,-31.65,3,3.848,4,glaze,'Casa dos azulejos',1)
frontage(-1,10.88,19.16,-31.65,-50,4,3.86,5,plaster,'Pensão',0,corner=True)
frontage(-1,3.49,5.96,-4.6,-13,3,3.462,2,ochre,'Casa amarela',0)
frontage(1,8.48,12.76,-15,-31.65,4,3.744,4,rose,'Rua das flores',0)
frontage(1,12.76,19.76,-31.65,-50,4,3.822,5,ochre,'Rua da saudade',1,corner=True)
frontage(1,6.48,8.48,-4.5,-15,2,3.844,2,rose,'Miradouro')

# Step down towards the Tagus. Each block stands on a level masonry
# terrace with its front entrance on the low side of the hill.
group('09  •  Travessas de Alfama')
district = Random(5029)
palettes = ['cream','rose','white','ochre','sage','white','blue','cream','white']


def casa(x,d,w,depth,floors,paint,angle=0,storey=3.08,detail=1):
    front_d = d-depth*cos(angle)/2
    z = level(front_d)+.176
    extent = (abs(depth*cos(angle))+abs(w*sin(angle)))*.5
    grade = max(z-level(d+extent),z-level(d-extent))+.65
    box(xyz(x,d,z-grade/2),(w,depth,grade),plinth,.016,angle-yaw)
    city_house(x,d,z,w,depth,floors*storey,paint,'hip',angle,
               floors=floors,bays=max(2,round(w/2.77)),
               roof_mat=district.choice(['redtile','tile','redtile']),
               roof_h=min(depth*.237,storey*.619),shutters=detail>0,
               balconies=detail>1,dormers=0,detail=detail)


def row(left,right,d,floors,angle=0,depth=8):
    # Roofs share a party wall. Vary lot widths, colours and eave heights.
    count = max(1,round((right-left)/10))
    widths = [district.uniform(8.6,12.7) for _ in range(count)]
    scale = (right-left)/sum(widths)
    for width in widths:
        span = width*scale
        u = left+span/2
        x = u*cos(angle)
        y = d+u*sin(angle)
        h = district.choice(floors)
        detail = 2 if abs(x)<30 and d<0 else 1 if abs(x)<49 else 0
        casa(x,y,span-.533,depth,h,district.choice(palettes),angle,
             district.uniform(2.91,3.32),detail)
        left += span


# The cross street at the top of the lower district runs past the
# two corner buildings with hand-tiled roofs and wrought-iron balconies.
for left,right,d,lo,hi in [
        (-63,-27,-45,25,65),(-65,-23,-33,25,66),(-67,-18,-21,20,68),
        (-67,-15,-9,17,67),(-69,-9.51,3,13,69),(-70,-15,15,14,70),
        (-70,-16,27,10,70)]:
    stages = [2,3,3,4] if d<0 else [2,2,3]
    row(left,right,d,stages)
    row(lo,hi,d,stages)

# The line passes the lower lane and bends left into the terminal square.
casa(-5.38,3,6.36,8,2,'cream',.135,3.15,2)
casa(9.46,3,5.44,8,2,'ochre',-.083,3.27,2)
casa(9.64,15,7.32,8,2,'rose',-.119,3.49,2)
casa(4.97,27,8.35,7.4,3,'blue',-.168,2.83,1)
casa(-11.47,27,7.51,7.4,2,'ochre',.118,2.84,1)

# The nearer lane turns past the apartments below the belvedere.
for y in [-64,-76,-88,-100,-112]:
    axis = centre(y)
    row(-53,axis-8.6,y,[2,3,3],.034,8.6)
    row(axis+8.6,56,y,[2,2,3],-.031,8.6)
for y in [-64,-76,-88,-100,-112]:
    row(56,73,y,[2,3],-.031,8.6)


def campanile(x,d,z,scale):
    def tower(u,v,h):
        return xyz(x+scale*(.953*u+.303*v),d+scale*(-.303*u+.953*v),z+scale*h)
    p = Pieces(tower)
    p.block(0,0,-1.81,1.059,1.059,4.73,plaster)
    for i in (-1,1):
        for j in (-1,1):
            u,v = .443*i,.443*j
            p.block(u,v,-.749,.196,.196,2.657,mould)
            p.shaft((u,v,.531),(u,v,.931),.081,plinth,.006)
            p.tuft((u,v,.956),.058,bronze)
    for h,w in [(-.616,1.164),(-.573,1.102),(.496,1.212),(.566,1.119)]:
        p.block(0,0,h,w,w,.078,mould)
    for s in (-1,1):
        for v,m,w in [(.547,plinth,.45),(.557,iron,.316)]:
            p.block(0,s*v,-.155,w,.025,.608,m)
            p.block(s*v,0,-.155,.025,w,.608,m)
            p.face(arc(0,s*(v+.008),.149,w*.5,w*.56),m)
            p.face([(a,u,b) for u,a,b in arc(0,s*(v+.008),.149,w*.5,w*.56)],m)
        p.shaft((0,s*.58,-.13),(0,s*.58,.021),.092,bronze,.049)
        p.shaft((s*.58,0,-.13),(s*.58,0,.021),.092,bronze,.049)
    p.shaft((0,0,.57),(0,0,.73),.493,plaster,.481,n=16)
    for i in range(6):
        t = pi*i/12
        k = t+pi/12
        p.shaft((0,0,.728+.508*sin(t)),(0,0,.728+.508*sin(k)),.488*cos(t),mould,.488*cos(k),n=16)
    for k in range(8):
        a = pi*k/4
        p.line([(.496*cos(a)*cos(pi*i/12),.496*sin(a)*cos(pi*i/12),.73+.516*sin(pi*i/12))
                for i in range(7)],.011,plinth)
    p.shaft((0,0,1.22),(0,0,1.43),.092,bronze,.033)
    p.shaft((0,0,1.416),(0,0,1.76),.023,iron)
    p.shaft((-.103,0,1.634),(.103,0,1.634),.019,iron)
    p.finish('Igreja • campanário')


# The church steps face the junction. Behind the stone bell tower a
# moulded pediment and rose window mark the entrance to the nave.
casa(-8.17,15.72,9.89,10.3,3,'white',0,3.29,1)
campanile(-10.37,10.27,8.18,2.85)
p = Pieces(lambda x,d,z: xyz(x-6.17,d+10.26,z+level(10.26)))
p.block(0,0,5.15,6.16,.98,10.25,plaster)
for side in (-1,1):
    p.block(side*2.87,-.492,5.04,.462,.28,10.1,mould)
    p.block(side*2.87,-.51,9.95,.634,.407,.382,plinth)
p.block(0,-.486,10.24,6.67,.438,.329,mould)
p.face([(-3.211,-.429,10.36),(3.211,-.429,10.36),(0,-.429,12.28)],plaster)
p.line([(-3.48,-.49,10.31),(0,-.49,12.42),(3.48,-.49,10.31)],.168,mould)
portico = Pieces(lambda x,d,z: xyz(x-6.17,d+9.71,z+level(10.26)))
doorway(portico,0,.25,2.81,5.71)
portico.finish('Igreja • pórtico')
for y,r,m in [(-.56,1.298,mould),(-.61,1.122,plinth),(-.68,.949,shade)]:
    p.shaft((0,-.48,7.87),(0,y,7.87),r,m,n=24)
for k in range(12):
    a = pi*k/6
    p.shaft((0,-.69,7.87),(.993*cos(a),-.69,7.87+.993*sin(a)),.061,mould)
p.shaft((0,-.509,12.199),(0,-.509,13.29),.046,iron)
p.shaft((-.289,-.509,12.951),(.289,-.509,12.951),.045,iron)
p.finish('Igreja • frontão')
p = Pieces(lambda u,v,z: xyz(-3.21-v,10.58+u,z+level(10.26)))
for i in range(4):
    x = 1.27+i*2.563
    p.block(x-1.156,-.045,4.91,.261,.28,9.81,mould)
    for y,w,m in [(-.12,1.69,plinth),(-.153,1.327,shade)]:
        p.block(x,y,5.344,w,.05,3.16,m)
        p.face(arc(x,y-.03,6.92,w*.5,w*.79),m)
    p.block(x,-.211,5.881,.111,.085,4.281,mould)
    p.block(x,-.209,6.939,1.404,.076,.099,mould)
    p.block(x,-.205,3.708,1.81,.26,.187,mould)
p.finish('Igreja • nave')

waterline = -10.35
edge = street_start+courses*.46
city_quay(-72,edge,72,edge,level(edge)+.19,h=level(edge)-waterline+1.16,
          depth=.74,rail=.891)
for x in range(-65,69,11):
    city_lamp(x,edge-.921,level(edge-.921)+.17,3.56)
buffers = Pieces(rail)
for side in (-1,1):
    buffers.shaft((side*1.15,27.4,.083),(side*1.15,28.7,1.21),.116,iron)
    buffers.shaft((side*1.15,28.71,.081),(side*1.15,28.7,1.21),.127,iron)
buffers.block(0,28.7,1.238,3.28,.27,.37,frame)
buffers.block(0,28.51,1.238,1.27,.12,.31,cream)
buffers.finish('Terminal • buffers')

street_objects = set(sc.objects)-before_district

# The Tagus extends beyond both rows of houses. Looking down the street
# from the side should still reveal water backed by the hills of Almada.
group('14  •  Almada and the Tagus')
estuary = surface('Tagus', '65b7e3', .32, .16, ('3575a1',(1.7,2.1,2),.043))
bay = Pieces()
bay.block(0,57,waterline-.18,186,99,.36,estuary)
for j in range(2410):
    x,d = rand(-75,75),rand(35,99)
    r = rand(.18,.89)
    bay.face([(x-r,d,waterline+.007),(x,d-.117,waterline+.007),
              (x+r,d,waterline+.007),(x,d+.103,waterline+.007)],
             choose(['abcada','8cbdd5','6085a1','6095ad','659cbd','92c0d8']))
bay.finish('Mar da Palha')


def bluff(x,d):
    # The headland fades to a low blue ridge across the water.
    f = max(0,min(1,(d-96)/10))
    rise = 2.16 + .421*cos(.296*x+1.6)+.19*sin(.587*x)-.872*sin(x*.12)
    return waterline-.16 + rise*sin(f*1.863)+.075*cos(x)+.061*sin(d+2*x)


ridge = []
strips = []
columns = 372
for j in range(23):
    d = 95.6+j*.53
    for i in range(columns):
        x = -93+.5*i
        ridge.append(xyz(x,d,bluff(x,d)+rand(-.086,.078)))
        n = len(ridge)-1
        if i and j:
            strips.append((n-columns-1,n-columns,n,n-1))
south = District('Almada',199,.316)
mesh('Almada • hillside',ridge,strips,south.tone('71877a'),True)


def roof(x,d,z,w,depth,hue):
    a,b = w/2,depth/2
    r = .212*w
    bank.add([xyz(x+u,d+v,z) for u,v in ((-a,-b),(a,-b),(a,b),(-a,b))]+
             [xyz(x+u,d,z+.17*depth) for u in (-r,r)],
             [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],hue)


bank = Pieces()
woods = Pieces()
for i in range(855):
    x = -81+i*.19
    # Stands of trees follow two wooded contours. Let the hillside
    # show through between them and leave room for the shore houses.
    d = 101.21+1.22*sin(x*.31)+.87*cos(x*.78)+rand(-.42,.97)+1.85*(i%2)
    r = rand(.264,.573)
    for k in range(3):
        u,v = x+rand(-.37,.4),d+.376*k
        woods.tuft((u,v,bluff(u,v)+r*.36),r,
                   choose(['4d695f','5f7368','789385','648077']),rand(.7,1.07))
    if i%2:
        row = i%4-2
        d = 98.42+row*.88+.486*sin(x*.829)+.31*cos(x*.407)+rand(-.17,.23)
        h = bluff(x,d)
        w = rand(.354,.699)
        t = rand(.328,1.012)
        m = choose(['e2c7a6','9d9f9b','c8c0b9','c2a983'])
        # A few lanes and copses cut through the terraces.
        if sin(x*.721+row)+.74*cos(1.47*x-row) < .973:
            bank.block(x,d,h+t*.283,w,.533,t+.19,m)
            roof(x,d,h+t*.783+.095,w+.043,.582,'b67154' if i%3 else '935d4c')
            for dx in ((-.139,.139) if w>.52 else (0,)):
                bank.block(x+dx,d-.279,h+t*.456,.087,.033,.122,
                           lit if i%5==1 else shade)
        else:
            woods.tuft((x,d,h+.213),w*.71,'547868',.91)
    if i%5==0:
        x,d = x+rand(-.11,.11),rand(94.91,95.76)
        w,h = rand(.68,.92),rand(.47,.955)
        bank.block(x,d,waterline+h*.42,w,.78,h,choose(['a8b6bc','c5c6c3','dacec2','d4cfbf','aebbc1']))
        roof(x,d,waterline+h*.92,w+.042,.846,'b37559')
        for k in range(2):
            bank.block(x+.179*(1-2*k),d-.399,waterline+h*.46,.135,.036,.167,choose([warm,shade,lit]))
seawall = Pieces()
seawall.block(0,96.136,waterline+.014,181,4.63,.126,south.tone('93887b'))
# A continuation of the terrain. The shore cottages are projected onto
# this narrow quay as well as the slope behind it.
seawall.finish('Almada • hillside')
for part in (bank,woods):
    part.ma = {south.tone(m): i for m,i in part.ma.items()}
bank.finish('Almada • villas')
mesh('Almada • villas • canopies',woods.vs,woods.fs,list(woods.ma),True,woods.idx)

# Cristo Rei on the headland. Four tapering concrete piers carry
# the pale monument, looking out over the water and suspension bridge.
cx,cd = -17.23,101.94
cz = bluff(cx,cd)+.096
landmarks = Pieces(lambda u,v,z: xyz(cx+3.2*u,cd+3.2*v,cz+3.2*z))
concrete = surface('Almada • monument', '998475',.84)
for a in (-1,1):
    for b in (-1,1):
        landmarks.shaft((a*.083,b*.06,-.151),(a*.039,b*.039,.797),.067,concrete,.045,n=4)
landmarks.block(0,0,.824,.25,.221,.073,concrete)
landmarks.shaft((0,0,.86),(0,0,1.116),.083,concrete,.062,n=8)
landmarks.shaft((-.219,0,1.114),(.219,0,1.114),.036,concrete)
landmarks.shaft((0,0,1.113),(0,0,1.241),.043,concrete)
landmarks.finish('Santuário de Cristo Rei')

# Two towers, an open truss and paired cables over the Tagus. A slight
# angle to the bank reveals both sides of the deck.
bd = 81
bx = 12.4
gap = 26
deck = 2.56
red = 'b24336'
bridge = Pieces(lambda x,v,z: xyz(x-.141*v,bd+v+x*.141,waterline+z))
for u in (bx-gap,bx):
    for i in (-1,1):
        v = i*.366
        bridge.block(u,v,.149,.51,.57,.41,'989699')
        for j in (-1,1):
            bridge.shaft((u+j*.239,v,.29),(u+j*.239,v,5.99),.092,red,.067,n=6)
        for j in range(8):
            z = .289+j*.711
            bridge.shaft((u-.24,v,z),(u+.24,v,z),.055,red)
            bridge.shaft((u-.24,v,z),(u+.24,v,z+.711),.024,red)
            bridge.shaft((u+.24,v,z),(u-.24,v,z+.711),.024,red)
        bridge.block(u,v,5.99,.72,.19,.16,red)
        bridge.block(u,v,6.11,.113,.134,.096,stop)
    for j in range(5):
        bridge.block(u,0,.341+j*1.398,.46,.8,.093,red)
bridge.block(0,0,deck,162,.8,.258,red)
bridge.block(0,0,deck+.16,162,.84,.084,'8a6b63')
for sign in (-1,1):
    # Carry the approach into the headland outside the broad river view.
    bridge.block(sign*80,0,1.16,2.24,2.24,2.66,'a49c97')
    def headland(i,j):
        x = 65+i*.72
        d = 58+j*.88
        shoulder = (x-72)*.516-.007*(d-bd-sign*11)**2
        z = min(3.38,shoulder)+.237*sin(x*.47+d*.27)+.18*cos(x*.744-d*.276)
        return xyz(sign*x,d,waterline+z)
    grid_mesh('Almada • promontory',40,51,headland,'72847d')
    for i in range(8):
        x = bx + (-gap if sign<0 else 0) + sign*(12.67+i*7.37)
        bridge.block(x,0,deck*.47,.291,.77,deck,'a49c97')
    for v in (-.386,.386):
        def cable(t):
            return bx+gap*(.5*sign*t-.5),v,deck+.32+3.19*t*t
        bridge.line([cable(i/36) for i in range(37)],.048,red)
        for i in range(26):
            x,y,z = cable(i/26)
            bridge.shaft((x,v,deck),(x,v,z),.021,'845950',n=4)
        x0 = bx+gap*(.5*sign-.5)
        # The side spans also hang from the cables. Take the anchor
        # all the way to the first concrete pier on each approach.
        side = [(x0+sign*12.67*i/26,v,deck+.2+3.31*(1-i/26)**1.3) for i in range(27)]
        bridge.line(side,.048,red)
        for x,y,z in side[1:-1]:
            bridge.shaft((x,y,deck),(x,y,z),.021,'845950',n=4)
for j in range(141):
    x = bx-gap/2+(j-70)*.782
    bridge.block(x,-.405,deck+.257,.083,.087,.092,blinds)
    if j%4==0:
        bridge.block(x,-.402,deck-.131,.082,.098,.079,lit)
bridge.finish('Ponte 25 de Abril')


def sailboat(x,d,h):
    boat = Pieces(lambda u,v,z: xyz(x+h*u,d+h*v,waterline+h*z))
    boat.block(0,0,.034,.49,.139,.066,iron)
    boat.block(0,0,.087,.54,.121,.043,cream)
    boat.shaft((0,0,.087),(0,0,.989),.013,cream)
    boat.face([(-.29,0,.171),(-.061,0,.149),(-.024,0,.89)],mould)
    boat.face([(.037,0,.94),(.036,0,.167),(.211,-.15,.176)],cream)
    boat.face([(.037,0,.94),(.211,-.15,.176),(.237,0,.199)],plaster)
    boat.face([(-.207,-.16,.007),(.213,-.16,.007),(.697,0,.007)],'d2e3e6')
    boat.finish('Lateen sails')


sailboat(13.91,71.02,2.39)
sailboat(6.24,74.87,3.12)
sailboat(-11.46,72.8,2.44)
sailboat(-32.13,61.84,2.74)
sailboat(31.17,53.33,2.88)

# A bow collector, tension wire and ornamental wall brackets. The trolley
# pole and contact line share exactly the same shoe, even on the gradient.
before_details = set(sc.objects)
group('15  •  Line and lamplight')
ironwork = Pieces()
root_d = coach_axis+cos(turn)*coach_scale*stretch*(3.15-coach_middle)
root = (centre(root_d),root_d,level(root_d)+rail_head+coach_scale*(7.58-rail_head))
shoe_d = root_d+4.55
shoe = (centre(shoe_d),shoe_d,level(shoe_d)+6.02)
ironwork.shaft(root,shoe,.055,iron,.03)
ironwork.shaft((root[0]+.01,root[1],root[2]-.092),shoe,.026,bronze)
ironwork.shaft((shoe[0]-.12,shoe_d,shoe[2]),(shoe[0]+.12,shoe_d,shoe[2]),.043,iron)
for k in range(4):
    ironwork.shaft((root[0]-.112,root_d,root[2]+k*.038),
                   (root[0]+.112,root_d,root[2]+k*.038),.036,iron)


def curve_wire(p,start,stop,sag,r=.021):
    x,d,z = start
    u,v,w = stop
    pts = []
    for i in range(17):
        t = i/16
        pts.append((x+t*(u-x),d+t*(v-d),z+t*(w-z)-sag*t*(1-t)*4))
    p.line(pts,r,iron,n=5)


def scroll(p, x, d, z, side, radius, m=iron):
    pts = []
    for j in range(26):
        a = j*.281
        b = radius*(1-j*.031)
        pts.append((x+side*b*sin(a),d,z+b*cos(a)))
    p.line(pts,.029,m)


def anchor(x,d,z,side,reach):
    ironwork.block(x,d,z-.149,.112,.29,1.019,iron)
    ironwork.shaft((x,d,z),(x+side*reach,d,z),.053,iron)
    ironwork.shaft((x+side*reach,d,z-.151),(x+side*reach,d,z+.116),.066,iron)
    ironwork.line([(x,d,z-.58),(x+side*.246,d,z-.425),(x+side*.684,d,z-.401),
                   (x+side*1.009,d,z-.089),(x+side*1.209,d,z)],.043,iron)
    scroll(ironwork,x+side*.295,d,z-.223,side,.214)
    scroll(ironwork,x+side*.762,d,z-.146,-side,.146)
    return x+side*reach,d,z


# Wire droppers sit on wall brackets in the narrow section. Cast-iron
# masts on the kerb continue the run around both open bends.
def support(d,side):
    x = path(side,d)+.288*side
    z = level(d)
    for lo,hi,w,t,m in [(.173,.431,.251,.257,iron),(.431,1.64,.217,.154,iron),
                        (1.64,1.78,.188,.182,bronze),(1.78,7.047,.119,.081,iron),
                        (7.038,7.231,.134,.069,bronze)]:
        ironwork.shaft((x,d,z+lo),(x,d,z+hi),w,m,t,n=8)
    y = centre(d)
    ironwork.shaft((x,d,z+6.457),(y-side*.35,d,z+6.457),.046,iron)
    ironwork.shaft((x,d,z+6.917),(y,d,z+6.457),.021,iron)
    ironwork.shaft((x,d,z+5.304),(x-side*1.765,d,z+6.457),.039,iron)
    ironwork.shaft((y,d,z+6.468),(y,d,z+6.165),.065,bronze)
    return y,d,z+6.165


contacts = [support(d,-1) for d in (-113,-104,-95,-80,-73,-65,-52,-46,-40)]
for d in (-29,-15):
    width = 5.96 + (-d-13)*4.92/18.65
    opposite = 8.48 + (-d-15)*4.28/16.65
    x = centre(d)
    z = level(d)+6.195
    clip = anchor(-width,d,z+.782,1,1.762)
    curve_wire(ironwork,clip,(x,d,z),.052,.024)
    clip = anchor(opposite,d,z+.782,-1,1.761)
    curve_wire(ironwork,(x,d,z),clip,.052,.024)
    contacts.append((x,d,z))
contacts.append(shoe)
contacts.extend(support(d,1) for d in (2,9,19,29))
for start,end in zip(contacts,contacts[1:]):
    curve_wire(ironwork,start,end,.133,.024)
ironwork.finish('Catenary • bronze and steel')


def bollards():
    p = Pieces(square)
    for d in range(-50,-6,6):
        x = path(1,d)+.228
        size = .796
        def upright(t):
            return (x,d,.216+size*t)
        for k,(a,b) in enumerate([(.0,.183),(.077,.183),(.131,.147),
                                   (1.15,.094),(1.22,.133),(1.323,.086),
                                   (1.379,.139),(1.516,.147),(1.591,.047)]):
            if k: p.shaft(upright(lo),upright(a),w,iron if k!=4 else bronze,b,n=12)
            lo,w = a,b
    p.finish('Bollards')


bollards()


def lantern(x,d,z,side,reach=1.278):
    p = Pieces()
    wall_x = x+reach*side
    p.block(wall_x,d,z-.284,.18,.26,1.79,iron)
    p.shaft((wall_x,d,z),(x,d,z),.052,iron)
    p.shaft((wall_x,d,z-.792),(x+side*.03,d,z),.041,iron)
    scroll(p,wall_x-side*.279,d,z-.261,-side,.228)
    scroll(p,wall_x-side*.739,d,z-.124,side,.117)
    p.shaft((x,d,z-.149),(x,d,z+.138),.054,iron)
    p.shaft((x,d,z),(x,d,z+.088),.184,iron,.222,n=6)
    p.shaft((x,d,z+.081),(x,d,z+.731),.186,blinds,.337,n=6)
    for k in range(6):
        a = 2*pi*k/6
        p.shaft((x+.194*cos(a),d+.194*sin(a),z+.082),(x+.348*cos(a),d+.348*sin(a),z+.744),.026,iron,n=6)
    p.shaft((x,d,z+.721),(x,d,z+.793),.421,iron,.414,n=6)
    p.shaft((x,d,z+.793),(x,d,z+1.014),.399,iron,.067,n=6)
    p.shaft((x,d,z+1.004),(x,d,z+1.207),.079,bronze,.026,n=6)
    p.finish('Lantern • wrought iron')
    lamp('Wall lantern',xyz(x,d-.306,z+.398),127,.321,'ffad51')


for side,d,z,reach in [(1,-8.873,3.41,1.61),(-1,-17.6625,3.409,1.51),
                       (1,-23.325,3.461,1.638),(-1,-35.32,1.26,1.61),(1,-38.99,1.488,1.763)]:
    for bank,a,b,near,far in facades:
        if bank==side and near>=d>far:
            wall_x = a+(b-a)*(d-near)/(far-near)
            lantern(side*(wall_x-reach),d,z,side,reach)
            break

# The bougainvillea climbs the return wall, arches over the lamp, then
# trails into the lane. Vary flower bracts and the length of each cascade.
group('16  •  Pátios')
vine = Pieces()
branches = [(6.95,-10.014,-.65),(6.946,-9.97,1.18),(6.765,-9.77,2.699),
            (6.677,-9.592,4.31),(6.494,-9.618,6.068),(6.131,-9.33,6.867),
            (5.28,-9.57,6.58),(4.983,-9.51,6.242),(4.695,-9.473,5.18)]
vine.line(branches,.064,rosewood)
for i in range(33):
    a = i/32
    x = 4.47+a*2.615
    z = 5.91+sin(pi*.78*a)*1.949+rand(-.31,.187)
    d = -9.36+rand(-.447,.412)
    length_down = rand(.496,1.636)+(2.35 if i==3 else 1.351 if i in (1,20,31) else 0)
    vine.shaft(branches[6 if x<5.81 else 4],(x,d,z),.021,'524326')
    for k in range(int(length_down/.192)+1):
        u = x+.127*sin(k*.48+i*2.415)
        v = d+.148*cos(k*.734+i)
        h = z-k*.178
        flowers(vine,u,v,h,12,.157 if k<5 else .105,purple)
        if k>1:
            vine.tuft((u,v-.199,h+.084),.083,choose(purple))
for j in range(23):
    flowers(vine,6.686+rand(-.19,.178),-9.98,1.07+j*.205,9,.108,greens)
vine.finish('Bougainvillea')['breeze'] = .43


def jardiniere(x,d,s,petals,flourish=1):
    p = Pieces(lambda u,v,h: xyz(x+u*s,d+v*s,level(d)+.198+s*h))
    for a,b,w,t,m in [(0,.103,.349,.367,terracotta),(.091,.814,.337,.509,terracotta),
                      (.79,.96,.544,.546,'cb6b43'),(.961,.976,.474,.481,'412f24')]:
        p.shaft((0,0,a-.077),(0,0,b),w,m,t,n=16)
    for i in range(36):
        a = i*2.401
        r = rand(.126,.651)
        z = 1.05+(.738-r)*flourish+rand(-.165,.222)
        x1,d1 = r*cos(a),r*sin(a)
        p.shaft((0,0,.94),(x1,d1,z),.027,'476128',.019,n=4)
        for j in range(3):
            p.tuft((x1+.14*sin(j*2.31),d1+.147*cos(j*2.39),z-j*.09),.112,choose(greens),1.41)
        flowers(p,x1,d1,z,10,.107,petals)
    p.finish('Terracotta • courtyard gardens')


for x,d,s,petals in [(-9.43,-38,.869,purple),(-8.681,-36,.826,geranium),(-6.722,-23.239,.683,greens),
                     (-4.89,-10,.64,geranium),(6.888,-10,.92,purple),(5.836,-14,.897,geranium),
                     (10.29,-32,.771,greens),(10.58,-34,.884,purple),(10.66,-36,.697,geranium),
                     (-5.913,-45.131,.784,geranium),(-7.311,-46.162,.661,purple)]:
    jardiniere(x,d,s,petals)


def esplanada(x,d,canvas):
    # A level, stone-edged landing allows the small café tables to sit
    # on the slope. Bentwood chair backs follow the rim of each table.
    p = Pieces(lambda u,v,z: xyz(x+u,d+v,level(d)+.432+z))
    p.block(0,0,-.308,3.819,3.819,.561,plinth)
    p.block(0,0,-.061,3.88,3.88,.122,mould)
    p.shaft((0,0,0),(0,0,.117),.48,iron,.32,n=14)
    p.shaft((0,0,.117),(0,0,3.77),.065,bronze)
    p.shaft((0,0,.872),(0,0,.966),.729,cream,n=20)
    p.shaft((.32,.139,.969),(.32,.139,1.22),.097,blinds,.071,n=9)
    for k in range(3):
        angle = 2*pi*k/3+.19
        def seat(u,v,z):
            return (u*cos(angle)-v*sin(angle),v*cos(angle)+u*sin(angle),z)
        p.shaft(seat(1.222,0,.516),seat(1.222,0,.637),.339,teak,n=12)
        for s in (-1,1):
            for t in (-1,1):
                p.shaft(seat(1.222+s*.247,t*.25,0),seat(1.222+s*.198,t*.205,.561),.035,iron)
            p.shaft(seat(1.42,s*.214,.594),seat(1.49,s*.251,1.198),.043,teak)
        p.line([seat(1.42,.247,1.189),seat(1.535,0,1.23),seat(1.42,-.247,1.189)],.077,teak)
    for k in range(16):
        a,b = 2*pi*k/16,2*pi*(k+1)/16
        left,right = (1.93*cos(a),1.93*sin(a)),(1.93*cos(b),1.93*sin(b))
        m = cream if k%2 else canvas
        p.face([(0,0,3.616),(*left,3.001),(*right,3.001)],m)
        p.face([(*left,3.001),(*left,2.82),(*right,2.82),(*right,3.001)],m)
        p.shaft((0,0,3.567),(*left,2.99),.02,teak)
    p.finish('Esplanada • mesas e cadeiras')
    lamp('Esplanada',xyz(x,d,level(d)+2.757),62,.652,'ffb864')


esplanada(8.14,-39.24,terracotta)
esplanada(8.97,-44.51,terracotta)
esplanada(9.95,-49.2,terracotta)
esplanada(-8.98,-35.06,olive)


def quiosque():
    """A little green coffee kiosk on a level plinth beside the calçada."""
    x,d = 7.16,-30.91
    z = level(d)+.39
    p = Frame('Quiosque • cast iron',x,d,z,-19)
    green,teal = '215751','39827b'
    # Eight-sided zinc roof, a deep apron of cream paint, brass finial.
    roof = [(2.89,2.05,green),(3.04,2.19,bronze),(3.13,2.21,teal),(3.25,2.08,green),
            (3.31,1.83,teal),(3.59,1.25,teal),(3.98,.92,teal),(4.21,.41,green),(4.23,.04,bronze)]
    p.tube((0,0,-.58),(0,0,-.09),2.25,plinth,n=8)
    p.tube((0,0,-.088),(0,0,0),2.23,mould,n=8)
    p.tube((0,0,.012),(0,0,.98),1.51,green,n=8)
    p.tube((0,0,.974),(0,0,1.09),1.771,teak,n=8)
    p.tube((0,0,2.54),(0,0,2.89),1.8,cream,2.055,n=8)
    for (h,r,_),(top,q,m) in zip(roof,roof[1:]):
        p.tube((0,0,h),(0,0,top),r,m,q,n=8)
    p.tube((0,0,4.19),(0,0,4.74),.177,bronze,.034,n=8)
    p.lump(0,0,4.55,.145,.145,.145,bronze,n=9,bands=4)
    for i in range(8):
        f = p.child(turn=45*i)
        f.tube((0,-1.48,1.074),(0,-1.48,2.65),.066,green)
        f.tube((0,-1.48,2.29),(0,-1.48,2.58),.061,green,.17)
        f.line([(0,-r-.01,h) for h,r,_ in roof[3:]],.032,green)
        f.lump(0,-1.836,2.729,.092,.088,.096,bulb)
        g = f.child(turn=22.5)
        g.box(0,-1.408,.518,.848,.052,.63,teal)
        g.box(0,-1.451,.518,.74,.044,.522,green)
        g.lump(0,-1.484,.518,.118,.026,.124,bronze)
        if i in (0,5,6,7):
            g.box(0,-1.311,1.1,.807,.412,.037,'eae6d2')
            for j in range(6):
                u,v = (j%3-1)*.241,-1.428+.185*(j//3)
                g.tube((u,v,1.119),(u,v,1.198),.088,'ba5929',.109)
                g.lump(u,v,1.207,.099,.087,.022,'fac55a')
        else:
            g.box(0,-1.355,1.82,1.09,.093,1.463,lit if i!=1 else shade)
            g.box(0,-1.418,1.82,.045,.039,1.463,green)
    p.light('Coffee counter',(-.5,-.68,2.23),32,.52,'ffb658')
    # A small chalkboard with the two daily specials.
    menu=p.child(-1.71,-1.2,.01,-16)
    menu.box(0,0,.59,.692,.13,.883,teak)
    menu.box(0,-.081,.59,.599,.047,.761,'234641')
    for j in range(5):
        menu.box(0,-.112,.833-j*.111,.362 if j!=3 else .232,.013,.023,cream)
    for s in (-1,1):
        menu.box(.29*s,0,.145,.071,.08,.29,teak)
        menu.tube((.29*s,.31,0),(.29*s,.04,.935),.038,teak)
    finish()


def festas():
    # The cords run above the contact wire. Each paper pennant folds
    # along its centre, catching a different amount of the late sun.
    p = Frame('Festas • lanterns and paper flags')
    flags = Random(103)
    dyes = ['d74644','f3b633','378d9a','ed7660','fbdd91','358879']
    for x,d,h,u,v,k,sag,count in [(-17.61,-46.97,4.77,19.47,-49.48,5.12,1.385,41),
                                  (7.16,-30.91,2.37,10.67,-23.71,3.29,.51,12),
                                  (7.16,-30.91,2.37,15.46,-38.31,3.61,.73,14)]:
        def knot(t):
            return x+t*(u-x),d+t*(v-d),h+t*(k-h)-4*sag*t*(1-t)
        p.line([knot(i/count) for i in range(count+1)],.017,iron,n=4)
        for j in range(count):
            a,b,c = [knot((j+f)/count) for f in (.103,.478,.853)]
            r,t,y = b
            if j%4==2:
                p.tube(b,(r,t,y-.236),.022,iron)
                p.lump(r,t,y-.332,.129,.121,.169,bulb,n=8,bands=4)
            else:
                tip = r+.086,t-.195,y-flags.uniform(.53,.84)
                m = flags.choice(dyes)
                p.face([a,tip,(r,t-.075,y-.018)],m)
                p.face([(r,t-.075,y-.018),tip,c],m)
    finish()


def visitors():
    p = Frame('Alfama • tram stop and café')
    # The turn of the stop flag faces approaching passengers.
    d=-22.13
    sign=p.child(5.939,d,level(d)+.21,17)
    sign.tube((0,0,0),(0,0,3.21),.051,iron)
    sign.tube((0,0,0),(0,0,.52),.131,iron,.079)
    sign.box(0,0,2.738,.742,.103,.981,enamel)
    sign.box(0,-.063,2.82,.576,.042,.491,'263946')
    sign.box(0,-.092,2.866,.405,.032,.218,cream)
    sign.box(0,-.063,2.414,.572,.042,.125,cream)
    for x,d,h,a,coat,bottom in [(path(1,-18.58)+.64,-18.58,1.,-9,'e0883f','314979'),
                                (path(1,-19.41)+1.79,-19.41,.93,-42,'328384','e2c6a6'),
                                (path(-1,-25.37)-.779,-25.37,1.,161,'edb08a','543b68'),
                                (path(-1,-26.22)-1.16,-26.22,.96,133,'f1e6d0','436575'),
                                (5.13,-30.98,1.,-78,'cf4343','423339'),
                                (7.16,-31.47,1.,111,'faf2de','3b4346')]:
        f=p.child(x,d,level(-30.91)+.39 if x>3.5 and d< -30 else level(d)+.222,a)
        for s in (-1,1):
            foot=(s*.126,s*(.149 if x<0 else .045))
            f.box(*foot,.066,.162,.302,.121,'372726')
            f.tube((*foot,.116),(s*.105,0,.838*h),.074,bottom,.106)
            f.line([(s*.175,0,1.278*h),(s*.267,.06,1.016*h),(s*.161,.225,.921*h)],.077,coat)
        f.tube((0,0,.764*h),(0,0,1.32*h),.202,coat,.225,n=9)
        f.lump(0,0,1.296*h,.227,.18,.142,coat,n=8,bands=4)
        f.lump(0,.031,1.532*h,.136,.151,.19,'cb845d',n=9,bands=4)
        f.lump(0,-.019,1.62*h,.147,.163,.135,'522e23',n=9,bands=4)
        if coat in ('328384','f1e6d0'):
            f.tube((0,0,1.612*h),(0,0,1.663*h),.236,'ffdf9d',n=10)
            f.lump(0,0,1.689*h,.173,.179,.092,'ecd395',n=10,bands=4)
    finish()


quiosque()
festas()
visitors()
for d in (-61,-79,-94,-111):
    city_lamp(path(1,d)+.659,d,level(d)+.21,5.21,power=209)
for x in (-46,-30,-8,13,29,45):
    city_lamp(x,-56.89,level(-56.89)+.16,5.14,'double',143)

# Orange trees shade the little squares. A few jacarandas flower along the
# cross street, with narrower crowns beside the line and the church.
group('16  •  Laranjeiras')
def grove(name,colors,positions):
    leaves.palette = [foliage(name+' '+color,color) for color in colors]
    for x,d,h,r in positions:
        city_tree(x,d,level(d)+.168,h,r,well=True)
    leaves.flush(name)['breeze'] = .36


avenue = []
for i in range(16):
    x = -55+7.2*i
    if -8<x<18:
        continue
    avenue.append((x,-52.72,district.uniform(6.9,10.11),1.49))
for i in range(5):
    d = -65-i*11
    avenue.append((centre(d)-6.12,d,district.uniform(6.51,8.2),1.28))
    avenue.append((centre(d+4)+5.89,d+4,district.uniform(7.1,9.63),1.36))
for d in (-39,-27,-15,-3,9,21):
    for side in (-1,1):
        for i in range(3):
            x = side*(25.22+13.6*i+district.uniform(-1.88,1.93))
            avenue.append((x,d,district.uniform(8.4,13.71),1.35))
grove('Laranjeiras',('687830','879638','445c26','b8bd4b','455122'),avenue + [
    (-10.77,-41.05,8.16,1.33),(-9.88,-48.86,7.23,1.36),(12.92,-50.48,8.97,1.28),
    (10.93,-29.2,6.34,1.18),(5.91,7.86,6.74,1.14),(-3.91,7.94,5.95,1.31),
    (-13.71,9.22,9.56,1.37),(9.03,21.16,7.83,1.22),(-4.81,22.27,6.77,1.57),
    (-11.23,33.43,9.43,1.36),(-2.27,33.8,7.89,1.75),(5.61,33.26,8.81,1.44),
    (14.87,33.15,7.17,1.58),(17.16,32.92,6.18,1.32)])
grove('Jacarandá',('795299','9565b8','55426e','bd9fdf','526734'),[
    (-13.51,-46.41,8.01,1.39),(14.16,-42.7,8.51,1.32),(17.16,-53.21,8.63,1.61),
    (-19.8,-26.8,10.38,1.32),(22.34,-15.6,9.25,1.38),
    (-19.83,8.76,10.74,1.54),(14.52,9.03,9.61,1.51)])

# Local light sources take over after sunset. Keep the street dark enough
# for the tram headlight to paint a reflection down the curve.
group('17  •  Alfama at night')


def nocturne(label, point, watts, width, tint='ffb673', target=None):
    ob = lamp(label,xyz(*point),watts,width,tint,xyz(*target) if target else None)
    for frame,phase in moments:
        amount = {'day':.01,'dawn':.232,'evening':.117,'dusk':.871,'night':1}[phase]
        key(ob.data,'energy',watts*amount,frame)


nocturne('Campanário',(-9.35,6.66,4.379),398,.61,'ffd28f',(-10.37,10.27,8.12))
nocturne('Campanário • bells',(-10.88,8.11,7.01),67,.31)
nocturne('Chapel • plaza',(-4.11,7.26,3.2),322,.791)
nocturne('Miradouro • plaza',(3.41,15.27,2.33),253,.792)
nocturne('Village • up the hill',(-1.5,7.66,1.37),287,.714)
nocturne('Archway',(-3.991,-8.21,2.328),242,.631)
nocturne('Lantern • halo',(5.649,-9.29,4.1),330,.473)
nocturne('Street • carriage',(3.97,-11.86,4.186),227,.51)
nocturne('Street • upper floor',(-1.121,-12.51,9.01),380,3.1,'c2d6ff',(0,-8,4))
nocturne('Balconies',(6.14,-24.9,5.182),409,.92)
nocturne('Balconies • west',(-7.451,-33.952,1.31),428,1.013)
nocturne('Calçada',(-1.236,-25.8,4.573),217,1.626,'ffb569',(-1.738,-29.6,-.589))
nocturne('Calçada • plaza',(7.45,-39.31,-.215),498,.849)
nocturne('Calçada • corner',(-8.39,-47.94,-1.915),306,.89)

# Alfama runs obliquely down to the waterfront. Rotate the entire
# neighbourhood, including its light rig, about the front of the car.
street_objects.update(set(sc.objects)-before_details)
pivot = xyz(0,front,0)
alignment = Matrix.Rotation(-14.8*pi/180,4,'Z')
for ob in street_objects:
    ob.location = pivot+xyz(-1.68,0,0)+alignment @ (ob.location-pivot)
    ob.rotation_euler.rotate(alignment)

nocturne('Cristo Rei',(cx-.55,cd-1.17,cz+1.66),65,.35)
nocturne('Ponte • tower',(bx,bd+.141*bx-1,waterline+1.76),69,.46,'ff7347',
         (bx,bd+.141*bx,waterline+4.42))
