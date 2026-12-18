"""A floating timber home in a Dutch reed bed. Run through landscapes.py."""
from math import radians
from country_homes import Frame, finish
from hillside import aim_camera, color, foliage, key, moments


# Keep the same eye and the entire pond in both camera variants. The long axis
# of the house runs down the frame to the right, the jetty crosses it at 90°.
elevation = 11.4
angle = radians(elevation)
aim_camera(xyz(0, -126*cos(angle), 3.13+126*sin(angle)), elevation, 475)
az = radians(-38.5)
ax = xyz(cos(az), sin(az), 0)
ay = xyz(-sin(az), cos(az), 0)
origin = xyz(-.55, .31, 0)


def house(x, y, z):
    return origin + ax*x + ay*y + up*z


def part(x, y, z, w, d, h, mat, bevel=.007, turn=0):
    return box(house(x,y,z), (w,d,h), mat, bevel, az-yaw+turn)


def post(x, y, bottom, top, r, mat, taper=None, n=12):
    return rod(house(x,y,bottom), house(x,y,top), r, mat, taper, n)


def rail(a, b, radius, mat, n=8):
    return rod(house(*a), house(*b), radius, mat, n=n)


group('10  •  Pontoons and landing')
surface('Edge of pontoon', '93887c', texture=('575558',(2,3,7),.035))
surface('Reclaimed azobé', '795439', texture=('342620',(13,12,.85),.049))
surface('Mooring cleat', '93929b', .36,.54)
surface('Weathered decking', 'c99769', texture=('8b5a3b',(1.1,11,12),.023))
surface('Sunlit larch', 'ecaf71', texture=('a36330',(.63,16,14),.019))
surface('Honey larch', 'dfa061', texture=('95532a',(.54,13,11),.016))
surface('Deep larch', 'd99254', texture=('8f4a26',(.74,14,13),.019))
surface('Brick red oak', '9e5a2c', texture=('5d331f',(.75,15,15),.011))
surface('Black zinc', '4a515c', .39,.28, ('282c37',(8,6,.4),.012))
surface('Folded zinc', '606b7e', .37,.39)
surface('Blackened steel', '27262a', .4,.55)
surface('Raw brass', 'cc984f', .34,.71)
surface('Natural flax', 'e6be8d', .69, texture=('b29272',(34,31,19),.003))
surface('Cane', 'f1d9ae', texture=('a97947',(27,26,12),.008))
surface('Ochre linen', 'c98142', texture=('a75830',(38,47,23),.003))
surface('Moss linen', '79764a', texture=('484b2b',(38,44,19),.004))
surface('Porcelain', 'fcf3db', .31)
surface('Heath ceramic', '858382', texture=('534c48',(21,18,7),.022))
surface('Candle', 'ffc779', glow=7)
surface('Lampshade', 'ffd9a3', glow=1.42)
surface('Fantail', 'ffe2ba', glow=1.03)
zinc, iron = 'Black zinc', 'Blackened steel'
timber = ('Sunlit larch','Honey larch','Honey larch','Deep larch')
deck = .635
part(.655,-.05,.116,10.27,6.36,.68,'Edge of pontoon',.045)
part(.655,-.05,.46,10.31,6.41,.107,'Reclaimed azobé',.021)
for y in (-3.247,3.147):
    part(.655,y,.529,10.34,.083,.144,'Weathered decking')
for x in (-4.513,5.823):
    part(x,-.05,.529,.083,6.49,.144,'Weathered decking')
for j in range(38):
    y = -3.277+(j+.5)*6.455/38
    # Continuous planks run under the cladding, with joints on the joists.
    cut = -.9+j%4*.668
    for a,b in ((-4.55,cut),(cut,5.86)):
        part((a+b)/2,y,deck-.038,b-a-.009,.162,.076,
             choose(['Weathered decking','Weathered decking','Floor']),.005)
for x,y in ((-4.81,-3.01),(-4.81,2.88),(5.51,3.42),(1.12,-3.5)):
    post(x,y,-.54,1.377,.175,'Reclaimed azobé',n=20)
    post(x,y,.047,.101,.18,iron,n=20)
    post(x,y,.52,.601,.185,iron,n=20)
    post(x,y,1.266,1.298,.18,'Fantail',n=20)
    post(x,y,1.294,1.429,.183,'Mooring cleat',n=20)
    post(x,y,1.423,1.538,.185,'Pearl',.034,n=20)
    lamp('Mooring light',house(x,y-.2,1.21),2.6,.133,'ffb362',house(x,y-.38,.013))

# Hinged gangway. The threshold, bearers and end caps share a single incline.
jetty = 2.04
walk_length = 13.3
def landing(t):
    return deck+.037+.026*t


for side in (-1,1):
    x = jetty+side*.599
    part(x,-3.33-walk_length/2,landing(walk_length/2)-.146,.117,walk_length,.169,
         'Reclaimed azobé').rotation_euler.x = -.026
    for i in range(9):
        t = .18+i*1.61
        z = landing(t)
        post(x,-3.33-t,z-.16,z+.68,.027,'Mooring cleat',n=8)
        if i == 8:
            continue
        if side < 0:
            rail((x,-3.33-t,z+.69),(x,-4.94-t,z+.732),.045,oak)
            rail((x,-3.33-t,z+.31),(x,-4.94-t,z+.352),.009,'Mooring cleat',n=6)
            if i in (1,4,7):
                part(x,-3.33-t,z+.621,.086,.129,.069,'Lampshade')
                lamp('Landing light',house(x+.042,-3.33-t,z+.584),1.48,.104,'ffb866')
        else:
            # A light steel cable on the open side keeps the view to the deck.
            rail((x,-3.33-t,z+.68),(x,-4.94-t,z+.722),.012,'Mooring cleat',n=6)
for i in range(77):
    t = (i+.5)*walk_length/77
    part(jetty,-3.33-t,landing(t)-.047,1.36,.164,.094,
         choose(['Floor','Weathered decking','Floor']),.006).rotation_euler.x = -.026
for side in (-1,1):
    for t in (6.61,12.79):
        post(jetty+side*.591,-3.33-t,-.329,landing(t)-.125,.088,'Reclaimed azobé')
for i in range(3):
    part(jetty,-16.79-.29*i,.965-.074*i,1.38,.313,.136,'Weathered decking')


