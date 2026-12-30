"""Bilbao • Guggenheim, La Salve and the Ría.

The water facade is built from three families of surfaces. Lofted shells
in titanium wrap a glazed atrium. The quieter galleries on the city side
are rectilinear limestone. Local u points west, v points into Abando.

Seen from the slope of Artxanda, on a bearing of 166 degrees. The streets of the
Ensanche run 12 degrees off north. So the old town and Begoña lie on the left, the
Iberdrola tower and San Mamés on the right, and the evening sun comes from the right.
In front lies the slope itself: the funicular with its passing place, a farm with
vines, beans and sheep, and a terrace with a railing. Two traineras race on the Ría.
"""
from math import cos, sin, pi, radians, sqrt, hypot, atan2, exp, tau
from random import Random

from city_districts import District
from city_kit import city_bond, city_material, city_paving, roof_trim
from city_plots import Plots, fit_plot
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tyre_offset
from hillside import Batch, TreeSpan, aim_camera, color, foliage

distance, pitch, focus=268.,12.3,4.82
aim_camera(xyz(0,-distance*cos(radians(pitch)),focus+distance*sin(radians(pitch))),
           pitch,500)
sc['orbit_target']=tuple(xyz(0,0,focus))
import backdrop as bd    # reads the camera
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


lens=bd.Lens()
street_tree,street_lamp=city_tree,city_lamp


def shown(x,d,z,room=0):
    u,top=lens.see(x,d,z)
    return abs(u)-room<25 and top<1.05+min(0,room)*.02


def city_tree(x,d,z,h,*shape,**look):
    # Crowns beside or below every view would only cost leaves.
    if shown(x,d,z+h,.3*h):
        street_tree(x,d,z,h,*shape,**look)


def city_lamp(x,d,z,h,style,*,power=0,rot=0):
    street_lamp(x,d,z,h,style,power=power if shown(x,d,z+h,-3) else 0,rot=rot)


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
    city_lamp(*site(x,-8.204),.5795,.906,'modern',power=.723*(j%2),rot=angle)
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


approach('Horma',last,far_end,1.6)
approach('Bideko sarbidea',near_end,first,high-.053)


# The Abando blocks sit on the level of the upper entrances. The long
# gallery stays in shadow in the narrow canyon alongside the approach.
group('16  •  Zabalgunea')
skyline=District('Abando',1881,.163)
b=city_parts()
b.block(0,9.686,1.154,141.539,1.1,2.997,slate)
b.block(0,9.686,2.628,141.449,1.1,.21,paving)
b.block(23.4,13.17,1.154,94.7,5.87,2.997,slate)
b.block(23.4,13.17,2.628,94.6,5.86,.21,paving)
b.block(14.35,13.1,2.74,4.3,4.9,.08,'Belarra')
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
    # Plots left free for the old town and the gardens still draw their random
    # numbers, so that the streets in the foreground stay as they are.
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
    if -26<x<1 or x>18:
        skyline.finish(p,*site(x,d),2.733,angle+a)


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
        look=rnd(3.739,5.213),5,[ivory,ochre,rust,white,brick,buff][(j+2*side)%6],pick([tile,roof])
        if side<0 or j<2:
            p.house(*site(x,3.111),2.379,4.539,4.143,*look,angle+.056,
                    style='hip',dormers=j in [1,3],bays=5,roof_detail=True)
g.getrandbits(32*620)    # the rows that stood here drew as many

# The gardens of Doña Casilda begin beside the tower.
for u,v,h in ((12.9,11.7,3.4),(15.6,12.2,3.9),(13.4,14.3,3.6),(15.9,14.9,3.1)):
    city_tree(*site(u,v),2.78,h,1.3,twigs=False)

# A slender curved office tower, in blue-green solar glass. It closes the
# view on the right, beside the gardens that lead up to Plaza Moyua.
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
            p.add([(u*1.007,v*1.007,z) for u,v,z in pts],[(0,1,2,3)],warm if i%2 else gold)    # lit offices
p.add([(x*.649,y*.649,15.164) for x,y in profile],[tuple(range(len(profile)))],matt)
tower.finish(p,*site(8.35,12.3),0,angle+.23)

# The Ensanche runs from the terrace to the hills in regular blocks of six storeys. Behind it
# the summits stand in their true order, from Anboto in the south-east to Ganekogorta in the south-west.
group('17  •  Zabalgunea eta mendiak')
g.getrandbits(32*(991+24))
seam=16.


def inland(x,d):
    u,v=(x-centre[0])*cos(angle)+(d-centre[1])*sin(angle),(d-centre[1])*cos(angle)-(x-centre[0])*sin(angle)
    return v>(10.2 if u<-24. else seam)


class Zabalgunea(bd.City):
    """Six storeys round a yard, with white glazed bays that climb the fronts."""
    def _house(self,e,n,u,c,bays,deep,floors,m,style):
        w,q,h=bays*m.pitch,deep*m.pitch,m.storey
        def at(s,t,z):
            return e[0]*(u+s)+n[0]*(c+t),e[1]*(u+s)+n[1]*(c+t),z
        b=self.batch(at(w*.5,q*.5,0)[1])
        start=len(b.vs)
        super()._house(e,n,u,c,bays,deep,floors,m,style)
        # Only the fronts that the viewer sees.
        if m.k>2 or len(b.vs)==start or n[1]<.2 or floors<4:
            return
        lo,hi=b.vs[start][2]+2.55*h,b.vs[start+2][2]-.22*h
        for i in ((0,bays-1) if bays<5 else (1,bays-2)):
            s,t,o=(i+.06)*m.pitch,(i+.94)*m.pitch,-.24*h
            b.face([at(s,o,lo),at(t,o,lo),at(t,o,hi),at(s,o,hi)],miradores[m.k])
            b.face([at(s,0,lo),at(s,o,lo),at(s,o,hi),at(s,0,hi)],frames)
            b.face([at(t,o,lo),at(t,0,lo),at(t,0,hi),at(t,o,hi)],frames)
            b.face([at(s,o,hi),at(t,o,hi),at(t,0,hi+.12*h),at(s,0,hi+.12*h)],frames)


town=Zabalgunea('Zabalgunea',1876,start=-6.,near=20.,far=104.,top=.4,level=2.7,turn=angle,shrink=.42,
                cell=(12.2,10.),storey=.7,pitch=.5,street=.75,warp=.1,haze=(.02,.31),sky=.08)
frames=bd._matter('f6f1e6',town.haze,town.sky,shade=.9)
miradores=[bd.facade('f6f1e6',.5*.8**k,.7*.8**k,pane=(.84,.74),frame='fdfaf2',lit=.4,haze=town.haze,sky=town.sky)
           for k in range(3)]


def stand(name,parts,u,top,turn=0.,*,scale=1.,**look):
    """Set a monument at a place in the frame, as small as the houses round it."""
    x,d=town.spot(u,top)
    town.put(parts,x,d,turn,name=name,scale=scale*town.size(d),**look)
    return x,d


def openings(p,w,l,rows,n,m,size,mats=('smoke','cool','honey'),sides=(0,1,3),pointed=False):
    for a in sides:
        span,out,count=(w,l*.5,n) if a%2==0 else (l,w*.5,m)
        for j,z in enumerate(rows):
            for i in range(count):
                bd._pane(p,0,0,a*pi*.5,out+.014,((i+.5)/count-.5)*span,z,*size,mats[(3*i+5*j+a)%len(mats)],pointed,3)


def carlton():
    """Hotel Carlton on Plaza Moyua: cream stone, a round corner on both sides and a slate mansard."""
    p=city_parts()
    wall=bd.facade('f3e7cd',.42,.7,pane=(.5,.62),frame='fffaf0',lit=.5)
    p.block(0,0,2.35,4.4,3.6,4.7,wall)
    for z in (.84,3.9,4.7):
        p.block(0,0,z,4.56,3.76,.1,'f7eeda')
    frieze(p,0,0,[(4.75,4.5,3.7),(5.5,3.5,2.7),(5.7,2.2,1.6)],'6c6e78')
    for s in (-1,1):
        lathe(p,2.15*s,-1.7,[(0,.66),(4.8,.66)],wall,12)
        lathe(p,2.15*s,-1.7,[(4.8,.74),(5.1,.72),(5.7,.56),(6.1,.2),(6.5,.03)],'6c6e78',12)
    for i in range(3):
        p.block(.9*(i-1),-1.72,5.12,.36,.3,.5,'f7eeda')
    return p


def chavarri():
    """Palacio Chávarri, a merchant's house in Flemish style with stepped gables."""
    p=city_parts()
    wall,trim,slate_='c98a6d','f0dfc2','5f626e'
    p.block(0,0,1.35,4.6,3.6,2.7,wall)
    for z in (.72,1.62,2.68):
        p.block(0,0,z,4.7,3.7,.09,trim)
    frieze(p,0,0,[(2.7,4.8,3.8),(4.2,2.6,.1)],slate_)
    for x,w in ((-1.5,1.2),(.1,1.5),(1.6,1.1)):
        polygon(p,[(x-w*.5,2.6),(x+w*.5,2.6),(x+w*.5,3.),(x+w*.34,3.),(x+w*.34,3.35),(x+w*.18,3.35),(x+w*.18,3.7),
                   (x-w*.18,3.7),(x-w*.18,3.35),(x-w*.34,3.35),(x-w*.34,3.),(x-w*.5,3.)],-1.86,.3,wall)
        bd._pane(p,x,0,0,1.87,0,2.75,.3,.5,'honey',steps=3)
    openings(p,4.6,3.6,(.14,.84,1.76),6,4,(.36,.56))
    lathe(p,2.3,-1.8,[(0,.42),(3.2,.42)],wall,8)
    lathe(p,2.3,-1.8,[(3.2,.5),(4.6,.02)],slate_,8)
    return p


def alhondiga():
    """Azkuna Zentroa, the wine store of 1909: brick over white arches, a small turret on every corner."""
    p=city_parts()
    w,l=8.4,5.6
    p.block(0,0,.5,w,l,1.,'efe4d0')
    p.block(0,0,1.6,w-.1,l-.1,1.4,'b9674b')
    for z in (1.,2.3):
        p.block(0,0,z,w+.1,l+.1,.12,'f3e9d6')
    openings(p,w,l,(.05,),11,7,(.46,.8))
    openings(p,w-.1,l-.1,(1.12,),11,7,(.42,.86))
    p.block(0,0,2.42,w-1.2,l-1.2,.3,'8f8f90')
    for a in (-1,1):
        for b in (-1,1):
            x,y=a*(w*.5-.3),b*(l*.5-.3)
            bd._square(p,x,y,[(0,1.1),(3.,1.1),(3.,1.22),(3.14,1.22)],'f0e6d3')
            for k in (0,1,3):
                bd._pane(p,x,y,k*pi*.5,.56,0,1.9,.4,.8,'b9674b',steps=3)
            lathe(p,x,y,[(3.14,.72),(3.5,.62),(3.8,.3),(4.2,.03)],'8a5b49',8)
    return p


def san_mames():
    """A bowl clad in twisted white fins, with red seats round the pitch."""
    p=city_parts()
    a,b,n=6.6,5.3,60
    def oval(t,k):
        c,s=cos(t),sin(t)
        return a*k*abs(c)**.72*(1 if c>0 else -1),b*k*abs(s)**.72*(1 if s>0 else -1)
    def ring(k,z):
        return [(*oval(tau*i/n,k),z) for i in range(n)]
    rings(p,[ring(.93,0),ring(.93,.9)],'smoke',caps=False)
    rings(p,[ring(.95,.9),ring(.955,3.9)],'8d9197',caps=False)
    for i in range(n):
        t,s=tau*i/n,tau*(i+.96)/n
        p.face([(*oval(t,.965),.8),(*oval(s,1.045),.9),(*oval(s,1.03),4.),(*oval(t,1.0),3.9)],'fbfaf6')
    rings(p,[ring(1.02,3.95),ring(.97,4.15),ring(.6,4.45),ring(.6,4.3)],'eceae6',caps=False)
    rings(p,[ring(.62,4.3),ring(.44,.7)],'b3202b',caps=False)
    p.face([(*oval(tau*i/n,.46),.72) for i in range(n)],'5f9a48')
    return p


x,d=town.spot(5.35,.438)
moyua=(x,d,4.8,4.3)


def plaza_moyua():
    """Lawns, flower beds and the fountain of the oval where eight streets meet."""
    p=city_parts()
    x,d,a,b=moyua
    def ring(k,z,n=36):
        return [(x+a*k*cos(tau*i/n),d+b*k*sin(tau*i/n),town.ground(x+a*k*cos(tau*i/n),d+b*k*sin(tau*i/n))+z) for i in range(n)]
    for k,z,m in ((1.,.05,'d6c3a6'),(.88,.09,'86a052'),(.62,.12,'d6c3a6'),(.5,.15,'86a052'),(.36,.18,'c8505a'),(.27,.2,'e8c25a')):
        p.face(ring(k,z),m)
    z=town.ground(x,d)
    lathe(p,x,d,[(z,.85),(z+.42,.85),(z+.42,.75),(z+.34,.74)],'e9dcc2',14)
    lathe(p,x,d,[(z+.35,.12),(z+1.,.1),(z+1.,.42),(z+1.08,.44)],'e9dcc2',10)
    lathe(p,x,d,[(z+1.05,.22),(z+1.9,.03)],'d8ecf2',8)
    town.reserve(x,d,2*a+.4,2*b+.4)
    for i in range(16):
        t=tau*(i+.5)/16
        if i%4:
            town.tree(x+1.12*a*cos(t),d+1.12*b*sin(t),.62)
        else:
            town.spark(x+1.05*a*cos(t),d+1.05*b*sin(t))
    bd.put(p,'Plaza Moyua',0,0,0,haze=town.air(d),sky=town.sky)


# Begoña and Santutxu on the left, the slopes below Arraiz on the right.
town.hill(-37,73,16,3.1,12)
town.hill(44,88,20,2.8,15)
stand('Torre Bizkaia',bd.skyscraper(10.4,3.,1.9,style='ribbon',tone='7b6052',pitch=.3,storey=.4,lit=.45),-7.45,.43,angle+.1,haze=.1)
stand('Santiago',bd.church(8.6,1,wall='e3cfae',trim='f1e3c8',roof='redtile',cap='d8ccb8',head='needle',nave=.7,slim=.85),
      -2.3,.432,1.1,flood=.35,haze=.1)
stand('San Antón',bd.church(5.2,1,wall='e4cfa6',roof='redtile',cap='8b8e92',head='tiers',nave=.7),-12.6,.43,-.8,flood=.3)
begona=stand('Begoñako basilika',bd.church(9.,1,wall='ead9b7',trim='fff4dc',roof='redtile',cap='cdbb98',head='crown',nave=.75,slim=1.05),
      -17.4,.3945,.7,flood=.4,haze=.14)
