"""The Champ de Mars from a Parisian terrace. Called by landscapes.py."""
from hillside import color, key, moments, palettes, pitch, foliage
from random import Random

ornament=Random(1931)

east=xyz(1,0,0)
north=xyz(0,1,0)


def axes(angle):
    return east*cos(angle)+north*sin(angle), north*cos(angle)-east*sin(angle)


def altitude(y,d):
    return 3.76+(y-d*sin(pitch))/cos(pitch)


class Pieces(Batch):
    """Indexed batches for lattice girders, mouldings and curved ironwork."""
    def __init__(self):
        super().__init__([])
        self.slots={}

    def slot(self,finish):
        if finish not in self.slots:
            self.slots[finish]=len(self.palette)
            self.palette.append(finish)
        return self.slots[finish]

    def patch(self,pts,finish):
        self.face(pts,self.slot(finish))

    def join(self,loops,finish,caps=True):
        index=self.slot(finish)
        n=len(loops[0])
        start=len(self.vs)
        for k,points in enumerate(loops):
            j=len(self.vs)
            self.vs.extend(points)
            if k:
                for i in range(n):
                    a,b=j+i,j+(i+1)%n
                    self.fs.append((a-n,b-n,b,a))
                    self.ids.append(index)
        if caps:
            self.fs.extend([tuple(reversed(range(start,start+n))),tuple(range(j,j+n))])
            self.ids.extend([index,index])

    def block(self,p,u,v,h,finish,caps=True):
        ring=[p-u-v,p+u-v,p+u+v,p-u+v]
        self.join([[q-h for q in ring],[q+h for q in ring]],finish,caps)

    def bar(self,p,q,w,finish):
        axis=(q-p).normalized()
        u=axis.cross(east if abs(axis.z)>.8 else up).normalized()*(.5*w)
        self.block((p+q)*.5,u,axis.cross(u),(q-p)*.5,finish,False)

    def tube(self,points,r,finish,n=7):
        rings=[]
        u=None
        for i,p in enumerate(points):
            axis=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
            if u is None:
                u=axis.cross(east if abs(axis.z)>.8 else up).normalized()
            else:
                u=(u-axis*axis.dot(u)).normalized()
            v=axis.cross(u)
            rings.append([p+r*(u*cos(j*2*pi/n)+v*sin(j*2*pi/n)) for j in range(n)])
        self.join(rings,finish)


def gilt(name,tone,power):
    m=surface(name,tone,.389,.533)
    bs=m.node_tree.nodes.get('Principled BSDF')
    for frame,phase in moments:
        glow={'day':.012,'evening':.042,'dusk':.727,'night':1,'dawn':.242}[phase]
        tint='c9ccff' if phase in ('day','evening') else 'ff962e'
        key(bs.inputs['Emission Color'],'default_value',color(tint),frame)
        key(bs.inputs['Emission Strength'],'default_value',power*glow,frame)


gilt('Puddled iron','594539',.77)
gilt('Tracery','655242',.198)
gilt('Rivets','c98542',2.27)
gilt('Deck cornice','996740',1.02)
gilt('Tower lights','dda85f',5.36)
surface('Lift shaft','403430',.468,.42)
surface('Paris stone','f2dab1',.64,texture=('bba286',(2,4,5),.013))
surface('Parapet','fae9cd',.59,texture=('d8bd9a',(1.4,1.8,2.1),.009))
surface('Soot','272428',.377,.561)
surface('Old brass','af7f48',.306,.71)


# Work in tower metres until projection onto the miniature site.
# A slightly wider footprint keeps the arches clear at phone scale.
base=xyz(0,12.2,altitude(-2.78,12.2))
mx,mz=.04161,.03961
turn=-.769
ac,bd=axes(turn)
lattice=Pieces()


def iron(x,y,h):
    return base+ac*(mx*x)+bd*(mx*y)+up*(mz*h)


def girder(p,q,w=1.12,m='Tracery'):
    lattice.bar(p,q,w*mx,m)


def taper(z):
    # Outer half-width and transverse thickness of a single pier.
    profile=[(0,61,15.9),(8,57.4,15.4),(24,49.2,14.9),(46,39.4,13.9),
             (57,35.1,13.3),(75,29.3,11.1),(93,24.3,9.3),(115,19.64,8.31),
             (132,16.41,7.9),(158,12.9,7.4),(188,9.91,5.51),(218,8.16,4.8),
             (245,6.85,4.42),(276,5.93,4.21)]
    for (lo,r0,w0),(hi,r1,w1) in zip(profile,profile[1:]):
        if z<=hi:
            f=(z-lo)/(hi-lo)
            return r0+(r1-r0)*f,w0+(w1-w0)*f


group('09  •  Eiffel platforms')
for sx in (-1,1):
    for sy in (-1,1):
        box(iron(sx*53,sy*53,1.61),(21*mx,21*mx,4.51*mz),'Paris stone',.018,-yaw+turn)
        box(iron(sx*53,sy*53,4.08),(19*mx,19*mx,1.67*mz),'Lift shaft',.009,-yaw+turn)

for z,width in [(57,74),(115.4,43),(275.6,17.97)]:
    for h,w,t,m in [(-2.74,width-1,2.13,'Tracery'),(-1.32,width+1,1.19,'Deck cornice'),
                    (1.02,width-1.12,3.7,'Lift shaft'),(3.1,width+.74,.91,'Puddled iron')]:
        if z==57:
            # The first landing wraps round a square void. Four separate
            # girders keep daylight in the upper corners of the arches.
            opening=32
            depth=(w-opening)*.5
            for hand in (-1,1):
                offset=hand*(w+opening)*.25
                box(iron(0,offset,z+h),(w*mx,depth*mx,t*mz),m,.008,-yaw+turn)
                box(iron(offset,0,z+h),(depth*mx,opening*mx,t*mz),m,.008,-yaw+turn)
        else:
            box(iron(0,0,z+h),(w*mx,w*mx,t*mz),m,.008,-yaw+turn)
    count=round(width/3)
    for i in range(4):
        a,b=axes(turn+i*pi/2)
        def facade(s,h,depth=0):
            return base+a*mx*s+b*mx*(depth-width*.5)+up*mz*(z+h)
        for j in range(count):
            u=width*((j+.5)/count-.5)
            glass='Rivets' if j%3 else 'Tracery'
            lattice.block(facade(u,1.2),a*.795*mx,b*.26*mx,up*1.279*mz,glass)
            girder(facade(u-1.4,3.5),facade(u-1.4,7.51),.432,'Deck cornice')
            girder(facade(u-1.46,-3.48),facade(u+1.47,-1.57),.559,'Lift shaft')
        for h in (5.57,7.41):
            girder(facade(-width*.5,h),facade(width*.5,h),.451,'Puddled iron')
        if z==57:
            lattice.block(facade(0,5.734,11.44),a*mx*13.13,b*mx*4.92,up*mz*2.334,'Lift shaft')
            lattice.block(facade(0,8.131,11.44),a*mx*13.79,b*mx*5.34,up*mz*.438,'Deck cornice')
            girder(facade(-16,5.81,20.74),facade(16,5.81,20.74),.46,'Tracery')
            for j in range(9):
                lattice.block(facade((j-4)*2.844,5.79,6.48),a*mx,b*mx*.11,up*mz*1.22,'Rivets')
                girder(facade((j-4)*4,3.44,20.74),facade((j-4)*4,5.81,20.74),.431)

# Crown, observation room, radio mast and beacon.
for h,w,t,m in [(282,15.37,6.1,'Tracery'),(285,17.9,1.2,'Deck cornice'),
                (288,9.85,5.1,'Lift shaft'),(291.69,6.73,3.2,'Deck cornice')]:
    box(iron(0,0,h),(w*mx,w*mx,t*mz),m,.009,-yaw+turn)
for lo,hi,r,t in [(292,298,3.96,3.3),(298,311,1.99,1.72),(311,325,.966,.609)]:
    rod(iron(0,0,lo),iron(0,0,hi),r*mx,'Tracery',t*mx,10)
for z,r in [(298,3.716),(301.28,2.574),(305.12,2.423),(312.61,1.78),(319.716,1.163)]:
    rod(iron(0,0,z),iron(0,0,z+.59),r*mx,'Deck cornice',n=12)
for i in range(4):
    a,b=axes(turn+i*pi*.5)
    for j in range(-2,3):
        q=iron(0,0,282)+b*7.691*mx+a*j*2.952*mx
        lattice.block(q,a*.0291,b*.0039,up*.071,'Rivets')
        if j%2==0:
            girder(q+up*.12,q+up*(.346 if j else .421),.49,'Puddled iron')
rod(iron(0,0,325),iron(0,0,326.93),mx,'Light',n=7)
box(iron(0,0,200),(4.88*mx,3.66*mx,161*mz),'Lift shaft',.007,-yaw+turn)

group('10  •  Puddled iron')
# Box trusses taper toward the second landing.
for sx in (-1,1):
    for sy in (-1,1):
        bays=(4,12,20.5,29.5,38,46.5,54.7,61,69,78,87,95.5,104,114)
        for i in range(4):
            a,b=((0,0),(1,0),(1,1),(0,1))[i]
            c,e=((1,0),(1,1),(0,1),(0,0))[i]
            def jamb(z,j):
                r,w=taper(z)
                return iron(sx*(r-w*(a+(c-a)*j)),sy*(r-w*(b+(e-b)*j)),z)
            for lo,hi in zip(bays,bays[1:]):
                girder(jamb(lo,0),jamb(hi,0),1.81,'Puddled iron')
                girder(jamb(lo,0),jamb(lo,1),.882)
                girder(jamb(lo,0),jamb(hi,1),.876)
                girder(jamb(lo,1),jamb(hi,0),.876)
                girder(jamb(lo,.5),jamb(hi,.5),.714,'Puddled iron')

