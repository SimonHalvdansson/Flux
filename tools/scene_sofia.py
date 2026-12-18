"""Sofia • the Patriarchal cathedral beneath Vitosha.

The cathedral is laid out on its own west–east axis, in full-size metres.
The bell tower stands above the west doors. The two long galleries follow
the nave up to the crossing and its stepped, patinated semi-domes.
"""
from math import atan2, hypot, radians
from random import Random
from city_districts import District
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import aim_camera, color, foliage, key, moments

incline=10.8
distance=253
aim_camera(xyz(0,-distance*cos(radians(incline)),5.81+distance*sin(radians(incline))),incline)
angle=radians(-57.5)
scale=.286
origin=(1.337,1.341)
crossing=6.7
belfry=-29.469
stone_rng=Random(7134)


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def site(u,v,h):
    x,d=move(*origin,angle,u*scale,v*scale)
    return x,d,h*scale


def detail(p,name,u=0,v=0,h=0,rot=0):
    ob=p.draw(name,*site(u,v,h),angle+rot)
    ob.scale=(scale,)*3
    return ob


def light(name,pos,power,size,tint,target=None):
    return lamp(name,xyz(*site(*pos)),power,size,tint,xyz(*site(*target)) if target else None)


group('09  •  The square')
surface('Yellow brick','e1b254',.541,.084,('b98634',(2,4,6),.029))
surface('Setts','978e84',.784,texture=('675d51',(3,4,5),.023))
surface('Pale paving','e7c7a4',.678,texture=('c0a18a',(3,3,1),.019))
surface('Paving joints','85786c',.718,texture=('63513c',(6,3,3),.011))
surface('Walk','c4b59b',.846,texture=('ab9378',(2,4,2),.018))
surface('Border','7c7568',.746,texture=('554e42',(5,7,4),.017))
surface('Lawn','9da745',.842,texture=('57732e',(.483,.385,.947),.013))
surface('Roses','ae3449')
surface('Pale stone','f9edd2',.691,texture=('d2b897',(.572,.813,.462),.023))
surface('Ivory marble','fff3d7',.532,texture=('d0baa1',(1.371,.713,.814),.019))
surface('Warm marble','ead9b7',.519,texture=('bc9870',(.316,.519,.318),.023))
surface('Granite','92836f',.773,texture=('615945',(.615,.939,1.87),.019))
surface('Granite stair','dfc9a3',.762,texture=('ad947a',(2.1,.871,1.143),.022))
surface('Accent stone','b28661',.711,texture=('755540',(2,2,1),.017))
surface('Mosaic border','b86b32',.669,.081,('75351f',(3,3,4),.017))
surface('Lapis','234665',.475,.217,('132846',(2,2,4),.006))
surface('Cinnabar','ab3f2e',.46,.104,('692f25',(6,7,4),.018))
surface('Oiled oak','70462c',.596,texture=('40261a',(3,6,.723),.016))
surface('Old doors','744129',.593,texture=('3e2618',(4,7,.283),.011))
surface('Reveal','453936',.811,texture=('211f22',(1,2,3),.014))
surface('Hammered bronze','aa7139',.361,.648,('5d3a1c',(3,1,6),.014))
surface('Aged bronze','5b4838',.437,.693,('36251c',(1,2,4),.008))
surface('Deep bronze','302624',.429,.611)
surface('Gold leaf','ffd449',.253,.747,('efa331',(.471,.523,.671),.008))
surface('Gilding','ffe780',.261,.758,('ffbd34',(.611,.623,1),.009))
surface('Gilt rib','f9bc28',.312,.642,('c87622',(1.4,1.1,4.3),.009))
surface('Oxidised copper','6ca38a',.473,.441,('386553',(.521,.526,1.2),.022))
surface('Pale copper','88b49b',.448,.451,('54866f',(.641,.716,1.1),.016))
surface('Copper seam','416555',.451,.516,('26473b',(.661,.907,1.1),.013))
surface('Copper shadow','395448',.462,.483,('273d34',(1,1,1),.011))
surface('Iron','363237',.448,.596,('221f20',(2,2,7),.009))
surface('Smoke glass','3c3e42',.227,.269,('171b25',(.782,.951,.712),.005))
surface('Amber glass','cf8738',.242,.219,('6d321a',(1.67,1.81,.544),.006),1.34)
surface('Honey glass','fbc249',.248,.164,('9c572c',(1.72,1.012,.633),.005),2.19)
surface('Oil lamp','ffe9b3',.224,.216,glow=4.71)
for name in ('Amber glass','Honey glass'):
    tree=material(name).node_tree
    bs=tree.nodes['Principled BSDF']
    tree.links.new(bs.inputs['Base Color'].links[0].from_socket,bs.inputs['Emission Color'])
grid_mesh('Road bed',120,186,lambda i,j:xyz(i-60,j-137,0),'Setts')


def cylinder(p,x,y,z,r,h,m,n=12,top=None):
    p.vertical(x,y,z,z+h,r,m,top,n)


def sphere(p,x,y,z,r,m,n=7):
    lathe(p,x,y,[(z+r*t,r*b) for t,b in [(-.99,.167),(-.519,.812),(0,1),(.564,.789),(.99,.167)]],m,n)


def cross(p,x,y,z,h):
    # The gilt trefoil tips and slender stem are both readable against
    # the mountains. Include the ball and cast collar under each cross.
    cylinder(p,x,y,z,.119*h,.089*h,'Gilt rib',10,.084*h)
    sphere(p,x,y,z+.146*h,h*.094,'Gilding',9)
    cylinder(p,x,y,z+.154*h,h*.048,h*.817,'Gold leaf',8)
    p.block(x,y,z+.671*h,h*.667,h*.096,h*.092,'Gilding')
    for u,v in [(-.337,.671),(.337,.671),(0,.961)]:
        sphere(p,x+h*u,y,z+h*v,h*.062,'Gilding',7)
    sphere(p,x,y-.041*h,z+h*.671,h*.061,'Gilt rib')


def column(p,x,y,z,h,r):
    cylinder(p,x,y,z,.972*r,h,'Ivory marble',7,.899*r)
    for v,f,w,m in [(0,1.47,.371,'Warm marble'),(.361,1.216,.314,'Pale stone')]:
        cylinder(p,x,y,z+v*r,r*f,r*w,m,8)
    cylinder(p,x,y,z+h-.97*r,.993*r,.619*r,'Warm marble',8,1.464*r)
    p.block(x,y,z+h-.179*r,3.028*r,3.029*r,.438*r,'Ivory marble')


def arcade(p,x,y,z,w,h,m='Smoke glass',ornate=True):
    # Splayed masonry edge, arched glazing, dark steel tracery, projecting
    # drip moulding and a pale sill. The wall closes the return behind it.
    r=.5*w
    spring=z+h-r
    arch(p,x,y-.09,z-.077,w+.177,h+.194,r+.082,'Reveal',9)
    arch(p,x,y-.112,z,w,h,r,m,9)
    p.block(x,y-.171,z+.48*h,.045*w,.092,.974*h,'Deep bronze')
    for t in (.321,.662):
        p.block(x,y-.177,z+t*h,w,.108,.052*w,'Deep bronze')
    if ornate:
        for s in (-1,1):
            p.block(x+s*(r+.087),y-.128,(spring+z)/2,.181,.328,spring-z,'Ivory marble')
        archivolt(p,x,y-.331,spring,r+.01,r+.01,.213,.379,'Ivory marble',8)
    p.block(x,y-.148,z-.093,w+.481,.47,.189,'Warm marble')


def barrel(p,x,y,length,r,z,rise,metal='Oxidised copper',seams=7):
    rows=[]
    for j in range(21):
        a=pi-j*pi/20
        rows.append([(x+(r+t)*cos(a),y+k*length/2,z+(rise+t)*sin(a))
                     for t,k in [(-.192,-1),(-.192,1),(0,1),(0,-1)]])
    # A real shell, with inner return and standing seams running to the
    # spring of the arch. Its ends are dressed in stone under the copper.
    for j in range(20):
        rings(p,rows[j:j+2],metal if j%4 else 'Pale copper',False)
    for j in (0,20):
        p.add(rows[j],[(0,1,2,3)],'Copper shadow')
    for j in range(seams+1):
        v=y+(j/seams-.5)*length
        archivolt(p,x,v-.031,z,r,rise,.074,.089,'Copper seam',16)
    for j in (-1,1):
        profile=[(x+r*cos(i*pi/16),z+rise*sin(i*pi/16)) for i in range(17)]
        polygon(p,profile,y+j*(length/2-.24)-.162,.324,'Pale stone')


def cupola(p,x,y,z,r,h,n,gilded=False):
    # The dome springs from a vertical gutter, then falls away in rings.
    # Every standing seam follows its own meridian into the lantern.
    bands=[(-.036,1.027),(.012,1.036),(.127,1.012),(.306,.952),(.471,.881),
           (.626,.783),(.757,.653),(.861,.498),(.946,.31),(.989,.116),(1,.034)]
    finishes=('Gold leaf','Gilding','Gilt rib') if gilded else ('Oxidised copper','Pale copper','Copper seam')
    for i in range(n):
        a,b=i*2*pi/n,(i+1)*2*pi/n
        rows=[]
        for v,u in bands:
            rows.append([(x+u*r*cos(t),y+u*r*sin(t),z+v*h) for t in (a,b)])
        vs=[k for row in rows for k in row]
        p.add(vs,[(k,k+1,k+3,k+2) for k in range(0,len(vs)-2,2)],finishes[1 if i%5 in (1,3) else 0])
        for j in range(len(rows)-1):
            p.tube(rows[j][0],rows[j+1][0],max(.024,r*.0067),finishes[2],n=4)
    cylinder(p,x,y,z-.057*h,1.047*r,.066*h,finishes[2],n)
    cylinder(p,x,y,z+.984*h,.126*r,.043*h,finishes[1],n,.061*r)


