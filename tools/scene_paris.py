"""The Seine and the Champ de Mars from above Passy. Called by landscapes.py."""
from hillside import aim_camera, color, key, moments, palettes, foliage
from math import log2
from random import Random

ornament=Random(1931)

east=xyz(1,0,0)
north=xyz(0,1,0)


def axes(angle):
    return east*cos(angle)+north*sin(angle), north*cos(angle)-east*sin(angle)


# One model metre represents ten city metres. Look down over Passy to
# a point just above the second deck. The extra setback clears both the
# interval control and the chart on a short phone. Move the atmosphere
# with the eye so the last few blocks retain the same depth in the haze.
setback=70.
incline=12.65
angle=incline*pi/180
aim_camera(xyz(0,-158.664-setback*cos(angle),91.394+setback*sin(angle)),incline,500+setback)
bearing=.355
esplanade=xyz(0,196.5,0)
# Both the app and the studio orbit the tower, well beyond the river.
sc['orbit_target'] = tuple(xyz(0,196.5,15))


def place_block(objects, origin, destination, scale):
    """Convert the local drawing units of a whole block, including its lights."""
    offset = destination-origin*scale
    for ob in objects:
        ob.location = offset+ob.location*scale
        if ob.type=='LIGHT':
            ob.data.exposure += 2*log2(scale)
            if ob.data.type=='AREA':
                ob.data.size *= scale
            else:
                ob.data.shadow_soft_size *= scale
        else:
            ob.scale *= scale


def pool(name,p,target,power,size,tint,evening=.5):
    source=lamp(name,p,power,size,tint,target)
    for f,phase in moments:
        gain={'day':.083,'dawn':.386,'evening':evening,'dusk':.918,'night':1}[phase]
        key(source.data,'energy',power*gain,f)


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


# The drawings for the esplanade and bridge use 25 metres per unit.
# Keep the lattice, masonry, planting and quay on one continuous site.
esplanade_start=set(sc.objects)
base=xyz(0,12.2,-1.148)
mx=mz=.04
turn=0.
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
pins=[]
for sx in (-1,1):
    for sy in (-1,1):
        for z in range(7,274,8):
            r=taper(z)[0]+.395
            q=iron(sx*r,sy*r,z)
            pins.append(q)
            lattice.block(q,ac*.0217,bd*.0217,up*.0217,'Tower lights')
lattice.flush('Girders and balconies')
tower=set(sc.objects)-esplanade_start

# Use the same aerial perspective for the roofs and the streets beneath them.
def misted(suffix,haze,finish,tone,rough=.64,metal=0,glow=0):
    m=surface(f'{finish} • {suffix}',tone,rough,metal,glow=glow)
    nt=m.node_tree
    mist=nt.nodes.new('ShaderNodeEmission')
    for f,phase in moments:
        key(mist.inputs[0],'default_value',color(palettes[phase][3],.857),f)
    mix=nt.nodes.new('ShaderNodeMixShader')
    if haze is None:
        # Continuous atmospheric colour as the roofs turn and recede.
        depth=nt.nodes.new('ShaderNodeCameraData')
        fade=nt.nodes.new('ShaderNodeMapRange')
        fade.interpolation_type='SMOOTHSTEP'
        for socket,value in [('From Min',308.+setback),('From Max',532.+setback),('To Min',.035),('To Max',.502)]:
            fade.inputs[socket].default_value=value
        nt.links.new(depth.outputs['View Z Depth'],fade.inputs[0])
        nt.links.new(fade.outputs[0],mix.inputs[0])
    else:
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

# The far side of the Seine rises gently into the haze. Stop the outlying
# streets before the sky plane, including along the oblique right edge.
def view_position(x,d):
    return x*cos(bearing)-(d-196.5)*sin(bearing), 196.5+x*sin(bearing)+(d-196.5)*cos(bearing)


def grade(x,d):
    vx,vd=view_position(x,d)
    hill=3.2*exp(-((vx+19)/18.1)**2-((vd-297)/23.)**2)
    return -.06+hill+.017*max(0.,vd-221)*(1+.719*sin(vx*.089+.7))


def basin(i,j):
    x=254*i/36-103
    limit=196.5+(308-196.5-x*sin(bearing))/cos(bearing)
    d=181+j*(limit-181)/28
    return xyz(x,d,grade(x,d))


pavement=misted('Ville',None,'Courtyard','97877d')
grid_mesh('Paris basin',36,28,basin,pavement)
parcels=Random(8324)
districts={name:Pieces() for name in ('Saint-Germain','Invalides','Gros-Caillou','Passy')}
walls=[misted('Ville',None,'Render '+tone,tone) for tone in ('ded0b5','f3e2cb','ccad8a','efbfa0','e8d1a4')]
roofs=[misted('Ville',None,'Tin '+tone,tone,.52,.184) for tone in
       ('3b485e','747789','627c8a','56687b','948589','949198','766a64','4e585d')]
panes=[misted('Ville',None,'Shaded sash','363f4c'),
       misted('Ville',None,'Reflected light','ffb761',glow=2.44)]
courts=[]
passy_squares={}
inner_gardens=[]


def margin(poly,normal,distance):
    """Clip a convex block to the street setback on one side of a road."""
    result=[]
    for a,b in zip(poly[-1:]+poly[:-1],poly):
        h,k=normal.dot(a)-distance,normal.dot(b)-distance
        if (h<0)!=(k<0):
            result.append(a.lerp(b,h/(h-k)))
        if k>=0:
            result.append(b)
    return result


