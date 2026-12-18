"""Gamle Bybro and the Nidelva, looking upstream past Kjøpmannsgata.

The bridge, quays, boats and wharves use the same river coordinates. b follows
the shore to the right, a crosses the bridge towards town. Both portals are
open, including their carved spandrels, for the oblique views along the deck.
"""
from math import hypot, radians
from random import Random
from hillside import aim_camera, color, foliage, key, moments

incline = 10.35
distance = 244.0
eye = xyz(0,-distance*cos(radians(incline)),6.44+distance*sin(radians(incline)))
aim_camera(eye,incline)
angle = radians(-34)
cb,sb = cos(angle),sin(angle)


def river(b,a):
    return 2+b*cb-a*sb,9+b*sb+a*cb


def point(b,a,z):
    return xyz(*river(b,a),z)


def solid(p,outline,y,t,m,side=False):
    """A board sawn to a profile in the xz or yz plane."""
    n=len(outline)
    area=sum(x*outline[(j+1)%n][1]-z*outline[(j+1)%n][0] for j,(x,z) in enumerate(outline))
    if (area<0) != side:
        outline=outline[::-1]
    vs=[(v,x,z) if side else (x,v,z) for v in (y-t/2,y+t/2) for x,z in outline]
    fs=[tuple(range(n)),tuple(reversed(range(n,n*2)))]
    fs.extend((k,k+n,n+(k+1)%n,(k+1)%n) for k in range(n))
    p.add(vs,fs,m)


def beam(p,x,z,u,v,y,w,t,m,side=False):
    r=w*.5/hypot(v-z,u-x)
    dx,dz=(v-z)*r,(x-u)*r
    solid(p,[(x+dx,z+dz),(u+dx,v+dz),(u-dx,v-dz),(x-dx,z-dz)],y,t,m,side)


def taper(p,x,y,z,w,d,h,W,D,m):
    vs=[(x+i*a*.5,y+j*b*.5,k) for k,a,b in ((z,w,d),(z+h,W,D)) for j in (-1,1) for i in (-1,1)]
    p.add(vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m)


def stain(name,light,dark,scale=(6,6,.59)):
    return surface(name,light,.66,texture=(dark,scale,.009))


group('09  •  Nidelva')
# Slow water below the tide line. Short ripples are strongest outside the
# shelter of the long warehouses. Keep their reflections largely intact.
nt=material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value=.019
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.084
light,dark='488895','183d4d'
ramp=nt.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color=color(dark)
ramp.elements[1].color=color(light)


def tide(i,j):
    d=-113+j*.145
    x=(i-206)*.232*(1+d/distance)
    b=(x-2)*cb+(d-9)*sb
    a=(d-9)*cb-(x-2)*sb
    f=.36+.64*min(1,max(0,-a*.087))
    drift=sin(.91*x-.23*d)+.51*cos(.78*x+1.11*d)
    z=.013*sin(1.71*d+.74*x+drift)+.008*cos(3.06*d-.89*x)
    z+=.005*sin(6.43*d+1.16*x+.97*drift)+.002*cos(11*d+.7*b+drift)
    return xyz(x,d,z*f)


grid_mesh('Nidelva',412,1170,tide,'Fjord')
stain('Pitch tar','60524a','281f20')
stain('Tide mark','393234','171619')
stain('Gate red','b82b20','831715')
stain('Gate cap','de4e2a','a32317')
stain('Oxide primer','771816','511111')
stain('Railing','433c3a','211f23')
stain('Footway','b69977','715748',(6,.41,4))
stain('Deck end','92684b','523626',(.42,7,5))
stain('Caulk','716457','524137')
surface('Portal lantern','ffcd75',.28,.14,glow=7.6)
surface('Brass acorn','d49a42',.32,.54)
city_bond(surface('Pier granite','aba295',texture=('6a6460',(2.4,2,.91),.021)),True)
surface('Cut granite','dbccaf',texture=('998877',(2,4,5),.013))
surface('Wet stone','635a56',texture=('3b3740',(3,3,.84),.039))
surface('Turf','859642',.89,texture=('424f27',(.98,.91,.4),.022))
surface('Promenade','b8aa9c',texture=('796964',(5,5,1.3),.02))
deck=2.41
end=-54.6
gates=(-17.55,-5.65)


def lantern(p,x,y,z,r):
    p.vertical(x,y,z-.77*r,z-.61*r,.61*r,'iron',.78*r,n=6)
    p.vertical(x,y,z-.61*r,z+.61*r,.68*r,'Portal lantern',r,n=6)
    for i in range(6):
        a=pi*i/3
        l,h=cos(a)*r,sin(a)*r
        p.tube((x+l*.66,y+h*.66,z-.63*r),(x+l,y+h,z+.62*r),.071*r,'iron',n=4)
    p.vertical(x,y,z+.61*r,z+.77*r,1.16*r,'iron',n=6)
    p.vertical(x,y,z+.77*r,z+1.36*r,1.15*r,'iron',.24*r,6)
    p.vertical(x,y,z+1.36*r,z+1.71*r,.15*r,'Brass acorn',.041*r,6)


def portal(a):
    p=city_parts()
    for s in (-1,1):
        x=s*2.68
        p.block(x,0,4.32,.364,.445,4.29,'Gate red')
        p.block(x,0,2.73,.494,.566,.94,'Oxide primer')
        for z,w,m in [(2.42,.562,'iron'),(3.21,.54,'Gate cap'),(3.32,.426,'iron'),
                      (5.68,.427,'Oxide primer'),(6.03,.516,'Gate cap'),(6.17,.49,'Gate red')]:
            p.block(x,0,z,w,w+.053,.105,m)
        for side in (-1,1):
            p.block(x,side*.224,4.52,.207,.055,2.24,'Gate cap')
            p.block(x,side*.256,4.51,.14,.013,2.13,'Gate red')
            for z in (3.3,5.64,6.26):
                p.tube((x,0,z),(x,side*.309,z),.038,'iron',n=6)
        # Cut the roof planes long, with a projecting drip edge and lighter bead.
        for z,w,t,m in [(8.42,.305,.417,'Gate red'),(8.59,.086,.568,'Oxide primer'),
                        (8.69,.107,.641,'Gate cap'),(8.75,.048,.614,'Oxide primer')]:
            beam(p,-.061*s,z,s*3.35,z-2.368,0,w,t,m)
        beam(p,.055*s,8.087,2.79*s,6.19,0,.081,.476,'Gate cap')
        # Turned knee braces and a matching pair of trefoils in the gable.
        solid(p,[(s*x,z) for x,z in ((2.56,4.98),(2.36,5.12),(2.28,5.55),(2.05,5.8),
                (1.66,5.94),(1.56,6.13),(2.71,6.23))],0,.23,'Gate red')
        beam(p,s*2.47,5.33,s*1.83,5.98,0,.112,.302,'Gate cap')
        p.block(s*1.364,0,6.17,2.72,.389,.247,'Gate red')
        p.block(s*1.357,0,6.32,2.74,.399,.072,'Gate cap')
        beam(p,s*.131,7.72,s*.61,7.72,0,.12,.222,'Gate red')
        beam(p,s*.134,6.27,s*.134,7.93,0,.127,.284,'Gate red')
        beam(p,s*1.34,6.255,s*1.34,7.27,0,.118,.294,'Gate red')
        for X,Y,R in ((.704,6.871,.532),(1.721,6.583,.26)):
            # Polar strips leave true punched openings for the sky and trees.
            vs=[]
            for i in range(24):
                t=pi*i/12
                for depth in (-.141,.141):
                    for v in (.666+.207*cos(4*t),1.046):
                        vs.append((s*X+R*cos(t)*v,depth,Y+R*sin(t)*v))
            fs=[]
            for i in range(24):
                k,h=i*4,((i+1)%24)*4
                fs.extend([(k,k+1,h+1,h),(k+2,h+2,h+3,k+3),
                           (k,h,h+2,k+2),(k+1,k+3,h+3,h+1)])
            p.add(vs,fs,'Gate red')
        for v in (5.55,5.89,6.19):
            p.tube((s*2.63,-.361,v),(s*2.63,.361,v),.052,'iron',n=6)
        # Hanging chain legs and turnbuckles are clear of the walking path.
        for t in (-1,1):
            def stay(f):
                return (s*(2.84+.131*f),t*(.15+3.79*f),5.91-3.42*f-.38*f*(1-f))
            for i in range(5):
                p.tube(stay(i*.2),stay((i+1)*.2),.047,'iron',n=6)
            for f in (.04,.68,.705,.78,.96):
                p.tube(stay(f-.024),stay(f+.021),.082,'Railing',n=7)
            p.block(s*2.97,t*3.94,2.56,.197,.249,.413,'iron')
    p.block(0,0,7.41,.235,.406,2.65,'Gate red')
    for z,h,w,m in [(8.5,.42,.41,'Gate red'),(8.92,.075,.537,'Gate cap'),(9,.13,.242,'Oxide primer')]:
        p.block(0,0,z+h/2,w,w,h,m)
    for z,h,r,r2 in [(9.1,.144,.116,.192),(9.24,.134,.192,.071),(9.37,.26,.105,.013)]:
        p.vertical(0,0,z,z+h,r,'Gate red',r2,n=8)
    p.vertical(0,0,9.56,9.65,.045,'Brass acorn',.02,n=8)
    p.vertical(0,-.26,5.78,6.28,.045,'iron',n=8)
    lantern(p,0,-.26,5.41,.296)
    p.draw('Lykkens Portal',*river(0,a),0,angle,.011)
    lamp('Gate lantern',point(0,a-.6,5.28),52,.51,'ffc471')
    lamp('Carved timber',point(-.8,a-2.29,5.64),59,2.43,'ffb961',point(.24,a,6.91))


