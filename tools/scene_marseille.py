"""Marseille • rows of pointus and rigging beneath the Bonne Mère.

The quay is laid out on a gentle diagonal. The masts lead towards the
clock tower on the right of the church, with enough water between the
pontoons to keep the reflections intact at the limits of the camera.
"""
from math import radians, tau, hypot
from random import Random

from city_districts import District, ridge
from city_kit import city_paving
from city_plots import Plots, fit_plot
from civic import arch, archivolt, frieze, lathe, rings, saloon, strollers, tricolour, tyre_offset
from hillside import aim_camera, color

distance, pitch, target = 218.6, 7.32, 5.122
aim_camera(xyz(0, -distance*cos(radians(pitch)), target+distance*sin(radians(pitch))),
           pitch, 394.4)
sc['orbit_target'] = tuple(xyz(0., 0., target))
summer = Random(1840)
uniform, choice = summer.uniform, summer.choice
anchor = -.616, 12.134, 5.168
turn = -.407
ct, st = cos(turn),sin(turn)


def hilltop(x,y,z):
    return (anchor[0]+x*ct-y*st, anchor[1]+y*ct+x*st, anchor[2]+z)


def on_hill(group, name, x=0, y=0, z=0, rot=0):
    return group.draw(name,*hilltop(x,y,z),turn+rot)


group('11  •  La Bonne Mère')
for name,tone,base,grain in [
        ('Calcaire','ffead4','dfc7aa',(12,8,11)),
        ('Florence','647c78','193130',(5,5,14)),
        ('Corniche','fff6df','e7cead',(7,8,12)),
        ('Molasse','e4cda7','b68c65',(4,6,12)),
        ('Porte','512c22','221b19',(6,7,.9)),
        ('Lauze','8a7766','584539',(4.125,7.61,3.447)),
        ('Bibémus','eab58c','b57b5a',(5.7,4.361,5.345)),
        ('Pierres','c9a482','786552',(9.354,10.14,6.73)),
        ('Chapelle','dad3b5','857e69',(4.362,4.361,6.363))]:
    surface(name,tone,.62,texture=(base,grain,.014))
surface('Dorure','ffc142',.292,.713,('cc741e',(4.114,5.75,4.4),.018),.395)
surface('Zinc','5b696c',.442,.357,('3a4859',(2.51,6.353,4.312),.021))
surface('Ambre','ffa342',.244,.392,('a04a17',(6.733,3.632,7.47),.013),1.641)
shell, emerald, edge, honey = 'Calcaire','Florence','Corniche','Molasse'
iron, zinc, gilded, core = '293037','Zinc','Dorure','Ambre'
sand, old, earth = 'Bibémus','Pierres','Lauze'
city_bond(material(old),True)
panes = ['curtain','smoke','amber','honey','cool','cool','cool','smoke']


def course(b,x,y,z,dx,dy,n,pitch,timber=shell,green=emerald):
    for i in range(n):
        b.block(x,y,z+(i+.5)*pitch,dx,dy,pitch,timber if i%2==0 else green)


def cross(b,x,y,z,a,m):
    b.vertical(x,y,z,z+1.53*a,.078*a,m,n=7)
    b.tube((x-a*.552,y,z+a),(x+a*.552,y,z+a),.081*a,m,n=6)


def roundel(b,x,y,z,r,m):
    b.tube((x,y,z),(x,y+.083,z),r,m,n=16)
    archivolt(b,x,y-.027,z,r,r,.144*r,.043,edge,18,0,tau)


def lancet(b,x,y,z,w,h,fill,trim=edge,n=8):
    arch(b,x,y,z,w,h,.5*w,fill,n)
    archivolt(b,x,y-.049,z+h-.5*w,.521*w,.531*w,.095*w,.103,trim,n)
    for s in [-1,1]:
        b.vertical(x+s*.564*w,y-.014,z,z+h-.5*w,.057*w,trim,n=6)


# The battered fort below the sanctuary has a bastion at either end.
fort = city_parts()
outline = [(-5.174,-1.69),(-3.097,-1.956),(-2.773,-2.726),(.687,-2.726),
           (.979,-2.395),(4.067,-2.421),(4.267,-2.859),(5.477,-2.472),
           (5.858,.723),(4.124,1.327),(3.176,1.116),(2.875,2.714),
           (-3.442,2.225),(-4.116,1.451),(-5.274,.846)]
rings(fort,[[(x*k,y*k,z) for x,y in outline] for z,k in
            [(-2.532,1.193),(-.365,.996),(-.248,1.012),(-.084,1.015),(-.018,1.023)]],old)
for (x,y),(r,s) in zip(outline,outline[1:]+outline[:1]):
    d = hypot(x-r,y-s)
    n = max(1,int(d/.217))
    for i in range(n):
        p,q = x+(r-x)*i/n,y+(s-y)*i/n
        fort.vertical(p,q,-.093,.18,.044,honey,n=5)
    fort.tube((x,y,.195),(r,s,.195),.053,edge,n=5)
    fort.tube((x,y,-.034),(r,s,-.034),.089,shell,n=6)
for x in [4.847,-4.514]:
    fort.vertical(x,-1.669,.036,2.584,.028,iron,.017,6)
    tricolour('Pavillon • Marseille',*hilltop(x,-1.669,2.583),.677,
               ('153e83','white','c63232'),-.227,vertical=True)
for j in range(36):
    y = 2.245-j*.151
    z = -.07-j*.057
    fort.block(6.46,y,z-.095,1.051,.161,.16,honey)
    for s in [-1,1]:
        if j%2==0:
            fort.vertical(6.46+s*.493,y,z-.167,z+.269,.041,shell,n=6)
for t in [-1,1]:
    fort.tube((6.46+.493*t,2.352,.176),(6.46+.493*t,-3.071,-1.819),.036,shell,n=6)
    fort.tube((6.46+.479*t,2.364,-.118),(6.46+.479*t,-3.144,-2.214),.095,old,n=6)
fort.block(5.938,2.316,-.304,2.128,1.317,.488,shell)
fort.block(5.142,1.761,-.475,.807,1.686,.796,old)
on_hill(fort,'Fort • esplanade')


# Nave above the lower crypt. Recesses, mouldings, paired lights and
# narrow courses of white and green stone continue around the tower.
nave = city_parts()
nave.block(-.491,0,.345,7.217,2.392,.735,honey)
nave.block(-.498,0,.711,7.33,2.513,.146,edge)
course(nave,-.424,0,.788,6.986,1.829,11,.119)
nave.block(-.398,0,2.121,7.081,1.986,.131,edge)
frieze(nave,-.496,0,[(2.18,7.049,2.081),(2.636,6.616,.302)],'Chapelle')
for t in [-1,1]:
    for j in range(9):
        x = -.53+(j-4)*.773
        nave.block(x,t*1.143,.358,.134,.32,.59,shell)
        if j<8:
            y = -1.208 if t<0 else 1.229
            lancet(nave,x+.39,y,.066,.463,.507,choice(['smoke','curtain','Porte']))
    for j in range(5):
        x = .097+(j-2)*.713
        course(nave,x,.919*t,.775,.168,.268,11,.133)
        nave.block(x,.905*t,2.254,.227,.366,.117,edge)
        if j<4:
            y = -.944 if t<0 else .982
            lancet(nave,x+.358,y,.989,.431,.91,iron)
            for s in [-1,1]:
                lancet(nave,x+.359+s*.099,y-.039,1.012,.139,.577,core,shell)
            roundel(nave,x+.363,y-.043,1.718,.089,gilded)
    nave.vertical(-3.944,t*.773,.761,1.978,.417,edge,n=10)
    nave.vertical(-3.944,t*.773,1.961,2.354,.471,'Chapelle',.073,n=12)
nave.vertical(-3.746,0,.019,1.993,.972,shell,n=14)
for k in range(5):
    nave.vertical(-3.746,0,.828+k*.233,.934+k*.233,.979,emerald,n=14)
