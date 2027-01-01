"""Berlin from the Spree. Built by landscapes.py with city_kit street furniture."""
from math import hypot, radians
from random import Random
from civic import archivolt, lathe, rings, strollers, tricolour
from hillside import Batch, TreeSpan, aim_camera, color, foliage, key, moments

# Frame the dome, passing train and launch together. The camera looks north-east
# over Museum Island. The TV tower stands clear of the town hall clock.
distance, elevation = 294, 12.
angle = elevation*pi/180
aim_camera(xyz(0,-distance*cos(angle),.95+distance*sin(angle)),elevation)
import backdrop as bd
lens = bd.Lens()

# The church fronts the river at an angle. Its oxidised copper contrasts
# with gold on the lanterns and pale stone along the terraces.
ashlar = surface('Elbe sandstone','dfc8a3',.68,texture=('af9174',(5,4,5),.018))
reveal = surface('Sandstone reveal','a68264',.74,texture=('775b4d',(4,4,5),.017))
pale = surface('Pale stone','f2e3ca',.67,texture=('bea68d',(4,4,5),.012))
cornice = surface('Sandstone courses','ceb397',.72,texture=('9f816a',(4,4,9),.013))
copper = surface('Oxidised copper','5c9a87',.35,.46,('397768',(3,3,2.4),.008))
copper['bake_density'] = 1.38
verde = surface('Malachite','367664',.36,.47,('1e493e',(3,2.3,1.7),.015))
mint = surface('Pale copper','87ae91',.39,.32)
gold = surface('Gilding','ffca65',.25,.71)
brass = surface('Smoked bronze','765131',.38,.62)
dark = surface('Carved oak','49322a',.41,.09,('241b18',(8,8,1),.013))
leaded = surface('Lead cames','463a32',.54,.26)
glass = surface('Smoky glass','3c4952',.19,.38)
light = surface('Lamplight','ffad49',.42,glow=19.7)
amber = surface('Amber glass','ffad47',.33,.08,glow=1.51)
honey = surface('Nave glass','dd914e',.39,.16,glow=.84)
dim = surface('Dark stained glass','714236',.41,.26,glow=.41)
steel = surface('Stainless steel','d1d5df',.24,.81)
concrete = surface('Tower shaft','ebe1d4',.63,texture=('c0b8ae',(8,7,.91),.009))
ruby = surface('Marker lamp','ff4130',glow=5.4)
white = surface('Pearl white','fff9e8',.41,.21)
red = surface('Vermilion','e34b37',.34,.21)
pavement = surface('Spree promenade','b5a58f',.75,texture=('736b64',(3,3,1),.025))
bronze = surface('Railing','343435',.31,.54)
Z = Vector((0,0,1))
rng = Random(13123)


def v(x,d,z):
    return Vector((x,d,z))


def along(a):
    return v(cos(a),sin(a),0)


def radial(a):
    return v(sin(a),-cos(a),0)


def world(p):
    return xyz(*p)


class Details:
    """Batch the smaller parts in metres relative to a building footprint."""
    def __init__(self,x=0,d=0,z=0,rotation=0):
        self.p = v(x,d,z)
        self.rot = rotation
        self.vertices,self.polys,self.mats,self.ids = [],[],{},[]

    def at(self,u,t,z):
        return world(self.p+u*along(self.rot)-t*radial(self.rot)+z*Z)

    def add(self,points,faces,m):
        k = len(self.vertices)
        self.vertices.extend(points)
        self.polys.extend(tuple(i+k for i in f) for f in faces)
        self.ids.extend([self.mats.setdefault(m,len(self.mats))]*len(faces))

    def block(self,p,w,l,h,m,a=0):
        u,b,c = along(a)*(w*.5),-radial(a)*(l*.5),Z*(h*.5)
        self.add([p+i*u+j*b+k*c for k in (-1,1) for j in (-1,1) for i in (-1,1)],
                 [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m)

    def tube(self,p,q,r,m,tip=None,n=8):
        t = (q-p).normalized()
        u = t.orthogonal().normalized()
        side = t.cross(u)
        ring = [cos(i*2*pi/n)*u+sin(i*2*pi/n)*side for i in range(n)]
        points = [p+j*r for j in ring]+[q+j*(r if tip is None else tip) for j in ring]
        faces = [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
        self.add(points,faces+[tuple(reversed(range(n))),tuple(range(n,n*2))],m)

    def post(self,p,h,r,m,tip=None,n=8):
        self.tube(p,p+Z*h,r,m,tip,n)

    def profile(self,p,rings,m,n=16):
        vs = [p+Z*z+along(i*2*pi/n)*r for z,r in rings for i in range(n)]
        fs = [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
              for j in range(len(rings)-1) for i in range(n)]
        self.add(vs,fs+[tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))],m)

    def draw(self,name):
        ob = mesh(name,self.vertices,self.polys,list(self.mats),indices=self.ids)
        ob.location = world(self.p)
        ob.rotation_euler.z = self.rot-yaw
        self.vertices,self.polys,self.mats,self.ids = [],[],{},[]
        return ob


class Front:
    """Frame an elevation with u along the stone coursing and positive t facing out."""
    def __init__(self,parts,p,a=0):
        self.parts,self.p,self.a = parts,p,a
        self.u,self.t = along(a),radial(a)

    def pt(self,u,t,z):
        return self.p+self.u*u+self.t*t+Z*z

    def block(self,u,t,z,w,l,h,m):
        self.parts.block(self.pt(u,t,z),w,l,h,m,self.a)

    def arch(self,x,t,z,r,s,m,border=0,n=14):
        # A true arch ring surrounds the round head of the window.
        def curve(w,h):
            return [self.pt(x+(r+w)*cos(i*pi/n),t,z+(s+h)*sin(i*pi/n)) for i in range(n+1)]
        if border:
            a = curve(0,0)
            b = curve(border,border)
            self.parts.add(a+b,[(i,i+n+1,i+n+2,i+1) for i in range(n)],m)
        else:
            self.parts.add(curve(0,0),[tuple(range(n+1))],m)

    def window(self,x,z,w,h,m):
        r = w*.5
        head = h-r
        for j,trim_mat in enumerate((reveal,pale,leaded,m)):
            t = (.024+j*.04)*w
            width = (1.32-j*.108)*w
            self.block(x,t,z+head*.5,width,.047*w,head,trim_mat)
            self.arch(x,t+.026*w,z+head,width*.5,width*.5,trim_mat,n=9)
        self.block(x,.173*w,z+h*.46,.065*w,.048*w,h*.92,leaded)
        for dz in (head*.48,head):
            self.block(x,.171*w,z+dz,w,.043*w,.055*w,leaded)
        self.block(x,.12*w,z-.07*w,w*1.48,.22*w,.136*w,pale)
        self.block(x,.151*w,z+h+.091*w,w*.23,.116*w,.254*w,cornice)


def column_form(parts,p,r,h):
    # Plinth, tapered shaft, astragal and capital.
    parts.block(p+Z*h*.047,3.05*r,3.05*r,h*.094,cornice)
    parts.profile(p,[(h*z,r*w) for z,w in [
        (.09,1.44),(.115,1.48),(.138,1.18),(.165,1.19),(.184,1),(.812,.88),
        (.824,1.06),(.85,1),(.906,1.42),(.937,1.52),(.953,1.42)]],pale,12)
    parts.block(p+Z*h*.973,3.16*r,3.16*r,h*.054,cornice)
    if r>.083:
        # Vertical fluting, a bronze fillet and the four scrolls of the capital.
        for k in range(10):
            u = radial(k*pi*.2)*r
            parts.tube(p+u+Z*h*.192,p+u*.879+Z*h*.809,.061*r,cornice,n=4)
        parts.post(p+Z*h*.851,h*.018,1.12*r,brass,1.13*r,12)
        for i in range(4):
            q = p+radial((i+.5)*pi*.5)*1.49*r
            parts.post(q+Z*h*.882,h*.071,.361*r,cornice,.492*r,n=7)


def solid(parts,u,t,z,w,l,h,m,edge=.011):
    return box(parts.at(u,t,z),(w,l,h),m,edge,parts.rot-yaw)


def drum(parts,u,t,z,r,h,m,n=48,tip=None):
    return rod(parts.at(u,t,z),parts.at(u,t,z+h),r,m,tip,n)


def dome(parts,u,t,z,r,h,small=False):
    # Ribs meet the lantern on a shallow circular shoulder.
    def local(a,f,off=0):
        angle = 1.438*f
        radius = (r+off)*cos(angle)
        return v(u,t,z)+radial(a)*radius+Z*((h+off)*sin(angle))
    group('09  •  Cathedral silhouette')
    sections,steps = (4,8) if small else (8,13)
    for i in range(sections):
        def point(k,j):
            return parts.at(*local((i+k/8)*2*pi/sections,j/steps))
        grid_mesh('Copper vault',8,steps,point,copper)
    group('10  •  Raised copper seams')
    count = 12 if small else 24
    for i in range(count):
        a = 2*pi*i/count
        for j in range(steps):
            p = local(a,j/steps,.011)
            q = local(a,(j+1)/steps,.011)
            parts.tube(p,q,r*(.011 if i%3 else .017),mint if i%3 else verde,n=6)
        if not small and i%3==0:
            for pitch,size in ((.181,.168),(.49,.128)):
                p = local(a,pitch,.021)
                normal = (radial(a)*cos(1.438*pitch)+Z*sin(1.438*pitch)).normalized()
                parts.tube(p-normal*.071,p+normal*.074,size,verde,n=16)
                parts.tube(p+normal*.074,p+normal*.091,size*.88,mint,n=16)
                parts.tube(p+normal*.091,p+normal*.108,size*.731,brass,n=16)
                parts.tube(p+normal*.108,p+normal*.113,size*.58,glass,n=16)


def pinnacle(parts,p,h):
    parts.profile(p,[(z*h,r*h) for z,r in
                   [(0,.108),(.14,.075),(.18,.036),(.35,.078),(.44,.072),(.57,.027),(.96,.007)]],gold,8)


def chapel(parts,x,d):
    group('09  •  Cathedral belfries')
    solid(parts,x,d,3.941,1.37,1.37,1.924,ashlar)
    drum(parts,x,d,4.891,.827,.19,verde,24)
    dome(parts,x,d,5.061,.78,.831,True)
    p = v(x,d,0)
    for z,w,h,m in [(3.18,1.68,.17,pale),(3.29,1.48,.094,cornice),
                    (3.46,1.56,.092,reveal),(3.51,1.61,.067,pale),
                    (4.841,1.55,.111,pale),(4.941,1.69,.077,reveal),
                    (5.015,1.622,.057,brass)]:
        parts.block(p+Z*z,w,w,h,m)
    for i in range(4):
        a = pi*i/2
        f = Front(parts,p+radial(a)*.692,a)
        f.window(0,3.624,.59,1.037,dark)
        for k in range(6):
            f.block(0,.124,3.682+k*.124,.517,.036,.047,leaded)
        parts.tube(f.pt(0,.108,3.375),f.pt(0,.153,3.375),.081,brass,n=14)
        for sign in (-1,1):
            column_form(parts,f.pt(.469*sign,.075,3.55),.083,1.25)
        f.parts.add([f.pt(-.66,.16,4.781),f.pt(.66,.16,4.781),f.pt(0,.16,5.141)],[(0,1,2)],cornice)
        for sign in (-1,1):
            parts.tube(f.pt(sign*.662,.172,4.791),f.pt(0,.172,5.151),.034,pale)
        pinnacle(parts,f.pt(.71,.03,4.971),.478)
    parts.post(p+Z*5.871,.081,.114,verde)
    pinnacle(parts,p+Z*5.93,.427)


def baldachin(parts,f):
    # An open copper canopy above the central bay, with a narrow lantern.
    p = f.pt(0,.014,3.414)
    parts.post(p,.141,.47,verde,n=16)
    parts.post(p+Z*.141,.507,.231,glass,n=12)
    for j in range(8):
        t = j*pi/4
        q = p+radial(t)*.359+Z*.119
        parts.post(q,.538,.041,mint,n=8)
        parts.post(q+Z*.452,.089,.058,gold,n=8)
    parts.profile(p,[(.634,.471),(.677,.499),(.726,.441),(.936,.364),
                     (1.054,.204),(1.11,.073)],copper,16)
    pinnacle(parts,p+Z*1.098,.391)
    for j in (-1,1):
        for k in range(3):
            q = f.pt(j*(.621+.348*k),.161,3.457)
            parts.post(q,.116,.111,verde,n=8)
            parts.post(q+Z*.114,.298-k*.041,.079,mint,.042,n=8)
        q = f.pt(j*1.535,.187,3.444)
        parts.post(q,.177,.126,verde,n=8)
        pinnacle(parts,q+Z*.167,.497)


def musician(parts,a):
    """A bronze angel on a projecting console, with folded wings and a flared trumpet."""
    f = Front(parts,radial(a)*2.728+Z*5.925,a)
    p = f.pt
    f.block(0,-.022,-.064,.381,.397,.219,cornice)
    f.block(0,.014,.045,.442,.458,.063,pale)
    parts.profile(p(0,0,.061),[(0,.159),(.06,.145),(.14,.153),(.369,.093),
                               (.428,.083),(.56,.133),(.636,.055)],verde,9)
    parts.profile(p(0,.019,.659),[(0,.051),(.07,.087),(.14,.075),(.18,.033)],mint,8)
    for s in (-1,1):
        # A scalloped trailing edge, brightest where the two outer feathers catch the sun.
        for j in range(4):
            root = p(.061*s,-.045,.529-j*.03)
            tip = p((.295-.019*j)*s,-.298,.974-.166*j)
            parts.tube(root,tip,.071,mint if j==0 else verde,.015,n=5)
        parts.tube(p(.103*s,0,.591),p(.129*s,.165,.493),.052,verde,.035,n=6)
        parts.tube(p(.129*s,.165,.493),p(.027*s,.236,.71),.034,mint,n=5)
    parts.tube(p(0,.056,.714),p(0,.409,.832),.022,brass,.034,n=6)
    parts.tube(p(0,.386,.824),p(0,.551,.876),.026,gold,.106,n=9)
    parts.tube(p(0,.552,.876),p(0,.566,.881),.081,brass,n=8)


def cathedral():
    church = Details(.63,-7.06,.17,-.204)
    group('09  •  Berliner Dom')
    solid(church,0,0,1.61,8.74,6.01,3.11,ashlar,.024)
    solid(church,0,-3.23,1.55,3.47,1.12,3.17,cornice,.014)
    for sign in (-1,1):
        solid(church,sign*3.54,-2.52,1.59,1.814,1.82,3.15,ashlar)
    drum(church,0,0,3.15,2.53,2.71,ashlar,32)
    drum(church,0,0,5.73,2.69,.24,verde)
    dome(church,0,0,5.92,2.59,2.53)
    for x in (-3.49,3.49):
        for d in (-2.48,2.21):
            chapel(church,x,d)
    group('10  •  Stonework and tracery')
    for z,r,h,m in [(3.18,2.677,.15,reveal),(3.39,2.67,.12,pale),(3.56,2.62,.078,cornice),
                    (5.19,2.61,.09,reveal),(5.3,2.69,.121,pale),(5.54,2.621,.13,cornice),
                    (5.71,2.69,.09,reveal),(5.853,2.735,.117,verde),(5.963,2.646,.061,mint),
                    (6.059,2.634,.038,brass)]:
        drum(church,0,0,z,r,h,m,64)
    for j in range(16):
        a = j*pi/8
        f = Front(church,radial(a)*2.519,a)
        f.window(0,3.745,.544,1.27,(honey,dim,amber,dim)[j%4])
        column_form(church,radial(a+pi/16)*2.584+Z*3.45,.105,1.81)
        for k in range(4):
            angle = a+(k-1.5)*pi/32
            church.post(radial(angle)*2.62+Z*5.391,.238,.037,pale)
            church.block(radial(angle)*2.625+Z*5.666,.106,.093,.128,pale,angle)
        if j%2==1:
            musician(church,a)

    # The gilded cupola and cross.
    church.profile(v(0,0,8.285),[(0,.41),(.14,.515),(.236,.525),(.276,.367)],verde,32)
    church.post(v(0,0,8.55),.58,.307,glass,n=16)
    for i in range(8):
        p = radial(i*pi/4)*.384+Z*8.53
        church.post(p,.613,.048,mint,n=7)
        church.post(p+Z*.517,.092,.066,gold,n=7)
    church.profile(v(0,0,9.12),[(0,.45),(.07,.47),(.17,.359),(.259,.22),(.46,.096),(.61,.047)],gold,24)
    church.post(Z*9.66,.67,.047,gold)
    church.block(Z*10.142,.413,.079,.079,gold)
    ball(church.at(0,0,9.75),(.103,.103,.11),gold)
    ball(church.at(0,0,10.142),(.078,.076,.078),gold)

    for h,w,mat in [(.18,.267,reveal),(.367,.078,pale),(1,.075,cornice),(2.583,.095,cornice),
                    (2.724,.072,pale),(2.987,.182,reveal),(3.1135,.071,pale),(3.19,.082,cornice)]:
        church.block(v(0,0,h),9.02,6.28,w,mat)
        # The bays stand 4 mm higher, so that their cornices do not lie in one plane with the nave's.
        church.block(v(0,-3.24,h+.004),3.68,1.268,w,mat)
        for sign in (-1,1):
            church.block(v(sign*3.54,-2.51,h+.004),1.96,2.016,w,mat)
    for side in (-1,1):
        f = Front(church,v(4.37*side,0,0),side*pi/2)
        for j in range(4):
            f.window(-1.96+j*1.19,1.17,.655,1.21,honey if j==2 else dim)
        for j in range(5):
            column_form(church,f.pt(-2.52+1.179*j,.135,1.01),.089,1.72)
        wing = Front(church,v(side*3.54,-3.431,0))
        wing.window(0,1.255,.551,1.069,honey)
        wing.block(0,.118,.641,.536,.103,.701,dark)
        wing.block(0,.169,.633,.043,.029,.643,brass)
        for u in (-.154,.154):
            wing.block(u,.187,.627,.174,.034,.446,leaded)
            wing.block(u,.201,.617,.117,.026,.361,dark)
        for sign in (-1,1):
            column_form(church,wing.pt(sign*.61,.154,1.01),.091,1.67)
            wing.block(sign*.379,.124,.611,.147,.196,.758,cornice)
            church.tube(wing.pt(sign*.46,.152,2.24),wing.pt(0,.153,2.493),.043,pale)
        wing.block(0,.164,1.083,1.03,.36,.126,pale)
        f = Front(church,v(side*2.148,-3.009,0))
        f.window(0,1.16,.46,1.24,dim)
        for z in (.47,.69):
            f.block(0,.101,z,.45,.15,.162,dark)
    f = Front(church,v(0,-3.798,0))
    f.block(0,.028,1.01,1.77,.25,1.73,reveal)
    f.arch(0,.16,1.74,.886,.717,honey)
    f.arch(0,.19,1.74,.887,.721,pale,.15,24)
    f.arch(0,.202,1.74,.81,.657,brass,.069,24)
    f.arch(0,.218,1.74,.927,.751,reveal,.043,24)
    f.block(0,.211,1.04,1.49,.216,1.49,dark)
    for j in range(4):
        u = (j-1.5)*.361
        f.block(u,.346,1.01,.061,.087,1.49,brass)
        if j<3:
            f.block(u+.18,.324,1.18,.247,.058,.493,dim)
            f.block(u+.18,.35,1.58,.24,.051,.151,amber)
            f.block(u+.18,.357,.611,.274,.051,.439,brass)
            f.block(u+.18,.384,.611,.203,.026,.354,dark)
            f.block(u+.211,.357,1.19,.027,.016,.497,brass)
    for j in range(9):
        a = j*pi/8
        church.tube(f.pt(0,.21,1.74),f.pt(.79*cos(a),.211,1.74+.64*sin(a)),.018,brass)
        church.tube(f.pt(.861*cos(a),.235,1.74+.72*sin(a)),
                    f.pt(1.011*cos(a),.235,1.74+.844*sin(a)),.038,cornice,n=6)
    church.tube(f.pt(0,.21,2.513),f.pt(0,.28,2.513),.119,gold,n=16)
    for u in (-1.47,-1.14,1.14,1.47):
        column_form(church,f.pt(u,.26,.27),.109,2.34)
    f.block(0,.216,2.672,3.61,.44,.172,pale)
    f.block(0,.16,2.831,3.47,.327,.143,cornice)
    for i in range(21):
        f.block(.157*(i-10),.34,2.856,.086,.093,.104,pale)
    f.block(0,.194,3.029,3.82,.46,.123,pale)
    for j in range(17):
        church.post(f.pt((j-8)*.19,.16,3.09),.332,.046,pale)
    f.block(0,.16,3.401,3.35,.226,.085,pale)
    # Gilded rosettes in the spandrels above the door.
    for side in (-1,1):
        p = f.pt(side*.836,.253,2.327)
        church.tube(p,p+f.t*.059,.156,verde,n=12)
        church.tube(p+f.t*.056,p+f.t*.09,.091,gold,n=9)
        for j in range(8):
            t = j*pi/4
            q = p+f.t*.071+(f.u*cos(t)+Z*sin(t))*.127
            church.tube(q,q+f.t*.033,.025,mint,n=4)
    baldachin(church,f)
    for i in range(7):
        f.block(0,.81-.113*i,.027+.033*i,3.775-.082*i,1.78-.23*i,.058,pale)
    for sign in (-1,1):
        f.block(sign*1.83,.721,.257,.267,1.47,.467,cornice)
        f.block(sign*1.83,.721,.493,.316,1.51,.082,pale)
        q = f.pt(sign*1.821,.441,.541)
        church.profile(q,[(0,.127),(.184,.098),(.251,.153),(.312,.114),(.521,.047)],verde,12)
        church.post(q+Z*.517,.112,.061,gold,.077,n=10)
        pinnacle(church,f.pt(sign*1.94,.18,3.17),.81)
        for j in range(3):
            post = f.pt(sign*1.821,.83+j*.271,.526)
            church.post(post,.266,.033,brass,n=6)
            church.profile(post+Z*.253,[(0,.032),(.057,.067),(.169,.056)],light,6)
            church.post(post+Z*.419,.083,.08,verde,.012,n=6)
    church.draw('Museum Island • sandstone carving')

    for u in (-3.46,-1.43,1.43,3.46):
        p = church.at(u,-4.27,.48)
        lamp('Facade wash',p,23,.83,'ffb05f',church.at(u,-3,2.93))
    for a in (0,-pi*.29,pi*.29,pi*.62):
        p = radial(a)
        lamp('Cupola wash',church.at(p.x*3.21,p.y*3.21,3.32),32,1.09,'ffc780',
             church.at(p.x*2.14,p.y*2.14,6.68))
    for u in (-3.49,3.49):
        lamp('Turret wash',church.at(u,-3.86,3.26),14,.47,'ffb477',church.at(u,-2.96,4.64))
    lamp('Lantern',church.at(0,-.87,8.76),12.13,.226,'ffbb63')
    lamp('Dome wash',church.at(-3.06,-3.44,7.36),51,2.46,'ffe3b9',church.at(-.76,-1.99,7.15))
    lamp('Portal',church.at(0,-4.47,1.38),4,.35,'ffad56')


