"""Aarhus • ARoS, Musikhusparken, the old town and the harbour.

Step back across the lawns to see the rainbow above the museum, with
the spires of the old town, the library quay, the cranes of the harbour
and the headland beyond. The view looks east. In front the festival week
of late summer fills the park of the concert hall, and at the lower left
runs Møllestien, a cobbled lane of tiny houses with hollyhocks.
Architecture in local camera-space metres.
"""
from math import cos,sin,pi,tau,radians,atan2,hypot,sqrt
from random import Random
from colorsys import hsv_to_rgb

from city_districts import District,ridge
from city_kit import city_bond, city_paving
from city_plots import Plots,fit_plot
from civic import arch,archivolt,lathe,frieze,polygon,rings,strollers,saloon,tyre_offset
from hillside import Batch,TreeSpan,aim_camera,color,foliage

distance,pitch,focus=241.663,11.317,2.793
aim_camera(xyz(0,-distance*cos(radians(pitch)),focus+distance*sin(radians(pitch))),
           pitch,358.674)
sc['orbit_target']=tuple(xyz(0,0,focus))
town=Random(1859)
pick,real,rand=town.choice,town.uniform,town.random
centre=(.088,.925)
angle=.523
side=13.524
half=side/2
roof=8.191


def local(cx,d,a,u,v):
    return cx+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def museum(x,y):
    return local(*centre,angle,x,y)


def place(b,name,x=0.,y=0.,z=0.,a=0.):
    return b.draw(name,*museum(x,y),z,angle+a)


road_angle=.167
road_origin=(0,-26.711)
plots=Plots()
planting=[]


def along(x,d=0):
    return local(*road_origin,road_angle,x,d)


def plant(x,d,z,h,spread,*,well=False):
    # These lindens stand behind the museum only. The lighter trees in front have a section of their own.
    if d>2 and not (-21.5<x<-9 and d<16.5 or 18<x<23 and d>12):
        planting.append((x,d,z,h,spread,well))


def roofing(tones,course):
    materials=[]
    for tone in tones:
        name='Tagsten • '+tone
        shade='313242' if tone.startswith('4') else '75342b'
        city_bond(surface(name,tone,.71,texture=(shade,(3.7,4.6,2.4),.012)),course=course)
        materials.append(name)
    return materials


group('11  •  Murværk, stål og glas')
for m,h,l,r,k,g in [
        ('Murstensvæg','b96949','732e21',.833,0,.007),
        ('Teglsten','b8522d','7f3322',.857,0,.003),
        ('Fuge','e79475','803c26',.797,0,.006),
        ('Murkrone','904b34','522417',.826,0,.006),
        ('Sokkel','847477','4e4947',.702,0,.003),
        ('Ydermur','d2a587','905f42',.789,0,.016),
        ('Kløvet granit','d7baa5','968076',.813,0,.012),
        ('Hvid beton','fff5dc','d0c9b4',.638,0,.026),
        ('Askegrå','93989b','575c68',.432,.397,.006),
        ('Stål','e1ddd5','7f8388',.249,.689,.025),
        ('Zinkkant','fff2d3','999d97',.375,.537,.063),
        ('Skifter','617182','3d4452',.581,.18,.003),
        ('Jern','3d434b','1d202e',.402,.443,.006),
        ('Tag','507b83','32535a',.421,.363,.016),
        ('Ir','84b19f','468977',.473,.32,.037),
        ('Eg','d59258','98552e',.655,0,.015),
        ('Refleks','84a1ad','425b71',.223,.42,.025),
        ('Himmel','a5b7c4','5f8292',.201,.45,.016),
        ('Atrium','415972','1d3447',.251,.45,.018),
        ('Lysgård','935632','5d3432',.23,.26,.43),
        ('Lampe','ff9a34','a1562d',.253,.267,.87),
        ('Lanterne','ffcd78','b47d48',.232,.194,1.317),
        ('Lysstofrør','ffedbf','eba051',.293,.126,1.856)]:
    finish=surface(m,h,r,k,(l,(3.721,4.7,6.745),.021 if r>.62 else .002),g)
    if m in ('Murstensvæg','Teglsten'):
        city_bond(finish)
brick,red,seam,sill,base='Murstensvæg','Teglsten','Fuge','Murkrone','Sokkel'
clay,stone,white,smoke,steel,rim='Ydermur','Kløvet granit','Hvid beton','Askegrå','Stål','Zinkkant'
slate,iron,copper,turq,oak='Skifter','Jern','Tag','Ir','Eg'
sky,light,glass,ember,amber,glow,bulb='Refleks','Himmel','Atrium','Lysgård','Lampe','Lanterne','Lysstofrør'

# Broad facade with a true recess four storeys high. Behind the first
# line of framing is a layer of broken reflections and a white stair.
group('12  •  ARoS')
b=city_parts()
b.block(0,0,.273,side+.081,side+.081,.721,base)
b.block(0,0,.633,side+.134,side+.134,.126,stone)
b.block(0,1.033,roof/2-.056,side,side-2.068,roof-.11,brick)
opening_x=-.617
opening=5.336
lintel=7.149
left=opening_x-opening/2
right=opening_x+opening/2
for x0,x1 in [(-half,left),(right,half)]:
    x=(x0+x1)*.5
    b.block(x,-half+1.033,roof/2+.217,x1-x0,2.071,roof-.622,brick)
    b.block(x,-half-.006,.863,x1-x0,.043,.243,sill)
    # Narrow changes in bond and vertical joints catch the sun.
    for i in range(33):
        h=1.043+i*.213
        b.block(x,-half-.011,h,x1-x0,.026,.011,seam)
    for i in range(67):
        w=real(.093,.375)
        b.block(real(x0+w/2,x1-w/2),-half-.023,1.124+.213*int(real(0,32.97)),w,.019,.087,
                pick([seam,red,sill]))
b.block(opening_x,-half+1.02,(roof+lintel)/2-.051,opening,2.068,roof-lintel-.078,red)
b.block(0,0,roof-.138,side+.05,side+.063,.081,sill)
b.block(0,0,roof-.067,side+.128,side+.116,.079,steel)
b.block(0,0,roof-.011,side,side,.036,oak)
for i in range(48):
    b.block((i-23.5)*.281,0,roof+.013,.012,side,.021,clay)
place(b,'Sokkel og tegl')

for s in [-1,1]:
    b=city_parts()
    for i in range(34):
        b.block(0,0,.857+i*.213,side,.024,.013,seam)
    for i in range(174):
        b.block(real(-6.556,6.559),-.012,.951+.213*int(real(0,32.9)),real(.13,.341),.019,.081,
                pick([seam,red,sill]))
    for x in [-4.239,3.562]:
        for j in range(7):
            b.block(x,-.021,1.347+j*.926,.036,.038,.857,sill)
    for j in range(4):
        b.block(-4.353+.811*j,-.034,1.706,.699,.061,1.316,iron)
        b.block(-4.353+.811*j,-.08,1.741,.651,.05,1.244,pick([sky,glass,ember]))
    place(b,'Vest- og østfacade',s*half,0,0,s*pi/2)

b=city_parts()
b.block(0,0,3.887,opening+.03,.079,6.721,glass)
for i in range(4):
    z=1.146+i*1.439
    b.block(0,-.089,z-.328,opening,.274,.256,white)
    for k in range(12):
        u=(k-5.5)*.428
        b.block(u,-.109,z+.371,.407,.097,1.127,pick([glass,sky,light,ember,amber]))
        b.block(u,-.221,z+.878,.257,.038,.043,pick([glow,bulb,light]))
# Wedge-shaped treads turn around the well. Carry both rails on
# the edges of the flight so they never run through its centre.
def stair(r,a,h):
    return -.1+r*cos(a),-.801+.508*r*sin(a),h


for j in range(64):
    a=1.043*pi+j*pi/32
    c=a+pi/32
    h=1.164+j*.074
    rings(b,[[stair(r,t,z) for r,t in ((.491,a),(1.262,a),(1.262,c),(.491,c))]
             for z in (h-.108,h)],white)
    for r in (.517,1.237):
        if j%2==0:
            b.tube(stair(r,a,h-.042),stair(r,a,h+.332),.016,steel,n=5)
        b.tube(stair(r,a,h+.332),stair(r,c,h+.406),.027,white,n=6)
place(b,'Galleriet',opening_x,-half+2.01)
b=city_parts()
# Pale gold and steel mullions. Layers of floor lighting lead back to
# the shell of the white spiral stair at the centre of the window.
for i in range(8):
    x=(i-3.5)*opening/7
    b.block(x,0,3.941,.058,.131,6.363,steel)
    for j in range(9):
        if i==7:break
        z=1.263+j*.687
        b.block(x+opening/14,-.062,z+.343,opening/7+.012,.073,.055,iron)
        if i in [0,6] or j==8 or i in (1,5) and j in [1,4,6,7]:
            b.block(x+opening/14,.071,z,.732,.049,.641,pick([sky,sky,light,glass,glass,ember] if j>2 else [ember,ember,amber]))
        if i in (1,3,5) and j in (2,5):
            b.block(x+opening/14,.211,z+.021,.421,.046,.039,glow)
for s in [-1,1]:
    b.block(s*2.594,-.083,3.872,.164,.467,6.427,smoke)
    b.block(s*2.018,0,1.404,1.103,.139,1.761,glass)
b.block(0,-.131,7.071,opening+.117,.619,.192,smoke)
b.block(0,-.369,7.169,opening+.238,.135,.076,rim)
b.block(0,-.221,2.843,3.717,1.003,.141,iron)
b.block(0,-.703,2.844,3.776,.056,.081,steel)
for i in range(4):
    u=(i-1.5)*.707
    b.block(u,0,2.134,.693,.192,1.139,iron)
    b.block(u,-.116,2.141,.621,.081,1.046,pick([amber,sky,glass]))
    b.block(u,-.188,2.177,.044,.057,.309,steel)
place(b,'Glasparti',opening_x,-half+.304)


# A closed annular walkway on slender paired piers. Each facet holds a
# separate colour. The sky and floor reflections are built into the two
# skins so the far and near arcs retain their own hues at every angle.
group('13  •  Regnbuen')
outer=6.742
inner=5.892
bottom=roof+1.065
top=bottom+1.147
panes=120


def polar(r,a,h):
    return r*cos(a),r*sin(a),h


def wheel(h,s,v):
    return ''.join('%02x'%int(255*max(0.,min(1.,u))) for u in hsv_to_rgb(h%1.,s,v))


def annulus(b,r1,r2,y0,y1,m):
    fs=[]
    coords=[]
    for j in range(panes):
        a=j*tau/panes
        coords.extend((polar(r1,a,y1),polar(r1,a,y0),polar(r2,a,y0),polar(r2,a,y1)))
        j0=j*4
        k=(j0+4)%(panes*4)
        fs.extend((j0+i,k+i,k+(i+1)%4,j0+(i+1)%4) for i in range(4))
    b.add(coords,fs,m)


b=city_parts()
for j in range(12):
    a=j*pi/6
    r=(outer+inner)/2
    x,d=polar(r,a,0)[:2]
    for s in [-1,1]:
        u,v,_=polar(r+s*.282,a,0)
        b.vertical(u,v,roof-.1,bottom-.095,.052,steel,n=8)
        b.vertical(u,v,roof,bottom-.846,.071,smoke,n=8)
    b.tube(polar(inner+.061,a,bottom-.111),polar(outer-.06,a,bottom-.111),.071,iron,n=5)
for z,w,h,m in [(bottom-.141,-.057,.128,smoke),(bottom-.061,.026,.058,rim),
                (bottom-.011,.029,.049,iron),(top-.024,.022,.065,smoke),
                (top+.037,.045,.039,rim),(top+.066,.013,.027,white)]:
    annulus(b,inner-w,outer+w,z,z+h,m)
b.vertical(0,.562,roof,roof+.031,3.373,iron,n=42)
b.vertical(0,.562,roof+.029,roof+.049,3.287,light,n=42)
for j in range(-5,6):
    y=.548*j
    length=2*sqrt(3.285**2-y*y)
    b.block(0,y+.562,roof+.054,length,.029,.033,steel)
    b.block(y,.562,roof+.052,.027,length,.039,steel)
place(b,'Udsigten • stålskelet')

for j in range(panes):
    a0=j*tau/panes
    a1=(j+1)*tau/panes
    hue=(angle/tau+(j+.5)/panes+.345)%1.
    L=.938+.046*sin(a0*5+.831)+.016*sin(1.740*j)
    name='Glas '+str(j)
    # Tint the foot with the reflection of the timber and give the top
    # edge a lighter reflection of the sky.
    for suffix,sat,val,gloss,radiance in [('',.975,L,.136,.384),(' • himmel',.778,1.,.184,.447),
                                    (' • skygge',.963,L*.723,.247,.291)]:
        surface(name+suffix,wheel(hue,sat,val),gloss,.081,glow=radiance*1.16)
    b=city_parts()
    for r,s in [(outer,1),(inner,-1)]:
        for z0,z1,m in [(bottom+.019,bottom+.169,name+' • skygge'),
                        (bottom+.169,top-.139,name),(top-.139,top-.019,name+' • himmel')]:
            b.add([polar(r,a,h) for a,h in [(a0,z0),(a1,z0),(a1,z1),(a0,z1)]],
                  [(0,1,2,3) if s>0 else (0,3,2,1)],m)
        b.tube(polar(r+.002*s,a0,bottom+.019),polar(r+.002*s,a0,top-.018),
               .0094 if j%3 else .0136,name+' • skygge',n=4)
    place(b,'Glasparti • spektrum')

# Muted silhouettes seen through the colours in the outer skin.
# Keep the groups just below two thirds the height of the glass.
b=city_parts()
for degrees,n in [(199,2),(223,1),(239,2),(248,1),(280,3),(307,2),(330,1)]:
    for j in range(n):
        a=radians(degrees)-angle+.031*j
        e=outer+.016
        hue=((a+angle)/tau+.345)%1.
        x,y=polar(e,a,0)[:2]
        tone=wheel(hue,.817,.398)
        h=real(.504,.621)
        z=bottom+.094
        for s in [-1,1]:
            p=polar(e,a+s*.005,z)
            q=polar(e,a+s*.002,z+h*.462)
            b.tube(p,q,.014,iron,n=4)
        b.vertical(x,y,z+h*.409,z+h*.773,.042,tone,.051,n=6)
        b.vertical(x,y,z+h*.779,z+h*.948,.031,tone,n=6)
        b.vertical(x,y,z+h*.924,z+h*.991,.036,iron,.028,n=6)
place(b,'Publikum')
b=city_parts()
for j in range(16):
    u=(j-7.5)*.343
    b.block(u,.794,roof+.424,.326,.031,.84,pick([sky,glass,light,amber]))
    b.block(u,2.986,roof+.444,.021,4.431,.883,smoke)
b.block(0,2.976,roof+.272,5.519,4.353,.577,smoke)
b.block(0,2.927,roof+.861,5.673,4.553,.097,rim)
b.block(1.851,4.631,roof+.74,1.126,2.442,1.377,smoke)
for s in [-1,1]:
    for j in range(24):
        k=(j-11.5)*.556
        b.vertical(k,s*6.641,roof,roof+.312,.013,steel,n=4)
        b.vertical(s*6.641,k,roof,roof+.312,.013,steel,n=4)
    b.block(0,s*6.641,roof+.305,side,.019,.033,rim)
    b.block(s*6.641,0,roof+.305,.019,side,.033,rim)
place(b,'Tagterrasse')
coats=['211d28','274869','fc5019','c7c1b0','e4e5bc','266372','891d18','514952']
strollers('Terrasse',2004,[(*museum(x,d),roof+.007,n) for x,d,n in
          [(-5.849,-5.719,2),(-4.346,-6.186,1),(-2.833,-2.416,2),
           (5.783,-4.217,3),(1.831,-4.029,2),(2.347,-5.833,1),
           (-6.047,2.179,2),(-5.551,4.469,1)]],coats,.431)
surface('Byens rum','c7b79e',.85,texture=('968b85',(4.717,2.232,2.621),.033))
grid_mesh('Road bed',60,62,lambda i,j:xyz((i-30)*2.677,j*2.438-118.771,-.028),
          'Byens rum')


# Two hanging exhibition banners on the return wall. A folded strip of
# bright colour derived from the paving and the overlapping harbour sails.
group('14  •  Udstilling')
for i,(tint,accent,second) in enumerate([('182f5e','ffb834','e2622b'),('e4432f','ffccc2','763c89')]):
    x=-2.248+1.81*i
    b=city_parts()
    b.block(0,0,4.913,1.718,.077,3.756,tint)
    for h in [3.009,6.844]:
        b.block(0,0,h,1.931,.206,.095,smoke)
    for j in range(6):
        l=-.764+j*.26
        y=-.048-j*.003
        h=3.469+.234*cos(i*2+j*.73)
        b.add([(l,y,h),(l+.215,y,h-.066),(l+.225,y,4.951+j*.228),
               (l-.024,y,4.473+j*.273)],[(0,1,2,3)],accent if j%2==0 else second)
    for j in range(3):
        b.block(-.721+.126*j,-.072,6.517,.083,.039,.221,white)
    place(b,'Faner',-half-.126,x,0,-pi/2)

group('15  •  Kunstens plads')
# Doorway and sloping path share a landing clear of the planting.
entrance=(opening_x,-half-.09)
landing=1.613
run=14.231
skew=-.373


def walk(u,v):
    return museum(*local(*entrance,skew,u,-v))


def grade(v):
    return landing-max(0.,min(1.,(v-2.31)/(run-2.31)))*(landing-.016)


def ramp_box(b,w,v1,v2,h,m,shift=0.,bias=0.):
    rings(b,[[(*walk(t*w+shift,v),grade(v)+z+bias)
              for t,v in [(-.5,v2),(.5,v2),(.5,v1),(-.5,v1)]]
             for z in [-h,0]],m)


b=city_parts()
# Notch the landing along the skew of the ramp. The west side meets
# the last step, while the east edge returns to the front of the foyer.
corners=[(-3.087,-2.945),(-2.976,-2.945),local(0,-.09,skew,-1.6765,-2.31),
         local(0,-.09,skew,1.6765,-2.31),(2.286,-2.872),(2.286,.124),(-3.087,.124)]
for lo,high,finish in [(-.041,landing-.043,base),(landing-.043,landing+.018,stone)]:
    rings(b,[[(x,y,h) for x,y in corners] for h in (lo,high)],finish)
for i in (0,1,3,4):
    a,c=corners[i],corners[(i+1)%len(corners)]
    n=max(1,round(hypot(a[0]-c[0],a[1]-c[1])/.431))
    for j in range(n+1):
        x,y=(u+(v-u)*j/n for u,v in zip(a,c))
        b.vertical(x,y,landing,landing+.341,.016,iron,n=5)
    for h in (.202,.341):
        b.tube((*a,landing+h),(*c,landing+h),.019,steel,n=5)
b.block(-3.037,-.183,landing+.157,.102,.611,.331,stone)
place(b,'Indgang',opening_x,-half)
pavers=surface('Rampefliser','e3c9b8',.819,texture=('a78e82',(4.3,4.6,2.1),.012))
city_paving(pavers,.831,.537,angle+skew)
b=city_parts()
ramp_box(b,3.353,2.31,run,.221,smoke)
ramp_box(b,3.324,2.31,run,.027,pavers,bias=.018)
for j in range(6):
    v=3.127+j*1.413
    h=grade(v)-.117
    rings(b,[[(*walk(x,v+t),z) for x,t in
              [(-.458,.328),(.458,.328),(.458,-.328),(-.458,-.328)]]
             for z in (0,h+.075)],base)
for s in [-1,1]:
    ramp_box(b,.105,2.31,run,.153,steel,s*1.632,.073)
    for j in range(24):
        u=s*1.627
        v=2.31+j*(run-2.31)/23
        x,y=walk(u,v)
        h=grade(v)
        b.vertical(x,y,h+.023,h+.347,.017,iron,n=4)
    for h in [.203,.341]:
        b.tube((*walk(s*1.627,2.31),landing+h),(*walk(s*1.627,run),grade(run)+h),
               .021 if h>.3 else .009,steel,n=6)
