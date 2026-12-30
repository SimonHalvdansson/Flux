"""The Hague. Across the Hofvijver from the Lange Vijverberg, looking south-east.

The pond and its four embankments have a common local frame. Positive u
runs west along the Binnenhof, v runs inland from the water. Behind the
Mauritshuis stand the ministries, to the right the white city hall. The brick
city thins out into the meadows, ditches and glasshouses of Delfland.
"""
from math import atan2, hypot, radians
from random import Random
from civic import arch, archivolt, lathe, polygon, rings, strollers, tricolour
from city_districts import District
from hillside import aim_camera, foliage, key, moments

pitch = 15.
sight = radians(pitch)
distance = focus*1.33
aim_camera(xyz(0,-distance*cos(sight),2.32+distance*sin(sight)),pitch,480)
import backdrop as bd

axis = radians(-18.279)
east,west = -12.177,49.674
near,far = -37.943,.356
level = -.537
villa = (-5.637,.311)
nozzle = (5.991,-12.164)
hall = (3.141,9.467)
bearing = radians(27.181)


def rotate(x,y,a,u,v):
    return x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)


def hof(u,v):
    return rotate(-.837,.455,axis,u,v)


def local(x,d):
    return rotate(0,0,-axis,x+.837,d-.455)


def place(b,label,u=0.,v=0.,z=0.,a=0.):
    return b.draw(label,*hof(u,v),z,axis+a)


def panel(b,points,m):
    b.add(points,[tuple(range(len(points)))],m)


def pane(b,x,y,z,w,h,m):
    panel(b,[(x-w*.5,y,z),(x+w*.5,y,z),(x+w*.5,y,z+h),(x-w*.5,y,z+h)],m)


def egg(b,x,y,z,r,h,m,n=8):
    lathe(b,x,y,[(z-h,r*.307),(z-h*.431,r*.894),(z+h*.174,r),
                 (z+h*.739,r*.754),(z+h,r*.219)],m,n)


def wire(b,points,r,m,n=5):
    for p,q in zip(points,points[1:]):
        b.tube(p,q,r,m,n=n)


def disc(b,x,y,z,r,m,n=12,depth=.041):
    b.tube((x,y+depth,z),(x,y,z),r,m,n=n)


def wash(name,p,q,power,size,tint='ffca80'):
    def point(u,v,z):
        return xyz(*hof(u,v),z)
    ob = lamp(name,point(*p),power,size,tint,point(*q))
    for frame,phase in moments:
        dim = dict(day=.017,dawn=.399,evening=.204,dusk=.876,night=1.)
        key(ob.data,'energy',power*dim[phase],frame)


wall = 'Haagse baksteen'
red = 'Hollandse baksteen'
ochre = 'Gele IJsselsteen'
setts = 'Klinkers'
basalt = 'Basaltsteen'
stone = 'Hardsteen'
cream = 'Bentheimer'
light = 'Kalksteen'
shell = 'Zandsteen'
plaster = 'Lijsten'
timber = 'Eiken'
black = 'Hekwerk'
green = 'Monumentengroen'
slate = 'Leien'
seam = 'Lood'
copper = 'Groen koper'
gilt = 'Bladgoud'
shade = 'Negge'
amber = 'Kroonluchter'
opal = 'Lamplight'
gray = 'Schemering'
city_bond(surface(wall,'ab6041',.72,texture=('693126',(11,9,12),.012)))
city_bond(surface(red,'cd6f4c',.74,texture=('823622',(12,13,12),.011)))
city_bond(surface(ochre,'edc392',.68,texture=('b18462',(11,12,14),.009)))
city_bond(surface(basalt,'816f63',.78,texture=('3d3942',(13,12,15),.012)),True)
surface(setts,'ae9f92',.82,texture=('71645f',(14,13,13),.013))
surface(stone,'b6a391',.64,texture=('786961',(14,13,12),.011))
surface(cream,'efcb97',.71,texture=('bb956a',(11,16,13),.008))
surface(light,'fff4d9',.69,texture=('ddc2a2',(12,11,12),.006))
surface(shell,'f6ddaf',.69,texture=('b48e67',(13,11,9),.007))
surface(plaster,'fff9ea',.64,texture=('eadfca',(11,8,13),.004))
surface(timber,'925134',.78,texture=('46281e',(12,9,.86),.011))
surface(black,'394040',.39,.53,('141620',(12,13,8),.006))
surface(green,'395746',.54,.11,('0e251f',(8,11,8),.006))
city_bond(surface(slate,'50536b',.46,.31,('212336',(13,8,14),.007)),course=.094)
surface(seam,'8a91a1',.44,.37,('515164',(11,14,13),.003))
surface(copper,'619481',.42,.47,('2b5c5c',(6,9,13),.006))
surface(gilt,'ffcf5a',.32,.58,('c87c21',(11,14,12),.002),.347)
surface(shade,'2a1c21',.67)
surface(amber,'ffbd63',.29,.38,('934821',(9,13,1.5),.001),1.407)
surface(opal,'ffd48f',.31,.23,glow=3.186)
surface(gray,'61607a',.31,.38,('232332',(11,13,1.3),.003),.134)
lights = ('cool','smoke','smoke',amber,'curtain',gray,'honey','cool','curtain')


# One sheet of land from the Binnenhof to the horizon. City and polder share it.
lens = bd.Lens()
grond = lens.recede(15.,0.,172.,.3955)


def grade(x,d):
    return grond(d)


def buiten(x,d,h,r=2.6):
    """Outside the picture, even with the phone tilted as far as it goes."""
    u,top = lens.see(x,d,h)
    k = lens.scale(d,h)
    left,right = (.067,.016) if d>0 else (.016,.067)
    return u+r*k< -22.9-left*abs(d)*k or u-r*k>22.9+right*abs(d)*k or top>1.+4e-4*abs(d)


def pond():
    """The grid extends under every capstone. In the west it ends beside the picture."""
    nx,ny = 250,226
    def wave(i,j):
        v = near-.193+(far-near+.386)*j/ny
        u = east-.193+(33.6-.27*v-east)*i/nx
        x,d = hof(u,v)
        rough = .51+.261*cos(.42*x+.529*d)+.194*sin(1.739*x+.317*d)
        swell = sin(1.814*d+.439*x+.824*cos(.713*x-.268*d))
        ripples = sin(5.391*d-1.613*x)+.432*cos(13.018*d+2.236*x)
        z = level+.011*swell+.008*rough*ripples+.0023*cos(9.311*d+.483*x)
        return xyz(x,d,z)
    fjord = material('Fjord').node_tree
    fjord.nodes['Bump'].inputs['Distance'].default_value = .029
    fjord.nodes['Principled BSDF'].inputs['Roughness'].default_value = .083
    grid_mesh('Inlet',nx,ny,wave,'Fjord')


def banks():
    group('06  •  Hofvijver')
    pond()
    def terrace(a,b,c,d):
        nx = round((b-a)/2.)
        ny = round((d-c)/2.)
        def p(i,j):
            x,y = hof(a+(b-a)*i/nx,c+(d-c)*j/ny)
            return xyz(x,y,grade(x,y))
        grid_mesh('Road bed',nx,ny,p,setts)
    terrace(-67.,74.,far,16.6)
    terrace(-67.,74.,-94.,near)
    terrace(-67.,east,near,far)
    terrace(west,74.,near,far)
    for u,v,length,a in (((east+west)*.5,far,west-east,0.),
                         ((east+west)*.5,near,west-east,pi),
                         (east,(far+near)*.5,far-near,pi/2),
                         (west,(far+near)*.5,far-near,-pi/2)):
        b = city_parts()
        n = round(length/.794)
        # Dress the wall in bays so that the basalt bond and wet course
        # survive at the waterline along the entire length of the pond.
        bays = round(length/5.5)
        for i in range(bays):
            x = length*((i+.5)/bays-.5)
            b.block(x,.094,-.458,length/bays,.311,.854,basalt)
            b.block(x,.034,-.517,length/bays,.241,.163,black)
            b.block(x,.077,-.022,length/bays,.346,.106,stone)
        for j in range(n):
            x = length*((j+.5)/n-.5)
            b.block(x,.087,.037,length/n-.017,.329,.047,stone if j%3 else shell)
        place(b,'Hofvijver • Kademuren',u,v,0,a)



def sash(b,x,y,z,w,h,m,frame=light,*,cols=2,rows=3,rich=False):
    """Window sill and full surround with separate transom and glazing bars."""
    pane(b,x,y-.009,z,w,h,shade)
    pane(b,x,y-.021,z+.022,w-.088,h-.051,m)
    for s in (-1,1):
        b.block(x+s*(w*.5+.014),y-.054,z+h*.5,.063,.118,h+.066,frame)
        if rich:
            b.block(x+s*(w*.5+.067),y-.063,z+h*.5,.037,.084,h+.139,shell)
    for k in (0,1):
        b.block(x,y-.059,z+k*h,w+.146,.153,.071,frame)
    for j in range(1,cols):
        u = x+w*(j/cols-.5)
        b.block(u,y-.036,z+h*.5,.034 if j*2==cols else .017,.043,h,frame)
    for j in range(1,rows):
        b.block(x,y-.038,z+h*j/rows,w,.042,.047 if j==rows-1 else .016,frame)
    if rich:
        b.block(x,y-.072,z-.079,w+.231,.219,.083,shell)
        b.block(x,y-.064,z+h+.088,w+.224,.171,.089,light)
        for s in (-1,1):
            b.block(x+s*w*.439,y-.093,z-.151,.109,.106,.168,cream)