def house(streets,footprint,height,depth,ground):
    """The front and inner walls follow the contours of the courtyard."""
    choose,rand=parcels.choice,parcels.uniform
    roof,wall=choose(roofs),choose(walls)
    center=sum(footprint,Vector())*.25
    a,b=footprint[:2]
    span=(b-a).length
    u=(b-a).normalized()
    v=up.cross(u)
    eaves=ground+height
    crown=rand(.41,.756)
    # A few corner properties in Passy have steep hipped roofs and an oeil-de-boeuf.
    # Pick them by position so the roof variation does not move any street.
    raised = (streets is districts['Passy'] and span>3.821 and depth<146 and
              sin(.813*center.dot(east)+.983*center.dot(north))>.847)
    if raised:
        crown*=1.34
        roof=roofs[0] if a.dot(east)>-8 else roofs[3]
    def course(shrink,z):
        return [p.lerp(center,shrink)+up*z for p in footprint]
    streets.join([course(0,ground-.572),course(0,eaves)],wall)
    streets.join([course(-.014,eaves),course(.113,eaves+crown*.61),course(.471,eaves+crown)],roof)
    if raised:
        # A pair of round-topped dormers breaks the ridge between the flues.
        for y in (.284,.716):
            foot=a.lerp(b,y)+up*(eaves+.016)
            streets.block(foot+v*.18+up*.171,u*.218,v*.227,up*.195,'Paris stone')
            streets.block(foot-v*.053+up*.172,u*.128,v*.016,up*.142,'Street glazing')
            streets.bar(foot-v*.071+up*.047,foot-v*.071+up*.312,.026,'Mullion')
            hoops=[[foot+u*(.225*cos(k*pi/8))+v*d+up*(.349+.196*sin(k*pi/8))
                     for k in range(9)] for d in (.638,-.091)]
            streets.join(hoops,'Flashing')
    for x in (.19,.76) if span>3.71 else (.51,):
        mid=a.lerp(b,x).lerp(center,.504)
        stack=crown+rand(.119,.387)
        p=mid+up*eaves
        streets.block(p+up*(stack*.5),u*.142,v*.225,up*(stack*.5),wall)
        if depth<282:
            streets.block(p+up*stack,u*.153,v*.247,up*.041,roof)
    # The street face has sash windows, dormers and a cornice.
    count=round(span/.457)
    center=(a+b)*.5+up*eaves
    if depth<242:
        streets.block(center-up*.372,u*span*.5,v*.062,up*.039,walls[1])
    for k in range(count):
        q=center+u*span*((k+.5)/count-.5)
        for level in range(3 if depth>231 else int(height/.37)):
            p=q-up*(.211+.365*level)-v*.016
            streets.patch(rectangle(p,u*.092,up*.116),panes[int(parcels.random()<.219)])
        if depth<224 and k%2:
            p=q+up*.157
            streets.block(p,u*.151,v*.162,up*.158,roof)
            streets.patch(rectangle(p-v*.172,u*.097,up*.107),choose(panes))
    # Courtyard windows break up the short returns between zinc roofs.
    if depth<265:
        a,b=footprint[2:]
        u=(b-a).normalized()
        v=up.cross(u)
        count=round((b-a).length/.578)
        for k in range(count):
            p=a.lerp(b,(k+.5)/count)-v*.021+up*eaves
            for j in range(int(height/.473)):
                streets.patch(rectangle(p-up*(.253+j*.415),u*.104,up*.123),
                              panes[int(parcels.random()<.152)])


def quarter(boundary,roads,near=False):
    blocks=[boundary]
    for axis,mark,width in roads:
        cut=[]
        for poly in blocks:
            for side in (-1,1):
                face=margin(poly,axis*side,mark*side+width*.5)
                if len(face)>=3:
                    cut.append(face)
        blocks=cut
    for poly in blocks:
        edges=list(zip(poly,poly[1:]+poly[:1]))
        center=sum(poly,Vector())/len(poly)
        x,d=center.dot(east),center.dot(north)
        vx,vd=view_position(x,d)
        # Keep complete blocks beyond both edges of the wide camera. The
        # centre of a lot can be out of frame while its end wall is visible.
        # Beyond the orbit pivot the opposite bank shifts the other way.
        half_width = .205*(vd+162+setback) + .088*abs(vd-196.5)
        if abs(vx) > half_width+16 or vd<0: continue
        area=.5*sum((a-center).cross(b-center).z for a,b in edges)
        if area<6.5: continue
        ground=.198 if near else grade(x,d)
        if not near and 40<x<59 and 264<d<277: continue
        if not near and 8<x<25 and 289<d<302: continue
        if area<21 or (vd<234 and parcels.random()<.086):
            if near and vd>11 and abs(vx)<65:
                passy_squares[len(courts)]=poly
            courts.append((center+up*ground,area))
            continue
        name='Passy' if near else 'Saint-Germain' if vd>282 else 'Invalides' if vd>236 else 'Gros-Caillou'
        # In the nearest rectangular blocks the first street-facing row
        # is deep enough to model the balconies and their iron fittings.
        if near and len(poly)==4 and abs(vx)<23 and 26<vd<112:
            poly=frontage(poly)
        height=parcels.uniform(1.89,2.87)
        ratio=parcels.uniform(.37,.596)
        mid=sum(poly,Vector())/len(poly)
        if vd<243 and area>74 and parcels.random()<.618:
            inner_gardens.append((mid+up*ground,area))
        for a,b in zip(poly,poly[1:]+poly[:1]):
            span=(b-a).length
            if span<.02: continue
            n=max(1,round(span/parcels.uniform(3.886,6.34)))
            for i in range(n):
                p=a.lerp(b,i/n)
                q=a.lerp(b,(i+1)/n)
                lot=[p,q,mid.lerp(q,ratio),mid.lerp(p,ratio)]
                h=height+parcels.uniform(-.313,.445)
                house(districts[name],lot,h,vd,ground)


def boulevard(x,d,angle,width):
    across=axes(angle)[0]
    return across,across.dot(xyz(x,d,0)),width


# On the Left Bank, diagonal boulevards fan out from the tower gardens.
for sign in (-1,1):
    riverfront=rectangle(xyz(sign*82,220,0),east*62,north*35)
    roads=[(north,d,1.552) for d in (194.1,206.8,221.61,234.78,245.2)]
    roads.extend(boulevard(sign*x,225,sign*.097,2.11) for x in (34.5,47,65.1,82.5,99.6,116.8))
    roads.extend([boulevard(sign*19,185,-sign*.737,3.177),boulevard(sign*35,255,sign*.576,2.491)])
    quarter(riverfront,roads)
    quarter(rectangle(xyz(sign*15.19,236,0),east*3.737,north*18),
            [(north,d,1.39) for d in (229,242)])
