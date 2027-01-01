"""Vila Nova de Gaia from the Douro. A wine quay below the Serra do Pilar.

The church, choir and cloister share an axis above the escarpment. The
quay and the long eaves of the lodges follow the bend of the river. Depths
uphill are compressed, with the bridge entering the scene from Porto. The view
is south-east: lodges and the Avenida climb to the tower on Monte da Virgem on
the right, on the left the gorge leads up to the iron arch of Maria Pia.
"""
from math import atan2, hypot, radians
from random import Random
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from city_districts import District
from hillside import aim_camera, color, foliage, key, moments

pitch = 11.413
distance = 1.967*focus
eye = radians(pitch)
aim_camera(xyz(0,-distance*cos(eye),4.701+distance*sin(eye)),pitch,547)
import backdrop as bd
turn = -.1591
origin = .0,-8.617
waterline = -.691
walk = .476
square = 6.776
summit = -5.837,13.416
axis = .784
radius = 3.991


def rotate(x,d,a,u,v):
    return x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a)


def world(u,v):
    return rotate(*origin,turn,u,v)


def point(u,v,z):
    return xyz(*world(u,v),z)


def place(b,name,u=.0,v=.0,z=.0,a=.0):
    return b.draw(name,*world(u,v),z,a+turn)


def site(u,v):
    return rotate(*summit,axis,u,v)


def convent(b,name,u=.0,v=.0,z=.0,a=.0):
    return place(b,name,*site(u,v),square+z,axis+a)


def panel(b,vs,m):
    b.add(vs,[tuple(range(len(vs)))],m)


def pane(b,x,v,z,w,h,m):
    panel(b,[(x-w*.5,v,z),(x+w*.5,v,z),(x+w*.5,v,z+h),(x-w*.5,v,z+h)],m)


def wire(b,pts,r,m,n=5):
    for p,q in zip(pts,pts[1:]):
        b.tube(p,q,r,m,n=n)


def ease(t):
    t0 = max(.0,min(1.,t))
    return t0*t0*(3.-2.*t0)


def wash(name,p,q,power,size,tint='ffcd8b'):
    ob = lamp(name,point(*p),power,size,tint,point(*q))
    for frame,phase in moments:
        dim = dict(day=.0,night=1.,dawn=.418,evening=.113,dusk=.845)
        key(ob.data,'energy',power*dim[phase],frame)


lime = 'Cal'
ivory = 'Marfim'
granite = 'Granito'
granary = 'Paredes'
setts = 'Calçada'
cornice = 'Cantaria'
band = 'Lioz'
brass = 'Latão'
iron = 'Forjado'
gate = 'Verde'
orange = 'Telha'
gold = 'Âmbar'
vine = 'Videira'
stone = 'Xisto'
steel = 'Gaiola'
surface(lime,'fff6dc',.744,texture=('d4c7b7',(9,7,8),.014))
surface(ivory,'fcdfb5',.756,texture=('be996e',(11,9,7),.014))
city_bond(surface(granite,'b5977e',.771,texture=('6e5e55',(9,11,15),.021)),True)
city_bond(surface(granary,'d8b696',.761,texture=('967762',(11,7,9),.024)),True)
surface(setts,'c9b099',.718,texture=('745951',(21,19,13),.031))
surface(cornice,'a2886d',.77,texture=('655751',(9,11,9),.013))
surface(band,'e2c497',.69,texture=('a38464',(7,9,8),.011))
surface(brass,'e6b44b',.29,.623,('7e451a',(7,11,4),.007))
surface(iron,'463a37',.387,.366,('151c24',(6,5,11),.006))
surface(gate,'436557',.616,texture=('162e23',(14,6,2),.014))
surface(orange,'e77c3d',.678,texture=('a94220',(21,19,4),.016))
surface(gold,'f4ca67',.57,texture=('cc811b',(7,9,11),.011))
surface(vine,'7a8942',.87,texture=('3e4b29',(5,9,7),.021))
surface(stone,'937664',.833,texture=('55493f',(6,3,7),.049))
surface(steel,'5c696c',.473,.54,('273037',(7,9,6),.012))


lens = bd.Lens()
last_row = 132.
air = 6.,.05,last_row,.4
river_bed = lens.recede(2.,waterline,last_row,.4385)
plateau = lens.recede(6.,4.2,last_row,.428)
quay_end = -30.4
gaia = (-6.,-15.6),(6.,-13.1),(18.,-11.),(34.,-9.7),(58.,-9.9),(82.,-11.9),(108.,-16.9),(126.,-23.)
porto = (-6.,-33.),(6.,-25.3),(18.,-20.6),(34.,-17.3),(58.,-14.7),(82.,-15.2),(108.,-19.3),(126.,-25.)


def between(d,points):
    """Follow a bank, given as (depth, metres from the centre of the frame)."""
    for (a,u),(b,v) in zip(points,points[1:]):
        if d<b:
            return u+(v-u)*ease((d-a)/(b-a))
    return points[-1][1]


def ashore(x,d):
    """Distance from the river upstream, in frame metres. Negative on the water."""
    u = x*lens.scale(d)
    return max(u-between(d,gaia),between(d,porto)-u)


def terrain(x,d):
    """The gorge of the Douro, and the plateau that rises towards Santo Ovídio."""
    rise = sum(h*exp(-((x-a)/r)**2-((d-b)/q)**2) for a,b,r,q,h in
               ((47.,104.,30.,42.,2.9),(-15.,48.,11.,19.,1.7),(-61.,62.,20.,44.,2.3)))
    low = river_bed(d)
    away = ashore(x,d)
    return low-.7*ease(-away/.7)+(plateau(d)+rise-low)*ease(away/2.9)


def grade(u,v):
    ripple = (.253*sin(.515*u+.196*v)+.143*sin(.971*u-.387*v)
              +.071*cos(2.17*u+.733*v))
    crest = (3.763+1.381*sin(.163*u-.619)+.91*cos(.651*v+.277*u)
             +.891*sin(.077*u+.319*v)+ripple)
    near = walk+ease((v-7.716)/6.119)*crest
    # The terrace garden runs on into the slopes behind it, and down to the gorge.
    far = max(ease((v-10.7)/4.1),ease((-17.9-u)/4.3)*ease((v-7.9)/2.7))
    return near+far*(terrain(*world(u,v))-near)


def landscape():
    group('06  •  Rio Douro')
    # The river continues to the bottom of the tall frame with orbit guard.
    def wave(i,j):
        d = -168.117+j*.308
        x = (i-107)/107.*(lens.reach(d)+2.+.05*max(.0,-d))
        a = .679*cos(.673*d+.277*x)+.49*sin(.313*x-.487*d)
        swell = .024*cos(.934*d-.247*x+a)+.023*sin(1.777*d+.413*x+a)
        ripple = .014*cos(4.57*d+.641*x+.637*a)+.009*sin(6.911*d-1.771*x)
        return xyz(x,d,river_bed(d)+swell+ripple)
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .026
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .163
    grid_mesh('Douro',214,568,wave,'Fjord')
    def upstream(i,j):
        d = 6.827+j*.37+.0031*j*j
        x = (-26.+i*.43)/lens.scale(d)
        swell = (.021*cos(.934*d-.247*x)+.019*sin(1.777*d+.413*x))*exp(-.03*d)
        return xyz(x,d,river_bed(d)+swell)
    grid_mesh('Douro • montante',44,146,upstream,'Fjord')
    def land(i,j):
        u,v = quay_end+.017+i*.583,1.173+.487*j
        return point(u,v,grade(u,v))
    grid_mesh('Almada • hillside',201,34,land,vine)
    def slope(i,j):
        u = -27.5+i*.5
        # Behind the terrace garden on this side of the river, from the frame's edge on the other.
        first = -7.+(12.9-.33*u)*ease((u+23.)/4.)
        d = first+(last_row+.6-first)*(j/90.)**1.2
        x = u/lens.scale(d)
        return xyz(x,d,terrain(x,d)-.16)
    grid_mesh('Almada • hillside',110,90,slope,bd._matter('66793f',air,.1,shade=.6,grain=1.1))
    # The river road at the foot of the Fontainhas cliff.
    b = city_parts()
    for j in range(64):
        def edge(k,o,z):
            d = -7.+1.7*k
            return (between(d,porto)-o)/lens.scale(d),d,river_bed(d)+z*exp(-.007*max(.0,d))
        for (o,z),(q,y),m in (((.0,-.6),(.05,.62),'b7a48e'),((.05,.62),(.13,.66),'d3c2a8'),((.13,.6),(.52,.6),'9b8d82')):
            b.face([edge(j,o,z),edge(j,q,y),edge(j+1,q,y),edge(j+1,o,z)][::-1],bd._matter(m,air,.1,shade=.86,grain=1.1))
    b.draw('Avenida Gustavo Eiffel',.0,.0,.0)


def platform():
    """The terrace projects out over the escarpment, backed by the cloister."""
    group('07  •  Serra do Pilar')
    b = city_parts()
    footprint = [(-18.463,13.117),(-13.431,7.316),(-8.863,6.719),(-4.183,6.416),
                 (.713,6.691),(2.719,8.714),(2.714,19.871),(-8.713,27.131),
                 (-16.741,27.131),(-19.713,22.746)]
    def course(z0,z1,offset,m):
        rows = []
        for z,q in ((z0,.0),(z1,offset)):
            rows.append([(u+(u+6.)*q,v+(v-15.)*q,z) for u,v in footprint])
        rings(b,rows,m)
    course(walk-.417,square-.177,.0,granite)
    course(square-.179,square-.037,.014,band)
    course(square-.041,square,.011,setts)
    r = Random(136)
    for i,(a,v) in enumerate(footprint):
        c,t = footprint[(i+1)%len(footprint)]
        w = hypot(c-a,t-v)
        angle = atan2(t-v,c-a)
        q = city_parts()
        q.block(w*.5,.0,.167,w+.064,.161,.347,granary)
        q.block(w*.5,.0,.371,w+.061,.207,.086,band)
        n = max(1,round(w/1.61))
        for j in range(n):
            x = j*w/n
            q.block(x,.0,.231,.271,.274,.553,cornice)
            q.block(x,.0,.51,.31,.301,.085,band)
            if i<=4:
                z = r.uniform(-3.71,-1.443)
                q.block(x,-.093,z,.376,.163,-2*z+.013,granite)
                q.block(x,-.179,-.393,.179,.171,.371,cornice)
        place(q,'Miradouro • Parapeito',a,v,square,angle)
    place(b,'Miradouro • Muralha')


def portico(b):
    y = -radius
    for i in range(4):
        b.block(.0,y-.519+.117*i,.019+.053*i,2.231-i*.141,.243,.116,cornice)
    arch(b,.0,y-.063,.169,1.127,1.773,.421,gate,14)
    archivolt(b,.0,y-.149,1.521,.564,.419,.109,.116,band,13)
    for x in (-.277,.277):
        for z in (.551,1.139):
            b.block(x,y-.081,z,.427,.029,.497,'203d33')
            b.block(x,y-.099,z,.317,.011,.391,gate)
        b.block(x,y-.083,1.596,.416,.023,.217,'203d33')
        b.vertical(x-.171*(1 if x>0 else -1),y-.129,.791,1.073,.023,brass,n=6)
    for s in (-1,1):
        x = s*.744
        b.block(.611*s,y-.097,.841,.123,.166,1.377,band)
        b.block(x,y-.166,.33,.317,.383,.49,granite)
        lathe(b,x,y-.261,[(.576,.167),(.646,.163),(.683,.109),(1.891,.094),
                            (1.937,.143),(2.017,.164)],band,10)
        b.block(x,y-.214,2.046,.36,.43,.087,cornice)
    frieze(b,.0,y-.186,[(2.061,1.877,.471),(2.157,1.941,.503),(2.231,2.117,.61)],band)
    polygon(b,[(-1.077,2.233),(1.077,2.233),(.0,2.783)],y-.399,.401,cornice)
    for s in (-1,1):
        b.tube((.0,y-.404,2.773),(s*1.09,y-.404,2.234),.051,band,n=6)
    b.tube((.0,y-.381,2.393),(.0,y-.521,2.393),.147,band,n=11)
    b.block(.0,y-.109,2.911,.931,.211,.134,cornice)
    b.block(.0,y-.111,3.517,.791,.231,1.166,band)
    arch(b,.0,y-.243,3.01,.611,.981,.253,'smoke')
    b.block(.0,y-.258,3.477,.034,.034,.941,brass)
    b.block(.0,y-.261,3.611,.611,.034,.039,brass)
    frieze(b,.0,y-.133,[(4.09,.937,.314),(4.167,1.114,.409)],cornice)


drum = 4.611
cupola = 1.841
ridge_z = drum+cupola
cross_z = ridge_z+1.648


def dome():
    b = city_parts()
    def p(k,a):
        r = radius*.936*cos(k)
        return r*sin(a),-r*cos(a),drum+.091+cupola*sin(k)
    r = Random(735)
    for i in range(72):
        angle = i*pi/36.
        a1 = angle+pi/36.
        arc = [p(j*.117,angle) for j in range(13)]
        for j in range(12):
            t = j*.117
            m = r.choice((orange,orange,'e17a40','b95627','d86e2c'))
            panel(b,[arc[j],p(t,a1),p(t+.117,a1),arc[j+1]],m)
        if i%3==0:
            wire(b,arc,.044,band if i%6==0 else 'bf5826',4)
    lathe(b,.0,.0,[(ridge_z-.033,.738),(ridge_z+.171,.697),
                    (ridge_z+.211,.746),(ridge_z+.26,.591)],cornice,20)
    b.vertical(.0,.0,ridge_z+.174,ridge_z+1.015,.437,iron,n=12)
    for j in range(10):
        a = j*pi/5
        u,v = .537*cos(a),.537*sin(a)
        b.vertical(u,v,ridge_z+.227,ridge_z+1.039,.064,band,n=6)
        b.vertical(u,v,ridge_z+.947,ridge_z+1.016,.093,cornice,n=7)
    lathe(b,.0,.0,[(ridge_z+.966,.634),(ridge_z+1.033,.711),
                    (ridge_z+1.114,.573),(ridge_z+1.26,.261),
                    (ridge_z+1.32,.077)],band,12)
    b.vertical(.0,.0,ridge_z+1.261,cross_z,.029,brass,n=6)
    b.block(.0,.0,cross_z-.126,.293,.057,.044,brass)
    convent(b,'Pilar • Cúpula')


def rotunda():
    group('08  •  Igreja da Serra do Pilar')
    b = city_parts()
    r = radius
    b.vertical(.0,.0,-.037,drum,r,lime,n=96)
    for z,h,w,m in ((.0,.231,.111,granite),(.233,.091,.143,band),
                    (2.19,.136,.111,cornice),(2.327,.059,.126,band),
                    (4.103,.113,.119,cornice),(4.216,.151,.161,band),
                    (4.37,.103,.243,cornice),(4.473,.164,.213,band)):
        b.vertical(.0,.0,z,z+h,r+w,m,n=72)
    lathe(b,.0,.0,[(drum+.329,r+.174),(drum+.396,r+.174),
                   (drum+.396,r-.031),(drum+.329,r-.031),
                   (drum+.329,r+.174)],band,72,caps=False)
    # Return a narrow open gallery around the spring of the dome.
    for j in range(96):
        a = pi*j/48.
        u,v = (r+.083)*sin(a),-(r+.083)*cos(a)
        b.vertical(u,v,drum,drum+.357,.051,cornice,n=5)
        b.vertical(u,v,drum+.051,drum+.141,.071,band,n=5)
    convent(b,'Pilar • Rotunda')
    delta = pi/6
    rgen = Random(909)
    for i in range(12):
        b = city_parts()
        t = i*delta
        if i==0:
            portico(b)
        elif i not in (5,6,7):
            for j,z in enumerate((.611,2.691)):
                h = 1.181 if j else .873
                w = .564 if j else .471
                b.block(.0,-r-.034,z+h*.5,w+.154,.126,h+.191,cornice)
                b.block(.0,-r-.119,z-.101,w+.286,.213,.099,band)
                b.block(.0,-r-.111,z+h+.107,w+.256,.171,.111,band)
                pane(b,.0,-r-.103,z,w,h,rgen.choice(('honey','cool','smoke','smoke','curtain')))
                b.block(.0,-r-.127,z+h*.5,.031,.047,h,gate)
                b.block(.0,-r-.127,z+h*.654,w,.047,.039,gate)
                if j:
                    polygon(b,[(-.447,z+h+.171),(.447,z+h+.171),(.0,z+h+.321)],
                            -r-.171,.196,cornice)
        if b.vs:
            convent(b,'Pilar • Vãos',a=t)
        b = city_parts()
        b.block(.0,-r-.017,2.133,.187,.151,4.167,cornice)
        b.block(.0,-r-.094,2.134,.103,.019,4.166,band)
        for z in (.341,2.219,4.017):
            b.block(.0,-r-.063,z,.287,.229,.139,band)
            b.block(.0,-r-.087,z+.091,.371,.283,.053,cornice)
        b.block(.0,-r-.087,drum+.189,.226,.261,.457,cornice)
        b.block(.0,-r-.087,drum+.417,.311,.311,.087,band)
        lathe(b,.0,-r-.087,[(drum+.46,.077),(drum+.613,.127),(drum+.717,.061),
                              (drum+.873,.019)],band,7)
        convent(b,'Pilar • Pilastras',a=t+delta*.5)
    dome()
    for a in (-1.604,-.716,.176):
        p = site(4.217*sin(a),-4.217*cos(a))
        q = site(1.921*sin(a),-1.921*cos(a))
        wash('Cúpula',(*p,square+drum+1.037),(*q,square+drum+1.613),
             11.473,.817,'ffb87b')
    for i in (-3,-1,1):
        a = i*pi/8.
        p = site(5.319*sin(a),-5.319*cos(a))
        q = site(3.997*sin(a),-3.997*cos(a))
        wash('Pilar',(*p,square+.277),(*q,square+2.711),31.117,1.21)


def campanile():
    group('09  •  Torre sineira')
    b = city_parts()
    x,v = -5.249,.917
    b.block(.0,.0,1.739,1.511,1.47,3.531,lime)
    for s in (-1,1):
        for t in (-1,1):
            b.block(s*.709,t*.701,2.49,.24,.233,5.03,cornice)
            b.block(s*.709,t*.701,5.081,.317,.314,.211,band)
            b.vertical(s*.709,t*.701,5.181,5.577,.094,cornice,.021,n=6)
    for z in (.0,2.711,3.416,4.861,5.016):
        b.block(.0,.0,z,1.771,1.73,.156,band)
    for u,z in ((-.587,3.591),(.587,3.591)):
        b.block(u,-.733,z+.383,.154,.19,.913,cornice)
    b.block(0.,-.729,2.061,.324,.09,.916,cornice)
    arch(b,.0,-.791,1.711,.207,.681,.103,'cool')
    lathe(b,.0,.0,[(3.871,.319),(3.969,.269),(4.289,.186),(4.394,.126)],brass,11)
    b.vertical(.0,.0,3.833,4.819,.049,iron,n=5)
    frieze(b,.0,.0,[(5.086,1.673,1.657),(5.671,.531,.527),(5.914,.089,.087)],cornice)
    b.vertical(.0,.0,5.914,6.447,.033,iron,n=7)
    b.block(.0,.0,6.247,.331,.059,.051,iron)
    convent(b,'Torre sineira',x,v)
    for i in range(4):
        b = city_parts()
        archivolt(b,.0,-.834,4.211,.493,.483,.191,.194,band,9)
        for s in (-1,1):
            b.block(s*.589,-.733,3.913,.199,.171,.687,band)
            b.block(s*.589,-.748,4.177,.23,.191,.111,cornice)
        convent(b,'Torre • Arco',x,v,.0,i*pi*.5)


