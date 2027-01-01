"""Plovdiv • the theatre in the saddle of the Three Hills.

The local d axis looks due south (180 degrees) from 42.1507 N, 24.7510 E, over the
theatre and the city on the plain to the wall of the Rhodopes. The stage is turned
11 degrees to the right, the seats face 191. The evening sun belongs on the right.
At this scale the cavea is 82 m across, with a 26.64 m orchestra and the
3.16 m proscenium described at https://ancient-stadium-plovdiv.eu/?p=45.

The things behind it keep their true order from left to right, but stand closer together.
Degrees left or right of the axis, true -> drawn (.73 frame metres to a degree):
  Asen's fortress 29 -> 11 left, cathedral of Saint Louis 10 -> 10 left, Saint Marina
  4 right -> 7 left (the stage would hide it), Danov Hill with the Clock Tower 31 -> 9,
  Youth Hill 46 -> 11, Bunardzhik with the soldier 54 -> 13 right, the stadium 42 -> 11 left.
The tower of Saint Marina, the soldier and the fortress are drawn too large. The heights of
the surviving wings, the streets, warehouses and slabs are interpreted for the miniature.
"""
from math import atan2, hypot, radians, tau
from random import Random

import numpy as np
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from city_districts import District
from city_kit import city_pantiles
from hillside import aim_camera, foliage, key, moments

pitch = 28.173
distance = focus*1.482
a0 = radians(pitch)
aim_camera(xyz(0,-distance*cos(a0),4.417+distance*sin(a0)),pitch,447)

import backdrop as bd
turn = radians(-11.26)
plan = -.887,1.651


def rotate(x,d,a,u,v):
    return x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a)


def world(u,v):
    return rotate(*plan,turn,u,v)


def point(u,v,z):
    return xyz(*world(u,v),z)


def place(b,label,u=0.,v=0.,z=0.,a=0.):
    return b.draw(label,*world(u,v),z,turn+a)


def panel(b,vs,m):
    b.add(vs,[tuple(range(len(vs)))],m)


def pane(b,x,d,z,w,h,m):
    panel(b,[(x-w*.5,d,z),(x+w*.5,d,z),(x+w*.5,d,z+h),(x-w*.5,d,z+h)],m)


def ease(t):
    q = max(.0,min(1.,t))
    return q*q*(3.-2.*q)


def wire(b,vs,r,m,n=5):
    for p,q in zip(vs,vs[1:]):
        b.tube(p,q,r,m,n=n)


def wash(label,p,q,watts,size,tint='ffbf75'):
    ob = lamp(label,point(*p),watts,size,tint,point(*q))
    dim = dict(night=1.,dawn=.39,day=.007,evening=.279,dusk=.914)
    for frame,phase in moments:
        key(ob.data,'energy',watts*dim[phase],frame)


marmo = 'Thasos'
sand = 'Meda'
peach = 'Rosa'
ochre = 'Ocre'
ivory = 'Philippopolis • Ivory'
cut = 'Pietra'
base = 'Basement'
grass = 'Turf'
wall = 'Philippopolis'
dust = 'Philippopolis • track'
night = 'Shade'
door = 'Porta'
bark = 'Platanus'
gold = 'Bronze detail'
globe = 'Lantern'
surface(marmo,'fff7dd',.689,texture=('e3d4c2',(4,6,3),.011))
surface(sand,'f0e2c7',.756,texture=('bca18f',(5,3,7),.021))
surface(peach,'f5dcc5',.693,texture=('cead94',(3,3,6),.017))
surface(ochre,'d2b592',.793,texture=('978472',(4,3,5),.018))
surface(ivory,'fff2de',.721,texture=('d8c5af',(7,6,11),.013))
surface(cut,'e1cdac',.796,texture=('ad9481',(8,6,3),.026))
surface(base,'988370',.77,texture=('5b4a43',(8,5,9),.017))
surface(grass,'9da04d',.867,texture=('566622',(5,3,7),.027))
city_bond(surface(wall,'c5ad90',.73,texture=('806a59',(9,4,7),.021)),True)
surface(dust,'e9c9a7',.81,texture=('9f7f61',(8,7,13),.012))
surface(night,'412d22',.879,texture=('1c1613',(8,8,2),.007))
surface(door,'8d562b',.653,texture=('4e2d20',(17,7,.7),.019))
surface(bark,'5a4931',.921,texture=('261c0f',(12,7,2),.024))
surface(gold,'dcac65',.413,.387,('7d532b',(7,5,9),.007))
surface(globe,'ffce74',.367,.1,glow=5.31)
surface('Concert • lacquer','26253a',.276,.21,('13111a',(6,8,4),.004))
surface('Concert • maple','d17a3f',.361,.17,('813518',(7,21,2),.007))
surface('Concert • paper','fceac6',.767,glow=.37)
surface('Concert • velvet','a92735',.921,texture=('55192b',(14,14,2),.012))
stone = (marmo,sand,sand,ivory,cut,peach)
blocks = (cut,sand,ochre,cut,peach,ochre)

scale = .471
inner = 13.32*scale
outer = 41.*scale
aisle = 1.423
depth = (outer-inner-aisle)/28.
riser = .166
lip = .34
apron = 3.16*scale
crown = lip+28*riser


def grade(x,d):
    # Low continuous soil beneath the risers and access stairs, rising to
    # a level belvedere outside the cavea, then falling into the old town.
    radius = hypot(x,min(d,.0))
    bowl = min(crown-.067,max(-.369,.381*(radius-inner)-.41))
    if radius>outer-.461:
        bowl += ease((radius-outer+.461)/.817)*(crown-.067-bowl)
    # Both side passages run behind the earth-retaining walls at d=0.
    end = ease(max(.0,d+.117)/(.587+min(5.807,max(0.,abs(x)-14.63)*.784)))
    course = bowl*(1.-end)-.284*end
    _,far = world(x,d)
    return course-.377*max(.0,far-11.61)*ease((d-8.)/4.3)


def landscape():
    group('06  •  Трихълмие')
    def ground(i,j):
        x,v = (i-180)*.347,-78.+j*.347
        return point(x,v,grade(x,v))
    # The hill ends behind the stage. The town below has a ground of its own.
    grid_mesh('Road bed',360,261,ground,grass)


def polar(r,a,z):
    return r*sin(a),-r*cos(a),z


def ringstone(b,r,t,a,c,z,h,material,bevel=.0):
    def level(y,k):
        i,j = r+k,t-k
        da = k/r
        return [polar(i,a+da,y),polar(j,a+da,y),polar(j,c-da,y),polar(i,c-da,y)]
    rows = [level(z-h,.0)]
    if bevel:
        rows.append(level(z-bevel*.816,.0))
    rows.append(level(z,bevel))
    rings(b,rows,material)


def circumferential(b,r,t,z,h,n,paints,rng):
    for j in range(n):
        a,c = (j/n-.5)*pi,((j+1)/n-.5)*pi
        ringstone(b,r,t,a,c,z,h,rng.choice(paints))


def seating():
    group('07  •  Кавея')
    rng = Random(372)
    b = city_parts()
    circumferential(b,inner-.19,inner+.277,lip,.693,57,blocks,rng)
    a = inner+14*depth
    circumferential(b,a-.064,a+aisle+.02,lip+14*riser-.034,1.014,106,(cut,ochre),rng)
    circumferential(b,outer-.374,outer+.294,crown-.019,1.131,153,blocks,rng)
    place(b,'Cavea • Diazoma')
    for tier in range(2):
        sectors = 7 if tier==0 else 14
        origin = inner+tier*(depth*14+aisle)
        floor = lip+tier*14*riser
        b = city_parts()
        for row in range(14):
            r = origin+row*depth
            y = r+depth
            z = floor+(row+1)*riser
            half_stair = (.273 if tier else .31)/r
            # Each row follows an arc subdivided into actual seat blocks.
            # Treads change width with radius, leaving the stair width fixed.
            for i in range(sectors):
                a = pi*(i/sectors-.5)
                c = a+pi/sectors
                if i==0 or i==sectors-1:
                    edge = .049/r
                else:
                    edge = half_stair
                left = a+(edge if i==0 else half_stair)
                right = c-(edge if i==sectors-1 else half_stair)
                n = max(3,round((right-left)*r/.677))
                start = left
                for k in range(n):
                    stop = right if k==n-1 else left+(right-left)*(k+rng.uniform(.843,1.143))/n
                    worn = rng.uniform(.003,.027)
                    if tier and row>=10 and (i<2 or i>=sectors-2):
                        worn += rng.uniform(.017,.14)
                    m = rng.choice(stone)
                    ringstone(b,r,y,start,stop,z-worn,.411,m,rng.uniform(.007,.019))
                    start = stop
                if i>0:
                    for j in range(2):
                        a0 = r+depth*j*.5
                        ringstone(b,a0,a0+.5*depth,a-half_stair,a+half_stair,
                                  z-(1-j)*.5*riser-.027,.357,rng.choice((cut,ochre,cut)),.01)
            if row in (0,13):
                # Carved aisle cheeks, a repeating accent at each staircase.
                for i in range(1,sectors):
                    for s in (-1,1):
                        u,v,_ = polar(r+.183,(i/sectors-.5)*pi+s*(half_stair+.082/r),.0)
                        b.vertical(u,v,z-.076,z+.313,.109,ivory,.089,n=6)
                        b.vertical(u,v,z+.306,z+.339,.124,sand,n=6)
        place(b,'Cavea • '+('I' if not tier else 'II'))
    # Retaining walls supporting the two open ends of the fan.
    for s in (-1,1):
        b = city_parts()
        for k in range(17):
            x = inner+k*(outer-inner)/17
            high = lip+(x-inner)*(crown-lip)/(outer-inner)
            b.block((x+.387)*s,.133,.5*high-.221,.79,.421,high+.538,wall)
            b.block((x+.39)*s,.134,high+.117,.807,.494,.141,rng.choice(blocks))
        place(b,'Cavea • Parodos')


def stage():
    group('08  •  Орхестра')
    b = city_parts()
    edge = inner-.116
    # The modern timber dance floor follows the horseshoe of the orchestra.
    curve = [(edge*sin(j*pi/94),-edge*cos(j*pi/94)) for j in range(-47,48)]
    path = curve+[(edge,4.287),(-edge,4.287)]
    rings(b,[[(x,d,z) for x,d in path] for z in (-.511,-.006)],base)
    b.block(0,6.427,apron-.079,17.541,4.731,.137,sand)
    place(b,'Orchestra • foundation')

    b = city_parts()
    r = Random(511)
    palette = ('a36d47','a16542','ad764f','ad6b41','ae754d','9e6449')
    # Stagger the joints, and finish the sawn ends against a curved
    # perimeter board and a narrow strip of darker wood.
    for i in range(73):
        x = edge*(2*i/73-1)
        y = edge*(2*(i+1)/73-1)
        v = -sqrt(max(0.,edge**2-x**2))
        stop = -sqrt(max(0.,edge**2-y**2))
        end = max(v,stop)+r.uniform(1.13,3.37)
        while v<4.281:
            if end>3.32:
                end = 4.281
            ring = [(x+.003,v),(y-.003,stop),(y-.003,end),(x+.003,end)]
            rings(b,[[(u,d,z) for u,d in ring] for z in (-.061,.002)],r.choice(palette))
            v = stop = end+.007
            end += r.uniform(2.23,3.41)
    for lo,hi,m in ((edge-.381,edge-.334,'65371e'),(edge-.334,edge-.038,'935532')):
        for j in range(42):
            ringstone(b,lo,hi,(j/42-.5)*pi,((j+1)/42-.5)*pi,.009,.038,m,.003)
        for s in (-1,1):
            b.block(s*(lo+hi)*.5,2.14,-.01,hi-lo,4.28,.038,m)
    for j in range(23):
        x = -8.4615
        end = x+r.uniform(1.17,3.55)
        while x<8.4615:
            if end>7.47:
                end = 8.4615
            b.block((x+end)*.5,4.137+j*.204,apron-.013,end-x-.006,.199,.051,r.choice(palette))
            x = end
            end += r.uniform(2.46,3.91)
    place(b,'Ground cover • Orchestra')

    b = city_parts()
    b.block(0,6.441,.5958,17.296,4.541,1.4845,wall)
    for s in (-1,1):
        b.block(7.437*s,1.884,-.263,2.687,4.321,.507,cut)
        b.block(6.014*s,1.913,.093,.397,4.091,.211,sand)
        b.block(6.367*s,1.916,.233,.374,4.087,.471,ivory)
    place(b,'Orchestra • Ficus')


