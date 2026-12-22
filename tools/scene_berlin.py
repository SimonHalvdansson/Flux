"""Berlin from the Spree. Built by landscapes.py with city_kit street furniture."""
from random import Random
from civic import strollers
from hillside import aim_camera, color, foliage, key, moments

# Frame the dome, passing train and launch together. The TV tower peeks
# out to the right of the clock, above the line of the new riverfront.
distance, elevation = 294, 9.7
angle = elevation*pi/180
aim_camera(xyz(0,-distance*cos(angle),1.45+distance*sin(angle)),elevation)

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
            self.block(x,.176*w,z+dz,w,.043*w,.055*w,leaded)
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
            base = radial(a)*2.54+Z*5.78
            church.block(base,.314,.298,.34,cornice,a)
            pinnacle(church,base+Z*.165,.665)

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
                    (2.724,.072,pale),(2.987,.182,reveal),(3.119,.094,pale),(3.19,.082,cornice)]:
        church.block(v(0,0,h),9.02,6.28,w,mat)
        church.block(v(0,-3.24,h),3.68,1.268,w,mat)
        for sign in (-1,1):
            church.block(v(sign*3.54,-2.51,h),1.96,2.016,w,mat)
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
    lamp('Lantern',church.at(0,-.87,8.76),8.13,.226,'ffbb63')
    lamp('Dome wash',church.at(-3.06,-3.44,7.36),51,2.46,'ffe3b9',church.at(-.76,-1.99,7.15))
    lamp('Portal',church.at(0,-4.47,1.38),4,.35,'ffad56')


def fernsehturm():
    group('09  •  Fernsehturm')
    tower = Details(8.57,12.18,.256)
    sphere_z,r = 7.644,.893
    drum(tower,0,0,-.22,.405,7.16,concrete,48,.192)
    drum(tower,0,0,6.52,.243,.136,steel,48)
    drum(tower,0,0,6.63,.207,.359,steel,48,.309)
    for k in range(8):
        def point(i,j):
            a = (k+i/8)*pi/4
            t = j*pi/15-pi/2
            return tower.at(cos(a)*r*cos(t),sin(a)*r*cos(t),sphere_z+r*sin(t))
        grid_mesh('Silver sphere',8,15,point,steel)
    drum(tower,0,0,8.29,.261,.86,steel,32,.181)
    drum(tower,0,0,9.105,.088,1.826,white,16,.027)
    group('10  •  Facets and observation deck')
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
    tower.post(v(0,0,7.425),.219,.907,glass,n=48)
    for index in range(39):
        a = 2*pi*index/39
        tower.block(radial(a)*.908+Z*7.544,.117,.021,.11,rng.choice([amber,honey,dim]),a)
    for h,radius,m in [(7.426,.91,steel),(7.65,.916,steel),(8.43,.338,concrete),
                       (8.546,.372,steel),(8.662,.318,steel),(8.786,.31,steel),
                       (8.921,.298,steel),(9.052,.341,concrete)]:
        tower.post(Z*h,.043,radius,m,n=40)
    for j in range(16):
        p = radial(j*pi/8)*.279
        tower.post(p+Z*8.54,.51,.014,steel,n=6)
    for j in range(11):
        h = j*.166
        radius = .104-.062*j/11
        tower.post(Z*(9.114+h),.166,radius,red if j%2==0 else white,radius-.005,n=16)
    tower.draw('Fernsehturm • stainless tiles')
    ball(tower.at(0,0,10.976),(.053,.053,.073),ruby)
    for sign in (-1,1):
        lamp('Tower shaft',tower.at(1.49*sign,-2.13,4.33),39,2.01,'ffcd96',tower.at(.15*sign,0,6.11))
    lamp('Sphere wash',tower.at(-1.45,-2.64,7.37),33,1.91,'fff2cb',tower.at(-.34,-.57,7.77))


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
turn_end = (-14.9, -148)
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


