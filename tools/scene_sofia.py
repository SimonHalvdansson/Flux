"""Sofia • the Patriarchal cathedral beneath Vitosha, seen from the north-north-east.

The cathedral is laid out on its own west–east axis, in full-size metres.
The bell tower stands above the west doors, on the far right. The two long galleries follow
the nave up to the crossing and its stepped, patinated semi-domes.

In front of its square the blocks open into a park on an evening in May. A wide promenade
leads from the antiques market at the lower edge past the bandstand and the pond, crosses the
yellow boulevard with the old tram and rounds the fountain. Everything there is laid out in
camera coordinates. The chestnuts and limes keep to the edges.
"""
from math import atan2, hypot, radians, tau
from random import Random
import numpy as np
from city_districts import District
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import Batch, TreeSpan, aim_camera, color, foliage, key, material, moments

incline=10.8
distance=253
aim_camera(xyz(0,-distance*cos(radians(incline)),5.81+distance*sin(radians(incline))),incline)
import backdrop as bd
angle=radians(-57.5)
scale=.286
origin=(1.337,1.341)
square=*origin,angle


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


# Vitosha stands south-south-west of the square, so the church is seen from the north-north-east:
# altar to the left, belfry to the right.
church=*move(*square,0,-4*scale),angle+pi
axes=church
crossing=6.7
belfry=-29.469
stone_rng=Random(7134)


def site(u,v,h):
    x,d=move(*axes,u*scale,v*scale)
    return x,d,h*scale


def detail(p,name,u=0,v=0,h=0,rot=0):
    ob=p.draw(name,*site(u,v,h),axes[2]+rot)
    ob.scale=(scale,)*3
    return ob


def shown(rot):
    """Whether a wall of the church with this turn faces the viewer. The far side needs no windows."""
    return cos(axes[2]+rot)>-.15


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
surface('Gilt finial','ffda67',.247,.587,('e89e23',(2,2,5),.012),.31)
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


def plot(x,d):
    """A place in the axes of the square, in full-size metres."""
    p,q=x-origin[0],d-origin[1]
    return (cos(angle)*p+sin(angle)*q)/scale,(cos(angle)*q-sin(angle)*p)/scale


def outskirts(x,d):
    """Where the city of the backdrop stands: behind the square and on both sides of it."""
    u,v=plot(x,d)
    if -36.8<x<-27.3 and d<-.6:
        return False
    return u<-69 or v>71 and u<-22 or v>112 and u<92 or v<-112 and u<-14


cells=[(i,j) for i in range(120) for j in range(186)
       if not all(outskirts(i-60+a,j-137+b) for a in (0,1) for b in (0,1))]
mesh('Road bed',[xyz(i-60,j-137,0) for i in range(121) for j in range(187)],
     [(i*187+j,i*187+j+187,i*187+j+188,i*187+j+1) for i,j in cells],'Setts')


def cylinder(p,x,y,z,r,h,m,n=12,top=None):
    p.vertical(x,y,z,z+h,r,m,top,n)


def sphere(p,x,y,z,r,m,n=7):
    lathe(p,x,y,[(z+r*t,r*b) for t,b in [(-.99,.167),(-.519,.812),(0,1),(.564,.789),(.99,.167)]],m,n)


def cross(p,x,y,z,h):
    # The gilt trefoil tips and slender stem are both readable against
    # the mountains. Include the ball and cast collar under each cross.
    cylinder(p,x,y,z,.119*h,.089*h,'Gilt rib',10,.084*h)
    sphere(p,x,y,z+.146*h,h*.094,'Gilding',9)
    cylinder(p,x,y,z+.154*h,h*.062,h*.817,'Gilt finial',8)
    p.block(x,y,z+.671*h,h*.709,h*.122,h*.103,'Gilt finial')
    for u,v in [(-.337,.671),(.337,.671),(0,.961)]:
        sphere(p,x+h*u,y,z+h*v,h*.077,'Gilt finial',7)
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
            rib=max(.024,r*(.0097 if gilded else .0084))
            p.tube(rows[j][0],rows[j+1][0],rib,finishes[2],n=5)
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
        if not shown(i*2*step):
            continue
        p=city_parts()
        u=.592*bay
        bottom=.207*h
        tall=.661*h
        m=stone_rng.choice(['Amber glass','Honey glass','Smoke glass','Amber glass'])
        if gold and m=='Smoke glass':
            m='Amber glass'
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
        if not shown(s*pi/2):
            continue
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
        if x and sin(a)*x<-.02 or y>23 and cos(a)>.396 or not shown(a):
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
    if not shown(side*pi/2):
        continue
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
if shown(0):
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
    light('West arch',(1.122,-41.744,3.131),111,1.123,'ffba73',(0,-35.66,8.137))
detail(p,'The west mosaic')
for s in (-1,1):
    apse(s*11.921,-23.688,5.983,8.336,10.937,4.438,3.747,12,'Narthex')
    if not shown(s*pi/2):
        continue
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

axes=square

group('13  •  Vitosha')
# The skyline as it stands above the city, in degrees over the compass bearing. The view leads to 209°,
# and some ninety degrees of horizon are gathered in the frame.
def skyline(points,tall):
    return [((b-209)*.46,h*tall) for b,h in points]


bd.mountains('Рила',skyline([(130,1.2),(148,1.5),(153,2.),(156,2.5),(158,2.3),(161,2.75),(164,2.2),(167,2.6),
             (170,2.3),(173,2.55),(177,2.1),(182,1.9),(188,.2),(300,-.5)],.62),
             d=212.,foot=.412,haze=.3,snow=.95,rugged=.9,seed=4,rock=('7a7c92','5d6079'),detail=.8)
bd.mountains('Плана и Люлин',skyline([(130,1.),(150,1.25),(158,1.3),(165,1.62),(171,1.25),(180,1.1),(188,.3),(228,.3),
             (234,.8),(238,1.25),(242,1.6),(246,2.05),(249,1.95),(252,1.5),(257,1.05),(262,1.2),(268,.8),(300,.7)],.66),
             d=188.,foot=.416,haze=.36,rugged=.4,seed=9,cover=('4c6a58','76825f'),treeline=1.4,soft=True,detail=.7)
vitosha=bd.mountains('Витоша',skyline([(130,-.8),(168,-.4),(173,.7),(177,1.65),(180,2.3),(183,3.2),(186,3.8),(190,4.45),
             (193,5.2),(195,5.42),(197.5,5.05),(200,4.86),(203,5.3),(205,5.5),(207.5,5.3),(210,4.92),(213,4.42),
             (217,4.),(221,3.52),(225,3.16),(228,3.05),(230,2.5),(232.5,1.7),(235,.95),(238,.3),(246,-.6),(300,-1.)],.69),
             d=160.,foot=.4175,haze=.265,rugged=.54,seed=21,spread=8.5,treeline=.74,canopy=.038,mist=.16,
             rock=('817c6f','53615e'),cover=('1c4037','486748'))
bd.hills('Бояна и Драгалевци',[(-32,.8),(-22,1.2),(-15,1.),(-10,1.6),(-5,1.25),(0,1.6),(5,1.3),(9,1.55),(14,1.1),(20,1.2),(32,.9)],
         d=122.,foot=.4195,haze=.15,seed=6,woods=('34533f','5f7849'),lights=(260,-13.,15.))
bd.put(bd.tv_tower(3.9,pods=1,pod=.56,wide=2.3,tone='f4efe6'),'Копитото',*vitosha.crest(8.1),haze=.06,paint=True)


# The runs of Aleko, cut through the forest on the shoulder of the mountain.
p=city_parts()
view=bd.Lens()
aleko=Random(839)
for run,width in [([(-6.,.3),(-6.2,.4),(-6.55,.5),(-6.6,.6),(-6.9,.7)],.12),([(-5.3,.32),(-5.45,.42),(-5.9,.52),(-6.3,.6)],.08),
                  ([(-7.3,.36),(-7.45,.46),(-7.9,.56),(-8.,.66)],.09)]:
    # In May the clearings are pale grass. A ragged tree line breaks up
    # their edges, then fades into the forest at the foot of the slope.
    line=[view.see(*vitosha.slope(*q)) for q in run]
    previous=None
    for i,(a,b) in enumerate(zip(line,line[1:])):
        for k in range(11):
            t=(k+1)/11
            u=a[0]+(b[0]-a[0])*t+.037*sin((i+t)*5.)
            top=a[1]+(b[1]-a[1])*t
            span=width*(.28+.62*sin(pi*(i+t)/(len(line)-1)))
            row=[]
            for side in (-1,1):
                edge=u+side*span*aleko.uniform(.62,1.34)
                x,z=view.at(edge,top,136.)
                row.append((x,136.,z))
                if aleko.random()<.72:
                    x,z=view.at(edge,top,135.8)
                    w=aleko.uniform(.023,.064)
                    p.face([(x-w,135.8,z),(x+w,135.8,z),(x,135.8,z+3*w)],
                           aleko.choice(('385543','51683c','405346')))
            if previous:
                p.face([previous[0],*row,previous[1]],aleko.choice(('88934e','7c8e50','86965a')))
            previous=row
bd.put(p,'Алеко',0,0,0,haze=.28,paint=True)

group('14  •  Streets at the foot of the mountain')
roofs=Random(671)
city_palette=['c78f6f','cream','rose','white','e3b875','c4b7a8','ead7bd','sage','d5b48c','white']
surface('Slate blue','627388',.547,.327,('304251',(.667,.973,2),.019))
surface('Cornice','f3e8cf',.607,texture=('d1bf9d',(3,2,2),.011))
surface('Plaster ochre','edb757',.748,texture=('c88836',(1,1,1),.014))
surface('Plaster rose','d68b72',.698,texture=('b15b47',(2,1,1),.016))
surface('Plaster cream','f9e2b3',.649,texture=('d5ae76',(2,1,2),.014))
surface('University roof','923a26',.558,.113,('582c27',(4,5,9),.019))
surface('Sofia tile','da633b',.583,.131,('954529',(4,4,6),.021))
surface('Basilica red','cb8d6c',.703,texture=('8d5038',(2,3,2),.022))
city_bond(material('Basilica red'))


def district(x,d):
    u,t=x*town.lens.scale(d),(d-22)/82
    if ((x+29)/13)**2+((d-68)/20)**2<1 or ((x-16)/7)**2+((d-61)/9)**2<1:
        return 'park'
    r=town.rng.random()
    if t<.42:
        return 'park' if r<.07 else 'square' if r<.1 else 'quarter'
    if t<.8:
        return 'estate' if r<.24 else 'park' if r<.31 else 'quarter'
    return 'estate' if r<.2 else 'park' if r<.36 else 'villas'


town=bd.City('София',412,near=22.,far=102.,top=.418,level=-.03,turn=radians(32.5),shrink=.36,cell=(12.4,9.8),
             storey=.78,pitch=.54,street=.85,haze=(.03,.35),start=-22.)


def octagon(w,l,c,z):
    return [(x,y,z) for x,y in ((c-w/2,-l/2),(w/2-c,-l/2),(w/2,c-l/2),(w/2,l/2-c),
                                (w/2-c,l/2),(c-w/2,l/2),(-w/2,l/2-c),(-w/2,c-l/2))]


def palace_of_culture():
    """НДК: a long octagon of white ribs and dark glass, stepped back at the top."""
    b=city_parts()
    ribs=bd.facade('efe9dc',.4,.62,pane=(.56,1.1),glass=('232b35','5a6a7a'),lit=.55)
    for w,l,c,z,h,m in [(12.6,8.4,2.3,-.6,1.1,'stone'),(11.,7.,2.,.5,3.1,ribs),(11.6,7.5,2.1,3.6,.34,'white'),
                        (8.4,5.,1.5,3.94,1.,ribs),(8.9,5.4,1.6,4.94,.26,'white')]:
        rings(b,[octagon(w,l,c,z),octagon(w,l,c,z+h)],m)
    return b


def university():
    """Ректоратът: a long pale palace with a copper dome in the middle and one on each corner."""
    b=city_parts()
    wall=bd.facade('e8dfca',.52,.86,pane=(.46,.62),lit=.42)
    for x,y,w,l,h in [(0,0,16.4,4.4,4.1),(0,-.5,5.2,6.2,5.),(-6.7,-.5,3.2,6.,4.7),(6.7,-.5,3.2,6.,4.7)]:
        b.block(x,y,h/2,w,l,h,wall)
        b.block(x,y,h+.09,w+.34,l+.34,.18,'white')
        if l<5:
            frieze(b,x,y,[(h+.18,w,l),(h+1.,w-1.6,.5)],'Oxidised copper')
        else:
            r=.5 if x else .8
            frieze(b,x,y,[(h+.18,w,l),(h+.18+.9*r,w*.95,l*.95),(h+.18+2.1*r,w*.74,l*.74),
                          (h+.18+2.9*r,w*.36,l*.36)],'Oxidised copper')
            b.vertical(x,y,h+2.8*r,h+4.1*r,.34 if x else .6,'white',n=8)
            b.vertical(x,y,h+4.1*r,h+5.2*r,.42 if x else .72,'Oxidised copper',.05,8)
    for i in range(6):
        b.vertical((i-2.5)*.8,-3.9,1.1,4.6,.17,'white',n=7)
    b.block(0,-3.9,4.8,4.9,.7,.45,'white')
    b.block(0,-4.2,.5,5.6,1.6,1.,'stone')
    return b


def russian_church():
    """Свети Николай: five small gold onions over a steep green roof."""
    b=city_parts()
    b.block(0,0,1.3,3.4,3.4,2.6,'cream')
    b.block(0,-2.2,.9,1.7,1.6,1.8,'cream')
    frieze(b,0,-2.2,[(1.8,1.9,1.8),(2.9,.1,.1)],'Oxidised copper')
    frieze(b,0,0,[(2.6,3.7,3.7),(4.3,1.3,1.3)],'Oxidised copper')
    for x,y,z,r in [(0,0,4.1,.6),(-1.2,-1.2,2.9,.34),(1.2,-1.2,2.9,.34),(-1.2,1.2,2.9,.34),(1.2,1.2,2.9,.34)]:
        b.vertical(x,y,z,z+2.2*r,.72*r,'cream',n=8)
        lathe(b,x,y,[(z+2.2*r,.8*r),(z+2.7*r,1.12*r),(z+3.3*r,.9*r),(z+4.1*r,.2*r),(z+4.6*r,.05*r)],'Gilding',10)
    return b


def national_theatre():
    """Народният театър: red walls, a white portico and two towers."""
    b=city_parts()
    red=bd.facade('b5503c',.5,.9,pane=(.44,.6),lit=.5)
    b.block(0,1.2,1.9,6.8,6.4,3.8,red)
    frieze(b,0,1.2,[(3.8,7.1,6.7),(4.9,4.4,2.4)],'Oxidised copper')
    for s in (-1,1):
        b.block(s*2.7,-2.2,2.5,1.5,1.5,5.,red)
        b.block(s*2.7,-2.2,5.1,1.8,1.8,.25,'Gilding')
        b.vertical(s*2.7,-2.2,5.2,6.,.6,'white',n=8)
        lathe(b,s*2.7,-2.2,[(6.,.74),(6.5,.6),(6.9,.08)],'Oxidised copper',10)
    for i in range(6):
        b.vertical((i-2.5)*.66,-2.7,.4,3.2,.15,'white',n=7)
    b.block(0,-2.3,3.4,4.,1.2,.4,'white')
    polygon(b,[(-2.1,3.6),(2.1,3.6),(0,4.7)],-2.9,1.2,'white')
    return b