class Player(city_parts):
    """Local coordinates for a seated figure, facing the conductor."""
    def __init__(self, into, x, d, z, angle):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s = cos(angle), sin(angle)

    def add(self, vs, fs, mat):
        x,d,z = self.at
        self.into.add([(x+u*self.c-v*self.s,d+v*self.c+u*self.s,z+w) for u,v,w in vs],fs,mat)


def seated(p, coat, hair, skin, instrument=None):
    """The local origin is on the seat, one step up from the feet."""
    dark = '242335'
    foot = -.239 if instrument=='piano' else -.209 if instrument else -riser
    for s in (-1,1):
        p.tube((s*.048,0,.025),(s*.058,-.171,.034),.042,dark,n=5)
        p.tube((s*.058,-.171,.033),(s*.061,-.192,foot+.018),.036,dark,.024,5)
        p.block(s*.061,-.222,foot+.018,.061,.109,.036,dark)
    p.tube((0.,.007,.014),(0,-.038,.246),.079,coat,.102,7)
    lathe(p,0,-.059,[(.218,.041),(.294,.067),(.354,.054)],skin,7)
    lathe(p,0,-.049,[(.301,.07),(.344,.074),(.38,.034)],hair,7)
    for s in (-1,1):
        elbow = (s*.147,-.111,.144)
        hand = (s*.062,-.202,.086)
        if instrument == 'cello':
            hand = (-.027,-.179,.346) if s < 0 else (.116,-.244,.108)
        elif instrument == 'violin':
            hand = (-.217,-.191,.245) if s < 0 else (.041,-.226,.174)
        elif instrument == 'piano':
            hand = (s*.111,-.294,.146)
        p.tube((s*.071,-.016,.213),elbow,.035,coat,.028,5)
        p.tube(elbow,hand,.027,coat,.023,5)
        p.tube(hand,(hand[0],hand[1]-.022,hand[2]+.015),.026,skin,.018,5)
    maple = 'Concert • maple'
    if instrument == 'cello':
        p.vertical(0,-.212,-.206,-.102,.009,dark,n=4)
        lathe(p,0,-.207,[(-.108,.062),(-.056,.117),(.056,.11),(.098,.066),
                         (.158,.093),(.219,.07),(.231,.034)],maple,10,stretch=.57)
        p.tube((0,-.262,.082),(-.031,-.161,.448),.024,dark,.013,5)
        p.tube((-.236,-.274,.065),(.174,-.274,.119),.009,ivory,n=4)
    elif instrument == 'violin':
        p.tube((-.045,-.138,.243),(-.146,-.176,.259),.052,maple,.039,7)
        p.tube((-.091,-.172,.263),(-.302,-.211,.25),.014,maple,.011,5)
        p.tube((.074,-.23,.157),(-.206,-.134,.409),.009,ivory,n=4)


def concert():
    """An open rehearsal on the wooden orchestra floor."""
    group('08b  •  Концерт')
    b, rng = city_parts(), Random(1124)
    black, velvet = 'Concert • lacquer', 'Concert • velvet'
    skin, hair = ('efa974','bd794f','ce8d67','ae6943'), ('503124','241d24','654131','e3ae61')
    # Arcs of strings, leaving the three gates free.
    for row,(radius,count) in enumerate(((2.054,6),(3.261,9),(4.467,11))):
        for i in range(count):
            a = (i/(count-1)-.5)*(2.812-.156*row)
            x,v = radius*sin(a),-1.936+radius*cos(a)
            if x < -2.061 and v < 1.37: continue
            q = Player(b,x,v,.211,-a)
            q.block(0,0,-.019,.253,.235,.04,velvet)
            q.block(0,.115,.087,.242,.032,.152,black)
            for s in (-1,1):
                q.vertical(s*.093,.093,-.214,-.027,.016,black,n=4)
                q.vertical(s*.093,-.066,-.214,-.027,.016,black,n=4)
            seated(q,'272535' if (i+row)%4 else ivory,rng.choice(hair),rng.choice(skin),
                   'cello' if x>.17 and row!=2 else 'violin')
            q.vertical(.119,-.435,-.212,.223,.014,black,n=5)
            q.block(.119,-.435,-.198,.127,.119,.023,black)
            q.face([(-.047,-.379,.16),(.288,-.379,.16),(.288,-.48,.327),(-.047,-.48,.327)],'Concert • paper')
    # A grand piano with the lid propped open over a brass frame. The
    # keyboard and pedals face the pianist at stage left.
    px,pv,bearing = -3.5,-1.294,-.946
    piano = Player(b,px,pv,.006,bearing)
    outline = [(-.42,-.31),(.41,-.31),(.41,.074),(.236,.361),(.217,.978),
               (.166,1.089),(.021,1.165),(-.235,1.165),(-.42,1.076)]
    rings(piano,[[(x,v,z) for x,v in outline] for z in (.334,.484)],black)
    panel(piano,[(x*.909,v*.946,.491) for x,v in outline],gold)
    for x,v in ((-.34,-.221),(.342,-.221),(-.151,1.063)):
        piano.vertical(x,v,0,.36,.027,black,.046,6)
    piano.block(0,-.381,.353,.824,.18,.029,ivory)
    for j in range(23):
        if j%7 not in (2,6):
            piano.block((j-11)*.034,-.354,.375,.017,.091,.016,black)
    rings(piano,[[(x*.855-.059,v,.5+.54*(x+.42)+t) for x,v in outline] for t in (0.,.028)],black)
    piano.tube((.174,.17,.488),(.247,.161,.891),.013,gold,n=5)
    piano.block(0,-.721,.221,.436,.256,.042,velvet)
    for s in (-1,1):
        piano.vertical(s*.161,-.718,0,.214,.032,black,n=5)
    seated(Player(b,*rotate(px,pv,bearing,0,-.721),.244,pi+bearing),
           velvet,'36202a',skin[0],'piano')
    # Short banks of electric candles curve around the edge of the floor.
    for j in range(-6,7):
        a = .211*j
        x,v,_ = polar(inner-.772,a,0.)
        for i in range(5):
            u,d,_ = polar(inner-(.709 if i%2 else .812),a+(i-2)*.027,0.)
            h = .121+.117*abs(sin(i*1.08+j*2.4))
            b.vertical(u,d,.002,h,.059,'Concert • paper',n=6)
            b.vertical(u,d,h,h+.052,.041,globe,.015,n=5)
        if j%2:
            wash('Концерт • свещи',(x,v,.358),(x,v+.12,.02),1.287,.176,'ff9a45')
    # The conductor's open arms and baton read against the red podium.
    lathe(b,0,-2.562,[(0.,.631),(.087,.631),(.099,.605)],gold,24)
    lathe(b,0,-2.562,[(.092,.597),(.112,.597)],velvet,24)
    q = Player(b,0,-2.562,.112,pi)
    for s in (-1,1):
        q.tube((s*.087,.054*s,0.),(s*.047,0,.366),.039,black,.058,6)
        q.tube((s*.097,0,.581),(s*.233,-.069,.54+s*.068),.042,ivory,.032,6)
        q.tube((s*.233,-.069,.54+s*.068),(s*.258,-.227,.68+s*.129),.033,ivory,.025,6)
    q.tube((.258,-.227,.809),(.193,-.273,1.09),.01,'Concert • paper',.005,5)
    q.tube((0,0,.323),(0.,-.025,.616),.096,ivory,.132,8)
    lathe(q,0,-.032,[(.613,.052),(.694,.071),(.754,.042)],skin[0],7)
    lathe(q,0,-.027,[(.694,.077),(.743,.072),(.782,.026)],'b9ae92',7)
    place(b,'Концерт • струнен оркестър')
    for x,v,tone in ((-3.59,-1.12,'ffc693'),(.0,-2.51,'fff3da'),(2.73,.82,'ffcd86'),(-.463,1.862,'ffd4a0')):
        wash('Концерт • прожектор',(x*.81,v-1.68,3.712),(x,v,.289),73.,.44,tone)
    # Family groups occupy part of the lower tier. Keep the radial
    # stairways open and the weathered upper courses visible.
    b = city_parts()
    for sector in range(7):
        for row in (2,3,5,7,8,10):
            if rng.random()<.337: continue
            r = inner+row*depth+.123
            for i in range(rng.randint(2,6)):
                a = ((sector+.5)/7-.5)*pi+((i-2.5)*.369+rng.uniform(-.076,.076))/r
                x,v,z = polar(r,a,lip+(row+1)*riser-.014)
                seated(Player(b,x,v,z,pi+a),rng.choice(('932d34','edab44','40556a','1d6263','496d92',ivory)),
                       rng.choice(hair),rng.choice(skin))
    place(b,'Концерт • публика')


def entablature(b,x,v,z,w,d,high=1.):
    for dz,h,extra,m in ((.043,.111,.0,ivory),(.169,.141,-.037,sand),
                         (.251,.041,.036,marmo),(.339,.134,-.014,peach),
                         (.433,.054,.116,ivory),(.487,.061,.216,marmo)):
        b.block(x,v,z+dz*high,w+extra,d+extra,h*high,m)
    n = max(1,round(w/.139))
    for j in range(n):
        u = x+w*((j+.5)/n-.5)
        b.block(u,v-.5*d-.037,z+.39*high,.086,.103,.107*high,ivory)


def column(b,x,v,z,h,m,order='ion',*,flutes=False):
    """Three orders sized by height, including the low proscenium screen."""
    r = h*(.079 if order=='stage' else .068)
    k = h/2.261
    b.block(x,v,z+.041*k,2.93*r,2.93*r,.083*k,ivory)
    lathe(b,x,v,[(z+a*h,q*r) for a,q in
                 ((.03,1.41),(.053,1.337),(.063,1.127),(.081,1.179),
                  (.093,1.034),(.339,1.013),(.849,.873),(.887,1.064))],m,12)
    if flutes:
        for j in range(7):
            a = .196+j*.459
            p = (x+.999*r*cos(a),v-.999*r*sin(a),z+.142*h)
            q = (x+.867*r*cos(a),v-.867*r*sin(a),z+.847*h)
            b.tube(p,q,r*.071,ivory,n=4)
    if order=='cor':
        lathe(b,x,v,[(z+.827*h,.917*r),(z+.916*h,1.207*r),
                     (z+.961*h,1.397*r)],sand,9)
        for i in range(9):
            a = i*2*pi/9
            b.tube((x+.84*r*cos(a),v+.84*r*sin(a),z+.851*h),
                   (x+1.314*r*cos(a),v+1.314*r*sin(a),z+.93*h),
                   r*.19,marmo,r*.294,n=5)
    else:
        lathe(b,x,v,[(z+.877*h,.876*r),(z+.934*h,1.307*r),
                     (z+.966*h,1.271*r)],ivory,10)
        for s in (-1,1):
            u = x+s*r*1.09
            b.tube((u,v-r*1.31,z+.919*h),(u,v+r*1.249,z+.919*h),
                   .403*r,marmo,n=8)
            b.tube((u,v-r*1.373,z+.919*h),(u,v-r*1.31,z+.919*h),.211*r,peach,n=7)
    b.block(x,v,z+.977*h,3.091*r,3.091*r,.051*h,marmo)