x,d=stand('San Mamés',san_mames(),18.3,.445,-.25,scale=1.12,flood=.55,haze=.04)
town.reserve(x-1.2,d-9.4,14,5.4,angle)
for i in range(22):
    town.tree(x-1.2+6.6*(i/11-1)+.4*(i%2),d-9.6-.44*6.6*(i/11-1)+1.9*(i%3-1),.62)
stand('Azkuna Zentroa',alhondiga(),13.1,.43,angle+.02,flood=.2)
town.reserve(*site(bridge,25.5),4.8,19,angle)
town.reserve(*site(-28.,10.),10,2.6,angle)
town.reserve(9.8,24.5,7.6,17.)
plaza_moyua()
x,d,a,b=moyua
town.put(carlton(),x-1.3,d+b+2.8,.1,name='Hotel Carlton',scale=.86,flood=.15)
stand('Palacio Chávarri',chavarri(),10.3,.441,-.2,scale=1.1,flood=.2)
town.avenue([(10.2,17),(10.4,26),(x,d-b)],2.3)
town.avenue([(x+1.6,d+b),(12.2,58),(12.9,76),(13.4,100)],1.9)
town.avenue([(x+q*cos(angle),d+q*sin(angle)) for q in (-60,-6,6,60)],2.1)
town.avenue([site(bridge,33),site(bridge,52),site(bridge,80)],1.9)
order=Random(1300)


def zone(x,d):
    if hypot(x-begona[0],d-begona[1])<12:
        return order.choice(('villas','copse','park'))
    if town.ground(x,d)-town.base(d)>.7:
        return order.choice(('villas','villas','estate','quarter','copse'))
    if d<74:
        return 'old' if x<-14 and d>46 else order.choice(('quarter',)*8+('park',))
    return order.choice(('quarter','estate','villas','quarter','park'))


town.fill(kinds=zone,where=inland,fit=True,walls=('f3e4c4','ead0a4','dcb98a','f1ecdf','cf936f','dfccb2','c17f63'),
          roofs=('ab5a3f','984c38','b8674a','7f5c4e','8d8985'),floors=(5,6,6,7),roof=('hip','hip','mansard','flat'),
          old=('gable','hip','gable'),rise=.24,lit=.42,glow=.9,lamps=4,slabs=(6,7,8,10),leafy=1.,paving='a99c92',lawn='7d9455')
town.stats()

foot=.3988


def mendia(name,tops,d,make=bd.hills,**look):
    return make(name,[(u,(foot-t)*lens.rise) for u,t in tops],d=d,foot=foot,detail=.7,**look)


mendia('Anboto eta Mugarra',((-31,.352),(-24,.347),(-22,.341),(-20.6,.3385),(-19.6,.342),(-18.9,.339),(-18,.332),(-17.4,.337),
       (-16.8,.3335),(-16.1,.34),(-15,.343),(-14.1,.338),(-13.2,.345),(-11.6,.352),(-9,.362),(-6.6,.374),(-4,.386),(31,foot)),
       206.,bd.mountains,haze=.38,sky=.14,rugged=1.,treeline=.35,rock=('a39d9c','77747c'),seed=4)
mendia('Gorbeia',((-31,foot),(-10,.391),(-7.4,.381),(-5.4,.372),(-4.,.3625),(-3.1,.3555),(-2.2,.3515),(-1.4,.3505),(-.6,.3522),(.4,.3575),
       (1.8,.366),(3.4,.374),(5,.381),(8,.389),(31,foot)),192.,bd.mountains,haze=.3,sky=.1,rugged=.55,snow=1.5,treeline=.62,
       rock=('8f8886','66626c'),seed=6)
mendia('Mandoia eta Upo',((-31,foot),(-3,.39),(0,.382),(2.4,.377),(4.2,.3745),(5.6,.3762),(7.2,.3735),(9,.374),(11,.38),(31,foot)),178.,
       haze=.33,sky=.12,seed=7,woods=('4c6a62','7f9470'))
mendia('Ganekogorta',((-31,foot),(8,foot),(10,.374),(12,.358),(14,.345),(15.8,.3345),(17.4,.3265),(18.6,.3235),(20,.3255),(22,.3215),
       (25,.329),(31,.34)),170.,bd.mountains,haze=.31,sky=.1,rugged=.45,treeline=.8,cover=('4d6a5f','7d8f66'),seed=9)
pagasarri=mendia('Pagasarri',((-31,foot),(1.5,foot),(3.6,.392),(5.,.3845),(6.,.3745),(6.8,.365),(7.6,.356),(8.5,.3475),(9.5,.342),
       (10.6,.34),(11.8,.3425),(13.4,.3385),(15,.3425),(17,.35),(20,.36),(31,.372)),150.,haze=.2,seed=12,
       woods=('3a5946','7c8f58'),lights=(24,5.,20.))
mendia('Malmasín',((-31,foot),(-13.2,.396),(-11,.383),(-9.2,.367),(-8.1,.3595),(-7.1,.3645),(-6,.376),(-4.9,.387),(-3.4,.396),(31,foot)),
       138.,haze=.18,seed=15,woods=('3f5e4a','83945a'))
mendia('Arnotegi',((-31,.334),(-26,.33),(-22.5,.334),(-19.5,.342),(-16.5,.3525),(-13.6,.3615),(-11,.3695),(-8.8,.3755),(-6.6,.3805),
       (-4.4,.382),(-2.2,.379),(-.2,.373),(1.6,.3695),(3.2,.373),(4.8,.3795),(6.4,.381),(8,.377),(9.8,.3705),(11.6,.365),(13.4,.362),
       (15.4,.3635),(17.6,.357),(20,.348),(23,.341),(31,.337)),122.,haze=.1,seed=18,woods=('2f4d37','6f894a'),lights=(130,-23.,23.))
for u,h in ((8.9,1.5),(9.6,2.3),(10.4,1.5)):
    bd.put(bd.tv_tower(h,lattice=True,pods=0),'Pagasarri • antena',*pagasarri.crest(u),haze=.2,paint=True)


# Upstream the white bow of the Zubizuri, downstream the rusty hull of the Euskalduna hall
# and the red crane Carola, where the shipyards were.
b=city_parts()
u,ends,m=-27.6,(-30.4,-7.9),26
def walkway(t,side,out=0.):
    # Deck and bow lean away from each other in plan.
    return u+side*2.3*sin(pi*t)+out,ends[0]+(ends[1]-ends[0])*t
def level(t):
    return .75+1.15*sin(pi*t)
bow=[(*walkway(i/m,-.42),.7+4.5*sin(pi*i/m)) for i in range(m+1)]
for i in range(m):
    t,o=i/m,(i+1)/m
    floor=[(*walkway(q,1,k),level(q)) for q,k in ((t,-.62),(t,.62),(o,.62),(o,-.62))]
    b.face(floor,'cfe3dc')
    for k,lo,hi,mat in ((-.62,-.16,.02,white),(.62,-.16,.02,white),(-.6,.3,.34,'e9f0ee'),(.6,.3,.34,'e9f0ee')):
        x,y,c,e=*walkway(t,1,k),*walkway(o,1,k)
        b.add([(x,y,level(t)+lo),(c,e,level(o)+lo),(c,e,level(o)+hi),(x,y,level(t)+hi)],[(0,1,2,3),(3,2,1,0)],mat)
    b.tube(bow[i],bow[i+1],.085,white,n=6)
    if 1<i<m-1:
        for k in (-.6,.6):
            b.tube(bow[i],(*walkway(t,1,k),level(t)),.014,'f4f4f0',n=3)
for v,w in ((ends[0]-.5,2.6),(ends[1]+.35,2.2)):
    b.block(u,v,.42,w,1.5,.72,'e7e2d6')
place(b,'Zubizuri')

b=city_parts()
steel,joint='a5593a','7f412b'
polygon(b,[(-4.9,0),(4.7,0),(5.3,5.4),(3.1,6.1),(-3.7,4.5),(-5.1,2.5)],-1.9,3.9,steel)
for i in range(1,8):
    x=-4.9+1.24*i
    b.tube((x-.08,-1.92,.5),(x+.06,-1.92,4.35+.2*i),.028,joint,n=4)
for i in range(4):
    b.block(-.1,-1.93,1.3+.92*i,8.9+.12*i,.05,.045,joint)
b.block(-.5,-2.5,.78,7.4,1.3,1.56,glass)
b.block(-.5,-2.5,1.6,7.8,1.6,.12,white)
for i in range(9):
    b.block(-3.8+.83*i,-3.17,.78,.07,.05,1.5,white)
    if i%3:
        b.block(-3.4+.83*i,-3.16,.7,.5,.03,.9,warm)
for x,z,w in ((-2.7,2.5,1.5),(1.2,3.6,2.1),(3.4,2.3,.9)):
    b.block(x,-1.93,z,w,.06,.42,warm)
place(b,'Euskalduna',34.3,3.3,2.379,.04)
crane=bd.crane(7.4,'slewing',tone='cf3128')
place(crane,'Carola',26.95,-4.75,.55,.5)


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


# Pintxo bars tucked below the bay windows along the two terraces.
group('19  •  Begiratokiak')
g.getrandbits(32*3016)   # what the old streets of the near bank drew, so that the far bank stays as it was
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
        if s<0 or j<2:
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

# On a wide orbit the far bank remains built up beyond the cafes.
g.getrandbits(32*3064)
outside=District('Moyua',1932,.172)
for s in [-1,1]:
    for j in range(4):
        x=s*(41.428+j*4.824)
        outside.house(*site(x,3.133),2.379,4.618,4.031,rnd(3.636,5.697),5,pick(walls),
                      pick([roof,tile,lead]),angle+.047,style='hip',bays=5,roof_detail=True)
        city_tree(*site(x-1.106,-.371),2.379,rnd(2.111,3.127),1.288,twigs=False)


# Steps between the high street along Campo Volantín and the riverside
# greenway are real openings in the front retaining wall.
group('20  •  Campo Volantín')
near=-30.193
low=.533
lawn='Belarra'
grid_mesh('Road bed',108,8,lambda i,j:xyz(*site(-117+i*2.684,near-12.119+1.731*j),low),paving)
foot=-62.7                                               # here the level ground ends and the slope begins
grid_mesh('Road bed',70,12,lambda i,j:xyz(*site(-112+i*3.4,foot+(near-4.112-foot)*j/12),high),lawn)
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
# Terrace gardens and the avenue beyond, with its lamps and traffic.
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
    for i in range(1,19,2):
        city_lamp(*site(-5.38+3.226*i,-44.53+2.629*s),high+.1025,1.639,'modern',power=1.382,rot=angle)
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
# The row along the avenue. Behind it the town ends.
for u,w,n,wall,cover,trim in ((0.,5.1,4,brick,tile,stone),(5.5,5.1,3,rust,lead,ivory),(10.6,4.63,4,ivory,tile,stone),
                              (38.,4.93,4,white,roof,stone),(43.6,5.39,4,ochre,tile,ivory),(49.5,5.49,3,buff,tile,white),
                              (54.9,4.92,3,rust,roof,ivory),(60.5,5.29,3,ivory,tile,stone),(66.6,6.07,4,ochre,tile,white),(72.9,5.87,4,white,lead,stone)):
    city_house(*site(u,-52.67),high,w,5.413,n*rnd(.79,.93),wall,'hip',angle,floors=n,bays=5,roof_mat=cover,
               roof_h=rnd(.72,1.2),trim_mat=trim,balconies=True,dormers=True,detail=1,slate_dormers=True)


group('21  •  Kaleak eta lorategiak')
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


# The square holds a shallow fountain and beds of flowers.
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


# The slope of Artxanda climbs from the edge of the town towards the viewer, most of all
# at both sides. So the middle keeps an open view of the museum.
group('22  •  Artxanda')
for name,hi,lo,scale,bump in [
        ('Larrea','a4bd5d','6d8c40',(.33,.47,.6),.12),('Lorategia','a6b75d','6e8e3d',(2.2,3.1,2.),.12),
        ('Legarra','e2cda6','c2a67c',(3.1,2.7,4.),.03),('Harlauza','dccbb2','b9a68c',(2.3,3.9,2.),.015),
        ('Balastoa','b9ad9e','877b6f',(8.,9.,5.),.05),('Lur landua','8f6a48','64482f',(3.1,9.,2.),.04),
        ('Harri lehorra','d3c3a8','988871',(2.1,2.7,2.),.03),('Zura','8c5f3c','5f3d26',(2.,7.,2.),.012)]:
    surface(name,hi,.89,texture=(lo,scale,bump))
surface('Aparra','c3d2d4',.31,.04)
trackfoot,trackhead=(-2.6,-71.8,2.78),(-11.,-124.2,9.9)    # the funicular runs dead straight between these
trackrun=hypot(trackhead[0]-trackfoot[0],trackhead[1]-trackfoot[1])
climb=(trackhead[2]-trackfoot[2])/trackrun
uphill=atan2(trackhead[1]-trackfoot[1],trackhead[0]-trackfoot[0])
passing=38.8                                              # the middle of the passing place, metres from the station
balcony=(3.7,-101.4,4.72)                                  # the terrace with the railing
farm=(17.2,-91.6,3.75,-.3)                                 # x, d, z and turn of the farmhouse
LEVEL=((*balcony[:2],6.6,3.9,balcony[2]-.05),(farm[0]-.4,farm[1]-.6,5.2,4.4,farm[2]-.03))


def smooth(t):
    t=min(1.,max(0.,t))
    return t*t*(3-2*t)


def on_track(s,w=0.,h=0.):
    """A point s metres up the line and w metres to its left, with h above the formation."""
    return (*plane(*trackfoot[:2],uphill,s,w),trackfoot[2]+climb*max(0.,s)+h)


def malda(x,d):
    """Height of the ground."""
    X,D=x-centre[0],d-centre[1]
    v=-sin(angle)*X+cos(angle)*D
    z=high+smooth((foot-v)/46.)*(2.5+3.4*smooth((x-6.)/16.))
    X,D=x-trackfoot[0],d-trackfoot[1]
    s,w=cos(uphill)*X+sin(uphill)*D,-sin(uphill)*X+cos(uphill)*D
    # The meadow on the left climbs with the funicular and arches a little beyond it.
    left=trackfoot[2]-.13+climb*max(0.,s)+.9*smooth((-w-4.)/8.)*smooth(s/18.)
    z+=(left-z)*smooth((9.6-w)/7.5)*smooth((foot-v)/5.)
    for u,v,a,b,h in LEVEL:
        k=smooth((1.45-hypot((x-u)/a,(d-v)/b))/.45)
        z+=(h-z)*k
    return z


def pausoak(lo,hi,step,a,b,fine):
    """Grid lines, closer together between a and b."""
    out=[lo]
    while out[-1]<hi:
        out.append(out[-1]+(fine if a<=out[-1]<b else step))
    return out


us,vs=pausoak(-64.,128.,3.2,-18.,84.,1.),pausoak(-152.,foot-1.,3.2,-134.,foot,.92)+[foot]
def belardi(i,j):
    x,d=site(us[i],vs[j])
    return xyz(x,d,malda(x,d))