b.draw('Kunstrampen',0,0,0)
b=city_parts()
for j in range(16):
    x=-5.547+j*.159
    h=(j+1)*.101
    b.block(x,0,(h-.039)/2,.163,2.383,h+.039,base)
    b.block(x,0,h,.171,2.404,.029,white)
    for s in [-1,1]:
        b.block(x,s*1.238,h*.5+.159,.159,.124,h+.31,stone)
place(b,'Trappe',opening_x,-half-1.721)


def ramp_level(x,d,z):
    x0,d0=walk(0,0)
    v=(x-x0)*sin(angle+skew)-(d-d0)*cos(angle+skew)
    return grade(v)+.018


strollers('På vej ind',1971,[(*walk(u,v),grade(v)+.018,n) for u,v,n in
          [(.217,.917,2),(-.476,2.69,1),(.618,3.892,2),(-.468,5.263,3),
           (-.427,8.694,2),(.715,9.776,1),(-.619,11.626,2),(.496,12.871,2)]],coats,.461,ground=ramp_level)
for j in range(1,12):
    v=1.147+j*1.163
    for s in [-1,1]:
        b=city_parts()
        m=glow if j%2==0 else white
        b.block(0,0,.076,.056,.226,.047,m)
        b.draw('Kantlys',*walk(s*1.624,v),grade(v),angle+skew)
    if j%3==1:
        lamp('Rampe',xyz(*walk(-1.611,v),grade(v)+.345),.727,.235,'ffd385')
# Pools of warm light at the atrium contrast with the cooler glass above.
for x in [left-.26,opening_x,right+.467]:
    lamp('Forhal',xyz(*museum(x,-half+.163),4.427),7.573,.781,'ffbd67',
         xyz(*museum(x,-half+1.782),3.317))
for j in range(12):
    a=tau*j/12
    x,y,_=polar(6.237,a,0)
    lamp('Tagterrasse',xyz(*museum(x,y),roof+.786),1.765,.523,
         wheel((a+angle)/tau+.345,.59,1.),xyz(*museum(.865*x,.865*y),roof))
for i in range(2):
    for j in range(4):
        x,y=local(0,0,i*-pi/2,-5.677+3.841*j,-half-.819)
        u,v=local(0,0,i*-pi/2,-5.677+3.841*j,-half)
        lamp('Lys på muren',xyz(*museum(x,y),.567),6.413,.496,'ffd092',
             xyz(*museum(u,v),2.671))


group('16  •  Århus Bugt')
# On the far side of the blocks a bend in the shoreline opens a narrow
# interval of sunlit water. An outer mole and two wooded shores overlap
# the sea so no end of the water plane is visible along the horizon.
nt=material('Fjord').node_tree
a,b=nt.nodes['Color Ramp'].color_ramp.elements
a.color=color('346680')
b.color=color('a3b9d1')
nt.nodes['Bump'].inputs['Distance'].default_value=.0041
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.113
nt.nodes['Principled BSDF'].inputs['Metallic'].default_value=.392


def water(i,j):
    x=-73+i*.625
    d=31.866+j*.411
    return xyz(x,d,-.324+.012*sin(2.66*d+x*.614+.28*cos(x*.89)))


grid_mesh('Aarhus Havn',233,58,water,'Fjord')
b=city_parts()
# Bridge the last terrain row and the quay wall under the cranes.
b.block(0,30.331,-.231,127.297,3.535,.426,smoke)
b.block(0,32.217,-.276,127.297,.487,.574,'88837c')
b.block(0,32.217,.012,127.311,.518,.083,stone)
b.block(0,53.729,-.221,143.784,.932,.672,'98998f')
b.draw('Mole',0,0,0)
ridge('Skåde',1956,58.015,-.187,.819,.613,('52654b','536645'),trees=110)
ridge('Marselisborg',1617,71.761,-1.136,1.326,.777,('5e734b','405335'),trees=153)
facades=['c8a479','d4ad76','f0ddbd','f3dfb9','d7b683','b16246','e59f59','e0cc92',
         '9e4938','a45332','a05838','c67642','e5cbac','e5cebd','d2d1c3']
tiles=['ac3f1d','993b1b','ce4b21','dd5723','a03018','b24320','cc4a1d','a83422',
       'ac3814','464643','474b50','763732']
tiles=roofing(tiles,.079)
far=District('Højbjerg',1850,.54)
u=-62.767
while u<57:
    w=real(1.127,2.821)
    x=u+w/2
    u+=w+real(.026,1.237)
    if (x<-7.376 and x>-21.145) or rand()<.29:
        continue
    y=54.733+rand()*1.931
    length=real(.84,1.412)
    height=real(.57,1.492)
    tone,tile=pick(facades),pick(tiles)
    turn=real(-.144,.156)
    width,depth=fit_plot(w,length,turn,.057)
    far.house(x,y,-.132,width,depth,height,2,tone,tile,turn,bays=3,chimneys=0)

# Low-slung red freighters, with white superstructures above the hatches.
def coaster(x,d,k,tint,angle):
    b=city_parts()
    hull=[(-3.021,-.318),(-2.83,-.474),(2.061,-.491),(2.669,-.353),
          (3.138,.013),(2.644,.337),(2.051,.467),(-2.848,.483),(-3.017,.258)]
    for z1,z2,p,q,m in [(-.037,.069,.941,.97,'963125'),(.067,.274,.97,1.,tint),
                        (.266,.316,1.,1.017,white)]:
        rings(b,[[(u*r,v*r,z) for u,v in hull] for r,z in [(p,z1),(q,z2)]],m)
    b.block(-2.114,0,.647,.761,.799,.691,white)
    b.block(-2.081,0,1.017,.841,.867,.135,slate)
    b.block(-2.081,0,1.119,.903,.922,.077,rim)
    for i in range(3):
        b.block(-2.358+.221*i,-.409,.715,.128,.037,.107,glass)
    b.vertical(-2.323,0,.764,1.424,.037,white,n=5)
    b.vertical(2.471,0,.273,.869,.026,white,n=5)
    for j in range(6):
        b.block(-1.264+j*.633,0,.451,.601,.815,.269,
                pick(['b15929','4e776f','8d322e','d5c9ac','4c6273']))
    ob=b.draw('Fragtskib',x,d,-.325,angle)
    ob.scale=(k,k,k)


for args in [(11.213,41.031,1.176,'393845',.124),(-20.755,39.919,.942,'315664',-.013),
             (34.791,43.71,1.276,'323341',.141),(-2.815,49.754,.738,'684039',-.124)]:
    coaster(*args)

harbour=District('Containerhavn',1977,.263)
for x,k,a in [(14.681,1.031,1.013),(19.522,.827,1.868),(-22.181,1.016,1.993),
              (-25.637,.854,.883),(31.651,.994,1.929),(-34.333,.929,.961)]:
    # Keep every corner of both rails behind the raised quay edge.
    d=31.861-k*(1.015*abs(sin(a))+.887*abs(cos(a)))
    plots.reserve(x,d,5.566*k,1.787*k,a,fixed=True)
    b=city_parts()
    paint='b34522'
    for s in [-1,1]:
        for t in [-1,1]:
            b.tube((s*.907,t*.693,0),(s*.688,t*.623,3.921),.071,paint,n=5)
            b.tube((s*.807,t*.664,2.371),(s*.688,-t*.623,3.914),.034,paint,n=4)
        b.block(0,s*.654,3.931,5.443,.136,.174,paint)
        b.tube((.637,s*.643,3.913),(2.138,s*.633,6.162),.059,paint,n=5)
        b.tube((-.179,s*.625,3.957),(-.417,s*.647,5.921),.055,paint,n=5)
        for j in range(2):
            b.tube((-.411,s*.654,5.843),(-2.481+4.579*j,s*.634,3.991+2.087*j),.017,iron,n=3)
    b.block(1.617,0,3.773,.459,1.187,.427,white)
    b.block(1.617,0,3.836,.517,1.224,.181,sky)
    b.block(-1.717,0,4.337,1.173,1.639,.523,paint)
    # Two rails carry four portal feet. The hoist hangs vertically
    # beneath its trolley even when the crane turns towards a ship.
    for sign in (-1,1):
        b.block(sign*.907,0,-.013,.216,1.774,.078,iron)
        b.tube((sign*.907,-.693,.373),(sign*.907,.693,.373),.055,paint,n=4)
        b.tube((2.374,sign*.479,3.862),(2.374,sign*.479,1.298),.014,iron,n=4)
    b.block(2.374,0,3.927,.461,1.415,.14,iron)
    b.block(2.374,0,1.298,.327,1.366,.152,'eb9d36')
    b.block(2.106,0,6.102,.15,1.312,.137,paint)
    ob=harbour.finish(b,x,d,-.018+.052*k,a)
    ob.scale=(k,k,k)

# Districts recede in scale toward the harbour. Keep openings onto the
# ships rather than a continuous band of rooflines.
group('17  •  Indre by')
clock=(11.259,4.118)
az=-.382
halls=[(17.973,6.158,11.417,2.853,3.116),(12.963,.278,5.722,3.476,2.313)]
tower=(-11.717,16.206)
nave=(-12.163,19.271)
axis=atan2(tower[0]-nave[0],nave[1]-tower[1])
plots.reserve(*centre,side+.174,side+.174,angle,fixed=True)
plots.reserve(*tower,2.547,2.692,axis,fixed=True)
plots.reserve(*nave,3.014,6.385,axis,fixed=True)
plots.reserve(*clock,1.908,1.911,az,fixed=True)
for x,d,w,L,h in halls:
    plots.reserve(x,d,w+.265,L+.214,az,fixed=True)
for j,(d,haze) in enumerate([(-2.279,.032),(4.728,.056),(11.637,.096),(16.824,.132),
                             (22.134,.177),(26.666,.223),(30.125,.263)]):
    row=District('Latinerkvarteret',1753+j,haze,spaced_dormers=True)
    u=-48.271
    k=1.-j*.074
    while u<45.717:
        w=k*real(3.058,6.018)
        L=k*real(2.176,4.387)
        x=u+w/2
        u+=w+real(.103,.574)*k
        if j==0 and -20.372<x<15.742 or j==1 and -15.741<x<13.671:
            continue
        if j>=2 and (abs(x-12.957)<1.06 or abs(x+13.11)<2.216) and rand()<.473:
            continue
        n=pick([3,3,4,4,4,5])
        h=n*k*real(.621,.931)
        if j>3:
            h*=.692
        if j==2 and abs(x)<8.6:
            h*=.864
        y=d+.493*sin(x*.151+j)
        wall,tile=pick(facades),pick(tiles)
        turn=real(-.173,.184)
        style=pick(['gable','gable','hip','front','hip'])
        bays=pick([4,4,5])
        width,depth=fit_plot(w,L,turn,.067)
        if plots.reserve(x,y,width+.119,depth+.119,turn):
            row.house(x,y,-.083,width,depth,h,n,wall,tile,turn,style=style,
                      bays=bays,dormers=j<3,chimneys=j<5,roof_detail=j<3)
        if j<4 and rand()<.388:
            plant(x-.332*w,y-L*.54,-.034,real(1.869,4.977)*k,1.376)

# Aarhus Cathedral. The outline of the brick front, paired pinnacles,
# louvred stages and needle are visible left of the museum.
church=District('Domkirke',1483,.146)
b=city_parts()
b.block(0,0,3.004,1.949,2.101,6.244,'9d4221')
for j in [-1,1]:
    b.block(.917*j,-1.071,3.124,.196,.365,6.509,'b15a34')
    b.block(.887*j,-1.162,5.521,.181,.331,.172,white)
    b.vertical(.917*j,-1.073,6.24,6.929,.196,turq,.023,n=5)
    for i in range(2):
        arch(b,j*(.216+.355*i),-1.057,4.193,.235,.814,.119,iron,6)
        arch(b,j*(.216+.355*i),-1.057,5.276,.235,.577,.119,iron,6)
for h,w,m in [(4.071,2.063,clay),(5.062,2.094,stone),(6.022,2.11,stone),(6.162,2.3,copper)]:
    b.block(0,0,h,w,w+.091,.103,m)
frieze(b,0,0,[(6.188,2.346,2.392),(6.67,1.294,1.317)],turq)
lathe(b,0,0,[(6.539,.749),(6.883,.724),(6.981,.612),(8.987,.052)],copper,8,pi/8)
b.vertical(0,0,8.887,9.403,.037,'e3a32a',.016,n=6)
church.finish(b,*tower,-.028,axis)
church.house(*nave,-.15,2.819,6.173,3.171,3,'ae5227',turq,axis,
             style='front',rise=1.382,bays=4,chimneys=0)


# The city hall tower is an open cage of concrete ribs in front of its
# green-grey cladding. Its open crown catches light from both sides.
group('18  •  Rådhuset')
stonework=District('Rådhusparken',1941,.066)
surface('Porsgrunn','b2bfb5',.551,.063,('748c86',(2.6,2.3,6.66),.02))
marble='Porsgrunn'
b=city_parts()
b.block(0,0,4.376,1.261,1.264,8.791,marble)
for x in [-.745,.745]:
    for y in [-.745,.745]:
        b.block(x,y,5.026,.093,.093,10.219,white)
    for u in [-.256,.253]:
        b.block(u,x,5.026,.047,.086,10.219,stone)
        b.block(x,u,5.026,.086,.046,10.219,white)
for j in range(14):
    z=j*.718+.707
    b.block(0,0,z,1.557,1.558,.087,stone)
    for s in [-1,1]:
        b.block(s*.637,0,z-.346,.041,.186,.268,pick([smoke,sky,glass,ember]))
        b.block(0,s*.637,z-.346,.227,.041,.268,pick([smoke,sky,glass,ember]))
b.block(0,0,8.994,1.517,1.519,.172,base)
b.vertical(0,0,8.972,9.874,.193,iron,n=8)
b.block(0,0,10.173,1.641,1.633,.118,white)
stonework.finish(b,*clock,0,az).scale=(1,1,.862)
# Only shorten the shaft. Both dials are circular and stand proud
# of the ribs with their hands attached to a central spindle.
dial=7.431*.862
for a in [0,pi/2]:
    b=city_parts()
    b.tube((0,-.779,dial),(0,-.813,dial),.605,iron,n=36)
    b.tube((0,-.812,dial),(0,-.838,dial),.544,white,n=36)
    for j in range(12):
        u=cos(tau*j/12)
        v=sin(tau*j/12)
        b.tube((u*.437,-.842,dial+v*.437),(u*.52,-.842,dial+v*.52),.021,iron,n=4)
    for u,v in [(.372,.251),(-.229,.179)]:
        b.tube((0,-.861,dial),(u,-.861,dial+v),.032,iron,n=5)
    b.tube((0,-.831,dial),(0,-.905,dial),.053,iron,n=10)
    stonework.finish(b,*clock,0,az+a)
for cx,d,w,L,h in halls:
    b=city_parts()
    b.block(0,0,h*.481,w,L,h+.14,marble)
    b.block(0,0,h+.045,w+.237,L+.137,.146,base)
    b.block(0,0,h+.153,w-.346,L-.642,.157,copper)
    floors=int(h/.601)
    for j in range(floors):
        for k in range(int(w/.48)):
            u=(k+.676)*.48-w*.5
            y=-.5*L
            z=(j+.491)*h/floors
            b.block(u,y,z,.337,.037,.366,pick([glass,glass,sky,light,ember]))
            b.block(u,y-.027,z-.133,.36,.081,.044,white)
    stonework.finish(b,cx,d,-.025,az)
lamp('Rådhusur',xyz(11.983,2.171,7.367),3.399,.638,'efd597',xyz(*clock,6.423))

# Along both sides of the little avenue: brick town houses.
# Staggered bargeboards and gables face one another across the street.
group('19  •  Sandsten og røde tegl')
for name,hi,lo in [('Park','91ad55','476633'),('Hæk','7a8d35','364d1f'),
                   ('Havegrus','ebcca2','bd906e'),('Gade','827f7b','54525a'),
                   ('Sti','b96334','814122'),('Rabat','ccb385','807166')]:
    surface(name,hi,.851,texture=(lo,(3.971,3.261,1.768),.024))
surface('Solcelle','20304e',.19,.42)
grass,hedge,gravel,street,cycle,curb='Park','Hæk','Havegrus','Gade','Sti','Rabat'
tiles2=roofing(['96513b','c74f1d','c24019','bd4019','935041','442e26','454750','a83d21'],.092)
mortar=['f4ca94','e1dbbc','fbddab','e29236','efe2bd','dc9a78','e6dccd','c76c34',
        'a94421','76331b','ad5036','e3ae5b','c56038']


def tagflade(b,w,t,h,rise,top):
    """Solar panels or skylights on the front slope of a gabled roof, a little above its tiles."""
    s=hypot(t,rise)
    def flade(x0,x1,a,c,lift,thick,m):
        rings(b,[[(x,-t+t*q/s-rise*k/s,h+rise*q/s+t*k/s) for x,q in ((x0,a),(x1,a),(x1,c),(x0,c))]
                 for k in (lift-thick,lift)],m)
    if top=='sol':
        n=int(.74*w/.29)
        flade(-.145*n-.03,.145*n+.03,.2*s-.03,.2*s+1.44,.062,.03,'Stål')
        for i in range(n):
            for j in range(3):
                x,a=(i-n/2)*.29,.2*s+.47*j
                flade(x+.012,x+.278,a+.012,a+.458,.074,.02,'Solcelle')
    else:
        n=max(3,round(w/1.5))
        for i in range(n):
            x=(i-(n-1)/2)*w*.8/n
            a=(.3 if i%2 else .5)*s
            flade(x-.2,x+.2,a,a+.5,.075,.05,iron)
            flade(x-.16,x+.16,a+.04,a+.46,.086,.02,pick([light,amber,sky]))


def byhus(x,y,w,L,n,h,rot,roof_kind=0,tile=None,*,jord=0.,top=None):
    """A town house. Its roof carries dormers, or with top='sol' solar panels, with top='lys' skylights."""
    b=city_parts()
    u=w*.5
    wall=pick(mortar)
    var=pick(tiles2) if tile is None else tile
    s=h/n
    t=L*.5
    b.block(0,0,h*.5-.074,w,L,h+.155,wall)
    b.block(0,0,.151,w+.11,L+.084,.323,base)
    b.block(0,0,h-.041,w+.169,L+.171,.146,white)
    if n>=4:
        b.block(0,0,s+.084,w+.122,L+.124,.103,stone)
    # Shallow timber reveals and lintels, with different glazing at street level.
    bays=max(3,round(w/.72))
    for f in range(n):
        z=(f+.561)*s
        for j in range(bays):
            px=(j-(bays-1)*.5)*w/bays
            door=(j==0 and f==0)
            H=.857*s if door else .593*s
            W=.487 if door else .382
            z0=z if not door else H*.5
            b.block(px,-t-.021,z0,W+.092,.061,H+.091,white)
            b.block(px,-t-.066,z0,W,.043,H,pick([glass,sky,glass,ember,amber,sky,light]) if not door else iron)
            b.block(px,-t-.098,z0+.114,W+.016,.019,.029,white)
            b.block(px,-t-.101,z0,.024,.024,H,white)
            if f:
                b.block(px,-t-.057,z0-H*.5,.509,.124,.043,clay)
        for side in [-1,1]:
            for j in range(2):
                b.block(side*u,-.222*L+j*.437*L,z,.071,.374,.487,pick([sky,glass,glass,ember]))
    rise=min(L*.477,1.657)
    if roof_kind==1:
        crest=max(.161,w-L*.683)
        frieze(b,0,0,[(h,w+.21,L+.17),(h+rise*.861,crest,.153)],var)
        b.block(0,0,h+rise*.861,crest+.077,.174,.071,var)
        for j in (-1,1):
            for k in (-1,1):
                b.tube((j*(u+.092),k*(t+.078),h),(j*crest*.5,k*.077,h+rise*.861),
                       .038,var,n=6)
    else:
        b.add([(dx,dy,z) for dx in [-u,u] for dy,z in [(-t,h),(t,h),(0,h+rise)]],
              [(0,2,1),(3,4,5)],wall)
        for sign in [-1,1]:
            for i in range(9):
                z0=h+rise*(i-.211)/9
                z1=h+rise*(i+1.)/9
                y0=sign*t*(1.-(i-.31)/9)
                y1=sign*t*(1.-(i+1)/9)
                b.add([(u0,y0,z0) for u0 in [-u-.077,u+.077]]+
                      [(u0,y1,z1) for u0 in [-u-.077,u+.077]],
                      [(0,1,3,2) if sign==-1 else (2,3,1,0)],var)
            b.block(0,sign*(t+.068),h-.041,w+.297,.073,.094,iron)
        b.block(0,0,h+rise,w+.184,.143,.128,var)
        if top:
            tagflade(b,w,t,h,rise,top)
        for j in [-1,1] if not top else []:
            px=w*.253*j
            b.block(px,-t*.455,h+.631*rise,.603,.988,.72,var)
            b.block(px,-t*.46-.497,h+.66*rise,.524,.079,.536,white)
            b.block(px,-t*.46-.547,h+.678*rise,.449,.034,.456,pick([glass,sky,amber,sky]))
            b.block(px,-t*.46-.581,h+.678*rise,.031,.039,.473,white)
            b.block(px,-t*.461,h+.617*rise+.412,.811,1.144,.087,slate)
    for s in [-1,1]:
        # Extend the flue below the steeper face of the hip at each end.
        px=s*(u*.531 if roof_kind else u-.369)
        crown=h+rise*(.933 if roof_kind else 1.117)
        b.block(px,.317,(h+crown)/2,.281,.331,crown-h,brick)
        b.block(px,.317,crown,.353,.437,.073,clay)
        b.block(px,.317,crown+.063,.206,.246,.077,iron)
    plots.reserve(x,y,w+.301,L+.23,rot,fixed=True)
    b.draw('Byhus',x,y,jord,rot)