def pediment(b,x,v,z,w,h,d):
    polygon(b,[(x-w*.5,z),(x+w*.5,z),(x,z+h)],v,d,sand)
    polygon(b,[(x-w*.392,z+.064),(x+w*.392,z+.064),(x,z+h-.117)],v-.027,.137,peach)
    for s in (-1,1):
        polygon(b,[(x+u*w*s,z+t) for u,t in
                   ((.0,h),(.553,-.071),(.553,.046),(.0,h+.126))][::s],v-.133,d+.26,ivory)
        b.block(x+w*.501*s,v-.019,z+.137,.141,.273,.181,marmo)
    b.block(x,v-.043,z+.031,w+.13,.19,.137,marmo)
    b.block(x,v+.037,z+h+.116,.167,.293,.174,marmo)


def gate(b,x,v,z,w,h,trim):
    pane(b,x,v-.021,z,w,h,night)
    for i in range(8):
        u = x+w*((i+.5)/8-.5)
        b.block(u,v-.039,z+h*.5,w*.118,.059,h,door)
    for s in (-1,1):
        b.block(x+s*(w*.5+trim*.5),v-.093,z+h*.5,trim,.199,h+.091,ivory)
        for t in (.169,.801):
            b.block(x+s*w*.236,v-.087,z+t*h,.466*w,.041,.027,'bronze')
        b.vertical(x+s*w*.109,v-.094,z+.391*h,z+.487*h,.017,gold,n=5)
    b.block(x,v-.084,z+h+trim*.418,w+2.61*trim,.255,trim,cut)
    b.block(x,v-.137,z+h+trim*.991,w+2.97*trim,.273,.077,ivory)
    b.block(x,v-.063,z+.876*h,w*.873,.023,.067,globe)


def podium():
    group('09  •  Просцениум')
    b = city_parts()
    for s in (-1,0,1):
        x = 4.563*s
        gate(b,x,4.169,.0,.651,1.064,.129)
        wash('Просцениум',(x,3.464,.34),(x,4.034,.671),3.43,.241)
    for j in range(-3,4):
        x = 2.2815*j
        for s in (-1,1):
            u = x+s*.584
            column(b,u,3.946,.074,1.143,ivory,'stage')
            b.block(u,3.937,.043,.421,.496,.086,cut)
        b.block(x,3.947,1.263,1.677,.503,.139,sand)
        if j%2==0:
            pediment(b,x,3.729,1.303,1.619,.211,.457)
    b.block(0,3.984,1.417,17.41,.496,.117,sand)
    for s in (-1,1):
        for i in range(9):
            h = apron*(i+1)/9.
            b.block(7.441*s,1.316+i*.316,h*.5-.074,1.69,.341,h+.147,cut)
            b.block(7.441*s,1.289+i*.316,h,1.707,.367,.043,sand)
            b.block(8.643*s,1.31+i*.316,h*.5,.713,.369,h+.184,wall)
            b.block(8.643*s,1.29+i*.316,h+.103,.724,.367,.079,ivory)
    place(b,'Proscaenium')


def cella():
    group('10  •  Скена')
    b = city_parts()
    rng = Random(416)
    # Stone wall enclosing the three portals, missing a section to the east.
    x = -8.534
    while x<8.443:
        w = min(rng.uniform(.619,1.217),8.601-x)
        u = x+w*.5
        z = (3.361 if u<-5.931 else 5.393 if u<2.143 else 7.887 if u<7.09 else 6.471)
        high = z+rng.uniform(-.517,.217)
        # Neighbouring blocks meet along their side edges. Even a thin
        # overlap leaves two coplanar faces on the front of the wall.
        b.block(u,8.347,(high+apron)*.5-.044,w,1.031,high-apron+.086,wall)
        b.block(u,8.33,high-.044,w-.007,1.127,.141,rng.choice(blocks))
        n = max(1,round((high-apron)/.323))
        step = (high-apron)/n
        for j in range(n):
            k = (j+.5)*step
            if j%5!=0:
                b.block(u,7.879,apron+k,w-.017,.119,step-.019,rng.choice(blocks))
        x += w
    for x in (-4.617,.0,4.617):
        gate(b,x,7.831,apron,1.12,1.951,.167)
        wash('Porta',(x,6.703,1.689),(x,7.731,2.497),6.437,.397)
    for x,z in ((-6.413,3.273),(-3.46,4.894),(2.311,5.477),(6.73,7.974)):
        h = z-apron
        b.block(x,7.644,apron+h*.5,.639,.428,h,cut)
        b.block(x,7.617,z,.734,.479,.171,sand)
    place(b,'Scaena • Valvae')


def portico(x,z,w,n,high,roof=False):
    b = city_parts()
    front = 6.61
    h = 2.821 if not high else 2.473
    b.block(x,7.214,z+.144,w,1.681,.297,wall)
    b.block(x,7.147,z+.291,w+.086,1.649,.127,sand)
    for j in range(n):
        u = x+(j/(n-1)-.5)*(w-.549)
        column(b,u,front,z+.349,h,(ivory,sand,marmo)[j%3],
               'cor' if high else 'ion',flutes=True)
        if j==0 or j==n-1:
            column(b,u,7.561,z+.349,h,cut,'cor' if high else 'ion')
        wash('Колона',(u-.193,front-.417,z+.387),(u,front,z+.417*h),
             2.983,.221,'ffd79d')
    top = z+.349+h
    entablature(b,x,7.091,top,w,1.59)
    if roof:
        pediment(b,x,6.313,top+.501,w,w*.164,1.583)
    place(b,'Scaena • '+('Corinthian' if high else 'Ionic'))
    return top+.514


def theatre():
    cella()
    # A surviving two-storey western portico and the lower remnant opposite.
    high = portico(4.79,apron,4.917,4,False)
    portico(4.79,high,4.38,4,True,True)
    z = portico(-2.097,apron,2.741,2,False)
    b = city_parts()
    for x,h in ((-7.776,1.41),(-6.337,2.294),(7.986,1.391)):
        column(b,x,6.691,apron+.213,h,sand)
        b.block(x,6.711,apron+.113,.734,.739,.231,cut)
    for x,h in ((-3.073,1.093),(-1.169,1.768)):
        column(b,x,6.611,z+.137,h,ivory,'cor')
        b.block(x,6.631,z+.078,.629,.651,.166,cut)
    place(b,'Scaena • East')


def statue(b,x,v,z,h,pose):
    """Draped marble figure standing in the portico."""
    k = h/1.309
    frieze(b,x,v,[(z,.579*k,.477*k),(z+.101*k,.591*k,.497*k),
                  (z+.127*k,.499*k,.386*k),(z+.287*k,.486*k,.394*k),
                  (z+.316*k,.551*k,.456*k)],sand)
    y = z+.316*k
    def p(a,d,t):
        return x+h*a,v+h*d,y+h*t
    for s in (-1,1):
        b.tube(p(s*.061,-.073,.026),p(s*.063,.023,.054),.034*h,marmo,.041*h,n=6)
    b.tube(p(.024,0.,.041),p(-.021,.016,.473),.117*h,ivory,.096*h,n=9)
    b.tube(p(-.023,.014,.44),p(.017,.0,.762),.089*h,ivory,.139*h,n=9)
    for j in range(5):
        b.tube(p(.021+.053*(j-2),-.074,.059),p(-.019+.041*(j-2),-.081,.476),
               .019*h,marmo,.011*h,n=5)
    b.tube(p(.119,-.061,.761),p(-.114,-.084,.539),h*.043,marmo,h*.047,n=6)
    b.tube(p(.0,.014,.717),p(.0,.0,.856),.087*h,ivory,.042*h,n=7)
    lathe(b,x,v-.017*h,[(y+t*h,r*h) for t,r in
                          ((.831,.019),(.876,.061),(.934,.076),(.976,.061),(.997,.027))],marmo,8)
    for s in (-1,1):
        elbow = p(s*.149,-.044,.564)
        hand = p(s*.063,-.166,.599) if pose*s>0 else p(s*.124,-.068,.421)
        b.tube(p(s*.084,.0,.746),elbow,h*.067,ivory,h*.053,n=6)
        b.tube(elbow,hand,h*.046,marmo,h*.037,n=6)


def antiquities():
    group('11  •  Скулптура')
    b = city_parts()
    for x,z,h,w,hand in ((-2.087,1.831,1.663,1.064,-1),
                          (4.791,5.514,1.419,.899,1)):
        arch(b,x,7.811,z-.014,w,h*1.479,.461,base,11)
        archivolt(b,x,7.719,z+h*1.479-.477,w*.5,.461,.117,.157,ivory)
        for s in (-1,1):
            b.block(x+s*(w*.5+.061),7.73,z+h*.729-.243,.123,.149,h*1.496-.459,sand)
        statue(b,x,7.123,z,h,hand)
        wash('Статуя',(x,6.489,z+.191),(x,7.14,z+h*.789),3.331,.443,'ffffe6')
    place(b,'Scaena • Statuary')


def spandrel(b,x,d,z,r,h,deep):
    p = [(x-r,h)]
    p += [(x-r*cos(i*pi/17),z+r*sin(i*pi/17)) for i in range(18)]
    polygon(b,p+[(x+r,h)],d,deep,wall)
    for i in range(13):
        start = i*pi/13+.004
        end = (i+1)*pi/13-.004
        archivolt(b,x,d-.127,z,r,r,.266,.214,stone[(i+1)%6],3,start,end)


def wings():
    group('12  •  Каменни сводове')
    rng = Random(366)
    for s in (-1,1):
        b = city_parts()
        # Vaulted side entrances open towards the orchestra. The upper
        # treads of each wedge step down to meet the ruined walls.
        height = 2.741
        for sign in (-1,1):
            b.block(sign*1.353,1.643,1.061,.799,3.317,3.361,wall)
            b.block(sign*1.076,-.046,.594,.186,.161,1.469,cut)
            for i in range(5):
                b.block(sign*1.351,-.089,.154+i*.313,.726,.236,.29,
                        stone[(i+2*sign)%6])
        spandrel(b,0,-.037,1.334,.956,height,3.437)
        b.block(.0,1.644,height+.057,3.671,3.521,.167,sand)
        b.block(.0,1.63,-.159,3.726,4.087,.237,cut)
        for i in range(3):
            t = .033+.837*i
            b.block(0,t,2.89,3.473,.747,.179,rng.choice(blocks))
        place(b,'Parodos',8.961*s,2.223,.0,-s*pi*.5)
        wash('Parodos',(s*8.436,1.983,.117),(s*10.631,2.27,1.447),5.618,.334)
        b = city_parts()
        for i in range(4):
            x = s*(9.414+i*.67)
            v = 5.194+.279*i
            h = (2.791,2.477,1.161,1.797)[i]
            b.block(x,v,h*.5-.297,.67,2.461,h+.549,wall)
            b.block(x,v,h,.697,2.519,.163,stone[(i+1)%6])
        for i in range(3):
            x = s*(9.637+i*.817)
            v = 3.177
            h = (1.334,.778,.514)[i]
            frieze(b,x,v,[(2.814,.67,.679),(2.983,.719,.693),
                            (3.069,.536,.571),(3.629,.531,.527)],cut)
            b.vertical(x,v,3.61,3.61+h,.167,sand,.151,n=12)
        place(b,'Parodos • Paraskenion')