grid_mesh('Field',len(us)-1,len(vs)-1,belardi,'Larrea')
beteta=[]                                                  # trodden or built ground: x, d, radius


def libre(x,d,r):
    return all(hypot(x-u,d-v)>r+s for u,v,s in beteta)


def kurba(points,n=9):
    """A smooth line through the given points."""
    ps=[points[0],*points,points[-1]]
    out=[]
    for p,q,r,s in zip(ps,ps[1:],ps[2:],ps[3:]):
        for k in range(n):
            t=k/n
            out.append(tuple(.5*(2*q[i]+(r[i]-p[i])*t+(2*p[i]-5*q[i]+4*r[i]-s[i])*t*t
                                 +(3*q[i]-p[i]-3*r[i]+s[i])*t**3) for i in (0,1)))
    return out+[points[-1]]


def norabide(line,i):
    """Bearing of a line at its point i."""
    (x,d),(X,D)=line[max(0,i-1)],line[min(len(line)-1,i+1)]
    return atan2(D-d,X-x)


def zerrenda(line,lo,hi,h,m,name='Ground cover • bidea',wobble=0.):
    """A strip along a line on the ground, lo and hi metres to its left."""
    def point(i,j):
        w=lo+(hi-lo)*j/2
        x,d=plane(*line[i],norabide(line,i),0,w*(1+wobble*sin(i*.9+j)))
        return xyz(x,d,malda(x,d)+h)
    grid_mesh(name,len(line)-1,2,point,m)


def bidea(points,w,h,m='Legarra'):
    """A path over the slope. Returns its line for the walkers."""
    line=kurba(points)
    zerrenda(line,-w/2,w/2,h,m,wobble=.06)
    beteta.extend((x,d,.5*w) for x,d in line)
    return line


def orbana(x,d,a0,b0,turn,k,h,m,name='Ground cover • belarra',uneven=1.):
    """An irregular patch that follows the ground."""
    ring=[]
    for i in range(36):
        t=i*tau/36
        r=1+uneven*(.12*sin(3*t+k)+.08*sin(5*t+2.1*k))
        ring.append(plane(x,d,turn,a0*r*cos(t),b0*r*sin(t)))
    def point(i,j):
        p=ring[-i%36]
        u,v=x+(p[0]-x)*(.02+.98*j/4),d+(p[1]-d)*(.02+.98*j/4)
        return xyz(u,v,malda(u,v)+h)
    grid_mesh(name,36,4,point,m)


# The path leads from the square to the terrace and on to the lower edge of the picture.
main=bidea([(6.9,-68.4),(5.4,-73.4),(5.9,-79.4),(8.9,-85.2),(9.9,-91.),(9.8,-96.6),(10.3,-102.),(11.,-108.),(9.8,-115.),(7.6,-122.),(6.2,-132.)],1.75,.034)
track=bidea([(9.2,-87.6),(11.4,-90.3),(14.,-93.4),(15.2,-95.6),(18.4,-96.6),(23.6,-95.6),(30.,-92.4)],1.35,.029)
shepherd=bidea([(-4.6,-66.8),(-8.,-69.4),(-12.6,-74.),(-16.6,-81.6),(-17.2,-90.4),(-15.2,-98.),(-15.2,-105.),(-17.4,-114.),(-19.4,-124.),(-20.,-134.)],.8,.026)

group('23  •  Jendea')
folk=Random(1915)                                          # the year the funicular opened
SKIN=['a36643','c1845a','ebad87','875644','dca07a','e9b592']
HAIR=['49342a','322a23','c9a279','6b4a30','8f8a84','2b2320','a8542f']
SHIRT=['c8402f','fff4da','456981','9c1323','efbb68','6fa3a8','e9e4da','d2603f','3e7d68','f0d9a8','7d5a8c','e58a9a','2f3f5e','fffaf0']
LEGS=['293445','443b3a','4a595f','594236','c9bda4','5b7a94','e4dccb']
RUGS=[('c8402f','f4e6cf'),('3f7f96','f2ead6'),('e9b44c','fff3da'),('6a8f4f','f4ecd2'),('b65a7a','f6e2d8'),('41547c','e8dfcf')]
PAINT=['c8402f','3f7f96','2b2d33','e9b44c','3e7d68','d9612e','456981','9c1323','e9e4da']
# Legs, trunk and arms in units of the body's height, looking along u.
POSE={
    'stand':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.04,.165,.47)]),
    'walk':([(0,.04,.48),(.13,.045,0)],(0,.46,.01,.81),[(0,.13,.79),(.1,.16,.49)]),
    'point':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.17,.12,.6)]),
    'hands':([(0,.05,.48),(.02,.06,0)],(0,.46,.01,.81),[(0,.13,.79),(.05,.36,.62)]),
    'lean':([(-.07,.045,.47),(-.1,.055,0)],(-.06,.46,.05,.8),[(.05,.13,.77),(.21,.14,.59)]),
    'sit':([(0,.06,.06),(.24,.08,.2),(.41,.08,.02)],(0,.02,-.06,.39),[(-.05,.13,.37),(.14,.13,.17)]),
    'chair':([(0,.06,.27),(.25,.07,.27),(.26,.07,0)],(0,.25,-.03,.62),[(-.02,.13,.6),(.16,.12,.33)]),
    'edge':([(0,.06,.06),(.25,.07,.06),(.29,.07,-.19)],(0,.02,-.04,.39),[(-.04,.13,.37),(-.15,.16,.02)]),
    'lie':([(0,.05,.05),(.46,.06,.04)],(0,.05,-.36,.07),[(-.33,.13,.07),(-.08,.18,.04)]),
    'row':([(0,.05,.05),(.32,.05,.1)],(-.02,0,-.1,.36),[(-.08,.12,.34),(.2,.1,.24)]),
    'ride':([(-.13,.05,.53),(.07,.06,.4),(-.02,.06,.13)],(-.14,.5,.04,.83),[(.02,.13,.8),(.21,.12,.57)])}


class Local(city_parts):
    """Local axes inside a shared set of parts."""
    def __init__(self,into,x=0.,d=0.,z=0.,a=0.,k=1.):
        super().__init__()
        self.into,self.o,self.k=into,(x,d,z),k
        self.c,self.s=cos(a)*k,sin(a)*k

    def at(self,u,v,w=0.):
        x,d,z=self.o
        p=x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w
        return self.into.at(*p) if isinstance(self.into,Local) else p

    def add(self,vs,fs,m):
        x,d,z=self.o
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def person(f,u,v,w=0.,a=0.,pose='stand',h=.43,top=None,legs=None,beret=None):
    g=Local(f,u,v,w,a,h*folk.uniform(.93,1.07))
    limbs,(x0,z0,x1,z1),(p,q)=POSE[pose]
    top,legs,skin=top or folk.choice(SHIRT),legs or folk.choice(LEGS),folk.choice(SKIN)
    for s in (-1,1):
        k=s if pose=='walk' else 1
        for i,j in zip(limbs,limbs[1:]):
            g.tube((i[0]*k,i[1]*s,i[2]),(j[0]*k,j[1]*s,j[2]),.044,legs,n=4)
        g.tube((p[0],p[1]*s,p[2]),(q[0]*(-k if pose=='walk' else 1),q[1]*s,q[2]),.03,skin,n=3)
    t=Vector((x1-x0,0,z1-z0)).normalized()
    e=Vector((x1,0,z1))
    g.tube((x0,0,z0),e,.1,top,.122,n=6)
    g.tube(e+t*.01,e+t*.15,.06,skin,.075,n=5)
    if beret:
        g.tube(e+t*.15,e+t*.185,.11,beret,.08,n=7)
    else:
        g.tube(e+t*.125,e+t*.2,.084,folk.choice(HAIR),.05,n=5)


def child(f,u,v,w=0.,a=0.,pose='stand'):
    person(f,u,v,w,a,pose,folk.uniform(.24,.31))


def picnic(f,u,v,w=0.,a=0.,count=3,children=0):
    """People on a rug in the grass, most of them looking over the city."""
    g=Local(f,u,v,w,a,1.1)
    m,s=folk.choice(RUGS)
    g.block(0,0,.012,.64,.52,.036,m)
    for i in (-1,0,1):
        g.block(.19*i,0,.031,.05,.5,.008,s)
    for i,(x,y) in enumerate([(-.19,.02),(.17,.08),(0,-.2),(-.4,-.24),(.44,-.14)][:count]):
        person(g,x,y,.03,pi/2-a+folk.uniform(-.9,.9),'lie' if i==1 and folk.random()<.4 else 'sit',.4)
    for i in range(children):
        child(g,.52+.2*i,.12-.3*i,0,folk.uniform(0,tau),folk.choice(['sit','stand']))
    g.block(.02,.13,.065,.1,.07,.07,'a9743f')


def dog(f,u,v,w=0.,a=0.,m='8a5a34',k=.19):
    g=Local(f,u,v,w,a,k)
    g.tube((-.4,0,.5),(.35,0,.56),.16,m,.18,n=6)
    for x in (-.32,.27):
        for y in (-.09,.09):
            g.tube((x,y,.48),(x+.02,y,0),.055,m,.04,n=3)
    g.tube((.34,0,.68),(.72,0,.76),.14,m,.07,n=5)
    g.tube((-.42,0,.6),(-.72,0,.86),.045,m,.02,n=3)


def sunshade(f,u,v,w,r,h,m,s=None):
    f.vertical(u,v,w,w+h,.014,'e9e2d2',n=5)
    ring=[(u+r*cos(k*tau/8),v+r*sin(k*tau/8)) for k in range(9)]
    for k in range(8):
        p,q=ring[k],ring[k+1]
        c=m if k%2 else s or m
        f.face([(*p,w+h-.3*r),(*q,w+h-.3*r),(u,v,w+h+.02)],c)
        f.face([(*p,w+h-.3*r-.05),(*q,w+h-.3*r-.05),(*q,w+h-.3*r),(*p,w+h-.3*r)],c)


def table(f,u,v,w,count=3,a=0.):
    """A round table with chairs and guests."""
    f.vertical(u,v,w,w+.18,.017,rail,n=5)
    f.vertical(u,v,w+.175,w+.19,.15,'fbf3e2',n=9)
    f.vertical(u+.03,v-.03,w+.19,w+.24,.018,'b3261f',.022,n=5)
    for k in range(4):
        t=a+k*pi/2
        g=Local(f,u+.27*cos(t),v+.27*sin(t),w,t+pi)
        g.block(-.01,0,.098,.12,.13,.014,'Zura')
        g.block(-.07,0,.18,.014,.13,.085,'Zura')
        for i in (-.05,.035):
            for j in (-.05,.05):
                g.tube((i,j,.092),(i,j,0),.008,rail,n=3)
        if k<count:
            person(g,-.02,0,0,folk.uniform(-.2,.2),'chair')


def bench(f,u,v,w,a,count=2,l=.76):
    """A park bench looking along +u."""
    g=Local(f,u,v,w,a)
    g.block(0,0,.1,.14,l,.02,'ae7547')
    g.block(-.08,0,.19,.02,l,.08,'995527')
    for s in (-1,1):
        g.block(-.02,.4*l*s,.045,.13,.026,.09,rail)
    for k in range(count):
        person(g,-.01,(k-(count-1)/2)*.24+.03,0,folk.uniform(-.3,.3),'chair')


def bicycle(f,u,v,w,a,m,rider=True):
    g=Local(f,u,v,w,a,.39)
    for x in (-.3,.3):
        archivolt(g,x,-.01,.2,.15,.15,.034,.02,'2b2d33',9,0,tau)
    for p,q in [((-.3,0,.2),(-.04,0,.18)),((-.04,0,.18),(-.14,0,.5)),((-.04,0,.18),(.23,0,.47)),
                ((-.13,0,.45),(.23,0,.47)),((.3,0,.2),(.2,0,.57)),((.2,-.12,.57),(.2,.12,.57))]:
        g.tube(p,q,.02,m,n=4)
    g.block(-.15,0,.51,.13,.07,.03,'2b2d33')
    if rider:
        person(f,u,v,w,a,'ride')


def bulbs(f,p,q,count,sag):
    """A string of bulbs that glow at night."""
    def at(t):
        x,d,z=(i+(j-i)*t for i,j in zip(p,q))
        return x,d,z-4*sag*t*(1-t)
    for k in range(count):
        now=at(k/count)
        f.tube(now,at((k+1)/count),.006,rail,n=3)
        if k:
            lathe(f,*now[:2],[(now[2]-.055,.011),(now[2]-.029,.029),(now[2]-.005,.011)],bulb,5)


def lantern(x,d,z,h=1.45,power=0.):
    """A globe on an iron post."""
    b=city_parts()
    lathe(b,0,0,[(0,.055*h),(.06*h,.05*h),(.07*h,.03*h),(.2*h,.024*h),(.22*h,.016*h),(.77*h,.013*h),(.785*h,.05*h),(.8*h,.05*h)],rail,6)
    lathe(b,0,0,[(.795*h,.04*h),(.83*h,.082*h),(.892*h,.1*h),(.955*h,.08*h),(.99*h,.03*h)],'opal',9)
    b.draw('Artxanda • argia',x,d,z)
    if power:
        lamp('Artxanda',xyz(x,d,z+.82*h),power,h*.123,'ffc57f')


def dry_wall(points,h=.34,w=.2):
    """A wall of field stones, laid without mortar and never quite even."""
    b=city_parts()
    for (x,d),(X,D) in zip(points,points[1:]):
        l=hypot(X-x,D-d)
        n=max(1,round(l/.34))
        a=atan2(D-d,X-x)
        for k in range(n):
            for j in range(3):
                t=(k+.5+(.25 if j%2 else -.25)*(0<k<n-1))/n
                u,v=x+(X-x)*t,d+(D-d)*t
                g=Local(b,u,v,malda(u,v)-.06,a+folk.uniform(-.05,.05))
                g.block(0,0,(j+.5)*(h+.06)/3,l/n*folk.uniform(.93,1.06),w*(1.12-.12*j)*folk.uniform(.9,1.12),(h+.06)/3*folk.uniform(.96,1.12),
                        ('Harri lehorra','c4b59b','d9cbb2','Harri lehorra','b3a58e')[folk.randrange(5)])
        beteta.extend((x+(X-x)*k/n,d+(D-d)*k/n,.2) for k in range(n+1))
    b.draw('Harresia',0,0,0)


# Trees of the near bank: a spray of small leaves at the end of every branch, the
# light ones on top. The last tints are blossoms and fruit.
LEAF=['4c7633','6a983f','8eb64e','b2cc60','cfdc7e','64914a','8fb35c','b4cd6e','d3de8c','5c8a3e','7ea848','a3bf57','c4d272',
      'd8432f','f0a03a','f8efd8','6f86d6','e98aa6','f4cf4e','c9354a','9db7ea']


def leaf_material(tone):
    """Leaves of the near trees let more of the low sun through."""
    m=foliage('Artxanda • '+tone,tone)
    for node in m.node_tree.nodes:
        if node.type=='MIX_SHADER':
            node.inputs[0].default_value=.47
    return m


