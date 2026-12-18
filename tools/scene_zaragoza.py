"""Zaragoza. The Pilar's eleven domes above the plane trees of the Ebro.

The long facade runs along u. v increases inland from the Paseo Echegaray
quay. The bridge has a third axis, skewed to show its arch openings from
the opposite bank.
"""
from math import hypot, radians
from random import Random
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from city_districts import District, ridge
from hillside import aim_camera, foliage, key, moments

pitch = 6.314
sight = radians(pitch)
distance = focus*1.364
aim_camera(xyz(0,-distance*cos(sight),4.306+distance*sin(sight)),pitch,341)
bank_angle = radians(-26.438)
pilar_u, pilar_v = -.934, 9.216
plinth = .251
river = -1.159


def rotate(x,y,a,u,v):
    return x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)


def bank(u,v):
    return rotate(-2.278,1.077,bank_angle,u,v)


def place(b,label,u,v,z=0,a=0):
    return b.draw(label,*bank(u,v),z,bank_angle+a)


def church(b,label,x=0,y=0,a=0):
    return place(b,'Pilar • '+label,pilar_u+x,pilar_v+y,plinth,a)


def panel(b,vs,m):
    b.add(vs,[tuple(range(len(vs)))],m)


def wash(label,source,target,power,size,tint='ffbd69',*,pilar=False):
    def point(u,v,z):
        if pilar:
            u,v,z = u+pilar_u,v+pilar_v,z+plinth
        return xyz(*bank(u,v),z)
    ob = lamp(label,point(*source),power,size,tint,point(*target))
    for frame,phase in moments:
        dim = dict(dawn=.443,day=.016,evening=.264,dusk=.865,night=1.)
        key(ob.data,'energy',dim[phase]*power,frame)


clay = 'Pilar brick'
light = 'Dressed stone'
honey = 'Warm limestone'
shade = 'Arch soffit'
plaster = 'Alabaster'
slate = 'Lead scales'
seam = 'Lead seam'
copper = 'Chapitel'
metal = 'Copper patina'
gold = 'Gilt finial'
dark = 'Bell shadow'
tiles = ('Cobalt','Saffron','Malachite','Tin white')
city_bond(surface(clay,'dfa373',.73,texture=('9f5135',(11,9,14),.007)))
city_bond(surface(honey,'ecc79d',.72,texture=('b27854',(9,11,8),.009)),True)
surface(light,'f6dfb3',.73,texture=('c4a07f',(11,9,8),.009))
surface(shade,'a77960',.71,texture=('623c2f',(11,7,8),.009))
surface(plaster,'fdf3db',.69,texture=('d2b899',(11,11,8),.007))
surface(slate,'8f99ad',.37,.28,('52607b',(7,9,6),.007))
surface(seam,'dce0dc',.42,.36,('95a1a4',(8,6,12),.004))
surface(copper,'488477',.42,.49,('193c48',(4,8,3),.005))
surface(metal,'7aab97',.41,.41,('306171',(5,7,4),.005))
surface(gold,'eda83d',.28,.57,glow=.364)
surface(dark,'241c21',.67)
surface('Belfry light','df8437',.46,texture=('713827',(12,11,1),.001),glow=.697)
surface('Blue roundel','45597f',.24,.36,('192338',(11,11,8),.002))
surface(tiles[0],'2753b9',.23,.12,('102d78',(17,14,13),.004))
surface(tiles[1],'ffda2e',.31,.11,('f1a313',(18,17,16),.004))
surface(tiles[2],'1e9680',.27,.14,('105c4e',(18,16,14),.004))
surface(tiles[3],'fffced',.31,.13,('cbd5e1',(19,12,14),.003))


def cross(b,x,y,z,h):
    r = h*.122
    lathe(b,x,y,[(z,r*.49),(z+.087*h,r),(z+.194*h,r*.84),
                 (z+.227*h,r*.38),(z+h,r*.221)],gold,7)
    b.tube((x-.279*h,y,z+.741*h),(x+.279*h,y,z+.741*h),r*.281,gold,n=5)


def lantern(b,x,y,z,r,h,roof,*,full=False):
    """A small arcaded lantern over the crown of the dome."""
    lathe(b,x,y,[(z,r*1.182),(z+.047*h,r*1.28),(z+.113*h,r*.967)],light,8,pi/8)
    b.vertical(x,y,z+.089*h,z+.432*h,r*.748,'Belfry light',n=8)
    for i in range(8):
        t = pi*(i+.5)/4
        u,v = x+r*.874*cos(t), y+r*.874*sin(t)
        b.vertical(u,v,z+.079*h,z+.423*h,r*.169,honey,n=5)
        if full:
            b.vertical(u,v,z+.376*h,z+.446*h,r*.268,light,n=6)
    lathe(b,x,y,[(z+.413*h,r*.982),(z+.451*h,r*1.22),(z+.487*h,r*1.126)],light,8,pi/8)
    lathe(b,x,y,[(z+.479*h,r*1.095),(z+.591*h,r*.876),(z+.668*h,r*.364),
                 (z+.689*h,r*.257)],roof,12 if full else 8,pi/8)
    cross(b,x,y,z+.686*h,.314*h)


def azulejos(b,x,y,z,r,h,pattern):
    """Paired diagonal cuts give each panel a blue diamond with a white eye.

    Each row has the same meridian vertices. Joining the bands into the
    spherical surface itself keeps all the glaze visible from oblique angles.
    """
    motifs = 8
    n = motifs*8
    def point(i,j):
        a = (i/n+.021*pattern)*2*pi
        t = j*1.359/10
        return x+r*cos(a)*cos(t), y+r*sin(a)*cos(t), z+h*sin(t)
    def colour(i,j):
        u = abs(i%8-4)
        d = abs(j-4)+u
        if j<.94 or j>8.96:
            return 0
        if d<.99:
            return 2 if pattern else 3
        if d<1.99:
            return 1
        if d<3.99:
            return 0
        if d>6.02:
            return 3 if pattern else 2
        return 1
    for i in range(n):
        for j in range(10):
            a,c = point(i,j), point(i+1,j+1)
            p,q = point(i+1,j), point(i,j+1)
            if (i%8<4)==(j<4):
                pair = ((a,p,q),(p,c,q))
                loc = ((.333,.333),(.667,.667))
            else:
                pair = ((a,p,c),(a,c,q))
                loc = ((.667,.333),(.333,.667))
            for tri,(u,v) in zip(pair,loc):
                panel(b,tri,tiles[colour(i+u,j+v)])


def oculus(b,x,y,z,a,r,finish):
    """Inset circular masonry and glass in a drum."""
    def p(d):
        return x+cos(a)*d,y+sin(a)*d,z
    b.tube(p(-r*.212),p(r*.181),r,light,n=12)
    b.tube(p(r*.163),p(r*.213),r*.776,shade,n=10)
    b.tube(p(r*.211),p(r*.229),r*.593,finish,n=9)


def aisle_dome(x,y,pattern):
    b = city_parts()
    r = 1.184
    lathe(b,0,0,[(2.417,1.211),(2.961,1.211),(3.052,1.149),(3.883,1.149)],clay,16)
    for i in range(8):
        a = pi*i/4
        u,v = cos(a)*1.134,sin(a)*1.134
        oculus(b,u,v,3.439,a,.184,'Blue roundel' if i%3 else 'curtain')
        u,v = cos(a+pi/8)*1.152,sin(a+pi/8)*1.152
        b.vertical(u,v,3.052,3.849,.047,honey,n=6)
    lathe(b,0,0,[(3.781,1.153),(3.864,1.236),(3.917,1.243),
                 (3.942,r)],light,24)
    azulejos(b,0,0,3.94,r,1.061,pattern)
    lantern(b,0,0,4.954,.234,1.227,tiles[0])
    church(b,'glazed earthenware',x,y)


