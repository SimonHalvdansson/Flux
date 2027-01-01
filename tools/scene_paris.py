"""The Eiffel Tower and the Left Bank from above Passy. Called by landscapes.py.

The Champ de Mars runs at 133 degrees and is turned 20 degrees to the left. The camera thus looks
south-south-east, along bearing 154, with the evening sun on its right and Montmartre behind it. From
left to right: Notre-Dame, the Panthéon on its hill, Saint-Sulpice, Sainte-Clotilde, Val-de-Grâce, the
Observatory, Les Invalides behind its lawns, the Montparnasse Tower and the École Militaire. Right of
the Eiffel Tower: the metro on the bridge of Bir-Hakeim, the towers of the Front de Seine, the Île aux
Cygnes with the small Statue of Liberty, the round Maison de la Radio on the near bank, the Pont Mirabeau
and the balloon of the Parc Citroën. The outer landmarks are pulled in, but keep their order. Behind
the ring road stand the suburbs and the woods of Meudon, high on the right and flat on the left.
"""
from math import atan2, dist, floor, hypot, log2
from random import Random

import bmesh
import numpy as np

from hillside import aim_camera, color, key, moments, palettes, foliage

ornament=Random(1931)

east=xyz(1,0,0)
north=xyz(0,1,0)


def axes(angle):
    return east*cos(angle)+north*sin(angle), north*cos(angle)-east*sin(angle)


# One model metre represents ten city metres. Look down over Passy to
# a point just above the second deck. The extra setback clears both the
# interval control and the chart on a short phone. Move the atmosphere
# with the eye so the last few blocks retain the same depth in the haze.
setback=33.
incline=12.65
angle=incline*pi/180
aim_camera(xyz(0,-158.664-setback*cos(angle),91.394+setback*sin(angle)),incline,500+setback)
bearing=.355
esplanade=xyz(0,196.5,0)
# The kit for everything beyond the river reads the camera when it is loaded. Its haze
# takes some of the warmth of the low sun that stands over it.
import backdrop as kit
from city_kit import city_parts
from civic import frieze, lathe as turned, polygon
kit.air(evening='c3a8a6',dawn='c0a5b3')
# Both the app and the studio orbit the tower, well beyond the river.
sc['orbit_target'] = tuple(xyz(0,196.5,15))


def place_block(objects, origin, destination, scale, turn=0.):
    """Convert the local drawing units of a whole block, including its lights."""
    spin = Matrix.Rotation(turn,3,'Z')
    for ob in objects:
        ob.location = destination+spin@(ob.location-origin)*scale
        if turn:
            ob.rotation_euler.rotate(spin)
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
surface('Boulevard headlamp','fff4ce',glow=5.3)
surface('Boulevard stop light','ff3b1c',glow=3.1)
surface('River salon','ffbc73',glow=.98)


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
        key(mist.inputs[0],'default_value',color(palettes[phase][3],.857) if haze is None else kit._air(phase,.08),f)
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

# The whole site is turned about the tower at the end of the script. These two
# lead from its own axes to the final ones, x right and d away from the camera, and back.
def view_position(x,d):
    return x*cos(bearing)-(d-196.5)*sin(bearing), 196.5+x*sin(bearing)+(d-196.5)*cos(bearing)


def site_position(x,d):
    return x*cos(bearing)+(d-196.5)*sin(bearing), 196.5-x*sin(bearing)+(d-196.5)*cos(bearing)


def relief(x,d):
    """The Left Bank in final metres: almost level to the École, then a climb to the last houses.

    Beyond them the ground follows the line of sight, so that the horizon stays level.
    """
    far=max(0.,d-305)
    d-=far
    t=max(0.,d-250)/55
    rise=.017*max(0.,d-221)*(1+.719*(1-.6*t)*sin(x*.089+.7))
    hill=2.1*exp(-((x+73)/17.)**2-((d-289)/15.)**2)   # Sainte-Geneviève
    return -.06+rise+1.5*t**1.6+hill-.19*far


def grade(x,d):
    return relief(*view_position(x,d))


def basin(i,j):
    x=254*i/36-103
    limit=196.5+(308-196.5-x*sin(bearing))/cos(bearing)
    d=181+j*(limit-181)/28
    return xyz(x,d,grade(x,d))


pavement=misted('Ville',None,'Courtyard','97877d')
bank=grid_mesh('Paris basin',36,28,basin,pavement)

parcels=Random(8324)
passy=Pieces()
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
    raised = span>3.821 and depth<146 and sin(.813*center.dot(east)+.983*center.dot(north))>.847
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
        streets.block(p+up*stack,u*.153,v*.247,up*.041,roof)
    # The street face has sash windows, dormers and a cornice.
    count=round(span/.457)
    center=(a+b)*.5+up*eaves
    streets.block(center-up*.372,u*span*.5,v*.062,up*.039,walls[1])
    for k in range(count):
        q=center+u*span*((k+.5)/count-.5)
        for level in range(int(height/.37)):
            p=q-up*(.211+.365*level)-v*.016
            streets.patch(rectangle(p,u*.092,up*.116),panes[int(parcels.random()<.219)])
        if k%2:
            p=q+up*.157
            streets.block(p,u*.151,v*.162,up*.158,roof)
            streets.patch(rectangle(p-v*.172,u*.097,up*.107),choose(panes))
    # Courtyard windows break up the short returns between zinc roofs.
    a,b=footprint[2:]
    u=(b-a).normalized()
    v=up.cross(u)
    count=round((b-a).length/.578)
    for k in range(count):
        p=a.lerp(b,(k+.5)/count)-v*.021+up*eaves
        for j in range(int(height/.473)):
            streets.patch(rectangle(p-up*(.253+j*.415),u*.104,up*.123),
                        panes[int(parcels.random()<.152)])


def divide(boundary,roads):
    """Cut a convex district into blocks along its streets."""
    blocks=[boundary]
    for axis,mark,width in roads:
        blocks=[face for poly in blocks for side in (-1,1)
                if len(face:=margin(poly,axis*side,mark*side+width*.5))>=3]
    return blocks


def quarter(boundary,roads):
    for poly in divide(boundary,roads):
        edges=list(zip(poly,poly[1:]+poly[:1]))
        center=sum(poly,Vector())/len(poly)
        vx,vd=view_position(center.dot(east),center.dot(north))
        # Keep complete blocks beyond both edges of the wide camera. The
        # centre of a lot can be out of frame while its end wall is visible.
        half_width = .205*(vd+162+setback) + .088*abs(vd-196.5)
        if abs(vx) > half_width+16 or vd<0: continue
        area=.5*sum((a-center).cross(b-center).z for a,b in edges)
        if area<6.5: continue
        ground=.198
        if area<21 or parcels.random()<.086:
            if vd>11 and abs(vx)<65:
                passy_squares[len(courts)]=poly
            courts.append((center+up*ground,area))
            continue
        # In the nearest rectangular blocks the first street-facing row
        # is deep enough to model the balconies and their iron fittings.
        if len(poly)==4 and abs(vx)<23 and 26<vd<112:
            poly=frontage(poly)
        # The round Maison de la Radio takes the place of three blocks.
        streets=Pieces() if hypot(center.dot(east)-46,center.dot(north)-137.6)<10.8 else passy
        height=parcels.uniform(1.89,2.87)
        ratio=parcels.uniform(.37,.596)
        mid=sum(poly,Vector())/len(poly)
        if area>74 and parcels.random()<.618:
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
                house(streets,lot,h,vd,ground)


def boulevard(x,d,angle,width):
    across=axes(angle)[0]
    return across,across.dot(xyz(x,d,0)),width


# The church of Les Invalides, east of the tower. Its long wings stand with the
# Left Bank at the end of the script.
dome_start=set(sc.objects)
gold=misted('Dôme',.143,'Gilding','e1a85c',.29,.64)
stonework=misted('Dôme',.143,'Limestone','f5d8aa')
pierce=misted('Dôme',.143,'Louvres','544754')
slates=misted('Dôme',.143,'Slates','4a5769')
gilding=Pieces()
dome=xyz(0,0,0)
box(dome+up*.727,(2.07,1.716,1.703),stonework,.042,-yaw-.3)
for sign in (-1,1):
    box(dome+up*.45+east*sign*1.593,(1.448,1.34,1.49),stonework,.017,-yaw)
    box(dome+up*1.193+east*sign*1.593,(1.536,1.42,.141),slates,.017,-yaw)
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
crown=-32.9,283.4   # final metres
x,d=site_position(*crown)
place_block(set(sc.objects)-dome_start,dome,xyz(x,d,relief(*crown)),2.35,-.3-bearing)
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
surface('Esplanade','8da148',texture=('364e28',(2.9,2.51,1.7),.021))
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
        city_lamp((1.36+1.281*k)*sign,6.964,-1.144,.713,power=0)
    for k in (1,-1):
        q=iron(53*sign,53*k,0)
        lamp('Golden uplight',q+up*.26-east*.062-north*.417,2.663,.206,'ffab52',q+up*1.476)