def pinnacle(b,x,y,z,h,r):
    lathe(b,x,y,[(z,r),(z+h*.123,r*.986),(z+h*.671,r*.196),
                 (z+h*.869,r*.106)],seam,8)
    egg(b,x,y,z+h*.861,r*.604,h*.114,gilt)
    b.vertical(x,y,z+h*.934,z+h,r*.117,gilt,.006,n=6)


def weather_vane(b,x,y,z,h):
    b.vertical(x,y,z,z+h,.029,black,.014,n=6)
    for t,r in ((.214,.093),(.364,.049),(.872,.047)):
        egg(b,x,y,z+t*h,r,r*1.137,gilt)
    points = [(x,z+.492*h),(x+.493*h,z+.603*h),(x+.334*h,z+.719*h),
              (x+.541*h,z+.829*h),(x,z+.797*h)]
    polygon(b,points,y-.013,.036,gilt)
    b.tube((x-.193*h,y,z+.593*h),(x+.32*h,y,z+.593*h),.021,gilt,n=5)
    b.vertical(x,y,z+.911*h,z+h*1.106,.032,gilt,.004,n=6)


def torentje():
    """Octagonal brick tower with alternating quoin lengths and a slate spire."""
    group('07  •  Het Torentje')
    b = city_parts()
    half = 1.371
    step = half*.828427
    r = half/cos(pi/8)
    lathe(b,0,0,[(-.891,r+.083),(-.289,r+.036),(-.143,r+.016)],basalt,8,pi/8)
    lathe(b,0,0,[(-.144,r),(2.781,r)],wall,8,pi/8)
    for z,k,m,h in ((-.116,.061,stone,.109),(.076,.076,cream,.098),
                    (1.303,.031,shell,.06),(2.629,.046,cream,.058),
                    (2.791,.076,stone,.148),(2.89,.121,light,.087)):
        lathe(b,0,0,[(z-h*.5,r+k),(z+h*.5,r+k)],m,8,pi/8)
    roof = [(2.907,1.641),(3.016,1.578),(3.283,1.246),(3.643,.941),
            (4.181,.644),(5.041,.198),(5.311,.104)]
    lathe(b,0,0,roof,slate,8,pi/8)
    for j in range(8):
        a = (j+.5)*pi/4
        wire(b,[((rho+.014)*cos(a),(rho+.014)*sin(a),z) for z,rho in roof],
             .032,seam)
    weather_vane(b,0,0,5.231,.687)
    place(b,'Torentje • Natuursteen en leien')
    for j in range(8):
        front = city_parts()
        for s in (-1,1):
            for k in range(15):
                z = .113+.169*k
                length = .181 if (k+(s>0))%2 else .111
                front.block(s*(step-length)*.5,-half-.024,z+.086,length,.074,.146,
                            cream if k%3 else stone)
        for k in range(2):
            m = ('curtain',amber,gray,'honey','smoke','cool')[((j+1)*2+k)%6]
            z = .236+1.244*k
            sash(front,0,-half,z,.493,.872,m,frame=cream,rows=3)
            for s in (-1,1):
                front.block(s*.336,-half-.033,z+.283,.104,.081,.569,green)
            archivolt(front,0,-half-.038,z+.879,.287,.154,.047,.094,red,8)
            front.block(0,-half-.064,z+1.039,.111,.091,.11,shell)
        for s in (-1,0,1):
            front.block(s*.297,-half-.044,2.74,.107,.166,.181,cream)
        if j%2==0:
            front.block(0,-1.114,3.292,.376,.463,.49,seam)
            sash(front,0,-1.354,3.146,.204,.246,gray,rows=1,cols=1)
            polygon(front,[(-.267,3.506),(.267,3.506),(0,3.781)],-1.391,.627,slate)
            wire(front,[(-.251,-1.417,3.521),(0,-1.417,3.789),(.251,-1.417,3.521)],.026,cream)
        place(front,'Torentje • Kruisvensters',a=j*pi/4)
    wash('Torentje',(.476,-3.747,.016),(0.,0.,2.073),97,2.163)



def hip(b,x,y,z,w,d,h,m=slate,*,dormers=0):
    """Hipped roof with an iron ridge cap and an uneven lead seam."""
    a,c = w*.5+.049,d*.5+.079
    end = max(.074,a-c*.786)
    pt = [(x-a,y-c,z),(x+a,y-c,z),(x+a,y+c,z),(x-a,y+c,z),
          (x-end,y,z+h),(x+end,y,z+h)]
    b.add(pt,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],m)
    for i,j in ((0,4),(1,5),(2,5),(3,4),(4,5)):
        b.tube(pt[i],pt[j],.049,seam,n=6)
    for i in range(dormers):
        u = x+(i-(dormers-1)*.5)*(w-.483)/dormers
        # The old dormer began beyond the eaves, leaving air below its
        # sill. Bury its cheeks in the slate and seat the sill on the pitch.
        run = min(.327,c*.18)
        face = y-c+run
        r = z+h*run/c+.047
        b.block(u,face+.356,r+.097,.437,.712,.409,seam)
        sash(b,u,face,r,.266,.261,'cool' if i%3 else 'curtain',rows=1)
        polygon(b,[(u-.301,r+.297),(u+.301,r+.297),(u,r+.539)],face-.103,.869,m)
        wire(b,[(u-.291,face-.103,r+.301),(u,face-.103,r+.547),
                (u+.291,face-.103,r+.301)],.024,light)


def pilaster(b,x,y,z,w,h):
    b.block(x,y,z+h*.5,w,.137,h,shell)
    for t,k,d,r,m in ((.061,1.472,.204,.122,cream),(.153,1.294,.179,.057,light),
                      (h-.231,1.13,.217,.076,cream),(h-.164,1.318,.196,.073,shell),
                      (h-.071,1.629,.242,.091,light)):
        b.block(x,y-.023,z+t,w*k,d,r,m)
    for s in (-1,1):
        disc(b,x+s*w*.507,y-.167,z+h-.169,w*.257,cream,9,.131)
        disc(b,x+s*w*.507,y-.187,z+h-.169,w*.147,light,8)
    for j in (-1,0,1):
        b.block(x+w*.244*j,y-.072,z+h*.485,.018,.017,h-.461,cream)


def pediment(b,w,z,h,y=0.):
    polygon(b,[(-.5*w,z),(.5*w,z),(0,z+h)],y-.246,.411,cream)
    polygon(b,[(-.411*w,z+.083),(.411*w,z+.083),(0,z+h-.079)],y-.262,.196,shell)
    for s in (-1,1):
        b.tube((s*.519*w,y-.265,z-.014),(0,y-.265,z+h+.043),.071,light,n=5)
        b.tube((s*.476*w,y-.281,z-.011),(0,y-.281,z+h-.038),.026,cream,n=5)
        for j in range(12):
            t = (j+.5)/13
            b.block(s*w*.5*t,y-.238,z+h*(1.-t)-.067,.074,.118,.068,light)
    b.block(0,y-.113,z-.019,w+.233,.419,.108,light)


