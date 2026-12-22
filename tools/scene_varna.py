"""Varna • Успение Богородично and the Black Sea.

Looking across the south porch towards the port. One source metre is
roughly .342 here. Four onion cupolas and a hemispherical central dome
sit on the crossing, with the higher belfry over the west door.
"""
from math import cos, sin, atan2, radians, pi, tau, sqrt, exp, hypot
from random import Random

from city_districts import District, ridge
from city_plots import fit_plot
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import aim_camera, color, material
from country_homes import haze

distance,pitch,focus=263.472,11.836,7.276
aim_camera(xyz(0,-distance*cos(radians(pitch)),focus+distance*sin(radians(pitch))),
           pitch,385)
sc['orbit_target']=tuple(xyz(0,0,focus))
rng=Random(1886)
pick,rnd,roll=rng.choice,rng.uniform,rng.random
angle=-1.047
origin=(.293,1.771)
floor=.533
nave=1.113
tower=-6.313


def plane(x,d,a,u,v):
    return x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a)


def church(u,v):
    return plane(*origin,angle,u,v)


def place(p,label,u,v,z=0,theta=0):
    return p.draw(label,*church(u,v),z,angle+theta)


group('11  •  Варненски камък')
for name,hi,lo,rough,metal,power in [
        ('Варовик','dfbd91','ae7953',.869,.016,.003),
        ('Охра','e1a766','b5612d',.881,.008,.007),
        ('Пясък','f2cc91','bd8c61',.871,.011,.006),
        ('Крем','ffe4ba','deb690',.911,.022,.014),
        ('Мрамор','fff0d6','eadcc3',.798,.067,.027),
        ('Сянка','916345','725032',.911,.051,.006),
        ('Портик','a49083','6d5549',.897,.008,.0),
        ('Шисти','6f6461','3f3c41',.711,.051,.0),
        ('Покрив','8d7d76','503931',.471,.317,.001),
        ('Ламарина','aca298','72563b',.409,.288,.005),
        ('Кехлибар','ffc75d','af4a0c',.354,.589,.092),
        ('Злато','ffe16a','d77d06',.246,.731,.079),
        ('Лист','ffef97','eba322',.296,.701,.091),
        ('Ребро','f4ae34','83300f',.394,.389,.037),
        ('Мед','956737','593921',.474,.428,.011),
        ('Желязо','413639','171d21',.454,.316,.001),
        ('Дъб','995430','462018',.677,.081,.012),
        ('Стъкло','324963','0d1624',.174,.324,.011),
        ('Аква','42697e','274859',.273,.293,.013),
        ('Топло','e18742','742414',.258,.246,.329),
        ('Светло','ffcc6c','ce681f',.28,.217,1.092),
        ('Синьо','4f8099','163558',.317,.325,.127),
        ('Червено','b4362d','7c141a',.362,.236,.065),
        ('Ореол','fff4ba','ffc356',.24,.297,2.366),
        ('Бяла','fff7e2','e0d8d5',.869,.067,.041),
        ('Гранит','c8a999','917972',.896,.024,.0),
        ('Плочка','e7cdb8','b19a86',.881,.018,.004),
        ('Асфалт','685e5d','3c343b',.831,.026,.001),
        ('Керемиди','d35226','8c201f',.681,.021,.004),
        ('Тухла','a1331f','701d12',.737,.036,.002),
        ('Роза','e2906d','b25941',.843,.033,.016),
        ('Лимон','f9cc75','cb7d43',.878,.012,.014),
        ('Мента','a4c7b8','659782',.861,.03,.017)]:
    finish=surface(name,hi,rough,metal,(lo,(6.31,5.12,4.47),.023),power)
    if name in ('Кехлибар','Злато','Лист'):
        finish['bake_density']=2.45
stone,ochre,sand,ivory,alabaster,shade='Варовик','Охра','Пясък','Крем','Мрамор','Сянка'
plinth,slate,metal,tin='Портик','Шисти','Покрив','Ламарина'
amber,gold,leaf,seam,copper='Кехлибар','Злато','Лист','Ребро','Мед'
iron,door,glass,teal,warm,glow,blue,red,bulb='Желязо','Дъб','Стъкло','Аква','Топло','Светло','Синьо','Червено','Ореол'
white,granite,paving,road,tile,brick,rose,lemon,mint='Бяла','Гранит','Плочка','Асфалт','Керемиди','Тухла','Роза','Лимон','Мента'
surface('Листа','97aa47',.871,texture=('3b6426',(.687,.644,.697),.058))
lawn='Листа'
walls=[ivory,lemon,mint,sand,rose,white,plinth,'ochre','sandstone','rose',lemon]
roofs=[tile,brick,tile,brick,metal,'terracotta']


def column(p,x,y,z,h,r,body=ivory):
    lathe(p,x,y,[(z,r*1.523),(z+.076,r*1.523),(z+.132,r),
                 (z+h-.171,r*.926),(z+h-.128,r*1.209),(z+h-.071,r*1.209),
                 (z+h-.041,r*1.531),(z+h,r*1.531)],body,8)
    p.block(x,y,z+h-.023,r*3.162,r*3.162,.066,alabaster)


def orthodox_cross(p,x,y,z,h):
    r=.037*h
    lathe(p,x,y,[(z,r),(z+.048*h,.099*h),(z+.132*h,.143*h),
                 (z+.209*h,.084*h),(z+.246*h,.041*h)],gold,10)
    z+=h*.201
    p.vertical(x,y,z,z+.798*h,r,gold,n=7)
    for q,w in [(.557,.209),(.294,.133)]:
        dz=.066 if w<.2 else 0.
        p.tube((x-w*h,y,z+(q+dz)*h),(x+w*h,y,z+(q-dz)*h),r,gold,n=7)
    for u,v in [(0,.812),(-.222,.557),(.222,.557)]:
        p.vertical(x+u*h,y,z+(v-.042)*h,z+(v+.044)*h,.054*h,leaf,n=7)


def cap(x,y,z,r,h,cross,n,round_top=False):
    # Continuous dome and individual raised gores. Meridians rise from
    # the base roll, while horizontal seams follow their decreasing girth.
    p=city_parts()
    panels=[]
    if round_top:
        path=[(sin(t*pi/20),max(.036,cos(t*pi/20))) for t in range(11)]
    else:
        path=[(0,.841),(.093,.925),(.247,1),(.349,.985),(.514,.842),(.66,.59),
              (.787,.294),(.894,.14),(1,.082)]
    lathe(p,0,0,[(-.116,r*.831),(-.061,r*1.04),(.018,r*1.021),(.073,r*.883)],seam,n*2)
    for i in range(n):
        a=i*tau/n
        vs=[]
        fs=[]
        for j,(t,w) in enumerate(path):
            rr=r*w
            for k in range(3):
                angle1=a+k*pi/n
                sr=rr*(1 if k!=1 else 1.013)
                vs.append((sr*cos(angle1),sr*sin(angle1),t*h))
            if j:
                b=len(vs)-6
                fs.extend([(b,b+1,b+4,b+3),(b+1,b+2,b+5,b+4)])
                p.tube(vs[b],vs[b+3],min(.029,r*.024),seam,n=4)
            if round_top and j in [2,5,8]:
                p.tube(vs[-3],vs[-2],.014,amber,n=4)
                p.tube(vs[-2],vs[-1],.014,amber,n=4)
        panels.extend(range(len(p.fs),len(p.fs)+len(fs)))
        p.add(vs,fs,pick([gold,gold,leaf,gold,amber,leaf]))
    # Cap the open crown where the standing seams meet the finial.
    collar=max(r*path[-1][1]+.037,cross*.084)
    lathe(p,0,0,[(h-.091,collar*1.17),(h-.013,collar),(h+.033,collar*.86)],
          seam,16)
    lathe(p,0,0,[(h+.016,collar),(h+.053,collar*.96)],gold,16)
    orthodox_cross(p,0,0,h-.034,cross)
    dome=place(p,'Златен купол',x,y,z,.752)
    # Keep a rolling gold highlight within each gore and a crisp
    # boundary between successive strips of gilded sheet.
    for i in panels:
        dome.data.polygons[i].use_smooth=True