civic = District('Капана',517,.087,roof_course=.122,clear=(-46.,16.))
walls = ('redbrick','cream','white','sage','ochre','cream','white','terracotta',
         'white','blue','rose','cream','white','white','cream','ochre','rose')
roofs = ('tile',city_pantiles('Керемиди • червени','c4573a','8a3322'),'redtile','tile',city_pantiles('Керемиди • печени','b95630','7c3620'),
         city_pantiles('Керемиди • светли','c9683a','91431f'),'redtile')


def skyline():
    """The last houses of the old town, along the edge of the hill on both sides of the theatre."""
    group('13  •  Старинен Пловдив')
    r = Random(913)
    for v,span,intervals in ((10.746,2.417,((-52.,-15.4),(15.3,52.))),
                             (7.331,2.328,((-52.,-16.174),(15.797,52.)))):
        for start,end in intervals:
            x = start
            while end-x>1.873:
                w = min(end-x-.127,r.uniform(1.931,3.596))
                u = x+w*.5
                z = grade(u,v+span*.6)-.091
                floors = r.choice((2,3,3,3,4))
                h = floors*r.uniform(.526,.619)+.636
                a = turn+r.uniform(-.128,.119)
                civic.house(*world(u,v),z,w,span,h,floors,r.choice(walls),r.choice(roofs),
                            a,style=r.choice(('hip','hip','gable','hip')),
                            rise=r.uniform(.471,.837),bays=max(3,round(w/.547)),
                            chimneys=int(r.random()<.55),trim='linen')
                x += w+r.uniform(.243,.848)


# The plain lies thirty metres below the stage, so the town starts under the edge of the hill.
bd.air(day='a3c0e2',evening='a79fc4')
sight = bd.Lens()
town = bd.City('Пловдив',1874,start=2.,near=14.,far=84.,level=-2.4,top=.4175,turn=.2,shrink=.36,cell=(9.4,7.6),
               storey=.5,pitch=.37,street=.6,haze=(.05,.4))


def behind(x,d):
    """Distance from the centre of the orchestra towards the stage and beyond."""
    return (d-plan[1])*cos(turn)-(x-plan[0])*sin(turn)


class Tepe:
    """A syenite hill: a wooded skirt around a core of bare rock."""
    rocks = ('8f7f72','a2917f','7a6d66','b3a18b')
    greens = ('5d7040','71824a','4c6139','87904f')

    def __init__(self,name,u,top,d,w,l,seed,*,core=.42,bare=.5,trees=160,haze=None):
        """The summit appears at u and top in the frame. w and l are the foot in metres."""
        self.x,peak = sight.at(u,top,d)
        self.d,self.w,self.l,self.core = d,w,l,core
        self.rng,self.seed = Random(seed),seed
        self.h = 1.
        # The last streets climb the foot of the hill.
        town.hill(self.x,d,.5*w,.2*(peak-town.ground(self.x,d)),.5*l)
        rise = self.z(self.x,d)-town.ground(self.x,d)
        self.h = h = (peak-town.ground(self.x,d))/rise
        n,m = 24,84
        def loose(i,j):
            k = i<n and i>2
            return self.point((i+.42*k*self.rng.uniform(-1,1))/n,(j+.42*k*self.rng.uniform(-1,1)+.5*(i%2))*tau/m)
        vs = [(self.x,d,self.z(self.x,d))]+[loose(i,j) for i in range(1,n+1) for j in range(m)]
        fs = [(0,1+j,1+(j+1)%m) for j in range(m)]
        for i in range(n-1):
            for j in range(m):
                a,b = 1+i*m+j,1+i*m+(j+1)%m
                fs += [(a,a+m,b+m),(a,b+m,b)]
        ids = []
        for f in fs:
            p,q,r = (Vector(vs[k]) for k in f)
            normal = (q-p).cross(r-p).normalized()
            s = (p+q+r)/3
            t = self.radius(s.x,s.y)
            stony = 1.15*bare+.5*(.62-t)+.55*(.74-abs(normal.z))+.3*(self.rng.random()-.5)>.5
            ids.append(self.rng.randrange(4)+4*(not stony))
        air = town.haze if haze is None else haze
        mats = [bd._matter(t,air,town.sky,shade=.68,grain=2.6) for t in self.rocks+self.greens]
        mesh(name,[xyz(*v) for v in vs],fs,mats,indices=ids)
        for p,q in ((.9,.4),(.72,.7),(.42,.9)):
            town.reserve(self.x,d,p*w,q*l)
        for _ in range(trees):
            t,a = sqrt(self.rng.uniform(.02,1.)),self.rng.uniform(0,tau)
            if self.rng.random()<.25+1.1*t-.4*bare:
                size = town.storey*town.size(d)*self.rng.uniform(.6,1.15)*(.6+.5*t)
                x,y,z = self.point(t,a)
                town.tree(x,y,size,z-.25*size)

    def radius(self,x,d):
        return hypot((x-self.x)/(.5*self.w),(d-self.d)/(.5*self.l))

    def point(self,t,a):
        k = 1.+.08*sin(2*a+self.seed)+.05*sin(3*a+1.7*self.seed)+.03*sin(7*a-self.seed)
        x,d = self.x+.5*self.w*t*k*cos(a),self.d+.5*self.l*t*k*sin(a)
        return x,d,self.z(x,d)-(.12 if t==1. else 0.)

    def z(self,x,d):
        t = min(1.,self.radius(x,d))
        rock = 1/(1+(t/self.core)**4)
        edge = 1/(1+self.core**-4)
        rise = .52*(rock-edge)/(1-edge)+.48*(1-t*t*(3-2*t))
        s = 7./self.w
        rough = float(bd._fractal(np.array(x*s),np.array(d*s),self.seed,4,.6))
        crag = abs(float(bd._noise(np.array(x*s*1.9),np.array(d*s*1.9),self.seed+9)))-.3
        wild = min(1.,max(0.,5.*t-.45))
        return town.ground(x,d)+self.h*(rise*(1.+.2*wild*rough)+.2*wild*crag*min(1.,2.*rise))

    def top(self):
        return self.x,self.d,self.z(self.x,self.d)


def sahat():
    """The Clock Tower on the rock of Danov Hill."""
    b = city_parts()
    lathe(b,0,0,[(-.436,.506),(1.486,.453),(1.556,.507)],wall,8,pi/8)
    lathe(b,0,0,[(1.537,.471),(2.219,.437),(2.27,.514)],ivory,8,pi/8)
    b.tube((0.,-.423,1.887),(0.,-.462,1.887),.177,night,n=12)
    b.tube((0.,-.463,1.887),(0.,-.49,1.887),.149,ivory,n=12)
    b.block(.037,-.497,1.916,.101,.021,.026,night)
    b.block(0.,-.511,1.856,.024,.027,.174,night)
    lathe(b,0,0,[(2.253,.577),(2.376,.431),(2.517,.226)],'slate',8,pi/8)
    for j in range(8):
        a = pi*(j+.5)/4
        b.vertical(.201*cos(a),.201*sin(a),2.493,2.869,.024,'reveal',n=5)
    b.vertical(0.,0.,2.583,2.711,.089,gold,.046,n=8)
    b.vertical(0.,0.,2.837,3.154,.336,'slate',.024,n=8)
    b.vertical(0.,0.,3.114,3.332,.019,gold,n=5)
    return b


def alyosha():
    """The stone soldier on his granite pedestal, seventeen metres in all."""
    b = city_parts()
    figure,granite = 'c4beb4','8f8a86'
    frieze(b,0,0,[(-.4,1.5,1.5),(.06,1.5,1.5)],granite)
    frieze(b,0,0,[(.06,.74,.74),(.62,.66,.66)],granite)
    for s in (-1,1):
        b.vertical(.1*s,0,.6,1.02,.075,figure,.088,n=7)
    lathe(b,0,0,[(.95,.19),(1.12,.2),(1.18,.17),(1.42,.22),(1.52,.2),(1.56,.08)],figure,10,stretch=.7)
    for s in (-1,1):
        b.tube((.21*s,0,1.5),(.25*s,-.04,1.02),.062,figure,.05,n=6)
    b.tube((.27,-.06,1.12),(.12,-.12,.72),.024,granite,.018,n=5)
    lathe(b,0,0,[(1.55,.06),(1.6,.085),(1.7,.095),(1.76,.07),(1.79,.02)],figure,9)
    return b


def antenna(h,cabin=True):
    """A guyed relay mast in red and white with its drums and a red lamp."""
    b = city_parts()
    r = .022*h
    for i in range(7):
        b.vertical(0,0,i*h/7,(i+1)*h/7,r*(1.5-.17*i),('c9472f','efe9df')[i%2],r*(1.5-.17*(i+1)),n=5)
    for z,a in ((.42,.4),(.5,2.6),(.62,5.1),(.66,1.6)):
        q = (.05*h*cos(a),.05*h*sin(a),z*h)
        b.tube((0,0,z*h),q,.5*r,'reveal',n=4)
        b.block(*q,.06*h,.06*h,.06*h,'efe9df')
    b.block(0,0,h,2.2*r,2.2*r,2.2*r,bd._spark('ff4a30',9.))
    if cabin:
        b.block(.09*h,.05*h,.04*h,.26*h,.18*h,.1*h,'b9b0a0')
    return b


saffron,stucco = 'e6cb95','f3ead9'


def louis():
    """The cathedral of Saint Louis: half-columns and statues on its front, under a gable."""
    b = city_parts()
    trim,roof = stucco,'a8563c'
    w,l,eave,ridge = 2.7,5.4,1.9,2.75
    b.block(0,0,.5*eave,w,l,eave,saffron)
    b.add([(-.55*w,-.5*l,eave),(.55*w,-.5*l,eave),(0,-.5*l,ridge),(-.55*w,.5*l,eave),(.55*w,.5*l,eave),(0,.5*l,ridge)],
          [(0,3,5,2),(4,1,2,5)],roof)
    b.face([(.5*w,.5*l,eave),(-.5*w,.5*l,eave),(0,.5*l,ridge-.04)],saffron)
    for s,a in ((1,pi/2),(-1,-pi/2)):
        for i in range(7):
            y = ((i+.5)/7-.5)*l
            bd._pane(b,0,0,a,.5*w+.012,s*y,.5,.34,.95,'smoke')
            b.block(s*(.5*w+.03),y+.5*l/7,.5*eave,.08,.12,eave,trim)
        b.block(s*(.5*w+.04),0,eave-.06,.12,l*1.01,.14,trim)
    front = -.5*l
    b.block(0,front-.3,.07,w*1.16,.7,.14,'d8cdb8')
    b.block(0,front-.02,.5*eave+.1,w*1.05,.12,eave+.2,saffron)
    for i in range(4):
        x = (i-1.5)*.78
        b.vertical(x,front-.1,.12,1.68,.13,trim,.112,n=10)
        b.block(x,front-.12,1.74,.32,.24,.15,trim)
        b.block(x,front-.12,.19,.32,.24,.14,trim)
    b.block(0,front-.12,1.93,w*1.12,.36,.24,trim)
    polygon(b,[(-.58*w,2.05),(.58*w,2.05),(0,2.78)],front-.12,.3,trim)
    polygon(b,[(-.42*w,2.13),(.42*w,2.13),(0,2.62)],front-.29,.05,saffron)
    for x,z in ((-.53*w,2.05),(0,2.76),(.53*w,2.05)):
        b.vertical(x,front-.14,z,z+.36,.085,trim,.05,n=6)
        b.block(x,front-.14,z+.41,.085,.085,.1,trim)
    for x in (-.78,0,.78):
        bd._pane(b,0,0,0,-front+.09,x,.14,.42,1.2 if not x else .95,'honey')
    return b


