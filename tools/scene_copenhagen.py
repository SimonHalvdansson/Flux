"""Copenhagen • Nyhavn from the south quay, in metres along and across the canal."""
from random import Random
from hillside import focus, foliage, obj, pitch

tide = -2.46
grade = 1.70
# Nyhavn 71 ends the row. Behind it the canal opens into the harbour.
mouth = 186
along = .512
inland = sqrt(1 - along**2)
random = Random(1854)

# Look across the bow of the white cutter from above the opposite bank.
# The longer lens keeps the distant houses close in scale to the first row.
camera = sc.camera
sight = .138
camera.location = xyz(0, -464, 70.9)
camera.rotation_euler = xyz(0, 1, -sight).to_track_quat('-Z', 'Y').to_euler()
camera.data.clip_end = 1200

# Place the painted sky beyond the coast of Skåne, keeping the sun
# above the ridge of pantiles in both crops.
sky = obj('Harbour sky', None)
sky.scale = (990/focus,)*3
sky.location = camera.location + (xyz(.073, focus, -sight*focus+2.58) - back(0,4,84))*(990/focus)
for layer in ('Sky','Afterglow'):
    sc.objects[layer].parent = sky
for vertex in sc.objects['Sky'].data.vertices:
    # Continue the sunset behind the low end of the street in the wide crop.
    if vertex.co.z < 0:
        vertex.co.z -= 7


def harbour(t, v, h):
    return along*(t-45) - inland*(v+4), inland*(t-45) + along*(v+4), tide + h


def quay(t, v, h):
    return xyz(*harbour(t, v, h))


def promenade(u, v, h):
    # The cycle and its rail now sit along the café quay.
    return quay(8+.18*u, .12-.18*v, grade+.18*h)


class Parts(city_parts):
    """Batch fine modelling in local space, including curved profiles and trim."""
    def finish(self, title, transform=quay, edge=0, smooth=False):
        if not self.vs:
            return
        obj = mesh(title, [transform(*p) for p in self.vs], self.fs,
                   [city_material(m) for m in self.slots], smooth, self.ids)
        if edge:
            m = obj.modifiers.new('Edge highlights', 'BEVEL')
            m.width = edge
            m.segments = 1
            m.harden_normals = True
        return obj

    def strip(self, rows, m, closed=False):
        width = len(rows[0])
        faces = []
        for j in range(len(rows)-1):
            for i in range(width if closed else width-1):
                k, n = j*width+i, j*width+(i+1)%width
                faces.append((k, n, n+width, k+width))
        self.add([p for row in rows for p in row], faces, m)

    def lathe(self, x, y, profile, m, n=16):
        self.strip([[(x+r*cos(2*pi*j/n),y+r*sin(2*pi*j/n),z)
                     for j in range(n)] for z,r in profile], m, True)

    def pipe(self, path, r, m, n=8):
        for a,b in zip(path,path[1:]):
            self.tube(a,b,r,m,n=n)


surface('Danmark', 'a32013', .64, 0, ('751e18', (3.2,3.5,3.7), .014))
city_bond(material('Danmark'))
surface('Saffron', 'bf9606', .67, 0, ('926b03', (2.4,3,3), .015))
surface('Duck egg', '5c99c3', .67, 0, ('40719d', (2.2,3,3), .012))
surface('Sage limewash','87b39d',.64,0,('497565',(2.5,3.2,3),.014))
surface('Herring', '737375', .62, 0, ('595457', (3,2,2), .014))
surface('Limewash', 'fff8e9', .53, 0, ('e5d9cb', (3,3,4), .005))
surface('Port light', 'f79433', .2, .16, ('bc6f31', (3,3,3), .004), 2.8)
surface('Sash', '667284', .19, .5, ('29384a', (3,3,1), .002))
surface('Oxford', '213038', .28, .64, ('101518', (2,2,2), .006))
surface('Varnish', 'b57031', .27, .1, ('66351e', (1.1,9,12), .004))
surface('Hull', 'fffbed', .33, .06, ('e7ddc8', (1.3,2,4), .008))
surface('Keel', '903728', .46, .11, ('482325', (2,2,3), .02))
surface('Bronze trim', 'e7b051', .24, .75, ('986032', (2,2,3), .009))

# Sheltered water. Long highlights from the shopfronts fall between the masts.
group('09  •  Nyhavn canal')


def wave(i,j):
    # Cover the canal as far as the harbour. Tighter sampling near the moorings.
    v = 1 - .36*i - .0051*max(0,i-70)**2
    k = max(0,j-300)
    t = -180 + .49*min(j,300) + (.16*k+.000264*k**2)*(1+.0032*(v-1))
    z = .013*sin(1.64*t+.39*v+.54*cos(.68*v+.33*t)) + .007*sin(1.17*v-2.36*t)
    z += .003*sin(1.03*v+6.95*t) + .0017*sin(2.41*v-13.7*t)
    return quay(t,v,z)


grid_mesh('Inlet',215,1180,wave,'Fjord')
water_nodes = material('Fjord').node_tree.nodes
water_nodes['Bump'].inputs['Distance'].default_value = .024
water_nodes['Principled BSDF'].inputs['Roughness'].default_value = .069


# The frontage is continuous, with individually proportioned bays and rooflines.
# Width, eaves height above the canal, floors, bays, render, roof, rise, dormers.
fronts = [
    (14.7,16.8,3,4,'cream',    'slate',  3.31,2),
    (16.4,17.9,3,4,'Danmark',  'redtile',3.88,2),
    (12.9,18.3,4,3,'Saffron',  'tile',   3.74,0),
    (12.7,15.9,3,4,'Duck egg', 'tile',   3.63,2),
    (13.5,19.0,4,4,'stone',    'redtile',4.38,2),
    (10.8,17.4,4,3,'white',    'slate',  3.62,2),
    (12.4,16.8,3,4,'ochre',    'tile',   4.36,2),
    (15.1,17.1,4,4,'redbrick', 'tile',   3.45,3),
    (11.8,15.5,3,3,'cream',    'zinc',   3.84,1),
    (15.9,18.5,4,5,'blue',     'redtile',4.27,2),
    (11.6,15.8,3,3,'rose',     'slate',  3.14,1),
    (15.7,17.8,4,4,'Saffron',  'tile',   3.68,2),
    (14.6,16.3,3,4,'redbrick', 'slate',  4.05,2),
]
front_y = 6.25
depth = 9.48
trim = 'Limewash'

group('09  •  Nyhavn volumes')
houses = []
left = -4.5
for number, (w,e,floors,bays,wall,roof,rise,dormers) in enumerate(fronts):
    t = left + w/2
    houses.append((number,t,w,e,floors,bays,wall,roof,rise,dormers))
    left += w

# The west corner of the street continues around the edge of the panorama.
corner = (-1,-10.4,11.8,15.8,4,4,'Sage limewash','tile',3.84,2)
for number,t,w,e,_,_,wall,roof,rise,_ in [*houses,corner]:
    # The tall yellow house faces out below a projecting triangular pediment.
    body = Parts()
    body.block(t,front_y+depth/2,(grade+e)/2,w,depth,e-grade,wall)
    address = f'Nyhavn {number*2+1:02}' if number>=0 else 'Nyhavn corner'
    body.finish(f'{address} • {wall}', edge=.019)
    cap = Parts()
    front = number == 2
    if front:
        ends = [[(t-w/2,y,e),(t+w/2,y,e),(t,y,e+rise)]
                for y in (front_y-.03,front_y+depth)]
    else:
        ends = [[(x,front_y-.13,e),(x,front_y+depth+.09,e),(x,front_y+depth/2,e+rise)]
                for x in (t-w/2,t+w/2)]
    cap.add(ends[0]+ends[1], [(0,1,2),(5,4,3)] if front else [(2,1,0),(3,4,5)], wall)
    cap.add(ends[0]+ends[1], [(3,0,2,5),(2,1,4,5)] if front else [(0,3,5,2),(1,2,5,4)], roof)
    cap.finish('Pan-tiled roof')

bank = Parts()
bank.block((mouth-116)/2,20,(grade-1.2)/2,mouth+116,40,grade+1.2,'Herring')
bank.finish('North quay • retaining wall')

# Finish the block on the camera side.
group('10  •  Copenhagen roofscape')
bank_angle = atan2(inland,along)
city_house(*harbour(-21.65,front_y+depth/2,grade),10.7,depth,14.6,
           'ochre','gable',bank_angle,floors=4,bays=4)
for _ in range(19):
    # These draws keep the established pattern of lights along the row.
    random.uniform(12,17), random.choice('abcd')


def window(b,t,y,z,w,h,glass,detail):
    # Offset rails, muntins and projecting stone sills catch the evening sun.
    b.block(t,y-.046,z,w+.22,.11,h+.19,trim)
    b.block(t,y-.118,z,w,.061,h,glass)
    if detail:
        b.block(t,y-.17,z,w*.053,.066,h,trim)
        b.block(t,y-.17,z+h*.108,w-.01,.06,.1,trim)
        b.block(t,y-.132,z-h/2-.135,w+.43,.31,.118,trim)
    if detail == 2:
        for a in (-1,1):
            b.block(t+a*w*.5,y-.17,z,.089,.106,h+.13,trim)
            b.block(t,y-.17,z+a*h*.5,w+.14,.114,.09,trim)
        b.block(t,y-.16,z-h*.213,w,.049,.047,trim)


def frontage(number,t,w,e,floors,bays,wall,roof,rise,dormers):
    y = front_y
    b = Parts()
    detail = 2 if number < 7 else 1 if number < 14 else 0
    story = (e-grade)/floors
    pitch = w/(bays+.17)
    b.block(t,y-.07,grade+.23,w,.2,.46,'stone')
    b.block(t,y-.085,e-.16,w+.055,.33,.32,trim)
    b.block(t,y-.037,e-.404,w,.146,.15,trim)
    b.block(t,y-.158,e-.07,w,.267,.148,'stone')
    b.block(t,y-.24,e+.02,w,.183,.115,'iron')
    if number not in (1,3,5,8):
        b.block(t,y-.07,grade+story,w,.24,.215,trim)
    for j in range(bays):
        x = t+(j-.5*(bays-1))*pitch
        for f in range(1,floors):
            glass = random.choice(['Sash','Sash','cool','curtain','smoke','amber','honey','amber','smoke'])
            if number == -1 and j == bays-1:
                glass = ('curtain','Sash','honey')[f-1]
            if number == 0 and f == 2 and j == 2:
                glass = 'curtain'
            width = pitch*.581
            h = min(width*1.6,story*.61)
            if number == 2 and f == floors-1:
                if j!=1:
                    glass = 'Sash'
                h *= .74
                width *= .87
            window(b,x,y,grade+story*(f+.49),width,h,glass,detail)
        # Paneled café stall with an amber transom.
        height = story*.75
        glass = random.choice(['Port light','amber','curtain','honey'])
        frame = 'bottle' if number%3 == 2 else 'Varnish' if number%3 else 'Oxford'
        b.block(x,y-.07,grade+height/2,pitch*.87,.235,height,frame)
        b.block(x,y-.19,grade+height*.541,pitch*.74,.075,height*.79,glass)
        b.block(x,y-.26,grade+height*.534,.106,.123,height*.843,frame)
        b.block(x,y-.26,grade+height*.727,pitch*.82,.135,.142,frame)
        b.block(x,y-.22,grade+height,pitch*.894,.38,.197,trim)
        if detail:
            b.block(x,y-.2,grade+.061,pitch*.91,.54,.122,'stone')
            b.block(x,y-.26,grade+height*.337,pitch*.82,.137,.09,frame)
            if j == bays//2:
                b.block(x,y-.26,grade+height*.241,pitch*.816,.14,height*.467,frame)
                for side in (-1,1):
                    b.block(x+side*pitch*.171,y-.335,grade+height*.238,pitch*.32,.034,height*.346,'iron')
                b.vertical(x+pitch*.144,y-.342,grade+height*.377,grade+height*.493,.049,'Bronze trim')
            b.block(x,y-.246,grade+height+.173,pitch*.898,.219,.095,'Bronze trim')
    if number == 2:
        for a in (-1,1):
            for offset,radius in ((0,.164),(-.373,.078)):
                b.tube((t+a*(w*.5-.03),y-.129,e+offset),
                       (t,y-.129,e+rise+offset),radius,trim)
        window(b,t,y-.03,e+rise*.36,1.09,1.58,'Sash',detail)
    else:
        b.tube((t-w/2,y+depth/2,e+rise),(t+w/2,y+depth/2,e+rise),.129,roof)
        for j in range(dormers):
            x = t+(j-(dormers-1)/2)*w/(dormers+.54)
            a = min(2.78,w/(dormers+.54)*.675)
            z = e+rise*.249
            bottom = y+.947
            b.block(x,bottom+1.65,z+1.019,a,3.3,2.05,'slate')
            b.block(x,bottom+1.61,z+2.08,a+.36,3.56,.19,'zinc')
            window(b,x,bottom,z+1.05,a*.76,1.58,random.choice(['cool','smoke','curtain','honey']),min(detail,1))
    ridge = e+rise
    x = t-w*(.22 if number%3==1 else .336)
    if number in (1,4,6,9):
        # Attic vents in the portions of the fire walls visible above the neighbour.
        for dx in (-.167,.167):
            b.block(t-w/2-.042,y+4.521+dx,e+rise*.415,.113,.177,.363,'reveal')
    b.block(x,y+5.23,ridge-.58,1.16,1.19,3.66,'stone' if number%3 else 'brick')
    b.block(x,y+5.23,ridge+1.19,1.38,1.38,.244,'iron')
    b.block(x,y+5.23,ridge+1.361,1.31,1.31,.137,'stone')
    if detail:
        for sign in (-1,1):
            b.vertical(x+.247*sign,y+5.23,ridge+1.361,ridge+1.681,.139,'brick')
    b.vertical(t-w/2+.065,y-.218,grade,e-.22,.086,'zinc')
    b.finish('Nyhavn • casements and cornices')
    if number < 12:
        lamp('Café lantern',quay(t,y-1.81,grade+3.91),187,1.25,'ffb467')


for house in houses:
    frontage(*house)

group('11  •  Moorings')
surface('Salt wash','65594f',.56,.02,('434342',(4.1,2.7,1.1),.026))
surface('Wet oak','604631',.48,0,('322c27',(5.6,6.3,.8),.029))
surface('Tide mark','576349',.31,0,('333223',(4.1,3,1),.026))
docks = Parts()
for i in range(-9,66):
    t = i*2.84
    docks.block(t,.37,grade-.22,2.799,1.08,.55,random.choice(['stone','d2c1a6','c0ad8d']))
    docks.block(t,.143,.868,2.783,.355,.748,'Salt wash' if i%3 else 'Herring')
    docks.block(t,.111,.211,2.794,.292,.546,'Tide mark')
    if i % 2 == 0:
        docks.block(t,-.047,.397,.523,.541,1.966,'Wet oak')
        docks.block(t,-.309,.927,.43,.041,.252,'iron')
        docks.tube((t,-.34,.925),(t,-.46,.925),.059,'Bronze trim',n=8)
        if i < 24:
            docks.pipe([(t+.15*sin(j*pi/8),-.453,.812+.15*cos(j*pi/8)) for j in range(17)],
                       .031,'iron',5)
    if i % 3 == 0:
        docks.vertical(t,.4,grade,grade+.381,.119,'iron')
        docks.vertical(t,.4,grade+.328,grade+.432,.181,'iron')
for i in range(10):
    docks.block(mouth-.54,2.4+i*2.84,grade-.22,1.08,2.799,.55,'stone')
docks.finish('Granite coping, bollards and oak fenders')
for t in (-8.37,5.1,27,45.773,61,80,99.19,125.23,158,182):
    x,d,z = harbour(t,.65,grade)
    h = 8.07
    city_lamp(x,d,z,h=h,power=392)
    if t<80:
        # Scroll brackets beneath the hexagonal glass lantern.
        b = Parts()
        for sign in (-1,1):
            b.pipe([(h*sign*u,0,h*v) for u,v in
                    ((.011,.666),(.031,.697),(.037,.729),(.064,.747),
                     (.078,.738),(.073,.726),(.059,.726))],.0047*h,'iron',6)
            b.tube((h*.023*sign,0,h*.766),(h*.054*sign,0,h*.791),.005*h,'iron',n=6)
        b.vertical(0,0,h*.713,h*.723,.029*h,'Bronze trim',n=16)
        b.draw('Lamps • scroll brackets',x,d,z)


group('12  •  South promenade')

def handrail(u,v,z):
    return promenade(u,v,z*1.157+.17)


rail = Parts()
for x in (-69,-61,-53,-45,-37,-29,-21,-13,-4.53,13.28,20.16,34.7,48.6,62,75,88,101,114):
    rail.block(x,-.53,.344,.99,.926,.758,'Oxford')
    rail.lathe(x,-.53,[(.67,.43),(.813,.46),(.976,.335),(4.902,.247),(5.237,.303),
                      (5.33,.384),(5.505,.352),(5.6,.169)],'Oxford')
    for h,r in [(1.06,.379),(2.55,.35),(4.85,.366),(5.42,.38)]:
        rail.vertical(x,-.53,h-.066,h+.056,r,'iron')
    ball(handrail(x,-.53,5.906),(.088,)*3,'Oxford')
for h,r in ((4.93,.148),(2.51,.106)):
    rail.tube((-69,-.53,h),(114,-.53,h),r,'Oxford',n=16)
rail.finish('South quay • cast-iron balustrade',handrail)


