"""Milano • across the marble paving to the Duomo and the Galleria.

Keep the cathedral in the light and let the lanterns of the colonnades
come on below it. The two arms of the arcade share a continuous vault.
"""
from math import radians, tau, atan2, hypot
from random import Random
from city_districts import District, ridge
from city_plots import fit_plot
from city_kit import city_bond, roof_light, roof_trim
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers, tricolour
from hillside import aim_camera, color

rise_angle = 11.6
eye = 211.5
aim_camera(xyz(0,-eye*cos(radians(rise_angle)),4.208+eye*sin(radians(rise_angle))),
           rise_angle,394)
axis = -.309
co, si = cos(axis), sin(axis)
draw = Random(1386)
uniform, pick = draw.uniform, draw.choice


def plan(u,y):
    return u*co-y*si+1.03, u*si+y*co-.38


def set_down(body, name, u=0, y=0, z=0, rot=0):
    return body.draw(name,*plan(u,y),z,axis+rot)


group('11  •  Marmi di Candoglia')
for name,light,deep,grain in [
    ('Candoglia','ffe8d8','c6afa8',(4.61,3.95,9.46)),
    ('Tracery','fff7e5','e3d2bf',(5.16,5.17,8.05)),
    ('Jamb','ebd1ba','ba8c74',(6.313,6.261,4.186)),
    ('Pink granite','cdb9ad','897868',(1.81,2.101,3.06)),
    ('Stone terrace','f3e2ce','aca49b',(8.62,4.516,3.621)),
    ('Arcade stucco','ffc685','ac7646',(3.113,3.123,5.17)),
    ('Milan porticoes','f0d491','af8158',(1.812,1.878,4.491)),
]:
    surface(name,light,.59,texture=(deep,grain,.013))
surface('Madonnina gold','fcc248',.291,.765,('ba7925',(6,6,6),.005))
surface('Bronzo verde','497163',.369,.55,('1e413e',(4.241,7.41,6.77),.011))
surface('Verdigris','6c9080',.411,.476,('395347',(9.121,4.34,3.283),.016))
surface('Indigo glass','263e6a',.356,.423,('0b1f3a',(3.714,5.75,11.121),.009),.09)
surface('Carmine glass','b4442f',.376,.239,('6b2128',(4.211,7.31,3.81),.006),.537)
surface('Blue glass','4167aa',.374,.362,('384572',(5.251,6.423,3.77),.006),.541)
marble,lace,sand = 'Candoglia','Tracery','Jamb'
step,deck = 'Pink granite','Stone terrace'
bronze, patina, gold = 'Bronzo verde','Verdigris','Madonnina gold'
glass, red, blue = 'Indigo glass','Carmine glass','Blue glass'


def crest(b, u, v, z, h, mat=lace, detail=False):
    # A gilded spear at the apex is only on the figure on the highest spire.
    b.vertical(u,v,z,z+h*.636,h*.207,mat,h*.122,7)
    b.vertical(u,v,z+h*.591,z+h*.804,h*.144,mat,h*.196,7)
    b.vertical(u,v,z+h*.802,z+h,h*.09,mat,h*.097,7)
    if detail:
        b.tube((u-.146*h,v,z+.71*h),(u-.319*h,v-.061*h,z+.632*h),.048*h,mat,n=5)
        b.tube((u+.151*h,v,z+.71*h),(u+.326*h,v-.066*h,z+.91*h),.041*h,mat,n=5)
        b.tube((u+.309*h,v,z+.526*h),(u+.311*h,v,z+1.226*h),.018*h,mat,n=5)


def pinnacle(b, u, v, z, h, r, detail=False):
    # Octagonal shoulders over the square buttress. Alternate the faceted
    # profiles so they catch separate streaks of light at grazing angles.
    lathe(b,u,v,[(z,r*1.166),(z+.09*h,r),(z+.44*h,r*.81),
                 (z+.479*h,r*.98),(z+.54*h,r*.681),(z+.936*h,r*.078)],marble,8,pi/8)
    b.vertical(u,v,z+.916*h,z+.973*h,r*.24,lace,r*.116,n=5)
    if h>1.471:
        crest(b,u,v,z+.914*h,h*.128,lace)
    if detail:
        for j in range(4):
            a = j*pi/2+pi/4
            k,l = cos(a)*r,sin(a)*r
            b.tube((u+k,v+l,z+.041*h),(u+.87*k,v+.87*l,z+.471*h),.183*r,lace,.101*r,5)
            b.vertical(u+k*.873,v+l*.873,z+.452*h,z+.656*h,.222*r,lace,.04*r,5)
            # Recessed lancets shade the miniature fenestration of the finial.
            x,y = cos(a+pi/4),sin(a+pi/4)
            b.tube((u+x*.951*r,v+y*.951*r,z+.149*h),(u+x*.833*r,v+y*.833*r,z+.39*h),
                   r*.167,sand,r*.112,n=4)
        for j in range(4):
            t = j/4.
            b.vertical(u,v,z+h*(.537+t*.335),z+h*(.563+t*.335),
                       r*(.819-.483*t),lace,n=8)


def lance(b,u,v,z,w,h,mat,rise=None,trim=None,count=4):
    # Two mirror arcs meet in a sharp point, with the lower tangent vertical.
    r = w*.5
    rise = rise or min(w*.821,h*.54)
    def outline(offset):
        profile = [(u-r-offset,z),(u+r+offset,z)]
        for i in range(count*2+1):
            t = 1-abs(i-count)/count
            dx = (r+offset)*(1-.677*t*t-.323*t**4)
            profile.append((u+(dx if i<=count else -dx),z+h-rise+t*(rise+offset)))
        return profile
    line = outline(0)
    b.add([(x,v,y) for x,y in line],[tuple(range(len(line)))],mat)
    if trim:
        # A light-coloured masonry reveal surrounds the stained glass.
        points = [(x,v-d,y) for d,shape in ((.007,line),(.064,outline(trim))) for x,y in shape]
        n = len(line)
        b.add(points,[(j,j+1,j+n+1,j+n) for j in range(1,n-1)]+[(n-1,0,n,n*2-1)],lace)


def rosette(b,u,v,z,r,petals=6):
    b.tube((u,v,z),(u,v-.049,z),r,marble,n=16)
    b.tube((u,v-.05,z),(u,v-.062,z),r*.821,glass,n=16)
    for k in range(petals):
        a = tau*k/petals
        x,y = u+r*.525*cos(a),z+r*.525*sin(a)
        b.tube((x,v-.063,y),(x,v-.071,y),r*.173,[red,lace,blue][k%3],n=6)
    b.tube((u,v-.071,z),(u,v-.076,z),r*.267,gold,n=8)


def tracery(b,u,v,z,w,h,n,deep=False):
    rise = w*.798
    lance(b,u,v-.013,z,w,h,glass,rise,w*.116,7)
    b.block(u,v-.077,z-.021,w*1.314,.178,.096,lace)
    for s in [-1,1]:
        b.block(u+s*w*.549,v-.067,z+.491*(h-rise),w*.092,.15,h-rise,marble)
        b.block(u+s*w*.571,v-.081,z+h-rise,.19*w,.213,.132*w,lace)
        if deep:
            pinnacle(b,u+s*w*.633,v-.107,z+h-rise,.93*w,w*.071)
    rosette(b,u,v-.045,z+h-.423*rise,.212*w)
    for j in range(n):
        x,pitch = u+w*((j+.5)/n-.5),w/n
        height = h-rise+w*(.096 if j in (0,n-1) else .142)
        lance(b,x,v-.044,z+.033,pitch*.778,height,[blue,red,blue,glass,red][j%5],
              min(pitch*.869,w*.268),pitch*.061,3)
        if j:
            b.block(x-.499*pitch,v-.081,z+.5*height,.039,.067,height,lace)
    if deep:
        for j in range(1,6):
            b.block(u,v-.091,z+(h-rise)*j/6,w,.029,.014,'684637')