# The far blocks run towards Les Invalides, with room for the gilded dome.
far_blocks=rectangle(xyz(25,319,0),east*126,north*62)
far_blocks=margin(far_blocks,-axes(-bearing)[1],-307+196.5*(1-cos(bearing)))
roads=[(north,d,1.471) for d in (263.36,277.21,288.6,302,318,329,345)]
roads.extend((east,x,1.793) for x in (-81,-66,-49,-34,-20,-7,8,25,40,59,71,85,101,119))
roads.extend([boulevard(-32,267,-1.096,3.17),boulevard(33,287,.771,4.75)])
quarter(far_blocks,roads)


# A second layer of low rooflines closes the gaps at the ends of the
# avenues. Its broken silhouette leaves the sunset visible in the valley.
belt=Pieces()
plaster=misted('Horizon',.557,'Limestone','d3b8a7')
tin=misted('Horizon',.557,'Zinc','616281')
across,away=axes(-bearing)
for d in (310.4,315.7):
    x=-135.
    while x<135:
        width=parcels.uniform(1.173,3.376)
        p=esplanade+across*(x+width*.5)+away*(d-196.5+parcels.uniform(-.6,.6))
        height=(parcels.uniform(1.236,3.012)+2.715*exp(-((x+19)/19.82)**2)
                +1.162*sin(x*.076-.842)+.681*cos(x*.137)+1.116*cos(.184*x))
        ridge=p+up*height
        belt.block(ridge-up*2.142,across*width*.5,away*2.121,up*2.142,plaster)
        belt.join([rectangle(ridge,across*width*.505,away*2.134),
                   rectangle(ridge+up*.493,across*width*.43,away*1.582)],tin)
        if parcels.random()<.066:
            belt.block(ridge+up*.892,across*.373,away*.406,up*.952,plaster)
            belt.join([rectangle(ridge+up*1.818,across*.429,away*.43),
                       rectangle(ridge+up*3.74,across*.034,away*.037)],tin)
        x+=width
belt.flush('Far mansards')

# A compressed butte de Montmartre closes the avenue on the left.
# The white domes, open arches and belfry are solid geometry, on a
# separate plane of focus from Les Invalides on the right.
chalk=misted('Montmartre',.226,'Travertine','fff9ed')
shade=misted('Montmartre',.228,'Arcades','595968')
lead=misted('Montmartre',.25,'Copper','718585',.47,.31)
mount=xyz(16.4,295.4,grade(16.4,295.4))
u,v=axes(-.164)
basilica=Pieces()
basilica.block(mount-up*.83,u*6.85,v*5.28,up*.925,walls[0])
basilica.block(mount+up*.147,u*6.65,v*5.07,up*.145,chalk)
basilica.block(mount+up*1.688,u*3.41,v*4.21,up*1.427,chalk)
for j in range(9):
    p=mount+u*((j-4)*.758)-v*4.28
    basilica.block(p+up*.973,u*.215,v*.102,up*.679,shade)
    basilica.block(p+up*2.507,u*.14,v*.102,up*.351,shade)
for z in (1.821,2.988):
    basilica.block(mount+up*z,u*3.587,v*4.421,up*.087,chalk)
for x,y,k in ((0,0,1),(-2.36,-2.87,.498),(2.36,-2.87,.498),
              (-2.36,2.9,.49),(2.36,2.9,.49)):
    p=mount+u*x+v*y+up*2.944
    profile=[(0,1.883),(.23,1.938),(.411,1.787),(1.516,1.757),
             (1.711,1.855),(2.12,1.776),(2.883,1.504),(3.538,1.141),
             (4.162,.499),(4.211,.441),(4.357,.32),(4.87,.247),(5.284,.036)]
    lathe(p,[(z*k,r*k) for z,r in profile],chalk,n=24)
    for j in range(14):
        a,b=axes(j*pi/7)
        basilica.block(p+(a*1.747+up*.917)*k,a*.047*k,b*.142*k,up*.425*k,shade)
    basilica.bar(p+up*(k*5.185),p+up*(k*5.772),.065*k,lead)
    basilica.bar(p+(up*5.58-east*.185)*k,p+(up*5.58+east*.185)*k,.064*k,lead)
bell=mount+u*3.79+v*3.48
basilica.block(bell+up*3.282,u*.854,v*.854,up*3.236,chalk)
for i in range(3):
    basilica.block(bell+u*((i-1)*.42)-v*.86+up*5.781,u*.104,v*.052,up*.403,shade)
basilica.block(bell+up*6.532,u*1.042,v*1.042,up*.116,chalk)
lathe(bell,[(6.62,.908),(7.074,.748),(7.82,.181),(8.18,.031)],lead,n=12)
basilica.flush('Sacré-Cœur')
pool('Basilica',mount-v*7.69+up*2.74,mount+up*4.23,194,4.188,'ffd999')

# The lantern of Les Invalides, east of the tower.
dome_start=set(sc.objects)
gold=misted('Dôme',.143,'Gilding','e1a85c',.29,.64)
stonework=misted('Dôme',.143,'Limestone','f5d8aa')
pierce=misted('Dôme',.143,'Louvres','544754')
gilding=Pieces()
dome=xyz(0,0,0)
box(dome+up*.727,(2.07,1.716,1.703),stonework,.042,-yaw-.3)
for sign in (-1,1):
    box(dome+up*.45+east*sign*1.593,(1.448,1.34,1.49),stonework,.017,-yaw)
    box(dome+up*1.193+east*sign*1.593,(1.536,1.42,.141),pierce,.017,-yaw)
    for level in range(2):
        for j in range(6):
            q=dome+east*sign*(1.048+.207*j)-north*.679+up*(.419+.412*level)
            gilding.block(q,east*.057,north*.016,up*.132,pierce)
    for h in (.16,.594,1.068):
        q=dome+east*sign*1.593-north*.684+up*h
        gilding.block(q,east*.765,north*.047,up*.033,stonework)