pool('Gilded edge',iron(109,69,161),iron(0,0,176),321.3,6.264,'ffb067',2.17)
for x in (-20.144,-11.38,-4.861,4.75,9.923,14.313,20.662):
    pool('Jardins',xyz(x,5.273,-.496),xyz(x,7.116,-.184),17.134,1.09,'ffb965')
for x in (-8.613,-2.492,3.916,7.866):
    pool('Parc',xyz(x,12.417,1.621),xyz(x-.932,15.341,.034),28.14,1.593,'ffc279')
trunks.flush('Champ de Mars')
place_block(tower|(set(sc.objects)-park_start),base,esplanade,2.5)

# Five low arches lead from the avenue to the gardens under the tower.
quays_start=set(sc.objects)
group('10  •  Pont d’Iéna')
seine=surface('Seine','5f9698',.136,.528,('254c58',(.852,8.791,2),.051))
bs=seine.node_tree.nodes.get('Principled BSDF')
bs.inputs['Emission Color'].default_value=color('90acc8')
for frame,phase in moments:
    gain={'day':.154,'dawn':.069,'evening':.119,'dusk':.068,'night':.027}[phase]
    key(bs.inputs['Emission Strength'],'default_value',gain,frame)
grid_mesh('Seine',39,5,lambda i,j: xyz(2*i-39,1.924*j-3.64,-2.142),'Seine')
# Continue the bank behind the individual facing stones. At grazing
# angles even the tiny mortar joints can otherwise reveal sky below.
slab(0,8.22,-1.888,78,4.455,1.186,'Paris stone',0).name='Paris quay fill'
city_quay(-39,5.971,39,5.971,-1.151,h=1.217,depth=.323,mat='sandstone')
slab(0,5.936,-1.129,78,.354,.089,'Parapet')
slab(0,6.225,-1.039,78,.798,.107,'Paris stone')
# The glass of the small lamps still shines. Reserve the actual lights
# for the bridge and for wider, overlapping pools on the paths and roads.
for i in range(-1,12):
    city_lamp(i*3.62-17.92,5.95,-1.09,.438,power=0)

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
        city_lamp(q.dot(east)+.241,5.181,-1.762,.216,'classic',0)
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
# Little groups crossing the bridge. Leave the middle of the deck open.
walkers=Random(1897)
for i in range(29):
    t=walkers.uniform(.18,span*5-.18)
    for j in range(walkers.choice([1,2,2,3])):
        p=voussoir(t+.068*j,walkers.uniform(.173,.337)*(-1)**i,1.104)
        bridge.bar(p,p+up*.078,.023,walkers.choice(('Oxide','Patina','Slate','Soot','Old brass')))
        bridge.bar(p+up*.076,p+up*.103,.017,'Parapet')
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
        city_lamp(x,-3.66,-2.008,.227,'classic',0)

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
shape=[(-1.17,-.163),(.842,-.192),(1.21,0),(.842,.192),(-1.17,.163)]
def hull(level,w):
    return [bow+run*x+beam*y*w+up*level for x,y in shape]
craft.join([hull(-.05,.75),hull(.094,1)],'Oxide')
craft.join([hull(.094,1),hull(.131,1)],'Pearl')
craft.block(bow+up*.19-run*.16,run*.797,beam*.139,up*.062,'River salon')
craft.block(bow+up*.267-run*.16,run*.842,beam*.167,up*.017,'Pearl')
for i in range(12):
    craft.block(bow+up*.192+run*(i*.147-.969),run*.017,beam*.149,up*.065,'Blue steel')
for i in range(9):
    craft.block(bow+up*.292+run*(i*.138-.845),run*.056,beam*.125,up*.014,'Blue glass')
craft.block(bow+up*.194+run*.775,run*.112,beam*.105,up*.085,'Pearl')
craft.block(bow+up*.237+run*.781,run*.116,beam*.112,up*.031,'Blue glass')
craft.bar(bow+up*.12-run*1.027,bow+up*.55-run*1.027,.012,'Old brass')
for i,tone in enumerate(('Blue steel','Pearl','Oxide')):
    q=bow+up*.525-run*(1.027+.076*i)
    craft.patch([q,q-up*.126,q-run*.076-up*.143,q-run*.076-up*.017],tone)
# Two broken bow waves, tapering towards the stern.
for side in (-1,1):
    for i in range(16):
        def wake(t,offset):
            return bow+run*(1.17-3.12*t)+beam*(side*(.029+.63*t+.072*sin(t*3.)+offset))+up*.024
        t=i/16.
        a=.021*(1.-t*.88)
        end=t+.061-.017*t
        craft.patch([wake(t,-a),wake(t,a),wake(end,a),wake(end,-a)][::side],'b8ceca')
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
    craft.block(p-r*.174+up*.186,r*(length*.267),t*.126,up*.067,'Blue glass' if i%2 else 'River salon')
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

# The four rectangles of lawn need to read even in a view only a few
# pixels deep. Carry the paths across the slope, with circular junctions.
def gravel(x,d,h=.175):
    return xyz(x,d,grade(x,d)+h)


for i in range(5):
    d=208.6+11.84*i
    for s in (-1,1):
        site.patch([gravel(s*x,d+y) for x,y in
                    [(0.,-.32),(4.27,-.32),(4.27,.32),(0.,.32)]][::s],'Parapet')
        if i==4:
            continue
        # Long sight lines from the École to the tower, with diagonal
        # cut-throughs between the tree walks and the rond-points.
        for side in (-1,1):
            path=[(s*.21,d+5.92+side*.03),(s*4.02,d+5.92+side*4.43),
                  (s*4.02,d+5.92+side*5.27),(s*.21,d+5.92+side*.87)]
            site.patch([gravel(x,z,.192) for x,z in path][::side*s],'Paris stone')
    if i<4:
        z=d+5.92
        circle=[gravel(1.42*cos(j*pi/12),z+1.42*sin(j*pi/12),.219) for j in range(24)]
        site.patch(circle,'Parapet')
        site.patch([gravel(.946*cos(j*pi/12),z+.946*sin(j*pi/12),.25) for j in range(24)],'Esplanade')
        for j in range(10):
            x,t=.72*cos(.2*pi*j),z+.72*sin(.2*pi*j)
            site.block(gravel(x,t,.335),east*.149,north*.143,up*.094,'Oxide' if i%2 else 'Old brass')
site.flush('Allées et ronds-points')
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
        city_lamp(x,d,z+.062,.661,'classic',0)
        pool('Allée',xyz(x,d,z+2.42),xyz(x-hand*1.83,d,z+.08),21.26,1.69,'ffc66a')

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
school=academy.flush('École Militaire')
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
            city_lamp(p.dot(east),p.dot(north),.25,.618,'double',0)
for i in range(49):
    x=-85+3.45*i
    if abs(x-6.634)<4.681: continue
    # The metro from Bir-Hakeim lands where one of these trees would stand.
    kept=canopy,trunks
    if i==31: canopy,trunks=Pieces(),Pieces()
    treetop(x,148.189+rand(-.239,.238),.226,rand(1.512,2.216),rand(.906,1.327))
    canopy,trunks=kept
    if i%4==0:
        city_lamp(x-.882,149.983,.218,.577,'classic',0)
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
        w,l,h=(.181,.749,.361) if bus else (.139,.278,.182)
        traffic.block(p+up*(h*.374),u*w,v*l,up*(h*.273),shade)
        traffic.block(p+up*(h*.773),u*(w*.903),v*l*(.951 if bus else .669),up*(h*.181),'Blue glass')
        traffic.block(p+up*(h*.986),u*(w*.941),v*l*(.968 if bus else .691),up*(h*.044),'Pearl' if bus else shade)
        for side in (-1,1):
            for end,light in ((1,'Boulevard headlamp'),(-1,'Boulevard stop light')):
                traffic.block(p+u*side*w*.63+v*sign*l*end+up*h*.47,u*(w*.31),v*.038,up*.035,light)
        if bus:
            for k in range(7):
                traffic.block(p+v*l*(k-3)*.258+up*(h*.773),u*(w*.919),v*.013,up*(h*.181),'Pearl')
