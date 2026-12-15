"""Brick townhouse and cycle park. Built with the shared helpers in landscapes.py."""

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
                box(p,dims,mat,r).rotation_euler.x=angle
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
    for i in range(n):
        for j in range(m):
            if corner and j==0 and i==(0 if corner>0 else n-1): continue
            box((x+w*(i+.5),y+d*(j+.5),-.044),(w-.011,d-.011,.158),
                choose(['Pale flagstone','Pale flagstone','Sand cast stone','Sandstone']),.008)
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


def streets():
    group('12  •  Streets')
    box((0,10,-.24),(80,52,.26),'Asphalt')
    box((10,7,-.064),(30.78,25.66,.17),'Flamed granite')
    box((-23,7,-.064),(24.28,25.66,.17),'Flamed granite')
    footway(-5.39,-6.51,28,6,corner=1)
    footway(-5.39,-2.43,4,15,.746,.91)
    footway(-25.8,-6.51,18,4,corner=-1)
    footway(-13.35,-3.79,3,15,.83,.91)
    footway(-33.04,-14.39,60,3,.865,.702)
    # Granite kerbs and an inset drain channel. Painted lines sit on the asphalt.
    for x in [-5.48,-10.77]:
        for i in range(16):
            box((x,-5.83+(i+.5)*1.52,-.041),(.177,1.512,.17),'Pale flagstone')
        box((x+(-.167 if x>-8 else .167),4.83,-.119),(.167,21.32,.03),'Flamed granite')
    for lo,hi,n,y in [(-33,-11.69,16,-6.601),(-4.56,19,18,-6.601),(-33,19,40,-12.19)]:
        width=(hi-lo)/n
        for i in range(n):
            box((lo+width*(i+.5),y,-.041),(width-.011,.179,.17),'Pale flagstone')
        box(((lo+hi)/2,y+(.18 if y<-10 else -.18),-.119),(hi-lo,.192,.032),'Flamed granite')
    for i in range(8):
        box((-8.125,-2.16+2.59*i,-.109),(.096,1.22,.004),'Street marking',.002)
    for i in range(22):
        x=-32.1+2.57*i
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


def neighbourhood():
    group('12  •  Neighbourhood')
    rng.seed(143)
    walls=[]
    for x,y,h,finish in [(-16.93,-.34,6.41,'Limewashed plaster'),(10.69,.57,6.49,'Patina'),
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
        x,d=i*4.42-19.8,rand(17,20)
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


surface('Park lawn','849e51',.82,texture=('42572d',(.67,.56,.54),.039))
surface('Rose aggregate','bd8971',.62,texture=('905d4a',(5,5,8),.009))
surface('Curb edging','e0cbb3',.63,texture=('bca48a',(4,4,3),.013))
surface('Self-binding gravel','c5ad86',.75,texture=('967d5d',(9,10,3),.008))

# The last bend meets the footway squarely in world space. All other distances
# follow the camera axes, including the verge width and the spacing of the lamps.
park_y=-14.39
entry_x=-17.85
end_d=entry_x*S+park_y*C
seats=[(-37,1),(-61,-1),(-91,1)]


def cycle_x(d):
    bend=3.86*sin(.108*d+.74)+.23*sin(.24*d+.45)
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


seat_centres=[path_point(d,3.03*side,0) for d,side in seats]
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


def walking_route(i,j):
    d=spur_start+(spur_end-spur_start)*j/98
    s=(footpath_x(d+.01)-footpath_x(d-.01))*50
    t=(i-.5)*1.26/sqrt(1+s*s)
    return xyz(footpath_x(d)+t,d-s*t,.039)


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
    p=path_point(d,3.03*side,.046)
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


def promenade():
    group('12  •  Promenade')
    def lawn(i,j):
        x=i*.25-20
        return meadow(x,-121+((park_y+S*x)/C+121)*j/424)
    grid_mesh('Continuous park',160,424,lawn,'Park lawn')
    grid_mesh('Footpath to crossing',1,98,walking_route,'Self-binding gravel')
    def ribbon(name,left,right,height,mat,start=-119,end=end_d,count=520):
        grid_mesh(name,1,count,lambda i,j:path_point(start+(end-start)*j/count,
            right if i else left,height),mat)
    ribbon('Cycleway',-1.89,1.89,.041,'Rose aggregate')
    for side in (-1,1):
        a,b=sorted([side*1.886,side*2.076])
        ribbon('Stone edging',a,b,.044,'Curb edging')
        a,b=sorted([side*1.835,side*1.89])
        ribbon('Inset gutter',a,b,.043,'Flamed granite')
    d=-118.45
    while d<end_d-1.9:
        step=1/sqrt(1+slope(d)**2)
        ribbon('Divider',-.043,.043,.043,'Street marking',d,d+.83*step,5)
        d+=1.91*step
    for d,side in seats:
        bench(d,side)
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
    if 'wide' in args:
        rng.seed(384)
        for side in (-1,1):
            for i in range(10):
                x=side*rand(12.25,18.54)
                birch(meadow(x,rand(-69,(park_y+S*x)/C-1.56)),rand(4.6,7.85),1.51)
            for i in range(793):
                grasses(side*rand(11.45,18.7),rand(-74,-4))
        for x,y,h in [(-20.2,-3.8,9.9),(-19.8,-4.43,7.4),(14.13,-4.3,9.51),(15.75,-3.8,13.4)]:
            birch(Vector((x,y,.028)),h,1.47)


def city():
    townhouse()
    streets()
    neighbourhood()


def city_park():
    promenade()
    plant_park()


city()
city_park()