# Each stretch is a little different, opening near the entry plaza.
for side in [-1,1]:
    for i in range(6):
        x=side*(10.977+4.211*i)
        y=-15.811+.28*x+.297*sin(i*2+1)
        n=3+(i%4==3)
        byhus(x,y,3.871,real(2.861,3.719),n,n*real(.857,1.17),.243,0 if i%3 else 1)
for i in range(5):
    x=-16.531-i*4.993
    y=-8.167+sin(i*.75)
    byhus(x,y,4.476,3.19,4,real(3.493,4.531),-.126,0)
for x,d,h in [(-10.467,-3.614,4.673),(-10.713,-5.473,3.712),(-8.728,-7.627,3.716),
             (-7.447,-9.224,4.383),(9.784,-3.312,4.441),(10.05,-5.41,3.481),
             (8.437,-6.116,3.355),(-7.258,7.391,3.415),(-5.181,8.593,4.318)]:
    plant(x,d,-.061,h,real(1.227,1.539))


# Urban grove around the church and a line of plane trees framing the
# museum without touching the coloured glass.
group('20  •  Allé')
for j in range(62):
    s=pick([-1,1])
    x=real(9.927,32.541)*s
    d=real(-5.781,15.718)
    if (-12.613<x<-10.236 or 10.513<x<12.183) and d>1.123:
        continue
    plant(x,d,-.085,real(2.167,5.081),real(1.14,1.66))
for x,d,z,h in [(-10.81,-1.741,-.021,3.614),(-11.421,-2.114,-.04,4.156),
                (-9.313,-3.316,-.02,4.109),(-8.026,-5.363,-.02,5.131),
                (-7.443,-8.237,-.01,4.972),(-6.231,-9.974,-.015,3.996),
                (-5.239,-10.973,-.05,4.163),(-4.224,-11.267,.011,2.353),
                (9.711,-2.733,-.021,4.745),(10.135,-1.011,-.023,5.031),
                (9.522,-5.691,-.02,3.617),(9.557,-7.287,0,3.421),
                (7.719,-9.653,-.03,3.679),(7.878,-10.933,-.033,4.123),
                (-11.832,4.611,0,4.389),(-13.601,12.146,-.016,5.991)]:
    plant(x,d,z,h,1.284)

# Paving slabs frame the way to the entrance. The round basin has
# an inlaid edge interrupted by little black and gold seats.
b=city_parts()
b.block(.179,-14.213,-.044,17.826,13.411,.11,stone)
for j in range(21):
    b.block(-8.373+.851*j,-14.197,.009,.019,13.391,.006,base)
for j in range(17):
    b.block(.179,-20.732+.805*j,.009,17.801,.023,.007,base)
for j in range(5):
    u=-6.947+1.238*j
    b.block(u,-12.014,.093,1.239,.83,.184,white)
    b.block(u,-12.014,.21,1.204,.827,.076,hedge)
b.draw('Ground cover • sten',0,0,0)
b=city_parts()
b.block(2.351,5.183,-.007,12.137,2.411,.081,stone)
for j in range(12):
    b.block(-3.282+1.021*j,5.183,.033,.016,2.374,.007,base)
b.draw('Ground cover • forplads',*road_origin,0,road_angle)
b=city_parts()
lathe(b,0,0,[(-.028,2.571),(.063,2.571),(.092,2.432),(.204,2.263)],stone,48)
lathe(b,0,0,[(.194,2.296),(.217,2.255)],iron,48)
b.draw('Vandur • krans',-2.216,-16.39,0)
for j in range(7):
    a=pi*j/7+.274
    x=-2.216+cos(a)*2.427
    y=-16.39+sin(a)*2.427
    b=city_parts()
    for s in [-1,1]:
        b.block(.291*s,0,.179,.067,.231,.212,iron)
    for i in range(4):
        b.block(0,i*.052-.079,.281,.821,.043,.047,oak)
    b.draw('Sæde',x,y,0,a+pi/2)


def circle(i,j):
    a=i*tau/66
    r=.012+j*(2.214-.012)/13
    return xyz(-2.216+r*cos(a),-16.39-r*sin(a),.225+.003*sin(4*a+j))


grid_mesh('Vandur',66,13,circle,'Fjord')
b=city_parts()
for j in range(7):
    a=tau*j/7
    x=cos(a)*1.48
    y=sin(a)*1.48
    r=.295+.213*sin(j+.27)
    lathe(b,x,y,[(.213,r),(.363,r),(.427,r*.86)],smoke,14)
    lathe(b,x,y,[(.426,r*.845),(.447,r*.826)],oak,14)
b.draw('Vandur • øer',-2.216,-16.39,0)
# A gentle loop of red-painted steel leads the eye back to the museum.
b=city_parts()
for j in range(36):
    p=[]
    for i in [j,j+1]:
        a=i*tau/36
        p.append((.984*sin(a),.687*sin(2*a),.257+1.094*(1.-cos(a))))
    b.tube(p[0],p[1],.088,'d2391c',n=9)
lathe(b,0,0,[(.236,.373),(.373,.373)],iron,12)
b.draw('Rød linje',-2.216,-16.39,0,.397)
lamp('Vandur',xyz(-1.813,-17.238,.496),1.941,.391,'ffe1af')
for j in range(8):
    x,y=walk(-2.732,5.543+1.197*j)
    city_planter(x,y,.011,1.132,.512,.198,'stone',angle+skew+pi*.5)
for x,d in [(-7.282,-13.331),(-6.817,-17.877),(-6.152,-20.719),
            (.413,-18.618),(1.727,-10.029),(6.213,-8.182),(6.447,-13.768),
            (-3.816,-19.687),(-2.378,-13.082),(-7.276,-8.729),(9.487,-15.327)]:
    city_lamp(x,d,.011 if x<9 else -.028,1.163,'modern',power=.969)
strollers('Åbent hus',1937,[(x,d,.011,n) for x,d,n in [
    (-6.211,-15.631,1),(-4.506,-18.627,3),(-3.365,-13.582,2),(-.19,-18.493,2),
    (2.938,-17.817,2),(1.173,-19.79,3),(6.874,-18.512,2),(8.031,-16.638,2),
    (-6.616,-19.214,2),(-7.067,-9.971,3),(-4.091,-11.068,1),(-.51,-12.751,3)]],coats,.456)

# Boulevard, cycle tracks and a zebra crossing at the foot of the ramp.
b=city_parts()
b.block(0,0,.009,118.411,8.348,.069,stone)
b.block(0,0,.019,118.417,4.506,.087,street)
for side in [-1,1]:
    b.block(0,side*2.43,.046,118.416,.817,.043,cycle)
    b.block(0,side*1.968,.061,118.415,.053,.046,white)
    # Dropped kerbs leave the full width of the park walk open.
    for sign in (-1,1):
        b.block(sign*30.239,side*2.881,.078,57.94,.11,.081,curb)
for i in range(-29,30):
    if abs(i)<=1:
        continue
    b.block(1.741*i,0,.077,.809,.064,.019,white)
for i in range(15):
    b.block(0,-2.408+i*.344,.069,2.337,.186,.01,white)
b.draw('Ground cover • boulevard',*road_origin,0,road_angle)
for j in range(-9,10):
    for s in [-1,1]:
        if (j in (0,1) and s>0) or (j in (-1,0,1) and s<0):
            continue
        u=j*3.571+real(-.53,.324)
        plant(*along(u,s*3.631),.012,real(2.276,4.116),real(1.036,1.563),well=True)
        if j%3==2:
            city_lamp(*along(u-1.574,s*3.136),.0435,1.937,'modern',power=1.307)
for x,s,tint in [(-28.261,1,'19343c'),(-18.911,-1,'dd3e23'),(-16.831,-1,'fff1cb'),(-10.191,1,'407993'),
                 (-5.331,-1,'35516d'),(-2.154,1,'e7af21'),(6.613,1,'456157'),(9.982,-1,'eccbaf'),
                 (18.817,-1,'544456'),(23.121,1,'a92c1c'),(29.871,-1,'d19c69')]:
    length=real(1.11,1.475)
    saloon('Frederiks Allé',*along(x,.937*s),.0625-tyre_offset(length),length,
           road_angle+(pi if s>0 else 0),tint)


# Commuters and a line of parked bicycles by the ramp.
group('21  •  Cykelstien')


def bike(x,d,z,rot,m,rider=False):
    b=city_parts()
    for s in [-1,1]:
        hub=.157*s
        rimpts=[(hub+r*cos(tau*j/16),v,.105+r*sin(tau*j/16)) for j in range(16)
                for r,v in ((.105,-.008),(.105,.008),(.092,.008),(.092,-.008))]
        b.add(rimpts,[(4*i+j,4*i+k,4*((i+1)%16)+k,4*((i+1)%16)+j)
                      for i in range(16) for j in range(4) for k in [(j+1)%4]],iron)
        for j in range(4):
            a=pi*j/4
            b.tube((hub+.097*cos(a),0,.105+.097*sin(a)),
                   (hub-.097*cos(a),0,.105-.097*sin(a)),.0029,steel,n=3)
        b.tube((s*.157,0,.106),(s*.094,0,.259),.012,m,n=4)
        b.tube((s*.157,0,.106),(0,0,.093),.009,m,n=4)
        b.tube((s*.094,0,.259),(0,0,.093),.012,m,n=4)
    b.block(0,0,.229,.211,.019,.017,m)
    b.tube((.094,0,.244),(.108,0,.303),.009,steel,n=5)
    b.tube((-.094,0,.244),(-.087,0,.281),.009,steel,n=5)
    b.block(.108,0,.303,.021,.151,.022,iron)
    b.block(-.087,0,.281,.099,.044,.031,iron)
    if rider:
        for s in [-1,1]:
            b.tube((-.056,.024*s,.283),(.041,.043*s,.174),.027,glass,n=5)
            b.tube((.041,.043*s,.174),(.006,.043*s,.074),.021,glass,n=5)
            b.tube((.016,.054*s,.398),(.108,.065*s,.306),.021,m,n=5)
        b.tube((-.064,0,.264),(.033,0,.432),.059,m,n=6)
        b.vertical(.064,0,.426,.51,.045,'b0744c',n=6)
        b.vertical(.064,0,.491,.547,.044,white,n=6)
    b.draw('Cykel',x,d,z,rot)


b=city_parts()
for j in range(10):
    x,d=7.315+.07*j,-18.81+j*.419
    bike(x,d,.011,.47,pick([iron,steel,brick,copper]))
    u,v=local(x,d,.47,.121,.046)
    for sign in (-1,1):
        b.vertical(u+sign*.095,v,.01,.191,.011,steel,n=5)
    b.tube((u-.095,v,.191),(u+.095,v,.191),.011,steel,n=5)
b.draw('Cykelstativer',0,0,0)
for i,(x,s) in enumerate([(-24.,-1),(-13.631,1),(-2.319,-1),(-1.446,-1),
                          (3.717,1),(5.184,1),(15.6,-1),(24.359,-1)]):
    bike(*along(x,2.411*s),.0675,road_angle+(pi if s>0 else 0),coats[(3*i+1)%len(coats)],True)
strollers('Hovedgade',1916,[(*along(x,d),z,n) for x,d,z,n in
          [(.794,-3.677,.1345,3),(-17.126,3.65,.0435,1),(-5.184,3.347,.0435,2),
           (17.191,3.468,.0435,2),(8.074,-3.227,.0435,3),(9.462,3.334,.0435,1),
           (.067,-1.376,.074,2)]],coats,.461)

# Trees, hedges and a long shallow reflecting pool in the concert hall
# garden. Three pale bridges cross the cuts in the lawn.
group('22  •  Spejlbassinet')
b=city_parts()
b.block(4.311,-15.814,.034,6.09,20.661,.163,gravel)
b.block(0,-15.813,.093,2.541,25.227,.083,gravel)
rings(b,[[(x,d,z+bias) for x,d,z in [(-1.27,-3.202,.1345),(1.27,-3.202,.1345),
                                       (1.27,-2.829,.0675),(-1.27,-2.829,.0675)]]
         for bias in (-.091,0)],gravel)
for v in [0,1]:
    x=3.906
    d=-11.602 if v else -19.879
    w=3.884
    b.block(x,d,.116,w,7.197,.086,hedge)
    b.block(x,d,.149,w-.626,6.411,.047,grass)
    b.block(x,d,.171,w-1.793,5.513,.038,hedge)
    b.block(x,d,.192,w-2.425,4.793,.029,grass)
b.block(3.906,-15.791,.143,5.304,1.06,.087,gravel)
b.block(11.51,-16.637,.099,8.313,23.648,.094,stone)
b.block(11.51,-16.637,.141,7.481,22.617,.103,base)
b.draw('Ground cover • blomsterhave',*road_origin,0,road_angle)


def pool(i,j):
    x=8.173+.1214*i
    d=-27.413+j*.1738
    return xyz(*along(x,d),.216+.0037*cos(.617*i+.214*j))


grid_mesh('Spejl',55,124,pool,'Fjord')
for j in range(3):
    y=-8.737-7.637*j
    b=city_parts()
    b.block(0,0,.304,8.513,1.274,.174,oak)
    for sign in (-1,1):
        b.block(sign*4.019,0,.153,.477,1.239,.193,stone)
        for step in range(3):
            h=.31-step*.067
            b.block(sign*(4.372+.202*step),0,(h+.026)/2,.21,1.294,h-.026,stone)
    for i in range(44):
        x=-4.219+i*.196
        b.block(x,0,.39,.033,1.274,.012,clay)
    for s in [-1,1]:
        b.block(0,s*.604,.688,8.724,.074,.057,steel)
        for i in range(14):
            x=(i-6.5)*.641
            b.block(x,s*.607,.526,.034,.046,.358,iron)
    b.draw('Gangbro',*along(11.491,y),0,road_angle)
    for n in range(3):
        dx=-2.923+.926*n
        b=city_parts()
        lathe(b,0,0,[(.213,.255),(.337,.193),(.362,.172)],steel,12)
        b.vertical(0,0,.292,.864+.423*(n==1),.037,light,.021,n=7)
        b.draw('Springvand',*along(12.682+dx,y-1.936),0)
for side in [-1,1]:
    for j in range(9):
        for u in (side*1.677,11.241*side-1.653):
            if u>8: u=7.092
            v=-7.621-j*2.003
            if j not in (3,4,5):
                city_planter(*along(u,v),.1155,1.861,.517,.227,curb,road_angle+pi/2)
        if j%2==0:
            level=.1865 if j==4 else .1275
            city_lamp(*along(side*1.356,v),level,1.537,'globe',power=1.356)
strollers('Parken',1928,[(*along(u,v),z,n) for u,v,n,z in
          [(.441,-7.173,3,.1345),(.361,-18.67,2,.1345),
           (7.997,-10.211,2,.1925),(13.77,-16.347,3,.391),(9.922,-24.142,1,.391),(.88,-25.621,3,.1345)]],coats,.462)

# Three layers of glazed bays at the concert hall overlook the garden.
group('23  •  Musikhuset')
b=city_parts()
b.block(0,2.79,1.48,18.893,5.401,3.001,red)
b.block(0,3.316,3.261,8.886,4.036,2.679,brick)
b.block(0,3.316,4.64,9.016,4.165,.121,smoke)
b.block(0,2.79,3.021,19.115,5.597,.164,base)
for j in range(3):
    for k in range(25):
        x=(k-12)*.747
        y=-.068
        z=.311+j*.954
        b.block(x,y,z+.279,.729,.108,.924,pick([sky,glass,sky,light,glass,ember,amber]))
        b.block(x+.349,y-.093,z+.287,.04,.177,1.024,steel)
    b.block(0,-.118,.102+j*.954,18.817,.127,.069,white)
b.block(0,-.246,1.023,7.711,1.711,.164,white)
# Continue the foyer glazing around the ends. High windows light the
# auditorium block and slender zinc ribs separate the roof lanterns.
for s in (-1,1):
    b.block(s*9.462,2.016,1.431,.079,4.072,2.823,iron)
    b.block(s*4.453,3.33,4.084,.065,3.519,.646,iron)
    for j in range(6):
        y=.361+.633*j
        for k in range(3):
            tone=(glass,sky,light,glass,ember,sky,glass)[(j+4*k)%7]
            b.block(s*9.512,y,.55+.917*k,.06,.579,.841,tone)
        b.block(s*9.557,y-.31,1.449,.073,.04,2.796,steel)
        b.block(s*4.493,1.884+.572*j,4.097,.047,.516,.493,sky if j%3 else glass)
    b.block(s*4.509,3.33,3.787,.117,3.56,.082,stone)
    for k in range(4):
        b.block(s*9.528,2.016,.126+.915*k,.211,4.105,.068,white)
    for j in range(12):
        b.block(s*(4.611+.426*j),2.827,3.116,.026,5.411,.047,smoke)
    b.block(s*7.107,2.763,3.163,2.049,3.244,.143,iron)
    for j in range(6):
        for k in (-1,1):
            b.block(s*7.107+k*.486,1.477+.517*j,3.241,.913,.462,.03,sky)
for j in range(21):
    b.block((j-10)*.428,3.316,4.701,.029,4.143,.047,steel)
for j in range(3):
    x=(j-1)*2.571
    frieze(b,x,3.316,[(4.704,2.192,2.421),(4.906,2.094,2.284)],steel)
    for k in range(4):
        b.block(x+(k-1.5)*.49,3.316,4.919,.437,2.136,.032,sky if k%2 else glass)
b.draw('Glassal',*along(-19.511,-14.198),.028,road_angle+pi/2)
plots.reserve(*along(-22.112,-14.198),19.192,6.177,road_angle+pi/2,fixed=True)
plots.reserve(*along(11.51,-16.637),9.846,23.648,road_angle,fixed=True)
for s in [-1,1]:
    for i in range(2):
        for j in range(5):
            u=s*((23.227 if s<0 else 22.638)+j*4.571)
            if s<0 and j==0:
                continue
            v=-8.36-i*6.917
            byhus(*along(u,v),4.136,real(3.313,4.289),4,real(3.99,4.862),road_angle,1)