group('11  •  Siberian larch and folded zinc')
glazing.node_tree.nodes['Mix Shader'].inputs[0].default_value = .105
# The two long elevations are open at the corner lounge. Only actual openings
# get a sheet of glass, with cedar boards finishing against the window reveals.
def front_window(x0, x1, y, lo, hi, count, sill=True):
    w, h = x1-x0, hi-lo
    for i in range(count+1):
        part(x0+w*i/count,y,(lo+hi)/2,.089,.139,h,iron)
    for z in (lo, hi):
        part((x0+x1)/2,y,z,w+.112,.149,.086,iron)
    if sill:
        part((x0+x1)/2,y-.051,lo-.045,w+.204,.213,.06,'Folded zinc')
    mesh('Glazing • water garden',
         [house(x,y,z) for x,z in ((x0,lo),(x1,lo),(x1,hi),(x0,hi))], [(0,1,2,3)], glazing)


def end_window(x, y0, y1, lo, hi, count):
    for i in range(count+1):
        part(x,y0+(y1-y0)*i/count,(lo+hi)/2,.151,.09,hi-lo,iron)
    for z in (lo,hi):
        part(x,(y0+y1)/2,z,.151,y1-y0+.118,.082,iron)
    mesh('Glazing • canal',
         [house(x,y,z) for y,z in ((y0,lo),(y1,lo),(y1,hi),(y0,hi))], [(0,1,2,3)], glazing)


part(-4.07,0,1.999,.147,5.25,2.768,wood)
part(0,2.545,1.999,8.18,.163,2.768,'Silk')
part(.03,0,3.368,8.39,5.44,.174,'Silk')
part(.03,0,3.486,8.49,5.51,.115,zinc,.017)
for x in (-4.157,4.148):
    for j in range(17):
        y0 = -2.613 if x<0 else 2.028
        part(x,(2.647+y0)*.5,.716+j*.16,.092,2.647-y0,.153,choose(timber),.006)
for j in range(17):
    z = .716+j*.16
    opening = 6 <= j <= 13
    runs = [(-4.17,-3.324),(-.821,1.581)] if opening else [(-4.17,1.581)]
    runs += [(2.537,4.14)] if j<14 else [(1.581,4.14)]
    for a,b in runs:
        part((a+b)/2,-2.586,z,b-a,.17,.154,choose(timber),.008)
        part((a+b)/2,-2.489,z,b-a,.076,.163,'Brick red oak',0)
front_window(-3.324,-.821,-2.657,1.591,2.876,3)
front_window(1.581,2.537,-2.657,.65,2.876,1,False)
part(1.872,-2.592,1.757,.471,.068,2.207,'Honey larch')
part(2.115,-2.657,1.757,.063,.106,2.207,iron)
part(2.377,-2.775,1.727,.034,.046,.366,'Raw brass')
for z in (1.56,1.897):
    part(2.377,-2.72,z,.032,.116,.032,'Raw brass')
end_window(4.121,-2.54,2.022,.67,3.281,5)
for x in (.862,3.12):
    part(x,-2.727,2.339,.171,.114,.276,iron,.016)
    part(x,-2.742,2.194,.134,.119,.035,'Candle')
    lamp('Downlight',house(x,-2.795,2.151),11.5,.15,'ffb46e',house(x,-2.61,1.52))

# Standing seams align at each corner of the cantilever, including the soffit.
part(-2.205,0,3.407,4.62,5.729,.257,'Floor')
part(-2.205,0,3.312,4.641,5.783,.115,iron)
part(-2.205,0,6.072,4.582,5.731,.157,'Linen')
part(-2.205,0,6.208,4.671,5.807,.153,zinc)
part(-4.405,0,4.802,.148,5.579,2.74,oak)
part(-2.207,2.765,4.802,4.546,.164,2.74,'Floor')
for y in (-2.858,2.858):
    for z,h in ((3.446,.321),(6.062,.367)):
        part(-2.213,y,z,4.61,.111,h,zinc)
        for j in range(10):
            part(-4.48+j*.505,y+(.064 if y>0 else -.064),z,.022,.064,h,iron,.003)
for x in (-4.477,.076):
    for j in range(15):
        y = -2.86+(j+.5)*5.72/15
        if x>0 and j in (10,11):
            for z,h in ((3.814,1.106),(5.94,.652)):
                part(x,y,z,.148,.38,h,zinc)
        else:
            part(x,y,4.77,.148,.38,2.993,zinc)
        part(x+(.085 if x>0 else -.085),y-.193,4.77,.058,.039,2.993,iron)
front_window(-4.383,.003,-2.85,3.58,5.88,4,False)
end_window(.065,.954,1.716,4.342,5.644,1)


group('12  •  Rooms overlooking the pond')
def pendant(x, y, z, height, power, radius):
    post(x,y,z+.14,z+height,.012,iron,n=6)
    post(x,y,z-.093,z+.145,radius,'Lampshade',radius*.71,20)
    post(x,y,z-.119,z-.087,radius*.72,'Candle')
    lamp('Pendant',house(x,y,z-.145),power,radius*1.11,'ffb76b')


def books(x, y, z, count):
    for j in range(count):
        h = rand(.17,.302)
        part(x+j*.066,y,z+h*.5,.061,.173,h,
             choose(['7d3b25','c57939','605842','a07653','596975','bca276']),.003)


# Galley, blue ceramic kettle and a timber shelf. The galley window looks
# through to an illuminated worktop, not an opaque rectangle behind the glass.
part(-.465,.77,1.995,.126,3.52,2.77,'Floor')
part(-2.25,-.471,1.947,3.589,.107,2.705,oak)
part(-2.24,-.862,1.075,3.516,.652,.87,'Moss linen')
part(-2.24,-.893,1.523,3.566,.772,.076,'Travertine')
for i in range(6):
    part(-3.72+i*.591,-1.204,1.072,.574,.055,.846,'Moss linen')
    part(-3.58+i*.591,-1.244,1.327,.153,.038,.037,'Brass')
for z in (2.105,2.565):
    part(-2.231,-.703,z,3.58,.343,.061,'Warm oak')
    part(-2.231,-.827,z-.039,3.58,.04,.022,'Strip')
    for x in (-3.15,-2.89,-2.63):
        post(x,-.725,z+.029,z+rand(.169,.257),.074,'Porcelain',.063)
    books(-1.84,-.729,z+.03,6)
post(-2.36,-.993,1.563,1.837,.149,'Patina',.091)
post(-2.36,-.993,1.837,1.873,.089,iron,.034)
pendant(-2.74,-1.896,2.557,.747,37,.195)
lamp('Counter light',house(-2.076,-1.44,2.546),43,.89,'ffcb8f',house(-2.12,-.5,1.74))

