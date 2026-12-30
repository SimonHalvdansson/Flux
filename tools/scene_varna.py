"""Varna • Успение Богородично and the Black Sea.

Looking across the south porch towards the port. One source metre is
roughly .342 here. Four onion cupolas and a hemispherical central dome
sit on the crossing, with the higher belfry over the west door.

The pedestrian street leads in from the lower edge on an evening in
August: cafés under parasols and strings of bulbs, a carousel, flower and
book stalls. A market fills the square below the clock tower. Its houses
turn towards the viewer, with vines, washing and sunflowers in the yards
behind. The City Garden is open lawn, trees stand in small groups.
"""
from math import cos, sin, atan2, radians, pi, tau, sqrt, exp, hypot
from random import Random

from city_districts import District, ridge
from city_plots import fit_plot
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import Batch, TreeSpan, aim_camera, color, foliage, material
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
                p.block(.739*j,a-.161,3.178,.041,.073,2.381,copper)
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
    h=cape(x,y)
    return xyz(x,y,sea-.141+f*(h+.141 if h>0 else 0.))  # the bed lies below the water, not in it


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


group('21  •  Липи, хора и чадъри')
# Trees: a spray of small leaves at the end of every branch, the light ones on
# top. The last tints are blossoms and grapes.
leaf_tints=['4b7537','6c9c46','91b854','b4cd68','d0dc84','43693f','618d53','87a968',
            '2d4f39','406d47','638f5b','557a35','7f9f45','a6bd5c',
            'd8432f','f2a33c','f8efd8','8f6fc2','e98aa6','f5d352','6b3b66','5a3a22']


def leaf_tone(tone):
    """The leaves let more of the low sun through than those of the kit."""
    m=foliage('Липа • '+tone,tone)
    for node in m.node_tree.nodes:
        if node.type=='MIX_SHADER':
            node.inputs[0].default_value=.47
    return m


greenery=Batch([leaf_tone(h) for h in leaf_tints])
boughs,wood=city_parts(),Random(3119)
linden_tint,plane_tint,chestnut_tint,far_tint,cypress_tint,vine_tint=(0,1,2,3),(1,2,3,4),(5,6,1,2),(5,6,7,2),(8,9,9,10),(11,12,13,3)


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
    """A broad crown of separate clouds on a forked trunk."""
    row=TreeSpan(x,d,z,greenery,boughs)
    boughs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,bark,.017*h,7 if ends>30 else 5)
    for j in range(ends):
        t,a=(j+.5)/ends,2.4*j+wood.uniform(-.2,.2)
        w=wide*h*.35*sin(pi*(.2+.72*t))*(1. if j%3 else .5)*wood.uniform(.9,1.1)
        c=x+w*cos(a),d+w*sin(a),z+h*(low+.05+(.84-low)*t)
        if j%3==1:
            boughs.tube((x,d,z+(low+.04)*h),c,.012*h,bark,.003*h,4 if ends>30 else 3)
        spray(xyz(*c),.125*h*wide**.5*(46/ends)**.2,.1*h*(46/ends)**.2,tint,n,(.045*h+.09)*(58/ends)**.42)
    inner(x,d,z,h,.27*wide,low+.06,.84,round(1.5*ends),tint,.052*h*(58/ends)**.3)
    row.finish()


def linden(x,d,z,h,spread=1.,twigs=False):
    """A street tree seen from afar."""
    tree(x,d,z,h,far_tint,.8*spread,14,8,.36)


def cypress(x,d,z,h):
    row=TreeSpan(x,d,z,greenery,boughs)
    r=wood.uniform(.088,.108)*h
    boughs.vertical(x,d,z-.05,z+.8*h,.2*r,'Bark',.07*r,n=5)
    for i in range(110):
        t,a=(i+.31)/110,i*2.399+wood.uniform(-.2,.2)
        k=(.6+.45*sin((t+.09)*pi))*(1-.876*t*t)*wood.uniform(.78,1.16)
        base,out,side=xyz(x,d,z+(.05+t*.88)*h),xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        end=base+out*r*k+up*h*(.098-.031*t)
        v=side*r*k*.6
        mid=base.lerp(end,.744)-up*.037*h
        tone=wood.choice(cypress_tint)
        greenery.face([base,mid+v,end,mid-v],tone)
        for j in (-1,1):
            core=mid+j*v*.511
            tip=core+out*k*r*.341+up*wood.uniform(.047,.139)*h
            greenery.face([core,core+v*.49+up*h*.047,tip,core-v*.49+up*h*.047],wood.choice(cypress_tint))
    row.finish()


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
    """Three blades and two heads turned to the viewer."""
    for k in range(3):
        a=wood.uniform(0,pi)
        s=xyz(cos(a),sin(a),0)
        tip=p+up*h*wood.uniform(.7,1.)+s*h*wood.uniform(-.4,.4)
        greenery.face([p-s*.016,p.lerp(tip,.55)+s*.03,tip,p.lerp(tip,.55)-s*.03],wood.choice((1,2,3,12)))
    for k in range(2):
        q=p+up*h*wood.uniform(.8,1.12)+xyz(wood.uniform(-.06,.06),wood.uniform(-.05,.05),0)
        s,t=xyz(wood.uniform(.036,.056),0,0),xyz(0,.024,wood.uniform(.036,.056))
        greenery.face([q-s,q-t,q+s,q+t],bloom)


def sunflowers(x0,x1,d,count):
    row=TreeSpan((x0+x1)/2,d,0,greenery,boughs)
    for k in range(count):
        x,y,h=x0+(x1-x0)*(k+wood.uniform(.2,.8))/count,d+wood.uniform(-.25,.25),wood.uniform(.62,.95)
        boughs.tube((x,y,0),(x,y,h),.014,'557a35',n=3)
        p,q=xyz(x,y-.05,h),xyz(1,0,0)
        t=xyz(0,.45,.89)
        for r,tint,out in ((.12,19,0.),(.055,21,.012)):
            greenery.face([p-xyz(0,out,0)+q*r*cos(i*tau/8)+t*r*sin(i*tau/8) for i in range(8)],tint)
        spray(xyz(x,y,.5*h),.15,.24,vine_tint,4,.2)
    row.finish()


def flowerbed(x,d,z,a0,b0,turn,count,blooms,high=.2):
    """Drifts of one colour each in an oval bed."""
    row=TreeSpan(x,d,z,greenery)
    for i in range(count):
        r,t=sqrt(wood.random()),wood.uniform(0,tau)
        u,v=a0*r*cos(t),b0*r*sin(t)
        flower(xyz(*plane(x,d,turn,u,v),z),high*wood.uniform(.7,1.2),blooms[int((sin(1.7*u+x)+sin(2.3*v+.8*u+d)+2)*1.6)%len(blooms)])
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
    g.vertical(0,0,0,.17,.017,iron,n=5)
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


def bench(f,u,v,a,count=2,l=.72):
    """A park bench looking along +u."""
    g=Nook(f,u,v,0,a)
    g.block(0,0,.093,.13,l,.018,'8a5a35')
    g.block(-.075,0,.175,.018,l,.075,'80502f')
    for s in (-1,1):
        g.block(-.02,.4*l*s,.042,.12,.024,.084,iron)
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


def gull(f,u,v,w,a=0.,k=1.):
    """A yellow-legged gull on a ridge or a lamp."""
    g=Nook(f,u,v,w,a,k)
    g.tube((-.12,0,.12),(.05,0,.15),.055,'fbf8f0',.065,n=6)
    g.tube((.05,0,.15),(.1,0,.18),.065,'fbf8f0',.04,n=6)
    g.block(-.07,0,.185,.2,.1,.03,'98a3ae')
    g.block(-.2,0,.165,.09,.05,.02,'2b2d33')
    g.tube((.085,0,.17),(.125,0,.265),.036,'fbf8f0',.042,n=5)
    g.tube((.155,0,.262),(.22,0,.247),.014,'eaa22e',.005,n=4)
    for s in (-1,1):
        g.tube((0,.025*s,0),(0,.025*s,.1),.008,'e8b23a',n=3)


surface('Крушка','ffd788',.24,.297,('ffa53c',(6.31,5.12,4.47),.0),2.3)
spark='Крушка'


def bulbs(f,p,q,count,sag):
    """A string of bulbs that glow at night."""
    last=p
    for k in range(1,count+1):
        t=k/count
        now=tuple(i+(j-i)*t for i,j in zip(p,q))
        now=(*now[:2],now[2]-4*sag*t*(1-t))
        f.tube(last,now,.007,iron,n=3)
        if k<count:
            lathe(f,now[0],now[1],[(now[2]-.075,.014),(now[2]-.04,.038),(now[2]-.005,.014)],spark,5)
        last=now


def lantern(x,d,z,h=1.75,power=0.):
    """A six-sided lantern on a slender post."""
    b=city_parts()
    lathe(b,0,0,[(0,.055*h),(.06*h,.05*h),(.07*h,.03*h),(.2*h,.024*h),(.22*h,.016*h),(.77*h,.013*h),(.785*h,.045*h),(.8*h,.045*h)],iron,6)
    lathe(b,0,0,[(.795*h,.044*h),(.925*h,.076*h)],'opal',6)
    lathe(b,0,0,[(.92*h,.09*h),(.935*h,.088*h),(.975*h,.026*h),(1.*h,.01*h)],iron,6)
    b.draw('Фенер',x,d,z)
    if power:
        lamp('Фенер',xyz(x,d,z+.84*h),power,h*.123,'ffc57f')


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
            linden(u-.318*w,lane,street(lane),rnd(1.831,3.267),.945)
        if j<=1 and roll()<.571:
            linden(u+.329*w,lane,street(lane),rnd(1.664,2.926),1.016)
for i in range(40):
    x=i*2.16-42.312
    if abs(x)<5.736:
        continue
    linden(x,9.174,.005,rnd(2.441,4.723),rnd(.941,1.324))
    if x<10.242 or x>24.316:
        linden(x+.692,37.161,street(37.161),rnd(2.115,3.023),1.193)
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
    return H,rise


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
            h,spread=rnd(2.977,3.861),rnd(1.087,1.354)
            if i%3==(1 if k else 2):                      # keep the façades and shops in view
                linden(x,d,.009,.86*h,spread)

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
        spread=rnd(1.113,1.476)
        if i in ((4,9,12) if s<0 else (3,8,13)):
            tree(x,y,.001,.8*h,linden_tint if i%2 else chestnut_tint,.92*spread,30,9)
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
        linden(x,y,street(y),rnd(3.675,5.271),1.45)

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
        if abs(x-4.577)<2.381 or abs(x+13.619)<2.361 or abs(x+1.041)<3.276 or s<0 and abs(x-17.2)<3.4:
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
            h,spread=rnd(2.858,4.177),rnd(1.21,1.487)
            if abs(tx)>10 and j%3==(0 if s>0 else 1):
                tree(tx,avenue(tx)+3.878*s,.073,.84*h,linden_tint,.85*spread,24,9,.36)