def campanile():
    """The bell tower of 1898, Florentine in style, with a small dome and a cross on top."""
    b = city_parts()
    trim,metal,t = stucco,'4d5a55',1.06
    bd._shaft(b,0,0,0,5.05,t,saffron,trim,4,'smoke')
    for i in (-1,1):
        for j in (-1,1):
            b.block(.46*i*t,.46*j*t,2.52,.16*t,.16*t,5.05,trim)
    frieze(b,0,0,[(5.02,1.08*t,1.08*t),(5.2,1.36*t,1.36*t),(5.34,1.36*t,1.36*t)],trim)
    bd._square(b,0,0,[(5.34,.84*t),(6.02,.84*t)],saffron)
    for k in range(4):
        for u in (-.19,.19):
            bd._pane(b,0,0,k*pi/2,.43*t,u*t,5.42,.25*t,.5,'smoke')
    frieze(b,0,0,[(6.,.9*t,.9*t),(6.06,1.06*t,1.06*t),(6.14,1.06*t,1.06*t)],trim)
    lathe(b,0,0,[(6.14,.45*t),(6.34,.45*t)],trim,12)
    lathe(b,0,0,[(6.32,.51*t),(6.4,.5*t),(6.62,.44*t),(6.82,.31*t),(6.97,.14*t),(7.08,.04*t)],metal,12)
    b.tube((0,0,7.05),(0,0,7.62),.026,gold,n=4)
    b.block(0,0,7.42,.24,.04,.04,gold)
    return b


def marina():
    """Saint Marina: the wooden tiers of its bell tower over the north gate, a low basilica behind."""
    b = city_parts()
    plaster,wood,shingle = 'ead9bd','7a5638','4a4340'
    b.block(-1.5,2.1,.75,2.4,4.4,1.5,plaster)
    frieze(b,-1.5,2.1,[(1.5,2.7,4.7),(1.64,2.7,4.7),(2.3,.16,2.4)],'a8563c')
    for y in (.7,1.7,2.7,3.7):
        bd._pane(b,-1.5,2.1,pi/2,1.212,y-2.1,.5,.26,.7,'smoke')
        bd._pane(b,-1.5,2.1,-pi/2,1.212,2.1-y,.5,.26,.7,'smoke')
    b.block(0,0,.55,1.14,1.14,1.1,plaster)
    bd._pane(b,0,0,0,.58,0,0,.46,.86,'smoke')
    z,w = 1.1,.94
    for k in range(4):
        rise = .72-.07*k
        for i in (-1,1):
            for j in (-1,1):
                b.vertical(.42*i*w,.42*j*w,z,z+rise,.055*w,wood,n=4)
        bd._square(b,0,0,[(z,.66*w),(z+rise,.66*w)],'5a3f2b')
        b.block(0,0,z+.11,.96*w,.96*w,.1,wood)
        bd._square(b,0,0,[(z+rise-.04,1.44*w),(z+rise+.05,1.4*w),(z+rise+.24,.74*w)],shingle)
        z,w = z+rise+.12,w*.84
    bd._square(b,0,0,[(z+.02,.74*w),(z+.5,.03*w)],shingle)
    b.tube((0,0,z+.4),(0,0,z+.82),.02,gold,n=4)
    b.block(0,0,z+.68,.16,.03,.03,gold)
    return b


def warehouse(l,w,floors,tone,trim='efe3cb',roof='9a4c36'):
    """A tobacco store: long rows of windows, a stepped gable at either end."""
    b = city_parts()
    pitch,storey = .42,.46
    n = max(6,round(l/pitch))
    l,h = n*pitch,floors*storey
    skin = bd.facade(tone,pitch,storey,pane=(.44,.56),frame=trim,lit=.16)
    b.block(0,0,.5*h,l,w,h,skin)
    for z in (.5*storey-.2,h):
        b.block(0,0,z,l+.12,w+.12,.09,trim)
    top = h+.27*w
    b.add([(-.5*l,-.54*w,h),(.5*l,-.54*w,h),(.5*l,.54*w,h),(-.5*l,.54*w,h),(-.5*l,0,top),(.5*l,0,top)],
          [(0,1,5,4),(2,3,4,5)],roof)
    for s in (-1,1):
        for k,(a,q) in enumerate(((1.02,.1),(.72,.42),(.42,.74),(.16,1.06))):
            b.block(s*(.5*l-.02),0,h+.5*q*.3*w,.16,a*w,q*.3*w+.08,tone)
        b.block(s*(.5*l+.08),0,h+.42*(top-h),.03,.2*w,.2*w,'smoke')
        b.block(s*(.5*l-.02),-.5*w,.5*h,.2,.14,h,trim)
    for x in (-.22*l,.2*l):
        b.block(x,.12*w,top+.05,.2,.2,.4,tone)
    return b


def stronghold():
    """The church fortress of Asen: a long upper chapel, a square tower over its porch."""
    b = city_parts()
    stone,tiles = 'cdb597','9c5a42'
    b.block(.1,0,.42,1.5,.62,.84,stone)
    frieze(b,.1,0,[(.84,1.58,.7),(1.02,1.5,.06)],tiles)
    b.block(-.62,0,.7,.46,.64,1.4,stone)
    frieze(b,-.62,0,[(1.4,.54,.72),(1.6,.04,.06)],tiles)
    lathe(b,.3,0,[(.9,.24),(1.28,.24)],stone,8)
    lathe(b,.3,0,[(1.28,.29),(1.48,.02)],tiles,8)
    for x in (-.3,.02,.34,.66):
        bd._pane(b,x,0,0,.315,0,.42,.15,.3,'honey')
    for k in (0,1):
        bd._pane(b,-.62,0,0,.325,0,.3+.55*k,.16,.34,'honey')
    return b


def car(paint,away):
    """A few painted boxes. The lamps show which way it drives."""
    b = city_parts()
    b.block(0,0,.1,.2,.44,.11,paint)
    b.block(0,-.02,.19,.17,.24,.08,'smoke')
    for s in (-1,1):
        b.block(.065*s,-.225,.11,.045,.02,.035,bd._spark('ff4a30',4.) if away else bd._spark('fff0d0',4.5))
    return b


def boulevard():
    """Tsar Boris III, where it leaves the tunnel under the theatre."""
    way = [town.spot(u,top) for u,top in ((-5.95,.476),(-6.,.462),(-6.03,.449),(-5.95,.437),(-5.8,.427),(-5.55,.4185))]
    town.avenue(way,2.)
    r = Random(77)
    for i,(x,d,u,v) in enumerate(bd._walk(way,.9)):
        side = r.choice((-1,1))
        if d>15. and r.random()<.42:
            k = town.size(d)
            q = x+v*side*.17*2.*k,d-u*side*.17*2.*k
            bd.put(car(r.choice(('c94f3d','e9e4da','3f5a78','d9b04a','4a4f55','b9c2c6')),side>0),'Тракия • кола',
                   *q,town.ground(*q)+.08*k,atan2(v,u)-pi/2,haze=town.air(d),scale=k)


def horizon():
    group('14  •  Тракия')
    # A slight rise, or the roofs in front would hide the stadium.
    arena = town.spot(-8.05,.4205)
    town.hill(*arena,7.,1.1,6.)
    boulevard()
    hill = Tepe('Сахат тепе',6.95,.398,31.,17.,12.,41,core=.36,bare=.42,trees=330)
    bd.put(sahat(),'Часовникова кула',*hill.top(),turn,haze=.08,flood=.4,scale=.92)
    x,d = hill.x+2.4,hill.d+.6
    bd.put(antenna(2.1),'Ретранслатор',x,d,hill.z(x,d)-.1,.3,haze=.1)
    hill = Tepe('Младежки хълм',8.15,.3735,72.,30.,15.,17,core=.5,bare=.12,trees=420,haze=.44)
    x,d,z = hill.top()
    bd.put(antenna(2.3),'Телевизионна кула',x,d,z-.1,.4,haze=.2)
    bd.put(antenna(1.5,False),'Антена',x+1.1,d,hill.z(x+1.1,d)-.1,.9,haze=.2)
    hill = Tepe('Бунарджик',9.75,.386,50.,21.,13.,63,core=.4,bare=.3,trees=380)
    bd.put(alyosha(),'Альоша',*hill.top(),turn,haze=.14,flood=.6)
    town.put(louis(),*town.spot(-9.,.4665),-.14,name='Свети Лудвиг',haze=.05,flood=.35,clear=.2)
    town.put(campanile(),*town.spot(-7.02,.465),turn+.16,name='Свети Лудвиг • Камбанария',haze=.05,flood=.4,clear=.2)
    town.put(marina(),*town.spot(-5.36,.4705),turn+.06,name='Света Марина',haze=.04,flood=.35,clear=.12)
    for u,top,l,tone,roof in ((-8.35,.4365,4.6,'b0614a','7f4535'),(-4.55,.4355,4.4,'d3a468','8d4a39')):
        x,d = town.spot(u,top)
        town.put(warehouse(l/town.size(d),1.9,6,tone,roof=roof),x,d,town.turn,name='Тютюнев склад',flood=.12,
                 scale=town.size(d),clear=.6)
    town.put(bd.domed(3.4,cap='c99a3e',wall='cream',turrets=4,wings=1.15,ribs=True),*town.spot(-9.25,.4325),
             turn,name='Храм',flood=.4)
    town.put(bd.stadium(4.4,3.4,.75,masts=4),*arena,town.turn,name='Стадион',sink=-.2)

    def district(x,d):
        u,top = sight.see(x,d,town.ground(x,d)+2.4*town.size(d))
        r,t = town.rng.random(),(d-14)/70
        if -2.7<u<5.6 and top>.42:
            return None    # out of sight behind the stage
        if hypot(x-arena[0]+.8,.6*(d-arena[1]+4.5))<4.4:
            return 'park'
        if t<.34:
            return 'park' if r<.08 else 'quarter'
        if -3.2<u<2. and t>.6:
            return 'estate'
        if t<.7:
            return 'estate' if r<.2 else 'industry' if r<.26 else 'park' if r<.38 else 'quarter'
        return 'villas' if r<.46 else 'estate' if r<.68 else 'park' if r<.88 else 'industry'

    town.fill(district,walls=('e8d6b4','dcbb8c','d2a47e','dfd4c0','c6b8a2','c98f72','d3c9b2'),
              roofs=('b5583a','a04a33','c26a47','8d4a39','a8563c'),roof=('hip','hip','hip','gable','gable','flat'),
              floors=(3,4,4,5),rise=.22,where=lambda x,d: behind(x,d)>13.1,apron=.5,lit=.33,lamps=4,
              leafy=1.1,cypress=.08,slabs=(6,8,8,10),glow=.8,
              trees=('465f34','5f7a3e','39532f','7a8b45'))
    town.stats()