# Витошка, the street that leads towards the mountain it is named after, ends at the gardens of the palace.
walk=[(12.2,15.),(13.,26.),(14.1,42.),(15.,56.)]
town.avenue(walk,2.8)
town.avenue([(-20.5,18.),(-25.,38.),(-28.5,60.),(-31.,84.)],2.2)
town.put(palace_of_culture(),15.4,69.,.1,name='НДК',haze=.12,flood=.32,scale=.54)
town.reserve(15.2,59.5,8.,12.,.1)
town.put(university(),-29.5,25.,angle+pi/2,name='Софийски университет',flood=.25)
town.put(russian_church(),23.6,33.,.5,name='Свети Николай',flood=.3)
town.put(national_theatre(),30.5,44.,.45,name='Народен театър',flood=.3,scale=.86)
town.put(bd.domed(4.6,4.2,wall='sandstone',cap='zinc',turrets=4,wings=1.,portico=False),*town.spot(2.55,.462),.4,
         name='Свети Седмочисленици',flood=.3,haze=.12)
town.put(bd.stadium(9.4,7.4,1.7,masts=4),*town.spot(-11.1,.4445),.5,name='Стадион Васил Левски',haze=.14)
town.put(bd.skyscraper(5.6,1.1,1.1,style='stone',crown='mast',tone='ddd6c8',podium=False),*town.spot(-18.4,.432),.4,
         name='Телевизионна кула',haze=.24)
for u,top,h,w,l,style,crown,tone in [(-4.35,.4335,5.2,3.,1.1,'ribbon','flat','b99f86'),(11.4,.446,7.4,1.9,1.5,'stone','flat','e9e4d9'),
                                     (13.,.441,8.4,1.5,1.5,'glass','slope','465a6c'),(14.1,.4425,6.6,1.4,1.4,'glass','flat','52687a'),
                                     (-7.6,.4315,4.6,1.6,1.4,'slab','flat','e3dccb'),(-6.4,.429,4.1,1.4,1.2,'slab','flat','d8cbb4'),
                                     (5.35,.4305,4.4,1.5,1.2,'slab','flat','e8dfd0')]:
    town.put(bd.skyscraper(h,w,l,style=style,crown=crown,tone=tone,podium=False),*town.spot(u,top),.35)
# Fountains in the gardens and trams on the way there.
def lay(name,points,width,lift,mat):
    """A strip that follows the falling ground of the city."""
    vs=[xyz(x+s*width*.5,d,town.ground(x,d)+lift) for x,d in points for s in (-1,1)]
    return mesh(name,vs,[(k,k+1,k+3,k+2) for k in range(0,len(vs)-2,2)],mat)


surface('Езеро','6fa3b5',.16,.1,glow=.12)
gardens=[(15.05+.03*(d-56),d) for d in (56.2,58.,60.,62.,64.)]
lay('НДК • алея',gardens,3.,.05,'Pale paving')
lay('НДК • шадравани',gardens,1.5,.1,'Езеро')
p=city_parts()
for x,d in gardens:
    for s in (-1,1):
        z=town.ground(x,d)
        lathe(p,x+.42*s,d-.6,[(z+.1,.13),(z+.5,.09),(z+.86,.02)],'white',6)
p.draw('НДК • струи',0,0,0)
for t,d in ((-.42,23.5),(.42,31.),(-.42,41.)):
    x=np.interp(d,[q[1] for q in walk],[q[0] for q in walk])+t*town.size(d)
    p=city_parts()
    for v in (-1.35,1.35):
        p.block(0,v,.52,.66,2.6,.62,'Plaster ochre')
        p.block(0,v,.66,.7,2.4,.26,'Smoke glass')
        p.block(0,v,.88,.6,2.5,.12,'white')
    p.block(0,0,.5,.5,.3,.6,'Iron')
    p.draw('Трамвай',x,d,town.ground(x,d)+.1,-.1).scale=(town.size(d),)*3

town.reserve(-15.2,20.5,14.5,8.5,angle+pi/2)
town.reserve(25.2,11.,10.,12.5,angle)
town.fill(district,walls=('eed8ae','dfb97c','d59a76','e6dcc8','c9beaa','bda684','dcb08c'),
          roofs=('b2583c','9c4b38','c06a48','8a5140','7a6258'),roof=('hip','hip','gable','flat'),floors=(3,4,4,5),
          rise=.3,where=outskirts,apron=.5,lit=.34,lamps=5,leafy=1.1,trees=('43602f','5d7a3c','36523a','78893f'),
          slabs=(5,6,7,8,11),paving='ad9a80')
town.stats()


# Carry the pantiles across both streets. Individual ribs on the shallow
# back slopes of the mansards break into dark dots in the phone mesh.
city_pantiles('Clay tiles • new','dd7445','b04c2b')
city_pantiles('Clay tiles • old','c56a48','8b4730')
city_pantiles('Clay tiles • dark','ab573f','733a2c')


def mansion(u,v,w,L,h,rot,finish,roof,detail=1,pitch=None,tiles=None):
    x,d,_=site(u,v,0)
    city_house(x,d,-.029,w*scale,L*scale,h*scale,finish,roof,angle+rot,floors=3 if h>13.2 else 2,
               bays=max(3,round(w*.227)),roof_h=(pitch or L*.292)*scale,
               roof_mat=tiles or roofs.choice(('University roof','Sofia tile','Clay tiles • new','Clay tiles • old')),
               detail=detail,shutters=False,balconies=detail>0,dormers=True,trim_mat='Cornice')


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
        frieze(p,0,y,[(h,w,L),(h+r,.061,L-.056)],'Sofia tile')
        profile=[(-w*.451,h),(w*.451,h),(0,h+r*.968)]
        polygon(p,profile,y-L/2+.136,L-.256,'Basilica red')
    frieze(p,0,1.108,[(4.189,7.684,3.389),(4.927,7.623,.047)],'Sofia tile')
    lathe(p,0,1.108,[(4.872,1.939),(5.868,1.897),(5.982,2.019)],'Basilica red',8,pi/8)
    lathe(p,0,1.108,[(5.949,2.132),(6.099,2.087),(6.611,.077)],'Sofia tile',8,pi/8)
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
    lathe(p,0,4.413,[(3.346,1.836),(3.891,.056)],'Sofia tile',12)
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


sophia(25.2,11.,angle+pi)


group('17  •  The Assembly')
def assembly(x,d,a,k=.82):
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
    p.draw('Assembly',x,d,0,a).scale=(k,)*3
    tricolour('Bulgarian colours',*move(x,d,a,0,-3.847*k),8.703*k,1.943*k,
              ['fdf6e6','14845f','c73231'],-.131)
    for u in (-5.844,-1.664,1.712,5.643):
        lamp('The colonnade',xyz(*move(x,d,a,u*k,-5.617*k),.687*k),141*k*k,1.731*k,'ffce83',
             xyz(*move(x,d,a,u*k,-2.658*k),3.811*k))


assembly(-15.2,20.5,angle+pi/2)

group('18  •  Boulevards')
close=District('Sofia • town blocks',4432,.034)


def corner_tower(x,d,r,h,wall,cap):
    """A round bay up the corner of a house, under a small dome."""
    p=city_parts()
    lathe(p,0,0,[(-.03,1.05*r),(.2,1.05*r)],'Granite stair',12)
    lathe(p,0,0,[(.19,r),(h+.12,r)],wall,12)
    n=4 if h>4.4 else 3
    for j in range(n):
        z=h*(j+.12)/n
        for i in range(6):
            t=angle+pi/2-pi*(i+.5)/6
            c,s=cos(t),sin(t)
            q=.968*r
            w,H=.19*r,(.68 if j else .74)*h/n
            pane='Amber glass' if (i+2*j)%3==0 else 'Smoke glass'
            for a,b,z0,z1,m in ((q+.028,1.34*w,z-.03,z+H+.05,'Cornice'),(q+.045,w,z,z+H,pane)):
                p.face([(a*c-b*s*k,a*s+b*c*k,o) for k,o in ((-1,z0),(1,z0),(1,z1),(-1,z1))],m)
        if j:
            lathe(p,0,0,[(z-.17,1.05*r),(z-.08,1.05*r)],'Cornice',12)
    lathe(p,0,0,[(h+.05,1.13*r),(h+.23,1.16*r)],'Cornice',12)
    lathe(p,0,0,[(h+.2,.9*r),(h+.66,.9*r)],wall,12)
    lathe(p,0,0,[(h+.64,1.04*r),(h+.75,1.04*r)],'Cornice',12)
    lathe(p,0,0,[(h+.74,.97*r),(h+1.,1.02*r),(h+1.3,.86*r),(h+1.55,.55*r),(h+1.7,.24*r)],cap,12)
    lathe(p,0,0,[(h+1.68,.2*r),(h+1.98,.2*r)],'Cornice',8)
    lathe(p,0,0,[(h+1.97,.28*r),(h+2.1,.22*r),(h+2.26,.05*r),(h+2.7,.02)],'Gilding',8)
    p.draw('Corner tower',x,d,0)


def town_house(u,a,b,h,finish,roof='hip',tower=None,shops=0,pitch=None):
    """One house of a row across the slope, between a and b along the street. Tower names the corner it stands on."""
    v,w=(a+b)/2,b-a
    mansion(u,v,w,23.2,h,pi/2,finish,roof,1,pitch,('Clay tiles • new','Clay tiles • dark','Clay tiles • old','Sofia tile')[round(abs(u/44+v/25))%4])
    x,d,_=site(u,v,0)
    W,L=w*scale,23.2*scale
    if tower:
        c=move(x,d,angle+pi/2,tower*(.5*W-.32),-.5*L+.32)
        corner_tower(*c,.86,h*scale-.03,finish,('Oxidised copper','Slate blue')[shops%2])
    if shops:                                             # blinds over the windows of the ground floor
        p=city_parts()
        tone=('ae3b30','2f6b52','d98f35','35608a')[shops-1]
        for face in (0,1):
            l=(W,L)[face]
            n=round(l/1.25)
            for i in range(n):
                t=((i+.5)/n-.5)*l
                if tower and (t>.5*l-1.2 if face else t*tower>.5*l-1.2):
                    continue
                for k in range(4):
                    q,o=t-.44+.22*k,t-.22+.22*k
                    m='f7edd9' if k%2 else tone
                    row=[(q,.02,.98),(q,.5,.76),(o,.5,.76),(o,.02,.98)]
                    low=[(q,.5,.76),(q,.5,.68),(o,.5,.68),(o,.5,.76)]
                    for quad in (row,low):
                        p.face([((e,-.5*L-f,z) if not face else (-.5*W-f,-e,z)) for e,f,z in quad],m)
        p.draw('Shop blinds',x,d,-.029,angle+pi/2)


# The rows of houses open in the middle. Those at the ends look on to the gardens.
for row in [(104,11.5,36,14.4,'Plaster cream','hip',None,0),(104,36.2,62,15.6,'Plaster rose','mansard',None,0),(104,62.2,88,14.6,'Plaster ochre','hip',None,0),
            (148,-28,-4,15.4,'Plaster ochre','hip',-1,1),(148,-3.8,19,14.2,'Plaster cream','hip',None,0),(148,19.2,44,16.,'Plaster rose','mansard',None,0),
            (192,-64,-39,14.6,'Plaster cream','mansard',-1,2),(192,-38.8,-15,15.8,'Plaster rose','hip',None,0),(192,-14.8,9,14.4,'sage','hip',None,0),
            (236,-96,-71,15.2,'Plaster rose','hip',-1,3),(236,-70.8,-47,14.2,'Plaster ochre','hip',None,0),(236,-46.8,-23,16.2,'Plaster cream','mansard',None,0),
            (280,-83,-59,14.6,'Plaster cream','hip',None,0),(324,-157,-132,14.8,'Plaster cream','hip',-1,1),(324,-131.8,-107,15.8,'Plaster ochre','mansard',None,0),
            (104,-168,-144,14.8,'Plaster cream','hip',1,4),(104,-193,-168.2,15.8,'Plaster rose','mansard',None,0),(148,-233,-209,14.2,'Plaster ochre','hip',1,1),
            (192,-231,-207,14.4,'Plaster rose','hip',1,2),(192,-256,-231.2,15.8,'Plaster cream','mansard',None,0),
            (236,-252,-227,15.4,'Plaster cream','hip',1,3),(280,-264,-239,14.2,'Plaster ochre','hip',1,1),(280,-289,-264.2,15.4,'Plaster rose','hip',None,0)]:
    town_house(*row)
# Plain houses go on past the sides and the lower edge of the picture.
for u,a,b in [(104,-239,-193.2),(148,-257,-233.2),(192,-281,-256.2),(236,-277,-252.2),(280,-314,-289.2),(324,-307,-262),
              (148,44.2,92),(192,9.2,58),(236,-22.8,2),(280,-58.8,-35),(324,-106.8,-82),(368,-187,-111)]:
    n=round((b-a)/24.5)
    for k in range(n):
        v,w=a+(k+.5)*(b-a)/n,(b-a)/n-.4
        x,d,_=site(u,v,0)
        close.house(x,d,-.056,w*scale,23*scale,roofs.uniform(13.822,16.4)*scale,3,
                    roofs.choice(['Plaster rose','Plaster cream','cream','Plaster ochre','stone','sage']),
                    roofs.choice(('University roof','Sofia tile','redtile','tile','Slate blue')),angle+pi/2,
                    style=roofs.choice(['hip','hip','gable']),rise=23*.268*scale,bays=4,dormers=True,chimneys=2,trim='Cornice')


# Sidewalks and grassy strips along the streets on both sides of the gardens.
p=city_parts()
for u,a,b in [(158,-206,-31),(202,-205,-63),(246,-229,-95),(290,-253,-125),(334,-279,-155),(378,-307,-185)]:
    for v,w in ((-323,a),(b,91)):
        if u>158 or w==91:
            p.block(u,(v+w)/2,.007,8.01,w-v,.148,'Walk')
            p.block(u+7,(v+w)/2,.011,4.41,w-v,.161,'Lawn')
for i,(u,v,w,L) in enumerate([(-23.218,-82.139,57.38,36.491),(-15.26,67.391,73.154,5.308),
                (39.877,81.279,31.142,28.711)]):
    p.block(u,v,.047+.02*i,w,L,.178,'Lawn')
for u in (-56.817,56.421):
    p.block(u,-.121,.036,1.311,137,.114,'Walk')
p.block(-22.4,-95.026,.046,55.9,3.911,.122,'Walk')
detail(p,'Road bed')
# The floors of the kit's blocks end a hair before the square. Without a bed below, the sky shows as a pale scratch beside the trams.
grid_mesh('Road bed • seam',8,6,lambda i,j:xyz(4+i*3.,12+j*3.,-.05),'Walk')

group('19  •  Evening lamps and the cathedral square')
# Floodlit limestone and green roofs, with a cool edge on the darker
# slope of the golden dome.
for x,y,z,U,V,H,power,size,tint in [(16,15,19,4,25,27,190,1.9,'ffcf91'),
                                   (28,-22,4,15,-14,13,204,2.581,'ffca8b'),
                                   (17,-28,6,8,-28,18,103,1.739,'ffbd6a'),
                                   (9,-45,11,3,-27,22,136,1.911,'ffcf90'),
                                   (31,23,4,13,13,11,178,2.316,'ffd379'),
                                   (26,-19,19,13,-11,24,166,1.92,'ffe0a1'),
                                   (27,-4,24,15,-9,27,119,2.413,'bfd6ec'),
                                   (13,-30,34,4,-13,41,291,2.793,'ffe9aa'),
                                   (21,-8,39,7,-9,39,228,3.211,'fff1b7'),
                                   (11,14,43,1,25,45,107,1.63,'ffe7a8'),
                                   (8,8,48,0,7,44,218,2.14,'fff0c1')]:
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
# Trees: a spray of small leaves at the end of every branch, the light ones on
# top. The last tints are blossoms and grapes.
leaf_tints=['4b7537','6c9c46','91b854','b4cd68','d0dc84','43693f','618d53','87a968',
            '55762f','86a53c','aec455','cfdc7c','7f9f45','a6bd5c',
            'd02f3f','f2a33c','fbf1dc','8f6fc2','ee8fa8','f5d352','b3203c','f7c9c4']