def gate(b,x,v,w,h,detail=False):
    # Bronze doors set between two paired shafts and a broken pediment.
    z = .297
    b.block(x,v-.023,z+h/2,w+.128,.089,h+.101,'reveal')
    b.block(x,v-.074,z+h/2,w,.113,h,bronze)
    for j in range(2):
        for k in range(4):
            u = x+(j-.5)*w*.491
            b.block(u,v-.132,z+h*(k+.5)/4,.429*w,.056,.218*h,patina)
            b.block(u,v-.164,z+h*(k+.5)/4,.356*w,.036,.179*h,bronze)
            b.vertical(u,v-.183,z+h*(k+.231)/4,z+h*(k+.757)/4,
                       w*.076,patina,.04*w,6)
    for s in (-1,1):
        for i in range(2):
            u = x+s*(w*.5+.086+.115*i)
            b.vertical(u,v-.121,z,z+h,.058,marble,.056,n=7)
            b.block(u,v-.121,z+.04*h,.144,.241,.154,sand)
            b.block(u,v-.131,z+h-.067,.156,.263,.172,lace)
        b.tube((x+.024*s,v-.203,z+h+w*.379),(x+s*(w*.5+.247),v-.203,z+h+.141),
               .063,marble,n=5)
        pinnacle(b,x+s*(w*.5+.211),v-.121,z+h+.184,.538,.053)
    b.block(x,v-.118,z+h+.084,w+.578,.311,.138,lace)
    polygon(b,[(x-.493*w,z+h+.149),(x+.493*w,z+h+.149),(x,z+h+.362*w)],v-.152,.162,sand)
    if detail:
        crest(b,x,v-.194,z+h+.296*w,.23)
        for s in [-1,1]:
            lamp('Sacristy • glow',xyz(*plan(x+.547*w*s,v-.876),.526),5.37,.527,
                 'ffc885',xyz(*plan(x+s*.61*w,v),1.744))


face_y = -6.021
church = city_parts()
for j in range(5):
    church.block(0,-3.881+.128*j,.028+.058*j,9.787-.156*j,6.848,.062,step)
church.block(0,2.502,.135,8.765,17.74,.284,step)
# Nave, double aisles and stepped parapets. A separate west gable follows
# the shallow profile of the Duomo instead of a triangular church front.
for j in range(3):
    half = [4.082,2.524,1.058][j]
    h = [3.215,4.217,5.155][j]
    church.block(0,2.152,h/2,half*2,16.29,h,marble)
    church.block(0,2.152,h-.135,2*half+.145,16.37,.097,sand)
    church.block(0,2.152,h,2*half+.246,16.481,.106,lace)
    frieze(church,0,2.152,[(h+.053,half*2+.055,16.4),(h+.493,half*2-1.782,16.26)],deck)
for s in (-1,1):
    church.block(s*3.588,4.327,1.954,4.334,4.942,3.91,marble)
    frieze(church,s*3.586,4.327,[(3.84,4.47,5.127),(4.56,4.266,2.041)],deck)
church.vertical(0,9.223,.061,4.146,2.45,marble,n=10)

def crown_z(t):
    return 6.736-.461*abs(t)

polygon(church,[(-4.157,.199),(4.157,.199),(4.157,crown_z(4.157)),(0,6.736),
                (-4.157,crown_z(4.157))],face_y,.482,marble)
for ss in [-1,1]:
    for q,h,m in [(0,.082,lace),(-.134,.046,sand),(-.196,.033,lace)]:
        church.tube((0,face_y-.11,6.734+q),(ss*4.285,face_y-.11,crown_z(4.285)+q),h,m,n=6)
    for j in range(22):
        u = ss*(.111+j*.19)
        crown = crown_z(u)
        church.vertical(u,face_y-.076,crown-.345,crown+.29,.039,lace,.032,5)
        church.vertical(u,face_y-.083,crown+.22,crown+(.553 if j%2 else .453),
                        .061,lace,.009,n=6)
        if j%3==0:
            crest(church,u,face_y-.226,crown-.527,.268)
gate(church,0,face_y,1.113,1.562,True)
tracery(church,0,face_y,3.532,1.337,2.624,4,True)
arch(church,0,face_y-.03,2.547,1.012,.735,.405,glass)
archivolt(church,0,face_y-.193,2.877,.51,.404,.083,.214,lace)
for x in [-.342,-.171,0,.171,.342]:
    church.block(x,face_y-.119,2.811,.047,.19,.478,lace)
for s in [-1,1]:
    for u in [1.816,3.317]:
        inner = u<2
        gate(church,s*u,face_y,.686 if inner else .629,1.099 if inner else .984)
        tracery(church,s*u,face_y,2.219 if inner else 2.04,.777,1.552 if inner else 1.464,3)
        if inner:
            tracery(church,s*u,face_y,4.046,.742,1.233,3)
        else:
            rosette(church,s*u,face_y-.091,4.108,.293)
    for i,u in enumerate([1.065,2.581,4.071]):
        x,z = s*u,crown_z(u)
        church.block(x,face_y-.112,z*.5,.274,.647,z,marble)
        church.block(x,face_y-.39,z*.5,.127,.263,z,lace)
        for k in [-1,1]:
            pillar = x+k*.141
            church.vertical(pillar,face_y-.327,.121,z,.051,lace,n=6)
            pinnacle(church,pillar,face_y-.36,z-.374,.933,.06)
        for zz in [.486,1.768,3.359,z-.692,z-.21]:
            church.block(x,face_y-.278,zz,.469,.647,.089,lace)
            frieze(church,x,face_y-.446,[(zz-.084,.251,.237),(zz,.381,.365)],sand)
            if zz<z-1:
                crest(church,x,face_y-.559,zz+.039,.364)
                pinnacle(church,x,face_y-.562,zz+.529,.42,.115)
        pinnacle(church,x,face_y-.127,z-.116,2.051-i*.11,.212,True)
set_down(church,'Duomo • west front and bronze doors')


# The screen of flying buttresses is open, including the gaps to the higher
# aisles. The side lighting and orbiting camera can see through them.
for sign in [-1,1]:
    wing = city_parts()
    for j in range(11):
        y = -5.684+j*1.478
        outcrop = 1.644 if 6<=j<=8 else 0.
        x = sign*(4.097+outcrop)
        z = 3.96 if outcrop else 3.18
        wing.block(x,y,z/2,.397,.313,z,marble)
        for height in [.571,1.854,z-.291,z]:
            wing.block(x,y,height,.562,.427,.088,lace)
        for i in range(3):
            r = 4.113-i*1.533
            zz = z+.092 if not i else 4.271+(i-1)*.983
            if i==0:
                r += outcrop
            u = sign*r
            pinnacle(wing,u,y,zz-.047,1.592+(2-i)*.249,.177,j in (0,2,4,6,8))
            if i==2 or outcrop and not i:
                continue
            k = sign*(r-1.527)
            for lift,rad in [(.24,.087),(.68,.063)]:
                wing.tube((u,y,zz+lift),(k,y,zz+1.126+lift),rad,marble,n=6)
            for n in range(1,6):
                t = n/6
                wing.vertical(u+(k-u)*t,y,zz+.233+t*1.13,zz+.694+t*1.13,.047,lace,n=4)
            for s in [-1,1]:
                wing.tube((u,y,zz+.347),(u,y+s*.527,zz+.342),.071,sand,.04,5)
        if j in (6,7,8):
            continue
        facade = city_parts()
        tracery(facade,0,0,.661,.817,2.14,3)
        set_down(facade,'Duomo • side chapels',sign*4.08,y+.729,0,sign*pi/2)
    west = city_parts()
    for i in [-1,0,1]:
        tracery(west,i*.897,0,.682,.686,2.917,2)
    west.block(0,-.103,3.744,3.494,.153,.131,lace)
    for j in range(17):
        x = .196*(j-8)
        west.vertical(x,-.132,3.757,4.192,.026,marble,n=4)
        if j%4==0:
            pinnacle(west,x,-.129,4.158,1.216,.129)
    set_down(west,'Duomo • end of transept',sign*5.742,4.332,0,sign*pi/2)
    set_down(wing,'Duomo • flying buttresses')
    for j,y in enumerate([-5.882,-3.01,.21,2.824,5.734]):
        lamp('Candoglia • amber wash',xyz(*plan(sign*(4.78 if j<3 else 6.86),y),.419),
             8.249,.921,'ffce98',xyz(*plan(sign*(4.1 if j<3 else 5.533),y),2.853))
    for x in [1.191,2.492,4.316]:
        lamp('Duomo • west wash',xyz(*plan(x*sign,-7.986),.419),
             17.42,1.146,'ffddad',xyz(*plan(x*sign,-6.327),4.175))