# The park of the festival week begins where the museum garden ends. It lies a step
# higher, with two low mounds and a pond.
group('24  •  Festpladsen')
for name,hi,lo,scale,bump in [
        ('Plæne','9fb95a','6f9040',(.41,.59,.66),.12),('Plæne • lys','abc065','819d49',(1.3,1.7,1.2),.08),
        ('Plæne • frodig','92af50','63883a',(1.1,1.4,1.2),.09),('Blomstereng','a6b75d','6e8e3d',(2.2,3.1,2.),.12),
        ('Grussti','e0cba4','c0a478',(3.1,2.7,4.),.03),('Fliser','d3c6b2','b0a18c',(2.3,3.9,2.),.015),
        ('Pigsten','b9aa98','75695f',(8.7,9.3,5.),.05),('Bordursten','d8cdbd','a99c8d',(2.1,2.7,2.),.014),
        ('Beton','cdc8be','aaa59b',(1.1,1.7,2.),.012),('Legesand','ecd4a4','cfb07c',(2.7,3.4,2.2),.06)]:
    surface(name,hi,.89,texture=(lo,scale,bump))
surface('Teltdug','fffaf0',.8,texture=('eee5d4',(1.1,.9,1.6),.006),glow=.17)
surface('Springvand','eef6fa',.3,texture=('cfe0ea',(3.,3.,9.),.01),glow=.05)
stille=material('Fjord').copy()                          # the pond is a still copy of the water
stille.name='Dam'
KNOLDE=((-7.4,-70.6,5.2,3.,.4),(8.8,-74.6,4.4,2.7,.32))
dam=(7.7,-85.6)
skx,skd,ska=17.6,-57.6,.1                              # the skate park, on level ground


def smooth(t):
    t=min(1.,max(0.,t))
    return t*t*(3-2*t)


def bred(x,d):
    """Distance from the middle of the pond, 1 at its uneven shore."""
    u,v=(x-dam[0])/4.2,(d-dam[1])/2.5
    t=atan2(v,u)
    return hypot(u,v)/(1+.1*sin(2*t+.6)+.07*sin(3*t-1.1))


def eng(x,d):
    """Height of the grass."""
    v=cos(road_angle)*(d-road_origin[1])-sin(road_angle)*x
    z=.027+.3*smooth((-29.6-v)/6.)
    for u,w,a,b,h in KNOLDE:
        z+=h*smooth(1.-hypot((x-u)/a,(d-w)/b))
    u,v=local(0,0,-ska,x-skx,d-skd)
    t=smooth((1.5-max(abs(u)/3.9,abs(v)/2.05))/.45)
    return z*(1-t)+.2*t-.3*smooth((1.16-bred(x,d))/.28)


def linjer(lo,hi,step,a,b,fine):
    """Grid lines, closer together between a and b."""
    out=[lo]
    while out[-1]<hi:
        out.append(out[-1]+(fine if a<=out[-1]<b else step))
    return out


xs,ds=linjer(-44.,44.,1.1,2.2,13.1,.42),linjer(-107.,-57.6,1.,-89.3,-81.9,.4)


def graes(i,j):
    x,k=xs[i],j-len(ds)+1
    # The last rows run up to the pavement of the boulevard.
    d=ds[j] if k<=0 else ds[-1]+(road_origin[1]+(-4.1+sin(road_angle)*x)/cos(road_angle)-ds[-1])*k/26
    return xyz(x,d,eng(x,d))


grid_mesh('Shore turf',len(xs)-1,len(ds)+25,graes,'Plæne')
optaget=[]                                               # trodden or built ground: x, d, radius


def ledig(x,d,r):
    return all(hypot(x-u,d-v)>r+s for u,v,s in optaget)


def kurve(points,n=9):
    """A smooth line through the given points."""
    ps=[points[0],*points,points[-1]]
    out=[]
    for p,q,r,s in zip(ps,ps[1:],ps[2:],ps[3:]):
        for k in range(n):
            t=k/n
            out.append(tuple(.5*(2*q[i]+(r[i]-p[i])*t+(2*p[i]-5*q[i]+4*r[i]-s[i])*t*t
                                 +(3*q[i]-p[i]-3*r[i]+s[i])*t**3) for i in (0,1)))
    return out+[points[-1]]


def retning(line,i):
    (x,d),(X,D)=line[max(0,i-1)],line[min(len(line)-1,i+1)]
    return atan2(D-d,X-x)


def baand(line,lo,hi,h,m,name='Ground cover • sti',uro=0.):
    """A strip beside or along a line on the grass, lo and hi metres to its left."""
    def punkt(i,j):
        w=lo+(hi-lo)*j/2
        x,d=local(*line[i],retning(line,i),0,w*(1+uro*sin(i*.9+j)))
        return xyz(x,d,eng(x,d)+h)
    grid_mesh(name,len(line)-1,2,punkt,m)


def sti(points,w,h,m='Grussti'):
    """A path through the grass. Returns its line for the walkers."""
    line=kurve(points)
    baand(line,-w/2,w/2,h,m,uro=.06)
    optaget.extend((x,d,.5*w) for x,d in line)
    return line


def plet(x,d,a0,b0,turn,k,h,m,name='Ground cover • græs',uro=1.):
    """An irregular patch that follows the ground."""
    ring=[]
    for i in range(36):
        t=i*tau/36
        r=1+uro*(.12*sin(3*t+k)+.08*sin(5*t+2.1*k))
        ring.append(local(x,d,turn,a0*r*cos(t),b0*r*sin(t)))
    def punkt(i,j):
        p=ring[-i%36]
        u,v=x+(p[0]-x)*(.02+.98*j/4),d+(p[1]-d)*(.02+.98*j/4)
        return xyz(u,v,eng(u,v)+h)
    grid_mesh(name,36,4,punkt,m)


# Dry and lush places keep the lawn from lying there in one flat green.
for k,(x,d,a0,b0,turn) in enumerate(((-12.6,-61.8,1.6,3.,0),(3.6,-79.6,2.1,1.2,.1),(13.6,-71.2,2.,1.3,.2),(10.4,-57.2,3.2,1.3,.1),(-16.2,-61.6,1.9,1.4,.3),(-4.6,-79.4,2.6,.9,.1),(9.4,-79.9,2.6,.9,.1),(-6.2,-49.4,3.4,1.3,.2),
                                     (-9.4,-42.6,1.6,2.4,.1),(19.8,-46.,3.,1.5,.2),(22.6,-52.4,3.2,1.4,.2),(5.,-94.4,2.4,1.1,-.1),(12.6,-94.,2.2,1.5,.1),(-3.9,-73.6,2.,1.,.2))):
    plet(x,d,a0,b0,turn,k,.006+.0011*(k%3),'Plæne • frodig' if k%2 else 'Plæne • lys')
# The main path leads from the lower edge of the picture through the festival to the ramp of the museum.
hovedsti=sti([along(0,-27.6),(4.95,-58.4),(4.2,-64.4),(1.9,-71.2),(-.1,-78.2),(-.5,-85.),(.9,-92.),(3.1,-98.6),(4.8,-106.)],2.1,.034)
veststi=sti([(1.35,-72.7),(-3.4,-75.9),(-8.6,-76.7),(-13.6,-75.2),(-19.4,-74.6),(-27.,-75.6)],1.15,.029)
oststi=sti([(4.3,-64.),(7.6,-65.9),(11.6,-66.4),(16.4,-65.4),(21.4,-63.4),(28.,-62.6)],1.6,.031)
damsti=sti([(-.45,-82.4),(2.4,-81.2),(6.6,-80.9),(11.4,-81.6),(14.6,-84.6),(15.4,-90.),(14.4,-96.),(14.8,-106.)],1.05,.027)
plet(-3.7,-62.3,7.1,4.3,.1,1.4,.0305,'Grussti','Ground cover • festplads',.35)
optaget.append((-3.7,-62.3,6.4))

group('25  •  Festugens folk')
folk=Random(1965)                                        # the year of the first festival week
HUD=['a36643','c1845a','ebad87','875644','dca07a']
HAAR=['49342a','322a23','c9a279','6b4a30','8f8a84','a8542f','d9bd86']
TROEJER=['b05526','fff4da','456981','9c1323','efbb68','6fa3a8','e9e4da','d2603f','3e7d68','f0d9a8','7d5a8c','e58a9a','2f3f5e']
BUKSER=['293445','443b3a','4a595f','594236','c9bda4','5b7a94','e4dccb']
TAEPPER=[('c8402f','f4e6cf'),('3f7f96','f2ead6'),('e9b44c','fff3da'),('6a8f4f','f4ecd2'),('b65a7a','f6e2d8'),('41547c','e8dfcf')]
KULOER=['c8402f','3f7f96','2b2d33','e9b44c','3e7d68','d9612e','456981','9c1323','e9e4da']
# Legs, trunk and arms in units of the body's height, looking along u.
STILLING={
    'staar':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.04,.165,.47)]),
    'gaar':([(0,.04,.48),(.13,.045,0)],(0,.46,.01,.81),[(0,.13,.79),(.1,.16,.49)]),
    'peger':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.17,.12,.6)]),
    'jubler':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.07,.17,1.09)]),
    'sidder':([(0,.06,.06),(.24,.08,.2),(.41,.08,.02)],(0,.02,-.06,.39),[(-.05,.13,.37),(.14,.13,.17)]),
    'stol':([(0,.06,.27),(.25,.07,.27),(.26,.07,0)],(0,.25,-.03,.62),[(-.02,.13,.6),(.16,.12,.33)]),
    'kant':([(0,.06,.06),(.25,.07,.06),(.29,.07,-.19)],(0,.02,-.04,.39),[(-.04,.13,.37),(-.15,.16,.02)]),
    'ligger':([(0,.05,.05),(.46,.06,.04)],(0,.05,-.36,.07),[(-.33,.13,.07),(-.08,.18,.04)]),
    'ruller':([(0,.05,.45),(.07,.06,.24),(-.02,.07,.03)],(0,.43,.07,.76),[(.05,.12,.74),(.02,.32,.62)]),
    'cykler':([(-.13,.05,.53),(.07,.06,.4),(-.02,.06,.13)],(-.14,.5,.04,.83),[(.02,.13,.8),(.21,.12,.57)])}


class Del(city_parts):
    """Local axes inside a shared set of parts."""
    def __init__(self,into,x=0.,d=0.,z=0.,a=0.,k=1.):
        super().__init__()
        self.into,self.o,self.k=into,(x,d,z),k
        self.c,self.s=cos(a)*k,sin(a)*k

    def at(self,u,v,w=0.):
        x,d,z=self.o
        p=x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w
        return self.into.at(*p) if isinstance(self.into,Del) else p

    def add(self,vs,fs,m):
        x,d,z=self.o
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def person(f,u,v,w=0.,a=0.,stilling='staar',h=.45,top=None,bukser=None):
    g=Del(f,u,v,w,a,h*folk.uniform(.93,1.07))
    ben,(x0,z0,x1,z1),(p,q)=STILLING[stilling]
    top,bukser,hud=top or folk.choice(TROEJER),bukser or folk.choice(BUKSER),folk.choice(HUD)
    for s in (-1,1):
        k=s if stilling=='gaar' else 1
        for i,j in zip(ben,ben[1:]):
            g.tube((i[0]*k,i[1]*s,i[2]),(j[0]*k,j[1]*s,j[2]),.044,bukser,n=4)
        g.tube((p[0],p[1]*s,p[2]),(q[0]*(-k if stilling=='gaar' else 1),q[1]*s,q[2]),.03,hud,n=3)
    t=Vector((x1-x0,0,z1-z0)).normalized()
    e=Vector((x1,0,z1))
    g.tube((x0,0,z0),e,.1,top,.122,n=6)
    g.tube(e+t*.01,e+t*.15,.06,hud,.075,n=5)
    g.tube(e+t*.125,e+t*.2,.084,folk.choice(HAAR),.05,n=5)


def barn(f,u,v,w=0.,a=0.,stilling='staar'):
    person(f,u,v,w,a,stilling,folk.uniform(.25,.32))


def picnic(f,u,v,w=0.,a=0.,antal=3,boern=0):
    """People on a rug in the grass, most of them looking at the museum and the stage."""
    g=Del(f,u,v,w,a,1.12)
    m,s=folk.choice(TAEPPER)
    g.block(0,0,.012,.64,.52,.036,m)
    for i in (-1,0,1):
        g.block(.19*i,0,.031,.05,.5,.008,s)
    for i,(x,y) in enumerate([(-.19,.02),(.17,.08),(0,-.2),(-.4,-.24),(.44,-.14)][:antal]):
        person(g,x,y,.03,pi/2-a+folk.uniform(-.9,.9),'ligger' if i==1 and folk.random()<.4 else 'sidder',.42)
    for i in range(boern):
        barn(g,.52+.2*i,.12-.3*i,0,folk.uniform(0,tau),folk.choice(['sidder','staar']))
    g.block(.02,.13,.065,.1,.07,.07,'a9743f')
    if folk.random()<.6:
        g.vertical(.24,-.15,.03,.11,.022,'Lanterne',.026,n=5)


def hund(f,u,v,w=0.,a=0.,m='8a5a34',k=.19):
    g=Del(f,u,v,w,a,k)
    g.tube((-.4,0,.5),(.35,0,.56),.16,m,.18,n=6)
    for x in (-.32,.27):
        for y in (-.09,.09):
            g.tube((x,y,.48),(x+.02,y,0),.055,m,.04,n=3)
    g.tube((.34,0,.68),(.72,0,.76),.14,m,.07,n=5)
    g.tube((-.42,0,.6),(-.72,0,.86),.045,m,.02,n=3)


def parasol(f,u,v,w,r,h,m,s=None):
    f.vertical(u,v,w,w+h,.014,'e9e2d2',n=5)
    ring=[(u+r*cos(k*tau/8),v+r*sin(k*tau/8)) for k in range(9)]
    for k in range(8):
        p,q=ring[k],ring[k+1]
        c=m if k%2 else s or m
        f.face([(*p,w+h-.3*r),(*q,w+h-.3*r),(u,v,w+h+.02)],c)
        f.face([(*p,w+h-.3*r-.05),(*q,w+h-.3*r-.05),(*q,w+h-.3*r),(*p,w+h-.3*r)],c)


def cafebord(f,u,v,w,antal=3,a=0.):
    """A round table with chairs and guests."""
    f.vertical(u,v,w,w+.18,.017,iron,n=5)
    f.vertical(u,v,w+.175,w+.19,.15,'fbf3e2',n=9)
    f.vertical(u+.03,v-.03,w+.19,w+.24,.018,'e8c26a',.022,n=5)
    for k in range(4):
        t=a+k*pi/2
        g=Del(f,u+.27*cos(t),v+.27*sin(t),w,t+pi)
        g.block(-.01,0,.098,.12,.13,.014,oak)
        g.block(-.07,0,.18,.014,.13,.085,oak)
        for i in (-.05,.035):
            for j in (-.05,.05):
                g.tube((i,j,.092),(i,j,0),.008,iron,n=3)
        if k<antal:
            person(g,-.02,0,0,folk.uniform(-.2,.2),'stol')


def baenk(f,u,v,w,a,antal=2,l=.76):
    """A park bench looking along +u."""
    g=Del(f,u,v,w,a)
    g.block(0,0,.1,.14,l,.02,oak)
    g.block(-.08,0,.19,.02,l,.08,'a56a3c')
    for s in (-1,1):
        g.block(-.02,.4*l*s,.045,.13,.026,.09,iron)
    for k in range(antal):
        person(g,-.01,(k-(antal-1)/2)*.24+.03,0,folk.uniform(-.3,.3),'stol')


def cykel(f,u,v,w,a,m,rytter=True):
    g=Del(f,u,v,w,a,.39)
    for x in (-.3,.3):
        archivolt(g,x,-.01,.2,.15,.15,.034,.02,'2b2d33',9,0,tau)
    for p,q in [((-.3,0,.2),(-.04,0,.18)),((-.04,0,.18),(-.14,0,.5)),((-.04,0,.18),(.23,0,.47)),
                ((-.13,0,.45),(.23,0,.47)),((.3,0,.2),(.2,0,.57)),((.2,-.12,.57),(.2,.12,.57))]:
        g.tube(p,q,.02,m,n=4)
    g.block(-.15,0,.51,.13,.07,.03,'2b2d33')
    if rytter:
        person(f,u,v,w,a,'cykler')


def ladcykel(f,u,v,w,a,m,boern=2,rytter=True):
    """A cargo bike of this country: a box for the children between the two front wheels."""
    g=Del(f,u,v,w,a,.42)
    for x,y,r in ((-.66,0,.19),(.42,-.3,.17),(.42,.3,.17)):
        archivolt(g,x,y-.012,r,r-.035,r-.035,.036,.024,'2b2d33',9,0,tau)
    rings(g,[[(.42+x*k,y*k,z) for x,y in ((-.38,-.25),(.38,-.25),(.38,.25),(-.38,.25))] for z,k in ((.19,.84),(.54,1.))],m)
    g.block(.42,0,.548,.8,.54,.022,'efe2c8')
    g.block(.42,0,.565,.68,.42,.016,'6b4a30')
    for p,q in (((-.66,0,.19),(-.34,0,.2)),((-.34,0,.2),(.06,0,.3)),((-.34,0,.2),(-.47,0,.54)),((.05,0,.3),(.0,0,.66)),((.0,-.18,.67),(.0,.18,.67))):
        g.tube(p,q,.024,m,n=4)
    g.block(-.49,0,.56,.16,.08,.035,'2b2d33')
    if rytter:
        person(f,*g.at(-.36,0)[:2],w,a,'cykler')
    for k in range(boern):
        x,y,_=g.at(.56-.3*k,.08*(-1)**k)
        person(f,x,y,w+.18,a+folk.uniform(-.3,.3),'sidder',.27)


def pose(p,q,t,sag):
    x,d,z=(i+(j-i)*t for i,j in zip(p,q))
    return x,d,z-4*sag*t*(1-t)


def kaede(f,p,q,antal,sag):
    """A string of bulbs that glow at night."""
    for k in range(antal):
        now,naeste=pose(p,q,k/antal,sag),pose(p,q,(k+1)/antal,sag)
        f.tube(now,naeste,.006,iron,n=3)
        if k:
            lathe(f,*now[:2],[(now[2]-.055,.011),(now[2]-.029,.029),(now[2]-.005,.011)],'Lysstofrør',5)


for k in range(9):                                       # paper lanterns in the colours of the ring
    surface(f'Papirlygte {k}',wheel(k/9+.02,.66,1.),.6,glow=1.7)


def lygter(f,p,q,antal,sag,k0=0,r=.085):
    """Round paper lanterns on a line, in the order of the rainbow."""
    for k in range(antal+1):
        now=pose(p,q,k/(antal+1),sag)
        f.tube(now,pose(p,q,(k+1)/(antal+1),sag),.006,iron,n=3)
        if k:
            x,d,z=now
            lathe(f,x,d,[(z-2.05*r,.45*r),(z-1.6*r,.9*r),(z-1.02*r,r),(z-.45*r,.9*r),(z-.02*r,.42*r)],f'Papirlygte {(k+k0)%9}',8)


def parklygte(x,d,z,h=1.5,power=0.):
    """A globe on an iron post, light enough to stand here in numbers."""
    b=city_parts()
    lathe(b,0,0,[(0,.055*h),(.06*h,.05*h),(.07*h,.03*h),(.2*h,.024*h),(.22*h,.016*h),(.77*h,.013*h),(.785*h,.05*h),(.8*h,.05*h)],iron,6)
    lathe(b,0,0,[(.795*h,.04*h),(.83*h,.082*h),(.892*h,.1*h),(.955*h,.08*h),(.99*h,.03*h)],'opal',9)
    b.draw('Festplads • lygte',x,d,z)
    if power:
        lamp('Promenade lamp',xyz(x,d,z+.82*h),power,h*.123,'ffc57f')


vind=-.24                                                # the flags blow to the right and a little towards the viewer