def rhodopes():
    group('15  •  Родопи')
    plain = bd.plain('Тракийска низина',311,near=82.,far=128.,level=town.ground(0.,84.)-.12,top=.4015,turn=.3,
                     haze=(.26,.44),fill=False,villages=.08,woods=.12)
    # Carry the fields on under the edge of the town, out of sight.
    plain.start = 52.
    plain.fill(plain.farmland,paving='93905a',lamps=0,glow=.12,cypress=.45,roofs=('a65a41','8c4c3a','74504a'),
               walls=('efe6d6','e6d3b0','d9b48e'))
    bd.mountains('Персенк',[(-31,1.7),(-25,2.),(-21,1.8),(-17.6,2.15),(-14.4,2.4),(-11.6,2.16),(-8.8,2.3),(-6.2,2.12),(-3,2.2),
                 (.6,2.3),(3.4,2.62),(5.8,2.66),(8.4,2.42),(10.8,2.55),(13.6,2.3),(16.4,2.36),(19.4,2.),(23,1.7),(31,1.5)],
                 d=168.,foot=.4,haze=.56,sky=.16,rugged=.42,treeline=1.3,cover=('50685c','6d7d62'),soft=True,seed=5,detail=.8)
    wall = bd.mountains('Родопи',[(-31,.9),(-25,1.2),(-22,.75),(-20.6,.5),(-18.4,1.),(-15.4,1.45),(-12.2,1.7),(-9.4,1.42),(-6.8,1.95),
                 (-4.2,2.3),(-1.8,2.06),(.6,2.55),(3.,2.3),(5.4,1.86),(7.8,1.5),(10.2,1.86),(12.8,1.66),(15.6,1.3),(18.6,1.5),
                 (21.6,1.2),(25,1.1),(31,.9)],d=150.,foot=.4005,haze=.3,sky=.08,rugged=.6,treeline=1.5,
                 cover=('3d5a4c','5e7551'),rock=('8d8683','6f6b72'),canopy=.03,seed=12,spread=8.,lights=(150,-22.,22.))
    x,d,z = wall.slope(-7.9,.6)
    rock = city_parts()
    lathe(rock,0,0,[(-2.8,3.1),(-1.6,2.1),(-.7,1.35),(-.15,1.),(.0,.8)],'53624f',9,.3)
    bd.put(rock,'Асенова скала',x,d-.5,z+.45,.35,haze=.3,paint=True,scale=.8)
    bd.put(stronghold(),'Асенова крепост',x,d-.5,z+.45,.35,haze=.3,flood=.8,paint=True,scale=.8)


shades = {
    'cypress': ('09251d','153722','274e2a','49702f','79963a'),
    'plane': ('163420','334c1e','55762b','839834','b1ad4a'),
    'walnut': ('1b2816','374924','586a21','788d29','9caa33'),
    'olive': ('233427','445934','677442','879359','a6b277'),
    'rose': ('132e17','294123','526b1e','74822c','9a9c4c')
}
leaves = {s:[foliage(s+' • '+h,h) for h in palette] for s,palette in shades.items()}


def crown_mesh(b,x,v,z):
    ob = place(b,'Linden canopy • Чинар',x,v,z)
    ob['breeze'] = .326


def cluster(b,p,rise,span,kind,r,density):
    """Faceted shaded core, with leaf sprays breaking the outer contour."""
    palette = leaves[kind]
    for i,(k,w) in enumerate(((-.931,.163),(-.497,.886),(.137,1.),(.74,.721),(.94,.236))):
        row = []
        for j in range(7):
            a = pi*j*2/7+i*.361
            t = w*r.uniform(.894,1.147)
            row.append(p+Vector((span*cos(a)*t,span*sin(a)*t,rise*(k+.076*sin(3*a)))))
        for j in range(7):
            if i:
                panel(b,[prev[j-1],prev[j],row[j],row[j-1]],palette[r.choice((i-1,i-1,i))])
        if not i:
            panel(b,row[::-1],palette[0])
        prev = row
    panel(b,prev,palette[4])
    for j in range(8+24*density):
        a = 2.399*j
        y = r.uniform(-.874,.994)
        t = sqrt(1.-y*y)
        c = Vector((cos(a),sin(a),0.))
        l = Vector((-sin(a),cos(a),r.uniform(-.516,.546)))*span*.257
        q = p+t*span*r.uniform(.853,1.096)*c+up*y*rise
        k = .393*t*span*c+up*rise*(.193+y*.164)
        index = r.choice((1,2,2,3,4)) if y<.0 else r.choice((1,2,3,3,4))
        panel(b,[q-.437*k,q-l,q+k,q+l],palette[index])
        for i in range(density):
            m = q+k*.391+l*(i-.5)*.637
            panel(b,[m,m-l*.37+k*.184,m+k*.741,m+l*.349+k*.27],palette[min(index+i,4)])


def tree(x,v,h,kind,detail=1,z=None):
    base_z = grade(x,v) if z is None else z
    r = Random(round(x*741-v*319+h*353))
    b,c = city_parts(),city_parts()
    narrow = kind=='cypress'
    fork = Vector((r.uniform(-.021,.021),r.uniform(-.019,.019),.359))*h
    b.tube((0,0,-.251),fork,.024*h,bark,.016*h,n=6)
    if narrow:
        c.tube(fork,up*h*.887,.016*h,bark,.006*h,n=5)
        n = 11+detail*6
        for j in range(n):
            a = j*2.399
            t = j/(n-1)
            width = h*.0791*(1.-.764*t**3)
            p = Vector((cos(a)*width*.414,sin(a)*width*.414,h*(.237+.716*t)))
            cluster(c,p,h*(.157-.0837*t),width,kind,r,detail)
    else:
        n = 7+detail*4
        for i in range(n):
            t = i/(n-1)
            a = i*2.399
            width = h*r.uniform(.181,.257)
            v0 = width*(1.-.937*t**3)
            p = Vector((cos(a)*v0,sin(a)*v0,h*(.499+.308*t+r.uniform(-.047,.051))))
            c.tube(fork,p,.011*h,bark,.003*h,n=4)
            cluster(c,p,.973*width,width,kind,r,detail)
    place(b,'Чинар • Trunk',x,v,base_z)
    crown_mesh(c,x,v,base_z)


def greenery():
    group('16  •  Кипариси')
    r = Random(819)
    for start,end in ((-48.,-12.6),(12.6,49.)):
        u = start+r.random()
        while u<end:
            kind = r.choice(('plane','olive','walnut','plane','walnut','cypress'))
            h = r.uniform(1.716,3.314)
            if kind=='cypress':
                h *= 1.331
            tree(u,9.036+r.uniform(-.047,.119),h,kind,1)
            u += r.uniform(1.716,3.417)
    for s in (-1,1):
        for u,v,h in ((13.147,3.871,6.17),(14.316,5.213,5.117),
                      (12.461,6.621,4.317),(10.594,7.671,5.813)):
            tree(u*s,v,h*(1.074 if s>0 else .69),'cypress',2)
        for u,v,h,kind in ((13.316,1.367,3.237,'walnut'),(14.683,2.434,3.419,'plane'),
                           (16.411,4.289,4.317,'plane'),(17.046,2.716,2.144,'olive'),
                           (18.136,4.696,3.159,'walnut'),(19.416,2.711,3.916,'plane'),
                           (20.631,5.063,4.137,'cypress'),(21.647,3.416,2.96,'olive')):
            tree(s*u,v,h*(1. if s>0 else .937),kind,1)
    for u,v,h,kind in ((-7.933,9.167,5.871,'cypress'),(8.717,9.144,5.413,'cypress')):
        tree(u,v,h,kind,2)


oak = 'Орех'
scarlet = 'Оксид'
azure = 'Лазур'
lapis = 'Ултрамарин'
lime = 'Вар'
sun = 'Хром'
arabesque = 'Охра'
tiles = ('Нар','Мед','Глина')
surface(oak,'734420',.684,texture=('311e16',(9,15,1.31),.011))
surface(scarlet,'c5533c',.729,texture=('8a211e',(3,7,3),.013))
surface(azure,'74b6cf',.789,texture=('42819e',(6,3,5),.017))
surface(lapis,'30518a',.74,texture=('1a2953',(4,7,5),.013))
surface(lime,'fff6e4',.77,texture=('deccad',(9,9,4),.016))
surface(sun,'efb943',.753,texture=('c87929',(7,4,6),.024))
surface(arabesque,'ffe692',.611,texture=('ce8831',(13,14,8),.011))
for m,c,k in zip(tiles,('f28847','e46937','da7134'),('b83419','95301c','af4223')):
    surface(m,c,.71,texture=(k,(8,9,14),.019))


def rosette(b,x,v,z,r,m):
    """Painted sunbursts and sprays on the curved baroque gables."""
    for i in range(8):
        t = i*pi/4
        panel(b,[(x+q*r*cos(a),v,z+q*r*sin(a))
                 for a,q in ((t,.171),(t-.291,.654),(t,1.),(t+.291,.654))],m)
    b.tube((x,v-.026,z),(x,v+.031,z),r*.213,m,n=8)


def garland(b,x,v,z,w,m):
    rosette(b,x,v,z,.081*w,m)
    for s in (-1,1):
        for i in range(6):
            t = .066+i*.071
            y = .083*sin(t*12.7)
            p = x+s*t*w
            h = z+y*w
            q = x+s*(t+.076)*w
            k = z+.083*sin((t+.076)*12.7)*w
            panel(b,[(p,v,h),(q,v,k),(q,v,k+.021*w),(p,v,h+.021*w)][::s],m)
            panel(b,[(p,v,h),(q,v,h+.053*w),(q,v,h+.129*w),
                     (p+s*.013*w,v,h+.073*w)][::s],m)


def sash(b,x,v,z,w,h,r,ornament,detail):
    shade = r.choice(('cool','smoke','curtain','cool','curtain','amber','honey'))
    b.block(x,v-.023,z+h*.5,w+.156,.119,h+.111,oak)
    pane(b,x,v-.086,z,w,h,shade)
    b.block(x,v-.093,z+h*.5,.037,.041,h+.07,oak)
    for i in range(1,3):
        b.block(x,v-.096,z+i*h/3,w+.041,.034,.033,oak)
    b.block(x,v-.094,z-.041,w+.219,.166,.079,'timber')
    if detail:
        for s in (-1,1):
            b.block(x+s*(w*.5+.089),v-.034,z+h*.5,.031,.077,h+.163,ornament)
        archivolt(b,x,v-.071,z+h+.089,w*.5+.087,.101,.047,.057,ornament,8)
        rosette(b,x,v-.097,z+h+.177,.079,ornament)