def leaf_tone(tone):
    """The leaves let more of the low sun through than those of the kit."""
    m=foliage('Park • '+tone,tone)
    for node in m.node_tree.nodes:
        if node.type=='MIX_SHADER':
            node.inputs[0].default_value=.47
    return m


greenery=Batch([leaf_tone(h) for h in leaf_tints])
boughs,wood=city_parts(),Random(3119)
linden_tint,plane_tint,chestnut_tint,far_tint,willow_tint=(0,1,2,3),(1,2,3,4),(5,6,1,2),(5,6,7,2),(8,9,10,11)


def spray(p,w,h,tint,n,size=.27):
    """Leaves round the end of a branch, each about size metres long with two small ones beside it."""
    for j in range(n):
        a,u=2.4*j+wood.uniform(-.4,.4),wood.uniform(-.9,1.)
        out,side=xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        end=p+out*w*sqrt(1-.8*u*u)*wood.uniform(.72,1.08)+up*h*u
        way=(out*.8+side*wood.uniform(-.7,.7)+up*wood.uniform(-.55,.45)).normalized()*size*wood.uniform(.75,1.2)
        tones=tint[1:] if u>.02 else tint[:2]
        base,t=end-way,way.cross(up).normalized()*size*wood.uniform(.2,.28)
        mid=base.lerp(end,.5)+up*.07*size
        greenery.face([base,mid-t,end,mid+t],wood.choice(tones))
        for s in (-1,1):
            q=p.lerp(end,wood.uniform(.45,1.1))
            e=q+(out*.3+side*.5*s+up*wood.uniform(-.3,.3)).normalized()*size*.72
            t=(e-q).cross(up).normalized()*size*.17
            m=q.lerp(e,.55)+up*.05*size
            greenery.face([q,m-t,e,m+t],wood.choice(tones))


def inner(x,d,z,h,wide,low,high,count,tint,size):
    """Broad leaves in the shade of the crown close the gaps between the sprays."""
    for j in range(count):
        a,t=2.4*j,(j+.5)/count
        w=wide*h*sin(pi*(.16+.74*t))*wood.uniform(.2,1.)
        p=xyz(x+w*cos(a),d+w*sin(a),z+h*(low+(high-low)*t))
        out,side=xyz(cos(a),sin(a),0)*size,xyz(-sin(a),cos(a),wood.uniform(-.5,.5))*.72*size
        greenery.face([p-out,p-side+up*.4*size,p+out-up*.4*size,p+side+up*.4*size],wood.choice(tint[:2]))


def tree(x,d,z,h,tint=linden_tint,wide=1.,ends=54,n=11,low=.3,bark='Bark'):
    """A broad crown of separate clouds on a forked trunk. The chestnuts carry their candles."""
    row=TreeSpan(x,d,z,greenery,boughs)
    boughs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,bark,.017*h,7 if ends>30 else 5)
    for j in range(ends):
        t,a=(j+.5)/ends,2.4*j+wood.uniform(-.2,.2)
        w=wide*h*.35*sin(pi*(.2+.72*t))*(1. if j%3 else .5)*wood.uniform(.9,1.1)
        c=x+w*cos(a),d+w*sin(a),z+h*(low+.05+(.84-low)*t)
        if j%3==1:
            boughs.tube((x,d,z+(low+.04)*h),c,.012*h,bark,.003*h,4 if ends>30 else 3)
        spray(xyz(*c),.125*h*wide**.5*(46/ends)**.2,.1*h*(46/ends)**.2,tint,n,(.045*h+.09)*(58/ends)**.42)
        if tint is chestnut_tint and ends>40:
            for i in range(2):
                e=xyz(x+(c[0]-x)*1.05+wood.uniform(-.1,.1)*h,d+(c[1]-d)*1.05+wood.uniform(-.1,.02)*h,c[2]+wood.uniform(.04,.13)*h)
                s,t=xyz(.045,0,0),xyz(0,.045,0)
                for v in (s,t):
                    greenery.face([e-v,e-up*.05,e+v,e+up*.2],wood.choice((16,16,21)))
    inner(x,d,z,h,.27*wide,low+.06,.84,round(1.5*ends),tint,.052*h*(58/ends)**.3)
    row.finish()


def linden(x,d,z,h,spread=1.,twigs=False):
    """A street tree seen from afar."""
    tree(x,d,z,h,far_tint,.8*spread,14,8,.36)


def bush(x,d,z,r,tint=chestnut_tint,bloom=None):
    """A round shrub, in flower if bloom names a tint."""
    row=TreeSpan(x,d,z,greenery,boughs)
    for j in range(8):
        a,w=2.4*j,r*.66*sqrt((j+.3)/8)
        spray(xyz(x+w*cos(a),d+w*sin(a),z+r*(.72-.5*(w/r)**2)),.44*r,.42*r,tint,9,.13+.13*r)
    if bloom:
        for j in range(round(56*r)):
            a,e=2.4*j,wood.uniform(.1,1.35)
            p=xyz(x+r*1.02*cos(a)*cos(e),d+r*1.02*sin(a)*cos(e),z+r*(.3+.86*sin(e)))
            greenery.face([p-xyz(.055,0,0),p-xyz(0,.02,.05),p+xyz(.055,0,0),p+xyz(0,.02,.05)],bloom)
    row.finish()


def flower(p,h,bloom):
    """A low bushy plant: three broad leaves and three heads turned to the viewer."""
    for k in range(3):
        a=wood.uniform(0,tau)
        s,t=xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        tip=p+up*h*wood.uniform(.4,.85)+s*h*wood.uniform(.2,.6)
        m=p.lerp(tip,.5)+up*.1*h
        greenery.face([p,m-t*.19*h,tip,m+t*.19*h],wood.choice((0,1,1,2,5)))
    for k in range(3):
        q=p+up*h*wood.uniform(.62,1.08)+xyz(wood.uniform(-.1,.1),wood.uniform(-.09,.05),0)
        s,t=xyz(wood.uniform(.034,.052),0,0),xyz(0,.022,wood.uniform(.034,.05))
        greenery.face([q-s,q-t,q+s,q+t],bloom)


def drift(x,d,z,a0,b0,turn,count,blooms,high=.2):
    """Drifts of one colour each in an oval bed."""
    row=TreeSpan(x,d,z,greenery)
    for i in range(count):
        r,t=sqrt(wood.random()),wood.uniform(0,tau)
        u,v=a0*r*cos(t),b0*r*sin(t)
        flower(xyz(*move(x,d,turn,u,v),z),high*wood.uniform(.7,1.2),blooms[int((sin(1.7*u+x)+sin(2.3*v+.8*u+d)+2)*1.6)%len(blooms)])
    row.finish()


folk=Random(2611)
SKIN=['a36643','c1845a','ebad87','dca07a','875644']
HAIR=['49342a','322a23','c9a279','6b4a30','8f8a84','a8542f']
TOPS=['b05526','fff4da','456981','9c1323','efbb68','6fa3a8','e9e4da','d2603f','3e7d68','f0d9a8','7d5a8c','e58a9a','2f3f5e']
TROUSERS=['293445','443b3a','4a595f','594236','c9bda4','5b7a94','e4dccb']
CLOTHS=[('c8402f','fff1dc'),('2f7a5c','fff1dc'),('2f6d9a','f7efe0'),('efb23e','fff6e2'),('f4ead6','e2d2b4'),('d9732e','fff1dc'),('8a3350','f6e2d8')]
# Legs, trunk and arms in units of the body's height, looking along u.
POSES={
    'stand':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.04,.165,.47)]),
    'walk':([(0,.04,.48),(.13,.045,0)],(0,.46,.01,.81),[(0,.13,.79),(.1,.16,.49)]),
    'reach':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.17,.12,.6)]),
    'sit':([(0,.06,.06),(.24,.08,.2),(.41,.08,.02)],(0,.02,-.06,.39),[(-.05,.13,.37),(.14,.13,.17)]),
    'chair':([(0,.06,.27),(.25,.07,.27),(.26,.07,0)],(0,.25,-.03,.62),[(-.02,.13,.6),(.16,.12,.33)]),
    'ride':([(-.13,.05,.53),(.07,.06,.4),(-.02,.06,.13)],(-.14,.5,.04,.83),[(.02,.13,.8),(.21,.12,.57)])}


class Nook(city_parts):
    """Local axes inside a shared set of parts, scaled by k."""
    def __init__(self,into,x=0.,d=0.,z=0.,a=0.,k=1.3):
        super().__init__()
        self.into,self.o,self.k=into,(x,d,z),k
        self.scale=k*getattr(into,'scale',1.)
        self.c,self.s=cos(a)*k,sin(a)*k

    def add(self,vs,fs,m):
        x,d,z=self.o
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def person(f,u,v,w=0.,a=0.,pose='stand',h=.55,top=None,legs=None):
    g=Nook(f,u,v,w,a,h*folk.uniform(.93,1.07)/getattr(f,'scale',1.))
    leg,(x0,z0,x1,z1),(p,q)=POSES[pose]
    top,legs,skin=top or folk.choice(TOPS),legs or folk.choice(TROUSERS),folk.choice(SKIN)
    for s in (-1,1):
        k=s if pose=='walk' else 1
        for i,j in zip(leg,leg[1:]):
            g.tube((i[0]*k,i[1]*s,i[2]),(j[0]*k,j[1]*s,j[2]),.044,legs,n=4)
        g.tube((p[0],p[1]*s,p[2]),(q[0]*(-k if pose=='walk' else 1),q[1]*s,q[2]),.03,skin,n=3)
    t=Vector((x1-x0,0,z1-z0)).normalized()
    e=Vector((x1,0,z1))
    g.tube((x0,0,z0),e,.1,top,.122,n=6)
    g.tube(e+t*.01,e+t*.15,.06,skin,.075,n=5)
    g.tube(e+t*.125,e+t*.2,.084,folk.choice(HAIR),.05,n=5)


def child(f,u,v,w=0.,a=0.,pose='stand'):
    person(f,u,v,w,a,pose,folk.uniform(.3,.4))


def parasol(f,u,v,r,h,m,s=None,w=0.):
    f.vertical(u,v,w,w+h,.016,'e9e2d2',n=5)
    ring=[(u+r*cos(k*tau/8),v+r*sin(k*tau/8)) for k in range(9)]
    for k in range(8):
        p,q=ring[k],ring[k+1]
        c=m if k%2 else s or m
        f.face([(*p,w+h-.3*r),(*q,w+h-.3*r),(u,v,w+h+.03)],c)
        f.face([(*p,w+h-.3*r-.055),(*q,w+h-.3*r-.055),(*q,w+h-.3*r),(*p,w+h-.3*r)],c)


def table(f,u,v,a=0.,count=3,cloth='fbf3e2',seat='7c5233'):
    """A round table with four chairs."""
    g=Nook(f,u,v,0,a)
    g.vertical(0,0,0,.17,.017,'Iron',n=5)
    g.vertical(0,0,.165,.18,.15,cloth,n=9)
    g.vertical(.04,-.03,.18,.225,.017,'e8c26a',.021,n=5)
    for k in range(4):
        t=k*pi/2+.3
        q=Nook(g,.28*cos(t),.28*sin(t),0,t+pi,1.)
        q.block(0,0,.1,.12,.13,.014,seat)
        q.block(-.062,0,.18,.012,.13,.09,seat)
        q.block(0,0,.047,.02,.11,.094,seat)
        if k<count:
            person(q,-.01,0,0,0,'chair')


def seat(f,u,v,a,count=2,l=.72):
    """A park bench looking along +u."""
    g=Nook(f,u,v,0,a)
    g.block(0,0,.093,.13,l,.018,'8a5a35')
    g.block(-.075,0,.175,.018,l,.075,'80502f')
    for s in (-1,1):
        g.block(-.02,.4*l*s,.042,.12,.024,.084,'Iron')
    for k in range(count):
        person(g,-.01,(k-(count-1)/2)*.23+.03,0,folk.uniform(-.3,.3),'chair')


def bicycle(f,u,v,a,m,rider=True):
    g=Nook(f,u,v,0,a,.48)
    for x in (-.3,.3):
        archivolt(g,x,-.01,.2,.15,.15,.034,.02,'2b2d33',9,0,tau)
    for p,q in [((-.3,0,.2),(-.04,0,.18)),((-.04,0,.18),(-.14,0,.5)),((-.04,0,.18),(.23,0,.47)),
                ((-.13,0,.45),(.23,0,.47)),((.3,0,.2),(.2,0,.57)),((.2,-.12,.57),(.2,.12,.57))]:
        g.tube(p,q,.02,m,n=4)
    g.block(-.15,0,.51,.13,.07,.03,'2b2d33')
    if rider:
        person(f,u,v,0,a,'ride')


def dog(f,u,v,a=0.,m='8a5a34',k=.24):
    g=Nook(f,u,v,0,a,k)
    g.tube((-.4,0,.5),(.35,0,.56),.16,m,.18,n=6)
    for x in (-.32,.27):
        for y in (-.09,.09):
            g.tube((x,y,.48),(x+.02,y,0),.055,m,.04,n=3)
    g.tube((.34,0,.68),(.72,0,.76),.14,m,.07,n=5)
    g.tube((-.42,0,.6),(-.72,0,.86),.045,m,.02,n=3)


def bulbs(f,p,q,count,sag):
    """A string of bulbs that glow at night."""
    last=p
    for k in range(1,count+1):
        t=k/count
        now=tuple(i+(j-i)*t for i,j in zip(p,q))
        now=(*now[:2],now[2]-4*sag*t*(1-t))
        f.tube(last,now,.007,'Iron',n=3)
        if k<count:
            lathe(f,now[0],now[1],[(now[2]-.075,.014),(now[2]-.04,.038),(now[2]-.005,.014)],'Oil lamp',5)
        last=now


def park_lamp(x,d,z,h=1.75,power=0.):
    """A six-sided lantern on a slender post."""
    b=city_parts()
    lathe(b,0,0,[(0,.055*h),(.06*h,.05*h),(.07*h,.03*h),(.2*h,.024*h),(.22*h,.016*h),(.77*h,.013*h),(.785*h,.045*h),(.8*h,.045*h)],'Iron',6)
    lathe(b,0,0,[(.795*h,.044*h),(.925*h,.076*h)],'opal',6)
    lathe(b,0,0,[(.92*h,.09*h),(.935*h,.088*h),(.975*h,.026*h),(1.*h,.01*h)],'Iron',6)
    b.draw('Park lamp',x,d,z)
    if power:
        lamp('Park lamp',xyz(x,d,z+.84*h),power,h*.123,'ffc57f')


def willow(x,d,z,h,lean=0.):
    """A weeping willow whose strands hang almost to the water."""
    row=TreeSpan(x,d,z,greenery,boughs)
    X,D=x+lean*h*.5,d-.04*h
    boughs.tube((x,d,z-.05),(X,D,z+.5*h),.042*h,'Bark',.024*h,7)
    for j in range(30):
        a,w=2.4*j,h*.34*sqrt((j+.5)/30)
        c=X+w*cos(a),D+w*sin(a),z+h*(.92-.9*(w/h)**1.6)
        boughs.tube((X,D,z+.48*h),c,.013*h,'Bark',.004*h,4)
        spray(xyz(*c),.12*h,.09*h,willow_tint,10,.24)
    for j in range(116):
        a,w=2.4*j+wood.uniform(-.2,.2),h*wood.uniform(.13,.47)
        q=xyz(X+w*cos(a),D+w*sin(a),z+h*(.95-1.05*(w/h)**1.6))
        out,side=xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        tint=wood.choice(willow_tint)
        for i in range(wood.randint(7,12)):
            e=q-up*.056*h+out*wood.uniform(-.006,.012)*h+side*wood.uniform(-.01,.01)*h
            for s in (-1,1):
                t=e+side*s*.02*h-up*.03*h
                greenery.face([q,q.lerp(t,.5)-out*.006*h-side*.003*h,t,q.lerp(t,.5)+out*.006*h+side*.003*h],tint if i%3 else wood.choice(willow_tint))
            q=e
    row.finish()