def bridge():
    group('10  •  Gamle Bybro')
    p=city_parts()
    p.block(0,end/2,deck-.251,6.18,-end,.312,'Oxide primer')
    p.block(0,end/2,deck-.065,5.93,-end,.122,'Footway')
    for i in range(181):
        a=end*(i+.5)/181
        p.block(0,a,deck,4.44,.011,.003,'Caulk')
    for s in (-1,1):
        p.block(s*2.998,end/2,deck-.091,.19,-end,.184,'Gate cap')
        p.block(s*3.08,end/2,deck-.356,.125,-end,.146,'Gate red')
        p.block(s*2.146,end/2,deck,.089,-end,.031,'Deck end')
        for j in range(3):
            p.block(s*(2.339+.232*j),end/2,deck,.223,-end,.018,'Footway')
        for z,r,m in ((.337,.045,'Railing'),(.592,.033,'Railing'),(.855,.06,'iron'),(.919,.032,'Gate cap')):
            p.block(s*2.967,end/2,deck+z,r*2,-end,r*1.65,m)
        for k in range(36):
            a=(k+.5)*end/36
            if min(abs(a-v) for v in gates)<.34:
                continue
            x=2.967*s
            p.block(x,a,deck+.373,.095,.091,1.106,'iron')
            p.block(x,a,deck+.068,.152,.146,.263,'Railing')
            p.block(x,a,deck+.87,.134,.124,.122,'iron')
            p.vertical(x,a,deck+.928,deck+1.033,.064,'Railing',.031,n=6)
    spans=[end,-45.44,-36.17,-26.87,*gates,0]
    for a,u in zip(spans,spans[1:]):
        for s in (-1,1):
            for side in (-1,1):
                x=side*2.646
                k=a if s>0 else u
                girder='iron' if a==gates[0] else 'Pitch tar'
                beam(p,k+s*.38,1.097,k+s*(u-a)*.387,1.965,x,.206,.273,girder,True)
                beam(p,k+s*1.156,1.363,k+s*1.156,1.976,x,.154,.268,girder,True)
                beam(p,k+s*.44,1.028,k+s*2.26,1.963,x-.349*side,.142,.234,'Gate red',True)
        for b in (-2.72,-.98,.98,2.72):
            p.block(b,(a+u)/2,1.941,.266,u-a,.236,'Pitch tar')
    p.draw('Bakklandet footbridge',*river(0,0),0,angle)
    for a in spans[1:-1]:
        p=city_parts()
        for z,h,l,w,L,W,m in [(-.47,.78,7.41,1.84,7.35,1.83,'Wet stone'),
                               (.307,1.066,7.24,1.788,6.91,1.41,'Pier granite'),
                               (1.366,.178,7.15,1.668,7.15,1.668,'Cut granite')]:
            taper(p,0,0,z,l,w,h,L,W,m)
        p.block(0,0,1.646,6.629,1.284,.223,'Pitch tar')
        for s in (-1,1):
            x=s*3.586
            for j in range(-2,3):
                p.tube((x,j*.316,-.17),(x-.133*s,j*.316,1.27),.105,'Pitch tar',n=7)
                p.tube((x,j*.316,-.19),(x-.039*s,j*.316,.295),.109,'Tide mark',n=7)
            for z in (.372,1.13):
                p.block(x+s*(.11-.1*z),0,z,.065,1.618,.089,'iron')
        p.draw('Granite cutwater',*river(0,a),0,angle,.009)
    for a in gates:
        portal(a)


bridge()

group('11  •  Bryggerekka')
# Tar, red earth, ochre, verdigris and limewash. The same stains run through
# the loading doors, on the jambs and the thin battens over the siding.
paints=[('Falun','b73e2a','8d251d','72231e'),('Ochre','f1b853','d78a30','935323'),
        ('Kromgrønn','486859','344f43','213f34'),('Chalk','f6edd6','d8cdb2','92806a'),
        ('Tobacco','964d29','6b321b','3b251f'),('Saffron','e89d52','c8662b','893c1b'),
        ('Oxblood','88392c','671e1e','451d1c'),('Linden','a7af77','838f60','506139')]
for label,light,body,dark in paints:
    stain(label,light,body,(6.7,3,.27))
    stain(label+' • cover',light,dark,(12,5,.28))
    stain(label+' • door',body,dark,(8,8,.62))
stain('White pine','fff5d9','ecddbe')
stain('Load hook','6a5340','453731')
surface('Roof clay','bd633b',texture=('86432e',(1.07,2,4.92),.022))
surface('Old tiles','974629',texture=('683325',(3,2.4,4.92),.021))
surface('Hewn slate','516273',texture=('283447',(4,2.1,5.12),.018))
surface('Weathered slate','817b77',texture=('54535b',(3,2.3,4.9),.016))
surface('Roof moss','544e42',texture=('47443a',(2,3,.42),.011))
surface('Oakum','857560')
surface('Hearth','ffb663',.33,glow=3.4)


def pane(p,x,z,w,h,shade,frame='White pine',muntins=2):
    # Thin trim and a projecting drip board make a deep dark line behind
    # the sash even at dusk. Leave a few upper windows partly shuttered.
    p.block(x,-.038,z,w+.094,.074,h+.102,'Pitch tar')
    p.block(x,-.079,z,w+.067,.049,h+.074,frame)
    p.block(x,-.107,z,w-.041,.028,h-.055,shade)
    p.block(x,-.099,z-h*.5-.027,w+.122,.135,.046,frame)
    if muntins:
        p.block(x,-.127,z,.029,.023,h-.034,frame)
        for j in range(muntins):
            p.block(x,-.129,z+h*((j+1)/(muntins+1)-.5),w-.01,.027,.026,frame)


