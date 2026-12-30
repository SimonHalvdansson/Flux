"""Bremen • the view from the gabled houses towards the Rathaus.

The market, Roland, tram and eleven bays of the old town hall share a
single grid. Local x runs along the facade towards Domshof. St Petri,
the streets beyond and the Böttcherstraße each have their own scale.
The camera looks north-north-east: over the Altstadt and the Wallanlagen
to the station, the Bürgerpark, the drop tower and the flat Blockland.
"""
from math import atan2, hypot, radians
from random import Random
from city_districts import District
from city_plots import Plots, fit_plot, tramway
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from hillside import TreeSpan, aim_camera, color, foliage, key, lighting, moments

incline=13.6
distance=235
eye=xyz(0,-distance*cos(radians(incline)),5.2+distance*sin(radians(incline)))
aim_camera(eye,incline,480)
import backdrop as bd  # reads the camera above
square=.217
hall=(-3.814,3.261)
axis=radians(19.117)
scale=.386
bays=41.5/11
porch=-10.884


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def site(x,y,z):
    return *move(*hall,axis,x*scale,y*scale),square+z*scale


def rathaus(p,label,x=0,y=0,z=0,a=0):
    ob=p.draw(label,*site(x,y,z),axis+a)
    ob.scale=(scale,)*3
    return ob


def rail(p,x,y,z,X,Y,Z,r,m,n=5):
    p.tube((x,y,z),(X,Y,Z),r,m,n=n)


def pane(p,x,y,z,w,h,m):
    p.add([(x+u,y,z+v) for u,v in [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]],[(0,1,2,3)],m)


def bond(name,light,dark,w,h,stone=False):
    m=city_bond(surface(name,light,.742,texture=(dark,(2.212,2.023,2.416),.021)),stone)
    tex=next(n for n in m.node_tree.nodes if n.type=='TEX_BRICK')
    tex.inputs['Brick Width'].default_value=w
    tex.inputs['Row Height'].default_value=h
    return m


def panel(p,x,y,z,w,L,h,m):
    p.block(x,y,z+h*.5,w,L,h,m)


def vault(p,x,y,z,rx,rz,w,ceiling,length,m,n=12):
    # A masonry spandrel with a continuous soffit. The opening stays
    # empty all the way to the back wall of the arcade.
    row=[(x+w*.5,z),(x+rx,z)]
    row.extend((x+rx*cos(i*pi/n),z+rz*sin(i*pi/n)) for i in range(1,n+1))
    row.append((x-w*.5,z))
    vs=[]
    faces=[]
    for j,(u,h) in enumerate(row):
        k=len(vs)
        vs.extend([(u,y,h),(u,y,ceiling),(u,y+length,ceiling),(u,y+length,h)])
        if j:
            for a in range(4):
                faces.append((k-4+a,k-4+(a+1)%4,k+(a+1)%4,k+a))
    faces.extend(((3,2,1,0),(k,k+1,k+2,k+3)))
    p.add(vs,faces,m)


surface('Limestone','efcca2',.772,texture=('b78f63',(1.821,1.122,1.618),.018))
surface('Sandstone','c1a07d',.791,texture=('897358',(1.914,1.619,1.672),.027))
surface('Cream stone','efd6ac',.722,texture=('c5ad8d',(2.681,1.783,.921),.015))
surface('Roland stone','fff1d6',.681,texture=('d3c7ad',(1.667,1.451,1.826),.016))
surface('Weser bronze','5f6250',.372,.572,('253936',(2.716,3.111,1.713),.018))
surface('Satin brass','e1b65e',.317,.721,('937038',(2.627,1.371,.971),.007))
surface('Eagle','221d20',.281,.416,('0b0a0a',(1.716,1.073,1.417),.016))
surface('Burnished copper','b7894a',.414,.627,('90632a',(.931,1.748,1.381),.011))
surface('Dentil stone','b09876',.771,texture=('776451',(2.271,.618,1.637),.021))
surface('Oxide','71908d',.472,.576,('38605e',(.461,.976,.371),.016))
surface('Smalt','35587d',.481,.293,('163655',(1.391,.891,.965),.009))
surface('Lapislazuli','183554',.395,.468,('0b1730',(.671,.461,.828),.006))
surface('Leaf gold','ffcf55',.324,.667,('c8872b',(.897,1.386,1.289),.008),glow=.174)
surface('Wrought iron','364149',.437,.658,('222635',(.314,.617,.822),.013))
surface('Turret copper','669e86',.454,.492,('325f59',(.227,.718,.164),.026))
surface('Sheet copper','487669',.397,.574,('224346',(.513,.822,.217),.011))
surface('Old pewter','70787e',.464,.511,('393f4a',(.662,1.314,.483),.017))
surface('Dark oak','5c392b',.693,texture=('331e18',(2.781,1.176,.247),.018))
surface('Recess','342932',.717,texture=('141215',(.616,1.411,1.413),.016))
surface('Joinery','ecd4b1',.69,texture=('caab86',(.381,1.693,1.172),.017))
surface('Council glass','dc9444',.267,.263,('5f3627',(1.823,2.819,.705),.008),glow=.681)
surface('Wine cellar','ffcd7e',.271,.237,('8d492b',(3.415,2.122,1.727),.007),glow=1.106)
surface('Lantern','fff2bb',.358,.12,glow=4.975)
bond('Crown tiles','c64b2e','8e3024',.327,.219)
bond('Pantiles','de6734','913623',.281,.231)
bond('Rathaus red','a84130','763022',.348,.133)
bond('Hanse brick','9e4334','5b2c22',.372,.143)
bond('Red granite','b7795a','985039',1.921,.513,True)
bond('Pedestal','b1967c','806954',1.223,.627,True)
glazing=['cool','smoke','Lapislazuli','curtain','smoke','amber','honey']
glass=Random(47118)


def oval(p,x,y,z,w,d,h,m,n=10):
    lathe(p,x,y,[(z+h*t,r*w) for t,r in [(-1,.133),(-.723,.671),
          (-.236,.965),(.329,.938),(.786,.634),(.98,.139)]],m,n,stretch=d/w)


def finial(p,x,y,z,h):
    lathe(p,x,y,[(z+a*h,b*h) for a,b in [(0,.166),(.091,.159),(.137,.081),
          (.233,.117),(.377,.081),(.743,.026)]],'Cream stone',6)
    oval(p,x,y,z+.792*h,.081*h,.081*h,.113*h,'Leaf gold',8)
    p.vertical(x,y,z+.821*h,z+h,.034*h,'Leaf gold',.006*h,n=5)


def statue(p,x,y,z,h,kind=0):
    # Mantles and headpieces distinguish the crowned figure and clergy.
    m='Limestone'
    attire='Cream stone' if kind%2 else 'Sandstone'
    side=1 if kind%2 else -1
    rows=[]
    for a,w,u,tilt in [(.012,.194,0,0),(.087,.162,-.021,-.023),
                       (.347,.119,.029,.024),(.531,.104,.022,.038),
                       (.692,.128,-.021,.063),(.741,.143,-.016,.026),(.794,.083,0,.012)]:
        row=[]
        for j in range(8):
            t=j*pi/4+tilt
            r=w*(1 if j%2 else .774)
            row.append((x+h*(u*side+r*cos(t)),y+h*(.711*r*sin(t)+tilt*.413),z+a*h))
        rows.append(row)
    rings(p,rows,attire)
    lathe(p,x,y-.026*h,[(z+t*h,r*h) for t,r in
          [(.768,.039),(.819,.064),(.899,.069),(.933,.044),(.942,.016)]],m,8)
    if kind==1:
        lathe(p,x,y,[(z+.911*h,.071*h),(z+.97*h,.079*h),(z+1.058*h,.013*h)],m,6)
    if kind==2:
        lathe(p,x,y,[(z+.897*h,.087*h),(z+.937*h,.083*h),(z+.969*h,.053*h)],m,7)
    for s in (-1,1):
        joint=(x+s*.174*h,y-.048*h,z+h*(.62 if s==side else .567))
        hand=(x+(s*.241 if s==side else 0)*h,y-.134*h,z+h*(.744 if s==side else .578))
        p.tube((x+s*.091*h,y,z+.714*h),joint,.067*h,m,.059*h,n=6)
        p.tube(joint,hand,.057*h,m,.039*h,n=6)
    p.block(x,y-.021*h,z+.013*h,.357*h,.253*h,.068*h,m)

group('09  •  The Ratskeller arcade')
# Slender octagonal pillars, the recessed light of the cellar doorways
# and alternating courses of stone beneath the eleven masonry arches.
p=city_parts()
panel(p,0,0,-.189,41.5,15.8,5.084,'Hanse brick')
panel(p,0,0,4.814,41.5,15.8,9.738,'Rathaus red')
for z,h,w,m in [(0,.617,.241,'Pedestal'),(.621,.114,.309,'Sandstone'),
                (4.619,.233,.218,'Limestone'),(4.867,.359,.279,'Sandstone'),
                (5.227,.141,.389,'Limestone'),(5.749,.165,.263,'Dentil stone'),
                (13.759,.173,.287,'Limestone'),(14.083,.223,.386,'Sandstone'),
                (14.352,.216,.659,'Cream stone')]:
    panel(p,0,0,z,41.5+w,15.8+w,h,m)
for i in range(12):
    x=(i-5.5)*bays
    lathe(p,x,porch+.357,[(0,.571),(.217,.551),(.274,.433),(.472,.421),
          (.537,.318),(2.414,.285),(2.544,.378),(2.657,.439),(2.782,.486)],
          'Sandstone',8,pi/8)
    for z,r in [(.534,.399),(2.429,.397),(2.738,.527)]:
        p.vertical(x,porch+.357,z,z+.081,r,'Limestone',n=8)
    panel(p,x,porch-.031,3.924,.471,.277,.411,'Dentil stone')
    oval(p,x,porch-.192,4.182,.131,.153,.217,'Cream stone',6)
for i in range(-5,6):
    x=i*bays
    w=bays*.5-.334
    vault(p,x,porch,2.758,w,1.392,bays,4.893,.679,'Sandstone',10)
    archivolt(p,x,porch-.083,2.751,w,1.394,.131,.126,'Cream stone')
    for j in range(7):
        a=pi*(j+.5)/7
        archivolt(p,x,porch-.129,2.751,w-.028,1.367,.239,.161,
                  'Limestone' if j%2 else 'Sandstone',2,a-.126,a+.126)
    panel(p,x,porch-.171,4.079,.283,.173,.412,'Limestone')
    # Dark doors at the back of the loggia alternate with leaded glass.
    m='Dark oak' if i%3==0 else glass.choice(['Wine cellar','Council glass','honey','amber'])
    arch(p,x,-7.923,.121,2.867,3.942,1.373,'Sandstone')
    arch(p,x,-7.952,.271,2.474,3.592,1.261,m)
    for side in (-1,1):
        panel(p,x+.411*side,-7.997,.234,.099,.131,3.327,'Dark oak')
        panel(p,x+1.249*side,-7.962,.124,.183,.236,2.538,'Limestone')
    panel(p,x,-7.996,2.394,2.527,.121,.154,'Dark oak')
    if i%2==0:
        p.vertical(x,-9.427,3.221,4.744,.031,'Wrought iron',n=5)
        p.vertical(x,-9.427,2.934,3.481,.167,'Lantern',.278,n=6)
        p.vertical(x,-9.427,3.424,3.599,.312,'Wrought iron',.082,n=6)
panel(p,0,-9.267,4.579,41.917,3.439,.294,'Limestone')
for z,H,D,m in [(4.626,.111,.309,'Dentil stone'),(4.761,.163,.389,'Cream stone'),
                (4.943,.193,.536,'Sandstone'),(5.718,.097,.414,'Limestone'),
                (5.811,.132,.612,'Cream stone')]:
    panel(p,0,porch+.027,z,42.237,D,H,m)
for i in range(-5,6):
    if abs(i)<2: continue
    x=i*bays
    for j in range(7):
        u=x+(j-3)*bays/7
        lathe(p,u,porch+.114,[(5.096,.127),(5.201,.124),(5.397,.067),
              (5.541,.113),(5.729,.092)],'Limestone',5)
    for j in (-1,1):
        panel(p,x+j*bays*.5,porch+.096,5.084,.293,.371,.741,'Sandstone')
rathaus(p,'Rathaus • arches and balustrade')

# Pointed side portals and narrow attic windows of the old Gothic hall.
for s in (-1,1):
    p=city_parts()
    panel(p,0,0,.168,4.282,.157,3.486,'Sandstone')
    arch(p,0,-.124,.173,3.079,3.961,1.479,'Dark oak')
    archivolt(p,0,-.311,2.521,1.506,1.488,.371,.216,'Limestone')
    for j in (-1,1):
        panel(p,j*1.611,-.268,.212,.321,.477,2.336,'Limestone')
        panel(p,j*6.477,-.107,6.037,.838,.217,7.277,'Sandstone')
        for k in range(2):
            u=j*(3.38+1.63*k)
            arch(p,u,-.123,.971,1.18,2.384,.593,'Limestone')
            arch(p,u,-.13,1.076,.941,2.143,.439,'Council glass')
            panel(p,u,-.172,1.132,.094,.133,2.019,'Dark oak')
    for j in range(-2,3):
        u=j*2.414
        arch(p,u,-.031,6.122,1.813,6.314,1.077,'Limestone')
        arch(p,u,-.048,6.316,1.479,5.913,.917,glass.choice(glazing))
        panel(p,u,-.074,6.342,.107,.121,5.911,'Joinery')
        for z in (7.364,8.769,10.354,11.153):
            panel(p,u,-.087,z,1.494,.146,.067,'Joinery')
        panel(p,u,-.113,6.063,1.944,.264,.164,'Limestone')
    panel(p,0,-.141,3.174,.131,.074,1.091,'Leaf gold')
    rathaus(p,'Rathaus • Gothic portal',s*20.75,0,0,s*pi*.5)

group('10  •  Weser Renaissance')
def glazing_bars(p,x,y,z,w,h,n,rows,m,face='Limestone'):
    pane(p,x,y-.031,z,w,h,'Recess')
    pane(p,x,y-.053,z+h*.029,w*.927,h*.948,m)
    for i in range(1,n*2):
        size=.103 if i%2==0 else .046
        panel(p,x+w*(i/(2*n)-.5),y-.088,z+.057,size,.132,h-.12,
              face if i%2==0 else 'Dark oak')
    for j in range(rows):
        panel(p,x,y-.094,z+(j+.5)*h/rows,w*.924,.107,.057,'Dark oak')
    for i in range(rows+1):
        H=z+i*h/rows-.037
        panel(p,x,y-.121,H,w+.168,.183,.092 if i not in (0,rows) else .178,face)
    for s in (-1,1):
        panel(p,x+s*.5*w,y-.097,z-.074,.163,.221,h+.179,face)
        panel(p,x+s*.503*w,y-.163,z+h-.062,.294,.331,.237,'Cream stone')
        panel(p,x+s*.503*w,y-.161,z-.138,.312,.373,.268,'Sandstone')