busy=[]                                                   # built or planted places: x, d, radius


def free(x,d,r=.3):
    return all(hypot(x-u,d-v)>r+s for u,v,s in busy)


def carpet(q,f,z,m,nu=12,nv=5):
    """A patch painted on the ground. f maps the unit square to it."""
    for i in range(nu):
        for j in range(nv):
            q.face([(*f((i+a)/nu,(j+b)/nv),z) for a,b in ((0,0),(1,0),(1,1),(0,1))],m)


def oval(q,x,d,a0,b0,z,m,turn=0.,rough=0.,n=40):
    q.face([(*move(x,d,turn,a0*r*cos(t),b0*r*sin(t)),z) for t in (tau*k/n for k in range(n))
            for r in (1.+rough*(sin(3*t+x)+.6*sin(5*t+d)),)],m)


def bend(points,n=8):
    """A smooth line through the points."""
    line=[]
    for i in range(len(points)-1):
        a,b=points[i],points[i+1]
        o,e=points[max(0,i-1)],points[min(len(points)-1,i+2)]
        for k in range(n):
            t=k/n
            line.append(tuple(b1*t*t*(3-2*t)+a1*(1-t*t*(3-2*t))+(t*(1-t)**2*(b1-o1)-t*t*(1-t)*(e1-a1))*.5 for o1,a1,b1,e1 in zip(o,a,b,e)))
    return line+[points[-1]]


def trail(q,points,width,z,m,n=8,shift=0.):
    """A strip of paving along the points. Shift moves it to one side."""
    line=bend(points,n)
    edge=[]
    for i,(x,d) in enumerate(line):
        (a,b),(c,e)=line[max(0,i-1)],line[min(len(line)-1,i+1)]
        l=hypot(c-a,e-b)
        u,v=(b-e)/l,(c-a)/l                               # to the left of the way
        edge.append([(x+u*s,d+v*s,z) for s in (shift+width/2,shift-width/2)])
    for (a,b),(c,e) in zip(edge,edge[1:]):
        q.face([a,b,e,c],m)


def loft(g,sections,m,n=10):
    """A rounded body along u from sections of place, height, half width and half height."""
    rows=[[(u,ry*cos(tau*i/n),w+rz*sin(tau*i/n)) for i in range(n)] for u,w,ry,rz in sections]
    vs=[v for row in rows for v in row]
    faces=[(k+i,k+n+i,k+n+(i+1)%n,k+(i+1)%n) for k in range(0,len(vs)-n,n) for i in range(n)]
    g.add(vs,faces+[tuple(range(n)),tuple(reversed(range(len(vs)-n,len(vs))))],m)


def ball_of(g,u,v,w,r,m,n=8,flat=1.):
    lathe(g,u,v,[(w-r*flat,.12*r),(w-.72*r*flat,.7*r),(w-.1*r*flat,r),(w+.6*r*flat,.8*r),(w+r*flat,.1*r)],m,n)


# Limes behind the square, low enough for the city to show above them.
garden=Random(2854)
for j in range(17):
    x,d,z=site(-57.711,-64+j*8.713,.077)
    h=garden.uniform(2.4,3.5)
    if j%3!=1:
        linden(x,d,z,h,garden.uniform(.951,1.227))
for j in range(18):
    u=-39.471+j*6.113
    if not -37<u<-14 and j%4!=2:
        x,d,z=site(u,64.518,.187)
        linden(x,d,z,garden.uniform(2.6,3.9)-(.9 if u>14 else 0),garden.uniform(.794,1.071))
# On the left the book market and the university stay in view, on the right the red church.
for x,d,h in [(-33.1,2.4,4.),(-30.1,-6.8,3.6),(-27.4,-8.1,3.1),(-25.7,6.3,3.7),(-22.5,4.5,4.1),(-19.4,3.2,3.5),(-18.4,-1.,3.3),(-35.8,-10.2,3.8),(-22.3,-9.9,2.9),(-28.2,-20.4,3.4),(-34.9,-20.5,3.6),
              (17.5,8.,3.2),(19.2,5.3,3.4),(30.1,5.6,3.),(32.7,7.1,4.),(28.8,-2.,3.6),(25.1,-3.2,3.4)]:
    tree(x,d,.03,h,(linden_tint,plane_tint,chestnut_tint)[round(3*x)%3],1.,42,10,.34)
for u,h in ((-43.4,2.7),(-23.9,3.),(-4.8,2.6),(16.9,2.8),(38.6,2.4)):
    x,d,_=site(u,-66.4,0)
    tree(x,d,.03,h,(linden_tint,plane_tint)[round(h*10)%2],1.,42,10,.34)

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

group('23  •  Gardens in front of the square')
surface('Mown lawn','9cb557',.9,texture=('70913f',(.9,1.1,1.),.02))
surface('Meadow','a9bf62',.9,texture=('7d9c49',(1.7,1.3,1.),.02))
surface('Promenade','e3c8a3',.86,texture=('ccaf8a',(2.1,1.7,2.),.01))
surface('Garden walk','d8bd97',.9,texture=('bfa27c',(2.6,2.1,2.),.02))
surface('Market setts','d9bf9e',.88,texture=('b89c7c',(3.1,2.7,2.),.02))
surface('Tram bed','d3a552',.7,texture=('a87f36',(4.1,3.7,2.),.02))
surface('Rail','4d4642',.42,.6)
surface('Fine sand','efd7a6',.95,texture=('dcbf8a',(2.,2.,2.),.02))
surface('Pond','5f97a8',.12,.1,('3f7485',(1.4,1.9,1.),.004),.05)
tram0=site(126.,0.,0.)[:2]                               # the boulevard with the tram
side=angle+pi/2


def rail(t,w=0.):
    """The boulevard with the tram: t runs up the street, w towards the viewer."""
    return move(*tram0,side,t,-w)


turf,meadow,flag,gravel,setts='Mown lawn','Meadow','Promenade','Garden walk','Market setts'
city_paving(material(flag),1.05,.62,.05)
city_paving(material(setts),.42,.3,angle)
city_bond(material('Tram bed'))
fx,fd=2.2,-29.3                                           # the fountain
route=[(-.4,-113.),(-1.9,-98.),(-3.1,-81.),(-2.5,-64.),(-.7,-50.),(1.2,-39.),(2.2,-29.3),(2.1,-15.9)]
path=bend(route,12)


def way(d):
    """Middle of the promenade that leads from the lower edge to the cathedral."""
    return float(np.interp(d,[q[1] for q in path],[q[0] for q in path]))


def edge(x,w):
    """The boulevard's distance at x, on the line w beside the rails."""
    return rail((x-tram0[0]-w*sin(side))/cos(side),w)[1]


p=city_parts()
for x0,x1,low,n,k in [(-40.,-15.6,lambda x:edge(x,14.4),12,5),(-15.6,13.4,lambda x:-113.,14,24),(13.4,16.8,lambda x:-59.,3,8)]:
    def mown(u,v):
        x=x0+(x1-x0)*u
        return x,low(x)+(edge(x,2.95)-low(x))*v
    carpet(p,mown,.004,turf,n,k)
carpet(p,lambda u,v:(13.4+9.*u,-89.5+12.*v),.004,turf,4,4)
carpet(p,lambda u,v:site(57.4+58.2*v,-100.+111.*u,0)[:2],.004,turf,20,8)                # between the two streets
carpet(p,lambda u,v:site(5.8+51.6*v,-99.6+35.*u,0)[:2],.004,turf,6,8)
carpet(p,lambda u,v:site(86.+29.6*v,-142.+42.*u,0)[:2],.004,turf,6,4)
# Lighter grass in the clearings.
for x,d,a0,b0,t in [(-9.8,-71.2,3.6,2.,.1),(3.6,-65.4,3.6,2.4,.15),(2.6,-72.4,2.,1.6,-.1),(-12.6,-55.6,3.,1.7,.4),(-5.4,-37.2,3.6,2.,.5),
                    (10.6,-22.4,3.4,2.4,.5),(-5.8,-29.6,3.2,2.6,.3),(9.9,-45.6,3.6,1.7,.5),(-9.2,-22.4,3.2,2.2,.6)]:
    oval(p,x,d,a0,b0,.008,meadow,t,.05)
# Side paths.
for points,width,z in [([(-1.6,-51.4),(-5.2,-55.6),(-9.8,-57.2),(-14.6,-60.6),(-20.4,-61.4),(-29.,-65.8),(-41.,-73.)],1.25,.012),
                       ([(-1.4,-53.6),(3.2,-55.),(8.4,-53.4),(13.4,-54.2),(18.,-57.)],1.25,.012),
                       ([(-2.8,-75.6),(-8.6,-75.9),(-13.,-73.8),(-15.4,-67.6),(-14.6,-60.6)],1.15,.016),
                       ([(-2.8,-75.6),(3.2,-76.3),(8.4,-75.6),(13.,-72.),(13.6,-63.),(12.6,-54.4)],1.15,.016),
                       ([(-3.4,-30.4),(-7.6,-33.4),(-12.2,-34.4)],1.2,.012),([(7.8,-28.4),(11.4,-25.2),(15.6,-22.6)],1.2,.016)]:
    trail(p,points,width,z,gravel)
oval(p,14.6,-22.8,4.1,2.7,.024,flag,.5,.03)               # café
oval(p,-8.5,-61.2,3.,3.,.02,gravel)                        # bandstand
oval(p,7.7,-70.9,3.1,2.05,.012,'Granite stair',.12,.05)    # pond
oval(p,7.7,-70.9,2.85,1.82,.016,'Pond',.12,.05)
oval(p,-22.6,-65.3,3.6,2.4,.016,'Fine sand',.35,.04)       # playground
carpet(p,lambda u,v:site(57.4+5.4*v,-48.+58.*u,0)[:2],.012,'Walk',12,1)                # icons and lace are sold along the street
carpet(p,lambda u,v:(lambda d:(way(d)-9.4+18.8*u,d))(-113.+34.8*v),.012,setts,10,16)   # the market at the lower edge
# The promenade, a field of large slabs between two bands of yellow brick.
trail(p,route[:6],4.7,.02,flag,12)
for s in (-1,1):
    trail(p,route[:6],.42,.024,'Yellow brick',12,2.12*s)
    trail(p,route[:6],.1,.028,'Granite',12,1.87*s)
trail(p,route[5:],3.9,.016,flag,8)
# The round place of the fountain.
for r,z,m in [(6.3,.024,'Granite'),(6.1,.028,flag),(5.05,.032,'Yellow brick'),(4.55,.036,'Granite'),(4.4,.04,flag)]:
    oval(p,fx,fd,r,r,z,m,n=64)
for k in range(16):
    t=tau*(k+.5)/16
    p.face([(fx+r*cos(t)-s*.07*sin(t),fd+r*sin(t)+s*.07*cos(t),.044) for r,s in ((3.2,-1),(4.4,-1),(4.4,1),(3.2,1))],'Granite')
# The boulevard in glazed yellow bricks with the tram in the middle.
for w,b,z,m in [(-2.35,1.2,.032,'Walk'),(2.35,1.2,.032,'Walk'),(0.,3.5,.036,'Yellow brick'),(-1.75,.13,.04,'Granite stair'),(1.75,.13,.04,'Granite stair'),(0.,2.1,.04,'Tram bed')]:
    carpet(p,lambda u,v:rail(-88.+128.*u,w+b*(.5-v)),z,m,32,1)
for w in (-.68,-.36,.36,.68):
    carpet(p,lambda u,v:rail(-88.+128.*u,w+.05*(.5-v)),.044,'Rail',32,1)
for k in range(11):                                       # zebra where the promenade meets the tram
    t=(way(-41.6)-tram0[0])/cos(side)-1.9+.38*k
    carpet(p,lambda u,v:rail(t+.2*u,1.68-3.36*v),.048,'Ivory marble',1,1)
p.draw('Ground cover • gardens',0,0,0)

# Limes and chestnuts stand in groups at the edges and leave the middle open.
for x,d,h,tint,w in [(-11.2,-38.6,4.2,chestnut_tint,1.),(-13.4,-41.6,3.6,linden_tint,1.),(-8.9,-40.9,3.1,plane_tint,1.),                           # by the houses beside the square
                     (17.4,-15.4,3.1,linden_tint,1.),(18.9,-18.6,3.6,chestnut_tint,1.),(15.9,-13.4,2.6,plane_tint,1.),
                     (-15.6,-57.4,4.3,linden_tint,1.),(-13.6,-54.8,3.5,plane_tint,1.),(-17.3,-60.6,3.8,chestnut_tint,1.),                        # behind the bandstand
                     (-13.2,-71.2,4.5,chestnut_tint,1.),(-15.3,-74.8,3.9,linden_tint,1.),(-11.9,-74.4,3.2,plane_tint,1.),
                     (-13.7,-86.2,4.2,linden_tint,1.),(-14.8,-90.4,4.8,chestnut_tint,1.),(-12.9,-95.2,4.,plane_tint,1.),
                     (13.8,-50.6,3.9,chestnut_tint,1.),(15.6,-47.4,3.3,linden_tint,1.),(14.6,-56.8,4.2,linden_tint,1.),
                     (15.4,-80.4,4.3,linden_tint,1.),(18.7,-82.8,4.,plane_tint,1.),(17.2,-87.2,4.7,chestnut_tint,1.),(20.6,-79.4,3.5,linden_tint,1.),
                     (11.4,-88.4,4.1,plane_tint,1.),(12.2,-93.2,4.7,linden_tint,1.),(10.7,-97.4,3.7,chestnut_tint,1.),
                     (-20.9,-58.6,3.9,linden_tint,1.),(-25.8,-61.4,4.5,plane_tint,1.),(-24.6,-70.6,4.5,chestnut_tint,1.),(-19.4,-69.6,4.4,linden_tint,1.),(-28.8,-70.4,4.,linden_tint,1.)]:
    tree(x,d,0,h,tint,w)
for t in (-62,-55,-48,-41,-34.5):                         # young limes along the boulevard
    x,d=rail(t,-2.6)
    tree(x,d,0,wood.uniform(2.3,2.8),linden_tint if t%2 else plane_tint,.95,34,9,.36)
for t in (6.,12.,18.,24.):
    x,d=rail(t,-2.6)
    tree(x,d,0,wood.uniform(2.3,2.8),linden_tint,.95,24,9,.36)
willow(11.,-69.2,0,4.7,-.12)
# Lilac and roses in bush form below the trees.
for x,d,r,bloom in [(-12.2,-53.8,.55,17),(-16.4,-63.2,.6,17),(-10.2,-42.2,.5,18),(-12.6,-37.2,.55,17),(15.9,-52.4,.6,17),(12.9,-48.6,.5,16),(15.7,-59.4,.6,18),(13.1,-82.2,.6,17),(16.4,-84.6,.6,16),
                    (-12.2,-88.4,.55,17),(-13.9,-93.,.6,18),(-22.8,-59.4,.6,17),(-27.2,-68.6,.7,16),(-21.4,-71.2,.6,17),(16.6,-16.8,.5,17),(19.8,-15.6,.5,18),(12.9,-90.6,.55,17),(-14.2,-69.2,.55,18)]:
    bush(x,d,0,r,bloom=bloom)