crowns=Batch([leaf_material(h) for h in LEAF])
boughs,wood=city_parts(),Random(1300)                      # the year of the town charter
OAK,PLANE,APPLE,VINE=(0,1,2,3),(5,6,7,8),(9,10,11,12),(9,10,11,3)


def spray(p,w,h,tint,n,size=.27):
    """Leaves round the end of a branch, each about size metres long with two small ones beside it."""
    for j in range(n):
        a,u=2.4*j+wood.uniform(-.4,.4),wood.uniform(-.9,1.)
        out,side=xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        end=p+out*w*sqrt(1-.8*u*u)*wood.uniform(.72,1.08)+up*h*u
        way=(out*.8+side*wood.uniform(-.7,.7)+up*wood.uniform(-.55,.45)).normalized()*size*wood.uniform(.75,1.2)
        shade=tint[1:] if u>.02 else tint[:2]
        base,t=end-way,way.cross(up).normalized()*size*wood.uniform(.2,.28)
        mid=base.lerp(end,.5)+up*.07*size
        crowns.face([base,mid-t,end,mid+t],wood.choice(shade))
        for s in (-1,1):
            q=p.lerp(end,wood.uniform(.45,1.1))
            e=q+(out*.3+side*.5*s+up*wood.uniform(-.3,.3)).normalized()*size*.72
            t=(e-q).cross(up).normalized()*size*.17
            m=q.lerp(e,.55)+up*.05*size
            crowns.face([q,m-t,e,m+t],wood.choice(shade))


def inner(x,d,z,h,wide,low,high,count,tint,size):
    """Broad leaves in the shade of the crown close the gaps between the sprays."""
    for j in range(count):
        a,t=2.4*j,(j+.5)/count
        w=wide*h*sin(pi*(.16+.74*t))*wood.uniform(.2,1.)
        p=xyz(x+w*cos(a),d+w*sin(a),z+h*(low+(high-low)*t))
        out,side=xyz(cos(a),sin(a),0)*size,xyz(-sin(a),cos(a),wood.uniform(-.5,.5))*.72*size
        crowns.face([p-out,p-side+up*.4*size,p+out-up*.4*size,p+side+up*.4*size],wood.choice(tint[:2]))


def tree(x,d,h,tint=OAK,wide=1.,ends=34,n=7,z=None,bark='Bark',low=.3):
    """A broad crown of separate clouds on a forked trunk."""
    z=malda(x,d) if z is None else z
    row=TreeSpan(x,d,z,crowns,boughs)
    boughs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,bark,.017*h,7)
    for j in range(ends):
        t,a=(j+.5)/ends,2.4*j+wood.uniform(-.2,.2)
        w=wide*h*.35*sin(pi*(.2+.72*t))*(1. if j%3 else .5)*wood.uniform(.9,1.1)
        c=x+w*cos(a),d+w*sin(a),z+h*(low+.05+(.84-low)*t)
        if j%3==1:
            boughs.tube((x,d,z+(low+.04)*h),c,.012*h,bark,.003*h,4)
        spray(xyz(*c),.125*h*wide**.5,.1*h,tint,n,(.045*h+.09)*(58/ends)**.5)
    inner(x,d,z,h,.27*wide,low+.06,.84,round(1.6*ends),tint,.06*h)
    row.finish()
    beteta.append((x,d,.4))


def apple(x,d,h=1.75):
    """A low apple tree, red with fruit."""
    tree(x,d,h,APPLE,1.25,26,7,low=.26)
    z=malda(x,d)
    for j in range(26):
        a,t=2.4*j,(j+.5)/26
        w=.46*h*sin(pi*(.2+.66*t))
        p=xyz(x+w*cos(a),d+w*sin(a),z+h*(.33+.5*t))
        s,t=xyz(.042,0,0),xyz(0,.012,.042)
        crowns.face([p-s,p-t,p+s,p+t],13)


def bush(x,d,r,bloom=None,z=None,tint=APPLE):
    """A round shrub, in flower if bloom names a tint."""
    z=malda(x,d) if z is None else z
    row=TreeSpan(x,d,z,crowns,boughs)
    for j in range(7):
        a,w=2.4*j,r*.66*sqrt((j+.3)/7)
        spray(xyz(x+w*cos(a),d+w*sin(a),z+r*(.72-.5*(w/r)**2)),.44*r,.42*r,tint,6,.2)
    if bloom:
        for j in range(round(46*r)):
            a,e=2.4*j,wood.uniform(.1,1.35)
            p=xyz(x+r*1.02*cos(a)*cos(e),d+r*1.02*sin(a)*cos(e),z+r*(.3+.86*sin(e)))
            s,t=xyz(.062,0,0),xyz(0,.024,.056)
            crowns.face([p-s,p-t,p+s,p+t],bloom)
    row.finish()
    beteta.append((x,d,r))


def flower(p,h,bloom):
    """A garden flower: two blades and two heads turned to the walk."""
    for k in range(2):
        a=wood.uniform(0,pi)
        s=xyz(cos(a),sin(a),0)
        tip=p+up*h*wood.uniform(.7,1.)+s*h*wood.uniform(-.4,.4)
        crowns.face([p-s*.02,p.lerp(tip,.55)+s*.036,tip,p.lerp(tip,.55)-s*.036],wood.choice((1,2,3,6)))
    for k in range(2):
        q=p+up*h*wood.uniform(.8,1.12)+xyz(wood.uniform(-.06,.06),wood.uniform(-.05,.05),0)
        s,t=xyz(wood.uniform(.034,.052),0,0),xyz(0,.022,wood.uniform(.036,.052))
        crowns.face([q-s,q-t,q+s,q+t],bloom)


def bed(x,d,a0,b0,turn,k,blooms,density=40,name='Lorategia'):
    """A drift of flowers on longer grass."""
    if name:
        orbana(x,d,a0,b0,turn,k,.012+.0009*(k%7),name,'Ground cover • loreak')
    row=TreeSpan(x,d,malda(x,d),crowns)
    for i in range(round(density*a0*b0)):
        r,t=sqrt(wood.random())*1.02,wood.uniform(0,tau)
        u,v=a0*r*cos(t),b0*r*sin(t)
        X,D=plane(x,d,turn,u,v)
        drift=sin(1.5*u+k)+sin(2.1*v+.8*u+2*k)
        flower(xyz(X,D,malda(X,D)),wood.uniform(.13,.24),blooms[int((drift+2)*1.45+k)%len(blooms)])
    row.finish()


# Two traineras have come under La Salve, thirteen oars in each.
group('24  •  Trainerak')


def outline(l,w,bow=.3,stern=.8,n=5):
    """Half breadths of a hull from the stern to the stem and back."""
    side=[(-.5*l,.5*w*stern),(-.36*l,.5*w)]
    side+=[((.5-bow+bow*k/n)*l,.5*w*(1-(k/n)**2.1)) for k in range(n)]
    return [(x,-y) for x,y in side]+[(.5*l,0)]+[(x,y) for x,y in side[::-1]]


def shell(f,l,w,rows,bow=.3,stern=.8,sheer=0.):
    """Shells stacked along the height: rows of (height and size pairs, colour). Both ends rise by the sheer."""
    shape=outline(l,w,bow,stern)
    for profile,m in rows:
        rings(f,[[(x*k,y*k,z+sheer*(2*abs(x)/l)**3*(z>.05)) for x,y in shape] for z,k in profile],m)


def wake(f,l,w,reach,power=1.):
    """Broken white water: two arms from the bow, a wash behind the stern. The bow is at +u."""
    count=[0]
    def fleck(x,y,a,long,wide):
        count[0]+=1                                        # neighbours never share a level
        c,s,z=cos(a),sin(a),.012+.03*(count[0]*.618034%1)
        f.face([(x+i*c-j*s,y+i*s+j*c,z) for i,j in
                [(-.5*long,0),(-.05*long,-.5*wide),(.5*long,0),(.05*long,.5*wide)]],'Aparra')
    for s in (-1,1):
        n=round(17*power*reach**.5)
        for k in range(n):
            t=((k+folk.random())/n)**1.35
            x=.47*l-t*reach
            y=s*(.5*w*min(1,.25+5*t)+.3*t*reach+folk.uniform(-.05,.05)*(1+4*t))
            fleck(x,y,s*-.32+folk.uniform(-.12,.12),(.62-.34*t)*folk.uniform(.6,1.2)*w**.4,.1*(1-.62*t)*folk.uniform(.6,1.3))
    n=round(30*power*reach**.5)
    for k in range(n):
        t=((k+folk.random())/n)**1.2
        fleck(-.5*l-t*reach,folk.gauss(0,.2*w*(1+1.1*t)),folk.uniform(-.16,.16),
              (.66-.3*t)*folk.uniform(.5,1.2)*w**.4,(.13-.07*t)*folk.uniform(.6,1.4))


def trainera(f,u,v,a,hull,stripe,crew,l=4.7,w=.6):
    """The fishing boat of this coast, now for racing: twelve oars in pairs, one in the bow, the cox standing."""
    g=Local(f,*site(u,v),0.,a)
    shell(g,l,w,[([(-.05,.84),(.06,.97),(.13,1.)],hull),([(.128,1.004),(.165,1.012)],stripe),([(.16,.985),(.185,1.)],hull)],.4,.16,.17)
    shell(g,l*.9,w*.86,[([(.12,.9),(.188,.93)],'d9b27c')],.4,.16)
    for k in range(7):
        x=1.62-.47*k
        for s in ((0,) if k==0 else (-1,1)):
            y=.13*s
            person(g,x,y,.17,pi,'row',.42,crew,'2a3350')
            s=s or 1
            g.tube((x-.1,y+.03*s,.33),(x+.1,1.02*s,.05),.011,'e8dcc0',n=3)
            g.block(x+.115,1.07*s,.028,.07,.17,.016,hull)
        g.block(x+.02,0,.175,.09,.8*w*(1.-.32*(k==0)),.02,'b98a52')
    person(g,-1.72,.03,.2,0,'point',.44,crew,'2a3350')
    g.tube((-1.5,.1,.46),(-2.75,.3,.02),.014,'e8dcc0',n=4)
    for x in (-.47*l,.46*l):                               # a light at stem and stern
        g.vertical(x,0,.3,.38,.026,bulb,n=5)


def kayak(f,u,v,a,m,l=1.25,z=0.):
    g=Local(f,*site(u,v),z,a)
    shell(g,l,.18,[([(-.02,.8),(.05,1.),(.08,.7)],m)],.5,.05)
    person(g,-.04,0,.02,0,'sit',.38)
    g.tube((.12,-.34,.12),(.15,.34,.26),.009,'2b2d33',n=3)
    for y,h in ((-.36,.115),(.36,.265)):
        g.block(.135,y,h,.05,.12,.012,'f4ead6')


f=city_parts()
trainera(f,-1.9,-19.6,angle+.02,'c3202b','fff4dc','c3202b')
wake(Local(f,*site(-1.9,-19.6),0.,angle+.02),4.7,.6,7.5)
trainera(f,22.6,-21.6,angle-.015,'2f5f9e','f4c64a','fff4dc')
wake(Local(f,*site(22.6,-21.6),0.,angle-.015),4.7,.6,8.5)
f.draw('Trainera',0,0,0)
f=city_parts()
for u,v,a,m in ((36.2,-26.3,angle+.5,'e9b44c'),(38.3,-25.6,angle+.2,'3e7d68'),(-20.4,-24.6,angle+2.9,'d9612e')):
    kayak(f,u,v,a,m)
# A floating stage of the rowing school, with a ramp to the quay.
g=Local(f,*site(35.4,-29.1),0.,angle)
g.block(0,0,.06,5.6,1.15,.2,'b99467')
g.block(0,0,.168,5.62,1.17,.02,'cfae82')
for x in (-2.5,-.8,.9,2.5):
    g.vertical(x,-.62,-.1,.62,.045,'d9cbb2',n=7)
g.tube((-1.9,-.3,.2),(-3.4,-.95,.62),.035,rail,n=4)
g.add([(-1.5,-.5,.19),(-1.5,-.1,.19),(-3.2,-.9,.6),(-3.2,-.5,.6)],[(0,1,3,2),(2,3,1,0)],'cfae82')
for x,y,m in ((-.4,.3,'c3202b'),(1.4,.28,'2f5f9e')):       # two hulls out of the water
    h=Local(g,x,y,.2,.02)
    shell(h,1.6,.19,[([(.03,.8),(.1,1.),(.13,.8)],m)],.4,.1)
for x,y,a,p in ((-1.3,-.2,1.4,'stand'),(-1.05,-.25,1.7,'point'),(.4,-.2,1.2,'stand'),(1.9,-.25,2.6,'walk'),(2.3,-.1,1.5,'stand')):
    person(g,x,y,.18,a,p)
for x in (-.1,.25,.6):
    person(g,x,.5,.18,pi/2,'edge')
f.draw('Arraun eskola',0,0,0)


# The promenade: planes in light green, a café and cyclists.
group('25  •  Pasealekua')
for u,h,w in ((-18.6,2.7,1.15),(-15.4,3.1,1.2),(-7.1,3.,1.15),(-4.1,2.5,1.1),(31.2,2.5,1.1),(40.8,2.7,1.15),(44.2,3.1,1.2),(52.8,2.8,1.15),(56.4,3.2,1.2),(63.,2.8,1.1)):
    tree(*site(u,near-3.98),h,PLANE,w,z=2.5005,bark='cbbd9c',low=.36)
for u,v,h,tint in ((-13.7,-41.4,2.6,OAK),(-16.6,-43.6,3.,PLANE),(-14.6,-47.4,2.7,APPLE),       # below the ramp of the bridge
                   (3.6,-39.2,1.9,PLANE),(17.6,-39.,1.8,PLANE),(21.4,-39.2,2.,PLANE),(30.6,-41.1,1.9,OAK),
                   (17.,-48.8,2.1,OAK),(31.6,-49.2,2.1,OAK),(32.4,-56.6,2.3,APPLE),(16.4,-56.2,2.2,OAK),(1.6,-48.9,1.9,PLANE),(12.4,-48.7,1.9,PLANE),(41.2,-48.8,2.,PLANE),(47.6,-48.7,1.9,PLANE)):
    tree(*site(u,v),h,tint,1.1,26,7,z=high)
f=city_parts()
g=Local(f,*site(9.6,-39.4),high,angle)                     # a glazed café with a broad roof
g.block(0,0,.05,4.2,1.7,.1,'Harlauza')
g.block(0,.12,.53,3.5,1.15,.86,'honey')
for x in (-1.75,-1.05,-.35,.35,1.05,1.75):
    for y in (-.46,.7):
        g.block(x,y,.53,.06,.05,.88,'fffaf0')