def lead_dome(b,z,r,h,stretch,n,roof):
    rows = [(r*cos(1.319*k/10),z+h*sin(1.319*k/10)) for k in range(11)]
    lathe(b,0,0,[(v,u) for u,v in rows],roof,n*4,stretch=stretch)
    for i in range(n):
        a = pi*2*i/n
        path = [(u*cos(a),stretch*u*sin(a),v) for u,v in rows]
        for p,q in zip(path,path[1:]):
            b.tube(p,q,.0164*r,seam,n=4)


def main_dome(x,*,centre=False):
    b = city_parts()
    # The nave has two lower elliptical vaults flanking the crossing.
    r,stretch,h,z = (1.544,1.,1.986,5.034) if centre else (1.639,.704,1.247,3.814)
    drum = r*.948
    lathe(b,0,0,[(2.143,r),(z-1.473,r),(z-1.397,drum),
                 (z-.137,drum),(z-.046,r)],clay,24,stretch=stretch)
    lathe(b,0,0,[(z-1.547,drum),(z-1.464,r*1.015),
                 (z-1.371,drum*1.03)],light,24,stretch=stretch)
    for i in range(12):
        a = i*pi/6
        u,v = drum*cos(a),stretch*drum*sin(a)
        q = a+pi/12
        p,d = drum*cos(q),stretch*drum*sin(q)
        b.vertical(p,d,z-1.345,z-.175,.086,light,n=7)
        b.vertical(p,d,z-.33,z-.177,.089,honey,.127,7)
        if centre:
            archway = city_parts()
            arch(archway,0,-.018,z-1.239,.298,.797,.132,dark)
            arch(archway,0,-.026,z-1.196,.231,.721,.116,
                 'curtain' if i%3 else 'honey')
            archivolt(archway,0,-.083,z-.576,.148,.147,.047,.144,light,7)
            archway.block(0,-.053,z-1.251,.391,.117,.091,honey)
            archway.block(0,-.041,z-.86,.026,.037,.654,shade)
            for side in (-1,1):
                archway.block(side*.164,-.047,z-.887,.057,.104,.666,honey)
            church(archway,'drum lights',u,v,a+pi/2)
        else:
            oculus(b,u,v,z-.781,atan2(v/(stretch*stretch),u),.217,'cool')
    lathe(b,0,0,[(z-.198,r),(z-.096,r*1.075),(z-.035,r*1.08),
                 (z+.012,r)],light,32,stretch=stretch)
    lead_dome(b,z,r,h,stretch,16 if centre else 12,slate)
    if centre:
        lantern(b,0,0,6.926,.377,1.769,slate,full=True)
    else:
        lantern(b,0,0,4.996,.249,1.344,tiles[0])
    church(b,'central lantern' if centre else 'oval vault',x)


def pinnacles(b,x,y,z,h,r):
    lathe(b,x,y,[(z,r),(z+h*.172,r),(z+h*.226,r*1.28),(z+h*.274,r),
                 (z+h*.724,r*.29),(z+h*.892,r*.633),(z+h,r*.091)],light,6)


def fanlight(b,x,y,z,w,h,finish,*,decorated=True):
    spring = z+h-.486*w
    arch(b,x,y-.013,z,w,h,.486*w,shade,9)
    arch(b,x,y-.023,z+.071*w,w*.824,h-.137*w,.419*w,finish,8)
    if decorated:
        archivolt(b,x,y-.086,spring,w*.5,w*.486,w*.128,.125,light,9)
        for side in (-1,1):
            b.block(x+side*w*.557,y-.039,(spring+z)/2,.117*w,.112,spring-z,honey)
        b.block(x,y-.047,z,1.317*w,.135,.168*w,light)
        b.block(x,y-.061,spring,.816*w,.039,w*.061,shade)
        b.block(x,y-.061,(z+spring)/2,w*.061,.043,spring-z,shade)


def belfry(x,y):
    """Twin pilasters round the lower shaft. Both bell stages are open."""
    b = city_parts()
    b.block(0,0,2.287,1.177,1.177,4.596,clay)
    for z,w,h,m in ((.173,1.251,.346,honey),(2.623,1.296,.128,light),
                    (3.964,1.263,.091,honey),(4.183,1.276,.072,light),
                    (4.391,1.336,.156,honey),(4.547,1.389,.156,light)):
        b.block(0,0,z,w,w,h,m)
    for i in range(4):
        p = city_parts()
        fanlight(p,0,-.588,.752,.421,1.053,'curtain',decorated=i in (0,1))
        fanlight(p,0,-.588,2.923,.392,.793,dark,decorated=i in (0,1))
        for side in (-1,1):
            p.block(side*.496,-.587,2.041,.173,.101,3.861,honey)
            p.block(side*.501,-.607,3.831,.212,.148,.153,light)
            p.block(side*.482,-.607,.427,.224,.141,.171,light)
            p.block(side*.439,-.611,4.284,.126,.118,.199,light)
        # Each arch goes all the way through. The archivolt and the
        # curved edge of the spandrel meet inside, behind the trim.
        archivolt(p,0,-.566,5.947,.245,.288,.166,.311,honey,10)
        archivolt(p,0,-.614,5.947,.245,.288,.078,.092,light,10)
        p.block(0,-.407,6.286,.629,.318,.168,clay)
        p.block(0,-.586,6.234,.117,.148,.221,plaster)
        for side in (-1,1):
            q = side*.299
            p.block(q,-.402,5.288,.108,.304,1.364,honey)
            p.block(q,-.463,5.951,.142,.302,.09,light)
            for u in (.377,.546):
                lathe(p,side*u,-.563,[(4.622,.099),(4.837,.104),
                      (4.927,.073),(6.017,.062),(6.076,.098),(6.153,.091)],light,7)
                p.block(side*u,-.561,6.196,.182,.193,.114,honey)
        church(p,'peal',x,y,i*pi/2)
    for i in (-1,1):
        for j in (-1,1):
            b.block(i*.421,j*.421,5.431,.301,.301,1.661,clay)
            pinnacles(b,i*.491,j*.491,6.751,.567,.082)
    lathe(b,0,0,[(5.121,.217),(5.217,.154),(5.471,.112),(5.533,.066)],
          'bronze',12)
    b.vertical(0,0,5.479,6.399,.043,dark,n=6)
    frieze(b,0,0,[(6.231,1.167,1.167),(6.387,1.226,1.226),
                  (6.477,1.331,1.331),(6.582,1.387,1.387)],honey)
    b.block(0,0,6.604,1.414,1.414,.114,light)
    b.block(0,0,6.703,1.265,1.265,.116,honey)
    # The high lantern has an octagonal plan and a dimly lit interior.
    lathe(b,0,0,[(6.742,.529),(6.881,.523),(6.995,.557),
                 (7.051,.532)],light,8,pi/8)
    b.vertical(0,0,7.024,7.971,.268,'Belfry light',n=8)
    for i in range(8):
        a = (i+.5)*pi/4
        u,v = .443*cos(a),.443*sin(a)
        lathe(b,u,v,[(7.031,.088),(7.148,.087),(7.716,.066),
                     (7.811,.092),(7.896,.107)],honey,7)
        outer = city_parts()
        archivolt(outer,0,-.47,7.644,.121,.181,.087,.159,light,7)
        church(outer,'upper bells',x,y,i*pi/4)
    lathe(b,0,0,[(7.82,.491),(7.91,.522),(8.017,.586),(8.098,.612)],light,8,pi/8)
    lathe(b,0,0,[(8.083,.566),(8.214,.453),(8.348,.382),(8.533,.339),
                 (8.715,.246),(8.797,.164)],copper,16)
    for i in range(8):
        a = (i+.5)*pi/4
        u,v = cos(a),sin(a)
        for (r,h),(s,k) in (((.571,8.094),(.352,8.478)),((.352,8.478),(.192,8.78))):
            b.tube((r*u,r*v,h),(s*u,s*v,k),.019,metal,n=5)
        if i%2==0:
            pinnacles(b,u*.522,v*.522,8.035,.351,.039)
    lathe(b,0,0,[(8.763,.219),(8.819,.237),(8.891,.194),
                 (9.121,.181),(9.189,.226)],metal,8,pi/8)
    lathe(b,0,0,[(9.189,.318),(9.278,.214),(9.396,.161),(9.507,.197),
                 (9.639,.178),(9.746,.082),(9.986,.051)],copper,12)
    cross(b,0,0,9.981,.502)
    church(b,'bell tower',x,y)
    wash('Bell chamber',(x-.061,y-.026,4.765),(x,y,5.677),3.471,.346,pilar=True)
    wash('Stone',(x-.438,y-1.613,3.149),(x,y,6.319),14.671,.739,pilar=True)


