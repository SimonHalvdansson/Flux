"""Brick townhouse and cycle park. Built with the shared helpers in landscapes.py.

Behind the back gardens lies an old town with a tram avenue, a station, a church, a water
tower and a few tower blocks, then wooded slopes with villas. The place is imaginary, so
the view has no bearing. The evening sun stands on the right.
"""

from math import degrees, radians
from hillside import aim_camera, color, foliage
from country_homes import Frame, finish, leafy_crown
from random import Random

# Read the planted cornice, the roof panels and the cycle stands together.
# Keep the two cameras at the same eye so the street corner stays registered.
distance, elevation = 171., 13.284
angle = radians(elevation)
aim_camera(xyz(.134,-distance*cos(angle),3.575+distance*sin(angle)),elevation,320)
for layer in sc.objects:
    if layer.name.startswith('Valley '):
        layer.parent = sc.objects['Sun and sky']

import backdrop as bd
from city_kit import city_parts
from civic import frieze, lathe

# Thin, anti-reflective windows. Against the shadowed rooms, mixing the
# sky in linear light needs a lighter touch than the phone's sRGB blend.
pane = next(n for n in glazing.node_tree.nodes if n.type == 'MIX_SHADER')
pane.inputs[0].default_value = .055

# Soft lime joints keep the brick courses legible even on the shaded side.
for i, (light, dark) in enumerate([
    ('b66649','883d2d'), ('b96145','9c4c33'), ('ac5738','8d412c'),
    ('c57351','a04c32'), ('ad583f','833d32'), ('b96649','8e432d'),
]):
    surface('Fired clay %d'%i,light,.69,texture=(dark,(8,8,14),.009))
surface('Lime joint','a17e64',.84)
surface('Copper flashing','87563d',.31,.73,('563f36',(6,6,1.2),.004))
surface('Dark bronze','50423a',.38,.67)
surface('Sand cast stone','d5c4ae',.58,texture=('b39f89',(7,7,4),.009))
surface('Oiled chestnut','a9663e',.45,texture=('6e3922',(.38,10,14),.006))
surface('Warm milk glass','ffdcad',.3,glow=2.65)
surface('Sconce','ffbe7d',.34,glow=1.75)
surface('Cedar mulch','583823',texture=('30201b',(8,6,6),.018))


def rail(x,y,z,length,count=8):
    # The slab and top rail give the balcony its depth. Bake the fine pickets.
    box((x+length/2,y,z+.89),(length+.066,.082,.068),trim,.013)
    group('10  •  Balcony joinery')
    box((x+length/2,y,z+.135),(length,.046,.038),trim)
    for i in range(count+1):
        box((x+length*i/count,y,z+.44),(.038,.042,.88),trim,.005)
    for end in [x,x+length]:
        for k in range(1,7):
            box((end,y+.211*k,z+.44),(.042,.038,.88),trim,.005)
        for h in [.135,.89]:
            box((end,y+.64,z+h),(.066,1.28,.052),trim)


def photovoltaics(x,y,z,n,m,w=1.65):
    group('03  •  Roof array')
    angle=.049
    span=.98*m
    for i in range(n):
        for j in range(m):
            center=Vector((x+w*i,y+j*.98,z+j*.98*sin(angle)))
            def panel(dx,dy,dz,dims,mat,r=0):
                p=center+Vector((dx,dy*cos(angle)-dz*sin(angle),dy*sin(angle)+dz*cos(angle)))
                name = 'Roof module frame' if mat == 'Aluminium' else None
                box(p,dims,mat,r,name=name).rotation_euler.x=angle
            panel(0,0,0,(w-.028,.95,.074),'Aluminium',.007)
            panel(0,0,.04,(w-.072,.91,.01),'PV cells')
            for k in range(1,9):
                panel((w-.072)*(k/9-.5),0,.047,(.008,.905,.002),'6884ad')
            for k in range(1,5):
                panel(0,(k/5-.5)*.91,.047,(w-.072,.008,.002),'6884ad')
        for offset in (-.618,.618):
            a=x+w*i+offset
            b=y+(span-.98)*.5
            box((a,b,z-.076+(b-y)*sin(angle)),(.084,span-.17,.094),'Dark bronze').rotation_euler.x=angle
            for depth in (y+.94,y+span-.82):
                column(a,depth,z-.111,.041,.049+(depth-y)*sin(angle),'Dark bronze')


def brick_pier(x,y,dx,dy):
    group('09  •  Masonry')
    base,top=.31,8.29
    box((x+dx/2,y+dy/2,(base+top)/2),(dx,dy,top-base),'Lime joint')
    box((x+dx/2,y+dy/2,base-.025),(dx+.094,dy+.094,.16),'Sand cast stone',.013)
    group('10  •  Stretcher bond')
    # Alternate closing bricks at each end. The corner turns on a full joint.
    height=(top-base)/55
    for i in range(55):
        z=base+(i+.5)*height
        for side,length in enumerate((dx,dy)):
            step=length/round(length/.34)
            start=-step*.5 if (i+side)%2 else 0
            while start < length-.001:
                a,b=max(start,0),min(start+step,length)
                w=b-a-.011
                t=(a+b)*.5
                p=(x-.014,y+t,z) if side else (x+t,y-.014,z)
                dims=(.042,w,height-.012) if side else (w,.042,height-.012)
                box(p,dims,'Fired clay %d'%rng.randrange(6),.005)
                start+=step
    box((x+dx/2,y+dy/2,top+.015),(dx+.079,dy+.079,.063),'Copper flashing',.011)


def trough(x,y,z,w,d,h,scale,mat='Patina'):
    box((x,y,z+h/2),(w,d,h),mat,.023)
    box((x,y,z+h-.029),(w+.025,d+.025,.046),mat,.009)
    box((x,y,z+h-.003),(w-.098,d-.098,.025),'Cedar mulch',.009)
    count=round(w/.145)
    for j in range(count):
        p=Vector((x+w*((j+.52)/count-.5),y+rand(-.22,.22)*d,z+h))
        tuft(p,scale*rand(.48,1.15),min(scale*.67,d*.42),47,choose([0,0,1,2]))


def alcove(floor,z):
    # A shallow library against the oak partition, seen through the side window.
    box((-.78,.91,z+1.27),(.14,5.7,2.54),wood)
    box((-1,1.94,z+.45),(.34,1.46,.7),oak,.016)
    for j in range(2 if floor==1 else 3):
        base=z+.8+j*.432
        box((-1,1.94,base),(.34,1.48,.05),oak)
        if (j+floor)%2:
            for k in range(6):
                h=rand(.18,.31)
                box((-1.04,1.31+k*.063,base+.025+h/2),(.21,.055,h),
                    choose(['748284','8a4e3d','Silk','5a6a64','Dark bronze']))
        else:
            column(-1,2.22,base+.023,.134,.216,'Patina',.067)
    box((-1.14,1.94,z+(1.205 if floor==1 else 1.636)),(.03,1.36,.018),'Strip')
    if floor==1:
        box((-.878,1.874,z+1.83),(.071,.808,.943),'Brass')
        box((-.927,1.874,z+1.83),(.033,.747,.882),'Linen')
        box((-.947,1.873,z+1.83),(.013,.593,.666),'Patina')
    box((-1.48,.52,z+.35),(.75,.81,.51),wood,.065)
    box((-1.47,.52,z+.64),(.78,.83,.13),'Linen',.055)
    box((-1.19,.55,z+.84),(.17,.61,.43),'Silk',.066).rotation_euler.y=.23
    column(-1.47,.53,z+1.88,.154,.19,'Warm milk glass',.109)
    column(-1.47,.53,z+2.07,.012,.4,trim)
    lamp('Reading nook',(-1.5,.81,z+1.77),58,.57)