for i in range(7):
    q=dome+east*((i-3)*.27)-north*.88
    gilding.block(q+up*.844,east*.094,north*.063,up*.452,pierce)
    gilding.block(q+up*.844+east*.133,east*.044,north*.124,up*.521,stonework)
for h in (.272,1.393,1.491):
    gilding.block(dome+up*h-north*.914,east*1.117,north*.159,up*.034,stonework)
gilding.patch([dome+east*x+up*z-north*.966 for x,z in [(-1.15,1.504),(1.15,1.504),(0,1.916)]],stonework)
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

pool('Invalides',dome-east*.624-north*1.312+up*1.45,dome+up*2.98,14,1.05,'ffc062')
pool('Couronne',dome+east*1.078-north*.991+up*3.77,dome+up*3.047,23,.882,'ffc76b')
place_block(set(sc.objects)-dome_start,dome,xyz(49,270.4,grade(49,270.4)),2.58)
park_start=set(sc.objects)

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


def plane_spray(c,loops,az,level,size,tone,leaves):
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
        canopy.patch([root,rib-blade,tip,rib+blade],leaves[tone if sign>0 else max(0,tone-1)])


def treetop(x,d,z,h,w,leaves=greens,trunk='Bark'):
    p=xyz(x,d,z)
    fork=p+up*.54*h
    trunks.bar(p,fork,.05*h,trunk)
    for j in range(16):
        u,v=axes(j*2.4)
        c=fork+u*rand(.667,1.)*w*(1-j/16)+up*h*(.042+.016*j+rand(0,.071))
        # Keep the radiating boughs in the moving crown. Otherwise the
        # live depth pass can put a whole bare fan in front of the leaves.
        canopy.bar(fork,c,.028*h,trunk)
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
        canopy.join(loops,leaves[shade])
        if z>-2 and h>.95:
            for t in range(5):
                plane_spray(c,loops,t*2.399+ornament.uniform(-.4,.4),ornament.uniform(.009,2.58),
                      r*ornament.uniform(.351,.587),shade+ornament.choice([0,1,1,2]),leaves)
        for i in range(4):
            plane_spray(c,loops,rand(0,2*pi),rand(.064,2.784),r*rand(.297,.571),shade+1,leaves)


# A promenade along the quay and looser groups of trees either side of
# the four piers. None of the crowns cross the open central arch.
for sign in (-1,1):
    for i in range(37):
        x=sign*(3.64+i*.836+rand(-.13,.16))
        treetop(x,rand(6.851,7.318),-1.153,rand(.718,1.197),rand(.383,.689))
    for i in range(29):
        x=sign*rand(3.765,7.361)
        treetop(x,rand(8.044,16.641),-1.148,rand(.578,1.361),rand(.438,.828))
    for i in range(7):
        treetop(sign*(1.725+i*.246),6.894,-1.145,rand(.231,.409),rand(.167,.331))
plane_trees=canopy.flush('Plane trees')
plane_trees['breeze']=.32
tree_mesh=plane_trees.data
tree_mesh.polygons.foreach_set('use_smooth',[True]*len(tree_mesh.polygons))
slab(0,11.712,-2.031,15.57,11.389,1.766,'Paris stone')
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
for sign in (-1,1):
    slab(sign*4.483,11.712,-1.148,6.166,10.64,.034,'Esplanade')
    slab(sign*2.65,12,-1.119,5.15,8.821,.048,'Paris stone')
    for k in range(3):
        city_lamp((1.36+1.281*k)*sign,6.964,-1.144,.713,power=.37)
    for k in (1,-1):
        q=iron(53*sign,53*k,0)
        lamp('Golden uplight',q+up*.26-east*.062-north*.417,2.663,.206,'ffab52',q+up*1.476)

pool('Gilded edge',iron(109,69,161),iron(0,0,176),321.3,6.264,'ffb067',2.17)
for x in (-20.144,-11.38,-4.861,4.75,9.923,14.313,20.662):
    pool('Jardins',xyz(x,5.273,-.496),xyz(x,7.116,-.184),17.134,1.09,'ffb965')
for x in (-8.613,-2.492,3.916,7.866,13.241,16.599):
    pool('Parc',xyz(x,12.417,1.621),xyz(x-.932,15.341,.034),28.14,1.593,'ffc279')
trunks.flush('Champ de Mars')
place_block(tower|(set(sc.objects)-park_start),base,esplanade,2.5)

# Five low arches lead from the avenue to the gardens under the tower.
quays_start=set(sc.objects)
group('10  •  Pont d’Iéna')
seine=surface('Seine','84a9c2',.168,.532,('395677',(.852,8.791,2),.033))
bs=seine.node_tree.nodes.get('Principled BSDF')
bs.inputs['Emission Color'].default_value=color('90acc8')
for frame,phase in moments:
    gain={'day':.298,'dawn':.117,'evening':.284,'dusk':.109,'night':.041}[phase]
    key(bs.inputs['Emission Strength'],'default_value',gain,frame)
slab(0,1.17,-2.237,78,9.62,.19,'Seine')
# Continue the bank behind the individual facing stones. At grazing
# angles even the tiny mortar joints can otherwise reveal sky below.
slab(0,8.22,-1.888,78,4.455,1.186,'Paris stone',0).name='Paris quay fill'
city_quay(-39,5.971,39,5.971,-1.151,h=1.217,depth=.323,mat='sandstone')
slab(0,5.936,-1.129,78,.354,.089,'Parapet')
slab(0,6.225,-1.039,78,.798,.107,'Paris stone')
for i in range(-1,12):
    city_lamp(i*3.62-17.92,5.95,-1.09,.438)