def warehouse(b,a,w,h,r,colour,roof,floors,kind):
    detail=abs(b)<36
    prng=Random(round(b*5177))
    length=prng.uniform(7.32,10.86)
    start=1.92+prng.uniform(-.099,.123)
    s=h/floors
    wall=paints[colour][0]
    nail=wall+' • cover'
    door=wall+' • door'
    trim='White pine' if colour not in (3,4) else door
    base=city_parts()
    # Piles rest in two rows, including the diagonal raking piles on the
    # corner. A pale sawn sill sits above the dark stripe left by high water.
    count=round(w/.704)
    for j in range(2):
        y=.16+1.57*j
        for k in range(count+1):
            x=(w-.4)*(k/count-.5)
            dx=prng.uniform(-.071,.071)
            foot=y-prng.uniform(.03,.19)
            base.tube((x+dx,foot,-.33),(x,y,start-.191),.105,'Pitch tar',.093,n=7)
            base.tube((x+dx,foot,-.34),(x+dx*.699,foot+(y-foot)*.31,.39),.11,'Tide mark',n=7)
        base.block(0,y,start-.231,w-.04,.296,.228,'Load hook')
        for sign in (-1,1):
            x=sign*(w/2-.24)
            base.tube((x+sign*.146,y-.27,-.17),(x-sign*.25,y,start-.121),.112,'Tide mark',.097,7)
            base.tube((x*.242,y+.045,.151),(x,y+.047,start-.29),.069,'Pitch tar',n=6)
    for side in (-1,1):
        base.block((w/2-.234)*side,length/2,start-.167,.315,length,.182,'Pitch tar')
    base.block(0,length/2,start-.085,w+.03,length+.064,.166,'Deck end')
    base.block(0,.047,start-.018,w+.082,.141,.113,door)
    base.draw('Tarred piles',*river(b,a),0,angle)
    p=city_parts()
    endwall=[(-w/2,0),(w/2,0),(w/2,h),(0,h+r),(-w/2,h)]
    solid(p,endwall,length/2,length,wall)
    n=round(w/.156)
    for i in range(n):
        x=w*((i+.5)/n-.5)
        height=h+r*(1-abs(x)*2/w)
        p.block(x,-.015,height*.5,.045,.041,height,nail)
    p.block(0,-.036,.094,w+.082,.126,.132,door)
    for sign in (-1,1):
        p.block(sign*(w*.5-.052),-.027,h*.5,.108,.092,h,trim if kind in (1,4) else door)
        p.block(sign*w*.5,length*.5,h-.046,.128,length,.133,door)
    # The upper floors have narrow windows either side of a loading bay.
    glasses=['amber','curtain','smoke','cool','honey','cool','smoke','cool','smoke']
    double=kind in (1,2,4)
    for i in range(floors):
        z=i*s+s*.491
        if kind in (1,4,5) and i:
            p.block(0,-.049,s*i,w+.019,.071,.054,door)
        for side in (-1,1):
            for offset in ((.223,.371) if double else (.324,)):
                glass=prng.choice(glasses)
                if colour==0 and b>0 and i==1 and side<0:
                    glass='honey'
                pane(p,w*offset*side,z,min(w*(.09 if double else .13),s*.361),
                     s*(.466 if double else .526),glass,trim,2 if detail else 1)
        if kind in (1,4) and i>0:
            pane(p,0,z,.62,s*.559,prng.choice(glasses),trim,2)
            continue
        # Boarded sliding doors and iron straps, with the loading hatch
        # either closed or set back beneath the projecting hoist.
        width=w*(.213 if double else .257)
        dh=s*.796
        y=i*s+.138+dh/2
        p.block(0,-.048,y,width+.137,.068,dh+.071,trim if kind==1 else door)
        p.block(0,-.089,y,width,.052,dh,'Tide mark')
        for sign in (-1,1):
            X=sign*width*.25
            tint=door if kind!=3 else 'Kromgrønn'
            if i==0 and sign==1 and kind in (0,3):
                p.block(X,-.115,y,width*.42,.026,dh*.894,'curtain')
                continue
            p.block(X,-.121,y,width*.466,.045,dh-.04,tint)
            for dz in (-.32,.32):
                p.block(X*1.23,-.154,y+dz*dh,width*.352,.037,.052,'iron')
            p.block(X*.293,-.169,y,.028,.054,.127,'iron')
        p.block(0,-.137,y-dh*.5,width+.118,.234,.074,'Deck end')
    pane(p,0,h+.331,.58,.72,prng.choice(glasses),trim,1)
    if kind in (0,2,3):
        p.block(0,-.292,h+r*.754,.114,.873,.116,'Load hook')
        beam(p,-.056,h+r*.557,-.522,h+r*.764,0,.081,.111,'Pitch tar',True)
        p.tube((-.078,-.626,h+r*.703),(.078,-.626,h+r*.703),.083,'iron',n=8)
        p.vertical(0,-.639,h-.07,h+r*.699,.016,'Oakum',n=5)
        p.vertical(0,-.639,h-.126,h+.025,.041,'iron',n=6)
    # The short end faces the water. Continue the windows around the right
    # return so that the last few bays remain visible on camera movement.
    for i in range(floors):
        for j in range(4):
            y=.87+j*(length-1.6)/3
            z=(.5+i)*s
            p.block(w*.5+.022,y,z,.064,.51,.714,trim)
            p.block(w*.5+.061,y,z,.034,.425,.618,prng.choice(glasses))
            p.block(w*.5+.084,y,z,.027,.032,.653,trim)
    # Broad planes, thin raised tile courses and a rolled ridge cap.
    for sign in (-1,1):
        e=w*.5+.127
        top=h+r+.059
        low=h-.039
        beam(p,0,top,sign*e,low,length*.5,.131,length+.417,roof)
        beam(p,0,top-.037,e*sign,low-.037,-.206,.121,.109,trim if kind!=3 else door)
        beam(p,0,top+.048,e*sign,low+.048,-.214,.052,.093,roof)
        p.block(e*sign,length*.5,low-.045,.103,length+.441,.096,'Pitch tar')
        n=round(hypot(e,top-low)/.244)
        for j in range(1,n):
            t=j/n
            p.block(e*sign*t,length*.5,top+(low-top)*t+.084,.049,length+.374,.045,roof)
        if sign==1 and detail:
            for j in range(1,round(length/.387)):
                beam(p,.03,top+.093,e-.03,low+.117,j*.387,.04,.038,roof)
    p.tube((0,-.272,h+r+.14),(0,length+.242,h+r+.14),.093,roof,n=7)
    if kind!=2:
        v=prng.uniform(1.91,5.11)
        p.block(.61,v,h+r-.283,.368,.397,1.25,'brick')
        p.block(.61,v,h+r+.363,.438,.468,.118,'stone')
        p.block(.61,v,h+r+.491,.291,.337,.151,'Pitch tar')
    p.draw('River warehouse • '+wall,*river(b,a),start,angle)


# Leave a gap for the bridge landing, then step back towards the bend.
wharves=[
    (6.72,-2.42,4.51,5.19,2.081,0,'Old tiles',3,0),
    (11.98,-2.13,5.36,5.79,2.097,1,'Hewn slate',4,1),
    (17.15,-3.25,4.46,4.612,2.022,2,'Roof clay',3,3),
    (22.39,-2.32,5.61,6.21,2.231,6,'Hewn slate',4,2),
    (28.39,-2.21,5.12,5.633,2.06,3,'Roof clay',3,4),
    (35.98,-2.46,4.91,4.743,2.105,5,'Weathered slate',3,5),
    (41.41,-1.92,5.52,4.179,1.981,4,'Hewn slate',3,3),
    (47.53,-2.55,6.19,5.821,2.559,1,'Old tiles',4,2),
    (53.05,-2.07,4.02,5.016,1.821,2,'Roof clay',3,5),
    (-21.02,-2.61,5.13,4.226,2.031,1,'Old tiles',3,5),
    (-26.76,-2.18,5.44,4.796,2.17,6,'Hewn slate',3,2),
    (-32.31,-2.92,5.02,4.052,2.057,7,'Old tiles',3,0),
    (-38.54,-1.86,5.57,3.952,1.939,3,'Roof clay',3,1),
    (-44.26,-2.21,4.83,4.416,1.819,0,'Weathered slate',3,5),
    (-49.11,-1.82,4.31,3.631,1.762,1,'Old tiles',3,0),
    (-54.98,-2.38,6.17,3.942,1.993,2,'Hewn slate',3,2)]
for spec in wharves:
    warehouse(*spec)

group('12  •  Nidarosdomen')
city_bond(surface('Soapstone','a09887',.74,texture=('665f55',(2.81,2.36,1.47),.018)),True)
surface('Carved stone','d3c5a9',.73,texture=('938775',(3.23,2.72,2.26),.019))
surface('Tracery','b8ac96',.68,texture=('7b7167',(3,4,2),.014))
surface('Deep reveal','403b39',.83)
surface('North aisle','4f514a',.67)
surface('Church glass','c57939',.27,.17,('553430',(6,6,9),.009),.67)
surface('Green copper','408779',.56,.25,('1c564a',(4,6,.69),.013))
surface('Verdigris','6db393',.47,.31,('377965',(3,3,.81),.011))
surface('Old copper','285648',.59,.29,('163c35',(5,5,.42),.008))