g.block(0,-.47,.2,3.5,.04,.2,'c3202b')
g.block(0,0,1.,4.3,2.1,.09,'fffaf0')
g.block(0,0,1.065,4.1,1.9,.05,'d9724b')
g.block(.9,.2,1.17,.7,.5,.18,'d9cbb2')
for k,(x,y) in enumerate(((-3.,-.3),(-2.9,.75),(-4.2,.35),(3.,-.35),(3.1,.7),(4.3,.2),(5.4,-.2),(-5.4,-.1))):
    table(g,x,y,.02,(3,2,4,3,2,4,2,3)[k],folk.uniform(0,1.5))
    sunshade(g,x,y,.02,.64,.92,'fff4dc','c3202b' if k%3==0 else None)
for x,y,a in ((-1.2,-.75,1.6),(-.6,-.8,1.5),(.9,-.78,1.6),(1.5,-.9,2.8)):
    person(g,x,y,.02,a,'stand')
f.draw('Kafetegia',0,0,0)
f=city_parts()
for u,s,m in ((-17.3,1,'c8402f'),(-3.4,-1,'2b2d33'),(-2.5,-1,'e9b44c'),(2.2,1,'456981'),(6.4,1,'3e7d68'),(12.6,1,'fffaf0'),(13.4,1,'c8402f'),(17.2,-1,'c8402f'),(22.4,-1,'3f7f96'),(23.3,-1,'e9b44c'),(25.4,1,'3e7d68'),(33.,-1,'2b2d33'),(19.6,1,'456981'),(28.4,1,'2b2d33'),(29.3,1,'d9612e'),(37.8,-1,'3f7f96'),(47.6,1,'c8402f')):
    bicycle(f,*site(u,near-6.74-.3*s),high+.13,angle+(pi if s<0 else 0),m)
# Life on the lawn below the ramp of the bridge: a slide, swings and rugs.
for u,v,a,n,c in ((-17.4,-40.2,.3,3,1),(-18.8,-42.6,-.2,2,0),(-15.2,-39.6,.1,3,1),(-13.9,-44.6,.2,2,1),(-21.2,-41.4,.1,4,0),(5.6,-41.2,.1,2,1),(1.,-40.2,.2,3,0),(35.6,-39.9,.1,3,1),(43.4,-40.4,.2,2,0),(26.6,-41.3,.1,2,1)):
    picnic(f,*site(u,v),high,a,n,c)
g=Local(f,*site(-16.4,-46.2),high,angle+.2)
for x in (-.3,.3):
    for y in (-.3,.3):
        g.vertical(x,y,0,1.1,.03,'d9a43a',n=5)
