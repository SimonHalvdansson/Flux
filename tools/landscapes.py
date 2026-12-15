"""Alternative Flux landscapes using the camera, sky, light timeline and planting in hillside.py.
Preview: blender -b --factory-startup -P tools/landscapes.py -- 1140 16 city
Export:  blender -b --factory-startup -P tools/landscapes.py -- 1872 34 hydro export
Names: city, hydro, beacon, wind. Use pack_hillside.ps1 to encode the mobile files.
"""
from pathlib import Path
import sys
import runpy
from math import sqrt, sin, cos, pi, atan2
import bpy
from mathutils import Vector, Matrix

sys.path.insert(0, str(Path(__file__).parent))
from hillside import (sc, args, group, mesh, material, box, rod, rock, lamp, column, ball,
    surface, glazing, glazing_wall, screen, wood, trim, oak, stone, frames, up, sofa, Batch,
    far_mesh, back, xyz, yaw, C, S, pine, birch, tuft, needles, leaves, tussock,
    atmosphere, grid_mesh, rng, choose, rand)

name = args[2]
out = Path(__file__).resolve().parents[1] / 'build' / 'mobile' / name
if 'wide' in args: out = out / 'wide'
out.mkdir(exist_ok=True, parents=True)
sc['landscape'] = name
rng.seed(337)
surface('Slate','4b5562',.36,.45,('1e2939',(2,5,9),.012))
surface('Mortar','bd9778',texture=('644e38',(16,8,8),.023))
surface('Basalt','425060',texture=('232937',(3,4,6),.09))
surface('Concrete','c7beab',texture=('666864',(4,3,.65),.039))
surface('Clinker','c36843',texture=('742f23',(2,3,5),.03))
surface('Oxide','b22f21',texture=('7b150f',(3,2,1),.018))
surface('Pearl','fff5df',texture=('afa99c',(3,4,2),.018))
surface('Fjord','277188',.084,.53,('0c3040',(.97,7.8,1),.089))
surface('Spillway','c8eeef',.34,.04,('13525c',(6,6,.36),.062))
surface('Foam','efffff',.27,texture=('74bfc3',(5,5,5),.065))
surface('Reed','bf9c51',texture=('71813d',(1.2,1.5,3),.062))
surface('Amber','ffd59c',glow=2.3)
surface('Shade','fff2db',glow=.7)
surface('Blue glass','51697e',.21,.34)
surface('Blue steel','2b4658',.32,.61)
surface('Patina','63978b',.44,.62,('345954',(2,4,.9),.014))


def slab(x,d,z,w,l,h,m,b=.012):
    return box(xyz(x,d,z),(w,l,h),m,b,-yaw)


def rail(x,y,z,length,count=8):
    for i in range(count+1):
        column(x+length*i/count,y,z,.024,.92,trim)
    for h in [.18,.895]:
        box((x+length/2,y,z+h),(length,.054,.045),trim)


def photovoltaics(x,y,z,n,m,w=1.65):
    for i in range(n):
        for j in range(m):
            a,b = x+w*i, y+j*.98
            box((a,b,z),(w-.028,.95,.074),'Aluminium')
            box((a,b,z+.04),(w-.072,.91,.01),'PV cells')
            for k in range(1,9):
                box((a+(w-.072)*(k/9-.5),b,z+.047),(.009,.905,.002),'7f98be',0)
            for k in range(1,5):
                box((a,b+(k/5-.5)*.91,z+.047),(w-.072,.009,.002),'7f98be',0)


def planting(p,h,n=15):
    for _ in range(n):
        root=Vector(p)+Vector((rand(-.4,.4),rand(-.35,.35),0))
        tuft(root,rand(.35,1.15)*h,h*.55,63,choose([0,1,2]))


def cottage(x,y,z,w,l,h,tone,roof='Slate'):
    # Ridge runs along the x axis. Exposed gable at the near end.
    rise=l*.32
    box((x,y,z+h/2),(w,l,h),tone,.03)
    for sign in [-1,1]:
        a=x+sign*w/2
        mesh('Gable',[(a,y-l/2,z+h),(a,y+l/2,z+h),(a,y,z+h+rise)],[(0,1,2)],tone)
        angle=atan2(rise,l/2)
        roofPanel=box((x,y+sign*l*.25,z+h+.5*rise+.04),(w+.38,l*.5/cos(angle)+.41,.12),roof)
        roofPanel.rotation_euler.x=-sign*angle
        for i in range(round(w/.29)+1):
            a=x+w*(i/round(w/.29)-.5)
            rod((a,y,z+h+rise+.11),(a,y+sign*(l/2+.16),z+h+.013),.018,roof)
        box((x,y+sign*(l/2+.10),z+h),(w+.34,.124,.16),'Pearl')
        box((x+sign*(w/2-.06),y-l/2-.017,z+h*.5),(.12,.09,h),'Pearl')
    for i in range(int(w/.15)):
        box((x-w/2+i*.15,y-l/2,z+h*.49),(.028,.025,h*.98),tone,.003)
    for i in range(int(l/.15)):
        box((x-w/2,y-l/2+i*.15,z+h*.49),(.025,.023,h*.98),tone,.003)
    for a,b,side in [(x-w*.29,y-l/2-.05,False),(x+w*.26,y-l/2-.05,False),
                     (x-w/2-.05,y-l*.22,True),(x-w/2-.05,y+l*.22,True)]:
        def trim_box(dx,dy,dz,width,depth,height,m):
            box((a-dy,b+dx,z+h*.54+dz) if side else (a+dx,b-dy,z+h*.54+dz),
                (depth,width,height) if side else (width,depth,height),m)
        trim_box(0,0,0,.83,.08,1.04,'Pearl')
        trim_box(0,.049,0,.72,.03,.91,'Amber')
        trim_box(0,.067,0,.043,.052,.94,'Pearl')
        trim_box(0,.065,0,.76,.052,.054,'Pearl')
    box((x+w*.26,y+.15,z+h+rise+.24),(.4,.46,.9),'Clinker')
    box((x+w*.26,y+.15,z+h+rise+.74),(.49,.55,.1),'Basalt')