group('24  •  The round fountain')
p=city_parts()
for r,a,b,m in [(3.1,0,.12,'Granite stair'),(2.84,.1,.36,'Granite'),(2.92,.35,.42,'Ivory marble'),(2.64,.36,.432,'Езеро')]:
    p.vertical(0,0,a,b,r,m,n=48)
lathe(p,0,0,[(.43,.66),(.58,.54),(.68,.3),(1.02,.22),(1.12,.5),(1.26,.98),(1.34,1.06),(1.39,1.04)],'Ivory marble',20)
p.vertical(0,0,1.3,1.396,.97,'Езеро',n=20)
lathe(p,0,0,[(1.38,.24),(1.7,.14),(1.8,.3),(1.9,.53),(1.95,.51)],'Ivory marble',14)
# A bronze dancer on the upper bowl.
lathe(p,0,0,[(1.94,.12),(2.0,.05),(2.22,.05),(2.24,.21),(2.42,.09),(2.6,.105),(2.68,.045),(2.72,.075),(2.8,.07),(2.84,.02)],'Hammered bronze',9)
for s in (-1,1):
    p.tube((.09*s,0,2.63),(.26*s,-.03,2.78),.026,'Hammered bronze',.02,5)
    p.tube((.26*s,-.03,2.78),(.17*s,-.02,3.0),.02,'Hammered bronze',.014,5)
for i in range(22):                                       # jets from the rim and a veil round the bowl
    t=tau*i/22
    c,s=cos(t),sin(t)
    def drop(q):
        return (c*(2.5-1.15*q),s*(2.5-1.15*q),.43+q*(1.-q)*4.3)
    for j in range(5):
        p.tube(drop(j/5),drop((j+1)/5),.021,'cfe6ea',n=4)
    if i%2:
        p.tube((1.05*c,1.05*s,1.37),(1.17*c,1.17*s,1.1),.024,'cfe6ea',n=3)
        p.tube((1.17*c,1.17*s,1.1),(1.24*c,1.24*s,.43),.024,'cfe6ea',n=3)
for i in range(12):
    t=tau*(i+.5)/12
    p.vertical(2.2*cos(t),2.2*sin(t),.4,.46,.06,'Oil lamp',n=6)
p.draw('Round fountain',fx,fd,.04)
busy.append((fx,fd,3.4))

f=city_parts()
for k in range(12):                                       # benches look at the water
    t=tau*(k+.5)/12
    if abs(cos(t))<.3 or 2.9<t<3.6 or t>6. or t<.3:
        continue
    x,d=fx+5.55*cos(t),fd+5.55*sin(t)
    seat(f,x,d,t+pi,folk.choice([1,2,2,3]))
    busy.append((x,d,.6))
for k in range(13):                                       # others sit on the rim
    t=tau*k/13+folk.uniform(-.1,.1)
    person(f,fx+2.95*cos(t),fd+2.95*sin(t),.16,t,'chair')
f.draw('Fountain • guests',0,0,0)
# Roses round the place and along its approach.
for a,b,tones in [(.42,1.3,(14,20,18)),(1.84,2.86,(18,21,16)),(3.52,4.36,(14,18,20)),(5.06,6.02,(16,21,18))]:
    n=round(120*(b-a))
    row=TreeSpan(fx,fd,0,greenery)
    for k in range(n):
        t,r=a+(b-a)*(k+wood.random())/n,6.95+wood.uniform(-.38,.38)
        flower(xyz(fx+r*cos(t),fd+r*sin(t),0),wood.uniform(.22,.36),tones[int(9*t+2*(r>6.95))%3])
    row.finish()


def lion(x,d,a,k=1.):
    """A stone lion at rest on a high plinth, its head raised."""
    p=city_parts()
    g=Nook(p,0,0,0,0,k)
    for w,l,z0,z1,m in [(3.3,1.75,0,.14,'Granite stair'),(3.05,1.5,.14,.26,'Granite stair'),(2.72,1.18,.26,.98,'Granite'),(2.9,1.34,.98,1.12,'Ivory marble')]:
        g.block(0,0,(z0+z1)/2,w,l,z1-z0,m)
    g.block(0,-.6,.62,1.2,.03,.4,'Hammered bronze')
    b=Nook(g,0,0,1.12,0,1.)
    m,mane='Pale stone','Warm marble'
    loft(b,[(-1.12,.36,.05,.06),(-1.02,.4,.26,.27),(-.72,.44,.35,.38),(-.2,.42,.3,.34),(.3,.52,.33,.42),(.62,.62,.32,.46),(.8,.66,.12,.2)],m,12)
    for s in (-1,1):
        g2=Nook(b,0,.3*s,0,0,1.)
        loft(g2,[(-1.02,.24,.05,.1),(-.8,.3,.14,.27),(-.5,.3,.15,.29),(-.24,.18,.1,.16),(-.1,.09,.08,.08),(.06,.07,.05,.05)],m,8)
        loft(g2,[(.36,.4,.08,.16),(.52,.24,.12,.22),(.8,.11,.1,.11),(1.24,.09,.1,.09),(1.34,.07,.05,.05)],m,8)
    loft(b,[(.3,.86,.12,.2),(.42,.88,.36,.46),(.62,.92,.42,.52),(.8,.96,.36,.44),(.92,.98,.24,.3)],mane,12)
    for i in range(14):                                   # locks of the mane
        t=tau*i/14
        b.tube((.66,.36*cos(t),.93+.44*sin(t)),(.44,.45*cos(t),.88+.55*sin(t)),.1,mane,.02,5)
    loft(b,[(.8,1.02,.2,.24),(.98,1.04,.2,.22),(1.1,.99,.14,.16),(1.24,.95,.12,.12),(1.29,.94,.06,.06)],m,9)
    b.block(1.26,0,1.02,.07,.09,.05,'Aged bronze')
    for s in (-1,1):
        b.tube((.82,.17*s,1.2),(.8,.22*s,1.33),.06,m,.02,5)
        b.block(1.13,.09*s,1.09,.03,.045,.03,'Aged bronze')
    last=(-1.08,0,.4)
    for q in [(-1.24,.16,.2),(-1.1,.42,.08),(-.7,.56,.06),(-.4,.58,.1)]:
        b.tube(last,q,.05,m,n=5)
        last=q
    b.tube(last,(-.24,.58,.14),.09,mane,.03,6)
    p.draw('Stone lion',x,d,0,a)
    busy.append((x,d,1.9*k))


lion(-6.4,-30.6,-.42,.95)
drift(-6.4,-32.1,0,1.7,.32,-.42,70,(14,20),.26)
f=city_parts()
for u,v,a in ((-2.2,-.7,.4),(-2.5,-.2,.2),(2.3,-1.,2.4)):
    person(f,-6.4+u,-30.6+v,0,a)
child(f,-4.6,-31.9,0,2.2)
f.draw('Lion • visitors',0,0,0)

group('25  •  The old tram and the bus')


def rail_car(p,u0,l,low,high,line,roof,w=.84,doors=(-.32,.3),n=9,top=1.16):
    """A coach body with rounded ends along u. Skirt in one colour, windows in the other."""
    g=Nook(p,u0,0,0,0,1.)
    def ring(z,k,e):
        a,b=l/2-e,w/2*k
        return [(a-.34,-b,z),(a-.08,-.62*b,z),(a,-.2*b,z),(a,.2*b,z),(a-.08,.62*b,z),(a-.34,b,z),
                (-a+.34,b,z),(-a+.08,.62*b,z),(-a,.2*b,z),(-a,-.2*b,z),(-a+.08,-.62*b,z),(-a+.34,-b,z)]
    rings(g,[ring(.17,.97,.03),ring(.2,1.,0.),ring(.56,1.,0.)],low)
    rings(g,[ring(.555,1.03,-.015),ring(.61,1.03,-.015)],line)
    rings(g,[ring(.6,1.,0.),ring(1.,.985,.02)],high)
    rings(g,[ring(.995,1.04,-.02),ring(1.05,1.04,-.02),ring(top-.02,.8,.12),ring(top+.03,.5,.3)],roof)
    g.block(0,0,.09,l-.7,w*.72,.17,'Deep bronze')
    for s in (-1,1):
        for u in (-l*.29,l*.29):
            for e in (-.2,.2):
                g.tube((u+e,s*w*.38,.13),(u+e,s*w*.47,.13),.125,'Iron',n=10)
        for i in range(n):
            u=(i-(n-1)/2)*(l-.86)/n
            door=any(abs(u/l-q)<.045 for q in doors)
            h,z=(.62,.6) if door else (.27,.8)
            g.block(u,s*.5*w,z,(l-.86)/n*.8,.03,h+.045,line if door else roof)
            g.block(u,s*.505*w,.8,(l-.86)/n*.66,.034,.25,'Honey glass' if (i+(s>0))%3 else 'Smoke glass')
        for y in (-.2,.2):
            g.block(s*(l/2-.012),y*w*.82,.8,.05,w*.27,.27,'Smoke glass')
        g.block(s*(l/2+.004),0,.97,.05,.36,.09,'Oil lamp')
        g.tube((s*(l/2-.03),0,.42),(s*(l/2+.035),0,.42),.075,line,n=10)
        g.tube((s*(l/2+.02),0,.42),(s*(l/2+.045),0,.42),.055,'Oil lamp',n=10)
        g.block(s*(l/2+.02),0,.2,.1,w*.6,.07,'Iron')
    return g


GREEN,YELLOW='3f7a45','f3c64a'
p=city_parts()
g=rail_car(p,0,4.1,GREEN,YELLOW,'f8eed2','efe6d0')
for s in (-1,1):                                          # a pantograph on the roof of the motor car
    for a,b in (((-.35,.16*s,1.2),(.1,.2*s,1.44)),((.1,.2*s,1.44),(-.2,.16*s,1.72))):
        g.tube(a,b,.016,'Iron',n=4)
g.tube((-.2,-.34,1.73),(-.2,.34,1.73),.02,'Iron',n=5)
g.block(.7,0,1.24,.9,.3,.07,'b9b1a0')
rail_car(p,-4.05,3.5,GREEN,YELLOW,'f8eed2','efe6d0',n=8,doors=(-.18,.18))
p.tube((-2.4,0,.24),(-2.,0,.24),.035,'Iron',n=5)
p.draw('Old tram',*rail(-11.4,-.52),.044,side)
p=city_parts()                                            # a bus of the sixties at its stop
g=rail_car(p,0,3.3,'b8362e','f6ead0','f6ead0','f6ead0',.9,(-.36,.12),8,1.2)
for s in (-1,1):
    g.block(0,.505*.9*s,.42,3.,.02,.05,'f6ead0')
p.draw('Old bus',*rail(-31.6,.95),.04,side+pi)

f=city_parts()                                            # the wire above the rails, on slender poles
for k,t in enumerate(range(-66,34,9)):
    for s in (-1,1):
        x,d=rail(t,2.62*s)
        lathe(f,x,d,[(0,.07),(.3,.05),(.34,.03),(2.18,.022),(2.22,.045),(2.26,.01)],'Iron',6)
    f.tube((*rail(t,-2.62),2.1),(*rail(t,2.62),2.1),.009,'Iron',n=3)
for s in (-.52,.52):
    for k in range(11):
        f.tube((*rail(-66+9*k,s),2.03),(*rail(-57+9*k,s),2.03),.0075,'Iron',n=3)
# The stop, with people waiting.
x,d=rail(-26.6,-2.55)
g=Nook(f,x,d,.032,side,1.)
g.block(0,.2,.55,2.,.03,.8,'Smoke glass')
for u in (-1.,0,1.):
    g.block(u,.2,.55,.05,.05,1.1,GREEN)
g.block(0,0,1.12,2.2,.62,.05,YELLOW)
g.block(0,.08,.2,1.5,.2,.04,'8a5a35')
for u in (-.55,-.2,.45):
    person(g,u,.08,0,-pi/2,'chair')
for u in (1.3,1.55,-1.35,-1.6,.1):
    person(g,u,-.1,0,-pi/2+folk.uniform(-.7,.7))
for t,w,pose in ((-34.6,-2.4,'walk'),(-36.2,2.5,'walk'),(-38.9,-2.3,'walk'),(-16.8,-2.4,'walk'),(-14.2,2.4,'walk'),(-13.7,2.5,'walk'),(-9.8,-2.4,'walk'),(-8.6,2.4,'walk'),(-19.6,2.4,'walk'),(-42.4,2.4,'walk'),(-43.,2.5,'walk'),(-51.,-2.3,'walk')):
    person(f,*rail(t,w),.032,side+folk.choice([0,pi])+folk.uniform(-.2,.2),pose)
for t,w,tone in ((-29.9,2.36,'2f6b52'),(-6.4,-2.36,'2f6b52')):  # advertising pillars
    x,d=rail(t,w)
    lathe(f,x,d,[(.03,.27),(.16,.27),(.18,.22),(1.12,.22),(1.13,.29),(1.2,.3),(1.3,.24),(1.42,.09),(1.52,.02)],tone,10)
    for k in range(6):
        a=-pi/2+.62*(k-2.5)
        f.block(x+.222*cos(a),d+.222*sin(a),.44+.36*(k%2),.02,.02,.02,tone)
        c,s=cos(a),sin(a)
        f.face([(x+.232*c-e*.075*s,d+.232*s+e*.075*c,z) for e,z in ((-1,.28+.4*(k%2)),(1,.28+.4*(k%2)),(1,.62+.4*(k%2)),(-1,.62+.4*(k%2)))],('f3d27a','c8573f','8fb6c4','f6ead0','d9a441','7d5a8c')[k])
f.draw('Boulevard • stop',0,0,0)

group('26  •  Bandstand, chess and pond')
def bandstand(x,d,r=2.05,z=.46):
    p=city_parts()
    e=pi/8
    lathe(p,0,0,[(0,1.13*r),(.1,1.13*r)],'Granite stair',8,e)
    lathe(p,0,0,[(.1,1.07*r),(z-.07,1.07*r)],'Pale stone',8,e)
    lathe(p,0,0,[(z-.07,1.12*r),(z,1.12*r)],'Granite stair',8,e)
    for j in range(3):
        p.block(0,-1.16*r-.12*(2-j),.075+.13*j,1.5,.26,.15,'Granite stair')
    top=z+1.72
    for i in range(8):
        a,b=e+tau*i/8,e+tau*(i+1)/8
        c,s=r*cos(a),r*sin(a)
        lathe(p,c,s,[(z,.075),(z+.12,.075),(z+.16,.04),(top-.16,.034),(top-.05,.075),(top,.08)],'Ivory marble',7)
        u,v=r*cos(b),r*sin(b)
        g=Nook(p,(c+u)/2,(s+v)/2,0,atan2(v-s,u-c),1.)
        l=hypot(u-c,v-s)
        archivolt(g,0,-.02,top-.36,.44*l,.3,.05,.04,'Ivory marble',8)
        if i!=5:                                          # the railing leaves the steps open
            for w,h in ((z+.07,.03),(z+.36,.045)):
                g.block(0,0,w,l-.1,.03,h,'2f6b52')
            for k in range(8):
                g.block((k-3.5)*l/8.6,0,z+.21,.02,.02,.27,'2f6b52')
    lathe(p,0,0,[(top-.02,1.13*r),(top+.1,1.2*r),(top+.16,1.2*r)],'Ivory marble',8,e)
    lathe(p,0,0,[(top+.15,1.17*r),(top+.32,.9*r),(top+.56,.62*r),(top+.82,.42*r)],'Oxidised copper',8,e)
    lathe(p,0,0,[(top+.8,.36*r),(top+1.06,.36*r)],'Ivory marble',8,e)
    lathe(p,0,0,[(top+1.05,.46*r),(top+1.2,.42*r),(top+1.42,.27*r),(top+1.62,.08*r)],'Oxidised copper',8,e)
    lathe(p,0,0,[(top+1.6,.05),(top+1.7,.085),(top+1.78,.03),(top+2.05,.012)],'Gilding',8)
    for i in range(24):                                   # bulbs under the eaves
        t=tau*i/24
        k=1.17*r*cos(pi/8)/cos((t+pi/8)%(pi/4)-pi/8)
        lathe(p,k*cos(t),k*sin(t),[(top-.1,.015),(top-.06,.04),(top-.02,.015)],'Oil lamp',5)
    p.draw('Bandstand',x,d,0)
    busy.append((x,d,1.3*r))
    return z