# A bookcase and the linen sofa sit across the long axis of the lower wing.
part(-.391,.852,1.945,.124,3.273,2.674,'Quarter sawn oak')
part(1.932,2.369,1.41,3.647,.301,1.396,oak)
for j in range(3):
    z = .885+j*.397
    part(1.932,2.086,z,3.637,.31,.043,wood)
    for x in (.307,1.29,2.261,3.328):
        books(x,2.063,z+.023,choose([4,7,10]))
for x in (.405,1.741,3.077):
    part(x,2.389,2.539,1.057,.08,.778,trim)
    part(x,2.334,2.539,.968,.056,.708,'Natural flax')
    part(x,2.292,2.514,.733,.039,.291,'Moss linen')
part(2.273,-.325,.653,2.794,3.679,.029,'Natural flax')
sofa(*house(1.228,-.326,deck),2.838,az-yaw+pi/2)
post(2.672,-.236,deck,.993,.113,'Raw brass')
post(2.672,-.236,.993,1.074,.534,oak,n=24)
post(2.576,-.141,1.074,1.247,.111,'Porcelain',.07)
post(3.123,.989,deck,.688,.209,iron,n=16)
post(3.123,.989,.682,1.96,.022,'Raw brass',n=8)
post(3.123,.989,1.899,2.318,.367,'Lampshade',.239,24)
lamp('Floor lamp',house(3.123,.989,1.875),86,.34,'ffb668')
pendant(1.24,-1.823,2.765,.531,48,.245)
lamp('Library',house(1.717,.086,2.993),84,1.792,'ffd195',house(1.71,2.146,1.136))
lamp('Entry',house(2.152,-1.866,2.152),25,.277,'ffc16f')

# The upper room has a low oak bed, folded coverlet and a reading lamp.
part(-2.204,.73,4.736,4.393,.144,2.625,'Floor')
part(-2.291,.573,4.109,2.75,.169,1.127,oak,.048)
part(-2.291,-.704,3.788,2.23,2.512,.323,wood,.059)
part(-2.291,-.757,4.017,2.09,2.486,.318,'Linen',.126)
part(-2.291,-1.216,4.157,2.142,1.673,.195,'Silk',.113)
part(-2.291,-1.46,4.225,2.188,.714,.113,'Ochre linen',.043)
for side in (-1,1):
    x = -2.291+side*.512
    part(x,.051,4.326,.972,.413,.456,'Linen',.17).rotation_euler.x = -.322
    part(x,-.226,4.321,.643,.323,.34,'Natural flax',.132)
    x = -2.291+side*1.52
    y = -.97 if side<0 else .076
    part(x,y,3.777,.646,.657,.519,wood)
    post(x,y,4.04,4.356,.107,'Brass',.049)
    post(x,y,4.342,4.706,.248,'Lampshade',.167,18)
    post(x,y,4.299,4.362,.163,'Candle')
    lamp('Reading lamp',house(x,y-.051,4.274),34,.169,'ffae59')
for j in range(8):
    part(-4.333+j*.042,-2.664+.046*cos(pi*j),4.741,.057,.101,2.316,'Natural flax',.018)
part(-2.283,.568,5.382,1.885,.068,.693,trim)
part(-2.283,.523,5.382,1.789,.052,.596,'Natural flax')
part(-2.283,.484,5.414,1.262,.049,.331,'8e7856')
lamp('Bedroom',house(-1.848,-.951,5.775),85,1.71,'ffcb94',house(-2.436,-.436,3.75))
lamp('Linen closet',house(-.695,1.387,5.532),55,.357)


group('13  •  Two planted roofs and a solar canopy')
surface('Sedum bed', '91994a', texture=('53512d',(2,2,2),.069))
greens = Batch([foliage('Stonecrop '+h,h) for h in
                ('445d29','829833','bfbe48','787d35','a25541','9baf47',
                 'e99b88','fff2cb','eeae3d','c55743','d7738c')])


def plant_roof(x0, x1, half, z, panels=False):
    part((x0+x1)/2,0,z+.053,x1-x0,2*half,.114,'Sedum bed')
    for x in (x0,x1):
        part(x,0,z+.045,.063,2*half+.068,.187,'Folded zinc')
        part(x,0,z+.138,.094,2*half+.088,.024,iron)
    for sign in (-1,1):
        part((x0+x1)/2,sign*half,z+.045,x1-x0,.059,.187,zinc)
        part((x0+x1)/2,sign*half,z+.138,x1-x0,.087,.023,iron)
    # Sedum forms carpets of several colours rather than a salt-and-pepper mix.
    for i in range(910):
        x = rand(x0+.116,x1-.116)
        y = rand(-half+.113,half-.113)
        if panels and -.58>x>-3.13 and abs(y)<2.27:
            continue
        t = sin(3.66*x+1.5*y)+.54*cos(y*6.81-2.3*x)+.31*sin(x*11+y*8)
        spread = rand(.099,.17)
        size = (.145+.046*t)*rand(.77,1.26)
        leaf = 3 if t<-.9 else 4 if t<-.38 else 1 if t<.36 else 5 if t<1.18 else 2
        flower = 8 if t>1 else 7 if t>.36 else 6 if t>-.38 else 9 if t>-.9 else 10
        p = house(x,y,z+.091)
        for j in range(12):
            a = j*2.4+rand(-.17,.17)
            side = ax*cos(a)+ay*sin(a)
            f = rand(.28,1)
            tip = p+side*(f*spread)+up*(size*(1.23-.63*f))
            greens.leaf(p,tip,.037,a+1.58+az-yaw,leaf if j%4 else 0,.021)
        if i%3 and (t>-.47 or i%4==0):
            tip = p+up*(size*rand(1.36,1.89))
            greens.face([p-ax*.005,p+ax*.005,tip+ax*.004,tip-ax*.004],0)
            for j in range(8):
                a = j*2.399
                side = ax*cos(a)+ay*sin(a)
                across = ay*cos(a)-ax*sin(a)
                q = tip+side*(.019+j*.006)-up*(.003*j)
                greens.face([q-side*.023,q+across*.023+up*.021,q+side*.024,q-across*.023],flower)
    greens.flush('Sedum & catmint')


plant_roof(.195,4.233,2.726,3.537)
plant_roof(-4.5,.079,2.863,6.279,True)
slope = .272
panel_y = -ax*cos(slope)+up*sin(slope)
panel_z = ax*sin(slope)+up*cos(slope)
array = house(-1.894,.077,6.936)
for y in (-.911,.911):
    for x in (-1.836,0,1.836):
        p = array+ay*x+panel_y*y
        rod(p-up*(p.z-6.358),p,.038,iron,n=8)
    rod(array-ay*2.214+panel_y*y-panel_z*.074,array+ay*2.214+panel_y*y-panel_z*.074,
        .042,'Aluminium',n=8)