def pediment(p,x,y,z,w,h):
    for amount,depth,m in [(1,.143,'Cream stone'),(.824,.183,'Rathaus red')]:
        k=w*amount*.5
        polygon(p,[(x-k,z),(x+k,z),(x,z+h*amount)],y-depth,.239,m)
    for s in (-1,1):
        rail(p,x+s*w*.513,y-.266,z,x,y-.266,z+h,.109,'Sandstone',5)
    rail(p,x,y-.133,z+.277*h,x,y-.261,z+.277*h,.183,'Limestone',8)


def scroll(p,x,y,z,s,w,h):
    # A pair of opposed volutes sweeps from the step to the next gable.
    points=[]
    for i in range(10):
        t=i*pi/18
        points.append((x+s*w*(1-sin(t)),z+h*(1-cos(t))))
    for j,((a,k),(b,t)) in enumerate(zip(points,points[1:])):
        if j<8:
            p.add([(a,y,z),(b,y,z),(b,y,t),(a,y,k)],
                  [(0,1,2,3) if s<0 else (3,2,1,0)],'Rathaus red')
        rail(p,a,y-.083,k,b,y-.083,t,.119,'Cream stone',5)
    for a,k,r in [(x+s*w,z+.203,.277),(x,z+h-.232,.243)]:
        rail(p,a,y+.146,k,a,y-.219,k,r,'Limestone',9)
        rail(p,a,y-.171,k,a,y-.273,k,.521*r,'Sandstone',8)


def gabled_bay(p,x,y,w,z,h,central):
    # Close the timber cheeks into the green pitch behind each
    # projecting dormer, retaining depth between all three gables.
    levels=(.523,.316,.161)
    widths=(1.,.647,.346)
    H=z
    for j,(ratio,tier) in enumerate(zip(widths,levels)):
        W=w*ratio
        V=h*tier
        panel(p,x,y+.532,H,W,1.074,V,'Rathaus red')
        panel(p,x,y+.142,H,W+.282,.799,.147,'Cream stone')
        panel(p,x,y+.137,H+V-.116,W+.374,.937,.157,'Sandstone')
        for s in (-1,1):
            u=x+s*(W*.5-.267)
            panel(p,u,y-.073,H+.169,.254,.231,V-.363,'Limestone')
            panel(p,u,y-.112,H+V-.267,.446,.351,.153,'Cream stone')
            if j<2: finial(p,u,y+.031,H+V,1.293+.346*(1-j))
            if j:
                scroll(p,u,y-.021,H+.113,s,w*(widths[j-1]-ratio)*.381,V*.808)
        if j==2:
            rail(p,x,y-.011,H+V*.516,x,y-.157,H+V*.516,V*.372,'Limestone',16)
            rail(p,x,y-.156,H+V*.516,x,y-.211,H+V*.516,V*.274,'Smalt',16)
            rail(p,x,y-.198,H+V*.516,x,y-.241,H+V*.516,V*.133,'Leaf gold',8)
        else:
            n=(4 if central else 2) if j==0 else (2 if central else 1)
            for i in range(n):
                u=(i+.5-n*.5)*W*.81/n+x
                glazing_bars(p,u,y-.023,H+.121*V,.662*W/n,.719*V,2,3-j,
                             glass.choice(['cool','Lapislazuli','honey','curtain']))
            if j==0 and central:
                for i in range(-1,2):
                    u=x+i*.203*W
                    panel(p,u,y-.184,H+.084,.313,.377,V-.221,'Limestone')
                    panel(p,u,y-.219,H+V-.444,.471,.461,.274,'Cream stone')
        if j==0:
            for i in (-1,1):
                u=x+i*W*.541
                statue(p,u,y-.107,H+.171,1.458,2)
                scroll(p,u,y-.071,H+.063,i,W*.104,V*.467)
        H+=V
    pediment(p,x,y-.169,H-.042,W+.461,1.139 if central else .914)
    finial(p,x,y+.061,H+.886 if central else H+.681,1.729 if central else 1.364)


p=city_parts()
# On the outer bays, eight stone figures guard the tall windows.
for i in (-5,-4,-3,-2,2,3,4,5):
    x=i*bays
    m=glass.choice(['smoke','Council glass','Lapislazuli','Council glass','curtain'])
    glazing_bars(p,x,-7.911,6.282,2.531,6.426,3,5,m)
    pediment(p,x,-8.127,12.819,2.948,.774)
    u=x+(.489 if i>0 else -.489)*bays
    panel(p,u,-8.042,6.491,.293,.212,6.862,'Sandstone')
    panel(p,u,-8.104,7.641,.843,.761,.312,'Sandstone')
    frieze(p,u,-8.138,[(7.174,.366,.317),(7.686,.741,.749)],'Limestone')
    statue(p,u,-8.394,7.924,2.421,1 if abs(i)==4 else 2)
    frieze(p,u,-8.139,[(10.464,1.192,1.021),(10.677,1.116,.912),
                      (11.487,.277,.284)],'Cream stone')
    finial(p,u,-8.248,11.332,.764)
for j in range(47):
    x=(j-23)*.888
    panel(p,x,-8.074,14.43,.321,.443,.737,'Sandstone')
    if abs(x)>5.834:
        pane(p,x,-8.341,14.448,.136,.623,'Limestone')
panel(p,0,-7.973,15.072,42.416,.793,.214,'Cream stone')
# Three arch spans carry the projecting glass oriel.
panel(p,0,-9.306,4.877,11.311,3.226,10.316,'Hanse brick')
for z,h,w,m in [(5.311,.293,.209,'Sandstone'),(5.617,.176,.341,'Cream stone'),
                (9.491,.261,.318,'Sandstone'),(9.813,.214,.415,'Limestone'),
                (14.079,.124,.284,'Limestone'),(14.492,.451,.241,'Sandstone'),
                (14.937,.216,.561,'Cream stone')]:
    panel(p,0,-9.277,z,11.406+w,3.289+w,h,m)
for i in range(-2,3):
    x=i*2.073
    for z,h in [(6.081,3.019),(10.217,3.708)]:
        glazing_bars(p,x,-10.939,z,1.621,h,2,3,
                     glass.choice(['Smalt','Council glass','Lapislazuli','curtain','Council glass']))
for i in range(6):
    x=(i-2.5)*2.073
    for z,h in [(5.771,3.711),(10.021,4.171)]:
        lathe(p,x,-11.158,[(z,.284),(z+.227,.276),(z+.352,.193),
              (z+h-.331,.171),(z+h-.206,.229),(z+h,.311)],'Limestone',8)
    panel(p,x,-11.189,9.418,.537,.266,.674,'Sandstone')
    rail(p,x,-11.313,9.781,x,-11.411,9.781,.194,'Cream stone',8)
for s in (-1,1):
    q=city_parts()
    for z,h in [(5.893,3.353),(10.127,3.912)]:
        glazing_bars(q,0,0,z,2.413,h,3,3,'Wine cellar')
    rathaus(q,'Rathaus • oriel returns',s*5.666,-9.444,0,s*pi*.5)
rathaus(p,'Rathaus • emperor and electors')

p=city_parts()
# A steep copper hip with standing seams running from ridge to eaves.
A,B=21.461,8.337
top=25.758
frieze(p,0,0,[(14.546,A*2,B*2),(top,27.692,.176)],'Oxide')
for i in range(65):
    x=(i-32)*.667
    high=min(1,(A-abs(x))/(A-13.846))
    rail(p,x,-B,14.549,x,-B+(B-.088)*high,14.549+(top-14.549)*high,
         .042,'Sheet copper',4)
for s in (-1,1):
    for i in range(1,24):
        y=(i-12)*.714
        high=min(1,(B-abs(y))/(B-.088))
        rail(p,s*A,y,14.549,s*(A-(A-13.846)*high),y,14.549+(top-14.549)*high,
             .041,'Sheet copper',4)
    rail(p,s*A,-B,14.531,s*13.848,-.088,top,.113,'Sheet copper')
    finial(p,s*13.839,0,top-.178,2.457)
    for j in (-1,1):
        x=s*20.726
        y=j*7.843
        lathe(p,x,y,[(10.179,.291),(10.973,.762),(11.267,.841),(13.836,.793),
                      (14.313,1.083),(14.664,1.137)],'Sandstone',8)
        lathe(p,x,y,[(14.571,1.173),(14.929,.791),(16.623,.146)],'Sheet copper',8)
        finial(p,x,y,16.524,.815)
rail(p,-13.976,0,top,13.976,0,top,.146,'Sheet copper',6)
for i in (-1,0,1):
    x=i*13.194
    y=-8.796 if i else -11.127
    w=6.298 if i else 10.821
    h=5.917 if i else 7.614
    H=15.122
    # A tapered return on each tier meets the pitch without a gap.
    for rise,width,fraction in [(0,1,.523),(.523,.647,.316),(.839,.346,.161)]:
        Y=y+1.012
        Z=H+h*rise
        panel(p,x,Y+.5*(-1.81-Y),Z,width*w,-1.81-Y,h*fraction,'Hanse brick')
        panel(p,x,Y+.5*(-1.81-Y),Z+h*fraction,width*w+.167,-1.81-Y,.134,'Oxide')
    gabled_bay(p,x,y,w,H,h,not i)
    for s in (-1,1):
        finial(p,x+s*w*.557,y-.021,H,1.923)
rathaus(p,'Rathaus • Flemish gables and copper roof')

city_paving(surface('Markt flags','c1b192',.747,texture=('928877',(5.773,4.397,.683),.017)),.721,.474,axis-yaw)
surface('Blue grey granite','817d79',.773,texture=('525054',(4.744,4.473,.617),.026))
city_paving(surface('Weser setts','bbb09e',.741,texture=('907976',(5.651,4.374,2.796),.023)),.476,.318)
grid_mesh('Bank',194,234,lambda i,j: xyz((i-97)*.709,j*.574-118.155,square),'Markt flags')

group('11  •  St Petri')
# The westwork is built against the long nave. Ground distances are
# condensed more here than in the square, preserving the towers' profile.
bond('Porta sandstone','cc9a79','95694a',.317,.142,True)
surface('Obernkirchen','d8c4a5',.72,texture=('998269',(2.137,2.221,.911),.023))
surface('Basalt','574536',.748,texture=('2f2825',(4.713,2.631,2.114),.024))
surface('Rose window','b88b68',.253,.417,('542435',(6.417,4.539,2.736),.014),glow=.771)
dom=(8.328,13.283)
tilt=-.451
diocese=District('St Petri • westwork',742,.104)


def church(p,x=0,y=0,z=0,a=0):
    return diocese.finish(p,*move(*dom,tilt,x,y),square+z,tilt+a)


def roundel(p,x,y,z,r,dial=False):
    for L,R,m in [(.092,1,'Obernkirchen'),(.121,.909,'Basalt'),(.143,.873,'Sandstone'),
                  (.187,.818,'Lapislazuli' if dial else 'Rose window')]:
        rail(p,x,y,z,x,y-L,z,r*R,m,24)
    for i in range(12):
        t=pi*i/6
        u,v=sin(t),cos(t)
        k=.633 if dial else .247
        rail(p,x+k*r*u,y-.194,z+k*r*v,x+.793*r*u,y-.194,z+.793*r*v,
             r*.041,'Leaf gold' if dial else 'Limestone',4)
        if not dial:
            u,v=sin(t+.264),cos(t+.264)
            rail(p,x+r*.534*u,y-.171,z+r*.534*v,x+r*.534*u,y-.211,z+r*.534*v,
                 .089*r,'Smalt',7)
    if dial:
        # Ten past ten, including the advance of the shorter hand.
        for t,length in ((-11*pi/36,.538),(pi/3,.762)):
            rail(p,x,y-.229,z,x+length*r*sin(t),y-.229,z+length*r*cos(t),.026,'Leaf gold')
    rail(p,x,y-.196,z,x,y-.262,z,r*.2,'Leaf gold' if dial else 'Cream stone',9)


p=city_parts()
panel(p,0,6.717,-.124,5.282,11.634,3.469,'Porta sandstone')
panel(p,0,6.867,3.267,3.111,11.87,1.421,'Porta sandstone')
frieze(p,0,6.698,[(4.661,3.339,12.021),(6.417,.071,11.518)],'Oxide')
panel(p,0,7.632,0,7.644,2.816,3.931,'Porta sandstone')
frieze(p,0,7.632,[(3.889,7.773,2.997),(5.533,7.367,.123)],'Sheet copper')
for s in (-1,1):
    x=s*2.134
    frieze(p,x,6.784,[(3.232,1.513,11.537),(3.872,.067,11.122)],'Oxide')
    for i in range(9):
        y=2.297+i*1.176
        panel(p,s*2.62,y,0,.26,.188,3.28,'Obernkirchen')
        q=city_parts()
        arch(q,0,-.061,1.141,.688,1.773,.402,'Basalt',8)
        arch(q,0,-.084,1.26,.531,1.586,.344,'Rose window',8)
        panel(q,0,-.114,1.287,.043,.071,1.473,'Obernkirchen')
        church(q,s*2.647,y+.571,0,s*pi*.5)
panel(p,0,.732,0,2.996,1.274,4.714,'Porta sandstone')
polygon(p,[(-1.537,4.617),(1.537,4.617),(0,6.351)],.071,.831,'Hanse brick')
for s in (-1,1):
    rail(p,s*1.618,.045,4.611,0,.045,6.478,.093,'Obernkirchen',5)
    for j in range(3):
        u=s*(.173+.289*j)
        arch(p,u,.043,4.961,.193,.734-.089*j,.121,'Recess',6)
for z in [1.997,4.652]:
    panel(p,0,.048,z,2.567,.244,.159,'Limestone')
for j in (-1,0,1):
    u=j*.737
    arch(p,u,.041,.241,.608,1.453,.379,'Dark oak')
    archivolt(p,u,-.023,1.304,.31,.386,.064,.087,'Obernkirchen',7)
roundel(p,0,.06,3.384,1.061)
church(p)
p=city_parts()
polygon(p,[(-1.368,3.898),(1.368,3.898),(0,5.438)],-.036,.289,'Porta sandstone')
for s in (-1,1):
    rail(p,s*1.448,-.069,3.872,0,-.069,5.427,.072,'Obernkirchen',4)
    panel(p,s*1.282,-.031,0,.228,.283,3.814,'Obernkirchen')
for i in (-1,0,1):
    x=i*.724
    arch(p,x,-.027,.918,.589,2.671,.33,'Basalt')
    arch(p,x,-.038,1.117,.466,2.349,.247,'Rose window')
    archivolt(p,x,-.071,3.259,.298,.33,.074,.082,'Obernkirchen',8)
    for h in (1.537,2.177,2.816):
        panel(p,x,-.049,h,.509,.086,.054,'Obernkirchen')
roundel(p,0,-.054,4.357,.458)
church(p,3.833,7.632,0,pi*.5)