def niche(p,x,y,z,w,h,finish,*,rich=False):
    r=.5*w
    hh=h-r
    arch(p,x,y,z,w,h,r,finish)
    archivolt(p,x,y-.057,z+hh,r,r,w*.122,.119,ivory,steps=8)
    for s in [-1,1]:
        p.block(x+s*r*1.128,y-.014,z+hh*.5,w*.118,.091,hh,ivory)
    p.block(x,y-.058,z-.032,w*1.367,.196,.089,alabaster)
    if rich:
        for j in range(1,4):
            p.block(x,y-.051,z+j*hh/4,w,.048,.029,iron)
        for u in [-.26,0,.26]:
            p.block(x+u*w,y-.039,z+h*.473,.031,.046,h*.955,iron)
        p.block(x,y-.038,z+hh,w,.055,.052,copper)
        archivolt(p,x,y-.077,z+hh,r*1.311,r*1.311,w*.041,.093,sand,steps=9)


def drum(x,y,z,r,h,n,upper=False):
    p=city_parts()
    turn=pi/n
    # Polygonal light drum with a separate circular cornice above it.
    lathe(p,0,0,[(0,r*1.083),(.12,r*1.083),(.18,r),(.321,r),
                 (.356,r*1.059),(.431,r*1.062),(.488,r),(h-.186,r),
                 (h-.145,1.071*r),(h-.087,1.072*r),(h-.031,1.12*r),(h,1.12*r)],
          sand,n,rot=turn)
    lathe(p,0,0,[(.097,r*1.11),(.167,r*1.11)],ivory,n,rot=turn)
    place(p,'Барабан',x,y,z)
    f=r*cos(turn)
    w=2*r*sin(turn)
    for j in range(n):
        theta=tau*j/n
        a=angle+theta
        if cos(a)<-.571:
            continue
        p=city_parts()
        depth=-f-.029
        width=w*(.529 if upper else .419)
        height=h-.81
        niche(p,0,depth,.507,width,height,pick([glass,teal,glass,warm,glass,blue]),rich=upper)
        if not upper:
            p.block(0,depth-.034,h*.52,.031,.062,height*.924,iron)
        column(p,-w*.5,-f-.012,.187,h-.661,min(.089,w*.085))
        archivolt(p,0,depth-.137,h-.279-width*.5,w*.417,w*.419,.091,.172,
                  alabaster,steps=9)
        p.block(0,-f-.109,h-.173,.083,.142,.132,alabaster)
        place(p,'Светли отвори',x,y,z,theta)


group('12  •  Катедрала')
# Slightly raised podium and a cross of barrel vaults.
p=city_parts()
for i in range(4):
    p.block(0,.789,.081+.116*i,12.438-.18*i,14.061-.179*i,.181,plinth if i%2 else granite)
p.block(0,nave,2.847,11.096,10.984,5.063,stone)
p.block(0,nave,3.321,5.854,12.853,5.984,ochre)
p.block(0,nave,3.124,11.981,5.361,5.494,stone)
p.block(0,nave,6.284,5.189,5.191,2.382,ochre)
p.block(0,nave,7.467,5.339,5.341,.214,ivory)
p.block(0,nave,7.611,5.515,5.531,.107,metal)
for s in [-1,1]:
    for t in [-1,1]:
        x,v=4.094*s,nave+4.074*t
        p.block(x,v,2.911,2.792,2.951,5.11,stone)
        p.block(x,v,5.673,2.921,3.073,.731,ochre)
        p.block(x,v,6.072,3.052,3.219,.169,alabaster)
        frieze(p,x,v,[(6.126,3.119,3.313),(6.475,2.089,2.121)],metal)
place(p,'Кръстокуполна базилика',0,0)
drum(0,nave,7.599,2.131,2.466,12,True)
cap(0,nave,10.061,2.432,2.149,1.731,26,True)
for u in [-4.094,4.094]:
    for v in [nave-4.074,nave+4.074]:
        drum(u,v,6.375,1.066,1.875,8)
        cap(u,v,8.236,1.259,1.346,1.071,16)


# The vaulted arms join up beneath the central drum. A gable is capped
# with three courses of recessed arches, the window group below in amber.
for theta,length in [(0,7.131),(pi/2,6.131),(pi,6.114),(-pi/2,6.141)]:
    p=city_parts()
    a=-length
    for j in range(16):
        def barrel(t,z):
            return 2.683*cos(pi*t/16),4.964+z+2.084*sin(pi*t/16)
        polygon(p,[barrel(j,0),barrel(j,.236),barrel(j+1,.236),barrel(j+1,0)],
                a+.157,length-1.961,metal)
        x,h=barrel(j,.24)
        x1,h1=barrel(j+1,.24)
        for k in range(4):
            v=a+.242+.914*k
            p.tube((x,v,h),(x1,v,h1),.026,tin,n=4)
    p.block(0,a+.157,2.817,5.427,.461,4.816,stone)
    arch(p,0,a-.094,.546,5.388,6.489,2.052,sand,16)
    for k in range(13):
        z=.621+.331*k
        p.block(0,a-.093,z,5.187,.029,.023,ivory)
    for x in [-2.577,2.577]:
        p.block(x,a-.128,2.751,.433,.477,4.438,sand)
        p.block(x,a-.161,1.113,.494,.514,1.251,plinth)
        column(p,x,a-.386,1.431,3.455,.124)
        p.block(x,a-.209,4.911,.659,.625,.163,ivory)
    for k,(r,d,m) in enumerate([(2.467,2.011,ivory),(2.601,2.111,shade),(2.719,2.188,alabaster),
                                 (2.815,2.269,metal)]):
        archivolt(p,0,a-.489-.037*k,4.851,r,d,.117,.851,m,steps=22)
    for i in range(23):
        t=pi*(i+.5)/23
        p.block(2.331*cos(t),a-.403,4.849+1.921*sin(t),.093,.321,.116,ivory)
    for s in [-1,0,1]:
        h=2.879-.458*abs(s)
        x=s*1.232
        arch(p,x,a-.136,2.864,1.219,h+.328,.551,shade)
        niche(p,x,a-.175,2.926,.889,h,pick([glass,teal,warm,glass]),rich=True)
        arch(p,x,a-.203,3.219,.18,h-.532,.09,blue if not s else warm)
        for j in range(4):
            p.block(x,a-.245,3.437+j*.428,.092,.062,.111,glow if not s else blue)
    for x in [-1.857,-.608,.608,1.857]:
        column(p,x,a-.34,2.691,2.341,.093)
    p.block(0,a-.222,2.714,4.681,.313,.211,ivory)
    p.block(0,a-.248,2.519,4.693,.327,.12,sand)
    for k in range(17):
        p.block(-2.12+k*.266,a-.281,2.587,.083,.361,.116,alabaster)
    for s in [-1,1]:
        niche(p,s*1.973,a-.172,1.251,.34,1.008,glass)
    if theta!=0.:
        p.block(0,a-.161,.766,5.186,.42,.589,plinth)
        p.block(0,a-.169,1.046,5.216,.452,.132,granite)
    place(p,'Засводена фасада',0,nave,0,theta)

