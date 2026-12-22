"""Bilbao • Guggenheim, La Salve and the Ría.

The water facade is built from three families of surfaces. Lofted shells
in titanium wrap a glazed atrium. The quieter galleries on the city side
are rectilinear limestone. Local u points west, v points into Abando.
"""
from math import cos, sin, pi, radians, sqrt, hypot, atan2, exp, tau
from random import Random

from city_districts import District, ridge
from city_kit import city_bond, city_material, city_paving, roof_trim
from city_plots import Plots, fit_plot
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tyre_offset
from hillside import aim_camera, color

distance, pitch, focus=238.515,9.511,3.881
aim_camera(xyz(0,-distance*cos(radians(pitch)),focus+distance*sin(radians(pitch))),
           pitch,344.96)
sc['orbit_target']=tuple(xyz(0,0,focus))
g=Random(1997)
rnd,pick,roll=g.uniform,g.choice,g.random
angle=-.453
centre=(.961,2.112)


def plane(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def site(u,v):
    return plane(*centre,angle,u,v)


def place(b,name,u=0,v=0,z=0,theta=0):
    return b.draw(name,*site(u,v),z,angle+theta)


group('11  •  Harria, beira eta titanioa')
for m,hi,lo,r,k,e in [
    ('Kareharria','f3dec0','bba486',.861,.017,.019),
    ('Harri leuna','e4c39f','a58669',.877,.033,.004),
    ('Hormigoia','bfa694','937d71',.898,.006,.001),
    ('Itzala','59423b','302632',.875,.013,.0),
    ('Zilarra','ebeadd','a39890',.346,.578,.018),
    ('Estalkia','b4bec9','666f80',.411,.548,.031),
    ('Urdina','496681','17283b',.184,.489,.007),
    ('Isla','80b1c7','3c6584',.219,.481,.024),
    ('Ibaia','487d8a','223747',.261,.34,.006),
    ('Egitura','343037','0e161b',.395,.384,.002),
    ('Zerua','c0cfcb','94a3aa',.306,.421,.04),
    ('Argia','fed481','c76019',.251,.282,1.428),
    ('Leihoa','f5aa55','954826',.345,.322,.418),
    ('Arratsa','945f44','654637',.311,.449,.168),
    ('Zuria','fffcf0','e7dac4',.688,.082,.048),
    ('Berdea','398768','0e3e3c',.368,.378,.032),
    ('Beruna','9bd4bb','467766',.428,.364,.041),
    ('Gorria','ff331d','be0012',.363,.251,.046),
    ('Karmesina','bf1524','78000b',.404,.243,.035),
    ('Tximista','fff1bd','ffc584',.211,.325,2.851),
    ('Galtzada','7d7678','4a4048',.841,.044,.003),
    ('Pasealekua','e7cdb2','9d8277',.858,.008,.002),
    ('Okrea','efad73','c9764d',.873,.037,.024),
    ('Krema','fff3cb','daac86',.909,.021,.02),
    ('Kanela','b9674b','70392a',.903,.017,.012),
    ('Bizkotxoa','df8767','b25139',.854,.038,.018),
    ('Giltza','5f514e','413137',.538,.107,.008),
    ('Teilak','d9724b','922917',.637,.083,.005),
    ('Teilatu','aa4934','702a1c',.71,.038,.002)]:
    surface(m,hi,r,k,(lo,(4.19,5.66,5.1),.012),e)
stone,buff,slate,dark='Kareharria','Harri leuna','Hormigoia','Itzala'
flashing,matt,glass,blue,teal,rail,aluminium='Zilarra','Estalkia','Urdina','Isla','Ibaia','Egitura','Zerua'
gold,warm,dim,white='Argia','Leihoa','Arratsa','Zuria'
girder,truss,red,carmine,bulb='Berdea','Beruna','Gorria','Karmesina','Tximista'
road,paving,ochre,ivory,brick,rust,lead,tile,roof='Galtzada','Pasealekua','Okrea','Krema','Kanela','Bizkotxoa','Giltza','Teilak','Teilatu'
surface('Belarra','abb462',.869,texture=('5a7437',(.827,.372,.767),.061))
for cover in (tile,roof):
    city_bond(city_material(cover),course=.087)


def sheet(name,hi,lo,tilt,rough,metal):
    # Project the lapped sheets in the same coordinate system before and
    # after baking. One set of seams crosses many separate mesh faces.
    mat=surface(name,hi,rough,metal,None,.034)
    mat['bake_density']=1.54
    tree=mat.node_tree
    node,link=tree.nodes.new,tree.links.new
    pos=node('ShaderNodeNewGeometry').outputs['Position']
    xy=node('ShaderNodeCombineXYZ')
    for j,direction in enumerate([xyz(cos(angle),sin(angle),tilt),xyz(0,0,1)]):
        comp=node('ShaderNodeVectorMath')
        comp.operation='DOT_PRODUCT'
        link(pos,comp.inputs[0])
        comp.inputs[1].default_value=direction
        link(comp.outputs['Value'],xy.inputs[j])
    tile=node('ShaderNodeTexBrick')
    link(xy.outputs[0],tile.inputs['Vector'])
    tile.offset=.239
    tile.offset_frequency=2
    for key,value in [('Scale',1),('Brick Width',.347),('Row Height',.223),
                      ('Mortar Size',.007),('Mortar Smooth',.647),('Bias',.013)]:
        tile.inputs[key].default_value=value
    for key,tint in [('Color1',hi),('Color2',lo),('Mortar','697480')]:
        tile.inputs[key].default_value=color(tint)
    bs=tree.nodes['Principled BSDF']
    link(tile.outputs['Color'],bs.inputs['Base Color'])
    bump=node('ShaderNodeBump')
    bump.invert=True
    bump.inputs['Strength'].default_value=.174
    bump.inputs['Distance'].default_value=.009
    link(tile.outputs['Fac'],bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])
    return name


silver=sheet('Titanioa','fdf7ed','d9d6d3',.261,.354,.598)
pearl=sheet('Nakarea','f8fff9','d1d2d0',-.219,.333,.626)
bronze=sheet('Eguzkia','ffedd3','ded6c7',-.178,.337,.613)
pewter=sheet('Grisa','cad5df','acbac3',.314,.384,.571)
group('12  •  Atrioa eta galeriak')


def at(t,controls):
    # Cubic Bézier section through four points.
    s=1-t
    return tuple(sum(w*p for w,p in zip((s*s*s,3*s*s*t,3*s*t*t,t*t*t),c))
                 for c in zip(*controls))


def shell(label,keys,finish,depth,*,nx=14,nz=9,fold=0.,eave=flashing):
    # Four horizontal sections are the guides of a bicubic patch.
    # Back returns and a real inner roof leave a silhouette at every tilt.
    p=city_parts()
    points=[]
    for j in range(nz+1):
        row=[]
        for i in range(nx+1):
            z=j/nz
            x=i/nx
            row.append(at(z,[at(x,k) for k in keys]))
        points.append(row)
    def back(pt,i,j):
        u,v,h=pt
        t=i/nx
        z=j/nz
        return (u+fold*(t-.5)*z,v+depth*(.857+.143*sin(t*pi)),h-z*.177)
    for r in [0,1]:
        vs=[]
        fs=[]
        for j,row in enumerate(points):
            for i,pt in enumerate(row):
                if i and j:
                    a=len(vs)
                    f=(a-nx-2,a-nx-1,a,a-1)
                    fs.append(f if not r else f[::-1])
                vs.append(back(pt,i,j) if r else pt)
        p.add(vs,fs,finish if not r else matt)
    for j in range(nz):
        for i in [0,nx]:
            a,b=points[j][i],points[j+1][i]
            vs=[a,b,back(b,i,j+1),back(a,i,j)]
            p.add(vs,[(0,1,2,3) if not i else (0,3,2,1)],pewter)
    for i in range(nx):
        for j in [0,nz]:
            a,b=points[j][i],points[j][i+1]
            vs=[a,b,back(b,i+1,j),back(a,i,j)]
            p.add(vs,[(0,1,2,3) if j else (0,3,2,1)],matt)
            if j:
                p.tube(a,b,.033,eave,n=5)
    # Each skin shares the full Bézier grid. Keep the returns, bottom
    # and folded lip sharp without faceting the reflected sky.
    ob=place(p,label)
    faces=ob.data.polygons
    faces.foreach_set('use_smooth',[i<2*nx*nz for i in range(len(faces))])
    return ob


# Sail over the central atrium, deep slit and sharp-edged inner leaf.
shell('Lore • argizuloa',[
    [(-.638,1.132,4.814),(1.467,.715,4.48),(3.12,.495,4.685),(4.057,.903,4.388)],
    [(-1.35,.818,6.551),(.136,.28,5.84),(2.512,1.212,5.73),(4.182,1.525,6.58)],
    [(-1.88,1.031,8.687),(.725,-.219,8.672),(1.472,.711,7.881),(3.854,.867,8.947)],
    [(-1.875,1.412,11.532),(.197,-.361,10.052),(1.623,.125,10.153),(4.216,1.046,11.773)]],
    silver,1.743,fold=-1.131)