for side in (-1,1):
    p=city_parts()
    x=side*1.849
    base=1.132
    for z,b,h,m in [(0,1.693,2.131,'Porta sandstone'),(2.021,1.654,2.68,'Porta sandstone'),
                    (4.601,1.603,1.571,'Porta sandstone'),(6.047,1.591,.946,'Hanse brick')]:
        panel(p,0,0,z,b,b+.301,h,m)
    for z,w in [(1.683,1.75),(2.038,1.797),(3.579,1.774),
                (4.766,1.727),(6.006,1.719),(6.927,1.761)]:
        panel(p,0,0,z,w,w+.322,.113,'Obernkirchen')
    # Paired arched sound openings, stone jambs, a wheel clock and
    # triangular gables on all four sides of the copper spire.
    for j in (-1,0,1,2):
        a=j*pi*.5
        Y=-.978 if j%2==0 else -.814
        X,D=move(x,base,a,0,Y)
        q=city_parts()
        for s in (-1,1):
            panel(q,s*.681,-.034,.143,.121,.211,6.844,'Obernkirchen')
            for z,H in [(2.571,.853),(3.898,.687),(4.994,.923),(6.212,.593)]:
                u=s*.287
                arch(q,u,-.041,z,.413,H,.228,'Recess',7)
                archivolt(q,u,-.092,z+H-.228,.207,.227,.049,.101,'Obernkirchen',6)
                for k in (-1,1):
                    panel(q,u+k*.181,-.072,z,.049,.074,H-.199,'Obernkirchen')
        polygon(q,[(-.828,6.994),(.828,6.994),(0,7.985)],-.098,.311,'Porta sandstone')
        for s in (-1,1):
            rail(q,s*.852,-.161,6.986,0,-.161,8.048,.053,'Limestone',4)
        if j==0 and side<0: roundel(q,0,-.067,7.327,.361,True)
        else:
            rail(q,0,-.104,7.332,0,-.171,7.332,.211,'Basalt',10)
            rail(q,0,-.166,7.332,0,-.213,7.332,.074,'Obernkirchen',8)
        church(q,X,D,0,a)
    profile=[(6.974,1.174),(7.396,.941),(8.074,.748),(10.451,.126),(10.613,.064)]
    lathe(p,0,0,profile,'Turret copper',8,pi/8,stretch=1.121)
    for i in range(8):
        t=(i+.5)*pi/4
        u,v=cos(t),1.121*sin(t)
        for (z,r),(Z,R) in zip(profile,profile[1:]):
            rail(p,r*u,r*v,z,R*u,R*v,Z,.027,'Sheet copper',4)
    p.vertical(0,0,10.448,11.047,.021,'Leaf gold',.014,n=5)
    oval(p,0,0,10.664,.067,.067,.083,'Leaf gold',7)
    rail(p,-.109,0,10.901,.109,0,10.901,.017,'Leaf gold',4)
    church(p,x,base)

group('12  •  Roland')
# The sword, leather doublet, pointed kneecaps, shield and supporting
# pinnacle belong to a single figure on the south side of the tramway.
roland=site(-2.713,-27.446,0)
knight_scale=.447
p=city_parts()
lathe(p,0,0,[(0,2.022),(.168,2.018),(.171,1.803),(.351,1.797),
             (.352,1.558),(.543,1.542)],'Pedestal',12,pi/12)
frieze(p,0,.021,[(.538,2.137,1.961),(.636,2.041,1.874),
                  (.841,1.913,1.698),(.968,2.133,1.889)],'Roland stone')
panel(p,0,.623,.859,1.362,.618,5.984,'Cream stone')
for s in (-1,1):
    p.vertical(.606*s,.478,1.054,6.959,.161,'Roland stone',n=6)
# A small prisoner crouches below the hem.
oval(p,0,-.532,1.123,.303,.229,.177,'Sandstone',6)
for s in (-1,1):
    oval(p,s*.377,-.386,1.097,.217,.382,.147,'Roland stone',7)
    lathe(p,s*.352,-.113,[(1.103,.149),(1.379,.158),(1.924,.227),
          (2.178,.161),(2.96,.247),(3.393,.246)],'Roland stone',7)
    p.tube((s*.352,-.073,2.238),(s*.352,-.571,2.238),.264,'Cream stone',.047,n=6)
    panel(p,s*.349,-.14,1.217,.434,.441,.116,'Cream stone')
lathe(p,0,-.064,[(3.038,.771),(3.271,.747),(3.744,.622),(4.211,.578),
                 (4.783,.804),(5.173,.831),(5.378,.551)],'Roland stone',12,stretch=.624)
lathe(p,0,-.064,[(3.391,.759),(3.601,.721),(3.698,.687)],'Sandstone',12,stretch=.674)
panel(p,0,-.558,3.462,.214,.119,.192,'Leaf gold')
for i in range(6):
    u=(i-2.5)*.243
    rail(p,u,-.506+.317*u*u,3.126,.817*u,-.472+.231*u*u,3.392,.047,'Cream stone')
for z in (4.031,4.308,4.571,4.784,4.997):
    oval(p,0,-.564,z,.04,.04,.051,'Sandstone',5)
for s in (-1,1):
    joint=(s*.846,-.157,4.367)
    grip=(s*(.672 if s>0 else .98),-.788,4.421 if s>0 else 4.213)
    p.tube((s*.688,0,5.121),joint,.271,'Roland stone',.206,n=9)
    p.tube(joint,grip,.196,'Cream stone',.153,n=8)
    oval(p,*grip,.193,.179,.212,'Roland stone',7)
    oval(p,s*.728,-.016,5.041,.292,.27,.267,'Cream stone',8)
# Locks around the face, a simple band above the eyes and a long nose.
lathe(p,0,-.06,[(5.172,.266),(5.544,.219),(5.827,.296),(6.138,.291),
                (6.271,.227)],'Roland stone',10)
oval(p,0,-.144,5.993,.389,.346,.506,'Roland stone')
for s in (-1,1):
    for i in range(4):
        oval(p,s*(.344+.066*sin(i)),-.417+i*.181,5.856,.163,.177,.448,'Cream stone',7)
    rail(p,s*.069,-.474,6.121,s*.241,-.43,6.171,.028,'Sandstone',4)
    oval(p,s*.164,-.439,6.064,.039,.017,.031,'Basalt',6)
p.tube((0,-.396,6.113),(0,-.529,5.941),.027,'Roland stone',.064,n=5)
rail(p,-.11,-.454,5.813,.124,-.454,5.811,.023,'Sandstone',4)
lathe(p,0,-.111,[(6.189,.448),(6.303,.453),(6.536,.337),(6.597,.109)],
      'Cream stone',10)
p.vertical(0,-.106,6.27,6.357,.467,'Leaf gold',n=10)
# Unsheathed sword. The two facets meet in a brighter central ridge.
p.vertical(-.979,-.791,3.749,4.511,.078,'Dark oak',n=8)
rail(p,-1.328,-.783,4.429,-.671,-.783,4.429,.071,'Leaf gold',6)
oval(p,-.979,-.791,3.764,.129,.127,.147,'Leaf gold',7)
p.add([(-1.137,-.801,4.472),(-.981,-.887,4.472),(-.841,-.796,4.472),
       (-1.061,-.807,6.411),(-.98,-.871,6.602),(-.893,-.801,6.41),
       (-.979,-.811,6.879)],[(0,1,4,3),(1,2,5,4),(3,4,6),(4,5,6)],'Roland stone')
# The double-headed eagle is modelled as a shallow relief on the shield.
outline=[(-.744,.683),(-.713,-.154),(-.354,-.658),(0,-.924),
         (.386,-.661),(.728,-.141),(.789,.687),(0,.744)]
for m,k,y in [('Roland stone',1.121,-.924),('Eagle',1.043,-.987),('Leaf gold',1,-1.042)]:
    polygon(p,[(.687+u*k,3.62+v*k) for u,v in outline],y,.127,m)
for s in (-1,1):
    wing=[(0,-.516),(.234,-.34),(.146,-.286),(.096,-.06),(.467,-.126),
          (.577,.433),(.353,.139),(.237,.038),(.166,.28),(.364,.317),
          (.324,.477),(.114,.477),(.062,.179),(0,.226)]
    polygon(p,[(.687+s*u,3.62+v) for u,v in (wing if s>0 else wing[::-1])],
            -1.071,.047,'Eagle')
# The buttress fans out over his head to a pierced Gothic canopy.
lathe(p,0,.224,[(6.638,.814),(6.964,1.084),(7.184,1.143),
                 (7.307,1.017),(7.519,.711)],'Roland stone',8,pi/8)
lathe(p,0,.224,[(7.437,.613),(7.962,.514),(9.841,.113)],'Cream stone',8,pi/8)
for i in range(8):
    a=(i+.5)*pi/4
    x,y=1.021*cos(a),.224+1.021*sin(a)
    finial(p,x,y,7.129,1.453)
    rail(p,x*.749,.224+(y-.224)*.749,7.37,
         x*.091,.224+(y-.224)*.091,9.782,.063,'Roland stone')
    rail(p,x*.879,.224+(y-.224)*.879,6.931,x,y,6.931,.151,'Sandstone',7)
finial(p,0,.224,9.614,.596)
guardian=p.draw('Roland • imperial shield',*roland,axis+.04)
guardian.scale=(knight_scale,)*3

p=city_parts()
for i in range(12):
    a=(i+.5)*pi/6
    x,y=1.446*cos(a),1.446*sin(a)
    lathe(p,x,y,[(0,.073),(.08,.062),(.417,.042),(.447,.057),(.513,.031)],
          'Wrought iron',6)
    U,V=x,y
    for j in range(1,7):
        t=j/6
        X,Y=1.446*cos(a+pi/6),1.446*sin(a+pi/6)
        u,v=x+t*(X-x),y+t*(Y-y)
        low=.413-.394*(t-1/6)*(1+1/6-t)
        high=.413-.394*t*(1-t)
        rail(p,U,V,low,u,v,high,.011,'Wrought iron',4)
        U,V=u,v
p.draw('Roland • chain',*roland,axis)

group('13  •  The Town Musicians')
# A small bronze stack beside the west entrance. A profile view keeps
# the four silhouettes apart, right down to the donkey's burnished legs.
p=city_parts()
patina='Weser bronze'
panel(p,0,0,0,1.957,.987,.196,'Sandstone')
panel(p,0,0,.188,1.843,.818,.366,'Obernkirchen')
panel(p,0,0,.538,1.791,.777,.089,'Weser bronze')
oval(p,0,0,1.641,.747,.288,.437,patina)
for s in (-1,1):
    x=s*.511
    oval(p,x,0,1.574,.301,.294,.464,patina)
    for q in (-1,1):
        t=x+q*.081
        joint=t+.142 if s>0 else t-.012
        m='Satin brass' if s<0 else patina
        p.tube((t,.169*q,1.47),(joint,.17*q,.994),.129,patina,.078,n=7)
        p.tube((joint,.17*q,1.018),(t,.173*q,.666),.072,m,.064,n=7)
        panel(p,t-.041,.173*q,.594,.216,.16,.127,m)
p.tube((-.514,0,1.746),(-.911,0,2.189),.311,patina,.184,n=9)
oval(p,-.913,0,2.168,.243,.191,.262,patina)
p.tube((-.966,0,2.177),(-1.261,0,1.853),.197,patina,.123,n=9)
oval(p,-1.247,0,1.882,.163,.131,.142,'Burnished copper',7)
for s in (-1,1):
    p.tube((-.931,.114*s,2.314),(-.809,.227*s,2.88),.093,patina,.022,n=6)
    oval(p,-1.033,.157*s,2.208,.036,.029,.036,'Eagle',7)
p.tube((.611,0,1.814),(.841,0,1.298),.077,patina,.043,n=6)
p.tube((.841,0,1.339),(.962,0,1.014),.041,patina,.083,n=6)
# Dog, cat and cockerel face the same way as the donkey.
for i,(x,z,L,h) in enumerate([(.064,2.551,.471,.218),(.088,3.176,.274,.193)]):
    oval(p,x,0,z,L,h*.908,h,patina,8)
    for side in (-1,1):
        u=x+side*L*.741
        for s in (-1,1):
            p.tube((u,s*h*.491,z),(u-.034,s*h*.501,z-h*(2.706 if not i else 2.329)),
                   h*.404,patina,h*.199,n=6)
    p.tube((x-L*.651,0,z),(x-L,0,z+h*.867),h*.677,patina,h*.619,n=6)
    oval(p,x-L,0,z+h*.907,h*.817,h*.688,h*.794,patina)
    if not i:
        oval(p,x-L-h*.973,0,z+h*.693,h*.613,h*.376,h*.364,patina,7)
    for s in (-1,1):
        p.tube((x-L*.932,h*.409*s,z+1.21*h),
               (x-L*.786,h*.711*s,z+(2.163 if i else .529)*h),
               .078,patina,.011 if i else .063,n=6)
    u=x+L*.787
    p.tube((u,0,z),(u+.182,0,z+.227),.057,patina,.042,n=6)
    p.tube((u+.172,0,z+.218),(u+.163,0,z+.493),.043,patina,.021,n=5)
for s in (-1,1): rail(p,.011,.04*s,3.312,.061,.04*s,3.511,.028,patina,5)
oval(p,.067,0,3.581,.229,.131,.162,patina)
p.tube((-.013,0,3.531),(-.142,0,3.839),.112,patina,.076,n=6)
oval(p,-.146,0,3.845,.111,.091,.107,patina,7)
p.tube((-.183,0,3.841),(-.351,0,3.814),.04,'Satin brass',.004,n=5)
for i in range(3):
    p.vertical(-.194+i*.068,0,3.893,4.018,.04,patina,.013,n=5)
    p.tube((.181,0,3.589),(.43+.055*i,0,3.897-.113*i),.066,patina,.021,n=6)
quartet=site(-26.691,-10.932,0)
ob=p.draw('Town Musicians • four voices',*quartet,.097)
ob.scale=(.621,)*3

group('14  •  Hanseatenkreuz')
surface('Brick cross','b6462f',.797,texture=('793329',(1.779,2.981,1.192),.016))
surface('Slate strip','514c48',.811,texture=('332e29',(2.513,1.934,1.117),.014))


def inlay(p,x,y,X,Y,w,h,m):
    d=hypot(X-x,Y-y)
    u=(Y-y)*w*.5/d
    v=(x-X)*w*.5/d
    p.add([(x+u,y+v,h),(X+u,Y+v,h),(X-u,Y-v,h),(x-u,y-v,h)],[(0,1,2,3)],m)


def annulus(p,x,y,r,R,h,m,n=80):
    points=[(x+w*cos(i*2*pi/n),y+w*sin(i*2*pi/n),h)
            for i in range(n+1) for w in (r,R)]
    p.add(points,[(j,j+1,j+3,j+2) for j in range(0,2*n,2)],m)