def carving(b,x,y,z):
    # Crown and heraldic shield held by two reclining figures.
    polygon(b,[(x-.139,z+.131),(x-.141,z-.061),(x,z-.169),
               (x+.141,z-.061),(x+.139,z+.131)],y,.117,cream)
    for i in range(4):
        b.block(x+(i%2-.5)*.129,y-.013,z+.073-.119*(i//2),.109,.016,.101,
                light if i in (0,3) else cream)
    b.block(x,y-.026,z+.187,.279,.071,.057,gilt)
    for j in range(5):
        egg(b,x+(j-2)*.059,y-.027,z+.218,.024,.037,gilt,6)
    for s in (-1,1):
        def p(u,v):
            return x+s*u,y,z+v
        egg(b,*p(.386,.122),.081,.092,shell)
        b.tube(p(.399,.061),p(.644,-.037),.087,cream,.13,n=7)
        wire(b,[p(.421,.067),p(.311,-.024),p(.119,.081)],.047,light,6)
        b.tube(p(.617,-.051),p(.897,.002),.104,light,.053,n=7)
        b.tube(p(.881,.003),p(1.217,-.094),.063,shell,.047,n=6)
        for i in range(5):
            b.tube(p(.514,-.06),p(.707+i*.127,.132-i*.051),.041,light,.014,n=5)


def villa_front(b,*,side=False):
    width = 5.886 if side else 6.674
    pitch = width/5.
    if not side:
        b.block(0,-.047,2.384,pitch*3,.133,3.716,cream)
    for j in range(5):
        x = (j-2)*pitch
        y = -.118 if not side and j in (1,2,3) else 0.
        sash(b,x,-.067,-.119,.551,.431,gray if j%2 else 'curtain',frame=stone,rows=2)
        for k in range(2):
            z = .87+1.66*k
            h = 1.211-.113*k
            m = (amber,'cool','honey','smoke',amber,'curtain',amber,'smoke','honey','smoke')
            sash(b,x,y,z,.557,h,m[(j+5*k+3*side)%10],frame=plaster,cols=4,rows=5,rich=True)
            for s in (-1,1):
                b.block(x+s*.344,y-.031,z+h*.5,.069,.106,h+.031,cream)
            if not k:
                b.block(x,y-.087,z+h+.151,.846,.222,.078,cream)
    for j in range(6):
        x = (j-2.5)*pitch
        if j==0 or j==5:
            x *= .953
        y = -.143 if not side and j in (1,2,3,4) else -.081
        pilaster(b,x,y,.554,.196,3.41)
    for z,k,d,m in ((.416,.091,.211,stone),(.515,.119,.284,light),
                    (4.013,.139,.292,shell),(4.139,.111,.357,cream),
                    (4.246,.089,.416,light)):
        b.block(0,-.079,z,width+.123,d,k,m)
    n = round(width/.168)
    for i in range(n):
        b.block(width*((i+.5)/n-.5),-.163,4.188,.083,.192,.076,light)
    if not side:
        pediment(b,4.347,4.322,.857,-.047)
        carving(b,0,-.452,4.638)


def mauritshuis():
    group('08  •  Het Mauritshuis')
    b = city_parts()
    w,d = 6.674,5.886
    u,v = villa
    b.block(0,d*.5,-.197,w,d,1.258,basalt)
    b.block(0,d*.5,2.311,w,d,3.788,ochre)
    for j in range(5):
        b.block(0,d*.5,-.419+j*.187,w+.068,d+.071,.176,stone)
    hip(b,0,d*.5,4.257,w,d,.826)
    for s in (-1,1):
        for t in (-1,1):
            x,y = s*2.851,d*.5+t*2.384
            b.block(x,y,4.55,.349,.371,.806,ochre)
            b.block(x,y,4.933,.444,.419,.153,cream)
            b.block(x,y,5.026,.391,.427,.071,black)
            for r in (-1,1):
                b.vertical(x+.091*r,y,5.031,5.196,.074,black,n=6)
    place(b,'Mauritshuis • Schilddak',u,v)
    for j in range(4):
        b = city_parts()
        villa_front(b,side=j%2!=0)
        x,y = ((0,0),(w*.5,d*.5),(0,d),(-w*.5,d*.5))[j]
        place(b,'Mauritshuis • Pilasters',u+x,v+y,0,j*pi/2)
    wash('Mauritshuis',(u+.521,v-4.426,.692),(u,v,2.831),247,4.241,'ffce8a')
    wash('Mauritshuis • Zijgevel',(u+5.636,v+.981,.946),(u+3.319,v+2.364,2.317),124,3.776)



def chimney(b,x,y,z,w,h):
    b.block(x,y,z+h*.5,w,w*.69,h,wall)
    b.block(x,y,z+h*.896,w*1.126,w*.822,.147,shell)
    b.block(x,y,z+h,w*1.23,w*.861,.091,slate)
    for s in (-1,1):
        b.vertical(x+s*.247*w,y,z+h,z+h+.171,.114*w,black,n=7)


def kruisvenster(b,x,z,w,h,m):
    sash(b,x,0,z,w,h,m,frame=cream,rows=3)
    for side in (-1,1):
        b.block(x+w*.639*side,-.018,z+h*.324,w*.144,.066,h*.647,green)
    b.block(x,-.041,z+h+.083,w+.164,.136,.056,shell)
    b.block(x,-.081,z-.052,w+.231,.184,.069,stone)


def rooms(u,v,w,d,h,count,wall_m,roof_height,*,classic=False,a=0.,gable=False):
    """Ranges of the court with successive private apartments and chimneys."""
    b = city_parts()
    b.block(0,d*.5,(h-.37)*.5,w,d,h+.371,wall_m)
    b.block(0,d*.5,-.36,w+.063,d+.07,.751,basalt)
    for z,depth,t,m in ((.051,.183,.093,stone),(.139,.114,.041,cream),
                        (.346*h,.094,.071,shell),(.666*h,.092,.047,cream),
                        (h-.233,.094,.073,shell),(h-.063,.173,.098,light)):
        b.block(0,d*.5,z,w+.081,d+depth,t,m)
    pitch = w/count
    for j in range(count):
        x = pitch*(j+.5)-w*.5
        for k in range(3):
            m = lights[(j*5+3*k+count)%len(lights)]
            if not classic:
                kruisvenster(b,x,.279+k*h*.313,pitch*.361,h*.164,m)
            else:
                sash(b,x,0,.237+k*h*.311,pitch*.448,h*.209,m,frame=light,rows=4,cols=3)
        if classic and j>0:
            b.block(x-pitch*.5,-.058,h*.519,.166,.129,h*.811,red)
            b.block(x-pitch*.5,-.074,h-.311,.244,.198,.139,shell)
        for k in range(3):
            b.block(x+pitch*(k-1)*.319,-.073,h-.162,.126,.153,.138,cream)
    for side in (-1,1):
        for i in range(round(h/.209)):
            b.block(side*(w*.5-.119),-.037,i*.208+.121,.211+.091*(i%2),
                    .121,.161,cream if i%2 else stone)
    if gable:
        q = w*.5+.015
        p = [(-q,0,h),(q,0,h),(0,0,h+roof_height),
             (-q,d,h),(q,d,h),(0,d,h+roof_height)]
        b.add(p,[(0,1,2),(5,4,3)],wall_m)
        b.add(p,[(0,2,5,3),(2,1,4,5)],slate)
        b.tube(p[2],p[5],.059,seam,n=5)
        stepped_gable(b,w,h,roof_height,-.032,wall_m)
        for j in range(2):
            for side in (-1,1):
                pinnacle(b,side*q*(1.-j*.5),-.043,h+roof_height*(j*.5+.251),.353,.077)
        pinnacle(b,0,0,h+roof_height,.441,.071)
    else:
        hip(b,0,d*.5,h,w,d,roof_height,dormers=max(1,round(count*.742)))
    for j in range(round(count*.219)):
        x = w*((j+.654)/(round(count*.219)+.31)-.5)
        chimney(b,x,d*.644,h+.064,.457,roof_height+.184)
    place(b,'Binnenhof • Hofvijverzijde',u,v,0.,a)
    for side in (-1,1):
        q = city_parts()
        for i in range(3):
            for j in range(3):
                sash(q,(i-1)*d*.285,0,.261+j*h*.31,.378,.189*h,lights[(i+j*5)%9])
        x,y = rotate(u,v,a,side*w*.5,d*.5)
        place(q,'Binnenhof • Zijvleugel',x,y,0,a+side*pi/2)


def court():
    group('09  •  Binnenhof')
    # A low neck joins the tower to the taller, stepped ranges behind it.
    b = city_parts()
    b.block(0,0,1.293,2.761,3.104,2.596,wall)
    hip(b,0,0,2.572,2.761,3.104,.721,dormers=2)
    place(b,'Torentje • Verbindingsgang',-.038,2.947)
    rooms(5.357,.371,7.599,3.916,3.079,7,wall,1.069)
    rooms(11.627,.716,4.631,4.236,3.671,4,red,1.393)
    rooms(15.589,.444,3.113,3.914,3.816,3,wall,1.378,gable=True)
    kleefse_kamer()
    rooms(20.722,.393,3.151,3.891,3.976,3,wall,1.766,classic=True)
    rooms(28.197,.446,11.793,4.437,4.434,12,red,1.417,classic=True)
    erker()
    for i in range(5):
        u = 3.736+7.118*i
        wash('Hofvijverzijde',(u+.881,-3.841,.147),(u,.532,2.059),164,3.768)


def roos(b,z):
    """The rose window is recessed behind three concentric stone orders."""
    disc(b,0,-.116,z,.967,shade,40,.146)
    disc(b,0,-.131,z,.892,gray,40)
    for y,r,w,m in ((-.134,.943,.072,red),(-.171,.884,.049,shell),
                    (-.163,.783,.042,cream),(-.199,.213,.036,light)):
        archivolt(b,0,y,z,r,r,w,.097,m,36,stop=2*pi)
    for j in range(12):
        a = j*pi/6
        def p(t,r):
            return r*cos(t),-.176,z+r*sin(t)
        w = .123
        x,y,t = p(a,.651)
        disc(b,x,y+.014,t,w,'honey' if j%3==1 else gray)
        archivolt(b,x,y-.019,t,w,w,.031,.053,light,9,stop=2*pi)
        b.tube(p(a+.262,.213),p(a+.262,.807),.029,light,n=6)
        for s in (-1,1):
            b.tube(p(a,.469),p(a+.182*s,.609),.027,shell,n=5)
    disc(b,0,-.177,z,.171,amber,12)
    for j in range(6):
        a = j*pi/3
        b.tube((0,-.195,z),p(a,.233),.023,light,n=5)


def hoektoren(b,x,y):
    r = .486
    lathe(b,x,y,[(0,r+.042),(.503,r),(5.743,r)],wall,16)
    for t,w,m in ((3.914,.043,stone),(4.253,.027,cream),
                  (5.581,.023,shell),(5.723,.079,cream)):
        b.vertical(x,y,t-.046,t+.042,r+w,m,n=16)
    for i in range(16):
        a = i*pi/8
        def p(rad):
            return x+rad*cos(a),y+rad*sin(a)
        b.vertical(*p(.491),5.469,5.714,.041,cream,.073,n=5)
        if i%2:
            b.vertical(*p(.427),5.718,6.17,.061,shell,.072,n=6)
            b.vertical(*p(.473),4.629,5.223,.062,shade,n=6)
    b.vertical(x,y,5.685,6.181,.326,shade,n=12)
    for i in range(8):
        a = i*pi/4
        b.vertical(x+.291*cos(a),y+.291*sin(a),5.792,6.08,.073,
                   'honey' if i%3 else amber,n=7)
    b.vertical(x,y,6.129,6.221,.524,stone,.553,n=16)
    roof = [(6.214,.594),(6.337,.527),(6.513,.38),(7.976,.041)]
    lathe(b,x,y,roof,slate,8,pi/8)
    for j in range(8):
        a = (j+.5)*pi/4
        wire(b,[(x+r*cos(a),y+r*sin(a),t) for t,r in roof],.019,seam,5)
    weather_vane(b,x,y,7.836,.486)


def ridderzaal():
    group('10  •  Ridderzaal')
    b = city_parts()
    eave,high = 4.327,7.294
    half,span = 2.679,8.34
    b.block(0,span*.5,eave*.5,2*half,span,eave,wall)
    # Steep, continuous timber roof. The stone gable extends above the slates.
    polygon(b,[(-half,eave-.01),(half,eave-.01),(0,high)],-.057,.291,red)
    roof = [(-half-.106,.114,eave),(half+.106,.114,eave),
            (half+.106,span,eave),(-half-.106,span,eave),
            (0,.114,high-.171),(0,span-2.971,high-.171)]
    b.add(roof,[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)],slate)
    for i,j in ((0,4),(1,4),(4,5),(2,5),(3,5)):
        b.tube(roof[i],roof[j],.053,seam,n=6)
    for s in (-1,1):
        hoektoren(b,s*2.478,-.039)
        b.tube((s*half,-.087,eave),(0,-.087,high),.088,shell,n=6)
        b.tube((s*2.497,-.097,eave),(0,-.097,high-.168),.039,cream,n=6)
        for j in range(8):
            t = (j+.472)/8
            b.block(s*t*half,-.083,high*(1-t)+eave*t+.038,.108,.152,.173,cream)
        for j in range(3):
            x = s*(1.136+.282*j)
            arch(b,x,-.079,4.261,.217,1.279-.338*j,.174,shade,6)
            arch(b,x,-.091,4.347,.141,1.108-.338*j,.111,red,6)
        for j in range(5):
            x,y = s*half,.718+1.586*j
            b.block(x,y,2.197,.353,.269,4.394,wall)
            b.block(x,y,4.384,.414,.341,.138,shell)
            pinnacle(b,x,y,4.453,.592,.118)
            sash(b,s*(.633+j*.307),0,2.861,.156,1.063,gray,cols=1,rows=2)
    roos(b,5.254)
    b.block(0,-.051,4.209,4.331,.196,.078,shell)
    arch(b,0,-.073,6.334,.342,.419,.263,shade)
    archivolt(b,0,-.109,6.491,.191,.29,.046,.073,cream)
    pinnacle(b,0,0,7.271,.587,.116)
    place(b,'Ridderzaal • Roosvenster',*hall,0,bearing)
    u,v = rotate(*hall,bearing,.186,-3.684)
    wash('Ridderzaal',(u,v,4.269),(*hall,5.16),169,3.197,'ffca8a')