def cloister():
    group('10  •  Claustro')
    b = city_parts()
    b.block(.0,5.376,1.177,3.673,3.947,2.417,lime)
    frieze(b,.0,5.376,[(2.34,3.837,4.117),(3.013,.483,2.671)],orange)
    convent(b,'Capela-mor')
    v = 11.043
    b = city_parts()
    lathe(b,.0,v,[(-.03,4.431),(1.117,4.431)],lime,36,caps=False)
    lathe(b,.0,v,[(1.094,4.611),(1.761,3.816),(1.096,3.163)],orange,48,caps=False)
    lathe(b,.0,v,[(1.076,4.673),(1.168,4.56)],band,48,caps=False)
    convent(b,'Claustro • Telhado')
    for j in range(36):  # the 36 Ionic columns
        b = city_parts()
        b.vertical(-.276,-3.167,.0,.963,.04,band,n=6)
        archivolt(b,.0,-3.196,.786,.242,.222,.056,.107,band,5)
        pane(b,.0,-3.387,.0,.649,1.151,'reveal')
        convent(b,'Claustro • Colunata',.0,v,.0,2*pi*j/36)


def quay():
    group('11  •  Cais de Gaia')
    grid_mesh('Road bed',108,18,
              lambda i,j: point(quay_end+1.0037*i,.449*j,walk+.006),setts)
    b = city_parts()
    long,middle = 75.858-quay_end,(75.858+quay_end)*.5
    b.block(middle,.649,-.687,long,1.296,2.157,granite)
    b.block(middle,.041,walk-.171,long,.217,.179,cornice)
    b.block(middle,.027,waterline+.011,long,.169,.221,'564c3d')
    b.block(quay_end+.6,4.2,-.687,1.2,8.4,2.157,granite)
    b.block(quay_end+.04,4.2,walk-.171,.217,8.4,.179,cornice)
    r = Random(113)
    for j in range(-29,69):
        u = 1.041*j
        b.block(u,.033,walk-.051,1.027,.394,.19,r.choice((band,band,granary,'b9a083')))
        if j%6==2:
            b.block(u,-.036,walk-.687,.361,.327,1.387,cornice)
            b.block(u,-.041,walk-.089,.437,.437,.169,band)
            lathe(b,u,-.034,[(walk,.113),(walk+.054,.146),(walk+.141,.084),
                        (walk+.236,.097),(walk+.244,.137),(walk+.291,.134)],iron,8)
        elif j%3==1:
            b.tube((u,-.121,walk-.377),(u,-.161,walk-.377),.083,iron,n=7)
    place(b,'Cais • Cantaria')
    b = city_parts()
    for j in range(-52,108):
        u = .574*j
        for v in (.411,1.339,3.289):
            panel(b,[(u,v,walk+.017),(u+.556,v,walk+.017),
                     (u+.556,v+.193,walk+.017),(u,v+.193,walk+.017)],r.choice((band,ivory,'ebd7b7')))
        if j%7==3:
            panel(b,[(u,.617,walk+.017),(u+.094,.617,walk+.017),
                     (u+.094,3.281,walk+.017),(u,3.281,walk+.017)],cornice)
    place(b,'Ground cover • Marginal')
    for u in (-26.437,-9.614,17.77,27.61,41.871):
        b = city_parts()
        for i in range(9):
            t = walk-.146*i
            x = .0
            v = -.211-.316*i
            b.block(x,v,t-.931,2.137,.336,1.867,granite)
            b.block(x,v,t,2.157,.341,.069,band)
            for s in (-1,1):
                b.block(1.169*s,v,t-.811,.217,.341,2.193,granite)
                b.block(1.169*s,v,t+.316,.237,.346,.086,band)
        place(b,'Escada do cais',u,.0)


tar = 'Breu'
walnut = 'Nogueira'
oak = 'Carvalho'
hemp = 'Cânhamo'
sail = 'Lona'
hoop = 'Aro'
surface(tar,'493023',.657,texture=('190f14',(2,9,16),.007))
surface(walnut,'854623',.619,texture=('3a1f13',(.767,11,14),.019))
surface(oak,'c17c43',.69,texture=('673615',(9,1,8),.016))
surface(hemp,'b58554',.781,texture=('6d5434',(17,19,21),.016))
surface(sail,'fbe9c5',.82,texture=('c49868',(11,6,9),.018))
surface(hoop,'726c64',.37,.694,('342c2a',(9,7,16),.007))


def barrel(b,x,d,z,k,m):
    """Wine pipes lie across the deck, showing the ends and six iron hoops."""
    def ring(t,w):
        return [(x+w*k*cos(j*pi/7),d+t*k,z-w*k*sin(j*pi/7)) for j in range(14)]
    rings(b,[ring(t,w) for t,w in ((-.66,.339),(-.589,.351),(-.317,.393),
                                   (.0,.407),(.317,.393),(.589,.351),(.66,.339))],m)
    for s in (-1,1):
        for v,r in ((.569,.361),(.463,.381),(.226,.413)):
            rings(b,[ring(s*v-.026,r+.007),ring(s*v+.026,r+.007)],hoop,False)
        b.tube((x,d+.65*s*k,z),(x,d+.677*s*k,z),.313*k,oak,n=12)
        b.tube((x+.156*k,d+.671*s*k,z),(x+.156*k,d+.693*s*k,z),.044*k,walnut,n=7)
        for j in range(-2,3):
            u = j*.104
            h = sqrt(.273**2-u*u)
            b.block(x+u*k,d+.68*s*k,z,.009*k,.01*k,h*k*2,walnut)


def hull(b,paint):
    def profile(t):
        w = 1.247*(1.-.957*abs(t)**2.173)
        x = t*5.267
        rise = abs(t)**3.713*(1.367+.423*t)
        return x,w,rise
    sections = []
    for i in range(39):
        x,w,lift = profile(i/19.-1.)
        lip = .704+lift*.839
        floor = -.371+lift*.687
        deck_z = .336+lift*.694
        sections.append([(x,s*w,z) for s,z in
                         ((-1.,lip),(-.942,.139+lift*.72),(-.579,floor),(.579,floor),
                          (.942,.139+lift*.72),(1.,lip),(.91,lip-.017),(.88,deck_z),
                          (-.88,deck_z),(-.91,lip-.017))])
    rings(b,sections,tar)
    for i in range(38):
        a,c = sections[i],sections[i+1]
        panel(b,[(x,d,z+.014) for x,d,z in (a[8],c[8],c[7],a[7])],walnut)
        for s in (-1,1):
            for z0,z1,m in ((.0,.071,'f4c779'),(.163,.331,paint if i<7 or i>30 else walnut),
                            (.441,.467,'e7c29c')):
                pts = []
                for j,v in ((i,z1),(i+1,z1),(i+1,z0),(i,z0)):
                    x,w,lift = profile(j/19.-1.)
                    pts.append((x,s*(w*(1.-.073*v)+.017),.704+.839*lift-v))
                panel(b,pts[::(-s)],m)
    for s in (-1,1):
        edge = [profile(i/19.-1.) for i in range(39)]
        wire(b,[(x,w*s,.736+.839*lift) for x,w,lift in edge],.054,walnut,5)
        wire(b,[(x,(w+.024)*s,.501+.839*lift) for x,w,lift in edge],.021,'e2bd77',4)
        for i in range(-8,9):
            x,w,lift = profile(i/9.)
            b.vertical(x,w*.96*s,.469+.78*lift,.817+.84*lift,.039,oak,n=5)
    for j in (-1.,1.):
        x,w,lift = profile(j)
        b.tube((x,.0,lift*.69-.071),(x+.18*j,.0,.973+lift*.849),.146,paint,.097,n=7)
        b.vertical(x+.173*j,.0,.914+lift*.849,.994+lift*.849,.131,ivory,n=7)


def platform_oar(b):
    b.block(-3.363,.0,2.017,1.171,1.347,.117,walnut)
    for s in (-1,1):
        for j in (-1,1):
            b.tube((-3.37+j*.669,s*.641,.521),(-3.37+j*.414,s*.553,2.13),
                   .063,oak,.049,n=6)
        wire(b,[(-3.866,s*.53,2.111),(-3.866,s*.53,2.531),
                (-2.961,s*.53,2.531),(-2.961,s*.53,2.117)],.037,walnut)
        b.tube((-2.317,s*.236,.381),(-2.917,s*.236,2.06),.029,oak,n=5)
    for i in range(6):
        t = i/6
        b.block(-2.317-.6*t,.0,.387+1.679*t,.143,.516,.041,oak)
    b.tube((-2.331,.0,2.71),(-7.633,-.726,.179),.084,walnut,.111,n=6)
    b.tube((-7.151,-.67,.423),(-8.211,-.83,-.097),.131,oak,.163,n=6)
    b.tube((-3.979,.0,2.09),(-3.979,.0,2.481),.093,hemp,n=7)


def rig(b,paint,flying,billow):
    # The yard is set obliquely with the canvas tied up between the brails.
    mast = -.617
    peak = 7.363
    b.vertical(mast,.0,.361,peak,.113,walnut,.043,n=9)
    b.vertical(mast,.0,peak-.036,peak+.091,.073,brass,n=9)
    for side in (-1,1):
        for s in (-1,1):
            u = 3.749*side
            b.tube((mast,.0,peak-.169),(u,s*.629,1.068),.017,hemp,n=4)
            b.tube((mast,.0,peak-1.09),(u*.56,s*1.063,.731),.012,tar,n=4)
    for x,z in ((-5.213,1.576),(5.136,2.229)):
        b.tube((x,.0,z),(mast,.0,peak-.357),.019,hemp,n=4)
    def yard(t):
        return mast+3.873*t,.86*t-.181,4.247+.267*t
    b.tube(yard(-1.),yard(1.),.071,oak,.067,n=7)
    for s in (-1,1):
        b.tube(yard(.893*s),(mast,.0,peak-.47),.017,tar,n=4)
        b.tube(yard(.969*s),(s*3.981,.631*s,1.171),.014,hemp,n=4)
    if billow<.0:
        # Under way in midstream. The square sail bellies out into the wind.
        def cloth(i,j):
            t = i/8.-1.
            u = j/14.
            x,d,z = yard(t*(.913-.136*u))
            swell = (1.-t*t)*sin(pi*u)
            return x,d-.063-.83*swell,z-.011-u*(2.531+.147*cos(pi*t))
        for i in range(16):
            for j in range(14):
                m = gold if j in (10,11) else ('e3bb84' if i%4==0 else sail)
                panel(b,[cloth(i,j),cloth(i,j+1),cloth(i+1,j+1),cloth(i+1,j)],m)
        return
    for j in range(6):
        rows = []
        for i in range(7):
            t = -1.+(j+.009+.981*i/6.)/3
            x,d,z = yard(t)
            sag = sin(i*pi/6.)
            rr = .141+.097*sag
            drop = billow*(.123+.247*sag*(1.-.217*t*t))
            row = []
            for n in range(8):
                a = n*pi/4
                row.append((x,d+rr*cos(a),z+rr*sin(a)-drop*(1.-sin(a))*.51))
            rows.append(row)
        rings(b,rows,sail)
        x,d,z = yard(-1.+j/3.)
        b.vertical(x,d-.147,z-.197,z+.109,.031,hemp,n=5)
    if flying:
        for i in range(7):
            x0 = mast+i*.179
            x1 = x0+.179
            y0 = .093*sin(i*1.443)
            y1 = .093*sin((i+1)*1.443)
            z0 = peak-.096-.019*i
            z1 = z0-.019
            panel(b,[(x0,y0,z0),(x0,y0,z0-.421),(x1,y1,z1-.421),(x1,y1,z1)],
                  gate if i<3 else paint)


def rabelo(x,d,a,k,paint,hero=False,billow=1.):
    b = city_parts()
    hull(b,paint)
    platform_oar(b)
    rig(b,paint,hero,billow)
    for i in range(5):
        barrel(b,-1.476+i*.793,.0,.767,.951,oak if i%2 else walnut)
        if hero and 0<i<4:
            barrel(b,-1.079+i*.793,.0,1.423,.937,walnut if i==2 else oak)
    b.tube((-.617,.0,2.719),(-.513,-.437,2.719),.024,brass,n=5)
    b.vertical(-.513,-.437,2.489,2.661,.081,'opal',n=6)
    b.vertical(-.513,-.437,2.667,2.719,.127,brass,.051,n=6)
    b.vertical(-.513,-.437,2.453,2.493,.093,brass,n=6)
    ob = b.draw('Barco rabelo',x,d,waterline,a)
    ob.scale = (k,k,k)
    def aboard(u,v,z):
        return xyz(*rotate(x,d,a,k*u,k*v),waterline+k*z)
    lamp('Barco • Candeia',aboard(-.461,-.437,2.419),4.673*k*k,.217,
         'ffc47c',aboard(.66,-.411,1.017))


def river():
    group('12  •  Barcos rabelos')
    rabelo(3.813,-13.417,.117,1.067,'b83b1b',True)
    rabelo(-11.843,-12.591,pi+.341,.631,'e7b733',billow=.513)
    rabelo(24.911,-20.147,-.394,.873,'2c6851',billow=.747)
    rabelo(-20.263,-48.661,-.437,1.139,'e4aa19',billow=1.691)
    rabelo(11.477,-38.531,pi-.319,.793,'a42215',billow=-1.)


bridge_root = -13.739,-6.571
crossing = .747
bridge_span = 34.416
high = square-.023
low = 1.237


def bridge():
    """The two decks of Luís I share an arch with tapering diagonal bays."""
    group('13  •  Ponte Luís I')
    b = city_parts()
    for x in (-bridge_span,.0):
        profile = [(waterline-.471,2.353,4.473),(waterline+.417,2.181,4.369),
                   (waterline+.667,1.831,4.176),(.237,1.813,4.134),(.351,1.941,4.297)]
        frieze(b,x,.0,profile,granite)
        b.block(x,.0,.39,2.031,4.379,.163,band)
        for side in (-1,1):
            u,v = x,side*1.49
            b.block(u,v,.744,1.017,.931,.57,granary)
            for step in (-1,1):
                b.tube((u+.497*step,v,.914),(u+.271*step,1.03*side,high-.651),
                       .109,steel,.083,n=5)
            for j in range(6):
                a,c = j/6.,(j+1)/6.
                def foot(s,t):
                    return u+s*(.497-.226*t),side*(1.49-.46*t),.914+(high-1.565)*t
                b.tube(foot(-1,a),foot(1,c),.046,steel,n=4)
                b.tube(foot(1,a),foot(-1,c),.046,steel,n=4)
    for s in (-1,1):
        n = 34
        prev = []
        for i in range(n+1):
            a = pi*i/n
            x = -.5*bridge_span*(1.+cos(a))
            y = s*(1.393-.304*sin(a))
            z = .761+(high-1.529)*sin(a)**1.367
            d = .611+.524*sin(a)
            edge = [(x,y,z-d),(x,y,z)]
            if i:
                for j in (0,1):
                    b.tube(prev[j],edge[j],.139,steel,n=6)
                    b.tube(prev[j],edge[1-j],.043,steel,n=4)
                if i%2==0:
                    b.tube(edge[1],(x,-y,z),.086,steel,n=5)
            if i%3==0:
                b.tube(edge[1],(x,s*1.031,high-.611),.074,steel,n=5)
                if s<0:
                    b.vertical(x,y-.126,z-.026,z+.041,.047,'opal',n=5)
                    p = rotate(*bridge_root,crossing,x,y-.591)
                    q = rotate(*bridge_root,crossing,x,y)
                    lamp('Ponte • Arco',xyz(*p,z),.981,.387,'ffca89',xyz(*q,z-.541))
            if i%2==0 and 6<i<n-6:
                b.tube((x,s*1.094,low),edge[0],.047,steel,n=4)
            prev = edge
    for level,stop in ((high,10.916),(low,3.471)):
        start = -84.379
        b.block((start+stop)*.5,.0,level-.079,stop-start,2.461,.163,steel)
        b.block((start+stop)*.5,.0,level+.013,stop-start,1.993,.064,setts)
        for s in (-1,1):
            v = s*1.117
            b.block((start+stop)*.5,v,level-.487,stop-start,.146,.146,steel)
            b.block((start+stop)*.5,v,level+.363,stop-start,.039,.039,steel)
            n = round((stop-start)/.713)
            for j in range(n):
                u = start+(stop-start)*j/n
                q = start+(stop-start)*(j+1)/n
                b.tube((u,v,level-.497),(q,v,level-.096),.033,steel,n=4)
                b.tube((u,v,level-.096),(q,v,level-.497),.033,steel,n=4)
                b.vertical(u,v,level-.073,level+.364,.031,steel,n=4)
            if level==high:
                for t in (v*.183,v*.634):
                    b.block((start+stop)*.5,t,level+.059,stop-start,.049,.046,iron)
    for x in (-71.3,-59.3,-47.3,6.417):
        frieze(b,x,.0,[(waterline-.641,2.017,3.294),(.634,1.661,2.879),
                        (high-.617,1.311,2.313),(high-.461,1.627,2.413)],granite)
        b.block(x,.0,high-.613,1.779,2.653,.207,band)
    for i in range(8):
        x = 5.319-i*9.149
        b.vertical(x,.0,high,high+1.873,.033,steel,n=5)
        b.block(x,.0,high+1.779,.043,1.691,.049,steel)
        for s in (-1,1):
            b.tube((x,.0,high+1.497),(x,s*.681,high+1.739),.024,steel,n=4)
            b.vertical(x,s*.734,high+1.741,high+1.871,.064,'opal',n=6)
    for s in (-1,1):
        b.tube((-75.,s*.399,high+1.76),(8.419,s*.399,high+1.76),.014,iron,n=4)
    b.block(3.631,.0,.841,1.51,2.477,.851,granite)
    for j in range(6):
        h = low-.137*j
        y = -1.361-.262*j
        b.block(3.73,y,h-.513,1.337,.273,1.031,granite)
        b.block(3.73,y,h,1.361,.289,.069,band)
    b.draw('Ponte • Tabuleiros',*bridge_root,.0,crossing)