# Below the tree walk, steps descend to the landing stages. Leave the
# bridge mouth clear so the middle arch reads across the entire channel.
landing=Pieces()
for first,last in [(-39,-2.19),(.936,39)]:
    length=last-first
    p=xyz((first+last)*.5,5.434,-1.894)
    landing.block(p-up*.181,east*(length*.5),north*.451,up*.237,'Concrete')
    landing.block(p+up*.077,east*(length*.5),north*.476,up*.055,'Parapet')
    for i in range(round(length/1.193)):
        q=xyz(first+i*1.193,5.013,-1.899)
        landing.block(q,east*.044,north*.073,up*.276,'Bark')
        landing.block(q+up*.276,east*.053,north*.081,up*.024,'Soot')
    for i in range(round(length/3.274)):
        q=xyz(first+i*3.274+.32,5.778,-1.478)
        landing.block(q,east*.109,north*.09,up*.379,'Paris stone')
        landing.block(q+up*.341,east*.147,north*.135,up*.04,'Parapet')
        city_lamp(q.dot(east)+.241,5.181,-1.762,.216,'classic',.117)
for x in (-28.3,-13.2,-4.45,8.71,18.94,32):
    for i in range(13):
        q=xyz(x+i*.119,5.63,-1.764+.051*i)
        landing.block(q-up*(.0255*i),east*.061,north*.211,up*(.051+.0255*i),'Paris stone')
landing.flush('Lower quays')

bridge=Pieces()
u,v=axes(-1.305)
start=xyz(-.793,6.13,-2.148)
span=2.015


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
for edge in (-.447,.447):
    bridge.block(voussoir(span*2.5,edge,1.148),u*span*2.51,v*.036,up*.078,'Paris stone')
    for i in range(96):
        t=span*5*i/95
        bridge.bar(voussoir(t,edge,1.217),voussoir(t,edge,1.371),.021,'Soot')
    bridge.bar(voussoir(0,edge,1.371),voussoir(span*5,edge,1.371),.037,'Soot')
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
# A low towpath faces the tall stone embankment across the river.
slab(0,-4.765,-2.573,78,2.56,1.128,'Paris stone')
city_quay(-39,-3.47,39,-3.47,-2.008,h=.496,depth=.197,mat='sandstone')
for i in range(30):
    x=i*1.78-25
    if abs(x-2.32)>1:
        city_lamp(x,-3.66,-2.008,.227,'classic',.062)

group('12  •  Understorey')
for sign in (-1,1):
    for i in range(65):
        x=sign*(1.64+i*.504)
        if sign<0 and x>-1.92: continue
        treetop(x,rand(6.337,6.747),-1.147,rand(.276,.58),rand(.156,.389))

# A shallow-draft sightseeing boat passes between the two promenades.
craft=Pieces()
bow=xyz(-7.953,1.715,-2.135)
run,beam=axes(.065)
shape=[(-.89,-.109),(.761,-.135),(1,0),(.761,.135),(-.89,.109)]
def hull(level,w):
    return [bow+run*x+beam*y*w+up*level for x,y in shape]
craft.join([hull(-.05,.75),hull(.094,1)],'Blue steel')
craft.join([hull(.094,1),hull(.131,1)],'Pearl')
craft.block(bow+up*.176-run*.09,run*.624,beam*.097,up*.061,'Blue glass')
craft.block(bow+up*.24-run*.09,run*.65,beam*.113,up*.013,'Pearl')
for i in range(10):
    craft.block(bow+up*.17+run*(i*.137-.714),run*.011,beam*.102,up*.06,'Pearl')
# Moored bateaux along the stone walk. Canopies and gunwales are picked
# out separately so each boat has a readable profile at phone size.
for i,x in enumerate((-24.18,-16.92,-14.13,-5.981,6.849,11.492,23.467)):
    p=xyz(x,4.371+rand(-.39,.27),-2.14)
    r,t=axes(rand(-.11,.071))
    hull_color=['Blue steel','Soot','Patina'][i%3]
    cover=['Pearl','Clinker','Oxide','Patina'][i%4]
    length=rand(1.73,2.523)
    boat=[p+r*(length*a)+t*b for a,b in [(-.48,-.158),(.41,-.158),(.5,0),(.41,.158),(-.48,.158)]]
    craft.join([[q-up*.11 for q in boat],[q+up*.097 for q in boat]],hull_color)
    craft.join([[q+up*.095 for q in boat],[q+up*.122 for q in boat]],'Parapet')
    craft.block(p-r*.174+up*.186,r*(length*.267),t*.126,up*.067,'Blue glass')
    craft.block(p-r*.174+up*.256,r*(length*.287),t*.146,up*.016,cover)
    for j in range(8):
        craft.block(p+r*(length*(j-3.5)*.071-.174)+up*.181,r*.011,t*.129,up*.071,'Pearl')
    craft.bar(p+r*.712+up*.128,p+r*.712+up*.439,.018,'Old brass')
craft.flush('Vedette')
trunks.flush('Quayside trunks')
quay=canopy.flush('Quayside planting')
quay['breeze']=.29
trees=quay.data
trees.polygons.foreach_set('use_smooth',[True]*len(trees.polygons))
for i in range(1,6):
    pool('Arch lights',voussoir(i*span,-1.181,.304),voussoir(i*span,-.421,.942),
         12.148,.601,'ffb769')
place_block(set(sc.objects)-quays_start,base,esplanade,2.5)

# The far end of the park follows the ground up towards the École
# Militaire. Keep the lawns, lime-tree walks and margins on this grade.
group('10  •  Champ de Mars')
for x,width,tone in [(0,21,'Paris stone'),(0,8,'Esplanade'),(-7.96,3.81,'Esplanade'),
                     (7.96,3.81,'Esplanade')]:
    def grass(i,j):
        a=x+(i/3-.5)*width
        d=208.12+48.69*j/10
        return xyz(a,d,grade(a,d)+(.13 if tone=='Esplanade' else .086))
    grid_mesh('Allée',3,10,grass,tone)
for hand in (-1,1):
    for i in range(20):
        x=hand*(8.126+rand(-.49,.48))
        d=209.36+i*2.417
        treetop(x,d,grade(x,d),rand(1.786,2.928),rand(1.049,1.514))
    for i in range(9):
        d=210.61+i*5.207
        x=hand*3.293
        topiary(xyz(x,d,grade(x,d)+.076),.508,2.08,.419,i%2)
trunks.flush('Lime walk')
canopy.flush('Lime trees')['breeze']=.28
site.flush('Parterres')