foam = 'Sproeiwater'
mist = 'Nevel'
jet = 'Vijverstraal'
surface(foam,'fff9ed',.37,.17,glow=.688)
surface(mist,'8faab2',.41,.34,glow=.239)
surface(jet,'d0e7e7',.26,.41,glow=.521)


def fountain():
    """Cluster of jets. The arch of each stream breaks up as it falls."""
    group('11  •  Fontein')
    b = city_parts()
    r = Random(3718)
    b.vertical(0,0,-.241,.05,.241,black,n=16)
    b.vertical(0,0,.026,.082,.251,stone,.192,n=16)
    b.vertical(0,0,.081,1.795,.076,jet,.037,n=7)
    for i in range(10):
        a = .628319*i+.186
        reach = 1.837+r.uniform(-.079,.061)
        crest = r.uniform(.922,1.238)
        def arc(t):
            k = .106+reach*t
            return k*cos(a),k*sin(a),4*crest*t*(1-t)+.061*(1-t)
        for j in range(19):
            t = j/19
            m = (mist,foam,jet)[(j+i*2)%3]
            if j<13 or r.random()<.66:
                b.tube(arc(t),arc(t+(.986 if j<12 else .768)/19),
                       .024 if j<9 else .019,m,n=5)
        for j in range(27):
            t = r.uniform(.186,1)
            x,y,z = arc(t)
            width = .107*t
            dx = r.uniform(-width,width)
            dy = r.uniform(-width,width)
            z += r.uniform(-.206,.072)*t
            b.vertical(x+dx,y+dy,z,z+r.uniform(.026,.072),.016,jet,.006,n=4)
        x,y,_ = arc(1)
        for j in range(13):
            u,v = r.uniform(-.246,.246),r.uniform(-.246,.246)
            b.tube((x+u,y+v,-.01),(x+u*1.27,y+v*1.27,r.uniform(.028,.143)),
                   .039,foam if j%3 else mist,.008,n=4)
        for j in range(15):
            q = r.uniform(0,2*pi)
            rho = r.uniform(.072,.529)
            b.block(x+rho*cos(q),y+rho*sin(q),.013,r.uniform(.064,.189),.043,.019,
                    mist if j%3 else jet)
    for i in range(11):
        a = i*2*pi/11
        h = r.uniform(1.749,2.171)
        w = r.uniform(.164,.314)
        def surge(t):
            k = .033+w*t*t
            return k*cos(a),k*sin(a),4*h*t*(1-t)+.084
        wire(b,[surge(j/21) for j in range(14)],.023,foam if i%3 else jet)
        for j in range(19):
            x,y,z = surge(r.uniform(.399,.979))
            dx,dy = r.uniform(-.078,.078),r.uniform(-.078,.078)
            b.vertical(x+dx,y+dy,z,z+r.uniform(.027,.085),.018,jet,.006,n=4)
    place(b,'Hofvijver • Fontein',*nozzle,level)
    u,v = nozzle
    wash('Fontein',(u-.39,v-.484,level+.124),(u,v,.871),7.386,1.129,'d5eaff')


streets = [District(label,732+i*34,haze,spaced_dormers=True,
                    roof_course=.098 if i<2 else None) for i,(label,haze) in enumerate((
    ('Lange Vijverberg',.012),('Plein',.05),('Tournooiveld',.08)))]
bricks = ('redbrick','brick','brick','sandstone','stone','redbrick',
          'terracotta','cream','brick','brick','white','rose')
roofs = ('slate','tile','tile','slate','redtile','zinc','slate')


def district_house(r,u,v,w,depth,*,a=0.,front=False):
    x,d = hof(u,v)
    if abs(x)>37.681 or d< -118.386:
        return
    row = sum(d>t for t in (1.2,9.719))
    stories = r.choice((2,3,3,4))
    storey = r.uniform(.852,1.083)*(1.-.081*row)
    h = storey*stories
    rise = storey*r.uniform(.719,1.21)
    if d>3.41:
        # Compress the town in the distance. The low rooftops retain their
        # individual silhouettes between the high-rise blocks.
        h = min(h,3.994-.072*max(d-10.,0.)-rise)
    z = grade(x,d+.528*hypot(w,depth))-.036
    h += grade(x,d)-z
    style = r.choice(('front','front','hip','gable') if front else ('hip','gable','gable'))
    wall_m = r.choice(bricks)
    bays = max(3,round(w/.827))
    roof_m,stacks,dormers = r.choice(roofs),r.choice((1,1,2)),r.random()<.651
    if buiten(x,d,z+h+rise,hypot(w,depth)/2):
        return
    streets[row].house(x,d,z,w,depth,h,stories,wall_m,roof_m,axis+a,
                       style=style,rise=rise,bays=bays,
                       chimneys=stacks,dormers=dormers,roof_detail=row<2)
    if (-25.<u< -21. and -34.<v<0.) or (-88.<v< -49. and abs(x)<26.):
        herenhuis(u,v,z,w,depth,h,stories,bays,rise,a,style,wall_m)


def old_town():
    group('13  •  Den Haag')
    r = Random(2412)
    v = 2.776
    u = -59.196+r.uniform(.12,.85)
    while u+2.17<-14.495:
        width = min(-14.495-u,r.uniform(2.173,4.159))
        depth = r.uniform(2.42,3.589)
        offset = r.uniform(-.163,.206)
        district_house(r,u+width*.5,v+offset,width,depth,front=r.random()<.56)
        u += width+r.choice((.141,.209,.36,.617,1.104))
    # The rows behind moved to horizon(). This keeps the houses in front as they were.
    r.getrandbits(32*4290)
    # Buildings east of the pond follow its short, perpendicular embankment.
    for i in range(4):
        u = east-10.772-i*5.326
        v = -37.179
        while v< -3.44:
            w = min(r.uniform(2.43,4.21),-.146-v)
            dep = r.uniform(3.506,4.751)
            district_house(r,u,v+w*.5,w,dep,a=pi*.5,front=i%2==0)
            v += w+r.uniform(.213,.624)
    # Along the Lange Vijverberg the houses turn back across a broad walk.
    # A cross street through the nearer blocks leaves a little sky reflection
    # and the long double row of trees visible below the edge of the pond.
    for i in range(6):
        v = -53.764-i*6.786
        mid = 17.136+2.613*i+.946*cos(i*.791)
        half_gap = (2.18,2.023,3.731,4.153,2.363,2.129)[i]
        for s in (-1,1):
            u = mid+s*half_gap
            while abs(u-mid)<32.-i*1.173:
                w = r.uniform(3.116,5.363)
                dep = r.uniform(4.212,5.787)
                district_house(r,u+s*w*.5,v+r.uniform(-.247,.221),w,dep,
                               front=(i%3==1))
                u += s*(w+r.choice((.182,.231,.683,1.729)))