# Spandrel arches under the first landing, and the lunettes around them.
for i in range(4):
    a,b=axes(turn+i*pi/2)
    def side(x,z,offset=0):
        return base+a*x*mx+b*(offset-taper(z)[0])*mx+up*z*mz
    def arch(j,outer):
        t=j*pi/28
        return side((40+3.61*outer)*cos(t),5.2+(39.4+3.06*outer)*sin(t),-.58)
    for j in range(28):
        for k in (0,1):
            girder(arch(j,k),arch(j+1,k),1.344,'Puddled iron')
        girder(arch(j,0),arch(j,1),.578)
        girder(arch(j,j%2),arch(j+1,1-j%2),.636,'Deck cornice')
    for j in range(7,21):
        x0,x1=43.61*cos(j*pi/28),43.61*cos((j+1)*pi/28)
        girder(arch(j,1),side(x0,54.22),.716)
        girder(arch(j,1),side(x1,54.22),.746)
    # A shallow truss across the full opening below the first two decks.
    for z,w,h in [(49,34.5,5.41),(108.3,19.4,4.31)]:
        girder(side(-w,z),side(w,z),1.02,'Puddled iron')
        n=round(w*.369)
        for k in range(n):
            x=w*(2*k/n-1)
            girder(side(x,z),side(x+2*w/n,z+h),.887)
            girder(side(x,z+h),side(x+2*w/n,z),.887)
    # Upper lift cage, diminishing lattice bays and wind braces.
    levels=(118,127,137,148,159,170,182,194,205,215,225,235,245,255,264,273)
    for j,(lo,hi) in enumerate(zip(levels,levels[1:])):
        r,t=taper(lo)[0],taper(hi)[0]
        girder(side(-r,lo),side(-t,hi),1.49,'Puddled iron')
        girder(side(-r,lo),side(r,lo),.76)
        girder(side(-r,lo),side(t,hi),1.025)
        girder(side(r,lo),side(-t,hi),1.025)
        for sign in (-1,1):
            girder(side(sign*r*.62,lo),side(sign*t*.62,hi),.76,'Puddled iron')
            girder(side(sign*r*.62,lo),side(sign*t,hi),.483,'Rivets')
# Lit pins are fixed to the main chords. Their warm intensity follows
# the tower floodlighting without introducing new point lights.
for sx in (-1,1):
    for sy in (-1,1):
        for z in range(7,274,8):
            r=taper(z)[0]+.395
            q=iron(sx*r,sy*r,z)
            lattice.block(q,ac*.0217,bd*.0217,up*.0217,'Tower lights')
lattice.flush('Girders and balconies')

# Aerial perspective over the Paris basin. Reuse these three depth bands
# across whole streets so the colour stays continuous between houses.
def misted(suffix,haze,finish,tone,rough=.64,metal=0,glow=0):
    m=surface(f'{finish} • {suffix}',tone,rough,metal,glow=glow)
    nt=m.node_tree
    mist=nt.nodes.new('ShaderNodeEmission')
    for f,phase in moments:
        key(mist.inputs[0],'default_value',color(palettes[phase][3],.857),f)
    mix=nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=haze
    nt.links.new(nt.nodes.get('Principled BSDF').outputs[0],mix.inputs[1])
    nt.links.new(mist.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
    return m


def rectangle(p,u,v):
    return [p-u-v,p+u-v,p+u+v,p-u+v]


def lathe(p,profile,finish,n=32,caps=True):
    faces=[]
    vs=[]
    for i,(h,r) in enumerate(profile):
        for j in range(n):
            a=2*pi*j/n
            vs.append(p+up*h+r*(east*cos(a)+north*sin(a)))
            if i:
                s=i*n+j
                t=i*n+(j+1)%n
                faces.append((s-n,t-n,t,s))
    if caps:
        faces.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
    return mesh('Turned • '+material(finish).name,vs,faces,finish)


group('10  •  Skyline')
for k,(district,haze) in enumerate([('Montmartre',.543),('Chaillot',.307),('Passy',.163)]):
    walls=[misted(district,haze,'Render '+tone,tone) for tone in ('d6bf9d','e6d7c0','b69983','deb7a2')]
    roofs=[misted(district,haze,'Tin '+tone,tone,.45,.31) for tone in ('555973','837e81','717783')]
    panes=[misted(district,haze,'Shaded sash','464957'),misted(district,haze,'Reflected light','ffb761',glow=3.24)]
    streets=Pieces()
    for j in range(3):
        d=75.7-5.96*(k*3+j)
        # Give the outlying streets an independent seed so the same core
        # city recurs behind the tower regardless of the width of the suburbs.
        def district_row(x,end,rng,ornament):
            rand,choose=rng.uniform,rng.choice
            while x<end:
                w=rand(.543,1.359)*(1+.412*k)
                x+=w
                if 36<d<48 and abs(x-8.37)<2.34: continue
                top=1.03-.29*(k*3+j)+.146*cos(.56*x+2.33*k)+.056*sin(2.52*x)
                z=altitude(top+rand(-.346,.253),d)
                if k==0 and rng.random()<.088: z+=rand(.147,.562)
                p=xyz(x-.5*w,d+rand(0,.619),z)
                u,v=axes(rand(-.352,.362))
                roof=choose(roofs)
                wall=choose(walls)
                length=rand(.774,1.696)
                streets.block(p-up*1.68,u*w*.486,v*(length*.5),up*1.68,wall)
                h=rand(.109,.211)*(1+k*.451)
                streets.join([rectangle(p,u*w*.496,v*length*.51),
                              rectangle(p+up*h,u*w*.342,v*length*.308)],roof)
                if rng.random()>.262:
                    streets.block(p+up*h*.78+u*w*.202,u*w*.115,v*.079,up*h*.865,wall)
                for side in (-1,1):
                    q=p+u*w*side*.312-v*length*.207
                    stack=h*ornament.uniform(.49,1.427)
                    streets.block(q+up*stack,u*.061*w,v*.049*w,up*h*.491,wall)
                    streets.block(q+up*(stack+.474*h),u*.077*w,v*.065*w,up*.018,roof)
                    if ornament.random()>.697:
                        streets.bar(q+up*(stack+.421*h),q+up*(stack+.375),.031,roof)
                count=round(3+w*.77)
                for row in range(3 if k else 1):
                    for bay in range(count):
                        t=p-v*(length*.501)-up*(.118+.284*row)*(1+.37*k)+u*w*((bay+.5)/count-.5)
                        ix=int(rng.random()<.357)
                        streets.patch(rectangle(t,-u*(w*.201/count),up*(.064+.025*k)),panes[ix])
            return x
        edge=Random(2417+13*k+j)
        right=district_row(-21,20,rng,ornament)
        district_row(right,24,edge,edge)
        district_row(-24,-21,edge,edge)
    streets.flush('Distant rooftops • '+district)

# The lantern of Les Invalides, east of the tower.
gold=misted('Dôme',.26,'Gilding','e1a85c',.29,.64)
stonework=misted('Dôme',.26,'Limestone','f5d8aa')
pierce=misted('Dôme',.26,'Louvres','544754')
gilding=Pieces()
dome=xyz(8.29,41.6,altitude(-1.701,41.6))
box(dome+up*.727,(2.07,1.716,1.703),stonework,.042,-yaw-.3)
for sign in (-1,1):
    box(dome+up*.45+east*sign*1.593,(1.448,1.34,1.49),stonework,.017,-yaw)
    box(dome+up*1.193+east*sign*1.593,(1.536,1.42,.141),pierce,.017,-yaw)
lathe(dome,[(1.418,.813),(1.545,.809),(1.57,.748),(2.271,.743),(2.334,.801),
            (2.407,.794),(2.445,.702),(2.639,.701),(2.706,.656)],stonework)
curve=[(2.684,.692),(2.858,.675),(3.062,.591),(3.237,.445),(3.372,.273),(3.475,.144)]
lathe(dome,curve,gold)
lathe(dome,[(3.445,.182),(3.497,.17),(3.713,.121),(3.749,.166),(3.936,.027)],gold,n=16)
for i in range(18):
    a,b=axes(i*2*pi/18)
    gilding.block(dome+a*.737+up*1.961,a*.027,b*.074,up*.231,pierce)
    q=dome+(a*.748+b*.122)
    gilding.bar(q+up*1.559,q+up*2.32,.067,stonework)
    gilding.block(dome+a*.698+up*2.522,a*.018,b*.055,up*.071,pierce)
    gilding.tube([dome+a*(r+.012)+up*h for h,r in curve],.017,stonework,n=5)
    if i%3==0:
        gilding.bar(dome+a*.137+up*3.508,dome+a*.136+up*3.712,.044,pierce)
gilding.bar(dome+up*3.926,dome+up*4.171,.024,gold)
gilding.bar(dome+up*4.089-east*.081,dome+up*4.089+east*.081,.018,gold)
gilding.flush('Drum and lantern')

# Plane trees along the two quays and the esplanade.
canopy=Pieces()
trunks=Pieces()
greens=[foliage('Paris • plane '+h,h,(dark,(9,11,8),.079)) for h,dark in (
    ('52632c','324320'),('788338','36461e'),('979d3e','526324'),
    ('b4b744','66822e'),('dbb24b','958530'))]


for m in greens:
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.88
    bs.inputs['Specular IOR Level'].default_value=.125
    bs.inputs['Emission Color'].default_value=color('ce9355')
    for f,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',
            {'day':.026,'dawn':.031,'evening':.071,'dusk':.018,'night':.004}[phase],f)