# Two old trolleybuses with separate poles, wheel wells and a little
# destination blind. The thin copper wires follow the bend of the avenue.
wire_z=2.245


def contact_wire(x,s):
    return x,avenue(x)-1.176+.266*s,wire_z


def trolleybus(x0,body,band):
    y0,z0=avenue(x0)-1.176,.028
    turn=atan2(avenue(x0+1.362)-avenue(x0-1.332),2.694)
    contact=x0-2.333*cos(turn)
    p=city_parts()
    p.block(0,0,.666,4.217,1.017,.966,body)
    p.block(0,0,.429,4.246,1.039,.324,band)
    p.block(0,0,1.164,4.311,1.137,.113,alabaster)
    p.block(.41,0,1.271,1.346,.787,.124,tin)
    for s in [-1,1]:
        p.block(0,.518*s,.634,4.187,.052,.074,band)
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
        q=plane(0,0,-turn,u-x0,v-y0)
        p.tube((.163,s*.237,1.277),(*q,z-z0-.031),.024,iron,n=5)
        p.vertical(*q,z-z0-.063,z-z0,.044,copper,n=6)
    p.block(2.173,0,1.038,.034,.614,.097,glow)
    p.draw('Тролейбус',x0,y0,z0,turn)
    return contact


contacts=[trolleybus(-.317,white,'2f7095'),trolleybus(17.2,'f7e6c2','b8402f')]


p=city_parts()
supports=[-27.121+6.635*j for j in range(10)]
wire_x=sorted(contacts+supports+[-33.167+1.372*j for j in range(52)])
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
# The round square of the fountain. Low steps carry the basin.
p=city_parts()
for r,h,m in [(5.05,.07,granite),(4.74,.15,ivory),(4.3,.24,granite),(4.12,.33,ivory),(3.52,.374,slate),(3.33,.424,blue)]:
    p.vertical(0,-34.637,h-.331,h,r,m,n=52)
p.draw('Фонтан • стъпала',0,0,.002)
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

surface('Трева','a6bd5f',.9,texture=('759544',(.9,1.1,1.),.02))
surface('Ливада','bccb74',.9,texture=('8fae55',(1.7,1.3,1.),.02))
surface('Светла плоча','e6cda9',.86,texture=('cfb28c',(2.1,1.7,2.),.01))
surface('Паваж','cdb092',.88,texture=('ab8d70',(3.1,2.7,2.),.02))
surface('Пръст','8d6546',.95,texture=('6b4a33',(3.,3.,3.),.03))
surface('Плаж','efd7a6',.95,texture=('dcbf8a',(2.,2.,2.),.02))
turf,meadow,flag,setts,soil,beach='Трева','Ливада','Светла плоча','Паваж','Пръст','Плаж'
busy=[]                                                   # built or planted places: x, d, radius
lay=Random(4181)


def free(x,d,r=.3):
    return all(hypot(x-u,d-v)>r+s for u,v,s in busy)


def carpet(q,f,z,m,nu=12,nv=5):
    """A patch painted on the paving. f maps the unit square to the ground."""
    for i in range(nu):
        for j in range(nv):
            q.face([(*f((i+a)/nu,(j+b)/nv),z) for a,b in ((0,0),(1,0),(1,1),(0,1))],m)


def oval(q,x,d,a0,b0,z,m,turn=0.,rough=0.,n=40):
    q.face([(*plane(x,d,turn,a0*r*cos(t),b0*r*sin(t)),z) for t in (tau*k/n for k in range(n))
            for r in (1.+rough*(sin(3*t+x)+.6*sin(5*t+d)),)],m)


def lawn_at(side,x0,x1,low,high=None):
    """The unit square laid between two walks. The round square bites into it."""
    def f(u,v):
        def level(x):
            return low+((avenue(x)-4.8 if high is None else high)-low)*v
        a=max(x0,sqrt(max(0.,102.-(level(side*x0)+34.637)**2)))
        x=side*(a+(x1-a)*(u if side>0 else 1-u))
        return x,level(x)
    return f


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


p=city_parts()
for side,x0,x1,low,high in [(1,3.2,17.2,-32.6,None),(1,18.9,41.,-32.6,None),(1,6.6,16.2,-46.3,-36.7),(1,17.9,41.,-46.3,-36.7),
                            (-1,3.2,12.5,-32.6,None),(-1,14.2,36.,-32.6,None),(-1,24.8,36.,-46.3,-36.7)]:
    carpet(p,lawn_at(side,x0,x1,low,high),.012,turf,16,6)
for x,d,a0,b0,t in [(25.6,-27.2,5.,2.3,.1),(9.7,-26.3,3.4,2.,-.1),(30.2,-41.8,3.2,2.6,.2),(-28.6,-27.,4.6,2.5,-.1),(-30.6,-41.,3.6,2.8,.3)]:
    oval(p,x,d,a0,b0,.0165,meadow,t,.05)
oval(p,0,-34.637,9.5,9.5,.006,flag,n=64)
for r,z,m in [(8.7,.0102,granite),(8.35,.0142,flag),(6.5,.0182,granite),(6.2,.0222,setts)]:
    oval(p,0,-34.637,r,r,z,m,n=64)
for k in range(16):                                       # spokes between the two rings
    t=tau*(k+.5)/16
    p.face([(r*cos(t)-s*.09*sin(t),-34.637+r*sin(t)+s*.09*cos(t),.0262) for r,s in ((6.5,-1),(8.35,-1),(8.35,1),(6.5,1))],granite)
oval(p,24.4,-41.4,4.7,3.3,.0205,beach,.05,.04)            # playground
oval(p,11.3,-41.6,3.5,2.6,.0205,flag,0,.03)               # chess corner
p.draw('Ground cover • градина',0,0,0)
busy.extend([(0,-34.637,5.3),(-16.75,-39.6,6.),(-20.6,-38.9,4.),(-12.5,-40.3,4.),(-8.66,-43.1,2.6),(24.4,-41.4,4.2),(11.3,-41.6,3.)])

# Rose beds follow the round square, drifts of summer flowers lie in the grass.
for s,e in [(1,1),(1,-1),(-1,1)]:
    for r,count in ((10.75,150),(11.5,130)):
        row=TreeSpan(s*7.6,-34.637+e*7.6,0,greenery)
        for k in range(count):
            t=.36+.86*(k+wood.random())/count
            q=r+wood.uniform(-.3,.3)
            flower(xyz(s*q*cos(t),-34.637+e*q*sin(t),0),wood.uniform(.2,.32),(14,18,16,15,19,14)[int(t*9+s+e)%6])
        row.finish()
for x,d,a0,b0,t,n,tones in [(14.2,-29.2,2.1,.8,.2,110,(15,19,14)),(21.8,-24.6,2.4,.7,.1,110,(18,16,17)),(29.8,-30.6,2.6,.7,0.,110,(14,16,15)),
                            (31.4,-23.9,1.9,.8,.1,80,(17,18,19)),(20.4,-45.2,1.9,.55,0.,70,(19,15,14)),(28.6,-45.4,2.4,.55,0.,90,(18,14,16)),
                            (-26.5,-23.8,2.6,.8,-.1,110,(14,15,19)),(-30.5,-30.8,2.4,.7,0.,90,(17,16,18)),(-28.,-45.3,2.4,.55,0.,90,(15,18,16))]:
    flowerbed(x,d,0,a0,b0,t,n,tones,.26)
    busy.append((x,d,a0*.8))

f=city_parts()
for k in range(12):                                       # benches look at the water
    t=tau*(k+.5)/12
    if abs(cos(t))>.3 and abs(sin(t))>.2:
        x,d=9.05*cos(t),-34.637+9.05*sin(t)
        bench(f,x,d,t+pi,folk.choice([1,2,2,0]))
        busy.append((x,d,.6))
for k in range(17):                                       # others sit on the step of the basin
    t=tau*k/17+folk.uniform(-.1,.1)
    person(f,4.52*cos(t),-34.637+4.52*sin(t),.152,t,'sit')
for x,d,a,n,k in [(24.,-27.6,.3,3,1),(27.4,-26.6,-.2,2,0),(21.8,-29.4,.1,4,0),(29.8,-27.9,.5,3,1),(9.2,-26.8,0.,3,0),(12.2,-25.1,.4,2,1),
                  (31.6,-41.,.2,3,1),(29.2,-43.2,-.3,2,0),(33.2,-26.4,.1,3,0),(-26.8,-27.2,.2,3,1),(-30.,-26.2,-.3,2,0),(-24.,-29.6,.1,3,0),
                  (-29.4,-41.8,.3,4,0),(-32.2,-39.6,0.,2,1),(-27.2,-39.,-.2,2,0),(6.,-24.2,.2,2,0),(-6.4,-24.4,-.2,2,1)]:
    picnic(f,x,d,a,n,k)
