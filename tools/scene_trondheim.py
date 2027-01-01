"""Gamle Bybro and the Nidelva, looking upstream past Kjøpmannsgata.

The bridge, quays, boats and wharves use the same river coordinates. b follows
the shore to the right, a crosses the bridge towards town. Both portals are
open, including their carved spandrels, for the oblique views along the deck.

The view is south-west. Behind the cathedral lies the low country towards Heimdal
with Trollheimen beyond it, on the left Gløshaugen and Vassfjellet, on the right
the roofs of Midtbyen, the villas of Byåsen and Gråkallen above them.
"""
from math import hypot, radians
from random import Random
from civic import lathe
from hillside import aim_camera, color, foliage, key, moments

incline = 10.35
distance = 244.0
eye = xyz(0,-distance*cos(radians(incline)),6.44+distance*sin(radians(incline)))
aim_camera(eye,incline)
import backdrop as bd
angle = radians(-34)
cb,sb = cos(angle),sin(angle)


def river(b,a):
    return 2+b*cb-a*sb,9+b*sb+a*cb


def point(b,a,z):
    return xyz(*river(b,a),z)


def ease(t):
    t = min(1,max(0,t))
    return t*t*(3-2*t)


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
    # The ripples lie across the view, so rows are close and columns wide.
    # A row runs from under the east bank to the quay wall.
    d=-113+j*.245
    half=47.8*(1+d/distance)+5*ease(-d/113)
    left=max(-half,-9-.114*(d+113)-.37*max(0,d+69)-1.4*max(0,d+44))
    x=left+(min(half,(12.2-d)/.6745)-left)*i/102
    a=(d-9)*cb-(x-2)*sb
    f=.36+.64*min(1,max(0,-a*.087))
    drift=sin(.91*x-.23*d)+.51*cos(.78*x+1.11*d)
    z=.013*sin(1.71*d+.74*x+drift)+.008*cos(3.06*d-.89*x)
    z+=.005*sin(6.43*d+1.16*x+.97*drift)
    return xyz(x,d,z*f)


grid_mesh('Nidelva',102,665,tide,'Fjord')
stain('Pitch tar','60524a','281f20')
stain('Tide mark','393234','171619')
stain('Gate red','cc3927','8c201b')
stain('Gate cap','ec6240','ae2e1f')
stain('Oxide primer','771816','511111')
stain('Railing','433c3a','211f23')
stain('Footway','b69977','715748',(6,.41,4))
stain('Deck end','92684b','523626',(.42,7,5))
stain('Caulk','716457','524137')
surface('Portal lantern','ffcd75',.28,.14,glow=7.6)
surface('Brass acorn','d49a42',.32,.54)
surface('Rescue orange','ff531b',.48,glow=.094)
surface('Reflector','fff2d7',.43,glow=.17)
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
    lamp('Gate lantern',point(0,a-.6,5.28),79,.51,'ffc471')
    lamp('Carved timber',point(.96,a-2.29,5.64),91,2.33,'ffb961',point(.24,a,6.91))
    lamp('Gate post',point(3.62,a-1.94,3.98),48,1.64,'ffcd85',point(2.65,a,5.14))


def lifebuoy(p,a):
    # Hang the ring outside the rail. Two bent steel arms sit behind it.
    z=deck+.532
    for sign in (-1,1):
        y=a+sign*.19
        p.block(3.061,y,z+.058,.115,.044,.701,'iron')
        p.block(3.148,y,z-.282,.254,.05,.059,'iron')
    def rim(t,r):
        return 3.196,a+r*cos(t),z+r*sin(t)
    for j in range(24):
        t,u=j*pi/12,(j+1)*pi/12
        p.tube(rim(t,.349),rim(u,.349),.088,
               'Reflector' if (j+1)%6<2 else 'Rescue orange',n=7)
        p.tube(rim(t,.461),rim(u,.461),.015,'Reflector',n=4)
        if j%6==0:
            p.tube(rim(t,.392),rim(t,.461),.027,'Reflector',n=4)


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
    for a in (-32.211,-21.143,-11.38):
        lifebuoy(p,a)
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
        if a in gates:
            # Small shielded lights on the inner edge of the two gates.
            lamp('Cutwater',point(3.08,a+1.49,1.86),8.4,.68,'ffab55',point(3.63,a,.42))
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
                if (colour==0 and b>0 and i==1 and side<0) or (
                        -29.<b<25. and i and (i+kind+side)%4==0 and offset<.36):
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
        beam(p,0,top+.048,e*sign,low+.048,-.218,.052,.093,roof)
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
    turn=radians(41)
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
    # Drawn from the south with the octagon at +x. From Bakklandet the church shows its
    # northern side, the octagon comes towards the river and the west front lies behind.
    p.vs=[(-a,b,c) for a,b,c in p.vs]
    p.fs=[f[::-1] for f in p.fs]
    p.draw('Nidaros • cathedral close',x,d,z,turn,.008)
    for u,v,h,power in [(5.62,-3.72,3.56,71),(-.285,-6.57,3.46,114),(0,-4.44,6.58,142),(-5,-3.817,2.8,69)]:
        def pos(a,b,c):
            return xyz(x+a*cos(turn)-b*sin(turn),d+b*cos(turn)+a*sin(turn),z+c)
        lamp('Cathedral flood',pos(u,v,h-2.11),power,2.43,'ffcd93',pos(u,v+3.29,h))
    lamp('Needle',xyz(x+1.5,d-2.17,z+5.99),97,1.23,'80cabc',xyz(x,d,z+7.91))


cathedral()

group('13  •  The riverbanks')
ground=1.823
lens=bd.Lens()
last_row=106.
air=20.,.02,last_row,.35
plain=lens.recede(20.,ground,last_row,.428)


def across(x,d):
    return (d-9)*cb-(x-2)*sb


def terrain(x,d):
    """Midtbyen is level. Past it the ground climbs to Gløshaugen on the left and to Byåsen on the right."""
    u=x*lens.scale(d)
    bluff=1.7*ease((d-66)/13)*ease((-1.2-u)/1.6)
    slope=1.7*ease((d-60)/46)*ease((u-1)/9)
    return ground+(plain(d)+bluff+slope-ground)*ease((across(x,d)-19)/13)


def quay(i,j):
    x=-64+i
    d=9+(x-2)*sb/cb+25*j/32
    return xyz(x,d,terrain(x,d)-.05*ease((across(x,d)-18)/3))


grid_mesh('Bank',128,32,quay,'Turf')


def upland(i,j):
    x=(i-60)*1.16
    d=9+19.6/cb+(x-2)*sb/cb
    d+=(last_row+.6-d)*(j/64)**1.15
    return xyz(x,d,terrain(x,d)-.06-.08*ease((across(x,d)-25)/4))


grid_mesh('Bank',120,64,upland,bd._matter('66793f',air,.1,shade=.6,grain=1.1))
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
    b,t=i*.78-26,(96-j)*.472
    t+=(trail(b)-14*.472)*min(1,t/4.72,max(0,(20-t)/7))
    return point(b,bend(b)-t,east_z(b,t))


# Put the worn riverside path on the same mesh as the bank so that it
# follows the bend precisely even after the app simplifies the terrain.
towpath=grid_mesh('Bank',144,96,bank,'Turf')
towpath.data.materials.append(surface('Raked gravel','beab8c',.851,texture=('8b785e',(7,8,3),.026)))
for f in towpath.data.polygons:
    i,j=divmod(f.index,96)
    if 79<=j<85 or (j<82 and abs((i+.5)*.78-26)<3):
        f.material_index=1

group('14  •  Midtbyen')
# Three lanes of low townhouses behind the long wharves. There is a small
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


for a,b0,b1 in [(14.99,1.423,52),(14.44,-46,-18.56),(22.44,-24,48)]:
    b=b0
    while b<b1:
        w=village.uniform(2.702,4.71)
        l=village.uniform(3.32,4.89)
        d=river(b+w/2,a)[1]
        h=village.uniform(2.18,4.103)+(1.357 if d<20 else 0)
        townhouse(b+w/2,a+village.uniform(-.15,.15),w,l,h)
        b+=w+village.choice([.341,.47,2.87,3.8])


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
    for j in range(69 if close else 27):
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


def linden(x,d,z,h,spread=1,autumn=False,close=True):
    close=close and d<28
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

# The roofs along the quay, as slices (depth, left, right, height in the frame).
screens=[]
for b0,a0,w,h,r,*_ in wharves:
    for a in (a0,a0+7.3):
        for i in range(8):
            q,e=((k/8-.5)*w for k in (i,i+1))
            x,d=river(b0+(q+e)/2,a)
            top=min(lens.see(x,d,1.9+h+r*(1-2*abs(k)/w))[1] for k in (q,e)) if abs(q+e)<w/4 else \
                max(lens.see(x,d,1.9+h+r*(1-2*abs(k)/w))[1] for k in (q,e))
            screens.append((d,lens.see(*river(b0+q,a),0)[0],lens.see(*river(b0+e,a),0)[0],top))


def hidden(x,d,z):
    u,top=lens.see(x,d,z)
    return any(e<d and p<u<q and t<top-.009 for e,p,q,t in screens)


for a in (8.92,12.091,18.619):
    b=-48
    while b<53:
        b+=garden.uniform(1.71,4.024)
        x,d=river(b,a+garden.uniform(-.412,.462))
        if abs(x)>45 or d>43 or (-19<b<3 and a<17):
            continue
        h=garden.uniform(4.092,6.719) if d<26 else garden.uniform(2.874,4.821)
        if all(hidden(x+k*h,d,ground+(1-1.2*abs(k))*h) for k in (-.22,0,.22)):
            continue
        if 5<lens.see(x,d,ground)[0]<7.4 and d>14:
            # Keep the tower of Vår Frue in view.
            continue
        if b>0 and a<17:
            h+=garden.uniform(.67,2.01)
        if -6.86<x<8.21 and d>25.5:
            h*=.688
        linden(x,d,ground,h,garden.uniform(.814,1.18),garden.random()<.214,False)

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
for b,a in ((6.61,-2.36),(11.91,-2.12),(17.15,-3.25),(22.3,-2.38),(-21.11,-2.65),(-26.71,-2.16)):
    # Pools of reflected light in front of the timber piles.
    lamp('Wharf lantern',point(b,a-.65,1.914),15.6,.492,'ffae5d')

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

group('20  •  Byåsen, Gløshaugen and the hills')


def hovedbygning(w):
    """The main building of the technical college, 1910. A stone wing of four storeys, and in
    the middle a tall gable with round arches between two small towers."""
    p=city_parts()
    stone,trim,slate='a39c90','c4bbaa','4d545e'
    deep,eave,rng=.17*w,.165*w,Random(1910)
    def gable(x,y,a,l,h,rise):
        solid(p,[(x-.5*a,-.1*w),(x+.5*a,-.1*w),(x+.5*a,h),(x,h+rise),(x-.5*a,h)],y,l,stone)
        for s in (-1,1):
            beam(p,x,h+rise+.006*w,x+s*.53*a,h-.03*rise,y,.012*w,1.04*l,slate)
            beam(p,x,h+rise+.004*w,x+s*.51*a,h,y-.5*l-.001*s*w,.014*w,.02*w,trim)
    p.block(0,0,.5*eave-.05*w,w,deep,eave+.1*w,stone)
    solid(p,[(-.56*deep,eave),(.56*deep,eave),(0,eave+.075*w)],0,.98*w,slate,True)
    p.block(0,0,eave,1.004*w,1.03*deep,.012*w,trim)
    for s in (-1,1):
        gable(s*.44*w,-.05*deep,.13*w,1.3*deep,eave*1.06,.07*w)
    gable(0,-.12*deep,.2*w,1.42*deep,eave*1.42,.105*w)
    front=.83*deep
    for s in (-1,1):
        x,y=s*.125*w,-.6*deep
        p.block(x,y,.5*eave*1.86-.05*w,.056*w,.056*w,eave*1.86+.1*w,stone)
        p.block(x,y,eave*1.86,.066*w,.066*w,.014*w,trim)
        bd._head(p,x,y,eave*1.86,.056*w,.085*w,'pyramid',slate)
        bd._pane(p,x,y,0,.029*w,0,eave*1.4,.022*w,.05*w,'smoke')
    for x in (-.052,0,.052):
        bd._pane(p,0,0,0,front+.003*w,x*w,.6*eave,.038*w,.115*w,'amber')
        bd._pane(p,0,0,0,front+.003*w,x*w,.05*eave,.03*w,.055*w,'smoke')
    bd._pane(p,0,0,0,front+.003*w,0,1.5*eave,.034*w,.05*w,'curtain')
    for k in range(4):
        for i in range(18):
            x=(i-8.5)*.0555*w
            if abs(x)<.165*w or .37*w<abs(x):
                continue
            z=(.05+.238*k)*eave
            p.face([(x+u*w,-.5*deep-.004*w,z+v*eave) for u,v in ((-.012,0),(.012,0),(.012,.15),(-.012,.15))],
                   rng.choice(('smoke','cool','smoke','amber','curtain')))
    for s in (-1,1):
        for k in range(4):
            for u in (-.032,0,.032):
                p.face([(s*.44*w+(u+a)*w,-.704*deep,(.05+.238*k+v)*eave) for a,v in
                        ((-.01,0),(.01,0),(.01,.15),(-.01,.15))],rng.choice(('smoke','cool','amber')))
    return p