lathe(nave,-3.746,0,[(1.93,1.025),(2.061,.971),(2.294,.791),(2.474,.277)],'Chapelle',16)
on_hill(nave,'Basilique • chapelles et nef')

# Drum and round dome with a band of paired windows.
cupola = city_parts()
course(cupola,0,0,.796,2.185,2.233,13,.121)
for s in [-1,1]:
    for t in [-1,1]:
        course(cupola,1.032*s,1.029*t,.786,.329,.333,15,.124)
        cupola.vertical(1.039*s,1.041*t,2.599,2.721,.251,shell,n=8)
        cupola.vertical(1.039*s,1.041*t,2.717,3.093,.189,edge,n=8)
        cupola.vertical(1.039*s,1.041*t,3.086,3.249,.226,zinc,.054,n=8)
        cross(cupola,1.039*s,1.041*t,3.21,.147,gilded)
for x in [-.522,0,.522]:
    lancet(cupola,x,-1.148,1.039,.356,1.088,iron)
    lancet(cupola,x,-1.196,1.147,.204,.843,core,shell)
roundel(cupola,0,-1.156,2.356,.174,zinc)
for k in range(9):
    z = 2.372+k*.126
    cupola.vertical(0,0,z,z+.128,1.103,shell if k%2==0 else emerald,n=16)
for k in range(16):
    a = k*tau/16+pi/16
    w = city_parts()
    lancet(w,0,0,2.568,.249,.786,choice([core,iron,'smoke']))
    w.block(0,-.023,3.399,.384,.143,.068,edge)
    on_hill(w,'Tambour • vitrail',-2.409+1.094*sin(a),-1.094*cos(a),0,a)
cupola.vertical(0,0,3.451,3.586,1.214,edge,n=24)
dome = [(3.572,1.156),(3.816,1.074),(4.146,.826),(4.362,.526),(4.468,.112)]
start = len(cupola.fs)
lathe(cupola,0,0,dome,zinc,32)
stop = len(cupola.fs)-2
for j in range(16):
    a = j*tau/16
    for k in range(len(dome)-1):
        cupola.tube(*[((r+.011)*sin(a),(r+.011)*cos(a),z+.009) for z,r in dome[k:k+2]],
                    .023,'77848b',n=6)
cupola.vertical(0,0,4.442,4.649,.153,edge,.098,n=10)
cross(cupola,0,0,4.64,.323,gilded)
skin = on_hill(cupola,'Basilique • coupole',-2.409)
for i in range(start,stop):
    skin.data.polygons[i].use_smooth = True

# Bell chamber above the porch. All four faces have working openings
# between the masonry piers. A freestanding bell sits inside this space.
tower_x = 2.804
belfry = city_parts()
belfry.block(0,0,.346,2.194,2.172,.751,old)
belfry.block(0,0,.746,2.287,2.218,.171,shell)
course(belfry,0,0,.826,1.696,1.696,16,.134)
belfry.block(0,0,2.976,1.771,1.771,.136,edge)
course(belfry,0,0,3.041,1.753,1.751,3,.113)
for s in (-1,1):
    for t in (-1,1):
        course(belfry,.787*s,.787*t,.748,.283,.283,17,.132)
        belfry.block(s*.771,t*.771,3.107,.304,.304,.326,shell)
        belfry.block(s*.735,t*.735,4.082,.275,.275,1.349,edge)
        belfry.vertical(.812*s,.824*t,3.303,4.402,.106,honey,n=7)
        belfry.vertical(.753*s,.756*t,4.746,5.147,.16,shell,.052,8)
        cross(belfry,.753*s,.756*t,5.142,.144,gilded)
for i in range(4):
    a = pi*.5*i
    f = city_parts()
    if i==1:
        arch(f,0,-.923,.081,1.038,1.372,.526,'Porte')
        archivolt(f,0,-1.078,.912,.539,.565,.097,.167,edge,12)
        for s in [-1,1]:
            f.vertical(s*.57,-1.022,.044,.936,.076,edge,n=8)
        for j in range(5):
            f.block(0,-1.386-j*.11,.159-.031*j,1.05,.239,.067,honey)
    for x in [-.222,.222]:
        lancet(f,x,-.868,1.644,.312,.824,iron)
        arch(f,x,-.881,1.739,.186,.587,.091,core)
    roundel(f,0,-.871,2.675,.194,shell)
    roundel(f,0,-.903,2.675,.134,'timber')
    f.block(0,-.882,3.33,1.918,.186,.115,shell)
    f.block(0,-.814,4.621,1.787,.154,.349,emerald)
    for side in [-1,1]:
        f.vertical(.527*side,-.849,3.412,4.147,.065,shell,n=8)
        f.block(side*.527,-.849,4.151,.188,.211,.099,honey)
    for j in range(11):
        archivolt(f,0,-.943,4.128,.473,.473,.166,.296,
                  shell if not j%2 else emerald,2,pi*j/11,pi*(j+1)/11)
    for j in range(9):
        f.block((j-4)*.192,-.928,4.702,.115,.103,.142,shell)
    on_hill(f,'Clocher • façade',tower_x,rot=a)
belfry.block(0,0,4.864,1.964,1.964,.155,edge)
lathe(belfry,0,0,[(3.493,.303),(3.564,.273),(3.65,.226),(4.057,.158),(4.132,.036)],
      'bronze',16)
belfry.vertical(0,0,3.414,3.601,.056,iron,n=6)
belfry.vertical(0,0,4.047,4.85,.067,'timber',n=7)
lathe(belfry,0,0,[(4.914,.785),(5.107,.692),(5.401,.64),(5.503,.728),
                    (5.569,.762),(5.68,.566)],shell,16)
for j in range(12):
    a = j*tau/12
    belfry.vertical(.646*cos(a),.646*sin(a),5.051,5.424,.097,emerald,n=6)
belfry.vertical(0,0,5.658,5.826,.456,edge,.349,12)
# Gilded, wind-folded mantle. Both hands cradle the smaller figure.
lathe(belfry,0,0,[(5.826,.256),(5.916,.211),(6.147,.159),(6.448,.116),
                   (6.559,.177),(6.676,.147),(6.716,.082),(6.821,.106),
                   (6.918,.066)],gilded,12,stretch=.886)
for k in range(7):
    a = k*tau/7
    belfry.tube((.207*cos(a),.207*sin(a),5.894),
                (.116*cos(a+.361),.116*sin(a+.361),6.547),.042,gilded,.025,5)
belfry.vertical(0,0,6.889,6.971,.102,gilded,.117,n=8)
belfry.tube((.02,0,6.545),(.209,-.134,6.454),.082,gilded,.059,8)
belfry.tube((.179,-.144,6.463),(.224,-.121,6.751),.084,gilded,.068,8)
belfry.tube((.173,-.141,6.685),(.303,-.097,6.617),.041,gilded,.018,6)
belfry.vertical(.223,-.121,6.738,6.832,.056,gilded,.048,8)
on_hill(belfry,'La Bonne Mère',tower_x)

# Limestone knoll in front of the southern foothills. Narrow gullies
# leave teeth in the western ridge below the lookout.
def roche(x,d):
    a,b = x-anchor[0], d-anchor[1]
    h = 4.684*exp(-((a+.16*b)/10.938)**2-(b/7.56)**2)
    h += .154*sin(.637*a+1.11*b)+.164*cos(1.712*a+.634*b)
    h += .081*sin(4.673*a+1.313*b)+.049*cos(8.52*a-.341*b)
    return .232+h*min(1.,max(0.,(d-1)*.729))*min(1.,max(0.,(27.-d)*.539))*min(1.,max(0.,(27.-abs(x))*.5))