def city():
    # A quiet corner terrace. Warm fired brick, grooved oak, pale concrete and bronze.
    group('09  •  Brick townhouse')
    slab(0,-48,-.33,48,163,.44,'Basalt')
    for i in range(40):
        for k in range(6):
            box((-5.2+k*.68,-8+i*.94,-.04),(.666,.923,.15),choose(['Concrete','Sandstone','Gneiss']))
    for i in range(19):
        for k in range(6):
            box((-1.34+i*.84,-5.9+k*.74,-.04),(.828,.728,.15),'Concrete')
    box((.6,1.5,.16),(7.8,7.8,.27),'Concrete')
    for i in range(4):
        box((1.2,-3.1+i*.36,.065+i*.085),(4.6,.39,.15),stone)
    for floor in range(3):
        z=.32+floor*2.64
        box((1.28,1.02,z),(6.84,6.3,.17),'Floor')
        box((1.28,4.13,z+1.27),(6.82,.15,2.62),oak)
        box((4.57,1.02,z+1.27),(.17,6.2,2.55),stone)
        box((-.78,.2,z+1.27),(.14,4.32,2.54),'Clinker')
        box((1.28,1.02,z+2.51),(6.84,6.3,.14),'Silk')
        glazing_wall((-.68,-2.11),(4.55,-2.11),z+.08,2.44,5)
        glazing_wall((-2.08,-.69),(-2.08,4.13),z+.08,2.45,4)
        screen(-2.13,-2.15,z,1.51,2.54,True)
        screen(-2.10,-2.16,z,1.36,2.54)
        if floor:
            box((2,-2.67,z-.01),(5.72,1.43,.18),'Concrete')
            rail(-.86,-3.37,z+.1,5.72,24)
            for x in [-.86,4.86]:
                for k in range(6):
                    column(x,-3.37+.217*k,z+.07,.024,.93,trim)
                box((x,-2.73,z+1),(.048,1.32,.05),trim)
            box((3.9,-2.87,z+.28),(1.32,.57,.46),'Patina',.05)
            planting((3.9,-2.87,z+.49),.58)
        # Give each storey a legible use. Keep the sight line through the glazing clear.
        if floor == 0:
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
        elif floor == 1:
            sofa(1.43,-.35,z+.11,2.58)
            column(1.5,-1.38,z+.14,.19,.34,trim)
            column(1.5,-1.38,z+.48,.41,.08,'Travertine')
            column(3.25,-.64,z+.1,.031,1.41,'Brass')
            column(3.25,-.64,z+1.44,.32,.38,'Light',.25)
        else:
            box((1.31,.32,z+.29),(2.51,2.25,.39),wood,.09)
            box((1.31,.28,z+.58),(2.46,2.26,.32),'Linen',.14)
            box((1.31,-.46,z+.77),(2.47,.92,.11),'Blue steel',.047)
            for x in (.72,1.86): box((x,.94,z+.81),(.91,.48,.19),'Silk',.09)
            box((3.08,.57,z+.37),(.62,.62,.57),oak,.04)
            column(3.08,.57,z+.65,.073,.36,'Brass')
            column(3.08,.57,z+.96,.24,.26,'Light',.17)
        lamp('Pendant',(2,-1,z+1.54),80,.63)
        lamp('Interior',(-1.48,1.22,z+1.75),51,.53)
        box((1.34,-2.14,z+2.53),(7.02,.33,.23),'Clinker')
        box((-2.11,1.04,z+2.53),(.35,6.44,.23),'Clinker')
        for j in range(6):
            box((-1.86,-.28+.13*j,z+1.29),(.15,.081,2.39),'Linen',.038)
        for j in range(9):
            box((4.36-.071*j,-1.99,z+1.28),(.043,.13,2.38),'Linen',.018)
    # Staggered brick courses on the tall left corner and the party wall.
    for x,y,dx,dy in [(-2.17,-2.21,1.39,1.48),(4.61,-2.18,.53,6.43),(-2.19,2.65,.46,1.55)]:
        box((x+dx/2,y+dy/2,4.35),(dx,dy,8.21),'Mortar')
        for i in range(56):
            for side,length in [(0,dx),(1,dy if x < 0 else .4)]:
                count=round(length/.375)
                for k in range(count):
                    p=length*(k+(i%2)*.4+.4)/count
                    point=(x-.018,y+p) if side else (x+p,y-.018)
                    box((*point,.36+i*.145),(.066,length/count-.014,.13) if side else
                        (length/count-.014,.066,.13),choose(['a35435','8d4230','bc6944','99492a']),.005)
    for k in range(3):
        box((-1.06,-2.21,1.36+k*2.64),(.28,.14,.56),'Amber',.036)
    box((1.46,1,8.36),(7.16,6.66,.24),'Slate')
    photovoltaics(-1,0,8.56,4,4,1.55)
    box((1.37,-2.06,8.53),(7.06,.51,.38),'Patina')
    for i in range(12): planting((-1.62+i*.56,-2.05,8.71),.31,4)
    # Raised planters, slatted front gate, cycle hoops and pavement lights.
    for x in [-2.2,5.05]:
        box((x,-3.48,.43),(1.85,2,.84),'Concrete',.036)
        birch(Vector((x,-3.33,.81)),3.67 if x<0 else 4.46,1.45)
        for _ in range(6): planting((x+rand(-.52,.52),-3.54+rand(-.53,.53),.8),.54,9)
        box((x,-4.51,.41),(1.12,.02,.09),'Light')
        lamp('Courtyard',(x,-4.6,.39),9,.42)
    for i in range(18):
        box((-5.46,-11+2.34*i,.06),(.18,2.31,.19),'Sandstone')
        box((-7.7,-11+2.34*i,-.08),(.087,1.24,.012),'Pearl',0)
    for i in range(12):
        box((i*1.2-4.84,-6.64,.013),(1.19,.18,.24),'Concrete')
        box((i*2.34-3.84,-9.62,-.09),(1.24,.097,.012),'Pearl',0)
    for i in range(7):
        box((-4.8,-12.32+i*.82,-.102),(1.83,.44,.012),'Sandstone',0)
    for y in [-5.72,-4.97,-4.22]:
        for x in [-3.61,-2.88]:
            column(x,y,.06,.035,.74,'Blue steel')
        box((-3.245,y,.79),(.8,.075,.07),'Blue steel',.035)
    for x,y in [(-5.15,-5.13),(-5.15,4.3),(8.77,-5.23)]:
        column(x,y,0,.093,3.7,trim,.059)
        column(x,y,3.69,.29,.12,trim,.32)
        column(x,y,3.41,.189,.28,'Amber',.26)
        lamp('Street lamp',(x,y,3.42),48,.57)
    group('12 •  Neighbourhood')
    for x,y,z in [(-14,3.9,6.65),(9.7,3,6.64),(-.8,11.8,5.01),(6.8,11,4.46)]:
        box((x,y,z/2),(6.24,6,z),choose(['Clinker','Concrete','Patina']))
        box((x,y,z),(6.39,6.19,.27),'Slate')
        for k in range(2):
            for i in range(4):
                for side in [0,1]:
                    a=(x-3.17,y-2.18+i*1.43) if side else (x-2.2+i*1.43,y-3.05)
                    box((*a,1.63+2.7*k),(.18,1.07,1.61) if side else (1.07,.17,1.61),trim)
                    box((a[0]-.046,a[1]-.046,1.63+2.7*k),(.183,.94,1.43) if side else (.94,.19,1.43),choose(['Blue glass','Shade','Blue glass']))
        for height in [.37,2.88,5.55]:
            box((x,y,height),(6.36,6.13,.17),stone)
        for k in range(14):
            box((x-3+k*.45,y-3.05,3.3),(.075,.12,5.8),wood)
    for x,d,h in [(-10,-5,15.7),(-7.6,3.1,6.7),(-5.31,4.73,6.5),(7.53,-3,5.4),(10.6,2.04,13.1),(6.4,7.2,5.8)]:
        birch(xyz(x,d,0),h,1.58)
        birch(xyz(x+.13,d,0),h*.92,1.52)
    slab(0,-28,.015,26,15,.28,'Meadow')
    for i in range(24):
        x=rand(-12,12)
        d=rand(-39,-25)
        birch(xyz(x,d,0),rand(2.9,4.1)+.27*abs(x),1.62)
    # Staggered perimeter blocks with pitched metal roofs, deep reveals and dormers.
    for i in range(10):
        x,d=i*4.3-19.3,rand(16,21)
        p=xyz(x,d,0)
        floors=choose([2,2,3])
        h=floors*1.91
        side=choose(['825142','a37c60','aaa192','78524b'])
        box(p+up*(h*.5),(3.92,4.8,h),side,.028)
        for a in (-1,1):
            roof=box(p+Vector((a*1.08,0,h+.48)),(2.49,5.04,.13),'Slate')
            roof.rotation_euler.y=a*.48
        box(p+Vector((.9,.91,h+.86)),(.38,.56,1.39),'Clinker')
        for n in range(floors):
            z=1.07+n*1.91
            for j in range(3):
                for dx,dy,w,l in [(-1.24+j*1.24,-2.43,.7,.08),(-2,-1.51+j*1.53,.08,.84)]:
                    box(p+Vector((dx,dy,z)),(w,l,1.14),choose(['Blue glass','Blue glass','Slate','Shade']))
                    box(p+Vector((dx,dy,z-.61)),(w+.17,l+.16,.095),stone)
    for i in range(27):
        birch(xyz(rand(-19,19),rand(10,15),0),rand(3.3,6),1.48)