for k,(x,d,a) in enumerate([(9.6,-40.6,.2),(12.6,-40.4,-.1),(10.2,-42.8,.1),(13.2,-42.7,-.3)]):      # chess in the shade
    g=Nook(f,x,d,.02,a)
    g.block(0,0,.09,.2,.2,.17,granite)
    g.block(0,0,.185,.34,.34,.02,ivory)
    for i in range(4):
        g.block(-.12+.08*i,(-1)**i*.04,.1965,.075,.075,.004,iron)
        g.vertical(-.11+.07*i,.06*(-1)**(i//2),.198,.235,.016,white if i%2 else iron,.006,n=5)
    for s in (-1,1):
        g.block(.33*s,0,.05,.15,.17,.1,granite)
        person(g,.33*s,0,.02,pi/2*(1+s),'chair')
    for i in range((3,1,2,2)[k]):
        t=.8+i*.85+k
        person(g,.62*cos(t),.55*sin(t),0,t+pi)
g=Nook(f,24.4,-41.4,.02,.05)                              # playground
for x in (-1.9,-.5):
    for s in (-1,1):
        g.tube((x,.45*s,0),(x,0,.98),.024,'c8402f',n=5)
g.tube((-1.95,0,.97),(-.45,0,.97),.024,'c8402f',n=5)
for k,(x,q) in enumerate(((-1.5,.18),(-.92,-.2))):
    for s in (-.07,.07):
        g.tube((x+s,0,.96),(x+s,q,.3),.007,iron,n=3)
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
for k in range(4):
    g.tube((.5-.05*k,-.17,.13+.12*k),(.5-.05*k,.17,.13+.12*k),.014,iron,n=4)
g.tube((-.55,-1.15,.12),(.75,-1.3,.42),.035,'e9b44c',n=5)                 # seesaw
g.vertical(.1,-1.22,0,.27,.04,iron,n=5)
child(g,-.5,-1.15,.1,0,'chair')
child(g,.68,-1.29,.38,pi,'chair')
for u,v,a in ((1.45,.6,2.),(.2,.9,-1.),(-1.2,-1.,.6),(2.3,-.5,2.6),(-2.4,.9,0.),(1.4,-1.,1.2)):
    child(g,u,v,0,a,folk.choice(['walk','stand']))
for u,v,a in ((-2.9,-.6,.2),(2.7,.7,3.),(-.2,1.7,-1.6)):
    person(g,u,v,0,a)
bench(f,19.6,-40.2,-.2,2)
bench(f,19.4,-42.6,.2,1)
for x in (-26.4,-28.6,-30.8,-33.):                        # rose arches over the walk
    g=Nook(f,x,-34.65,0,0,1.)
    row=TreeSpan(x,-34.65,0,greenery)
    for u in (-.3,.3):
        for v in (-1.05,1.05):
            g.tube((u,v,0),(u,v,1.),.022,white,n=5)
        for i in range(8):
            t,q=pi*i/8,pi*(i+1)/8
            g.tube((u,-1.05*cos(t),1.+.75*sin(t)),(u,-1.05*cos(q),1.+.75*sin(q)),.022,white,n=4)
    for i in range(20):
        t=-.35+(pi+.7)*i/19
        c=xyz(x,-34.65-1.05*cos(max(0,min(pi,t))),1.+.8*sin(max(0,min(pi,t)))+(1.7*min(0,t) if t<pi/2 else 1.7*min(0,pi-t)))
        spray(c,.3,.16,(0,1,2,3),6,.19)
        for j in range(3):
            e=c+xyz(wood.uniform(-.34,.34),wood.uniform(-.12,.02),wood.uniform(-.05,.2))
            greenery.face([e-xyz(.055,0,0),e-xyz(0,.02,.05),e+xyz(.055,0,0),e+xyz(0,.02,.05)],18 if i%2 else 14)
    row.finish()
f.draw('Градина • гости',0,0,0)


def bookstall(f,x,d,a,m):
    """A white pavilion of the book fair, open towards the walk at -v."""
    g=Nook(f,x,d,0,a)
    for u in (-.62,.62):
        for v in (-.36,.36):
            g.tube((u,v,0),(u,v,.72),.014,'9aa3a8',n=4)
    rings(g,[[(u*k,v*k,z) for u,v in ((-.72,-.46),(.72,-.46),(.72,.46),(-.72,.46))] for z,k in ((.64,1.),(.74,1.),(1.02,.07))],'fdf8ec')
    g.block(0,-.468,.69,1.42,.012,.075,m)
    g.block(0,.35,.36,1.2,.03,.62,'c9b79a')
    for j in range(2):                                    # full shelves and a table of spines
        for k in range(11):
            h=folk.uniform(.12,.17)
            g.block(-.52+.104*k,.31,.27+.21*j+.5*h,.085,.07,h,folk.choice(TOPS))
        g.block(0,.3,.262+.21*j,1.18,.1,.012,'8a5a35')
    g.block(0,-.22,.11,1.24,.34,.22,m)
    for k in range(9):
        for j in range(2):
            g.block(-.52+.13*k,-.3+.15*j,.232,.1,.12,.022+.01*((k*3+j)%3),folk.choice(TOPS))
    g.block(0,.1,.62,.9,.03,.022,bulb)
    person(g,folk.uniform(-.4,.4),.12,0,-pi/2,'reach')
    busy.append((x,d,1.))


f=city_parts()
for k in range(8):                                        # the alley of books, on the walk through the garden
    x=11.9+2.62*k
    bookstall(f,x,-33.25,folk.uniform(-.04,.04),('2f6d9a','8a3350','2f7a5c','b8402f')[k%4])
    for i in range(folk.choice([1,2,2,3])):
        person(f,x+folk.uniform(-.75,.75),-34.35+folk.uniform(-.15,.1),0,pi/2+folk.uniform(-.4,.4),'reach')
f.draw('Алея на книгата',0,0,0)

group('19  •  Пазарът и главната улица')
city_pantiles('Керемиди • нови','dd7445','b04c2b')
city_pantiles('Керемиди • стари','c56a48','8b4730')
city_pantiles('Керемиди • светли','e79a6b','c26a47')
city_pantiles('Керемиди • тъмни','ab573f','733a2c')
tiles=['Керемиди • нови','Керемиди • стари','Керемиди • светли','Керемиди • тъмни']


def middle(d):
    """Centre line of the pedestrian street, a slight bend to the left."""
    return -1.2*sin(pi*max(0.,min(1.,(-d-43.)/57.)))


def reach(d):
    """Half its width. The rows of houses open towards the viewer."""
    return 5.2+.055*max(0.,-d-47.)


surface('Настилка','cfad89',.9,texture=('b08d6b',(1.7,2.1,2.),.02))
p=city_parts()
carpet(p,lambda u,v:(-42.+86.*u,-106.+59.4*v),.0032,'Настилка',20,16)                    # a warmer stone in the lanes
carpet(p,lambda u,v:(-27.6+20.4*u,-58.4+11.2*v),.0075,setts,10,6)                      # market
carpet(p,lambda u,v:(7.4+20.*u,-58.2+10.9*v),.0075,flag,10,6)                             # café square
for k in range(23):                                       # the street: a field of pale slabs between two dark bands
    a,b=-46.6-2.6*k,-46.6-2.6*(k+1)
    ma,mb=middle(a),middle(b)
    p.face([(mb-2.75,b,.0076),(mb+2.75,b,.0076),(ma+2.75,a,.0076),(ma-2.75,a,.0076)],flag)
    for s in (-1,1):
        p.face([(mb+2.6*s-.13,b,.0116),(mb+2.6*s+.13,b,.0116),(ma+2.6*s+.13,a,.0116),(ma+2.6*s-.13,a,.0116)],granite)
    p.face([(mb-2.6,b-.09,.0156),(mb+2.6,b-.09,.0156),(mb+2.6,b+.09,.0156),(mb-2.6,b+.09,.0156)],granite)
    m,d=(ma+mb)/2,(a+b)/2
    p.face([(m-.95,d,.0196),(m,d-.95,.0196),(m+.95,d,.0196),(m,d+.95,.0196)],granite if k%2 else setts)
# A wind rose where the street meets the square, as befits a port.
x0,d0=-.6,-52.4
for r,z,m in [(3.7,.023,granite),(3.4,.0272,flag),(2.5,.0314,setts),(2.3,.0356,flag)]:
    oval(p,x0,d0,r,r,z,m,n=56)
for k in range(16):
    t,r=tau*k/16+pi/2,(3.3,1.5,2.4,1.5)[k%4]
    for s,m in ((-1,'b4553a' if k%4 else '8f3a2c'),(1,'f8efdf' if k%4 else 'd9b45a')):
        z=.0398+(.0042 if not k%2 else 0)+(.0042 if not k%4 else 0)
        q=t+s*pi/16
        p.face([(x0,d0,z),(x0+.62*cos(q),d0+.62*sin(q),z),(x0+r*cos(t),d0+r*sin(t),z)][::s],m)
p.draw('Ground cover • главната',0,0,0)

PRODUCE=['c8321f','d9482b','e8a02c','f0c63c','6f9a3a','8fb84e','5b2f58','d9742c','3f7a3a','f3e2b0','a83a4a']


def stall(f,x,d,a,kind=0):
    """A market stall: striped awning, crates with heaps of fruit, the seller behind them."""
    g=Nook(f,x,d,0,a)
    m,s=folk.choice(CLOTHS)
    l=1.2
    for u in (-.5,.5):
        g.tube((u*l,-.42,0),(u*l,-.42,.52),.013,'8f979c',n=4)
        g.tube((u*l,.34,0),(u*l,.34,.66),.013,'8f979c',n=4)
    for k in range(8):
        u,v=(-.54+1.08*k/8)*l,(-.54+1.08*(k+1)/8)*l
        c=s if k%2 else m
        g.face([(u,-.56,.52),(v,-.56,.52),(v,.36,.72),(u,.36,.72)],c)
        g.face([(u,-.56,.45),(v,-.56,.45),(v,-.56,.52),(u,-.56,.52)],c)
    g.block(0,-.12,.08,.98*l,.44,.16,folk.choice(['f4ead6','8a3350','35528a','3e6a54','c9b79a']))
    if kind==2:                                           # lace, jars of honey and rose oil
        for k in range(7):
            h=folk.uniform(.06,.12)
            lathe(g,(-.42+.14*k)*l,-.2+.1*(k%2),[(.16,.035),(.16+h,.035),(.17+h,.02)],folk.choice(['e8a02c','b8562a','e58a9a','f4ead6','8a3350']),6)
        g.block(.0,-.348,.1,.8*l,.012,.13,'fffaf0')
    else:
        for k in range(5):
            u=(-.4+.2*k)*l
            t=folk.choice(PRODUCE)
            for j in (0,1):
                g.block(u,-.27+.2*j,.19+.05*j,.21,.18,.06,'b98a52')
                lathe(g,u,-.27+.2*j,[(.21+.05*j,.095),(.255+.05*j,.08),(.29+.05*j,.03)],t if j==0 else folk.choice(PRODUCE),6)
        for k in range(folk.choice([0,1,2])):             # melons and sacks in front
            u=folk.uniform(-.5,.5)*l
            lathe(g,u,-.5,[(0,.06),(.06,.1),(.13,.07),(.16,.02)],folk.choice(['3f7a3a','6f9a3a','c9a36a']),7)
    g.block(0,.0,.55,.6*l,.03,.022,bulb)
    person(g,folk.uniform(-.3,.3),.2,0,-pi/2,'reach')
    busy.append((x,d,1.))


f=city_parts()
for j,d in enumerate((-48.8,-52.4,-56.)):
    x=-26.4+.5*j
    k=0
    while x<-8.6-.5*j:
        if j or x<-9.5:
            stall(f,x,d+folk.uniform(-.12,.12),folk.uniform(-.05,.05),2 if (k+j)%4==3 else 0)
            for i in range(folk.choice([1,2,2,3])):
                person(f,x+folk.uniform(-.75,.75),d-1.05+folk.uniform(-.2,.1),0,pi/2+folk.uniform(-.5,.5),folk.choice(['reach','stand']))
        x+=1.72+(1.05 if k%4==3 else 0)
        k+=1
    for i in range(15):                                   # shoppers in the lanes
        u,v=folk.uniform(-27,-8.6),d-1.85+folk.uniform(-.3,.3)
        person(f,u,v,0,folk.choice([0,pi])+folk.uniform(-.4,.4),'walk')
        if i%4==0:
            child(f,u+.3,v+.1,0,folk.uniform(0,tau),'walk')
for x,d in ((-22.5,-50.6),(-13.4,-54.2)):                 # crates with a cart
    for i in range(5):
        f.block(x+.34*(i%3),d+.2*(i//3),.1+.19*(i//3),.3,.24,.17,'b98a52')
f.draw('Пазар',0,0,0)

# Opposite, a café under young lindens: a kiosk, parasols, bulbs from post to post.
f=city_parts()
g=Nook(f,24.6,-49.6,0,.03,1.)
g.block(0,0,.62,3.6,1.9,1.24,'f3e4c8')
g.block(0,-.97,.28,3.3,.12,.56,'2f7a5c')
g.block(0,-1.02,.57,3.44,.34,.05,'8a5a35')
g.block(0,-.955,.88,3.1,.02,.5,glow)
for k in range(6):
    g.block(-1.4+.56*k,-.985,.88,.05,.05,.52,'fdf8ec')
frieze(g,0,0,[(1.24,3.9,2.2),(1.34,3.9,2.2)],'2f7a5c')
for k in range(12):
    u=-1.95+.325*k
    g.face([(u,-1.85,1.02),(u+.325,-1.85,1.02),(u+.325,-1.0,1.3),(u,-1.0,1.3)],'fdf3e0' if k%2 else 'c8402f')
    g.face([(u,-1.85,.92),(u+.325,-1.85,.92),(u+.325,-1.85,1.02),(u,-1.85,1.02)],'fdf3e0' if k%2 else 'c8402f')
for k in range(3):
    person(g,-1.+k,-.72,.1,-pi/2,'reach',top='fdf8ec')
    person(g,-1.2+1.1*k,-1.4,0,pi/2,'reach')
busy.append((24.6,-49.6,2.2))
sets=[(9.2,-49.3),(11.9,-48.7),(14.6,-49.5),(17.4,-48.6),(20.2,-49.6),(10.4,-52.2),(13.2,-52.),(16.,-52.6),(18.8,-52.),(21.7,-52.7),(24.6,-53.),(9.,-55.4),(11.8,-55.2),(14.7,-55.8),(17.5,-55.1),(20.4,-55.8),(23.3,-55.5),(26.,-55.9)]
for k,(x,d) in enumerate(sets):
    table(f,x,d,folk.uniform(0,1.5),folk.choice([2,3,3,4]))
    if k%4!=3:
        parasol(f,x,d,.95,1.22,*(('fdf6e4','e9d8b4'),('c8402f','fff1dc'))[k%3==1])
    busy.append((x,d,.8))
for x,d,a in ((12.6,-50.4,.3),(18.4,-50.7,2.8),(15.4,-54.2,.1),(22.5,-51.,-2.)):
    person(f,x,d,0,a,'walk',top='fdf8ec',legs='2b2d33')   # waiters
for k in range(9):                                        # planters round the terrace
    x=8.+2.4*k
    f.block(x,-57.5,.16,1.5,.36,.32,'8a5a35')
    busy.append((x,-57.5,.6))
posts=[(7.9,-47.9),(13.2,-47.6),(18.6,-47.8),(26.9,-51.6),(20.4,-57.2),(14.4,-57.),(8.2,-57.2)]
for x,d in posts:
    f.vertical(x,d,0,2.1,.022,iron,n=5)
for (x,d),(u,v) in zip(posts,posts[1:]+posts[:1]):
    bulbs(f,(x,d,2.07),(u,v,2.07),round(hypot(x-u,d-v)*1.7),.16)
bulbs(f,(13.2,-47.6,2.07),(14.4,-57.,2.07),16,.2)
bulbs(f,(18.6,-47.8,2.07),(20.4,-57.2,2.07),16,.2)
f.draw('Кафене под липите',0,0,0)
for k in range(9):
    x=8.+2.4*k
    row=TreeSpan(x,-57.5,0,greenery)
    for i in range(16):
        flower(xyz(x+wood.uniform(-.68,.68),-57.5+wood.uniform(-.12,.12),.3),wood.uniform(.18,.3),(14,18,16,15,19)[k%5])
    row.finish()

def townhouse(x,d,w,L,a,n,wall,roof,corner=False,bays=5,gulls=1):
    """One of the ornate houses of the street, with gulls on its ridge."""
    H,rise=villa(x,d,0,w,L,a,n,wall,roof,corner,bays)
    q=city_parts()
    for k in range(gulls):
        u=folk.uniform(-.3,.28)*w
        gull(q,u,folk.uniform(-.05,.05),H+rise-.02,folk.uniform(-.8,.8)+(pi if folk.random()<.5 else 0))
    if gulls>1:
        gull(q,w*.294,.236,H+rise+.29,2.6)
    q.draw('Чайки',x,d,0,a)
    busy.append((x,d,.62*w))


def cottage(x,d,w,L,a,h,wall,roof,style='hip',gulls=0,**more):
    """A plain house of the back lanes with shutters and dormers."""
    rise=min(L*.375,1.15)
    city_house(x,d,0,w,L,h,wall,style,a,roof_mat=roof,roof_h=rise,trim_mat=ivory,detail=1,shutters=True,**more)
    q=city_parts()
    for k in range(gulls):
        gull(q,folk.uniform(-.12,.12)*w,0,h+rise-.02,folk.uniform(-.7,.7)+pi*(k%2))
    q.draw('Чайки',x,d,0,a)
    busy.append((x,d,.6*w))


def revival(x,d,w,L,a,wall,roof,gulls=1):
    """A house of the National Revival: stone below, a timbered upper floor that juts out over the street."""
    p=city_parts()
    p.block(0,0,.6,w-.35,L-.3,1.2,stone)
    p.block(0,-.12,1.86,w,L+.1,1.34,wall)
    for z in (1.21,2.5):
        p.block(0,-.12,z,w+.07,L+.17,.075,door)
    y=-.5*L-.17
    n=6
    for j in range(n):
        u=(j-(n-1)/2)*(w-.35)/n
        p.block(u,y-.012,1.88,.5,.05,.82,door)
        p.block(u,y-.04,1.88,.4,.03,.72,(glass,warm,teal)[j%3])
        p.block(u,y-.056,1.88,.03,.02,.72,ivory)
        p.block(u,y-.056,1.93,.4,.02,.03,ivory)
        p.tube((u,-.5*L+.13,.86),(u,y+.03,1.19),.035,door,n=4)
        if j not in (2,3):
            p.block(u,-.5*L+.13,.68,.36,.06,.5,door)
            p.block(u,-.5*L+.105,.68,.27,.03,.4,glass if j%2 else warm)
    p.block(0,-.5*L+.12,.5,.78,.09,1.,door)
    for s in (-1,1):
        p.block(.18*s,-.5*L+.065,.48,.31,.03,.86,'5b3220')
        for j in range(3):                                # the sides, seen from the street
            v=(j-1)*L*.31-.1
            p.block(.5*w*s,v,1.88,.05,.5,.82,door)
            p.block((.5*w+.03)*s,v,1.88,.03,.4,.72,(warm,glass,glass)[j])
            p.block((.5*w+.045)*s,v,1.93,.03,.4,.03,ivory)
    e,o=w+.95,L+1.
    rings(p,[[(u*o1,v*o2-.12,z) for u,v in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))] for z,o1,o2 in ((2.52,e,o),(2.6,e,o),(3.62,max(.1,w-L*.55),.12))],roof)
    p.block(.24*w,.3,3.55,.34,.34,.8,ivory)
    frieze(p,.24*w,.3,[(3.95,.46,.46),(4.1,.06,.06)],roof)
    for k in range(gulls):
        gull(p,-.2*w+.33*k*w,-.12,3.6,folk.uniform(-.6,.6))
    p.draw('Възрожденска къща',x,d,0,a)
    busy.append((x,d,.62*w))


def side(d,s,w,gap=.15):
    """Place for a house of width w on the left (-1) or the right (1) of the street."""
    return middle(d)+s*(reach(d)+.5*w+gap)


def solar(q,w,L,h,rise,u,n):
    """Two rows of panels on the sunny side of a gabled roof."""
    f=lambda t:(-.5*L*(1-t)-.02,h+rise*t+.075)
    for k in range(n):
        for a,b in ((.16,.47),(.51,.82)):
            (y,z),(Y,Z)=f(a),f(b)
            x0,x1=u+.52*k,u+.52*k+.48
            q.face([(x0,y,z),(x1,y,z),(x1,Y,Z),(x0,Y,Z)],glass)
            for c in (0.,.5,1.):
                v,o=y+(Y-y)*c,z+(Z-z)*c+.012
                q.tube((x0,v,o),(x1,v,o),.012,'b9c4cc',n=3)


def adorn(x,d,w,L,a,h,k):
    """A vine up the corner of the wall, a bench by the door, pots and a striped blind."""
    f=city_parts()
    g=Nook(f,x,d,0,a,1.)
    y=-.5*L-.12
    s=1 if k%2 else -1
    row=TreeSpan(x,d,0,greenery,boughs)
    at=lambda u,z:xyz(*plane(x,d,a,u,y-.02),z)
    for i in range(16):
        t=i/15
        u,z=(.47*w,.1+h*.86*t/.55) if t<.55 else (.47*w-(t-.55)*1.05*w,h*.96)
        spray(at(s*u,z),.2,.17,vine_tint,6,.2)
    p,q=plane(x,d,a,s*.47*w,y),plane(x,d,a,s*.05*w,y)
    boughs.tube((*p,0),(*p,.95*h),.03,'Bark',.02,4)
    boughs.tube((*p,.95*h),(*q,.98*h),.02,'Bark',.012,4)
    for i in range(3):
        u=s*(.1-.17*i)*w
        lathe(g,u,y-.28,[(0,.09),(.14,.12),(.17,.13)],('c8573f','2f6d9a','c8573f')[i],7)
        for j in range(5):
            flower(at(u+wood.uniform(-.08,.08),.15)-xyz(0,.26,0),wood.uniform(.16,.26),(14,18,16)[(i+k)%3])
    row.finish()
    bench(g,s*.31*w,y-.3,-pi/2,1+k%2)
    f.draw('Дворове • стени',0,0,0)


T=tiles
townhouse(side(-66.4,-1,5.3),-66.4,5.3,4.7,-.13,3,ivory,T[1],True,gulls=2)
revival(side(-77.6,-1,5.),-77.6,5.,4.4,-.16,white,T[0])
townhouse(side(-88.2,-1,5.6),-88.2,5.6,4.8,-.12,3,rose,T[2],gulls=2)
townhouse(side(-99.5,-1,5.4),-99.5,5.4,4.8,-.1,3,mint,T[1])
townhouse(side(-62.9,1,5.2),-62.9,5.2,4.6,.13,3,lemon,T[0],True,gulls=2)
townhouse(side(-73.9,1,5.4),-73.9,5.4,4.7,.15,2,mint,T[3])
townhouse(side(-84.6,1,5.2),-84.6,5.2,4.7,.12,3,ivory,T[0],gulls=2)
townhouse(side(-95.6,1,5.6),-95.6,5.6,4.8,.1,3,rose,T[1])
revival(-19.4,-82.8,4.9,4.,.1,white,T[2])
adorn(-19.4,-82.8,4.55,3.7,.1,1.1,3)
# The lanes behind, with gardens between them.
for x,d,w,L,a,h,m,r,style,n in [(-27.8,-65.2,5.2,4.3,.08,2.2,sand,0,'hip',0),(-28.6,-76.4,5.,4.4,-.06,2.9,white,3,'hip',1),
                                (-27.4,-87.6,5.4,4.4,.1,2.1,rose,1,'gable',1),(-19.4,-99.4,5.8,4.6,-.05,2.9,ivory,0,'hip',1),(-27.2,-98.6,5.4,4.4,.07,2.2,mint,2,'gable',0),
                                (17.6,-78.4,5.,4.2,-.1,2.1,ivory,1,'gable',1),(24.8,-63.6,5.2,4.4,-.08,2.9,rose,2,'hip',1),(26.,-74.6,5.4,4.4,.06,2.2,sand,0,'hip',0),
                                (25.,-86.,5.,4.4,-.07,2.9,lemon,3,'hip',1),(18.8,-90.6,5.2,4.4,.08,2.2,white,2,'hip',1),(20.,-101.4,5.8,4.6,0.,3.,mint,0,'hip',0),
                                (27.6,-97.2,5.6,4.6,.05,2.2,ivory,1,'gable',0),(32.6,-67.6,5.,4.4,.05,2.2,white,1,'gable',0),(33.4,-79.6,5.2,4.4,-.06,2.9,mint,0,'hip',0),
                                (32.4,-91.4,5.2,4.4,.08,2.2,lemon,2,'hip',0),(38.8,-62.6,5.2,4.4,-.05,2.2,ivory,0,'hip',0),(-35.2,-70.6,5.4,4.4,.05,2.2,ivory,0,'hip',0),(-35.4,-82.,5.4,4.4,-.05,2.9,lemon,1,'hip',0),(-34.6,-93.6,5.4,4.4,0.,2.2,rose,2,'hip',0)]:
    cottage(x,d,w,L,a,h,m,T[r],style,n,floors=2 if h<2.5 else 3,bays=4 if w<5.3 else 5,dormers=2 if h>2.5 else 0)
    if d>-92 and abs(x)<30:
        adorn(x,d,w,L,a,h,round(x*3))
for x,d,w,L,a,h,u,n in ((17.6,-78.4,5.,4.2,-.1,2.1,-2.1,4),(-27.4,-87.6,5.4,4.4,.1,2.1,.2,4)):
    q=city_parts()
    solar(q,w,L,h,min(L*.375,1.15),u,n)
    q.draw('Слънчеви панели',x,d,0,a)

# Yards between the houses: vines on pergolas, washing, beds of tomatoes, a fig tree.
def wall_run(f,points,h=.36):
    """A garden wall of field stone under a course of tiles."""
    for (x,d),(u,v) in zip(points,points[1:]):
        g=Nook(f,(x+u)/2,(d+v)/2,0,atan2(v-d,u-x),1.)
        l=hypot(u-x,v-d)
        g.block(0,0,.5*h,l,.16,h,stone)
        g.block(0,0,h+.03,l+.05,.25,.06,tiles[1])


def washing(f,p,q,count=7,sag=.07):
    """Linen on a line from p to q."""
    a,l=atan2(q[1]-p[1],q[0]-p[0]),hypot(q[0]-p[0],q[1]-p[1])
    g=Nook(f,*p[:2],0,a,1.)
    at=lambda t:p[2]+(q[2]-p[2])*t-4*sag*t*(1-t)
    for k in range(8):
        g.tube((l*k/8,0,at(k/8)),(l*(k+1)/8,0,at((k+1)/8)),.008,'e9e2d2',n=3)
    t=.07
    for k in range(count):
        w,h=folk.choice([(.42,.5),(.3,.34),(.5,.62),(.24,.42),(.34,.3)])
        if t+w/l>.95:
            break
        z=at(t+w/l/2)
        g.block(t*l+.5*w,0,z-.5*h,w,.022,h,folk.choice(['fdfbf4','fdfbf4','e4eef2','7fa6c4','c8573f','f0d08a','a9c3a2','e7b3b0','35528a']))
        t+=(w+.07)/l


def pergola(f,x,d,a,l,b,h=1.12,guests=6):
    """Vines on a frame of beams above a long table."""
    g=Nook(f,x,d,0,a,1.)
    for u in (-.5,0,.5):
        for v in (-.5,.5):
            g.block(u*l,v*b,.5*h,.08,.08,h,'8a5a35')
    for v in (-.5,.5):
        g.block(0,v*b,h+.04,l+.4,.08,.08,'9b6b42')
    for k in range(9):
        g.block((k/8-.5)*(l+.2),0,h+.115,.05,b+.45,.06,'9b6b42')
    g.block(0,0,.3,.66*l,.56,.04,'f7efdc')
    g.block(0,0,.14,.56*l,.1,.28,'8a5a35')
    for k in range(guests):
        s=1 if k%2 else -1
        u=(k//2-(max(1,guests//2)-1)/2)*.62*l/max(1,guests//2)
        g.block(u,.47*s,.13,.24,.2,.02,'7c5233')
        g.block(u,.47*s,.06,.05,.14,.12,'7c5233')
        person(g,u,.47*s,-.0,-s*pi/2,'chair')
    for k in range(3):                                    # bottles and dishes
        g.vertical((k-1)*.2*l,.05*(-1)**k,.32,.42,.03,('3f6b46','b8402f','e8c26a')[k],.018,n=5)
    row=TreeSpan(x,d,0,greenery,boughs)
    n=round(3.6*l*b)
    for k in range(n):
        u,v=(wood.random()-.5)*(l+.3),(wood.random()-.5)*(b+.4)
        spray(xyz(*plane(x,d,a,u,v),h+.2),.42,.12,vine_tint,8,.27)
    for k in range(8):                                    # shoots hang over the edge, with a few grapes
        u=(k/7-.5)*(l+.2)
        spray(xyz(*plane(x,d,a,u,-.5*b-.15),h-.02),.22,.2,vine_tint,5,.22)
        if k%2:
            q=xyz(*plane(x,d,a,u,-.5*b-.2),h-.12)
            for i in range(4):
                e=q+xyz(.05*(i%2),0,-.07*i)
                greenery.face([e-xyz(.055,0,0),e-xyz(0,0,.07),e+xyz(.055,0,0),e+xyz(0,0,.07)],20)
    for s in (-1,1):
        boughs.tube((*plane(x,d,a,.5*l*s,-.5*b),0),(*plane(x,d,a,.5*l*s,-.5*b),h+.1),.035,'Bark',.02,5)
    row.finish()
    busy.append((x,d,.55*l))


def kitchen_garden(f,x,d,a,l,b,rows=4):
    """Dark soil with rows of cabbages, and tomatoes on poles."""
    q=city_parts()
    q.face([(*plane(x,d,a,u*l,v*b),.0245) for u,v in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],soil)
    q.draw('Ground cover • лехи',0,0,0)
    g=Nook(f,x,d,0,a,1.)
    span=TreeSpan(x,d,0,greenery)
    for j in range(rows):
        v=((j+.5)/rows-.5)*b
        n=round(l/.34)
        for k in range(n):
            u=((k+.5)/n-.5)*l
            p=xyz(*plane(x,d,a,u,v),0)
            if j%2:
                g.tube((u,v,0),(u,v,.62),.012,'b98a52',n=3)
                spray(p+up*.32,.11,.24,vine_tint,4,.16)
                for i in range(2):
                    e=p+xyz(wood.uniform(-.1,.1),-.1,wood.uniform(.18,.5))
                    greenery.face([e-xyz(.04,0,0),e-xyz(0,0,.045),e+xyz(.04,0,0),e+xyz(0,0,.045)],14)
            else:
                spray(p+up*.07,.12,.08,(6,7,2,3),3,.17)
    span.finish()
    busy.append((x,d,.5*l))


p=city_parts()                                            # grass in the yards, setts in the lanes
for x,d,a0,b0,t,z,m in [(-20.,-65.6,6.9,6.6,0.,.012,turf),(16.6,-63.4,6.,4.8,0.,.012,turf),(-23.6,-78.,2.6,6.,0.,.012,turf),(-23.4,-92.6,2.6,5.4,0.,.012,turf),
                        (21.6,-75.,2.2,5.6,0.,.012,turf),(21.8,-91.5,2.4,5.2,0.,.012,turf),(29.6,-70.,2.,4.6,0.,.012,turf),(34.4,-53.2,4.6,3.6,0.,.012,turf),(-32.,-66.,2.6,7.,0.,.012,turf),
                        (-15.2,-84.,1.7,12.,0.,.012,setts),(14.4,-82.,1.6,12.,0.,.012,setts),(29.6,-85.,1.7,6.,0.,.012,turf),(-31.8,-86.,1.9,8.,0.,.012,turf)]:
    oval(p,x,d,a0,b0,z,m,t,.05)
carpet(p,lambda u,v:(-19.9+.9*u+.5*sin(5*v),-72.2+13.6*v),.0165,setts,1,12)
carpet(p,lambda u,v:(14.3+.8*u-.4*sin(4*v),-68.2+9.4*v),.0165,setts,1,10)
oval(p,-15.4,-68.9,1.5,1.1,.0165,meadow,.2,.06)
oval(p,-23.6,-65.6,2.2,1.,.0165,meadow,.1,.06)
oval(p,19.6,-65.2,1.9,1.2,.0165,meadow,0.,.06)
p.draw('Ground cover • дворове',0,0,0)

f=city_parts()
wall_run(f,[(-27.2,-59.),(-20.5,-59.05)])
wall_run(f,[(-18.4,-59.05),(-13.6,-59.1),(-13.5,-63.4)])
wall_run(f,[(11.3,-58.7),(13.9,-58.7)])
wall_run(f,[(15.7,-58.7),(21.9,-58.75),(22.1,-61.)])
pergola(f,-23.3,-62.3,.04,4.4,2.3,guests=8)
pergola(f,18.8,-61.2,-.03,4.2,2.2,guests=6)
kitchen_garden(f,-23.4,-69.2,.06,4.2,2.5)
kitchen_garden(f,12.7,-66.6,-.05,2.6,2.,3)
for x,d,h in ((-18.2,-64.4,1.08),(-14.2,-63.6,1.08),(15.7,-65.9,1.08),(19.6,-66.9,1.08)):
    f.vertical(x,d,0,h,.03,'8a5a35',n=5)
washing(f,(-18.2,-64.4,1.06),(-14.2,-63.6,1.06),9)
washing(f,(15.7,-65.9,1.06),(19.6,-66.9,1.06),8)
washing(f,(-13.3,-80.2,2.),(-17.,-81.4,1.8),7,.16)       # across the lanes
washing(f,(11.2,-75.9,1.7),(15.,-77.2,1.8),7,.16)
washing(f,(-13.6,-90.8,2.3),(-16.6,-97.4,2.2),9,.2)
g=Nook(f,-17.6,-69.6,0,.2,1.)                             # a draw well
lathe(g,0,0,[(0,.42),(.42,.4),(.46,.45),(.5,.45)],stone,10)
g.vertical(0,0,.4,.506,.33,'2b3b44',n=10)
for s in (-1,1):
    g.block(.36*s,0,.75,.07,.07,.9,'8a5a35')
g.tube((-.36,0,.92),(.36,0,.92),.05,'9b6b42',n=6)
frieze(g,0,0,[(1.2,1.15,.95),(1.52,1.,.05)],tiles[3])
g=Nook(f,20.9,-64.4,0,0.,1.)                              # a paddling pool
lathe(g,0,0,[(0,.8),(.16,.84),(.2,.82)],'3f8fb0',16)
g.vertical(0,0,.1,.206,.74,'a9d8e4',n=16)
for u,v,a in ((-.2,.1,0.),(.35,-.2,2.)):
    child(g,u,v,.12,a,'sit')
child(g,1.1,.3,0,pi,'stand')
for x,d,a,n in ((-15.1,-66.6,-1.9,2),(-15.4,-75.9,-1.2,2),(13.9,-79.4,-1.7,1),(-26.2,-66.,.2,1)):
    bench(f,x,d,a,n)
for x,d,a,pose in ((-17.4,-65.3,1.6,'reach'),(-21.4,-67.3,-1.7,'reach'),(-19.6,-62.,1.4,'walk'),(-18.4,-69.3,.2,'reach'),(17.2,-66.9,1.7,'reach'),(14.6,-61.5,1.4,'walk'),
                   (12.9,-65.1,-1.5,'reach'),(-15.6,-83.,1.5,'walk'),(-15.,-87.4,-1.6,'walk'),(14.2,-84.6,1.5,'walk'),(14.9,-87.,-1.4,'walk'),(-15.9,-93.4,1.6,'walk')):
    person(f,x,d,0,a,pose)
for x,d,a in ((-20.8,-65.,.4),(-21.3,-65.4,2.2),(-19.4,-66.2,3.),(17.9,-63.6,1.),(18.4,-64.,-2.)):
    child(f,x,d,0,a,'walk')
dog(f,-20.2,-64.4,1.1,'d8c3a0')
dog(f,16.4,-63.8,-.4,'5a4636')
for k in range(7):                                        # hens
    g=Nook(f,-25.4+.5*(k%4),-67.2-.35*(k//2),0,folk.uniform(0,tau),1.)
    g.tube((-.08,0,.09),(.05,0,.1),.05,'f6efe2' if k%3 else 'a8623a',.045,n=5)
    g.tube((.05,0,.12),(.09,0,.18),.025,'f6efe2' if k%3 else 'a8623a',n=4)
    g.block(.1,0,.205,.03,.012,.03,'c8321f')
for x,d,m in ((-14.1,-60.3,'2f6d9a'),(-14.7,-60.1,'c8573f'),(21.4,-60.4,'2f6d9a'),(21.5,-61.2,'c8573f'),(11.7,-60.2,'2f6d9a'),(-26.6,-60.2,'c8573f')):
    lathe(f,x,d,[(0,.13),(.2,.17),(.24,.19)],m,8)         # pots of geraniums
    span=TreeSpan(x,d,0,greenery)
    for k in range(9):
        flower(xyz(x+wood.uniform(-.13,.13),d+wood.uniform(-.13,.13),.2),wood.uniform(.18,.28),(14,18)[k%2])
    span.finish()
f.draw('Дворове',0,0,0)

tree(-15.6,-61.2,0,2.3,vine_tint,1.45,40,9,.2)            # the fig
for x,d,h in ((-26.6,-61.4,4.6),(-25.9,-63.8,3.7),(21.7,-67.6,4.4),(20.9,-68.6,3.5),(-14.1,-71.4,3.9),(13.1,-91.4,3.8)):
    cypress(x,d,0,h)
for x,d,h,tint,w in ((-24.3,-75.2,3.9,linden_tint,1.),(-23.2,-79.6,3.1,plane_tint,1.),(-23.8,-90.,4.1,linden_tint,1.05),(-32.,-71.,4.3,chestnut_tint,1.),(-31.6,-81.5,4.4,linden_tint,1.),
                     (-15.4,-74.4,2.7,plane_tint,.9),(-15.9,-88.4,3.2,linden_tint,.9),(-31.4,-94.,4.2,plane_tint,1.),(12.3,-61.3,2.3,plane_tint,1.1),(21.6,-71.6,3.5,linden_tint,1.),
                     (21.9,-79.4,3.9,plane_tint,1.),(14.6,-72.2,2.8,linden_tint,.9),(14.5,-88.6,3.2,linden_tint,.95),(22.6,-92.4,4.2,chestnut_tint,1.),(29.4,-70.6,4.,linden_tint,1.),(29.6,-84.6,4.3,plane_tint,1.),
                     (-20.6,-76.4,2.6,plane_tint,1.05),(-29.6,-91.6,3.4,plane_tint,1.),(-16.4,-79.8,2.2,vine_tint,1.2),(-24.4,-96.6,4.6,linden_tint,1.),(23.4,-69.6,2.6,plane_tint,1.),(16.2,-86.,2.4,vine_tint,1.2),(22.3,-88.6,3.4,plane_tint,1.),(23.2,-97.6,4.7,linden_tint,1.),(28.8,-92.4,3.6,plane_tint,1.),
                     (28.6,-60.4,3.4,linden_tint,1.),(-31.2,-60.4,3.8,plane_tint,1.),(36.,-73.,4.4,linden_tint,1.),(36.4,-86.,4.2,chestnut_tint,1.)):
    tree(x,d,0,h,tint,w)
for x,d,r,bloom in ((-13.9,-67.4,.5,18),(-25.8,-71.6,.55,None),(-21.4,-72.2,.5,16),(21.9,-63.,.5,14),(11.6,-63.4,.45,18),(-22.6,-83.6,.6,None),(22.4,-83.4,.55,17),(-15.,-79.,.4,14),
                    (14.9,-75.9,.4,18),(28.4,-66.2,.6,16),(-31.4,-66.4,.7,18),(-23.,-87.6,.5,17),(15.1,-92.,.5,14),(-22.8,-75.4,.5,16),(-17.6,-79.6,.4,18),(19.9,-80.6,.45,14),(21.2,-85.4,.5,19),(-25.2,-83.2,.55,18),(-21.9,-89.4,.5,14),(16.6,-74.9,.4,16),(23.8,-81.,.5,None),(29.2,-88.6,.6,16),(-30.4,-88.,.6,None),(-16.2,-91.,.45,16)):
    bush(x,d,0,r,bloom=bloom)
sunflowers(-22.4,-17.2,-86.6,17)
sunflowers(15.4,19.8,-82.2,13)
sunflowers(-26.4,-24.6,-73.2,7)

group('22  •  Вечер на главната')
def on_street(s,off,d):
    """A point off metres inside the row of houses."""
    return middle(d)+s*(reach(d)-off)


def carousel(f,x,d,r=1.75):
    """A small carousel with a striped roof, a mirrored drum and eleven horses."""
    g=Nook(f,x,d,0,.1,1.)
    lathe(g,0,0,[(0,r*1.08),(.13,r*1.08)],'8a3350',28)
    lathe(g,0,0,[(.13,r*1.03),(.18,r*1.03)],'d9b98a',28)
    low,eave,top=.18,1.95,2.95
    for i in range(12):
        a,b=tau*i/12,tau*(i+1)/12
        p,q=(.3*r*cos(a),.3*r*sin(a)),(.3*r*cos(b),.3*r*sin(b))
        g.face([(*p,low),(*q,low),(*q,eave),(*p,eave)],('f5c95a','fdf6e4','c8402f','fdf6e4')[i%4])
    n=24
    e=1.14*r
    for i in range(n):
        a,b,m=tau*i/n,tau*(i+1)/n,tau*(i+.5)/n
        p,q,o=((cos(v),sin(v)) for v in (a,b,m))
        c=('c8402f','fdf6e4')[i%2]
        g.face([(e*p[0],e*p[1],eave+.12),(e*q[0],e*q[1],eave+.12),(.36*r*q[0],.36*r*q[1],eave+.6),(.36*r*p[0],.36*r*p[1],eave+.6)],c)
        g.face([(.36*r*p[0],.36*r*p[1],eave+.6),(.36*r*q[0],.36*r*q[1],eave+.6),(0,0,top)],c)
        g.face([(e*p[0],e*p[1],eave-.04),(e*o[0],e*o[1],eave-.15),(e*q[0],e*q[1],eave-.04),(e*q[0],e*q[1],eave+.12),(e*p[0],e*p[1],eave+.12)],('f5c95a','fdf6e4')[i%2])
        g.face([(e*q[0],e*q[1],eave-.02),(e*p[0],e*p[1],eave-.02),(.3*r*p[0],.3*r*p[1],eave),(.3*r*q[0],.3*r*q[1],eave)],'f7e2b4')
        if i%2:
            lathe(g,e*1.02*p[0],e*1.02*p[1],[(eave+.03,.02),(eave+.08,.05),(eave+.13,.02)],bulb,5)
    lathe(g,0,0,[(top-.05,.09),(top+.05,.11),(top+.13,.03),(top+.3,.02)],gold,8)
    for i in range(11):
        ring,k=(.84,1.) if i%2 else (.58,.9)
        a=tau*i/11
        u,v,z=ring*r*cos(a),ring*r*sin(a),low+.24+.1*sin(2.3*i)
        g.tube((u,v,low),(u,v,eave),.014,gold,n=4)
        h=Nook(g,u,v,z,a+pi/2,1.25*k)
        tone=('fdf8ec','6b3f28','fdf8ec','c98f4c')[i%4]
        h.tube((-.17,0,.1),(.15,0,.12),.066,tone,.07,n=6)
        h.tube((.12,0,.13),(.21,0,.28),.05,tone,.032,n=5)
        h.tube((.18,0,.3),(.31,0,.26),.034,tone,.024,n=5)
        for w in (-.12,.12):
            for s in (-1,1):
                h.tube((w,s*.035,.07),(w+(.08 if w>0 else -.06),s*.035,-.1),.02,tone,.012,n=3)
        h.tube((-.17,0,.13),(-.26,0,.0),.024,'4a3324',.01,n=4)
        h.block(-.01,0,.183,.12,.13,.02,('c8402f','2f6d9a','2f7a5c')[i%3])
        if i%3:
            child(h,-.01,0,.12,0,'chair')
    busy.append((x,d,r*1.25))


def cart(f,x,d,a,m,s):
    """A barrow with a glowing pane under a parasol: corn, ice cream or popcorn."""
    g=Nook(f,x,d,0,a)
    g.block(0,0,.2,.62,.34,.22,m)
    g.block(0,0,.32,.68,.4,.025,'fdf6e4')
    g.block(0,.06,.42,.5,.2,.18,bulb if s else 'e9f1f2')
    g.block(0,.06,.52,.56,.26,.02,m)
    for u in (-.2,.2):
        g.tube((u,-.2,.1),(u,-.17,.1),.1,iron,n=10)
    parasol(g,.34,.12,.5,.92,m,'fdf6e4')
    person(g,.05,.34,0,-pi/2,'reach',top='fdf8ec')
    busy.append((x,d,.8))


f=city_parts()
carousel(f,1.7,-77.2)
cart(f,*(middle(-61.2)+2.1,-61.2),.1,'c8402f',True)
cart(f,*(middle(-70.6)-2.2,-70.6),-.12,'2f6d9a',False)
cart(f,*(middle(-86.4)+2.5,-86.4),.1,'2f7a5c',True)
# The flower seller: buckets on steps under two parasols.
fx,fd=middle(-61.4)-2.7,-61.4
g=Nook(f,fx,fd,0,-.08)
for j in range(3):
    g.block(0,-.32+.22*j,.05+.09*j,1.7,.22,.1+.18*j,'8a5a35')
    for k in range(7):
        lathe(g,-.72+.24*k,-.32+.22*j,[(.1+.18*j,.06),(.24+.18*j,.085)],('8d98a3','2f7a5c','c9b79a')[k%3],7)
parasol(g,-.5,.16,.72,1.25,'2f7a5c','fdf6e4')
parasol(g,.62,.2,.72,1.2,'fdf6e4','e9d8b4')
person(g,.1,.44,0,-pi/2,'reach')
row=TreeSpan(fx,fd,0,greenery)
for j in range(3):
    for k in range(7):
        q=xyz(*plane(fx,fd,-.08,1.3*(-.72+.24*k),1.3*(-.32+.22*j)),1.3*(.2+.18*j))
        for i in range(8):
            flower(q+xyz(wood.uniform(-.1,.1),wood.uniform(-.1,.1),0),wood.uniform(.2,.34),(14,18,15,16,17,19,14)[(k+2*j)%7])
row.finish()
busy.append((fx,fd,1.4))
# Fiddle, accordion and bagpipe in front of a ring of listeners.
mx,md=middle(-66.6)+1.,-66.6
for u,v,a,m in ((-.5,.1,-1.3,'8a5a34'),(0,.25,-1.6,'b8402f'),(.5,.1,-1.9,'e2c79a')):
    person(f,mx+u,md+v,0,a,'reach',top='fdf8ec',legs='3a2a26')
    q=Nook(f,mx+u,md+v,0,a,1.)
    q.block(.13,.02,.36,.09,.2,.14,m)
for k in range(15):
    t=-pi*(.06+.88*k/14)+folk.uniform(-.06,.06)
    r=1.35+.4*(k%2)
    (child if k%5==2 else person)(f,mx+r*cos(t),md+r*sin(t),0,t+pi)
busy.append((mx,md-.5,1.9))
# Painters with their easels.
for k in range(4):
    x,d=middle(-83.)-2.9+.25*(k%2),-81.2-1.15*k
    g=Nook(f,x,d,0,.5)
    for u,v in ((-.13,0),(.13,0),(0,.2)):
        g.tube((u,v,0),(0,.05,.58),.009,'8a5a35',n=3)
    g.block(0,-.005,.36,.3,.02,.26,'fdf8ec')
    g.block(-.04,-.02,.35,.16,.008,.14,folk.choice(TOPS))
    g.block(.07,-.02,.39,.09,.008,.09,folk.choice(TOPS))
    if k%2==0:
        person(g,-.02,-.42,0,pi/2,'chair')
        g.block(-.02,-.42,.05,.14,.14,.1,'7c5233')
    busy.append((x,d,.6))
for k,d in enumerate((-90.2,-92.7,-95.2)):
    bookstall(f,middle(d)-3.1,d,-.35,('8a3350','2f6d9a','b8402f')[k])
    person(f,middle(d)-2.9,d-1.1,0,1.4,'reach')
    person(f,middle(d)-2.2,d-1.,0,1.9,'reach')
# Cafés before the houses, on both sides.
awnings=[('fdf6e4','e9d8b4'),('c8402f','fff1dc'),('2f7a5c','fff1dc'),('2f6d9a','fdf6e4'),('d9932e','fff6e2')]
for s in (-1,1):
    for k in range(17):
        d=-59.4-2.3*k-(.9 if s>0 else 0)
        if s<0 and k in (3,8,13) or s>0 and k in (5,10):  # gaps for doors and lanes
            continue
        for j in range(2 if d<-72 else 1):
            x=on_street(s,1.3+1.75*j,d)
            if not free(x,d+.4*j,.55):
                continue
            table(f,x,d+.4*j,folk.uniform(0,1.5),folk.choice([2,3,3,4,2]))
            busy.append((x,d+.4*j,.75))
            if (k+j)%3!=2:
                parasol(f,x,d+.4*j,.92,1.2,*awnings[((k+1)//4+(2 if s>0 else 0))%5])
for s in (-1,1):                                          # planters between the terraces and the walk
    for k in range(9):
        d=-60.6-4.6*k
        x=on_street(s,2.4 if d>-72 else 4.1,d)
        if free(x,d,.45):
            g=Nook(f,x,d,0,pi/2,1.)
            g.block(0,0,.16,1.3,.34,.32,'8a5a35')
            busy.append((x,d,.5))
            row=TreeSpan(x,d,0,greenery)
            for i in range(14):
                flower(xyz(x+wood.uniform(-.12,.12),d+wood.uniform(-.58,.58),.3),wood.uniform(.18,.3),(14,18,16,15)[k%4])
            row.finish()
# Young lindens, benches and lanterns along the walk.
for s in (-1,1):
    for k,d in enumerate((-58.8,-69.4,-80.4,-91.6)):
        x=middle(d)+s*(3.25 if s<0 else 3.4)
        d+=-1.6 if s>0 else 0
        if free(x,d,.5):
            tree(x,d,0,wood.uniform(2.35,2.75),linden_tint if k%2 else plane_tint,.95,36,9,.36)
            busy.append((x,d,.45))
        if free(x-.1*s,d-1.5,.5):
            bench(f,x-.1*s,d-1.5,pi/2-s*pi/2,2)
            busy.append((x-.1*s,d-1.5,.6))
lights=[]
for k in range(12):
    s=1 if k%2 else -1
    d=-57.2-3.4*k
    x=middle(d)+3.05*s
    if free(x,d,.2):
        lantern(x,d,0,1.9)
        lights.append((x,d))
# Bulbs from house to house.
poles=[]
for k in range(8):
    d=-58.6-5.4*k
    for s in (-1,1):
        x=on_street(s,.35,d-2.7*(s>0))
        f.vertical(x,d-2.7*(s>0),0,2.95,.026,iron,.016,n=5)
        poles.append((x,d-2.7*(s>0),2.92))
for p,q in zip(poles,poles[1:]):
    bulbs(f,p,q,round(hypot(p[0]-q[0],p[1]-q[1])*1.55),.3)
f.draw('Главната',0,0,0)

# People on their evening walk.
f=city_parts()
count=0
while count<175:
    d=folk.uniform(-103,-47.5)
    x=middle(d)+folk.uniform(-1,1)*(reach(d)-2.2 if d<-59 else 6.4)
    if not free(x,d,.18):
        continue
    a=folk.choice([-1,1])*pi/2+folk.uniform(-.35,.35)
    person(f,x,d,0,a,'walk')
    count+=1
    if folk.random()<.5:                                  # in pairs, some with a child
        u=x+.27*(1 if folk.random()<.5 else -1)
        if free(u,d,.1):
            (child if folk.random()<.35 else person)(f,u,d+folk.uniform(-.06,.06),0,a+folk.uniform(-.1,.1),'walk')
for x,d,a,m in ((1.2,-57.2,1.3,'2f7a5c'),(-3.4,-73.6,-1.5,'c8402f'),(3.,-83.2,1.7,'2f6d9a')):
    bicycle(f,x,d,a,m)
for x,d,a,m in ((-.4,-60.1,1.4,'2f2a28'),(-2.4,-78.8,-1.2,'d8c3a0'),(.4,-88.2,1.8,'8a5a34')):
    dog(f,x,d,a,m)
for k in range(24):                                       # round the fountain and on the walks of the garden
    t,r=folk.uniform(0,tau),folk.uniform(5.6,8.)
    person(f,r*cos(t),-34.637+r*sin(t),0,t+pi/2*folk.choice([-1,1]),'walk')
for k in range(26):
    x=folk.uniform(9.5,34)*(1 if k%3 else -1)
    if x>0 or x<-24.5:
        person(f,x,-35.5+folk.uniform(-.7,.4),0,folk.choice([0,pi])+folk.uniform(-.3,.3),'walk')
for k in range(12):
    person(f,folk.uniform(-2.4,2.4),folk.uniform(-31,-21.8) if k%2 else folk.uniform(-46.,-44.4),0,pi/2*folk.choice([-1,1])+folk.uniform(-.3,.3),'walk')
f.draw('Разходка',0,0,0)

# Groups of trees at the edges of the garden leave the view open.
for x,d,h,tint,w in ((33.4,-29.8,4.3,linden_tint,1.),(31.4,-32.,3.4,plane_tint,1.),(35.,-26.6,3.7,chestnut_tint,1.),(17.6,-22.6,3.3,linden_tint,1.),(15.4,-24.3,2.8,plane_tint,1.),
                     (7.9,-43.9,2.7,plane_tint,1.),(15.1,-38.9,2.9,linden_tint,1.),(15.4,-44.4,2.6,plane_tint,1.),(-25.4,-31.4,3.6,linden_tint,1.),(-27.8,-32.2,3.1,plane_tint,1.),
                     (-33.6,-24.4,4.2,chestnut_tint,1.),(-34.8,-38.4,3.9,linden_tint,1.),(-33.4,-44.6,3.3,plane_tint,1.),(33.4,-45.2,3.4,linden_tint,1.),(31.2,-37.8,2.9,plane_tint,1.),
                     (10.6,-50.6,2.5,linden_tint,1.),(19.5,-50.8,2.6,plane_tint,1.),(14.8,-53.7,2.4,linden_tint,1.),(29.4,-49.4,3.3,linden_tint,1.),(36.6,-23.4,4.2,linden_tint,1.),(38.4,-29.6,4.5,plane_tint,1.),(37.8,-43.2,4.,linden_tint,1.),(34.6,-51.,3.8,plane_tint,1.),(37.,-55.6,4.2,chestnut_tint,1.),(-29.4,-51.6,3.6,plane_tint,1.),(-30.6,-55.2,3.1,linden_tint,1.)):
    tree(x,d,0,h,tint,w,42)
for x,d,r,bloom in ((30.6,-29.2,.55,18),(-24.2,-32.6,.5,16),(33.8,-42.4,.6,14),(-34.4,-28.2,.6,17),(18.9,-21.4,.5,16),(6.9,-45.6,.45,18),(-28.9,-58.,.55,14),(32.6,-55.8,.6,18),(35.6,-47.8,.55,17)):
    bush(x,d,0,r,bloom=bloom)

for x,d in ((-1.4,-60.8),(1.4,-67.),(-3.4,-73.4),(3.1,-81.4),(-2.2,-88.6)):
    lamp('Главна',xyz(x,d,2.5),62.,.4,'ffbe78')
for x,d,z,power in ((-22.,-53.6,1.5,46.),(-13.4,-53.4,1.5,46.),(16.2,-52.6,2.,54.)):
    lamp('Пазар и кафене',xyz(x,d,z),power,.36,'ffbe78')


group('23  •  Около катедралата')
# Lace, icons and candles are sold on the square. Lindens, benches and beds of
# roses stand at its sides and leave the porches in view.
f=city_parts()
for x,d,a in ((-10.6,-8.9,.2),(-12.6,-8.2,.1),(10.4,-9.9,-.2),(12.5,-9.4,-.1),(14.6,-9.,0.),(11.9,-3.6,-.3),(-12.4,-3.4,.3)):
    g=Nook(f,x,d,.03,a)
    g.block(0,0,.09,.86,.36,.18,'fffaf0')
    for k in range(5):                                    # cloths hung over the edge, icons on the table
        g.block(-.34+.17*k,-.187,.1,.13,.01,.13,('f3dfc0','c8402f','fdf6e4','2f6d9a','e9c46a')[k])
        g.block(-.34+.17*k,.05,.225,.09,.02,.11,('d9a441','8a5a34','d9a441','8a3350','d9a441')[k])
    parasol(g,.3,.2,.6,.92,'fdf6e4','e9d8b4')
    person(g,-.05,.34,0,-pi/2,'chair')
    g.block(-.05,.36,.05,.14,.14,.1,'7c5233')
    for k in range(folk.choice([1,2,2])):
        person(f,x+folk.uniform(-.5,.5),d-.85+folk.uniform(-.1,.1),.03,pi/2+folk.uniform(-.4,.4),'reach')
for x,d,a in ((-10.2,-1.6,-.5),(-14.6,1.6,-.4),(10.6,-.4,3.5),(13.7,2.6,3.6),(-9.4,-6.4,-1.2),(15.9,-4.6,2.8)):
    bench(f,x,d,a,folk.choice([1,2]))
for k in range(26):
    s=1 if k%2 else -1
    person(f,s*folk.uniform(9.6,16.2),folk.uniform(-10.4,3.),.03,folk.uniform(0,tau),'walk')
for s in (-1,1):                                          # on the pavements of the avenue
    for k in range(16):
        x=folk.uniform(-30,31)
        person(f,x,avenue(x)+s*folk.uniform(3.5,3.95),.09,folk.choice([0,pi])+folk.uniform(-.2,.2),'walk')
x=9.4                                                     # a shelter at the stop
g=Nook(f,x,avenue(x)-3.95,.086,atan2(avenue(x+.1)-avenue(x),.1),1.)
g.block(0,-.3,.55,1.9,.03,.8,teal)
for u in (-.95,0,.95):
    g.block(u,-.3,.53,.05,.05,1.06,iron)
g.block(0,-.06,1.08,2.1,.72,.05,white)
g.block(0,-.12,.2,1.5,.2,.04,'8a5a35')
for u in (-.5,-.15,.4):
    person(g,u,-.12,.0,pi/2,'chair')
for u in (1.25,1.5,-1.3):
    person(g,u,.05,0,pi/2+folk.uniform(-.5,.5))
f.draw('Площад • гости',0,0,0)
p=city_parts()
beds=[(-11.9,.8,1.5,.8,.3,(14,18)),(-13.,5.3,1.4,.8,-.2,(15,19)),(12.3,1.2,1.5,.8,-.3,(18,16)),(14.8,5.2,1.4,.8,.2,(14,15)),(-15.4,-5.6,1.5,.7,.1,(17,18)),(16.8,-6.6,1.5,.7,.1,(19,14))]
for x,d,a0,b0,t,_ in beds:
    oval(p,x,d,a0,b0,.012,turf,t,.04)
p.draw('Ground cover • лехи с рози',0,0,0)
for x,d,a0,b0,t,tones in beds:
    flowerbed(x,d,0,a0*.8,b0*.8,t,56,tones,.24)
# Theatregoers on the steps of the hall. Flags at the entrance to the square.
f=city_parts()
for k in range(20):
    u=folk.uniform(-4.,4.)
    v=folk.uniform(-5.4,-4.6)
    person(f,*plane(hall_x,hall_y,hall_angle,u,v),0,hall_angle+pi/2*folk.choice([1,1,-1])+folk.uniform(-.6,.6),folk.choice(['walk','stand']))
for x,d,h in ((-6.,-47.,3.9),(-5.1,-47.2,3.9),(5.2,-46.9,3.9)):
    lathe(f,x,d,[(0,.16),(.1,.13),(.14,.05)],granite,8)
    f.vertical(x,d,.1,h,.03,ivory,.018,n=6)
    lathe(f,x,d,[(h-.02,.03),(h+.04,.05),(h+.1,.015)],gold,6)
f.vertical(*plane(hall_x,hall_y,hall_angle,0,-2.5),5.2,7.4,.026,ivory,.018,n=6)
f.draw('Площад • знамена',0,0,0)
BULGARIA=['fdfdf8','2f8a5a','c8322b']
for x,d,z,w,palette in ((-6.,-47.,3.84,1.25,BULGARIA),(5.2,-46.9,3.84,1.25,BULGARIA),(-5.1,-47.2,3.84,1.25,['2f6d9a','fdfdf8','2f6d9a']),
                        (*plane(hall_x,hall_y,hall_angle,0,-2.5),7.34,1.3,BULGARIA)):
    tricolour('Знаме',x,d,z,w,palette,.12)
# Bulbs over the market.
f=city_parts()
posts=[(-27.3,-47.9),(-19.4,-47.7),(-11.2,-47.8),(-7.6,-52.9),(-8.4,-58.),(-17.6,-58.1),(-27.3,-58.)]
for x,d in posts:
    f.vertical(x,d,0,1.9,.022,iron,n=5)
for (x,d),(u,v) in zip(posts,posts[1:]+posts[:1]):
    bulbs(f,(x,d,1.87),(u,v,1.87),round(hypot(x-u,d-v)*1.6),.16)
bulbs(f,(-19.4,-47.7,1.87),(-17.6,-58.1,1.87),17,.16)
f.draw('Пазар • крушки',0,0,0)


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
lamp('Тролейбус',xyz(-.167,avenue(-.167)-1.807,.83),.923,.344,'ffc479')
boughs.draw('Crown clusters • клони',0,0,0)
greenery.flush('Crown clusters • липи')['breeze']=.36