top = city_parts()
crossing = 4.418
def drum(z,r,h,mat,points=8):
    top.vertical(0,crossing,z,z+h,r,mat,n=points)

for z,r,h,m in [(4.841,2.077,.51,marble),(5.274,2.235,.143,lace),
                (5.387,1.81,1.214,sand),(6.535,2.047,.16,lace),
                (7.032,1.623,.154,marble),(7.628,1.167,.157,lace),
                (8.345,.841,.107,sand)]:
    drum(z,r,h,m,16)
lathe(top,0,crossing,[(6.64,1.931),(7.37,1.393),(7.85,.994),
                      (8.382,.695),(9.036,.537),(10.102,.331),(10.89,.121)],marble,16)
for j in range(16):
    a = j*tau/16
    u,v = cos(a),sin(a)
    def point(r,z):
        return u*r,crossing+v*r,z
    for r,d,z,h,mat in [(2.022,.094,4.86,1.901,lace),(1.48,.06,6.354,1.143,marble),
                        (.81,.058,7.66,.949,sand)]:
        top.vertical(r*u,crossing+r*v,z,z+h,d,mat,n=6)
    top.tube(point(1.837,5.612),point(1.806,6.285),.127,
             blue if j%2 else red,.061,6)
    for lo,hi in zip([(2.041,6.736),(1.506,7.452),(.842,8.442)],
                     [(1.506,7.452),(.842,8.442),(.427,9.644)]):
        top.tube(point(*lo),point(*hi),.053,lace,n=5)
    if j%2:
        pinnacle(top,u*2.032,crossing+v*2.032,6.528,1.922,.206,True)
        pinnacle(top,u*1.376,crossing+v*1.376,7.492,1.698,.128)
        pinnacle(top,u*.766,crossing+v*.766,8.375,1.14,.107)
        top.tube(point(.55,8.921),point(.209,10.918),.082,lace,.044,6)
        top.tube(point(.567,8.941),point(.362,9.794),.061,glass,.036,6)
    else:
        crest(top,u*2.031,crossing+v*2.031,6.788,.294)
for j in range(6):
    drum(9.217+j*.364,.689-j*.086,.077,lace,12)
lathe(top,0,crossing,[(10.825,.234),(10.931,.253),(11.082,.116),(11.218,.172)],marble)
drum(11.205,.169,.118,gold)
crest(top,0,crossing,11.29,.554,gold,True)
for sign in (-1,1):
    top.tube((0,crossing,11.353),(sign*.156,crossing+.026,11.721),.046,gold,.022,6)
    for y in [2.256,5.951]:
        lamp('Lantern • moonlight',xyz(*plan(sign*2.6,y),5.451),42,1.515,'b4cfff',
             xyz(*plan(0,crossing),8.916))
lamp('Madonnina',xyz(*plan(.231,3.294),10.706),6.328,.731,'ffd585',xyz(*plan(0,crossing),11.561))
set_down(top,'Duomo • lantern and Madonnina')
surface('Rosa di Baveno','cdbdb3',.55,texture=('7b726e',(3.753,4.895,5),.016))
grid_mesh('Road bed',40,49,lambda i,j:xyz(-85+4.25*i,-136+j*3.85,-.061),'Rosa di Baveno')


# Return of the transepts, with a separate rose window, blind niches and
# fine cresting on the balustrades. The wide camera sees both returns.
for sign in [-1,1]:
    cross = city_parts()
    u = 4.961*sign
    tracery(cross,u,0,.816,.823,2.39,3)
    for x in [sign*4.355,sign*5.654]:
        cross.block(x,-.071,1.964,.133,.146,3.864,lace)
        pinnacle(cross,x,-.071,3.751,1.713,.162,True)
    cross.block(u,-.094,.545,1.645,.148,.235,step)
    cross.block(u,-.146,3.47,1.602,.189,.109,lace)
    rosette(cross,u,-.099,3.635,.174)
    for j in range(7):
        x = u+(j-3)*.207
        cross.vertical(x,-.073,3.887,4.182,.041,lace,.022,n=5)
        cross.vertical(x,-.073,4.16,4.293,.054,lace,.012,n=5)
    set_down(cross,'Duomo • transept bays',0,1.844)
    jamb = city_parts()
    for j in range(11):
        x = (.161+j*.379)*sign
        height = crown_z(x)
        for k in range(2):
            y = height-.517+k*.241
            jamb.vertical(x,face_y-.16,y,y+.18,.018,sand,n=4)
        for z in [.636,1.861]:
            if abs(x)>.59 and abs(abs(x)-1.816)>.454 and abs(abs(x)-3.317)>.41:
                jamb.vertical(x,face_y-.048,z,z+1.429,.029,lace,n=5)
        if j<3:
            jamb.block(x,face_y-.122,3.341,.391,.16,.062,sand)
    for x in [.671,1.688,2.177,2.843,3.726]:
        jamb.block(x*sign,face_y-.171,1.949,.186,.229,.064,lace)
        crest(jamb,x*sign,face_y-.191,1.979,.186)
    for level in [1.881,3.259]:
        jamb.block(sign*1.795,face_y-.022,level,1.56,.108,.074,lace)
    set_down(jamb,'Duomo • statues beneath canopies')

group('12  •  Galleria Vittorio Emanuele II')
stucco,lit = 'Arcade stucco','Milan porticoes'
surface('Galleria • barrel glass','a7b7c2',.344,.438,('586c82',(1.512,2.461,1.813),.019))
surface('Galleria • wrought iron','394339',.419,.624)
roof, wrought = 'Galleria • barrel glass','Galleria • wrought iron'
panes = ['smoke','honey','cool','curtain','amber','smoke','cool','curtain']


def arcade(b,x,v,pitch,top,ornate=False):
    h = top/4.4
    r = .394*pitch
    arch(b,x,v-.046,.091,.789*pitch,h*1.48,r,pick(panes))
    archivolt(b,x,v-.187,.091+h*1.48-r,r,r,.086,.182,lace if ornate else sand,7)
    b.block(x,v-.065,.067+h*1.48-r,r*2,.093,.052,'iron')
    b.block(x,v-.088,.432*h,.042,.091,.873*h,'iron')
    u = x-.497*pitch
    b.block(u,v-.092,.769*h,.21*pitch,.326,h*1.528,sand)
    b.block(u,v-.137,.217,.311*pitch,.371,.383,marble)
    b.block(u,v-.138,.066+h*1.48-r,.292*pitch,.36,.115,marble)
    if ornate:
        for d in [-.091,.091]:
            b.vertical(u+d,v-.213,.369,.094+h*1.48-r,.064,lace,n=7)
        b.block(x,v-.171,.121+h*1.48,.105,.252,.169,lace)
    for j in range(3):
        z = (1.916+j*.833)*h
        height = (.613 if j!=1 else .551)*h
        if j==2:
            height *= .876
        b.block(x,v-.031,z+.5*height,.457*pitch,.069,height,pick(panes))
        for s in [-1,1]:
            b.block(x+s*.245*pitch,v-.074,z+.5*height,.051,.119,height+.074,marble)
        b.block(x,v-.098,z-.033,.607*pitch,.227,.079,marble)
        if j==0:
            b.block(u,v-.082,z+1.102*h,pitch*.097,.123,2.32*h,lit)
            b.block(x,v-.095,z+height+.079,pitch*.601,.209,.082,marble)
            b.block(x,v-.114,z+.273,.594*pitch,.248,.046,bronze)
            if ornate:
                for k in range(6):
                    b.vertical(x+pitch*.103*(k-2.5),v-.213,z,z+.28,.019,wrought,n=5)
                b.block(x,v-.074,z+.49*height,.025,.062,height,wrought)
                for s in (-1,1):
                    b.tube((x,v-.19,z+height+.192),(x+s*.32*pitch,v-.19,z+height+.082),
                           .043,marble,n=5)