for col in range(5):
    for row in range(2):
        center = array+ay*((col-2)*.883)+panel_y*((row-.5)*1.103)
        def module(u, v, z, w, d, h, mat, label):
            ob = box(center+ay*u+panel_y*v+panel_z*z, (w,d,h), mat, 0, az-yaw+pi/2, label)
            ob.rotation_euler.x = slope
        module(0,0,0,.871,1.092,.064,'Aluminium','Roof module frame')
        module(0,0,.034,.837,1.054,.009,'PV cells','PV cells')
        for i in range(1,6):
            module((i/6-.5)*.837,0,.04,.005,1.052,.003,'6884ad','Panel mullions')
        for i in range(1,8):
            module(0,(i/8-.5)*1.054,.04,.833,.005,.003,'6884ad','Panel mullions')


group('14  •  Terrace furniture')
def chair(x, y, heading):
    p = house(x,y,deck)
    a = ax*cos(heading)+ay*sin(heading)
    b = ay*cos(heading)-ax*sin(heading)
    def item(u, v, z, w, d, h, mat, r=.008):
        return box(p+a*u+b*v+up*z,(w,d,h),mat,r,az-yaw+heading)
    for side in (-1,1):
        for end in (-1,1):
            bottom = p+a*(side*.339)+b*(end*.376)
            rod(bottom,p+a*(side*.319)+b*(end*.265)+up*.578,.032,oak,n=8)
        item(side*.326,0,.579,.057,.701,.054,oak)
        item(side*.326,.284,.594,.043,.054,.611,oak).rotation_euler.x = -.18
    item(0,0,.298,.713,.665,.067,wood)
    item(0,.034,.386,.664,.683,.129,'Linen',.053)
    item(0,.337,.666,.633,.11,.451,'Natural flax',.035).rotation_euler.x = -.18
    item(0,.432,.672,.612,.031,.474,'Cane').rotation_euler.x = -.18
    item(0,.459,.911,.704,.068,.053,oak)
    for i in range(9):
        item((i-4)*.064,.45,.675,.026,.045,.451,wood,.004).rotation_euler.x = -.18


chair(4.875,-1.317,1.982)
chair(4.927,.768,1.191)
post(5.231,-.307,deck,deck+.333,.27,'Brick red oak',.258,24)
post(5.231,-.307,deck+.334,deck+.379,.371,oak,n=24)
post(5.157,-.34,deck+.379,deck+.496,.068,'Porcelain',.064)
for x,y in ((5.543,-2.34),(5.521,2.26)):
    part(x,y,deck+.039,.292,.283,.078,iron)
    part(x,y,deck+.46,.294,.284,.072,iron)
    part(x,y,deck+.513,.114,.122,.034,'Raw brass')
    post(x,y,deck+.061,deck+.343,.077,'Candle',n=10)
    for a in (-.125,.125):
        for b in (-.125,.125):
            part(x+a,y+b,deck+.261,.021,.021,.405,iron,.003)
    lamp('Hurricane lantern',house(x,y,deck+.34),4.4,.106,'ffa453')


pots = Batch([foliage('Window garden '+h,h) for h in
              ('3b562e','809748','577332','c9cf80','f2e8ca','fcf6e5','cdd6aa')])
def potted(x, y, z, size, blooms=False):
    r = .274*size
    post(x,y,z,z+.427*size,r*.78,'Heath ceramic',r,16)
    post(x,y,z+.40*size,z+.448*size,r*1.035,'Heath ceramic',n=16)
    post(x,y,z+.447*size,z+.452*size,r*.93,'Reclaimed azobé')
    p = house(x,y,z+.444*size)
    for i in range(26 if blooms else 52):
        a = i*2.399
        side = ax*cos(a)+ay*sin(a)
        length = rand(.14,.45)
        tip = p+size*(side*length+up*((.578-length*.674) if blooms else rand(.232,.934)))
        pots.leaf(p,tip,.061*size,a+az-yaw+1.571,i%3,.083*size)
        if blooms:
            for j in range(10):
                b = j*2.397
                u = (ax*cos(b)+ay*sin(b))*.041*size
                v = (-ax*sin(b)+ay*cos(b))*.04*size
                q = tip+up*(.025+.012*j)*size+u*(1.9-.114*j)
                pots.face([q-u,q+v+up*.031*size,q+u,q-v],choose([4,5,5,6]))
    pots.flush('Hydrangea • pots')


potted(4.566,-2.63,deck,1.034,True)
potted(3.623,-2.025,deck,.798)
potted(3.035,1.879,deck,.684)
potted(-4.029,-1.671,3.561,.911)
potted(-1.398,-1.005,1.556,.434)
potted(4.915,2.148,deck,.956)
for i in range(12):
    p = house(4.915,2.148,1.056)
    crown = p+ax*rand(-.36,.36)+ay*rand(-.407,.407)+up*rand(1.025,1.876)
    rod(p,crown,.016,'Reclaimed azobé',.006,n=6)
    for j in range(46):
        side = ax*rand(-.257,.257)+ay*rand(-.226,.226)+up*rand(-.123,.196)
        pots.leaf(crown+side*.788,crown+side*1.43,.024,rand(0,6),j%4,.015)
pots.flush('Hydrangea • olive')


group('15  •  Cedar strip canoe')
surface('Deep teal enamel','258873',.26,.16,('095a54',(1,7,5),.006),.047)
surface('Varnished cedar','c78143',.32,texture=('92512b',(.9,8,8),.008))
surface('Gunwale','efc584',.29,texture=('ae794a',(.5,10,7),.004))
bow = house(6.916,-.527,0)
lengthwise = ay*cos(.069)+ax*sin(.069)
across = ax*cos(.069)-ay*sin(.069)


def canoe(t, r, inside=0):
    # Both shell surfaces share the rising stem curve, with a rolled gunwale
    # bridging the small gap between the coloured hull and the timber lining.
    width = (.486-.038*inside)*(1-t*t)**.661
    rise = .133*t**6+.132*t**16
    z = -.119+.437*abs(r)**2.43+rise+.036*inside
    return bow+lengthwise*(1.91*t)+across*(width*r)+up*z


for inner, mat in enumerate(('Deep teal enamel','Varnished cedar')):
    grid_mesh('Carvel shell',32,12,lambda i,j: canoe(i/16-1,j/6-1,inner),mat)