# A second, broken line of city traffic. Give it a separate seed so
# changing a particular vehicle never moves the rooftops of Passy.
cars=Random(1807)
for sign in (-1,1):
    for j in range(44):
        p=crossing-v*(5.21+j*2.98+cars.uniform(-.58,.58))+u*sign*cars.choice([.637,1.473,2.396])
        paint=cars.choice(('Oxide','Old brass','Soot','Patina','Pearl','Pearl','Slate'))
        traffic.block(p+up*.087,u*.139,v*.286,up*.073,paint)
        traffic.block(p+up*.166,u*.123,v*.183,up*.041,'Blue glass')
        traffic.block(p+up*.211,u*.117,v*.161,up*.016,paint)
        for end,light in ((1,'Boulevard headlamp'),(-1,'Boulevard stop light')):
            for side in (-1,1):
                traffic.block(p+u*side*.087+v*sign*.28*end+up*.097,u*.043,v*.038,up*.033,light)
traffic.flush('Taxis and buses')
for hand in (-1,1):
    for i in range(13):
        p=crossing-v*(4.294+i*10.772)+u*(2.861*hand)
        pool('Boulevard',p+up*2.894,p-u*hand*1.345,24.7,2.329,'ffc177')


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
# Skip as many draws as the old Left Bank took, so that no house moves here.
parcels.getrandbits(32*163085)
for hand in (-1,1):
    district=margin(rectangle(xyz(-16,68,0),east*99,north*72),u*hand,hand*u.dot(crossing)+5.273)
    roads=[(v,v.dot(crossing)-d,parcels.uniform(1.39,2.737)) for d in
           (-51,-37,-23,-11,5.87,18.61,34.86,48.81,66.474,79.613,94.81,109.55,125,137,151,166)]
    roads.extend((u,u.dot(crossing)+hand*x,1.771) for x in (17.81,30.274,46.88,62.13,74.3,89.61,103.4))
    roads.extend([boulevard(5,145,angle+hand*.421,3.115),boulevard(-18,109,.867,2.78),
                  boulevard(-33,64,.42,2.831)])
    quarter(district,roads)
passy.flush('Distant rooftops • Passy')
for index,(p,area) in enumerate(courts):
    if index in passy_squares:
        spots=square(p,passy_squares[index])
        for q in spots[:7]:
            h=rand(1.317,2.619) if area>=32 else rand(.937,1.943)
            treetop(q.dot(east),q.dot(north),p.z+.121,h,h*rand(.316,.482))
        continue
    for i in range(min(6,round(area/19)+1)):
        q=p+axes(i*2.4)[0]*sqrt(area)*rand(.011,.205)
        treetop(q.dot(east),q.dot(north),p.z,rand(1.696,3.36),rand(.882,1.462))
squares.flush('Passy • squares et kiosques')
# Clumps of trees in interior gardens interrupt the long terraces of zinc.
clumps=Pieces()
bark=misted('Ville',None,'Bark','665243',.82)
for p,area in inner_gardens:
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
            clumps.join(loops,greens[choose([0,1,1,2])])
# Carry the waterside promenade to the corners visible on an orbit.
groves=Random(1901)
for side in (-1,1):
    for i in range(6):
        x=side*(86.384+i*2.17)
        treetop(x,183.475+groves.uniform(-.41,.373),-.043,groves.uniform(1.978,2.82),groves.uniform(1.144,1.516))
# The Île aux Cygnes, downstream of the bridge of Bir-Hakeim.
for i in range(12):
    treetop(24.8+2.03*i,168+(.3 if i%2 else -.3),-1.42,groves.uniform(1.9,2.5),groves.uniform(1.,1.3))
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

# --- The Left Bank and the river to the west ---------------------------------------------
# From here on every position is final: x right, d away from the camera. The camera looks
# south-south-east, so the 7th arrondissement lies on the left and the 15th on the right.
rive=kit.City('Rive gauche',1889,near=160.,far=307.,top=.431,shrink=.45,storey=.6,haze=(0.,.42),sky=.08,paint=305.)
rive.ground=relief
on=view_position
quay_line=186.6

# The camera at the ends of its orbit. Sides that turn away from all of these places are left out.
eyes=[xyz(441*sin(a)*cos(h),196.5-441*cos(a)*cos(h),15+441*sin(h)) for a in (-.1,0,.1) for h in (.193,.258)]


def faces_camera(points):
    a,b,c=(xyz(*p) for p in points[:3])
    n=(b-a).cross(c-a)
    return any(n.dot(eye-a)>0 for eye in eyes)


def across(u,d,z=0.):
    """x of the point that stands u from the middle of the picture."""
    return u/rive.lens.scale(d,z)


# Blocks are convex outlines with their corners counterclockwise.
def cut(poly,p,q):
    """Divide an outline along the line through p and q: left part, right part."""
    side=[(q[0]-p[0])*(d-p[1])-(q[1]-p[1])*(x-p[0]) for x,d in poly]
    parts=[],[]
    for i,(a,b) in enumerate(zip(poly,poly[1:]+poly[:1])):
        s,t=side[i],side[(i+1)%len(side)]
        if s>=0: parts[0].append(a)
        if s<=0: parts[1].append(a)
        if s*t<0:
            c=tuple(m+(n-m)*s/(s-t) for m,n in zip(a,b))
            parts[0].append(c)
            parts[1].append(c)
    return parts


def area(poly):
    return .5*sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1])) if len(poly)>2 else 0.


def middle(poly):
    return tuple(sum(p[i] for p in poly)/len(poly) for i in (0,1))


def carve(cells,plot):
    """Take a convex plot out of the cells. Its long sides become streets of their own."""
    sides=sorted(zip(plot,plot[1:]+plot[:1]),key=lambda s: -dist(*s))
    out=[]
    for poly in cells:
        inside,rest=poly,[]
        for p,q in sides:
            inside,outside=cut(inside,p,q)
            if area(outside)>.4: rest.append(outside)
            if area(inside)<.4:
                rest=[poly]
                break
        out+=rest
    return out


def plot(x,d,w,l,turn=0.):
    c,s=cos(turn),sin(turn)
    return [(x+u*c-v*s,d+u*s+v*c) for u,v in ((-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2))]


def lane(a,b,width):
    """The outline of a street that narrows with distance."""
    n=dist(a,b)
    nx,nd=(a[1]-b[1])/n,(b[0]-a[0])/n
    return [(x+s*nx*width*rive.size(d)/2,d+s*nd*width*rive.size(d)/2) for (x,d),s in ((a,-1),(b,-1),(b,1),(a,1))]


def split(poly,long,deep):
    """Halve a quarter again and again across its longer side, down to the size of a block."""
    k=rive.size(middle(poly)[1])
    a,b=max(zip(poly,poly[1:]+poly[:1]),key=lambda s: dist(*s))
    t=atan2(b[1]-a[1],b[0]-a[0])
    e=cos(t),sin(t)
    us=[x*e[0]+d*e[1] for x,d in poly]
    vs=[d*e[0]-x*e[1] for x,d in poly]
    m,n=(max(us)-min(us))/long/k,(max(vs)-min(vs))/deep/k
    if max(m,n)<1.38: return [poly]
    way=e if n>m else (-e[1],e[0])
    ws=vs if n>m else [-u for u in us]
    parts=max(m,n)
    w=min(ws)+(max(ws)-min(ws))*(round(parts/2)/max(2,round(parts)) if parts>1.5 else .5)
    w+=rive.rng.uniform(-.07,.07)*(max(ws)-min(ws))
    p=-way[1]*w,way[0]*w
    return [q for half in cut(poly,p,(p[0]+way[0],p[1]+way[1])) if area(half)>.4 for q in split(half,long,deep)]


def inset(poly,w):
    """Move every side inwards by w, or return None where one of them would vanish."""
    out=[]
    for a,b,c in zip(poly[-1:]+poly[:-1],poly,poly[1:]+poly[:1]):
        r,s=dist(a,b),dist(b,c)
        if min(r,s)<.02: return None
        u,v=((b[0]-a[0])/r,(b[1]-a[1])/r),((c[0]-b[0])/s,(c[1]-b[1])/s)
        k=1+u[0]*v[0]+u[1]*v[1]
        if k<.35: return None
        out.append((b[0]-(u[1]+v[1])*w/k,b[1]+(u[0]+v[0])*w/k))
    for (a,b),(p,q) in zip(zip(poly,poly[1:]+poly[:1]),zip(out,out[1:]+out[:1])):
        if (b[0]-a[0])*(q[0]-p[0])+(b[1]-a[1])*(q[1]-p[1])<=.02: return None
    return out