# Weathered rows of terracotta barrel tiles. Use the fall of the roof
# rather than a camera projection so the rows turn at the hip.
tiles = []
for j,(terra,oxide) in enumerate([('e38150','8c4634'),('c2734b','73362a'),('ed9568','a44731'),
                                  ('b77258','7d463b'),('bf6149','87362a'),('865c53','503734')]):
    mat = city_bond(surface('Coppi '+str(j),terra,.677,
                            texture=(oxide,(4.61,4.64,3.58),.017)))
    tile = mat.node_tree.nodes['Brick Texture']
    tile.inputs['Row Height'].default_value = .086
    tile.inputs['Brick Width'].default_value = .231
    tile.inputs['Mortar'].default_value = color('654e48')
    tile.inputs['Mortar Size'].default_value = .008
    tile.inputs['Color2'].default_value = color('c79c89')
    tiles.append(mat)


def block(label,u,d,bearing,bays,pitch,depth,top,ornate=False):
    p = city_parts()
    w = bays*pitch
    p.block(0,depth/2,top/2,w,depth,top+.12,stucco if ornate else lit)
    for j in range(bays):
        x = (j+.5)*pitch-w*.5
        arcade(p,x,0,pitch,top,ornate)
    for z,height,reach,m in [(.081,.125,.112,step),(.379,.113,.218,marble),
                             (.402,.083,.136,sand),(.951,.11,.191,marble),
                             (.973,.068,.19,sand),(.995,.153,.274,lace)]:
        p.block(0,depth*.5,top*z,w+reach,depth+2*reach,height,m)
    for j in range(3*bays):
        p.block((j+.5)*pitch/3-w*.5,-.131,.942*top,.134,.236,.177,sand)
    for s in [-1,1]:
        for j in range(max(2,int(depth))):
            y = (j+.5)*depth/max(2,int(depth))
            for k in range(4):
                z = top*(.18+k*.217)
                p.block(s*(w*.5+.009),y,z,.075,.524,.139*top,marble)
                p.block(s*(w*.5+.051),y,z,.042,.411,.122*top,pick(panes))
                p.block(s*(w*.5+.089),y,z-.062*top,.198,.549,.05,sand)
                p.block(s*(w*.5+.088),y,z+.074*top,.152,.56,.056,lace)
    if abs(bearing)>=1.3:
        # This return is a second street front, seen from behind when
        # looking across the roofs. Keep the shop awnings on their own rails.
        for j in range(bays):
            x = ((bays-1)/2-j)*pitch
            for k in range(4):
                z = (.172+k*.218)*top
                wall = depth+.042
                p.block(x,wall,z,.584,.087,.168*top,deck)
                p.block(x,wall+.042,z,.421,.078,.149*top,pick(panes))
                p.block(x,wall+.066,z,.033,.091,.149*top,'linen')
                for side in (-1,1):
                    p.block(x+side*.32,wall+.052,z,.123,.062,.138*top,'bottle')
                p.block(x,wall+.092,z-.086*top,.631,.337,.066,sand)
                if k==1 and j%3==1:
                    p.block(x,wall+.114,z-.062*top,.867,.459,.068,marble)
                    p.block(x,wall+.316,z-.027,.872,.079,.047,wrought)
                    for delta in range(7):
                        p.block(x+(delta-3)*.141,wall+.316,z-.031*top,.034,.045,.067*top,wrought)
                if k==0:
                    p.block(x,wall+.117,z+.074*top,1.018,.534,.117,
                            '8b3432' if j%6<3 else 'cream')
    set_down(p,label,u,d,0,bearing)

    # A continuous pitched roof over each arcade. Treat the long returns
    # as a single building rather than capping the individual shop bays.
    p = city_parts()
    eave = top+.064
    ridge = eave+depth*(.19 if ornate else .161)
    span = w-min(.58*w,.654*depth)
    rows = [(eave,w+.32,depth+.559),(ridge,span,.086)]
    finish = pick(tiles)
    frieze(p,0,0,rows,finish)
    roof_trim(p,rows,1.21,finish)
    for side in (-1,1):
        y = side*rows[0][2]*.5
        p.tube((-w*.5,y,eave),(w*.5,y,eave),.046,bronze,n=6)
        n = max(1,round(span/2.75))
        for i in range(n):
            x = ((i+.5)/n-.5)*span
            roof_light(p,x,(y,eave),(side*.043,ridge),1.275,bronze,'cool')
        # Two short flues pass through a shared cap just below the ridge.
        x = side*span*.394
        y = side*depth*.096
        z = ridge+(.19 if side>0 else .094)
        p.block(x,y,z-.336,.385,.339,.672,'brick')
        p.block(x,y,z,.462,.421,.074,marble)
        for dx in (-.089,.089):
            p.vertical(x+dx,y,z,z+.147,.076,finish,n=7)
            p.vertical(x+dx,y,z+.145,z+.18,.088,bronze,n=7)
    set_down(p,label+' • coppi',u-sin(bearing)*depth/2,d+cos(bearing)*depth/2,0,bearing)


arch_x, arch_y, arch_a = -6.9,-9.677,1.372
def entrance(x,v):
    return arch_x+x*cos(arch_a)-v*sin(arch_a),arch_y+x*sin(arch_a)+v*cos(arch_a)


for s,bays in [(-1,7),(1,4)]:
    block('Galleria • wings',*entrance(s*(2.806+bays*.5215),.363),
          arch_a,bays,1.043,5.573,4.76,True)

# A glazed triumphal arch opens onto the iron nave. The tiny curved
# panes and the reliefs sit at different depths from the masonry face.
portal = city_parts()
portal.block(0,1.752,2.915,5.756,3.528,5.938,lit)
arch(portal,0,-.018,.031,3.317,4.629,1.659,'343336',24)
archivolt(portal,0,-.265,3.001,1.682,1.682,.18,.31,marble,24)
archivolt(portal,0,-.289,3.001,1.61,1.61,.049,.329,wrought,24)
arch(portal,0,-.043,2.968,3.157,1.582,1.578,roof,24)
for r in [.538,1.043,1.436]:
    archivolt(portal,0,-.117,2.986,r,r,.029,.087,wrought,18)
for k in range(15):
    a = (k+1)*pi/16.
    portal.tube((0,-.118,2.993),(1.553*cos(a),-.118,2.993+1.553*sin(a)),.013,wrought,n=4)
for k in range(7):
    u = (k-3)*.404
    portal.block(u,-.094,.863,.32,.091,1.514,pick(['honey','smoke','amber','curtain']))
for k in range(4):
    portal.block((k-1.5)*.69,-.082,2.261,.432,.083,.54,'honey')
for s in [-1,1]:
    portal.block(s*2.312,-.053,2.523,1.218,.16,5.158,stucco)
    for k in range(3):
        z = k*1.274+.914
        portal.block(s*2.347,-.156,z,.394,.091,.764,pick(panes))
    for u in [1.984,2.681]:
        portal.block(s*u,-.201,.236,.506,.476,.423,step)
        portal.vertical(s*u,-.239,.396,2.989,.17,marble,.142,n=10)
        portal.block(s*u,-.221,3.014,.404,.524,.197,lace)
        portal.vertical(s*u,-.239,3.061,4.932,.134,marble,.122,n=10)
        portal.block(s*u,-.251,4.963,.369,.449,.186,lace)
        crest(portal,s*u,-.153,5.506,.489)
    for y in [-.562,-.97]:
        lamp('Galleria • marquee',xyz(*plan(*entrance(s*2.128,y)),.591),11,.778,
             'ffce7b',xyz(*plan(*entrance(s*1.996,-.369)),2.671))
for z,w,h,m in [(3.036,5.996,.118,marble),(5.055,5.998,.104,sand),(5.223,6.091,.181,marble),
                (5.425,6.142,.128,lace),(5.569,5.897,.193,sand),(5.828,5.93,.168,marble)]:
    portal.block(0,0,z,w,.528,h,m)
for j in range(27):
    portal.block(.22*(j-13),-.283,5.324,.085,.227,.136,sand)
for j in range(6):
    x = (j-2.5)*.699
    portal.block(x,-.181,5.653,.499,.211,.102,gold)