def water(level, near=-118):
    # Long capillary ripples across the line of sight break up vertical reflections.
    # Bake the fine normals here, then move the reflected highlights on the phone.
    def wave(i,j):
        x,d = i*.09-(18 if wide else 12.6),j*.08+near
        z=.015*sin(.88*x+5.3*d+.87*cos(1.07*x+.92*d))
        z+=.008*sin(1.6*x-12.3*d+cos(2.1*x))+ .004*sin(3.5*x+18*d)
        return xyz(x,d,level+z)
    wide = 'wide' in args
    grid_mesh('Inlet',400 if wide else 280,round((37-near)/.08),wave,'Fjord')


def hydro():
    group('09  •  Cascades')
    water(-1.62)
    group('09  •  Power station')
    slab(0,7,6.22,23,8,.57,'Fjord')
    # Arc of concrete buttresses and a narrow service bridge, seen from downstream.
    for i in range(-10,11):
        x=i*1.06
        d=3.9-.039*x*x
        angle=-yaw+atan2(-.078*x,1)
        def segment(depth,z,w,l,h,mat):
            return box(xyz(x,d+depth,z),(w,l,h),mat,.022,angle)
        segment(.74,2.58,1.135,2.21,8.79,'Concrete')
        segment(.0,6.99,1.21,1.19,.24,'Sandstone')
        segment(-.26,6.58,1.24,.73,.12,'Basalt')
        for h in [7.31,7.58]:
            segment(-.48,h,1.23,.032,.038,trim)
        rod(xyz(x,d-.48,7),xyz(x,d-.48,7.59),.029,trim)
        if i%3==0:
            rod(xyz(x,d,6.97),xyz(x,d,8.05),.033,trim)
            rod(xyz(x,d,7.95),xyz(x,d,8.11),.09,'Light')
            lamp('Bridge light',xyz(x,d-.19,7.94),16,.32)
    for index in range(4):
        x=-.56+index*2.27
        slab(x,2.33,2.16,.6,2.27,8.94,'Concrete',.08)
        slab(x,2.26,6.84,.73,2.4,.93,'Basalt')
        slab(x,2.22,7.39,.79,2.48,.22,'Concrete')
        slab(x,1.12,6.64,.41,.04,.095,'Light')
        lamp('Spillway light',xyz(x,.9,6.54),31,.36)
        if index==3: break
        x+=1.135
        slab(x,2.22,5.85,1.7,.49,1.53,'Blue steel')
        for k in range(5):
            slab(x,1.94,5.21+k*.32,1.72,.095,.075,'Aluminium')
        # The lip issues a thin sheet at roughly constant horizontal speed.
        # Parameterise by flight time so the shader can advect foam in free fall.
        def cascade(i,j):
            u,t=i/32-.5,j/64
            braid=sin(27*u+index+2*t)+.57*sin(53*u-7*t)
            air=t*t*(.075*sin(i*9+t*22)+rand(-.047,.047))
            return xyz(x+u*(1.66+.24*t*t)+air,1.76-3.95*t+.072*braid+air,
                       5.31-7.14*t*t+air)
        grid_mesh('Falls',32,64,cascade,'Spillway')
        # Break up the reflection at the foot with low irregular standing waves.
        def plume(i,j):
            dx=(i/38-.5)*(2.67+.105*j)+.12*sin(j*.63)
            d=-2.11-j*.17
            f=max(0,1-abs(dx)*.58)**.5
            wave=sin(3*dx+d*2.5)+sin(dx*13-d*5)
            h=f*(.56+.21*wave+rand(.0,.64))*max(0,1-j/28)**2
            return xyz(x+dx,d,-1.67+h+.069*f*wave)
        grid_mesh('Tailwater',38,31,plume,'Foam')
        for _ in range(140):
            dx=rand(-1.13,1.13)
            d=rand(-3.27,-2.04)
            z=-1.23+rand(0,1.36)**2*(1-abs(dx)*.62)
            r=rand(.012,.059)
            ball(xyz(x+dx,d,z),(r,r,r*rand(1,2.1)),'Foam')
    # Brick and zinc turbine hall, clerestory, lit generator bays and pressure pipes.
    slab(-4.44,.1,.94,6.92,6.07,4.93,'Clinker')
    slab(-4.44,.17,3.41,7.28,6.55,.31,'Slate')
    slab(-4.44,-2.91,-.33,7.12,.56,1.33,'Concrete')
    surface('Generator light','ffa65a',glow=3.8)
    for i in range(7):
        x=-7.45+i*.995
        slab(x,-3.03,1.81,.81,.15,2.52,trim)
        slab(x,-3.13,1.81,.719,.09,2.32,glazing)
        slab(x,-3.115,1.81,.713,.012,2.31,'Generator light')
        for k in range(3):
            slab(x-.21+k*.21,-3.176,1.02,.064,.04,.75,trim)
        rod(xyz(x-.3,-3.17,1.12),xyz(x+.32,-3.17,1.36),.023,'Blue steel')
        slab(x,-3.16,2.68,.32,.02,.052,'Light')
        for y in (.86,1.52):
            slab(x+.08,-3.175,y,.46,.02,.28,'Blue steel')
        lamp('Machine bay',xyz(x,-3.45,2.37),6,.3,'ffd296')
        for z in [.92,1.35,1.78,2.21,2.64]:
            slab(x,-3.2,z,.78,.034,.045,trim)
        slab(x,-3.19,1.83,.048,.036,2.44,trim)
        slab(x+.49,-3.17,1.65,.158,.27,3.13,'Concrete')
        if i%2==1: lamp('Hall',xyz(x,-3.57,1.4),39,.83)
    for i in range(27):
        slab(-7.91+i*.27,.17,3.58,.018,6.54,.032,trim)
    for k in range(15):
        slab(-4.48,-2.98,.63+.18*k,6.94,.047,.012,'Mortar',0)
    for i in range(3):
        x=-6.69+1.75*i
        a,b=xyz(x,2.14,6.75),xyz(x,-.64,3.18)
        rod(a,b,.5,'Patina',n=48)
        for k in range(5):
            rod(a.lerp(b,k/5),a.lerp(b,k/5+.026),.55,'Blue steel',n=48)
            for j in range(8):
                p=a.lerp(b,k/5+.013)+xyz(.55*cos(j*pi/4),-.435*sin(j*pi/4),.335*sin(j*pi/4))
                ball(p,(.043,.043,.043),'Brass')
    for side in [-1,1]:
        for i in range(56):
            x=rand(8.35,13)*side
            d=rand(-13,16)
            r=rand(1.13,3.18)
            z=rand(1,4.8)+.21*d if d>0 else rand(-1.8,2.3)
            rock(xyz(x,d,z-2.88),(r,r,3.71))
            if abs(x)>9 or d>5: pine(xyz(x,d,z+.08),rand(3.56,8.59),1.55)
    for i in range(95):
        x,d=rand(-11,11),rand(7,15)
        rock(xyz(x,d,5.62),(1.27,1.34,1.44))
        pine(xyz(x,d,6.31),rand(1.31,2.66)-.08*(d-7),1.25)
    for i in range(135):
        side=choose([-1,1])
        x=rand(5.4,10.8)*side
        d=rand(-15,-4)
        r=rand(.4,1.82)
        rock(xyz(x,d,-1.66),(r,1.2*r,r*.87))
        if i%3==1: planting(xyz(x,d,-1.73+r*.84),.61,8)
    # Move the station up the gorge while retaining the common phone projection.
    # Include the whole tree canopy in this transform, leaving the banks nearby.
    needles.flush('Pine foliage')
    tussock.flush('Heather')
    pivot=xyz(0,0,-1.62)
    retreat=Matrix.Translation(pivot+xyz(0,9.6,0)) @ Matrix.Scale(.715,4) @ Matrix.Translation(-pivot)
    for ob in sc.objects:
        if ob.users_collection[0].name.endswith('Power station'):
            ob.location=retreat @ ob.location
            ob.scale*=.715
            if ob.type=='LIGHT': ob.data.energy*=.715**2
    group('12  •  Gorge')
    for side in [-1,1]:
        for i in range(67):
            x,d=side*rand(7.32,12.3),rand(-21,14)
            radius=rand(.77,2.39)
            h=max(0,d*.07)+.65*(abs(x)-7.41)+rand(-1.13,.6)
            rock(xyz(x,d,h-1.96),(radius,1.3*radius,2.1))
            planting(xyz(x,d,h+.01),.57,8)
            if i%4==0 and abs(x)>8:
                pine(xyz(x,d,h-.12),rand(3.9,8.7),1.26)
        pine(xyz(side*9.47,-3.67,-.51),14.61,1.14,True)