def townhouse():
    group('09  •  Brick townhouse')
    box((1.41,1.02,.157),(7.78,6.98,.42),'Sand cast stone',.027)
    for i in range(4):
        box((1.41,-3.58+i*.334,.035+(i+.5)*.092),(5.32,.353,.095),'Limestone',.014)
        box((1.41,-3.741+i*.334,.063+i*.092),(5.19,.021,.019),'Strip',.004)
    brick_pier(4.56,-2.19,.59,6.41)
    brick_pier(-2.19,2.65,.54,1.57)
    for floor in range(3):
        z=.32+floor*2.64
        group('09  •  Storey')
        box((1.28,1.02,z),(6.84,6.3,.17),'Floor')
        box((1.28,4.13,z+1.27),(6.82,.15,2.62),oak)
        box((4.57,1.02,z+1.27),(.17,6.2,2.55),stone)
        box((1.28,1.02,z+2.51),(6.84,6.3,.14),'Silk')
        glazing_wall((-.68,-2.11),(4.55,-2.11),z+.08,2.44,5)
        glazing_wall((-2.08,-.69),(-2.08,2.65),z+.08,2.45,3)
        box((-1.42,-1.43,z+1.29),(1.41,1.48,2.56),wood)
        screen(-2.13,-2.15,z,1.47,2.56,True)
        screen(-2.10,-2.16,z,1.41,2.56)
        box((-2.244,-2.26,z+1.28),(.134,.144,2.56),'Copper flashing',.012)
        box((1.935,-2.14,z+2.561),(5.23,.277,.206),'Oiled chestnut')
        box((-2.106,.986,z+2.561),(.255,3.31,.206),'Oiled chestnut')
        box((-2.126,.986,z+.085),(.25,3.32,.048),'Copper flashing')
        if floor:
            box((2,-2.67,z-.01),(5.72,1.43,.18),'Sand cast stone',.022)
            rail(-.826,-3.342,z+.08,5.652,23)
            trough(3.9,-2.78,z+.086,1.29,.52,.38,.62)
            box((2,-2.715,z-.113),(5.54,1.19,.039),'Oiled chestnut')
            for x in (.32,2.62,4.33):
                column(x,-2.83,z-.145,.074,.018,'Warm milk glass')
                lamp('Balcony',(x,-2.83,z-.178),12,.57,'ffbd79',(x,-2.88,z-2.6))
        group('10  •  Interior')
        alcove(floor,z)
        # Give each storey a legible use. Keep the sight line through the glazing clear.
        if floor == 0:
            box((-.526,-2.178,z+1.07),(.045,.05,.72),'Brass',.012)
            for k in (-.27,.27):
                box((-.526,-2.144,z+1.07+k),(.033,.122,.037),'Brass')
            box((1.87,-.26,z+.87),(2.55,1.04,.11),oak,.045)
            for x in (.91,2.82):
                for y in (-.62,.08):
                    column(x,y,z+.12,.053,.72,trim)
            for x in (.94,1.84,2.74):
                for y in (-1.14,.62):
                    box((x,y,z+.46),(.51,.51,.1),wood,.038)
                    box((x,y+(.23 if y>0 else -.23),z+.73),(.51,.071,.52),wood,.032)
                    for dx in (-.2,.2):
                        for dy in (-.2,.2): column(x+dx,y+dy,z+.1,.024,.34,trim)
            for x in (1.18,2.56):
                rod((x,-.26,z+2.43),(x,-.26,z+1.83),.014,trim)
                column(x,-.26,z+1.67,.23,.19,'Light',.124)
            for j in range(7):
                box((-.23+j*.685,3.61,z+.49),(.666,.77,.81),'Patina',.017)
            box((1.82,3.6,z+.928),(4.81,.827,.086),stone,.021)
            box((1.82,3.735,z+1.929),(4.81,.545,.99),oak,.021)
            box((1.82,3.493,z+1.417),(4.64,.04,.044),'Strip')
            lamp('Worktop',(1.82,3.34,z+1.45),39,1.3,'ffca8f',(1.82,3.61,z+.93))
        elif floor == 1:
            sofa(1.43,-.35,z+.11,2.58)
            box((1.4,-.74,z+.104),(3.56,2.34,.032),'Linen',.015)
            column(1.5,-1.38,z+.12,.19,.36,trim)
            column(1.5,-1.38,z+.48,.41,.08,'Travertine')
            column(3.25,-.64,z+.1,.165,.038,'Brass')
            column(3.25,-.64,z+.1,.031,1.41,'Brass')
            column(3.25,-.64,z+1.44,.32,.38,'Light',.25)
            box((4.36,-.79,z+1.53),(.058,1.78,1.175),wood)
            box((4.319,-.79,z+1.53),(.041,1.663,1.061),'Linen')
            box((4.288,-.83,z+1.53),(.033,1.28,.786),'Patina')
        else:
            box((1.31,.32,z+.29),(2.51,2.25,.39),wood,.09)
            box((1.31,.28,z+.58),(2.46,2.26,.32),'Linen',.14)
            box((1.31,-.46,z+.77),(2.47,.92,.11),'Blue steel',.047)
            box((1.31,1.5,z+.76),(2.61,.145,1.36),oak,.052)
            for x in (.72,1.86): box((x,.94,z+.81),(.91,.48,.19),'Silk',.09)
            box((3.08,.57,z+.37),(.62,.62,.57),oak,.04)
            column(3.08,.57,z+.65,.073,.36,'Brass')
            column(3.08,.57,z+.96,.24,.26,'Light',.17)
            for j in range(6):
                box((4.246,-1.61+j*.428,z+1.273),(.414,.416,2.38),oak,.013)
                box((4.032,-1.456+j*.428,z+1.244),(.038,.033,.66),'Brass')
        lamp('Pendant',(2,-1,z+1.54),81,.63)
        lamp('Cove',(1.9,1.45,z+2.32),63,1.94,'ffd7a5',(2,1.41,z+.7))
        box((-1.4,-2.348,z+1.35),(.203,.092,.348),'Dark bronze',.021)
        for offset in (-.204,.204):
            box((-1.4,-2.348,z+1.35+offset),(.174,.075,.067),'Sconce',.014)
            lamp('Wall wash',(-1.4,-2.422,z+1.35+offset),2.4,.27,'ffc183',
                (-1.4,-2.315,z+1.35+offset*4.3))
        for j in range(5):
            box((-1.947,-.482+.082*j,z+1.29),(.14,.092,2.39),'Linen',.041)
        for j in range(9):
            box((4.394-.074*j,-1.99,z+1.28),(.087,.144,2.38),'Linen',.041)
    group('09  •  Planted cornice')
    box((1.441,.968,8.362),(7.59,6.794,.205),'Slate',.026)
    box((1.441,.968,8.43),(7.64,6.85,.066),'Copper flashing',.018)
    trough(1.45,-2.094,8.46,7.43,.557,.249,.374)
    photovoltaics(-.993,-.7,8.573,4,5,1.55)
    lamp('Pier light',(-2.74,3.47,.32),6,.6,'ffbf81',(-2.228,3.47,3.2))
    group('09  •  Courtyard')
    for x in [-2.2,5.05]:
        trough(x,-3.48,.038,1.85,2,.751,.62,'Sand cast stone')
        birch(Vector((x,-3.33,.79)),3.56 if x<0 else 4.3,1.46)
        for j in range(16):
            p=Vector((x+rand(-.65,.65),-4.26+rand(-.02,.46),.795))
            tuft(p,rand(.27,.58),.286,52,choose([0,1,2]))
        box((x,-4.488,.42),(1.11,.035,.101),'Dark bronze',.008)
        box((x,-4.51,.414),(1.029,.014,.046),'Sconce',.006)
        lamp('Courtyard',(x,-4.6,.39),9,.42)
        lamp('Canopy',(x,-3.92,.98),8,.27,'ffbc73',(x,-3.28,2.36))


# The upper street meets the road along the park at a T. Keep both footways
# continuous, including the edge of the wider landscape camera.
surface('Asphalt','454c58',.49,texture=('2e343e',(1.22,1.44,5),.013))
surface('Flamed granite','a8a8a1',.63,texture=('7b7d79',(8,8,4),.009))
surface('Pale flagstone','d1c3b3',.62,texture=('ae9d8d',(4,4,5),.01))
surface('Street marking','e5ddbf',.65,texture=('bdb692',(8,8,7),.006))
surface('Neighbour glass','5b6974',.25,.52,('34404e',(.8,1,2),.002))
surface('Drawn curtains','ce9c6d',.39,texture=('85644c',(4,8,.4),.003),glow=.47)
surface('Limewashed plaster','d1bcaa',.72,texture=('ad9985',(2,2,2),.012))
surface('Touring enamel','459c92',.24,.42)
surface('Rubber','241f1c',.79)
surface('Saddle leather','9b502b',.51)
# Lit from below at night, a clear pale vault by day.
vault = surface('Station glass','a3b8bb',.24,.3,glow=.24)
vault.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color('ffb469')