shell('Lore • ekialdea',[
    [(-4.764,1.874,2.019),(-3.32,.553,2.246),(-1.46,-.137,2.577),(.314,-.472,3.176)],
    [(-4.245,1.267,5.716),(-2.421,.465,4.76),(-1.358,-.635,4.834),(.529,-.767,5.416)],
    [(-3.124,.538,7.119),(-2.117,-1.589,7.214),(-1.255,-1.017,7.73),(.813,-1.516,7.455)],
    [(-3.794,.463,8.822),(-2.829,-.889,9.17),(-1.327,-1.778,8.251),(.43,-1.37,8.012)]],
    bronze,2.784)
shell('Lore • mendebaldea',[
    [(2.285,-.221,2.417),(3.313,-.551,2.274),(5.607,1.618,1.692),(7.077,2.419,1.914)],
    [(2.449,-.152,4.873),(3.396,-1.473,4.117),(5.231,1.06,4.814),(7.731,2.427,5.621)],
    [(2.845,-1.965,8.103),(3.342,-1.351,8.679),(5.11,.178,5.743),(6.415,.817,7.036)],
    [(2.148,-.741,9.074),(3.836,-2.052,8.886),(5.516,-.122,8.811),(6.874,.672,8.473)]],
    pearl,2.643,fold=-.837)
# Long river gallery threads under the roadway to the stone tower.
shell('104 • kurba',[
    [(-13.381,-1.536,.341),(-9.693,-1.913,.394),(-6.01,-1.914,.377),(-1.567,-2.19,.372)],
    [(-13.051,-1.891,1.249),(-9.326,-2.301,1.195),(-5.383,-2.347,1.726),(-2.41,-1.956,1.469)],
    [(-12.941,-2.01,2.4),(-9.853,-2.357,2.376),(-4.467,-1.656,3.357),(-1.718,-1.977,3.751)],
    [(-12.834,-1.789,2.881),(-8.836,-2.012,3.436),(-4.663,-1.594,4.281),(-1.132,-.773,4.364)]],
    pewter,3.632,nx=28,nz=7)


# Pinched outer folds, each changing rake along its length.
shell('104 • kurba gaina',[
    [(-7.02,-1.641,1.006),(-4.914,-2.53,.875),(-3.921,-2.682,1.176),(-1.166,-2.401,1.092)],
    [(-6.231,-2.153,2.834),(-3.991,-2.33,3.259),(-2.574,-2.819,2.916),(-.427,-2.346,2.339)],
    [(-7.66,-2.742,4.193),(-4.316,-4.248,3.579),(-2.071,-2.981,5.677),(-1.011,-2.475,5.448)],
    [(-7.54,-1.914,5.961),(-5.316,-3.517,3.881),(-2.301,-2.188,7.911),(-.171,-1.641,6.371)]],
    pearl,1.989,fold=-.658)
shell('Mendebaldea • galeria',[
    [(3.693,-2.416,.661),(5.012,-3.422,.53),(7.99,-2.046,.723),(9.69,-1.414,.46)],
    [(3.838,-2.681,1.622),(5.158,-3.827,1.779),(8.222,-3.754,3.348),(10.09,-2.083,2.136)],
    [(3.065,-2.664,4.32),(5.424,-3.231,3.371),(8.436,-2.751,3.221),(9.753,-1.927,4.481)],
    [(3.871,-2.117,6.154),(6.211,-3.315,3.831),(8.422,-1.173,6.325),(10.875,-1.312,5.886)]],
    silver,2.851)
shell('Mendebaldea • estalkia',[
    [(4.977,-1.766,4.273),(6.15,-1.703,3.744),(7.913,-1.067,3.064),(9.437,-1.467,4.336)],
    [(5.274,-2.279,5.918),(6.741,-1.922,5.145),(8.61,-.869,3.744),(10.078,-1.767,4.664)],
    [(5.329,-1.982,6.062),(6.975,-1.427,5.937),(8.573,.218,4.863),(9.836,-1.676,5.917)],
    [(5.856,-1.748,7.263),(6.928,-1.253,6.772),(8.944,-1.982,7.284),(9.179,-1.174,7.173)]],
    bronze,2.257,nz=6)

# The glass wall bends outwards as it rises. Dark mullions, diagonal
# buttresses and the illuminated interior galleries are separate volumes.
b=city_parts()
for z in [1.38,3.066,4.626,6.543]:
    b.block(1.264,1.083,z,4.043,3.987,.189,buff)
b.block(1.289,.939,4.518,4.486,2.822,8.193,glass)


def pane(i,j):
    x=i/10
    y=j/9
    return (-.69+4.112*x+.712*y+.633*sin(2.61*y+.451*x),
            -1.781-.496*sin(2.91*x)+.721*y-.851*sin(4.661*y*x),
            .687+y*(7.384+.539*x))


for j in range(10):
    for i in range(11):
        a=pane(i,j)
        if i:
            b.tube(pane(i-1,j),a,.042,rail,n=5)
        if j:
            b.tube(pane(i,j-1),a,.039,rail,n=5)
        if i and j:
            tint=pick([glass,glass,blue,blue,teal,glass,dim,teal]) if j>3 else pick([dim,warm,glass,teal,dim])
            b.add([pane(i-1,j-1),pane(i,j-1),a,pane(i-1,j)],[(0,1,2,3)],tint)
for i in [.1,2.85,6.931,10.142]:
    x,y,z=pane(i,0)
    for j in [0,3]:
        u,v,h=pane(min(i+1.73,10),8.43-j)
        b.tube((x-.201,y-.184,z),(u,v-.378,h),.082 if j==0 else .036,aluminium,n=8)
b.block(1.733,-1.746,1.104,4.611,4.661,.932,stone)
b.block(1.609,-1.837,1.596,5.116,4.957,.237,stone)
b.block(1.609,-4.297,1.817,5.096,.093,.312,glass)
b.block(1.609,-4.297,1.991,5.154,.098,.053,matt)
b.vertical(1.756,-3.919,1.621,5.354,.241,stone,n=18)
place(b,'Beirazko horma')

# The metal brim projecting out into the reflecting pool.
shell('Atariaren hegala',[
    [(-.83,-3.473,5.332),(.668,-5.818,5.739),(3.352,-5.841,5.281),(4.414,-3.611,4.617)],
    [(-.935,-3.456,5.544),(.612,-5.921,5.976),(3.51,-5.757,5.516),(4.526,-3.564,4.886)],
    [(-.376,-2.531,6.319),(.31,-3.878,6.819),(2.756,-4.238,6.437),(4.476,-2.939,5.485)],
    [(-.152,-1.498,6.441),(.721,-2.441,6.796),(3.198,-1.472,7.291),(4.031,-1.677,5.806)]],
    bronze,1.384,nz=6,fold=.146)
b=city_parts()
b.block(2.923,4.001,3.617,13.097,5.743,5.687,stone)
b.block(2.538,2.528,3.138,12.371,5.026,5.597,glass)
b.block(5.375,1.376,1.027,11.741,7.116,.764,buff)
place(b,'Galeria')
grid_mesh('Inlet',149,93,lambda i,j:xyz(*site(-178+i*2.421,-191+2.094*j),0),'Fjord')
# End the paving under the Abando terrace. Carrying it across the valley
# occludes the wooded skyline at the steepest viewing angle.
grid_mesh('Road bed',137,39,lambda i,j:xyz(*site(-152+i*2.277,-4.664+1.031*j),.43),paving)


# The green truss crosses over gallery 104. Its red half-elliptic portals
# and the black and white bands along the reveals are modelled from end on.
group('13  •  La Salve')
bank=-8.623
deck=4.453
bridge=-10.483
centre_y=-2.037
# Distances along the bridge centreline, measured from the red portal.
# The two approaches meet the crossing streets at different levels.
first,last=-30.951,14.745
near_end,far_end=-57.9975-centre_y,31.54-centre_y
high=2.463
near_road,far_road=high+.2205,2.749


def on_bridge(x,y):
    return site(bridge+x,centre_y+y)


def grade(y):
    if y<first:
        return deck+(near_road-deck)*(y-first)/(near_end-first)
    if y>last:
        return deck+(far_road-deck)*(y-last)/(far_end-last)
    return deck


b=city_parts()
mid=(first+last)/2
span=last-first
b.block(0,mid,deck-.06,3.826,span,.12,road)
b.block(0,mid,deck-.338,3.516,span,.472,girder)
b.block(0,mid,deck-.548,3.731,span,.089,girder)
for s in [-1,1]:
    b.block(s*1.782,mid,deck-.176,.179,span,.297,girder)
    b.block(s*1.916,mid,deck-.035,.113,span,.136,truss)
    b.block(s*1.741,mid,deck+.047,.357,span,.102,slate)
    b.block(s*1.413,mid,deck+.006,.041,span,.016,white)
    b.block(s*1.819,mid,deck+.192,.027,span,.214,aluminium)
    b.block(s*1.824,mid,deck+.329,.059,span,.047,rail)