def pantiles(b,w,d,h,r,paint,mode):
    half = w*.5
    end = half+.461
    style = mode=='museum'
    decorated = mode!='street'
    rise = 1.591 if style else r.uniform(.731,1.276)
    n = 54 if style else (27 if decorated else 18)
    tile_mix = r.choice((tiles,tiles,('tile','redtile','b84527'),
                         ('Нар','Глина','d3663a'),('Мед','c45a23','b45a29')))
    front = -.5*d-.471
    rear = .5*d+.44
    def wave(x):
        if not style:
            return .0
        t = x/half
        return (.391+.357*cos(2.514*pi*t)+.561*exp(-15*t*t))
    def eave(x):
        return front-.379-(.473*exp(-12*(x/half)**2) if style else .0)
    ridge_x = end*.571
    for i in range(n+1):
        x = (2*i/n-1)*end
        q = x*ridge_x/end
        level = h+wave(x)
        a = (x,eave(x),level+.119)
        c = (q,0.,h+rise)
        p = (x,rear,h+.119)
        if i:
            material = r.choice(tile_mix)
            panel(b,[last,a,c,top],material)
            panel(b,[top,c,p,back],material)
            panel(b,[(*last[:2],last[2]-.167),(*a[:2],a[2]-.167),a,last],oak)
            panel(b,[(back[0],rear,back[2]-.161),back,p,(p[0],rear,p[2]-.161)],oak)
            if style:
                xx = max(-half,min(half,x))
                xx0 = max(-half,min(half,last[0]))
                if xx>xx0:
                    y = front+.119
                    panel(b,[(xx0,y,h-.047),(xx,y,h-.047),
                             (xx,y,h+wave(xx)+.191),(xx0,y,h+wave(xx0)+.191)],paint)
                    if xx0<1.5 and xx>-1.5:
                        lo,hi = max(-1.5,xx0),min(1.5,xx)
                        q = y-.581
                        panel(b,[(lo,q,h+.069),(hi,q,h+.069),
                                 (hi,q,h+wave(hi)+.229),(lo,q,h+wave(lo)+.229)],paint)
            if decorated:
                wire(b,[last,a],.061,tiles[0])
                wire(b,[(last[0],last[1]-.024,last[2]-.137),
                        (a[0],a[1]-.024,a[2]-.137)],.027,arabesque if style else oak)
        if i in (0,n):
            panel(b,[a,p,c][::(-1 if i==0 else 1)],tiles[1])
            wire(b,[a,c,p],.081,tiles[0],6)
        if decorated or i%2==0:
            b.tube(a,c,.034,tile_mix[1],n=5)
            b.tube(p,c,.036,tile_mix[1],n=5)
        last,top,back = a,c,p
    b.tube((-ridge_x,0,h+rise),(ridge_x,0,h+rise),.091,tiles[0],n=7)
    for s in (-1,1):
        if s==1 and not style and r.random()<.614:
            continue
        u = s*half*r.uniform(.439,.807)
        v = r.uniform(-.233,.423)
        z = h+rise+r.uniform(-.214,.087)
        b.block(u,v,z-.361,.476,.423,1.586,ivory)
        b.block(u,v,z+.317,.526,.461,.156,oak)
        b.block(u,v,z+.439,.614,.56,.123,tiles[1])


def revival(x,v,w,d,h,a,paint,mode='street'):
    """A stone ground course carries a timber-braced projecting upper floor."""
    r = Random(round(x*732+v*117))
    b = city_parts()
    mid = h*.466
    museum = mode=='museum'
    detail = mode!='street'
    trim = arabesque if museum else lime
    front = -d*.5
    b.block(0,0,mid*.5-.11,w-.244,d,mid+.173,paint)
    b.block(0,0,.189,w-.183,d+.047,.633,wall)
    b.block(0,-.113,(h+mid)*.5,w,d+.477,h-mid+.064,paint)
    for i in (-1,1):
        b.block(0,-.119,mid+.073*i,w+.079,d+.537,.071,oak)
        b.block(i*(w*.5-.077),front-.394,(h+mid)*.5,.123,.127,h-mid,oak)
        b.block(i*(w*.5-.231),front-.393,(h+mid)*.5,.041,.109,h-mid,trim)
    n = 9 if museum else (5 if w>=5.119 else 4)
    span = (w-.624)/n
    bay = 3. if museum else 0.
    if museum:
        b.block(0,front-.566,(mid+h)*.5+.069,bay,.729,h-mid+.156,paint)
        b.block(0,front-.491,mid,bay+.121,1.073,.119,oak)
        b.block(0,front-.497,mid+.071,bay+.096,1.069,.043,trim)
        for s in (-1,1):
            for k in (.79,1.39):
                b.vertical(k*s,front-.771,.131,mid,.057,oak,.051,n=7)
                b.vertical(k*s,front-.771,.017,.429,.086,sand,n=8)
            garland(b,s*3.401,front-.376,h+.447,2.034,trim)
        garland(b,0,front-.947,h+.29,2.283,trim)
        rosette(b,.0,front-.951,h+.788,.257,trim)
        for i in range(3):
            b.block(0,front-.261-.344*i,.091-.041*i,3.116+.33*i,.381,.133,ivory)
    for j in range(n):
        u = (j-.5*(n-1))*span
        y = front-(.931 if abs(u)<.5*bay else .357)
        sash(b,u,y,mid+.641,span*.619,h*.267,r,trim,detail)
        if detail:
            garland(b,u,y-.019,mid+.291,span*.771,trim)
        if abs(u)>1.:
            sash(b,u,front,.593,span*.574,mid*.51,r,trim,detail)
    for s in (-1,1):
        x0 = s*(.377 if museum else .307)
        b.block(x0,front-.046,mid*.403,.763 if museum else .631,.164,mid*.801,oak)
        for i in range(3):
            pane(b,x0,front-.139,.169+i*.504,.473,.421,door)
        b.block(.074*s,front-.177,.913,.047,.071,.231,gold)
    b.block(0,front-.133,mid*.793,1.586,.173,.089,oak)
    for j in range(n+1):
        u = (j-.5*n)*span
        if abs(u)>.916:
            overhang = .853 if museum and abs(u)<1.514 else .409
            b.tube((u,front-.031,mid-.793),(u,front-overhang,mid-.093),
                   .066,oak,.097,n=6)
    for s in (-1,1):
        for j in range(4):
            y = (j-1.5)*d/4
            u = .5*w*s
            z = mid+.597
            b.block(u,y,z+.713,.137,.731,1.454,oak)
            panel(b,[(u+s*.077,y+t,z+k) for t,k in
                     ((-.281,.094),(.281,.094),(.281,1.277),(-.281,1.277))][::s],
                  r.choice(('cool','smoke','curtain','honey')))
            b.block(u+s*.083,y,z+.677,.071,.031,1.294,oak)
            b.block(u+s*.087,y,z+.796,.069,.639,.037,oak)
            b.tube((u-s*.09,y,mid-.429),(u,y,mid-.019),.051,oak,n=5)
    pantiles(b,w,d,h,r,paint,mode)
    place(b,'Възрожденска къща',x,v,crown-.067,a)


def quarter():
    group('17  •  Българско възраждане')
    revival(15.771,-29.154,8.749,4.861,5.616,.036,lapis,'museum')
    revival(.351,-29.923,5.617,4.113,5.179,.051,scarlet,'upper')
    revival(-6.513,-29.03,5.149,4.371,4.971,.119,azure,'upper')
    revival(-13.96,-27.49,5.484,4.781,4.639,-.196,sun)
    revival(24.761,-4.871,6.477,4.719,4.627,-.613,scarlet,'upper')
    revival(-25.179,-2.711,6.147,4.671,4.546,.431,azure,'upper')
    revival(24.317,-13.163,5.593,4.416,5.03,-.991,sun)
    revival(-22.672,-10.537,5.927,4.891,5.334,1.016,scarlet,'upper')
    revival(-19.463,-17.282,5.419,4.647,4.771,.683,lime)
    revival(21.946,-21.071,6.119,5.013,4.833,-.614,azure,'upper')


gate_v = -33.473
terrace_z = crown-.067


def street(v):
    t = gate_v-v
    # Keep both kerbs parallel between the jambs of Hisar Kapia.
    offset = .219*t+1.171*sin(t*.214)-.386*sin(t*.447)
    return 7.46+offset*ease((abs(t)-.9)/3.7)


def halfroad(v):
    return 1.56+.884*ease((abs(v-gate_v)-.9)/4.32)


def hisar():
    b = city_parts()
    r = Random(341)
    # Rough stone and alternating thin courses of warm brick.
    spandrel(b,0.,-.621,1.817,1.677,4.837,1.239)
    for s in (-1,1):
        b.block(3.137*s,0.,2.284,2.941,1.273,5.031,wall)
        for i in range(15):
            z = .021+.316*i
            x = 1.677
            while x<4.371:
                w = min(4.577-x,r.uniform(.571,.946))
                m = 'brick' if i%4==0 else r.choice(blocks)
                b.block(s*(x+w*.5),-.591,z+.147,w-.023,.187,.297,m)
                if i%4==0:
                    b.block(s*(x+w*.5),-.686,z+.11,w,.046,.044,cut)
                x += w
        for i in range(6):
            b.block(s*1.804,-.621,.151+i*.301,.253,.263,.286,r.choice(stone))
        wash('Хисар капия',(street(gate_v)+1.917*s,gate_v-1.17,terrace_z+.291),
             (street(gate_v)+1.789*s,gate_v-.691,terrace_z+1.416),7.416,.617)
    for i in range(9):
        x = (i-4)*1.013
        b.block(x,.0,4.897,1.014,1.341,.176,r.choice(blocks))
        if not i%2:
            h = r.uniform(.339,.677)
            b.block(x,.0,4.983+h*.5,.594,1.226,h,wall)
            b.block(x,.0,4.973+h,.654,1.311,.114,r.choice(stone))
    b.block(.0,-.791,4.127,.497,.191,.373,ivory)
    rosette(b,.0,-.897,4.134,.167,gold)
    place(b,'Хисар капия',street(gate_v),gate_v,terrace_z)


def pavement():
    group('18  •  Хисар капия')
    b = city_parts()
    r = Random(460)
    colors = (ochre,cut,base,cut,sand,peach,'a58e79','ab9186')
    for j in range(214):
        v = -19.27-.27*j
        a = v-.27
        x,u = street(v),street(a)
        w,k = halfroad(v),halfroad(a)
        extent = ((-1.,1.,base),(-.756,.756,dust))
        if v<gate_v-1.3:
            for s in (-1,1):
                z = terrace_z+.011
                panel(b,[(u+s*k,a,z),(u+s*4.39,a,z),(x+s*4.39,v,z),(x+s*w,v,z)][::s],dust)
        for f,(lo,hi,m) in enumerate(extent):
            z = terrace_z+.014+.007*f
            panel(b,[(u+k*lo,a,z),(u+k*hi,a,z),(x+w*hi,v,z),(x+w*lo,v,z)],m)
        for s in (-1,1):
            z = terrace_z+.041
            panel(b,([(u+s*k*f,a,z) for f in (.759,1.)]+
                     [(x+s*w*f,v,z) for f in (1.,.759)])[::s],r.choice(stone))
        i = -.753
        while i<.733:
            end = min(.753,i+r.uniform(.129,.197))
            z = terrace_z+r.uniform(.025,.037)
            panel(b,[(u+k*(i+.004),a+.016,z),(u+k*end,a+.016,z),
                     (x+w*end,v,z),(x+w*(i+.004),v,z)],r.choice(colors))
            i = end
    place(b,'Ground cover • Кълдъръм')
    hisar()


def lanes():
    r = Random(618)
    for s in (-1,1):
        for j in range(6):
            v = -38.357-j*6.734
            u = street(v)+s*(6.394+.461*sin(j*1.416))
            w = r.uniform(4.137,5.396)
            d = r.uniform(3.836,4.583)
            h = r.uniform(3.991,5.671)
            if j==0:
                h *= .813
                u += s*.551
            paint = r.choice((scarlet,azure,sun,lime,'rose','sage','cream','terracotta'))
            revival(u,v,w,d,h,-s*pi*.5+r.uniform(-.046,.037),paint,'upper' if j<3 else 'street')
    for s in (-1,1):
        for v in (-38.311,-44.876,-51.417,-57.989,-64.227,-70.771):
            u = street(v)
            for j in range(5):
                x = u+s*(13.911+j*6.938)+r.uniform(-.317,.316)
                if abs(world(x,v)[0])>42.:
                    continue
                a = -s*pi*.5+r.uniform(-.146,.141)
                w,d = r.uniform(4.113,5.161),r.uniform(3.776,4.611)
                h = r.uniform(3.941,5.361)
                civic.house(*world(x,v),terrace_z,w,d,h,3,r.choice(walls),
                            r.choice(roofs),a+turn,style='hip',rise=1.013,bays=5,roof_detail=True)
    for s in (-1,1):
        for v in (-2.741,-9.297,-16.213,-23.409,-30.973):
            for j in range(3):
                x = s*(32.641+j*6.917)
                civic.house(*world(x,v),terrace_z-.231,5.037,4.471,r.uniform(3.76,5.39),
                            3,r.choice(walls),r.choice(roofs),turn+r.uniform(-.164,.167),
                            style='hip',rise=1.196,bays=5)