def embankment(points,n,level=.136,m=pavement):
    """Stone-faced waterfront, with the first n edges at the river."""
    count = len(points)
    vs = [xyz(x,d,z) for z in (level,river-.44) for x,d in points]
    fs = [tuple(range(count)),tuple(reversed(range(count,count*2)))]
    for i in range(count):
        j = (i+1)%count
        fs.append((i,i+count,j+count,j))
    if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1]))<0:
        fs = [tuple(reversed(f)) for f in fs]
    mesh('Wharf',vs,fs,m)
    for a,b in zip(points[:n],points[1:]):
        # Larger courses on the near promenade keep the long wall lightweight.
        depth = .37 if a[0]>0 and a[1]<-23 else .536
        city_quay(*a,*b,level+.059,h=level-river+.35,depth=depth)


def spree():
    group('12  •  Spree banks')
    water(river,near=-151,setback=distance-focus+8)
    # The bridge spans a narrow reach between tree-lined embankments, then
    # the channel widens again towards the promenade and landing stage.
    embankment([(-54,-14.3),(-6,-14.41),(4.68,-16.1),(54,-29.91),(54,31),(-54,31)],3)
    embankment([(-12.64,-31.7),(-10.2,-21.9),(-10.2,-13.8),
                (-44,-13.8),(-44,-31.7)],2,.14)
    embankment([(6.33,-23.65),(3.11,-27.27),(4.69,-32.8),(22.8,-76.65),
                (46,-76.65),(46,-16),(5.37,-15.74),(5.37,-21.91)],4,.14)
    embankment([promenade(0),turn_start,turn_end,(-44,-148),(-44,-31.7)],2,.14)
    # End the handrails at the viaduct, clear of the sleepers and wheels.
    for a,b in [((-10.2,-14.38),(-6,-14.41)),((-6,-14.41),(4.68,-16.1)),
                ((-12.64,-31.7),(-10.637,-23.653)),
                ((4.822,-25.345),(3.11,-27.27)),((3.11,-27.27),(4.69,-32.8)),
                ((4.69,-32.8),(22.8,-76.65))]:
        city_rail(*a,*b,.19,.334,style='iron')
    city_rail(*promenade(0),*promenade(quay_length),.19,.449,style='picket')
    city_rail(*turn_start,*turn_end,.19,.449,style='picket')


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
        city_rail(start.x,start.y,end.x,end.y,.428,.326,style='picket' if side<0 else 'iron')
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
sky_glass = surface('Berlin • azure panes','80a1b2',.24,.48)
blinds = surface('Berlin • blinds','acafb4',.42,.16)
metal = surface('Berlin • aluminium','dadcdf',.38,.52)
district = [surface('Berlin • '+tone,tone,.64) for tone in
            ('a49687','bbb6b0','d2cbbc','c1b0a9','ddc6aa','c5bdb8','a79187')]


def districts():
    """Low-rise streets behind Alexanderplatz and the Reichstag."""
    group('12  •  Distant streets')
    seeds = Random(981)
    panes = (blinds,zinc,zinc,sky_glass,city_material('curtain'),city_material('honey'))
    for distance,w_min,h_min in ((25.4,.87,.65),(22.1,1.38,1.19),(19.05,2.12,1.83)):
        x = -46
        while x<45:
            w = w_min*seeds.uniform(1,1.82)
            d = distance+seeds.uniform(-.25,.25)
            # The old blocks all reached exactly the same line on screen:
            # their decreasing heights cancelled the rising viewing ray.
            h = h_min+seeds.uniform(.07,1.22)+.27*cos(x*1.36+d)
            b = Details(x+w*.5,d,.136,seeds.uniform(-.078,.078))
            b.block(Z*(h*.5),w,2.07,h,seeds.choice(district))
            b.block(Z*h,w+.04,2.11,.093,zinc)
            b.block(v(w*.21,.17,h+.084),.26*w,.97,.178,seeds.choice(district))
            if seeds.random()<.36:
                b.post(v(-.31*w,.196,h),seeds.uniform(.216,.502),.015,zinc,n=5)
            f = Front(b,v(0,-1.047,0))
            n = round(w/.24)
            for k in range(3):
                z = h-.211-k*.264
                f.block(0,.019,z,w*.943,.049,.154,zinc)
                for j in range(n):
                    f.block(w*((j+.5)/n-.5),.054,z,w*.604/n,.029,.133,seeds.choice(panes))
            b.draw('Mitte • city blocks')
            x += w+seeds.uniform(.235,.46)