def city_bike():
    # Bake the fine spokes and wickerwork of the roadster at the first stand.
    group('10  •  City bicycle')
    origin=Vector((-4.244,-4.391,.035))
    angle=-.166
    along=Vector((cos(angle),sin(angle),0))
    across=Vector((-sin(angle),cos(angle),0))
    enamel='Touring enamel'
    def at(x,y,h):
        return origin+along*x+across*y+up*h
    def tube(a,b,r,m=enamel):
        rod(at(*a),at(*b),r,m,n=8)
    def ring(center,r,w,mat,depth=None,start=0,end=2*pi):
        vs,fs=[],[]
        for i in range(49):
            angle=start+i*(end-start)/48
            radial=along*cos(angle)+up*sin(angle)
            for j in range(8):
                t=pi*j/4
                vs.append(center+radial*(r+w*cos(t))+across*(depth or w)*sin(t))
                if i:
                    a=i*8+j
                    b=i*8+(j+1)%8
                    fs.append((a-8,b-8,b,a))
        mesh('Bicycle • '+mat,vs,fs,mat,True)
    for side in (-1,1):
        x=side*.541
        center=at(x,0,.354)
        ring(center,.325,.029,'Rubber')
        ring(center-across*.026,.315,.005,'be905f')
        ring(center,.295,.009,'Aluminium')
        ring(center,.374,.011,enamel,.039,.68 if side>0 else .18,2.85 if side>0 else 3.29)
        for i in range(16):
            a=i*pi/8
            tube((x,.032*(-1)**i,.354),(x+.294*cos(a),0,.354+.294*sin(a)),.003,'Aluminium')
        tube((x,-.067,.354),(x,.067,.354),.024,'Dark bronze')
    bb=(-.116,0,.294)
    seat=(-.269,0,.846)
    head=(.312,0,.858)
    fork=(.383,0,.657)
    tube(bb,seat,.024)
    tube(bb,fork,.026)
    tube((-.232,0,.716),(.328,0,.814),.022)
    tube(fork,head,.032)
    tube((-.116,-.074,.294),(-.116,.074,.294),.034,trim)
    tube((-.212,-.034,.295),(-.306,-.197,.004),.012,trim)
    tube((.383,-.054,.657),(.383,.054,.657),.024)
    for side in (-1,1):
        y=.048*side
        tube((-.541,y,.354),(-.252,.021*side,.769),.013)
        tube((-.541,y,.354),(-.116,y,.294),.015)
        tube((.541,y,.354),(.383,y,.657),.019)
        tube((-.541,y,.354),(-.667,y,.779),.009,trim)
        tube((-.758,y,.779),(-.298,y,.779),.012,trim)
        tube((.354,.222*side,1.09),(.354,0,1.052),.013,'Aluminium')
        tube((.354,.222*side,1.09),(.196,.288*side,1.088),.021,'Saddle leather')
        crank=-.116+.085*side
        height=.294-.127*side
        tube((-.116,.071*side,.294),(crank,.071*side,height),.013,trim)
        box(at(crank,.124*side,height),(.075,.117,.02),'Rubber',.006,angle)
        tube((.54,y,.354),(.53,y,.779),.011,trim)
    tube(head,(.263,0,1.033),.018,'Aluminium')
    tube((.263,0,1.033),(.354,0,1.052),.019,trim)
    tube(seat,(-.294,0,.927),.016,'Aluminium')
    ball(at(-.277,0,.939),(.141,.091,.04),'Saddle leather').rotation_euler.z=angle
    ring(at(-.116,-.061,.294),.099,.013,'Dark bronze')
    tube((-.541,-.06,.392),(-.116,-.06,.39),.017,trim)
    tube((-.541,-.06,.318),(-.116,-.06,.198),.007,trim)
    # Woven basket on the front carrier.
    tube((.334,0,.778),(.493,0,.778),.012,trim)
    box(at(.539,0,.773),(.274,.344,.027),'Dark bronze',.01,angle)
    for i in range(6):
        scale=.98+i*.054
        for side in (-1,1):
            box(at(.539,.153*scale*side,.799+i*.04),(.26*scale,.021,.034),oak,.007,angle)
            box(at(.539+.122*scale*side,0,.799+i*.04),(.022,.31*scale,.034),oak,.007,angle)
    for a in (-1,1):
        for b in (-1,1):
            tube((.539+.122*a,.152*b,.777),(.539+.156*a,.196*b,1.011),.011,wood)


def lantern(p,h,target=None):
    # Shielded, downward-facing opal lantern with a bronze skirt and a copper brim.
    def part(a,b,r,mat,tip=None):
        rod(p+up*a,p+up*b,r,mat,tip,24)
    part(0,.081,.137,'Dark bronze')
    part(.077,.35,.094,'Dark bronze',.074)
    part(.34,h-.29,.065,trim,.044)
    part(h-.37,h-.305,.085,'Copper flashing',.132)
    part(h-.31,h-.044,.122,'Warm milk glass',.171)
    part(h-.045,h+.017,.217,'Dark bronze',.219)
    part(h+.015,h+.088,.217,'Copper flashing',.072)
    lamp('Streetlight',p+up*(h-.329),49 if h<3 else 60,.52,'ffce89',
        p+up*.1 if target is None else target)


def footway(x,y,n,m,w=.83,d=.68,corner=0):
    # Let the bevels form the joints. A subpixel slot down to the asphalt
    # flickers as the camera passes the pavement and the cycle stands.
    for i in range(n):
        for j in range(m):
            if corner and j==0 and i==(0 if corner>0 else n-1): continue
            box((x+w*(i+.5),y+d*(j+.5),-.044),(w,d,.158),
                choose(['Pale flagstone','Pale flagstone','Sand cast stone','Sandstone']),.011,
                name='Footway slab')
    if corner:
        # The last flagstone and the adjoining granite kerb share a quarter ellipse.
        a=x+w if corner>0 else x+w*(n-1)
        def arc(j,offset,z):
            angle=pi*(j if corner>0 else 12-j)/24
            return a-corner*(w+offset)*cos(angle),y+d-(d+offset)*sin(angle),z
        mesh('Corner flagstone',[(a,y+d,.035)]+[arc(j,0,.035) for j in range(13)],
            [(0,i+1,i+2) for i in range(12)],'Pale flagstone')
        profile=[(0,-.11),(0,.036),(.013,.046),(.164,.046),(.18,.032),(.18,-.11)]
        grid_mesh('Kerb return',5,12,lambda i,j:arc(j,*profile[i]),'Pale flagstone')


crossing_x=-2.96


def crossing():
    # A shallow speed table carries the zebra crossing flush with both kerbs.
    center=crossing_x
    profile=[(-1.9,-.11),(-1.44,.033),(1.44,.033),(1.9,-.11)]
    grid_mesh('Raised crossing',3,1,lambda i,j:(center+profile[i][0],-12.1+5.41*j,profile[i][1]),'Asphalt')
    for i in range(6):
        box((center,-11.31+i*.767,.035),(2.14,.377,.006),'Street marking',.002)
    for y in (-12.52,-6.26):
        for j in range(5):
            box((center+(j-2)*.436,y,.045),(.428,.443,.019),'c89c64',.004)
        for x in (-4.39,-1.53):
            if x>-2 and y<-10: continue
            column(x,y,.034,.071,.63,'Dark bronze')
            column(x,y,.581,.073,.058,'Brass')
            column(x,y,.658,.074,.029,'Copper flashing',.059)