# Recessed bronze doors, brass handles, painted tympana and stepped cheeks.
def doorcase(label,u,v,theta,tall=False):
    p=city_parts()
    width=2.717 if tall else 2.153
    H=3.773 if tall else 2.739
    for j,m in enumerate([shade,sand,ivory]):
        w=width-.271*j
        p.block(0,-.131-j*.096,H*.316,w,.786,H*.677,m)
        arch(p,0,-.531-j*.093,.06,w,H-.136*j,w*.488,m)
        archivolt(p,0,-.747-j*.044,H-w*.487-.136*j,w*.5,w*.493,.143,.512,m,steps=14)
    for s in [-1,1]:
        x=s*width*.446
        column(p,x,-.779,.074,H*.626,.141)
        column(p,x-s*.293,-.804,.091,H*.584,.107)
        x1=width*s*.135
        p.block(x1,-.739,H*.283,width*.263,.176,H*.551,door)
        p.block(x1,-.844,H*.284,width*.22,.03,H*.483,'5b3220')
        for j in range(3):
            p.block(x1,-.872,H*(.117+.153*j),width*.169,.047,H*.119,door)
        p.vertical(x1*.424,-.914,H*.227,H*.333,.026,amber,n=6)
    p.block(0,-.836,H*.561,width*.602,.193,.099,copper)
    arch(p,0,-.791,H*.576,.568*width,H*.264,.233*width,blue,10)
    p.vertical(0,-.819,H*.61,H*.721,.094,red,n=8)
    p.vertical(0,-.821,H*.717,H*.811,.072,leaf,n=6)
    archivolt(p,0,-.858,H*.721,.193,.189,.034,.054,leaf,steps=8)
    p.block(0,-.819,H*.958,.173,.136,.462,alabaster)
    for i in range(5):
        h=.521-i*.104
        p.block(0,-.612-i*.137,h-.051,width+.491+i*.164,.872,.141,granite)
        p.block(0,-1.011-i*.137,h+.019,width+.479+i*.166,.073,.027,ivory)
    place(p,label,u,v,.021,theta)


doorcase('Южна врата',6.293,nave,pi/2)
# Alternating coursed ochre and cream limestone on the side chapels.
for side in [-1,1]:
    for flank in [-1,1]:
        x=4.094*side
        y=nave+4.074*flank
        for theta in [pi/2*side,pi if flank>0 else 0.]:
            if cos(angle+theta)<-.73:
                continue
            p=city_parts()
            a=-1.484 if theta in [0.,pi] else -1.411
            p.block(0,a,1.015,2.827,.138,1.16,plinth)
            p.block(0,a,1.604,2.836,.216,.126,ivory)
            for i in range(13):
                z=1.824+i*.285
                p.block(0,a-.008,z,2.792,.061,.024,ivory)
            for j in [-1,0,1]:
                niche(p,.739*j,a-.089,1.96,.449,2.656,blue if j!=0 else glass,rich=True)
                p.block(.739*j,a-.161,3.178,.031,.073,2.381,copper)
                arch(p,.739*j,a-.078,4.874,.472,.538,.236,ochre)
                archivolt(p,.739*j,a-.128,5.176,.236,.236,.059,.131,alabaster,steps=6)
            for i in [-1,1]:
                p.block(i*1.282,a-.043,3.317,.196,.173,3.369,sand)
                column(p,i*1.279,a-.193,1.581,3.35,.092)
            for j,(z,m) in enumerate([(4.81,ivory),(5.681,sand),(5.872,ivory)]):
                p.block(0,a-.107,z,2.914,.23,.101,m)
            place(p,'Параклис',x,y,0,theta)

group('13  •  Камбанария')
p=city_parts()
for z,w,d,h,m in [(.43,4.959,4.021,.841,plinth),(1.128,4.582,3.819,.639,granite),
                  (3.861,4.188,3.754,5.416,stone),(6.302,4.394,3.914,.377,sand),
                  (6.571,4.456,4.052,.197,ivory),(7.312,4.039,3.784,1.521,ochre),
                  (8.773,4.137,3.891,1.647,sand),(9.614,4.299,4.011,.273,ivory)]:
    p.block(0,0,z,w,d,h,m)
frieze(p,0,0,[(9.629,4.511,4.29),(10.47,2.972,2.971)],tin)
place(p,'Кула',0,tower)
for theta in [0,pi/2,pi,-pi/2]:
    p=city_parts()
    v=-1.898 if theta in [0,pi] else -2.093
    for k in range(14):
        p.block(0,v-.011,1.593+.342*k,3.804,.066,.039,ivory)
    for s in [-1,1]:
        x=1.787*s
        p.block(x,v,5.64,.487,.416,7.884,sand)
        p.block(x,v-.086,2.117,.617,.559,1.674,stone)
        column(p,x,v-.192,3.018,3.298,.131)
        column(p,x,v-.181,6.664,2.818,.118)
        p.block(x,v-.079,9.581,.501,.449,.264,ivory)
        p.vertical(x,v,9.671,10.387,.167,ivory,tip=.063,n=7)
        p.vertical(x,v,10.333,10.466,.093,amber,n=7)
    arch(p,0,v-.073,4.123,2.814,2.021,1.374,sand)
    archivolt(p,0,v-.269,4.77,1.372,1.372,.129,.253,ivory)
    for i in [-1,0,1]:
        niche(p,i*.663,v-.141,4.436,.421,1.294-.293*abs(i),glass,rich=True)
        niche(p,i*.819,v-.197,6.914,.534,2.139-.29*abs(i),glass,rich=True)
    for j in range(13):
        p.block(-1.476+.246*j,v-.19,6.243,.111,.371,.138,ivory)
    archivolt(p,0,v-.244,8.054,1.408,1.363,.181,.379,ivory,steps=15)
    p.block(0,v-.168,9.646,3.894,.356,.163,alabaster)
    place(p,'Камбанария • отвори',0,tower,0,theta)
doorcase('Западна врата',0,tower-1.913,0,True)
doorcase('Югозападна врата',2.119,tower,pi/2)
drum(0,tower,10.203,1.516,2.709,8,True)
cap(0,tower,12.861,1.772,2.431,1.556,21)

p=city_parts()
# Broad gradation from the formal square down to the harbour.
sea=-2.613
far=92.567


def street(y):
    return -min(2.043,max(0.,y-9.621)*.081)


grid_mesh('Road bed',153,124,lambda i,j:xyz((i-76)*2.14,38.771-(124-j)*1.713,
          street(38.771-(124-j)*1.713)),paving)
grid_mesh('Inlet',171,96,lambda i,j:xyz((i-86)*1.163,far-(96-j)*.683,sea),'Fjord')


group('14  •  Черно море')
# The shoulder of a low green headland to the north. Several offset
# ridges leave a central reach of open sea for a ship at anchor.
def cape(x,y):
    return max(0.,1.436+.067*(-x-5)+1.517*exp(-((x+16.)/9.6)**2)+
               1.417*exp(-((x+32.713)/8.7)**2)+.466*sin(.223*x)+.171*sin(1.017*x))*max(
               0.,1.-abs((y-80.116)/13.311))


def spit(i,j):
    x=-78+i*.924
    y=64.654+j*.944
    f=max(0.,min(1.,(-x-6.441+1.631*sin(y*.431))*.261))
    return xyz(x,y,sea-.141+f*(cape(x,y)+.141))