for i in range(64):
    y=first+(i+.5)*span/64
    for s in [-1,1]:
        b.block(s*1.731,y,deck-.379,.156,.067,.294,truss)
        b.block(s*1.831,y,deck+.187,.033,.037,.258,rail)
        b.block(s*.676,y,deck+.006,.033,.391,.016,ivory)
    if i%9==0 and abs(y)>1.697:
        b.vertical(0,y,deck,deck+1.263,.026,aluminium,n=6)
        for s in [-1,1]:
            b.tube((0,y,deck+1.137),(.336*s,y,deck+1.414),.023,matt,n=5)
            b.block(s*.353,y,deck+1.401,.173,.047,.049,bulb)
b.block(0,mid,deck+.044,.126,span,.096,stone)
for y in [-25.441,-15.426,6.374,last-.524]:
    for s in [-1,1]:
        x=s*1.025
        b.block(x,y,1.213,.476,.713,2.696,slate)
        frieze(b,x,y,[(2.438,.476,.713),(3.681,.871,.853),(3.924,.935,.88)],slate)
    b.block(0,y,3.788,3.36,.916,.29,girder)
place(b,'Errepidea',bridge,centre_y)
b=city_parts()
for s in [-1,1]:
    b.block(2.069*s,.382,deck-.722,.641,1.196,1.536,girder)
    b.block(2.069*s,.372,deck-1.411,.771,1.292,.289,slate)
    b.block(2.039*s,0,deck+2.571,.313,.947,5.729,carmine)
    for sign in [-1,1]:
        for k in range(4):
            # Two receding fans on each side of the deck.
            low=sign*(4.147+3.281*k)
            h=deck+3.362+.581*k
            b.block(s*1.877,low,deck+.036,.177,.235,.31,girder)
            b.tube((s*2.079,.367*sign,h),(s*1.877,low,deck+.164),.032,rail,n=6)
            b.tube((s*1.877,low,deck+.164),(s*1.882,low-.307*sign,deck+.498),.067,truss,n=6)
for v in [-.513,.513]:
    # Walk the curved band around the traffic aperture.
    def inner(t):
        return 1.964*sin(t),deck+1.226+2.378*cos(t)
    def outer(t):
        return 2.332*(2*t/pi),deck+4.445+.921*(2*t/pi)**2
    m=28
    for k in range(m):
        t0=(k/m-.5)*pi
        t1=((k+1)/m-.5)*pi
        a=inner(t0)
        c=inner(t1)
        e=outer(t1)
        f=outer(t0)
        polygon(b,[a,c,e,f],v-.079,.157,red)
        if v<0:
            for j in range(11):
                v0=-.523+j*.095
                vs=[(x,y,z) for (x,z),y in [(a,v0),(c,v0),(c,v0+.095),(a,v0+.095)]]
                b.add(vs,[(0,1,2,3)],white if j%2==0 else rail)
            b.add([(x,y,z) for (x,z),y in [(e,-.514),(f,-.514),(f,.524),(e,.524)]],
                  [(0,1,2,3)],red)
    for s in [-1,1]:
        b.block(s*2.15,v,deck+.501,.373,.159,1.453,red)
        b.block(s*2.33,v,deck+2.547,.131,.157,5.641,red)
        b.block(s*2.17,v-.051,deck-.391,.44,.057,.574,carmine)
for s in [-1,1]:
    for j in range(11):
        b.block(2.385*s,-.479+j*.096,deck+2.528,.048,.097,5.644,white if j%2==0 else rail)
place(b,'Arku gorriak',bridge,centre_y)


# A hollow limestone campanile at the blind end of the long gallery.
# Flats on this side are trapezoidal. The glazed service shaft, ties,
# stairs and ladder are visible between the leaves of stone.
group('14  •  Dorrea')
b=city_parts()
for i,(u,y,w,h) in enumerate([(-1.461,.971,.787,7.415),(-.841,.977,.587,8.843),
                              (-.036,.849,1.106,10.277),(.842,.703,.621,10.581),
                              (.889,-1.088,.461,8.669),(-1.243,-.996,.326,6.839)]):
    b.block(u,y,h*.5,w,.431,h,buff if i%3==0 else stone)
    for j in range(1,round(h/.644)):
        b.block(u,y-.217,j*.644,w,.013,.011,slate)
for u in [-1.386,.891]:
    b.block(u,0,2.438,.367,2.526,4.876,stone)
    for j in range(6):
        b.block(u,0,4.176+j*.633,.34,2.13,.113,stone)
        if u<0:
            b.tube((u,-.966,4.212+j*.633),(u,.996,4.812+j*.633),.027,matt,n=5)
b.block(.215,.246,4.319,.827,.939,8.637,glass)
b.block(-.194,0,1.163,2.473,2.117,2.211,buff)
for i in range(9):
    b.block(-.21,-.824,2.532+.611*i,2.316,.181,.119,flashing)
    if i<6:
        b.tube((-1.194,-.916,2.569+.611*i),(.893,-.916,3.191+.611*i),.046,aluminium,n=5)
for u in [.781,-.391]:
    b.block(u,-.911,5.371,.117,.138,5.843,aluminium)
place(b,'La Salve • dorrea',-17.844,.217,.43,-.263)

# Broad joints in the quieter limestone blocks contrast the small,
# overlapping sheets on the river facade.
def block(u,v,z,w,d,h,window=False,*,a=0.):
    p=city_parts()
    p.block(0,0,h/2,w,d,h,stone)
    p.block(0,0,h-.051,w+.048,d+.038,.103,ivory)
    p.block(0,0,h+.041,w-.139,d-.116,.094,matt)
    for k in range(1,int(h/.545)):
        p.block(0,0,k*.545,w+.014,d+.014,.013,buff)
    for j in range(1,int(w/.748)+1):
        p.block(j*.747-w*.5,-d*.5,h*.487,.01,.017,h*.974,buff)
    if window:
        p.block(0,-d/2,h*.433,.799*w,.041,h*.664,glass)
        for i in range(10):
            p.block(w*.077*(i-4.5),-d/2-.019,h*.437,.027,.057,h*.648,rail)
        p.block(w*.113,-d/2-.021,h*.568,.447*w,.043,h*.051,warm)
    return place(p,'Kareharria',u,v,z,a)


block(11.083,1.426,.418,3.429,5.097,3.756,True)
block(9.991,4.613,.431,4.751,3.088,5.281)
block(11.651,5.589,3.415,2.346,2.637,3.108,True,a=-.051)
block(6.914,5.828,.414,2.786,4.841,6.329)
block(-4.511,4.567,.421,4.693,4.131,5.833,True)
block(3.751,6.877,2.371,3.371,3.613,5.161,True,a=.109)
block(13.814,4.397,.384,3.146,5.386,2.637)
block(-6.171,4.179,.414,2.826,4.181,4.448)
block(-2.491,5.878,3.738,2.737,4.051,3.187,True)
b=city_parts()
for i in range(13):
    x=8.731+.105*i
    b.block(x,-.763,.49+i*.134,.683,3.745,.172,stone)
# Glazed ribbon behind the folded metal facade.
for k in range(4):
    h=.636+.441*k
    for j in range(15):
        u=3.998+j*.371
        b.block(u,-2.571+.127*(u-6.1),h,.386,.118,.438,
                pick([teal,blue,glass,teal,dim,glass]))
        b.block(u+.172,-2.631+.127*(u-6.1),h,.044,.113,.443,rail)
place(b,'Kanpoko eskailerak')

# Street-level arcade at the level of the water. A thin dark joint
# separates the big silver gallery above from the reflecting pool.
b=city_parts()
b.block(6.987,-2.751,1.019,6.114,1.219,.474,buff)
b.block(6.983,-2.583,.813,6.176,1.521,.741,stone)
b.block(5.016,-2.785,1.266,2.325,1.238,.183,dark)
b.block(7.868,-2.549,1.271,3.429,.687,.187,rail)
b.block(1.437,-2.784,1.171,5.692,1.496,.817,buff)
for j in range(64):
    x=-12.317+j*.167
    h=.713+.075*sin(.481*x)
    b.block(x,-2.178,h,.161,.21,.276,pick([glass,rail,rail,dim,teal]))
b.block(-7.037,-1.712,.51,11.068,1.911,.231,stone)
b.block(-6.953,-2.521,.898,10.847,.073,.069,rail)
place(b,'Ispilua')


# Sunken pool and the river walk. A second plane of water wraps around
# the base of the museum like the flooded dry dock on this bank.
def point(i,j):
    u=i*.391-14.727
    v=-6.617+j*.443
    return xyz(*site(u,v),.523)