surface('Garrigue','9c9856',.822,texture=('694d32',(.952,1.342,3.836),.073))
grid_mesh('Castle slopes and paving',248,167,lambda i,j:xyz(-28+i*.233,1+j*.16,
          roche(-28+i*.233,1+j*.16)),'Garrigue')
# A rough ring of cream crags steps down from the parapet on every side.
def outcrop(b,x,d,z,w,h):
    n = summer.randrange(5,9)
    a = uniform(-2.14,3.14)
    outline = [(uniform(.84,1.18)*cos(a+j*tau/n),uniform(.729,1.023)*sin(a+j*tau/n))
               for j in range(n)]
    body = []
    for v,r in [(-.64,1.2),(.371,1.018),(.738,.698),(1.01,.314)]:
        body.append([(x+w*(u*r-.35*s*v),d+w*(s*r+.133*v),z+h*(v+uniform(-.199,.105)))
                     for u,s in outline])
    rings(b,body,choice([old,'Chapelle',honey,'baa48b','95897f']))


crags = city_parts()
for j in range(323):
    a = j*2.3997
    f = uniform(.848,1.517)
    x,d,_ = hilltop(f*6.123*cos(a),f*3.501*sin(a),0)
    z = roche(x,d)
    outcrop(crags,x,d,z-.071,uniform(.21,.653),uniform(.251,min(1.18,5.16-z)))
crags.draw('La Garde • falaises',0,0,0)

for x,y,z,watt,tint,look in [
        (3.176,-2.181,1.103,32.73,'ffbd7d',(2.714,-.629,1.773)),
        (1.842,-2.171,4.056,16.33,'ffda98',(2.785,-.111,4.143)),
        (4.707,-.263,2.981,16.77,'ffe8c0',(2.827,0,3.342)),
        (3.66,-.851,5.678,4.136,'ffc247',(2.762,-.097,6.751)),
        (-2.034,-3.884,2.717,34.69,'fec982',(-2.418,0,2.184)),
        (-3.679,-1.992,4.675,17.463,'bdd7ff',(-2.529,0,3.663)),
        (-1.394,-6.677,-.744,32.49,'ffaf61',(-1.967,-1.611,-.776))]:
    lamp('Sanctuaire • lumière',xyz(*hilltop(x,y,z)),watt,1.178,tint,xyz(*hilltop(*look)))

group('12  •  Le Vieux-Port')
heading = .126
quay_c,quay_s = cos(heading),sin(heading)


def wharf(x,d):
    return quay_c*x-quay_s*d,-6.373+quay_c*d+quay_s*x


def dock(body,name,x=0,d=0,z=0,rot=0):
    return body.draw(name,*wharf(x,d),z,heading+rot)


nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .039
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .089
ramp = nt.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('0c465f'),color('32959c')


def mare(i,j):
    d = -159.4+j*.205
    x = (i-188)*.334*(1.+d/distance)
    phase = .813*sin(x*.729+.056*d)+.448*sin(x+.842*d)
    z = .022*sin(1.87*d-.732*x+phase)+.006*cos(3.612*d+.623*x)
    z += .005*sin(d*7.321+x*.549-.46*phase)+.004*cos(d*4.841-1.076*x+phase)
    return xyz(x,d,z)


grid_mesh('Méditerranée',376,812,mare,'Fjord')
surface('Quai','d7c5b2',.689,texture=('95897b',(5.63,3.161,8.789),.011))
city_paving(material('Quai'),.469,.314,heading-yaw)
def quay_plane(i,j):
    x = i-63
    # Finish beneath the Prado slope before the baked distance. On the
    # last tab a slab continuing up the ridge leaves a dark horizontal lip.
    v = j/72.*(46.47-x*quay_s)/quay_c
    u,d = wharf(x,v)
    return xyz(u,d,.314-.179*max(0.,d-38.17)**2)


grid_mesh('Road bed',126,72,quay_plane,'Quai')
pier = city_parts()
pier.block(0,.277,-.029,121,.523,.682,old)
pier.block(0,.122,.407,121,.344,.094,'Quai')
for i in range(145):
    pier.block((i-72)*.637,.082,.395,.625,.36,.142,choice([shell,'Quai','stone']))
dock(pier,'Quai de Rive Neuve')

# Rive Neuve, between the restaurant terraces and the low plaster houses
# of the hillside. The shutters, canvas shades and weathered stone are
# separate from the glazing and catch the light from the west.
group('13  •  Les terrasses')
shades = ['bd3929','244d72','227462','f2cb68','cc4a3b','296776','f0d5a1']
tints = ['f0b55d','df8347','f8d785','f9dfa4','e69e76','c97859',
         'f2b891','e9c694','dda970','efd2b1','dfa362','edb987']
cane = ['376f79','53674c','859c9e','394e51','658781','8a5647','38665b','62798f']
roof = ['b45438','d3663b','de8c60','ba684b','ad5b36','cc6d4f']
copings = []
for j,(t,o) in enumerate([('f89363','a43c19'),('cd6b41','8c3618'),('e1966c','a5512e'),
                          ('cc8056','914526'),('f27f4d','a35336')]):
    tile = city_bond(surface('Tuiles '+str(j),t,.719,texture=(o,(4.31,8.473,6.242),.021)))
    node = tile.node_tree.nodes['Brick Texture']
    node.inputs['Brick Width'].default_value = .117
    node.inputs['Row Height'].default_value = .053
    node.inputs['Mortar'].default_value = color('843921')
    node.inputs['Mortar Size'].default_value = .004
    copings.append(tile)
facades = []


def frontage(x,d,w,depth,h,floors,bays,tint,accent,awning):
    house = city_parts()
    house.block(0,depth/2,h/2,w,depth,h,tint)
    house.block(0,depth/2,.373,w+.047,depth+.051,.784,choice([old,honey,sand]))
    house.block(0,depth/2,.796,w+.059,depth+.097,.058,shell)
    house.block(0,depth/2,h-.094,w+.061,depth+.134,.061,shell)
    house.block(0,depth/2,h-.043,w+.104,depth+.139,.045,old)
    step = w/bays
    pitch = (h-.827)/(floors-1)
    detail = abs(x)<18
    for k in range(bays):
        u = (k+.5)*step-w/2
        if abs(x)<26:
            arch(house,u,-.039,.031,.791*step,.61,.143,choice(panes))
            archivolt(house,u,-.094,.502,.398*step,.151,.041,.11,shell,8)
            for t in [-1,1]:
                house.block(u+t*.174*step,-.061,.289,.021,.057,.496,'timber')
        else:
            house.block(u,-.033,.347,.74*step,.066,.594,choice(panes))
        for l in range(floors-1):
            z = .809+(l+.5)*pitch
            a,r = .433*step,.637*pitch
            house.block(u,-.008,z,a+.073,.047,r+.059,shell)
            house.block(u,-.032,z,a,.039,r,choice(panes))
            if detail:
                house.block(u,-.052,z,.023,.055,r,shell)
                house.block(u,-.056,z+.094,.519*step,.041,.021,'linen')
                house.block(u,-.045,z-.536*r,a+.05,.179,.043,shell)
            if summer.random()<.813:
                for t in [-1,1]:
                    house.block(u+t*a*.736,-.061,z,.173*step,.062,r+.034,accent)
            elif summer.random()<.56:
                house.block(u,-.061,z,a*.936,.053,r,accent)
            if detail and l==0 and k%2==0:
                house.block(u,-.126,z-.39*pitch,.803*step,.3,.047,shell)
                house.block(u,-.266,z-.016,.801*step,.037,.032,iron)
                for b in range(7):
                    house.block(u+.131*step*(b-3),-.262,z-.188*pitch,.015,.021,pitch*.376,iron)
                house.block(u,-.19,z-.299*pitch,.427*step,.112,.087,'tile')
                for b in range(5):
                    house.vertical(u+.083*step*(b-2),-.181,z-.279*pitch,z-.09*pitch,.052,
                                   choice(['67852e','496327','ba3142','edb8b7']),n=5)
    for t in [-1,1]:
        for j in range(3):
            for l in range(floors-1):
                v = (j+.5)*depth/3
                z = .819+(l+.536)*pitch
                house.block(t*(w*.5+.014),v,z,.038,.268,pitch*.662,choice(panes))
    house.block(0,-.175,.667,w-.065,.453,.129,awning)
    house.block(0,-.404,.608,w-.061,.04,.061,'linen')
    if detail:
        for i in range(9):
            u = (i-4)*w*.109
            house.block(u,-.184,.744,w*.027,.429,.034,'cream')
    terrace = choice([True,False,False,False,False,False])
    if terrace:
        for v in [0,depth]:
            house.block(0,v,h+.089,w,.076,.216,honey)
        for t in [-1,1]:
            house.block(t*w/2,depth/2,h+.089,.093,depth,.216,honey)
        house.block(w*.122,depth*.593,h+.149,.476,.633,.321,choice(tints))
    else:
        frieze(house,0,depth*.5,[(h,w+.092,depth+.173),
               (h+uniform(.242,.478),w*.876,.177)],choice(copings))
    chimney = uniform(-w*.38,w*.38)
    house.block(chimney,.47*depth,h+.295,.183,.271,.606,choice([shell,honey,sand]))
    house.block(chimney,.47*depth,h+.591,.197,.289,.065,'brick')
    dock(house,'Rive Neuve • maisons',x,d,.297)
    facades.append((x,w,awning))