def highrise(x,d,w,h,a,side):
    """A staggered glass and aluminium envelope with a glazed penthouse."""
    b = Details(x,d,.136,a)
    z = h-.438
    depth = w*.83
    group('09  •  High rise')
    solid(b,0,0,z*.5,w,depth,z,sky_glass)
    group('10  •  Curtain walls')
    b.block(Z*(z+.141),w*.71,depth*.78,.353,blinds)
    b.block(Z*(z+.359),w*.73,depth*.89,.073,metal)
    b.block(v(-w*.19,.23,z+.43),w*.236,.461,.174,zinc)
    b.block(v(w*.429,depth*.41,h*.49),.21*w,.354,h*.98,stone)
    for k in range(4):
        t = k*pi/2
        width,out = (depth,w) if k%2 else (w,depth)
        f = Front(b,radial(t)*out*.49,t)
        bays = round(width/.137)
        floors = round((z-1)/.247)
        for j in range(floors+1):
            h1 = z-j*(z-1)/floors
            f.block(0,.032,h1,width+.076,.084,.031,metal if side>0 or j%5==0 else zinc)
            if j<floors:
                for i in range(bays):
                    if rng.random()<.71:
                        m = rng.choice([sky_glass,sky_glass,zinc,blinds,blinds,city_material('honey')])
                        f.block(width*((i+.5)/bays-.5),.024,h1-.123,width/bays,.022,.191,m)
        for i in range(bays+1):
            f.block(width*(i/bays-.5),.053,z*.5,.016,.055,z,metal if side<0 else zinc)
        f.block(0,.028,z+.041,width+.084,.112,.085,joinery)
    b.draw('Alexanderplatz • curtain wall')


def reichstag():
    """Open steel meridians and terrace parapets on the distant glass dome."""
    b = Details(-8.59,13.94,.136,.12)
    group('09  •  Reichstag')
    solid(b,0,0,1.599,6.78,3.38,3.21,stone)
    for side in (-1,1):
        solid(b,side*2.811,0,1.771,1.213,3.86,3.55,stone)
    group('10  •  Reichstag glazing')
    for side in (-1,1):
        for h,w in [(3.26,1.26),(3.47,1.33)]:
            b.block(v(side*2.811,0,h),w,3.94,.093,joinery)
        b.block(v(side*2.811,0,3.61),1.114,3.241,.173,zinc)
        b.post(v(side*2.811,0,3.63),.62,.017,metal)
    b.block(Z*3.21,6.976,3.827,.142,joinery)
    for i in range(16):
        u = (i-7.5)*.271
        b.block(v(u,-1.71,2.659),.174,.106,.876,city_material('honey') if i%3 else zinc)
        b.post(v(u-.128,-1.786,2.176),.983,.039,joinery)
    def shell(i,j):
        a,t = i*pi/12,j*1.247/7
        return radial(a)*(1.412*cos(t))+Z*(3.28+1.121*sin(t))
    for i in range(24):
        for j in range(7):
            p,q,r,s = shell(i,j),shell(i+1,j),shell(i+1,j+1),shell(i,j+1)
            b.add([p,q,r,s],[(0,1,2,3)],sky_glass if (i+j)%5 else blinds)
            b.tube(p,s,.028,slate,n=5)
            b.tube(p,q,.026,slate,n=5)
    b.post(Z*4.337,.054,.461,metal,n=32)
    b.draw('Reichstag • glass and stone')