def portal():
    b = city_parts()
    # The little tympanum on the projecting central bay.
    b.block(0,-.125,1.509,2.346,.429,3.063,clay)
    b.block(0,-.143,2.822,2.524,.517,.155,light)
    b.block(0,-.081,3.029,2.468,.611,.135,honey)
    polygon(b,[(-1.263,3.064),(1.263,3.064),(0,3.814)],-.389,.723,honey)
    polygon(b,[(-.984,3.112),(.984,3.112),(0,3.676)],-.401,.026,shade)
    for s in (-1,1):
        b.tube((1.297*s,-.407,3.035),(0,-.407,3.831),.06,light,n=6)
        lathe(b,s*.88,-.406,[(.07,.117),(.537,.12),(.621,.086),
                             (2.556,.079),(2.62,.129),(2.757,.132)],light,8)
        pinnacles(b,s*1.081,-.246,3.19,.449,.067)
    oculus(b,0,-.422,3.324,-pi/2,.161,'Blue roundel')
    fanlight(b,0,-.341,.04,1.124,1.687,'timber')
    b.block(0,-.423,.533,.051,.138,.998,'bronze')
    fanlight(b,0,-.343,1.969,.503,.664,'honey')
    church(b,'river facade',0,-3.803)


def walls():
    b = city_parts()
    b.block(0,0,1.248,14.721,7.598,2.497,clay)
    b.block(0,0,.192,14.794,7.631,.384,honey)
    b.block(0,0,2.467,14.787,7.691,.119,honey)
    b.block(0,0,2.607,14.881,7.747,.171,light)
    frieze(b,0,0,[(2.708,14.739,7.689),(3.005,13.584,6.541)],'tile')
    frieze(b,0,0,[(2.891,12.521,4.124),(3.376,11.317,2.588)],'redtile')
    church(b,'aisles')
    for x,y,t,n in ((0,-3.799,0,5),(7.361,0,pi/2,2),
                    (0,3.799,pi,5),(-7.361,0,-pi/2,2)):
        b = city_parts()
        for j in range(-n,n+1):
            u = j*1.09
            if y and j==0:
                continue
            if t!=pi:
                fanlight(b,u,0,1.235,.439,.923,'curtain' if j%3 else 'amber',
                         decorated=t in (0,pi/2))
                b.block(u,-.022,.708,.584,.062,.354,shade)
                b.block(u,-.059,.708,.517,.026,.303,clay)
                b.block(u,-.056,2.269,.619,.141,.085,honey)
            for s in (-1,1):
                u1 = u+s*.429
                b.block(u1,-.017,1.354,.116,.146,2.04,honey)
                b.block(u1,-.041,2.314,.157,.186,.157,light)
            if t==0:
                pinnacles(b,u,-.026,2.663,.478,.076)
        church(b,'pilasters',x,y,t)
    portal()


def basilica():
    group('06  •  Basílica del Pilar')
    walls()
    for x in (-6.754,6.754):
        for y in (-3.223,3.223):
            belfry(x,y)
    for x in (-4.764,-1.588,1.588,4.764):
        for y in (-2.431,2.431):
            aisle_dome(x,y,int(x*y>0))
    for x in (-4.199,0,4.199):
        main_dome(x,centre=x==0)


surface('Calzada','e5c79d',.74,texture=('ac8f7a',(15,12,9),.018))
city_bond(surface('Siltstone','d3b89a',.79,texture=('9b7258',(7,11,8),.015)),True)
city_bond(surface('Pier stone','d5b09a',.76,texture=('986e57',(9,11,9),.016)),True)
city_bond(surface('Voussoirs','f6d59f',.68,texture=('b3947e',(9,11,8),.012)),True)
surface('Quay edge','fcdbb0',.72,texture=('c6a57a',(9,11,9),.011))


def level(d):
    return -.059*max(0,d-20.51)-.194*max(0,d-41.093)


def banks():
    group('08  •  Río Ebro')
    water(river,-67,27,73)
    def ground(i,j):
        x,d = bank(-61+2.5*i,j*2.359)
        return xyz(x,d,level(d) if j>=2 else 0.)
    grid_mesh('Road bed',47,42,ground,'Calzada')
    b = city_parts()
    b.block(0,.216,-.772,98,.452,1.483,'Siltstone')
    b.block(0,.184,-.022,98,.452,.113,'Quay edge')
    place(b,'Bank',0,0)
    b = city_parts()
    for j in range(4):
        w = 15.778-.189*j
        d = 8.744-.212*j
        b.block(0,0,.048+j*.061,w,d,.074,'Quay edge')
    place(b,'Pilar • terrace',pilar_u,pilar_v)
    ridge('Muela',385,69,1.117,1.027,.591,('819183','8e7269'),trees=163)


skew = atan2(-1.,-.372)
bridge_u = -2.497
spans = (0.,3.938,8.417,13.663,18.826,23.171,27.219)
span = spans[-1]
width = .741
arrabal = span*sin(skew)


def crossing(t,s):
    return rotate(bridge_u,0,skew,t,s)


def bridge(b,name):
    return place(b,'Puente de Piedra • '+name,bridge_u,0,0,skew)


def deck(t):
    if t<0 or t>span:
        return .012+max(0,1+min(t,span-t)*.5)*.24
    return .252+.746*sin(pi*t/span)**.893


def stone_strip(b,ts,s,depth,low,high,finish):
    """A course of stone following the longitudinal hump in the bridge."""
    rings(b,[[(t,s+v*depth*.5,deck(t)+h) for v,h in
              ((-1,low),(1,low),(1,high),(-1,high))] for t in ts],finish)


def cutwater(b,t):
    # A sharp nose upstream and a rounded one downstream. Each projects
    # a little beyond its spandrel and carries a lookout at deck level.
    z = deck(t)
    def ring(r,k):
        out = [(t-r,-width+.061,k),(t,-width-r*1.211,k),
               (t+r,-width+.061,k),(t+r,width-.021,k)]
        out.extend((t+r*cos(i*pi/8),width-.021+r*sin(i*pi/8),k)
                   for i in range(1,9))
        return out
    for a,c,r,s,m in ((-1.39,-.899,.553,.492,'Pier stone'),(-.899,-.807,.493,.479,'Voussoirs'),
                      (-.807,z-.418,.461,.428,'Siltstone'),(z-.418,z-.302,.434,.477,'Voussoirs'),
                      (z-.302,z-.142,.476,.474,'Siltstone'),(z-.142,z-.039,.487,.513,'Quay edge'),
                      (z-.039,z,.467,.481,'Calzada')):
        rings(b,[ring(r,a),ring(s,c)],m)
    for side in (-1,1):
        s = width*side
        rail = [(t+.433*cos(pi*i/8),s+side*.433*sin(pi*i/8)) for i in range(9)]
        if side<0:
            rail = [(t-.424,s),(t,s-.492),(t+.424,s)]
        for (x,y),(u,v) in zip(rail,rail[1:]):
            b.tube((x,y,z+.083),(u,v,z+.083),.109,'Pier stone',n=7)
            b.tube((x,y,z+.189),(u,v,z+.189),.071,'Quay edge',n=6)
        for edge in (-1,1):
            x = t+edge*.45
            b.block(x,s,z+.139,.159,.198,.278,'Pier stone')
            b.block(x,s,z+.264,.18,.219,.063,'Quay edge')