for lo,hi in [(-47.54,-18.54),(-17.053,-7.981),(-6.812,2.865),(4.416,16.34),(18.287,48.331)]:
    u = lo
    while hi-u>.58:
        w = uniform(1.914,3.274)
        if hi-u<w+1.339: w = hi-u
        n = summer.randrange(4,6)
        h = .793+(n-1)*uniform(.485,.606)
        if -3.44<u<6.34:
            n,h = 5,uniform(2.59,2.897)
        frontage(u+w/2,3.087+uniform(-.041,.125),w-.122,uniform(2.15,2.707),h,
                 n,round(w/.723),choice(tints),choice(cane),choice(shades))
        u += w

asphalt = city_parts()
asphalt.block(0,1.741,.321,96,1.23,.012,'706b66')
for j in range(151):
    u = (j-75)*.572
    asphalt.block(u,1.692,.335,.263,.031,.008,'e8d9af')
for s in [-1,1]:
    asphalt.block(0,1.744+s*.644,.326,96,.051,.026,'stone')
    asphalt.block(0,1.744+s*.553,.338,96,.023,.012,'efe2c9')
for x in [-17.485,-7.368,3.627,17.268]:
    for i in range(5):
        asphalt.block(x,1.741+(i-2)*.211,.345,.53,.132,.011,'f3e6cf')
dock(asphalt,'Ground cover • voie')

def promenade(at,count,lo,hi,near,far,z,scale,obstacles,groups):
    """Keep the groups between the coping and the next line of furniture."""
    for i in range(count):
        x,y,n = uniform(lo,hi),uniform(near,far),choice(groups)
        span = (n*.4+.04)*scale
        # Try alternate positions along the same stretch of pavement.
        for j in (0,-1,1,-2,2,-3,3):
            u = x+j*span
            if lo<=u<=hi and obstacles.reserve(u,y,span,span):
                yield (*at(u,y),z,n)
                break


cafes = city_parts()
pedestrians = Plots()
for k,(x,w,m) in enumerate(facades):
    front = w*.834
    if k%5!=0:
        # Awning shared by a pair of bistros, with its own under-lighting.
        cafes.block(x,2.666,.942,front,.658,.052,m)
        cafes.block(x,2.351,.89,front,.045,.113,m)
        for s in [-1,1]:
            cafes.vertical(x+s*front*.461,2.362,.312,.944,.024,'timber',n=5)
        if abs(x)<27.6:
            for j in range(4):
                u = x+front*.219*(j-1.5)
                cafes.vertical(u,2.56,.34,.465,.021,'iron',n=5)
                cafes.vertical(u,2.56,.464,.487,.128,'white',n=8)
            lamp('Marseille • terrasse',xyz(*wharf(x,2.688),.756),.469,.362,'ff942f',
                 xyz(*wharf(x,2.444),.36))
    if k%3:
        city_tree(*wharf(x+w*.474,2.568),.314,uniform(1.11,1.706),1.44,well=True)
    else:
        city_lamp(*wharf(x,1.016),.314,.892,power=.267)
        pedestrians.reserve(x,1.016,.139,.139)
for i in range(73):
    x = (i-36)*1.172
    cafes.vertical(x,.224,.408,.534,.037,'iron',n=7)
    cafes.vertical(x,.224,.509,.564,.062,'iron',n=7)
    cafes.vertical(x,-.074,.069,.327,.057,'timber',n=7)
for u in [-21,-15,-11.043,-9.645,-5.296,-3.181,.883,2.083,5.554,8.923,10.574,14.529,19.,24.36]:
    y = choice([1.459,1.94])
    body = choice(['d1d9dc','ba3e29','36405c','acb8cc','42658c','fff5ef','c4ac96'])
    cafes.block(u,y,.458,.677,.286,.153,body)
    cafes.block(u,y,.559,.437,.249,.132,'cool')
    cafes.block(u,y,.632,.354,.253,.037,body)
    for a in [-1,1]:
        for b in [-1,1]:
            cafes.tube((u+.211*a,y+.118*b,.398),(u+.211*a,y+.154*b,.398),.071,'iron',n=8)
dock(cafes,'Marseille • marché')
strollers('Passants • quai',882,
          promenade(wharf,84,-22.15,24.16,.54,.939,.314,.268,pedestrians,(1,2,2,3)),
          ['305580','477d77','f4c554','f88749','ffd49a','f5ede4','403c47','da4d35'],scale=.268)

# From the old façades to the hill. The streets climb in short steps
# across the slope. Above them is a saddle of stunted pines, scrub and
# white outcrops. The fort is deliberately left clear of the back rows.
group('14  •  Les quartiers de la colline')
lots = Plots()
lots.reserve(13.36,4.52,7.63,4.08,-.331)
streets = []
for j,(v,opacity) in enumerate([(6.807,.025),(9.182,.059),(11.773,.093),(14.461,.121),
                                (17.271,.15),(20.05,.18),(22.8,.211),(25.683,.241),
                                (28.721,.277),(32.152,.315),(36.6,.369),(40.216,.485)]):
    district = District('Le Roucas Blanc • ruelles',1608+j,opacity)
    u = -45.3+uniform(-2.3,1.71)
    while u<46:
        w = uniform(2.688,4.652)
        w *= .776 if j<5 else (.912-.054*(j-5))
        # Leave a lane between the first row and the backs of the cafés.
        x,d = wharf(u+w*.5,v+uniform(-.17,.184)+(.47 if j==0 else .19 if j==1 else 0))
        a,b = x-anchor[0],d-anchor[1]
        level = roche(x,d) if 1<d<27 and abs(x)<26.88 else .317
        base = max(.2,level-.541)
        if j==0:
            base = .282
        if j>8:
            base = .211+.101*sin(x*.446)
        h = uniform(1.937,3.834)*(1.013-.053*max(0,j-3))
        if abs(a)<7.43 and j<=2:
            h = uniform(2.318,2.897)
        # The houses step around, rather than onto, the steepest part
        # of the hill. Keep the pale stone skirt visible above the roofs.
        climb = (a/9.42)**2+(b/7.06)**2
        if climb<2.16:
            h = min(h,1.993+.481*(climb-1.))
        if climb>1 and (not 9.1<x<18.83 or d>9.32):
            depth = uniform(1.683,2.096)
            wall,cover = choice(tints),choice(copings if j<4 else roof)
            skew = uniform(-.124,.137)
            width,b = fit_plot(w+.046,depth,skew,.072)
            streets.append((district,x,d,base,width,b,h,wall,cover,heading+skew,
                            uniform(.229,.631),choice([1,1,2,3])))
        u += w+uniform(.057,.273)
    if j>3:
        for side in (-1,1):
            x = side*uniform(17.65,29.816)
            if not j%3:
                h,m,a = uniform(4.712,6.761),choice([zinc,'tile']),uniform(-.615,-.213)
                lots.reserve(x,v-6.78,1.88,1.88,a)
                district.lantern(x,v-6.78,.192,h,1.351,shell,m,dome=j==6,rot=a)