def rathaus():
    """The brick city hall and its square Italianate clock tower east of the island."""
    brick = surface('Berlin • Rathaus','c96a51',.68,texture=('803b31',(5,5,13),.013))
    tile = city_material('tile')
    plaster = city_material('sandstone')
    b = Details(13.622,14.87,.136,-.261)
    group('09  •  Rotes Rathaus')
    solid(b,0,0,1.356,6.83,2.91,2.711,brick)
    solid(b,0,-.914,3.592,1.456,1.456,3.299,brick)
    group('10  •  Rathaus clock')
    b.block(Z*2.751,6.981,3.066,.091,plaster)
    b.block(Z*2.832,6.874,3.041,.104,tile)
    b.block(Z*2.926,6.751,2.98,.087,zinc)
    for j in range(-7,8):
        if abs(j)>1:
            f = Front(b,v(j*.421,-1.455,0))
            f.window(0,1.955,.227,.599,city_material('honey') if j%3 else city_material('cool'))
    p = v(0,-.914,0)
    for z,w,h,m in [(3.119,1.55,.097,plaster),(3.215,1.53,.081,tile),(3.993,1.62,.091,plaster),
                    (4.081,1.56,.096,tile),(5.141,1.682,.091,plaster),(5.216,1.764,.063,tile),
                    (5.338,1.651,.186,brick),(5.446,1.702,.051,plaster),(5.513,1.31,.097,zinc)]:
        b.block(p+Z*z,w,w,h,m)
    for k in range(4):
        a = k*pi*.5
        f = Front(b,p+radial(a)*.742,a)
        f.block(.643,.02,4.082,.112,.137,2.38,tile)
        for side in (-1,1):
            f.window(side*.22,3.33,.268,.532,city_material('smoke'))
        for i in range(6):
            f.block(-.545+.217*i,.014,5.057,.126,.124,.093,plaster)
        for r,t,m in [(.386,.048,slate),(.326,.089,plaster),(.269,.104,city_material('honey'))]:
            b.tube(f.pt(0,t-.046,4.578),f.pt(0,t,4.578),r,m,n=24)
        for angle,length in [(1.121,.171),(2.485,.212)]:
            b.tube(f.pt(0,.124,4.578),f.pt(cos(angle)*length,.124,4.578+sin(angle)*length),
                   .026,slate,n=6)
        q = f.pt(.702,-.039,5.381)
        b.block(q+Z*.136,.261,.261,.274,tile,a)
        b.post(q+Z*.261,.154,.202,slate,.024,4)
    b.post(p+Z*5.534,.601,.018,metal)
    b.draw('Rathaus • terracotta relief')
    lamp('Clock tower',b.at(-1.34,-2.5,3.131),12,.775,'ffc676',b.at(-.33,-1.53,4.72))