grid_mesh('Inlet',66,11,point,'Fjord')
b=city_parts()
b.block(-.379,-7.564,.243,201.672,2.211,.581,slate)
b.block(-.313,-7.555,.533,201.716,2.172,.093,paving)
b.block(-2.051,-6.533,.607,25.617,.221,.187,stone)
for u in [-14.671,10.98]:
    b.block(u,-4.911,.574,.189,3.462,.184,stone)
for s in [-1,1]:
    u=-1.854+s*(48.665+12.861)
    b.block(u,-5.533,.25,97.454,2.771,.521,slate)
    b.block(u,-5.527,.511,97.388,2.769,.123,paving)
b.block(0,bank-.016,.275,201.614,.289,.627,buff)
b.block(0,bank-.071,.583,201.614,.231,.089,ivory)
for j in range(171):
    u=-42.531+j*.486
    b.block(u,bank+.071,.792,.021,.043,.444,rail)
    if j%4==0:
        b.block(u,bank-.154,.333,.131,.116,.652,slate)
for k in range(3):
    b.block(-1.247,bank+.059,.734+.146*k,82.915,.041,.024,rail)
place(b,'Pasealekua')


# The side elevation contains a ramp and two tall glazed cuts. There
# are real landings, so the lower walk can be seen below the balcony.
b=city_parts()
b.block(-14.287,.938,1.417,3.656,3.677,2.413,buff)
for j in range(11):
    b.block(-12.623-j*.304,-.893,2.614-j*.056,.201,.055,1.031-j*.106/2,glass)
b.block(-14.298,-.961,1.997,3.723,.304,.126,slate)
for j in range(13):
    b.block(-14.56+j*.241,-1.196,.581+j*.067,.246,.723,.249,slate)
for j in range(11):
    b.block(13.423+j*.274,-1.334,.553+j*.118,.302,2.027,.194,buff)
    b.block(13.391+j*.274,-1.334,.659+j*.118,.058,2.056,.031,stone)
b.block(16.964,-1.241,1.014,1.82,2.196,1.716,stone)
b.tube((13.176,-2.314,.957),(16.286,-2.314,2.298),.042,aluminium,n=6)
for j in range(7):
    b.vertical(13.367+j*.458,-2.313,.611+j*.187,1.016+j*.201,.023,matt,n=6)
place(b,'Arrapala')
b=city_parts()
for j in range(15):
    b.block(-4.634+j*.237,-2.813,.818,.212,.172,.293,teal)
    b.block(-4.634+j*.237,-2.924,.921,.212,.022,.028,matt)
b.block(-2.958,-2.774,.56,3.582,.417,.107,buff)
place(b,'Azpialdea')

group('15  •  Ibaiertza')
# A welded bronze spider overlooking the river. The irregular geometry
# of the legs helps the body read at the scale of the whole museum.
def bronze_cast(x,v,z):
    p=city_parts()
    patina='423331'
    lathe(p,0,.061,[(1.016,.111),(1.127,.215),(1.291,.288),(1.416,.236),
                 (1.498,.094)],patina,11,stretch=1.441)
    for i in range(8):
        a=tau*i/8-.376
        y=.8*sin(a)
        r=.991+rnd(-.097,.181)
        nodes=[(.074*cos(a),.046*y,1.182),(.239*cos(a),.271*y,1.47),
               (.574*cos(a),.597*y,1.528+.081*sin(4.3*i)),(.816*cos(a),.811*y,1.226),
               (1.113*cos(a),1.008*y,.817),(r*cos(a),1.139*y,.016)]
        for j,(pt,q) in enumerate(zip(nodes,nodes[1:])):
            p.tube(pt,q,[.079,.064,.054,.041,.032][j],patina,
                   tip=[.061,.049,.054,.036,.019][j],n=6)
        p.vertical(nodes[-1][0],nodes[-1][1],0,.031,.064,rail,n=6)
    place(p,'Ama • brontzea',x,v,z)


bronze_cast(12.131,-5.192,.574)
# An arc of small mirror globes reads as points of colour by the terrace.
b=city_parts()
for i in range(32):
    a=i*.291
    r=.142+.184*(i/32)**.72
    u=-1.813+.684*cos(a)
    v=-4.391+.434*sin(a)
    h=.68+.0437*i
    lathe(b,u,v,[(h+r*sin(t),r*cos(t)) for t in [-1.53,-.841,-.312,.334,.891,1.542]],
          pick(['903646','407cab','319482','ac7c51',flashing,'dcb164']),9)
place(b,'Koloreak')
paints=['9f271e','293954','cf786b','38685e','f0d195','f8e3c2','ebe4d9','472734']
paths=[]
walk=Plots()


def group_on_quay(u,v,z,n):
    # Reserve room for a group to turn, and pass the adjacent group
    # on either side along the walk.
    size=n*.107+.008
    for offset in (0,-.35,.35,-.71,.71):
        if walk.reserve(u+offset,v,size,size):
            paths.append((*site(u+offset,v),z,n))
            return


for j in range(58):
    x=rnd(-22.,25.)
    y=rnd(-7.988,-7.233)
    if abs(x-bridge)<2.33 and roll()<.63:
        continue
    group_on_quay(x,y,.5795,pick([1,2,2,3]))
for j in range(17):
    x=rnd(13.45,19.91)
    v=rnd(-5.621,-4.32)
    group_on_quay(x,v,.5725,pick([1,2,2]))
strollers('Paseoa',2016,paths,paints,.264)
for j in range(21):
    x=j*3.057-31.621
    if abs(x-bridge)<1.992:
        continue
    city_lamp(*site(x,-8.204),.5795,.906,'modern',power=.723,rot=angle)
    b=city_parts()
    for k in range(3):
        b.block(0,.081*k,.119,.677,.073,.037,'b1794a')
    b.block(0,.241,.217,.694,.044,.182,'996037')
    for k in [-1,1]:
        b.block(.244*k,.064,.065,.062,.261,.129,rail)
    place(b,'Aulkia',x+.799,-6.964,.5795)
for s in [-1,1]:
    for j in range(14):
        x=s*(12.394+2.241*j)
        if x<0 and x>-19.13:
            continue
        city_tree(*site(x,-5.918),.5725,rnd(1.613,2.568),1.431,twigs=False)
        if j%2==1 and x>0:
            city_tree(*site(x+.827,-3.663),.43,rnd(1.783,2.76),1.316,twigs=False)
    for j in range(8):
        y=-26.26+6.37*j+rnd(-.617,.763)
        if abs(y)<1.263:
            y+=3.434
        length=.797
        axle=1.411*length/4.54
        z0,z1=grade(y-axle),grade(y+axle)
        slope=atan2(z1-z0,2*axle)
        z=(z0+z1)/2-tyre_offset(length)/cos(slope)
        ob=saloon('La Salve • autoa',*on_bridge(s*pick([.317,.976]),y),z,length,
                  angle+pi*.5*s,pick(['e3d9cd','c66f4f','373e4b','822834','7487a7']))
        ob.rotation_euler.y=-s*slope


def approach(label,y0,y1,base):
    p=city_parts()
    def strip(x,w,lo,hi,mat,a=y0,c=y1):
        vs=[]
        for offset in (lo,hi):
            for y in (a,c):
                z=grade(y)+offset if offset is not None else base
                vs.extend([(x-w/2,y,z),(x+w/2,y,z)])
        p.add(vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],mat)
    strip(0,3.733,None,-.096,buff)
    strip(0,3.826,-.124,0,road)
    strip(0,.126,-.006,.092,stone)
    count=round((y1-y0)/.713)
    for sign in (-1,1):
        strip(sign*1.741,.357,-.142,.098,slate)
        strip(sign*1.413,.041,-.002,.014,white)
        strip(sign*1.824,.059,.3055,.3525,rail)
        for j in range(count):
            y=y0+(j+.5)*(y1-y0)/count
            p.vertical(sign*1.824,y,grade(y)+.091,grade(y)+.333,.023,rail,n=5)
            strip(sign*.676,.033,-.002,.014,ivory,y-.195,y+.195)
    place(p,label,bridge,centre_y)


approach('Horma',last,far_end,2.644)
approach('Bideko sarbidea',near_end,first,high-.053)


# The Abando blocks sit on the level of the upper entrances. The long
# gallery stays in shadow in the narrow canyon alongside the approach.
group('16  •  Zabalgunea')
skyline=District('Abando',1881,.163)
b=city_parts()
b.block(0,22.323,1.154,141.539,26.374,2.997,slate)
b.block(0,22.223,2.628,141.449,26.162,.21,paving)
b.block(0,centre_y+far_end+1.792,far_road-.011,141.39,3.584,.022,road)
for i in range(2):
    x=38.746*(-1 if i else 1)
    b.block(x,4.213,1.024,42.818,10.132,2.411,slate)
    b.block(x,4.281,2.254,42.998,10.219,.25,stone)
    for j in range(16):
        b.block(x,-.951-j*.193,2.281-j*.118,42.918,.263,.154,buff if j%3 else stone)