def dannebrog(x,d,z,h=2.9,l=.78):
    """The national flag on a white pole. The first vertices are at the hoist."""
    b=city_parts()
    lathe(b,0,0,[(0,.07),(.07,.07),(.09,.03),(h,.013)],white,6)
    lathe(b,0,0,[(h,.02),(h+.03,.034),(h+.06,.012)],'e3a32a',6)
    b.draw('Flagstang',x,d,z)
    us,vs=(0.,.11,.22,.324,.432,.55,.67,.78,.89,1.),(0.,.143,.286,.4286,.5714,.714,.857,1.)
    points=[(.012+l*u,.1*l*u*sin(6.4*u+.5*v+x),-.757*l*v-.1*l*u*u) for u in us for v in vs]
    b=city_parts()
    for tone in ('fff6ea','c8202c'):
        faces=[(i*8+j,i*8+j+1,i*8+j+9,i*8+j+8) for i in range(9) for j in range(7) if (i==3 or j==3)==(tone=='fff6ea')]
        used=sorted({k for quad in faces for k in quad})
        b.add([points[k] for k in used],[tuple(used.index(k) for k in quad) for quad in faces],tone)
    b.draw('Dannebrog',x,d,z+.985*h,vind+.12*sin(3*x))['breeze']=1.

# Trees of the park: a spray of small leaves at the end of every branch, the
# light ones on top. The last tints are blossoms.
LOEV=['4c7633','6a983f','8eb64e','b2cc60','cfdc7e','6a9049','93b45e','b8ce70','d6dd90','74303e','9c4650','bd6660','d58c78','5c8a3e',
      'd8432f','f0a03a','f8efd8','8a6fc0','e98aa6','f4cf4e','b8324a','7d2f3c']


def blad(tone):
    """Leaves of the near trees let more of the low sun through."""
    m=foliage('Festplads • '+tone,tone)
    for node in m.node_tree.nodes:
        if node.type=='MIX_SHADER':
            node.inputs[0].default_value=.47
    return m


kroner=Batch([blad(h) for h in LOEV])
grene,ved=city_parts(),Random(8000)
LIND,BIRK,BOEG,AEBLE=(1,2,3,4),(5,6,7,8),(9,10,11,12),(13,2,3,4)


def kvast(p,w,h,tint,n,size=.27):
    """Leaves round the end of a branch, each about size metres long with two small ones beside it."""
    for j in range(n):
        a,u=2.4*j+ved.uniform(-.4,.4),ved.uniform(-.9,1.)
        out,side=xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        end=p+out*w*sqrt(1-.8*u*u)*ved.uniform(.72,1.08)+up*h*u
        way=(out*.8+side*ved.uniform(-.7,.7)+up*ved.uniform(-.55,.45)).normalized()*size*ved.uniform(.75,1.2)
        shade=tint[1:] if u>.02 else tint[:2]
        base,t=end-way,way.cross(up).normalized()*size*ved.uniform(.2,.28)
        mid=base.lerp(end,.5)+up*.07*size
        kroner.face([base,mid-t,end,mid+t],ved.choice(shade))
        for s in (-1,1):
            q=p.lerp(end,ved.uniform(.45,1.1))
            e=q+(out*.3+side*.5*s+up*ved.uniform(-.3,.3)).normalized()*size*.72
            t=(e-q).cross(up).normalized()*size*.17
            m=q.lerp(e,.55)+up*.05*size
            kroner.face([q,m-t,e,m+t],ved.choice(shade))


def skygge(x,d,z,h,wide,low,high,antal,tint,size):
    """Broad leaves in the shade of the crown close the gaps between the sprays."""
    for j in range(antal):
        a,t=2.4*j,(j+.5)/antal
        w=wide*h*sin(pi*(.16+.74*t))*ved.uniform(.2,1.)
        p=xyz(x+w*cos(a),d+w*sin(a),z+h*(low+(high-low)*t))
        out,side=xyz(cos(a),sin(a),0)*size,xyz(-sin(a),cos(a),ved.uniform(-.5,.5))*.72*size
        kroner.face([p-out,p-side+up*.4*size,p+out-up*.4*size,p+side+up*.4*size],ved.choice(tint[:2]))


def trae(x,d,h,tint=LIND,wide=1.,ends=58,n=11,z=None,bark='Bark',low=.3):
    """A broad crown of separate clouds on a forked trunk."""
    z=eng(x,d) if z is None else z
    row=TreeSpan(x,d,z,kroner,grene)
    grene.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,bark,.017*h,7)
    for j in range(ends):
        t,a=(j+.5)/ends,2.4*j+ved.uniform(-.2,.2)
        w=wide*h*.35*sin(pi*(.2+.72*t))*(1. if j%3 else .5)*ved.uniform(.9,1.1)
        c=x+w*cos(a),d+w*sin(a),z+h*(low+.05+(.84-low)*t)
        if j%3==1:
            grene.tube((x,d,z+(low+.04)*h),c,.012*h,bark,.003*h,4)
        kvast(xyz(*c),.125*h*wide**.5,.1*h,tint,n,(.045*h+.09)*(58/ends)**.4)
    skygge(x,d,z,h,.27*wide,low+.06,.84,round(1.4*ends),tint,.052*h)
    row.finish()
    optaget.append((x,d,.4))


def birk(x,d,h,z=None):
    """A birch: a slender white trunk and a light, hanging crown."""
    z=eng(x,d) if z is None else z
    row=TreeSpan(x,d,z,kroner,grene)
    lean=ved.uniform(-.05,.05)*h
    grene.tube((x,d,z-.05),(x+lean,d,z+.86*h),.018*h,'f1ecdf',.005*h,6)
    for k in range(4):
        grene.vertical(x+lean*(.1+.12*k),d,z+h*(.06+.1*k),z+h*(.072+.1*k),.0187*h,'3c3a36',n=6)
    for j in range(58):
        t,a=(j+.5)/58,2.4*j+ved.uniform(-.3,.3)
        w=h*.2*sin(pi*(.16+.78*t))*(1. if j%3 else .35)
        kvast(xyz(x+lean*.8+w*cos(a),d+w*sin(a),z+h*(.27+.68*t)),h*.085,h*.07,BIRK,10,.2)
    skygge(x+.7*lean,d,z,h,.13,.3,.9,60,BIRK,.034*h)
    row.finish()
    optaget.append((x,d,.35))


def busk(x,d,r,tint=AEBLE,bloom=None,z=None):
    """A round shrub, in flower if bloom names a tint."""
    z=eng(x,d) if z is None else z
    row=TreeSpan(x,d,z,kroner,grene)
    for j in range(8):
        a,w=2.4*j,r*.66*sqrt((j+.3)/8)
        kvast(xyz(x+w*cos(a),d+w*sin(a),z+r*(.72-.5*(w/r)**2)),.44*r,.42*r,tint,9,.17)
    if bloom:
        for j in range(round(60*r)):
            a,e=2.4*j,ved.uniform(.1,1.35)
            p=xyz(x+r*1.02*cos(a)*cos(e),d+r*1.02*sin(a)*cos(e),z+r*(.3+.86*sin(e)))
            s,t=xyz(.05,0,0),xyz(0,.02,.045)
            kroner.face([p-s,p-t,p+s,p+t],bloom)
    row.finish()
    optaget.append((x,d,r))


def haek(points,h=.34,w=.26,tint=AEBLE,bloom=None):
    """A loose hedge along a line."""
    for (x,d),(X,D) in zip(points,points[1:]):
        n=max(1,round(hypot(X-x,D-d)/.3))
        row=TreeSpan((x+X)/2,(d+D)/2,eng(x,d),kroner,grene)
        for k in range(n):
            t=(k+.5)/n
            u,v=x+(X-x)*t,d+(D-d)*t
            p=xyz(u,v,eng(u,v)+.55*h)
            kvast(p,.62*w,.45*h,tint,8,.15)
            if bloom and k%2==0:
                for i in range(4):
                    q=p+xyz(ved.uniform(-.14,.14),-w*.6,0)+up*ved.uniform(-.1,.4)*h
                    s,t0=xyz(.036,0,0),xyz(0,.015,.036)
                    kroner.face([q-s,q-t0,q+s,q+t0],bloom)
        row.finish()


def blomst(p,h,bloom):
    """A garden flower: three blades and two heads turned to the walk."""
    for k in range(3):
        a=ved.uniform(0,pi)
        s=xyz(cos(a),sin(a),0)
        tip=p+up*h*ved.uniform(.7,1.)+s*h*ved.uniform(-.4,.4)
        kroner.face([p-s*.016,p.lerp(tip,.55)+s*.03,tip,p.lerp(tip,.55)-s*.03],ved.choice((1,2,3,6)))
    for k in range(2):
        q=p+up*h*ved.uniform(.8,1.12)+xyz(ved.uniform(-.06,.06),ved.uniform(-.05,.05),0)
        s,t=xyz(ved.uniform(.032,.05),0,0),xyz(0,.022,ved.uniform(.034,.05))
        kroner.face([q-s,q-t,q+s,q+t],bloom)


def stokrose(p,h,bloom):
    """A hollyhock: broad leaves at the foot and blossoms up the stem."""
    lean=xyz(ved.uniform(-.05,.05),ved.uniform(-.04,.02),0)
    side=xyz(.009,0,0)
    kroner.face([p-side,p+side,p+up*h+lean+side*.5,p+up*h+lean-side*.5],1)
    for k in range(6):
        a=k*2.4+ved.uniform(-.4,.4)
        q=p+up*h*(.05+.055*k)
        out,s=xyz(cos(a),sin(a),.25)*.1,xyz(-sin(a),cos(a),0)*.045
        kroner.face([q,q+out*.6-s,q+out,q+out*.6+s],ved.choice((1,2,13)))
    for k in range(8):
        t=.36+.08*k
        q=p+up*h*t+lean*t+xyz(ved.uniform(-.045,.045),-.03,0)
        r=.062*(1.18-.6*t)
        kroner.face([q+xyz(r*cos(i*tau/5),-.008*(i%2),r*sin(i*tau/5)) for i in range(5)],bloom)


def ranke(f,x0,x1,y,z0,z1,bloom,n=46):
    """A climbing rose on a wall, in the axes of f."""
    x,d,_=f.at((x0+x1)/2,y)
    row=TreeSpan(x,d,f.at(0,0)[2],kroner,grene)
    for k in range(n):
        t=ved.random()
        u=x0+(x1-x0)*(.5+(ved.random()-.5)*(.45+.75*t))
        q=xyz(*f.at(u,y-ved.uniform(.015,.05),z0+(z1-z0)*t))
        e,s=xyz(ved.uniform(-.05,.05),-.02,ved.uniform(.01,.06)),xyz(.03,0,.012)
        kroner.face([q-e,q-s,q+e,q+s],ved.choice((0,1,2,13)))
        if k%3==0:
            q=q+xyz(0,-.025,0)
            kroner.face([q+xyz(.032*cos(i*tau/5),0,.032*sin(i*tau/5)) for i in range(5)],bloom)
    row.finish()


def bed(x,d,a0,b0,turn,k,blooms,taet=46,name='Blomstereng',loft=0.):
    """A drift of flowers on longer grass."""
    if name:
        plet(x,d,a0,b0,turn,k,.012+.0009*(k%7),name,'Ground cover • blomster')
    row=TreeSpan(x,d,eng(x,d),kroner)
    for i in range(round(taet*a0*b0)):
        r,t=sqrt(ved.random())*1.02,ved.uniform(0,tau)
        u,v=a0*r*cos(t),b0*r*sin(t)
        X,D=local(x,d,turn,u,v)
        drift=sin(1.5*u+k)+sin(2.1*v+.8*u+2*k)
        blomst(xyz(X,D,eng(X,D)+loft),ved.uniform(.13,.24),blooms[int((drift+2)*1.45+k)%len(blooms)])
    row.finish()


# Møllestien: tiny houses of one storey on both sides of a cobbled lane.
group('26  •  Møllestien')
stien=kurve([(-2.6,-107.),(-3.4,-100.),(-5.6,-93.6),(-9.2,-88.4),(-14.,-84.9),(-19.6,-82.6),(-28.,-80.8)],12)
baand(stien,-1.02,1.02,.03,'Pigsten','Ground cover • brosten')
baand(stien,-.17,.17,.036,'Bordursten','Ground cover • brosten')
for s in (-1,1):
    baand(stien,s*.98-.07,s*.98+.07,.036,'Bordursten','Ground cover • brosten')
optaget.extend((x,d,1.1) for x,d in stien)
buer=[0.]
for p,q in zip(stien,stien[1:]):
    buer.append(buer[-1]+hypot(q[0]-p[0],q[1]-p[1]))


def ved_stien(s,v=0.):
    """A point s metres along the lane and v metres to its left, with the bearing of the lane there."""
    i=max(0,min(len(stien)-2,next((k for k,t in enumerate(buer) if t>s),len(buer))-1))
    t=(s-buer[i])/(buer[i+1]-buer[i])
    a=retning(stien,i)*(1-t)+retning(stien,i+1)*t
    x,d=(p+(q-p)*t for p,q in zip(stien[i],stien[i+1]))
    return (*local(x,d,a,0,v),a)


for m,h,l in (('Tagsten • gammel','c4552a','7f3320'),('Tagsten • rød','bb4524','74301f')):
    city_bond(surface(m,h,.74,texture=(l,(3.7,4.6,2.4),.016)),course=.071)


def lillehus(x,d,a,w,mur,doer,*,L=1.62,h=.8,rise=.86,tag='Tagsten • gammel',kvist=0,bind=False,karm='fffaf0',rose=None):
    """One of the tiny houses. The front looks to -v of its own axes."""
    f=city_parts()
    z=eng(x,d)
    g=Del(f,x,d,z,a)
    u,t=w/2,L/2
    g.block(0,0,h/2-.1,w,L,h+.2,mur)
    g.block(0,0,.02,w+.034,L+.034,.2,'2f2d30')
    g.add([(s*u,y,k) for s in (-1,1) for y,k in ((-t,h),(t,h),(0,h+rise))],[(0,2,1),(3,4,5)],mur)
    U,T,e=u+.07,t+.11,h-.11*rise/t
    for s in (-1,1):                                     # two slabs of tiles that meet at the ridge
        ring=[(-U,s*T,e),(U,s*T,e),(U,0,h+rise),(-U,0,h+rise)]
        rings(g,[[(i,j,k+lift) for i,j,k in (ring if s<0 else ring[::-1])] for lift in (.004,.062)],tag)
        for i in (-1,1):
            g.tube((i*(U+.004),s*T,e+.026),(i*(U+.004),0,h+rise+.026),.031,karm,n=4)
        g.block(0,s*(T-.028),e-.012,2*U-.05,.04,.045,karm)
    g.block(0,0,h+rise+.062,2*U+.02,.11,.05,'dcc4ae')
    c=.27*w
    g.block(c,.1,h+rise+.03,.19,.19,.5,'b4532f')
    g.block(c,.1,h+rise+.29,.235,.235,.045,'d9c3ab')
    n=3 if w<2.2 else 4
    dp=1 if n==3 else 2
    for k in range(n):
        px=(k-(n-1)/2)*(w-.34)/n*1.06
        if k==dp:
            g.block(px,-t-.012,.31,.37,.034,.62,karm)
            g.block(px,-t-.03,.275,.27,.026,.5,doer)
            g.block(px,-t-.031,.565,.27,.024,.06,'honey')
            g.block(px,-t-.15,.035,.46,.25,.07,'Kløvet granit')
            continue
        g.block(px,-t-.012,.45,.36,.034,.41,karm)
        g.block(px,-t-.028,.45,.285,.02,.335,folk.choice(['honey','honey','cool',sky,'honey']))
        g.block(px,-t-.041,.45,.022,.012,.335,karm)
        g.block(px,-t-.041,.51,.285,.012,.022,karm)
        g.block(px,-t-.04,.235,.4,.07,.03,karm)
    for s in (-1,1):                                     # gable windows
        for y,k,q in ((-.32,.45,.3),(.3,.45,.3),(0,h+.3*rise,.26)):
            g.block(s*(u+.012),y,k,.034,q+.07,q+.08,karm)
            g.block(s*(u+.028),y,k,.02,q,q+.01,folk.choice(['honey','cool','honey']))
            g.block(s*(u+.041),y,k,.012,.02,q+.01,karm)
    if bind:                                             # dark timbers in the white walls
        for k in range(n+1):
            g.block((k-n/2)*(w-.05)/n,-t-.004,h/2,.052,.03,h,'4a3a33')
        g.block(0,-t-.004,h-.03,w,.034,.055,'4a3a33')
        g.block(0,-t-.003,.185,w,.032,.045,'4a3a33')
        for s in (-1,1):
            for y in (-t+.03,-.02,t-.03):
                g.block(s*(u+.004),y,h/2,.03,.052,h,'4a3a33')
            g.block(s*(u+.004),0,h-.02,.034,L-.01,.055,'4a3a33')
    for k in range(kvist):
        px=(k-(kvist-1)/2)*.9-.16*w*(kvist==1)
        y0=-t*.62
        g.block(px,y0+.2,h+.42*rise,.44,.6,.36,mur)
        g.block(px,y0-.11,h+.43*rise,.37,.03,.29,karm)
        g.block(px,y0-.125,h+.43*rise,.29,.02,.22,'honey')
        rings(g,[[(px-.29,y0-.17,h+.6*rise+k0),(px+.29,y0-.17,h+.6*rise+k0),(px+.29,y0+.62,h+.84*rise+k0),(px-.29,y0+.62,h+.84*rise+k0)] for k0 in (0,.045)],tag)
    f.draw('Møllestien • hus',0,0,0)
    side=folk.choice((-1,1))
    for k in range(round(5.2*w)):                        # hollyhocks between the windows
        px=ved.uniform(-u+.06,u-.06)
        dx=(dp-(n-1)/2)*(w-.34)/n*1.06
        if abs(px-dx)<.3 or ved.random()<.25:
            continue
        X,D,_=g.at(px,-t-ved.uniform(.1,.24))
        row=TreeSpan(X,D,z,kroner)
        (stokrose if ved.random()<.55 else blomst)(xyz(X,D,z),ved.uniform(.5,.84) if ved.random()<.7 else .26,ved.choice((14,18,18,20,16,21,19,17)))
        row.finish()
    if rose:
        dx=(dp-(n-1)/2)*(w-.34)/n*1.06
        ranke(g,dx+side*.2,dx+side*.46,-t-.03,.02,h-.07,rose)
        ranke(g,dx-.3,dx+.3,-t-.03,.62,h-.06,rose,20)
    optaget.append((x,d,.55*w))
    return g


# Width, gap, setback, eaves, rise of the roof, wall, door, dormers, timbers, roses. Neighbours never share a height.
gul,ocker,roed,blaa,lyseblaa,hvid,rosa='f2b32c','dd9440','b03a27','3b74a6','8dbacf','fffaf0','e58f7a'
raekke=[(1.95,0,.1,.74,.8,gul,blaa,0,False,18),(2.4,.0,-.06,.9,.94,hvid,'3d6b57',2,True,14),(1.75,.26,.12,.7,.76,blaa,hvid,0,False,18),
        (2.2,.0,-.02,.84,.9,roed,hvid,1,False,16),(1.9,.0,.16,.72,.82,hvid,blaa,0,False,20),(2.6,.5,-.1,.92,.98,ocker,'3d6b57',2,False,14),
        (1.8,.0,.1,.76,.78,lyseblaa,roed,0,False,18),(2.3,.0,-.04,.88,.92,hvid,roed,1,True,None),(1.85,.34,.12,.7,.8,gul,'4a3a33',0,False,16),
        (2.5,.0,-.04,.9,.96,rosa,hvid,2,False,18),(2.1,.0,.14,.74,.82,roed,hvid,0,False,20),(2.3,.4,0,.86,.9,hvid,blaa,1,False,14),(2.4,.0,.12,.76,.84,gul,blaa,0,False,18)]
s=12.6
for k,(w,gap,back,h,rise,mur,doer,kvist,bind,rose) in enumerate(raekke):
    s+=gap+w/2
    x,d,a=ved_stien(s,-2.12-back)
    lillehus(x,d,a+pi+(.05 if k%3==1 else -.03 if k%3==2 else 0),w,mur,doer,kvist=kvist,bind=bind,rose=rose,h=h,rise=rise,tag='Tagsten • rød' if k%3==1 else 'Tagsten • gammel')
    s+=w/2*1.06