def samfundet(r):
    """The red, round house of the student society."""
    p=city_parts()
    lathe(p,0,0,[(-.6*r,r),(.98*r,r)],'9d3a2c',28)
    lathe(p,0,0,[(.98*r,1.05*r),(1.05*r,1.05*r)],'d9c7ac',28)
    lathe(p,0,0,[(1.05*r,1.03*r),(1.32*r,.3*r),(1.38*r,.3*r),(1.46*r,.02*r)],'5b4a48',28)
    for k in range(20):
        for z in (.12,.5):
            bd._pane(p,0,0,k*pi/10,1.004*r,0,z*r,.13*r,.27*r,'amber' if (k*7+z*10)%3<1.4 else 'smoke',steps=2)
    p.block(1.2*r,.5*r,.3*r,1.5*r,1.1*r,1.5*r,'9d3a2c')
    p.block(1.2*r,.5*r,1.08*r,1.56*r,1.16*r,.07*r,'5b4a48')
    return p


def spruces(name,spots):
    """Dark, slender cones for gardens and slopes. spots are (x, d, z, height)."""
    r=Random(552)
    p=city_parts()
    tones=[bd._matter(t,air,.1,shade=.5,grain=4.2) for t in ('2c4633','37523d','253c2d')]
    for x,d,z,h in spots:
        t,m=r.random()*6,r.choice(tones)
        for low,high,w in ((.06,.66,.19),(.36,1.,.13)):
            ring=[(x+w*h*cos(t+low+k*pi/3),d+w*h*sin(t+low+k*pi/3),z+h*(low+r.uniform(-.03,.03))) for k in range(6)]
            p.add(ring+[(x,d,z+h*high)],[(k,(k+1)%6,6) for k in range(6)],m)
    p.draw(name,0,0,0)


def horizon():
    r=Random(1997)
    city=bd.City('Midtbyen',997,near=20.,far=last_row,level=ground,top=.428,turn=angle+.07,shrink=.3,
                 cell=(14.2,11.4),storey=1.04,pitch=.76,street=.8,haze=air[1::2],start=-14.)
    city.ground=terrain
    # The wharves hide the trees and lamps that stand low behind them.
    city.roofs.extend((d,u-.13,v+.13,top+.005) for d,u,v,top in screens)
    x,d=5.75/lens.scale(50.),50.
    city.put(bd.church(6.7,1,wall='928d84',trim='b8b0a2',roof='4d535c',cap='39443f',head='helm',nave=.8,
                       pointed=True),x,d,.72,name='Vår Frue kirke',flood=.35,haze=.07)
    x,d=-4.7/lens.scale(85.),85.
    city.put(hovedbygning(6.9),x,d,.07,name='Hovedbygningen på Gløshaugen',flood=.4,haze=.17,clear=.9)
    x,d=-2.4/lens.scale(75.),75.
    city.put(samfundet(1.15),x,d,.2,name='Studentersamfundet',flood=.15,haze=.13,clear=.3)
    city.avenue([(7.,52.),(12.4,68.),(16.,84.),(26.,104.)],1.3)
    # Trees frame the lawn below the college, and none of them may overtop it.
    grow=city.tree
    city.tree=lambda x,d,r,z=None: grow(x,d,min(r,.55*city.size(d)) if d>64. and -9.5<x*lens.scale(d)<-.6 else r,z)
    for _ in range(130):
        d=r.uniform(64.,103.)
        u=r.uniform(-24.,-1.8)
        if -7.6<u<-1.2:
            continue
        city.tree(u/lens.scale(d),d,city.size(d)*r.uniform(.45,.85))
    # Street lamps show between the roofs on the way up to Byåsen.
    for _ in range(260):
        d=r.uniform(38.,105.)
        x=r.uniform(-1.,22.)/lens.scale(d)
        city.sparks.append((x,d,terrain(x,d)+city.size(d)*r.uniform(2.2,3.8)))
    for u,d,k in ((-7.,71.,.7),(-6.9,79.,.6),(-6.,69.5,.6),(-2.8,83.,.6),(-3.5,71.,.5),(-6.75,86.,.6),
                  (-7.1,88.,.7),(-2.7,87.,.6),(-1.3,88.,.6),(-1.4,83.,.5)):
        city.tree(u/lens.scale(d),d,city.size(d)*k)
    def kinds(x,d):
        u=x*lens.scale(d)
        if u<-1.2 and d>65.:
            return 'field' if u>-8.6 else r.choice(('villas','villas','quarter','villas','copse'))
        if d<58.:
            return r.choice(('old','old','old','quarter','quarter','park'))
        if u<3.4:
            return r.choice(('quarter','villas','villas','villas','park'))
        return r.choice(('villas','villas','villas','copse','park','estate' if d<80. else 'villas'))
    def free(x,d):
        u=x*lens.scale(d)
        if 46.<d<73. and abs(u+2.5)<1.5 or 36.<d<53. and 3.7<u<6.9:
            # Open ground in front of the round house, and around the nave of Vår Frue.
            return False
        return across(x,d)>(24. if x<-18. else 29.)
    city.fill(kinds=kinds,where=free,
              walls=('f3ede0','efe3c8','d8b168','a94c3b','93a596','ccd2d2','b98d62','dcc9a6'),
              roofs=('4d5560','5d6169','6b5b56','a35a40','8a4c3b'),roof=('gable','hip','mansard'),
              old=('gable','gabled','gable'),rise=.5,floors=(2,3,3,4),slabs=(4,4,5),
              trees=('4a6a35','688340','3a5535','87964a'),crops=('7f9550','74904b'),
              lawn='74904b',paving='a69c93',leafy=.7,lamps=5,lit=.45,glow=.8)
    city.stats()
    spots=[]
    for _ in range(1500):
        d=r.uniform(56.,105.5)
        u=r.choice((r.uniform(2.,24.),r.uniform(2.,24.),r.uniform(-24.,-7.4),r.uniform(-24.,24.)))
        x=u/lens.scale(d)
        if (u>-7.4 and u<2.4 and d<97.) or not city.plots.fits(x,d,.3,.3):
            continue
        if sin(.31*x+.17*d)+sin(.23*d-.4*x)>-.35:
            spots.append((x,d,terrain(x,d),city.size(d)*r.uniform(1.7,3.4)))
    spruces('Midtbyen • spruces',spots)
    foot=.436
    near=bd.hills('Bymarka',[(-33,1.7),(-22,1.75),(-15,1.6),(-10,1.45),(-6.4,1.3),(-3.4,1.),(-.8,.8),(1.8,.85),(4,1.2),
             (6.4,1.6),(8.6,1.95),(11.4,1.8),(15,2.05),(20,1.85),(26,2.1),(33,1.9)],d=150.,foot=foot,haze=.27,lights=(170,2.4,31.),
             seed=5,woods=('33503f','4d6a49'),canopy=.13,detail=.86)
    ridge=bd.hills('Gråkallen',[(-33,.9),(-1,.7),(2.2,1.1),(4.6,1.95),(6.1,1.75),(8.1,2.5),(10.2,2.1),(12.8,1.95),(17,2.25),(23,1.9),(33,1.5)],
                   d=176.,foot=foot,haze=.4,seed=11,woods=('3a5548','56705a'),canopy=.05,detail=.75)
    south=bd.hills('Vassfjellet',[(-33,1.7),(-24,1.9),(-18,2.1),(-13.6,1.8),(-10.6,2.),(-7.5,2.4),(-5.2,1.9),(-3,1.35),(-.4,.8),(6,.6),(33,.5)],
                   d=186.,foot=foot,haze=.46,seed=3,woods=('3f5a50','627a63'),canopy=.04,detail=.75)
    bd.mountains('Trollheimen',[(-33,1.),(-9,1.1),(-6,1.3),(-3.6,1.6),(-2.2,1.4),(-.5,1.75),(1.1,1.45),(2.8,1.62),(4.6,1.2),(8,1.),(33,.8)],
                 d=205.,foot=foot,haze=.5,sky=.14,rugged=.95,snow=1.22,rock=('7c8797','58657a'),treeline=.3,seed=21,detail=.8)
    # The last villas of Byåsen stand at the edge of the forest.
    p=city_parts()
    spots=[]
    for _ in range(900):
        u,t=r.uniform(2.6,22.),r.uniform(.32,.66)
        if sin(1.1*u+5.*t)+.5*sin(2.7*u)<.25 or any(abs(u-a)<.36 and abs(t-b)<.13 for a,b in spots):
            continue
        spots.append((u,t))
        x,d,z=near.slope(u,t)
        k=1/lens.scale(d)
        w,h=r.uniform(.11,.17)*k,r.uniform(.07,.1)*k
        p.block(x,d-.02,z+.3*h,w,.7*w,1.4*h,r.choice(('cfc6b6','bfa67e','9a5142','b5bdbb','a9a296')))
        solid(p,[(x-.66*w,z+.95*h),(x+.66*w,z+.95*h),(x,z+h+.5*w)],d-.03,.86*w,r.choice(('454c55','7d4a3c','504a49')))
        if r.random()<.6:
            p.face([(x+a*w,d-.37*w-.03,z+e*h) for a,e in ((-.3,.3),(-.04,.3),(-.04,.75),(-.3,.75))],bd._lantern())
    bd.put(p,'Bymarka • villas',0,0,0,haze=.31,paint=True)
    # The radar station on Gråkallen, and the 212 m mast of the Melhus transmitter.
    x,d,z=ridge.crest(8.1)
    k=1/lens.scale(d)
    p=city_parts()
    p.block(0,0,.05*k,.5*k,.2*k,.14*k,'d8d3c8')
    lathe(p,.02*k,0,[(.1*k,.06*k),(.2*k,.06*k)],'d8d3c8',10)
    lathe(p,.02*k,0,[(.27*k+.1*k*sin(a),max(.001,.1*k*cos(a))) for a in (-1.2,-.7,-.2,.3,.8,1.3,1.57)],'f4f1ea',12)
    bd.put(p,'Gråkallen radar',x,d,z,haze=.24,paint=True)
    x,d,z=south.crest(-7.5)
    k=1/lens.scale(d)
    p=city_parts()
    for i in range(6):
        p.vertical(0,0,.11*k*i-.04*k,.11*k*(i+1)-.04*k,.02*k,('b9493a','e9e2d6')[i%2],n=6)
    for a in (.4,2.5,4.6):
        p.tube((0,0,.5*k),(.17*k*cos(a),.17*k*sin(a),-.05*k),.0045*k,'8d9299',n=3)
    p.block(0,-.02*k,.63*k,.035*k,.035*k,.035*k,bd._spark('ff4a30',9.))
    bd.put(p,'Vassfjellet • mast',x,d,z,haze=.2,paint=True)


horizon()


# --- The near river ---------------------------------------------------------------------
# Below the bridge the Nidelva belongs to rowers, anglers and small boats. Boats and people
# are written in real metres and built at the scale of the figures on the bridge. Their own
# random stream leaves the planting and the town above as they were.
size=.79
idle=Random(1861)
for label,tone in (('Skum hvit','dfeaed'),('Skum lys','a9c3ce'),('Skum blek','6d92a3')):
    surface(label,tone,.5)
surface('Racing shell','f6f1e4',.26,.05)
surface('Hull white','f3eee0',.38,.05)
surface('Bottom paint','7c3427',.5,.05)
surface('Varnish','b5672a',.3,.05,('7d3f17',(1.4,1.8,9.),.003))
surface('Linseed','a06a38',.46,.02,('6c4322',(1.6,1.9,8.),.004))
surface('Bulwark blue','285271',.38,.05)
surface('Bulwark green','2f5c46',.4,.05)
surface('Glass fibre','e6e9e7',.32,.06)
surface('Galvanised','98a2a8',.46,.45)
surface('Dark hollow','2c2622',.8)
surface('Sod','7f8c44',.9,texture=('4b5b2b',(2.1,2.1,2.),.03))
surface('Cabin light','ffc372',.3,glow=2.6)
surface('Riding light','ffe3ad',.3,glow=6.)
coats=('f4efe2','c8402f','2f5d8c','e2a93b','3f7d6d','d98a9a','5a6b8c','e8dcc0','33415c','7fa3b8')
trousers=('293445','443b3a','4a595f','594236','6d7f92','2c2f38')
skins=('ebad87','ebad87','e3a27c','c1845a','875644')
hairs=('49342a','322a23','c9a279','8a5a35','d8c39a','a8a29a')