for s in (-1,1):
    for i in range(28):
        a = i/14-1
        b = (i+1)/14-1
        rod(canoe(a,s,.5),canoe(b,s,.5),.024,'Gunwale',n=6)
    for i in range(8):
        t = .351*s
        rod(canoe(t,.098*i,1),canoe(t,.098*(i+1),1),.015,wood,n=6)
for t in (-.57,-.069,.537):
    box(bow+lengthwise*(1.91*t)+up*.24,(.829*(1-t*t)**.661,.17,.048),
        'Gunwale',.009,az-yaw-.069)
rod(bow-across*.29-lengthwise*.796+up*.29,bow+across*.22+lengthwise*.812+up*.304,
    .023,'Gunwale',n=8)
box(bow+across*.249+lengthwise*.869+up*.317,(.142,.438,.025),
    'Varnished cedar',.012,az-yaw-.367)
for t in (-.922,.922):
    rod(canoe(t,-1,1),canoe(t,1,1),.027,'Gunwale',n=8)
for a,b in ((house(5.713,-2.174,.687),canoe(-.929,-1,1)),
            (house(5.736,1.482,.69),canoe(.932,-1,1))):
    p = a
    rod(a-up*.069,a+up*.024,.049,'Mooring cleat',n=8)
    for j in range(12):
        f = (j+1)/12
        q = a.lerp(b,f)-up*(1.69*f*(1-f))
        rod(p,q,.011,'Natural flax',n=6)
        p = q


group('16  •  Open water')
pond = material('Fjord').node_tree
for node in pond.nodes:
    if node.type == 'VECT_MATH' and node.operation == 'MULTIPLY':
        node.inputs[1].default_value = (.87,4.72,.8)
    elif node.type == 'BUMP':
        node.inputs['Distance'].default_value = .032
    elif node.type == 'TEX_NOISE':
        node.inputs['Detail'].default_value = 2.7
    elif node.type == 'VALTORGB':
        node.color_ramp.elements[0].color = color('18364b')
        node.color_ramp.elements[1].color = color('497486')
    elif node.type == 'BSDF_PRINCIPLED':
        node.inputs['Roughness'].default_value = .086
        node.inputs['Metallic'].default_value = .47


def ripple(i,j):
    d = j*.15-70.5
    x = (i-144)*.179*(1+max(0,d)/focus)
    shear = .597*sin(x*.716+.421*d)+.493*cos(.49*x-.308*d)
    wind = .69+.167*sin(.427*x-.64*d)+.112*cos(.42*d+.179*x)
    h = .0117*sin(.921*d+.435*x+shear)+.0065*sin(3.28*d+.648*x+1.23*shear)
    h += .0039*sin(8.93*d-.471*x+shear*2.3)+.0022*sin(13.37*d+1.17*x)
    return xyz(x,d,h*wind)


grid_mesh('Reed pond',288,740,ripple,'Fjord')
# The reflected sky spans a much higher angle than the sky seen directly by
# the camera. Keep its warm low horizon and cooler overhead light on the water.
water_sky = atmosphere('Canal haze',[(0,3),(.119,1),(.482,0),(1,0)],.96)
mirror = far_mesh('Sky in the pond',[xyz(x,143,z) for x,z in
                  ((-141,14),(141,14),(141,122),(-141,122))],[(0,1,2,3)],water_sky)
mirror.visible_camera = False
mirror.visible_glossy = True


group('17  •  Land reclaimed from the mere')
surface('Rush bed','899149',texture=('434b24',(1.9,2.1,1.4),.076))
surface('Willow roots','5c4937',texture=('342d27',(5,3,6),.048))
surface('Drowned peat','545a2d',texture=('342f23',(5,4,3),.051))
for i,(tone,shade) in enumerate((('b6b567','6d8443'),('d1b267','9a7d42'),
                                  ('859951','5d7840'),('d1bb75','96733c'))):
    surface('Pasture '+str(i),tone,texture=(shade,(.34,2.93,.39),.049))


def shore(x):
    return 28.89+1.72*sin(.253*x+1.22)+.513*cos(x*.937)+.275*sin(1.52*x)


def far_bank(i,j):
    x = i*.25-43
    d = shore(x)+j*.129-.72
    z = min(.229,-.369+j*.068)+.051*cos(x*2+d)+.038*sin(x+d*2.1)
    return xyz(x,d,z)


grid_mesh('Sedge meadow',344,54,far_bank,'Rush bed')
for j,d in enumerate((32.2,37.91,43.74,48.49,52.86,56.92,60.74,65.7)):
    layer = (2,0,3,2,0,1,0,2)[j]
    end = (37.91,43.74,48.49,52.86,56.92,60.74,65.7,71.8)[j]
    def pasture(u,v):
        x = u-48
        depth = d+(end-d)*v/7+.037*x
        z = .231+.011*sin(.78*x+.636*depth)+.013*cos(.48*depth)
        if v in (0,7):
            z -= .076
        return xyz(x,depth,z-max(depth-66.5,0)*.33)
    grid_mesh('Farm parcels',96,7,pasture,'Pasture '+str(layer))


def bank_edge(d):
    return (-11.396+1.07*cos(d*.325-1.51)+1.646*cos(d*.112+1.04)+.136*sin(1.761*d)
            +1.73*exp(-((d+14.35)/2.88)**2))


def bank_height(x,d):
    reach = bank_edge(d)-x
    z = min(.838, .074+reach*.429)
    z += .056*sin(x*2.5+d*.843)+.043*cos(1.25*x-1.86*d)
    # Lower the shoulder of the towpath just enough to meet the last tread.
    dx,dt = x+.55,d-.31
    t = -dt*cos(az)+dx*sin(az)-3.33
    path_offset = abs(dx*cos(az)+dt*sin(az)-jetty)
    if 12.5<t<15.5 and path_offset<1.53:
        z = min(z,.793+.087*(t-14.04)**2+.19*max(0,path_offset-.79))
    return z


def near_bank(i,j):
    d = j*.154-68
    x = bank_edge(d)+.731-(80-i)*.27
    return xyz(x,d,bank_height(x,d))


grid_mesh('Shore turf',80,678,near_bank,'Rush bed')
surface('Shell path','c8af82',texture=('887956',(7,8,4),.061))


def footpath(x):
    return -15.173+.643*(x+10.156)+1.19*sin(.583*(x+10.156))


def margin(x):
    return .869+.061*sin(2.778*x)+.039*cos(7.769*x)


def pathbed(i,j):
    x = -28+i*.105
    d = footpath(x)+(j/4-1)*margin(x)
    return xyz(x,d,bank_height(x,d)+.044-.058*(j/4-1)**8)


grid_mesh('Towpath',173,8,pathbed,'Shell path')