bark = 'Iep'
surface(bark,'704529',.82,texture=('301d19',(12,11,.721),.016))
leaves = {
    'linden': ('1f361f','36461c','687627','80a225','c7bf46'),
    'oak': ('1c3022','2a411b','3a6018','689225','95a72d'),
    'elm': ('213224','3f5626','627125','9d962c','d4b546'),
    'bush': ('192b20','224026','356120','65861e','7ea329'),
    'pink': ('8d1e45','c33067','df4b68','f5788a','ffbba9'),
    'gold': ('a74b29','da6623','e58222','ffb434','ffce52'),
    'white': ('ce966e','e4b387','f6dcb1','fff5d5','fffeed')}
for family in leaves.values():
    for pigment in family:
        foliage('Den Haag '+pigment,pigment)


def tint(kind,i):
    return 'Den Haag '+leaves[kind][i]


def crown(c,p,w,r,kind,count):
    """Faceted core, then a broken outline of leaves projecting beyond it."""
    rows = []
    for i,(z,k) in enumerate(((-.863,.381),(-.236,.824),(.51,.756),(.91,.294))):
        side = []
        for j in range(7):
            a = 2*pi*(j+.217*i)/7
            t = w*k*r.uniform(.837,1.117)
            side.append(p+Vector((cos(a)*t,sin(a)*t,w*(z+.081*cos(a*3)))))
        rows.append(side)
    rings(c,rows,tint(kind,r.choice((0,1,1,2))))
    for j in range(count):
        a = 2.399*j+r.uniform(-.37,.41)
        z = r.uniform(-.946,1.)
        t = w*sqrt(1.-z*z)
        ray = Vector((t*cos(a),t*sin(a),w*z))*r.uniform(.961,1.199)
        side = w*Vector((-.187*sin(a),.187*cos(a),r.uniform(-.102,.118)))
        mid = p+ray*.747+up*w*.133
        mat = r.choice((1,2,2,3,3,4)) if z>.073 else r.choice((0,1,1,2,3))
        panel(c,[p+ray*.329,mid-side,p+ray,mid+side],tint(kind,mat))


def tree(u,v,h,kind='linden',detail=1,*,z=None):
    r = Random(round(u*1127+v*1213))
    b,c = city_parts(),city_parts()
    if z is None:
        z = grade(*hof(u,v))
    if buiten(*hof(u,v),z+h):
        return
    trunk = Vector((.027*h,-.011*h,.353*h))
    b.tube((0,0,-.059),trunk,.043*h,bark,.024*h,n=8)
    c.tube(trunk,trunk+Vector((-.052*h,.046*h,.431*h)),.022*h,bark,.006*h,n=6)
    for j in range(9+6*detail):
        a = j*2.399+r.uniform(-.189,.212)
        t = j/(8+6*detail)
        dist = h*(.214+.057*sin(pi*t)-.19*t**3)*r.uniform(.647,1.096)
        p = Vector((dist*cos(a),dist*sin(a),h*(.441+.451*t)))
        fork = p.lerp(trunk,.417)-up*.047*h
        c.tube(trunk,fork,.012*h,bark,.008*h,n=6)
        c.tube(fork,p,.008*h,bark,.003*h,n=5)
        crown(c,p,h*r.uniform(.128,.197),r,kind,26+49*detail)
    place(b,'Iepen • Takken',u,v,z)
    ob = place(c,'Linden canopy • Hofvijver',u,v,z)
    ob['breeze'] = .364


def island():
    group('14  •  Eiland in de Hofvijver')
    u,v = 14.872,-13.714
    b = city_parts()
    c = city_parts()
    r = Random(1329)
    moss = 'Vijveroever'
    surface(moss,'78922f',.83,texture=('294114',(3,4,7),.022))
    def edge(i,s,z):
        a = .5*pi*i/12
        def bend(t):
            return t/(.162+.838*abs(t))**.389
        return Vector((2.644*s*bend(cos(a)),1.691*s*bend(sin(a)),z))
    rings(b,[[edge(i,s,z) for i in range(48)]
             for s,z in ((1.,-.38),(.991,.174),(.967,.223))],basalt)
    rings(b,[[edge(i,s,z) for i in range(48)]
             for s,z in ((.966,.198),(.943,.267),(.641,.328))],moss)
    for i in range(48):
        p = edge(i,1.,-.136)
        b.vertical(p.x,p.y,p.z,.217+r.uniform(-.041,.054),.09,timber,n=6)
        b.tube(edge(i,.987,.206),edge(i+1,.987,.206),.046,timber,n=6)
        if i%7!=3:
            q = edge(i,.869,r.uniform(.267,.527))
            crown(c,q,r.uniform(.279,.534),r,r.choice(('bush','oak','linden')),61)
    for s in (-1,1):
        b.vertical(1.51*s,-1.301,.234,.839,.032,black,n=6)
        b.block(1.51*s,-1.313,.784,.308,.056,.194,light)
        b.block(1.51*s,-1.341,.784,.266,.021,.143,'ad2632')
    for j in range(72):
        p = edge(j*.667+r.uniform(-.241,.251),r.uniform(.837,1.029),.331)
        q = p+Vector((r.uniform(-.121,.111),r.uniform(-.118,.133),r.uniform(.144,.459)))
        c.tube(p-up*.177,q,.017,tint('bush',3),.008,n=5)
        c.tube(q-up*.036,q+up*.114,.039,tint('elm',r.randrange(2,5)),.008,n=6)
    b.vertical(-.643,.369,.24,4.976,.044,light,.023,n=6)
    egg(b,-.643,.369,5.017,.063,.079,gilt)
    tricolour('Nederland',*hof(u-.643,v+.369),level+4.886,1.166,
              ('ad1823','white','15387d'),.117)
    place(b,'Hofvijver • Eiland',u,v,level)
    ob = place(c,'Linden canopy • Oever',u,v,level)
    ob['breeze'] = .284
    for x,y,h,k in ((-1.519,.131,2.773,'elm'),(.811,.594,3.843,'oak'),
                    (.24,-.752,2.491,'linden'),(1.796,-.29,2.96,'linden')):
        tree(u+x,v+y,h,k,2,z=level+.314)


def inner_gardens():
    group('15  •  Korte Vijverberg')
    for u,v,h,k in ((-13.862,2.071,3.814,'oak'),
                    (-12.966,-2.938,4.783,'linden'),
                    (-14.712,-.67,3.791,'elm'),
                    (-12.651,-7.467,3.293,'linden'),
                    (-1.421,5.946,3.26,'linden'),
                    (-.057,6.176,4.316,'linden'),
                    (7.518,6.842,3.774,'linden'),
                    (11.469,6.018,4.582,'linden'),
                    (15.361,5.876,4.818,'oak'),
                    (20.677,5.653,4.596,'elm'),
                    (24.495,6.163,5.124,'linden'),
                    (30.529,6.217,4.677,'oak')):
        tree(u,v,h,k,2 if u<0 else 1)
    for j in range(7):
        tree(-12.898,-11.585-3.951*j,3.373+.669*cos(1.667*j),
             ('elm','linden','oak')[j%3],1)


def street_trees():
    group('16  •  Lange Vijverberg')
    r = Random(35171)
    for row in range(2):
        for j in range(14):
            u = -10.843+3.797*j+.879*row
            v = near-1.479-4.928*row
            if 9.774<u<18.566:
                continue
            height = r.uniform(3.657,5.298)
            if 18.<u<26.:
                height *= .866
            tree(u,v,height,r.choice(('oak','linden','elm')),2)
    for j in range(6):
        v = -53.764-6.786*j
        mid = 17.136+2.613*j+.946*cos(j*.791)
        for s in (-1,1):
            if j%2 or s<0:
                tree(mid+s*1.171,v+.823,r.uniform(2.147,3.068),
                     r.choice(('oak','linden','elm')))
            tree(mid+s*1.294,v-1.613,r.uniform(2.614,3.324),'linden')


def stepped_gable(b,w,h,rise,y,wall_m):
    """Descending stone caps on the little Dutch merchant houses."""
    n = 4 if w<3.781 else 5
    for j in range(n):
        t = j/n
        span = w*(1.-t)
        z = h+rise*t
        rh = rise/n
        b.block(0,y,z+rh*.518,span,.142,rh*1.052,wall_m)
        b.block(0,y-.023,z+rh,span+.089,.206,.056,light)
    b.block(0,y-.054,h+.39*rise,.504,.127,.397,light)
    b.block(0,y-.128,h+.39*rise,.39,.062,.317,gray)
    b.block(0,y-.164,h+.39*rise,.032,.036,.317,light)
    b.block(0,y-.082,h+rise+.076,.311,.126,.113,stone)


def herenhuis(u,v,z,w,depth,h,stories,bays,rise,a,style,wall_m):
    """Joinery, shutters and pediments on the short and long embankments."""
    b = city_parts()
    r = Random(round((u-v)*799.13))
    pitch = w/bays
    storey = h/stories
    width = min(.46*pitch,.45*storey)
    y = -depth*.5
    if style=='front':
        stepped_gable(b,w,h,rise,y-.09,wall_m)
    for k in range(2):
        b.block(0,y-.05,h-.148*k,w+.083,.183-.046*k,.094-.043*k,light)
    for i in range(bays):
        x = pitch*(i+.5)-w*.5
        for j in range(stories):
            t = storey*(j+.21)
            if j==0 and i==bays//2:
                b.block(x,y-.051,.416*storey,.551,.064,.827*storey,green)
                b.block(x,y-.081,.738*storey,.394,.061,.13*storey,'honey')
                b.block(x,y-.054,.891*storey,.792,.154,.092,shell)
                continue
            b.block(x,y-.031,t+.573*storey,width+.093,.05,.046,light)
            b.block(x,y-.053,t-.018,width+.167,.126,.061,light)
            b.block(x,y-.044,t+.279*storey,.023,.032,.568*storey,light)
            b.block(x,y-.044,t+.36*storey,width,.051,.033,light)
            if r.random()<.29 and i!=bays//2:
                for s in (-1,1):
                    b.block(x+s*width*.817,y-.033,t+.268*storey,
                            .301*width,.057,.569*storey,green)
    for s in (-1,1):
        b.vertical(s*(w*.5-.071),y-.042,.079,h,.029,seam,n=5)
    place(b,'Vijverberg • Trapgevel',u,v,z,a)