def arch_span(b,t0,t1):
    mid = (t0+t1)*.5
    w = (t1-t0)*.5-.364
    z = river+.248
    h = deck(mid)-.376-z
    def position(i):
        q = pi*(1-i/28)
        return mid+w*cos(q),z+h*sin(q)
    # One continuous intrados, with separately cut voussoirs standing
    # proud of both faces. The keystone drops below the spring curve.
    strip = []
    for i in range(29):
        t,k = position(i)
        strip.append([(t,-width,k),(t,width,k),
                      (t,width,deck(t)-.095),(t,-width,deck(t)-.095)])
    rings(b,strip,'Pier stone')
    for edge in (-width,width-.047):
        for i in range(19):
            band = .213 if i==9 else .177
            shade = 'Quay edge' if i%3==0 else 'Voussoirs'
            inset = .062 if i==9 else 0
            archivolt(b,mid,edge-.039,z,w-inset,h-inset,band+inset,.128,shade,
                      2,pi*i/19+.003,pi*(i+1)/19-.003)
        for side in (-1,1):
            b.block(mid+w*side,edge,z,.27,.195,.156,'Voussoirs')
    ts = [position(i)[0] for i in range(29)]
    for s in (-width,width):
        stone_strip(b,ts,s,.063,-.228,-.164,'Siltstone')


def lion(t,s,turn):
    b = city_parts()
    frieze(b,0,0,[(0,.453,.401),(.111,.439,.386),(.127,.361,.311),
                 (.681,.347,.303),(.73,.421,.374),(.813,.427,.376)],'Pier stone')
    b.block(0,0,.855,.511,.461,.104,'Voussoirs')
    for side in (-1,1):
        b.tube((.134,side*.076,.927),(.119,side*.081,1.19),.037,'bronze',.061,6)
        b.tube((-.081,side*.078,.934),(-.174,side*.091,1.07),.053,'bronze',.081,7)
    b.tube((-.179,0,1.019),(.073,0,1.23),.129,'bronze',.147,9)
    b.tube((.078,0,1.138),(.07,0,1.356),.166,'bronze',.11,8)
    b.tube((.067,0,1.299),(.24,0,1.277),.113,'bronze',.066,8)
    b.tube((-.191,0,1.061),(-.286,0,.919),.031,'bronze',.018,6)
    place(b,'Puente de Piedra • León',*crossing(t,s),deck(t),skew+turn)


def puente():
    group('09  •  Puente de Piedra')
    b = city_parts()
    for a,c in zip(spans,spans[1:]):
        arch_span(b,a,c)
    for i,t in enumerate(spans):
        if i in (0,len(spans)-1):
            b.block(t,0,-.567,.816,1.549,1.436,'Siltstone')
        else:
            cutwater(b,t)
    ts = [-2.]+[span*j/54 for j in range(55)]+[span+2.]
    stone_strip(b,ts,0,width*2+.041,-.163,0,'Calzada')
    for side in (-1,1):
        y = side*(width-.037)
        stone_strip(b,ts,y,.097,-.151,-.042,'Quay edge')
        for i,(a,c) in enumerate(zip(spans,spans[1:])):
            x = .439 if i!=0 else -.246
            w = .439 if c!=span else -.246
            steps = [a+x+(c-a-w-x)*j/10 for j in range(11)]
            stone_strip(b,steps,y,.107,-.061,.177,'Siltstone')
            stone_strip(b,steps,y,.133,.18,.23,'Quay edge')
        for t in (0,span):
            steps = [-2.,0] if t==0 else [span,span+2.]
            stone_strip(b,steps,y,.079,-.137,.158,'Pier stone')
            lion(t+(-.257 if t==0 else .257),y,pi if t==0 else 0.)
    for steps in ([-2.,0],[span,span+2.]):
        rings(b,[[(t,-width,-.216),(t,width,-.216),(t,width,deck(t)-.127),
                  (t,-width,deck(t)-.127)] for t in steps],'Pier stone')
    # The central memorial cross stands on the upstream lookout.
    y = -width-.307
    x = spans[3]
    z = deck(x)
    b.block(x,y,z+.113,.227,.236,.226,'Siltstone')
    b.block(x,y,z+.256,.255,.25,.077,'Quay edge')
    b.block(x,y,z+.642,.079,.071,.714,'Pier stone')
    b.block(x,y,z+.863,.411,.083,.074,'Pier stone')
    bridge(b,'six river arches')
    for i,(a,c) in enumerate(zip(spans,spans[1:])):
        t = (a+c)*.5
        wash('Arch reflection',(*crossing(t,width+1.017),river+.281),
             (*crossing(t,-.278),deck(t)-.181),11.697,.716)
        wash('Bridge face',(*crossing(a+.581,2.226),river+.198),
             (*crossing(a+.115,.328),deck(a)-.457),6.144,.637)


surface('Parque Macanaz','b1b94e',.81,texture=('55762d',(3,3,4),.023))
surface('River walk','e2c8a9',.76,texture=('a69385',(11,10,3),.012))
surface('Bank shingle','beab86',.86,texture=('776654',(16,12,7),.041))
landing = span*cos(skew)+bridge_u


def shoreline(u):
    w = max(0,u-landing-2.563)
    return arrabal-(13.22+1.181*sin(u*.186))*(1-exp(-(w/11.684)**2))


def trail(u):
    return 14.247+3.841*cos(.132*u)+1.721*sin(.216*u)


def lawn(u,s):
    ramp = min(max((s-4)*.221,0.),1.)
    edge = min(max((abs(u-landing)-3.244)*.375,0.),1.)
    return ramp*edge*(.21+.463*sin(u*.33+s*.227)+.132*cos(s*.441-u*.257))


spine = 82.137-73.5*.813


def bend(s):
    return .498*s-2.186*sin(s*.189)-.716*sin(.331*s)


def lawn_point(u,s):
    x = u+bend(s)
    return x,shoreline(x)-s,lawn(x,s)


def park():
    group('10  •  Parque Macanaz')
    def ground(i,j):
        u = 82.137-i*.813
        if j<=17:
            s = trail(u)*j/17
        else:
            s = trail(u)+1.747+(j-18)*1.164
        p,v,h = lawn_point(u,s)
        return xyz(*bank(p,v),h)
    parkland = grid_mesh('Road bed',166,96,ground,'Parque Macanaz').data
    parkland.materials.append(material('River walk'))
    for i in range(166):
        parkland.polygons[i*96+17].material_index = 1
        if 72<=i<=74:
            for j in range(96):
                parkland.polygons[i*96+j].material_index = 1
    # The steps follow the bend in the north bank, with one vertical
    # face per riser so the shade rests in the joints.
    b = city_parts()
    sections = ((-3.641,.014,'River walk'),(0,.014,'River walk'),
                (.19,.014,'Quay edge'),(.19,-.14,'Pier stone'),
                (.392,-.14,'Calzada'),(.392,-.32,'Siltstone'),
                (.614,-.32,'Calzada'),(.614,-.481,'Siltstone'),
                (.827,-.481,'Calzada'),(.827,-.654,'Siltstone'),
                (1.104,-.654,'Calzada'),(1.104,-1.347,'Siltstone'))
    for i in range(166):
        u = 82.137-i*.813
        p,q = shoreline(u),shoreline(u-.813)
        for (d,h,_),(e,k,m) in zip(sections,sections[1:]):
            panel(b,[(u-.813,q+d,h),(u,p+d,h),(u,p+e,k),(u-.813,q+e,k)],m)
    place(b,'Bank',0,0)