# On the other side of the lane four more turn their gardens to the viewer.
for x,d,a,w,mur,doer,kvist,bind,h in ((-9.3,-96.2,2.02,2.2,ocker,hvid,1,False,.8),(-13.1,-92.1,2.42,2.3,blaa,hvid,1,False,.84),(-16.4,-89.7,2.62+pi/2,1.9,hvid,roed,0,True,.9),(-20.6,-88.,2.76,2.4,gul,'3d6b57',2,False,.8)):
    lillehus(x,d,a,w,mur,doer,kvist=kvist,bind=bind,h=h)

# The stage of the festival under an arched canvas, with the colours of the ring behind the band.
group('27  •  Scenen')
for k in range(18):
    surface(f'Ring {k}',wheel(k/18+.02,.74,1.),.62,glow=.6)
surface('Bagtæppe','28406e',.8,texture=('1f3158',(1.,2.,1.),.004),glow=.05)
scene=along(-7.3,-8.9)
plet(*scene,4.1,2.5,road_angle,.4,.012,'Grussti','Ground cover • scene',.1)
optaget.append((*scene,3.6))
f=city_parts()
g=Del(f,*scene,.027,road_angle)
W,D=2.75,1.35
g.block(0,0,.15,2*W,2*D,.36,'30333b')
g.block(0,0,.345,2*W+.08,2*D+.08,.03,'a87d52')
for s in (-1,1):
    for k in range(3):
        g.block(s*(W+.13+.2*k),.4,.15-.055*k,.2,.7,.3-.11*k,'8a6a4a')
    for y in (-D+.1,D-.1):                               # towers of light alloy
        for i in (-.055,.055):
            for j in (-.055,.055):
                g.tube((s*(W+.02)+i,y+j,.36),(s*(W+.02)+i,y+j,2.),.012,'d5d9dc',n=3)
        for k in range(6):
            g.tube((s*(W+.02)-.055,y-.055,.4+.26*k),(s*(W+.02)+.055,y-.055,.66+.26*k),.008,'d5d9dc',n=3)
    g.block(s*(W+.52),-D+.1,.52,.42,.36,1.04,'24262c')   # loudspeakers
    for k in range(3):
        g.block(s*(W+.52),-D-.09,.2+.33*k,.34,.02,.27,'3b3f48')
archivolt(g,0,-D-.3,1.98,W+.12,.74,.06,2*D+.42,'Teltdug',18)
for k in range(9):
    x0,x1=(-1+2*k/9)*(W-.02),(-1+2*(k+1)/9)*(W-.02)
    top0,top1=(1.98+.735*sqrt(max(0,1-(x/(W+.12))**2)) for x in (x0,x1))
    g.add([(x0,D-.06,.36),(x1,D-.06,.36),(x1,D-.06,top1),(x0,D-.06,top0),(x0,D,.36),(x1,D,.36),(x1,D,top1),(x0,D,top0)],
          [(0,1,2,3),(7,6,5,4),(3,2,6,7)],'Bagtæppe')
for k in range(18):                                      # the ring of the museum as the emblem of the week
    p,q=(k*tau/18,(k+1)*tau/18)
    for y in (-.066,):
        g.add([(r*1.9*cos(t),D+y,1.5+r*.62*sin(t)) for r,t in ((.72,p),(.72,q),(1.,q),(1.,p))],[(0,3,2,1)],f'Ring {k}')
g.tube((-W,-D+.1,2.0),(W,-D+.1,2.0),.03,'d5d9dc',n=5)
for k in range(9):                                       # the lamps on the front beam
    x=-W+.45+k*(2*W-.9)/8
    g.tube((x,-D+.1,1.97),(x,-D+.2,1.83),.035,'2b2d33',.055,n=7)
    g.tube((x,-D+.202,1.827),(x,-D+.208,1.82),.045,'Lysstofrør',n=7)


def musiker(x,y,instrument,a=-pi/2):
    p=Del(g,x,y,.36,a)
    person(p,0,0,0,0,'peger',.47,folk.choice(['20252d','f4ead6','9c1323','2f5f86']))
    if instrument in ('guitar','bas'):
        m='b5532f' if instrument=='guitar' else '2b2d33'
        p.tube((.12,-.09,.25),(.13,.02,.27),.07,m,.055,n=8)
        p.tube((.13,.02,.27),(.15,.3,.36),.013,'5a3b28',n=4)
    elif instrument=='horn':
        p.tube((.07,0,.36),(.27,0,.35),.013,'e3a32a',n=4)
        p.tube((.25,0,.35),(.34,0,.35),.015,'e3a32a',.055,n=7)
    elif instrument=='mikrofon':
        p.tube((.17,0,0),(.17,0,.38),.008,iron,n=4)
        p.tube((.17,0,.38),(.12,0,.41),.014,'2b2d33',n=5)
    elif instrument=='tangenter':
        p.block(.24,0,.23,.15,.62,.045,'2b2d33')
        p.block(.225,0,.256,.09,.58,.012,'f4efe2')
        for s in (-1,1):
            p.tube((.24,.26*s,0),(.24,-.2*s,.21),.012,iron,n=3)


for x,y,k in ((0,-.86,'mikrofon'),(-1.05,-.62,'guitar'),(1.05,-.62,'bas'),(-1.95,-.1,'tangenter'),(1.85,.12,'horn'),(2.2,-.02,'horn'),(-.55,-.72,'mikrofon')):
    musiker(x,y,k,-pi/2+(.7 if k=='tangenter' else 0)-.12*x)
g.block(0,.55,.43,1.2,.9,.14,'3b3f48')                   # drums on their riser
person(g,0,.8,.5,-pi/2,'stol',.47,'f4ead6')
for x,y,z,r,l,m in ((0,.42,.66,.17,.2,'c8402f'),(-.34,.5,.72,.09,.1,'c8402f'),(.34,.5,.72,.1,.12,'c8402f')):
    if r>.15:
        g.tube((x,y-l/2,z),(x,y+l/2,z),r,m,n=12)
        g.tube((x,y-l/2-.008,z),(x,y-l/2,z),r*.9,'f4ead6',n=12)
    else:
        g.vertical(x,y,z-l/2,z+l/2,r,m,n=9)
        g.vertical(x,y,z+l/2,z+l/2+.008,r*.95,'f4ead6',n=9)
for x in (-.42,.44):
    g.tube((x,.3,.5),(x,.3,.95),.008,iron,n=3)
    lathe(g,x,.3,[(.945,.14),(.955,.13),(.965,.02)],'e3b84a',9)
f.draw('Festuge • scene',0,0,0)
for x,tint in ((-1.3,'ffb37a'),(1.3,'ff9fb8')):
    lamp('Scene',xyz(*g.at(x,-D+.1,1.9)),26.,.34,tint,xyz(*g.at(x*.6,.3,.5)))

# The audience: a crowd at the stage, then friends on the grass behind it.
f=city_parts()
for k in range(118):
    t=(k+.5)/118
    u,v=-7.3+folk.uniform(-3.5,3.5)*(1-.25*t),-10.95-3.6*t**1.25+folk.uniform(-.1,.1)
    x,d=along(u,v)
    a=atan2(scene[1]-d,scene[0]-x)+folk.uniform(-.2,.2)
    (barn if folk.random()<.08 else person)(f,x,d,eng(x,d),a,'jubler' if folk.random()<.34 else 'staar')
optaget.append((*along(-7.3,-12.3),2.9))
f.draw('Festuge • publikum',0,0,0)

# White tents with pointed roofs behind the long tables.
group('28  •  Telte og langborde')
VARER=['b8402f','d98a2f','2f6d9a','3e7d68','e9c46a','8a5a34','c9b79a','a83e62','efe4cc','6fa3a8','c98a7c','7d5a8c']


def varer(f,u,v,w,l,b,n):
    """Bread, bottles, bowls and jars on a counter."""
    for k in range(n):
        x,y=u+l*((k+.5)/n-.5)+folk.uniform(-.02,.02),v+folk.uniform(-.5,.5)*b
        m,s=folk.choice(VARER),folk.random()
        if s<.4:
            h=folk.uniform(.03,.08)
            f.block(x,y,w+.5*h,folk.uniform(.06,.12),folk.uniform(.05,.1),h,m)
        elif s<.75:
            r=folk.uniform(.024,.044)
            lathe(f,x,y,[(w,r*.6),(w+r*1.3,r),(w+r*2.6,r*.45),(w+r*3.1,r*.6)],m,6)
        else:
            lathe(f,x,y,[(w,.02),(w+.035,.055),(w+.05,.05)],m,7)


def telt(f,x,d,a,s=.84,h=1.5,m=None):
    """A square tent with a pointed roof, open to the front."""
    g=Del(f,x,d,eng(x,d),a)
    ring=((-1,-1),(1,-1),(1,1),(-1,1))
    for i,j in ring:
        g.tube((i*s,j*s,0),(i*s,j*s,.7),.018,'e8e6e0',n=5)
    rings(g,[[(i*s*k,j*s*k,z) for i,j in ring] for z,k in ((.62,1.05),(.71,1.05),(.8,.8),(.96,.5),(1.18,.22),(h,.035))],'Teltdug')
    lathe(g,0,0,[(h-.02,.02),(h+.1,.012)],'e3a32a',5)
    if m:                                                # a coloured hem
        for i,j,w,b in ((0,-1.055*s,2.1*s,.012),(0,1.055*s,2.1*s,.012),(-1.055*s,0,.012,2.1*s),(1.055*s,0,.012,2.1*s)):
            g.block(i,j,.645,w,b,.045,m)
    g.block(0,s-.012,.32,2*s-.05,.014,.62,'Teltdug')
    for i in (-1,1):
        g.block(i*(s-.012),.28,.32,.014,2*s-.62,.62,'Teltdug')
    g.block(0,-.5*s,.15,1.62*s,.3,.3,folk.choice(['f4ead6','c8402f','35628a','3e7d68','e9b44c']))
    varer(g,0,-.5*s,.3,1.45*s,.2,7)
    g.block(0,.1,.585,1.1*s,.05,.03,'Lysstofrør')
    for k in range(folk.choice([1,2])):
        person(g,-.3+.62*k,-.02,0,-pi/2,'peger')
    for k in range(folk.choice([1,2,3,3])):              # customers
        person(g,folk.uniform(-.7,.7),-s-.28-.3*k*folk.random(),0,pi/2+folk.uniform(-.5,.5),folk.choice(['staar','peger']))
    optaget.append((x,d,1.3*s))


f=city_parts()
for k in range(5):
    telt(f,-10.3+2.42*k,-57.35+.1*k,.05+.05*k-.1,m=['c8402f',None,'e9b44c',None,'3f7f96'][k])
f.draw('Festuge • telte',0,0,0)


def langbord(f,x,d,a,l=8.6):
    """One long table with a white cloth, lanterns and guests on both sides."""
    g=Del(f,x,d,eng(x,d)+.03,a)
    g.block(0,0,.182,l,.27,.02,'fffaf0')
    for s in (-1,1):
        g.block(0,s*.139,.15,l,.01,.075,'efe4d0')
        g.block(0,s*.3,.104,l,.1,.016,'c3935a')
    for k in range(int(l/1.4)+1):
        x0=-l/2+.12+k*(l-.24)/int(l/1.4)
        g.block(x0,0,.086,.03,.22,.172,'8a6a4a')
        for s in (-1,1):
            g.block(x0,s*.3,.047,.03,.08,.1,'8a6a4a')
    for k in range(int(l/.33)):
        x0=-l/2+.22+.33*k
        for s in (-1,1):
            if folk.random()<.87:
                (barn if folk.random()<.12 else person)(g,x0+folk.uniform(-.03,.03),s*.31,0,-s*pi/2+folk.uniform(-.3,.3),'stol')
            g.vertical(x0,s*.085,.192,.2,.042,'dfe6ea',n=7)
        if k%3==1:                                       # a lantern
            g.vertical(x0+.15,0,.192,.205,.04,iron,n=6)
            g.vertical(x0+.15,0,.205,.3,.032,'Lanterne',n=6)
            g.vertical(x0+.15,0,.3,.335,.042,iron,.01,n=6)
        elif k%3==0:
            g.vertical(x0+.12,.01,.192,.27,.017,'5d8a5a' if k%2 else '8a3350',.009,n=5)
        else:
            lathe(g,x0+.15,0,[(.192,.03),(.225,.06),(.24,.055)],folk.choice(VARER),7)
    person(g,-l/2-.42,.2,0,.3,'peger')


f=city_parts()
for k,(x,d) in enumerate(((-4.5,-59.9),(-4.1,-62.3),(-3.7,-64.7))):
    langbord(f,x,d,.1)
stolper=[local(-4.1,-62.3,.1,u,v) for v in (-4.0,0,4.0) for u in (-5.1,0,5.1)]
del stolper[4]
for x,d in stolper:
    f.vertical(x,d,eng(x,d),eng(x,d)+1.86,.022,'6b4a30',n=5)
top=[(x,d,eng(x,d)+1.84) for x,d in stolper]
for n,(p,q) in enumerate(((0,1),(1,2),(3,4),(5,6),(6,7),(0,3),(2,4),(3,5),(4,7),(1,6))):
    if n%2:
        kaede(f,top[p],top[q],15,.13)
    else:
        lygter(f,top[p],top[q],9,.14,n)
f.draw('Festuge • langborde',0,0,0)
for u,v in ((-2.6,.4),(2.6,-.4)):
    x,d=local(-4.1,-62.3,.1,u,v)
    lamp('Langborde',xyz(x,d,eng(x,d)+1.75),46.,.34,'ffc98c')

# Food stalls and a van on the far side of the cross path, tables under parasols on the near side.
f=city_parts()


def bod(f,x,d,a,l,m,s='fff6e4'):
    """A stall under a striped cloth, open to the path at -v."""
    g=Del(f,x,d,eng(x,d),a)
    for i in (-.5,.5):
        g.tube((i*l,-.4,0),(i*l,-.4,.6),.013,'8f979c',n=4)
        g.tube((i*l,.4,0),(i*l,.4,.78),.013,'8f979c',n=4)
    n=8
    for k in range(n):
        p,q=(-.54+1.08*k/n)*l,(-.54+1.08*(k+1)/n)*l
        c=s if k%2 else m
        g.face([(p,-.58,.58),(q,-.58,.58),(q,.42,.8),(p,.42,.8)],c)
        g.face([(p,-.58,.5),(q,-.58,.5),(q,-.58,.58),(p,-.58,.58)],c)
        g.face([(p,.42,.1),(p,.42,.8),(q,.42,.8),(q,.42,.1)],s)
    g.block(0,-.2,.12,.96*l,.34,.24,m)
    g.block(0,-.2,.25,1.*l,.4,.025,'e6cfa8')
    varer(g,0,-.2,.262,.9*l,.24,8)
    g.block(0,-.05,.62,.7*l,.035,.025,'Lysstofrør')
    for k in range(2):
        person(g,(-.24+.5*k)*l,.14,0,-pi/2+folk.uniform(-.2,.2),'peger')
    optaget.append((x,d,.8*l))


for k,(x,m) in enumerate(((6.9,'c8402f'),(8.75,'2f7a5c'),(10.6,'e9a53a'))):
    bod(f,x,-63.3-.04*k,-.03,1.6,m)
g=Del(f,13.1,-63.2,eng(13.1,-63.2),-.02)                 # the van
rings(g,[[(x*k,y*k,z) for x,y in ((-1.2,-.44),(1.2,-.44),(1.26,-.38),(1.26,.38),(1.2,.44),(-1.2,.44),(-1.26,.38),(-1.26,-.38))] for z,k in ((.2,1.),(1.02,1.),(1.1,.95))],'e9614a')
g.block(0,-.445,.42,2.36,.012,.1,'fff6e4')
g.block(-.15,-.448,.72,1.5,.012,.36,'honey')
g.block(-.15,-.5,.53,1.56,.14,.025,'e6cfa8')
for k in range(8):
    p,q=-.95+.2*k,-.75+.2*k
    c='fff6e4' if k%2 else 'e9b44c'
    g.face([(p,-.86,.78),(q,-.86,.78),(q,-.45,.96),(p,-.45,.96)],c)
    g.face([(p,-.45,.945),(q,-.45,.945),(q,-.86,.765),(p,-.86,.765)],c)
for x in (-.8,.8):
    for y in (-.42,.38):
        g.tube((x,y,.17),(x,y+.05,.17),.17,'2b2d33',n=11)
for x in (-.5,.2):
    person(g,x,-.36,.31,-pi/2,'peger')
optaget.append((13.1,-63.2,1.6))
for x,n in ((6.6,4),(8.9,2),(10.4,5),(12.6,3),(13.4,4)):  # queues
    for k in range(n):
        person(f,x+.1*k+folk.uniform(-.06,.06),-64.35-.34*k,eng(x,-64.6)+.03,pi/2+folk.uniform(-.4,.4),folk.choice(['staar','staar','peger']))
for k,(x,d) in enumerate(((6.7,-68.3),(8.6,-68.9),(10.6,-68.6),(12.4,-68.2),(7.6,-70.1),(9.7,-70.4))):
    z=eng(x,d)
    cafebord(f,x,d,z,(3,4,2,3,4,2)[k],folk.uniform(0,1.5))
    parasol(f,x,d,z,.66,.92,*(('c8402f','fff4dc'),('fff4dc',None),('3f7f96','fff4dc'),('e9b44c','fff4dc'),('fff4dc',None),('c8402f','fff4dc'))[k])
    optaget.append((x,d,.8))
f.draw('Festuge • boder',0,0,0)
lamp('Boder',xyz(8.8,-64.6,eng(8.8,-64.6)+1.5),34.,.34,'ffc284')
for k in (1,3):                                          # light inside the tents shines through the canvas
    x,d=-10.3+2.42*k,-57.35+.1*k
    lamp('Telt',xyz(x+(1.2 if k==1 else -1.2),d-1.25,eng(x,d)+.9),15.,.3,'ffd9a6')

# A small skate park above the cross path.
group('29  •  Skaterbane og legeplads')
g0=[local(skx,skd,ska,u,v) for u,v in ((-3.9,-2.05),(3.9,-2.05),(3.9,2.05),(-3.9,2.05))]
def plade(i,j):
    (x,d),(X,D)=[(p[0]+(q[0]-p[0])*i/12,p[1]+(q[1]-p[1])*i/12) for p,q in ((g0[0],g0[1]),(g0[3],g0[2]))]
    u,v=x+(X-x)*j/6,d+(D-d)*j/6
    return xyz(u,v,eng(u,v)+.03)
grid_mesh('Ground cover • skaterbane',12,6,plade,'Beton')
optaget.extend((skx+u,skd,2.5) for u in (-2.2,0,2.2))
f=city_parts()
g=Del(f,skx,skd,eng(skx,skd)+.02,ska)


def rampe(x,s,b,y0=0.,r=.74,m='Beton'):
    """A quarter pipe that rises towards s along u, b metres wide."""
    kurven=[(x+s*r*sin(t*.35*pi/7),r*(1-cos(t*.35*pi/7))) for t in range(8)]
    e,h=kurven[-1]
    outline=kurven+[(e+s*.4,h),(e+s*.4,0)]
    polygon(g,outline[::-1] if s>0 else outline,y0-b/2,b,m)
    for i in (-1,1):                                     # a band of colour on the cheeks
        polygon(g,[(e+s*.02,.03),(e+s*.38,.03),(e+s*.38,h-.05),(e+s*.02,h-.05)][::1 if s>0 else -1],y0+i*(b/2+.006)-.004,.008,'e9614a' if i<0 else '3f9aa6')
    g.tube((e,y0-b/2,h+.004),(e,y0+b/2,h+.004),.014,'8f979c',n=5)
    return e+s*.2,h