def beacon():
    group('09  •  Skerries light')
    water(-1.33)
    # Lighthouse and keeper's cottage on a small granite island.
    slab(0,0,-.25,15.1,6.56,.67,'Meadow')
    for i in range(128):
        a=i*2.4
        x,d=7.6*sin(a),3.57*cos(a)
        r=rand(.66,1.63)
        rock(xyz(x,d,-.78),(r,1.22*r,rand(.76,1.43)))
        if i%3==1: planting(xyz(x,d,.22),.56,6)
    for i in range(83):
        x,d=rand(-7.1,7.1),rand(-3.39,2.86)
        if abs(x)<4 and d>-2.31: continue
        planting(xyz(x,d,.076),rand(.35,.84),8)
    for i in range(78):
        x,d=rand(-8.5,8.5),rand(-9.87,-4.16)
        if abs(x-1.7)<2.75 or abs(x)<-d*.74: continue
        rock(xyz(x,d,-1.36),(rand(.39,1.33),1.32,rand(.42,.97)))
    cottage(-2.58,-.72,.11,5.1,3.46,2.37,'Oxide')
    a,b=xyz(2.34,.97,0)[:2]
    def ring(z,r,h,tone,top=None):
        column(a,b,z,r,h,tone,top)
    ring(.02,1.92,.51,'Granite',1.75)
    for z,h,tone in [(.53,2.64,'Pearl'),(3.17,1.58,'Oxide'),(4.75,1.83,'Pearl')]:
        ring(z,1.52-z*.082,h,tone,1.52-(z+h)*.082)
    ring(6.55,1.02,.31,'Pearl',1.37)
    ring(6.82,1.37,.19,trim)
    ring(7.02,.87,.25,'Oxide')
    ring(7.22,.62,.91,'Light')
    ring(8.16,1.05,.122,trim)
    ring(8.28,1.07,.58,'Oxide',.18)
    ring(8.82,.072,.76,trim)
    ball((a,b,9.59),(.095,.095,.095),'Brass')
    lamp('Lantern',(a-.62,b-.67,7.67),82,.49,'ffb350')
    for i in range(24):
        def at(j,r,z): return Vector((a+r*cos(j*pi/12),b+r*sin(j*pi/12),z))
        rod(at(i,1.29,7),at(i,1.29,7.67),.021,trim)
        for h in [7.33,7.67]: rod(at(i,1.29,h),at(i+1,1.29,h),.021,trim)
        if i%3==0: rod(at(i,.81,7.21),at(i,.81,8.22),.047,trim)
    for z in [2.68,4.16,5.51]:
        p=Vector((a,b,z))+xyz(0,-(1.52-.082*z),0)
        box(p,(.44,.14,.77),trim,.04,-yaw)
        box(p+xyz(0,-.08,0),(.32,.033,.63),'Amber',.012,-yaw)
    slab(2.33,-.42,1.46,.73,.22,1.89,trim)
    for i in range(7): slab(2.04+.095*i,-.555,1.43,.086,.047,1.78,wood)
    slab(2.32,-.59,1.74,.41,.028,.52,'Amber')
    slab(2.32,-.62,1.74,.036,.025,.54,trim)
    slab(2.32,-.59,2.47,.92,.34,.095,trim)
    lamp('Doorway',xyz(2.35,-.89,2.33),8,.25)
    for x in [-2.8,2.47]:
        rod(xyz(x,-3.46,.27),xyz(x,-3.46,1.26),.046,trim)
        rod(xyz(x,-3.46,1.26),xyz(x,-3.46,1.49),.108,'Light')
        lamp('Lantern',xyz(x,-3.48,1.54),14,.36)
    for i in range(4): slab(2.33,-1.22+.23*i,.13+.099*i,1.34,.32,.21,stone)
    for i in range(23):
        x=rand(-6.82,6.83)
        planting(xyz(x,rand(-2.87,-2.04),.067),.64,6)
    # Timber landing with cleats, ropes and pools of light.
    for i in range(45):
        d=-3.27-i*.217
        slab(.8,d,-.31,2.2,.208,.135,choose([wood,'Floor',oak]))
        if i%7==0:
            for x in [-.36,1.96]:
                p=xyz(x,d,-1.53)
                rod(p,p+up*1.62,.101,wood)
                rod(p+up*1.56,p+up*1.64,.11,trim)
                if i%14==0:
                    rod(p+up*1.64,p+up*1.76,.087,'Amber')
                    lamp('Pier',p+up*1.81,7,.24)
    for x,d,h in [(-7.1,1.3,6.22),(-6.65,1.7,4.45),(-7.33,2.72,5.81),(7.3,1.22,5.5),(6,3,4.69)]:
        pine(xyz(x,d,0),h,1.39,True)
    for i in range(65):
        x=rand(-10,10)
        rock(xyz(x,31.3,-1.65),(rand(.48,1.19),1.3,rand(.36,.92)))
        pine(xyz(x,31,-1.23),rand(1.14,2.43),1.4)
    # Sailboats beyond the island.
    for x,d,h in [(-4.64,27,2.57),(5.15,28.3,3.17),(7.8,24,1.91)]:
        p=xyz(x,d,-1.32)
        slab(x,d,-1.27,1.55,.32,.29,'Pearl')
        rod(p,p+up*h,.019,trim)
        for dx in [-.74,.76]:
            mesh('Sail',[p+up*.37,p+xyz(dx,0,.4),p+up*(h-.06)],[(0,1,2)],'Silk')