# The vault is capped with a glass dome on an octagonal base.
for k in range(18):
    a,c = k*pi/18,(k+1)*pi/18
    portal.add([(1.834*cos(t),v,5.11+1.008*sin(t)) for t,v in [(a,.381),(a,9.82),
                (c,9.82),(c,.381)]],[(3,2,1,0)],roof)
    portal.tube((1.836*cos(a),.43,5.146+1.012*sin(a)),
                (1.836*cos(a),9.75,5.146+1.012*sin(a)),.027,wrought,n=5)
for j in range(10):
    archivolt(portal,0,.266+j*.918,5.092,1.858,1.061,.034,.12,wrought,18)
portal.vertical(0,10.558,.1,5.796,2.694,lit,n=8)
dome = [(5.746,2.773),(6.249,2.622),(6.896,2.111),(7.357,1.427),(7.624,.48)]
lathe(portal,0,10.558,dome,roof,32)
for k in range(24):
    a = k*tau/24
    for j in range(len(dome)-1):
        portal.tube(*[((r+.043)*cos(a),10.558+(r+.043)*sin(a),z+.018)
                     for z,r in dome[j:j+2]],.039,wrought,n=5)
for z,r in dome[:-1]:
    portal.vertical(0,10.558,z,z+.043,r+.068,wrought,n=32)
lathe(portal,0,10.558,[(7.534,.436),(7.675,.576),(7.911,.243),(8.224,.039)],wrought,16)
set_down(portal,'Galleria • arch and glass roof',arch_x,arch_y,0,arch_a)

# The arcade across the square is set back far enough for a row of cafés.
# Its roof line steps down into the quieter wings of the Palazzo Reale.
block('Portici • meridionali',10.97,-20.322,-pi*.5,11,1.087,5.83,4.926,True)
block('Portici • terrazza',10.97,-11.619,-pi*.5,5,1.086,5.86,5.124,True)
block('Palazzo Reale',9.125,-3.428,-pi*.5,8,.913,6.695,3.743)
block('Palazzo Reale • corte',9.159,4.071,-pi*.5,8,.921,6.709,3.711)
block('Piazza • prospetto',-8.178,-23.26,pi*.5,6,1.039,6.03,4.617)
block('Piazza • via Torino',2.115,-46.804,pi+.054,13,1.062,5.721,4.692)
block('Piazza • via Orefici',24.824,-45.57,pi+.054,10,1.064,5.715,5.214)

group('13  •  Il salotto')
pavers = city_parts()
surface('Serizzo','94837b',.681,texture=('514b4d',(1.528,5.146,2.18),.021))
pavers.block(.788,-17.441,-.067,17.13,22.271,.104,'Serizzo')


def strip(x1,y1,x2,y2,w,h,m=deck):
    f = w/(2*hypot(x2-x1,y2-y1))
    u,d = (y1-y2)*f,(x2-x1)*f
    pavers.add([(x1-u,y1-d,h),(x2-u,y2-d,h),(x2+u,y2+d,h),(x1+u,y1+d,h)],[(0,1,2,3)],m)


# White marble and dark stone. Thin joints stay in the ground radiance map.
for j in range(7):
    y = -7.762-j*3.279
    strip(-6.57,y,8.28,y,.107,-.009)
    for i in range(5):
        x = -6.242+3.021*i
        if j<6:
            for s in (-1,1):
                strip(x+.119,y-1.624*s-1.651,x+2.923,y+1.624*s-1.651,.141,-.01)
            for k in range(1,5):
                strip(x,y-k*.656,x+3.021,y-k*.656,.023,-.012,'514c4d')
for j in range(6):
    x = -6.242+j*3.021
    strip(x,-7.68,x,-27.476,.126,-.007)
    for s in (-1,1):
        strip(x+.14*s,-7.68,x+.14*s,-27.476,.03,-.008)
    for k in range(7):
        y = -7.762-k*3.279
        pavers.block(x,y,-.023,.432,.436,.04,lace)
        pavers.block(x,y,-.02,.216,.215,.041,'4f4949')
for y in [-7.49,-27.708]:
    strip(-6.342,y,8.912,y,.12,-.006)
set_down(pavers,'Ground cover • Pavé')

# The equestrian monument. Mouldings and two low stone lions balance the
# weight of the bronze. The near foreleg on the horse is raised.
statue = city_parts()
for k in range(6):
    radius = 1.651-.093*k
    statue.vertical(0,0,-.057+k*.061,.006+k*.061,radius,step,n=20)
statue.vertical(0,0,.308,.452,1.144,sand,n=8)
for z,w,d,h,m in [(.56,1.704,1.147,.236,marble),(.791,1.537,1.018,.211,sand),
                   (1.213,1.29,.843,.766,step),(1.649,1.44,1.01,.138,sand),
                   (1.768,1.661,1.119,.112,marble),(1.884,1.445,.996,.127,bronze)]:
    statue.block(0,0,z,w,d,h,m)
for s in [-1,1]:
    statue.block(0,.418*s,1.239,1.008,.079,.513,bronze)
    lathe(statue,.808*s,0,[(.636,.173),(.776,.291),(.947,.231),(1.036,.098)],patina,12,
          stretch=1.411)
    statue.tube((.893*s,0,.851),(1.073*s,0,1.136),.227,patina,.168,n=9)
    statue.tube((1.04*s,0,1.114),(1.249*s,0,1.084),.137,patina,.073,n=8)
    for t in [-1,1]:
        statue.tube((.951*s,.138*t,.732),(1.252*s,.143*t,.633),.08,patina,.06,n=6)
    statue.tube((-.45,.146*s,2.563),(-.383,.14*s,2.24),.104,bronze,.054,n=7)
    statue.tube((-.383,.14*s,2.24),(-.489+s*.072,.147*s,1.935),.058,bronze,.042,n=7)
    mid = (.594,.149*s,2.348) if s<0 else (.401,.127*s,2.231)
    statue.tube((.347,.14*s,2.579),mid,.093,bronze,.055,n=7)
    statue.tube(mid,(mid[0]-.171 if s<0 else .527,mid[1],2.141 if s<0 else 1.927),
                 .054,bronze,.036,n=6)
    statue.tube((-.068,.136*s,2.92),(.051,.25*s,2.669),.106,patina,.074,n=7)
    statue.tube((.051,.25*s,2.669),(-.067,.257*s,2.424),.074,bronze,.052,n=7)
    statue.tube((-.098,.119*s,3.23),(.231,.144*s,3.019),.071,bronze,.048,n=7)
    statue.tube((.231,.144*s,3.019),(.78,.103*s,3.118),.015,gold,n=4)
statue.tube((-.51,0,2.629),(.417,0,2.647),.238,bronze,.224,12)
statue.tube((.291,0,2.611),(.56,0,3.197),.234,bronze,.132,9)
statue.tube((.561,0,3.172),(.817,0,3.018),.146,bronze,.083,9)
statue.tube((-.381,0,2.757),(-.733,0,2.126),.127,bronze,.04,7)
lathe(statue,-.091,0,[(2.698,.269),(2.964,.136),(3.255,.168),(3.344,.083),
                        (3.431,.123),(3.506,.058)],bronze,10)
statue.vertical(-.085,0,3.477,3.557,.146,patina,.072,n=9)
statue.tube((-.203,0,3.254),(-.389,0,2.704),.135,patina,.194,8)
set_down(statue,'Vittorio Emanuele II',.641,-19.113,0,.274)