def lantern(label,x,y,z,r,h,n,gold=False,deep=True):
    p=city_parts()
    step=pi/n
    depth=r*cos(step)
    bay=2*r*sin(step)
    rim=.047*h
    lathe(p,0,0,[(0,r*1.04),(.074*h,r*1.06),(.139*h,r*1.015),(.152*h,r),
                 (.934*h,r),(.946*h,r*1.052),(h,r*1.051)],'Pale stone',n,step-pi/2)
    cylinder(p,0,0,.101*h,r*1.081,rim,'Warm marble',n)
    cylinder(p,0,0,.944*h,r*1.063,.039*h,'Ivory marble',n)
    detail(p,label,x,y,z)
    for i in range(n):
        p=city_parts()
        u=.592*bay
        bottom=.207*h
        tall=.661*h
        m=stone_rng.choice(['Amber glass','Honey glass','Smoke glass','Amber glass'])
        arcade(p,0,-depth,bottom,u,tall,m,False)
        if deep:
            for s in (-1,1):
                column(p,s*.39*bay,-depth-.211,bottom-.21,tall-.5*u+.219,.077*bay)
            p.block(0,-depth-.143,bottom-.162,bay*1.077,.527,.217,'Ivory marble')
            archivolt(p,0,-depth-.472,bottom+tall-.5*u,u*.521,u*.521,.31,.531,'Warm marble',9)
        archivolt(p,0,-depth-.403,h*.795,bay*.379,h*.17,bay*.121,.621,'Ivory marble',9)
        archivolt(p,0,-depth-.511,h*.795,bay*.435,h*.177,bay*.061,.187,
                  'Gilt rib' if gold else 'Copper seam',9)
        detail(p,label+' • arcade',x,y,z,i*2*step)

group('10  •  Alexander Nevsky • galleries and crossing')
def aisle():
    p=city_parts()
    # Superimposed basilican volumes. Roofs rise to the next gallery
    # on all sides and turn the corner above the apse windows.
    for y,w,L in [(-1.329,35.92,50.615),(crossing,49.61,18.64),(4,24.354,49.117)]:
        for z,r,h,m in [(-.071,.757,1.614,'Granite'),(1.528,.429,.482,'Granite stair'),
                        (1.973,0,5.711,'Pale stone'),(7.666,.294,.43,'Warm marble'),
                        (8.077,.844,.352,'Ivory marble'),(8.428,1.133,.231,'Copper shadow')]:
            p.block(0,y,z+h*.5,w+r,L+r,h,m)
        frieze(p,0,y,[(8.639,w+1.167,L+1.116),(8.934,w+1.12,L+1.097),
                      (11.319,w-6.761,L-4.773)],'Oxidised copper')
    for z,r,h,m in [(8.297,0,7.331,'Pale stone'),(15.613,.252,.514,'Ivory marble'),
                    (16.117,.751,.381,'Warm marble'),(16.476,1.107,.293,'Copper seam')]:
        p.block(0,-12.693,z+.5*h,27.911+r,25.391+r,h,m)
    frieze(p,0,-12.693,[(16.76,29.341,26.973),(19.066,21.319,25.231)],'Oxidised copper')
    p.block(0,-14.22,17.469,21.576,21.381,3.713,'Pale stone')
    barrel(p,0,-15.573,18.189,11.051,18.931,6.894,seams=13)
    for w,d,z,h,m in [(27.343,27.343,8.644,10.066,'Pale stone'),
                      (27.718,27.714,18.696,.516,'Warm marble'),
                      (26.66,26.66,19.167,7.704,'Pale stone'),
                      (26.931,26.926,26.804,.683,'Ivory marble'),
                      (27.127,27.127,27.445,.316,'Warm marble')]:
        p.block(0,crossing,z+h*.5,w,d,h,m)
    frieze(p,0,crossing,[(27.761,27.403,27.401),(28.348,22.75,22.75)],'Oxidised copper')
    for z,r,h,R,m in [(27.618,12.972,.369,12.846,'Copper seam'),(27.957,12.674,.56,12.691,'Pale stone'),
                      (28.484,12.901,.334,13.147,'Ivory marble')]:
        cylinder(p,0,crossing,z,r,h,m,24,R)
    # Raised blind arcades under the four corners of the drum.
    for sign in (-1,1):
        for side in (-1,1):
            x,y=sign*11.63,crossing+side*11.63
            for dz,r,h,R,tone in [(19.013,2.488,6.27,2.488,'Ivory marble'),
                                  (25.227,2.542,.421,2.72,'Warm marble'),
                                  (25.618,2.751,.52,2.726,'Pale stone'),
                                  (26.134,2.937,.198,2.827,'Copper seam'),
                                  (26.332,2.827,1.474,.217,'Oxidised copper')]:
                cylinder(p,x,y,dz,r,h,tone,12,R)
            for k in range(3):
                t=(pi*.5)*side*sign*(k+1)/4
                u=x+sign*2.461*cos(t)
                v=y+sign*2.461*sin(t)
                column(p,u,v,20.149,5.155,.218)
    detail(p,'Basilica • vaulted roof')
    # Two cornices of arched windows run down the nave. The deep upper
    # bays have a pair of supporting marble colonnettes at each spring.
    for s in (-1,1):
        p=city_parts()
        for j in range(8):
            u=(-23.989+j*2.433)*s
            m=stone_rng.choice(('Amber glass','Smoke glass','Smoke glass','Honey glass'))
            arcade(p,u,-17.962,2.933,1.42,3.609,m)
            column(p,u+1.217*s,-18.184,2.406,3.634,.181)
            p.block(u,-18.052,2.256,2.451,.51,.277,'Warm marble')
            p.block(u,-18.018,7.468,2.467,.559,.188,'Ivory marble')
            p.tube((u,-18.431,8.836),(u,-14.127,11.334),.089,'Copper seam',n=5)
            v=(-23.622+j*2.182)*s
            arcade(p,v,-13.971,11.234,1.353,3.763,'Smoke glass' if j%3==1 else 'Amber glass')
            column(p,v+1.088*s,-14.217,10.943,3.371,.189)
            p.tube((v,-14.436,16.786),(v,-10.822,18.963),.087,'Copper seam',n=5)
        for j in range(4):
            u=(17.647+j*1.752)*s
            arcade(p,u,-17.984,2.962,1.012,3.509,'Amber glass' if j%3 else 'Smoke glass')
        detail(p,'Side galleries',rot=s*pi/2)
    # The main drum is tall, narrow-windowed and crowned in gilded ribs.
    lantern('Great drum',0,crossing,28.624,11.431,7.739,24,True)
    p=city_parts()
    cupola(p,0,crossing,36.404,11.78,8.026,40,True)
    cross(p,0,crossing,44.463,2.936)
    detail(p,'The golden dome')


def apse(x,y,r,h,base,drum,cap_h,n,label):
    p=city_parts()
    for z,R,H,T,m in [(-.06,r+.24,1.564,r+.24,'Granite'),
                      (1.483,r+.266,.417,r+.266,'Granite stair'),
                      (1.871,r,h-2.321,r,'Pale stone'),
                      (h-.481,r+.141,.251,r+.189,'Warm marble'),
                      (h-.239,r+.26,.324,r+.267,'Ivory marble'),
                      (h+.078,r+.442,.329,r+.427,'Copper seam'),
                      (h+.389,r+.412,base-h-.348,r*.743,'Oxidised copper')]:
        lathe(p,0,0,[(z,R),(z+H,T)],m,n,pi/n-pi/2)
    detail(p,label,x,y)
    for i in range(n):
        a=2*pi*i/n
        if x and sin(a)*x<-.02 or y>23 and cos(a)>.396:
            continue
        p=city_parts()
        Y=-r*cos(pi/n)
        u=r*sin(pi/n)
        tone=stone_rng.choice(('Amber glass','Smoke glass','Honey glass','Smoke glass'))
        arcade(p,0,Y,2.716,min(1.553,u*1.128),h-3.37,tone)
        column(p,u,Y-.197,2.357,h-3.648,.191)
        detail(p,label+' • ambulatory',x,y,rot=a)
    lantern(label+' • lower drum',x,y,base,.787*r,drum,n,False,False)
    p=city_parts()
    cupola(p,0,0,base+drum,r*.814,cap_h,n)
    cylinder(p,0,0,base+drum+cap_h,.12,.329,'Gilt rib',6,.082)
    sphere(p,0,0,base+drum+cap_h+.347,.163,'Gilding')
    detail(p,label+' • copper',x,y)


def transept():
    for s in (-1,1):
        # A high half dome over the end of the transept. The round
        # shoulder and the lower octagons join it to the outer aisles.
        p=city_parts()
        for z,r,h,R,m in [(7.147,10.808,6.515,10.808,'Pale stone'),
                          (13.654,11.143,.613,11.177,'Ivory marble'),
                          (14.258,11.289,.331,11.151,'Copper seam'),
                          (14.564,11.151,2.47,8.699,'Oxidised copper'),
                          (16.971,8.791,1.846,8.808,'Pale stone'),
                          (18.801,8.991,.262,9.122,'Warm marble')]:
            cylinder(p,0,0,z,r,h,m,16,R)
        detail(p,'Semi-dome • abutment',s*12.952,crossing)
        lantern('Transept drum',s*12.952,crossing,18.949,8.381,5.586,16)
        p=city_parts()
        cupola(p,0,0,24.516,8.631,6.192,24)
        detail(p,'Transept • dome',s*12.952,crossing)
        apse(14.118*s,-2.937,5.927,8.36,10.914,4.109,3.672,12,'South aisle')
        apse(14.118*s,16.438,5.927,8.36,10.914,4.109,3.672,12,'North aisle')
        apse(9.138*s,24.207,5.447,8.36,10.914,3.888,3.455,12,'East aisle')
    apse(0,27.71,8.927,8.36,11.047,6.827,5.173,16,'High altar')
    p=city_parts()
    cylinder(p,0,19.302,11.149,9.714,7.731,'Pale stone',16)
    cylinder(p,0,19.302,18.749,10.148,.419,'Warm marble',16)
    detail(p,'Sanctuary')
    lantern('Eastern drum',0,19.302,19.067,8.893,5.113,16)
    p=city_parts()
    cupola(p,0,19.302,24.159,9.326,6.074,24)
    detail(p,'East semi-dome')