hoej=rampe(2.35,1,2.7,.45)
lav=rampe(-2.3,-1,3.3)
frieze(g,.1,.75,[(0,1.9,.95),(.27,.75,.62)],'Beton')     # a ramp in the middle and two ledges
g.block(-.2,-1.25,.09,1.5,.3,.18,'d9cbb4')
g.block(-.2,-1.25,.184,1.54,.33,.012,'8f979c')
for x in (.95,1.95):
    g.tube((x,-1.2,0),(x,-1.2,.2),.012,'8f979c',n=4)
g.tube((.8,-1.2,.2),(2.1,-1.2,.2),.014,'8f979c',n=5)


def skater(x,y,z,a,m,op=0.):
    p=Del(g,x,y,z,a)
    p.block(0,0,.052,.23,.062,.012,m)
    for i in (-.075,.075):
        p.tube((i,-.028,.022),(i,.028,.022),.02,'f4efe2',n=5)
    person(p,-.01,0,.058,0,'ruller',folk.uniform(.4,.46))


for x,y,z,a,m in ((-1.35,.55,0,.2,'e9b44c'),(1.35,-.35,0,2.9,'3f7f96'),(.1,.75,.27,.1,'c8402f'),(-1.7,-.75,0,-.4,'3e7d68'),(2.45,.9,.02,.3,'2b2d33')):
    skater(x,y,z,a,m)
for (x,z),y in ((hoej,0.),(hoej,.9),(lav,-.6)):
    person(g,x,y,z,pi if x>0 else 0,'staar')
for x in (-3.2,-2.95,-2.5):
    person(g,x+.6,-1.95,0,pi/2+folk.uniform(-.3,.3),'staar')
f.draw('Festplads • skaterbane',0,0,0)

# Playground on the sand to the right of the pool, clear of the pavement.
sx,sd=along(19.2,-15.6)
plet(sx,sd,3.3,2.35,.15,.8,.014,'Legesand','Ground cover • legeplads',.25)
optaget.append((sx,sd,3.2))
f=city_parts()
g=Del(f,sx,sd,eng(sx,sd)+.012,.12)
t=Del(g,-1.5,.35,0,.3)                                   # tower with a slide
for x in (-.27,.27):
    for y in (-.27,.27):
        t.vertical(x,y,0,.98,.032,'b5773f',n=5)
t.block(0,0,.5,.64,.64,.04,'e9b44c')
rings(t,[[(-.42,-.42,.95),(.42,-.42,.95),(.42,.42,.95),(-.42,.42,.95)],[(-.03,-.03,1.36),(.03,-.03,1.36),(.03,.03,1.36),(-.03,.03,1.36)]],'3f7f96')
for z in (.62,.74):
    t.block(0,.27,z,.56,.02,.025,'d9432f')
    t.block(-.27,0,z,.02,.56,.025,'d9432f')
