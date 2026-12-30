"""Novi Sad • Petrovaradin, downstream over the Danube.

The near bluff occupies the inside of a bend. Look along the terrace
past the old clock to the blue Varadin bridge and the double bowstrings
at Žeželj. Local distances are compressed towards the distant plain.
"""
from math import atan2, copysign, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from city_districts import District, ridge
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, ribbed_roof, rings, saloon, strollers, tyre_offset
from hillside import TreeSpan, aim_camera, color, foliage, key, moments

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
surface('Livada','a19f4c',.89,texture=('50612e',(.761,1.161,.647),.103))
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
        # Coping stones that meet at a corner lie one above the other.
        e=.004*(j%3)
        rings(b,[[(-a,-.215,z),(a,-.215,z),(a,v,z),(-a,v,z)]
                 for a,v,z in [(w*.5+.306,r,-.024),(w*.5+.072,0,h)]],brick if parapet else brown)
        b.block(0,0,h-.202+e,w+.088,.431,.197,marl)
        b.block(0,.012,h-.097+e,w+.168,.516,.162,stone)
        b.block(0,.008,h+.028+e,w+.167,.532,.075,ivory)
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
            b.block(0,.003,h+.184+e,w+.121,.361,.326,brown)
            b.block(0,.003,h+.362+e,w+.181,.459,.063,stone)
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


hillside=grid_mesh('Sunlit hillside',82,102,stonebank,'Livada')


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
                        p.block(v,side-.041,H*.157,.071,.116,H*.329,ivory)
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
# The trees of the lower ward stand with those of the park. Skip the numbers their old
# places were drawn with, so that everything farther away stays where it is.
g.getrandbits(32*208)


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
    u=[-.33,-.311,-.118,.027,.69,.853,1.412,1.62,1.82,1.88][i]
    h=[-.117,.429,.614,.636,.636,.647,.664,.687,.699,.54][i]
    return xyz(bank(y)+u,y,h)


grid_mesh('Towpath',9,88,deck,'Pod')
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


def verge(i,lift):
    # Place across a path as a share of its width, and height above the grass. Both edges slope down into the turf.
    return (-.57,-.5,-.25,0.,.25,.5,.57)[i],(lift if 0<i<6 else -.03)


def trail(i,j):
    y=-122.696+.558*j
    s,h=verge(i,.048)
    x=bank(y)+path(y)+.764*s
    return xyz(x,y,hillside_z(x,y)+h)


grid_mesh('Wheel path',6,176,trail,'Pod')
for t in range(4):
    p=city_parts()
    for j in range(17):
        y=-11.543-12.17*t-.752*j
        u=1.841+.136*j
        r=rnd(.166,.433)
        lathe(p,bank(y)+u,y,[(bluff(u,y)-.248,r),(bluff(u,y)+r*.251,r*1.194),
                              (bluff(u,y)+r*.652,r*.727)],pick([stone,brown,marl]),7,rnd(.1,2))
    p.draw('Stena',0,0,0)


# The park below is laid out further down.
g.getrandbits(32*2172)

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


launch(-13.3,-9.4,.669,1.126)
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
    p.block(-4.69,1.827,.278,.931,7.631,.067,door)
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


pier(-68.2)
launch(bank(-68.2)-5.771,-67.93,1.552,.985,True,'973129')
launch(bank(-68.2)-5.716,-64.376,-1.563,.844,False,'40587e')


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
lamp('Čamac • kabina',xyz(-13.57,-9.69,.509),.415,.188,'ffae7d')
lamp('Pristanište • brod',xyz(bank(-68.2)-4.718,-64.83,.721),1.171,.251,'ffca7f')


# Beyond the bend a second path sweeps round an orchard under the
# southern wall and joins the first at the foot of the hill.
def avenue(i,j):
    y=-54.837+.402*j
    s,h=verge(i,.052)
    x=bank(y)+fork(y)+1.094*s
    return xyz(x,y,hillside_z(x,y)+h)


grid_mesh('Access track edge',6,75,avenue,'Pod')
for j in range(37):
    y=-52.116+j*.758
    u=fork(y)
    if j%5==2 and y<-24.62 and abs(path(y)-u)>1.117:
        x=bank(y)+u+.694
        if outside(x,y,.944):
            city_lamp(x,y,hillside_z(x,y)-.024,1.285,'classic',power=1.4)


# --- The near shore, the river and the park ---
# Laid out in the axes of the camera, d away from it. Near things are built in real metres and
# reduced to the scale of their place, from .215 of the model's metres under the bridge to .27 on
# the beach: larger than the lens alone would have them.

idle = Random(1690)
coats = ('f6efe1','c93f30','2c6096','e6ae3a','3f8068','dd8f9c','5f6f92','eadcbd','b64f72','37476a','86acc2','df7139','fbf7ec','7a9a4a')
trousers = ('2a3648','473d3a','4d5d5b','5d4637','7083a0','cbb68f','d8ccb2')
skins = ('e6a67c','d99c70','c58a5f','e6a67c','8c5b43')
hairs = ('3a2a22','2b2420','5a3b28','2b2420','a27a4c','a69e96','3a2a22')
swimwear = ('c93f30','2c6096','e6ae3a','3f8068','b64f72','25272c','df7139','86acc2')

surface('Guma','25272c',.7)
surface('Liveno gvožđe','30363a',.45,.4)
surface('Bela farba','f7f5ee',.5)
surface('Daske','c99a5f',.66,texture=('8d6135',(9.,1.6,3.),.004))
surface('Hrastovina','6b4a33',.72,texture=('3c281c',(9.,1.6,3.),.005))
surface('Splav','5c3f2c',.7,texture=('33221a',(7.,2.,9.),.006))
surface('Šindra','6d5140',.78,texture=('3d2c24',(9.,9.,7.),.012))
surface('Platno belo','fff4d8',.6,texture=('ead3a4',(7.,7.,3.),.004),glow=.09)
surface('Platno žuto','eeb24a',.6,texture=('cf8a2a',(7.,7.,3.),.004),glow=.05)
surface('Platno crveno','d8492f',.6,texture=('b03320',(7.,7.,3.),.004),glow=.03)
surface('Platno plavo','2f74a8',.6,texture=('1f5686',(7.,7.,3.),.004),glow=.03)
surface('Slama','cfa95f',.85,texture=('94703a',(8.,8.,14.),.01))
surface('Pesak','f1dcb2',.86,texture=('dcc193',(1.9,1.9,1.9),.016))
surface('Rđa','8c4a37',.8,texture=('5f2f26',(3.,3.,3.),.006))
surface('Trup','2b2f36',.6)
surface('Paluba','8f8d86',.8,texture=('6f6e69',(4.,4.,4.),.004))
surface('Rečni pesak','dcb878',.9,texture=('b98f52',(3.,3.,3.),.03))
surface('Šljunak','b7ac98',.9,texture=('7f7667',(5.,5.,5.),.03))
surface('Bela kora','dcd7c8',.72,texture=('8a8272',(5.,5.,20.),.003))
surface('Sijalica','ffd68a',.31,glow=5.4)
surface('Sijalica crvena','ff7d5a',.31,glow=3.9)
surface('Sijalica zelena','8be0b4',.31,glow=3.4)
for name,tone in (('Pena bela','f3f7f4'),('Pena bleda','bdd3dc'),('Pena tanka','8aa6bb')):
    surface(name,tone,.5)
# Flat colours need few texels. The town behind keeps its share of the texture.
for name,share in (('Guma',.3),('Liveno gvožđe',.4),('Bela farba',.5),('Daske',.6),('Hrastovina',.6),('Platno belo',.6),('Platno žuto',.6),('Platno crveno',.6),
                   ('Platno plavo',.6),('Trup',.5),('Paluba',.5),('Pena bela',.3),('Pena bleda',.3),('Pena tanka',.3)):
    material(name)['bake_density'] = share


def evening_glass(name,glass,light,rough=.24,**levels):
    """Panes that keep their own colour by day and light up from dusk."""
    shader = surface(name,light,rough,.1,glow=1.).node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = color(glass)
    for frame_,phase in moments:
        key(shader.inputs['Emission Strength'],'default_value',levels[phase],frame_)


evening_glass('Okno','3f5361','ffb45a',day=.02,evening=.4,dusk=1.35,night=1.4,dawn=.3)
evening_glass('Okno zavesa','6f7f88','ffd9a0',day=.02,evening=.2,dusk=.75,night=.8,dawn=.14)
evening_glass('Okno tamno','2f4150','a8c4d8',day=.01,evening=.03,dusk=.06,night=.05,dawn=.03)


def ease(t):
    t = min(1.,max(.0,t))
    return t*t*(3.-2.*t)


def near_scale(d):
    """What a metre measures at this distance."""
    return .215+.055*ease((-6.-d)/92.)


class Plot(city_parts):
    """Axes of its own inside a shared batch: x ahead or right, d to the left or away, z up, at scale k."""
    def __init__(self,into,x=0.,d=0.,z=0.,turn=0.,k=1.):
        super().__init__()
        self.into,self.origin,self.k = into,(x,d,z),k
        # The size of a metre in the scene, through all plots this one lies in.
        self.metre = k*getattr(into,'metre',1.)
        self.c,self.s = k*cos(turn),k*sin(turn)

    def where(self,x,d,z=0.):
        u,v,w = self.origin
        p = u+self.c*x-self.s*d,v+self.s*x+self.c*d,w+self.k*z
        return self.into.where(*p) if isinstance(self.into,Plot) else p

    def add(self,vs,fs,m):
        u,v,w = self.origin
        self.into.add([(u+self.c*x-self.s*d,v+self.s*x+self.c*d,w+self.k*z) for x,d,z in vs],fs,m)

    def strip(self,rows,m,closed=False):
        n = len(rows[0])
        self.add([p for row in rows for p in row],
                 [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
                  for j in range(len(rows)-1) for i in range(n if closed else n-1)],m)

    def pipe(self,path,r,m,n=3):
        for a,b in zip(path,path[1:]):
            self.tube(a,b,r,m,n=n)

    def sleeve(self,a,b,r,m,tip,n=4):
        """A limb without ends: they are hidden in the body, the hand or the ground."""
        p,q = Vector(a),Vector(b)
        axis = (q-p).normalized()
        side = axis.orthogonal().normalized()
        other = axis.cross(side)
        disc = [side*cos(i*2.*pi/n)+other*sin(i*2.*pi/n) for i in range(n)]
        self.strip([[p+u*r for u in disc],[q+u*tip for u in disc]],m,True)


def drawn(b,name):
    return b.draw(name,.0,.0,.0)


def rounds(q,rows,m,n=4,lid=True):
    """An upright round body through rings of (x, d, z, radius along x, radius along d), from below."""
    disc = [(cos(2.*pi*i/n),sin(2.*pi*i/n)) for i in range(n)]
    q.strip([[(x+a*c,d+b*s,z) for c,s in disc] for x,d,z,a,b in rows],m,True)
    if lid:
        x,d,z,a,b = rows[-1]
        q.face([(x+a*c,d+b*s,z) for c,s in disc],m)


def spindle(q,rows,m,n=6):
    """A round body that lies along x, through rings of (x, d, z, half width, half height), from the tail."""
    disc = [(cos(2.*pi*i/n),sin(2.*pi*i/n)) for i in range(n)]
    q.strip([[(x,d+a*c,z+b*s) for c,s in disc] for x,d,z,a,b in rows],m,True)
    x,d,z,a,b = rows[-1]
    q.face([(x,d+a*c,z+b*s) for c,s in disc],m)


def turned(q,x,d,rows,m,n=12):
    """A turned body through rings of (height, radius), from below."""
    disc = [(cos(2.*pi*i/n),sin(2.*pi*i/n)) for i in range(n)]
    q.strip([[(x+r*c,d+r*s,z) for c,s in disc] for z,r in rows],m,True)
    z,r = rows[-1]
    q.face([(x+r*c,d+r*s,z) for c,s in disc],m)


def folk(q,x,d,z,turn,pose='stand',h=1.75,coat=None,legs=None,hat=None,hands=None,r=idle,skin=None):
    """Somebody who stands at height z, or sits on an edge or on the ground at that height, looking along turn."""
    f = Plot(q,x,d,z,turn,h*r.uniform(.93,1.06))
    coat,legs,skin = coat or r.choice(coats),legs or r.choice(trousers),skin or r.choice(skins)
    w = 0. if pose=='stand' else -.42
    step = r.uniform(-.1,.1)
    for s in (-1,1):
        if pose=='stand':
            f.sleeve((s*step,s*.055,0),(0,s*.05,.48),.042,legs,.06)
        elif pose=='ride':
            f.sleeve((0,s*.055,.03),(.2,s*.06,-.12+.1*s),.052,legs,.04)
            f.sleeve((.2,s*.06,-.12+.1*s),(.06,s*.06,-.42+.1*s),.04,legs,.03)
        else:
            f.sleeve((0,s*.055,.045),(.25,s*.07,.05),.056,legs,.046)
            f.sleeve((.25,s*.07,.07),(.47,s*.09,.035) if pose=='ground' else (.28,s*.065,-.2),.043,legs,.03)
    rounds(f,[(0,0,w+.44,.08,.104),(0,0,w+.6,.068,.09),(.005,0,w+.77,.074,.126),(0,0,w+.835,.034,.05)],coat,lid=False)
    for i,s in enumerate((-1,1)):
        a,b,g_ = hands[i] if hands else (r.uniform(.03,.2),s*.145,.5)
        f.sleeve((0,s*.122,w+.79),(a,b,w+g_),.035,coat if r.random()<.6 else skin,.025,3)
    rounds(f,[(.012,0,w+.81,.034,.036),(.02,0,w+.9,.06,.056),(.014,0,w+.96,.046,.043)],skin,lid=False)
    rounds(f,[(-.014,0,w+.88,.06,.06),(-.004,0,w+.955,.066,.063),(0,0,w+1.005,.03,.03)],hat or r.choice(hairs))
    return f


def bather(q,x,d,z,turn,pose='stand',h=1.72,hands=None,r=idle,shirt=None,suit=None):
    """Somebody in trunks or a swimsuit, or in a shirt and shorts for the game."""
    skin,suit = r.choice(skins),suit or r.choice(swimwear)
    f = folk(q,x,d,z,turn,pose,h,shirt or (suit if r.random()<.5 else skin),skin,hands=hands,r=r,skin=skin)
    w = 0. if pose=='stand' else -.42
    rounds(f,[(0,0,w+.4,.092,.118),(0,0,w+.56,.078,.102)],suit,5,False)
    if pose=='stand':
        for s in (-1,1):
            f.sleeve((0,s*.054,.46),(0,s*.057,.3),.062,suit,.066)
    return f


def sunbather(q,x,d,z,turn,towel,r=idle):
    """Stretched out on a towel, the head away from turn."""
    f = Plot(q,x,d,z,turn)
    f.block(0,0,.03,2.1,.95,.05,towel)
    skin = r.choice(skins)
    front = r.random()<.5
    spindle(f,[(-.46,0,.15,.1,.07),(-.3,0,.16,.17,.1),(.02,0,.15,.13,.09),(.2,0,.15,.15,.1)],skin,6)
    spindle(f,[(.1,0,.155,.145,.1),(.26,0,.15,.16,.11),(.34,0,.14,.13,.08)],r.choice(swimwear),6)
    for s in (-1,1):
        f.sleeve((.28,s*.08,.14),(.98,s*.11,.09),.075,skin,.04)
        f.sleeve((-.38,s*.17,.15),(-.62,s*.3,.1) if front else (-.1,s*.27,.09),.045,skin,.03,3)
    rounds(f,[(-.66,0,.06,.09,.08),(-.66,0,.2,.1,.09),(-.67,0,.27,.05,.05)],r.choice(hairs) if front else skin)


def swimmer(q,x,d,turn,k=1.,cap=None,r=idle):
    f = Plot(q,x,d,0.,turn,k)
    skin = r.choice(skins)
    rounds(f,[(0,0,-.1,.11,.1),(.02,0,.1,.12,.11),(.01,0,.22,.05,.05)],cap or r.choice(hairs))
    f.block(.09,0,.06,.08,.15,.15,skin)
    spindle(f,[(-.75,0,-.02,.05,.03),(-.4,0,.02,.16,.06),(-.14,0,.02,.13,.05)],skin,5)


def guest(q,x,d,z,turn,h=1.75,r=idle,arms=False,coat=None):
    """The part of a seated person that shows above a table, a bench or a gunwale, or from behind."""
    f = Plot(q,x,d,z,turn,h*r.uniform(.93,1.06))
    coat = coat or r.choice(coats)
    rounds(f,[(0,0,0,.09,.105),(0,0,.32,.074,.128),(0,0,.41,.035,.05)],coat,lid=False)
    if arms:
        for s in (-1,1):
            f.tube((0,s*.122,.36),(r.uniform(-.05,.2),s*r.uniform(.12,.2),.07),.035,coat,.026,3)
    rounds(f,[(.015,0,.4,.047,.045),(.018,0,.52,.052,.048)],r.choice(skins),lid=False)
    rounds(f,[(-.012,0,.47,.06,.06),(0,0,.59,.034,.034)],r.choice(hairs))
    return f


def dog(q,x,d,z,turn,tone,k=.95):
    f = Plot(q,x,d,z,turn,k)
    spindle(f,[(-.36,0,.42,.05,.05),(-.3,0,.42,.11,.11),(.12,0,.42,.12,.14),(.3,0,.5,.07,.09),(.42,0,.68,.08,.09),(.66,0,.66,.035,.035)],tone,5)
    for a in (-.26,.2):
        for s in (-1,1):
            f.tube((a,s*.07,.38),(a+.02,s*.07,0),.034,tone,.026,3)
    f.tube((-.34,0,.46),(-.54,0,.7),.028,tone,.012,3)