g.block(0,0,.55,.66,.66,.05,'c3202b')
g.add([(-.42,-.42,1.1),(.42,-.42,1.1),(.42,.42,1.1),(-.42,.42,1.1),(0,0,1.45)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'c3202b')
g.add([(.33,-.16,.56),(1.35,-.16,.06),(1.35,.16,.06),(.33,.16,.56)],[(0,1,2,3),(3,2,1,0)],'f4c64a')
for x,y,p in ((0,0,'stand'),(1.7,.3,'walk'),(1.9,-.4,'stand'),(-.9,.2,'walk')):
    child(g,x,y,.58 if x==0 else 0,.5*x,p)
f.draw('Pasealekua • jendea',0,0,0)
lamp('Kafetegia',xyz(*site(9.6,-40.6),high+.95),16.,.3,'ffc98c')


# The funicular of Artxanda: a straight single track with a passing place halfway, where the
# two cars on one cable always meet.
group('26  •  Funikularra')


def fork(s):
    """Half the distance between the two tracks of the passing place."""
    return .64*smooth((10.5-abs(s-passing))/5.)


run=trackrun+16.
f=city_parts()
edges=[]
for i in range(round(run/1.2)+4):                          # ballast, a kerb on each side
    s=-4.+1.2*i
    edges.append((s,.66+fork(s)))
for (s,b),(t,c) in zip(edges,edges[1:]):
    p=[on_track(s,-b-.2,-.32),on_track(s,-b,0),on_track(s,b,0),on_track(s,b+.2,-.32)]
    q=[on_track(t,-c-.2,-.32),on_track(t,-c,0),on_track(t,c,0),on_track(t,c+.2,-.32)]
    f.add(p+q,[(0,4,5,1),(1,5,6,2),(2,6,7,3)],'Balastoa')
    for e in (-1,1):
        h=.07
        a=[on_track(s,e*(b+.02),h),on_track(s,e*(b+.16),h),on_track(t,e*(c+.16),h),on_track(t,e*(c+.02),h)]
        low4=[(x,d,z-.2) for x,d,z in a]
        order=(0,1,2,3) if e<0 else (3,2,1,0)
        f.add(a+low4,[order,(0,3,7,4) if e<0 else (4,7,3,0),(1,5,6,2) if e<0 else (2,6,5,1)],'Harlauza')
f.draw('Funikularra • oinarria',0,0,0)
f=city_parts()
gauge=.21
for i in range(round(run/.46)+8):
    s=-3.6+.46*i
    c=fork(s)
    lanes=(-c,c) if c>.44 else (0,)
    for w in lanes:
        g=Local(f,*on_track(s,w,.02),uphill)
        g.block(0,0,0,.16,.66 if len(lanes)>1 else .66+2*c,.05,'6b5140')
        if i%4==0 and len(lanes)>1 or i%4==0:
            g.block(.1,0,.045,.07,.09,.05,'3a3a40')        # rollers that carry the cable
for i in range(round(run/1.1)+3):
    s,t=1.1*i-3.7,1.1*i-2.6
    for side in (-1,1):
        if fork(s)==0 and fork(t)==0 and side>0:
            continue
        for w in (-gauge,gauge):
            p,q=on_track(s,side*fork(s)+w,.075),on_track(t,side*fork(t)+w,.075)
            f.tube(p,q,.026,'b9bdc4',n=4)
        f.tube(on_track(s,side*fork(s),.06),on_track(t,side*fork(t),.06),.011,'2b2d33',n=3)
f.draw('Funikularra • trenbidea',0,0,0)
f=city_parts()
for e in (-1,1):                                           # a railing on each side
    last=None
    for i in range(round(run/1.3)):
        s=.6+1.3*i
        p=on_track(s,e*(fork(s)+1.02),-.1)
        f.vertical(*p[:2],p[2],p[2]+.5,.022,'fffaf0',n=4)
        if last:
            for h in (.3,.48):
                f.tube((*last[:2],last[2]+h),(*p[:2],p[2]+h),.014,'fffaf0',n=3)
        last=p
f.draw('Funikularra • hesia',0,0,0)
for i in range(19):
    beteta.append((*on_track(4*i)[:2],2.1))


def car(s,w):
    """A car of three stepped compartments, red below and white above, on a sloping frame."""
    f=city_parts()
    x,d,z=on_track(s,w,.09)
    n,c,b=3,1.2,.98
    L=n*c
    def at(u):
        return climb*u*1.12
    for k in range(n):
        u=(k-1)*c
        z0=at(u)+.24
        lo,hi=at(u-c/2)+.05,at(u+c/2)+.05
        f.add([(u-c/2,-.4,lo),(u+c/2,-.4,hi),(u+c/2,.4,hi),(u-c/2,.4,lo),(u-c/2,-.4,z0+.02),(u+c/2,-.4,z0+.02),(u+c/2,.4,z0+.02),(u-c/2,.4,z0+.02)],
              [(0,3,2,1),(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7)],'3a3a40')
        f.block(u,0,z0+.17,c+.02,b,.34,'cf2330')           # red skirt, white line, windows, white roof
        f.block(u,0,z0+.36,c+.028,b+.008,.05,'fffaf0')
        f.block(u,0,z0+.575,c+.004,b-.03,.38,'honey')
        for y in (-1,1):
            for x0 in (-.5,-.17,.17,.5):
                f.block(u+x0*(c-.06),y*(b/2-.012),z0+.575,.07,.03,.39,'fffaf0')
        for y in (-.5,0,.5):
            for x0 in (-1,1):
                f.block(u+x0*(c/2),y*(b-.07),z0+.575,.03,.07,.39,'fffaf0')
        f.block(u,0,z0+.8,c+.06,b+.07,.08,'fffaf0')
        f.block(u,0,z0+.86,c-.12,b-.2,.05,'cf2330')
    for e in (-1,1):                                       # lamps at both ends
        u=e*(L/2+.012)
        z0=at(e*c)+.24
        for y in (-.33,.33):
            f.block(u,y,z0+.17,.03,.13,.08,'opal')
        f.block(u,0,z0+.12,.03,.36,.07,'fffaf0')
        for y in (-.21,.21):
            f.tube((e*(L/2-.5),y-.04,at(e*(L/2-.5))+.07),(e*(L/2-.5),y+.04,at(e*(L/2-.5))+.07),.1,'2b2d33',n=9)
    f.draw('Funikularra • bagoia',x,d,z,uphill)


# One has just left the passing place on its way up, the other goes down to the town.
car(passing+6.4,-fork(passing+6.4))
car(passing-6.6,fork(passing-6.6))
# The small station at the foot, open towards the track.
f=city_parts()
g=Local(f,*on_track(-2.5,0,-.07),uphill)
wide,long,eaves,ridge=4.1,4.4,1.62,2.5
g.block(0,0,-.03,long+.8,wide+1.,.14,'Harlauza')
for y in (-1,1):
    g.block(0,y*wide/2,eaves/2,long,.16,eaves,'fffaf0')
    g.block(0,y*wide/2,.2,long+.02,.19,.4,'cf2330')
    for k in range(4):
        g.block(-1.6+1.07*k,y*(wide/2+.02),1.02,.52,.15,.72,'honey')
        g.block(-1.6+1.07*k,y*(wide/2+.03),.63,.62,.2,.06,'d9cbb2')
    g.block(.1,y*(wide/2-.72),.14,long-.2,1.1,.3,'d9cbb2')  # platforms inside
def gable(x,m,lift=0.):
    """A gable wall across the track with a broad round opening."""
    r,h=.98,.92
    outer=[(-wide/2,0),(-wide/2,eaves),(0,ridge),(wide/2,eaves),(wide/2,0)]
    def edge(t):
        """The opening from its left foot over the crown to the right."""
        return -r*cos(pi*t),h+.55*r*sin(pi*t)
    for s in (-1,1):
        g.add([(x+o,s*y,z) for o in (-.09,.09) for y,z in ((r,0),(wide/2,0),(wide/2,h),(r,h))],
              [(0,1,2,3),(4,7,6,5),(0,3,7,4)] if s<0 else [(3,2,1,0),(5,6,7,4),(4,7,3,0)],m)
    n=12
    for k in range(n):
        (y0,z0),(y1,z1)=edge(k/n),edge((k+1)/n)
        Y0,Y1=-wide/2+wide*k/n,-wide/2+wide*(k+1)/n
        top=[eaves+(ridge-eaves)*(1-abs(Y)/(wide/2)) for Y in (Y0,Y1)]
        front=[(x+.09,y0,z0),(x+.09,y1,z1),(x+.09,Y1,top[1]),(x+.09,Y0,top[0])]
        g.add(front+[(x-.09,*p[1:]) for p in front],[(0,1,2,3),(7,6,5,4),(0,4,5,1)],m)
    for s in (-1,1):                                       # the triangles between the wall and the crown of the opening
        g.add([(x+o,s*wide/2,h) for o in (-.09,.09)]+[(x+o,s*r,h) for o in (-.09,.09)]+[(x+o,s*wide/2,eaves) for o in (-.09,.09)],
              [(1,3,5),(5,3,1),(0,2,4),(4,2,0)],m)
gable(long/2-.05,'fffaf0')
gable(-long/2+.05,'fffaf0')
for s in (-1,1):                                           # the roof
    g.add([(x,y,z) for z0 in (0,.09) for x in (-long/2-.35,long/2+.35) for y,z in ((s*(wide/2+.4),eaves-.2+z0),(0,ridge+z0))],
          [(0,1,3,2),(4,6,7,5),(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6)] if s<0 else [(2,3,1,0),(5,7,6,4),(4,6,2,0),(3,7,5,1),(1,5,4,0),(6,7,3,2)],tile)
g.tube((-long/2-.36,0,ridge+.1),(long/2+.36,0,ridge+.1),.07,'c9543a',n=6)
for x in (long/2+.07,):
    archivolt(Local(g,x,0,0,pi/2),0,0,.92,.98,.54,.13,-.05,'cf2330',12)
    c=Local(g,x-.01,0,2.02,pi/2)                           # the clock
    c.tube((0,.04,0),(0,-.05,0),.25,'cf2330',n=18)
    c.tube((0,-.05,0),(0,-.065,0),.205,'opal',n=18)
    c.block(.0,-.075,.07,.026,.012,.16,'2b2d33')
    c.block(.055,-.075,0,.12,.012,.026,'2b2d33')
    for y in (-1,1):
        g.add([(x+.02,y*(wide/2+.42),eaves-.28),(x+.02,0,ridge-.06),(x+.02,0,ridge+.1),(x+.02,y*(wide/2+.42),eaves-.1),
               (x+.3,y*(wide/2+.42),eaves-.28),(x+.3,0,ridge-.06),(x+.3,0,ridge+.1),(x+.3,y*(wide/2+.42),eaves-.1)],
              [(4,5,6,7),(7,6,5,4),(0,4,7,3),(3,7,4,0)],'cf2330')
for y in (-1,1):                                           # passengers wait on both platforms
    for x,a,p in ((1.9,.3,'stand'),(1.2,0,'point'),(.3,.2,'stand'),(2.05,-.5,'stand')):
        person(g,x-.25*(y>0),y*1.5+.12*x*y-.1,.29,a*y,p)
g.block(long/2+.7,1.62,.1,.9,.75,.08,'d9cbb2')
g.block(long/2+.7,-1.62,.1,.9,.75,.08,'d9cbb2')
for x,y,a,p in ((.55,1.7,-.3,'stand'),(.85,1.5,.4,'stand'),(.5,-1.6,.2,'point'),(.95,-1.7,-.2,'stand')):
    person(g,long/2+x,y,.14,a,p)
f.draw('Funikularra • geltokia',0,0,0)
beteta.append((*on_track(-2.5)[:2],3.2))
x,d,z=on_track(-1.2,0,1.5)
lamp('Geltokia',xyz(x,d,z),26.,.3,'ffd29a')

# The last street of the town, narrow and light, with a wall of field stones towards the meadows.
group('27  •  Estrada')
b=city_parts()
b.block(30,-59.95,.03,150,2.1,.09,flags)
for s in (-1,1):
    b.block(30,-59.95+1.09*s,.05,150,.12,.13,buff)
place(b,'Estrada',0,0,high)
b=city_parts()
b.block(27.6,-62.6,.075,8.6,3.4,.14,flags)                 # the forecourt of the station
place(b,'Geltokiko plaza',0,0,high)
for u0,u1 in ((-34.,-13.2),(-7.6,22.6),(32.6,35.1),(38.,96.)):
    n=max(1,round((u1-u0)/2.))
    dry_wall([site(u0+(u1-u0)*k/n,-61.75+.12*sin(1.7*k)) for k in range(n+1)],.36,.22)
for u,s,m in ((14.4,1,'fffaf0'),(52.6,-1,'c8402f'),(66.,1,'3f7f96')):
    saloon('Autoa',*site(u,-59.95-.55*s),high+.075-tyre_offset(.96),.96,angle+(0 if s>0 else pi),m)
f=city_parts()
for u,v,a,p in ((-3.,-59.4,0,'walk'),(-2.7,-59.6,0,'walk'),(4.6,-60.6,pi,'walk'),(9.4,-59.3,0,'walk'),(18.6,-60.4,0,'walk'),(19.,-60.6,0,'walk'),(23.4,-59.2,1.2,'stand'),(23.7,-59.,-2.,'stand'),
                (28.4,-61.6,-1.4,'walk'),(28.8,-61.8,-1.5,'walk'),(25.6,-61.5,1.6,'walk'),(24.6,-62.4,.3,'stand'),(25.,-62.3,3.3,'stand'),(30.9,-62.6,2.,'point'),(31.2,-63.1,1.7,'stand'),(31.6,-60.6,pi,'walk'),(36.4,-60.2,-1.6,'walk'),(36.8,-60.3,-1.6,'walk'),(42.6,-59.5,0,'walk'),(47.8,-60.5,pi,'walk'),(57.,-59.4,0,'walk'),(60.8,-60.5,pi,'walk')):
    person(f,*site(u,v),high+(.075 if v>-61. else .145),angle+a,p)
for u,v,a in ((19.3,-60.4,0),(29.1,-60.8,-1.5),(37.1,-60.1,-1.6)):
    child(f,*site(u,v),high+.075,angle+a,'walk')
for u,v,s,m in ((1.2,-60.3,-1,'c8402f'),(44.6,-59.7,1,'2b2d33'),(45.6,-59.6,1,'3f7f96')):
    bicycle(f,*site(u,v),high+.075,angle+(pi if s<0 else 0),m)
# Gardens behind the houses: washing on the line, tables and rows of vegetables.
for u,v in ((1.2,-57.3),(41.6,-57.4),(52.6,-57.3)):
    g=Local(f,*site(u,v),high,angle)
    for x in (-1.,1.):
        g.vertical(x,0,0,.66,.02,'8a6a4a',n=5)
    g.tube((-1.,0,.64),(1.,0,.64),.006,rail,n=3)
    for k,m in enumerate(('fff8ea','c8402f','fff8ea','3f7f96','e9b44c')):
        g.block(-.72+.36*k,0,.5,.26,.03,.26,m)
for u,v,m in ((6.4,-57.1,'c3202b'),(46.8,-57.2,'3e7d68'),(58.4,-57.,'e9b44c')):
    x,d=site(u,v)
    table(f,x,d,high,3,.4)
    sunshade(f,x,d,high,.62,.9,m,'fff4dc')
f.draw('Estrada • jendea',0,0,0)

# A court for pelota, as every village here has one: a high front wall and a long one on its left.
f=city_parts()
g=Local(f,*site(6.6,-66.2),high,angle)
z0=malda(*site(6.6,-66.2))-high
g.block(0,0,z0/2+.01,8.6,3.5,z0+.1,'d8b48c')
g.block(-4.3,.0,1.25+z0/2,.24,3.5,2.5+z0,'5d9a77')         # the front wall, with its line and the metal strip
g.block(-4.17,0,.42+z0,.03,3.44,.06,'fffaf0')
g.block(-4.17,0,2.32+z0,.03,3.44,.06,'c3202b')
g.block(-.6,1.75,.95+z0/2,7.6,.2,1.9+z0,'5d9a77')
for x,h in ((-4.3,2.5),(-.6,1.9)):
    g.block(x,0 if x<-4 else 1.75,h+z0+.04,.32 if x<-4 else 7.68,3.62 if x<-4 else .3,.1,'d9cbb2')
for x in (-2.6,-1.2,.2,1.6):
    g.block(x,0,z0+.068,.05,3.3,.012,'fffaf0')
    g.block(x,1.64,.95+z0,.05,.03,1.6,'fffaf0')
for x,y,a,m in ((-1.9,-.6,pi,'fffaf0'),(-.7,.7,2.9,'fffaf0'),(1.1,-.3,pi,'c3202b'),(2.3,.8,3.3,'c3202b')):
    person(g,x,y,z0+.07,a,'point',.43,m,'fffaf0')
for k in range(9):                                         # the onlookers' bench
    if k%4!=2:
        person(g,-2.2+.52*k,-1.92,z0-.02,pi/2+folk.uniform(-.3,.3),'chair')
g.block(.0,-2.,z0+.08,5.2,.22,.05,'d9cbb2')
g.block(.0,-2.,z0+.02,5.,.12,.12,'b3a58e')
f.draw('Pilotalekua',0,0,0)
beteta.append((*site(6.6,-66.2),4.6))


# The farm: a wide house under one low gable, white above a floor of stone, its timbers red.
group('28  •  Baserria')


def farmhouse(x,d,z,a):
    f=city_parts()
    W,L,eaves,ridge=5.8,4.8,1.72,3.05
    front=-L/2
    rise=(ridge-eaves)/(W/2)
    def roof(u):
        return ridge-rise*abs(u)
    f.block(0,0,-.1,W+.5,L+.6,.24,'Harri lehorra')
    f.block(0,0,.45,W,L,.9,'d3c3a8')
    f.block(0,0,1.3,W-.02,L-.02,.84,'fff6e6')
    for y in (front,-front):                               # the gables
        s=1 if y<0 else -1
        f.add([(-s*W/2,y,eaves-.05),(s*W/2,y,eaves-.05),(0,y,ridge-.05)],[(0,1,2)],'fff6e6')
    y=front-.02
    # Ground floor: stones at the corners, an open porch below an oak beam.
    f.block(0,y,.44,1.7,.06,.88,'3c2f28')
    f.block(0,y-.03,.93,2.05,.12,.17,'9c2a20')
    f.block(-.38,y-.035,.36,.6,.03,.72,'9c2a20')           # one leaf of the door stands open on a lit hall
    f.block(.42,y-.035,.38,.62,.03,.7,'honey')
    for u in (-W/2+.1,W/2-.1,-.95,.95):
        for k in range(5):
            f.block(u+.03*(-1)**k,y-.005,.09+.18*k,.26 if k%2 else .19,.07,.165,'Harri lehorra')
    for u in (-2.05,-1.4,1.45,2.1):
        f.block(u,y-.01,.5,.34,.05,.34,'cool' if u<0 else 'honey')
        f.block(u,y-.03,.7,.46,.06,.07,'9c2a20')
        f.block(u,y-.03,.3,.42,.08,.05,'d9cbb2')
    # Upper floor and gable: red posts, beams and shutters, white fields between them.
    n=12
    for k in range(n+1):
        u=-W/2+.05+(W-.1)*k/n
        top=roof(u)-.1
        f.block(u,y-.012,(.95+top)/2,.075,.05,top-.95,'b3261f')
    for h,w in ((.98,W),(eaves+.02,W),(2.42,W*(ridge-2.42)/(ridge-eaves))):
        f.block(0,y-.02,h,w,.07,.1,'b3261f')
    for u,h in ((-2.18,1.36),(-1.45,1.36),(1.45,1.36),(2.18,1.36),(-.48,2.1),(.48,2.1)):
        f.block(u,y-.03,h,.3,.05,.42,'honey')
        f.block(u,y-.056,h,.025,.02,.42,'fff6e6')
        f.block(u,y-.056,h,.3,.02,.025,'fff6e6')
        for s in (-1,1):
            f.block(u+.235*s,y-.045,h,.16,.03,.46,'b3261f')
    f.block(0,y-.03,1.34,.72,.05,.62,'honey')              # the balcony with strings of peppers and maize
    f.block(0,y-.34,1.02,2.2,.6,.07,'8c5f3c')
    for u in (-.8,0,.8):
        f.tube((u,y,.8),(u,y-.55,.99),.035,'8c5f3c',n=4)
    for k in range(17):
        f.block(-1.04+.13*k,y-.6,1.18,.035,.035,.26,'b3261f')
    f.block(0,y-.6,1.33,2.2,.07,.05,'b3261f')
    for k in range(9):
        if k in (4,):
            continue
        m='d8261c' if k%3 else 'f0b43a'
        lathe(f,-.98+.245*k,y-.12,[(1.18,.02),(1.24,.06),(1.42,.075),(1.58,.045),(1.68,.012)],m,6)
    # Side walls: windows, and an open barn on the right.
    for s in (-1,1):
        for v in (-1.3,0,1.3):
            f.block(s*W/2,v,1.32,.05,.32,.4,'honey' if v<=0 else 'cool')
            for t in (-1,1):
                f.block(s*(W/2+.015),v+.24*t,1.32,.04,.15,.44,'b3261f')
        f.block(s*W/2,0,.98,.07,L,.1,'b3261f')
        f.block(s*W/2,.2,.44,.05,.4,.4,'3c2f28')
    for s in (-1,1):                                       # one broad roof, the slope of the barn runs lower
        w=W/2+.42 if s<0 else W/2+1.5
        f.add([(u,v,z0+roof(u)) for z0 in (.0,.13) for v in (front-.62,-front+.35) for u in (s*w,0)],
              [(0,1,3,2),(4,6,7,5),(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6)] if s>0 else [(2,3,1,0),(5,7,6,4),(4,6,2,0),(3,7,5,1),(1,5,4,0),(6,7,3,2)],tile)
        f.tube((s*w,front-.63,roof(w)+.02),(0,front-.63,ridge+.02),.06,'8c2a1e',n=4)
        for u in (.9,1.9,2.9):                             # purlins carry the overhang
            f.block(s*u,front-.3,roof(u)-.05,.1,.62,.1,'8c2a1e')
    f.tube((0,front-.65,ridge+.13),(0,-front+.38,ridge+.13),.08,'c9543a',n=6)
    for v in (-1.9,-.6,.7,2.):
        f.vertical(W/2+1.32,v,-.1,roof(W/2+1.32)+.02,.055,'8c5f3c',n=5)
    for i in range(4):                                     # hay below the barn roof
        for j in range(3-(i>1)):
            f.tube((W/2+.28+.0*i,-1.55+.62*i,.24+.4*j),(W/2+1.05,-1.55+.62*i,.24+.4*j),.24,'e0bd62' if (i+j)%2 else 'd3ab4e',n=9)
    for u,v,h in ((-1.3,.9,.62),(1.5,-.4,.5)):             # chimneys
        z1=roof(u)
        f.block(u,v,z1+h/2,.36,.42,h+.3,'fff6e6')
        f.block(u,v,z1+h+.18,.46,.52,.07,tile)
    # The yard: a bench, firewood, a table below a pergola.
    for j in range(4):
        for k in range(9-j):
            f.tube((-W/2-.32,-1.6+.17*(k+.5*j),.1+.15*j),(-W/2-.04,-1.6+.17*(k+.5*j),.1+.15*j),.08,'c99a63' if (j+k)%3 else 'a9743f',n=6)
    f.block(-1.72,y-.24,.2,1.1,.24,.05,'8c5f3c')
    for u in (-2.15,-1.3):
        f.block(u,y-.24,.09,.06,.2,.18,'8c5f3c')
    person(f,-1.95,y-.24,-.02,-pi/2,'chair',.43,'2f3f5e','443b3a','23252b')
    person(f,-1.5,y-.24,-.02,-pi/2,'chair',.42,'e9e4da','594236')
    person(f,.35,y-.75,.02,-pi/2,'stand',.43,'c8402f','2f3f5e')
    person(f,.25,y-.3,1.05,-pi/2,'lean',.42,'fffaf0','7d5a8c')
    f.draw('Baserria',x,d,z,a)


farmhouse(*farm)
def yard(u,v):
    """A point of the farmyard, u along the front of the house and v behind it."""
    return plane(*farm[:2],farm[3],u,v)
def yardground(i,j):
    x,d=yard(-3.7+7.8*i/10,-4.6+2.3*j/3)
    return xyz(x,d,malda(x,d)+.033)
grid_mesh('Ground cover • ataria',10,3,yardground,'Harlauza')
beteta.extend((*yard(u,v),r) for u,v,r in ((-1.6,0,3.1),(1.8,0,3.3),(0,-3.4,2.6)))
lamp('Baserria',xyz(*yard(.2,-3.),farm[2]+1.02),15.,.24,'ffc27a',xyz(*yard(.1,-2.2),farm[2]+.4))
f=city_parts()
g=Local(f,*yard(-3.1,-3.9),farm[2]+.02,farm[3]+.08)        # the long table of the cider season
for x in (-1.15,1.15):
    for y in (-.75,.75):
        g.vertical(x,y,0,1.12,.035,'8c5f3c',n=5)
for y in (-.75,.75):
    g.block(0,y,1.14,2.6,.05,.06,'8c5f3c')
for k in range(9):
    g.block(-1.2+.3*k,0,1.19,.04,1.8,.04,'a9743f')
g.block(0,0,.235,2.1,.42,.035,'d9b27c')
for x in (-.8,.8):
    g.block(x,0,.11,.06,.34,.22,'8c5f3c')
for y in (-.4,.4):
    g.block(0,y,.13,2.1,.13,.03,'c99a63')
for k in range(7):
    for s in (-1,1):
        if (k*3+s)%7:
            person(g,-.87+.29*k,.4*s,.0,-s*pi/2+folk.uniform(-.3,.3),'chair',.41)
    lathe(g,-.75+.25*k,.06*(-1)**k,[(.25,.03),(.32,.03),(.35,.012),(.39,.012)],'3e7d4a' if k%2 else 'f0b43a',5)
bulbs(g,(-1.15,-.75,1.1),(1.15,.75,1.1),11,.06)
bulbs(g,(-1.15,.75,1.1),(1.15,-.75,1.1),11,.06)
f.draw('Baserria • mahaia',0,0,0)


def cow(f,u,v,a,m,graze=True,w=None):
    """A cow of the red Pyrenean breed."""
    g=Local(f,u,v,malda(u,v) if w is None else w,a,.62)
    g.tube((-.52,0,.6),(.38,0,.62),.23,m,.21,n=8)
    g.tube((-.52,0,.6),(-.6,0,.6),.2,m,.1,n=8)
    for x in (-.45,.3):
        for y in (-.12,.12):
            g.tube((x,y,.5),(x+.02,y,.04),.065,m,.04,n=5)
            g.vertical(x+.02,y,0,.05,.045,'3a302a',n=5)
    n,h=((.62,0,.42),(.78,0,.14)) if graze else ((.62,0,.8),(.84,0,.82))
    g.tube((.32,0,.68),n,.15,m,.11,n=7)
    g.tube(n,h,.11,m,.07,n=7)
    g.tube(h,(h[0]+.05,0,h[2]-.03),.07,'e9c9a4',.05,n=6)
    for y in (-1,1):
        q=(n[0]+.02,.08*y,n[2]+.09)
        g.tube(q,(q[0]+.02,.2*y,q[2]+.09),.022,'f1e6d0',.006,n=4)
        g.tube((n[0]-.02,.09*y,n[2]+.04),(n[0]-.05,.19*y,n[2]+.03),.035,m,.012,n=4)
    g.tube((-.6,0,.68),(-.66,0,.2),.02,m,.03,n=4)
    g.tube((-.3,0,.42),(-.15,0,.42),.09,'e9c9a4',n=6)


def sheep(f,u,v,a,graze=True,k=1.):
    """A latxa: long white fleece, dark face and legs."""
    g=Local(f,u,v,malda(u,v),a,.42*k)
    for z,r in ((.68,.25),(.55,.31)):
        g.tube((-.36,0,z),(.3,0,z+.01),r,'fbf3e2',r*.88,n=7)
    g.tube((-.36,0,.6),(-.47,0,.56),.2,'fbf3e2',.08,n=7)
    for x in (-.28,.24):
        for y in (-.13,.13):
            g.tube((x,y,.4),(x,y,0),.045,'4a3a30',n=4)
    n,h=((.46,0,.46),(.6,0,.16)) if graze else ((.46,0,.86),(.66,0,.84))
    g.tube((.24,0,.66),n,.17,'fbf3e2',.12,n=6)
    g.tube(n,h,.105,'4a3a30',.06,n=6)


# The shepherd's hut of rough stone, with a fold beside it.
group('29  •  Artzaina')
borda=(-20.9,-103.4,.3)
fold=[plane(*borda,2.4+2.1*cos(t),-.5+1.8*sin(t)) for t in (.35+(tau-.75)*k/15 for k in range(16))]
f=city_parts()
bz0=malda(*borda[:2])-.06
g=Local(f,*borda[:2],bz0,borda[2])
g.block(0,0,.5,2.5,1.9,1.1,'Harri lehorra')
for k in range(46):                                        # stones stand a little proud of the wall
    x,z=-1.12+.25*(k%10)+.12*(k//10%2),.16+.21*(k//10)
    g.block(x,-.955,z,.2+.05*sin(5*k),.05,.15,('d9cbb2','b3a58e','c4b59b')[k%3])
for x in (-1.26,1.26):
    g.add([(x-.04,-.95,1.),(x-.04,.95,1.),(x-.04,0,1.66),(x+.04,-.95,1.),(x+.04,.95,1.),(x+.04,0,1.66)],[(0,2,1),(3,4,5),(0,3,5,2),(1,2,5,4)],'Harri lehorra')
for s in (-1,1):
    g.add([(x,y,z+h) for h in (0,.1) for x in (-1.5,1.5) for y,z in ((s*1.2,.86),(0,1.7))],
          [(0,1,3,2),(4,6,7,5),(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6)] if s<0 else [(2,3,1,0),(5,7,6,4),(4,6,2,0),(3,7,5,1),(1,5,4,0),(6,7,3,2)],tile)
g.tube((-1.52,0,1.79),(1.52,0,1.79),.065,'c9543a',n=6)
g.block(-.35,-.97,.42,.46,.05,.84,'8c5f3c')
g.block(-.35,-.98,.88,.66,.07,.09,'6b4a30')
g.block(.62,-.97,.62,.34,.05,.3,'honey')
g.block(.9,.35,1.75,.3,.3,.5,'Harri lehorra')
for k,m in enumerate(('f0b43a','3f7f96','fff4dc','c8402f','6a8f4f')):    # beehives in the sun
    x,d=-19.1+.56*k,-97.9-.12*k
    h=Local(f,x,d,malda(x,d),.1*(-1)**k)
    h.block(0,0,.24,.34,.3,.32,m)
    h.block(0,0,.43,.4,.36,.06,'d9cbb2')
    for x in (-.12,.12):
        h.block(x,0,.04,.04,.26,.08,'8c5f3c')
person(g,-.35,-1.55,0,-1.2,'stand',.44,'e9e4da','443b3a','23252b')
f.draw('Borda',0,0,0)
beteta.extend(((*borda[:2],1.7),(-18.,-98.1,1.4)))
dry_wall(fold,.36,.22)
f=city_parts()
for u,v,a in ((1.8,-1.1,.4),(2.5,-.1,2.2),(3.2,-1.,3.6),(2.3,-1.7,1.4),(3.5,-.1,4.6)):
    sheep(f,*plane(*borda,u,v),a,u<3)
beteta.append((*plane(*borda,2.4,-.5),2.4))
f.draw('Artaldea • eskorta',0,0,0)
f=city_parts()
flock=Random(26)
herd=0
for x0,d0,a0,b0,count in ((-19.4,-79.6,5.4,5.6,20),(-13.2,-95.8,2.6,4.6,9)):     # the flock keeps loosely together on the left meadow
    herd=0
    for k in range(700):
        if herd==count:
            break
        t,b=sqrt(flock.random()),flock.uniform(0,tau)
        x,d=x0+a0*t*cos(b),d0+b0*t*sin(b)
        if libre(x,d,.46):
            sheep(f,x,d,flock.uniform(2.4,4.4) if k%4 else flock.uniform(-1.,1.),k%5!=0,1. if k%6 else .72)
            beteta.append((x,d,.44))
            herd+=1
person(f,-14.6,-80.8,malda(-14.6,-80.8),2.9,'point',.44,'41547c','443b3a','23252b')
f.tube((-14.75,-80.95,malda(-14.75,-80.95)),(-14.72,-80.93,malda(-14.75,-80.95)+.5),.01,'8c5f3c',n=3)
dog(f,-15.6,-81.9,malda(-15.6,-81.9),2.4,'2b2d33',.21)
for x,d,a,m,q in ((13.,-103.6,2.7,'b8642f',True),(13.4,-107.4,.5,'c97a3e',False)):
    cow(f,x,d,a,m,q)
    beteta.append((x,d,.8))
f.draw('Artaldea eta behiak',0,0,0)


# Beans climb their poles beside the farm, vines stand in rows below it.
f=city_parts()
def tilled(x0,d0,a,w,l):
    def point(i,j):
        x,d=plane(x0,d0,a,-w/2+w*i/8,-l/2+l*j/6)
        return xyz(x,d,malda(x,d)+.022)
    grid_mesh('Ground cover • baratza',8,6,point,'Lur landua')
tilled(12.7,-85.6,-.3,4.3,3.4)
for j in range(4):
    row=TreeSpan(*plane(12.7,-85.6,-.3,0,-1.25+.83*j),malda(12.7,-85.6),crowns)
    for i in range(8):
        x,d=plane(12.7,-85.6,-.3,-1.85+.53*i,-1.25+.83*j)
        z=malda(x,d)
        for k in range(3):
            a=k*tau/3+i
            f.tube((x+.15*cos(a),d+.15*sin(a),z-.02),(x-.03*cos(a),d-.03*sin(a),z+1.02),.013,'c99a63',n=3)
        lathe(f,x,d,[(z+.02,.1),(z+.2,.15),(z+.62,.11),(z+.93,.03)],('5c8a3e','64914a','7ea848')[(i+j)%3],6,i)
        for k in range(5):
            r=.2*(1-.13*k)
            spray(xyz(x,d,z+.14+.19*k),r,.1,VINE,3,.21)
        for k in range(3):                                 # red pods
            a=wood.uniform(0,tau)
            p=xyz(x+.17*cos(a),d+.17*sin(a),z+wood.uniform(.3,.7))
            crowns.face([p-xyz(.018,0,0),p-up*.1,p+xyz(.018,0,0),p+up*.02],13)
    row.finish()
f.draw('Babarrunak',0,0,0)
f=city_parts()
for j in range(8):                                         # rows of vines run down the slope at the lower right
    x0,d0=15.3+1.42*j,-100.9+.5*j
    n=round((17.-.4*j)/.42)
    row=TreeSpan(x0+.8,d0-8.,malda(x0+.8,d0-8.),crowns)
    tops,body=[],[]
    for i in range(n+1):
        x,d=x0+.1*i*.42,d0-.42*i
        if not libre(x,d,.35):
            continue
        z=malda(x,d)
        if i%4==0:
            f.vertical(x,d,z-.05,z+.68,.024,'a9835a',n=4)
            tops.append((x,d,z+.62))
        r=wood.uniform(.1,.17)
        body.append([(x+r*c,d,z+.44+1.05*r*s) for c,s in ((-.6,-1),(.6,-1),(1.,.1),(.55,1.),(-.55,1.),(-1.,.1))])
        spray(xyz(x,d,z+.47+wood.uniform(-.05,.07)),.22,.19,VINE,4,.26)
        if i%3==0:                                         # grapes
            p=xyz(x-.13,d+.08,z+.33)
            crowns.face([p-xyz(.035,0,0),p-up*.1,p+xyz(.035,0,0),p+up*.03],16)
    for k,(p,q) in enumerate(zip(body,body[1:])):          # the green core of the row
        if p[0][1]-q[0][1]<.5:
            rings(f,[p,q],('64914a','5c8a3e','7ea848')[(k*7+j)%3],k in (0,len(body)-2))
    for p,q in zip(tops,tops[1:]):
        if hypot(p[0]-q[0],p[1]-q[1])<2.6:
            f.tube(p,q,.006,rail,n=3)
    row.finish()
for x,d,a,p in ((16.1,-106.2,.3,'point'),(18.9,-104.9,2.8,'lean'),(17.8,-110.6,-.4,'point')):
    person(f,x,d,malda(x,d),a,p,.43,None,None,'23252b')
f.draw('Mahastia',0,0,0)


def haystack(f,x,d,h=1.25):
    """Hay stacked round a pole, the way it was always kept here."""
    z=malda(x,d)
    lathe(f,x,d,[(z-.05,.42),(z+.1*h,.51),(z+.28*h,.55),(z+.46*h,.51),(z+.64*h,.4),(z+.8*h,.25),(z+.92*h,.11),(z+h,.04)],'d9b455',15,x)
    f.vertical(x,d,z+.9*h,z+1.18*h,.02,'8c5f3c',n=4)
    beteta.append((x,d,.6))


f=city_parts()
for x,d,h in ((-21.9,-70.2,1.3),(-20.3,-71.1,1.15),(-18.9,-70.3,.95),(24.6,-88.8,1.25),(26.1,-89.7,1.1)):
    haystack(f,x,d,h)
for x,d,a in ((10.9,-88.4,.2),(11.3,-88.8,1.4),(11.9,-88.2,2.6),(12.4,-88.7,.8),(12.,-89.2,4.),(12.8,-89.4,5.)):     # hens
    g=Local(f,x,d,malda(x,d),a,.3)
    g.tube((-.2,0,.3),(.16,0,.32),.16,('f4ead6','b8642f','8a4a2a')[int(10*a)%3],.12,n=6)
    g.tube((.14,0,.36),(.24,0,.62),.08,('f4ead6','b8642f','8a4a2a')[int(10*a)%3],.06,n=5)
    g.block(.25,0,.72,.1,.03,.08,'d8261c')
    g.tube((-.2,0,.36),(-.38,0,.58),.1,'4a3a30',.03,n=5)
    for y in (-.05,.05):
        g.vertical(0,y,0,.2,.015,'e0a83a',n=3)
g=Local(f,*yard(5.6,-2.2),malda(*yard(5.6,-2.2)),farm[3]+.5)     # a small red tractor
g.block(.25,0,.46,.9,.32,.3,'c3202b')
g.block(-.35,0,.42,.5,.42,.2,'c3202b')
g.block(-.42,0,.62,.3,.3,.06,'2b2d33')
g.vertical(.5,.1,.6,.95,.02,'2b2d33',n=5)
for x,r in ((-.42,.34),(.52,.2)):
    for y in (-.32,.32):
        g.tube((x,y-.07,r),(x,y+.07,r),r,'2b2d33',n=13)
        g.tube((x,y-.08,r),(x,y+.08,r),r*.55,'f4c64a',n=9)
g.tube((-.1,0,.55),(-.02,0,.82),.02,'2b2d33',n=4)
archivolt(g,-.02,-.01,.84,.09,.09,.02,.02,'2b2d33',9,0,tau)
f.draw('Baserriko tresnak',0,0,0)
beteta.append((*yard(5.6,-2.2),.9))
dry_wall(kurba([(11.6,-98.2),(14.6,-99.),(19.6,-98.2),(25.,-96.6),(31.,-94.2)],4),.32,.2)


# The terrace with its railing, where everybody stops to look at the museum.
group('30  •  Begiratokia')
bx,bd,bz=balcony
rx,ry=5.3,2.65
rim=[(rx*cos(t),ry*sin(t)) for t in (k*tau/40 for k in range(40))]
f=city_parts()
g=Local(f,bx,bd,bz)
rings(g,[[(x*1.03,y*1.03,z) for x,y in rim] for z in (-1.1,-.06)],'Harri lehorra')
rings(g,[[(x*k,y*k,z) for x,y in rim] for z,k in ((-.06,1.05),(.03,1.05))],'d9cbb2')
rings(g,[[(x*.985,y*.985,z) for x,y in rim] for z in (.0,.042)],flags)
rings(g,[[(x*r,y*r,z) for x,y in ((cos(k*tau/16),sin(k*tau/16)) for k in range(16))] for z,r in ((.03,1.),(.2,1.),(.21,.86))],'d9cbb2')
lathe(g,0,0,[(.2,.86),(.25,.8)],'Lorategia',16)             # a round bed with a seat of stone
row=TreeSpan(bx,bd,bz,crowns)
for k in range(74):
    r,t=.8*sqrt((k+.5)/74),2.4*k
    flower(xyz(bx+r*cos(t),bd+r*sin(t),bz+.23),wood.uniform(.13,.22),(13,13,15,18)[int(4.9*r)%4])
row.finish()
last=None
for k in range(-2,25):                                     # the railing, open towards the viewer where the path arrives
    t=k*pi/22
    x,y=(rx-.15)*cos(t),(ry-.13)*sin(t)
    if k%6==0 or k in (-2,24):
        g.block(x,y,.36,.26,.26,.72,'d9cbb2')
        g.block(x,y,.74,.32,.32,.06,'fffaf0')
    else:
        g.vertical(x,y,.03,.56,.026,'2f5f55',n=5)
    if last:
        for h,r in ((.2,.012),(.33,.012),(.46,.012),(.57,.03)):
            g.tube((*last,h),(x,y,h),r,'2f5f55',n=4)
    last=(x,y)
for k in range(23):                                        # everybody leans on the railing
    t=.2+2.75*k/22+folk.uniform(-.04,.04)
    if k in (4,11,17):
        continue
    x,y=(rx-.45)*cos(t),(ry-.42)*sin(t)
    person(g,x,y,.045,pi/2+folk.uniform(-.3,.3),('lean','lean','stand','lean','point','stand')[k%6])
for k,a in enumerate((.3,1.1,2.3,3.4,4.3,5.2,5.7)):        # some sit round the bed
    person(g,.94*cos(a),.94*sin(a),-.07+.045,a+folk.uniform(-.3,.3),'chair')
for x,y,a in ((-2.55,2.02,1.5),(.75,2.28,1.6),(3.2,1.86,1.7)):
    child(g,x,y,.045,a)
for x,a in ((-3.3,.3),(3.35,-.25)):                        # telescopes on posts
    h=Local(g,x,1.72-.1*(x>0),.045,pi/2+a)
    h.vertical(0,0,0,.42,.035,'2f5f55',n=6)
    h.tube((-.12,0,.45),(.16,0,.49),.07,'b9bdc4',.055,n=8)
person(g,-3.25,1.4,.045,pi/2+.25,'lean')
for x,y,a,n in ((-1.65,1.35,pi/2,2),(1.35,1.4,pi/2,3)):
    bench(g,x,y,.045,a,n,.95)
for k,(x,y) in enumerate(((-4.1,-.35),(-2.9,-1.45),(-2.8,.35),(2.85,-1.5),(4.1,-.45),(2.85,.3))):
    table(g,x,y,.045,(3,4,2,4,3,3)[k],folk.uniform(0,1.5))
    sunshade(g,x,y,.045,.68,.96,*(('c3202b','fff4dc'),('fff4dc',None),('2f7d62','fff4dc'),('fff4dc',None),('c3202b','fff4dc'),('f0b43a','fff4dc'))[k])
for x,y,a,p in ((1.8,-.6,.4,'walk'),(2.,-.35,.4,'walk'),(-1.9,.2,2.6,'walk'),(1.6,.5,3.,'stand'),(1.85,.75,-2.,'stand'),(-3.1,1.3,1.2,'walk'),(2.9,1.3,2.2,'stand'),(-1.6,-.9,1.5,'stand'),(-1.3,-1.1,1.9,'point'),(-.4,-1.7,1.5,'walk'),(.9,-1.8,1.7,'walk'),(1.2,-1.75,1.7,'walk')):
    person(g,x,y,.045,a,p)
for x,y,a in ((2.1,-.75,.5),(-1.7,.5,2.6),(-.1,-1.6,1.4)):
    child(g,x,y,.045,a,'walk')
masts=[(-4.4,1.2),(-1.6,2.36),(1.6,2.36),(4.4,1.2),(3.8,-1.68),(-3.8,-1.68)]
for x,y in masts:
    g.vertical(x,y,0,1.62,.026,'2f5f55',n=5)
for p,q in ((0,1),(1,2),(2,3),(3,4),(4,5),(5,0),(1,5),(2,4)):
    bulbs(g,(*masts[p],1.6),(*masts[q],1.6),13,.12)
f.draw('Begiratokia',0,0,0)
beteta.extend((bx+2.7*k,bd,2.85) for k in (-1,0,1))
for x,y in ((-2.2,.2),(2.2,.2)):
    lamp('Begiratokia',xyz(bx+x,bd+y,bz+1.5),23.,.34,'ffc98c')


def ikurrina(x,d,z,h=3.1,l=.98,turn=-.3):
    """The flag of the country on a white pole: red, a green saltire below a white cross."""
    b=city_parts()
    lathe(b,0,0,[(0,.075),(.08,.075),(.1,.032),(h,.014)],white,6)
    lathe(b,0,0,[(h,.02),(h+.035,.036),(h+.07,.012)],'e3a32a',6)
    b.draw('Haga',x,d,z)
    nx,nz=26,18
    def at(i,j):
        u,v=i/nx,j/nz
        return .014+l*u,.1*l*u*sin(6.4*u+.5*v+x),-.62*l*v-.09*l*u*u
    def tone(i,j):
        u,v=(i+.5)/nx-.5,(j+.5)/nz-.5
        if abs(u)<.045 or abs(v)<.07:
            return 'fffaf0'
        return '2f8a4b' if abs(abs(u)-abs(v))<.062 else 'd5202f'
    b=city_parts()
    for m in ('d5202f','fffaf0','2f8a4b'):
        quads=[(i,j) for i in range(nx) for j in range(nz) if tone(i,j)==m]
        points=sorted({(i+a,j+c) for i,j in quads for a in (0,1) for c in (0,1)})
        index={p:k for k,p in enumerate(points)}
        b.add([at(*p) for p in points],[(index[i,j],index[i,j+1],index[i+1,j+1],index[i+1,j]) for i,j in quads],m)
    b.draw('Ikurriña',x,d,z+.985*h,turn+.12*sin(3*x))['breeze']=1.


ikurrina(bx-5.9,bd+1.5,malda(bx-5.9,bd+1.5))
x,d,z=on_track(-2.5,-2.9)
ikurrina(x,d,malda(x,d),2.6,.82)

beteta.append((3.1,-85.6,2.7))                             # room for the dance
# People on the meadows: rugs in the grass, an ice cart, dogs, walkers on the paths.
group('31  •  Arratsaldea')
f=city_parts()
for x,d,a,n,c in ((-.6,-73.4,.2,3,1),(1.6,-75.4,-.2,2,0),(-1.,-77.8,.3,4,0),(2.2,-80.6,.1,2,1),(.2,-83.4,-.3,3,0),(3.6,-84.8,.2,3,1),(5.6,-87.8,.1,2,0),(.6,-88.6,.2,4,1),(3.2,-90.9,-.2,2,1),(-1.6,-92.4,.1,3,0),(6.2,-93.4,.3,2,0),(1.4,-94.8,.1,3,1),(-2.6,-97.6,-.2,2,0),
                  (-3.4,-104.2,.2,3,1),(-4.9,-108.8,.1,4,0),(-1.9,-109.4,-.2,2,1),(1.1,-108.6,.2,3,1),(4.4,-109.8,.1,4,0),(6.9,-107.2,-.2,2,1),(-3.6,-113.6,.1,3,1),(-.4,-114.4,.2,2,0),(3.2,-115.,-.1,3,1),(5.6,-118.,.2,2,0),(.6,-119.4,.1,3,0),
                  (11.4,-72.6,-.3,3,1),(10.2,-76.2,.1,2,0),(12.6,-77.8,.2,3,1),(11.6,-112.4,.2,2,1),(-10.4,-74.4,.3,3,1),(-12.8,-71.6,-.1,2,0),(-11.,-93.4,.2,4,1),(-12.6,-117.4,.1,3,1),(-15.2,-119.6,-.2,2,0),(-14.4,-123.,.2,3,1)):
    if libre(x,d,.5):
        picnic(f,x,d,malda(x,d),a,n,c)
        beteta.append((x,d,.75))
g=Local(f,8.6,-97.6,malda(8.6,-97.6)+.02,-.2)              # an ice cart beside the terrace
g.block(0,0,.27,.86,.46,.34,'fff4dc')
g.block(0,0,.455,.94,.54,.035,'c3202b')
for x0 in (-.27,.27):
    for y in (-.23,.23):
        g.tube((x0,y-.03,.13),(x0,y+.03,.13),.13,'2b2d33',n=10)
sunshade(g,0,.02,.47,.66,.66,'c3202b','fff4dc')
person(g,-.1,.46,0,-pi/2,'point',top='fffaf0')
for k,(u,v) in enumerate(((.1,-.52),(-.2,-.78),(-.1,-1.08),(-.4,-1.3))):
    (child if k%2 else person)(g,u,v,0,1.4+.2*k)
beteta.append((8.6,-97.6,1.1))
for x,d,a,m in ((-2.4,-75.6,.6,'8a5a34'),(4.2,-88.6,2.4,'2f2a28'),(-1.4,-106.4,-.4,'d8c3a0'),(2.9,-111.6,1.8,'b98a52')):
    dog(f,x,d,malda(x,d),a,m,.2)
for line,n,side in ((main,40,.42),(track,8,.3),(shepherd,8,.1)):   # walkers keep to the right
    for k in range(n):
        i=min(len(line)-2,int((k+folk.random())*(len(line)-1)/n))
        (x,d),(X,D)=line[i],line[i+1]
        a=atan2(D-d,X-x)+(pi if k%2 else 0)
        for j in range(folk.choice([1,2,2,3]) if line is main else 1):
            u,v=plane(x,d,a,.08*j,-side-.21*j+.1)
            (child if j==2 else person)(f,u,v,malda(u,v)+.036,a+folk.uniform(-.15,.15),'walk')
for i,s,m in ((9,1,'c8402f'),(27,-1,'3f7f96'),(61,1,'2b2d33')):
    (x,d),(X,D)=main[i],main[i+1]
    a=atan2(D-d,X-x)+(pi if s>0 else 0)
    bicycle(f,*plane(x,d,a,0,-.3),malda(x,d)+.04,a,m)
for i,s,n in ((14,1,2),(24,-1,2),(40,1,1),(66,-1,2)):
    a=norabide(main,i)
    x,d=plane(*main[i],a,0,s*1.25)
    bench(f,x,d,malda(x,d),a-s*pi/2,n)
f.draw('Arratsaldea • jendea',0,0,0)
# A round dance on the meadow, in white with red sashes, to flute and drum.
f=city_parts()
cx,cd=3.1,-85.6
for k in range(14):
    a=k*tau/14
    x,d=cx+1.45*cos(a),cd+1.45*sin(a)
    z=malda(x,d)
    person(f,x,d,z,a+pi,'hands',.44,'fffaf0','fffaf0','c3202b')
    f.vertical(x,d,z+.195,z+.23,.054,'c3202b',n=6)
for x,d,a in ((cx+2.4,cd+.5,3.4),(cx+2.3,cd-.1,3.)):
    z=malda(x,d)
    person(f,x,d,z,a,'point',.44,'fffaf0','2b2d33','23252b')
    f.tube((x-.12,d,z+.24),(x-.2,d,z+.24),.07,'c99a63',n=8)
for k in range(15):                                        # the onlookers
    a=2.1+3.1*k/14+folk.uniform(-.08,.08)
    r=2.25+folk.uniform(0,.35)
    x,d=cx+r*cos(a),cd+r*sin(a)
    (child if k%5==2 else person)(f,x,d,malda(x,d),a+pi+folk.uniform(-.3,.3),'stand')
f.draw('Soka-dantza',0,0,0)

# A few light trees, flowers at the paths, hydrangeas at the walls.
group('32  •  Zuhaitzak')
for x,d,h,tint,w in ((-12.2,-91.4,3.9,OAK,1.1),(-4.6,-99.6,2.9,PLANE,1.05),(12.4,-82.2,2.6,OAK,1.),(1.4,-70.8,2.5,PLANE,1.),(-6.3,-71.6,2.7,OAK,1.),
                     (21.6,-86.6,3.3,OAK,1.05),(24.6,-91.8,3.,PLANE,1.05),(-18.,-68.2,2.6,PLANE,1.),(-24.9,-78.6,3.1,OAK,1.05),(9.6,-75.6,2.5,PLANE,1.),(2.6,-126.,3.,PLANE,1.)):
    if libre(x,d,.3):
        tree(x,d,h,tint,w)
for x,d in ((-23.6,-93.4),(-21.6,-94.8),(-19.7,-92.6),(-12.6,-108.4),(-13.6,-111.2),(-12.,-113.2),(-21.6,-112.4),(-20.6,-116.2),(-22.6,-118.6),(21.2,-82.),(23.8,-83.4),(26.4,-85.4),(20.2,-79.2)):
    if libre(x,d,.3):
        apple(x,d,wood.uniform(1.6,2.))
for u,v,r,b in ((-3.3,-2.75,.42,16),(-2.55,-2.85,.36,20),(2.55,-2.8,.4,16),(3.3,-2.6,.36,17),(-3.5,-1.4,.4,20)):       # hydrangeas
    bush(*yard(u,v),r,b,farm[2])
for x,d,r,b in ((-2.7,-98.3,.36,20),(-3.3,-101.1,.42,16),(-3.7,-102.3,.36,17),(-3.2,-103.5,.42,20),(-2.3,-104.7,.36,16),(-3.9,-66.9,.4,17),(1.1,-66.6,.4,16),(1.7,-67.2,.32,20)):
    bush(x,d,r,b)
for x,d,a0,b0,turn,blooms in ((3.4,-73.6,1.1,.45,-.3,(13,14,15)),(-.4,-80.6,1.3,.45,.2,(17,15,18)),(2.,-97.8,3.1,.34,0,(13,18,16)),(8.6,-90.2,.4,1.4,.1,(18,13,15)),(7.2,-82.2,1.2,.4,.5,(17,16,15)),
                              (-1.1,-105.4,1.5,.42,-.1,(16,15,18)),(3.6,-105.2,2.6,.4,.05,(13,14,18)),(8.6,-112.4,.45,1.7,.2,(17,13,15)),(2.2,-112.4,1.7,.5,.1,(18,15,13)),(-1.6,-117.4,1.9,.6,0,(17,16,18)),(8.,-119.4,.5,1.5,.3,(13,18,15))):
    bed(x,d,a0,b0,turn,int(3*x)%7,blooms)
for k in range(74):                                        # drifts of daisies, buttercups and longer grass
    x,d=wood.uniform(-24.,12.),wood.uniform(-122.,-67.)
    if not libre(x,d,.7):
        continue
    row=TreeSpan(x,d,malda(x,d),crowns)
    tone=(15,18,15,17)[k%4]
    for j in range(16):
        u,v=x+wood.gauss(0,.75),d+wood.gauss(0,.6)
        p=xyz(u,v,malda(u,v))
        if j%2:
            s,t=xyz(.036,0,0),xyz(0,.02,.034)
            q=p+up*.06
            crowns.face([q-s,q-t,q+s,q+t],tone)
        else:
            a=wood.uniform(0,pi)
            s,e=xyz(cos(a),sin(a),0)*.03,xyz(wood.uniform(-.05,.05),0,wood.uniform(.12,.2))
            crowns.face([p-s,p+s,p+e+s*.2,p+e-s*.2],wood.choice((1,2,3,10)))
    row.finish()
for i in range(6,len(main)-10):                            # borders in flower lead to the terrace
    for side in (-1,1):
        if (i//4+(side>0))%3==0 or not all(hypot(main[i][0]-x,main[i][1]-d)>1.6 for x,d in ((bx+5.8,bd),)):
            continue
        a=norabide(main,i)
        x,d=main[i]
        row=TreeSpan(x,d,malda(x,d),crowns)
        for k in range(6):
            u,v=plane(x,d,a,wood.uniform(0,.8),side*wood.uniform(1.,1.34))
            flower(xyz(u,v,malda(u,v)),wood.uniform(.14,.24),(13,15,18,17,14,16)[(i//4+(side>0))%6])
        row.finish()
boughs.draw('Crown clusters • adarrak',0,0,0)
crowns.flush('Crown clusters • Artxanda')['breeze']=.36
for i,s,p in ((4,1,0),(15,-1,11.),(29,1,0),(42,-1,0),(56,1,13.),(69,-1,0)):
    x,d=plane(*main[i],norabide(main,i),0,1.15*s)
    lantern(x,d,malda(x,d),1.45,p)
for s,e in ((3.,1),(17.,1),(31.,1),(45.,1),(57.,1)):
    x,d,z=on_track(s,e*(fork(s)+1.25))
    lantern(x,d,malda(x,d),1.35)
