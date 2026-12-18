"""Vila Nova de Gaia from the Douro. A wine quay below the Serra do Pilar.

The church, choir and cloister share an axis above the escarpment. The
quay and the long eaves of the lodges follow the bend of the river. Depths
uphill are compressed, with the bridge entering the scene from Porto.
"""
from math import atan2, hypot, radians
from random import Random
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from city_districts import District, ridge
from hillside import aim_camera, foliage, key, moments

pitch = 11.413
distance = 1.967*focus
eye = radians(pitch)
aim_camera(xyz(0,-distance*cos(eye),4.701+distance*sin(eye)),pitch,547)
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


def grade(u,v):
    ripple = (.253*sin(.515*u+.196*v)+.143*sin(.971*u-.387*v)
              +.071*cos(2.17*u+.733*v))
    crest = (3.763+1.381*sin(.163*u-.619)+.91*cos(.651*v+.277*u)
             +.891*sin(.077*u+.319*v)+ripple)
    return walk+ease((v-7.716)/6.119)*crest-9.317*ease((v-20.114)/22.681)


def landscape():
    group('06  •  Rio Douro')
    # The river continues to the bottom of the tall frame with orbit guard.
    def wave(i,j):
        x,d = (i-194)*.483,-168.117+j*.308
        a = .679*cos(.673*d+.277*x)+.49*sin(.313*x-.487*d)
        swell = .024*cos(.934*d-.247*x+a)+.023*sin(1.777*d+.413*x+a)
        ripple = .014*cos(4.57*d+.641*x+.637*a)+.009*sin(6.911*d-1.771*x)
        return xyz(x,d,waterline+swell+ripple)
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .026
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .163
    grid_mesh('Douro',388,568,wave,'Fjord')
    def land(i,j):
        u,v = (i-191)*.459,1.173+.191*j
        return point(u,v,grade(u,v))
    grid_mesh('Almada • hillside',382,238,land,vine)
    ridge('São Félix',817,64.116,-.517,1.713,.657,('6b6a67','5c665c'),trees=236)
    ridge('Mafamude',911,51.416,.613,1.491,.443,('465a42','576342'),trees=251)
    ridge('Santa Marinha',647,43.117,.017,1.391,.327,('374426','455831'),trees=247)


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
    for j in range(30):
        b = city_parts()
        b.vertical(-.33,-3.167,.0,.963,.044,band,n=6)
        archivolt(b,.0,-3.196,.786,.291,.253,.067,.107,band,5)
        pane(b,.0,-3.387,.0,.779,1.151,'reveal')
        convent(b,'Claustro • Colunata',.0,v,.0,2*pi*j/30)


def quay():
    group('11  •  Cais de Gaia')
    grid_mesh('Road bed',156,18,
              lambda i,j: point(i-78.,.449*j,walk+.006),setts)
    b = city_parts()
    b.block(.0,.649,-.687,151.716,1.296,2.157,granite)
    b.block(.0,.041,walk-.171,151.716,.217,.179,cornice)
    b.block(.0,.027,waterline+.011,151.716,.169,.221,'564c3d')
    r = Random(113)
    for j in range(-68,69):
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
    for j in range(-107,108):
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
                b.block(x,v*1.074,.611,.373,.023,.33,'cool' if j%3==0 else 'curtain')
                if j in (0,5):
                    b.block(x,v*1.089,.447,.037,.027,.573,'zinc')
            b.block(u,v,.286,2.749,.041,.097,ivory)
            if i!=1:
                b.block(u+(i-1)*1.377,.0,.594,.043,.689,.417,'cool')
                b.block(u+(i-1)*1.374,side*.244,.294,.053,.119,.063,'opal')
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
            pts = [(.0,-c,h+rise),(a*s,-c,h),(a*s,c,h),(.0,c,h+rise)]
            panel(b,pts[::s],m)
            b.tube((.0,-c,h+rise),(a*s,-c,h),.069,orange,n=6)
            b.tube((a*s,-c,h),(a*s,c,h),.057,orange,n=6)
            n = round(d/.167)
            for i in range(n):
                v = (i+.5)*2*c/n-c
                b.tube((s*a,v,h),(.0,v,h+rise),.027,
                       r.choice((orange,'e17e36',roof,'cb5428')),n=3)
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
    )
    for i,row in enumerate(houses):
        casa(*row,i in (0,2,3,4,6,7))
    for u,m in ((11.391,granary),(16.417,granite),(33.166,granite),(38.191,granary)):
        lodge(u,3.811,4.976,8.37,3.773,m)


wharf = District('Afurada',241,.069)
lane = District('Rua do Pilar',726,.103)
grange = District('Jardim do Morro',331,.167)
crest = District('Santa Marinha',628,.239)
outskirts = District('Devesas',423,.319)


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
            if zone in (crest,outskirts):
                # Keep distant blocks below the balustrade behind the church.
                cap = 11.177+.746*sin(.313*u)-min(.0,t)*.19
                if -14.<x<4.6:
                    cap -= 1.19
                height = min(height,cap-.204*max(.0,t)-base-rise)
                if height<1.117:
                    continue
            zone.house(x,t,base,w,d,height,floors,r.choice(walls),r.choice(roofs),
                       turn+r.uniform(-.061,.059),style=style,rise=rise,
                       bays=max(2,round(w/(.841*h))),chimneys=r.randrange(2))

    for left,right in ((-66.1,-16.476),(40.833,65.3)):
        street(wharf,left,right,3.417,4.147,4.119,1.273,4)
    for left,right in ((-64.7,-17.861),(19.314,30.037),(41.016,64.34)):
        street(lane,left,right,9.897,3.716,3.507,1.317,4)
    for left,right in ((-64.1,-20.217),(3.417,62.647)):
        street(grange,left,right,14.487,3.237,3.671,1.181,4)
    for left,right in ((-65.,-20.047),(1.967,62.314)):
        street(crest,left,right,19.713,3.119,3.176,1.031,4)
    for left,right in ((-62.33,-19.774),(-4.683,60.097)):
        street(crest,left,right,24.176,2.773,2.417,.967,4)
    for d in (28.407,32.137):
        street(outskirts,-63.4,64.,d,2.476,2.476,.876,5)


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
    if v>13.41:
        zone = crest if v>22.7 else lane
        c.slots = {zone.tone(m):i for m,i in c.slots.items()}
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
    for v,step,h in ((2.397,4.94,2.791),(9.273,3.317,3.573),(14.371,2.741,3.493),
                     (19.321,2.619,2.741),(23.916,2.471,2.571),(27.729,2.146,2.371)):
        for i in range(round(116/step)):
            x = -58.+step*i+r.uniform(-1.,1.)
            if -19.773<x<(39.17 if v<10. else 2.941):
                continue
            t = v+r.uniform(-.049,.043)
            z = walk if v<3 else grade(x,t)
            tree(x,t,z,h*r.uniform(.739,1.217),r.choice(('plane','holm','olive')),int(v<20.))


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


def esplanada():
    group('18  •  Esplanadas')
    for u in (-34.17,-25.06,-17.01,-8.136,-1.723,5.991,9.514,14.641,21.53,28.331,35.741,43.871):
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