place(b,'Zabalguneko harmailak')
for j in range(11):
    b=city_parts()
    b.block(0,0,.061,11.632,.221,.134,slate if j%2 else stone)
    place(b,'Armailak',1.221,7.013+j*.213,.529+j*.201)
for i in range(18):
    u=-29.463+i*3.31
    if -19.427<u<-6.519:
        continue
    city_tree(*site(u,9.991),2.733,rnd(2.664,4.136),rnd(1.111,1.317),twigs=False)


def bilbaino(x,d,h,w,L,n,a,wall,mirador):
    # White or dark framed projecting windows span several storeys.
    p=city_parts()
    count=max(3,round(w/.881))
    a*=.54
    w,L=fit_plot(w+.09,L+.34,a,overhang=.155)
    step=h/n
    p.block(0,0,h/2,w,L,h,wall)
    p.block(0,0,.52*step,w+.029,L+.04,1.06*step,buff)
    p.block(0,0,1.074*step,w+.109,L+.108,.107,stone)
    p.block(0,0,h-.051,w+.15,L+.15,.146,stone)
    p.block(0,0,h+.057,w+.246,L+.246,.09,lead)
    H=rnd(.641,1.086)
    courses=[(h+.081,w+.231,L+.231),(h+H,w*.5,.176)]
    finish=pick([tile,roof,roof])
    frieze(p,0,0,courses,finish)
    roof_trim(p,courses,step,finish)
    p.block(w*.266,.289,h+H*.861,.193,.389,.651,buff)
    p.block(w*.266,.289,h+H*.861+.348,.219,.411,.054,lead)
    for side in [-1,0,1]:
        stations=count if side==0 else 3
        W=w if side==0 else L
        for i in range(stations):
            u=(i+.5-stations*.5)*W/stations
            for j in range(n):
                z=(j+.532)*step
                w1=min(.412,W/stations*.518)
                hh=.552*step
                shade=pick([glass,dim,teal,glass,blue,warm,teal,glass])
                if side:
                    p.block(side*(w/2+.014),u,z,.059,w1,hh,shade)
                elif j>0 and (i==0 or i==count-1):
                    p.block(u,-L*.5-.092,z,W/stations*.83,.237,step,mirador)
                    p.block(u,-L*.5-.203,z,W/stations*.736,.062,hh+.08,shade)
                    p.block(u,-L*.5-.229,z,.053,.039,hh+.09,mirador)
                    p.block(u,-L*.5-.222,z+hh*.5+.081,w1+.313,.097,.061,mirador)
                else:
                    p.block(u,-L*.5-.021,z,w1,.033,hh,shade)
                    p.block(u,-L*.5-.047,z-hh*.5-.043,w1+.106,.162,.061,ivory)
                    if j>0 and roll()<.41:
                        p.block(u,-L*.5-.119,z-hh*.5+.103,w1+.116,.095,.18,rail)
    return skyline.finish(p,*site(x,d),2.733,angle+a)


walls=[rust,ivory,ochre,brick,buff,white,'rose','sandstone']
for side in [-1,1]:
    x=bridge+2.861*side
    for i in range(11):
        w=rnd(3.74,5.169)
        f=pick([4,4,5,6])
        u=x+side*w*.5
        if not (12.<u<18.41):
            bilbaino(u,13.087+rnd(-.32,.28),f*rnd(.773,.911),w,4.093,f,rnd(-.07,.09),
                     pick(walls),pick([white,lead,girder,ivory]))
        x+=side*(w+rnd(.099,.426))
    # Rows flank the two approach roads without closing off the river.
    for j in range(4):
        x=side*(22.132+j*4.824)
        p=District('Itsasadarra',1983+j,.068,spaced_dormers=True)
        p.house(*site(x,3.111),2.379,4.539,4.143,rnd(3.739,5.213),5,
                [ivory,ochre,rust,white,brick,buff][(j+2*side)%6],pick([tile,roof]),angle+.056,
                style='hip',dormers=j in [1,3],bays=5,roof_detail=True)
for j in range(2):
    houses=District('Atzeko kalea',2011+j,.253+j*.054)
    x=-54.636
    while x<34:
        w=rnd(3.341,5.183)
        u=x+w*.5
        x+=w+rnd(.179,.641)
        if abs(u-bridge)<4.611:
            continue
        h=pick([4,4,5,5,6,7])
        v=18.922+6.416*j+rnd(-.272,.382)
        H,wall,cover=rnd(.723,.896)*h,pick(walls),pick([roof,roof,tile,lead])
        a=rnd(-.131,.183)*.53
        width,L=fit_plot(w+.13,3.654,a)
        houses.house(*site(u,v),2.733,width,L,H,h,wall,cover,angle+a,
                     style='hip',rise=rnd(.44,.914),bays=5)

# A slender curved office tower, in blue-green solar glass. Keep this
# shape beyond the central portrait frame, over the park to the west.
tower=District('Euskadi plaza',2007,.168)
p=city_parts()
profile=[(-1.623,-.973),(-1.046,-1.283),(-.043,-1.471),(.688,-1.297),
         (1.511,-.994),(1.466,-.331),(.941,.784),(-.061,1.664),
         (-.959,.754),(-1.519,-.247)]
for j in range(24):
    h=2.66+.521*j
    for i in range(len(profile)):
        a,c=profile[i-1],profile[i]
        s=1.149-.021*j
        def strip(start,end):
            return [(x*(s-.04*dh),y*(s-.04*dh),h+dh)
                    for (x,y),dh in [(a,start),(c,start),(c,end),(a,end)]]
        tint=['306368','317084','407b87','5193a0','388094','23516c',teal,glass,blue,teal][i]
        p.add(strip(0,.487),[(0,1,2,3)],tint)
        p.add(strip(.487,.521),[(0,1,2,3)],'8aabad')
        if not j:
            for k in range(4):
                u=(a[0]+(c[0]-a[0])*.25*k)*1.004
                v=(a[1]+(c[1]-a[1])*.25*k)*1.004
                p.tube((u*1.149,v*1.149,h),(u*.649,v*.649,15.214),.022,'95b8b6',n=4)
        if j%2 and roll()<.217:
            pts=strip(.193,.342)
            p.add([(u*1.007,v*1.007,z) for u,v,z in pts],[(0,1,2,3)],dim)
p.add([(x*.649,y*.649,15.164) for x,y in profile],[tuple(range(len(profile)))],matt)
tower.finish(p,*site(14.553,13.884),0,angle+.23)

# The river valley closes in two wooded folds. The residential streets
# higher up the slopes are staggered with the land rather than the grid.
group('17  •  Mendiak')
ridge('Ganeta',1491,72.671,3.693,2.568,.489,('818353','434e38','819459'),trees=294)
hill=ridge('Pagasarri',1346,57.129,3.861,2.844,.347,('647f3e','23422b','788946'),trees=387)
for j in range(2):
    beyond=District('Basurtu',1582+j,.428-j*.05)
    x=-56.321
    while x<55:
        y=53.517-4.577*j+rnd(-.371,.487)
        width=rnd(1.351,3.214)
        u=x+width*.5
        x+=width+rnd(.221,2.81)
        n=pick([2,2,3,4])
        h=n*rnd(.439,.571)
        # Clear the diagonal edge of the Abando terrace on the east.
        y=max(y,centre[1]+(42.4-4.577*j+(u-centre[0])*sin(angle))/cos(angle))
        L,wall,cover=rnd(1.41,2.326),pick(walls),pick([tile,roof,lead])
        a=rnd(-.471,.531)*.57
        width,L=fit_plot(width+.148,L+.29,a)
        beyond.house(u,y,max(.417,hill(u,y)-.634),width,L,h,n,wall,cover,a,
                     style='hip',bays=3,rise=.329,chimneys=0)
p=city_parts()
p.block(0,37.42,.152,142.971,32.517,.53,'Belarra')
p.draw('Harana',0,0,0)


# Cream and marine blue launches ply the Ría. The promenade is kept in
# the lower part of the composition to leave a long reflection above it.
group('18  •  Nerbioi')
b=city_parts()
perimeter=[(-2.341,-.364),(-1.919,-.493),(-1.462,-.514),(1.279,-.521),
           (1.918,-.421),(2.284,-.267),(2.568,0),(2.284,.267),
           (1.918,.421),(1.279,.521),(-1.462,.514),(-1.919,.493),(-2.341,.364)]


def hull(a,b,c):
    return [(a*x,b*y,c+.047*max(0,x-1)) for x,y in perimeter]


