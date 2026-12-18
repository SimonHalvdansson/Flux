"""Zagreb • St Mark's Square and a compressed descent from Gradec.

The coloured roof is laid out tile by tile. The two heraldic designs are
drawn at roof scale so the front, the gable and the tower move separately
as the camera passes across them.
"""
from math import radians, tau
from random import Random

from city_districts import District, ridge
from civic import arch, archivolt, frieze, lathe, polygon, strollers
from hillside import aim_camera

pitch, distance, target = 15.731, 229.841, 5.108
aim_camera(xyz(0, -distance*cos(radians(pitch)), target+distance*sin(radians(pitch))),
           pitch, 350.)
sc['orbit_target'] = tuple(xyz(0., 0., target))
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
ivory,sandstone,rib = 'Vapno','Bijeli kamen','Rebra'
brick,step,lead,road,plinth = 'Gornji grad','Grič','Lokva','Granit','Kamen'
patina,ribs,gold = 'Patina • Gradec','Bakreni šav','Pozlata'
ocean,ruby,amber = 'Vitraj • azur','Vitraj • rumen','Vitraj • med'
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

# Local x runs from the gable to the east end of the nave. Lay 120
# courses across the street façade, with a lip shadow between rows.
tiles = city_parts()
for side in [-1,1]:
    tiles.add([(x,y*side,z) for x,y,z in [(6.,0,peak),(-6.,0,peak),(-6.,3.21,eaves),(6.,3.21,eaves)]],
              [(0,1,2,3)] if side<0 else [(3,2,1,0)],lead if side<0 else 'tile')
for j in range(44):
    v = j/44
    d = (j+1.054)/44
    for i in range(120):
        x,r = i*.1-6,i*.1-5.902
        z = peak+(eaves-peak)*v+.037
        bottom = peak+(eaves-peak)*d+.063
        tiles.add([(x,-3.21*v,z),(x,-3.21*d,bottom),(r,-3.21*d,bottom),(r,-3.21*v,z)],
                  [(0,1,2,3)],glazes[emblem(i,j)])
for i in range(55):
    x = (i-27.5)*.219
    tiles.tube((x,0,peak+.047),(x+.221,0,peak+.047),.079,glazes[choice([red,ochre])],.061,7)
for s in [-1,1]:
    tiles.tube((-6.075,3.211*s,eaves),(6.041,3.211*s,eaves),.081,lead,n=7)
place(tiles,'Grbovi • višebojni crijep')


# Low polygonal eastern apse. A cut through the east wall of the nave
# disappears behind the tower, leaving three lit chapel panes visible.
apse = city_parts()
lathe(apse,0,0,[(.07,2.49),(.47,2.49),(.641,2.328)],plinth,10,pi/10)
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
place(tower,'Zvonik',bx,by)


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
group('14  •  Trg svetog Marka')
floor = city_parts()
floor.add([(x,d,0) for d in (-19.847,29.177) for x in (-63.823,63.823)],[(0,1,3,2)],road)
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
frieze(palace,0,0,[(5.766,18.497,6.324),(7.681,13.116,.088)],'tile')
polygon(palace,[(-3.23,5.764),(3.23,5.764),(0,6.683)],-3.552,1.84,sandstone)
for u in [-1,1]:
    palace.add([(0,-3.628,6.753),(u*3.253,-3.628,5.787),(u*3.253,-1.436,5.787),(0,-1.436,6.753)],
               [(0,1,2,3)] if u>0 else [(0,3,2,1)],'redtile')
polygon(palace,[(-2.517,5.859),(2.517,5.859),(0,6.587)],-3.589,.134,rib)
for u in [-1,1]:
    palace.tube((u*3.253,-3.628,5.731),(0,-3.628,6.74),.084,ivory,n=6)
    for k in range(2):
        palace.block(u*(6.043+k*1.728),.221,7.626,.396,.583,1.219,brick)
        palace.block(u*(6.043+k*1.728),.221,8.192,.472,.659,.171,sandstone)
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
flag.vertical(10.81,-2.344,.188,6.231,.034,leadlight,.016,n=6)
flag.vertical(10.81,-2.344,6.223,6.309,.076,gold,.022,n=6)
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
place(cloth,'Trobojnica',10.81,-2.344,6.126,.093)['breeze'] = 1.

