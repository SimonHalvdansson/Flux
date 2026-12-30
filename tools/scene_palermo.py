"""Palermo. The Piano della Cattedrale across a lane of market stalls.

The axis of the church points east along u. The pavement and railings
bordering the Cassaro share that axis. The lane through the foreground
blocks cuts across it to keep the open space of the forecourt in view.

The church lies along the Cassaro, which runs at about 60 degrees, and shows its south portico. So
the camera looks north-west, about 310 degrees, with the evening sun on the left. The sights keep
their order as seen from the camera. They are drawn closer together, since they really stand from 65
degrees left (Monreale) to 60 degrees right (the harbour) of the church.
"""
from math import hypot, radians
from random import Random
from civic import arch, frieze, lathe, polygon, rings, strollers
from city_districts import District
from city_kit import city_pantiles
from hillside import aim_camera, foliage, key, moments

pitch = 9.269
sight = radians(pitch)
distance = focus*1.263
aim_camera(xyz(0,-distance*cos(sight),4.017+distance*sin(sight)),pitch,480)
import backdrop as bd

axis = radians(-20.941)
piano = .134
center = 3.403
porch = -2.033
crossing = 2.382


def rotate(x,y,a,u,v):
    return x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)


def cassaro(u,v):
    return rotate(.137,.137,axis,u,v)


def place(b,label,x=0.,y=0.,z=0.,a=0.):
    return b.draw(label,*cassaro(x,y),z,axis+a)


def duomo(b,label,x=0.,y=0.,a=0.):
    return place(b,'Cattedrale • '+label,x,y,piano,a)


def wash(name,p,q,power,size,colour='ffc173'):
    def world(u,v,z):
        return xyz(*cassaro(u,v),z)
    ob = lamp(name,world(*p),power,size,colour,world(*q))
    for frame,phase in moments:
        dim = dict(dawn=.412,day=.012,evening=.216,dusk=.852,night=1.)
        key(ob.data,'energy',power*dim[phase],frame)


def panel(b,verts,m):
    b.add(verts,[tuple(range(len(verts)))],m)