def fernsehturm(x,d):
    """At 368 m it is almost four times as tall as the cathedral."""
    group('09  •  Fernsehturm')
    tower = Details()
    height,r = 18.4,1.
    sphere_z = .585*height
    top = .69*height
    shaft = [(0,1.),(.32,.77),(.95,.59),(2.,.48),(4.,.415),(7.,.35),(sphere_z,.29)]
    tower.profile(v(0,0,0),shaft,concrete,32)
    tower.profile(v(0,0,0),[(sphere_z,.3),(sphere_z+1.02,.28),(top,.21)],concrete,24)
    # Folded roofs spread from the foot over the two storeys of the pavilion.
    tower.post(Z*.02,.34,2.05,glass,n=12)
    for k in range(12):
        a = k*pi/6
        out = 2.75 if k%2 else 1.75
        tower.add([radial(a-pi/12)*1.5+Z*.36,radial(a)*out+Z*(.5 if k%2 else .3),
                   radial(a+pi/12)*1.5+Z*.36,radial(a)*.6+Z*.78],[(0,1,3),(1,2,3)],white)
    group('10  •  Facets and observation deck')
    tower.profile(Z*sphere_z,[(r*sin(j*pi/18),max(.02,r*cos(j*pi/18))) for j in range(-9,10)],steel,28)
    silver = [surface('Reflector '+tone,tone,.27,.81) for tone in
              ('c8cad2','d7dbde','e7ecf6','aaafbc','b4bbc8')]
    # Glints from the pyramidal, faceted metal cladding.
    def facet(i,j,offset=.004):
        a,t = i*pi/22,j*pi/22-pi/2
        return v(cos(a)*cos(t)*(r+offset),sin(a)*cos(t)*(r+offset),sphere_z+sin(t)*(r+offset))
    for j in range(1,21):
        if 9<=j<=10:
            continue
        for i in range(44):
            pts = [facet(i,j),facet(i+1,j),facet(i+1,j+1),facet(i,j+1),facet(i+.5,j+.5,.011)]
            tower.add(pts,[(n,(n+1)%4,4) for n in range(4)],rng.choice(silver))
    for index in range(39):
        a = 2*pi*index/39
        tower.block(radial(a)*1.018+Z*(sphere_z-.1),.135,.026,.14,rng.choice([amber,honey,dim]),a)
    for z,radius,m in [(sphere_z-.2,1.02,steel),(sphere_z+.01,1.025,steel),(sphere_z+1.02,.36,concrete),
                       (sphere_z+1.14,.39,steel),(sphere_z+1.3,.34,steel),(top-.05,.29,concrete)]:
        tower.post(Z*z,.05,radius,m,n=24)
    for j in range(11):
        step = (height-top)/11
        radius = .145-.095*j/11
        tower.post(Z*(top+j*step),step,radius,red if j%2==0 else white,radius-.008,n=12)
    tower.post(Z*height,.11,.055,ruby,n=8)
    for z,radius in ((top+.42*(height-top),.16),(top,.27),(sphere_z-1.02,.33)):
        for k in range(6):
            tower.block(radial(k*pi/3+.26)*radius+Z*z,.055,.055,.075,ruby)
    z = town.ground(x,d)
    settle(tower,x,d,.256,name='Fernsehturm • stainless tiles',haze=.1)
    for sign in (-1,1):
        lamp('Tower shaft',xyz(x+2.1*sign,d-3.2,z+4.2),75,2.,'ffcd96',xyz(x+.1*sign,d,z+8.6))
    lamp('Sphere wash',xyz(x-1.7,d-3.1,z+sphere_z-.9),46,1.9,'fff2cb',xyz(x-.3,d-.6,z+sphere_z+.1))


river = -1.62

# Left-bank promenade. Measure all details along the same river edge so
# paving, planting and railings stay together when the camera moves.
quay_angle = atan2(-38.5,12.6)
quay_length = sqrt(38.5**2+12.6**2)


def promenade(u,inset=0):
    return (-12.64+u*cos(quay_angle)+inset*sin(quay_angle),
            -31.7+u*sin(quay_angle)-inset*cos(quay_angle))


# The river turns away from the landing, continuing past the lowest
# portrait ray. Keep paving and lights aligned with the return wall.
turn_start = promenade(quay_length)
turn_end = (-11.84, -132)
turn_angle = atan2(turn_end[1]-turn_start[1],turn_end[0]-turn_start[0])
landing_angle = atan2(-43.85,18.11)


def riverside(u,inset=0):
    return (turn_start[0]+u*cos(turn_angle)+inset*sin(turn_angle),
            turn_start[1]+u*sin(turn_angle)-inset*cos(turn_angle))


train_yellow = surface('Transit yellow','ffbd19',.34,.11,glow=.146)
railglass = surface('Carriage glass','263c52',.18,.42,glow=.348)
transit = [surface('Train • '+tone,tone,.23,.38,glow=glow)
           for tone,glow in [('6d583d',.77),('bd8043',1.14),('9f5e32',.71),('504035',.44)]]
tyre = surface('Underframe','21252c',.61,.34)
headlight = surface('Running lights','fff4ce',glow=6.9)
stripe = surface('Marine blue','344b72',.32,.37)
wash = surface('Wake','dce9e7',.26,.12,('77a2b6',(4,7,1),.025),.117)


def embankment(points,n,level=.136,m=pavement,first=0):
    """Stone-faced waterfront. The edges from first to n stand at the river."""
    count = len(points)
    vs = [xyz(x,d,z) for z in (level,river-.44) for x,d in points]
    fs = [tuple(range(count)),tuple(reversed(range(count,count*2)))]
    for i in range(count):
        j = (i+1)%count
        fs.append((i,i+count,j+count,j))
    if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1]))<0:
        fs = [tuple(reversed(f)) for f in fs]
    mesh('Wharf',vs,fs,m)
    for i,(a,b) in enumerate(zip(points[first:n],points[first+1:])):
        # Larger courses on the near promenade keep the long wall lightweight.
        depth = .37 if a[0]>0 and a[1]<-23 else .536
        # Copings that meet at a corner lie 2 mm apart.
        city_quay(*a,*b,level+.059+i%2*.002,h=level-river+.35,depth=depth)