aisle()
transept()

group('11  •  Portals')
def doorway(p,w=3.523):
    # A pair of carved oak leaves under a semicircular tympanum. The
    # entrance below the bell tower has three of these recessed doors.
    arch(p,0,-.083,1.586,w,5.47,w/2,'Reveal',12)
    arch(p,0,-.139,1.626,w-.32,5.119,w/2-.19,'Old doors',12)
    for s in (-1,1):
        for j in range(3):
            a=.709*s
            p.block(a,-.172,2.214+j*1.145,1.191,.129,.997,'Aged bronze')
            p.block(a,-.249,2.214+j*1.145,.914,.082,.741,'Old doors')
            p.block(a,-.301,2.218+j*1.145,.074,.056,.521,'Hammered bronze')
            p.block(a,-.302,2.222+j*1.145,.402,.056,.051,'Hammered bronze')
        p.block(s*.132,-.217,3.386,.173,.162,3.534,'Aged bronze')
        sphere(p,s*.249,-.363,3.253,.124,'Gilding',6)
        column(p,s*(.5*w+.242),-.297,1.773,3.619,.247)
    archivolt(p,0,-.613,5.171,w*.5,w*.5,.482,.696,'Warm marble',12)
    archivolt(p,0,-.669,5.171,w*.5+.239,w*.5+.239,.099,.131,'Hammered bronze',12)


def portal(x,y,a):
    p=city_parts()
    for j in range(8):
        p.block(0,-1.999+j*.249,.108+j*.207,9.46-.083*j,4.833-j*.487,.221,'Granite stair')
    for s in (-1,1):
        p.block(s*4.231,0,5.116,1.413,2.047,10.226,'Pale stone')
        p.block(s*4.223,-.689,.773,1.721,2.875,1.633,'Granite')
        for j in range(2):
            column(p,s*(2.686+.551*j),-.479,1.721,5.024,.296)
        p.block(s*4.233,-1.111,6.727,1.634,1.243,.433,'Ivory marble')
        p.block(s*4.263,-1.01,1.704,1.876,1.537,.334,'Warm marble')
    p.block(0,.812,5.403,8.924,1.644,10.811,'Pale stone')
    doorway(p)
    for r,m,v in [(3.328,'Ivory marble',-.863),(3.736,'Warm marble',-.816),
                  (4.141,'Ivory marble',-.764),(4.538,'Oxidised copper',-.793)]:
        archivolt(p,0,v,6.461,r,r,.511,3.124,m,16)
    p.block(0,-.159,7.816,6.272,.46,.203,'Mosaic border')
    arch(p,0,-.27,7.828,4.861,1.546,1.486,'Lapis',12)
    for j in range(-1,2):
        p.tube((j*1.132,-.348,8.481-.219*j*j),(j*1.132,-.477,8.481-.219*j*j),.367,'Gold leaf',n=10)
        p.block(j*1.132,-.356,8.017,.592,.284,.487,'Cinnabar' if j!=1 else 'Lapis')
    for j in (-1,1):
        p.block(j*3.263,-.867,4.175,.361,.431,.751,'Oil lamp')
        p.block(j*3.267,-.864,4.571,.452,.491,.113,'Hammered bronze')
    detail(p,'Side entrance',x,y,rot=a)
    for s in (-1,1):
        u,v=move(x,y,a,s*3.22,-1.416)
        light('Portal sconce',(u,v,4.313),13,.247,'ffbe64')


for side in (-1,1):
    portal(side*25.188,crossing,side*pi/2)
    p=city_parts()
    for side2 in (-1,1):
        for j in range(2):
            u=side2*(5.624+2.042*j)
            arcade(p,u,-24.834,2.862,1.316,3.711,'Honey glass' if j else 'Smoke glass')
            column(p,u+side2*.924,-25.038,2.406,3.739,.179)
    detail(p,'Lateral chapel',0,crossing,rot=side*pi/2)


group('12  •  West façade and campanile')
p=city_parts()
# Stepped entrance platform and a deep, three-bay narthex.
for j in range(10):
    p.block(0,-36.813+j*.261,.082+j*.177,18.617-j*.428,6.599-j*.514,.191,'Granite stair')
for m,z,h,w,y in [('Granite',-.092,1.679,15.781,-30.813),('Warm marble',1.559,.414,15.841,-30.806),
                  ('Pale stone',1.929,8.537,15.771,-30.857),('Ivory marble',10.449,.746,16.113,-30.824)]:
    p.block(0,y,z+h/2,w,9.283,h,m)
frieze(p,0,-30.705,[(11.163,16.536,10.291),(11.431,16.526,10.28),(13.11,12.313,8.169)],
       'Oxidised copper')
for s in (-1,1):
    p.block(s*6.529,-35.476,6.517,1.351,1.339,10.459,'Pale stone')
    p.block(s*6.529,-35.697,1.072,1.737,1.738,2.154,'Granite')
    column(p,s*5.76,-35.773,1.776,5.361,.397)
    for j in range(4):
        arcade(p,s*(9.118+j*2.199),-26.676,2.816,1.293,3.718,
               'Amber glass' if j%2 else 'Smoke glass')
        p.tube((s*(9.242+j*2.169),-27.134,8.951),(s*(9.242+j*2.169),-24.318,11.386),
               .082,'Copper seam',n=5)
for j in (-1,0,1):
    q=city_parts()
    doorway(q,3.31)
    detail(q,'Great doors',j*3.874,-35.594)
for i in range(3):
    r=5.897+.367*i
    archivolt(p,0,-36.098-.155*i,6.784,r,r,.411,2.446,
              ('Ivory marble','Warm marble','Oxidised copper')[i],18)
arch(p,0,-35.666,7.517,9.721,4.318,4.164,'Mosaic border',18)
arch(p,0,-35.684,7.77,8.776,3.786,3.671,'Lapis',18)
p.tube((0,-35.703,10.317),(0,-35.836,10.317),1.017,'Gold leaf',n=14)
polygon(p,[(-1.93,7.793),(1.91,7.793),(.784,9.634),(-.889,9.637)],-35.893,.117,'Cinnabar')
p.tube((0,-35.883,10.075),(0,-36.023,10.075),.589,'Hammered bronze',n=10)
p.block(0,-35.937,8.625,.124,.141,1.622,'Gilding')
p.block(0,-35.938,8.877,.821,.142,.114,'Gilding')
detail(p,'The west mosaic')
for s in (-1,1):
    apse(s*11.921,-23.688,5.983,8.336,10.937,4.438,3.747,12,'Narthex')
    p=city_parts()
    for j in range(3):
        arcade(p,s*(-33.919+2.391*j),-7.901,2.606,1.334,4.637,
               'Smoke glass' if not j else 'Amber glass')
    detail(p,'Bell stair • side',rot=s*pi/2)

p=city_parts()
for z,h,w,m in [(10.194,4.076,11.353,'Pale stone'),(14.252,.623,11.532,'Warm marble'),
                (14.848,8.364,10.954,'Pale stone'),(23.183,.494,11.451,'Warm marble'),
                (23.643,.691,11.792,'Ivory marble'),(24.296,.346,12.199,'Copper seam'),
                (25.641,1.1,9.637,'Pale stone'),(26.68,.518,10.043,'Warm marble'),
                (27.123,.372,10.518,'Ivory marble')]:
    p.block(0,0,z+.5*h,w,w,h,m)
frieze(p,0,0,[(24.573,12.48,12.48),(25.96,9.304,9.304)],'Oxidised copper')
for u in (-1,1):
    for v in (-1,1):
        p.block(u*4.913,v*4.913,19.079,1.421,1.421,8.458,'Ivory marble')
        p.block(u*4.91,v*4.91,22.99,1.716,1.716,.508,'Warm marble')
        p.block(u*3.387,v*3.387,30.588,2.578,2.578,6.392,'Pale stone')
        p.block(u*3.387,v*3.387,31.662,2.762,2.762,.521,'Warm marble')
detail(p,'Campanile',0,belfry)
for i in range(4):
    p=city_parts()
    for s in (-1,0,1):
        arcade(p,s*1.742,-5.489,16.279+.813*s*s,1.119,5.76-1.474*s*s,
               'Honey glass' if s==0 else 'Smoke glass')
    for r in (2.944,3.351):
        archivolt(p,0,-5.741,19.093,r,r,.283,.331,'Warm marble',11)
        for s in (-1,1):
            p.block((r+.139)*s,-5.526,17.42,.284,.514,3.612,'Warm marble')
    # An open arched bay in each direction. The visible bells are
    # suspended from beams spanning the same piers.
    for s in (-1,1):
        column(p,s*2.646,-4.722,27.535,4.137,.413)
        p.block(s*3.746,-4.603,33.189,1.902,1.692,3.519,'Pale stone')
    for j,r in enumerate((2.051,2.531,3.026)):
        archivolt(p,0,-4.687-.233*j,31.267,r,r,.56,2.79 if not j else .673,
                  'Ivory marble' if j!=1 else 'Warm marble',12)
    p.block(0,-2.117,32.379,5.241,.417,.547,'Oiled oak')
    detail(p,'Bell chamber',0,belfry,rot=i*pi/2)