def lancet(p,x,y,z,w,h,lit=False):
    for i,(width,k,mat) in enumerate(((1.27,1.091,'Carved stone'),(1,1,'Deep reveal'),
                                     (.687,.919,'Church glass' if lit else 'North aisle'))):
        r=w*width*.5
        t=z+h*k
        solid(p,[(x-r,z),(x+r,z),(x+r,t-r*1.56),(x+r*.771,t-r*.869),
                 (x,t),(x-r*.771,t-r*.869),(x-r,t-r*1.56)],y-i*.024,.063,mat)
    if w>.191:
        p.block(x,y-.084,z+h*.367,.024,.024,h*.736,'Tracery')
        p.block(x,y-.084,z+h*.47,w*.777,.024,.027,'Tracery')


def turret(p,x,y,z,h,r,spire):
    p.block(x,y,z+h*.42,2*r,2*r,h*.84,'Tracery')
    for a,m in ((0,'Soapstone'),(.664,'Carved stone'),(.794,'Soapstone')):
        p.block(x,y,z+(a+.05)*h,2.36*r,2.36*r,.1*h,m)
    if spire:
        p.vertical(x,y,z+h*.864,z+h*1.66,1.375*r,'Old copper',.012,6)
    else:
        taper(p,x,y,z+h*.882,r*2.63,r*2.63,.31*h,.011,.011,'Carved stone')
    p.vertical(x,y,z+(1.642 if spire else 1.17)*h,z+(1.802 if spire else 1.316)*h,
               .027,'Brass acorn',.015,5)


def cathedral():
    x,d,z=2.491,23.66,2.178
    turn=radians(-19)
    p=city_parts()
    p.block(-.34,0,-.129,13.27,4.39,.485,'Soapstone')
    p.block(0,0,-.136,2.75,6.95,.493,'Soapstone')
    p.block(-.34,0,.119,13.12,4.22,.268,'Tracery')
    p.block(-.84,0,1.769,10.712,2.24,3.51,'Soapstone')
    p.block(-.97,0,1.086,10.36,3.81,2.075,'Soapstone')
    # Transept, aisles and green folded nave roof.
    for s in (-1,1):
        beam(p,0,4.926,s*1.236,3.438,-.84,.106,10.98,'Green copper',True)
        beam(p,s*1.078,2.742,s*2.034,2.059,-.92,.085,10.74,'Old copper',True)
        p.block(-.84,s*1.14,3.41,10.86,.154,.136,'Carved stone')
        p.block(-.84,s*1.932,1.988,10.64,.14,.132,'Carved stone')
        for i in range(30):
            beam(p,0,4.984,s*1.216,3.484,-6.12+i*.362,.048,.041,'Verdigris',True)
    p.block(-.842,0,4.942,10.94,.102,.111,'Old copper')
    solid(p,[(-1.128,0),(1.128,0),(1.128,3.61),(0,4.982),(-1.128,3.61)],0,6.591,'Soapstone')
    for s in (-1,1):
        beam(p,0,4.986,s*1.211,3.549,0,.117,6.674,'Green copper')
        beam(p,0,4.986,s*1.211,3.549,-3.357,.117,.118,'Carved stone')
        p.block(s*1.033,-3.321,1.861,.243,.35,3.716,'Tracery')
        turret(p,s*1.034,-3.318,3.476,.651,.099,False)
    for k in range(5):
        lancet(p,(k-2)*.321,-3.314,.86,.21,1.221,k%3!=0)
    for z1,r,m in ((-3.316,.802,'Carved stone'),(-3.391,.686,'Deep reveal'),(-3.426,.583,'Church glass')):
        p.tube((0,z1+.061,2.886),(0,z1-.061,2.886),r,m,n=16)
    for k in range(12):
        a=k*pi/6
        beam(p,0,2.886,.677*cos(a),2.886+.677*sin(a),-3.507,.049,.052,'Tracery')
    p.tube((0,-3.454,2.886),(0,-3.555,2.886),.156,'Carved stone',n=8)
    lancet(p,0,-3.32,3.877,.19,.635)
    # The springing feet of the flyers stand proud of each aisle.
    for i,u in enumerate((-5.479,-4.69,-3.881,-3.072,-2.263,-1.454,1.484,2.29,3.096)):
        lancet(p,u,-1.134,2.755,.364,.592,i%3==1)
        lancet(p,u,-1.926,.539,.34,1.212,i%3!=1)
        a=u+.39
        for s in (-1,1):
            p.block(a,s*1.99,1.267,.142,.284,2.521,'Tracery')
            p.block(a,s*1.113,2.782,.104,.121,1.376,'Carved stone')
            beam(p,1.976*s,2.418,1.12*s,3.237,a,.146,.136,'Carved stone',True)
            beam(p,1.948*s,2.105,1.12*s,2.966,a,.063,.067,'Tracery',True)
            turret(p,a,s*1.982,2.448,.531,.087,False)
    # Square western towers with open belfries, stepped pinnacles and no dome.
    for s in (-1,1):
        a,v=-5.824,s*1.509
        p.block(a,v,2.457,1.381,1.391,4.914,'Soapstone')
        for u in (-1,1):
            for t in (-1,1):
                p.block(a+.619*u,v+.632*t,2.349,.201,.201,4.698,'Tracery')
                turret(p,a+.61*u,v+.625*t,4.666,.908,.113,False)
            lancet(p,a+u*.228,v-.705,3.694,.282,.867)
            lancet(p,a+u*.228,v-.705,2.58,.225,.83,True)
            p.block(a-.712,v+u*.233,4.096,.071,.282,.816,'Deep reveal')
        for y in (2.416,3.55,4.73,4.959):
            p.block(a,v,y,1.548,1.557,.106,'Carved stone')
        p.block(a,v,5.023,1.47,1.47,.073,'Deep reveal')
    # Faceted eastern octagon, with separate buttresses between the windows.
    p.vertical(4.087,0,.102,3.643,1.871,'Soapstone',n=8)
    for y in (1.074,2.175,3.573):
        p.vertical(4.087,0,y,y+.128,1.977,'Carved stone',n=8)
    p.vertical(4.087,0,3.697,4.569,1.984,'Green copper',1.061,8)
    p.vertical(4.087,0,4.562,4.749,1.066,'Tracery',n=8)
    p.vertical(4.087,0,4.728,5.872,1.124,'Old copper',.01,8)
    for k in range(8):
        a=k*pi/4
        u,v=4.087+1.84*cos(a),1.84*sin(a)
        p.vertical(u,v,.12,3.67,.114,'Tracery',n=6)
        turret(p,u,v,3.473,.632,.094,False)
        b=a+pi/8
        for j in (-1,1):
            u=4.087+1.716*cos(b)-j*.228*sin(b)
            v=1.716*sin(b)+j*.228*cos(b)
            p.vertical(u,v,2.361,3.344,.132,'Deep reveal',.11,7)
            p.vertical(u,v,1.283,2.153,.129,'Church glass',.109,7)
    # Crossing, louvred belfry and the long copper needle above the ridge.
    p.block(0,0,4.421,2.093,2.091,3.522,'Soapstone')
    for y in (4.42,4.79,5.966,6.185):
        p.block(0,0,y,2.236,2.25,.11,'Carved stone')
    for i in range(4):
        u=(i-1.5)*.396
        lancet(p,u,-1.057,4.859,.271,.98,i in (1,2))
        p.block(-1.067,u,5.324,.048,.247,.859,'Deep reveal')
        p.block(-1.088,u,5.36,.062,.032,.88,'Tracery')
    for u in (-.949,.949):
        for v in (-.949,.949):
            p.block(u,v,5.225,.225,.224,2.317,'Carved stone')
            turret(p,u,v,5.885,1.019,.143,True)
    for base,top,r,R,finish in ((6.161,6.688,1.199,.922,'Old copper'),
                                 (6.679,9.741,.926,.146,'Green copper'),
                                 (9.733,10.126,.152,.021,'Verdigris')):
        p.vertical(0,0,base,top,r,finish,R,n=8)
        for i in range(8):
            a=i*pi/4
            p.tube((r*cos(a),r*sin(a),base),(R*cos(a),R*sin(a),top),.024,'Verdigris',.013,5)
    p.vertical(0,0,9.993,10.661,.023,'Brass acorn',.012,6)
    p.vertical(0,0,10.093,10.203,.047,'Brass acorn',.071,7)
    p.vertical(0,0,10.198,10.274,.071,'Brass acorn',.036,7)
    p.block(0,0,10.484,.372,.05,.039,'Brass acorn')
    p.draw('Nidaros • cathedral close',x,d,z,turn,.008)
    for u,v,h,power in [(-5.62,-3.72,3.56,71),(.285,-6.57,3.46,114),(0,-4.44,6.58,142),(5,-3.817,2.8,69)]:
        def pos(a,b,c):
            return xyz(x+a*cos(turn)-b*sin(turn),d+b*cos(turn)+a*sin(turn),z+c)
        lamp('Cathedral flood',pos(u,v,h-2.11),power,2.43,'ffcd93',pos(u,v+3.29,h))
    lamp('Needle',xyz(x+1.5,d-2.17,z+5.99),97,1.23,'80cabc',xyz(x,d,z+7.91))