# Limestone walls, a steep slope of slate with its dormers and a flat top of zinc. Each step
# of the perspective has its own air, so the quarters part from each other behind their avenues.
class Look:
    def __init__(self,storey,haze,walls,slates,zincs):
        self.storey,pitch=storey,storey*1.3
        self.walls=[kit.facade(t,pitch,storey,pane=(.42,.62),frame='f4ead6',glass=('343d48','8793a0'),
                               lit=.3,glow=1.5,haze=haze,sky=.08) for t in walls]
        self.blind=kit._matter('dccdb2',haze,.08,shade=.88,grain=1.1)
        self.slates=[kit.facade(t,pitch,storey,pane=(.3,.52),frame='b9bcbc',glass=('2f3843','7d8a98'),
                                lit=.2,glow=1.5,haze=haze,sky=.08) for t in slates]
        self.zincs=[kit._matter(t,haze,.08,shade=.84,grain=1.2) for t in zincs]
        self.brick=kit._matter('b98a6c',haze,.08)


lime=('e9cfa3','d8bd94','f0dcb8','cfae84','e6c39d')
slate=('46556a','586a7d','3c4a5e')
zinc=('6b7f93','8496a5','5c6f84','97a4ad','7d7f8b')
looks=[Look(.31,(160.,0.,206.,.04),lime,slate,zinc),
       Look(.262,(196.,.07,236.,.12),lime,slate,zinc),
       Look(.215,(230.,.18,266.,.24),lime[:4],slate[:2],zinc[:4]),
       Look(.178,(260.,.31,322.,.45),lime[:3],slate[:1],zinc[:3])]


def style(d):
    return looks[0 if d<203 else 1 if d<233 else 2 if d<264 else 3]


def quad(b,points,finish):
    if faces_camera(points): b.face(points,finish)


def slab_box(b,p,q,w,z0,z1,finish):
    """A thin wall along p-q. Only the sides that can be seen."""
    n=dist(p,q)
    nx,nd=(p[1]-q[1])/n*w/2,(q[0]-p[0])/n*w/2
    ring=[(p[0]-nx,p[1]-nd),(q[0]-nx,q[1]-nd),(q[0]+nx,q[1]+nd),(p[0]+nx,p[1]+nd)]
    for a,c in zip(ring,ring[1:]+ring[:1]):
        quad(b,[(*a,z0),(*c,z0),(*c,z1),(*a,z1)],finish)
    b.face([(*a,z1) for a in ring],finish)


def terrace(poly,look,floors=(5,5,6),bays=3.9):
    """A block of tall houses around its courtyard."""
    rng=rive.rng
    x,d=middle(poly)
    k,s=rive.size(d),look.storey
    deep=2.*k
    inner=next((q for w in (1.,.8,.6) if (q:=inset(poly,deep*w))),None)
    closed=inner is None or area(inner)<1.2*k*k
    if closed:
        inner=[(x+.12*(a-x),d+.12*(c-d)) for a,c in poly]
    base,wall=rng.choice(floors),rng.choice(look.walls)
    lots=[]
    for i in range(len(poly)):
        a,b,e,f=poly[i],poly[(i+1)%len(poly)],inner[(i+1)%len(poly)],inner[i]
        n=max(1,round(dist(a,b)/(bays*k*rng.uniform(.85,1.2))))
        for j in range(n):
            at=[tuple(p+(q-p)*t for p,q in zip(m,o)) for m,o in ((a,b),(f,e)) for t in (j/n,(j+1)/n)]
            step=rng.choice((-1,0,0,0,1)) if 0<j<n-1 else 0
            lots.append((at[0],at[1],at[3],at[2],step))
    b=rive.batch(d,'faubourg')
    rise=.95*s
    tops=[]
    for p,q,r,t,step in lots:
        z0=min(relief(*c) for c in (p,q,r,t))-.05
        tops.append(((floor(z0/s+.5)+base+step)*s,z0))
    for i,((p,q,r,t,step),(e,z0)) in enumerate(zip(lots,tops)):
        if rng.random()<.45: wall=rng.choice(look.walls)
        steep,flat=rng.choice(look.slates),rng.choice(look.zincs)
        run=.12 if not closed else .16
        def at(side,share,z):
            (m,n),(o,l)=(p,t) if not side else (q,r)
            return m+(o-m)*share,n+(l-n)*share,z
        top=e+rise+.5*s
        quad(b,[at(0,0,z0),at(1,0,z0),at(1,0,e),at(0,0,e)],wall)
        quad(b,[at(0,0,e),at(1,0,e),at(1,run,e+rise),at(0,run,e+rise)],steep)
        if closed:
            quad(b,[at(0,run,e+rise),at(1,run,e+rise),at(1,1,top),at(0,1,top)],flat)
        else:
            quad(b,[at(0,run,e+rise),at(1,run,e+rise),at(1,.5,top),at(0,.5,top)],flat)
            quad(b,[at(0,.5,top),at(1,.5,top),at(1,1-run,e+rise),at(0,1-run,e+rise)],flat)
            quad(b,[at(0,1-run,e+rise),at(1,1-run,e+rise),at(1,1,e),at(0,1,e)],steep)
            quad(b,[at(0,1,e),at(1,1,e),at(1,1,z0),at(0,1,z0)],wall)
        # The bare party wall above a lower neighbour, and the row of flues along it.
        for side,other in ((0,lots[i-1]),(1,lots[(i+1)%len(lots)])):
            low=tops[i-1][0] if not side else tops[(i+1)%len(lots)][0]
            if e-low>.4*s:
                ring=[at(side,0,low),at(side,0,e),at(side,run,e+rise),at(side,.5,top),at(side,1-run,e+rise),at(side,1,e),at(side,1,low)]
                quad(b,ring if not side else ring[::-1],look.blind)
        if look is not looks[3] and rng.random()<.62:
            share=.24 if rng.random()<.5 else .52
            m,n=at(0,share,0)[:2],at(0,share+.24,0)[:2]
            slab_box(b,m,n,.13*k,e+rise,top+.6*s,look.blind)
            slab_box(b,m,n,.07*k,top+.6*s,top+.85*s,look.brick)
    xs=[p[0] for p in poly]
    front=min(p[1] for p in poly)
    rive.roofs.append((d,min(xs),max(xs),rive.lens.see(x,d,relief(x,d)+(base+1)*s)[1]))
    if closed: return
    size=area(inner)/k/k
    if size>9 and rng.random()<.6:
        # A lower building across the yard.
        z,h=relief(x,d),rng.choice((2,3))*s
        yard=[(x+.5*(a-x),d+.8*(c-d)) for a,c in inner]
        for a,c in zip(yard,yard[1:]+yard[:1]):
            quad(b,[(*a,z),(*c,z),(*c,z+h),(*a,z+h)],wall)
        b.face([(*a,z+h) for a in yard],rng.choice(look.zincs))
    elif size>5 and rng.random()<.5:
        rive.tree(x,d,.62*k)


def garden(poly,crowns=12):
    """A planted square, or a small park."""
    x,d=middle(poly)
    k=rive.size(d)
    z=.07*k
    rive.batch(d,'faubourg').face([(a,c,relief(a,c)+z) for a,c in poly],lawn)
    for _ in range(crowns):
        i=rive.rng.randrange(len(poly))
        a,b=poly[i],poly[(i+1)%len(poly)]
        t,s=rive.rng.random(),rive.rng.choice((.94,.86,.6))
        p=[m+(n-m)*t for m,n in zip(a,b)]
        rive.tree(x+(p[0]-x)*s,d+(p[1]-d)*s,rive.rng.uniform(.5,.85)*k)


lawn=kit._matter('87a046',rive.haze,.08,shade=.7,grain=.9)

def lit(tone,power,haze=None,tint='ff9a48',**grain):
    """Paving under street lamps, or a window: dull by day, warm after dark."""
    mat=kit._matter(tone,haze,.08,**grain)
    mat.name='Distance • lamps '+tone   # the kit leaves floodlights off it
    bs=mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value=color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',power*dict(night=1.,dusk=.75,dawn=.22,evening=.07,day=0.)[phase],frame)
    return mat