def plane_spray(c,loops,az,level,size,tone):
    # Grow each spray from the contour of its lobe. Scatter blades around
    # the normal so that the lower edge of the canopy also catches light.
    row=min(2,int(level))
    mix=level-row
    t=(az-.44*mix)*3/pi%6
    i,j=int(t),(int(t)+1)%6
    a,b=loops[row],loops[row+1]
    root=a[i].lerp(a[j],t-i).lerp(b[i].lerp(b[j],t-i),mix)
    ray=(root-c).normalized()
    tangent=up.cross(ray).normalized()
    forward=(ray+up*.094).normalized()
    for sign in (-1,1):
        tip=root+(forward+tangent*(sign*.737)+up*(.375*sign))*size
        rib=root.lerp(tip,.528)+up*(size*.116)
        blade=tangent*(size*.387)
        canopy.patch([root,rib-blade,tip,rib+blade],greens[tone if sign>0 else max(0,tone-1)])


def treetop(x,d,z,h,w):
    p=xyz(x,d,z)
    fork=p+up*.54*h
    trunks.bar(p,fork,.05*h,'Bark')
    for j in range(16):
        u,v=axes(j*2.4)
        c=fork+u*rand(.667,1.)*w*(1-j/16)+up*h*(.042+.016*j+rand(0,.071))
        trunks.bar(fork,c,.032*h,'Bark')
        r=rand(.264,.484)*w
        loops=[]
        for t,a in [(-.75,.467),(-.129,1),(.616,.788),(.898,.249)]:
            loop=[]
            for i in range(6):
                phi=i*pi/3+.44*t
                q=cos(phi)*u+sin(phi)*v
                point=c+up*r*t+q*r*a*rand(.766,1.24)
                loop.append(c.lerp(point,.809))
            loops.append(loop)
        shade=int((j/16)*2)+choose([0,0,1])
        canopy.join(loops,greens[shade])
        if z>-2 and h>.95:
            for t in range(17):
                plane_spray(c,loops,t*2.399+ornament.uniform(-.4,.4),ornament.uniform(.009,2.58),
                      r*ornament.uniform(.351,.587),shade+ornament.choice([0,1,1,2]))
        for i in range(9):
            plane_spray(c,loops,rand(0,2*pi),rand(.064,2.784),r*rand(.297,.571),shade+1)


for d,z,h in [(23,-3.376,1.737),(19,-1.821,1.425),(15,-1.155,1.543),
              (10,-1.159,1.376),(7.742,-1.155,1.474),(6.714,-1.151,1.388)]:
    for i in range(32):
        x=i*1.26-19.7+rand(-.418,.363)
        if d<15 and abs(x)<3.73 and d>=9: continue
        if d<9 and abs(x)<4.18: continue
        treetop(x,d+rand(-.417,.414),z,h*rand(.933,1.447),rand(.518,.861))
for i in range(16):
    treetop(-4.24+i*.559,6.76+rand(-.54,.54),-1.135,rand(.367,.613),rand(.211,.465))
plane_trees=canopy.flush('Plane trees')
plane_trees['breeze']=.32
tree_mesh=plane_trees.data
tree_mesh.polygons.foreach_set('use_smooth',[True]*len(tree_mesh.polygons))
slab(0,11.712,-2.031,48,11.389,1.766,'Paris stone')
surface('Esplanade','a2a449',texture=('465539',(2.9,2.51,1.7),.021))
site=Pieces()


def topiary(q,width,length,h,shade):
    # Clipped box has rounded corners, with small branches growing across
    # the clipped plane to catch the sun. Keep the stone edge visible.
    rings=[]
    for t,r in [(0,.869),(.505,1),(.846,.94),(.981,.681)]:
        points=[]
        for i in range(16):
            u=cos(i*pi/8)
            v=sin(i*pi/8)
            p=east*width*((1 if u>0 else -1)*sqrt(abs(u)))
            p+=north*length*((1 if v>0 else -1)*sqrt(abs(v)))
            points.append(q+up*(t*h)+p*r*ornament.uniform(.929,1.046))
        rings.append(points)
    site.join(rings,greens[shade])
    for i in range(34):
        angle=i*2.4
        r=ornament.uniform(.21,1.12)
        p=q+east*(r*width*cos(angle))+north*(r*length*sin(angle))
        p+=up*(h*ornament.uniform(.639,1))
        u,v=axes(angle)
        site.patch([p-u*.061,p+v*.059,p+up*.067,p-v*.049],greens[shade+ornament.randint(0,2)])


for hand in (-1,1):
    for side in (-1,1):
        q=xyz(2.493*hand,12.2+1.559*side,-1.079)
        site.block(q,east*1.321,north*.577,up*.041,'Parapet')
        site.block(q+up*.044,east*1.248,north*.521,up*.016,'Esplanade')
        for i in range(4):
            t=q+east*(i-1.5)*.649+north*side*.33
            topiary(t+up*.047,.279,.16,.25,i%2)
    for i in range(3):
        q=xyz(hand*(2.674+i*.562),8.714,-1.023)
        site.block(q,east*.216,north*.315,up*.076,'Parapet')
        topiary(q+up*.076,.186,.268,.213,i%2)
site.flush('Jardins de la Tour')
grid_mesh('Back slope',1,1,lambda i,j:xyz(i*48-24,17.395+j*16,-1.148-j*5.76),'Esplanade')
for sign in (-1,1):
    slab(sign*12.621,11.712,-1.148,22.442,10.64,.034,'Esplanade')
    slab(sign*2.65,12,-1.119,5.15,8.821,.048,'Paris stone')
    for k in range(3):
        city_lamp((1.36+1.281*k)*sign,6.964,-1.144,.713,power=.37)
    for k in (1,-1):
        q=iron(53*sign,53*k,0)
        lamp('Golden uplight',q+up*.26-east*.062-north*.417,2.663,.206,'ffab52',q+up*1.476)

# The Seine is just visible between the apartments and below the bridge.
group('10  •  Pont d’Iéna')
seine=surface('Seine','84a9c2',.168,.532,('395677',(.852,8.791,2),.033))
bs=seine.node_tree.nodes.get('Principled BSDF')
bs.inputs['Emission Color'].default_value=color('90acc8')
for frame,phase in moments:
    gain={'day':.298,'dawn':.117,'evening':.284,'dusk':.109,'night':.041}[phase]
    key(bs.inputs['Emission Strength'],'default_value',gain,frame)
slab(0,1.17,-2.237,48,9.62,.19,'Seine')
city_quay(-24,5.971,24,5.971,-1.151,h=1.217,depth=.323,mat='sandstone')
slab(0,5.936,-1.129,48,.354,.089,'Parapet')
slab(0,6.225,-1.039,48,.798,.107,'Paris stone')
for i in range(-1,12):
    city_lamp(i*3.62-17.92,5.95,-1.09,.438)

bridge=Pieces()
u,v=axes(.345)
start=xyz(2.381,-.382,-2.148)
span=3.423


def voussoir(x,y,h):
    return start+u*x+v*y+up*h


for i in range(5):
    for k in range(19):
        def section(j):
            t=j*pi/19
            x=span*(i+.5-.5*cos(t))
            h=.236+.589*sin(t)
            return [voussoir(x,y,z) for y,z in [(-.47,h),(.47,h),(.47,1.009),(-.47,1.009)]]
        left,right=section(k),section(k+1)
        bridge.join([left,right],'Paris stone',False)
        bridge.tube([left[0],right[0]],.057,'Parapet',5)
    p=voussoir(i*span,0,.168)
    bridge.block(p,u*.263,v*.62,up*.319,'Concrete')
    bridge.block(p+up*.355,u*.217,v*.533,up*.325,'Parapet')
    bridge.block(p+up*.087,u*.324,v*.697,up*.065,'Paris stone')
    nose=p-v*.585
    rod(nose-up*.248,nose+up*.226,.253,'Paris stone',.215,n=12)
    rod(nose+up*.226,nose+up*.264,.243,'Parapet',n=12)
    bridge.block(p+up*.673-v*.559,u*.189,v*.034,up*.057,'Amber')
    bridge.block(p+up*.747-v*.542,u*.248,v*.086,up*.024,'Parapet')
    top=voussoir(i*span,-.431,1.164)
    city_lamp(top.dot(east),top.dot(north),top.z,.662,'classic',power=.647)
bridge.block(voussoir(span*2.5,0,1.042),u*span*2.51,v*.516,up*.053,'Parapet')
bridge.block(voussoir(span*2.5,-.447,1.148),u*span*2.51,v*.036,up*.078,'Paris stone')
for i in range(118):
    t=span*5*i/117
    bridge.bar(voussoir(t,-.446,1.217),voussoir(t,-.446,1.371),.021,'Soot')
bridge.bar(voussoir(0,-.446,1.371),voussoir(span*5,-.446,1.371),.037,'Soot')
# The fifth arch meets a splayed abutment and the promenade on the far bank.
abutment=voussoir(5*span,0,0)
bridge.block(abutment+u*1.868+up*.412,u*1.941,v*.784,up*.621,'Concrete')
bridge.block(abutment+u*1.863+up*1.056,u*1.997,v*.853,up*.044,'Parapet')
bridge.block(abutment+u*1.868+up*.096,u*1.939,v*.918,up*.115,'Concrete')
bridge.block(abutment+u*1.891+up*.241,u*1.942,v*.853,up*.047,'Paris stone')
for row in range(4):
    for i in range(7):
        center=abutment+u*(.423+.547*i+.273*(row%2))-v*.796+up*(.367+.181*row)
        bridge.block(center,u*.266,v*.032,up*.083,'Paris stone')
for h,w,t,material_name in [(.082,.399,.193,'Concrete'),(.511,.304,.353,'Paris stone'),
                            (.904,.358,.063,'Parapet'),(1.187,.319,.134,'Paris stone'),
                            (1.349,.364,.043,'Parapet')]:
    bridge.block(abutment-v*.689+up*h,u*w,v*w,up*t,material_name)