def bell(p,x,y,z,r):
    lathe(p,x,y,[(z+r*t,r*u) for t,u in [(0,1),(.149,1.01),(.294,.819),(.959,.587),
          (1.401,.503),(1.603,.319),(1.661,.154)]],'Hammered bronze',12)
    cylinder(p,x,y,z+r*1.643,.127*r,r*.636,'Aged bronze',7)
    cylinder(p,x,y,z+r*.264,.886*r,.063*r,'Gilt rib',12)
    sphere(p,x,y,z-.089*r,.187*r,'Aged bronze',7)


p=city_parts()
bell(p,0,0,29.274,1.348)
for j in range(4):
    a=j*pi/2
    bell(p,2.473*sin(a),-2.473*cos(a),30.319,.791)
p.block(0,0,32.097,1.106,6.99,.44,'Oiled oak')
for z,w,h,m in [(33.553,9.691,.916,'Pale stone'),(34.413,10.119,.432,'Warm marble'),
                (34.799,10.734,.636,'Ivory marble'),(35.428,10.899,.261,'Copper seam')]:
    p.block(0,0,z+.5*h,w,w,h,m)
frieze(p,0,0,[(35.643,11.29,11.29),(36.743,8.944,8.944)],'Oxidised copper')
for z,r,h,top,m in [(36.194,5.212,.643,5.201,'Pale stone'),(36.817,5.512,.317,5.544,'Warm marble'),
                    (37.124,5.393,1.314,5.381,'Pale stone'),(38.398,5.526,.378,5.671,'Ivory marble'),
                    (38.756,5.772,.164,5.763,'Gilt rib')]:
    cylinder(p,0,0,z,r,h,m,12,top)
for i in range(12):
    a=2*pi*i/12
    column(p,4.727*sin(a+pi/12),-4.727*cos(a+pi/12),38.871,3.367,.323)
    if i%2==0:
        bell(p,3.461*sin(a),-3.461*cos(a),40.385,.743)
    q=city_parts()
    archivolt(q,0,-4.978,42.063,.871,1.313,.472,1.238,'Ivory marble',9)
    archivolt(q,0,-5.046,42.063,1.241,1.671,.209,.967,'Warm marble',9)
    q.block(0,-3.395,42.159,2.639,.228,.449,'Oiled oak')
    for j in (-1,0,1):
        q.block(j*.674,-5.232,37.786,.229,.221,.727,'Warm marble')
    detail(q,'Campanile • open loggia',0,belfry,rot=a)
bell(p,0,0,39.441,1.114)
p.block(0,0,41.947,6.911,.382,.432,'Oiled oak')
cylinder(p,0,0,43.138,4.752,.437,'Warm marble',24,4.996)
cupola(p,0,0,43.388,5.067,5.969,24,True)
cross(p,0,0,49.453,3.475)
detail(p,'Campanile • gold cupola',0,belfry)
light('Bells',(0,belfry,28.117),31,.414,'ffb74a')
light('Lantern',(0,belfry,39.433),22,.369,'ffb653')
light('West arch',(1.122,-41.744,3.131),111,1.123,'ffba73',(0,-35.66,8.137))

group('13  •  Vitosha')
# Very broad shoulders on either side of the radio mast, cut by the
# narrow stone runs between the high meadows and the darker forest.
mountains=Random(67491)
highland=District('Wooded ridge • Vitosha',5390,.462)
lowland=District('Wooded ridge • foothills',8072,.331)
horizon=District('Wooded ridge • distant heights',3541,.718)
surface('Blue distance','53799d',.926,texture=('334568',(.416,.264,.633),.016))
surface('Upland pasture','9a9a69',.86,texture=('466153',(.638,.473,.528),.014))
surface('Rock face','b19986',.813,texture=('656357',(.813,1.344,.566),.021))
surface('Fir woods','46634a',.911,texture=('233e40',(1.653,.916,1.352),.037))
surface('Peak light','ff7b42',.276,.113,glow=2.713)


def top(x):
    return 1.161+6.314*exp(-((x-11.911)/20.718)**2)+1.648*exp(-((x+15.428)/18.486)**2)


def elevation(x,d):
    front=65.492-d
    q=x+.68*front
    out=top(q)+.149*cos(q*.671)+.266*sin(q*.373)+.093*sin(q*1.417+.18*d)
    out-=.227*abs(front)+.038*front**2
    out+=smooth(front/5)*(.434*cos(q*.92+.183*d)+.298*sin(q*1.902+d*.629)+.174*cos(q*3.621))
    return out


def smooth(t):
    t=min(1,max(0,t))
    return t*t*(3-2*t)


def far(i,j):
    x=(i-500)*.148
    d=76.97+(j-8)*.841
    z=-1.872+.851*sin(x*.147)+.236*sin(x*.341)+.179*cos(x*1.01)+mountains.uniform(-.093,.131)
    return xyz(x,d,z-.229*(j-8)**2)


grid_mesh(horizon.name,1000,13,far,horizon.tone('Blue distance'))
summit_vs=[]
summit_fs=[]
summit_material=[]
for i in range(1021):
    x=(i-510)*.141
    for j in range(81):
        d=50.822+j*.239
        z=elevation(x,d)+mountains.uniform(-.113,.117)
        summit_vs.append(xyz(x,d,z))
        if i and j:
            k=len(summit_vs)-1
            summit_fs.append((k-82,k-1,k,k-81))
            rock=.468*cos((x-.787*d)*1.52+sin(.67*x+.32*d))+.37*sin(.381*x+1.072*d)
            rock+=.264*cos(1.892*x+.811*d)+.339*sin(.408*x)+mountains.uniform(-.194,.257)
            summit_material.append(1 if z>5.31 and rock>.41 else 0 if z>4.72 else 2)
mesh(highland.name,summit_vs,summit_fs,[highland.tone(m) for m in ['Upland pasture','Rock face','Fir woods']],
     smooth=True,indices=summit_material)
# A fine red and white mast on the eastern end of the summit.
x=9.623
d=65.54
p=city_parts()
p.block(0,0,.071,.714,.394,.463,'stone')
p.block(.127,-.112,.296,.411,.319,.131,'slate')
for i in range(11):
    u=i/11
    p.vertical(0,0,.314+i*.146,.316+(i+1)*.146,.051-.029*u,
               'redbrick' if i%2 else 'white',.047-.028*u,n=5)
for u in (.566,.949,1.088):
    p.vertical(0,0,u,u+.062,.121,'stone',n=7)
p.vertical(0,0,1.921,1.979,.037,'Peak light',n=6)
highland.finish(p,x,d,elevation(x,d)-.049)
# The last chain is seen through a deeper blue column of air than
# the streets. Leave the low rock runs warm in the slant light.
for mat in highland.mats.values():
    veil=mat.node_tree.nodes.get('Emission')
    if veil:
        tones=dict(dawn='b997a5',day='93b1dc',evening='8392ad',dusk='775e80',night='273859')
        for frame,phase in moments:
            key(veil.inputs[0],'default_value',color(tones[phase]),frame)


def forest_ground(x,d):
    a=2.042+.827*sin(x*.128)+.232*sin(x*.541)+.103*cos(x*1.427+.184*d)+.133*sin(x*1.042+.792*d)
    a+=1.284*exp(-((x-14)/34)**2)
    return a-.074*(d-52)**2


grid_mesh(lowland.name,620,55,lambda i,j: xyz((i-310)*.211,42.108+j*.321,
          forest_ground((i-310)*.211,42.108+j*.321)),lowland.tone('Fir woods'))
p=city_parts()
for j in range(5672):
    x=mountains.uniform(-55,55)
    d=mountains.uniform(46.509,54.711)
    z=forest_ground(x,d)-.119
    h=mountains.uniform(.284,1.132)*(.791+.211*sin(.977*x+.281*d))
    r=mountains.uniform(.327,.687)*h
    tone=mountains.choice(['34452f','345839','547137','758935','615b37','3e5a30'])
    u=mountains.uniform(-.63,.63)
    lathe(p,x,d,[(z,r*.441),(z+h*.421,r),(z+h*.827,r*.654),(z+h,r*.241)],tone,5,u)
lowland.finish(p,0,0,0)

group('14  •  Streets at the foot of the mountain')
# There are several distinct layers of city. The last roofs turn pale in
# the evening mist, while the blocks around the square keep deep returns,
# balconies and warm windowpanes.
roofs=Random(671)
quarter=District('Wooded ridge • outer districts',186,.338)
streets=District('Sofia • side streets',655,.178)
city_palette=['c78f6f','cream','rose','white','e3b875','c4b7a8','ead7bd','sage','d5b48c','white']
roof_palette=['redtile','tile','slate','redtile','tile','terracotta','Slate blue']
surface('Slate blue','627388',.547,.327,('304251',(.667,.973,2),.019))
surface('Cornice','f3e8cf',.607,texture=('d1bf9d',(3,2,2),.011))
surface('Plaster ochre','edb757',.748,texture=('c88836',(1,1,1),.014))
surface('Plaster rose','d68b72',.698,texture=('b15b47',(2,1,1),.016))
surface('Plaster cream','f9e2b3',.649,texture=('d5ae76',(2,1,2),.014))
surface('University roof','923a26',.558,.113,('582c27',(4,5,9),.019))
surface('Sofia tile','da633b',.583,.131,('954529',(4,4,6),.021))
surface('Basilica red','bc6747',.703,texture=('6b3226',(2,3,2),.022))
city_bond(material('Basilica red'))
for j,depth in enumerate((47.282,42.311,37.664,32.127,26.942)):
    x=-56.5
    while x<56:
        w=roofs.uniform(1.458,2.341)+.479*j
        L=roofs.uniform(1.531,2.146)+.378*j
        h=roofs.uniform(1.437,2.283)+.581*j
        d=depth+roofs.uniform(-.231,.336)
        z=max(-.163,forest_ground(x,d)-.916) if not j else -.057
        a=roofs.choice([-.278,-.191,-.121,.216,.316])
        if j>=3 and (-17<x<13 and d<30 or abs(x)>41):
            x+=w+.86
            continue
        if roofs.random()<.109:
            h+=roofs.uniform(.931,2.258)
            roof='flat'
        else:
            roof=roofs.choice(['hip','gable','hip','flat','hip','gable'])
        m=roofs.choice(city_palette)
        roof_tone=roofs.choice(roof_palette) if roof!='flat' else 'zinc'
        block=quarter if j<2 else streets
        block.house(x+w*.5,d,z,w,L,h,2 if h<2.73 else 3 if h<4.336 else 4,
                    m,roof_tone,a,style=roof,rise=min(L*.29,.801),
                    bays=max(3,round(w/(.592+j*.103))),dormers=j>=3,chimneys=roofs.randrange(3))
        x+=w+roofs.uniform(.207,1.136)


