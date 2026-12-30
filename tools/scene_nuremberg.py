"""Nürnberg. Up the Pegnitz past the Weinstadel and the two crossings.

The axes u and v run across the river and upstream. Separate spans join
the city wall on the north bank to the Trödelmarkt island, then the island
to the timber footbridge on the south. Beyond it the river runs due east through
the old town, between the Kaiserburg to the north and St. Lorenz to the south.
"""
from math import atan2, hypot, radians
from random import Random
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers, tricolour
from city_districts import District
from hillside import aim_camera, foliage, key, moments

pitch = 10.8
sight = radians(pitch)
distance = focus*1.298
aim_camera(xyz(0,-distance*cos(sight),3.071+distance*sin(sight)),pitch,480)
import backdrop as bd

lens = bd.Lens()
axis = radians(-14.622)
north,south = -3.216,11.571
level = -.748
front,back_wall = -7.299,4.118
warehouse = -5.591
turm = (-3.317,6.873)
insel = (3.298,6.861)
tip = 5.812
mouth = 17.4
seam = 14.


def rotate(x,y,a,u,v):
    return x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)


def river(u,v):
    return rotate(.269,-1.946,axis,u,v)


def place(b,label,u=0.,v=0.,z=0.,a=0.):
    return b.draw(label,*river(u,v),z,axis+a)


def panel(b,points,m):
    b.add(points,[tuple(range(len(points)))],m)


def pane(b,x,y,z,w,h,m):
    panel(b,[(x-w*.5,y,z),(x+w*.5,y,z),(x+w*.5,y,z+h),(x-w*.5,y,z+h)],m)


def egg(b,x,y,z,r,h,m,n=8):
    lathe(b,x,y,[(z-h,r*.307),(z-h*.431,r*.894),(z+h*.174,r),
                 (z+h*.739,r*.754),(z+h,r*.219)],m,n)


def wire(b,points,r,m,n=5):
    for p,q in zip(points,points[1:]):
        b.tube(p,q,r,m,n=n)


def disc(b,x,y,z,r,m,n=12,depth=.041):
    b.tube((x,y+depth,z),(x,y,z),r,m,n=n)


def wash(name,p,q,power,size,tint='ffc783'):
    def point(u,v,z):
        return xyz(*river(u,v),z)
    ob = lamp(name,point(*p),power,size,tint,point(*q))
    for frame,phase in moments:
        dim = dict(day=.014,dawn=.413,evening=.184,dusk=.891,night=1.)
        key(ob.data,'energy',power*dim[phase],frame)


stone = 'Sandstein'
quoin = 'Rotliegend'
golden = 'Schilfsandstein'
mortar = 'Steinfugen'
paving = 'Altstadtpflaster'
plaster = 'Kalkputz'
cream = 'Gelbes Haus'
pink = 'Rotes Haus'
dark = 'Laubengang'
red = 'Roter Anstrich'
beam = 'Eichenbalken'
boards = 'Holzbohlen'
green = 'Ladengrün'
iron = 'Schmiedeeisen'
gilt = 'Blattgold'
copper = 'Grünspan'
tiles = 'Biberschwanz'
fired = 'Tonziegel'
warm = 'Laternen'
amber = 'Ofenlicht'
evening = 'Abendglas'
shade = 'Schlitzfenster'
city_bond(surface(stone,'d9a982',.73,texture=('926451',(9,13,11),.014)),True)
city_bond(surface(quoin,'b77758',.76,texture=('874637',(13,11,9),.011)),True)
city_bond(surface(golden,'e9c998',.72,texture=('b07a52',(11,12,13),.012)),True)
surface(mortar,'a88a78',.81,texture=('564441',(11,13,12),.01))
surface(paving,'c6ac93',.79,texture=('7b675c',(11,12,13),.009))
surface(plaster,'fff8df',.77,texture=('d7c5aa',(7,6,11),.005))
surface(cream,'f6d596',.76,texture=('c39262',(8,11,13),.007))
surface(pink,'d48a73',.72,texture=('934439',(8,12,13),.008))
surface(dark,'643626',.67,texture=('2e1718',(9,13,.72),.009))
surface(red,'b0442a',.73,texture=('651c18',(9,13,.667),.009))
surface(beam,'8e4934',.68,texture=('48221c',(8,12,.77),.01))
surface(boards,'b7754f',.71,texture=('653229',(8,.831,12),.01))
surface(green,'426853',.59,.16,('173d30',(12,11,.93),.006))
surface(iron,'4c4440',.36,.56,('171720',(9,11,8),.005))
surface(gilt,'ffce51',.29,.59,('b67e26',(9,11,12),.001),.427)
surface(copper,'639583',.42,.48,('244f4c',(4,7,12),.007))
surface(tiles,'dc7646',.66,texture=('913624',(13,11,12),.016))
surface(fired,'a34f34',.72,texture=('62302d',(13,11,12),.014))
surface(warm,'ffd987',.29,.21,glow=3.011)
surface(amber,'ffc363',.31,.29,('9d4521',(11,13,1.1),.002),1.563)
surface(evening,'776068',.26,.358,('282233',(12,8,1.37),.002),.161)
surface(shade,'1b1320',.77)
panes = ('cool','smoke','curtain','honey',evening,'cool',amber,'curtain',amber)


def bend(v):
    """Above the timber bridge the river turns due east, straight away from the viewer."""
    return .127*max(0,-v-28.)-.261*max(0,v-10.)


def bank(s,v):
    """The two quays. The southern one closes in a little beyond the timber bridge."""
    return (south-.2*max(0,v-10.) if s>0 else north)+bend(v)


def flow():
    nx,ny = 106,664
    def wave(i,j):
        v = -115.4+(mouth+117.)*j/ny
        u = north-.221+(south-north+.442)*i/nx+bend(v)
        x,d = river(u,v)
        weight = .719+.247*sin(x*1.133+d*.673)+.124*cos(x*2.034-d*.267)
        ripple = .0087*sin(3.578*x+12.367*d+.693*cos(1.911*d))
        swell = .0126*cos(x*1.31+d*1.917+.671*sin(x*.816+d*.917))
        return xyz(x,d,level+weight*(ripple+swell+.0052*sin(4.915*d-1.647*x)))
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .026
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .074
    grid_mesh('Inlet',nx,ny,wave,'Fjord')


def quay(line,steps,*,z=.027):
    b = city_parts()
    for j in range(steps):
        x,y = line(j/steps)
        u,v = line((j+1)/steps)
        w = hypot(u-x,v-y)
        a = atan2(v-y,u-x)
        def row(width,lo,hi,m):
            points = [(*rotate((x+u)*.5,(y+v)*.5,a,p*w*.5,q*width*.5),h)
                      for h in (lo,hi) for p,q in ((-1,-1),(1,-1),(1,1),(-1,1))]
            b.add(points,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),
                          (2,3,7,6),(3,0,4,7)],m)
        row(.271,level-.34,z,stone)
        row(.321,z-.077,z+.036,golden)
        row(.317,level-.191,level+.117,mortar)
    place(b,'Pegnitz • Kaimauer')


def islet(v):
    # The Henkerturm's rounded nose, boat landing and the wider island behind.
    t = min(1.,max(0.,(v-tip)/3.63))
    f = min(1.,max(0.,(v-10.)/6.778))
    return insel[0]+bend(v)-.7*f, .786+1.17*t+.7*f


def banks():
    group('06  •  Pegnitz')
    flow()
    turns = (-28.,10.,mouth)
    def terrace(s):
        """Paving from the quay to the side of the frame, up to the first street of the kit's city."""
        def depth(v):
            return river(bank(s,v),v)[1]
        # Pin a row at every corner of the masonry edge.
        rows = [-122.]
        for end in (*(depth(v) for v in turns if depth(v)<seam),seam):
            start = rows[-1]
            steps = max(1,round((end-start)/2.181))
            rows.extend(start+(end-start)*j/steps for j in range(1,steps+1))
        def p(i,j):
            d = rows[j]
            lo,hi = -140.,60.
            for _ in range(40):
                v = (lo+hi)*.5
                lo,hi = (v,hi) if depth(v)<d else (lo,v)
            x = river(bank(s,v),v)[0]
            x0,x1 = sorted((x,s*max(lens.reach(d)+2.,41.)))
            return xyz(x0+(x1-x0)*i/24,d,0.)
        grid_mesh('Road bed',24,len(rows)-1,p,paving)
    terrace(-1)
    terrace(1)
    b = city_parts()
    for s in (-1,1):
        for start,end in zip((-130.,*turns),turns):
            def side(t):
                v = start+t*(end-start)
                return bank(s,v),v
            quay(side,round((end-start)/1.61))
            u,v = side(1.)
            b.vertical(u,v,level-.274,.054,.189,stone,n=8)
            b.vertical(u,v,-.063,.081,.227,golden,n=8)
    place(b,'Pegnitz • Eckpfeiler')
    def island(i,j):
        v = tip+(mouth-tip)*j/63
        c,w = islet(v)
        return xyz(*river(c+w*(i/5-1.),v),0.)
    grid_mesh('Road bed',10,63,island,paving)
    for s in (-1,1):
        def rim(t):
            v = tip+(mouth-tip)*t
            c,w = islet(v)
            return c+s*w,v
        quay(rim,63)
    quay(lambda t:(insel[0]+1.572*(t-.5),tip),3)


def brace(b,x,y,z,u,h,w,depth,m=red):
    """A square-sawn diagonal in a facade plane."""
    length = hypot(u-x,h-z)
    tx,tz = (h-z)*w*.5/length,(x-u)*w*.5/length
    polygon(b,[(x+tx,z+tz),(u+tx,h+tz),(u-tx,h-tz),(x-tx,z-tz)],
            y-depth*.5,depth,m)


def opening(b,x,y,z,w,h,m,frame=beam,*,bars=2,rows=3,shutters=False):
    pane(b,x,y-.007,z,w,h,shade)
    pane(b,x,y-.014,z+.034,w-.064,h-.066,m)
    for s in (-1,1):
        b.block(x+s*.5*w,y-.033,z+.5*h,.056,.09,h+.058,frame)
        if shutters:
            b.block(x+s*.694*w,y-.048,z+.5*h,.289*w,.071,h+.034,green)
    b.block(x,y-.042,z,w+.141,.127,.067,frame)
    b.block(x,y-.034,z+h,w+.094,.107,.062,frame)
    for j in range(1,bars):
        b.block(x+w*(j/bars-.5),y-.029,z+.5*h,.032,.041,h,frame)
    for j in range(1,rows):
        b.block(x,y-.033,z+h*j/rows,w,.046,.026,frame)


def courses(b,x,y,z,w,h,seed,n=8):
    """A scattering of differently coloured stones over the masonry courses."""
    r = Random(seed)
    step = h/n
    blocks = max(2,round(w/(1.649*step)))
    for j in range(n):
        for i in range(blocks):
            if r.random()<.503:
                continue
            a = max(-w*.5,-w*.5+w*(i-(j%2)*.5)/blocks)
            c = a+w/blocks*(.466 if j%2 and not i else .973)
            b.block(x+(a+c)*.5,y-.017,z+step*(j+.512),c-a,r.uniform(.046,.081),
                    step*.911,r.choice((stone,stone,quoin,golden)))


def archway(b,x,y,z,w,h):
    spring = z+h-.493*w
    arch(b,x,y-.089,z,w,h,.493*w,shade,12)
    for j in range(8):
        u = (j-3.5)*w*.115
        top = spring+sqrt((w*.476)**2-u*u)-.026
        b.block(x+u,y-.101,(z+top)*.5,w*.106,.023,top-z,beam if j%3 else dark)
    for j in range(3):
        b.block(x,y-.129,z+(j+.7)*h*.241,w*.948,.033,.053,iron)
    disc(b,x+w*.226,y-.144,z+.418,.037,gilt,8)
    archivolt(b,x,y-.186,spring,w*.504,w*.503,.166,.249,golden,16)
    for j in range(11):
        a = j*pi/10
        r = w*.505
        brace(b,x+r*cos(a),y-.188,spring+r*sin(a),
              x+(r+.167)*cos(a),spring+(r+.167)*sin(a),.024,.037,mortar)
    for s in (-1,1):
        t = x+s*(w+.189)*.5
        b.block(t,y-.066,(spring+z)*.5,.173,.252,spring-z,golden)
        b.block(t,y-.103,spring,.214,.287,.104,stone)
    b.block(x,y-.109,z+h+.067,.171,.218,.226,golden)