p=city_parts()
for r,w,m in [(2.778,.327,'Blue grey granite'),(3.177,.484,'Weser setts'),
              (3.678,.139,'Slate strip'),(3.819,1.921,'Weser setts'),
              (5.786,.233,'Blue grey granite'),(7.128,.147,'Slate strip'),
              (8.492,.529,'Blue grey granite'),(11.672,.194,'Blue grey granite'),
              (15.844,.268,'Blue grey granite'),(21.618,.356,'Weser setts')]:
    annulus(p,0,0,r,r+w,.024,m)
for i in range(64):
    t=2*pi*i/64
    X,Y=cos(t),sin(t)
    inlay(p,3.874*X,3.874*Y,5.746*X,5.746*Y,.067,.031,'Blue grey granite')
    if i%2==0:
        inlay(p,6.109*X,6.109*Y,8.421*X,8.421*Y,.054,.029,'Blue grey granite')
for i in range(4):
    a=i*pi/2
    for k,h,m in [(1.131,.022,'Cream stone'),(1.,.032,'Brick cross')]:
        p.add([(*move(0,0,a,x*k,y*k),h)
               for x,y in [(0,0),(.617,.612),(1.211,2.014),(-1.212,2.014),(-.616,.61)]],
              [(0,1,2,3,4)],m)
rathaus(p,'Marble tiles • Hanseatic cross',-.947,-45.637)
p=city_parts()
for s in (-1,1):
    for k in (0,.546):
        x=s*(32.217+k)
        inlay(p,x,-21.547,x,-74.118,.117,.028,'Slate strip')
        inlay(p,0,-71.317-k,x,-71.317-k,.149,.022,'Blue grey granite')
for i in range(-27,28):
    x=i*1.831
    inlay(p,x,-22.139,x,-73.486,.013,.011,'Blue grey granite')
for j in range(29):
    y=-22.683-j*1.781
    inlay(p,-51.181,y,51.193,y,.016,.012,'Blue grey granite')
rathaus(p,'Marble tiles • market paving')

group('15  •  A Hansa tram on the line to Domsheide')
surface('Hanse red','df3426',.327,.224,('ab1920',(4.192,1.371,3.183),.017))
surface('Porcelain white','f8f4eb',.342,.279,('e6dcd4',(3.111,2.637,1.328),.016))
surface('Tram glass','45627b',.184,.352,('0f2539',(.713,2.113,.413),.006))
surface('Livery stripe','ff792e',.347,.143,glow=.151)
surface('Tail light','e53525',.272,.156,glow=2.466)
ways=(-15.219,-18.817)


def track(x):
    # Ease the rails into the approaches beyond the square.
    return .017*max(0,-x-36.178)**2-.021*max(0,x-44.613)**2


centre=sum(ways)*.5
tracks=[y-centre for y in ways]
supports=(-54.741,-35.112,-14.761,12.186,40.143,57.176)
stations=sorted([i*1.61 for i in range(-40,46)]+list(supports))
route=[(x,centre+track(x)) for x in stations]
bands=[(0,.015,7.236,'Weser setts')]
for y in tracks:
    for t in (-.7175,.7175):
        bands.extend([(y+t,.033,.191,'Slate strip'),(y+t,.044,.089,'Old pewter')])
p=city_parts()
wires=city_parts()
offset=tramway(p,wires,route,bands,tracks,5.294,wire_mat='Wrought iron',wire_radius=.024)
rathaus(p,'Marble tiles • tram rails')
for x in supports:
    i=stations.index(x)
    wires.vertical(*offset(i,4.345,0),6.298,.106,'Wrought iron',.062,n=6)
    for z,t,r in [(5.538,-2.293,.058),(3.616,2.026,.049),(6.186,-2.279,.027)]:
        wires.tube(offset(i,4.345,z),offset(i,t,5.538),r,'Wrought iron',n=5)
    for t in tracks:
        wires.vertical(*offset(i,t,5.269),5.636,.074,'Basalt',n=5)
rathaus(wires,'Obernstraße • trolley wire')

# Rounded corners on the cream nose, red skirts, inset doors and
# a ribbed articulation. The diamond collector touches the live wire.
p=city_parts()
for s in (-1,1):
    mid=4.418*s
    def coach(z,w,L):
        return [(mid+u*L,v*w,z) for u,v in
                [(-1,-.56),(-.963,-.897),(-.884,-1),(.884,-1),(.963,-.897),
                 (1,-.56),(1,.56),(.963,.897),(.884,1),(-.884,1),(-.963,.897),(-1,.56)]]
    rings(p,[coach(.296,.931,3.919),coach(.472,1.142,4.022),coach(1.131,1.173,4.051)],
          'Hanse red')
    rings(p,[coach(1.127,1.172,4.049),coach(1.374,1.161,4.027),
             coach(2.816,1.141,3.981),coach(2.976,1.086,3.941)],'Porcelain white')
    rings(p,[coach(2.972,1.087,3.943),coach(3.154,.809,3.733)],'Old pewter')
    for t in (-1,1):
        y=t*1.167
        for j in range(6):
            x=mid+(j-2.5)*1.124
            if (s<0 and j==0) or (s>0 and j==1):
                panel(p,x,y,.436,1.04,.059,2.342,'Eagle')
                for a in (-1,1):
                    panel(p,x+a*.237,y+t*.044,.492,.416,.041,2.194,'Porcelain white')
                    panel(p,x+a*.237,y+t*.073,1.431,.336,.053,1.151,'Tram glass')
            else:
                panel(p,x,y,1.441,1.069,.061,1.213,'Recess')
                panel(p,x,y+t*.029,1.493,.951,.042,1.101,'Tram glass')
                panel(p,x,y+t*.061,2.392,.981,.051,.057,'Wrought iron')
        panel(p,mid,y+t*.026,1.301,7.137,.057,.079,'Hanse red')
        for k in (-1,1):
            x=mid+k*2.384
            rail(p,x,.557*t,.392,x,.988*t,.392,.348,'Eagle',16)
            rail(p,x,.918*t,.392,x,1.031*t,.392,.192,'Wrought iron',9)
    x=mid+s*4.014
    panel(p,x,0,1.473,.089,1.408,1.136,'Tram glass')
    panel(p,x+s*.036,0,1.479,.071,.067,1.119,'Wrought iron')
    panel(p,x,0,2.617,.098,1.172,.214,'Basalt')
    panel(p,x+s*.049,0,2.678,.036,.668,.071,'Livery stripe')
    for t in (-1,1):
        rail(p,x,.544*t,.837,x+s*.168,.544*t,.837,.104,
             'Lantern' if s<0 else 'Tail light',8)
    panel(p,x+.061*s,0,.377,.341,1.81,.179,'Wrought iron')
    panel(p,mid,0,3.134,1.723,1.314,.216,'Old pewter')
panel(p,0,0,.463,1.116,1.777,2.328,'Wrought iron')
for i in range(-2,3):
    panel(p,.171*i,0,.411,.083,2.067,2.499,'Old pewter')
for t in (-1,1):
    for s in (-1,1):
        rail(p,-3.081,t*.379,3.304,-3.081+s*1.381,t*.423,4.353,.064,'Wrought iron')
        rail(p,-3.081+s*1.381,t*.423,4.353,-3.081,t*.377,5.224,.051,'Wrought iron')
rail(p,-3.081,-.672,5.231,-3.081,.672,5.231,.065,'Wrought iron')
rathaus(p,'Hansa • two-section tram',28.937,ways[1])

group('16  •  Rooftops of the Altstadt')
surface('Butter yellow','ffdda6',.756,texture=('cfad7d',(3.284,2.761,.926),.028))
surface('Oyster','e9dacb',.729,texture=('b6a586',(1.731,2.478,.718),.027))
surface('Thyme','b8c39c',.731,texture=('7f9865',(1.532,3.571,.664),.026))
surface('Powder','c6d5d9',.763,texture=('8197ae',(3.416,.817,.714),.023))
surface('Sun-dried','df9669',.719,texture=('b76c4d',(2.619,1.881,1.049),.024))
city_bond(surface('School slate','5b6174',.504,.337,('2d3645',(4.193,1.211,.873),.012)),course=.176)
surface('Tower granite','c7c6bd',.643,.216,('989ba8',(3.764,2.192,3.227),.009))
surface('Shadow glass','5d738d',.251,.414,('23374d',(.922,1.311,.611),.003))
surface('Silver glass','9bb7c8',.219,.452,('496382',(1.972,1.762,2.733),.006))

surface('Milk plaster','fff4de',.764,texture=('dbcaab',(2.347,.871,1.913),.021))
surface('Mint plaster','a5bdab',.718,texture=('709279',(.874,1.832,2.296),.026))
surface('Warm brick','bb5b42',.787,texture=('733f36',(2.748,1.871,3.684),.034))
surface('Harbour blue','5a7698',.719,texture=('415875',(2.561,1.746,1.733),.019))
city_bond(surface('Slate grey','84949e',.481,.344,('454853',(.815,.827,1.335),.017)),course=.176)
surface('Weathered timber','664032',.758,texture=('3d291f',(1.597,3.738,.329),.027))
surface('Ship paint','24493e',.537,texture=('17251d',(.618,1.227,.816),.012))
city_bond(surface('Rose tiles','d77556',.732,texture=('b14631',(2.477,3.612,2.764),.023)),course=.176)
city_bond(surface('Westphalian red','9e4935',.71,texture=('723326',(3.261,1.713,4.184),.024)),course=.176)
finishes=['Milk plaster','Butter yellow','Oyster','Warm brick','Hanse brick','Mint plaster',
          'Sun-dried','Rathaus red','Powder','Oyster','Milk plaster','Thyme']
roofs=['Pantiles','redtile','Rose tiles','Westphalian red','Old pewter','Crown tiles','School slate']
lane=District('Altstadt • houses',314,.126,spaced_dormers=True,roof_course=.166)
plots=Plots()
# The two churches and the roofs of the market halls have priority
# over the distant rows and trees filling gaps between side streets.
plots.reserve(*move(*dom,tilt,0,6.3),7.92,13.07,tilt,fixed=True)
plots.reserve(-17.841,12.681,4.421,6.267,.243,fixed=True)
plots.reserve(*hall,17.114,7.259,axis,fixed=True)
annex=site(1.237,13.881,0)
plots.reserve(*annex[:2],13.056,3.54,axis,fixed=True)
haze=Random(4621)


def rooftops(a,b,d,width,h,town):
    x=a
    while x<b-1.844:
        W=min(b-x,width*haze.uniform(.81,1.183))
        L=haze.uniform(.596,.82)*width
        X=x+.5*W
        D=d+haze.uniform(-.157,.19)
        H=h*haze.uniform(.709,1.171)
        typ=haze.choice(['hip','front','front','gable','gable'])
        m=haze.choice(finishes)
        tile=haze.choice(roofs)
        A=haze.uniform(-.116,.132)
        rise,stacks=haze.uniform(.293,.463)*L,haze.randrange(3)
        w,depth=fit_plot(W,L,A,.073)
        if plots.reserve(X,D,w+.169,depth+.169,A):
            town.house(X,D,.118 if d>35 else .172,w,depth,H,3,m,tile,A,style=typ,rise=rise,
                       bays=4,chimneys=stacks,dormers=d<26 and X%5<1.414,roof_detail=d<17)
        x+=W+haze.uniform(.151,.689)


for d,w,h,last,first in [(7.742,4.417,3.619,-22,16),(3.237,4.786,3.85,-22.913,32),(-1.35,4.313,4.143,-23,31)]:
    rooftops(-57,last,d,w,h,lane)
    rooftops(first,57,d,w,h,lane)

# The two unequal towers and three roofs of Unser Lieben Frauen sit
# behind the west end of the Rathaus.
p=city_parts()
for j in (-1,0,1):
    panel(p,j*1.331,1.127,.027,1.371,5.692+.006*(j==0),3.211,'Porta sandstone')
    frieze(p,j*1.331,1.127,[(3.174,1.457,5.976),(4.34,.084,5.478)],'School slate')
    for s in (-1,1):
        arch(p,j*1.331+s*.312,-1.734,.813,.471,2.115,.38,'Recess')
for i in (-1,1):
    x=i*1.447
    H=5.312 if i<0 else 3.967
    panel(p,x,-1.213,0,1.296,1.661,H,'Porta sandstone')
    panel(p,x,-1.214,H-.12,1.463,1.778,.156,'Limestone')
    for j in (-1,1):
        u=x+j*.253
        arch(p,u,-2.071,H-1.213,.411,.883,.211,'Recess',6)
    if i<0:
        roundel(p,x,-2.054,H-1.772,.411,True)
        frieze(p,x,-1.211,[(H,1.551,1.883),(H+.741,1.122,1.232)],'Sheet copper')
        lathe(p,x,-1.211,[(H+.617,.728),(H+1.038,.594),(H+3.88,.071)],
              'Turret copper',8,pi/8)
        p.vertical(x,-1.211,H+3.699,H+4.236,.051,'Leaf gold',.012,n=5)
    else:
        frieze(p,x,-1.211,[(H,1.541,1.793),(H+1.353,.107,.11)],'Oxide')
lane.finish(p,-17.611,11.744,square,.243)

# Rathaus extension. Arcaded windows and a lower series of roofs
# complete the eastern flank before the cathedral precinct.
p=city_parts()
for j in range(3):
    u=(j-1)*4.272
    panel(p,u,0,0,4.283,3.214,4.117,'Hanse brick')
    panel(p,u,0,3.976,4.411,3.467,.228,'Limestone')
    frieze(p,u,0,[(4.182,4.437,3.431),(5.616,2.716,.263)],'Oxide')
    for i in range(4):
        x=u+(i-1.5)*.934
        for z in (.427,1.641,2.756):
            arch(p,x,-1.627,z,.567,.956,.271,haze.choice(glazing),7)
            panel(p,x,-1.661,z-.047,.662,.122,.071,'Cream stone')
p.draw('Neues Rathaus • wing',*annex,axis)
# A lower link under the two cornices leaves the upper roofs clear.
p=city_parts()
panel(p,0,-1.994,0,4.114,.931,3.843,'Hanse brick')
panel(p,0,-1.994,3.796,4.225,.941,.116,'Old pewter')
p.draw('Neues Rathaus • passage',*annex,axis)

group('16  •  From the Altstadt to the Blockland')
surface('Verdigris','7fae98',.55,.2,('4f8a78',(2,2,3),.008))
town=bd.City('Bremen',2805,near=24.,far=130.,start=12.6,top=.39,level=square-.03,turn=.29,cell=(14.5,12.),
             storey=.98,pitch=.74,street=.95,shrink=.078,haze=(.03,.58))
scale_at=town.lens.scale


def spot(u,d):
    """The place at depth d that appears u metres right of the middle of the frame."""
    return u/scale_at(d,town.ground(0,d)),d


for x,d,w,l,a in ((*hall,17.4,7.6,axis),(*move(*dom,tilt,0,6.3),8.4,13.6,tilt),(-17.841,12.681,4.9,6.8,.243),
                  (*annex[:2],13.4,4.,axis)):
    town.reserve(x,d,w,l,a)