for hand in (-1,1):
    for i in range(6):
        x,d=hand*5.365,212.3+i*6.893
        z=grade(x,d)
        city_lamp(x,d,z+.062,.661,'classic',.867)
        pool('Allée',xyz(x,d,z+1.735),xyz(x+hand*2.53,d,z+1.216),4.476,1.226,'ffc66a')

# The pale wings and pavilion at the head of the formal gardens.
academy=Pieces()
stone='Parapet'
p=xyz(0,253.96,grade(0,253.96))
academy.block(p+up*.92,east*9.149,north*1.218,up*1.22,stone)
academy.join([rectangle(p+up*2.137,east*9.248,north*1.249),
              rectangle(p+up*2.903,east*8.737,north*.371)],roofs[0])
for i in range(-18,19):
    for j in range(2):
        q=p+east*(i*.491)-north*1.24+up*(.664+.822*j)
        academy.block(q,east*.123,north*.032,up*.242,panes[0])
for i in (-1,0,1):
    q=p+east*(i*7.72)
    academy.block(q+up*1.315,east*1.447,north*1.63,up*1.591,'Paris stone')
    for k in range(-3,4):
        t=q+east*(k*.387)-north*1.662
        academy.block(t+up*1.178,east*.114,north*.036,up*.856,panes[0])
        academy.block(t+up*1.118+east*.147,east*.081,north*.115,up*1.119,stone)
    academy.block(q+up*2.459,east*1.56,north*1.784,up*.113,stone)
    academy.join([rectangle(q+up*2.901,east*1.498,north*1.696),
                  rectangle(q+up*3.812,east*1.285,north*1.119),
                  rectangle(q+up*(4.756 if not i else 4.291),east*.722,north*.485)],roofs[0])
academy.flush('École Militaire')
pool('Pavilion',p-north*3.734+up*1.414,p+up*1.827,7.42,1.273,'ffc278')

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


def apartment(x,d,ground,rot,width,length,pitch_h,bays,finish,roof,floors=6):
    u,v=axes(rot)
    s=pitch_h
    z=ground+floors*s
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

    # Keep the masonry shell and broken roof profile separate from the
    # finer casements, sills and railings.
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


# Passy, on the near bank. The main avenue runs diagonally from the
# rooftops to a small roundabout at the end of the bridge.
group('10  •  Avenue')
surface('Macadam','817d79',texture=('4d4f58',(.43,.746,1.48),.017))
slab(0,69.4,-1.256,244,163.04,2.912,'Macadam')
slab(0,149.04,-.963,208,3.631,2.399,'Paris stone')
slab(0,150.68,.26,208,.278,.324,'Parapet')

angle=-.692
u,v=axes(angle)
crossing=xyz(6.15,144.61,.208)
verges=Pieces()
for hand in (-1,1):
    verge=crossing+u*(3.719*hand)-v*87.3
    verges.block(verge,u*.936,v*86.2,up*.043,'Paris stone')
    verges.block(verge+up*.049,u*.627,v*86.2,up*.019,'Esplanade')
    for i in range(54):
        if i%6==2: continue
        p=crossing+u*(3.719*hand)-v*(3.147*i+2.975)
        treetop(p.dot(east),p.dot(north),.246,rand(1.991,2.847),rand(.862,1.371))
        if i%5==1:
            p-=u*hand*.794
            city_lamp(p.dot(east),p.dot(north),.25,.618,'double',.513)
for i in range(49):
    x=-85+3.45*i
    if abs(x-6.634)<4.681: continue
    treetop(x,148.189+rand(-.239,.238),.226,rand(1.512,2.216),rand(.906,1.327))
    if i%4==0:
        city_lamp(x-.882,149.983,.218,.577,'classic',.347)
verges.flush('Avenue verges')
lathe(crossing,[(-.127,1.755),(.107,1.746),(.149,1.635)],'Paris stone')
lathe(crossing,[(.139,1.498),(.199,1.498)],'Esplanade')
lathe(crossing,[(.194,.637),(.572,.433),(.711,.527),(.744,.519),(.882,.309),
                (1.471,.227),(1.543,.266),(1.626,.139),(1.824,.039)],'Parapet')
for i in range(12):
    a,b=axes(i*pi/6)
    topiary(crossing+a*1.022+up*.198,.258,.269,.417,1)
site.flush('Place')
pool('Place',crossing-u*.491-v*.879+up*.481,crossing+up*.896,2.728,.539,'ffc57f')

# Striped parasols and pairs of chairs on two café terraces above the towpath.
cafe=Pieces()
for center in (-18.7,-7.17):
    for i in range(6):
        p=xyz(center+i*.675,149.756,.238)
        cafe.bar(p,p+up*.318,.018,'Old brass')
        cafe.block(p+up*.088,east*.051,north*.051,up*.011,'Pearl')
        for hand in (-1,1):
            cafe.block(p+east*hand*.119+up*.042,east*.034,north*.039,up*.043,'Old brass')
        for j in range(12):
            r=axes(j*pi/6)[0]
            t=axes((j+1)*pi/6)[0]
            cafe.patch([p+up*.333,p+up*.262+r*.239,p+up*.262+t*.239],
                       'Pearl' if j%2 else 'Oxide')
    pool('Café terrace',xyz(center+1.72,149.877,1.684),
         xyz(center+1.72,149.582,.238),5.436,2.386,'ffc57a')
cafe.flush('Quayside cafés')

# Tiny taxis and green-and-cream buses give the boulevard its scale.
traffic=Pieces()
for sign in (-1,1):
    for j in range(72):
        p=crossing-v*(6.514+j*1.89)+u*sign*.157
        traffic.block(p,u*.039,v*.414,up*.012,'Parapet')
    for j in range(26):
        bus=j%11==1
        p=crossing-v*(4.477+5.066*j+rand(.067,3.181))+u*(sign*choose([1.013,1.941]))
        shade='Patina' if bus else choose(['Pearl','Blue steel','Oxide','Paris stone','Soot','Slate'])
        w,l,h=(.142,.642,.294) if bus else (.099,.231,.137)
        traffic.block(p+up*(h*.374),u*w,v*l,up*(h*.273),shade)
        traffic.block(p+up*(h*.773),u*(w*.903),v*l*(.951 if bus else .669),up*(h*.181),'Blue glass')
        traffic.block(p+up*(h*.986),u*(w*.941),v*l*(.968 if bus else .691),up*(h*.044),'Pearl' if bus else shade)
        for side in (-1,1):
            traffic.block(p+u*side*w*.718+v*sign*l+up*h*.441,u*(w*.208),v*.014,up*.021,'Amber')
        if bus:
            for k in range(7):
                traffic.block(p+v*l*(k-3)*.258+up*(h*.773),u*(w*.919),v*.013,up*(h*.181),'Pearl')