def city_park():
    # Past the row of birches, a serpentine cycleway sweeps across the whole park.
    group('12  •  Promenade')
    slab(0,-76,.01,29,87,.23,'Meadow')
    def curve(d): return 4.47*sin(.113*d+.82) + .78*sin(.31*d)
    for width,height,mat in [(2.48,.155,'Concrete'),(2.22,.17,'Mortar')]:
        grid_mesh('Cycleway',2,332,lambda i,j: xyz(curve(-116+j*.25)+(i-1)*width,-116+j*.25,height),mat)
    for i in range(46):
        d=-115+i*1.8
        a,b=curve(d),curve(d+.85)
        box(xyz((a+b)*.5,d+.425,.177),(.079,.856,.01),'Pearl',0,-yaw-atan2(b-a,.85))
    for i in range(11):
        d=-39-i*7.26
        sign=(-1)**i
        x=curve(d)+sign*2.76
        p=xyz(x,d,.125)
        rod(p,p+up*2.79,.066,trim,.043)
        rod(p+up*2.75,p+up*3.18,.15,'Amber',n=24)
        rod(p+up*3.18,p+up*3.24,.21,trim,n=24)
        lamp('Walkway',p+up*2.83,48,.36)
        if i%2:
            for y in (-.81,.81):
                slab(x+1.35*sign,d+y,.36,.66,.081,.48,trim)
            for j in range(5):
                slab(x+(1.1+j*.13)*sign,d,.626,.117,2.2,.074,oak)
            slab(x+1.69*sign,d,.8,.08,2.22,.39,wood)
    for i in range(26):
        side=choose([-1,1])
        d=rand(-110,-46)
        x=side*rand(7.6,12.7)
        birch(xyz(x,d,.06),rand(3.6,6.56),1.48)
    for i in range(2560):
        x,d=rand(-11,11),rand(-113,-34)
        if abs(x-curve(d))<3.2: continue
        tuft(xyz(x,d,.11),rand(.15,.72),rand(.36,.86),44,choose([0,0,2,1]))