plinths = city_parts()
for district,x,d,base,w,b,h,wall,cover,a,rise,count in streets:
    if not lots.reserve(x,d,w+.135,b+.135,a):
        continue
    if base>.314:
        # The sharp limestone slope can drop more than a storey across a
        # plot. Extend the footings below the stepped street to the quay.
        half,depth=w/2+.021,b/2+.021
        rings(plinths,[[(x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a),z)
                        for u,v in ((-half,-depth),(half,-depth),(half,depth),(-half,depth))]
                       for z in (.268,base+.008)],old)
    district.house(x,d,base,w,b,h,max(2,round(h/.738)),wall,cover,a,
                   style='hip',rise=rise,bays=max(2,round(w*1.416)),
                   chimneys=count,roof_detail=district.haze<.12)
plinths.draw('Roucas Blanc • soubassements',0,0,0)
# St Victor above the western end of the basin. The two deeply recessed
# belfries and slit windows are cut into squat ochre volumes.
abbey = city_parts()
abbey.block(-.307,0,1.559,6.382,2.433,3.263,old)
frieze(abbey,-.307,0,[(3.134,6.516,2.539),(3.767,5.673,.189)],choice(copings))
for j in range(8):
    x = -.385+(j-3.5)*.716
    abbey.block(x,-1.208,1.549,.182,.331,3.238,honey)
    if j<7:
        lancet(abbey,x+.341,-1.261,1.24,.186,1.334,'Porte',honey,6)
for x,h in [(-3.082,4.339),(2.516,4.772)]:
    abbey.block(x,0,h/2,1.187,3.393,h,honey)
    abbey.block(x,-.154,h-.159,1.361,3.742,.137,old)
    for s in [-1,1]:
        lancet(abbey,x+s*.247,-1.711,h-1.027,.283,.75,'Porte',old)
        for y in [-1.451,1.554]:
            abbey.block(x+s*.541,y,h*.521,.217,.248,h+.025,old)
        for y in [-.858,.18,1.217]:
            abbey.block(x+s*.601,y,h-.668,.037,.261,.619,iron)
    for t in range(5):
        abbey.block(x+(.27*t-.54),-1.706,h+.019,.104,.166,.274,honey)
    cross(abbey,x,-1.307,h,.359,iron)
abbey.draw('Abbaye Saint-Victor',13.672,4.465,.253,-.331)
lamp('Abbaye • fort',xyz(13.981,.94,2.147),18.75,1.768,'ffb362',xyz(13.394,4.432,2.296))

# Shape the crowns of the pines as flattened umbrellas. Slim cypresses
# frame the paths up to the top of the hill.
pines,shrub = city_parts(),city_parts()
leaf_shades = ['2f5129','415226','334125','5a6c28','576425','36573b','50602a']
for j in range(229):
    a = j*2.399
    r = uniform(1.027,1.93)
    x,d,z = hilltop(6.506*r*cos(a),4.016*r*sin(a),0)
    if x>4.27 and 8.26<d<11.76:
        continue
    z = roche(x,d)-.169
    h = uniform(.816,1.814)
    clear = lots.reserve(x,d,h*.23,h*.23)
    if summer.random()<.373:
        h *= 1.055
        rad = h*uniform(.076,.132)
        shade = choice(leaf_shades)
        if clear:
            lathe(shrub,x,d,[(z,rad*.41),(z+.32*h,rad),(z+.68*h,rad*.784),(z+h,.012)],shade,7)
    elif summer.random()<.42:
        if clear:
            city_tree(x,d,z,h,1.62,blocks=lots)
    else:
        top = z+h
        if clear:
            pines.vertical(x,d,z,top-.103,h*.034,'Bark',h*.014,6)
        for k in range(5):
            u = x+.23*h*cos(k*tau/5)
            v = d+.231*h*sin(k*tau/5)
            height = top+uniform(-.102,.184)
            shade = choice(leaf_shades)
            if not clear: continue
            pines.tube((x,d,z+h*.514),(u,v,height-.036),h*.024,'Bark',h*.013,n=5)
            lathe(shrub,u,v,[(height-h*.169,.091*h),(height-.058*h,.24*h),
                             (height+.013*h,.276*h),(height+.138*h,.146*h)],
                  shade,7)
pines.draw('Pins • écorce',0,0,0)
shrub.draw('Pinus pinea • calanques',0,0,0)
for j in range(24):
    x = (j-11.5)*2.761
    d = 8.422+uniform(-3.248,3.486)
    if abs(x)>17:
        h = uniform(2.156,3.417)
        for offset in (0,-.8,.8,1.6,-1.6):
            if lots.reserve(x,d+offset,.421,.421):
                city_tree(x,d+offset,max(.314,roche(x,d+offset))-.083,h,1.437,blocks=lots)
                break

ridge('Prado',1775,45.1,1.815,.919,.488,('7a7853','476147'),trees=317)
ridge('Mazargues',1765,57.2,1.611,.813,.564,('756955','4f6948'),trees=262)
ridge('Cassis',1766,69.418,1.36,1.264,.665,('b49d98','675f66'),trees=113)
ridge('Marseilleveyre',1767,85.274,.263,1.338,.769,('879fbc','615e79'))

group('15  •  Les pointus')
# Two profiles share their waterline. A broad transom and fin keel on
# the yachts, curved and sharply lifted stems on the local inshore boats.
wooden = ['286055','387b86','29557f','c8412a','daa03b','709e98','dae6da']
fibreglass = ['eee6d8','f8f2e8','eee4d2','315988','faf2dc','fdfaf4','46868e']
sailcloth = ['f5eee4','cba36d','e7e4dd','d88657']
surface('Enseigne','ffbe66',.236,.36,glow=2.7)
surface('Écume','d6eeec',.486,glow=.118)
surface('Cellules','2d466d',.276,.281,('15274b',(12.,6.,8.),.007))
surface('Passerelle','386077',.213,.146,glow=.232)
surface('Cabine','ffe1ae',.356,glow=2.31)