rings(b,[hull(.904,.877,-.062),hull(.953,.945,.091)],carmine)
rings(b,[hull(.952,.94,.082),hull(.997,1,.255)],'19436c')
rings(b,[hull(.996,1,.241),hull(1,1,.316)],white)
rings(b,[hull(1,1,.302),hull(1.01,1.014,.337)],rail)
rings(b,[hull(1,1,.317),hull(1,1,.369)],'b89476')
for s in [-1,1]:
    b.block(.234,s*.489,.391,3.318,.069,.089,white)
    for x in [-1.902,-1.229,-.127,1.112,1.723]:
        b.vertical(x,s*.535,.162,.369,.064,rail,n=7)
        b.block(x,s*.539,.233,.119,.12,.037,white)
    b.block(.423,.431*s,.623,2.751,.067,.401,glass)
    for j in range(9):
        u=-.887+j*.332
        b.block(u,s*.461,.621,.047,.064,.479,white)
        b.block(u+.157,s*.472,.493,.256,.056,.042,pick([warm,dim,teal]))
    b.block(.401,s*.451,.399,2.867,.079,.154,white)
    b.block(.401,s*.448,.769,2.867,.072,.066,white)
    for j in range(4):
        b.vertical(-2.274+.301*j,s*.418,.376,.609,.017,matt,n=4)
    b.block(-1.777,s*.42,.629,1.112,.032,.026,white)
    b.tube((1.901,.421*s,.413),(1.761,.426*s,.826),.046,white,n=5)
b.block(.399,0,.843,2.923,1.015,.062,white)
b.block(.103,0,.892,2.011,.864,.062,'2d5272')
b.block(-.994,0,.603,.042,.872,.473,teal)
b.block(1.774,0,.591,.101,.879,.451,teal)
b.vertical(1.13,0,.836,1.216,.026,rail,n=6)
b.vertical(1.13,0,1.178,1.236,.038,bulb,n=6)
for j in range(3):
    b.block(-1.337-.365*j,0,.421,.241,.719,.201,'a87548')
b.block(-2.276,0,.502,.051,.821,.254,white)
b.vertical(-2.213,-.217,.528,1.04,.017,rail,n=5)
b.block(-2.372,-.209,.917,.279,.03,.178,carmine)
b.block(-2.372,-.224,.917,.279,.026,.037,white)
b.block(-2.371,-.231,.917,.037,.026,.179,white)
place(b,'Itsasontzia • zuria eta urdina',5.666,-15.821,0,.123)
lamp('Oholtza',xyz(*site(4.394,-15.354),.721),.463,.21,'ffd697')
for x,y,a,paint in [(14.332,-11.375,-.34,'e36228'),(16.397,-12.139,-.28,'ffbc27'),
                    (-5.667,-23.714,.023,'bd2e38'),(-5.965,-25.504,.119,'c78927')]:
    p=city_parts()
    rings(p,[[(u*.387,v*.264,-.026) for u,v in perimeter],
             [(u*.434,v*.331,.111) for u,v in perimeter]],paint)
    for j in [-1,1]:
        u=j*.303
        p.vertical(u,0,.089,.157,.128,glass,n=7)
        p.vertical(u,0,.129,.279,.098,carmine if j>0 else ivory,n=7)
        p.vertical(u,0,.276,.372,.068,dark,n=7)
        p.tube((u-.219,-.34,.08),(u+.24,.372,.443),.017,rail,n=6)
        p.tube((u-.274,-.419,.053),(u-.173,-.303,.106),.043,white,n=6)
        p.tube((u+.211,.328,.419),(u+.321,.463,.514),.046,white,n=6)
    place(p,'Piragua',x,y,0,a)


# Steps between the high street along Campo Volantín and the riverside
# greenway are real openings in the front retaining wall.
group('19  •  Campo Volantín')
near=-30.193
low=.533
lawn='Belarra'
grid_mesh('Road bed',108,95,lambda i,j:xyz(*site(-117+i*2.684,near-162.714+1.731*j),low),paving)
grid_mesh('Road bed',117,88,lambda i,j:xyz(*site(-112+i*2.561,near-166.208+1.842*j),high),lawn)
# Two broad flights on either side of the square.
p=city_parts()
p.block(bridge,centre_y+first-.129,1.947,3.749,.723,3.891,slate)
for start,end in [(-114,-.857),(3.613,23.154),(27.625,117)]:
    x=(start+end)*.5
    w=end-start
    p.block(x,near-3.653,1.213,w,1.361,2.388,slate)
    p.block(x,near-3.651,2.414,w+.008,1.377,.173,stone)
    p.block(x,near-3.113,2.581,w,.266,.166,stone)
    for j in range(max(1,round(w/1.174))):
        u=start+(j+.5)*1.174
        if -26<u<52:
            p.block(u,near-2.979,1.499,.119,.126,2.017,buff)
for x in [1.378,25.39]:
    for i in range(14):
        h=low+(i+1)*(high-low)/14
        y=near-2.254-i*.143
        p.block(x,y,(low+h)*.5,4.471,.161,h-low,buff)
        p.block(x,y+.033,h,4.466,.113,.063,stone)
    for s in [-2.111,0,2.111]:
        p.tube((x+s,near-2.176,low+.415),(x+s,near-4.162,high+.396),.029,rail,n=5)
        for j in [0,1,2,3]:
            p.vertical(x+s,near-2.224-j*.636,low+j*.627,low+.529+j*.627,.027,rail,n=5)
p.block(0,near-.134,.187,228.713,.348,.693,buff)
p.block(0,near-.113,.54,228.714,.374,.086,stone)
for u in [-.051,.067]:
    p.block(9.746,near-.133,.916+u,88.269,.051,.041,rail)
for j in range(164):
    p.block(-34.16+j*.538,near-.136,.777,.029,.046,.458,rail)
p.block(0,near-5.992,high+.033,221.267,3.621,.132,paving)
p.block(0,near-6.742,high+.107,221.27,1.461,.038,'a55349')
for s in [-1,1]:
    p.block(0,near-6.738+.628*s,high+.129,221.27,.057,.023,white)
for j in range(69):
    p.block(-29.862+1.254*j,near-6.782,high+.126,.751,.043,.03,ivory)
place(p,'Harrizko ibaiertza')

paths=[]
for j in range(39):
    u=rnd(-19,39)
    if abs(u-bridge)>2.193:
        paths.append((*site(u,near-rnd(.536,1.966)),low,pick([1,2,2,3])))
        # Leave room to hire a bicycle at the racks.
        walk_y=rnd(5.461,5.822) if 10.317<u<14.836 else rnd(4.726,5.696)
        paths.append((*site(u-.637,near-walk_y),high+.099,pick([1,2,2])))
strollers('Ibiltariak',2001,paths,paints,.293)
for j in range(18):
    u=-17.766+3.274*j
    if abs(u-bridge)<2.427 or min(abs(u-1.38),abs(u-25.39))<2.221:
        continue
    city_lamp(*site(u,near-3.497),2.5005,1.179,'modern',power=1.216,rot=angle+pi)
    b=city_parts()
    for i in range(4):
        b.block(.072,.076*i,.138,.891,.069,.041,'ae7547')
    b.block(.067,-.031,.239,.894,.061,.193,'995527')
    for s in [-1,1]:
        b.block(.071+.336*s,.113,.074,.071,.311,.147,rail)
    # Turn the last bench back along the wall at each stair opening.
    dx=-.818 if any(0<stair-u<3.51 for stair in (1.378,25.39)) else .674
    place(b,'Jarlekua',u+dx,near-3.539,2.5005)
# Broad canopies at both ends, then a gap above the little boat.
for j in range(24):
    x=-18.925+2.832*j
    if abs(x-bridge)<2.554 or 4.682<x<22.136:
        continue
    for stair in (1.378,25.39):
        if abs(x-stair)<2.417:
            x=stair+(-2.688 if x<stair else 2.688)
    y=near-3.982
    city_tree(*site(x,y),2.5005,rnd(2.953,4.616),rnd(1.267,1.544),twigs=False)
for j in range(5):
    u=9.203+j*2.251
    v=near-7.926
    city_tree(*site(u,v),high,rnd(1.288,1.675),1.441,twigs=False)


p=city_parts()
# Bicycle wheels, mudguards and crossbars, lined up at the cycle hire.
for j in range(9):
    x=j*.344
    y=.193*sin(2.473*j)
    for w in [-1,1]:
        for i in range(12):
            a=i*tau/12
            t=a+tau/12
            p.tube((x,y+w*.247+.13*cos(a),.141+.13*sin(a)),
                   (x,y+w*.247+.13*cos(t),.141+.13*sin(t)),.013,rail,n=4)
        p.tube((x,y+w*.247,.146),(x,y+.114*w,.344),.024,red,n=5)
        p.tube((x,y+w*.247,.146),(x,y,.147),.022,rail,n=4)
        p.tube((x,y,.147),(x,y+w*.114,.344),.027,carmine,n=4)
    p.tube((x-.126,y+.114,.403),(x+.126,y+.114,.403),.016,lead,n=5)
    p.tube((x,y+.114,.403),(x,y+.114,.326),.025,matt,n=5)
    p.block(x,y-.123,.348,.087,.136,.028,rail)
    p.block(x,y,.314,.052,.241,.047,red)
    p.block(x,y-.254,.261,.031,.186,.114,white)
