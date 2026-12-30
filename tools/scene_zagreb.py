"""Zagreb • St Mark's Square and a compressed descent from Gradec.

The coloured roof is laid out tile by tile. The two heraldic designs are
drawn at roof scale so the front, the gable and the tower move separately
as the camera passes across them.

The view is due north, about 1 degree, from the air above Ilica (45.8112 N, 15.9735 E).
East is on the right, where the choir and the bell tower of St Mark's stand. The evening
sun belongs on the left. Behind the church lie the priests' tower (6 degrees), Mirogoj (20),
the summit of Sljeme (-11) and Medvedgrad (-21). Mirogoj and the castle are drawn some 18
degrees nearer the middle, the summit 10 and the cathedral (53) fifty. St Catherine's of
the Jesuits lies south of the square, beside Lotrščak, so it has no place in the distance.
"""
from math import hypot, radians, tau
from random import Random

from city_districts import District
from city_kit import city_bond, city_material, roof_trim
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, strollers
from hillside import aim_camera

pitch, distance, target = 15.731, 229.841, 5.108
aim_camera(xyz(0, -distance*cos(radians(pitch)), target+distance*sin(radians(pitch))),
           pitch, 350.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd
sight = bd.Lens()
summer = Random(1904)
uniform = summer.uniform
choice = summer.choice
turn = .264
ca,sa = cos(turn),sin(turn)


def square(x,d):
    return x*ca-d*sa-.914, x*sa+d*ca+.243


def place(b, name, x=0, d=0, z=0, a=0):
    return b.draw(name,*square(x,d),z,turn+a)


group('11  •  Šarena crkva')
for name,tone,shadow,grain in [
        ('Vapno','fff4d9','e7d8bc',(3.26,3.52,4.22)),
        ('Bijeli kamen','fff0cc','c2aa8c',(3.26,5.71,6.22)),
        ('Rebra','d4b289','a28462',(7.26,5.52,8.22)),
        ('Gornji grad','efc39d','bb8c69',(4.36,3.738,2.182)),
        ('Grič','dcc0a7','9e846f',(4.327,5.631,3.819)),
        ('Lokva','8d7469','5f524d',(4.578,6.394,13.12)),
        ('Granit','cbbaab','8f8172',(5.221,4.18,6.12)),
        ('Kamen','ab8b71','775b51',(6.23,4.21,9.672))]:
    surface(name,tone,.617,texture=(shadow,grain,.018))
surface('Patina • Gradec','598579',.426,.321,('25453f',(7.17,6.33,2.021),.011))
surface('Bakreni šav','a9b991',.422,.433,('6e9183',(7.17,6.33,2.021),.009))
surface('Pozlata','ffc354',.282,.673,('b07525',(8.67,4.79,5.74),.011),.178)
surface('Vitraj • azur','2d6597',.343,.408,('162844',(4.371,4.701,12.886),.005),.239)
surface('Vitraj • rumen','b43727',.345,.413,('511e1c',(8.376,4.701,12.886),.005),.569)
surface('Vitraj • med','ff9c3c',.247,.313,('983818',(6.376,3.712,12.886),.005),1.418)
for finish in ('tile','redtile','slate'):
    city_bond(city_material(finish),course=.091)
ivory,sandstone,rib = 'Vapno','Bijeli kamen','Rebra'
brick,step,lead,road,plinth = 'Gornji grad','Grič','Lokva','Granit','Kamen'
patina,ribs,gold = 'Patina • Gradec','Bakreni šav','Pozlata'
ocean,ruby,amber = 'Vitraj • azur','Vitraj • rumen','Vitraj • med'
for finish in (ivory,sandstone,patina,ocean,ruby,amber):
    city_material(finish)['bake_density'] = 1.33
leadlight = '282536'
panes = ['smoke','cool','curtain','cool','smoke','honey','amber']
red,navy,white,blue,yellow,green,ochre,outline = list(range(8))
glazes = []
for i,(tint,low) in enumerate([('d72c24','9d281a'),('1f4677','172443'),
                               ('fff1d9','dfcfad'),('579eba','3e79a3'),
                               ('ffcb45','cc7b21'),('558058','354731'),
                               ('d76335','b3381f'),('422f3d','291927')]):
    glazes.append(surface('Glazura %d'%i,tint,.371,.108,(low,(8,9,6),.011)))


def shield(x,y,city):
    """32 x 30 tile escutcheon. The point is at the bottom."""
    if y<0 or y>29:
        return None
    u = abs(x)
    limit = 15 if y<=15 else round(15*(1-((y-15)/15)**2)**.638)
    if u>limit:
        return None
    if y in (0,29) or u==limit:
        return outline
    if city:
        # Three towers, open gate, star on one side, crescent on the other.
        if abs(x-9)+abs(y-5)<2.6 or abs(x-9)==2 and abs(y-5)==2:
            return yellow
        if (x+9)**2+(y-5)**2<8 and (x+7)**2+(y-4)**2>4:
            return white
        if y>=22:
            if u<=1+(y-22)*.48:
                return white
            return green
        if y>=16 and u<=11:
            if y>=18 and (u<=2 or y>=19 and u<=3):
                return outline
            if y==16 and x%3==1:
                return red
            if u>9:
                return navy
            return white
        for a,h in [(-7,9),(0,5),(7,9)]:
            d = x-a
            if abs(d)>2 or y<h:
                continue
            if y==h and d%2:
                return red
            if y in (h+3,h+4) and d==0:
                return navy
            return white if d<=1 else blue
        return red
    # Croatia, Dalmatia and Slavonia. Resolve the lions, star and running
    # marten as small clusters of ochre and cobalt tiles.
    if y<=15:
        if x<0:
            return red if ((x+15)//3+(y-1)//3)%2==0 else white
        if x==0:
            return outline
        for u0,v0 in [(4,5),(11,5),(7,11)]:
            dx,dy = abs(x-u0),y-v0
            if (dx<=2 and -1<=dy<=1) or (dy==2 and dx<=1):
                return ochre if dx==1 and dy==0 else yellow
            if dy==-2 and dx in (0,2):
                return yellow
        return blue if (x+y)%7==1 else navy
    if y in (19,24):
        return white
    if 20<=y<24:
        if x in range(-5,4) and y==21 or x in (-6,-7,4,5) and y==20:
            return outline
        if abs(x) in (3,4) and y==22:
            return outline
        return red
    if (y==17 and u<3) or (u==0 and 16<=y<=18):
        return yellow
    return navy


def emblem(i,j):
    if min(i,119-i,j,43-j)==0:
        return navy
    if j in (1,42) or i in (1,118):
        return white
    if j in (2,41):
        return ochre if i%3 else yellow
    if i in (2,117):
        return red
    if j>34:
        # Woven diamonds below the shields continue along the eaves.
        u,v = (i+2)%9-4,j-38
        if abs(u)+abs(v)==3:
            return navy
        if abs(u)+abs(v)<2:
            return red if i%2==0 else yellow
        return white if abs(v)<3 else green
    offset = min(abs(i-33),abs(i-86))
    if offset<=15:
        token = shield(i-(86 if i>=60 else 33),j-4,i>=60)
        if token is not None:
            return token
    x,y = (i+3)%10-5,(j+2)%10-5
    r = abs(x)+abs(y)
    if r in (0,10):
        return yellow
    if r in (1,2,8,9):
        return red if (i-j)//5%2==0 else ochre
    if r in (4,6):
        return navy
    return white if r in (3,7) else blue


church = city_parts()
eaves, peak = 4.084,7.883
length = 11.678
for k in range(3):
    church.block(0,0,.043+.072*k,length+.534-.111*k,6.166-.131*k,.083,step)
church.block(0,0,eaves*.5,length,5.841,eaves,ivory)
church.block(0,0,.34,length+.149,5.972,.344,plinth)
church.block(0,0,.574,length+.187,6.056,.092,sandstone)
for u in [-1,1]:
    p = city_parts()
    polygon(p,[(-2.93,eaves-.066),(2.93,eaves-.066),(0,peak)],-.113,.181,ivory)
    for k in range(13):
        x = (k-6)*.306
        if k%3==0:
            p.block(x,-.127,4.673,.138,.079,.271,plinth)
    for d in [-1,1]:
        p.tube((d*2.962,-.161,4.071),(0,-.161,7.871),.092,sandstone,n=6)
        for k in range(8):
            x = d*(k+.5)*.353
            p.block(x,-.116,7.274-1.263*abs(x),.149,.162,.326,rib)
    p.vertical(0,-.04,7.786,8.483,.045,leadlight,n=6)
    p.tube((-.224,-.03,8.288),(.224,-.03,8.288),.047,leadlight,n=6)
    place(p,'Zabat',u*length/2,0,0,u*pi/2)
for z,w,h,m in [(3.84,5.981,.129,rib),(3.947,6.134,.132,sandstone),(4.042,6.197,.103,lead)]:
    church.block(0,0,z,length+.206,w,h,m)
for x in [-5.786,-3.506,-1.212,1.212,3.506,5.786]:
    for side in [-1,1]:
        for low,high,width,depth,m in [(.071,.864,.51,.533,step),(.86,.947,.566,.58,sandstone),
                       (.94,2.307,.417,.479,ivory),(2.297,2.418,.429,.484,rib),
                       (2.414,3.683,.348,.331,ivory)]:
            church.block(x,2.955*side,(low+high)*.5,width,depth,high-low,m)
        frieze(church,x,2.961*side,[(3.657,.419,.409),(3.928,.233,.147)],sandstone)
place(church,'Sv. Marko • lađa')

# Keep the 44 courses and their mortar on one pitch. The model atlas
# samples the entire heraldic pattern together, including the lip shadows.
tiles = city_parts()
tiles.add([(6.,0,peak),(-6.,0,peak),(-6.,-3.21,eaves),(6.,-3.21,eaves)],[(0,1,2,3)],lead)
for j in range(44):
    v = j/44
    d = (j+1.054)/44
    for i in range(120):
        x,r = i*.1-6,i*.1-5.902
        z = peak+(eaves-peak)*v+.037
        bottom = peak+(eaves-peak)*d+.063
        tiles.add([(x,-3.21*v,z),(x,-3.21*d,bottom),(r,-3.21*d,bottom),(r,-3.21*v,z)],
                  [(0,1,2,3)],glazes[emblem(i,j)])
place(tiles,'Grbovi • višebojni crijep')
cap = city_parts()
cap.add([(6.,0,peak),(-6.,0,peak),(-6.,3.21,eaves),(6.,3.21,eaves)],[(3,2,1,0)],'tile')
for i in range(55):
    x = (i-27.5)*.219
    cap.tube((x,0,peak+.047),(x+.221,0,peak+.047),.079,glazes[choice([red,ochre])],.061,7)
for s in [-1,1]:
    cap.tube((-6.075,3.211*s,eaves),(6.041,3.211*s,eaves),.081,lead,n=7)
place(cap,'Sljeme i oluci')


# Low polygonal eastern apse. A cut through the east wall of the nave
# disappears behind the tower, leaving three lit chapel panes visible.
apse = city_parts()
lathe(apse,0,0,[(-.007,2.49),(.47,2.49),(.641,2.328)],plinth,10,pi/10)
lathe(apse,0,0,[(.631,2.328),(3.57,2.328)],ivory,10,pi/10)
lathe(apse,0,0,[(3.51,2.383),(3.695,2.468)],sandstone,10,pi/10)
lathe(apse,0,0,[(3.664,2.567),(6.247,.074)],'redtile',10,pi/10)
place(apse,'Svetište',5.759,0)

group('12  •  Zvonik')
bx,by = 5.86,2.327
tower = city_parts()
tower.block(0,0,4.371,2.234,2.234,8.742,ivory)
for h in [1.27,3.61,5.69,7.81,8.76]:
    tower.block(0,0,h-.181,2.284,2.284,.215,brick)
    tower.block(0,0,h-.061,2.403,2.403,.134,sandstone)
    tower.block(0,0,h+.028,2.465,2.465,.067,lead)
for s in (-1, 1):
    for t in (-1, 1):
        tower.block(s*.971,t*1.084,4.782,.213,.16,7.57,sandstone)
for i in range(4):
    face = city_parts()
    a = pi*.5*i
    for u in [-1,1]:
        face.block(.916*u,-.031,4.636,.178,.138,7.827,sandstone)
        for k in range(7):
            face.block(.979*u,-.073,5.883+.236*k,.294 if k%2 else .39,.132,.189,brick)
    for bot,w,h in [(4.051,.491,.962),(5.928,.683,1.391)]:
        arch(face,0,-.019,bot,w,h,w*.516,leadlight)
        for j in range(8):
            z = bot+(h-.193)*(j+.35)/8
            face.block(0,-.043,z,w*(.962 if j<7 else .781),.065,.047,lead)
        archivolt(face,0,-.091,bot+h-w*.516,w*.5,w*.516,.089,.109,brick)
        for u in [-1,1]:
            face.block(u*(w+.09)*.5,-.051,bot+(h-.505*w)*.5,.09,.097,h-.504*w,brick)
        face.block(0,-.066,bot-.038,w+.297,.209,.107,sandstone)
    h = 8.228
    for rad,y,m in [(.587,.119,brick),(.542,.166,sandstone),(.468,.196,leadlight),
                    (.429,.205,'ffffdd'),(.336,.219,step),(.305,.232,ivory)]:
        face.tube((0,.007,h),(0,-y,h),rad,m,n=24)
    for t in range(12):
        dx,dz = sin(pi*t/6),cos(pi*t/6)
        face.tube((.347*dx,-.243,h+.347*dz),(.418*dx,-.243,h+.418*dz),.021,leadlight,n=4)
    for t,l in [(5.279,.221),(1.044,.369)]:
        face.tube((0,-.264,h),(l*sin(t),-.264,h+l*cos(t)),.046,leadlight,.013,6)
    face.tube((0,-.294,h),(0,-.277,h),.052,gold,n=8)
    place(face,'Sat i bifore',bx+1.117*sin(a),by-1.117*cos(a),0,a)

# The four projecting dormer-like arches over the clocks soften the transition
# between the square base and the lantern over the copper bell.
for i in range(4):
    crown = city_parts()
    a = i*pi/2
    archivolt(crown,0,-1.277,8.407,.512,.369,.098,.442,patina)
    place(crown,'Luk zvonika',bx,by,0,a)
dome_profile = [(8.784,1.535),(8.894,1.315),(9.093,1.212),
                (9.349,1.143),(9.62,.93),(9.799,.614),(9.894,.583),(9.958,.689)]
frieze(tower,0,0,[(8.811,2.541,2.541),(9.096,1.99,1.99)],patina)
dome_start = len(tower.fs)
lathe(tower,0,0,dome_profile,patina,12,pi/12)
for j in range(8):
    a = (j+.5)*pi/4
    tower.vertical(.427*cos(a),.427*sin(a),9.951,10.845,.076,ribs,n=6)
    tower.vertical(.372*cos(a),.372*sin(a),10.272,10.812,.052,'bronze',n=4)
for mat,profile in [(leadlight,[(9.94,.383),(10.82,.381)]),
                    (ribs,[(9.963,.632),(10.046,.553)]),
                    (patina,[(10.724,.475),(10.814,.696),(10.958,.456),
                             (11.149,.294),(11.39,.182),(11.583,.082)]),
                    (gold,[(11.528,.071),(11.668,.183),(11.762,.181),(11.868,.052)])]:
    lathe(tower,0,0,profile,mat,8,pi/8)
for i in range(12):
    a = (i+.5)*tau/12
    path = [((r+.008)*cos(a),(r+.008)*sin(a),h) for h,r in dome_profile]
    for p,q in zip(path,path[1:]):
        tower.tube(p,q,.019,ribs,n=5)
tower.vertical(0,0,11.777,12.602,.035,leadlight,n=6)
tower.tube((-.251,0,12.34),(.251,0,12.34),.039,leadlight,n=6)
bell = place(tower,'Zvonik',bx,by)
for i in range(12*(len(dome_profile)-1)):
    bell.data.polygons[dome_start+i].use_smooth = True


group('13  •  Vitraji i portal')
def pointed(b, x, y, base, w, h, rise, m, *, trim=None):
    right = x+.5*w
    spring = base+h-rise
    edge = [(x-.5*w,base),(right,base)]
    edge.extend((x+u*w*.5,spring+rise*(1-.616*abs(u)-.384*u*u))
                for u in [(6-i)/6 for i in range(13)])
    b.add([(u,y,v) for u,v in edge],[tuple(range(len(edge)))],m)
    if trim:
        scale,tint = trim
        for p,q in zip(edge,edge[1:]+[edge[0]]):
            b.tube((p[0],y,p[1]),(q[0],y,q[1]),scale,tint,n=5)


def lancet(x,d,rot,w,h,bot):
    frame = city_parts()
    pointed(frame,0,-.019,bot,w,h,w*.625,leadlight,trim=(.076*w,rib))
    pointed(frame,0,-.024,bot+.049,w*.89,h-.089,w*.564,ocean)
    for i in [-1,1]:
        u = i*.208*w
        pointed(frame,u,-.033,bot+.08,.319*w,h-.53*w,.315*w,choice([ocean,ruby]),trim=(.029,'linen'))
        for t in range(5):
            z = bot+.174+t*(h-w*.868)*.234
            frame.block(u,-.049,z,.139*w,.042,.163,choice([amber,ocean,ruby,'curtain']))
            frame.block(u,-.067,z+.081,.324*w,.022,.019,leadlight)
    z = bot+h-.349*w
    frame.tube((0,-.024,z),(0,-.084,z),.139*w,amber,n=9)
    frame.block(0,-.074,bot-.05,w+.27,.244,.095,sandstone)
    place(frame,'Rozete i vitraji',x,d,0,rot)


for x in (-4.633,-2.364,2.364,4.633):
    lancet(x,-2.925,0,.966,2.571,.967)
for a in [0,-pi/5,-2*pi/5]:
    lancet(5.759+2.224*cos(a),2.224*sin(a),a+pi/2,.797,2.134,1.024)
for d in [-1.727,1.727]:
    lancet(-5.841,d,-pi/2,.753,2.273,1.26)
gable = city_parts()
for r,y,m in [(.629,-.19,rib),(.57,-.23,leadlight),(.49,-.241,ocean)]:
    gable.tube((0,.041,4.984),(0,y,4.984),r,m,n=16)
for i in range(12):
    u,v = cos(i*pi/6),sin(i*pi/6)
    gable.tube((.121*u,-.265,4.984+.121*v),(.555*u,-.265,4.984+.555*v),.027,sandstone,n=5)
    gable.tube((.308*u,-.246,4.984+.308*v),(.308*u,-.266,4.984+.308*v),
               .068,ruby if i%2 else amber,n=5)
gable.tube((0,-.183,4.984),(0,-.311,4.984),.137,amber,n=8)
place(gable,'Rozeta',-5.856,0,0,-pi/2)


def gate(name,x,d,rot,scale,apostles):
    b = city_parts()
    b.block(0,-.129,1.14,2.158,.36,2.197,brick)
    polygon(b,[(-1.079,2.195),(1.079,2.195),(0,3.637)],-.313,.339,sandstone)
    for u in [-1,1]:
        b.tube((u*1.183,-.317,2.137),(0,-.317,3.71),.094,rib,n=6)
        for i in range(5):
            xx = (.196+i*.19)*u
            b.vertical(xx,-.332,3.631-abs(xx)*1.302,3.832-abs(xx)*1.302,.065,sandstone,.022,5)
        b.block(.861*u,-.284,.99,.441,.48,1.729,rib)
        b.block(.861*u,-.284,.32,.486,.54,.33,sandstone)
    for k,m in enumerate([sandstone,step,rib,sandstone,brick,leadlight]):
        w = 2.026-.176*k
        y = -.398-.027*k
        pointed(b,0,y,.164,w,2.934-k*.174,w*.724,m,
                trim=(.053,sandstone if k%2==0 else plinth))
        for u in [-1,1]:
            xx = .5*w*u
            b.vertical(xx,y,.216,1.594,.043,sandstone,n=7)
            b.block(xx,y,1.472,.14,.19,.113,rib)
    arch(b,0,-.564,.179,.977,1.624,.531,'timber',12)
    for u in range(-4,5):
        b.block(u*.111,-.576,.837,.095,.062,1.207,'57392b')
        b.block(u*.111,-.589,1.436,.091,.081,.119,rib)
    for x0 in [-1,1]:
        for k in range(3):
            b.block(.247*x0,-.602,.469+.357*k,.384,.042,.053,leadlight)
        b.tube((.123*x0,-.543,.937),(.123*x0,-.651,.937),.043,gold,n=7)
    b.block(0,-.604,1.526,1.021,.049,.093,sandstone)
    b.vertical(0,-.628,.14,1.526,.043,leadlight,n=6)
    if apostles:
        for j in range(-7,8):
            if j in [-2,-1,1,2]:
                xx,z = .263*j,1.977
            elif j==0:
                xx,z = 0.,2.242
            elif abs(j)>=5:
                xx,z = (.796 if j>0 else -.796),.551+.389*(abs(j)-5)
            else:
                xx,z = (.23 if j>0 else -.23),1.586
            lathe(b,xx,-.659,[(z,.107),(z+.179,.063),(z+.241,.09),(z+.278,.053)],
                  choice([brick,step,rib]),7)
            b.vertical(xx,-.655,z+.274,z+.382,.072,sandstone,.051,7)
            b.block(xx,-.601,z,.225,.239,.039,plinth)
            b.vertical(xx,-.593,z+.386,z+.482,.128,rib,.044,6)
    obj = place(b,name,x,d,0,rot)
    obj.scale = (scale,scale,scale)


gate('Južni portal',0,-2.934,0,1.,True)
gate('Ulaz',-5.85,0,-pi/2,.932,False)
for x,d,height,radius in [(-4.604,-4.666,1.136,1.793),(.621,-4.193,1.611,1.493),
                          (4.737,-4.686,.868,1.864),(6.768,1.068,7.484,1.419),
                          (-6.613,-1.183,1.633,1.933),(-.891,-5.311,5.794,3.033)]:
    lamp('Zavjet',xyz(*square(x,d),height),radius*1.68,radius*.63,'ffdeb7',
         xyz(*square(x,-2.831),max(height+1.267,2.041)))


track_a = -.244
track_c,track_s = cos(track_a),sin(track_a)
incline = .417
run_length = 20.627
platform = .896,-19.856


def rail(x,d,z=0):
    return (platform[0]+x*track_c-d*track_s,platform[1]+x*track_s+d*track_c,d*incline+z)


group('14  •  Trg svetog Marka')
# Cut the lip of the promenade on the axis of the station entrance.
# A straight wall would bury the western rail and expose the eastern one.
edge = [(-63.823,-19.847),(-2.358,-19.847),rail(-2.737,0)[:2],
        rail(2.737,0)[:2],(4.139,-19.847),(63.823,-19.847)]
floor = city_parts()
def far_kerb(x):
    """Behind the houses on the north side of the square, where the paving ends."""
    return .243+(14.4+(x+.914)*sa)/ca
for (x,d),(xx,dd) in zip(edge,edge[1:]):
    floor.face([(x,d,0),(xx,dd,0),(xx,max(dd,far_kerb(xx)),0),(x,max(d,far_kerb(x)),0)],road)
floor.draw('Hand-laid limestone paving',0,0,0)


# The stone courses run in two directions. Keep the gutters and the
# pavement in a single chart so they stay sharp behind the little figures.
stonework = city_parts()
colours = ['e0cdc0','e3cbaf','c7b1a2','bdac9d','d7c6b1','cfbdab']
for j in range(62):
    y = -12.813+j*.389
    for k in range(39):
        x = (k-19)*.684+(j%2)*.342
        if abs(x)<5.75 and abs(y)<2.91:
            continue
        tone = choice(colours)
        if k%13==0 or j in [6,15,19,47] or k in [7,8,30,31]:
            tone = '958374' if (k+j)%3 else 'ab9888'
        stonework.add([(x,y,.007),(x+.673,y,.007),(x+.673,y+.379,.007),(x,y+.379,.007)],
                      [(0,1,2,3)],tone)
place(stonework,'Marble tiles • Gornji grad')

group('15  •  Sabor i Banski dvori')
palace = city_parts()
palace.block(0,0,2.831,18.214,5.926,5.662,ivory)
palace.block(0,-2.876,2.853,6.09,.847,5.706,'cream')
palace.block(0,.01,.232,18.39,6.054,.463,plinth)
for z,w,h,tint in [(1.863,.18,.164,step),(1.964,.039,.067,sandstone),
                    (3.761,.094,.097,sandstone),(5.479,.113,.197,step),
                    (5.601,.238,.117,sandstone),(5.715,.284,.102,ivory)]:
    palace.block(0,0,z,18.204+w,5.936+w,h,tint)
    palace.block(0,-3.22,z,6.171+w,.258+w,h,tint)
palace_roof = [(5.766,18.497,6.324),(7.681,13.116,.088)]
frieze(palace,0,0,palace_roof,'tile')
roof_trim(palace,palace_roof,1.68,'redtile')
polygon(palace,[(-3.23,5.764),(3.23,5.764),(0,6.683)],-3.552,1.84,sandstone)
for u in [-1,1]:
    palace.add([(0,-3.628,6.753),(u*3.253,-3.628,5.787),(u*3.253,-1.436,5.787),(0,-1.436,6.753)],
               [(0,1,2,3)] if u>0 else [(0,3,2,1)],'redtile')
polygon(palace,[(-2.517,5.859),(2.517,5.859),(0,6.587)],-3.589,.134,rib)
for u in [-1,1]:
    palace.tube((u*3.253,-3.628,5.731),(0,-3.628,6.74),.084,ivory,n=6)
    for k in range(2):
        x = u*(6.043+k*1.728)
        palace.block(x,.221,7.021,.396,.583,2.418,brick)
        palace.block(x,.221,8.192,.472,.659,.171,sandstone)
        for side in (-1,1):
            palace.vertical(x,.221+.139*side,8.25,8.407,.096,lead,n=6)
for k in range(-7,8):
    x = k*1.181
    center = abs(k)<3
    y = -3.302 if center else -2.973
    for z,h in [(1.041,1.238),(2.811,1.247),(4.64,1.156)]:
        if z<2:
            arch(palace,x,y-.019,.379,.679,1.17,.344,choice(panes))
            archivolt(palace,x,y-.081,1.205,.341,.337,.069,.099,sandstone,8)
        else:
            palace.block(x,y-.035,z,.578,.09,h,choice(panes))
        palace.block(x,y-.081,z-.126,.607,.053,.045,'linen')
        palace.block(x,y-.084,z,.039,.063,h-.123,'linen')
        for u in [-1,1]:
            palace.block(x+u*.342,y-.057,z,.073,.136,h+.067,sandstone)
        palace.block(x,y-.088,z-.5*h,.821,.195,.093,sandstone)
        if z>2:
            palace.block(x,y-.099,z+.5*h,.862,.208,.097,rib)
    if center:
        for u in ([1,-1] if k==-2 else [1]):
            xx = x+.59*u
            palace.vertical(xx,y-.218,2.051,5.467,.116,sandstone,.096,n=8)
            for z in (2.142,5.362):
                palace.block(xx,y-.218,z,.302,.33,.154,ivory)
for i in [-1,1]:
    for k in range(5):
        d = (k-2)*1.243
        for j in range(3):
            x = 9.116*i
            z = 1.066+j*1.781
            palace.block(x,d,z,.081,.584,1.148,choice(panes))
            palace.block(x+.057*i,d,z,.048,.039,1.12,'linen')
            palace.block(x+.056*i,d,z+.026,.049,.579,.033,'linen')
            palace.block(x+.067*i,d,z-.584,.134,.77,.083,sandstone)
for i in range(2):
    palace.block(0,-3.88,1.996+.411*i,5.872,.151,.076,plinth)
for k in range(-20,21):
    palace.vertical(.143*k,-3.872,2.002,2.407,.023,sandstone,n=5)
palace.block(0,-3.631,1.921,5.872,.871,.12,sandstone)
place(palace,'Hrvatski sabor',14.872,-.459,0,-pi/2)
flag = city_parts()
flag.vertical(10.48,-2.344,0,.224,.165,step,.13,n=8)
flag.vertical(10.48,-2.344,.184,6.231,.034,leadlight,.016,n=6)
flag.vertical(10.48,-2.344,6.223,6.309,.076,gold,.022,n=6)
place(flag,'Zastava')
cloth = city_parts()
for i in range(25):
    for j in range(15):
        points = []
        for u,v in ((i,j),(i+1,j),(i+1,j+1),(i,j+1)):
            x,y = u/25,v/15
            wave = sin(x*9+.73*y)
            points.append((-1.721*x,.137*x*wave,1.066*(-y+x*(.062*wave-.17))))
        m = ['ca2f28','fff9ee','154782'][j//5]
        if abs(i-12)<=2 and 5<=j<=9 and (j<9 or abs(i-12)<=1):
            m = 'ffefc7' if (i+j)%2==0 else 'da3023'
        elif abs(i-12)<=2 and j==4:
            m = '1d6691' if i%2 else '24376f'
        cloth.add(points,[(0,3,2,1)],m)
place(cloth,'Trobojnica',10.48,-2.344,6.126,.093)['breeze'] = 1.

# The low hem of houses along the west allows the towers to read from
# the street. Give the rear court a slightly lighter value and lower eaves.
city_house(*square(-14.417,-.194),0,16.116,6.122,3.674,'e9d5be','hip',turn+pi/2,
           floors=2,bays=12,roof_mat='redtile',roof_h=1.786,dormers=4,seed=46,detail=1,
           slate_dormers=True)
old_town = District('Opatička i Ćirilometodska',998,.044,spaced_dormers=True)
walls = ['cream','rose','efbf7a','fce8d2','sage','stone','f0b289','cea378','dfdac7']
roofs = ['redtile','tile','tile','redtile','tile','slate']
for k in range(-7,8):
    x = k*6.366-.318
    if k in [-2,2]:
        continue
    city_house(*square(x,11.411),0,6.107,4.224,uniform(3.242,4.581),choice(walls),
               'hip' if k%2 else 'gable',turn,floors=3,bays=5,roof_mat=choice(roofs),
               roof_h=1.37,dormers=3,detail=0 if abs(k)>3 else 1,seed=908+k,
               slate_dormers=True)
for u in [-1,1]:
    for j in range(5):
        x = u*(21.368+6.138*j)
        for k in range(4):
            y = -13.83+k*6.404
            a = turn-(pi/2*u if k>1 else 0)
            xx,dd = square(x,y)
            if dd<-17.33:
                continue
            if dd< -16.54:
                # Set back the far western corner above the retaining wall.
                xx,dd = square(x,y+.794)
            old_town.house(xx,dd,0,5.876,4.86,uniform(3.623,5.982),3,
                           choice(walls),choice(roofs),a,style='hip',rise=uniform(1.05,1.62),
                           bays=5,dormers=(k+j)%3==1,chimneys=2,
                           roof_detail=j<2,skylights=j<2 and k%2==0)
for k,y in [(-2,12.823),(2,12.926)]:
    old_town.house(*square(k*6.366-.318,y),0,6.073,5.124,3.888,3,choice(walls),choice(roofs),
                   turn,style='hip',rise=1.366,bays=5,chimneys=2,roof_detail=True)

group('16  •  Kaptol i Medvednica')
# Rows of equal houses used to fill this ground. Their draws still set out the streets in front.
orchards = 0
for j in range(3):
    for k in range(-13,14):
        x = k*4.826+(1 if j%2 else -1)*1.135
        d = 17.769+5.271*j+uniform(-.413,.49)
        if abs(x-8.741)<3.571 and abs(d-22.131)<4.1 or -(x+.914)*sa+(d-.243)*ca<16.35:
            continue
        uniform(2.398,5.441)
        if (k-2*j)%4==2:
            orchards += abs(x)<=39.1
        else:
            choice(walls),choice(roofs),uniform(-.069,.076),choice(['hip','gable']),uniform(.766,1.213)


def katedrala():
    """The cathedral from the south-west: two pierced steeples, the west front between them,
    and the long nave with its buttresses."""
    b = city_parts()
    for u in [-1,1]:
        x = .818*u
        b.block(x,0,3.16,1.146,1.267,6.281,'cream')
        for v in [-1,1]:
            b.block(x+.527*v,-.572,3.211,.24,.264,6.382,'joinery')
            b.vertical(x+.527*v,-.572,6.373,7.35,.174,'joinery',.026,n=5)
        for h in [2.737,4.52,6.1]:
            b.block(x,0,h,1.351,1.483,.107,'joinery')
            for j in [-1,1]:
                arch(b,x+j*.17,-.671,h-1.397,.213,1.216,.153,'smoke',5)
        for j in range(8):
            a = (j+.5)*pi/4
            b.vertical(x+.504*cos(a),.504*sin(a),6.23,7.34,.071,'joinery',n=5)
            b.tube((x+.532*cos(a),.532*sin(a),7.33),(x+.038*cos(a),.038*sin(a),9.964),
                   .039,'joinery',.012,n=4)
        b.vertical(x,0,6.236,7.35,.437,'slate',.399,n=8)
        b.vertical(x,0,7.289,9.918,.51,'stone',.043,n=8)
        b.vertical(x,0,9.867,10.309,.029,'bronze',n=4)
        b.tube((x-.128,0,10.147),(x+.128,0,10.147),.024,'bronze',n=4)
    # The west front: portal, rose window and a steep gable.
    b.block(0,-.12,2.2,.62,1.1,4.4,'cream')
    polygon(b,[(-.4,4.38),(.4,4.38),(0,5.75)],-.68,.3,'joinery')
    bd._pane(b,0,0,0,.69,0,.02,.46,1.12,'smoke',True)
    b.face([(.24*cos(i*pi/6),-.69,3.1+.24*sin(i*pi/6)) for i in range(12)],'smoke')
    b.block(0,4.35,1.88,2.5,7.7,3.76,'cream')
    frieze(b,0,4.35,[(3.72,2.62,7.8),(5.42,.07,7.8)],'7a6f68')
    for u in [-1,1]:
        b.block(1.66*u,4.25,1.16,.86,7.2,2.32,'cream')
        b.add([(2.13*u,.62,2.27),(2.13*u,7.9,2.27),(1.22*u,7.9,2.98),(1.22*u,.62,2.98)],
              [(0,1,2,3) if u>0 else (3,2,1,0)],'867a71')
        for i in range(7):
            y = 1.05+i*1.07
            b.block(2.15*u,y,1.32,.26,.2,2.64,'joinery')
            b.vertical(2.15*u,y,2.62,3.22,.1,'joinery',.02,n=4)
            if i<6:
                bd._pane(b,0,0,u*pi/2,2.095,u*(y+.535),.52,.36,1.36,'smoke',True)
                bd._pane(b,0,0,u*pi/2,1.256,u*(y+.535),3.02,.3,.6,'smoke',True)
    lathe(b,0,8.2,[(0,1.27),(3.7,1.27)],'cream',10)
    lathe(b,0,8.2,[(3.7,1.33),(5.3,.05)],'7a6f68',10)
    return b


def popov_toranj():
    """The priests' tower of 1247 with the dome of the observatory on its flat roof, and the
    convent of the Poor Clares beside it."""
    b = city_parts()
    pale = 'e9dcc3'
    b.block(0,0,2.55,1.9,1.9,5.1,pale)
    for i in (-1,1):
        for j in (-1,1):
            b.block(.93*i,.93*j,2.55,.2,.2,5.1,'stone')
    for k in range(4):
        for z,u,h in ((1.5,0.,.42),(3.,-.36,.42),(3.,.36,.42),(4.3,0.,.5)):
            bd._pane(b,0,0,k*pi/2,.956,u,z,.26,h,'smoke')
        b.block(*bd._turned(0,0,k*pi/2,0.,1.02),5.36,*((2.12,.07) if k%2==0 else (.07,2.12)),.34,'e8dcc4')
    b.block(0,0,5.12,2.14,2.14,.12,'stone')
    lathe(b,.14,.1,[(5.1,.66),(5.62,.66)],pale,16)
    lathe(b,.14,.1,[(5.6+.7*sin(a),.72*cos(a)) for a in (0.,.3,.6,.9,1.2,1.5)],'9db3b0',16)
    b.block(.14,-.36,5.98,.2,.62,.5,'cool')
    for x,w,l,h in ((-3.3,4.7,1.7,2.3),(2.6,3.2,1.5,2.)):
        b.block(x,.3,h/2,w,l,h,'f0d9ae')
        frieze(b,x,.3,[(h,w+.16,l+.2),(h+.78,w-1.1,.05)],'redtile')
        for i in range(round(w/.5)):
            for z in (.4,1.25):
                bd._pane(b,x,.3,0.,l/2+.01,((i+.5)/round(w/.5)-.5)*w,z,.2,.36,'cool',steps=2)
    return b


def mirogoj():
    """Bollé's entrance to the cemetery: the domed chapel between long arcades with a dome on every pavilion."""
    b = city_parts()
    wall,trim,patina = 'e6cf9f','f4ebd8','79ab95'
    for s in (-1,1):
        b.block(s*1.9,0,.24,2.7,.34,.48,wall)
        b.block(s*1.9,0,.5,2.76,.4,.05,trim)
        for i in range(10):
            bd._pane(b,0,0,0.,.175,s*(.68+i*.265),.02,.16,.36,'smoke')
        for x in (.98,1.66,2.34,3.05):
            b.block(s*x,-.02,.34,.26,.42,.68,trim)
            lathe(b,s*x,0,[(.68,.14),(.8,.14)],trim,8)
            bd._head(b,s*x,0,.8,.27,.36,'dome',patina,trim)
        lathe(b,s*.42,-.22,[(0,.12),(.92,.12)],trim,8)
        bd._head(b,s*.42,-.22,.92,.24,.36,'dome',patina,trim)
    b.block(0,0,.42,.92,.6,.84,wall)
    bd._pane(b,0,0,0.,.31,0.,0.,.26,.6,'smoke')
    lathe(b,0,.05,[(.82,.36),(1.2,.36),(1.2,.4),(1.25,.4)],trim,14)
    for k in range(8):
        bd._pane(b,0,.05,k*pi/4,.352,0.,.9,.11,.24,'cool')
    bd._head(b,0,.05,1.25,.72,.86,'dome',patina,trim)
    return b


# The Upper Town ends at the priests' tower. Beyond it the streets run down into the valley of
# Medveščak and up again between wooded spurs with villas, smaller row by row.
town = bd.City('Medveščak',1242,start=1.,near=17.,far=87.,level=.01,top=.418,turn=turn,shrink=.4,
               cell=(8.4,6.8),storey=.6,pitch=.46,street=.55,haze=(.03,.4),sky=.1,paint=62.)
hillock = 5.35,74.
for u,d,wide,h,deep in ((-15.5,50.,9.,1.9,13.),(-8.4,63.,5.4,1.1,11.),(14.2,51.,9.,1.8,12.),(*hillock,5.6,2.,7.),(21.,64.,8.,1.6,10.)):
    town.hill(u/sight.scale(d),d,wide,h,deep)


def raise_at(parts,name,u,d,a=0.,**look):
    return town.put(parts,u/sight.scale(d,town.base(d)),d,a,name=name,**look)


raise_at(katedrala(),'Kaptol • katedrala',7.55,43.5,-.62,scale=.745,flood=.32,haze=.13)
raise_at(popov_toranj(),'Popov toranj',-.15,31.5,turn,scale=.88,flood=.24,haze=.07)
raise_at(mirogoj(),'Mirogoj • arkade',*hillock,-.12,scale=.92,flood=.34,haze=.25)
raise_at(bd.church(1.9,1,wall='f4ead6',roof='b0523a',head='onion',cap='6f9d88',storeys=2),
         'Sveti Ksaver',1.32,64.,-.7,flood=.26,haze=.24)
raise_at(bd.church(2.1,1,wall='f4ead6',roof='a8463a',head='needle',cap='5d6f74',storeys=2),
         'Sveti Mirko u Šestinama',-10.7,66.,.6,flood=.26,haze=.25)
raise_at(bd.church(2.6,1,wall='ead9ba',roof='9c4a38',head='onion',cap='6f9d88',storeys=3),
         'Sveti Ivan u Novoj Vesi',12.6,45.,-.6,flood=.24,haze=.15)
draw = Random(1094)


def quarter(x,d):
    town.where = None       # A block behind the square keeps all of its houses.
    chance = draw.random()
    if d<34.:
        return 'old' if chance<.88 else 'park'
    if 58.<d<78. and abs(x*sight.scale(d)-hillock[0])<2.3:
        return 'field'      # Lawns below the arcades of Mirogoj.
    if town.ground(x,d)-town.base(d)>.6:
        return 'copse' if chance<.44 else 'field' if chance<.6 else 'villas'
    if d<48.:
        return 'old' if chance<.46 else 'quarter' if chance<.62 else 'villas' if chance<.9 else 'park'
    return 'villas' if chance<.42 else 'copse' if chance<.66 else 'field' if chance<.8 else 'old'


town.fill(kinds=quarter,walls=('f2ddb4','ecc793','e2a983','f3ead8','d9b9a0','dfd2b4'),
          roofs=('b9553a','a44a34','c4654a','8f4636'),trees=('4b6a38','5f7c40','3c5a32','74883f'),
          roof=('hip','gable','hip'),old=('hip','gable','gabled'),rise=.34,floors=(2,3,3),leafy=.62,
          lit=.34,lamps=3,paving='a8998a',lawn='6f8a4a',crops=('5f7b42','7d9550','6a8747'),
          where=lambda x,d: -(x+.914)*sa+(d-.243)*ca>14.6+4.4*town.size(d))
town.stats()

# Medvednica: the castle hill, the foothills of Šestine and Gračani, the long ridge of Sljeme with its
# spurs, and the paler eastern end of the mountain behind it.
woods = ('46614a','71854f')
bd.hills('Zelinska gora',[(-23,1.),(-8,1.),(6,1.3),(8.6,1.62),(11.,1.96),(13.4,2.12),(15.8,1.98),(18.6,1.66),(23,1.34)],
         109.,.42,haze=.6,sky=.2,woods=woods,seed=12,detail=.6)
main = bd.mountains('Medvednica',[(-23,1.42),(-19.4,1.72),(-16.4,1.92),(-14.,1.82),(-11.6,2.04),(-9.2,2.14),(-7.4,2.36),(-5.7,2.52),
                                  (-4.5,2.68),(-3.6,2.77),(-2.6,2.6),(-1.2,2.4),(.3,2.48),(1.9,2.3),(3.6,2.3),(5.3,2.06),
                                  (7.4,1.98),(9.4,1.66),(11.6,1.5),(14.6,1.16),(18.6,.86),(23,.6)],
                    97.,.42,haze=.4,sky=.1,rugged=.74,cover=woods,rock=('8b8f86','6f756c'),treeline=1.9,canopy=.035,
                    mist=.3,seed=1033,lights=(70,-14.,14.))
bd.hills('Šestinske gorice',[(-23,.62),(-17,.9),(-12.6,.62),(-6,.44),(-2.4,.74),(1.,.5),(4.4,.82),(8.,.92),(12.,.7),(17.,.94),(23,.6)],
         91.,.424,haze=.31,woods=('4f6c46','7f9354'),seed=31,detail=.8,lights=(110,-20.,20.))
spur = bd.hills('Mali Plazur',[(-23,.05),(-12.6,.3),(-10.8,.8),(-9.3,1.46),(-8.1,1.86),(-6.9,1.84),(-5.9,1.4),(-4.6,.8),(-3,.26),(-1.4,.02),(23,.0)],
                93.,.42,haze=.27,woods=('3b5839','62773f'),soft=False,rugged=.4,seed=593,detail=.8)


def medvedgrad():
    """The castle of 1254 in metres: the tall southern keep, the octagonal chapel and the palace between long walls."""
    b = city_parts()
    stone,shade = 'e6dcc4','cabd9f'
    lathe(b,0,0,[(-14,46),(-2,37),(1,35)],'8f8f78',14,stretch=.5)
    for x,y,w,l,h in ((-4,-12,62,3,9),(-4,12,62,3,10),(26,0,3,24,9),(-34,0,3,24,9)):
        b.block(x,y,h/2,w,l,h,stone)
        for i in range(12 if w>l else 0):
            b.block(x+(i-5.5)*w/12,y,h+1,2.6,3,2,stone)
    b.block(-26,-2,12,13,13,24,stone)
    for i in (-1,1):
        for j in (-1,1):
            b.block(-26+5*i,-2+5*j,25.4,3,3,3,stone)
    for z in (9,16):
        bd._pane(b,-26,-2,0.,6.6,0.,z,1.8,4.,'smoke')
    b.block(2,5,8,24,10,16,'efe5cd')
    frieze(b,2,5,[(16,26,12),(22,18,.4)],'a3543c')
    for i in range(5):
        bd._pane(b,2,5,0.,5.1,(i-2)*4.4,9.,1.8,3.6,'smoke')
    lathe(b,20,-3,[(0,6),(13,6)],stone,8)
    lathe(b,20,-3,[(13,6.8),(21,.3)],'8d8478',8)
    b.block(31,8,7,8,8,14,shade)
    return b


x,d,z = spur.crest(-7.5)
bd.put(medvedgrad(),'Medvedgrad',x,d-.7,z-.07,.08,haze=.22,flood=.55,paint=True,scale=.041)
x,d,z = main.crest(-3.6)
bd.put(bd.tv_tower(1.38,wide=2.1),'Sljeme • TV toranj',x,d-.1,z-.09,haze=.22,paint=True)


group('17  •  Strossmayerovo šetalište')
# Compress the alleys between the square and the overlook. Leave the
# slope open all the way down to Ilica beside the stone viaduct.
tower = city_parts()
tower.block(0,0,2.798,3.427,3.452,5.602,ivory)
tower.block(0,0,.464,3.583,3.593,.927,step)
for s in [.956,3.674,5.552]:
    tower.block(0,0,s,3.566,3.6,.143,sandstone)
frieze(tower,0,0,[(5.636,3.815,3.82),(7.229,.975,.887)],'redtile')
tower.block(0,0,7.419,1.073,1.121,.664,ivory)
tower.block(0,0,7.472,1.083,1.131,.345,'iron')
for u in (-1,1):
    for v in (-1,1):
        tower.block(.471*u,.48*v,7.491,.143,.147,.642,step)
frieze(tower,0,0,[(7.742,1.528,1.552),(8.433,.054,.064)],'zinc')
tower.vertical(0,0,8.332,8.949,.034,'iron',.017,n=6)
watch_x,watch_d,watch_a = -9.328,-16.666,.098
tower.draw('Kula Lotrščak',watch_x,watch_d,0,watch_a)
for i in range(4):
    b = city_parts()
    a = i*pi/2+watch_a
    if i==0:
        arch(b,0,-.13,.163,.641,1.114,.328,'timber')
        archivolt(b,0,-.163,.949,.334,.324,.083,.195,step)
        b.block(0,-.147,.644,.045,.047,.883,leadlight)
        b.block(-.139,-.177,.657,.063,.042,.056,gold)
        b.block(0,0,.112,1.223,.884,.224,plinth)
    for u in (-.863,0,.863):
        for z in (2.876,4.706):
            w = .353 if z>4 else .224
            arch(b,u,-.037,z-.41,w,.74,w*.5,choice(['cool','cool','honey']),5)
            b.block(u,-.084,z-.427,w+.154,.176,.077,step)
            b.block(u,-.041,z,.038,.049,.637,'timber')
        b.block(u,-.048,5.348,.224,.129,.263,rib)
    b.draw('Grič',watch_x+1.726*sin(a),watch_d-1.726*cos(a),0,a)

# Upper station above the promenade. The twin cars are fixed on their
# track, one just rising from the lower stop and its mate nearing Gradec.
group('18  •  Uspinjača')
masonry,seat,metal,blue = 'c79865','efede4','203842','005993'
surface('Tramvajska plava','258bdd',.314,.28,('065cae',(5.161,7.14,5.388),.016))
paint = 'Tramvajska plava'


ground = -9.001
gauge = .982
rail_top = .146
slope = hypot(1.,incline)
track_spacing = .903
wheel_radius = .121


def terminal(bottom=False):
    # The arch starts on the track datum at either end. Allow the car
    # roof, lights and ventilator to pass under the spring of the arch.
    stop = -run_length if bottom else 0
    x,d,_ = rail(0,stop+(-1.61 if bottom else 1.61))
    z = stop*incline
    base = ground-z if bottom else -.12
    b = city_parts()
    b.block(0,.042,(2.284+base)/2,5.212,2.941,2.284-base,'ochre')
    b.block(0,.042,(.298+base)/2,5.327,3.002,.298-base,rib)
    b.block(0,.052,2.287,5.433,3.041,.153,sandstone)
    courses = [(2.352,5.632,3.243),(3.16,3.833,.119)]
    frieze(b,0,0,courses,'slate')
    roof_trim(b,courses,.95,'zinc',metal=True)
    b.block(0,-1.147,(2.836+base)/2,3.936,.856,2.836-base,'cream')
    polygon(b,[(-2.179,2.779),(2.179,2.779),(0,3.458)],-1.681,1.289,'cream')
    for u in (-1,1):
        b.add([(0,-1.736,3.507),(2.219*u,-1.736,2.836),
               (2.219*u,-.331,2.836),(0,-.331,3.507)],
              [(0,1,2,3)] if u>0 else [(0,3,2,1)],'zinc')
        b.tube((2.219*u,-1.736,2.812),(0,-1.736,3.49),.064,ivory,n=6)
        b.block(2.286*u,-1.441,1.172,.319,.064,1.103,'honey')
        b.block(2.286*u,-1.492,1.172,.36,.067,.042,sandstone)
        b.block(2.286*u,-1.469,.591,.439,.18,.079,sandstone)
        b.block(1.861*u,-1.638,(2.795+base)/2,.247,.261,2.795-base,sandstone)
        axis = track_spacing*u
        arch(b,axis,-1.61,base,1.614,2.647-base,.365,leadlight)
        archivolt(b,axis,-1.716,2.282,.807,.365,.083,.161,step)
        for n in (-1,0,1):
            b.block(axis+n*.425,-1.633,2.413,.326,.043,.188,choice(['blue','honey','ochre']))
        b.block(axis,-1.663,2.289,1.59,.097,.053,masonry)
        b.block(axis,-1.641,.194,1.60,.075,.052,metal)
    b.block(0,-1.696,(2.613+base)/2,.178,.196,2.613-base,ivory)
    b.block(0,-1.722,2.776,3.672,.196,.101,sandstone)
    b.tube((0,-1.639,3.08),(0,-1.751,3.08),.245,rib,n=12)
    b.tube((0,-1.694,3.08),(0,-1.783,3.08),.193,'honey',n=12)
    for u in (-1,1):
        b.tube((0,-1.791,3.08),(.113*u,-1.791,3.15),.02,metal,n=4)
    if bottom:
        for i in range(-3,4):
            u = .687*i
            b.block(u,1.519,1.063,.412,.088,.922,choice(panes))
            b.block(u,1.578,1.047,.423,.038,.044,sandstone)
            b.block(u,1.571,1.047,.042,.036,.917,sandstone)
            b.block(u,1.564,.522,.567,.151,.082,sandstone)
            b.block(u,1.564,1.549,.586,.121,.076,rib)
        b.block(0,1.964,1.793,5.87,1.148,.119,'zinc')
        b.block(0,2.513,1.709,5.871,.041,.107,ivory)
        for u in (-2.678,2.678):
            b.vertical(u,2.434,base,1.745,.059,metal,n=7)
            b.tube((u,2.434,1.494),(u,1.777,1.827),.047,metal,n=6)
    b.draw('Donja postaja' if bottom else 'Gornja postaja',x,d,z,track_a+(pi if bottom else 0))
    lamp('Postaja',xyz(x,d-.768,z+1.15),.67,.36,'ffdd99')


terminal()
terminal(bottom=True)
track = city_parts()
box_faces = [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]


def beam(x,w,t0,t1,z0,z1,m):
    track.add([rail(u,t,z) for z in (z0,z1) for t in (t0,t1) for u in (x-w/2,x+w/2)],
              box_faces,m)


# The slab, ballast, sleepers, rails and cable all share the same grade.
beam(0,4.012,-run_length,0,-.386,-.16,step)
beam(0,3.367,-run_length,0,-.16,-.021,lead)
for u in (-1,1):
    x = u*track_spacing
    for p in (-gauge/2,gauge/2):
        beam(x+p,.067,-run_length,0,.063,rail_top,'zinc')
    track.tube(rail(x,0,.114),rail(x,-run_length,.114),.022,metal,n=6)
    for j in range(55):
        t = -run_length*(j+.5)/55
        beam(x,1.41,t-.074,t+.074,-.021,.063,'timber')
    beam(u*1.904,.143,-run_length,0,-.16,-.038,sandstone)
    for z in (.207,.416):
        track.tube(rail(u*1.904,0,z),rail(u*1.904,-run_length,z),.023,'iron',n=6)
    for j in range(34):
        t = -run_length*j/33
        track.tube(rail(u*1.904,t,-.053),rail(u*1.904,t,.416),.028,metal,n=6)
    for k in range(6):
        a,b = -run_length*(k+1)/6,-run_length*k/6
        points = [(a,ground),(b,ground),(b,b*incline-.169),(a,a*incline-.169)]
        track.add([rail(u*1.621,t,h-t*incline) for t,h in points],
                  [(0,1,2,3)] if u>0 else [(0,3,2,1)],masonry)
        # Masonry piers run normal to the rails. Their caps bear on
        # the underside of the deck and never break through the ballast.
        x,d,_ = rail(u*1.576,b)
        pier = city_parts()
        crown = b*incline-.274
        pier.block(0,0,(ground+crown)/2,.337,.359,crown-ground,plinth)
        pier.block(0,0,crown-.188,.463,.52,.222,sandstone)
        pier.draw('Stup vijadukta',x,d,0,track_a)
track.draw('Dva kolosijeka',0,0,0)

for u in (-1,1):
    b = city_parts()
    # A level floor over a wedge-shaped chassis. Offset each tyre
    # from the rail head along the normal to the running surface.
    for t in (-.983,.983):
        y = t-wheel_radius*incline/slope
        z = t*incline+rail_top+wheel_radius/slope
        b.tube((-.621,y,z),(.621,y,z),.046,metal,n=8)
        for side in (-1,1):
            x = side*gauge/2
            tyre = []
            for v in (x-.046,x+.046):
                for i in range(12):
                    a = tau*i/12
                    j,k = wheel_radius*sin(a)/slope,wheel_radius*cos(a)/slope
                    tyre.append((v,y+j+incline*k,z+incline*j-k))
            b.add(tyre,[(i,(i+1)%12,12+(i+1)%12,i+12) for i in range(12)]
                  + [tuple(reversed(range(12))),tuple(range(12,24))],metal)
            b.tube((x+.036*side,y,z),(x+.069*side,y,z),.079,'zinc',n=8)
            b.block(.596*side,y,z+.064,.089,.177,.216,blue)
    b.add([(x,t,1.012 if upper else .424+t*incline)
           for upper in (False,True) for t in (-1.326,1.326) for x in (-.637,.637)],box_faces,metal)
    # Crossmembers, louvres and the central inspection hatch below the cab.
    for z in (-.043,.692):
        b.block(0,-1.337,z,1.292,.063,.071,blue)
    for j in range(4):
        b.block(0,-1.346,.137+.094*j,.735,.056,.038,'zinc')
    for s in (-1,1):
        b.block(s*.512,-1.334,.328,.071,.071,.731,blue)
        b.tube((.642*s,-1.32,.424-1.32*incline),(.642*s,1.32,.424+1.32*incline),.029,blue,n=5)
        for y in (-1.288,-.454,.42):
            b.vertical(.642*s,y,.424+y*incline,.934,.029,blue,n=5)
        b.tube((.642*s,-1.288,.88),(.642*s,-.454,.424-.454*incline),.022,'zinc',n=5)
    b.block(0,0,1.032,1.427,3.023,.315,paint)
    b.block(0,0,1.203,1.41,3.018,.07,seat)
    b.block(0,0,1.595,1.332,2.917,.74,'cool')
    for i in range(7):
        for s in [-1,1]:
            b.block(.647*s,(i-3)*.479,1.589,.104,.071,.811,seat)
            if i==6:
                continue
            if i%3==0:
                b.block(.667*s,(i-2.5)*.479,1.604,.039,.378,.614,'honey')
    for s in [-1,1]:
        b.block(0,s*1.458,1.569,.063,.079,.745,seat)
        b.block(0,s*1.501,.912,1.432,.11,.123,metal)
        b.block(0,s*1.512,1.073,.76,.065,.135,blue)
        for v in [-1,1]:
            b.tube((v*.481,s*1.466,1.087),(v*.481,s*1.591,1.087),.087,'opal',n=8)
    b.block(0,0,1.991,1.48,3.128,.121,seat)
    b.block(0,0,2.073,1.259,2.973,.064,'blue')
    b.block(0,0,2.149,.686,1.089,.11,'zinc')
    b.draw('Uspinjača • kabina',*rail(u*track_spacing,-run_length*.5+4.714*u),track_a)


group('19  •  Donji grad')
low = city_parts()
low.add([(x,d,ground) for d in (-125.,-13.) for x in (-79.,79.)],[(0,1,3,2)],road)
low.draw('Compacted gravel',0,0,0)
wall = city_parts()
for (x,d),(xx,dd) in zip(edge,edge[1:]):
    for z,bottom,lip,m in [(-.175,ground,0,plinth),(-.012,-.214,.038,sandstone),
                            (-.583,-.679,.016,step)]:
        wall.add([(u,v+y,h) for h in (bottom,z) for y in (-lip,2.236)
                  for u,v in ((x,d),(xx,dd))],box_faces,m)
for k in range(-18,19):
    if abs(k)<2:
        continue
    x = k*2.863
    wall.block(x,-19.952,(ground-.015)/2,.432,.373,-ground-.015,step)
    wall.block(x,-19.851,-.74,.456,.432,.102,lead)
    wall.block(x,-19.817,-.27,.561,.369,.303,sandstone)
wall.draw('Bedem',0,0,0)

# The two flights meet all six paths at the same levels on the hill.
terrace_depth = 3.387
stairs = {-1:-8.338,1:7.083}


def terrace(j):
    t = -(j+.5)*terrace_depth
    return t,max(ground+.27,t*incline-1.768)


surface('Gradski park','859645',.684,texture=('48531f',(2.972,3.463,1.674),.025))
for u in [-1,1]:
    city_rail(.89+3.337*u,-19.723,.89+28.75*u,-19.723,0,.484)
    for j in range(6):
        t,h = terrace(j)
        ramp = city_parts()
        ramp.block(u*18,0,(ground+h)*.5,31.427,3.39,h-ground,step)
        ramp.block(u*18,0,h-.109,31.514,3.403,.247,'Gradski park')
        ramp.block(u*18,.171,h+.008,31.514,.693,.028,'bf9a74')
        ramp.block(u*18,-1.691,h-.118,31.514,.143,.144,rib)
        ramp.block(u*2.417,0,h-.064,.38,3.361,.215,rib)
        ramp.draw('Perivoj',*rail(0,t,-t*incline),track_a)
        for l in range(7):
            a = uniform(4.086,5.998)+l*4.093
            y = t+choice([-1,1])*uniform(.624,1.272)
            x,d,_ = rail(u*a,y)
            if d>-19.411 or abs(x)>34 or 10.7<a<19.1:
                continue
            height,spread = uniform(2.461,4.628),uniform(.841,1.132)
            if d< -44.19 or d> -20.21 or abs(u*a-stairs[u])<1.09:
                continue
            city_tree(x,d,h+.0145,height,spread)
        if j:
            x,d,_ = rail(u*2.737,t)
            city_lamp(x,d,h+.022,1.533,power=.259)
    # Face the gables along the grade. Set the plinth just above the
    # highest terrace under each house so the path clears the sills.
    for j in range(8):
        x,d,_ = rail(u*15.023,-2.997-4.781*j,0)
        if d>-23. or d<-40.972:
            continue
        uphill = 2.997+4.781*j-2.208
        row = int(uphill/terrace_depth)
        h = terrace(row)[1]+.093 if row<6 else ground+.093
        base = city_parts()
        base.block(0,0,(h+ground)*.5-.01,4.416,6.502,h-ground-.02,rib)      # ends inside the coping
        base.block(0,0,h-.038,4.503,6.564,.076,sandstone)
        bearing = track_a+pi/2
        base.draw('Temelji',x,d,0,bearing)
        height = uniform(4.654,6.473)
        old_town.house(x,d,h,4.375,6.361,height,4,
                       choice(walls),choice(roofs),bearing,style='hip' if j%2 else 'gable',
                       rise=1.514,bays=4,dormers=j%2==0,chimneys=2,roof_detail=True,skylights=j%2==1)
        trim = city_parts()
        storey = height/4
        for bay in range(6):
            v = (bay-2.5)*6.361/6
            width = min(.46*6.361/6,.45*storey)
            for floor_no in range(4):
                sill = (floor_no+.22)*storey
                trim.block(-2.218,v,sill+.275*storey,.037,.032,.563*storey,'joinery')
                trim.block(-2.218,v,sill+.34*storey,.037,width,.032,'joinery')
                trim.block(-2.236,v,sill-.026,.142,width+.143,.062,sandstone)
        trim.draw('Doprozornici',x,d,h,bearing)
lowtown = District('Ilica',368,0.)
for j in range(5):
    for k in range(-6,7):
        x = 6.783*k-3.737
        if k==0 and j<4:
            continue
        # Step the eastern end of the street along the foot of the park.
        d = -47.921-7.624*j+track_s/track_c*max(0,x-12.6)
        if j>=3 and abs(k)>=4:
            continue
        lowtown.house(x,d,ground,6.546,5.934,uniform(2.77,5.28),4,
                      choice(walls),choice(roofs),-.013,style='hip',
                      rise=uniform(1.447,2.144),bays=7,dormers=k%3==1,chimneys=2,roof_detail=j<2)
for u in [-1,1]:
    for j in range(4):
        city_tree(-3.693+2.742*u,-47.24-6.877*j,ground,uniform(2.042,3.622),.984,True)
        city_lamp(-3.694+2.379*u,-50.74-6.877*j,ground,1.477,power=.48)

group('20  •  Ispred katedrale')
# Preserve a generous clear stone apron in front of the church. Groups of
# three and a few lanterns give the empty ground a sense of scale.
for u in [-1,1]:
    for j in range(5):
        y = -10.909+j*4.348
        city_lamp(*square(8.932*u,y),0,1.576,rot=turn,power=.681)
    for j in range(4):
        x = (4.883+j*4.106)*u if u>0 else -(4.351+j*3.727)
        city_lamp(x,-18.713,0,1.829,power=.714)
for x,y,h in [(-8.073,6.829,3.794),(-9.314,3.994,3.318),(-9.533,-6.372,3.279),
              (-8.537,-8.937,3.739),(9.812,6.375,4.16),(9.714,3.487,3.081),
              (8.193,-9.673,2.308),(13.014,-11.259,3.601)]:
    city_tree(*square(x,y),0,h,.777,True)
grove = Plots()
for j in range(24):
    x = (-1 if j%2 else 1)*uniform(12.33,34.73)
    d = uniform(-18.315,-16.783)
    if not 18.5<abs(x)<25. and d>-17.27:
        continue
    h,r = uniform(2.296,4.88),uniform(.825,1.314)
    if x< -23:
        d = min(d,-18.337)
    if grove.reserve(x,d,1.449,1.449):
        city_tree(x,d,0,h,r)
promenade = Plots()
promenade.reserve(*rail(0,1.61)[:2],6.19,3.932,track_a,fixed=True)
benches = [(-5.788,-13.158),(-2.934,-16.797),(5.397,-17.208),(7.521,-13.971)]
for x,d in benches:
    promenade.reserve(x,d+.362,2.12,1.48,-.128,fixed=True)
for x in (-4.432,4.432,8.864):
    d = -14.224+uniform(-.68,.612)
    city_tree(x,d,0,uniform(2.137,3.561),uniform(.731,.986),True)
    promenade.reserve(x,d,1.55,1.55,fixed=True)
for _ in range(9*orchards):
    uniform(0.,1.)
walk = []
for x,d in [(-1.944,-4.473),(-2.832,-4.269),(.89,-4.166),(3.134,-5.273),
            (5.428,-4.636),(7.312,-6.612),(9.815,-3.373),(-7.716,-2.013),
            (-3.846,-7.826),(.726,-9.337),(-3.526,-10.742),(1.95,-11.592),
            (-6.743,-8.502),(-7.727,1.924),(-5.867,4.171)]:
    walk.append((*square(x,d),.007,summer.randint(1,3)))
for j in range(19):
    x = uniform(-7.828,10.22)
    d = uniform(-16.32,-14.638)
    if x<-7.139:
        continue
    count = summer.randint(1,3)
    if promenade.reserve(x,d,.759,.759):
        walk.append((x,d,0,count))
strollers('Šetači',8638,walk,['364a6b','905956','f0b14d','cbc3a4','bc6044','5b9296'],.584)


# The path beside the line crosses alternating terraces of hydrangeas
# and hedges. Dense leaf detail lives in the planting pass.
group('21  •  Perivoj i kavane')
for side in [-1,1]:
    for j in range(6):
        t,z = terrace(j)
        for k in range(8):
            offset = 3.233+k*1.273
            if (side>0 and k==3) or (side<0 and k==4):
                continue
            u,v,_ = rail(offset*side,t-1.024)
            if v>-20.182:
                continue
            radius = uniform(.348,.784)
            for i in range(14):
                x = u+uniform(-.641,.584)
                d = v+uniform(-.29,.301)
                root = xyz(x,d,z+.016)
                for l in range(16):
                    a = uniform(.011,6.283)
                    s = radius*uniform(.667,1.263)
                    point = root+xyz(s*.52*cos(a),s*.52*sin(a),s*uniform(.072,.822))
                    leaves.leaf(root,point,.122,a+1.571,choice([0,0,1,2,4]),.157)
            if k%3==0 and j%2==1:
                a,b,_ = rail((offset+(.348 if k==0 else .019))*side,t+.171)
                city_planter(a,b,z+.022,.911,.493,.273,rot=track_a)
        if j<5:
            _,next_z = terrace(j+1)
            steps = city_parts()
            x = stairs[side]
            depth = terrace_depth/2
            steps.block(x,-depth/2,z+.006,1.438,depth,.052,sandstone)
            n = max(6,round((z-next_z)/.121))
            stride = (depth-.171)/n
            for i in range(n):
                h = z+.032-(z-next_z+.01)*i/n
                y = -depth-(i+.5)*stride
                steps.block(x,y,(h+next_z)*.5,1.382,stride,h-next_z-.026,step)
                steps.block(x,y,h-.018,1.438,stride+.014,.036,sandstone)
            for a in (-.641,.641):
                end = -terrace_depth+.171
                for i in (0,n//2,n):
                    h = z+.032-(z-next_z+.01)*i/n
                    steps.vertical(x+a,-depth-i*stride,h-.046,h+.366,.021,metal,n=5)
                steps.tube((x+a,-depth,z+.398),(x+a,end,next_z+.388),.025,metal,n=5)
            steps.draw('Štross • stube',*rail(0,t,-t*incline),track_a)

# Café tables shaded by pale canvas at the edge of the promenade.
for u in [-1,1]:
    for k in range(2 if u<0 else 3):
        x = 11.221+k*2.862 if u>0 else -12.281-k*2.262
        d = -12.708 if u>0 else -14.121
        table = city_parts()
        table.vertical(0,0,0,1.343,.032,'timber',n=6)
        table.vertical(0,0,1.289,1.36,.063,gold,.038,n=8)
        table.vertical(0,0,.291,.373,.467,'linen',n=10)
        for j in range(4):
            a = j*pi/2
            table.block(.627*cos(a),.627*sin(a),.162,.257,.257,.324,'timber')
            table.block(.627*cos(a),.627*sin(a),.316,.267,.267,.057,'linen')
        for j in range(12):
            tint = 'fdf2d9' if j%2 else ('d47955' if k==2 else 'c5b495')
            a,c = j*pi/6,(j+1)*pi/6
            r = 1.087
            table.tube((0,0,1.273),(r*cos(a),r*sin(a),1.),.014,'timber',n=5)
            table.add([(0,0,1.304),(r*cos(a),r*sin(a),1.018),
                       (r*cos(c),r*sin(c),1.018),(r*cos(a),r*sin(a),.939),
                       (r*cos(c),r*sin(c),.939)],[(0,1,2),(1,3,4,2)],tint)
        table.draw('Kavana',x,d,0,turn-.13)
        lamp('Kavana',xyz(x,d,.883),.112,.341,'ffbf75')
for x,d in benches:
    bench = city_parts()
    for u in (-1,1):
        bench.block(.637*u,0,.136,.076,.474,.272,metal)
        bench.block(.637*u,.18,.317,.076,.066,.498,metal)
    for k in range(3):
        bench.block(0,.128*(k-1),.276,1.61,.111,.052,'timber')
        bench.block(0,.193,.362+.093*k,1.61,.046,.084,'timber')
    bench.draw('Klupa',x,d,0,-.128)
    city_planter(x+.134,d+.731,0,1.157,.431,.266,rot=-.128)
for x,d in [(-10.544,-6.973),(-10.386,2.419),(8.403,5.713),(9.61,-1.683)]:
    city_planter(*square(x,d),0,1.463,.58,.301,rot=turn+pi/2)
for x,d,h,r in [(-8.261,-18.181,2.084,1.35),(-9.641,-18.611,4.613,1.52),
                (6.643,18.263,5.341,1.187),(9.656,20.753,6.376,1.266),
                (10.529,2.317,3.153,1.328),(5.337,-3.618,1.017,1.091)]:
    lamp('Grad',xyz(x,d,h),1.483*r,r*.376,'ffda94',
         xyz(x,d+1.232,h+.462))


# Small directed pools isolate the tilework and bell from the cool nave.
for x,d,z,power,size,xx,dd,zz in [
        (-2.978,-6.158,7.462,29.31,3.432,-2.884,-1.717,6.39),
        (2.849,-6.161,7.371,29.481,3.398,2.693,-1.64,6.353),
        (4.592,-.771,9.862,9.185,1.719,5.817,2.044,8.771),
        (.187,-5.376,1.363,5.621,1.642,0,-3.009,1.856),
        (-5.844,-5.307,1.569,4.932,1.392,-5.473,-3.051,3.597)]:
    lamp('Šareni krov', xyz(*square(x,d),z), power, size, 'ffdaad', xyz(*square(xx,dd),zz))
for u in [-1,1]:
    lamp('Kabina',xyz(*rail(1.814*u,-run_length*.5+4.714*u-1.923,2.121)),1.623,.927,
         'ffce8b',xyz(*rail(.903*u,-run_length*.5+4.714*u,1.334)))