def groves():
    group('19  •  Градини')
    r = Random(561)
    species = ('plane','walnut','plane','olive','cypress')
    # Two long garden strips occupy the gaps behind the street frontages.
    for side in (-1,1):
        for i in range(5):
            offset = 10.376+6.917*i
            for j in range(11):
                y = -36.11-3.313*j
                anchor = -38.357-6.734*(j//2)
                x = street(anchor)+side*(offset+r.uniform(-.176,.151))
                if abs(world(x,y)[0])<39.:
                    tree(x,y,r.uniform(3.416,5.413),r.choice(species),
                         2 if i==0 else 1)
        for j in range(11):
            y = -1.31-3.046*j
            x = side*(29.684+r.uniform(-.078,.037))-.044
            tree(x,y,r.uniform(3.93,6.44),r.choice(species),2)
            tree(x+side*6.476,y,r.uniform(3.61,5.21),r.choice(species),0)
    # Keep the lower aisle of the theatre in view from the lane.
    for x,v,h,m in (
        (-21.123,-2.416,4.119,'cypress'),(-20.816,-5.416,3.471,'plane'),
        (-24.73,-7.31,4.917,'walnut'),(-18.749,-12.776,3.117,'olive'),
        (-17.084,-14.279,4.876,'cypress'),(-16.137,-15.336,4.227,'cypress'),
        (-20.681,-21.581,5.416,'plane'),(-18.94,-23.737,4.491,'walnut'),
        (-16.343,-21.19,4.361,'plane'),(-13.468,-20.717,3.171,'walnut'),
        (-9.446,-22.109,2.617,'olive'),(-7.336,-22.731,2.711,'walnut'),
        (-4.371,-23.683,3.213,'plane'),(-.84,-23.617,2.117,'walnut'),
        (9.086,-22.916,2.297,'walnut'),(11.761,-22.396,2.217,'olive'),
        (14.721,-21.626,3.631,'plane'),(17.383,-22.429,4.617,'cypress'),
        (16.79,-17.731,3.93,'walnut'),(18.367,-15.616,3.116,'olive'),
        (20.731,-9.169,3.441,'plane'),(23.317,-9.069,5.116,'cypress'),
        (20.214,-4.493,3.793,'cypress'),(20.461,-1.31,4.33,'plane'),
        (25.166,-18.27,5.171,'walnut'),(24.217,-25.462,5.216,'plane'),
        (22.331,-28.031,3.787,'cypress'),(24.416,-29.391,4.337,'olive'),
        (20.989,-32.663,4.316,'plane'),(18.237,-34.641,5.116,'plane'),
        (-3.677,-33.386,4.816,'walnut'),(-10.774,-32.23,5.931,'plane'),
        (-14.327,-32.114,3.637,'olive'),(-17.384,-31.113,4.111,'walnut'),
        (-20.451,-28.226,4.331,'walnut'),(-22.714,-32.527,4.996,'plane'),
        (-24.143,-23.696,4.881,'walnut'),(-25.771,-17.019,5.714,'cypress'),
        (7.916,-26.221,2.611,'walnut'),(9.39,-28.014,3.716,'cypress'),
        (2.339,-26.638,2.951,'plane')):
        tree(x,v,h,m,2)


roses = ('b32f54','ef4872','ff88ab','f0486e','e33647')
geranium = ('b92133','e72a27','ff5946','f85231','f99162')
lily = ('ffedbd','fff8e9','fff2df','ffedf6','ffcb64')


def blossom(x,v,z,w,palette,*,pot=False):
    r = Random(round(x*413+v*643+w*119))
    b = city_parts()
    height = .061
    if pot:
        lathe(b,0,0,[(.0,.177),(.097,.213),(.416,.291),(.438,.343),
                     (.514,.331),(.547,.281)],'terracotta',10)
        b.vertical(0,0,.529,.552,.286,'earth',n=10)
        place(b,'Делва',x,v,z)
        height = .463
        b = city_parts()
    for i in range(9):
        a = 2.399*i
        p = Vector((w*.473*cos(a),w*.473*sin(a),height+w*r.uniform(.139,.43)))
        k = w*r.uniform(.277,.44)
        cluster(b,p,k*.917,k,'rose',r,1)
        for j in range(11):
            t = 2.399*j
            q = p+Vector((k*.837*cos(t),k*.897*sin(t),k*r.uniform(.361,1.411)))
            m = r.choice(palette)
            h = k*r.uniform(.191,.411)
            row = [q+Vector((cos(g*pi/3),sin(g*pi/3),.29*(g%2)))*h for g in range(6)]
            for a in range(6):
                panel(b,[row[a-1],row[a],q+up*.874*h],m if a%2 else r.choice(palette))
    crown_mesh(b,x,v,z)


def terrace():
    group('20  •  Каменна тераса')
    b = city_parts()
    r = Random(742)
    for j in range(3):
        t = outer+.213+j*.477
        circumferential(b,t,t+.477,terrace_z+.039,.191,123,(cut,sand,ochre,peach),r)
    place(b,'Cavea • Belvedere')
    for i in range(65):
        a = (i/64-.5)*3.08
        if .059<a<.331:
            continue
        b = city_parts()
        x,v,_ = polar(21.239,a,.0)
        if i%9!=4:
            w = r.uniform(.761,1.013)
            h = r.uniform(.241,.499)
            b.block(.0,.0,.5*h-.014,w,.537,h,wall)
            b.block(.0,.0,h,w-.039,.583,.083,r.choice(blocks))
            if i%7==0:
                frieze(b,0,0,[(h+.031,.574,.601),(h+.149,.586,.551),
                              (h+.241,.417,.479)],r.choice(stone))
                b.vertical(.0,.0,h+.223,h+r.uniform(.571,1.059),.183,marmo,.179,n=11)
        place(b,'Останки • Стена',x,v,terrace_z,a)
        if i%4!=1:
            u,d,_ = polar(21.891,a,.0)
            blossom(u,d,terrace_z,r.uniform(.544,.934),
                    roses if i%7<4 else geranium if i%7==4 else lily)
    for u,v in ((-1.631,-23.418),(1.31,-23.71),(7.463,-23.167),(7.94,-26.19),
                (-13.971,-18.097),(12.641,-20.013),(15.133,-19.073),(20.343,-17.379)):
        blossom(u,v,terrace_z,.971,roses)
    for x,v in ((-8.417,-32.744),(-4.674,-31.911),(2.161,-33.361),(5.683,-34.361),
                (9.354,-34.363),(11.409,-34.54),(18.386,-32.481),(19.786,-32.49)):
        blossom(x,v,terrace_z,.566,geranium,pot=True)
    for s in (-1,1):
        for y in (-37.419,-39.374,-43.117,-48.619,-50.217,-54.166,-57.133,
                  -60.171,-65.494,-72.481):
            x = street(y)+s*(2.967+.086*cos(y*3.471))
            blossom(x,y,terrace_z+.017,.627,r.choice((roses,lily,geranium)),pot=y>-51.)
        for x,v in ((9.451,1.111),(11.344,1.396),(9.731,2.231)):
            blossom(s*x,v,3.017,.447,geranium,pot=True)


def paths():
    group('21  •  Пътеки')
    b = city_parts()
    for x,v,a,w,d,z in ((-5.63,-33.717,.083,11.77,2.667,.008),
                        (15.68,-33.117,.021,9.841,2.261,.009),
                        (7.647,-33.616,-.09,15.814,2.517,.012)):
        panel(b,[(*rotate(x,v,a,p,q),terrace_z+z)
                 for p,q in ((-.5*w,-.5*d),(.5*w,-.5*d),(.5*w,.5*d),(-.5*w,.5*d))],dust)
    for s in (-1,1):
        for i in range(4):
            v = -41.71-i*6.736
            x = street(v)
            y = s*15.13
            panel(b,[(x+t,v+k,terrace_z+.006) for t,k in
                     ((0,-.627),(y,-.627),(y,.627),(0,.627))][::s],dust)
    place(b,'Ground cover • Проход')


def lampion(x,v,z,short=False):
    b = city_parts()
    h = 1.317 if short else 2.141
    lathe(b,.0,.0,[(.0,.121),(.087,.114),(.126,.079),(h*.309,.054),
                   (h*.386,.031),(h,.026)],'iron',7)
    lathe(b,0,0,[(h-.066,.049),(h,.119),(h+.043,.104)],'iron',6)
    lathe(b,0,0,[(h+.023,.103),(h+.311,.151)],globe,6)
    for i in range(6):
        t = pi*i/3
        b.tube((.104*cos(t),.104*sin(t),h+.019),(.154*cos(t),.154*sin(t),h+.331),
               .013,'iron',n=4)
    lathe(b,0,0,[(h+.303,.197),(h+.349,.204),(h+.453,.044),(h+.531,.024)],'iron',6)
    place(b,'Фенер',x,v,z)
    wash('Фенер',(x,v,z+h+.134),(x,v,z+.041),5.731,.793,'ffac53')


def twilight():
    group('22  •  Здрач')
    for a in (-.917,-.451,.027,.367,.697,1.178):
        x,v,_ = polar(21.643,a,0.)
        lampion(x,v,terrace_z,True)
    for i,v in enumerate((-27.811,-35.399,-41.647,-46.198,-52.634,-59.263,-66.97)):
        s = -1 if i%2 else 1
        lampion(street(v)+s*2.247,v,terrace_z+.039)
    for side in (-1,1):
        wash('Скена',(3.217*side,3.016,2.494),(4.646*side,6.976,4.117),
             19.641,1.032,'ffcc9c')
        wash('Орхестра',(side*3.61,1.641,3.817),(side*1.617,.31,.033),
             8.431,1.271,'f8c180')
        wash('Трибуни',(side*8.471,-.681,4.641),(side*9.471,-5.491,2.333),
             16.121,1.836,'fddcb9')
    wash('Музей',(15.743,-34.443,5.426),(15.773,-32.149,9.648),
         18.776,1.161,'ffbf8a')
    wash('Коринтски капители',(4.813,4.677,6.69),(4.813,6.481,8.813),
         12.46,.723,'ffc583')


def visitors():
    group('23  •  Разходка')
    paths = [(*world(x,d),apron+.017,k) for x,d,k in
             ((-6.642,5.87,2),(-4.139,5.071,1),(6.77,5.167,2))]
    for a in (-1.111,-.993,-.443,.61,.711,1.213):
        x,d,_ = polar(inner+14*depth+aisle*.476,a,.0)
        paths.append((*world(x,d),lip+14*riser-.034,2 if a<0 else 1))
    for a in (-1.096,-.769,-.271,.337,.413,.894,1.328):
        x,d,_ = polar(20.346,a,.0)
        paths.append((*world(x,d),terrace_z+.039,2))
    for i,d in enumerate((-23.274,-25.214,-30.151,-34.77,-39.72,-43.31,-46.18,
                          -49.449,-54.237,-59.711)):
        x = street(d)+1.167*cos(.94*d)
        paths.append((*world(x,d),terrace_z+.037,1+i%3))
    strollers('Публика',771,paths,('8d3628','dba357','b62232','48476f',
              'fff8e3','2f7959','3e6ba3','292738','db8a6d'),scale=.534)


landscape()
seating()
stage()
concert()
podium()
theatre()
antiquities()
wings()
skyline()
horizon()
rhodopes()
greenery()
quarter()
pavement()
lanes()
groves()
terrace()
paths()
twilight()
visitors()