# The low hem of houses along the west allows the towers to read from
# the street. Give the rear court a slightly lighter value and lower eaves.
city_house(*square(-14.417,-.194),.011,16.116,6.122,3.674,'e9d5be','hip',turn+pi/2,
           floors=2,bays=12,roof_mat='redtile',roof_h=1.786,dormers=4,seed=46,detail=1)
old_town = District('Opatička i Ćirilometodska',998,.044)
walls = ['cream','rose','efbf7a','fce8d2','sage','stone','f0b289','cea378','dfdac7']
roofs = ['redtile','tile','tile','b55031','a35035','97827a']
for k in range(-7,8):
    x = k*6.366-.318
    if k in [-2,2]:
        continue
    city_house(*square(x,11.411),0,6.306,4.224,uniform(3.242,4.581),choice(walls),
               'hip' if k%2 else 'gable',turn,floors=3,bays=5,roof_mat=choice(roofs),
               roof_h=1.37,dormers=3,detail=0 if abs(k)>3 else 1,seed=908+k)
for u in [-1,1]:
    for j in range(5):
        x = u*(20.816+6.138*j)
        for k in range(4):
            y = -13.83+k*6.404
            a = turn-(pi/2*u if k>1 else 0)
            xx,dd = square(x,y)
            if dd<-17.33:
                continue
            old_town.house(xx,dd,0,6.05,4.86,uniform(3.623,5.982),3,
                           choice(walls),choice(roofs),a,style='hip',rise=uniform(1.05,1.62),
                           bays=5,dormers=(k+j)%3==1,chimneys=2)
for x,y in [(-13.94,-12.76),(14.71,-12.81),(-14.231,12.823),(14.281,12.926)]:
    if y<0:
        continue
    old_town.house(*square(x,y),0,6.227,5.124,3.888,3,choice(walls),choice(roofs),
                   turn,style='hip',rise=1.366,bays=5,chimneys=2)

group('16  •  Kaptol')
# Pairs of lacy pierced stone steeples identify the lower hill of Kaptol.
# Cluster the surrounding roofs at the nave so the far block has real depth.
kaptol = District('Kaptol • katedrala',68,.238)
cathedral = city_parts()
for u in [-1,1]:
    x = .818*u
    cathedral.block(x,0,3.16,1.146,1.267,6.281,'cream')
    for v in [-1,1]:
        cathedral.block(x+.527*v,-.572,3.211,.24,.264,6.382,'joinery')
        cathedral.vertical(x+.527*v,-.572,6.373,7.35,.174,'joinery',.026,n=5)
    for h in [2.737,4.52,6.1]:
        cathedral.block(x,0,h,1.351,1.483,.107,'joinery')
        for j in [-1,1]:
            arch(cathedral,x+j*.17,-.671,h-1.397,.213,1.216,.153,'smoke',5)
    for j in range(8):
        a = (j+.5)*pi/4
        cathedral.vertical(x+.504*cos(a),.504*sin(a),6.23,7.34,.071,'joinery',n=5)
        cathedral.tube((x+.532*cos(a),.532*sin(a),7.33),(x+.038*cos(a),.038*sin(a),9.964),
                       .039,'joinery',.012,n=4)
    cathedral.vertical(x,0,6.236,7.35,.437,'slate',.399,n=8)
    cathedral.vertical(x,0,7.289,9.918,.51,'stone',.043,n=8)
    cathedral.vertical(x,0,9.867,10.309,.029,'bronze',n=4)
    cathedral.tube((x-.128,0,10.147),(x+.128,0,10.147),.024,'bronze',n=4)