def station():
    """The central station: a tall arched window between two towers, brick wings, green roofs."""
    p=bd.hall(3.3,3.6,2.3,wall='bd8560',roof='7f9a90',trim='e6d2b2')
    for s in (-1,1):
        p.block(s*1.95,-1.5,1.15,.56,.7,2.3,'c48f69')
        frieze(p,s*1.95,-1.5,[(2.3,.7,.84),(2.42,.6,.72),(2.78,.1,.12)],'Verdigris')
        p.block(s*4.1,-1.1,.56,3.8,1.3,1.12,'bd8560')
        frieze(p,s*4.1,-1.1,[(1.12,3.95,1.45),(1.5,3.4,.2)],'Verdigris')
        for i in range(6):
            p.block(s*(2.6+.6*i),-1.77,.5,.3,.03,.5,'honey' if i%2 else 'smoke')
    return p


def arena():
    """The ÖVB Arena hangs its roof from six leaning concrete arms."""
    p=city_parts()
    p.add([(x,y,z) for y,z in ((-1.6,0),(1.6,0),(1.9,1.),(-2.1,1.9)) for x in (-2.6,2.6)],
          [(0,2,3,1),(2,4,5,3),(4,6,7,5),(6,0,1,7),(0,6,4,2),(1,3,5,7)],'dedbd2')
    p.block(0,-1.93,.95,4.9,.05,.9,'honey')
    for i in range(6):
        x=-2.4+.96*i
        p.tube((x,-1.5,0),(x,-2.55,2.35),.12,'cfcac0',.09,n=4)
        p.tube((x,-2.5,2.3),(x,1.9,1.05),.07,'cfcac0',n=4)
    return p


def drop_tower(h):
    """The Fallturm of the university: a needle of concrete with a pointed glass top."""
    p=city_parts()
    lathe(p,0,0,[(0,.034*h),(.86*h,.032*h)],'eeebe3',12)
    lathe(p,0,0,[(.86*h,.036*h),(.9*h,.036*h)],'6f8ea3',12)
    lathe(p,0,0,[(.9*h,.034*h),(h,.002*h)],'c9d6dc',12)
    p.block(0,0,.88*h,.075*h,.075*h,.012*h,bd._spark('ffd9a0',5.))
    p.block(0,0,h,.02*h,.02*h,.02*h,bd._spark('ff4a30',9.))
    return p


def universum(l):
    """The science museum beside it, a silver shell between water and trees."""
    p=city_parts()
    rows=[]
    for t in (-1,-.75,-.4,0,.4,.75,1):
        r=sqrt(max(.004,1-t*t))
        rows.append([(l*(.5*t+.1*(1-t*t)*cos(a)),.3*l*r*cos(a),l*(.2+.16*t*t+.2*r*sin(a))) for a in [k*pi/4 for k in range(8)]])
    rings(p,rows,'c4d0d6')
    return p


def silos():
    """Grain silos on the harbour, with a tall head house."""
    p=city_parts()
    for i in range(7):
        for y in (-.42,.42):
            p.vertical(-2.6+.84*i,y,0,2.1,.42,'d8d0c0',n=10)
    p.block(-.1,0,2.35,5.9,1.3,.5,'c7bca8')
    p.block(3.3,0,1.9,1.3,1.6,3.8,'b5654a')
    p.block(3.3,0,3.88,1.45,1.75,.14,'e6ddcb')
    return p


# The zigzag moat of the Wallanlagen, with old trees and the windmill on its bastion.
moat=[(-52,31),(-41,34),(-36,30.5),(-28,35.5),(-22,32),(-14.5,38.5),(-6,36),(1,40.5),(9,37.5),(17,41),(25,36),(33,37.5),(41,32.5),(52,33)]
town.river(moat,2.4,trees=False)
mill=spot(-7.75,37.6)
depot=spot(-3.45,58.)
town.hill(*mill,3.6,1.5)
town.put(bd.windmill(5.7),*mill,.34,name='Mühle am Wall',haze=.03,flood=.35,clear=.9)
grove=Random(5190)
for (x,d),(u,v) in zip(moat,moat[1:]):
    for i in range(10):
        t=(i+grove.random())/10
        side=(1.8+grove.uniform(0,2.6))*(-1 if i%2 else 1)
        a,b=x+(u-x)*t,d+(v-d)*t+side
        # Leave the mill and the view of the station open.
        if hypot(a-mill[0],b-mill[1])>3.2 and abs(a*scale_at(b)+3.45)>1.5:
            town.tree(a,b,grove.uniform(.78,1.16))

town.put(station(),*depot,.14,name='Hauptbahnhof',flood=.35,haze=.1,scale=1.2)
town.put(arena(),*spot(-10.9,57.),.3,name='ÖVB-Arena',flood=.2)
town.put(bd.skyscraper(3.1,1.5,.9,style='ribbon',tone='d9d6cd',pitch=.3,storey=.26,podium=False,lit=.4),*spot(1.35,57.),.3,name='Siemens-Hochhaus')
town.put(bd.domed(1.5,2.6,wall='f1e9da',cap='copper'),*spot(-.75,62.5),.12,name='Parkhotel',flood=.35)
for u,d,h,kind,w,roof in ((-13.6,45.,5.2,'needle','a9533f','5f8578'),(12.3,47.,5.4,'spire','a9533f','5f8578'),(17.2,63.,3.6,'needle','e9dfcc','55606c'),
                          (10.4,70.,2.9,'pyramid','b0603f','a65a41'),(-17.,56.,4.2,'spire','b0603f','5f8578')):
    town.put(bd.church(h,wall=w,roof=roof,cap='copper',head=kind,storeys=3),*spot(u,d),grove.uniform(-.6,.6),name='Bremen • church',flood=.3)
# The Bürgerpark, a wood with clearings between the station and the meadows.
hotel=spot(-.75,62.5)
for i in range(34):
    for j in range(13):
        x,d=-23.4+1.13*(i+grove.uniform(-.45,.45)),61.4+1.04*(j+grove.uniform(-.45,.45))
        u=x*scale_at(d,town.ground(0,d))
        if -12.4<u<5.6 and sin(.9*x+.35*d)+sin(1.3*d-.5*x)<1.15 and not (abs(x-hotel[0])<2.1 and d<hotel[1]+1.2):
            town.tree(x,d,grove.uniform(.36,.6)*(1.-.03*(d-61)))
# The university, beyond the park.
town.put(drop_tower(4.9),*spot(2.75,81.),0.,name='Fallturm',haze=.1,flood=.3)
town.put(universum(1.4),*spot(1.7,77.4),.4,name='Universum',haze=.2)
for u,d,h,w,l,style,tone in ((.75,80.,.62,1.9,.7,'ribbon','e9e6de'),(3.55,79.,.55,1.7,.8,'stone','d9b592'),(4.5,82.,.7,2.,.7,'ribbon','e4e2dc'),
                             (2.05,83.,.8,1.5,.6,'glass','7f9aa8'),(5.3,79.,.5,1.8,.8,'stone','c98a6c')):
    town.put(bd.skyscraper(h,w,l,style=style,tone=tone,pitch=.2,storey=.17,podium=False,lit=.5),*spot(u,d),.2,name='University',haze=.24)
town.put(bd.chimney(2.5),*spot(3.9,84.),name='University • chimney',haze=.24)
# Harbour, with the television tower in Walle.
town.put(silos(),*spot(-19.3,67.),.3,name='Überseehafen • silos',flood=.15,scale=.8)
for u,d,h in ((-17.4,70.,2.9),(-16.2,73.,2.8),(-20.6,74.,2.8)):
    town.put(bd.crane(h,'slewing',tone='5b7f8c'),*spot(u,d),grove.uniform(-.6,.9),name='Überseehafen • crane',haze=.24)
town.put(bd.tv_tower(6.1,pods=2,pod=.6),*spot(-14.6,78.),name='Fernmeldeturm Walle',haze=.22)
# High-rise estates of the Vahr on the right, led by Aalto's fan of a tower.
town.put(bd.skyscraper(4.1,2.,.8,style='fins',tone='f0ebe0',pitch=.22,storey=.2,podium=False,lit=.45),*spot(17.2,71.),-.3,name='Aalto-Hochhaus',haze=.24)


def district(x,d):
    u=x*scale_at(d,town.ground(0,d))
    if d<30 and -11<x<16:
        return 'square'
    if abs(d-(38-.004*x*x))<3.4:
        return 'park'
    if d<36:
        return 'old'
    if d<63:
        return town.rng.choice(('quarter','quarter','quarter','quarter','villas','park'))
    if u<-15.5:
        return town.rng.choice(('industry','industry','quarter'))
    if u<-12.5:
        return 'quarter'
    if u<5.8:
        return 'field'
    if u<15.5:
        return town.rng.choice(('villas','villas','quarter','park'))
    return town.rng.choice(('estate','villas','park'))


town.fill(district,where=lambda x,d: 12.6<d<75,floors=(2,3,3,4),slabs=(4,6,8,9),roof=('gable','hip','gable'),
          old=('gabled','gable','gabled'),lit=.34,lamps=6,paving='b0a496',lawn='7f9156',crops=('66804a',),
          walls=('f0e5d1','e8d2ab','cf8a66','a9533f','e2e2dc','dcc6a2','b96a4c'),roofs=('b5553c','a44a36','c26c4a','5c6470','93503c'))
town.stats()
# Below the ragged edge of the first streets.
mesh('Bremen • ground',[xyz(x,d,town.ground(0,d)-.12) for d in (11.,18.,23.,27.) for x in (-64,64)],
     [(2*i,2*i+1,2*i+3,2*i+2) for i in range(3)],bd._matter('b0a496',town.haze,town.sky,shade=.82,grain=.8))

# Long wet meadows between straight ditches, a canal, farmsteads and turbines.
land=bd.City('Blockland',771,near=74.5,far=130.,level=0.,top=.39,turn=.13,shrink=.5,cell=(3.1,13.),storey=.34,pitch=.27,
             street=.09,warp=.05,haze=(.24,.52),paint=74.5)
land.base=town.base
land.spark=lambda *place: None  # no street lamps in the meadows
# A country canal has grass right down to the water, not the quays of a city.
land._river=lambda points,width,drop,trees,street,levels: land._water(bd._walk(points,1.),width/2,drop)
for way,width in (((spot(-1.75,74.5),spot(-2.05,87.)),.95),((spot(-2.05,87.),spot(-2.3,104.)),.75),((spot(-2.3,104.),spot(-2.5,130.)),.55)):
    land.river(way,width,drop=.06,trees=False)
draw=Random(16)
for i in range(46):
    u,d=draw.uniform(-23,23),76+52*draw.random()**1.3
    x,_=spot(u,d)
    for j in range(draw.randint(5,16)):
        land.tree(x+draw.uniform(-1.6,1.6),d+draw.uniform(-.5,.5),draw.uniform(.2,.42)*land.size(d))
land.fill(lambda x,d: 'villas' if draw.random()<.12 else 'field',crops=('88ab52','76a04c','9ab75e','90ad58','7fa65c'),paving='86a3b0',
          lawn='7f9a58',walls=('efe6d6','b96a4c'),roofs=('a65a41','8c4c3a'),floors=(1,1,2),leafy=.35,lamps=0,glow=.05)
for u,d,h in ((-9.6,96.,3.1),(-8.55,104.,3.),(-6.6,99.,3.1),(-5.5,110.,2.8),(-4.4,101.,3.),(.2,108.,2.9),(1.2,115.,2.7),(-12.1,103.,3.),(-13.2,112.,2.8),
              (10.2,106.,2.9),(11.6,113.,2.8)):
    bd.put(bd.turbine(h,angle=draw.uniform(0,2),tone='e9ebea'),'Blockland • turbine',*spot(u,d),town.ground(0,d),draw.uniform(-.3,.5),haze=.1)
bd.put(bd.windmill(1.7),'Blockland • mill',*spot(-6.,92.),town.ground(0,92.),.4,haze=.2)
bd.hills('Weyerberg',[(-34,.12),(-22,.2),(-12,.14),(-7,.2),(-4.6,.34),(-3.2,.4),(-1.8,.26),(2,.14),(9,.22),(16,.3),(24,.2),(34,.26)],
         d=160.,foot=.3893,haze=.54,lights=18,seed=9)

group('17  •  Bürgerschaft')
# Slender concrete uprights, recessed dark glass, a row of folded
# gables and an open ground-floor colonnade facing the market.
surface('Natural concrete','d4d3c9',.781,texture=('afa99e',(2.381,4.788,3.617),.022))
surface('Parliament bronze','635244',.473,.616,('392c24',(.873,.821,.916),.013))
p=city_parts()
council=(19.344,-8.473)
south=-1.413
plots.reserve(*council,13.858,5.542,south,fixed=True)
panel(p,0,.494,.018,12.631,4.061,4.611,'Shadow glass')
panel(p,0,-1.513,1.043,12.897,1.86,3.582,'Parliament bronze')
for z,h in [(.964,.181),(4.589,.163)]:
    panel(p,0,.019,z,13.326,5.344,h,'Natural concrete')
for i in range(15):
    u=(i-7)*.915
    for s in (-1,1):
        for j in range(2):
            m=haze.choice(['Shadow glass','Shadow glass','Silver glass','cool'])
            panel(p,u,2.513*s,1.197+1.727*j,.813,.169,1.548,m)
            panel(p,u,2.491*s,.141,.826,.044,.736,'Tram glass')
    for s in (-1,1):
        panel(p,u+s*.446,-2.619+.002*s,.012,.102,.177,4.673,'Parliament bronze')
    panel(p,u,-2.639,1.177,.054,.202,3.422,'Parliament bronze')
for i in range(-3,4):
    u=i*1.864
    panel(p,u,-2.593,0,.181,.324,4.747,'Natural concrete')
    polygon(p,[(u-.944,4.73),(u+.944,4.73),(u,5.483)],-2.516,5.211,'Slate grey')
    for s in (-1,1):
        rail(p,u+s*.956,-2.667,4.73,u,-2.667,5.491,.073,'Natural concrete',4)
for s in (-1,1):
    for j in range(6):
        y=(j-2.5)*.876
        panel(p,s*6.423,y,1.213,.273,.762,3.241,
              'Tower granite' if j%3 else 'Shadow glass')
        panel(p,s*6.583,y,.137,.143,.092,4.521,'Natural concrete')
p.draw('Bürgerschaft • folded roofline',*council,square,south)

group('18  •  The gabled houses')
surface('Weser gold','f2cf7f',.691,texture=('b99764',(2.181,3.274,2.498),.016))
surface('Flemish white','f8f3df',.732,texture=('c9b9a3',(1.74,3.19,2.862),.023))
surface('Deep red','ac3831',.744,texture=('6e2425',(3.442,4.112,.783),.022))
city_bond(surface('Black tile','454354',.486,.208,('222334',(7.115,1.178,3.616),.012)),course=.176)
surface('Teal tile','518777',.521,.412,('27504e',(.419,1.117,.916),.014))
west=Random(2685)
for i,(d,w,h,wall,roof,top) in enumerate([
        (-14.433,4.891,5.237,'Flemish white','dutch','School slate'),
        (-19.819,5.271,5.648,'Hanse brick','step','Crown tiles'),
        (-25.261,5.161,5.412,'Weser gold','front','Rose tiles'),
        (-30.615,5.097,5.971,'Milk plaster','dutch','Black tile'),
        (-36.628,6.253,5.759,'Rathaus red','step','Westphalian red')]):
    X=-18.389+.039*(-d-14.477)
    plots.reserve(X,d,w+.211,6.371,1.523,fixed=True)
    city_house(X,d,square,w,5.563,h,wall,roof,1.523,floors=4,bays=4,
               roof_mat=top,roof_h=.558*w,detail=2,trim_mat='Limestone',
               balconies=i%2==1,chimney=2,seed=384+i,skylights=i in (1,3))