roadway=lit('8d8782',.85,rive.haze,shade=.9,grain=.9)
window=lit('3b454f',2.4)
saloon=lit('60757f',.75,tint='ffc07a')   # large panes, on boats and halls
bank.data.materials.append(kit._matter('7f7872',rive.haze,.08,shade=.82,grain=.8,pools=4.))
for face in bank.data.polygons:
    x,d=abs(face.center.dot(east)),face.center.dot(north)
    if d>187 and x>(21. if d<210 else 11.5): face.material_index=1

plots=[[on(x*10.9,d) for x,d in ((-1,180),(1,180),(1,263),(-1,263))],
       [on(x*20.8,d) for x,d in ((-1,180),(1,180),(1,209.6),(-1,209.6))]]


def stand(parts,name,x,d,turn,w,l,**look):
    """Put up a landmark and keep w by l metres around it free of houses."""
    plots.append(plot(x,d,w,l,turn))
    return rive.put(parts,x,d,turn,name=name,**look)


# --- 7th arrondissement ---
def glaze(b,x,y,a,out,half,rows,pitch,w,h,share=.3):
    """Rows of windows on one side of a building."""
    n=max(1,round(2*half/pitch))
    for i in range(n):
        for z in rows:
            u=((i+.5)/n-.5)*2*half
            b.face([(*kit._turned(x,y,a,u+p*w/2,out+.015),z+q*h) for p,q in ((-1,0),(1,0),(1,1),(-1,1))],
                   window if rive.rng.random()<share else 'cool')


def wing(b,u,v,w,l,h,rise=.85):
    """One of the long ranges of the hospital under its hipped roof of slate."""
    s=min(w,l)
    b.block(u,v,h/2,w,l,h,'cream')
    b.block(u,v,h,w+.18,l+.18,.1,'stone')
    frieze(b,u,v,[(h+.05,w+.06,l+.06),(h+rise,w-.8*s,l-.8*s)],'slate')


hotel=city_parts()
front=-36.7,271.,-.3
for side in (-1,1):
    wing(hotel,side*6.25,6.,1.5,10.2,1.9)
    wing(hotel,side*2.75,5.2,1.3,7.6,1.9)
    wing(hotel,side*6.3,.7,1.9,2.1,2.2,1.15)
wing(hotel,0,9.4,6.9,1.3,1.86)
wing(hotel,0,.8,14.4,1.6,1.95,.95)
wing(hotel,0,11.6,2.1,3.4,2.6,.9)
hotel.block(0,-.12,1.35,2.7,.5,2.7,'cream')
polygon(hotel,[(-1.45,2.7)]+[(1.45*cos(a),2.7+.62*sin(a)) for a in (0,.5,1.,1.57,2.14,2.64)]+[(-1.45,2.71)],-.42,.5,'stone')
kit._pane(hotel,0,0,0,.385,0,.02,1.3,1.95,'cool')
glaze(hotel,0,.8,0,.8,7.,(.2,.78,1.36),.52,.2,.36)
glaze(hotel,6.25,6.,pi/2,.75,5.,(.2,.78,1.36),.56,.2,.36)
glaze(hotel,-6.3,.7,0,1.05,.9,(.25,.88,1.55),.5,.2,.38)
glaze(hotel,6.3,.7,0,1.05,.9,(.25,.88,1.55),.5,.2,.38)
glaze(hotel,6.3,.7,pi/2,.95,1.,(.25,.88,1.55),.5,.2,.38)
for i in range(15):
    x=(i-7)*.92
    if abs(x)>1.5: hotel.block(x,.18,2.2,.26,.3,.34,'cream')
rive.put(hotel,*front,name='Hôtel des Invalides',haze=.17,flood=.62)
c,s=cos(front[2]),sin(front[2])


def invalides(u,v):
    return front[0]+u*c-v*s,front[1]+u*s+v*c


# The lawns of the Esplanade run from the gate towards the river between rows of limes.
plots.append(plot(*invalides(0,-12.),17.4,57.,front[2]))
turf=kit._matter('94ab4b',rive.haze,.08,shade=.76,grain=.7,pools=.3)
gravel=kit._matter('dccfb4',rive.haze,.08,shade=.88,grain=.8,pools=2.5)


def carpet(u0,u1,v0,v1,lift,finish,n=3):
    b=rive.batch(invalides(0,v0)[1],'faubourg')
    for i in range(n):
        ring=[invalides(u,v0+(v1-v0)*t/n) for u,t in ((u0,i),(u1,i),(u1,i+1),(u0,i+1))]
        b.face([(*p,relief(*p)+lift) for p in ring],finish)


for v0,v1 in ((-39.6,-28.6),(-27.2,-16.4),(-15.,-3.6)):
    carpet(-8.5,8.5,v0-.7,v1+.7,.05,gravel)
    for hand in (-1,1):
        carpet(*sorted((hand*1.35,hand*6.6)),v0,v1,.09,turf)
        for i in range(8):
            v=v0+(v1-v0)*(i+.5)/8
            rive.tree(*invalides(hand*7.6,v),rive.rng.uniform(.5,.62))
            if i%3==1:
                rive.spark(*invalides(hand*1.2,v),1.)
                rive.spark(*invalides(hand*6.7,v),1.)


def montparnasse(h=11.8):
    """The dark almond of the tower with its shopping centre."""
    b=city_parts()
    dark=kit.facade('2f343b',.24,.26,pane=(.84,.66),frame='4c525a',glass=('15191f','55606d'),lit=.15,glow=1.6)
    ring=[(-1.5,-.34),(-.8,-.68),(.8,-.68),(1.5,-.34),(1.5,.34),(.8,.68),(-.8,.68),(-1.5,.34)]
    for p,q in zip(ring,ring[1:]+ring[:1]):
        b.face([(*p,0),(*q,0),(*q,h),(*p,h)],dark)
    b.face([(*p,h) for p in ring],'53575d')
    b.block(0,0,h+.13,1.7,.8,.26,'6d7177')
    b.block(0,0,h+.36,.16,.16,.2,kit._spark('ff4a30',9.))
    b.block(.4,-1.5,.5,5.2,2.4,1.,'cbc2b4')
    return b


stand(montparnasse(),'Tour Montparnasse',across(-5.45,299),299.,.32,6.6,5.6,haze=.2)
stand(kit.church(5.4,2,wall='cream',roof='slate',cap='zinc',head='needle',nave=.85),'Sainte-Clotilde',
      across(-12.7,250),250.,-.35,2.8,6.,flood=.25)


