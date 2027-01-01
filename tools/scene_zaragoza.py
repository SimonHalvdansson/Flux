"""Zaragoza. The Pilar's eleven domes above the plane trees of the Ebro.

The long facade runs along u. v increases inland from the Paseo Echegaray
quay. The bridge has a third axis, skewed to show its arch openings from
the opposite bank.

The embankment runs from 300 to 120 degrees, so the camera looks due south:
over the old town to the pine hills of Torrero, the dry mesas of La Plana with
their turbines, and the pale Iberian sierras. The Expo site and Moncayo lie
to the west and north-west, behind the picture plane.
"""
from math import hypot, radians
from random import Random
from mathutils.bvhtree import BVHTree
import numpy as np
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from city_districts import District
from hillside import Batch, TreeSpan, aim_camera, color, foliage, key, moments

pitch = 10.2
sight = radians(pitch)
distance = focus*1.364
eye_d, eye_z = -distance*cos(sight), 4.6+distance*sin(sight)
aim_camera(xyz(0,eye_d,eye_z),pitch,480)
import backdrop as bd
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
    # Carry the lowest course of tiles down into the stone cornice.
    frieze(b,0,0,[(2.678,14.803,7.731),(3.005,13.584,6.541)],'tile')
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


# The city behind the first houses. Its streets follow the embankment.
town = bd.City('Zaragoza',5026,near=18.,far=108.,top=.451,level=-.03,turn=bank_angle,shrink=.42,
               cell=(9.6,8.2),storey=.58,pitch=.42,street=.6,haze=(.03,.37),start=-14.,paint=92.)


def level(d):
    return town.base(d)+.03


def inland(x,d):
    """Distance behind the edge of the quay."""
    return (d-1.077)*cos(bank_angle)-(x+2.278)*sin(bank_angle)


def ebro():
    """The common swell, on a mesh with fewer rows. The bump map holds the finest ripples."""
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .052
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .105
    nx,ny,near,far = 172,336,-61.,22.6
    def wave(i,j):
        d = near+(far-near)*j/ny
        x = (i/nx-.5)*73.6*(1+max(d,0)/focus)
        shear = .54*cos(x*.68+d*.33)+.42*sin(.51*x-.43*d)
        gust = .68+.19*sin(.72*x+.6*d)+.13*sin(.33*x-.78*d)
        z = .023*sin(.39*x+1.64*d+shear)+.012*sin(1.17*x-2.36*d+.81*sin(.48*d))
        z += .009*gust*sin(1.03*x+6.95*d+2*shear)
        return xyz(x,d,river+z*(1-.007*max(0,d)))
    grid_mesh('Inlet',nx,ny,wave,'Fjord')


def banks():
    group('08  •  Río Ebro')
    ebro()
    def ground(i,j):
        x,d = bank(-61+2.5*i,j*2.359)
        return xyz(x,d,level(d) if j>=2 else 0.)
    # The streets of the city continue from here, 3 cm lower.
    grid_mesh('Road bed',47,5,ground,'Calzada')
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
             (*crossing(t,-.278),deck(t)-.181),24.,.93)
        wash('Bridge face',(*crossing(a+.581,2.226),river+.198),
             (*crossing(a+.115,.328),deck(a)-.457),13.4,.77)


surface('Parque Macanaz','7a983a',.81,texture=('4e7228',(3,3,4),.023))
surface('River walk','e2c8a9',.76,texture=('a69385',(11,10,3),.012))
surface('Bank shingle','beab86',.86,texture=('776654',(16,12,7),.041))
landing = span*cos(skew)+bridge_u


def shoreline(u):
    w = max(0,u-landing-2.563)
    return arrabal-(13.22+1.181*sin(u*.186))*(1-exp(-(w/11.684)**2))


def trail(u):
    return 14.247+3.841*cos(.132*u)+1.721*sin(.216*u)


# Level ground in the rolling park: place along the bank, metres inland, radius, height.
fountain_u,fountain_s = 25.05,9.65
kiosk_u,kiosk_s = 30.4,26.2
pergola_u,pergola_s = 42.,25.2
parterre_u,parterre_s = 43.1,28.75
play_u,play_s = 17.4,24.6
level_ground = ((fountain_u,fountain_s,3.1,.02),(kiosk_u,kiosk_s,3.1,.12),(pergola_u,pergola_s,2.7,.42),
                (parterre_u,parterre_s,2.6,.42),(play_u,play_s,2.8,.02))


def ease(t):
    t = min(max(t,0.),1.)
    return t*t*(3-2*t)


# Rose beds beside the main walk: side, then from and to in metres inland.
rose_borders = ((-1.,13.6,17.),(-1.,18.6,22.2),(-1.,29.2,33.),(-1.,34.6,39.),(1.,14.4,18.4),(1.,20.,23.6),(1.,28.6,32.4),(1.,34.,38.4))


def lawn(u,s):
    ramp = min(max((s-4)*.221,0.),1.)
    edge = min(max((abs(u-landing)-3.244)*.375,0.),1.)
    z = ramp*edge*(.21+.463*sin(u*.33+s*.227)+.132*cos(s*.441-u*.257))
    for x,t,r,h in level_ground:
        away = hypot(u-x,shoreline(u)-s-shoreline(x)+t)
        if away<r+1.8:
            z += ease((r+1.8-away)/1.8)*(h-z)
    return z


spine = 82.137-73.5*.813


def bend(s):
    return .498*s-2.186*sin(s*.189)-.716*sin(.331*s)


def lawn_point(u,s):
    x = u+bend(s)
    return x,shoreline(x)-s,lawn(x,s)


def note(ob,label,values):
    """Hand each vertex its place in the plan, for the paths and beds of the shader."""
    ob.data.attributes.new(label,'FLOAT_VECTOR','POINT').data.foreach_set(
        'vector',[w for v in values for w in v])


class Figure:
    """A number in a material, so that a plan can be written as plain arithmetic."""
    def __init__(self,tree,socket):
        self.tree,self.socket = tree,socket

    def do(self,op,*rest,clamp=False):
        n = self.tree.nodes.new('ShaderNodeMath')
        n.operation,n.use_clamp = op,clamp
        for slot,v in zip(n.inputs,(self,*rest)):
            if isinstance(v,Figure):
                self.tree.links.new(v.socket,slot)
            else:
                slot.default_value = v
        return Figure(self.tree,n.outputs[0])

    def __add__(self,v): return self.do('ADD',v)
    def __sub__(self,v): return self.do('SUBTRACT',v)
    def __mul__(self,v): return self.do('MULTIPLY',v)
    __radd__,__rmul__ = __add__,__mul__
    def __rsub__(self,v): return self*-1.+v
    def below(self,edge,soft=.03):
        """1 below the edge, 0 above it, with a soft change of the given width."""
        return ((edge-self)*(1./soft)).do('ADD',.5,clamp=True)
    def above(self,edge,soft=.03): return 1.-self.below(edge,soft)
    def reach(self,v,x,y):
        """Distance from a point of the plan."""
        a,b = self-x,v-y
        return (a*a+b*b).do('SQRT')
    def beside(self,v,a,b):
        """Distance from the straight line between two points."""
        dx,dy = b[0]-a[0],b[1]-a[1]
        t = ((self-a[0])*dx+(v-a[1])*dy).do('MULTIPLY',1./(dx*dx+dy*dy),clamp=True)
        p,q = self-a[0]-t*dx,v-a[1]-t*dy
        return (p*p+q*q).do('SQRT')


class Plan:
    """Draws on the ground of a material, in the coordinates that note() stored."""
    def __init__(self,mat,label):
        self.tree = mat.node_tree
        self.shader = self.tree.nodes['Principled BSDF']
        self.place,self.axes = self.read(label)
        self.tone = self.shader.inputs['Base Color'].links[0].from_socket

    def read(self,label):
        n = self.tree.nodes.new('ShaderNodeAttribute')
        n.attribute_name = label
        split = self.tree.nodes.new('ShaderNodeSeparateXYZ')
        self.tree.links.new(n.outputs['Vector'],split.inputs[0])
        return n.outputs['Vector'],[Figure(self.tree,s) for s in split.outputs]

    def scaled(self,x,y):
        n = self.tree.nodes.new('ShaderNodeVectorMath')
        n.operation = 'MULTIPLY'
        self.tree.links.new(self.place,n.inputs[0])
        n.inputs[1].default_value = (x,y,0.)
        return n.outputs[0]

    def noise(self,x,y,detail=2.):
        n = self.tree.nodes.new('ShaderNodeTexNoise')
        self.tree.links.new(self.scaled(x,y),n.inputs['Vector'])
        n.inputs['Scale'].default_value,n.inputs['Detail'].default_value = 1.,detail
        return Figure(self.tree,n.outputs[0])

    def cells(self,x,y):
        """Distance to the nearest of many scattered points, and three random figures of that point."""
        n = self.tree.nodes.new('ShaderNodeTexVoronoi')
        self.tree.links.new(self.scaled(x,y),n.inputs['Vector'])
        n.inputs['Scale'].default_value = 1.
        split = self.tree.nodes.new('ShaderNodeSeparateColor')
        self.tree.links.new(n.outputs['Color'],split.inputs[0])
        return Figure(self.tree,n.outputs['Distance']),[Figure(self.tree,s) for s in split.outputs]

    def paint(self,tone,share):
        n = self.tree.nodes.new('ShaderNodeMixRGB')
        self.tree.links.new(share.socket,n.inputs[0])
        self.tree.links.new(self.tone,n.inputs[1])
        n.inputs[2].default_value = color(tone)
        self.tone = n.outputs[0]

    def finish(self):
        self.tree.links.new(self.tone,self.shader.inputs['Base Color'])


def park_plan():
    """Walks of ochre sand, mown bands, dry grass and flowers, drawn into the one rolling surface of the park."""
    p = Plan(material('Parque Macanaz'),'Plan')
    x,v,s = p.axes
    w,t,_ = p.read('Ways')[1]
    fine,broad = p.noise(3.1,3.1),p.noise(.22,.22,3.)
    edge = (fine-.5)*.34
    # Bands of the mower run up towards the river. The long grass between the walks has gone yellow.
    band = ((x*.55+v*.83)*4.1).do('SINE')
    walk,cross = w.do('ABSOLUTE'),(t-.87).do('ABSOLUTE')
    wild = (broad+walk.below(3.,2.)*-.09).above(.525,.04)
    p.paint('95af49',band.above(0.,.4)*.62)
    p.paint('54792b',broad.below(.44,.12)*.55)
    p.paint('c4ab5e',wild*(fine*.7+.3))
    p.paint('767d33',wild*p.noise(9.,3.).below(.46,.1)*.65)
    for size,share,radius,tones in ((4.4,.36,.23,('fbf3e2','f3ca35','fbf3e2')),(3.2,.36,.22,('d8432f','d8432f','9a78bd'))):
        away,(a,c,e) = p.cells(size,size)
        drift = wild*p.noise(.62,.62).above(.5,.06)
        for k,tone in enumerate(tones):
            p.paint(tone,away.below(radius,.1)*drift*c.above(1-share,.01)*a.above(k/3,.01)*a.below((k+1)/3,.01))
    # A trodden margin beside every walk, then the sand itself with its kerb of pale stone.
    at = lambda a,b: (a,shoreline(a)-b)
    inland_ = s.above(3.4,.2)
    trodden = [x.beside(v,at(*a),at(*b))+edge*.4 for a,b in (((27.3,11.4),(29.2,23.4)),((36.9,23.6),(39.4,24.2)),((19.6,19.),(18.4,22.4)),((9.1,16.8),(7.9,10.)),((33.9,12.2),(33.2,3.4)))]
    for line in trodden:
        p.paint('8a8a45',line.below(.45,.3)*inland_*.8)
        p.paint('d4b98a',line.below(.25,.12)*inland_*.85)
    for off,wide in ((cross+edge*.25,.72),(walk+edge*.18,1.12)):
        p.paint('8a8a45',off.below(wide+.16,.26)*inland_*.75)
        p.paint('dfc08c',off.below(wide,.05)*inland_)
        p.paint('c29c68',off.below(wide,.05)*inland_*p.noise(5.,5.).below(.45,.14)*.5)
        p.paint('f1e2c2',off.below(wide,.03)*off.above(wide-.09,.03)*inland_*.9)
    # Dark soil under the roses on both sides of the main walk.
    for side,a0,a1 in rose_borders:
        soil = (w*side-1.47).do('ABSOLUTE').below(.27,.05)*s.above(a0,.1)*s.below(a1,.1)
        p.paint('6a5b38',soil*.85)
    # The place around the fountain: rings of cream and brick with fine joints.
    x0,v0 = at(fountain_u,fountain_s)
    ring = x.reach(v,x0,v0)
    disc = ring.below(3.1,.04)
    around = (v-v0).do('ARCTAN2',x-x0)*(24/(2*pi))
    p.paint('8a8a45',ring.below(3.28,.2)*.7)
    p.paint('ecd7b1',disc)
    p.paint('c4875f',(ring*1.4).do('FRACT').below(.24,.04)*disc*.75)
    p.paint('a5876a',(around.do('FRACT')-.5).do('ABSOLUTE').above(.47,.02)*disc*.5)
    p.paint('fff3d9',disc*ring.above(2.96,.03))
    # Gravel under the tables, flags under the pergola, sand for the children.
    x0,v0 = at(kiosk_u,kiosk_s)
    yard = x.reach(v,x0,v0)+edge
    p.paint('8a8a45',yard.below(3.4,.3)*.75)
    p.paint('e0c896',yard.below(3.24,.08))
    p.paint('b99a6a',yard.below(3.24,.08)*fine.below(.46,.14)*.5)
    # Pergola and rose garden share one bearing.
    for (x0,v0),(long,deep),tone in ((at(parterre_u,parterre_s),(2.95,1.62),'e6cfa2'),(at(pergola_u,pergola_s),(3.35,1.1),'e3c7a0')):
        a,b = (x-x0)*cos(-.12)+(v-v0)*sin(-.12),(v-v0)*cos(-.12)-(x-x0)*sin(-.12)
        floor = a.do('ABSOLUTE').below(long,.05)*b.do('ABSOLUTE').below(deep,.05)
        p.paint('8a8a45',a.do('ABSOLUTE').below(long+.2,.25)*b.do('ABSOLUTE').below(deep+.2,.25)*.7)
        p.paint(tone,floor)
    for m,size in ((a,2.3),(b,2.3)):
        p.paint('a07a58',((m*size).do('FRACT')-.5).do('ABSOLUTE').above(.455,.03)*floor*.6)
    x0,v0 = at(play_u,play_s)
    sand = x.reach(v,x0,v0)+edge*1.3
    p.paint('8a8a45',sand.below(2.95,.3)*.8)
    p.paint('e6c88d',sand.below(2.8,.1))
    p.paint('c7a468',sand.below(2.8,.1)*fine.below(.46,.12)*.5)
    p.finish()


def walk_plan(ob):
    """Pale slabs, a course of cobbles at the railing and a red track for bicycles, on the walk along the river."""
    note(ob,'Plan',[(c.x,c.y,shoreline(c.x)-c.y) for c in (q.co for q in ob.data.vertices)])
    p = Plan(material('River walk'),'Plan')
    x,v,s = p.axes
    fine = p.noise(4.,4.)
    p.paint('cfae8c',p.noise(.7,1.3,3.).above(.53,.1)*.6)
    slab = (((x*1.03).do('FRACT')-.5).do('ABSOLUTE').above(.475,.02)+((s*1.6).do('FRACT')-.5).do('ABSOLUTE').above(.465,.03)).do('MINIMUM',1.)
    p.paint('a88b70',slab*.55)
    p.paint('9c8a78',s.below(.34,.02)*.8)
    p.paint('6f6055',s.below(.34,.02)*fine.below(.47,.1)*.6)
    track = s.above(2.06,.02)*s.below(2.86,.02)
    p.paint('c4785a',track*.9)
    p.paint('a55c43',track*fine.below(.45,.12)*.45)
    p.paint('fbf1dc',(s-2.09).do('ABSOLUTE').below(.028,.012)+(s-2.83).do('ABSOLUTE').below(.028,.012))
    p.paint('fbf1dc',(s-2.46).do('ABSOLUTE').below(.022,.012)*((x*.9).do('FRACT')).below(.45,.02))
    p.finish()


def park():
    global meadow_faces
    group('10  •  Parque Macanaz')
    def spot(i,j):
        u = 82.137-i*.813
        return u,trail(u)*j/17 if j<=17 else trail(u)+1.747+(j-18)*1.164
    def ground(i,j):
        p,v,h = lawn_point(*spot(i,j))
        return xyz(*bank(p,v),h)
    parkland = grid_mesh('Road bed',166,93,ground,'Parque Macanaz')
    meadow_faces = BVHTree.FromPolygons([v.co[:] for v in parkland.data.vertices],[p.vertices[:] for p in parkland.data.polygons])
    grid = [spot(i,j) for i in range(167) for j in range(94)]
    note(parkland,'Plan',[(*lawn_point(u,s)[:2],s) for u,s in grid])
    note(parkland,'Ways',[(u-spine,s-trail(u),0.) for u,s in grid])
    park_plan()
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
    walk_plan(place(b,'Bank',0,0))


stuccos = ('cream','f2c48e','b85e47','db9467','e5a363','ochre','cream','rose',
           'e6be99','white','c47953','e9b772','dca682','d88755','dcaf88')
roofs = ('b7573a','tile','c46e48','tile','redtile','ad5f48','c87653','9b4a32')
quarters = [District(name,seed,haze) for name,seed,haze in (
    ('Casco antiguo',654,.057),('San Vicente',187,.125),('Calle Mayor',824,.225))]


def embankment():
    """Plainer houses continue the front row to both edges of the picture."""
    group('11  •  Casco antiguo')
    r = Random(611)
    v = 6.437
    u = -45-v*.418+r.uniform(.1,.71)
    while u<49-v*.411:
        w = r.uniform(1.689,3.264)
        centre = u+w*.5
        u += w+r.uniform(.16,.437)+(r.uniform(.518,1.276) if r.random()<.148 else 0)
        depth = r.uniform(1.578,2.424)
        a = bank_angle+r.uniform(-.038,.038)
        x,d = bank(centre,v+r.uniform(-.088,.131))
        if abs(x)>39+.179*max(0,d) or abs(centre)<25.634+w*.5:
            continue
        tier = min(2,max(0,int((d-4.213)/8.866)))
        n = r.randint(3,5)
        h = n*r.uniform(.439,.584)
        z = level(d+.525*hypot(w,depth))-.046
        h += level(d)-z
        quarters[tier].house(x,d,z,w,depth,h,n,r.choice(stuccos),r.choice(roofs),a,
                             style=r.choice(('hip','hip','gable','hip','flat')),
                             rise=r.uniform(.317,.574),bays=max(3,round(1.944*w)),
                             chimneys=1 if tier<2 and r.random()<.63 else 0,
                             trim=r.choice(('cream','linen','timber','joinery')))


def niche(b,a,out,u,z,w,h,finish):
    """A round-headed opening on the side of a shaft that faces the angle a."""
    rows = [(u-w*.5,z),(u+w*.5,z)]+[(u+w*.5*cos(k*pi/4),z+h-w*.5+w*.5*sin(k*pi/4)) for k in range(5)]
    panel(b,[(*rotate(0,0,a,p,-out),q) for p,q in rows],finish)