def frame_course(b,w,z,h,y,bays,seed,*,rich=True):
    """Close studding with paired knee braces beneath the casements."""
    plate = .092 if rich else .069
    pitch = w/bays
    for k in (0,1):
        b.block(0,y-.019,z+k*h,w+.147,.148,plate*1.331,red)
    for i in range(bays+1):
        x = (i-bays*.5)*pitch
        b.block(x,y-.023,z+h*.5,plate,.117,h,red)
        if i>=bays:
            continue
        u = x+pitch*.5
        if rich:
            b.block(u,y-.016,z+h*.344,pitch,.111,.077,red)
            b.block(u,y-.016,z+h*.828,pitch,.111,.071,red)
            for s in (-1,1):
                brace(b,u,y-.031,z+.013,u+s*pitch*.424,z+h*.317,.064,.097)
        if not rich and not (i+seed)%3:
            for s in (-1,1):
                brace(b,u-s*pitch*.467,y-.024,z+.034,u+s*pitch*.467,
                      z+h-.037,.069,.101)
            continue
        m = panes[(i*4+seed)%len(panes)]
        opening(b,u,y-.029,z+h*.369,pitch*.526,h*.427,m,frame=dark)
        for s in (-1,1):
            brace(b,u+s*pitch*.463,y-.022,z+h*.408,
                  u+s*pitch*.281,z+h*.788,.054,.097)
            if rich:
                b.block(u+s*pitch*.313,y-.026,z+h*.571,.046,.101,h*.813,red)


def gable(b,w,y,z,rise):
    """Three receding tiers of loft windows under the principal rafters."""
    polygon(b,[(-w*.5,z),(w*.5,z),(0,z+rise)],y,.213,plaster)
    for s in (-1,1):
        brace(b,s*w*.519,y-.034,z-.063,0,z+rise+.057,.143,.186,dark)
        brace(b,s*w*.501,y-.119,z+.003,0,z+rise,.058,.082,red)
        brace(b,s*w*.418,y-.007,z+.037,s*w*.061,z+rise*.739,.063,.081)
    for j in range(3):
        t = j/3
        span = w*(1-t)
        step = rise/3
        b.block(0,y-.066,z+t*rise,span+.064,.177,.109,red)
        count = 3-j
        for i in range(count):
            x = w*.218*(i-(count-1)*.5)
            if j<2:
                opening(b,x,y-.054,z+t*rise+.244,w*.095,step*.463,
                        (amber,evening,'smoke')[(i+j)%3],frame=dark,rows=2)
            else:
                pane(b,0,y-.047,z+t*rise+.131,.334,.346,shade)
            for s in (-1,1):
                b.block(x+s*w*.069,y-.052,z+t*rise+.5*step,
                        .064,.146,step*(.594 if j==2 else 1.),red)
        for s in (-1,1):
            x = s*span*.266
            height = min(step,rise*(span*.5-abs(x))/(w*.5))
            b.block(x,y-.042,z+t*rise+height*.5,.07,.116,height,red)
            brace(b,s*span*.482,y-.063,z+t*rise+.02,x,
                  z+t*rise+height*.823,.065,.081)
    b.block(0,y-.097,z+rise*.928,.087,.154,rise*.177,red)


def finial(b,x,y,z,h):
    b.vertical(x,y,z,z+h,.031,iron,.011,n=6)
    egg(b,x,y,z+h*.594,.086*h,.117*h,gilt)
    b.tube((x-.216*h,y,z+h*.741),(x+.197*h,y,z+h*.741),.021,gilt,n=5)


def store_front():
    group('07  •  Weinstadel')
    b = city_parts()
    d = back_wall-front
    b.block(0,d*.5,.331,4.611,d,2.708,stone)
    courses(b,0,0,level,4.607,2.399,711,10)
    for j in (0,1,3):
        x = (j-1.5)*1.081
        opening(b,x,-.078,1.014,.461,.443,('cool','curtain',amber,'smoke')[j],
                frame=golden,rows=1)
        for i in (-1,0,1):
            b.block(x+i*.119,-.133,1.229,.022,.044,.427,iron)
    archway(b,.541,0,.026,.817,1.374)
    b.block(-1.364,-.079,.267,.426,.127,.463,golden)
    for s in (-1,1):
        for j in range(9):
            b.block(s*2.214,-.041,level+(j+.5)*.268,
                    .317 if j%2 else .227,.143,.242,golden if j%2 else quoin)
    for k in range(2):
        w = 4.907+.172*k
        z = 1.681+1.311*k
        y = -.129-.099*k
        b.block(0,d*.5,z+.656,w,d-2*y,1.312,plaster)
        frame_course(b,w,z,1.311,y,4,4*k)
        for j in range(13):
            x = w*(j-6)/12
            b.block(x,y-.013,z-.067,.117,.237,.173,dark)
        b.block(0,y-.021,z,w+.101,.207,.093,dark)
    gable(b,5.119,-.273,4.313,3.144)
    place(b,'Weinstadel • Westgiebel',warehouse,front)
    wash('Weinstadel',(warehouse+1.82,front-4.741,1.207),
         (warehouse,front,3.768),216,4.126,'ffd492')


def walkway():
    """Two long overhanging galleries with board parapets facing the water."""
    b = city_parts()
    length = back_wall-front
    courses(b,0,0,level,length,2.373,813,10)
    for j in range(8):
        x = length*(j-3.5)/8
        opening(b,x,-.067,.527,.447,.631,panes[j],frame=golden,bars=1,rows=2)
        for s in (-1,0,1):
            b.block(x+s*.131,-.113,.843,.026,.039,.579,iron)
        brace(b,x-.096,-.214,.883,x+.147,1.618,.173,.354,dark)
        b.tube((x,-.016,.726),(x,-.877,1.639),.091,dark,.081,n=5)
    for k in range(2):
        z = 1.681+1.311*k
        y = -.149-.086*k
        edge = -.923-.076*k
        frame_course(b,length,z,1.311,y,9,k+3,rich=False)
        b.block(0,(y+edge)*.5,z,length+.296,y-edge+.136,.133,dark)
        b.block(0,edge,z+.249,length+.249,.087,.424,beam)
        b.block(0,edge,z+.483,length+.333,.184,.092,dark)
        for j in range(74):
            x = (length+.136)*(j-36.5)/74
            b.block(x,edge-.057,z+.277,(length+.136)/74-.012,.047,.338,
                    boards if j%4 else beam)
        count = 10
        span = (length+.193)/count
        for j in range(count+1):
            x = (j-count*.5)*span
            b.block(x,edge-.043,z+.667,.119,.139,1.313,dark)
            b.block(x,edge-.061,z+.49,.144,.191,.139,beam)
            b.block(x,edge-.013,z+1.256,.17,.174,.186,red)
            for s in (-1,1):
                if 0<=j+.5*s<=count:
                    brace(b,x,edge-.027,z+.977,x+s*span*.294,z+1.296,
                          .081,.129,dark)
            b.block(x,(edge+y)*.5,z-.052,.129,y-edge+.306,.139,dark)
        for s in (-1,1):
            x = s*(length*.5+.103)
            b.block(x,(edge+y)*.5,z+.263,.107,y-edge,.391,boards)
            b.block(x,(edge+y)*.5,z+.467,.131,y-edge+.08,.084,dark)
    b.block(0,-.648,4.312,length+.428,1.09,.126,dark)
    place(b,'Weinstadel • Laubengänge',warehouse+2.306,(front+back_wall)*.5,0.,pi/2)
    wash('Laube',(-.272,-3.436,1.474),(north,-2.861,2.127),123,3.171)


def dormer(b,x,y,z,w,depth,h,m):
    # The little shed roof rises into the main slope.
    b.block(x,y+depth*.5,z+h*.5,w,depth,h,beam)
    opening(b,x,y-.012,z+.053,w*.721,h*.694,m,frame=dark,rows=1)
    q = w*.596
    front_z = z+h+.012
    rear_z = front_z+.277*depth
    top = [(x-q,y-.089,front_z),(x+q,y-.089,front_z),
           (x+q,y+depth,rear_z),(x-q,y+depth,rear_z)]
    panel(b,top,fired)
    b.tube(top[0],top[1],.042,dark,n=5)
    for s in (-1,1):
        a = x+s*w*.499
        side = [(a,y,front_z),(a,y+depth,front_z),(a,y+depth,rear_z)]
        panel(b,side if s>0 else side[::-1],beam)


def long_roof():
    b = city_parts()
    d = back_wall-front
    ridge = 7.473
    eaves = [(0,ridge),(2.636,4.323),(3.446,4.062)]
    for s in (-1,1):
        steps = eaves if s==1 else eaves[:2]+[(2.838,4.236)]
        for (x,z),(u,t) in zip(steps,steps[1:]):
            a = [(s*x,-.399,z),(s*u,-.399,t),(s*u,d+.389,t),(s*x,d+.389,z)]
            panel(b,a if s>0 else a[::-1],fired)
            for i,j in ((0,1),(1,2),(2,3)):
                b.tube(a[i],a[j],.061,dark,n=6)
        # Separate tile courses along the pitch, interrupted by shed dormers.
        for j in range(20):
            x = s*2.636*(j+.501)/20
            z = ridge+(4.323-ridge)*(j+.501)/20
            b.tube((x,-.346,z),(x,d+.381,z),.027,
                   tiles if (j%5 in (1,2)) else fired,n=5)
        for j in range(34):
            y = (d+.719)*(j+.5)/34-.348
            b.tube((s*2.61,y,4.28),(s*steps[-1][0],y,steps[-1][1]-.071),
                   .052,dark,n=5)
    b.tube((0,-.441,ridge),(0,d+.441,ridge),.094,tiles,n=8)
    for j in range(3):
        y = d*(.201+.341*j)
        b.block(-.474,y,7.291,.382,.414,1.323,stone)
        b.block(-.474,y,7.934,.43,.481,.116,quoin)
        b.block(-.474,y,8.027,.457,.493,.079,tiles)
        for t in (-1,1):
            b.vertical(-.474,y+.101*t,8.037,8.221,.081,dark,n=7)
    place(b,'Weinstadel • Satteldach',warehouse,front)
    for s in (-1,1):
        b = city_parts()
        for k in range(3):
            count = 7-2*k
            for j in range(count):
                x = (d-.921)*(j-(count-1)*.5)/count
                q = 2.346-.758*k
                z = ridge-q*(ridge-4.323)/2.636-.041
                dormer(b,x,-q,z,.912-.104*k,.827-.119*k,.497-.051*k,
                       panes[(j+2*k+3)%9] if j%3 else 'cool')
        place(b,'Weinstadel • Schleppgauben',warehouse,(front+back_wall)*.5,0.,s*pi/2)
    b = city_parts()
    gable(b,5.091,-.218,4.313,3.144)
    for j in range(2):
        frame_course(b,4.974,1.681+1.311*j,1.311,-.183-.061*j,4,j)
    place(b,'Weinstadel • Ostgiebel',warehouse,back_wall,0.,pi)