def mansion(u,v,w,L,h,rot,finish,roof,detail=1,pitch=None):
    x,d,_=site(u,v,0)
    city_house(x,d,-.029,w*scale,L*scale,h*scale,finish,roof,angle+rot,floors=3 if h>13.2 else 2,
               bays=max(3,round(w*.227)),roof_h=(pitch or L*.292)*scale,
               roof_mat=roofs.choice(('University roof','Sofia tile','tile','redtile')),
               detail=detail,shutters=False,balconies=detail>0,dormers=True,trim_mat='Cornice')


# The flatter, lower tiled roofs flanking the church are interrupted by a
# pair of corner towers on the diagonal cross streets.
for u,v,w,L,h,m,profile in [(-69,-52,22,17,13.8,'Plaster cream','hip'),
                             (-69,-30,18.7,16.41,14.4,'Plaster rose','mansard'),
                             (-69,-8,22.254,18.419,14.671,'Plaster ochre','hip'),
                             (-69,15,21.877,17.416,15.01,'Plaster cream','hip'),
                             (-69,35,17.13,18.114,12.811,'white','mansard'),
                             (-69,56,22.351,17.073,13.412,'Plaster rose','hip')]:
    mansion(u,v,w,L,h,pi/2,m,profile)
for u,v,w,L,h,m,profile in [(-2.546,-109.337,19.377,18.732,11.85,'Plaster ochre','hip'),
                             (20.417,-110.113,23.992,19.531,13.474,'Plaster cream','hip'),
                             (43.08,-110.677,19.087,19.411,14.541,'Plaster rose','mansard'),
                             (67.922,-109.411,30.932,17.314,15.723,'Plaster ochre','hip')]:
    mansion(u,v,w,L,h,0,m,profile)

group('15  •  The yellow paving stones')
# Site fixtures are measured in the same axes as the cathedral. The
# pavement follows an elongated octagon with the four corners clipped.
def pavement(x,y,w,L,r,z,h,finish,prefix='Road bed'):
    p=city_parts()
    vs=[(w-r,-L),(w,-L+r),(w,L-r),(w-r,L),(-w+r,L),(-w,L-r),(-w,-L+r),(-w+r,-L)]
    rings(p,[[(u,v,H) for u,v in vs] for H in (z,z+h)],finish)
    detail(p,prefix,x,y)


pavement(0,.86,44.619,51.331,11.264,-.151,.226,'Border')
pavement(0,.86,44.032,50.656,11.017,.074,.103,'Walk')
pavement(0,.86,41.586,48.264,9.611,.162,.058,'Pale paving')
# Inlaid stone bands, a darker walk at the foot of the cathedral, and a
# double line of contrasting stones along the outside of the promenade.
p=city_parts()
for s in (-1,1):
    for u in (38.749,39.691):
        p.block(u*s,.85,.229,.294,75.018,.037,'Granite stair')
        p.block(0,u*s+6.087*s+.85,.229,60.62,.317,.037,'Granite stair')
    for d in (-43.361,-36.727,-28.321,-19.811,-10.417,-1.481,7.227,15.851,24.851,33.551,41.681):
        if s<0:
            p.block(0,d,.238,58.712,.114,.037,'Border')
    for u in (4.121,11.65,19.031,26.677,33.814):
        p.block(u*s,.733,.238,.111,81.419,.037,'Border')
    p.block(33.841*s,.733,.222,8.869,69.011,.063,'Walk')
    p.block(0.,42.31*s+.711,.216,57.459,5.519,.069,'Walk')
p.block(0,0,.19,41.389,58.117,.096,'Walk')
detail(p,'Ground cover • inlaid paving')
# Original glazed yellow road bricks, laid across the line of traffic.
city_bond(material('Yellow brick'))
p=city_parts()
for s in (-1,1):
    p.block(s*50.086,0,-.086,10.819,142.177,.216,'Yellow brick')
    p.block(0,s*57.719+.86,-.08,89.112,12.584,.194,'Yellow brick')
detail(p,'Road bed')
p=city_parts()
for s in (-1,1):
    for v in (-29.001,6.801,29.131):
        for i in range(7):
            p.block(s*50.116+1.418*(i-3),v,.033,.667,2.516,.037,'Ivory marble')
    for i in range(7):
        p.block(0,s*57.628+.86+(i-3)*1.392,.037,3.076,.672,.058,'Ivory marble')
detail(p,'Ground cover • crossings')
for u,v,h,w in [(-38.488,40.17,1.967,1.492),(42.281,25.716,1.964,1.438)]:
    p=city_parts()
    cylinder(p,0,0,.163,w,h,'Granite stair',12)
    cylinder(p,0,0,.163+h,.11,12.81,'Aged bronze',8,.071)
    sphere(p,0,0,h+12.98,.173,'Gilding')
    detail(p,'Flagstaff',u,v)
    tricolour('Bulgarian colours',*site(u,v,h+12.786),1.419,['fdf6e6','14845f','c73231'],-.064)

group('16  •  The older basilica')
# A long, red-brick nave, plain semicircular apse and clustered roofs
# in the churchyard of Saint Sophia, on the western side of the square.
def sophia(x,d,a):
    p=city_parts()
    p.block(0,0,1.341,6.491,8.218,2.863,'Basilica red')
    p.block(0,.546,2.214,4.077,9.547,4.592,'Basilica red')
    p.block(0,1.108,2.081,7.372,3.096,4.311,'Basilica red')
    for s in (-1,1):
        p.block(s*2.605,-2.861,1.966,1.724,2.938,4.136,'Basilica red')
        frieze(p,s*2.605,-2.861,[(4.019,1.911,3.22),(4.538,.068,2.082)],'University roof')
    for y,w,L,h,r in [(.001,6.845,8.331,2.746,.784),(.548,4.336,9.776,4.481,.895)]:
        frieze(p,0,y,[(h,w,L),(h+r,.061,L-.056)],'University roof')
        profile=[(-w*.451,h),(w*.451,h),(0,h+r*.968)]
        polygon(p,profile,y-L/2+.136,L-.256,'Basilica red')
    frieze(p,0,1.108,[(4.189,7.684,3.389),(4.927,7.623,.047)],'University roof')
    lathe(p,0,1.108,[(4.872,1.939),(5.868,1.897),(5.982,2.019)],'Basilica red',8,pi/8)
    lathe(p,0,1.108,[(5.949,2.132),(6.099,2.087),(6.611,.077)],'University roof',8,pi/8)
    cross(p,0,1.108,6.611,.489)
    for j in range(-1,2):
        u=j*.984
        arch(p,u,-4.261,2.366,.447,1.529-.241*j*j,.226,'Reveal')
        archivolt(p,u,-4.382,3.666-.241*j*j,.221,.227,.146,.211,'Mosaic border',8)
        arch(p,u,-4.29,.131,.787,1.679,.38,'Old doors')
        archivolt(p,u,-4.384,1.427,.395,.384,.133,.213,'Accent stone',8)
        p.block(u,-4.319,.426,.057,.138,.814,'Hammered bronze')
    for j in range(3):
        p.block(0,-4.543+j*.144,.063+j*.058,3.569,.483,.119,'Granite stair')
    lathe(p,0,4.413,[(0,1.691),(3.351,1.741)],'Basilica red',12)
    lathe(p,0,4.413,[(3.346,1.836),(3.891,.056)],'University roof',12)
    p.draw('Saint Sophia',x,d,0,a)
    for s in (-1,1):
        p=city_parts()
        for i,u in enumerate((-3.792,-3.183,-2.574,-1.965,.174,.998,1.842,2.953,3.519)):
            z=2.496 if i<7 else 1.422
            y=-3.474 if i<4 else -3.701 if i<7 else -3.251
            arch(p,u*s,y,z,.369,1.087,.188,'Smoke glass' if i%2 else 'Amber glass')
            archivolt(p,u*s,y-.084,z+.917,.191,.174,.134,.123,'Mosaic border',7)
        p.draw('Basilica • brick arcade',x,d,0,a+s*pi/2)
    lamp('Brickwork',xyz(x+1.317,d-6.137,1.321),169,1.517,'ffab53',xyz(x,d-3.931,2.784))


sophia(-23.607,-4.476,-.441)