def metro():
    glass = surface('Linha D • janelas','415961',.21,.16)
    bs = glass.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color('ffdf99')
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',
            dict(day=.021,evening=.14,night=1.41,dawn=.58,dusk=1.09)[phase],frame)
    b = city_parts()
    for i in range(3):
        u = (i-1)*2.771
        frieze(b,u,.0,[(.077,2.691,.634),(.196,2.733,.764),(.354,2.777,.814),
                       (.837,2.719,.777),(.914,2.693,.681)],gold)
        b.block(u,.0,.919,2.693,.726,.071,'zinc')
        b.block(u,.0,.987,1.731,.461,.094,steel)
        b.block(u,.0,.117,2.341,.677,.166,iron)
        for side in (-1,1):
            v = side*.391
            b.block(u,v,.589,2.673,.041,.434,'reveal')
            for j in range(6):
                x = u+(j-2.5)*.421
                b.block(x,v*1.074,.611,.373,.023,.33,'Linha D • janelas')
                if (j+2*i)%3:
                    b.vertical(x-.047,side*.437,.441,.558,.059,'reveal',n=5)
                    b.vertical(x-.043,side*.437,.551,.661,.043,'reveal',n=6)
                if j in (0,5):
                    b.block(x,v*1.089,.447,.037,.027,.573,'zinc')
            b.block(u,v,.286,2.749,.041,.097,ivory)
            if i!=1:
                b.block(u+(i-1)*1.374,side*.244,.294,.053,.119,.063,'opal')
        if i!=1:
            b.block(u+(i-1)*1.377,.0,.594,.043,.689,.417,'cool')
    wire(b,[(-.331,.0,.991),(.113,.0,1.381),(-.514,.0,1.716)],.024,steel)
    b.draw('Metro • Linha D',*rotate(*bridge_root,crossing,-3.631,-.397),high+.097,crossing)


rose = 'Coral'
azure = 'Azul'
saffron = 'Açafrão'
sage = 'Malva'
cobalt = 'Azulejo'
glaze = 'Cobalto'
roof = 'Barro'
shutter = 'Postigo'
surface(rose,'df8368',.721,texture=('ab4937',(7,9,11),.016))
surface(azure,'9cc3ca',.736,texture=('527995',(11,9,7),.017))
surface(saffron,'ffbf49',.681,texture=('d87923',(8,4,11),.021))
surface(sage,'afb591',.731,texture=('71895b',(6,8,11),.019))
surface(cobalt,'eff0e3',.346,.077,('98aebe',(11,7,6),.007))
surface(glaze,'27599c',.343,.167,('132f68',(13,7,17),.016))
surface(roof,'b7522f',.684,texture=('6f2c18',(21,17,3),.019))
surface(shutter,'385344',.534,texture=('0d251c',(9,7,21),.014))


def terracotta(b,w,d,h,rise,m,r,hip=True):
    a,c = w*.5+.091,d*.5+.117
    if hip:
        end = max(.217,a-.611*c)
        frieze(b,.0,.0,[(h,2*a,2*c),(h+rise,2*end,.051)],m)
        for s in (-1,1):
            for t in (-1,1):
                b.tube((a*s,c*t,h),(s*end,.0,h+rise),.061,orange,n=5)
        b.tube((-end,.0,h+rise),(end,.0,h+rise),.071,orange,n=6)
        n = round(w/.14)
        for i in range(n):
            x = (i+.5)*2*a/n-a
            k = min(1.,(a-abs(x))/(a-end))
            b.tube((x,-c,h),(x,-c*(1.-k),h+rise*k),.023,
                   r.choice((roof,orange,'e16e32','c15c2c')),n=3)
    else:
        for s in (-1,1):
            b.tube((.0,-c,h+rise),(a*s,-c,h),.069,orange,n=6)
            b.tube((a*s,-c,h),(a*s,c,h),.057,orange,n=6)
            # One continuous field of curved tiles. Separate tubes buried
            # in a flat roof baked their undersides onto the sunlit slope.
            n = round(d/.167)
            for i in range(n):
                clay = r.choice((orange,'e17e36','cf6033','cb5428'))
                line = [((i+t)*2*c/n-c,z) for t,z in ((0.,0.),(.58,.013),(1.,0.))]
                for j,((v,y),(V,Y)) in enumerate(zip(line,line[1:])):
                    panel(b,[(0.,v,h+rise+y),(a*s,v,h+y),(a*s,V,h+Y),
                             (0.,V,h+rise+Y)][::s],m if j else clay)
        b.tube((.0,-c,h+rise),(.0,c,h+rise),.077,orange,n=6)


def tilework(b,w,h,v):
    n = round(w/.29)
    m = round(h/.29)
    for j in range(m):
        for i in range(n):
            x = ((i+.5)/n-.5)*w
            z = h*(j+.5)/m
            a,c = w*.39/n,h*.39/m
            panel(b,[(x-a,v,z),(x,v,z-c),(x+a,v,z),(x,v,z+c)],glaze)
            if (i+j)%2:
                pane(b,x,v-.004,z-.039,.077,.079,cobalt)


def opening(b,x,v,z,w,h,m,edge,shade):
    b.block(x,v-.019,z+h*.5,w+.137,.091,h+.147,edge)
    pane(b,x,v-.069,z,w,h,m)
    for u in (x-w*.51,x+w*.51):
        b.block(u,v-.087,z+h*.5,.036,.039,h+.013,lime)
    b.block(x,v-.083,z+h*.5,.029,.031,h,lime)
    b.block(x,v-.077,z+.63*h,w,.027,.029,lime)
    b.block(x,v-.081,z-.074,w+.181,.187,.057,band)
    if shade:
        for s in (-1,1):
            b.block(x+s*(w*.5+.127),v-.139,z+h*.5,.19,.041,h+.029,shade)
            for i in range(4):
                b.block(x+s*(w*.5+.127),v-.169,z+h*(i+.5)/4,.187,.019,.014,gate)


def rails(b,x,v,z,w):
    b.block(x,v-.173,z-.023,w+.149,.377,.091,band)
    b.block(x,v-.314,z+.319,w+.067,.047,.046,iron)
    for s in (-1,1):
        b.block(x+s*w*.5,v-.163,z+.319,.034,.321,.043,iron)
    n = max(5,round(w/.137))
    for j in range(n+1):
        b.block(x+w*(j/n-.5),v-.316,z+.161,.023,.031,.313,iron)


def casa(u,v,w,d,h,floors,m,bays,sun=False):
    r = Random(round(7961*u+479*v))
    b = city_parts()
    y = -d*.5
    storey = h/floors
    b.block(.0,.0,h*.5-.039,w,d,h+.081,m)
    b.block(.0,.0,.117,w+.014,d+.047,.239,granite)
    b.block(.0,.0,h-.069,w+.111,d+.134,.117,band)
    if m==cobalt:
        tilework(b,w,h,y-.011)
    for s in (-1,1):
        b.block(s*(w*.5-.053),y-.039,h*.5,.113,.091,h,band)
        b.vertical(s*(w*.5-.106),y-.139,.041,h-.137,.029,steel,n=5)
    terracotta(b,w,d,h,.647+.069*w,r.choice(('redtile',roof,orange)),r)
    b.block(.297*w,.116*d,h+.513,.337,.327,1.149,ivory)
    b.block(.297*w,.116*d,h+1.069,.436,.417,.131,orange)
    for i in range(floors):
        hall = i==0
        z = i*storey
        if not hall:
            b.block(.0,y-.034,z,w+.031,.13,.087,band)
        for j in range(bays):
            x = ((j+.5)/bays-.5)*w*.917
            if hall:
                m0 = r.choice(('honey','curtain','amber')) if j else gate
                width = min(.893,(w-.26)/bays-.237)
                tall = storey-.237
                rise = .363*width
                arch(b,x,y-.069,.043,width,tall,rise,m0,8)
                archivolt(b,x,y-.147,.043+tall-rise,width*.5,rise,.091,.143,cornice,7)
                for s in (-1,1):
                    b.block(x+s*(width*.5+.046),y-.094,.53*(tall-rise),.094,.129,tall-rise,cornice)
                b.block(x,y-.101,.419*tall,.041,.039,tall*.774,walnut)
                b.block(x,y-.109,tall*.743,width,.043,.049,walnut)
                if j==0:
                    for s in (-1,1):
                        pane(b,x+s*width*.24,y-.137,.253,width*.347,tall*.423,shutter)
            else:
                opening(b,x,y,z+.197,.491,.686*storey,
                        r.choice(('smoke','cool','honey','curtain','curtain')),
                        lime if m!=lime else band,shutter if w/bays>1.24 else None)
        if i==1:
            rails(b,.0,y,z+.097,w-.263)
    if sun:
        end = .5*w+.013
        for j in range(2):
            for i in range(1,floors):
                t = d*(j-.5)*.53
                z = i*storey+.267
                b.block(end,t,z+.311,.061,.543,.84,band)
                b.block(end+.036,t,z+.311,.016,.456,.76,r.choice(('smoke','curtain')))
    place(b,'Cais • Sobrado',u,v+.5*d,walk)


def lodge(u,v,w,d,h,m):
    b = city_parts()
    r = Random(round(7713*u))
    top = h+1.397
    y = -.5*d
    polygon(b,[(-w*.5,-.171),(w*.5,-.171),(w*.5,h),(.0,top),(-w*.5,h)],y,d,m)
    b.block(.0,.0,.124,w+.041,d+.03,.316,granite)
    for s in (-1,1):
        b.block((.5*w-.116)*s,y-.066,h*.5,.193,.116,h,band)
    terracotta(b,w,d,h,1.397,roof,r,False)
    arch(b,.0,y-.047,.017,w*.573,2.761,.931,'reveal')
    for i in range(3):
        u0 = w*(i-1)*.17
        pane(b,u0,y-.063,.149,w*.151,1.783,'honey' if i!=1 else 'curtain')
    arch(b,.0,y-.07,2.091,w*.481,.591,.526,'amber')
    for j in range(9):
        a = j*pi/8
        b.tube((.0,y-.131,2.091),(.241*w*cos(a),y-.131,2.091+.577*sin(a)),
               .033,walnut,n=4)
    for j in range(15):
        archivolt(b,.0,y-.231,1.847,w*.2865,.931,.223,.249,
                  r.choice((band,ivory,band,granary)),2,pi*(j+.033)/15,pi*(j+.961)/15)
    for i in (-1,1):
        for j in range(6):
            b.block(i*(w*.2865+.117),y-.107,.154+.307*j,.231,.247,.294,band)
        b.block(i*(w*.2865+.117),y-.147,1.854,.326,.326,.116,ivory)
    arch(b,.0,y-.06,top-1.387,.519,.863,.227,gate)
    archivolt(b,.0,y-.134,top-.751,.26,.227,.094,.144,band,7)
    b.block(.0,y-.091,top-1.417,.811,.164,.097,band)
    for x in (-.289,.289):
        b.block(x,y-.061,top-1.067,.097,.131,.613,band)
    place(b,'Armazém • Pipas',u,v+d*.5,walk)


def frontage():
    group('14  •  Cais da Ribeira de Gaia')
    houses = (
        (-5.637,3.511,3.241,2.706,4.394,3,saffron,3),
        (-2.446,3.476,3.093,2.641,3.916,3,rose,2),
        (.574,3.433,2.871,2.813,4.846,3,cobalt,2),
        (3.761,3.537,3.447,3.183,5.793,4,lime,3),
        (7.093,3.491,3.177,4.193,4.491,3,azure,2),
        (20.814,3.541,3.671,6.191,6.137,4,rose,3),
        (24.638,3.527,3.917,4.33,5.159,3,saffron,3),
        (28.213,3.671,3.127,5.871,6.917,4,lime,2),
        (-28.317,3.613,2.717,2.841,3.697,3,sage,2),
        (-25.349,3.547,2.947,3.117,5.013,4,cobalt,3),
        (-22.271,3.631,2.913,2.743,3.931,3,rose,2),
        (-19.413,3.571,2.517,2.931,4.613,4,ivory,2),
    )
    for i,row in enumerate(houses):
        casa(*row,i in (0,2,3,4,6,7,11))
    for u,m in ((11.391,granary),(16.417,granite),(33.166,granite),(38.191,granary)):
        lodge(u,3.811,4.976,8.37,3.773,m)


wharf = District('Afurada',241,.069)
lane = District('Rua do Pilar',726,.103)


def town():
    group('15  •  Santa Marinha')
    r = Random(714)
    walls = (ivory,lime,sage,rose,lime,saffron,'cream','white',azure,'sandstone')
    roofs = ('redtile',roof,'terracotta','tile',orange,roof)
    def street(zone,left,right,v,width,depth,storey,max_floors):
        """Fit the eaves of each street to its own piece of the hillside."""
        a = left
        while right-a>width*.633:
            w = min(r.uniform(.731,1.317)*width,right-a-.119)
            u = a+.5*w
            a += w+r.uniform(.057,.193)
            d = depth*r.uniform(.853,1.13)
            y = v+r.uniform(.0,.476)
            x,t = world(u,y+d*.5)
            base = min(grade(u+k*w,y+j*d) for k in (-.419,.417) for j in (.01,.5))
            base = walk if zone is wharf else base-.271
            h = r.uniform(storey*.814,storey*1.117)
            floors = r.randint(2,max_floors)
            height = h*floors
            if zone is not wharf:
                height = max(height,grade(u,y+.617*d)+storey*1.691-base)
            rise = r.uniform(.617,.813)*storey
            style = r.choice(('gable','hip','hip','hip','front'))
            zone.house(x,t,base,w,d,height,floors,r.choice(walls),r.choice(roofs),
                       turn+r.uniform(-.061,.059),style=style,rise=rise,
                       bays=max(2,round(w/(.841*h))),chimneys=r.randrange(2))

    street(wharf,40.833,65.3,3.417,4.147,4.119,1.273,4)
    for left,right in ((19.314,30.037),(41.016,64.34)):
        street(lane,left,right,9.897,3.716,3.507,1.317,4)


def gondola(u,v,z,a,side):
    b = city_parts()
    b.tube((.0,.0,-.057),(.0,-.217*side,-.527),.044,steel,n=5)
    b.block(.0,.0,.016,.419,.137,.099,iron)
    b.block(.0,.0,-.531,.617,.561,.146,steel)
    frieze(b,.0,.0,[(-1.736,.707,.623),(-1.539,1.067,.846),(-.771,1.114,.863),
                    (-.573,.917,.737)],iron)
    for s in (-1,1):
        x = s*.236
        b.block(x,-.431,-1.083,.431,.031,.641,'cool')
        b.block(x,-.453,-1.314,.433,.019,.151,'curtain')
        b.block(s*.546,.0,-1.081,.031,.654,.611,'cool')
        b.block(s*.549,.0,-1.281,.037,.673,.123,'curtain')
        b.block(s*.491,-.446,-1.116,.034,.036,.711,'zinc')
    frieze(b,.0,.0,[(-1.736,.817,.697),(-1.536,1.094,.883),(-1.471,1.094,.883)],'zinc')
    frieze(b,.0,.0,[(-.737,1.169,.917),(-.516,.977,.789)],band)
    place(b,'Teleférico • Cabine',u,v,z,a)


def cableway():
    """A short, foreshortened sweep above the roofs of the port lodges."""
    group('16  •  Teleférico de Gaia')
    route = ((5.741,10.93,9.718),(18.837,2.137,15.183),
             (46.837,2.039,11.173),(73.123,2.253,7.736))
    b = city_parts()
    u0,v0,z0 = route[0]
    b.block(u0,v0,(z0-3.113)*.5,3.717,4.817,z0-3.006,granite)
    b.block(u0,v0,z0-3.045,3.847,4.969,.177,band)
    b.block(u0,v0,z0-1.705,2.671,3.587,2.497,'cool')
    for i in range(7):
        u = u0+(i-3)*.436
        b.block(u,v0-1.811,z0-1.66,.076,.087,2.463,'zinc')
        if i<6:
            pane(b,u+.218,v0-1.819,z0-2.746,.371,1.743,
                 ('curtain','smoke','cool','curtain','honey','smoke')[i])
    for z in (-2.717,-2.316,-1.416,-.974):
        b.block(u0,v0-1.831,z0+z,2.753,.041,.041,steel)
    b.block(u0,v0-1.826,z0-2.91,2.811,.149,.171,band)
    b.block(u0,v0-1.869,z0-.851,2.836,.227,.177,band)
    wash('Estação',(u0,v0-2.074,z0-1.213),(u0,v0-1.941,z0-2.633),2.741,.511)
    b.block(u0,v0,z0-.315,3.477,4.171,.209,lime)
    b.block(u0,v0,z0-.147,3.566,4.196,.141,steel)
    for x,v,z in route[1:]:
        b.block(x,v,walk+.311,.693,.674,.637,granite)
        b.vertical(x,v,walk+.517,z-.477,.217,steel,.104,n=9)
        b.block(x,v,z-.347,.496,2.771,.183,steel)
        b.vertical(x,v,z-.441,z+.137,.077,'zinc',n=7)
        b.vertical(x,v,z+.117,z+.219,.071,'opal',n=6)
        for s in (-1,1):
            b.tube((x,v,z-1.176),(x,v+s*1.136,z-.34),.056,iron,n=5)
            for i in (-1,1):
                b.tube((x+i*.174,v+s*1.314,z-.19),(x+i*.174,v+s*1.134,z-.19),
                       .197,steel,n=9)
    for i,(p,q) in enumerate(zip(route,route[1:])):
        a = atan2(q[1]-p[1],q[0]-p[0])
        for s in (-1,1):
            def cable(t):
                u = p[0]+(q[0]-p[0])*t
                v = p[1]+(q[1]-p[1])*t+1.196*s
                z = p[2]+(q[2]-p[2])*t-.419*sin(pi*t)
                return u,v,z
            wire(b,[cable(j/21.) for j in range(22)],.014,iron,4)
            gondola(*cable(.374 if s>0 else .723),a,s)
    place(b,'Teleférico • Torres')


greens = {
    'plane': ('20371b','3c541d','6a7b1e','99a332','c1b54b'),
    'holm': ('1b3023','294623','406121','729034','a4ae4a'),
    'olive': ('1b3020','384928','5b713b','86974b','b3b858'),
    'cypress': ('0c231d','18371e','204426','375d23','5f822c')
}
canopy = {s:[foliage(s+' • '+h,h,texture=(palette[max(0,j-1)],(8,7,11),.026))
             for j,h in enumerate(palette)] for s,palette in greens.items()}


def spray(b,p,rise,span,kind,r,detail):
    shades = canopy[kind]
    for i,(k,q) in enumerate(((-.97,.21),(-.463,.87),(.27,1.),(.797,.67),(.971,.13))):
        row = []
        for j in range(7):
            a = j*pi*2/7+i*.63
            w = q*r.uniform(.813,1.147)*span
            row.append(p+Vector((cos(a)*w,sin(a)*w,(k+.119*sin(3*a))*rise)))
        if i:
            for j in range(7):
                panel(b,[prev[j-1],prev[j],row[j],row[j-1]],r.choice(shades[i-1:i+1]))
        else:
            panel(b,row[::-1],shades[0])
        prev = row
    panel(b,prev,shades[4])
    for i in range(7+24*detail):
        a = i*2.399
        k = r.uniform(-.938,.977)
        q = sqrt(1.-k*k)
        side = Vector((-sin(a),cos(a),r.uniform(-.419,.574)))*span*.21
        n = Vector((cos(a)*span*q,sin(a)*span*q,k*rise))
        t = p+n*r.uniform(.917,1.147)
        branch = (.317*n+up*rise*.136)
        m = r.choice((0,1,1,2,3)) if k<0 else r.choice((1,2,3,3,4))
        panel(b,[t-branch*.419,t-side,t+branch,t+side],shades[m])
        if detail:
            for s in (-1,1):
                v = t+side*.597*s+branch*.261
                w = side*.426
                panel(b,[v-branch*.176,v-w,v+branch*.879,v+w],shades[min(4,m+r.randrange(2))])