p.block(1.392,.276,.074,3.167,.087,.132,rail)
place(p,'Bizikletak',10.485,near-4.589,high+.104)
p=city_parts()
# Terrace gardens and the avenue beyond. A double file of planes runs
# past the traffic lanes and the low blocks of flats by the allotments.
p.block(27.143,-44.211,high+.031,72.775,7.169,.143,paving)
p.block(27.143,-44.433,high+.094,72.769,4.271,.059,road)
for s in [-1,1]:
    p.block(27.143,-44.433+2.14*s,high+.154,72.764,.136,.111,stone)
    p.block(27.143,-44.443+.189*s,high+.167,72.761,.101,.114,ivory)
for i in range(73):
    x=-8.368+i*.948
    for s in [-1,1]:
        p.block(x,-44.444+1.141*s,high+.133,.498,.042,.018,white)
for x in [3.142,24.683,41.478]:
    for j in range(13):
        p.block(x,-46.277+.304*j,high+.122,1.562,.158,.012,white)
place(p,'Zuhaitz kalea')
for s in [-1,1]:
    for i in range(19):
        u=-5.877+3.226*i+rnd(-.317,.41)
        v=-44.53+s*2.953
        height=rnd(2.658,4.651)
        if 6.441<u<22.174 and s>0 or 9.998<u<26.663 and s<0:
            height*=.364
        city_tree(*site(u,v),high+.102,height,rnd(1.026,1.298),twigs=False)
        if i%2:
            city_lamp(*site(u+.497,v-.324*s),high+.1025,1.639,'modern',power=1.382,rot=angle)
    for i in range(16):
        u=-5.577+i*3.718+rnd(-.879,.947)
        lane=s*pick([.714,1.61])
        length=rnd(.898,1.041)
        saloon('Autoa',*site(u,-44.43+lane),high+.1235-tyre_offset(length),length,
               angle+pi*.5*(s+1),pick(paints))
for j in range(4):
    for s in [-1,1]:
        x=15+j*16.432+s*.651
        for k in range(6):
            p=city_parts()
            v=near-9.363+.851*s
            u=x+k*1.786
            p.block(0,0,.073,1.77,.916,.145,slate)
            p.block(0,0,.184,1.657,.783,.172,pick(['4e6825','376136','697638']))
            for i in range(4):
                lathe(p,-.568+i*.391,rnd(-.219,.216),[(.208,.134),(.32,.116),(.427,.058)],
                      pick(['d89143','ae323d','e6d183','738633']),6)
            place(p,'Lorategia',u,v,high)
for j in range(2):
    x=-13.881
    while x<77:
        w=rnd(4.718,6.237)
        v=-52.67-j*16.371
        if x>0 and abs((x+.5*w)-(24.51+j*7.31))<(9.131+j):
            # A deep view down a street in the lower right of the frame.
            for i in range(3):
                u=x+i*1.738
                if abs(u-(24.51+j*7.31))>4.656:
                    u,d=u+.376,v+rnd(-3.634,1.183)
                    if j==0 and 17.64<u<31.23:
                        u,d=(17.263,-50.614) if u<24.417 else (31.473,-51.381)
                    if j==1 and u<26:
                        # The three lindens follow the south edge of the
                        # round planting bed, clear of the west gable.
                        u,d=22.566+i*1.451,-71.293
                    city_tree(*site(u,d),high,rnd(2.647,4.23),1.236,twigs=False)
        elif abs(x-bridge)>3.991:
            n=pick([3,4]) if not j else pick([3,4,5])
            height=n*rnd(.78,.952)
            city_house(*site(x+w/2,v),high,w-.134,5.413,height,pick(walls),'hip',angle,
                       floors=n,bays=5,roof_mat=pick([tile,roof,roof,lead]),roof_h=rnd(.666,1.231),
                       trim_mat=pick([stone,ivory,white]),balconies=True,dormers=True,detail=1,
                       slate_dormers=True)
        x+=w+rnd(.009,.371)
    p=city_parts()
    p.block(32,v-7.474,.095,131,6.391,.192,paving)
    p.block(32,v-7.413,.186,131,4.171,.069,road)
    crossing=36.68 if j else 24.417
    for i in range(69):
        x=-2+i*1.35
        if abs(x-crossing)>1.437:
            p.block(x,v-7.316,.227,.756,.038,.026,white)
    for i in range(12):
        p.block(crossing,v-9.228+i*.33,.227,1.986,.172,.026,white)
    place(p,'Etxartea',0,0,high)
for i in range(151):
    u=rnd(3.72,79.64)
    v=rnd(-113.30,-77.431)
    if abs(u-37.56-.363*(-v-83))>4.566:
        city_tree(*site(u,v),high,rnd(3.167,6.337),1.414,twigs=False)


# Pintxo bars tucked below the bay windows along the two terraces.
group('20  •  Kaleak eta lorategiak')
for s in [-1,1]:
    for j in range(4):
        x=s*(22.132+j*4.824)
        b=city_parts()
        for k in [-1,0,1]:
            u=k*1.363
            arch(b,u,-.055,.014,1.071,.901,.327,pick([teal,dim,warm,glass]))
            archivolt(b,u,-.082,.587,.571,.367,.075,.116,ivory,steps=8)
            for q in [-1,1]:
                b.block(u+q*.559,-.071,.293,.119,.168,.587,white)
            b.block(u,-.06,.316,.052,.073,.561,lead)
            b.block(u,-.181,.624,1.111,.381,.082,pick([rust,teal,carmine,ochre]))
        for k in range(4):
            if (j+(1 if s>0 else 0))%3==1 and k%2==1:
                continue
            h=1.188+k*.747
            b.block(0,-.064,h,3.831,.39,.082,buff)
            b.block(0,-.227,h+.224,3.768,.039,.041,rail)
            for q in range(16):
                b.block(-1.857+q*.247,-.221,h+.114,.031,.031,.217,rail)
        place(b,'Begiratokiak',x+.116,1.043,2.379,.056)
        city_tree(*site(x+1.874,-.461),2.379,rnd(2.543,3.316),1.351,twigs=False)
        if j==2 or j==0 and s<0:
            city_tree(*site(x-.647,-.297),2.379,rnd(3.183,3.46),1.37,twigs=False)
        city_tree(*site(x+1.41,7.511),2.379,rnd(3.681,4.717),1.447,twigs=False)
        if j%2:
            for k in range(4):
                b=city_parts()
                b.vertical(0,0,0,.691,.026,lead,n=5)
                b.vertical(0,0,.193,.237,.18,buff,n=9)
                lathe(b,0,0,[(.605,.413),(.716,.416),(.867,.081)],
                      ivory if k%2 else rust,9)
                place(b,'Itzalkina',x-1.669+k*1.011,.192,2.379)

# Keep the small planting irregular in silhouette, right down to the
# foot of the portrait crop. The hedges follow the borders of the beds.
garden=Random(1934)
flags=city_paving(city_material(paving).copy(),.451,.264)
flags.name='Baldosak'


def flowers(b,u,v,z,r,tone):
    a=garden.random()*tau
    for i in range(5):
        t=a+i*tau/5
        h=r*garden.uniform(.44,1.08)
        leaf=[(u+cos(t+da)*w*r,v+sin(t+da)*w*r,z+dz*h)
              for da,w,dz in [(0,0,-.17),(-.49,.674,.51),(0,1.21,1),(.49,.674,.51)]]
        b.add(leaf,[(0,1,2),(0,2,3)],'799348' if i%2 else '4e6a34')
    for i in range(3):
        t=a+i*tau/3
        x,y=u+r*.463*cos(t),v+r*.463*sin(t)
        h=z+r*garden.uniform(.81,1.39)
        bud=[(x,y,h+r*.316),(x,y,z)]
        for j in range(4):
            angle=t+j*pi*.5
            bud.append((x+r*.537*cos(angle),y+r*.537*sin(angle),h))
        b.add(bud,[(0,2+j,2+(j+1)%4) for j in range(4)]
              +[(1,2+(j+1)%4,2+j) for j in range(4)],tone)


def shrub(b,u,v,z,r,tone):
    # Rounded, slightly off-centre crowns above a narrower base.
    a=garden.random()*tau
    rows=[]
    for w,h in ((.481,-.042),(1.,.312),(.83,.71),(.296,.961)):
        row=[]
        for i in range(7):
            t=a+i*tau/7
            size=w*r*garden.uniform(.82,1.12)
            row.append((u+size*cos(t)+.112*h*r,v+size*sin(t),
                        z+r*(h+garden.uniform(-.041,.039))))
        rows.append(row)
    rings(b,rows,tone)


