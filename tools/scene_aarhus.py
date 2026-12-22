"""Aarhus • ARoS, Musikhusparken, the old town and the harbour.

Step back across the lawns to see the rainbow above the museum, with
the spires of the old town, the library quay, the cranes of the harbour
and the headland beyond. Architecture in local camera-space metres.
"""
from math import cos,sin,pi,tau,radians,atan2,hypot,sqrt
from random import Random
from colorsys import hsv_to_rgb

from city_districts import District,ridge
from city_kit import city_bond, city_paving
from city_plots import Plots,fit_plot
from civic import arch,archivolt,lathe,frieze,rings,strollers,saloon,tyre_offset
from hillside import aim_camera,color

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


def close_street(v,u=0.):
    return local(-4.116,-68.417,.343,u,v)


def plant(x,d,z,h,spread,*,well=False):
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
        b.block(x,s*1.238,h*.5+.159,.167,.124,h+.31,stone)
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
grass,hedge,gravel,street,cycle,curb='Park','Hæk','Havegrus','Gade','Sti','Rabat'
tiles2=roofing(['96513b','c74f1d','c24019','bd4019','935041','442e26','454750','a83d21'],.092)
mortar=['f4ca94','e1dbbc','fbddab','e29236','efe2bd','dc9a78','e6dccd','c76c34',
        'a94421','76331b','ad5036','e3ae5b','c56038']


def byhus(x,y,w,L,n,h,rot,roof_kind=0,tile=None):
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
        for j in [-1,1]:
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
    b.draw('Byhus',x,y,0,rot)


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
b.block(0,-35.894,-.056,111.71,62.511,.166,grass)
b.block(-1.991,-15.814,.034,27.91,20.661,.163,gravel)
b.block(-1.991,-15.814,.063,24.31,17.061,.129,grass)
b.block(0,-15.813,.093,2.541,25.227,.083,gravel)
rings(b,[[(x,d,z+bias) for x,d,z in [(-1.27,-3.202,.1345),(1.27,-3.202,.1345),
                                       (1.27,-2.829,.0675),(-1.27,-2.829,.0675)]]
         for bias in (-.091,0)],gravel)
for u in [0,1]:
    for v in [0,1]:
        x=3.906 if u else -6.293
        d=-11.602 if v else -19.879
        w=3.884 if u else 8.356
        b.block(x,d,.116,w,7.197,.086,hedge)
        b.block(x,d,.149,w-.626,6.411,.047,grass)
        b.block(x,d,.171,w-1.793,5.513,.038,hedge)
        b.block(x,d,.192,w-2.425,4.793,.029,grass)
b.block(-2.7,-15.791,.143,18.516,1.06,.087,gravel)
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
for i in range(50):
    x=pick([-1,1])*real(13.773,21.071)
    if x>0:
        x=max(16.374,x)
    y=real(-27.32,-5.474)
    plant(*along(x,y),.042,real(2.384,5.633),real(1.133,1.74))
for x,d in [(-7.321,-12.762),(-6.977,-11.238),(-5.981,-10.133),(-5.687,-19.317),
            (-7.821,-20.173),(3.948,-10.683),(3.712,-19.143),(3.949,-21.616)]:
    plant(*along(x,d),.102,real(1.489,2.681),1.416)
strollers('Parken',1928,[(*along(u,v),z,n) for u,v,n,z in
          [(.441,-7.173,3,.1345),(.361,-18.67,2,.1345),(-2.674,-15.661,1,.1865),
           (7.997,-10.211,2,.1925),(13.77,-16.347,3,.391),(9.922,-24.142,1,.391),
           (-11.117,-22.448,2,.1275),(-8.674,-6.318,2,.1155),(.88,-25.621,3,.1345)]],coats,.462)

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

# The street nearest the viewer cuts obliquely back into the housing.
group('24  •  Frederiksbjerg')
near=District('Frederiksbjerg',1933,.013,spaced_dormers=True)
plots.reserve(*close_street(-15.112),7.913,57.988,.343,fixed=True)
for j in range(8):
    y=-57.798-j*6.88
    x=-43.616
    while x<37.13:
        w=real(4.684,7.871)
        d=y+.271*x+.701*sin(j)
        u=x+.5*w
        x+=w+real(.139,.611)
        street_x=-.356*(d+68.417)-4.116
        if abs(u-street_x)<w*.5+3.946:
            continue
        if u>9 and j==0:
            continue
        L=real(3.361,5.446)
        rot=.246+real(-.101,.127)
        n=pick([3,3,4,4,5])
        h=real(.863,.989)*n
        # Set the street corner back from the kerb, then trim the
        # frontage where the rotated eaves approach the next house.
        if abs(u-street_x)<w*.5+5.046:
            u+=.398 if u>street_x else -.398
            w-=.796
        while w>=3.797 and not plots.fits(u,d,w+.325,L+.253,rot):
            w-=.187
        if w<3.797:
            continue
        if (j==0 or j==1) and abs(u)<20.:
            byhus(u,d,w,L,n,h,rot,0 if rand()<.61 else 1)
        else:
            plots.reserve(u,d,w+.173,L+.165,rot)
            near.house(u,d,.016,w,L,h,n,pick(mortar),pick(tiles2),rot,style=pick(['hip','gable']),
                       rise=real(.921,1.873),bays=5,dormers=j<5 and (j+round(u))%4!=3,
                       roof_detail=j<6,skylights=j<6,chimneys=2)
        plant(*local(u,d,rot,-w*.366,-L*.5-.524),.019,real(3.113,5.833),1.324)

b=city_parts()
b.block(0,-1.771,.081,7.716,57.988,.098,stone)
b.block(0,-2.318,.112,4.915,56.894,.076,street)
b.block(0,26.649,.153,5.125,.104,.09,curb)
for j in range(-3,4):
    b.vertical(.731*j,26.985,.126,.408,.041,iron,n=8)
    b.vertical(.731*j,26.985,.323,.361,.043,white,n=8)
for j in range(34):
    b.block(0,-29.+1.601*j,.147,.089,.846,.022,white)
b.draw('Ground cover • nærgade',*close_street(-13.341),0,.343)
for s in [-1,1]:
    for j in range(15):
        v=11.542-j*3.791
        city_tree(*close_street(v,s*3.14),.128,real(3.156,5.487),real(1.121,1.676),twigs=False)
        if j%2==0:
            city_lamp(*close_street(v-1.21,s*2.697),.13,1.886,'modern',power=1.616)
        if rand()<.37:
            length=real(1.189,1.356)
            saloon('Allé',*close_street(v,s*1.288),.15-tyre_offset(length),length,
                   .343+s*pi/2,pick(['b34424','ece4da','3b4471','c27c3a','3f5127']))


# Size each tree well against the finished street blocks, including
# the rotated gardens on the near side of the boulevard.
group('25  •  Lindetræer')
trunks = Plots()
for x,d,z,h,spread,well in planting:
    size=max(.332,.11*h)
    if plots.fits(x,d,size,size) and trunks.reserve(x,d,size,size):
        city_tree(x,d,z,h,spread,well=well,twigs=False,blocks=plots)