def railing(x1,d1,x2,d2,z,h,pickets=False):
    """The iron rail of the quays. Its posts stay plain, turned rings would be lost from here."""
    length = hypot(x2-x1,d2-d1)
    b = city_parts()
    count = max(1,round(length/(h*2.31)))
    for i in range(count+1):
        x = i*length/count
        b.block(x,0,.084*h,.148*h,.148*h,.168*h,'iron')
        b.vertical(x,0,.123*h,.98*h,.058*h,'iron',.045*h,6)
        b.vertical(x,0,.98*h,1.09*h,.078*h,'iron',.03*h,6)
    for t,r in ((.94,.035),(.434,.022),(.115,.016))[:3 if pickets else 2]:
        b.tube((0,0,h*t),(length,0,h*t),r*h,'iron',n=6)
    if pickets:
        n,r = round(length/(.186*h)),.012*h
        for j in range(1,n):
            x = j*length/n
            b.add([(x+i,k,q) for q in (.121*h,.949*h) for i,k in ((-r,-r),(r,-r),(r,r),(-r,r))],
                  [(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],'iron')
    b.draw('Town • quay railing',x1,d1,z,atan2(d2-d1,x2-x1))


def current():
    """The swell of water(), on a grid that runs from quay to quay."""
    wet_stone(river)
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .042
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .105
    near,far,nx,nd = -134.,-13.,112,672
    def bank(a,b,d):
        return a[0]+(b[0]-a[0])*(d-a[1])/(b[1]-a[1])
    def left(d):
        if d > -31.7:
            return -13.4
        return (bank((-12.64,-31.7),turn_start,d) if d > turn_start[1] else bank(turn_start,turn_end,d))-.8
    def right(d):
        # Past the landing stage the river opens to the edge of the widest view, from the far tab.
        opening = min(1.,max(0.,(-70.-d)/6.2))
        return max(7.,bank((4.69,-32.8),(22.8,-76.65),max(d,-70.))+.8)*(1-opening)+(37.6+.055*min(0.,d+76.))*opening
    def wave(i,j):
        d = near+(far-near)*j/nd
        a = left(d)
        x = a+(right(d)-a)*i/nx
        shear = .54*cos(x*.68+d*.33)+.42*sin(.51*x-.43*d)
        gust = .68+.19*sin(.72*x+.6*d)+.13*sin(.33*x-.78*d)
        z = .023*sin(.39*x+1.64*d+shear)+.012*sin(1.17*x-2.36*d+.81*sin(.48*d))
        z += gust*(.008*sin(1.03*x+6.95*d+2*shear)+.0045*sin(2.41*x-10.7*d+cos(x*2)+shear))
        return xyz(x,d,river+z)
    grid_mesh('Inlet',nx,nd,wave,'Fjord')


def spree():
    group('12  •  Spree banks')
    current()
    # The bridge spans a narrow reach between tree-lined embankments, then
    # the channel widens again towards the promenade and landing stage.
    embankment([(-43,-14.33),(-10.6,-14.4),(-6,-14.41),(4.68,-16.1),(5.9,-16.44),(43,-26.83),(43,1),(-43,1)],
               4,first=1)
    embankment([(-12.64,-31.7),(-10.2,-21.9),(-10.2,-13.8),
                (-44,-13.8),(-44,-31.7)],2,.14)
    embankment([(6.33,-23.65),(3.11,-27.27),(4.69,-32.8),(22.8,-76.65),(36,-76.65),
                (46,-76.65),(46,-16),(5.37,-15.74),(5.37,-21.91)],4,.14)
    embankment([promenade(0),turn_start,turn_end,(-44,-132),(-44,-31.7)],2,.14)
    # End the handrails at the viaduct, clear of the sleepers and wheels.
    for a,b in [((-10.2,-14.38),(-6,-14.41)),((-6,-14.41),(4.68,-16.1)),
                ((-12.64,-31.7),(-10.637,-23.653)),
                ((4.822,-25.345),(3.11,-27.27)),((3.11,-27.27),(4.69,-32.8)),
                ((4.69,-32.8),(22.8,-76.65))]:
        railing(*a,*b,.19,.334)
    railing(*promenade(0),*promenade(quay_length),.19,.449,True)
    railing(*turn_start,*turn_end,.19,.449,True)


rail_offset, rail_top = .354, .5125


def carriage(parts,x,index):
    # Small panels, weather seals, paired doors and the fan housings on a zinc roof.
    body = 3.52
    solid(parts,x,0,1.187,body,1.01,.981,train_yellow,.102)
    solid(parts,x,0,1.666,body-.042,.978,.177,steel,.081)
    parts.block(v(x,0,.671),body-.078,.93,.17,tyre)
    # Each axle spans both rails. Keep the tread exactly on the rail head
    # even when the train leaves the bridge at either end of its run.
    radius = .126
    for dx in (-1.36,-.94,.94,1.36):
        middle = v(x+dx,0,rail_top+radius)
        parts.tube(middle-v(0,rail_offset,0),middle+v(0,rail_offset,0),.044,steel,n=8)
        for side in (-1,1):
            p = middle+v(0,side*(rail_offset+.062),0)
            parts.tube(p-v(0,side*.124,0),p,radius,tyre,n=12)
            parts.tube(p,p+v(0,side*.028,0),.079,steel,n=10)
    for side in (-1,1):
        f = Front(parts,v(x,-.507*side,0),0 if side==1 else pi)
        f.block(0,.009,.784,body-.073,.034,.065,bronze)
        f.block(0,.009,1.599,body-.143,.027,.031,white)
        for dx in (-1.29,.67):
            f.block(dx,.019,1.15,.534,.029,.864,tyre)
            f.block(dx,.034,1.15,.491,.021,.808,train_yellow)
            f.block(dx,.047,1.15,.017,.017,.812,bronze)
            for offset in (-.113,.113):
                f.block(dx+offset,.053,1.35,.155,.017,.34,railglass)
        for u in (-.737,-.285,.167,1.294):
            f.block(u,.023,1.318,.409,.047,.426,tyre)
            f.block(u,.051,1.327,.352,.016,.353,rng.choice(transit))
            f.block(u,.069,1.417,.346,.016,.025,railglass)
            f.block(u+.068,.063,1.282,.018,.017,.25,railglass)
            f.block(u,.069,1.173,.351,.021,.059,railglass)
            f.block(u,.071,1.492,.331,.017,.023,honey)
        end = Front(parts,v(x+side*body*.5,0,0),side*pi/2)
        end.block(0,.012,1.34,.851,.034,.47,tyre)
        for u in (-.21,.21):
            end.block(u,.034,1.334,.341,.022,.372,railglass)
            end.block(u,.049,.979,.105,.049,.077,headlight if index==0 and side==-1 else ruby)
        parts.block(v(x+.76*side,0,1.781),.62,.71,.062,steel)
        for j in range(6):
            parts.block(v(x+.76*side+(j-2.5)*.08,0,1.82),.037,.53,.027,tyre)
    if index>0:
        parts.block(v(x-1.818,0,1.15),.168,.746,.79,tyre)


def bridge():
    group('09  •  Railway viaduct')
    b = Details(0,-23.61,0,-.109)
    solid(b,0,0,.293,109.4,2.17,.226,cornice,.025)
    piers = (-18.35,-13,-7.63,1.54,8.12,13.11,18.35)
    for x in piers:
        solid(b,x,0,-.677,.822,2.36,1.901,reveal)
        solid(b,x,0,-1.451,1.129,2.646,.816,cornice)
        solid(b,x,0,-1.03,1.049,2.476,.174,pale)
    for sign in (-1,1):
        solid(b,sign*36.46,0,-.551,36.37,2.166,1.54,stone)
        # Both ends continue into covered sections beyond the widest
        # composition. The entire train fits inside when its route loops.
        for side in (-1,1):
            solid(b,sign*39.96,side*.93,1.31,29.22,.28,1.84,stone)
            solid(b,sign*25.42,side*.93,1.31,.36,.39,1.84,pale)
        solid(b,sign*39.96,0,2.34,29.24,2.32,.24,cornice)
        solid(b,sign*54.5,0,1.31,.31,2.16,1.84,stone)
    # Shared vertices along the arch keep the exposed spans in the mobile mesh.
    span_body = Details(*b.p,b.rot)
    for i,(left,right) in enumerate(zip(piers,piers[1:])):
        middle = (left+right)*.5
        span = (right-left)*.5-.313
        rise = min(1.35,span*.47)
        spring = .016-rise
        bays = round(span*5)*2+1
        def arc(theta,t,extra=0):
            return v(middle+(span+extra)*cos(theta),t,spring+(rise+extra)*sin(theta))
        def top(p):
            return v(p.x,p.y,.251)
        for start in range(0,bays,34):
            vs,fs = [],[]
            for j in range(start,min(bays,start+34)+1):
                p,q = arc(j*pi/bays,-1.013),arc(j*pi/bays,1.013)
                k = len(vs)
                vs.extend([p,q,top(p),top(q)])
                if k:
                    fs.extend([(k-4,k,k+1,k-3),(k-4,k-2,k+2,k),(k-3,k+1,k+3,k-1)])
            span_body.add(vs,fs,reveal)
            span_body.draw('Arch • intrados')
        for j in range(bays):
            a,c = j*pi/bays,(j+1)*pi/bays
            # Pale voussoirs stand proud of the darker intrados.
            height = .269 if j==bays//2 else .156
            tiles = [arc(a+.003,-1.052),arc(c-.003,-1.052),arc(c-.003,-1.052,height),arc(a+.003,-1.052,height)]
            b.add(tiles,[(0,3,2,1)],pale if j==bays//2 else rng.choice([cornice,ashlar,ashlar]))
        if i in (1,2,3):
            for side in (-1,1):
                x = middle+side*span*.67
                lamp('Arch lantern',b.at(x,-.41,spring+.374),16,.39,'ff912f',b.at(x,-.18,spring+1.36))

    group('10  •  Arch details')
    for j in range(399):
        b.block(v((j-199)*.275,0,.434),.111,1.19,.066,dark)
    for side in (-1,1):
        b.block(v(0,side*rail_offset,rail_top-.0305),109.4,.049,.061,steel)
        b.block(v(0,side*1.039,.398),50.8,.195,.069,pale)
        b.block(v(0,side*1.095,.204),50.8,.102,.063,pale)
        start,end = b.p+along(b.rot)*-25.32-radial(b.rot)*side, b.p+along(b.rot)*25.32-radial(b.rot)*side
        railing(start.x,start.y,end.x,end.y,.428,.326,side<0)
    for x in piers:
        b.block(v(x,-1.031,.446),.416,.338,.54,cornice)
        b.block(v(x,-1.031,.703),.469,.388,.121,pale)
        q = b.p+along(b.rot)*x+radial(b.rot)*1.031
        if -17<x<1.6:
            streetlamp(q.x,q.y,.757,1.06)
        if -9<x<2:
            b.block(v(x,-1.242,-.353),.297,.136,.539,reveal)
            b.block(v(x,-1.339,-.321),.197,.093,.291,light)
            b.block(v(x,-1.352,-.154),.314,.147,.052,bronze)
            b.block(v(x,-1.352,-.488),.314,.147,.052,bronze)
            lamp('Bridge pier',b.at(x,-1.582,-.36),18,.174,'ff932b')
            for j in range(4):
                b.block(v(x,-1.192,-.832+.226*j),.821,.047,.024,cornice)
            for side in (-1,1):
                b.block(v(x+side*.332,-1.198,-.377),.084,.098,1.091,cornice)
    for x in (-5.37,-2.74):
        b.block(v(x,-1.073,.172),.181,.174,.241,bronze)
        b.block(v(x,-1.179,.162),.098,.063,.135,light)
        lamp('Pendent light',b.at(x,-1.305,.168),4.03,.129,'ffb453')
    b.draw('Bridge • masonry and rails')
    rest = 6.85
    # Bevelled body shells are individual objects, while the windows and
    # running gear share a batch. All of them ride on the same bogies.
    before_train = set(sc.objects)
    for j in range(4):
        carriage(b,rest+3.633*(j-1.5),j)
    b.draw('Yellow electric train')
    for ob in set(sc.objects)-before_train:
        ob['actor'] = True
    for key,x in [('start',46.3),('center',rest),('end',-46.3)]:
        sc['actor_'+key] = tuple(b.at(x,0,.51))
    sc['actor_seconds'] = 27.


def launch():
    group('10  •  River tour')
    boat = Details(-.91,-29.35,river,-.614)
    scale = .725
    # The flared bow, blue rubbing strakes and an open afterdeck.
    hull = [(-3.71,.706),(-3.604,.9),(-3.37,.976),(2.1,.976),(2.63,.864),
            (3.161,.647),(3.57,.326),(3.73,0)]
    line = hull+[(x,-y) for x,y in reversed(hull[:-1])]
    count = len(line)
    decks = [(-.34,.743,stripe),(.031,.869,stripe),(.16,.964,white),(.532,1,stripe),
             (.598,1.018,white),(.686,1,dark)]
    for (z,s,m),(h,t,_) in zip(decks,decks[1:]):
        vs = [v(x*radius,y*radius,k) for radius,k in [(s,z),(t,h)] for x,y in line]
        boat.add(vs,[(j,(j+1)%count,(j+1)%count+count,j+count) for j in range(count)],m)
    boat.add([v(x,y,.684) for x,y in line],[tuple(reversed(range(count)))],wood)
    for x,z,w,l,h,m,r in [(.31,.822,4.95,1.63,.359,white,.087),
                            (.31,1.144,4.814,1.57,.478,railglass,.067),
                            (.25,1.45,5.14,1.784,.148,white,.093)]:
        solid(boat,x*scale,0,z*scale,w*scale,l*scale,h*scale,m,r*scale)
    for sign in (-1,1):
        f = Front(boat,v(.31,-sign*.793,0),0 if sign==1 else pi)
        for j in range(9):
            dx = (j-4)*.519
            f.block(dx,.006,1.18,.437,.042,.357,(honey,amber,dim,honey,amber)[j%5])
            f.block(dx+.122,.031,1.175,.021,.027,.362,brass)
            f.block(dx,.036,1.338,.454,.023,.033,white)
            f.block(dx,.039,1.282,.446,.024,.04,leaded)
        for j in range(8):
            p = v(-3.37+j*.762,sign*.94,.684)
            boat.post(p,.364,.021,steel,n=6)
        boat.tube(v(-3.37,sign*.94,1.048),v(1.97,sign*.94,1.048),.025,steel)
        for j in range(3):
            boat.block(v(-3.01+.366*j,sign*.433,.79),.181,.69,.144,wood)
        for j in range(4):
            boat.block(v(-1.86+1.08*j,sign*.51,1.583),.881,.56,.112,slate)
            for k in (-1,1):
                boat.block(v(-1.86+1.08*j+.183*k,sign*.51,1.644),.017,.562,.017,steel)
        boat.tube(v(-2.23,.767*sign,1.624),v(2.58,.767*sign,1.624),.023,steel)
        for x in (-2.13,.25,2.44):
            boat.post(v(x,.767*sign,1.5),.134,.019,steel)
        q = v(2.743,.326*sign,1.21)
        boat.block(q,.078,.542,.31,glass)
        boat.block(q+v(.039,0,.0),.024,.043,.327,white)
        boat.block(q+v(.01,0,.166),.112,.64,.049,steel)
        boat.block(q-Z*.463,.174,.226,.068,headlight)
        prev = v(1.97,.94*sign,1.048)
        for x,y in hull[4:]:
            top = v(.97*x,.949*y*sign,1.04)
            boat.tube(prev,top,.017,steel)
            boat.post(top-Z*.376,.377,.018,steel)
            prev = top
        for x in (-2.34,1.71):
            boat.profile(v(x,sign*.973,.327),[(0,.032),(.069,.071),(.251,.068),(.31,.021)],stripe,8)
        # The orange ring at the afterdeck reads as a small accent on white paint.
        p = v(-2.461,.962*sign,.942)
        for i in range(16):
            a,t = i*pi/8,(i+1)*pi/8
            boat.tube(p+v(cos(a),0,sin(a))*.145,p+v(cos(t),0,sin(t))*.145,.046,
                      white if i%4==0 else red)
    for x in (-2.06,1.93):
        lamp('Tour boat',boat.at(x*scale,-1.041*scale,.71*scale),3,.192,'ffc17a')
    boat.post(v(-1.77,0,1.57),.753,.033,white)
    boat.block(v(-1.77,0,2.19),.068,.58,.042,steel)
    boat.post(v(-1.77,0,2.31),.13,.045,headlight)
    boat.draw('Launch • wheelhouse').scale = (scale,)*3
    seeds = Random(351)
    for sign in (-1,1):
        for j in range(4):
            line = []
            for i in range(32):
                t = i/31
                w = .169+1.023*(1-exp(-14*t))+t*(1.178+.271*j)+.052*sin(i*1.17+j)
                line.append(v(3.696-t*11.35,sign*w,.038+.017*sin(i*.761+j)))
            for i,(a,b) in enumerate(zip(line,line[1:])):
                if seeds.random()<.12+.016*i:
                    continue
                boat.tube(a,b,.041-.0009*i,wash,.016,n=5)
                p = a.lerp(b,seeds.random())+v(-.043,sign*.081,.007)
                boat.tube(p,p+v(-.138,sign*.059,.01),.024,wash,.011,n=5)
    boat.draw('Launch • bow wave').scale = (scale,)*3


slate = city_material('slate')
zinc = city_material('zinc')
stone = city_material('stone')
joinery = city_material('joinery')
metal = surface('Berlin • aluminium','dadcdf',.38,.52)


def settle(b,x,d,turn=0.,**look):
    """Stand a batch of details on the receding ground, in the air of its distance."""
    parts = city_parts()
    parts.vs,parts.fs,parts.ids,parts.slots = [tuple(p) for p in b.vertices],b.polys,b.ids,b.mats
    return town.put(parts,x,d,turn,**look)


def rathaus(x,d,turn):
    """The brick city hall and its square Italianate clock tower."""
    brick = surface('Berlin • Rathaus','c96a51',.68,texture=('803b31',(5,5,13),.013))
    tile = city_material('tile')
    plaster = city_material('sandstone')
    b = Details()
    group('09  •  Rotes Rathaus')
    b.block(Z*1.13,6.83,2.91,3.16,brick)
    for side in (-1,1):
        b.block(v(side*3.02,-.09,1.2),.92,3.08,3.3,brick)
    b.block(v(0,-.914,4.1),1.456,1.456,4.3,brick)
    group('10  •  Rathaus clock')
    for z,w,l,h,m in [(.96,6.93,3.01,.07,plaster),(1.84,6.93,3.01,.06,plaster),(2.751,6.981,3.066,.091,plaster),
                      (2.832,6.874,3.041,.104,tile),(2.926,6.751,2.98,.087,zinc)]:
        b.block(Z*z,w,l,h,m)
    for j in range(-7,8):
        if abs(j)>1:
            f = Front(b,v(j*.421,-1.455 if abs(j)<7 else -1.63,0))
            f.window(0,1.955,.227,.599,city_material('honey') if j%3 else city_material('cool'))
            for z in (.24,1.1):
                f.block(0,.012,z+.27,.215,.03,.54,city_material('cool' if (j+round(z))%3 else 'honey'))
                f.block(0,.02,z+.59,.3,.05,.07,plaster)
    p = v(0,-.914,0)
    for z,w,h,m in [(3.119,1.55,.097,plaster),(3.215,1.53,.081,tile),(4.05,1.58,.08,plaster),
                    (4.96,1.62,.091,plaster),(5.05,1.56,.096,tile),(6.11,1.682,.091,plaster),
                    (6.19,1.764,.063,tile),(6.31,1.651,.186,brick),(6.42,1.702,.051,plaster),
                    (6.48,1.31,.097,zinc)]:
        b.block(p+Z*z,w,w,h,m)
    for k in range(4):
        a = k*pi*.5
        f = Front(b,p+radial(a)*.742,a)
        f.block(.643,.02,4.6,.112,.137,3.3,tile)
        for side in (-1,1):
            f.window(side*.22,3.36,.268,.532,city_material('smoke'))
            f.window(side*.22,4.24,.268,.56,city_material('smoke'))
        for i in range(6):
            f.block(-.545+.217*i,.014,6.02,.126,.124,.093,plaster)
        for r,t,m in [(.386,.048,slate),(.326,.089,plaster),(.269,.104,city_material('honey'))]:
            b.tube(f.pt(0,t-.046,5.55),f.pt(0,t,5.55),r,m,n=20)
        for angle,length in [(1.121,.171),(2.485,.212)]:
            b.tube(f.pt(0,.124,5.55),f.pt(cos(angle)*length,.124,5.55+sin(angle)*length),
                   .026,slate,n=6)
        q = f.pt(.702,-.039,6.36)
        b.block(q+Z*.136,.261,.261,.274,tile,a)
        b.post(q+Z*.261,.154,.202,slate,.024,4)
    b.post(p+Z*6.5,.72,.018,metal)
    settle(b,x,d,turn,name='Rathaus • terracotta relief',flood=.3)


def national_gallery(x,d,turn):
    """A Corinthian temple on a tall podium. Its long side faces the river, the stairs the cathedral."""
    group('09  •  Alte Nationalgalerie')
    b = Details(x,d,.136,turn)
    flat = surface('Copper sheet roof','86a393',.46,.3,('5e8071',(3,.7,3),.01))
    b.block(Z*.1,6.3,3.3,.2,reveal)
    b.block(Z*.86,6.,3.,1.42,cornice)
    b.block(Z*1.6,6.16,3.16,.11,pale)
    b.block(v(-.35,0,2.66),5.1,2.5,2.1,ashlar)
    for z,w,l,h,m in [(3.76,6.04,2.98,.19,pale),(3.92,6.,2.94,.17,ashlar),(4.05,6.26,3.2,.09,pale)]:
        b.block(Z*z,w,l,h,m)
    def column(q):
        b.block(q+Z*.05,.3,.3,.1,pale)
        b.post(q+Z*.1,1.72,.108,pale,.092,8)
        b.post(q+Z*1.8,.16,.1,pale,.17,8)
    for i in range(11):
        u = -2.82+i*.5
        column(v(u,-1.3,1.65))
        if i<10:
            b.block(v(u+.25,-1.262,2.75),.24,.03,1.25,reveal)
            if i%2==0:
                b.block(v(u+.25,-1.51,1.02),.3,.04,.52,honey if i%4 else glass)
                b.block(v(u+.25,-1.52,1.33),.42,.07,.06,pale)
    for i in range(6):
        column(v(2.82,-1.3+i*.52,1.65))
    b.add([v(u,t,z) for u in (-3.16,3.16) for t,z in ((-1.63,4.1),(1.63,4.1),(0,4.98))],
          [(0,3,5,2),(4,1,2,5)],flat)
    b.add([v(3.02,t,z) for t,z in ((-1.5,4.1),(1.5,4.1),(0,4.9))],[(0,1,2)],ashlar)
    for sign in (-1,1):
        b.tube(v(3.08,sign*1.6,4.12),v(3.08,0,4.98),.05,pale,n=5)
    pinnacle(b,v(3.06,0,4.98),.36)
    # Twin flights climb to the king on horseback in front of the portico.
    for i in range(6):
        b.block(v(3.2+.16*i,0,(1.55-.26*i)*.5),.16,2.5-.05*i,1.55-.26*i,pale)
    b.block(v(3.5,0,.95),.5,.42,1.9,cornice)
    b.tube(v(3.3,0,2.12),v(3.72,0,2.2),.11,verde,.09,n=6)
    b.tube(v(3.48,0,2.2),v(3.5,0,2.56),.07,verde,.05,n=6)
    for u in (3.34,3.66):
        b.post(v(u,0,1.88),.22,.045,verde,n=5)
    b.draw('Alte Nationalgalerie')
    for u in (-1.7,1.5):
        lamp('Gallery',b.at(u,-2.5,.3),15,.5,'ffca8c',b.at(u,-1.3,2.9))


def rooftops():
    national_gallery(-8.75,-4.35,-.2)
    group('09  •  Museum Island')
    for x,d,w,h,mat,roof,tile,a in [
            (-21.38,-5.85,3.74,3.37,'white','mansard','slate',.13),
            (-16.71,-5.24,5.3,3.81,'sandstone','hip','zinc',.13),
            (-13.05,-4.2,1.9,3.3,'rose','gable','tile',.13),
            (29.84,-9.36,4.37,3.38,'cream','hip','tile',-.19),
            (-26.39,-3.45,5.19,3.41,'sandstone','hip','tile',.08),
            (-31.51,-3.84,4.71,3.86,'rose','mansard','slate',.08)]:
        city_house(x,d,.136,w,3.86,h,mat,roof,a,floors=5,bays=round(w*1.62),roof_mat=tile,
                   detail=1,dormers=True,slate_dormers=True,chimney=2,balconies=mat=='rose')
    for x,d,w,h,wall,roof,a in [(-20.86,-29.13,6.16,3.87,'sandstone','mansard',1.08),
                                (20.84,-35.27,5.68,3.83,'cream','hip',-1.13),
                                (21.36,-42.13,5.92,4.37,'sandstone','mansard',-1.13)]:
        city_house(x,d,.14,w,3.51,h,wall,roof,a,floors=5,bays=8,detail=1,dormers=4,
                   slate_dormers=True,chimney=2)


def shrub(x,d,z,r,rise,seed_count=6):
    """Arching clumps with a dense heart and a few long shoots on top."""
    rand = Random(int(x*193+d*901+z*113))
    p = xyz(x,d,z)
    for i in range(seed_count):
        a = i*2.4
        ax = xyz(cos(a),sin(a),0)
        base = .141 if i<seed_count*.31 else rand.uniform(.235,.67)
        bud = p+ax*r*rand.uniform(.111,.675)+Z*rise*base
        for j in range(42):
            t = j*2.4+rand.random()
            vec = xyz(cos(t),sin(t),rand.uniform(-.81,.81))
            tip = bud+vec*rand.uniform(.146,.364)*r+Z*rise*rand.uniform(.021,.16)
            leaves.leaf(bud,tip,r*rand.uniform(.05,.093),t+1.57,
                        rand.choice([0,0,1,1,1,2,4]),r*.092)
            if j%4==0:
                leaves.leaf(tip,tip+vec*.16*r+Z*rise*.071,r*.047,t,
                            rand.choice([0,1,2,3]),r*.041)


def linden(x,d,z,h,spread,well=True):
    """The street linden of the kit with fewer, longer leaves. Beside the phone's
    picture a tree carries half as many, and outside the frame there is none.
    The few on the near banks have them all."""
    side = abs(x-lens.x)
    if side-.32*spread*h > lens.reach(d):
        return
    middle = d<-36 or side*lens.scale(d) < 11.5
    shoots,size = (7,1.17) if middle else (4,1.42)
    span = TreeSpan(x,d,z,leaves)
    rand = Random(round(x*371)+round(d*1531)+round(h*79))
    b = city_parts()
    if well:
        b.vertical(0,0,0,h*.032,h*.139,'stone',n=12)
        b.vertical(0,0,h*.03,h*.034,h*.125,'earth',n=12)
    p = xyz(x,d,z)
    fork = Vector((rand.uniform(-.028,.028)*h,0,h*.406))
    b.tube((0,0,0),fork,.025*h,'Bark',.014*h,6)
    for i in range(9):
        a = 2.4*i+rand.uniform(-.19,.19)
        out = (.137 if i<5 else .079 if i<8 else .016)*spread*h
        end = fork+Vector((cos(a)*out,sin(a)*out,h*(.146+i*.041)))
        b.tube(fork,end,.012*h,'Bark',.004*h,4 if middle and d<-50 else 3)
        for j in range(5):
            t = a+j*2.4
            joint = fork.lerp(end,rand.uniform(.62,.97))
            twig = end+Vector((cos(t),sin(t),0))*rand.uniform(.028,.084)*h*spread+Z*rand.uniform(.013,.09)*h
            if middle and d<-74 and j<3:
                b.tube(joint,twig,h*.004,'Bark',h*.001,3)
            bud = p+xyz(*twig)
            core = p+xyz(*joint.lerp(twig,.71))
            for k in range(8):
                angle = t+2.399*k
                tip = Vector((cos(angle)*spread,sin(angle)*spread,.44*sin(angle*2)))
                leaves.leaf(core,bud+tip*h*.063,h*.029,angle+1.57,(0,2,4,1)[k%4],h*.028)
            for k in range(shoots):
                angle = t+2.399*k+rand.uniform(-.56,.56)
                slope = rand.uniform(-1.24,1.32)
                q = Vector((cos(angle),sin(angle),slope)).normalized()
                axis = Vector((q.x*spread,q.y*spread,q.z))
                tangent = Vector((-sin(angle),cos(angle),0))
                shoot = axis*h*rand.uniform(.05,.092)
                leaves.face([bud-tangent*(.0021*h),bud+tangent*(.0021*h),bud+shoot],4)
                shade = 2 if slope<-.38 else rand.choice([0,1,2,3,4])
                for m in range(4):
                    foot = bud+shoot*((m+1)*.25)
                    tip = foot+(axis+tangent*((-1)**m)*rand.uniform(.59,1.32)-Z*.391)*h*size*rand.uniform(.023,.036)
                    rib = foot.lerp(tip,.57)+Z*h*.01
                    flank = (tip-foot).cross(Z).normalized()*h*size*rand.uniform(.0095,.0165)
                    leaves.face([foot,rib-flank,tip,rib+flank],shade if m<2 else rand.choice([shade,0,1,2,4]))
    span.finish()
    b.draw('Town • street tree',x,d,z)


def trees():
    group('12  •  Linden alleys')
    for name,tones,specs in [
            ('Chestnut',('77953c','566f34','476129','c0ba54','3a5c36'),[
                (-16,-12,5.31),(-13,-10,3.2),(-9.1,-11.79,2.7),(-6.4,-9.4,2.3),
                (5.03,-13,2.6),(11.6,-11.4,2.7),(15.67,-14,3.6),
                (-16.19,-18.95,5.86),(-12.35,-17.92,4.75),
                (9.08,-19.53,4.1),(11.61,-19,3.5),(15.22,-21.94,4.1),
                (6.12,-20.29,2.9),(12.81,-21.32,3.14),(17.56,-21.57,4.2),
                (-14.62,-27.06,3.83)]),
            ('Lime',('a7aa39','82a534','608534','e1cf68','526226'),[
                (-14.53,-11.28,4.1),(-11.2,-10.4,3.2),(-5.78,-12.16,2.5),
                (-5.34,-10.72,2.53),(-8.11,-12.92,2.56),
                (8.1,-14.4,2.9),(12.6,-14.97,3.2),(18.51,-12.5,3.4),
                (-11.37,-19.76,5.32),(7.12,-18.27,3.5),
                (5.97,-18.88,3.1),(10.35,-21.11,3.8),(6.99,-21.67,3.2)]),
            ('Riverside',('a0ae46','608533','739530','c7b654','355525'),[
                (-18.1,-37.4,3.9),(-22.7,-40.6,4.5),(-22.9,-52.2,4.9),(-22.3,-60.4,5.3),
                (-25.6,-80.2,5.4),(-28.9,-84.4,4.7),(-27.2,-94.,5.6),(22.1,-47.2,4.),(26.4,-59.6,4.4)])]:
        leaves.palette = [foliage(name+' '+t,t) for t in tones]
        for x,d,h in specs:
            linden(x,d,.14,h,1.78 if h>4.2 else 1.63)
            if 5<x<11 and d>-22:
                shrub(x,d,.14+.339*h,h*.274,h*.61,9)
        leaves.flush(name+' avenue')['breeze'] = .34
    for x,d in [(-9.73,-12.92),(-8.23,-12.55),(-7.41,-11.88),(-5.77,-11.39),
                (7.16,-20.48),(8.55,-20.39),(9.84,-20.54),(11.53,-20.57),
                (12.41,-20.66),(13.92,-20.32),(16.95,-22.62)]:
        shrub(x,d,.136,.98,1.24)
    leaves.flush('Spree • laurel and privet')['breeze'] = .42


def tiles(p,length,width,tile=.71):
    """Staggered pale pavers between a double curb and the river."""
    stones = (ashlar,cornice,stone,cornice,stone,stone)
    rows = round(abs(width)/tile)
    pieces = round(length/(1.35*tile))
    for j in range(rows):
        for i in range(pieces+j%2):
            x1 = max(0,(i-.5*(j%2))*length/pieces)
            x2 = min(length,(i+1-.5*(j%2))*length/pieces)
            u = v((x1+x2)*.5,width*(j+.5)/rows,.009)
            p.block(u,x2-x1-.021,abs(width)/rows-.017,.037,rng.choice(stones))
    p.draw('Quay • paving')
    p.block(v(length*.5,width,.024),length,.186,.094,joinery)
    p.block(v(length*.5,width+(.186 if width>0 else -.186),.032),length,.116,.121,stone)
    p.draw('Spree • edging')


def bench(x,d,z,a,L):
    b = Details(x,d,z,a)
    for side in (-1,1):
        p = v(side*L*.435,0,0)
        for j in (-1,1):
            b.post(p-radial(0)*.228*j,.491,.034,bronze,.027)
        b.block(p+Z*.457,.082,.659,.094,bronze)
        b.tube(p+v(0,.247,.411),p+v(0,.346,1.05),.032,bronze)
    for i in range(4):
        b.block(v(0,-.231+i*.153,.524),L,.133,.059,dark)
    for i in range(3):
        b.block(v(0,.231+i*.021,.711+i*.133),L,.049,.111,wood)
    # Match the municipal benches to the 0.62 m high figures and railings.
    b.draw('Park seat').scale = (.417,)*3


def streetlamp(x,d,z,h,real=True):
    # Let the point light escape from the closed glass lantern.
    if d<-28 and abs(x)<22:
        ob = city_lamp(x,d,z,h,power=0)
        for slot in ob.material_slots:
            if slot.material.name=='Town • opal':
                slot.material=light
    else:
        b = city_parts()
        lathe(b,0,0,[(0,.055*h),(.06*h,.05*h),(.2*h,.028*h),(.77*h,.015*h),(.79*h,.05*h)],'iron',6)
        lathe(b,0,0,[(.79*h,.047*h),(.921*h,.077*h)],light,6)
        lathe(b,0,0,[(.918*h,.09*h),(.94*h,.09*h),(h,.008*h)],'iron',6)
        ob = b.draw('Town • street light',x,d,z)
    ob.visible_shadow = False
    if real:
        lamp('Lantern glow',xyz(x,d,z+.821*h),h*h*14.1,h*.087,'ffab43')


def moorings(a):
    """Projecting piers with iron rings, tide marks and recessed river lights."""
    b = Details(4.69,-32.8,0,a)
    f = Front(b,v(0,-.189,0))
    f.block(23.72,.019,-1.463,47.44,.081,.183,reveal)
    f.block(23.72,.021,-.186,47.44,.067,.068,cornice)
    for i in range(11):
        u = .851+i*4.549
        f.block(u,.059,-.708,.436,.164,1.831,stone)
        f.block(u,.081,.102,.582,.228,.254,joinery)
        f.block(u,.086,-1.389,.579,.234,.247,cornice)
        if i%3==0:
            f.block(u,.141,-.402,.311,.146,.44,bronze)
            f.block(u,.212,-.401,.204,.167,.342,light)
            f.block(u,.234,-.204,.339,.214,.052,bronze)
            lamp('River lamp',b.at(*f.pt(u,.486,-.424)),13,.153,'ff9c41')
        else:
            f.block(u,.162,-.483,.198,.112,.281,bronze)
            for j in range(12):
                t,q = j*pi/6,(j+1)*pi/6
                b.tube(f.pt(u+.149*cos(t),.244,-.629+.149*sin(t)),
                       f.pt(u+.149*cos(q),.244,-.629+.149*sin(q)),.027,bronze,n=5)
    b.draw('Quay • landing rings')


def park():
    group('12  •  Quayside')
    # Dressed piers interrupt the ornate ironwork of the near promenade.
    a = quay_angle
    tiles(Details(*promenade(0),.14,a),quay_length-.98,-2.5,.5)
    tiles(Details(*riverside(1),.14,turn_angle),53.4,-2.5,.5)
    city_planter(*riverside(.15,2.14),.145,1.35,.78,.39,rot=turn_angle)
    for i in range(9):
        streetlamp(*riverside(2.8+i*4.76,.445),.166,1.87)
    b = landing_angle
    tiles(Details(4.69,-32.8,.136,b),47.44,3.84,.563)
    moorings(b)
    tiles(Details(-10.2,-21.9,.136,atan2(-9.8,-2.44)),10.1,-4.31,.583)
    bench(7.55,-31.12,.157,b,1.69)
    for i in range(10):
        u = 1.47+4.12*i
        p = Details(*promenade(u),.14,a)
        solid(p,0,0,.337,.266,.264,.674,stone)
        solid(p,0,0,.666,.327,.326,.078,joinery)
        solid(p,0,0,.069,.341,.324,.087,stone)
        streetlamp(*promenade(u,.445),.166,1.93)
    for x,d in [(-15.6,-14),(-11.09,-14),(-6.61,-14),(-2.44,-14.13),(2,-15.12),
                (7.44,-16.16),(10.58,-17.14),(14.11,-18.24),(-11.11,-23.68),
                (-13.27,-31.8),(6.112,-35),(8.96,-42),(12.18,-50.6),(14.74,-56)]:
        streetlamp(x,d,.136 if d>-20 else .162,1.64 if d>-20 else 1.93)
    for x,d in [(5.72,-21.47),(9.13,-21.96),(12.54,-22.46),(15.95,-22.94)]:
        streetlamp(x,d,.136,2.27)
    for x,d in ((-5.53,-13.79),(-3.16,-13.88),(2.82,-14.94),(4.06,-15.19)):
        city_planter(x,d,.136,.86,.53,.271,rot=-.148)
    for x,d in [(5.72,-34.01),(7.17,-37.61),(9.68,-43.37),(11.71,-48.57),
                (14.3,-54.62),(-11.8,-25.75),(-12.73,-29.66)]:
        city_planter(x,d,.162,1.81,.663,.334,rot=b if x>0 else -1.81)
    for x,d,h in [(-20.33,-10.82,4.31),(-19.21,-17.37,4.93),(20.64,-17.29,3.87)]:
        linden(x,d,.14,h,1.54)
    for x,d in [(-20.98,-13.79),(-18.57,-34.71),(-17.38,-40.26),(19.23,-22.47),
                (17.36,-61.03),(20.71,-69.11)]:
        streetlamp(x,d,.14,2.04,real=d>-60 or x>20)
    # Carry both façades and a garden path around the bend. From the
    # wider eye the outer streets used to end in an empty apron of paving.
    group('12  •  Riverside streets')
    for side in (-1,1):
        for j in (2,3):
            x = 27.1+j*4.71
            city_house(side*x, -7.24+side*(-3+.19*j), .136, 4.52, 4.81, 3.77-.24*sin(j),
                       'white' if j%2 else 'rose', 'hip', side*.06,
                       floors=4,bays=6,detail=0,roof_mat='slate')
        for j in range(6):
            d = -32.4-7.63*j
            x = (28.6+.64*j if side>0 else -27.4+.45*j)
            angle = atan2(-7.63,.64 if side>0 else .45)
            city_house(x,d,.14,6.89,5.1,3.48+.63*cos(2.6*j),
                       ('sandstone','white','cream','rose')[j%4], ('hip','flat','mansard')[j%3],
                       angle if side>0 else angle+pi, floors=4, bays=8, detail=0,
                       roof_mat='tile' if j%3==0 else 'zinc')
            if side > 0 and j in (0, 3, 5):
                linden(x-4.44,d+2.4,.14,3.5+.56*cos(j),1.55)
            if side > 0 or j != 4:
                streetlamp(x-side*4.7,d-1.63,.14,1.98,real=False)
    for i in range(4):
        x,d=24.1+2.96*i,-75.42
        streetlamp(x,d,.14,1.89,real=i<2)
        if i==2:
            linden(x+.63,d+.24,.14,4.22,1.66)
    railing(22.8,-76.65,34.4,-76.65,.19,.334)
    # At the widest angle the back of the viaduct comes into view.
    # Continue the street across both tunnel mouths, leaving the track
    # open for the entire length of the train.
    for side in (-1,1):
        for j in range(4):
            x = side*(24.89+j*5.33)
            track = -23.61-x*.109
            city_house(x,track+4.02,.14,5.11,4.38,3.21+.55*sin(j*2.3),
                       ('cream','rose','stone','sandstone')[j], 'hip' if j%2 else 'mansard',
                       -.109, floors=4, bays=7, detail=0, roof_mat='tile' if j%2 else 'slate')
            linden(x+.54,track+8.15,.14,3.65+.71*cos(j*2.1),1.41,well=False)
            if j%2:
                streetlamp(x-1.7,track+7.63,.14,1.82,real=False)
        # A second row follows the planted lane outside the nearest blocks.
        # Only its first house can ever come into view.
        for j in range(3):
            d = -33.54-7.84*j
            x = 28.6+.64*j if side>0 else -27.4+.45*j
            angle = atan2(-7.84,.64 if side>0 else .45)
            if j==0:
                city_house(x+side*10.68,d,.14,7.41,5.81,4.27,'white','flat',
                           angle if side>0 else angle+pi, floors=5, bays=9, detail=0,
                           roof_mat='zinc')
            linden(x+side*5.33,d+1.82,.14,4.26+.58*cos(j*2.3),1.48,well=False)
            streetlamp(x+side*4.65,d-1.93,.14,1.79,real=False)
    leaves.flush('Museum gardens')['breeze'] = .38


def visitors():
    # Keep the continuous strip between the lamp bases and the seats
    # walkable, including the change of direction at the landing stage.
    paths = [(*promenade(u,1.38),.1675,n) for u,n in
             [(2.6,2),(7.53,1),(14.1,2),(22.1,3),(30.75,2),(38.4,1)]]
    paths += [(*riverside(u,1.47),.1675,n) for u,n in
              [(3.3,3),(9.46,2),(15.61,1),(17.87,2),(25.24,2),(33.7,1),(40.1,2)]]
    for u,n in [(3.31,2),(8.46,1),(14.25,2),(20.04,3),(29.74,2),(34.64,1),(41.1,2)]:
        inset = 1.56 if u<4 else 1.65
        x,d,_ = v(4.69,-32.8,0)+along(landing_angle)*u-radial(landing_angle)*inset
        paths.append((x,d,.1635,n))
    paths += [(-3.64,-12.53,.136,2),(-2.01,-13.21,.136,3),(.94,-13.38,.136,2),
              (2.91,-12.17,.136,1),(4.36,-13.77,.136,2)]
    strollers('Spree • Spaziergang',1379,paths,
              ['606780','e98f42','862f4b','ede0c6','3b677a','b95437','477d71'],scale=.62)


# Summer on the near banks: the beach bar, the dance floor and the round wooden theatre on the
# left, the art and book market along the right quay, and the boats of the Spree between them.
leute,holz = Random(2417),Random(915)
ebene,iron,weiss,teak = .14,'iron','f4efe2','Strandholz'
HAUT = ['a36643','c1845a','ebad87','875644','dca07a']
HAAR = ['49342a','322a23','c9a279','6b4a30','8f8a84','a8542f']
OBEN = ['b05526','fff4da','456981','9c1323','efbb68','6fa3a8','e9e4da','d2603f','3e7d68','f0d9a8','7d5a8c','e58a9a','2f3f5e']
HOSEN = ['293445','443b3a','4a595f','594236','c9bda4','5b7a94','e4dccb']
BUNT = ['b8402f','d98a2f','2f6d9a','3e7d68','e9c46a','8a5a34','c9b79a','a83e62','efe4cc','6fa3a8','4a4f5c','7d5a8c']
# Legs, trunk and arms in units of the body's height, looking along u.
HALTUNG = {
    'steht':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.04,.165,.47)]),
    'geht':([(0,.04,.48),(.13,.045,0)],(0,.46,.01,.81),[(0,.13,.79),(.1,.16,.49)]),
    'zeigt':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.17,.12,.6)]),
    'tanzt':([(0,.045,.48),(.05,.06,0)],(0,.46,.03,.81),[(.02,.13,.79),(.22,.24,.82)]),
    'sitzt':([(0,.06,.06),(.24,.08,.2),(.41,.08,.02)],(0,.02,-.06,.39),[(-.05,.13,.37),(.14,.13,.17)]),
    'stuhl':([(0,.06,.27),(.25,.07,.27),(.26,.07,0)],(0,.25,-.03,.62),[(-.02,.13,.6),(.16,.12,.33)]),
    'kante':([(0,.06,.06),(.25,.07,.06),(.29,.07,-.19)],(0,.02,-.04,.39),[(-.04,.13,.37),(-.15,.16,.02)]),
    'liegt':([(0,.05,.05),(.46,.06,.04)],(0,.05,-.36,.07),[(-.33,.13,.07),(-.08,.18,.04)]),
    'radelt':([(-.13,.05,.53),(.07,.06,.4),(-.02,.06,.13)],(-.14,.5,.04,.83),[(.02,.13,.8),(.21,.12,.57)])}