def cutter(start, offset, length, beam, mast_height, paint, index):
    """Plank-on-frame sailing cutter, with furled gaff, shrouds and pennant."""
    detail = 2 if index < 2 else 1 if index == 2 else 0
    timber = 'Varnish'
    rope = '413529'
    trim = 'Hull' if paint != 'Hull' else 'Bronze trim'
    # u is a longitudinal station, v is offset from the centreline.
    def point(u,v,z):
        return start+u*length, offset-u*.71+v, z

    def beam_at(u):
        return beam*(.012 + .98*sin(pi*(u**.9)*.89)**.795)

    def deck(u):
        return 2.09 + .943*(1-u)**3.7+.539*u**4

    def rim(u,side,height,ratio=1):
        return point(u-.023*(1-u)**4,side*beam_at(u)*ratio,deck(u)+height)

    # The sheer rises gently from midships. The planks flare at the bow.
    stations = [i/26 for i in range(27)]
    core, finish, rig = Parts(), Parts(), Parts()

    def plank(u,side,a):
        v = .88+.12*a-.20*min(0,a)**2
        return point(u-.021*a*(1-u)**4,side*beam_at(u)*v,deck(u)*a)
    layers = [(-.51,.13,'Keel'),(.13,.19,rope),(.19,1,paint),
              (1,1.034,trim),(1.034,1.191,timber),(1.191,1.223,trim)]
    for side in [-1,1]:
        us = stations if side < 0 else stations[::-1]
        for bottom,top,mat in layers:
            rows = [[plank(u,side,h) for u in us] for h in (bottom,top)]
            if top==1:
                plankbody = Parts()
                plankbody.strip(rows,mat)
                hulls.append(plankbody)
            else:
                core.strip(rows,mat)
        if detail:
            for k in range(1,6):
                row = [plank(u,side,.19+.134*k) for u in stations]
                finish.pipe(row,.013,'afac9f' if paint=='Hull' else 'Oxford',5)
        finish.pipe([plank(u,side,1.226) for u in stations],.074,'Oxford',8)
        finish.pipe([rim(u,side,1.16) for u in stations],.06,timber,8)
        for i in range(18):
            u = (i+.1)/18
            finish.tube(rim(u,side,.37),rim(u,side,1.154),.04,'Bronze trim',n=6)
    for side,u in [(-1,0),(1,1)]:
        for bottom,top,mat in layers:
            section = [plank(u,s,h) for h in (bottom,top) for s in (-side,side)]
            finish.add(section, [(0,1,3,2)],mat)
    core.strip([[rim(u,side,.063) for u in stations] for side in (-1,1)],'timber')
    if detail:
        for i in range(-4,5):
            finish.pipe([rim(u,i/5,.093) for u in stations],.019,rope,5)
    core.finish('Clinker-built hull',smooth=True)

    # Varnished doghouse. The angled brass running lights pick out its outline.
    cabin = .61
    top = 4.71
    half = .111
    width = beam*.545
    def block(u,z,span,w,h,m):
        finish.block(*point(u,0,z),span*length,w,h,m)
    block(.285,2.54,.145,3.08,.75,timber)
    block(.285,2.97,.153,3.24,.134,'Hull')
    block(cabin,2.764,.351,2*width+.152,1.315,timber)
    block(cabin,4.003,2*half,2*width,1.78,timber)
    block(cabin,top+.171,2*half+.029,2*width+.315,.163,'Hull')
    block(cabin,top+.052,2*half+.038,2*width+.427,.135,timber)
    for a in range(4):
        u = cabin+half*((a+.5)/2-1)
        for side in (-1,1):
            finish.block(*point(u,side*(width+.015),4.19),length*half*.428,.235,.91,'Bronze trim')
            finish.block(*point(u,side*(width+.062),4.19),length*half*.375,.224,.818,
                         'curtain' if a%3==0 else 'Port light')
    for a in range(3):
        y = width*((a+.5)/1.5-1)
        finish.block(*point(cabin-half-.004,y,4.19),.189,width*.556,.87,'honey' if a==0 else 'Sash')
    for side in (-1,1):
        for k in (.282,.486,.677,.801):
            # Each hanging rope is tied to the cap rail, with a dark canvas fender.
            x,y,_ = rim(k,side,0)
            y += side*.254
            finish.tube(rim(k,side,1.09),(x,y,2.126),.035,rope)
            finish.lathe(x,y,[(.39,.04),(.48,.148),(.71,.222),(1.54,.227),
                              (1.927,.143),(2.159,.061)],'Oxford',12)
            finish.vertical(x,y,.738,.86,.232,'iron')
    if detail:
        # Deck ventilators, forward portlights and a life ring on the wheelhouse.
        for u in (.165,.368):
            for s in (-1,1):
                x,y,z = point(u,s*1.037,deck(u))
                finish.vertical(x,y,z,z+.412,.127,'Bronze trim')
                finish.tube((x,y,z+.353),(x-.244,y,z+.391),.167,'Bronze trim',.237)
        for u in (.153,.196,.241):
            x,y,z = rim(u,-1,-.461)
            finish.tube((x,y+.24,z),(x,y-.041,z),.133,'Bronze trim',n=12)
            finish.tube((x,y-.037,z),(x,y-.055,z),.094,'Oxford',n=12)
        for i in range(24):
            def buoy_point(j):
                a = j*pi/12
                return point(cabin+.441*cos(a)/length,-width-.16,3.052+.441*sin(a))
            finish.tube(buoy_point(i),buoy_point(i+1),.089,'Hull' if i%6<2 else 'Danmark',n=8)
        for i in range(5):
            u = cabin+half*(i/2-1)
            finish.block(*point(u,-width-.105,4.18),.131,.137,1.117,'Varnish')
        for side in (-1,1):
            finish.tube(point(cabin-half,side*width,4.974),
                        point(cabin+half,side*width,4.974),.066,'Bronze trim')
    finish.finish('Fenders, guardrails and pilothouse')

    at = .39
    h = mast_height
    def spar(u,z,v=0):
        return point(u,v,z)
    mast = Parts()
    mast.tube(spar(at,2.12),spar(at,h),.239,timber,.094,n=12)
    masts.append(mast)
    for z in (3.21,4.997,h*.617,h*.755,h*.841,h*.96):
        rig.tube(spar(at,z),spar(at,z+.212),.226,'Oxford')
    rig.tube(spar(at,h-.052),spar(at,h+.87),.066,'Bronze trim')
    rig.tube(spar(at,h+.28,-.49),spar(at,h+.28,.49),.06,'Bronze trim')
    rig.tube(spar(-.126,4.023),spar(.137,2.508),.122,timber,.226)
    fore = 9.297 if index==0 else 6.555
    rig.tube(spar(0,2.823),spar(0,fore),.143,timber,.074)
    for height in [fore-.107,fore-.788,4.51]:
        rig.tube(spar(0,height-.061),spar(0,height+.061),.137,'Oxford')
    rig.tube(spar(.905,2.57),spar(.964,6.809),.099,timber,.057)
    rig.tube(spar(at,6.71),spar(.888,7.638),.209,timber,.176)
    for u,z,ratio in ((-.125,4.08,.987),(0,fore-.16,.754),(.998,3.46,.995)):
        rig.tube(spar(at,h*ratio), spar(u,z), .029,rope,n=5)
    rig.tube(spar(0,fore-.102),spar(-.125,4.08),.028,rope,n=5)
    rig.tube(spar(0,fore-.072),spar(.069,3.28,-1.14),.022,rope,n=5)
    for side in (-1,1):
        rig.tube(spar(at,h*.716),spar(at,h*.716,side*1.89),.067,'Oxford')
        for j in (-1,0,1):
            pos = rim(at+j*.066,side,1.02)
            rig.tube(pos,spar(at,h*(.944 if j==0 else .716)),.029,rope,n=5)
        if detail==2:
            for i in range(24):
                f = i/25
                # Ratlines stay tensioned between the two lower shrouds.
                a,b = (Vector(rim(at+j*.066,side,1.026)).lerp(Vector(spar(at,h*.716)),f)
                       for j in (-1,1))
                rig.tube(a,b,.014,rope,n=5)
    # Gathered sail in scalloped folds, bound to the boom.
    def fold(q,a):
        r = .327+.119*abs(sin(8*q*pi))**.534
        return spar(.404+q*.459,6.31+.92*q+r*sin(a),r*cos(a))
    rig.strip([[fold(i/64,2*pi*j/12) for j in range(12)] for i in range(65)],'Hull',True)
    for i in range(9):
        x,y,z = fold(i/8,pi/2)
        rig.pipe([(x,y+.373*cos(j*pi/8),z+.494*sin(j*pi/8)-.195) for j in range(17)],.033,rope,6)

    # A small Dannebrog, modelled as a folded field with an off-centre cross.
    def banner(q,z):
        return spar(.957+.058*q,5.22+z*1.443+.171*sin(7*q+z*.4),.294*sin(8.42*q)-q*1.883)
    flag = Parts()
    intervals = [0,.14,.258,.368,.48,.59,.71,.84,1]
    for a,b in zip(intervals,intervals[1:]):
        for i,j in [(0,.429),(.429,.571),(.571,1)]:
            mat = 'Hull' if a==.258 or i==.429 else 'cb1028'
            flag.strip([[banner(q,z) for q in (a,b)] for z in (i,j)], mat)
    flag.finish('Dannebrog')['breeze'] = 1.0
    for k,shift in ((.023,-3.6),(.961,2.8)):
        p = Vector(rim(k,1,.64))
        q = Vector((start+k*length+shift,.338,grade+.245))
        rig.pipe([p.lerp(q,i/12)-up*(.548*sin(pi*i/12)) for i in range(13)],.048,rope,6)
    rig.tube(spar(at,h-.75),spar(at,h-.51),.169,'opal')
    rig.finish('Standing rigging and furled sail')
    if detail:
        lamp('Mooring light',quay(*spar(.242,4.06,-beam-1.492)),212,.73,'ffca8a')
        lamp('Deck lighting',quay(*spar(.49,4.484,-width-.44)),83,.582,'ffb365')


group('13  •  Historic vessels')
hulls, masts = [], []
cutter(20.5,-4.49,33.9,3.42,23.42,'Hull',0)
cutter(70.8,-5.14,27.9,3.33,24.76,'Oxford',1)
cutter(110,-4.28,23.8,2.91,17.76,'Herring',2)
cutter(147,-3.56,31.4,3.04,23.56,'Keel',3)
cutter(-15,-4.35,22.8,3.01,18.54,'Keel',2)


group('09  •  Masts and hulls')
for hull in hulls:
    hull.finish('Clinker-built hull',smooth=True)
for mast in masts:
    mast.finish('Spruce mast')

group('14  •  Granite setts')
for i,(light,dark) in enumerate([('a69e9c','686065'),('c4af92','836e64'),('afa29b','746964'),
                                ('b7aba0','69656a'),('968e88','5f5651'),('b8b1a8','867964')]):
    surface(f'Sett {i}',light,.68,0,(dark,(3.1,2.8,3.3),.031))
edge_random = Random(236)
stones = Parts()
kerb = Parts()
for i in range(-17,18):
    kerb.block(3.44*i,-.624,.061,3.413,1.556,.287,random.choice(['stone','Sett 5','stone']))
for i in (-20,-19,-18,*range(18,34)):
    kerb.block(3.44*i,-.624,.061,3.413,1.556,.287,edge_random.choice(['stone','Sett 5','stone']))
kerb.finish('Hammer-dressed granite kerb',promenade,.071)
for i in range(31):
    y = -1.89-i*.971
    for j in range(-50,80):
        x = 1.459*(j+.45*(i%2))
        palette = random if abs(x)<=20 else edge_random
        stones.block(x+palette.uniform(-.018,.018),y,.019,1.404,.938,palette.uniform(.135,.179),
                     f'Sett {palette.randrange(6)}')
stones.finish('Nyhavn • hand-laid setts',promenade,.069)

# Two pools of warm light from the cafés.
lamp('South quay • terrace',promenade(1.5,-12.2,11.89),36,.44,'ffd198')
lamp('South quay • street',promenade(18.83,1.14,11.65),19,.32,'ffc480')

surface('Tyre','252521',.64,0,('131418',(7.4,7,7),.023))
surface('Enamel','25464a',.21,.55,('0d1b1e',(3.7,3.9,4.1),.007))
surface('Hide','955022',.36,0,('48251a',(3.3,3.6,4.8),.017))
surface('Nickel','a2acab',.217,.8)
surface('Reflector','eb2c16',.16,.13,glow=.68)
group('15  •  City bicycle')


def bicycle():
    def bicycle_space(x,y,z):
        return promenade(2.8+x/.18, -2.438+(y+.085*z)/.18, .106+z/.18)

    frame, cycle, accents = Parts(), Parts(), Parts()
    black, silver, green = 'Tyre','Nickel','Enamel'
    def tube(a,b,r,m,t=None,n=12):
        frame.tube(a,b,r,m,t,n)

    def sweep(path,r,mat,n=12):
        # Transport a circular cross section around the tube. This also keeps
        # specular highlights intact around the fork ends and curved bars.
        rings = []
        for i,p in enumerate(path):
            tangent = (Vector(path[min(i+1,len(path)-1)]) - Vector(path[max(0,i-1)])).normalized()
            if i==0:
                u = tangent.orthogonal().normalized()
            u = (u-tangent*tangent.dot(u)).normalized()
            v = tangent.cross(u)
            rings.append([Vector(p)+r*(u*cos(2*pi*j/n)+v*sin(2*pi*j/n)) for j in range(n)])
        cycle.strip(rings,mat,True)

    def curve(a,b,c,d,r,mat,n=22):
        p,q,u,v = map(Vector,(a,b,c,d))
        def at(t):
            return p*(1-t)**3+q*(3*t*(1-t)**2)+u*(3*t*t*(1-t))+v*t**3
        sweep([at(i/n) for i in range(n+1)],r,mat)

    base = 1.073
    radius = .354
    def wheel(hub):
        def on_wheel(r,y,t):
            return hub+r*cos(t),y,radius+r*sin(t)
        # Narrow reflective sidewalls and a polished box-section rim.
        for rad,width,mat in [(.333,.022,black),(.315,.006,'908679'),(.306,.009,silver)]:
            sweep([on_wheel(rad,0,i*pi/42) for i in range(85)],width,mat)
        tube((hub,-.066,radius),(hub,.066,radius),.019,silver,n=20)
        for side in (-1,1):
            tube((hub,side*.026,radius),(hub,side*.033,radius),.033,silver,n=16)
            tube((hub,side*.054,radius),(hub,side*.065,radius),.024,'Oxford',n=6)
        for i in range(36):
            t = i*pi/18
            j = (1 if i%2 else -1)
            tube(on_wheel(.027,.031*j,t+.974*(1 if i%4>1 else -1)),
                 on_wheel(.305,0,t),.00169,silver,n=5)
        lo,hi = (-.346,2.09) if not hub else (.058,3.336)
        cycle.strip([[on_wheel(.377-.008*(a/4)**2,.0075*a,t)
                      for a in range(-4,5)] for t in [lo+(hi-lo)*i/48 for i in range(49)]],green)
        for side in (-1,1):
            for t in ((.05,.838) if not hub else (.301,1.002)):
                tube(on_wheel(.015,side*.038,t),on_wheel(.371,side*.029,t),.0034,silver)

    wheel(0)
    wheel(base)

    # Steel step-through frame, small chrome collars and swept fork blades.
    pedal = (.609,0,.289)
    head = (.164,0,.721)
    tube(pedal,(.763,0,.781),.021,green)
    tube((.759,0,.77),(.797,0,.893),.014,silver)
    tube((.748,0,.73),(.759,0,.775),.024,'Oxford')
    tube((.155,0,.693),(.23,0,.931),.024,green)
    tube((.225,0,.917),(.234,0,.945),.026,silver)
    tube((.163,0,.706),(.174,0,.746),.026,silver)
    curve(head,(.31,0,.573),(.475,0,.33),pedal,.024,green)
    curve((.216,0,.879),(.339,0,.716),(.414,0,.417),(.66,0,.442),.017,green)
    for s in (-1,1):
        curve((0,.044*s,radius),(.123,.036*s,.445),(.083,.047*s,.564),head,.0127,green)
        tube((base,.043*s,radius),(.608,.039*s,.289),.01,green)
        tube((base,.043*s,radius),(.749,.014*s,.744),.009,green)
        tube((base,.044*s,radius),(1.237,.063*s,.769),.0052,'Oxford')
        tube((base,.044*s,radius),(.986,.062*s,.769),.0052,'Oxford')
        curve((.728,0,.717),(.843,.037*s,.787),(.846,.062*s,.766),(1.342,.062*s,.769),.007,'Oxford')
        tube((.619,.049*s,.29),(.626,.08*s,.296),.024,silver)
    for j in range(4):
        x = .922+j*.14
        tube((x,-.066,.77),(x,.066,.77),.0056,'Oxford')
    accents.block(1.402,0,.527,.032,.075,.053,'Oxford')
    accents.block(1.423,0,.527,.018,.071,.042,'Reflector')

    # Hub drive, chain, pedals and kickstand.
    tube((.609,-.103,.289),(.609,.103,.289),.025,silver)
    for hub,z,r in ((.609,.289,.102),(base,radius,.039)):
        sweep([(hub+r*cos(i*pi/26),-.072,z+r*sin(i*pi/26)) for i in range(53)],.008,'Oxford')
        for i in range(6):
            t = i*pi/3
            tube((hub,-.072,z),(hub+r*cos(t),-.072,z+r*sin(t)),.006,'Oxford')
    for s in (-1,1):
        tube((.609,-.072,.289+s*.102),(base,-.072,radius+s*.039),.0057,'Oxford')
        x,z = .609+s*.134,.289+s*.079
        tube((.609,.096*s,.289),(x,.096*s,z),.014,silver,.009)
        accents.block(x,.147*s,z,.074,.101,.021,black)
        accents.block(x,.199*s,z,.062,.005,.011,'Bronze trim')
    tube((.804,-.047,.316),(.893,-.162,.003),.009,'Oxford')
    # Sprung leather saddle, matching grips, bell and dynamo light.
    for s in (-1,1):
        for j in range(3):
            tube((.836,.054*s,.852+.013*j),(.836,.054*s,.86+.013*j),.017,'Oxford')
        tube((.756,.041*s,.857),(.847,.059*s,.866),.0069,'Oxford')
    saddle = [(.651,.009,.91),(.667,.026,.909),(.737,.038,.902),(.814,.081,.911),
              (.853,.093,.922),(.878,.088,.922),(.901,.047,.92),(.906,.004,.916)]
    cycle.strip([[(x,w*cos(j*pi/10),z+.022*sin(j*pi/10))
                  for j in range(20)] for x,w,z in saddle],'Hide',True)
    curve((.23,0,.934),(.265,0,1.028),(.246,0,1.047),(.187,0,1.073),.0146,silver)
    for s in (-1,1):
        curve((.187,0,1.073),(.15,.227*s,1.121),(.173,.174*s,1.15),
              (.283,.252*s,1.116),.0115,silver)
        tube((.273,.244*s,1.12),(.36,.299*s,1.098),.018,'Hide')
        tube((.277,.242*s,1.118),(.284,.249*s,1.114),.02,'Bronze trim')
        tube((.261,.234*s,1.107),(.316,.284*s,1.065),.005,silver)
        curve((.257,.221*s,1.11),(.124,.087*s,1.095),(-.025,.124*s,.889),
              (.164,.028*s,.759),.0033,black)
    frame.lathe(.22,-.173,[(1.116,.012),(1.141,.027),(1.154,.024),(1.162,.009)],'Bronze trim',20)
    tube((.153,0,.785),(.059,0,.796),.017,silver,.042,n=20)
    tube((.059,0,.796),(.051,0,.797),.039,'Limewash',n=20)
    frame.finish('Bicycle • spokes and hardware',bicycle_space)
    cycle.finish('Bicycle • rolled steel, rims and saddle',bicycle_space,smooth=True)
    accents.finish('Bicycle • pedals and reflector',bicycle_space,.017)