traffic.flush('Taxis and buses')
for hand in (-1,1):
    for i in range(13):
        p=crossing-v*(4.294+i*10.772)+u*(2.861*hand)
        pool('Boulevard',p+up*2.894,p-u*hand*.918,8.774,2.329,'ffc177')


def frontage(poly):
    # For a rectangular block, replace the front strip with full-depth
    # apartments. Leave the oblique corners to the courtyard generator.
    a,b,c,d=poly
    e=(b-a).normalized()
    n=up.cross(e)
    if abs((c-b).dot(e))>.01 or abs((d-a).dot(e))>.01 or abs((d-c).dot(n))>.01:
        return poly
    if abs(e.dot(u))<.9:
        a,b,c,d=b,c,d,a
    if (b-a).dot(u)<0:
        a,b,c,d=c,d,a,b
    width=(b-a).length
    if width<5 or (d-a).length<8: return poly
    count=round(width/4.274)
    length=parcels.uniform(2.247,3.147)
    for i in range(count):
        p=a.lerp(b,(i+.5)/count)+v*length*.5
        apartment(p.dot(east),p.dot(north),.2,angle,width/count,length,rand(.339,.407),
                  round(width/count/.526),choose(['Lutetian stone','Chalk','Paris stone']),
                  choose(['Zinc tile','Blue zinc']),floors=choose([5,6,6,7]))
    return [a+v*length,b+v*length,c,d]


# Reuse the clipped street boundaries for planted squares. Each entry
# has its own low curb, light gravel paths and a small clipped parterre.
surface('Sable du square','d4ba8e',texture=('a8957f',(.874,1.71,1.),.014))
surface('Rosiers de Passy','a95a41',texture=('724027',(2.9,3.7,1.),.012))
surface('Treillage','5c7542',texture=('294334',(4.7,6.7,2.),.022))
squares=Pieces()

def square(p,outline):
    base=[q+up*p.z for q in outline]
    edges=list(zip(base,base[1:]+base[:1]))
    # Distance to the nearest building line. The wedge-shaped plots at
    # boulevard junctions are sometimes only large enough for one tree.
    room=min((a-p).cross(b-p).z/(b-a).length for a,b in edges)
    def inset(t,h):
        return [q.lerp(p,t)+up*h for q in base]
    squares.join([inset(.012,-.074),inset(.012,.092)],'Paris stone')
    squares.join([inset(.061,.089),inset(.061,.129)],'Sable du square')
    if room<1.66:
        squares.join([inset(.213,.126),inset(.227,.218)],'Esplanade')
        return [p]
    trees=[]
    for j,(a,b) in enumerate(edges):
        width=(b-a).length
        if width<.39:
            continue
        unit=(b-a).normalized()
        side=up.cross(unit)
        edge_a=a.lerp(b,.066)
        edge_b=a.lerp(b,.934)
        # The gaps between the trapezoids leave radial paths. Clip the
        # hedge short of each corner to keep each path entrance readable.
        plots=[edge_a.lerp(p,.154),edge_b.lerp(p,.154),
               edge_b.lerp(p,.657),edge_a.lerp(p,.657)]
        squares.join([[q+up*h for q in plots] for h in (.118,.181)],'Esplanade')
        if width>2.41:
            start=plots[0].lerp(plots[1],.206)+side*.176
            end=plots[0].lerp(plots[1],.794)+side*.176
            mid=(start+end)*.5+up*.274
            squares.block(mid,(end-start)*.5,side*.156,up*.117,'Treillage')
            for k in range(max(1,int(width*.36))):
                q=start.lerp(end,(k+.5)/max(1,int(width*.36)))+side*.18+up*.365
                squares.block(q,unit*.314,side*.156,up*.093,
                              'Rosiers de Passy' if (k+j)%3 else 'Reed')
        trees.append(plots[0].lerp(plots[2],.332))
        if width>8.71:
            trees.append(plots[1].lerp(plots[3],.284))
    # A zinc bandstand in the wide garden. On narrow plots the same
    # paths meet at a limestone basin with a tiny bronze centrepiece.
    radius=min(1.33,room*.298)
    def tower(profile,finish,n=12):
        rings=[[p+axes(k*2*pi/n)[0]*(radius*w)+up*z for k in range(n)]
               for z,w in profile]
        squares.join(rings,finish)
    tower([(.127,1.04),(.256,1.04),(.275,.91)],'Paris stone')
    if room>4.04 and view_position(p.dot(east),p.dot(north))[0]>0:
        tower([(.274,.901),(.421,.901),(.443,.958)],'Parapet',8)
        for j in range(8):
            q=p+axes(j*pi/4)[0]*radius*.846
            squares.bar(q+up*.403,q+up*1.267,.063,'Soot')
            squares.bar(q+up*1.163,p+up*1.516,.065,'Old brass')
        tower([(1.212,1.108),(1.29,1.064),(1.538,.447),(1.849,.167)],'Blue zinc',8)
        tower([(1.524,.491),(1.594,.384),(1.632,.409)],'Patina',8)
        tower([(1.831,.154),(2.091,.021)],'Old brass',8)
        pool('Kiosque',p+up*1.184,p+up*.536,2.583,.615,'ffd397')
    else:
        tower([(.269,.86),(.31,.86)],'Blue glass')
        tower([(.296,.197),(.65,.135),(.722,.271),(.773,.182)],'Paris stone')
        tower([(.757,.152),(1.061,.045)],'Old brass')
    return trees