def pane(b,x,y,z,w,h,m):
    panel(b,[(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],m)


tufo = 'Calcarenite'
honey = 'Sunlit blocks'
amber = 'Golden moulding'
ivory = 'Carved marble'
shadow = 'Hewn stone'
lava = 'Tarsia lavica'
soot = 'Soot'
bronze = 'Cast bronze'
verdigris = 'Weathered bronze'
slate = 'Dome scales'
seam = 'Dome rib'
gold = 'Gilt finial'
dawn = 'Morning light'
city_bond(surface(tufo,'dbac74',.73,texture=('a06c45',(9,8,13),.009)),True)
city_bond(surface(honey,'efc384',.74,texture=('bc8257',(8,11,12),.009)),True)
surface(amber,'e1a964',.68,texture=('a96d41',(14,9,12),.007))
surface(ivory,'fff3d6',.63,texture=('d4bc94',(8,9,7),.005))
surface(shadow,'a07453',.74,texture=('66402d',(10,14,7),.008))
surface(lava,'63483a',.79,texture=('332620',(8,8,15),.008))
surface(soot,'231c21',.72)
surface(bronze,'8b6445',.39,.48,('52392d',(16,14,3),.004))
surface(verdigris,'689687',.41,.43,('30403e',(8,9,4),.004))
surface(slate,'68838a',.37,.41,('2c4758',(12,8,11),.007))
surface(seam,'b5bfa9',.34,.33,('667e82',(9,14,5),.005))
surface(gold,'f4be4b',.29,.64,glow=.307)
surface(dawn,'f39949',.26,.24,('813e18',(11,11,3),.001),1.059)


def pointed(w,rise,n):
    off = (rise*rise-w*w*.25)/w
    r = off+w*.5
    a = atan2(rise,off)
    pts = [(r*cos(i*a/n)-off,r*sin(i*a/n)) for i in range(n+1)]
    return pts+[(-u,v) for u,v in pts[-2::-1]]


def lancet(b,x,y,z,w,h,m,n=4):
    """Inlaid pointed opening. z measures the spring line, h the rectangle."""
    panel(b,[(x-w*.5,y,z-h),(x+w*.5,y,z-h)]+
          [(x+u,y,z+v) for u,v in pointed(w,.727*w,n)],m)


def ogive(b,x,y,z,w,rise,band,d,m,n=5):
    rows = []
    for (u,v),(p,q) in zip(pointed(w,rise,n),pointed(w+2*band,rise+1.217*band,n)):
        rows.append([(x+u,y,z+v),(x+p,y,z+q),(x+p,y+d,z+q),(x+u,y+d,z+v)])
    rings(b,rows,m)


def merlons(b,x,y,z,w,n,m,h=.225):
    for i in range(n):
        u = x+((i+.5)/n-.5)*w
        s = .291*w/n
        polygon(b,[(u-s,z),(u+s,z),(u+s,z+.63*h),(u,z+h),(u-s,z+.63*h)],y,.112,m)


def finial(b,x,y,z,h):
    r = .117*h
    lathe(b,x,y,[(z,r*.68),(z+h*.069,r),(z+h*.177,r*.886),(z+h*.22,r*.258),
                 (z+h,r*.225)],gold,8)
    b.tube((x-h*.255,y,z+h*.711),(x+h*.255,y,z+h*.711),.027*h,gold,n=6)


def medallion(b,x,y,z,r,m,core,n=6):
    b.tube((x,y+.016,z),(x,y-.023,z),r,m,n=n*2)
    for i in range(n):
        a = 2*pi*i/n+pi/2
        u,v = x+r*.534*cos(a), z+r*.534*sin(a)
        b.tube((u,y-.017,v),(u,y-.031,v),r*.313,core,n=6)
    b.tube((x,y-.02,z),(x,y-.048,z),r*.203,m,n=8)


def surround(b,x,y,z,w,h,m,window,*,double=False):
    t = z+h-w*.714
    trim = .079*w
    lancet(b,x,y,t,w,t-z,lava)
    ogive(b,x,y-.062,t,w,.719*w,trim,.078,m)
    b.block(x,y-.037,z,w+trim*3,.104,w*.092,m)
    for s in (-1,1):
        b.block(x+s*(w+trim)/2,y-.028,(t+z)*.5,trim,.079,t-z,m)
    for i in range(2 if double else 1):
        u = x+(i-.5)*w*.45 if double else x
        k = w*(.359 if double else .757)
        lancet(b,u,y-.017,t,k,t-z-.066*w,window)
        if double:
            ogive(b,u,y-.046,t,k,k*.722,.037*w,.052,m,3)
    if double:
        b.vertical(x,y-.036,z,t+.076*w,w*.04,m,n=5)
        medallion(b,x,y-.043,t+.374*w,w*.128,m,lava,4)
    else:
        b.block(x,y-.029,t-(t-z)*.475,w*.825,.03,.047*w,bronze)


def dome():
    """The large cupola has a polygonal drum, paired ribs and a glazed lantern."""
    x,y = crossing,center
    b = city_parts()
    b.block(x,y,4.66,3.748,3.925,.388,honey)
    lathe(b,x,y,[(4.684,2.187),(4.96,2.187),(5.244,1.924),(5.352,1.926)],tufo,12,pi/12)
    lathe(b,x,y,[(5.147,2.021),(5.228,2.04),(5.374,2.101),(5.433,2.101)],honey,12,pi/12)
    lathe(b,x,y,[(5.421,1.829),(6.822,1.829)],tufo,12,pi/12)
    lathe(b,x,y,[(6.714,1.961),(6.772,1.957),(6.924,2.044),
                 (6.99,2.044),(7.092,1.862)],honey,12,pi/12)
    lathe(b,x,y,[(6.899,2.046),(6.936,2.046)],ivory,12,pi/12)
    for i in range(12):
        a = i*pi/6
        u,v = rotate(x,y,a,0,-1.78)
        p = city_parts()
        pane(p,0,0,5.523,.436,.914,soot)
        pane(p,0,-.018,5.561,.352,.833,(dawn,'cool','smoke','curtain')[i%4])
        for s in (-1,1):
            p.block(.238*s,-.037,6.,.056,.087,.958,honey)
            p.block(0,-.07,5.514 if s<0 else 6.463,.638,.154,.086,honey)
            p.vertical(.363*s,-.031,5.422,6.703,.066,honey,n=7)
            for z in (5.514,6.644):
                p.block(.362*s,-.061,z,.142,.146,.121,ivory)
        polygon(p,[(-.336,6.49),(.336,6.49),(0,6.667)],-.148,.179,honey)
        pane(p,0,-.025,5.567,.027,.845,bronze)
        duomo(p,'Tamburo',u,v,a)
    def shell(a,t,r=1.804,lift=0.):
        return x+r*cos(t)*cos(a),y+r*cos(t)*sin(a),7.036+2.081*sin(t)+lift
    lathe(b,x,y,[(7.036+2.081*sin(i*.134),1.804*cos(i*.134)) for i in range(11)],
          slate,48)
    for i in range(12):
        a = (i+.5)*pi/6
        for s in (-1,1):
            points = [shell(a+s*.024,.134*j,1.823,.018) for j in range(11)]
            for start,end in zip(points,points[1:]):
                b.tube(start,end,.033,seam,n=5)
    lathe(b,x,y,[(9.028,.476),(9.092,.482),(9.158,.417)],honey)
    b.vertical(x,y,9.149,9.612,.302,dawn,n=8)
    for i in range(8):
        a = (i+.5)*pi/4
        b.vertical(x+.363*cos(a),y+.363*sin(a),9.146,9.641,.063,honey,n=6)
    lathe(b,x,y,[(9.579,.396),(9.671,.482),(9.718,.457)],ivory)
    lathe(b,x,y,[(9.708,.413),(9.833,.284),(9.973,.106)],slate)
    finial(b,x,y,9.937,.478)
    b.vertical(x,y,10.028,10.391,.021,bronze,n=7)
    b.tube((x-.113,y,10.277),(x+.113,y,10.277),.021,bronze,n=7)
    duomo(b,'Cupola del Fuga')
    wash('Lanterna',(x+.48,y-3.536,6.418),(x,y,7.717),147,2.742)
    wash('Tamburo',(x+2.833,y+1.664,5.621),(x,y,6.916),103,1.736,'ffc895')


def cupolino(b,x,y,z,r):
    """A run of small roof lights over each side aisle."""
    lathe(b,x,y,[(z,r),(z+.211,r),(z+.419,.739*r),(z+.556,.318*r)],slate,12)
    lathe(b,x,y,[(z+.528,.333*r),(z+.561,.298*r),(z+.676,.298*r)],honey,8)
    b.vertical(x,y,z+.662,z+.789,.36*r,verdigris,.074*r,n=8)


def nave():
    b = city_parts()
    y = center
    b.block(0,y,1.46,16.028,y*2,2.938,tufo)
    b.block(0,y,.206,16.181,y*2+.088,.415,shadow)
    b.block(0,y,.441,16.126,y*2+.141,.097,honey)
    frieze(b,0,y,[(2.782,16.127,6.899),(2.922,16.271,7.067),
                  (3.018,16.266,7.067)],honey)
    merlons(b,0,-.081,3.016,15.336,53,honey)
    b.block(-1.318,y,3.683,12.892,3.49,1.448,tufo)
    b.block(-1.318,y,4.399,13.101,3.656,.183,honey)
    b.block(-1.318,y,4.521,13.001,3.578,.092,shadow)
    frieze(b,-1.318,y,[(4.552,13.28,3.732),(4.96,12.688,.082)],'tile')
    merlons(b,-3.636,1.547,4.478,8.101,27,honey,.251)
    for i in range(8):
        x = -7.114+i*1.011
        cupolino(b,x,.819,3.009,.42)
        cupolino(b,x,2*y-.819,3.009,.42)
        surround(b,x,1.635,3.514,.394,.822,amber,('cool',dawn,'smoke')[i%3])
        ogive(b,x,1.581,3.786,.858,.62,.051,.089,honey,4)
        if -4.526<x<.542:
            continue
        surround(b,x,-.013,.693,.563,1.782,honey,'smoke',double=True)
        b.block(x,-.044,.557,.782,.149,.089,amber)
    for i in range(9):
        x = -7.625+i*1.011
        b.block(x,-.026,1.759,.122,.143,2.628,amber)
        b.block(x,1.613,3.72,.106,.141,1.402,honey)
    b.block(-7.4,y,3.514,1.261,6.088,1.263,tufo)
    b.block(-7.618,y,4.183,.939,6.166,.177,honey)
    b.block(-7.61,y,4.291,.833,5.884,.067,shadow)
    for i in range(2):
        x = 5.351+i*1.524
        b.block(x,y,3.27,1.551,5.134,.559,honey)
        b.block(x,y,3.529,1.618,5.192,.127,honey)
        merlons(b,x,.811,3.586,1.57,6,honey,.179)
        surround(b,x,-.027,.637,.801,1.942,honey,'cool',double=True)
        ogive(b,x,-.06,1.803,1.233,.865,.074,.121,amber,5)
        b.block(x+.761,-.024,1.571,.162,.162,2.388,honey)
    b.block(6.168,y,3.972,3.674,3.794,1.16,tufo)
    b.block(6.168,y,4.587,3.838,3.94,.151,honey)
    merlons(b,6.168,1.441,4.663,3.728,13,honey,.207)
    for i in range(3):
        surround(b,5.112+i*.991,1.489,3.691,.407,.73,honey,'smoke')
    duomo(b,'Navata e cappelle')
    transept()


def transept():
    b = city_parts()
    b.block(0,center,2.373,3.965,7.488,4.776,tufo)
    b.block(0,center,.223,4.092,7.661,.462,shadow)
    b.block(0,center,.463,4.139,7.688,.098,honey)
    b.block(0,center,2.982,4.087,7.664,.168,honey)
    frieze(b,0,center,[(4.612,4.051,7.541),(4.772,4.173,7.733),
                       (4.889,4.173,7.733)],honey)
    merlons(b,0,-.4,4.887,3.994,14,honey,.247)
    for i in (-1,0,1):
        x = i*1.162
        surround(b,x,-.356,.725,.658,1.94,honey,(dawn,'cool','curtain')[i+1],double=True)
        surround(b,x,-.356,3.321,.496,1.026,honey,'smoke')
        ogive(b,x,-.443,3.727,.989,.739,.052,.131,amber)
        b.block(x,-.431,3.224,.772,.194,.106,ivory)
    for i in (-1.5,-.5,.5,1.5):
        x = i*1.162
        b.block(x,-.348,2.544,.161,.223,4.272,amber)
        for z in (.62,2.683,3.19,4.454):
            b.block(x,-.381,z,.253,.273,.102,honey)
    duomo(b,'Transetto',crossing)


def spandrel(b,x,y,z,w,rise,top,t,m,n=6):
    """Solid masonry between the curved opening and the lintel above."""
    outline = pointed(w,rise,n)
    for (u,v),(p,q) in zip(outline,outline[1:]):
        polygon(b,[(x+p,z+q),(x+u,z+v),(x+u,top),(x+p,top)],y,t,m)


def portico():
    b = city_parts()
    b.block(0,-.782,3.126,4.849,1.71,.723,honey)
    for s in (-1,1):
        b.block(s*2.191,-.594,1.524,.405,1.284,3.061,tufo)
        b.block(s*1.633,-.027,1.379,.657,.074,2.793,honey)
        lancet(b,s*1.471,-.087,1.726,.693,1.571,lava)
        ogive(b,s*1.471,-.104,1.726,.703,.504,.095,.127,ivory)
        b.block(s*.923,-.186,1.316,.215,.363,2.655,honey)
    lancet(b,0,-.038,1.817,1.152,1.818,soot)
    lancet(b,0,-.054,1.749,1.018,1.728,'timber')
    for i in range(3):
        ogive(b,0,-.237+.04*i,1.817,1.131+.136*i,.823+.098*i,.067,.222,
              (amber,ivory,honey)[i])
    for s in (-1,1):
        b.vertical(s*.653,-.182,.028,1.837,.089,ivory,n=8)
        b.block(s*.228,-.081,.902,.422,.049,1.793,bronze)
        for j in range(4):
            b.block(s*.228,-.11,.239+j*.428,.349,.027,.362,'timber')
    medallion(b,0,-.106,2.014,.184,ivory,gold)
    y = -1.663
    for i in (-1,0,1):
        x = i*1.424
        rise = 1.092 if i==0 else .939
        width = 1.329
        spring = 1.519
        spandrel(b,x,y,spring,width,rise,2.817,.391,tufo,8)
        for j in range(3):
            w = width-.113+j*.117
            ogive(b,x,y-.036-j*.036,spring,w,rise-.102+j*.076,.069,.256,
                  (ivory,shadow,honey)[j],8)
        points = pointed(width-.074,rise-.063,12)
        for u,v in points[1:-1]:
            b.tube((x+u,y-.088,spring+v),(x+u,y-.128,spring+v),.036,ivory,n=5)
        medallion(b,x,y-.093,spring+rise+.124,.121,ivory,shadow)
    for s in (-1,1):
        for x in (.712,2.12):
            b.vertical(s*x,y+.181,.091,1.424,.087,ivory,n=12)
            lathe(b,s*x,y+.181,[(.013,.179),(.091,.179),(.145,.129),(.184,.114)],honey,8)
            lathe(b,s*x,y+.181,[(1.295,.093),(1.395,.186),(1.463,.207)],ivory,8)
            b.block(s*x,y+.181,1.489,.424,.48,.089,honey)
            b.block(s*x,y+.182,2.162,.137,.393,1.318,tufo)
            medallion(b,s*x,y-.164,2.453,.155,ivory,amber)
            b.vertical(s*x,y-.119,2.566,2.866,.062,honey,n=6)
    b.block(0,y+.049,2.915,4.693,.419,.218,ivory)
    b.block(0,y-.136,3.077,4.563,.155,.149,amber)
    for j in range(19):
        x = (j-9)*.231
        medallion(b,x,y-.191,3.073,.092,honey,shadow,4)
    b.block(0,y-.1,3.197,4.69,.298,.123,ivory)
    b.block(0,-.787,3.419,4.758,1.677,.119,tufo)
    polygon(b,[(-2.369,3.207),(2.369,3.207),(0,4.123)],y-.17,1.882,tufo)
    for s in (-1,1):
        b.tube((0,y-.23,4.159),(s*2.403,y-.23,3.201),.092,ivory,n=8)
        b.tube((0,y-.22,3.978),(s*1.904,y-.22,3.211),.042,honey,n=6)
        for j in range(8):
            u = (j+.5)*.273
            b.vertical(s*u,y-.211,4.144-u*.398,4.357-u*.398,.046,honey,.012,n=6)
            if j<5:
                medallion(b,s*(u+.274),y-.191,3.509-.039*j,.177-.024*j,honey,shadow)
    medallion(b,0,y-.22,3.608,.292,ivory,amber,8)
    finial(b,0,y-.218,4.142,.331)
    duomo(b,'Portico meridionale',porch)
    for s in (-1,1):
        spire(porch+s*2.373,-1.479,.551,3.55,small=True)
    wash('Portico',(porch,-4.103,.343),(porch,-1.467,2.762),124,2.38,'ffdfad')
    wash('Portale',(porch,-.847,2.639),(porch,-.054,.963),21,.787)


def steeple(b,x,y,z,w,h,m):
    frieze(b,x,y,[(z,w*1.097,w*1.097),(z+h*.104,w,w),
                 (z+h*.943,w*.034,w*.034)],m)
    b.vertical(x,y,z+h*.92,z+h,w*.083,gold,.014*w,n=5)


def spire(x,y,w,h,*,small=False,clock=False):
    b = city_parts()
    b.block(0,0,h*.493,w,w,h*.993,tufo)
    for k in (.113,.398,.628,.811,.989):
        frieze(b,0,0,[(h*k-w*.058,w,w),(h*k,w*1.132,w*1.132),
                      (h*k+w*.058,w*1.132,w*1.132)],honey)
    for s in (-1,1):
        for t in (-1,1):
            u,v = s*.426*w,t*.426*w
            b.vertical(u,v,0,h*.982,w*.097,honey,n=6)
            b.vertical(u,v,h*.982,h+w*.23,w*.119,honey,n=6)
            steeple(b,u,v,h+w*.21,w*.238,w*.386,honey)
    steeple(b,0,0,h,.836*w,.828*w,amber)
    duomo(b,'Guglie',x,y)
    for a in (0,pi/2,-pi/2) if small or x<0 else (0,pi/2):
        p = city_parts()
        for i,(level,bottom) in enumerate(((.397,.146),(.627,.423),(.81,.654),(.982,.838))):
            if i==1 and clock and a==0:
                z = .516*h
                for r,d,m in ((.432,.079,amber),(.379,.096,lava),(.339,.113,ivory)):
                    p.tube((0,0,z),(0,-d,z),r*w,m,n=24)
                for j in range(12):
                    t = j*pi/6
                    p.tube((.235*w*cos(t),-.12,z+.235*w*sin(t)),
                           (.306*w*cos(t),-.12,z+.306*w*sin(t)),.02,lava,n=5)
                for t,k in ((.613,.293),(2.556,.216)):
                    p.tube((0,-.137,z),(k*w*cos(t),-.137,z+k*w*sin(t)),.023,lava,n=5)
                continue
            split = i>=2 and not small
            for j in range(1+int(split)):
                u = (j-.5)*.324*w if split else 0
                t = h*bottom
                k = w*(.221 if split else .39)
                top = h*level-k*.861-.064*w
                lancet(p,u,0,top,k,top-t,soot if i>=2 else shadow)
                ogive(p,u,-.048,top,k,.727*k,w*.04,.068,honey,4)
                for s in (-1,1):
                    p.block(u+s*k*.559,-.028,(top+t)*.5,w*.043,.081,top-t,honey)
            if not small:
                polygon(p,[(-w*.383,h*level-w*.036),(w*.383,h*level-w*.036),
                           (0,h*level+w*.249)],-.119,.168,honey)
                medallion(p,0,-.141,h*level+.073*w,.086*w,honey,shadow,4)
        duomo(p,'Campanine',*rotate(x,y,a,0,-w*.5-.012),a)


def campanile():
    """Across the street, two pointed bridges carry the elevated passage."""
    x = -10.922
    b = city_parts()
    y = center
    b.block(x,y,2.224,1.584,3.816,4.484,tufo)
    b.block(x,y,.296,1.739,3.945,.583,shadow)
    for z in (1.217,3.431,4.467):
        b.block(x,y,z,1.75,3.917,.139,honey)
    for i in (-1,0,1):
        u = y+i*1.141
        b.block(x,u,4.973,1.433,1.278,1.008,honey)
        k = city_parts()
        surround(k,0,-.018,2.309,.546,1.03,honey,dawn if i<0 else 'cool',double=True)
        surround(k,0,-.018,3.592,.432,.583,honey,shadow)
        duomo(k,'Bifore',x+.792,u,pi/2)
    surround(b,x,1.477,.764,.285,.774,amber,'smoke')
    surround(b,x,1.483,2.376,.591,.874,honey,dawn,double=True)
    b.block(x,y,5.483,1.678,3.889,.19,amber)
    duomo(b,'Bastione')
    for i in (-1,1):
        spire(x,center+i*1.314,1.051,5.937)
        for s in (-1,1):
            spire(x+s*.502,center+i*.714,.439,6.457,small=True)
        c = city_parts()
        spandrel(c,-9.148,0,2.857,2.229,1.288,4.469,.311,tufo)
        ogive(c,-9.148,-.094,2.857,2.17,1.251,.119,.417,honey)
        c.block(-9.148,.146,4.477,2.233,.483,.108,amber)
        merlons(c,-9.148,-.026,4.521,2.296,9,honey,.197)
        duomo(c,'Archi',0,center+i*.751)
    spire(x,center,1.159,7.57)
    wash('Campanile',(x+.586,center-5.35,5.429),(x,center,6.412),183,2.746)


def apses():
    b = city_parts()
    for i in (-1,0,1):
        x = 7.851
        y = center+i*1.871
        r = 1.36 if i==0 else .716
        z = 4.262 if i==0 else 3.431
        b.vertical(x,y,.014,z,r,tufo,n=28)
        for t,m in ((.59,honey),(.68,lava),(z-1.59,honey),(z-.217,lava),(z-.101,honey)):
            b.vertical(x,y,t-.059,t+.059,r+.074,m,n=28)
        for j in range(7):
            a = pi*(j+.5)/7
            k = city_parts()
            q = r*.429
            lancet(k,0,-.018,z-.476-.614*q,.68*q,.914,shadow)
            ogive(k,0,-.053,z-.437-1.279*q,q*1.71,q*1.331,.049,.096,lava)
            k.vertical(-q*.487,-.047,z-1.616,z-.437-1.278*q,.049,honey,n=5)
            duomo(k,'Tarsie',*rotate(x,y,a,0,-r),a)
    duomo(b,'Absidi')


def cattedrale():
    group('08  •  Piano della Cattedrale')
    b = city_parts()
    b.block(-1.014,center,-piano*.54,21.53,7.916,piano*1.146,ivory)
    b.block(porch,-1.074,-piano*.548,6.106,2.141,piano*1.16,ivory)
    b.block(porch,-2.204,-piano*.76,6.257,.309,piano*.634,honey)
    duomo(b,'Gradini')
    nave()
    dome()
    apses()
    for i in (-1,1):
        for j in (-1,1):
            spire(i*8.033,center+j*3.046,1.106,5.683,clock=i==1 and j==-1)
        wash('Torri',(i*8.61,-3.828,.659),(i*8.03,0.,3.85),132,1.77)
    wash('Absidi',(10.412,-.637,1.691),(8.668,2.382,3.127),68,1.937,'ffd39a')
    wash('Campanine',(-5.13,-1.001,5.647),(-7.719,3.151,5.429),79,2.468)
    campanile()
    portico()
    wash('Facciata',(1.356,-5.618,1.147),(2.039,-.3,2.841),286,3.239)


def border(u):
    """How far the squares and the first rows of houses reach. The far city starts behind them."""
    line = ((-999.,-.45),(-15.4,-.45),(-15.,7.9),(14.,7.9),(14.4,-.45),(999.,-.45))
    for (a,p),(b,q) in zip(line,line[1:]):
        if u<=b:
            return p+(q-p)*(u-a)/(b-a)


def pavement():
    group('09  •  Cassaro')
    stone = 'Basole'
    surface(stone,'d7bfaf',.69,texture=('8f827a',(4,3,3),.012))
    def ground(i,j):
        u = -56.+1.4*i
        return xyz(*cassaro(u,border(u)+2.4-130.*(1.-j/40.)**1.6),0.)      # reaches under the first streets of the far city
    grid_mesh('Road bed',80,40,ground,stone)


walls = ('d1925c','ebcca7','ffebc9','dd956f','daba86','e6ac7c','f3c798','d9c39a','d0b59a',
         'bf9162','e5b984','eda96b','fbda9d','b98261','d8aa7e','edd7af','ffdc93','c5c49d')
tetti = tuple(city_pantiles('Coppi '+tone,tone,shade) for tone,shade in (
    ('b4683f','7d4229'), ('c58150','8d5633'), ('a9653f','713f28'), ('d39a63','a06c40'), ('9f6243','6d3e2a'),
    ('bf8448','875a30'), ('bb6b45','82452c'), ('ad5c3b','763a26'), ('cf8a4e','966037')))
for tone in walls:
    surface('Intonaco '+tone,tone,.83,texture=(''.join('%02x'%round(.8*int(tone[i:i+2],16)) for i in (0,2,4)),(1.3,1.3,.5),.012))
walls = tuple('Intonaco '+tone for tone in walls)
vicinato = District('Cassaro',761,.076,clear=(-62.,6.))


def districts():
    """Three rows of houses on either side of the square."""
    group('11  •  Centro storico')
    r = Random(738)
    for j in range(3):
        y = -8.236+3.114*j
        u = -54+r.uniform(.07,1.703)
        while u<61:
            w = r.uniform(1.842,3.989)
            a = axis+r.uniform(-.092,.082)
            line = y+r.uniform(-.074,.086)
            m = u+w*.5
            dep = r.uniform(1.673,2.432)
            u += w+r.uniform(.273,.543)+(r.uniform(.786,1.479) if r.random()<.15 else 0)
            x,d = cassaro(m,line)
            if abs(x)>34.6+.165*d or -14.8-w*.5<m<13.684+w*.5:
                continue
            floors = r.randint(3,6)
            h = floors*r.uniform(.494,.673)
            flat = r.random()<.187
            roof = 'linen' if flat else r.choice(tetti)
            style = 'flat' if flat else r.choice(('hip','hip','gable'))
            vicinato.house(x,d,-.054,w,dep,h,floors,r.choice(walls),roof,a,
                           style=style,rise=r.uniform(.242,.543),bays=max(2,round(w*1.493)),
                           chimneys=int(r.random()<.437),trim=r.choice(('cream','linen','stone')))


tones = {
    'palm': ('1f3926','33542b','527334','81963e','c2bb53'),
    'fan': ('283822','4a5525','7c812e','b09f39','d6bb58'),
    'citrus': ('1f3928','345726','63832b','99a532','c8c44f'),
    'myrtle': ('1b3121','273c29','345936','627b35','94a14a'),
    'olive': ('353d30','525c3b','767d50','9aa566','c3c285'),
    'violet': ('7b0a39','b91657','e8166f','ff4891','ff9aaf'),
    'bracts': ('7a0f42','ab156d','d1218b','ec4cab','ffa5d2'),
    'oleander': ('903940','d04446','ed6553','ff9b7a','ffd9b3'),
    'blossom': ('77442f','b5825c','dcb987','f9ebc8','fff9eb')}
for palette in tones.values():
    for c in palette:
        foliage('Giardino '+c,c)
surface('Phoenix bark','a97742',.77,texture=('57322a',(13,13,11),.013))
surface('Citrus stem','94683f',.76,texture=('473321',(8,8,1.1),.014))
surface('Arancia','ff8c13',.53,texture=('ec500c',(11,11,9),.012),glow=.117)
surface('Limone','ffca0c',.53,texture=('e59b03',(11,11,9),.011),glow=.134)


def leaf(plant,k):
    return 'Giardino '+tones[plant][k]


def canopy(b,name,u,v,z):
    ob = place(b,'Linden canopy • '+name,u,v,z)
    ob['breeze'] = .326


def palm(u,v,h,z=.064,*,close=False):
    """Flat spreading date palms. A broad shaft and drooping older pinnae."""
    r = Random(round(u*811+v*71+h*157))
    trunk,crown = city_parts(),city_parts()
    tilt = Vector((r.uniform(-.073,.081),r.uniform(-.081,.086),0))*h
    def stem(t):
        return tilt*(t*(2.11-1.11*t))+up*h*t
    rows = []
    for t,w in ((-.034,.052),(.093,.04),(.486,.027),(.853,.034),(.948,.053),(1.,.037)):
        rows.append([stem(t)+h*w*Vector((cos(i*pi/5),sin(i*pi/5),0)) for i in range(10)])
    rings(trunk,rows,'Phoenix bark')
    for j in range(16 if close else 8):
        t = .107+j*(.048 if close else .096)
        trunk.tube(stem(t),stem(t+.023),h*.038,shadow,h*.031,7)
    place(trunk,'Palma • fusto',u,v,z)
    count = 29 if close else 17
    for j in range(count):
        a = j*2.399+r.uniform(-.187,.143)
        e = Vector((cos(a),sin(a),0))
        side = Vector((-sin(a),cos(a),0))
        t = j/count
        span = h*(.386+.068*sin(pi*t)-.228*t**4)*r.uniform(.817,1.069)
        lift = h*(.468+.161*t+r.uniform(-.103,.118))
        bend = h*(.764-.594*t**1.466)
        twist = h*r.uniform(-.091,.094)
        def spine(q):
            return stem(.968)+e*q*span+up*q*(lift-bend*q)+side*twist*q*q
        plant = 'palm' if r.random()>.291 else 'fan'
        tone = r.choice((0,1,1,2,2,3) if t<.71 else (1,2,2,3))
        n = 22 if close else 11
        for k in range(n):
            q = (k+.5)/n
            a,b = spine(k/n),spine((k+1)/n)
            w = h*(.012-.007*q)*side
            panel(crown,[a-w,b-w*.831,b+w*.831,a+w],leaf(plant,min(tone+1,4)))
            if k==0:
                continue
            for sign in (-1,1):
                delta = h*r.uniform(.071,.116)*sin(q*pi)**.51
                p = spine(q)
                out = e*(.476+.249*q)+side*sign*.696
                drop = up*r.uniform(.213,.643)
                tip = b+delta*(out-drop)
                mid = p+delta*(out*.57-drop*.217)
                rib = (b-a)*r.uniform(.472,.683)
                index = tone if r.random()<.657 else max(0,tone-sign)
                panel(crown,[a,mid+rib,tip,mid-rib],leaf(plant,index))
    canopy(crown,'Palme',u,v,z)


def bunch(b,p,w,h,plant,r,n,k=7,wide=1.):
    layers = []
    shells = ((-.72,.38),(-.254,.773),(.31,.737),(.747,.296)) if k>5 else ((-.66,.42),(.03,.85),(.7,.34))
    for j,(z,radius) in enumerate(shells):
        layer = []
        for i in range(k):
            a = (i+.349*j)*2*pi/k
            d = radius*w*r.uniform(.831,1.106)
            layer.append(p+Vector((d*cos(a),d*sin(a),h*(z+.076*cos(3*a)))))
        layers.append(layer)
    rings(b,layers,leaf(plant,r.choice((0,1,1,2))))
    for i in range(n):
        a = i*2.399+r.uniform(-.246,.291)
        t = r.uniform(-.883,1.)
        d = w*sqrt(1-t*t)
        reach = Vector((d*cos(a),d*sin(a),h*t))*r.uniform(.883,1.112)
        width = wide*w*r.uniform(.131,.273)*Vector((-sin(a),cos(a),r.uniform(-.44,.364)))
        center = p+reach*.733+up*h*.151
        tone = r.choice((1,1,2,3)) if t<0 else r.choice((1,2,2,3,3,4))
        panel(b,[p+.44*reach,center-width,p+reach,center+width],leaf(plant,tone))


def citrus(u,v,h,z=.056,*,fruit='Arancia',far=False):
    r = Random(round(u*1886+v*1187))
    b,c = city_parts(),city_parts()
    p = Vector((.034*h,-.011*h,h*.383))
    b.tube((0,0,-.063),p,h*.039,'Citrus stem',.021*h,n=7)
    for i in range(7):
        a = 2.399*i
        q = (.254 if i<4 else .156 if i<6 else .037)*h
        tip = Vector((q*cos(a),q*sin(a),(.494+.047*i)*h))
        b.tube(p,tip,.016*h,'Citrus stem',.008*h,n=6)
        radius = h*r.uniform(.193,.249)
        plant = 'citrus' if fruit else r.choice(('olive','myrtle'))
        bunch(c,tip,radius,radius*.984,plant,r,28 if far else 124)
        if fruit:
            for j in range(r.randint(3,6)):
                t = r.uniform(0,pi*2)
                pos = tip+radius*Vector((cos(t),sin(t),r.uniform(-.243,.19)))
                size = r.uniform(.023,.038)*h
                c.vertical(pos.x,pos.y,pos.z-size,pos.z+size,size,fruit,size*.673,n=6)
    place(b,'Agrumi • tronco',u,v,z)
    canopy(c,'Agrumi',u,v,z)


def blossom(u,v,z,h,flower,density=4):
    r = Random(round(u*983+v*239+z*421))
    b = city_parts()
    for i in range(density):
        a = i*2.399
        delta = (.53 if i<4 else .161)*h
        p = Vector((delta*cos(a),delta*sin(a),(.236+.049*i)*h))
        reach = r.uniform(.336,.473)*h
        bunch(b,p,reach,h*.381,'myrtle',r,15,5,1.2)
        for sign in (-1,1):
            t = a+sign*.748
            q = p+Vector((reach*cos(t)*.631,reach*sin(t)*.631,h*r.uniform(.071,.367)))
            radius = r.uniform(.136,.272)*h
            bunch(b,q,radius,radius*.706,flower,r,12,5,1.25)
    canopy(b,'Bougainvillea',u,v,z)


billiemi = 'Billiemi'
hedge = 'Low myrtle'
grass = 'Garden lawn'
surface(billiemi,'f2e5cc',.74,texture=('a89c8d',(8,8,9),.012))
surface(hedge,'7d8e39',.78,texture=('374821',(18,17,22),.017))
surface(grass,'959d48',.77,texture=('5c7135',(13,14,17),.011))


def statue(u,v,index,*,large=False):
    b = city_parts()
    if large:
        for i in range(3):
            w = 1.332-.192*i
            b.block(0,0,.053+i*.083,w,w,.087,billiemi)
        frieze(b,0,0,[(.236,.804,.804),(.369,.814,.814),(.477,.55,.55),
                      (.828,.476,.476),(.896,.637,.637),(.986,.614,.614)],ivory)
        lathe(b,0,0,[(.967,.338),(1.03,.272),(1.23,.171),(1.297,.213)],honey,8)
        z,h = 1.276,.762
    else:
        frieze(b,0,0,[(.013,.424,.424),(.082,.442,.442),(.178,.298,.298),
                      (.531,.298,.298),(.582,.37,.37),(.641,.361,.361)],billiemi)
        z,h = .636,.466
    b.vertical(0,0,z,z+h*.067,h*.253,ivory,n=8)
    def point(x,y,t):
        return (h*x,h*y,z+h*t)
    b.tube(point(0,0,.064),point(-.036,.044,.493),.183*h,ivory,.092*h,n=8)
    b.tube(point(-.037,.044,.475),point(0,0,.738),.102*h,ivory,.143*h,n=7)
    b.tube(point(0,0,.721),point(.029,-.036,.894),.119*h,ivory,.071*h,n=7)
    b.tube(point(.023,-.036,.843),point(.033,-.037,.994),.117*h,ivory,.067*h,n=7)
    for s in (-1,1):
        elbow = point(.184*s,-.067,.596)
        hand = point(s*.311,-.217,.634+.203*s if index%2 else .574-.114*s)
        b.tube(point(s*.078,0,.726),elbow,h*.081,ivory,.096*h,n=6)
        b.tube(elbow,hand,h*.068,ivory,.041*h,n=6)
    if large:
        b.tube(point(.211,-.191,.683),point(.498,-.211,1.177),.018*h,bronze,n=5)
        b.tube(point(.28,-.211,1.101),point(.491,-.211,.967),.017*h,bronze,n=5)
    place(b,'Santa Rosalia' if large else 'Santi',u,v,0,pi/4-.41*index)


def railing(a,b,n):
    x,y = a
    dx,dy = b[0]-x,b[1]-y
    angle = atan2(dy,dx)
    length = hypot(dx,dy)
    p = city_parts()
    for j in range(n+1):
        statue(x+dx*j/n,y+dy*j/n,j)
    p.block(length*.5,0,.094,length,.212,.169,billiemi)
    p.block(length*.5,0,.417,length,.181,.067,ivory)
    count = round(length/.163)
    for i in range(count):
        u = (i+.5)*length/count
        p.vertical(u,0,.164,.388,.052,ivory,.028,n=5)
    place(p,'Balaustra',x,y,0,angle)


def knot(u,v,w,d,trees,flowers):
    b = city_parts()
    def loop(a,t=0.):
        points = []
        for j in range(4):
            x,y = ((1,1),(-1,1),(-1,-1),(1,-1))[j]
            for i in range(5):
                theta = pi*.5*(j+i/4)
                points.append((x*(w*.5-.477)+(.477+t)*cos(theta),
                               y*(d*.5-.477)+(.477+t)*sin(theta),a))
        return points
    rings(b,[loop(-.041,.061),loop(.067,.061)],billiemi)
    rings(b,[loop(.064),loop(.098)],grass)
    rims = [loop(.089,-.027),loop(.212,-.033),loop(.246,-.154),loop(.089,-.211)]
    for first,second in zip(rims,rims[1:]):
        for i in range(len(first)):
            j = (i+1)%len(first)
            panel(b,[first[i],first[j],second[j],second[i]],hedge)
    place(b,'Aiuole',u,v)
    for a,b,h,plant in trees:
        if plant=='palm':
            palm(u+a,v+b,h,.087,close=True)
        else:
            citrus(u+a,v+b,h,.089,fruit=plant)
    for i,(a,b,h) in enumerate(flowers):
        blossom(u+a,v+b,.091,h,('violet','blossom','oleander','bracts')[i%4],6)


def garden():
    group('12  •  Piano e giardino')
    railing((-11.891,-10.613),(-7.014,-10.613),2)
    railing((-5.956,-10.613),(-3.489,-10.613),1)
    railing((.179,-10.613),(6.738,-10.613),3)
    railing((7.863,-10.613),(10.946,-10.613),1)
    railing((-11.891,-8.953),(-11.891,-1.751),3)
    railing((10.946,-9.043),(10.946,-1.697),3)
    statue(2.478,-6.328,1,large=True)
    knot(-7.471,-4.897,6.677,2.849,
         ((-1.874,.026,3.447,'palm'),(.397,.338,1.48,'Arancia'),(2.284,.026,1.313,'Limone')),
         ((1.441,-.598,.774),(-1.148,-.654,.491),(-2.464,-.301,.526)))
    knot(-7.591,-8.132,6.52,2.193,
         ((-2.47,-.087,1.526,'Arancia'),(-.158,.013,1.636,None),(2.162,.034,2.089,'palm')),
         ((2.273,-.071,.663),(-1.52,.097,.677),(.89,-.04,.635)))
    knot(6.624,-4.123,7.075,2.137,
         ((2.682,.133,1.639,None),(.496,.01,1.389,'Limone'),(-1.497,-.042,1.431,'Arancia')),
         ((-2.724,-.061,.535),(-.199,-.334,.533),(1.87,-.146,.488)))
    knot(6.749,-7.673,6.821,3.12,
         ((-1.991,-.388,2.236,'palm'),(-.443,.371,1.438,'Arancia'),
          (1.235,-.279,1.884,None),(2.701,.368,2.516,'palm')),
         ((-.512,-.673,.681),(-1.859,.576,.632),(2.438,-.741,.482)))
    wash('Piano',(-8.12,-6.413,.367),(-9.36,-4.924,2.715),63,1.1,'ffd882')
    palm(11.786,-2.817,3.989,.016,close=True)
    wash('Palme',(10.435,-5.241,.438),(11.786,-2.817,3.297),78,1.03,'ffca67')
    wash('Rosalia',(2.196,-7.339,.242),(2.478,-6.328,1.161),14,.473,'ffd18f')


stucco = ('Castagna','Pesca','Orzo','Vaniglia','Mandorla','Roseto','Pistacchio','Burro')
for name,light,dark in zip(stucco,
                           ('d68e61','eeac77','da9957','fff0bc','f9d19d','f2a68d','c7c19e','f1c065'),
                           ('ad6140','c37a47','b77035','dbb07a','c79165','bd7051','918869','c98b46')):
    surface(name,light,.77,texture=(dark,(8,6,7),.011))
scuri = ('3a6550','355146','4d6454','476854','253e36','5c7462','486a66','5b452e')
panes = ('cool','smoke','cool','curtain','smoke','curtain','amber','honey')


def panel_block(b,x,y,z,w,d,h,m):
    """A block on a wall, without the back and the underside that nobody sees."""
    p,q,u,v,s,t = x-w/2,x+w/2,y-d/2,y+d/2,z-h/2,z+h/2
    b.add([(p,u,s),(q,u,s),(q,u,t),(p,u,t),(p,v,s),(q,v,s),(q,v,t),(p,v,t)],
          [(0,1,2,3),(3,2,6,7),(1,5,6,2),(4,0,3,7)],m)


def balcony(b,x,y,z,w):
    span = w*1.737
    out = w*.726
    h = w*.636
    panel_block(b,x,y-out*.501,z-.014,span+.09,out+.034,.062,billiemi)
    panel_block(b,x,y-out,z+h*.124,span,.025,.024,'iron')
    panel_block(b,x,y-out,z+h,span,.027,.029,'iron')
    for s in (-1,1):
        panel_block(b,x+s*span*.5,y-out*.5,z+h,.027,out,.027,'iron')
        panel_block(b,x+s*span*.5,y-out,z+h*.5,.031,.031,h,'iron')
        panel_block(b,x+s*span*.23,y-.053,z-.063,.097,.167,.076,honey)
    for i in range(1,7):
        p = x+(i/7-.5)*span
        pane(b,p,y-out-.007,z,.016,h,'iron')


def window(b,x,z,w,h,r,shutter,tier,trim,*,ledge=False):
    glass = r.choice(panes)
    pane(b,x,-.022,z-.034,w+.081,h+.082,trim)
    pane(b,x,-.033,z,w,h,soot)
    pane(b,x,-.039,z+.021,w-.042,h-.042,glass)
    if tier<=1:
        pane(b,x,-.044,z+.017,.023,h-.029,bronze)
        pane(b,x,-.045,z+.647*h,w,.022,bronze)
        panel_block(b,x,-.027,z+h+.05,w*1.496,.139,.049,trim)
        panel_block(b,x,-.027,z-.016,w*1.399,.132,.051,trim)
    draw = r.random()>.14
    for s in (-1,1):
        u = x+w*s*(.759 if draw else .226)
        k = .487*w
        if tier==0:
            panel_block(b,u,-.051,z+.492*h,k,.054,.998*h,shutter)
            for j in range(6):
                pane(b,u,-.08,z+(.121+j*.141)*h,k*.831,.018,'bottle')
        else:
            pane(b,u,-.051,z,k,.992*h,shutter)
    if ledge:
        balcony(b,x,-.053,z-.032,w)


def ghiera(b,x,y,z,rx,rz,border,depth,m,n=8):
    """The moulding of an arch as its face and upper edge."""
    rows = []
    for i in range(n+1):
        u,v = cos(pi*i/n),sin(pi*i/n)
        rows.append([(x+rx*u,y,z+rz*v),(x+(rx+border)*u,y,z+(rz+border)*v),(x+(rx+border)*u,y+depth,z+(rz+border)*v)])
    b.add([p for row in rows for p in row],
          [(3*i+k,3*i+k+1,3*i+k+4,3*i+k+3) for i in range(n) for k in (0,1)],m)


def bottega(b,x,z,w,h,r,trim,*,door=False):
    arch(b,x,-.037,z,w,h,.291*w,lava,7)
    arch(b,x,-.046,z+.014,w*.859,h-.054,.273*w,
         r.choice(('timber',bronze)) if door else r.choice(panes),7)
    panel_block(b,x,-.066,z+h*.383,.026,.036,.751*h,bronze)
    panel_block(b,x,-.064,z+h*.713,w,.032,.029,bronze)
    if door:
        for i in (-1,1):
            panel_block(b,x+i*w*.219,-.069,z+.331*h,.344*w,.039,.599*h,'timber')
            panel_block(b,x+i*w*.073,-.114,z+.428*h,.036,.052,.076,gold)
    if trim:
        ghiera(b,x,-.096,z+h-.291*w,w*.5,.291*w,.061,.126,trim)
        for s in (-1,1):
            panel_block(b,x+s*(w*.5+.038),-.023,z+.5*(h-.29*w),.068,.132,h-.29*w,trim)
        panel_block(b,x,-.083,z+h,.094,.13,.191,honey)


def facade(b,w,h,levels,bays,r,trim,shutter,tier):
    spacing = w/bays
    floor = h/(levels+.137)
    pilaster = min(.124,w*.034)
    for s in (-1,1):
        panel_block(b,s*(w-pilaster)*.5,-.019,h*.5,pilaster,.089,h,trim)
        if tier<=1:
            for i in range(4):
                panel_block(b,s*(w-pilaster-.042)*.5,-.042,(i+.5)*floor*.276,
                        pilaster+.046,.102,floor*.246,trim)
    for j in range(levels):
        z = floor*(j+.137)
        if j:
            panel_block(b,0,-.014,z,w+.073,.15,.053,trim)
        for i in range(bays):
            x = ((i+.5)/bays-.5)*w
            if j==0:
                bottega(b,x,.032,spacing*.57,min(1.026*floor,spacing*.938),
                        r,trim if tier<2 else None,door=i==bays//2)
            else:
                ledge = tier==0 and (j==1 or (i+j)%3==1)
                rise = (.797 if ledge else .679)*floor
                bottom = z+.086*floor if ledge else z+.167*floor
                window(b,x,bottom,min(.371*spacing,floor*.427),rise,r,shutter,tier,trim,ledge=ledge)
                if j==1 and tier<=1:
                    height = bottom+rise+.086
                    polygon(b,[(x-.232*spacing,height),(x+.232*spacing,height),
                               (x,height+.118)],-.092,.111,trim)


def coppi(b,w,d,h,k,r,roof,tier):
    """Low, tiled hip roofs. The channel seams wrap around the corner hips."""
    a,c = w*.5+.106,d*.5+.106
    e = max(.072,a-c*.612)
    profile = [(-a,-c,h),(a,-c,h),(a,c,h),(-a,c,h),(-e,0,h+k),(e,0,h+k)]
    b.add(profile,[(0,1,5,4),(5,2,3,4),(1,2,5),(3,0,4)],roof)
    b.tube(profile[4],profile[5],.062,'tile',n=7)
    for lo,hi in ((0,4),(1,5),(2,5),(3,4)):
        b.tube(profile[lo],profile[hi],.052,'redtile',n=5)
    if tier>1:
        return
    pitch = .17 if tier==0 else .223
    n = round(w/pitch)
    for j in range(n+1):
        x = (j/n-.5)*w
        t = min(1.,(a-abs(x))/(a-e))
        p = (x,-c,h+.008)
        q = (x,(t-1)*c,h+k*t+.008)
        if tier==0:
            b.tube(p,q,.026,r.choice(tetti),n=4)
        else:
            panel(b,[p,q,(x+.037,q[1],q[2]),(x+.037,-c,h+.008)],'tile')
    if tier==0:
        n = round(d/pitch)
        for s in (-1,1):
            for j in range(n+1):
                y = (j/n-.5)*d
                t = 1.-abs(y)/c
                b.tube((s*a,y,h),(s*(a-(a-e)*t),y,h+t*k),.025,r.choice(tetti),n=4)


def palazzo(x,d,a,w,dep,h,levels,r,*,tier=1,flat=False,wall=None,hip=.446):
    b = city_parts()
    trim = r.choice((ivory,honey,billiemi,'cream'))
    shutter = r.choice(scuri)
    paint = wall or r.choice(stucco)
    roof = r.choice(tetti)
    b.block(0,0,h*.478,w,dep,h*1.047,paint)
    b.block(0,0,h*.098,w+.038,dep+.038,.197*h,billiemi)
    b.block(0,0,h-.198,w+.136,dep+.136,.072,trim)
    frieze(b,0,0,[(h-.136,w+.099,dep+.099),(h-.062,w+.206,dep+.206),
                  (h,w+.216,dep+.216)],trim)
    if flat:
        b.block(0,0,h+.03,w,dep,.084,'linen')
        for s in (-1,1):
            b.block(s*w*.488,0,h+.124,.084,dep,.209,trim)
            b.block(0,s*dep*.488,h+.124,w,.084,.209,trim)
        b.block(w*.209,dep*.176,h+.231,w*.365,dep*.358,.473,paint)
        b.block(w*.209,dep*.176,h+.495,w*.397,dep*.399,.067,roof)
        planted_roof(x,d,a,w,dep,h+.069)
    else:
        if r.random()<.467:
            tile = city_parts()
            coppi(tile,dep,w,h,hip,r,roof,tier)
            tile.draw('Palazzo • coppi',x,d,0,a+pi/2)
        else:
            coppi(b,w,dep,h,hip,r,roof,tier)
        if r.random()<.593:
            xx,yy = -.304*w,.167*dep
            b.block(xx,yy,h+.157,.283,.291,.951,paint)
            b.block(xx,yy,h+.64,.36,.346,.072,trim)
            b.vertical(xx,yy,h+.654,h+.807,.118,'tile',n=8)
    b.draw('Palazzo • tetti',x,d,0,a)
    for side in (0,1,-1):
        rot = a+side*pi/2
        if cos(rot)<.063 and (side or abs(sin(rot))<.842):
            continue
        span,length = (w,dep) if not side else (dep,w)
        center_x,center_d = rotate(x,d,rot,0,-length*.5)
        face = city_parts()
        bays = max(3,round(span*r.uniform(.887,1.24)))
        facade(face,span,h,levels,bays,r,trim,shutter,tier if not side else min(2,tier+1))
        face.draw('Palazzo • imposte',center_x,center_d,0,rot)
        if tier==0 or (tier==1 and not side):
            fioriere(center_x,center_d,rot,span,bays,h,levels,tier if not side else 1)


def lane(d):
    return -.369+1.643*sin(.083*d+.137)+.439*sin(.218*d)


def half_width(d):
    return 3.167+.364*sin(.176*d-1.688)+.577*max(0.,1.+(d+22.)/15.)


def terrazza(x,d,a,w,dep,z,wall):
    """A roof terrace with its parapet, a water tank, washing on the line and an awning or pots."""
    r = Random(round(613*x+927*d))
    b = city_parts()
    for s in (-1,1):
        b.block(s*(w*.5-.05),0,z+.13,.1,dep,.26,wall)
        b.block(0,s*(dep*.5-.05),z+.13,w-.2,.1,.26,wall)
        b.block(s*(w*.5-.05),0,z+.275,.14,dep+.04,.035,'linen')
        b.block(0,s*(dep*.5-.05),z+.275,w-.18,.14,.035,'linen')
    side = r.choice((-1,1))
    b.block(side*.24*w,.24*dep,z+.34,.34*w,.36*dep,.68,wall)
    b.block(side*.24*w,.24*dep,z+.7,.38*w,.42*dep,.06,r.choice(tetti))
    tank = r.choice(('4f86a8','dfe2de','c9d0cf'))
    for j in range(r.choice((1,2,2))):
        u,v = side*(.24*w-.3+.6*j),.24*dep
        b.vertical(u,v,z+.73,z+1.13,.22,tank,n=10)
        b.vertical(u,v,z+1.13,z+1.2,.22,tank,.05,n=10)
    a0,a1 = -side*.4*w,side*.02*w
    for u in (a0,a1):
        b.vertical(u,.06*dep,z,z+.78,.02,'iron',n=5)
    b.tube((a0,.06*dep,z+.76),(a1,.06*dep,z+.76),.008,'linen',n=3)
    u = min(a0,a1)+.1
    while u<max(a0,a1)-.22:
        length = r.uniform(.16,.34)
        drop = r.uniform(.24,.46)
        b.block(u+length*.5,.06*dep,z+.75-drop*.5,length,.014,drop,r.choice(('fff8ec','f3e6cf','6f9dc0','d9694f','f0c25a','ffffff')))
        u += length+r.uniform(.03,.1)
    if r.random()<.6:
        cloth = r.choice(('Sunbleached cloth','Wine stripe','Biscotto','Mango','Ocean stripe'))
        u,v = -side*.18*w,-.24*dep
        b.face([(u-.24*w,v-.17*dep,z+.66),(u+.24*w,v-.17*dep,z+.66),(u+.24*w,v+.17*dep,z+.84),(u-.24*w,v+.17*dep,z+.84)],cloth)
        for s in (-1,1):
            b.vertical(u+s*.23*w,v-.165*dep,z,z+.66,.018,'timber',n=5)
            b.vertical(u+s*.23*w,v+.165*dep,z,z+.84,.018,'timber',n=5)
        b.vertical(u,v,z,z+.24,.05,'timber',.2,n=8)
        b.vertical(u,v,z+.24,z+.26,.22,'timber',n=10)
    else:
        for j in range(4):
            lathe(b,(j-1.5)*.2*w,-.36*dep,[(z,.08),(z+.17,.12)],'terracotta',7)
            b.vertical((j-1.5)*.2*w,-.36*dep,z+.15,z+.42,.15,r.choice(('Giardino 527334','Giardino b91657','Giardino 63832b')),.06,n=7)
    b.slots = {vicinato.tone(m): i for m,i in b.slots.items()}
    b.draw('Terrazze',x,d,0,a)


def market_streets():
    group('13  •  Mercato')
    r = Random(3714)
    blocks = []
    for j in range(20):
        for s in (-1,1):
            d = -21.216-j*4.347+.443*s+r.uniform(-.144,.144)
            start = lane(d)+s*(half_width(d)+r.uniform(-.068,.118))
            for k in range(8):
                w = r.uniform(2.712,3.767)
                dep = r.uniform(3.087,3.643)
                x = start+s*.5*w
                start += s*(w+r.uniform(.294,.783))
                t = d+r.uniform(-.119,.118)
                if abs(x)>32.1+.137*d or .357*x+.934*t> -15.512:
                    break
                a = r.uniform(-.072,.069)
                floors = r.choice((3,4,4,5))
                h = floors*r.uniform(.612,.813)
                if j==0:
                    h = r.uniform(2.159,2.484)
                    floors = 3
                blocks.append((x,t,w,dep,a,k))
                if k==0 or (k==1 and j%3==1):
                    tier = 0 if k==0 else 2
                    palazzo(x,t,a-s*pi/2,dep,w,h,floors,Random(416*j+93*k+1+s),
                            tier=tier,flat=(j+2*s+k)%5 in (0,2) if s<0 else (j+3*k)%6==3,
                            hip=r.uniform(.247,.523))
                else:
                    wall,roof = r.choice(walls),r.choice(tetti)
                    style,rise = r.choice(('hip','hip','gable')),r.uniform(.219,.538)
                    chimneys,trim = int(r.random()<.387),r.choice(('cream','linen'))
                    if (j+3*k+s)%7==3:
                        garden_court(x,t,3.483+.479*sin(4.78*x))
                    else:
                        terrace = (5*j+3*k+s)%9 in (1,4)
                        vicinato.house(x,t,0,w,dep,h,floors,wall,'linen' if terrace else roof,a,
                                       style='flat' if terrace else style,rise=rise,
                                       bays=4,chimneys=0 if terrace else chimneys,trim=trim)
                        if terrace:
                            terrazza(x,t,a,w,dep,h*(1.+.08/floors),wall)
                        if abs(x)<24+.067*t and t> -75 and (j+2*k+s)%3:
                            shutters(x,t,a,w,dep,h,floors)
    return blocks


def cross_streets():
    """Shops on the Cassaro turn a corner at the mouth of the lane."""
    group('14  •  Corso Vittorio Emanuele')
    r = Random(387)
    # The bell tower stands against the eastern end of the palace.
    palazzo(*cassaro(-13.178,2.676),axis,2.664,6.22,3.747,5,Random(21),
            wall='Mandorla',tier=0)
    palazzo(*cassaro(-13.676,-3.883),axis+pi/2,5.234,1.983,3.311,4,Random(46),
            wall='Orzo',tier=0,flat=True)
    palazzo(*cassaro(12.261,3.203),axis-pi/2,4.437,2.933,3.368,4,Random(52),
            wall='Vaniglia',tier=0)
    palazzo(*cassaro(12.463,-7.793),axis,2.093,2.834,2.872,4,Random(588),
            wall='Pesca',tier=1)
    for j in range(5):
        v = -13.815-j*3.417
        u = -32.4-2.27*j
        while u<42:
            w = r.uniform(2.423,3.591)
            m = u+w*.5
            u += w+r.uniform(.327,.514)
            x,d = cassaro(m,v)
            dep = r.uniform(2.27,2.783)
            if abs(x)>32 or (x> -7.83-w/2 and x<6.49+w/2):
                continue
            if d< -16.83 or (j>0 and x>0):
                continue
            levels = r.choice((3,4,5))
            h = levels*r.uniform(.643,.736)
            if -13.653<x<0:
                levels,h = 3,r.uniform(1.921,2.187)
            if j<=1:
                palazzo(x,d,axis,w,dep,h,levels,Random(round(x*1781)),tier=1,flat=r.random()<.217)
            else:
                vicinato.house(x,d,0,w,dep,h,levels,r.choice(walls),r.choice(tetti),axis,
                                  style='hip',rise=.373,bays=4,chimneys=int(r.random()<.314))


canvas = ('Sunbleached cloth','Wine stripe','Rosso','Biscotto','Mango','Ocean stripe')
for name,light,dark in zip(canvas,('ffefd0','c74630','ea7252','f4b677','ed8a33','407577'),
                           ('eac392','811f21','c83e31','ba7843','bb4a1c','2a4545')):
    surface(name,light,.69,texture=(dark,(11,11,9),.005))
fruit_tones = ('Arancia','Limone','bb2923','e4b347','6e9931','d24923','60273e','91a94a')


def vendor(x,d,a,seed,shade):
    """The stalls face the lane with a tilted stack of open produce boxes."""
    b = city_parts()
    r = Random(seed)
    b.block(0,0,.124,1.539,.453,.234,'timber')
    b.block(0,-.038,.248,1.619,.618,.052,'linen')
    for j in range(5):
        box = (j-2)*.309
        b.block(box,-.063,.304,.292,.491,.079,amber)
        b.block(box,-.307,.329,.294,.029,.081,'timber')
        b.block(box,-.074,.343,.259,.439,.016,'earth')
        pigment = r.choice(fruit_tones)
        for k in range(3):
            for m in range(4):
                u = box+(k-1)*.077+r.uniform(-.012,.011)
                v = (m-1.5)*.096-.08+r.uniform(-.012,.012)
                z = r.uniform(.361,.399)
                b.vertical(u,v,z-.036,z+.033,.052,pigment,.026,n=4)
    for s in (-1,1):
        b.vertical(s*.764,.227,.014,.926,.023,'timber',n=5)
        b.tube((s*.764,.227,.859),(s*.811,-.294,.787),.022,'iron',n=5)
    b.block(0,.226,.927,1.652,.056,.057,'timber')
    if shade is not None:
        for j in range(9):
            u = (j/9-.5)*1.806
            v = u+1.806/9
            pigment = canvas[shade if j%2==0 or shade==2 else 0]
            panel(b,[(u,.328,.969),(u,-.276,.791),(v,-.276,.791),(v,.328,.969)],pigment)
            pane(b,(u+v)/2,-.276,.703,v-u,.088,pigment)
        b.tube((0,.238,.92),(0,.238,.796),.049,'opal',n=6)
        lamp('Banco',xyz(*rotate(x,d,a,0,-.105),.59),3.873,.179,'ffae4c')
    b.draw('Banco • frutta',x,d,0,a)


def sunshade(p,q,start,end,shade,tilt):
    """A flexible span of linen laced between a pair of balconies."""
    b = city_parts()
    def point(i,j):
        t,u = i/23,j/10
        x = p[0]+(q[0]-p[0])*t
        d = p[1]+(q[1]-p[1])*t+(u-.5)*1.761
        z = (1-t)*start+t*end-.787*sin(pi*t)
        z += tilt*(u-.5)+.052*cos(t*4*pi+u)-.069*sin(pi*u)
        return x,d,z
    for j in range(10):
        m = canvas[3 if j in (0,9) else shade]
        for i in range(23):
            panel(b,[point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1)],m)
    for j in (0,10):
        for i in range(23):
            b.tube(point(i,j),point(i+1,j),.016,'timber',n=4)
            if j==0 and i%3==1:
                x,d,z = point(i,j)
                b.vertical(x,d,z-.117,z,.018,'iron',n=4)
                b.vertical(x,d,z-.164,z-.096,.048,'opal',.031,n=7)
    b.draw('Tende • lino',0,0,0)


def stall_positions(blocks):
    for x,d,w,dep,a,k in blocks:
        if k or d< -88.24:
            continue
        s = -1 if x<0 else 1
        yield (*rotate(x,d,a,-s*(w*.5+.937),.246*s),a-s*pi/2)


def market(blocks):
    group('15  •  Frutta e tende')
    r = Random(1547)
    pairs = [p for p in blocks if p[5]==0]
    for i,(x,d,a) in enumerate(stall_positions(blocks)):
        vendor(x,d,a,1491+71*i,r.choice((None,1,2,3,4,5)))
    for i in (0,1,4,6,9,12,14,16):
        def cord(index,s):
            x,d,w,dep,a,k = pairs[index]
            return rotate(x,d,a,-s*(w*.5-.028),-.292*s)
        left = cord(i*2,-1)
        right = cord(i*2+1,1)
        shade = (0,2,3,0,2,0,3,0)[(i+1)%8]
        sunshade(left,right,r.uniform(1.712,2.124),r.uniform(1.86,2.166),
                 shade,r.uniform(-.22,.221))
        x,d = (left[0]+right[0])*.5,(left[1]+right[1])*.5
        lamp('Luci',xyz(x,d,.91),7.868,.242,'ffc167')


def pavers():
    """Billiemi stone, with pale borders following the two street directions."""
    group('16  •  Basole')
    r = Random(247)
    b = city_parts()
    stones = ('9f958c','997e69','a9927c','958372','847b71','977a60','b09b8a',
              'bb9d83','b19982','91837d','a38d79','af9686','a59b8f')
    for j in range(392):
        d = -14.348-j*.221
        start = lane(d)-5.384
        for i in range(27):
            x = start+(i+.5*(j%2))*.398
            panel(b,[(x,d,.004),(x+.38,d,.004),(x+.38,d+.207,.004),(x,d+.207,.004)],
                  r.choice(stones))
    for j in range(271):
        d = -15.416-j*.301
        for s in (-1,1):
            def point(t,k):
                v = d+.294*t
                return lane(v)+s*(1.193+.081*k),v,.009
            coords = [point(0,0),point(1,0),point(1,1),point(0,1)]
            panel(b,coords if s<0 else coords[::-1],billiemi)
    b.draw('Ground cover • vicolo',0,0,0)
    p = city_parts()
    for i in range(92):
        x = -21.737+i*.476
        for j in range(43):
            y = -.823-j*.302
            t = x+.238*(j%2)
            pigment = r.choice(stones)
            if j%6==0 or i%5==0:
                pigment = billiemi
            panel(p,[(t,y,.013),(t+.462,y,.013),(t+.462,y+.291,.013),(t,y+.291,.013)],pigment)
    for i in range(8):
        y = -10.623+i*1.018
        for j in range(5):
            x = porch+(j-2)*1.024
            panel(p,[(x,y-.404,.016),(x+.414,y,.016),(x,y+.401,.016),(x-.414,y,.016)],ivory)
            panel(p,[(x,y-.318,.017),(x+.324,y,.017),(x,y+.315,.017),(x-.324,y,.017)],
                  ('ad7248','ac8361','9a6643')[(i+j)%3])
    place(p,'Ground cover • sagrato')


def footsteps():
    r = Random(1817)
    people = []
    def passante(x,d,n):
        if any(hypot(x-u,d-v)<.463 for u,v,z,k in people):
            return
        people.append((x,d,.019,n))
    for j in range(61):
        d = -16.304-j*1.201+r.uniform(-.311,.314)
        passante(lane(d)+r.uniform(-.976,1.039),d,r.choice((1,2,2,2,3)))
        if r.random()<.643:
            passante(lane(d)+r.uniform(-1.184,1.117),d-.561,r.choice((1,2,2)))
    for j in range(44):
        passante(*cassaro(r.uniform(-3.681,1.227),r.uniform(-10.021,-2.818)),r.choice((1,1,2,2,3)))
    for j in range(30):
        passante(*cassaro(r.uniform(-13.761,12.136),r.uniform(-11.906,-11.247)),r.choice((1,2,2,3)))
    for j in range(13):
        passante(*cassaro(r.uniform(-10.391,-4.884),r.uniform(-2.746,-1.403)),r.choice((1,2,3)))
    for j in range(9):
        passante(*cassaro(r.uniform(1.517,10.278),r.uniform(-2.444,-1.423)),r.choice((1,2,3)))
    strollers('Il Cassaro • persone',446,people,('1f3148','314547','9f3026','f6ebd9',
              'eeaf51','f3d99d','f6864e','235068','ae2f4a','43779b','e26a37'),.317)


def native(x,d):
    return rotate(0,0,-axis,x-.137,d-.137)


def planted_roof(x,d,a,w,dep,z):
    """Bougainvillea covers a timber pergola above the flat roofs."""
    r = Random(round(861*x+284*d))
    b = city_parts()
    shade = r.choice(('violet','bracts','oleander'))
    for i in range(3):
        u,v = (.317*i-.331)*w,-.366*dep
        lathe(b,u,v,[(z,.124),(z+.134,.153),(z+.183,.167)],'terracotta',8)
        p = native(*rotate(x,d,a,u,v))
        blossom(*p,z+.157,r.uniform(.282,.483),shade)
    if r.random()<.743:
        for s in (-1,1):
            u = -.236*w+s*.436
            for sign in (-1,1):
                b.vertical(u,sign*.627,z,z+.721,.032,'timber',n=5)
            b.block(u,0,z+.713,.067,1.437,.068,'timber')
        for j in range(9):
            b.block(-.236*w,(j-4)*.162,z+.747,1.161,.063,.051,'timber')
        shade = r.choice(('violet','bracts'))
        for i in range(4):
            u,v = -.236*w+r.uniform(-.256,.246),-.48+i*.313
            p = native(*rotate(x,d,a,u,v))
            blossom(*p,z+.786,r.uniform(.226,.381),shade)
    b.draw('Pergola',x,d,0,a)


def fioriere(x,d,a,span,bays,h,levels,tier):
    r = Random(round(1471*x+481*d+21*a))
    if r.random()<.174:
        return
    b = city_parts()
    floor = h/(levels+.137)
    index = r.randrange(bays)
    species = r.choice(('violet','oleander','bracts','blossom'))
    for i in range(bays):
        if abs(i-index)>1 or (i!=index and r.random()<.361):
            continue
        u = ((i+.5)/bays-.5)*span
        v = -.371 if tier==0 else -.174
        z = (1.177 if tier==0 else 1.272)*floor
        b.block(u,v,z,.411,.142,.102,'terracotta')
        p = native(*rotate(x,d,a,u,v-.039))
        blossom(*p,z+.064,r.uniform(.176,.263),species)
    b.draw('Cassette di terracotta',x,d,0,a)


def garden_court(x,d,h):
    """Small shaded courtyards interrupt the terraces along the street."""
    u,v = native(x,d)
    palm(u,v,h,.009)
    for s in (-1,1):
        p = native(x+.817*s,d-.494*s)
        citrus(*p,.528*h,.016,fruit=None,far=True)


def roadside():
    group('17  •  Cortili')
    for u,v,h in ((-13.446,-8.283,3.454),(-8.244,-12.225,2.679),
                  (9.89,-11.773,2.737),(14.687,-1.682,2.761),(-4.994,-14.781,2.493)):
        palm(u,v,h,.013)
    for u,v,h in ((-12.93,-7.391,1.314),(-12.911,-9.859,1.564),(-10.819,-12.129,1.182),
                  (11.948,-4.861,1.757),(-5.404,-12.474,1.317),(10.864,-11.813,1.751)):
        citrus(u,v,h,.009)
    for i,(u,v) in enumerate(((-13.842,-9.03),(-7.524,-11.997),(11.758,-9.746),
                               (-5.669,-15.111),(6.493,-13.134),(-5.38,-13.674))):
        blossom(u,v,.071,.659,('violet','oleander','bracts')[i%3],6)


def shutters(x,d,a,w,dep,h,floors):
    """Painted wooden shutters on the nearest outlying blocks."""
    b = city_parts()
    r = Random(round(974*x+773*d))
    tint = r.choice(scuri)
    pitch = w/4
    storey = h/floors
    width = min(.46*pitch,.45*storey)
    for i in range(4):
        u = (i-1.5)*pitch
        for j in range(floors):
            if r.random()<.18:
                continue
            z = (j+.213)*storey
            pane(b,u,-.034,z-.041,width*1.897,.043,billiemi)
            for s in (-1,1):
                pane(b,u+s*.774*width,-.033,z,width*.396,storey*.578,tint)
    u,v = rotate(x,d,a,0,-dep*.5)
    vicinato.finish(b,u,v,0,a)


def pietra():
    """Dark stone inlay and carved tracery on the principal elevations."""
    b = city_parts()
    for i in range(15):
        x = -7.634+i*.506
        z = 3.765
        ogive(b,x+.252,1.54,z,.979,.63,.041,.176,
              lava if i%2 else amber,5)
        b.vertical(x+.252,1.562,3.182,z,.031,honey,n=5)
    b.block(-3.768,1.569,4.446,7.992,.113,.046,ivory)
    b.block(-3.768,1.577,3.331,7.992,.117,.079,honey)
    for x in (-7.115,-6.103,-5.093,1.221,2.382,3.541,5.351,6.875):
        y = -.097 if x<0 or x>4.7 else -.441
        for j,m in enumerate((lava,honey,shadow)):
            b.block(x,y-.011*j,2.702+.077*j,.826,.053,.051,m)
    duomo(b,'Tarsie della navata')
    b = city_parts()
    y = -1.871
    for i in range(-9,10):
        x = i*.226
        for s in (-1,1):
            a = (x+s*.111,y,2.997)
            b.tube((x,y,2.836),a,.017,shadow,n=4)
        if i%2==0:
            b.tube((x,y+.061,2.933),(x,y-.034,2.933),.042,lava,n=7)
    for s in (-1,1):
        x = s*.712
        b.vertical(x,-1.581,.149,1.377,.043,honey,n=7)
        lathe(b,x,-1.487,[(.17,.121),(.229,.133),(.278,.091)],ivory,8)
        for z in (.346,1.24):
            b.vertical(x,-1.487,z,z+.067,.108,amber,n=8)
        for x in (.712,2.068):
            b.vertical(s*x,y+.098,2.56,2.787,.116,honey,.033,n=6)
            b.vertical(s*x,y+.075,2.119,2.256,.071,ivory,.115,n=6)
        for i in range(3):
            u = s*(.464+i*.416)
            b.vertical(u,y-.033,3.238,3.701-.127*i,.053,ivory,.029,n=6)
        b.tube((0,y-.11,3.944),(s*1.766,y-.11,3.237),.024,shadow,n=5)
    duomo(b,'Merletto del portico',porch)
    wash('Volta',(porch,-2.346,.669),(porch,-1.431,2.092),24,1.639,'ffd5ad')


cattedrale()
pietra()
pavement()
districts()
garden()
market_blocks = market_streets()
cross_streets()
market(market_blocks)
pavers()
footsteps()
roadside()


group('18  •  Verso la Conca d’Oro')
bd.air(evening='b6a0ae',day='a9c3dc')
town = bd.City('Palermo',1185,start=-15.,near=12.,far=100.,top=.4195,level=-.03,turn=axis,shrink=.4,
               cell=(9.,7.6),storey=.6,pitch=.5,street=.46,warp=.2,haze=(.02,.32),sky=.08)
coast = ((8.4,101.),(10.,88.),(12.4,75.),(16.,63.),(20.,54.),(24.,48.),(40.,42.))


def far_edge(u):
    """The depth at which the streets reach the harbour, by the place in the frame."""
    for (a,p),(b,q) in zip(coast,coast[1:]):
        if a<=u<=b:
            return p+(q-p)*(u-a)/(b-a)
    return 101. if u<8.4 else 42.


def outside(x,d):
    """Behind the houses at the square and in front of the quays."""
    a,b = x-.137,d-.137
    u,v = cos(axis)*a+sin(axis)*b,cos(axis)*b-sin(axis)*a
    return v>border(u)+.15 and d<far_edge(x*town.lens.scale(d))


def tone(name,shade=.6):
    return bd._matter(name,town.haze,town.sky,shade=shade)


def stand(name,parts,u,top,turn=0.,**look):
    town.put(parts,*town.spot(u,top),turn,name=name,**look)


def calotte(b,x,y,z,r,m,rise=1.,n=20):
    """A plain Arab-Norman dome, half a sphere on the bare cube."""
    lathe(b,x,y,[(z+rise*r*sin(a),max(.01,r*cos(a))) for a in (0,.35,.7,1.05,1.35,1.57)],m,n)


def massimo(h):
    """The opera house: a temple front on a wide stair, the great dome, the stage house behind."""
    stone,cap = 'e2c08c','78866c'
    b = bd.domed(h,h,wall=stone,cap=cap,wings=1.24,drum=.06,ribs=True)
    b.block(.0,.55*h,.27*h,.8*h,.4*h,.54*h,stone)
    frieze(b,.0,.55*h,[(.54*h,.86*h,.45*h),(.63*h,.8*h,.02*h)],cap)
    for i in range(4):
        b.block(.0,-.57*h-.035*h*i,(.0525-.015*i)*h,.52*h,.05*h,(.105-.03*i)*h,'eadbbd')
    for s in (-1,1):
        b.block(.31*h*s,-.63*h,.06*h,.08*h,.2*h,.12*h,stone)
        b.block(.31*h*s,-.66*h,.145*h,.045*h,.1*h,.05*h,'5f6b58')
    return b


def normanni(w):
    """The royal palace: long front, blind arches on the Torre Pisana, the observatory on its roof."""
    b,stone,pale,dark = bd.city_parts(),'d9ae74','ecd3a4','a67a4d'
    front = bd.facade('dfb780',.052*w,.075*w,pane=(.42,.55),frame='f0dcb6',lit=.45,haze=town.haze,sky=town.sky)
    b.block(.0,.0,.03*w,1.02*w,.36*w,.06*w,dark)
    b.block(-.03*w,.02*w,.14*w,.66*w,.3*w,.24*w,front)
    b.block(-.03*w,.02*w,.265*w,.68*w,.32*w,.015*w,pale)
    frieze(b,-.03*w,.02*w,[(.272*w,.64*w,.28*w),(.31*w,.4*w,.04*w)],'b5694a')
    for x,l,h,n in ((-.42*w,.2*w,.25*w,3),(.36*w,.24*w,.34*w,4)):
        b.block(x,.0,h/2,l,.34*w,h,stone)
        b.block(x,.0,h+.006*w,1.04*l,.355*w,.014*w,pale)
        for i in range(n):
            u = ((i+.5)/n-.5)*l
            bd._pane(b,x,.0,0,.171*w,u,.07*w,.7*l/n,.8*(h-.09*w),dark,pointed=True)
            bd._pane(b,x,.0,0,.173*w,u,.09*w,.34*l/n,.42*(h-.09*w),'cool',pointed=True)
            bd._pane(b,x,.0,0,.173*w,u,.56*h+.03*w,.3*l/n,.2*(h-.09*w),'amber' if i%2 else 'cool',pointed=True)
            bd._pane(b,x,.0,-pi/2,.5*l+.001*w,1.4*u,.07*w,.7*l/n,.8*(h-.09*w),dark,pointed=True)
    for i in range(9):
        b.block((.36+.24*((i+.5)/9-.5))*w,-.165*w,.363*w,.014*w,.014*w,.02*w,pale)
    x,z = .36*w,.352*w
    b.block(x-.01*w,.03*w,z+.025*w,.17*w,.13*w,.05*w,'f3ead8')
    for u,v,r in ((-.06*w,.02*w,.04*w),(.018*w,.04*w,.03*w),(.075*w,.015*w,.026*w)):
        lathe(b,x+u,v,[(z+.05*w,r),(z+.075*w,r)],'f3ead8',12)
        calotte(b,x+u,v,z+.075*w,1.06*r,'8fb0a6',n=12)
    return b


def porta_nuova(h):
    """The gate at the end of the Cassaro, under its pyramid of majolica tiles."""
    b,stone = bd.city_parts(),'dcb988'
    b.block(.0,.0,.27*h,.56*h,.36*h,.54*h,stone)
    for z,t in ((.33,.02),(.53,.03)):
        b.block(.0,.0,z*h,.6*h,.4*h,t*h,'f0dfbd')
    bd._pane(b,.0,.0,0,.181*h,.0,.0,.2*h,.29*h,soot,steps=8)
    for s in (-1,1):
        for u in (.15,.23):
            b.block(u*h*s,-.185*h,.16*h,.035*h,.03*h,.32*h,'f0dfbd')
    for i in range(5):
        bd._pane(b,.0,.0,0,.181*h,(i-2)*.1*h,.36*h,.06*h,.13*h,'honey')
    green,cream = '3f7d62','f1e6c6'
    rows = ((.545,.29,green),(.62,.235,cream),(.66,.206,green),(.74,.147,'d9a93f'),(.78,.118,green),(.87,.05,cream))
    for (z,r,m),(y,q,_) in zip(rows,rows[1:]):
        lathe(b,.0,.0,[(z*h,r*1.25*h),(y*h,q*1.25*h)],m,4,pi/4.)
    lathe(b,.0,.0,[(.87*h,.05*h),(.93*h,.045*h),(h,.004*h)],'3f7d62',8)
    return b


def eremiti(h):
    """San Giovanni degli Eremiti: bare cubes of tufa under five red domes, a belfry with a sixth of its own."""
    b,stone,red = bd.city_parts(),'cfa873','b8432e'
    b.block(-.18*h,.0,.21*h,.68*h,.4*h,.42*h,stone)
    b.block(.32*h,.02*h,.25*h,.34*h,.62*h,.5*h,stone)
    for x in (-.35*h,-.02*h):
        lathe(b,x,.0,[(.41*h,.165*h),(.47*h,.165*h)],stone,14)
        calotte(b,x,.0,.47*h,.16*h,red)
    lathe(b,.32*h,.0,[(.49*h,.13*h),(.56*h,.13*h)],stone,14)
    calotte(b,.32*h,.0,.56*h,.125*h,red)
    calotte(b,.32*h,-.2*h,.5*h,.1*h,red)
    b.block(.32*h,.24*h,.4*h,.21*h,.21*h,.8*h,stone)
    calotte(b,.32*h,.24*h,.8*h,.1*h,red)
    for z in (.56*h,.67*h):
        for u in (-.05*h,.05*h):
            bd._pane(b,.32*h,.24*h,0,.106*h,u,z,.055*h,.09*h,soot,pointed=True)
    for x,z in ((-.4,.2),(-.26,.2),(-.12,.2),(.02,.2)):
        bd._pane(b,.0,.0,0,.201*h,x*h,z*h,.07*h,.13*h,soot,pointed=True)
    for u in (-.09*h,.09*h):
        bd._pane(b,.32*h,.0,0,.291*h,u,.18*h,.06*h,.16*h,soot,pointed=True)
    return b


def palmera(x,d,h,rng):
    """A slim trunk under two ragged stars of fronds."""
    b,z = town.batch(d,'palme'),town.ground(x,d)
    b.vertical(x,d,z-.1,z+h,.032*h,tone('7a6047'),.021*h,n=5)
    n,a = 8,rng.uniform(.0,1.)
    for reach,tip,dip,mat in ((.36,.8,.98,tone('4d6b37')),(.27,1.13,1.01,tone('7c9447'))):
        star = [(x,d,z+1.05*h)]
        for i in range(2*n):
            r = reach*h*(1. if i%2==0 else .37)*rng.uniform(.87,1.13)
            t = a+i*pi/n
            star.append((x+r*cos(t),d+r*sin(t),z+h*(tip if i%2==0 else dip)))
        b.add(star,[(0,1+i,1+(i+1)%(2*n)) for i in range(2*n)],mat)
        a += .5*pi/n


rng = Random(604)
town.avenue([(-13.2,37.),(-17.5,52.),(-23.,70.),(-30.,92.)],1.7)      # Corso Calatafimi, straight up to Monreale
town.avenue([(15.5,5.),(21.5,20.),(27.,34.),(32.5,48.)],1.7)           # Via Maqueda and Via Libertà
stand('Teatro Massimo',massimo(5.),-1.25,.4545,.5,haze=.08,flood=.4)
stand('Palazzo dei Normanni',normanni(9.),-13.6,.4865,.16,haze=.05,flood=.4)
stand('Porta Nuova',porta_nuova(3.9),-8.7,.4825,.1,haze=.05,flood=.4)
stand('San Giovanni degli Eremiti',eremiti(4.4),-18.6,.5115,.2,haze=.02,flood=.35)
stand('San Giuseppe dei Teatini',bd.domed(6.4,3.6,wall='dcb988',cap='4f8c78',wings=1.2,drum=.16,ribs=True,turrets=2),
      12.6,.497,-.3,haze=.04,flood=.35)
x,d = town.spot(-11.4,.499)      # Villa Bonanno, the palm garden before the palace
town.reserve(x,d,9.6,4.4,.1)
for i in range(30):
    u,v = x+rng.uniform(-4.4,4.4),d+rng.uniform(-1.9,1.9)
    if i<17:
        palmera(u,v,rng.uniform(1.9,2.9),rng)
    else:
        town.tree(u,v,rng.uniform(.34,.6))


def rione(x,d):
    u = x*town.lens.scale(d)
    if d>72. or (d>54. and u<-8.+.25*(d-54.)):
        return rng.choice(('copse','copse','copse','copse','villas') if u<2. else ('park','park','park','villas'))
    if d>62.:
        return rng.choice(('villas','quarter','villas'))
    if d>48.:
        return rng.choice(('quarter','quarter','estate','villas') if u>0. else ('quarter','villas'))
    if d>30. and u>5.:
        return 'quarter'
    return 'old'


def agrumeto(quad,m,look):
    """Citrus in straight rows."""
    for i in range(5):
        for j in range(4):
            a,c = (i+.5)/5.,(j+.5)/4.
            x,d = (quad[0][k]*(1-a)*(1-c)+quad[1][k]*a*(1-c)+quad[2][k]*a*c+quad[3][k]*(1-a)*c for k in (0,1))
            if town.free(x,d,.2,.2):
                town.tree(x,d,m.storey*rng.uniform(.68,.88))


def old(quad,m,look):
    bd.City._old(town,quad,m,look)
    a,c = rng.uniform(.2,.8),rng.uniform(.2,.8)
    x,d = (quad[0][i]*(1-a)*(1-c)+quad[1][i]*a*(1-c)+quad[2][i]*a*c+quad[3][i]*(1-a)*c for i in (0,1))
    if rng.random()<.55 and town.free(x,d,.5,.5):
        palmera(x,d,m.storey*rng.uniform(3.6,5.),rng)


town._copse,town._old = agrumeto,old
town.fill(kinds=rione,where=outside,
          walls=('f0d08e','e6bd76','f5e3b8','d8a263','eec98f','f6ecd3','dfbd88','c98c58','e8d8b4','cdb888'),
          roofs=('b5694a','c07a55','a85c42','c98d66','b97a5c'),rise=.2,roof=('flat','hip','flat'),
          old=('hip','gable','flat','hip'),pines=.14,cypress=.05,leafy=.68,lit=.32,lamps=0,slabs=(4,5,6),apron=.5,
          paving='c4ae98',lawn='7f8f4a',crops=('8b8a4c','9c9355','a99c60'))
town.stats()


def rilievo(name,line,d,foot,make=bd.mountains,**look):
    """A ridge from the (u, top) points of its skyline."""
    return make(name,[(u,(foot-t)*town.lens.rise) for u,t in line],d=d,foot=foot,**look)


pini = ('3b4b2c','82804a')
calcare = ('b49c80','7d6e5b')
sea = bd.water('Golfo di Palermo',near=44.,far=178.,level=town.base(44.)-.4,top=.4035,left=7.6,haze=(.06,.36),
               deep='2a6a86',glitter=1.)
pellegrino = rilievo('Monte Pellegrino',[(-31,.436),(.4,.436),(1.,.418),(1.5,.401),(1.9,.389),(2.5,.384),(3.1,.375),
      (3.6,.365),(4.4,.3595),(5.2,.3565),(5.9,.3585),(6.4,.3655),(6.8,.3765),(7.2,.3805),(8.1,.3815),(8.8,.3865),
      (9.8,.3895),(10.6,.3965),(11.2,.4075),(11.7,.422),(12.2,.44),(31,.45)],120.,.4185,haze=.1,mist=.1,rugged=.95,
     spread=5.2,treeline=.42,canopy=.03,cover=pini,rock=calcare,detail=.75,seed=5)
caputo = rilievo('Monte Caputo',[(-31,.374),(-27,.3655),(-23.6,.3615),(-20.6,.3685),(-17.6,.3805),(-14.6,.3925),
      (-11.6,.4045),(-9.2,.413),(-7.4,.424),(-6,.436),(31,.45)],126.,.4185,haze=.12,mist=.1,rugged=.65,treeline=.8,canopy=.03,
     cover=pini,rock=calcare,detail=.7,seed=14,lights=40)
rilievo('Monte Cuccio',[(-31,.412),(-20,.404),(-15,.393),(-12,.3805),(-10,.3695),(-8.6,.3585),(-7.7,.3525),(-6.9,.357),
      (-5.6,.368),(-4,.381),(-2.2,.3935),(-.4,.406),(1.4,.42),(3,.436),(31,.45)],146.,.4185,haze=.2,mist=.1,
     rugged=.6,treeline=.36,cover=pini,rock=calcare,detail=.7,seed=23)
rilievo('Monte Billiemi',[(-31,.41),(-7,.405),(-5,.392),(-3.6,.3805),(-2.4,.3765),(-1.4,.379),(-.4,.3855),(.6,.394),
      (1.8,.406),(3,.425),(3.6,.436),(31,.45)],162.,.4185,haze=.3,mist=.1,rugged=.75,treeline=.4,cover=pini,
     rock=calcare,detail=.65,seed=31)
rilievo('Monte Gallo',[(-31,.436),(-3,.436),(-1.6,.409),(-.4,.3975),(.6,.391),(1.6,.3885),(2.8,.39),(4.4,.4),(6,.42),
      (7,.436),(31,.45)],178.,.4185,haze=.45,rugged=.6,treeline=.4,cover=pini,rock=calcare,detail=.6,seed=37)


def utveggio(w):
    """The pink castle on the lower spur, between crenellated towers."""
    b,rosa = bd.city_parts(),'ea8f7c'
    b.block(.0,.0,.22*w,w,.5*w,.54*w,rosa)
    for x,h,l in ((-.42*w,.66*w,.22*w),(.4*w,.6*w,.22*w),(-.06*w,.86*w,.3*w)):
        b.block(x,-.16*w,h/2,l,l,h,rosa)
        for s in (-1,0,1):
            b.block(x+.38*l*s,-.16*w-.4*l,h+.025*w,.2*l,.2*l,.05*w,rosa)
    for z in (.12,.28,.42):
        for i in range(9):
            bd._pane(b,.0,.0,0,.276*w,(i-4)*.105*w,z*w,.045*w,.08*w,'cool' if (i+round(9*z))%3 else 'amber')
    return b


def monreale(w):
    """The two unequal towers and the long roof of the cathedral above the hill town."""
    b,stone = bd.city_parts(),'dfbd8a'
    b.block(.0,.0,.1*w,.8*w,.34*w,.44*w,stone)
    frieze(b,.0,.0,[(.32*w,.84*w,.38*w),(.45*w,.8*w,.02*w)],'a9583f')
    b.block(.34*w,.0,.16*w,.26*w,.44*w,.5*w,stone)
    frieze(b,.34*w,.0,[(.41*w,.3*w,.48*w),(.5*w,.02*w,.44*w)],'a9583f')
    for y,h in ((-.16*w,.72*w),(.16*w,.56*w)):
        b.block(-.44*w,y,h/2-.06*w,.19*w,.19*w,h+.12*w,'e8cb98')
    return b


def paese(place,u,t,wide,n):
    """Small houses that follow the slope around a point."""
    b = bd.city_parts()
    x,d,z = place.slope(u,t)
    for i in range(n):
        p,q,r = place.slope(u+rng.gauss(0.,.42)*wide,t+rng.uniform(-.13,.13))
        l,h = rng.uniform(.3,.5),rng.uniform(.26,.44)
        p,q,r = p-x,q-.15-d,r-z
        b.block(p,q,r+h/2-.15,l,.34,h+.3,rng.choice(('f0dfc2','e6c79c','dfb98c','f5ead6')))
        frieze(b,p,q,[(r+h,1.12*l,.4),(r+h+.1,.8*l,.02)],'b5694a')
    return b,x,d,z


x,d,z = pellegrino.slope(7.55,.03)
bd.put(utveggio(1.7),'Castello Utveggio',x,d-.2,z-.12,.1,haze=.05,flood=.4,paint=True)
b,x,d,z = paese(caputo,-15.2,.4,2.6,54)
bd.put(b,'Monreale • paese',x,d,z,haze=.12,flood=.15,paint=True)
x,d,z = caputo.slope(-15.4,.3)
bd.put(monreale(1.9),'Monreale • duomo',x,d-.3,z-.06,.15,haze=.1,flood=.45,paint=True)
for u,top,ship,turn,name in ((16.6,.4335,bd.ship(8.4,'cruise',hull='f4f4f0'),.16,'Nave da crociera'),
                             (12.6,.423,bd.ship(4.6,'cargo',hull='7a3b30'),-.2,'Mercantile'),
                             (18.6,.4125,bd.ship(4.4,'ferry',hull='2f5f86'),2.9,'Traghetto'),
                             (21.2,.419,bd.ship(1.5,'sail'),.5,'Vela'),
                             (16.2,.4075,bd.ship(1.2,'sail'),-.4,'Vela al largo')):
    sea.put(ship,*sea.spot(u,top),turn,name=name,haze=.1)
for i,(u,h) in enumerate(((10.6,2.7),(11.8,3.2),(19.7,2.6))):
    d = far_edge(u)-1.2
    x = u/town.lens.scale(d)
    bd.put(bd.crane(h,'slewing' if i<2 else 'harbour',tone=('d07a34','d9a441','4f86a8')[i],raised=i==2),
           f'Cantieri Navali • gru {i+1}',x,d,town.ground(x,d)-.1,.4-.5*i,haze=.14,flood=.25)