def voilier(u,v,length,bearing,*,fishing=False,detail=False,set_sail=False,mooring=None):
    b = city_parts()
    size = length
    beam = uniform(.126,.159)*size if not fishing else .177*size
    paint = choice(wooden if fishing else fibreglass)
    trim = choice(['white','cream','cb5e33'] if fishing else ['24426d','bd7638','336d76'])
    cabin = choice(panes)
    planks = choice(['bd8a53','e3c69f','d1a77a','ae794b'])
    hull = [(-.498,.622),(-.314,.909),(.013,1.),(.284,.784),(.417,.476),(.505,.026)]
    if fishing:
        hull = [(-.514,.046),(-.421,.581),(-.244,.957),(.093,1.),(.347,.824),(.483,.227),(.525,.023)]
    perimeter = [(x,-r) for x,r in hull]+list(reversed(hull))


    def sheer(x):
        return max(0.,abs(x+.023)-.229)**2*(.712 if fishing else .344)


    def level(z,rx,ry):
        return [(x*rx*size,r*ry*beam,(z+sheer(x))*size) for x,r in perimeter]


    rings(b,[level(-.089,.792,.358),level(-.008,.956,.841),level(.048,.988,.958),
             level(.086,1.,1.)],paint)
    rings(b,[level(.083,1.006,1.013),level(.1,1.011,1.018)],trim)
    rings(b,[level(.099,1.,1.),level(.108,1.,1.)],'joinery')
    rings(b,[level(.106,.928,.884),level(.116,.936,.894)],planks if fishing else 'efe6cd')
    mast_height = uniform(1.14,1.516)*size
    if fishing:
        for k in range(4):
            b.block((k-1.5)*.189*size,0,.127*size,.048*size,beam*1.442,.018*size,planks)
        for sign in [-1,1]:
            b.vertical(size*(.486 if sign>0 else -.477),0,.097*size,.196*size,
                       size*.018,'timber',.011*size,6)
        b.block(.238*size,0,.159*size,.218*size,beam*1.252,.067*size,
                choice(['2a5168','3d7a75','7b8c89']))
        # Three bands on the reel. Keep their sides separate, even on
        # the smallest boats at the far end of the harbour.
        for base,top,r,tone in ((.122,.133,.049,'eacf8a'),(.129,.148,.041,'754433'),
                                (.144,.155,.049,'eacf8a')):
            b.vertical(-.329*size,.49*beam,base*size,top*size,r*size,tone,n=10)
        if detail:
            b.tube((-.437*size,-beam*.19,.157*size),(.268*size,beam*.331,.212*size),
                   .009*size,'timber',n=6)
            b.tube((-.401*size,beam*.41,.152*size),(.234*size,-beam*.189,.21*size),
                   .009*size,'timber',n=6)
            b.block(-.203*size,0,.15*size,.138*size,.167*size,.054*size,choice(wooden))
            b.vertical(-.028*size,0,.157*size,.452*size,.015*size,'timber',n=6)
            b.vertical(-.028*size,0,.419*size,.465*size,.012*size,'Enseigne',n=5)
    else:
        silver = 'e5ddba'
        frieze(b,-.041*size,0,[(.115*size,.416*size,1.584*beam),
                               (.188*size,.361*size,1.368*beam)],'white')
        b.block(-.061*size,0,.174*size,.294*size,beam*1.481,.029*size,'244054')
        b.block(-.061*size,0,.201*size,.333*size,beam*1.548,.021*size,'white')
        b.block(-.329*size,0,.123*size,.172*size,1.052*beam,.029*size,choice(wooden))
        b.vertical(.074*size,0,.18*size,mast_height,.0104*size,silver,.0076*size,n=6)
        if detail or summer.random()<.239:
            b.vertical(.074*size,0,mast_height-.007*size,mast_height+.024*size,.014*size,'Enseigne',n=6)
        boom = Vector((-.358,.096 if set_sail else 0,.283))*size
        swivel = Vector((.074,0,.266))*size
        peak = Vector((.074*size,0,mast_height))
        b.tube(boom,swivel,.011*size,'slate',n=5)
        for x in [-.48,.491]:
            cleat = Vector((x,0,.11+sheer(x)))*size
            b.tube(cleat,peak,.0037*size,iron,n=4)
        b.tube((.074*size,-beam,mast_height*.586),(.074*size,beam,mast_height*.586),
               .0071*size,silver,n=4)
        if set_sail:
            # Cut both sails from their three actual attachment points.
            # The jib follows the forestay. Its sheet and the boom are
            # eased out on the same side, with a little draft in each panel.
            def sail(left,right,head):
                cloth=choice(sailcloth)
                rows=[]
                for j in range(8):
                    f=j/8
                    row=[]
                    for i in range(7):
                        t=i/6
                        p=left.lerp(right,t).lerp(head,f)
                        p.y+=size*.087*sin(t*pi)*sin(f*pi)*(1-f)
                        row.append(p)
                    rows.append(row)
                faces=[(j,j+1,j+8,j+7) for j in range(49) if j%7!=6]
                faces.extend((49+k,50+k,56) for k in range(6))
                b.add([p for row in rows for p in row]+[head],faces,cloth)
                for j in (2,4,6):
                    for p,q in zip(rows[j],rows[j][1:]):
                        b.tube(p,q,.0019*size,'linen',n=4)
            jib = Vector((.129,.087,.211))*size
            sail(jib,cleat.lerp(peak,.021),cleat.lerp(peak,.862))
            b.tube(jib,(.014*size,.894*beam,.116*size),.0032*size,'linen',n=4)
            sail(boom.lerp(swivel,.033),swivel.lerp(boom,.016),swivel.lerp(peak,.977))
            b.tube(boom.lerp(swivel,.11),(-.342*size,0,.137*size),.0036*size,'linen',n=4)
        else:
            b.tube((-.348*size,0,.301*size),(.073*size,0,.277*size),.022*size,
                   choice(['314f78','d7c99e','708bac','f9f5e4']),.034*size,6)
        if detail:
            for s in [-1,1]:
                b.tube((.071*size,.926*beam*s,.12*size),(.074*size,.96*beam*s,.584*mast_height),
                       .0027*size,iron,n=4)
                b.tube((.075*size,.96*beam*s,.584*mast_height),(.074*size,0,.917*mast_height),
                       .0024*size,iron,n=4)
                for k in range(4):
                    x = (-.146+.063*k)*size
                    b.block(x,.735*beam*s,.173*size,.014*size,.053*beam,.034*size,'timber')
                for k in range(6):
                    x,r = hull[k]
                    floor = (.112+sheer(x))*size
                    b.vertical(x*size,s*beam*r,floor,floor+.055*size,.0035*size,'zinc',n=4)
                    if k>0:
                        b.tube(last,(x*size,s*beam*r,floor+.054*size),.0027*size,'white',n=4)
                    last = (x*size,s*beam*r,floor+.054*size)
            b.vertical(-.446*size,0,.123*size,.347*size,.005*size,'timber',n=5)
            for j,m in enumerate(['153e83','white','c63232']):
                b.add([((-.446-t*.027)*size,.019*sin(1.41*t)*size,
                        (.344-t*.007-y*.059)*size) for t,y in [(j,0),(j+1,0),(j+1,1),(j,1)]],
                      [(0,1,2,3)],m)
    if set_sail:
        # A pool of deck light on the lower panels and two broken trails
        # of foam on either side of the keel.
        a = bearing+heading
        ox,od = wharf(u,v)
        def at(x,y,z):
            return xyz(ox+size*(x*cos(a)-y*sin(a)),od+size*(x*sin(a)+y*cos(a)),z*size)
        lamp('Voilier • au pied du mât',at(-.219,-.134,.203),.584*size**2,.092*size,
             'ffca87',at(-.062,.012,.563))
        for side in (-1,1):
            def wave(t,r):
                return (.407-t)*size,side*((.437+t)*beam+.081*t*size+r),.047+.009*sin(t*14)
            for a0,a1 in ((0.,.272),(.292,.584),(.671,.823),(.836,1.12),(1.31,1.51)):
                b.face([wave(a0,0),wave(a0,.061),wave(a1,.031),wave(a1,0)][::side],'Écume')
    if mooring:
        # Both ends belong to real fittings. Bring the shore attachment
        # into the boat's axes so the line follows the individual yaw.
        x,d,z = mooring
        ox,od = wharf(u,v)
        c,s = cos(heading+bearing),sin(heading+bearing)
        x,d = (x-ox)*c+(d-od)*s,(d-od)*c-(x-ox)*s
        a = -.423*size
        y = (.293 if d>0 else -.293)*beam
        rim = (.118+sheer(-.423))*size
        b.vertical(a,y,rim-.031,rim+.039,.022,iron,n=6)
        b.tube((a,y,rim+.025),(x,d,z),.009,'linen',n=4)
    dock(b,'Pointu • liseré' if fishing else 'Voilier • haubans',u,v,0,bearing)