surface(teak,'c79c68',.8,texture=('9c7547',(3.1,.9,1.),.01))
surface('Strandsand','ecd3a0',.94,texture=('cfae78',(2.7,3.4,2.2),.07))
surface('Monbijouwiese','97ac50',.92,texture=('6f8a3c',(.83,1.21,.9),.1))
surface('Parkweg','d3bd97',.92,texture=('b39c78',(1.9,2.3,1.7),.03))
surface('Planschbecken','74c3cb',.13,.04,texture=('4fa9ba',(1.7,2.3,1.),.03))
surface('Gischt','b3c4c8',.31,.04)
surface('Blaulicht','3f78ff',.3,glow=2.6)


class Teil(city_parts):
    """Local axes inside a shared set of parts."""
    def __init__(self,into,x=0.,d=0.,z=0.,a=0.,k=1.):
        super().__init__()
        self.into,self.o,self.k = into,(x,d,z),k
        self.c,self.s = cos(a)*k,sin(a)*k

    def at(self,u,v,w=0.):
        x,d,z = self.o
        p = x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w
        return self.into.at(*p) if isinstance(self.into,Teil) else p

    def add(self,vs,fs,m):
        x,d,z = self.o
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def markt(u,i):
    """A place on the right bank, u along its quay from the bridge and i from the edge."""
    return (4.69+u*cos(landing_angle)-i*sin(landing_angle),-32.8+u*sin(landing_angle)+i*cos(landing_angle))


def mensch(f,u,v,w=0.,a=0.,haltung='steht',h=.43,oben=None,hose=None,rock=None):
    g = Teil(f,u,v,w,a,h*leute.uniform(.93,1.07))
    bein,(x0,z0,x1,z1),(p,q) = HALTUNG[haltung]
    oben,hose,haut = oben or leute.choice(OBEN),hose or leute.choice(HOSEN),leute.choice(HAUT)
    for s in (-1,1):
        k = s if haltung=='geht' else 1
        for i,j in zip(bein,bein[1:]):
            g.tube((i[0]*k,i[1]*s,i[2]),(j[0]*k,j[1]*s,j[2]),.044,haut if rock else hose,n=4)
        g.tube((p[0],p[1]*s,p[2]),(q[0]*(-k if haltung=='geht' else 1),q[1]*s,q[2]),.03,haut,n=3)
    t = Vector((x1-x0,0,z1-z0)).normalized()
    e = Vector((x1,0,z1))
    g.tube((x0,0,z0),e,.1,oben,.122,n=6)
    if rock:
        g.tube((-.04,0,.2),(0,0,.56),.25,rock,.09,n=7)
    g.tube(e+t*.01,e+t*.15,.06,haut,.075,n=5)
    g.tube(e+t*.125,e+t*.2,.084,leute.choice(HAAR),.05,n=5)


def kind(f,u,v,w=0.,a=0.,haltung='steht'):
    mensch(f,u,v,w,a,haltung,leute.uniform(.25,.32))


def schirm(f,u,v,w,r,h,m,s=None):
    f.vertical(u,v,w,w+h,.014,'e9e2d2',n=5)
    ring = [(u+r*cos(k*pi/4),v+r*sin(k*pi/4)) for k in range(9)]
    for k in range(8):
        p,q = ring[k],ring[k+1]
        c = m if k%2 else s or m
        f.face([(*p,w+h-.3*r),(*q,w+h-.3*r),(u,v,w+h+.02)],c)
        f.face([(*p,w+h-.3*r-.045),(*q,w+h-.3*r-.045),(*q,w+h-.3*r),(*p,w+h-.3*r)],c)


def tisch(f,u,v,w,gaeste=3,tuch='f4e6cc',a=0.):
    """A round table with four chairs."""
    f.vertical(u,v,w,w+.17,.016,iron,n=5)
    f.vertical(u,v,w+.165,w+.18,.145,tuch,n=9)
    f.vertical(u+.03,v-.03,w+.18,w+.225,.017,'e8c26a',.02,n=5)
    for k in range(4):
        t = a+k*pi/2
        g = Teil(f,u+.26*cos(t),v+.26*sin(t),w,t+pi)
        g.block(-.01,0,.092,.11,.12,.013,'8a5a35')
        g.block(-.068,0,.17,.013,.12,.08,'8a5a35')
        for i in (-.05,.035):
            for j in (-.05,.05):
                g.tube((i,j,.087),(i,j,0),.008,iron,n=3)
        if k<gaeste:
            mensch(g,-.02,0,0,0,'stuhl')


def bank(f,u,v,w,a,gaeste=2,l=.72):
    """A bench looking along +u."""
    g = Teil(f,u,v,w,a)
    g.block(0,0,.095,.14,l,.019,'8a5a35')
    g.block(-.08,0,.18,.018,l,.078,'80502f')
    for s in (-1,1):
        g.block(-.02,.4*l*s,.043,.13,.026,.086,iron)
    for k in range(gaeste):
        mensch(g,-.01,(k-(gaeste-1)/2)*.23+.03,0,leute.uniform(-.3,.3),'stuhl')


def rad(f,u,v,w,a,m,fahrer=True):
    g = Teil(f,u,v,w,a,.38)
    for x in (-.3,.3):
        archivolt(g,x,-.01,.2,.15,.15,.034,.02,'2b2d33',9,0,2*pi)
    for p,q in [((-.3,0,.2),(-.04,0,.18)),((-.04,0,.18),(-.14,0,.5)),((-.04,0,.18),(.23,0,.47)),
                ((-.13,0,.45),(.23,0,.47)),((.3,0,.2),(.2,0,.57)),((.2,-.12,.57),(.2,.12,.57))]:
        g.tube(p,q,.024,m,n=4)
    g.block(-.15,0,.51,.13,.07,.03,'2b2d33')
    if fahrer:
        mensch(f,u,v,w,a,'radelt')


def lichter(f,p,q,count,sag):
    """A string of bulbs that glow at night."""
    last = p
    for k in range(1,count+1):
        t = k/count
        now = tuple(i+(j-i)*t for i,j in zip(p,q))
        now = (*now[:2],now[2]-4*sag*t*(1-t))
        f.tube(last,now,.0065,iron,n=3)
        if k<count:
            lathe(f,now[0],now[1],[(now[2]-.066,.014),(now[2]-.035,.035),(now[2]-.005,.014)],light,5)
        last = now


def liegestuhl(f,u,v,w,a,m,wer=None):
    g = Teil(f,u,v,w,a,1.15)
    for s in (-1,1):
        g.tube((.17,.078*s,.0),(-.13,.078*s,.235),.009,'c79a63',n=3)
        g.tube((-.1,.078*s,.0),(.1,.078*s,.12),.009,'c79a63',n=3)
    prev = None
    for x,z in ((.16,.075),(.05,.052),(-.05,.085),(-.125,.232)):
        if prev:
            for way in (1,-1):                           # the cloth shows from either side
                g.face([(prev[0],-.07,prev[1]-.002*way),(x,-.07,z-.002*way),(x,.07,z-.002*way),(prev[0],.07,prev[1]-.002*way)][::way],m)
        prev = x,z
    if wer:
        mensch(g,-.02,0,.055,0,wer,.37)


# Palms in tubs, grasses and flowers.
LAUB = ['5b8138','86aa4a','a9c25d','c8d47a','3f6833','5e8b3f','86aa55','acc264','d8432f','f0a03a','f8efd8','8a6fc0','e98aa6']
kronen = Batch([foliage('Ufer • '+h,h) for h in LAUB])


