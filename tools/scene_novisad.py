"""Novi Sad • Petrovaradin, downstream over the Danube.

The near bluff occupies the inside of a bend. Look along the terrace
past the old clock to the blue Varadin bridge and the double bowstrings
at Žeželj. Local distances are compressed towards the distant plain.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

from city_districts import District, ridge
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, ribbed_roof, rings, saloon, strollers, tyre_offset
from hillside import aim_camera

distance, pitch, focus = 231.14, 8.613, 4.443
aim_camera(xyz(0,-distance*cos(radians(pitch)),focus+distance*sin(radians(pitch))),
           pitch,327.7)
sc['orbit_target']=tuple(xyz(0,0,focus))
blocks=Plots()
g=Random(1748)
pick,rnd,roll=g.choice,g.uniform,g.random


def move(x,y,a,u,v):
    return x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v


def frame(a,b):
    x,y=a
    u,v=b
    return (x+u)*.5,(y+v)*.5,atan2(v-y,u-x),hypot(u-x,v-y)


def span(p,a,b,h,w,d,m):
    x,y,t,length=frame(a,b)
    q=city_parts()
    q.block(0,0,h,length,w,d,m)
    p.add([(*move(x,y,t,u,v),z) for u,v,z in q.vs],q.fs,m)


group('11  •  Kreč, bakar i pečena opeka')
for name,hi,lo,rough,metal,glow in [
    ('Malter','fffcf0','ecdbcd',.911,.00,.039),
    ('Slonovača','ffefdc','e5cdac',.838,.00,.013),
    ('Krečnjak','edcaa5','aa8877',.896,.00,.003),
    ('Venac','d7b296','977161',.846,.00,.005),
    ('Kajsija','ffdb90','d79b56',.883,.00,.023),
    ('Dunja','ffec9c','e4b55c',.911,.00,.021),
    ('Kukuruz','f0bf83','db8f58',.857,.00,.011),
    ('Ploča','b7947d','745450',.91,.00,.00),
    ('Opeka','cf7954','8d4338',.92,.00,.01),
    ('Grimiz','c76744','83332a',.927,.00,.00),
    ('Crveni','ad6c57','7c4532',.937,.00,.00),
    ('Terakota','ac4724','8f2616',.701,.035,.0),
    ('Biber','d77941','bb3b16',.844,.009,.0),
    ('Sleme','fc7e3b','ca432a',.677,.056,.004),
    ('Starost','6e5945','47322e',.587,.141,.0),
    ('Bakar','619486','2c5c57',.417,.357,.037),
    ('Tamni','30544a','182c2e',.423,.381,.012),
    ('Gvožđe','453e39','2b1a1a',.419,.369,.0),
    ('Drvo','733a22','452622',.767,.077,.013),
    ('Senka','44313a','22161a',.811,.122,.0),
    ('Sat','202532','070d19',.414,.02,.002),
    ('Zlato','ffca60','d98d24',.31,.577,.177),
    ('Kazaljke','fff3cc','ffe1aa',.421,.211,.396),
    ('Dunav','7396b7','3d444e',.231,.478,.019),
    ('Plavetnilo','526888','222635',.244,.344,.0),
    ('Vatra','f8b570','8e3914',.324,.251,.671),
    ('Zora','f28a45','692f14',.321,.227,.319),
    ('Lampa','fff3c0','ff9642',.196,.24,2.239),
    ('Most','a9d4e9','789abf',.426,.397,.014),
    ('Bluza','457dc8','1a3070',.399,.441,.008)]:
    surface(name,hi,rough,metal,(lo,(5.3,6.683,5.174),.017),glow)
snow,ivory,stone,marl='Malter','Slonovača','Krečnjak','Venac'
ochre,buff,peach,flag='Kajsija','Dunja','Kukuruz','Ploča'
brick,red,brown,roof,tile,top='Opeka','Grimiz','Crveni','Terakota','Biber','Sleme'
aged,copper,verdigris,iron,door,shadow='Starost','Bakar','Tamni','Gvožđe','Drvo','Senka'
dial,gilt,letters='Sat','Zlato','Kazaljke'
glazing,sky,flame,amber,light,metal,cobalt='Dunav','Plavetnilo','Vatra','Zora','Lampa','Most','Bluza'
glass=[glazing,sky,sky,shadow,shadow,sky,flame,amber]
surface('Zelen','a19f4c',.89,texture=('50612e',(.761,1.161,.647),.103))
surface('Vrba','85a048',.91,texture=('4e632f',(.877,.759,.917),.117))
surface('Pod','e6caae',.91,texture=('ac9281',(3.43,2.7,2.638),.061))
surface('Put','8b807a',.86,texture=('605653',(4.55,6.443,3.683),.037))


# The clock belongs to the bastion. All four dials have the long hour
# hand, large enough for the pilots down on the river to read it.
group('12  •  Pijani sat')
corner=(4.644,-.814)
rot=.397
court=6.018
tower_scale=1.168
width=2.158
clock_z=2.048
b=city_parts()
b.block(0,0,1.514,width,width,3.028,snow)
for h,r,t,m in [(.091,.117,.182,marl),(.236,.087,.114,stone),
                (.311,.126,.06,ivory),(.929,.039,.062,ivory),
                (2.978,.041,.171,ivory),(3.044,.106,.059,stone),
                (3.096,.144,.066,snow),(3.155,.17,.057,verdigris)]:
    b.block(0,0,h,width+2*r,width+2*r,t,m)
for s in [-1,1]:
    for t in [-1,1]:
        b.block(s*(width/2-.087),t*(width/2-.087),1.622,.214,.214,2.63,ivory)

# Curved sheet-metal cap and the square timber lantern.
profiles=[(3.151,2.564),(3.227,2.514),(3.268,2.431),(3.394,2.016),
          (3.543,1.684),(3.684,1.437),(3.886,1.236),(3.958,1.201)]
frieze(b,0,0,[(z,w,w) for z,w in profiles],copper)
for i,((z,w),(h,l)) in enumerate(zip(profiles,profiles[1:])):
    for side in range(4):
        for j in [-1.,-.48,0,.48]:
            b.tube((*move(0,0,side*pi/2,j*w/2,-w*.502),z+.009),
                   (*move(0,0,side*pi/2,j*l/2,-l*.502),h+.009),.014,verdigris,n=4)
b.block(0,0,4.243,1.193,1.193,.605,copper)
for h,r,t,m in [(3.988,1.287,.093,verdigris),(4.068,1.266,.061,copper),
                (4.498,1.278,.117,copper),(4.58,1.39,.061,verdigris)]:
    b.block(0,0,h,r,r,t,m)
for s in [-1,1]:
    for t in [-1,1]:
        b.block(s*.55,t*.55,4.277,.144,.144,.386,verdigris)
frieze(b,0,0,[(z,w,w) for z,w in [(4.594,1.45),(4.668,1.382),(4.728,1.091),
                                (4.863,.834),(4.977,.676),(5.081,.473),(5.183,.174)]],copper)
lathe(b,0,0,[(5.125,.122),(5.216,.087),(5.234,.044),(5.281,.044),
             (5.339,.114),(5.452,.114),(5.516,.034),(5.94,.017)],gilt,12)
polygon(b,[(.012,5.702),(.317,5.736),(.215,5.812),(.347,5.925),(.019,5.893)],
        -.013,.026,gilt)
for q in [0,pi/2]:
    b.tube((-.244*cos(q),-.244*sin(q),5.624),(.244*cos(q),.244*sin(q),5.624),.014,gilt,n=6)
    for side in [-1,1]:
        b.vertical(side*.228*cos(q),side*.228*sin(q),5.596,5.667,.028,gilt,n=6)
b.draw('Kula',*corner,court,rot).scale=(tower_scale,)*3


for face in range(4):
    b=city_parts()
    y=-width/2-.012
    b.tube((0,y+.021,clock_z),(0,y-.024,clock_z),.794,stone,n=48)
    b.tube((0,y-.024,clock_z),(0,y-.049,clock_z),.758,dial,n=48)
    archivolt(b,0,y-.067,clock_z,.712,.712,.012,.027,gilt,40,stop=tau)
    # Hand-laid Roman numerals. Compensate for the narrowing radius.
    for j,mark in enumerate(('XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI')):
        def marker(x,z,v):
            t=tau*j/12
            return x*cos(t)+z*sin(t),y+v,clock_z+z*cos(t)-x*sin(t)

        b.tube(marker(0,.663,-.056),marker(0,.691,-.056),.012,gilt,n=5)
        for i,c in enumerate(mark):
            dx=(i-.5*(len(mark)-1))*.071
            a=.64
            z=.479
            if c=='I':
                b.tube(marker(dx,a,-.057),marker(dx*.777,z,-.057),.011,letters,n=4)
            else:
                for s in [-1,1]:
                    b.tube(marker(dx+s*.039,a,-.057),
                           marker((dx-(s*.031 if c=='X' else 0))*.777,z,-.057),.011,letters,n=4)
    for t,r,w in [(10.157*tau/12,.642,.036),(9*tau/60,.366,.029)]:
        b.tube((-.12*sin(t),y-.096,clock_z-.12*cos(t)),(r*sin(t),y-.096,clock_z+r*cos(t)),
               w,letters,tip=w*.65,n=6)
    b.tube((0,y-.059,clock_z),(0,y-.153,clock_z),.067,gilt,n=10)
    if face==0:
        arch(b,0,y,.03,.416,.751,.154,door)
        archivolt(b,0,y-.054,.61,.209,.173,.061,.119,stone,8)
        for s in [-1,1]:
            b.block(s*.238,y,.311,.062,.125,.623,stone)
        b.block(0,y-.015,.33,.013,.026,.673,shadow)
        b.block(-.071,y-.028,.347,.067,.063,.033,gilt)
    else:
        b.block(0,y,.461,.229,.058,.31,ivory)
        b.block(0,y-.032,.461,.15,.034,.251,aged)
    for s in [-1,1]:
        arch(b,s*.217,-.61,4.096,.331,.316,.151,dial,8)
        for j in range(3):
            b.block(s*.217,-.623,4.143+.059*j,.306,.033,.011,verdigris)
    b.draw('Časovnik',*corner,court,rot+pi*face/2).scale=(tower_scale,)*3


# The upstream extreme of the rampart projects over a lower covered walk.
# Independent solid coping and catch lights on the iron rails ensure the
# upper promenade still reads against the intricate roofscape behind it.
group('13  •  Gornja tvrđava')
rampart=[(28.64,-15.821),(15.45,-11.237),(10.363,-9.493),
         (10.681,-5.702),(2.009,-3.562),(2.448,2.555),(5.368,5.713),
         (7.936,4.857),(9.317,8.471),(20.228,11.994),(36.899,6.382)]
lower=[(31.63,-24.187),(13.89,-16.927),(8.283,-12.528),
       (9.029,-8.774),(-.043,-5.061),(.805,-2.144),(1.598,3.512),
       (4.363,7.386),(6.651,7.218),(10.684,13.773),(45.,11.36)]
edge_z=3.524


def fort(border,h,parapet):
    # Clockwise perimeter, exterior on the left.
    k=city_parts()
    rows=[(u,v,h) for u,v in reversed(border)]
    k.add(rows,[tuple(range(len(rows)))],'Pod' if parapet else 'Zelen')
    for j,(p,q) in enumerate(zip(border,border[1:]+border[:1])):
        x,d,t,w=frame(p,q)
        b=city_parts()
        r=.393 if parapet else .574
        rings(b,[[(-a,-.215,z),(a,-.215,z),(a,v,z),(-a,v,z)]
                 for a,v,z in [(w*.5+.306,r,-.024),(w*.5+.072,0,h)]],brick if parapet else brown)
        b.block(0,0,h-.202,w+.088,.431,.197,marl)
        b.block(0,.012,h-.097,w+.168,.516,.162,stone)
        b.block(0,.008,h+.028,w+.167,.532,.075,ivory)
        # The wall has projecting buttresses, a patterned string course,
        # weathered infill and a deep, shadowed drainage slot between bays.
        step=w/max(1,round(w/2.286))
        for l in range(round(w/step)):
            u=-w*.5+step*(l+.5)
            b.block(u,.074,h-.389,.131,.083,.15,shadow)
            b.block(u,.096,h-.482,.192,.175,.067,stone)
            f=u-step*.5
            rings(b,[[(f-.222,-.081,.114),(f+.222,-.081,.114),(f+.222,r+.211,.114),(f-.222,r+.211,.114)],
                     [(f-.134,-.103,h-.344),(f+.134,-.103,h-.344),(f+.134,.187,h-.344),(f-.134,.187,h-.344)]],brown)
            b.block(f,.062,h-.358,.369,.397,.103,stone)
            for i in range(11 if parapet else 9):
                u0=rnd(-.376,.376)*step+u
                z=rnd(h*.674,h-.566)
                b.block(u0,r*(1-z/h)+.003,z,rnd(.078,.324),.027,rnd(.038,.073),
                        pick([red,brick,brown,marl]))
        if parapet and j<9:
            n=max(2,round(w/.341))
            for i in range(n+1):
                b.block(-w/2+w*i/n,.026,h+.222,.024,.024,.379,iron)
            for z in [.186,.411]:
                b.block(0,.025,h+z,w+.014,.036,.025,iron)
        elif j<10:
            b.block(0,.003,h+.184,w+.121,.361,.326,brown)
            b.block(0,.003,h+.362,w+.181,.459,.063,stone)
        b.draw('Bastion' if parapet else 'Bedem',x,d,0,t)
    k.draw('Paradni plato',0,0,0)


fort(rampart,court,True)
fort(lower,edge_z,False)
group('14  •  Dunav')


def bank(y):
    return (.768+.304*y+.00091*y*y if y>=0 else
            .768-5.814*(1-exp(y/18.9))+.276*sin(y*.202)+10.803*(1-exp(-max(0,-y-9)**2/2135)))


def city_edge(y):
    return -15.63+.236*y+.00044*y*y


# Terminate both riverbanks and the water inside the near wooded ridge.
# The far edge of an unrestricted water plane cuts through the sky on tilt.
grid_mesh('Inlet',129,98,lambda i,j:xyz((i-63)*1.864,-169+j*2.377,0),'Fjord')
grid_mesh('Road bed',72,90,lambda i,j:xyz(city_edge(-137+j*2.222)-1.517*(72-i),-137+j*2.222,.371),'Pod')


def bluff(u,y):
    h=.1 if u<.2 else .597
    k=min(1,max(0,(u-1.193)/3.741))
    crown=min(1,max(0,(13.626-y)/4.927))
    if y<-13:
        crown*=max(.088,min(1,(y+49)/36.))
    return h+k*crown*(2.357+.314*sin(.426*y+.193*u)+.221*sin(.949*u+.263*y))


def stonebank(i,j):
    y=-133+1.926*j
    u=i*1.119-.217
    return xyz(bank(y)+u,y,-.043 if not i else bluff(u,y))


grid_mesh('Sunlit hillside',82,102,stonebank,'Zelen')


def hillside_z(x,d):
    # Interpolate the actual terrain grid under a root or a lamp foot.
    t=(d+133)/1.926
    j=int(t)
    y=-133+j*1.926
    q=t-j
    u=x-bank(y)*(1-q)-bank(y+1.926)*q
    i=int((u+.217)/1.119)
    r=(u+.217)/1.119-i
    return ((1-r)*((1-q)*stonebank(i,j).z+q*stonebank(i,j+1).z)
            +r*((1-q)*stonebank(i+1,j).z+q*stonebank(i+1,j+1).z))


def outside(x,d,margin):
    # The outer walks and the trees below them have different foundations.
    inside=False
    for (a,b),(u,v) in zip(lower,lower[1:]+lower[:1]):
        t=max(0,min(1,((x-a)*(u-a)+(d-b)*(v-b))/((u-a)**2+(v-b)**2)))
        if hypot(x-a-t*(u-a),d-b-t*(v-b))<margin:
            return False
        if (b>d)!=(v>d) and x<a+(u-a)*(d-b)/(v-b):
            inside=not inside
    return not inside


group('15  •  Varadinski i Žeželjev most')


def crossing(a,b,y,z,t,arch_spans):
    # Local x follows the carriageway. Keep both faces separate so they
    # recede against each other when the phone rolls off the central view.
    p=city_parts()
    color=ivory if arch_spans else cobalt
    width=.792 if arch_spans else 1.264
    half=.5*width
    p.block(b/2,0,-.211,b+2.26,width-.132,.296,color)
    p.block(b/2,0,-.051,b+2.438,width,.119,'Put')
    for s in [-1,1]:
        p.block(b/2,s*half,.027,b+2.447,.166,.129,stone)
        p.block(b/2,s*(half+.084),-.05,b+2.447,.054,.11,metal)
        for j in range(2):
            p.block(b/2,s*(half+.061),.143+j*.099,b+2.423,.032,.025,ivory)
        for j in range(round(b/.353)):
            p.block(.353*j,s*(half+.061),.152,.022,.022,.194,ivory)
        if arch_spans:
            p.block(b/2,s*.171,.032,b+2.144,.038,.052,iron)
            p.block(b/2,s*.275,.039,b+2.144,.051,.061,iron)
        else:
            p.block(b/2,s*.451,.017,b+2.36,.039,.018,ivory)
    n=round(b/.651)
    for j in range(n):
        p.block(.327+j*.651,0,.014,.327,.099 if arch_spans else .036,.018,iron if arch_spans else snow)
    for x in ([.163,.439*b,b-.086] if arch_spans else [.037,b*.167,b*.753,b]):
        lathe(p,x,0,[(-z-.113,.391),(-.557,.304),(-.417,.383),(-.281,.389)],marl,
              10,stretch=2.33)
        p.block(x,0,-.286,.813,width+.309,.181,stone)
        if not arch_spans:
            for s in [-1,1]:
                # Tapered haunches along the steel girder.
                length=2.684 if .1*b<x<.9*b else 1.476
                polygon(p,[(x+s*u,-v) for u,v in [(0,.626),(length*.297,.44),(length,.314),
                                                   (length,.144),(0,.171)]][::s],
                        -half+.04,width-.08,cobalt)
    if arch_spans:
        for start,stop,rise in [(.127,b*.439-.09,2.165),(b*.439+.09,b-.087,2.874)]:
            for s in [-1,1]:
                cy=(start+stop)/2
                sy=s*(half-.035)
                r=(stop-start)/2
                def rib(k):
                    return cy+k*r,sy*(1-.262*(1-k*k)),rise*(1-k*k)+.039
                for j in range(24):
                    a1=rib(-1+j/12)
                    a2=rib(-1+(j+1)/12)
                    p.tube(a1,a2,.072,ivory,n=6)
                    if j%2 and 1<=j<=23:
                        zz=rib(-1+(j+1)/12) if j<13 else rib(-1+(j-1)/12)
                        p.tube((a1[0],sy,.058),zz,.011,stone,n=4)
                        p.tube((a1[0],sy,.068),a1,.012,snow,n=4)
                    if j%3==0 and s==1:
                        p.tube(a1,(a1[0],-a1[1],a1[2]),.031,ivory,n=4)
    else:
        for s in [-1,1]:
            for j in range(8):
                w=j*b/7
                v=s*(half+.064)
                p.vertical(w,v,.035,.958,.019,metal,n=5)
                p.tube((w,v,.874),(w,s*.409,1.097),.018,metal,n=5)
                p.block(w,s*.411,1.078,.091,.178,.043,light)
        for lane in [-1,1]:
            for j in range(3):
                i=1.587+j*6.364+(lane==1)*2.851
                saloon('Most • automobil',*move(a,y,t,i,.26*lane),z+.0085-tyre_offset(.743),.743,
                       t+(pi if lane>0 else 0),pick(['df613e','996548','e7d6af','f3e7dc','424e77']))
    p.draw('Žeželj' if arch_spans else 'Varadin',a,y,z,t)


def sweep(b,path,offset,width,top,bottom,mat):
    # Sweep from one cross-section to the next. The embankment continues
    # below grade, and the surface and its edges meet the bridge deck.
    sections=[]
    for x,d,a,z in path:
        sections.append([(*move(x,d,a,0,offset+s*width/2),z+v if v is not None else -.117)
                         for s,v in ((-1,bottom),(1,bottom),(1,top),(-1,top))])
    rings(b,sections,mat)


def approach(label,route,base_width):
    p=city_parts()
    sweep(p,route,0,base_width,-.056,None,marl)
    sweep(p,route,0,1.264,0,-.071,'Put')
    for s in (-1,1):
        sweep(p,route,s*.632,.166,.083,-.126,stone)
        sweep(p,route,s*.451,.032,.006,-.007,ivory)
    p.draw(label,0,0,0)


def street_bridge(x,length,y,z,angle):
    crossing(x,length,y,z,angle,False)
    # The riverside street curves onto Varadin. Its grade eases to
    # horizontal at the start of the steel span.
    level=z+.0085
    u,v=move(x,y,angle,-1.219,0)
    cx,cy=move(u,v,angle,0,-1.912)
    route=[]
    for i in range(13):
        a=1.647+(angle-1.647)*i/12
        q,r=move(cx,cy,a,0,1.912)
        route.append((q,r,a,level))
    px,pd=city_edge(5.68)-2.441,5.68
    q,r=route[0][:2]
    for i in range(7,-1,-1):
        k=i/8
        h=.4035+(level-.4035)*k*k*(3-2*k)
        route.insert(0,(px+(q-px)*k,pd+(r-pd)*k,1.647,h))
    approach('Varadin • prilaz',route,1.265)

    # The eastern abutment meets a vaulted entrance cut into the
    # sloping bastion. Place the portal on the wall's own bearing.
    x0,y0=move(x,y,angle,length+1.219,0)
    x1,y1=move(x,y,angle,length+2.661,0)
    route=[(x0,y0,angle,level),(x1,y1,angle,level)]
    approach('Varadin • obala',route,1.268)
    a=frame(lower[8],lower[9])[2]
    p=city_parts()
    arch(p,0,-.407,0,1.814,1.423,.593,shadow,18)
    archivolt(p,0,-.54,.83,.907,.593,.157,.571,stone,18)
    for s in (-1,1):
        p.block(.985*s,-.271,.421,.16,.542,.842,stone)
        p.block(.985*s,-.289,.84,.259,.573,.082,ivory)
    p.draw('Tunel • kapija',*move(x,y,angle,length+2.421,0),level,a+pi)


def rail_bridge(x,length,y,z,angle):
    crossing(x,length,y,z,angle,True)
    p=city_parts()
    for start,sgn,distance,height in ((-1.219,-1,8.168,.371),(length+1.219,1,8.61,.597)):
        route=[]
        for i in range(11):
            t=i/10
            a,b=move(x,y,angle,start+sgn*t*distance,0)
            h=z+.0085+(height-z+.024)*t*t*(3-2*t)
            route.append((a,b,angle,h))
        if sgn<0:
            route.reverse()
        sweep(p,route,0,.817,0,None,marl)
        for s in (-1,1):
            sweep(p,route,s*.171,.038,.049,0,iron)
            sweep(p,route,s*.275,.051,.061,0,iron)
    p.draw('Žeželj • nasip',0,0,0)


street_bridge(-13.772,20.069,14.85,1.522,-.237)
rail_bridge(-8.226,22.511,38.614,1.44,-.234)
ridge('Bačka',1791,79.268,2.656,1.526,.583,('8d845f','53583c','939866'),trees=233)
ridge('Salaši',1841,65.48,2.035,.836,.404,('969756','45583c','738441'),trees=238)

# Downriver, keep both banks of willows visible between the cables.
for i,(dep,veil) in enumerate([(57.6,.549),(48.43,.482),(43.987,.37),(33.75,.31),
                               (25.71,.254),(19.72,.186),(15.772,.146),(8.283,.103)]):
    side=District('Grad • '+str(i),1526+11*i,veil)
    for s in [-1,1]:
        if s>0 and dep<14.:
            continue
        setback=6.9 if i==6 else 5.725 if i==7 else 2.793
        rim=city_edge(dep)-setback if s<0 else bank(dep)+2.735
        for j in range(12):
            w=rnd(2.359,4.913)
            x=rim+s*w*.5
            rim+=s*(w+rnd(.196,.914))
            d=dep+rnd(-.322,.306)
            if i==3 and s>0 and j<3:
                d+=2.612-.771*j
            h0=.371 if s<0 else .589
            n=pick([2,2,3,3,4,5])
            if s>0:
                n=pick([1,2,2,3])
            h=rnd(.651,.83)*n
            roof_style=pick(['hip','gable','hip'])
            if s<0 and j in (2,5,8) and i in (2,4,5):
                # The pale postwar blocks behind Dunavski park.
                n+=5
                h=.569*n
                roof_style='hip'
            depth=rnd(2.338,3.316)
            wall=pick([peach,buff,ochre,stone,snow,ivory])
            cover=pick([tile,roof,roof,tile,aged,brick])
            turn=rnd(-.13,.16)
            blocks.reserve(x,d,w,depth+.08,turn,fixed=True)
            side.house(x,d,h0,w-.102,depth,h,n,wall,cover,turn,style=roof_style,
                       bays=4,rise=rnd(.45,.986) if n<7 else .112,
                       chimneys=1 if n<6 else 0,dormers=j%3==1 and i>2)
    if dep<23.:
        for k in range(3):
            y=dep+k*1.414
            h=rnd(1.531,2.456)
            if 12.6<y<16.845:
                continue
            city_tree(city_edge(y)-1.402,y,.371,h,1.172,twigs=False,blocks=blocks)

# The quay returns around a curve. A pale string course just above the
# water follows it, including the portion visible from beneath the deck.
for i in range(25):
    y=-53.598+4.613*i
    a=(city_edge(y),y)
    b=(city_edge(y+4.613),y+4.613)
    p=city_parts()
    span(p,a,b,.086,.237,.61,marl)
    span(p,a,b,.376,.316,.144,stone)
    span(p,a,b,.49,.079,.121,snow)
    p.draw('Kej',0,0,0)
    if 10.21<y<17.85:
        continue
    if -29<y<27:
        city_tree(a[0]-.65,y,.371,rnd(1.922,2.414),1.118,twigs=False,blocks=blocks)
for i in range(9):
    y=12.258+1.934*i
    if 30<y<36.45:
        continue
    city_tree(bank(y)+1.131,y,.531,rnd(1.593,2.575),rnd(.994,1.336),twigs=False)


group('16  •  Duga kasarna i oficirski paviljon')


def casement(p,u,v,h,w,k,lit=True):
    p.block(u,v,h,w+.067,.073,k+.079,ivory)
    p.block(u,v-.036,h,w,.041,k,pick(glass if lit else glass[:6]))
    p.block(u,v-.068,h-k*.5-.047,w+.136,.166,.053,snow)
    p.block(u,v-.072,h+k*.5+.075,w+.179,.157,.088,snow)
    p.block(u,v-.056,h,.023,.026,k,ivory)
    p.block(u,v-.056,h+k*.146,w,.023,.026,ivory)


def quarters(x,d,a,z,L,W,H,count,shade,front=False):
    blocks.reserve(x,d,L+.52,W+.52,a,fixed=True)
    p=city_parts()
    p.block(0,0,H*.5,L,W,H,shade)
    for k,m,w,t in [(.137,stone,.19,.274),(.309,ivory,.114,.087),(.5*H,ivory,.156,.148),
                    (H-.167,ivory,.157,.117),(H-.073,snow,.292,.082),(H-.009,aged,.403,.089)]:
        p.block(0,0,k,L+w,W+w,t,m)
    for s in [-1,1]:
        for q in [-1,1]:
            p.block(s*(.5*L-.131),q*(.5*W-.131),.5*H,.312,.312,H-.213,ivory)
            for j in range(1,8):
                p.block(s*(.5*L-.142),q*(.5*W-.142),.259+.321*j,.363,.363,.26,snow)
    rise=W*.29
    ridge_length=L-.737*W
    seams=round((ridge_length-.31)/.272)
    ribbed_roof(p,0,0,(H,L+.367,W+.367),(H+rise,ridge_length,.079),
                [.272*(i-(seams-1)/2) for i in range(seams)],roof,tile,.029)
    p.block(0,0,H+rise,L-.723*W,.096,.089,top)
    for s in [-1,1]:
        for q in [-1,1]:
            p.tube((s*(L+.39)*.5,q*(W+.39)*.5,H),(s*(L-.737*W)*.5,0,H+rise),.067,top,n=7)
    # Set the stacks on the ridge, clear of the two triangular hips.
    stacks=4 if ridge_length>5 else 2
    for j in range(stacks):
        u=(ridge_length-.753)*(j/(stacks-1)-.5)
        p.block(u,0,H+rise+.213,.274,.289,.566,buff)
        p.block(u,0,H+rise+.474,.367,.39,.063,ivory)
        p.block(u,0,H+rise+.516,.411,.443,.041,roof)
        p.block(u,0,H+rise+.543,.217,.237,.022,shadow)
        if j==2:
            continue
        v=-W*.331
        p.block(u,v,H+rise*.483,.439,.566,.418,ochre)
        p.block(u,v-.291,H+rise*.517,.25,.036,.221,glazing)
        frieze(p,u,v,[(H+rise*.634,.545,.654),(H+rise*.859,.05,.621)],roof)
    p.draw('Kasarna',x,d,z,a)
    for k in range(4):
        if k==2:
            continue
        p=city_parts()
        side=(-W if k%2==0 else -L)*.5
        n=count if k%2==0 else 4
        step=((L if k%2==0 else W)-.376)/n
        for j in range(n):
            u=(j-(n-1)*.5)*step
            for level in [0,1]:
                if level==0 and front and k==0:
                    q=step*.77
                    arch(p,u,side-.041,0,q,H*.433,q*.445,pick([shadow,shadow,aged,amber]),8)
                    archivolt(p,u,side-.097,H*.433-q*.445,q/2,q*.445,.07,.172,ivory,8)
                    for s in [-1,1]:
                        v=u+s*(q*.5+.036)
                        p.block(v,side-.041,H*.157,.071,.108,H*.329,ivory)
                        p.block(v,side-.047,H*.433-q*.445,.134,.193,.061,snow)
                else:
                    casement(p,u,side,.5*H*(level+.506),min(.43,.425*step),.239*H)
        p.draw('Konak',x,d,z,a+k*pi/2)


# Both courts follow the south curtain wall. The arcade returns at a
# right angle, with a footpath between the two sets of eaves.
axis=frame(rampart[0],rampart[1])[2]-pi
quarters(14.06,2.526,axis,court,11.38,4.161,2.869,12,ochre,True)
quarters(18.537,-6.432,axis+pi/2,court,7.233,3.865,2.954,7,peach)
quarters(23.73,1.533,axis,court,5.051,3.814,2.436,4,buff)

# Small café on the belvedere.
people=['e7ca87','f4efe6','596eab','4b3d32','62342a','3482a3','d1483a','74374e']
b=city_parts()
guests=[]
for i in range(4):
    x,d=move(8.388,-.133,axis,i*1.313,0)
    z=court
    b.vertical(x,d,z,z+.868,.023,iron,n=6)
    b.vertical(x,d,z+.219,z+.258,.226,stone,n=12)
    b.vertical(x,d,z+.781,z+.866,.564,ivory,tip=.043,n=9)
    b.vertical(x,d,z+.746,z+.784,.568,pick([snow,buff]),n=9)
    for a in [0,pi,4.713]:
        tx=x+.342*cos(a)
        td=d+.342*sin(a)
        b.block(tx,td,z+.143,.147,.173,.039,door)
        b.block(tx,td,z+.068,.055,.052,.137,aged)
        if roll()<.57:
            # A seated diner faces the table, with a lap above the seat
            # and both shoes on the flagstones.
            b.vertical(tx,td,z+.159,z+.321,.047,people[i],tip=.054,n=6)
            b.vertical(tx,td,z+.308,z+.372,.028,'c58e73',tip=.033,n=6)
            b.vertical(tx,td,z+.359,z+.391,.037,'49342a',tip=.024,n=6)
            for s in (-1,1):
                u,v=move(tx,td,a,0,.026*s)
                q,r=move(tx,td,a,-.093,.026*s)
                b.tube((u,v,z+.182),(q,r,z+.163),.021,'354363',n=5)
                b.tube((q,r,z+.164),(q,r,z+.012),.019,'354363',n=5)
                b.vertical(q,r,z,z+.023,.022,iron,n=5)
for i in range(5):
    x,d=move(7.241,-1.939,-.121,i*.466,0.)
    lathe(b,x,d,[(court,.076),(court+.169,.141),(court+.206,.15)],tile,9)
    lathe(b,x,d,[(court+.188,.102),(court+.29,.146),(court+.371,.051)],'608434',8)
b.draw('Kafana',0,0,0)
for i in [2,3,4,5]:
    u,v,a,w=frame(rampart[i],rampart[i+1])
    for j in range(round(w/2.42)):
        city_lamp(*move(u,v,a,-.5*w+.592+j*2.42,-.199),court+.0655,.853,'classic',power=1.517)
    for j in range(1,round(w)):
        if roll()<.68:
            setback=rnd(.546,.667)
            count=pick([1,2,2,3])
            if i==4 and j==3:
                guests.append((6.956,-2.631,court,count))
            else:
                guests.append((*move(u,v,a,-.5*w+j,-setback),court,count))
guests.extend([(6.862,-.868,court,3),(6.588,.853,court,2),(3.719,1.439,court,1)])
strollers('Platforma',1899,guests,people,.387)

# The walls sit above trails and the sunken tunnel road, softened by
# small groups of deciduous trees. Leave the clock point open.
for u,v,h,r in [(3.002,2.177,1.953,.82),(5.573,4.605,2.159,.961),
                (6.557,2.974,2.757,1.072),(11.93,-5.926,2.867,1.121),
                (12.639,-8.933,2.287,.945),(14.197,-7.117,3.131,1.097)]:
    city_tree(u,v,court,h,r,twigs=False,blocks=blocks)
for i in [0,1,2,3,4,5,6]:
    x,d,t,w=frame(lower[i],lower[i+1])
    for j in range(round(w/1.387)):
        u,v=move(x,d,t,-.5*w+.666+j*1.387,-rnd(.437,.926))
        if i==3 and j>1:
            continue
        h,spread=rnd(1.217,2.414),rnd(.894,1.414)
        if i==5 and j==3:
            continue
        city_tree(u,v,edge_z,h,spread,twigs=False)


# A second line of plane trees between the avenues and the old river port.
group('17  •  Dunavski park i kej')
for i in range(9):
    y=6.4+2.086*i
    if 12<y<18:
        continue
    x=city_edge(y)
    u=x-rnd(.727,1.12)
    city_tree(u,y,.371,rnd(1.791,3.073),rnd(1.141,1.511),twigs=False,blocks=blocks)

p=city_parts()
for i in range(3):
    x,d=city_edge(5.68-17*i),5.68-17*i
    span(p,(x-2.441,d),(city_edge(d-17)-2.441,d-17),.374,1.91,.059,'Put')
p.draw('Kej • ulica',0,0,0)
street_trees=[]
for j in range(8):
    near=District('Bulevar • '+str(j),1342-j,.059)
    y=2.481-j*5.867
    x=city_edge(y)-5.693
    for i in range(6):
        w=rnd(3.541,5.463)
        n=pick([2,3,3,3,4])
        blocks.reserve(x-w*.5,y,w+.12,4.05,.133,fixed=True)
        near.house(x-w*.5,y,.371,w,3.919,n*rnd(.773,1.097),n,
                   pick([ivory,ochre,stone,peach,snow]),pick([roof,brown,tile]),.133,
                   style='hip',rise=rnd(.763,1.466),bays=5,dormers=True,chimneys=2)
        street_trees.append((x-w*.493,y-2.901,.371,rnd(2.,3.739),1.217))
        x-=w+.341
    city_lamp(city_edge(y)-1.171,y+.871,.371,.971,'modern',power=1.263)
    dep=5.68+17*int((y-5.68)//17)
    lane=atan2(17,city_edge(dep+17)-city_edge(dep))
    x=city_edge(dep)+(y-dep)*cos(lane)/sin(lane)-2.733
    saloon('Bulevar',x,y,.4035-tyre_offset(.886),.886,lane,pick(['ac6441','47487c','653e3c','e4cf92']))

for tree in street_trees:
    city_tree(*tree,twigs=False,blocks=blocks)

# Walking the waterfront, up to the tunnel gate and through the woods.
group('18  •  Šetalište')


def deck(i,j):
    y=-132+144*j/88
    u=[-.33,-.311,-.118,.027,.69,.853,1.412,1.62,1.82][i]
    h=[-.117,.429,.614,.636,.636,.647,.664,.687,.699][i]
    return xyz(bank(y)+u,y,h)


grid_mesh('Towpath',8,88,deck,'Pod')
p=city_parts()
for i in range(67):
    y=-128.551+i*1.973
    a=bank(y)
    c=bank(y+1.973)
    span(p,(a-.189,y),(c-.189,y+1.973),.632,.153,.143,stone)
    span(p,(a+.926,y),(c+.926,y+1.973),.664,.768,.057,'a37455')
    p.block(a-.227,y,.323,.302,.257,.81,flag)
    if i%2 and outside(a+.395,y,.673):
        city_lamp(a+.395,y,.636,1.371,'modern',power=1.864)
    if -43<y<-5:
        span(p,(a-.541,y),(c-.541,y+1.973),.043,.658,.127,marl)
p.draw('Kej • obala',0,0,0)
strollers('Staza',1955,[(bank(v)+.173,v,.636,pick([1,2])) for v in
                       [-8.111,-10.8,-12.5,-18.,-23.9,-25.1,-39.3,-52.3,-74.6]],people,.313)

# Match the path to the hill rather than laying a single tilted plane
# over it. The sheltered terraces above the river lead into a park.
def path(y):
    return 7.926+2.717*sin(y*.172)+2.041*cos(.21*y+.61)


def fork(y):
    # Both ends of the orchard walk meet the lower path before the wall.
    q=min(1,max(0,min((y+54.837)/9.841,(-24.6-y)/8.661)))
    blend=q*q*(3-2*q)
    curve=13.323+4.716*sin((y+32.493)*.141)+.174*(y+41.79)
    return curve*blend+(1-blend)*path(y)


def trail(i,j):
    y=-122.696+.558*j
    v=path(y)+.764*(i/4-.5)
    x=bank(y)+v
    return xyz(x,y,hillside_z(x,y)+.048)


grid_mesh('Wheel path',4,176,trail,'Pod')
for t in range(4):
    p=city_parts()
    for j in range(17):
        y=-11.543-12.17*t-.752*j
        u=1.841+.136*j
        r=rnd(.166,.433)
        lathe(p,bank(y)+u,y,[(bluff(u,y)-.248,r),(bluff(u,y)+r*.251,r*1.194),
                              (bluff(u,y)+r*.652,r*.727)],pick([stone,brown,marl]),7,rnd(.1,2))
    p.draw('Stena',0,0,0)


# Stands of hornbeam on the bluffs. The trees leave a window at the
# bastion above the river and part around the pale track.
for j in range(72):
    y=-8.432-j*1.412
    for band in range(4):
        u=2.354+4.156*band+rnd(-.173,2.436)
        d=y+rnd(-.417,.783)
        x=bank(d)+u
        if (d<-22.832 and abs(u-path(d))<1.26) or (x>24 and d<-63):
            continue
        if band>1 and j%2 and y<-39:
            continue
        if y>-17 and x>6:
            continue
        if y<-47 and roll()<.237:
            continue
        h=rnd(1.729,3.886) if y<-27 else rnd(1.861,3.051)
        spread=rnd(1.53,2.075)
        if outside(x,d,.672) and not (-55<d<-24 and abs(u-fork(d))<1.135):
            city_tree(x,d,hillside_z(x,d)-.086,h,spread,twigs=False)
for j in range(32):
    x,d=move(5.188,-9.118,-.379,.863*j,rnd(-2.291,1.214))
    h,spread=rnd(1.951,3.253),rnd(1.089,1.674)
    if outside(x,d,.86):
        city_tree(x,d,hillside_z(x,d)-.091,h,spread,twigs=False)
for j in range(13):
    # A line of trees planted on the lower terrace, above the bluff.
    x,d=move(10.084,-11.888,axis,j*1.481,-.221*sin(2.404*j))
    city_tree(x,d,edge_z,2.52+.58*cos(j*2.7),1.258,twigs=False)

# Complete the far end of the upper court with officers' buildings
# and the avenues leading away over the rampart to the southern terraces.
quarters(29.275,-2.16,axis+pi/2,court,7.117,3.751,2.278,7,peach)
for y in [-11.431,-8.712,-5.993]:
    for x in [22.513,24.733,27.189]:
        city_tree(x,y,court,rnd(2.519,3.414),rnd(1.044,1.412),twigs=False,blocks=blocks)
for j in range(3):
    x,d=move(22.773,-4.126,axis+pi/2,j*1.207,-.557)
    city_tree(x,d,court,rnd(2.11,3.471),1.312,twigs=False,blocks=blocks)


# A mahogany river launch below the fortress. A tiny open cockpit,
# striped sunshade, mooring posts and protective fenders along the rail.
group('19  •  Brodići')


def launch(x,d,a,scale=1.,canopy=True,paint='17486b'):
    p=city_parts()
    outline=[(-1.486,-.2),(-1.339,-.348),(.546,-.357),(1.121,-.262),
             (1.463,-.146),(1.76,0),(1.463,.146),(1.121,.262),
             (.546,.357),(-1.339,.348),(-1.486,.2)]
    def strake(rows,m):
        rings(p,[[(u*s,v*s,z) for u,v in outline] for z,s in rows],m)
    strake([(-.084,.85),(.027,.896),(.161,.981)],paint)
    strake([(.153,.983),(.213,1.)],snow)
    strake([(.206,1),(.238,1.021)],door)
    strake([(.235,.938),(.246,.917)],'b76938')
    p.block(-.239,0,.271,2.156,.55,.058,aged)
    for j in range(3):
        p.block(-1.121+j*.47,0,.332,.207,.527,.119,'9d4425')
    p.block(.221,0,.369,.253,.523,.133,ivory)
    p.block(.527,0,.467,.031,.473,.21,glazing)
    for s in [-1,1]:
        p.block(.358,s*.247,.467,.327,.038,.21,sky)
        p.block(.348,s*.247,.584,.37,.022,.025,ivory)
        p.block(.571,s*.297,.273,.51,.071,.079,ivory)
        for j in range(4):
            u=-1.311+j*.676
            p.vertical(u,s*.321,.179,.319,.024,ivory,n=6)
            p.vertical(u,s*.365,.079,.221,.041,stone,n=6)
        if canopy:
            for u in [-1.254,.33]:
                p.vertical(u,s*.246,.241,.716,.022,ivory,n=5)
            archivolt(p,-.611,s*.337-.021,.378,.083,.086,.023,.043,'ff7831',14,0,tau)
    if canopy:
        for i in range(6):
            p.block(-1.224+i*.317,0,.698,.318,.707,.039,ivory if i%2 else snow)
        p.vertical(-.297,0,.714,.947,.011,iron,n=5)
        p.block(-.297,0,.948,.046,.047,.073,light)
    else:
        p.vertical(-1.304,0,.31,.591,.017,iron,n=5)
    for j,m in enumerate([cobalt,snow,red]):
        p.block(-1.424,0,.511-.043*j,.243,.034,.044,m)
    p.draw('Čamac',x,d,0,a).scale=(scale,)*3


launch(-6.868,-8.71,.469,1.126)
launch(-10.443,4.872,-.297,.705,False,'721f14')
launch(-5.625,25.487,1.464,.621,False,'7e1b12')
# Small club pontoon and shed appear around the bend with the card down.
def pier(d):
    p=city_parts()
    # The hinged gangway rises from the pontoon to the top of the quay.
    def ramp(x):
        return .352+(x+4.31)*(.636-.352)/4.389
    rings(p,[[(x,v,ramp(x)+z) for v,z in
              [(-.519,-.225),(.519,-.225),(.519,-.045),(-.519,-.045)]]
             for x in (-4.31,.079)],aged)
    for s in (-1,1):
        for i in range(7):
            x=-4.31+4.389*i/6
            p.vertical(x,s*.506,ramp(x)-.096,ramp(x)+.231,.013,door,n=5)
        p.tube((-4.31,s*.506,.583),(.079,s*.506,.867),.016,door,n=6)
    p.block(-4.69,1.827,.118,.863,7.611,.268,iron)
    p.block(-4.69,1.827,.278,.931,7.611,.067,door)
    for i in range(44):
        p.block(-4.69,-1.976+i*.173,.329,.941,.154,.046,'c99e79')
    for i in range(29):
        x=-4.307+(i+.5)*.151
        p.block(x,0,ramp(x)-.029,.137,1.081,.058,'cbac8c')
    for i in range(7):
        p.vertical(-5.112,-1.861+i*1.228,-.14,.592,.059,door,n=7)
        p.vertical(-5.112,-1.861+i*1.228,.573,.649,.062,ivory,n=7)
    p.block(-4.718,4.693,.713,.982,1.594,.727,'b4492b')
    p.block(-4.718,3.851,.671,.464,.084,.638,ivory)
    p.block(-4.718,3.821,.665,.354,.105,.616,sky)
    for s in [-1,1]:
        for j in [0,1]:
            p.block(-4.718+.502*s,4.391+j*.614,.808,.07,.498,.337,ivory)
            p.block(-4.718+.54*s,4.391+j*.614,.811,.014,.439,.272,glazing)
    frieze(p,-4.718,4.693,[(1.021,1.239,1.919),(1.366,.058,1.837)],copper)
    p.draw('Pristanište',bank(d),d,0)


pier(-46.988)
launch(bank(-46.988)-5.771,-46.72,1.552,.985,True,'973129')
launch(bank(-46.988)-5.716,-43.164,-1.563,.844,False,'40587e')


# Distant trees recede with the blocks on the other side of the bridge.
# Only the nearby trees need individual leaf sprays.
group('20  •  Ribarac')
for k in range(4):
    level=District('Krošnje • '+str(k),1769+k,.248+.079*k)
    p=city_parts()
    for j in range(24):
        d=23.621+k*7.946+rnd(0,7.853)
        s=-1 if j%3 else 1
        x=(city_edge(d) if s<0 else bank(d))+s*rnd(.814,2.774)
        h=rnd(1.174,2.341)
        p.vertical(x,d,.368,h-.117,.056,aged,n=5)
        for i in range(4):
            q=rnd(.278,.317)*h
            z=h+.271+.345*(i==0)
            lathe(p,x+.245*cos(2.18*i),d+.237*sin(2.18*i),
                  [(z-.494,.27),(z-.153,q),(z+.137,q*.892),(z+.411,.229)],
                  pick(['536436','878847','4a5c31','899652']),6,rnd(.41,3.14))
    level.finish(p,0,0,0)

# A slender, patterned roof rises above the red tiles in the distance.
level=District('Krovovi',1894,.255)
x,d,a=-10.618,31.096,.461
p=city_parts()
p.block(0,0,2.863,1.446,1.446,5.726,ivory)
for k in [3.635,4.498,5.587]:
    p.block(0,0,k,1.546,1.546,.106,marl)
for s in [-1,1]:
    for t in [-1,1]:
        p.block(s*.673,t*.673,3.388,.197,.197,4.859,stone)
        lathe(p,s*.673,t*.673,[(5.776,.151),(5.931,.135),(6.521,.011)],copper,4,pi*.25)
for j in range(8):
    f=j/8
    h=(j+1)/8
    lathe(p,0,0,[(5.718+f*2.332,.838*(1-f)),
                 (5.718+h*2.332,.838*(1-h)+.022)],[copper,brown,copper,roof][j%4],8,pi/8)
p.vertical(0,0,8.014,8.433,.027,gilt,n=6)
p.block(0,0,8.318,.244,.039,.04,gilt)
level.finish(p,x,d,.37,a)
for k in range(3):
    p=city_parts()
    for j in [-1,1]:
        arch(p,j*.196,-.74,4.712,.26,.628,.159,shadow,6)
        archivolt(p,j*.196,-.791,5.181,.13,.159,.039,.071,stone,6)
    p.tube((0,-.68,4.096),(0,-.776,4.096),.269,dial,n=16)
    p.tube((.014,-.813,4.096),(-.126,-.813,4.243),.019,snow,n=4)
    p.tube((.014,-.813,4.096),(.103,-.813,4.173),.019,snow,n=4)
    level.finish(p,x,d,.37,a+[0,1,-1][k]*pi/2)

# Shaded arcades and kiosks close the near bank at the sides of a wide view.
for j in range(4):
    y=-3.476-5.881*j
    x=city_edge(y)-4.193
    p=city_parts()
    p.block(0,0,.053,3.547,1.121,.127,stone)
    for i in range(3):
        u=-1.144+i*1.149
        p.vertical(u,0,0,.887,.027,aged,n=5)
        lathe(p,u,0,[(.738,.598),(.796,.611),(.938,.053)],ivory if j%2 else tile,8)
        for t in [-1,1]:
            p.block(u+.262*t,0,.171,.136,.164,.219,door)
    p.draw('Kafe',x,y,.3815,atan2(1.,.236+.00088*y))
p=city_parts()
for i in range(118):
    a=rnd(-11.438,-5.41)
    u=rnd(2.117,5.013)
    x=bank(a)+u
    z=bluff(u,a)
    r=rnd(.121,.414)
    lathe(p,x,a,[(z-.218,r*.69),(z+.137,r),(z+.387,.372*r)],pick([brown,flag,marl,stone]),6)
p.draw('Obronak',0,0,0)


# Shielded warm light on the two faces of the clock and on the
# bastion. Cool points of light pick out the bridges against the town.
group('21  •  Noć na reci')
for a in [rot,rot-pi/2]:
    lamp('Kula • brojčanik',xyz(*move(*corner,a,0,-2.42),court+.644),5.673,.747,
         'ffe0a3',xyz(*move(*corner,a,0,-1.264),court+2.469))
    lamp('Kula • krov',xyz(*move(*corner,a,.281,-2.61),court+4.384),4.63,.864,
         '9acadd',xyz(*corner,court+4.811))
for j in [3,4]:
    x,d,a,w=frame(rampart[j],rampart[j+1])
    for k in [-.286,0,.286]:
        lamp('Bedem',xyz(*move(x,d,a,k*w,.933),edge_z+.144),4.816,.437,
             'ffab5d',xyz(*move(x,d,a,k*w,.124),court-.431))
for u in [-5.441,-2.447,.558,3.516]:
    lamp('Duga kasarna',xyz(*move(13.678,2.239,-.341,u,-2.772),court+.243),2.813,.351,
         'ffca7f',xyz(*move(13.678,2.239,-.341,u,-2.103),court+1.739))
for k in [2.441,4.948,7.237,12.881,16.442,19.576]:
    lamp('Luk',xyz(*move(-8.226,38.614,-.234,k,-.893),1.594),9.153,.699,
         '88bfea',xyz(*move(-8.226,38.614,-.234,k,0),3.869))
for k in [2.831,8.63,13.711]:
    lamp('Most',xyz(*move(-13.772,14.85,-.237,k,-1.117),.726),3.137,.442,
         '699fff',xyz(*move(-13.772,14.85,-.237,k,0),1.211))
lamp('Čamac • kabina',xyz(-7.214,-8.839,.509),.415,.188,'ffae7d')
lamp('Pristanište • brod',xyz(bank(-46.988)-4.718,-43.618,.721),1.171,.251,'ffca7f')


# Beyond the bend a second path sweeps round an orchard under the
# southern wall and joins the first at the foot of the hill.
def avenue(i,j):
    y=-54.837+.402*j
    v=fork(y)+1.094*(i/4-.5)
    x=bank(y)+v
    return xyz(x,y,hillside_z(x,y)+.052)


grid_mesh('Access track edge',4,75,avenue,'Pod')
for j in range(51):
    y=-52.116+j*.758
    u=fork(y)
    if j%5==2 and y<-24.62 and abs(path(y)-u)>1.117:
        x=bank(y)+u+.694
        if outside(x,y,.944):
            city_lamp(x,y,hillside_z(x,y)-.024,1.285,'classic',power=1.4)
    if y>-24.621:
        break
    t=rnd(1.512,4.811)
    for s in [1,-1]:
        v=u+s*t
        if v<12.516 or abs(v-path(y))<1.131:
            continue
        h,spread=rnd(2.421,4.527),rnd(1.184,1.708)
        x=bank(y)+v
        if outside(x,y,.95):
            city_tree(x,y,hillside_z(x,y)-.091,h,spread,twigs=False)
for j in range(24):
    y=-21.371-rnd(2.264,32.243)
    v=rnd(15.991,28.834)
    if abs(v-fork(y))>1.669 and outside(bank(y)+v,y,1.235):
        city_tree(bank(y)+v,y,bluff(v,y)-.127,rnd(2.363,3.817),1.138,twigs=False)