def ponton(origin,start,orientation,l,rows,both=True):
    c,s = cos(orientation),sin(orientation)
    deck = city_parts()
    deck.block(0,0,.067,.498,l-.036,.148,'timber')
    deck.block(0,0,.183,.546,l,.084,choice(['c29260','b8a591','ccae90']))
    for sign in [-1,1]:
        deck.block(sign*.231,0,.249,.051,l-.015,.048,'e2d8bc')
        for j in range(6):
            y = (j-2.5)*(l-.119)/5.
            deck.vertical(sign*.238,y,-.191,.435,.059,'timber',n=7)
            deck.vertical(sign*.238,y,.377,.444,.064,edge,n=7)
    for j in range(int(l/.244)):
        deck.block(0,(j+.5)*.244-l/2,.229,.387,.012,.008,'timber')
    dock(deck,'Estacade',origin+s*l*.5,start-c*l*.5,0,orientation)
    for j in range(rows):
        # Leave turning room beside the angled finger pier, especially
        # at the first berth where the port bow points at the quay.
        y = -(1.379+j*(l-2.26)/(rows-1))
        for side in ([-1,1] if both else [-1]):
            if summer.random()<.21:
                continue
            length = uniform(1.471,2.713)
            x = side*(.432+.5*length)
            aa = orientation+uniform(-.091,.106)+(pi if side<0 else 0)
            tx,ty = origin+c*x-s*y,start+s*x+c*y
            end = wharf(origin+c*side*.23-s*y,start+s*side*.23+c*y)
            voilier(tx,ty,length,aa,fishing=summer.random()<.23,
                    detail=abs(tx)<8.518 and j%3==0,mooring=(*end,.243))
    if abs(origin)<18.:
        lamp('Lanterne • estacade',xyz(*wharf(origin+s*l,start-c*l),.886),.766,.264,'ffaf69')


for i,u in enumerate([-34.33,-26.142,-18.314,-10.8,-2.93,5.54,13.741,22.404,31.721]):
    ponton(u,-.058,-.227,uniform(12.418,18.795),9 if i%3 else 8)
# The middle of the channel remains open for the ferry and visiting craft.
for u,v,l,r,f in [(-8.256,-19.764,1.798,.047,True),(-2.632,-23.861,2.831,-.584,True),
                  (12.379,-25.969,3.661,.382,False),(-18.727,-31.474,4.769,.487,False),
                  (-1.339,-41.85,4.678,-.347,False),(-12.567,-38.294,2.019,1.063,True),
                  (15.451,-46.631,3.975,2.491,False),(-14.8,-44.36,3.01,.134,True),
                  (-5.261,-57.358,2.116,.634,True)]:
    voilier(u,v,l,r,fishing=f,detail=True,set_sail=-44.<v< -25. and u>-16 and not f)


def ferry(u,v,bearing):
    """A double-ended solar catamaran crossing to the Quai Rive Neuve."""
    b = city_parts()
    # Curved white cheeks, a black rub rail and the boarding apron at
    # either end of the passenger deck. The hulls part below the apron.
    for side in (-1,1):
        for profile,paint in [(((-.185,.084,2.071),(.065,.183,2.31)),'1c2b37'),
                              (((.061,.187,2.314),(.214,.202,2.33),(.401,.154,2.224)),'white')]:
            rings(b,[[(l*cos(a),side*.562+r*sin(a),z) for a in (tau*i/24 for i in range(24))]
                     for z,r,l in profile],paint)
        b.block(0,side*.701,.187,3.957,.088,.18,'white')
        b.block(0,side*.745,.089,3.931,.034,.042,iron)
        b.block(side*2.108,0,.205,.448,.891,.119,iron)
        b.block(side*2.315,0,.212,.061,.582,.091,'white')
        for y in (-.518,.518):
            b.tube((side*2.17,y,.304),(side*2.051,y,.894),.069,'white',.115,7)
            b.block(side*2.195,y,.38,.046,.084,.065,'Cabine')
        for y in (-.265,0,.265):
            b.block(side*1.915,y,.619,.055,.25,.512,'Passerelle')
        b.block(side*1.986,0,.519,.042,.773,.026,'Zinc')
        b.block(0,side*.651,.355,3.931,.077,.155,'white')
        for j in range(9):
            x = (j-4)*.459
            b.block(x,side*.659,.63,.035,.067,.548,'white' if j%4==0 else iron)
            if j<8:
                b.block(x+.229,side*.65,.446,.452,.034,.056,'Passerelle')
                b.block(x+.229,side*.652,.843,.45,.032,.094,'Passerelle')
                b.block(x+.229,side*.677,.76,.293,.025,.033,'Cabine')
                b.block(x+.229,side*.483,.372,.322,.195,.107,'276688')
                if (j+side)%5:
                    cloth = ('cd472f','e6c48c','459681','eeeadd','b55d49')[j%5]
                    b.vertical(x+.226,side*.481,.391,.586,.078,cloth,.093,7)
                    b.vertical(x+.221,side*.497,.581,.711,.063,'d0996b',.056,7)
                    b.vertical(x+.221,side*.497,.676,.737,.068,'56372e',.049,7)
        b.tube((-1.97,.704*side,.511),(1.97,.704*side,.511),.014,'white',n=5)
        # Navy cell strings on a shallow pitched roof.
        for j in range(8):
            x = (j-3.5)*.453
            for y in (.167,.483):
                b.face([(x+dx,side*(y+dy),1.088-.124*(y+dy))
                        for dx,dy in ((-.209,-.147),(.209,-.147),(.209,.147),(-.209,.147))][::side],
                       'Cellules')
    b.block(0,0,.275,4.213,1.438,.092,'white')
    b.block(0,0,.909,4.291,1.514,.097,'white')
    b.block(0,0,.962,4.005,1.437,.029,'Zinc')
    rings(b,[[(x,y,z) for y,z in ((-.662,.969),(.662,.969),(.662,1.),(0.,1.079),(-.662,1.))]
             for x in (-1.844,1.844)],'white')
    b.vertical(-1.917,0,.957,1.413,.021,'white',n=6)
    b.vertical(-1.917,0,1.413,1.488,.047,'Cabine',n=6)
    for i,m in enumerate(('214d81','white','d93b2c')):
        b.face([(-1.917-.156*k,.063*sin(1.7*k),1.382-.016*k-.259*j)
                for k,j in ((i,0),(i+1,0),(i+1,1),(i,1))],m)
    # Trailing ripples widen from the two bows, with foam between them.
    for s in (-1,1):
        for i in range(2):
            def trail(t,w):
                y = (.58+.162*t+.153*(1-exp(-2*t))) if i==0 else .496-.056*t
                return 2.19-t,s*(y+w),.051+.008*sin(2.3*t+s)
            for t,span in ((0.,.74),(.74,1.396),(2.182,1.51),(3.84,.414),(4.31,1.16),(5.56,.457),(6.243,.875)):
                if i and t<4.: continue
                b.face([trail(t,0),trail(t,.081+.021*i),trail(t+span,.025),trail(t+span,0)][::s],'Écume')
    dock(b,'Vieux-Port • traversée',u,v,0.,bearing)
    for x in (-1.421,0.,1.421):
        lamp('Ferry • salon',xyz(*wharf(u+x*cos(bearing),v+x*sin(bearing)),.712),1.14,.22,'ffbd73')


ferry(-8.12,-31.77,.507)


