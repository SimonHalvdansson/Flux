"""Copenhagen • Nyhavn from the south quay, in metres along and across the canal."""
from random import Random
from hillside import focus, foliage, obj, pitch

tide = -2.46
grade = 1.70
along = .512
inland = sqrt(1 - along**2)
random = Random(1854)

# Look across the bow of the white cutter from above the opposite bank.
# The longer lens keeps the distant houses close in scale to the first row.
camera = sc.camera
sight = .138
camera.location = xyz(0, -464, 70.9)
camera.rotation_euler = xyz(0, 1, -sight).to_track_quat('-Z', 'Y').to_euler()
camera.data.clip_end = 960

# Place the painted sky beyond the end of the canal, keeping the sun
# above the ridge of pantiles in both crops.
sky = obj('Harbour sky', None)
sky.scale = (760/focus,)*3
sky.location = camera.location + (xyz(.073, focus, -sight*focus+2.58) - back(0,4,84))*(760/focus)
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
    # Cover the entire canal. Tighter sampling near the moorings.
    t = -180 + .35*j if j < 420 else -33+.125*(j-420)+.00022*(j-420)**2
    v = 1 - .156*i - .00086*max(0,i-160)**2
    z = .013*sin(1.64*t+.39*v+.54*cos(.68*v+.33*t)) + .007*sin(1.17*v-2.36*t)
    z += .003*sin(1.03*v+6.95*t) + .0017*sin(2.41*v-13.7*t)
    return quay(t,v,z)


grid_mesh('Inlet',510,1420,wave,'Fjord')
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
    (12.2,17.2,4,3,'white',    'tile',   3.84,1),
    (14.6,16.3,3,4,'redbrick', 'slate',  4.05,2),
    (14.0,15.5,3,4,'sage',     'tile',   3.31,2),
    (10.6,17.1,4,3,'ochre',    'redtile',3.63,1),
    (16.2,17.8,4,5,'cream',    'slate',  3.25,3),
    (17.6,16.1,3,5,'brick',    'tile',   3.72,2),
    (16.5,18.5,4,4,'white',    'tile',   3.83,2),
    (18.0,16.3,3,5,'redbrick', 'slate',  4.21,3),
    (14.0,16.8,3,4,'ochre',    'tile',   3.32,2),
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
bank.block(98,20,(grade-1.2)/2,428,40,grade+1.2,'Herring')
bank.finish('North quay • retaining wall')

# Finish the block on the camera side, and close the opposite shore.
group('10  •  Copenhagen roofscape')
bank_angle = atan2(inland,along)
city_house(*harbour(-21.65,front_y+depth/2,grade),10.7,depth,14.6,
           'ochre','gable',bank_angle,floors=4,bays=4)
south = Parts()
south.block(66,-190,(grade-1.2)/2,492,24,grade+1.2,'Herring')
south.finish('Opposite quay')
for t in range(-18,307,18):
    city_house(*harbour(t,-188,grade),18,11,random.uniform(12,17),
               random.choice(['sage','cream','brick','ochre']),rot=bank_angle+pi,
               floors=4,bays=5,detail=1)


def window(b,t,y,z,w,h,glass,detail):
    # Offset rails, muntins and projecting stone sills catch the evening sun.
    b.block(t,y-.046,z,w+.22,.11,h+.19,trim)
    b.block(t,y-.118,z,w,.061,h,glass)
    if detail:
        b.block(t,y-.17,z,w*.053,.066,h,trim)
        b.block(t,y-.17,z+h*.108,w,.065,.1,trim)
        b.block(t,y-.132,z-h/2-.135,w+.43,.31,.118,trim)
    if detail == 2:
        for a in (-1,1):
            b.block(t+a*w*.5,y-.17,z,.089,.112,h+.13,trim)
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
for i in range(-9,110):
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
docks.finish('Granite coping, bollards and oak fenders')
for t in (-8.37,5.1,27,45.773,61,80,99.19,125.23,158,196,245):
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
              (58.6,4.1,6.94),(81.3,4.36,8.24),(114.1,4.3,7.9),(149,4.31,9.44),(193,4.11,9.66)):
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


# The clock tower and warehouses share a continuous quay across the canal.
group('19  •  End of the harbour')
east = Parts()
east.block(324,-24,(grade-1.2)/2,24,128,grade+1.2,'stone')
east.finish('East bank')
for v in range(-60,5,8):
    city_tree(*harbour(315,v,grade),8.1,well=True)
    city_lamp(*harbour(313,v+2,grade),5.9)
for v in range(-69,36,12):
    if v == -9:
        city_house(*harbour(331,v,grade),12,8,13,'brick','gable',bank_angle-pi/2,detail=1)
        continue
    city_house(*harbour(324,v,grade),12,11,random.uniform(12,16),
               random.choice(['white','ochre','redbrick','sage']),
               random.choice(['front','gable']),bank_angle-pi/2,floors=4,bays=4,detail=1)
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

# Beyond the quayside, three streets converge towards the copper church.
# Preserve a small court for the bell tower and an open square beneath the
# drum. The parallel rows retain the changing angle of the quay on tilt.
from city_districts import District

group('21  •  Frederiksstaden')
# Groups in the courtyards are seen over the rooftops. Keep their
# colours in the same evening haze as the masonry on either side.
garden_haze = District('Linden canopy • courtyard',1767,.34)
gr = garden_haze.rng
urban_trees = city_parts()