stuccos = ('cream','f2c48e','b85e47','db9467','e5a363','ochre','cream','rose',
           'e6be99','white','c47953','e9b772','dca682','d88755','dcaf88')
roofs = ('b7573a','tile','c46e48','tile','redtile','ad5f48','c87653','9b4a32')
quarters = [District(name,seed,haze) for name,seed,haze in (
    ('Casco antiguo',654,.057),('San Vicente',187,.125),
    ('Calle Mayor',824,.225),('El Coso',731,.344),('Ensanche',884,.465))]


def districts():
    group('11  •  Casco antiguo')
    r = Random(611)
    # Streets by the water keep the angle of the embankment. The denser
    # blocks beyond have a slightly irregular medieval street pattern.
    for row in range(20):
        v = 6.437+row*3.21
        u = max(-64.,-45-v*.418)+r.uniform(.1,.71)
        while u<49-v*.411:
            w = r.uniform(1.689,3.264) if row<6 else r.uniform(2.146,3.854)
            centre = u+w*.5
            u += w+r.uniform(.16,.437)+(r.uniform(.518,1.276) if r.random()<.148 else 0)
            depth = r.uniform(1.578,2.424)
            a = bank_angle+r.uniform(-.038,.038)
            line = v+r.uniform(-.088,.131)
            x,d = bank(centre,line)
            if abs(x)>39+.179*max(0,d) or d>52.496:
                continue
            if row<=2 and (-9.247-w*.5<centre<7.373+w*.5):
                continue
            if row==0 and abs(centre)<25.634+w*.5:
                continue
            if row in (1,2,3) and abs(centre+15.368)<4.327+w*.5:
                continue
            if row in (1,2) and abs(centre-17.866)<2.55+w*.5:
                continue
            tier = min(4,max(0,int((d-4.213)/8.866)))
            n = r.randint(3,5) if row<6 else r.randint(3,6)
            h = n*r.uniform(.439,.584)
            z = level(d+.525*hypot(w,depth))-.046
            h += level(d)-z
            quarters[tier].house(x,d,z,w,depth,h,n,r.choice(stuccos),r.choice(roofs),a,
                                 style=r.choice(('hip','hip','gable','hip','flat')),
                                 rise=r.uniform(.317,.574),bays=max(3,round(1.944*w)),
                                 chimneys=1 if tier<2 and r.random()<.63 else 0,
                                 trim=r.choice(('cream','linen','timber','joinery')))


def balcon(b,x,y,z,w):
    b.block(x,y-.087,z,w,.259,.042,light)
    b.block(x,y-.183,z+.207,w,.026,.028,'iron')
    for i in range(5):
        u = x+w*(i-2)*.237
        b.block(u,y-.185,z+.104,.014,.022,.203,'iron')
    for s in (-1,1):
        b.block(x+s*(w*.5-.012),y-.093,z+.202,.028,.197,.024,'iron')


def paseo_house(u,v,w,d,h,storeys,bays,a,wall,roof,seed):
    b = city_parts()
    r = Random(seed)
    y = -.5*d
    floor = (h-.751)/(storeys-1)
    step = w/bays
    trim = r.choice(('cream','white','linen','sandstone'))
    wood = r.choice(('timber','bottle','iron','reveal'))
    awning = r.choice(('b52e29','bottle','ochre','linen','brick'))
    shutters = r.random()<.537
    b.block(0,.019,h*.5,w,d-.038,h,wall)
    b.block(0,0,.773,w+.056,d+.037,.107,trim)
    b.block(0,.023,.078,w+.051,d+.083,.157,honey)
    # Arched shopfronts with shutters and painted wooden sunshades.
    for i in range(bays):
        x = (i-(bays-1)*.5)*step
        finish = r.choice(('smoke',dark,'curtain','honey','amber','cool'))
        arch(b,x,y,.081,.756*step,.573,.149,finish,7)
        archivolt(b,x,y-.026,.51,step*.381,.152,.047,.079,honey,7)
        if 0<i<bays-1:
            panel(b,[(x+du*step,y+dy,z) for du,dy,z in
                     ((-.499,-.231,.533),(.499,-.231,.533),(.499,-.021,.704),(-.499,-.021,.704))],
                  awning)
            b.block(x,y-.229,.517,step,.028,.061,awning)
        for j in range(storeys-1):
            z = .759+floor*(j+.144)
            win = r.choice(('smoke','curtain','cool','honey','smoke','cool'))
            height = floor*(.674 if j!=storeys-2 else .543)
            b.block(x,y+.017,z+height*.5,step*.463,.062,height+.047,trim)
            b.block(x,y-.016,z+height*.5,step*.371,.021,height,win)
            b.block(x,y-.036,z+height*.5,.019,.023,height,wood)
            if shutters:
                for side in (-1,1):
                    b.block(x+side*.303*step,y-.025,z+height*.5,step*.148,.053,height,wood)
            if j==0 and i%2==0:
                balcon(b,x,y,z-.046,.789*step)
            else:
                b.block(x,y-.022,z,step*.489,.071,.036,trim)
    # Shaded return wall, also visible from the low-angle river view.
    for j in range(storeys):
        z = .491 if j==0 else .741+(j-.547)*floor
        for i in (-1,0,1):
            v0 = i*.291*d
            b.block(w*.5,v0,z,.041,.327,.423,trim)
            b.block(w*.5+.027,v0,z,.026,.244,.357,r.choice(('curtain','smoke','cool','honey')))
    b.block(0,0,h-.046,w+.058,d+.049,.086,trim)
    b.block(0,0,h+.048,w+.161,d+.166,.084,'timber')
    rafter = h+.479+r.random()*.162
    frieze(b,0,0,[(h+.091,w+.183,d+.188),(rafter,max(.223,w-d*.85),.046)],roof)
    b.block(-w*.276,.231,rafter-.226,.241,.276,.736,'brick')
    b.block(-w*.276,.231,rafter+.106,.284,.305,.136,light)
    place(b,'Paseo Echegaray • viviendas',u,v,level(bank(u,v)[1]+.537*hypot(w,d))-.024,a)


def paseo_houses():
    group('12  •  Paseo Echegaray')
    r = Random(2626)
    for side in (-1,1):
        u0 = 9.114 if side<0 else 7.833
        for j,w in enumerate((2.376,3.547,1.941,2.831,2.619,1.938)):
            u = side*(u0+.5*w)
            v = 6.224+r.uniform(-.178,.146)
            n = r.randint(3,5)
            h = n*r.uniform(.603,.749)
            if j==0:
                h,n = (2.487,4) if side<0 else (2.854,4)
            paseo_house(u,v,w,r.uniform(2.194,2.611),h,n,round(w/.582),
                        r.uniform(-.064,.063),r.choice(stuccos),r.choice(roofs),r.randint(1,80000))
            u0 += w+r.uniform(.19,.27)