cathedral()

group('13  •  The riverbanks')
ground=1.823


def quay(i,j):
    x=-64+i
    edge=9+(x-2)*sb/cb
    return xyz(x,edge+(max(53,edge+5)-edge)*j/32,ground)


grid_mesh('Bank',128,32,quay,'Turf')
p=city_parts()
p.block(0,.37,.748,129,1.223,2.102,'Pier granite')
p.block(0,-.185,.032,129,.307,.73,'Wet stone')
p.block(0,.919,1.741,129,2.532,.219,'Cut granite')
p.block(0,1.611,1.837,129,3.13,.038,'Promenade')
p.block(0,10.483,1.833,113,3.027,.034,'Promenade')
p.block(0,8.448,1.848,6.25,5.049,.055,'Promenade')
p.draw('Kjøpmannsgata quay',*river(0,0),0,angle)
for sign,a in ((1,0),(-1,end)):
    p=city_parts()
    p.block(0,sign*.931,.771,6.91,2.439,2.668,'Pier granite')
    for side in (-1,1):
        p.block(side*3.289,-sign*.122,1.181,.558,.734,2.419,'Pier granite')
        p.block(side*3.289,-sign*.122,2.403,.633,.806,.157,'Cut granite')
    solid(p,[(-.31*sign,2.397),(6*sign,1.891),(6*sign,1.76),(-.31*sign,1.745)],
          0,6.25,'Promenade',True)
    p.draw('Bank abutments',*river(0,a),0,angle)
    for side in (-1,1):
        city_lamp(*river(side*3.244,a-.076*sign),2.473,2.75,power=23)


def bend(b):
    u=max(0,b-4)
    cut=min(1,max(0,(b-14)/27))
    return end-.46*u-.0079*u*u+min(1,u*.2)*(.39*sin(.26*b)+.18*cos(.73*b))+4.84*cut**2*(3-2*cut)


def trail(b):
    return 6.61+.623*sin(.28*b)+.23*cos(.52*b)


def east_z(b,t):
    h=min(1,max(0,(t-.18)/3.68))
    slope=-.39+(ground+.53)*h+.108*sin(1.31*b+.82*t)+.059*cos(3*b-t)+.039*max(t-11,0)
    x=max(0,min(1,abs(t-trail(b))-1.45))*max(0,min(1,(b-3)*.81))
    return ground+x*(slope-ground)


def bank(i,j):
    b,t=i*.39-26,(96-j)*.472
    t+=(trail(b)-14*.472)*min(1,t/4.72,max(0,(20-t)/7))
    return point(b,bend(b)-t,east_z(b,t))


# Put the worn riverside path on the same mesh as the bank so that it
# follows the bend precisely even after the app simplifies the terrain.
towpath=grid_mesh('Bank',288,96,bank,'Turf')
towpath.data.materials.append(surface('Raked gravel','beab8c',.851,texture=('8b785e',(7,8,3),.026)))
for f in towpath.data.polygons:
    i,j=divmod(f.index,96)
    if 79<=j<85 or (j<82 and abs((i+.5)*.39-26)<3):
        f.material_index=1

group('14  •  Midtbyen')
# Two lanes of low townhouses behind the long wharves. There is a small
# opening around the bridgehead before the street turns right at the close.
p=city_parts()
for sign in (-1,1):
    p.block(sign*3.048,6.27,1.895,.16,8.44,.113,'Cut granite')
p.block(-10.869,3.655,1.846,13.983,2.641,.069,'Promenade')
p.draw('Plassen',*river(0,0),0,angle)
for b,a,w,d,h,finish,r in [(-15.803,6.26,3.446,3.32,2.964,'cream','gable'),
                           (-12.238,6.46,3.24,3.759,2.61,'Oxblood','front'),
                           (-8.071,6.081,4.342,3.599,2.417,'c9d3c8','gable')]:
    city_house(*river(b,a),ground,w,d,h,finish,r,angle,
               floors=2,bays=4,roof_mat='slate' if r=='front' else 'tile',detail=1)
village=Random(3371)
walls=['cream','Chalk','Ochre','Linden','Oxblood','white','white','sage','Tobacco','stone','rose']
tiles=['Roof clay','Hewn slate','Weathered slate','Old tiles','tile','slate']


def townhouse(b,a,w,l,h):
    x,d=river(b,a)
    if d>44 or abs(x)>49:
        return
    roof=village.choice(['gable','front','gable','hip'])
    finish=village.choice(walls)
    r=min(w*.44,l*.526,village.uniform(.924,1.417))
    if d>26 and -7.11<x<8.42:
        h*=.548
        r*=.688
    city_house(x,d,ground,w,l,h,finish,roof,angle,floors=2 if h<3.7 else 3,
               bays=3 if w<3.47 else 4,roof_h=r,detail=0,roof_mat=village.choice(tiles))


for a,b0,b1 in [(14.99,1.423,52),(14.44,-46,-18.56),(22.44,-38,48),(30.72,-31,43),
                (38.842,-23,37),(46.9,-9,30),(53.3,8,28),(61.32,16,25)]:
    b=b0
    while b<b1:
        w=village.uniform(2.702,4.71)
        l=village.uniform(3.32,4.89)
        d=river(b+w/2,a)[1]
        h=village.uniform(2.18,4.103)+(1.357 if d<20 else 0)
        townhouse(b+w/2,a+village.uniform(-.15,.15),w,l,h)
        b+=w+village.choice([.341,.47,2.87,3.8])


group('15  •  The green hills of Bymarka')
# Distant alder and spruce recede into soft blue light. The forest and its
# little roofs are included in the same static sky layer as the two ridges.
woodland=Random(5811)


def haze(name,tone,amount,shadow=None):
    m=surface(name,tone,.925,texture=(shadow,(.688,.54,.86),.008) if shadow else None)
    tree=m.node_tree
    base=tree.nodes['Principled BSDF']
    base.inputs['Specular IOR Level'].default_value=.14
    veil=tree.nodes.new('ShaderNodeEmission')
    tints=dict(dawn='c4958b',evening='919aa4',dusk='83637b',night='29375b',day='abc1d4')
    for frame,phase in moments:
        key(veil.inputs[0],'default_value',color(tints[phase]),frame)
    blend=tree.nodes.new('ShaderNodeMixShader')
    blend.inputs[0].default_value=amount
    tree.links.new(base.outputs[0],blend.inputs[1])
    tree.links.new(veil.outputs[0],blend.inputs[2])
    tree.links.new(blend.outputs[0],tree.nodes['Material Output'].inputs[0])
    return m


def shoulder(x):
    return 2.76*exp(-.0033*(x+36)**2)+3.25*exp(-.0037*(x-32)**2)


for k,(depth,h,opacity,tone) in enumerate([(79,-.481,.817,'496473'),(69,1.077,.663,'4b5d56')]):
    finish=haze('Blue slopes '+str(k),tone,opacity,'313f47')
    line=[woodland.uniform(-.093,.131) for _ in range(1321)]
    def ridge(i,j):
        x=(i-660)*.12
        d=depth+(j-6)*.75
        h0=h+.52*cos(.229*x+k*3.19)+.278*sin(.486*x-2*k)+.126*cos(1.13*x)+.71*sin(.098*x+.876)
        h0+=1.096*shoulder(x)-.412*max(0,6-j)**2-.149*max(0,j-6)**2
        return xyz(x,d,h0+line[i])
    grid_mesh('Wooded ridge • horizon',1320,10,ridge,finish)