group('17  •  The Assembly')
def assembly(x,d,a):
    p=city_parts()
    for u,v,w,t,h in [(0,.338,15.313,4.744,4.424),(-6.179,.148,3.218,6.211,4.769),
                      (6.179,.148,3.218,6.211,4.769),(0,-.412,5.217,4.611,5.536)]:
        p.block(u,v,h/2-.06,w,t,h+.123,'Plaster cream')
        for H,k,m in [(.366,.163,'Granite stair'),(1.913,.112,'Cornice'),
                      (h-.423,.141,'Cornice'),(h-.132,.259,'Ivory marble')]:
            p.block(u,v,H,w+k,t+k,k,m)
        frieze(p,u,v,[(h,w+.368,t+.336),(h+.784,w*.661,.163)],'University roof')
    for s in (-1,1):
        for j in range(6):
            u=s*(2.961+j*.731)
            y=-2.073 if j<3 else -2.978
            for k in range(2):
                arch(p,u,y,.616+1.858*k,.428,1.084+.138*k,.186,
                     'Amber glass' if (j+k)%3 else 'Smoke glass',7)
                p.block(u,y-.068,.533+1.858*k,.619,.228,.103,'Cornice')
                p.block(u,y-.073,1.776+1.994*k,.624,.187,.083,'Cornice')
            if j in (0,2,3,5):
                p.block(u,y-.02,3.087,.071,.107,2.037,'Ivory marble')
        for u in (2.597,4.576,7.602):
            p.block(s*u,-2.087 if u<4.6 else -3.001,2.306,.233,.252,4.389,'Ivory marble')
    # Six columns beneath a projecting pediment. Set the coat of arms
    # above the portico in a golden roundel and fly the tricolour at the peak.
    for i in range(6):
        u=(i-2.5)*.887
        column(p,u,-3.611,.823,3.888,.134)
        p.block(u,-3.621,.526,.473,.717,.571,'Granite stair')
    for j in range(5):
        u=(j-2)*.863
        arch(p,u,-2.733,.727,.676,2.029,.346,'Old doors' if abs(j-2)<2 else 'Smoke glass')
        arch(p,u,-2.735,3.086,.517,1.214,.276,'Amber glass')
    for i in range(6):
        p.block(0,-4.532+i*.173,.078+i*.138,5.531-i*.146,.891,.176,'Granite stair')
    for j in range(3):
        p.block(0,-3.412,4.731+.179*j,5.152+.199*j,1.522+.083*j,.192,
                'Ivory marble' if j!=1 else 'Warm marble')
    for w,h,v,m in [(2.877,1.287,-4.376,'Ivory marble'),(2.376,1.026,-4.442,'Warm marble'),
                    (1.858,.77,-4.49,'Pale stone')]:
        polygon(p,[(-w,5.171),(w,5.171),(0,5.171+h)],v,.577,m)
    p.tube((0,-4.531,5.547),(0,-4.641,5.547),.254,'Gold leaf',n=12)
    p.vertical(0,-3.847,5.779,8.819,.032,'Aged bronze',n=6)
    p.draw('Assembly',x,d,0,a)
    tricolour('Bulgarian colours',*move(x,d,a,0,-3.847),8.703,1.943,
              ['fdf6e6','14845f','c73231'],-.131)
    for u in (-5.844,-1.664,1.712,5.643):
        lamp('The colonnade',xyz(*move(x,d,a,u,-5.617),.687),141,1.731,'ffce83',
             xyz(*move(x,d,a,u,-2.658),3.811))


assembly(25.529,12.411,-.12)

group('18  •  Boulevards')
close=District('Sofia • town blocks',4432,.034)


def park_axis(d):
    return 7.941*sin((d+26)*.082)+.811



# Several short blocks at the edges of the park, then longer boulevards
# extending past the near limit of the camera. Leave a small green at
# each of the intersections with the avenue.
for j,u in enumerate((104,148,192,236,280,324,368,412)):
    v=-249-.641*(u-100)
    while v<81:
        w=roofs.uniform(19.421,30.743)
        L=roofs.uniform(21.316,24.998)
        h=roofs.uniform(13.822,18.461)
        z=v+w*.5
        x,d,_=site(u,z,0)
        half=44+.118*d
        garden_lot=(d< -25.4 and abs(x-park_axis(d))<13.418) or -173<z< -127 and j%3==1
        if abs(x)<half+6 and d> -133 and (u!=104 or z>3 or z< -98) and not garden_lot:
            m=roofs.choice(['white','Plaster rose','Plaster cream','cream','Plaster ochre','stone','sage'])
            roof=roofs.choice(['hip','hip','gable'])
            tile=roofs.choice(('University roof','Sofia tile','redtile','tile','Slate blue'))
            if j<2 and (x>13.291 or j==1) and d> -47.691:
                mansion(u,z,w,L,h,pi/2,m,'mansard' if tile=='Slate blue' else roof,1,L*.243)
            else:
                close.house(x,d,-.056,w*scale,L*scale,h*scale,3,m,tile,angle+pi/2,style=roof,
                            rise=L*.268*scale,bays=4,dormers=True,chimneys=2,trim='Cornice')
        v+=w+roofs.uniform(.371,3.154)
for d,lo,hi in [(20.633,-49,-19.813),(13.318,-49,-27.121),(6.84,-49,-30.318),
                (.426,-49,-31.235),(-6.734,-48,-31.269),(-14.259,-49,-31.341),
                (19.366,10,48),(12.613,36,48),(4.772,34,48),(-1.631,31,48)]:
    x=lo
    while x+4.972<hi:
        w=min(hi-x,roofs.uniform(4.419,7.214))
        h=roofs.uniform(3.823,5.673)
        m=roofs.choice(city_palette)
        tile=roofs.choice(roof_palette)
        streets.house(x+w*.5,d,-.022,w,4.616,h,3,m,tile,roofs.uniform(-.271,.122),style='hip',
                      rise=1.113,dormers=True,bays=5,chimneys=2)
        x+=w+roofs.uniform(.362,.921)
# Sidewalks and grassy strips following the ochre boulevard. Keep the
# broad paved paths free down to the lower edge of the portrait crop.
p=city_parts()
for u in (65,114,158,202,246,290,334,378):
    p.block(u,-116,.007,8.01,414,.148,'Walk')
    if u>100:
        p.block(u+7,-116,.011,4.41,414,.161,'Lawn')
for u,v,w,L in [(74,-18,29.844,109.872),(93,-39.711,18.841,77.141),
                (-23.218,-82.139,57.38,36.491),(-15.26,67.391,73.154,5.308),
                (39.877,81.279,31.142,28.711)]:
    p.block(u,v,.007,w,L,.178,'Lawn')
for u in (-56.817,56.421,79.814):
    p.block(u,-.121,.036,1.311,137,.114,'Walk')
p.block(-11.37,-95.026,.046,78.014,3.911,.122,'Walk')
p.block(58.631,-79.039,.034,112.368,24.904,.119,'Lawn')
p.block(45.382,-86.379,.093,111.416,3.917,.104,'Walk')
p.block(67.362,-32.814,.101,3.681,149.219,.106,'Walk')
p.block(75.911,-41.726,.113,34.671,3.251,.114,'Walk')
detail(p,'Road bed')
grid_mesh('Road bed',8,228,lambda i,j:xyz(park_axis(-137+j*.497)+(i-4)*2.477,
          -137+j*.497,.078),'Lawn')
grid_mesh('Ground cover • park paths',4,228,lambda i,j:xyz(park_axis(-137+j*.497)+(i-2)*.507,
          -137+j*.497,.089),'Walk')

group('19  •  Evening lamps and the cathedral square')
# Floodlit limestone and green roofs, with a cool edge on the darker
# slope of the golden dome and warm spill in the west entrance.
for x,y,z,U,V,H,power,size,tint in [(-26,-14,9,-14,-8,18,173,2.691,'ffcf91'),
                                   (28,-22,4,15,-14,13,204,2.581,'ffca8b'),
                                   (17,-28,6,8,-28,18,103,1.739,'ffbd6a'),
                                   (12,-41,22,4,-30,28,136,1.911,'ffcf90'),
                                   (31,23,4,13,13,11,178,2.316,'ffd379'),
                                   (26,-2,19,13,6,24,166,1.92,'ffe0a1'),
                                   (27,13,24,15,8,27,119,2.413,'bfd6ec'),
                                   (13,-13,34,4,4,41,291,2.793,'ffe9aa'),
                                   (21,9,39,7,8,39,228,3.211,'fff1b7'),
                                   (9,-41,43,1,-28,45,107,1.63,'ffe7a8')]:
    light('Cathedral flood',(x,y,z),.611*power,size,tint,(U,V,H))
for x,d in [(29.017,1.419),(28.814,11.248),(-28.714,1.292),(-28.721,12.14),
            (15.747,-31.163),(-16.17,-31.18),(5.227,-41.329),(-5.168,-41.322)]:
    light('Square lantern',(x,d,4.1),17,.437,'ffb654')
# The small bronze bollards edging the pedestrian square are drawn in
# pairs around a gap for each crossing and in a row beside the steps.
p=city_parts()
for s in (-1,1):
    for j in range(27):
        v=-35.062+2.84*j
        if min(abs(v-t) for t in (-29.001,6.801,29.131))<2.584:
            continue
        u=s*43.401
        cylinder(p,u,v,.114,.154,1.064,'Iron',6,.103)
        cylinder(p,u,v,1.139,.14,.107,'Hammered bronze',6)
    for j in range(-10,11):
        if abs(j)<2:
            continue
        u=j*2.873
        v=.861+s*49.791
        cylinder(p,u,v,.114,.154,1.043,'Iron',6,.103)
        cylinder(p,u,v,1.136,.141,.117,'Hammered bronze',6)
detail(p,'Churchyard bollards')
for u,v in [(-40.725,-25.041),(-40.617,4.648),(-40.724,32.751),
            (40.731,-24.67),(40.651,3.621),(40.728,31.702),
            (-27.231,-47.594),(-8.142,-47.436),(9.264,-47.386),(28.588,-47.582),
            (-27.642,48.462),(28.444,48.686),(61.457,-44.889),(60.894,-16.276),
            (61.283,14.889),(62.116,49.171)]:
    city_lamp(*site(u,v,.133),1.927,'double',power=27,rot=angle)
for u,v,car,a,taxi in [(51.381,-37.622,'f8b217',pi/2,True),(51.62,-17.981,'5a7696',pi/2,False),
                        (51.63,25.473,'d5d9d8',pi/2,False),(-51.889,-18.446,'bd4535',-pi/2,False),
                        (8.741,57.192,'475871',0,False),(-18.61,-59.142,'e5e7ec',pi,False),
                        (-28.471,-59.106,'f1b725',pi,True),(-3.814,-59.891,'526c89',pi,False)]:
    saloon('Sofia taxis' if taxi else 'Motor cars',*site(u,v,.121),1.223,angle+a,car,taxi=taxi)