def rooftops():
    group('10  •  Hinterhöfe')
    seeds = Random(37)
    # Leave continuous lanes for the two rows of lindens, including the
    # overhanging hips, and keep the houses off the Reichstag terrace.
    for d,h,depth in ((9.78,2.89,2.82),(5.07,2.86,3.14),(.18,2.92,3.66)):
        x = -19
        while x<18:
            w = seeds.uniform(2.9,4.7)
            eaves = h+seeds.uniform(-.61,.394)
            x0,d0 = x+w*.5,d+seeds.uniform(-.18,.18)
            if not (d>9 and x-.25<8.57<x+w+.25):
                wall = seeds.choice(['cream','stone','rose','white','sandstone','cream'])
                roof = seeds.choice(['hip','hip','gable','mansard','flat'])
                mat = seeds.choice(['tile','slate','zinc','redtile']) if roof!='flat' else 'zinc'
                city_house(x0,d0,.136,w,depth,eaves,wall,roof,seeds.uniform(-.062,.062),
                           floors=5,bays=round(w*1.7),roof_mat=mat,detail=0,dormers=roof=='mansard',
                           chimney=2 if roof!='flat' else 0)
            x += w+seeds.uniform(.41,.79)
    group('09  •  Museum Island')
    for x,d,w,h,mat,roof,tile,a in [
            (-21.38,-5.85,3.74,3.37,'white','mansard','slate',.13),
            (-16.71,-5.24,5.3,3.81,'sandstone','hip','zinc',.13),
            (-12.19,-5.12,3.4,3.24,'rose','gable','tile',.13),
            (-8.54,-4.31,3.62,3.51,'cream','hip','redtile',.13),
            (-5.79,-3.74,1.67,3.86,'white','mansard','zinc',.13),
            (7.67,-5.01,3.37,3.35,'rose','mansard','slate',-.19),
            (11.35,-5.83,3.82,3.77,'white','hip','tile',-.19),
            (15.83,-6.61,4.83,4.06,'cream','mansard','zinc',-.19),
            (20.58,-7.54,4.31,3.46,'rose','hip','tile',-.19),
            (25.18,-8.48,4.79,3.79,'white','mansard','slate',-.19),
            (29.84,-9.36,4.37,3.38,'cream','hip','tile',-.19),
            (-26.39,-3.45,5.19,3.41,'sandstone','hip','tile',.08),
            (-31.51,-3.84,4.71,3.86,'rose','mansard','slate',.08)]:
        city_house(x,d,.136,w,3.86,h,mat,roof,a,floors=5,bays=round(w*1.62),roof_mat=tile,
                   detail=1,dormers=True,slate_dormers=True,chimney=2,balconies=mat=='rose')
    group('10  •  Lateral streets')
    for side in (-1,1):
        for j,(d,wall) in enumerate([(1.13,'cream'),(6.21,'sandstone'),(11.2,'white'),
                                      (15.74,'rose')]):
            x = side*22.08
            city_house(x,d,.136,4.37,3.76,3.36-.226*j,wall,'hip' if j%2 else 'flat',-.062*side,
                       floors=4,bays=5,detail=0,chimney=bool(j%2),roof_mat='zinc' if j%2==0 else 'tile')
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
        for j in range(59 if r<1.5 else 76):
            t = j*2.4+rand.random()
            vec = xyz(cos(t),sin(t),rand.uniform(-.81,.81))
            tip = bud+vec*rand.uniform(.146,.364)*r+Z*rise*rand.uniform(.021,.16)
            leaves.leaf(bud,tip,r*rand.uniform(.041,.079),t+1.57,
                        rand.choice([0,0,1,1,1,2,4]),r*.092)
            if j%4==0:
                leaves.leaf(tip,tip+vec*.16*r+Z*rise*.071,r*.047,t,
                            rand.choice([0,1,2,3]),r*.041)


def trees():
    group('12  •  Linden alleys')
    for name,tones,specs in [
            ('Chestnut',('77953c','566f34','476129','c0ba54','3a5c36'),[
                (-16,-12,5.31),(-13,-10,3.73),(-8.8,-11.79,3.79),(-6.7,-9,3.14),
                (5.03,-13,3.36),(7.64,-9,4.31),(10.72,-12,3.49),(15.67,-14,5.34),
                (-16.19,-18.95,5.86),(-12.35,-17.92,4.75),
                (9.08,-19.53,5.57),(11.61,-19,4.31),(15.22,-21.94,4.71),
                (6.12,-20.29,3.03),(12.81,-21.32,3.14),(17.56,-21.57,4.58),
                (-14.62,-27.06,3.83),(-14.35,-31.41,4.53),
                (5.68,-32.4,1.86),(8.77,-35.34,2.21),(12.17,-40.13,2.67),(15.2,-42.42,3.13)]),
            ('Lime',('a7aa39','82a534','608534','e1cf68','526226'),[
                (-14.53,-11.28,4.46),(-10.66,-10.25,4.79),(-5.78,-12.16,2.66),
                (-5.34,-10.72,2.53),(-8.11,-12.92,2.56),
                (8.36,-14.12,4.78),(12.6,-14.97,4.64),(18.51,-12.5,4.41),
                (-11.37,-19.76,5.32),(7.12,-18.27,4.85),
                (5.97,-18.88,3.44),(10.35,-21.11,4.26),(6.99,-21.67,3.31),
                (-12.1,-27.36,3.31),(-16.67,-35.46,3.71),
                (8.42,-38.09,2.76),(10.51,-42.23,3.12),(13.9,-49.61,3.86),(17.24,-55.71,3.87)]),
            ('Riverside',('a0ae46','608533','739530','c7b654','355525'),[
                (*promenade(u,3.94),h) for u,h in [(4.5,4.35),(9.7,4.78),(15.3,3.8),
                    (20.3,4.62),(25.1,4.32),(30.9,4.03),(35.9,4.56)]] + [
                (*riverside(u,4),h) for u,h in [(5.1,3.15),(10.6,3.34),(16.7,2.87),
                                               (22.4,3.06),(28.1,3.62),(33.4,3.21),(38.3,3.45)]])]:
        leaves.palette = [foliage(name+' '+t,t) for t in tones]
        for x,d,h in specs:
            city_tree(x,d,.14,h,1.78 if h>4.2 else 1.63,well=True)
            if 5<x<11 and d>-22:
                shrub(x,d,.14+.339*h,h*.274,h*.61,9)
        leaves.flush(name+' avenue')['breeze'] = .34
    for i in range(24):
        shrub(*promenade(2+1.55*i,4.45),.14,.943,1.12+.217*sin(i*2.04),8)
        shrub(*riverside(2+1.65*i,4.45),.14,.913,1.06+.257*cos(i*1.77),8)
    for x,d in [(-9.73,-12.92),(-8.23,-12.55),(-7.41,-11.88),(-5.77,-11.39),
                (7.16,-20.48),(8.55,-20.39),(9.84,-20.54),(11.53,-20.57),
                (12.41,-20.66),(13.92,-20.32),(16.95,-22.62),(6.43,-34.09),(8.24,-38.62),
                (10.04,-41.01),(13.66,-45.78),(16.71,-50.24)]:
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