top=abutment-v*.684+up*1.392
city_lamp(top.dot(east),top.dot(north),top.z,.851,'classic',power=1.132)
for i in range(25):
    t=span*5+.316+.139*i
    bridge.bar(voussoir(t,-.732,1.067),voussoir(t,-.732,1.379),.023,'Soot')
bridge.bar(voussoir(5*span+.291,-.732,1.38),voussoir(5*span+3.697,-.732,1.38),.037,'Soot')
bridge.flush('Limestone bridge')
slab(-10.392,-2.921,-2.496,27.216,5.462,2.716,'Paris stone')
slab(0,-28,-9.461,48,48,1.321,'Slate')
slab(0,-4.357,-6.454,48,2.638,8.99,'Concrete')
slab(0,-3.514,-1.927,48,.363,.464,'Paris stone')
for i in range(26):
    treetop(4.32+i*.57,-4.13,-2.035,rand(.456,.811),rand(.19,.437))
canopy.flush('Trees of the near quay')['breeze'] = .24

# A row of modest rooftops between the avenue and the river.
for i in range(8):
    x=-18.02+2.965*i
    d=-7.65+sin(i*1.566)
    roof=altitude(-4.347+.19*sin(i*1.32),d)
    # The western houses sit behind the full-height mansard. Only their
    # roof profiles are visible on the avenue side of the street.
    city_house(x,d,roof-7.82,2.962,2.333,6.88,choose(['cream','sandstone','white']),
               'mansard',rand(-.37,.27),floors=6,bays=4,roof_h=.94,
               roof_mat=choose(['slate','zinc']),dormers=4,balconies=i>=4,detail=int(i>=4),chimney=2)
for i in range(6):
    x=5.625+i*3.128
    d=-8.64+.257*sin(i*1.34)
    roof=altitude(-6.51+.146*sin(i*2.81),d)
    city_house(x,d,roof-7.023,3.071,3.248,6.203,'cream','mansard',.168*sin(i*1.71),
               floors=5,bays=4,roof_h=.82,roof_mat=('slate' if i%3 else 'zinc'),
               dormers=4,detail=1,chimney=2)

# Coursed limestone, zinc standing seams and tall inward-opening casements.
surface('Lutetian stone','f1d5ac',.704,texture=('c39b76',(1.81,2.43,3.76),.014))
surface('Chalk','f5e5cf',.654,texture=('c9b39a',(2.6,2.9,4.83),.021))
surface('Ashlar joint','bd9f84',.67)
surface('Flashing','7c8591',.363,.574)
surface('Zinc tile','788599',.394,.537,texture=('384661',(.89,.74,1.21),.011))
surface('Blue zinc','64798f',.377,.52,texture=('3c4861',(1.47,1.02,2.04),.012))
surface('Flue pot','b75f33',.59,texture=('804328',(4,3,2),.006))
surface('Mullion','795a46',.45,.168)
surface('Linen blind','d7c4a7',.61,texture=('ab8768',(3.462,1.19,4.27),.026))
surface('Faded shutter','687187',.491,.17,texture=('434954',(4.1,3.2,1.531),.009))
surface('Garnet pink','c82e57',.39)
surface('Coral pink','ef735c',.512)
surface('Balcony trough','3c483d',.479,.26)
surface('Street glazing','556477',.168,.513,texture=('1d2a44',(.48,.731,.54),.001))
surface('Silk curtain','d8b17f',.345,.106,texture=('856448',(3.87,2.9,.482),.002),glow=.25)
surface('Honey glazing','ffca83',.267,.19,texture=('b55219',(3.27,2.9,.542),.002),glow=1.91)
surface('Salon glazing','ffda8d',.236,.122,texture=('d57d39',(4.514,3.2,.48),.001),glow=1.27)
for name in ('Salon glazing','Honey glazing','Silk curtain'):
    nt=material(name).node_tree
    bs=nt.nodes.get('Principled BSDF')
    nt.links.new(bs.inputs['Base Color'].links[0].from_socket,bs.inputs['Emission Color'])
glass=['Street glazing','Street glazing','Silk curtain','Honey glazing','Salon glazing']
details=Pieces()


def apartment(x,d,y,rot,width,length,pitch_h,bays,finish,roof,floors=6):
    u,v=axes(rot)
    s=pitch_h
    z=altitude(y,d)-.983*s
    p=xyz(x,d,z)
    height=floors*s
    half=width*.5
    end=length*.5
    def local(a,t,h):
        return p+u*a+v*t+up*h
    def course(a,t,h,w,l,th,mat):
        details.block(local(a,t,h),u*(w*.5),v*(l*.5),up*(th*.5),mat)
    def windowbox(a,h,w):
        base=local(a,-end-.268*s,h)
        details.block(base,u*(w*.633),v*.048*s,up*.032*s,'Balcony trough')
        details.block(base+up*.024*s,u*(w*.642),v*.051*s,up*.009*s,'Flue pot')
        bloom=ornament.choice(['Garnet pink','Coral pink'])
        for j in range(11):
            q=base+u*w*1.176*(j/10-.5)+up*ornament.uniform(.047,.083)*s
            for k in range(5):
                a,b=axes(k*2.39)
                blade=q+(a+up*ornament.uniform(-.886,.84))*.049*s
                details.patch([q,blade+b*.026*s,blade+a*.028*s,blade-b*.026*s],
                              greens[ornament.randint(0,3)])
            if j%2:
                details.block(q+up*.058*s,u*.024*s,v*.026*s,up*.023*s,bloom)

    # Keep the main masonry shell and the broken roof profile in the depth
    # mesh. The narrow sills, casings and railings belong to the light map.
    group('09  •  Immeubles')
    box(p-up*(height*.5),(width,length,height),finish,.021*s,-yaw+rot)
    bottom=rectangle(p,u*(half+.044*s),v*(end+.047*s))
    knee=rectangle(p+up*.762*s,u*(half-.18*s),v*(end-.177*s))
    ridge=rectangle(p+up*.983*s,u*(half-.493*s),v*(end*.062))
    covering=Pieces()
    covering.join([bottom,knee,ridge],roof)
    covering.flush('Mansarde')
    group('10  •  Avenue')
    course(0,0,-.029*s,width+.188*s,length+.182*s,.072*s,'Parapet')
    course(0,0,-.089*s,width+.114*s,length+.117*s,.051*s,'Paris stone')
    course(0,0,.751*s,width-.309*s,length-.298*s,.043*s,'Flashing')
    course(0,0,.994*s,width-.973*s,length*.13,.041*s,'Flashing')
    for i in range(4):
        details.bar(bottom[i],knee[i],.046*s,'Flashing')
        details.bar(knee[i],ridge[i],.036*s,'Flashing')
    for i in range(1,bays*4):
        t=i/(bays*4)
        for a,b in [(bottom,knee),(knee,ridge)]:
            details.bar(a[0].lerp(a[1],t),b[0].lerp(b[1],t),.021*s,'Flashing')
    for side in (-1,1):
        course(side*(half-.084*s),-end-.045*s,-height*.5,.151*s,.076*s,height-.117*s,'Paris stone')
        for j in range(floors*4):
            course(side*(half-.086*s),-end-.088*s,-s*(j*.25+.206),.169*s,.032*s,.186*s,'Parapet')
        details.tube([local(side*(half-.134*s),-end-.129*s,-height),
                      local(side*(half-.134*s),-end-.129*s,-.136*s),
                      local(side*(half-.19*s),-end-.105*s,0)],.022*s,'Flashing')
        for k in range(floors):
            for f in (.177,.695):
                course(side*(half-.134*s),-end-.131*s,-s*(k+f),.062*s,.061*s,.021*s,'Flashing')
        # Party walls carry a group of terracotta pots and capped vents.
        for k in range(2):
            a=side*(half-(.249+.588*k)*s)
            t=(.149-.429*k)*s
            hh=rand(1.032,1.228)*s
            course(a,t,.604*s,.52*s,.302*s,2*(hh-.604*s),'Chalk')
            course(a,t,hh,.576*s,.347*s,.076*s,'Paris stone')
            for j in range(3):
                q=local(a+(j-1)*.171*s,t,hh+.023*s)
                h=rand(.12,.24)*s
                mat='Flue pot' if (j+k)%3 else 'Flashing'
                rod(q,q+up*h,.048*s,mat,.042*s,n=10)
                rod(q+up*h,q+up*(h+.031*s),.053*s,mat,n=10)
                rod(q+up*(h+.031*s),q+up*(h+.036*s),.033*s,'Soot',n=9)
    for level in range(floors):
        f=-s*(level+1)
        course(0,0,f+.041*s,width+.071*s,length+.074*s,.048*s,'Paris stone')
        for h in (.197,.42,.645,.865):
            course(0,-end,f+h*s,width-.161*s,.009*s,.0085*s,'Ashlar joint')
        if level in (0,floors-2):
            course(0,-end-.079*s,f+.106*s,width+.136*s,.257*s,.052*s,'Parapet')
            course(0,-end-.068*s,f+.069*s,width+.089*s,.204*s,.029*s,'Paris stone')
            course(0,-end-.197*s,f+.405*s,width+.118*s,.026*s,.033*s,'Soot')
            for h in (.164,.334):
                course(0,-end-.197*s,f+h*s,width+.118*s,.015*s,.017*s,'Soot')
            for i in range(14*bays+1):
                t=(width+.091*s)*(i/(14*bays)-.5)
                course(t,-end-.196*s,f+.263*s,.012*s,.012*s,.27*s,'Soot')
                if i%2==0 and i<14*bays:
                    q=local(t+(width+.091*s)/(14*bays),-end-.197*s,f+.247*s)
                    for hand in (-1,1):
                        m=q+u*.036*s*hand
                        details.bar(q-up*.084*s,m,.012*s,'Soot')
                        details.bar(m,q+up*.084*s,.012*s,'Soot')
        else:
            course(0,-end-.033*s,f+.069*s,width,.064*s,.031*s,'Parapet')
    for j in range(bays):
        a=(j-(bays-1)*.5)*(width-.233*s)/bays
        w=min((width-.333*s)/bays*.531,s*.369)
        for level in range(floors):
            f=-s*(level+1)
            h=f+.46*s
            # Deep stone surrounds, transom, paired doors and panelled sill.
            course(a,-end-.012*s,h,w+.123*s,.097*s,.727*s,'Parapet')
            course(a,-end-.058*s,h,w+.022*s,.041*s,.661*s,'Mullion')
            course(a,-end-.081*s,h,w-.018*s,.021*s,.611*s,choose(glass))
            course(a,-end-.101*s,h,.017*s,.019*s,.63*s,'Mullion')
            for t in (-.126,.132):
                course(a,-end-.099*s,h+t*s,w,.019*s,.012*s,'Mullion')
            course(a,-end-.074*s,h+.377*s,w+.167*s,.13*s,.035*s,'Parapet')
            course(a,-end-.068*s,h-.341*s,w+.134*s,.126*s,.044*s,'Parapet')
            for sign in (-1,1):
                course(a+sign*(w*.5+.039*s),-end-.08*s,h,.036*s,.071*s,.696*s,'Paris stone')
                course(a+sign*(w*.5+.039*s),-end-.101*s,h+.304*s,.063*s,.078*s,.069*s,'Parapet')
            # A few half-lowered sun blinds. The slats at the sides fold
            # back against the stone when the shutters are open.
            if ornament.random()<.224:
                drop=ornament.uniform(.084,.319)*s
                course(a,-end-.129*s,h+.31*s-drop*.5,w,.014*s,drop,'Linen blind')
                course(a,-end-.129*s,h+.31*s-drop,w+.006*s,.029*s,.017*s,'Mullion')
            if ornament.random()<.187:
                for sign in (-1,1):
                    t=a+sign*(w*.5+.097*s)
                    course(t,-end-.101*s,h,.073*s,.041*s,.663*s,'Faded shutter')
                    for i in range(7):
                        course(t,-end-.123*s,h+(i-3)*.083*s,.059*s,.014*s,.017*s,'Flashing')
            if level in (0,floors-2):
                for sign in (-1,1):
                    course(a+sign*.43*w,-end-.086*s,f-.033*s,.055*s,.151*s,.144*s,'Parapet')
                if ornament.random()<.346:
                    windowbox(a,f+.336*s,w)
            elif level<floors-1:
                course(a,-end-.139*s,f+.319*s,w+.111*s,.023*s,.026*s,'Soot')
                course(a,-end-.139*s,f+.171*s,w+.111*s,.023*s,.016*s,'Soot')
                for i in range(8):
                    course(a+(i/7-.5)*(w+.09*s),-end-.139*s,f+.236*s,.013*s,.014*s,.16*s,'Soot')

        # Round-headed lucarne set just in front of the mansard pitch.
        c=a*.926
        r=min(w*.69,.246*s)
        course(c,-end+.149*s,.349*s,2*r,.314*s,.544*s,roof)
        course(c,-end-.015*s,.324*s,1.58*r,.04*s,.449*s,'Parapet')
        course(c,-end-.045*s,.324*s,1.377*r,.038*s,.418*s,choose(['Honey glazing','Salon glazing','Street glazing','Silk curtain']))
        course(c,-end-.075*s,.324*s,.019*s,.021*s,.435*s,'Mullion')
        course(c,-end-.071*s,.391*s,1.416*r,.021*s,.015*s,'Mullion')
        course(c,-end-.082*s,.101*s,2.17*r,.151*s,.047*s,'Flashing')
        for t in range(12):
            def cornice(j,depth):
                angle=j*pi/12
                return local(c+1.092*r*cos(angle),depth,.543*s+.694*r*sin(angle))
            aa,bb=cornice(t,-end-.096*s),cornice(t+1,-end-.096*s)
            details.patch([aa,bb,cornice(t+1,-end+.357*s),cornice(t,-end+.357*s)],'Blue zinc')
            details.patch([aa,bb,local(c,-end-.096*s,.531*s)],'Blue zinc')
            details.bar(aa,bb,.029*s,'Flashing')
            center=local(c,-end-.096*s,.533*s)
            details.bar(center.lerp(aa,.742),center.lerp(bb,.742),.018*s,'Flashing')
        for sign in (-1,1):
            course(c+sign*.868*r,-end-.039*s,.343*s,.21*r,.064*s,.467*s,'Flashing')
            course(c+sign*.868*r,-end-.069*s,.493*s,.29*r,.081*s,.044*s,'Flashing')
    # Windows return round the visible end of a street block.
    side=1 if rot<0 else -1
    count=max(2,round(length/(.713*s)))
    for level in range(floors):
        for j in range(count):
            t=length*((j+.5)/count-.5)
            h=-s*(level+.521)
            course(side*(half+.017*s),t,h,.047*s,.431*s,.703*s,'Paris stone')
            course(side*(half+.05*s),t,h,.031*s,.301*s,.573*s,choose(glass))
            course(side*(half+.071*s),t,h,.013*s,.017*s,.589*s,'Mullion')
            course(side*(half+.071*s),t,h+.114*s,.019*s,.314*s,.018*s,'Mullion')