pedestrians=[]
for u,v,k in [(39,-35,2),(38,-29,1),(39,-23,3),(38,-14,2),(40,9,2),(39.2,18,3),
              (30.9,6.47,2),(33,3.651,1),(32.13,-3,3),(25.59,-10.113,1),
              (22.31,-14.87,2),(23.8,-22.86,3),(16.63,-29.59,1),(12,-33,2),
              (16.74,-36.13,3),(22,-43.77,1),(-11,-43.37,2),(7.38,-41.48,2),
              (2.21,-43.77,3),(-5.01,-42.331,1),(-22,-45,2),(-31,-41.337,3),
              (-36.416,-27,3),(36.892,29.211,2),(30.138,15.512,2),(31.461,23,1),
              (6.712,45,2),(12.171,43,3),(60,-28,2),(60.24,-11.627,2),
              (66.97,-36.37,3),(65.731,21.98,2),(31.667,-86.722,2),(19.12,-86.643,2)]:
    pedestrians.append((*site(u,v,.269 if abs(u)<44 and abs(v)<49 else .151),k))
strollers('Visitors to the square',751,pedestrians,
          ['32516c','f6e7ce','344340','ae372d','91897d','e8a338','648181'],scale=.513)

group('20  •  Chestnut shade')
# Deep green crowns around the churchyard and lighter, high-pruned trees
# along the footpaths. Branches and foliage share the same planted rows
# in the mobile model.
garden=Random(2854)
greens=['293e22','395b22','568032','789536','b2b942','8ca53e','cea438','47722b','82a245','285038']
crowns=Batch([foliage('Chestnut '+str(k),h) for k,h in enumerate(greens)])
boughs=city_parts()


def spray(p,r,stretch,kind,close):
    def spot(a,u,z):
        return p+xyz(cos(a)*u,sin(a)*u,z*stretch)*r
    dark,body,pale=kind
    # Leafy twigs grow from a shaded bud. The tips turn out in pairs
    # before the stem curls down under its own weight.
    for j in range(28 if close else 13):
        a=j*2.399+garden.uniform(-.34,.34)
        z=garden.uniform(-.916,1.008)
        radius=sqrt(1-z*z*.775)
        core=spot(a,.03,.047)
        mid=spot(a,radius*.627,z*.559)
        stem=spot(a,radius*garden.uniform(.888,1.129),z*.993)
        tangent=xyz(-sin(a),cos(a),0)
        axis=xyz(cos(a),sin(a),0)
        shade=garden.choice([dark,body,dark,body]) if z<0 else garden.choice([body,pale,body])
        side=tangent*r*.233+up*r*.037
        crowns.face([core,mid-side,stem,mid+side],shade)
        for i in range(5 if close else 3):
            t=(i+.97)*.205 if close else .32*(i+1)
            bud=mid.lerp(stem,t)
            tip=bud+axis*r*garden.uniform(.16,.288)
            tip+=tangent*r*garden.uniform(.144,.417)*(1 if i%2 else -1)
            tip+=up*r*garden.uniform(-.264,.174)
            k=bud.lerp(tip,.54)+up*r*.068
            side=(tip-bud).cross(up).normalized()*r*garden.uniform(.069,.138)
            index=garden.choice((shade,body,pale)) if z>.14 else garden.choice((shade,body,dark))
            crowns.face([bud,k-side,tip,k+side],index)


def linden(x,d,z,h,spread=1,autumn=False):
    close=-69<d<17 and abs(x)<30.72
    if d< -25 and abs(x)<11.8:
        h=min(h,-2.284-.159*d)
    # A bent, tapering trunk. The leader and branches reach the centres
    # of the sprays, including the little shade crowns below the fork.
    base=Vector((x,d,z-.091))
    fork=base+Vector((.016,-.01,.407))*h
    boughs.tube(base,fork,.026*h,'Bark',.016*h,n=8 if close else 6)
    count=14 if close else 9
    shade=garden.choice([(1,3,6),(1,2,4)]) if autumn else garden.choice([(0,1,5),(1,2,3),(0,7,3),(9,7,8)])
    for i in range(count):
        a=i*2.4+garden.uniform(-.234,.231)
        high=.497+.399*(i+.5)/count
        u=.014+sin((high-.308)*5.26)*garden.uniform(.113,.239)*spread
        end=base+Vector((.032+cos(a)*u,sin(a)*u,high))*h
        joint=fork.lerp(end,.412)+up*(.018*h)
        if i%2==0 or close:
            boughs.tube(fork,joint,.011*h,'Bark',.008*h,n=5)
            boughs.tube(joint,end,.008*h,'Bark',.003*h,n=5)
        r=h*garden.uniform(.121,.161)*(1 if close else 1.097)
        spray(xyz(*end),r*spread,1.079/spread,shade,close)


def flush():
    boughs.draw('Chestnut avenue • boughs',0,0,0)
    crowns.flush('Chestnut avenue')['breeze']=.358


def bush(x,d,z,r,stretch=1.,gold=False):
    shade=garden.choice([(2,3,6),(1,3,4)]) if gold else garden.choice([(0,1,2),(0,1,5),(0,7,3),(1,2,3),(9,7,8)])
    for j in range(4):
        a=j*2.399
        u=.371*r if j else 0
        spray(xyz(x+u*sin(a),d+u*cos(a),z+(.621 if not j else .282)*r*stretch),
              r*(.757 if j else .838),stretch,shade,d> -32 and d<19 and abs(x)<17)


def chestnut(u,v,h,spread=1,gold=False):
    x,d,z=site(u,v,.242)
    linden(x,d,z,h*scale,spread,gold)


# Tree-lined streets behind the dome. Preserve the two long views past
# the drum and belfry, including a glimpse of the mountain between them.
for u in (-57.711,-82.224):
    for j in range(17):
        v=-64+j*8.713
        x,d,z=site(u,v,.077)
        h=garden.uniform(3.459,5.673)
        if u< -70:
            h+=1.129
        linden(x,d,z,h,garden.uniform(.951,1.227),garden.random()<.209)
for j in range(18):
    u=-39.471+j*6.113
    x,d,z=site(u,64.518,.187)
    h=garden.uniform(2.911,4.873)
    if u>14:
        h-=1.073
    linden(x,d,z,h,garden.uniform(.794,1.071),j%5==3)
for row in (23.641,29.721,34.662,39.762):
    x=-47
    while x<47:
        x+=garden.uniform(1.601,3.307)
        d=row+garden.uniform(-.347,.358)
        h=garden.uniform(3.082,5.774)
        if row==23.641 and -18<x<18:
            h+=1.407
        if row>32:
            h*=.718
        linden(x,d,.037,h,garden.uniform(1.003,1.402),garden.random()<.097)
flush()
boughs=city_parts()

# A few clipped trees frame the cathedral steps. The avenue on the
# viewer's side stays low over the sightline to the side entrance.
for u,v,h in [(62.23,-50.83,7.11),(61.37,-38.141,8.121),(61.43,-28.41,7.16),
              (61.27,-20.714,6.23),(61.73,-5.184,7.41),(62.277,7.14,9.515),
              (62.453,18.018,10.86),(62.813,28.25,12.12),(62.44,39.724,12.16),
              (62.31,51.638,12.15),(62.369,62.042,13.06),(62.314,71.733,15.23),
              (71.77,61.361,12.346),(83.71,62.014,14.771),(83.94,39.279,13.879),
              (83.441,31.891,12.888),(84.168,20.779,14.733),(84.221,9.554,13.28),
              (84.072,-4.489,13.044),(84.033,-15.609,11.95),(84.117,-24.838,10.47),
              (83.882,-34.368,9.49),(83.671,-44.031,10.822),(83.942,-55.973,11.043),
              (84.062,-66.451,12.541),(84.257,-78.169,16.77)]:
    if -44<v<13:
        h*=.531 if u<70 else .66
    chestnut(u,v,h,garden.uniform(.927,1.311),garden.random()<.253)
for u in (-52.0,-43.4,-32.8,-23.9,-14.6,-4.8,6.8,16.9,27.3,38.6,48.8,60.8,71.8):
    chestnut(u,-65.944,garden.uniform(9.787,15.317) if u<10 else
             garden.uniform(6.33,10.18),garden.uniform(.961,1.179),garden.random()<.16)
for u in (6.631,16.91,28.156,39.14,50.629,61.157,72.497):
    chestnut(u,-90.42,garden.uniform(12.717,16.54),garden.uniform(.917,1.171))
for x,d,h in [(-33.11,2.43,5.111),(-27.376,-8.141,4.05),(-30.091,-6.816,5.715),
              (-28.941,-2.621,5.873),(-29.87,1.104,6.47),(-26.571,3.716,6.177),
              (-25.733,6.283,4.732),(-22.538,4.49,6.199),(-19.413,3.151,5.029),
              (-18.552,-1.042,4.796),(-19.373,-4.276,3.187),(-17.159,-3.556,3.912),
              (-16.069,-10.073,3.981),(-20.711,-11.483,3.779),(-25.432,-12.538,4.071),
              (-31.117,-10.719,4.323),(-32.718,-11.812,4.67),(-35.781,-10.204,4.931),
              (-31.471,-14.12,4.033),(-35.22,-13.866,4.697),(-29.711,-16.531,4.013),
              (15.013,16.54,5.91),(13.179,18.839,6.533),(16.917,16.831,6.733),
              (15.492,12.412,5.137),(12.29,11.574,4.52),(17.517,7.961,3.782),
              (19.226,5.333,4.277),(21.513,6.09,3.317),(30.114,5.636,3.451),
              (32.716,7.137,5.738),(32.51,2.34,4.781),(28.823,-1.973,5.617),
              (25.093,-3.227,5.837),(21.447,-5.466,3.812),(26.136,-8.611,6.331)]:
    linden(x,d,.032,h,garden.uniform(.883,1.199),garden.random()<.196)