# --- 5th and 6th arrondissements ---
def notre_dame():
    """The west front with its two towers, the long roof and the spire over the crossing."""
    b=city_parts()
    for side in (-1,1):
        kit._shaft(b,side*.88,.5,0,4.3,1.,'cream','stone',3,'reveal',pointed=True)
    b.block(0,.55,1.4,.8,.7,2.8,'cream')
    b.face([(.36*cos(i*pi/5),.19,2.05+.36*sin(i*pi/5)) for i in range(10)],'cool')
    for x,y,w,l in ((0,4.6,1.5,7.6),(0,4.9,3.,1.3)):
        b.block(x,y,1.25,w,l,2.5,'cream')
        gable=[(-w/2-.05,2.5),(w/2+.05,2.5),(0,3.4)] if l>w else None
        if gable:
            polygon(b,gable,y-l/2,l,'zinc')
        else:
            b.add([(-w/2,y-l/2-.05,2.5),(w/2,y-l/2-.05,2.5),(w/2,y+l/2+.05,2.5),(-w/2,y+l/2+.05,2.5),(-w/2,y,3.4),(w/2,y,3.4)],
                  [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'zinc')
    b.block(0,4.4,.7,2.6,6.6,1.4,'cream')
    turned(b,0,4.9,[(3.3,.2),(3.8,.17),(6.4,.012)],'slate',8)
    return b


def saint_sulpice():
    """Two unequal towers over a double colonnade."""
    b=city_parts()
    b.block(0,4.2,1.35,2.3,6.6,2.7,'cream')
    polygon(b,[(-1.2,2.7),(1.2,2.7),(0,3.3)],.9,6.6,'slate')
    b.block(0,.55,1.35,3.,1.,2.7,'cream')
    for i in range(7):
        for z in (0,1.4):
            b.vertical((i-3)*.44,-.02,z,z+1.2,.09,'stone',n=6)
    for side,h in ((-1,5.4),(1,4.5)):
        kit._shaft(b,side*1.25,.55,2.7,h-.6,.95,'cream','stone',2,'reveal')
        turned(b,side*1.25,.55,[(h-.6,.42),(h-.1,.42),(h-.1,.5),(h,.46),(h+.12,.05)],'cream',12)
    return b


stand(notre_dame(),'Notre-Dame',across(-19.6,284),284.,.38,3.6,9.,flood=.55,haze=.24)
stand(kit.domed(6.,3.3,wall='cream',cap='zinc',wings=1.25,drum=.26),'Panthéon',across(-16.1,289),289.,.6,5.4,5.4,
      flood=.6,haze=.24)
stand(saint_sulpice(),'Saint-Sulpice',across(-14.1,280),280.,.8,3.8,8.,flood=.4,haze=.24)
stand(kit.domed(4.4,2.1,wall='cream',cap='zinc',wings=1.3,drum=.22),'Val-de-Grâce',across(-11.3,296),296.,.5,3.4,3.4,
      flood=.35,haze=.3)
stand(kit.domed(2.9,1.7,wall='white',cap='white',wings=1.9,portico=False),'Observatoire',across(-9.75,300),300.,.2,3.8,3.,
      haze=.3)


# --- 15th arrondissement ---
# Front de Seine: slabs, prisms and one round tower on their deck above the quay.
plots.append(plot(*on(41.6,201.),36.6,29.,bearing))
deck=kit._matter('b9b1a4',rive.haze,.08,pools=.6)
ring=[on(x,d) for x,d in ((24.2,187.4),(59.,187.4),(59.,214.8),(24.2,214.8))]
b=rive.batch(205.,'faubourg')
for p,q in zip(ring,ring[1:]+ring[:1]):
    quad(b,[(*p,-.1),(*q,-.1),(*q,.75),(*p,.75)],kit.facade('c9c0b1',.4,.42,pane=(.7,.5),lit=.4,haze=rive.haze,sky=.08))
b.face([(*p,.75) for p in ring],deck)
towers=[(26.9,191.4,2.6,2.2,9.4,'slab','e9e2d5','flat'),(32.5,190.6,2.4,2.4,10.,'fins','b5533a','flat'),
        (38.4,191.8,2.8,2.,9.8,'glass','5d7f96','slope'),(44.1,190.8,2.4,2.4,9.6,'ribbon','ece6da','flat'),
        (49.8,191.8,2.6,2.2,10.1,'fins','8b5a43','flat'),(55.6,190.8,2.4,2.4,9.5,'slab','e2d2b4','flat'),
        (26.5,199.2,2.4,2.4,10.3,'ribbon','d9b27c','flat'),(32.2,198.,2.4,2.4,9.6,'round','7f97a4','flat'),
        (37.7,199.2,2.6,2.2,10.4,'stone','efe8dc','notch'),(43.6,198.2,2.4,2.4,9.9,'glass','4d5a66','flat'),
        (49.3,199.,2.8,2.,9.8,'slab','cc8b62','flat'),(26.2,207.6,2.6,2.2,9.7,'glass','8aa3ae','flat'),
        (31.6,206.4,2.4,2.4,10.6,'slab','f1ece2','flat'),(37.5,207.6,2.4,2.4,9.8,'fins','a8493a','flat'),
        (43.,206.8,2.6,2.2,10.5,'ribbon','cfc7ba','flat')]
for i,(x,d,w,l,h,kind,tone,crown) in enumerate(towers):
    p=on(x,d)
    parts=kit.skyscraper(h,w,l,style=kind,crown=crown,tone=tone,pitch=.3,storey=.31,lit=.36,podium=False)
    kit.put(parts,'Front de Seine',*p,.7,bearing+(.35,-.1,.12,0.,-.3)[i%5],haze=rive.air(p[1])*.8+.02)

b=rive.batch(205.,'faubourg')
shops=kit.facade('dcd3c4',.4,.42,pane=(.8,.6),lit=.7,glow=1.5,haze=rive.haze,sky=.08)
for x,d,w,l,h in ((41.2,195.2,8.6,2.4,1.5),(53.6,195.4,6.4,2.2,1.3),(49.8,206.4,7.4,6.,1.9),(56.6,203.6,3.6,8.,1.5),(29.,195.2,4.,2.,1.3)):
    ring=plot(*on(x,d),w,l,bearing)
    for p,q in zip(ring,ring[1:]+ring[:1]): quad(b,[(*p,.75),(*q,.75),(*q,.75+h),(*p,.75+h)],shops)
    b.face([(*p,.75+h) for p in ring],kit._matter('a9aeb0',rive.haze,.08))
for x,d in ((24.9,188.6),(29.7,188.4),(35.4,188.6),(41.2,188.4),(46.9,188.6),(52.6,188.4),(58.3,188.8),(47.2,202.6),(46.6,210.6),(51.6,211.6),
            (55.6,210.8),(58.2,196.4),(34.6,212.2),(40.6,212.2),(28.8,212.6)):
    rive.tree(*on(x,d),rive.rng.uniform(.6,.8),.75)
stand(kit.church(6.4,1,wall='cream',roof='slate',cap='slate',head='spire',nave=.8),'Saint-Jean-Baptiste-de-Grenelle',
      across(5.,262),262.,.7,3.,6.,flood=.25)
stand(kit.church(5.4,1,wall='cream',roof='zinc',cap='slate',head='spire',nave=.9),'Saint-Lambert de Vaugirard',
      across(2.9,288),288.,.5,3.,6.,flood=.25)
stand(kit.hall(9.,7.,3.4,naves=3,wall='e6dcc8',roof='9fb0b8',glass=saloon),'Grande Halle',across(8.3,298),298.,.18,11.,9.,haze=.3)


# --- The river: Bir-Hakeim, the Île aux Cygnes and what stands further downstream ---
def ribs(b,x0,x1,z0,z1,ys,tone,posts=5):
    """A flat arch of steel between two piers, with posts that carry the deck."""
    n=8
    low=[(x0+(x1-x0)*i/n,z0+(z1-z0)*sin(pi*i/n)**.75) for i in range(n+1)]
    for y in ys:
        polygon(b,low+[(x,z+.17) for x,z in low[::-1]],y-.05,.1,tone)
        for i in range(1,posts+1):
            t=i/(posts+1)
            z=z0+(z1-z0)*sin(pi*t)**.75+.1
            if z<z1-.1: b.block(x0+(x1-x0)*t,y,(z+z1+.17)/2,.07,.07,z1+.17-z,tone)


def lamps(b,xs,ys,z,h,tone):
    for x in xs:
        for y in ys:
            b.vertical(x,y,z,z+h,.02,tone,n=4)
            b.block(x,y,z+h+.04,.1,.1,.1,kit._spark('ffc173',6.))


def bir_hakeim():
    """The road on its steel arches and above it the metro on two rows of iron columns.

    x runs from the bank of Passy to the other one, 0 is the middle of the water.
    """
    b=city_parts()
    iron,stone='8d9f9b','e8d9bc'
    b.block(-1.,0,.08,30.,2.6,.22,iron)
    b.block(-1.,0,.2,30.,2.5,.04,'b7ada0')
    for y in (-1.27,1.27): b.block(-1.,y,.32,30.,.05,.24,iron)
    for x0,x1 in ((-9.7,-4.95),(-4.45,.2),(1.8,6.15),(6.65,11.)):
        ribs(b,x0,x1,-1.95,-.2,(-1.15,1.15),iron)
    for x in (-4.7,6.4):
        b.block(x,0,-1.5,.5,3.1,2.4,stone)
    # The stone arch over the tip of the island carries both levels.
    b.block(1.,0,-1.2,1.6,3.3,2.6,stone)
    for x in (.42,1.58): b.block(x,0,.78,.34,1.9,1.2,stone)
    b.block(1.,0,1.36,1.7,2.,.36,stone)
    for i in range(25):
        x=-14.6+i*1.17
        if -.2<x<2.2: continue
        for y in (-.44,.44):
            b.vertical(x,y,.2,1.28,.05,iron,n=6)
            b.block(x,y,1.24,.34,.12,.1,iron)
    b.block(-1.,0,1.36,30.,1.24,.14,iron)
    b.block(-1.,0,1.45,30.,1.1,.04,'8a7f74')
    for y in (-.6,.6): b.block(-1.,y,1.55,30.,.04,.16,iron)
    # The upper deck ends in the station of Passy.
    b.block(-17.1,0,1.15,3.,2.3,2.4,stone)
    b.block(-17.1,0,2.38,3.2,2.5,.12,'fae9cd')
    frieze(b,-17.1,0,[(2.44,3.06,2.36),(3.,2.1,1.2)],'zinc')
    for side in (0,pi):
        for i in (-1,0,1): kit._pane(b,-17.1,0,side,1.165,.92*i,.1,.52,1.5,window)
    kit._pane(b,-17.1,0,-pi/2,1.515,0,.1,.9,1.8,'cool')
    # A train of line 6.
    for i in range(5):
        x=-8.6+i*1.56
        b.block(x,0,1.75,1.48,.5,.42,'dfeee6')
        b.block(x,0,1.62,1.5,.52,.14,'58b69a')
        b.block(x,0,1.83,1.36,.515,.15,window)
        b.block(x,0,1.98,1.4,.44,.05,'c9d4cf')
    lamps(b,[-14.+2.45*i for i in range(12)],(-1.2,1.2),.2,.62,iron)
    return b


kit.put(bir_hakeim(),'Pont de Bir-Hakeim',*on(21.,167.),0.,bearing+pi/2)

# The viaduct goes on above the middle of the boulevard.
steel=kit._matter('8d9f9b',(180.,.04,300.,.4),.08)
rail=kit._matter('b3a694',(180.,.04,300.,.4),.08)
glazed=kit.facade('a9bcb4',.34,.4,pane=(.8,.72),frame='dfe6e2',lit=.95,glow=1.5,haze=(180.,.04,300.,.4),sky=.08)
viaduct=[(24.7,190.3),(22.9,196.),(16.,262.)]
way=kit._walk(viaduct,2.4)
for (x0,d0,u0,v0),(x1,d1,u1,v1) in zip(way,way[1:]):
    b=rive.batch(d0,'viaduc')
    k,l=(rive.size(d)/rive.size(190.) for d in (d0,d1))
    z,w=relief(x0,d0),relief(x1,d1)
    def at(end,side,h):
        x,d,u,v,g,m=(x0,d0,u0,v0,z,k) if not end else (x1,d1,u1,v1,w,l)
        return x-v*side*m,d+u*side*m,g+h*m
    for side in (-.5,.5):
        ring=[at(0,side,1.28),at(1,side,1.28),at(1,side,1.62),at(0,side,1.62)]
        quad(b,ring if side<0 else ring[::-1],steel)
        for t in (.25,.75):
            p=[m+(n-m)*t for m,n in zip(at(0,side*.74,0),at(1,side*.74,0))]
            b.vertical(p[0],p[1],p[2],p[2]+1.3*k,.055*k,steel,n=5)
    b.face([at(0,-.5,1.48),at(1,-.5,1.48),at(1,.5,1.48),at(0,.5,1.48)],rail)
    if 197.5<d0<206.5:
        for side in (-.72,.72):
            ring=[at(0,side,1.2),at(1,side,1.2),at(1,side,2.1),at(0,side,2.1)]
            quad(b,ring if side<0 else ring[::-1],glazed)
            b.face([at(0,side,2.1),at(1,side,2.1),at(1,0,2.42),at(0,0,2.42)][::1 if side<0 else -1],steel)

isle=city_parts()
outline=[(-18.5,0),(-17.,-.6),(-12.,-.85),(13.,-.85),(17.,-.62),(18.6,0),(17.,.62),(13.,.85),(-12.,.85),(-17.,.6)]
for p,q in zip(outline,outline[1:]+outline[:1]):
    isle.face([(*p,-2.7),(*q,-2.7),(*q,-1.4),(*p,-1.4)],'stone')
isle.face([(*p,-1.4) for p in outline],'86996a')
isle.block(1.,0,-1.38,29.,.5,.05,'d9ccb1')
kit.put(isle,'Île aux Cygnes',*on(33.,168.),0.,bearing)
liberty=city_parts()
for w,z,h in ((1.,.12,.24),(.7,.55,.7),(.8,.94,.1)): liberty.block(0,0,z,w,w,h,'stone')
turned(liberty,0,0,[(.98,.25),(1.35,.2),(1.85,.15),(2.15,.19),(2.25,.08),(2.36,.105),(2.52,.08),(2.58,.02)],'copper',8)
liberty.tube((.12,0,2.12),(.2,0,2.78),.055,'copper',n=5)
liberty.block(.2,0,2.86,.12,.12,.16,kit._spark('ffd27a',6.))
kit.put(liberty,'Statue de la Liberté',*on(49.4,168.),-1.4,bearing,flood=.5,scale=1.35)


def radio():
    """The round house of the broadcasters: an outer ring, a lower one inside, the tower."""
    b=city_parts()
    white=kit.facade('e9e6df',.42,.36,pane=(1.1,.5),frame='f2efe8',glass=('35434f','8fa5b2'),lit=.4)
    n=36
    for r,w,h in ((7.6,1.7,3.6),(3.9,1.,2.5)):
        for i in range(n):
            a,c=2*pi*i/n,2*pi*(i+1)/n
            e=[(cos(t),sin(t)) for t in (a,c)]
            for q,s in ((r,1),(r-w,-1)):
                b.face([(q*e[0][0],q*e[0][1],0),(q*e[1][0],q*e[1][1],0),(q*e[1][0],q*e[1][1],h),(q*e[0][0],q*e[0][1],h)][::s],white)
            b.face([((r-w)*e[0][0],(r-w)*e[0][1],h),(r*e[0][0],r*e[0][1],h),(r*e[1][0],r*e[1][1],h),((r-w)*e[1][0],(r-w)*e[1][1],h)],'b9bcbd')
    b.block(0,1.6,3.4,3.,1.3,6.8,white)
    b.block(0,1.6,6.95,2.2,.9,.3,'c9cbcb')
    return b


kit.put(radio(),'Maison de la Radio',*on(46.,137.6),.198,bearing)


def mirabeau():
    b=city_parts()
    iron='86a78f'
    b.block(-1.,0,.06,30.,2.,.22,iron)
    b.block(-1.,0,.18,30.,1.9,.04,'a9a29a')
    for y in (-.98,.98): b.block(-1.,y,.3,30.,.05,.22,iron)
    for x0,x1 in ((-9.7,-4.6),(-4.2,5.6),(6.,11.)):
        ribs(b,x0,x1,-1.95,-.2,(-.9,.9),iron,7)
    for x in (-4.4,5.8):
        b.block(x,0,-1.7,.4,2.4,1.9,'stone')
        for y in (-1.12,1.12): turned(b,x,y,[(-.8,.2),(-.1,.12),(.3,.16),(.55,.04)],'copper',6)
    lamps(b,[-13.+3.4*i for i in range(8)],(-.9,.9),.2,.6,iron)
    return b


kit.put(mirabeau(),'Pont Mirabeau',*on(64.,167.),0.,bearing+pi/2)

balloon=city_parts()
turned(balloon,0,0,[(9.4+1.5*sin(a),1.5*cos(a)) for a in (-1.45,-1.1,-.7,-.3,0,.3,.7,1.1,1.45)],'f7f5ef',16)
for i in range(6):
    a=i*pi/3
    balloon.tube((.9*cos(a),.9*sin(a),8.2),(.4*cos(a),.4*sin(a),7.1),.025,'8d8a86',n=3)
balloon.block(0,0,7.,.9,.9,.24,'c9b48a')
balloon.tube((0,0,0),(0,0,7.),.03,'8d8a86',n=3)
skin=kit.put(balloon,'Ballon de Paris',across(20.4,232),232.,relief(across(20.4,232),232.),haze=.14,flood=.3)
skin.data.polygons.foreach_set('use_smooth',[True]*len(skin.data.polygons))


def bateau(l,w,hull):
    """The hull of a river boat, its bow towards +x."""
    b=city_parts()
    plan=((-.5,-.42),(.32,-.5),(.45,-.26),(.5,0),(.45,.26),(.32,.5),(-.5,.42))
    for z0,z1,s,m in ((-.16,.24,1.,hull),(.24,.3,1.03,'f0ebe0')):
        ring=[(x*l*s,y*w*s) for x,y in plan]
        for p,q in zip(ring,ring[1:]+ring[:1]): b.face([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],m)
        b.face([(*p,z1) for p in ring],m)
    return b


# A second excursion boat between the bridges, and barges upstream.
mouche=bateau(6.2,1.05,'f0ece2')
mouche.block(-.3,0,.52,4.9,.82,.44,saloon)
for i in range(9): mouche.block(-2.7+i*.6,0,.52,.05,.85,.45,'f0ece2')
mouche.block(-.3,0,.77,5.,.92,.06,'f7f3ea')
kit.put(mouche,'Bateau-mouche',*on(15.2,161.6),-2.44,bearing+.05)
for x,d,l,hull,house in ((-41.,164.6,5.4,'3b4248','c9b189'),(-66.,171.6,5.,'5b2f2a','e6dfd0')):
    barge=bateau(l,.92,hull)
    barge.block(-.02*l,0,.34,.56*l,.68,.16,'8a5f45')
    barge.block(-.37*l,0,.55,.16*l,.62,.5,house)
    barge.block(-.37*l,0,.62,.165*l,.63,.18,saloon)
    barge.block(-.37*l,0,.83,.19*l,.7,.05,'f0ebe0')
    kit.put(barge,'Péniche',*on(x,d),-2.44,bearing+(.03 if l>5.2 else pi-.04))


# --- Beyond the ring road: painted on the sky, like everything whose name starts with Valley ---
grid_mesh('Valley • Montrouge',40,8,lambda i,j: xyz((i/20-1)*122.,300.+3*j,relief((i/20-1)*122.,300.+3*j)-.14),
          kit._matter('8d9088',.44,.08))
# The evening sun touches the ridge above Clamart.
heights=kit.hills('Meudon',[(-31,.06),(-3,.08),(1,.16),(4,.42),(7.5,.82),(9.5,.94),(12,.8),(15,1.),(18.5,1.3),(21,1.1),(31,.8)],
                  d=315.5,foot=.428,haze=.34,spread=1.5,seed=4)
kit.hills('Vélizy',[(-31,.24),(-8,.22),(0,.36),(5,.66),(8.5,.82),(11,1.05),(14,1.38),(16.5,1.4),(18.5,1.24),(20,1.34),(24,1.62),(31,1.4)],
          d=318.8,foot=.427,haze=.58,spread=.8,seed=9)
for row,(d,share,count,tall,groups) in enumerate(((306.3,.36,34,2.9,(-20.5,-15.2,-8.8,2.2,5.,12.6,16.8,23.)),
                                                  (308.6,.48,52,3.7,(-24.,-17.6,-11.,-3.2,3.6,6.6,11.4,14.8,20.6,26.)))):
    b=city_parts()
    concrete=[kit.facade(t,.26,.24,pane=(.62,.5),frame='efeae0',lit=.34,glow=1.4) for t in ('e8dfd0','d9cdbd','cfd2d2')]
    for i in range(count):
        # Loose groups, as the estates of Malakoff, Vanves, Montrouge and Gentilly.
        u=rive.rng.choice(groups)+rive.rng.gauss(0,.55)
        h,w=tall*rive.rng.uniform(.45,1.12),rive.rng.choice((.9,1.,1.,1.8,2.6))
        x=across(u,d)
        z=relief(x,d)-.2
        ring=plot(x,d,w,.8)
        wall=rive.rng.choice(concrete)
        for p,q in zip(ring,ring[1:]): b.face([(*p,z),(*q,z),(*q,z+h),(*p,z+h)],wall)
        b.face([(*p,z+h) for p in ring],'b5b1aa')
    kit.put(b,f'banlieue {row+1}',0.,0.,0.,haze=share,paint=True)
kit.put(kit.domed(2.4,1.5,wall='white',cap='white',wings=1.5,portico=False),'Observatoire de Meudon',*heights.crest(18.4),
        haze=.26,paint=True)

# --- Avenues, then blocks in what is left between them ---
avenues=[(on(-12.3,205),on(-12.3,262),2.3),(on(12.3,205),on(12.3,262),2.3),   # La Bourdonnais, Suffren
         ((-70.,161.5),(-27.5,248.),2.7),((-70.,161.5),(-20.,206.),2.3),       # Bosquet, Rapp
         ((-29.,248.),(-43.,262.),2.3),(invalides(9.8,2.),invalides(9.8,-110.),2.1),  # La Motte-Picquet, La Tour-Maubourg
         (invalides(-9.8,2.),invalides(-9.8,-100.),2.1),                       # Constantine
         (invalides(0.,-41.),invalides(0.,-100.),2.1),
         ((-33.,290.),(-28.,307.),3.),((-44.,288.),(-24.,304.),2.3),           # Breteuil, Montparnasse
         ((-103.,190.),(-60.,262.),2.6),((-60.,262.),(-42.,307.),2.4),         # Saint-Germain, Raspail
         ((-96.,236.),(-72.,307.),2.6),((-66.,268.),(-36.,302.),2.3),          # Saint-Michel, Rennes
         (on(0.,264.),(-34.,307.),2.6),                                        # Saxe
         (on(64.,186.),(17.,264.),2.5),(on(64.,186.),(50.,307.),2.3),          # Émile-Zola, Convention
         (on(47.,216.),(34.,290.),2.2),((-8.,268.),(38.,307.),2.3),            # Commerce, Lecourbe
         ((-20.,284.),(74.,300.),2.),((96.,222.),(64.,307.),2.3)]              # Vaugirard
cells=[[on(-122.,quay_line),on(112.,quay_line),(120.,312.),(-120.,312.)]]
for p in plots: cells=carve(cells,p)
rive.avenue(viaduct,2.8,trees=False)
rive._strip(kit._walk(viaduct,2.4),-1.2,1.2,.1,roadway)
for a,b in zip(viaduct,viaduct[1:]): cells=carve(cells,lane(a,b,3.4))
for i,(a,b,w) in enumerate(avenues):
    rive.avenue([a,b],w)
    rive._strip(kit._walk([a,b],2.4),-.4*w,.4*w,.1+.004*i,roadway)
    cells=carve(cells,lane(a,b,w+.7))
greens_at=[(across(-13.6,291),291.,9.),(across(-3.4,287),287.,4.),(84.,214.,9.),(across(6.3,282),282.,5.),(across(13.4,284),284.,5.)]
for cell in cells:
    for poly in split(cell,10.4,7.):
        x,d=middle(poly)
        k=rive.size(d)
        if abs(x)>rive.lens.reach(d)+5: continue
        corner,poly=poly,inset(poly,.52*k)
        if not poly or area(poly)<6*k*k:
            if area(corner)>3*k*k: rive.tree(x,d,rive.rng.uniform(.6,.85)*k)
            continue
        look=style(d)
        if rive.rng.random()<.05 or any(hypot(x-a,d-c)<r for a,c,r in greens_at):
            garden(poly)
        elif x>18 and rive.rng.random()<.2:
            # Post-war slabs among the older blocks of the 15th.
            terrace(poly,look,(7,8))
        else:
            terrace(poly,look)
rive.fill(walls=(),roofs=(),where=lambda x,d: False,lamps=0,trees=('66802f','869a3c','5a7030','9fab45'),paving='8f867e',glow=2.)
rive.stats()

# Lamps at the foot of the École Militaire.
for slot in school.material_slots:
    slot.material=kit._veiled('slate' if slot.material.name.startswith('Tin') else slot.material,.05,.5,.08,5.)

# Leave out the sides of the houses of Passy that turn away from every position of the camera.
# Lit windows stay, their light falls on the houses opposite.
for name in ('Dormers, casements and cast iron','Distant rooftops • Passy'):
    ob=sc.objects[name]
    faces=ob.data.polygons
    spin=np.array(ob.rotation_euler.to_matrix())
    normal,center=(np.empty(3*len(faces),np.float32) for _ in range(2))
    faces.foreach_get('normal',normal)
    faces.foreach_get('center',center)
    normal=normal.reshape(-1,3)@spin.T
    center=center.reshape(-1,3)@spin.T+np.array(ob.location)
    glows=np.array([(bs:=m.node_tree.nodes['Principled BSDF']).inputs['Emission Strength'].default_value>0 or
                    bs.inputs['Emission Color'].is_linked for m in ob.data.materials])
    index=np.empty(len(faces),np.int32)
    faces.foreach_get('material_index',index)
    keep=glows[index]
    for eye in eyes: keep|=((np.array(eye)-center)*normal).sum(1)>0
    shape=bmesh.new()
    shape.from_mesh(ob.data)
    shape.faces.ensure_lookup_table()
    bmesh.ops.delete(shape,geom=[shape.faces[i] for i in np.flatnonzero(~keep)],context='FACES')
    shape.to_mesh(ob.data)
    shape.free()