def lantern(u,v,a=0.):
    b = city_parts()
    lathe(b,0,0,[(-.025,.071),(.04,.102),(.211,.083),(.236,.049),
                 (1.038,.027),(1.137,.063),(1.161,.077)],green,8)
    b.vertical(0,0,.148,.17,.087,gilt,n=6)
    lathe(b,0,0,[(1.161,.091),(1.469,.132)],opal,6)
    for j in range(6):
        t = pi*j/3
        b.tube((.092*cos(t),.092*sin(t),1.16),(.137*cos(t),.137*sin(t),1.49),
               .014,black,n=4)
    lathe(b,0,0,[(1.454,.164),(1.487,.171),(1.551,.056),(1.579,.029)],black,6)
    egg(b,0,0,1.589,.033,.056,gilt,6)
    place(b,'Lantaarns',u,v,0.,a)


def bench(u,v,a):
    b = city_parts()
    for s in (-1,1):
        x = s*.274
        for t in (-1,1):
            b.tube((x,.092*t,0),(x,.057*t,.181),.021,black,n=6)
        b.tube((x,.061,.072),(x,.126,.337),.017,black,n=5)
        b.block(x,0,.142,.047,.231,.037,black)
    for i in range(3):
        b.block(0,(i-1)*.063,.17,.737,.054,.033,timber)
    for i in range(2):
        b.block(0,.087+i*.019,.257+i*.071,.741,.034,.059,green)
    place(b,'Bankjes aan het water',u,v,0.,a)


def planter(u,v,a,flowers):
    b,c = city_parts(),city_parts()
    r = Random(round(1171*u-987*v))
    b.block(0,0,.14,1.434,.511,.247,green)
    b.block(0,0,.247,1.512,.556,.069,black)
    for i in range(11):
        b.block((i-5)*.129,-.258,.133,.118,.026,.199,green)
    for i in range(17):
        x = r.uniform(-.724,.724)
        for s in (-1,1):
            p = Vector((x,s*r.uniform(.013,.278),r.uniform(.237,.371)))
            crown(c,p,r.uniform(.104,.196),r,'bush',14)
            q = p+Vector((.063,.077*s,r.uniform(.052,.118)))
            m = 'white' if i%4==3 else flowers
            crown(c,q,r.uniform(.052,.113),r,m,13)
    place(b,'Bloembakken',u,v,0.,a)
    ob = place(c,'Quayside planting • Petunia',u,v,0.,a)
    ob['breeze'] = .176


def shore_edges():
    """Stones, bollards and chains along the two public walks."""
    for u,v,n,a in ((east-.146,-18.816,34,pi/2),
                    (-10.721,far+.133,2,0.),
                    (11.457,near-.174,42,pi)):
        b = city_parts()
        for i in range(n+1):
            x = (i-n*.5)*1.079
            b.vertical(x,0,.017,.346,.037,green,n=7)
            b.vertical(x,0,.028,.113,.062,black,n=7)
            egg(b,x,0,.361,.052,.059,green,6)
            if i<n:
                wire(b,[(x+1.079*j/5,0,.31-.169*sin(j*pi/5)) for j in range(6)],
                     .012,black,4)
        place(b,'Kettingen • Kade',u,v,0.,a)
    b = city_parts()
    b.block(east-4.293,-18.952,.006,3.711,37.763,.01,'944c37')
    b.block(11.712,near-8.946,.007,51.672,2.863,.01,'8c614e')
    for x in (east-6.236,east-2.409):
        b.block(x,-18.962,.014,.197,37.721,.017,shell)
    for y in (near-7.371,near-10.526):
        b.block(11.712,y,.017,51.672,.181,.017,shell)
    for i in range(19):
        for s in (-1,1):
            b.block(east-4.334+s*1.519,-.843-1.964*i,.019,.078,.971,.017,cream)
    place(b,'Ground cover • Klinkerstraten')


def walks():
    group('17  •  Langs de kade')
    shore_edges()
    paths = []
    for j in range(8):
        v = (-3.985,-8.327)[j] if j<2 else -12.371-3.951*(j-2)
        lantern(east-.423,v)
        bench(east-1.621,v-.484,pi/2)
        planter(east-.579,v-1.291,pi/2,('pink','gold')[j%2])
        paths.append((*hof(east-2.069,v-.727),.016,1+j%3))
        paths.append((*hof(east-6.822,v-1.549),.016,2-j%2))
    for j in range(10):
        u = -10.533+j*4.639
        lantern(u,near-.394)
        bench(u+.879,near-.593,pi)
        planter(u+2.189,near-.436,0.,('gold','pink','pink')[j%3])
        paths.append((*hof(u+.921,near-2.73),.016,1+j%3))
        paths.append((*hof(u-.091,near-4.841),.016,2-j%2))
    for u in (-12.086,-9.436):
        lantern(u,far+.346)
    for u,v,n in ((-10.641,.621,2),(-10.346,1.683,1),(-10.141,3.16,2),
                  (-13.631,-.294,2),(-13.994,-4.517,1),(15.976,-38.528,2)):
        paths.append((*hof(u,v),.013,n))
    coats = ('5d7681','fff1cf','c66524','a33435','45788e','be4e42','eeb343','406a67')
    strollers('Vijverberg • Wandelaars',3112,paths,coats,.449)
    for u,v in ((-10.163,.794),(-14.663,-3.668),(-14.628,-12.274),
                (-14.881,-18.146),(13.649,-40.813)):
        wash('Avondlicht',(u,v,3.772),(u+.42,v+.611,0),76,3.296)


def kleefse_kamer():
    b = city_parts()
    w,d,h = 1.875,4.261,4.477
    b.block(0,d*.5,2.12,w,d,4.711,red)
    b.block(0,d*.5,-.218,w+.061,d+.033,.647,basalt)
    for j in range(4):
        for s in (-1,1):
            x = s*.407
            kruisvenster(b,x,.318+1.041*j,.386,.589,lights[2*j+(s>0)])
            archivolt(b,x,-.081,.989+j*1.041,.229,.124,.043,.099,cream,9)
        b.block(0,-.051,.126+1.041*j,w+.109,.146,.054,shell)
    b.block(0,d*.5,h,w+.144,d+.116,.167,shell)
    b.block(0,d*.5,h+.079,w+.061,d+.044,.081,black)
    for j in range(5):
        x = (j-2)*.416
        b.block(x,.026,h+.186,.236,.206,.397,red)
        b.block(x,.026,h+.394,.284,.229,.061,stone)
    for j in range(1,10):
        for s in (-1,1):
            b.block(.836*s,.417*j,h+.177,.217,.221,.397,red)
            b.block(.836*s,.417*j,h+.393,.278,.254,.061,stone)
    place(b,'Binnenhof • Kleefse Kamer',18.152,.361)


def erker():
    """Projecting bay and high window arcade of the Trêveszaal."""
    b = city_parts()
    w,h = 2.872,4.743
    b.block(0,.36,(h-.681)*.5,w,.861,h+.681,wall)
    b.block(0,.366,-.194,w+.097,.939,.619,basalt)
    for z,k in ((.179,.096),(.944,.067),(1.171,.137),(2.863,.128),
                (3.044,.083),(4.211,.086),(4.566,.192)):
        b.block(0,.312,z,w+.177,.956,k,shell)
    for j in range(3):
        x = (j-1)*.86
        sash(b,x,-.095,.294,.52,.591,gray,frame=cream,rows=2)
        for t,rise in ((1.411,1.264),(3.224,.841)):
            arch(b,x,-.098,t,.579,rise,.163,amber if j!=2 else 'curtain')
            archivolt(b,x,-.181,t+rise-.163,.297,.172,.062,.144,cream,10)
            for s in (-1,1):
                b.block(x+s*.317,-.151,t+rise*.444,.062,.136,rise-.123,shell)
            b.block(x,-.141,t+rise*.5,.049,.117,rise,light)
            for i in range(1,5):
                b.block(x,-.152,t+rise*i/5,.594,.116,.036,light)
            b.block(x,-.201,t+rise+.021,.089,.053,.11,light)
    ridge_points = [(-w*.5,-.056,4.692),(w*.5,-.056,4.692),(0,-.056,5.638),
                    (-w*.5,2.416,4.692),(w*.5,2.416,4.692),(0,2.416,5.638)]
    b.add(ridge_points,[(0,2,5,3),(2,1,4,5)],slate)
    stepped_gable(b,w,4.646,1.044,-.097,red)
    for s in (-1,1):
        b.block(s*1.419,-.122,2.401,.11,.186,4.211,cream)
        pinnacle(b,s*1.408,-.063,4.88,.381,.084)
    b.block(0,-.092,4.376,w,.219,.185,cream)
    for i in range(12):
        disc(b,(i-5.5)*.199,-.231,4.393,.044,gilt,7)
    pinnacle(b,0,-.036,5.687,.547,.11)
    place(b,'Binnenhof • Trêveszaal',28.197,-.029)