# The tree-lined square in the lower view holds a shallow fountain,
# raked sand paths and summer cafe tables.
square=(24.417,-52.813)
p=city_parts()
p.block(0,0,.05,13.179,9.811,.113,flags)
for r,z,finish in [(4.223,.119,stone),(4.089,.136,lead),(3.882,.151,buff),
                   (3.596,.158,paving),(2.341,.177,slate),(2.263,.198,stone),
                   (1.922,.231,lead),(1.741,.324,ivory),(1.605,.336,blue)]:
    p.vertical(0,0,z-.23,z,r,finish,n=32)
for i in range(15):
    a=tau*i/15
    for j in range(5):
        z=j*.342
        h=(j+1)*.342
        def jet(t):
            return ((.289+t*.671)*cos(a),(.289+t*.671)*sin(a),.331+.791*t*(1.71-t))
        p.tube(jet(z),jet(h),.026,aluminium,n=5)
lathe(p,0,0,[(.328,.392),(.517,.337),(.526,.183),(1.027,.119),
             (1.119,.371),(1.203,.465),(1.241,.437)],stone,14)
p.vertical(0,0,1.152,1.849,.059,flashing,n=6)
for u in [-5.491,5.491]:
    for v in [-3.849,-1.367,1.366,3.849]:
        p.block(u,v,.224,1.074,2.222,.292,buff)
        p.block(u,v,.468,.927,2.017,.288,'466527')
        for k in range(16):
            flowers(p,u+rnd(-.419,.417),v+rnd(-.916,.913),.612,rnd(.088,.143),
                    pick(['f6b861','a84041','fbd197','81a12e']))
place(p,'Iturria',*square,high)
for i in range(9):
    t=2*pi*i/9+.217
    u,v=square[0]+4.586*cos(t),square[1]+4.686*sin(t)
    level=.191 if v< -56.95 else .1065
    city_lamp(*site(u,v),high+level,
              1.121,'classic',power=1.211,rot=angle)
strollers('Plaza',1996,[(*site(square[0]+rnd(2.683,3.363)*cos(t),
                          square[1]+rnd(2.693,3.394)*sin(t)),high+.158,pick([1,2,2,3]))
                        for t in range(22)],paints,.327)
# The paths at the foot of the screen continue the diagonal of the Ría.
p=city_parts()
p.block(32.413,-68.317,.039,8.961,12.974,.097,flags)
p.block(34.091,-68.318,.125,3.466,11.927,.143,slate)
p.block(34.091,-68.318,.268,3.159,11.714,.147,'617e39')
for i in range(4):
    u=28.879
    v=-64.419-2.713*i
    p.vertical(u,v,.087,.771,.021,lead,n=6)
    p.vertical(u,v,.217,.254,.19,ivory,n=10)
    for j in range(12):
        a=j*tau/12
        t=(j+1)*tau/12
        lip=[(u+.586*cos(b),v+.586*sin(b),.551) for b in (a,t)]
        p.add([(u,v,.742),*lip],[(0,1,2)],
              (ivory if j%2 else white) if i%2 else (carmine if j%2 else rust))
        p.add(lip+[(x,y,h-.024) for x,y,h in lip],[(0,2,3,1)],ivory)
    for x in (-1,1):
        for y in (-1,1):
            U,V=u+x*.259,v+y*.098
            p.block(U,V,.186,.137,.146,.026,'ac7644')
            p.block(U+x*.062,V,.233,.021,.146,.113,'936135')
            for leg in (-1,1):
                p.block(U+leg*.051,V,.133,.019,.113,.091,lead)
for j in range(7):
    city_tree(*site(27.351,-63.312-1.831*j),high,rnd(1.478,2.693),1.139,twigs=False)
shrubs=len(p.fs)
for r in (1.068,1.711,2.064):
    for i in range(18):
        a=tau*i/18
        shrub(p,24.017+r*cos(a),-68.44+r*sin(a),0,.362 if r>1.5 else .451,
              pick(['75963a','92392e','c68231']) if r<2 else '4e6a34')
for i in range(15):
    u=34.071+rnd(-1.244,1.244)
    v=-73.291+.72*i
    shrub(p,u,v,.3415,rnd(.34,.641),pick(['618842','859949','85424b']))
last_shrub=len(p.fs)


def path_point(v,offset):
    # Cut the beds along the normal to the winding path. Adjacent runs
    # share the same end section, even on the outside of a tight bend.
    t=.267*(v+82.36)
    u=36.68+.376*(-v-80)+1.391*sin(t)
    slope=(-.376+1.391*.267*cos(t))*min(1.,(-79.69-v)*.5)
    step=offset/hypot(1.,slope)
    return u+step,v-step*slope


def verge(v0,v1,lo,hi,z,mat):
    vs=[]
    for h in (-.021,z):
        for v in (v1,v0):
            for dx in (lo,hi):
                vs.append((*path_point(v,dx),h))
    p.add(vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(2,0,4,6),(3,2,6,7)],mat)


for i in range(97):
    v=-79.69-i*.381
    verge(v,v-.381,-1.091,1.091,.089,flags)
    for s in [-1,1]:
        verge(v,v-.381,1.217*s-.126,1.217*s+.126,.18,buff)
        verge(v,v-.381,1.841*s-.498,1.841*s+.498,.298,pick(['516624','667132','496328']))
        offset=(1.743+rnd(-.25,.41))*s
        flowers(p,*path_point(v+rnd(-.36,-.046),offset),.298,rnd(.119,.186),
                pick(['f7db75','c64a41','e39335','8c9533','61773a']))
park=place(p,'Lorategiko bidea',0,0,high)
for i in range(shrubs,last_shrub):
    park.data.polygons[i].use_smooth=True
for j in range(9):
    v=-80.712-j*3.68
    city_lamp(*site(*path_point(v,1.217*(-1)**j)),high+.18,1.731,'classic',power=1.683)
    strollers('Parkea',113+j,[(*site(*path_point(v,-.219)),high+.089,pick([1,2,3]))],paints,.322)

# Reflected light along the underside of the petals, and a line of warm
# light on the bronze red portals.
for u,v,z,x,y,h,power,tone in [
    (-6.111,-4.317,.813,-4.984,-2.434,4.041,9.162,'ffd098'),
    (-3.591,-4.341,.729,-2.118,-2.977,3.878,11.817,'ffc578'),
    (-.316,-4.751,1.013,.246,-2.189,3.961,12.36,'ffb65c'),
    (1.294,-4.646,1.626,1.77,-2.013,3.777,8.793,'ffab54'),
    (3.659,-5.953,.827,3.799,-3.622,3.826,15.678,'ffd28c'),
    (7.432,-5.731,.81,6.328,-2.811,4.039,14.334,'ffce94'),
    (8.937,-4.656,.87,9.864,-1.031,4.186,13.861,'ffcca1'),
    (.941,-1.879,8.792,1.832,.386,10.812,12.973,'fff0cb'),
    (-1.171,-4.518,5.076,-2.741,-.851,7.377,16.667,'ffd2ac'),
    (5.287,-4.673,4.692,4.366,-1.415,7.176,11.317,'ffe6cd'),
    (-17.691,-2.576,2.649,-17.68,-.714,8.349,11.621,'ffdcab')]:
    lamp('Lore • argia',xyz(*site(u,v),z),power*1.553,2.147,tone,xyz(*site(x,y),h))
for s in [-1,1]:
    lamp('Arkua',xyz(*on_bridge(s*1.849,-2.111),deck+.489),21.462,1.493,'ff8a39',
         xyz(*on_bridge(s*2.13,0),deck+3.011))
    lamp('Arkua • goia',xyz(*on_bridge(s*1.247,-2.437),deck+3.179),24.977,1.684,'ff9f62',
         xyz(*on_bridge(s*1.273,0),deck+4.091))
    lamp('Ibaia',xyz(*on_bridge(s*1.602,-6.871),deck-.637),2.166,.347,'ffc98d',
         xyz(*on_bridge(s*1.61,-6.871),0))


lamp('Lore • ilargia',xyz(*site(1.291,-10.338),12.479),124.44,7.721,'b4d2ff',
     xyz(*site(1.117,-.536),6.671))
lamp('Itsasontzia',xyz(*site(4.941,-17.974),1.467),2.371,.882,'ffc47b',
     xyz(*site(5.623,-15.79),.413))
for u in [-.836,1.831,5.427,9.444]:
    lamp('Pasealekua',xyz(*site(u,-7.757),1.235),1.269,.711,'ffc27d')


# On a wide orbit the far bank remains built up beyond the cafes.
outside=District('Moyua',1932,.172)
for s in [-1,1]:
    for j in range(4):
        x=s*(41.428+j*4.824)
        outside.house(*site(x,3.133),2.379,4.618,4.031,rnd(3.636,5.697),5,pick(walls),
                      pick([roof,tile,lead]),angle+.047,style='hip',bays=5,roof_detail=True)
        city_tree(*site(x-1.106,-.371),2.379,rnd(2.111,3.127),1.288,twigs=False)