def palme(f,u,v,w,h):
    """A palm in a tub: arching fronds of narrow leaflets, the light ones on top."""
    f.vertical(u,v,w,w+.2,.12,'b5643c',.155,n=9)
    f.tube((u,v,w+.18),(u+.05*h,v,w+h),.036,'9b7a55',.028,n=6)
    x,d,z = f.at(u,v,w)
    row = TreeSpan(x,d,z,kronen)
    top = xyz(*f.at(u+.05*h,v,w+h))
    for k in range(17):
        a,rise = 2.4*k,.34-.021*k
        out,side = xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        p,tone = top,4+min(3,(17-k)//4)
        for i in range(6):
            q = p+out*(.135-.007*i)+Z*(rise-.075*i)*.74
            for s in (-1,1):
                tip = p.lerp(q,.7)+side*s*(.18-.015*abs(i-2))-Z*.06+out*.06
                kronen.face([p,p.lerp(tip,.5)-out*.026+Z*.01,tip,p.lerp(tip,.5)+out*.036],tone)
                kronen.face([p.lerp(q,.5),p.lerp(tip,.55)+out*.053,tip+out*.065,p.lerp(tip,.55)+out*.107],5+(k+i)%3)
            p = q
    row.finish()


def halm(p,h,bluete=None):
    """Three blades, and two heads turned to the viewer if bluete names a tint."""
    for k in range(3 if bluete is not None else 5):
        a = holz.uniform(0,pi)
        s = xyz(cos(a),sin(a),0)
        tip = p+Z*h*holz.uniform(.7,1.)+s*h*holz.uniform(-.5,.5)
        kronen.face([p-s*.018,p.lerp(tip,.55)+s*.034+Z*.03*h,tip,p.lerp(tip,.55)-s*.034],holz.choice((1,2,3) if bluete is None else (1,5,6)))
    if bluete is not None:
        for k in range(2):
            q = p+Z*h*holz.uniform(.8,1.12)+xyz(holz.uniform(-.07,.07),holz.uniform(-.05,.05),0)
            s,t = xyz(holz.uniform(.036,.056),0,0),xyz(0,.024,holz.uniform(.038,.056))
            kronen.face([q-s,q-t,q+s,q+t],bluete)


def kasten(f,u,v,w,l,b,h,m,bluete=None,a=0.,hoch=.34):
    """A trough of grasses, or of flowers if bluete names their tints."""
    g = Teil(f,u,v,w,a)
    g.block(0,0,.5*h,l,b,h,m)
    g.block(0,0,h+.004,l-.05,b-.05,.012,'5a4636')
    x,d,z = g.at(0,0,h)
    row = TreeSpan(x,d,z,kronen)
    for i in range(round(56*l*b)+5):
        x,d,z = g.at(holz.uniform(-.46,.46)*l,holz.uniform(-.4,.4)*b,h)
        halm(xyz(x,d,z),hoch*holz.uniform(.6,1.15),holz.choice(bluete) if bluete else None)
    row.finish()


def topf(f,u,v,w,r,bluete):
    """A clay pot with a round bunch of flowers."""
    f.vertical(u,v,w,w+1.5*r,.72*r,'b5643c',r,n=8)
    x,d,z = f.at(u,v,w)
    row = TreeSpan(x,d,z,kronen)
    for i in range(9):
        t = 2.4*i
        x,d,z = f.at(u+.7*r*cos(t),v+.7*r*sin(t),w+1.4*r)
        halm(xyz(x,d,z),2.6*r*holz.uniform(.7,1.1),bluete)
    row.finish()


def flaeche(label,points,h,m):
    """Paint an outline on the slabs of the bank."""
    if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1]))<0:
        points = points[::-1]
    b = city_parts()
    b.face([(x,d,ebene+h) for x,d in points],m)
    b.draw('Ground cover • '+label,0,0,0)


def fleck(ort,a0,b0,k,n=36,wild=.09):
    """A soft outline round a place, given as a set of local axes."""
    ring = []
    for i in range(n):
        t = i*2*pi/n
        r = 1+wild*sin(3*t+k)+.6*wild*sin(5*t+2.1*k)
        c,s = cos(t),sin(t)
        c,s = abs(c)**.62*(1 if c>0 else -1),abs(s)**.62*(1 if s>0 else -1)
        ring.append(ort.at(a0*r*c,b0*r*s)[:2])
    return ring


def saum(f,ring,breite,h,m):
    """A raised edge of even width outside a closed outline that runs counterclockwise."""
    n,aussen = len(ring),[]
    for i,(x,d) in enumerate(ring):
        (a,b),(p,q) = ring[i-1],ring[(i+1)%n]
        l = hypot(p-a,q-b)
        aussen.append((x+(q-b)*breite/l,d-(p-a)*breite/l))
    vs = [(x,d,ebene+z) for z in (0,h) for kreis in (ring,aussen) for x,d in kreis]
    fs = []
    for i in range(n):
        j = (i+1)%n
        fs += [(2*n+i,3*n+i,3*n+j,2*n+j),(n+i,n+j,3*n+j,3*n+i),(j,i,2*n+i,2*n+j)]
    f.add(vs,fs,m)