def rise(x,d):
    f=max(0,min(1,(d-40)/14))
    h=1.31+.59*sin(.198*x+1.713)+.219*cos(.341*x)+.141*cos(x*.743)
    return 1.756+f*(h+shoulder(x))-.096*max(0,d-54)**2+.118*sin(.82*x+d*.741)


grid_mesh('Wooded ridge • hillside',392,72,lambda i,j: xyz(i/3-65,40+j*.303,rise(i/3-65,40+j*.303)),
          haze('Distant moss','506043',.297,'314537'))
pine_colours=[haze('Spruce '+str(i),tone,.316) for i,tone in enumerate(
              ['254439','304c45','3b5544','425335','566039','445533','6b6a3a'])]
cottages=[haze('Homestead '+str(i),tone,.284) for i,tone in enumerate(
          ['edd9b3','c3bdab','cc8556','c9a35c','873f33','3d4c55','9e5c44'])]
forest=city_parts()


def crest(x,d,height,spruce):
    root=rise(x,d)-height*.169
    h=height*woodland.uniform(.918,1.073)
    shape=woodland.random()*4
    radii=[(.06,.292),(.52,.143),(.44,.195),(.974,.008)] if spruce else [
           (.004,.342),(.551,.483),(.817,.329),(.934,.154)]
    vertices=[]
    faces=[]
    for j,(z,r) in enumerate(radii):
        for i in range(5):
            t=i*2*pi/5+.19*j+shape
            R=h*r*woodland.uniform(.82,1.14)
            vertices.append((x+R*cos(t),d+R*sin(t),root+h*z*woodland.uniform(.951,1.073)))
            a,b=j*5+i,j*5+(i+1)%5
            if j:
                faces.append((a-5,b-5,b,a))
    faces.append(tuple(range(15,20)))
    k=woodland.choice([0,1,1,2]) if spruce else woodland.choice([3,3,4,5,2,4,6])
    forest.add(vertices,faces,pine_colours[k])


for j in range(5510):
    x,d=woodland.uniform(-57,57),woodland.uniform(41.5,55.731)
    h=woodland.uniform(.517,1.312)*(.851+.257*sin(x*.67+d*.862))
    crest(x,d,h,d>53.731 or woodland.random()<.236)
for i in range(930):
    x=(i-463)*.115
    crest(x,54+woodland.uniform(-.38,.823),woodland.uniform(.218,.627),True)
for i in range(199):
    # Tuck small cottages into clearings beneath the treeline. Keep both
    # sloping roof planes and a chimney where a cottage breaks the skyline.
    x=woodland.uniform(-52,52)
    d=woodland.uniform(42,52)
    h=rise(x,d)+woodland.uniform(.64,1.031)
    w=woodland.uniform(.428,.912)
    l=woodland.uniform(.534,.714)
    r=woodland.uniform(.269,.458)
    wall=woodland.choice(cottages[:5])
    roof=woodland.choice(cottages[5:])
    solid(forest,[(x-w,h-1.324),(x+w,h-1.324),(x+w,h),(x,h+r),(x-w,h)],d,l*2,wall)
    for s in (-1,1):
        beam(forest,x,h+r,x+(w+.062)*s,h,d,.061,2*l+.121,roof)
        for n in range(2):
            forest.block(x+s*w*.618,d-l-.014,h-.228-.388*n,.134,.03,.224,
                         woodland.choice(['amber','curtain','cool','smoke','smoke']))
    if i%3==1:
        forest.block(x+w*.448,d,h+r*.766,.126,.112,.498,wall)
forest.draw('Wooded ridge • spruce and villas',0,0,0)

group('16  •  Riverside lindens and birch')
# Shade inside each crown and a few light sprays at its edge. A thicket can
# share its foliage pass with the other trees in the same depth interval.
garden=Random(10261)
greens=['243923','395429','59732d','81933c','a8ac3a','69873b','b2b338','4a6630','719149','305033']
crowns=Batch([foliage('Riverside '+str(k),h) for k,h in enumerate(greens)])
boughs=city_parts()


def spray(p,r,stretch,kind,close):
    def spot(a,u,z):
        return p+xyz(cos(a)*u,sin(a)*u,z*stretch)*r
    dark,body,pale=kind
    ring=[]
    for i,(z,u) in enumerate(((-.931,.398),(-.148,.971),(.64,.804),(.913,.396))):
        prev=ring
        ring=[]
        for j in range(7):
            a=j*(2*pi/7)+.326*i
            ring.append(spot(a,u*garden.uniform(.83,1.14),z*garden.uniform(.75,1.248)))
        if not i:
            crowns.face(ring[::-1],dark)
            continue
        for j in range(7):
            col=garden.choice([dark,body]) if i==1 else body if i==2 else garden.choice([pale,body,body])
            crowns.face([prev[j-1],prev[j],ring[j],ring[j-1]],col)
    crowns.face(ring,pale)
    for j in range(77 if close else 27):
        a=j*2.39+garden.random()
        z=garden.uniform(-.816,.973)
        radius=sqrt(1-z*z*.824)
        bud=spot(a,radius*.72,z*.684)
        mid=spot(a,radius*1.044,z*1.17)
        for k in (-1,1):
            v=spot(a+k*garden.uniform(.06,.483),radius*garden.uniform(1.087,1.381),z+garden.uniform(-.21,.18))
            v-=up*r*.131
            width=garden.uniform(.051,.131)*r
            side=xyz(-width*sin(a),width*cos(a),.38*width)
            tint=garden.choice([dark,body]) if z<-.137 else garden.choice([body,pale,body])
            crowns.face([bud,mid-side,v,mid+side],tint)


def linden(x,d,z,h,spread=1,autumn=False):
    close=d<28
    # A bent, tapering trunk. The leader and branches reach the centres
    # of the sprays, including the little shade crowns below the fork.
    base=Vector((x,d,z-.091))
    fork=base+Vector((.024,-.01,.36))*h
    boughs.tube(base,fork,.026*h,'Bark',.016*h,n=8 if close else 6)
    count=17 if close else 12
    shade=garden.choice([(1,3,6),(1,2,4)]) if autumn else garden.choice([(0,1,5),(1,2,3),(0,7,3),(9,7,8)])
    for i in range(count):
        a=i*2.4+garden.uniform(-.234,.231)
        high=.448+.444*(i+.5)/count
        u=.014+sin((high-.308)*5.26)*garden.uniform(.113,.239)*spread
        end=base+Vector((.032+cos(a)*u,sin(a)*u,high))*h
        joint=fork.lerp(end,.412)+up*(.018*h)
        if i%2==0 or close:
            boughs.tube(fork,joint,.011*h,'Bark',.008*h,n=5)
            boughs.tube(joint,end,.008*h,'Bark',.003*h,n=5)
        r=h*garden.uniform(.121,.164)
        spray(xyz(*end),r*spread,1.079/spread,shade,close)


for b,a,h,spread in [(-17.78,1.48,5.35,1.03),(-15.64,.78,3.63,1.03),
                     (-11.641,1.208,4.116,.91),(-8.792,1.145,3.58,1.13),
                     (-5.88,1.331,4.614,1.),(-4.336,3.44,4.54,.859),
                     (-5.196,6.445,3.524,1.095),(-16.831,9.48,6.14,1.13),
                     (-15.23,11.74,4.693,.933),(-17.891,11.77,5.24,.84),
                     (-10.91,8.591,4.116,.917),(-7.588,8.132,3.391,1.093),
                     (3.74,2.642,3.891,1.045),(3.931,8.881,5.511,.854),
                     (32.232,1.95,5.526,.928),(31.928,5.204,6.782,.945),
                     (32.655,8.823,7.664,.903)]:
    linden(*river(b,a),1.824,h,spread,b in (-16.831,-15.64,3.74,32.232))

for a in (8.92,12.091,18.619,26.24,34.842,42.283,49.72,57.12):
    b=-48
    while b<53:
        b+=garden.uniform(1.71,4.024)
        x,d=river(b,a+garden.uniform(-.412,.462))
        if abs(x)>45 or d>43 or (-19<b<3 and a<17):
            continue
        h=garden.uniform(4.092,6.719) if d<26 else garden.uniform(2.874,4.821)
        if b>0 and a<17:
            h+=garden.uniform(.67,2.01)
        if -6.86<x<8.21 and d>25.5:
            h*=.688
        linden(x,d,ground,h,garden.uniform(.814,1.18),garden.random()<.214)