def tent(b,w,d,z,h,m=tiles):
    corners = [(w*s*.5,d*t*.5,z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    crown = (0,0,z+h)
    b.add(corners+[crown],[(i,(i+1)%4,4) for i in range(4)],m)
    for i in range(4):
        b.tube(corners[i],crown,.044,fired,n=6)
        b.tube(corners[i],corners[(i+1)%4],.048,dark,n=5)
    finial(b,0,0,z+h-.043,.371)


def wasserturm():
    group('08  •  Wasserturm')
    w,d = 2.736,2.687
    b = city_parts()
    b.block(0,0,1.511,w,d,5.132,stone)
    b.block(0,0,5.417,w+.051,d+.086,2.777,quoin)
    for z,t,k,m in ((-.453,.129,.167,mortar),(.078,.181,.154,golden),
                    (3.996,.057,.119,golden),(4.11,.109,.127,stone),
                    (5.271,.073,.113,stone),(6.618,.144,.136,quoin),
                    (6.749,.088,.197,golden),(6.817,.084,.286,dark)):
        b.block(0,0,z,w+k,d+k,t,m)
    tent(b,w+.477,d+.417,6.831,1.246,fired)
    place(b,'Wasserturm • Buckelquader',*turm)
    for j in range(4):
        b = city_parts()
        span,y = (w,-d*.5) if j%2==0 else (d,-w*.5)
        courses(b,0,y,.224,span-.162,3.651,318+j,13)
        for s in (-1,1):
            for k in range(24):
                length = .221 if k%2 else .329
                z = .201+.261*k
                b.block(s*(span*.5+.04-.5*length),y-.053,z+.116,
                        length,.161,.246,stone if k%3 else golden)
        for k in range(3):
            x = (-.327,.364,-.327)[k]
            t = 1.388+.969*k
            pane(b,x,y-.064,t,.134,.458,shade)
            b.block(x,y-.086,t+.449,.317,.157,.063,quoin)
            b.block(x,y-.086,t,.256,.147,.049,golden)
        for k in range(3):
            x = (k-1)*.747
            opening(b,x,y-.058,4.429,.341,.628,panes[(j*2+k+1)%9],
                    frame=golden,bars=1,rows=2)
            b.block(x,y-.083,5.131,.587,.171,.088,stone)
            opening(b,x,y-.066,5.636,.354,.507,panes[(j*3+2*k+2)%9],
                    frame=stone,bars=1,rows=2)
            pane(b,x,y-.071,6.339,.183,.167,shade)
        for k in range(8):
            b.block((k-3.5)*span/8,y-.127,6.691,.117,.189,.246,dark)
        place(b,'Wasserturm • Schießscharten',*turm,0,j*pi*.5)
    # The short link from the half-timbered East gable.
    b = city_parts()
    b.block(0,0,2.394,1.719,1.394,1.323,plaster)
    for s in (-1,1):
        p = [(0,-.817,3.676),(s*.937,-.817,3.027),(s*.937,.817,3.027),(0,.817,3.676)]
        panel(b,p if s>0 else p[::-1],tiles)
        b.block(s*.853,0,2.962,.113,1.559,.147,dark)
        b.block(s*.853,0,1.761,.173,1.559,.16,beam)
        b.block(s*.853,0,2.413,.143,.131,1.216,red)
        b.tube((s*.877,-.697,1.807),(s*.877,.666,2.947),.071,red,n=4)
    place(b,'Wasserturm • Übergang',-4.079,4.943)
    u,v = turm
    wash('Wasserturm',(u+2.991,v-3.947,4.234),(u,v,5.776),177,3.019)


def henkerturm():
    """Round face to the river and a flat return onto the island."""
    group('09  •  Henkerturm')
    b = city_parts()
    def outline(r,z):
        path = [(r*cos(pi+i*pi/12),r*sin(pi+i*pi/12),z) for i in range(13)]
        return path+[(r,1.174,z),(-r,1.174,z)]
    for bottom,top,r,m in ((-1.147,-.463,1.104,mortar),(-.468,.061,1.076,quoin),
                            (.053,3.442,1.055,stone),(3.399,3.474,1.137,golden),
                            (3.474,3.571,1.198,dark)):
        rings(b,[outline(r,bottom),outline(r,top)],m)
    eaves = outline(1.273,3.547)
    roof = [(0.,.167,4.651),(0.,.716,4.651)]
    b.add(eaves+roof,[(i,i+1,15) for i in range(12)]+[(12,13,16,15),
          (13,14,16),(14,0,15,16)],tiles)
    for i in (0,3,6,9,12,13,14):
        b.tube(eaves[i],roof[i>12],.041,fired,n=5)
    b.tube(*roof,.049,fired,n=6)
    finial(b,0,.379,4.574,.387)
    place(b,'Henkerturm • Rundung',*insel)
    for i in range(6):
        q = city_parts()
        a = (i-2.5)*pi/6
        for j in range(11):
            if (j+i)%3:
                q.block(.011,-1.039,.181+.294*j,.321+.091*(j%2),.049,.249,
                        golden if (i+j)%4 else quoin)
        if i%2:
            opening(q,0,-1.079,2.44,.279,.427,panes[(1+i)%9],
                    frame=golden,bars=1,rows=1)
        if i in (1,3):
            pane(q,0,-1.083,.716,.113,.372,shade)
            q.block(0,-1.087,1.131,.244,.132,.069,golden)
        q.block(0,-1.074,3.371,.1,.186,.197,dark)
        place(q,'Henkerturm • Fenster',*insel,0,a)
    u,v = insel
    wash('Henkerturm',(u-1.387,v-4.171,.613),(u,v,1.611),91,2.274)


def vault(b,x,r,depth,spring,rise,deck,*,band=.137,count=18):
    """Individual soffit spans and wedge-shaped stones around both mouths."""
    outer = r+band
    for i in range(count):
        a = pi*(1-i/count)
        t = pi*(1-(i+1)/count)
        def point(theta,v,y):
            return x+(r+v)*cos(theta),y,spring+(rise+v)*sin(theta)
        for s in (-1,1):
            y = s*depth*.5
            va,vb = point(a,0,y),point(t,0,y)
            profile = [va,vb,(vb[0],y,deck),(va[0],y,deck)]
            panel(b,profile if s<0 else profile[::-1],stone)
            v = .052 if s<0 else .029
            q = [point(j,rho,y+s*v) for j,rho in ((a-.004,0),(t+.004,0),
                 (t+.004,band),(a-.004,band))]
            panel(b,q if s<0 else q[::-1],stone if i%5==1 else golden)
        # Vault lining, dark enough for the water to mirror the silhouette.
        panel(b,[point(a,0,-depth*.5),point(a,0,depth*.5),
                 point(t,0,depth*.5),point(t,0,-depth*.5)],quoin)
    for s in (-1,1):
        b.block(x+s*(r+band*.5),0,(deck+spring)*.5,band,depth,deck-spring,stone)
        b.block(x+s*(outer-band*.5),0,spring,band*1.299,depth+.13,.116,golden)
        b.block(x,s*(depth*.5+.034),spring+rise+.114,
                band*1.178,.134,band*1.816,stone)


def henkerhaus():
    group('10  •  Henkerhaus')
    b = city_parts()
    left,right = turm[0]+1.294,insel[0]-.929
    length = right-left
    dep = 1.563
    w = length*.5
    for i in range(2):
        x = (i-.5)*w
        vault(b,x,w*.5-.164,dep,.287,1.011,1.647,band=.166)
    for j in range(3):
        x = (j-1)*w
        b.block(x,0,-.331,.341,dep,1.272,stone)
        b.block(x,0,-.442,.417,dep+.119,.334,mortar)
    frieze(b,0,-.789,[(-.926,.477,.677),(.213,.416,.476),(.481,.131,.181)],quoin)
    b.block(0,0,1.652,length,dep+.064,.139,golden)
    b.block(0,0,2.327,length,dep+.091,1.254,plaster)
    frame_course(b,length,1.756,1.184,-dep*.5-.073,5,2,rich=False)
    b.block(0,-dep*.5-.078,1.749,length+.061,.177,.113,dark)
    for j in range(17):
        x = (j-8)*length/17
        b.block(x,-dep*.5-.071,1.721,.119,.247,.136,beam)
    roof = [(x,y,z) for x in (-length*.5,length*.5)
            for y,z in ((-1.094,2.961),(0,3.639),(1.073,2.961))]
    b.add(roof,[(0,3,4,1),(1,4,5,2)],tiles)
    for j in range(3):
        b.tube(roof[j],roof[j+3],.044,fired,n=6)
    for j in (-1,0,1):
        dormer(b,j*1.327,-.826,3.116,.609,.649,.31,panes[j])
    center = (left+right)*.5
    place(b,'Henkerhaus • Doppelbogen',center,insel[1])
    wash('Henkerhaus',(center,2.613,.31),(center,6.451,1.164),104,2.479)
    for u in (center-.5*w,center+.5*w):
        wash('Brückenbogen',(u,6.971,.696),(u,6.711,1.396),3.413,.604)


def lantern(b,x,y,z):
    b.vertical(x,y,z,z+.034,.099,dark,n=6)
    lathe(b,x,y,[(z+.03,.073),(z+.237,.098)],warm,6)
    lathe(b,x,y,[(z+.228,.129),(z+.256,.126),(z+.332,.03)],iron,6)
    for j in range(6):
        a = j*pi/3
        b.tube((x+.073*cos(a),y+.073*sin(a),z+.024),
               (x+.106*cos(a),y+.106*sin(a),z+.242),.011,iron,n=4)


def timber_span(b,w,depth,deck):
    """Walking surface, paired braced trestles and a narrow ridge roof."""
    eave = deck+1.464
    count = 7
    half = depth*.5
    step = w/count
    b.block(0,0,deck-.117,w,depth,.217,dark)
    for i in range(54):
        b.block(w*((i+.5)/54-.5),0,deck-.013,w/54-.013,depth+.127,.067,boards)
    for s in (-1,1):
        y = s*half
        for j in range(3):
            b.block(0,y,deck+.189+j*.127,w,.074,.109,boards if j%2==0 else beam)
        for i in range(count+1):
            x = step*(i-count*.5)
            b.block(x,y,(deck+eave)*.5,.137,.148,eave-deck+.134,dark)
            b.block(x,y,deck+.197,.174,.191,.442,beam)
            for t in (-1,1):
                if 0<=i+t*.5<=count:
                    brace(b,x,y,eave-.484,x+t*step*.411,eave-.049,.114,.129,dark)
            if i<count:
                brace(b,x,y,deck+.117,x+step,deck+.539,.084,.124,dark)
        for t in (deck-.079,deck+.549,eave-.039):
            b.block(0,y,t,w+.144,.179,.139,dark)
        for j in (0,2,5,7):
            x = step*(j-count*.5)
            for t in (-1,1):
                if 0<=j+t<=count:
                    brace(b,x,y,-.399,x+t*.903,deck-.15,.161,.164,dark)
        edge = s*(half+.277)
        roof = [(-w*.5-.08,edge,eave-.04),(w*.5+.08,edge,eave-.04),
                (w*.5+.08,0,eave+.537),(-w*.5-.08,0,eave+.537)]
        panel(b,roof if s<0 else roof[::-1],fired)
        b.tube(roof[0],roof[1],.061,dark,n=6)
        for j in range(29):
            x = (j/28-.5)*w
            b.tube((x,0,eave+.539),(x,edge,eave-.042),.026,tiles,n=4)
    b.block(0,0,eave+.546,w+.179,.083,.094,tiles)
    for j in (0,2,5,7):
        x = step*(j-count*.5)
        if j in (2,5):
            for t in (-1,0,1):
                b.vertical(x,t*half,level-.341,deck-.129,.126,dark,.113,n=8)
            b.block(x,0,deck-.286,.294,depth+.479,.181,beam)
            b.block(x,0,level+.191,.257,depth+.258,.153,dark)
        b.block(x,0,eave-.085,.127,depth+.471,.129,beam)
        b.tube((x,0,eave-.043),(x,0,eave+.521),.053,dark,n=4)
    for j in (1,3,5):
        x = (j-3)*step
        b.vertical(x,0,eave-.217,eave+.424,.017,iron,n=5)
        lantern(b,x,0,eave-.526)
    for s in (-1,1):
        x = s*w*.5
        for t in (-1,1):
            b.tube((x,t*(half+.291),eave-.047),(x,0,eave+.552),.059,dark,n=6)


def henkersteg():
    group('11  •  Henkersteg')
    a = (4.797,8.713)
    b = (south+.087,3.559)
    width = hypot(b[0]-a[0],b[1]-a[1])
    angle = atan2(b[1]-a[1],b[0]-a[0])
    x,y = .5*(a[0]+b[0]),.5*(a[1]+b[1])
    c = city_parts()
    timber_span(c,width,1.016,.526)
    for s in (-1,1):
        c.block(s*(width*.5-.041),0,-.312,.441,1.536,1.371,stone)
        c.block(s*(width*.5-.047),0,.348,.517,1.637,.157,golden)
    for j in range(6):
        t = .526-.0871*j
        for s in (-1,1):
            c.block(s*(width*.5+.179*j+.106),0,t-.296,.186,1.036,.593,stone)
    place(c,'Henkersteg • Holzbrücke',x,y,0.,angle)
    wash('Henkersteg',(x-.279,y-3.221,.234),(x,y,1.231),61,3.436,'ffc688')


facades = ('cream','stone','white','sandstone','white','rose',
           'redbrick','brick','terracotta','cream','ochre','white')
roofs = ('tile','tile','redtile','tile','slate','redtile','tile','zinc')
streets = [District(label,27+141*i,haze) for i,(label,haze) in enumerate((
    ('Unschlittplatz',0.),('Kreuzgasse',.02),('Trödelmarkt',.045)))]


def street_house(r,u,v,w,depth,*,a=0.,edge=False,limit=4.234):
    x,d = river(u,v)
    if abs(x)>38.974 or d< -116.813:
        return
    row = sum(d>t for t in (-7.812,4.162,11.661,17.886,26.431))
    stories = r.choice((2,3,3,4))
    height = r.uniform(.865,1.123)*(1.-.1*row)
    rise = r.uniform(.894,1.427)*height
    h = height*stories
    if d>5.49:
        h = min(h,max(1.067,limit-rise))
    m = r.choice(facades)
    roof = r.choice(roofs)
    h += .051
    bays = max(3,round(w/.786))
    style = r.choice(('front','front','gable','hip'))
    chimneys = r.choice((1,1,2)) if row<4 else r.randrange(2)
    if -15.7<v<0 and north-8.<u<north:
        return
    if u>south and u-bend(v)<south+6.:
        # Leave breaks between the larger blocks for small quayside gardens.
        if any(lo<v<hi for lo,hi in ((-20.,0.),(-38.6,-31.),(-53.,-46.),
                                       (-77.,-64.),(-93.6,-89.))):
            return
        if v> -25.:
            h,stories,rise = 1.699,2,.82
        elif v< -28.:
            h *= .764
            rise *= .933
    if d+.4*depth>seam:
        return
    streets[min(row,2)].house(x,d,-.051,w,depth,h,stories,m,roof,axis+a,style=style,
                              rise=rise,bays=bays,dormers=row<3,chimneys=chimneys)
    if edge:
        streetside(u,v,-.051,w,depth,h,stories,bays,rise,a,style)


def old_town():
    """The last rows in full detail. The kit's city takes over behind them."""
    group('13  •  Trödelmarkt')
    r = Random(7273)
    for i in range(5):
        v = 10.914+3.81*i
        for start,beyond in ((-52.618,bank(-1,v+1.637)-.491),(bank(1,v-1.641)+.462,43.697)):
            u = start+r.uniform(.104,.797)
            while u+1.523<beyond:
                width = min(beyond-u,r.uniform(1.727,3.448))
                depth = r.uniform(2.071,3.064)
                street_house(r,u+.5*width,v+r.uniform(-.084,.09),width,depth)
                u += width+r.choice((.193,.173,.208,.436,.719))
    # Low roofs on the island, so that the town shows above them.
    for v,w,dep in ((11.281,2.237,2.313),(14.599,2.883,2.568)):
        street_house(r,islet(v)[0],v,w,dep,a=-.187,edge=True,limit=3.1)


def blocks():
    """Courts along the two banks with a break at each bridge landing."""
    group('14  •  Sebald und Lorenz')
    r = Random(7831)
    for sign in (-1,1):
        for i in range(8):
            row = i*5.738
            side = north if sign<0 else south
            u0 = side+sign*(row+4.627)
            for start,stop in ((-114.431,-72.774),(-67.536,-29.233),(-22.604,8.924)):
                if start> -24. and i==0:
                    stop = -12.146 if sign<0 else -8.913
                if sign<0 and i==1 and start> -24.:
                    stop = -9.313
                v = start+r.uniform(.243,.536)
                while v+2.517<stop:
                    w = min(stop-v,r.uniform(2.713,4.273))
                    dep = r.uniform(3.471,4.917)
                    t = v+w*.5
                    u = u0+bend(t)+r.uniform(-.091,.107)
                    near = i==0 and -93.<v< -3.
                    near |= sign>0 and i==1 and -85.<v< -28. and abs(river(u,t)[0])<22.
                    street_house(r,u,t,w,dep,a=-sign*pi*.5,edge=near)
                    v += w+r.choice((.194,.166,.422,.821))


def streetside(u,v,z,w,dep,h,stories,bays,rise,a,style):
    """Narrow houses beside the river, with projecting eaves and struts."""
    b = city_parts()
    r = Random(round(u*149+v*381))
    wood = r.choice((red,dark,beam))
    y = -dep*.5
    if style=='front':
        polygon(b,[(-w*.5,h),(w*.5,h),(0,h+rise)],y-.063,.124,plaster)
        for s in (-1,1):
            brace(b,s*w*.514,y-.067,h,0,h+rise+.014,.108,.146,wood)
            brace(b,s*w*.368,y-.073,h,s*w*.117,h+rise*.661,.071,.102,wood)
        b.block(0,y-.076,h+.406*rise,w*.602,.072,.054,wood)
        pane(b,0,y-.126,h+.107*rise,.424,.321*rise,'cool')
        b.block(0,y-.094,h+rise*.481,.057,.107,.926*rise,wood)
    step = h/stories
    pitch = w/bays
    width = min(.46*pitch,.45*step)
    for j in range(stories):
        t = j*step
        b.block(0,y-.034,t+step,w+.046,.137,.077,wood)
        for i in range(bays):
            x = (i+.5)*pitch-.5*w
            if j>0:
                b.block(x-pitch*.5,y-.036,t+.5*step,.082,.091,step,wood)
                if (i+j)%3!=1:
                    s = 1 if i%2 else -1
                    brace(b,x+s*pitch*.469,y-.024,t+.077,
                          x+s*pitch*.264,t+.782*step,.057,.087,wood)
            b.block(x,y-.046,t+.211*step,width+.133,.093,.054,stone)
            b.block(x,y-.031,t+.527*step,.026,.053,.546*step,wood)
            b.block(x,y-.039,t+.624*step,width,.049,.026,wood)
        b.block(w*.5-.042,y-.046,t+.5*step,.086,.087,step,wood)
    for s in (-1,1):
        b.block(s*w*.344,y-.112,h-.261,.096,.176,.297,dark)
    if a< -1.:
        # The south bank presents the backs and returns to the near camera.
        for j in range(stories):
            t = step*(j+1)
            b.block(w*.5,0,t,.137,dep+.143,.082,wood)
            returns = max(2,round(dep*bays/w))
            for i in range(returns):
                v0 = (i/returns-.5)*dep
                b.block(w*.5+.023,v0,t-.5*step,.071,.081,step,wood)
                b.block(w*.5+.027,v0+.5*dep/returns,t-.779*step,.081,width+.127,.059,wood)
            b.block(0,-y,t,w+.179,.126,.095,wood)
            for i in range(bays):
                x = (i+.5)*pitch-.5*w
                b.block(x,-y+.027,t-.481*step,width+.094,.067,.632*step,plaster)
                b.block(x,-y+.076,t-.481*step,width,.039,.539*step,panes[(i+j*3)%9])
                b.block(x,-y+.094,t-.472*step,.039,.031,.586*step,wood)
                b.block(x,-y+.094,t-.38*step,width,.039,.037,wood)
                b.block(x-pitch*.5,-y+.014,t-step*.5,.081,.111,step,wood)
        if style=='front':
            for s in (-1,1):
                brace(b,s*w*.514,-y+.047,h,0,h+rise+.014,.108,.146,wood)
                brace(b,s*w*.339,-y+.037,h,s*w*.099,h+rise*.738,.071,.102,wood)
            b.block(0,-y+.038,h+.981*rise*.5,.081,.091,rise,wood)
    place(b,'Kreuzgasse • Streben',u,v,z,a)


main_span = -25.879
chain_span = -70.067


def approach(b,w,dep,top,length):
    for s in (-1,1):
        pts = [(s*(w*.5+x),y,z) for y in (-dep*.5,dep*.5)
               for x,z in ((0,-.071),(length,-.071),(length,.034),(0,top))]
        fs = [(0,1,2,3),(7,6,5,4),(3,2,6,7),(1,5,6,2)]
        b.add(pts,fs if s>0 else [f[::-1] for f in fs],paving)
        for t in (-1,1):
            b.tube((s*w*.5,t*dep*.5,top),(s*(w*.5+length),t*dep*.5,.034),
                   .086,stone,n=6)


def maxbruecke():
    group('15  •  Maxbrücke')
    b = city_parts()
    w = south-north
    pitch = w/3
    deck = .839
    dep = 2.579
    for j in (-1,0,1):
        vault(b,j*pitch,pitch*.5-.217,dep,-.369,.916,deck,band=.221,count=27)
    for i in range(4):
        x = (i-1.5)*pitch
        b.block(x,0,-.761,.494,dep+.131,.869,stone)
        for s in (-1,1):
            frieze(b,x,s*(dep*.5+.048),[(-1.144,.592,.713),(-.529,.589,.713),
                   (.081,.419,.617),(.481,.317,.116)],quoin)
            b.block(x,s*dep*.5,deck+.271,.283,.337,.643,stone)
            b.block(x,s*dep*.5,deck+.613,.371,.398,.084,golden)
            if i in (1,2) and s<0:
                b.vertical(x,s*dep*.5,deck+.621,deck+1.164,.038,iron,n=7)
                lantern(b,x,s*dep*.5,deck+1.16)
    for s in (-1,1):
        y = s*dep*.5
        b.block(0,y,deck,w+.341,.311,.149,golden)
        b.block(0,y,deck+.536,w,.079,.061,iron)
        b.block(0,y,deck+.123,w,.067,.066,iron)
        for i in range(54):
            x = (i+.5-27)*w/54
            b.block(x,y,deck+.336,.029,.039,.419,iron)
            for t in (-1,1):
                brace(b,x-.133,y,deck+.331,x,deck+.331+t*.159,.022,.031,iron)
                brace(b,x+.133,y,deck+.331,x,deck+.331+t*.159,.022,.031,iron)
    b.block(0,0,deck,w+.091,dep,.118,paving)
    approach(b,w+.078,dep,deck+.059,3.451)
    place(b,'Maxbrücke • Sandsteinbogen',(north+south)*.5,main_span)
    for i in (-1,1):
        u = (north+south)*.5+i*pitch*.5
        wash('Leuchten',(u,main_span-1.176,2.311),(u,main_span-.433,.831),13,1.661)


def kettensteg():
    group('16  •  Kettensteg')
    b = city_parts()
    w = south-north+.086
    for i in range(76):
        b.block((i+.5-38)*w/76,0,.343,w/76-.011,1.073,.113,boards)
    for s in (-1,1):
        y = s*.49
        b.block(0,y,.287,w+.173,.124,.177,iron)
        b.block(0,y,.873,w+.134,.067,.067,iron)
        for j in (-1,0,1):
            x = j*(w*.5-.139)
            b.vertical(x,y,-.981,.239,.243,stone,.184,n=8)
            b.block(x,y,1.377,.181,.196,2.226,iron)
            b.block(x,y,2.469,.277,.267,.164,green)
            egg(b,x,y,2.611,.079,.139,gilt,6)
            if s>0:
                b.block(x,0,2.437,.169,1.11,.136,iron)
        for j in (-1,0):
            def chain(t):
                return (j+t)*(w*.5-.139),y,2.437-5.471*t*(1.-t)
            wire(b,[chain(i/18) for i in range(19)],.039,iron,5)
            for i in range(1,18):
                x,_,z = chain(i/18)
                b.vertical(x,y,.361,z,.019,iron,n=5)
    approach(b,w,1.073,.394,1.41)
    place(b,'Kettensteg • Eisenketten',(north+south)*.5+bend(chain_span),chain_span)


bark = 'Rinde'
surface(bark,'704529',.82,texture=('301d19',(12,11,.721),.016))
leaves = {
    'lime': ('1f361f','36461c','687627','80a225','c7bf46'),
    'oak': ('1c3022','2a411b','3a6018','689225','95a72d'),
    'willow': ('43471c','60691e','8f922e','b5b43d','ced949'),
    'elm': ('213224','3f5626','627125','9d962c','d4b546'),
    'distant': ('425435','596c3f','81914f','979d5d','adb572'),
    'bush': ('192b20','224026','356120','65861e','7ea329'),
    'pink': ('8d1e45','c33067','df4b68','f5788a','ffbba9'),
    'gold': ('a74b29','da6623','e58222','ffb434','ffce52'),
    'white': ('ce966e','e4b387','f6dcb1','fff5d5','fffeed')}
for family in leaves.values():
    for pigment in family:
        foliage('Pegnitz '+pigment,pigment)


def tint(kind,i):
    return 'Pegnitz '+leaves[kind][i]


def crown(c,p,w,r,kind,count):
    """Faceted core, then a broken outline of leaves projecting beyond it."""
    rows = []
    for i,(z,k) in enumerate(((-.863,.381),(-.236,.824),(.51,.756),(.91,.294))):
        side = []
        for j in range(7):
            a = 2*pi*(j+.217*i)/7
            t = w*k*r.uniform(.837,1.117)
            side.append(p+Vector((cos(a)*t,sin(a)*t,w*(z+.081*cos(a*3)))))
        rows.append(side)
    rings(c,rows,tint(kind,r.choice((0,1,1,2))))
    for j in range(count):
        a = 2.399*j+r.uniform(-.37,.41)
        z = r.uniform(-.946,1.)
        t = w*sqrt(1.-z*z)
        ray = Vector((t*cos(a),t*sin(a),w*z))*r.uniform(.961,1.199)
        side = w*Vector((-.187*sin(a),.187*cos(a),r.uniform(-.102,.118)))
        mid = p+ray*.747+up*w*.133
        mat = r.choice((1,2,2,3,3,4)) if z>.073 else r.choice((0,1,1,2,3))
        panel(c,[p+ray*.329,mid-side,p+ray,mid+side],tint(kind,mat))


def tree(u,v,h,kind='lime',detail=1,*,z=None):
    r = Random(round(u*1127+v*1213))
    b,c = city_parts(),city_parts()
    if z is None:
        z = 0.
    trunk = Vector((.027*h,-.011*h,.353*h))
    b.tube((0,0,-.059),trunk,.043*h,bark,.024*h,n=8)
    c.tube(trunk,trunk+Vector((-.052*h,.046*h,.431*h)),.022*h,bark,.006*h,n=6)
    for j in range(9+6*detail):
        a = j*2.399+r.uniform(-.189,.212)
        t = j/(8+6*detail)
        dist = h*(.214+.057*sin(pi*t)-.19*t**3)*r.uniform(.647,1.096)
        p = Vector((dist*cos(a),dist*sin(a),h*(.441+.451*t)))
        fork = p.lerp(trunk,.417)-up*.047*h
        c.tube(trunk,fork,.012*h,bark,.008*h,n=6)
        c.tube(fork,p,.008*h,bark,.003*h,n=5)
        crown(c,p,h*r.uniform(.128,.197),r,kind,26+49*detail)
    place(b,'Altstadt • Äste',u,v,z)
    ob = place(c,'Linden canopy • Pegnitz',u,v,z)
    ob['breeze'] = .364


def willow(u,v,h):
    """Low overhanging branches and narrow leaves on pendant shoots."""
    b,c = city_parts(),city_parts()
    r = Random(round(u*351+v*281))
    root = Vector((0.,0.,-.084))
    trunk = Vector((.123,.141,.393*h))
    b.tube(root,trunk,h*.051,bark,h*.029,n=9)
    for i in range(15):
        a = i*2.399+r.uniform(-.192,.198)
        t = i/14
        rad = h*(.391-.281*t)*r.uniform(.847,1.051)
        p = Vector((cos(a)*rad,sin(a)*rad,h*(.522+.327*t)))
        fork = trunk.lerp(p,.436)+up*h*r.uniform(.036,.127)
        c.tube(trunk,fork,h*.018,bark,h*.012,n=6)
        c.tube(fork,p,h*.012,bark,h*.005,n=5)
        crown(c,p,h*r.uniform(.128,.181),r,'willow',64)
        for j in range(18):
            angle = a+r.uniform(-1.267,1.267)
            ray = Vector((cos(angle),sin(angle),0))
            side = Vector((-sin(angle),cos(angle),0))
            width = h*r.uniform(.052,.211)
            depth = max(h*.122,p.z+r.uniform(-.643,.394))
            bend_angle = r.uniform(-.11,.146)
            def twig(t):
                arch = 1-(1-t)**3
                swish = sin(t*5.271+a)*.037+bend_angle*t
                return p+ray*width*arch+side*width*swish+up*(width*.51*arch-depth*t*t)
            wire(c,[twig(k/8) for k in range(9)],h*.0037,tint('willow',1),4)
            for k in range(14):
                t = (k+r.random())/14
                base = twig(t)
                reach = r.uniform(.082,.167)*h
                p1 = base+ray*reach*.299+side*reach*(.437 if k%2 else -.437)
                p2 = p1-up*reach*.603
                f = (side+ray)*reach*.066
                panel(c,[base,p1-up*reach*.211-f,p2,p1-up*reach*.211+f],
                      tint('willow',r.choice((1,2,2,3,3,4))))
    place(b,'Trauerweide • Stamm',u,v)
    ob = place(c,'Linden canopy • Trauerweide',u,v)
    ob['breeze'] = .517


def tree_rows():
    group('17  •  Bäume an der Pegnitz')
    willow(north-2.736,-13.928,2.596)
    willow(south+1.066,-15.749,2.411)
    for u,v,h,kind in ((-9.861,-6.611,4.021,'oak'),(-11.591,-3.562,4.79,'lime'),
                       (-13.442,2.497,4.337,'elm'),(-9.686,4.763,3.732,'lime'),
                       (-6.751,7.237,4.013,'oak'),(14.934,-2.213,2.786,'elm'),
                       (15.443,.704,3.866,'oak'),(13.012,6.637,3.121,'lime'),
                       (16.583,5.713,3.547,'elm'),(4.851,9.493,2.218,'lime')):
        tree(u,v,h,kind,2)
    for u,v,h in ((-33.63,8.998,3.713),(-19.852,10.626,3.112),(-14.035,8.167,3.74),
                  (15.824,14.508,3.282),(22.113,15.091,3.272)):
        tree(u,v,h,'distant',1)
    for i,v in enumerate((-13.169,-16.614,-32.617,-36.741,-47.494,
                          -51.734,-65.829,-74.491,-92.716)):
        u = south+bend(v)+4.641
        tree(u,v,3.471+.414*cos(i*1.636),('oak','elm','lime')[i%3],1)
    for i in range(19):
        v = -19.113-i*4.718
        if abs(v-chain_span)<2.53 or abs(v-main_span)<3.31:
            continue
        for s in (-1,1):
            u = (north if s<0 else south)+bend(v)+s*1.031
            tree(u,v,3.063+.581*cos(i*1.399+s),('lime','elm','oak')[i%3],1)


def geraniums(u,v,z,width,a,kind):
    b,c = city_parts(),city_parts()
    r = Random(round(u*291+v*1123+z*453))
    b.block(0,0,.083,width,.221,.147,boards)
    b.block(0,-.016,.166,width+.047,.247,.043,dark)
    for s in (-1,1):
        b.block(width*.392*s,-.021,.074,.033,.246,.184,iron)
    for i in range(round(width*13)):
        x = width*r.uniform(-.526,.526)
        p = Vector((x,r.uniform(-.121,.078),r.uniform(.126,.238)))
        crown(c,p,r.uniform(.107,.147),r,'bush',18)
        q = p+Vector((.046,-.076,r.uniform(.022,.131)))
        crown(c,q,r.uniform(.061,.107),r,'white' if i%4==0 else kind,19)
        if i%2==0:
            t = p+Vector((.061,-.113,-.101))
            crown(c,t,.093,r,'bush',9)
            crown(c,t+Vector((.021,-.081,.022)),.069,r,kind,11)
    place(b,'Blumenkasten',u,v,z,a)
    ob = place(c,'Quayside planting • Geranien',u,v,z,a)
    ob['breeze'] = .254


def cellar():
    """Small wrought sign with a bunch of grapes over the low wine-cellar door."""
    group('18  •  Am Weinstadel')
    b = city_parts()
    for x in (-.279,1.472):
        b.tube((x,0,1.43),(x,-.412,1.43),.031,iron,n=5)
        b.tube((x,0,1.164),(x,-.297,1.43),.027,iron,n=5)
        b.vertical(x,-.312,1.314,1.458,.029,iron,n=5)
        lantern(b,x,-.296,1.041)
    b.block(-1.343,-.127,.93,.851,.161,.769,dark)
    b.block(-1.343,-.223,.93,.762,.043,.688,green)
    for j in range(3):
        for i in range(3-j):
            x = -1.342+(i-(2-j)*.5)*.104
            egg(b,x,-.261,1.011-j*.115,.05,.071,gilt,6)
    b.tube((-1.343,-.251,1.034),(-1.284,-.251,1.227),.024,gilt,n=5)
    for s in (-1,1):
        b.tube((-1.344,-.241,1.123),(-1.344+s*.156,-.247,1.18),.054,gilt,.013,n=6)
    place(b,'Weinstadel • Trauben',warehouse,front)
    for j in range(4):
        geraniums(warehouse+(j-1.5)*1.227,front-.299,2.002,.707,0.,
                  'pink' if j%3 else 'gold')
    for j in (1,3,4,6,7,9):
        v = front+(back_wall-front)*(j+.5)/10
        geraniums(warehouse+3.399,v,1.978,.933,pi/2,'pink' if j%2 else 'gold')
    for j in (-2,0,2):
        geraniums(.168+j*.891,insel[1]-.959,2.036,.691,0.,'pink')
    wash('Kellertür',(warehouse+.529,front-1.67,1.326),
         (warehouse+.318,front,.461),17,1.276)


def balustrade(u,v,run,a):
    b = city_parts()
    n = round(run/1.138)
    for i in range(n+1):
        x = run*(i/n-.5)
        b.vertical(x,0,.014,.406,.028,iron,n=6)
        b.vertical(x,0,.041,.153,.049,iron,n=6)
        egg(b,x,0,.421,.047,.061,iron,6)
        if i<n:
            wire(b,[(x+(run/n)*j/6,0,.366-.179*sin(pi*j/6))
                    for j in range(7)],.013,iron,4)
    place(b,'Ufergeländer',u,v,0.,a)


def street_lamp(u,v):
    b = city_parts()
    lathe(b,0,0,[(.011,.095),(.128,.092),(.231,.057),(.31,.041),
                 (1.29,.026),(1.354,.063),(1.381,.081)],iron,8)
    b.vertical(0,0,.229,.259,.073,gilt,n=8)
    lantern(b,0,0,1.381)
    egg(b,0,0,1.724,.034,.053,gilt)
    place(b,'Straßenlaterne',u,v)


def walk_edges():
    group('19  •  Flusspromenade')
    for u in (north-.131,south+.131):
        for left,right in ((-23.881,-7.713),(-67.998,-28.319)):
            v = .5*(left+right)
            slope = -.127 if v< -28. else 0.
            balustrade(u+bend(v),v,hypot(right-left,(right-left)*slope),
                       atan2(1.,slope))
        for v in (-65.837,-58.667,-49.668,-42.593,-32.427,-22.957,-16.173,-9.334):
            x = u+bend(v)+(.216 if u>0 else -.216)
            street_lamp(x,v)
        for v in (-61.274,-43.667,-31.989,-20.757,-15.406,-9.107):
            x = u+bend(v)+(.091 if u>0 else -.091)
            geraniums(x,v,.083,1.116,pi/2 if u<0 else -pi/2,
                      'pink' if v> -34 else 'gold')
    balustrade(south+.131,-2.693,9.743,pi/2)
    for v in (-5.619,1.393,5.032):
        street_lamp(south+.391,v)
    for u,v in ((-4.388,-9.514),(-3.849,-21.816),(12.136,2.043),
                (12.967,-11.967),(14.047,-32.531),(1.441,-48.716)):
        wash('Gassenlicht',(u,v,2.776),(u+.724,v-.131,.013),50,2.793,'ffcd90')


def paving_stones():
    b = city_parts()
    r = Random(684)
    for u,v,w,d in ((-6.136,-10.862,5.337,6.741),(13.721,1.133,3.711,8.859),
                    (13.448,-10.121,3.193,12.629)):
        ny = round(d/.158)
        nx = round(w/.247)
        for j in range(ny):
            y = v+d*((j+.5)/ny-.5)
            for i in range(nx):
                x = u+w*((i+.214+.5*(j%2))/nx-.5)
                h = r.uniform(.01,.019)
                w1 = .47*w/nx
                d1 = .476*d/ny
                panel(b,[(x-w1,y-d1,h),(x+w1,y-d1,h),(x+w1,y+d1,h),(x-w1,y+d1,h)],
                      r.choice((paving,paving,'stone',stone,golden)))
    place(b,'Ground cover • Flusspflaster')


def bench(u,v,a):
    b = city_parts()
    for i in range(4):
        b.block(0,.051*i-.078,.222,.862,.042,.038,boards)
    for i in range(3):
        b.block(0,.09+.016*i,.311+.061*i,.862,.029,.051,green)
    for x in (-.329,.329):
        b.block(x,0,.19,.039,.252,.032,iron)
        for s in (-1,1):
            b.tube((x,s*.121,.014),(x,s*.063,.192),.019,iron,n=5)
        b.tube((x,.06,.174),(x,.146,.447),.018,iron,n=5)
    place(b,'Promenadenbank',u,v,0.,a)


def market_cart(u,v,a,paint,fruit):
    """Handcarts laden with fruit under scalloped canvas hoods."""
    b = city_parts()
    for s in (-1,1):
        y = s*.297
        b.tube((-.441,y,.201),(-.441,y,.026),.024,iron,n=6)
        b.tube((-.31,y,.196),(-.93,y,.329),.024,boards,n=6)
        rim = [(.219+.162*cos(i*pi/7),y,.177+.162*sin(i*pi/7)) for i in range(15)]
        wire(b,rim,.021,iron,5)
        for p in rim[::2]:
            b.tube((.219,y,.177),p,.009,boards,n=4)
        for t in (-1,1):
            x = t*.523
            b.vertical(x,y,.266,.947,.019,iron,n=5)
            b.tube((x,y,.927),(x,0,1.176),.019,iron,n=5)
    b.block(0,0,.297,1.101,.563,.197,paint)
    b.block(0,0,.412,1.167,.613,.078,boards)
    for i in range(4):
        x = (i-1.5)*.269
        b.block(x,0,.489,.251,.529,.074,dark)
        for j in range(8):
            egg(b,x+.054*(1-2*(j%2)),.113*(j//2-1.5),.526,.057,.067,fruit[i%3],5)
    for i in range(11):
        x = (i-5)*.116
        m = paint if i%2==0 else 'linen'
        for s in (-1,1):
            p = [(x-.058,0,1.184),(x+.058,0,1.184),
                 (x+.058,s*.431,.892),(x-.058,s*.431,.892)]
            panel(b,p if s>0 else p[::-1],m)
            b.block(x,s*.431,.857,.116,.032,.077,m)
            disc(b,x,s*.43,.824,.057,m,8,.017)
    place(b,'Obstwagen',u,v,0.,a)


def sunday():
    group('20  •  Sonntags am Fluss')
    paving_stones()
    for u,v in ((-4.844,-12.763),(-4.867,-17.314),(-4.493,-33.397),
                (13.284,-6.911),(12.792,-13.263),(14.319,-33.794)):
        bench(u,v,pi/2 if u<0 else -pi/2)
    market_cart(-7.123,-9.771,.075,red,('ea8b32','91392a','a79138'))
    market_cart(13.567,-.149,-1.097,green,('f1b73c','923128','553141'))
    market_cart(14.117,-3.631,-1.133,red,('ec682c','95af34','faac31'))
    river_walks = [(-5.199,-8.523,2),(-4.124,-10.741,3),(-6.861,-10.636,2),
                   (-3.941,-14.53,2),(-4.931,-21.618,1),(-4.366,-22.37,2),
                   (-3.717,-36.681,3),(-2.319,-44.81,2),(13.147,3.477,3),
                   (12.488,.861,2),(12.723,-3.195,2),(12.393,-7.395,1),
                   (12.969,-9.722,1),(12.616,-11.496,2),(13.246,-21.308,3),
                   (13.077,-31.123,2),(15.444,-45.121,2),(16.729,-53.719,1)]
    people = [(*river(u,v),.018,count) for u,v,count in river_walks]
    for u,dv,count in ((-2.273,-.293,2),(.347,.314,3),(4.356,-.719,2),
                       (6.329,.697,1),(8.489,.283,2),(10.801,-.297,2)):
        people.append((*river(u,main_span+dv),.898,count))
    for u,dv,count in ((.713,-.09,2),(2.861,.09,1),(6.124,-.091,2)):
        people.append((*river(u+bend(chain_span),chain_span+dv),.397,count))
    for t,count in ((.269,2),(.617,1)):
        people.append((*river(4.797+6.861*t,8.713-5.154*t),.546,count))
    strollers('Sonntagsausflug',516,people,
              ('842e32','f6a128','f2ddbb','17403c','294968','ce5124','732e37'),
              scale=.548)
    wash('Marktlicht',(-7.416,-11.146,2.976),(-7.013,-9.334,.498),29,2.416)
    wash('Am Steg',(9.613,3.734,.414),(9.996,4.877,1.449),27,2.413,'ffbc71')


surface('Fels','b36c51',.79,texture=('754737',(2.98,4.117,7.607),.097))
town = bd.City('Nürnberg',1050,near=seam,far=118.,start=12.9,top=.42,level=-.03,turn=-.23,shrink=.38,
               cell=(9.2,7.8),storey=.68,pitch=.48,street=.55,haze=(.03,.52),paint=64.)
burgsand,light_sand,ziegel = 'b98d6a','d8b48c','a24c33'


def spot(u,d):
    """The place at depth d that appears u metres right of the middle of the frame."""
    return u/lens.scale(d,town.ground(0,d)),d


fort,bearing,size = spot(-8.6,50.),.08,.66


def aloft(u,v,z):
    """A point of the castle, built at the scale of the riverside, in the shrunken distance."""
    return *rotate(*fort,bearing,size*u,size*v),lens.at(0,.372,fort[1])[1]+(z-7.1)*size


def on_the_rock(b,u=0.,v=0.,*,flood=.3):
    b.vs = [tuple(size*q for q in p) for p in b.vs]
    bd.put(b,'Kaiserburg',*aloft(u,v,0.),bearing,haze=.13,flood=flood)


def sandstone_bluff():
    """Successive ledges anchor the ramparts to a real outcrop over the town."""
    b = city_parts()
    r = Random(935)
    rows = []
    for z,w,d in ((-2.4,11.2,5.9),(.2,10.5,4.9),(1.072,9.8,4.),(1.3,9.4,3.7),(1.9,9.1,3.3),(2.3,8.9,3.1)):
        row = []
        for i in range(54):
            a = pi*i/27
            def power(t):
                return t/(.064+.936*abs(t))**.426
            extent = r.uniform(.956,1.045)
            row.append((2.8+w*extent*power(cos(a)),d*extent*power(sin(a)),z+r.uniform(-.144,.128)))
        rows.append(row)
    rings(b,rows,'Fels')
    on_the_rock(b,flood=.12)
    for i in range(74):
        k,j,t = r.choice((0,0,0,1,2)),r.randrange(28,53),r.random()
        x,d,z = aloft(*(p+(q-p)*t for p,q in zip(rows[k][j],rows[k+1][j])))
        town.tree(x,d,r.uniform(.26,.46),z-.12)
    b = city_parts()
    outline = [(-5.832,-1.543),(-3.941,-2.214),(-2.286,-2.071),(-1.344,-2.763),(1.761,-2.682),
               (3.522,-2.429),(5.173,-1.919),(7.4,-2.1),(10.6,-1.8),(11.6,-.6),(11.5,1.5),(5.032,1.926),
               (1.466,2.519),(-4.261,2.013),(-5.941,1.086)]
    rings(b,[[(x*k,y*k,z) for x,y in outline] for z,k in ((.616,1.046),(2.308,1.),(2.733,1.))],stone)
    for p,q in zip(outline,outline[1:]+outline[:1]):
        def pt(t,z):
            return p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,z
        b.tube(pt(0,2.759),pt(1,2.759),.124,quoin,n=5)
        n = round(hypot(p[0]-q[0],p[1]-q[1])/.481)
        for j in range(n):
            x,y,_ = pt((j+.5)/n,2.88)
            b.block(x,y,2.853,.194,.169,.193,stone)
    on_the_rock(b)


def sinwellturm():
    """The round keep: rough blocks below, a watchman's room with a pointed cap since the 1560s."""
    b = city_parts()
    h,r = 5.661,.583
    lathe(b,0,0,[(2.368,r+.081),(3.243,r+.013),(h,r)],stone,20)
    for z,w,k,m in ((3.084,.631,.067,quoin),(4.813,.606,.044,golden),
                    (5.383,.619,.069,golden),(5.521,.654,.084,quoin),
                    (5.681,.763,.087,golden),(5.763,.794,.054,dark)):
        b.vertical(0,0,z-.5*k,z+.5*k,w,m,n=20)
    for j in range(16):
        a = pi*j/8
        def p(v,w):
            return v*cos(a),v*sin(a),w
        b.tube(p(.541,5.353),p(.684,5.569),.048,quoin,.079,n=5)
        if j%2:
            b.tube(p(.568,4.17+.16*sin(3*a)),p(.569,4.389+.16*sin(3*a)),.039,dark,n=5)
    lathe(b,0,0,[(5.779,.807),(6.014,.456)],fired,16)
    lathe(b,0,0,[(5.993,.451),(6.352,.441)],plaster,12)
    for i in range(12):
        a = i*pi/6
        b.vertical(cos(a)*.431,sin(a)*.431,6.071,6.247,.061,dark if i%4 else 'honey',n=6)
    lathe(b,0,0,[(6.336,.517),(6.411,.501),(6.824,.071)],tiles,12)
    finial(b,0,0,6.773,.327)
    on_the_rock(b,3.81,-.313,flood=.45)


def house_of_stone(x,y,w,d,h,rise,count,body,*,framed=False,lofts=0):
    """A range of the castle. lofts adds rows of hatches in a tall roof."""
    b = city_parts()
    top = 2.494+h
    b.block(0,0,top*.5+1.225,w,d,top-2.449,body)
    if framed:
        b.block(0,0,top-.484,w+.149,d+.162,.969,plaster)
        frame_course(b,w+.091,top-.884,.833,-d*.5-.093,count,1,rich=False)
        b.block(0,0,top-.944,w+.119,d+.197,.109,beam)
    for j in range(count):
        x0 = w*((j+.5)/count-.5)
        for i in range(2-int(framed)):
            z = top-.703-i*.774-int(framed)*.841
            opening(b,x0,-d*.5,z,.271,.412,panes[(j*3+i)%9],frame=stone,bars=1,rows=1)
    b.block(0,0,top,w+.177,d+.177,.133,dark)
    r = [(u,v,z) for u in (-w*.5-.046,w*.5+.046)
         for v,z in ((-d*.5-.118,top),(0,top+rise),(d*.5+.118,top))]
    b.add(r,[(0,3,4,1),(1,4,5,2)],fired)
    b.add(r,[(0,1,2),(3,5,4)],body)
    b.tube(r[1],r[4],.056,tiles,n=6)
    for k in range(lofts):
        t = (k+.55)/(lofts+.35)
        for j in range(count-k%2):
            x0 = w*((j+.5)/(count-k%2)-.5)*.95
            b.block(x0,-(d*.5+.118)*(1-t),top+rise*t+.04,.19,.24,.21,dark)
            b.block(x0,-(d*.5+.118)*(1-t)-.03,top+rise*t+.17,.27,.34,.05,tiles)
    on_the_rock(b,x,y)


def turrets():
    """Heidenturm over the double chapel, the pentagonal tower, and Luginsland with its four oriels."""
    b = city_parts()
    bd._square(b,-2.25,.5,[(2.4,1.),(6.05,.96)],stone)
    for z in (4.3,5.3,6.02):
        b.block(-2.25,.5,z,1.05,1.05,.08,golden)
    for k in range(4):
        for u in (-.19,.19):
            bd._pane(b,-2.25,.5,k*pi/2,.49,u,5.42,.19,.42,shade,True)
    bd._square(b,-2.25,.5,[(6.04,1.16),(6.98,.03)],fired)
    lathe(b,5.95,.35,[(2.4,.72),(4.65,.7)],stone,5,.3)
    lathe(b,5.95,.35,[(4.65,.7),(5.5,.7)],quoin,5,.3)
    lathe(b,5.95,.35,[(5.48,.84),(6.5,.03)],fired,5,.3)
    x,y,w = 10.55,.2,1.12
    bd._square(b,x,y,[(2.4,w),(6.,w)],golden)
    for z in (3.6,4.8,5.94):
        b.block(x,y,z,w*1.06,w*1.06,.08,stone)
    for k in range(4):
        for z in (3.9,5.1):
            for u in (-.22,.22):
                bd._pane(b,x,y,k*pi/2,w*.5+.012,u,z,.17,.42,shade)
        q = bd._turned(x,y,k*pi/2,w*.5,w*.5)
        lathe(b,*q,[(5.35,.05),(5.6,.21),(6.15,.21)],golden,8)
        lathe(b,*q,[(6.13,.26),(6.72,.01)],tiles,8)
    bd._square(b,x,y,[(5.98,w*1.05),(7.45,.03)],tiles)
    on_the_rock(b)


def kaiserburg():
    group('12  •  Kaiserburg')
    town.hill(*fort,11.,1.3,9.)
    town.reserve(*rotate(*fort,bearing,1.8,-1.6),15.4,10.4,bearing)
    sandstone_bluff()
    sinwellturm()
    turrets()
    house_of_stone(-4.289,.116,2.706,2.171,2.523,1.131,4,stone)
    house_of_stone(-.498,-.526,2.467,1.954,2.121,1.031,4,golden,framed=True)
    house_of_stone(1.806,-.049,2.036,1.673,1.624,.917,3,quoin)
    house_of_stone(7.95,.25,3.9,2.,1.75,1.9,8,golden,lofts=4)
    x,d,z = aloft(-4.4,0.,5.9)
    b = city_parts()
    b.vertical(0,0,z,z+.86,.03,iron,.02,n=5)
    b.draw('Kaiserburg • Fahnenmast',x,d,0.)
    tricolour('Franken',x,d,z+.79,.6,('ae2224','white'),-.08)


def twin_towers(b,x,w,top,h,spire,storeys,body,trim,cap):
    """A pair of square west towers with an octagon and a pointed helm each."""
    for s in (-1,1):
        bd._shaft(b,s*x,0,0,top,w,body,trim,storeys,pointed=True)
        b.block(s*x,0,top+.02*h,w*1.16,w*1.16,.022*h,trim)
        lathe(b,s*x,0,[(top,.47*w),(spire,.47*w)],body,8,pi/8)
        for k in range(8):
            bd._pane(b,s*x,0,k*pi/4,.45*w,0,top+.03*h,.17*w,(spire-top)*.7,'cool',True)
        lathe(b,s*x,0,[(spire,.56*w),(spire+.1*(h-spire),.42*w),(h-.05,.02*w)],cap,8,pi/8)
        b.tube((s*x,0,h-.1),(s*x,0,h+.1),.02,gilt,n=4)


def lorenz():
    """St. Lorenz: the great rose between two towers of 81 m, and a hall choir taller than the nave."""
    b = city_parts()
    twin_towers(b,.87,.84,4.55,6.6,5.05,6,burgsand,light_sand,copper)
    b.block(0,.06,1.42,.96,.62,2.84,burgsand)
    bd._pane(b,0,0,0,.27,0,0,.6,1.22,shade,True)
    bd._pane(b,0,0,0,.3,0,.02,.36,.84,'honey',True)
    rose = [(.37*cos(i*pi/8),-.262,1.98+.37*sin(i*pi/8)) for i in range(16)]
    b.face(rose,'honey')
    archivolt(b,0,-.31,1.98,.33,.33,.09,.1,light_sand,16,0,2*pi)
    for i in range(8):
        a = i*pi/4
        b.tube((0,-.28,1.98),(.34*cos(a),-.28,1.98+.34*sin(a)),.016,light_sand,n=4)
    polygon(b,[(-.52,2.8),(.52,2.8),(0,4.05)],-.2,.12,light_sand)
    for x,h in ((-.24,.34),(0,.78),(.24,.34)):
        bd._pane(b,x,0,0,.21,0,2.92,.15,h,shade,True)
    # Lean-to aisles, the nave above them and the choir at the far end.
    b.block(0,1.9,.62,2.3,3.2,1.24,burgsand)
    b.block(0,1.9,1.1,1.42,3.2,2.2,burgsand)
    for s in (-1,1):
        q = [(s*1.2,.3,1.2),(s*1.2,3.5,1.2),(s*.7,3.5,1.72),(s*.7,.3,1.72)]
        b.face(q if s>0 else q[::-1],ziegel)
        for i in range(5):
            y = .72+.62*i
            bd._pane(b,0,0,s*pi/2,1.155,s*y,.3,.27,.7,'cool',True)
            bd._pane(b,0,0,s*pi/2,.715,s*y,1.74,.24,.38,'cool',True)
            b.block(s*1.2,y+.31,.68,.2,.12,1.36,light_sand)
    b.add([(u,y,z) for y in (.2,3.6) for u,z in ((-.8,2.16),(.8,2.16),(0,3.5))],[(1,4,5,2),(0,2,5,3)],ziegel)
    b.block(0,4.6,1.05,2.2,2.1,2.1,burgsand)
    lathe(b,0,5.6,[(0,1.1),(2.1,1.1)],burgsand,10)
    for s in (-1,1):
        for i in range(4):
            bd._pane(b,0,0,s*pi/2,1.105,s*(3.86+.5*i),.4,.28,1.4,'cool',True)
    frieze(b,0,4.85,[(2.06,2.44,2.9),(3.75,.12,1.5)],ziegel)
    lathe(b,0,3.75,[(3.4,.1),(3.75,.1),(4.25,.01)],copper,6)
    return b


def sebald_church():
    """St. Sebald: slim towers beside the west choir, a low nave and the colossal roof of the hall choir."""
    b = city_parts()
    twin_towers(b,.7,.6,3.7,5.2,3.95,5,burgsand,light_sand,copper)
    lathe(b,0,-.12,[(0,.44),(1.6,.44)],burgsand,8,pi/8)
    lathe(b,0,-.12,[(1.56,.52),(2.4,.02)],ziegel,8,pi/8)
    for k in (-1,0,1):
        bd._pane(b,0,-.12,k*pi/4,.41,0,.5,.17,.86,'honey',True)
    b.block(0,1.2,.66,1.9,2.,1.32,burgsand)
    b.add([(u,y,z) for y in (.2,2.3) for u,z in ((-1.,1.3),(1.,1.3),(0,2.35))],[(1,4,5,2),(0,2,5,3)],ziegel)
    b.block(0,3.1,.95,2.2,1.9,1.9,burgsand)
    lathe(b,0,4.,[(0,1.1),(1.9,1.1)],burgsand,10)
    for s in (-1,1):
        for i in range(3):
            bd._pane(b,0,0,s*pi/2,.955,s*(.6+.55*i),.35,.24,.7,'cool',True)
            bd._pane(b,0,0,s*pi/2,1.105,s*(2.45+.6*i),.35,.3,1.3,'cool',True)
    frieze(b,0,3.35,[(1.86,2.42,3.),(3.75,.12,1.5)],ziegel)
    return b


def frauenkirche():
    """Our Lady on the main market: a cube with a stepped gable full of niches and pinnacles."""
    b = city_parts()
    b.block(0,0,.85,2.1,2.1,1.7,burgsand)
    b.add([(u,y,z) for y in (-.98,1.05) for u,z in ((-1.12,1.66),(1.12,1.66),(0,3.1))],[(1,4,5,2),(0,2,5,3)],ziegel)
    b.block(0,1.7,.75,1.2,1.4,1.5,burgsand)
    frieze(b,0,1.75,[(1.48,1.36,1.6),(2.6,.06,.7)],ziegel)
    for i in range(6):
        w = 2.14*(1-i/6.4)
        b.block(0,-1.02,1.7+.25*(i+.5),w,.2,.25,light_sand)
        for s in (-1,1):
            lathe(b,s*(w*.5-.05),-1.02,[(1.95+.25*i,.07),(2.12+.25*i,.06),(2.28+.25*i,.004)],light_sand,4,pi/4)
        n = 7-i
        for j in range(n):
            bd._pane(b,0,0,0,1.125,(j-(n-1)/2)*w/n,1.74+.25*i,.11,.19,dark,True)
    lathe(b,0,-1.,[(3.1,.17),(3.62,.17)],light_sand,8)
    for k in range(8):
        bd._pane(b,0,-1.,k*pi/4,.16,0,3.2,.08,.3,shade,True)
    lathe(b,0,-1.,[(3.6,.21),(4.05,.01)],copper,8)
    # The porch carries St. Michael's choir and the clock with the little electors.
    b.block(0,-1.34,.42,.94,.6,.84,light_sand)
    bd._pane(b,0,0,0,1.65,0,0,.44,.68,shade,True)
    lathe(b,0,-1.3,[(.84,.4),(1.62,.4)],burgsand,8,pi/8)
    lathe(b,0,-1.3,[(1.6,.46),(1.95,.02)],ziegel,8,pi/8)
    for k in (-1,0,1):
        bd._pane(b,0,-1.3,k*pi/4,.372,0,.94,.17,.56,'honey',True)
    for s in (-1,1):
        bd._pane(b,0,0,0,1.056,s*.76,.5,.26,.95,'cool',True)
        for i in range(3):
            bd._pane(b,0,0,s*pi/2,1.056,s*(-.62+.62*i),.4,.28,1.05,'cool',True)
    return b


def spital():
    """Heilig-Geist-Spital, half of it on two arches over the water."""
    b = city_parts()
    for x in (-.95,.95):
        vault(b,x,.72,1.5,-.35,.62,.5,band=.12,count=8)
    b.block(0,0,1.06,3.8,1.5,1.12,golden)
    b.block(0,0,.5,3.9,1.6,.09,stone)
    b.block(0,0,1.62,3.94,1.64,.08,stone)
    b.add([(x,y,z) for x in (-2.02,2.02) for y,z in ((-.86,1.62),(.86,1.62),(0,2.85))],[(0,3,5,2),(4,1,2,5)],ziegel)
    b.add([(x,y,z) for x in (-1.9,1.9) for y,z in ((-.75,1.62),(.75,1.62),(0,2.74))],[(0,2,1),(3,4,5)],golden)
    for i in range(9):
        for z in (.66,1.16):
            bd._pane(b,0,0,0,.757,(i-4)*.41,z,.17,.3,panes[(4*i+int(9*z))%9])
    for i in range(5):
        b.block((i-2)*.74,-.52,2.12,.26,.34,.3,plaster)
        b.block((i-2)*.74,-.52,2.31,.34,.44,.07,tiles)
        bd._pane(b,(i-2)*.74,-.52,0,.176,0,2.02,.13,.17,panes[2*i])
    lathe(b,0,-.8,[(.3,.12),(.62,.28),(1.75,.28)],golden,8,pi/8)
    lathe(b,0,-.8,[(1.72,.34),(2.35,.01)],tiles,8,pi/8)
    return b


def gate_tower(h):
    """One of the four fat round towers at the gates, cased in ashlar about 1556 to carry guns."""
    b = city_parts()
    r = .19*h
    lathe(b,0,0,[(0,1.1*r),(.14*h,1.04*r),(.7*h,.96*r)],burgsand,18)
    for z,k in ((.15,1.09),(.42,1.05),(.69,1.1)):
        lathe(b,0,0,[(z*h,k*r),((z+.025)*h,k*r)],light_sand,18)
    lathe(b,0,0,[(.7*h,1.02*r),(.84*h,1.02*r)],burgsand,18)
    for k in range(10):
        bd._pane(b,0,0,k*pi/5,1.01*r,0,.735*h,.22*r,.07*h,shade)
        if k%2:
            bd._pane(b,0,0,k*pi/5,r,0,.5*h,.12*r,.08*h,shade)
    lathe(b,0,0,[(.83*h,1.2*r),(.95*h,.24*r)],ziegel,18)
    lathe(b,0,0,[(.945*h,.2*r),(.975*h,.2*r)],plaster,8)
    lathe(b,0,0,[(.972*h,.27*r),(1.03*h,.01*r)],ziegel,8)
    return b


def mauthalle():
    """The old granary by the gate: two storeys of sandstone under a roof with five more."""
    b = city_parts()
    b.block(0,0,.55,4.4,1.8,1.1,golden)
    b.block(0,0,1.1,4.52,1.92,.08,stone)
    b.add([(x,y,z) for x in (-2.24,2.24) for y,z in ((-.98,1.1),(.98,1.1),(0,3.2))],[(0,3,5,2),(4,1,2,5)],ziegel)
    b.add([(x,y,z) for x in (-2.2,2.2) for y,z in ((-.9,1.1),(.9,1.1),(0,3.1))],[(0,2,1),(3,4,5)],light_sand)
    for i in range(11):
        for z in (.12,.62):
            bd._pane(b,0,0,0,.907,(i-5)*.39,z,.18,.32,panes[(4*i+int(9*z))%9])
    for k in range(5):
        t = (k+.5)/5.4
        n = 10-k%2
        for i in range(n):
            b.block((i-(n-1)/2)*.42,-.98*(1-t),1.13+2.1*t,.16,.22,.17,dark)
            b.block((i-(n-1)/2)*.42,-.98*(1-t)-.03,1.23+2.1*t,.24,.3,.04,tiles)
    return b


def market():
    """The main market: rows of red and white awnings and the gilded spire of the Beautiful Fountain."""
    b = city_parts()
    r = Random(1396)
    for j in range(3):
        for i in range(5):
            x,y,m = .72*(i-2),.86*(j-1),r.choice((red,'f0e4d2',red,'c9702f'))
            b.block(x,y,.22,.46,.28,.3,boards)
            b.add([(x+u,y+v,z) for u in (-.29,.29) for v,z in ((-.27,.42),(.27,.42),(0,.62))],
                  [(0,3,5,2),(4,1,2,5),(0,2,1),(3,4,5)],m)
    lathe(b,-1.9,-1.6,[(0,.36),(.2,.36)],golden,8)
    for z,k in ((.2,.2),(.66,.15),(1.06,.1)):
        lathe(b,-1.9,-1.6,[(z,k),(z+.42,.86*k),(z+.46,1.2*k),(z+.5,.6*k)],light_sand,8)
    lathe(b,-1.9,-1.6,[(1.54,.06),(1.95,.005)],gilt,6)
    return b


def crossing(d,arches):
    """An old stone bridge over the far river, its deck level with the quays."""
    x,width = upstream(d)
    b = city_parts()
    span = (width+.3)/arches
    for i in range(arches):
        vault(b,(i-(arches-1)/2)*span,span*.5-.13,1.3,-.55,.44,.1,band=.13,count=10)
    for y in (-.62,.62):
        b.block(0,y,.17,width+1.4,.08,.2,light_sand)
    b.block(0,0,.08,width+1.4,1.2,.05,paving)
    for i in range(3):
        b.block((i-1)*width*.45,-.62,.44,.06,.06,.4,iron)
        b.block((i-1)*width*.45,-.62,.68,.13,.13,.16,bd._spark('ffc27a',7.))
    bd.put(b,'Pegnitz • Brücke',x,d,town.ground(x,d),0.,haze=town.air(d),flood=.25)


edge = 59.  # the houses end here, the woods begin
course = [(10.4,12.,4.5),(9.6,20.,4.3),(7.9,33.,3.9),(7.1,47.,3.4),(6.1,52.,3.2),(3.2,55.5,3.),
          (-1.,57.5,3.)]  # upstream it turns north behind the hospital


def upstream(d):
    """Middle and width of the river at depth d beyond the timber bridge."""
    for (x0,d0,w0),(x1,d1,w1) in zip(course,course[1:]):
        if d<=d1:
            t = max(0.,(d-d0)/(d1-d0))
            return x0+(x1-x0)*t,w0+(w1-w0)*t
    return course[-1][0],course[-1][2]


def altstadt():
    kaiserburg()
    group('21  •  Altstadt')
    for (x0,d0,w0),(x1,d1,w1) in zip(course,course[1:]):
        town.river([(x0,d0),(x1,d1+.6)],.5*(w0+w1),drop=.7)
    town.put(sebald_church(),*spot(-8.,28.),.22,name='St. Sebald',haze=.05,flood=.36,scale=1.12)
    town.reserve(*spot(-8.,24.4),4.6,4.6,.1)
    town.put(lorenz(),*spot(7.65,33.),.2,name='St. Lorenz',haze=.05,flood=.4,scale=1.12)
    town.put(frauenkirche(),*spot(1.9,35.),.16,name='Frauenkirche',haze=.06,flood=.42,scale=1.1)
    town.put(market(),*spot(2.05,31.8),.12,name='Hauptmarkt',haze=.06,flood=.2,clear=.5)
    town.reserve(*spot(2.1,22.),4.2,17.,-.05)  # nothing may stand before the market
    x,_ = upstream(47.)
    town.put(spital(),x-1.3,47.,.04,name='Heilig-Geist-Spital',haze=.1,flood=.4,scale=.9)
    town.put(gate_tower(3.3),*spot(-3.1,53.),name='Laufertorturm',haze=.15,flood=.32)
    town.put(gate_tower(4.6),*spot(15.3,38.),name='Frauentorturm',haze=.09,flood=.32)
    town.put(mauthalle(),*spot(12.4,27.),-.2,name='Mauthalle',flood=.15)
    town.put(bd.tower(3.9,1.05,wall=burgsand,trim=light_sand,head='pyramid',cap=ziegel,share=.76,clock=False),
             *spot(-12.6,47.),.2,name='Tiergärtnertorturm',haze=.12,flood=.3)
    town.put(bd.church(4.4,wall=burgsand,trim=light_sand,roof=ziegel,cap='6b7f78',head='needle'),
             *spot(12.9,56.),.5,name='St. Peter',flood=.3)
    town.put(bd.skyscraper(5.,1.05,style='round',crown='mast',pitch=.165,storey=.165,tone='8fa5b2',lit=.42),
             *spot(1.3,61.),name='Business Tower',haze=.16)
    for d,arches in ((23.5,1),(36.,2)):
        crossing(d,arches)
    def district(x,d):
        if d<50:
            return town.rng.choices(('old','square','park'),(.88,.06,.06))[0]
        return town.rng.choice(('park','villas','quarter') if d<54 else ('villas','villas','park'))
    town.fill(district,where=lambda x,d: d<edge,floors=(3,3,4),roof=('gable','hip','gable','flat'),rise=None,
              old=('gable','gable','gabled'),walls=('f3e2c2','ecd0a0','d9a98a','e8e0d2','c98f6c','d7bd96','b8795a'),
              roofs=('b0523a','9c4632','a85a3e','8a4a3c','bb6546','6f5c5c'),lit=.52,glow=.6,lamps=0,leafy=1.4)
    town.stats()


def reichswald():
    """Pine forest all round the city, the lake above the weir, the Moritzberg and the steps of the Jura."""
    group('22  •  Reichswald und Alb')
    land = bd.City('Reichswald',1427,near=edge,far=118.,level=town.base(edge),top=.414,turn=.17,shrink=.5,
                   cell=(6.6,8.),storey=.42,pitch=.3,street=.08,warp=.2,haze=(.22,.46),paint=edge)
    land.spark = lambda *place: None  # no street lamps in the woods
    rows = [(d,min(town.base(d),land.base(d))-.1) for d in range(54,122,4)]
    mesh('Valley • Reichswald • Boden',[xyz(x,d,z) for d,z in rows for x in (-90,90)],
         [(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(rows)-1)],bd._matter('5f7048',land.haze,land.sky))
    draw = Random(1219)
    land.fill(lambda x,d: draw.choices(('copse','field','villas'),(.82,.1,.08))[0],crops=('56694a','a39a58','7f9152'),
              trees=('3c5844','49654a','587050'),paving='74835a',lawn='6c7d4e',walls=('efe6d6','d9b48c'),
              roofs=('a65a41','8c4c3a'),floors=(1,2,2),leafy=.5,lamps=0,glow=.05)
    land.stats()
    bd.hills('Fränkische Alb',[(-34,.36),(-25,.4),(-20,.42),(-18.4,.24),(-14,.26),(-12.6,.44),(-8,.46),(-6,.4),
                               (2,.4),(3.4,.5),(9,.52),(10.2,.3),(13,.3),(14.6,.54),(19,.58),(20.5,.36),(34,.4)],
             d=182.,foot=.4132,haze=.56,detail=.6,seed=3)
    bd.hills('Moritzberg',[(-34,-2),(-8.4,-2),(-6.6,.05),(-5.,.3),(-3.7,.66),(-2.6,.92),(-1.8,.96),(-.8,.82),
                           (.4,.5),(1.8,.24),(3.4,.04),(5.,-2),(34,-2)],d=160.,foot=.4134,haze=.4,detail=.6,seed=7)
    bd.hills('Schmausenbuck',[(-34,.16),(-24,.2),(-14,.13),(-6,.08),(1.,.1),(3.4,.22),(5.4,.44),(7.,.48),(9.,.34),
                              (12,.18),(18,.26),(24,.2),(34,.16)],d=140.,foot=.4136,haze=.29,detail=.6,seed=11)


banks()
store_front()
walkway()
long_roof()
wasserturm()
henkerturm()
henkerhaus()
henkersteg()
old_town()
blocks()
maxbruecke()
kettensteg()
tree_rows()
cellar()
walk_edges()
sunday()
altstadt()
reichswald()