def light_walk():
    wash('Eiland',(13.517,-15.311,-.144),(14.291,-13.842,1.591),16,1.526,'ffdb99')
    for u in (-4.396,6.336,21.388,29.926):
        wash('Iepen',(u,near+.362,1.471),(u+.381,near-2.047,1.517),43,2.868)


stad = bd.City('Den Haag',1248,near=15.,far=68.,top=.43,level=0.,turn=axis+.11,shrink=.52,start=-10.,
               storey=.47,pitch=.35,street=.5,cell=(7.4,6.2),haze=(.03,.2))
polder = bd.plain('Delfland',1621,near=30.,far=172.,top=.3955,turn=.62,shrink=.3,cell=(3.6,10.),
                  haze=(.04,.28),fill=False)
stad.base,polder.base = lambda d: grond(d)-.03,lambda d: grond(d)-.06
polder.street,polder.warp = .17,.06
kas,ruit,goot = 'Kasdek','Kasglas','Kasdek in de schaduw'
groeidek,groeilicht = 'Kasdek • assimilatielicht','Kasglas • assimilatielicht'
surface(goot,'93abb0',.42)
for name,tone,licht in ((kas,'e6eeec',0),(ruit,'7fa79c',0),(groeidek,'e6eeec',.15),(groeilicht,'7fa79c',.21)):
    surface(name,tone,.42,glow=licht)
    material(name).node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1.,.25,.02,1.)


def gevel(outline,h,w,l,wall_m,roof_m=slate,trim=None):
    """A tower from its front elevation: points in shares of w and h, counterclockwise."""
    b = city_parts()
    pts = [(u*w,t*h) for u,t in outline]
    b.face([(x,-l/2,z) for x,z in pts],wall_m)
    b.face([(x,l/2,z) for x,z in reversed(pts)],wall_m)
    for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1]):
        if z == v == 0:
            continue
        b.face([(x,-l/2,z),(x,l/2,z),(u,l/2,v),(u,-l/2,v)],roof_m if abs(x-u)>.3*abs(z-v) else wall_m)
        if trim and abs(x-u)>.3*abs(z-v):
            b.tube((x,-l/2,z),(u,-l/2,v),.035,trim,n=4)
    return b


def glas(tone,lit=.36,**look):
    return bd.facade(tone,.19,.23,lit=lit,**dict(dict(pane=(.8,.72),frame='c9d5dc',glass=('3b5670','93b4c9')),**look))


def hoftoren(h,w):
    """The Hoftoren: a white grid of windows, above it a long glass slope that climbs to a blade."""
    y,blauw = -.35*w,'46586e'
    b = gevel([(-.5,0),(.5,0),(.5,.73),(.47,.765),(.4,.79),(0,.893),(-.42,1.),(-.47,1.),(-.5,.9)],h,w,.7*w,
              glas('d2d6d6',pane=(.5,.62),frame='f0efea'),blauw,light)
    b.face([(u*w,y-.012,z*h) for u,z in ((-.43,.785),(.36,.785),(0,.88),(-.42,.985))],blauw)
    for k in range(9):
        u = -.34+.085*k
        b.vertical(u*w,y-.03,.785*h,(.89-.255*u)*h,.014*w,light,n=4)
    b.block(-.47*w,y-.02,.5*h,.055*w,.08,h,light)
    b.block(0,y-.02,.782*h,.94*w,.05,.012*h,light)
    return b


def citruspers(h,w):
    """The Zurichtoren: red brick under a wide, ribbed lemon squeezer of sea-green steel."""
    b,r,k,rib = city_parts(),.54*w,.69*h,'8fcfc0'
    lathe(b,0,0,[(0,r),(k,r)],bd.facade('a54c36',.2,.25,pane=(.56,.5),frame='7fb5a6',lit=.34),8,pi/8)
    for z in (.2,.36,.52,.68):
        lathe(b,0,0,[(z*h-.03,1.02*r),(z*h+.03,1.02*r)],'5fa394',8,pi/8)
    rows = [(k,1.05*r),(k+.07*h,1.07*r),(k+.16*h,.95*r),(k+.24*h,.72*r),(k+.28*h,.48*r)]
    lathe(b,0,0,rows,'3f857c',16)
    for z,q in rows[1:4]:
        lathe(b,0,0,[(z-.02,1.03*q),(z+.02,1.03*q)],rib,16)
    for j in range(12):
        c,s = cos(j*pi/6),sin(j*pi/6)
        wire(b,[(1.03*q*c,1.03*q*s,z) for z,q in ((k-.09*h,1.05*r),*rows,(h,.42*r))],.026,rib,4)
    return b