# A second system of diagonal streets cuts across the main avenue,
# leaving chamfered corners, small planted squares and interior courts.
for hand in (-1,1):
    district=margin(rectangle(xyz(-16,68,0),east*99,north*72),u*hand,hand*u.dot(crossing)+5.273)
    roads=[(v,v.dot(crossing)-d,parcels.uniform(1.39,2.737)) for d in
           (-51,-37,-23,-11,5.87,18.61,34.86,48.81,66.474,79.613,94.81,109.55,125,137,151,166)]
    roads.extend((u,u.dot(crossing)+hand*x,1.771) for x in (17.81,30.274,46.88,62.13,74.3,89.61,103.4))
    roads.extend([boulevard(5,145,angle+hand*.421,3.115),boulevard(-18,109,.867,2.78),
                  boulevard(-33,64,.42,2.831)])
    quarter(district,roads,True)
for district,streets in districts.items():
    streets.flush('Distant rooftops • '+district)
for index,(p,area) in enumerate(courts):
    if index in passy_squares:
        spots=square(p,passy_squares[index])
        for q in spots[:7]:
            h=rand(1.317,2.619) if area>=32 else rand(.937,1.943)
            treetop(q.dot(east),q.dot(north),p.z+.121,h,h*rand(.316,.482))
        continue
    if p.dot(north)>263: continue
    if p.dot(north)>193:
        inner_gardens.append((p,area))
        continue
    for i in range(min(6,round(area/19)+1)):
        q=p+axes(i*2.4)[0]*sqrt(area)*rand(.011,.205)
        treetop(q.dot(east),q.dot(north),p.z,rand(1.696,3.36),rand(.882,1.462))
squares.flush('Passy • squares et kiosques')
# Clumps of trees in interior gardens interrupt the long terraces of zinc.
clumps=Pieces()
faded=[misted('Ville',None,'Canopy '+tone,tone,.86) for tone in ('53622f','748644','9b9e4f')]
bark=misted('Ville',None,'Bark','665243',.82)
# Plane trees soften the square terraces of the butte. Two lines of
# crowns mark the boulevards beyond the lawns without hiding the tower.
groves=Random(1901)
for a,b,h,count in [((9.57,290.16),(13.47,289.07),3.57,6),
                    ((18.92,289.37),(23.49,290.29),3.92,6),
                    ((10.13,291.28),(10.81,300.64),3.05,9),
                    ((23.74,290.16),(23.46,299.69),3.37,9),
                    ((-31.62,263.36),(-9.43,263.36),2.74,13),
                    ((-53.47,221.61),(-21.35,221.61),2.9,17),
                    ((27.4,234.78),(61.42,234.78),3.03,17),
                    ((45.67,263.63),(55.88,263.63),2.79,8)]:
    for i in range(count):
        t=i/(count-1)
        x=a[0]*(1-t)+b[0]*t+groves.uniform(-.254,.254)
        d=a[1]*(1-t)+b[1]*t+groves.uniform(-.21,.21)
        p=xyz(x,d,grade(x,d))
        tip=p+up*(h+groves.uniform(-.36,.47))
        trunks.bar(p,tip,.11,bark)
        for j in range(5):
            a1=axes(j*2.399)[0]
            center=tip+a1*(.66-.128*j)-up*(.91-.215*j)
            rad=groves.uniform(.412,.752)
            rings=[[center+up*(z*rad)+axes(k*pi/3+.33*z)[0]*width*rad*groves.uniform(.86,1.13)
                    for k in range(6)] for z,width in [(-.822,.39),(.027,1.),(.813,.561)]]
            clumps.join(rings,groves.choice(faded))
for p,area in inner_gardens:
    tints=faded if p.dot(north)>164 else greens
    for i in range(4):
        center=p+axes(i*2.4)[0]*sqrt(area)*rand(.016,.084)+up*rand(1.778,2.552)
        r=min(1.186,sqrt(area)*.084)
        trunks.bar(center,p,.132,bark)
        for j in range(8):
            u1,v1=axes(j*2.399)
            tip=center+u1*r*(1-j*.114)+up*(j*.116)
            width=r*rand(.441,.837)
            loops=[]
            for z,a in [(-.912,.31),(-.118,.969),(.561,.84),(.928,.231)]:
                loops.append([tip+up*(width*z)+axes(k*pi/3+.231*z)[0]*width*a*rand(.721,1.177)
                              for k in range(6)])
            clumps.join(loops,tints[choose([0,1,1,2])])
# Carry the waterside promenade to the corners visible on an orbit.
# Two short rows mark the mouths of the outer boulevards at the Seine.
hazy_limes = faded+[misted('Ville',None,'Canopy '+hexcode,hexcode,.86)
                     for hexcode in ('a9a852','c2b464')]
for side in (-1,1):
    for i in range(6):
        x=side*(86.384+i*2.17)
        d=183.475+groves.uniform(-.41,.373)
        treetop(x,d,-.043,groves.uniform(1.978,2.82),groves.uniform(1.144,1.516))
    for width in (65.1,82.5):
        for i in range(9):
            d=188.154+3.311*i
            if min(abs(d-194.1),abs(d-206.8))<1.56:
                continue
            x=side*(width+(225-d)*sin(.097)/cos(.097)-.571)
            treetop(x,d,grade(x,d),groves.uniform(1.8,2.39),groves.uniform(.686,.998),
                    hazy_limes,bark)
clumps.flush('Courtyard trees')['breeze']=.18
details.flush('Dormers, casements and cast iron')
trunks.flush('Promenade trunks')
canopy.flush('Avenue of plane trees')['breeze']=.28

# Turn the entire site about the tower, including every light and the
# animated beacons, so both cameras see the identical Seine crossing.
city_rotation=Matrix.Rotation(bearing,3,'Z')
def orient(point):
    return esplanade+city_rotation@(point-esplanade)


for ob in set(sc.objects)-esplanade_start:
    ob.location=orient(ob.location)
    ob.rotation_euler.rotate(city_rotation)
sc['tower_pins']=[v for point in pins for v in orient(esplanade+(point-base)*2.5)]