def tree(x,v,z,h,kind='plane',detail=1):
    r = Random(round(971*x-483*v+319*h))
    b,c = city_parts(),city_parts()
    fork = Vector((r.uniform(-.037,.041),r.uniform(-.031,.042),.36))*h
    b.tube((.0,.0,-.139),fork,h*.026,walnut,h*.014,n=6)
    if kind=='cypress':
        c.tube(fork,up*h*.917,h*.017,walnut,.011,n=5)
        for j in range(12):
            a = j*2.399
            t = j/11.
            w = h*.091*(1.-.763*t**2)
            p = Vector((cos(a)*w*.391,sin(a)*w*.391,h*(.234+.681*t)))
            spray(c,p,h*(.176-.091*t),w,kind,r,detail)
    else:
        for j in range(7+detail*4):
            a = j*2.399
            t = j/(6+detail*4)
            width = h*r.uniform(.177,.241)
            reach = width*(1.041-.934*t**2)
            p = Vector((cos(a)*reach,sin(a)*reach,h*(.481+.291*t+r.uniform(-.057,.069))))
            c.tube(fork,p,h*.013,walnut,.004*h,n=5)
            spray(c,p,h*.207,width,kind,r,detail)
    place(b,'Freixo • Tronco',x,v,z)
    ob = place(c,'Linden canopy • Freixo',x,v,z)
    ob['breeze'] = .341


def jardim():
    group('17  •  Jardim do Morro')
    r = Random(391)
    for u,v,h,kind in ((-13.17,10.447,2.637,'holm'),(-12.431,9.136,2.491,'plane'),
                       (-15.697,11.363,3.237,'olive'),(-11.871,12.513,3.167,'cypress'),
                       (-12.047,8.333,2.341,'cypress'),(-8.731,8.716,.917,'holm'),
                       (-.416,8.313,2.117,'cypress'),(.913,8.063,1.866,'cypress'),
                       (1.731,11.171,3.119,'plane'),(.719,12.411,3.736,'holm'),
                       (-.881,15.633,3.216,'cypress'),(-17.16,14.41,3.113,'cypress')):
        tree(u,v,square,h,kind,2)
    for u,v,h in ((-17.26,7.837,5.311),(-15.9,6.06,5.716),(-14.961,5.61,3.971),
                  (2.146,7.76,4.817),(8.193,10.48,4.661),(8.271,11.97,4.173),
                  (12.34,12.717,3.971),(14.73,13.439,4.471),(17.683,12.89,3.813)):
        tree(u,v,grade(u,v),h,r.choice(('olive','plane','holm')))
    for u,v in ((-19.31,2.37),(-7.781,2.276),(-4.069,2.253),(2.179,2.05),
                (8.916,2.143),(13.87,2.329),(19.441,1.317),(26.716,2.031),
                (32.821,1.73),(37.14,2.327)):
        city_tree(*world(u,v),walk+.017,r.uniform(2.071,2.986),1.144,True,twigs=False)
    for v,step,h in ((2.397,4.94,2.791),(9.273,3.317,3.573)):
        for i in range(round(116/step)):
            x = -58.+step*i+r.uniform(-1.,1.)
            if x<quay_end+1.3 or -19.773<x<39.17:
                continue
            t = v+r.uniform(-.049,.043)
            z = walk if v<3 else grade(x,t)
            tree(x,t,z,h*r.uniform(.739,1.217),r.choice(('plane','holm','olive')))


def terrace_lamp(x,v,z,lofty=False):
    h = 2.137 if lofty else 1.661
    b = city_parts()
    b.vertical(.0,.0,.0,.239,.091,iron,.074,n=6)
    b.vertical(.0,.0,.193,h,.057,iron,.031,n=6)
    b.vertical(.0,.0,.184,.257,.089,brass,n=6)
    for s in ((-1,1) if lofty else (0,)):
        u = s*.187
        if s:
            wire(b,[(.0,.0,h-.309),(u,.0,h-.173),(u,.0,h)],.024,iron)
        b.vertical(u,.0,h-.066,h,.089,iron,n=6)
        b.vertical(u,.0,h,h+.18,.086,'opal',.103,n=6)
        b.vertical(u,.0,h+.183,h+.267,.126,iron,.036,n=6)
    place(b,'Candeia',x,v,z)
    wash('Candeeiro',(x,v,z+h-.109),(x,v-.293,z-.077),
         6.713 if lofty else 3.807,.391,'ffbc75')


def cafe(u,v,tint,chairs=3):
    b = city_parts()
    b.vertical(.0,.0,.0,.211,.086,iron,.047,n=7)
    b.vertical(.0,.0,.113,1.473,.024,walnut,n=6)
    b.vertical(.0,.0,.394,.437,.336,ivory,n=11)
    for j in range(8):
        a = j*pi*.25
        c = a+pi*.25
        def p(t,z,r):
            return r*cos(t),r*sin(t),z
        u0,v0 = p(a,1.196,.839),p(c,1.196,.839)
        m = tint if j%2 else sail
        panel(b,[u0,v0,(.0,.0,1.497)],m)
        panel(b,[u0,p(a,1.086,.839),p(c,1.086,.839),v0],m)
        b.tube(u0,(.0,.0,1.489),.011,ivory,n=4)
    for i in range(chairs):
        a = i*2*pi/chairs+u
        x,d = .536*cos(a),.536*sin(a)
        b.vertical(x,d,.019,.234,.049,iron,n=5)
        b.vertical(x,d,.224,.273,.177,walnut,n=7)
        b.vertical(1.29*x,1.29*d,.197,.493,.031,walnut,n=5)
        b.vertical(1.29*x,1.29*d,.437,.537,.086,walnut,n=5)
    place(b,'Esplanada',u,v,walk+.017)


def windowbox(u,v,z,w,r):
    b,c = city_parts(),city_parts()
    b.block(.0,.0,.0,w,.173,.126,roof)
    kind = r.choice(('holm','plane'))
    for j in range(4):
        x = (j-1.5)*.211*w
        p = Vector((x,-.037,r.uniform(.041,.114)))
        spray(c,p,.127,.161,kind,r,1)
        for k in range(17):
            m = r.choice(('d93023','e54b49','c31327','ee5f58','ffcebe','f44c39'))
            q = p+Vector((r.uniform(-.117,.12),r.uniform(-.197,-.077),r.uniform(-.013,.141)))
            side = Vector((.053,.009,.021))
            t = Vector((.0,r.uniform(-.026,.063),.054))
            panel(c,[q-side,q-t,q+side,q+t],m)
    place(b,'Canteiro',u,v,z)
    ob = place(c,'Linden canopy • Gerânios',u,v,z)
    ob['breeze'] = .173


poles = (-25.06,-17.01,-8.136,-1.723,5.991,9.514,14.641,21.53,28.331,35.741,43.871)