def seo():
    """La Seo's lantern over a tiled roof, with the clock in front."""
    b = city_parts()
    b.block(0,.419,1.384,8.217,5.983,3.076,clay)
    b.block(0,.421,2.879,8.327,6.122,.159,light)
    frieze(b,0,.419,[(2.973,8.311,6.143),(3.711,5.639,1.767)],'tile')
    lathe(b,-.771,.266,[(3.163,1.43),(4.461,1.437),(4.559,1.497)],honey,8,pi/8)
    lathe(b,-.771,.266,[(4.522,1.507),(4.592,1.638),(4.986,.881)],'tile',8,pi/8)
    for i in range(8):
        a = i*pi/4
        t = a+pi/8
        x,y = cos(t)*1.378-.771, sin(t)*1.378+.266
        u,v = cos(a)*1.296-.771,sin(a)*1.296+.266
        pinnacles(b,x,y,4.533,.628,.117)
        b.vertical(x,y,3.363,4.542,.113,light,n=5)
        for j in (-1,1):
            p,q = u-.195*j*sin(a),v+.195*j*cos(a)
            b.vertical(p,q,3.807,4.293,.121,'curtain' if i%3 else 'honey',n=8)
        b.tube((u,v,4.324),(u+.094*cos(a),v+.094*sin(a),4.324),.116,tiles[2],n=8)
    b.vertical(-.771,.266,4.862,5.573,.616,light,.106,8)
    for k in range(7):
        fanlight(b,(k-3)*1.083,-2.572,.773,.437,1.746,'curtain',decorated=False)
    quarters[1].finish(b,*bank(-15.368,12.761),-.224,bank_angle)
    b = city_parts()
    b.block(0,0,1.763,1.308,1.316,3.823,honey)
    b.block(0,0,3.679,1.433,1.433,.207,light)
    lathe(b,0,0,[(3.737,.778),(3.859,.736),(4.845,.736),
                 (4.927,.791),(5.134,.717),(6.161,.613)],clay,8,pi/8)
    lathe(b,0,0,[(4.832,.748),(4.97,.799),(5.088,.822)],light,8,pi/8)
    lathe(b,0,0,[(6.118,.631),(6.197,.707),(6.258,.716)],light,8,pi/8)
    for i in range(8):
        a = pi*i/4
        p,q = cos(a+pi/8),sin(a+pi/8)
        b.vertical(.672*p,.672*q,5.08,6.239,.079,light,.071,6)
        b.vertical(.717*p,.717*q,3.858,4.942,.084,honey,n=6)
        b.vertical(.628*cos(a),.628*sin(a),5.228,5.991,.117,dark,n=8)
        pinnacles(b,p*.619,q*.619,6.212,.397,.069)
    for i in range(4):
        a = i*pi/2
        u,v = cos(a),sin(a)
        b.tube((u*.662,v*.662,4.384),(u*.743,v*.743,4.384),.261,dark,n=16)
        b.tube((u*.726,v*.726,4.384),(u*.754,v*.754,4.384),.212,plaster,n=16)
        p = (.774*u,.774*v,4.384)
        b.tube(p,(p[0]-.092*v,p[1]+.092*u,4.527),.018,'iron',n=5)
        b.tube(p,(p[0]+.108*v,p[1]-.108*u,4.398),.014,'iron',n=5)
    lathe(b,0,0,[(6.221,.577),(6.468,.412),(6.744,.311),(6.916,.325),
                 (7.161,.209),(7.289,.27),(7.651,.059)],slate,12)
    cross(b,0,0,7.62,.321)
    quarters[1].finish(b,*bank(-15.107,9.363),-.13,bank_angle)
    wash('La Seo',(-15.191,6.715,4.061),(-15.231,9.471,5.627),25.69,.963)


def san_pablo():
    b = city_parts()
    b.block(0,0,1.431,4.729,5.467,2.926,'brick')
    frieze(b,0,0,[(2.877,4.873,5.585),(3.661,.089,3.528)],'tile')
    quarters[0].finish(b,*bank(17.866,11.231),0,bank_angle)
    b = city_parts()
    lathe(b,0,0,[(1.041,.811),(4.616,.793),(4.723,.82),
                 (5.367,.745),(5.709,.693)],clay,8,pi/8)
    for z,r in ((3.606,.821),(4.374,.841),(4.623,.865),(5.463,.807),(5.662,.773)):
        b.vertical(0,0,z-.073,z,r,honey,n=8)
    for j in range(8):
        a = pi*.25*j
        for i in (-1,1):
            u = .69*cos(a)-.134*i*sin(a)
            v = .69*sin(a)+.134*i*cos(a)
            b.vertical(u,v,4.825,5.379,.092,dark,n=6)
        for k in range(3):
            x = (k-1)*.204
            def point(p,z):
                return (*rotate(0,0,a,.769,p+x),z)
            panel(b,[point(-.096,4.021),point(0,3.831),point(.096,4.021),point(0,4.211)],
                  tiles[2] if k==1 else light)
    lathe(b,0,0,[(5.698,.766),(5.991,.416),(6.851,.068)],slate,8,pi/8)
    cross(b,0,0,6.814,.277)
    quarters[0].finish(b,*bank(18.367,10.671),0,bank_angle)
    wash('Campanario',(18.447,8.089,3.576),(18.367,10.671,4.771),17.761,.88)


def illumination():
    for i in (-2,-1,0,1,2):
        x = i*2.844
        wash('Pilar facade',(x,-5.884,.181),(x,-3.517,2.173),37.413,1.529,'ffc369',pilar=True)
    wash('West door',(9.631,-.117,.512),(7.241,-.157,2.136),46.377,1.982,pilar=True)
    for i in (-1,1):
        for j in (-1,1):
            x,y = i*6.754,j*3.223
            wash('Campanile',(x+1.817*i,y-.436,3.928),(x,y,7.337),
                 61.815,1.231,'ffce83',pilar=True)
            wash('Spire',(x-.65,y-1.541,6.661),(x,y,8.43),19.43,.671,'ffe2a2',pilar=True)
    for x in (-4.714,-1.494,1.594,4.714):
        wash('Tiles',(x,-5.673,4.27),(x,-2.416,4.425),21.749,1.261,'ffedca',pilar=True)
    wash('High dome',(-2.471,-2.911,6.741),(0,0,6.062),49.824,1.977,'ffe8d1',pilar=True)
    wash('Lantern',(2.687,-.821,6.521),(0,0,7.262),28.613,1.388,'ffddaa',pilar=True)


planes = [('374329','566d21','97a128','b4be43','d4cd55'),
          ('364536','596f2c','7c9026','9eb43d','c5c954'),
          ('304337','455d2e','608843','899949','b5be6c'),
          ('2a4033','465526','68832c','90a344','b1bf5f'),
          ('523d23','856621','ac871f','d6ab38','e2ca50')]
blooms = [('af2359','d6354a','f95979','ffaba5'),
          ('db641e','ed972d','ffd336','ffe388'),
          ('8f3953','be447a','e773a5','f48daf'),
          ('bac583','f4efbf','f7e1ab','fffad2')]
for palette in planes+blooms:
    for c in palette:
        foliage('Ebro '+c,c)
surface('Platanus','897254',.72,texture=('493220',(8,11,1.7),.013))
woodland = [District('Linden canopy • Casco',611+i,.052+i*.072) for i in range(4)]


def cluster(b,p,r,tall,colors,random,detail):
    """Small lobed crowns, translucent sprays along their sunlit edges."""
    rows = []
    for j,(z,radius) in enumerate(((-.717,.32),(-.287,.833),(.367,.836),(.721,.312))):
        row = []
        for i in range(7):
            a = (i+.294*j)*2*pi/7
            w = radius*r*random.uniform(.731,.912)
            row.append(p+Vector((w*cos(a),w*sin(a),tall*r*(z+.087*sin(a*3)))))
        rows.append(row)
    rings(b,rows,random.choice(colors[:3]))
    for i in range((32,76,163)[detail]):
        a = i*2.399+random.uniform(-.173,.176)
        k = random.uniform(-.91,.97)
        u = sqrt(1-k*k)
        direction = Vector((u*cos(a),u*sin(a),tall*k))
        tangent = Vector((-sin(a),cos(a),random.uniform(-.173,.191)))
        base = p+r*random.uniform(.463,.807)*direction
        reach = r*random.uniform(.292,.503)
        side = tangent*reach*random.uniform(.184,.283)
        tip = base+reach*(direction-up*.241)
        mid = base.lerp(tip,.416)+up*.117*r
        tint = random.choice(colors[1:]) if k>0 else random.choice(colors[:3])
        panel(b,[base,mid-side,tip,mid+side],tint)
        if i%4==0:
            panel(b,[base+.21*side,mid-.219*side,tip+side*.913,mid+side*1.427],colors[2])