def courtyard_lime(x,d,z,h,span):
    b = urban_trees
    stem = Vector((x,d,z))
    fork = stem+Vector((gr.uniform(-.016,.023)*h,0,h*.44))
    b.tube(stem,fork,h*.0188,'Bark',h*.0128,7)
    for i in range(12):
        a = i*2.4+gr.uniform(-.146,.224)
        r = h*span*gr.uniform(.109,.159)
        spread = h*span*(1-i/12)*gr.uniform(.137,.206)
        q = fork+Vector((spread*cos(a),spread*sin(a),h*(.168+.023*i)))
        b.tube(fork,q,h*.009,'Bark',h*.0036,5)
        ring = [q+Vector((r*cos(a+j*pi/3),r*sin(a+j*pi/3),r*gr.uniform(-.33,.24)))
                for j in range(6)]
        tip = q+Vector((.071*r,.158*r,r*gr.uniform(.867,1.147)))
        faces = [(i,(i+1)%6,6) for i in range(6)]+[(i,7,(i+1)%6) for i in range(6)]
        b.add(ring+[tip,q-up*r],faces,gr.choice(('4a633a','5b743b','797932','8f9438')))


infill = Parts()
infill.block(114,65,.25,451,50,2.9,'Herring')
infill.finish('Paved courtyards')
for row,(v,depth,veil) in enumerate(((26,11,.067),(46,14,.139),(72,13,.253))):
    street = District('Merchant courtyards',1826+row,veil)
    r = street.rng
    t = -67+row*46
    while t < 320:
        w = r.uniform(10.1,16.7)
        mid = t+w/2
        t += w
        if row == 0 and abs(mid-67) < w/2+3.6:
            continue
        if row == 2 and abs(mid-229.4) < w/2+9.6:
            continue
        floors = r.choice((3,4,4,4,5) if row < 2 else (3,3,4,4,4))
        style = r.choice(('hip','gable','hip','front','gable','gable'))
        off = r.uniform(-.88,.88)
        height = floors*r.uniform(3.48,4.09)
        angle = bank_angle
        if row == 2:
            off += 1.137*sin(mid*.153)
            angle += .061*sin(mid*.127)
            height *= .886 + .108*sin(mid*.124)
        street.house(*harbour(mid,v+off,grade),w-(.604 if row==2 else 0),depth,
                     height,floors,
                     r.choice(('white','sage','rose','cream','ochre','brick','redbrick')),
                     r.choice(('slate','tile','redtile','tile','zinc')),angle,
                     style=style, dormers=row < 2, chimneys=r.choice((1,1,2)))
        if row != 2 and r.random() < .2:
            x,d,z = harbour(t-1.17,v+depth/2+2.1,grade)
            ht = r.uniform(15.6,21.7)
            if abs(x-31.95) < 15.284:
                ht *= .679
            courtyard_lime(x,d,z,ht,r.uniform(.91,1.18))
    if row == 2:
        church = District('Marble church',1749,.169)
        church.lantern(*harbour(229.4,68.62,grade),29.21,17.64,'stone',dome=True,rot=bank_angle)


# Beyond the diagonal of Nyhavn are shorter streets, with the distant
# roofs offset against one another. Work directly in camera-local metres.
# The church sits in a clear square where the two street grids meet.
group('22  •  The streets beyond the canal')
slab(-68,166,-1.8,154,118,1.94,'Herring')
for row,(road,start,end,veil) in enumerate(((126,-143,-26,.392),
                                           (171,-142,1,.472),(204,-146,9,.602))):
    district = District('Old Copenhagen • pantiles',1712+row,veil)
    rd = district.rng
    x = start
    turn = .097 if row == 0 else -.141 if row == 1 else .063
    while x < end-4.1:
        w = min(rd.uniform(7.4,13.9),end-x)
        mid = x+w/2
        x += w + rd.uniform(.298,1.373)
        if row == 1 and abs(mid+41.48) < w/2+4.96:
            continue
        d = road + rd.uniform(-2.17,1.929)+turn*(mid+63)
        floors = rd.choice((3,3,3,4) if row == 0 else (2,3,3))
        h = floors*rd.uniform(2.64,3.309)*(1.+.122*cos(mid*.141))
        if row:
            h *= .876 + .106*sin(mid*.218)
        district.house(mid,d,-.839,w-.319,rd.uniform(6.92,10.84),h,floors,
                       rd.choice(('white','sage','rose','cream','ochre','brick')),
                       rd.choice(('slate','tile','tile','redtile','zinc')),turn+rd.uniform(-.048,.061),
                       style=rd.choice(('hip','gable','hip','front','hip')),bays=4,
                       dormers=row!=2 and sin(mid*1.153)>.0, chimneys=rd.choice((0,1,1,1,2)))
    if row == 1:
        district.lantern(-41.48,166.27,-.838,20.018,4.42,'brick',rot=turn)
        district.house(-40.08,176.61,-.837,9.07,12.46,8.117,2,'brick','copper',
                       turn,style='front',rise=4.688,bays=3,chimneys=0)
for x,d,count in ((-98,144,3),(-69,147,3),(-58,151,2),(-29,153,2),(-10,186,3)):
    for i in range(count):
        courtyard_lime(x+i*4.528,d+gr.uniform(-2.13,2.51),-.854,
                       gr.uniform(9.15,14.38),gr.uniform(.919,1.181))
garden_haze.finish(urban_trees,0,0,0)['breeze'] = .147