group('18  •  Rushes and yellow flag iris')
reeds = Batch([foliage('Fringe '+h,h) for h in
               ('374731','54632b','8a9432','b0a44c','a28954','caa567','dfbe78',
                'f9d79d','efbd3e','ffe473','f69223','a06137')])


def reed_tuft(x, d, z, h, spread, blades, heads=0, iris=False):
    p = xyz(x,d,z)
    lean = xyz(.097+.115*cos(x*.67+d*1.32),.026,0)*h
    start = rand(0,6)
    for j in range(blades):
        a = 2.399*j+start
        f = rand(.07,1)
        direction = xyz(cos(a),sin(a),0)
        half = xyz(-sin(a),cos(a),.17*sin(a*3))
        root = p+direction*(spread*.32*f)
        height = h*rand(.59,1.13)*(1.11-.37*f)
        tip = root+direction*(spread*f)+lean+up*(height*(1-.46*f))
        bend = root+direction*(.146*spread*f)+lean*.23+up*height
        reeds.arch(root,bend,tip,half*rand(.013,.032),choose([0,0,1,1,2,2,3,3,4]))
    for j in range(heads):
        a = start+j*1.81
        root = p+xyz(cos(a),sin(a),0)*rand(.1,.35)*spread
        tip = root+up*(h*rand(.86,1.27))+lean*rand(.83,1.47)
        cross = xyz(.008,0,.003)
        reeds.face([root-cross,root+cross,tip+cross,tip-cross],3)
        if iris:
            for k in range(6):
                b = k*pi/3+a
                v = xyz(cos(b),sin(b),0)
                w = xyz(-sin(b),cos(b),.3)*.043
                q = tip+up*.057+v*.044
                end = q+v*.034+up*(.066 if k%2 else -.073)
                reeds.face([tip,q+w,end,q-w],9 if k%2 else 8)
                reeds.face([tip-w*.31,q+v*.006,tip+w*.31],10)
        else:
            # Fine seed heads along a single arched rachis catch the rim light.
            stem = (up*.171+lean*.573+xyz(.041,.012,0))*min(1.45,h*1.29)
            reeds.leaf(tip,tip+stem,.019,a,5,.016)
            for k in range(7):
                b = a+k*2.4
                root = tip+stem*(k*.113)
                end = root+stem*.332+xyz(cos(b),sin(b),.113)*(.044-.004*k)
                reeds.leaf(root,end,.015,b-yaw+1.452,choose([5,6,6,7]),.008)


def rush_island(x,d,w,r,h,flower=False):
    # Flat shelves of silt under the roots. The plants thin into open water.
    def edge(a):
        return 1+.097*sin(5*a+x)+.144*cos(3*a+d)+.062*sin(11*a)
    def bed(i,j):
        a = -i*pi/21
        t = (j/7)*.974
        q = t*edge(a)
        return xyz(x+w*q*cos(a),d+r*q*sin(a),.031-.189*t**4+.008*sin(a*7)*t)
    grid_mesh('Sedge meadow',42,7,bed,'Drowned peat')
    for i in range(round(9.2*w*r)+37):
        a = i*2.399
        t = rand(.017,1.27)**.5
        q = t*edge(a)
        xx,dd = x+w*q*cos(a),d+r*q*sin(a)
        height = h*(1.23-.639*t+.208*sin(xx*3.23+dd*.64))*rand(.72,1.28)
        reed_tuft(xx,dd,-.049,height,.492*height,19,choose((0,0,1,2,3)),
                  flower and (i%5==0 or t>1))


for x,d,w,r,h in ((-13.1,15,5.14,3.03,.848),(-10.35,6.61,2.27,1.65,.886),
                  (14.229,21.419,11.65,3.61,.754),(9.49,17.74,3.67,1.172,.648),
                  (15.257,7.64,5.65,3.906,1.016),(10.29,4.768,1.184,1.498,.876),
                  (21.33,-4.32,5.53,5.74,1.244),(14.54,-19.13,3.33,3.85,1.033),
                  (-10.563,-30.536,4.13,3.21,.86),(-7.572,-33.65,.531,1.936,.726),
                  (8.52,-43.47,2.939,3.448,.793),(6.331,-47.677,.824,1.951,.82)):
    rush_island(x,d,w,r,h,d<-21)
    if len(reeds.vs)>146000:
        reeds.flush('Crown clusters • reed rafts')
for i in range(690):
    d = rand(-43,24)
    x = bank_edge(d)+rand(-.687,.613)
    dx = x+.55
    dt = d-.31
    path_offset = abs(dx*cos(az)+dt*sin(az)-jetty)
    if path_offset<.92 and -17.83<d<-11.2:
        continue
    # Short new growth leaves a clear view onto the plank landing.
    scale = 1.
    if -18<d<-9.7 and path_offset<2.75:
        a = max(0.,min(1.,(path_offset-.92)/1.83))
        scale = .27+.73*a*a*(3-2*a)
    iris = d<-11 and d>-22 and i%3==0
    reed_tuft(x,d,max(-.061,bank_height(x,d)-.083),rand(.567,1.634)*scale,
              rand(.356,.611)*(.55+.45*scale),19,choose((0,0,1,2,4)),iris)
reeds.flush('Crown clusters • iris fringe')
for i in range(519):
    x = rand(-31,31)
    reed_tuft(x,shore(x)+rand(-.48,.676),-.03,rand(.448,1.061),.34,12,choose([0,0,0,2]))
reeds.flush('Crown clusters • far reeds')

# Split, slightly cupped lily pads with white water lilies. Their undersides
# sit just above the wave peaks so the rims stay intact in the reduced mesh.
surface('Lily green','819342',.41,texture=('354f2a',(6,8,3),.021))
surface('Lily yellow','b9bc47',.39,texture=('708135',(3,4,1),.02))
surface('Lily rim','9fae59',.52)
surface('Petal','fff6e6',.43,glow=.038)
surface('Core','e79f28',.6)
lilies = Batch(['Lily green','Lily yellow','Lily rim','Petal','Core'])
for x,d,count in ((-6.928,-16.902,27),(-8.934,-18.977,15),(-5.95,-34.321,19),
                  (-6.425,-32.83,14),(4.849,-41.581,14),(5.239,-43.166,17),
                  (5.327,-49.372,21),(12.062,-7.564,32),(-8.93,5.31,14)):
    for j in range(count):
        a = 2.399*j
        p = xyz(x+.265*sqrt(j)*cos(a),d+.318*sqrt(j)*sin(a),rand(.023,.042))
        radius = rand(.087,.199)
        shade = choose([0,0,1,2])
        def rim(k):
            b = k*.376+a
            return p+xyz(radius*cos(b),radius*sin(b),.009+.012*cos(b*3.16))
        for k in range(16):
            lilies.face([p,rim(k),rim(k+1)],shade)
        if j in (1,9,13):
            for k in range(19):
                b = k*2.399
                v = xyz(cos(b),sin(b),0)
                span = xyz(-sin(b),cos(b),.43)*.052
                tip = p+v*(.197-.0067*k)+up*(.087+.0044*k)
                mid = p.lerp(tip,.56)-up*.016
                lilies.face([p,mid+span,tip,mid-span],3)
            for k in range(7):
                lilies.leaf(p,p+xyz(.048*cos(k),.048*sin(k),.122),.028,k,4)