for s in [-1,1]:
    x = s*5.25
    p = city_parts()
    p.vertical(0,0,-.022,.095,.335,step,.294,n=12)
    lathe(p,0,0,[(.064,.204),(.198,.201),(.226,.161),(.752,.097),(.784,.152),
                   (.806,.106),(.851,.067)],bronze)
    p.vertical(0,0,.77,3.708,.051,'white',.026,8)
    p.vertical(0,0,3.681,3.801,.066,gold,.014,7)
    set_down(p,'Bandiere',x,-12.686)
    tricolour('Il Tricolore',*plan(x,-12.686),3.615,1.167,('13744d','white','c92731'),
               -.552,vertical=True)
    for i in range(4):
        city_lamp(*plan(s*5.653,-9.582-5.305*i),-.012,1.643,power=2.433)
    for i in range(4):
        y = -12.058-3.913*i
        x = s*(6.675 if s<0 else 8.757)
        table = city_parts()
        table.vertical(0,0,-.038,1.02,.028,'timber',n=7)
        table.vertical(0,0,.884,1.097,.756,pick(['f1d391','b2392a','fbf5cc']),.106,10)
        table.vertical(0,0,.764,.892,.757,'linen',n=10)
        for j in range(3):
            xx,yy = .238*cos(tau*j/3),.588*sin(tau*j/3)
            table.vertical(xx,yy,-.026,.216,.032,'iron',n=6)
            table.vertical(xx,yy,.209,.241,.172,'cream',n=9)
            for t in [-1,1]:
                table.vertical(xx+t*.27,yy,-.026,.119,.085,'timber',n=6)
        set_down(table,'Caffè',x,y)
    for j in range(3):
        y = -6.418-9.811*j
        lamp('Portici • floodlights',xyz(*plan(s*5.676,y),1.237),
             22.16,1.546,'ffcc83',xyz(*plan(9.94*s,y),2.451))

garments = ['9b3525','cb7842','376392','f6dfab','35333c','dab58c','377273','7785a0']
palms = (-3.82,1.52,4.19,6.86)
paths = []
for j in range(101):
    x,y = uniform(-5.99,7.801),uniform(-26.657,-7.814)
    if hypot(x-.641,y+19.113)>2.285 and abs(abs(x)-5.528)>.533:
        count = pick([1,1,2,2,3])
        if y< -25.84 and any(abs(x-u)<.88 for u in palms):
            y += 1.1
        X,D = plan(x,y)
        if all(hypot(X-u,D-v)>.36 for u,v,_,_ in paths):
            paths.append((X,D,-.015,count))
strollers('Piazza • passanti',2812,paths,garments,scale=.336)
pigeons = city_parts()
for x,y in [(-1.638,-9.157),(2.461,-13.631),(4.13,-21.173),(-2.734,-14.327)]:
    for j in range(16):
        u,v = x+uniform(-.783,.783),y+uniform(-.394,.394)
        m = pick(['3f4551','545865','858b99','c1bfc3'])
        pigeons.tube((u,v,.02),(u+.019,v+.017,.056),.028,m,.017,n=5)
set_down(pigeons,'Ground cover • stormi')

group('14  •  Dai tetti alle Alpi')
walls = ['f6d18b','e19b6c','d9a470','f0d6aa','ced0a5','eec18b','e2aa82',
         'e1b7a8','cb9382','bc8b69','cream','ochre']
roofing = ['ba6247','bd5e3b','d8734e','9d5338','bf7b5c','8f4935','895447','slate']
for i,(d,alpha) in enumerate([(16.16,.077),(20.98,.167),(27.87,.24),(33.29,.346),
                              (38.61,.431),(44.03,.476)]):
    b = District('Logge • cortili',3282+i,alpha)
    scale = 1.-i*.073
    x = -52.31+uniform(0,2.41)
    while x<53:
        w = uniform(3.864,6.972)*scale
        left,x = x,x+w+uniform(.042,.774)
        y = d+uniform(-.214,.196)+.163*sin(.482*x+.932*i)
        if i==0 and left< -34:
            y += .55
        top = uniform(3.363,5.324)
        storeys = round(top/1.064)
        top *= scale
        if 1<=i<=2 and (left< -6.98 and x>-14.911 or left<11.575 and x>8.785):
            top,storeys = 2.21,2
        depth = uniform(2.932,3.546)*scale
        wall,cover,turn = pick(walls),pick(roofing),uniform(-.169,.151)
        width,depth = fit_plot(w,depth,turn,overhang=.087)
        style = 'hip' if draw.random()<.92 else 'flat'
        rise,stacks = uniform(.547,.931)*scale,draw.randint(1,3)
        # The two larger domes have their own parcels within the blocks.
        if (i==0 and left<16.82 and left+w>12.62 or
                i==3 and left<26.91 and left+w>22.49):
            continue
        b.house(left+.5*w,y,-.071,width,depth,top,storeys,
                wall,cover,turn,style=style,rise=rise,
                bays=round(w*1.03/scale),chimneys=stacks)
    if i<=2:
        for k in range(14):
            u = -34.15+5.182*k+uniform(-1.153,.453)
            height,spread = uniform(2.84,4.71),uniform(.853,1.349)
            if (i==0 and abs(u-28.54)<1.76 or i==2 and
                    (-15<u<-7 or 4.7<u<13 or abs(u+34.33)<2)):
                continue
            city_tree(u,(13.28,18.64,24.35)[i],-.091,height,spread=spread)
    for u,v,w,h in [
            [(-17.58,12.48,1.085,8.316),(-5.48,12.7,2.353,7.033),(28.538,12.48,1.675,7.944)],
            [(14.721,16.16,3.564,8.141),(-23.223,18.54,1.07,8.153)],
            [(5.945,24.25,1.306,7.154),(-34.331,24.25,2.944,8.336)],
            [(-15.775,30.54,1.693,7.473),(24.698,33.29,3.866,7.48)],[],[]][i]:
        b.lantern(u,v,-.071,h,w,'f1d9b6','copper' if w>2 else 'brick',
                  dome=w>2,rot=uniform(-.065,.079))

# A compressed Milan skyline: curtain wall, the curved profile of
# Porta Nuova, and the bracketed top storeys of Torre Velasca.
skyline = District('Milano • orizzonte',327,.245)
steel,mirror,terra = 'd3dbe4','48738b','a36653'
pirelli = city_parts()
for k in range(25):
    z = k*.317
    outline = [(u,v,z+t) for t in [0,.319] for u,v in
               [(-1.149,-.156),(-.623,-.446),(.624,-.446),(1.157,-.156),
                (1.157,.164),(.635,.454),(-.65,.454),(-1.149,.156)]]
    for j in range(8):
        j1 = (j+1)%8
        pirelli.add([outline[t] for t in (j,j1,j1+8,j+8)],[(0,1,2,3)],
                    pick([mirror,'cool','586375']) if j%4!=3 else steel)
    pirelli.block(0,0,z+.229,2.152,.923,.058,steel)
for s in [-1,1]:
    pirelli.block(s*1.136,0,4.014,.136,.476,8.146,steel)
pirelli.block(0,0,7.973,2.524,.867,.112,'white')
skyline.finish(pirelli,-13.031,24.572,-.069,-.428)

nuova = city_parts()
# Close the curved tower around its inner court. Each change of height
# exposes a return wall and a short terrace at the top of the lower bay.
levels = [min(28,int(28-max(0,j-3)*.618)+1) for j in range(12)]


def arc_point(j,r,z):
    a = -pi*.81+pi*.055*j
    return 1.464*r*cos(a),2.324*r*sin(a),z


for k in range(28):
    z = k*.29
    for j,count in enumerate(levels):
        if k>=count:
            continue
        for m,lo,hi in [(pick(['426381','366c82','6497a9',mirror]),0,.243),(steel,.243,.291)]:
            nuova.add([arc_point(t,1,z+v) for t,v in [(j,lo),(j+1,lo),(j+1,hi),(j,hi)]],
                      [(0,1,2,3)],m)
for j,count in enumerate(levels):
    height = count*.29
    nuova.add([arc_point(i,r,z) for z in (0,height)
               for i,r in [(j,1),(j+1,1),(j+1,.31),(j,.31)]],
              [(4,5,6,7),(2,3,7,6)],steel)
    if j==0:
        nuova.add([arc_point(0,r,z) for r,z in [(.31,0),(1,0),(1,height),(.31,height)]],
                  [(0,1,2,3)],mirror)
    next_height = levels[j+1]*.29 if j+1<len(levels) else 0
    if height>next_height:
        nuova.add([arc_point(j+1,r,z) for r,z in
                   [(1,next_height),(.31,next_height),(.31,height),(1,height)]],
                  [(0,1,2,3)],mirror)
lathe(nuova,-.763,-1.443,[(7.647,.427),(8.241,.428),(8.635,.24),(9.927,.04),
                           (10.35,.009)],steel,10)