cathedral.block(0,1.986,1.751,3.436,4.131,3.522,'joinery')
frieze(cathedral,0,1.986,[(3.452,3.512,4.357),(5.568,.074,4.357)],'zinc')
kaptol.finish(cathedral,8.765,20.931,-1.151,-.416)
back = District('Valley • Grič',74,.179)
orchards = []
for j in range(3):
    for k in range(-13,14):
        x = k*4.826+(1 if j%2 else -1)*1.135
        d = 17.769+5.271*j+uniform(-.413,.49)
        if abs(x-8.741)<3.571 and abs(d-22.131)<4.1 or -(x+.914)*sa+(d-.243)*ca<16.35:
            continue
        h = uniform(2.398,5.441)-.82*j+.65*sin(x*.432)
        if (k-2*j)%4==2:
            orchards.append((x,d))
        else:
            back.house(x,d,-1.673,4.49,4.482,h+1.673,4,choice(walls),choice(roofs),uniform(-.069,.076),
                       style=choice(['hip','gable']),rise=uniform(.766,1.213),bays=4,chimneys=1)
for j,(d,z,haze) in enumerate([(33.277,2.363,.358),(41.06,.894,.493),(49.637,-.581,.632)]):
    top = ridge('Valley • Sljeme '+str(j),51+25*j,d,z,.877+j*.564,haze,
                ['51603d','3d6543','a1954a','829149','657e48','465f44'],trees=146)
    if j==2:
        antenna = city_parts()
        x = -9.971
        mast = District('Valley • Sljeme TV',60,.714)
        antenna.vertical(0,0,0.,1.664,.083,'joinery',.042,n=7)
        antenna.vertical(0,0,1.623,2.566,.046,'linen',.014,n=5)
        antenna.vertical(0,0,1.261,1.483,.247,'zinc',.191,n=9)
        mast.finish(antenna,x,d,top(x,d)-.11)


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
track_a = -.244
track_c,track_s = cos(track_a),sin(track_a)
incline = .417
run_length = 20.627
platform = .896,-19.856


def rail(x,d,z=0):
    return (platform[0]+x*track_c-d*track_s,platform[1]+x*track_s+d*track_c,d*incline+z)


masonry,seat,metal,blue = 'c79865','efede4','203842','005993'
surface('Tramvajska plava','258bdd',.314,.28,('065cae',(5.161,7.14,5.388),.016))
paint = 'Tramvajska plava'


def terminal(x,d,z,bottom=False):
    b = city_parts()
    b.block(0,.042,.831,5.212,2.941,1.646,'ochre')
    b.block(0,.042,.161,5.327,3.002,.33,rib)
    b.block(0,.052,1.664,5.433,3.041,.153,sandstone)
    frieze(b,0,0,[(1.743,5.632,3.243),(2.551,3.833,.119)],'slate')
    b.block(0,-1.147,1.163,3.936,.856,2.323,'cream')
    polygon(b,[(-2.179,2.265),(2.179,2.265),(0,2.944)],-1.681,1.289,'cream')
    for u in [-1,1]:
        b.add([(0,-1.736,2.993),(2.219*u,-1.736,2.322),
               (2.219*u,-.331,2.322),(0,-.331,2.993)],
              [(0,1,2,3)] if u>0 else [(0,3,2,1)],'zinc')
        b.tube((2.219*u,-1.736,2.298),(0,-1.736,2.976),.064,ivory,n=6)
        b.block(2.286*u,-1.482,.94,.319,.064,.832,'honey')
        b.block(1.861*u,-1.638,1.146,.247,.261,2.245,sandstone)
        arch(b,.903*u,-1.61,.011,1.476,1.964,.426,leadlight)
        archivolt(b,.903*u,-1.716,1.549,.736,.426,.083,.161,step)
        for n in (0,1,2):
            b.block((.903*u)+(n-1)*.41,-1.633,1.671,.317,.028,.217,choice(['blue','honey','ochre']))
        b.block(.903*u,-1.663,1.489,1.453,.087,.064,masonry)
    b.block(0,-1.696,1.036,.178,.196,2.076,ivory)
    b.block(0,-1.722,2.207,3.672,.196,.129,sandstone)
    b.tube((0,-1.639,2.566),(0,-1.751,2.566),.245,rib,n=12)
    b.tube((0,-1.694,2.566),(0,-1.783,2.566),.193,'honey',n=12)
    for u in [-1,1]:
        b.tube((0,-1.791,2.566),(.113*u,-1.791,2.636),.02,metal,n=4)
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
            b.vertical(u,2.434,-.14,1.745,.059,metal,n=7)
            b.tube((u,2.434,1.494),(u,1.777,1.827),.047,metal,n=6)
    b.draw('Donja postaja' if bottom else 'Gornja postaja',x,d,z,track_a+(pi if bottom else 0))
    lamp('Postaja',xyz(x,d-.768,z+1.15),.67,.36,'ffdd99')