bx,bd_=-8.5,-61.2
floor=bandstand(bx,bd_)
f=city_parts()
gold='Gilding'
band=[(-1.25,-.35,4),(-.9,-.75,0),(-.32,-1.,1),(.32,-1.,0),(.9,-.75,1),(1.25,-.3,2),(-.75,.15,2),(-.2,-.2,3),(.35,-.15,3),(.85,.25,5)]
for x,y,kind in band:                                     # a brass band in blue with white caps
    g=Nook(f,bx+x,bd_+y+.25,floor,-pi/2-.5*x,1.25)
    person(g,0,0,0,0,'reach',.55,'2b4a86','2b4a86')
    lathe(g,.01,0,[(.415,.05),(.445,.055),(.45,.02)],'f7f2e6',7)
    if kind==0:                                           # trumpet
        g.tube((.07,0,.33),(.25,0,.34),.012,gold,n=4)
        g.tube((.23,0,.34),(.31,0,.345),.014,gold,.05,n=7)
    elif kind==1:                                         # trombone
        g.tube((.06,.02,.33),(.38,.02,.29),.011,gold,n=4)
        g.tube((.12,-.04,.34),(.28,-.04,.32),.012,gold,.06,n=7)
    elif kind==2:                                         # horn
        archivolt(g,.12,-.02,.25,.055,.055,.022,.03,gold,9,0,tau)
        g.tube((.1,-.06,.22),(.02,-.12,.2),.02,gold,.065,n=7)
    elif kind==3:                                         # tuba
        g.tube((.12,.02,.13),(.1,.05,.4),.055,gold,.07,n=7)
        g.tube((.1,.05,.4),(.13,.06,.55),.055,gold,.14,n=9)
    elif kind==4:                                         # kettle drum
        g.tube((.2,0,.1),(.2,0,.28),.13,'c98a3c',.15,n=10)
        g.vertical(.2,0,.28,.29,.145,'f7f2e6',n=10)
    else:                                                 # bass drum
        g.tube((.17,-.07,.24),(.17,.07,.24),.17,'b8362e',n=12)
        g.tube((.17,.071,.24),(.17,.08,.24),.15,'f7f2e6',n=12)
person(f,bx,bd_-1.5,floor,pi/2,'reach',top='25304a',legs='25304a')
for j in range(4):                                        # rows of chairs in the grass
    r=4.15+.78*j
    n=9+2*j
    for i in range(n):
        t=-pi/2+(i-(n-1)/2)*.8/r
        if folk.random()<.86 and bx+r*cos(t)<way(bd_+r*sin(t))-3.6:
            g=Nook(f,bx+r*cos(t),bd_+r*sin(t),0,t+pi,1.25)
            g.block(0,0,.14,.17,.17,.02,'f3ead6')
            g.block(-.085,0,.2,.018,.17,.045,'f3ead6')
            g.block(0,0,.07,.03,.14,.13,'Iron')
            if folk.random()<.88:
                (child if folk.random()<.12 else person)(g,-.01,0,0,folk.uniform(-.2,.2),'chair')
for x,d,a in ((-12.3,-62.6,-.1),(-12.6,-63.1,.1),(-13.,-64.6,.4),(-11.8,-59.4,-.6),(-5.6,-59.,3.6),(-13.4,-66.2,.5),(-13.1,-66.8,.7)):
    person(f,x,d,0,a)
busy.append((bx,-66.4,4.4))
f.draw('Bandstand • band and listeners',0,0,0)

# Chess under the chestnuts: stone tables, and a board as large as a room.
f=city_parts()
qx,qd,qa=7.8,-58.2,.2
g=Nook(f,qx,qd,0,qa,1.)
g.block(0,0,.03,3.5,3.5,.06,'Granite stair')
for i in range(8):
    for j in range(8):
        g.block((i-3.5)*.4,(j-3.5)*.4,.066,.4,.4,.012,'f3e6cc' if (i+j)%2 else '5a4a42')
shapes={'p':[(0,.12),(.05,.12),(.09,.06),(.24,.045),(.27,.08),(.33,.085),(.38,.03)],
        'r':[(0,.14),(.07,.14),(.12,.09),(.34,.085),(.37,.12),(.47,.12)],
        'n':[(0,.14),(.07,.14),(.12,.08),(.26,.07),(.4,.12),(.5,.04)],
        'b':[(0,.14),(.07,.14),(.12,.07),(.36,.05),(.4,.09),(.5,.08),(.6,.02)],
        'q':[(0,.15),(.08,.15),(.13,.08),(.48,.055),(.52,.1),(.62,.13),(.66,.05),(.7,.03)],
        'k':[(0,.15),(.08,.15),(.13,.09),(.52,.06),(.56,.11),(.68,.13),(.72,.04),(.82,.035)]}
men=[(0,0,'r'),(2,0,'b'),(3,1,'q'),(6,0,'k'),(5,0,'r'),(5,2,'n'),(0,1,'p'),(1,2,'p'),(3,3,'p'),(5,1,'p'),(6,1,'p'),(7,2,'p'),(4,3,'b')]
for tone,flip in (('fbf2de',0),('6b2f28',1)):
    for i,j,m in men:
        i,j=(7-i if m in 'bn' else i,7-j) if flip else (i,j)
        lathe(g,(i-3.5)*.4,(j-3.5)*.4,[(.07+h,r) for h,r in shapes[m]],tone,7)
person(g,-.15,-1.32,.07,pi/2,'reach')
person(g,.3,2.15,0,-pi/2)
for k in range(9):
    t=(.15,.6,1.2,1.9,2.4,2.9,3.4,5.7,6.1)[k]
    person(g,2.35*cos(t),2.35*sin(t),0,t+pi)