bicycle()


group('16  •  Hydrangeas')
petals = Batch([foliage('Hydrangea • '+m,m) for m in ('c94266','f67799','ff95ab','ffadc2','ffd3d0','fff7e6')])
greenery = Batch([foliage('Hydrangea leaf • '+m,m) for m in ('335428','506726','7d902e','a3b441','6f8d2b')])
for i,(a,b) in enumerate([('b27546','754526'),('97613c','5d3d2a'),('ac7450','744021'),('965931','5a3423')]):
    surface(f'Stave {i}',a,.59,0,(b,(6.1,6.1,.82),.022))


def tub(origin,r,hero=False,random=random):
    """Tapered oak staves and peened iron hoops, planted with mophead hydrangeas."""
    def local(x,y,z):
        return origin + xyz(x*r,y*r,z*r)
    b = Parts()
    count = 27 if hero else 18
    for i in range(count):
        a = i*2*pi/count
        profile = [(.018,.84),(.204,.876),(1.03,.999),(1.69,1.053),(1.874,1.074),(1.889,.972)]
        b.strip([[(w*cos(a+q),w*sin(a+q),z) for q in (0,6.049/count)] for z,w in profile],f'Stave {i%4}')
        if hero:
            for z,w in [(.419,.923),(1.413,1.047)]:
                p = a+pi/count
                b.tube((w*cos(p),w*sin(p),z),((w+.027)*cos(p),(w+.027)*sin(p),z),.023,'iron')
    for z,w in [(.419,.923),(1.413,1.047)]:
        b.lathe(0,0,[(z-.067,w-.021),(z-.048,w+.009),(z+.042,w+.016),(z+.064,w)],'iron',count)
    b.lathe(0,0,[(.058,.827),(1.876,.985)],'earth',count)
    b.vertical(0,0,1.783,1.858,.999,'earth',n=count)
    b.finish('Oak and wrought iron tubs',local)
    for i in range(17 if hero else 9):
        a = i*2.39996
        u = Vector((cos(a),sin(a),0))
        spread = .78 if i<10 else .263
        h = random.uniform(2.34,3.667)-.35*spread
        center = local(u.x*spread,u.y*spread,h)
        center += u*(r*random.uniform(.139,.562))
        p = local(.505*u.x,.505*u.y,1.8)
        rod(p,center,.024*r,'49602d',.016*r,6)
        # Broad, slightly folded leaves. Bend the lowest ones over the rim.
        for j in range(12 if hero else 7):
            v = Vector((cos(a+j*2.4),sin(a+j*2.4),0))
            t = random.uniform(.05,.79)
            start = p.lerp(center,t)
            end = start+v*r*random.uniform(.39,.771)+up*r*random.uniform(-.41,.25)
            mid = start.lerp(end,.564)+up*r*.18
            side = up.cross(v)*r*random.uniform(.1,.21)
            col = random.choice([0,0,1,1,2,3,4])
            for sign in (-1,1):
                greenery.face([start,mid+side*sign-up*r*.059,end,mid],col)
        # Clusters of individual four-petalled florets, pale around their edges.
        col = random.choice([0,1,1,2,2,3,4])
        n = 67 if hero else 28
        width = random.uniform(.193,.34)*r
        for j in range(n):
            az = j*2.39996+a
            z = 1-1.566*(j+.5)/n
            normal = Vector((cos(az)*sqrt(1-z*z),sin(az)*sqrt(1-z*z),z))
            v = normal.orthogonal().normalized()
            w = normal.cross(v)
            p0 = center + normal*width*random.uniform(.83,.977)
            for k in range(4 if hero else 2):
                t = k*pi*.5+az
                leaf = (v*cos(t)+w*sin(t))*width*(.177 if hero else .423)
                side = normal.cross(leaf)*.738
                middle = p0+leaf*.644
                petals.face([p0,middle-side,p0+leaf+normal*width*.093,middle+side],col+random.randrange(2))


tub(promenade(-3.64,-10.26,.11),.4,True)
for t,y in ((8.9,1.79),(11.61,2.18),(24.8,2.4),(43.7,2.39),(59,1.957),(97,1.53)):
    tub(quay(t,y,grade),.74)
tub(quay(-11.47,2.21,grade),.84,random=edge_random)
petals.flush('Hydrangea panicles')['breeze'] = .38
greenery.flush('Hydrangea leaves')['breeze'] = .38
# The pollarded limes sit between neighbouring café terraces. Each short
# bough carries separate lobes of foliage, leaving space to see the fork,
# the hanging shoots and a little of the shopfront through the crown.
limes, leaves_on_quay = Parts(), Parts()
lime_green = [foliage('Nyhavn leaf '+str(i), col, (shade, (5.8,6.4,6.6),.013))
              for i,(col,shade) in enumerate((
                  ('38512d','293b25'),('516732','304127'),('6d8239','415d30'),
                  ('92a048','596a29'),('b4bb61','859647')))]


def linden(t, v, h):
    rng = Random(round(t*181+.53*v))
    u = rng.uniform
    trunk = Vector((t,v,grade))
    shoulder = trunk + Vector((u(-.024,.029),-.017,u(.378,.432)))*h
    limes.vertical(t,v,grade-.063,grade+.121,.841,'stone',n=16)
    limes.vertical(t,v,grade+.112,grade+.136,.757,'earth',n=16)
    limes.lathe(t,v,[(grade+.092,.794),(grade+.192,.794),(grade+.192,.721),
                     (grade+.136,.721)],'bronze',16)
    limes.limb([trunk, trunk.lerp(shoulder,.411)+Vector((.046,.016,0)), shoulder],
               .026*h, .016*h)

    def spray(p, size, tint):
        radius = Vector((size*u(.89,1.21),size*u(.746,.881),size*u(.887,1.259)))
        angle = u(0,2*pi)
        rings = []
        # Tilted and offset rings avoid round, cottony silhouettes.
        for dz,width in ((-.826,.471),(-.374,.936),(.341,.987),(.795,.571)):
            angle += .344
            ring = []
            for j in range(7):
                a = angle+j*2*pi/7
                s = width*u(.726,1.208)
                ring.append(p + Vector((radius.x*(s*cos(a)+.131*dz),
                                        radius.y*s*sin(a),radius.z*(dz+u(-.229,.164)))))
            rings.append(ring)
        leaves_on_quay.strip(rings[:2],lime_green[max(0,tint-1)],True)
        leaves_on_quay.strip(rings[1:],lime_green[tint],True)
        leaves_on_quay.add(rings[0]+rings[3],[(6,5,4,3,2,1,0),(7,8,9,10,11,12,13)],
                           lime_green[tint])
        # Broad pointed sprays at the silhouette catch the evening light.
        for j in range(9):
            azimuth = angle+j*2.4
            axis = Vector((cos(azimuth),sin(azimuth),u(-.63,.94)))
            stem = p+axis*size*.616
            point = p+axis*size*u(1.01,1.501)-up*size*.157
            for sign in (-1,1):
                edge = Vector((-axis.y,axis.x,u(-.33,.45)))*size*.383*sign
                c = stem.lerp(point,.467)+edge*.507+up*size*.114
                tip = point+edge*.684
                tone = max(0,min(4,tint+rng.choice((-1,0,0,1))))
                leaves_on_quay.add([stem,c-edge*.474,tip,c+edge*.494],
                                  [(0,1,2),(0,2,3)],lime_green[tone])

    for i in range(8):
        a = 2.4*i + u(-.217,.248)
        s = u(.181,.245) if i < 4 else u(.088,.142) if i < 7 else .012
        branch = Vector((s*cos(a),s*sin(a)*.543,.149+.037*i+u(-.033,.034)))*h
        elbow = shoulder + branch*.607-up*.034*h
        bud = shoulder + branch
        limes.limb([shoulder,elbow,elbow.lerp(bud,.412)],.0128*h,.0071*h)
        leaves_on_quay.tube(elbow,bud,.008*h,'Bark',.0033*h,5)
        tint = rng.choice((1,1,2) if i < 4 else (1,2,2,3))
        spray(bud,h*u(.090,.115),tint)
        for side in (-1,1):
            angle = a+side*1.33
            tip = bud+Vector((.107*cos(angle),.069*sin(angle),u(-.113,.097)))*h
            spray(tip,h*u(.062,.086),rng.choice((tint,tint,2,3)))


for t,y,h in ((4.11,4.34,8.786),(24.1,4.15,7.619),(40.12,4.12,6.848),
              (58.6,4.1,6.94),(81.3,4.36,8.24),(114.1,4.3,7.9),(149,4.31,9.44),(178.4,5.2,9.2)):
    linden(t,y,h)
limes.finish('Nyhavn • pollarded limes')
leaves_on_quay.finish('Linden canopy • Nyhavn')['breeze'] = .31


group('17  •  Harbour cafés')
surface('Parasol','fff8e9',.64,0,('edcfaa',(5,5,4),.003))
surface('Cane','dfae71',.5,0,('ad6935',(6,6,8),.009))
surface('Harbour canvas', 'f2d7ab', .75, texture=('cfaf83',(5,6,3),.004))
surface('Mist canvas', 'd5ded6', .72, texture=('acbdb6',(6,5,4),.004))
surface('Sewn edge', '91563c', .77)
surface('Danish blue', '375060', .74)


def terrace(t,y,r):
    b = Parts()
    detail = t<54
    # A low cast iron foot and a warm timber spar remain visible between
    # the two tables. Vary the hems and heights as the cafés change hands.
    warm = int(t/26)%2 == 0
    canvas = 'Harbour canvas' if warm else 'Mist canvas'
    hem = 'Sewn edge' if warm else 'Danish blue'
    peak = grade+4.122 + r*.321 + .122*sin(t*1.7)
    b.vertical(t,y,grade,grade+.161,.415,'Oxford',.372,10)
    b.vertical(t,y,grade+.155,grade+.343,.295,'iron',.202,10)
    b.vertical(t,y,grade+.337,peak+.089,.122,'Wet oak',.107,10)
    for z in (grade+.41, peak-1.471):
        b.vertical(t,y,z-.084,z+.067,.159,'Bronze trim',n=10)
    b.vertical(t,y,peak-.041,peak+.157,.166,'Bronze trim',.072,10)
    for i in range(8):
        a = i*pi/4+.17
        ends = [Vector((t+r*cos(v),y+r*sin(v),peak-r*.369)) for v in (a,a+pi/4)]
        p,q = ends
        apex = Vector((t,y,peak))
        b.add([apex,p,q],[(0,1,2)],'Parasol' if i%2 else canvas)
        b.tube(p,apex,.029,'stone',n=5)
        b.tube(p.lerp(apex,.239),(t,y,peak-1.47),.046,'Wet oak',n=5)
        edge = [p.lerp(q,j/6) for j in range(7)]
        lower = [v-up*(.147+.088*sin(j*pi/6)) for j,v in enumerate(edge)]
        b.strip([lower,edge],'Parasol')
        b.strip([[v-up*.064 for v in lower],lower],hem)

    for side in (-1,1):
        x = t+side*r*.41
        b.vertical(x,y,grade,grade+.102,.361,'iron')
        b.vertical(x,y,grade,grade+1.29,.082,'iron')
        b.vertical(x,y,grade+1.19,grade+1.302,.686,'Varnish',n=12)
        b.vertical(x,y,grade+1.302,grade+1.335,.692,'Cane',n=12)
        b.vertical(x+.178,y,grade+1.34,grade+1.581,.091,'opal')
        for guest in (-1,1):
            def seat(u,v,z,guest=guest,x=x,a=side*.276):
                return x+u*cos(a)-v*sin(a), y+guest*1.092+v*cos(a)+u*sin(a), grade+z
            b.vertical(*seat(0,0,.79),grade+.906,.441,'Varnish',n=10)
            for i in (-1,1):
                for j in (-1,1):
                    b.tube(seat(.352*i,.347*j,0),seat(.265*i,.264*j,.825),.038,'Cane',n=6)
                b.tube(seat(i*.323,guest*.207,.85),seat(i*.43,guest*.193,1.693),.041,'Cane',n=6)
            path = [seat(.43*sin(u),guest*(.062+.411*cos(u)),1.657+.105*cos(u))
                    for u in [i*.33 for i in range(-4,5)]]
            b.strip([[Vector(p)-up*.491 for p in path],path],'Cane')
            if detail:
                b.pipe(path,.046,'Varnish',5)
    b.finish('Nyhavn • canvas and bentwood')
    if detail:
        lamp('Table lantern',quay(t,y-.451,grade+2.637),66,.584,'ffb96d')


for t,r in ((-8,2.583),(-2,2.47),(14.6,2.631),(20.38,2.71),(30.36,2.53),(35.86,2.48),
            (47.9,2.57),(53.88,2.69),(67,2.51),(72.76,2.57),(87.7,2.6),(94.28,2.48),
            (121.5,2.71),(131,2.6),(143,2.44)):
    terrace(t,3.337,r)


group('18  •  Pantiles')


def pantiles(number,t,w,e,roof,rise):
    b = Parts()
    front = number == 2
    length = depth if front else w
    run = w/2 if front else depth/2+.13
    courses = round(sqrt(run**2+rise**2)/.565)
    tiles = round(length/.461)
    palette = (['343942','505357','4e545d'] if roof=='slate' else
               ['9f4324','b5492d','ae4d2c','9a4028'] if roof=='redtile' else
               ['93412a','a85431','a94b2a','8d3a21'])
    def section(i,q,lip):
        # Roll mouldings catch a line of sun beside the shallow valleys.
        pts = []
        for k,bend in enumerate([.025,.019,.069,.029,.025]):
            along_tile = (i+k*.25)*length/tiles
            z = e+q*rise+lip+bend
            if front:
                p = t-run+q*run,front_y+length-along_tile,z
            else:
                p = t-w/2+along_tile,front_y-.13+q*run,z
            pts.append(p)
        return pts
    for j in range(courses):
        for i in range(tiles):
            b.strip([section(i,j/courses-.006,.056),section(i,(j+1)/courses,.013)],random.choice(palette))
    b.finish('Nyhavn • weathered tiles')


for number,t,w,e,_,_,_,roof,rise,_ in houses[:8]:
    pantiles(number,t,w,e,roof,rise)


# A clock tower looks over the roofs from the lane behind the row.
group('19  •  Tower in Store Strandstræde')
b = Parts()
b.block(0,0,1.962,1.12,1.45,3.924,'brick')
for h,r in ((2.69,1.17),(3.64,1.17),(3.83,1.28),(3.933,1.24)):
    b.block(0,0,h,r,1.489,.063,'stone')
# Recessed arched doors, a brass clock and a small open belfry.
for r,y,mat in ((.305,-.742,'sandstone'),(.244,-.769,'bottle')):
    b.block(0,y,.433,2*r,.049,.866,mat)
    b.tube((0,y+.026,.866),(0,y-.026,.866),r,mat,n=24)
b.block(0,-.803,.445,.031,.018,.89,'bronze')
for r,y,mat in ((.334,-.748,'stone'),(.297,-.769,'Bronze trim'),(.251,-.788,'Oxford')):
    b.tube((0,y+.024,2.012),(0,y-.024,2.012),r,mat,n=24)
for i in range(12):
    a = i*pi/6
    b.tube((.181*cos(a),-.817,2.012+.181*sin(a)),
           (.221*cos(a),-.817,2.012+.221*sin(a)),.012,'Bronze trim',n=6)
for x,z in ((-.124,.093),(.157,.098)):
    b.tube((0,-.828,2.012),(x,-.828,2.012+z),.022,'Limewash',n=6)
for a in (-1,1):
    b.block(a*.473,-.727,1.917,.087,.056,3.835,'sandstone')
    for j in range(2):
        x = a*(.098+j*.18)
        b.block(x,-.738,3.186,.137,.03,.446,'iron')
        b.block(x,-.761,3.212,.082,.02,.367,'honey')
b.lathe(0,0,[(3.962,.803),(4.03,.728),(4.272,.579),(4.326,.427),(4.44,.31),
             (4.513,.316),(4.573,.368),(4.631,.365)],'copper',8)
for j in range(8):
    a = j*pi/4
    b.vertical(.292*cos(a),.292*sin(a),4.49,5.23,.041,'copper',n=6)
b.vertical(0,0,4.53,5.17,.144,'amber',n=8)
b.lathe(0,0,[(5.15,.353),(5.221,.399),(5.307,.339),(5.409,.232),(5.62,.168),
             (6.442,.051),(6.651,.023)],'copper',8)
b.vertical(0,0,6.622,6.862,.024,'Bronze trim')
b.tube((-.14,0,6.796),(.14,0,6.796),.018,'Bronze trim')
b.finish('Copper lantern',lambda x,y,z: quay(67+4.1*x,28+4.1*y,grade+4.1*z))