flush()
boughs=city_parts()
for j,u in enumerate((124,168,212,256,300,344,388)):
    v=-331
    while v<65:
        x,d,z=site(u,v,.106)
        v+=garden.uniform(7.953,13.133)
        if abs(x)>47 or d< -134 or d< -25.49 and abs(x-park_axis(d))<9.41:
            continue
        linden(x,d,z,garden.uniform(4.348,6.818),garden.uniform(.913,1.117),garden.random()<.163)
for d0 in (-110,-95,-79,-64,-49,-34):
    d=d0
    while d<min(d0+15.01,-24.041):
        x=park_axis(d)
        for s in (-1,1):
            r=garden.uniform(4.891,5.793) if -46.11<d< -36.71 else garden.uniform(3.071,4.82)
            linden(x+r*s,d,.068,garden.uniform(3.128,5.211),
                   garden.uniform(.941,1.177),garden.random()<.231)
            bush(x+garden.uniform(6.78,8.779)*s,d,.076,garden.uniform(.664,1.553),garden.uniform(.859,1.252))
        d+=garden.uniform(3.737,5.014)
for k in range(95):
    d=garden.uniform(-126,-32.148)
    x=park_axis(d)+garden.choice((-1,1))*garden.uniform(6.136,8.614)
    linden(x,d,.066,garden.uniform(4.697,6.758),garden.uniform(.998,1.187),k%8==0)
for x,d,h in [(-34.96,-20.52,3.761),(-31.384,-21.298,3.721),(-28.76,-22.13,4.031),
              (-26.463,-21.931,3.61),(-27.626,-19.094,3.771),(-34.738,-8.719,3.421)]:
    linden(x,d,.037,h,1.12)
    for s in (-1,1):
        bush(x+.681*s,d+.136*s,.073,.659,.926,s==1)
flush()

group('21  •  The rose beds')
petals=Batch([foliage('Rose '+h,h) for h in ('264d23','46712a','72913c','a1b441')])
blossoms=Batch([surface('Bloom '+h,h,glow=.158) for h in
                ('b32042','ed4166','f98795','f8bbbf','f5bf82','ffe8c2')])
rose_rng=Random(471)


def flowerbed(x,d,z,r,tone,shrub=1):
    # Irregular clumps, deep shadows in the centre and a ring of roses
    # standing a little above the foliage at the sunward edge.
    for j in range(round(46*r*r)):
        a=j*2.399
        f=rose_rng.random()**.5
        X,Y=r*f*cos(a),r*f*sin(a)
        p=xyz(x+X,d+Y,z+.057)
        height=shrub*(.132+.481*sqrt(1-f*f)*rose_rng.uniform(.636,1.123))
        spray=p+up*height
        for k in range(12):
            t=k*2.4+a
            width=rose_rng.uniform(.048,.091)
            tip=spray+xyz(cos(t)*width*2.61,sin(t)*width*2.61,rose_rng.uniform(-.076,.131))
            petals.leaf(p,tip,width,t+pi*.5,rose_rng.choice([0,1,1,2,2,3]),.096)
        if j%4 and f<.958:
            spray+=up*rose_rng.uniform(.094,.154)
            h=rose_rng.choice([tone,tone,tone+1])
            for k in range(9):
                t=k*2.4
                v=xyz(cos(t)*.075,sin(t)*.075,.039+.006*k)
                blossoms.leaf(spray,spray+v,.05,t+pi*.5,h if k%2 else tone+1,.035)


def round_bed(x,d,z,r,tone):
    p=city_parts()
    for a,k,h,m in [(0,r,.143,'Granite stair'),(.141,r+.031,.066,'Warm marble'),
                    (.198,r-.075,.018,'earth')]:
        cylinder(p,0,0,a,k,h,m,20)
    p.draw('Stone planter',x,d,z)
    flowerbed(x,d,z+.211,r-.079,tone,.711 if r<1.16 else 1)


for u,v,r,t in [(31.49,-33.517,1.21,0),(32.871,32.246,1.312,2),
                (-31.442,-35.846,1.181,4),(-31.579,32.117,1.248,0),
                (21.694,-12.433,.693,2),(22.296,25.116,.791,0)]:
    round_bed(*site(u,v,.229),r,t)


def bench(x,d,z,a):
    p=city_parts()
    for j in range(4):
        p.block(0,-.061+j*.041,.133,.709,.036,.033,'Oiled oak')
    for j in range(3):
        p.block(0,.078+j*.01,.237+j*.041,.709,.034,.038,'Oiled oak')
    for j in (-1,1):
        u=.257*j
        p.block(u,0,.106,.044,.223,.043,'Iron')
        p.tube((u,-.087,-.054),(u,-.055,.127),.018,'Iron',n=5)
        p.tube((u,.057,-.044),(u,.129,.347),.017,'Iron',n=5)
    p.draw('Square bench',x,d,z,a)


for v in (-29.214,-21.664,-6.381,18.912,24.941):
    bench(*site(35.837,v,.241),angle-pi/2)
for u in (-27.31,15.368,22.641):
    bench(*site(u,-44.716,.257),angle+pi)
# The promenade opens into a circular garden. Lanterns mark its four
# entrances and illuminate the paths when the square is at dusk.
p=city_parts()
x0,d0=park_axis(-41.282),-41.282
cylinder(p,0,0,.018,4.193,.093,'Walk',40)
cylinder(p,0,0,.109,2.874,.045,'Border',40)
cylinder(p,0,0,.153,2.693,.032,'Lawn',40)
p.draw('Road bed',x0,d0,0)
round_bed(x0,d0,.178,1.616,0)
for j in range(8):
    a=pi*j/4+.247
    X,D=cos(a),sin(a)
    flowerbed(x0+2.083*X,d0+2.083*D,.183,.461,2 if j%2 else 4,.714)
    if not j%2:
        city_lamp(x0+3.79*X,d0+3.79*D,.106,2.042,power=37)
    else:
        bench(x0+3.73*X,d0+3.73*D,.106,a-pi/2)
for i in range(14):
    d=-32-6.781*i
    if abs(d-d0)<6:
        continue
    city_lamp(park_axis(d)+1.121,d,.093,2.261,power=44)
for x,d in [(-33.901,-18.181),(-30.006,-18.723),(-31.339,-8.041)]:
    round_bed(x,d,.051,.703,0)
    bench(x+.923,d+.281,.048,pi-.29)
    city_lamp(x-.863,d-.283,.049,1.835,power=19)
petals.flush('Chestnut avenue • rose bushes')['breeze']=.186
blossoms.flush('Trailing flowers')

group('22  •  The book market')
surface('Canvas cream','faedc1',.814,texture=('dec9a3',(7,13,16),.008))
surface('Canvas teal','2e7471',.811,texture=('133d42',(8,12,13),.007))
books=Random(4231)


def bookstall(x,d,a,cloth):
    p=city_parts()
    # Folded canvas over a ridge pole, with a stitched valance along
    # the front of the trestle. Small painted boxes support the books.
    for s in (-1,1):
        for v in (-.262,.321):
            p.vertical(.677*s,v,-.047,1.016,.026,'Oiled oak',n=5)
        p.vertical(.677*s,.171,.917,1.239,.022,'Iron',n=5)
    p.block(0,.169,1.197,1.517,.054,.047,'Iron')
    for i in range(9):
        c=(i-4)*.182
        tone=cloth if i%2 else 'Canvas cream'
        p.add([(c+u,v,h) for v,h in [(-.541,.858),(-.541,.969),(.168,1.226),(.519,.967)]
               for u in (-.091,.091)],[(0,1,3,2),(2,3,5,4),(4,5,7,6)],tone)
    p.block(0,0,.218,1.422,.637,.407,'Oiled oak')
    p.block(0,0,.428,1.497,.692,.071,'Granite stair')
    for i in range(7):
        for j in range(2):
            u=(i-3)*.187
            v=(j-.5)*.271
            h=books.uniform(.051,.181)
            m=books.choice(['Cinnabar','Lapis','Aged bronze','Hammered bronze' if i==0 else 'bottle','tile'])
            p.block(u,v,.448+.5*h,.167,.231,h,'Canvas cream')
            p.block(u,v,.451+h,.176,.241,.017,m)
    p.block(0,-.291,.871,.216,.059,.041,'Oil lamp')
    p.draw('Bookstall',x,d,.047,a)
    lamp('Books',xyz(x,d-.291,.77),5,.249,'ffb660')


p=city_parts()
p.block(-32.214,-15.787,.013,7.97,7.219,.088,'Walk')
p.block(-32.028,-5.362,.012,7.429,6.683,.079,'Walk')
p.block(-31.642,-23.418,.011,13.434,7.768,.078,'Lawn')
p.block(-31.501,-19.463,.008,13.438,.386,.105,'Border')
p.draw('Road bed',0,0,0)
for i,(x,d,a) in enumerate([(-34.842,-15.237,-.416),(-32.899,-15.969,-.318),
                            (-30.723,-16.671,-.271),(-35.144,-4.719,.07),
                            (-33.224,-4.467,.146),(-31.219,-4.174,.147)]):
    bookstall(x,d,a,'Canvas teal' if i in (0,2,4) else 'Cinnabar')
for x,d in [(-35.191,-16.744),(-30.992,-13.862),(-34.182,-6.486)]:
    city_lamp(x,d,.048,1.719,power=18)
strollers('Market visitors',319,[(-34.438,-16.442,.063,2),(-32.434,-17.218,.064,3),
          (-30.637,-17.592,.064,2),(-31.374,-6.074,.059,3),(-29.932,-4.814,.063,1)],
          ['Cinnabar','375034','4e4c62','e9b25c','e0cfb3'],scale=.527)