for i,(x,d,w,l,h,wall,kind,a) in enumerate([
        (-15.163,3.436,3.672,4.511,3.614,'Milk plaster','hip',.178),
        (-19.747,.857,4.874,4.973,3.673,'Rathaus red','step',.116),
        # Follow the lane as it turns towards Böttcherstraße.
        (21.352,-19.967,5.872,7.228,5.512,'Mint plaster','dutch',-1.931),
        (18.898,-26.477,5.367,6.852,5.281,'Milk plaster','front',-1.921),
        (16.716,-32.452,5.447,6.887,5.349,'Sun-dried','step',-1.91),
        (14.873,-38.192,5.176,6.715,4.841,'Hanse brick','step',-1.881)]):
    plots.reserve(x,d,w+.225,l+.764,a,fixed=True)
    city_house(x,d,square,w,l,h,wall,kind,a,floors=4 if h>4 else 3,bays=4,
               roof_mat=west.choice(roofs),roof_h=w*.368,dormers=3,
               detail=1,balconies=i>2,trim_mat='Flemish white',slate_dormers=True,
               skylights=i in (2,3,5))
# Additional roofs on either side of the tramway. Leave the opening
# between the square and the front of St Petri clear.
for j in range(6):
    d=-9.181-j*6.284
    for s in (-1,1):
        x=(27.247 if j==0 else 21.818) if s<0 else [23.641,26.557,26.238,24.326,22.138,20.862][j]
        while x<51:
            W=west.uniform(4.192,6.198)
            L=west.uniform(4.176,5.318)
            H=west.uniform(4.134,6.431)
            u=s*(x+W*.5)
            a=west.uniform(-.132,.131)
            w,depth=fit_plot(W,L,a,.076)
            # Recess the north wall beside the bend on Obernstraße.
            if j==0 and s<0 and x<33:
                depth-=1.652
            wall=west.choice(finishes)
            if x<34:
                style,tile=west.choice(['step','hip','front','gable']),west.choice(roofs)
                if plots.reserve(u,d,w+.24,depth+.392,a):
                    city_house(u,d,square,w,depth,H,wall,style,a,floors=4,bays=4,
                               roof_mat=tile,roof_h=.381*w,dormers=3,slate_dormers=True,detail=1)
            else:
                tile,style=west.choice(roofs),west.choice(['front','hip'])
                if plots.reserve(u,d,w+.182,depth+.182,a):
                    lane.house(u,d,square,w,depth,H,4,wall,tile,a,style=style,rise=.378*w,bays=4)
            x+=W+west.uniform(.516,1.372)

group('19  •  Ratskeller terraces')
surface('Linen','fff1d2',.752,texture=('f3d793',(2.1,2.944,1.12),.018))
surface('Mustard','f5b639',.726,texture=('cf7718',(2.395,2.183,3.388),.017))
surface('Green cloth','547c58',.738,texture=('245039',(3.582,2.416,1.678),.017))
surface('Auburn','a05631',.741,texture=('60422d',(5.461,3.674,.429),.019))
surface('Buttercream','e7c886',.736,texture=('b48d55',(1.17,.611,3.678),.019))
market=Random(47312)

def cafe_table(p,x,y,paint,detail):
    p.vertical(x,y,0,.317,.036,'Wrought iron',n=5)
    p.vertical(x,y,.299,.342,.251,'Linen',n=9)
    p.vertical(x,y,.327,.479,.043,'Harbour blue',.024,n=5)
    for s in (-1,1):
        X=x+s*.392
        p.block(X,y,.19,.252,.264,.042,paint)
        for u in (-1,1):
            Y=y+u*.113
            p.block(X+.112*s,Y,.223,.031,.034,.463,paint)
            p.block(X-.112*s,Y,.091,.031,.034,.184,paint)
        if detail:
            p.block(X+.107*s,y,.341,.043,.26,.061,paint)
        p.block(X+.109*s,y,.447,.039,.273,.058,paint)


def umbrella(p,x,y,z,r,m):
    p.vertical(x,y,0,z,.031,'Dark oak',n=6)
    p.vertical(x,y,z+.018,z+.111,.039,'Leaf gold',.027,n=5)
    for j in range(12):
        a=j*pi/6
        b=(j+1)*pi/6
        u,v=r*cos(a),r*sin(a)
        U,V=r*cos(b),r*sin(b)
        p.add([(x,y,z+.084),(x+u,y+v,z-.211),(x+U,y+V,z-.211),
               (x+U,y+V,z-.297),(x+u,y+v,z-.297)],
              [(0,1,2),(1,4,3,2)],m if j%2 else 'Linen')


def tables(label,x,y,n,direction,cloth):
    p=city_parts()
    for j in range(n):
        u=(j+.5-.5*n)*2.088
        paint=market.choice(['Auburn','Teal tile','Dark oak'])
        for t in (-1,1):
            cafe_table(p,u,t*.642,paint,True)
        umbrella(p,u,0,market.uniform(1.091,1.213),market.uniform(.911,1.03),
                 market.choice(cloth))
    p.draw(label,*site(x,y,0),axis+direction)


tables('Markt • lemon linen',-22.371,-31.613,3,0,['Linen','Buttercream'])
tables('Markt • north terrace',-31.037,-44.631,3,pi*.5,['Linen','Linen','Green cloth'])
tables('Markt • summer shade',-28.697,-62.147,2,pi*.5,['Linen','Buttercream'])
tables('Markt • eastern terrace',17.746,-55.613,4,pi*.5,['Linen','Linen','Mustard'])
tables('Markt • south terrace',7.878,-69.772,2,0,['Linen','Green cloth'])

def lamp_post(p,x,y,z,h,k=1,double=False):
    # One tapered shaft carries either a single lantern or a pair.
    lathe(p,x,y,[(z+t*h,w*k) for t,w in [(0,.096),(.122,.089),(.178,.037),
                                          (.689,.027),(.728,.063)]],'Wrought iron',5)
    if double:
        rail(p,x-.196*h,y,z+.731*h,x+.196*h,y,z+.731*h,.021*h,'Wrought iron')
    for s in (-1,1) if double else (0,):
        u=x+s*.182*h
        if double:
            rail(p,x,y,z+.589*h,u,y,z+.731*h,.011*h,'Wrought iron',4)
        p.vertical(u,y,z+.721*h,z+.887*h,.078*k,'Lantern',.122*k,n=6)
        p.vertical(u,y,z+.881*h,z+.958*h,.154*k,'Wrought iron',.034*k,n=6)
        p.vertical(u,y,z+.937*h,z+h,.037*k,'Leaf gold',.008*k,n=4)
        if not double:
            for i in (0,3):
                a=i*pi/3
                rail(p,u+.079*k*cos(a),y+.079*k*sin(a),z+.717*h,
                    u+.122*k*cos(a),y+.122*k*sin(a),z+.893*h,.012*k,'Wrought iron',4)


def light(x,d,h,rot=axis,double=False):
    p=city_parts()
    lamp_post(p,0,0,0,h,h*.516,double)
    p.draw('Markt • gaslights',x,d,square,rot)
    lamp('Market • warm glow',xyz(x,d,square+h*.789),7.74*h,.417,'ffba69')


for u,v in [(-33.386,-23.863),(-12.046,-35.217),(-24.213,-47.344),
            (-21.711,-63.217),(-1.648,-70.263),(12.833,-61.391),
            (21.683,-49.731)]:
    x,d,z=site(u,v,0)
    light(x,d,1.947,axis,abs(v)>43)
for x,d in [(-14.558,-4.011),(-18.474,-1.962),(-20.611,-5.188),(4.981,4.732),
            (7.172,7.271),(12.941,5.262),(11.741,9.762),(13.836,-7.118)]:
    light(x,d,1.838)
visitors=[]
walk=Random(1719)
for y,lo,hi,n in [(-8.029,21.73,39.816,5),(-12.527,-21.138,21.467,10),
                  (-22.423,-31.113,38.167,10),(-24.716,-32.731,-10.383,3),
                  (-26.317,3.717,24.131,4),(-32.493,-11.338,21.619,6),
                  (-38.417,-22.343,22.936,6),(-46.232,-22.843,-5.814,3),
                  (-47.176,6.924,14.157,2),(-54.661,-19.573,12.627,5),
                  (-61.389,-21.738,7.139,5),(-69.749,-17.336,1.267,4),
                  (-76.613,-22.831,18.763,7)]:
    for j in range(n):
        u=lo+(j+walk.uniform(.21,.86))*(hi-lo)/n
        v=y+walk.uniform(-.631,.723)
        visitors.append((*site(u,v,.011),walk.choice([1,1,2,2,3])))
for x,d in [(-14.357,-2.271),(-15.716,-1.918),(-13.168,-5.231),
            (-15.217,-4.418),(-18.385,4.817),(4.691,6.431),
            (8.471,10.733),(11.873,11.141),(8.416,5.438),(13.644,-5.134)]:
    visitors.append((x,d,square,2))
coats=['9e3030','43818d','69874c','f5ae39','f9f2df','8c6983','c87056','3f465a','a5433e']
strollers('Marktplatz • visitors',63,visitors,coats,.596)

group('20  •  Linden avenues')
# A short, wide crown above a walking-height understory. Large figures
# of leaflets are reserved for the trees nearest the camera.
wood=Random(67125)
twigs=Random(42937)
greens=['182e24','365932','497139','668431','87a43b','a4ba43',
        '425c27','799732','9cbb4a','c5a838','db903d','30604f','94a751']
crowns=Batch([foliage('Lime leaf '+str(j),m) for j,m in enumerate(greens)])
branches=city_parts()


def spray(bud,r,h,shade,fine):
    dark,body,sun=shade
    # Groups of broad, palmate leaves at the end of a drooping
    # stem. The youngest leaves open above the older, darker pair.
    for j in range(21 if fine else 12):
        a=j*2.399+wood.uniform(-.339,.354)
        u=wood.uniform(-.91,1.02)
        side=xyz(-sin(a),cos(a),0)
        out=xyz(cos(a),sin(a),0)
        stem=out*r*sqrt(1-.831*u*u)+up*h*u
        base=bud+stem*.471+up*h*.121
        mid=base+stem*.218
        tip=bud+stem
        leaf=wood.choice((body,sun,body) if u>.224 else (dark,body))
        t=side*r*.286
        crowns.face([bud,mid-t,tip,mid+t],leaf)
        for k in range(4 if fine else 3):
            origin=base.lerp(tip,wood.uniform(.121,1.028))
            offset=wood.uniform(.142,.376)*(-1 if k%2 else 1)
            end=origin+(out*.253+side*offset+up*wood.uniform(-.23,.166))*r
            axis=(end-origin).cross(up).normalized()*r*wood.uniform(.086,.169)
            shoulder=origin.lerp(end,.632)+up*.041*r
            colour=wood.choice((leaf,body,sun) if u>-.163 else (dark,leaf))
            crowns.face([origin,shoulder-axis,end,shoulder+axis],colour)


def tree(x,d,z,h,spread=1,yellow=False,*,between_houses=False):
    if between_houses:
        # Leave the linden trunks in the strips between houses.
        for dx,dy in [(0,0),(.592,0),(-.592,0),(0,1.284),(0,-1.284),
                      (1.537,0),(-1.537,0),(0,2.994),(0,-2.994)]:
            if plots.reserve(x+dx,d+dy,h*.082,h*.082):
                x,d=x+dx,d+dy
                break
        else:
            return
    span = TreeSpan(x, d, z, crowns, branches)
    base=Vector((x,d,z-.071))
    fork=base+Vector((.021,-.008,.383))*h
    branches.tube(base,fork,.028*h,'Auburn',.017*h,n=7)
    shade=wood.choice([(2,7,5),(6,4,9),(3,9,10)]) if yellow else wood.choice([
        (0,1,7),(0,6,4),(1,2,4),(6,3,8),(1,6,2),(0,11,12)])
    fine=-109<d<13 and abs(x)<21
    n=15 if fine else 10
    for j in range(n):
        a=j*2.399+wood.uniform(-.19,.211)
        level=(j+.5)/n
        w=spread*(.477+sin((level+.1)*pi)*.47)*wood.uniform(.151,.231)
        tip=base+Vector((.026+w*cos(a),-.008+w*sin(a),.459+.429*level))*h
        joint=fork.lerp(tip,.462)+up*.034*h
        if j%2==0 or fine:
            branches.tube(fork,joint,h*.012,'Auburn',h*.007,n=5)
            branches.tube(joint,tip,h*.007,'Auburn',h*.003,n=5)
        r=wood.uniform(.146,.191)*h
        spray(xyz(*tip),spread*r,r*1.077,shade,fine)
        if d< -62 and abs(x)<24:
            # The crowns nearest the eye show a few small, curled tips.
            for i in range(23):
                t=i*2.399+a
                side=xyz(-sin(t),cos(t),0)
                axis=xyz(cos(t),sin(t),twigs.uniform(-.886,.866))
                bud=xyz(*tip)+r*axis*.681
                end=bud+r*(axis*.472+up*twigs.uniform(-.229,.177))
                edge=side*r*twigs.uniform(.079,.164)
                heart=bud.lerp(end,.497)+up*.081*r
                crowns.face([bud,heart-edge,end,heart+edge],twigs.choice(shade))
    span.finish()


def leaves_flush():
    global branches
    branches.draw('Crown clusters • branches',0,0,0)
    branches=city_parts()
    crowns.flush('Crown clusters')['breeze']=.342


petals=Batch([foliage('Rose leaves '+h,h) for h in ('264d23','46712a','72913c','a1b441')])
blossoms=Batch([surface('Bloom '+h,h,glow=.083) for h in
                ('a63141','eb3a55','e67c39','ffd051','f8d393','ffe8c2')])
petal_rng=Random(9972)