grid_mesh('Road bed',82,30,spit,'Листа')
haze([lawn],43.,77.,.412)
tree=material('Fjord').node_tree
a,b=tree.nodes['Color Ramp'].color_ramp.elements
a.color,b.color=color('195673'),color('497f9d')
tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.189
tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.234
haze(['Fjord'],52.,95.,.429)
shore=District('Бряг',1915,.444)
# Three staggered terraces on the cape. Set the foundations below the
# lowest corner of each house instead of balancing it on the centre ray.
for i in range(46):
    row,col=divmod(i,16)
    x=-43+2.087*col+.684*(row%2)+rnd(-.086,.086)
    d=69.821+3.174*row+.368*sin(.307*x)+rnd(-.198,.219)
    lot,height=rnd(1.137,1.911),rnd(.66,1.718)
    wall,roof,turn=pick(walls),pick(roofs),rnd(-.274,.183)
    w,depth=fit_plot(lot,1.627,turn)
    base=min(cape(x+dx,d+dy) for dx in (-lot*.5,0,lot*.5) for dy in (-.81,0,.81))-.096
    shore.house(x,d,sea+base,w,depth,height+cape(x,d)-base-.312,2,
                wall,roof,turn,style='hip',rise=.31,bays=2,chimneys=0)
# The breakwater recedes into the bay and swings behind the red beacon.
harbour=District('Вълнолом',1991,.257)
b=city_parts()
b.block(0,38.819,sea+.117,164.351,1.321,.888,plinth)
b.block(0,38.674,sea+.548,164.319,1.737,.134,slate)
b.block(31.656,47.736,sea+.109,3.117,22.343,.666,granite)
b.block(31.656,47.74,sea+.487,3.183,22.358,.109,ivory)
b.block(22.281,57.546,sea+.114,18.793,2.718,.732,plinth)
b.block(22.231,57.546,sea+.459,18.917,2.841,.141,ivory)
for i in range(39):
    x=13.367+i*.476
    b.block(x,58.712,sea+.674,.438,.132,.36,stone)
lathe(b,13.894,57.723,[(sea+.44,1.156),(sea+.912,1.131),(sea+1.176,.679),
                       (sea+2.641,.459),(sea+2.721,.719)],white,12)
b.vertical(13.894,57.723,sea+2.717,sea+2.821,.711,brick,n=12)
b.vertical(13.894,57.723,sea+2.811,sea+3.434,.431,glow,n=11)
b.vertical(13.894,57.723,sea+3.384,sea+3.852,.556,red,tip=.067,n=10)
harbour.finish(b,0,0,0)


def freighter(x,y,a,paint,length):
    p=city_parts()
    h=length*.079
    w=length*.141
    # A narrow prow, a broad transom and the deckhouse at the stern.
    outline=[(-.483,-.41),(-.432,-.494),(.346,-.5),(.44,-.332),(.502,0),
             (.44,.332),(.346,.5),(-.432,.494),(-.483,.41)]
    def line(scale,z):
        return [(u*length*scale,v*w*scale,h*z+.192*h*max(0,(u-.321)*5)) for u,v in outline]
    rings(p,[line(.936,-.13),line(.962,.322)],brick)
    rings(p,[line(.962,.317),line(1.,.989)],paint)
    rings(p,[line(.998,.976),line(1.,1.096)],slate)
    p.block(-.319*length,0,1.616*h,.128*length,.789*w,1.147*h,white)
    p.block(-.303*length,0,2.097*h,.146*length,.937*w,.257*h,teal)
    p.block(-.303*length,0,2.273*h,.165*length,.962*w,.101*h,white)
    p.block(-.421*length,0,1.846*h,.062*length,.456*w,1.536*h,red)
    p.block(-.421*length,0,2.564*h,.063*length,.459*w,.206*h,iron)
    for k in range(5):
        p.block((k*.121-.174)*length,0,h*1.21,.099*length,.816*w,.27*h,rust_paint[k%3])
    for k in range(3):
        u=(k*.216-.123)*length
        p.vertical(u,0,h*1.086,h*2.529,.066,lemon,n=5)
        p.tube((u,0,h*1.734),(u+.114*length,0,h*2.459),.047,ivory,n=5)
        p.tube((u,0,h*2.523),(u+.114*length,0,h*2.461),.018,copper,n=4)
    harbour.finish(p,x,y,sea,a)


rust_paint=(brick,rose,teal)
freighter(10.542,77.781,-.114,'223c54',5.756)
freighter(-14.718,48.016,-.232,'6c3532',11.692)
freighter(39.913,69.772,.186,'2b4657',8.412)
for x,y,a in [(-22.312,38.767,.447),(-15.726,39.121,-.421),
              (-7.378,38.423,2.684),(23.631,38.701,-.241),(27.557,38.661,2.916)]:
    p=city_parts()
    for u in [-1.164,1.164]:
        for v in [-.651,.651]:
            p.tube((u,v,0),(.203*u,.377*v,2.846),.119,'e3a637',n=5)
    p.block(0,0,2.747,1.731,1.617,.331,lemon)
    p.vertical(0,0,2.731,3.367,.453,shade,n=9)
    p.block(-.257,0,3.632,2.043,1.156,.552,lemon)
    p.block(.296,-.526,3.688,.542,.228,.423,teal)
    for v in [-.195,.195]:
        p.tube((.421,v,3.658),(3.673,v,7.412),.083,'ecb533',n=5)
        p.tube((-.914,v,3.654),(-.616,v,5.572),.087,lemon,n=6)
        p.tube((-.616,v,5.572),(3.674,v,7.426),.031,copper,n=4)
    p.vertical(3.668,0,5.236,7.434,.026,iron,n=4)
    harbour.finish(p,x,y,-2.112,a)

# Copper roofs of the railway station stand between the boulevard
# and the harbour cranes.
def station(x,d):
    z=street(d)-.144
    p=city_parts()
    p.block(0,0,1.467,15.211,3.332,2.933,lemon)
    p.block(0,0,1.367,15.373,3.576,.13,ivory)
    p.block(0,0,2.936,15.392,3.661,.241,ivory)
    frieze(p,0,0,[(2.992,15.692,3.817),(3.923,13.131,.136)],brick)
    for s in [-1,1]:
        p.block(s*6.143,0,1.73,3.154,3.844,3.461,lemon)
        frieze(p,s*6.143,0,[(3.462,3.351,4.064),(4.171,1.163,.358)],tile)
    for j in range(23):
        u=-7.112+.644*j
        v=-1.986 if abs(u)>4.577 else -1.789
        for k in [0,1]:
            arch(p,u,v,.223+1.311*k,.342,1.021,.184,pick([glass,teal,warm]))
            p.block(u-.264,v,.743+1.316*k,.124,.189,1.283,alabaster)
    p.block(0,-.341,2.977,2.859,3.737,5.954,lemon)
    for u in [-1.338,1.338]:
        p.block(u,-2.184,4.787,.316,.315,2.718,ivory)
    for z1 in [3.121,4.219,5.817,6.047]:
        p.block(0,-.36,z1,3.133,3.942,.146,ivory)
    for r,y,m in [(.634,-2.221,copper),(.534,-2.254,ivory)]:
        p.tube((0,-2.117,5.032),(0,y,5.032),r,m,n=14)
    for a in [.64,3.54]:
        p.tube((0,-2.286,5.032),(.433*cos(a),-2.286,5.032+.433*sin(a)),.044,iron,n=4)
    frieze(p,0,-.331,[(6.113,3.287,3.984),(6.918,2.369,2.993),
                      (7.313,1.727,2.161),(7.433,1.128,1.246)],brick)
    lathe(p,0,-.339,[(7.41,.394),(7.914,.394),(8.328,.109),(8.911,.041)],metal,8)
    harbour.finish(p,x,d,z,-.241)


station(19.651,30.587)