def banks(coast):
    group('12  •  Breakwater' if coast else '12  •  Tailrace')
    level = -1.33 if coast else -1.62
    # Deep foreground sections are visible through glass and below the bottom dock.
    # Leave open space down the middle to catch reflections of the dam or lantern.
    for sign in [-1,1]:
        for i in range(171):
            d = rand(-111,-23)
            radius = rand(.44,1.96)
            edge = (9.36 if coast else 7.34)+2.18*sin(.15*d+sign*1.4)+1.43*sin(.32*d)
            x = sign*rand(edge,12.65)
            if coast and (-63 < d < -31 if sign==1 else -87 < d < -57): continue
            h = radius*rand(.42,.95)
            rock(xyz(x,d,level-.16),(radius,1.32*radius,h))
            if i%3!=0:
                planting(xyz(x,d,level+h-.15),.74,9)
            if not coast and i%8==0 and abs(x)>8:
                pine(xyz(x,d,level+h-.33),rand(2.2,5.29),1.22)
        for i in range(27):
            d=rand(-108,-21)
            x=sign*(rand(3,8) if not coast else rand(5.77,11.1))
            r=rand(.15,.62)
            rock(xyz(x,d,level-.06),(r,1.3*r,.67*r))
            for j in range(3):
                p=xyz(x-r*.75,d+rand(-.31,.38),level+.007)
                rod(p,p+xyz(r*1.52,.03,.003),rand(.011,.03),'Foam',.006,6)
    if coast:
        for x,d in [(3.83,-54),(-4.32,-87)]:
            p=xyz(x,d,level-.09)
            rod(p,p+up*.36,.46,'Oxide',.36,32)
            rod(p+up*.36,p+up*.67,.32,'Pearl',.22,32)
            rod(p+up*.67,p+up*1.34,.18,'Oxide',.077)
            ball(p+up*1.4,(.092,.092,.15),'Amber')
            lamp('Fairway',p+up*1.55,5,.16)
    else:
        for i in range(74):
            d=rand(-110,-29)
            x=rand(-4.82,4.82)
            r=rand(.11,.68)
            p=xyz(x,d,level+.014)
            rod(p,p+xyz(r,.11,.001),.018,'Spillway',.007,6)