def flowerbed(x,d,z,r,tone,shrub=1):
    # Irregular clumps, deep shadows in the centre and a ring of flowers
    # standing a little above the foliage at the sunward edge.
    for j in range(round(34*r*r)):
        a=j*2.399
        f=petal_rng.random()**.5
        X,Y=r*f*cos(a),r*f*sin(a)
        p=xyz(x+X,d+Y,z+.057)
        height=shrub*(.112+.497*sqrt(1-f*f)*petal_rng.uniform(.636,1.123))
        spray=p+up*height
        for k in range(12):
            t=k*2.4+a
            width=petal_rng.uniform(.048,.091)
            tip=spray+xyz(cos(t)*width*2.61,sin(t)*width*2.61,petal_rng.uniform(-.076,.131))
            petals.leaf(p,tip,width,t+pi*.5,petal_rng.choice([0,1,1,2,2,3]),.096)
        if j%4 and f<.958:
            spray+=up*petal_rng.uniform(.094,.154)
            h=petal_rng.choice([tone,tone,tone+1])
            for k in range(9):
                t=k*2.4
                v=xyz(cos(t)*.075,sin(t)*.075,.039+.006*k)
                blossoms.leaf(spray,spray+v,.05,t+pi*.5,h if k%2 else tone+1,.035)


p=city_parts()
for x,d,h in [(-21.853,-3.801,4.419),(-18.767,-2.331,3.731),
              (-16.225,.436,3.642),(-14.114,.522,1.886),
              (-13.058,.985,1.617),(-14.091,6.551,4.485),
              (-20.617,6.426,5.146),(4.881,6.842,2.863),
              (5.741,10.119,2.124),(12.853,11.518,2.866),
              (14.412,10.143,3.747),(15.814,8.962,3.561),
              (15.734,5.827,3.116),(17.118,5.541,3.183),
              (22.616,.073,4.231),(29.136,-3.721,5.167)]:
    tree(x,d,square,h,1.133,int(h*11)%5==0)
leaves_flush()

for i,(x,d,h) in enumerate([(-14.328,-9.996,2.371),(-13.478,-16.873,2.929),
                            (-13.187,-22.141,3.717),(-12.775,-28.441,3.937),
                            (-12.511,-34.222,4.384),(14.433,-3.346,3.326),
                            (14.431,-9.137,3.882),(13.917,-14.141,4.179),
                            (11.761,-20.837,3.746),(11.883,-24.182,4.287)]):
    tree(x,d,square,h,1.111,i%3==2)
    p.vertical(x,d,0,.28,.857,'Sandstone',.986,n=10)
    p.vertical(x,d,.271,.318,.923,'Dark oak',n=10)
    flowerbed(x,d,square+.273,.834,2*(i%3),.704)
p.draw('Markt • flower tubs',0,0,square)
leaves_flush()
group('21  •  Haus Schütting')
# The merchants' hall, opposite the old Rathaus. Two stepped ends
# frame a lower ridge with a central gable and a ship in relief.
surface('Guild plaster','f2e7c9',.716,texture=('c5b998',(2.842,3.253,1.142),.021))
surface('Ochre sandstone','d8b778',.753,texture=('a48258',(1.713,1.992,1.716),.024))
surface('Shop amber','ffbc57',.316,.174,('974d2f',(4.212,4.172,.924),.014),glow=1.637)
surface('Gable slate','636577',.499,.371,('363b48',(5.136,2.711,.336),.016))
guild=(9.283,-55.122)
guild_angle=-.118
plots.reserve(*guild,12.137,7.931,guild_angle,fixed=True)
workers=Random(1289)


def sash(p,x,y,z,w,h,m,trim='Limestone',detail=False):
    pane(p,x,y-.014,z,w,h,trim)
    pane(p,x,y-.027,z+.071*h,w*.838,h*.869,m)
    panel(p,x,y-.041,z-.022,w*1.172,.124,.066,trim)
    if detail:
        panel(p,x,y-.046,z+.043,.048,.069,h*.931,trim)
        panel(p,x,y-.055,z+.647*h,w*.953,.073,.039,trim)
        panel(p,x,y-.057,z+h-.043,w*1.07,.136,.106,trim)


def cog(p,x,y,z,m):
    polygon(p,[(x+u,y0+z) for u,y0 in [(-.59,.153),(.587,.157),(.392,-.108),
               (-.327,-.127)]][::-1],y,.063,m)
    panel(p,x,y+.027,z+.104,.047,.067,.779,m)
    polygon(p,[(x-.394,z+.231),(x+.27,z+.224),(x+.233,z+.654),
               (x-.291,z+.631)],y-.014,.067,m)
    polygon(p,[(x,z+.739),(x+.38,z+.819),(x,z+.86)],y-.031,.049,m)


p=city_parts()
panel(p,0,0,-.127,11.462,6.031,4.312,'Guild plaster')
for z,h,t in [(0,.421,.117),(1.726,.128,.187),(3.979,.118,.217),(4.097,.175,.332)]:
    panel(p,0,0,z,11.471+t,6.051+t,h,'Ochre sandstone')
p.add([(X,Y,Z) for X in (-5.728,5.728)
       for Y,Z in [(-3.237,4.232),(3.237,4.232),(0,6.938)]],
      [(0,2,1),(3,4,5),(2,0,3,5),(1,2,5,4),(0,1,4,3)],'Gable slate')
for i in range(23):
    x=(i-11)*.495
    rail(p,x,-3.237,4.232,x,0,6.948,.019,'Old pewter',4)
rail(p,-5.821,0,6.941,5.821,0,6.941,.072,'Old pewter')
for s in (-1,1):
    for i in range(3):
        x=s*(2.26+1.261*i)
        panel(p,x,-2.687,4.221,.724,.842,1.073,'Guild plaster')
        sash(p,x,-3.111,4.316,.547,.714,'cool')
        pediment(p,x,-3.066,5.211,.857,.421)
    panel(p,s*4.767,.692,4.393,.457,.676,2.827,'Hanse brick')
    panel(p,s*4.767,.692,7.178,.564,.788,.147,'Ochre sandstone')
p.draw('Schütting • slate',*guild,square,guild_angle)
for i in (0,1):
    p=city_parts()
    for j in range(-4,5):
        if j: sash(p,j*1.231,0,.629,.844,.922,workers.choice(glazing),detail=True)
        sash(p,j*1.231,0,2.043,.856,1.661,workers.choice(glazing),detail=True)
    arch(p,0,-.019,.066,1.146,1.622,.612,'Dark oak')
    archivolt(p,0,-.187,1.082,.581,.614,.136,.201,'Ochre sandstone')
    for s in (-1,1):
        panel(p,s*.661,-.104,.112,.132,.207,1.061,'Limestone')
        panel(p,s*1.323,-.101,4.136,.227,.211,1.827,'Limestone')
    panel(p,0,.286,4.237,2.712,.658,1.711,'Guild plaster')
    polygon(p,[(-1.357,5.907),(1.357,5.907),(0,7.315)],-.071,.847,'Guild plaster')
    for s in (-1,1):
        sash(p,s*.338,-.053,4.527,.497,1.01,'Lapislazuli')
        scroll(p,s*1.319,-.182,4.247,s,.724,1.323)
        rail(p,s*1.421,-.158,5.871,0,-.158,7.327,.077,'Ochre sandstone',4)
    panel(p,0,-.131,5.797,3.271,.239,.153,'Ochre sandstone')
    cog(p,0,-.181,6.161,'Satin brass')
    finial(p,0,.054,7.231,.931)
    X,D=move(*guild,guild_angle,0,-3.019 if i==0 else 3.019)
    p.draw('Schütting • Hanseatic cog',X,D,square,guild_angle+pi*i)
for s in (-1,1):
    p=city_parts()
    for i,W in enumerate((6.562,4.937,3.196,1.417)):
        z=4.141+i*.827
        panel(p,0,.061,z,W,.241,.853,'Guild plaster')
        panel(p,0,.026,z+.714,W+.182,.39,.112,'Ochre sandstone')
        for j in range(4-i):
            sash(p,(j+.5*(i-3))*1.413,-.072,z+.144,.562,.537,workers.choice(glazing))
    for t in range(4):
        for j in (0,1):
            sash(p,(t-1.5)*1.411,0,.583+1.737*j,.871,1.127,workers.choice(glazing),detail=True)
    X,D=move(*guild,guild_angle,s*5.739,0)
    p.draw('Schütting • stepped ends',X,D,square,guild_angle+s*pi*.5)

group('22  •  Haus des Glockenspiels')
# Light porcelain bells, suspended in three shallow swags between
# steep gables. Their bright profiles read between the brick shoulders.
chimes=(-1.687,-76.816)
chime_angle=.079
plots.reserve(*chimes,12.11,7.184,chime_angle,fixed=True)
surface('Coffee brick','954127',.796,texture=('61241d',(4.822,.737,7.143),.031))
surface('Paula red','c45538',.771,texture=('84271e',(3.188,2.341,3.774),.024))
surface('Chime bell','f5f4da',.378,.116,('dadbc8',(1.379,1.117,.633),.009),glow=.183)
surface('Wine awning','92272b',.714,texture=('561e22',(3.774,2.783,1.277),.021))
p=city_parts()
panel(p,0,0,0,10.964,5.632,5.164,'Rathaus red')
for z,H in [(.116,.237),(1.79,.123),(3.558,.143),(4.996,.214)]:
    panel(p,0,-2.818,z,11.131,.277,H,'Coffee brick')
for j in range(-5,6):
    x=j*.972
    if abs(j)==5 or j==0:
        arch(p,x,-2.846,.164,.891,1.421,.471,'Dark oak')
        arch(p,x,-2.862,.268,.764,1.206,.393,'Shop amber')
        archivolt(p,x,-2.961,1.107,.462,.503,.076,.122,'Paula red',7)
    else:
        sash(p,x,-2.818,.382,.724,1.263,workers.choice(['Shop amber','curtain','smoke']),
             trim='Dark oak',detail=True)
    for z in (2.112,3.871):
        sash(p,x,-2.82,z,.681,.933,workers.choice(glazing),'Milk plaster',True)
    if j in (-4,-1,1,4):
        panel(p,x+.43,-2.847,1.829,.128,.149,3.234,'Paula red')
for s in (-1,1):
    x=s*2.761
    p.add([(X,Y,Z) for Y in (-2.893,2.833) for X,Z in
           [(x-2.807,5.138),(x+2.807,5.138),(x,9.161)]],
          [(1,4,5,2),(2,5,3,0)],'Westphalian red')
    for side in (-1,1):
        U=x+2.738*side
        rail(p,U,-2.986,5.161,x,-2.986,9.272,.106,'Paula red',6)
        for j in range(5):
            t=j/5
            panel(p,U*(1-t)+x*t,-2.971,5.173+t*4.021,.191,.227,.341,'Coffee brick')
    polygon(p,[(x-2.737,5.131),(x+2.737,5.131),(x,9.214)],-2.931,.244,'Rathaus red')
    polygon(p,[(x-2.761,5.131),(x+2.761,5.131),(x,9.192)],2.681,.213,'Coffee brick')
    for i,n in enumerate((3,2,1)):
        for j in range(n):
            u=x+(j-(n-1)*.5)*.961
            sash(p,u,-2.947,5.386+i*1.067,.551,.758,workers.choice(glazing),
                 trim='Cream stone',detail=True)
    rail(p,x,-3.102,9.22,x,2.981,9.22,.076,'Paula red')
    finial(p,x,-2.877,9.203,.461)
# A circular corner turret beside the glockenspiel.
lathe(p,-5.371,-2.51,[(.091,.714),(4.731,.691),(4.939,.776),
      (5.327,.764),(5.683,.654)],'Coffee brick',12)
lathe(p,-5.371,-2.51,[(5.642,.819),(5.991,.724),(6.896,.061)],'Sheet copper',12)
for i in range(12):
    a=i*pi/6
    u=-5.371+.673*cos(a)
    v=-2.51+.673*sin(a)
    rail(p,u,v,4.902,u+.096*cos(a),v+.096*sin(a),4.902,.091,'Satin brass',6)
for row,n in enumerate((8,10,12)):
    width=3.259+row*.379
    base=5.512+.631*row
    for i in range(n):
        u=((i+.5)/n-.5)*width
        h=base+.296*(2*u/width)**2
        r=.151+.013*(2-row)
        lathe(p,u,-3.371,[(h-.369,r),(h-.296,r*.893),(h-.238,r*.692),
              (h-.078,r*.531),(h-.026,r*.377)],'Chime bell',9)
        p.vertical(u,-3.371,h-.067,h+.091,.021,'Wrought iron',n=5)
        for s in (-1,1):
            U=u+width*.5*s/n
            rail(p,u,-3.371,h,U,-3.371,base+.296*(2*U/width)**2,.026,'Wrought iron',4)
    for s in (-1,1):
        X=width*.5*s
        rail(p,X,-3.371,base+.296,X+s*.116,-2.942,base+.483,.031,'Wrought iron',4)
p.draw('Porcelain chimes • Böttcherstraße',*chimes,square,chime_angle)

# Arcade along the approach. A broad brick arch and two flanking bays
# are low enough for the bells to remain visible across the courtyard.
arc=(-1.281,-55.273)
p=city_parts()
for s in (-1,1):
    panel(p,s*2.741,0,0,1.324,1.581,4.138,'Hanse brick')
    panel(p,s*2.693,0,0,1.283,1.753,.357,'Red granite')
    for i in range(4):
        panel(p,s*2.71,-.811,2.484+i*.399,1.477,.171,.074,'Coffee brick')
    sash(p,s*2.731,-.808,1.024,.721,.991,'Shop amber','Limestone',True)
vault(p,0,-.781,1.216,2.111,2.183,4.324,4.114,1.569,'Rathaus red')
for i in range(21):
    t=i*pi/21
    archivolt(p,0,-.917,1.21,2.094,2.187,.239,.191,
              'Paula red' if i%2 else 'Coffee brick',1,t,t+pi/21)
panel(p,0,0,4.037,7.143,1.811,.141,'Coffee brick')
frieze(p,0,0,[(4.171,7.303,1.887),(4.741,6.643,.173)],'Westphalian red')
p.draw('Böttcherstraße • brick arch',*arc,square,.029)

group('23  •  Timber, brick and tea shops')
# The lane bends around the Schütting before opening out between
# two timbered bays of the old quarter.
side_lane=District('Altstadt • Böttcherstraße roofs',7861,.046,spaced_dormers=True,roof_course=.171)
for j in range(9):
    d=-46.487-6.517*j
    for s in (-1,1):
        x=(16.861 if j<10 else 13.311)+west.uniform(-.593,.41)
        stop=44+.164*(d+43) if d>-111 else 17.2
        while x<stop:
            W=west.uniform(4.973,6.893)
            L=west.uniform(4.991,5.638)
            a=west.uniform(-.176,.137)
            H=west.uniform(4.017,6.496)
            if x<21 and d>-61: H*=.79
            X=s*(x+W/2)
            w,depth=fit_plot(W,L,a,.084)
            wall,tile=west.choice(finishes),west.choice(roofs)
            style=west.choice(['front','gable','hip'])
            rise,stacks=west.uniform(.346,.461)*w,west.randrange(3)
            if plots.reserve(X,d,w+.185,depth+.185,a):
                side_lane.house(X,d,square,w,depth,H,4,wall,tile,a,style=style,
                                rise=rise,bays=4,chimneys=stacks,dormers=x<23,
                                roof_detail=x<29,standing_seams=tile=='Old pewter')
            x+=W+west.uniform(.497,1.316)