for building in [
        (-12.86,-14.81,-3.977,-.258,9.68,4.29,1.79,7,'Lutetian stone','Blue zinc'),
        (-1.286,-14.36,-4.409,.311,9.13,4.53,1.713,7,'Chalk','Zinc tile'),
        (11.75,-14.17,-7.323,-.241,9.814,4.792,1.967,7,'Paris stone','Blue zinc'),
        (3.84,-22.66,-6.083,-.293,8.267,5.413,2.315,5,'Lutetian stone','Zinc tile'),
        (12.516,-32.2,-7.242,-.304,14.821,6.83,2.845,7,'Paris stone','Blue zinc')]:
    apartment(*building)
details.flush('Dormers, casements and cast iron')

group('11  •  Avenue trees')
for x,d,h in [(-6.74,-31.31,8.74),(-3.67,-34.13,10.37),(-1.16,-32.68,8.24),
              (1.83,-34.36,6.64),(5.38,-42.72,6.33),(8.18,-41.68,5.67),
              (12.349,-39.7,5.47),(16.1,-41.28,7.214),(18.411,-41.81,6.17),
              (20.327,-40.579,7.829),(22.73,-42.11,7.377)]:
    city_tree(x,d,-8.799,h,1.277)

# The terrace is close to the lens. Build it at a larger scale than the
# surrounding streets, retaining the same light and camera projection.
group('11  •  Chambre de bonne')
floor=-7.441
surface('Balcony flagstone','e8cbac',.521,texture=('9b7658',(.98,1.3,1),.037))
surface('Wrought iron','232229',.326,.497,texture=('16131c',(2.6,3.8,5.1),.008))
surface('Patinated copper','9c744f',.41,.569)
surface('Lead','57677a',.372,.44,texture=('36435c',(.85,.42,.56),.031))
surface('Buttered limestone','f4d8ab',.56,texture=('b4947d',(1.63,2.551,.79),.039))
surface('Sash','494343',.389,.46)
surface('Silk drape','f8bc72',.49,texture=('9e6039',(.711,3.282,.12),.006),glow=.73)
surface('Evening glass','ffaf47',.162,.439,glow=1.322)
surface('Lantern','ffba5e',.29,.177,glow=6.7)

# Roof surface with a rolled lead seam on each strip. The cheeks of the
# projecting windows continue back to meet the roof on both sides.
mansard=Pieces()
endpoints=[(-26.73175,-45.01725),(-1.623,-44.481),(-5.238,-40.115),(-24.70675,-40.49875)]
low=[xyz(x,d,floor) for x,d in endpoints[:2]]
high=[xyz(x,d,7.16-(x+5.238)*.121) for x,d in reversed(endpoints[2:])]
corners=[low[0],low[1],high[1],high[0]]
# Keep each vaulted sheet on the ruled surface defined by its own seams.
# A single quadrilateral across the sloped ridge would twist through them.
back=[p+north*6.38 for p in corners]
mansard.join([back,corners],'Lead',False)
mansard.patch(list(reversed(back)),'Lead')
sheets=25
for i in range(sheets):
    a,b=i/sheets,(i+1)/sheets
    mansard.patch([low[0].lerp(low[1],a),low[0].lerp(low[1],b),
                   high[0].lerp(high[1],b),high[0].lerp(high[1],a)],'Lead')
for i in range(sheets+1):
    p=low[0].lerp(low[1],i/sheets)-north*.035
    q=high[0].lerp(high[1],i/sheets)-north*.035
    mansard.bar(p,q,.088,'Flashing')
for t in (.255,.491,.732,.957):
    mansard.bar(low[0].lerp(high[0],t),low[1].lerp(high[1],t),.042,'Flashing')
mansard.tube([high[0],high[1]],.106,'Blue zinc')
for x,d,z,w in [(-9.81,-38.167,9.59,2.834),(-16.84,-38.691,9.828,2.339)]:
    slab(x,d,(z+7.266)*.5,w,1.639,z-7.266,'Buttered limestone',.037)
    slab(x,d,z,w+.263,1.773,.218,'Paris stone',.026)
    slab(x,d,z-.194,w+.147,1.721,.167,'Parapet',.024)
    slab(x,d,z+.118,w+.344,1.882,.077,'Lead',.017)
    for k in range(1 if x<-12 else 3):
        slab(x,d,z-.61-k*.647,w+.019,1.654,.023,'Ashlar joint',0)
    for i in range(3):
        p=xyz(x+w*(i-1)*.312,d,z+.047)
        h=rand(.583,1.196)
        lathe(p,[(0,.248),(.154,.245),(.167,.198),(h,.181),(h+.024,.229),(h+.079,.228)],
              'Flue pot' if i!=1 else 'Flashing',20)
        lathe(p,[(h+.068,.169),(h+.089,.167)],'Soot',20)