group('15  •  Старият град')
# Blocks fall in shallow steps towards the port. Pale stucco walls in the
# back rows turn bluer where the streets catch the light off the sea.
old_town=[(11.883,.119),(16.018,.154),(20.733,.19),(24.943,.236),(29.313,.269),(34.613,.311)]
for j,(d,fog) in enumerate(old_town):
    block=District('Стар град',1883+j,fog)
    x=-48.719
    while x<49:
        w=rnd(2.618,4.616)
        u=x+.5*w
        x+=w+rnd(.132,1.29)
        if (j>=4 and abs(u-19.651)<9.22 or abs(u+.678*d+2.149)<1.974
                or j<2 and abs(u)<5.016 or j==0 and abs(u)<12.113):
            continue
        v=d+rnd(-.172,.163)+.149*sin(.267*u+.519*j)
        n=pick([2,3,3,3,4,4,5])
        rise=n*rnd(.788,.924)
        if 9.<u<19.337 or j==5:
            rise*=.721
        # Leave space for the lindens between the backs of adjacent rows.
        depth=rnd(2.264,2.731)
        wall,roof,turn=pick(walls),pick(roofs),rnd(-.139,.182)
        width,depth=fit_plot(w,depth,turn,overhang=.071)
        block.house(u,v,street(v-.971)-.282,width,depth,rise,n,wall,roof,
                    turn,style=pick(['hip','hip','gable']),
                    rise=rnd(.374,.836),dormers=j<=1,bays=4,chimneys=int(roll()>.239))
        if j<4:
            lane=(d+old_town[j+1][0])*.5
        if j<4 and roll()<.723:
            city_tree(u-.318*w,lane,street(lane),rnd(1.831,3.267),.945,twigs=False)
        if j<=1 and roll()<.571:
            city_tree(u+.329*w,lane,street(lane),rnd(1.664,2.926),1.016,twigs=False)
for i in range(40):
    x=i*2.16-42.312
    if abs(x)<5.736:
        continue
    city_tree(x,9.174,.005,rnd(2.441,4.723),rnd(.941,1.324),twigs=False)
    if x<10.242 or x>24.316:
        city_tree(x+.692,37.161,street(37.161),rnd(2.115,3.023),1.193,twigs=False)
# Light and dark buildings are broken up by corner turrets, bays,
# cast iron balconies, shop signs and cafe awnings.
def villa(x,d,z,w,L,a,n,m,roof,corner=False,bays=5):
    p=city_parts()
    step=rnd(.886,1.074)
    H=step*n
    p.block(0,0,H*.5,w,L,H,m)
    p.block(0,0,step*.518,w+.06,L+.06,1.033*step,sand)
    p.block(0,0,step,w+.129,L+.122,.11,ivory)
    p.block(0,0,H-.127,w+.077,L+.071,.066,ivory)
    p.block(0,0,H+.021,w+.204,L+.21,.151,alabaster)
    rise=rnd(.611,1.091)
    frieze(p,0,0,[(H+.096,w+.347,L+.363),(H+rise,w*.637,.192)],roof)
    for u in [-1,1]:
        for v in [-1,1]:
            p.block(u*(w*.5-.13),v*(L*.5-.136),H*.493,.316,.329,H*.978,ivory)
    p.block(w*.294,.236,H+rise-.096,.297,.469,.723,granite)
    p.block(w*.294,.236,H+rise+.27,.326,.511,.069,metal)
    for i in range(bays):
        u=(i+.5-.5*bays)*(w-.453)/bays
        v=-.5*L-.059
        width=(w-.453)/bays
        for j in range(n):
            h=(j+.503)*step
            shade=pick([teal,glass,glass,blue,warm,glass,glow,teal])
            if j==0:
                arch(p,u,v-.013,h-.478*step,.711*width,.887*step,.211*step,shade,steps=6)
                p.block(u,v-.12,h+.243,.923*width,.421,.104,red if i%2 else mint)
            else:
                p.block(u,v,h,width*.611,.107,.696*step,ivory)
                p.block(u,v-.061,h,width*.487,.083,.579*step,shade)
                p.block(u,v-.112,h,.025,.024,.581*step,white)
                p.block(u,v-.112,h+.092,width*.482,.026,.031,ivory)
                p.block(u,v-.137,h-.326*step,.673*width,.228,.073,alabaster)
                if i%3==1:
                    p.block(u,v-.178,h-.368*step,width*.959,.552,.089,slate)
                    p.block(u,v-.429,h-.197*step,width*.977,.049,.196,iron)
                    for q in range(4):
                        p.block(u+width*(q-1.5)*.196,v-.388,h-.072*step,.097,.124,.104,
                                pick([red,'566923','426538','c6503d']))
    for s in [-1,1]:
        for i in range(4):
            for j in range(n):
                y=(i-1.5)*(L-.338)/4
                h=(j+.5)*step
                p.block((w*.5+.011)*s,y,h,.054,.41,.617,pick([teal,glass,glass,warm]))
                p.block((w*.5+.043)*s,y,h-.319,.107,.481,.052,ivory)
    if corner:
        u,v=(w*.447 if x<0 else -w*.447),-L*.429
        lathe(p,u,v,[(0,.811),(.843,.842),(.963,.901),(1.031,.922),(1.097,.841),
                     (H+.263,.841),(H+.381,.911),(H+.552,.921)],m,8,rot=pi/8)
        lathe(p,u,v,[(H+.539,.993),(H+.773,.841),(H+1.181,.641),(H+1.471,.236),
                     (H+1.718,.177),(H+2.162,.047)],metal,8,rot=pi/8)
        for k in range(8):
            t=tau*k/8
            for j in range(n):
                p.vertical(u+.74*cos(t),v+.74*sin(t),.309+j*step,.977+j*step,.144,
                           glass if j%2 else warm,n=6)
                p.vertical(u+.833*cos(t+.341),v+.833*sin(t+.341),.966+j*step,
                           1.074+j*step,.103,alabaster,n=6)
    p.draw('Балкон',x,d,z,a)


for s in [-1,1]:
    for k in [0,1]:
        u=16.429
        while u<47.661:
            w=rnd(4.293,5.713)
            x=s*(u+w*.5)
            d=-5.332+k*7.111+.013*x+rnd(-.411,.361)
            villa(x,d,0,w,4.826,.023+(.11*s if u<18 else 0),pick([3,3,4,5]),
                  pick([rose,mint,lemon,ivory,sand]),pick(roofs),u<18)
            u+=w+rnd(.09,.607)
        for i in range(13):
            x=s*(17.681+i*2.379)
            d=-8.692+k*7.163+.014*x
            city_tree(x,d,.009,rnd(2.977,3.861),rnd(1.087,1.354),twigs=False)

group('16  •  Площад „Св. св. Кирил и Методий“')
# Chequered paving around the cathedral and its wide processional steps.
p=city_parts()
for j in range(25):
    for i in range(31):
        u=(i-15)*.824
        v=(j-12)*.836
        if abs(u)<5.314 and abs(v-.06)<6.28:
            continue
        z=.026
        p.add([(u+dx,v+dy,z) for dx,dy in [(-.411,-.417),(.411,-.417),(.411,.417),(-.411,.417)]],
              [(0,1,2,3)],granite if (i+j)%2 else ivory)
p.block(0,-10.227,.036,25.561,.126,.041,slate)
p.block(0,-10.402,.037,25.534,.189,.048,granite)
place(p,'Плочник',0,0)

# Splayed steps bring the south porch down to the plaza.
p=city_parts()
for i in range(5):
    h=.126+.104*i
    step_width=3.968-.171*i
    p.block(0,-.801+.172*i,.5*h,step_width,.373,h,ivory if i%2 else granite)
    for s in [-1,1]:
        p.block(s*(step_width*.5-.103),-.801+.172*i,.5*h+.117,.249,.269,h+.238,stone)