def streetlamp(x,d,z,h):
    # Let the point light escape from the closed glass lantern.
    ob = city_lamp(x,d,z,h,power=0)
    for slot in ob.material_slots:
        if slot.material.name=='Town • opal':
            slot.material=light
    ob.visible_shadow = False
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
    tiles(Details(*promenade(0),.14,a),quay_length-.98,-3.6,.554)
    tiles(Details(*riverside(1),.14,turn_angle),41.76,-3.6,.554)
    city_planter(*riverside(.15,2.14),.145,1.35,.78,.39,rot=turn_angle)
    for i in range(9):
        u = 2.8+i*4.76
        streetlamp(*riverside(u,.445),.166,1.87)
        if i%2:
            bench(*riverside(u,2.67),.162,turn_angle+pi,1.65)
        else:
            city_planter(*riverside(u,2.67),.162,1.42,.6,.39,rot=turn_angle)
    b = landing_angle
    tiles(Details(4.69,-32.8,.136,b),47.44,3.84,.563)
    moorings(b)
    tiles(Details(-10.2,-21.9,.136,atan2(-9.8,-2.44)),10.1,-4.31,.583)
    for u in (5.11,10.53,16.21,22.38,27.66,33.28):
        bench(*promenade(u,2.734),.162,a+pi,1.69)
        city_planter(*promenade(u+1.73,2.734),.162,1.25,.593,.37,rot=a)
    for x,d in [(7.55,-31.12),(9.72,-36.22),(13.11,-44.13),(15.09,-49.33)]:
        bench(x,d,.157,b,1.69)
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
    for x,d,h in [(-20.33,-10.82,4.31),(-19.21,-17.37,4.93),(-18.08,-37.16,3.12),
                  (-19.42,-57.38,5.94),(-20.75,-66.37,5.42),(20.64,-17.29,3.87),
                  (18.15,-48.53,3.37),(19.41,-58.79,4.16),(21.09,-65.93,3.52)]:
        city_tree(x,d,.14,h,1.54,well=True)
    for x,d in [(-20.98,-13.79),(-18.57,-34.71),(-17.38,-40.26),(19.23,-22.47),
                (17.64,-53.72),(17.36,-61.03),(20.71,-69.11)]:
        streetlamp(x,d,.14,2.04)
    bench(-17.12,-36.63,.14,atan2(13.3,6.36),2.23)
    bench(19.32,-61.42,.14,b,2.11)
    city_planter(-20.23,-44.62,.14,2.32,.831,.473,rot=quay_angle)
    city_planter(18.15,-63.14,.14,2.32,.831,.473,rot=b)
    # A second avenue follows the inland edge of the broad square.
    for i in range(7):
        u = 8+i*4.94
        x,d = promenade(u,10.1)
        city_tree(x,d,.14,3.46+.39*cos(i*2.21),1.56,well=True)
        if i%2:
            bench(*promenade(u,8.4),.14,a+pi,1.83)
        else:
            city_planter(*promenade(u,8.4),.14,1.88,.76,.441,rot=a)
    # Carry both façades and a garden path around the bend. From the
    # wider eye the outer streets used to end in an empty apron of paving.
    group('12  •  Riverside streets')
    for side in (-1,1):
        for j in range(6):
            x = 27.1+j*4.71
            city_house(side*x, 1.69+.58*sin(j), .136, 4.48, 5.14, 3.26+.41*cos(j),
                       ('sandstone','cream','rose','white')[j%4], 'mansard' if j%2 else 'hip',
                       .04*side, floors=4, bays=5, detail=0, roof_mat='zinc' if j%2 else 'tile')
            if j>1:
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
            if not (side > 0 and j in (1, 2) or side < 0 and j==0):
                city_tree(x-side*4.44,d+2.4,.14,3.5+.56*cos(j),1.55,well=True)
            streetlamp(x-side*4.7,d-1.63,.14,1.98)
    # The first four lots are inside the angled row of townhouses.
    # Start the trees where the triangular square opens out.
    for i in range(5,10):
        x,d = promenade(3.91*i+1,15.5)
        city_tree(x,d,.14,3.8+.87*sin(i*1.37),1.6,well=True)
        if i%2:
            bench(*promenade(3.91*i+1,13.95),.14,a+pi,1.94)
    # Three shaded lawns west of the return wall, with a cross path between
    # them. They continue underneath the dashboard at the widest framing.
    lawn = surface('Museum lawns','778945',.88,texture=('425c35',(2.1,2.4,2.8),.043))
    for i in range(3):
        garden = Details(*riverside(13.87+i*12.77,15.77),.14,turn_angle)
        solid(garden,0,0,.028,11.2,14.7,.05,stone)
        solid(garden,0,0,.063,10.85,14.37,.046,lawn)
        for j in range(4):
            q=garden.p+along(turn_angle)*(3.91*cos(j*pi))-radial(turn_angle)*(j-1.5)*3.71
            city_tree(q.x,q.y,.226,3.68+.67*sin(2*j+i),1.52)
            shrub(q.x+1.1,q.y+.23,.226,1.1,.73)
        q = garden.p+along(turn_angle)*5.97
        bench(q.x,q.y,.14,turn_angle-pi/2,1.93)
    for i in range(7):
        x,d=24.1+2.96*i,-75.42
        streetlamp(x,d,.14,1.89)
        if i%2==0:
            city_tree(x+.63,d+.24,.14,4.22,1.66,well=True)
    city_rail(22.8,-76.65,46,-76.65,.19,.334,style='iron')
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
            city_tree(x+.54,track+8.15,.14,3.65+.71*cos(j*2.1),1.41)
            if j%2:
                streetlamp(x-1.7,track+7.63,.14,1.82)
        # A second row follows the planted lane outside the nearest blocks.
        for j in range(5):
            d = -33.54-7.84*j
            x = 28.6+.64*j if side>0 else -27.4+.45*j
            angle = atan2(-7.84,.64 if side>0 else .45)
            city_house(x+side*10.68,d,.14,7.41,5.81,4.27+.63*sin(2.33*j),
                       ('white','sandstone','rose')[j%3], 'hip' if j%2 else 'flat',
                       angle if side>0 else angle+pi, floors=5, bays=9, detail=0,
                       roof_mat='tile' if j%2 else 'zinc')
            city_tree(x+side*5.33,d+1.82,.14,4.26+.58*cos(j*2.3),1.48)
            streetlamp(x+side*4.65,d-1.93,.14,1.79)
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