def bay_window(x,d,angle,lit):
    a,b=axes(angle)
    p=xyz(x,d,floor)
    def at(u,t,h):
        return p+a*u+b*t+up*h
    def block(u,t,z,w,l,h,m):
        box(at(u,t,z),(w,l,h),m,.018,angle-yaw)
    def outline(rx,rz,t,h):
        pts=[at(-rx,t,.425),at(rx,t,.425)]
        pts.extend(at(rx*cos(i*pi/24),t,h+rz*sin(i*pi/24)) for i in range(25))
        return pts

    spring=11.314
    mansard.join([outline(2.225,1.843,5.694,spring),outline(2.225,1.843,.137,spring)],'Lead')
    mansard.patch(outline(2.147,1.72,.122,spring),'Buttered limestone')
    mansard.patch(outline(1.748,1.385,.099,spring),'Sash')
    mansard.patch(outline(1.547,1.199,.072,spring),'Evening glass' if lit else 'Street glazing')
    for rx,rz,t,th,mat in [(2.248,1.84,.031,.25,'Flashing'),
                            (2.102,1.763,-.104,.196,'Buttered limestone'),
                            (1.963,1.576,-.218,.196,'Parapet'),
                            (1.764,1.389,-.214,.108,'Paris stone'),
                            (1.664,1.247,-.095,.087,'Sash')]:
        mould=[]
        for i in range(27):
            angle_i=i*pi/26
            def corner(q,r):
                return at((rx+q)*cos(angle_i),t+r,spring+(rz+q)*sin(angle_i))
            mould.append([corner(0,0),corner(th,0),corner(th,.468),corner(0,.468)])
        mansard.join(mould,mat)
    for hand in (-1,1):
        block(hand*1.951,-.013,5.977,.438,.396,10.693,'Buttered limestone')
        block(hand*1.811,-.241,5.979,.099,.114,10.676,'Paris stone')
        block(hand*1.648,-.036,5.959,.189,.267,10.861,'Sash')
        block(hand*1.951,-.014,11.245,.629,.683,.335,'Parapet')
        block(hand*1.924,-.041,11.023,.578,.491,.145,'Ashlar joint')
        block(hand*1.919,-.036,1.257,.664,.552,.643,'Paris stone')
        if lit:
            def curtain(i,j):
                h=j*.482+.648
                w=i/24
                spread=.519+.158*cos(.61*h)
                return at(hand*(1.532-w*spread),.003+.046*cos(4*w*pi),h)
            grid_mesh('Curtains',24,22,curtain,'Silk drape')
    block(0,-.094,6.524,.142,.192,12.163,'Sash')
    for h in (1.106,4.646,8.189,11.281):
        block(0,-.084,h,3.23,.171,.143,'Sash')
    for hand in (-1,1):
        block(hand*1.651,-.132,6.121,.033,.039,10.091,'Patinated copper')
    block(.16,-.219,6.677,.055,.142,.394,'Old brass')
    block(0,-.21,.799,4.809,1.276,.243,'Paris stone')
    block(0,-.209,.583,4.58,1.131,.243,'Buttered limestone')
    block(0,0,.231,4.331,.83,.482,'Lead')
    block(0,-.43,.126,4.418,.116,.14,'Flashing')
    if lit:
        lamp('Lueur',at(.118,-.47,5.193),132,2.88,'ffb761',at(4.44,-1.43,3.92))


bay_window(-6.936,-46.247,.586,True)
bay_window(-14.682,-45.677,.274,False)
bay_window(-21.942,-45.852,.192,True)
mansard.flush('Plaster and zinc')

# Coach lantern, sheathed gas line and forged bracket.
def bezier(points,n=9):
    pts=[points[0]]
    for j in range(0,len(points)-1,3):
        a,b,c,d=points[j:j+4]
        for i in range(1,n+1):
            t=i/n
            pts.append(a*(1-t)**3 + b*(3*t*(1-t)**2) + c*(3*t*t*(1-t)) + d*t**3)
    return pts


scroll=Pieces()
fixture=xyz(-3.756,-47.181,floor+9.008)
wall=xyz(-5.198,-45.296,floor+9.008)
scroll.block(wall,east*.148,north*.271,up*.766,'Wrought iron')
bracket=[wall,wall+up*1.15,wall+up*2.16,wall.lerp(fixture,.56)+up*2.17,
         fixture+up*2.181,fixture+up*1.79,fixture+up*1.54]
scroll.tube(bezier(bracket),.061,'Wrought iron',9)
scroll.tube(bezier([wall+up*.864,wall+up*1.353,fixture+up*1.22,
                    fixture+up*1.764]),.047,'Wrought iron')
lathe(fixture,[(1.067,.492),(1.109,.637),(1.191,.638),(1.387,.218),
               (1.453,.116),(1.533,.162),(1.681,.044)],'Wrought iron',6)
lathe(fixture,[(1.091,.616),(1.114,.654),(1.153,.653)],'Old brass',6,caps=False)
lathe(fixture,[(-.332,.331),(1.073,.531)],'Lantern',6)
lathe(fixture,[(-.753,.038),(-.668,.113),(-.542,.088),(-.392,.411),
               (-.321,.431)],'Wrought iron',6)
lathe(fixture,[(-.411,.396),(-.383,.429),(-.356,.431)],'Old brass',6,caps=False)
for i in range(6):
    q=axes(i*pi/3)[0]
    scroll.bar(fixture+q*.344-up*.37,fixture+q*.554+up*1.098,.063,'Wrought iron')
lamp('Balcon lamp',fixture+up*.376+east*.691,25,.421,'ffb159')
lamp('Warm sill',fixture+up*.311-east*.687,46,.423,'ffac4b')

# Flagstones and the deep limestone lip at the edge of the terrace.
def rail(x,h=0):
    return xyz(x,-48.182-.54*x,floor+h)


corners=[xyz(-24,-78,floor),xyz(24,-78,floor),rail(24),rail(-4.62),xyz(-24,-45.686,floor)]
scroll.join([[p-up*.76 for p in corners],corners],'Balcony flagstone')
for i in range(-1,19):
    x=-20+i*2.53
    scroll.bar(xyz(x,-78,floor),rail(max(-4.62,x))+east*min(0,x+4.62),.029,'Ashlar joint')
for i in range(11):
    d=-76+i*2.753
    scroll.bar(xyz(-24,d,floor),xyz(min(24,(-48.182-d)/.54),d,floor),.028,'Ashlar joint')

# Paired C-scrolls in the railing, double volutes under the handrail and
# a cast rosette at the centre of each panel. Profiles follow the balcony.
rail_u,rail_v=axes(atan2(-.54,1))
start=-4.62
step=2.396
panels=12
end=start+panels*step
for z,w,mat in [(.28,.526,'Paris stone'),(.521,.269,'Parapet'),(.829,.132,'Wrought iron'),
                (1.058,.074,'Wrought iron'),(4.865,.093,'Wrought iron'),
                (5.427,.128,'Wrought iron'),(5.59,.215,'Wrought iron'),
                (5.719,.052,'Patinated copper')]:
    scroll.bar(rail(start,z),rail(end,z),w,mat)
for i in range(panels+1):
    x=start+i*step
    post=rail(x)
    scroll.bar(post+up*.375,post+up*5.613,.157,'Wrought iron')
    for z in (.886,1.203,4.698,5.412):
        scroll.block(post+up*z,rail_u*.134,rail_v*.137,up*.063,'Wrought iron')
    if i==panels: break
    center=rail(x+.5*step,2.948)
    scroll.bar(center-up*1.901,center+up*1.914,.074,'Wrought iron')
    for j in range(5):
        p=center+up*2.196+rail_u*(j-2)*.512
        scroll.tube([p+(up*cos(t*pi/7)+rail_u*sin(t*pi/7))*.228
                     for t in range(15)],.039,'Wrought iron',5)
    for left in (-1,1):
        u=rail_u*left
        for above in (-1,1):
            z=up*above
            def curl(points,w):
                scroll.tube(bezier([center+u*a+z*b for a,b in points],8),w,'Wrought iron')
            curl([(.042,.024),(.179,.273),(1.179,.651),(1.173,1.301),
                  (1.184,1.938),(.351,2.107),(.34,1.478),
                  (.327,1.121),(.753,1.169),(.696,1.505)],.064)
            curl([(.07,1.021),(.166,1.311),(.627,1.052),(.541,.805),
                  (.473,.607),(.276,.715),(.319,.814)],.046)
        for h in (2.206,-2.025):
            scroll.bar(center+u*.72+up*(h-.213),center+u*.72+up*(h+.213),.071,'Wrought iron')
    for j in range(8):
        ray=rail_u*cos(j*pi/4)+up*sin(j*pi/4)
        scroll.tube([center-rail_v*.143,center+ray*.269-rail_v*.103],.072,'Wrought iron',6)
    rod(center-rail_v*.209,center,.101,'Patinated copper',n=10)
scroll.flush('Fer forgé')

group('11  •  Petit café')
surface('Bamboo','d79c53',.317,.039,texture=('744229',(2.02,2.26,.48),.017))
surface('Rattan ties','34201d',.412,.174)
surface('Cane ivory','f7e9d1',.458)
surface('Cane ink','181923',.451)
surface('Carrara','f5e9dd',.291,.089,texture=('aba498',(.34,.63,1.86),.011))
surface('Gilt edge','c49b63',.28,.755)
surface('Copper cup','d59446',.317,.625)
surface('Wax light','ff972d',.271,.042,glow=3.94)
glass_vase=surface('Glass vase','f6faed',.045)
vase_bs=glass_vase.node_tree.nodes.get('Principled BSDF')
vase_bs.inputs['Transmission Weight'].default_value=.986
vase_bs.inputs['Coat Weight'].default_value=.257
vase_bs.inputs['Coat Roughness'].default_value=.026
vase_bs.inputs['IOR'].default_value=1.478
chairs=Pieces()