def castalia(h):
    """Castalia: two slabs with steep blue roofs between pointed gables of brick."""
    b,steen,dak = city_parts(),'a0412e','5d7ba4'
    m = bd.facade(steen,.2,.25,pane=(.54,.6),frame='efe9df',lit=.36)
    for x,y,t in ((-.64,.2,.96*h),(.64,-.2,h)):
        e = .7*t
        b.block(x,y,e/2,1.12,1.1,e,m)
        b.block(x,y-.54,e+.02*h,.62,.2,.1*h,'34558a')
        for s in (-1,1):
            b.face([(x-.5,y+.56*s,e),(x+.5,y+.56*s,e),(x+.5,y,.975*t),(x-.5,y,.975*t)][::-s],dak)
            b.add([(x+.54*s+i,y+v,z) for i in (-.05,.05) for v,z in ((-.6,e-.05*h),(.6,e-.05*h),(0,t))],
                  [(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],steen)
    return b


def ministerie(h,w,steen,stijl,*,schouder=False):
    """A tower on the Turfmarkt, a plain slab with a crown of posts."""
    b,l = city_parts(),.72*w
    m = bd.facade(steen,.18,.23,pane=(.46,.64),frame=stijl,glass=('2b343f','8497a6'),lit=.36)
    b.block(0,0,.48*h,w,l,.96*h,m)
    b.block(0,0,.965*h,1.03*w,l+.03*w,.014*h,stijl)
    if schouder:
        b.block(-.56*w,0,.38*h,.14*w,.9*l,.76*h,m)
    for s in (-1,1):
        for i in range(8):
            b.block((i/7-.5)*.96*w,s*.47*l,.985*h,.045*w,.045*w,.045*h,stijl)
        for i in (-1,0,1):
            b.block(s*.48*w,.24*i*l,.985*h,.045*w,.045*w,.045*h,stijl)
    return b


def strijkijzer(h,w):
    """The flat iron: dark walls between round bays of glass, under a wide floating roof."""
    b = city_parts()
    plan = [(-.12,-.62),(.12,-.62),(.5,.5),(-.5,.5)]
    wand = bd.facade('4f4a54',.17,.23,pane=(.62,.5),frame='6d666e',glass=('5a6672','c6ced2'),lit=.42)
    def rond(z,s):
        return [(s*u*w,s*v*w,z*h) for u,v in plan]
    for z0,z1,s,m in ((0,.95,1.,wand),(.95,1.,.8,'c8b49a')):
        p,q = rond(z0,s),rond(z1,s)
        for i in range(4):
            b.face([p[i],p[(i+1)%4],q[(i+1)%4],q[i]],m)
    for u,v in plan:
        lathe(b,.93*u*w,.93*v*w,[(0,.12*w),(.96*h,.12*w)],glas('9db1bd'),10)
    rings(b,[rond(.955,.98),rond(.965,.98)],'8f98a2')
    lathe(b,0,-.02*w,[(.995*h,.5*w),(1.01*h,.84*w),(1.022*h,.84*w),(1.035*h,.55*w)],'b9c0c6',14)
    return b


def stadhuis():
    """Richard Meier's white city hall: two long slabs, the glass hall between them, the round library."""
    b = city_parts()
    wit = bd.facade('f8f7f3',.24,.25,pane=(.92,.5),frame='ffffff',glass=('41586c','a5bccb'),lit=.4)
    for y,h,l in ((0,2.5,4.6),(1.1,2.9,4.6)):
        b.block(0,y,h/2,l,.62,h,wit)
        b.block(0,y,h+.03,l+.08,.7,.07,'f8f7f3')
    b.block(0,.55,1.3,4.4,.5,2.6,glas('b9d0da',.5))
    lathe(b,-2.15,-.35,[(0,.62),(1.75,.62)],wit,16)
    lathe(b,-2.15,-.35,[(1.75,.68),(1.83,.68)],'f8f7f3',16)
    return b


def nieuwe_kerk():
    """Two octagons grown together under one steep roof, with a small lantern on top."""
    b = city_parts()
    for x in (-.62,.62):
        lathe(b,x,0,[(0,.95),(1.15,.95)],red,8,pi/8)
        lathe(b,x,0,[(1.15,1.02),(1.2,1.02),(2.25,.3)],slate,8,pi/8)
        for j in range(8):
            a = j*pi/4
            b.block(x+.885*cos(a),.885*sin(a),.62,.09,.09,.7,'cool')
    b.block(0,0,1.62,1.3,.7,.95,slate)
    b.block(0,0,2.42,.34,.34,.7,light)
    lathe(b,0,0,[(2.77,.22),(2.86,.24),(3.02,.1),(3.12,.12),(3.5,.01)],seam,8,pi/8)
    return b


def leg(b,name,x,d,a=0.):
    """Lay something wide and low on the polder. It follows the curve of the ground."""
    def op(u,v,z):
        x1,d1 = rotate(x,d,a,u,v)
        return x1,d1,z+polder.base(d1)
    b.vs = [op(*v) for v in b.vs]
    return bd.put(b,name,0,0,0,haze=.7*polder.air(d),paint=True)


def kassen(x,d,n,l,a,licht):
    """Glasshouses, n low gables side by side. Some crops grow by lamplight."""
    b,w = city_parts(),.84*n
    front,deck = (groeilicht,groeidek) if licht else (ruit,kas)
    for i in range(n):
        p,q,r = (i*.84-w/2+t for t in (0.,.42,.84))
        b.face([(p,-l/2,0),(r,-l/2,0),(r,-l/2,.4),(q,-l/2,.72),(p,-l/2,.4)],front)
        b.face([(p,-l/2,.4),(q,-l/2,.72),(q,l/2,.72),(p,l/2,.4)],deck)
        b.face([(q,-l/2,.72),(r,-l/2,.4),(r,l/2,.4),(q,l/2,.72)],goot)
        for y,z,u,v in ((p,.4,q,.72),(q,.72,r,.4),(p,0,p,.4)):
            b.tube((y,-l/2-.03,z),(u,-l/2-.03,v),.035,light,n=3)
    for k in (-1,1):
        b.face([(k*w/2,-k*l/2,0),(k*w/2,k*l/2,0),(k*w/2,k*l/2,.4),(k*w/2,-k*l/2,.4)],front)
    leg(b,'Kassen van Delfland',x,d,a)
    polder.reserve(x,d,w+.8,l+.8,a)


def horizon():
    group('12  •  Residentie en Delfland')
    r = Random(1248)
    # The real bearings are pressed together so that both towers of Delft still meet the phone.
    def zet(name,u,top,b,a=0.,**look):
        x,d = stad.spot(u,top)
        look.setdefault('haze',.8*stad.air(d))
        return stad.put(b,x,d,a,name=name,**look)
    zet('Hoftoren',-7.05,.447,hoftoren(7.1,1.7),.2)
    zet('Zurichtoren',-5.95,.4575,citruspers(4.9,1.6),.1)
    zet('Castalia',-4.55,.4555,castalia(6.1),.42)
    zet('De Kroon',-3.05,.4415,ministerie(6.3,1.4,'7b3028','a25447',schouder=True),.12)
    zet('Ministeries • JuBi',-2.05,.4465,ministerie(7.,1.3,'c0bdb1','dedbd1'),.12)
    zet('Ministeries • JuBi',-1.05,.4465,ministerie(6.6,1.25,'788986','a0ada8'),.12)
    zet('Strijkijzer',7.05,.4445,strijkijzer(6.3,1.1),.25)
    zet('Stadhuis',7.5,.4565,stadhuis(),-.14,haze=.04)
    zet('Nieuwe Kerk',12.6,.464,nieuwe_kerk(),axis,haze=.04,flood=.25)
    zet('Hollands Spoor',10.1,.449,bd.hall(3.2,3.6,1.4,naves=2,wall='redbrick',roof='7b8a95'),.35)
    # Beside the Mauritshuis a canal leads out of the city and through the meadows.
    schenk = [(-11.7,15.5),(-12.3,27.),(-12.7,40.),(-13.2,56.),(-14.2,75.),(-16.2,98.),(-20.,126.)]
    stad.river(schenk[:4],1.9,drop=.3)
    stad.spark = lambda x,d,height=1.: bd._apart(schenk,x,d)[0]<.8 or bd.City.spark(stad,x,d,height)
    stad.put(bd.bridge(3.6,.75,'stone',spans=1,width=1.5),-11.8,17.6,.06,name='Brug over de Schenk',sink=.25,haze=0.)
    stad.put(bd.bridge(6.,1.3,'beam',spans=3,width=.9),-12.9,47.,.12,name='Spoorbrug',sink=.1,clear=0.)
    stad.avenue([(13.5,16.),(15.,30.),(18.5,46.),(21.,62.)],1.5)

    def rand(x):
        return 51.+3.2*sin(.13*x+1.)+2.1*sin(.37*x)

    def stadsrand(x,d):
        u,v = local(x,d)
        return v>(9.6 if u>8. else 15.8 if u>-14.8 else 5.6) and d<rand(x)

    def wijken(x,d):
        if x<-17. and d>22.:
            return 'copse' if d>27. or x<-26. else 'field'
        if d>rand(x)-9.:
            return r.choice(('villas','villas','park','quarter','quarter'))
        return r.choice(('old','quarter','quarter','quarter','old','park'))
    stad.fill(kinds=wijken,where=stadsrand,apron=.5,walls=('b4694c','c98362','a85d45','d8b08a','ece4d6','c2785a','93513f'),
              roofs=('a5523c','8c4335','56566a','b5644a','6a5a5c','4b4d60'),trees=('49683a','688444','3a5936','7f9550'),
              old=('gable','gabled','gable'),roof=('gable','gable','flat','hip'),floors=(3,3,4),rise=.5,
              crops=('8aa757','7c9b4e'),leafy=1.1,lit=.34,lamps=6,paving='a2918a')
    stad.stats()
    # Long meadows between ditches full of sky, glasshouses, farms under their own trees.
    # The canal runs on between two dikes, a little above the land.
    vaart = bd._walk([(-12.9,46.6),*schenk[3:]],1.)
    gras,water = bd._matter('7f9c4e',polder.haze,polder.sky),bd._wet(polder.haze,polder.sky)
    for low,high,rise,m in ((-1.9,-1.1,.1,gras),(1.1,1.9,.1,gras),(-1.15,1.15,.07,water)):
        polder._strip(vaart,low,high,rise,m)
    for x,d,u,v in vaart[::2]:
        polder.reserve(x,d,2.4,3.6,atan2(v,u))
    polder.tree = lambda x,d,r,z=None: bd._apart(schenk,x,d)[0]>1.5+r and bd.City.tree(polder,x,d,r,z)
    for u,d,n,l,a,licht in ((-19.4,72.,10,8.,.18,False),(-15.6,80.,11,8.,.18,True),(-12.4,72.,6,7.,.1,False),(-10.4,88.,6,8.,.1,True),
                            (-.4,92.,9,8.,-.1,True),(5.9,80.,8,7.,-.12,True),(9.6,75.,9,7.,-.12,False),(10.8,98.,11,9.,-.12,True),
                            (14.6,82.,11,8.,-.2,True),(18.3,70.,9,7.,-.2,False),(20.4,92.,12,9.,-.2,True)):
        kassen(u/polder.lens.scale(d,grond(d)),d,n,l,a,licht)
    polder.put(bd.windmill(3.4),-.1,56.5,.3,name='Molen De Vlieger',haze=.06)
    polder.put(bd.windmill(3.),18.4,58.5,-.3,name='Poldermolen',haze=.08)
    polder.fill(kinds=lambda x,d: r.choices(('field','copse','villas','village'),(.85,.06,.06,.03))[0],
                where=lambda x,d: d>rand(x),paving='b4cbd6',glow=0.,lamps=0,leafy=.3,
                crops=('86a83f','76983a','9fb54a','678a34','b3bd58'),walls=('b4694c','e8dfd0','c98362'),
                roofs=('b0573f','7a5248','565a70'),trees=('49683a','5f7c40','3a5936'))
    polder.stats()
    def verte(name,u,b,haze=.45,**look):
        x,d = polder.spot(u,.4042)
        bd.put(b,name,x,d,grond(d)-.1,haze=haze,paint=True,**look)
    k = lens.scale(168.,grond(168.))
    verte('Delft • Nieuwe Kerk',8.85,bd.church(1.8/k,1,wall='sandstone',roof='slate',cap='slate',head='needle',nave=.5),.3,flood=.3,turn=.55)
    oude = bd.church(1.2/k,1,wall='redbrick',roof='slate',cap='slate',head='spire')
    oude.vs = [(x+.07*z,y,z) for x,y,z in oude.vs]
    verte('Delft • Oude Kerk',9.6,oude,.3,flood=.3,turn=.9)
    for u,h,w,kroon in ((7.75,1.3,.17,'mast'),(8.05,.8,.42,'flat'),(7.5,.7,.24,'slope'),(8.38,.6,.2,'flat')):
        verte('Rotterdam',u,bd.skyscraper(h/k,w/k,style='glass',crown=kroon,tone='8d9fb4',podium=False),.5)
    for i in range(9):
        verte('Zoetermeer',-18.6+.52*i+.2*sin(9.*i),bd.skyscraper((.32+.2*r.random())/k,.36/k,.2/k,style='slab',podium=False),.45)
    for u,a in ((-12.6,.2),(-11.7,.9),(-10.7,1.5),(-9.2,.6),(12.6,.1),(13.5,.7),(14.4,1.3)):
        verte('Windpark',u,bd.turbine(1.7/k,angle=a,tone='a9b4bd'),.2)
    bd.hills('Bentwoud',[(-27,.3),(-20,.36),(-13,.26),(-6,.31),(1,.24),(8,.27),(15,.33),(21,.26),(27,.31)],
             d=186.,foot=.3957,haze=.4,woods=('46604a','5d7a56'),seed=5,lights=60)


banks()
torentje()
mauritshuis()
court()
ridderzaal()
fountain()
old_town()
horizon()
island()
inner_gardens()
street_trees()
walks()
light_walk()