for x,d,w,L,h,a,m,tile,roof in [
        (-14.108,-43.553,5.437,5.331,4.126,1.958,'Hanse brick','Pantiles','dutch'),
        (-10.913,-48.964,5.127,5.697,3.812,2.035,'Milk plaster','Black tile','front'),
        (12.851,-43.668,4.747,5.861,3.961,-1.933,'Oyster','Crown tiles','step'),
        (10.914,-48.617,4.269,5.231,3.577,-1.781,'Deep red','Rose tiles','gable'),
        (-8.952,-55.673,7.423,5.638,4.114,.094,'Rathaus red','Crown tiles','gable'),
        (-10.953,-62.349,5.363,5.421,4.121,1.355,'Weser gold','School slate','step'),
        (-11.896,-68.527,5.736,6.323,4.917,1.461,'Hanse brick','Old pewter','hip'),
        (11.566,-62.412,5.562,5.239,4.219,-1.635,'Milk plaster','Black tile','dutch'),
        (10.912,-69.446,6.337,6.021,5.441,-1.784,'Coffee brick','Rose tiles','front'),
        (-12.117,-75.937,6.437,6.193,5.941,.119,'Hanse brick','Old pewter','step'),
        (8.029,-76.833,6.439,5.413,5.318,-.171,'Paula red','Slate grey','gable')]:
    plots.reserve(x,d,w+.23,L+.752,a,fixed=True)
    city_house(x,d,square,w,L,h,m,roof,a,floors=3 if h<4.47 else 4,bays=4,
               detail=1,balconies=d< -57,trim_mat='Limestone',dormers=3,
               roof_mat=tile,roof_h=.351*w,slate_dormers=True,skylights=abs(a)>1.3)


def half_timber(x,d,a,w,L,h,r,plaster,tile,awning):
    plots.reserve(*move(x,d,a,0,-.302),w*1.094,L+.935,a,fixed=True)
    p=city_parts()
    y=-L*.5
    panel(p,0,0,-.021,w,L,h+.035,'Hanse brick')
    panel(p,0,y,1.467,w+.198,.321,h-1.413,plaster)
    gable=[(-w*.5,h),(w*.5,h),(0,h+r)]
    polygon(p,gable,y-.156,L+.177,plaster)
    p.add([(X,Y,Z) for Y in (y-.43,-y+.137)
           for X,Z in [(-w*.534,h-.075),(w*.534,h-.075),(0,h+r+.094)]],
          [(1,4,5,2),(0,2,5,3)],tile)
    rail(p,0,y-.414,h+r+.137,0,-y+.167,h+r+.137,.061,'Paula red',6)
    panel(p,w*.213,.143,h,.491,.417,r*.718,'Hanse brick')
    panel(p,w*.213,.143,h+r*.695,.582,.513,.147,'Paula red')
    timber='Weathered timber'
    side=w/4
    for j in range(4):
        X=side*(j-1.5)
        if j!=2:
            sash(p,X,y-.021,.267,.773*side,1.068,
                 workers.choice(['Shop amber','Shop amber','curtain']),timber,True)
        else:
            panel(p,X,y-.014,.041,.794*side,.132,1.313,'Ship paint')
            pane(p,X,y-.093,.686,.514*side,.483,'Shop amber')
        for i in range(2):
            z=1.548+(h-1.611)*i*.5
            sash(p,X,y-.163,z+.183,side*.658,(h-1.716)*.334,
                 workers.choice(glazing),'Cream stone',True)
    for j in range(-2,3):
        X=j*side
        H=h+r*(1-.5*abs(j))
        panel(p,X,y-.178,1.456,.153,.146,H-1.448,timber)
    for z in (1.49,1.583,(h+1.512)*.5,h-.043,h+.107):
        panel(p,0,y-.181-.003*(z==1.583),z,w+.311,.197,.128,timber)
    for s in (-1,1):
        rail(p,s*w*.537,y-.278,h-.093,0,y-.278,h+r+.061,.12,timber,4)
        rail(p,s*w*.465,y-.225,h+.011,s*w*.263,y-.225,h+r*.417,.081,timber,4)
        sash(p,s*w*.118,y-.176,h+.322,w*.114,r*.274,'Lapislazuli','Joinery',True)
    panel(p,0,y-.181,h+.426*r,w*.636,.141,.127,timber)
    for j in range(13):
        l=w*(j/13-.5)
        u=w*((j+1)/13-.5)
        p.add([(l,y,1.427),(u,y,1.427),(u,y-.733,1.142),(l,y-.733,1.142),
               (l,y-.733,.991),(u,y-.733,.991)],
              [(0,3,2,1),(3,4,5,2)],awning if j%2==0 else 'Linen')
    p.draw('Böttcherstraße • half-timbered houses',x,d,square,a)


half_timber(-11.173,-84.062,.783,5.47,5.735,4.731,2.671,'Milk plaster','Rose tiles','Wine awning')
half_timber(7.949,-84.973,-.602,5.528,5.734,4.324,2.583,'Mint plaster','Black tile','Green cloth')
half_timber(-8.651,-97.447,.346,5.413,5.847,4.772,2.789,'Oyster','Pantiles','Mustard')
for s in (-1,1):
    for j in range(2):
        d=(-91.328 if s<0 else -91.576)-j*6.947
        if j==1 and s<0: continue
        X=(9.691,9.117,7.927,6.814,7.221,8.721,8.328)[j]
        x=X*s+.523*sin(j*1.016)
        w=west.uniform(4.618,5.47)
        L=west.uniform(4.981,5.776)
        h=west.uniform(4.123,6.054)
        a=-s*west.uniform(.417,1.191)
        extent=abs(sin(a))*w+cos(a)*L
        factor=min(1.,(5.771 if j<3 else 6.162)/extent)
        w,L=w*factor,L*factor
        plots.reserve(x,d,w+.224,L+.327,a,fixed=True)
        city_house(x,d,square,w,L,h,west.choice(finishes),west.choice(['step','front','gable']),a,
                   floors=3 if h<4.737 else 4,bays=4,trim_mat='Limestone',chimney=True,
                   roof_mat=west.choice(roofs),roof_h=w*.418,dormers=2,detail=1,slate_dormers=True)

group('24  •  The coffee yard')
p=city_parts()
for s in (-1,1):
    x=s*2.464
    inlay(p,x,-37.172,x,-80.113,.176,.017,'Brick cross')
    inlay(p,x,-80.113,x,-87.393,.176,.017,'Brick cross')
    inlay(p,x,-91.683,x,-111.441,.176,.017,'Brick cross')
    for d in (-36.843,-39.412,-50.341,-51.049,-65.117,-75.941):
        inlay(p,x,d,s*17.447,d,.197,.016,'Weser setts')
for r,m,w in [(1.37,'Brick cross',.261),(1.639,'Red granite',.157),
              (2.281,'Brick cross',.186),(3.34,'Blue grey granite',.132)]:
    annulus(p,-1.389,-88.793,r,r+w,.019,m)
for i in range(24):
    t=i*pi/12
    X,Y=cos(t),sin(t)
    inlay(p,-1.389+2.473*X,-88.793+2.473*Y,
          -1.389+3.331*X,-88.793+3.331*Y,.06,.021,'Blue grey granite')
p.draw('Marble tiles • coffee yard',0,0,square)

p=city_parts()
for x,d,n,a,cloth in [(-5.937,-40.332,3,.123,'Linen'),(5.128,-39.597,3,.114,'Green cloth'),
                      (6.612,-64.923,2,1.337,'Linen'),(-5.311,-66.282,2,1.371,'Mustard'),
                      (-5.761,-82.037,2,-.049,'Wine awning'),(1.407,-82.831,2,.061,'Green cloth'),
                      (-5.892,-88.274,2,1.343,'Linen'),(3.998,-90.231,2,1.393,'Buttercream')]:
    for i in range(n):
        t=(i-(n-1)*.5)*2.134
        u,v=move(x,d,a,t,0)
        umbrella(p,u,v,1.222,.963,cloth)
        for s in (-1,1):
            X,Y=move(x,d,a,t,s*.641)
            cafe_table(p,X,Y,'Dark oak',d>-50 or d<-80)
p.draw('Böttcherstraße • coffee and tea',0,0,square)
for x,d,h in [(-6.175,-34.971,2.441),(8.442,-35.143,2.734),
              (-4.219,-46.027,2.878),(5.227,-50.183,2.487),
              (-4.218,-60.923,2.437),(5.346,-62.175,2.477),
              (-4.622,-70.522,2.319),(3.167,-72.182,2.443),
              (-8.028,-81.427,2.437),(4.011,-82.831,2.626),
              (-3.924,-93.449,2.228)]:
    light(x,d,h,.013,d< -52)
p=city_parts()
for j,(x,d,h,r) in enumerate([
        (-9.143,-35.331,4.347,.794),(9.726,-38.619,4.411,.871),
        (-7.216,-43.372,4.384,.782),(6.077,-44.593,4.317,.779),
        (-3.816,-52.384,3.963,.773),(1.913,-57.373,3.617,.687),
        (-5.877,-60.487,4.414,.732),(3.743,-65.394,4.281,.713),
        (-4.616,-72.316,3.866,.771),(5.722,-72.123,4.376,.936),
        (-5.372,-92.234,4.178,.941),(4.777,-94.343,4.232,.874),
        (-1.389,-88.793,2.942,1.121),(-3.717,-96.514,3.921,.941)]):
    tree(x,d,square,h,1.131,j%5==1)
    p.vertical(x,d,-.012,.284,r+.081,'Red granite',r+.142,n=12)
    p.vertical(x,d,.279,.313,r+.096,'Coffee brick',n=12)
    flowerbed(x,d,square+.279,r,2*(j%3),.893)
p.draw('Böttcherstraße • herb garden',0,0,square)
leaves_flush()

# The taller lindens can now be fitted between the finished blocks.
clusters=Random(11586)
for s in (-1,1):
    for j in range(11):
        x=s*clusters.uniform(23.512,29.016)
        d=-3.991-j*3.943
        tree(x,d,square,clusters.uniform(4.281,7.716),1.184,j%3==1,between_houses=True)
    for j in range(12):
        x=s*clusters.uniform(29,42)
        d=-2.032-j*3.944
        tree(x,d,square,clusters.uniform(5.733,8.728),1.014,j%5==2,between_houses=True)
    leaves_flush()

for s in (-1,1):
    for i in range(9):
        x=s*clusters.uniform(13.941,17.211)
        d=-45.863-i*6.354
        tree(x,d,square,clusters.uniform(4.694,7.143),1.184,i%4==0,between_houses=True)
    leaves_flush()
visitors=[]
for i in range(22):
    x=walk.uniform(-4.114,4.901)
    d=-30.217-i*1.131
    if d< -39 and abs(x)>2.821: x*=.441
    visitors.append((x,d,square+.004,walk.randrange(1,4)))
for x,d in [(-3.16,-57.713),(.054,-62.814),(-2.314,-69.117),(.873,-69.416),(-1.714,-72.512),
            (-3.117,-81.241),(-1.378,-82.986),(-1.978,-84.682),(2.724,-85.341),
            (-4.276,-86.914),(-3.513,-88.764),(.952,-88.118),(-3.77,-90.116),
            (.882,-91.362)]:
    visitors.append((x,d,square+.007,walk.choice([2,3])))
strollers('Böttcherstraße • visitors',887,visitors,coats,.611)

petals.flush('Crown clusters • geraniums')['breeze']=.166
blossoms.flush('Trailing flowers')

group('25  •  Evening lanterns')
def flood(label,p,power,size,tint,target=None):
    light=lamp(label,p,power,size,tint,target)
    for frame,phase in moments:
        if phase in ('night','dusk'):
            gain=1.634 if phase=='night' else 1.242
            key(light.data,'energy',power*gain*lighting[phase][-1],frame)


for j in range(-5,6,2):
    flood('Ratskeller • vault light',xyz(*site(j*bays,-9.813,2.767)),4.47,.391,'ffc074')
for u in (-18.214,-12.28,-6.437,0,6.437,12.28,18.214):
    flood('Rathaus • carved stone',xyz(*site(u,-14.837,8.713)),16.12,1.416,
          'ffdc9e',xyz(*site(u,-8.321,11.472)))
for u in (-13.716,-6.831,0,6.831,13.716):
    flood('Rathaus • warm eaves',xyz(*site(u,-14.627,20.111)),24.78,1.741,
          'ffe5b9',xyz(*site(u,-6.77,17.322)))
for x,d,h,X,D,H,w,m in [
        (5.323,10.232,4.963,7.19,14.925,5.341,53,'ffd995'),
        (8.294,9.632,4.163,9.419,13.718,3.713,43,'ffbb6d'),
        (10.832,9.616,6.324,10.719,13.616,6.117,49,'ffe7ae'),
        (15.098,11.493,6.868,12.533,16.778,4.141,33,'ffc180')]:
    flood('Dom • rose window',xyz(x,d,h),w,1.673,m,xyz(X,D,H))
for (X,Y,Z),h,w in [(roland,2.576,17),(quartet,1.186,21)]:
    flood('Markt • statues',xyz(X-.96,Y-2.293,h+.371),w,1.161,
          'ffe2a6',xyz(X,Y,h))
flood('Town hall • west wing',xyz(-14.819,-3.276,5.296),29.17,2.331,
      'ffd099',xyz(*site(-20.74,-3.421,10.342)))
for u in (24.317,32.941):
    flood('Hansa • carriage lamps',xyz(*site(u,-21.876,3.647)),5.133,.967,
          'ffbc71',xyz(*site(u,-18.771,1.476)))
for x,d,z,w in [(-1.146,-54.843,2.086,11),(-1.655,-81.534,6.261,17),
                (2.671,-82.697,3.816,22),(-5.716,-82.516,3.144,23),
                (-3.417,-86.516,2.781,21),(7.912,-60.941,3.312,27)]:
    flood('Böttcherstraße • lanterns',xyz(x,d,z),w,1.763,'ffbb7a')
for x,d,z,X,D,H,w,tint in [
        (-10.413,-14.731,3.484,-15.224,-15.127,5.014,41,'ffcb86'),
        (-11.938,-20.453,6.061,-14.819,-20.297,5.162,29,'ffd488'),
        (-9.912,-34.416,4.318,-13.413,-31.281,6.033,44,'ffe1b4'),
        (8.411,-30.633,5.821,13.119,-26.736,4.932,37,'ffd591'),
        (7.615,-37.114,4.316,11.232,-37.815,3.217,33,'ffd6a3'),
        (6.931,-59.623,6.763,8.463,-56.813,6.021,35,'ffd7aa'),
        (-4.618,-83.227,8.331,-4.657,-79.492,7.041,27,'ffbd81'),
        (.817,-82.861,8.959,1.113,-79.628,6.964,21,'ffdd95'),
        (-18.114,7.463,4.391,-18.882,10.234,4.871,27,'ffd7a2')]:
    flood('Bremen • street lanterns',xyz(x,d,z),w,1.691,tint,xyz(X,D,H))