def goeland(x,d,z,size,turn,bank):
    """A gull turning on the breeze above the roofs."""
    b = city_parts()
    def p(a,v,h):
        return (a*cos(bank)-h*sin(bank))*size,v*size,(a*sin(bank)+h*cos(bank))*size
    rings(b,[[p(radius*cos(j*tau/8),v,h+.81*radius*sin(j*tau/8)) for j in range(8)]
             for v,radius,h in ((-.198,.029,.044),(-.127,.056,.03),(.017,.064,0.),(.134,.033,-.017))],
          'f9f4df')
    b.tube(p(0,-.19,.042),p(0,-.272,.028),.019*size,'e39942',.004*size,n=5)
    b.face([p(-.024,.085,0),p(.024,.085,0),p(.075,.236,-.041),p(-.075,.236,-.041)],'cdd4dc')
    for s in (-1,1):
        airfoil = []
        for a,v,h,chord in ((.025,-.06,.019,.161),(.214,-.104,.178,.17),(.389,-.124,.19,.142),
                            (.557,-.053,.147,.128),(.686,.046,.085,.079),(.784,.167,.019,.012)):
            airfoil.append([p(a*s,v+chord*f,h+camber) for f,camber in ((0.,0.),(.33,.025),(1.,-.01),(.35,-.012))])
        for j,(root,tip) in enumerate(zip(airfoil,airfoil[1:])):
            for k in range(4):
                n = (k+1)%4
                tone = '384354' if j>2 else ('a7b5c6' if k<2 else 'f5f5e8')
                b.face([root[k],tip[k],tip[n],root[n]][::s],tone)
    b.draw('Goélands • au-dessus des toits',x,d,z,turn)


goeland(5.59,-7.31,14.42,1.159,-.47,-.187)
goeland(8.58,4.46,11.96,.773,-.714,.274)
goeland(6.84,6.22,11.331,.614,-.32,.097)

# A small section of the near promenade enters the bottom left of
# the wide view. Keep open water in front of the chart on a tall phone.
group('16  •  La Consigne')
quay_turn = -1.158
ac,bs = cos(quay_turn),sin(quay_turn)


def waterside(x,d):
    return -5.67+ac*x-bs*d,-87.135+bs*x+ac*d


stonework,kerb = city_parts(),city_parts()
grid_mesh('Towpath',75,12,lambda i,j:xyz(*waterside(i*89/75-44.5,-36.+j*3.),.661),'Quai')
stonework.block(0,-.268,.228,89,.547,.841,old)
stonework.block(0,-.071,.574,89,.277,.09,honey)
for i in range(112):
    u = -43.364+i*.778
    stonework.block(u,-.171,.661,.764,.377,.124,choice([shell,'Quai',honey,'stone']))
    if i%3==0:
        stonework.vertical(u,-.037,.728,.886,.061,'iron',n=7)
        stonework.vertical(u,-.037,.821,.917,.077,'iron',n=7)
        stonework.vertical(u,.072,-.282,.576,.081,'timber',n=6)
    if i%8==0:
        city_lamp(*waterside(u,-.412),.661,1.489,power=1.519)
        city_planter(*waterside(u+2.421,-.617),.661,.984,.482,.274,rot=quay_turn)
    if i%4==0:
        city_tree(*waterside(u,-2.304),.661,uniform(1.82,3.402),1.293,well=True)
    if i%8==3:
        for a in range(3):
            stonework.block(u,-.562-.071*a,.863,.836,.064,.041,'timber')
            stonework.block(u,-.768,.924+a*.052,.849,.045,.049,'timber')
        for t in [-1,1]:
            stonework.block(u+.322*t,-.687,.761,.041,.216,.2,'iron')
            stonework.block(u+.322*t,-.778,.889,.041,.042,.275,'iron')
kerb.block(0,-4.677,.672,86,3.565,.017,'7b7274')
kerb.block(0,-2.714,.695,86,.218,.063,honey)
kerb.block(0,-6.525,.696,86,.226,.067,honey)
for k in range(61):
    kerb.block((k-30)*1.323,-4.653,.703,.479,.042,.008,shell)
stonework.draw('La Consigne • bancs',*waterside(0,0),0,quay_turn)
kerb.draw('Ground cover • chaussée',*waterside(0,0),0,quay_turn)
strollers('Pêcheurs • le quai',1873,
          promenade(waterside,47,-28.08,25.607,-1.843,-1.101,.661,.362,Plots(),(1,2,3)),
          ['a13a39','3c6a76','d8ccae','364e56','f1c585','5a783b'],scale=.362)
for j in range(13):
    x,d = waterside(-31.23+4.608*j,.899+uniform(.106,.349))
    u,v = x*quay_c+(d+6.373)*quay_s,(d+6.373)*quay_c-x*quay_s
    post = -43.364+2.334*round((43.364-32.13+4.608*j)/2.334)
    voilier(u,v,uniform(1.75,2.963),quay_turn-heading+uniform(-.234,.23),
            fishing=j%3!=1,detail=True,mooring=(*waterside(post,-.037),.816))

for x,d,size,rot in [(15.426,-61.312,2.132,-1.937),(12.023,-74.264,3.178,-.446),
                       (1.646,-82.077,2.41,1.971),(-7.616,-71.668,2.286,-.307),
                       (6.477,-93.623,2.483,-1.411)]:
    u,v = x*quay_c+(d+6.373)*quay_s,(d+6.373)*quay_c-x*quay_s
    voilier(u,v,size,rot,detail=True,fishing=x<7)

# Canvas, trestles and small baskets along the edge of the fish market.
# At the lowest angle one can also see behind the counters.
vendors = city_parts()
for i in range(16):
    x = (i-7.81)*3.44
    colour = choice(['1d6973','c04b30','efb451','e4dbc7','3b778c'])
    for t in [-1,1]:
        vendors.vertical(x+t*1.181,-7.928,.661,1.761,.032,'timber',n=5)
    vendors.block(x,-7.722,.901,2.374,.442,.48,choice(['f3e0ba','4e7773','586884']))
    vendors.block(x,-7.737,1.147,2.512,.569,.079,'linen')
    for j in range(6):
        u = x+(j-2.5)*.403
        vendors.block(u,-7.716,1.241,.348,.374,.117,choice(['eeb758','448391','f1d8ae']))
        vendors.block(u,-7.69,1.319,.307,.296,.062,choice(['c47834','7c9da3','ab5550','d9daba']))
    for j in range(10):
        u = x+(j-4.5)*.268
        m = 'f8f4d9' if j%2==0 else colour
        vendors.block(u,-7.689,1.777,.268,1.488,.069,m)
        vendors.block(u,-6.971,1.698,.268,.067,.141,m)
    if i%2:
        lamp('Marché aux poissons',xyz(*waterside(x,-7.519),1.599),.71,.476,'ffcc99',
             xyz(*waterside(x,-7.461),1.066))
vendors.draw('Les étals',*waterside(0,0),0,quay_turn)
for i in range(11):
    x = (i-5.47)*4.937
    y = -5.428 if i%3 else -3.913
    if i%4==0:
        continue
    length = uniform(1.143,1.412)
    saloon('Promenade • voitures',*waterside(x,y),.6805-tyre_offset(length),length,
           quay_turn+(pi if i%3 else 0),choice(['b44437','ebb34d','34607c','f5eada','437a68']))
panier = District('Panier • les toits',647,0.)
for i in range(8):
    x = (i-3.52)*7.052
    panier.house(*waterside(x,-12.679),.622,6.876,6.377,uniform(2.81,4.172),4,
            choice(tints),choice(copings),quay_turn,style='hip',rise=.812,bays=7,
            chimneys=summer.randint(1,4),roof_detail=True,skylights=True)
# A second row behind the first, or the quay ends in open water at the edge of a wide screen.
back = Random(1599)
for i in range(8):
    panier.house(*waterside((i-3.2)*7.052,-23.1+back.uniform(-.3,.3)),.622,6.876,6.1,back.uniform(3.,4.4),4,
            back.choice(tints),back.choice(copings),quay_turn,style='hip',rise=.812,bays=7,
            chimneys=back.randint(1,4),roof_detail=True,skylights=True)
for i in range(9):
    city_tree(*waterside((i-4.1)*4.6,-17.9),.661,back.uniform(1.5,2.2),1.2,well=True)
for x,d in [(-9.827,-7.081),(-1.636,-9.85),(4.446,-8.213),(11.342,-9.146)]:
    lamp('Port de plaisance',xyz(*wharf(x,d),2.524),2.173,1.044,'ffe1a1',xyz(*wharf(x,d),.168))