def kranz(f,r0,r1,z0,z1,a0,a1,n,m):
    """A piece of a ring in n straight lengths. z0 and z1 are heights, or pairs for the inner and outer edge."""
    z0,z1 = ((z,z) if isinstance(z,(int,float)) else z for z in (z0,z1))
    for k in range(n):
        p,q = (a0+(a1-a0)*i/n for i in (k,k+1))
        eck = [(r0,p,0),(r1,p,1),(r1,q,1),(r0,q,0)]
        f.add([(r*cos(a),r*sin(a),z[i]) for z in (z0,z1) for r,a,i in eck],
              [(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m[k%len(m)] if isinstance(m,list) else m)


def decke(f,u,v,w,a,count=3,kinder=0):
    """People on a rug, most of them looking at the river."""
    g = Teil(f,u,v,w,a)
    m,s = leute.choice([('c8402f','f4e6cf'),('3f7f96','f2ead6'),('e9b44c','fff3da'),('b65a7a','f6e2d8'),('f4ead6','8fb7c4')])
    g.block(0,0,.012,.64,.52,.036,m)
    for i in (-1,0,1):
        g.block(.19*i,0,.031,.05,.5,.008,s)
    for i,(x,y) in enumerate([(-.19,.02),(.17,.08),(0,-.2),(-.4,-.24)][:count]):
        mensch(g,x,y,.03,-a+leute.uniform(-.7,1.6),'liegt' if i==1 and leute.random()<.4 else 'sitzt')
    for i in range(kinder):
        kind(g,.52+.2*i,.12-.3*i,0,leute.uniform(0,2*pi),leute.choice(['sitzt','steht']))
    g.block(.02,.13,.065,.1,.07,.07,'a9743f')


def strandbar():
    """Deck chairs, palms in tubs and parasols on the sand beside the river walk."""
    group('13  •  Strandbar')
    ort = Teil(None,*riverside(25.4,6.25),ebene,turn_angle)
    ring = fleck(ort,23.2,3.45,.7,64,.022)
    flaeche('Strand',ring,.008,'Strandsand')
    f = city_parts()
    saum(f,ring,.1,.085,'a5794e')
    s = Teil(f,*ort.at(0,0)[:2],ebene+.01,turn_angle,1.25)      # u runs down the quay, v towards the river
    # The bar stands at the upper end, a hut of boards under a wide roof of reed.
    g = Teil(s,-15.1,-1.15,0,pi/2)
    g.block(0,.34,.5,2.3,.07,1.,'a8683a')
    for x in (-1.13,1.13):
        g.block(x,0,.5,.07,.72,1.,'9a5c33')
    g.block(0,-.02,.05,2.3,.72,.06,teak)
    g.block(0,.29,.62,2.1,.03,.6,honey)
    for k in range(17):
        g.vertical(-.98+.122*k,.25,.46+.26*(k%2),.62+.26*(k%2),.026,leute.choice(['3f7a4f','c9662f','e6c86a','8fb7c4']),.014,n=5)
    g.block(0,-.4,.17,2.3,.1,.34,'c9a271')
    for k in range(9):
        g.block(-1.02+.255*k,-.455,.17,.2,.02,.28,'3f9aa3' if k%2 else 'f7efdc')
    g.block(0,-.44,.36,2.44,.3,.035,'e8d3a4')
    rings(g,[[(x*a,y*b,z) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))] for a,b,z in
             ((1.55,.86,.98),(1.58,.9,1.02),(1.1,.42,1.38),(.86,.09,1.62))],'d9bd7c')
    for z,a,b in ((1.1,1.5,.8),(1.22,1.33,.66),(1.35,1.16,.5),(1.49,1.,.3)):
        for y in (-1,1):
            g.block(0,y*b,z,2*a,.05,.03,'b8965a')
    for x in (-1.36,1.36):
        g.vertical(x,-.72,-.02,1.02,.032,'8a5a35',n=6)
    lichter(g,(-1.36,-.76,.98),(1.36,-.76,.98),15,.05)
    for x in (-.55,.45):
        mensch(g,x,-.16,.06,-pi/2,'zeigt',.46,oben='fff4e0')
    for k,x in enumerate((-.9,-.55,-.2,.2,.55,.95)):
        g.vertical(x,-.72,0,.2,.014,iron,n=4)
        g.vertical(x,-.72,.19,.215,.07,'e8694a',n=7)
        if k not in (2,5):
            mensch(g,x,-.72,.09,pi/2+leute.uniform(-.3,.3),'stuhl')
    for x,y in ((.1,-1.15),(.38,-1.3),(-.35,-1.2),(1.45,-1.25)):
        mensch(g,x,y,0,leute.uniform(.6,2.4),leute.choice(['steht','zeigt']))
    lamp('Strandbar',xyz(*g.at(0,-.62,.78)),9.,.3,'ffc27a')

    farben = [('ef7d5a','fff1d8'),('f2c14e','fff6df'),('3f9aa3','f7efdc'),('f7efdc',None),('cf4a38','fff1d8')]
    tuecher = ['f07f4f','f4e7c8','3f9aa3','f2c14e','e2574a','fff6e4']
    palmen = [(-12.9,1.9,1.5),(-9.2,-2.35,1.45),(-5.,1.95,1.55),(-1.4,-2.4,1.4),(3.,1.95,1.5),(6.4,-2.35,1.55),(9.9,1.95,1.4),
              (13.6,-2.2,1.5),(17.2,1.7,1.45),(-16.9,1.4,1.4)]
    for u,v,h in palmen:
        palme(s,u,v,0,h)
    k = 0
    for i in range(22):
        for j,v in enumerate((-1.85,-.62,.62,1.75)):
            u = -12.7+1.42*i+(.7 if j%2 else 0)
            k += 1
            if any(hypot(u-x,v-y)<.72 for x,y,_ in palmen) or u<-11.6 and v<0 or leute.random()<.13 or abs(u)>17.2:
                continue
            u,v = u+leute.uniform(-.15,.15),v+leute.uniform(-.12,.12)
            if k%11==6:                                  # a furled one
                s.vertical(u,v,0,.78,.016,'e9e2d2',n=5)
                s.vertical(u,v,.34,.76,.055,farben[k%5][0],.016,n=6)
            elif (i+2*j)%3:
                schirm(s,u,v,0,leute.uniform(.5,.6),leute.uniform(.7,.8),*farben[(k*3+k//5)%5])
            for y in (-.3,.28):
                if leute.random()<.88:
                    # Facing the river, or up it to the dome.
                    a = leute.choice((pi/2,pi/2,2.3))+leute.uniform(-.25,.3)
                    liegestuhl(s,u+leute.uniform(-.1,.16),v+y,0,a,tuecher[(2*k+(y>0)+k//4)%6],leute.choice(['stuhl','stuhl','stuhl',None]))
            if k%3==0:
                s.block(u+.32,v,.05,.13,.13,.1,'b98f5f')
                s.vertical(u+.32,v,.1,.19,.03,light,.04,n=6)
    for u,v,a in ((14.9,-1.3,.4),(15.3,-1.05,3.1),(15.05,-1.6,1.7)):    # a castle at the lower end
        kind(s,u,v,0,a,'sitzt')
    for x in range(5):
        lathe(s,15.08+.14*cos(x*1.3),-1.3+.12*sin(x*1.3),[(-.02,.08),(.1,.055),(.17,.005)],'d9b981',6)
    for i in range(20):
        mensch(s,-13.+1.5*i+leute.uniform(-.4,.4),leute.choice((-1.2,.05,1.2,2.2))+leute.uniform(-.15,.15),0,
               leute.uniform(0,2*pi),leute.choice(['steht','geht','geht','zeigt']))
    masten = [(-13.,2.35),(-9.4,-2.7),(-5.6,2.4),(-1.8,-2.75),(2.2,2.4),(6.,-2.7),(9.8,2.4),(13.4,-2.6),(17.,2.1)]
    for u,v in masten:
        s.vertical(u,v,-.03,1.72,.026,'6b4a33',n=5)
    for p,q in zip(masten,masten[1:]):
        lichter(s,(*p,1.69),(*q,1.69),19,.17)
    for k in range(9):                                   # troughs of grass and flowers along the walk
        u = -15.6+3.8*k
        kasten(s,u,2.84,0,1.25,.2,.2,'b5643c' if k%2 else '3f6f73',[8,9,10,12] if k%3==1 else None,hoch=.3)
    f.draw('Strandbar',0,0,0)
    lamp('Strandbar • Lichterkette',xyz(*s.at(-3.,0,1.6)),15.,.6,'ffcf98')
    lamp('Strandbar • Lichterkette',xyz(*s.at(9.5,0,1.6)),15.,.6,'ffcf98')


def tanzboden():
    """Couples on a wooden floor under bulbs, at the bend of the quay."""
    f = city_parts()
    x,d = promenade(33.6,5.9)
    g = Teil(f,x,d,ebene,quay_angle)
    r = 3.25
    lathe(g,0,0,[(-.02,r),(.13,r)],teak,8,pi/8)
    kranz(g,r*.93,r*1.02,.128,.19,pi/8,pi/8+2*pi,8,'9a6a3e')
    for k in range(-10,11):
        y = .28*k
        g.block(0,y,.1335,2*min(r*.9,r*1.27-abs(y)),.02,.007,'a97b4a')
    ecken = [(r*.97*cos(pi/8+k*pi/4),r*.97*sin(pi/8+k*pi/4)) for k in range(8)]
    for x,y in ecken:
        g.vertical(x,y,-.03,2.35,.035,'6b4a33',n=6)
        g.vertical(x,y,2.34,2.44,.06,light,n=6)
    for k in range(4):
        lichter(g,(*ecken[k],2.3),(*ecken[k+4],2.3),27,.2)
    for k in range(8):
        lichter(g,(*ecken[k],2.28),(*ecken[(k+1)%8],2.28),11,.09)
    paare = [(0,0)]+[(1.12*cos(k*2*pi/6+.2),1.12*sin(k*2*pi/6+.2)) for k in range(6)]
    paare += [(2.15*cos(k*2*pi/10),2.15*sin(k*2*pi/10)) for k in range(10)]
    kleider = ['c8302a','f2c14e','e58a9a','f4efe2','3e8f8a','a83e62','e4703a','6a4c93','2f6d9a']
    for k,(x,y) in enumerate(paare):
        t = leute.uniform(0,2*pi)
        x,y = x+leute.uniform(-.12,.12),y+leute.uniform(-.12,.12)
        m = kleider[k%9]
        mensch(g,x-.14*cos(t),y-.14*sin(t),.135,t,'tanzt',.55,oben=leute.choice(['fff8ea','2f3f5e','2b2d33','8a3a2c']),hose=leute.choice(['2b2d33','443b3a','293445']))
        mensch(g,x+.14*cos(t),y+.14*sin(t),.135,t+pi,'tanzt',.52,oben=m,rock=m)
    for k in range(8):                                   # benches round the floor
        if k in (1,5):
            continue
        t = k*pi/4
        b = Teil(g,3.55*cos(t),3.55*sin(t),0,t+pi,1.25)
        bank(b,0,0,0,0,3,1.05)
    for t,q in ((.9,3.6),(1.1,3.75),(4.,3.7),(3.75,3.6),(3.9,4.),(5.5,4.1)):
        mensch(g,q*cos(t),q*sin(t),0,t+pi+leute.uniform(-.4,.4),'steht',.53)
    f.draw('Tanzboden',0,0,0)
    lamp('Tanzboden',xyz(*g.at(0,0,1.95)),24.,.7,'ffc98c')


def theater():
    """The round wooden theatre: benches and a roofed gallery about an open stage, seen over its low front."""
    group('13  •  Theater im Park')
    f = city_parts()
    x,d = -13.4,-56.
    g = Teil(f,x,d,ebene,0.)
    holz_ = ['b47a45','a8693a','c08a53','9a5f35']
    lathe(g,0,0,[(-.02,4.45),(.05,4.45)],teak,24)
    a0,a1 = radians(-28),radians(208)
    for k,(r,h) in enumerate(((2.05,.24),(2.6,.5),(3.15,.76))):
        kranz(g,r,r+.56,.045,h,a0,a1,16,holz_)
    for p,q in ((a1,radians(246)),(radians(-66),a0)):     # the arms of the horseshoe
        kranz(g,2.05,2.61,.045,.24,p,q,3,holz_)
        kranz(g,3.6,3.68,.045,.62,p,q,3,holz_)
    kranz(g,3.7,4.5,1.2,1.28,a0,a1,16,holz_)               # gallery
    kranz(g,3.7,3.76,.76,1.2,a0,a1,32,['a8693a','8f5630'])
    kranz(g,3.71,3.75,1.42,1.46,a0,a1,16,'d9b06a')
    kranz(g,4.46,4.52,.0,2.55,a0,a1,48,['a8693a','9a5f35','b47a45'])
    kranz(g,3.42,4.75,(2.3,2.74),(2.35,2.79),a0,a1,16,['8f5b38','a56b41'])
    for t in (a0,a1):                                    # boards close the ends below the gallery
        c,s = cos(t),sin(t)
        g.add([(r*c+q*s,r*s-q*c,z) for z in (.045,1.2) for r,q in ((3.7,-.03),(4.47,-.03),(4.47,.03),(3.7,.03))],
              [(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],holz_[1])
    kranz(g,4.02,4.1,2.545,2.585,a0,a1,16,'6f4528')
    n = 16
    for k in range(n+1):
        t = a0+(a1-a0)*k/n
        g.vertical(3.72*cos(t),3.72*sin(t),.05,2.38,.04,'6f4528',n=5)
        if k<n:                                          # braces and bulbs under the eaves
            t += .5*(a1-a0)/n
            g.block(3.72*cos(t),3.72*sin(t),1.34,.03,.03,.16,'6f4528')
        for i in (0,.5):
            u = a0+(a1-a0)*min(1,(k+i)/n)
            g.vertical(3.4*cos(u),3.4*sin(u),2.2,2.28,.036,light,n=5)
    for r,z,p,q in ((2.36,.24,-64,244),(2.91,.5,-27,207),(3.46,.76,-27,207)):
        m = round(radians(q-p)*r/.3)
        for k in range(m+1):
            if leute.random()<.9:
                t = radians(p)+radians(q-p)*k/m
                mensch(g,r*cos(t),r*sin(t),z-.13,t+pi+leute.uniform(-.25,.25),'stuhl',.5)
    m = round((a1-a0)*4.05/.33)
    for k in range(m+1):
        if leute.random()<.86:
            t = a0+(a1-a0)*(k+.3)/(m+.6)
            mensch(g,3.98*cos(t),3.98*sin(t),1.28,t+pi+leute.uniform(-.3,.3),leute.choice(['steht','zeigt']),.5)
    # The stage with a balcony of its own.
    lathe(g,.1,-.2,[(.04,1.5),(.3,1.45)],'c9a06a',12,pi/12)
    for k in range(-4,5):
        g.block(.1,-.2+.29*k,.3045,2.*sqrt(max(.1,1.32**2-(.29*k)**2)),.02,.009,'a97b4a')
    for x in (-1.12,-.42):
        for y in (-.35,.2):
            g.vertical(x,y,.3,1.75,.035,'6f4528',n=5)
    g.block(-.77,-.08,1.02,.86,.7,.05,holz_[2])
    for y in (-.4,.24):
        g.block(-.77,y,1.2,.8,.03,.05,'d9b06a')
    rings(g,[[(-.77+x*a,-.08+y*a,z) for x,y in ((-.52,-.42),(.52,-.42),(.52,.42),(-.52,.42))] for a,z in ((1.,1.72),(1.,1.77),(.08,2.12))],'b8402f')
    for k in range(5):
        g.block(-.2+.1*k,.05,.92-.13*k,.12,.36,.03,holz_[0])
    mensch(g,-.72,.02,1.045,.6,'zeigt',.52,oben='f4efe2',rock='f4efe2')
    for x,y,t,o,r in ((.35,.3,2.6,'9c1323',None),(.75,-.35,1.9,'2f6d9a',None),(1.05,.15,2.3,'e9b44c','e9b44c'),(.3,-.75,1.6,'2b2d33',None)):
        mensch(g,x,y,.305,t,'zeigt',.54,oben=o,rock=r,hose='443b3a')
        if not r:                                        # a cloak
            q = Teil(g,x,y,.305,t,.54)
            q.add([(-.13,-.15,.8),(-.13,.15,.8),(-.24,.24,.12),(-.24,-.24,.12)],[(0,1,2,3),(3,2,1,0)],o)
    # The low fence in front with its gate.
    for p,q in ((246,263),(277,294)):
        kranz(g,3.9,3.96,.0,.42,radians(p),radians(q),3,holz_)
    for t in (263,277):
        x,y = 3.93*cos(radians(t)),3.93*sin(radians(t))
        g.vertical(x,y,0,1.7,.045,'6f4528',n=6)
        g.vertical(x,y,1.68,1.8,.06,light,n=6)
    lichter(g,(3.93*cos(radians(263)),3.93*sin(radians(263)),1.62),(3.93*cos(radians(277)),3.93*sin(radians(277)),1.62),6,.05)
    for x,y,t in ((-.15,-4.6,1.5),(.2,-4.8,1.7),(.55,-5.1,1.4),(-.5,-5.4,1.6),(-.75,-5.2,1.3),(1.1,-4.7,2.4)):
        mensch(g,x,y,0,t,leute.choice(['steht','geht']),.53)
    f.draw('Theater im Park',0,0,0)
    for t,palette in ((206,['a83e62','f2c14e']),(-26,['3f9aa3','f4efe2'])):
        x,d,z = g.at(4.5*cos(radians(t)),4.5*sin(radians(t)),2.5)
        rod(xyz(x,d,z),xyz(x,d,z+1.1),.025,weiss,n=5)
        tricolour('Theaterflagge',x,d,z+1.07,.62,palette,.15)
    lamp('Theater im Park',xyz(*g.at(.1,.3,2.05)),18.,.5,'ffcb90')


def wiese():
    """A lawn full of people with a playground and a paddling pool behind the beach."""
    group('13  •  Wiese')
    rand = [(-23.7,-38.6),(-20.6,-37.6),(-17.4,-38.5),(-15.9,-41.2),(-15.6,-45.),(-16.7,-49.3),(-18.6,-52.6),(-19.,-57.),(-17.4,-60.8),(-14.6,-62.4),
            (-12.9,-64.4),(-12.3,-68.),(-12.4,-72.),(-12.7,-76.),(-13.4,-80.4),(-14.2,-85.),(-15.1,-90.),(-16.,-95.),(-17.1,-100.),(-18.1,-105.4),
            (-19.1,-110.6),(-20.1,-116.),(-21.4,-124.),(-36.,-126.),(-35.,-100.),(-34.,-79.),(-28.,-76.8),(-24.6,-75.6),(-23.9,-68.),(-23.8,-52.)]
    flaeche('Wiese',rand,.004,'Monbijouwiese')
    weg = [(-11.2,-61.6),(-13.6,-64.6),(-14.4,-68.6),(-14.9,-73.),(-16.6,-78.6),(-19.8,-84.6),(-24.6,-89.6),(-30.,-93.),(-37.,-95.4)]
    links,rechts = [],[]
    for i,(x,d) in enumerate(weg):
        (a,b),(p,q) = weg[max(0,i-1)],weg[min(len(weg)-1,i+1)]
        l = hypot(p-a,q-b)
        links.append((x-(q-b)*.62/l,d+(p-a)*.62/l))
        rechts.append((x+(q-b)*.62/l,d-(p-a)*.62/l))
    flaeche('Parkweg',links+rechts[::-1],.008,'Parkweg')
    voll = [(-22.7,-40.6,.8),(-22.9,-52.2,.8),(-22.3,-60.4,.8),(-25.6,-80.2,.8),(-28.9,-84.4,.8),(-27.2,-94.,.8),(-18.6,-34.7,.6)]
    f = city_parts()

    # The paddling pool.
    px,pd = -19.5,-67.6
    ort = Teil(None,px,pd,ebene,.12)
    becken = fleck(ort,3.15,2.55,.4,40,.07)
    platte = fleck(ort,4.,3.3,.4,40,.05)
    flaeche('Planschbecken • Platten',platte,.012,stone)
    b = city_parts()
    b.face([(x,d,ebene+.05) for x,d in becken],'Planschbecken')
    b.draw('Planschbecken',0,0,0)
    saum(f,becken,.2,.12,'e9dfc9')
    voll.append((px,pd,4.5))
    p = Teil(f,px,pd,ebene,.12,1.25)
    for k in range(19):                                  # children in the water to their knees
        r,t = sqrt(leute.random())*.84,leute.uniform(0,2*pi)
        kind(p,2.2*r*cos(t),1.72*r*sin(t),-.035,leute.uniform(0,2*pi),leute.choice(['steht','geht','zeigt']))
    for x,y,m in ((-.9,.3,'e8513f'),(.7,-.5,'f2c14e'),(1.3,.5,'3e7d68')):          # swimming rings
        for k in range(8):
            t,u = k*pi/4,(k+1)*pi/4
            p.tube((x+.17*cos(t),y+.17*sin(t),.07),(x+.17*cos(u),y+.17*sin(u),.07),.05,m if k%2 else 'fff6e4',n=5)
        kind(p,x,y,-.03,leute.uniform(0,2*pi),'steht')
    for k in range(13):                                  # parents on the rim
        t = .25+k*2*pi/13+leute.uniform(-.1,.1)
        mensch(p,2.66*cos(t),2.14*sin(t),.095,t+pi,'kante')
    for t,m in ((.4,'cf4a38'),(1.5,'3f9aa3'),(2.6,'f2c14e'),(3.6,'cf4a38'),(5.7,'3f9aa3')):
        schirm(p,3.35*cos(t),2.75*sin(t),0,.62,.86,m,'fff6e4')
    for t in (.15,1.2,1.85,2.9,3.95,4.5,5.15,6.):
        q = Teil(p,3.3*cos(t),2.72*sin(t),0,t+pi)
        q.block(0,0,.016,.7,.34,.014,leute.choice(['f07f4f','3f9aa3','f2c14e','e2574a','fff6e4']))
        mensch(q,.02,0,.02,0,leute.choice(['liegt','sitzt']))

    # The playground: a tower with a slide, swings, a climbing net and a seesaw on sand.
    sx,sd = -19.4,-45.3
    ort = Teil(None,sx,sd,ebene,.1)
    ring = fleck(ort,3.5,3.2,1.3,36,.06)
    flaeche('Spielplatz',ring,.012,'Strandsand')
    saum(f,ring,.1,.09,'a5794e')
    voll.append((sx,sd,4.2))
    g = Teil(f,sx,sd,ebene+.012,.1,1.3)
    t = Teil(g,-1.35,.45,0,.3)
    for x in (-.27,.27):
        for y in (-.27,.27):
            t.vertical(x,y,0,.98,.03,'b5773f',n=5)
    t.block(0,0,.5,.64,.64,.04,'e9b44c')
    rings(t,[[(-.42,-.42,.95),(.42,-.42,.95),(.42,.42,.95),(-.42,.42,.95)],[(-.03,-.03,1.36),(.03,-.03,1.36),(.03,.03,1.36),(-.03,.03,1.36)]],'cf4a38')
    for z in (.62,.74):
        t.block(0,.27,z,.56,.02,.025,'3e7d68')
        t.block(-.27,0,z,.02,.56,.025,'3e7d68')
    for y,w,z in ((0,.26,0),(-.14,.03,.05),(.14,.03,.05)):
        t.add([(.3,y-w/2,.52+z),(.3,y+w/2,.52+z),(1.25,y+w/2,.09+z),(1.25,y-w/2,.09+z),(.3,y-w/2,.48),(.3,y+w/2,.48),(1.25,y+w/2,.05),(1.25,y-w/2,.05)],
              [(0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(2,3,7,6)],'f2c14e')
    kind(t,0,0,.52,0)
    kind(t,.75,0,.34,0,'sitzt')
    s = Teil(g,1.05,1.05,0,-.1)
    for x in (-.95,.95):
        for y in (-.28,.28):
            s.tube((x,y,0),(x,0,.94),.028,'b5773f',n=5)
    s.tube((-1.05,0,.94),(1.05,0,.94),.028,'b5773f',n=5)
    for k,(x,y) in enumerate(((-.55,.1),(0,-.14),(.55,0))):
        for i in (-.08,.08):
            s.tube((x+i,0,.94),(x+i,y,.25),.008,iron,n=3)
        s.block(x,y,.245,.2,.09,.018,'2b2d33')
        if k<2:
            kind(s,x,y,.18,-pi/2,'stuhl')
    c = Teil(g,.4,-.85)
    c.vertical(0,0,0,1.3,.028,'d9612e',n=6)
    netz = [(.84*cos(k*pi/3),.84*sin(k*pi/3)) for k in range(6)]
    for k,(x,y) in enumerate(netz):
        c.tube((x,y,0),(0,0,1.24),.012,'2f6d9a',n=3)
        for h in (.28,.54,.8):
            i,j = netz[(k+1)%6]
            e = 1-h/1.24
            c.tube((x*e,y*e,h),(i*e,j*e,h),.01,'2f6d9a',n=3)
    kind(c,.42,-.2,.32,2.6)
    kind(c,-.35,.12,.42,-.3)
    e = Teil(g,-1.2,-.95,0,.5)
    e.tube((0,-.1,.0),(0,-.1,.16),.03,'2f6d9a',n=5)
    e.tube((-.7,-.1,.07),(.7,-.1,.27),.026,'e9b44c',n=4)
    kind(e,-.6,-.1,.05,0,'stuhl')
    kind(e,.6,-.1,.21,pi,'stuhl')
    for x,y,a in ((1.9,-.4,2.),(2.15,-.6,.3),(-.2,.1,1.),(-.45,.25,3.),(1.75,.3,4.)):
        kind(g,x,y,0,a,leute.choice(['sitzt','steht']))
    for x,y,a in ((-1.3,-2.,1.2),(.7,-2.15,1.6),(2.35,-1.35,2.3)):
        bank(g,x,y,0,a,2)
    for x,y,a in ((-.5,1.2,.3),(1.5,-1.3,2.),(-2.1,-.6,.4)):
        mensch(g,x,y,0,a)

    # A kiosk with café tables towards the bridge.
    x,d = promenade(4.9,4.7)
    k_ = Teil(f,x,d,ebene,-.2,1.2)
    lathe(k_,0,0,[(-.02,.62),(.42,.62)],'2f6f73',8,pi/8)
    lathe(k_,0,0,[(.42,.6),(.96,.6)],honey,8,pi/8)
    lathe(k_,0,0,[(.42,.72),(.46,.72)],'e8d3a4',8,pi/8)
    for i in range(8):
        a = pi/8+i*pi/4
        k_.vertical(.61*cos(a),.61*sin(a),.42,.98,.03,weiss,n=4)
        t = a+pi/4
        for j in range(2):
            p0,p1 = a+(t-a)*j/2,a+(t-a)*(j+1)/2
            k_.face([(1.02*cos(p0),1.02*sin(p0),.96),(1.02*cos(p1),1.02*sin(p1),.96),(0,0,1.46)],'cf4a38' if j else 'fff1d8')
            k_.face([(1.02*cos(p0),1.02*sin(p0),.88),(1.02*cos(p1),1.02*sin(p1),.88),(1.02*cos(p1),1.02*sin(p1),.96),(1.02*cos(p0),1.02*sin(p0),.96)],'cf4a38' if j else 'fff1d8')
    k_.vertical(0,0,1.44,1.62,.05,weiss,.02,n=6)
    for x,y in ((.85,-.35),(1.05,-.6),(1.25,-.85)):
        mensch(k_,x,y,0,2.2)
    for u,i,n,m in ((1.8,3.2,3,'f7efdc'),(4.4,2.95,2,'cf4a38'),(7.6,3.3,4,'f7efdc'),(8.6,5.6,3,'cf4a38'),(11.4,3.4,3,'f7efdc'),(12.2,5.8,4,'3f9aa3'),(15.2,3.6,2,'cf4a38'),(16.6,5.6,3,'f7efdc'),(1.2,5.8,2,'3f9aa3')):
        q = Teil(f,*promenade(u,i),ebene,leute.uniform(0,1.5),1.25)
        tisch(q,0,0,0,n)
        schirm(q,0,0,0,.64,.9,m,None if m=='f7efdc' else 'fff1d8')

    # Rugs on the lawn, and games between them.
    def frei(x,d,r):
        return (all(hypot(x-a,d-b)>r+c for a,b,c in voll) and
                all(hypot(x-a-(p-a)*t,d-b-(q-b)*t)>r+.7 for (a,b),(p,q) in zip(weg,weg[1:]) for t in (0,.25,.5,.75,1)))
    def drin(x,d):
        links = 0
        for (a,b),(p,q) in zip(rand,rand[1:]+rand[:1]):
            if (b>d)!=(q>d) and x<a+(p-a)*(d-b)/(q-b):
                links += 1
        return links%2
    for x,d,m in ((-22.6,-102.4,3),(-17.6,-81.,2)):       # ball games
        g = Teil(f,x,d,ebene,.4,1.25)
        for k in range(5 if m==3 else 4):
            t = k*2*pi/(5 if m==3 else 4)
            mensch(g,1.25*cos(t),1.*sin(t),0,t+pi+leute.uniform(-.5,.5),leute.choice(['geht','steht','zeigt']))
        g.tube((.1,.05,.03),(.1,.12,.03),.05,'f4efe2',n=7)
        voll.append((x,d,1.9))
    zahl = 0
    for k in range(2600):
        x,d = leute.uniform(-30.5,-12.),leute.uniform(-119.,-38.)
        if zahl<118 and drin(x,d) and frei(x,d,.82) and all(drin(x+i,d+j) for i in (-.8,.8) for j in (-.8,.8)):
            decke(Teil(f,x,d,ebene+.004,0,1.25),0,0,0,leute.uniform(-.5,.5),leute.choice([2,2,3,3,4]),leute.choice([0,0,1,2]))
            voll.append((x,d,.7))
            zahl += 1
    for (x,d),(p,q) in zip(weg,weg[1:]):                 # strollers on the path
        a = atan2(q-d,p-x)
        for t in (.2,.6):
            if leute.random()<.8:
                for j in range(leute.choice([1,2,2])):
                    mensch(f,x+(p-x)*t+.3*j*sin(a)-.15*sin(a),d+(q-d)*t-.3*j*cos(a),ebene+.01,a+(pi if t>.4 else 0),'geht',.53)
    f.draw('Wiese • Gäste',0,0,0)
    # On the river walk.
    f = city_parts()
    for u,i,a in ((3.,.9,0),(12.6,1.9,pi),(20.2,1.3,0),(27.4,1.8,pi),(37.2,1.5,0)):
        rad(Teil(f,*promenade(u,i),.168,quay_angle+a,1.3),0,0,0,0,leute.choice(['b8402f','2f6d9a','3e7d68']))
    for u in (6.2,18.4,30.6,41.8):
        bank(Teil(f,*riverside(u,2.15),.168,turn_angle+pi/2,1.25),0,0,0,0,leute.choice([1,2,3]),1.05)
    for u in (9.4,17.1,24.8):
        bank(Teil(f,*promenade(u,2.15),.168,quay_angle+pi/2,1.25),0,0,0,0,2,1.05)
    for k in range(17):                                  # and beside the sand, where the lawn begins
        lage,u = (promenade,2.4+5.2*k) if k<7 else (riverside,3.6+4.4*(k-7)) if k<13 else (riverside,8.+9.5*(k-13))
        a = (quay_angle if k<7 else turn_angle)+leute.choice((0,pi))+leute.uniform(-.2,.2)
        for j in range(leute.choice([1,2,2])):
            mensch(f,*lage(u,(1.45 if k<13 else 10.7)+.3*j),.168 if k<13 else ebene,a,'geht',.54)
    f.draw('Uferweg',0,0,0)


def ware(f,u,v,w,l,b,n):
    """Books in piles and rows, prints, small frames and records."""
    for k in range(n):
        x,y = u+l*((k+.5)/n-.5)+leute.uniform(-.015,.015),v+leute.uniform(-.4,.4)*b
        m,s = leute.choice(BUNT),leute.random()
        if s<.4:                                         # a row of spines
            for i in range(5):
                h = .1+.02*leute.random()
                f.block(x-.05+.025*i,y,w+h/2,.02,.1,h,leute.choice(BUNT))
        elif s<.72:                                      # a pile
            h = leute.uniform(.03,.09)
            f.block(x,y,w+h/2,.1,.13,h,m)
        elif s<.9:                                       # a framed print leaning back
            f.block(x,y,w+.09,.14,.024,.18,'a9803c')
            f.block(x,y-.014,w+.09,.11,.008,.145,m)
        else:
            f.block(x,y,w+.012,.16,.12,.02,'fff8ea')


def bild(f,u,v,w,l,h,way=-1):
    """A painting in its frame, seen from the side of -v, or +v with way 1."""
    f.block(u,v,w,l,.024,h,leute.choice(['a9803c','4a3a30','e9dfc9','2b2d33']))
    himmel,land,punkt = leute.choice([('9fc3d6','6f8f4a','e9b44c'),('f0c08a','7a4a5c','fff1d8'),('f4efe2','c8402f','2f3f5e'),
                                      ('5f86a8','2f4a6a','f4efe2'),('e9c46a','b8402f','2b2d33'),('cfe0d8','3e7d68','d9732e')])
    y = v+.014*way
    f.block(u,y,w+.12*h,.84*l,.008,.58*h,himmel)
    f.block(u,y,w-.3*h,.84*l,.008,.26*h,land)
    f.block(u+.16*l,y+.006*way,w+.02*h,.2*l,.006,.3*h,punkt)


def bude(f,m,s):
    """A stall under a pitched cloth. The table faces the river at -v, paintings hang at the end and the back."""
    for x in (-.86,.86):
        for y in (-.5,.5):
            f.tube((x,y,-.03),(x,y,.94),.015,'b9bfc2',n=4)
    n = 10
    for i in range(n):
        x,X = -.97+.194*i,-.97+.194*(i+1)
        c = s if i%2 else m
        f.face([(x,-.66,.88),(X,-.66,.88),(X,0,1.2),(x,0,1.2)],c)
        f.face([(x,0,1.2),(X,0,1.2),(X,.66,.88),(x,.66,.88)],c)
        f.face([(x,-.66,.79),(X,-.66,.79),(X,-.66,.88),(x,-.66,.88)],c)
        f.face([(X,.66,.79),(x,.66,.79),(x,.66,.88),(X,.66,.88)],c)
    for x,way in ((-.97,1),(.97,-1)):
        f.face([(x,-.66,.88),(x,0,1.2),(x,.66,.88)][::way],s)
    f.block(0,-.24,.15,1.62,.5,.3,leute.choice(['8a3350','35528a','3e6a54','c9b79a','f4ead6']))
    f.block(0,-.24,.306,1.66,.54,.016,'c79c68')
    ware(f,0,-.24,.314,1.54,.36,9)
    f.block(0,.5,.52,1.7,.02,.72,'6b5a4a')
    for k in range(4):
        bild(f,-.63+.42*k,.482,.6+.05*(k%2),.33,.3)
    f.block(.9,.02,.5,.02,.86,.66,'6b5a4a')               # the end wall towards the viewer
    q = Teil(f,.915,.02,0,pi/2)
    for y in (-.2,.2):
        bild(q,y,-.012,.6,.33,.36)
    f.vertical(0,-.1,.86,.93,.05,light,n=6)
    mensch(f,leute.uniform(-.4,.4),.2,0,-pi/2+leute.uniform(-.3,.3),'zeigt')


def kunstmarkt():
    """The art and book market along the right quay, with cafés in front of the houses."""
    group('13  •  Kunstmarkt')
    f = city_parts()
    tuch = [('fbf6ea','fbf6ea'),('cf4a38','fff6e8'),('fbf6ea','efe4cc'),('2f6d9a','fff6e8'),('fbf6ea','fbf6ea'),('3e7d68','fff6e8'),('e9b44c','fff6e8')]
    stand = []
    for k in range(14):
        u = 3.9+3.02*k+(.5 if k>4 else 0)+(.5 if k>9 else 0)
        stand.append(u)
        g = Teil(f,*markt(u,3.25),.155,landing_angle+leute.uniform(-.03,.03),1.25)
        bude(g,*tuch[k%7])
        for i in range(leute.choice([2,3,3])):           # people at the table
            mensch(g,leute.uniform(-.75,.75),-.72-leute.uniform(0,.22),0,pi/2+leute.uniform(-.5,.5),leute.choice(['steht','zeigt','steht']))
        x = 1.21                                         # crates of books or an easel in the gap
        if k%3==1:
            for y in (-.42,-.1):
                g.block(x,y,.07,.24,.26,.13,'a9743f')
                ware(g,x,y,.12,.2,.1,2)
        elif k%3==2:
            q = Teil(g,x,-.35,0,.35)
            for i in (-.13,.13):
                q.tube((i,-.03,0),(0,.04,.62),.012,'8a5a35',n=3)
            q.tube((0,.24,0),(0,.05,.6),.012,'8a5a35',n=3)
            bild(q,0,-.02,.42,.34,.42)
    # Tables without a roof along the inner aisle, painters with their easels, readers.
    for k in range(9):
        u = 5.4+4.35*k
        g = Teil(f,*markt(u,7.3+.35*sin(2.1*k)),ebene,landing_angle+leute.uniform(-.2,.2),1.25)
        if k%3==2:
            for i in range(3):                           # easels in a loose row and their painter
                q = Teil(g,-.6+.6*i,.1*(-1)**i,0,.3*i-.4)
                for j in (-.14,.14):
                    q.tube((j,-.03,0),(0,.04,.7),.012,'8a5a35',n=3)
                q.tube((0,.26,0),(0,.05,.66),.012,'8a5a35',n=3)
                bild(q,0,-.02,.46,.42,.5)
            mensch(g,.1,-.55,0,pi/2,'zeigt')
            mensch(g,-.62,-.72,0,1.2)
            mensch(g,.72,-.66,0,1.9)
        else:
            g.block(0,0,.15,1.5,.5,.3,leute.choice(['8a3350','35528a','3e6a54','c9b79a','f4ead6','b8402f']))
            ware(g,0,0,.3,1.42,.38,9)
            if k%2:
                schirm(g,.1,.2,0,.86,1.12,'fbf6ea',None if k%4==1 else 'cf4a38')
            mensch(g,leute.uniform(-.3,.3),.42,0,-pi/2,'stuhl')
            for i in range(leute.choice([2,3])):
                mensch(g,leute.uniform(-.7,.7),-.48-leute.uniform(0,.2),0,pi/2+leute.uniform(-.5,.5),leute.choice(['steht','zeigt']))
    # Café tables before the houses and at the corner by the bridge.
    for k,(u,i,m) in enumerate(((3.2,10.4,'fbf6ea'),(5.6,11.4,'cf4a38'),(7.8,10.,'fbf6ea'),(10.2,10.9,'cf4a38'),(12.8,10.2,'fbf6ea'),(15.4,10.9,'cf4a38'),
                                (-1.5,.9,'fbf6ea'),(-3.5,2.2,'cf4a38'),(-1.8,3.1,'fbf6ea'),(-3.4,4.7,'fbf6ea'),
                                (26.4,11.2,'fbf6ea'),(29.,10.4,'cf4a38'),(37.4,10.6,'fbf6ea'),(40.2,9.9,'cf4a38'))):
        q = Teil(f,*markt(u,i),ebene+.01,leute.uniform(0,1.5),1.25)
        tisch(q,0,0,0,(3,4,2,4,3)[k%5])
        schirm(q,0,0,0,.64,.92,m,None if m=='fbf6ea' else 'fff1d8')
    # An advertising column, a Berlin invention, at the head of the row.
    x,d = markt(.9,4.9)
    lathe(f,x,d,[(ebene-.02,.5),(ebene+.2,.5)],'5b6a62',12)
    for k in range(12):
        a,b = k*pi/6,(k+1)*pi/6
        for z0,z1,m in ((.2,1.,BUNT[(5*k//2)%12]),(1.,1.75,BUNT[(3*k//2+4)%12])):
            f.face([(x+.43*cos(a),d+.43*sin(a),ebene+z0),(x+.43*cos(b),d+.43*sin(b),ebene+z0),
                    (x+.43*cos(b),d+.43*sin(b),ebene+z1),(x+.43*cos(a),d+.43*sin(a),ebene+z1)],m)
    lathe(f,x,d,[(ebene+1.75,.52),(ebene+1.85,.5),(ebene+2.05,.2),(ebene+2.3,.03)],'5b6a62',12)
    # People between the rows.
    for k in range(34):
        u,i = leute.uniform(1.5,45.5),leute.choice((leute.uniform(5.,6.2),leute.uniform(5.,6.2),leute.uniform(8.4,9.4)))
        a = landing_angle+leute.choice((0,pi))+leute.uniform(-.3,.3)
        for j in range(leute.choice([1,2,2])):
            mensch(f,*markt(u,i+.28*j),ebene,a,'geht',.53)
    for u,i,a in ((8.6,9.2,.3),(19.6,9.,2.),(20.1,9.2,2.1),(34.2,9.4,.6),(34.7,9.3,.7),(43.6,8.6,1.2),(44.2,8.7,1.3)):
        rad(Teil(f,*markt(u,i),ebene,a,1.3),0,0,0,0,leute.choice(['b8402f','2f6d9a','3e7d68','2b2d33']),False)
    for u,i,a in ((17.8,8.8,pi/2),(23.2,9.4,-pi/2),(32.,8.9,pi/2),(45.4,5.2,-pi/2)):
        bank(Teil(f,*markt(u,i),ebene,landing_angle+a,1.25),0,0,0,0,2,1.05)
    f.draw('Kunstmarkt',0,0,0)
    for u in (stand[2]+1.5,stand[8]+1.5):
        lamp('Kunstmarkt',xyz(*markt(u,1.5),1.35),13.,.5,'ffcf98')


def umriss(l,w,bow=.3,stern=.8,n=5):
    """Half breadths of a hull from the stern to the stem and back."""
    side = [(-.5*l,.5*w*stern),(-.36*l,.5*w)]
    side += [((.5-bow+bow*k/n)*l,.5*w*(1-(k/n)**2.1)) for k in range(n)]
    return [(x,-y) for x,y in side]+[(.5*l,0)]+[(x,y) for x,y in side[::-1]]


def rumpf(f,l,w,rows,bow=.3,stern=.8,sheer=0.):
    """Shells stacked along the height: rows of (height and size pairs, colour)."""
    shape = umriss(l,w,bow,stern)
    for profile,m in rows:
        rings(f,[[(x*k,y*k,z+sheer*max(0,x/l+.1)**2*(z>.05)) for x,y in shape] for z,k in profile],m)


def kielwasser(f,l,w,reach,power=1.):
    """Broken white water: two arms from the bow, a wash behind the stern. The bow is at +u."""
    count = [0]
    def flocke(x,y,a,long,wide):
        count[0] += 1                                    # neighbours never share a level
        c,s,z = cos(a),sin(a),.03+.035*(count[0]*.618034%1)
        f.face([(x+i*c-j*s,y+i*s+j*c,z) for i,j in
                [(-.5*long,0),(-.05*long,-.5*wide),(.5*long,0),(.05*long,.5*wide)]],'Gischt')
    for s in (-1,1):
        n = round(17*power*reach**.5)
        for k in range(n):
            t = ((k+leute.random())/n)**1.35
            x = .47*l-t*reach
            y = s*(.5*w*min(1,.25+5*t)+.34*t*reach+leute.uniform(-.05,.05)*(1+4*t))
            flocke(x,y,s*-.36+leute.uniform(-.12,.12),(.62-.34*t)*leute.uniform(.6,1.2)*w**.4,.1*(1-.62*t)*leute.uniform(.6,1.3))
    n = round(30*power*reach**.5)
    for k in range(n):
        t = ((k+leute.random())/n)**1.2
        flocke(-.5*l-t*reach,leute.gauss(0,.2*w*(1+1.1*t)),leute.uniform(-.16,.16),
               (.66-.3*t)*leute.uniform(.5,1.2)*w**.4,(.13-.07*t)*leute.uniform(.6,1.4))


def spreeboot(f,l,w,farbe,dach=None):
    """A flat excursion boat: a long saloon of glass under an open deck full of people. The bow is at +u."""
    rumpf(f,l,w,[([(-.15,.96),(.07,.985)],farbe),([(.06,.99),(.3,1.005),(.44,1.012)],weiss),
                 ([(.36,1.018),(.42,1.02)],farbe),([(.435,.985),(.452,.975)],teak)],.2,.9,.22)
    a,b = -.41*l,.2*l
    f.block((a+b)/2,0,.7,b-a,.82*w,.54,weiss)
    n = round((b-a)/.55)
    for s in (-1,1):
        for k in range(n):
            f.block(a+(k+.5)*(b-a)/n,s*(.41*w+.006),.73,(b-a)/n-.08,.024,.34,leute.choice(scheiben))
    for y in (-.25,0,.25):
        f.block(b+.006,y*w,.73,.024,.21*w,.34,leute.choice(scheiben))
    p,q = -.465*l,.225*l
    f.block((p+q)/2,0,1.,q-p,.95*w,.06,weiss)
    f.block((p+q)/2,0,1.036,q-p-.1,.9*w,.012,teak)
    for s in (-1,1):
        f.block((p+q)/2,s*.478*w,1.,q-p-.02,.022,.085,farbe)
        for z in (1.2,1.33):
            f.block((p+q)/2,s*.455*w,z,q-p-.06,.014,.014,weiss)
        m = round((q-p)/.62)
        for k in range(m+1):
            f.block(p+.03+(q-p-.06)*k/m,s*.455*w,1.18,.018,.018,.3,weiss)
            if k%2==0:
                f.block(p+.03+(q-p-.06)*k/m,s*.455*w,1.36,.045,.045,.06,light)
        for k in range(3):                               # life buoys on the rail
            archivolt(f,p+(q-p)*(.18+.31*k),s*(.455*w+.03)-.02,1.2,.055,.055,.035,.03,'e2603a',8,0,2*pi)
    for x in (p+.03,q-.03):
        for z in (1.2,1.33):
            f.block(x,0,z,.014,.9*w,.014,weiss)
    n = int((q-p-.7)/.54)
    for k in range(n):                                   # rows of seats, nearly all taken
        x = p+.5+.54*k
        for y in (-.26,.26):
            f.block(x-.06,y*w,1.15,.12,.36*w,.018,'35506b')
            f.block(x-.125,y*w,1.205,.016,.36*w,.09,'35506b')
        for y in (-.385,-.26,-.135,.135,.26,.385):
            if leute.random()<.92:
                mensch(f,x-.06,y*w,1.042,leute.uniform(-.5,.5),'stuhl',.5)
    for k in range(3):
        mensch(f,q-.16-.12*k,(-.3,.28,.02)[k]*w,1.042,leute.uniform(-.6,.6),'zeigt',.47)
    f.block(b+.075*l,0,.78,.055*l+.3,.5*w,.66,weiss)     # wheelhouse at the head of the saloon
    f.block(b+.075*l,0,1.,.055*l+.33,.51*w,.24,railglass)
    f.block(b+.075*l,0,1.135,.055*l+.44,.56*w,.045,farbe)
    f.block(b+.075*l,0,1.2,.04,.4,.07,headlight)
    for y,t in ((-.27,-.8),(-.12,.1),(.1,.1),(.27,.9)):   # guests on the bow
        mensch(f,.365*l+leute.uniform(-.1,.1),y*w,.48,t,leute.choice(['stuhl','steht']),.46)
    if dach:
        # An awning over the rear seats with a scalloped valance and a string of bulbs.
        for k in range(7):
            x = p+.14+.412*k
            m = dach if k%2==0 else 'fbf6ea'
            for s in (-1,1):
                y = .445*w*s
                f.face([(x-.206,0,2.054),(x-.206,y,1.882),(x+.206,y,1.882),(x+.206,0,2.054)][::-s],m)
                f.face([(x-.206,y,1.882),(x+.206,y,1.882),(x+.206,y,1.795),
                        (x+.118,y,1.725),(x,y,1.695),(x-.118,y,1.725),(x-.206,y,1.795)][::s],m)
        for s in (-1,1):
            for k in range(3):
                f.vertical(p+.12+1.28*k,s*.4*w,1.04,1.915,.022,weiss,n=4)
            f.vertical(q-.18,s*.444*w,1.04,1.916,.017,weiss,n=4)
            lichter(f,(p+2.68,s*.4*w,1.89),(q-.18,s*.444*w,1.909),13,.164)
        f.tube((p-.05,0,2.046),(p+2.81,0,2.046),.021,weiss,n=4)
        for u,h in ((p+1.28,1.765),(q-1.41,1.952)):
            lamp('Spree • Sommerabend',xyz(*f.at(u,0,h)),4.81,.39,'ffbd73')
    f.vertical(-.482*l,0,.44,1.95,.018,weiss,n=5)
    f.vertical(-.482*l,0,1.95,2.02,.03,light,n=5)


def lastkahn(f,l=10.6,w=1.95):
    """An old barge that stays at its berth: flower pots on the hatches, bicycles on deck, a table under a parasol. The bow is at +u."""
    rumpf(f,l,w,[([(-.15,.955),(.09,.985)],'8a3426'),([(.08,.99),(.44,1.01),(.54,1.02)],'1f2b33'),
                 ([(.53,1.03),(.6,1.03)],'dcc79a'),([(.58,.985),(.604,.975)],teak)],.2,.84,.42)
    f.block(.06*l,0,.74,.52*l,.62*w,.3,'e9dfc9')          # hatches, now a dwelling with small windows
    f.block(.06*l,0,.905,.54*l,.68*w,.035,'b98f5f')
    for s in (-1,1):
        for k in range(6):
            f.block((-.15+.084*k)*l,s*(.31*w+.006),.77,.3,.02,.14,honey if k%3 else railglass)
    x = -.36*l
    f.block(x,0,.95,1.6,.66*w,.72,'b8402f')
    f.block(x,0,1.14,1.62,.672*w,.24,amber)
    for k in (-.55,0,.55):
        for s in (-1,1):
            f.block(x+k,s*.34*w,1.14,.09,.03,.26,'fff1d8')
    f.block(x,0,1.33,1.82,.78*w,.05,'fff1d8')
    f.vertical(x-.5,.32,1.34,1.72,.05,'2b2d33',n=7)
    for k in range(5):                                   # bicycles on the hatches, locked to a rail
        rad(Teil(f,(-.155+.056*k)*l,-.15*w,.925,.3-.12*(k%2),1.5),0,0,0,0,['cf4a38','2f6d9a','e9b44c','f4efe2','d9612e'][k],False)
    for k in range(11):                                  # clay pots along the edges of the roof
        topf(f,(-.19+.05*k)*l,.26*w,.922,.085+.02*(k%3),[8,9,10,11,12][k%5])
        if k>6:
            topf(f,(-.19+.05*k)*l,-.28*w,.922,.08+.02*(k%2),[12,10,8,9][k-7])
    for u,s in ((.36,-1),(.36,1),(-.24,-1),(-.24,1)):
        kasten(f,u*l,s*.33*w,.6+.08*(u>0),.62,.17,.2,'8a5a35',[8,9,12],hoch=.3)
    tisch(f,.21*l,.02,.925,4,a=.4)
    schirm(f,.21*l,.02,.925,.72,.95,'f2c14e','fff6e4')
    mensch(f,.31*l,.1,.925,.4,'zeigt')
    mensch(f,.42*l,0,.68,.2,'kante')
    f.vertical(.4*l,0,.64,2.7,.032,'8a5a35',.02,n=6)
    lichter(f,(.4*l,0,2.6),(x+.6,0,1.6),24,.18)
    for k in range(6):
        f.tube(((-.34+.13*k)*l,-.515*w,.26),((-.34+.13*k)*l,-.56*w,.26),.12,'1f2024',n=9)


def floss(f):
    """A raft of logs with a hut and a stove pipe."""
    for k in range(9):
        y = -1.12+.28*k
        f.tube((-2.1-.08*(k%3),y,.03),(2.05+.09*(k%2),y,.03),.15,['8a6238','9c7142','7d5731'][k%3],n=8)
    f.block(0,0,.205,4.,2.36,.05,teak)
    for k in range(13):
        f.block(-1.84+.307*k,0,.2325,.024,2.32,.006,'a97b4a')
    g = Teil(f,-.55,.12,.23)
    f_,dunkel = 'b8763f','8f5630'
    g.block(0,0,.42,1.7,1.4,.84,f_)
    for k in range(9):
        for s in (-1,1):
            g.block(-.8+.2*k,s*.705,.42,.03,.02,.84,dunkel)
    for k in range(7):
        g.block(.857,-.6+.2*k,.42,.02,.03,.84,dunkel)
    for s in (-1,1):
        g.add([(-1.,s*.86,.78),(1.05,s*.86,.78),(1.05,0,1.24),(-1.,0,1.24),(-1.,s*.86,.73),(1.05,s*.86,.73),(1.05,0,1.19),(-1.,0,1.19)],
              [f[::s] for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(3,0,4,7))],'4f7360')
    for x,way in ((.85,1),(-.85,-1)):
        g.face([(x,-.7,.8),(x,.7,.8),(x,0,1.18)][::way],f_)
    g.block(.86,.2,.36,.03,.42,.68,'3f6f73')              # door
    g.block(.87,-.36,.5,.03,.36,.32,amber)
    g.block(-.2,-.712,.48,.46,.03,.32,amber)
    g.block(-.2,-.716,.48,.03,.036,.34,'fff1d8')
    for s in (-1,1):
        g.block(-.2+s*.345,-.743,.481,.194,.062,.383,'497468')
        for j in range(4):
            g.block(-.2+s*.345,-.784,.37+j*.074,.188,.026,.029,'659986')
    for j in range(12):
        a,t = j*pi/6,(j+1)*pi/6
        g.tube((.489+.192*cos(a),-.742,.536+.192*sin(a)),
               (.489+.192*cos(t),-.742,.536+.192*sin(t)),
               .05,weiss if j%3==0 else 'dc4127',n=6)
    lichter(g,(-.987,-.854,.733),(1.026,-.854,.733),10,.077)
    lamp('Spree • Hütte',xyz(*g.at(.71,-1.114,.609)),1.633,.18,'ffb75b')
    g.vertical(-.45,-.35,.95,1.72,.055,'2b2d33',n=8)      # stove pipe with its cap
    g.vertical(-.45,-.35,1.76,1.82,.1,'2b2d33',.03,n=8)
    for a in (0,2.1,4.2):
        g.tube((-.45+.05*cos(a),-.35+.05*sin(a),1.7),(-.45+.08*cos(a),-.35+.08*sin(a),1.78),.01,'2b2d33',n=3)
    for x in (.42,1.95):
        for y in (-1.08,1.08):
            f.vertical(x,y,.2,1.05,.03,'8a5a35',n=5)
    lichter(f,(.42,-1.08,1.03),(1.95,-1.08,1.03),8,.09)
    lichter(f,(1.95,-1.08,1.03),(1.95,1.08,1.03),10,.12)
    lamp('Spree • Floß',xyz(*f.at(1.355,.13,1.078)),3.45,.26,'ffbd74')
    tisch(f,1.15,.25,.232,3,a=.5)
    mensch(f,1.75,-.95,.23,-.9,'kante')
    f.tube((1.85,-1.02,.5),(2.7,-1.9,.95),.01,'d9c9a0',n=3)   # a fishing rod
    mensch(f,.72,-1.12,.23,-1.5,'kante')
    mensch(f,1.5,-1.1,.23,-1.6,'kante')
    kasten(f,-1.72,.7,.23,.5,.3,.2,'b5643c',[8,9,12],hoch=.32)
    f.block(-2.22,0,.3,.2,.22,.42,'cf4a38')               # outboard motor
    f.tube((-2.2,0,.4),(-1.75,.1,.52),.02,'2b2d33',n=4)


def polizeiboot(f,l=4.3,w=1.35):
    """A launch of the river police, dark blue under white, its lights on the roof."""
    blau = '1f3f73'
    rumpf(f,l,w,[([(-.1,.9),(.08,.97),(.3,1.02)],blau),([(.29,1.03),(.34,1.03)],'f4f1e6'),([(.33,.97),(.345,.95)],'c9cfd2')],.42,.9,.5)
    rings(f,[[(-.2*l*k,-.36*w*k,z),(.16*l*q,-.36*w*k,z),(.2*l*q,0,z),(.16*l*q,.36*w*k,z),(-.2*l*k,.36*w*k,z)] for z,k,q in ((.33,1.,1.),(.62,1.,.98))],'fbf7ec')
    rings(f,[[(-.19*l*k,-.35*w*k,z),(.155*l*q,-.35*w*k,z),(.19*l*q,0,z),(.155*l*q,.35*w*k,z),(-.19*l*k,.35*w*k,z)] for z,k,q in ((.62,1.,.98),(.92,.95,.7))],railglass)
    rings(f,[[(-.21*l*k,-.38*w*k,z),(.13*l*k,-.38*w*k,z),(.15*l*k,0,z),(.13*l*k,.38*w*k,z),(-.21*l*k,.38*w*k,z)] for z,k in ((.92,1.),(.98,.98))],'fbf7ec')
    for s in (-1,1):
        for x in (-.12,.02):
            f.block(x*l,s*.348*w,.77,.05,.03,.31,'fbf7ec')
        f.block(-.02*l,s*(.36*w+.006),.46,.34*l,.012,.07,blau)
        f.tube((.17*l,s*.36*w,.62),(.42*l,s*.12*w,.72),.013,weiss,n=4)
        f.vertical(.3*l,s*.24*w,.36,.68,.011,weiss,n=4)
    f.block(-.08*l,0,1.02,.09,.62*w,.05,'dfe3e2')
    for y in (-.24,.24):
        f.vertical(-.08*l,y*w,1.04,1.13,.05,'Blaulicht',n=8)
    f.vertical(-.17*l,0,.98,1.62,.014,weiss,n=4)
    f.block(-.17*l,0,1.4,.03,.3,.05,'dfe3e2')
    f.block(-.36*l,0,.42,.5,.6*w,.16,blau)
    mensch(f,-.3*l,.2*w,.345,.5,'steht',.46,oben=blau,hose='22314f')
    mensch(f,.27*l,-.05,.4,-.2,'steht',.46,oben=blau,hose='22314f')


def kanu(f,x,d,a,m,oben=(None,None)):
    """A canoe with two people."""
    g = Teil(f,x,d,river,a,1.35)
    rumpf(g,1.75,.34,[([(-.06,.72),(.06,.95),(.13,1.)],m),([(.128,.88),(.136,.86)],'8f6a45')],.42,.12,.12)
    for k,u in enumerate((-.42,.36)):
        mensch(g,u,0,.11,0,'sitzt',.42,oben[k])
        s = 1 if k else -1
        g.tube((u+.1,.02*s,.42),(u+.24,.3*s,.02),.011,'c79a63',n=3)
        g.block(u+.245,.31*s,.02,.03,.07,.14,'c79a63')


def schwan(f,x,d,a,k=1.25):
    g = Teil(f,x,d,river,a,k)
    g.tube((-.15,0,.05),(.1,0,.07),.065,'fbf7ec',.075,n=7)
    g.tube((-.14,0,.075),(-.26,0,.14),.055,'fbf7ec',.012,n=5)
    g.tube((.09,0,.09),(.17,0,.25),.026,'fbf7ec',.018,n=5)
    g.tube((.155,0,.262),(.225,0,.24),.026,'fbf7ec',.016,n=5)
    g.tube((.222,0,.241),(.262,0,.228),.012,'e2743a',.005,n=3)


scheiben = [railglass,railglass,transit[1],railglass,transit[0],transit[1]]


def auf_der_spree():
    """Boats of clearly different size on a loose line from the lower edge to the bridge."""
    group('13  •  Auf der Spree')
    schwarzrotgold = ['22232a','bc1c21','eeb936']
    for x,d,a,l,w,farbe,dach,weite in ((5.9,-103.6,radians(157),12.8,2.25,'2f6d9a',None,8.),
                                       (8.9,-68.,radians(-37),10.,2.,'c23a2e','c23a2e',6.),
                                       (20.4,-93.4,radians(168),10.4,2.05,'3e7d68',None,6.5),
                                       (1.6,-45.2,radians(113),8.4,1.8,'e9b44c','2f6d9a',4.6)):
        f = city_parts()
        g = Teil(f,x,d,river,a)
        spreeboot(g,l,w,farbe,dach)
        kielwasser(g,l,w,weite)
        f.draw('Spree • Ausflugsboot',0,0,0)
        tricolour('Spree • Flagge',*g.at(-.482*l,0,1.92),.5,schwarzrotgold,a)
    f = city_parts()
    x,d = markt(30.2,-1.45)
    kahn = Teil(f,x,d,river,landing_angle)
    lastkahn(kahn)
    for u in (-4.6,4.9):                                 # lines to the rings in the wall
        f.tube(kahn.at(u,.6,.66),(*markt(30.2+1.25*u,-.1),-.5),.016,'d8cbb0',n=4)
    f.draw('Spree • Lastkahn',0,0,0)
    f = city_parts()
    floss(Teil(f,1.9,-57.4,river,-.3,1.1))
    f.draw('Spree • Floß',0,0,0)
    f = city_parts()
    g = Teil(f,6.4,-52.4,river,radians(138),1.05)
    polizeiboot(g)
    kielwasser(g,4.3,1.35,3.6,.8)
    for x,d,a,m,o in ((1.2,-82.6,1.9,'cf4a38',('fff4da','2f3f5e')),(3.3,-84.8,1.7,'3e7d68',('d2603f','e9e4da')),(-.2,-85.6,2.05,'e9b44c',('456981','c8302a')),
                      (4.2,-34.4,2.5,'cf4a38',('e9e4da','3e7d68')),(5.2,-36.6,2.3,'2f6d9a',('f0d9a8','b05526'))):
        kanu(f,x,d,a,m,o)
    for x,d,a,k in ((9.6,-83.6,.4,1.3),(10.7,-84.5,.8,1.35),(8.4,-84.9,2.8,1.2),(-3.6,-106.2,.6,1.3),(-2.6,-107.2,.3,1.35),(-4.1,-108.3,1.2,1.15),(13.6,-112.6,2.9,1.3),(12.4,-113.6,2.6,1.25)):
        schwan(f,x,d,a,k)
    f.draw('Spree • kleine Boote',0,0,0)


town = bd.City('Mitte',2611,start=-1.,near=3.,far=106.,level=.1,top=.437,turn=-.17,
               cell=(10.,8.4),storey=.56,pitch=.41,haze=(.05,.42))


def at(u,d):
    """The ground at depth d that appears u metres right of the centre of the frame."""
    return lens.x+u/lens.scale(d,town.ground(lens.x,d)),d


def synagogue(h):
    """The New Synagogue: a gilded, ribbed dome on a tall drum, between two turrets."""
    b = city_parts()
    wall,trim = 'c08a63','e2c39a'
    b.block(0,.12*h,.19*h,.5*h,.56*h,.38*h,wall)
    b.block(0,.12*h,.39*h,.53*h,.59*h,.03*h,trim)
    for z in (.13,.26):
        b.block(0,-.162*h,z*h,.51*h,.012*h,.012*h,trim)
        for u in (-.17,-.1,-.035,.035,.1,.17):
            b.block(u*h,-.165*h,(z+.055)*h,.036*h,.012*h,.075*h,'honey')
    def cupola(x,y,z,r,k,n):
        curve = [(0,.98),(.2,1.1),(.55,1.12),(.95,.94),(1.3,.6),(1.5,.3),(1.62,.13)]
        lathe(b,x,y,[(z+r*q,r*s) for q,s in curve],gold,n)
        for i in range(k):
            a = i*2*pi/k
            for (q,s),(o,t) in zip(curve,curve[1:]):
                b.tube((x+r*s*1.01*cos(a),y+r*s*1.01*sin(a),z+r*q),
                       (x+r*t*1.01*cos(a),y+r*t*1.01*sin(a),z+r*o),.045*r,'fff0b8',n=4)
        lathe(b,x,y,[(z+1.6*r,.15*r),(z+1.95*r,.15*r),(z+1.96*r,.24*r),(z+2.2*r,.13*r),(z+2.6*r,.02*r)],gold,8)
    lathe(b,0,0,[(.38*h,.17*h),(.58*h,.165*h),(.585*h,.185*h),(.605*h,.185*h)],wall,16)
    for i in range(16):
        a = i*pi/8
        x,y = .169*h*cos(a),.169*h*sin(a)
        b.tube((x,y,.42*h),(x,y,.56*h),.018*h,'honey' if i%2 else trim,n=4)
    cupola(0,0,.605*h,.152*h,12,18)
    for sign in (-1,1):
        x,y = sign*.205*h,-.12*h
        b.block(x,y,.27*h,.115*h,.115*h,.54*h,wall)
        lathe(b,x,y,[(.54*h,.055*h),(.62*h,.052*h),(.62*h,.064*h),(.635*h,.064*h)],trim,8)
        cupola(x,y,.635*h,.052*h,6,10)
    return b


def volksbuehne(h):
    """The people's theatre, a grey bow of columns below a high fly tower."""
    b = city_parts()
    b.block(0,1.1*h,.36*h,2.5*h,2.*h,.72*h,'b9b1a5')
    b.block(0,1.4*h,.7*h,1.5*h,1.2*h,.6*h,'aaa298')
    lathe(b,0,.15*h,[(0,1.02*h),(.7*h,1.02*h),(.7*h,1.09*h),(.78*h,1.09*h)],'c5bdb0',20)
    for i in range(9):
        a = pi+(i+.5)*pi/9
        b.vertical(1.07*h*cos(a),.15*h+1.07*h*sin(a),0,.68*h,.045*h,'d8d1c4',n=6)
    b.block(0,1.4*h,1.02*h,.5*h,.08*h,.1*h,'c2412f')
    return b


def fountain(r):
    """Neptune's fountain in front of the town hall."""
    b = city_parts()
    lathe(b,0,0,[(0,1.16*r),(.062*r,1.16*r),(.072*r,1.02*r)],'cdb49b',28)
    lathe(b,0,0,[(.064*r,r),(.2*r,r),(.2*r,.9*r),(.12*r,.9*r)],'b0705c',28)
    lathe(b,0,0,[(.135*r,.899*r),(.14*r,.01*r)],'548da2',28)
    lathe(b,0,0,[(.1*r,.3*r),(.34*r,.2*r),(.5*r,.34*r),(.56*r,.3*r),(.57*r,.071*r),
                  (.72*r,.13*r),(.839*r,.162*r),(.86*r,.051*r),(.97*r,.085*r),(1.011*r,.027*r)],verde,11)
    def point(x,y,h):
        return (r*x,r*y,r*h)
    b.tube(point(-.13,0,.813),point(-.257,0,.889),.043*r,mint,n=5)
    b.tube(point(.111,0,.813),point(.24,-.1,.602),.041*r,mint,n=5)
    b.tube(point(-.271,0,.469),point(-.271,0,1.251),.021*r,mint,n=5)
    for s in (-1,1):
        b.tube(point(-.271,0,1.067),point(-.271+.08*s,0,1.131),.02*r,brass,n=4)
        b.tube(point(-.271+.08*s,0,1.131),point(-.271+.093*s,0,1.219),.019*r,brass,n=4)
    stream = bd._spark('a9d7e0',1.69)
    for i in range(4):
        a = i*pi/2+.5
        c,s = cos(a),sin(a)
        b.tube(point(.62*c,.62*s,.1),point(.55*c,.55*s,.46),.11*r,verde,.05*r,n=5)
        b.tube(point(.95*c,.95*s,.217),point(.93*c,.93*s,.415),.078*r,verde,n=6)
        b.vertical(.93*r*c,.93*r*s,.397*r,.511*r,.061*r,mint,.032*r,n=5)
        for j in range(9):
            t = j/8
            u = .561+.304*t
            q = point(u*c,u*s,.446-.294*t+.853*t*(1.-t))
            if j:
                b.tube(p,q,.017*r,stream,n=4)
            p = q
    return b


def traffic(road,width):
    """Cars and yellow double-deckers. Their lamps draw the street out into the distance."""
    seeds = Random(148)
    b = city_parts()
    head,tail = surface('Distance • headlights','ffe9c2',glow=4.2),surface('Distance • tail lights','e8402c',glow=3.1)
    for side in (-1,1):
        for lane in (.1,.215):
            d = -2.+seeds.uniform(0,2.)
            while d < 72.:
                (a,c),(e,g) = next((p,q) for p,q in zip(road,road[1:]) if p[1]<=d<=q[1])
                k = town.size(d)
                x = a+(e-a)*(d-c)/(g-c)+side*lane*width*k
                z = town.ground(x,d)+.08*k
                bus = lane>.2 and seeds.random()<.16
                w,l,h = (.27,1.05,.44) if bus else (.22,.5,.13)
                tone = 'ffbd19' if bus else seeds.choice(('e8e6e0','33383f','a7adb2','7e2f2a','34506e','c9c4b8'))
                b.block(x,d,z+(.03+h/2)*k,w*k,l*k,h*k,tone)
                b.block(x,d+(.04*l if bus else -.02*l*side)*k,z+(.03+h+.05)*k if not bus else z+.33*k,
                        w*(1.02 if bus else .84)*k,l*(1.01 if bus else .5)*k,(.1 if not bus else .1)*k,'smoke')
                for u in (-.33,.33):
                    b.block(x+u*w*k,d-(l/2+.01)*k,z+.11*k,.075*k,.03*k,.06*k,tail if side>0 else head)
                d += seeds.uniform(1.5,5.6)*max(.6,k)*(1.4 if bus else 1.)
    bd.put(b,'Mitte • traffic',0,0,0,haze=.12)


def horizon():
    """North-east of the cathedral. Right of its dome Karl-Liebknecht-Straße runs out past
    St Mary's and Alexanderplatz. Prenzlauer Berg rises on the left, Friedrichshain
    and Marzahn on the right, and the woods of the Barnim close the view."""
    group('12  •  Berlin bis zum Barnim')
    avenue = [(5.4,-4.),(6.1,5.),(6.7,13.),(7.2,22.),(7.6,36.),(7.6,55.),(7.1,80.),(6.3,106.)]
    for a,(x,d,r,h) in enumerate(((13.5,58.,7.,1.7),(18.5,62.,5.6,1.3))):
        town.hill(x,d,r,h)
    town.avenue(avenue,2.5)

    def stand(parts,u,d,turn=.3,**look):
        town.put(parts,*at(u,d),turn,**look)
    # Between the Spree and Alexanderplatz.
    stand(bd.church(5.5,0,wall='brick',roof='redtile'),5.2,16.2,-.61,name='Marienkirche • nave',flood=.3)
    stand(bd.tower(5.7,.82,wall='cdbfa6',head='helm',cap='copper',share=.6,storeys=3),4.72,12.6,-.61,
          name='Marienkirche • tower',flood=.4)
    stand(fountain(1.24),6.35,8.4,.2,name='Neptunbrunnen',flood=.21)
    # Leave the axis through the fountain free. The lower trees frame the Red Town Hall.
    for i,(u,d) in enumerate(((5.14,5.95),(5.09,8.36),(5.18,10.6),(7.62,6.11),(7.69,8.75),(7.77,11.21))):
        x,y = at(u,d)
        linden(x,y,town.ground(x,y),1.95+.26*cos(i*2.7),1.41,well=False)
    leaves.flush('Rathausforum • Linden')['breeze'] = .31
    town.reserve(*at(6.2,5.5),7.6,11.,-.1)
    fernsehturm(*at(5.82,24.5))
    rathaus(*at(7.72,14.6),-.2)
    stand(bd.skyscraper(4.9,1.75,.75,style='glass',crown='twin',tone='5d7186',pitch=.16,storey=.17),4.86,36.,.12,name='Park Inn')
    stand(bd.skyscraper(2.7,1.5,.6,style='ribbon',pitch=.2,storey=.22,tone='d9d2c4'),6.75,36.,-.5,name='Haus des Lehrers')
    stand(bd.skyscraper(4.4,.9,.8,style='fins',pitch=.16,storey=.2,tone='c7bda9'),7.35,43.,.2,name='Alexander Tower')
    # Spandauer Vorstadt and Prenzlauer Berg.
    stand(synagogue(5.6),-7.5,19.,.22,name='Neue Synagoge',flood=.45)
    stand(bd.church(5.6,1,wall='f1e6cf',head='tiers',cap='copper',storeys=3),-5.7,32.,.5,name='Sophienkirche',flood=.4)
    stand(volksbuehne(1.6),-3.35,42.,.15,name='Volksbühne',flood=.3)
    stand(bd.tower(3.,1.7,wall='c98a5c',head='tent',cap='tile',sides=16,share=.7,storeys=3,clock=False),-4.55,58.,.3,
          name='Wasserturm',flood=.3)
    stand(bd.church(4.9,1,wall='d9a86c',head='pyramid',cap='slate'),-8.75,46.,.7,name='Zionskirche',flood=.35)
    stand(bd.church(4.6,1,wall='redbrick',head='needle',cap='copper'),-3.3,66.,.6,name='Gethsemanekirche',flood=.35)
    dome = city_parts()
    lathe(dome,0,0,[(0,1.35),(.35,1.35)],'d8d2c8',18)
    lathe(dome,0,0,[(.35+1.15*sin(a),1.2*cos(a)) for a in (0,.3,.6,.9,1.2,1.45)],'zinc',18)
    stand(dome,-7.2,72.,.2,name='Planetarium')
    # Mitte south of the Spree, right of the phone's view.
    stand(bd.church(5.2,2,wall='brick',head='needle',cap='slate',slim=.9),10.6,13.,-.5,name='Nikolaikirche',flood=.35)
    stand(bd.domed(5.6,2.6,wall='d3c3a4',cap='slate',wings=2.2,drum=.42,portico=False),13.9,25.,-.1,name='Altes Stadthaus',flood=.35)
    stand(bd.domed(6.6,4.4,wall='ecd9b0',cap='5b5046',wings=2.2,ribs=True,drum=.22,gold=gold),12.6,2.6,-.19,
          name='Humboldt Forum',flood=.14)
    for i,(u,d) in enumerate(((16.6,12.),(18.4,9.),(20.2,13.),(17.9,18.),(19.9,21.))):
        stand(bd.skyscraper(4.5+.2*(i%2),1.5,.75,style='slab',tone=('d8cdbb','c9bfae')[i%2],pitch=.19,storey=.21),u,d,.25,
              name='Fischerinsel')
    for u in (10.7,11.5):
        stand(bd.tower(2.9,.8,wall='e6d3b0',head='dome',cap='copper',share=.68,storeys=4,clock=False),u,50.,.2,
              name='Frankfurter Tor',flood=.35)
    for u,h,k in ((15.4,4.6,3.),(15.95,4.6,0),(8.25,3.6,2.2),(8.6,3.6,0)):
        stand(bd.chimney(h,steam=k),u,48. if u>10 else 84.,name='Heizkraftwerk')

    traffic(avenue,2.5)
    seeds = Random(37)
    def kinds(x,d):
        if 3.8+.09*d < x < 12.5+.08*d and d < 21.:
            return 'park'
        if hypot(x-14.5,(d-59.)*1.2) < 7.5:
            return 'park'
        if d < 44.:
            return seeds.choice(('quarter',)*12+('square','park'))
        # The slabs of the eastern suburbs stand together, with older streets and gardens between them.
        u = x*lens.scale(d,town.ground(x,d))
        if d < 70.:
            return 'estate' if -13.5<u<-11. or 10.<u<13. else seeds.choice(('quarter',)*5+('park','square'))
        if -20.<u<-15.5 or -9.8<u<-7.3 or 1.2<u<3.6 or 9.2<u<11.2 or 17.<u<21.:
            return 'estate' if d < 98. or u < -15. or u > 16. else 'park'
        return seeds.choice(('quarter','villas','villas','park','industry' if x>20 else 'quarter'))
    town.fill(kinds=kinds,roof=('gable','mansard','flat','hip','gable'),
              walls=('efe0c4','e2c79c','d9b08c','e9e4d8','c9bcae','d8cbb8','cf9f7e'),
              roofs=('a9573f','b5654a','8d4d3c','7d6a60','74787f','8a8f96'),lamps=2,slabs=(5,6,8,11),leafy=.95,lit=.36)
    town.stats()

    barnim = bd.hills('Barnim',[(-34,.8),(-25,1.),(-17,.75),(-12,.95),(-6,.8),(-1,.7),(4,.8),(8.4,1.15),(10.4,.95),
                      (13,1.3),(16.5,.9),(22,1.05),(34,.8)],d=150.,foot=.4385,haze=.42,seed=5,rugged=.3,lights=60)
    bd.hills('Schorfheide',[(-34,1.35),(-24,1.1),(-15,1.4),(-8,1.15),(0,1.25),(6,1.1),(14,1.5),(24,1.3),(34,1.35)],
             d=186.,foot=.4375,haze=.58,sky=.12,seed=9,rugged=.3)
    for i,u in enumerate((-13.6,-12.5,-11.5,-5.2,-4.2,-3.1,16.6,17.7,18.9)):
        bd.put(bd.turbine(1.5+.1*(i%3),angle=.4+.7*i),f'Barnim • turbine {i}',*barnim.crest(u),haze=.4,paint=True)


def aerial_perspective():
    # The rows by the river share the air of the city behind them.
    for mat in bpy.data.materials:
        if not mat.name.startswith(('Berlin •','Town •')):
            continue
        nt = mat.node_tree
        n,link = nt.nodes.new,nt.links.new
        depth = n('ShaderNodeVectorMath')
        depth.operation = 'DOT_PRODUCT'
        depth.inputs[1].default_value = xyz(0,1,0)
        link(n('ShaderNodeNewGeometry').outputs['Position'],depth.inputs[0])
        factor = n('ShaderNodeMapRange')
        factor.inputs['From Min'].default_value = -16
        factor.inputs['From Max'].default_value = 3
        factor.inputs['To Max'].default_value = .05
        link(depth.outputs['Value'],factor.inputs[0])
        haze = n('ShaderNodeEmission')
        for frame,phase in moments:
            key(haze.inputs[0],'default_value',color(bd.AIR[phase]),frame)
        mix = n('ShaderNodeMixShader')
        link(factor.outputs[0],mix.inputs[0])
        link(nt.nodes['Principled BSDF'].outputs[0],mix.inputs[1])
        link(haze.outputs[0],mix.inputs[2])
        link(mix.outputs[0],nt.nodes['Material Output'].inputs['Surface'])


cathedral()
horizon()
spree()
bridge()
launch()
rooftops()
trees()
park()
visitors()
strandbar()
tanzboden()
theater()
wiese()
kunstmarkt()
auf_der_spree()
kronen.flush('Crown clusters • Uferpalmen')
aerial_perspective()