def mudejar(h,w,crown):
    """A square Aragonese belfry: lozenges of raised brick with glazed studs, paired bell arches."""
    b = city_parts()
    b.block(0,0,.5*h,w,w,h,clay)
    for z,k,t in ((.03,1.1,.06),(.31,1.06,.018),(.345,1.05,.014),(.62,1.06,.018),(.655,1.05,.014),
                  (.9,1.1,.016),(.925,1.16,.02)):
        b.block(0,0,z*h,k*w,k*w,t*h,honey)
    for i in range(4):
        a = i*pi/2
        def at(u,z,out=.02):
            return (*rotate(0,0,a,u*w,-(.5+out)*w),z*h)
        for j in range(3):
            niche(b,a,.507*w,(j-1)*.28*w,.12*h,.13*w,.13*h,dark)
            for k in (.415,.545):
                u = (j-1)*.29
                for s in (-1,1):
                    for q in (-1,1):
                        panel(b,[at(u,k+q*.062)[:3],at(u+s*.145,k),at(u+s*.105,k),at(u,k+q*.045)],honey)
                panel(b,[at(u-.05,k),at(u,k-.021),at(u+.05,k),at(u,k+.021)],tiles[2+(j+i)%2])
        for s in (-1,1):
            niche(b,a,.507*w,s*.21*w,.675*h,.3*w,.2*h,honey)
            niche(b,a,.516*w,s*.21*w,.675*h,.22*w,.18*h,dark)
    if crown=='merlons':
        for i in range(4):
            for j in range(3):
                x,y = rotate(0,0,i*pi/2,(j-1.5)/3*w,-.5*w)
                b.block(x,y,.965*h,.15*w,.15*w,.075*h,clay)
    elif crown=='tile':
        frieze(b,0,0,[(.935*h,1.24*w,1.24*w),(1.05*h,.06*w,.06*w)],'tile')
        cross(b,0,0,1.045*h,.09*h)
    else:
        lathe(b,0,0,[(.935*h,.47*w),(1.13*h,.45*w),(1.15*h,.52*w)],clay,8,pi/8)
        for j in range(8):
            niche(b,j*pi/4,.436*w,0,.965*h,.2*w,.13*h,dark)
        lathe(b,0,0,[(1.145*h,.54*w),(1.2*h,.3*w),(1.36*h,.03*w)],slate,8,pi/8)
        cross(b,0,0,1.35*h,.1*h)
    return b


def zuda():
    """The keep of the Moorish governors, with an open gallery under broad eaves."""
    b = city_parts()
    h,w,l = 4.75,1.62,1.48
    b.block(0,0,.4*h,w,l,.8*h,clay)
    b.block(0,0,.08*h,1.04*w,1.05*l,.16*h,'Siltstone')
    for z in (.31,.55,.785):
        b.block(0,0,z*h,1.05*w,1.05*l,.018*h,honey)
    b.block(0,0,.86*h,.84*w,.84*l,.16*h,dark)
    for a,p,q in ((0,w,l),(pi/2,l,w),(pi,w,l),(-pi/2,l,w)):
        for j in (-1,0,1):
            niche(b,a,.507*q,j*.28*p,.37*h,.12*p,.11*h,dark)
            niche(b,a,.507*q,j*.28*p,.61*h,.12*p,.12*h,dark)
        # The next side brings the column of the last corner.
        for j in range(4):
            x,y = rotate(0,0,a,(j-2)*.235*p,-.47*q)
            b.block(x,y,.86*h,.055*w,.055*w,.15*h,honey)
    b.block(0,0,.945*h,1.02*w,1.02*l,.028*h,clay)
    frieze(b,0,0,[(.955*h,1.24*w,1.27*l),(.968*h,1.24*w,1.27*l),(1.1*h,.3*w,.06*l)],'tile')
    return b


def panetes():
    """San Juan de los Panetes. Its octagonal tower leans towards the square."""
    b = city_parts()
    b.block(1.52,.58,.94,2.62,3.71,1.88,clay)
    frieze(b,1.52,.58,[(1.86,2.78,3.86),(2.52,.08,2.61)],'tile')
    lathe(b,1.52,.93,[(1.91,.79),(2.71,.79),(2.76,.85),(3.21,.53),(3.43,.11)],'tile',8,pi/8)
    h = 5.36
    lathe(b,0,0,[(0,.69),(.8*h,.66),(.81*h,.72),(.83*h,.72)],clay,8,pi/8)
    for z,r in ((.27,.71),(.5,.7),(.62,.7)):
        b.vertical(0,0,(z-.012)*h,z*h,r,honey,n=8)
    for j in range(8):
        a = j*pi/4
        niche(b,a,.615,0,.645*h,.27,.13*h,dark)
        for z in (.36,.44,.57):
            panel(b,[(*rotate(0,0,a,p,-.652),z*h+q) for p,q in ((-.13,0),(0,-.15),(.13,0),(0,.15))],honey)
    lathe(b,0,0,[(.825*h,.74),(.865*h,.47),(1.02*h,.05)],slate,8,pi/8)
    cross(b,0,0,1.01*h,.31)
    b.vs = [(x-.034*z if x<.8 else x,y,z) for x,y,z in b.vs]
    return b


def horizon():
    group('12  •  Zaragoza hacia el sur')
    for u,v,w,l in ((pilar_u,9.9,17.6,10.8),(-15.368,12.761,9.4,7.2),(-15.107,9.363,2.6,2.6),
                    (17.866,11.231,6.,6.8)):
        town.reserve(*bank(u,v),w,l,bank_angle)
    # Nothing shows in the lee of the basilica up to its row of small domes.
    town.reserve(1.1,25.,12.4,15.4)
    # Paseo de la Independencia runs on into Gran Vía. Camino de las Torres is on the left.
    town.avenue([(12.6,17.),(14.6,28.),(16.9,41.),(20.9,64.)],1.6)
    town.avenue([(-17.4,27.),(-20.9,42.),(-24.6,60.)],1.35)
    town.put(zuda(),*bank(8.95,10.9),bank_angle,name='Torreón de la Zuda',haze=.05,flood=.3)
    town.put(panetes(),*bank(12.15,12.2),bank_angle,name='San Juan de los Panetes',haze=.06,flood=.3)
    def skyline(u,top,parts,turn=.35,**look):
        x,d = town.spot(u,top)
        # Keep the street in front of it open.
        town.reserve(x-.09*x,d-3.4,3.2,5.6,.2)
        town.put(parts,x,d,turn,**look)
    # Mudéjar belfries of the old parishes. Of San Miguel and San Gil only the upper half shows.
    skyline(-9.75,.4855,mudejar(4.9,1.14,'tile'),name='La Magdalena',haze=.12,flood=.35)
    skyline(-5.82,.4705,mudejar(4.1,.98,'merlons'),name='San Miguel de los Navarros',haze=.17,flood=.35)
    skyline(8.5,.4755,mudejar(3.5,.9,'lantern'),-.3,name='San Gil Abad',haze=.14,flood=.35)
    skyline(10.75,.4675,bd.church(4.1,2,wall='sandstone',head='helm',cap='slate',crossing='dome'),
            -.5,name='Santa Engracia',haze=.18,flood=.35)
    # The tallest structures of the modern city stand around Vía Hispanidad.
    skyline(7.3,.4585,bd.tv_tower(5.,pods=2,pod=.7,wide=1.3),name='Pirulí',haze=.24)
    skyline(9.2,.4595,bd.skyscraper(3.1,1.05,.8,style='stone',tone='b98262',pitch=.15,storey=.17),
            bank_angle,name='Torre Aragonia',haze=.27)
    for u,top,h,tone in ((13.3,.4605,2.1,'d9bd98'),(16.6,.4595,2.3,'c08a68'),(20.4,.4605,1.9,'e4d3b8'),
                         (-7.,.4585,1.7,'d3a981'),(-13.3,.4605,2.1,'c6906c'),(-19.3,.4605,2.2,'e0caa9')):
        skyline(u,top,bd.skyscraper(h,1.25,.75,style='slab',tone=tone,pitch=.15,storey=.17),
                bank_angle,name='Ensanche',haze=.3)
    r = Random(909)
    def kinds(x,d):
        v = inland(x,d)
        if v<36.:
            return 'old' if r.random()<.94 else 'square'
        if v<60.:
            return r.choice(('quarter','quarter','quarter','quarter','park','estate'))
        return r.choice(('estate','quarter','estate','villas','park','quarter'))
    town.fill(kinds=kinds,where=lambda x,d: inland(x,d)>8.5,rise=.2,roof=('hip','flat','flat'),
              old=('hip','gable','gable'),walls=('e6bd8a','d4935f','c27650','ecd9b8','b06142','d8ab7c','e2c596'),
              roofs=('b5654a','a55a43','c07a58','97543f','b48768'),trees=('465c34','5f713a','344a2f','787c40'),
              lawn='85884f',paving='b39d86',leafy=.95,cypress=.1,pines=.3,lit=.36,lamps=6,glow=.7,slabs=(4,5,6,7))
    town.stats()
    # Torrero and Buenavista carry the last pines before the steppe.
    pinares = bd.hills('Pinares de Torrero',[(-34,.7),(-21,.75),(-16,1.),(-11.2,1.42),(-7.4,1.1),(-3,.62),(3,.5),
                       (6.,.62),(8.2,1.),(9.9,1.36),(12,.95),(15,.6),(20,.75),(34,.65)],d=122.,foot=.4505,
                       haze=.24,woods=('36503c','62703f'),canopy=.1,seed=5,lights=30,detail=.72)
    mesa = bd.mountains('La Plana',[(-34,1.45),(-27,1.52),(-25.9,.98),(-22,.9),(-20.9,1.42),(-14.8,1.5),(-13.8,1.02),
                        (-9.4,.98),(-8.5,1.42),(-3.4,1.46),(-2.4,1.),(3.4,1.02),(4.5,1.66),(14.6,1.8),(15.7,1.24),
                        (18,1.18),(19.1,1.86),(34,1.95)],d=150.,foot=.4495,haze=.3,sky=.06,rugged=.36,
                        rock=('cda37f','a27a62'),cover=('a3966a','b99f70'),treeline=.42,mist=.1,seed=21,detail=.72)
    bd.mountains('Sierra de Herrera',[(-34,1.4),(-24,1.65),(-17,1.45),(-10,1.95),(-4,1.8),(1,2.05),(4.5,2.25),(7.6,2.6),
                 (10,2.35),(13,2.5),(16.5,2.15),(21,1.9),(34,1.6)],d=186.,foot=.4485,haze=.55,sky=.14,rugged=.42,
                 rock=('8f8896','6f6d80'),cover=('727f78','82866f'),seed=8,detail=.66)
    for i,u in enumerate((-20.3,-19.1,-17.9,-16.7,-15.5,-8.2,-6.7,-5.3,5.05,6.8,7.75,8.7,9.65,10.6,11.55,12.5,13.45,
                          14.3,19.7,20.9,22.1)):
        bd.put(bd.turbine(2.5,angle=.3+.71*i),f'Parque eólico • {i}',*mesa.crest(u),.12*(i%3-1),haze=.1,paint=True)
    bd.put(bd.tower(2.3,.6,wall='sandstone',trim='stone',head='merlons',clock=False),'Sacrario Militare',
           *pinares.crest(-11.3),.4,haze=.2,flood=.3,paint=True)
    bd.put(bd.column(2.5,tone='sandstone',figure='f8efdf'),'Batallador',*pinares.crest(9.85),haze=.15,flood=.4,paint=True)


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
    group('17  •  Paseo Echegaray')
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


class Crown:
    """The foliage of one plant. Only what shows from the camera is built."""
    grid = np.array([(u,v) for u in (.12,.37,.63,.88) for v in (.12,.37,.63,.88)])

    def __init__(self):
        self.b,self.cores,self.boughs,self.leaves = city_parts(),[],[],[]

    def bough(self,p,r,tall,rows,tint):
        self.cores.append((p,r,tall))
        self.boughs.append((rows,tint))

    def leaf(self,points,tint):
        self.leaves.append((points,tint))

    def shown(self,ray):
        """Draw the plant into a depth buffer along the ray. Returns the visible share of each leaf."""
        away = ray/np.linalg.norm(ray)
        side = np.cross((0.,0.,1.),away)
        side /= np.linalg.norm(side)
        axes = np.stack((side,np.cross(away,side)),1)
        quads = np.array([[tuple(q) for q in points] for points,_ in self.leaves])
        u,v = self.grid[:,:1],self.grid[:,1:]
        share = np.concatenate(((1-u)*(1-v),u*(1-v),u*v,(1-u)*v),1)
        p = np.einsum('kc,ncj->nkj',share,quads)
        near = p@away
        q,s = (p[:,:,None]-self.centre)/self.radii,away/self.radii
        a,b,c = (s*s).sum(-1),(q*s).sum(-1),(q*q).sum(-1)-1
        free = ~((c<0) | ((b<0) & (b*b>a*c))).any(-1)
        size = .0585*np.median([r for _,r,_ in self.cores])
        cell = np.floor(p@axes/size).astype(int)
        cell -= cell.min((0,1))
        cell = cell[...,0]*(cell[...,1].max()+1)+cell[...,1]
        front = np.full(cell.max()+1,-1e9)
        np.maximum.at(front,cell[free],near[free])
        return (free & (near>front[cell]-.6*size)).mean(1)

    def finish(self,u,v,z):
        self.centre = np.array([tuple(p) for p,_,_ in self.cores])
        self.radii = np.array([(.64*r,.64*r,.62*r*tall) for _,r,tall in self.cores])
        for k,(rows,tint) in enumerate(self.boughs):
            # Leave out the faces buried in a neighbouring bough.
            vs = np.array([[tuple(p) for p in row] for row in rows])
            others = np.arange(len(self.cores))!=k
            inside = ((((vs[:,:,None]-self.centre[others])/self.radii[others])**2).sum(-1)<.92).any(-1)
            n = len(rows[0])
            faces = [(j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i) for j in range(len(rows)-1) for i in range(n)
                     if not inside[j:j+2,[i,(i+1)%n]].all()]
            if not inside[-1].all():
                faces.append(tuple(range(len(rows)*n-n,len(rows)*n)))
            if faces:
                self.b.add([tuple(p) for row in rows for p in row],faces,tint)
        # The camera travels a little to either side.
        x,d = bank(u,v)
        across,away = rotate(0,0,-bank_angle,-x,eye_d-d)
        left,centre,right = (self.shown(np.array((*rotate(0,0,yaw,across,away),eye_z-z))) for yaw in (-.1,0,.1))
        ahead,beside = (.3,.55) if len(self.cores)>6 else (.35,.6)
        for (points,tint),keep in zip(self.leaves,(centre>ahead) | (np.maximum(left,right)>beside)):
            if keep:
                panel(self.b,points,tint)
        return self.b


def cluster(crown,p,r,tall,colors,random,detail):
    """Small lobed crowns, translucent sprays along their sunlit edges."""
    rows = []
    for j,(z,radius) in enumerate(((-.717,.32),(-.287,.833),(.367,.836),(.721,.312))):
        row = []
        for i in range(7):
            a = (i+.294*j)*2*pi/7
            w = radius*r*random.uniform(.731,.912)
            row.append(p+Vector((w*cos(a),w*sin(a),tall*r*(z+.087*sin(a*3)))))
        rows.append(row)
    crown.bough(p,r,tall,rows,random.choice(colors[:3]))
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
        crown.leaf([base,mid-side,tip,mid+side],tint)
        if i%4==0:
            crown.leaf([base+.21*side,mid-.219*side,tip+side*.913,mid+side*1.427],colors[2])