def inner_courts():
    """Tiled mansions, planted tram streets and staggered office roofs."""
    from city_districts import District

    group('12  •  Roof gardens in Mitte')
    block = District('Mitte • Inner courts',1916,.248)
    # District materials are named independently to keep the distance
    # wash in aerial_perspective from applying to the same window twice.
    rng = block.rng
    for x,d,w,h,roof in [
            (-18.98,14.6,1.49,4.18,'hip'),(-17.3,14.24,1.48,3.46,'gable'),
            (-12.97,14.7,1.16,3.43,'hip'),
            (-2.49,14.2,1.88,3.11,'hip'),(-.29,14.6,2.11,3.72,'gable'),
            (2.12,14.22,2.36,3.35,'hip'),(4.52,14.36,2.01,3.98,'gable'),
            (6.53,14.23,1.66,3.45,'hip'),(18.62,14.86,2.12,3.59,'gable')]:
        block.house(x,d,.136,w,2.31,h,6,rng.choice(('cream','rose','stone','white','sandstone')),
                    rng.choice(('tile','tile','slate','redtile')),rng.uniform(-.058,.058),
                    bays=5,style=roof,rise=rng.uniform(.43,.72),chimneys=2,dormers=True)
    # Cluster the taller, finer-grained outer streets among breaks in
    # the skyline. Reserve space around both the TV mast and Rotes Rathaus.
    far = District('Spree • East bank',1982,.49)
    for x0 in (-41,-30,-21,-14,-6,3,13,21,32,42):
        x = x0
        for i in range(rng.randint(2,4)):
            w = rng.uniform(.94,1.86)
            h = rng.uniform(1.58,2.83)
            far.house(x+w/2,28.18+rng.uniform(-.19,1.24),.136,w,1.53,h,round(h/.27),
                      rng.choice(('cream','white','stone','brick')),'zinc',
                      rng.uniform(-.19,.19),style='flat',bays=5,chimneys=0)
            x += w+.35

    # Keep trees planted in the lanes between blocks, away from the
    # gilded lanterns of the cathedral and the glass Reichstag dome.
    leaves.palette = [foliage('Berlin • Linden '+tone,tone) for tone in
                      ('596339','8b9148','44643e','ad9c54','485339')]
    for road in (7.49,12.04):
        for i in range(27):
            x = -18.64+i*1.44+rng.uniform(-.13,.13)
            if abs(x)<3.12 or -12.69<x<-4.49 or 7.52<x<9.57 or 12.82<x<17.16: continue
            city_tree(x,road+.049*cos(x),.136,rng.uniform(2.54,3.51),.94,twigs=False)
    leaves.flush('Courtyard trees')['breeze'] = .33