def bicycle(q,x,d,z,turn,tone,rider=None,lean=.1,k=1.08):
    """A bicycle on its stand, or with somebody in the saddle."""
    f = Plot(q,x,d,z,turn,k)
    lean = 0. if rider else lean
    p = lambda a,b,s=0.: (a,s+lean*b,b)
    for c in (-.53,.53):
        for e in (-.025,.025):
            ring_ = [[p(c+a*cos(i*pi/4.),.345+a*sin(i*pi/4.),e) for i in range(8)] for a in (.27,.36)]
            f.strip(ring_[::1 if e>0 else -1],'Guma',True)
    for a,b,w in (((-.53,.345),(-.06,.3),.024),((-.06,.3),(-.2,.88),.028),((-.06,.3),(.36,.78),.03),
                  ((-.12,.55),(.34,.86),.026),((-.53,.345),(-.15,.7),.022),((.53,.345),(.32,1.05),.028)):
        f.tube(p(*a),p(*b),w,tone,n=3)
    f.tube(p(.27,1.08,-.27),p(.27,1.08,.27),.024,'Guma',n=3)
    f.block(*p(-.22,.93),.28,.17,.08,'Guma')
    if rider:
        folk(f,-.2,0,.97,0,'ride',1.7,rider,hands=((.27,-.13,.49),(.27,.13,.49)))


def shade_of(q,x,d,z,r,h,tones,n=8,pole='Hrastovina'):
    """A parasol."""
    q.vertical(x,d,z,z+h,.05,pole,n=4)
    for i in range(n):
        a,c = i*2.*pi/n+.2,(i+1)*2.*pi/n+.2
        e,f = ((x+r*cos(t),d+r*sin(t)) for t in (a,c))
        m = tones[i%len(tones)]
        q.face([(*e,z+.8*h),(*f,z+.8*h),(x,d,z+1.03*h)],m)
        q.face([(*e,z+.71*h),(*f,z+.71*h),(*f,z+.8*h),(*e,z+.8*h)],m)


def spark(q,x,d,z,r,m='Sijalica'):
    """A small light, hanging from z."""
    q.add([(x,d,z),(x,d,z-2.*r),*((x+.9*r*cos(t*pi/2.),d+.9*r*sin(t*pi/2.),z-r) for t in range(4))],
          [(0,2+t,2+(t+1)%4) for t in range(4)]+[(1,2+(t+1)%4,2+t) for t in range(4)],m)


def garland(q,a,b,sag,n,r=.12,tones=('Sijalica',)):
    """Bulbs on a wire between two points."""
    a,b = Vector(a),Vector(b)
    at = lambda t: a.lerp(b,t)-Vector((0.,0.,4.*sag*t*(1.-t)))
    q.pipe([at(i/6.) for i in range(7)],.022,'Guma')
    for i in range(n):
        spark(q,*at((i+.5)/n),r,tones[i%len(tones)])


def bloom(q,x,d,z,r,m):
    """One round flower head or a clipped tuft."""
    q.add([(x,d,z+.8*r),(x,d,z-.8*r),*((x+r*cos(i*pi/2.+9.*z),d+r*sin(i*pi/2.+9.*z),z) for i in range(4))],
          [(0,2+i,2+(i+1)%4) for i in range(4)]+[(1,2+(i+1)%4,2+i) for i in range(4)],m)


def seat(q,x,d,z,turn,long=2.):
    """A bench whose sitters look along turn."""
    f = Plot(q,x,d,z,turn-pi/2.)
    for i in range(3):
        f.block(0,-.18+.18*i,.45,long,.14,.06,'Daske')
    for i in range(2):
        f.block(0,-.34-.04*i,.66+.2*i,long,.05,.14,'Daske')
    for s in (-1,1):
        f.block(s*long*.38,-.05,.2,.08,.5,.42,'Liveno gvožđe')


def table(q,r,seats=3,shade=None,cloth_='Bela farba',chair='Daske'):
    """A round table with its chairs."""
    q.vertical(0,0,0,.72,.075,'Liveno gvožđe',n=5)
    q.vertical(0,0,.72,.77,.48,cloth_,n=9)
    for i in range(4):
        g_ = Plot(q,0,0,0,i*pi/2.+r.uniform(-.25,.25))
        g_.block(.86,0,.44,.42,.42,.05,chair)
        g_.block(1.06,0,.76,.05,.42,.3,chair)
        for v in (-.17,.17):
            g_.block(.86,v,.21,.36,.05,.42,chair)
        if i<seats:
            guest(g_,.86,0,.47,pi+r.uniform(-.35,.35),r=r,arms=r.random()<.5)
        if i%2:
            g_.vertical(.24,.1,.77,.97,.045,('e9b04a','c8402f')[i//2],n=4)
    if shade:
        shade_of(q,0,0,0,1.5,2.55,shade)


def blanket(q,r,n,tone,trim):
    """Supper in the grass."""
    q.face([(-1.4,-1.1,.08),(1.4,-1.1,.08),(1.4,1.1,.08),(-1.4,1.1,.08)],tone)
    q.face([(-1.05,-.8,.13),(1.05,-.8,.13),(1.05,.8,.13),(-1.05,.8,.13)],trim)
    for i in range(n):
        e = i*2.*pi/n+r.uniform(-.3,.3)
        folk(q,1.2*cos(e),.92*sin(e),.13,e+pi+r.uniform(-.5,.5),'ground',1.25 if i==n-1 and n>2 else 1.75,r=r)
    q.block(.12,.1,.32,.5,.34,.28,'c98a45')


# --- Boats ---
def hull(q,plan,lines,floor_,deck_,rake=lambda u,w: 0.):
    """Bow at +x. plan lists (x, half beam), lines run up from the keel as (share of the beam, height, strake above)."""
    lines = [(k,z if callable(z) else (lambda u,z=z: z),m) for k,z,m in lines]
    rows = [[[(u+rake(u,z(u)),s*k*b,z(u)) for u,b in plan] for s in (-1,1)] for k,z,_ in lines]
    for a,b,(_,_,m) in zip(rows,rows[1:],lines):
        q.strip([a[0],b[0]],m)
        q.strip([b[1],a[1]],m)
        for i in (0,-1):
            q.face([a[0][i],b[0][i],b[1][i],a[1][i]][::-1 if i else 1],m)
    k = lines[-1][0]
    q.strip([[(u+rake(u,floor_),s*k*b,floor_) for u,b in plan] for s in (-1,1)],deck_)


def outline(B,full,fine,stern,round_):
    """Half the beam at t, from -.5 at the stern to .5 at the bow."""
    def half(t):
        if t>full:
            return B/2.*max(.03,1.-((t-full)/(.5-full))**fine)**.78
        return B/2.*(1.-stern*(max(0.,round_-.5-t)/round_)**2)
    return half


def wash(name,x,d,turn,L,B,n=50,k=1.,bow=1.,trail=1.,wide=1.):
    """White water at the stem, two waves that open out and a churned trail, in slivers that thin out astern."""
    b,r = city_parts(),Random(round(100*L+n))
    q = Plot(b,x,d,0.,turn)
    laid = []
    def sliver(u,v,t,l,w,a):
        # Slivers that cross lie at heights of their own.
        taken = {h for p,s,e,h in laid if (p-u)**2+(s-v)**2<(l+e)**2}
        layer = next(h for h in range(99) if h not in taken)
        laid.append((u,v,l,layer))
        w *= wide
        c,s,z = cos(a),sin(a),.034+.0044*layer
        q.face([(u-l*c,v-l*s,z),(u+w*s,v-w*c,z),(u+l*c,v+l*s,z),(u-w*s,v+w*c,z)],
               ('Pena bela','Pena bleda','Pena tanka')[min(2,max(0,int(3.*t)))])
    for s in (-1,1):
        for i in range(n):
            t = (i+.8*r.random())/n
            e = (1.-.45*t)*r.uniform(.7,1.3)*k
            sliver((.47-(.95+.6*trail)*t)*L,s*B*(.24+1.35*t**.85)*bow+r.uniform(-.14,.14)*t*B,1.1*t,.42*e,(.034+.02*t)*e,
                   pi-s*atan2(1.35*B*bow,1.6*L))
    for i in range(round(1.6*n)):
        t = r.random()**1.5
        e = (1.-.35*t)*r.uniform(.6,1.25)*k
        sliver(-.49*L-.9*trail*L*t,B*r.uniform(-.34,.34)*(1.+.5*t),t*r.uniform(.6,1.25),.38*e,.05*e,r.uniform(-.1,.1))
    foam = drawn(b,name)
    foam.visible_shadow = foam.visible_glossy = False


def churn(name,q,u0,long,w0,w1,nu=30,nv=12,seed=3):
    """Water that the two screws have turned white: a mosaic with many gaps that fades astern."""
    b,r = city_parts(),Random(seed)
    at = {}
    for i in range(nu+1):
        for j in range(nv+1):
            t = (i+(r.uniform(-.46,.46) if 0<i<nu else .0))/nu
            s = 2.*(j+r.uniform(-.46,.46))/nv-1.
            x,d,_ = q.where(u0-long*t**1.3,(w0+(w1-w0)*t**.7)*s)
            at[i,j] = x,d,.036
    for i in range(nu):
        for j in range(nv):
            t,s = (i+.5)/nu,2.*(j+.5)/nv-1.
            p = 1.06*(1.-t)**.9*(1.12-1.5*abs(abs(s)-.4))+r.uniform(-.42,.18)
            if p>.2:
                b.face([at[i,j],at[i,j+1],at[i+1,j+1],at[i+1,j]],'Pena bela' if p>.8 else 'Pena bleda' if p>.55 else 'Pena tanka')
    foam = drawn(b,name)
    foam.visible_shadow = foam.visible_glossy = False


def crest(name,q,u0,v0,long,spread,w,n=8,side=1,seed=5):
    """The wave that runs out from the bow on one side, in long strands that overlap."""
    b,r = city_parts(),Random(seed)
    for k in range(n):
        t0 = .88*(k+r.uniform(-.2,.3))/n if k else .0
        t1 = min(1.,t0+r.uniform(.13,.24))
        off = (-1)**k*r.uniform(.3,1.1)
        rows = [[],[]]
        for m in range(10):
            t = t0+(t1-t0)*m/9.
            h = w*(1.-.4*t0)*sin(pi*m/9.)**.7+.006 if 0<m<9 else .006
            for row,e in zip(rows,(-1,1)):
                x,d,_ = q.where(u0-long*t,side*(v0+spread*t**.85)+off*min(1.,3.*t)+e*h)
                row.append((x,d,.05))
        for m in range(9):
            b.face([rows[0][m+1],rows[0][m],rows[1][m],rows[1][m+1]],'Pena bleda' if k in (0,2) else 'Pena tanka')
    foam = drawn(b,name)
    foam.visible_shadow = foam.visible_glossy = False


def cloth(name,q,p,long,high,turn,paint,n=6):
    """A flag with its hoist at p, blown out along turn. paint gives the colour of a square."""
    b = city_parts()
    f = Plot(b,*q.where(*p),turn,q.metre)
    def at(i,j):
        t = i/n
        return long*t,.075*long*t*sin(6.6*t+.8*j/n),-high*j/n-.12*long*t*t
    for i in range(n):
        for j in range(n):
            f.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],paint(i,j))
    drawn(b,name)['breeze'] = 1.