def wind():
    # A headland facing the North Sea. The CSV is shared with the moving rotors.
    group('09  •  West cape')
    surface('Moor','9baf59',texture=('334326',(1.2,.76,1.7),.13))
    surface('Chalk','ebe1c9',texture=('8c795d',(3,4,5),.031))
    surface('Enamel','fafafa',.23,.21)
    surface('Signal','ff5726',.33,.05,glow=1.64)
    surface('Teal','28697a',.34,.28)
    # Enclose the channel with tapering, wooded granite headlands.
    water(-1.65, -8.4)
    for x,d,span,h in [(-16,26,13,2.14),(14,31,14,1.6),(-4,34,9,.68)]:
        def cape(u,v):
            ridge=(1-u*u)*(1-v*v)
            return xyz(x+span*u, d+4*v+.58*sin(9*u),
                       -2.05+h*ridge*(1+.21*cos(13*u)+.12*sin(8*v+17*u)))
        grid_mesh('Shore',110,43,lambda i,j:cape(i/55-1,j/21.5-1),'Moor')
        for j in range(186):
            u,v=rand(-1,1),rand(-.87,.68)
            r=rand(.12,.48)
            rock(cape(u,v)-up*r*.64,(r*1.76,r*1.3,r))
            if (1-u*u)*(1-v*v)*h>.53:
                pine(cape(u,v)-up*.09,rand(.64,2.6)*(1-.38*abs(u)),1.11)
    def track(d):
        return 2.6+3.87*sin(.237*d+1.02)+.64*sin(.61*d)
    def sea_edge(d):
        return -3.4 + 4.75*sin(.176*d-.3) - 2.83*max(0,-d-4)
    def hill(x,d):
        dx=abs(x-track(d))
        crown=.27*sin(x*.73+d*.21)+.29*sin(.47*d-.3*x)+.07*cos(2.4*x+1.19*d)
        falloff=.52*max(0,sea_edge(d)-x)**1.49
        return (.41-.222*max(0,-d-3.7)+.21*sin(.43*d)
                +min(1,max(0,dx-1.09))*crown
                -min(4.3,falloff)-.46*max(0,d-3))
    def land(x,d): return xyz(x,d,hill(x,d))
    grid_mesh('Sloping meadow',220,340,lambda i,j:land(i*.14-15.4,j*.2-47),'Moor')
    grid_mesh('Headland',180,88,lambda i,j:land(i*.16-14.4,j*.16-61),'Moor')
    for width,mat,h in [(1.11,'Chalk',.037),(.82,'Sandstone',.046)]:
        grid_mesh('Service road',12,250,lambda i,j:
            land(track(-54+j*.216)+(i/6-1)*width,-54+j*.216)+up*h,mat)
    for i in range(169):
        d=rand(-37,3.5)
        x=sea_edge(d)+rand(-2.36,.39)
        if abs(x-track(d))<1.5 or x < -13: continue
        r=rand(.31,1.4)
        rock(land(x,d)-up*.24,(r,1.36*r,1.17*r))
    # Two receding islands on the other side of the sound.
    for x,d,h,l in [(-1.7,11.46,.12,3.79),(-6.36,17.92,-.88,2.96)]:
        for i in range(48):
            delta=rand(-l,l)
            r=rand(.56,1.61)
            rock(xyz(x+delta,d+rand(-.98,.85),h-.74*r-1.36*(delta/l)**2),(r,r*1.35,r))
        for i in range(45):
            delta=rand(-l*.74,l*.74)
            tuft(xyz(x+delta,d-.57,h-.14-1.24*(delta/l)**2),rand(.19,.49),.3,54)
    if 'wide' in args:
        grid_mesh('Western moor',245,240,lambda i,j:land(i*.16-19.6,j*.16-31)-up*.08,'Moor')
        for _ in range(930):
            x,d=choose([-1,1])*rand(10.8,18),rand(-26,6)
            if x > sea_edge(d):
                tuft(land(x,d)-up*.062,rand(.26,.77),.63,42,choose([1,0,2]))
    # Tufted sea thrift, exposed rock and a timber rail along the crest.
    for i in range(4540):
        x,d=rand(-11.2,11.2),rand(-55,4.09)
        if abs(x-track(d))<1.14 or x < sea_edge(d)-.5: continue
        h=rand(.21,.79)*(1 if d<0 else .71)
        tuft(land(x,d)-up*.08,h,.78*h,56,choose([1,0,0,2,2]))
        if i%21==0:
            r=rand(.24,.79)
            rock(land(x,d)-up*.05,(r,.79*r,.66*r))
        if len(tussock.vs)>260000: tussock.flush('Ornamental grasses')
    for i in range(42):
        d=-4.36-i*1.19
        x=track(d)-1.48
        p=land(x,d)
        rod(p-up*.12,p+up*.63,.049,wood,.044)
        if i>0:
            for h in (.31,.6): rod(p+up*h,prev+up*h,.019,oak,n=7)
        prev=p
        if i%6==2:
            rod(p+up*.63,p+up*.73,.048,'Amber')
            lamp('Trail',p+up*.77,13,.11)
    table=Path(__file__).resolve().parents[1]/'app/src/main/assets/hillside/wind/turbines.csv'
    for index,row in enumerate(table.read_text().splitlines()):
        x,d,z,r=map(float,row.split(','))
        k=r/4.66
        # Hub and upwind shaft. The long axis is 36 degrees off the view direction.
        axis=xyz(.588,.809,0)
        hub=xyz(x,d,z)
        center=hub+axis*.72*k
        base=Vector((center.x,center.y,.44 if r>4 else (.13 if r>3 else -.81)))
        rod(base-up*1.16,base+up*.09*k,.66*k,'Concrete',n=48)
        rod(base,center,.324*k,'Enamel',.169*k,64)
        for height,size in [(.09,.335),(.2,.332),(.3,.328)]:
            q=base+up*height*k
            rod(q,q+up*.062*k,size*k,'Teal',n=48)
        for f in (.31,.65,.94):
            q=base.lerp(center,f)
            rod(q,q+up*.019*k,(.331-.156*f)*k,'Aluminium',n=48)
        box(center+axis*.095*k,(.545*k,1.16*k,.474*k),'Enamel',.112*k)
        box(center+axis*.114*k+up*.181*k,(.562*k,.981*k,.059*k),'Teal',.025*k)
        for i in range(8):
            box(center+axis*(.23+i*.041)*k+Vector((-.273*k,0,0)),(.015*k,.017*k,.19*k),'Slate',.003*k)
        rod(hub,hub+axis*.35*k,.18*k,'Blue steel',n=36)
        ball(hub,(.225*k,.225*k,.225*k),'Enamel')
        # Matching still rotors for the Blender scene and Settings thumbnail.
        # Excluded from the light maps because Android draws these in real time.
        for i in range(3):
            angle=(.31,1.32,2.43)[index]+i*2*pi/3
            def blade(tick,side):
                t=tick/32
                chord=min(.015+.148*t,.049*(1-t)+.004)
                q=chord*(side-1)+.046*t*t
                dx=cos(angle)*q-sin(angle)*t
                dy=sin(angle)*q+cos(angle)*t
                return hub+(xyz(.809,-.588,0)*dx+up*dy-axis*(.045*t*t+.01))*r
            grid_mesh('Rotor blade',32,2,blade,'Enamel')
        for t in (.24,.41):
            p=center+axis*t*k+up*.224*k
            rod(p,p+up*.15*k,.019*k,'Slate',n=8)
        ball(center+axis*.41*k+up*.391*k,(.043*k,.043*k,.064*k),'Signal')
        lamp('Mast marker',center+axis*.41*k+up*.46*k,1.6*k,.12,'ff6735')
        lamp('Moonlit shaft',base+xyz(-.95,-.45,.6)*k,62*k,.8,'96cbff',base+up*3.61*k)
        if r>4:
            box(base+xyz(0,-.31,.51),(.38,.067,.82),'Teal',.021,-yaw)
            box(base+xyz(0,-.36,.53),(.29,.039,.68),'Blue steel',.013,-yaw)
            box(base+xyz(0,-.38,.981),(.28,.12,.063),'Amber',.016,-yaw)
            lamp('Door',base+xyz(0,-.48,.93),4,.13)
            lamp('Tower wash',base+xyz(-.72,-.79,.34),160,.29,'ffbc75',base+up*3.9)
            for i in range(4):
                box(base+xyz(0,-.64-i*.24,.091-i*.051),(.88,.26,.11),'Concrete',.017,-yaw)