def foliage_part(b,u,v,z,wind):
    x,d = bank(u,v)
    if d>4.27:
        ob = woodland[min(3,int((d-4.)//7))].finish(b,x,d,z,bank_angle)
    else:
        ob = place(b,'Linden canopy • ribera',u,v,z)
    faces = ob.data.polygons
    faces.foreach_set('use_smooth',[True]*len(faces))
    ob['breeze'] = wind


def plane(u,v,z,h,tone,*,detail=1,poplar=False,pit=False):
    r = Random(round(517*u+833*v+131*h))
    colors = ['Ebro '+t for t in planes[tone]]
    wood,leaves = city_parts(),city_parts()
    if pit:
        wood.vertical(0,0,0,.047,h*.132,'Quay edge',n=10)
        wood.vertical(0,0,.047,.059,h*.108,'earth',n=10)
    lean = h*r.uniform(-.034,.051)
    fork = Vector((lean,0,h*(.169 if poplar else .329)))
    wood.tube((0,0,-.167),fork,.026*h,'Platanus',.018*h,7)
    n = (6,9,12)[detail]
    for j in range(n):
        t = j/(n-1)
        a = j*2.399+r.uniform(-.114,.177)
        radius = (.068 if poplar else .194)*h*(1-t*t)
        height = h*(.686 if poplar else .532)*(.224+.776*t)
        reach = Vector((radius*cos(a),radius*sin(a),height))
        tip = fork+reach
        if detail==2:
            elbow = fork+.49*reach-h*.048*up
            wood.tube(fork,elbow,.014*h,'Platanus',.008*h,6)
            wood.tube(elbow,tip,.008*h,'Platanus',.003*h,5)
        else:
            wood.tube(fork,tip,.012*h,'Platanus',.005*h,5)
        for i in range(1 if detail==0 else 2):
            k = a+pi*(i+.5)
            w = h*(.031 if poplar else .064)
            centre = tip+Vector((w*cos(k),w*sin(k),h*r.uniform(-.035,.04)))
            size = h*(r.uniform(.073,.099) if poplar else r.uniform(.151,.209))
            cluster(leaves,centre,size,1.817 if poplar else .988,colors,r,detail)
    place(wood,'Ribera • trunks',u,v,z)
    foliage_part(leaves,u,v,z,.317)


def oleander(u,v,z,h,tone,seed,detail=1):
    r = Random(seed)
    b = city_parts()
    palette = ['Ebro '+t for t in planes[r.choice((1,2,3))]]
    for i in range(6 if detail else 4):
        a = i*2.399
        p = Vector((h*.413*cos(a),h*.337*sin(a),h*r.uniform(.233,.437)))
        w = h*r.uniform(.311,.462)
        cluster(b,p,w,1.081,palette,r,detail)
        if tone is None:
            continue
        colors = ['Ebro '+c for c in blooms[tone]]
        for j in range(7 if detail else 4):
            k = 2.399*j+r.uniform(-.244,.243)
            radius = r.uniform(.277,1.052)
            bud = p+Vector((w*radius*cos(k),w*radius*sin(k),w*(1.383-.611*radius)))
            size = w*r.uniform(.117,.276)
            for m in range(5):
                t = m*pi*.4+k
                petal = Vector((cos(t),sin(t),.322))*size
                side = Vector((-sin(t),cos(t),.277))*size*.564
                panel(b,[bud,bud+petal-side,bud+petal*1.39,bud+petal+side],r.choice(colors))
    foliage_part(b,u,v,z,.361)


def boulevard():
    group('13  •  Alameda')
    r = Random(733)
    for i in range(52):
        u = -41.217+1.644*i+.271*sin(i*2.844)
        if -9.348<u<8.324:
            continue
        plane(u,1.011+.251*sin(u*1.31),.016,r.uniform(1.583,2.859),
              r.choice((0,1,1,2,3)),detail=int(abs(u)<28.),pit=True)
        if abs(u)>13 and i%4 in (0,1):
            plane(u+.542,3.472,0,r.uniform(1.461,2.848),r.randint(0,3),pit=True)
    for u,h,v in ((-9.281,2.092,1.612),(-7.74,2.317,1.027),(-6.191,1.941,1.237),
                  (-4.846,1.783,.874),(-3.982,1.414,3.428),(-2.711,1.119,3.566),
                  (-.657,1.681,.858),(2.829,1.861,1.147),(4.158,2.273,1.048),
                  (5.624,1.977,.774),(6.873,2.458,1.096),
                  (7.821,1.684,3.587),(7.429,2.396,7.322)):
        plane(u,v,.014,h,r.choice((0,1,1,2,3)),pit=True)
    # Small dark poplars in the streets between the ochre roofs.
    for j in range(11):
        v = 8.063+3.21*j
        for i in range(15):
            u = i*5.137-42.356+r.uniform(-1.211,1.165)
            if j<2 and -20.731<u<7.528:
                continue
            if (j==2 and -19.757<u<-10.91) or (j==1 and 15.226<u<20.637):
                continue
            x,d = bank(u,v)
            if d>38.211 or abs(x)>39.622:
                continue
            plane(u,v,level(d)-.028,r.uniform(2.417,4.386),r.choice((1,2,3)),
                  detail=0,poplar=i%5 in (1,2))


def groves():
    group('14  •  Macanaz')
    r = Random(817)
    # Keep the line of sight between the banks open through the centre.
    for u,h,poplar in ((-13.67,3.614,1),(-8.214,1.597,1),(-3.749,1.411,0),
                       (.787,1.904,0),(4.613,2.332,0),(6.39,3.424,1),
                       (7.914,3.161,1),(10.041,4.139,0),(33.886,4.47,0),
                       (37.841,3.482,0),(39.669,4.388,1),(40.772,3.416,1),
                       (43.37,3.187,0),(46.017,4.329,0)):
        v = shoreline(u)-r.uniform(3.923,5.091)
        plane(u,v,-.028,h,r.choice((0,1,3,2)),detail=2,poplar=bool(poplar))
    made = []
    for side in (-1,1):
        for j in range(7):
            w = 4.121+j*3.237
            for i in range(17):
                u = spine+side*(w+r.uniform(-1.046,.968))
                s = 9.263+4.571*i+r.uniform(-1.21,1.559)
                if s<22 and abs(u-spine)<8.512:
                    continue
                if abs(s-trail(u)-.836)<2.218:
                    continue
                if j==0 and i in (7,8,9,13,14):
                    continue
                x,v,z = lawn_point(u,s)
                p,d = bank(x,v)
                if abs(p)>33+.169*d or d< -108.167:
                    continue
                if min((hypot(x-q,v-t) for q,t in made),default=10.)<2.639:
                    continue
                made.append((x,v))
                h = r.uniform(2.119,4.541)
                plane(x,v,z-.076,h,r.choice((0,1,2,3,3,4)),detail=2 if j<3 else 1,
                      poplar=r.random()<.273)
    for u0,count,height,tone in ((-2.,9,1.111,None),(2.251,15,.891,1),
                                (7.614,11,1.261,2),(11.87,13,1.118,0),
                                (17.457,6,.829,None),(25.137,11,.842,3),
                                (29.414,7,1.017,0),(32.658,18,1.386,0),
                                (39.483,18,.923,None)):
        for i in range(count):
            u = u0+.416*i
            v = shoreline(u)-r.uniform(3.931,4.727)
            oleander(u,v,-.069,height*r.uniform(.678,1.132),tone,r.getrandbits(16))
    for side in (-1,1):
        for j,count in enumerate((18,12,9,16,13,11,18)):
            offset = 8.711+j*9.922+side*1.826
            tone = (0,None,1,2,None,0,3)[j if side<0 else 6-j]
            for i in range(count):
                u = spine+side*r.uniform(2.076,2.429)
                s = offset+.371*i
                if abs(s-trail(u)-.836)<1.289:
                    continue
                x,v,z = lawn_point(u,s)
                oleander(x,v,z-.056,r.uniform(.633,1.067),tone,r.getrandbits(16))
    for i in range(93):
        u = 2.41+.467*i
        if abs(u-spine)<2.611:
            continue
        s = trail(u)+(2.431 if i%21>10 else -.716)
        x,v,z = lawn_point(u,s)
        oleander(x,v,z-.047,r.uniform(.616,1.079),
                 (None,1,0,None,2,3,None,2,0)[i//11],r.getrandbits(16))


surface('Lamp glass','ffd98b',.27,glow=6.61)
surface('Oiled wood','ab6d41',.61,texture=('623725',(1,12,14),.007))


def standard(u,v,z,h,power):
    b = city_parts()
    lathe(b,0,0,[(0,.059),(.066,.061),(.188,.042),(.263,.027),
                 (.753,.018),(.801,.051),(.829,.064)],'iron',7)
    lathe(b,0,0,[(.813,.053),(.858,.071),(.966,.087)],'Lamp glass',6)
    lathe(b,0,0,[(.955,.104),(.989,.105),(1.046,.033),(1.111,.016)],'iron',6)
    for j in range(6):
        x,y = cos(j*pi/3), sin(j*pi/3)
        b.tube((.051*x,.051*y,.806),(.092*x,.092*y,.981),.008,'iron',n=4)
    ob = place(b,'Alameda • faroles',u,v,z)
    ob.scale = (h,h,h)
    lamp('Lamp glow',xyz(*bank(u+.037,v-.106),z+.871*h),power,h*.139,'ffbe63')


def bench(u,v,z,a):
    b = city_parts()
    for s in (-1,1):
        b.block(.236*s,0,.066,.073,.157,.128,'iron')
        b.block(.236*s,-.058,.138,.036,.034,.262,'iron')
    for j in range(4):
        b.block(0,(j-1.5)*.041,.138,.711,.036,.023,'Oiled wood')
    for j in range(3):
        b.block(0,-.079,.194+.044*j,.726,.022,.036,'Oiled wood')
    place(b,'Arrabal • benches',u,v,z,a)


def balustrade(start,end,*,north=False):
    b = city_parts()
    n = round((end-start)/1.689)
    h = .289 if north else .194
    def point(u,z):
        return u,shoreline(u)-.17 if north else .107,z
    for j in range(n+1):
        u = start+(end-start)*j/n
        w = .199 if north else .128
        b.block(*point(u,h*.581),w,w,h*1.166,'Siltstone')
        b.block(*point(u,h*1.168),w+.036,w+.036,.061,'Quay edge')
        if j==n:
            break
        v = start+(end-start)*(j+1)/n
        for z in (.061,h):
            b.tube(point(u,z),point(v,z),.014,'iron',n=5)
        if north:
            for k in range(1,10):
                x = u+(v-u)*k/10
                b.vertical(x,shoreline(x)-.168,.056,h,.011,'iron',n=4)
    place(b,'Paseo • railings',0,0)


def paseo():
    group('15  •  Paseo de la Ribera')
    r = Random(1261)
    along,over,parkland = [],[],[]
    balustrade(-37.46,-3.767)
    balustrade(-1.201,40.05)
    balustrade(landing+1.814,49.178,north=True)
    for i in range(94):
        u = -34.798+i*.746+r.uniform(-.19,.184)
        v = r.uniform(1.626,2.693)
        along.append((*bank(u,v),.011,r.choice((1,1,2,3,3))))
        if i%5==0 and abs(u-bridge_u)>1.483:
            standard(u,.324,.012,.692,1.611)
        if i%4==0 and abs(u-bridge_u)>1.683:
            wash('Quay',(u,-.652,-.873),(u,.284,.197),3.82,.836)
    for u in (-20.728,-17.16,-13.114,-10.476,9.65,12.581,16.21,19.324,22.617):
        wash('Shops',(u,2.826,.237),(u,5.247,1.84),12.43,.894)
    for i in range(34):
        t = .589+.781*i+r.uniform(-.212,.26)
        s = r.uniform(-.426,.482)
        over.append((*bank(*crossing(t,s)),deck(t)+.008,r.choice((1,1,2,2,3))))
    for i,t in enumerate(spans[1:-1]):
        for s in (-1,1):
            if i==2 and s<0:
                continue
            standard(*crossing(t,s*.956),deck(t),.661,1.801)
    for i in range(44):
        u = -9.353+i*1.29
        v = shoreline(u)
        parkland.append((*bank(u,v-r.uniform(.729,1.916)),.017,r.choice((1,2,2,3))))
        if i%3==0:
            standard(u,v-.358,.016,1.033,4.736)
        if i%3==1 and abs(u-spine)>3.386:
            a = atan2(shoreline(u+.191)-shoreline(u-.191),.382)
            bench(u,v-2.928,.016,a)
    for j in range(38):
        s = 4.32+j*1.78+r.uniform(-.436,.342)
        u = spine+r.uniform(-.619,.564)
        x,v,z = lawn_point(u,s)
        parkland.append((*bank(x,v),z+.014,r.choice((1,1,2,2,3))))
        if j%3==1 and abs(s-trail(u)-.878)>1.82:
            x,v,z = lawn_point(spine+1.073*(1 if j%2==0 else -1),s)
            standard(x,v,z-.039,.94,2.846)
    clothes = ('345563','ca3d35','fff7d3','af3028','d6a755','457ab6',
               'eee7b6','e09167','233c42','6a6f4f','8a5175')
    strollers('Puente de Piedra • walkers',2871,over,clothes,.269)
    strollers('Muelle • walkers',861,along,clothes,.253)
    strollers('Macanaz • walkers',728,parkland,clothes,.343)


def pebbles():
    group('16  •  Orillas del Ebro')
    r = Random(552)
    b = city_parts()
    for j in range(36):
        u = j*1.787-32.319
        if abs(u-bridge_u)<1.447:
            continue
        b.block(u,-.034,-.607,.223,.257,1.216,'Pier stone')
        b.block(u,-.061,-.258,.294,.332,.136,'Voussoirs')
        extent = r.choice((.07,.237,.381,.237,.374,.637))
        for i in range(16):
            x = u+r.uniform(-.891,.956)
            v = r.uniform(-extent,-.021)
            w = r.uniform(.084,.214)
            lathe(b,x,v,[(river-.097,w*1.171),(river+.019,w),
                          (river+w*.696,w*.411)],'Bank shingle',5,i*.431)
        if extent>.28:
            for k in range(3):
                x = u+r.uniform(-.855,.723)
                h = r.uniform(.248,.687)
                oleander(x,-.143,river+.043,h,None,r.getrandbits(16),detail=0)
    place(b,'Bank',0,0)
    for j in range(18):
        u = -24.277+j*2.874
        if abs(u-bridge_u)<2.94 or -1.781<u<2.18:
            continue
        for i in range(4):
            oleander(u+.264*i,1.14,-.019,r.uniform(.258,.46),
                     0 if j%5==0 else None,r.getrandbits(16),detail=0)


basilica()
banks()
puente()
park()
districts()
paseo_houses()
seo()
san_pablo()
illumination()
boulevard()
groves()
paseo()
pebbles()