def serbian(i,j): return ('b8323a','2b4a86','f8f3e8')[j//2]


def pane(q,u,v,z,w,h,m,s=1):
    """An upright pane in a wall along x that looks to the left (s=1) or to the right."""
    q.face([(u+s*w/2.,v,z),(u-s*w/2.,v,z),(u-s*w/2.,v,z+h),(u+s*w/2.,v,z+h)],m)


def end_pane(q,u,v,z,w,h,m,s=1):
    """An upright pane in a wall across x that looks ahead (s=1) or astern."""
    q.face([(u,v-s*w/2.,z),(u,v+s*w/2.,z),(u,v+s*w/2.,z+h),(u,v-s*w/2.,z+h)],m)


def house(q,x0,x1,b,z0,z1,m,nose=2.,lean=0.,roof='Bela farba',over=.3,thick=.2):
    """A deckhouse with a rounded front. nose is how far its corners are cut, lean how far it slopes back."""
    def ring_(z,e,back):
        side = [(x0-e,.9*b+e,z),(x0+.7,b+e,z),(x1-nose-back,b+e,z),(x1-.42*nose-back+.6*e,.76*b+.6*e,z),(x1-back+e,.42*b,z)]
        return [(x,-d,h) for x,d,h in side]+side[::-1]
    q.strip([ring_(z0,0.,0.),ring_(z1,0.,lean)],m,True)
    lid = [ring_(z,over,lean) for z in (z1,z1+thick)]
    q.strip(lid,'Bela farba',True)
    q.face(lid[1],roof)
    q.face(lid[0][::-1],'Bela farba')


def rail(q,path,z,h=1.,every=2.,m='Bela farba',bars=(1.,.5)):
    """A light railing along points of (x, d) at height z."""
    for j,((a,b),(c,e)) in enumerate(zip(path,path[1:])):
        n = max(1,round(hypot(c-a,e-b)/every))
        for i in range(min(j,1),n+1):
            x,d = a+(c-a)*i/n,b+(e-b)*i/n
            q.tube((x,d,z),(x,d,z+h),.035,m,n=3)
        for t in bars:
            q.tube((a,b,z+t*h),(c,e,z+t*h),.035,m,n=3)


def river_liner(x,d,turn,k):
    """A long white cruise ship at the city quay: two rows of windows, a sun deck, the wheelhouse forward."""
    r = Random(1885)
    b = city_parts()
    q = Plot(b,x,d,0.,turn,k)
    L,B = 98.,11.4
    half = outline(B,.41,2.2,.12,.03)
    hull(q,[(t*L,half(t)) for t in (-.5,-.485,-.46,-.3,0.,.3,.41,.44,.465,.484,.495,.5)],
         [(.95,-.9,'1f3f66'),(.985,.5,'1f3f66'),(.99,.62,'Zlato'),(.99,.78,'Bela farba'),(1.,1.6,'Bela farba'),
          (1.,lambda u: 1.6+1.1*ease((u-36.)/5.),'Bela farba'),(.96,lambda u: 1.6+1.1*ease((u-36.)/5.),'Bela farba'),(.95,1.55,'')],1.55,'Paluba')
    house(q,-48.2,37.6,5.42,1.5,4.2,'Bela farba',5.,.3,over=.2)
    house(q,-47.6,35.2,5.42,4.4,7.05,'Bela farba',5.6,1.,'Paluba',.42)
    # Cabins towards the river, a panorama lounge behind the bow, the dining room below it.
    glass_ = ('Okno','Okno','Okno zavesa','Okno zavesa','Okno tamno')
    for i in range(23):
        u = -44.6+3.44*i
        if u<31.:
            pane(q,u,5.44,2.25,2.7,1.25,r.choice(glass_) if u<4. else 'Okno')
        if u<28.:
            pane(q,u,5.44,4.72,2.72,2.05,r.choice(glass_))
            q.block(u,5.47,5.28,2.76,.05,.07,'Bela farba')
            q.block(u,5.46,5.74,.09,.05,2.05,'Bela farba')
    for z0,z1,x1,nose,lean in ((2.2,3.6,37.6,5.,.3),(4.8,6.8,35.2,5.6,1.)):
        for (a,p),(c,e) in (((x1-nose,5.42),(x1-.42*nose,.76*5.42)),((x1-.42*nose,.76*5.42),(x1,.42*5.42)),((x1,.42*5.42),(x1,-.42*5.42)),((x1,-.42*5.42),(x1-.42*nose,-.76*5.42))):
            back = [lean*(z-(1.5 if x1>36. else 4.4))/2.7-.03 for z in (z0,z1)]
            for j in range(2):
                s,t = (j+.06)/2.,(j+.94)/2.
                (g0,h0),(g1,h1) = ((a+(c-a)*w,p+(e-p)*w) for w in (s,t))
                q.face([(g1-back[0],h1,z0),(g0-back[0],h0,z0),(g0-back[1],h0,z1),(g1-back[1],h1,z1)],'Okno')
    # The sun deck: rails, two awnings, deck chairs, the wheelhouse and a folding mast.
    z = 7.25
    rail(q,[(-47.2,-5.3),(-47.2,5.4),(29.,5.4),(33.4,2.6),(33.4,-2.6),(29.,-5.4)],z,1.05,3.)
    for i in range(7):
        u = -40.+11.*i
        q.tube((u,5.44,z+.6),(u,5.54,z+.6),.36,'e2662c',n=8)
    house(q,22.,27.6,2.3,z,z+2.25,'Bela farba',1.5,.35,over=.35)
    for s in (-1,1):
        for u in (23.,24.9):
            pane(q,u,s*2.32,z+1.,1.6,.95,'Okno zavesa',s)
    end_pane(q,27.45,0.,z+1.,1.8,.95,'Okno tamno')
    q.tube((21.2,0,z),(20.6,0,z+4.4),.09,'Bela farba',n=5)
    q.block(20.8,0,z+3.4,.2,1.9,.16,'Bela farba')
    spark(q,20.6,0,z+4.8,.2)
    for u0,u1 in ((-14.,6.),(-38.,-24.)):
        for u in np.linspace(u0,u1,4):
            for s in (-1,1):
                q.vertical(u,s*3.9,z,z+2.5,.06,'Bela farba',n=4)
        n = 7
        for i in range(n):
            a,c = u0-.4+(u1-u0+.8)*i/n,u0-.4+(u1-u0+.8)*(i+1)/n
            tone_ = ('Platno belo','Platno plavo')[i%2]
            q.strip([[(w,-4.2,z+2.35),(w,-2.1,z+2.72),(w,2.1,z+2.72),(w,4.2,z+2.35)] for w in (c,a)],tone_)
            q.face([(c,4.2,z+2.1),(a,4.2,z+2.1),(a,4.2,z+2.35),(c,4.2,z+2.35)],tone_)
        for i in range(5):
            u = u0+1.6+(u1-u0-3.)*i/4
            table(Plot(q,u,2.3 if i%2 else -.6,z,r.uniform(0,2.)),r,r.choice((2,3,3)))
    for i in range(13):
        u,v,t = 8.4+1.35*(i%7),(3.6,.2)[i//7],-.35
        f = Plot(q,u,v,z,pi/2.+t)
        f.block(.1,0,.34,1.3,.6,.07,'Platno belo')
        f.add([(-.5,-.3,.34),(-.5,.3,.34),(-1.05,.3,.86),(-1.05,-.3,.86)],[(0,1,2,3),(3,2,1,0)],'Platno plavo')
        if i%3!=1:
            folk(f,-.42,0,.36,0,'ground',1.7,r=r)
    for u,v,t in ((30.6,3.4,1.2),(31.,2.4,.9),(31.6,-1.2,.2),(17.6,4.7,1.5),(16.9,4.6,1.7),(-18.3,4.7,1.4),(-19.2,4.5,1.8),(-20.2,1.,.4),(-42.,4.7,1.5),(-43.,4.6,1.7),(-44.2,.6,2.6),(24.4,-3.6,.3)):
        folk(q,u,v,z,t,r=r)
    for u in (-46.4,-30.,12.):
        q.block(u,-1.6,z+.35,2.2,1.6,.7,'Bela farba')
    # On the fore deck: anchor winch, bollards and a sailor.
    q.tube((41.5,-1.2,2.1),(41.5,1.2,2.1),.42,'Liveno gvožđe',n=8)
    for s in (-1,1):
        for u in (39.6,40.4):
            q.vertical(u,s*3.3,1.55,2.15,.17,'Liveno gvožđe',n=6)
    folk(q,43.6,.4,1.55,.3,coat='fbf7ec',legs='25272c',r=r)
    q.tube((48.1,0,2.4),(48.5,0,5.6),.05,'Bela farba',n=4)
    drawn(b,'Kej • rečni brod')
    cloth('Rečni brod • pramac',q,(48.5,0,5.5),1.5,1.,turn+radians(95.),lambda i,j: 'f8f3e8' if j%4<2 else '2b4a86',4)
    q.tube((-48.4,0,2.),(-50.2,0,5.6),.06,'Bela farba',n=4)
    # Lines to the bollards on the quay.
    b = city_parts()
    for u,v in ((44.,-3.2),(-46.,-5.)):
        for off in (6.,-5.):
            p = Vector(q.where(u,v,2.4))
            e = Vector(q.where(u+off,-7.4,3.1))
            for i in range(4):
                b.tube(*(p.lerp(e,t)-Vector((0,0,.12*sin(pi*t))) for t in (i/4,(i+1)/4)),.013,'e9dcbd',n=3)
    drawn(b,'Kej • užad')
    lamp('Rečni brod • paluba',xyz(*q.where(-4.,1.,z+2.2)),7.,.3,'ffc478')
    return q


def heap(q,x0,x1,b,z,h,tones,r,cones=4):
    """Loose cargo, tipped from the crane in cones."""
    nx,ny = 6*cones,8
    tops = [(x0+(x1-x0)*(i+.5)/cones+r.uniform(-.8,.8),r.uniform(-.4,.4),h*r.uniform(.8,1.1)) for i in range(cones)]
    def at(i,j):
        x,d = x0+(x1-x0)*i/nx,-b+2.*b*j/ny
        up_ = max(top-.62*hypot(x-u,.9*(d-v)) for u,v,top in tops)
        return x,d,z+max(.12,up_+.12*sin(2.7*x+3.1*d))
    for i in range(nx):
        q.strip([[at(i+1,j) for j in range(ny+1)],[at(i,j) for j in range(ny+1)]],tones)


def barge(q,cargo,r,L=44.,B=10.2):
    """A push barge: bluff ends, a rusty side, an open hold full of sand or gravel."""
    half = lambda t: B/2.*(1.-.12*max(0.,(abs(t)-.46)/.04)**2)
    hull(q,[(t*L,half(t)) for t in (-.5,-.485,-.46,0.,.46,.485,.5)],
         [(.96,-.9,'Rđa'),(1.,.3,'Trup'),(1.,1.55,'Bela farba'),(1.005,1.75,'Rđa'),(.985,1.75,'')],1.75,'Paluba',
         lambda u,w: -.55*copysign(max(0.,abs(u)-20.)/2.,u)*(1.7-w))
    x1,b = 18.4,3.85
    for s in (-1,1):
        q.block(0,s*b,2.25,2.*x1,.22,1.1,'Rđa')
        q.block(s*x1,0,2.25,.22,2.*b+.22,1.1,'Rđa')
        for i in range(11):
            q.block(-17.+3.4*i,s*(b+.2),2.2,.16,.2,.95,'Trup')
        for u in (-20.6,20.6):
            for e in (-.45,.45):
                q.vertical(u+e,s*3.6,1.75,2.4,.2,'Trup',n=6)
    heap(q,-x1+.1,x1-.1,b-.1,1.9,2.6,cargo,r)
    q.tube((20.3,-1.3,2.3),(20.3,1.3,2.3),.5,'Trup',n=8)


def pusher(q,r):
    """The tug behind the barges, its wheelhouse high enough to look over them."""
    L,B = 21.,9.8
    half = lambda t: B/2.*(1.-.34*max(0.,(-t-.36)/.14)**2)
    hull(q,[(t*L,half(t)) for t in (-.5,-.47,-.43,-.36,0.,.44,.5)],
         [(.92,-.9,'8c2f2a'),(.97,.1,'1f4a63'),(1.,1.15,'Bela farba'),(1.015,1.32,'Guma'),(1.02,1.5,'Guma'),(.98,1.5,'')],1.48,'Paluba')
    for s in (-1,1):
        q.block(10.5,s*3.,2.9,.7,1.,3.4,'1f4a63')
        q.block(10.9,s*3.,2.9,.2,.8,3.2,'Guma')
        q.tube((-5.6,s*2.7,4.),(-5.9,s*2.7,7.9),.62,'e08a2c',.56,8)
        q.tube((-5.9,s*2.7,7.9),(-5.95,s*2.7,8.5),.58,'Trup',.56,8)
    house(q,-7.6,6.6,3.8,1.48,4.,'Bela farba',1.2,over=.35)
    house(q,-4.2,6.,3.2,4.2,6.6,'Bela farba',1.2,over=.4)
    house(q,-.6,5.6,2.9,6.8,9.2,'Bela farba',1.6,-.25,over=.45)
    for s in (-1,1):
        for u in (-6.2,-4.,-1.8,.4,2.6,4.6):
            pane(q,u,s*3.83,2.35,1.05,.95,'Okno' if r.random()<.6 else 'Okno zavesa',s)
        for u in (-2.8,-.6,1.6,3.8):
            pane(q,u,s*3.23,5.05,1.1,.95,'Okno' if r.random()<.5 else 'Okno tamno',s)
        for u in (.35,1.95,3.45):
            pane(q,u,s*2.93,7.6,1.35,1.2,'Okno zavesa',s)
    for v in (-2.2,.1,2.3):
        end_pane(q,-7.63,v,2.35 if v!=.1 else 1.6,1.05 if v!=.1 else .95,.95 if v!=.1 else 1.95,'Okno' if v!=.1 else '1f4a63',-1)
    for v in (-1.7,1.7):
        end_pane(q,-4.23,v,5.05,1.1,.95,'Okno',-1)
    for v in (-1.75,0.,1.75):
        end_pane(q,-.63,v,7.6,1.5,1.2,'Okno zavesa',-1)
    rail(q,[(-7.5,-3.9),(-7.5,3.9)],4.2,1.,1.3)
    rail(q,[(-4.4,3.3),(-7.4,3.9)],4.2,1.,1.5)
    rail(q,[(-4.4,-3.3),(-7.4,-3.9)],4.2,1.,1.5)
    rail(q,[(-9.9,-3.),(-10.1,0.),(-9.9,3.),(-7.8,4.7)],1.5,1.,1.4)
    rail(q,[(-.7,-3.3),(-4.3,-3.5),(-4.3,3.5),(-.7,3.3)],6.8,.95,1.4)
    q.tube((1.4,0,9.4),(1.2,0,13.4),.1,'Bela farba',.05,5)
    q.block(1.3,0,11.3,.22,2.3,.2,'Bela farba')
    q.block(1.3,0,12.4,.12,1.5,.1,'Bela farba')
    for z in (12.,12.9):
        spark(q,1.25,0,z+.3,.2)
    for s,m in ((-1,'Sijalica zelena'),(1,'Sijalica crvena')):
        spark(q,4.6,s*3.35,7.5,.2,m)
        q.tube((-7.7,s*3.2,5.),(-7.85,s*3.2,5.),.36,'e2662c',n=8)
    for x,d,t,coat in ((-9.1,1.4,2.9,'e2662c'),(-9.4,-1.5,3.4,'2c6096'),(-6.2,.8,2.7,'f6efe1')):
        folk(q,x,d,1.48 if x<-7.6 else 4.2,t,coat=coat,legs='2a3648',r=r)
    q.block(-3.2,0,7.15,1.4,2.2,.7,'e2662c')


def convoy(x,d,turn,k):
    """A pusher with two barges in line on the way down the river."""
    r = Random(1812)
    b = city_parts()
    q = Plot(b,x,d,0.,turn,k)
    pusher(Plot(q,-44.8,0,0),r)
    barge(Plot(q,-11.8,0,0),'Rečni pesak',r)
    first = Plot(q,32.7,0,0)
    barge(first,'Šljunak',r)
    folk(first,20.9,-2.4,1.75,.2,coat='e2662c',legs='2a3648',r=r)
    folk(first,-20.7,1.7,1.75,2.6,coat='e2662c',legs='473d3a',r=r)
    drawn(b,'Potisnica • gurač i barže')
    tug = Plot(q,-44.8,0,0)
    cloth('Gurač • zastava',tug,(-10.4,0,4.6),2.5,1.7,turn+radians(115.),serbian)
    b = city_parts()
    f = Plot(b,x,d,0.,turn,k)
    f.tube((-55.1,0,1.5),(-55.2,0,4.75),.05,'Bela farba',n=4)
    drawn(b,'Gurač • koplje')
    # The bow wave breaks along the side that faces the open river.
    crest('Potisnica • talasi',q,54.,5.4,112.,13.,.16)
    churn('Gurač • trag',tug,-10.4,44.,3.4,6.6,38,13)
    lamp('Gurač • paluba',xyz(*f.where(-55.4,0.,4.4)),3.4,.2,'ffd9a0')


def splav(x,d,turn,k):
    """A floating restaurant of dark timber: a terrace under strings of bulbs, the house behind it, tables on its balcony."""
    r = Random(1937)
    b = city_parts()
    q = Plot(b,x,d,0.,turn,k)
    w = 6.4
    for s in (-1,1):
        q.tube((-14.6,s*4.4,.1),(14.6,s*4.4,.1),.72,'Trup',n=8)
    q.block(0,0,.72,30.,2.*w,.34,'Splav')
    q.block(0,0,.92,30.3,2.*w+.3,.08,'Daske')
    z = .96
    # The house: posts, boarded walls with tall windows, a shingled roof with a deep overhang.
    x0,x1,e,h = -3.4,13.4,4.6,3.1
    q.block(.5*(x0+x1),0,z+.5*h,x1-x0,2.*e,h,'Splav')
    for s in (-1,1):
        for u in np.linspace(x0+1.5,x1-1.5,6):
            pane(q,u,s*(e+.03),z+.5,1.9,2.1,'Okno',s)
            q.block(u,s*(e+.05),z+1.6,.1,.08,2.1,'Splav')
            q.block(u,s*(e+.05),z+1.75,1.9,.08,.09,'Splav')
        for u in np.linspace(x0-.2,x1+.2,6):
            q.block(u,s*6.05,z+1.55,.22,.22,3.1,'Splav')
        rail(q,[(x0+.7,s*6.2),(x1+.4,s*6.2)],z,1.,1.4,'Splav',(1.,.55,.2))
        for i in range(8):
            bloom(q,x0+1.+2.1*i,s*6.32,z+1.02,.34,('d8262c','6a9a42','f4a3b5','6a9a42')[i%4])
    for v in (-3.1,-1.15,3.1):
        end_pane(q,x0-.03,v,z+.45,1.5,2.15,'Okno',-1)
        q.block(x0-.05,v,z+1.75,.08,1.5,.09,'Splav')
        q.block(x0-.05,v,z+1.5,.08,.1,2.15,'Splav')
    end_pane(q,x0-.03,1.05,z,1.5,2.5,'Okno zavesa',-1)
    ridge_,eave,low,over = z+6.3,z+3.05,w+.35,1.3
    a,c = x0-over,x1+.7
    slope = (ridge_-eave)/low
    for s in (-1,1):
        q.face([(a,s*low,eave),(c,s*low,eave),(c,0,ridge_),(a,0,ridge_)][::-s],'Šindra')
        q.face([(a,s*low,eave-.16),(c,s*low,eave-.16),(c,0,ridge_-.16),(a,0,ridge_-.16)][::s],'Splav')
        q.face([(a,s*low,eave-.16),(c,s*low,eave-.16),(c,s*low,eave),(a,s*low,eave)][::-s],'Splav')
        for u in (a,c):
            q.tube((u,s*low,eave-.05),(u,0,ridge_-.02),.17,'Splav',n=4)
    q.tube((a-.2,0,ridge_+.04),(c+.2,0,ridge_+.04),.16,'Splav',n=5)
    # The gable is a loft window over a balcony that looks up the river.
    g_ = x0-.04
    q.face([(g_,e,z+h),(g_,-e,z+h),(g_,-e,eave+slope*(low-e)-.2),(g_,0,ridge_-.2),(g_,e,eave+slope*(low-e)-.2)],'Splav')
    for v0,v1 in ((-2.3,-.12),(.12,2.3)):
        q.face([(g_-.05,v1,z+3.6),(g_-.05,v0,z+3.6),(g_-.05,v0,ridge_-.5-slope*abs(v0)),(g_-.05,v1,ridge_-.5-slope*abs(v1))],'Okno')
    q.block(x0-.75,0,z+3.22,1.5,6.6,.14,'Splav')
    rail(q,[(x0-.05,-3.2),(x0-1.45,-3.2),(x0-1.45,3.2),(x0-.05,3.2)],z+3.3,.95,1.,'Splav',(1.,.6,.25))
    for v,t in ((-2.2,3.),(-1.5,3.3),(1.3,2.9),(2.1,3.2)):
        folk(q,x0-1.,v,z+3.3,t,r=r)
    for i in range(9):
        bloom(q,x0-1.55,-3.1+.77*i,z+4.2,.27,('d8262c','6a9a42','f4a3b5')[i%3])
    q.block(8.6,2.2,ridge_-.7,.9,.9,2.,'Ploča')
    # The terrace: tables with white cloths, two parasols, a bar, posts that carry the bulbs.
    rail(q,[(x0-.2,-6.2),(-14.8,-6.2),(-14.8,6.2),(x0-.2,6.2)],z,1.,1.25,'Splav',(1.,.55,.2))
    for i,(u,v,n) in enumerate(((-13.,-4.3,3),(-13.,-.8,4),(-13.1,2.6,3),(-9.8,-2.6,4),(-9.7,1.2,3),(-9.9,4.6,4),(-6.6,-4.6,3),(-6.4,3.2,3))):
        table(Plot(q,u,v,z,r.uniform(0,2.)),r,n,('Platno belo','Platno crveno') if i in (1,5) else None)
    q.block(-6.2,-.7,z+.55,.7,2.6,1.1,'Splav')
    q.block(-6.2,-.7,z+1.13,.95,2.9,.08,'Daske')
    folk(q,-5.6,-.4,z,pi,coat='fbf7ec',legs='25272c',r=r)
    f = folk(q,-11.4,-2.,z,1.9,coat='fbf7ec',legs='25272c',hands=((.3,-.12,.62),(.3,.12,.62)),r=r)
    f.block(.32,0,.65,.2,.32,.03,'Aluminium')
    posts = [(-14.7,-6.1),(-14.7,0.),(-14.7,6.1),(-9.,-6.1),(-9.,6.1)]
    for u,v in posts:
        q.vertical(u,v,z,z+4.4,.1,'Splav',n=5)
        spark(q,u,v,z+4.85,.24)
    ends = [(a,-low+.5),(a,0.),(a,low-.5)]
    for (u,v),(p,s),zz in ((posts[0],ends[0],eave),(posts[1],ends[1],ridge_),(posts[2],ends[2],eave),(posts[0],ends[1],ridge_),(posts[2],ends[1],ridge_)):
        garland(q,(u,v,z+4.3),(p,s,zz),.5,12,.15)
    garland(q,(*posts[0],z+4.3),(*posts[1],z+4.3),.4,7,.15)
    garland(q,(*posts[1],z+4.3),(*posts[2],z+4.3),.4,7,.15)
    for s in (-1,1):
        garland(q,(a,s*low,eave-.1),(c,s*low,eave-.1),.0,20,.13)
        garland(q,(a,s*low,eave-.1),(a,0,ridge_-.1),.0,8,.13)
    for u,v in ((-14.2,-5.5),(-14.2,5.5),(-4.4,-5.4),(-4.4,5.4)):
        q.tube((u,v,z),(u,v,z+.6),.34,'Biber',.45,7)
        for j in range(6):
            bloom(q,u+.3*cos(j),v+.3*sin(j),z+.85+.2*(j%2),.3,('5a8a3a','7ba548','5a8a3a','d8262c')[j%4])
    # Dolphins that hold it in the stream, a gangway to the promenade, a boat of its own.
    for u in (-13.,13.):
        for v in (w+.55,):
            q.vertical(u,v,-1.5,4.2,.22,'Hrastovina',n=6)
            q.vertical(u,v,4.2,4.5,.24,'Bela farba',n=6)
    drawn(b,'Splav • restoran')
    b = city_parts()
    p,e = q.where(2.,-w,z),(bank(d+.4)+.05,d+.4,.66)
    p,e = Vector(p),Vector(e)
    side = Vector((-(e-p).y,(e-p).x,0)).normalized()*.21
    b.add([(*(v+s*side)[:2],v.z+h_) for h_ in (-.05,0.) for v in (p,e) for s in (-1,1)],
          [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],'Daske')
    for s in (-1,1):
        b.tube(p+s*side+Vector((0,0,.24)),e+s*side+Vector((0,0,.24)),.012,'Splav',n=3)
        for i in range(6):
            v = p.lerp(e,i/5.)+s*side
            b.tube(v,v+Vector((0,0,.24)),.01,'Splav',n=3)
    drawn(b,'Splav • mostić')
    lamp('Splav • terasa',xyz(*q.where(-9.6,0.,z+3.6)),13.,.35,'ffb968')
    lamp('Splav • doksat',xyz(*q.where(-3.9,-5.4,z+2.4)),4.4,.22,'ffb968')


def eight(q,r):
    """A racing eight with its cox."""
    L,B = 17.6,.64
    hull(q,[(t*L,B/2.*max(.05,1.-abs(2.*t)**2.2)**.8) for t in (-.5,-.42,-.27,0.,.27,.42,.5)],
         [(.5,-.14,'f3d9a0'),(1.,.12,'f3d9a0'),(1.03,.24,'Bela farba'),(.6,.26,'')],.2,'Bela farba')
    for i in range(8):
        u,s = -5.1+1.42*i,(-1)**i
        guest(q,u,0,.24,pi,1.85,r,coat='c93f30' if i%2 else 'f6efe1')
        q.block(u-.5,0,.36,.75,.3,.16,'2a3648')
        q.tube((u-.1,s*.18,1.1),(u-.62,s*.1,.82),.05,skins[i%4],.04,3)
        q.tube((u-.1,-s*.18,1.1),(u-.62,-s*.02,.82),.05,skins[i%4],.04,3)
        q.tube((u-.66,-s*.16,.82),(u+.72,s*3.1,.1),.035,'Bela farba',n=3)
        q.face([(u+.7,s*3.05,.14),(u+.95,s*3.5,.05),(u+.62,s*3.62,.05),(u+.42,s*3.1,.13)][::s],'c93f30')
        for e in (-.25,.25):
            q.tube((u-.3+e,s*.3,.3),(u-.3,s*.92,.42),.02,'Liveno gvožđe',n=3)
    guest(q,-6.9,0,.2,0.,1.6,r,coat='2c6096')


def kayak(q,tone,r):
    L,B = 4.7,.66
    hull(q,[(t*L,B/2.*max(.05,1.-abs(2.*t)**2.)**.85) for t in (-.5,-.38,-.2,0.,.2,.38,.5)],
         [(.6,-.12,tone),(1.,.1,tone),(.75,.24,tone),(.3,.3,'')],.3,tone)
    guest(q,-.25,0,.14,0.,r=r)
    t = r.uniform(-.45,.45)
    a,c = (.25+.25*t,1.12,.75-t),(.25-.25*t,-1.12,.75+t)
    q.tube(a,c,.028,'Guma',n=3)
    for p,s in ((a,1),(c,-1)):
        q.block(p[0],p[1]+.1*s,p[2],.12,.42,.16,'e6ae3a')
    for s in (-1,1):
        q.tube((-.2,s*.2,.9),(.22,s*.45,.75-s*.4*t),.05,skins[0],.04,3)


def old_boat(q,tone,L=6.4,B=1.56):
    """A tarred wooden boat of the Danube, the bow drawn up to a point."""
    top = lambda u: .44+.42*max(0.,u/(.5*L))**2.4
    half = lambda t: B/2.*(max(.04,1.-(max(0.,t)/.5)**2.4)**.8 if t>0. else 1.-.3*(max(0.,-.1-t)/.4)**2)
    hull(q,[(t*L,half(t)) for t in (-.5,-.36,-.15,.08,.26,.39,.46,.5)],
         [(.68,-.16,'Hrastovina'),(.88,.08,'Hrastovina'),(1.,lambda u: top(u)-.12,tone),(1.03,top,'Daske'),(.9,top,'Daske'),(.8,.12,'')],
         .12,'Daske',lambda u,w: .55*w*max(0.,u/(.5*L))**3)
    for t in (-.34,-.04,.24):
        q.block(t*L,0,.38,.3,B*(.82 if t<.2 else .66),.06,'Daske')


def fishing_boat(q,r):
    """The boat of a Danube fisherman, a canvas tilt over its hoops. He hauls the net at the bow, his mate holds her with the oars."""
    old_boat(Plot(q,0,0,0,0,1.46),'3f7f62',6.6,1.5)
    n = 8
    arch = [(.98*cos(pi*i/n),.55+1.32*sin(pi*i/n)**.8) for i in range(n+1)]
    for (u0,u1),tone in zip(((-1.9,-.85),(-.85,.2)),('Platno belo','Platno žuto')):
        q.strip([[(u,v,z) for v,z in arch] for u in (u0,u1)],tone)
        q.strip([[(u,.96*v,z-.05) for v,z in arch] for u in (u1,u0)],'Hrastovina')
    for u in (-1.9,.2):
        q.pipe([(u,v,z) for v,z in arch],.035,'Hrastovina')
    # The mate on the stern thwart with both oars out.
    folk(q,-3.1,0,.6,0.,'sit',coat='2c6096',legs='4d5d5b',hat='e3c583',hands=((.34,-.14,.6),(.34,.14,.6)),r=r)
    for s in (-1,1):
        q.tube((-2.75,s*.22,1.18),(-2.2,s*3.1,.12),.04,'Daske',n=3)
        q.face([(-2.32,s*2.75,.26),(-2.02,s*2.8,.24),(-2.1,s*3.6,.02),(-2.34,s*3.55,.03)][::s],'Daske')
    folk(q,2.75,.28,.2,.5,coat='e2662c',legs='5d4637',hat='3f5f6f',hands=((.34,-.08,.5),(.36,.14,.46)),r=r)
    # Net, floats, crates of fish, a lantern and the dog.
    for i in range(11):
        bloom(q,1.15+.75*r.random(),r.uniform(-.55,.55),.32+.05*(i%4),r.uniform(.24,.36),('5d7f6a','7a9a84','4d6a5a')[i%3])
    q.strip([[(3.05,.6,.98),(3.35,.52,.98)],[(3.15,1.12,.62),(3.45,1.04,.62)],[(3.4,1.6,-.05),(3.7,1.5,-.05)]],'4d6a5a')
    q.strip([[(3.35,.46,.94),(3.05,.54,.94)],[(3.45,.98,.58),(3.15,1.06,.58)],[(3.7,1.44,-.09),(3.4,1.54,-.09)]],'4d6a5a')
    for i in range(15):
        t = i/14.
        bloom(q,3.8+7.6*t,1.65+2.6*sin(2.2*t),.08,.17,('e2662c','fbf7ec')[i%4==3])
    for u,v in ((.62,.42),(.62,-.4)):
        q.block(u,v,.42,.7,.5,.34,'Daske')
        q.block(u,v,.6,.6,.42,.05,'a9b7bd')
    q.vertical(-4.45,0,.5,2.5,.05,'Hrastovina',n=4)
    spark(q,-4.45,0,2.98,.2)
    dog(q,3.9,0,.72,.1,'8a5a35',.85)


def homeward_boat(q,r):
    """The second fishing boat is on its way home: an awning, crates of fish, the rods upright in their holders."""
    old_boat(Plot(q,0,0,0,0,1.28),'2c6096',6.4,1.56)
    for u in (-1.6,1.):
        for s in (-1,1):
            q.vertical(u,s*.86,.5,2.1,.045,'Daske',n=4)
    roof = ((-1.08,2.0),(-.6,2.26),(0.,2.36),(.6,2.26),(1.08,2.0))
    for i in range(5):
        u0,u1 = -1.9+.63*i,-1.27+.63*i
        q.strip([[(u,v,z) for v,z in roof] for u in (u1,u0)],('Platno belo','Platno plavo')[i%2])
        q.strip([[(u,v,z-.06) for v,z in roof] for u in (u0,u1)],'Platno belo')
        for s in (-1,1):
            q.face([(u0,s*1.08,1.78),(u1,s*1.08,1.78),(u1,s*1.08,2.),(u0,s*1.08,2.)][::-s],('Platno belo','Platno plavo')[i%2])
            q.face([(u0,s*1.03,1.78),(u1,s*1.03,1.78),(u1,s*1.03,2.),(u0,s*1.03,2.)][::s],'Platno belo')
    folk(q,-2.9,0,.55,0.,'sit',coat='f6efe1',legs='5d4637',hat='3f5f6f',hands=((-.2,-.16,.42),(.24,.14,.5)),r=r)
    folk(q,1.55,.1,.55,.25,'sit',coat='c93f30',legs='4d5d5b',hat='e3c583',hands=((.3,-.1,.42),(.3,.12,.42)),r=r)
    for u,v,h in ((-1.,.36,.4),(-1.,-.36,.4),(-.25,.36,.4),(-.25,.34,.78)):
        q.block(u,v,h,.66,.5,.34,'Daske')
        q.block(u,v,h+.18,.56,.42,.05,'a9b7bd')
    for i in range(9):
        bloom(q,2.3+.6*r.random(),r.uniform(-.34,.34),.5+.05*(i%3),r.uniform(.2,.3),('5d7f6a','7a9a84','4d6a5a')[i%3])
    for s,lean in ((-1,-.5),(1,-.7),(1,-.2)):
        q.tube((-2.3,s*.74,.6),(-2.3+lean,s*1.05,3.5),.03,'Hrastovina',.014,3)
    q.block(-4.2,0,.75,.4,.5,.75,'Trup')
    q.tube((3.7,0,1.1),(3.75,0,2.1),.03,'Bela farba',n=3)
    spark(q,3.75,0,2.5,.15)


def rowing_boat(q,tone):
    L,B = 4.3,1.5
    half = lambda t: B/2.*(max(.03,1.-(max(0.,t)/.5)**2.2)**.78 if t>0. else 1.-.4*(max(0.,-.05-t)/.45)**2)
    top = lambda u: .42+.2*max(0.,2.*u/L)**2
    hull(q,[(t*L,half(t)) for t in (-.5,-.3,0.,.2,.35,.45,.5)],
         [(.6,-.16,tone),(.88,.08,tone),(1.,top,'Bela farba'),(1.02,lambda u: top(u)+.06,'Bela farba'),
          (.88,lambda u: top(u)+.06,'Bela farba'),(.8,.12,'')],.12,'Daske')
    for t in (-.3,.05,.3):
        q.block(t*L,0,.34,.25,B*(.8 if t<.2 else .6),.06,'Daske')
    for s in (-1,1):
        q.tube((-1.5,s*.3,.46),(1.5,s*.34,.5),.035,'Daske',n=3)


def rescue_launch(q,r):
    """The launch of the river rescue: orange below, a white cabin with a blue light."""
    L,B = 8.8,3.
    half = outline(B,.05,2.2,.1,.12)
    top = lambda u: .95+.5*max(0.,2.*u/L)**2
    hull(q,[(t*L,half(t)) for t in (-.5,-.4,-.2,.05,.2,.33,.43,.48,.5)],
         [(.72,-.25,'e2662c'),(.93,.3,'e2662c'),(1.,lambda u: top(u)-.2,'Bela farba'),(1.04,top,'Guma'),(.9,top,'Bela farba'),(.86,.6,'')],
         .6,'Paluba',lambda u,w: .5*w*max(0.,2.*u/L)**3)
    house(q,-1.5,1.9,1.05,.6,2.45,'Bela farba',.9,.5,over=.12,thick=.12)
    for s in (-1,1):
        for u in (-.8,.35):
            pane(q,u,s*1.07,1.45,.95,.75,'Okno',s)
        q.face([(-1.3,s*1.075,.95),(1.,s*1.075,.95),(1.,s*1.075,1.2),(-1.3,s*1.075,1.2)][::-s],'e2662c')
    q.face([(1.86-.27,-.42,1.5),(1.86-.27,.42,1.5),(1.86-.5,.42,2.3),(1.86-.5,-.42,2.3)],'Okno zavesa')
    q.block(-.2,0,2.72,.3,1.2,.16,'3f7fd8')
    q.tube((-1.2,0,2.55),(-1.5,0,4.1),.05,'Bela farba',n=4)
    spark(q,-1.5,0,4.45,.14)
    q.block(-4.5,0,.85,.5,.6,1.1,'Trup')
    rail(q,[(2.4,1.1),(3.7,.6),(4.3,0.),(3.7,-.6),(2.4,-1.1)],1.35,.6,1.)
    folk(q,-2.6,.4,.6,.3,coat='e2662c',legs='2a3648',r=r)
    folk(q,2.7,-.1,1.05,.2,coat='e2662c',legs='2a3648',r=r)
    q.tube((-1.52,.6,1.5),(-1.62,.6,1.5),.34,'e2662c',n=8)


def pedal_boat(q,tone,r,crew=2):
    for s in (-1,1):
        spindle(q,[(-1.9,s*.68,.18,.1,.1),(-1.5,s*.68,.12,.3,.3),(1.3,s*.68,.12,.3,.3),(2.1,s*.68,.36,.08,.08)],tone)
    q.block(-.1,0,.42,2.6,1.1,.12,'Bela farba')
    for s in (-1,1):
        q.block(-.45,s*.36,.62,.5,.5,.1,tone)
        q.block(-.75,s*.36,.95,.1,.5,.6,tone)
        if (s+1)//2<crew:
            folk(q,-.4,s*.36,.67,0.,'sit',r=r)


def swan(q,x,d,turn,k):
    f = Plot(q,x,d,0.,turn,k)
    spindle(f,[(-.62,0,.3,.03,.03),(-.42,0,.16,.2,.16),(-.05,0,.12,.27,.2),(.28,0,.13,.16,.15),(.4,0,.16,.05,.06)],'fdfcf7',6)
    f.pipe([(.32,0,.16),(.46,0,.42),(.36,0,.68),(.44,0,.8)],.05,'fdfcf7',4)
    f.tube((.42,0,.8),(.56,0,.77),.055,'fdfcf7',.035,4)
    f.tube((.56,0,.77),(.72,0,.72),.032,'e08a2c',.014,4)


def duck(q,x,d,turn,drake,k=.36):
    f = Plot(q,x,d,0.,turn,k)
    spindle(f,[(-.3,0,.12,.015,.015),(-.18,0,.07,.09,.07),(.03,0,.06,.105,.085),(.19,0,.075,.045,.055)],'b9ad9a' if drake else '7a6650',6)
    f.tube((.14,0,.08),(.18,0,.23),.04,'2c6149' if drake else '5a4936',.05,5)
    f.tube((.18,0,.225),(.31,0,.2),.032,'e4ab3a',.018,4)


def fairway_mark(q,x,d,tone):
    """A buoy of the shipping lane."""
    k = near_scale(d)*1.15
    f = Plot(q,x,d,0.,.4,k)
    turned(f,0,0,[(-.4,.9),(.35,.95),(.55,.6),(2.2,.32),(2.9,.32)],tone,8)
    f.tube((0,0,2.9),(0,0,3.4),.05,'Bela farba',n=4)
    spark(f,0,0,3.9,.2,'Sijalica crvena' if tone=='c93f30' else 'Sijalica zelena')


def afloat(b,px,pd,turn_,k=1.):
    return Plot(b,px,pd,.0,turn_,k*near_scale(pd))


def on_the_river():
    r = Random(1716)
    river_liner(-19.55,-26.,radians(258.),.222)
    convoy(-4.05,-3.,radians(85.5),.212)
    splav(-2.55,-45.6,radians(78.7),.238)

    # A crew at training, its coach's launch behind it.
    b = city_parts()
    x,d,a = -11.6,-41.5,radians(24.)
    eight(afloat(b,x,d,a),r)
    drawn(b,'Osmerac')
    k = near_scale(d)
    wash('Osmerac • trag',x,d,a,17.6*k,1.2*k,12,.3,1.1,.35)
    b = city_parts()
    for i,(x,d,a,tone) in enumerate(((-4.9,-58.6,radians(203.),'e6ae3a'),(-3.9,-61.6,radians(190.),'c93f30'),(-6.4,-62.2,radians(212.),'3f8068'))):
        kayak(afloat(b,x,d,a,1.1),tone,r)
        k = 1.1*near_scale(d)
        wash(f'Kajak • trag {i}',x,d,a,4.7*k,.8*k,8,.22,.9,.7)
    drawn(b,'Kajaci')

    b = city_parts()
    x,d,a = -11.2,-59.4,radians(68.)
    q = afloat(b,x,d,a,1.05)
    rescue_launch(q,r)
    drawn(b,'Rečna služba spasavanja')
    k = 1.05*near_scale(d)
    wash('Rečna služba • trag',x,d,a,8.8*k,3.*k,30,.5,1.05,1.5)

    # Two old wooden boats: one drifts with the net, one comes home with the catch.
    b = city_parts()
    fishing_boat(afloat(b,-3.2,-84.6,radians(160.),1.06),r)
    drawn(b,'Čamac alasa')
    b = city_parts()
    x,d,a = 1.9,-78.4,radians(137.)
    q = afloat(b,x,d,a,1.06)
    homeward_boat(q,r)
    drawn(b,'Čamac s ulovom')
    k = 1.06*near_scale(d)
    wash('Čamac s ulovom • trag',x,d,a,8.2*k,2.*k,12,.36,.9,.9)

    b = city_parts()
    fairway_mark(b,-6.35,-24.6,'c93f30')
    fairway_mark(b,-14.6,-31.5,'3f8068')
    for x,d,t in ((-.4,-91.6,2.7),(.7,-90.2,2.9),(-1.6,-93.6,2.4),(1.9,-92.4,3.3),(1.2,-52.4,2.),(2.,-54.2,1.7)):
        swan(b,x,d,t,1.05*near_scale(d))
    for x,d,n,t in ((-7.4,-70.6,4,.6),(2.6,-66.2,3,2.6),(-5.,-99.4,4,.4),(-.2,-33.4,4,2.5),(-13.4,-36.4,3,.4)):
        for i in range(n):
            duck(b,x+.42*(i%2)+r.uniform(-.1,.1),d+.8*(i//2)+r.uniform(-.25,.25),t+r.uniform(-.35,.35),i%2==0,(1.35-.15*i)*near_scale(d))
    drawn(b,'Labudovi i patke')


# --- The ground of the near shore ---
def course(points,step=.5):
    """A smooth line through the points."""
    line = []
    for i in range(len(points)-1):
        a,b,c,e = (Vector(points[min(len(points)-1,max(0,i+k))]) for k in (-1,0,1,2))
        n = max(1,round((c-b).length/step))
        for j in range(n):
            t = j/n
            line.append(.5*(2.*b+(c-a)*t+(2.*a-5.*b+4.*c-e)*t*t+(3.*b-a-3.*c+e)*t**3))
    return line+[Vector(points[-1])]


def apart(line,x,d):
    """Distance from a line, positive on its right."""
    p = np.array((x,d))-line[:-1]
    b = line[1:]-line[:-1]
    t = np.clip((p*b).sum(1)/(b*b).sum(1),0.,1.)
    away = p-b*t[:,None]
    i = (away*away).sum(1).argmin()
    return -copysign(sqrt((away[i]*away[i]).sum()),b[i,0]*p[i,1]-b[i,1]*p[i,0])


def note(ob,label,values):
    """Hand each vertex its place in the plan, for the paths and flowers of the shader."""
    ob.data.attributes.new(label,'FLOAT_VECTOR','POINT').data.foreach_set('vector',[float(w) for v in values for w in v])


class Figure:
    """A number in a material, so that a plan can be written as plain arithmetic."""
    def __init__(self,tree,socket):
        self.tree,self.socket = tree,socket

    def do(self,op,*rest,clamp=False):
        n = self.tree.nodes.new('ShaderNodeMath')
        n.operation,n.use_clamp = op,clamp
        for slot,v in zip(n.inputs,(self,*rest)):
            if isinstance(v,Figure):
                self.tree.links.new(v.socket,slot)
            else:
                slot.default_value = v
        return Figure(self.tree,n.outputs[0])

    def __add__(self,v): return self.do('ADD',v)
    def __sub__(self,v): return self.do('SUBTRACT',v)
    def __mul__(self,v): return self.do('MULTIPLY',v)
    __radd__,__rmul__ = __add__,__mul__
    def __rsub__(self,v): return self*-1.+v
    def below(self,edge,soft=.03):
        """1 below the edge, 0 above it, with a soft change of the given width."""
        return ((edge-self)*(1./soft)).do('ADD',.5,clamp=True)
    def above(self,edge,soft=.03): return 1.-self.below(edge,soft)


class Plan:
    """Draws on the ground of a material, in the coordinates that note() stored."""
    def __init__(self,mat,label):
        self.tree = material(mat).node_tree
        self.shader = self.tree.nodes['Principled BSDF']
        self.place,self.axes = self.read(label)
        self.tone = self.shader.inputs['Base Color'].links[0].from_socket

    def read(self,label):
        n = self.tree.nodes.new('ShaderNodeAttribute')
        n.attribute_name = label
        split = self.tree.nodes.new('ShaderNodeSeparateXYZ')
        self.tree.links.new(n.outputs['Vector'],split.inputs[0])
        return n.outputs['Vector'],[Figure(self.tree,s) for s in split.outputs]

    def scaled(self,x,y):
        n = self.tree.nodes.new('ShaderNodeVectorMath')
        n.operation = 'MULTIPLY'
        self.tree.links.new(self.place,n.inputs[0])
        n.inputs[1].default_value = (x,y,0.)
        return n.outputs[0]

    def noise(self,x,y,detail=2.):
        n = self.tree.nodes.new('ShaderNodeTexNoise')
        self.tree.links.new(self.scaled(x,y),n.inputs['Vector'])
        n.inputs['Scale'].default_value,n.inputs['Detail'].default_value = 1.,detail
        return Figure(self.tree,n.outputs[0])

    def cells(self,x,y):
        """Distance to the nearest of many scattered points, and three random figures of that point."""
        n = self.tree.nodes.new('ShaderNodeTexVoronoi')
        self.tree.links.new(self.scaled(x,y),n.inputs['Vector'])
        n.inputs['Scale'].default_value = 1.
        split = self.tree.nodes.new('ShaderNodeSeparateColor')
        self.tree.links.new(n.outputs['Color'],split.inputs[0])
        return Figure(self.tree,n.outputs['Distance']),[Figure(self.tree,s) for s in split.outputs]

    def paint(self,tone,share):
        n = self.tree.nodes.new('ShaderNodeMixRGB')
        self.tree.links.new(share.socket,n.inputs[0])
        self.tree.links.new(self.tone,n.inputs[1])
        n.inputs[2].default_value = color(tone)
        self.tone = n.outputs[0]

    def speckle(self,size,share,radius,tones,where=None):
        """Round spots of several colours: flowers in a meadow, footprints in the sand."""
        away,(a,_,c) = self.cells(size,size)
        for k,tone in enumerate(tones):
            spots = away.below(radius,.12)*c.above(1.-share,.01)*a.above(k/len(tones),.01)*a.below((k+1)/len(tones),.01)
            self.paint(tone,spots if where is None else spots*where)

    def finish(self):
        self.tree.links.new(self.tone,self.shader.inputs['Base Color'])


# Clearings of the park, mown short: centre, radii, bearing.
festival, picnic, belvedere, garden, court_green = (10.1,-66.6),(18.6,-46.6),(4.3,-20.6),(12.6,-92.),(19.4,-73.)
clearings = [(*festival,4.7,8.4,-.12),(*picnic,5.4,8.6,.1),(*belvedere,4.4,6.6,.0),(*garden,4.4,7.6,.2),(*court_green,3.,6.2,.1),(9.4,-37.4,1.7,5.,.25)]


# Short cuts that feet have worn through the grass.
tracks = (((12.7,-36.),(16.,-42.4)),((15.3,-63.4),(16.8,-50.2)),((5.7,-71.4),(9.4,-64.2)),((15.4,-88.4),(19.5,-73.6)),((3.4,-33.6),(6.6,-24.2)))


def open_ground(x,d):
    """1 in the middle of a clearing, 0 at its edge, less outside."""
    best = -1.
    for u,v,a,b,t in clearings:
        p,q = x-u,d-v
        best = max(best,1.-hypot((p*cos(t)+q*sin(t))/a,(q*cos(t)-p*sin(t))/b))
    return best


def meadow(ob,shades):
    """Mown clearings, long grass with flowers in drifts, trodden edges. shades lists (x, d, radius) of the trees."""
    flat = [(bank(-133+1.926*j)+i*1.119-.217,-133+1.926*j) for i in range(83) for j in range(103)]
    note(ob,'Livada',[(x,d,0.) for x,d in flat])
    note(ob,'Proplanci',[(open_ground(x,d),max([0.]+[1.-hypot(x-u,d-v)/(1.7*w) for u,v,w in shades]) if d<0. else 0.,ease((-5.-d)/6.)) for x,d in flat])
    p = Plan('Livada','Livada')
    x,d,_ = p.axes
    green,shade,front = p.read('Proplanci')[1]
    fine,broad,wide = p.noise(2.6,1.9),p.noise(.33,.21,3.),p.noise(.12,.1)
    rough = (broad-.5)*.9+(fine-.5)*.24
    long_ = (green+rough*.42).below(.05,.13)*front
    mown = (green+rough*.42).above(.05,.13)*front
    p.paint('93a04a',front*.85)
    p.paint('6d8339',long_*broad.below(.52,.16)*.9)
    p.paint('a5a955',long_*broad.above(.56,.12)*.75)
    p.paint('587135',long_*fine.above(.57,.1)*.5)
    p.paint('b4c063',mown*.92)
    p.paint('9fb053',mown*((x*.93+d*.36)*.62).do('FRACT').below(.5,.12)*.55)
    p.paint('c7c877',mown*fine.above(.56,.12)*.5)
    # Flowers keep to the long grass: poppies here, daisies and buttercups there, sage farther up.
    drift = long_*p.noise(.42,.3,2.).above(.5,.07)*shade.below(.42,.2)
    pale,red,blue = wide.above(.51,.05),wide.below(.49,.05),broad.below(.47,.06)
    p.paint('c3bf7e',drift*pale*.3)
    p.paint('b0693f',drift*red*.15)
    p.paint('8b8c86',drift*blue*.26)
    p.speckle(6.4,.66,.27,('f7f1e0','f1c93b','f7f1e0'),drift*pale)
    p.speckle(3.9,.4,.21,('fbf6e8','f3d25a'),drift*pale)
    p.speckle(5.8,.6,.28,('d9452f','e4603c','d9452f'),drift*red)
    p.speckle(3.7,.38,.22,('df4a30','f7f1e0'),drift*red)
    p.speckle(6.9,.5,.27,('8d7cc0','a897d2','b06aa8'),drift*blue)
    p.paint('6b7237',shade.above(.28,.4)*fine.above(.4,.3)*.5*front)
    sway = (p.noise(.55,.55,1.)-.5)*1.6
    for (a,b),(c,e) in tracks:
        long_way = hypot(c-a,e-b)
        u,v = (c-a)/long_way,(e-b)/long_way
        along,aside = (x-a)*u+(d-b)*v,((x-a)*v-(d-b)*u+sway).do('ABSOLUTE')
        p.paint('c6a76c',aside.below(.17,.18)*along.above(.0,.6)*along.below(long_way,.6)*fine.above(.26,.3)*.8)
    p.finish()


walks = {}


def walk(name,points,wide,lift=.05):
    """A gravel path that follows the slope. Its ends dip under the paths they come from."""
    line = np.array([tuple(p) for p in course(points,.5)])
    way = np.gradient(line,axis=0)
    way /= np.hypot(way[:,0],way[:,1])[:,None]
    walks[name] = line
    n = len(line)-1
    def at(i,j):
        s,h = verge(6-j,lift*(.44+.56*ease(min(i,n-i)/2.)))
        x,d = line[i][0]+way[i][1]*s*wide,line[i][1]-way[i][0]*s*wide
        return xyz(x,d,hillside_z(x,d)+h)
    grid_mesh(name,n,6,at,'Pod')


# The town beach: its water's edge from the quay wall to well below the picture.
shore = np.array([tuple(p) for p in course(((-36.,-44.5),(-29.,-48.),(-24.4,-51.8),(-21.2,-57.),(-18.9,-62.),(-16.2,-67.),(-13.4,-72.6),(-11.6,-79.),(-9.8,-85.4),(-7.9,-91.6),(-6.9,-98.),(-6.5,-106.),(-6.3,-115.),(-6.,-126.)),.7)])


def inland(x,d):
    return apart(shore,x,d)


def sand(x,d):
    s = inland(x,d)
    z = float(np.interp(s,(-2.4,-.8,0.,.5,1.4,3.2,7.,12.,20.),(-.46,-.13,-.012,.045,.11,.24,.36,.46,.6)))
    return z+.02*ease((s-.8)/1.6)*(sin(1.7*x+.9*d)+.7*sin(2.6*d-1.1*x))


def beach():
    """Yellow river sand, wet along the water, trodden behind, with grass under the willows at the back."""
    line = shore[::2]
    side = np.gradient(line,axis=0)
    wide = np.ones(9)/9.
    side = np.stack([np.convolve(np.pad(side[:,k],4,mode='edge'),wide,'valid') for k in (0,1)],1)
    side /= np.hypot(side[:,0],side[:,1])[:,None]
    steps = (26.,21.,17.,14.,12.,10.4,9.,7.8,6.7,5.7,4.8,4.,3.3,2.7,2.1,1.6,1.2,.85,.55,.3,.08,-.15,-.45,-.9,-1.7)
    at = [[(p[0]+q[1]*s,p[1]-q[0]*s) for s in steps] for p,q in zip(line,side)]
    ob = grid_mesh('Shore',len(at)-1,len(steps)-1,lambda i,j: xyz(*at[i][j],sand(*at[i][j])),'Pesak')
    flat = [p for row in at for p in row]
    note(ob,'Plaža',[(x,d,inland(x,d)) for x,d in flat])
    p = Plan('Pesak','Plaža')
    x,d,s = p.axes
    fine,broad = p.noise(2.7,2.7),p.noise(.4,.4,3.)
    p.paint('fbecc9',broad.above(.5,.16)*.7)
    p.paint('d3b581',fine.above(.55,.1)*.4)
    p.speckle(4.6,.55,.29,('d8bd8a','cba974'),s.above(.7,.4)*broad.below(.55,.12))
    lawn = (s+(broad-.5)*7.+(fine-.5)*1.4).above(7.4,1.)
    p.paint('a9b25a',lawn*.94)
    p.paint('7f9444',lawn*fine.above(.47,.12)*.75)
    p.speckle(6.,.5,.27,('f7f1e0','f1c93b'),lawn*broad.above(.5,.1))
    p.paint('b99a68',(s+(fine-.5)*.3).below(.42,.16)*.85)
    p.paint('8b7650',(s+(fine-.5)*.2).below(.1,.1)*.8)
    p.finish()


# --- Trees of many small leaves ---
def sun_leaves(label,tones,power=.5):
    """Foliage with a little light of its own, so that no crown near the viewer turns into a dark lump."""
    result = [foliage(label+' '+tone_,tone_) for tone_ in tones]
    for m,tone_ in zip(result,tones):
        shader = m.node_tree.nodes['Principled BSDF']
        shader.inputs['Emission Color'].default_value = color(tone_)
        for frame_,phase in moments:
            gain = dict(day=.24,evening=.44,dawn=.31,night=.02,dusk=.09)[phase]
            key(shader.inputs['Emission Strength'],'default_value',power*gain,frame_)
    return result


# Middle of the crown, half its width and half its height as shares of the tree, boughs, leaves on
# each and their size, bark, then the tones from the shade up to the light.
kinds = {
    'Vrba':   (.62,.31,.36,44,34,.034,'Bark',('5f7a35','7a9443','94ab52','adbd66','c5cd7f')),
    'Jablan': (.54,.105,.46,48,42,.021,'Bark',('466b2c','5e8138','7a9a44','94ae50','b0be62')),
    'Breza':  (.60,.19,.385,42,40,.026,'Bela kora',('5b7d3c','779650','92ac5f','aebf74','c8d08c')),
    'Lipa':   (.60,.29,.37,50,46,.029,'Bark',('3f652c','557d37','6f9442','8baa50','a9bf66')),
    'Javor':  (.61,.27,.35,48,46,.03,'Bark',('4a6a2c','648338','829c43','a0b253','bfc56c')),
    'Platan': (.61,.36,.36,54,46,.031,'Bela kora',('4d7236','678b43','83a251','9eb664','bac97f')),
    'Šljiva': (.60,.26,.34,42,40,.03,'Bark',('5e2f35','7a3f41','97544c','b06c58','c98a6c')),
}
shrub_tones = ('3f5f2e','557537','6e8c43','8ba254','a7b569')
petals = (('b8506f','d9738d','f0a3b2'),('8a78b8','aa98d2','cbbde4'),('f6f0dc','fbf6e8','fffdf2'),('e0a92e','f1c94a','f8dd80'))
reed_tones = ('66803a','86984a','a5ab5c','c2b873','e2d3a4','f1e7c9')
crowns = {name: Batch(sun_leaves('Lišće '+name,row[-1])) for name,row in kinds.items()}
crowns['Žbunje'] = Batch(sun_leaves('Lišće žbunje',shrub_tones+sum(petals,())))
crowns['Trska'] = Batch(sun_leaves('Lišće trska',reed_tones,.45))
wood = city_parts()
shades = []


def near_tree(kind,x,d,z,h,r):
    """A tree of many small leaves on boughs in a loose shell. Little grows inside, where no light reaches."""
    mid,wide,tall,boughs,per,size,bark,_ = kinds[kind]
    leaf_ = crowns[kind]
    # A tall tree has more boughs. Its leaves stay as small as those of its neighbours.
    boughs,size = round(boughs*(h/3.)**1.05),size*(3./h)**.5
    foot,root = Vector((x,d,z)),xyz(x,d,z)
    along = lambda v: xyz(v.x,v.y,v.z)
    span_ = TreeSpan(x,d,z,leaf_)
    fork = foot+Vector((r.uniform(-.025,.025),r.uniform(-.025,.025),mid-.7*tall))*h
    wood.tube(foot-Vector((0,0,.05*h)),foot.lerp(fork,.12),.025*h,bark,.019*h,8)
    wood.tube(foot.lerp(fork,.12),fork,.019*h,bark,.014*h,7)
    for i in range(6):
        a = 2.399*i+r.uniform(-.2,.2)
        end = foot+Vector((.66*wide*cos(a),.66*wide*sin(a),mid+tall*(.13*i-.36)))*h
        knee = fork.lerp(end,.5)+Vector((0,0,.02*h))
        wood.tube(fork,knee,.01*h,bark,.007*h,3)
        wood.tube(knee,end,.007*h,bark,.002*h,3)
    spin = r.uniform(0,6.)
    weeping = kind=='Vrba'
    for i in range(boughs):
        t = 1.-2.*(i+.5)/boughs
        if weeping:
            t = abs(t)**.7
        a = 2.399*i+spin
        ring_ = sqrt(1.-t*t)*(1.-.22*max(0.,t))
        f = r.uniform(.72,1.)
        c = root+along(Vector((wide*f*ring_*cos(a),wide*f*ring_*sin(a),mid+f*tall*t)))*h
        tones_ = (2,3,3,4,4) if t>.45 else (1,2,3,3,4) if t>-.1 else (0,1,1,2) if t>-.6 else (0,0,1)
        if weeping:
            # Long whips that hang from the dome almost to the ground.
            fall = r.uniform(.62,1.)*(mid+f*tall*t-.12)
            for j in range(per+12):
                s = (j+r.random())/(per+12)
                p = c+along(Vector((.05*cos(a)*sin(pi*s)+r.uniform(-.022,.022),.05*sin(a)*sin(pi*s)+r.uniform(-.022,.022),-fall*s)))*h
                turn_ = r.uniform(0,2.*pi)
                way = along(Vector((.35*cos(turn_),.35*sin(turn_),-1.)))
                leaf_.leaf(p,p+way*h*size*r.uniform(1.,1.5),.32*size*h,turn_+pi/2.,r.choice((1,2,3,3,4) if s<.6 else (0,1,2,3)),0.)
            continue
        for j in range(per):
            turn_ = r.uniform(0,2.*pi)
            way = Vector((cos(turn_),sin(turn_),r.uniform(-.8,1.05)))
            stem = c+along(way)*h*r.uniform(.006,.05+.1*wide)
            tip = stem+along(way)*h*size*r.uniform(.75,1.1)-Vector((0,0,.006*h))
            leaf_.leaf(stem,tip,r.uniform(.4,.55)*size*h,turn_+pi/2.,r.choice(tones_),h*.008)
    span_.finish()


def shrub(x,d,z,h,flower,r):
    """Many upright shoots with the flowers at their tips."""
    leaf_ = crowns['Žbunje']
    span_ = TreeSpan(x,d,z,leaf_)
    root = xyz(x,d,z)
    for i in range(46):
        t = (i+.5)/46
        a,ring_ = 2.399*i,.62*sqrt(t)
        c = root+xyz(ring_*cos(a),ring_*sin(a),.98-.62*t*t+r.uniform(-.08,.08))*h
        for j in range(6):
            b = r.uniform(0,2.*pi)
            stem = c+xyz(.07*cos(b),.07*sin(b),-.42*r.random())*h
            leaf_.leaf(stem,stem+xyz(.1*cos(b),.1*sin(b),.13)*h,.04*h,b+pi/2.,min(4,int(5*(1-.75*t)*r.uniform(.45,1.))),.012*h)
        if flower is not None and i%3!=1:
            for j in range(4):
                b = j*pi/2.+i
                leaf_.leaf(c+up*.03*h,c+xyz(.09*cos(b),.09*sin(b),.07)*h,.05*h,b+pi/2.,5+3*flower+r.randrange(3),.01*h)
    span_.finish()


def reeds(x,d,z,h,r,n=18,plumes=3):
    """A stand of reeds, a plume on every third stem."""
    leaf_ = crowns['Trska']
    span_ = TreeSpan(x,d,z,leaf_)
    root = xyz(x,d,z-.05)
    for i in range(n):
        t = r.uniform(0,2.*pi)
        foot = root+xyz(.24*cos(t)*r.random(),.24*sin(t)*r.random(),0)*h
        tip = foot+xyz(.14*cos(t)-.05,.14*sin(t),r.uniform(.68,1.))*h
        leaf_.leaf(foot,tip,.026*h,t,r.choice((0,1,1,2,2,3)),.02)
        leaf_.leaf(foot.lerp(tip,.45),foot.lerp(tip,.7)+xyz(.17*cos(t+1),.17*sin(t+1),.02)*h,.021*h,t+1+pi/2.,r.choice((1,2,2)),.02)
        if plumes and i%plumes==0:
            leaf_.leaf(tip-up*.02,tip+xyz(.05,.02,.2)*h,.034*h,t,r.choice((4,5,5)),.01)
    span_.finish()


# Groups of two or three round the clearings, single trees along the paths, poplars as an accent.
grove = (
    # between the promenade and the bastion
    ('Breza',.7,-10.4,2.2),('Breza',1.7,-9.1,2.5),('Lipa',3.9,-8.6,2.2),('Javor',6.3,-10.7,2.5),('Lipa',7.3,-12.6,2.6),
    ('Lipa',9.8,-16.6,2.8),('Breza',11.2,-18.4,3.),('Breza',12.2,-19.9,2.7),('Javor',14.,-21.,2.7),
    ('Vrba',1.5,-29.,2.7),('Breza',2.6,-30.9,2.9),('Breza',3.4,-32.,2.5),('Javor',2.9,-39.2,2.6),
    ('Breza',12.,-30.6,2.6),('Lipa',11.4,-33.4,2.5),('Platan',6.2,-46.6,3.1),
    # under the wall to the right
    ('Lipa',16.4,-23.4,2.8),('Javor',18.,-24.8,2.6),('Breza',19.4,-25.6,3.),('Lipa',23.6,-27.2,2.8),('Platan',25.8,-29.6,3.1),('Šljiva',16.6,-30.4,2.3),
    ('Lipa',28.6,-33.,3.),('Javor',28.2,-41.,3.2),('Lipa',27.,-52.,3.3),
    # round the playground and the picnic meadow
    ('Jablan',23.9,-37.2,4.6),('Jablan',24.5,-39.3,5.2),('Jablan',24.,-41.5,4.8),('Lipa',12.9,-40.6,3.),('Breza',12.1,-42.8,2.8),
    ('Javor',12.7,-50.6,3.1),('Šljiva',13.9,-52.2,2.4),('Lipa',18.2,-57.,3.2),('Breza',19.8,-58.6,3.3),('Breza',20.9,-57.2,3.),('Javor',24.2,-54.8,3.3),
    # behind the stage and beside the festival lawn
    ('Lipa',6.4,-56.6,3.1),('Javor',7.6,-55.4,2.9),('Breza',5.7,-59.2,2.9),
    ('Javor',17.9,-64.2,3.4),('Breza',19.,-65.8,3.2),('Lipa',22.3,-66.2,3.6),('Platan',23.4,-73.6,3.9),('Lipa',22.6,-81.,3.8),
    ('Vrba',14.9,-84.6,3.8),('Breza',17.1,-85.8,3.4),
    # the near corner
    ('Platan',19.6,-84.6,4.3),('Lipa',18.,-104.6,4.4),('Breza',8.9,-101.4,3.7),('Breza',10.2,-103.,3.3),('Javor',21.4,-94.,4.2),('Vrba',13.6,-110.,4.),
    ('Lipa',7.9,-114.,4.),('Platan',19.4,-114.,4.4),
)
# On the lower ward, between the two walls. The red brick shows between them.
ward = (('Lipa',27.4,-21.3,2.),('Breza',26.,-20.2,2.3),('Javor',21.8,-19.,1.9),('Breza',20.5,-18.7,2.2),('Lipa',16.6,-16.8,2.),('Breza',15.4,-15.6,2.2),
        ('Lipa',11.4,-13.7,1.9),('Breza',9.7,-12.1,2.1),('Javor',9.8,-10.2,1.8),('Breza',6.9,-7.1,1.9),('Lipa',2.7,-5.,1.7),('Lipa',1.1,-4.2,1.6))
# On the beach.
riverside = (('Jablan',-22.6,-60.6,4.9),('Jablan',-21.4,-63.4,5.3),('Jablan',-20.5,-66.4,4.8),('Vrba',-20.4,-77.4,3.9),('Vrba',-17.2,-95.2,3.9),('Platan',-19.6,-88.,4.2),
             ('Vrba',-13.9,-104.6,4.),('Jablan',-24.6,-71.,5.2),('Lipa',-24.,-82.,4.2),('Vrba',-27.6,-54.6,3.4))
shades += [(x,d,kinds[kind][1]*h) for kind,x,d,h in grove]


def plant():
    r = Random(1782)
    for kind,x,d,h in grove:
        near_tree(kind,x,d,hillside_z(x,d)-.05,h,r)
    for kind,x,d,h in ward:
        near_tree(kind,x,d,edge_z,h,r)
    for kind,x,d,h in riverside:
        near_tree(kind,x,d,sand(x,d),h,r)
    for x,d,h,flower in ((8.8,-13.9,.62,0),(9.4,-15.,.55,2),(.5,-12.2,.5,1),(13.2,-22.4,.6,1),(1.1,-31.2,.6,2),(4.4,-33.,.55,0),(15.2,-24.4,.6,3),(20.8,-26.8,.62,0),(14.8,-31.6,.55,2),
                         (11.9,-46.,.66,1),(12.2,-47.2,.55,3),(22.2,-50.6,.7,0),(21.6,-60.,.7,2),(16.6,-58.6,.62,1),(5.2,-61.4,.6,0),(5.9,-55.,.62,2),(17.2,-67.8,.75,1),(20.6,-79.6,.8,0),(12.9,-80.6,.75,2),
                         (12.8,-83.4,.8,1),(19.8,-97.6,.85,0),(8.4,-97.8,.75,3),(9.,-85.4,.62,0)):
        shrub(x,d,hillside_z(x,d)-.03,h,flower,r)
    for x,d,h,flower in ((-21.,-73.4,.7,2),(-18.8,-82.6,.8,0),(-17.8,-91.2,.85,1),(-15.6,-99.4,.8,3)):
        shrub(x,d,sand(x,d)-.03,h,flower,r)
    for _ in range(44):
        # Reeds in the bay between the beach and the quay wall.
        j = r.randrange(len(shore))
        x,d = shore[j]
        s = r.uniform(-.35,.25)
        if d<-57.:
            continue
        reeds(x+r.uniform(-.2,.2),d-s,-.03,r.uniform(.7,1.1),r)


# --- What goes on in the park ---
def on_hill(b,x,d,turn_=0.,k=1.,lift=0.):
    return Plot(b,x,d,hillside_z(x,d)+lift,turn_,k*near_scale(d))


def steps(b,a,c,wide,n,m='Krečnjak'):
    """A straight flight between two points in the axes of the camera."""
    a,c = Vector(a),Vector(c)
    run = hypot(c.x-a.x,c.y-a.y)/n
    q = Plot(b,a.x,a.y,0.,atan2(c.y-a.y,c.x-a.x))
    for i in range(n):
        top_ = a.z+(c.z-a.z)*(i+1)/n
        q.block((i+.5)*run,0,top_-.19,run,wide,.38,m)
    for s in (-1,1):
        q.tube((0,s*(wide/2.+.02),a.z+.26),(n*run,s*(wide/2.+.02),c.z+.26),.016,'Liveno gvožđe',n=4)
        for i in range(0,n+1,4):
            zz = a.z+(c.z-a.z)*i/n
            q.tube((i*run,s*(wide/2.+.02),zz-.1),(i*run,s*(wide/2.+.02),zz+.26),.012,'Liveno gvožđe',n=3)


def paviljon():
    """A white pavilion with a copper roof below the clock tower, tables round it, bulbs from post to post."""
    r = Random(1694)
    x,d = belvedere
    z = hillside_z(x,d)+.12
    b = city_parts()
    q = Plot(b,x,d,z,0.,near_scale(d)*1.06)
    n = 20
    rim = [(9.4*cos(2*pi*i/n),7.6*sin(2*pi*i/n)) for i in range(n)]
    q.strip([[(1.02*u,1.02*v,-6.) for u,v in rim],[(u,v,-.22) for u,v in rim]],'Krečnjak',True)
    q.strip([[(1.02*u,1.02*v,-.22) for u,v in rim],[(1.02*u,1.02*v,0.) for u,v in rim]],'Slonovača',True)
    q.face([(1.02*u,1.02*v,0.) for u,v in rim],'Slonovača')
    for m,tone in ((.93,'Dunja'),(.55,'Slonovača')):
        q.face([(m*u,m*v,.012+.01*(m<.6)) for u,v in rim],'Pod' if m>.6 else tone)
    # The low rail on the side of the river and the promenade.
    side = [(1.*u,1.*v) for u,v in rim[9:20]]
    rail(q,side,0.,1.,1.6,'Liveno gvožđe',(1.,.55,.15))
    turned(q,0,0,[(0,3.4),(.18,3.4),(.18,3.2),(.3,3.2)],'Slonovača',8)
    for i in range(8):
        a = (i+.5)*pi/4.
        q.vertical(2.9*cos(a),2.9*sin(a),.3,3.2,.13,'Bela farba',.11,7)
        q.block(2.9*cos(a),2.9*sin(a),3.25,.36,.36,.14,'Bela farba')
        a0,a1 = i*pi/4.+pi/8.,(i+1)*pi/4.+pi/8.
        g_ = [(2.86*cos(w),2.86*sin(w)) for w in (a0,a1)]
        if i in (4,5,6,7,0):
            q.face([(*g_[0],2.55),(*g_[1],2.55),(*g_[1],3.2),(*g_[0],3.2)],'Bela farba')
        q.tube((*g_[0],1.2),(*g_[1],1.2),.05,'Bela farba',n=4)
    turned(q,0,0,[(.3,1.7),(1.35,1.7),(1.37,1.95),(1.45,1.95)],'Drvo',8)
    turned(q,0,0,[(1.45,1.2),(2.9,1.2)],'Okno',8)
    turned(q,0,0,[(3.28,3.7),(3.4,3.75),(3.75,3.1),(4.35,1.9),(4.75,1.2),(4.85,1.32),(4.98,1.32),(5.3,.8),(5.75,.3),(6.1,.12)],'Bakar',8)
    turned(q,0,0,[(6.05,.13),(6.2,.2),(6.34,.13),(7.,.02)],'Zlato',7)
    folk(q,-1.9,-1.9,.3,-2.2,coat='fbf7ec',legs='25272c',r=r)
    for i,(u,v,k) in enumerate(((-7.,-1.4,3),(-5.2,-4.3,4),(-1.7,-5.6,3),(2.2,-5.4,4),(5.6,-3.9,3),(7.4,-.6,3),(-6.6,2.,2),(5.7,3.,3),(-3.9,4.9,2),(1.,5.4,3))):
        table(Plot(q,u,v,.02,r.uniform(0,2.)),r,k,(('Platno belo','Platno žuto'),('Platno belo','Biber'))[i%2] if i not in (2,7,9) else None)
    for u,v,t in ((-3.7,-2.6,.6),(3.7,-2.3,2.4),(-8.6,-2.4,3.4),(-8.3,-3.2,3.6),(6.3,-5.3,-1.2),(7.,-4.7,-1.)):
        folk(q,u,v,.02,t,r=r)
    posts = [(1.*rim[i][0],1.*rim[i][1]) for i in (10,12,14,16,18)]
    for u,v in posts:
        q.vertical(u,v,0,3.6,.07,'Liveno gvožđe',n=5)
        spark(q,u,v,4.,.2)
        garland(q,(u,v,3.55),(3.5*cos(atan2(v,u)),3.5*sin(atan2(v,u)),3.5),.35,8,.15)
    for (a,c),(u,v) in zip(posts,posts[1:]):
        garland(q,(a,c,3.55),(u,v,3.55),.45,8,.15)
    for i in range(20):
        u,v = rim[i]
        if i in (3,4,5,6,7):
            bloom(q,.97*u,.97*v,.4,.42,('d8262c','6a9a42','fdf3ec')[i%3])
    drawn(b,'Paviljon ispod Sata')
    b = city_parts()
    e = q.where(-9.2,.5,0.)
    a = (bank(-19.6)+1.86,-19.6,.70)
    steps(b,a,(e[0]+.05,e[1],z-.014),.62,17)
    drawn(b,'Paviljon • stepenice')
    lamp('Paviljon',xyz(*q.where(0.,-3.6,2.7)),9.,.3,'ffbf72')


def bina():
    """A small open-air stage: a band under a striped roof, coloured bulbs over the lawn, supper from three stalls."""
    r = Random(2000)
    b = city_parts()
    x,d = 8.8,-58.6
    z = hillside_z(x,d)+.02
    k = near_scale(d)*1.12
    q = Plot(b,x,d,z,radians(-7.),k)
    q.block(0,0,.45,10.4,6.4,1.1,'Drvo')
    q.block(0,0,1.03,10.7,6.7,.08,'Daske')
    q.block(0,2.95,2.9,10.4,.16,3.7,'Senka')
    q.block(-3.6,-3.5,.3,1.6,.6,.6,'Daske')
    # The back wall: a sunburst of boards round the dial of the clock.
    for i in range(9):
        a,c = pi*(i+.12)/9.,pi*(i+.88)/9.
        q.face([(-1.3*cos(a),2.84,1.3+1.1*sin(a)),(-1.3*cos(c),2.84,1.3+1.1*sin(c)),(-4.7*cos(c),2.84,1.3+3.2*sin(c)),(-4.7*cos(a),2.84,1.3+3.2*sin(a))][::-1],('Platno žuto','Platno crveno','Platno plavo')[i%3])
    for s in (-1,1):
        for v in (-3.,2.9):
            q.block(s*5.,v,2.9,.26,.26,3.8,'Aluminium')
        q.block(s*4.55,-2.75,1.9,1.05,.8,1.7,'Trup')
        for j in range(2):
            q.tube((s*4.55,-3.16,1.55+.75*j),(s*4.55,-3.2,1.55+.75*j),.3,'3b4148',n=8)
    n = 12
    for i in range(n):
        a,c = (pi*(j/n) for j in (i,i+1))
        p,e = ((-5.5*cos(w),4.75+1.7*sin(w)) for w in (a,c))
        tone = ('Platno belo','Platno crveno')[i%2]
        q.face([(p[0],-3.9,p[1]),(e[0],-3.9,e[1]),(e[0],3.2,e[1]-.35),(p[0],3.2,p[1]-.35)],tone)
        q.face([(p[0],3.2,p[1]-.4),(e[0],3.2,e[1]-.4),(e[0],-3.9,e[1]-.05),(p[0],-3.9,p[1]-.05)],tone)
        q.tube((p[0],-3.92,p[1]-.05),(e[0],-3.92,e[1]-.05),.12,'Aluminium',n=4)
        spark(q,.5*(p[0]+e[0]),-4.05,.5*(p[1]+e[1])-.1,.24,('Sijalica','Sijalica crvena','Sijalica','Sijalica zelena')[i%4])
    q.block(0,-3.6,4.72,11.,.2,.2,'Aluminium')
    for i in range(6):
        spark(q,-4.1+1.64*i,-3.6,4.55,.2,('Sijalica crvena','Sijalica','Sijalica zelena')[i%3])
    # Singer, guitar, double bass, accordion and drums.
    folk(q,0.,-1.9,1.07,-pi/2.,coat='c93f30',legs='25272c',hands=((.17,-.04,.84),(.1,.16,.55)),r=r)
    q.tube((0,-2.3,1.07),(0,-2.25,2.55),.03,'Liveno gvožđe',n=3)
    f = folk(q,-2.2,-1.5,1.07,-1.3,coat='f6efe1',legs='37476a',hands=((.2,-.1,.5),(.24,.24,.62)),r=r)
    f.block(.17,.0,.53,.09,.32,.2,'b5652c')
    f.tube((.17,.1,.56),(.2,.52,.7),.02,'Hrastovina',n=3)
    f = folk(q,2.1,-1.4,1.07,-1.8,coat='2c6096',legs='25272c',hands=((.22,-.12,.6),(.22,.12,.6)),r=r)
    f.block(.18,0,.6,.16,.34,.22,'b8323a')
    f = folk(q,-3.4,.6,1.07,-1.2,coat='3f8068',legs='473d3a',hands=((.2,-.02,.6),(.2,.12,.9)),r=r)
    rounds(f,[(.24,.05,0.,.05,.05),(.24,.05,.1,.12,.2),(.24,.05,.34,.08,.13),(.24,.05,.5,.1,.17),(.24,.05,.62,.04,.05)],'8a4a24',7)
    f.tube((.24,.05,.6),(.24,.05,1.08),.022,'Hrastovina',n=3)
    guest(q,1.2,1.2,1.75,-pi/2.,r=r,arms=True,coat='e6ae3a')
    for u,v,w in ((.55,.3,.42),(1.2,.15,.62),(1.95,.35,.42)):
        q.tube((u,v-.25,1.1+w),(u,v+.25,1.1+w),w*.8,'b8323a',n=10)
    for u in (.3,2.3):
        q.vertical(u,.6,1.07,2.35,.025,'Liveno gvožđe',n=3)
        q.vertical(u,.6,2.33,2.37,.42,'Zlato',n=8)
    # The listeners: standing near the stage, in the grass farther back.
    for i in range(34):
        v = -6.-1.35*(i//7)-r.uniform(0,.7)
        u = -5.4+1.75*(i%7)+.6*(i//7%2)+r.uniform(-.45,.45)
        if i%9==4:
            continue
        gx,gd,_ = q.where(u,v)
        f = Plot(b,gx,gd,hillside_z(gx,gd),radians(83.)-.045*u,k)
        folk(f,0,0,0,r.uniform(-.25,.25),h=r.choice((1.7,1.78,1.65,1.8,1.25)),hands=((.15,-.13,1.06),(.15,.13,1.06)) if i%6==1 else None,r=r)
    for u,v,a,m,tone,trim in ((-4.2,-14.6,.3,3,'c93f30','f6efe1'),(1.8,-15.8,1.1,4,'2c6096','86acc2'),(6.6,-13.6,.7,2,'e6ae3a','f6efe1')):
        gx,gd,_ = q.where(u,v)
        blanket(on_hill(b,gx,gd,a,1.,.012),r,m,tone,trim)
    drawn(b,'Festivalska bina')

    b = city_parts()
    for i,(sx,sd,a,tones,goods) in enumerate(((14.1,-64.4,-62.,('Platno belo','Platno crveno'),'c98a45'),(14.6,-67.8,-80.,('Platno belo','Platno žuto'),'e6ae3a'),(14.,-71.2,-98.,('Platno belo','Platno plavo'),'8a4a24'))):
        f = on_hill(b,sx,sd,radians(a),1.1)
        f.block(0,0,.5,3.2,2.2,1.1,'Drvo')
        f.block(0,-1.15,1.08,3.4,.5,.08,'Daske')
        f.block(0,1.06,1.8,3.2,.08,1.6,'Okno')
        for u in (-1.5,1.5):
            for v in (-1.,1.):
                f.block(u,v,1.6,.1,.1,2.2,'Hrastovina')
        for j in range(8):
            u0,u1 = -1.8+.45*j,-1.35+.45*j
            m = tones[j%2]
            f.face([(u0,-1.75,2.35),(u1,-1.75,2.35),(u1,0,3.05),(u0,0,3.05)],m)
            f.face([(u0,0,3.05),(u1,0,3.05),(u1,1.3,2.55),(u0,1.3,2.55)],m)
            f.face([(u0,-1.75,2.05),(u1,-1.75,2.05),(u1,-1.75,2.35),(u0,-1.75,2.35)],m)
        folk(f,.3,.3,0.05,-pi/2.,coat='fbf7ec',hat='f4efe6',r=r)
        for j in range(5):
            f.block(-1.2+.6*j,-1.1,1.2,.36,.3,.18,goods if j%2 else 'e9b04a')
        spark(f,0,-.6,2.6,.22)
        for j in range(2+i%2):
            folk(f,-.9+.8*j,-2.5-.35*j,0,pi/2.+r.uniform(-.4,.4),r=r)
    # Poles with coloured bulbs over the lawn.
    poles = [(6.1,-61.6),(5.9,-68.2),(7.,-74.4),(12.6,-74.8),(14.9,-69.6),(15.,-62.4)]
    tops = []
    for u,v in poles:
        w = hillside_z(u,v)
        b.vertical(u,v,w-.05,w+1.32,.022,'Drvo',n=5)
        tops.append((u,v,w+1.3))
    crest = q.where(0,-3.9,6.35)
    mast = (10.2,-67.4,hillside_z(10.2,-67.4))
    b.vertical(mast[0],mast[1],mast[2]-.05,mast[2]+1.75,.03,'Drvo',n=6)
    crown_ = (mast[0],mast[1],mast[2]+1.72)
    bulbs = ('Sijalica','Sijalica','Sijalica crvena','Sijalica','Sijalica zelena')
    f = Plot(b,0,0,0,0,.25)
    grown = lambda p: tuple(w/.25 for w in p)
    for e in tops+[crest]:
        garland(f,grown(crown_),grown(e),.9,13,.17,bulbs)
    for a,c in zip(tops,tops[1:]):
        garland(f,grown(a),grown(c),.8,12,.17,bulbs)
    drawn(b,'Festival • tezge i sijalice')
    lamp('Bina',xyz(*q.where(0.,-2.6,4.3)),15.,.35,'ffb66a')
    lamp('Bina • livada',xyz(*q.where(0.,-9.,4.6)),10.,.4,'ff9a5c')


def igraliste():
    """The playground on the slope: a tower with a slide, swings, a sandpit, parents on the benches."""
    r = Random(1748)
    b = city_parts()
    x,d = 17.2,-43.6
    q = on_hill(b,x,d,radians(-14.),1.15)
    n = 16
    q.strip([[(4.6*cos(2*pi*i/n),3.8*sin(2*pi*i/n),-1.4) for i in range(n)],[(4.6*cos(2*pi*i/n),3.8*sin(2*pi*i/n),.14) for i in range(n)]],'Drvo',True)
    q.face([(4.5*cos(2*pi*i/n),3.7*sin(2*pi*i/n),.16) for i in range(n)],'Rečni pesak')
    # The tower wears the copper cap of the clock.
    for u in (-.75,.75):
        for v in (-.75,.75):
            q.block(-2.+u,.8+v,1.7,.14,.14,3.2,'Daske')
    q.block(-2.,.8,1.55,1.7,1.7,.1,'Daske')
    q.strip([[(-2.+e*s*c,.8+e*s*t,z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for e,c,z in ((1.15,1.,3.2),(.62,1.,3.7),(.5,1.,4.15),(.05,1.,4.6))],'Bakar',True)
    for v in (-.75,.75):
        q.block(-2.,.8+v,2.,1.5,.07,.7,'Platno crveno')
    q.strip([[(-1.15,.35,1.6),(-1.15,1.25,1.6)],[(1.3,.35,.55),(1.3,1.25,.55)],[(2.2,.35,.4),(2.2,1.25,.4)]][::-1],'Platno žuto')
    for v in (.35,1.25):
        q.strip([[(-1.15,v,1.6),(-1.15,v,1.95)],[(1.3,v,.55),(1.3,v,.85)],[(2.2,v,.4),(2.2,v,.62)]],'e08a2c')
        q.strip([[(-1.15,v,1.95),(-1.15,v,1.6)],[(1.3,v,.85),(1.3,v,.55)],[(2.2,v,.62),(2.2,v,.4)]],'e08a2c')
    for i in range(5):
        q.tube((-2.95-.12*(4-i),.45,.3+.3*i),(-2.95-.12*(4-i),1.15,.3+.3*i),.04,'Daske',n=3)
    for u in (.2,3.6):
        for v in (-2.6,-.9):
            q.tube((u,v,.1),(u,-1.75,2.6),.07,'2f74a8',n=4)
    q.tube((.2,-1.75,2.6),(3.6,-1.75,2.6),.07,'2f74a8',n=4)
    for i,u in enumerate((1.1,2.5)):
        for s in (-.24,.24):
            q.tube((u+s,-1.75,2.56),(u+s,-1.75,.72),.018,'Liveno gvožđe',n=3)
        q.block(u,-1.75,.7,.56,.26,.06,'e2662c')
        if i==0:
            folk(q,u,-1.75,.72,-pi/2.,'sit',1.2,r=r)
    for u,v,z,t,pose,h in ((-2.,.7,1.6,-1.2,'stand',1.15),(1.9,.8,.5,0.,'ground',1.1),(-.5,-2.2,.16,.6,'stand',1.2),(-.1,-2.8,.16,2.2,'ground',1.1),(-1.2,-2.7,.16,.4,'ground',1.),(3.2,.2,.16,3.,'stand',1.2)):
        folk(q,u,v,z,t,pose,h,r=r)
    for v0,m in ((-2.4,'d8262c'),(-2.9,'2c6096')):
        q.tube((-.7,v0,.16),(-.7,v0,.4),.11,m,.15,6)
    drawn(b,'Igralište')
    b = city_parts()
    for u,v,a,m in ((13.9,-41.4,-20.,2),(14.3,-45.6,8.,1),(20.9,-42.4,205.,2),(20.6,-46.4,170.,1)):
        f = on_hill(b,u,v,radians(a))
        seat(f,0,0,0,0.)
        for j in range(m):
            folk(f,.05,-.45+.85*j,.48,r.uniform(-.2,.2),'sit',r=r)
    for u,v,a,m,tone,trim in ((16.4,-51.,.5,4,'c93f30','f6efe1'),(20.3,-50.4,1.3,3,'3f8068','cfe0b8'),(18.4,-53.6,.1,3,'2c6096','86acc2'),(21.9,-46.6,.8,2,'e6ae3a','f6efe1')):
        blanket(on_hill(b,u,v,a,1.,.012),r,m,tone,trim)
    for u,v,t in ((18.9,-49.2,.4),(17.6,-48.7,3.3)):
        folk(on_hill(b,u,v,t),0,0,0,0.,h=1.25,hands=((.26,-.1,.7),(.26,.1,.7)),r=r)
    bloom(on_hill(b,18.3,-49.,0),0,0,.2,.24,'e2662c')
    dog(on_hill(b,19.8,-52.2,2.2),0,0,0,0.,'c9a06a')
    for i in range(3):
        bicycle(on_hill(b,15.4+.42*i,-54.2-.1*i,1.3),0,0,0,0.,('c93f30','2c6096','e6ae3a')[i])
    drawn(b,'Izletnici')


def rose_garden():
    """Rose beds in a ring, a small basin in the middle, benches between them."""
    r = Random(1845)
    b = city_parts()
    x,d = 12.4,-90.6
    z = hillside_z(x,d)
    q = Plot(b,x,d,z,.2,near_scale(d))
    turned(q,0,0,[(-.6,2.5),(.42,2.5),(.5,2.6),(.62,2.6),(.63,2.2),(.42,2.18)],'Slonovača',14)
    q.face([(2.17*cos(i*pi/7.),2.17*sin(i*pi/7.),.5) for i in range(14)],'Dunav')
    turned(q,0,0,[(.4,.3),(.95,.2),(1.2,.3),(1.3,.95),(1.42,1.),(1.44,.86)],'Slonovača',10)
    turned(q,0,0,[(1.4,.13),(1.75,.1),(1.9,.2),(2.1,.03)],'Slonovača',8)
    tones = (('d8262c','e8436a','6a9a42'),('f4a3b5','fdf3ec','7ba548'),('f1c93b','fdf3ec','6a9a42'),('e8436a','f4a3b5','7ba548'))
    for i in range(4):
        a0 = i*pi/2.+.32
        arc = [a0+j*(pi/2.-.64)/8. for j in range(9)]
        q.strip([[(w*cos(a),w*sin(a),h) for a in arc] for w,h in ((7.3,-.4),(7.3,.24),(4.6,.24),(4.6,-.4))],'Zelen')
        for e in (0,-1):
            q.face([(w*cos(arc[e]),w*sin(arc[e]),h) for w,h in ((7.3,-.4),(7.3,.24),(4.6,.24),(4.6,-.4))][::1 if e else -1],'Zelen')
        for j in range(64):
            a,w = r.uniform(arc[0]+.03,arc[-1]-.03),r.uniform(4.8,7.1)
            bloom(q,w*cos(a),w*sin(a),.24+r.uniform(.12,.42),r.uniform(.2,.34),r.choice(tones[i]))
        t = (i+.5)*pi/2.
        f = Plot(q,8.6*cos(t),8.6*sin(t),0.,t+pi)
        seat(f,0,0,0,0.)
        for s in ((-.45,.4),(),(-.4,.45),(.0,))[i]:
            folk(f,.05,s,.48,r.uniform(-.2,.2),'sit',r=r)
    for u,v,t,h in ((-3.3,-1.,.3,1.72),(-3.5,-.3,.1,1.2),(3.4,2.4,3.6,1.75),(.6,-9.6,1.7,1.7),(1.3,-9.8,1.6,1.78),(-9.8,3.,.1,1.7)):
        folk(q,u,v,0,t,h=h,r=r)
    drawn(b,'Ružičnjak')


def on_the_paths():
    """Along the promenade and the park paths: walkers, riders, benches, an ice-cream cart, anglers at the wall."""
    r = Random(1921)
    b = city_parts()
    def quay(y,u): return bank(y)+u,y,.69 if u>.6 else .645
    way = lambda y: atan2(2.,bank(y+1.)-bank(y-1.))
    for y,u,up_,n in ((-14.6,.35,1,2),(-19.8,.3,-1,2),(-24.6,1.6,1,1),(-29.6,.4,1,3),(-33.7,.25,-1,2),(-37.4,1.62,-1,2),(-41.8,.3,1,2),(-52.6,.3,-1,2),(-56.4,1.62,1,2),(-60.2,.35,1,1),
                      (-64.6,.3,-1,3),(-71.8,.35,1,2),(-76.6,1.62,-1,2),(-81.4,.3,-1,2),(-84.9,1.64,1,1),(-88.4,.35,1,3),(-93.2,.3,-1,2),(-96.6,1.62,1,2),(-100.4,.35,1,2)):
        for i in range(n):
            x,d,z = quay(y-.05*i,u+.17*i-.08*(n-1))
            folk(Plot(b,x,d,z,way(y)+(0. if up_>0 else pi),near_scale(d)),0,0,0,r.uniform(-.1,.1),h=1.75 if i<2 else 1.2,r=r)
    for y,u,up_,tone,coat in ((-22.4,1.1,1,'c93f30','2c6096'),(-35.2,.95,-1,'2c6096','f6efe1'),(-48.8,1.1,1,'3f8068','df7139'),(-68.2,.95,-1,'e6ae3a','c93f30'),(-69.3,1.1,-1,'2c6096','86acc2'),(-86.6,1.1,1,'c93f30','fbf7ec'),(-98.6,.95,-1,'3f8068','2c6096')):
        x,d,z = quay(y,u)
        bicycle(Plot(b,x,d,z+.01,way(y)+(0. if up_>0 else pi),near_scale(d)),0,0,0,0.,tone,coat)
    for y,s in ((-27.2,(-.4,.45)),(-39.4,(.1,)),(-54.4,(-.45,.4)),(-62.4,(.0,)),(-74.2,(-.4,.45)),(-79.2,()),(-90.8,(-.45,.4)),(-95.,(.1,))):
        x,d,z = quay(y,1.58)
        f = Plot(b,x,d,z,way(y)+pi/2.,near_scale(d))
        seat(f,0,0,0,0.)
        for e in s:
            folk(f,.05,e,.48,r.uniform(-.2,.2),'sit',r=r)
    # Anglers with their feet over the water.
    for y in (-31.6,-82.8,-84.2):
        x,d,z = quay(y,-.24)
        f = Plot(b,x,d,.71,way(y)+pi/2.,near_scale(d))
        folk(f,0,0,0,0.,'sit',coat='7a7a4e',hat='e3c583',hands=((.3,-.03,.6),(.28,.1,.6)),r=r)
        tip = Vector((4.6,.6,2.3))
        f.tube((.4,0,.5),tip,.03,'Hrastovina',.012,3)
        f.tube(tip,tip+Vector((1.1,.1,-5.)),.006,'9fb4c2',n=3)
        f.tube((-.3,.7,0),(-.3,.7,.36),.16,'2c6096',.2,6)
    # The ice-cream cart.
    x,d,z = quay(-66.6,1.5)
    f = Plot(b,x,d,z,way(-66.6)+pi/2.,near_scale(d)*1.1)
    f.block(0,0,.75,1.1,1.9,.8,'Bela farba')
    f.block(.56,0,.7,.02,1.7,.5,'Platno crveno')
    for v in (-.7,.7):
        f.tube((-.3,v-.06,.36),(-.3,v+.06,.36),.36,'Guma',n=9)
    shade_of(f,-.1,0,1.1,1.5,1.7,('Platno belo','Platno crveno'))
    folk(f,-1.,0,0,0.,coat='fbf7ec',hat='f4efe6',r=r)
    for u,v,t,h in ((1.4,-.3,pi,1.25),(1.5,.35,pi+.2,1.7),(2.1,-.1,pi,1.72)):
        folk(f,u,v,0,t,h=h,r=r)
    # The winding path and the avenue behind the wall.
    for y,line,up_,n in ((-27.,path,1,2),(-34.4,path,-1,2),(-43.6,path,1,2),(-52.,path,-1,3),(-57.4,path,1,1),(-62.8,path,-1,2),(-70.6,path,1,2),(-76.4,path,-1,2),(-81.,path,1,2),(-87.6,path,-1,2),(-94.6,path,1,3),(-101.,path,-1,2),
                          (-29.6,fork,1,2),(-36.,fork,-1,1),(-46.4,fork,1,2)):
        a = atan2(1.,bank(y+.5)+line(y+.5)-bank(y-.5)-line(y-.5))
        x = bank(y)+line(y)
        for i in range(n):
            s = .15*i-.07*(n-1)
            u,v = x-sin(a)*s,y+cos(a)*s
            folk(Plot(b,u,v,hillside_z(u,v)+.05,a+(0. if up_>0 else pi),near_scale(v)),0,0,0,r.uniform(-.1,.1),h=1.75 if i<2 else 1.2,r=r)
    for y,up_,tone,coat in ((-39.6,1,'c93f30','f6efe1'),(-65.6,-1,'2c6096','c93f30'),(-90.6,1,'e6ae3a','2c6096')):
        a = atan2(1.,bank(y+.5)+path(y+.5)-bank(y-.5)-path(y-.5))
        x = bank(y)+path(y)
        bicycle(Plot(b,x,y,hillside_z(x,y)+.055,a+(0. if up_>0 else pi),near_scale(y)),0,0,0,0.,tone,coat)
    for name,t,up_,n in (('Service lane',.55,1,2),('Compacted gravel',.3,1,2),('Compacted gravel',.62,-1,3),('Worn stone',.28,1,2),('Worn stone',.6,-1,1),('Gravel',.5,1,1)):
        line = walks[name]
        i = min(len(line)-2,int(t*len(line)))
        (x,y),way_ = line[i],line[i+1]-line[i]
        a = atan2(way_[1],way_[0])
        for j in range(n):
            s = .17*j-.08*(n-1)
            u,v = x-sin(a)*s,y+cos(a)*s
            folk(Plot(b,u,v,hillside_z(u,v)+.05,a+(0. if up_>0 else pi),near_scale(v)),0,0,0,r.uniform(-.1,.1),h=1.75 if j<2 else 1.2,r=r)
    x,y = walks['Worn stone'][-12]
    way_ = walks['Worn stone'][-11]-walks['Worn stone'][-12]
    bicycle(Plot(b,x,y,hillside_z(x,y)+.055,atan2(way_[1],way_[0]),near_scale(y)),0,0,0,0.,'3f8068','f6efe1')
    # In the grass above the river and on the green to the right.
    for u,v,a,m,tone,trim in ((2.6,-25.6,.6,3,'e6ae3a','f6efe1'),(8.4,-22.,1.2,2,'c93f30','f6efe1'),(17.2,-72.6,.3,4,'2c6096','86acc2'),(20.9,-75.4,1.,3,'dd8f9c','f6efe1'),(16.6,-78.4,.6,2,'3f8068','cfe0b8'),(18.9,-90.2,.2,3,'c93f30','f6efe1'),(9.7,-95.4,.9,3,'2c6096','f6efe1'),(21.4,-32.6,.8,3,'c93f30','f6efe1'),(24.6,-46.4,.2,2,'2c6096','f6efe1'),(20.6,-90.8,1.2,2,'3f8068','cfe0b8'),(7.5,-39.6,.4,2,'dd8f9c','f6efe1')):
        blanket(on_hill(b,u,v,a,1.,.012),r,m,tone,trim)
    for u,v,t,h in ((18.,-73.8,.9,1.2),(18.9,-74.4,2.7,1.15),(20.3,-70.,.4,1.75)):
        folk(on_hill(b,u,v,t),0,0,0,0.,h=h,hands=((.26,-.1,.7),(.26,.1,.7)),r=r)
    for u,v,t in ((18.6,-73.2,.6),(9.3,-69.7,2.)):
        dog(on_hill(b,u,v,t),0,0,0,0.,('8a5a35','c9a06a')[u<10.])
    drawn(b,'Šetači')


# --- The town beach ---
def on_sand(b,x,d,turn_=0.,k=1.,lift=0.):
    return Plot(b,x,d,sand(x,d)+lift,turn_,k*near_scale(d))


def waterside(s,d):
    """The place s inland of the water's edge at depth d."""
    i = int(np.abs(shore[:,1]-d).argmin())
    a,c = shore[max(0,i-1)],shore[min(len(shore)-1,i+1)]
    w = (c-a)/hypot(*(c-a))
    return float(shore[i][0]+w[1]*s),float(shore[i][1]-w[0]*s)


def lounger(q,x,d,turn_,tone):
    f = Plot(q,x,d,0.,turn_)
    f.block(.25,0,.3,1.35,.62,.07,'Bela farba')
    f.add([(-.42,-.31,.32),(-.42,.31,.32),(-1.,.31,.72),(-1.,-.31,.72)],[(0,1,2,3),(3,2,1,0)],'Bela farba')
    f.block(.25,0,.36,1.3,.5,.05,tone)
    for u in (-.3,.8):
        for v in (-.27,.27):
            f.block(u,v,.13,.05,.05,.27,'Bela farba')
    return f


def beach_life():
    r = Random(1911)
    b = city_parts()
    towels = ('Platno crveno','Platno plavo','Platno žuto','3f8068','dd8f9c','86acc2')
    # Parasols in loose rows, each with its loungers or towels.
    for i,(s,d,tones) in enumerate(((1.7,-59.2,0),(1.5,-62.6,1),(3.4,-61.2,2),(2.,-66.8,0),(3.9,-65.4,3),(1.7,-73.4,2),(3.3,-71.2,1),(1.6,-77.2,3),(1.9,-81.2,0),(3.5,-83.4,2),(1.5,-85.2,1),
                                    (3.2,-87.8,0),(1.7,-91.8,3),(3.3,-94.6,1),(1.5,-97.4,2),(4.9,-90.8,3))):
        x,d = waterside(s,d)
        q = on_sand(b,x,d,.35+r.uniform(-.3,.3))
        shade_of(q,0,0,-.05,1.45,2.35,(('Platno belo','Platno crveno'),('Platno belo','Platno plavo'),('Platno žuto','Platno belo'),('Slama','Slama'))[tones],pole='Bela farba' if tones<3 else 'Hrastovina')
        for s_ in (-1,1):
            tone = r.choice(towels)
            if i%2:
                f = lounger(q,.35,s_*.85,r.uniform(-.1,.1),tone)
                if r.random()<.75:
                    bather(f,-.32,0,.4,0.,'ground',r=r)
            elif r.random()<.7:
                sunbather(q,.5,s_*1.05,.0,r.uniform(-.2,.2),tone,r)
            else:
                f = Plot(q,.5,s_*1.05)
                f.block(0,0,.03,1.9,.95,.05,tone)
                bather(f,-.2,0,.06,r.uniform(-.4,.4),'ground',r=r)
    for i in range(26):
        s,d = r.uniform(.75,1.35) if i%2 else r.uniform(2.4,4.6),-58.5-1.62*i+r.uniform(-.4,.4)
        x,d = waterside(s,d)
        if hypot((x+16.7)/1.7,(d+77.6)/2.9)<1.:
            continue
        q = on_sand(b,x,d,r.uniform(-.5,.9))
        if i%3==0:
            sunbather(q,0,0,0,0.,r.choice(towels),r)
        elif i%3==1:
            q.block(0,0,.03,1.9,1.3,.05,r.choice(towels))
            for v in (-.35,.35):
                bather(q,-.2,v,.06,r.uniform(-.3,.3),'ground',r=r)
        else:
            bather(q,0,0,0,0.,r=r)
    # Children with a bucket at a castle of wet sand.
    x,d = waterside(.62,-69.4)
    q = on_sand(b,x,d,.4,1.1)
    for u,v,h,w in ((0,0,.5,.42),(.5,.1,.36,.3),(-.4,.25,.34,.28),(.1,.5,.3,.26)):
        q.vertical(u,v,-.05,h,w,'b99a68',.6*w,7)
    for u,v,t in ((-.9,-.3,.4),(.9,.6,3.5),(.2,1.1,-1.6)):
        bather(q,u,v,.02,t,'ground',1.15,r=r)
    q.tube((-.6,-.8,0),(-.6,-.8,.26),.1,'c93f30',.15,6)
    # Volleyball: somebody is about to serve.
    x,d = -16.7,-77.6
    q = on_sand(b,x,d,radians(-68.),1.05)
    for v in (-4.8,4.8):
        q.vertical(0,v,-.1,2.55,.06,'2f74a8',n=5)
    for z in (1.5,1.98,2.45):
        q.tube((0,-4.8,z),(0,4.8,z),.028 if z<2.4 else .045,'Bela farba',n=3)
    for i in range(17):
        q.tube((0,-4.4+.55*i,1.5),(0,-4.4+.55*i,2.45),.014,'Bela farba',n=3)
    for u,v,t,h in ((7.6,1.6,pi,((.3,-.1,.8),(.05,.16,1.05))),(3.4,-2.2,pi,((.25,-.12,.62),(.25,.12,.62))),(3.,2.,pi,((.2,-.12,1.1),(.2,.12,1.1))),(-3.2,-1.8,0.,((.25,-.12,.62),(.25,.12,.62))),(-3.6,2.2,0.,((.25,-.12,.6),(.25,.12,.6))),(-6.4,.2,0.,((.24,-.12,.66),(.24,.12,.66)))):
        bather(q,u,v,.02,t+r.uniform(-.15,.15),h=1.82,hands=h,r=r,shirt=('c93f30' if u>0 else 'f6efe1'),suit=('25272c' if u>0 else '2c6096'))
    bloom(q,7.05,1.5,1.62,.17,'fbf7ec')
    for u,v,t in ((-1.6,-6.2,1.5),(1.2,-6.4,1.7),(2.,-6.1,1.4)):
        bather(q,u,v,.02,t,'ground',r=r)
    # The watch of the river rescue on its white tower.
    x,d = waterside(1.25,-70.6)
    q = on_sand(b,x,d,.45)
    for u in (-.55,.55):
        for v in (-.55,.55):
            q.tube((1.35*u,1.35*v,-.1),(u,v,2.1),.06,'Bela farba',n=4)
    q.block(0,0,2.1,1.5,1.5,.1,'Bela farba')
    q.block(-.5,0,2.75,.08,1.2,.5,'e2662c')
    bather(q,-.2,0,2.55,0.,'sit',hands=((.25,-.05,.6),(.25,.05,.6)),r=r)
    q.block(-.2,0,2.4,.5,.6,.1,'Bela farba')
    shade_of(q,-.45,0,2.1,1.1,2.1,('Platno crveno','Platno žuto'),pole='Bela farba')
    q.tube((.62,.62,1.3),(.75,.62,1.3),.3,'e2662c',n=8)
    drawn(b,'Štrand • kupači')

    b = city_parts()
    # The row of small changing cabins, no two neighbours of one colour.
    for i in range(9):
        t = i/8.
        x,d = -20.7+1.5*t,-68.6-6.6*t
        q = on_sand(b,x,d,radians(-79.),1.1)
        m = ('3f8068','f2c14b','c8553d','f7f1e3','3d6f9e','dd8f9c')[i%6]
        q.block(0,.9,1.05,1.75,1.8,2.2,m)
        q.block(0,-.02,1.,.8,.06,1.75,'f7f1e3' if m!='f7f1e3' else '3d6f9e')
        for j in (-1,1):
            q.strip([[(j*1.02,-.25,2.08),(j*1.02,2.,2.08)],[(0,-.25,2.78),(0,2.,2.78)]][::j],'Bela farba')
        q.face([(-.875,-.01,2.15),(.875,-.01,2.15),(0,-.01,2.74)],m)
    # The beach bar: a straw roof, tables in the sand, bulbs on masts.
    x,d = -17.5,-85.6
    q = on_sand(b,x,d,radians(58.),1.08)
    q.block(0,0,.55,5.6,3.6,1.2,'Platno plavo')
    q.block(0,0,1.18,5.9,3.9,.08,'Daske')
    q.block(-.2,.3,1.85,4.2,2.2,1.3,'Okno')
    for u in (-2.7,2.7):
        for v in (-1.7,1.7):
            q.vertical(u,v,0,2.75,.08,'Hrastovina',n=5)
    q.strip([[(u*w,v*w*.8,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for w,z in ((3.7,2.45),(3.75,2.65),(2.,3.75),(.5,4.35))],'Slama',True)
    q.face([(u*3.7,v*3.7*.8,2.45) for u,v in ((-1,-1),(-1,1),(1,1),(1,-1))],'Hrastovina')
    for u in (-2.,-.6,1.):
        folk(q,u,-2.6,0,pi/2.+r.uniform(-.4,.4),r=r)
    folk(q,.3,-1.2,.05,-pi/2.,coat='fbf7ec',r=r)
    seats = ((-5.2,-3.6,3),(-1.9,-5.6,4),(1.6,-5.,3),(4.9,-3.4,4),(5.6,.4,2),(-5.9,.2,3))
    for i,(u,v,k) in enumerate(seats):
        gx,gd,_ = q.where(u,v)
        table(on_sand(b,gx,gd,r.uniform(0,2.)),r,k,('Slama','Slama') if i%2==0 else None)
    masts = [(-7.,-5.2),(-1.,-7.6),(6.6,-5.4)]
    f = Plot(b,0,0,0,0,.25)
    tops = []
    for u,v in masts:
        gx,gd,_ = q.where(u,v)
        w = sand(gx,gd)
        b.vertical(gx,gd,w-.05,w+1.02,.02,'Hrastovina',n=5)
        tops.append((gx,gd,w+1.))
    crest = q.where(0,0,4.3)
    grown = lambda p: tuple(w/.25 for w in p)
    for a in tops:
        garland(f,grown(a),grown(crest),.6,10,.17)
    for a,c in zip(tops,tops[1:]):
        garland(f,grown(a),grown(c),.6,10,.17)
    drawn(b,'Štrand • kabine i bar')
    lamp('Štrand • bar',xyz(*q.where(0.,-3.4,2.9)),9.,.3,'ffbf72')

    # Rowing boats and pedal boats on the sand, a raft for the swimmers, floats that mark the bay.
    b = city_parts()
    for s,d,a,tone in ((.75,-64.2,8.,'3f8068'),(.9,-65.5,18.,'c93f30'),(.7,-60.6,-6.,'2c6096')):
        x,d = waterside(s,d)
        rowing_boat(on_sand(b,x,d,radians(a),1.05,.03),tone)
    for s,d,a,tone in ((.5,-88.6,24.,'e6ae3a'),(.6,-89.6,30.,'c93f30'),(.55,-90.6,22.,'2c6096')):
        x,d = waterside(s,d)
        pedal_boat(on_sand(b,x,d,radians(a),1.,.04),tone,r,0)
    pedal_boat(afloat(b,-5.6,-89.4,radians(38.),1.05),'3f8068',r)
    x,d = waterside(-2.5,-71.4)
    q = afloat(b,x,d,.5,1.1)
    q.block(0,0,.12,4.2,3.,.42,'Splav')
    q.block(0,0,.36,4.4,3.2,.08,'Daske')
    for u,v,t in ((2.05,-.7,0.),(2.05,.3,.1),(-.6,1.45,pi/2.)):
        bather(q,u,v,.4,t,'sit',r=r)
    bather(q,-.9,-.5,.4,.6,r=r)
    sunbather(q,-.6,.35,.4,.2,'Platno žuto',r)
    line = [waterside(-3.7-.35*sin(.4*i),-58.-1.05*i) for i in range(34)]
    for i,(u,v) in enumerate(line):
        k = near_scale(v)
        Plot(b,u,v,0,0,k).add(*ball_(.3),('e2662c','Bela farba')[i%3==2])
    for i in range(17):
        s,d = -r.uniform(.7,3.),-59.5-1.95*i+r.uniform(-.5,.5)
        x,d = waterside(s,d)
        t = r.uniform(0,6.28)
        if s>-1.15:
            # Knee-deep.
            bather(Plot(b,x,d,-.17,t,near_scale(d)),0,0,0,0.,r=r)
        else:
            swimmer(b,x,d,t,near_scale(d)*1.1,('e6ae3a','c93f30','2c6096',None)[i%4],r)
    drawn(b,'Štrand • čamci i plivači')


def ball_(k):
    """An octahedron that floats half in the water."""
    return [(0,0,1.1*k),(0,0,-k),(k,0,0),(0,k,0),(-k,0,0),(0,-k,0)],[(0,2+i,2+(i+1)%4) for i in range(4)]+[(1,2+(i+1)%4,2+i) for i in range(4)]


group('22  •  Park ispod tvrđave')
beach()
walk('Compacted gravel',((14.,-31.6),(16.2,-34.6),(19.4,-36.6),(23.4,-36.),(28.,-37.2),(34.,-40.4)),.72,.054)
walk('Gravel',((bank(-45.2)+1.6,-45.2),(2.9,-45.3),(4.1,-45.6)),.6)
walk('Worked earth',((bank(-77.4)+1.6,-77.4),(7.4,-78.2),(8.7,-78.8)),.6)
walk('Worn stone',((15.9,-64.2),(18.,-69.2),(20.4,-72.6),(23.4,-77.8),(29.,-80.)),.62)
walk('Service lane',(*((bank(y)+path(y),y) for y in (-25.1,-24.55)),(7.2,-23.4),(6.6,-22.),(6.1,-20.9)),.74)
meadow(hillside,shades)
plant()
paviljon()
bina()
igraliste()
rose_garden()
on_the_paths()
group('23  •  Štrand i Dunav')
beach_life()
on_the_river()
drawn(wood,'Park • stabla')
for kind,batch in crowns.items():
    batch.flush('Crown clusters • '+kind)['breeze'] = .34