p.block(0,.215,.326,3.138,.817,.589,granite)
place(p,'Стълбище',7.487,nave,0,pi/2)
for u,v in [(-3.684,-7.921),(3.384,-7.968),(6.564,4.417),(6.466,-1.631)]:
    city_lamp(*church(u,v),.026,1.661,'classic',power=2.741,rot=angle+.736)
paths=[]
for i in range(31):
    j=i//2
    if i%2:
        x,d=church(rnd(8.944,10.214),-6.577+.907*j+rnd(-.164,.164))
    else:
        # Leave the full width of the splayed west steps for the doorway.
        u=(2.41+.63*(j%8)+rnd(-.058,.083))*(-1 if j<8 else 1)
        x,d=church(u,rnd(-9.813,-9.296))
    paths.append((x,d,.026,pick([1,1,2,3])))
palette=['9f3829','ad4e74','25434d','d17f32','3e6291','b7c5c7','f7ecce','88231b']
strollers('Среща',1926,paths,palette,.446)
for s in [-1,1]:
    for i in range(14):
        x=s*(10.37+2.824*(i%2)+rnd(-.381,.411))
        y=-7.898+i*1.196+rnd(-.449,.416)
        if (-10.<y<-3.731 or s<0 and y>0) and i%2==0:
            x+=s*1.073
        h=rnd(3.482,6.019) if y>-5.7 else rnd(2.594,4.311)
        city_tree(x,y,.001,h,rnd(1.113,1.476),twigs=False)
        if i%4==1:
            city_lamp(x+s*.466,y-.967,.074,1.376,'classic',power=1.841)


# Break up the ridge with a fringe of oak and a narrow low line of rock
# above the water. A second, shadier grove backs the gilded drums.
p=city_parts()
for i in range(186):
    x=rnd(-53.341,-10.611)
    y=rnd(68.983,85.554)
    h=sea+cape(x,y)
    r=rnd(.344,.931)
    lathe(p,x,y,[(h-.441,r*.71),(h+.273,r),(h+r*1.16,.146)],
          pick(['5e7541','3e6139','435b34','71874a']),6)
for i in range(93):
    x=-51.623+.441*i
    y=66.274+.678*sin(.288*x)+.392*sin(1.146*x)
    lathe(p,x,y,[(sea-.264,.534),(sea+.176,.562),(sea+rnd(.212,.599),.258)],
          pick([granite,plinth,slate,stone]),6)
shore.finish(p,0,0,0)
for i in range(22):
    a=tau*i/22
    x=10.713*cos(a)
    y=9.381*sin(a)
    if y>4.773:
        city_tree(x,y,street(y),rnd(3.675,5.271),1.773,twigs=False)

group('17  •  Булевард')
# The avenue follows a small bend around the cathedral precinct.
def avenue(x):
    return -16.656+.057*x+.0031*max(-20,min(x,22))**2


def strip(label,start,step,n,follow,width,z,m):
    p=city_parts()
    for j in range(n):
        x0,x1=start+j*step,start+(j+1)*step
        y0,y1=follow(x0),follow(x1)
        p.add([(x0,y0,z),(x1,y1,z),(x1,y1+width,z),(x0,y0+width,z)],[(0,1,2,3)],m)
    p.draw(label,0,0,0)


strip('Вл. Варненчик',-59,1,131,lambda x:avenue(x)-3.079,6.158,.046,road)
for s in [-1,1]:
    # Both pavements bear the lamp bases and the root flares, including
    # along the bend where the tree is offset from the neighbouring lamp.
    strip('Тротоар',-59,1,131,lambda x:avenue(x)+3.742*s-.61,1.22,.086,paving)
    for k,z,w,m in [(3.144,.105,.224,ivory),(2.911,.067,.049,white),(.033,.081,.059,white)]:
        strip('Маркировка',-59,1,131,lambda x:avenue(x)+k*s-w*.5,w,z,m)
for i in range(48):
    x=-32.727+1.483*i
    for s in [-1,1]:
        if abs(x-4.577)<1.799 or abs(x+13.619)<1.789:
            continue
        theta=atan2(avenue(x+.1)-avenue(x),.1)
        p=city_parts()
        p.block(0,0,.069,.761,.046,.024,white)
        p.draw('Боя',x,avenue(x)+1.541*s,0,theta)
for x in [4.556,-13.396,26.668]:
    heading=atan2(avenue(x+.1)-avenue(x-.1),.2)
    p=city_parts()
    for i in range(17):
        p.block(0,(i-8)*.347,.058,2.373,.19,.018,ivory)
    p.draw('Пешеходна пътека',x,avenue(x),0,heading)
for s in [-1,1]:
    for j in range(16):
        x=-23.117+3.942*j+rnd(-.637,.791)
        y=avenue(x)+s*pick([.836,2.182])
        if abs(x-4.577)<2.381 or abs(x+13.619)<2.361 or abs(x+1.041)<3.276:
            continue
        saloon('Такси' if j==5 else 'Кола',x,y,.041,rnd(1.224,1.592),
               atan2(avenue(x+.1)-avenue(x),.1)+pi*.5*(s+1),
               'eaba2b' if j==5 else pick([white,slate,teal,red,metal,blue]),taxi=j==5)
    for j in range(15):
        x=-29.377+4.196*j
        if s<0 and j==7:
            x=-2.776
        d=avenue(x)+s*3.56
        city_lamp(x,d,.086,1.923,'modern',power=2.834,rot=-s*pi*.5)
        if abs(x)>5.683 or (s<0 and j%2):
            tx=2.814 if s<0 and j==7 else x+.911
            city_tree(tx,avenue(tx)+3.878*s,.073,rnd(2.858,4.177),rnd(1.21,1.487),twigs=False)

# A blue and white trolleybus with separate poles, wheel wells and a
# little destination blind. The two thin copper wires follow the bend.
bus_x=-.317
bus_y=avenue(bus_x)-1.176
bus_z=.046-(.254-.236)
bus_angle=atan2(avenue(bus_x+1.362)-avenue(bus_x-1.332),2.694)
contact=bus_x-2.333*cos(bus_angle)
wire_z=2.245


def contact_wire(x,s):
    return x,avenue(x)-1.176+.266*s,wire_z


p=city_parts()
p.block(0,0,.666,4.217,1.017,.966,white)
p.block(0,0,.429,4.246,1.039,.324,'2f7095')
p.block(0,0,1.164,4.311,1.137,.113,alabaster)
p.block(.41,0,1.271,1.346,.787,.124,tin)
for s in [-1,1]:
    p.block(0,.518*s,.634,4.187,.052,.074,'27527e')
    p.block(2.104*s,0,.869,.093,.971,.546,teal)
    for j in range(9):
        x=-1.843+j*.461
        p.block(x,.532*s,.882,.398,.047,.423,pick([teal,glass,warm,teal]))
        p.block(x,.564*s,.94,.393,.026,.044,iron)
    for x in [-1.332,1.362]:
        p.tube((x,s*.434,.254),(x,s*.573,.254),.236,iron,n=16)
        p.tube((x,s*.572,.254),(x,s*.584,.254),.133,granite,n=10)
    p.block(2.134,.361*s,.386,.044,.134,.098,bulb)
    u,v,z=contact_wire(contact,s)
    q=plane(0,0,-bus_angle,u-bus_x,v-bus_y)
    p.tube((.163,s*.237,1.277),(*q,z-bus_z-.031),.024,iron,n=5)
    p.vertical(*q,z-bus_z-.063,z-bus_z,.044,copper,n=6)