class Parts(city_parts):
    """A batch with strips, turned profiles and bent pipes."""
    def strip(self,rows,m,closed=False):
        n=len(rows[0])
        self.add([v for row in rows for v in row],
                 [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
                  for j in range(len(rows)-1) for i in range(n if closed else n-1)],m)

    def lathe(self,x,y,profile,m,n=8):
        self.strip([[(x+r*cos(2*pi*j/n),y+r*sin(2*pi*j/n),z) for j in range(n)] for z,r in profile],m,True)

    def pipe(self,path,r,m,n=4):
        for u,v in zip(path,path[1:]):
            self.tube(u,v,r,m,n=n)

    def ring(self,x,y,z,r,m,band,axis=0,n=10):
        """A lifebuoy that hangs on a wall across x, or across y with axis 1."""
        rim=[(x+(r*cos(2*pi*i/n) if axis else 0),y+(0 if axis else r*cos(2*pi*i/n)),z+r*sin(2*pi*i/n)) for i in range(n+1)]
        for i,(u,v) in enumerate(zip(rim,rim[1:])):
            self.tube(u,v,.24*r,band if i%(n//2)==0 else m,n=5)


class Spot(Parts):
    """Local axes inside a shared batch: u forward, v to the left, w up, at scale k. pitch lifts the bow."""
    def __init__(self,into,x=0.,y=0.,z=0.,turn=0.,k=1.,pitch=0.):
        super().__init__()
        self.into,self.at,self.c,self.s,self.k,self.pitch=into,(x,y,z),cos(turn)*k,sin(turn)*k,k,pitch
        self.scale=k*(into.scale if isinstance(into,Spot) else 1.)

    def local(self,u,v,w=0.):
        x,y,z=self.at
        return x+self.c*u-self.s*v,y+self.s*u+self.c*v,z+self.k*(w+self.pitch*u)

    def add(self,vs,fs,m):
        self.into.add([self.local(*v) for v in vs],fs,m)

    def where(self,u,v,w=0.):
        """The same point in camera-axis metres."""
        p=self.local(u,v,w)
        return self.into.where(*p) if isinstance(self.into,Spot) else p


def rounds(q,rows,m,n=5):
    """An upright round body through rings of (u, v, w, radius along u, radius along v)."""
    disc=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    bd.rings(q,[[(u+a*c,v+b*s,w) for c,s in disc] for u,v,w,a,b in rows],m)


def spindle(q,rows,m,n=6):
    """A round body that lies along u, through rings of (u, v, w, half width, half height)."""
    disc=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    bd.rings(q,[[(u,v+a*c,w+b*s) for c,s in disc] for u,v,w,a,b in rows],m)


def folk(q,u,v,w,turn,pose='stand',tall=None,coat=None,legs=None,hat=None,hands=None,r=idle):
    """Somebody who stands at height w, sits on a seat of that height or on the ground, and looks along turn."""
    f=Spot(q,u,v,w,turn,(tall or r.uniform(1.62,1.84))*size/q.scale)
    coat,legs,skin=coat or r.choice(coats),legs or r.choice(trousers),r.choice(skins)
    z=0. if pose=='stand' else -.42
    if pose=='stand':
        step=r.uniform(-.09,.09)
        for s in (-1,1):
            f.tube((s*step,s*.055,0),(0,s*.05,.48),.036,legs,.055,5)
    else:
        for s in (-1,1):
            f.tube((0,s*.055,.04),(.25,s*.07,.05),.052,legs,.043,5)
            f.tube((.25,s*.07,.06),(.47,s*.09,.03) if pose=='ground' else (.28,s*.065,-.19),.041,legs,.03,5)
    rounds(f,[(0,0,z+.44,.074,.097),(0,0,z+.58,.066,.086),(.006,0,z+.76,.07,.121),(0,0,z+.835,.034,.05)],coat)
    for i,s in enumerate((-1,1)):
        x,y,h=hands[i] if hands else (r.uniform(.02,.16),s*.145,.51)
        f.tube((0,s*.12,z+.79),(x,y,z+h),.032,coat,.024,4)
    rounds(f,[(.012,0,z+.82,.03,.032),(.02,0,z+.89,.055,.05),(.016,0,z+.96,.043,.04)],skin)
    rounds(f,[(-.013,0,z+.88,.057,.058),(-.004,0,z+.955,.06,.058),(0,0,z+1.005,.028,.028)],hat or r.choice(hairs))
    return f


def angler(q,u,v,w,turn,coat,pose='stand',tall=1.76):
    f=folk(q,u,v,w,turn,pose,tall,coat,hat='6b6a4a',hands=((.24,-.05,.57),(.32,.05,.62)))
    z=0. if pose=='stand' else -.42
    f.pipe([(.14,0,z+.53),(.8,0,z+.83),(1.45,0,z+1.07),(2.,0,z+1.18)],.011,'Load hook',3)


def hull(q,plan,lines,sole,deck,rake=lambda u,w:0.):
    """A hull with its bow at +u. plan lists (u, half beam), lines run from the keel upwards as (share of the beam, height, strake above)."""
    sides=[[[(u+rake(u,z(u)),s*k*b,z(u)) for u,b in plan] for s in (-1,1)] for k,z,_ in lines]
    for low,top,(_,_,m) in zip(sides,sides[1:],lines):
        q.strip([low[0],top[0]],m)
        q.strip([top[1],low[1]],m)
        for i in (0,-1):
            q.face([low[0][i],top[0][i],top[1][i],low[1][i]],m)
    k=lines[-1][0]
    q.strip([[(u+rake(u,sole(u)),s*k*b,sole(u)) for u,b in plan] for s in (-1,1)],deck)


def pointed(L,B,full=2.5,fine=.78):
    """Half beams of a boat that is sharp at both ends."""
    return [(t*L,B/2*max(.03,1-abs(2*t)**full)**fine) for t in (-.5,-.47,-.41,-.3,-.1,.1,.3,.41,.47,.5)]


def blunt(L,B,stern=.82):
    """Half beams of a boat with a transom."""
    return [(t*L,B/2*(max(.03,1-(2*t)**2.4)**.7 if t>0 else 1-(1-stern)*(2*t)**2)) for t in (-.5,-.3,-.1,.08,.24,.36,.44,.48,.5)]


def line(q,a,b,sag=.3,r=.028):
    """A mooring line that sags between two points."""
    a,b=Vector(a),Vector(b)
    q.pipe([a.lerp(b,i/5)-Vector((0,0,sag*sin(pi*i/5))) for i in range(6)],r,'Painter',3)


def wake(name,x,d,turn,L,B,n=50,k=size,wide=1.,bow=1.):
    """White water at the bow, two waves that open out and a churned trail, in slivers just above the ripples."""
    b,r=Parts(),Random(round(100*L+n))
    q=Spot(b,x,d,0.,turn,k)
    def sliver(u,v,t,l,w,a):
        c,s,z=cos(a),sin(a),(.05+.0006*(17*len(b.fs)%53))/k
        q.face([(u-l*c,v-l*s,z),(u+w*s,v-w*c,z),(u+l*c,v+l*s,z),(u-w*s,v+w*c,z)],
               ('Skum hvit','Skum lys','Skum blek')[min(2,int(3*t))])
    for s in (-1,1):
        for i in range(n):
            t=(i+.8*r.random())/n
            e=(1-.45*t)*r.uniform(.7,1.3)*wide
            sliver((.47-1.9*t)*L,s*B*(.24+1.6*t**.85)*bow+r.uniform(-.14,.14)*t*B,1.1*t,1.05*e,(.09+.05*t)*e,pi-s*atan2(1.6*B*bow,1.9*L))
    for i in range(round(1.8*n)):
        t=r.random()**1.5
        e=(1-.35*t)*r.uniform(.6,1.25)*wide
        sliver(-.49*L-1.25*L*t,B*r.uniform(-.36,.36)*(1+.6*t),t*r.uniform(.6,1.25),.95*e,.13*e,r.uniform(-.1,.1))
    b.draw(name,0,0,0)


# --- Boats ---

def eight(q,blade='a92b2e',r=idle):
    """A racing eight between two strokes: arms out, knees up, the blades feathered over the water."""
    L,B=17.2,.62
    plan=[(t*L,B/2*max(.04,1-abs(2*t)**2.2)**.8) for t in (-.5,-.46,-.38,-.3,-.1,.1,.3,.38,.46,.5)]
    rim=lambda u:.21+.02*abs(2*u/L)**3
    end=lambda z:lambda u:z+(.19-z)*abs(2*u/L)**7          # both ends run out thin above the water
    hull(q,plan,[(.6,end(-.12),'Racing shell'),(.97,end(.06),'Racing shell'),(1.,end(.145),blade),(1.,rim,'Racing shell'),
                 (.84,rim,'Load hook'),(.8,lambda u:.13,'')],lambda u:.13,'Load hook')
    for part in (plan[:4],plan[6:]):
        q.strip([[(u,s*.9*b,rim(u)+.012) for u,b in part] for s in (-1,1)],'Racing shell')
    spindle(q,[(.49*L,0,.21,.03,.03),(.5*L+.05,0,.21,.05,.05),(.5*L+.11,0,.21,.02,.02)],'e9e2d2',5)
    for i in range(8):
        f=Spot(q,4.55-1.26*i,0,.15,pi)                  # the crew looks astern
        e,skin=(-1)**i,r.choice(skins)
        rounds(f,[(0,0,0,.12,.17),(.12,0,.27,.11,.15),(.27,0,.55,.12,.21),(.33,0,.67,.06,.09)],'f4efe2')
        rounds(f,[(.36,0,.66,.05,.055),(.4,0,.79,.095,.085),(.4,0,.91,.075,.07)],skin)
        rounds(f,[(.355,0,.78,.1,.1),(.37,0,.9,.105,.1),(.38,0,.985,.05,.05)],r.choice(hairs))
        hand,lock=Vector((.92,-e*.06,.3)),Vector((.42,e*.86,.2))
        for t in (-1,1):
            f.tube((.06,t*.09,.08),(.5,t*.11,.36),.085,'293445',.07,4)
            f.tube((.5,t*.11,.36),(.9,t*.09,.02),.065,skin,.045,4)
            f.tube((.28,t*.2,.54),tuple(hand+Vector((0,t*.12,0))),.05,skin,.036,4)
            f.tube((.42+.36*t,e*.27,.06),tuple(lock),.018,'Galvanised',n=3)
        reach=lambda t:hand.lerp(lock,t)
        f.tube(tuple(reach(0)),tuple(reach(2.62)),.034,'e9e2d2',n=4)
        side=Vector((.92,e*.5,0)).normalized()*.13
        for a,b,m in ((2.45,2.8,blade),(2.8,3.05,'f4efe2')):
            p=[tuple(reach(t)+side*s) for t,s in ((a,-.8 if a<2.5 else -1),(b,-1),(b,1),(a,.8 if a<2.5 else 1))]
            f.face(p if e>0 else p[::-1],m)
    f=Spot(q,-6.1,0,.05,0.)                            # the cox looks ahead
    rounds(f,[(0,0,.02,.13,.17),(-.04,0,.3,.11,.15),(-.03,0,.55,.11,.2),(0,0,.66,.05,.08)],'33415c')
    rounds(f,[(.02,0,.65,.05,.055),(.04,0,.78,.095,.085),(.03,0,.89,.075,.07)],'ebad87')
    rounds(f,[(0,0,.78,.1,.1),(.01,0,.89,.11,.1),(.02,0,.97,.05,.05)],blade)
    for t in (-1,1):
        f.tube((.05,t*.1,.06),(.62,t*.12,.2),.08,'293445',.05,4)
        f.tube((-.02,t*.19,.52),(.3,t*.24,.26),.05,'33415c',.036,4)


def coach_boat(q,r=idle):
    """The coach's low launch, an outboard at the stern."""
    L,B=5.,1.9
    top=lambda u:.52+.2*max(0.,2*u/L)**2
    hull(q,blunt(L,B,.88),[(.7,lambda u:-.15,'Glass fibre'),(.92,lambda u:.08,'Glass fibre'),(.98,lambda u:.36,'Bulwark blue'),(1.,top,'Glass fibre'),
                           (1.04,lambda u:top(u)+.06,'Glass fibre'),(.88,lambda u:top(u)+.06,'Glass fibre'),(.84,lambda u:.2,'')],lambda u:.2,'9aa3a6')
    q.block(-.35,.32,.62,.4,.5,.84,'Glass fibre')
    q.block(-.2,.32,1.16,.06,.54,.3,'cool')
    q.block(-1.25,.3,.42,.46,.7,.44,'33415c')
    q.block(1.35,0,.5,.5,1.1,.08,'33415c')
    q.block(-L/2-.16,0,.62,.36,.34,.5,'2c2f38')
    q.block(-L/2-.2,0,.1,.12,.12,.8,'2c2f38')
    q.block(1.,-.42,.4,.6,.4,.24,'Cork float')
    folk(q,-1.2,.3,.66,.05,'sit',coat='2f5d8c',hands=((.36,-.08,.62),(.36,.1,.62)))
    f=folk(q,.35,-.2,.2,.25,coat='c8402f',hat='f4efe2',hands=((.17,-.03,.86),(.02,.16,.5)))
    spindle(f,[(.12,-.02,.88,.018,.018),(.27,-.03,.885,.06,.06)],'f4efe2',6)


def snekke(q,r=idle):
    """An old double-ended motor boat with her wheelhouse forward and a bench round the stern."""
    L,B=9.4,3.1
    plan=[(t*L,B/2*max(.03,1-abs(2*t)**2.6)**.76) for t in (-.5,-.485,-.45,-.39,-.28,-.1,.1,.28,.39,.45,.485,.5)]
    top=lambda u:.86+.56*abs(2*u/L)**2.3+.14*max(0.,2*u/L)**2
    rake=lambda u,w:.22*w*(2*u/L)**5
    # Lapped strakes, each with a shadow line under its edge.
    lines=[(.55,lambda u:-.4,'Bottom paint'),(.83,lambda u:.02,'Bottom paint'),(.86,lambda u:.13,'Hull white')]
    for f in (.3,.52,.74):
        lines+=[(.86+.125*f,lambda u,f=f:.13+(top(u)-.29)*f,'a89d88'),(.862+.125*f,lambda u,f=f:.155+(top(u)-.29)*f,'Hull white')]
    lines+=[(.985,lambda u:top(u)-.16,'Varnish'),(1.,lambda u:top(u)-.02,'Varnish'),(1.03,lambda u:top(u)+.05,'Varnish'),(.93,lambda u:top(u)+.05,'Varnish'),(.9,lambda u:.42,'')]
    hull(q,plan,lines,lambda u:.42,'Footway',rake)
    for e in (-1,1):                                   # stem and stern posts
        q.pipe([(e*.462*L,0,-.35),(e*.5*L,0,.5),(e*(.5*L+.33),0,1.66 if e>0 else 1.5)],.07,'Varnish',5)
    # Planked foredeck with a hatch, a bitt and a coil of rope.
    fore=[(u,b) for u,b in plan if u>.25*L]
    q.strip([[(u+rake(u,top(u)),s*.9*b,top(u)-.05) for u,b in fore] for s in (-1,1)],'Footway')
    q.block(.33*L,0,top(.33*L)+.05,.62,.62,.2,'Varnish')
    q.block(.33*L,0,top(.33*L)+.17,.5,.5,.04,'Cabin light')
    q.vertical(.43*L,0,1.2,1.72,.06,'Varnish',n=5)
    q.tube((.43*L,-.16,1.6),(.43*L,.16,1.6),.035,'Varnish',n=4)
    q.ring(.385*L,.42,top(.385*L),.2,'Painter','Painter',1,8)
    # The wheelhouse: varnished boards below, a band of windows, a white cambered roof.
    u,l,b,z=.105*L,2.5,1.72,.42
    q.block(u,0,z+.5,l,b,1.,'Varnish')
    q.block(u,0,z+1.36,l-.06,b-.06,.72,'Cabin light')
    q.block(u,0,z+1.77,l+.02,b+.02,.12,'Varnish')
    for s in (-1,1):
        for i in range(5):
            q.block(u+l*(i/4-.5)*.985,s*(b/2-.012),z+1.36,.09,.06,.74,'Varnish')
        for i in (-1,0,1):
            q.block(u+s*(l/2-.012),i*(b/2-.05),z+1.36,.06,.08,.74,'Varnish')
        q.block(u,s*(b/2+.02),z+1.,l+.06,.05,.06,'Hull white')
        q.block(u,s*(b/2+.015),z+.52,l-.5,.03,.3,'Hull white')
    q.block(u-.05,0,z+1.87,l+.5,b+.36,.1,'Hull white')
    q.block(u-.05,0,z+1.94,l+.3,.62*b,.06,'Hull white')
    q.block(u-l/2-.03,.36,z+.86,.05,.6,1.72,'Dark hollow')
    q.vertical(u+.2,0,z+1.95,z+3.4,.045,'Varnish',.03,6)
    q.vertical(u+.2,0,z+3.4,z+3.6,.075,'Riding light',n=6)
    q.tube((u+.2,-.34,z+3.1),(u+.2,.34,z+3.1),.022,'Varnish',n=4)
    for s in (-1,1):
        q.tube((u+.2,s*.03,z+3.3),(u+.2-.5,s*.8,z+1.95),.012,'Rubber',n=3)
    q.ring(u-.1,-b/2-.07,z+.62,.26,'Hull white','e14821',1)
    # The open stern: engine casing with a copper stack, the bench and the tiller.
    q.block(-.115*L,0,.68,1.3,.72,.52,'Varnish')
    q.block(-.115*L,0,.96,1.36,.78,.05,'Pine heart')
    q.vertical(-.07*L,-.24,.9,2.05,.05,'copper',n=6)
    q.vertical(-.07*L,-.24,2.02,2.12,.075,'copper',.06,6)
    aft=[(u_,b_) for u_,b_ in plan if -.48*L<u_<-.09*L]
    for s in (-1,1):
        rows=[[(u_,s*b_*.88,.8) for u_,b_ in aft],[(u_,s*max(0.,b_*.88-.46),.8) for u_,b_ in aft]]
        q.strip(rows if s<0 else rows[::-1],'Varnish')
        q.strip([rows[1],[(x,y,.42) for x,y,_ in rows[1]]][::s],'Varnish')
    q.tube((-.5*L-.08,0,1.36),(-.33*L,.14,1.18),.035,'Varnish',.028,5)
    for x,s,m in ((-.21,-1,'Hull white'),(-.02,-1,'Bulwark blue'),(.18,-1,'Hull white')):
        y=s*(B/2*max(.03,1-abs(2*x)**2.6)**.76+.1)
        spindle(Spot(q,x*L,y,.62,0.),[(-.11,0,0,.03,.03),(-.07,0,0,.11,.2),(.07,0,0,.11,.2),(.11,0,0,.03,.03)],m,6)
        q.tube((x*L,y,.8),(x*L,y+.1,top(x*L)+.05),.014,'Painter',n=3)
    folk(q,-.36*L,.1,.42,.05,coat='33415c',hat='27384e',hands=((.2,-.1,.5),(.24,.02,.45)))
    folk(q,-.27*L,-1.,.84,pi/2-.2,'sit',coat='e2a93b')
    folk(q,-.18*L,-1.1,.84,pi/2+.2,'sit',coat='f4efe2',tall=1.2)
    folk(q,-.24*L,1.03,.84,-pi/2+.1,'sit',coat='c8402f')
    q.tube((-.5*L-.2,0,1.4),(-.5*L-.62,0,3.1),.032,'Varnish',.022,5)
    return q.where(-.5*L-.61,0,3.06)


def faering(q,strake='Falun',fitted='oars',wood='Linseed',r=idle):
    """A four-oared boat of the Trondheimsfjord, clinker built of thin pine and sharp at both ends."""
    L,B=5.3,1.56
    plan=pointed(L,B,2.1,.92)
    rim=lambda u:.48+.5*abs(2*u/L)**2.5
    rake=lambda u,w:.34*w*(2*u/L)**3
    part=lambda f:lambda u:.07+(rim(u)-.07)*f
    edge='Load hook' if wood=='Linseed' else 'a89d88'
    hull(q,plan,[(.42,lambda u:-.14,wood if wood=='Linseed' else 'Bottom paint'),(.7,lambda u:.07,wood),(.84,part(.36),edge),(.845,part(.41),wood),(.95,part(.7),edge),(.955,part(.75),strake),
                 (1.,rim,'Varnish'),(1.03,lambda u:rim(u)+.035,'Varnish'),(.94,lambda u:rim(u)+.035,'Linseed'),(.66,lambda u:.09+.3*abs(2*u/L)**4,'')],lambda u:.09+.3*abs(2*u/L)**4,'Pine heart',rake)
    for e in (-1,1):
        q.pipe([(e*.44*L,0,-.12),(e*.51*L,0,.42),(e*(.5*L+.4),0,1.24)],.045,'Varnish',5)
    for u in (-1.35,.05,1.4):
        q.block(u,0,.37,.24,1.36-.24*abs(u),.045,'Pine heart')
    for u in (-.75,.7):
        q.tube((u,-.6,.42),(u,.6,.42),.022,'Linseed',n=3)
    if fitted=='oars':
        for s in (-1,1):
            q.tube((-1.5,s*.24,.46),(1.1,s*.34,.48),.03,'Pine heart',n=4)
            q.block(1.42,s*.35,.485,.72,.13,.03,strake)
    if fitted=='rowed':
        f=folk(q,.05,0,.4,pi,'sit',coat='f4efe2',hands=((.42,-.13,.62),(.42,.13,.62)))
        folk(q,-1.4,0,.4,0.,'sit',coat='c8402f',hat='e8d9b0')
        folk(q,1.45,0,.4,pi,'sit',tall=1.15,coat='e2a93b')
        q.vertical(-2.3,0,.5,1.02,.018,'Rubber',n=4)
        q.vertical(-2.3,0,1.02,1.2,.055,'Riding light',.04,6)
        for s in (-1,1):
            q.tube((-.62,s*.12,.82),(-.35,s*2.6,.2),.03,'Pine heart',.026,5)
            q.face([(-.42,s*2.35,.24),(-.27,s*2.36,.24),(-.25,s*3.,.1),(-.4,s*3.,.1)][::s],strake)
    return rim


def fjord_boat(q,r=idle):
    """An open sailing boat from Åfjord: tarred strakes, tall stems, a square sail furled on its yard."""
    L,B=8.6,2.
    plan=pointed(L,B,2.2,.9)
    rim=lambda u:.62+.78*abs(2*u/L)**2.6
    rake=lambda u,w:.3*w*(2*u/L)**3
    part=lambda f:lambda u:.08+(rim(u)-.08)*f
    lines=[(.42,lambda u:-.2,'Linseed'),(.7,lambda u:.08,'Linseed')]
    for k,f in ((.8,.28),(.88,.52),(.95,.74)):
        lines+=[(k,part(f),'Load hook'),(k+.004,part(f+.03),'Linseed' if f<.7 else 'Bulwark green')]
    lines+=[(1.,rim,'Varnish'),(1.03,lambda u:rim(u)+.045,'Varnish'),(.94,lambda u:rim(u)+.045,'Linseed'),(.66,lambda u:.12+.4*abs(2*u/L)**4,'')]
    hull(q,plan,lines,lambda u:.12+.4*abs(2*u/L)**4,'Pine heart',rake)
    for e in (-1,1):
        q.pipe([(e*.44*L,0,-.18),(e*.51*L,0,.6),(e*(.5*L+.58),0,1.95)],.06,'Varnish',5)
    for u in (-2.6,-1.2,.35,1.8,3.):
        q.block(u,0,.5,.26,1.72-.16*abs(u)**1.3,.05,'Pine heart')
    m,h=.45,6.2
    q.vertical(m,0,.1,h,.075,'Pine heart',.045,7)
    q.vertical(m,0,h,h+.1,.05,'Brass acorn',.02,6)
    yard=[(m+s*1.95,.13+.3*s,5.+.34*s) for s in (-1,1)]        # swung along the boat
    q.tube(*yard,.05,'Pine heart',n=6)
    for i in range(6):                                 # the sail, gathered in with ties
        a,b=(Vector(yard[0]).lerp(Vector(yard[1]),.04+.92*t) for t in (i/6,(i+1)/6))
        drop=lambda t:Vector((0,0,-.16-.1*sin(pi*t)))
        q.tube(tuple(a+drop(i/6)),tuple(b+drop((i+1)/6)),.13+.035*(i%2),'dcc9a2',.165-.035*(i%2),6)
        q.vertical(a.x,a.y,a.z-.32,a.z+.05,.03,'Painter',n=3)
    for s in (-1,1):
        for u in (-.5,-1.):
            q.tube((m+u,s*.93,rim(0.)),(m,0,h-.4),.014,'Pitch tar',n=3)
    q.tube((.5*L+.4,0,1.7),(m,0,h-.3),.014,'Pitch tar',n=3)
    for s in (-1,1):
        q.tube((-2.7,s*.3,.6),(1.3,s*.42,.62),.032,'Pine heart',n=4)
        q.block(1.75,s*.43,.62,.9,.14,.03,'Pine heart')
    q.block(-3.05,.05,.6,.55,.6,.34,'Varnish')


def kayak(q,paint,coat,side=1,r=idle):
    """A sea kayak with its paddler, one blade in the water."""
    spindle(q,[(u*2.6,0,.1+.18*u*u,.31*max(.05,1-u*u)**.7,.18*max(.15,1-u*u)**.5) for u in (-1.,-.8,-.5,-.15,.2,.55,.82,1.)],paint,7)
    rounds(q,[(-.1,0,.23,.34,.25),(-.1,0,.32,.32,.23)],'Rubber',8)
    f=Spot(q,-.15,0,-.44,0.,1.76)
    skin=r.choice(skins)
    rounds(f,[(0,0,.42,.074,.1),(.01,0,.6,.066,.09),(.02,0,.77,.07,.122),(.015,0,.835,.034,.05)],coat)
    rounds(f,[(.03,0,.82,.03,.032),(.035,0,.89,.055,.05),(.03,0,.96,.043,.04)],skin)
    rounds(f,[(0,0,.88,.06,.06),(.01,0,.955,.063,.06),(.015,0,1.01,.03,.03)],r.choice(('f4efe2','2f5d8c','49342a')))
    a,b=(.45,-1.05*side,1.05),(.5,1.05*side,.12)
    q.tube(a,b,.024,'Rubber',n=4)
    for p,g in ((a,.12),(b,-.12)):
        q.face([(p[0]-.1,p[1],p[2]),(p[0]+.1,p[1],p[2]),(p[0]+.08,p[1]*1.32,p[2]+g*1.1),(p[0]-.08,p[1]*1.32,p[2]+g*1.1)],'Saffron coat')
    for t in (-1,1):
        f.tube((.02,t*.12,.79),(.3,t*.3,.62-.1*t*side),.03,coat,.022,4)


def small_boat(q,kind,shell,strake,cover='Canvas',r=idle):
    """What lies at a pontoon in the river: a wooden motor boat, an open boat with a console or a little cabin boat."""
    if kind=='pine':
        L,B=5.6,1.95
        plan=pointed(L,B,2.5,.8)
        top=lambda u:.6+.34*abs(2*u/L)**2.3
    else:
        L,B=5.8 if kind=='cabin' else 5.,2.1
        plan=blunt(L,B)
        top=lambda u:.66+.26*max(0.,2*u/L)**2
    gunwale='Varnish' if kind=='pine' else shell
    hull(q,plan,[(.6,lambda u:-.24,'Bottom paint'),(.88,lambda u:.06,shell),(.95,lambda u:.55*top(u),strake),(.965,lambda u:.55*top(u)+.1,shell),(1.,top,gunwale),
                 (1.04,lambda u:top(u)+.06,gunwale),(.92,lambda u:top(u)+.06,gunwale),(.86,lambda u:.3,'')],lambda u:.3,'Footway' if kind=='pine' else 'b9bdb8')
    if kind=='pine':
        for e in (-1,1):
            q.pipe([(e*.47*L,0,-.2),(e*.51*L,0,.5),(e*(.5*L+.12),0,1.12)],.045,'Varnish',5)
        q.block(.33*L,0,.76,.2*L,1.,.06,'Varnish')
        q.block(-.02*L,0,.58,.95,.5,.5,'Varnish')
        for u in (-.3*L,.2*L):
            q.block(u,0,.52,.28,1.4,.05,'Pine heart')
        if cover:                                      # a boom tent over the middle
            a=[(-.33*L,.05),(-.31*L,.52),(.12*L,.6),(.2*L,.08)]
            for s in (-1,1):
                rows=[[(u,s*B/2*.98*max(.2,1-abs(2*u/L)**2.5)**.8,top(u)+.07) for u,_ in a],[(u,0,top(u)+.07+h) for u,h in a]]
                q.strip(rows if s<0 else rows[::-1],cover)
    else:
        fore=[(u,b) for u,b in plan if u>.05*L]
        q.strip([[(u,s*.92*b,top(u)+.05) for u,b in fore] for s in (-1,1)],shell)
        if kind=='cabin':
            base,roof=[(-.12*L,-.7),(.24*L,-.62),(.24*L,.62),(-.12*L,.7)],[(-.1*L,-.6),(.13*L,-.54),(.13*L,.54),(-.1*L,.6)]
            bd.rings(q,[[(u,v,.5) for u,v in base],[(u,v,.86) for u,v in base]],shell)
            bd.rings(q,[[(u,v,.86) for u,v in base],[(u,v,1.42) for u,v in roof]],cover or 'cool')
            bd.rings(q,[[(1.12*u,1.12*v,1.42) for u,v in roof],[(1.08*u,1.08*v,1.5) for u,v in roof]],shell)
            q.vertical(-.02*L,0,1.5,2.2,.02,shell,n=4)
        else:
            q.block(-.06*L,0,.66,.42,.7,.72,shell)
            q.face([(.02*L,-.5,.98),(.02*L,.5,.98),(-.04*L,.46,1.42),(-.04*L,-.46,1.42)],'Blue glass')
            q.block(-.24*L,0,.5,.4,1.1,.4,cover or '33415c')
        q.block(-.5*L-.15,0,.74,.34,.32,.5,'2c2f38')
        q.block(-.5*L-.18,0,.2,.12,.12,.7,'2c2f38')
    return L


def sjark(q,r=idle):
    """A small coastal fishing boat, her wheelhouse forward and a clear deck for the nets."""
    L,B=9.6,3.2
    plan=[(t*L,B/2*(max(.03,1-(2*t)**2.5)**.72 if t>0 else 1-.42*abs(2*t)**2.4)) for t in (-.5,-.46,-.36,-.2,0.,.16,.3,.4,.46,.5)]
    top=lambda u:1.05+.85*max(0.,2*u/L)**2.1+.14*max(0.,-2*u/L)**2
    rake=lambda u,w:.3*w*max(0.,2*u/L)**5
    hull(q,plan,[(.6,lambda u:-.45,'Bottom paint'),(.88,lambda u:.02,'Bottom paint'),(.92,lambda u:.14,'Hull white'),(.985,lambda u:.62*top(u),'Bulwark blue'),(.99,lambda u:.62*top(u)+.12,'Hull white'),
                 (1.,top,'Varnish'),(1.03,lambda u:top(u)+.08,'Varnish'),(.93,lambda u:top(u)+.08,'Hull white'),(.9,lambda u:.6,'')],lambda u:.6,'b56a45',rake)
    fore=[(u,b) for u,b in plan if u>.27*L]
    q.strip([[(u+rake(u,top(u)),s*.9*b,top(u)-.12) for u,b in fore] for s in (-1,1)],'b56a45')
    u,l,b,z=.12*L,2.3,1.9,.6
    q.block(u,0,z+.62,l,b,1.24,'Hull white')
    q.block(u,0,z+1.56,l-.05,b-.05,.66,'Cabin light')
    q.block(u,0,z+1.93,l+.02,b+.02,.1,'Hull white')
    for s in (-1,1):
        for i in range(4):
            q.block(u+l*(i/3-.5)*.98,s*(b/2-.01),z+1.56,.12,.06,.68,'Hull white')
        for i in (-1,0,1):
            q.block(u+s*(l/2-.01),i*(b/2-.06),z+1.56,.06,.1,.68,'Hull white')
    q.block(u,0,z+2.03,l+.36,b+.28,.1,'Bulwark blue')
    q.block(u-l/2-.02,.4,z+.92,.05,.62,1.8,'Dark hollow')
    q.vertical(u-.3,0,z+2.05,z+4.6,.06,'Hull white',.035,6)
    q.tube((u-.3,-.6,z+3.6),(u-.3,.6,z+3.6),.03,'Hull white',n=4)
    q.vertical(u-.3,0,z+4.6,z+4.8,.08,'Riding light',n=6)
    q.block(u+.3,.4,z+2.2,.7,.42,.24,'Cork float')
    # Net hauler, crates, floats and a rust-red steadying sail on the mizzen.
    q.vertical(-.02*L,-1.2,.6,1.5,.09,'Galvanised',n=6)
    q.tube((-.02*L-.1,-1.45,1.5),(-.02*L-.1,-1.1,1.5),.24,'Galvanised',n=8)
    m=-.36*L
    q.vertical(m,0,.6,4.2,.055,'Pine heart',.035,6)
    q.tube((m,0,1.7),(m-1.7,0,1.85),.04,'Pine heart',n=5)
    q.tube((m-.08,0,1.82),(m-1.6,0,1.96),.12,'8c4427',.07,6)
    q.tube((m-1.7,0,1.85),(m,0,4.1),.012,'Rubber',n=3)
    for i,(x,y) in enumerate(((-.16*L,.6),(-.16*L,.05),(-.24*L,.35))):
        q.block(x,y,.76,.8,.5,.3,('2f5d8c','d8d3c4','Cork float')[i])
    q.block(-.16*L,.32,1.06,.8,.5,.28,'2f5d8c')
    for x,y,s in ((-.28*L,-.7,.24),(-.32*L,-.35,.2),(-.27*L,-.3,.22),(-.3*L,.95,.22)):
        rounds(q,[(x,y,.62,.5*s,.5*s),(x,y,.62+s,s,s),(x,y,.62+2*s,.4*s,.4*s)],'Cork float',7)
    folk(q,-.22*L,-1.05,.6,-pi/2+.3,coat='e2a93b',legs='e2a93b')
    return L


# --- Birds ---

def gull(b,x,d,z,turn,k=.72):
    """A gull on stretched wings."""
    q=Spot(b,x,d,z,turn,k)
    spindle(q,[(-.3,0,.02,.02,.02),(-.1,0,0,.08,.07),(.14,0,.02,.07,.07),(.26,0,.04,.04,.04)],'Hull white',6)
    q.tube((.26,0,.04),(.36,0,.02),.02,'e2a93b',.006,4)
    for s in (-1,1):
        for (u0,v0,w0),(u1,v1,w1),b0,b1,m in (((.1,.05,.04),(.14,.36,.16),.2,.18,'Hull white'),((.14,.36,.16),(-.1,.78,.1),.18,.04,'b9bfc6')):
            q.face([(u0,s*v0,w0),(u0-b0,s*v0,w0),(u1-b1,s*v1,w1),(u1,s*v1,w1)][::s],m)


def perched(q,u,v,w,turn,k=1.):
    """A gull on a post."""
    f=Spot(q,u,v,w,turn,k)
    spindle(f,[(-.34,0,.2,.02,.02),(-.12,0,.22,.1,.09),(.1,0,.25,.09,.1),(.2,0,.3,.04,.04)],'Hull white',6)
    spindle(f,[(-.4,0,.24,.02,.02),(-.1,0,.3,.105,.05),(.06,0,.32,.06,.03)],'9aa5ae',6)
    f.tube((.14,0,.28),(.2,0,.44),.055,'Hull white',.05,5)
    f.tube((.22,0,.44),(.34,0,.42),.022,'e2a93b',.01,4)


def duck(q,u,v,turn,drake=True,k=1.):
    """A mallard on the water."""
    f=Spot(q,u,v,0.,turn,k)
    body,head='b5a996' if drake else '6d5a45','2c6149' if drake else '5a4936'
    spindle(f,[(-.32,0,.15,.02,.02),(-.2,0,.1,.1,.07),(.02,0,.08,.125,.095),(.2,0,.1,.05,.06)],body,6)
    if drake:
        spindle(f,[(.06,0,.09,.11,.08),(.19,0,.11,.06,.07)],'5f3a2c',6)
    f.tube((.16,0,.12),(.2,0,.27),.045,head,.058,5)
    f.tube((.2,0,.265),(.35,0,.235),.035,'e2a93b',.02,4)


def brood(q,u,v,turn,n=6,r=idle):
    """A duck and her ducklings in a loose line."""
    duck(q,u,v,turn,False)
    c,s=cos(turn),sin(turn)
    for i in range(n):
        a,o=-.55-.34*i,r.uniform(-.13,.13)
        f=Spot(q,u+a*c-o*s,v+a*s+o*c,0.,turn+r.uniform(-.4,.4),.52)
        spindle(f,[(-.26,0,.12,.03,.03),(-.1,0,.1,.12,.1),(.12,0,.11,.08,.08)],'a88a4c',5)
        f.tube((.1,0,.12),(.15,0,.28),.06,'c9ab62',.065,5)
        f.tube((.16,0,.27),(.28,0,.25),.03,'4a4038',.015,3)


# --- Boathouses on posts ---

pier_z=.95


def boathouse(b,a,w,h,r,l,paint,roof,open_=False):
    """A boathouse on posts with its gable to the river, painted like the old wharves across the water."""
    p=Parts()
    wall=paints[paint][0]
    nail,door=wall+' • cover',wall+' • door'
    trim='White pine' if paint!=3 else 'Kromgrønn'
    half,ow,oh=w/2,.52*w,1.62
    slope=r/half
    for y in (.14,l*.5,l-.16):
        for k in range(4):
            x=(w-.34)*(k/3-.5)
            p.tube((x+.05*(k-1.5),y-.06,-pier_z-.4),(x,y,-.1),.095,'Pitch tar',.08,6)
            p.tube((x+.05*(k-1.5),y-.06,-pier_z-.41),(x+.025*(k-1.5),y-.03,-pier_z*.62),.102,'Tide mark',n=6)
    p.block(0,l/2,-.09,w+.1,l+.1,.16,'Pitch tar')
    gable=[(-half,0),(half,0),(half,h),(0,h+r),(-half,h)]
    if open_:
        solid(p,[(-half,0),(-ow/2,0),(-ow/2,oh),(ow/2,oh),(ow/2,0),(half,0),(half,h),(0,h+r),(-half,h)],.06,.12,wall)
        solid(p,gable,l-.06,.12,wall)
        for s in (-1,1):
            p.block(s*(half-.06),l/2,h/2,.12,l-.24,h,wall)
            p.block(s*(half-.15),l/2,h/2-.02,.05,l-.26,h-.06,'Pine heart')
            # The doors stand open.
            p.block(s*(ow/2+.05),-.5,oh/2+.03,.05,.98,oh-.06,door)
            for z in (.34,1.3):
                p.block(s*(ow/2+.015),-.5,z,.03,.94,.09,trim)
        p.block(0,l/2,.02,w-.3,l-.26,.05,'Deck end')
        p.block(0,l-.17,h/2,w-.36,.08,h-.08,'Pine heart')
        p.block(0,l-.24,1.3,.9,.05,.5,'Cabin light')
        for z in (.62,1.08):                               # shelves with floats and coils
            p.block(-half+.42,l*.55,z,.42,l*.6,.05,'Deck end')
        for i in range(4):
            p.vertical(-half+.42,l*.34+.42*i,.65,.9,.13,('Cork float','Enamel','Boathouse blue','Cork float')[i],.1,6)
        for s in (-1,1):
            p.block(s*(ow/2+.054),-.03,oh/2,.12,.07,oh+.1,trim)
        p.block(0,-.032,oh+.06,ow+.24,.074,.13,trim)
    else:
        solid(p,gable,l/2,l,wall)
        p.block(0,-.045,oh/2+.05,ow+.2,.07,oh+.12,trim)
        p.block(0,-.084,oh/2+.02,ow,.04,oh,'Tide mark')
        for s in (-1,1):
            x=s*ow/4
            p.block(x,-.11,oh/2+.02,ow*.485,.045,oh-.05,door)
            for z in (.32,1.32):
                p.block(x,-.142,z,ow*.46,.03,.1,trim)
            beam(p,x-s*ow*.2,.37,x+s*ow*.2,1.27,-.139,.085,.026,trim)
            p.block(s*.07,-.16,.86,.03,.05,.16,'iron')
        p.block(0,-.2,.03,ow+.3,.3,.07,'Deck end')
    # Boards and battens, open around the doors.
    n=round(w/.2)
    for i in range(n+1):
        x=(w-.09)*(i/n-.5)
        top=h+r*(1-abs(x)/half)-.03
        low=oh+.12 if abs(x)<ow/2+.14 else 0.
        if top-low>.08:
            p.block(x,-.014,(top+low)/2,.05,.036,top-low,nail)
    for i in range(1,round(l/.24)):
        p.block(half+.012,l*i/round(l/.24),h/2-.03,.032,.05,h-.06,nail)
    for s in (-1,1):
        p.block(s*(half-.04),-.026,h/2,.11,.085,h,trim)
    p.block(half+.028,.05,h/2,.075,.12,h,trim)
    p.block(0,-.03,-.02,w+.06,.1,.16,door)
    pane(p,0,h+.34*r,.62,.6,'amber',trim,1)
    if half-ow/2>.9:
        for s in (-1,1):
            pane(p,s*(half+ow/2+.1)/2,1.16,.46,.62,'honey' if s<0 else 'curtain',trim,1)
    for i,y in enumerate((.95,.6*l)):
        p.block(half+.035,y,1.2,.07,.7,.74,trim)
        p.block(half+.066,y,1.2,.04,.58,.62,('amber','smoke')[i])
        p.block(half+.084,y,1.2,.026,.04,.62,trim)
        p.block(half+.081,y,1.21,.022,.58,.035,trim)
    # The roof: tiles in courses, or birch bark and turf held by a log.
    sod=roof=='Sod'
    e,top=half+.24,h+r+(.13 if sod else .07)
    low=top-slope*e
    for s in (-1,1):
        beam(p,0,top,s*e,low,l/2-.02,.25 if sod else .12,l+.52,roof)
        beam(p,0,top-.1,s*e,low-.1,-.31+.004*s,.17,.075,trim)
        beam(p,.0,top+(.115 if sod else .035),s*(e+.03),low+(.095 if sod else .015),-.295+.004*s,.05,.125,'White pine' if sod else roof)
    if sod:
        p.tube((e-.02,-.3,low+.12),(e-.02,l+.24,low+.12),.085,'Load hook',n=6)
        for i in range(90):
            t,y=idle.random(),idle.uniform(-.2,l+.2)
            x,z,g=e*t*.96,top-slope*e*t*.96+.15,idle.uniform(.1,.24)
            c,s=cos(2.4*i)*.05,sin(2.4*i)*.05
            p.face([(x-c,y-s,z-.03),(x+c,y+s,z-.03),(x+.3*g,y+.2*g,z+g)],idle.choice(('Sod','96a04f','5f7434','c2b56a')))
    else:
        n=round(hypot(e,top-low)/.26)
        for j in range(1,n):
            t=j/n
            p.block(e*t,l/2-.02,top+(low-top)*t+.08,.05,l+.5,.045,roof)
        for j in range(1,round(l/.42)+1):
            beam(p,.03,top+.085,e-.03,low+.105,j*.42-.24,.04,.04,roof)
        p.tube((0,-.35,top+.08),(0,l+.25,top+.08),.085,roof,n=6)
    return p,half,oh


def boathouse_pier():
    """Four boathouses on a timber pier, a slip between the posts and an old sailing boat along the front."""
    group('21  •  Boathouses on the river')
    b0,front,house=36.5,-38.6,-36.5
    end_b=67.4
    p=Parts()
    # Deck boards run across the pier. They stop where a house stands on its own posts.
    houses=((43.1,4.2,2.,1.45,5.2,0,'Sod',True),(49.05,4.6,2.1,1.6,5.4,1,'Old tiles',False),(54.8,4.,2.,1.4,5.,2,'Hewn slate',False),(60.5,4.4,2.05,1.5,5.4,3,'Roof clay',False))
    n=round((end_b-b0)/.29)
    for i in range(n):
        b=b0+(i+.5)*(end_b-b0)/n
        inside=any(abs(b-c)<w/2-.02 for c,w,*_ in houses)
        y1=house-front-.02 if inside else 5.9 if b<41.2 else 4.4
        wear=.012*((i*i+i//3)%3)
        p.block(b-b0,y1/2,pier_z-.05-.4*wear,.265,y1,.1,('Footway','Deck end','Footway')[(i*i+i//4)%3])
    length=end_b-b0
    p.block(length/2,.13,pier_z-.2,length,.16,.2,'Pitch tar')
    p.block(length/2,1.96,pier_z-.2,length,.16,.2,'Pitch tar')
    p.block(.12,3.,pier_z-.2,.16,5.7,.2,'Pitch tar')
    for i in range(16):
        x=.2+2.02*i
        for y in (.1,2.0,*((4.,5.75) if i<3 else ())):
            p.vertical(x,y,-.45,pier_z-.12,.115,'Pitch tar',.1,7)
            p.vertical(x,y,-.46,.34,.122,'Tide mark',n=7)
        if i%2==0:
            p.vertical(x,-.05,.2,pier_z+.52,.115,'Pitch tar',n=7)
            p.vertical(x,-.05,pier_z+.52,pier_z+.6,.13,'White pine',n=7)
        elif abs(x+b0-43.1)>1.3:
            p.tube((x-1.9,.02,.18),(x-.1,.02,pier_z-.16),.05,'Pitch tar',n=5)
    for i in range(15):                                    # a kerb log, open at the slip
        x=1.2+2.02*i
        if abs(x+b0-43.1)>1.2:
            p.block(x,.1,pier_z+.09,1.74,.15,.13,'Deck end')
    for x,y0,y1 in ((.14,.35,2.8),(.14,3.1,5.6)):
        p.block(x,(y0+y1)/2,pier_z+.09,.15,y1-y0,.13,'Deck end')
    for x in (3.3,17.4,24.4):                              # ladders and tyres at the water
        for s in (-.2,.2):
            p.pipe([(x+s,.2,pier_z+.02),(x+s,.2,pier_z+.55),(x+s,-.16,pier_z+.55),(x+s,-.18,-.4)],.026,'Galvanised',4)
        for j in range(4):
            p.tube((x-.2,-.18,.12+.24*j),(x+.2,-.18,.12+.24*j),.02,'Galvanised',n=4)
    for x in (10.6,13.2,15.8,20.6):
        p.ring(x,-.1,.55,.27,'Rubber','Rubber',1,8)
    # The slip runs down between two beams from the open doors to the water.
    q=Spot(p,43.1-b0,0.,pier_z,-pi/2,1.,-.36)
    for s in (-1,1):
        q.block(1.75,s*.82,-.02,3.6,.12,.16,'Pitch tar')
        q.vertical(1.5,s*.82,-1.2,-.08,.09,'Pitch tar',n=6)
    for i in range(12):
        q.block(.14+.3*i,0,.044,.2,1.62,.06,('Footway','Deck end')[i%2] if i<8 else 'Tide mark')
    p.draw('Boathouse pier',*river(b0,front),0,angle)

    for c,w,h,r,l,paint,roof,open_ in houses:
        p,half,oh=boathouse(c,house,w,h,r,l,paint,roof,open_)
        x,z=(0.,oh+.36) if open_ else (.05-.42*w,1.86)
        lantern(p,x,-.32,z,.115)
        p.tube((x,0,z+.26),(x,-.33,z+.22),.02,'iron',n=4)
        if paint==0:
            p.ring(half+.06,1.9,1.18,.24,'Enamel','e14821')
            for s in (-1,1):
                p.tube((s*(half-.24),-.12,.04),(s*(half-.36),-.05,1.96),.026,'Pine heart',n=4)
            p.block(half-.35,-.075,1.72,.16,.03,.52,'Falun • door')
        if paint==1:                                       # the hoist, and a stove pipe for the coffee
            p.block(0,-.42,h+r*.78,.12,.95,.12,'Load hook')
            beam(p,-.05,h+r*.5,-.7,h+r*.74,0,.08,.1,'Load hook',True)
            p.vertical(0,-.78,h-.05,h+r*.74,.014,'Oakum',n=4)
            p.vertical(0,-.78,h-.16,h-.02,.05,'iron',n=5)
            p.vertical(1.05,3.6,h+.4*r,h+r+.62,.075,'iron',n=7)
            p.vertical(1.05,3.6,h+r+.62,h+r+.72,.12,'iron',.06,7)
        p.draw('Boathouse • '+paints[paint][0],*river(c,house),pier_z,angle)

    # What lies about on the boards. Axes from the outer corner of the pier.
    p=Parts()
    q=Spot(p,*river(b0,front),pier_z,angle)
    q.vertical(2.55,.55,0,4.5,.05,'Hull white',.03,7)
    q.vertical(2.55,.55,4.5,4.62,.07,'Brass acorn',.04,7)
    q.vertical(2.55,.55,0,.3,.09,'Pier granite',n=7)
    # A boat turned over on two trestles for her coat of tar.
    for u in (1.2,3.3):
        q.block(u,4.35,.5,.09,1.1,.09,'Pine heart')
        for s in (-1,1):
            q.tube((u-.18,4.35+s*.45,0),(u,4.35+s*.4,.5),.03,'Pine heart',n=4)
            q.tube((u+.18,4.35+s*.45,0),(u,4.35+s*.4,.5),.03,'Pine heart',n=4)
    f=Spot(q,2.25,4.35,.56,0.,size)
    keel=pointed(5.3,1.56,2.1,.92)
    f.strip([[(u,s*k*b,z*(1-.22*abs(2*u/5.3)**2.4)) for u,b in keel] for s,k,z in ((-1,1.03,0.),(-1,.97,.22),(-1,.8,.46),(-1,.42,.6),(1,.0,.66),(1,.42,.6),(1,.8,.46),(1,.97,.22),(1,1.03,0.))],'Pitch tar')
    f.block(0,0,.68,4.6,.06,.09,'Linseed')
    folk(q,2.6,3.4,0.,pi/2+.2,coat='5a6b8c',legs='5a6b8c',hands=((.3,-.08,.56),(.1,.15,.5)))
    q.vertical(1.75,3.35,0,.26,.1,'2c2622',.12,7)
    # Fish boxes, a net on its rack, floats and barrels.
    for x,y,z,m in ((8.95,1.45,.12,'Bulwark blue'),(8.95,1.45,.35,'Cork float'),(9.55,1.52,.12,'d8d3c4'),(16.1,1.5,.12,'Bulwark blue'),(16.1,1.5,.35,'d8d3c4'),(16.1,1.5,.58,'Bulwark blue'),(22.4,1.4,.12,'Cork float')):
        q.block(x,y,z,.52,.38,.21,m)
    for x in (4.75,6.35):
        q.tube((x,4.,0),(x,4.,1.7),.04,'Pine heart',n=5)
    for i in range(9):
        x,z=4.75+.2*i,1.62-.16*sin(pi*i/8)
        q.face([(x-.12,4.,z),(x+.12,4.,z-.02),(x+.1,4.05,.5+.1*(i%3)),(x-.09,3.96,.44+.12*(i%2))],('56736a','46625c')[i%2])
        rounds(q,[(x,4.,z-.03,.03,.03),(x,4.,z+.04,.055,.055),(x,4.,z+.1,.03,.03)],'Cork float',5)
    q.tube((4.75,4.,1.66),(6.35,4.,1.66),.025,'Pine heart',n=4)
    for x,y in ((15.2,1.62),(21.6,1.6),(22.,1.72)):
        q.lathe(x,y,[(0,.17),(.25,.22),(.5,.17)],'Linseed',8)
        q.lathe(x,y,[(.5,.17),(.505,0.)],'Deck end',8)
        for z in (.1,.38):
            q.vertical(x,y,z,z+.04,.21,'iron',n=8)
    # A bench by the wall with coffee, and people about their boats.
    q.block(12.55,1.72,.34,2.,.34,.06,'Deck end')
    for s in (-.8,.8):
        q.block(12.55+s,1.72,.16,.08,.3,.32,'Load hook')
    for x,c in ((12.05,'c8402f'),(12.7,'f4efe2')):
        folk(q,x,1.72,.37,-pi/2+idle.uniform(-.25,.25),'sit',coat=c)
    for x,y,t,c in ((5.35,1.,-.4,'2f5d8c'),(8.2,.75,2.5,'e2a93b'),(17.8,1.1,.2,'3f7d6d'),(18.5,1.2,pi+.2,'d98a9a'),(24.6,.9,-1.4,'c8402f')):
        folk(q,x,y,0.,t,coat=c)
    angler(q,.5,1.5,0.,pi-.35,'3f7d6d')
    folk(q,3.6,.16,.14,-pi/2+.2,'sit',tall=1.25,coat='e2a93b')
    folk(q,4.1,.16,.14,-pi/2-.1,'sit',tall=1.36,coat='2f5d8c')
    perched(q,20.4,-.05,.6,2.6,.8)
    perched(q,8.28,-.05,.6,-2.2,.8)
    p.draw('Life on the pier',0,0,0)
    flag(b0+2.6,front+.55,pier_z+4.4,.95)

    # A boat hauled halfway up the slip, and the old boat from the fjord on her lines.
    p=Parts()
    x,d=river(43.1,front-1.75)
    faering(Spot(p,x,d,pier_z-.36*1.75+.17,angle+pi/2,size,.36),'Kromgrønn')
    x,d=river(51.3,front-1.32)
    q=Spot(p,x,d,0.,angle+.03,size)
    fjord_boat(q)
    r=Spot(p,*river(b0,front),0.,angle)
    for (u,v,w),(tx,ty) in (((-4.7,0,1.7),(12.3,-.05)),((4.7,0,1.7),(20.4,-.05))):
        a=q.local(u,v,w)
        line(p,a,r.local(tx,ty,pier_z+.38),.16,.02)
    p.draw('Fjord boats at the pier',0,0,0)
    lamp('Boathouse lantern',point(43.1,house+2.1,pier_z+1.75),40,.22,'ffb765')
    lamp('Boathouse lantern',point(47.2,house-.85,pier_z+1.95),15,.25,'ffc27a')


def pontoon():
    """The lower end of the pontoon: floats, booms, small boats of all kinds and a fishing boat along the outer side."""
    group('22  •  Pontoon')
    turn=angle+radians(5)
    x0,d0=river(47.,-52.6)
    length,wide=29.4,1.7
    p=Parts()
    n=round(length/.36)
    for i in range(n):
        p.block(length*(i+.5)/n,0,.5-.006*((i*i+i//3)%3),.33,wide,.07,('Deck end','Footway','Footway')[(i*i+i//2)%3])
    for s in (-1,1):
        p.block(length/2,s*(wide/2-.05),.41,length,.09,.15,'Galvanised')
    p.block(.06,0,.41,.09,wide-.2,.15,'Galvanised')
    for i in range(8):
        p.block(1.5+3.7*i,0,.13,2.1,wide-.16,.46,'7f8683')
    for x,s in ((.5,1),(8.9,-1),(17.2,1),(24.6,-1)):      # piles that hold the pontoon as the river rises and falls
        y=s*(wide/2+.2)
        p.vertical(x,y,-.5,2.5,.13,'Pitch tar',.12,8)
        p.vertical(x,y,-.5,.36,.137,'Tide mark',n=8)
        p.vertical(x,y,2.5,2.6,.145,'White pine',.1,8)
        p.block(x,s*(wide/2+.08),.5,.5,.3,.06,'Galvanised')
    booms=(3.1,6.45,9.75,13.1,16.4,19.8,23.1,26.4)
    for i,x in enumerate(booms):                           # light booms between the berths
        for s in ((-1,1) if x>8. else (1,)):
            y=s*wide/2
            p.tube((x,y,.42),(x,s*(wide/2+3.),.3),.045,'Galvanised',n=5)
            p.tube((x-.35,y,.42),(x,s*(wide/2+.9),.38),.03,'Galvanised',n=4)
            p.block(x,s*(wide/2+2.95),.14,.5,.36,.34,'7f8683')
    for x in (4.75,11.4,18.1):                             # posts for water and light
        p.block(x,.62,.92,.17,.17,.78,'Bulwark blue')
        p.block(x,.62,1.36,.19,.19,.12,'Riding light')
        p.block(x,.62,1.44,.23,.23,.04,'Bulwark blue')
    p.block(6.9,-.56,.7,1.1,.36,.34,'Pine heart')
    p.ring(14.7,.72,1.12,.23,'Enamel','e14821',1)
    p.block(14.7,.76,.86,.07,.07,.66,'Hull white')
    p.draw('Pontoon in the Nidelva',x0,d0,0,turn)

    b=Parts()
    q=Spot(b,x0,d0,0.,turn)
    berth=wide/2+.24
    rows=[(1.55,1,'pine','Varnish','Bulwark green','Canvas'),(4.8,1,'console','Glass fibre','Bulwark blue',None),(8.1,1,'pine','Hull white','Varnish','8a3a2c'),
          (11.4,1,'cabin','Glass fibre','Copper oxide',None),(14.8,1,'pine','Boathouse blue','Hull white',None),(18.1,1,'console','Glass fibre','Copper oxide','4f6d7c'),(21.4,1,'pine','Varnish','Bulwark blue','Canvas'),
          (11.4,-1,'pine','Copper oxide','Hull white','55708a'),(14.7,-1,'cabin','Hull white','Bulwark blue','33415c'),(18.1,-1,'pine','Linseed','Falun',None),(21.5,-1,'console','Glass fibre','Bulwark green',None),
          (24.8,1,'cabin','Hull white','Bulwark green','33415c'),(26.6,-1,'pine','Varnish','Copper oxide','Canvas')]
    for i,(x,s,kind,shell,strake,cover) in enumerate(rows):
        k=size*idle.uniform(.94,1.06)
        away=pi/2*s if i%3 else -pi/2*s                    # some lie with the stern to the boards
        L={'pine':5.6,'cabin':5.8,'console':5.}[kind]
        reach=(L/2+(.12 if kind=='pine' else .36 if i%3 else .02))*k
        f=Spot(q,x,s*(berth+reach),0.,away+idle.uniform(-.035,.035),k)
        small_boat(f,kind,shell,strake,cover)
        for o in (-.55,.55):
            line(q,(x+o,s*(wide/2-.05),.5),(x+.45*o,s*(berth+.5),.72),.06,.016)
    x,y=3.75,-(wide/2+.22+1.3)
    f=Spot(q,x,y,0.,pi+.03,size)                           # the fishing boat, bow to the bridge
    sjark(f)
    for u,v,to in ((4.2,-1.,.4),(-4.6,-1.2,7.7)):
        line(q,f.local(u,v,1.7 if u>0 else 1.15),(to,-wide/2+.05,.52),.08,.02)
    for u in (-2.2,1.6):
        spindle(Spot(f,u,-1.68,.75,0.),[(-.12,0,0,.03,.03),(-.08,0,0,.13,.24),(.08,0,0,.13,.24),(.12,0,0,.03,.03)],'Cork float',6)
    b.draw('Boats at the pontoon',0,0,0)

    b=Parts()
    q=Spot(b,x0,d0,.535,turn)
    for x,y,t,c in ((2.2,.1,2.9,'e8dcc0'),(9.1,.2,.1,'c8402f'),(9.75,-.15,.2,'2f5d8c'),(15.8,.1,pi,'e2a93b')):
        folk(q,x,y,0.,t,coat=c)
    folk(q,6.6,-.52,.36,-pi/2,'sit',coat='f4efe2')
    for y,t,h in ((-.42,pi+.1,1.2),(.02,pi-.2,1.32),(.46,pi,1.72)):   # legs over the end of the pontoon
        folk(q,.02,y,.03,t,'sit',tall=h)
    perched(q,8.9,-(wide/2+.2),2.07,.4,.8)
    perched(q,24.6,-(wide/2+.2),2.07,2.4,.8)
    b.draw('Sailors on the pontoon',0,0,0)
    lamp('Pontoon light',xyz(*q.where(4.75,.62,1.2)),19,.3,'ffd08e')


# --- The bank below the path ---

def dog(q,u,v,w,turn,coat='8a5a35',k=.9):
    f=Spot(q,u,v,w,turn,k*size/q.scale)
    spindle(f,[(-.42,0,.4,.05,.05),(-.34,0,.42,.11,.11),(.1,0,.41,.11,.14),(.3,0,.46,.085,.11)],coat,6)
    f.tube((.26,0,.52),(.42,0,.72),.075,coat,.07,5)
    spindle(f,[(.36,0,.74,.08,.08),(.5,0,.74,.075,.075),(.68,0,.69,.035,.035)],coat,5)
    for s in (-1,1):
        f.tube((-.32,s*.07,.42),(-.34,s*.07,0),.035,coat,n=4)
        f.tube((.2,s*.07,.42),(.22,s*.07,0),.035,coat,n=4)
        f.face([(.4,s*.05,.8),(.46,s*.09,.79),(.4,s*.1,.66)][::s],'49342a')
    f.tube((-.4,0,.5),(-.62,0,.72),.028,coat,.012,4)


def bicycle(q,u,v,w,turn,paint,lean=.12):
    """A bicycle on its stand."""
    f=Spot(q,u,v,w,turn,size/q.scale)
    p=lambda x,z,y=0.:(x,y+lean*z,z)
    for c in (-.53,.53):
        f.strip([[p(c+a*cos(i*pi/5),.345+a*sin(i*pi/5),y) for i in range(10)] for a,y in ((.3,-.02),(.345,-.02),(.345,.02),(.3,.02))],'Rubber',True)
    for a,b,r in (((-.53,.345),(-.06,.3),.018),((-.06,.3),(-.2,.88),.022),((-.06,.3),(.36,.78),.024),((-.12,.55),(.34,.86),.02),((-.53,.345),(-.15,.7),.016),((.53,.345),(.32,1.05),.022)):
        f.tube(p(*a),p(*b),r,paint,n=4)
    f.tube(p(.27,1.08,-.27),p(.27,1.08,.27),.02,'Rubber',n=4)
    f.block(*p(-.22,.93),.27,.16,.07,'Leather')
    f.block(*p(.5,.9),.3,.36,.24,'b98a5c')


def landing_stage():
    """A landing stage of tarred posts below the path, with rowing boats on both sides and a lantern at its head."""
    group('23  •  Landing stage')
    x0,d0=river(44.2,bend(44.2)-2.15)
    turn,w,l,z=radians(12),1.5,7.6,.88
    tones=('Footway','Deck end','Footway')
    p=Parts()
    for i in range(27):
        u=l*(i+.5)/27
        near=-2.3 if u>4.98 else -w/2
        p.block(u,(w/2+near)/2,z-.05-.005*((i*i+i//3)%3),.258,w/2-near,.09,tones[(i*i+i//2)%3])
    for u0,u1,v in ((0.,l,w/2-.1),(0.,l,.1-w/2),(5.02,l,-2.2)):
        p.block((u0+u1)/2,v,z-.2,u1-u0,.13,.2,'Pitch tar')
    # A rubbing strake and a pair of tyre fenders protect the faering
    # alongside. Carry the dark timber down behind the gunwale so the
    # narrow strip of river under the jetty stays in shadow at full tilt.
    for i in range(3):
        p.block(2.52,-.68,.525-.154*i,4.99,.14,.15,'Pitch tar' if i<2 else 'Tide mark')
    for u in (1.64,4.27):
        p.ring(u,-.823,.511,.24,'Rubber','Rubber',1,12)
        p.tube((u,-.83,.744),(u,-.676,z-.012),.017,'Painter',n=5)
    for u,v,h in ((1.1,.86,.12),(1.1,-.86,.12),(3.1,.88,.6),(3.1,-.88,.6),(5.1,.86,.12),(4.9,-2.3,.62),(7.5,.88,.62),(7.5,-2.42,.62)):
        p.vertical(u,v,-.6,z+h,.12,'Pitch tar',.11,8)
        p.vertical(u,v,-.6,.33,.127,'Tide mark',n=8)
        if h>.3:
            p.vertical(u,v,z+h,z+h+.09,.135,'White pine',.1,8)
            p.vertical(u,v,z+h-.22,z+h-.17,.135,'Painter',n=8)
    p.block(l-.1,-.8,z+.06,.14,2.8,.12,'Deck end')          # kerbs along the head
    p.block(6.25,-2.2,z+.06,2.1,.14,.12,'Deck end')
    for s in (-.22,.22):                                   # a ladder at the head
        p.pipe([(6.3+s,-2.05,z),(6.3+s,-2.05,z+.62),(6.3+s,-2.44,z+.62),(6.3+s,-2.46,-.4)],.026,'Galvanised',4)
    for j in range(4):
        p.tube((6.08,-2.46,.1+.24*j),(6.52,-2.46,.1+.24*j),.02,'Galvanised',n=4)
    p.vertical(7.25,.52,z,z+2.02,.05,'iron',.035,7)
    p.vertical(7.25,.52,z,z+.24,.085,'iron',.05,7)
    lantern(p,7.25,.52,z+2.14,.15)
    # Bulbs on a wire from the lantern to the bank.
    masts=[Vector((.45,.6,z+2.05)),Vector((3.75,.62,z+2.15)),Vector((7.25,.52,z+1.9))]
    for x,y,h in masts[:2]:
        p.vertical(x,y,z,h+.05,.032,'Pine heart',n=5)
    for a,b in zip(masts,masts[1:]):
        wire=[a.lerp(b,i/8)-Vector((0,0,.34*sin(pi*i/8))) for i in range(9)]
        p.pipe(wire,.009,'Rubber',3)
        for x,y,h in wire[1:-1]:
            p.vertical(x,y,h-.12,h-.02,.045,'Riding light',.03,5)
    p.block(.75,.92,z+.6,.09,.09,1.3,'White pine')
    p.ring(.75,.84,z+.98,.25,'Enamel','e14821',1)
    # A bench at the head, a bucket and a box of tackle.
    p.block(5.75,.42,z+.34,1.35,.32,.06,'Deck end')
    p.block(5.75,.6,z+.62,1.35,.05,.2,'Deck end')
    for u in (5.2,6.3):
        p.block(u,.45,z+.16,.07,.34,.34,'iron')
        p.block(u,.59,z+.5,.06,.05,.4,'iron')
    p.lathe(6.95,-1.75,[(z,.1),(z+.24,.13)],'2f5d8c',8)
    p.block(6.9,-1.2,z+.1,.38,.24,.2,'Bulwark green')
    p.draw('Landing stage',x0,d0,0,turn)

    b=Parts()
    for i in range(4):                                     # steps of split logs up to the path
        t=2.35+.52*i
        Spot(b,*river(44.2,bend(44.2)-t),max(z,east_z(44.2,t)+.1),turn).block(0,0,-.02,.4,1.35,.16,'Load hook')
    q=Spot(b,x0,d0,0.,turn)
    for u,v,a,strake,fitted,wood in ((2.55,1.62,.04,'Falun','oars','Linseed'),(2.45,-1.64,pi-.05,'Saffron','oars','Linseed'),(8.5,-.95,pi/2+.1,'Bulwark blue','oars','Hull white'),(9.95,-1.2,pi/2+.16,'Kromgrønn',None,'Linseed')):
        f=Spot(q,u,v,0.,a,size)
        faering(f,strake,fitted,wood)
        for e,to in ((1,(3.1,.88) if v>0 else (3.1,-.88) if u<4 else (7.5,.88)),(-1,(1.1,.86) if v>0 else (4.9,-2.3) if u<4 else (7.5,-2.42))):
            if u<9.:
                line(q,f.local(e*2.75 if v>0 or u>4 else -e*2.75,0,1.),(*to,z+.42 if to[0]!=1.1 else z),.1,.016)
    line(q,(9.85,.72,.72),(8.6,.92,.8),.1,.016)
    b.draw('Rowing boats at the landing stage',0,0,0)

    b=Parts()
    q=Spot(b,x0,d0,z,turn)
    angler(q,7.2,-1.55,0.,-.5,'3f7d6d')
    folk(q,6.75,-2.12,.13,-pi/2+.15,'sit',tall=1.22,coat='e2a93b')
    folk(q,5.55,-2.12,.13,-pi/2-.2,'sit',tall=1.36,coat='c8402f')
    folk(q,5.5,.4,.37,-pi/2+.1,'sit',coat='f4efe2')
    folk(q,6.05,.4,.37,-pi/2-.3,'sit',coat='5a6b8c')
    f=folk(q,3.5,.12,0.,pi+.5,coat='2f5d8c',hands=((.16,-.12,.62),(.05,.15,.5)))
    f.tube((.2,-.16,.02),(.12,-.1,1.42),.013,'Pine heart',n=4)
    f.face([(.2,-.24,.0),(.2,-.08,.0),(.17,-.08,.34),(.17,-.24,.34)],'Falun')
    folk(q,2.6,-.2,0.,.2,coat='d98a9a')
    dog(q,4.4,-.25,0.,-.7,'3a302c')
    perched(q,7.5,-2.42,.72,-.6,.8)
    b.draw('Anglers and rowers on the landing stage',0,0,0)
    lamp('Landing lantern',xyz(*q.where(7.25,.52,1.95)),46,.25,'ffc27a')


def on_the_bank():
    """People on the benches, the path, the old landing and the grass."""
    group('24  •  An evening on the bank')
    p=Parts()
    def ashore(b,t,turn=0.):
        """Axes on the ground: u along the shore away from the bridge, v towards the water."""
        return Spot(p,*river(b,bend(b)-t),east_z(b,t),angle+path_angle(b)+turn)
    q=Spot(p,*river(0,0),.812,angle)                       # the old landing by the bridge
    angler(q,12.75,-51.78,0.,pi/2-.35,'c8402f')
    folk(q,11.6,-51.72,.02,pi/2+.1,'sit',tall=1.28,coat='e2a93b')
    folk(q,10.1,-52.2,0.,-pi/2+.3,coat='2f5d8c')
    q.lathe(12.2,-51.95,[(0,.1),(.22,.13)],'f4efe2',8)
    for b,sitters in ((13.327,((-.45,'e8dcc0'),(.2,'7fa3b8'))),(23.633,((.35,'c8402f'),)),(46.453,((-.4,'33415c'),(.12,'d98a9a')))):
        q=ashore(b,trail(b)-1.925)
        for u,coat in sitters:
            folk(q,u,-.02,.47,pi/2+idle.uniform(-.2,.2),'sit',coat=coat)
    # The path: couples, a pram, a runner, a dog on its walk.
    for b,o,back,coat,tall in ((9.6,.35,1,'5a6b8c',1.7),(9.9,-.3,1,'d98a9a',1.62),(21.7,.25,0,'f4efe2',1.72),(27.9,.1,1,'e2a93b',1.76),(32.4,-.35,0,'c8402f',1.68),
                               (32.6,.3,0,'33415c',1.78),(36.9,.25,1,'3f7d6d',1.74),(49.2,.4,1,'e8dcc0',1.7),(49.4,-.25,1,'c8402f',1.25)):
        q=ashore(b,trail(b)+o)
        folk(q,0,0,.02,pi*back+idle.uniform(-.12,.12),coat=coat,tall=tall)
    dog(ashore(37.7,trail(37.7)-.35),0,0,.02,pi)
    q=ashore(27.2,trail(27.2)+.1)                          # the pram
    spindle(Spot(q,0,0,.02,pi,size),[(-.4,0,.62,.2,.1),(-.3,0,.66,.26,.2),(.25,0,.66,.26,.2),(.36,0,.62,.2,.1)],'33415c',7)
    for u in (-.25,.25):
        for v in (-.2,.2):
            q.tube((u*size,v*size,.14),(u*size,v*size*1.15,.14),.13,'Rubber',n=8)
    q.pipe([(.28,0,.55),(.52,0,.78)],.02,'iron')
    # The grass: a picnic, a game of kubb and a painter who looks at the bridge.
    for b,t,guests,cloth,turn in ((34.2,18.8,3,'c8402f',.4),(37.6,10.4,4,'2f5d8c',-.3)):
        q=Spot(ashore(b,t),0,0,.05,turn,size)
        for i in range(5):
            q.face([(-1.2+.48*i,-1.,.03),(-.72+.48*i,-1.,.03),(-.72+.48*i,1.,.03),(-1.2+.48*i,1.,.03)],cloth if i%2 else 'f0e9da')
        q.block(.1,.1,.2,.5,.34,.32,'b98a5c')
        q.vertical(-.3,.3,.03,.3,.05,'2f5c46',.03,6)
        for i in range(guests):
            a=2*pi*i/guests+.5
            folk(q,.82*cos(a),.7*sin(a),.05,a+pi+idle.uniform(-.4,.4),'ground')
    for s in (-1,1):
        for i in range(4):
            q=ashore(31.+1.6*s,11.2+.42*i)
            q.block(0,0,.09,.08,.08,.2,'Pine heart')
    ashore(31.,11.85).block(0,0,.14,.1,.1,.32,'Saffron')
    folk(ashore(28.6,11.5),0,0,.02,.1,coat='f4efe2',hands=((.3,-.1,.52),(.05,.15,.5)))
    folk(ashore(33.6,12.1),0,0,.02,pi+.2,coat='3f7d6d',tall=1.4)
    folk(ashore(33.5,10.9),0,0,.02,pi-.2,coat='e2a93b',tall=1.25)
    q=Spot(ashore(25.4,trail(25.4)+2.6),0,0,.02,pi-.35,size)   # u runs towards the bridge
    folk(q,0,0,0.,0.,coat='5a6b8c',hat='e8d9b0',hands=((.27,-.12,.7),(.08,.15,.52)))
    for v in (-.32,.32):
        q.tube((.95,v,0),(.8,v*.2,1.75),.024,'Pine heart',n=4)
    q.tube((1.35,0,0),(.8,0,1.7),.024,'Pine heart',n=4)
    q.block(.86,0,.82,.08,.8,.04,'Pine heart')
    q.add([(.86,-.42,.86),(.86,.42,.86),(.79,.42,1.42),(.79,-.42,1.42),(.89,-.42,.86),(.89,.42,.86),(.82,.42,1.42),(.82,-.42,1.42)],
          [(0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(3,7,6,2),(0,1,5,4)],'f6f1e4')
    q.block(.2,.75,.26,.42,.42,.04,'Deck end')
    for u,v in ((.05,.6),(.35,.6),(.05,.9),(.35,.9)):
        q.tube((u,v,0),(u,v,.25),.018,'Pine heart',n=4)
    dog(ashore(35.6,17.6),0,0,.02,2.2,'6b4a33')
    for b,t,turn,coat,tall in ((44.6,14.2,.5,'33415c',1.8),(46.4,15.8,2.4,'e2a93b',1.2),(46.9,13.1,2.9,'c8402f',1.32)):
        folk(ashore(b,t),0,0,.02,turn,coat=coat,tall=tall)     # a father and two children with a ball
    rounds(ashore(45.7,14.6),[(0,0,.03,.05,.05),(0,0,.12,.1,.1),(0,0,.21,.05,.05)],'f4efe2',7)
    for b,t,turn,paint in ((23.1,trail(23.1)-2.3,.15,'2f5c46'),(39.2,8.9,.5,'c8402f'),(39.8,9.2,.4,'33415c')):
        q=ashore(b,t)
        bicycle(q,0,0,.02,turn,paint)
    p.draw('An evening on the bank',0,0,0)


# --- On the river ---

def on_the_river():
    """The eight and its coach on their way under the bridge, the motor boat coming home, paddlers, a family in a rowing boat, ducks and gulls."""
    group('25  •  On the river')
    p=Parts()
    q=Spot(p,7.59,-12.6,0.,radians(146),.72)
    eight(q)
    p.draw('Rowing eight',0,0,0)
    wake('Wake • eight',7.59,-12.6,radians(146),17.2,.62,26,.72,.55,.9)
    p=Parts()
    coach_boat(Spot(p,10.38,-25.43,0.,radians(150),size,.02))
    p.draw('The coach',0,0,0)
    wake('Wake • coach',10.38,-25.43,radians(150),5.,1.9,26,size,.55)
    p=Parts()
    q=Spot(p,3.15,-46.45,0.,radians(-38),size)
    x,d,z=snekke(q)
    lamp('Wheelhouse',xyz(*q.where(-2.2,0,2.3)),13,.25,'ffc27a')
    p.draw('Wooden motor boat',0,0,0)
    flag((x-2)*cb+(d-9)*sb,(d-9)*cb-(x-2)*sb,z,.92)
    wake('Wake • motor boat',3.15,-46.45,radians(-38),9.4,3.1,44,size,.75,1.)
    p=Parts()
    for x,d,turn,paint,coat,side in ((-9.75,-24.6,150,'e98a2c','2f5d8c',1),(-10.75,-34.4,163,'c8402f','f4efe2',-1),(-29.66,5.24,118,'2f7fb0','e2a93b',1),(-27.6,9.6,122,'f0c02c','c8402f',-1)):
        kayak(Spot(p,x,d,0.,radians(turn),.82),paint,coat,side)
        wake('Wake • kayak',x,d,radians(turn),5.2,.7,12,.82,.42)
    p.draw('Kayaks on the Nidelva',0,0,0)
    p=Parts()
    faering(Spot(p,5.71,-82.5,0.,radians(165),size),'Bulwark green','rowed')
    p.draw('A family out rowing',0,0,0)
    wake('Wake • rowing boat',5.71,-82.5,radians(165),5.3,1.5,14,size,.45)
    p=Parts()
    q=Spot(p,2.3,-67.7,0.,0.,.9)
    brood(q,0.,0.,2.7)
    for u,v,turn,drake in ((-2.6,-.9,2.3,True),(-1.9,-1.8,2.9,True),(2.6,1.7,-.5,False),(3.4,.9,-.2,True)):
        duck(q,u,v,turn,drake)
    q=Spot(p,17.6,-87.,0.,0.,.95)
    for u,v,turn,drake in ((0.,0.,2.6,True),(1.1,.5,2.9,False),(.5,-1.2,2.2,True)):
        duck(q,u,v,turn,drake)
    p.draw('Mallards',0,0,0)
    p=Parts()
    for x,d,z,turn in ((-2.6,-44.,5.4,20),(6.8,-60.,4.6,160),(20.4,-80.,5.,200),(-19.,-8.,6.2,40),(12.6,-92.,4.2,15)):
        gull(p,x,d,z,radians(turn))
    p.draw('Gulls over the river',0,0,0)


boathouse_pier()
pontoon()
landing_stage()
on_the_bank()
on_the_river()