lilies.flush('Water lilies')


def mallards():
    """A pair of mallards at the edge of the lily bed."""
    surface('Mere • jade','106950',.31,texture=('112d25',(4,3,4),.01))
    surface('Mere • breast','8b4724',.47)
    surface('Mere • silver','c6c1b7',.52)
    surface('Mere • buff','b68446',.53,texture=('735332',(5,9,4),.017))
    surface('Mere • blue','2a4d87',.34)
    surface('Mere • bill','eca628',.49)
    surface('Mere • ink','1a1719',.28)

    for x,d,angle,drake in ((-3.16,-14.737,11,True),(-4.353,-15.73,25,False)):
        f = Frame('Mallards',x,d,0,angle)
        wing = 'Mere • silver' if drake else 'Mere • buff'
        bib = 'Mere • breast' if drake else 'Mere • buff'
        head = 'Mere • jade' if drake else 'Mere • buff'
        f.lump(-.035,0,.055,.333,.167,.149,wing,n=10,bands=5)
        f.lump(.169,0,.083,.154,.126,.134,bib,n=8,bands=5)
        f.tube((.175,0,.09),(.225,0,.226),.115,bib,.079,8)
        f.tube((.223,0,.216),(.232,0,.245),.085,'Pearl',.081,8)
        f.lump(.249,0,.297,.113,.094,.117,head,n=10,bands=6)
        f.lump(.382,0,.276,.092,.056,.024,'Mere • bill',n=8,bands=4)
        f.tube((-.23,0,.116),(-.396,0,.188),.092,'Mere • ink',.016,6)
        for side in (-1,1):
            f.lump(-.054,side*.095,.139,.225,.067,.069,wing)
            f.lump(-.11,side*.157,.136,.083,.015,.019,'Mere • blue')
            if not drake:
                f.tube((.181,side*.066,.318),(.286,side*.081,.325),.015,'Mere • ink',n=5)
            f.lump(.281,side*.086,.319,.016,.014,.014,'Mere • ink',n=5)
    finish()


mallards()