group('20  •  Quayside fragments')
weeds = Batch(['697638','8c9239','4b641f','6e7228','979333'])
fallen = Batch(['b09537','c78532','ab6625','8d8031'])
for u in (-14.7,-12.35,-7.73,-5.34,-1.38,.83,2.02,5.47,9.24,12.17,14.23,18.71):
    for _ in range(11):
        root = promenade(u+random.uniform(-.37,.37),-1.415,.071)
        v = xyz(random.uniform(-.034,.034),random.uniform(-.026,.026),0)
        tip = root + v + up*random.uniform(.021,.047)
        weeds.arch(root,tip+up*.025,tip,v.cross(up).normalized()*.007,random.randrange(5))
for _ in range(22):
    u = random.uniform(-6.3,8.32)
    v = random.uniform(-13,-1.57)
    root = promenade(u,v,.112)
    a = random.uniform(-pi,pi)
    fallen.leaf(root,root+Vector((cos(a)*.06,sin(a)*.06,.004)),.02,a+pi/2,random.randrange(4),.009)
weeds.flush('Grass between the coping stones')['breeze'] = .33
fallen.flush('Fallen linden leaves')


# Western bay. Keep its local ornament after the central row's seeded variation.
group('21  •  West corner')
frontage(*corner)
number,t,w,e,floors,bays,wall,roof,rise,dormers = corner
pantiles(number,t,w,e,roof,rise)
pitch = w/(bays+.17)
right_bay = t+(bays-1)*.5*pitch

for level in (1,2):
    sill = grade+(level+.49-.305)*(e-grade)/floors
    city_planter(*harbour(right_bay,front_y-.379,sill-.47),2.118,.443,.314,
                 mat='bottle',rot=bank_angle)

# Continue past the old end wall. In the wide view the camera can now
# follow the street to the left of the moorings.
for i,wall in enumerate(('brick','cream','white','sage','ochre','brick')):
    t = -34.5-15*i
    city_house(*harbour(t,front_y+depth/2,grade),15,depth,15+i%3,wall,
               'front' if i%3==1 else 'gable',bank_angle,floors=4,bays=4)
    city_tree(*harbour(t-2,3.9,grade),6.8,well=True)
    city_lamp(*harbour(t+4,.65,grade),h=6.5)
    b = Parts()
    b.block(t,.37,grade-.22,15,1.08,.55,'stone')
    b.block(t,.11,.45,15,.31,1.62,'Tide mark')
    b.finish('West quay')



# Behind the front row the layout follows the frame, as on a chart drawn from the lens:
# u in metres right of the centre and `top` from its upper edge. The land is level all the
# way to the Sound, so the shore, the harbour and the horizon keep one true eye level.
import backdrop as bd
from city_districts import District
from civic import frieze, lathe, rings
from numpy import interp

lens = bd.Lens()


def chart(u, top, z=tide):
    """The point (x, d) at height z that appears at u and top."""
    v, b = (.5-top)*lens.rise, z-lens.z
    a = b*(focus*lens.c+v*lens.s)/(v*lens.c-focus*lens.s)
    return lens.x+u*(a*lens.c-b*lens.s)/focus, lens.d+a


def along_line(line, u):
    return float(interp(u,[p[0] for p in line],[p[1] for p in line]))


ridge_line = [lens.see(*harbour(t,front_y+4.7,20)) for t in range(-130,mouth,8)]
city_shore = [(-28,.389),(-20,.3925),(-14,.397),(-9,.4025),(-4,.4115),(0,.421),
              lens.see(*harbour(mouth,0,0))]
holmen_shore = [(-28,.3752),(-9,.376),(0,.3815),(6,.385),(11,.389),(14,.393),(18,.397),(28,.402)]


class Quarter(bd.City):
    """Blocks on level ground, with street lamps to suit this long lens."""
    def __init__(self, name, seed, level, far, **look):
        super().__init__(name,seed,level=level,far=far,top=lens.see(0,far,level)[1],**look)
        self.base = lambda d: level

    def _lights(self):
        warm = bd._spark('ffb765',4.2,self.haze,self.sky)
        for x,d,z in self._visible(self.sparks):
            r = .034*self.size(d)**.5/lens.scale(d)
            self.batch(d,'lamps').face([(x+a*r,d,z+b*r) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))],warm)

    def terrace(self, points):
        """Paving between the blocks and the water, just below the level of the streets."""
        paving = bd._matter('a59a90',self.haze,self.sky,shade=.82,grain=.8,pools=.5)
        self.batch(points[0][1],'quays').face([(x,d,self.level-.05) for x,d in points],paving)


def marmorkirken(h):
    """The Marble Church: a ring of columns under a green dome with twelve round windows."""
    b = city_parts()
    for w,l,z in ((.6,.36,.23),(.36,.6,.23),(.5,.5,.19)):
        b.block(0,0,z*h/2,w*h,l*h,z*h,'stone')
        b.block(0,0,z*h,(w+.025)*h,(l+.025)*h,.016*h,'white')
    for k in range(4):
        for u in (-.12,0,.12):
            bd._pane(b,0,0,k*pi/2,.303*h,u*h,.03*h,.05*h,.15*h,'cool')
    lathe(b,0,0,[(.19*h,.25*h),(.255*h,.25*h),(.255*h,.218*h),(.45*h,.218*h),(.45*h,.247*h),
                 (.475*h,.247*h),(.48*h,.228*h),(.52*h,.226*h)],'stone',24)
    for k in range(12):
        a = k*pi/6
        bd._pane(b,0,0,a,.2195*h,0,.28*h,.05*h,.145*h,'cool')
        for s in (-.075,.075):
            b.vertical(*bd._turned(0,0,a+pi/12+s,0,.236*h),.255*h,.45*h,.0095*h,'white',n=5)
    curve = [((.52+.285*sin(a))*h,.222*h*cos(a)) for a in (0,.18,.38,.6,.83,1.06,1.27)]
    lathe(b,0,0,curve,'copper',36)
    for k in range(24):
        a = k*pi/12
        if k%2:
            for (z,r),(q,s) in zip(curve,curve[1:]):
                b.tube((*bd._turned(0,0,a,0,r),z),(*bd._turned(0,0,a,0,s),q),.0062*h,'copper',n=4)
        else:
            for z,r,size in ((.575,.2215,.0185),(.675,.1935,.012)):
                p, q, e = ((*bd._turned(0,0,a,0,(r+o)*h),z*h) for o in (-.03,0,.002))
                b.tube(p,q,size*h,'white',n=10)
                b.tube(p,e,.66*size*h,'smoke',n=8)
    lathe(b,0,0,[(.79*h,.078*h),(.808*h,.078*h),(.808*h,.05*h),(.885*h,.05*h),(.885*h,.066*h),(.897*h,.066*h)],'white',16)
    for k in range(8):
        bd._pane(b,0,0,k*pi/4,.0505*h,0,.818*h,.022*h,.056*h,'amber')
    lathe(b,0,0,[(.897*h,.06*h),(.917*h,.045*h),(.93*h,.02*h),(.955*h,.012*h)],'copper',16)
    b.vertical(0,0,.95*h,h,.004*h,'bronze',n=5)
    b.block(0,0,.982*h,.022*h,.004*h,.005*h,'bronze')
    return b


def amalienborg(w):
    """One of the four palaces: a centre with columns and statues between two lower pavilions."""
    b = city_parts()
    for x,a,l,z,n in ((0,.56,.4,.3,7),(-.39,.22,.34,.25,3),(.39,.22,.34,.25,3)):
        b.block(x*w,0,z*w/2,a*w,l*w,z*w,'stone')
        b.block(x*w,0,.098*w,(a+.006)*w,(l+.006)*w,.01*w,'white')
        b.block(x*w,0,z*w,(a+.02)*w,(l+.02)*w,.014*w,'white')
        frieze(b,x*w,0,[((z+.007)*w,(a-.02)*w,(l-.02)*w),((z+.075)*w,(a-.2)*w,(l-.26)*w)],'slate')
        for side in range(4):
            across, out = (a,l/2) if side%2 == 0 else (l,a/2)
            m = n if side%2 == 0 else 4
            for i in range(m):
                for v,q in ((.02,.06),(.115,.09)) if z < .3 else ((.02,.06),(.115,.09),(.235,.045)):
                    bd._pane(b,x*w,0,side*pi/2,(out+.002)*w,((i+.5)/m-.5)*across*.94*w,v*w,.032*w,q*w,'cool',steps=2)
    for i in range(6):
        b.vertical((i-2.5)*.042*w,-.212*w,.1*w,.295*w,.0075*w,'white',n=6)
    b.block(0,-.21*w,.3*w,.25*w,.03*w,.016*w,'white')
    for i in range(9):
        b.block((i-4)*.066*w,-.2*w,.325*w,.01*w,.01*w,.036*w,'white')
    return b


def vor_frelsers(h):
    """Our Saviour's Church. A gilded stair winds four times around the outside of the spire."""
    b = city_parts()
    for w,l in ((.2,.5),(.5,.2)):
        b.block(0,.24*h,.1*h,w*h,l*h,.2*h,'brick')
        frieze(b,0,.24*h,[(.2*h,(w+.02)*h,(l+.02)*h),(.315*h,max(.01,w-.21)*h,max(.01,l-.21)*h)],'slate')
    for x in (-.17,-.1,.1,.17):
        bd._pane(b,0,.14*h,0,.0015*h,x*h,.03*h,.032*h,.14*h,'cool')
    bd._shaft(b,0,0,0,.46*h,.115*h,'brick','stone',4,clock=True)
    b.block(0,0,.465*h,.132*h,.132*h,.018*h,'white')
    for k in range(4):
        b.vertical(*bd._turned(0,0,k*pi/2+pi/4,0,.084*h),.47*h,.5*h,.009*h,'bronze',.004*h,n=5)
    lathe(b,0,0,[(.47*h,.054*h),(.6*h,.05*h),(.605*h,.062*h),(.615*h,.062*h)],'5b4a3c',8,pi/8)
    for k in range(8):
        bd._pane(b,0,0,k*pi/4,.0475*h,0,.485*h,.022*h,.09*h,'cool',steps=3)
        b.vertical(*bd._turned(0,0,k*pi/4+pi/8,0,.056*h),.47*h,.6*h,.0045*h,'bronze',n=4)
    def body(z):
        return (.05-.04*(z-.61)/.29)*h
    lathe(b,0,0,[(z*h,body(z)) for z in (.61,.7,.8,.9)],'4a4540',10)
    steps = 72
    def stair(i, out, lift=0.):
        z, a = .612+.288*i/steps, -i*8*pi/steps
        r = body(z)+out*h
        return r*sin(a), -r*cos(a), (z+lift)*h
    for i in range(steps):
        lower, upper = stair(i,.017), stair(i+1,.017)
        b.face([stair(i,-.002),lower,upper,stair(i+1,-.002)],'5b4a3c')
        rail = [lower,upper,stair(i+1,.017,.016),stair(i,.017,.016)]
        b.face(rail,'bronze')
        b.face(rail[::-1],'bronze')
    lathe(b,0,0,[(.9*h,.022*h),(.91*h,.022*h),(.913*h,.006*h),(.93*h,.017*h),(.945*h,.017*h),(.96*h,.004*h),
                 (.985*h,.006*h),(h,.002*h)],'bronze',10)
    return b


def operaen(w):
    """The Opera: a ribbed glass shell under one enormous flat roof that reaches over the quay."""
    b = city_parts()
    b.block(0,.03*w,.006*w,.9*w,.6*w,.012*w,'stone')
    for s in (-1,1):
        b.block(s*.31*w,.1*w,.078*w,.24*w,.36*w,.132*w,'sandstone')
        for z in (.035,.07,.105):
            b.block(s*.31*w,-.082*w,z*w,.21*w,.006*w,.017*w,'curtain')
    def shell(z, r):
        return [(r*.245*w*cos(a),(-.05-.17*r*sin(a))*w,z*w) for a in [pi*k/14 for k in range(15)]][::-1]+[
            (.2*w,.16*w,z*w),(-.2*w,.16*w,z*w)]
    rows = [(.012,.86),(.036,.93),(.06,.975),(.084,1.),(.108,.99),(.132,.95),(.154,.89)]
    for (z,r),(q,s) in zip(rows,rows[1:]):
        rings(b,[shell(z,r),shell(q-.006,s)],'honey',False)
        rings(b,[shell(q-.006,s*1.012),shell(q,s*1.012)],'zinc')
    frieze(b,0,.02*w,[(.158*w,.97*w,.6*w),(.166*w,w,.63*w),(.173*w,w,.63*w),(.175*w,.98*w,.61*w)],'e9e7e2')
    b.block(0,.1*w,.206*w,.4*w,.24*w,.062*w,'sandstone')
    b.block(0,.1*w,.238*w,.41*w,.25*w,.006*w,'e9e7e2')
    return b


def amager_bakke(l):
    """The power station with a ski slope on its roof, l metres long, high at the northern end."""
    b = city_parts()
    skin = bd.facade('a9b2ba',.036*l,.034*l,pane=(.8,.34),frame='c6cdd2',glass=('4a5a64','7d95a3'),lit=.3)
    y = .15*l
    top = [(-.5,.36),(-.44,.425),(-.36,.42),(-.2,.33),(0,.215),(.2,.125),(.36,.075),(.5,.055)]
    for side in (-1,1):
        wall = [(x*l,side*y,0) for x in (-.5,.5)]+[(x*l,side*y,z*l) for x,z in top[::-1]]
        b.face(wall if side < 0 else wall[::-1],skin)
    b.face([(-.5*l,y,0),(-.5*l,-y,0),(-.5*l,-y,.36*l),(-.5*l,y,.36*l)],skin)
    b.face([(.5*l,-y,0),(.5*l,y,0),(.5*l,y,.055*l),(.5*l,-y,.055*l)],skin)
    for k,((x,z),(q,t)) in enumerate(zip(top,top[1:])):
        for a,c,m in ((-1.03,-.3,'7f9a5a'),(-.3,.62,'a9bb74'),(.62,1.03,'7f9a5a')):
            b.face([(x*l,a*y,z*l),(q*l,a*y,t*l),(q*l,c*y,t*l),(x*l,c*y,z*l)],m if k > 1 else 'c9cdd0')
    lathe(b,-.4*l,.03*l,[(.38*l,.036*l),(.5*l,.03*l),(.6*l,.024*l),(.62*l,.012*l)],'d5d8da',8)
    b.block(-.4*l,0,.612*l,.016*l,.016*l,.016*l,bd._spark('ff4a30',9.))
    return b


def mastekranen(h):
    """The masting sheers of 1750 on Nyholm, a tapering house with a timber boom."""
    b = city_parts()
    bd._square(b,0,0,[(0,.3*h),(.3*h,.25*h),(.78*h,.19*h)],'8d4f3b')
    bd._square(b,0,0,[(.78*h,.23*h),(.92*h,.06*h)],'4a4540')
    for z in (.18,.38,.58):
        b.block(0,0,z*h,.27*h-.1*z*h,.27*h-.1*z*h,.012*h,'white')
        bd._pane(b,0,0,0,.138*h-.05*z*h,0,(z-.1)*h,.05*h,.07*h,'amber')
    for y in (-.05,.05):
        b.tube((-.1*h,y*h,.72*h),(.36*h,0,h),.017*h,'4a4540',n=4)
    b.tube((-.14*h,0,.66*h),(-.02*h,0,.96*h),.013*h,'4a4540',n=4)
    b.tube((-.02*h,0,.95*h),(.35*h,0,.99*h),.006*h,'4a4540',n=3)
    b.tube((.345*h,0,.99*h),(.345*h,0,.55*h),.004*h,'iron',n=3)
    return b


def dannebrog(l):
    """The royal yacht: white hull, gilded line, buff funnel and three bare masts."""
    b = city_parts()
    plan = ((-.47,-.3),(-.3,-.5),(.2,-.5),(.4,-.26),(.5,0),(.4,.26),(.2,.5),(-.3,.5),(-.47,.3))
    def deck(z, s, lift=0.):
        return [(x*l*s,y*.15*l*s,z*l+lift*l*x*x) for x,y in plan]
    rings(b,[deck(-.03,.9),deck(.012,.95),deck(.014,.955),deck(.05,1.,.06)],'f7f4ea')
    rings(b,[deck(.045,1.004,.06),deck(.052,1.004,.06)],'bronze',False)
    for x,w,z,t,y in ((-.03,.6,.072,.045,.055),(.02,.42,.108,.03,.049),(.1,.12,.136,.03,.043)):
        b.block(x*l,0,z*l,w*l,2*y*l,t*l,'f7f4ea')
        for s in (-1,1):
            b.block(x*l,s*(y+.001)*l,z*l,.92*w*l,.003*l,.36*t*l,'honey')
    b.tube((-.05*l,0,.12*l),(-.065*l,0,.23*l),.026*l,'e2b45c',n=10)
    for x,z in ((.24,.42),(-.02,.4),(-.29,.37)):
        b.tube((x*l,0,.06*l),((x-.02)*l,0,z*l),.0055*l,'e2b45c',.003*l,n=5)
    return b