p.block(2.173,0,1.038,.034,.614,.097,glow)
p.draw('Тролейбус',bus_x,bus_y,bus_z,bus_angle)
p=city_parts()
supports=[-27.121+6.635*j for j in range(10)]
wire_x=sorted([contact]+supports+[-33.167+1.372*j for j in range(52)])
for s in [-1,1]:
    for u,v in zip(wire_x,wire_x[1:]):
        p.tube(contact_wire(u,s),contact_wire(v,s),.013,copper,n=4)
for x in supports:
    d=avenue(x)-3.373
    p.vertical(x,d,.01,2.596,.033,slate,n=6)
    p.tube((x,d,2.441),(x,d+2.731,2.441),.031,iron,n=4)
    p.tube((x,d,1.817),(x,d+1.213,2.441),.024,iron,n=4)
    for s in [-1,1]:
        _,v,z=contact_wire(x,s)
        p.vertical(x,v,z,2.441,.022,iron,n=5)
        p.vertical(x,v,z+.046,z+.118,.053,ivory,n=6)
p.draw('Контактна мрежа',0,0,0)


group('18  •  Градска градина')
# White stone watchtower at the edge of the City Garden. The clock
# faces and the lantern have independent reveals on all four sides.
def clock(x,d,theta):
    p=city_parts()
    frieze(p,0,0,[(0,3.597,3.267),(.494,3.597,3.267),(.629,3.182,2.874),
                  (2.512,2.941,2.614),(2.631,3.183,2.844),(2.744,2.989,2.712)],granite)
    p.block(0,0,4.128,2.517,2.517,2.918,stone)
    p.block(0,0,5.374,2.783,2.783,.226,ivory)
    p.block(0,0,6.348,2.369,2.369,1.771,sand)
    p.block(0,0,7.217,2.597,2.597,.219,alabaster)
    for s in [-1,1]:
        for t in [-1,1]:
            p.block(s*1.218,t*1.219,4.087,.294,.297,2.736,ivory)
            p.block(s*1.136,t*1.142,6.371,.213,.211,1.624,ivory)
    frieze(p,0,0,[(7.279,2.984,2.984),(7.388,2.997,2.997),
                  (7.977,1.071,1.073),(8.217,.862,.862)],'384c4c')
    p.block(0,0,8.39,.544,.544,.434,glass)
    p.vertical(0,0,8.533,8.944,.574,metal,tip=.085,n=8)
    p.vertical(0,0,8.821,9.32,.039,copper,n=6)
    p.draw('Часовникова кула',x,d,.036,theta)
    for k in range(4):
        p=city_parts()
        for i in [-1,0,1]:
            niche(p,.667*i,-1.268,3.226,.407,1.713-.197*abs(i),glass)
        for r,v,m in [(.827,-1.247,ivory),(.697,-1.295,iron),(.632,-1.328,'fce8b1')]:
            p.tube((0,-1.155,6.317),(0,v,6.317),r,m,n=24)
        for i in range(12):
            t=i*pi/6
            p.tube((.462*cos(t),-1.347,6.317+.462*sin(t)),
                   (.576*cos(t),-1.347,6.317+.576*sin(t)),.027,iron,n=4)
        for a,w in [(-1.571,.536),(.152,.396)]:
            p.tube((0,-1.361,6.317),(w*cos(a),-1.361,6.317+w*sin(a)),.033,iron,n=6)
        p.draw('Часовник',x,d,.037,theta+k*pi/2)
    lamp('Часовник',xyz(x,d-2.119,5.716),3.721,.743,'ffd5a3',xyz(x,d,6.419))


clock(-8.663,-43.113,-.184)
# Union Hall and an arcaded return towards the garden.
hall_x,hall_y,hall_angle=-16.751,-39.514,-.182
p=city_parts()
p.block(0,0,2.054,11.768,5.136,4.032,rose)
frieze(p,0,0,[(4.037,12.143,5.517),(5.331,8.658,.214)],tile)
for s in [-1,1]:
    p.block(4.849*s,0,2.246,2.491,6.613,4.481,lemon)
    frieze(p,4.849*s,0,[(4.491,2.713,6.992),(5.534,.616,4.383)],brick)
    for i in range(5):
        for j in [0,1]:
            p.block(6.103*s,-2.39+1.188*i,1.232+j*1.878,.14,.679,1.114,ivory)
            p.block(6.176*s,-2.39+1.188*i,1.232+j*1.878,.13,.563,1.013,teal)
    for j in [0,1]:
        niche(p,4.849*s,-3.391,.553+j*1.886,1.136,1.621,glass,rich=True)
for i in range(7):
    u=(i-3)*1.056
    for z in [.397,2.331]:
        niche(p,u,-2.616,z,.661,1.381,pick([warm,glass,glow,teal]))
    column(p,u+.462,-2.918,.111,3.814,.138)
polygon(p,[(-3.817,4.153),(3.813,4.153),(0,5.62)],-3.044,.511,ivory)
polygon(p,[(-3.191,4.231),(3.191,4.231),(0,5.42)],-3.093,.084,rose)
p.block(0,-2.826,3.974,7.719,.819,.257,alabaster)
for j in range(4):
    p.block(0,-3.126-j*.173,.344-j*.087,7.321+j*.173,1.63,.169,ivory)
p.draw('Градина • концертна зала',hall_x,hall_y,.031,hall_angle)
# Gravel walks dividing broad beds planted in nested arcs.
p=city_parts()
for side in [-1,1]:
    p.block(side*17.461,-33.966,.014,30.111,24.882,.108,lawn)
    for k in [-1,1]:
        p.block(11.319*side,-34.013+k*7.841,.09,18.076,1.667,.088,paving)
    p.block(10.816*side,-33.991,.078,2.676,24.311,.069,paving)
    p.block(2.428*side,-33.817,.069,.183,24.446,.177,ivory)
p.block(0,-34.631,.115,63.311,3.738,.119,granite)
for r,h,m in [(8.331,.178,paving),(7.618,.189,granite),(7.437,.196,ivory),(7.331,.208,paving),
              (4.161,.231,granite),(3.95,.286,ivory),(3.362,.388,slate),(3.166,.434,blue)]:
    p.vertical(0,-34.637,h-.331,h,r,m,n=52)
p.draw('Градина • алеи',0,0,.002)
p=city_parts()
for i in range(28):
    t=i*tau/28
    u,v=2.987*cos(t),-34.637+2.987*sin(t)
    for j in range(6):
        def drop(q):
            return (u-1.736*q*cos(t),v-1.736*q*sin(t),.416+q*(1.-q)*(8.231 if i%2 else 5.88))
        p.tube(drop(j/6),drop((j+1)/6),.032,'a5c5cc',n=5)
    if not i%2:
        p.vertical(u,v,.399,.514,.084,bulb,n=6)
lathe(p,0,-34.637,[(.41,.726),(.617,.641),(.873,.32),(1.491,.227),
                   (1.683,.836),(1.762,1.044),(1.854,1.067)],ivory,16)
lathe(p,0,-34.637,[(1.73,.198),(2.308,.111),(3.154,.061),(3.294,.116)],white,8)
p.draw('Фонтан',0,0,.002)
for side in [-1,1]:
    for k in [-1,1]:
        x,y=side*6.258,-34.638+5.639*k
        b=city_parts()
        for j in range(23):
            t=pi*j/44
            u,v=side*4.17*cos(t),k*3.64*sin(t)
            for r,tint in [(1.07,'46722c'),(1.,pick(['d63231','f0b839','ec8729'])),(.92,'67903d')]:
                b.vertical(u*r,v*r,.074,.352,.243,tint,n=6)
        b.draw('Розариум',x-side*1.056,y-k*1.511,0)
        # Leave the clock tower's plinth and the path in front of it clear.
        tx,ty=(-5.414,-44.376) if side==k==-1 else (x+2.016*side,y+2.763*k)
        city_tree(tx,ty,.054,rnd(3.019,4.177),1.351,twigs=False)