group('17  •  Boats at the wharves')
stain('Pine heart','c48241','93552c',(1,5,9))
surface('Boathouse blue','124060',.29,.116,('0d2f4c',(1,4,7),.006))
surface('Enamel','fff4d7',.312,.107)
surface('Copper oxide','a13927',.435)
surface('Canvas','4b6962',.92,texture=('325153',(8,8,8),.006))
surface('Cork float','e96923',.421)
surface('Painter','ac9871')
surface('Flag red','c21b29',.641)
surface('Flag blue','0f2546',.571)


def flag(b,a,z,scale):
    p=city_parts()
    # Norway's 6-1-2-1-12 field. The fixed first column sits on the staff and
    # gives the cloth a free end for the light breeze in the live renderer.
    stops=[0,6,7,8,9,10,13,16,19,22]
    heights=[0,6,7,9,10,16]
    def cloth(u,v):
        t,w=u/22,v/16
        return (-t*scale,.13*t*sin(7.3*t+w)*scale,(-v/22+.039*t*cos(t*5+w))*scale)
    for i,u in enumerate(stops[:-1]):
        for j,v in enumerate(heights[:-1]):
            m='Flag blue' if 7<=u<9 or v==7 else 'Enamel' if 6<=u<10 or 6<=v<10 else 'Flag red'
            p.add([cloth(l,t) for l,t in ((u,v),(stops[i+1],v),(stops[i+1],heights[j+1]),
                                          (u,heights[j+1]))],[(0,1,2,3)],m)
    ob=p.draw('Norwegian colours',*river(b,a),z,angle+.26)
    ob['breeze']=1.


def skiff(b,a,length,finish,canopy=False):
    p=city_parts()
    k=length/4.69
    def hull(t,i,s):
        breadth=(1-t*t)**.682*(1-.086*t)*.764
        h,w,y=[(-.266,0,.871),(-.075,.674,.916),(.066,.885,.952),(.26,.978,.977),
               (.415,1,1),(.406,.926,.984),(.072,.798,.94),(-.103,0,.873)][i]
        return (t*2.345*y*k,w*s*breadth*k,(h+.211*t*t+.041*t)*k)
    tones=['Copper oxide',finish,finish,'Enamel','Pine heart','Pine heart','Deck end']
    for s in (-1,1):
        for j in range(18):
            t,u=(j-9)/9,(j-8)/9
            for i,m in enumerate(tones):
                vs=[hull(t,i,s),hull(u,i,s),hull(u,i+1,s),hull(t,i+1,s)]
                p.add(vs,[(0,1,2,3) if s<0 else (0,3,2,1)],m)
            for row,r,mat in ((3,.019,finish),(4,.033,'Pine heart')):
                p.tube(hull(t,row,s),hull(u,row,s),r*k,mat,n=5)
        for j in (-6,-4,-2,0,2,4,6):
            p.tube(hull(j/9,6,s),hull(j/9,5,s),.029*k,'Load hook',n=4)
        for t in (-.51,.363):
            x,y,z=hull(t,4,s)
            p.vertical(x,y+s*.044*k,z-.265*k,z+.039*k,.067*k,'Enamel',.041*k,6)
    for sign in (-1,1):
        p.tube(hull(sign,0,1),hull(sign,4,1),.051*k,'Pine heart',.041*k,5)
        x,y,z=hull(sign,4,1)
        # Short curved painters to a pair of tarred mooring piles.
        tx,ty=x+sign*.217*k,1.071*k
        p.vertical(tx,ty,-.35,1.129*k,.079*k,'Pitch tar',n=7)
        p.vertical(tx,ty,.98*k,1.161*k,.083*k,'White pine',n=7)
        def rope(t):
            return (x*(1-t)+tx*t,ty*t,z*(1-t)+.877*k*t-.529*k*t*(1-t))
        for i in range(4):
            p.tube(rope(i*.25),rope((i+1)*.25),.019*k,'Painter',n=5)
    for x in (-.978,0,.978):
        p.block(k*x,0,.292*k,.261*k,(1.378-.133*abs(x))*k,.076*k,'Pine heart')
    if canopy:
        for u in (-1.398,.096):
            for v in (-.529,.529):
                p.vertical(u*k,v*k,.23*k,1.142*k,.023*k,'iron',n=5)
        for v in (-1,1):
            beam(p,v*.71*k,1.141*k,0,1.272*k,-.63*k,.082*k,1.797*k,'Canvas',True)
        taper(p,.631*k,0,.211*k,1.224*k,1.32*k,.547*k,.798*k,1.09*k,'Enamel')
        p.block(.613*k,0,.926*k,.089*k,.856*k,.388*k,'Blue glass')
        p.block(.613*k,0,1.128*k,.103*k,.908*k,.061*k,'Pine heart')
        p.vertical(-2.099*k,0,.493*k,1.816*k,.027*k,'Pine heart',.02*k,6)
        flag(b-2.099*k,a,1.787*k,.733*k)
    else:
        for s in (-1,1):
            p.tube((-1.419*k,s*.418*k,.493*k),(1.261*k,-s*.358*k,(.41+.061*s)*k),
                   .031*k,'Pine heart',n=6)
            p.tube((-1.571*k,s*.461*k,.498*k),(-1.11*k,s*.326*k,.473*k),.072*k,'Ochre',.036*k,5)
        p.vertical(.52*k,.311*k,.009,.241*k,.157*k,'Cork float',.115*k,7)
    p.draw('Nidelva • clinker boat',*river(b,a),0,angle)


skiff(8.181,-4.577,4.03,'Boathouse blue')
skiff(15.99,-5.107,3.49,'Copper oxide')
skiff(31.941,-4.558,5.31,'Boathouse blue',True)
skiff(-27.945,-4.476,4.781,'Copper oxide',True)

group('18  •  On the way to Bakklandet')
surface('Indigo','25334e')
surface('Saffron coat','e6a429')
surface('Tomato','c43f2b')
surface('Sea coat','4c807a')
surface('Fleece','f3ddbf')
surface('Wool','7c5449')
surface('Skin','d69265')
surface('Leather','472d24')
surface('Rubber','202126')


def person(b,a,height,coat,turn=0,bike=False,cap=False,stopped=False,level=deck):
    p=city_parts()
    # The stride, the position of the hands and the bicycle all share a
    # ground point. The near foot sits flat. The trailing heel is lifted.
    def oval(u,v,z,w,l,h,m):
        vs=[]
        fs=[]
        for i,(k,r) in enumerate(((-1,.413),(-.272,1),(.523,.926),(1,.271))):
            for j in range(7):
                t=j*2*pi/7
                vs.append((height*(u+w*r*cos(t)),height*(v+l*r*sin(t)),height*(z+h*k)))
                j0,j1=i*7+j,i*7+(j+1)%7
                if i:
                    fs.append((j0-7,j1-7,j1,j0))
        p.add(vs,fs+[tuple(reversed(range(7))),tuple(range(21,28))],m)

    def limb(u,v,r,mat,R=None):
        p.tube(tuple(k*height for k in u),tuple(k*height for k in v),r*height,mat,
               (r if R is None else R)*height,n=6)

    for s in (-1,1):
        u=s*.062
        stride=0 if stopped else s*.113
        knee=(u,.03+stride*.421,.258)
        ankle=(u*1.147,stride,.051+(.025 if stride<0 else 0))
        limb((u*.633,0,.52),knee,.051,'Indigo',.042)
        limb(knee,ankle,.042,'Indigo',.027)
        limb(ankle,(u*1.14,stride+.084,.029),.036,'Leather')
        hand=(s*.135,-stride,.452)
        if bike and s>0:
            hand=(.236,.154,.549)
        shoulder=(s*.099,.008,.738)
        elbow=(s*.146,-stride*.294,.604)
        limb(shoulder,elbow,.046,coat,.042)
        limb(elbow,hand,.042,coat,.031)
        oval(*hand,.03,.037,.038,'Leather')
    oval(0,0,.622,.125,.081,.198,coat)
    oval(0,.008,.805,.058,.059,.048,'Fleece' if coat!='Fleece' else 'Tomato')
    oval(0,.019,.899,.075,.081,.099,'Skin')
    oval(0,-.024,.937,.079,.076,.078,'Leather')
    if cap:
        oval(0,.014,.973,.088,.119,.049,'Saffron coat' if coat!='Saffron coat' else 'Indigo')
    if bike:
        # A step-through frame, wicker basket and a pair of thin wheels.
        for v in (.113,-.486):
            for i in range(16):
                def tyre(j):
                    return (.281,v+.195*cos(j*pi/8),.209+.195*sin(j*pi/8))
                limb(tyre(i),tyre(i+1),.011,'Rubber')
                if i%4==0:
                    limb((.281,v,.209),tyre(i),.004,'zinc')
        for path in [[(.113,.209),(.077,.421),(-.296,.212),(-.486,.209),(-.316,.412),(.048,.239)],
                     [(-.213,.232),(-.336,.48)]]:
            for i in range(len(path)-1):
                limb((.281,*path[i]),(.281,*path[i+1]),.015,'Gate red')
        limb((.281,.113,.209),(.274,.084,.549),.017,'Railing')
        limb((.209,.134,.549),(.371,.075,.549),.016,'Railing')
        oval(.281,-.336,.493,.043,.081,.021,'Leather')
        oval(.281,.143,.444,.067,.083,.055,'Ochre')
    p.draw('A walk across the river',*river(b,a),level+.011,angle+turn)