def horizon():
    """Frederiksstaden, the harbour, Holmen and Christianshavn, the Sound and Sweden."""
    group('22  •  Lanes behind Nyhavn')
    for row,(v,deep,veil,storey,stop) in enumerate(((26,11,.067,3.78,50),(46,13,.12,3.2,84))):
        street = District('Merchant courtyards',1826+row,veil)
        r = street.rng
        t = -67-16*row
        while t < stop:
            w = r.uniform(10.1,min(16.7,max(10.2,stop-t)))
            mid = t+w/2
            t += w
            floors = r.choice((3,4,4,4,5) if row == 0 else (3,4,4))
            street.house(*harbour(mid,v+r.uniform(-.88,.88),grade),w,deep,floors*storey*r.uniform(.92,1.08),floors,
                         r.choice(('white','sage','rose','cream','ochre','brick','redbrick')),
                         r.choice(('slate','tile','redtile','tile','zinc')),bank_angle,
                         style=r.choice(('hip','gable','hip','front','gable','gable')),dormers=True,
                         chimneys=r.choice((1,1,2)))

    group('23  •  Frederiksstaden')
    city = Quarter('Frederiksstaden',1749,-.74,262.,start=-60.,near=40.,shrink=.34,storey=3.1,pitch=2.2,
                   cell=(34.,27.),street=2.,turn=bank_angle+.17,haze=(.05,.34))
    shore = [chart(*p) for p in city_shore]
    city.terrace([harbour(-116,40,0)[:2],harbour(mouth,40,0)[:2],*shore[::-1]])
    city.put(marmorkirken(26.),*chart(-7.2,.436,-.74),bank_angle+.17,name='Marmorkirken',flood=.35,haze=.12)
    city.put(amalienborg(11.6),*chart(-3.3,.4155,-.74),-.12,name='Amalienborg',flood=.35,haze=.12)
    # Open courts in front leave a view of the palace over the first row.
    city.reserve(-14.,150.,13.5,96.)
    city.put(bd.church(15.5,1,wall='stone',roof='slate',cap='zinc',head='spire',slim=.86,clock=False),
             *chart(-10.7,.4195,-.74),.5,name='St. Alban’s Church',flood=.3)
    city.hill(*chart(-16.4,.4055,-.74),15.,2.)
    city.put(bd.windmill(8.5),*chart(-16.4,.4055,-.74),-.3,name='Kastelsmøllen',flood=.2)

    def inside(x, d):
        u, top = lens.see(x,d,city.level)
        hidden = lens.see(x,d,city.level+15*city.size(d))[1] > along_line(ridge_line,u)+.012
        return along*d-inland*x-4 > 64 and top > along_line(city_shore,u)+.0055 and not hidden

    def kinds(x, d):
        u, top = lens.see(x,d,city.level)
        if u < -12.6 and top < .411:
            return 'park'
        near_water = top < along_line(city_shore,u)+.016
        return city.rng.choice(('villas','villas','park') if near_water else ('quarter','quarter','quarter','old'))

    city.fill(kinds,where=inside,floors=(3,4,4),roof=('gable','mansard','hip'),lit=.36,lamps=5,leafy=.9,
              walls=('ecd49a','efe3cb','d9a77c','cfc8ba','e6b98f','dcd9cf','c9785a'),
              roofs=('b4573a','a24a34','c0664a','5d6470','6f7480'))
    city.stats()

    group('24  •  Havneløbet')
    canal_edge = [lens.see(*harbour(t,-1.6,0)) for t in (mouth,200,220,250,290,340)]
    banks = city_shore[:-1]+canal_edge

    def basin(i, j):
        u = 2.25*i-31.5
        a, b = along_line(banks,u)+.002, along_line(holmen_shore,u)-.002
        return xyz(*chart(u,a+(b-a)*j/20),tide-.03)
    grid_mesh('Havneløbet',26,20,basin,'Fjord')
    for u,top,ship,turn,name in (
            (1.5,.393,dannebrog(12.5),.12,'Dannebrog'),(-19.,.388,bd.ship(25.,'cruise'),-.1,'Langelinie'),
            (3.4,.3925,bd.ship(4.2,'ferry',hull='e0b13c'),-.35,'Havnebus'),
            (15.9,.411,bd.ship(4.6,'ferry',hull='e0b13c'),2.7,'Havnebus'),
            (-5.1,.386,bd.ship(3.,'sail'),.5,'Sejlbåd'),(18.6,.4035,bd.ship(4.,'sail'),.4,'Sejlbåd')):
        bd.put(ship,name,*chart(u,top),tide,turn,haze=.12)

    group('25  •  Holmen and Christianshavn')
    holmen = Quarter('Holmen',1695,-.94,362.,start=225.,near=290.,shrink=.8,storey=.95,pitch=.8,
                     cell=(16.,12.),street=1.1,turn=.24,haze=(.24,.36))
    quay_line = [chart(*p) for p in holmen_shore]
    back_line = [chart(u,.3645,-.94) for u in (28,0,-28)]
    holmen.terrace(quay_line+back_line)
    wall = holmen.batch(290.,'quays')
    stone = bd._matter('9f9282',holmen.haze,holmen.sky)
    for p,q in zip(quay_line,quay_line[1:]):
        wall.face([(*p,tide-.4),(*q,tide-.4),(*q,-.93),(*p,-.93)],stone)
    holmen.put(operaen(26.),*chart(.3,.3795,-.94),-.03,name='Operaen',flood=.3,haze=.1)
    holmen.put(mastekranen(7.6),*chart(-3.3,.378,-.94),.1,name='Mastekranen',flood=.3,haze=.14)
    holmen.put(amager_bakke(20.),*chart(5.3,.3695,-.94),.05,name='Amager Bakke',haze=.1)
    holmen.put(bd.chimney(12.5,r=.42,tone='c9bdb0',bands=None),*chart(3.15,.3692,-.94),name='Amagerværket',haze=.26)
    holmen.put(vor_frelsers(17.5),*chart(14.3,.3825,-.94),-.25,name='Vor Frelsers Kirke',flood=.4,haze=.12)

    # Open ground keeps the view of the crane, the slope and the church free.
    for u,top,w,l in ((-3.1,.3728,10.,18.),(5.6,.3765,20.,22.),(14.3,.3845,11.,14.)):
        holmen.reserve(*chart(u,top,-.94),w,l)

    def on_holmen(x, d):
        u, top = lens.see(x,d,holmen.level)
        return .3652 < top < along_line(holmen_shore,u)-.0068

    def halls(x, d):
        u = lens.see(x,d,holmen.level)[0]
        r = holmen.rng
        if u > 9.5:
            return r.choice(('old','quarter','quarter','square'))
        if 3. < u < 7.6 or -5. < u < -2.4:
            return 'park'
        return r.choice(('quarter','industry','quarter','quarter','park'))

    holmen.fill(halls,where=on_holmen,floors=(3,3,4,5),roof=('gable','hip'),lit=.4,lamps=3,leafy=.9,
                walls=('e3c17d','efe3cb','b8654a','cfc8ba','d9a77c','9c5140'),
                roofs=('b4573a','a24a34','c0664a','5d6470'))
    holmen.stats()

    group('26  •  Øresund')
    bd.water('Øresund',near=340.,far=417.3,level=tide,top=.3475,deep='1f5674',haze=(.05,.3),sky=.2,glitter=3.)
    for node in sc.objects['Valley • Øresund'].data.materials[0].node_tree.nodes:
        if node.type == 'TEX_NOISE':
            # Longer waves, to suit the scale of this scene.
            node.inputs['Scale'].default_value = .3
    for k in range(20):
        # Middelgrunden: twenty turbines on a gentle arc that opens towards the city.
        u = -15.2+1.47*k
        x, d = chart(u,.3529+.0036*((u+1)/15)**2)
        bd.put(bd.turbine(1.6/lens.scale(d,tide),angle=.35+.71*k,tone='9dabb8'),'Middelgrunden',x,d,tide,.08,haze=.1)
    for u,top,ship,turn in ((-5.6,.3585,bd.ship(2.2,'sail'),.4),(9.6,.3565,bd.ship(2.,'sail'),-.3),
                            (11.4,.3525,bd.ship(9.5,'ferry'),.1),(-10.5,.3545,bd.ship(10.5,'container'),-.05)):
        bd.put(ship,'Øresund • ship',*chart(u,top),tide,turn,haze=.26)
    coast = bd.hills('Skåne',[(-31,.02),(-24,.07),(-17,.03),(-10,.09),(-3,.05),(4,.1),(9,.16),(13,.13),(18,.24),
                              (24,.36),(31,.45)],434.,.3478,haze=.5,canopy=.04,seed=5,detail=.5)
    malmo = city_parts()
    k = lens.scale(434.,tide)
    x, d, z = coast.crest(10.7)
    for i in range(9):
        # Turning Torso: nine cubes, a quarter turn from the ground to the top.
        bd._square(malmo,x,d,[(z-.1+(.085*i+q)/k,.13/k) for q in (0,.075)],'e4e6e8',.3+i*pi/18)
    for i in range(46):
        x, d, z = coast.slope(city.rng.gauss(*((11.,2.2),(-13.,2.4),(2.,7.))[i%3]),city.rng.uniform(.5,.95))
        malmo.block(x,d-.3,z,.075/k,.05,.06/k,bd._spark('ffb765',5.,.3))
    bd.put(malmo,'Malmö',0,0,0,haze=.3,paint=True)


horizon()


# --- The quiet side ---------------------------------------------------------------------------
# The other quay runs through the lower right corner, `edge` metres from the houses and a little lower than theirs.
# On it u follows the canal like t, v is positive over the water and negative inland, w is the height above the water.
from math import hypot, radians

edge, low = 115., 1.3
stille = Random(1673)

surface('Brosten','a2978d',.72,0,('7c7169',(1.9,2.1,2.4),.012))
city_paving(material('Brosten'),.46,.27,bank_angle)
surface('Chaussé','b9aea2',.7,0,('93877d',(1.7,1.8,2.2),.01))
city_paving(material('Chaussé'),1.24,.86,bank_angle)
surface('Tømmer','8a6b4d',.7,0,('5b4634',(4.1,4.3,5.),.012))
surface('Dæksplanker','c39c6e',.62,0,('95714b',(3.1,3.4,4.),.006))
surface('Tanet sejl','8f4527',.8,0,('652c1b',(2.6,2.9,3.4),.014))
surface('Skibsgrøn','2c6149',.42,.05,('1c4636',(1.4,1.8,2.2),.006))
surface('Mønje','c4442c',.5,.04)
surface('Lucialys','ffbb63',.31,glow=10.)
surface('Lucia • rød','ff4526',.28,glow=3.4)
surface('Vandblå','2d5f8f',.42,.05)
surface('Lys okker','e9bd80',.68,0,('d3a064',(1.1,1.2,1.4),.006))
surface('Trætjære','2a2624',.5,.05,('1a1817',(1.4,1.8,2.2),.006))
for name_,tone_ in (('Skum','f2f8f7'),('Skum let','c3d6de'),('Skum fint','8fb0c2')):
    surface(name_,tone_,.5)
frakker = ('f4efe2','c8402f','2f5d8c','e2a93b','3f7d6d','d98a9a','5a6b8c','e8dcc0','b34d6e','33415c','7fa3b8','dd6a3a','f4efe2')
bukser = ('293445','443b3a','4a595f','594236','6d7f92','2c2f38')
huder = ('ebad87','ebad87','d99a72','c1845a','875644')
haar = ('49342a','322a23','c9a279','8a5a35','d8c39a','a8a29a','49342a')
reb = '413529'