for k in range(24):
    a = k*1.381
    u,v = -.763+.31*cos(a),-1.443+.31*sin(a)
    nuova.tube((u,v,8.113),(-.763+.034*cos(a+1.44),-1.443+.034*sin(a+1.44),9.659),
               .018,steel,.008,n=4)
skyline.finish(nuova,-9.449,25.236,-.026,-.118)

velasca = city_parts()
velasca.block(0,0,3.107,1.779,1.781,6.25,terra)
velasca.block(0,0,7.722,2.549,2.542,3.019,terra)
frieze(velasca,0,0,[(9.225,2.822,2.822),(9.776,1.373,1.373)],'52403e')
velasca.block(0,0,9.877,.861,.872,.329,terra)
for s in (-1,1):
    for r in (0,1):
        def side(x,y,z):
            return (x,y*s,z) if not r else (y*s,x,z)
        for k in range(-3,4):
            u = k*.288
            velasca.vertical(*side(u,.899,.016),4.864,.041,'c48d6c',n=6)
            velasca.tube(side(u,.899,4.736),side(1.432*u,1.267,6.361),.04,terra,.068,n=6)
            velasca.vertical(*side(1.432*u,1.274,6.299),9.231,.053,'c48d6c',n=6)
        for level in range(24):
            z = .156+level*.376
            for k in range(6):
                u = (k-2.5)*(.407 if level>=17 else .292)
                centre = side(u,1.282 if level>=17 else .902,z)
                dims = (.177,.033) if not r else (.033,.177)
                velasca.block(*centre,*dims,.191,pick(['cool','smoke','cool','curtain']))
skyline.finish(velasca,10.594,24.679,-.078,-.514)

ridge('Brianza',2459,55.83,1.913,.86,.546,('696654','446157'),trees=428)
ridge('Triangolo Lariano',253,65.81,2.133,1.351,.69,('546989','495977'),trees=138)
ridge('Prealpi',1103,76.,.36,1.979,.779,('466386','607394'))
ridge('Alpi',1182,88.,.842,2.654,.789,('a2aac5','5e799a'))

group('15  •  Via Torino')
# The streets meet at an angle behind the Galleria and straighten into
# three avenues at the far side of the piazza.
wing = District('Brera • cortili',2738,.038,spaced_dormers=True)
road,shops = city_parts(),city_parts()
surface('Basalto','776f68',.661,texture=('37383d',(9.49,8.13,3.21),.017))
basalt = 'Basalto'


def city_block(x,d,rotation,w,depth,h,ornate=False):
    wall,finish,rise = pick(walls),pick(tiles),uniform(.838,1.221)
    near = d>-86 and abs(plan(x,d)[0])<36
    wing.house(*plan(x,d),-.086,w-.072,depth,h,round(h/1.128),
               wall,finish,axis+rotation,style='hip',rise=rise,
               bays=round(w*1.066),chimneys=draw.randrange(1,4),
               roof_detail=near,dormers=near and w>6.33)
    if near and w<=6.33:
        eave = h+.008*h/round(h/1.128)
        attic = city_parts()
        roof_light(attic,0,(-.5*depth-.044,eave),(0,eave+rise),1.24,bronze,'cool')
        wing.finish(attic,*plan(x,d),-.086,axis+rotation)
    # From across the street we also see the back windows. Dress this
    # elevation without repeating the shopfront on both sides.
    if rotation<-.75 and d>-89 and x<36:
        b = city_parts()
        n = round(w*.981)
        m = round(h/1.128)
        for j in range(n):
            u = w*((j+.5)/n-.5)
            for level in range(m):
                z = (level+.473)*h/m-.039
                for dy,r,ht,finish in [(.012,.54,.716,'f1d8b7'),
                                      (.027,.392,.59,pick(panes))]:
                    b.add([(u+du,depth*.5+dy,z+dh) for du,dh in
                           [(r/2,-ht/2),(-r/2,-ht/2),(-r/2,ht/2),(r/2,ht/2)]],
                          [(0,1,2,3)],finish)
                if j%3==1 and level == m-2:
                    b.block(u,depth*.5+.086,z-.32,.793,.379,.068,'stone')
                    for k in range(5):
                        b.vertical(u+(k-2)*.161,depth*.5+.246,z-.322,z-.049,.016,'iron',n=4)
                    b.block(u,depth*.5+.246,z-.045,.764,.051,.041,'iron')
        set_down(b,'Finestre • cortile',x,d,0,rotation)
    if not ornate:
        return
    p = city_parts()
    p.block(0,0,.559,w+.011,depth+.089,1.225,step)
    p.block(0,0,1.159,w+.174,depth+.211,.129,sand)
    colour = pick(['bottle','brick','325985','bd6a3d','883137'])
    n = max(1,int(w/1.413))
    for k in range(n):
        u = ((k+.5)/n-.5)*w
        v = -.5*depth
        p.block(u,v-.038,.579,1.091,.121,.894,pick(['honey','cool','curtain','amber']))
        p.block(u,v-.088,.579,.034,.107,.894,'joinery')
        p.block(u,v-.163,.971,1.271,.558,.133,colour)
        p.block(u,v-.426,.926,1.271,.063,.125,'linen')
    set_down(p,'Drogheria',x,d,0,rotation)


for i in [-1,1]:
    for j in range(3):
        x = i*(23.256+8.723*j)
        d0 = -26.554
        while d0 < 7.2+8*j*i*.271:
            w = uniform(5.597,8.616)
            d = d0+w/2
            # The end row meets the first enclosed courtyard.
            if plan(x,d)[1]>10.823:
                break
            city_block(x,d,-i*pi/2,w,5.846,uniform(4.536,6.456),j==0)
            if j==0:
                city_tree(*plan(x-i*4.013,d),-.061,uniform(2.483,3.691),1.334,well=True)
                city_lamp(*plan(x-i*3.988,d+2.456),-.057,1.516,power=1.463)
            d0 += w+.092
        road.block(x-i*4.512,-7.953,-.067,5.848,39.361,.038,basalt)
        road.block(x-i*3.546,-8.373,-.071,1.577,37.032,.122,deck)

for x,d,rot,w,depth,h in [(-11.476,1.114,-.278,9.642,4.318,4.522),
                          (-16.256,-3.537,.049,5.232,4.173,3.732),
                          (-8.243,6.818,.143,4.428,4.614,4.813),
                          (-16.149,-14.371,.012,4.114,5.142,4.791),
                          (-16.394,-23.043,0,4.406,5.921,4.218)]:
    city_block(x,d,rot,w,depth,h,True)
# A small green court on the Via San Raffaele bend.
for j in range(7):
    city_tree(*plan(-15.347+j*.706,5.49+.286*sin(j*2.07)),-.062,uniform(2.601,4.301),1.334)

# Overhead-fed Ventotto with clerestory, wooden drop windows, door
# pockets, bogies, handrails and a single wire contact shoe.
road.block(0,-30.73,-.068,104.04,3.538,.041,basalt)
for j in [-1,1]:
    for s in [-1,1]:
        road.block(0,-30.73+.651*j+.192*s,-.023,104,.038,.026,'iron')
        road.block(0,-30.73+.651*j+.192*s,-.009,104,.018,.017,'zinc')
    road.block(0,-30.73+1.678*j,-.044,104,.062,.047,deck)
    road.block(0,-30.73+2.473*j,-.039,104,1.355,.044,sand)
for j in range(10):
    u = (j-4.65)*9.244
    pole = city_parts()
    pole.vertical(u,-32.593,-.057,1.843,.043,bronze,.028,7)
    pole.tube((u,-32.593,1.769),(u,-29.82,1.769),.024,bronze,n=4)
    pole.tube((u,-32.593,1.158),(u,-30.768,1.769),.019,bronze,n=4)
    for s in (-1,1):
        pole.vertical(u,-30.73+s*.651,1.722,1.813,.041,'iron',n=6)
    set_down(pole,'Linea aerea')
for s in [-1,1]:
    shops.tube((-48,-30.73+s*.651,1.729),(46,-30.73+s*.651,1.729),.011,'iron',n=4)
    for k in range(4):
        city_lamp(*plan(s*(7.678+8.18*k),-28.637),-.016,1.693,power=1.863)