def aerial_perspective():
    # The distant facades pick up the same coloured light as the horizon,
    # attenuating their contrast as a function of actual camera depth.
    hues = {'day':('d0dffa',1.15),'evening':('d4cae0',.863),
            'dawn':('e6c6c3',.76),'dusk':('c9a5b4',.39),'night':('505388',.648)}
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
        factor.inputs['From Min'].default_value = -10
        factor.inputs['From Max'].default_value = 28
        factor.inputs['To Max'].default_value = .533
        link(depth.outputs['Value'],factor.inputs[0])
        haze = n('ShaderNodeEmission')
        for frame,phase in moments:
            key(haze.inputs[0],'default_value',color(*hues[phase]),frame)
        mix = n('ShaderNodeMixShader')
        link(factor.outputs[0],mix.inputs[0])
        link(nt.nodes['Principled BSDF'].outputs[0],mix.inputs[1])
        link(haze.outputs[0],mix.inputs[2])
        link(mix.outputs[0],nt.nodes['Material Output'].inputs['Surface'])


cathedral()
fernsehturm()
spree()
bridge()
launch()
districts()
reichstag()
highrise(-4.39,15.47,1.45,5.42,.17,-1)
highrise(8.68,15.19,1.87,5.63,.27,1)
highrise(-14.992,15.02,2.34,4.084,-.17,1)
rathaus()
rooftops()
trees()
park()
visitors()
inner_courts()
aerial_perspective()