for visitor in [(-.896,-49.171,1.318,'Fleece',.088),(-.236,-48.834,1.374,'Wool',.181),
                (1.073,-39.665,1.457,'Indigo',3.21,False,True),
                (-1.375,-30.128,1.281,'Sea coat',-.035),(-.867,-29.589,1.427,'Saffron coat',.032),
                (.752,-23.88,1.326,'Tomato',.015,True),
                (-1.138,-19.623,1.256,'Indigo',2.931,False,True),
                (-.931,-13.313,1.359,'Fleece',-.145),(-.193,-13.142,1.477,'Indigo',.073),
                (2.544,-9.247,1.357,'Saffron coat',-1.471,False,False,True),
                (.691,-3.759,1.311,'Sea coat',3.17)]:
    person(*visitor)


def bridge_light(b,a):
    p=city_parts()
    p.vertical(0,0,-.096,.739,.101,'Railing',.067,7)
    p.vertical(0,0,.729,2.112,.044,'iron',.033,7)
    p.vertical(0,0,1.973,2.098,.067,'iron',.121,7)
    lantern(p,0,0,2.215,.173)
    p.draw('River lamppost',*river(b,a),deck,angle)
    lamp('Pedestrian lantern',point(b,a,deck+2.09),19,.331,'ffc678')


for b,a in [(-2.979,-45.44),(2.979,-36.17),(-2.979,-26.87)]:
    bridge_light(b,a)
for b in (-15.92,-9.49,-5.363):
    city_lamp(*river(b,.349),1.876,2.43,power=15)
city_rail(*river(-18.338,-.18),*river(-3.452,-.18),1.851,.716,style='iron')
for b in (-17,-13.18,-8.62,-5.41):
    city_planter(*river(b,.689),1.869,1.576,.519,.404,'Pitch tar',angle)
for b,a in ((6.61,-2.36),(11.91,-2.12),(22.3,-2.38),(-21.11,-2.65),(-26.71,-2.16)):
    lamp('Wharf lantern',point(b,a-.32,1.728),8.3,.386,'ffaa52')

group('19  •  East bank landing')
# The bridge meets a small stone abutment. A lower floating jetty lies beside
# the willow-shaded bend, with short stairs down from the bridgehead.
p=city_parts()
p.block(4.271,-56.094,1.288,3.179,3.289,2.134,'Pier granite')
p.block(4.266,-56.102,2.367,3.321,3.412,.161,'Cut granite')
p.block(9.111,-52.387,.557,8.931,1.632,.284,'Pitch tar')
for i in range(35):
    p.block(4.782+i*.256,-52.387,.754,.248,1.74,.116,'Footway')
for i in range(6):
    p.block(5.191,-54.342+.241*i,2.294-.241*i,1.29,.329,.256,'Deck end')
    p.block(5.191,-54.37+.241*i,2.415-.241*i,1.337,.354,.053,'Footway')
for i in range(5):
    b=4.893+2.08*i
    for s in (-1,1):
        a=-52.387+.871*s
        p.vertical(b,a,-.41,1.096,.119,'Pitch tar',n=7)
        p.vertical(b,a,1.069,1.194,.124,'Cut granite',n=7)
        p.vertical(b,a,-.31,.379,.128,'Tide mark',n=7)
        if s<0:
            p.vertical(b,a,1.153,1.622,.061,'Railing',n=7)
            if i:
                p.tube((b-2.08,a,1.624),(b,a,1.624),.041,'Deck end',n=5)
p.draw('The landing',*river(0,0),0,angle)
skiff(11.218,-54.314,4.074,'Kromgrønn')

for i in range(147):
    b=3.28+i*.371+garden.uniform(-.211,.126)
    t=garden.uniform(-.274,1.8)
    r=garden.uniform(.213,.634)
    rock(point(b,bend(b)-t,max(-.21,east_z(b,t)-.036)),(r*1.097,r*.908,r*.729))
for i in range(332):
    b=3.44+garden.random()*53
    t=garden.uniform(1.201,trail(b)-1.737)
    z=east_z(b,t)
    tuft(point(b,bend(b)-t,z-.084),garden.uniform(.281,.826),garden.uniform(.317,.642),
         garden.randrange(18,42),garden.choice([0,0,0,1,1,2]))
for b,t,h,spread in [(7.124,4.23,4.438,.98),(12.65,11.704,5.784,1.233),
                     (21.806,16.16,6.28,.96),(26.51,13.971,4.291,1.164),
                     (30.377,19.008,7.389,1.033),(29.27,3.761,4.26,.889),
                     (33.676,4.142,6.308,1.103),(38.194,4.152,6.458,1.114),
                     (42.619,3.417,4.596,1.221),(47.843,3.618,6.167,1.267),
                     (53.524,9.342,6.331,1.179)]:
    city_tree(*river(b,bend(b)-t),east_z(b,t)-.173,h,spread)
for i in range(420):
    b=garden.uniform(6.83,53.7)
    t=trail(b)+garden.uniform(1.651,9.91)
    if t<22 and (t<2.34+trail(b) or sin(t*.941)+sin(b*1.34)<.62):
        tuft(point(b,bend(b)-t,east_z(b,t)-.109),garden.uniform(.234,.613),garden.uniform(.262,.714),
             garden.randrange(23,44),garden.choice([0,0,0,1,2]))
for i in range(95):
    b,t=garden.uniform(5.85,55),garden.uniform(2.07,3.842)
    pos=point(b,bend(b)-t,east_z(b,t)+.119)
    r=garden.uniform(.257,.623)
    spray(pos,r,1.152,garden.choice([(1,2,3),(0,1,8),(2,3,4)]),True)


def path_angle(b):
    return atan2(bend(b+.5)-bend(b-.5)-trail(b+.5)+trail(b-.5),1)


for b in (13.327,23.633,46.453):
    p=city_parts()
    for s in (-1,1):
        x=.781*s
        p.block(x,0,.373,.075,.517,.063,'iron')
        beam(p,-.216,-.132,-.156,.389,x,.049,.067,'iron',True)
        beam(p,.216,-.132,.132,.389,x,.049,.067,'iron',True)
        beam(p,-.161,.319,-.285,.921,x,.057,.065,'iron',True)
    for j in range(4):
        p.block(0,-.179+.119*j,.432,2.068,.106,.052,'Deck end')
    for j in range(3):
        p.block(0,-.173-j*.021,.641+.108*j,2.068,.051,.093,'Deck end')
    t=trail(b)-1.925
    p.draw('Riverside bench',*river(b,bend(b)-t),east_z(b,t),angle+path_angle(b))
for b in (8.927,19.84,27.819,39.719,50.111):
    t=trail(b)-1.727
    city_lamp(*river(b,bend(b)-t),east_z(b,t)-.073,2.872,power=26)
for b,t,h,coat in [(17.266,.467,1.412,'Wool'),(17.773,-.441,1.31,'Sea coat')]:
    person(b,bend(b)-trail(b)-t,h,coat,path_angle(b)-pi/2,level=ground)

boughs.draw('Riverside timber',0,0,0)
crowns.flush('Riverside avenue')['breeze']=.356