def wicker(patch,m,n):
    # Two sets of cane ribbons pass over and under one another. Map both
    # to the same bent backrest or circular seat, changing only their weave.
    for vertical in (False,True):
        columns,rows=(m,n) if vertical else (n,m)
        for j in range(columns):
            prev=None
            for k in range(2*rows+1):
                z=0 if k%2==0 else .023*(-1 if (j+k//2)%2 else 1)
                def point(s):
                    a=(j+.5+s)/columns
                    b=k/(rows*2)
                    return patch(a,b,z) if vertical else patch(b,a,-z)
                pair=[point(-.479),point(.479)]
                if prev:
                    chairs.patch([prev[0],prev[1],pair[1],pair[0]],'Cane ink' if vertical else 'Cane ivory')
                prev=pair


def bistro_chair(x,d,angle):
    p=xyz(x,d,floor)
    u,v=axes(angle)
    def at(a,t,h):
        return p+u*a+v*t+up*h
    def backrest(a,z,offset=0):
        return at(a,1.472+.157*(z-2.296)-.254*a*a+offset,z)
    def seat(s,t,q):
        a,b=s*2-1,t*2-1
        x=a*sqrt(1-.5*b*b)
        y=b*sqrt(1-.5*a*a)
        return at(x*1.644,y*1.644,2.23+.053*(x*x+y*y)+q)
    def back_panel(s,t,q):
        x=2*s-1
        h=2.697+t*(1.893+.968*sqrt(max(0,1-x*x)))
        return backrest(1.269*x,h,q)
    wicker(seat,25,25)
    wicker(back_panel,21,23)
    for h,r,w,mat in [(2.204,1.69,.109,'Bamboo'),(2.021,1.637,.081,'Rattan ties'),
                       (1.934,1.614,.054,'Bamboo'),(1.232,1.505,.054,'Bamboo')]:
        chairs.tube([at(r*cos(i*pi/28),r*sin(i*pi/28),h) for i in range(57)],w,mat,10)
    for hand in (-1,1):
        c=hand*1.318
        # The swept rear legs continue through the seat into the arch.
        # Wrappings protect the cane at the joints.
        for direction in (-1,1):
            foot=at(c*1.128,direction*1.604,.061)
            junction=at(c,direction*1.011,2.192)
            path=bezier([foot,at(c*1.09,direction*1.254,.616),
                         at(c,direction*.993,1.744),junction],12)
            if direction==1:
                path.extend([backrest(c,2.192+i*.1995) for i in range(1,13)])
            chairs.tube(path,.121,'Bamboo',12)
            for i in [0,5,9,10]+([14,15,21] if direction==1 else []):
                chairs.tube([path[i],path[i].lerp(path[i+1],.55)],.134,'Rattan ties',10)
            chairs.tube([foot,foot.lerp(path[1],.714)],.134,'Wrought iron')
            chairs.tube(bezier([path[5],at(c,direction*.969,1.926),
                                at(c*.326,direction*1.081,1.792),at(0,direction*1.552,2.048)]),.052,'Bamboo')
    chairs.tube([backrest(1.318*cos(i*pi/32),4.586+1.09*sin(i*pi/32))
                 for i in range(33)],.122,'Bamboo',12)
    chairs.tube([backrest(1.314*(i/8-1),2.668) for i in range(17)],.075,'Bamboo',10)


bistro_chair(-6.344,-55.643,.856)
bistro_chair(.829,-61.623,-2.339)
chairs.flush('Bentwood and woven cane')

# Cast pedestal, polished marble, beaded rim and a filigree candle cup.
table=xyz(-3.138,-59.18,floor)
table_height=3.812
lathe(table,[(.187,.387),(.467,.315),(.519,.432),(.672,.421),(.88,.248),
             (1.077,.21),(1.158,.255),(1.193,.227),(3.08,.172),(3.226,.357),
             (3.378,.416),(3.491,.647),(3.547,.668)],'Wrought iron',28)
metal=Pieces()
for i in range(4):
    a=axes(i*pi/2+.411)[0]
    metal.tube(bezier([table+up*.77,table+a*.649+up*1.217,table+a*1.089+up*.119,
                       table+a*1.533+up*.118]),.113,'Wrought iron',10)
    metal.tube(bezier([table+up*2.228,table+a*.475+up*2.814,
                       table+a*.511+up*3.373,table+a*1.573+up*3.569]),.055,'Wrought iron')
lathe(table,[(3.509,3.078),(3.528,3.283),(3.581,3.34),(3.709,3.348),(3.73,3.316)],'Gilt edge',96)
lathe(table,[(3.7,3.291),(3.777,3.309),(table_height,3.219)],'Carrara',96)
votive=table+up*table_height+east*1.074+north*.259
lathe(votive,[(0,.468),(.043,.536),(.126,.517),(.158,.434)],'Copper cup')
lathe(votive,[(.139,.402),(.792,.372),(.996,.345)],'Wax light')
lathe(votive,[(.981,.462),(1.04,.493),(1.09,.491),(1.106,.416)],'Gilt edge')
for j in range(14):
    for sign in (-1,1):
        helix=[]
        for i in range(16):
            t=i/15
            a=2*pi*j/14+sign*1.507*t
            helix.append(votive+axes(a)[0]*(.484+.046*sin(t*pi))+up*(.131+.895*t))
        metal.tube(helix,.024,'Copper cup',5)
metal.flush('Pedestal and votive')
lamp('Veilleuse',votive+up*1.166,4.583,.24,'ff9746')
lamp('Candle pool',votive+up*.611+east*.559,1.941,.216,'ff8729')
vase=table-east*.586+north*.179+up*table_height
lathe(vase,[(0,.372),(.067,.469),(.143,.468),(.224,.452),(.472,.344),(.85,.219),
            (1.206,.221),(1.247,.268),(1.272,.26),(1.255,.199),
            (.86,.179),(.37,.337),(.14,.415)],glass_vase).visible_shadow=False
lathe(vase,[(.069,.464),(.078,.471),(.104,.47),(.116,.461)],'Gilt edge',caps=False)
lathe(vase,[(1.198,.214),(1.222,.244),(1.241,.253)],'Gilt edge',caps=False)

# Rose and coral geraniums in a folded copper window box. Each flower head
# is an umbel of little florets with a pale centre.
group('12  •  Geraniums')
surface('Old terra cotta','bf7956',texture=('854932',(1.73,1.58,1.22),.057))
surface('Planter soil','49312a',texture=('1f1c1a',(7,6,3),.038))
surface('Vert-de-gris','556459',.398,.461,texture=('233432',(.86,1.42,1.22),.011))
stem='55643a'
leaf_colors=[foliage('Pelargonium '+h,h) for h in ('324423','495f27','668139','799443','9aa34f')]
petals=[[foliage('Rose '+h,h) for h in pair] for pair in (
    ('bd2145','f5425a','ff9776'),('ef4d8b','fa79a8','ffb7c4'),
    ('e88199','ffa6b1','ffe1d5'),('aa123d','d90442','f4466f'))]
florets=Pieces()


def umbel(p,r,shade):
    # Even spacing on a domed head. Orient the five petals of each floret
    # about its own tangent plane, with the outer florets turning down.
    count=53
    for i in range(count):
        h=1-i*1.64/count
        v=axes(i*2.4)[0]
        normal=up*h+v*sqrt(1-h*h)
        q=p+normal*(r*rand(.658,.851))
        tangent=normal.cross(up if i else east).normalized()
        side=tangent.cross(normal)
        k=rand(0,2*pi)
        for j in range(5):
            theta=k+2*pi*j/5
            ray=(tangent*cos(theta)+side*sin(theta))*r
            cross=(side*cos(theta)-tangent*sin(theta))*r
            rim=q+ray*rand(.145,.211)+normal*(r*.096)
            florets.patch([q,rim+cross*.087,rim+ray*.061,rim-cross*.087],
                          petals[shade][choose([0,0,1,1,1,2])])
        florets.patch([q+normal*.071*r,q+tangent*.053*r,q+side*.05*r],'ffdfa8')


def geranium_leaf(p,r,theta):
    u,v=axes(theta)
    mid=p+u*r*.546+up*r*.341
    q=p+u*r+up*r*rand(-.24,.427)
    m=choose(leaf_colors)
    for sign in (-1,1):
        flank=sign*v*r*.448
        florets.patch([p,p+flank*.75+u*r*.031,mid+flank-up*.128*r,mid],m)
        florets.patch([mid,mid+flank-up*.128*r,q+flank*.58-u*r*.085,q],m)


def spray(p,h,r,shade):
    c=p+up*h
    florets.tube([p,c-up*r*.474,c],r*.081,stem,5)
    for j in range(5):
        angle=j*2.4
        lower=p+up*h*(.58+.061*j)
        upper=lower+axes(angle)[0]*r*.391+up*.226*r
        flank=upper+axes(angle+.171)[0]*r*.688+up*.192*r
        q=upper.lerp(flank,.619)+up*.173*r
        width=axes(angle)[1]*.332*r
        florets.bar(lower,upper,.053*r,stem)
        florets.patch([upper,q+width,flank,q-width],leaf_colors[j%4])
    for j in range(16):
        a=j*2.4
        v=axes(a)[0]
        q=p+v*r*rand(.18,.873)+up*h*rand(.16,.61)
        florets.bar(p,q,.039*r,stem)
        geranium_leaf(q,r*rand(.662,1.198),a)
    umbel(c,r,shade)


# Projecting trough and two turned clay pots.
pot=rail(-2.66,4.38)-rail_v*.782
florets.join([rectangle(pot,rail_u*2.242,rail_v*.511),
               rectangle(pot+up*1.122,rail_u*2.539,rail_v*.736)],'Vert-de-gris')
florets.block(pot+up*1.132,rail_u*2.613,rail_v*.769,up*.089,'Patinated copper')
florets.block(pot+up*1.229,rail_u*2.514,rail_v*.677,up*.023,'Planter soil')
for sign in (-1,1):
    p=pot+rail_u*sign*1.721
    florets.tube([p-rail_v*.524,p+rail_v*.959,p+rail_v*.968+up*1.404,
                  p+rail_v*.539+up*1.407],.082,'Wrought iron',8)
for j in range(2):
    for i in range(7):
        p=pot+rail_u*((i-3)*.721+rand(-.148,.169))+rail_v*(j-.5)*.76+up*1.198
        spray(p,rand(.63,1.37)+j*.485,rand(.299,.595),choose([0,1,2,3]))
for i in range(8):
    p=pot+rail_u*rand(-2.36,2.36)+up*1.374
    for j in range(10):
        q=p-rail_v*(.894 if j==0 else .039)+rail_u*rand(-.161,.142)-up*.193
        florets.bar(p,q,.026,stem)
        geranium_leaf(q,rand(.208,.365),-2.11+j*2.4)
        p=q


def terracotta(x,d,r):
    p=xyz(x,d,floor)
    lathe(p,[(z*r,w*r) for z,w in [(.017,.628),(.092,.648),(.147,.648),
           (.173,.592),(.247,.612),(.267,.637),(.291,.635),
           (.305,.627),(.977,.798),(1.434,.913),(1.465,.942),
           (1.492,.945),(1.52,.935),(1.607,.957),(1.623,1.011),(1.664,1.01),
           (1.683,.982),(1.957,1.042),(2,1.029),(2,.932),(1.878,.91)]],'Old terra cotta')
    rod(p+up*1.813*r,p+up*1.882*r,.93*r,'Planter soil',n=32)
    return p+up*1.88*r


p=terracotta(-6.23,-50.614,1.067)
for i in range(9):
    spray(p+axes(i*2.399)[0]*.719,rand(1.247,2.025),rand(.441,.651),choose([0,1,2]))
for i in range(5):
    u,v=axes(2.4*i)
    q=vase+u*.092
    c=q+up*(rand(1.686,2.109)+(.342 if i==0 else 0))+u*(.138 if not i else .447)
    bend=q+up*1.232
    florets.tube([vase-u*.117+up*.053,bend,bend.lerp(c,.487)+up*.07,c],.038,stem,6)
    geranium_leaf(q+up*1.264,.523,2.4*i)
    umbel(c,rand(.272,.417),choose([1,1,2]))
    tip=bend.lerp(c,.45)+v*.464
    throat=bend.lerp(c,.45)
    mid=throat.lerp(tip,.561)+up*.136
    florets.patch([throat,mid+u*.175,tip,mid-u*.152],leaf_colors[2])
florets.flush('Géraniums et bouquet')['breeze'] = .46

# A clipped olive in a weathered pot. The woody limbs fork into thin
# silvery sprays, keeping the neighbouring window visible through the leaves.
olive=Pieces()
olive_green=[foliage('Olive '+h,h) for h in ('333e29','4f5b35','747e42','939956','beb278')]
p=terracotta(-9.723,-53.589,1.569)
root=p-east*.069
trunk=bezier([root,p+up*1.043+east*.449,p+up*1.628-east*.42,p+up*3.467])
olive.tube(trunk,.144,'Bark',11)
for i in range(13):
    az=i*2.3999
    side=axes(az)[0]
    joint=trunk[5+i%5]
    crown=trunk[-1]+side*(2.836-i*.169)+up*(.534+i*.331)
    fork=joint.lerp(crown,.481)+up*.464
    olive.tube([joint,fork,crown],rand(.049,.091),'Bark',8)
    for j in range(9):
        a=az+2.4*j
        sprig=crown+axes(a)[0]*rand(.421,1.117)+up*rand(.117,1.127)
        start=fork.lerp(crown,rand(.211,.749))
        olive.tube([start,sprig],.034,'Bark',6)
        for k in range(5):
            angle=a+2.4*k
            q=sprig+axes(angle)[0]*rand(.159,.513)+up*rand(.119,.717)
            olive.bar(sprig,q,.021,'Bark')
            for h in range(10):
                u,v=axes(angle+2.41*h)
                o=sprig.lerp(q,(h+.5)*.1)
                tip=o+u*rand(.147,.411)+up*rand(.114,.287)
                rim=o.lerp(tip,.457)+up*.048
                w=v*rand(.047,.088)
                olive.patch([o,rim+w,tip,rim-w],choose(olive_green))
olive.flush('Olivier')['breeze'] = .34

# The garden paths are edged with low shrubs, leaving the iron feet visible
# through breaks in the canopy. The taller lindens belong to the lower court.
group('12  •  Understorey')
for i in range(82):
    x=rand(-18,18)
    if abs(x)<3.46: continue
    treetop(x,rand(6.32,7.54),-1.147,rand(.362,.945),rand(.208,.526))
for i in range(17):
    treetop(-4.68+i*.532,rand(6.331,7.41),-1.147,rand(.281,.482),rand(.16,.426))
for i in range(13):
    treetop((i-6)*.499,14.56+rand(-.29,.36),-1.129,rand(.524,.981),rand(.291,.553))
for i in range(17):
    treetop(7.689+i*.558,6.276+rand(-.216,.327),-1.147,rand(.419,.864),rand(.312,.459))
canopy.flush('Clipped hedges')['breeze'] = .23
for x,d,h in [(-1.514,-34.83,5.41),(2.688,-39.18,5.63),(6.416,-44.44,5.551),
              (8.291,-44.63,5.66),(11.919,-41.85,6.32)]:
    city_tree(x,d,-8.796,h,1.431)

# The park and the riverside street continue past the edges of the wide view.
for hand in (-1,1):
    for d,z,h in [(21,-2.59,1.79),(15,-1.155,1.84),(9,-1.159,1.766),(6.861,-1.151,1.52)]:
        for i in range(2):
            x=hand*(20.619+1.328*i+rand(-.149,.186))
            treetop(x,d+rand(-.312,.345),z,h*rand(.926,1.24),rand(.763,.971))
for i in range(10):
    treetop(17.558+i*.563,6.371+rand(-.142,.19),-1.147,rand(.451,.844),rand(.287,.495))
    treetop(18.942+i*.531,-4.133,-2.035,rand(.456,.811),rand(.19,.437))
trunks.flush('Quayside trunks')
quay=canopy.flush('Quayside planting')
quay['breeze']=.29
trees=quay.data
trees.polygons.foreach_set('use_smooth',[True]*len(trees.polygons))
apartment(22.31,-24.91,-6.432,.116,7.686,5.373,2.439,5,'Chalk','Zinc tile')
details.flush('Riverside apartments')

# Pools of light from the bridge abutments, the windows below and the
# open room behind the camera. They come up gently as the sun goes down.
group('11  •  Lamplight')
def pool(name,p,target,power,size,tint,evening=.5):
    source=lamp(name,p,power,size,tint,target)
    for f,phase in moments:
        gain={'day':.083,'dawn':.386,'evening':evening,'dusk':.918,'night':1}[phase]
        key(source.data,'energy',power*gain,f)


pool('Invalides',dome-east*.624-north*1.312+up*1.45,dome+up*2.98,14,1.05,'ffc062')
pool('Couronne',dome+east*1.078-north*.991+up*3.77,dome+up*3.047,23,.882,'ffc76b')
pool('Gilded edge',iron(109,69,161),iron(0,0,176),321.3,6.264,'ffb067',2.17)
for i in range(1,6):
    pool('Arch lights',voussoir(i*span,-1.181,.304),voussoir(i*span,-.421,.942),
         12.148,.601,'ffb769')
for x in (-20.144,-11.38,-4.861,4.75,9.923,14.313,20.662):
    pool('Jardins',xyz(x,5.273,-.496),xyz(x,7.116,-.184),17.134,1.09,'ffb965')
for x in (-8.613,-2.492,3.916,7.866,13.241,16.599):
    pool('Parc',xyz(x,12.417,1.621),xyz(x-.932,15.341,.034),28.14,1.593,'ffc279')
pool('Gold on limestone',xyz(-4.132,-35.251,5.31),xyz(3.37,-24.06,-3.19),
     271,10.113,'ffcd95',.97)
pool('Lit arcade',xyz(5.574,-39.523,-6.681),xyz(9.595,-36.72,-.37),
     71,4.851,'ffbe7c')
pool('Lit courtyard',xyz(-2.712,-22.432,-7.772),xyz(-.994,-16.712,-2.354),
     52,3.2,'ffbc78')
pool('Lumière du soir',xyz(-6.89,-46.351,1.52),table+up*3.87,392,4.8,'ffbc7c',.74)
pool('Salon',xyz(-2.679,-65.864,.612),table+up*3.419,443,6.424,'ffd2a6',.47)
pool('Rim of olive',xyz(-6.674,-50.781,3.105),root+up*4.493,54,1.463,'ffb875',.631)
pool('Rose highlights',fixture+east*1.617-north*.699+up*1.993,pot+up*2.219,
     82,2.173,'ffcd88',.716)
pool('Lantern reflector',fixture-north*1.31+up*.138,pot+up*1.473,33,.891,'ffba6f',.689)
pool('Quai',xyz(10.47,-48.861,9.611),xyz(3.476,-30.575,1.623),
     1081,12.619,'ffce8c',1)
pool('Candlelight on petals',votive+up*1.742-north*.373,vase+up*1.932,6,.452,'ffb56b')
lamp('Candle reflection',votive+up*.811-north*.646,6.423,.347,'ff9d43')