def foliage_part(crown,u,v,z,wind):
    x,d = bank(u,v)
    b = crown.finish(u,v,z)
    if d>4.27:
        ob = woodland[min(3,int((d-4.)//7))].finish(b,x,d,z,bank_angle)
    else:
        ob = place(b,'Linden canopy • ribera',u,v,z)
    faces = ob.data.polygons
    faces.foreach_set('use_smooth',[True]*len(faces))
    ob['breeze'] = wind
    # The whole plant belongs to one row of the bake.
    ob['crown_faces'] = [0.,float(len(faces)),0.,0.,0.]


def plane(u,v,z,h,tone,*,detail=1,poplar=False,pit=False):
    r = Random(round(517*u+833*v+131*h))
    colors = ['Ebro '+t for t in planes[tone]]
    wood,leaves = city_parts(),Crown()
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
    # The lower edge of the frame meets the lawn at -87.
    if bank(u,v)[1]< -96.:
        return
    r = Random(seed)
    b = Crown()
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
                b.leaf([bud,bud+petal-side,bud+petal*1.39,bud+petal+side],r.choice(colors))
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
    # One real light serves a few neighbours. Every glass keeps its own glow.
    if power:
        lamp('Lamp glow',xyz(*bank(u+.037,v-.106),z+.871*h),power,h*.139,'ffbe63')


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
    along,over = [],[]
    balustrade(-37.46,-3.767)
    balustrade(-1.201,40.05)
    # A gap in the northern railings lets the gangway through.
    balustrade(landing+1.814,13.42,north=True)
    balustrade(14.38,49.178,north=True)
    for i in range(94):
        u = -34.798+i*.746+r.uniform(-.19,.184)
        v = r.uniform(1.626,2.693)
        along.append((*bank(u,v),.011,r.choice((1,1,2,3,3))))
        if i%5==0 and abs(u-bridge_u)>1.483:
            standard(u,.324,.012,.692,4.4 if i%15==0 else 0)
        if i%12==6 and abs(u-bridge_u)>1.683:
            wash('Quay',(u,-2.35,-.7),(u,.284,-.3),24.,1.9)
    for u in (-19.31,-15.24,-11.17,10.62,14.87,19.12,23.2):
        wash('Shops',(u,2.426,.237),(u,5.247,1.84),18.7,1.3)
    for i in range(34):
        t = .589+.781*i+r.uniform(-.212,.26)
        s = r.uniform(-.426,.482)
        over.append((*bank(*crossing(t,s)),deck(t)+.008,r.choice((1,1,2,2,3))))
    for i,t in enumerate(spans[1:-1]):
        for s in (-1,1):
            if i==2 and s<0:
                continue
            standard(*crossing(t,s*.956),deck(t),.661,3.6 if (i+(s>0))%2==0 else 0)
    clothes = ('345563','ca3d35','fff7d3','af3028','d6a755','457ab6',
               'eee7b6','e09167','233c42','6a6f4f','8a5175')
    strollers('Puente de Piedra • walkers',2871,over,clothes,.269)
    strollers('Muelle • walkers',861,along,clothes,.253)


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


# --- Life on the bank of the Arrabal and on the river ---
# People are drawn larger the nearer they stand, from a quarter of a metre on the far quay to
# .42 m in the park. Everything below is laid out on the axes of the bank, s metres inland.

idle = Random(50015)
tall,small = .42,.28
# Benches, tables and toys are measured for people of .36 m and grow with them.
roomy = tall/.36
coats = ('f7f0e0','c8402f','2f6a9c','e6ae3c','4a8a72','de8f9b','66789a','ecdfc2','b5527a','37476a','8cb2c4','de7440','fdf8ec')
trousers = ('2c3a4c','4a3f3c','53615f','62483a','7788a0','cdb890','d9cdb4')
skins = ('ebae86','dda077','c98b61','ebae86','8f5c43')
hairs = ('3a2a22','2b2420','5a3b28','2b2420','a27a4c','a8a19b','3a2a22')
bulb = 'Farolillo'

surface(bulb,'ffd98a',.31,glow=5.6)
surface('Boat white','f6f1e6',.42,.08)
surface('Ebro blue','2a6a96',.45,.1)
surface('Deck plank','cda271',.68,texture=('9b7350',(9,1.4,3),.004))
surface('Dark tar','2b3036',.7)
surface('Galvanised','aab1b2',.45,.5)
surface('Rubber','25272c',.7)
surface('Canvas','fbf3df',.62,texture=('e6d6b4',(7,7,3),.003),glow=.09)
surface('Terracotta cloth','c8643f',.63,texture=('a14a2c',(7,7,3),.003))
surface('Kiosk green','2f6a55',.42,.2)
surface('Rose brick','c57a55',.76,texture=('8e4b34',(9,9,14),.009))
surface('Fountain water','6fa9b4',.12,.1,('3f7f92',(4,4,3),.004))
surface('Falling water','d9eef0',.3)
surface('Bleached wood','a59a87',.8,texture=('716859',(9,2,3),.006))
for name,tone in (('Wash white','eef6f4'),('Wash pale','b5d3da'),('Wash thin','7ba7b8')):
    surface(name,tone,.5)


def evening_glass(name,glass,glint,**levels):
    """Panes that keep their own colour by day and warm up from dusk."""
    shader = surface(name,glint,.24,.2,glow=1.).node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = color(glass)
    for frame,phase in moments:
        key(shader.inputs['Emission Strength'],'default_value',levels[phase],frame)


evening_glass('Boat pane','3a6a80','ffad55',day=.01,evening=.12,dusk=1.1,night=1.05,dawn=.12)
evening_glass('Kiosk pane','74877f','ffb65c',day=.05,evening=.55,dusk=1.5,night=1.5,dawn=.4)
# Flat colours need few texels. The houses behind keep their share of the texture.
for name,share in (('Boat white',.6),('Ebro blue',.5),('Deck plank',.6),('Dark tar',.4),('Galvanised',.4),('Rubber',.3),
                   ('Canvas',.6),('Kiosk green',.5),('Boat pane',.6),('Falling water',.4),('Wash white',.3),('Wash pale',.3),('Wash thin',.3)):
    material(name)['bake_density'] = share


class Spot(city_parts):
    """Local axes inside a shared batch: u ahead, v to the left, w up, at scale k."""
    def __init__(self,into,u=0.,v=0.,w=0.,turn=0.,k=1.):
        super().__init__()
        self.into,self.origin,self.k = into,(u,v,w),k
        self.c,self.s = cos(turn)*k,sin(turn)*k
        self.scale = k*(into.scale if isinstance(into,Spot) else 1.)

    def where(self,u,v,w=0.):
        x,y,z = self.origin
        p = x+self.c*u-self.s*v,y+self.s*u+self.c*v,z+self.k*w
        return self.into.where(*p) if isinstance(self.into,Spot) else p

    def add(self,vs,fs,m):
        x,y,z = self.origin
        self.into.add([(x+self.c*u-self.s*v,y+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def strip(self,rows,m,closed=False):
        n = len(rows[0])
        self.add([p for row in rows for p in row],
                 [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
                  for j in range(len(rows)-1) for i in range(n if closed else n-1)],m)

    def pipe(self,path,r,m,n=4):
        thread(self,path,r,m,n)


def thread(q,path,r,m,n=3):
    for a,b in zip(path,path[1:]):
        q.tube(a,b,r,m,n=n)


def rounds(q,rows,m,n=5):
    """An upright round body through rings of (u, v, w, radius along u, radius along v), from below."""
    disc = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    rings(q,[[(u+a*c,v+b*s,w) for c,s in disc] for u,v,w,a,b in rows],m)


def spindle(q,rows,m,n=6):
    """A round body that lies along u, through rings of (u, v, w, half width, half height), from the tail."""
    disc = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    rings(q,[[(u,v+a*c,w+b*s) for c,s in disc] for u,v,w,a,b in rows],m)


def own_scale(q,h,r):
    return h*r.uniform(.93,1.07)/(q.scale if isinstance(q,Spot) else 1.)


def folk(q,u,v,w,turn,pose='stand',h=tall,coat=None,legs=None,hat=None,hands=None,r=idle):
    """Somebody who stands at height w, or sits on an edge or on the ground at that height, looking along turn."""
    f = Spot(q,u,v,w,turn,own_scale(q,h,r))
    coat,legs,skin = coat or r.choice(coats),legs or r.choice(trousers),r.choice(skins)
    z = 0. if pose in ('stand','run') else -.42
    lean = .07 if pose=='run' else 0.
    step = r.uniform(-.1,.1)
    for s in (-1,1):
        if pose=='stand':
            f.tube((s*step,s*.055,0),(0,s*.05,.48),.042,legs,.06,4)
        elif pose=='run':
            # One leg reaches ahead, the other pushes off with the heel up.
            knee = (.17,s*.055,.3) if s>0 else (-.02,s*.055,.25)
            f.tube(knee,(0,s*.05,.48),.045,legs,.06,4)
            f.tube((.2,s*.055,.03) if s>0 else (-.24,s*.055,.17),knee,.03,skin,.042,4)
        elif pose=='ride':
            f.tube((0,s*.055,.03),(.2,s*.06,-.12+.1*s),.052,legs,.04,4)
            f.tube((.2,s*.06,-.12+.1*s),(.06,s*.06,-.42+.1*s),.04,legs,.03,4)
        else:
            f.tube((0,s*.055,.045),(.25,s*.07,.05),.056,legs,.046,4)
            f.tube((.25,s*.07,.07),(.47,s*.09,.035) if pose=='ground' else (.28,s*.065,-.2),.043,legs,.03,4)
    rounds(f,[(0,0,z+.44,.08,.104),(.4*lean,0,z+.6,.068,.09),(lean,0,z+.77,.074,.126),(lean,0,z+.835,.034,.05)],coat,4)
    for i,s in enumerate((-1,1)):
        if pose=='run':
            f.pipe([(lean,s*.122,z+.79),(lean-.1*s,s*.15,z+.6),(lean+.1-.09*s,s*.12,z+.66)],.03,skin,3)
            continue
        x,y,g = hands[i] if hands else (r.uniform(.03,.2),s*.145,.5)
        f.tube((0,s*.122,z+.79),(x,y,z+g),.035,coat if r.random()<.45 else skin,.025,3)
    rounds(f,[(lean+.012,0,z+.81,.034,.036),(lean+.02,0,z+.9,.06,.056),(lean+.014,0,z+.96,.046,.043)],skin,4)
    rounds(f,[(lean-.014,0,z+.88,.06,.06),(lean-.004,0,z+.955,.066,.063),(lean,0,z+1.005,.03,.03)],hat or r.choice(hairs),4)
    return f


def guest(q,u,v,w,turn,h=tall,r=idle,arms=False):
    """The part of a seated person that shows above a table, a bench or a gunwale."""
    f = Spot(q,u,v,w,turn,own_scale(q,h,r))
    coat = r.choice(coats)
    rounds(f,[(0,0,0,.09,.105),(0,0,.32,.074,.128),(0,0,.41,.035,.05)],coat,4)
    if arms:
        for s in (-1,1):
            f.tube((0,s*.122,.36),(r.uniform(-.05,.2),s*r.uniform(.12,.2),.07),.035,coat,.026,3)
    rounds(f,[(.015,0,.4,.047,.045),(.018,0,.52,.052,.048)],r.choice(skins),4)
    rounds(f,[(-.012,0,.47,.06,.06),(0,0,.59,.034,.034)],r.choice(hairs),4)


def lie(q,u,v,w,turn,r=idle):
    """Somebody stretched out in the grass, head at +u."""
    f = Spot(q,u,v,w,turn,own_scale(q,tall,r))
    skin,coat = r.choice(skins),r.choice(coats)
    for s in (-1,1):
        f.tube((-.5,s*.07,.03),(-.04,s*.05,.055),.035,r.choice(trousers),.055,4)
        f.tube((.3,s*.12,.05),(.5,s*.17,.04),.03,skin,.024,3)
    spindle(f,[(-.1,0,.06,.09,.055),(.3,0,.065,.12,.06),(.4,0,.06,.05,.04)],coat,5)
    spindle(f,[(.41,0,.06,.045,.045),(.48,0,.07,.055,.058),(.55,0,.065,.03,.035)],r.choice(hairs),5)


def dog(q,u,v,w,turn,tone,k=.24):
    f = Spot(q,u,v,w,turn,k)
    spindle(f,[(-.36,0,.42,.05,.05),(-.3,0,.42,.11,.11),(.12,0,.42,.12,.14),(.3,0,.5,.07,.09),(.42,0,.68,.08,.09),(.66,0,.66,.035,.035)],tone,5)
    for a in (-.26,.2):
        for s in (-1,1):
            f.tube((a,s*.07,.38),(a+.02,s*.07,0),.034,tone,.026,3)
    f.tube((-.34,0,.46),(-.54,0,.7),.028,tone,.012,3)


def bicycle(q,u,v,w,turn,tone,lean=.1,rider=None,k=.24):
    """A bicycle on its stand, or with somebody in the saddle."""
    f = Spot(q,u,v,w,turn,k)
    if rider:
        lean = 0.
    p = lambda x,z,y=0.: (x,y+lean*z,z)
    for c in (-.53,.53):
        f.strip([[p(c+a*cos(i*pi/4),.345+a*sin(i*pi/4),y) for i in range(8)]
                 for a,y in ((.28,-.025),(.35,-.025),(.35,.025),(.28,.025))],'Rubber',True)
    for a,b,r in (((-.53,.345),(-.06,.3),.024),((-.06,.3),(-.2,.88),.028),((-.06,.3),(.36,.78),.03),
                  ((-.12,.55),(.34,.86),.026),((-.53,.345),(-.15,.7),.022),((.53,.345),(.32,1.05),.028)):
        f.tube(p(*a),p(*b),r,tone,n=3)
    f.tube(p(.27,1.08,-.27),p(.27,1.08,.27),.024,'Rubber',n=3)
    f.block(*p(-.22,.93),.28,.17,.08,'Rubber')
    if rider:
        folk(f,-.2,0,.97,0,'ride',tall,rider,hands=((.27,-.13,.49),(.27,.13,.49)))
    else:
        f.block(*p(.55,.92),.3,.34,.24,'timber')


def parasol(q,u,v,w,r,h,tones):
    q.vertical(u,v,w,w+h,.012,'timber',n=4)
    for i in range(8):
        a,c = i*pi/4+.2,(i+1)*pi/4+.2
        e,f = ((u+r*cos(t),v+r*sin(t)) for t in (a,c))
        m = tones[i%2]
        q.face([(*e,w+.8*h),(*f,w+.8*h),(u,v,w+1.03*h)],m)
        q.face([(*e,w+.73*h),(*f,w+.73*h),(*f,w+.8*h),(*e,w+.8*h)],m)


def festoon(q,a,b,sag,n):
    """Bulbs on a wire between two poles."""
    a,b = Vector(a),Vector(b)
    at = lambda t: a.lerp(b,t)-up*4*sag*t*(1-t)
    thread(q,[at(i/6) for i in range(7)],.006,'Rubber')
    for i in range(n):
        p = at((i+.5)/n)-up*.026
        q.add([p+up*.026,p-up*.026,*(p+Vector((.023*cos(t*pi/2),.023*sin(t*pi/2),0)) for t in range(4))],
              [(0,2+t,2+(t+1)%4) for t in range(4)]+[(1,2+(t+1)%4,2+t) for t in range(4)],bulb)


def low_light(q,x,y,z):
    """A knee-high post with a glowing head beside a walk."""
    q.block(x,y,z+.055,.028,.028,.13,'Dark tar')
    q.block(x,y,z+.137,.036,.036,.034,bulb)


def seat(q,u,v,w,turn,long=.62):
    """A bench whose sitters look along turn. Its seat is .1 high in the units of the frame."""
    f = Spot(q,u,v,w,turn-pi/2)
    for i in range(3):
        f.block(0,-.05+.05*i,.09,long,.042,.018,'Oiled wood')
    for i in range(2):
        f.block(0,-.095-.012*i,.14+.05*i,long,.016,.038,'Oiled wood')
    for s in (-1,1):
        f.block(s*long*.38,-.02,.04,.022,.14,.086,'iron')


def bloom(q,u,v,w,r,m):
    """One round flower head or a clipped tuft."""
    q.add([(u,v,w+.8*r),(u,v,w-.8*r),*((u+r*cos(i*pi/2+w*9),v+r*sin(i*pi/2+w*9),w) for i in range(4))],
          [(0,2+i,2+(i+1)%4) for i in range(4)]+[(1,2+(i+1)%4,2+i) for i in range(4)],m)


def outward(x,off):
    """The point off metres out from the edge of the bank, at right angles to it."""
    slope = (shoreline(x+.01)-shoreline(x-.01))/.02
    n = hypot(slope,1.)
    return x-slope/n*off,shoreline(x)+off/n


def heading(x):
    """Bearing of the bank at x, seen from the axis of the far quay."""
    return atan2(shoreline(x+.05)-shoreline(x-.05),.1)


walk_z = .016


def turf(x,s):
    """Height of the lawn's own faces, or of the paved walk along the river."""
    if s<3.62:
        return walk_z
    return meadow_faces.ray_cast(xyz(*bank(x,shoreline(x)-s),9.),Vector((0,0,-1)))[0].z


def grass(q,x,s,turn=0.,k=1.,lift=0.):
    """A frame on the ground of the park, s metres inland."""
    return Spot(q,x,shoreline(x)-s,turf(x,s)+lift,turn,k)


def on_walk(q,x,s,turn=0.,k=1.):
    """A frame on the walk, turned so that u runs along the river."""
    return Spot(q,*outward(x,-s),walk_z,heading(x)+turn,k)


def sun_leaves(label,tones,power):
    """Foliage with a little light of its own, so that no crown turns into a dark lump."""
    result = [foliage(label+' '+tone,tone) for tone in tones]
    for m,tone in zip(result,tones):
        shader = m.node_tree.nodes['Principled BSDF']
        shader.inputs['Emission Color'].default_value = color(tone)
        for frame,phase in moments:
            gain = dict(day=.24,evening=.44,dawn=.31,night=.02,dusk=.09)[phase]
            key(shader.inputs['Emission Strength'],'default_value',power*gain,frame)
    return result


surface('White bark','d9d3c2',.72,texture=('8a8272',(5,5,20),.003))
surface('Pine bark','a5684a',.8,texture=('6b3f2d',(7,7,4),.007))
# Middle of the crown, half its width and half its height as shares of the tree, boughs,
# leaves on each and their size, bark, then the tones from the shade up to the light.
species = {
    'plane':  (.63,.36,.33,62,46,.030,'Platanus',('49682a','63832f','7f9a3a','9caf47','b9c25c')),
    'white':  (.60,.21,.38,44,42,.026,'White bark',('526c42','6f8b58','8ea672','abbe8c','c6d1a8')),
    'poplar': (.55,.11,.455,50,42,.022,'Platanus',('3f6029','56772f','6e8d38','87a045','a2b355')),
    'pine':   (.83,.37,.15,58,56,.023,'Pine bark',('3b5c33','4f743b','668b46','7f9f50','97b05c')),
    'elm':    (.62,.28,.36,52,44,.029,'Platanus',('40602a','557830','6c8f38','87a343','a4b552')),
    'gold':   (.62,.27,.35,46,44,.030,'Platanus',('8f6120','b07f28','cb9a33','dfb244','edc863')),
    'judas':  (.62,.33,.32,44,42,.028,'Platanus',('8a3f6c','ac5088','cb6da0','df8fb8','efb1cd')),
    'olive':  (.6,.35,.33,38,42,.024,'Pine bark',('566a4c','6f8761','899c78','a3b38e','bcc7a8')),
}


def tree(leaf,wood,x,s,h,kind,r,z=None):
    """One tree of many small leaves on boughs in a loose shell. Little grows inside, where no light reaches."""
    mid,wide,tall_,boughs,per,size,bark,_ = species[kind]
    # A tall tree has more boughs. Its leaves stay as small as those of its neighbours.
    boughs,size = round(boughs*(h/3.2)**1.2),size*(3.2/h)**.55
    v,z = shoreline(x)-s,turf(x,s) if z is None else z
    place_ = bank(x,v)
    span_ = TreeSpan(*place_,z,leaf)
    root,foot = xyz(*place_,z),Vector((x,v,z))
    fork = foot+Vector((r.uniform(-.025,.025),r.uniform(-.025,.025),mid-.7*tall_))*h
    wood.tube(foot-up*.04,foot.lerp(fork,.12),.027*h,bark,.02*h,8)
    wood.tube(foot.lerp(fork,.12),fork,.02*h,bark,.015*h,7)
    for i in range(7):
        a = 2.399*i+r.uniform(-.2,.2)
        end = foot+Vector((.66*wide*cos(a),.66*wide*sin(a),mid+tall_*(.13*i-.38)))*h
        knee = fork.lerp(end,.5)+up*.02*h
        wood.tube(fork,knee,.01*h,bark,.007*h,3)
        wood.tube(knee,end,.007*h,bark,.002*h,3)
    turn = r.uniform(0,6.)
    for i in range(boughs):
        t = 1-2*(i+.5)/boughs
        a = 2.399*i+turn
        ring = sqrt(1-t*t)*(1-.22*max(0.,t))
        f = r.uniform(.7,1.)
        c = root+Vector((wide*f*ring*cos(a),wide*f*ring*sin(a),mid+f*tall_*t))*h
        shades = (2,3,3,4,4) if t>.45 else (1,2,3,3,4) if t>-.1 else (0,1,1,2) if t>-.6 else (0,0,1)
        for j in range(per):
            angle = r.uniform(0,2*pi)
            way = Vector((cos(angle),sin(angle),r.uniform(-.8,1.05)))
            stem = c+way*h*r.uniform(.006,.05+.1*wide)
            tip = stem+way*h*size*r.uniform(.75,1.1)-up*h*.006
            leaf.leaf(stem,tip,r.uniform(.4,.55)*size*h,angle+pi/2,r.choice(shades),h*.008)
    span_.finish()


def willow(leaf,wood,x,s,h,r):
    """A weeping willow: a low crown from which curtains of narrow leaves hang almost to the ground."""
    v,z = shoreline(x)-s,turf(x,s)
    span_ = TreeSpan(*bank(x,v),z,leaf)
    root,foot = xyz(*bank(x,v),z),Vector((x,v,z))
    fork = foot+Vector((.03,.02,.42))*h
    wood.tube(foot-up*.05,fork,.036*h,'Platanus',.022*h,8)
    for i in range(7):
        a = 2.399*i
        end = foot+Vector((.2*cos(a),.2*sin(a),.74+.03*(i%3)))*h
        wood.tube(fork,end,.014*h,'Platanus',.004*h,4)
    for i in range(118):
        t = (i+.5)/118
        a,ring = 2.399*i,.4*sqrt(t)*r.uniform(.86,1.1)
        top = .95-.62*ring*ring/.16*.32
        low = max(.05,.62*(1-t)**.5+r.uniform(-.06,.1)) if t<.55 else r.uniform(.05,.24)
        n = max(3,round((top-low)*17))
        for j in range(n):
            e = j/n
            out = ring*(1+.16*sin(pi*min(1.,1.3*e)))
            p = root+Vector((out*cos(a),out*sin(a),top+(low-top)*e))*h
            for k in range(2):
                b = a+r.uniform(-1.4,1.4)+pi*k
                tip = p+Vector((.022*cos(b),.022*sin(b),-.062))*h
                leaf.leaf(p,tip,.0095*h,b+pi/2,min(4,max(0,int(4.6*(1-e)*(.45+t*.6)+r.uniform(0,1.3)))),.002*h)
    span_.finish()


# Where the trees of the Arrabal stand: along the bank, inland from its edge, their height.
grove = (
    # At the head of the bridge, around the willow.
    ('poplar',-9.3,10.4,4.4),('poplar',-10.6,11.8,3.8),('white',3.6,12.4,3.6),('white',5.3,13.9,3.),('elm',2.3,18.6,3.),
    # The lower left corner.
    ('pine',17.2,33.4,4.6),('pine',19.6,36.2,3.9),('olive',21.4,33.4,2.),
    ('plane',26.2,41.4,4.8),('elm',22.4,43.4,4.),('gold',28.4,42.0,3.),('white',19.6,40.6,4.),
    ('elm',10.2,25.4,3.2),('judas',8.6,23.2,2.5),('olive',12.6,27.2,2.),
    # Between the cross walk and the kiosk.
    ('elm',21.2,19.6,3.),('judas',23.0,21.2,2.4),('white',19.6,21.4,3.4),
    # Crowns that rise from below the picture, on both sides of the main walk.
    ('plane',30.8,38.6,4.4),('elm',28.8,37.0,3.4),('judas',33.0,39.6,2.4),
    ('elm',37.6,44.6,4.4),('gold',39.2,44.4,3.),
    ('plane',45.9,41.3,4.),('white',47.8,40.1,3.2),
    # Right of the main walk.
    ('plane',39.4,16.9,3.9),('elm',41.3,18.4,3.1),('judas',37.0,18.2,2.4),
    ('olive',32.7,13.5,1.9),('olive',34.0,14.7,1.7),
    ('poplar',51.5,20.2,4.6),('poplar',52.8,21.0,4.1),('elm',50.1,21.4,2.9),
    ('plane',51.0,25.0,4.1),('gold',49.0,26.4,2.9),
    ('pine',50.4,33.4,4.6),('elm',52.8,35.6,3.8),('plane',55.2,37.8,4.9),('pine',52.0,31.4,3.6),
    # Beyond the right edge. The last tab looks this far.
    ('judas',55.4,14.0,2.4),('elm',56.9,13.2,3.2),('white',57.0,21.2,3.6),('plane',58.8,22.4,4.1),
)
# Shrubs that tie the groups to the ground: place, height, and the tones of their flowers.
thicket = (
    (4.4,12.0,.62,0),(1.3,14.8,.68,None),(-8.4,11.2,.56,None),(24.6,42.2,.74,0),(21.2,41.8,.68,3),(18.2,34.8,.68,None),(20.4,34.6,.62,2),
    (9.6,24.0,.62,None),(11.4,26.4,.6,0),(21.8,21.0,.56,None),(20.4,20.4,.52,3),(29.8,38.4,.66,2),(40.4,17.5,.62,None),(38.1,17.6,.56,0),
    (42.0,19.2,.56,3),(51.0,20.9,.68,None),(51.0,22.4,.62,2),(50.2,26.0,.7,0),(51.8,26.4,.62,None),(51.6,34.6,.68,3),(54.0,36.8,.74,0),(49.2,34.4,.62,None),
    (5.9,10.4,.5,2),(8.9,10.3,.55,0),(39.0,44.6,.6,0),(46.9,41.2,.6,None),(56.0,12.7,.6,3),(57.7,20.7,.64,0),
)
petals = (('b32560','d9437f','f07fa6','fbb7c9'),('d9642a','ee9836','ffd043','ffe68f'),('8f3f5f','c2508a','e67fae','f6a3c4'),('e9e2c0','f6f0dc','fbf6e8','fffdf2'),
          ('a81f2c','c8313a','de5550','ee8a78'))


def shrub(leaf,x,s,h,flower,r):
    """An oleander: many upright shoots, the flowers at their tips."""
    z = turf(x,s)
    p = bank(x,shoreline(x)-s)
    span_ = TreeSpan(*p,z,leaf)
    root = xyz(*p,z)
    for i in range(64):
        t = (i+.5)/64
        a,ring = 2.399*i,.62*sqrt(t)
        c = root+Vector((ring*cos(a),ring*sin(a),.98-.62*t*t+r.uniform(-.08,.08)))*h
        for j in range(7):
            b = r.uniform(0,2*pi)
            stem = c+Vector((.07*cos(b),.07*sin(b),-.42*r.random()))*h
            tip = stem+Vector((.1*cos(b),.1*sin(b),.13))*h
            leaf.leaf(stem,tip,.036*h,b+pi/2,min(4,int(5*(1-.75*t)*r.uniform(.45,1.))),.012*h)
        if flower is not None and i%3!=1:
            for j in range(5):
                b = j*2*pi/5+i
                tip = c+Vector((.085*cos(b),.085*sin(b),.07))*h
                leaf.leaf(c+up*.03*h,tip,.042*h,b+pi/2,5+4*flower+r.randrange(4),.01*h)
    span_.finish()


def rose(leaf,root,h,flower,r,heads=9):
    """A low bush: dark leaves below, open flowers all over the top."""
    for i in range(13):
        a,t = 2.399*i+r.random(),r.random()
        stem = root+Vector((.22*cos(a)*t,.22*sin(a)*t,.25+.4*r.random()))*h
        tip = stem+Vector((.34*cos(a),.34*sin(a),r.uniform(-.1,.25)))*h
        leaf.leaf(stem,tip,.12*h,a+pi/2,r.choice((0,1,1,2,3)),.03*h)
    for i in range(heads):
        a,t = 2.399*i+r.random(),sqrt((i+.5)/heads)
        c = root+Vector((.5*t*cos(a),.5*t*sin(a),1.-.42*t*t+r.uniform(-.06,.06)))*h
        b,k = r.uniform(0,pi),r.uniform(.13,.18)
        way = Vector((cos(b),sin(b),r.uniform(-.25,.25)))*k*h
        leaf.leaf(c-way,c+way,.8*k*h,b+pi/2,5+4*flower+r.choice((0,1,1,2,2,3)),.035*h)


def rose_beds(leaf):
    """Roses along the main walk. Each bed has two colours that run into one another."""
    r = Random(1918)
    for k,(side,s0,s1) in enumerate(rose_borders):
        first,second = ((0,3),(3,2),(4,1),(2,0),(3,0),(2,3),(1,4),(3,2))[k]
        n = round((s1-s0)/.105)
        for i in range(0,n,9):
            m = min(9,n-i)
            s = s0+(s1-s0)*(i+m/2)/n
            x = main_walk(s)[0]+side*1.47
            span_ = TreeSpan(*bank(x,shoreline(x)-s),turf(x,s),leaf)
            for j in range(i,i+m):
                t = (j+.5)/n
                s = s0+(s1-s0)*t
                x = main_walk(s)[0]+side*(1.47+.17*(j%3-1)+r.uniform(-.05,.05))
                rose(leaf,xyz(*bank(x,shoreline(x)-s),turf(x,s)-.01),r.uniform(.26,.34),first if t+.5*sin(5.*t+k)*(1-t)+r.uniform(-.2,.2)<.55 else second,r)
            span_.finish()


def near_trees():
    """Loose groups of several kinds. Between them the park opens towards the river and the Pilar."""
    group('14  •  Macanaz')
    r = Random(5018)
    leaves = {kind: Batch(sun_leaves('Macanaz '+kind,row[-1],.5)) for kind,row in species.items()}
    leaves['willow'] = Batch(sun_leaves('Macanaz willow',('6d8434','869d3e','9fb34a','b8c55c','d0d577'),.5))
    wood = city_parts()
    for kind,x,s,h in grove:
        tree(leaves[kind],wood,x,s,h,kind,r)
    willow(leaves['willow'],wood,-.2,14.3,3.4,r)
    place(wood,'Ribera • trunks',0,0)
    shrubs = Batch(sun_leaves('Macanaz oleander',('3f5f2e','557537','6e8c43','8ba254','a7b569')+sum(petals,()),.5))
    for x,s,h,flower in thicket:
        shrub(shrubs,x,s,h,flower,r)
    leaves['oleander'] = shrubs
    for kind,batch in leaves.items():
        batch.flush('Linden canopy • Macanaz '+kind)['breeze'] = .31
    roses = Batch(sun_leaves('Macanaz roses',('3b5a2b','4f7033','66853d','80994a','98ab5a')+sum(petals,()),.5))
    rose_beds(roses)
    rose_garden(roses)
    roses.flush('Linden canopy • Macanaz roses')['breeze'] = .2


def fountain():
    """The round fountain where the two walks meet: a tiled rim, two bowls and a quiet film of water."""
    group('16  •  Fuente')
    b = city_parts()
    q = grass(b,fountain_u,fountain_s,.13,1.14)
    lathe(q,0,0,[(-.04,1.4),(.05,1.4),(.06,1.31),(.17,1.3),(.18,1.37),(.225,1.37),(.23,1.18),(.1,1.17)],'Dressed stone',28)
    # A band of blue and white tiles from the kilns of Muel round the outside.
    for i in range(56):
        a,c = i*pi/28,(i+1)*pi/28
        q.face([(1.318*cos(a),1.318*sin(a),.068),(1.318*cos(c),1.318*sin(c),.068),(1.318*cos(c),1.318*sin(c),.166),(1.318*cos(a),1.318*sin(a),.166)],
               tiles[0] if i%2 else tiles[3])
    q.face([(1.176*cos(i*pi/14),1.176*sin(i*pi/14),.165) for i in range(28)],'Fountain water')
    lathe(q,0,0,[(.1,.24),(.3,.17),(.46,.12),(.52,.2),(.6,.6),(.655,.63),(.66,.56),(.6,.5)],'Dressed stone',16)
    q.face([(.545*cos(i*pi/8),.545*sin(i*pi/8),.632) for i in range(16)],'Fountain water')
    lathe(q,0,0,[(.6,.12),(.82,.075),(.9,.13),(.965,.33),(1.005,.345),(1.01,.29),(.96,.2)],'Dressed stone',12)
    q.face([(.285*cos(i*pi/6),.285*sin(i*pi/6),.99) for i in range(12)],'Fountain water')
    lathe(q,0,0,[(.96,.07),(1.1,.045),(1.16,.085),(1.24,.075),(1.31,.012)],'Dressed stone',8)
    for n,r0,z0,z1,out in ((7,.35,1.,.64,.09),(14,.635,.655,.17,.13)):
        for i in range(n):
            a = 2*pi*(i+.5)/n
            w = .5*pi/n
            rows = [[((r0+out*t**.6)*cos(a+k*w*(1-.35*t)),(r0+out*t**.6)*sin(a+k*w*(1-.35*t)),z0+(z1-z0)*t**1.7) for t in (0,.3,.62,1.)] for k in (-.5,.5)]
            q.strip(rows,'Falling water')
    place(b,'Macanaz • fountain',0,0)
    for side in (-1,1):
        wash('Macanaz • pool lamps',q.where(.83*side,-.38,.23),q.where(0,0,.81),
             4.4,.38,'9de7ff')

    b = city_parts()
    r = Random(61)
    q = grass(b,fountain_u,fountain_s,.13,1.14)
    # Beds of roses and lavender in the four corners of the crossing, benches between them.
    for k,(a0,a1) in enumerate(((.42,1.18),(1.98,2.72),(3.6,4.3),(5.02,5.78))):
        tones = (('c8385b','ee8fa3','fbf0df'),('8b72bd','b9a0dc','8b72bd'),('f0b53c','fbf0df','e4713a'),('c8385b','f6d9cf','8b72bd'))[k]
        for ring in (3.0,3.32):
            for i in range(9):
                a = a0+(a1-a0)*(i+.5)/9
                f = Spot(q,ring*cos(a),ring*sin(a),turf_under(q,ring*cos(a),ring*sin(a)),a+pi/2)
                f.block(0,0,.04,.28,.055,.13,'4f7029')
        for i in range(46):
            a,w = r.uniform(a0+.03,a1-.03),r.uniform(3.07,3.26)
            x,y = w*cos(a),w*sin(a)
            bloom(q,x,y,turf_under(q,x,y)+r.uniform(.07,.14),.054,r.choice(tones+('5f7f31',)))
    for i,a in enumerate((.12,1.5,2.98,3.42,4.62,6.02)):
        x,y = 2.42*cos(a),2.42*sin(a)
        g = Spot(q,x,y,turf_under(q,x,y))
        seat(g,0,0,0,a+pi)
        for e in ((-.12,.1),(.05,),(-.17,.0,.16),(-.1,.09),(.12,-.08),(0.,))[i]:
            folk(g,-e*sin(a+pi),e*cos(a+pi),.1,a+pi+r.uniform(-.25,.25),'sit',r=r)
    # Children at the rim, a father with a small one, somebody with a camera.
    for a,w,turn,h in ((1.0,1.52,pi,small),(1.12,1.62,pi+.2,.26),(2.3,1.6,pi,tall),(4.25,1.55,pi,.27),(4.42,1.74,pi,tall),(5.4,2.0,pi-.3,tall),(.1,1.9,pi,tall)):
        folk(q,w*cos(a),w*sin(a),.012,a+turn,h=h,r=r)
    for a,w in ((3.7,1.27),(3.86,1.27)):
        folk(q,w*cos(a),w*sin(a),.225,a,'sit',h=.38,r=r)
    dog(q,2.0*cos(5.2),2.0*sin(5.2),.012,5.2+pi,'8a5a35')
    place(b,'Macanaz • around the fountain',0,0)
    lamp('Fountain light',xyz(*bank(*q.where(.25,-1.0)[:2]),.42+walk_z),4.2,.2,'ffd2a0')


def turf_under(q,x,y):
    """Height of the ground below a point of the frame, seen from its origin."""
    u,v,z = q.where(x,y)
    return (turf(u,shoreline(u)-v)-q.where(0,0)[2])/q.scale


def table(q,x,y,z,turn,r,shade=None,guests=3):
    """A small round table with its chairs."""
    f = Spot(q,x,y,z,turn)
    f.vertical(0,0,0,.135,.013,'iron',n=4)
    f.vertical(0,0,.135,.15,.13,'Dressed stone',n=8)
    for i in range(4):
        g = Spot(f,0,0,0,i*pi/2+r.uniform(-.2,.2))
        g.block(.215,0,.088,.11,.11,.013,'Oiled wood')
        g.block(.27,0,.145,.013,.11,.1,'Oiled wood')
        for s in (-1,1):
            g.block(.215,s*.045,.042,.1,.012,.08,'iron')
        if i<guests:
            guest(g,.215,0,.095,pi+r.uniform(-.3,.3),r=r)
        if i%2:
            g.vertical(.055,.03,.15,.19,.013,('e9b04a','f5efe0')[i//2],n=4)
    if shade:
        parasol(f,0,0,0,.46,.62,shade)


def kiosk():
    """An eight-sided kiosk of green iron and glass, its tables under parasols and strings of bulbs."""
    group('16  •  Quiosco')
    b = city_parts()
    q = grass(b,kiosk_u-.2,kiosk_s-.25,.2,1.2)
    lathe(q,0,0,[(-.1,.92),(.05,.92),(.055,.84)],'Quay edge',8,pi/8)
    at = lambda i,w: (w*cos(pi/8+i*pi/4),w*sin(pi/8+i*pi/4))
    for i in range(8):
        a,c = at(i,.6),at(i+1,.6)
        for w,z0,z1,m in ((1.,.05,.3,'Kiosk green'),(.985,.3,.62,'Kiosk pane'),(1.,.62,.7,'Kiosk green')):
            q.face([(a[0]*w,a[1]*w,z0),(c[0]*w,c[1]*w,z0),(c[0]*w,c[1]*w,z1),(a[0]*w,a[1]*w,z1)],m)
        q.vertical(*at(i,.605),.05,.71,.02,'Kiosk green',n=5)
        mid = Vector(((a[0]+c[0])/2,(a[1]+c[1])/2,0))
        # Counter and awning on every side, cream beside green.
        o,e = at(i,.72),at(i+1,.72)
        q.face([(a[0],a[1],.3),(c[0],c[1],.3),(e[0],e[1],.3),(o[0],o[1],.3)][::-1],'Dressed stone')
        q.face([(o[0],o[1],.275),(e[0],e[1],.275),(e[0],e[1],.3),(o[0],o[1],.3)],'Dressed stone')
        for k in range(3):
            m = 'Canvas' if (i*3+k)%2 else 'Kiosk green'
            f0,f1 = k/3,(k+1)/3
            p0,p1 = (Vector((*a,0)).lerp(Vector((*c,0)),f) for f in (f0,f1))
            o0,o1 = p0*(1.02/.6),p1*(1.02/.6)
            q.face([(o0.x,o0.y,.53),(o1.x,o1.y,.53),(p1.x,p1.y,.67),(p0.x,p0.y,.67)],m)
            q.face([(o0.x,o0.y,.49),(o1.x,o1.y,.49),(o1.x,o1.y,.53),(o0.x,o0.y,.53)],m)
        q.block(1.16*mid.x,1.16*mid.y,.655,.035,.035,.035,bulb)
    lathe(q,0,0,[(.7,.66),(.74,.72),(.765,.66),(.86,.56),(.97,.34),(1.02,.16),(1.05,.1),(1.13,.09),(1.15,.13),(1.21,.04),(1.32,.012)],copper,8,pi/8)
    # The man inside, crates and a chest of ice cream outside, a board with the day's prices.
    folk(q,.1,.05,.05,-1.9,coat='f7f0e0')
    for x,y,z,m in ((.95,.55,.05,'c8402f'),(.95,.55,.14,'e6ae3c'),(1.12,.68,.05,'2f6a9c')):
        q.block(x,y,z,.19,.16,.088,m)
    q.block(-1.0,.42,.1,.24,.38,.2,'Boat white')
    q.block(-1.0,.42,.207,.22,.36,.014,'8cb2c4')
    q.block(-.55,-1.0,.14,.2,.03,.28,'35443a')
    for x,y,a in ((.12,-1.02,pi/2),(-.08,-1.2,pi/2+.2),(.3,-1.1,pi/2-.3),(1.05,-.2,pi)):
        folk(q,x,y,.0,a)
    place(b,'Macanaz • kiosk',0,0)

    b = city_parts()
    r = Random(905)
    q = grass(b,kiosk_u,kiosk_s,0.,roomy)
    for i,(a,w) in enumerate(((-2.75,2.15),(-2.1,2.35),(-1.45,2.3),(-.85,2.2),(-.25,2.25),(.4,2.1),(2.6,2.2),(-1.75,1.55),(1.0,2.3),(1.75,2.2))):
        x,y = w*cos(a),w*sin(a)
        table(q,x,y,turf_under(q,x,y),r.uniform(0,1.5),r,(('Terracotta cloth','Canvas'),('Canvas','Canvas'),('Terracotta cloth','Canvas'))[i%3] if i not in (4,7) else None,(3,2,4,3,3,2,3,2,3,2)[i])
    for x,y,a in ((-1.3,-.75,.4),(1.35,-1.2,2.4),(1.6,.9,-2.6)):
        folk(q,x,y,turf_under(q,x,y),a,coat='f7f0e0' if x<0 else None,r=r)
    # Bulbs from pole to pole, and back to the finial of the kiosk.
    tops = []
    for a in (-2.95,-2.2,-1.45,-.65,.12,.85,2.45):
        x,y = 2.74*cos(a),2.74*sin(a)
        z = turf_under(q,x,y)
        q.vertical(x,y,z-.05,z+.92,.016,'timber',.012,5)
        tops.append((x,y,z+.9))
    for a,c in zip(tops,tops[1:-1]):
        festoon(q,a,c,.09,9)
    festoon(q,tops[-1],tops[0],.09,8)
    for i in (0,1,2,3,4,6):
        festoon(q,(-.17,-.214,1.16),tops[i],.07,10)
    place(b,'Macanaz • tables at the kiosk',0,0)
    for x,y in ((-.6,-1.5),(1.5,-.6)):
        lamp('Kiosk light',xyz(*bank(*q.where(x,y)[:2]),q.origin[2]+.84),4.2,.26,'ffbe72')


bracts = ('4f7337','6c9044','a3286a','c4337f','dc5a9f','ef8fbe')


def pergola():
    """Brick piers and beams under a cloud of bougainvillea, with benches in its shade."""
    group('16  •  Pérgola')
    b = city_parts()
    r = Random(188)
    q = grass(b,pergola_u,pergola_s,-.12)
    half,wide,h = 3.,.86,1.04
    base = lambda x,y: turf_under(q,x,y)
    for i in range(6):
        x = -half+2*half*i/5
        for y in (-wide,wide):
            z = base(x,y)
            q.block(x,y,z+.03,.28,.28,.16,'Quay edge')
            q.block(x,y,.49,.18,.18,.9-z,'Rose brick')
            q.block(x,y,.96,.24,.24,.06,'Quay edge')
        q.block(x,0,h+.055,.06,2*wide+.5,.07,'Oiled wood')
    for y in (-wide,wide):
        q.block(0,y,h-.01,2*half+.5,.075,.075,'Oiled wood')
    for i in range(19):
        q.block(-half+2*half*(i+.5)/19,0,h+.108,.035,2*wide+.62,.03,'Oiled wood')
    for i,(x,y) in enumerate(((-1.8,.46),(-.6,.46),(.6,.46),(1.8,.46),(-1.2,-.5),(1.2,-.5))):
        g = Spot(q,x,y,base(x,y),0.,roomy)
        a = -pi/2 if y>0 else pi/2
        seat(g,0,0,0,a)
        for e in ((-.12,.1),(.06,),(-.16,.0,.15),(-.1,.12),(.02,),(-.13,.09))[i]:
            folk(g,e,0,.1,a+r.uniform(-.25,.25),'sit',r=r)
    for x,y,a in ((-2.3,-.1,.1),(-2.45,.12,.0),(.1,-.05,pi),(2.6,.05,pi+.2)):
        folk(q,x,y,base(x,y),a,r=r)
    # Bulbs from pier to pier below the beams.
    for i in range(5):
        x,e = -half+2*half*i/5,-half+2*half*(i+1)/5
        for y in (-wide-.1,wide-.1):
            festoon(q,(x,y,h-.1),(e,y,h-.1),.05,5)
    place(b,'Macanaz • pergola',0,0)
    # The climbers: green on the piers, bracts in pinks above. They hang over the beams towards the river and the garden.
    leaf = Batch(sun_leaves('Bracts',bracts,.5))
    span_ = TreeSpan(*bank(*q.where(0,0)[:2]),q.origin[2],leaf)
    def world_(x,y,z):
        u,v,w = q.where(x,y,z)
        return xyz(*bank(u,v),w)
    def spray(x,y,z,size,pink,n=30,fall=0.):
        c = world_(x,y,z)
        for _ in range(n):
            a,e = r.uniform(0,2*pi),r.uniform(-.35,1.)
            stem = c+Vector((cos(a)*r.random(),sin(a)*r.random(),.5*e-fall*r.random()))*size
            tip = stem+Vector((cos(a),sin(a),r.uniform(-.4,.5)))*r.uniform(.085,.12)
            lit = .5+.5*e
            leaf.leaf(stem,tip,.04,a+pi/2,(5 if lit>r.uniform(.6,1.1) else r.choice((2,3,3,4,4))) if r.random()<pink else r.choice((0,0,1)),.016)
    for i in range(150):
        t = (i+.5)/150
        x,y = (half+.16)*(2*((i*.618034)%1.)-1),(wide+.24)*(2*t-1)
        # Two old plants cover most of the roof, the beams still show between them.
        cloud = 1.15*exp(-((x+1.35)/1.25)**2)+1.05*exp(-((x-1.65)/1.15)**2)+.22*sin(5.*x+3.*y)
        if cloud<.5:
            continue
        spray(x,y,h+.14+.13*min(1.,cloud)*r.random(),.24,.86)
    for x,y in ((-2.4,-1),(-1.75,-1),(-1.2,-1),(-.6,-1),(.95,-1),(1.5,-1),(2.1,-1),(2.65,-1),(-2.,1),(-1.,1),(1.4,1),(2.2,1)):
        spray(x,y*(wide+.24),h+.06,.24,.8,34,1.3)
    for i in range(6):
        x = -half+2*half*i/5
        for y in (-wide,wide):
            if (i+(y>0))%3==2:
                continue
            for k in range(6):
                spray(x+r.uniform(-.06,.06),y+(.09 if y>0 else -.09),.2+.16*k,.11+.014*k,.15+.14*k,20)
    span_.finish()
    leaf.flush('Linden canopy • Macanaz bougainvillea')['breeze'] = .2
    lamp('Pergola light',world_(0,0,h-.14),4.4,.4,'ffc47e')


# Six beds of the rose garden in front of the pergola: middle, half length, half depth.
garden_beds = [(x,y,.76,.52) for y in (-.78,.78) for x in (-1.9,0.,1.9)]


def parterre():
    """A small formal garden: box hedges on pale gravel, clipped cones at the corners and an orange tree in a tub."""
    group('16  •  Rosaleda')
    b = city_parts()
    r = Random(414)
    q = grass(b,parterre_u,parterre_s,-.12)
    base = lambda x,y: turf_under(q,x,y)
    for x,y,a,c in garden_beds:
        for s in (-1,1):
            q.block(x,y+s*c,base(x,y+s*c)+.06,2*a+.09,.09,.17,'4a6b2a')
            q.block(x+s*a,y,base(x+s*a,y)+.056,.088,2*c-.1,.17,'557830')
        for s,t in ((-1,-1),(1,1)):
            z = base(x+s*a,y+t*c)
            rounds(q,[(x+s*a,y+t*c,z+.1,.13,.13),(x+s*a,y+t*c,z+.2,.12,.12),(x+s*a,y+t*c,z+.46,.02,.02)],'5d8033',7)
    # Tubs of citrus at the two ends, a gardener with a barrow, visitors.
    for x,y in ((-2.85,0.),(2.85,0.)):
        z = base(x,y)
        q.vertical(x,y,z-.02,z+.17,.1,'Terracotta cloth',.13,9)
        q.vertical(x,y,z+.16,z+.36,.016,'timber',n=4)
        rounds(q,[(x,y,z+.32,.1,.1),(x,y,z+.42,.18,.18),(x,y,z+.54,.17,.17),(x,y,z+.64,.06,.06)],'557830',8)
        for i in range(9):
            a = 2.4*i
            bloom(q,x+.18*cos(a),y+.18*sin(a),z+.38+.022*i,.026,'ee9836')
    for x,y,a in ((-.95,0.,.1),(-.8,.14,-.1),(1.0,-.05,pi),(.95,1.5,-pi/2),(-2.7,-1.5,.6),(2.5,-1.52,2.4)):
        folk(q,x,y,base(x,y),a,r=r)
    folk(q,1.18,.08,base(1.18,.08),pi,h=small,r=r)
    for x in (-2.8,-.95,.95,2.8):
        for y in (-1.46,1.46):
            low_light(q,x,y,base(x,y))
    place(b,'Macanaz • rose garden',0,0)


def rose_garden(leaf):
    """The roses of the six beds, one colour to a bed."""
    r = Random(99)
    q = grass(None,parterre_u,parterre_s,-.12)
    for k,(x,y,a,c) in enumerate(garden_beds):
        u,v,_ = q.where(x,y)
        span_ = TreeSpan(*bank(u,v),turf(u,shoreline(u)-v),leaf)
        for i in range(30):
            u,v,_ = q.where(x+(a-.13)*(2*((i*.618034)%1.)-1),y+(c-.13)*(2*(i+.5)/30-1))
            rose(leaf,xyz(*bank(u,v),turf(u,shoreline(u)-v)-.01),r.uniform(.24,.3),(3,4,0,4,0,1)[k],r)
        span_.finish()


def playground():
    """A pyramid of ropes, a slide, swings and a sand pit, with parents on the benches."""
    group('16  •  Juegos')
    b = city_parts()
    r = Random(77)
    q = grass(b,play_u,play_s,.3,1.16)
    at = lambda x,y: turf_under(q,x,y)
    # The rope pyramid on its mast, with climbers.
    f = Spot(q,.95,.75,at(.95,.75),.3)
    f.vertical(0,0,-.05,1.36,.022,'2f6a9c',n=6)
    corner = [(.72*cos(i*pi/2),.72*sin(i*pi/2),.02) for i in range(4)]
    for i in range(4):
        a,c = Vector(corner[i]),Vector(corner[(i+1)%4])
        f.tube(a,(0,0,1.32),.013,'c8402f',n=3)
        for k in range(1,6):
            t = k/6.4
            f.tube(a.lerp(Vector((0,0,1.32)),t),c.lerp(Vector((0,0,1.32)),t),.009,'c8402f',n=3)
        m = a.lerp(c,.5)
        f.tube(m,m.lerp(Vector((0,0,1.32)),.78),.009,'c8402f',n=3)
    for t,i,a in ((.32,0,2.5),(.55,2,-.7),(.2,3,.9)):
        p = Vector(corner[i]).lerp(Vector((0,0,1.32)),t)
        folk(f,p.x,p.y,p.z,a,h=small,hands=((.16,-.08,.86),(.16,.08,.7)),r=r)
    # A tower with a yellow slide.
    f = Spot(q,-1.0,.75,at(-1.,.75),-.5)
    for x in (-.16,.16):
        for y in (-.16,.16):
            f.vertical(x,y,-.05,.8,.015,'timber',n=4)
    f.block(0,0,.38,.38,.38,.03,'timber')
    for y in (-.17,.17):
        f.block(0,y,.49,.34,.016,.15,'2f6a9c')
    rings(f,[[(-.24,-.24,.76),(.24,-.24,.76),(.24,.24,.76),(-.24,.24,.76)],[(-.02,-.02,1.),(.02,-.02,1.),(.02,.02,1.),(-.02,.02,1.)]],'3f8a68')
    f.strip([[(.19+.8*t,s*.085,.395-.38*t**.8+(.05 if abs(s)>.99 else 0)) for t in (0,.25,.5,.75,.92,1.)] for s in (-1.15,-1.,1.,1.15)],'e6ae3c')
    for i in range(4):
        f.block(-.23-.06*(3-i)/3,0,.08+.095*i,.03,.24,.02,'timber')
    folk(f,-.02,.03,.395,.2,h=.27,r=r)
    folk(f,-.42,.1,0,.1,h=small,r=r)
    # Swings at rest, one with a small child on its lap of rubber.
    f = Spot(q,-.55,-.95,at(-.55,-.95),.1)
    for x in (-.58,.58):
        for y in (-.22,.22):
            f.tube((x,y,-.04),(x,0,.66),.013,'c8402f',n=4)
    f.tube((-.6,0,.66),(.6,0,.66),.015,'c8402f',n=4)
    for x in (-.27,.27):
        for e in (-.055,.055):
            f.tube((x+e,0,.65),(x+e,.01,.18),.005,'Rubber',n=3)
        f.block(x,.01,.17,.14,.07,.014,'Rubber')
    folk(f,-.27,.01,.18,pi/2,'sit',small,r=r)
    folk(f,-.27,-.3,0,pi/2,r=r)
    # The rim of the sand pit, its castle and the builders.
    for k in range(12):
        a = k*pi/6
        x,y = .95+.5*cos(a),-.75+.42*sin(a)
        Spot(q,x,y,at(x,y),a+pi/2).block(0,0,.03,.25,.065,.09,'timber')
    for x,y,a in ((.8,-.7,.4),(1.1,-.85,2.)):
        folk(q,x,y,at(x,y)+.03,a,'ground',.26,r=r)
    rounds(q,[(.98,-.66,at(.98,-.66)+.02,.09,.09),(.98,-.66,at(.98,-.66)+.1,.03,.03)],'d9b77c',6)
    for x,y,a in ((-1.9,-.3,.3),(1.95,-.35,2.7),(.2,-1.85,1.6)):
        g = Spot(q,x,y,at(x,y))
        seat(g,0,0,0,a)
        for e in (-.13,.12):
            folk(g,-e*sin(a),e*cos(a),.1,a+r.uniform(-.2,.2),'sit',r=r)
    for x,y,a,h in ((.05,.2,.8,.27),(.3,.05,2.6,.29),(1.75,.35,2.9,tall),(-1.55,1.15,-.6,tall)):
        folk(q,x,y,at(x,y),a,h=h,r=r)
    bicycle(q,2.05,.4,at(2.05,.4),1.9,'e6ae3c',k=.17)
    place(b,'Macanaz • playground',0,0)
    x,y,z = q.where(0,-.2,.9)
    lamp('Play light',xyz(*bank(x,y),z),3.,.3,'ffd09a')


def stork(q,u,v,w,turn,k=.46,bow=False):
    """A white stork on red legs, black at the wing tips. bow lowers the bill to the grass."""
    f = Spot(q,u,v,w,turn,k/(q.scale if isinstance(q,Spot) else 1.))
    for s in (-1,1):
        f.tube((.02*s,s*.035,0),(0,s*.03,.42),.02,'d2502e',n=3)
    spindle(f,[(-.24,0,.44,.05,.04),(-.1,0,.5,.13,.12),(.1,0,.55,.13,.13),(.24,0,.6,.05,.06)],'fbf8ef',7)
    spindle(f,[(-.42,0,.41,.02,.02),(-.26,0,.45,.095,.055),(-.08,0,.52,.136,.09)],'24262a',6)
    if bow:
        f.pipe([(.2,0,.6),(.34,0,.56),(.4,0,.38)],.042,'fbf8ef',5)
        f.tube((.4,0,.4),(.42,0,.3),.055,'fbf8ef',.035,5)
        f.tube((.42,0,.31),(.47,0,.04),.028,'d2502e',.008,4)
    else:
        f.pipe([(.2,0,.6),(.28,0,.74),(.27,0,.88)],.042,'fbf8ef',5)
        f.tube((.25,0,.9),(.34,0,.9),.058,'fbf8ef',.038,5)
        f.tube((.34,0,.9),(.62,0,.83),.028,'d2502e',.008,4)


def chimney():
    """What is left of the sugar works: a tall brick chimney, and the storks that took it over."""
    group('16  •  Chimenea')
    b = city_parts()
    x,s = 7.4,8.8
    q = grass(b,x,s,.2)
    q.block(0,0,.0,.94,.94,.2,'Pier stone')
    q.block(0,0,.42,.66,.66,.68,'Rose brick')
    q.block(0,0,.79,.76,.76,.07,'Voussoirs')
    for a in range(4):
        f = Spot(q,0,0,0,a*pi/2)
        f.face([(.333,-.13,.12),(.333,.13,.12),(.333,.13,.48),(.333,.07,.56),(.333,-.07,.56),(.333,-.13,.48)],'Arch soffit')
    shaft = lambda z: .25-.115*(z-.82)/4.33
    lathe(q,0,0,[(.82,shaft(.82)),(5.0,shaft(5.0)),(5.01,.16),(5.07,.16),(5.08,.185),(5.15,.185),(5.16,.11),(5.,.08)],'Rose brick',14)
    # Iron hoops hold the shaft together.
    for z in (1.3,2.05,2.8,3.55,4.3):
        w = shaft(z)
        lathe(q,0,0,[(z,w+.001),(z+.005,w+.012),(z+.045,w+.011),(z+.05,w+.0005)],'iron',14)
    # The nest grows by a few branches every spring.
    lathe(q,0,0,[(5.12,.14),(5.2,.34),(5.36,.45),(5.4,.4),(5.3,.2)],'timber',13)
    r = Random(17)
    for i in range(44):
        a,w = 2.4*i,r.uniform(.2,.4)
        q.tube((w*cos(a),w*sin(a),r.uniform(5.18,5.36)),((w+.24)*cos(a+.8),(w+.24)*sin(a+.8),r.uniform(5.22,5.46)),.015,('Bleached wood','timber')[i%2],n=3)
    stork(q,.12,.02,5.33,2.7,.66)
    stork(q,-.17,-.06,5.17,-.3,.6)
    place(b,'Macanaz • chimney of the sugar works',0,0)
    y,v,z = q.where(.8,-1.1,.12)
    lamp('Chimney light',xyz(*bank(y,v),z),16.,.2,'ffbd75',xyz(*bank(*q.where(0,0)[:2]),3.8))


def blanket(q,wide,deep,tone,trim=None):
    """A cloth on the grass. Its corners follow the slope."""
    def sheet(w,d,lift,m):
        q.face([(x*w/2,y*d/2,turf_under(q,x*w/2,y*d/2)+lift) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))],m)
    sheet(wide,deep,.022,tone)
    if trim:
        sheet(wide*.72,deep*.68,.029,trim)


def picnic(b,x,s,turn,people,tone,trim,r,extra=''):
    q = grass(b,x,s,turn)
    blanket(q,.72+.16*(people>3),.58,tone,trim)
    for i in range(people):
        a = i*2*pi/people+r.uniform(-.3,.3)
        folk(q,.3*cos(a),.22*sin(a),.03,a+pi+r.uniform(-.5,.5),'ground',small if i==people-1 and people>2 else tall,r=r)
    q.block(.03,.02,.06,.12,.085,.07,'c98a45')
    q.vertical(-.07,.06,.03,.115,.014,'2f6b58',.007,5)
    if 'dog' in extra:
        dog(q,.6,-.14,turf_under(q,.6,-.14),2.6,'d9c49b')
    if 'bike' in extra:
        bicycle(q,-.76,.12,turf_under(q,-.76,.12),1.2,'2f6a9c')
    if 'sun' in extra:
        parasol(q,.36,.3,turf_under(q,.36,.3),.42,.74,(tone,'Canvas'))


def way_heading(u,line):
    """Bearing of a walk at u, from the points it runs through."""
    (a,b),(c,d) = line(u-.1),line(u+.1)
    return atan2(d-b,c-a)


def cross_walk(u):
    s = trail(u)+.87
    x = u+bend(s)
    return x,shoreline(x)-s


def main_walk(s):
    x = spine+bend(s)
    return x,shoreline(x)-s


def strolling(q,n,r):
    """One, two or three people side by side in a frame that looks along their way. The third is a child."""
    for i in range(n):
        folk(q,r.uniform(-.07,.07),.165*(i-(n-1)/2),0,r.uniform(-.2,.2),h=small if i==2 else tall,r=r)


def park_life():
    """Who spends the evening on the grass and along the walks."""
    group('16  •  Vida en el parque')
    r = Random(1908)
    b = city_parts()
    for x,s,a,n,tone,trim,extra in (
            (25.2,16.6,.4,4,'c8402f','f7f0e0','dog'),(23.2,14.8,1.7,3,'2f6a9c','8cb2c4','sun'),(27.2,19.4,.9,3,'e6ae3c','f7f0e0','bike'),
            (31.8,7.2,2.3,3,'4a8a72','f7f0e0',''),(35.0,8.2,.3,2,'de8f9b','f7f0e0','sun'),(33.4,10.4,1.1,4,'2f6a9c','f7f0e0','bike'),
            (13.6,8.6,.2,3,'c8402f','e6ae3c','sun'),(16.6,10.2,.5,2,'f7f0e0','c8402f',''),(11.2,11.4,1.4,4,'8cb2c4','f7f0e0','dog'),
            (43.0,13.0,.8,3,'e6ae3c','c8402f','sun'),(44.0,20.8,.1,2,'8cb2c4','f7f0e0',''),(41.8,8.6,1.9,4,'c8402f','f7f0e0',''),
            (36.4,31.8,.3,3,'4a8a72','ecdfc2',''),(24.2,28.6,2.,2,'c8402f','f7f0e0',''),
            (-2.6,7.6,.4,3,'2f6a9c','f7f0e0',''),(46.6,21.4,1.2,3,'de8f9b','f7f0e0','bike'),(35.6,35.3,.9,4,'2f6a9c','f7f0e0','dog'),
            (54.2,8.2,.6,4,'2f6a9c','f7f0e0','sun'),(55.4,26.8,.3,3,'e6ae3c','c8402f',''),(22.0,31.0,1.2,3,'de8f9b','8cb2c4','bike'),(47.6,31.4,.4,3,'c8402f','f7f0e0','')):
        picnic(b,x,s,a,n,tone,trim,r,extra)
    for x,s,a in ((24.6,20.2,.6),(29.4,20.0,2.5),(14.8,13.6,1.1),(44.0,10.2,.3),(33.0,36.6,.3),(47.0,14.0,1.4)):
        lie(grass(b,x,s,a),0,0,.01,0,r)
    # The class that stretches in the last light, every mat in a colour of its own, its teacher in front.
    for i in range(4):
        for j in range(3):
            q = grass(b,31.2+1.02*i+.12*j,31.6+.82*j,pi/2)
            blanket(q,.54,.21,('2f6a9c','c8402f','4a8a72','8c6aa8','e6ae3c','de8f9b','37476a')[(3*i+5*j)%7])
            folk(q,.02,0,.024,0,hands=((0.,-.3,1.06),(0.,.3,1.06)),r=r)
    folk(grass(b,32.8,30.5,-pi/2),0,0,0,0,coat='fdf8ec',hands=((0.,-.3,1.06),(0.,.3,1.06)),r=r)
    # Children around a ball that has come to rest, two on a bench of their own, somebody with a book.
    for x,s,a,h in ((36.6,6.4,.4,.31),(37.4,5.9,2.9,.32),(37.0,7.1,2.2,.28),(12.6,6.6,.3,tall),(13.7,6.0,3.2,tall),(26.6,21.8,.5,.3),(27.2,22.4,3.3,tall),(35.4,38.0,.2,.31),(36.2,38.4,2.8,.3)):
        folk(grass(b,x,s),0,0,0,a,h=h,r=r)
    for x,s in ((37.0,6.35),(35.8,38.25)):
        bloom(grass(b,x,s),0,0,.04,.04,'f7f0e0')
    # Along the two walks, at their own bearing.
    for s,off,a,n in ((3.9,-.5,0,2),(5.0,.5,pi,1),(5.6,-.3,0,3),(13.4,.35,pi,2),(14.9,-.45,0,2),(16.4,.3,pi,1),(18.2,-.4,0,3),(19.6,.45,pi,2),(21.4,-.3,0,2),
                      (23.4,.4,pi,3),(25.4,-.5,0,1),(27.2,.1,0,2),(29.4,.4,pi,2),(31.6,-.4,0,2),(33.6,.35,pi,2),(35.6,-.2,0,3),(37.6,.4,pi,2),(39.4,-.4,0,2),(41.4,.3,pi,3)):
        x,v = main_walk(s)
        strolling(grass(b,x+off,shoreline(x)-v,way_heading(s,main_walk)+pi+a),n,r)
    for s,off,a,tone,coat in ((12.2,-.6,0,'c8402f','8cb2c4'),(26.4,.6,pi,'37476a','e6ae3c'),(30.6,-.1,0,'4a8a72','f7f0e0'),(38.6,.0,pi,'2f6a9c','c8402f')):
        x,v = main_walk(s)
        bicycle(grass(b,x+off,shoreline(x)-v,way_heading(s,main_walk)+pi+a),0,0,0,0,tone,rider=coat)
    dog(grass(b,main_walk(21.4)[0]-.75,21.5,way_heading(21.4,main_walk)+pi),0,0,0,0,'8a5a35')
    dog(grass(b,main_walk(33.6)[0]+.75,33.7,way_heading(33.6,main_walk)),0,0,0,0,'d9c49b')
    # Benches with their backs to the roses.
    for s,side in ((15.3,-1),(16.4,1),(20.4,-1),(21.8,1),(24.9,1),(26.9,-1),(30.5,1),(31.1,-1),(36.2,1),(36.8,-1)):
        x,v = main_walk(s)
        a = way_heading(s,main_walk)
        a += pi/2 if cos(a+pi/2)*side<0 else -pi/2
        g = grass(b,x+.93*side,shoreline(x)-v,0.,roomy)
        seat(g,0,0,0,a)
        for e in ((-.12,.1),(.05,),(-.16,.0,.15),(-.1,.09),(.13,-.06),())[int(7*s+side)%6]:
            folk(g,-e*sin(a),e*cos(a),.1,a+r.uniform(-.25,.25),'sit',r=r)
    # Low lights lead along the main walk to the fountain.
    for i in range(24):
        s = 6.9+1.55*i
        for side in (-1,1):
            x,v = main_walk(s)
            if s>13.:
                low_light(grass(b,x+1.05*side,s),0,0,0)
    for u,off,a,n in ((-13.6,0,0,2),(-9.8,.2,pi,2),(-5.4,-.2,0,1),(-1.6,.2,pi,3),(2.2,0,0,2),(6.4,-.2,pi,2),(10.2,.2,0,2),(13.8,-.2,pi,1),(16.6,.2,0,2),
                      (28.2,.2,pi,2),(31.0,-.2,0,3),(34.2,.1,pi,2),(37.6,-.2,0,2),(41.0,.2,pi,1),(44.4,-.2,0,2),(47.2,.2,pi,3)):
        x,v = cross_walk(u)
        strolling(grass(b,x,shoreline(x)-v+off,way_heading(u,cross_walk)+a),n,r)
    for u,a,tone,coat in ((-7.6,0,'c8402f','8cb2c4'),(4.4,pi,'2f6a9c','f7f0e0'),(5.1,pi,'e6ae3c','c8402f'),(32.6,0,'37476a','e6ae3c'),(39.2,pi,'4a8a72','f7f0e0')):
        x,v = cross_walk(u)
        bicycle(grass(b,x,shoreline(x)-v,way_heading(u,cross_walk)+a),0,0,0,0,tone,rider=coat)
    # Storks that hunt for crickets in the mown grass, quite used to people.
    for x,s,a,bow in ((2.0,8.7,-.4,False),(3.5,8.2,2.6,True),(9.4,8.0,.2,False),(39.8,11.2,2.8,True),(40.6,11.9,.4,False)):
        stork(grass(b,x,s),0,0,0,a,bow=bow)
    for x,s,a in ((44.4,33.4,1.9),(20.2,17.25,1.5),(9.4,19.35,1.4),(38.2,9.6,1.8)):
        g = grass(b,x,s,0.,roomy)
        seat(g,0,0,0,a)
        for e in ((-.12,.1),(.05,),(-.15,.0,.15),(.1,-.09),(-.1,.08),(.1,))[int(x*7+s)%6]:
            folk(g,-e*sin(a),e*cos(a),.1,a+r.uniform(-.2,.2),'sit',r=r)
    place(b,'Macanaz • life on the grass',0,0)
    for s,off,light_ in ((4.9,1.3,0),(12.9,-1.32,1),(19.2,1.32,0),(24.2,-1.32,1),(27.8,1.32,0),(33.8,-1.32,1),(39.6,1.32,0)):
        x,v = main_walk(s)
        standard(x+off,v,turf(x+off,shoreline(x+off)-v)-.02,1.02,14. if light_ else 0)
    for u,off,light_ in ((-11.6,.95,1),(-3.4,-.95,0),(4.2,.95,1),(12.4,-.95,0),(30.2,.95,0),(36.2,-.95,1),(42.,.95,0)):
        x,v = cross_walk(u)
        standard(x,v-off,turf(x,shoreline(x)-v+off)-.02,1.02,12. if light_ else 0)


stage_u,stage_off = 18.9,6.9
gangway_u = 13.9


def hull(q,plan,lines,floor,sole,rake=lambda u,w: 0.):
    """Bow at +u. plan lists (u, half beam), lines run up from the keel as (share of the beam, height, strake above)."""
    lines = [(k,z if callable(z) else (lambda u,z=z: z),m) for k,z,m in lines]
    rows = [[[(u+rake(u,z(u)),s*k*b,z(u)) for u,b in plan] for s in (-1,1)] for k,z,_ in lines]
    for a,b,(_,_,m) in zip(rows,rows[1:],lines):
        q.strip([a[0],b[0]],m)
        q.strip([b[1],a[1]],m)
        for i in (0,-1):
            q.face([a[0][i],b[0][i],b[1][i],a[1][i]][::-1 if i else 1],m)
    k = lines[-1][0]
    q.strip([[(u+rake(u,floor),s*k*b,floor) for u,b in plan] for s in (-1,1)],sole)


def outline(L,B,full=.16,fine=2.3,stern=.3,round_=.1):
    """Half beam at t, from -.5 at the stern to .5 at the bow."""
    def half(t):
        if t>full:
            return B/2*max(.03,1-((t-full)/(.5-full))**fine)**.78
        return B/2*(1-stern*(max(0.,round_-.5-t)/round_)**2)
    return half


def wash_behind(name,u,v,turn,L,B,n=50,k=1.,bow=1.,trail_=1.):
    """Broken water at the stem, two waves that open out and a churned trail, in slivers that thin out astern."""
    b,r = city_parts(),Random(round(100*L+n))
    q = Spot(b,u,v,river,turn)
    laid = []
    def sliver(x,y,t,l,w,a):
        # Slivers that cross lie at heights of their own.
        taken = {h for p,s,e,h in laid if hypot(p-x,s-y)<l+e}
        level_ = next(h for h in range(99) if h not in taken)
        laid.append((x,y,l,level_))
        c,s,z = cos(a),sin(a),.042+.0044*level_
        q.face([(x-l*c,y-l*s,z),(x+w*s,y-w*c,z),(x+l*c,y+l*s,z),(x-w*s,y+w*c,z)],
               ('Wash white','Wash pale','Wash thin')[min(2,int(3*t))])
    for s in (-1,1):
        for i in range(n):
            t = (i+.8*r.random())/n
            e = (1-.45*t)*r.uniform(.7,1.3)*k
            sliver((.47-(.95+.6*trail_)*t)*L,s*B*(.24+1.35*t**.85)*bow+r.uniform(-.14,.14)*t*B,1.1*t,.42*e,(.034+.02*t)*e,
                   pi-s*atan2(1.35*B*bow,1.6*L))
    for i in range(round(1.6*n)):
        t = r.random()**1.5
        e = (1-.35*t)*r.uniform(.6,1.25)*k
        sliver(-.49*L-.9*trail_*L*t,B*r.uniform(-.34,.34)*(1+.5*t),t*r.uniform(.6,1.25),.38*e,.05*e,r.uniform(-.1,.1))
    foam = place(b,name,0,0)
    foam.visible_shadow = foam.visible_glossy = False


def cloth(name,p,long,high,turn,paint,n=6,m=6):
    """A flag with its hoist at p, blown out along turn. paint gives the colour of a square."""
    b = city_parts()
    c,s = cos(turn),sin(turn)
    def at(i,j):
        t = i/n
        fold = .075*long*t*sin(6.6*t+.8*j/m)
        return p[0]+c*long*t-s*fold,p[1]+s*long*t+c*fold,p[2]-high*j/m-.12*long*t*t
    for i in range(n):
        for j in range(m):
            b.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],paint(i,j))
    place(b,name,0,0)['breeze'] = 1.


def bars_of_aragon(i,j): return 'c8302c' if j%2 else 'f3bf3a'


def railing(q,path,h,r=.007,m='Boat white'):
    """Posts and two rails along a path of deck points."""
    for a,c in zip(path,path[1:]):
        for t in (h,.52*h):
            q.tube(Vector(a)+up*t,Vector(c)+up*t,r,m,n=3)
        n = max(1,round((Vector(c)-Vector(a)).length/.42))
        for i in range(n):
            p = Vector(a).lerp(Vector(c),i/n)
            q.vertical(p.x,p.y,p.z,p.z+h,r,m,n=3)


def line(q,a,b,sag=.08,r=.008):
    a,b = Vector(a),Vector(b)
    thread(q,[a.lerp(b,i/5)-up*sag*sin(pi*i/5) for i in range(6)],r,'e9dcbd')


def excursion_boat(q,r):
    """The flat boat that shows people the bridges: a shallow white hull, rows of benches and a long striped awning."""
    L,B,h = 6.6,1.6,.38
    half = outline(L,B,.24,2.5,.12,.06)
    top = lambda u: .27+.09*max(0.,(u/L-.2)/.3)**2
    rake = lambda u,w: .4*w*max(0.,(u/L-.32)/.18)**2
    plan = [(t*L,half(t)) for t in (-.5,-.47,-.3,-.1,.1,.24,.32,.39,.44,.48,.5)]
    hull(q,plan,[(.82,-.16,'c8402f'),(.95,.03,'Ebro blue'),(.985,.12,'Boat white'),(.99,lambda u: top(u)-.05,'Ebro blue'),
                 (1.,top,'Boat white'),(.95,top,'Boat white'),(.94,.15,'')],.15,'Deck plank',rake)
    # Low glass along the benches, the wheel behind a windscreen forward.
    for s in (-1,1):
        for i in range(11):
            u = -2.62+.4*i
            q.block(u-.2,s*.765,.4,.02,.02,.28,'Boat white')
            pts = [(u-.18,s*.768,.28),(u+.18,s*.768,.28),(u+.18,s*.768,.4),(u-.18,s*.768,.4)]
            q.face(pts if s<0 else pts[::-1],'Boat pane')
        q.tube((-2.84,s*.765,.42),(1.6,s*.765,.42),.012,'Boat white',n=4)
    q.block(2.0,.0,.29,.34,.9,.28,'Boat white')
    pts = [(2.18,-.44,.43),(2.18,.44,.43),(2.06,.4,.64),(2.06,-.4,.64)]
    q.face(pts,'Boat pane')
    folk(q,1.62,.2,.15,0,coat='fdf8ec',legs='2c3a4c',hat='f7f0e0',hands=((.3,-.06,.6),(.3,.1,.6)),h=h,r=r)
    # The awning on slim posts: cream and blue, slightly arched, with a scalloped edge.
    a,e,w = -2.98,1.92,.86
    z = lambda v: .98+.09*(1-(v/w)**2)
    vs = (-w,-.5*w,0.,.5*w,w)
    n = 20
    for i in range(n):
        u0,u1 = a+(e-a)*i/n,a+(e-a)*(i+1)/n
        m = 'Ebro blue' if i%2 else 'Canvas'
        q.strip([[(u,v,z(v)) for u in (u0,u1)] for v in vs],m)
        for s in (-1,1):
            mid = (u0+u1)/2
            pts = [(u0,s*w,.925),(mid,s*w,.9),(u1,s*w,.925),(u1,s*w,.98),(u0,s*w,.98)]
            q.face(pts if s<0 else pts[::-1],m)
    for u in (-2.94,-1.75,-.55,.65,1.86):
        for s in (-1,1):
            q.vertical(u,s*.79,.27,.98,.012,'Boat white',n=4)
        q.tube((u,-.8,.975),(u,.8,.975),.01,'Boat white',n=3)
    # Benches across the boat, nearly every seat taken.
    for i in range(9):
        u = -2.55+.46*i
        for s in (-1,1):
            q.block(u,s*.4,.27,.13,.6,.018,'Oiled wood')
            q.block(u-.075,s*.4,.36,.016,.6,.1,'Oiled wood')
            for k in (-1,0,1):
                if r.random()<.8:
                    guest(q,u,s*.4+.18*k,.28,r.uniform(-.7,.7),h,r)
    for u,v,a_ in ((2.55,.2,.3),(2.7,-.16,-.4),(2.42,-.3,pi/2+.3),(-3.1,.3,pi),(-3.05,-.2,pi+.3)):
        folk(q,u,v,.15,a_,h=h,r=r)
    # Bulbs below both edges of the awning, a light at the stem, the ensign aft.
    for s in (-1,1):
        for i in range(17):
            q.block(a+.14+(e-a-.28)*i/16,s*.82,.905,.03,.03,.035,bulb)
    q.vertical(2.98,0,.3,.82,.01,'Boat white',n=4)
    q.vertical(2.98,0,.82,.86,.02,bulb,n=5)
    q.vertical(-3.24,0,.26,1.02,.01,'Boat white',n=4)
    for s in (-1,1):
        for u in (-1.9,.3):
            for i in range(8):
                t,c = i*pi/4,(i+1)*pi/4
                q.strip([[(u+R*cos(k),s*(.785+y),.33+R*sin(k)) for k in (t,c)] for R,y in ((.045,.0),(.065,.016),(.085,.0))][::s],
                        'Boat white' if i%2 else 'c8402f')
    return q.where(-3.25,0,1.01)


def landing_stage():
    """A timber pontoon on two piles, the gangway down to it and the excursion boat alongside."""
    group('17  •  Embarcadero')
    top = river+.19
    b = city_parts()
    q = Spot(b,*outward(stage_u,stage_off),0,heading(stage_u))
    q.block(0,0,river+.03,4.1,1.16,.26,'Dark tar')
    q.block(0,0,top-.012,4.16,1.22,.036,'Deck plank')
    for x in (-2.18,2.18):
        q.vertical(x,-.35,river-.3,.44,.06,'Galvanised',n=8)
        q.vertical(x,-.35,.44,.52,.075,'Canvas',.02,8)
        q.vertical(x,-.35,river-.3,river+.1,.064,'Rubber',n=8)
        q.block(x*.97,-.35,top+.02,.16,.2,.05,'Galvanised')
    railing(q,[(-1.5,-.56,top),(2.0,-.56,top),(2.0,.5,top)],.2,.008,'Galvanised')
    # A shelter with a glowing panel, a board of sailings, a ring, planters of geraniums.
    for x in (.62,1.72):
        q.block(x,-.42,top+.28,.03,.03,.54,'Ebro blue')
        q.block(x,.02,top+.28,.03,.03,.54,'Ebro blue')
    q.block(1.17,-.2,top+.56,1.34,.66,.035,'Canvas')
    q.block(1.17,-.2,top+.536,.9,.26,.012,'Kiosk pane')
    q.block(1.17,-.43,top+.3,1.04,.012,.34,'Kiosk pane')
    q.block(1.17,-.3,top+.1,.96,.12,.016,'Oiled wood')
    for x,a in ((.85,.1),(1.08,-.1),(1.44,.2)):
        folk(q,x,-.28,top+.108,pi/2+a,'sit')
    q.block(-.95,-.5,top+.3,.28,.02,.24,'Ebro blue')
    for x in (-1.06,-.84):
        q.vertical(x,-.48,top,top+.42,.01,'Galvanised',n=4)
    for x in (.1,-1.42):
        q.block(x,-.44,top+.06,.34,.16,.12,'Oiled wood')
        for i in range(8):
            bloom(q,x-.13+.037*i,-.44+.03*(-1)**i,top+.15,.036,('d8402f','f0a4a8','5f7f31')[i%3])
    r = Random(41)
    for x,y,a,k in ((-.55,.22,pi/2,tall),(-.38,.12,pi/2+.3,tall),(-.1,.3,pi/2,tall),(.05,.32,pi/2-.2,small),(.42,.2,pi/2+.1,tall),(-1.2,.1,.2,tall),(-1.75,.05,.1,tall),(1.8,.3,pi/2+.4,tall)):
        folk(q,x,y,top+.007,a,h=k,r=r)
    # The gangway leaves the walk through a gap in the railings and comes down along the bank.
    a,e = Vector((*outward(gangway_u,.0),walk_z+.04)),Vector((*q.where(-1.66,-.3)[:2],top+.05))
    along = (e-a).normalized()
    side = along.cross(up).normalized()*.2
    n = 14
    for i in range(n):
        p,t = a.lerp(e,i/n),a.lerp(e,(i+1)/n)
        b.face([p-side,t-side,t+side,p+side][::-1],'Deck plank' if i%2 else 'Oiled wood')
        b.face([p-side-up*.03,t-side-up*.03,t+side-up*.03,p+side-up*.03],'Dark tar')
        for s in (-1,1):
            k = side*s
            for h in (.0,.25):
                b.tube(p+k+up*h,t+k+up*h,.013,'Boat white',n=3)
            b.tube(p+k+up*(.25*(i%2)),t+k+up*(.25*(1-i%2)),.009,'Boat white',n=3)
    for t,a_ in ((.24,0),(.31,0),(.55,pi),(.78,0)):
        p = a.lerp(e,t)
        folk(b,p.x,p.y+.05*(1 if t==.31 else -1)*(t<.4),p.z+.004,atan2(along.y,along.x)+a_,r=r)
    for s in (-1,1):
        p = a+side*s*1.3
        b.vertical(p.x,p.y,0,.6,.03,'Ebro blue',n=6)
        b.vertical(p.x,p.y,.6,.66,.04,bulb,.03,6)
    place(b,'Ebro • landing stage',0,0)
    b = city_parts()
    q = Spot(b,*outward(stage_u,stage_off),river,heading(stage_u))
    f = Spot(q,1.5,1.52,0,.0)
    p = excursion_boat(f,Random(23))
    for x,to in ((-1.2,-2.1),(3.2,2.1),(.9,1.5)):
        line(q,(x,.78,.28),(to,.5,.2),.03)
    place(b,'Ebro • excursion boat',0,0)
    cloth('Ebro • ensign of the excursion boat',p,.36,.25,pi+.5,bars_of_aragon,6,9)
    q = Spot(city_parts(),*outward(stage_u,stage_off),0,heading(stage_u))
    lamp('Landing light',xyz(*bank(*q.where(1.15,.05)[:2]),top+.44),3.,.2,'ffbf74')
    for x in (.3,2.6):
        lamp('Boat lights',xyz(*bank(*q.where(x,1.52)[:2]),river+.86),2.2,.34,'ffb763')


def shell(q,oars,blade,cox,r):
    """A racing boat between two strokes: arms out, knees up, the blades feathered over the water."""
    L,B = 5.1+1.52*oars,.62
    plan = [(t*L,B/2*max(.04,1-abs(2*t)**2.2)**.8) for t in (-.5,-.46,-.38,-.3,-.1,.1,.3,.38,.46,.5)]
    rim = lambda u: .21+.02*abs(2*u/L)**3
    end = lambda z: lambda u: z+(.19-z)*abs(2*u/L)**7
    hull(q,plan,[(.6,end(-.12),'Boat white'),(.97,end(.06),'Boat white'),(1.,end(.145),blade),(1.,rim,'Boat white'),
                 (.84,rim,'Rubber'),(.8,.13,'')],.13,'Rubber')
    for part in (plan[:4],plan[6:]):
        q.strip([[(u,s*.9*b,rim(u)+.012) for u,b in part] for s in (-1,1)],'Boat white')
    for i in range(oars):
        # The crew looks astern.
        f = Spot(q,.63*(oars-1)-1.26*i+.1,0,.15,pi)
        e,skin = (-1)**i,r.choice(skins)
        rounds(f,[(0,0,0,.12,.17),(.12,0,.27,.11,.15),(.27,0,.55,.12,.21),(.33,0,.67,.06,.09)],'fdf8ec')
        rounds(f,[(.36,0,.66,.05,.055),(.4,0,.79,.095,.085),(.4,0,.91,.075,.07)],skin)
        rounds(f,[(.355,0,.78,.1,.1),(.37,0,.9,.105,.1),(.38,0,.985,.05,.05)],r.choice(hairs))
        hand,lock = Vector((.92,-e*.06,.3)),Vector((.42,e*.86,.2))
        for t in (-1,1):
            f.tube((.06,t*.09,.08),(.5,t*.11,.36),.085,'2c3a4c',.07,4)
            f.tube((.5,t*.11,.36),(.9,t*.09,.02),.065,skin,.045,4)
            f.tube((.28,t*.2,.54),tuple(hand+Vector((0,t*.12,0))),.05,skin,.036,4)
            f.tube((.42+.36*t,e*.27,.06),tuple(lock),.022,'Galvanised',n=3)
        reach = lambda t: hand.lerp(lock,t)
        f.tube(tuple(reach(0)),tuple(reach(2.62)),.038,'e9dcbd',n=4)
        side = Vector((.92,e*.5,0)).normalized()*.14
        for a,c,m in ((2.45,2.8,blade),(2.8,3.05,'fdf8ec')):
            p = [tuple(reach(t)+side*s) for t,s in ((a,-.8 if a<2.5 else -1),(c,-1),(c,1),(a,.8 if a<2.5 else 1))]
            f.face(p if e>0 else p[::-1],m)
    if cox:
        f = Spot(q,-.63*(oars-1)-1.7,0,.05,0.)
        rounds(f,[(0,0,.02,.13,.17),(-.04,0,.3,.11,.15),(-.03,0,.55,.11,.2),(0,0,.66,.05,.08)],'37476a')
        rounds(f,[(.02,0,.65,.05,.055),(.04,0,.78,.095,.085),(.03,0,.89,.075,.07)],'ebae86')
        rounds(f,[(0,0,.78,.1,.1),(.01,0,.89,.11,.1),(.02,0,.97,.05,.05)],blade)


def kayak(q,paint,coat,side,r):
    """A river kayak with its paddler, one blade in the water."""
    spindle(q,[(u*2.5,0,.1+.18*u*u,.32*max(.05,1-u*u)**.7,.18*max(.15,1-u*u)**.5) for u in (-1.,-.8,-.5,-.15,.2,.55,.82,1.)],paint,7)
    rounds(q,[(-.1,0,.23,.34,.25),(-.1,0,.32,.32,.23)],'Rubber',8)
    f = Spot(q,-.15,0,-.44,0.,1.76)
    skin = r.choice(skins)
    rounds(f,[(0,0,.42,.074,.1),(.01,0,.6,.066,.09),(.02,0,.77,.07,.122),(.015,0,.835,.034,.05)],coat)
    rounds(f,[(.03,0,.82,.03,.032),(.035,0,.89,.055,.05),(.03,0,.96,.043,.04)],skin)
    rounds(f,[(0,0,.88,.06,.06),(.01,0,.955,.063,.06),(.015,0,1.01,.03,.03)],r.choice(('f7f0e0','2f6a9c','3a2a22')))
    a,c = (.45,-1.05*side,1.05),(.5,1.05*side,.12)
    q.tube(a,c,.028,'Rubber',n=4)
    for p,g in ((a,.12),(c,-.12)):
        q.face([(p[0]-.12,p[1],p[2]),(p[0]+.12,p[1],p[2]),(p[0]+.1,p[1]*1.34,p[2]+g*1.1),(p[0]-.1,p[1]*1.34,p[2]+g*1.1)],'e6ae3c')
    for t in (-1,1):
        f.tube((.02,t*.12,.79),(.3,t*.3,.62-.1*t*side),.03,coat,.022,4)


def fishing_boat(q,r):
    """A flat, tarred river boat on its stake. The angler waits under a straw hat."""
    L,B = 2.1,.74
    top = lambda u: .17+.1*(2*u/L)**2
    plan = [(t*L,B/2*(1-.42*abs(2*t)**2.6)) for t in (-.5,-.42,-.25,0.,.25,.42,.5)]
    hull(q,plan,[(.72,-.07,'Dark tar'),(.92,.05,'Kiosk green'),(1.,lambda u: top(u)-.035,'Oiled wood'),(1.02,top,'Oiled wood'),(.93,top,'Oiled wood'),(.88,.05,'')],
         .05,'Deck plank',lambda u,w: .5*w*(2*u/L)**3)
    for u in (-.56,.12,.62):
        q.block(u,0,.165,.14,B*(.86 if abs(u)<.6 else .74),.022,'Oiled wood')
    f = folk(q,.12,-.02,.178,-pi/2+.25,'sit',.46,'f7f0e0','53615f','e3c583',hands=((.26,-.02,.5),(.2,.1,.44)),r=r)
    f.vertical(.0,0,.5,.52,.17,'e3c583',.14,9)
    f = folk(q,-.56,.04,.178,.5,'sit',.46,'c8402f','2c3a4c','f7f0e0',r=r)
    f.vertical(.0,0,.5,.52,.16,'f7f0e0',.13,9)
    tip = Vector((.42,-1.3,.86))
    q.tube((.18,-.13,.24),tip,.009,'timber',.003,4)
    thread(q,[tip,tip+Vector((.03,-.14,-.5)),tip+Vector((.05,-.2,-.83))],.0022,'f5efe0')
    q.vertical(tip.x+.05,tip.y-.2,.0,.05,.018,'c8402f',.004,6)
    q.block(-.3,.12,.1,.16,.12,.1,'2f6a9c')
    q.block(-.3,.12,.157,.17,.13,.014,'f7f0e0')
    q.vertical(-.6,-.1,.144,.24,.05,'Galvanised',.06,8)
    for s in (-1,1):
        q.tube((-.75,s*.24,.21),(.55,s*.3,.2),.012,'Oiled wood',n=4)
    q.vertical(-1.32,.2,-.35,.62,.022,'Bleached wood',n=5)
    line(q,(-.98,.05,.25),(-1.32,.2,.3),.04)
    q.vertical(-.9,0,.2,.42,.01,'timber',n=4)
    q.vertical(-.9,0,.42,.5,.03,bulb,n=6)


def swan(q,u,v,turn,k=.27):
    f = Spot(q,u,v,river,turn,k)
    spindle(f,[(-.42,0,.24,.02,.02),(-.33,0,.17,.1,.07),(-.12,0,.12,.17,.14),(.1,0,.1,.155,.125),(.26,0,.12,.07,.08)],'fbf8f0',7)
    f.pipe([(.2,0,.14),(.31,0,.25),(.29,0,.41),(.275,0,.55),(.32,0,.63),(.39,0,.62)],.04,'fbf8f0',5)
    f.tube((.38,0,.625),(.51,0,.58),.034,'dc6c39',.008,5)


def duck(q,u,v,turn,drake,k=.29,w=None):
    f = Spot(q,u,v,river if w is None else w,turn,k)
    spindle(f,[(-.3,0,.12,.015,.015),(-.18,0,.07,.09,.07),(.03,0,.06,.105,.085),(.19,0,.075,.045,.055)],'b5a996' if drake else '6d5a45',6)
    f.tube((.14,0,.08),(.18,0,.23),.04,'2c6149' if drake else '5a4936',.05,5)
    f.tube((.18,0,.225),(.31,0,.2),.032,'e4ab3a',.018,4)


def gull(q,u,v,w,turn,k=.19):
    f = Spot(q,u,v,w,turn,k)
    spindle(f,[(-.3,0,.02,.02,.02),(-.1,0,0,.08,.07),(.14,0,.02,.07,.07),(.26,0,.04,.04,.04)],'fbf8f0',6)
    f.tube((.26,0,.04),(.36,0,.02),.02,'e4ab3a',.006,4)
    for s in (-1,1):
        for (u0,v0,w0),(u1,v1,w1),b0,b1,m in (((.1,.05,.04),(.14,.36,.16),.2,.18,'fbf8f0'),((.14,.36,.16),(-.1,.78,.1),.18,.04,'aab2ba')):
            f.face([(u0,s*v0,w0),(u0-b0,s*v0,w0),(u1-b1,s*v1,w1),(u1,s*v1,w1)][::s],m)


def heron(q,u,v,w,turn,grey=True,k=.46):
    """A grey heron or a white egret, neck drawn into an S over the shallows."""
    f = Spot(q,u,v,w,turn,k)
    coat,edge,bill,leg = ('a9b4bc','56616c','d9a33c','8a7a52') if grey else ('fdfaf1','f1ecdf','d9a33c','2f2f2f')
    for s in (-1,1):
        f.tube((.03*s,s*.03,-.1),(0,s*.028,.4),.014,leg,n=3)
    spindle(f,[(-.3,0,.36,.02,.02),(-.12,0,.45,.09,.09),(.08,0,.53,.1,.11),(.2,0,.6,.045,.05)],coat,6)
    spindle(f,[(-.38,0,.32,.015,.015),(-.2,0,.4,.075,.04),(0.,0,.51,.108,.07)],edge,5)
    f.pipe([(.18,0,.6),(.27,0,.7),(.17,0,.82),(.23,0,.95)],.03,coat,5)
    f.tube((.2,0,.95),(.3,0,.97),.04,coat,.026,5)
    f.tube((.3,0,.965),(.56,0,.93),.018,bill,.004,4)
    if grey:
        f.tube((.24,0,.985),(.06,0,.95),.016,'2c323a',.004,3)


def cormorant(q,u,v,w,turn,drying=False,k=.27):
    """On its perch after the hunt, some with the wings hung out to dry."""
    f = Spot(q,u,v,w,turn,k)
    coat,sheen = '20242a','39434a'
    rounds(f,[(-.12,0,.0,.05,.05),(-.06,0,.14,.12,.11),(.02,0,.34,.11,.11),(.09,0,.48,.05,.055)],coat,6)
    f.pipe([(.09,0,.46),(.15,0,.6),(.12,0,.74),(.17,0,.82)],.036,coat,5)
    f.tube((.16,0,.82),(.34,0,.84),.032,'d6b04a',.01,4)
    f.tube((-.1,0,.06),(-.3,0,-.06),.06,coat,.03,4)
    if drying:
        for s in (-1,1):
            f.face([(.06,s*.06,.44),(.1,s*.42,.52),(0,s*.46,.2),(-.02,s*.1,.16)][::s],sheen)
            f.face([(.1,s*.42,.52),(.02,s*.78,.4),(-.05,s*.7,.12),(0,s*.46,.2)][::s],coat)


surface('Bar gravel','dccaa9',.86,texture=('b39d7c',(3,3,3),.02))
# The gravel bar: middle on the axes of the far quay, bearing, half its length.
bar_u,bar_v,bar_turn,bar_l = 32.4,-16.9,radians(-2.5),7.7


def bar_point(a,b):
    """a runs from -1 at the tail downstream to 1 at the head, b across. Returns the place and its height over the river."""
    head = ease((a+.8)/1.1)
    half = (.62+1.72*head)*max(0.,1-abs(a)**2.8)**.6*(1+.13*sin(6.3*a+1.2)+.07*sin(13.*a))
    mid = .55*sin(2.1*a+.5)-.28*head
    x,y = bar_l*a,mid+half*b
    z = (.13+.27*head)*max(0.,1-abs(a)**3.4)**.5*(1-abs(b)**2.3)-.16*abs(b)**5-.05*abs(a)**9
    z += .035*sin(3.1*x+1.7*y)*(1-b*b)*(1-abs(a)**4)
    c,s = cos(bar_turn),sin(bar_turn)
    return bar_u+c*x-s*y,bar_v+s*x+c*y,z


def gravel_bar():
    """A bar of pale river gravel, thrown up below the bend, with reeds and tamarisks on its higher end."""
    group('17  •  Mejana del Ebro')
    nx,ny = 52,9
    def at(i,j):
        # Rows lie closer together at the two shores.
        return 2*i/nx-1,sin((2*j/ny-1)*pi/2)
    def ground(i,j):
        u,v,z = bar_point(*at(i,j))
        return xyz(*bank(u,v),river+z)
    ob = grid_mesh('Gravel',nx,ny,ground,'Bar gravel')
    note(ob,'Plan',[(bar_point(*at(i,j))[0],bar_point(*at(i,j))[1],bar_point(*at(i,j))[2]) for i in range(nx+1) for j in range(ny+1)])
    p = Plan(material('Bar gravel'),'Plan')
    u,v,z = p.axes
    fine,broad = p.noise(2.6,2.6),p.noise(.5,.8,2.)
    for size,share,radius,tones in ((7.5,.75,.36,('a08f78','f2e6cd','b9a184','8f8577')),(4.1,.35,.33,('f6ecd6','9b8a74','c79f7a','837a6d'))):
        away,(a,c,e) = p.cells(size,size)
        for k,tone in enumerate(tones):
            p.paint(tone,away.below(radius,.12)*c.above(1-share,.01)*a.above(k/4,.01)*a.below((k+1)/4,.01))
    # Only the highest ground carries a thin growth of grass and willow herb.
    green = (z+(broad-.5)*.42).above(.275,.06)
    p.paint('b3ab62',green*.75)
    p.paint('74843c',green*fine.above(.5,.12)*.8)
    p.paint('6f5f4a',z.below(.045,.05)*.75)
    p.paint('4d4437',z.below(.012,.03)*.6)
    p.finish()

    r = Random(733)
    b = city_parts()
    def there(a,c):
        u,v,z = bar_point(a,c)
        return u,v,river+z
    # A bleached trunk that the last flood left behind, boulders and a few posts of an old fish weir.
    x,y,z = there(-.3,.1)
    f = Spot(b,x,y,z+.05,.22)
    f.pipe([(-1.1,0,.02),(-.4,.05,.06),(.35,.0,.05),(.95,-.08,.16)],.075,'Bleached wood',7)
    for u,v,w,t in ((.95,-.08,.16,(1.3,.12,.42)),(.95,-.08,.16,(1.42,-.3,.2)),(.4,0.,.06,(.62,.3,.34)),(-.2,.04,.06,(-.42,-.26,.3))):
        f.tube((u,v,w),t,.035,'Bleached wood',.012,5)
    for i in range(26):
        a,c = r.uniform(-.92,.97),r.choice((-1,1))*r.uniform(.68,.98)
        x,y,z = there(a,c)
        k = r.uniform(.06,.17)
        lathe(b,x,y,[(z-.08,k*1.15),(z+.02,k),(z+.6*k,.45*k)],'Bank shingle' if i%3 else 'Pier stone',6,i*.7)
    for i,(x,y) in enumerate(((23.9,-15.9),(23.3,-16.6),(22.8,-15.4),(22.1,-16.3))):
        b.vertical(x,y,river-.3,river+.3+.11*(i%3),.035,'Bleached wood',n=6)
    cormorant(b,23.3,-16.6,river+.415,2.7,True)
    cormorant(b,22.1,-16.3,river+.305,.5)
    # Herons and egrets along both shores, ducks asleep on the warm stones.
    for a,c,t,grey,k in ((-.62,-1.02,3.4,True,.5),(-.12,-1.04,-.4,False,.42),(.02,-1.0,2.6,False,.4),(.52,-1.03,3.0,True,.48),(-.86,.5,.3,False,.4),(.93,-.7,-.2,False,.42),(-.42,1.02,2.2,False,.4)):
        x,y,z = there(a,c)
        heron(b,x,y,max(z,river-.04),t,grey,k)
    for i,(a,c,t) in enumerate(((-.5,-.2,.4),(-.46,.1,.9),(-.54,-.45,2.),(-.7,.0,2.8))):
        x,y,z = there(a,c)
        duck(b,x,y,t,i%2==0,.27,z-.01)
    place(b,'Ebro • gravel bar and its birds',0,0)

    # Reeds in stands of unequal length, a plume on every third stem. Between them the gravel runs down to the water.
    reeds = Batch(sun_leaves('Ebro reed',('66803a','86984a','a5ab5c','c2b873','e2d3a4','f1e7c9'),.45))
    stands = [(a,c) for a0,a1,n in ((.06,.2,5),(.42,.86,16)) for a in (a0+(a1-a0)*i/(n-1) for i in range(n)) for c in (.88,.72)]
    stands += [(a,-.82) for a in (.5,.55,.6,.86)]+[(.9,.3),(.92,.0),(.93,.5),(.95,-.25),(-.3,.8),(-.24,.86)]
    for a,c in stands:
        u,v,z = there(a+r.uniform(-.015,.015),c+r.uniform(-.09,.09))
        span_ = TreeSpan(*bank(u,v),z,reeds)
        root = xyz(*bank(u,v),z-.05)
        tall_ = r.uniform(.62,1.)*(1. if c>0 else .78)
        for i in range(18):
            t = r.uniform(0,2*pi)
            foot = root+Vector((.19*cos(t)*r.random(),.19*sin(t)*r.random(),0))
            tip = foot+Vector((.13*cos(t)-.05,.13*sin(t),r.uniform(.72,1.)))*tall_
            reeds.leaf(foot,tip,.019,t,r.choice((0,1,1,2,2,3)),.02)
            reeds.leaf(foot.lerp(tip,.45),foot.lerp(tip,.7)+Vector((.16*cos(t+1),.16*sin(t+1),.02))*tall_,.016,t+1+pi/2,r.choice((1,2,2)),.02)
            if i%3==0:
                reeds.leaf(tip-up*.02,tip+Vector((.05,.02,.18)),.028,t,r.choice((4,5,5)),.01)
        span_.finish()
    reeds.flush('Linden canopy • Ebro reeds')['breeze'] = .36


def tamarisk(leaf,wood,a,c,h,r,bloom_=.6):
    """Many leaning stems and feathery sprays, silver green below and pink with flowers on top."""
    u,v,z = bar_point(a,c)
    z += river-.03
    span_ = TreeSpan(*bank(u,v),z,leaf)
    root = xyz(*bank(u,v),z)
    for i in range(6):
        t = 2.399*i+a
        foot,mid,end = (Vector((u+p*cos(t),v+p*sin(t),z+q*h)) for p,q in ((.04,0),(.15*h,.36),(.3*h,.7+.04*(i%3))))
        wood.tube(foot,mid,.024*h,'Bleached wood' if i%2 else 'timber',.016*h,5)
        wood.tube(mid,end,.016*h,'timber',.004*h,4)
    for i in range(62):
        t = (i+.5)/62
        ang,ring = 2.399*i,.47*sqrt(t)*r.uniform(.85,1.1)
        crest = .98-.5*t*t*1.1
        c0 = root+Vector((ring*cos(ang),ring*sin(ang),crest-r.uniform(0,.3)*(1-.4*t)))*h
        for j in range(16):
            b = ang+r.uniform(-1.5,1.5)
            stem = c0+Vector((r.uniform(-.055,.055),r.uniform(-.055,.055),r.uniform(-.06,.06)))*h
            tip = stem+Vector((.075*cos(b),.075*sin(b),r.uniform(-.035,.06)))*h
            lit = 1.1*(crest-.45)+r.uniform(-.12,.2)
            leaf.leaf(stem,tip,.0125*h,b+pi/2,(5 if lit>.58 else 4) if lit>.4 and r.random()<bloom_ else min(3,max(0,int(6.5*lit+1))),.006*h)
    span_.finish()


def on_the_bar():
    """Tamarisks in a tall group and a low one, two white willows between them."""
    leaf = Batch(sun_leaves('Tamarisk',('587046','7a8f5f','9cae76','bcc592','d79fa8','edc2c5'),.5))
    wood = city_parts()
    r = Random(1318)
    for a,c,h,pink in ((.56,.18,2.1,.75),(.68,-.12,1.7,.3),(.47,-.1,1.45,.7),(.78,.2,1.5,.6),(.09,.28,1.3,.75),(.16,-.02,1.0,.25)):
        tamarisk(leaf,wood,a,c,h,r,pink)
    leaf.flush('Linden canopy • Ebro tamarisks')['breeze'] = .36
    shoots = Batch(sun_leaves('Ebro willow',species['white'][-1],.5))
    for a,c,h in ((.33,.3,1.9),(.86,-.1,1.6)):
        u,v,z = bar_point(a,c)
        tree(shoots,wood,u,shoreline(u)-v,h,'white',r,river+z-.03)
    place(wood,'Ebro • stems of the tamarisks',0,0)
    shoots.flush('Linden canopy • Ebro willows')['breeze'] = .36


def glass_caravel(q):
    """A floating lantern for the Ebro, after the glass floats of the Rosario de Cristal."""
    amber,cream,blue,ruby,sea = ('Farol • '+p for p in ('ámbar','nácar','azul','rubí','verde'))
    for pane,dye,glint,power in ((amber,'f2a52d','ff9f25',2.),(cream,'fff0c5','ffdb91',1.22),
                                 (blue,'2c5594','3973ff',1.15),(ruby,'b81d26','ff2518',1.32),
                                 (sea,'137d83','2bd3b6',1.17)):
        evening_glass(pane,dye,glint,day=.055,evening=.48*power,dusk=power,night=power,dawn=.54*power)
    lead,gilt = '422f32','cd8827'
    plan = [(-2.,.37),(-1.67,.48),(-1.27,.54),(-.74,.59),(-.12,.61),(.53,.57),
            (1.12,.49),(1.56,.34),(1.88,.16),(2.07,.031)]
    def top(x):
        return .53+.36*(x/2)**2
    def rake(x,z):
        return max(0.,z)*(x/2)**5*.29
    hull(q,plan,[(.72,-.083,'293e56'),(.95,.16,blue),(1.,.22,amber),
                 (.985,lambda x:top(x)-.104,ruby),(.99,top,gilt),(.92,top,lead),
                 (.9,.486,'')],.486,'Deck plank',rake)
    for side in (-1,1):
        for x,y in plan:
            q.tube((x+rake(x,.22),side*y,.22),(x+rake(x,top(x)),side*y*.99,top(x)),.022,lead,n=5)
        path = [(x+rake(x,top(x)),side*y*.99,top(x)) for x,y in plan]
        thread(q,path,.028,gilt,6)
        for a,c in zip(path,path[1:]):
            x,y,z = (Vector(a)+Vector(c))*.5
            q.tube((x,y,z-.19),(x,y+side*.05,z-.19),.084,lead,n=8)
            q.tube((x,y+side*.048,z-.19),(x,y+side*.059,z-.19),.062,cream,n=8)
        for x,head in ((-1.58,2.84),(-.23,3.33),(1.23,2.48)):
            for s in (-1,1):
                line(q,(x+.5*s,side*.35,top(x+.5*s)),(x,0,head-.19),.058,.016)
    for x,y,w,h in ((-1.64,.414,1.,.66),(1.33,.292,.67,.3)):
        q.block(x,0,.52+h/2,w,2*y,h+.12,lead)
        for s in (-1,1):
            for i in range(5):
                q.block(x+(i-2)*w/5,s*y,.58+h*.59,.165*w,.019,h*.64,cream if i%2==0 else blue)
        q.block(x,0,.59+h,w+.073,2*y+.066,.053,gilt)
        q.block(x,0,.64+h,w+.037,2*y+.031,.052,ruby)

    # Lead strips follow the billow so the glass cells share every edge, even on the reverse.
    for i,(x,z,h,w) in enumerate(((-1.58,1.46,1.05,1.26),(-.23,1.03,1.98,1.65),(1.23,1.1,1.07,1.08))):
        head = z+h+.35
        q.vertical(x,0,.43,head,.044,lead,.027,7)
        q.vertical(x,0,head-.04,head+.047,.058,amber,.03,8)
        cloth('Ebro • barras de Aragón',q.where(x,0,head),.64*q.scale,.236*q.scale,
              pi+.13,bars_of_aragon,7,9)
        def pane_at(u,v):
            # The stern carries a triangular lateen and the two forward sails are square.
            if i==0:
                return (x+w*((u-.5)*(1.-.91*v)+.22*v),-.092-.19*sin(pi*v),z+h*v+.22*u*(1-v))
            return (x+w*(u-.5)*(1.-.18*v)+.165*sin(pi*v),-.093-.29*sin(pi*v)-.137*(u-.5),
                    z+h*v+.31*u*(1-u)*(1-v))
        n = 9 if i==1 else 5
        for col in range(n):
            for row in range(n):
                outer = min(col,row,n-col-1,n-row-1)
                if outer==0:
                    pane = (blue if i==1 else sea) if (col+row)%2 else amber
                elif i==1:
                    # The lozenges in blue and yellow echo the glazed tiles of the domes.
                    d = abs(col-4)+abs(row-4)
                    pane = {0:ruby,1:cream,2:amber,3:blue}.get(d,cream)
                elif i!=1 and col==row==2:
                    pane = ruby
                else:
                    pane = cream
                q.face([pane_at(a/n,b/n) for a,b in ((col,row),(col+1,row),(col+1,row+1),(col,row+1))],pane)
        for j in range(n+1):
            r = .016 if j in (0,n) else .007
            thread(q,[pane_at(j/n,k/n) for k in range(n+1)],r,lead,4)
            thread(q,[pane_at(k/n,j/n) for k in range(n+1)],r,lead,4)
        ends = (pane_at(0.,0.),pane_at(0.,1.)) if i==0 else (pane_at(-.08,1.),pane_at(1.08,1.))
        q.tube(*ends,.038,gilt,n=6)
        q.tube((x,0,z+h-.18),pane_at(.5,1.),.023,gilt,n=5)
    q.tube((1.53,0,.49),(2.89,0,1.42),.056,gilt,.026,n=6)
    for a,c in (((-2.14,0,1.2),(-1.58,0,2.84)),((-1.58,0,2.84),(-.23,0,3.33)),
                ((-.23,0,3.33),(1.23,0,2.48)),((1.23,0,2.48),(2.89,0,1.42))):
        festoon(q,a,c,.129,8)
    for x in (-1.31,.94):
        u,v,w = q.where(x,-.658,.484)
        lamp('Ebro • vidrieras',xyz(*bank(u,v),w),7.2,.23,'ffac44')


def on_the_river():
    """The rowing club out for its evening miles, an angler, and birds."""
    group('17  •  Barcas en el Ebro')
    r = Random(2008)
    def launch(label,build,u,v,turn,k,*rest):
        b = city_parts()
        build(Spot(b,u,v,river,turn,k),*rest)
        place(b,'Ebro • '+label,0,0)
    u,v,a = 6.18,-12.35,radians(-1)
    launch('carabela de cristal',glass_caravel,u,v,a,1.)
    wash_behind('Ebro • estela de luz',u,v,a,4.2,1.18,32,.55,.68,.48)
    u,v,a = 26.4,-8.5,radians(178)
    launch('rowing eight',shell,u,v,a,.25,8,'c8402f',True,r)
    wash_behind('Ebro • wash of the eight',u,v,a,4.2,.36,18,.42,.9,.6)
    u,v,a = -3.4,-19.4,radians(171)
    launch('rowing four',shell,u,v,a,.25,4,'2f6a9c',False,r)
    wash_behind('Ebro • wash of the four',u,v,a,2.8,.36,15,.4,.9,.7)
    for u,v,a,paint,coat,side in ((9.2,-6.4,radians(168),'dc6c39','2f6a9c',1),(10.9,-5.0,radians(176),'e6ae3c','c8402f',-1)):
        launch('kayak',kayak,u,v,a,.27,paint,coat,side,r)
        wash_behind('Ebro • wash of a kayak',u,v,a,1.35,.17,9,.32,.9,.7)
    launch('boat of the angler',fishing_boat,30.6,-25.6,radians(12),1.1,r)
    b = city_parts()
    for i,(u,v,t) in enumerate(((36.8,-24.3,2.6),(37.3,-24.0,2.9),(36.4,-23.8,2.4),(35.7,-24.8,3.1),(37.9,-24.6,2.7),(9.6,-28.4,.3),(10.1,-28.9,.6),(9.1,-29.0,.1),(25.6,-21.0,2.9),(26.2,-20.6,3.2))):
        duck(b,u,v,t,i%2==0)
    for u,v,t,k in ((39.2,-27.2,2.7,.28),(40.2,-26.7,2.9,.27),(4.6,-25.6,.4,.27)):
        swan(b,u,v,t,k)
    for u,v,w,t in ((17.4,-12.6,1.3,.5),(29.6,-19.4,1.6,2.7),(35.4,-12.3,1.9,.3),(6.2,-15.8,1.1,2.2)):
        gull(b,u,v,w,t)
    place(b,'Ebro • water birds',0,0)


def rack():
    """Two racks of the rowing club beside the walk, a hull on trestles and the crew that washes it."""
    group('17  •  Club de remo')
    b = city_parts()
    r = Random(12)
    for x,s,rows in ((40.6,5.9,(('f6f1e6','c8402f'),('e6ae3c','2f6a9c'),('f6f1e6','2f6a9c'))),(44.9,6.6,(('f6f1e6','37476a'),('c8402f','f6f1e6'),('f6f1e6','4a8a72')))):
        q = on_walk(b,x,s)
        lift = turf(x,s)-walk_z
        for e in (-1.05,1.05):
            for y in (-.24,.24):
                q.block(e,y,lift+.3,.05,.05,.7,'Galvanised')
            for z in (.16,.36,.56):
                q.block(e,0,lift+z,.045,.6,.035,'Galvanised')
        for i,(paint,trim) in enumerate(rows):
            # The hulls lie bottom up.
            z = lift+.235+.2*i
            spindle(q,[(t*3.4/2,.0,z+.0,.085*max(.06,1-t*t)**.55,.06*max(.1,1-t*t)**.5) for t in (-1.,-.86,-.6,-.2,.2,.6,.86,1.)],paint,7)
            spindle(q,[(t*3.4/2,0,z-.012,.088*max(.06,1-t*t)**.55,.014) for t in (-.93,-.6,0,.6,.93)],trim,4)
    q = on_walk(b,36.9,5.2)
    lift = turf(36.9,5.2)-walk_z
    for e in (-.7,.7):
        for s in (-1,1):
            q.tube((e+.09*s,-.12,lift),(e,0,lift+.24),.012,'Oiled wood',n=4)
            q.tube((e+.09*s,.12,lift),(e,0,lift+.24),.012,'Oiled wood',n=4)
    spindle(q,[(t*1.35,0,lift+.3,.09*max(.06,1-t*t)**.55,.065*max(.1,1-t*t)**.5) for t in (-1.,-.8,-.4,0,.4,.8,1.)],'f6f1e6',7)
    for x,y,a in ((-.4,-.3,pi/2),(.5,.28,-pi/2),(1.6,-.1,pi)):
        folk(q,x,y,lift,a,hands=((.3,-.08,.72),(.3,.1,.7)) if abs(x)<1 else None,r=r)
    q.vertical(.05,-.42,lift,lift+.1,.05,'2f6a9c',.065,7)
    place(b,'Arrabal • boats of the rowing club',0,0)


def riverside():
    """The walk along the river: runners, riders, prams and people at the railings."""
    group('17  •  Paseo de la Ribera')
    r = Random(1261)
    b = city_parts()
    # Somebody at the railing every few steps, looking over at the Pilar.
    for x,n in ((-6.4,2),(-2.2,1),(2.2,2),(6.8,3),(10.6,2),(16.4,1),(20.6,2),(23.2,2),(25.4,3),(32.2,2),(35.0,2),(38.4,1),(42.2,2),(46.4,3)):
        q = on_walk(b,x,.44)
        for i in range(n):
            folk(q,.18*(i-(n-1)/2),0,0,pi/2+r.uniform(-.35,.35),h=small if i==2 else tall,hands=((.17,-.1,.68),(.17,.1,.68)),r=r)
    for x,s,a,n in ((-7.6,1.,0,2),(-4.9,1.7,pi,2),(-3.4,.9,0,1),(-1.0,1.6,pi,2),(1.1,1.,0,3),(3.2,1.75,pi,1),(5.2,.95,0,2),(7.9,1.7,pi,2),(9.2,1.,0,2),(11.9,1.6,pi,3),(13.0,.9,0,1),
                    (15.2,1.65,pi,2),(17.6,1.,0,2),(20.0,1.75,pi,2),(21.6,1.0,.4,2),(22.6,1.5,-1.7,2),(33.0,1.65,pi,2),(34.0,.9,0,2),(37.2,1.5,pi,1),(39.8,1.,0,2),(43.4,1.7,pi,2),(45.0,.9,0,3),(48.2,1.5,pi,2)):
        strolling(on_walk(b,x,s,a),n,r)
    # Runners keep to the edge of the red track.
    for x,s,a,coat in ((8.6,3.02,pi,'c8402f'),(9.0,3.08,pi,'e6ae3c'),(18.6,1.92,0,'2f6a9c'),(25.8,3.04,0,'fdf8ec'),(26.25,3.0,0,'dc6c39'),(33.6,3.05,pi,'4a8a72'),(41.0,3.02,0,'c8402f'),(-5.8,3.0,0,'e6ae3c')):
        folk(on_walk(b,x,s,a),0,0,.0,0,'run',tall,coat,'2c3a4c',r=r)
    for x,s,a,tone,coat in ((4.4,2.27,0,'2f6a9c','e6ae3c'),(12.4,2.67,pi,'c8402f','f7f0e0'),(13.1,2.63,pi,'4a8a72','8cb2c4'),(21.4,2.26,0,'e6ae3c','2f6a9c'),(30.6,2.28,0,'37476a','c8402f'),(36.2,2.66,pi,'e6ae3c','2f6a9c'),(44.2,2.25,0,'c8402f','4a8a72'),(-2.9,2.66,pi,'dc6c39','2f6a9c')):
        bicycle(on_walk(b,x,s,a),0,0,0,0,tone,rider=coat)
    for x,s,a,tone in ((-4.45,1.4,pi+.3,'8a5a35'),(5.7,1.25,.2,'3a302c'),(33.5,1.35,pi+.1,'d9c49b'),(39.3,1.3,.1,'8a5a35')):
        dog(on_walk(b,x,s,a),0,0,0,0,tone)
    # Benches that look over the water, and bicycles left at the head of the gangway.
    for x in (-7.0,-.4,4.0,9.9,17.0,28.7,33.4,38.9,44.0,47.2):
        q = on_walk(b,x,3.36,0.,roomy)
        seat(q,0,0,0,pi/2)
        for e in ((-.13,.07),(.1,),(-.17,.0,.16),(-.1,.09),(),(.05,),(-.12,.06))[int(x*7)%7]:
            folk(q,e,0,.1,pi/2+r.uniform(-.3,.3),'sit',r=r)
    for i,x in enumerate((12.2,12.38,12.57,24.0,24.2)):
        bicycle(on_walk(b,x,.6,pi/2-.25),0,0,0,0,('2f6a9c','ecdfc2','c8402f','4a8a72','37476a')[i],.14)
    # A few tables out in the sun beside the landing stage, a waiter between them.
    for i,(x,s,n) in enumerate(((26.7,1.12,3),(27.75,1.2,2),(28.8,1.08,4),(29.85,1.2,3),(30.9,1.1,2))):
        table(on_walk(b,x,s,0.,roomy),0,0,0,r.uniform(0,1.5),r,(('Terracotta cloth','Canvas'),('Ebro blue','Canvas'))[i%2],n)
    folk(on_walk(b,28.3,1.62,.4),0,0,0,0,coat='f7f0e0',legs='2c3a4c',r=r)
    # An ice-cream cart where the main walk reaches the river, and a queue.
    q = on_walk(b,24.0,1.1,.3,roomy)
    q.block(0,0,.15,.42,.24,.18,'Boat white')
    q.block(0,0,.245,.44,.26,.014,'8cb2c4')
    q.block(0,-.124,.15,.38,.006,.06,'de8f9b')
    for x in (-.13,.13):
        q.tube((x,-.14,.07),(x,.14,.07),.07,'Rubber',n=9)
    parasol(q,.02,.02,0,.4,.74,('de8f9b','Canvas'))
    folk(q,.04,.26,0,-pi/2,coat='fdf8ec',r=r)
    for x,y,a,h in ((-.05,-.36,pi/2,tall),(.12,-.42,pi/2,small),(-.16,-.62,pi/2+.2,tall)):
        folk(q,x,y,0,a,h=h,r=r)
    # Geraniums on every second pillar of the railing.
    for start,end in ((landing+1.814,13.42),(14.38,49.178)):
        n = round((end-start)/1.689)
        for j in range(1,n,2):
            x = start+(end-start)*j/n
            p = (x,shoreline(x)-.17)
            b.vertical(*p,.366,.44,.06,'Terracotta cloth',.085,6)
            for i in range(6):
                a = i*pi/3+j
                bloom(b,p[0]+.075*cos(a),p[1]+.075*sin(a),.47+.02*(i%3),.052,('d8302f','e2574a','5f7f31')[i%3])
    place(b,'Macanaz • walkers by the river',0,0)
    for i in range(16):
        x = -9.353+i*3.87
        if abs(x-gangway_u)<.6:
            continue
        standard(*outward(x,-.36),.016,1.033,8.9 if i in (1,4,6,8,10,12) else 0)


basilica()
banks()
puente()
park()
embankment()
horizon()
paseo_houses()
seo()
san_pablo()
illumination()
boulevard()
paseo()
pebbles()
near_trees()
fountain()
kiosk()
pergola()
playground()
parterre()
chimney()
park_life()
landing_stage()
gravel_bar()
on_the_bar()
on_the_river()
rack()
riverside()