{'city':city,'hydro':hydro,'beacon':beacon,'wind':wind}[name]()
if name == 'city': city_park()
if name in ('beacon','hydro'): banks(name == 'beacon')
if 'wide' in args:
    group('12  •  Shores')
    for sign in (-1,1):
        if name=='city':
            slab(15.5*sign,-53,.01,7,74,.23,'Meadow')
            for i in range(22):
                birch(xyz(sign*rand(11,19),rand(-49,12),.07),rand(4.6,9.8),1.44)
        if name in ('hydro','beacon'):
            for i in range(158):
                x,d=sign*rand(11.1,19),rand(-53,24)
                if name=='beacon' and -21<d<11: continue
                r=rand(.81,2.32)
                z=-1.71+(.67*(abs(x)-10) if name=='hydro' else -.34)
                rock(xyz(x,d,z),(r,1.54*r,1.71*r))
                if i%3==0: pine(xyz(x,d,z+r),rand(3,8) if name=='hydro' else rand(1.8,3.6),1.34)
leaves.flush('Birch canopy')
tussock.flush('Heather')
needles.flush('Pine foliage')
sc.frame_set(frames['evening'])
sc.render.filepath=str(out/'preview.png')
if 'review' in args:
    # The second Blender script exports the in-memory geometry without rebaking.
    pass
elif 'export' in args:
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')),compress=True)
    if name == 'wind':
        sc.render.filepath=str(out/'thumbnail.png')
        bpy.ops.render.render(write_still=True)
    runpy.run_path(str(Path(__file__).with_name('export_hillside.py')))
else:
    bpy.ops.render.render(write_still=True)