for s in [-1,1]:
    for j in range(7):
        x=2.333*s
        d=-22.013-j*4.056
        if abs(d+34.631)<6.661:
            t=tau*(j-1)/8
            x=6.598*s*sin(t)
            d=-34.631+6.598*cos(t)
        city_lamp(x,d,.161,1.671,'classic',rot=.267,power=2.58)
for j in range(21):
    x=rnd(-16.316,18.157)
    y=rnd(-35.936,-33.114)
    if abs(x)>3.866:
        r=hypot(x,y+34.637)
        z=.21 if r<7.331 else .1765
        paths=[(x,y,z,pick([1,2,3]))]
        strollers('Музика',1951+j,paths,palette,.403)
for i in range(82):
    x=rnd(-36,39)
    d=rnd(-45.972,-21.699)
    if (abs(x)<9.041 or d<-31 and -24<x<-6 or
            abs(d+34.612)<1.64 or abs(d+27.027)<1.143):
        continue
    city_tree(x,d,.091,rnd(3.283,6.271),1.42,twigs=False)


group('19  •  Покриви и липи')
# Red ridges peek through the nearest lime trees in the collapsed view.
near=District('Градина',1937,.026,spaced_dormers=True)
streets=[]


def walk(v):
    # Leave the garden on its centre line and ease into the diagonal
    # between the three blocks of houses.
    return .00612*max(0.,-v-46.16)**2


for j in range(5):
    v=-55.724-j*11.284
    y=v+5.324
    streets.append(y)
    p=city_parts()
    p.block(0,y,.037,164.719,3.217,.104,road)
    for s in [-1,1]:
        edge=y+s*1.561
        if j<3:
            for side in (-1,1):
                a,b=walk(edge)+side*2.35,side*82.36
                p.block((a+b)*.5,edge,.091,abs(b-a),.046,.009,white)
        else:
            p.block(0,edge,.091,164.723,.046,.009,white)
    p.draw('Улица',0,0,0)
    x=-47.136
    while x<44.916:
        w=rnd(4.047,6.779)
        u=x+w*.5
        x+=w+rnd(.238,1.121)
        if abs(u+1.211-j*3.172)<5.111 and j<3:
            continue
        n=pick([2,2,3,3,4])
        # Recess the façades behind the tree line. The boughs used to
        # disappear into the upper storeys even when the trunks were clear.
        near.house(u,v+rnd(-.81,-.54),.003,w-.134,rnd(4.385,5.123),n*rnd(.967,1.086),
                   n,pick(walls),pick(roofs),rnd(-.066,.051),style=pick(['hip','gable','hip']),
                   rise=rnd(.973,1.672),bays=5,dormers=j<3,roof_detail=j<3)
    for i in range(27):
        u=-40.971+i*3.012+rnd(-.52,.371)
        h=rnd(3.663,6.741)
        if j<3 and abs(u-walk(v+3.49))<2.8:
            continue
        if j<2 and abs(u)<4.659:
            h*=.427
        city_tree(u,v+3.49,-.006,h,1.28,twigs=False)
        if j<2 and i%3==1:
            city_lamp(u+.629,v+3.49,0,1.941,'classic',power=2.936)
    if j<3:
        for s in [-1,1]:
            for i in range(10):
                u=-18.926+i*4.017+rnd(-.911,.967)
                length=rnd(1.173,1.684)
                finish=pick([slate,plinth,teal,red,blue,ivory,mint])
                if abs(u-walk(y+.797*s))>2.66+length*.5:
                    saloon('Градина • коли',u,y+.797*s,.084,length,pi*.5*(s+1),finish)
p=city_parts()
for i in range(30):
    v=-46.16-i
    u=walk(v)
    if i:
        # Share the end of each kerb with the start of the next. Drop
        # both to the paving at the crossings and keep the lane clear.
        for offset,width,m in [(0,2.112,granite),(-2.218,.106,alabaster),(2.218,.106,alabaster)]:
            rows=[]
            for k in (0,1):
                ring=[]
                for d,s in [(v,-1),(v,1),(v+1,1),(v+1,-1)]:
                    h=.103
                    if offset:
                        h+=.119*max(0.,min(1.,min(abs(d-t) for t in streets)-1.731))
                    ring.append((walk(d)+offset+s*width,d,h if k else -.019))
                rows.append(ring)
            rings(p,rows,m)
    if i%3==1:
        for s in (-1,1):
            height=rnd(2.998,4.691)
            if min(abs(v-t) for t in streets)>2.43:
                city_tree(u+s*3.347,v,-.006,height,1.29,twigs=False)
p.draw('Алея',0,0,0)

group('20  •  Вечерни светлини')
# Two grazing beams per facade with softer, cooler fill on the gilding.
for u,v,h,x,y,z,power,r,tint in [
        (8.659,-.826,1.251,5.913,.611,4.349,39.471,1.139,'ffbd63'),
        (8.628,3.577,.956,5.925,2.531,4.839,42.156,1.393,'ffca75'),
        (7.287,-4.323,.941,5.412,-3.618,4.227,27.611,1.479,'ffbc71'),
        (7.273,6.521,.881,5.417,5.327,3.849,26.511,1.318,'ffcf8f'),
        (3.998,-7.932,.926,2.177,-6.578,5.188,31.943,1.056,'ffc778'),
        (-1.697,-10.617,1.473,-.75,-8.389,4.461,33.471,1.11,'ffcd84'),
        (1.714,-10.618,1.473,.79,-8.389,4.461,33.472,1.11,'ffcd84'),
        (3.986,-6.266,5.544,1.896,-6.317,9.992,38.637,1.589,'ffecbd'),
        (.623,-10.373,5.652,.013,-8.514,9.128,43.073,1.917,'ffe2ad'),
        (3.562,-7.794,12.417,.46,-6.234,14.363,76.718,3.476,'ffd28f'),
        (4.837,1.417,8.791,1.176,1.213,10.117,32.961,2.133,'ffe9ae'),
        (3.241,-1.819,10.359,.237,1.437,11.261,67.313,3.128,'ffd47c'),
        (10.481,-3.437,13.691,3.671,-.546,8.136,121.467,7.357,'91b1ff')]:
    lamp('Катедрала',xyz(*church(u,v),h),power,r,tint,xyz(*church(x,y),z))
for u in [-4.091,4.091]:
    for v in [nave-4.074,nave+4.074]:
        lamp('Купол',xyz(*church(u+1.94,v-.691),7.16),9.85,1.416,'ffdf99',
             xyz(*church(u,v),8.426))
for s in [-1,1]:
    lamp('Фонтан',xyz(s*1.823,-34.638,.68),4.053,.367,'89c8fe')
    lamp('Зала',xyz(*plane(hall_x,hall_y,hall_angle,s*1.96,-5.17),.594),
         15.177,1.433,'ffcc83',xyz(*plane(hall_x,hall_y,hall_angle,s*2.244,-3.097),3.825))


for u,v in [(0,tower),(0,nave)]:
    height=14.119 if v<0 else 11.383
    lamp('Позлата',xyz(*church(u+4.497,v-2.089),height+2.573),75.461,3.266,
         'ffd575',xyz(*church(u+.963,v-.541),height))
for i in range(9):
    lamp('Площад • алея',xyz(-3.451+.816*i,-11.777,.391),.577,.178,'ffcf85')
lamp('Гара',xyz(19.026,27.793,3.244),6.783,.777,'ffddb7',xyz(19.657,30.438,3.116))
lamp('Тролейбус',xyz(*plane(bus_x,bus_y,bus_angle,.15,-.631),bus_z+.802),.923,.344,'ffc479')