def festa_de_sao_joao():
    """Paper lanterns above the cafés and a light along the steel arch."""
    colours = ('Malva','Ouro','Laranja','Lagoa')
    for name,day,night in zip(colours,('d9446d','ffc554','fb6433','27b5b0'),
                               ('ff3863','ffa32e','ff4422','0cdfdc')):
        mat = surface(name,day,.73)
        bs = mat.node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value = color(night)
        for frame,phase in moments:
            key(bs.inputs['Emission Strength'],'default_value',
                dict(day=.053,evening=.54,night=3.18,dawn=.66,dusk=2.24)[phase],frame)
    b = city_parts()
    for i,(u,w) in enumerate(zip(poles,poles[1:])):
        if i==1: continue  # the lower deck of the bridge
        z = walk+1.996
        sag = .137+.042*(w-u)
        n = 2*round((w-u)*1.33)
        grinalda(b,(u,.641,z),(w,.641,z),n,sag)
        for j in range(1,n,2):
            t = j/n
            x,h = u+(w-u)*t,z-sag*4*t*(1-t)
            r = .125 if j%4==1 else .092
            b.vertical(x,.636,h-.161,h-.023,.009,iron,n=4)
            lathe(b,x,.636,[(h-.164-k*r,m*r) for k,m in
                  ((2.22,.37),(1.77,.91),(.88,1.02),(.26,.81),(.0,.412))],
                  colours[(i+j//2)%4],7)
            b.vertical(x,.636,h-.173-2.84*r,h-.162-2.12*r,.017,gold,n=4)
        # Share the pool of light between the people at the tables.
        ob = lamp('São João • cais',point((u+w)*.5,.52,z-sag-.283),
                  12.8,.54,'ffa556')
        ob.visible_glossy = False
        noite(ob,12.8)
    place(b,'São João • balões')
    # Trace the existing bow, keeping the lamps clear of the upper track.
    b = city_parts()
    for i in range(1,68):
        a = pi*i/68
        x,y = -.5*bridge_span*(1.+cos(a)),-1.593+.304*sin(a)
        z = .761+(high-1.529)*sin(a)**1.367
        lume(b,x,y,z,.071,'opal')
        if i in (11,22,34,46,57):
            p = rotate(*bridge_root,crossing,x,y-.367)
            ob = lamp('Ponte • Douro',xyz(*p,z-.124),39.,.56,'ffb761')
            ob.visible_glossy = False
            noite(ob,39.)
    for i in range(23):
        x = -34.+i*1.55
        lume(b,x,-1.193,high+.363,.054,'opal')
        if i%4==2:
            p = rotate(*bridge_root,crossing,x,-1.816)
            q = rotate(*bridge_root,crossing,x,-1.02)
            ob = lamp('Ponte • via',xyz(*p,high+.394),14.,.261,'ffd294',xyz(*q,high-.56))
            ob.visible_glossy = False
            noite(ob,14.)
    b.draw('Ponte • São João',*bridge_root,.0,crossing)


def esplanada():
    group('18  •  Esplanadas')
    for u in poles:
        terrace_lamp(u,.641,walk+.023,True)
    for u,v in ((-14.326,9.731),(-11.617,8.12),(-5.631,7.719),(-3.419,7.843),(1.277,9.617)):
        terrace_lamp(u,v,square)
    for u,m in ((-28.144,gate),(-22.493,ivory),(-5.643,ivory),(-2.591,rose),
                (4.317,gate),(10.779,ivory),(12.631,ivory),(15.939,rose),
                (17.574,rose),(21.393,sail),(23.411,sail),(31.437,ivory)):
        cafe(u,2.477,m)
    r = Random(719)
    for u,v,z,w in ((-5.637,3.117,2.397,.971),(-2.491,3.094,2.247,.817),
                    (-.174,3.071,2.457,.64),(1.137,3.071,2.457,.64),
                    (4.241,3.149,2.321,1.141),(6.431,3.117,2.311,.831),
                    (21.041,3.149,2.397,1.12),(24.63,3.137,2.576,.837)):
        windowbox(u,v,z,w,r)
    b = city_parts()
    for x in (9.613,16.317,25.611):
        r0 = .187
        for s in (-1,1):
            barrel(b,x+r0*s,.0,r0,.467,oak)
        barrel(b,x,.0,r0+.317,.467,walnut)
    place(b,'Pipas de vinho',.0,1.364,walk+.013)
    for u in (-6.981,-3.873,7.831,13.847,20.483,29.116,34.173):
        city_planter(*world(u,1.087),walk+.019,.731,.311,.241,granite,turn)
    groups = []
    for i in range(34):
        u = r.uniform(-29.3,43.4)
        if abs(u+9.637)<2.611 or abs(u+13.31)<1.437:
            continue
        groups.append((*world(u,r.uniform(.621,1.671)),walk+.026,r.randint(1,3)))
    for u,v in ((-1.773,8.63),(-3.17,7.741),(-5.73,9.173),(-12.631,9.711)):
        groups.append((*world(u,v),square+.019,2))
    strollers('No cais',349,groups,('a72f16','335764','f2c944','e1a29a',
              'f3e2c9','394557','bb3a23','4c6059'),.69)
    def local(x,d):
        return rotate(.0,.0,-turn,x-origin[0],d-origin[1])
    for u in (-21.63,-12.31,-3.117,3.417):
        p = rotate(*bridge_root,crossing,u,-.97)
        q = rotate(*bridge_root,crossing,u,-1.113)
        wash('Tabuleiro',(*local(*p),high+1.119),(*local(*q),high-.153),6.487,.637)
    for x in (11.391,16.417,33.166,38.191):
        wash('Armazém',(x,3.681,2.466),(x,2.341,walk),9.913,.913)
    wash('Miradouro',(-6.713,5.716,9.277),(-2.741,10.391,square+1.37),21.713,1.49)


def caves(n,w,l,h,r):
    """Port lodges side by side: pale gables towards the river, long tiled roofs behind them."""
    b = city_parts()
    for i in range(n):
        x = (i-(n-1)*.5)*w
        m = r.choice((lime,ivory,'eadfca',granary))
        top = h+.33*w
        polygon(b,[(x-.5*w,-1.),(x+.5*w,-1.),(x+.5*w,h),(x,top),(x-.5*w,h)],-.5*l,l,m)
        tile = r.choice((roof,orange,'redtile','cc6a3a'))
        for s in (-1,1):
            pts = [(x,-.52*l,top+.05),(x+s*.51*w,-.52*l,h+.02),(x+s*.51*w,.52*l,h+.02),(x,.52*l,top+.05)]
            panel(b,pts[::s],tile)
            for j in range(round(l/.55)):
                y = (j+.5)*.55-.5*l
                b.tube((x+s*.51*w,y,h+.03),(x,y,top+.06),.05,r.choice((orange,'e08a50',roof)),n=3)
        b.tube((x,-.53*l,top+.07),(x,.53*l,top+.07),.09,'e08a50',n=4)
        arch(b,x,-.5*l-.03,.0,.36*w,.62*h,.18*w,r.choice((walnut,gate,'honey')),6)
        arch(b,x,-.5*l-.03,h*.86,.2*w,.3*h,.1*w,'smoke',6)
    return b


def terraces(w,n,h):
    """The hotel above the lodges steps down its slope with a garden on every roof."""
    b = city_parts()
    for i in range(n):
        y,z,a = .62*h*i*1.7,h*i,w*(1.-.05*abs(i-1.6))
        b.block(.0,y+.9*h,z+.5*h-.4*h*(i==0),a,1.8*h,h*(1.8 if i==0 else 1.),'f3ede0')
        pane(b,.0,y-.02,z+.2*h,a*.96,.58*h,'curtain' if i%2 else 'honey')
        for j in range(round(a/h/.9)):
            b.block((j+.5)*.9*h-.5*a,y-.05,z+.5*h,.1*h,.12*h,.9*h,'f3ede0')
        b.block(.0,y+.3*h,z+1.03*h,a*.97,.4*h,.1*h,'6f8a4a')
    frieze(b,.0,.62*h*n*1.7+.6*h,[(n*h,w*.5,1.9*h),(n*h+.6*h,w*.36,.1*h)],'b9583a')
    return b


def maria_pia(span):
    """The railway bridge of 1877. Its crescent of iron meets the girder at the crown."""
    b = city_parts()
    h,dark = .381*span,'4b565c'
    def rib(t,low):
        top = .045*span+(h-.075*span)*(1.-t*t)
        return top-.066*span*(1.-t*t)*low
    for s in (-1,1):
        def p(t,low):
            return .5*span*t,s*span*(.044-.03*(1.-t*t)),rib(t,low)
        n = 18
        for i in range(n):
            t,q = i*2/n-1.,(i+1)*2/n-1.
            for low in (0,1):
                b.tube(p(t,low),p(q,low),.0085*span,dark,n=4)
            b.tube(p(t,i%2),p(q,1-i%2),.0045*span,dark,n=3)
        for z in (h,h-.027*span):
            b.block(.0,s*.015*span,z,2.24*span,.007*span,.008*span,dark)
        m = 56
        for i in range(m):
            x,w = (i/m-.5)*2.24*span,2.24*span/m
            b.tube((x,s*.015*span,h-.027*span*(i%2)),(x+w,s*.015*span,h-.027*span*(1-i%2)),
                   .0032*span,dark,n=3)
        for x in (-.94,-.72,-.5,.5,.72,.94):
            for side in (-1,1):
                b.tube((x*span+side*.03*span,s*.035*span,-.12*span),(x*span+side*.012*span,s*.015*span,h-.027*span),
                       .0065*span,dark,n=4)
        for t in (-.55,.55):
            for side in (-1,1):
                b.tube((.5*span*t+side*.018*span,s*.03*span,rib(t,0)),
                       (.5*span*t+side*.01*span,s*.015*span,h-.027*span),.005*span,dark,n=4)
    b.block(.0,.0,h+.006*span,2.24*span,.034*span,.007*span,'6d6a66')
    for s in (-1,1):
        b.block(s*.5*span,.0,.0,.09*span,.13*span,.13*span,granite)
    return b


def sao_joao(span):
    """The pale railway bridge of 1991, a haunched beam on two broad piers."""
    b = city_parts()
    h,m = .27*span,'dcdad2'
    def low(x):
        return h-.028*span-.034*span*(1.-min(1.,abs(abs(x)-.5*span)/(.5*span)))**2
    for i in range(24):
        x,q = (i/12.-1.)*span,((i+1)/12.-1.)*span
        polygon(b,[(x,low(x)),(q,low(q)),(q,h),(x,h)],-.02*span,.04*span,m)
    for s in (-1,1):
        frieze(b,s*.5*span,.0,[(-.1*span,.07*span,.05*span),(h-.05*span,.04*span,.035*span)],m)
    return b


def horizon():
    """Mafamude and the Avenida, Monte da Virgem, and the river up to the hills of Valongo."""
    group('19  •  Vila Nova e Douro acima')
    r = Random(1877)
    city = bd.City('Mafamude',1755,near=6.,far=last_row,level=4.2,top=.428,turn=.26,shrink=.38,
                   cell=(16.,12.8),storey=.98,pitch=.72,street=1.,haze=air[1::2],start=-7.)
    city.ground = terrain
    def free(x,d):
        u,v = rotate(.0,.0,-turn,x-origin[0],d-origin[1])
        return ashore(x,d)>3.3 and not (-20.4<u<4.2 and v<28.) and (v>15.4 or x<-34.)
    # Lodges on the slope above the quay.
    for u,v,n,w,l,h,a in ((14.2,19.4,4,3.1,9.,2.1,.06),(28.5,18.9,5,3.,9.6,2.,-.05),(43.,19.8,4,3.3,9.,2.2,.1),
                          (21.4,29.6,5,2.7,9.,1.9,.21),(36.6,30.6,5,2.7,8.4,1.8,-.03),(53.,30.1,5,2.8,9.,1.9,.12)):
        x,d = world(u,v)
        city.put(caves(n,w,l,h,r),x,d,turn+a,name='Caves do vinho do Porto',clear=.6)
    x,d = world(39.7,41.6)
    city.put(terraces(10.4,6,.63),x,d,turn-.09,name='Hotel dos socalcos',flood=.2)
    x,d = world(22.7,41.)
    city.put(bd.church(6.6,1,wall='white',trim='stone',head='onion',cap='stone',nave=.9,pointed=False),x,d,.55,
             name='Igreja de Santa Marinha',flood=.35)
    # The Avenida runs on from the upper deck of the bridge.
    way = [(9.,24.),(19.,50.),(31.,88.),(42.,130.)]
    city.avenue(way,2.1)
    for k,side,h,w,l,m in ((.06,1,5.6,4.4,2.4,'efe6d6'),(.13,-1,6.3,3.6,2.4,'d9b795'),(.22,1,7.6,3.4,2.6,'e9ded0'),
                           (.3,-1,6.7,4.6,2.4,'f1ece2'),(.38,1,8.4,3.,2.8,'8fa1ad'),(.47,-1,7.4,3.8,2.4,'dfb890'),
                           (.56,1,8.2,3.6,2.4,'f1ece2'),(.66,-1,7.8,3.6,2.4,'d8c3a6'),(.76,1,9.4,3.2,2.8,'efe6d6'),
                           (.86,-1,8.6,3.4,2.6,'e6cdaa'),(.94,1,9.2,3.2,2.6,'f1ece2')):
        j = min(2,int(k*3))
        (a,b),(c,e) = way[j],way[j+1]
        t = k*3-j
        q = city.size(b+(e-b)*t)
        city.put(bd.skyscraper(h*q,w*q,l*q,style='glass' if m=='8fa1ad' else 'slab',tone=m,pitch=.5*q,storey=.72*q),
                 a+(c-a)*t+side*3.6*q,b+(e-b)*t-side*1.2*q,-.31,name='Avenida')
    # Woods hold both slopes of the gorge.
    for _ in range(330):
        d = r.uniform(3.,118.)
        away,east = r.uniform(.75,3.3),r.random()<.6
        u = between(d,gaia)+away if east else between(d,porto)-away
        x = u/lens.scale(d)
        q = rotate(.0,.0,-turn,x-origin[0],d-origin[1])
        if not (-19.7<q[0]<3.5 and q[1]<28.) and q[1]>14.6:
            city.tree(x,d,city.size(d)*r.uniform(.55,1.05))
    r1 = Random(951)
    def kinds(x,d):
        u = x*lens.scale(d)
        if u<-12.:
            return r1.choice(('old','old','old','quarter','park'))
        if u<1.5:
            # Nothing tall next to the church.
            return r1.choice(('old','quarter','villas','park'))
        if d<36.:
            return r1.choice(('old','old','old','villas','park'))
        return r1.choice(('quarter','quarter','quarter','old','villas','estate','park')) if d<88. else \
            r1.choice(('quarter','villas','villas','estate','park','copse'))
    look = dict(walls=('f3ead9','efe0c4','e5b98c','f6f1e6','d98f6c','c7d3d2','e9cf8e','dccbb0'),
                roofs=('c0623c','ab5335','cc7547','b3603f'),roof=('hip','hip','hip','flat'),old=('hip','gable','hip'),
                rise=.22,floors=(3,3,4,4,5),trees=('41592f','5a7238','35502c','74823f'),pines=.16,cypress=.06,
                slabs=(5,6,8),lawn='6f8347',paving='b3a290',lit=.33)
    city.fill(kinds=kinds,where=free,leafy=1.2,lamps=5,**look)
    city.stats()
    # Narrow houses climb the Porto bank above the river road.
    bank = bd.City('Fontainhas',377,near=6.,far=118.,level=4.2,top=.43,turn=-.55,shrink=.42,cell=(8.4,6.2),
                   storey=.98,pitch=.66,street=.5,haze=air[1::2],start=-6.)
    bank.ground = lambda x,d: terrain(x,d)-.05
    for j in range(24):
        d = 4.+4.1*j
        bank.sparks.append(((between(d,porto)-.12)/lens.scale(d),d,river_bed(d)+1.3))
    bank.fill(kinds=('old',),where=lambda x,d: x<-24. and .9<ashore(x,d)<2.75 and .55*sin(.31*d+.7)+ashore(x,d)>1.15,
              lamps=0,parks=.12,**dict(look,paving='8b8a63'))
    # Upstream, the two railway bridges stand one behind the other.
    for parts,name,u,d,a,haze in ((maria_pia(14.4),'Ponte Maria Pia',-13.4,36.,.03,.06),
                                  (sao_joao(12.),'Ponte de São João',-13.7,86.,-.06,.22),
                                  (bd.ship(4.4,'cruise',hull='f0ece4'),'Barco de passeio',-14.1,25.,1.16,.04)):
        bd.put(parts,name,u/lens.scale(d),d,river_bed(d)+.02,a,haze=haze)
    hill = bd.hills('Monte da Virgem',[(-33,.9),(-24,1.1),(-19,1.5),(-13.6,1.1),(-9,.6),(-5,.5),(-1.4,.85),(1.6,1.55),(4.5,2.1),
                    (7.4,1.8),(10.4,1.4),(14,1.45),(18.4,1.8),(23,1.2),(33,1.3)],d=152.,foot=.4335,haze=.2,lights=110,seed=7,
                    woods=('3b553f','5f754c'),canopy=.12)
    tall = 2.15/lens.scale(152.)
    bd.put(bd.tv_tower(tall,pods=2,pod=.62,wide=1.7,tone='c3bcb2'),'Torre do Monte da Virgem',*hill.crest(4.5),haze=.04,paint=True)
    for u in (3.3,3.75):
        bd.put(bd.domed(.5/lens.scale(152.),cap='f1ede4',wall='f1ede4',portico=False,wings=1.),'Observatório',
               *hill.crest(u),haze=.2,paint=True)
    bd.hills('Santa Justa e Pias',[(-33,1.5),(-25,1.8),(-20.4,2.3),(-17.2,1.9),(-14.6,2.45),(-11.4,1.7),(-7,1.15),(-3,.9),(2,1.2),
             (7,1.7),(11.4,2.),(15,1.6),(20,2.05),(26,1.6),(33,1.8)],d=178.,foot=.434,haze=.34,seed=12)
    bd.mountains('Serra da Freita',[(-33,1.9),(-22,2.1),(-16,2.3),(-11.6,2.95),(-8.4,3.1),(-5.4,2.7),(-2.6,2.1),(1,1.7),(6,1.9),
                 (12,2.3),(17,2.7),(22,2.4),(33,2.)],d=204.,foot=.434,haze=.5,rugged=.7,treeline=.6,soft=True,seed=31)


# --- Ribeira, the near bank -------------------------------------------------------------------
# The quay of Porto runs along the lower edge of the picture. On it u follows the edge to the right,
# w is positive over the water and negative inland. Heights are those of the whole scene.
foot = 14.3,-89.14
cubos = 'Cubos de granito'
lajes = 'Lajes'
bordeaux = 'Toldo tinto'
toldo = 'Toldo branco'
creme = 'Pano cru'
convés = 'Convés'
casco_branco = 'Casco branco'
casco_azul = 'Casco azul'
bronze = 'Bronze do cubo'
surface(cubos,'b1a694',.8,texture=('958b7b',(1.7,1.5,.9),.012))
city_paving(material(cubos),.56,.4,turn-yaw)
surface(lajes,'d0c3a8',.78,texture=('b4a587',(1.1,.9,.9),.01))
city_paving(material(lajes),1.31,.83,turn-yaw)
surface(bordeaux,'8f2230',.72,texture=('6a1521',(3,3,2),.006),glow=.05)
surface(toldo,'fff6e6',.75,texture=('e6d8c0',(3,3,2),.006),glow=.1)
for pano,tom in ((creme,'fdefd0'),('Pano cosido','f3ddb2')):
    foliage(pano,tom,('dfc393',(.9,1.1,.8),.012))
surface(convés,'c08a55',.68,texture=('8c5a30',(1.7,2.3,1.2),.008))
surface(casco_branco,'f7f3e8',.42,.06,('d9d3c4',(2,2,3),.004))
surface(casco_azul,'2b5a88',.42,.08,('1d3f63',(2,2,3),.004))
surface(bronze,'6d5a3f',.42,.6,('35302a',(3,3,3),.01))
casacos = ('f4eee0','b8392f','2f5c87','e5ae3f','4a8271','d4919c','5c6c90','e7dbc1','dd7a3b','35435e')
calças = ('27303f','3d3733','4c5a63','6a5240','74808f','d3c6a9')
peles = ('e9ad88','dda079','c98a62','a56d4a')
cabelos = ('3a2a20','2a2220','8c5f38','6b452d','c9a878','a39d96')
povo = Random(1809)


class Moldura(city_parts):
    """Local axes inside a shared batch: x ahead, y to the left and z up, all k times as large."""
    def __init__(self,b,x=0.,y=0.,z=0.,a=0.,k=1.):
        super().__init__()
        self.b,self.o,self.c,self.s,self.k = b,(x,y,z),k*cos(a),k*sin(a),k

    def add(self,vs,fs,m):
        u,v,w = self.o
        self.b.add([(u+self.c*x-self.s*y,v+self.s*x+self.c*y,w+self.k*z) for x,y,z in vs],fs,m)


def beira(b,name,u=0.,w=0.,z=0.,a=0.):
    return place(b,name,foot[0]+u,foot[1]+w,z,a)


def luz(name,p,q,power,size,tint='ffc27c'):
    wash(name,(foot[0]+p[0],foot[1]+p[1],p[2]),(foot[0]+q[0],foot[1]+q[1],q[2]),power,size,tint)


def lume(b,x,y,z,r=.045,m='opal'):
    b.add([(x-r,y,z),(x+r,y,z),(x,y-r,z),(x,y+r,z),(x,y,z-r),(x,y,z+r)],
          [(0,2,5),(2,1,5),(1,3,5),(3,0,5),(2,0,4),(1,2,4),(3,1,4),(0,3,4)],m)


def grinalda(b,p,q,n,sag=.4,colours=('opal',)):
    """A string of bulbs that hangs between two points."""
    a,c = Vector(p),Vector(q)
    path = [a.lerp(c,i/n)-up*(4.*sag*(i/n)*(1.-i/n)) for i in range(n+1)]
    wire(b,path[::2] if n%2==0 else path,.011,tar,3)
    for i,p in enumerate(path[1:-1]):
        lume(b,p.x,p.y,p.z-.05,.05,colours[i%len(colours)])


def haste(b,p,q,r,m,tip=None):
    """A thin round thing of three sides without ends."""
    p,q = Vector(p),Vector(q)
    way = (q-p).normalized()
    e = way.orthogonal().normalized()
    n = way.cross(e)
    ring = [e*cos(i*2*pi/3)+n*sin(i*2*pi/3) for i in range(3)]
    b.add([p+u*r for u in ring]+[q+u*(r if tip is None else tip) for u in ring],[(i,(i+1)%3,(i+1)%3+3,i+3) for i in range(3)],m)


def busto(f,low,coat,r):
    """Trunk and head."""
    lathe(f,0,0,[(.43-low,.082),(.61-low,.074),(.77-low,.084),(.84-low,.032)],coat,4,pi/4,stretch=1.6,caps=False)
    lathe(f,.018,0,[(.82-low,.034),(.895-low,.064),(.965-low,.05)],r.choice(peles),4,caps=False)
    lathe(f,-.01,0,[(.875-low,.064),(.95-low,.068),(1.005-low,.03)],r.choice(cabelos),4,pi/4)


def gente(b,x,y,z,a,pose='stands',h=None,coat=None,r=povo):
    """Somebody who looks along a. Whoever sits has the seat at height z."""
    f = Moldura(b,x,y,z,a,h or r.uniform(.84,.96))
    coat,legs = coat or r.choice(casacos),r.choice(calças)
    low = .42 if pose=='sits' else 0.
    for s in (-1,1):
        if pose=='sits':
            haste(f,(-.02,s*.062,.05),(.27,s*.076,.05),.062,legs,.055)
            haste(f,(.25,s*.076,.08),(.28,s*.07,-.24),.052,legs,.038)
        else:
            haste(f,(r.uniform(-.09,.09),s*.06,0),(0,s*.054,.48),.045,legs,.066)
        haste(f,(0,s*.13,.8-low),(r.uniform(.04,.2),s*.16,.49-low),.04,coat,.03)
    busto(f,low,coat,r)


def passageiro(b,x,y,z,a,r=povo):
    """A passenger on a bench, or a guest at a table, seen from afar."""
    busto(Moldura(b,x,y,z,a,r.uniform(.84,.96)),.42,r.choice(casacos),r)


def roda(b,x,y,z,n,spread=.42,r=povo):
    """People who stand together and talk."""
    turn_ = r.uniform(0,2*pi)
    for i in range(n):
        a = turn_+2*pi*i/n+r.uniform(-.3,.3)
        d = spread*(1.+.32*(n-2))*r.uniform(.8,1.25)
        gente(b,x+d*cos(a),y+d*sin(a),z,a+pi,h=r.uniform(.54,.68) if n>2 and i==n-1 else None,r=r)


def curva(points,n=6,closed=False):
    """A smooth line through a few points."""
    k = len(points)
    at = (lambda i: points[i%k]) if closed else (lambda i: points[min(k-1,max(0,i))])
    line = []
    for i in range(k if closed else k-1):
        p,q,r,s = at(i-1),at(i),at(i+1),at(i+2)
        for j in range(n):
            t = j/n
            line.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(p,q,r,s)))
    return line if closed else line+[tuple(points[-1])]


def pipa(b,x,y,z,k=1.,a=0.,m=oak):
    """A cask on its side, with its axis along the local y."""
    f = Moldura(b,x,y,z,a,k)
    def ring(t,w,n=10):
        return [(w*cos(j*2*pi/n),t,w*sin(j*2*pi/n)) for j in range(n)]
    rings(f,[ring(t,w) for t,w in ((-.64,.33),(-.3,.4),(.3,.4),(.64,.33))],m)
    for s in (-1,1):
        rings(f,[ring(s*.5-.035,.372),ring(s*.5+.035,.366)],hoop,False)
        rings(f,[ring(s*.17-.035,.408),ring(s*.17+.035,.408)],hoop,False)
        f.tube((0,s*.63,0),(0,s*.655,0),.29,'d8a263',n=8)


def cais_da_ribeira():
    """Granite quay with a flight of broad steps and a slip in the middle. The river is behind it, the viewer looks down on it."""
    b = city_parts()
    base = walk-.055
    for u0,u1,w0,w1 in ((-70.,70.,-75.,-6.5),(-70.,1.5,-6.5,0.),(16.6,70.,-6.5,0.)):
        b.block(.5*(u0+u1),.5*(w0+w1),.5*(base-1.95),u1-u0,w1-w0,base+1.95,granite)
    # Flags along the edge, and behind them setts in fields between bands of paler stone. All of it lies at one height.
    def field(u0,u1,w0,w1,m):
        b.face([(u0,w0,walk),(u1,w0,walk),(u1,w1,walk),(u0,w1,walk)],m)
    step = 6.3
    us = [-69.3+step*i for i in range(23)]
    rows = (-1.05,-3.2,-7.9,-12.6,-17.3,-22.,-26.7,-31.4,-37.,-44.,-54.,-74.)
    gap = .17
    for u0,u1 in zip(us,us[1:]):
        for j,(w1,w0) in enumerate(zip(rows,rows[1:])):
            pieces = [(u0,u1)]
            if j<2:
                # The steps and the slip are cut out of the first rows.
                if u1>1.2 and u0<16.9:
                    pieces = [(p,q) for p,q in ((u0,min(u1,1.2)),(max(u0,16.9),u1)) if q-p>.05]
            for p,q in pieces:
                if j==0:
                    field(p,q,w0,w1,lajes)
                    continue
                low_w = w0+(gap if j else 0.)
                field(p,q-gap,low_w,w1,cubos)
                field(q-gap,q,low_w,w1,lajes)
                field(p,q,w0,low_w,lajes)
    beiral = (-7.9,-6.5)
    field(1.2,16.9,*beiral,lajes)
    beira(b,'Ribeira • Laje e calçada')
    b = city_parts()
    r = Random(1789)
    for i in range(76):
        u = -58.8+1.57*i
        if u+.75>1.2 and u-.75<16.9:
            continue
        b.block(u,-.5,walk-.03,1.545,1.08,.14+.02*(i%3),r.choice((band,'cdbda2',granary,'bfae97','d8c9ae')))
    for u in (1.36,16.74):
        b.block(u,-3.25,walk-.03,.33,6.5,.14,band)
    # Seven broad treads go down into the river, wide enough to sit on.
    for i in range(7):
        w = -6.5+.98*(i+.5)
        z = walk-.187*(i+1)
        b.block(5.1,w,z-.55,7.2,.98,1.02,granary)
        # Wet and green where the tide reaches. A dark nosing lets each tread be read from above.
        b.block(5.1,w,z-.02,7.2,.985,.05,('d9c9ad','cfbfa4','d3c3a7','bfae92','94896f','6d6d51','5a5f48')[i])
        b.block(5.1,w+.45,z+.008,7.18,.075,.03,('9b8a70','9b8a70','9b8a70','8a7b63','6a6450','4c503c','454a38')[i])
    b.block(8.86,-2.6,walk-.62,.32,7.8,1.3,band)
    # The slip, with ribs of granite across it.
    n = 8
    def ramp(t):
        return -6.5+9.4*t,walk-1.5*t
    for i in range(n):
        (w0,z0),(w1,z1) = ramp(i/n),ramp((i+1)/n)
        b.face([(9.02,w0,z0),(16.6,w0,z0),(16.6,w1,z1),(9.02,w1,z1)],cubos if i%2 else 'a99a86')
        b.block(12.81,w1,z1,7.56,.14,.07,band)
    # Mooring posts and iron rings.
    for u in (-31.,-25.2,-18.4,-11.6,-4.4,20.6,27.4,34.2):
        lathe(b,u,-.55,[(walk+.03,.2),(walk+.12,.19),(walk+.36,.12),(walk+.55,.13),(walk+.6,.2),(walk+.7,.15)],iron,7)
    for u in (-28.1,-21.8,-15.,-8.,-1.2,18.6,24.,30.8):
        hoop_ = [(u+.2*cos(2*pi*i/7),-.42+.2*sin(2*pi*i/7),walk+.085) for i in range(8)]
        wire(b,hoop_,.034,iron,3)
        b.block(u,-.66,walk+.07,.12,.16,.09,iron)
    beira(b,'Ribeira • Cantaria do cais')


def candeeiro(u,w,power=0.,h=2.5):
    """A cast iron lantern of the quay. Only some of them carry a real light."""
    b = city_parts()
    lathe(b,0,0,[(0,.17),(.1,.17),(.16,.1),(.42,.09),(.5,.055),(h-.42,.036)],iron,5)
    b.tube((-.2,0,h-.55),(.2,0,h-.55),.022,iron,n=4)
    lathe(b,0,0,[(h-.42,.09),(h-.38,.13),(h-.02,.2)],'opal',6)
    lathe(b,0,0,[(h-.02,.24),(h+.13,.12),(h+.2,.03)],iron,6)
    beira(b,'Ribeira • Candeeiro',u,w,walk)
    if power:
        luz('Ribeira',(u,w-.1,walk+h-.6),(u,w-.5,walk),power,.5,'ffbc75')


def cadeira(f,x,y,a,m):
    g = Moldura(f,x,y,0,a)
    g.block(0,0,.37,.36,.36,.04,m)
    g.block(-.17,0,.56,.035,.36,.38,m)
    for s in (-1,1):
        g.face([(-.17,.16*s,0),(-.12,.16*s,0),(-.12,.16*s,.36),(-.17,.16*s,.36)][::s],m)
        g.face([(.12,.16*s,0),(.17,.16*s,0),(.17,.16*s,.36),(.12,.16*s,.36)][::s],m)


def mesa(b,u,w,m,a,guests=3,square_=True,r=povo):
    """A restaurant table with its guests below a parasol."""
    f = Moldura(b,u,w,walk+.004,a)
    f.vertical(0,0,0,2.02,.035,ivory,n=4)
    f.vertical(0,0,0,.09,.24,iron,n=6)
    f.block(0,0,.63,.96,.96,.05,toldo if m!=toldo else 'c9473f')
    f.vertical(0,0,.09,.6,.07,iron,n=4)
    for i in range(4):
        t = i*pi/2
        cadeira(f,.74*cos(t),.74*sin(t),t+pi,walnut)
        if i<guests:
            passageiro(f,.68*cos(t),.68*sin(t),.4,t+pi,r)
    for x,y,c in ((.2,.12,'9c1f2c'),(-.22,.16,'f3efe2'),(.1,-.24,'9c1f2c'),(-.18,-.2,'7a9a4a')):
        haste(f,(x,y,.655),(x,y,.82),.042,c)
    n,k = (4,1.72) if square_ else (8,1.36)
    pts = [(k*cos(2*pi*(i+.5)/n),k*sin(2*pi*(i+.5)/n)) for i in range(n)]
    for i in range(n):
        p,q = pts[i],pts[(i+1)%n]
        f.face([(*p,1.62),(*q,1.62),(0,0,2.1)],m)
        f.face([(*p,1.44),(*q,1.44),(*q,1.62),(*p,1.62)],m)
    lume(f,0,0,1.5,.05,'honey')


def floreira(b,c,u,w,l,a=0.,r=povo):
    """A trough with geraniums. Its flowers go into the second batch."""
    f,g = Moldura(b,u,w,walk+.004,a),Moldura(c,u,w,walk+.004,a)
    f.block(0,0,.2,l,.4,.4,cornice)
    f.block(0,0,.41,l+.05,.45,.05,band)
    for i in range(round(l*17)):
        p = Vector((r.uniform(-.47,.47)*l,r.uniform(-.17,.17),r.uniform(.46,.62)))
        t = r.uniform(0,2*pi)
        e,n = Vector((cos(t),sin(t),.3)),Vector((-sin(t),cos(t),.3))
        tone = canopy['plane'][r.choice((1,2,2,3))]
        panel(g,[p-e*.12,p-n*.08,p+e*.12,p+n*.08],tone)
        if i%2:
            q = p+up*r.uniform(.05,.15)
            s = r.uniform(.05,.08)
            panel(g,[q-e*s,q-n*s,q+e*s,q+n*s],r.choice(('d93023','e54b49','f27c86','ffd9d2')))


def praca():
    """The little square at the head of the steps with its fountain: a bronze cube that balances on one corner."""
    b = city_parts()
    u,w = 7.6,-13.2
    lathe(b,u,w,[(walk,1.95),(walk+.3,1.95),(walk+.34,1.86),(walk+.34,1.62),(walk+.22,1.6)],band,18)
    b.vertical(u,w,walk+.1,walk+.23,1.61,'cool',n=18)
    lathe(b,u,w,[(walk+.2,.52),(walk+.5,.4),(walk+.62,.42)],cornice,8)
    e = Vector((1,1,1)).normalized()
    x = Vector((1,-1,0)).normalized()
    y = e.cross(x)
    k = 1.02
    def at(i,j,h):
        # The space diagonal of the cube stands upright.
        p = Vector((i,j,h))*k
        c,s = cos(.5),sin(.5)
        q = Vector((p.dot(x),p.dot(y),p.dot(e)))
        return u+c*q.x-s*q.y,w+s*q.x+c*q.y,walk+.6+q.z
    b.add([at(i,j,h) for i in (0,1) for j in (0,1) for h in (0,1)],
          [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],bronze)
    beira(b,'Ribeira • Cubo da praça')
    # Pigeons, and children who chase them.
    b,r = city_parts(),Random(12)
    for i in range(15):
        a,d = r.uniform(0,2*pi),r.uniform(.2,1.5)
        f = Moldura(b,3.4+d*cos(a),-14.6+.8*d*sin(a),walk,r.uniform(0,2*pi),.34)
        f.tube((-.4,0,.24),(.22,0,.34),.1,'8b93a0',.15,n=4)
        f.tube((.2,0,.38),(.36,0,.6),.09,'6d7785',.07,n=4)
    beira(b,'Ribeira • Pombos')


def tables():
    """Restaurants on both sides of the square, white parasols on the left and dark red ones on the right."""
    r = Random(1755)
    b = city_parts()
    for u,w,m,a,n in ((-13.6,-5.6,toldo,.1,3),(-9.4,-5.2,toldo,.75,4),(-5.1,-5.7,toldo,.05,4),(-1.4,-5.3,toldo,.8,3),
                      (-15.6,-9.8,bordeaux,.7,4),(-11.4,-9.9,toldo,.1,4),(-7.2,-10.2,bordeaux,.75,3),(-3.,-9.8,toldo,.2,4),
                      (-13.3,-14.2,toldo,.1,3),(-9.1,-14.6,bordeaux,.7,4),(-4.8,-14.4,toldo,.1,4)):
        mesa(b,u,w,m,a,n,True,r)
    beira(b,'Ribeira • Esplanada da esquerda')
    b = city_parts()
    for u,w,m,a,n in ((19.8,-5.4,bordeaux,.7,4),(23.8,-5.7,bordeaux,.1,3),(28.,-5.3,toldo,.75,4),(32.2,-5.8,bordeaux,.1,3),
                      (18.2,-10.,bordeaux,.1,4),(22.4,-10.3,toldo,.7,4),(26.6,-10.,bordeaux,.1,4),(30.8,-10.4,bordeaux,.7,3)):
        mesa(b,u,w,m,a,n,False,r)
    beira(b,'Ribeira • Esplanada da direita')
    # Troughs with geraniums close the terraces off, waiters come and go, a board shows the menu.
    b,c = city_parts(),city_parts()
    for u,w,l,a in ((-15.3,-2.9,1.8,0),(-11.5,-2.9,1.8,0),(-7.6,-2.9,1.8,0),(-3.7,-2.9,1.8,0),(.4,-8.6,1.8,pi/2),(.4,-12.9,1.8,pi/2),(16.2,-8.8,1.8,pi/2),(16.2,-12.6,1.8,pi/2),(21.6,-2.9,1.8,0),(25.8,-2.9,1.8,0),(30.,-2.9,1.8,0)):
        floreira(b,c,u,w,l,a,r)
    for u,w,a in ((-6.1,-7.7,2.4),(-12.2,-12.1,.6),(24.9,-7.9,3.4)):
        gente(b,u,w,walk,a,coat='fbf8f0',r=r)
        b.tube((u+.42*cos(a)-.02,w+.42*sin(a),walk+.62),(u+.42*cos(a)+.02,w+.42*sin(a),walk+.64),.2,'c9cdd0',n=7)
    for u,w in ((-16.6,-3.5),(17.4,-3.6)):
        f = Moldura(b,u,w,walk,.5)
        for s in (-1,1):
            f.face([(-.3,-.26*s,0),(.3,-.26*s,0),(.3,0,1.05),(-.3,0,1.05)],shutter)
            f.face([(-.24,-.235*s-.012*s,.14),(.24,-.235*s-.012*s,.14),(.24,-.05*s-.012*s,.92),(-.24,-.05*s-.012*s,.92)],'2c2f2e')
    beira(b,'Ribeira • Floreiras e empregados')
    ob = beira(c,'Linden canopy • Gerânios da Ribeira')
    ob['breeze'] = .2
    # Bulbs from mast to mast above the tables.
    b = city_parts()
    masts = ((-17.6,-3.4),(-7.4,-3.3),(.9,-3.8),(-17.9,-16.6),(-7.4,-16.9),(1.3,-16.4))
    for u,w in masts:
        b.vertical(u,w,walk,walk+3.05,.045,walnut,.03,n=5)
    for i,j in ((0,1),(1,2),(3,4),(4,5),(0,3),(1,4),(2,5),(0,4),(1,5)):
        (u,w),(p,q) = masts[i],masts[j]
        grinalda(b,(u,w,walk+3.),(p,q,walk+3.),12,.55,('opal','opal','honey'))
    beira(b,'Ribeira • Luzes da esplanada')


def cais_people():
    """People on the kerb, on the steps, round the musicians and along the river."""
    r = Random(1919)
    b = city_parts()
    # On the steps and on the edge, with the river in front of them.
    for i,(u,w) in enumerate(((2.4,-5.9),(3.1,-5.9),(5.6,-5.9),(6.3,-5.9),(7.,-5.9),(2.2,-4.9),(4.3,-4.9),(4.9,-4.9),(7.7,-4.9),(3.3,-3.9),(6.4,-3.9),(7.1,-3.9))):
        step = int((w+6.5)/.98)
        gente(b,u,w-.1,walk-.187*(step+1)+.03,pi/2+r.uniform(-.4,.4),'sits',r=r)
    for u in (-29.4,-28.7,-26.4,-20.4,-19.7,-13.4,-12.8,-9.9,-6.3,-5.7,-2.6,18.9,22.2,22.8,28.9,32.):
        gente(b,u,-.36,walk+.05,pi/2+r.uniform(-.35,.35),'sits',r=r)
    for u,w,n in ((-32.4,-2.2,2),(-29.6,-4.8,3),(-26.6,-2.4,2),(-23.8,-5.6,2),(-22.4,-2.1,1),(-20.2,-4.6,3),(-18.6,-2.2,2),(-14.4,-1.8,2),(-10.3,-1.9,1),(-4.4,-1.8,2),(-.6,-2.1,2),
                  (-24.6,-9.4,2),(-20.6,-8.6,2),(-27.6,-12.4,3),(-21.4,-13.4,2),(-18.9,-19.2,3),(-13.6,-19.4,2),(-8.4,-18.9,2),(-7.9,-21.2,3),(2.6,-10.8,2),(3.9,-9.4,3),(10.4,-9.2,2),(12.9,-8.6,3),(11.6,-12.9,2),
                  (13.8,-15.8,2),(8.8,-21.9,3),(19.6,-14.4,2),(24.2,-14.2,3),(28.9,-14.9,2),(20.9,-1.9,2),(26.7,-1.8,2),(31.2,-2.2,1),(33.6,-7.4,2),(3.2,-23.6,2),(10.6,-22.8,2),(-1.4,-23.4,3),(15.6,-22.4,3),(2.4,-25.6,2)):
        if n==1:
            gente(b,u,w,walk,r.uniform(0,2*pi),r=r)
        elif n==2 and r.random()<.65:
            a = r.choice((0.,pi))+r.uniform(-.35,.35)
            for s in (-1,1):
                gente(b,u-s*.21*sin(a),w+s*.21*cos(a),walk,a,r=r)
        else:
            roda(b,u,w,walk,n,r=r)
    beira(b,'Ribeira • Gente no cais')
    # A guitarist and a singer, listeners in a half circle, children near the pigeons, a man with a rod.
    b = city_parts()
    f = Moldura(b,6.4,-18.6,walk,-1.2)
    f.block(0,0,.2,.34,.34,.4,walnut)
    gente(f,0,0,.41,0,'sits',.88,'2b2d33',r)
    f.tube((.2,-.1,.62),(.26,.16,.6),.17,'c98a45',.13,n=8)
    f.tube((.26,.14,.62),(.3,.62,.78),.03,walnut,n=4)
    gente(f,-.1,-.95,0,.2,h=.86,coat='2b2d33',r=r)
    for i in range(6):
        a = -1.1+.44*i
        gente(b,6.4+2.1*cos(a-1.3),-18.6+2.1*sin(a-1.3),walk,a-1.3+pi,r=r)
    for u,w,a in ((3.3,-15.9,.8),(2.2,-13.6,-1.3)):
        gente(b,u,w,walk,a,h=.6,r=r)
    gente(b,-24.3,-.75,walk,pi/2,r=r)
    b.tube((-24.28,-.55,walk+.55),(-23.9,2.2,walk+1.75),.018,walnut,.007,n=4)
    b.tube((-23.9,2.2,walk+1.75),(-23.86,2.35,waterline),.005,ivory,n=3)
    lathe(b,-23.7,-.9,[(walk,.13),(walk+.3,.17)],casco_azul,7)
    # A dog waits beside him.
    g = Moldura(b,-25.2,-1.1,walk,.6,.46)
    g.tube((-.36,0,.46),(.3,0,.5),.13,'8a5a34',.15,n=5)
    g.tube((.3,0,.56),(.5,0,.84),.1,'8a5a34',.1,n=5)
    g.tube((.46,0,.84),(.76,0,.76),.1,'8a5a34',.05,n=4)
    g.tube((-.36,0,.5),(-.6,0,.8),.035,'8a5a34',n=3)
    for x in (-.3,.26):
        for s in (-1,1):
            g.tube((x,s*.08,0),(x,s*.08,.45),.04,'8a5a34',n=3)
    beira(b,'Ribeira • Músicos e pescador')


def bote(b,x,y,z,a,l,m,inside='e2c394'):
    """A small open rowing boat with its thwarts and oars."""
    f = Moldura(b,x,y,z,a)
    casco(f,l,.4*l,((.55,0.,.02,m),(.86,.06*l,.05,m),(1.,.112*l,.11,'f4eee0'),(1.02,.135*l,.12,'f4eee0'),(.9,.135*l,.12,inside),(.74,.045*l,.03,inside)),inside,.7,2.1,.2)
    for t in (-.24,.02,.25):
        f.block(t*l,0,.1*l,.09*l,.33*l*(1.-.25*(t>.2)),.02,walnut)
    for s in (-1,1):
        haste(f,(-.34*l,s*.07*l,.13*l),(.3*l,s*.1*l,.15*l),.024,'e9d6b0')
    return f


def slip():
    """Rowing boats drawn up on the slip, nets, floats and a few casks at the head of it."""
    b = city_parts()
    def on(u,w):
        return walk-1.5*(w+6.5)/9.4
    for u,w,a,l,m in ((10.2,-4.6,1.35,3.1,casco_azul),(12.1,-4.9,1.72,2.9,'b8392f'),(14.1,-4.4,1.45,3.2,'3f7a5e'),(15.9,-4.9,1.7,2.7,'e0a83a')):
        bote(b,u,w,on(u,w)+.04,a,l,m)
    # One more is tied up where the slip ends in the river.
    bote(b,13.2,3.6,waterline-.06,.35,3.3,'f1e8d4')
    b.tube((12.1,3.2,waterline+.45),(13.6,-.3,walk-.45),.018,hemp,n=3)
    r = Random(66)
    for u,w in ((9.6,-7.5),(10.4,-7.7),(10.,-7.55)):
        pipa(b,u,w,walk+.3+(.55 if u==10. else 0.),.74,.1,(oak,walnut)[u==10.])
    for u,w,m in ((15.4,-7.6,'c98a4a'),(15.,-7.9,'3f7a88')):
        for i in range(5):
            s = .46-.07*i
            c = [(u+s*cos(2*pi*k/9),w+.8*s*sin(2*pi*k/9),walk+.05+.06*i) for k in range(10)]
            wire(b,c,.045,m,3)
    for i in range(6):
        lume(b,15.2+r.uniform(-.5,.5),-7.7+r.uniform(-.4,.4),walk+.32,.07,'e8762f')
    beira(b,'Ribeira • Barcos na rampa')


def predio(b,u,w,wide,deep,h,m,tone,floors,seed,laundry=False):
    """A tall narrow house of the Ribeira. The viewer looks at its back: windows, iron balconies, a roof of clay tiles."""
    r = Random(seed)
    f = Moldura(b,u,w,walk)
    y = -.5*deep
    f.block(0,0,.5*h,wide,deep,h,m)
    f.block(0,0,h-.08,wide+.16,deep+.22,.16,band)
    for s in (-1,1):
        f.block(s*(.5*wide-.078),y-.03,.5*h,.18,.08,h,band)
    g = Moldura(f,0,0,h)
    rise = .34*deep*.5+.3
    e = .5*wide+.14
    for s in (-1,1):
        q = [(-e,s*(.5*deep+.2),-.02),(e,s*(.5*deep+.2),-.02),(e,0,rise),(-e,0,rise)]
        panel(g,q if s<0 else q[::-1],tone)
    n = round(2*e/.2)
    for i in range(n+1):
        x = -e+2*e*i/n
        haste(g,(x,-.5*deep-.22,0),(x,0,rise+.02),.045,(tone,orange,'d96f3a')[r.randrange(3)])
    g.tube((-e-.03,0,rise+.03),(e+.03,0,rise+.03),.08,orange,n=5)
    for s in (-1,1):
        g.add([(s*(e-.16),-.5*deep,0),(s*(e-.16),.5*deep,0),(s*(e-.16),0,rise)],[(0,1,2)],m)
    g.block(.28*wide,.18*deep,rise*.8,.42,.36,1.1,ivory)
    g.block(.28*wide,.18*deep,rise*.8+.6,.52,.46,.1,orange)
    for x in (-.1,.1):
        g.vertical(.28*wide+x,.18*deep,rise*.8+.64,rise*.8+.86,.07,roof,n=6)
    # A skylight, or a dormer.
    if r.random()<.6:
        z = rise*.52
        t = rise/(.5*deep+.2)
        g.add([(-.2*wide+i*.3,-.24*deep+j*.3,z+.1+j*.3*t) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],'cool')
        for i in (-1,1):
            g.tube((-.2*wide+i*.31,-.24*deep-.31,z+.09-.31*t),(-.2*wide+i*.31,-.24*deep+.31,z+.09+.31*t),.035,ivory,n=4)
    storey = h/floors
    bays = max(2,round(wide/1.15))
    for k in range(max(0,floors-3),floors):
        z = k*storey
        f.block(0,y-.03,z,wide+.04,.1,.09,band)
        for j in range(bays):
            x = ((j+.5)/bays-.5)*wide*.92
            f.block(x,y-.02,z+.52*storey,.72,.08,.76*storey,band)
            panel(f,[(x+i*.26,y-.068,z+(.52+j_*.33)*storey) for i,j_ in ((-1,-1),(1,-1),(1,1),(-1,1))],r.choice(('honey','curtain','cool','amber','honey','smoke')))
            for e_,g_,l_,t_ in ((.018,.33*storey,0.,0.),(.26,.018,.14*storey,.004)):
                panel(f,[(x+i*e_,y-.084-t_,z+.52*storey+l_+j_*g_) for i,j_ in ((-1,-1),(1,-1),(1,1),(-1,1))],lime)
            if r.random()<.5:
                # Shutters folded back, as wide as the wall between two windows allows.
                l = .46*wide/bays-.376
                for s in (-1,1):
                    f.block(x+s*(.366+.5*l),y-.05,z+.52*storey,l,.05,.7*storey,shutter if m!=cobalt else 'a4452f')
        if k%2 or laundry:
            f.block(0,y-.24,z+.1*storey,wide*.9,.42,.06,band)
            f.block(0,y-.44,z+.1*storey+.52,wide*.9,.035,.035,iron)
            n = round(wide/.2)
            for i in range(n+1):
                x = (i/n-.5)*wide*.88
                panel(f,[(x-.012,y-.44,z+.1*storey+.02),(x+.012,y-.44,z+.1*storey+.02),(x+.012,y-.44,z+.1*storey+.5),(x-.012,y-.44,z+.1*storey+.5)],iron)
        if laundry:
            # Washing on a line below the windows.
            for i in range(7):
                x = (i/6-.5)*wide*.78
                s = r.uniform(.12,.17)
                l = r.uniform(.34,.56)
                panel(f,[(x-s,y-.5,z+.34),(x-s*.9,y-.52,z+.34-l),(x+s*.9,y-.52,z+.34-l),(x+s,y-.5,z+.34)],r.choice(casacos))


def empena(b,u,w,h):
    """Windows in the gable of a house that looks on to the square."""
    for w_,z,l,k in ((w-1.5,h-1.05,.66,.95),(w+1.3,h-1.05,.66,.95),(w-1.5,h-2.75,.66,1.1),(w+1.3,h-2.75,.66,1.1),(w,h+.42,.5,.5)):
        b.block(u+.02,w_,walk+z,.06,l+.2,k+.2,band)
        b.face([(u+.06,w_-.5*l,walk+z-.5*k),(u+.06,w_+.5*l,walk+z-.5*k),(u+.06,w_+.5*l,walk+z+.5*k),(u+.06,w_-.5*l,walk+z+.5*k)],'honey' if z>h or w_<w else 'curtain')
        b.block(u+.075,w_,walk+z,.02,.035,k,lime)


def casario():
    """Roofs of the houses on either side of the square."""
    b = city_parts()
    empena(b,-9.5+1.6,-36.5,5.7)
    for u,w,wide,deep,h,m,tone,floors,seed,wash_ in ((-22.6,-36.4,3.1,6.4,6.9,saffron,roof,4,1,False),(-19.35,-36.8,3.3,6.2,8.,cobalt,'c25a33',4,2,True),(-16.,-36.3,3.3,6.4,6.4,rose,orange,3,3,False),(-12.75,-36.7,3.1,6.2,7.3,azure,roof,4,4,True),(-9.5,-36.5,3.2,6.,5.7,lime,'c25a33',3,5,False),
                                                     (24.4,-37.4,3.3,6.2,5.9,ivory,roof,3,6,False),(27.8,-37.,3.4,6.4,7.1,rose,'c25a33',4,7,True),(31.2,-37.3,3.3,6.2,6.3,cobalt,orange,3,8,False)):
        predio(b,u,w,wide,deep,h,m,tone,floors,seed,wash_)
    beira(b,'Ribeira • Casario')


def lanterns():
    for u,w,p in ((-28.4,-3.,0),(-17.8,-1.7,60),(-9.6,-1.7,0),(-.4,-1.6,60),(18.,-1.7,60),(26.,-1.7,0),(34.6,-1.7,0),(-21.4,-16.4,0),(4.,-20.2,0),(17.,-15.2,0),(-8.4,-22.,0)):
        candeeiro(u,w,p)
    luz('Esplanada',(-7.6,-9.4,walk+3.6),(-7.6,-10.,walk),120,3.6,'ffc27c')
    luz('Esplanada',(25.4,-7.6,walk+3.4),(25.4,-8.2,walk),92,3.4,'ffc27c')
    luz('Praça',(6.6,-16.,walk+4.6),(6.6,-16.6,walk),150,5.,'ffc88a')


folhas = {'tília': ('4a6326','68812f','8a9f3b','aeb949','d6d36c'), 'oliveira': ('4f633c','697f45','8a9f58','a8b86e','ced694')}
for tintas in folhas.values():
    for tinta in tintas:
        foliage('Ribeira '+tinta,tinta)


def ramada(c,r,p,w,h,kind,many,core,middle):
    """One bough of a tree close by: large leaves in the shade inside, small ones that catch the light outside."""
    tones = ['Ribeira '+t for t in folhas[kind]]
    for i in range(24):
        a,z = 2.399*i+r.uniform(-.4,.4),r.uniform(-.8,.75)
        t = sqrt(1.-z*z)
        way = Vector((t*cos(a),t*sin(a),z))
        q = p+Vector((way.x*w,way.y*w,way.z*h))*r.uniform(.12,.62)
        side = Vector((-sin(a),cos(a),r.uniform(-.5,.5)))*w*r.uniform(.22,.33)
        tip = (way.cross(side).normalized()+way*r.uniform(-.4,.4))*w*r.uniform(.4,.62)
        panel(c,[q-tip*.5,q-side*.5,q+tip*.5,q+side*.5],tones[max(0,core-(i%3==0)+(i%5==0))])
    for i in range(many):
        z = 1.-2.*(i+.5)/many
        a = 2.399*i+r.uniform(-.4,.4)
        t = sqrt(1.-z*z)
        way = Vector((t*cos(a),t*sin(a),z))
        if way.y>.66 and z<.45 or (p-middle).dot(way)<-.55*(p-middle).length:
            continue
        q = p+Vector((way.x*w,way.y*w,way.z*h))*r.uniform(.78,1.13)
        across = Vector((-sin(a),cos(a),0.))
        tip = way*r.uniform(.2,.8)+across*r.uniform(-.9,.9)+up*r.uniform(-.7,.25)
        tip = tip.normalized()*r.uniform(.17,.255)
        side = tip.cross(way+up*.3).normalized()*r.uniform(.055,.08)
        k = 1.75+1.5*z+r.uniform(-1.15,1.15)
        panel(c,[q,q+tip*.45-side,q+tip,q+tip*.45+side],tones[max(0,min(4,round(k)))])


def arvore(u,w,h,kind='tília',wide=1.,puffs=11,many=100):
    """A tree of the square in its ring of stone, with a bench round it."""
    b,c = city_parts(),city_parts()
    r = Random(round(311*u+173*w+911*h))
    fork = Vector((r.uniform(-.03,.03)*h,r.uniform(-.02,.02)*h,.32*h))
    b.tube((0,0,-.02),fork,.031*h,walnut,.022*h,n=7)
    rx,rz = .28*wide*h,.34*h
    middle = Vector((fork.x,fork.y,h-rz))
    b.tube(fork,middle+up*rz*.4,.02*h,walnut,.007*h,n=5)
    for i in range(puffs):
        f = (i+.5)/puffs
        z = -.84+1.7*f
        t = sqrt(max(0.,1.-z*z*.94))
        a = 2.399*i+r.uniform(-.35,.35)
        p = middle+Vector((.68*rx*t*cos(a),.68*rx*t*sin(a),.74*rz*z))
        w_ = rx*r.uniform(.47,.62)
        haste(b,fork.lerp(middle,.55*f),p,.011*h,walnut,.004*h)
        ramada(c,r,p,w_,w_*r.uniform(.8,.98),kind,many,1 if f<.7 else 2,middle)
    lathe(b,0,0,[(.0,.86),(.34,.86),(.36,.8),(.36,.62),(.27,.6)],band,10)
    b.vertical(0,0,.2,.285,.61,'6a5540',n=10)
    beira(b,'Ribeira • Árvore da praça',u,w,walk+.004)
    ob = beira(c,'Linden canopy • Árvore da praça',u,w,walk+.004)
    ob['breeze'] = .33


def bancas():
    """Market stalls below striped awnings: fruit, bread, painted plates and flowers."""
    b,c,r = city_parts(),city_parts(),Random(77)
    for u,w,a,m,goods in ((-1.7,-18.3,.07,'c9473f','fruit'),(1.1,-18.1,-.02,casco_azul,'plates'),(11.9,-17.9,.03,'3f7a5e','bread'),(14.7,-18.1,-.06,'e0a83a','flowers')):
        f = Moldura(b,u,w,walk+.004,a)
        for x in (-.95,.95):
            for y in (-.6,.6):
                haste(f,(x,y,0),(x,y,1.62 if y<0 else 1.95),.03,ivory)
        f.block(0,-.1,.62,1.9,.95,.06,oak)
        f.face([(-.95,-.58,.04),(.95,-.58,.04),(.95,-.58,.6),(-.95,-.58,.6)],toldo)
        for i in range(8):
            x0,x1 = -1.12+.28*i,-.84+.28*i
            t = toldo if i%2 else m
            f.face([(x0,-1.05,1.5),(x1,-1.05,1.5),(x1,.75,2.),(x0,.75,2.)],t)
            f.face([(x0,-1.06,1.32),(x1,-1.06,1.32),(x1,-1.05,1.5),(x0,-1.05,1.5)],t)
        lume(f,0,-.2,1.6,.06,'honey')
        g = Moldura(c,u,w,walk+.004,a)
        for i in range(6):
            x = -.78+.31*i
            if goods in ('fruit','bread'):
                tones = ('d8402f','f0a92a','8fae3f','e8762f','c2352b','f2d15a') if goods=='fruit' else ('c98a4a','e0b071','a86a34','d9a05c','c98a4a','e6c48d')
                f.block(x,-.3,.7,.27,.4,.1,walnut)
                for j in range(3):
                    lume(f,x+(j-1)*.075,-.32+.07*(j%2),.78,.075,tones[(i+j)%6 if j else i])
            elif goods=='plates':
                f.add([(x+.12*cos(k*pi/3),-.3-.03*sin(k*pi/3),.8+.12*sin(k*pi/3)) for k in range(6)],[tuple(range(6))],(casco_azul,ivory,'f0c14b')[i%3])
                f.add([(x+.07*cos(k*pi/3),-.312-.03*sin(k*pi/3),.8+.07*sin(k*pi/3)) for k in range(6)],[tuple(range(6))],(ivory,casco_azul,casco_azul)[i%3])
            else:
                f.vertical(x,-.25+.1*(i%2),.65,.83,.075,('5b7f8f','c9cdd0')[i%2],.1,n=5)
                for j in range(5):
                    q = Vector((x+r.uniform(-.11,.11),-.25+.1*(i%2)+r.uniform(-.1,.1),r.uniform(.9,1.04)))
                    s = r.uniform(.05,.08)
                    panel(g,[q-Vector((s,0,0)),q-Vector((0,s,-.02)),q+Vector((s,0,0)),q+Vector((0,s,.02))],('e2506c','ffd046','fff6d8','b98ac8','d6402c')[(i+j)%5])
        gente(f,r.uniform(-.3,.3),.45,0,-pi/2,h=.92,r=r)
        for s in (-1,1):
            if r.random()<.8:
                gente(f,s*r.uniform(.25,.7),-1.35-r.uniform(0,.3),0,pi/2+r.uniform(-.4,.4),r=r)
    beira(b,'Ribeira • Bancas do mercado')
    ob = beira(c,'Linden canopy • Flores do mercado')
    ob['breeze'] = .2


def green():
    for u,w,h,kind,wide in ((-11.2,-24.8,5.,'tília',1.),(-5.4,-25.2,4.5,'oliveira',1.06),(18.4,-22.4,4.8,'tília',1.),(21.7,-25.,4.2,'oliveira',1.05)):
        arvore(u,w,h,kind,wide)


# --- On the river -----------------------------------------------------------------------------
espuma = ('f2f8f7','c3d6de','8fb0c2')


def meia_boca(t,tail,bow):
    if t>.02:
        return max(.035,(1.-((t-.02)/.48)**bow)**.62)
    return 1.-(1.-tail)*(max(0.,-.1-t)/.4)**2


def casco(f,l,w,lines,floor,tail=.74,bow=2.3,rake=.35):
    """A hull with its bow at +x. Its lines run upwards as (share of the beam, height, lift at the bow, paint above)."""
    plan = (-.5,-.47,-.38,-.2,0.,.17,.29,.38,.445,.485,.5)
    def loop(k,z,lift):
        side = []
        for t in plan:
            h = z+lift*max(0.,(t-.02)/.48)**2+.22*lift*max(0.,(-.2-t)/.3)**2
            side.append((t*l+rake*max(0.,h)*max(0.,(t-.28)/.22)**2,-.5*w*k*meia_boca(t,tail,bow),h))
        return side+[(x,-y,h) for x,y,h in side[::-1]]
    rows = [loop(*p[:3]) for p in lines]
    for low_,high_,p in zip(rows,rows[1:],lines):
        rings(f,[low_,high_],p[3],caps=False)
    panel(f,rows[-1],floor)


def esteira(x,d,a,l,w,n=50,k=1.,trail=1.3):
    """White water at the bow, two low waves that open out, and a churned trail."""
    b,r = city_parts(),Random(round(100*l+n))
    def sliver(x,y,t,s,h,a):
        c,e,z = cos(a),sin(a),.07+.0016*(11*len(b.fs)%31)
        b.face([(x-s*c,y-s*e,z),(x+h*e,y-h*c,z),(x+s*c,y+s*e,z),(x-h*e,y+h*c,z)],espuma[min(2,int(3*t))])
    for side in (-1,1):
        for i in range(n):
            t = (i+.8*r.random())/n
            e = (1.-.45*t)*r.uniform(.7,1.3)*k
            sliver((.47-1.9*t)*l,side*w*(.3+1.5*t**.85)+r.uniform(-.13,.13)*t*w,1.1*t,.55*e,(.05+.025*t)*e,pi-side*atan2(1.5*w,1.9*l))
    for i in range(round(1.6*n)):
        t = r.random()**1.5
        e = (1.-.35*t)*r.uniform(.6,1.25)*k
        sliver(-.49*l-trail*l*t,w*r.uniform(-.36,.36)*(1.+.6*t),t*r.uniform(.6,1.25),.48*e,.065*e,r.uniform(-.1,.1))
    b.draw('Douro • Esteira',x,d,waterline,a)


def proa(x):
    """Height of the planks in the bow of a rabelo."""
    t = x/5.27
    return .67+.84*t**3.3*(1.34+.42*t)


def crescente(f,paint,trim='f2c65f'):
    """The hull of a rabelo: flat, open, with both ends drawn up like a slice of melon. Ten and a half long."""
    ts = (-1.,-.95,-.85,-.7,-.5,-.25,0.,.25,.5,.7,.85,.95,1.)
    def loop(k,z,up_):
        side = []
        for t in ts:
            w = 1.27*(1.-.955*abs(t)**2.2)
            side.append((5.27*t,-k*w,z+up_*abs(t)**3.3*(1.34+.42*t)))
        return side+[(x,-y,h) for x,y,h in side[::-1]]
    lines = ((.56,-.36,.7,tar),(.93,.12,.78,tar),(.975,.4,.82,paint),(.99,.52,.83,trim),(1.,.58,.84,walnut),(1.03,.74,.84,walnut),(.93,.74,.84,walnut),(.9,.33,.7,walnut))
    rows = [loop(*p[:3]) for p in lines]
    for low_,high_,p in zip(rows,rows[1:],lines):
        rings(f,[low_,high_],p[3],caps=False)
    panel(f,rows[-1],convés)
    # Planks across the bow, where the crew stands.
    f.face([(2.6,-.95,proa(2.6)),(3.9,-.62,proa(3.9)),(3.9,.62,proa(3.9)),(2.6,.95,proa(2.6))],oak)
    for t in (-1.,1.):
        z = 1.34+.42*t
        f.tube((5.24*t,0,.7*z-.1),(5.46*t,0,.95+.84*z),.14,paint,.1,n=6)
        lume(f,5.48*t,0,1.02+.84*z,.13,ivory)


def leme(f,man=True,r=povo):
    """The raised bridge of the helmsman and the long steering oar."""
    f.block(-3.36,0,2.02,1.25,1.4,.1,walnut)
    for s in (-1,1):
        for x in (-3.9,-2.82):
            f.tube((x,s*.62,.4),(x+.08,s*.56,2.),.055,oak,n=4)
        f.tube((-3.92,s*.66,2.5),(-2.82,s*.66,2.5),.03,walnut,n=4)
        for x in (-3.92,-2.82):
            f.vertical(x,s*.66,2.06,2.5,.03,walnut,n=4)
    for i in range(5):
        f.block(-2.3-.1*i,0,.55+.32*i,.12,.5,.04,oak)
    f.tube((-2.3,0,2.72),(-7.6,-.5,.18),.08,walnut,.1,n=5)
    f.tube((-7.1,-.45,.42),(-8.3,-.58,-.12),.12,oak,.17,n=5)
    if man:
        gente(f,-2.95,.28,2.07,-.2,h=.78,coat='2f3a49',r=r)


def rabelo_de_vela(x,d,a,k):
    """A rabelo that comes up the river before the wind, with the big square sail full and casks piled on deck."""
    b = city_parts()
    f = Moldura(b,0,0,0,0,k)
    r = Random(1756)
    crescente(f,'b2382a')
    leme(f,True,r)
    # Casks in three layers.
    for i in range(5):
        pipa(f,-1.62+.86*i,0,.76,1.,0,(oak,walnut,oak)[i%3])
    for i in range(4):
        pipa(f,-1.19+.86*i,0,1.47,1.,0,(walnut,oak,oak)[i%3])
    for i in range(2):
        pipa(f,-.33+.86*i,0,2.18,1.,0,(oak,walnut)[i])
    m = -1.98
    top = 7.7
    f.vertical(m,0,.3,top,.11,walnut,.05,n=7)
    lume(f,m,0,top+.12,.11,'opal')
    f.face([(m,0,top-.05),(m,0,top-.42),(m+1.1,.75,top-.16)],bordeaux)
    way = Vector((-.62,.785,0.))
    out = Vector((.785,.62,0.))
    head,base = Vector((m+.18,.12,6.55)),Vector((m+.5,.4,2.55))
    f.tube(head-way*2.75,head+way*2.75,.075,oak,n=5)
    n,q = 14,11
    grid = []
    for j in range(q+1):
        t = j/q
        row = []
        for i in range(n+1):
            s = 2.*i/n-1.
            p = head.lerp(base,t)+way*s*(2.62-.22*t)
            row.append(p+out*1.25*(1.-abs(s)**2.4)*sin(pi*(.06+.8*t)))
        grid.append(row)
    for p,e in zip(grid,grid[1:]):
        for i in range(n):
            panel(f,[p[i],e[i],e[i+1],p[i+1]],'Pano cosido' if i%4==3 else creme)
    for s in (0,-1):
        c = grid[-1][s]
        f.tube(c,(m-1.9 if s==0 else m+2.6,(.9 if s else -.9),.95),.016,hemp,n=3)
        f.tube(grid[0][s],(m,0,top-.3),.016,hemp,n=3)
    for p in ((-5.1,0,1.9),(5.2,0,2.3),(m-.8,1.12,.85),(m+.8,1.12,.85),(m-.8,-1.12,.85),(m+.8,-1.12,.85)):
        f.tube(p,(m,0,top-.25),.017,hemp,n=3)
    # Half the crew stands in the bow.
    for x_,y_,t in ((3.05,.35,.2),(3.6,-.2,.6),(2.75,-.5,2.2)):
        gente(f,x_,y_,proa(x_),t,h=.76,r=r)
    b.draw('Douro • Rabelo à vela',x,d,waterline,a)
    esteira(x,d,a,10.5*k,2.4*k,60,1.25)
    ob = lamp('Douro • Vela',xyz(x-.6,d-5.2,.9),70,2.2,'ffd29a',xyz(x,d,waterline+4.3*k))
    noite(ob,70)


def noite(ob,power):
    for frame,phase in moments:
        key(ob.data,'energy',power*dict(day=0.,night=1.,dawn=.418,evening=.113,dusk=.845)[phase],frame)


def rabelo_de_passeio(x,d,a,k):
    """A long rabelo for visitors, with rows of benches below a striped awning."""
    b = city_parts()
    f = Moldura(b,0,0,0,0,k)
    r = Random(2024)
    crescente(Largo(f,1.24),casco_azul,'f7f3e8')
    g = Moldura(f,-1.25,0,0)
    leme(g,True,r)
    z0,z1 = 2.32,2.62
    us = [-2.5+.82*i for i in range(9)]
    for i,(u,v) in enumerate(zip(us,us[1:])):
        m = toldo if i%2 else casco_azul
        for s in (-1,1):
            f.face([(u,s*1.22,z0),(v,s*1.22,z0),(v,0,z1),(u,0,z1)],m)
            f.face([(u,s*1.23,z0-.2),(v,s*1.23,z0-.2),(v,s*1.22,z0),(u,s*1.22,z0)],m)
    for u in (us[0],us[4],us[8]):
        for s in (-1,1):
            f.vertical(u,s*1.13,.5,z0,.035,ivory,n=4)
    for i in range(9):
        u = -2.55+.82*i
        for s in (-1,1):
            f.block(u,s*.56,.62,.3,.78,.06,oak)
            for y in (.34,.78):
                if r.random()<.86:
                    passageiro(f,u,s*y,.66,r.choice((0.,0.,s*pi/2)),r)
    for u,y,t in ((3.6,.3,.1),(4.2,-.25,.5)):
        gente(f,u,y,proa(u/1.24)+.01,t,h=.78,r=r)
    for i in range(8):
        lume(f,us[i]+.41,-1.22,z0-.24,.05,'honey')
        lume(f,us[i]+.41,1.22,z0-.24,.05,'honey')
    b.draw('Douro • Rabelo de passeio',x,d,waterline,a)
    ob = lamp('Douro • Passeio',xyz(x+.7*cos(a),d+.7*sin(a),waterline+2.2*k),34,1.6,'ffc27c',xyz(x+.7*cos(a),d+.7*sin(a)-.4,waterline))
    noite(ob,34)
    esteira(x,d,a,13.*k,2.5*k,64,1.25)


class Largo(city_parts):
    """The same batch, only longer."""
    def __init__(self,b,k):
        super().__init__()
        self.b,self.k = b,k

    def add(self,vs,fs,m):
        self.b.add([(self.k*x,y,z) for x,y,z in vs],fs,m)


def rabelo_no_cais(x,d,a,k):
    """A rabelo at rest, the sail rolled up along its yard, some casks still on deck."""
    b = city_parts()
    f = Moldura(b,0,0,0,0,k)
    r = Random(1703)
    crescente(f,'2c6851','e9cf8f')
    leme(f,False)
    for i in range(4):
        pipa(f,-1.2+.9*i,0,.76,1.,0,(walnut,oak)[i%2])
    pipa(f,-.75,0,1.47,1.,0,oak)
    m,top = .1,7.2
    f.vertical(m,0,.3,top,.1,walnut,.045,n=7)
    lume(f,m,0,top+.1,.1,'opal')
    f.tube((m-2.9,-.5,4.9),(m+2.9,.5,5.15),.07,oak,n=5)
    for i in range(9):
        t,s = -1.+2.*(i+.06)/9,-1.+2.*(i+.94)/9
        f.tube((m+2.75*t,.47*t,4.87+.125*t-.1),(m+2.75*s,.47*s,4.87+.125*s-.1),.17,creme,.15,n=7)
    for p in ((-5.1,0,1.9),(5.2,0,2.3),(m-.8,1.12,.85),(m+.8,1.12,.85),(m-.8,-1.12,.85),(m+.8,-1.12,.85),(m-2.8,-.48,4.95),(m+2.8,.48,5.2)):
        f.tube(p,(m,0,top-.2),.017,hemp,n=3)
    gente(f,3.,.1,proa(3.),-1.2,h=.76,r=r)
    b.draw('Douro • Rabelo no cais',x,d,waterline,a)


def pontão(u,w):
    """The floating landing stage of the river trips, with its gangway and those who wait."""
    b = city_parts()
    z = waterline+.42
    b.block(u,w,z-.3,13.,2.5,.42,'4d565b')
    n = 26
    for i in range(n):
        b.block(u+13.*((i+.5)/n-.5),w,z-.03,13./n-.03,2.5,.09,(convés,'b57e4b')[i%2])
    for x in (-6.2,-2.1,2.1,6.2):
        for y in (-1.34,1.34):
            b.vertical(u+x,w+y,waterline-.5,z+1.25,.1,'5b6468',n=6)
            b.vertical(u+x,w+y,z+1.25,z+1.36,.12,ivory,.05,n=6)
    for x0,x1 in ((-6.2,-2.1),(2.1,6.2)):
        for h in (.42,.82):
            b.tube((u+x0,w-1.2,z+h),(u+x1,w-1.2,z+h),.022,ivory,n=3)
    # The gangway comes down from the quay.
    for s in (-1,1):
        b.tube((u+s*.62,-.4,walk+.06),(u+s*.62,w-1.1,z+.06),.05,'5b6468',n=4)
        b.tube((u+s*.62,-.4,walk+.86),(u+s*.62,w-1.1,z+.86),.03,ivory,n=4)
        for i in range(5):
            t = i/4
            y,h = -.4+(w-.7)*t,walk+(z-walk)*t
            b.vertical(u+s*.62,y,h+.05,h+.86,.02,ivory,n=3)
    b.face([(u-.6,-.4,walk+.075),(u+.6,-.4,walk+.075),(u+.6,w-1.05,z+.075),(u-.6,w-1.05,z+.075)],convés)
    # A small ticket office with a lit window.
    b.block(u+4.4,w-.35,z+.75,1.4,1.2,1.4,ivory)
    b.block(u+4.4,w-.35,z+1.5,1.7,1.5,.1,casco_azul)
    b.block(u+4.4,w-.96,z+.95,.9,.04,.5,'honey')
    r = Random(48)
    for x,y,t in ((-5.4,.2,1.2),(-4.9,-.5,1.8),(-4.2,.3,1.5),(-3.3,-.2,.4),(-2.8,.4,2.6),(-.9,.5,1.6),(1.3,.1,2.9),(1.9,-.4,.2),(3.,.6,1.4)):
        gente(b,u+x,w+y,z+.03,t,r=r)
    beira(b,'Ribeira • Pontão')


def cruzeiro(x,d,a):
    """A small white river cruiser with a sun deck."""
    b = city_parts()
    f = Moldura(b)
    l,w = 11.4,2.7
    casco(f,l,w,((.8,-.4,0.,'7f2b28'),(.95,.08,.03,casco_branco),(.99,.42,.12,casco_azul),(1.,.56,.16,casco_branco),(1.02,.9,.3,casco_branco),(.93,.9,.3,casco_branco),(.92,.74,.22,casco_branco)),convés,.86,2.9,.5)
    f.block(-.7,0,1.18,7.4,2.02,.96,casco_branco)
    for s in (-1,1):
        for i in range(10):
            f.block(-4.03+.74*i,s*1.02,1.24,.56,.03,.46,('honey','cool','honey','amber')[i%4])
    f.block(-.7,0,1.7,7.9,2.3,.08,casco_branco)
    f.block(1.9,0,2.12,1.5,1.5,.78,casco_branco)
    for s in (-1,1):
        f.block(1.95,s*.76,2.22,1.1,.03,.38,'cool')
    f.block(2.66,0,2.22,.03,1.2,.38,'cool')
    f.block(1.9,0,2.55,1.8,1.8,.07,casco_azul)
    r = Random(77)
    for s in (-1,1):
        for h in (2.,2.3):
            f.tube((-4.6,s*1.1,h),(1.1,s*1.1,h),.02,ivory,n=3)
        for i in range(7):
            f.vertical(-4.6+.95*i,s*1.1,1.74,2.32,.022,ivory,n=3)
        for x_ in (-4.2,-1.9):
            f.vertical(x_,s*.95,1.74,3.,.03,ivory,n=4)
    f.block(-3.05,0,3.04,2.7,2.2,.06,toldo)
    for i in range(12):
        gente(f,-4.3+.45*i+r.uniform(-.1,.1),r.uniform(-.8,.8),1.75,r.uniform(0,2*pi),h=.84,r=r)
    f.vertical(1.4,0,2.58,3.7,.03,ivory,n=4)
    lume(f,1.4,0,3.76,.07)
    b.draw('Douro • Barco de cruzeiro',x,d,waterline,a)
    esteira(x,d,a,l,w,54,1.2)


def oito(x,d,a,k=.55):
    """An eight with its cox."""
    b = city_parts()
    f = Moldura(b,0,0,0,0,k)
    l = 16.4
    rings(f,[[(x_*l,s*w,z) for s,z in ((-1.,.27),(-.62,-.08),(.62,-.08),(1.,.27),(0.,.33))] for x_,w in ((-.5,.02),(-.42,.13),(-.25,.27),(0.,.31),(.25,.27),(.42,.12),(.5,.02))],'f4efe2')
    r = Random(8)
    for i in range(8):
        u,s = 4.1-1.13*i,(-1)**i
        g = Moldura(f,u,0,.3,pi)
        lathe(g,-.16,0,[(0.,.2),(.4,.2),(.72,.23),(.88,.09)],'8f2230',5,stretch=1.35)
        lathe(g,-.12,0,[(.86,.09),(1.03,.155),(1.18,.12)],r.choice(peles),5)
        lathe(g,-.16,0,[(1.,.16),(1.15,.17),(1.26,.08)],r.choice(cabelos),5)
        for t in (-1,1):
            g.tube((-.1,t*.26,.68),(.42,t*.12-s*.1,.42),.06,peles[1],n=3)
            g.tube((0,t*.12,.1),(.62,t*.12,.22),.1,'27303f',.07,n=3)
        f.tube((u-.42,s*.02,.74),(u-.86,s*2.55,.12),.035,'f1e6d2',n=3)
        f.face([(u-.78,s*2.2,.26),(u-.96,s*2.24,.26),(u-1.08,s*3.,.05),(u-.84,s*2.98,.05)],'8f2230')
    g = Moldura(f,-5.3,0,.22)
    lathe(g,0,0,[(0.,.2),(.4,.2),(.68,.22),(.82,.08)],toldo,5,stretch=1.3)
    lathe(g,0,0,[(.8,.09),(.96,.16),(1.14,.08)],peles[0],5)
    b.draw('Douro • Oito com timoneiro',x,d,waterline,a)
    esteira(x,d,a,l*k,.6,20,.7,.7)


def caiaque(x,d,a,paint,coat,phase=1):
    b = city_parts()
    f = Moldura(b,0,0,0,0,.6)
    rings(f,[[(x_,s*w,z) for s,z in ((-1.,.12),(-.6,-.1),(.6,-.1),(1.,.12),(0.,.24*q))] for x_,w,q in ((-2.1,.02,1.),(-1.4,.18,1.),(-.5,.31,1.15),(.5,.31,1.15),(1.4,.18,1.),(2.1,.02,1.))],paint)
    lathe(f,-.05,0,[(.18,.2),(.55,.2),(.82,.23),(.95,.09)],coat,5,stretch=1.35)
    lathe(f,0,0,[(.93,.09),(1.09,.15),(1.24,.11)],peles[0],5)
    lathe(f,-.03,0,[(1.07,.16),(1.2,.17),(1.29,.08)],cabelos[1],5)
    p,q = (.45,-1.05,.62-.4*phase),(.45,1.05,.62+.4*phase)
    f.tube(p,q,.03,'f1e6d2',n=3)
    for e,s in ((p,-1),(q,1)):
        c = .12*s*phase
        f.face([(e[0],e[1]-.09,e[2]+.06),(e[0],e[1]+.32*s,e[2]+c-.05),(e[0]+.05,e[1]+.4*s,e[2]+c+.06),(e[0],e[1]+.05,e[2]+.12)],'f0b43c')
    for s in (-1,1):
        f.tube((0,s*.24,.78),(.42,s*.42,.62+.16*s*phase),.05,coat,.04,n=3)
    b.draw('Douro • Caiaque',x,d,waterline,a)
    esteira(x,d,a,2.5,.45,9,.6,.8)


def pescador(x,d,a):
    """A fisherman who stands in his small boat and draws in a net."""
    b = city_parts()
    f = bote(b,0,0,-.08,0,4.3,'3f7a5e')
    gente(f,-.5,0,.24,.15,h=.96,coat='e5ae3f')
    f.tube((-.3,-.2,.95),(1.6,-1.5,1.75),.022,walnut,.009,n=4)
    f.tube((1.6,-1.5,1.75),(1.9,-1.9,.1),.006,ivory,n=3)
    for i in range(4):
        s = .4-.07*i
        wire(f,[(1.1+s*cos(2*pi*q/8),s*.8*sin(2*pi*q/8),.4+.06*i) for q in range(9)],.04,'3f7a88',3)
    lathe(f,-1.5,.1,[(.3,.16),(.62,.2)],'c98a4a',7)
    b.draw('Douro • Pescador',x,d,waterline,a)


def corvos(x,d):
    """Old mooring posts with cormorants, two of them with their wings held out to dry."""
    b = city_parts()
    for u,w,h,t in ((0,0,1.7,.05),(1.5,.5,1.35,-.04),(-1.3,.7,1.1,.06)):
        b.tube((u,w,-.8),(u+t,w,h),.17,walnut,.14,n=7)
        b.tube((u+t,w,h),(u+t,w,h+.05),.15,'8d7a63',n=7)
    for u,w,h,spread,a in ((.05,0,1.75,True,-1.2),(1.46,.5,1.4,True,-1.9),(-1.24,.7,1.15,False,-.6)):
        f = Moldura(b,u,w,h,a,.95)
        f.tube((-.12,0,.08),(.06,0,.46),.11,'20242a',.13,n=6)
        f.tube((.06,0,.46),(.1,0,.72),.07,'20242a',.05,n=5)
        f.tube((.08,0,.74),(.32,0,.8),.045,'20242a',.015,n=4)
        f.tube((-.12,0,.12),(-.34,0,-.06),.06,'20242a',.09,n=4)
        if spread:
            for s in (-1,1):
                f.face([(.02,s*.09,.5),(.06,s*.42,.6),(-.06,s*.42,.2),(-.08,s*.09,.16)],'2c3138')
                f.face([(.06,s*.42,.6),(.0,s*.78,.42),(-.1,s*.66,.06),(-.06,s*.42,.2)],'20242a')
    b.draw('Douro • Corvos-marinhos',x,d,waterline,.2)


def gaivotas():
    """Gulls above the river, on the posts and on the edge of the quay."""
    b,r = city_parts(),Random(5)
    for u,w,z in ((-19.,14.,5.2),(-17.2,16.5,6.),(-8.4,23.4,2.4),(3.6,10.6,3.),(5.2,12.4,3.7),(22.6,30.,5.),(-21.5,30.,2.4),(12.4,5.,2.4),(29.6,9.,3.2),(-12.,40.,3.)):
        f = Moldura(b,u,w,waterline+z,r.uniform(0,2*pi),r.uniform(.62,.74))
        bank_ = r.uniform(-.35,.35)
        f.tube((-.36,0,0),(.3,0,.03),.06,'fffdf6',.075,n=4)
        f.tube((.3,0,.03),(.48,0,.02),.05,'fffdf6',.02,n=4)
        lift = r.uniform(.12,.3)
        for t in (-1,1):
            p = lambda x,y,h: (x,t*y,h+t*y*bank_)
            f.face([p(.2,.04,.04),p(.24,.5,lift+.05),p(-.04,.52,lift),p(-.14,.04,.02)],'fffdf6')
            f.face([p(.24,.5,lift+.05),p(-.04,1.14,lift*.8),p(-.1,1.1,lift*.75),p(-.04,.52,lift)],'b9c3c8')
    for u,z in ((-31.,.66),(20.6,.66),(34.2,.66),(1.35,.09)):
        f = Moldura(b,u,-.55,walk+z,r.uniform(1,3),.7)
        f.tube((-.4,0,.16),(.2,0,.24),.1,'b9c3c8',.12,n=5)
        f.tube((.2,0,.26),(.32,0,.46),.085,'fffdf6',.075,n=5)
        f.tube((.36,0,.46),(.54,0,.42),.03,'f0b43c',n=4)
        for s in (-1,1):
            f.tube((0,s*.05,0),(0,s*.05,.12),.015,orange,n=3)
    beira(b,'Douro • Gaivotas')


landscape()
platform()
rotunda()
campanile()
cloister()
quay()
river()
bridge()
metro()
frontage()
town()
cableway()
jardim()
esplanada()
festa_de_sao_joao()
horizon()
group('20  •  Ribeira do Porto')
cais_da_ribeira()
praca()
tables()
cais_people()
slip()
casario()
bancas()
green()
lanterns()
group('21  •  Vida no Douro')
pontão(-23.5,5.4)
rabelo_no_cais(-24.3,-85.4,-.16+turn,1.22)
rabelo_de_vela(21.18,-84.8,pi+.42,1.25)
rabelo_de_passeio(-.1,-71.88,.16,1.02)
cruzeiro(30.47,-32.86,.1)
oito(4.65,-24.13,pi-.06)
caiaque(5.47,-52.51,2.5,'d9402f','f0b43c')
caiaque(7.85,-56.82,2.75,'f0b43c','2f6f8f',-1)
pescador(-16.7,-69.2,.45)
corvos(-14.69,-87.68)
gaivotas()