busy.append((qx,qd,2.7))
for k,(x,d,a) in enumerate([(3.9,-57.4,.3),(3.7,-60.2,-.2),(11.6,-59.2,.1),(11.2,-62.,.4),(6.4,-62.8,.1)]):
    g=Nook(f,x,d,0,a)
    g.block(0,0,.09,.2,.2,.18,'Granite')
    g.block(0,0,.19,.36,.36,.025,'Ivory marble')
    for i in range(4):
        for j in range(4):
            if (i+j)%2:
                g.block(-.12+.08*i,-.12+.08*j,.2045,.078,.078,.004,'5a4a42')
        g.vertical(-.11+.07*i,.07*(-1)**(i//2),.204,.25,.017,'fbf2de' if i%2 else '6b2f28',.006,n=5)
    for s in (-1,1):
        g.block(.35*s,0,.05,.15,.18,.1,'Granite')
        person(g,.35*s,0,.02,pi/2*(1+s),'chair')
    for i in range((3,1,2,2,2)[k]):
        t=.8+i*.85+k
        person(g,.62*cos(t),.55*sin(t),0,t+pi)
    busy.append((x,d,1.))
for x,d,a,n in ((6.6,-54.6,-pi/2,2),(10.6,-54.7,-pi/2,3),(12.9,-57.2,pi,1)):
    seat(f,x,d,a,n)
    busy.append((x,d,.6))
f.draw('Chess players',0,0,0)

# The pond below the willow.
f=city_parts()
px,pd=7.7,-70.9
for k in range(34):
    t=tau*k/34+folk.uniform(-.06,.06)
    u,v=move(px,pd,.12,3.*cos(t),1.95*sin(t))
    r=folk.uniform(.1,.24)
    lathe(f,u,v,[(-.03,r),(.55*r,.92*r),(1.05*r,.4*r)],folk.choice(['Granite','Pale stone','Granite stair']),6,folk.uniform(0,1))
for x,d,a,k,m in ((6.7,-70.7,.4,1.3,'fbf7ec'),(7.5,-71.2,.7,1.3,'fbf7ec'),(8.7,-70.3,2.6,.8,'7a5a3c'),(9.,-70.7,2.4,.75,'5f7a46'),(9.3,-70.4,2.7,.55,'8a6a48')):
    g=Nook(f,x,d,.016,a,k)                                # two swans and some ducks
    loft(g,[(-.24,.1,.02,.03),(-.14,.08,.08,.07),(.02,.07,.1,.09),(.13,.08,.06,.07),(.18,.09,.02,.03)],m,8)
    h=.34 if m=='fbf7ec' else .17
    g.tube((.14,0,.09),(.17,0,h),.028,m,.022,n=5)
    g.tube((.15,0,h),(.23,0,h+.01),.034,m,.026,n=5)
    g.tube((.23,0,h+.005),(.29,0,h-.01),.018,'e8902e',.006,n=4)
for x,d,a,n in ((4.2,-70.3,.1,2),(5.5,-68.3,-1.1,1),(8.1,-73.8,pi/2,2),(11.3,-73.,2.3,2)):
    seat(f,x,d,a,n)
    busy.append((x,d,.6))
for x,d,a in ((4.8,-72.3,.4),(5.2,-72.8,.7)):
    child(f,x,d,0,a,'reach')
person(f,4.6,-73.,0,.6)
f.draw('Pond • swans and guests',0,0,0)
q=city_parts()
for k in range(15):
    u,v=(-1.9+.36*(k%5),-.75+.42*(k//5)) if k<9 else (.7+.36*(k%4),.65+.4*(k//13))
    x,d=move(px,pd,.12,u,v)
    r=.11+.03*(k%3)
    q.face([(x+r*cos(tau*i/7+k),d+.8*r*sin(tau*i/7+k),.0205) for i in range(7)],'7f9f45' if k%3 else '9cb85a')
q.draw('Ground cover • water lilies',0,0,0)
row=TreeSpan(px,pd,0,greenery)
for k in range(46):                                       # reeds at the far side
    t=.5+1.9*(k+wood.random())/46
    u,v=move(px,pd,.12,3.*cos(t),1.9*sin(t))
    p=xyz(u,v,0)
    tip=p+up*wood.uniform(.4,.75)+xyz(wood.uniform(-.14,.14),0,0)
    greenery.face([p-xyz(.022,0,0),p.lerp(tip,.5)-xyz(.024,0,0),tip,p.lerp(tip,.5)+xyz(.024,0,0)],wood.choice((1,2,9,12)))
row.finish()
busy.append((px,pd,3.3))
busy.append((11.,-69.2,1.))


def picnic(f,x,d,a=0.,count=3,kids=0):
    """A rug in the grass."""
    g=Nook(f,x,d,0,a)
    m,s=folk.choice(CLOTHS)
    g.block(0,0,.012,.64,.52,.036,m)
    for i in (-1,0,1):
        g.block(.19*i,0,.031,.05,.5,.008,s)
    for u,v in [(-.19,.02),(.17,.08),(0,-.2),(-.4,-.24)][:count]:
        person(g,u,v,.03,folk.uniform(0,tau),'sit')
    for i in range(kids):
        child(g,.55+.2*i,.12-.3*i,0,folk.uniform(0,tau))
    g.block(.02,.13,.065,.1,.07,.07,'a9743f')
    busy.append((x,d,.9))


f=city_parts()
for x,d,a,n,k in [(-9.4,-71.8,.3,3,1),(-7.4,-73.4,-.2,2,0),(-12.4,-70.,.1,4,0),(-6.4,-71.,.4,3,1),(-11.4,-73.,.2,2,0),(-9.2,-77.4,.1,3,0),(3.8,-77.6,-.2,2,1),
                  (1.9,-64.2,.3,3,1),(4.3,-65.8,-.3,2,0),(1.7,-67.8,.1,4,0),(2.6,-70.6,.4,2,1),(1.9,-73.6,0.,3,0),(8.9,-66.2,.3,3,1),(9.8,-77.4,-.2,2,0),
                  (-4.4,-37.4,.3,2,0),(-6.6,-39.2,.1,3,1),(-9.4,-22.6,.4,2,0),(-7.6,-24.6,0.,3,1),(9.4,-20.4,.3,2,0),(5.1,-50.4,.3,3,0),(12.4,-46.6,.1,2,1),(4.9,-46.,-.2,2,0),(-12.6,-51.6,.5,3,0)]:
    picnic(f,x,d,a,n,k)
for x,d,a in ((1.3,-60.2,.5),(.6,-61.,2.),(2.,-61.6,2.8),(1.5,-62.,1.9)):         # a game of ball
    child(f,x,d,0,a,'walk')
lathe(f,1.2,-61.,[(0,.03),(.05,.1),(.13,.1),(.18,.03)],'d9432f',8)
for x,d,a,m in ((5.9,-66.7,.4,'8a5a34'),(-8.2,-70.4,2.6,'d8c3a0'),(3.4,-73.6,-.5,'2f2a28'),(10.2,-49.,1.2,'c98f4c')):
    dog(f,x,d,a,m)
f.draw('Lawns • picnics',0,0,0)

# Swings, a slide and a seesaw on the sand of the playground.
f=city_parts()
g=Nook(f,-22.6,-65.3,.016,.35)
for x in (-1.9,-.5):
    for s in (-1,1):
        g.tube((x,.45*s,0),(x,0,.98),.024,'c8402f',n=5)
g.tube((-1.95,0,.97),(-.45,0,.97),.024,'c8402f',n=5)
for x,q in ((-1.5,.18),(-.92,-.2)):
    for s in (-.07,.07):
        g.tube((x+s,0,.96),(x+s,q,.3),.007,'Iron',n=3)
    g.block(x,q,.29,.2,.1,.02,'2f6d9a')
    child(g,x,q,.2,pi/2,'chair')
for x in (.55,1.05):
    for y in (-.25,.25):
        g.vertical(x,y,0,1.12,.028,'e9b44c',n=5)
g.block(.8,0,.56,.56,.56,.04,'9b6b3c')
frieze(g,.8,0,[(1.1,.8,.8),(1.5,.03,.03)],'2f7a5c')
g.add([(1.08,-.14,.57),(1.08,.14,.57),(1.95,.14,.05),(1.95,-.14,.05)],[(0,3,2,1)],'e6e9ea')
for s in (-1,1):
    g.tube((1.06,.16*s,.64),(1.95,.16*s,.11),.022,'c8402f',n=4)
g.tube((-.55,-1.15,.12),(.75,-1.3,.42),.035,'e9b44c',n=5)
g.vertical(.1,-1.22,0,.27,.04,'Iron',n=5)
child(g,-.5,-1.15,.1,0,'chair')
child(g,.68,-1.29,.38,pi,'chair')
for u,v,a in ((1.45,.6,2.),(.2,.9,-1.),(-1.2,-1.,.6),(2.1,-.5,2.6)):
    child(g,u,v,0,a,folk.choice(['walk','stand']))
for u,v,a in ((-2.5,-.6,.2),(2.4,.7,3.),(-.2,1.5,-1.6)):
    person(g,u,v,0,a)
f.draw('Playground',0,0,0)
# A round bed in the colours of the flag, and daisies in the grass.
rx,rd=8.6,-46.4
for r,n,tone in ((2.25,150,14),(1.85,120,14),(1.45,95,1),(1.12,75,13),(.8,60,16),(.5,40,16),(.2,14,16)):
    row=TreeSpan(rx,rd,0,greenery)
    for k in range(n):
        t=tau*(k+wood.random())/n
        q=r+wood.uniform(-.17,.17)
        flower(xyz(rx+q*cos(t),rd+q*sin(t),0),wood.uniform(.2,.28)+.1*(r<1.),tone)
    row.finish()
busy.append((rx,rd,2.7))
for x,d,a0,b0,n in [(-9.8,-71.4,3.4,1.9,80),(3.6,-65.2,3.,2.2,70),(2.8,-72.4,2.,1.7,40),(-11.2,-77.6,3.,1.2,40),(8.6,-77.6,2.8,1.2,40),(-5.6,-37.4,3.,1.8,50),(10.4,-22.,3.,1.6,40),(-9.2,-22.4,2.8,1.8,40),(-23.,-61.6,4.,1.6,50),(12.6,-84.4,1.4,2.6,40),(17.4,-83.4,3.,2.6,50)]:
    row=TreeSpan(x,d,0,greenery)
    for k in range(n):
        r,t=sqrt(wood.random()),wood.uniform(0,tau)
        e=xyz(x+a0*r*cos(t),d+b0*r*sin(t),wood.uniform(.05,.09))
        s=xyz(wood.uniform(.024,.036),0,0)
        greenery.face([e-s,e-xyz(0,.03,.012),e+s,e+xyz(0,.03,.012)],wood.choice((16,16,19)))
    row.finish()
# Roses in two long borders lead the eye along the promenade.
for s in (-1,1):
    for k in range(4):
        a,b=-47.8-6.5*k,-52.6-6.5*k
        if k==0:
            a-=1.9
        n=round(17*(a-b))
        row=TreeSpan(way((a+b)/2)+2.8*s,(a+b)/2,0,greenery)
        tones=[(14,20,18),(18,21,16),(14,16,20)][(k+(s>0))%3]
        for i in range(n):
            d=a+(b-a)*(i+wood.random())/n
            u=wood.uniform(-.34,.34)
            flower(xyz(way(d)+s*(2.88+u),d,0),wood.uniform(.2,.34),tones[int(1.7*d+3*u)%3])
        row.finish()
for x,d,a0,b0,t,n,tones in [(-4.6,-20.4,2.2,.6,.62,90,(14,18,16)),(-7.6,-18.6,1.9,.55,.62,70,(20,21,18)),(9.6,-24.6,2.,.6,.5,80,(18,14,16)),(-9.8,-33.,1.9,.6,.3,70,(18,21,16)),
                            (6.8,-41.4,2.2,.5,.56,80,(19,15,14)),(11.4,-39.6,1.9,.5,.56,70,(16,18,17)),(-7.4,-52.2,2.2,.55,.6,80,(14,16,19)),(3.2,-52.2,1.6,.5,.1,60,(18,17,16)),
                            (12.2,-76.2,1.7,.6,-.4,70,(17,18,16)),(-6.6,-77.9,1.9,.45,0.,70,(14,19,15)),(13.,-79.4,1.6,.5,-.1,60,(18,16,14)),(-19.4,-56.4,2.2,.5,.6,70,(19,14,16))]:
    drift(x,d,0,a0,b0,t,n,tones,.28)
    busy.append((x,d,a0*.7))

group('27  •  Antiques, icons and embroidery')
wares=Random(1877)
LINEN=[('f8f0de','b3303a'),('8a2f35','e9cf9a'),('2f4f78','f3e6c8'),('2f6b52','f0dcb0'),('f1dfb8','7a2f2a'),('5b3a6a','f0dcc0'),('f6efe2','2f4f78')]
ICON=['a83a2c','2f5a86','6a3f28','3f6b4a','c98a3c','7a2f3f']


def panel(g,u,v,w,b,h,frame,face,lean=.05):
    """A framed picture that leans back a little, turned to the viewer."""
    g.add([(u-b/2,v,w),(u+b/2,v,w),(u+b/2,v+lean,w+h),(u-b/2,v+lean,w+h),(u-b/2,v+lean+.02,w+h),(u+b/2,v+lean+.02,w+h)],[(0,1,2,3),(3,2,5,4)],frame)
    e=.16*min(b,h)
    at=lambda s,t:(u+s*(b/2-e),v-.004+lean*(e+t*(h-2*e))/h,w+e+t*(h-2*e))
    g.face([at(-1,0),at(1,0),at(1,1),at(-1,1)],face)


def icons(g,l):
    """Icons on two steps: gold frames, dark cloaks, haloes."""
    for j,(v,w) in enumerate(((-.13,.18),(.0,.31),(.12,.44))):
        if j:
            g.block(0,v+.02,w-.07,l*.94,.1,.13,'7c5233')
        n=6
        for k in range(n):
            u=((k+.5)/n-.5)*l*.92
            b,h=wares.uniform(.1,.125),wares.uniform(.125,.17)
            panel(g,u,v,w,b,h,wares.choice(['Gilding','Gilding','8a5a35']),wares.choice(['e8b84e','d9a441','f0d28a']))
            c=wares.choice(ICON)
            g.face([(u-.026,v-.004,w+.03),(u+.026,v-.004,w+.03),(u+.014,v+.016,w+.6*h),(u-.014,v+.016,w+.6*h)],c)
            lathe(g,u,v+.012,[(w+.56*h,.012),(w+.68*h,.02),(w+.8*h,.008)],'f3d9a8',5)


def brass(g,l):
    """Candlesticks, coffee pots, bells and a samovar."""
    for k in range(11):
        u,v=((k%6+.5+.5*(k//6))/6.4-.5)*l*.95,-.1+.17*(k//6)
        s=wares.uniform(.85,1.25)
        m=wares.choice(['Gilding','Gilding','Hammered bronze','c9803e'])
        shape=wares.choice([[(0,.045),(.015,.045),(.03,.014),(.12,.012),(.13,.032),(.15,.03)],
                            [(0,.04),(.05,.05),(.09,.026),(.12,.034)],
                            [(0,.05),(.02,.046),(.07,.03),(.09,.01),(.11,.014)],
                            [(0,.03),(.01,.03),(.05,.055),(.1,.05),(.13,.02),(.16,.024)]])
        lathe(g,u,v,[(.18+s*h,s*r) for h,r in shape],m,7)
    u=wares.uniform(-.25,.25)*l
    lathe(g,u,.02,[(.18,.07),(.2,.07),(.22,.03),(.26,.05),(.32,.1),(.44,.11),(.5,.07),(.53,.045),(.58,.05),(.6,.01)],'Gilding',9)
    for s in (-1,1):
        g.tube((u+.1*s,.02,.4),(u+.15*s,.02,.46),.012,'Gilding',n=4)


def embroidery(g,l):
    """White linen with red borders over the edge of the table and on a line above it."""
    for k in range(5):
        u=((k+.5)/5-.5)*l*.95
        h=wares.uniform(.12,.165)
        g.block(u,-.185,.19-.5*h,.17,.012,h,'fdf8ee')
        tone=wares.choice(['c22f35','b3303a','2f4f78','c22f35'])
        for j in (0,1):
            g.block(u,-.193,.19-h+.022+.032*j,.17,.006,(.018,.008)[j],tone)
        g.block(u,-.04,.186,.17,.24,.014,'fdf8ee')
        g.block(u,-.02,.195,.06,.1,.008,tone)
    for s in (-1,1):
        g.tube((.5*l*s,.16,0),(.5*l*s,.16,.72),.011,'7c5233',n=4)
    g.tube((-.5*l,.16,.71),(.5*l,.16,.71),.009,'7c5233',n=4)
    for k in range(4):                                    # blouses
        u=((k+.5)/4-.5)*l*.9
        tone=wares.choice(['c22f35','2b2b33','2f6b52','c22f35'])
        g.block(u,.155,.55,.15,.016,.3,'fdf8ee')
        g.block(u,.145,.68,.22,.014,.075,'fdf8ee')
        for s in (-1,1):
            g.block(u+.09*s,.136,.68,.035,.008,.075,tone)
        g.block(u,.145,.6,.035,.006,.16,tone)
        g.block(u,.145,.415,.15,.006,.025,tone)


def pottery(g,l):
    """Plates and jugs from Troyan in brown, ochre and blue."""
    g.block(0,.1,.25,l*.94,.05,.14,'7c5233')
    for j,(v,w,r) in enumerate(((-.1,.185,.062),(.07,.32,.075))):
        n=7
        for k in range(n):
            u=((k+.5)/n-.5)*l*.93
            if (k+2*j)%3==2:
                lathe(g,u,v,[(w,.032),(w+.05,.055),(w+.1,.03),(w+.13,.038)],wares.choice(['8a4a2c','2f6d9a','c9803e']),7)
                continue
            a,b,c=wares.choice([('8a4a2c','e9c46a','3f7a5a'),('c9803e','6a3420','f0dcb0'),('2f5a86','f3e6c8','c9803e'),('6a3420','d9a441','2f6d9a')])
            for q,m in ((1.,a),(.72,b),(.38,c)):
                g.face([(u+r*q*cos(tau*i/9),v-.006*(2-q),w+r+r*q*sin(tau*i/9)) for i in range(9)],m)


def oddments(g,l):
    """A gramophone, clocks, radios, books and glass."""
    g.block(-.3*l,0,.235,.22,.2,.11,'6a3f28')
    g.vertical(-.3*l,0,.29,.3,.085,'2b2b33',n=9)
    g.tube((-.3*l,.08,.3),(-.3*l,.1,.44),.014,'Gilding',n=5)
    g.tube((-.3*l,.1,.44),(-.3*l,-.02,.52),.02,'Gilding',.06,n=8)
    a,b=Vector((-.3*l,-.02,.52)),Vector((-.3*l,-.13,.57))
    g.tube(a,b,.05,'Gilding',.14,n=10)
    out=(b-a).normalized()
    g.tube(b,b+out*.002,.115,'Hammered bronze',n=10)
    g.tube(b,b+out*.004,.05,'Aged bronze',n=8)
    for k in range(9):
        u,v=(-.12+.07*k)*l,wares.choice([-.1,.0,.09])
        b,h=wares.uniform(.05,.1),wares.uniform(.05,.14)
        if k%3==0:
            g.block(u,v,.18+.5*h,b,.06,h,wares.choice(['7c4a2c','c9803e','2f4f48']))
            g.face([(u+.3*b*cos(tau*i/7),v-.034,.18+.55*h+.3*b*sin(tau*i/7)) for i in range(7)],'f7efdc')
        elif k%3==1:
            lathe(g,u,v,[(.18,.024),(.18+.6*h,.034),(.18+.9*h,.014),(.2+h,.018)],wares.choice(['2f6d9a','3f7a5a','b3303a','d98f35']),6)
        else:
            g.block(u,v,.18+.3*h,b,.11,.6*h,wares.choice(['8a2f35','2f4f78','6a3f28','c9a36a']))


def paintings(g,l):
    """Views of the cathedral, stacked on a rack: sky, green roofs, gold."""
    for j,(v,w,n) in enumerate(((-.16,.02,4),(.06,.33,3))):
        for k in range(n):
            u=((k+.5)/n-.5)*l
            b,h=.23 if j==0 else .28,.26 if j==0 else .3
            panel(g,u,v,w,b,h,wares.choice(['Gilding','8a5a35','f4ead6']),wares.choice(['a9c9dc','f0c79a','c9d8dc','f3dcae']),.07)
            e=v+.012
            g.face([(u-.09,e-.006,w+.045),(u+.09,e-.006,w+.045),(u+.09,e+.008,w+.1),(u-.09,e+.008,w+.1)],wares.choice(['7fa05a','b8a06a','d9c3a0']))
            g.face([(u-.05,e+.004,w+.09),(u+.05,e+.004,w+.09),(u+.04,e+.018,w+.15),(u-.04,e+.018,w+.15)],wares.choice(['f7ead0','5f9a86','c8573f']))
            g.face([(u+.024*cos(tau*i/7),e+.02,w+.165+.024*sin(tau*i/7)) for i in range(7)],'e9b44c')
    g.block(0,.12,.3,l*1.02,.03,.04,'7c5233')
    for s in (-1,1):
        g.block(.5*l*s,.12,.33,.03,.04,.66,'7c5233')


def carpet_rail(f,x,d,a,l=1.5,h=.95):
    """Woven rugs from Chiprovtsi, hung over a rail."""
    g=Nook(f,x,d,0,a,1.)
    for s in (-1,1):
        g.tube((.5*l*s,-.16,0),(.5*l*s,0,h),.018,'7c5233',n=4)
        g.tube((.5*l*s,.16,0),(.5*l*s,0,h),.018,'7c5233',n=4)
    g.tube((-.52*l,0,h),(.52*l,0,h),.018,'7c5233',n=5)
    n=2
    for k in range(n):
        u=((k+.5)/n-.5)*l
        b=.9*l/n
        a1,b1,c1=wares.choice([('a8322e','f1dfb8','2b2b33'),('2b2b33','c8402f','f1dfb8'),('b3303a','2f4f78','f1dfb8'),('8a2f35','d9a441','2f6b52')])
        g.block(u,-.025,.52*h+.02,b,.022,.92*h,a1)
        g.block(u,.03,.6*h,b,.02,.76*h,a1)
        for z in (.1,.9):
            g.block(u,-.039,z*h,.94*b,.006,.045,b1)
        for s in (-1,1):
            g.block(u+.43*b*s,-.039,.5*h,.03,.006,.75*h,c1)
        for j in range(3):                                # stepped diamonds
            z=(.27+.24*j)*h
            for q,m,o in ((.3,b1,.0375),(.19,c1,.0395),(.09,a1,.0415)):
                g.face([(u-q*b,-o,z),(u,-o,z-.36*q*h),(u+q*b,-o,z),(u,-o,z+.36*q*h)],m)
    busy.append((x,d,.7*l))


GOODS=[icons,brass,embroidery,oddments,pottery,paintings]
SHADE=[('fbf3e2','ecdcb8'),('c8402f','fbf1de'),('2f7a5c','fbf1de'),('2f5f8f','fbf1de'),('d9932e','fff6e2'),('fbf3e2','c8a87a')]


def market_table(f,x,d,a,kind,shade=None,l=1.08):
    """A small table with a cloth to the ground, its owner behind it."""
    g=Nook(f,x,d,.012,a)
    cloth,line=wares.choice(LINEN)
    if kind!=5:
        g.block(0,0,.09,l,.36,.18,cloth)
        g.block(0,-.183,.035,l*.99,.008,.035,line)
        g.block(0,-.183,.075,l*.99,.008,.012,line)
    GOODS[kind](g,l)
    if shade:
        parasol(g,wares.choice([-.34,.34])*l,.2,.6,.98,*shade)
    person(g,wares.uniform(-.3,.3)*l,.37 if kind!=5 else .3,0,-pi/2+wares.uniform(-.4,.4),wares.choice(['chair','reach','stand','chair']))
    busy.append((x,d,.85))


f=city_parts()
number=0
for j,d in enumerate((-81.4,-85.5,-89.6,-93.7,-97.8,-101.9,-106.)):
    for s in (-1,1):
        n=4
        for k in range(n):
            x=way(d)+s*(3.55+1.62*k)+wares.uniform(-.08,.08)
            y=d+wares.uniform(-.14,.14)-.18*k
            if k==n-1 and j%2==(s>0):
                carpet_rail(f,x+.1*s,y,wares.uniform(-.1,.1))
                person(f,x+.5*s,y-.6,0,2.,'stand')
                continue
            kind=(0,2,1,4,3,5,0,1,2,3,5,4,2)[(number*5+j)%13]
            number+=1
            market_table(f,x,y,wares.uniform(-.09,.09),kind,SHADE[(number//2+j)%6] if (k+j)%2 else None)
            for i in range(wares.choice([1,1,2,2])):      # buyers stand to the side and leave the goods in view
                u=x+wares.choice([-.62,.62,-.75,.75])+wares.uniform(-.1,.1)
                v=y-wares.uniform(.62,.95)
                person(f,u,v,.012,atan2(y-v,x-u)+wares.uniform(-.2,.2),wares.choice(['reach','stand']))
    for i in range(9):                                    # and stroll along the rows
        x=way(d)+wares.choice([-1,1])*wares.uniform(3.,9.6)
        v=d-1.75+wares.uniform(-.35,.35)
        if free(x,v,.15):
            (child if i%5==4 else person)(f,x,v,.012,wares.choice([0,pi])+wares.uniform(-.4,.4),'walk')
f.draw('Antiques market',0,0,0)
# Icons, candles and lace by the street of the cathedral.
f=city_parts()
for k in range(9):
    v=-42.+6.*k
    if abs(v+27.)<5.:
        continue
    x,d,_=site(59.6,v,0)
    market_table(f,x,d,.25,(0,2,0,1,2,0,5,2,0)[k],SHADE[(0,5,1)[k%3]] if k%2==0 else None)
    person(f,x+.8,d-.7,0,2.2,'reach')
    if k%2:
        person(f,x-.85,d-.6,0,.8,'reach')
f.draw('Icon sellers',0,0,0)


def ice_cream(f,x,d,a,m):
    """A white cart with a cone as tall as a child and a parasol."""
    g=Nook(f,x,d,.02,a)
    g.block(0,0,.23,.7,.36,.28,'fdf8ec')
    g.block(0,-.184,.23,.7,.01,.1,m)
    g.block(0,0,.385,.76,.42,.03,m)
    for k in range(6):
        lathe(g,-.27+.108*k,.02,[(.4,.04),(.43,.045),(.455,.02)],('f7c9d3','f3e2b0','8a5a35','b7d9a8','e98aa6','fdf8ec')[k],7)
    for u in (-.24,.24):
        g.tube((u,-.215,.11),(u,-.19,.11),.11,'Iron',n=10)
    lathe(g,-.62,-.05,[(0,.1),(.03,.1),(.04,.02),(.16,.02),(.42,.13)],'d99a4a',8)
    ball_of(g,-.62,-.05,.52,.15,'f4a6b8',8)
    ball_of(g,-.62,-.05,.7,.11,'fdf3dc',8)
    parasol(g,.3,.14,.62,1.02,m,'fdf6e4')
    person(g,.02,.38,0,-pi/2,'reach',top='fdf8ec')
    for i,(u,v,t) in enumerate(((-.25,-.55,1.4),(.1,-.75,1.7),(.35,-1.05,1.9),(.2,-1.35,1.6))):
        (child if i%2==0 else person)(g,u,v,0,t,'reach' if i==0 else 'stand')
    busy.append((x,d,.9))


f=city_parts()
ice_cream(f,way(-78.2)+3.3,-78.1,.1,'e58a9a')
ice_cream(f,way(-54.6)-2.8,-55.6,-.1,'4f9ab0')
ice_cream(f,7.3,-34.4,.25,'e9a83a')
x,d=way(-64.)+1.6,-64.                                    # balloons
person(f,x,d,.02,-2.)
for k in range(17):
    a,r=2.4*k,.1*sqrt(k)
    c=(x+.08+r*cos(a),d+.6*r*sin(a),1.36-.05*r+.13*(k%3)-.5*r*r)
    m=('d9333a','f3b33a','3f8fc0','f7f0e0','5fa85a','e87aa0','7d5ab0')[k%7]
    lathe(f,*c[:2],[(c[2]-.15,.01),(c[2]-.08,.07),(c[2],.105),(c[2]+.07,.085),(c[2]+.11,.02)],m,8)
    f.tube((x+.05,d-.02,.34),(c[0],c[1],c[2]-.15),.004,'f7f0e0',n=3)
for i,(u,v,a) in enumerate(((.7,-.5,2.4),(.95,-.1,2.9),(-.4,-.7,1.))):
    child(f,x+u,d+v,.02,a,'reach')
f.draw('Ice cream and balloons',0,0,0)

# Painters under the trees beside the market, and a flower seller.
f=city_parts()
for k,(x,d,a) in enumerate(((8.3,-83.6,.3),(9.6,-85.6,-.2),(8.4,-88.2,.4),(9.3,-91.4,.1))):
    g=Nook(f,x,d,0,a)
    for u,v in ((-.13,0),(.13,0),(0,.2)):
        g.tube((u,v,0),(0,.05,.6),.009,'8a5a35',n=3)
    panel(g,0,-.02,.22,.34,.3,'fdf8ec',wares.choice(['a9c9dc','f0c79a','c9d8dc']),.06)
    g.face([(-.09,-.006,.28),(.09,-.006,.28),(.08,.012,.38),(-.08,.012,.38)],wares.choice(['5f9a86','c8573f','d9a441']))
    person(g,.22,-.32,0,2.,'reach')
    if k%2==0:                                            # a sitter
        g.block(.75,-.1,.07,.16,.16,.14,'7c5233')
        person(g,.75,-.1,0,pi,'chair')
    else:
        person(g,.7,-.5,0,2.4)
    busy.append((x,d,.8))
seat(f,10.2,-82.6,-pi/2,2)
seat(f,7.9,-94.4,pi/2,2)
x0,d0=8.6,-79.6
g=Nook(f,x0,d0,0,-.06)
for j in range(3):                                        # buckets of flowers on steps
    g.block(0,-.32+.22*j,.05+.09*j,1.7,.22,.1+.18*j,'8a5a35')
    for k in range(7):
        lathe(g,-.72+.24*k,-.32+.22*j,[(.1+.18*j,.06),(.24+.18*j,.085)],('8d98a3','2f7a5c','c9b79a')[k%3],7)
parasol(g,-.5,.16,.72,1.25,'2f7a5c','fdf6e4')
parasol(g,.62,.2,.72,1.2,'fdf6e4','ecdcb8')
person(g,.1,.44,0,-pi/2,'reach')
person(g,-.6,-.85,0,1.4,'reach')
person(g,.5,-.9,0,1.8)
row=TreeSpan(x0,d0,0,greenery)
for j in range(3):
    for k in range(7):
        q=xyz(*move(x0,d0,-.06,1.3*(-.72+.24*k),1.3*(-.32+.22*j)),1.3*(.2+.18*j))
        for i in range(7):
            flower(q+xyz(wood.uniform(-.1,.1),wood.uniform(-.1,.1),0),wood.uniform(.18,.3),(14,18,15,16,17,19,20)[(k+2*j)%7])
row.finish()
busy.append((x0,d0,1.4))
f.draw('Painters and flowers',0,0,0)

group('28  •  An evening walk')
# A café with parasols beside the boulevard.
f=city_parts()
g=Nook(f,15.8,-20.2,.024,.5,1.)
g.block(0,0,.62,3.2,1.7,1.24,'f6ead0')
g.block(0,-.87,.28,2.9,.12,.56,'2f6b52')
g.block(0,-.92,.57,3.04,.34,.05,'8a5a35')
g.block(0,-.855,.88,2.7,.02,.5,'Honey glass')
for k in range(6):
    g.block(-1.22+.49*k,-.885,.88,.05,.05,.52,'fdf8ec')
rings(g,[[(u*k,v*k,z) for u,v in ((-1.75,-1.),(1.75,-1.),(1.75,1.),(-1.75,1.))] for z,k in ((1.24,1.),(1.32,1.),(1.62,.62),(1.68,.6))],'Oxidised copper')
for k in range(11):
    u=-1.76+.32*k
    m='fdf3e0' if k%2 else '2f6b52'
    g.face([(u,-1.7,1.),(u+.32,-1.7,1.),(u+.32,-.95,1.26),(u,-.95,1.26)],m)
    g.face([(u,-1.7,.9),(u+.32,-1.7,.9),(u+.32,-1.7,1.),(u,-1.7,1.)],m)
for k in range(2):
    person(g,-.7+1.2*k,-.66,.1,-pi/2,'reach',top='fdf8ec')
    person(g,-.9+1.4*k,-1.3,0,pi/2,'reach')
busy.append((15.8,-20.2,2.))
for k,(x,d) in enumerate([(12.,-23.6),(13.7,-22.9),(11.6,-25.4),(13.3,-24.9),(15.,-24.4),(16.8,-23.6),(15.2,-26.),(17.,-25.2),(13.1,-26.6)]):
    table(f,x,d,folk.uniform(0,1.5),folk.choice([2,3,3,4]))
    if k%4!=3:
        parasol(f,x,d,.88,1.18,*(('fbf3e2','ecdcb8'),('2f6b52','fbf1de'))[k%3==1])
    busy.append((x,d,.8))
posts=[(10.6,-23.9),(13.2,-21.2),(18.7,-24.2),(16.2,-27.),(11.6,-27.)]
for x,d in posts:
    f.vertical(x,d,0,1.95,.02,'Iron',n=5)
for (x,d),(u,v) in zip(posts,posts[1:]+posts[:1]):
    bulbs(f,(x,d,1.92),(u,v,1.92),round(hypot(x-u,d-v)*1.7),.16)
f.draw('Café by the boulevard',0,0,0)

f=city_parts()
count=0
while count<150:                                          # on the promenade, in pairs, some with a child
    d=folk.uniform(-108,-46.4) if count%5 else folk.uniform(-37.5,-17.5)
    x=way(d)+folk.uniform(-1,1)*(2. if d<-40 else 1.6)
    if not free(x,d,.18) or hypot(x-fx,d-fd)<3.6:
        continue
    a=folk.choice([-1,1])*pi/2+folk.uniform(-.3,.3)
    person(f,x,d,.02,a,'walk')
    count+=1
    if folk.random()<.5:
        (child if folk.random()<.35 else person)(f,x+.27*folk.choice([-1,1]),d+folk.uniform(-.06,.06),.02,a+folk.uniform(-.1,.1),'walk')
for k in range(34):                                       # round the fountain
    t,r=folk.uniform(0,tau),folk.uniform(3.7,5.9)
    x,d=fx+r*cos(t),fd+r*sin(t)
    if free(x,d,.15):
        person(f,x,d,.04,t+pi/2*folk.choice([-1,1]),'walk')
for line,n in [([(-1.6,-51.4),(-5.2,-55.6),(-9.8,-57.2),(-14.6,-60.6),(-20.4,-61.4),(-29.,-65.8)],16),([(-1.4,-53.6),(3.2,-55.),(8.4,-53.4),(13.4,-54.2)],10),
               ([(-4.,-75.6),(-8.6,-75.9),(-13.,-73.8),(-15.4,-67.6),(-14.6,-60.6)],12),([(-1.,-75.8),(3.2,-76.3),(8.4,-75.6),(13.,-72.),(13.6,-63.)],14),
               ([(-3.4,-30.4),(-7.6,-33.4),(-12.2,-34.4)],5),([(7.8,-28.4),(11.4,-25.2)],3)]:
    points=bend(line)
    for k in range(n):
        i=folk.randrange(len(points)-1)
        (x,d),(u,v)=points[i],points[i+1]
        a=atan2(v-d,u-x)+folk.choice([0,pi])
        person(f,x+folk.uniform(-.3,.3),d+folk.uniform(-.25,.25),.015,a,'walk')
for k in range(7):                                        # over the zebra
    x,d=rail((way(-41.6)-tram0[0])/cos(side)+folk.uniform(-1.6,1.6),folk.uniform(-1.4,1.5))
    person(f,x,d,.045,pi/2*folk.choice([-1,1])+folk.uniform(-.2,.2),'walk')
for x,d,a,m in ((way(-71.)+.9,-71.,1.7,'2f7a5c'),(way(-58.)-1.1,-58.,-1.4,'c8402f'),(-12.,-58.7,2.6,'2f6d9a'),(way(-91.)-.9,-91.,1.5,'d9932e')):
    bicycle(f,x,d,a,m)
for x,d,a,m in ((way(-67.)-.7,-67.,-1.6,'2f2a28'),(way(-86.)+.8,-86.,1.5,'d8c3a0'),(way(-33.),-24.6,1.4,'8a5a34')):
    dog(f,x,d,a,m)
f.draw('Evening walk',0,0,0)
# A wedding leaves the cathedral by the side door.
f=city_parts()
wx,wd,wz=2.9,-9.2,.056
g=Nook(f,wx,wd,wz,-pi/2,1.)
lathe(g,.05,.1,[(0,.22),(.1,.17),(.3,.07)],'fffaf0',9)    # the bride
person(g,.05,.1,0,0,'stand',.55,'fffaf0','fffaf0')
person(g,.05,-.14,0,0,'stand',.6,'23262e','23262e')
for i in range(14):
    s=1 if i%2 else -1
    person(f,wx+s*folk.uniform(.7,1.1)+.12*s*(i//4),wd-1.2+.42*(i//2),wz,pi*(s>0)+folk.uniform(-.3,.3),folk.choice(['reach','stand']))
f.draw('Wedding party',0,0,0)
# Lanterns and benches along the promenade, bulbs over the market.
lamps=[]
f=city_parts()
for k in range(9):
    d=-49.6-6.3*k
    for s in (-1,1):
        e=d-3.1*(s>0)
        x=way(e)+3.55*s if e>-77 else way(e)+2.55*s
        park_lamp(x,e,0,1.9)
        lamps.append((x,e))
        if e>-73.5 and free(x+.1*s,e-1.5,.5):
            seat(f,way(e-1.6)+3.5*s,e-1.6,pi/2+s*pi/2,folk.choice([1,2,2]))
poles=[]
for j,d in enumerate((-79.3,-83.4,-87.5,-91.6,-95.7,-99.8,-103.9,-108.)):
    for s in ((-1,1) if j%2 else (1,-1)):
        x=way(d)+9.3*s
        f.vertical(x,d,0,2.05,.024,'Iron',.016,n=5)
        poles.append((x,d,2.02))
    bulbs(f,poles[-1],poles[-2],26,.34)
f.draw('Promenade • lanterns and bulbs',0,0,0)
for x,d in ((-10.6,-43.9),(9.,-49.8)):
    park_lamp(x,d,0,1.8)
for t in (0.,pi/2+.35,pi,pi*1.5+.35):
    park_lamp(fx+6.4*cos(t+.7),fd+6.4*sin(t+.7),0,1.8)

for x,d,z,power in [(way(-50.4)+2.9,-50.4,1.75,160.),(way(-58.)-2.9,-58.,1.75,160.),(way(-66.)+2.9,-66.,1.75,160.),(way(-74.)-2.9,-74.,1.75,160.),(way(-79.4)+2.6,-79.8,1.75,140.),
                    (way(-84.)-5.6,-83.6,2.05,190.),(way(-88.)+6.,-87.6,2.05,190.),(way(-93.)-5.2,-93.6,2.05,190.),(way(-99.)+5.8,-99.4,2.05,190.)]:
    lamp('Promenade',xyz(x,d,z),power,.36,'ffc57f')
for x,d,z,power in [(fx-4.6,fd-2.4,1.75,95.),(fx+4.6,fd-2.2,1.75,95.),(bx,bd_-.2,2.05,48.),(14.2,-23.6,1.95,90.),(8.,-60.2,1.85,90.),(-3.6,-42.,1.05,26.),(9.6,-71.6,.5,48.)]:
    lamp('Gardens',xyz(x,d,z),power,.3,'ffc57f')
boughs.draw('Crown clusters • boughs',0,0,0)
greenery.flush('Crown clusters • limes and chestnuts')['breeze']=.36