class Sted(Parts):
    """Local axes inside a shared batch: u forward, v to the left, w up."""
    def __init__(self, into, x=0., y=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.c, self.s, self.k = into, (x,y,z), cos(turn)*k, sin(turn)*k, k

    def add(self, vs, fs, m):
        x, y, z = self.at
        self.into.add([(x+self.c*u-self.s*v,y+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def where(self, u, v, w=0.):
        x, y, z = self.at
        p = x+self.c*u-self.s*v, y+self.s*u+self.c*v, z+self.k*w
        return self.into.where(*p) if isinstance(self.into,Sted) else p


def kaj(b):
    return Sted(b,*harbour(0,-edge,0),bank_angle)


def flyder(b, u, top, turn, k=1.):
    """Axes of something afloat that appears u metres right of the centre and `top` from the upper edge of the frame."""
    return Sted(b,*chart(u,top),tide,radians(turn),k)


def krop(q, rows, m, n=5):
    """An upright round body through rings of (u, v, w, radius along u, radius along v)."""
    ring = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    rings(q,[[(u+a*c,v+b*s,w) for c,s in ring] for u,v,w,a,b in rows],m)


def spindel(q, rows, m, n=8):
    """A round body that lies along u, through rings of (u, v, w, half width, half height)."""
    ring = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    rings(q,[[(u,v+a*c,w+b*s) for c,s in ring] for u,v,w,a,b in rows],m)


def person(q, u, v, w, turn, sidder=False, h=None, frakke=None, r=stille):
    """Somebody who stands at height w, or sits on a seat of that height, and looks along `turn`."""
    f = Sted(q,u,v,w,turn,h or r.uniform(1.6,1.86))
    frakke, ben, hud = frakke or r.choice(frakker), r.choice(bukser), r.choice(huder)
    if sidder:
        for s in (-1,1):
            f.tube((0,s*.055,.04),(.25,s*.07,.045),.052,ben,.043,5)
            f.tube((.25,s*.07,.06),(.275,s*.065,-.2),.041,ben,.03,5)
    else:
        step = r.uniform(-.09,.09)
        for s in (-1,1):
            f.tube((s*step,s*.055,0),(0,s*.05,.48),.036,ben,.055,5)
    z = -.42*sidder
    krop(f,[(0,0,z+.44,.074,.097),(0,0,z+.58,.066,.086),(.006,0,z+.76,.07,.122),(0,0,z+.835,.034,.05)],frakke)
    for s in (-1,1):
        f.tube((0,s*.12,z+.79),(r.uniform(.02,.16),s*.145,z+.51),.032,frakke,.024,4)
    krop(f,[(.012,0,z+.82,.03,.032),(.02,0,z+.89,.055,.05),(.016,0,z+.96,.043,.04)],hud)
    krop(f,[(-.013,0,z+.88,.057,.058),(-.004,0,z+.955,.06,.058),(0,0,z+1.005,.028,.028)],r.choice(haar))


def rejsende(q, u, v, w, turn, r=stille):
    """A passenger on a bench, seen from afar."""
    f = Sted(q,u,v,w,turn,r.uniform(1.6,1.84))
    krop(f,[(0,0,0,.085,.1),(0,0,.31,.07,.125),(0,0,.41,.035,.05)],r.choice(frakker),4)
    krop(f,[(.015,0,.4,.045,.042),(.015,0,.52,.05,.046)],r.choice(huder),4)
    krop(f,[(-.01,0,.47,.058,.058),(0,0,.59,.032,.032)],r.choice(haar),4)


def dannebrog_flag(x, d, z, l, turn):
    """A flag with its hoist at (x, d) and its top at z, blown out along `turn`."""
    b, c, s = city_parts(), cos(turn), sin(turn)
    def p(u, v):
        fold = .11*l*u*sin(7.4*u+1.1*v)
        return x+c*l*u-s*fold, d+s*l*u+c*fold, z-.76*l*v-.2*l*u*(.5+.5*u)
    us = (0.,.14,.27,.41,.55,.7,.85,1.)
    for a,e in zip(us,us[1:]):
        for i,j in ((0.,.43),(.43,.57),(.57,1.)):
            b.face([p(a,i),p(e,i),p(e,j),p(a,j)],'Hull' if a == .27 or i == .43 else 'cb1028')
    b.draw('Dannebrog',0,0,0)['breeze'] = 1.


def skrog(q, plan, lag, bund, dæk, skub=lambda u,w: 0.):
    """A hull with its bow at +u. plan lists (u, half beam), lag the lines from the keel upwards as (share of the beam, height, strake above)."""
    rows = [[[(u+skub(u,z(u)),s*k*b,z(u)) for u,b in plan] for s in (-1,1)] for k,z,_ in lag]
    for a,b,(_,_,m) in zip(rows,rows[1:],lag):
        q.strip([a[0],b[0]],m)
        q.strip([b[1],a[1]],m)
        for i in (0,-1):
            q.face([a[0][i],b[0][i],b[1][i],a[1][i]],m)
    k = lag[-1][0]
    q.strip([[(u+skub(u,bund(u)),s*k*b,bund(u)) for u,b in plan] for s in (-1,1)],dæk)


def skude(q, L, B, farve, bælte, master, hus, r=stille, fri=1.2, hæk=.62, spyd=6., tag='Skibsgrøn'):
    """A wooden ship of the coasting trade at rest, gaffs lowered on the booms and the tanned sails furled. Returns its deck line."""
    def halv(t):
        return B/2*(max(.03,(1-(max(0.,t-.04)/.46)**2.4)**.62) if t > 0 else 1-(1-hæk)*(max(0.,-.12-t)/.38)**1.8)
    def dæk(u):
        t = u/L
        return fri+1.15*max(0.,t/.5)**2.3+.65*max(0.,(-.1-t)/.4)**2
    def skub(u, w):
        t = u/L
        return .42*(w-.4)*min(1.,max(0.,(t-.28)/.22))**2-.3*w*min(1.,max(0.,(-.44-t)/.06))
    plan = [(t*L,halv(t)) for t in (-.5,-.47,-.42,-.33,-.2,-.05,.1,.2,.29,.36,.42,.465,.5)]
    skrog(q,plan,[(.6,lambda u:-.5,'Keel'),(.88,lambda u:.03,'Hull'),(.92,lambda u:.2,farve),(1.,lambda u:dæk(u)-.06,bælte),(1.03,lambda u:dæk(u)+.13,farve),
                  (1.03,lambda u:dæk(u)+.7,'Varnish'),(1.09,lambda u:dæk(u)+.72,'Varnish'),(1.09,lambda u:dæk(u)+.82,'Varnish'),(.92,lambda u:dæk(u)+.82,'Hull'),
                  (.92,dæk,'')],dæk,'Dæksplanker',skub)
    # Hatch, windlass and the deckhouse with its lit windows.
    q.block(.02*L,0,dæk(0)+.26,.2*L,.42*B,.5,'Varnish')
    q.block(.02*L,0,dæk(0)+.53,.205*L,.44*B,.08,tag)
    for i in range(4):
        q.block((.02+.2*(i/3-.5)*.9)*L,0,dæk(0)+.585,.07,.45*B,.05,'Tømmer')
    q.tube((.4*L,-.24*B,dæk(.4*L)+.42),(.4*L,.24*B,dæk(.4*L)+.42),.2,'Tømmer',n=8)
    u, l, b, h = hus[0]*L, hus[1], .52*B, hus[2]
    z = dæk(u)-.05
    q.block(u,0,z+h/2,l,b,h,'Hull')
    q.block(u,0,z+h+.05,l+.35,b+.35,.1,tag)
    n = max(2,round(l/.95))
    for s in (-1,1):
        for i in range(n):
            q.block(u+((i+.5)/n-.5)*.94*l,s*(b/2+.012),z+.62*h,.56*l/n,.07,.36*h,('Port light','honey','amber')[i%3])
        q.block(u+s*(l/2+.012),.2*b,z+.62*h,.07,.34*b,.34*h,'honey')
        q.block(u+s*(l/2+.012),-.22*b,z+.46*h,.07,.3*b,.84*h,'Varnish')
    q.vertical(u-.3*l,.25*b,z+h+.1,z+h+.75,.1,'Oxford',n=7)
    # The wheel, seen from astern.
    w = -.45*L
    q.pipe([(w,.42*cos(i*pi/5),dæk(w)+.95+.42*sin(i*pi/5)) for i in range(11)],.035,'Varnish',4)
    for i in range(3):
        a = i*pi/3
        q.tube((w,-.52*cos(a),dæk(w)+.95-.52*sin(a)),(w,.52*cos(a),dæk(w)+.95+.52*sin(a)),.022,'Varnish',n=4)
    q.vertical(w+.12,0,dæk(w),dæk(w)+.95,.09,'Varnish',n=6)
    # Masts, spars and rigging.
    toppe = []
    for t,h,ud in master:
        u, z = t*L, dæk(t*L)
        top = z+h
        q.tube((u,0,z-.1),(u-.012*h,0,z+.68*h),.17,'Varnish',.125,9)
        q.tube((u+.13-.0105*h,0,z+.61*h),(u-.02*h,0,top),.09,'Varnish',.045,7)
        q.block(u-.011*h,0,z+.665*h,.5,1.3,.06,'Oxford')
        q.vertical(u-.02*h,0,top,top+.14,.075,'Bronze trim',n=6)
        toppe.append((u,z,h))
        a, e = (u-.3,0,z+1.95), (u-ud,0,z+2.3)
        q.tube(a,e,.1,'Varnish',.07,7)
        q.tube((a[0],0,a[2]+.6),(e[0]+.5,0,e[2]+.64),.075,'Varnish',.05,6)
        rul = []
        for i in range(17):
            f = i/16
            bug = .2+.07*abs(sin(5*pi*f))**.6-.07*f
            rul.append((a[0]+(e[0]-a[0])*(.03+.92*f),0,a[2]+(e[2]-a[2])*f+.29,bug,1.12*bug))
        spindel(q,rul,'Tanet sejl')
        for i in range(1,8):
            f = i/8
            x, y = a[0]+(e[0]-a[0])*(.03+.92*f), a[2]+(e[2]-a[2])*f+.3
            q.strip([[(x+d,.29*cos(2*pi*j/8),y+.34*sin(2*pi*j/8)) for j in range(8)] for d in (-.035,.035)],reb,True)
        for s in (-1,1):
            q.tube((u-.013*h,s*.62,z+.665*h),(u-.02*h,0,top-.4),.02,reb,n=3)
            for d in (-.9,0,.9):
                q.tube((u-.35+d,s*1.02*halv((u-.35+d)/L),z+.8),(u-.012*h,s*.05,z+.665*h),.024,reb,n=3)
            for i in range(1,11):
                f = .062*i
                y = s*(1.02*halv((u-.35)/L)*(1-f/.665)+.05*f/.665)
                x = [u-.012*h*f/.665+(d-.35)*(1-f/.665) for d in (-.9,.9)]
                q.tube((x[0],y,z+.8+(.665*h-.8)*f/.665),(x[1],y,z+.8+(.665*h-.8)*f/.665),.013,reb,n=3)
        q.tube((e[0],0,e[2]),(u-.02*h,0,top-.7),.02,reb,n=3)
    # Bowsprit with a furled jib and the stays.
    n = (.5*L-.5,0,dæk(.47*L)+.95)
    p = (.5*L+spyd,0,n[2]+.17*spyd)
    q.tube((n[0]-1.4,0,n[2]-.25),p,.15,'Varnish',.06,8)
    q.tube((n[0]+.24*spyd,0,n[2]+.3),(p[0]-.8,0,p[2]+.1),.15,'Tanet sejl',.07,7)
    u, z, h = toppe[0]
    for f,g in ((1.,.96),(.62,.8),(.2,.66)):
        q.tube((n[0]+(p[0]-n[0])*f,0,n[2]+(p[2]-n[2])*f),(u-.013*h,0,z+g*h),.021,reb,n=3)
    q.tube((p[0]-.3,0,p[2]-.1),(.5*L+.1,0,.35),.024,reb,n=3)
    u, z, h = toppe[-1]
    q.tube((-.5*L,0,dæk(-.5*L)+.8),(u-.02*h,0,z+.95*h),.021,reb,n=3)
    if len(toppe) > 1:
        q.tube((toppe[0][0],0,toppe[0][1]+.93*toppe[0][2]),(u,0,z+.9*h),.02,reb,n=3)
    q.vertical(toppe[0][0]-.2,0,toppe[0][1]+.66*toppe[0][2]+.1,toppe[0][1]+.66*toppe[0][2]+.45,.1,'opal',n=6)
    for s in (-1,1):
        for f in (.42,.2,-.05,-.3):
            y = s*(1.05*halv(f)+.14)
            q.lathe(f*L,y,[(.55,.05),(.7,.15),(1.35,.16),(1.55,.05)],'Oxford',7)
    # The flag at the stern, on a staff that leans aft.
    a, e = (-.5*L+.1,0,dæk(-.5*L)+.8), (-.5*L-.7,0,dæk(-.5*L)+3.)
    q.tube(a,e,.04,'Varnish',.028,5)
    x, d, z = q.where(-.5*L-.66,0,dæk(-.5*L)+2.9)
    dannebrog_flag(x,d,z,1.7,-.25)
    return dæk


def tovværk(q, a, b, hæng=.5, r=.032):
    """A mooring line that sags between two points."""
    a, b = Vector(a), Vector(b)
    q.pipe([a.lerp(b,i/9)-up*hæng*sin(pi*i/9) for i in range(10)],r,reb,4)


def kølvand(navn, x, d, turn, L, B, n=60, k=1., bov=1.):
    """White water at the bow, two waves that open out and a churned trail, in slivers that lie on the canal and thin out astern."""
    b, r = city_parts(), Random(round(100*L+n))
    q = Sted(b,x,d,tide,radians(turn))
    def stribe(u, v, t, l, w, drej):
        c, s, z = cos(drej), sin(drej), .04+.0021*(7*len(b.fs)%19)
        q.face([(u-l*c,v-l*s,z),(u+w*s,v-w*c,z),(u+l*c,v+l*s,z),(u-w*s,v+w*c,z)],('Skum','Skum let','Skum fint')[min(2,int(3*t))])
    for s in (-1,1):
        for i in range(n):
            t = (i+.8*r.random())/n
            e = (1-.45*t)*r.uniform(.7,1.3)*k
            stribe((.47-1.9*t)*L,s*B*(.24+1.6*t**.85)*bov+r.uniform(-.14,.14)*t*B,1.1*t,1.05*e,(.09+.05*t)*e,pi-s*atan2(1.6*B*bov,1.9*L))
    for i in range(round(1.8*n)):
        t = r.random()**1.5
        e = (1-.35*t)*r.uniform(.6,1.25)*k
        stribe(-.49*L-1.25*L*t,B*r.uniform(-.36,.36)*(1+.6*t),t*r.uniform(.6,1.25),.95*e,.13*e,r.uniform(-.1,.1))
    b.draw(navn,0,0,0)


def rundfart(q, L=17.6, B=4.4, r=stille):
    """The long, low boat of the canal tours: open, full of benches, flat enough for every bridge."""
    def halv(t):
        return B/2*(max(.06,(1-(max(0.,t-.28)/.22)**2.5)**.55) if t > .28 else 1-.14*max(0.,(-.4-t)/.1)**2)
    løft = lambda u: .3*max(0.,(u/L-.2)/.3)**2
    plan = [(t*L,halv(t)) for t in (-.5,-.46,-.4,-.1,.28,.35,.41,.45,.48,.5)]
    skrog(q,plan,[(.84,lambda u:-.4,'Vandblå'),(.95,lambda u:.16,'Hull'),(.985,lambda u:.5+løft(u),'Vandblå'),(1.,lambda u:.66+løft(u),'Hull'),
                  (1.01,lambda u:.86+løft(u),'Varnish'),(1.01,lambda u:.93+løft(u),'Varnish'),(.93,lambda u:.93+løft(u),'Hull'),(.93,lambda u:.2,'')],
          lambda u:.2,'Dæksplanker')
    for i in range(13):
        u = -.33*L+i*.93
        for s in (-1,1):
            q.block(u,s*.3*B,.47,.42,.31*B,.09,'Varnish')
            q.block(u-.24,s*.3*B,.72,.06,.31*B,.44,'Varnish')
            for v in (.225,.375):
                if r.random() < .87:
                    rejsende(q,u,s*v*B,.52,r.uniform(-.7,.7),r)
    person(q,.355*L,.1*B,.2,pi+.2,frakke='c8402f',h=1.78)                # the guide
    q.block(-.44*L,0,.62,.7,1.5,.84,'Hull')                             # the skipper behind his wheel
    q.block(-.405*L,0,1.22,.06,1.5,.4,'cool')
    person(q,-.475*L,0,.55,0.,frakke='33415c',h=1.8)
    for s in (-1,1):
        for i in range(9):
            q.block(-.36*L+i*1.45,s*(.465*B-.05),.7,.3,.06,.1,'opal')
        for i in range(14):
            x = -.427*L+i*1.12
            q.block(x,s*1.022*halv(x/L),.8+løft(x),.214,.126,.124,'Lucialys')
        for i in range(5):
            q.lathe((-.3+.15*i)*L,s*(1.012*halv(-.3+.15*i)+.1),[(.2,.05),(.28,.11),(.6,.11),(.7,.05)],'Oxford',6)
    q.vertical(.47*L,0,1.,1.5,.03,'iron',n=4)
    q.vertical(.47*L,0,1.5,1.74,.109,'Lucialys',n=6)
    x, d, z = q.where(-.5*L-.3,0,2.7)
    q.tube((-.49*L,0,.9),(-.5*L-.34,0,2.8),.035,'Varnish',.025,5)
    return x, d, z


def picnicbåd(q, med=True, r=stille):
    """A short, round boat with a table in the middle and cushions all round."""
    L, B = 4.7, 2.7
    plan = [(u*L/2,B/2*max(.12,(1-abs(u)**2.8))**.5) for u in (-1.,-.94,-.8,-.55,-.2,.2,.55,.8,.94,1.)]
    skrog(q,plan,[(.86,lambda u:-.3,'Hull'),(.96,lambda u:.12,'Hull'),(1.,lambda u:.5,'Vandblå'),(1.02,lambda u:.6,'Varnish'),(1.02,lambda u:.68,'Varnish'),
                  (.72,lambda u:.68,'Hull'),(.72,lambda u:.22,'')],lambda u:.22,'Dæksplanker')
    q.block(0,0,.86,1.9,.66,.06,'Varnish')
    q.block(0,0,.54,.3,.3,.6,'Hull')
    if med:
        for u,v,m,h in ((-.6,.1,'Hull',.04),(-.1,-.14,'Hull',.04),(.5,.12,'Hull',.04),(-.3,.02,'bottle',.26),(.22,-.06,'Mønje',.2),(.72,-.12,'honey',.14)):
            q.vertical(u,v,.89,.89+h,.12 if h < .1 else .045,m,n=8 if h < .1 else 5)
        for u,v in ((-.95,.86),(0.,.98),(.9,.88),(-.55,-.94),(.55,-.96)):
            person(q,u,v,.68,-pi/2 if v > 0 else pi/2,True,r=r)
        person(q,-1.8,0,.68,0.,True,r=r)
    q.vertical(.0,0,.86,2.5,.03,'Varnish',n=5)
    q.vertical(.3,0,1.95,2.17,.085,'opal',.06,6)
    for i in range(8):
        a, c = i*pi/4, (i+1)*pi/4
        q.face([(1.25*cos(a),1.25*sin(a),2.3),(1.25*cos(c),1.25*sin(c),2.3),(0,0,2.72)],'Hull' if i%2 else 'Mønje')


def kajak(q, farve, r=stille, fase=0., hvid=False):
    """A sea kayak with its paddler, one blade in the water."""
    spindel(q,[(u*2.5,0,.1+.16*u*u,.3*max(.05,1-u*u)**.7,.17*max(.15,1-u*u)**.5) for u in (-1.,-.8,-.5,-.15,.2,.55,.82,1.)],farve,7)
    krop(q,[(-.1,0,.22,.32,.24),(-.1,0,.3,.3,.22)],'Oxford',8)
    f = Sted(q,-.15,0,-.44,0.,1.76)
    frakke, hud = r.choice(('e2a93b','c8402f','3f7d6d','dd6a3a')), r.choice(huder)
    if hvid:
        frakke = 'Hull'
    krop(f,[(0,0,.42,.074,.1),(.01,0,.6,.066,.09),(.02,0,.77,.07,.122),(.015,0,.835,.034,.05)],frakke)
    krop(f,[(.03,0,.82,.03,.032),(.035,0,.89,.055,.05),(.03,0,.96,.043,.04)],hud)
    krop(f,[(.0,0,.88,.057,.058),(.01,0,.955,.06,.058),(.015,0,1.005,.028,.028)],r.choice(haar))
    s = 1 if fase >= 0 else -1
    a, e = (.45,-1.05*s,1.05), (.5,1.05*s,.12)
    q.tube(a,e,.02,'Oxford',n=4)
    for p,g in ((a,.12),(e,-.12)):
        q.face([(p[0]-.1,p[1],p[2]),(p[0]+.1,p[1],p[2]),(p[0]+.08,p[1]*1.32,p[2]+g*1.1),(p[0]-.08,p[1]*1.32,p[2]+g*1.1)],'Hull')
    for t in (-1,1):
        f.tube((.02,t*.12,.79),(.3,t*.3,.62-.1*t*s),.03,frakke,.022,4)


def lucia():
    """A loose procession of candlelit kayaks, following the tour boat through Nyhavn."""
    b = Parts()
    r = Random(1312)
    for i,(u,top,turn,tone) in enumerate((
            (-5.84,.631,131.,'Mønje'),(-4.63,.662,148.,'Lys okker'),
            (-3.17,.643,153.,'Vandblå'),(-2.37,.679,141.,'Mønje'),
            (-1.05,.659,159.,'df9822'),(-.25,.705,146.,'Hull'),
            (1.04,.681,171.,'Mønje'),(2.35,.713,162.,'e7a234'),
            (3.39,.672,193.,'Skibsgrøn'),(4.67,.696,182.,'Mønje'),
            (5.85,.664,210.,'Hull'),(7.32,.681,204.,'e7ac29'))):
        q = flyder(b,u,top,turn)
        kajak(q,tone,r,(-1)**i,i%3!=1)
        # A low garland along both decks, with warm lamps and a few red berries.
        for s in (-1,1):
            for j in range(7):
                t = j/6
                x = s*(.68+1.64*t)
                z = .318+.061*sin(pi*t)
                if j:
                    q.tube(previous,(x,0,z),.059,'Skibsgrøn',n=5)
                previous = (x,0,z)
                if j%2==0:
                    q.vertical(x,0,z-.021,z+.157,.081,'Lucia • rød' if j==2 and i%2 else 'Lucialys',.063,n=5)
        # A paper star on alternating sterns. Others carry a tiny spruce or a candle wreath.
        if i%3==0:
            q.vertical(-1.66,0,.23,1.62,.033,'Tømmer',n=5)
            center = (-1.66,0,1.63)
            star = [(-1.66+rad*sin(j*pi/5),0,1.63+rad*cos(j*pi/5))
                    for j in range(10) for rad in [.435 if j%2==0 else .192]]
            q.add([center]+star,[(0,j+1,(j+1)%10+1) for j in range(10)],'Lucialys')
        elif i%3==1:
            q.vertical(-1.64,0,.26,.63,.067,'Tømmer')
            for j in range(3):
                q.vertical(-1.64,0,.54+.27*j,1.18+.27*j,.423-j*.083,'Skibsgrøn',.018,n=7)
            q.vertical(-1.64,0,1.619,1.8,.112,'Lucialys',.02,n=5)
        else:
            q.vertical(-.145,0,1.267,1.355,.213,'Skibsgrøn',n=9)
            for j in range(5):
                q.vertical(-.145+.163*cos(j*2*pi/5),.163*sin(j*2*pi/5),1.34,1.544,.04,'Lucialys',n=4)
        lamp('Santa Lucia',xyz(*q.where(-1.07,.02,.92)),28,.238,'ffad46')
        kølvand('Kølvand • Lucia',*chart(u,top),turn,5.,.72,13,.44)
    b.draw('Lucia • kajakoptog',0,0,0)


def jolle(q, L, farve, r=stille, roer=True):
    """A clinker-built rowing boat of varnished oak, its rower with his back to the bow."""
    B = .36*L
    plan = [(t*L,B/2*(max(.03,(1-(max(0.,t)/.5)**2.2)**.7) if t > 0 else 1-.42*(max(0.,-.05-t)/.45)**2)) for t in (-.5,-.4,-.2,0.,.16,.3,.4,.46,.5)]
    top = lambda u: .46+.42*max(0.,u/L/.5)**2.2+.12*max(0.,-u/L/.5)**2
    skrog(q,plan,[(.6,lambda u:-.2,farve),(.86,lambda u:.1,farve),(.97,lambda u:.6*top(u),'Varnish'),(1.,top,'Hull'),(1.03,lambda u:top(u)+.05,'Hull'),(.9,lambda u:top(u)+.05,'Varnish'),
                  (.8,lambda u:.16,'')],lambda u:.16,'Dæksplanker')
    for u in (-.3,.02,.27):
        q.block(u*L,0,.4,.24,.82*B*(1 if u < .2 else .8),.05,'Varnish')
    if roer:
        q.vertical(-.47*L,0,top(-.47*L),top(-.47*L)+.6,.02,'Varnish',n=4)
        q.vertical(-.47*L,0,top(-.47*L)+.6,top(-.47*L)+.8,.075,'opal',.05,6)
        person(q,.02*L,0,.43,pi,True,frakke='f4efe2',r=r)
        person(q,-.36*L,0,.43,0.,True,frakke='d98a9a',r=r)
        for s in (-1,1):
            q.tube((-.12*L,s*.1,.82),(-.06*L,s*(.5*B+1.75),.04),.027,'Cane',n=4)
            q.face([(-.09*L,s*(.5*B+1.45),.14),(-.045*L,s*(.5*B+1.45),.14),(-.03*L,s*(.5*B+2.05),-.03),(-.075*L,s*(.5*B+2.05),-.03)],'Hull')


def smakkejolle(q, r=stille, vind=1.):
    """An open double-ender under two tanned spritsails and a jib."""
    L, B = 7.4, 2.5
    plan = [(t*L,B/2*max(.03,(1-abs(2*t)**2.3))**.75) for t in (-.5,-.46,-.38,-.2,0.,.2,.38,.46,.5)]
    top = lambda u: .7+.55*abs(2*u/L)**2.2
    skrog(q,plan,[(.6,lambda u:-.3,'Keel'),(.86,lambda u:.08,'Hull'),(.97,lambda u:.62*top(u),'Vandblå'),(1.,top,'Varnish'),(1.03,lambda u:top(u)+.07,'Varnish'),(.9,lambda u:top(u)+.07,'Varnish'),
                  (.8,lambda u:.3,'')],lambda u:.3,'Dæksplanker')
    def sejl(a, b, c, d, bug):
        """A bellied cloth: foot from a to b, head from d to c."""
        rows = []
        for j in range(5):
            f = j/4
            rows.append([tuple((a[k]+(b[k]-a[k])*g)*(1-f)+(d[k]+(c[k]-d[k])*g)*f+(vind*bug*sin(pi*g)*sin(pi*(.2+.65*f)) if k == 1 else 0.) for k in range(3)) for g in (0.,.33,.67,1.)])
        q.strip(rows,'Tanet sejl')
    for u,h,l in ((.2*L,5.6,2.9),(-.28*L,4.3,2.)):
        q.tube((u,0,.3),(u-.1,0,h),.07,'Varnish',.04,6)
        sejl((u-.06,0,1.35),(u-l,.55*vind,1.5),(u-.92*l,.75*vind,h+.75),(u-.1,0,h-.2),.38)
        q.tube((u-.06,.03*vind,1.5),(u-.92*l,.78*vind,h+.75),.03,'Varnish',n=4)
    sejl((.62*L,0,1.45),(.23*L,.5*vind,1.4),(.2*L-.05,.05*vind,5.),(.2*L,0,5.1),.25)
    q.tube((.42*L,0,1.15),(.66*L,0,1.5),.05,'Varnish',.03,5)
    q.vertical(.2*L+.12,0,2.5,2.72,.08,'opal',.06,6)
    for u,v in ((-.36,.12),(-.12,-.4),(-.02,-.45)):
        person(q,u*L,v,.72,.5*vind+.6,True,r=r)


def svane(q, k=1., m='Hull'):
    """A swan on the water, bow at +u."""
    f = Sted(q,0,0,0,0.,k)
    spindel(f,[(-.62,0,.3,.03,.03),(-.5,0,.22,.15,.1),(-.2,0,.17,.25,.2),(.14,0,.15,.23,.18),(.38,0,.17,.1,.11)],m,7)
    f.pipe([(.3,0,.2),(.45,0,.36),(.42,0,.6),(.4,0,.8),(.47,0,.92),(.58,0,.9)],.055,m,6)
    f.tube((.56,0,.905),(.76,0,.84),.045,'dd6a3a',.012,5)


def and_(q, k=1., m='6d5a45', hoved='2c6149'):
    f = Sted(q,0,0,0,0.,k)
    spindel(f,[(-.32,0,.14,.02,.02),(-.2,0,.09,.1,.07),(.02,0,.07,.12,.09),(.2,0,.09,.05,.06)],m,6)
    f.tube((.16,0,.1),(.2,0,.26),.045,hoved,.055,5)
    f.tube((.2,0,.25),(.34,0,.22),.035,'e2a93b',.02,4)


def maage(b, x, d, z, turn, k=1.):
    """A gull on stretched wings."""
    q = Sted(b,x,d,z,turn,k)
    spindel(q,[(-.3,0,.02,.02,.02),(-.1,0,0,.08,.07),(.14,0,.02,.07,.07),(.26,0,.04,.04,.04)],'Hull',6)
    q.tube((.26,0,.04),(.36,0,.02),.02,'e2a93b',.006,4)
    for s in (-1,1):
        for (u0,v0,w0),(u1,v1,w1),b0,b1,m in (((.1,.05,.04),(.14,.36,.16),.2,.18,'Hull'),((.14,.36,.16),(-.1,.78,.1),.18,.04,'b9bfc6')):
            q.face([(u0,s*v0,w0),(u0-b0,s*v0,w0),(u1-b1,s*v1,w1),(u1,s*v1,w1)][::s],m)


def cykel(q, u, v, turn, farve, hæld=.1, kurv=False, rytter=None):
    """A Copenhagen bicycle. It leans to its left, or somebody rides it."""
    f = Sted(q,u,v,low,turn)
    p = lambda x,y,z: (x,y+hæld*z,z)
    for c in (-.53,.53):
        f.strip([[p(c+a*cos(i*pi/5),y,.345+a*sin(i*pi/5)) for i in range(10)] for a,y in ((.3,-.02),(.345,-.02),(.345,.02),(.3,.02))],'Tyre',True)
        for i in range(3):
            a = i*pi/3+.3
            f.tube(p(c-.3*cos(a),0,.345-.3*sin(a)),p(c+.3*cos(a),0,.345+.3*sin(a)),.007,'Nickel',n=3)
    for a,b,r in (((-.53,0,.345),(-.06,0,.3),.016),((-.06,0,.3),(-.2,0,.88),.02),((-.06,0,.3),(.36,0,.78),.022),((-.12,0,.55),(.34,0,.86),.018),
                  ((-.53,0,.345),(-.15,0,.7),.014),((.53,0,.345),(.32,0,1.05),.02)):
        f.tube(p(*a),p(*b),r,farve,n=4)
    f.tube(p(.27,-.27,1.08),p(.27,.27,1.08),.016,'Nickel',n=4)
    f.tube(p(.27,-.27,1.08),p(.14,-.3,1.05),.02,'Hide',n=4)
    f.tube(p(.27,.27,1.08),p(.14,.3,1.05),.02,'Hide',n=4)
    f.block(*p(-.22,0,.93),.27,.16,.07,'Hide')
    f.block(*p(-.58,0,.74),.4,.13,.025,'Oxford')
    if kurv:
        f.block(*p(.55,0,.92),.32,.36,.26,'Cane')
    if rytter:
        g = Sted(f,-.18,0,.95,0.,1.78)
        for s in (-1,1):
            g.tube((0,s*.05,.02),(.2,s*.06,-.06-.05*s),.05,'33415c',.04,5)
            g.tube((.2,s*.06,-.05-.05*s),(.1,s*.055,-.3-.05*s),.038,'33415c',.028,5)
            g.tube((.05,s*.12,.37),(.24,s*.14,.1),.03,rytter,.022,4)
        krop(g,[(0,0,.0,.075,.1),(.02,0,.16,.066,.086),(.05,0,.34,.07,.122),(.05,0,.41,.034,.05)],rytter)
        krop(g,[(.065,0,.4,.03,.032),(.075,0,.47,.055,.05),(.07,0,.54,.043,.04)],'ebad87')
        krop(g,[(.04,0,.46,.057,.058),(.05,0,.535,.06,.058),(.055,0,.585,.028,.028)],stille.choice(haar))


def bord(q, u, v, dug, gæster=3, r=stille, skærm=True):
    """A café table with its guests below a parasol."""
    q.vertical(u,v,low,low+.7,.05,'iron',n=5)
    q.vertical(u,v,low+.7,low+.75,.42,'Cane',n=10)
    for i in range(2):
        q.vertical(u+.18*cos(2.6*i+u),v+.18*sin(2.6*i+u),low+.75,low+.93,.045,('honey','bottle')[i],n=5)
    fri_ = r.uniform(0,2*pi)
    for i in range(gæster):
        a = fri_+i*2*pi/max(3,gæster)
        x, y = u+.82*cos(a), v+.82*sin(a)
        f = Sted(q,x,y,low,a+pi)
        f.block(0,0,.43,.42,.42,.05,'Cane')
        f.block(-.21,0,.7,.04,.42,.5,'Cane')
        for i_ in (-1,1):
            f.face([(.2*i_,-.19,0),(.2*i_,.19,0),(.17*i_,.17,.42),(.17*i_,-.17,.42)],'Cane')
        person(f,0,0,.46,0.,True,r=r)
    if skærm:
        q.vertical(u,v,low+.75,low+2.75,.035,'Varnish',n=5)
        for i in range(8):
            a, c = i*pi/4+.2, (i+1)*pi/4+.2
            e = [(u+1.6*cos(t),v+1.6*sin(t)) for t in (a,c)]
            m = dug if i%2 else 'Parasol'
            q.face([(*e[0],low+2.3),(*e[1],low+2.3),(u,v,low+2.85)],m)
            q.face([(*e[0],low+2.08),(*e[1],low+2.08),(*e[1],low+2.3),(*e[0],low+2.3)],m)


def pullert(q, u, v=-.86):
    q.lathe(u,v,[(low,.27),(low+.07,.27),(low+.1,.17),(low+.46,.15),(low+.52,.26),(low+.62,.27),(low+.68,.12),(low+.69,.01)],'iron',9)


def bænk(q, u, v, turn):
    f = Sted(q,u,v,low,turn)
    for i in range(3):
        f.block(0,-.17+.17*i,.45,1.9,.13,.05,'Skibsgrøn')
    for i in range(2):
        f.block(0,-.33-.05*i,.62+.18*i,1.9,.04,.13,'Skibsgrøn')
    for s in (-1,1):
        f.block(s*.75,-.05,.22,.07,.5,.44,'iron')


def lampe(q, u, watt=0):
    """A street lamp like those across the water, in fewer pieces."""
    v = -2.6
    q.lathe(u,v,[(low,.34),(low+.42,.33),(low+.5,.24),(low+1.25,.19),(low+1.45,.11),(low+4.95,.085),(low+5.2,.3),(low+5.25,.3)],'iron',8)
    q.lathe(u,v,[(low+5.25,.29),(low+6.05,.47)],'opal',6)
    q.lathe(u,v,[(low+6.05,.54),(low+6.14,.54),(low+6.42,.17),(low+6.6,.03)],'iron',6)
    for i in range(6):
        c, s = cos(i*pi/3), sin(i*pi/3)
        q.tube((u+.3*c,v+.3*s,low+5.22),(u+.48*c,v+.48*s,low+6.07),.03,'iron',n=3)
    if watt:
        lamp('Stille side • lygte',xyz(*q.where(u,v,low+5.6)),watt,.8,'ffc57f')


def gavlhus(q, u0, u1, v0, v1, eave, top, wall, palette, r=stille):
    """An old harbour house with its gable towards the viewer: plaster, white casements, hoist and pantiles."""
    l, m, c, run = u1-u0, (u0+u1)/2, (v0+v1)/2, (v1-v0)/2
    q.block(m,c,(low-.2+eave)/2,l,v1-v0,eave-low+.2,wall)
    q.add([(u,v,z) for u in (u0,u1) for v,z in ((v0,eave),(v1,eave),(c,top))],[(0,1,2),(5,4,3)],wall)
    n = round(l/.56)
    for s in (-1,1):
        k_ = 10 if s < 0 else 2                                         # the slope in sight in all its courses
        for j in range(k_):
            i = 0
            while i < n:
                e = min(n,i+r.choice((2,3,5)))
                rows = [[(u0-.14+k*(l+.28)/(2*n),c+s*(run+.42)*(1-f),eave-.2+(top-eave+.24)*f+lip+.08*(k%2)) for k in range(2*i,2*e+1)] for f,lip in ((j/k_-.004,.05),((j+1)/k_,.01))]
                q.strip(rows,r.choice(palette))
                i = e
        q.tube((u0-.1,c+s*(run+.46),eave-.2),(u1+.1,c+s*(run+.46),eave-.2),.09,'zinc',n=5)
        q.block(m,c+s*(run+.07),eave-.34,l,.16,.3,'Limewash')
        for u in (u0-.13,u1+.13):                                       # white verge boards
            q.tube((u,c+s*(run+.42),eave-.22),(u,c,top+.05),.13,'Limewash',n=4)
    q.tube((u0-.16,c,top+.12),(u1+.16,c,top+.12),.15,palette[0],n=6)
    def vindue(v, z, b, h, glas):
        """A casement in the gable, seen from -u."""
        for w,x,y,o,g in ((0,b+.24,h+.24,.05,'Limewash'),(0,b,h,.1,glas),(0,.07,h-.03,.13,'Limewash'),(0,b-.03,.07,.13,'Limewash')):
            q.block(u0-o/2-.01,v+w,z+(.12*h if y == .07 else 0.),o,x,y,g)
        q.block(u0-.12,v,z-h/2-.15,.26,b+.36,.09,'Limewash')
    gulv = low+.1
    q.block(u0-.06,c,low+.28,.14,v1-v0+.02,.62,'Sett 1')
    q.block(u0-.05,c,gulv+3.35,.12,v1-v0,.16,'Limewash')
    for i in range(5):
        v = c+(i-2)*2.12
        if i != 2:
            vindue(v,gulv+1.9,1.2,1.75,('honey','amber','honey','honey','curtain')[i])
        vindue(v,gulv+5.05,1.15,1.6,('Sash','honey','curtain','Sash','amber')[i])
    q.block(u0-.06,c,gulv+1.35,.16,1.35,2.6,'Limewash')
    q.block(u0-.12,c,gulv+1.2,.16,1.05,2.2,'bottle')
    q.block(u0-.14,c,gulv+2.45,.14,1.05,.36,'honey')
    q.block(u0-.4,c,low+.09,.8,1.9,.18,'stone')
    for v in (-1.75,1.75):
        vindue(c+v,eave+.95,1.,1.25,('honey','Sash')[v > 0])
    vindue(c,eave+2.75,.85,1.05,'curtain')
    q.block(u0-.55,c,top-.62,1.2,.2,.2,'Tømmer')                        # the old hoist
    q.tube((u0-1.,c,top-.7),(u0-1.,c,top-1.5),.025,reb,n=3)
    for u,v in ((u0+.26*l,.9),(u0+.8*l,-.9)):
        q.block(u,c+v,top+.35,1.1,.8,2.5,'brick')
        q.block(u,c+v,top+1.62,1.26,.96,.16,'iron')
        for s in (-1,1):
            q.vertical(u+.26*s,c+v,top+1.7,top+2.1,.13,'brick',n=6)
    for s,us in ((-1,(.2,.5,.8)),(1,(.34,.66))):                        # dormers with lit panes
        for i,f in enumerate(us):
            u, f_ = u0+f*l, .36
            y, z = c+s*(run+.42)*(1-f_), eave-.2+(top-eave+.24)*f_
            q.block(u,y-s*.75,z+.62,1.35,2.,1.35,'Limewash')
            q.block(u,y-s*.7,z+1.35,1.65,2.3,.12,'zinc')
            q.block(u,y+s*.27,z+.68,1.,.08,.95,('honey','Sash','amber')[i])
            q.block(u,y+s*.29,z+.68,.07,.1,.91,'Limewash')


def pølsevogn(q, u, v, turn):
    """A hot dog stand, as they stand all over town: white and red, its hatch up, a sausage on the roof."""
    f = Sted(q,u,v,low,turn)
    f.block(0,0,1.32,2.7,1.5,1.75,'Hull')
    f.block(0,0,.72,2.74,1.54,.5,'Mønje')
    f.block(0,0,2.26,3.,1.8,.12,'Mønje')
    f.block(.1,-.77,1.62,1.9,.05,.8,'honey')
    f.block(.1,-.98,1.18,2.1,.46,.07,'Nickel')
    for i in range(7):
        f.face([(-.95+.3*i,-.78,2.18),(-.65+.3*i,-.78,2.18),(-.65+.3*i,-1.75,2.),(-.95+.3*i,-1.75,2.)],'Hull' if i%2 else 'Mønje')
    for s in (-1,1):
        f.tube((-.7,s*.72,.3),(-.7,s*.86,.3),.3,'Tyre',n=9)
    f.tube((1.35,0,.5),(2.2,0,.4),.05,'iron',n=5)
    spindel(f,[(-1.,0,2.62,.05,.06),(-.85,0,2.6,.26,.2),(.85,0,2.6,.26,.2),(1.,0,2.62,.05,.06)],'Cane',7)
    spindel(f,[(-1.25,0,2.72,.03,.03),(-1.12,0,2.74,.13,.13),(1.12,0,2.74,.13,.13),(1.25,0,2.72,.03,.03)],'Mønje',7)
    person(f,.1,0,.3,-pi/2,frakke='f4efe2')
    for a,b,t in ((-.4,-2.,pi/2),(.45,-2.2,pi/2+.2),(1.5,-1.9,2.5)):
        person(f,a,b,0,t)


def ladcykel(q, u, v, turn, kasse, frakke, r=stille):
    """The three-wheeled carrier cycle of the town, two children in its box."""
    f = Sted(q,u,v,low,turn)
    for x,y,a in ((-.85,0.,.33),(.62,-.46,.27),(.62,.46,.27)):
        f.strip([[(x+R*cos(i*pi/6),y+w,a+R*sin(i*pi/6)) for i in range(12)] for R,w in ((a-.05,-.025),(a,-.025),(a,.025),(a-.05,.025))],'Tyre',True)
        f.tube((x,y-.03,a),(x,y+.03,a),.05,'Nickel',n=5)
    f.block(.62,0,.62,.95,.74,.5,kasse)
    f.block(.62,0,.885,1.,.79,.04,'Varnish')
    for a,b,t in (((-.85,0,.33),(-.4,0,.3),.025),((-.4,0,.3),(-.55,0,.9),.025),((-.4,0,.3),(.15,0,.5),.03),((-.85,0,.33),(-.5,0,.75),.02)):
        f.tube(a,b,t,kasse,n=4)
    f.tube((.12,-.34,1.05),(.12,.34,1.05),.02,'Nickel',n=4)
    f.block(-.56,0,.95,.26,.18,.07,'Hide')
    for y in (-.17,.17):
        rejsende(f,.6,y,.45,0.,r)
    g = Sted(f,-.52,0,.97,0.,1.76)
    for s in (-1,1):
        g.tube((0,s*.05,.02),(.2,s*.06,-.06-.05*s),.05,'33415c',.04,5)
        g.tube((.2,s*.06,-.05-.05*s),(.09,s*.055,-.32-.05*s),.038,'33415c',.028,5)
        g.tube((.03,s*.12,.37),(.34,s*.15,.06),.03,frakke,.022,4)
    krop(g,[(0,0,.0,.075,.1),(.01,0,.16,.066,.086),(.03,0,.34,.07,.122),(.03,0,.41,.034,.05)],frakke)
    krop(g,[(.045,0,.4,.03,.032),(.055,0,.47,.055,.05),(.05,0,.54,.043,.04)],'ebad87')
    krop(g,[(.02,0,.46,.057,.058),(.03,0,.535,.06,.058),(.035,0,.585,.028,.028)],'f4efe2')


def tønde(q, u, v, z=low, k=1.):
    q.lathe(u,v,[(z,.24*k),(z+.16*k,.3*k),(z+.42*k,.32*k),(z+.68*k,.3*k),(z+.84*k,.24*k),(z+.84*k,.01)],'Tømmer',7)
    for a in (.14,.62):
        q.lathe(u,v,[(z+a*k,.325*k),(z+(a+.08)*k,.335*k)],'iron',7)


def den_stille_side():
    """The quay in front: setts, a granite kerb under a timber capping, bollards, lamps, bicycles, a café and people with their legs over the water."""
    group('27  •  Stille side')
    r = stille
    b = Parts()
    q = kaj(b)
    q.block(-87.,-36.,(low-.06-.9)/2,250.,71.4,low-.06+.9,'Herring')
    # The paving in pieces, so that only those in the picture take room on the phone.
    for a in range(-212,38,10):
        for v0,v1,m in ((-7.4,-1.36,'Brosten'),(-12.4,-7.4,'Chaussé'),(-20.,-12.4,'Brosten'),(-28.,-20.,'Brosten'),(-37.,-28.,'Brosten'),(-48.,-37.,'Brosten')):
            q.face([(a,v0,low),(a+10,v0,low),(a+10,v1,low),(a,v1,low)],m)
    for i in range(-108,19):
        u = 1.96*i
        q.block(u,-.8,low-.18,1.93,1.1,.4+.02*(i%3),r.choice(('stone','Sett 5','stone','Sett 1')))
    b.draw('Stille side • brosten og kantsten',0,0,0)
    b = Parts()
    q = kaj(b)
    for i in range(-37,7):
        q.block(5.6*i,-.17,low+.13,5.56,.36,.3,'Tømmer')
    for i in range(-75,13):
        q.block(2.8*i+.6,.17,.55,.42,.32,2.1+.12*(i%3),'Wet oak')
    for u in (-145.5,-64.5):                                            # ladders over the edge
        for s in (-.28,.28):
            q.pipe([(u+s,-.75,low+.05),(u+s,-.7,low+.95),(u+s,-.45,low+1.18),(u+s,.1,low+1.1),(u+s,.42,low+.6),(u+s,.42,-.4)],.04,'Nickel',5)
    b.draw('Stille side • bolværk og fendere',0,0,0)
    # Lamps with bicycles against them, bollards, benches and a lifebuoy.
    b = Parts()
    q = kaj(b)
    for u,watt in ((-156.,620),(-134.,620),(-111.5,0),(-90.,620),(-62.,0),(-36.,0)):
        lampe(q,u,watt)
    b.draw('Stille side • lygter',0,0,0)
    b = Parts()
    q = kaj(b)
    for u in (-164.,-150.,-122.,-33.,-20.):
        pullert(q,u)
    for u,v,turn,farve,kurv in ((-155.2,-2.9,.12,'33415c',True),(-156.9,-2.4,3.3,'c8402f',False),(-133.,-2.9,.1,'3f7d6d',True),(-134.7,-2.35,3.2,'2a2624',False),(-110.6,-2.9,.1,'e8dcc0',False),(-61.2,-2.9,.1,'c8402f',False)):
        cykel(q,u,v,turn,farve,.12,kurv)
    for i in range(6):
        cykel(q,-131.+.64*i,-9.6,pi/2+.1,r.choice(('33415c','2a2624','c8402f','3f7d6d','8a9399','e2a93b')),.05,i%3 == 0)
    for u in (-160.,-140.,-126.5,-99.):
        bænk(q,u,-3.7,0.)
    q.block(-147.5,-1.7,low+.75,.12,.12,1.5,'Hull')
    for i in range(12):
        a, c = i*pi/6, (i+1)*pi/6
        q.tube((-147.5+.36*cos(a),-1.84,low+1.25+.36*sin(a)),(-147.5+.36*cos(c),-1.84,low+1.25+.36*sin(c)),.085,'Hull' if i%3 == 0 else 'Mønje',n=5)
    b.draw('Stille side • cykler, pullerter og bænke',0,0,0)
    # People: on the edge with their legs over the water, on the benches and strolling along.
    b = Parts()
    q = kaj(b)
    for u,n in ((-161.4,2),(-153.6,3),(-149.,2),(-143.4,3),(-138.,2),(-132.,2),(-129.,1),(-101.,3),(-97.6,2),(-67.,2),(-37.,2),(-30.,2)):
        for i in range(n):
            person(q,u+.62*i+r.uniform(-.06,.06),-.2,low+.29,pi/2+r.uniform(-.35,.35),True)
    for u,v,turn in ((-160.4,-3.65,pi/2),(-139.6,-3.65,pi/2-.2),(-140.3,-3.65,pi/2+.3),(-126.8,-3.65,pi/2),(-98.6,-3.65,pi/2)):
        person(q,u,v,low+.48,turn,True)
    for u,v,turn in ((-158.6,-6.4,.1),(-157.8,-7.1,0.),(-136.8,-3.7,1.2),(-136.,-3.3,2.6),(-128.6,-7.2,3.1),(-128.2,-8.,3.2),(-114.,-5.4,.1),(-113.4,-6.2,0.),(-103.,-2.4,1.5),(-92.6,-5.6,2.9),
                     (-80.,-3.2,1.4),(-79.2,-3.4,1.7),(-74.,-7.8,.2),(-60.,-4.8,.4),(-53.,-7.6,3.2),(-52.6,-8.4,3.),(-42.,-4.4,.1)):
        person(q,u,v,low,turn)
    cykel(q,-117.6,-10.2,pi,'c8402f',0.,False,'f4efe2')
    ladcykel(q,-150.6,-8.8,.06,'Skibsgrøn','e2a93b')
    b.draw('Stille side • folk',0,0,0)
    b = Parts()
    q = kaj(b)
    pølsevogn(q,-139.,-8.4,-.55)
    for u,v,z,k in ((-73.4,-2.4,low,1.),(-72.6,-2.9,low,1.),(-72.7,-2.1,low,1.),(-72.9,-2.45,low+.84,1.),(-71.6,-2.3,low,.9)):
        tønde(q,u,v,z,k)
    for u,v,z,l in ((-75.2,-2.6,.35,1.),(-75.1,-2.5,1.,.7),(-76.4,-2.3,.3,.9)):
        q.block(u,v,low+z,l,.8,.6,'Cane')
    b.draw('Stille side • pølsevogn og tønder',0,0,0)
    b = Parts()
    q = kaj(b)
    for i,(u,v) in enumerate(((-139.,-15.4),(-133.6,-14.6),(-128.,-15.8),(-122.4,-14.9),(-136.4,-20.2),(-130.6,-20.8),(-124.8,-20.),(-119.,-20.6))):
        bord(q,u,v,('Mønje','Vandblå','Skibsgrøn')[i%3],r.choice((2,3,3)))
    # Bulbs on a wire around the tables.
    stolper = ((-141.6,-12.9),(-129.6,-12.7),(-117.6,-12.9),(-116.4,-23.4),(-128.6,-23.8),(-141.,-23.2))
    for u,v in stolper:
        q.vertical(u,v,low,low+3.7,.05,'Oxford',n=5)
    for (a,b_),(c,d) in zip(stolper,stolper[1:]+stolper[:1]):
        n = round(hypot(c-a,d-b_)/.95)
        wire = [(a+(c-a)*i/n,b_+(d-b_)*i/n,low+3.65-.5*sin(pi*i/n)) for i in range(n+1)]
        for p,g in zip(wire[::3],wire[3::3]+wire[-1:]):
            q.tube(p,g,.018,'Oxford',n=3)
        for p in wire[1:-1]:
            q.vertical(p[0],p[1],p[2]-.2,p[2]-.02,.08,'opal',.04,5)
    lamp('Stille side • havnecafé',xyz(*q.where(-129.6,-18.,low+3.)),260,1.2,'ffbe78')
    b.draw('Stille side • havnecafé',0,0,0)
    b = Parts()
    q = kaj(b)
    gavlhus(q,-152.,-128.4,-47.6,-36.6,low+7.3,low+11.9,'Lys okker',('8a3a22','94402a','8f3e25','9b4730'))
    # Its neighbours show their roofs when the view turns.
    for u0,u1,eave,top,wall,tag in ((-128.3,-106.,6.4,9.9,'cream','slate'),(-106.,-86.,5.2,8.9,'rose','tile'),(-86.,-62.,5.,8.5,'white','redtile'),(-62.,-40.,5.4,9.,'ochre','tile')):
        u, l = (u0+u1)/2, u1-u0
        q.block(u,-42.,(low-.2+eave)/2,l,10.6,eave-low+.2,wall)
        q.add([(x,y,z) for x in (u0,u1) for y,z in ((-47.3,eave),(-36.7,eave),(-42.,top))],[(0,1,2),(5,4,3)],wall)
        for s in (-1,1):
            q.face([(u0-.1,-42.+s*5.7,eave-.3),(u1+.1,-42.+s*5.7,eave-.3),(u1+.1,-42.,top+.06),(u0-.1,-42.,top+.06)],tag)
        q.block(u0+.3*l,-42.7,top+.3,1.,.8,2.2,'brick')
        for i in range(5):
            q.block(u+(i-2)*.19*l,-47.33,low+2.1,1.2,.12,1.55,('honey','Sash','amber','honey','Sash')[i])
    b.draw('Stille side • huset på hjørnet',0,0,0)


def kajlinde(steder):
    """Lindens on the near quay, from the same hand as those across the water."""
    global grade, limes, leaves_on_quay
    hold, grade = grade, low
    limes, leaves_on_quay = Parts(), Parts()
    for u,v,h in steder:
        linden(u,v-edge,h)
    limes.finish('Stille side • lindetræer')
    leaves_on_quay.finish('Linden canopy • Stille side')['breeze'] = .31
    grade = hold


def fortøjede_skibe():
    """Three old ships along the near quay, on lines to its bollards."""
    group('28  •  Skibe på den stille side')
    for navn,u,s,L,B,farve,bælte,master,hus,tag,spyd in (
            ('Galease',-82.,-1,24.,6.,'Trætjære','Hull',((.17,18.5,8.4),(-.24,15.5,6.2)),(-.36,3.4,1.9),'Skibsgrøn',6.2),
            ('Kutter',-50.,1,16.5,5.,'Skibsgrøn','Hull',((.1,15.,6.6),),(-.3,3.,2.1),'Mønje',4.2),
            ('Jagt',-110.4,-1,13.4,4.4,'Hull','Vandblå',((.12,13.4,5.8),),(-.27,2.4,1.5),'Vandblå',3.8)):
        b = Parts()
        k = kaj(b)
        v = B/2+.8
        q = Sted(k,u,v,0.,0. if s > 0 else pi)
        dæk = skude(q,L,B,farve,bælte,master,hus,tag=tag,spyd=spyd)
        for t,y in ((.02,-.1),(-.12,.26),(-.42,-.1)):
            person(q,t*L,y*B,dæk(t*L)+(.62 if t == .02 else 0.),stille.uniform(0,6.),t == .02)
        for t,y,ud,hæng in ((.44,.2,3.4,.35),(.4,.3,-3.2,.25),(-.48,.3,-2.6,.3),(-.44,.32,3.4,.25)):
            p = u+s*(t*L+ud)
            pullert(k,p)
            tovværk(k,(u+s*t*L,v-y*B,dæk(t*L)+.75),(p,-.8,low+.55),hæng)
        if navn == 'Galease':
            # The gangway, and a chain of bulbs over both masts.
            k.add([(-80.6+x,y,z+w) for x in (-.4,.4) for y,z in ((-1.3,low+.02),(1.1,2.2)) for w in (0.,.07)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)],'Dæksplanker')
            for x in (-.4,.4):
                for y,z in ((-1.2,low+.05),(-.1,low+.5),(1.05,2.2)):
                    k.vertical(-80.6+x,y,z,z+.95,.025,'Hull',n=4)
                k.tube((-80.6+x,-1.2,low+1.),(-80.6+x,1.05,3.15),.02,reb,n=3)
            kæde = [(.5*L+5.6,3.),(.158*L-.2,dæk(.17*L)+18.2),(-.25*L-.1,dæk(-.24*L)+15.2),(-.5*L-.4,dæk(-.5*L)+1.2)]
            for (a,h),(c,g) in zip(kæde,kæde[1:]):
                n = round(hypot(c-a,g-h)/1.15)
                for i in range(1,n):
                    f = i/n
                    q.vertical(a+(c-a)*f,0,h+(g-h)*f-.35*sin(pi*f)-.1,h+(g-h)*f-.35*sin(pi*f)+.06,.075,'opal',.045,5)
            lamp('Galease • dækslampe',xyz(*q.where(-.2*L,-1.4,dæk(0)+2.6)),130,.6,'ffbe78')
        b.draw(navn,0,0,0)


def bådebro():
    """The float where the picnic boats are let, with its ramp."""
    b = Parts()
    q = kaj(b)
    q.block(-134.,5.5,.16,13.,2.6,.62,'Tømmer')
    for i in range(26):
        q.block(-140.25+.5*i,5.5,.5,.46,2.7,.06,'Dæksplanker')
    for u in (-139.8,-128.2):
        q.vertical(u,7.05,-1.2,2.7,.17,'Wet oak',n=8)
        q.vertical(u,7.05,2.7,2.86,.19,'Hull',n=8)
    q.add([(-129.4+x,y,z) for x in (-.6,.6) for y,z in ((-.4,low+.3),(4.6,.6),(-.4,low+.38),(4.6,.68))],[(0,1,3,2),(4,6,7,5),(2,3,7,6),(0,4,5,1),(0,2,6,4),(1,5,7,3)],'Dæksplanker')
    for x in (-.6,.6):
        for i in range(4):
            y, z = -.3+1.6*i, low+.34-.23*i
            q.vertical(-129.4+x,y,z,z+1.,.03,'Hull',n=4)
        q.tube((-129.4+x,-.3,low+1.34),(-129.4+x,4.5,low+.65),.03,'Hull',n=4)
    picnicbåd(Sted(q,-137.4,8.35,0.,.05),False)
    picnicbåd(Sted(q,-132.2,8.4,0.,pi-.04),False)
    for u,v,turn in ((-135.2,5.2,1.8),(-134.4,5.7,2.9),(-130.6,5.,.8)):
        person(q,u,v,.53,turn)
    b.draw('Bådebro',0,0,0)


def på_vandet():
    """The boat of the canal tours and the small fry around it."""
    group('29  •  Både på kanalen')
    b = Parts()
    q = flyder(b,4.3,.598,196.)
    x, d, z = rundfart(q)
    dannebrog_flag(x,d,z,1.5,.2)
    for x in (-4.4,4.4):
        lamp('Kanalrundfart • lampe',xyz(*q.where(x,0,2.65)),131,.82,'ffbe78')
    b.draw('Kanalrundfart',0,0,0)
    kølvand('Kølvand • rundfart',*chart(4.3,.598),196.,17.6,4.4,80)
    lucia()
    b = Parts()
    picnic = flyder(b,-4.8,.747,28.)
    picnicbåd(picnic)
    lamp('Picnic • lanterne',xyz(*picnic.where(.3,0,1.93)),42,.24,'ffb25c')
    kajak(flyder(b,-14.8,.81,20.),'e2a93b')
    kajak(flyder(b,-12.4,.784,38.),'c8402f',fase=-1)
    jolle(flyder(b,15.6,.66,150.),4.6,'Vandblå')
    smakkejolle(flyder(b,19.1,.552,12.))
    b.draw('Småbåde',0,0,0)
    kølvand('Kølvand • picnicbåd',*chart(-4.8,.747),28.,4.7,2.6,22,.6)
    kølvand('Kølvand • smakkejolle',*chart(19.1,.552),12.,7.4,2.4,26,.75,.7)
    kølvand('Kølvand • kajakker',*chart(-14.8,.81),20.,5.,.7,14,.45)
    kølvand('Kølvand • kajakker',*chart(-12.4,.784),38.,5.,.7,14,.45)
    b = Parts()
    for u,top,turn,k,m in ((-8.,.909,20.,1.1,'Hull'),(-6.4,.927,8.,1.05,'Hull'),(-7.1,.9,30.,.64,'a89c8c'),(-5.7,.91,10.,.62,'a89c8c'),(-7.5,.938,25.,.64,'a89c8c'),(.7,.819,200.,1.05,'Hull'),(1.8,.829,170.,1.,'Hull')):
        svane(flyder(b,u,top,turn),k,m)
    for u,top,turn in ((-3.1,.957,30.),(-3.7,.97,60.),(-4.3,.979,20.),(-4.7,.966,10.)):
        and_(flyder(b,u,top,turn),1.15)
    b.draw('Svaner og ænder',0,0,0)
    b = Parts()
    for u,top,h,turn in ((-6.,.7,9.,200.),(1.,.76,7.,150.),(13.,.57,10.,30.),(-15.,.72,8.,20.)):
        x, d = chart(u,top)
        maage(b,x,d,tide+h,radians(turn),1.1)
    b.draw('Måger',0,0,0)


den_stille_side()
kajlinde(((-157.6,-26.6,7.6),(-147.4,-17.8,8.1),(-104.,-17.2,7.7),(-91.,-17.6,8.3),(-78.,-17.3,7.5)))
fortøjede_skibe()
bådebro()
på_vandet()