def block_paving(x, y, top, w, length, depth, mat):
    # Stop at the back gardens, just behind the line of pitched roofs.
    # A rectangular lot on this oblique street rises above the skyline.
    edge=22.53
    corners=[(x+w*i,y+length*j) for i,j in
             ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
    border=[]
    for (u,v),(a,b) in zip(corners,corners[1:]+corners[:1]):
        d=u*S+v*C-edge
        end=a*S+b*C-edge
        if d<=0:
            border.append((u,v))
        if d*end<0:
            t=d/(d-end)
            border.append((u+t*(a-u),v+t*(b-v)))
    n=len(border)
    verts=[(u,v,z) for z in (top-depth,top) for u,v in border]
    sides=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    mesh('Road bed' if mat=='Asphalt' else mat,verts,
         sides+[tuple(reversed(range(n))),tuple(range(n,2*n))],mat)


def crossing_walk():
    """Out to the park. The lead curves down to the little terrier's collar."""
    x,y=crossing_x-.466,-8.343
    f=Frame('Morning walk', C*x-S*y, S*x+C*y, .04, -54.)
    skin, hair, jacket, jeans, trainers='dda277','5b3527','dc8522','294059','f1ebd9'
    # Weight on the leading heel, rear foot just leaving the road.
    for side in (-1,1):
        s=.083*side
        rear=side<0
        toe=(-.216 if rear else .386,s,.061)
        heel=(-.368 if rear else .243,s,.11 if rear else .046)
        knee=(-.079 if rear else .211,s,.46)
        hip=(-.026,s,.866)
        f.tube(hip,knee,.088,jeans,.077,7)
        f.lump(*knee,.074,.08,.076,jeans,n=7)
        f.tube(knee,heel,.073,jeans,.052,7)
        f.tube(heel,toe,.059,trainers,.051,7)
        f.lump(*toe,.069,.052,.042,trainers,n=6)
    f.tube((-.031,0,.764),(.042,0,1.314),.203,jacket,.186,9)
    f.lump(.04,0,1.318,.167,.223,.129,jacket,n=9)
    f.lump(-.143,0,1.359,.121,.17,.106,'a94e20',n=7)
    f.tube((.056,0,1.322),(.063,0,1.51),.071,skin,n=7)
    f.lump(.077,0,1.569,.109,.107,.139,skin,n=8,bands=5)
    f.lump(.032,0,1.632,.128,.119,.114,hair,n=9,bands=4)
    f.lump(.191,0,1.56,.029,.025,.027,skin,n=5)
    f.lump(-.053,.037,1.726,.078,.068,.074,hair,n=7)
    f.lump(-.172,0,1.122,.126,.169,.229,'1c6461',n=8,bands=4)
    f.lump(-.241,0,1.068,.094,.162,.121,'1b5149',n=7)
    grip=(.319,.244,1.024)
    for side in (-1,1):
        shoulder=(.036,.161*side,1.321)
        elbow=(-.036,.212*side,1.103) if side>0 else (-.155,-.194,1.104)
        hand=grip if side>0 else (-.207,-.197,.847)
        f.tube(shoulder,elbow,.081,jacket,.068,7)
        f.lump(*elbow,.071,.067,.072,jacket,n=6)
        f.tube(elbow,hand,.069,jacket,.051,7)
        f.lump(*hand,.051,.054,.061,skin,n=6)
        f.tube((-.106,.127*side,1.34),(.143,.127*side,1.339),.022,'1c6461',n=5)
        f.tube((.143,.127*side,1.339),(.154,.094*side,1.121),.022,'1c6461',n=5)
    dog=f.child(1.164,.506,.0,-11.)
    dog.x*=1.147
    dog.d*=1.147
    dog.z=dog.z*1.147
    honey,fur='d2843a','703819'
    dog.lump(0,0,.31,.262,.106,.119,honey,n=9,bands=4)
    dog.lump(-.112,.001,.338,.164,.114,.109,fur,n=8,bands=4)
    dog.tube((.171,0,.315),(.23,0,.468),.092,honey,.083,7)
    dog.lump(.243,0,.487,.112,.093,.11,honey,n=8,bands=4)
    dog.lump(.346,0,.469,.087,.062,.048,'fff3d5',n=7)
    dog.lump(.415,0,.497,.027,.027,.022,'23242a',n=5)
    dog.tube((.203,0,.376),(.218,0,.414),.106,'b82227',n=7)
    dog.line([(-.205,0,.329),(-.344,0,.437),(-.413,0,.549)],.027,honey,5)
    for s in (-1,1):
        dog.lump(.213,s*.079,.526,.059,.041,.072,fur,n=6)
        dog.lump(.305,s*.057,.51,.014,.014,.017,'1b1612',n=5)
        for t in (-1,1):
            a=(.171*t,.063*s,.307)
            b=(.171*t+s*.047*t,.059*s,.149)
            c=(.171*t+s*.102*t,.063*s,.032)
            dog.tube(a,b,.041,honey,.033,5)
            dog.tube(b,c,.033,honey,.024,5)
            dog.lump(*c,.057,.032,.029,honey,n=5)
    f.line([grip,(.514,.318,.729),(.73,.351,.54),(.937,.388,.436),
            (1.191,.417,.448),(1.395,.461,.534)],.009,'b82227',5)


def streets():
    group('12  •  Streets')
    block_paving(0,10,-.11,80,52,.26,'Asphalt')
    block_paving(13.305,7,.021,37.39,25.66,.17,'Flamed granite')
    block_paving(-24.43,25.37,.021,27.14,62.4,.17,'Flamed granite')
    footway(-5.39,-6.51,45,6,corner=1)
    footway(-5.39,-2.43,4,15,.746,.91)
    footway(-37.42,-6.51,32,4,corner=-1)
    footway(-13.35,-3.79,3,15,.83,.91)
    footway(-37.365,-14.39,80,3,.865,.702)
    # Granite kerbs and an inset drain channel. Painted lines sit on the asphalt.
    for x in [-5.48,-10.77]:
        for i in range(16):
            box((x,-5.83+(i+.5)*1.52,-.041),(.177,1.52,.17),'Pale flagstone')
        box((x+(-.167 if x>-8 else .167),4.83,-.119),(.167,21.32,.03),'Flamed granite')
    for lo,hi,n,y in [(-37.42,-11.69,20,-6.601),(-4.56,31.96,28,-6.601),(-37.365,31.835,53,-12.19)]:
        width=(hi-lo)/n
        for i in range(n):
            box((lo+width*(i+.5),y,-.041),(width,.179,.17),'Pale flagstone')
        box(((lo+hi)/2,y+(.18 if y<-10 else -.18),-.119),(hi-lo,.192,.032),'Flamed granite')
    for i in range(8):
        box((-8.125,-2.16+2.59*i,-.109),(.096,1.22,.004),'Street marking',.002)
    for i in range(27):
        x=-37.24+2.57*i
        if x > -.85 or x < -11.25:
            box((x,-9.395,-.109),(1.22,.096,.004),'Street marking',.002)
    crossing()
    for x in (-10.512,-5.715):
        for j in range(3):
            box((x,-5.21+j*.754,-.108),(.137,.428,.006),'Street marking',.002)
    for x in (-12.57,.03,6.6):
        box((x,-6.93,-.104),(.611,.342,.018),'Dark bronze')
        for i in range(8):
            box((x+(i-3.5)*.071,-6.93,-.094),(.024,.321,.021),'Flamed granite')
    # Short cycle stands along the side of the planting bed, clear of the steps.
    for y in (-4.14,-3.32):
        for x in (-4.62,-3.89):
            column(x,y,.032,.032,.724,'Blue steel')
            column(x,y,.032,.079,.024,'Dark bronze')
        box((-4.255,y,.755),(.795,.066,.07),'Blue steel',.031)
    for x,y in [(-4.97,.77),(-11.37,-5.89),(8.47,-5.84),(-1.38,-13.28),(-20.4,-13.2)]:
        lantern(Vector((x,y,.035)),3.87)
    city_bike()
    crossing_walk()


def neighbour(x,y,h,finish):
    # Restrained windows and deep reveals keep the lit townhouse prominent.
    p=Vector((x,y,0))
    box(p+up*h*.5,(6.24,6,h),finish,.038)
    box(p+up*(h-.19),(6.39,6.13,.104),'Copper flashing',.02)
    box(p+up*(h-.07),(6.56,6.27,.158),'Slate',.024)
    for level in range(2):
        for j in range(4):
            for side in (False,True):
                normal=Vector((-1,0,0) if side else (0,-1,0))
                along=Vector((0,1,0) if side else (1,0,0))
                q=p+normal*(3.12 if side else 3)+along*((j-1.5)*1.441)+up*(level+.505)*h*.5
                def piece(a,z,w,d,height,m):
                    box(q+normal*a+up*z,(d,w,height) if side else (w,d,height),m)
                piece(.031,0,1.06,.087,h*.269,'Dark bronze')
                lit=(j+level+(2 if side else 0))%3==1
                piece(.079,0,.951,.016,h*.247,'Drawn curtains' if lit else 'Neighbour glass')
                piece(.096,0,.04,.052,h*.262,'Dark bronze')
                piece(.122,-h*.133,1.15,.244,.087,'Pale flagstone')
    for height in [.34,h*.5]:
        box(p+up*height,(6.37,6.14,.12),'Sand cast stone')
    for i in range(5):
        box(p+Vector(((i-2)*1.441,-3.05,h*.498)),(.133,.139,h-.49),wood,.015)


def tree_well(x,y):
    column(x,y,.03,.628,.113,'Sand cast stone',.62)
    column(x,y,.138,.562,.017,'Cedar mulch')
    for i in range(9):
        a=i*2*pi/9
        p=Vector((x+.334*cos(a),y+.334*sin(a),.154))
        tuft(p,rand(.145,.297),.211,30,1 if i%4==0 else 0)


def window_boxes():
    # Stagger the window boxes to keep both views into the rooms. A few
    # hanging stems break up the two long, straight lines of limestone.
    r=Random(871)
    for x,z,width in [(.18,3.04,1.78),(2.61,5.68,1.13),(4.05,5.68,1.36)]:
        box((x,-3.515,z+.716),(width,.304,.24),'Patina',.016)
        box((x,-3.515,z+.824),(width+.038,.35,.053),'Copper flashing')
        box((x,-3.515,z+.852),(width-.035,.271,.013),'Cedar mulch')
        for side in (-1,1):
            a=x+side*width*.341
            box((a,-3.47,z+.913),(.047,.347,.036),'Dark bronze')
            box((a,-3.63,z+.858),(.047,.033,.123),'Dark bronze')
        for i in range(round(width*25)):
            p=Vector((x+r.uniform(-.48,.48)*width,-3.581,z+.852))
            h=r.uniform(.174,.336)
            for j in range(10):
                angle=2.4*j
                tip=p+Vector((.17*cos(angle),.189*sin(angle),h*r.random()))
                tussock.leaf(p,tip,.062,angle+1.57,r.choice([0,1,2]),.107)
            if i%3:
                tip=p+Vector((.082*sin(i),-.097,h))
                for j in range(6):
                    angle=1.047*j
                    q=tip+Vector((.081*cos(angle),.081*sin(angle),.019))
                    tussock.leaf(tip,q,.042,angle+1.57,6 if z<4 else 4,.033)
            else:
                q=p+Vector((.037,-.146,.047))
                for j in range(r.randrange(3,13)):
                    end=q+Vector((.046*sin(j+i),-.013,-.066))
                    tussock.leaf(q,end,.044,.09,r.choice([0,1,2]),.017)
                    q=end


def flower_shop():
    """A folded sunshade and buckets of cut flowers on the sunny pavement."""
    x,y=10.69,-2.6
    f=Frame('Florist',C*x-S*y,S*x+C*y,.035,36)
    # End beside the doorway. Leave a gap between the canvas and the birch.
    awning=f.child(-1.37)
    cream,green='f7e4c2','235343'
    for k in range(9):
        u=(k-4)*.3
        m=green if k%2==0 else cream
        awning.face([(u-.15,0,2.72),(u-.15,-1.21,2.22),
                     (u+.15,-1.21,2.22),(u+.15,0,2.72)],m)
        awning.face([(u-.15,-1.21,2.22),(u-.15,-1.21,2.064),
                     (u,-1.21,2.021),(u+.15,-1.21,2.064),(u+.15,-1.21,2.22)],m)
    for sign in (-1,1):
        a=1.32*sign
        awning.tube((a,0,1.83),(a,-1.21,2.22),.027,'Dark bronze')
        awning.tube((a,0,2.72),(a,-1.21,2.22),.024,'Dark bronze')
    f.box(1.43,-.056,1.235,1.26,.132,2.39,green)
    f.box(1.43,-.143,1.389,1.048,.069,1.882,'Neighbour glass')
    f.box(1.02,-.21,1.036,.042,.093,.43,'Brass')
    for i in range(2):
        f.box(-1.37,-.36-i*.48,.35-i*.14,2.39,.48,.67-i*.28,wood)
        for j in range(6):
            q=f.child(-2.34+.384*j,-.36-i*.48,.685-i*.28)
            q.tube((0,0,0),(0,0,.314),.115,'Patina',.159,8)
            for k in range(7):
                p=(.147*sin(2.4*k),.147*cos(2.4*k),.48+.081*sin(k+j))
                q.tube((0,0,.25),p,.015,green,n=4)
                q.lump(*p,.078,.071,.076,('ea7a44','efb43b','d74353','f5d694')[(i+j)%4],n=5)
    f.light('Shopfront',(-1.35,-.42,2.27),21,.72,'ffca93',(-1.4,-.56,.73))


def corner_cafe():
    # The last shop stands a little back from the footway to make room
    # for a few small tables and olive-striped canvas awnings.
    x,y=22.419,-.169
    f=Frame('Corner café',C*x-S*y,S*x+C*y,.041,36.)
    green,cream,metal='33594b','e6d8ad','Dark bronze'
    f.box(0,0,1.744,7.2,3.12,3.478,'Clinker')
    f.box(0,0,3.392,7.39,3.289,.16,metal)
    f.box(0,0,3.519,7.661,3.47,.154,'Slate')
    f.box(0,0,3.441,7.601,3.45,.044,'Copper flashing')
    for side in (-1,1):
        wall=f.child(side*3.617,0,turn=90*side)
        wall.box(0,-.021,1.442,2.41,.118,2.176,green)
        for j in (-1,0,1):
            wall.box(j*.747,-.094,1.442,.673,.074,2.056,'Neighbour glass' if j else 'Drawn curtains')
            wall.box(j*.747,-.131,1.937,.707,.04,.081,metal)
        wall.box(0,-.127,.36,2.551,.227,.067,'Pale flagstone')
    for j in range(7):
        u=j*.959-2.877
        h=1.31 if j==3 else 1.456
        f.box(u,-1.601,h,.944,.131,4.97-2*h,green)
        f.box(u,-1.689,h,.813,.06,4.77-2*h,'Drawn curtains' if j%3 else 'Neighbour glass')
        f.box(u,-1.727,2.032,.87,.051,.079,green)
    f.box(.339,-1.764,1.08,.036,.066,.479,'Brass')
    for j in (-1,1):
        a=f.child(j*1.974,-1.776,2.57)
        for k in range(11):
            u=(k-5.5)*.267
            mat=cream if k%2 else green
            a.face([(u,0,0),(u,-.94,-.36),(u+.267,-.94,-.36),(u+.267,0,0)],mat)
            a.box(u+.133,-.939,-.433,.267,.02,.16,mat)
        for s in (-1,1):
            a.tube((s*1.426,0,-.691),(s*1.426,-.941,-.37),.021,metal,n=5)
    for i,u in enumerate((-2.358,1.446,3.11)):
        table=f.child(u,-3.636+i*.141,turn=9.*i-16.)
        table.tube((0,0,0),(0,0,.069),.24,metal,.11,8)
        table.tube((0,0,.055),(0,0,.727),.037,metal,n=6)
        table.tube((0,0,.716),(0,0,.783),.362,'Oiled chestnut',n=12)
        for sign in (-1,1):
            chair=table.child(0,.702*sign,turn=90*(1-sign))
            chair.box(0,0,.452,.417,.445,.048,'Oiled chestnut')
            for x in (-.174,.174):
                chair.tube((x,-.21,0),(x,-.15,.464),.018,metal,n=5)
                chair.tube((x,.219,0),(x,.191,.826),.018,metal,n=5)
            for z in (.672,.784):
                chair.box(0,.214,z,.436,.047,.084,green)
        table.tube((.122,0,.782),(.122,0,.904),.047,'Pearl',.059,7)
        table.tube((.122,0,.902),(.122,0,.909),.048,'Clinker',n=7)
    f.light('Café lantern', (0,-2.126,2.426), 38, .741, 'ffbc72', (0,-3.11,0))


def neighbourhood():
    group('12  •  Neighbourhood')
    rng.seed(143)
    corner_cafe()
    flower_shop()
    walls=[]
    for x,y,h,finish in [(-24.55,-.819,5.371,'Clinker'),
        (-16.93,-.34,6.41,'Limewashed plaster'),(10.69,.57,6.49,'Patina'),
        (-.88,11.87,5.34,'Limewashed plaster'),(6.72,10.53,4.88,'Clinker')]:
        neighbour(x,y,h,finish)
        walls.append((x,y,3.12,3))
    trees=[(-11.79,.54,15.55),(-12.56,-3.1,7.6),(-4.26,4.79,7.32),(-2.7,6.68,5.88),
           (6.78,-3.54,5.41),(10.32,-4.31,12.88),(6.51,4.7,7.22)]
    for x,y,h in trees:
        birch(Vector((x,y,.024)),h,1.65)
        if h>7:
            lamp('Birch light',(x-.78,y-.93,.29),15,.54,'ffcf94',(x,y,3.1))
    for x,y,_ in trees:
        tree_well(x,y)
    # Close the triangular gables and drop the rear roofline below the solar array.
    rng.seed(959)
    for i in range(10):
        # Leave room between the oblique gable roofs, including their eaves.
        x,d=(i-4.5)*5.95,rand(18.39,18.94)
        p=xyz(x,d,0)
        h=rand(3.38,4.39)
        finish=choose(['825142','a37c60','aaa192','78524b'])
        box(p+up*(h*.5),(3.92,4.8,h),finish,.028)
        walls.append((p.x,p.y,1.96,2.4))
        for a in (-1,1):
            roof=box(p+Vector((a*1.08,0,h+.48)),(2.49,5.04,.129),'Slate')
            roof.rotation_euler.y=a*.48
            mesh('Rendered gable',[p+Vector((x,a*2.4,h+z)) for x,z in
                [(a*1.96,0),(0,1.04),(-a*1.96,0)]],[(0,2,1)],finish)
        box(p+up*(h+1.053),(.141,5.13,.147),'Slate',.037)
        if abs(x)>5.54:
            box(p+Vector((.9,.91,h+.86)),(.38,.56,1.39),'Clinker')
            box(p+Vector((.9,.91,h+1.57)),(.49,.67,.11),'Slate')
        for n in range(2):
            z=(n+.51)*h*.5
            for j in range(3):
                for dx,dy,w,l in [(-1.24+j*1.24,-2.43,.7,.08),(-2,-1.51+j*1.53,.08,.84)]:
                    box(p+Vector((dx,dy,z)),(w,l,1.14),choose(['Neighbour glass','Slate','Drawn curtains']))
                    box(p+Vector((dx,dy,z-.61)),(w+.17,l+.16,.095),stone)
    for i in range(16):
        p=xyz(rand(-19,19),rand(9,14),.014)
        if any(abs(p.x-x)<w+.64 and abs(p.y-y)<l+.64 for x,y,w,l in walls): continue
        birch(p,rand(3.3,5.18),1.44)


    # Windbreak of hornbeams at the end of each back garden. The lower
    # hedge fills the intervals between the pitched roofs.
    hedge=Frame('Crown clusters • hornbeams')
    greens=('223e31','30522d','365c34','436748','607e42','779050')
    for i,green in enumerate(greens[1:]):
        foliage('Hornbeam leaf %d'%i,green)
    garden=Random(9173)
    for j in range(84):
        x=(j-42)*.852
        d=garden.uniform(21.86,22.37)
        h=garden.uniform(1.248,2.061)+.296*cos(x*.78)
        hedge.lump(x,d,.41*h,.771,.57,.57*h,greens[1],garden,7,4)
        for i in range(7):
            a=2.4*i
            hedge.lump(x+.491*cos(a),d+.371*sin(a),h*(.548+.063*i),
                       .462,.521,.419,greens[garden.randrange(1,5)],garden,6,3)
        if j%4==0:
            z=garden.uniform(2.458,4.568) if abs(x)>8.4 else garden.uniform(1.817,2.481)
            hedge.tube((x,d,0),(x,d,z),.148,'Saddle leather',.069,5)
            for i in range(9):
                a=2.4*i
                u,v=x+.822*cos(a),d+.601*sin(a)
                r=garden.uniform(.66,1.017)
                leafy_crown(hedge,(u,v,z+r*(i*.19-.816)),r,.937*r,garden,'Hornbeam',44)


surface('Park lawn','97a657',.82,texture=('354e24',(.39,.38,.45),.045))
surface('Rose aggregate','b38a75',.62,texture=('865f4e',(5,5,8),.009))
surface('Curb edging','e0cbb3',.63,texture=('bca48a',(4,4,3),.013))
surface('Self-binding gravel','c5ad86',.75,texture=('967d5d',(9,10,3),.008))

# The last bend meets the footway squarely in world space. All other distances
# follow the camera axes, including the verge width and the spacing of the lamps.
park_y=-14.39
entry_x=-17.85
end_d=entry_x*S+park_y*C
seats=[(-37,1),(-70,-1),(-91,1)]
seat_offset=2.9


def cycle_x(d):
    bend=3.55*sin(.108*d+.74)+.18*sin(.24*d+.45)
    t=max(0,min(1,(d+39)/15))
    return bend+((entry_x-S*d)/C-bend)*t*t*(3-2*t)


def slope(d):
    return (cycle_x(d+.01)-cycle_x(d-.01))*50


def lateral(x,d):
    return (x-cycle_x(d))/sqrt(1+slope(d)**2)


def path_point(d,t,z):
    s=slope(d)
    t/=sqrt(1+s*s)
    return xyz(cycle_x(d)+t,d-s*t,z)


seat_centres=[path_point(d,seat_offset*side,0) for d,side in seats]
spur_start,spur_end=-34.93,crossing_x*S+park_y*C


def footpath_x(d):
    # Smooth tangents at the crossing and the bench turnout.
    if d<-22:
        a,b,c,e=3.03,1.97,2.5,4.05
        t=(d-spur_start)/(-22-spur_start)
    else:
        a,b,c,e=4.05,5.08,8.15,crossing_x*C-park_y*S
        t=(d+22)/(spur_end+22)
    return (1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*e


def footpath_gap(x,d):
    return abs(x-footpath_x(d)) if spur_start-.7<d<spur_end+.7 else 20


def walking_route(i,j,edge=0):
    d=spur_start+(spur_end-spur_start)*j/98
    s=(footpath_x(d+.01)-footpath_x(d-.01))*50
    # Flare into the bench turnout on the left and meet the width of
    # the tactile paving at the crossing. Carry the edging round both.
    left = -.63-.324*max(0.,1-j/13)**2
    flare = .368*max(0.,(j-86)/12)**2
    right = edge > 0 if edge else i == 1
    offset = .63+flare if right else left-flare
    if edge:
        offset += edge*.083*i
    t=offset/sqrt(1+s*s)
    return xyz(footpath_x(d)+t,d-s*t,.046 if edge else .039)


def meadow(x,d):
    # Gentle banks rise away from the kerb. A flat border joins the sidewalk.
    verge=max(0,min(1,(abs(lateral(x,d))-2.45)*.32))
    verge*=max(0,min(1,(park_y+S*x-C*d)*.46))
    verge*=max(0,min(1,(footpath_gap(x,d)-1.03)*.92))
    for p in seat_centres:
        verge*=max(0,min(1,((p-xyz(x,d,0)).length-2.07)*.8))
    return xyz(x,d,.025+verge*(.19+.091*sin(.72*x-.33*d)+.108*cos(.71*x+.17*d)))


def bench(d,side):
    # Set a slatted bench on a small level turnout parallel to the cycleway.
    p=path_point(d,seat_offset*side,.046)
    angle=-yaw-atan2(slope(d),1)
    def part(t,a,z,w,l,h,m,b=.009):
        q=p+Vector((side*t*cos(angle)-a*sin(angle),side*t*sin(angle)+a*cos(angle),z))
        box(q,(w,l,h),m,b,angle)
    for i in range(4):
        part(0,(i-1.5)*.799,-.061,2.07,.785,.135,'Pale flagstone',.016)
    for y in (-.857,.857):
        part(.14,y,.044,.618,.112,.082,'Dark bronze')
        for dx in (-.117,.397):
            part(dx,y,.216,.066,.087,.36,'Dark bronze')
        part(.39,y,.606,.067,.084,.54,'Dark bronze')
        part(.14,y,.386,.698,.107,.069,'Dark bronze')
        part(-.087,y,.542,.039,.041,.228,'Dark bronze')
        part(.14,y,.653,.513,.072,.058,wood)
    for i in range(5):
        part(-.103+i*.123,0,.452,.106,2.13,.059,oak,.013)
    for i in range(3):
        part(.333,0,.583+i*.131,.06,2.13,.114,wood,.014)


def cycle_commute(d):
    # Follow the tangent of the bend, on the rider's right. The two pedals
    # are half a turn apart and the raised knee clears the low handlebars.
    p=path_point(d,-.88,.041)
    bike=Frame('Cycle commute',C*p.x-S*p.y,S*p.x+C*p.y,p.z,
               degrees(atan2(-1,-slope(d))))
    paint,steel,tyre='ecb54a','373332','222426'
    for side in (-1,1):
        x=.543*side
        points=[(x+.323*cos(i*pi/13),0,.352+.323*sin(i*pi/13)) for i in range(26)]
        bike.line(points+points[:1],.032,tyre,6)
        for i in range(0,26,2):
            bike.tube((x,0,.352),points[i],.006,'Aluminium',n=4)
        bike.tube((x,-.071,.352),(x,.071,.352),.031,steel,n=6)
        y=.055*side
        bike.line([(-.543,y,.352),(-.111,y,.298),(-.255,y,.791),(-.543,y,.352)],.019,paint)
        bike.tube((.543,y,.352),(.351,y,.752),.023,paint)
        bike.line([(-.543,y,.352),(-.72,y,.779),(-.275,y,.779)],.017,steel)
        bike.box(-.591,.153*side,.565,.37,.163,.388,'1b6664')
        bike.box(-.591,.153*side,.736,.384,.182,.086,'398c87')
        bike.box(-.779,.153*side,.51,.022,.115,.066,'f9c978')
    bike.line([(-.26,0,.855),(.322,0,.84),(.355,0,.693),(-.111,0,.298),(-.265,0,.89)],.028,paint)
    bike.line([(.351,0,.757),(.28,0,1.042),(.391,0,1.074)],.022,steel)
    bike.tube((.391,-.302,1.074),(.391,.302,1.074),.025,steel)
    bike.lump(-.253,0,.903,.148,.091,.056,'Saddle leather')
    bike.lump(.459,0,1.014,.064,.062,.063,'Warm milk glass')
    bike.light('Headlamp',(.555,0,1.014),9,.221,'ffe7b5',(2.17,0,.043))
    coat,trousers,skin='c53c28','24394a','b77a54'
    bike.lump(-.212,0,1.014,.152,.189,.162,trousers)
    bike.tube((-.213,0,1.02),(.081,0,1.451),.19,coat,.163,9)
    bike.lump(.065,0,1.432,.159,.222,.123,coat,n=8)
    bike.lump(-.076,0,1.446,.133,.171,.116,'992d22')
    bike.tube((.077,0,1.451),(.17,0,1.621),.081,skin)
    bike.lump(.181,0,1.648,.129,.119,.153,skin,n=9,bands=5)
    bike.lump(.117,0,1.681,.121,.134,.114,'482922')
    bike.lump(.183,0,1.753,.173,.156,.116,'fff1d6',n=9,bands=5)
    bike.lump(.293,0,1.72,.105,.144,.023,'2a3633')
    for side in (-1,1):
        pedal=(-.111+.119*side,.129*side,.298-.128*side)
        knee=(.072-.098*side,.145*side,.701-.123*side)
        ankle=(pedal[0]-.083,pedal[1],pedal[2]+.076)
        bike.tube((-.111,.067*side,.298),pedal,.02,steel)
        bike.tube((-.211,.089*side,1.021),knee,.098,trousers,.073)
        bike.tube(knee,ankle,.074,trousers,.05)
        bike.lump(*knee,.08,.075,.073,trousers)
        bike.lump(pedal[0]-.018,pedal[1],pedal[2]+.049,.124,.069,.057,'eee5cb')
        elbow=(.161,.256*side,1.195)
        grip=(.39,.244*side,1.088)
        bike.tube((.07,.157*side,1.43),elbow,.082,coat,.064)
        bike.tube(elbow,grip,.067,coat,.045)
        bike.lump(*elbow,.067,.069,.071,coat)
        bike.lump(*grip,.065,.059,.054,skin)


def promenade():
    group('12  •  Promenade')
    def lawn(i,j):
        x=i*.25-25
        return meadow(x,-121+((park_y+S*x)/C+121)*j/424)
    grid_mesh('Continuous park',200,424,lawn,'Park lawn')
    grid_mesh('Footpath to crossing',1,98,walking_route,'Self-binding gravel')
    for side in (-1,1):
        grid_mesh('Gravel edging',1,98,lambda i,j:walking_route(i,j,side),'Curb edging')
    def ribbon(name,left,right,height,mat,start=-119,end=end_d,count=520):
        grid_mesh(name,1,count,lambda i,j:path_point(start+(end-start)*j/count,
            right if i else left,height),mat)
    ribbon('Cycleway',-1.73,1.73,.041,'Rose aggregate')
    for side in (-1,1):
        a,b=sorted([side*1.726,side*1.916])
        ribbon('Stone edging',a,b,.044,'Curb edging')
        a,b=sorted([side*1.675,side*1.73])
        ribbon('Inset gutter',a,b,.043,'Flamed granite')
    d=-118.45
    while d<end_d-1.9:
        step=1/sqrt(1+slope(d)**2)
        ribbon('Divider',-.043,.043,.043,'Street marking',d,d+.83*step,5)
        d+=1.91*step
    for d,side in seats:
        bench(d,side)
    cycle_commute(-30.4)
    finish()
    for d,side in [(-28,-1),(-41,-1),(-50,1),(-66,-1),(-75,-1),(-86,1),(-98,1),(-108,-1),(-118,1)]:
        lantern(path_point(d,2.4*side,.022),2.73,path_point(d,.37*side,.048))


def plant_park():
    group('12  •  Birch groves')
    rng.seed(302)
    # Keep the centre and the crossing open, with taller trees framing the two bends.
    for x,d,h in [(-9.33,-27,5.5),(-8.4,-31,4.55),(-10.52,-30.5,6.3),(-6.18,-39,3.7),
        (6.3,-22,4.1),(8.48,-19,4.4),(10.3,-24.2,6.78),(7.67,-29.5,4.6),
        (-10.3,-48,6.72),(-7.89,-51.4,4.74),(10.45,-52.2,5.78),
        (-10.93,-69.6,5.62),(9.61,-73.61,6.15),(8.1,-70.41,3.9),
        (-9.73,-89.8,5.87),(9.64,-97.2,6.37),(10.86,-99,5.72),
        (-10.77,-108,5.18),(-8.94,-111,4.03)]:
        birch(meadow(x,d),h,1.62)
    def clear_of_paving(x,d,margin):
        if -S*x+C*d>park_y-margin or abs(lateral(x,d))<2.14+margin: return False
        if footpath_gap(x,d)<.87+margin: return False
        return all((p-xyz(x,d,0)).length>2.04+margin for p in seat_centres)
    def grasses(x,d):
        if not clear_of_paving(x,d,.48): return
        gap=abs(lateral(x,d))
        # Low grasses at the curb, then drifts of taller flowers among open lawns.
        wave=sin(.98*x+.37*d)+.81*sin(1.62*x-.24*d)+.69*cos(.61*d-.58*x)
        if wave<-.86: return
        h=min(.94,gap-2.18)*(.41+.126*wave)*rand(.65,1.23)
        r=min(.79,(gap-2.11)*.76)*rand(.54,1.03)
        flower=0
        if wave>.54 and rand(0,1)>.29:
            flower=1 if sin(.74*x-.26*d)>.12 else 2
        tuft(meadow(x,d)-up*.029,h,r,36,flower)
    def plantain(x,d,h):
        if not clear_of_paving(x,d,.46): return
        p=meadow(x,d)-up*.022
        for i in range(21):
            a=2.39*i+.5*sin(d)
            side=Vector((cos(a),sin(a),0))
            f=rand(.27,1.21)
            tip=p+side*h*f+up*h*(1.1-f*.75)
            leaves.leaf(p,tip,h*rand(.083,.194),a+1.571,choose([0,2,2,4,1]),h*.34)
    def groundcover(limit,near,far):
        # Fine leaves soften the lawn. Larger rosettes gather in the sheltered banks.
        for i in range(25400):
            x,d=rand(-limit,limit),rand(near,far)
            if not clear_of_paving(x,d,.14): continue
            p=meadow(x,d)-up*.015
            a=rand(0,6.28)
            tip=p+Vector((.075*cos(a),.075*sin(a),rand(.05,.14)))
            tussock.leaf(p,tip,.016,a+1.57,choose([0,1,2,2,3]),.028)
        for i in range(105):
            x,d=rand(-limit,limit),rand(near,far)
            for j in range(10):
                plantain(x+rand(-.97,.97),d+rand(-.81,.81),rand(.26,.45))
        for y,side in seats:
            for j in range(23):
                p=path_point(y+rand(-1.92,1.92),side*rand(4.83,5.68),0)
                plantain(C*p.x-S*p.y,S*p.x+C*p.y,rand(.27,.51))
    rng.seed(703)
    for i in range(3350):
        grasses(rand(-11.45,11.45),rand(-115,-11))
    groundcover(11.2,-115,-10)
    flower_borders(clear_of_paving)
    # The two paintings share a 3D model. Even the outermost birches
    # cast shadows and reach into the portrait camera at the corners.
    rng.seed(384)
    for side in (-1,1):
        for i in range(10):
            x=side*rand(12.25,18.54)
            birch(meadow(x,rand(-69,(park_y+S*x)/C-1.56)),rand(4.6,7.85),1.51)
        for i in range(793):
            grasses(side*rand(11.45,18.7),rand(-74,-4))
    for x,y,h in [(-22.43,-3.68,9.34),(-18.47,-5.41,6.63),(14.53,-4.83,9.35),(17.47,-3.8,11.6)]:
        birch(Vector((x,y,.028)),h,1.47)
        tree_well(x,y)


def flower_borders(clear):
    # Interleaved drifts of coneflowers and golden daisies. Use the same
    # moving layer as the grasses so their heads follow the stems in wind.
    r=Random(317)
    for d,side,length in [(-27,1,3.4),(-32,-1,3.1),(-40,1,4.8),(-46,-1,5.7),
                          (-56,1,4),(-65,-1,4.5),(-81,1,5.1)]:
        for j in range(159):
            a=r.uniform(-1,1)
            b=2.68+(1-a*a)*r.uniform(.18,1.68)+.32*sin(a*4+d)
            p=path_point(d+a*length,side*b,0)
            x,y=C*p.x-S*p.y,S*p.x+C*p.y
            if not clear(x,y,.22):
                continue
            root=meadow(x,y)-up*.025
            h=r.uniform(.27,.52)+.11*(b-2.68)
            for i in range(7):
                angle=i*2.4+b
                ray=Vector((cos(angle),sin(angle),0))
                tip=root+ray*r.uniform(.14,.31)+up*r.uniform(.27,.72)*h
                tussock.leaf(root,tip,r.uniform(.028,.062),angle+1.57,r.choice([0,1,2]),.116)
            for i in range(3):
                tip=root+Vector((r.uniform(-.23,.23),r.uniform(-.22,.22),h*r.uniform(.85,1.27)))
                tussock.leaf(root,tip,.011,.32,2)
                col=r.choice((6,7,8) if sin(a*6+d+b*.74)>.0 else (4,5,5))
                for k in range(5):
                    t=k*1.257+b
                    end=tip+Vector((cos(t)*.076,sin(t)*.076,-.017))
                    tussock.leaf(tip,end,.033,t+1.57,col,.023)


def city():
    townhouse()
    window_boxes()
    streets()
    neighbourhood()
    finish()


def city_park():
    promenade()
    plant_park()


city()
# Keep the planted parapet, balconies and front steps separate from the
# lawns. The 3D packer attaches each planter to its floor.
tussock.flush('Sedum & catmint • terrace boxes')
city_park()


# The town behind the back gardens. It climbs the frame towards wooded slopes, which take
# the place of the three nearest painted ridges. The two mountains stand a little higher
# than before, or the roofs would hide them.
sight = bd.Lens()
bpy.context.view_layer.update()
for i in range(5):
    ridge = sc.objects[f'Valley {i}']
    if i > 1:
        bpy.data.objects.remove(ridge)
        continue
    # One metre of the picture, upwards, at the distance of this ridge.
    rise = ridge.matrix_world.to_3x3().inverted() @ xyz(0,sight.s,sight.c)
    rise *= (focus+71-8*i)*320/(focus+84)/focus
    for v in ridge.data.vertices:
        p = ridge.matrix_world @ v.co
        u,top = sight.see(C*p.x-S*p.y,S*p.x+C*p.y,p.z)
        if top < .388:
            # The low sun keeps its notch in the skyline.
            v.co += rise*(.28*(1-exp(-((u-4.9)/1.9)**2))*(.388-top)*sight.rise)
        elif i and v.index%12 == 11:
            # The last tab looks past the edge of the park, below the old foot of the ridge.
            v.co -= rise*6
town = bd.City('Old town',1908,start=23.4,near=24.,far=80.,level=-.15,top=.3885,turn=.42,shrink=.27,
               cell=(11.5,8.6),storey=1.,pitch=.8,street=.8,haze=(.03,.42))


def tram_car():
    """An articulated tram, seen from the front."""
    b = city_parts()
    red,cream = 'c23f2c','eadfc6'
    for k in range(3):
        y = 2.45*k
        b.block(0,y,.42,.84,2.3,.42,red)
        b.block(0,y,.78,.86,2.32,.34,'smoke')
        b.block(0,y,.98,.84,2.3,.08,cream)
        b.block(0,y,1.06,.76,2.24,.1,red)
        b.block(0,y+.3,1.15,.44,.9,.12,'6a6f74')
        for s in (-1,1):
            for j in range(3):
                b.block(s*.432,y+(j-1)*.72,.79,.012,.56,.26,'honey')
        if k:
            b.block(0,y-1.22,.7,.7,.2,.7,'3a3d44')
    b.block(0,-1.17,.82,.7,.03,.34,'honey')
    b.block(0,-1.17,1.06,.46,.03,.1,bd._spark('ffd79a',3.))
    for s in (-1,1):
        b.block(s*.27,-1.18,.36,.12,.03,.09,bd._spark('fff0d0',4.))
    b.tube((-.02,1.,1.1),(.02,1.7,1.52),.02,'3a3d44',n=4)
    return b


def tramway(points,width):
    """The avenue in line with the gap beside the house, with masts, wires and two trams."""
    town.avenue(points,width,lamps=False)
    way = bd._walk(points,1.)
    b = city_parts()
    last = None
    for i,(x,d,u,v) in enumerate(way):
        k = town.size(d)
        def at(s,z):
            return x+v*s*width*k,d-u*s*width*k,town.ground(x,d)+z*town.storey*k
        if i%6 == 0 and d>town.near+2.:
            for s in (-1,1):
                b.tube(at(.3*s,0.),at(.3*s,2.5),.04*k,'39424a',.025*k,n=5)
            b.tube(at(-.3,2.4),at(.3,2.4),.018*k,'39424a',n=3)
            if i%12 == 0:
                b.block(*at(0.,2.32),.13*k,.13*k,.08*k,bd._spark('ffb765',4.))
            here = [at(.13*s,2.2) for s in (-1,1)]
            if last:
                for p,q in zip(last,here):
                    b.tube(p,q,.018*k,'39424a',n=3)
            last = here
    bd.put(b,'Tram wires',0.,0.,0.,haze=.25)
    for t,s in ((.5,.13),(.8,-.13)):
        x,d,u,v = way[int(t*len(way))]
        k = town.size(d)
        bd.put(tram_car(),'Tram',x+v*s*width*k,d-u*s*width*k,town.ground(x,d)+.1*k,atan2(v,u)-pi/2,
               haze=town.air(d),scale=1.3*k)


def station(w,l,h):
    """A train shed: iron ribs and glass between brick ends, with a clock over the forecourt."""
    b = city_parts()
    glass,iron,wall = 'Station glass','4d5c5e','a85f45'
    eave,n = .3*h,14
    arc = [(.5*w*cos(pi*k/n),eave+(h-eave)*sin(pi*k/n)) for k in range(n+1)]
    for k in range(n):
        (x,z),(p,q) = arc[k],arc[k+1]
        b.face([(x,-.5*l,z),(x,.5*l,z),(p,.5*l,q),(p,-.5*l,q)],glass)
    for j in range(11):
        y = (j/10-.5)*l
        for (x,z),(p,q) in zip(arc,arc[1:]):
            b.add([(1.012*x,y-.05,1.012*z),(1.012*x,y+.05,1.012*z),(1.012*p,y+.05,1.012*q),(1.012*p,y-.05,1.012*q)],
                  [(0,1,2,3)],iron)
    for k in range(3,n-2,2):
        x,z = arc[k]
        b.tube((1.01*x,-.5*l,1.01*z),(1.01*x,.5*l,1.01*z),.028,iron,n=4)
    b.block(0,0,h+.05,.05*w,.94*l,.14,iron)
    b.block(0,0,h+.14,.08*w,.96*l,.04,'8fa3a5')
    for y,f in ((-.5*l,1),(.5*l,-1)):
        b.face([(x,y-.02*f,z) for x,z in ([(-.5*w,0.),(.5*w,0.)]+arc)][::f],wall)
        b.face([(.84*x,y-.05*f,eave+.84*(z-eave)) for x,z in arc][::f],'honey')
        for k in range(1,n):
            x,z = arc[k]
            b.tube((0,y-.07*f,eave),(.84*x,y-.07*f,eave+.84*(z-eave)),.03,iron,n=3)
        for r in (.3,.56):
            for (x,z),(p,q) in zip(arc,arc[1:]):
                b.tube((r*x,y-.07*f,eave+r*(z-eave)),(r*p,y-.07*f,eave+r*(q-eave)),.03,iron,n=3)
        b.block(0,y-.08*f,.93*eave,w,.12,.14*eave,'e3d6bd')
    for s in (-1,1):
        b.block(s*.5*w,0,.5*eave,.16,l,eave,wall)
        b.block(s*.54*w,-.5*l,.28*h,.1*w,.1*w,.56*h,wall)
        b.block(s*.54*w,-.5*l,.57*h,.13*w,.13*w,.05*h,'e3d6bd')
    return b


tiles = '9c5540','7f4638','61626e','875046','6f5a55','a4614a'


def skyline():
    group('13  •  Town')
    tramway([town.spot(u,top) for u,top in ((-4.05,.47),(-4.1,.44),(-4.2,.42),(-4.2,.407),(-4.3,.398),(-4.6,.391))],2.5)
    x,d = town.spot(4.5,.432)
    town.put(station(5.,8.5,2.9),x,d+1.5,.36,name='Station',flood=.08)
    town.put(bd.church(6.2,1,wall='brick',roof='slate',cap='copper',head='spire',nave=.66,slim=1.02),
             *town.spot(-5.95,.4235),.5,name='Town church',flood=.2)
    town.put(bd.tower(4.7,1.1,wall='b87558',head='tent',cap='slate',top=1.42,sides=12,share=.66,clock=False),
             *town.spot(-1.75,.413),.2,name='Water tower',flood=.16)
    for u,h,w,style,crown,tone in ((-.1,3.,1.05,'stone','flat','c9b59a'),(.95,4.7,1.,'glass','slope',None),
                                   (1.95,3.7,1.15,'ribbon','flat',None),(3.05,4.3,.95,'glass','mast','7f8f9c')):
        x,d = town.spot(u,.3955-.0012*h)
        town.put(bd.skyscraper(h,w,style=style,crown=crown,tone=tone,storey=.26,pitch=.2),x,d,town.turn,
                 name='Tower block')
    town.put(bd.tower(6.4,1.2,wall='sandstone',head='helm',cap='copper',storeys=4),*town.spot(-13.4,.429),.3,
             name='Town hall',flood=.4)
    town.put(bd.chimney(5.2,tone='a4614a',bands=None),*town.spot(-16.6,.415),name='Brewery chimney')
    town.put(bd.domed(4.6,cap='copper',wall='cream',wings=1.2),*town.spot(16.8,.418),.3,name='Museum',flood=.35)

    def district(x,d):
        r,t = town.rng.random(),(d-town.near)/town.length
        if t<.45:
            return 'park' if r<.08 else 'old'
        if t<.75:
            return 'park' if r<.12 else 'old' if r<.4 else 'quarter'
        return 'villas' if r<.55 else 'park' if r<.75 else 'quarter'

    town.fill(district,walls=('cba98a','b98468','d9c6a8','a5694f','c7b39a','b7a18e','e0cfb4'),
              roofs=tiles,roof=('gable','hip','mansard','gable'),
              floors=(2,3,3),trees=('3f5c3c','56743f','34513a','6d8446'),leafy=.4,lit=.52,lamps=0,glow=.6,apron=.5)
    # Roof windows for the dark mass of tiles.
    for ob in sc.objects:
        if ob.name.startswith('Old town • blocks'):
            f = .8**(int(ob.name.split()[-1])-1)
            for slot in ob.material_slots:
                tone = slot.material.name.split()[2]
                if tone in tiles:
                    slot.material = bd.facade(tone,town.pitch*f,.62*town.storey*f,pane=(.3,.42),frame=bd._shade(tone,.62),
                                              lit=.34,glow=1.1,haze=town.haze,sky=town.sky)
    town.stats()


def slopes():
    """Wooded hills with villas between the last streets and the mountains."""
    hill = bd.hills('Slopes',[(-31,1.2),(-25,1.6),(-20,1.35),(-15.6,1.75),(-12,1.42),(-9,1.05),(-6,.8),(-2.6,.62),(1,.6),(3.6,.9),
                    (6.4,1.42),(9,1.76),(12.4,1.5),(15.6,1.72),(19.4,1.36),(25,1.62),(31,1.3)],d=94.,foot=.392,haze=.42,
                    canopy=.12,seed=23,lights=0,woods=('3d5347','5f7550'))
    r = Random(61)
    quarters = [(u+r.uniform(-.8,.8),r.uniform(.2,.56)) for u in (-23.,-19.6,-16.8,-13.6,-10.4,-7.6,5.6,8.6,11.6,15.,18.6,22.)]
    for i in range(64):
        u,t = quarters[i%len(quarters)]
        x,d,z = hill.slope(u+r.gauss(0,.7),min(.74,max(.07,t+r.gauss(0,.13))))
        b = city_parts()
        w,l,h = r.uniform(.3,.56),r.uniform(.3,.4),r.uniform(.17,.29)
        b.block(0,0,.5*h-.2,w,l,h+.4,r.choice(('d6c3a4','c39d7a','b98a72','dccfb8')))
        frieze(b,0,0,[(h,1.26*w,1.3*l),(h+.23,.5*w,.02)],r.choice(('8f4d3a','7a4b3c','a05a41','5d5f6b')))
        n = 3 if w>.44 else 2
        for j in range(n):
            bd._pane(b,0,0,0,.5*l+.01,(j-.5*(n-1))*.27*w,.3*h,.13*w,.44*h,'honey' if r.random()<.45 else 'smoke')
        # Bushes in front, where the walls meet the slope.
        for j in range(4):
            q = r.uniform(.15,.22)
            lathe(b,(j-1.5)*.42*w+r.uniform(-.05,.05),-.5*l-.6*q,[(-.5,.04),(-.43,.7*q),(-.27,q),(-.1,.8*q),(-.01,.1*q)],
                  r.choice(('2b4030','34493a','3b5238')),8)
        bd.put(b,'Villa',x,d-.1,z-.03,r.uniform(-.5,.5),haze=.44,paint=True)


skyline()
slopes()