group('19  •  A line of pollarded willows')
def in_mist(name, tint, density):
    """A warm distance veil with its own cooler blue-hour colour."""
    m = surface(name, tint)
    nt = m.node_tree
    mix = nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = density
    haze = nt.nodes.new('ShaderNodeEmission')
    air = {'dawn':'c18c93','day':'abc6e3','evening':'c99f92','dusk':'976786','night':'414870'}
    for f,phase in moments:
        key(haze.inputs[0],'default_value',color(air[phase]),f)
    nt.links.new(nt.nodes['Principled BSDF'].outputs[0],mix.inputs[1])
    nt.links.new(haze.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    return m


willow = Batch([foliage('Willow '+h,h) for h in
                ('273c26','51612c','6b7b39','788845','92934e','b3ab68')])
copse = Batch([in_mist('Far hedges '+h,h,.43) for h in
               ('4b6a6a','647467','6b745d','585a69','3a535c')])


def clump(batch, p, w, d, h, shade, count=6):
    # Short lobes of leaves overlap to break the silhouette of each crown.
    low, high = [], []
    turn = rand(0,pi)
    for j in range(count):
        a = turn+2*pi*j/count
        side = xyz(w*cos(a),d*sin(a),0)
        low.append(p+side*rand(.783,1.112)-up*h*rand(.17,.44))
        high.append(p+side*rand(.522,.962)+up*h*rand(.368,.738))
    for j in range(count):
        batch.face([low[j-1],low[j],high[j],high[j-1]],shade)
        batch.face([p+up*h,high[j-1],high[j]],shade)
        batch.face([p-up*h*.926,low[j],low[j-1]],shade)


for i in range(881):
    x = rand(-43,43)
    d = rand(61.32,65.64)
    h = (.395+.098*sin(x*1.6)+.057*cos(x*4.2))*rand(.451,1.141)
    if -10<x<-6:
        h *= .752
    p = xyz(x,d,h*.353+.224)
    clump(copse,p,h*.864,h*.736,h*.698,i%5,6)
    for j in range(3):
        q = p+xyz(rand(-.606,.611),rand(-.311,.244),rand(.232,.611))*h
        r = rand(.151,.431)*h
        clump(copse,q,r,r*.73,r*.976,i%5,4)
for j in range(388):
    x = (j-194)*.213
    clump(copse,xyz(x,63.88,.272),.259,.281,rand(.154,.294),j%5,5)
copse.flush('Low woods • Dutch horizon')
for i in range(264):
    x = rand(-35,35)
    d = choose([43.74,48.49,56.92])
    h = rand(.074,.194)
    clump(copse,xyz(x,d+.037*x,.217),rand(.214,.81),h,h,i%5,5)
copse.flush('Low woods • windbreaks')


def pollard(x,d,z,h,hero=False):
    p = xyz(x,d,z)
    crotch = p+xyz(rand(-.031,.049),.006,.364)*h
    rod(p,crotch,.052*h,'Willow roots',.031*h,8)
    for j in range(7):
        a = j*2.4+.37*x
        direction = xyz(cos(a),sin(a),0)
        reach = (.294 if hero else .262)*rand(.637,1.123)
        top = crotch+(up*rand(.283,.536)+direction*reach)*h
        fork = crotch.lerp(top,.467)+direction*(h*.034)
        rod(crotch-up*.053,fork,.019*h,'Willow roots',.013*h,6)
        rod(fork,top,.014*h,'Willow roots',.005*h,5)
        for k in range(11 if hero else 5):
            origin = fork.lerp(top,rand(.142,1.077))
            origin += xyz(rand(-.071,.071),rand(-.071,.071),rand(-.059,.059))*h
            w = h*rand(.053,.117)
            shade = choose([0,1,1,2,2,3,3,4])
            clump(willow,origin,w,w*.941,w*1.126,shade)
            for n in range(53 if hero else 24):
                a = rand(0,2*pi)
                v = xyz(cos(a),sin(a),rand(-1,1))
                length = w*rand(.74,1.624)
                root = origin+v*length*.618
                tip = origin+v*length-up*w*rand(.41,1.352)
                willow.leaf(root,tip,w*.178,a-yaw+pi/2,choose([shade,shade,shade+1]),w*.152)


for j in range(39):
    x = (j-19)*1.857+rand(-.167,.167)
    if j%9 in (1,5) or 3.14<x<6.93 or -4.23<x<1.21:
        continue
    height = rand(1.874,2.477)*(1+.113*sin(x*.783)+.062*cos(x*.419))
    pollard(x,40.21+.037*x+.138*cos(.66*x),.168,height)
for x,d in ((-18.31,-12.6),(-16.8,2.36),(-17.67,16.54),(-21.95,14.76)):
    pollard(x,d,bank_height(x,d)-.143,rand(2.85,4.243),True)
willow.flush('Wind • Poplar leaves')

# Narrow wet ditches, hand-cut margins, and strips of new grass. Subtle
# differences in height and colour keep the flat land from reading as a wall.
surface('Drainage ditch', '749191', .217,.36)
surface('Sunlit stubble', 'd7b966',texture=('897739',(.4,2,1),.014))
surface('Dike grass', '717330',texture=('4d582c',(1,3,1),.012))
for i,d in enumerate((37.91,43.74,48.49,52.86,56.92,60.74)):
    for side, width, z, mat in ((0,.439,.179,'Drainage ditch'),(-.425,.391,.221,'Dike grass'),
                                 (.47,.483,.217,'Sunlit stubble' if i%2 else 'Dike grass')):
        box(xyz(0,d+side,z),(86,width,.062),mat,0,-yaw+.037,'Farm parcels')
    for j in range(4):
        x = (j-2)*17.372+rand(0,12)
        if 4<x<10 and d>52:
            continue
        box(xyz(x,d+2.57+x*.037,.222),(.128,4.59,.029),'Dike grass',0,
            -yaw+.141+.006*d,'Farm parcels')
for i in range(2849):
    x,d = rand(-21,-8),rand(-32,23)
    if x>bank_edge(d)-.35 or abs(footpath(x)-d)<margin(x):
        continue
    t = -(d-.31)*cos(az)+(x+.55)*sin(az)-3.33
    if abs((x+.55)*cos(az)+(d-.31)*sin(az)-jetty)<.891 and t>10:
        continue
    h = (.24+.071*cos(x*.79+d*.76)+.082*sin(x+3.27*d))*rand(.64,1.38)
    tuft(xyz(x,d,bank_height(x,d)-.038),h,.397,16,choose((0,0,0,1,1,2)))
tussock.flush('Ornamental grasses')


group('20  •  Octagonal drainage mill')
# The cap, sweep and gallery are separate from the tree line. A shallow yaw
# shows the sail cloth on one side of each stock and the lattice on the other.
in_mist('Mill timber','382c2a',.17)
in_mist('Thatch','674733',.17)
in_mist('Sail canvas','f1e4cb',.143)
in_mist('Mill white','efe1c6',.214)
in_mist('Mill shutters','183a32',.217)
in_mist('Mill tiles','9d4d2d',.257)
surface('Mill window','b87c51',glow=2.66)
mill = xyz(10.106,58.963,.207)
mill_right = xyz(.964,.266,0)
mill_back = xyz(-.266,.964,0)


def tower(z, h, r0, r1, mat):
    ob = rod(mill+up*z,mill+up*(z+h),r0,mat,r1,8)
    ob.rotation_euler.z = -yaw+.129
    for p in ob.data.polygons:
        p.use_smooth = False


tower(0,.39,.522,.457,'Mill timber')
tower(.39,.836,.459,.306,'Thatch')
tower(1.226,.267,.302,.29,'Mill shutters')
tower(1.493,.081,.383,.375,'Mill white')
tower(1.573,.213,.399,.263,'Mill timber')
tower(1.784,.127,.261,.044,'Mill timber')
tower(.396,.036,.672,.685,'Mill white')
for j in range(14):
    a = 2*pi*j/14
    p = mill+xyz(cos(a),sin(a),0)*.632+up*.422
    q = mill+xyz(cos(a+2*pi/14),sin(a+2*pi/14),0)*.632+up*.422
    rod(p,p+up*.138,.009,'Mill white',n=5)
    rod(p+up*.138,q+up*.138,.012,'Mill white',n=5)
    rod(p,mill+up*.056+(p-mill-up*.422)*.718,.012,'Mill timber',n=5)
for i in range(3):
    azimuth = -.644+i*.707
    facade = mill_right*sin(azimuth)-mill_back*cos(azimuth)
    for z,w,h,mat in ((.244,.098,.186,'Mill white'),(.925,.086,.121,'Mill window')):
        box(mill+facade*(.485 if z<.5 else .36)+up*z,(w,.062,h),mat,0,-yaw+.269+azimuth)
hub = mill-mill_back*.462+up*1.636
rod(hub+mill_back*.342,hub-mill_back*.068,.084,'Mill timber',n=10)
for j in range(4):
    a = pi*j*.5-.228
    spoke = mill_right*cos(a)+up*sin(a)
    side = up*cos(a)-mill_right*sin(a)
    rod(hub,hub+spoke*1.548,.044,'Mill timber',.021,6)
    corner = hub+side*.202+mill_back*.027
    rod(corner+spoke*.344,corner+spoke*1.517,.017,'Mill timber',n=5)
    mesh('Windmill sail',[hub+spoke*.418,hub+spoke*1.497,corner+spoke*1.497,
                         corner+spoke*.418],[(0,1,2,3)],'Sail canvas')
    for k in range(8):
        off = spoke*(.399+k*.154)
        rod(hub+off-mill_back*.012,corner+off-mill_back*.012,.009,'Mill timber',n=4)
for x,d,w in ((.929,.073,1.046),(1.806,.216,.649),(-.923,.62,.793)):
    p = mill+mill_right*x+mill_back*d
    box(p+up*.163,(w,.576,.338),'Mill white',0,-yaw+.269)
    for s in (-1,1):
        box(p+up*.404+mill_back*(s*.15),(w+.07,.392,.074),
            'Mill tiles',0,-yaw+.269).rotation_euler.x = -.558*s
    for j in (-1,1):
        box(p+mill_right*(j*w*.27)-mill_back*.302+up*.175,(.106,.026,.144),
            'Mill shutters' if j<0 else 'Mill window',0,-yaw+.269)