terminal(*rail(0,1.59,-.106-incline*1.59))
terminal(*rail(0,-run_length-1.51,1.51*incline-.223),bottom=True)
track = city_parts()
ground = -9.001
for u in [-1,1]:
    x = u*.903
    for p in (-.491,.491):
        track.tube(rail(x+p,0,.108),rail(x+p,-run_length,.108),.042,'zinc',n=6)
    track.tube(rail(x,0,.114),rail(x,-run_length,.114),.025,metal,n=5)
    for j in range(55):
        top = -run_length*j/54
        track.tube(rail(x-.731,top),rail(x+.731,top),.076,'timber',n=5)
    track.tube(rail(u*1.916,0,.367),rail(u*1.916,-run_length,.367),.037,'iron',n=6)
    for j in range(34):
        top = -run_length*j/33
        track.tube(rail(u*1.916,top),rail(u*1.916,top,.367),.032,metal,n=5)
for k in range(6):
    a = -run_length*(k+1)/6
    b = -run_length*k/6
    for u in [-1,1]:
        points = [(a,ground),(b,ground),(b,b*incline-.17),(a,a*incline-.17)]
        x = u*1.621
        track.add([rail(x,d,h-d*incline) for d,h in points],
                  [(0,1,2,3)] if u>0 else [(0,3,2,1)],masonry)
    for z,w,thick,m in [(-.183,2.006,.253,step),(-.048,1.673,.113,lead)]:
        track.add([rail(x,t,z+v) for v in (-thick,0) for t in (a,b) for x in (-w,w)],
                  [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m)
    for u in [-1,1]:
        x,d,_ = rail(u*1.576,b)
        track.block(x,d,(ground+b*incline)*.5,.46,.463,b*incline-ground,plinth)
track.draw('Dva kolosijeka',0,0,0)
for u in [-1,1]:
    b = city_parts()
    for s in [-1,1]:
        x = s*.639
        b.add([(x,-1.393,-.411),(x,1.394,.759),(x,1.394,.911),(x,-1.393,.911)],
              [(0,1,2,3)] if s>0 else [(0,3,2,1)],metal)
    b.block(0,0,.965,1.427,3.023,.453,paint)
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
        b.block(0,s*1.501,.896,1.432,.11,.123,metal)
        b.block(0,s*1.512,1.073,.76,.065,.135,blue)
        for v in [-1,1]:
            b.tube((v*.481,s*1.466,1.087),(v*.481,s*1.591,1.087),.087,'opal',n=8)
    b.block(0,0,1.991,1.48,3.128,.121,seat)
    b.block(0,0,2.073,1.259,2.973,.064,'blue')
    b.block(0,0,2.149,.686,1.089,.11,'zinc')
    b.draw('Uspinjača • kabina',*rail(u*.903,-run_length*.5+4.714*u),track_a)


group('19  •  Donji grad')
low = city_parts()
low.add([(x,d,ground) for d in (-125.,-13.) for x in (-79.,79.)],[(0,1,3,2)],road)
low.draw('Compacted gravel',0,0,0)
wall = city_parts()
wall.block(0,-18.73,ground*.5-.038,131.,2.236,-ground-.064,plinth)
wall.block(0,-19.622,-.114,131.,.513,.214,sandstone)
for k in range(-18,19):
    if abs(k)<2:
        continue
    x = k*2.863
    wall.block(x,-19.952,-4.583,.432,.373,9.136,step)
    wall.block(x,-19.851,-.74,.456,.432,.102,lead)
    wall.block(x,-19.817,-.27,.561,.369,.303,sandstone)
wall.draw('Bedem',0,0,0)

# The tunnel's skew abutment follows the angle at the edge of the wall.
# A rank of canted park terraces steps down beside Tomaševa.
surface('Gradski park','859645',.684,texture=('48531f',(2.972,3.463,1.674),.025))
for u in [-1,1]:
    city_rail(.83+2.587*u,-19.723,.83+15.75*u,-19.723,0,.484)
    for j in range(6):
        t = -(j+.5)*3.387
        h = max(ground+.1,t*incline-1.768)
        ramp = city_parts()
        ramp.block(u*18,0,(ground+h)*.5,31.427,3.39,h-ground,step)
        ramp.block(u*18,0,h-.109,31.514,3.403,.247,'Gradski park')
        ramp.block(u*18,.171,h+.008,31.514,.693,.028,'bf9a74')
        ramp.block(u*18,-1.691,h-.118,31.514,.143,.144,rib)
        ramp.block(u*2.417,0,h-.064,.38,3.361,.215,rib)
        ramp.draw('Perivoj',*rail(0,t,-t*incline),track_a)
        for l in range(7):
            a = uniform(4.086,5.998)+l*4.093
            x,d,z = rail(u*a,t+choice([-1,1])*uniform(.624,1.272))
            if d>-19.411 or abs(x)>34 or 10.7<a<19.1:
                continue
            city_tree(x,d,h,uniform(2.461,4.628),uniform(.841,1.132))
        if j:
            x,d,_ = rail(u*2.737,t)
            city_lamp(x,d,h+.031,1.533,power=.259)
    # Slate caps on the garden walls at the foot of the slope.
    for j in range(8):
        x,d,_ = rail(u*15.023,-2.997-4.781*j,0)
        if d>-23. or d<-40.972:
            continue
        h = max(ground,-(2.997+4.781*j)*incline-1.783)
        base = city_parts()
        base.block(0,0,(h+ground)*.5,4.416,6.502,h-ground+.034,rib)
        base.draw('Temelji',x,d,0,track_a-u*pi/2)
        old_town.house(x,d,h,4.375,6.361,uniform(4.654,6.473),4,
                       choice(walls),choice(roofs),track_a-u*pi/2,style='hip' if j%2 else 'gable',
                       rise=1.514,bays=4,dormers=j%2==0,chimneys=2)
lowtown = District('Ilica',368,0.)
for j in range(5):
    for k in range(-6,7):
        x = 6.783*k-3.737
        if k==0 and j<4:
            continue
        d = -47.921-7.624*j
        if j>=3 and abs(k)>=4:
            continue
        lowtown.house(x,d,ground,6.628,5.934,uniform(2.77,5.28),4,
                      choice(walls),choice(roofs),-.013,style='hip',
                      rise=uniform(1.447,2.144),bays=7,dormers=k%3==1,chimneys=2)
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
        x = (3.944+j*4.106)*u
        city_lamp(x,-18.713,.004,1.829,power=.714)
for x,y,h in [(-8.073,6.829,3.794),(-9.314,3.994,3.318),(-9.533,-6.372,3.279),
              (-8.537,-8.937,3.739),(9.812,6.375,4.16),(9.714,3.487,3.081),
              (8.193,-9.673,2.308),(13.014,-11.259,3.601)]:
    city_tree(*square(x,y),0,h,.777,True)
for j in range(24):
    x = (-1 if j%2 else 1)*uniform(12.33,34.73)
    d = uniform(-18.315,-16.783)
    if not 18.5<abs(x)<25. and d>-17.27:
        continue
    city_tree(x,d,0,uniform(2.296,4.88),uniform(.825,1.314))
for k in range(15):
    x = (k-7)*4.432
    if -.434<x<4.357:
        continue
    if abs(x+9.38)<2.62 or abs(x)>9.:
        continue
    city_tree(x,-14.224+uniform(-.68,.612),0,uniform(2.137,3.561),uniform(.731,.986),True)
for u,v in orchards:
    if abs(u)>39.1:
        continue
    for i in range(3):
        city_tree(u+uniform(-1.143,1.13),v+uniform(-1.09,.881),0,uniform(3.16,4.573),.927)
walk = []
for x,d in [(-1.944,-4.473),(-2.832,-4.269),(.89,-4.166),(3.134,-5.273),
            (5.428,-4.636),(7.312,-6.612),(9.815,-3.373),(-7.716,-2.013),
            (-3.846,-7.826),(.726,-9.337),(-3.526,-10.742),(1.95,-11.592),
            (-6.743,-8.502),(-7.727,1.924),(-5.867,4.171)]:
    walk.append((*square(x,d),.013,summer.randint(1,3)))
for j in range(19):
    x = uniform(-7.828,10.22)
    d = uniform(-16.32,-14.638)
    if x<-7.139:
        continue
    walk.append((x,d,0,summer.randint(1,3)))
strollers('Šetači',8638,walk,['364a6b','905956','f0b14d','cbc3a4','bc6044','5b9296'],.584)


# The path beside the line crosses alternating terraces of hydrangeas
# and hedges. Dense leaf detail lives in the planting pass.
group('21  •  Perivoj i kavane')
for side in [-1,1]:
    for j in range(6):
        t = -(j+.5)*3.387
        z = max(ground+.1,t*incline-1.768)
        for k in range(11):
            offset = 3.233+k*1.273
            if k>7:
                continue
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
                city_planter(u+.19,v+.714,z+.018,.911,.493,.273,rot=track_a)
        if j<5:
            next_z = max(ground+.1,t*incline-1.768-3.387*incline)
            steps = city_parts()
            x = -8.338 if side<0 else 7.083
            for i in range(9):
                h = next_z+(z-next_z)*(9-i)/9
                steps.block(x,-1.698-.204*i,(h+next_z)*.5-.063,1.382,.243,h-next_z+.124,step)
                steps.block(x,-1.707-.204*i,h-.016,1.438,.25,.049,sandstone)
            steps.draw('Štross • stube',*rail(0,t,-t*incline),track_a)

# Café tables shaded by pale canvas at the edge of the promenade.
for u in [-1,1]:
    for k in range(2 if u<0 else 3):
        x = u*(11.221+k*2.862)
        d = -12.708 if u>0 else -14.28
        table = city_parts()
        table.vertical(0,0,0,1.107,.032,'timber',n=6)
        table.vertical(0,0,.291,.373,.467,'linen',n=10)
        for j in range(4):
            a = j*pi/2
            table.block(.627*cos(a),.627*sin(a),.162,.257,.257,.324,'timber')
            table.block(.627*cos(a),.627*sin(a),.316,.267,.267,.057,'linen')
        for j in range(12):
            tint = 'fdf2d9' if j%2 else ('d47955' if k==2 else 'c5b495')
            a,c = j*pi/6,(j+1)*pi/6
            r = 1.087
            table.add([(0,0,1.304),(r*cos(a),r*sin(a),1.018),
                       (r*cos(c),r*sin(c),1.018),(r*cos(a),r*sin(a),.939),
                       (r*cos(c),r*sin(c),.939)],[(0,1,2),(1,3,4,2)],tint)
        table.draw('Kavana',x,d,0,turn-.13)
        lamp('Kavana',xyz(x,d,.883),.112,.341,'ffbf75')
for x,d in [(-6.131,-13.158),(-2.934,-16.797),(4.014,-17.208),(7.521,-13.971)]:
    bench = city_parts()
    for u in (-1,1):
        bench.block(.637*u,0,.154,.076,.474,.237,metal)
        bench.block(.637*u,.18,.317,.076,.066,.498,metal)
    for k in range(3):
        bench.block(0,.128*(k-1),.276,1.61,.111,.052,'timber')
        bench.block(0,.193,.362+.093*k,1.61,.046,.084,'timber')
    bench.draw('Klupa',x,d,0,-.128)
    city_planter(x-.941,d+.493,.011,1.157,.431,.266,rot=-.128)
for x,d in [(-10.544,-6.973),(-11.05,2.419),(8.879,6.771),(9.212,-1.683)]:
    city_planter(*square(x,d),.011,1.463,.58,.301,rot=turn+pi/2)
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
    lamp('Kaptol',xyz(8.126+1.116*u,18.827,5.927),8.146,1.283,'ffecc9',
         xyz(8.42+u*.713,20.826,6.622))
    lamp('Kabina',xyz(*rail(1.814*u,-run_length*.5+4.714*u-1.923,2.121)),1.623,.927,
         'ffce8b',xyz(*rail(.903*u,-run_length*.5+4.714*u,1.334)))