body = city_parts()
yellow = 'f39b27'
body.block(0,0,.132,2.756,.389,.122,'iron')
for z,w,d,h,m in [(.212,3.167,.511,.093,'be6c1f'),(.331,3.135,.518,.195,yellow),
                   (.434,3.124,.515,.044,'663a21'),(.573,3.087,.497,.239,'timber'),
                   (.723,3.14,.536,.087,yellow),(.768,3.258,.591,.041,'6c6051'),
                   (.824,2.336,.39,.106,'6f644e'),(.896,2.382,.412,.037,'zinc')]:
    body.block(0,0,z,w,d,h,m)
for s in (-1,1):
    for j in range(12):
        x = (j-5.5)*.251
        pane = pick(['cool','honey','curtain','smoke'])
        body.block(x,.254*s,.576,.219,.047,.227,pane)
        body.block(x,.268*s,.682,.236,.038,.014,'white')
        if j%11==0:
            body.block(x,.264*s,.371,.213,.053,.281,'75381c')
            body.block(x,.281*s,.416,.141,.046,.133,'smoke')
            for t in [-1,1]:
                body.vertical(x+.117*t,.302*s,.223,.629,.01,gold,n=5)
        if 1<=j<=10:
            body.block(x*.867,.196*s,.824,.153,.024,.055,pick(['honey','smoke']))
    body.block(0,.256*s,.32,1.913,.038,.075,'cream')
    for j in [-1,0,1]:
        body.block(s*1.555,j*.166,.576,.047,.152,.221,'cool')
    body.block(s*1.534,0,.777,.122,.215,.083,'iron')
    body.tube((s*1.564,0,.336),(s*1.631,0,.336),.069,'honey')
    body.block(s*1.601,0,.181,.086,.431,.074,'iron')
    for x in [-.946,-.639,.639,.946]:
        body.tube((x,s*.146,.1035),(x,s*.239,.1035),.095,'iron',n=12)
    body.tube((-.272,.106*s,.911),(.167,.106*s,1.298),.018,'iron',n=5)
    body.tube((.167,.106*s,1.298),(-.214,.155*s,1.71),.017,'iron',n=5)
body.tube((-.214,-.268,1.71),(-.214,.268,1.71),.017,bronze,n=5)
set_down(body,'Carrelli • Ventotto',11.942,-30.079,-.009)

# Lone palm crowns between the tramway and the lighter granite paving.
for x0 in palms:
    palm = city_parts()
    height = uniform(1.874,2.431)
    palm.block(0,0,.101,1.147,1.111,.267,step)
    palm.block(0,0,.228,.976,.951,.041,'earth')
    lathe(palm,0,0,[(.165,.129),(.314,.107),(height-.341,.074),(height,.133)],'timber',10)
    for k in range(20):
        a = k*2.397
        c,s = cos(a),sin(a)
        r = (1.-.73*(k/20)**2)*uniform(.717,1.037)
        level = .268+.031*k
        pts = []
        for t in range(7):
            f = t/6
            z = height+.057+r*(level*f+.816*sin(pi*.865*f)-.973*f)
            x,y = c*r*f,s*r*f
            span = r*(.019+.089*sin(pi*f))
            pts.extend([(x-s*span,y+c*span,z-.031),(x,y,z),(x+s*span,y-c*span,z-.041)])
        palm.add(pts,[(v,v+1,v+4,v+3) for m in range(6) for v in [3*m,3*m+1]],
                 pick(['445d22','608236','364e1e','98a64a','536f29']))
    set_down(palm,'Palme',x0,-26.763)
for x in [-21.,-14.94,-9.622,-6.853,14.344,19.713,22.94,26.67,30.852]:
    city_tree(*plan(x,-28.567),-.024,uniform(2.336,3.641),1.066,well=True)

# The street emerging from behind the two rooflines stays open across
# the bottom of the uncropped composition.
for side in [-1,1]:
    for k in range(4):
        x = 14.112+side*(7.391+9.289*k)
        d = -112.69
        while d<-55:
            w = uniform(5.753,8.764)
            if d+w>-53.31: w = -53.31-d
            city_block(x,d+w/2,-side*pi/2,w,5.615,uniform(3.437,6.316),k==0)
            if k==0 and d>-92:
                city_tree(*plan(x-4.293*side,d+w/2),-.016,uniform(3.11,5.136),1.361,well=True)
                city_lamp(*plan(x-4.506*side,d+w*.766),-.052,1.69,power=1.966)
            d += w+uniform(.091,.472)
        if k>=1:
            city_block(x+5.782*side,-48.771,.065,7.017,4.312,uniform(4.339,6.176),True)
        if abs(x-9.745)>8:
            city_block(x,-39.251,-.076,7.692,6.184,uniform(3.5,5.072),True)
    for j in range(6):
        x = 14.112+side*2.844
        d = -36.341-j*3.586
        city_tree(*plan(x,d),-.026,uniform(2.813,3.426),1.483,well=True)
        if j%2==0:
            city_lamp(*plan(14.112+side*2.3,d-.656),-.037,1.413,power=1.731)
    road.block(14.112+side*3.156,-74.731,-.05,3.037,81.436,.084,step)
    for j in range(11):
        y = -41.448-3.784*j
        if draw.random()<.52:
            continue
        x = 14.112+side*1.097
        shops.block(x,y,.084,.437,1.063,.23,pick(['e9c147','952b2e','334562','6e7277']))
        shops.block(x,y+.036,.259,.421,.657,.169,'cool')
        shops.block(x,y+.036,.329,.394,.564,.051,'stone')
        for sx in [-1,1]:
            for sy in [-1,1]:
                shops.tube((x+.17*sx,y+.326*sy,.055),(x+.238*sx,y+.326*sy,.055),.099,'iron',n=7)
road.block(14.112,-74.731,-.064,3.764,81.436,.043,basalt)
set_down(road,'Ground cover • rotaie')
set_down(shops,'Automobili')
paths = []
for j in range(104):
    x = uniform(-28.641,32.367)
    side = pick([1,-1])
    y = (-27.784 if side>0 else -33.33)+uniform(-1,1)*(.064 if side>0 else .282)
    count = pick([1,1,2,3])
    X,D = plan(x,y)
    if all(hypot(X-u,D-v)>.39 for u,v,_,_ in paths):
        paths.append((X,D,-.015 if side>0 else -.017,count))
strollers('Via Torino • tram',763,paths,garments,scale=.351)
for x in (-3.38,0.,3.52):
    lamp('Duomo • sagrato',xyz(*plan(x,-7.668),.827),
         30.24,2.174,'ffdcb1',xyz(*plan(x,-6.026),3.546))
for d in [-3.113,2.551,6.842]:
    lamp('Duomo • transetto',xyz(*plan(6.325,d),1.337),
         23.6,1.197,'fff1d1',xyz(*plan(4.14,d),3.72))

# Facade light levels rise with twilight. Two colder pools pick out the
# top rows of stonework and keep the filigree legible against the sky.
lamp('Duomo • frontone',xyz(*plan(.561,-9.765),6.078),
     109.54,3.928,'dbe5ff',xyz(*plan(0,-5.823),5.149))
lamp('Duomo • guglie',xyz(*plan(4.83,-.832),7.491),
     107.4,3.976,'badaff',xyz(*plan(2.161,.116),5.491))
lamp('Duomo • guglia maggiore',xyz(*plan(1.03,1.431),9.314),
     33.6,1.796,'ffead1',xyz(*plan(0,crossing),9.638))
for x in [-2.32,2.32]:
    lamp('Piazza • monumento',xyz(*plan(.641+x,-20.116),.286),
         7.5,1.246,'ffb26e',xyz(*plan(.641,-19.113),2.31))
for x in [-3.82,1.52,4.19,6.86]:
    lamp('Public garden • palms',xyz(*plan(x,-26.132),.195),
         2.064,.548,'fce196',xyz(*plan(x,-26.723),1.922))
for x in [4.093,9.931,15.186]:
    lamp('Via Torino • fermata',xyz(*plan(x,-29.761),2.178),
         3.628,1.648,'ffb56d',xyz(*plan(x,-30.728),.883))