for y,w,z in ((0,.26,0),(-.14,.03,.05),(.14,.03,.05)):
    t.add([(.3,y-w/2,.52+z),(.3,y+w/2,.52+z),(1.25,y+w/2,.09+z),(1.25,y-w/2,.09+z),(.3,y-w/2,.48),(.3,y+w/2,.48),(1.25,y+w/2,.05),(1.25,y-w/2,.05)],
          [(0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(2,3,7,6)],'f2c14e')
barn(t,0,0,.52,0)
barn(t,.75,0,.34,0,'sidder')
s=Del(g,1.1,1.,0,-.1)                                    # swings
for x in (-.95,.95):
    for y in (-.28,.28):
        s.tube((x,y,0),(x,0,.94),.03,'d9432f',n=5)
s.tube((-1.05,0,.94),(1.05,0,.94),.03,'d9432f',n=5)
for k,(x,y) in enumerate(((-.55,.1),(0,-.14),(.55,0))):
    for i in (-.08,.08):
        s.tube((x+i,0,.94),(x+i,y,.25),.008,iron,n=3)
    s.block(x,y,.245,.2,.09,.018,'2b2d33')
    if k<2:
        barn(s,x,y,.18,-pi/2,'stol')
c=Del(g,.35,-.95)                                        # climbing net
c.vertical(0,0,0,1.3,.03,'e9b44c',n=6)
rim_=[(.84*cos(k*tau/6),.84*sin(k*tau/6)) for k in range(6)]
for k,(x,y) in enumerate(rim_):
    c.tube((x,y,0),(0,0,1.24),.011,'2f6d9a',n=3)
    for h in (.28,.54,.8):
        i,j=rim_[(k+1)%6]
        e=1-h/1.24
        c.tube((x*e,y*e,h),(i*e,j*e,h),.009,'2f6d9a',n=3)
barn(c,.42,-.2,.32,2.6)
barn(c,-.35,.12,.42,-.3)
for x,y,a in ((2.1,-.5,2.),(2.45,-.75,.3),(-1.3,-1.1,1.)):
    barn(g,x,y,0,a,'sidder')
for x,y,a in ((-2.7,-1.3,1.2),(1.5,-1.75,1.7),(3.,.5,2.8)):
    baenk(g,x,y,0,a,2)
for x,y,a in ((-.8,-.4,.3),(1.9,.35,2.),(-1.7,-1.4,1.)):
    person(g,x,y,0,a)
f.draw('Festplads • legeplads',0,0,0)

# The pond with its jet, reeds and ducks.
group('30  •  Dammen')
def bredde(i,j):
    """The shore of the pond: the place where bred() is 1."""
    t=-i*tau/60
    r=(1+.1*sin(2*t+.6)+.07*sin(3*t-1.1))*(.015+.985*j/8)
    return xyz(dam[0]+4.2*r*cos(t),dam[1]+2.5*r*sin(t),.155)


grid_mesh('Dam • vand',60,8,bredde,stille)
optaget.append((*dam,4.1))
f=city_parts()


def ved_dammen(t,k=1.):
    r=(1+.1*sin(2*t+.6)+.07*sin(3*t-1.1))*k
    return dam[0]+4.2*r*cos(t),dam[1]+2.5*r*sin(t)


for k in range(64):                                      # boulders along the edge
    x,d=ved_dammen(k*tau/64+folk.uniform(-.03,.03),folk.uniform(1.,1.05))
    r=folk.uniform(.09,.2)
    lathe(f,x,d,[(.02,r*.8),(.15+.3*r,r),(.15+.9*r,r*.72),(.15+1.15*r,r*.3)],folk.choice(['c9beb0','b3a79a','a39a92','d6cbbb']),6,folk.uniform(0,3),stretch=.8)
jx,jd=dam[0]-.2,dam[1]+.2
lathe(f,jx,jd,[(.12,.16),(.22,.14),(.25,.05)],stone,9)
lathe(f,jx,jd,[(.22,.022),(1.1,.03),(1.75,.05),(1.95,.075),(2.05,.045),(2.12,.012)],'Springvand',9)
for k in range(15):                                      # falling water
    a=k*tau/15
    line=[(jx+.36*t*cos(a),jd+.36*t*sin(a),.2+1.75*(1-t**2.4)) for t in (.1,.35,.6,.82,1.)]
    for p,q in zip(line,line[1:]):
        f.tube(p,q,.013,'Springvand',.017,n=3)
lathe(f,jx,jd,[(.158,.52),(.17,.42),(.176,.1)],'Springvand',18)
for x,d,r in ((-2.5,-.2,.16),(-2.2,.2,.13),(-1.9,-.5,.15),(2.4,.7,.16),(2.75,.4,.13),(2.2,1.,.14),(-2.75,.35,.12)):  # water lilies
    f.vertical(dam[0]+x,dam[1]+d,.157,.166,r,'6f9a4a',n=9)
    lathe(f,dam[0]+x+.05,dam[1]+d,[(.166,.02),(.2,.05),(.205,.02)],'f6d9e2',6)


def and_(f,x,d,a,k=1.,m='7a6a58',hoved='2f6b4a'):
    g=Del(f,x,d,.155,a,.3*k)
    rings(g,[[(-.42,-.1,.02),(.1,-.2,.02),(.38,0,.02),(.1,.2,.02),(-.42,.1,.02)],[(-.55,-.07,.3),(.05,-.16,.3),(.3,0,.26),(.05,.16,.3),(-.55,.07,.3)]],m)
    g.tube((.26,0,.2),(.34,0,.46),.07,hoved,.08,n=6)
    g.tube((.34,0,.5),(.44,0,.5),.1,hoved,.07,n=6)
    g.tube((.46,0,.48),(.6,0,.46),.035,'e9a83a',.03,n=4)


for x,d,a,m,h in ((-1.7,-1.15,.4,'8f8578','2f6b4a'),(-1.35,-1.3,.5,'8a6f52','6d5540'),(1.5,-1.1,2.6,'8f8578','2f6b4a'),(1.85,-.8,2.8,'8a6f52','6d5540'),(2.05,-1.15,2.7,'8a6f52','6d5540'),(-.6,1.5,-.3,'8f8578','2f6b4a')):
    and_(f,dam[0]+x,dam[1]+d,a,1.15,m,h)
g=Del(f,*ved_dammen(-2.35,1.12),.0,.72)                  # a jetty for the children
g.block(.75,0,.33,1.9,.72,.045,'c3935a')
for x in (.2,.95,1.62):
    for y in (-.3,.3):
        g.vertical(x,y,-.05,.32,.035,'7a5636',n=5)
barn(g,1.6,-.15,.355,.2,'sidder')
barn(g,1.62,.16,.355,-.1,'sidder')
person(g,.8,.1,.355,.1)
for t,n in ((-1.35,2),(-.55,2),(1.9,1),(2.75,2)):        # benches that look over the water
    x,d=ved_dammen(t,1.23)
    baenk(f,x,d,eng(x,d),atan2(dam[1]-d,dam[0]-x),n)
f.draw('Dam • bredden',0,0,0)
lamp('Dammen',xyz(jx,jd-.7,.42),11.,.2,'dcefff')
for t0,n in ((.35,16),(3.35,20),(4.15,13),(5.9,10)):     # reeds in the shallows
    row=TreeSpan(*ved_dammen(t0+.15),.15,kroner)
    for k in range(n):
        x,d=ved_dammen(t0+ved.uniform(-.24,.24),ved.uniform(.9,1.03))
        p=xyz(x,d,.1)
        for i in range(5):
            a=ved.uniform(0,tau)
            tip=p+up*ved.uniform(.35,.72)+xyz(.16*cos(a),.16*sin(a),0)
            s=xyz(.02,0,0)
            kroner.face([p-s,p+s,p.lerp(tip,.6)+s,tip,p.lerp(tip,.6)-s],ved.choice((1,2,3,6)))
        if k%4==0:
            q=p+up*ved.uniform(.6,.75)
            kroner.face([q-xyz(.025,0,0),q+xyz(.025,0,0),q+xyz(.025,0,.16),q+xyz(-.025,0,.16)],9)
    row.finish()

# The forecourt and the boulevard take part in the festival.
group('31  •  Pladsen og Frederiks Allé')
f=city_parts()
fz=.011
for k,(x,d) in enumerate(((-8.05,-14.3),(-7.95,-16.5))):
    telt(f,x,d,.32,.8,1.42,['c8402f','3f7f96'][k])
for k,(x,d) in enumerate(((7.35,-8.6),(8.35,-10.),(7.5,-11.7),(8.55,-13.2),(6.95,-14.9))):
    cafebord(f,x,d,fz,(3,2,4,3,2)[k],folk.uniform(0,1.5))
    parasol(f,x,d,fz,.62,.9,'fff4dc',None if k%2 else 'f2c14e')
for x,d,a in ((-5.4,-9.6,.4),(-4.6,-14.6,1.2),(-5.3,-16.6,2.),(-.4,-20.1,1.),(.4,-15.2,-1.2),(1.5,-13.1,.6),(2.2,-19.8,2.4),(-3.9,-19.3,.8),(7.4,-17.2,1.6),(3.1,-21.2,1.4),(-6.1,-12.7,.3),(.9,-17.1,2.8)):
    for k in range(folk.choice([1,2,2,3])):
        person(f,x+.27*k,d+folk.uniform(-.14,.14),fz,a+folk.uniform(-.4,.4),'gaar' if k<2 else 'staar')
for x,d,a in ((-3.3,-9.8,.5),(.2,-21.3,2.3)):
    barn(f,x,d,fz,a,'gaar')
f.draw('Pladsen • gæster',0,0,0)


def bybus(u,s,l=3.25):
    """A yellow city bus."""
    x,d=along(u,.937*s)
    f=city_parts()
    g=Del(f,x,d,.0625,road_angle+(pi if s>0 else 0))
    side=[(-.5*l,-.3),(-.49*l,-.33),(.485*l,-.33),(.5*l,-.28),(.5*l,.28),(.485*l,.33),(-.49*l,.33),(-.5*l,.3)]
    for z0,z1,m in ((.1,.36,'f0b41f'),(.36,.68,'27323d'),(.68,.83,'f0b41f')):
        rings(g,[[(x,y,z) for x,y in side] for z in (z0,z1)],m)
    rings(g,[[(x*k,y*k,z) for x,y in side] for z,k in ((.83,.985),(.86,.95))],'f4efe2')
    for y in (-1,1):
        for k in range(8):
            g.block(-.5*l+.2+k*(l-.4)/7,y*.334,.52,.035,.012,.32,'f0b41f')
        for k in range(7):
            g.block(-.5*l+.2+(k+.5)*(l-.4)/7,y*.333,.52,.3,.008,.24,folk.choice(['honey','cool','honey','cool']))
        for k in (-.3,.32):
            g.tube((k*l,y*.25,.115),(k*l,y*.345,.115),.115,'2b2d33',n=11)
            g.tube((k*l,y*.345,.115),(k*l,y*.35,.115),.06,'b9bfc2',n=9)
        g.block(.502*l,y*.22,.2,.012,.09,.05,'opal')
    g.block(-.18*l,0,.9,.7,.4,.09,'e3ddd0')
    f.draw('Bybus',0,0,0)


bybus(14.2,1)
for u in (-14.6,-11.7,-8.8,17.4,20.3,23.2):              # flags on the near pavement
    dannebrog(*along(u,-4.55),.027)
f=city_parts()
for u,v,a,m,n in ((-19.2,-2.42,0,'3e7d68',2),(6.9,-2.42,0,'c8402f',2),(-7.4,2.42,pi,'e9b44c',1),(11.8,2.42,pi,'456981',2)):
    ladcykel(f,*along(u,v),.0675,road_angle+a,m,n)
f.draw('Frederiks Allé • ladcykler',0,0,0)

# The blocks at both sides of the park, with solar panels and skylights on the big roofs.
group('32  •  Frederiksbjerg')
for x,d,w,L,n,h,rot,kind,top in [
        (-23.2,-62.3,5.7,4.4,3,2.95,.24,1,None),(-29.9,-63.9,6.4,4.3,3,2.9,.25,0,'lys'),
        (-20.,-69.,5.6,4.2,3,2.7,.23,0,'sol'),(-26.7,-70.7,6.3,4.3,3,2.9,.24,0,'lys'),(-33.6,-72.6,6.2,4.3,4,3.6,.24,1,None),
        (22.6,-71.4,5.6,4.2,2,1.95,.2,0,'sol'),(28.9,-69.8,6.1,4.4,3,2.8,.22,1,None),
        (21.3,-78.4,5.4,4.2,3,2.75,.16,0,'lys'),(27.9,-77.2,6.1,4.3,3,2.9,.2,0,'sol'),
        (22.2,-87.,5.6,4.2,3,2.8,.12,0,'sol'),(28.9,-86.,6.,4.3,4,3.6,.14,1,None),(22.8,-95.6,5.6,4.2,3,2.75,.08,0,'lys')]:
    byhus(x,d,w,L,n,h,rot,kind,jord=eng(x,d),top=top)
    optaget.append((x,d,.5*w+.3))
    a=[local(x,d,rot,u,v) for u,v in ((-w/2-.5,-L/2-1.25),(w/2+.5,-L/2-1.25),(w/2+.5,-L/2-.05),(-w/2-.5,-L/2-.05))]
    def fortov(i,j):
        u,v=(p+(q-p)*i/6 for p,q in zip(a[0],a[1]))
        U,V=(p+(q-p)*i/6 for p,q in zip(a[3],a[2]))
        u,v=u+(U-u)*j/2,v+(V-v)*j/2
        return xyz(u,v,eng(u,v)+.022+.004*(round(3*x)%3))
    grid_mesh('Ground cover • fortov',6,2,fortov,'Fliser')

# The terrace of the concert hall, whose glass front opens to the park.
group('33  •  Musikhusets terrasse')
hj=[along(u,v) for u,v in ((-19.2,-23.7),(-13.7,-23.7),(-13.7,-5.6),(-19.2,-5.6))]
def terrasse(i,j):
    x,d=(hj[0][k]+(hj[1][k]-hj[0][k])*i/6+(hj[3][k]-hj[0][k])*j/16 for k in (0,1))
    return xyz(x,d,.027+.02)
grid_mesh('Ground cover • terrasse',6,16,terrasse,'Fliser')
f=city_parts()
for k,(u,v) in enumerate(((-17.4,-7.6),(-15.4,-8.9),(-17.6,-10.4),(-15.2,-12.),(-17.5,-13.4),(-15.5,-15.2),(-17.3,-16.6),(-15.3,-18.4),(-17.4,-19.8),(-15.4,-21.6))):
    x,d=along(u,v)
    cafebord(f,x,d,.047,folk.choice([2,3,3,4]),folk.uniform(0,1.5))
    if k%5!=3:
        parasol(f,x,d,.047,.72,1.,'fff8ea','f2dfbd' if k%2 else None)
for k in range(9):
    x,d=along(folk.uniform(-14.8,-13.9),-6.4-1.9*k)
    person(f,x,d,.047,road_angle+(pi/2 if k%2 else -pi/2)+folk.uniform(-.3,.3),'gaar')
snor=[along(u,v) for v in (-7.,-14.4,-21.8) for u in (-18.6,-14.3)]        # bulbs over the tables
for x,d in snor:
    f.vertical(x,d,.047,1.5,.022,'6b4a30',n=5)
for p,q in ((0,1),(1,2),(2,3),(3,4),(4,5)):
    kaede(f,(*snor[p],1.48),(*snor[q],1.48),16,.14)
f.draw('Musikhuset • terrasse',0,0,0)
for v in (-10.2,-18.):
    lamp('Terrasse',xyz(*along(-16.4,v),1.9),24.,.34,'ffc98c')
vestre=sti([along(-13.,-4.4),along(-12.9,-12.),along(-12.8,-20.),(-11.9,-53.),(-12.6,-58.6),(-12.4,-65.4),(-11.6,-71.),(-9.6,-76.4)],1.05,.028)

# Life between the paths: rugs in the grass, games, dogs and bicycles.
group('34  •  Eftermiddag i parken')
f=city_parts()
def is_vogn(x,d,a,m,s):
    """A cart for ice cream or sausages with its queue."""
    g=Del(f,x,d,eng(x,d)+.02,a)
    g.block(0,0,.27,.86,.46,.34,m)
    g.block(0,0,.455,.94,.54,.035,s)
    for x0 in (-.27,.27):
        g.tube((x0,-.27,.13),(x0,-.23,.13),.13,'2b2d33',n=10)
        g.tube((x0,.23,.13),(x0,.27,.13),.13,'2b2d33',n=10)
    parasol(g,0,.02,.47,.66,.66,m,s)
    person(g,-.1,.46,0,-pi/2,'peger',top='fff8ea')
    for k,(u,v) in enumerate(((.1,-.52),(-.2,-.78),(-.55,-.95),(-.95,-1.02))):
        (barn if k==1 else person)(g,u,v,0,1.3+.2*k)
    optaget.append((x,d,1.1))


is_vogn(3.5,-76.2,.12,'e58a9a','fff3da')
is_vogn(2.55,-56.3,-.05,'c8402f','fff3da')
for x,d,a,n,b in ((-7.7,-70.6,.2,4,1),(-9.3,-71.5,-.2,3,0),(-5.9,-71.5,.3,3,1),(-6.6,-69.4,.1,2,0),(-4.3,-70.2,-.3,3,0),(-8.4,-69.4,.1,2,1),(8.9,-74.5,-.2,4,1),(10.6,-75.3,.2,3,0),(7.2,-75.4,.1,3,1),(8.2,-73.4,.3,2,0),
                  (5.9,-78.6,.2,3,1),(9.4,-78.9,-.1,2,0),(5.4,-74.6,.3,2,1),(12.9,-73.6,.1,3,0),(8.2,-57.4,.2,3,1),(10.6,-56.2,-.2,2,0),(12.9,-57.9,.1,4,0),(9.9,-59.3,.2,2,1),(24.2,-54.2,-.3,3,1),(-15.4,-57.6,.2,3,1),(-15.2,-61.6,-.1,2,0),(-16.8,-63.9,.3,3,0),(17.4,-68.9,-.2,2,1),(16.9,-75.2,.2,3,0),(-3.6,-79.3,.1,3,1),(-5.9,-80.3,-.2,2,0),(3.7,-89.4,.3,2,1),(12.2,-95.6,-.3,3,1),(4.6,-93.2,.2,3,0),(17.6,-90.9,.1,2,1),(-1.9,-90.6,.1,2,0)):
    picnic(f,x,d,eng(x,d),a,n,b)
    optaget.append((x,d,.75))
fri=Random(26)
antal=0
for k in range(900):                                     # the grass behind the audience and beside the pool
    if antal==46:
        break
    u,v=(fri.uniform(-11.8,-2.),fri.uniform(-25.8,-15.4)) if k%7<5 else (fri.uniform(16.4,22.6),fri.uniform(-29.,-19.4))
    x,d=along(u,v)
    if ledig(x,d,.62):
        picnic(f,x,d,eng(x,d),fri.uniform(-.4,.4),fri.choice([2,2,3,3,4]),fri.choice([0,0,1,1,2]))
        optaget.append((x,d,.6))
        antal+=1
for x,d,a in ((-10.4,-79.,.3),(6.4,-72.4,-.4)):          # kubb, the lawn game with wooden blocks
    g=Del(f,x,d,eng(x,d),a)
    for k in range(5):
        for s in (-1,1):
            g.block(-.6+.3*k,.85*s,.055,.045,.045,.11,'d9a866')
    g.block(0,0,.085,.06,.06,.17,'c98a4a')
    for u,v,t in ((-.5,-1.15,1.5),(.1,-1.2,1.7),(.35,1.2,-1.6),(-.3,1.15,-1.4),(1.05,-.3,3.)):
        person(g,u,v,0,t,folk.choice(['staar','peger']))
    optaget.append((x,d,1.3))
for x,d,a,m in ((-3.1,-72.6,.6,'8a5a34'),(6.7,-79.9,2.4,'2f2a28'),(-8.6,-49.7,-.4,'d8c3a0'),(1.2,-88.9,1.8,'b98a52')):
    hund(f,x,d,eng(x,d),a,m,.2)
for line,n,side in ((hovedsti,46,.5),(veststi,12,.2),(oststi,9,.35),(damsti,14,.18),(vestre,13,.2)):   # walkers keep to the right
    for k in range(n):
        i=min(len(line)-2,int((k+folk.random())*(len(line)-1)/n))
        (x,d),(X,D)=line[i],line[i+1]
        a=atan2(D-d,X-x)+(pi if k%2 else 0)
        for j in range(folk.choice([1,2,2,3])):
            u,v=local(x,d,a,.08*j,-side-.21*j+.1)
            (barn if j==2 else person)(f,u,v,eng(u,v)+.03,a+folk.uniform(-.15,.15),'gaar')
for k in range(26):                                      # and on the walk between the planters
    u,v=folk.uniform(-1.,1.),folk.uniform(-27.,-4.6)
    x,d=along(u,v)
    a=road_angle+(pi/2 if u>0 else -pi/2)
    person(f,x,d,.13,a+folk.uniform(-.25,.25),'gaar')
    if k%3==0:
        (barn if k%2 else person)(f,x+.24,d+.03,.13,a,'gaar')
for k in range(9):                                       # legs over the water of the pool
    x,d=along(7.55,-9.9-1.75*k+.3*sin(5*k))
    if k%4!=3:
        person(f,x,d,.2,road_angle+folk.uniform(-.3,.3),'kant')
for i,s,m,b in ((14,1,'c8402f',2),(30,-1,'3e7d68',1),(44,1,'2f5f86',2),(52,1,'e9b44c',2)):                       # cargo bikes on the main path
    (x,d),(X,D)=hovedsti[i],hovedsti[i+1]
    a=atan2(D-d,X-x)+(pi if s>0 else 0)
    ladcykel(f,*local(x,d,a,0,-.42),eng(x,d)+.034,a,m,b)
for x,d,a,m in ((5.9,-60.9,.5,'9c1323'),(6.4,-60.6,.55,'2b2d33'),(6.9,-60.3,.5,'3f7f96'),(-.9,-68.4,2.7,'e9b44c'),(-.4,-68.1,2.65,'c8402f')):
    ladcykel(f,x,d,eng(x,d),a,m,0,False)
for k in range(11):                                      # bicycles in a loose row at the festival square
    x,d=-9.6+.36*k,-67.6+.05*sin(3*k)
    cykel(f,x,d,eng(x,d),1.35+.1*sin(2*k),KULOER[k%9],False)
for line,i,s,m in ((hovedsti,22,-1,'456981'),(hovedsti,37,1,'9c1323'),(damsti,20,1,'3e7d68'),(veststi,24,-1,'c8402f'),(vestre,22,1,'2b2d33')):
    (x,d),(X,D)=line[i],line[i+1]
    a=atan2(D-d,X-x)+(pi if s>0 else 0)
    cykel(f,*local(x,d,a,0,-.3),eng(x,d)+.03,a,m)
for line,i,s,n in ((hovedsti,26,1,2),(hovedsti,34,-1,2),(hovedsti,48,1,1),(hovedsti,57,-1,2),(veststi,14,1,2),(vestre,30,-1,1)):
    a=retning(line,i)
    x,d=local(*line[i],a,0,s*(1.45 if line is hovedsti else .95))
    baenk(f,x,d,eng(x,d),a-s*pi/2,n)
f.draw('Festplads • gæster',0,0,0)
# In the lane: neighbours, visitors, a painter at an easel and a bicycle at the wall.
f=city_parts()
for s,v,a,p in ((15.2,.4,0,'gaar'),(15.3,.16,0,'gaar'),(18.4,-.45,pi,'gaar'),(21.8,.3,.2,'staar'),(22.1,.02,3.3,'staar'),(25.2,-.5,-1.4,'peger'),(27.,.5,0,'gaar'),(27.2,.26,0,'gaar'),(30.6,-.3,pi,'gaar'),(34.,.35,0,'gaar')):
    x,d,t=ved_stien(s,v)
    person(f,x,d,eng(x,d)+.034,t+a,p)
x,d,t=ved_stien(20.,.62)
barn(f,x,d,eng(x,d)+.034,t+.4,'gaar')
x,d,t=ved_stien(24.1,.8)
g=Del(f,x,d,eng(x,d)+.034,t-pi/2)                        # the painter
for u,v in ((.3,-.14),(.3,.14),(.5,0)):
    g.tube((u,v,0),(.38,0,.52),.011,oak,n=3)
g.add([(.29,-.17,.24),(.29,.17,.24),(.35,.17,.5),(.35,-.17,.5)],[(0,3,2,1),(0,1,2,3)],'fff8ea')
person(g,0,0,0,0,'peger',top='f4ead6')
x,d,t=ved_stien(17.6,-1.12)
cykel(f,x,d,eng(x,d)+.03,t+.05,'3f7f96',False)
x,d,t=ved_stien(29.,-1.1)
baenk(f,x,d,eng(x,d)+.03,t+pi/2,2)
# Garden life on the near side: a flagpole, a coffee table, washing on a line.
cafebord(f,-18.4,-90.,eng(-18.4,-90.),3)
parasol(f,-18.4,-90.,eng(-18.4,-90.),.6,.86,'c8402f','fff4dc')
p,q=(-12.1,-90.2),(-10.3,-91.4)
for x,d in (p,q):
    f.vertical(x,d,eng(x,d),eng(x,d)+.62,.022,'8a6a4a',n=5)
f.tube((*p,.93),(*q,.93),.006,iron,n=3)
for k,m in enumerate(('fff8ea','3f7f96','fff8ea','e9b44c','c8402f')):
    x,d=p[0]+(q[0]-p[0])*(k+.9)/6,p[1]+(q[1]-p[1])*(k+.9)/6
    f.block(x,d,.8,.24,.03,.25,m)
g=Del(f,-19.6,-92.6,eng(-19.6,-92.6),.36)              # a greenhouse between the vegetable beds
g.block(0,0,.05,1.5,.95,.1,'b4532f')
g.block(0,0,.35,1.42,.87,.5,'honey')
rings(g,[[(x*k,y*k2,z) for x,y in ((-.75,-.475),(.75,-.475),(.75,.475),(-.75,.475))] for z,k,k2 in ((.6,1.,1.),(.92,1.,.04))],'cool')
for k in range(6):
    for y in (-1,1):
        g.block(-.72+.288*k,.44*y,.35,.03,.03,.52,'fffaf0')
        g.tube((-.72+.288*k,.485*y,.61),(-.72+.288*k,0,.935),.014,'fffaf0',n=4)
for x in (-1,1):
    for y in (-.2,.2):
        g.block(.72*x,y,.38,.03,.03,.58,'fffaf0')
person(f,-17.2,-94.3,eng(-17.2,-94.3),2.4,'peger')
person(f,-11.9,-95.2,eng(-11.9,-95.2),1.2,'peger')
for s0,s1 in ((18.4,22.2),(29.,33.2)):                   # white fences along the lane
    n=round((s1-s0)/.42)
    for k in range(n+1):
        p=ved_stien(s0+(s1-s0)*k/n,1.34)[:2]
        f.vertical(*p,eng(*p)-.03,eng(*p)+.36,.022,'fffaf0',n=4)
        if k:
            for h in (.15,.29):
                f.tube((*q,eng(*q)+h),(*p,eng(*p)+h),.016,'fffaf0',n=4)
        q=p
f.draw('Møllestien • beboere',0,0,0)
# A pétanque court near the pond.
def grusbane(i,j):
    x,d=local(8.7,-94.4,-.06,-2.6+5.2*i/8,-.8+1.6*j/3)
    return xyz(x,d,eng(x,d)+.026)
grid_mesh('Ground cover • petanque',8,3,grusbane,'Legesand')
f=city_parts()
g=Del(f,8.7,-94.4,eng(8.7,-94.4),-.06)
for x,y,w,d in ((0,-.83,5.32,.07),(0,.83,5.32,.07),(-2.63,0,.07,1.6),(2.63,0,.07,1.6)):
    g.block(x,y,.05,w,d,.1,'8a6a4a')
for x,y in ((1.2,.1),(1.42,-.2),(.95,.25),(1.5,.3),(1.1,-.35)):
    lathe(g,x,y,[(.028,.015),(.052,.034),(.076,.015)],'b9bfc4',6)
for x,y,a,p in ((-1.9,.05,0,'peger'),(-2.3,.5,-.2,'staar'),(-2.2,-.45,.2,'staar'),(1.9,-.55,2.7,'staar'),(2.2,.2,3.2,'peger'),(.6,1.2,-1.4,'staar'),(.3,1.25,-1.5,'staar')):
    person(g,x,y,.02,a,p)
baenk(g,-.4,1.35,0,-pi/2,2)
f.draw('Festplads • petanque',0,0,0)
optaget.append((8.7,-94.4,2.6))
dannebrog(-11.6,-88.3,eng(-11.6,-88.3),2.5,.7)

# Trees in small groups at the edges, all of light green, and one copper beech.
group('35  •  Linde, birke og blodbøg')
for x,d,h,tint,w in ((-12.1,-3.9,3.3,LIND,1.),(-11.1,-7.2,2.7,LIND,1.),(-14.6,-1.6,3.7,AEBLE,1.),(10.9,-4.6,3.4,LIND,1.),
                     (-13.9,3.4,3.1,LIND,1.),(-14.6,9.2,3.3,AEBLE,1.),(-20.2,13.4,3.5,LIND,1.),(20.6,14.2,3.6,LIND,1.),
                     (-17.6,-59.7,3.7,AEBLE,1.),(-15.4,-74.,3.6,LIND,1.),(17.9,-81.6,4.,LIND,1.05),(17.4,-87.2,4.2,AEBLE,1.05),(16.8,-95.4,4.4,LIND,1.05),
                     (26.4,-55.4,4.1,LIND,1.05),(25.2,-59.4,3.5,AEBLE,1.),(26.,-45.4,3.6,LIND,1.),(-22.6,-76.6,3.4,AEBLE,1.),(-11.1,-94.,1.9,AEBLE,1.15),(-22.4,-91.4,2.4,AEBLE,1.1)):
    trae(x,d,h,tint,w)
trae(13.7,-79.9,5.4,BOEG,1.12,84,12,low=.24)
for x,d,h in ((9.7,-6.4,3.1),(-16.3,-4.9,3.3),(-12.3,6.4,3.),(-17.1,14.2,3.7),(-18.9,-57.4,3.3),(-11.7,-79.,3.6),(-12.9,-78.,3.),(13.3,-92.9,3.7),(14.5,-91.6,3.1),(17.3,-33.,3.5),(18.6,-31.9,3.),(-.9,-94.6,3.2)):
    birk(x,d,h)
for u in (-25.2,-21.4,-16.8,10.8,14.6,19.6,23.4,28.):     # young limes along the boulevard, in uneven steps
    x,d=along(u,3.62)
    trae(x,d,ved.uniform(2.3,2.9),LIND,.95,40,10,z=.03)
for u in (-26.4,-22.2,26.,29.8):
    x,d=along(u,-3.62)
    trae(x,d,ved.uniform(2.4,2.9),LIND,.95,40,10,z=.03)
for u,v in ((-14.1,-9.6),(-14.2,-16.9),(-14.,-22.6)):
    birk(*along(u,v),ved.uniform(2.7,3.2))
for x,d,r,b in ((-14.6,-66.6,.6,18),(23.6,-61.,.7,None),(17.6,-72.6,.6,18),(24.3,-46.9,.6,17),(13.8,-82.6,.7,None),(3.,-83.9,.45,17),(11.9,-89.3,.6,18),(15.9,-88.9,.7,14)):
    busk(x,d,r,bloom=b)
haek([ved_stien(s,-3.7)[:2] for s in range(12,40,3)],bloom=18)      # behind the gardens of the lane
for s0,s1,b in ((9.,13.,16),(14.2,17.4,18),(23.4,28.,None),(34.4,39.,16)):
    haek([ved_stien(s0+(s1-s0)*k/3,1.36)[:2] for k in range(4)],.32,.24,bloom=b)
haek([(-14.9,-93.4),(-15.4,-96.),(-15.2,-99.)],.36,.28)
def koekkenhave(i,j):
    x,d=local(-18.6,-95.9,.12,-2.6+5.2*i/8,-1.35+2.7*j/4)
    return xyz(x,d,eng(x,d)+.02)
surface('Muldjord','8a6a4c',.93,texture=('5f4632',(3.1,9.,2.),.04))
grid_mesh('Ground cover • bede',8,4,koekkenhave,'Muldjord')
for j in range(5):                                       # rows of vegetables and a row of sunflowers behind them
    row=TreeSpan(-18.6,-95.9,eng(-18.6,-95.9),kroner)
    for k in range(17):
        x,d=local(-18.6,-95.9,.12,-2.4+.3*k,-1.1+.55*j)
        p=xyz(x,d,eng(x,d))
        if j<4:
            for i in range(7):
                a=2.4*i+k
                out,s=xyz(cos(a),sin(a),.5+.3*j)*(.11 if j!=2 else .15),xyz(-sin(a),cos(a),0)*.05
                kroner.face([p,p+out*.6-s,p+out,p+out*.6+s],((4,3),(1,2),(13,2),(21,10))[j][i%2])
        else:
            h=ved.uniform(.72,.98)
            kroner.face([p-xyz(.012,0,0),p+xyz(.012,0,0),p+up*h],1)
            for i in range(6):
                a=2.4*i+k
                q=p+up*h*(.2+.11*i)
                out,s=xyz(cos(a),sin(a),.1)*.15,xyz(-sin(a),cos(a),0)*.06
                kroner.face([q,q+out*.55-s,q+out,q+out*.55+s],ved.choice((1,2,13)))
            c=p+up*h+xyz(0,-.02,0)
            kroner.face([c+xyz(.098*cos(i*tau/9),-.03*sin(i*tau/9),.09*sin(i*tau/9)) for i in range(9)],19)
            kroner.face([c+xyz(.045*cos(i*tau/7),-.012-.014*sin(i*tau/7),.042*sin(i*tau/7)) for i in range(7)],9)
    row.finish()
for x,d,a0,b0,turn,blooms in ((4.9,-70.,.9,.5,.4,(14,15,19)),(-1.9,-83.2,.9,2.,.1,(17,18,16)),(2.2,-94.8,.8,1.9,-.3,(14,19,15)),(9.6,-81.9,1.6,.45,0,(18,17,16)),(5.6,-89.4,1.9,.5,-.1,(17,19,16)),(10.3,-90.,1.6,.5,.2,(14,15,16)),
                              (-14.4,-90.4,.7,.45,.2,(14,18,19)),(-11.3,-90.9,.8,.4,-.6,(18,16,17)),(-6.4,-80.6,1.4,.5,-.3,(15,19,14)),(-20.9,-90.3,.9,.4,.2,(14,15,19)),(9.6,-60.9,1.8,.4,-.05,(18,17,16)),(20.6,-42.9,1.7,.7,.2,(17,16,18)),(13.2,-86.9,.6,1.6,.1,(18,16,20))):
    bed(x,d,a0,b0,turn,int(3*x)%7,blooms)
for v,blooms in ((-11.6,(14,16,18)),(-19.88,(18,16,14))):  # roses between the clipped box beside the pool
    for s in (-1,1):
        bed(*along(3.906+.33*s,v),.26,2.3,road_angle,2+s,blooms,60,None,.17)
for line,lo,hi in ((hovedsti,38,62),):                   # borders in flower lead from the lower edge towards the museum
    for side in (-1,1):
        for i in range(lo,hi):
            a=retning(line,i)
            x,d=line[i]
            if any(hypot(x-line[j][0],d-line[j][1])<1.3 for j in (26,34,48,57)) and i in (48,57):
                continue
            row=TreeSpan(x,d,eng(x,d),kroner)
            for k in range(15):
                u,v=local(x,d,a,ved.uniform(0,.85),side*ved.uniform(1.18,1.62))
                blomst(xyz(u,v,eng(u,v)),ved.uniform(.14,.26),(14,16,18,17,15,19,20)[(i//3+(side>0))%7] if ved.random()<.8 else 16)
            row.finish()
grene.draw('Crown clusters • grene',0,0,0)
kroner.flush('Crown clusters • festplads')['breeze']=.36
for i,s,p in ((3,1,0),(11,-1,12.),(20,1,0),(29,-1,12.),(39,1,12.),(47,-1,0),(56,1,14.)):
    x,d=local(*hovedsti[i],retning(hovedsti,i),0,1.72*s if i>36 else 1.3*s)
    parklygte(x,d,eng(x,d),1.5,p)
for line,i,s in ((veststi,12,1),(veststi,21,-1),(vestre,26,-1),(oststi,24,-1),(damsti,12,1),(damsti,30,-1)):
    x,d=local(*line[i],retning(line,i),0,.85*s)
    parklygte(x,d,eng(x,d),1.45)
for s,p in ((19.6,11.),(28.4,11.)):                      # lanterns in the lane
    x,d,_=ved_stien(s,1.12)
    city_lamp(x,d,eng(x,d),1.35,power=p)

# Size each tree well against the finished street blocks, including
# the rotated gardens on the near side of the boulevard.
group('36  •  Lindetræer')
trunks = Plots()
for x,d,z,h,spread,well in planting:
    size=max(.332,.11*h)
    if plots.fits(x,d,size,size) and trunks.reserve(x,d,size,size):
        city_tree(x,d,z,h,spread,well=well,twigs=False,blocks=plots)
