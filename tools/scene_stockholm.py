"""Skeppsbron, Gamla Stan. The German Church and an archipelago steamer."""

from random import Random
from hillside import aim_camera, color, key, moments, sc

# Look over the steamship's upper deck and the roofs of Stadsholmen, west along
# Riddarfjärden. The long lens holds the waterline and Tyska kyrkan in one portrait crop.
distance = 258
angle = 13.5
aim_camera(xyz(0,-distance*cos(angle*pi/180),3.65+distance*sin(angle*pi/180)),angle,480)
import backdrop as bd

surface('Vasa gold','ffbf42',.26,.67,glow=.28)
surface('Oxidised copper','527868',.43,.49,('223f38',(5,6,.81),.009))
surface('Copper edge','7b9b80',.35,.56,('34574b',(3,4,.62),.006))
surface('Copper shadow','213632',.41,.24)
surface('Swedish blue','004c94',.66,glow=.059)
surface('Swedish gold','ffc620',.62,glow=.23)
surface('Lamp glass','ffae4d',.3,glow=8.8)
surface('Quay lantern','ff931c',.29,glow=61)
for glass,light,shade,strength in [('Cafe','ffa332','b15a1a',4.34),
                                   ('Hearth','ffac42','89451a',2.26),
                                   ('Curtain','926f54','473735',.57)]:
    nt=surface(glass,light,.23,.21,(shade,(4.4,4.3,1.22),.002),glow=strength).node_tree
    bs=nt.nodes['Principled BSDF']
    nt.links.new(bs.inputs['Base Color'].links[0].from_socket,bs.inputs['Emission Color'])
surface('Dormant','51483e',.36,.13)
surface('Nordic glass','2d434e',.21,.46)
surface('Belfry','161d24',.48)
surface('Tower lamp','6b4426',.39,.16,glow=.91)
surface('Wrought iron','282a2c',.36,.55)
surface('Lime','eccfa2',texture=('bc936f',(4,6,3),.009))
surface('Plaster','fce5bd',texture=('ddbf9b',(2,3,1),.007))
surface('Soot','303238',.55,.13,('171d20',(6,4,1),.009))
surface('Smoked slate','464e57',.543,.35,('242d38',(5,3,1),.009))
surface('Terracotta','d06f43',.62,texture=('91432f',(4,5,2.6),.013))
surface('Clay pantile','c5643e',.674,texture=('92442f',(7,4,5),.01))
surface('Flashing','626566',.41,.53)
surface('Tar','181e25',.52)
surface('Ivory enamel','fff8e8',.31,.08)
surface('Weather deck','d8d5bf',.54,texture=('acb4a9',(9,3,7),.005))
surface('Mahogany','764431',.36,texture=('422918',(1,9,6),.003))
surface('Lamplit cabin','9e5720',.32,.19,glow=1.61)
surface('Saloon lantern','ff9d24',.32,glow=8.9)
surface('Vermilion','d83c28',.31,.08)
surface('Spar varnish','bc7443',.37,texture=('704127',(1,9,11),.003))
surface('Light oak','dfa768',.43,texture=('926344',(1.3,14,15),.004))


# Keep the brassware, cornices, handrails and masonry in indexed meshes.
# The principal solids are ordinary bevelled objects in the depth pass.
class Fittings:
    def __init__(self):
        self.vertices=[]
        self.faces=[]
        self.tones={}
        self.indices=[]

    def append(self,points,faces,tone):
        offset=len(self.vertices)
        self.vertices.extend(points)
        idx=self.tones.setdefault(tone,len(self.tones))
        for face in faces:
            self.faces.append(tuple(offset+i for i in face))
            self.indices.append(idx)

    def prism(self,base,delta,tone):
        n=len(base)
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        self.append(base+[v+delta for v in base],faces,tone)

    def tube(self,start,end,r,tone,tip=None,n=6):
        axis=end-start
        if axis.length<1e-5: return
        axis.normalize()
        tangent=axis.orthogonal().normalized()
        across=axis.cross(tangent)
        circle=[tangent*cos(i*2*pi/n)+across*sin(i*2*pi/n) for i in range(n)]
        points=[start+v*r for v in circle]+[end+v*(r if tip is None else tip) for v in circle]
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        self.append(points,faces,tone)

    def flush(self,label):
        if self.vertices:
            mesh(label,self.vertices,self.faces,list(self.tones),indices=self.indices)
            self.__init__()


detail=Fittings()
panes=Batch([glazing])


class Frame:
    """Horizontal axes of a facade or deck. The front faces local negative Y."""
    def __init__(self,origin,angle):
        self.origin=origin
        self.angle=angle
        self.x=xyz(cos(angle),sin(angle),0)
        self.y=xyz(-sin(angle),cos(angle),0)

    def __call__(self,x,y,z):
        return self.origin+self.x*x+self.y*y+up*z

    def offset(self,x,y,z,angle=0):
        return Frame(self(x,y,z),self.angle+angle)

    def mass(self,x,y,z,w,d,h,tone,bevel=.012):
        return box(self(x,y,z),(w,d,h),tone,bevel,self.angle-yaw)

    def trim(self,x,y,z,w,d,h,tone):
        u=self.x*(w*.5)
        v=self.y*(d*.5)
        p=self(x,y,z-h*.5)
        detail.prism([p-u-v,p+u-v,p+u+v,p-u+v],up*h,tone)

    def relief(self,outline,y,depth,tone):
        detail.prism([self(x,y,z) for x,z in outline],-self.y*depth,tone)

    def line(self,a,b,r,tone,tip=None,n=6):
        detail.tube(self(*a),self(*b),r,tone,tip,n)


def arch(f,x,y,z,width,h,depth,tone,rise=None):
    rise=rise or width/2
    outline=[(x-width/2,z),(x+width/2,z)]
    for i in range(13):
        a=pi*i/12
        outline.append((x+width/2*cos(a),z+h-rise+rise*sin(a)))
    f.relief(outline,y,depth,tone)


def flag(p,height,width,phase,fine=2,finial=True):
    """The hoist is five units to the vertical bar on a 16 by 10 field."""
    rod(p,p+up*height,.019,'Limestone',.013,12 if finial else 5)
    if finial:
        ball(p+up*(height+.031),(.039,)*3,'Vasa gold')
    root=p+up*(height-.08)
    nx,ny=16*fine,10*fine
    def silk(i,j):
        t,v=i/nx,j/ny
        wave=sin(t*7.4+phase-.97*v)+.28*sin(t*15.4+phase)
        return root+xyz(.914*t+.031*wave*t,.165*wave*t,-.625*(1-v)-t*(.25+.083*wave))*width
    banner=grid_mesh('Svenska flaggan',nx,ny,silk,['Swedish blue','Swedish gold'])
    banner['breeze'] = 1.0
    for face in banner.data.polygons:
        i,j=(k//fine for k in divmod(face.index,ny))
        face.material_index=int(5<=i<7 or 4<=j<6)
    for v in [0,ny]:
        detail.tube(silk(0,v),silk(1,v),.014,'Vasa gold')


def taper(f,z,h,r,end,tone,n=8):
    vs=[f(rad*cos(a),rad*sin(a),height)
        for rad,height in [(r,z),(end,z+h)] for a in [(i+.5)*2*pi/n for i in range(n)]]
    fs=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    fs.extend((tuple(reversed(range(n))),tuple(range(n,2*n))))
    return mesh('Tapered roof',vs,fs,tone)


def gilded_cross(f,z,height):
    rod(f(0,0,z),f(0,0,z+height),.024,'Vasa gold',.018)
    rod(f(-.17,0,z+height*.76),f(.17,0,z+height*.76),.023,'Vasa gold')
    ball(f(0,0,z+.066),(.059,)*3,'Vasa gold')


def german_church():
    f=Frame(xyz(-.14,7.17,0),-.523)
    group('09  •  Tyska kyrkan')
    f.mass(0,0,3.16,1.50,1.50,6.32,'Clinker',.014)
    f.mass(0,0,6.56,1.563,1.563,.49,'Oxidised copper')
    taper(f,6.76,1.53,.943,.349,'Oxidised copper')
    taper(f,8.28,.64,.294,.294,'Belfry')
    tip=11.492
    taper(f,8.96,tip-8.96,.421,.047,'Oxidised copper')
    group('10  •  Brick campanile')
    palette=['a65c40','be7352','b46c50','ae6143','bc6846']
    bricks=Random(1017)
    for i in range(4):
        g=f.offset(0,0,0,i*pi/2)
        for row in range(27):
            for j in range(9):
                x=-.75+j*.181-.091*(row%2)
                left,right=max(-.747,x),min(.747,x+.176)
                if right>left:
                    g.trim((left+right)/2,-.753,4.30+row*.074,right-left,
                           .018,.069,bricks.choice(palette))
        for side in [-1,1]:
            g.trim(side*.686,-.772,5.357,.103,.052,1.77,'Clinker')
            for z in [4.83,6.03,6.22]:
                g.trim(side*.686,-.793,z,.151,.071,.044,'Lime')
        # Tall paired lancets and individual timber slats in the louvres.
        for x in [-.121,.121]:
            for w,h,v,tone in [(.285,.98,.775,'Lime'),(.242,.937,.801,'Oxide'),
                               (.186,.881,.824,'Belfry')]:
                g.relief([(x-w/2,4.927),(x+w/2,4.927),(x+w/2,4.927+h-.134),
                          (x,4.927+h),(x-w/2,4.927+h-.134)],-.748,v-.748,tone)
            for k in range(11):
                g.trim(x,-.834,4.982+k*.064,.182,.019,.015,'Copper shadow')
        g.trim(0,-.778,4.90,.625,.145,.072,'Lime')
        for k in range(13):
            g.trim((k-6)*.118,-.793,6.188,.051,.057,.089,'Lime')
        # Clock and steep pediment on each face of the copper stage.
        g.relief([(-.466,6.381),(.466,6.381),(.466,6.80),(0,7.269),(-.466,6.80)],
                 -.62,.224,'Copper shadow')
        for side in [-1,1]:
            g.line((side*.52,-.867,6.748),(0,-.867,7.30),.04,'Copper edge')
            g.trim(side*.371,-.856,6.63,.045,.06,.536,'Copper edge')
        for r,v,tone in [(.232,.889,'Copper edge'),(.204,.91,'Vasa gold'),(.18,.923,'Belfry')]:
            rod(g(0,-.84,6.727),g(0,-v,6.727),r,tone,n=32)
        for k in range(12):
            a=k*pi/6
            g.line((.131*cos(a),-.928,6.727+.131*sin(a)),
                   (.164*cos(a),-.928,6.727+.164*sin(a)),.009,'Vasa gold')
        for x,h in [(-.084,.062),(.067,.127)]:
            g.line((0,-.946,6.727),(x,-.946,6.727+h),.014,'Vasa gold')
        ball(g(0,-.958,6.727),(.024,)*3,'Vasa gold')
        # Slender corner turrets with their own lantern and gilded finial.
        corner=g.offset(.628,.628,0)
        corner.mass(0,0,6.69,.319,.319,.589,'Oxidised copper')
        for j in range(4):
            side=corner.offset(0,0,0,j*pi/2)
            arch(side,0,-.16,6.483,.166,.376,.019,'Belfry')
            side.trim(0,-.195,6.616,.021,.036,.327,'Copper edge')
        taper(corner,6.958,.301,.309,.126,'Oxidised copper',4)
        taper(corner,7.252,.894,.152,.022,'Copper edge')
        gilded_cross(corner,8.125,.319)
    for z,w,h,tone in [(4.767,1.58,.08,'Lime'),(6.26,1.623,.068,'Lime'),
                       (6.316,1.694,.061,'Copper edge'),(6.382,1.728,.071,'Copper shadow')]:
        f.mass(0,0,z,w,w,h,tone,.009)
    for z,r,h in [(8.189,.436,.1),(8.274,.396,.064),(8.85,.457,.081),(8.938,.422,.036)]:
        taper(f,z,h,r,r,'Copper edge')
    for i in range(8):
        a=(i+.5)*pi/4
        for z,r,top,end in [(6.755,.941,8.22,.38),(8.308,.336,8.896,.33),(8.944,.423,tip,.047)]:
            f.line((r*cos(a),r*sin(a),z),(end*cos(a),end*sin(a),top),.017,'Copper edge',.011)
        f.line((.354*cos(a),.354*sin(a),8.274),(.354*cos(a),.354*sin(a),8.905),
               .038,'Copper edge')
        if i%2:
            taper(f.offset(.345*cos(a),.345*sin(a),0),8.917,.247,.044,.006,'Vasa gold')
    for j in range(4):
        g=f.offset(0,0,0,j*pi/2)
        arch(g,0,-.366,9.092,.117,.21,.019,'Copper shadow')
        arch(g,0,-.271,9.734,.066,.136,.017,'Belfry')
        for side in [-1,1]:
            g.line((side*.092,-.406,9.242),(0,-.381,9.377),.012,'Copper edge')
    for i in range(8):
        g=f.offset(0,0,0,i*pi/4)
        arch(g,0,-.289,8.411,.165,.311,.021,'Copper shadow')
        arch(g,0,-.313,8.439,.105,.246,.011,'Tower lamp')
        g.trim(0,-.327,8.555,.016,.026,.218,'Copper shadow')
    gilded_cross(f,tip-.053,.594)
    # Uplights set into the belfry cornice graze the brickwork at blue hour.
    for a in [0,pi/2]:
        g=f.offset(0,0,0,a)
        lamp('Bell tower',g(0,-1.483,5.053),8.8,.82,'ffc887',g(0,-.684,5.94))
        lamp('Clock',g(0,-1.519,6.84),3.22,.58,'ffc184',g(0,-.635,7.331))
    lamp('Spire',f(0,-1.472,9.339),8.17,.89,'ffe2aa',f(0,0,10.36))
    detail.flush('Brickwork and copper')
    # The nave runs uphill between the rear courtyards. Its roof is only
    # glimpsed from the water, but the whole chapel is visible from above.
    group('11  •  Church nave')
    nave=f.offset(1.493,3.041,0,pi/2)
    nave.mass(0,1.493,1.468,4.821,2.986,2.936,'Clinker')
    long_roof(nave,4.82,2.986,2.936,1.162,'gable','Oxidised copper')
    for face in [nave,nave.offset(0,2.986,0,pi)]:
        for z in [.347,2.778,2.907]:
            face.trim(0,0,z,4.849,.194,.092,'Lime')
        for i in range(6):
            x=(i-2.5)*.913
            face.trim(x,-.093,1.35,.146,.251,2.647,'Clinker')
            face.trim(x,-.101,2.636,.184,.294,.083,'Lime')
        for i in range(5):
            x=(i-2)*.913
            arch(face,x,-.015,.831,.619,1.717,.041,'Lime')
            arch(face,x,-.061,.89,.534,1.581,.044,'Nordic glass')
            for dx in [-.093,.093]:
                face.trim(x+dx,-.118,1.601,.03,.044,1.434,'Dressed stone')
            face.trim(x,-.123,2.158,.552,.047,.036,'Dressed stone')
    detail.flush('Buttresses and tracery')


def rounded_deck(left,right,beam,bow,stern):
    outline=[]
    for x,y,r,a in [(right-stern,stern-beam,stern,-1),(right-stern,beam-stern,stern,0),
                    (left+bow,beam-bow,bow,1),(left+bow,bow-beam,bow,2)]:
        for j in range(9):
            angle=(a+j/8)*pi/2
            outline.append((x+r*cos(angle),y+r*sin(angle),0))
    return outline


def life_ring(f,x,y,z,r):
    for i in range(32):
        def point(j):
            return f(x+r*cos(j*pi/16),y,z+r*sin(j*pi/16))
        detail.tube(point(i),point(i+1),r*.234,'Ivory enamel' if i%8==2 else 'Vermilion',n=8)


def intervals(outline,pitch):
    """Evenly spaced fittings down the straight sections and around both ends."""
    for start,stop in zip(outline,outline[1:]+outline[:1]):
        a,b=Vector(start),Vector(stop)
        count=max(1,round((b-a).length/pitch))
        for j in range(count):
            yield a.lerp(b,j/count),a.lerp(b,(j+1)/count)


def upper_deck(f,cabin):
    # The aft lounge wraps around the curved stern. Use pairs of small frames
    # around the corners and wider uninterrupted panes across the wheelhouse.
    windows=[cabin[i] for i in [0,2,4,6,8,9,11,13,15,17,18,22,26,27,31,35]]
    glass=Batch([glazing])
    for a,b in intervals(windows,.349):
        x,y,_=a
        u,v,_=b
        frame='Ivory enamel' if x<-1.69 else 'Mahogany'
        f.line((x,y,1.352),(x,y,1.906),.024,frame,n=8)
        f.line((x,y,1.789),(u,v,1.789),.017,frame)
        glass.face([f(x,y,1.382),f(u,v,1.382),f(u,v,1.908),f(x,y,1.908)],0)
        if len(glass.vs)>=128:
            glass.flush('Panoramic glazing')
    glass.flush('Panoramic glazing')
    group('10  •  Wheelhouse and promenade')
    rim=rounded_deck(-3.29,3.757,.871,.181,.748)
    stanchions=[rim[i] for i in (0,3,6,8,9,11,14,17,18,22,26,27,31,35)]
    for a,b in intervals(stanchions,.391):
        x,y,_=a
        u,v,_=b
        f.line((x,y,1.164),(x,y,1.924),.013,'Ivory enamel')
        f.line((x,y,2.038),(x,y,2.283),.012,'Wrought iron')
        for z,tone in [(1.249,'Ivory enamel'),(1.357,'Ivory enamel'),(1.489,'Spar varnish'),
                       (2.147,'Wrought iron'),(2.277,'Mahogany')]:
            f.line((x,y,z),(u,v,z),.012,tone)
    # A low skylight and flared ventilators either side of the companionway.
    f.mass(1.734,0,2.12,1.243,.687,.143,'Ivory enamel')
    f.trim(1.734,0,2.198,1.167,.617,.04,'Spar varnish')
    for i in range(5):
        for sign in [-1,1]:
            f.trim(1.734+(i-2)*.224,.146*sign,2.22,.196,.253,.019,'Nordic glass')
    f.mass(-1.394,0,2.139,.653,.639,.195,'Ivory enamel')
    f.mass(-1.394,0,2.248,.731,.694,.037,'Light oak')
    for y in [-.423,.423]:
        f.line((-.571,y,2.042),(-.571,y,2.387),.055,'Ivory enamel',n=12)
        f.line((-.547,y,2.366),(-.705,y,2.411),.067,'Ivory enamel',.111,n=12)
        f.line((-.695,y,2.411),(-.712,y,2.414),.082,'Vermilion',n=12)
        for x in [2.707,-2.18]:
            f.trim(x,y,2.163,.503,.186,.041,'Spar varnish')
            for dx in [-.18,.18]:
                f.trim(x+dx,y,2.103,.043,.159,.127,'Wrought iron')


def steamer():
    # Both passenger decks sit inside a flared hull with a gently raised stem.
    f=quay.offset(1.35,-1.29,sea-quay.origin.z)
    def shell(outline,z0,z1,tone,start=1,end=1):
        points=[f(x*scale,y*scale,z+h) for z,scale in [(z0,start),(z1,end)] for x,y,h in outline]
        n=len(outline)
        faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        faces.extend([tuple(reversed(range(n))),tuple(range(n,2*n))])
        ob=mesh('Steam launch',points,faces,tone,True)
        for cap in ob.data.polygons[-2:]:
            cap.use_smooth=False
    def section(i,side):
        t=i/32
        beam=.933*sin(pi/2*min(1,t/.317))**.81*sqrt(max(0,1-(max(0,t-.846)/.154)**2))
        return 8.77*(t-.5),side*beam,.148*(1-t)**5+.036*t**8
    hull=[section(i,-1) for i in range(32)]+[section(i,1) for i in range(32,0,-1)]
    lounge=rounded_deck(-2.69,3.884,.788,.224,.685)
    promenade=rounded_deck(-3.352,3.821,.935,.239,.811)
    saloon=rounded_deck(-3.196,3.627,.706,.234,.642)
    group('09  •  Archipelago steamer')
    shell(hull,-.36,.087,'Oxide',.87,.981)
    shell(hull,.074,.442,'Ivory enamel',.979,1)
    shell(lounge,.43,1.08,'Ivory enamel')
    shell(promenade,1.072,1.163,'Ivory enamel')
    shell(saloon,1.149,1.353,'Ivory enamel')
    shell(promenade,1.927,2.027,'Ivory enamel')
    # Aft funnel with a half-band of red enamel and a raked cap.
    for bottom,top,r,tone in [(2.016,2.16,.326,'Tar'),(2.16,2.769,.268,'Soot'),
                              (2.769,3.173,.269,'Vermilion'),(3.173,3.584,.268,'Soot'),
                              (3.57,3.664,.303,'Tar')]:
        rod(f(.207+.091*bottom,0,bottom),f(.207+.091*top,0,top),r,tone,n=32)
    upper_deck(f,saloon)
    for h,r,tone in [(2.168,.276,'Brass'),(2.741,.279,'Tar'),(3.165,.279,'Tar'),(3.542,.284,'Brass')]:
        f.line((.207+.091*h,0,h),(.207+.091*h,0,h+.03),r,tone,n=32)
    f.line((.14,0,2.028),(.289,0,3.423),.033,'Brass',n=10)
    f.line((.288,0,3.413),(.298,0,3.54),.053,'Brass',n=10)
    for bottom,top,start,end,tone in [(.094,.134,.985,.992,'Tar'),(.345,.398,1.004,1.006,'Tar'),
                                      (.436,.482,1.007,1.007,'Spar varnish')]:
        shell(hull,bottom,top,tone,start,end)
    shell(promenade,1.164,1.187,'Spar varnish')
    shell(promenade,1.90,1.951,'Light oak',1.011,1.011)
    shell(promenade,2.028,2.043,'Weather deck')
    shell(saloon,1.354,1.394,'Spar varnish')
    # The darker forward wheelhouse is separated from the glowing teak saloon.
    f.mass(-2.364,0,1.621,1.605,1.25,.596,'Nordic glass')
    f.mass(.337,0,1.658,3.814,.526,.557,'Lamplit cabin')
    f.mass(2.55,0,1.663,.597,.461,.56,'Mahogany')
    f.mass(-2.89,0,.775,.429,1.061,.582,'Lamplit cabin')
    for i in range(5):
        f.trim(-3.116,(i-2)*.248,.772,.062,.043,.615,'Ivory enamel')
    def port(f,side,i):
        glow=('Lamplit cabin','Hearth','Nordic glass','Lamplit cabin','Curtain')[i%5]
        f.trim(0,0,.794,.177,.046,.299,'Mahogany')
        f.trim(0,side*.026,.794,.124,.019,.247,glow)
        f.trim(0,side*.035,.866,.126,.012,.019,'Brass')
    for side in [-1,1]:
        # Brass framed ports in the main deck bulwark.
        for i in range(18):
            port(f.offset(-2.394+i*.315,side*.794,0),side,i)
        for i in range(4):
            a=(i+.5)*pi/8
            port(f.offset(3.199+.691*sin(a),side*(.103+.691*cos(a)),0,-side*a),side,i+2)
        for x in [-3.101,-2.882,-2.676]:
            f.trim(x,side*.547,.772,.035,.049,.615,'Ivory enamel')
        for x in [-1.647,-.932]:
            f.trim(x,.913*side,1.348,.417,.04,.413,'Ivory enamel')
            life_ring(f,x,.956*side,1.371,.158)
        for x in [-1.1,.25,1.6,2.88]:
            f.trim(x,.422*side,1.489,.429,.209,.186,'Oxide')
            f.trim(x,.481*side,1.823,.172,.138,.097,'Saloon lantern')
            f.trim(x,.487*side,1.877,.223,.152,.032,'Mahogany')
        # Open bow and stern rails. A shallow sheer follows the rising foredeck.
        for start,end in [(2,7),(28,31)]:
            for i in range(start*2,end*2+1):
                x,y,h=section(i/2,side)
                f.line((x,y,h+.475),(x,y,h+.835),.013,'Ivory enamel')
                if i>start*2:
                    for level in [.597,.704,.835]:
                        f.line((prev[0],prev[1],prev[2]+level),(x,y,h+level),.013,
                               'Spar varnish' if level>.8 else 'Ivory enamel')
                prev=x,y,h
        for x in [-3.195,-2.743,2.928,3.303]:
            f.trim(x,side*.535,.765,.048,.044,.606,'Ivory enamel')
        f.line((.516,0,3.508),(-.41,side*.811,2.047),.008,'Wrought iron')
        f.line((.516,0,3.508),(1.473,side*.811,2.047),.008,'Wrought iron')
        # Small mooring bitts and fairleads forward of the wheelhouse.
        f.line((-3.571,.342*side,.499),(-3.571,.342*side,.662),.046,'Wrought iron',n=10)
        f.line((-3.571,.342*side,.639),(-3.571,.342*side,.673),.059,'Brass',n=10)
        f.line((-3.887,.258*side,.427),(-3.942,.321*side,.427),.038,'Tar',n=10)
    for x in [-.56,.89,2.32]:
        lamp('Saloon',f(x,-.471,1.791),3.87,.225,'ffab43')
    for x in [-3.067,-.81,1.45,3.19]:
        p=f(x,-.889,1.891)
        detail.tube(p-up*.069,p,.041,'Lamp glass')
        lamp('Deck lamp',p-up*.089,1.21,.111,'ffbe78')
    for x in [-2.042,-.207,1.615,2.914]:
        f.trim(x,-.871,1.067,.121,.071,.028,'Lamp glass')
        lamp('Gangway',f(x,-.996,1.043),.351,.361,'ffc682',f(x,-.703,.351))
    f.line((-2.481,0,2.049),(-2.481,0,3.98),.031,'Spar varnish',.016)
    f.line((-2.481,0,3.84),(-4.316,0,.682),.009,'Tar')
    f.line((-2.481,-.434,3.107),(-2.481,.434,3.107),.024,'Ivory enamel')
    ball(f(-2.481,0,3.998),(.044,.044,.052),'Lamp glass')
    f.line((-4.159,0,.583),(-4.159,0,.988),.027,'Ivory enamel')
    f.line((-4.159,0,.988),(-4.419,0,.844),.021,'Ivory enamel')
    # Mooring lines to the iron bollards set in the granite coping.
    for x,y,s in [(-3.571,.342,-2.81),(3.797,.441,6.213)]:
        a,b=f(x,y,.621),quay(s,.026,.181)
        prev=a
        for i in range(1,15):
            t=i/14
            q=a.lerp(b,t)-up*(.769*t*(1-t))
            detail.tube(prev,q,.017,'Hemp')
            prev=q
    flag(f(4.095,0,.477),1.815,1.033,.94)
    detail.flush('Steamer brightwork')


# Distinct lime renders, with warm undertones beneath the afternoon light.
for finish,bright,dark in [
        ('Falun','bc4934','99412f'),('Coral','df7753','b6583f'),
        ('Saffron','f4b62e','d48c22'),('Wheat','ecc27d','c59455'),
        ('Custard','f6d09a','d6a660'),('Porcelain','f6e9d8','d5c5a9'),
        ('Venetian','ca5b3d','a03c2b'),('Putty','d1bea9','aa866c'),
        ('Sunset','de924c','b0733e'),('Peach','e59f79','bb7855')]:
    surface(finish,bright,.74,texture=(dark,(2.1,1.7,3.4),.007))
surface('Tin rib','535a5c',.31,.5)
surface('Leaded glass','34393b',.27,.31)
surface('Painted sash','7b563b',.57)
surface('Salmon trim','e4a06b',.62,texture=('ba7751',(5,5,6),.008))
surface('Dressed stone','dcc3a0',.66,texture=('ac8863',(5,2,3),.013))
surface('Black roof','3c4249',.521,.32,('262931',(3.1,2,2),.006))
surface('Bottle','254638',.4,.21)
surface('Drawn linen','ca935b',.54,glow=.18)
surface('Sash molding','8e6b54',.48)


def pane(f,x,y,z,w,h):
    panes.face([f(x+u*w/2,y,z+v*h/2) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],0)


def sash(f,x,z,w,h,glow,frame,lintel=0):
    # Narrow projecting sills, a dark reveal and a three-light painted casement.
    f.trim(x,-.013,z,w+.083,.047,h+.071,frame)
    f.trim(x,-.044,z,w,.032,h,'Leaded glass')
    f.trim(x,-.063,z,w-.047,.011,h-.045,glow)
    bar='Wrought iron' if frame=='Salmon trim' else 'Painted sash'
    drape=round(x*1981+z*347)%7
    if drape<4:
        for sign in [-1,1]:
            f.trim(x+sign*w*.348,-.071,z,w*.116,.006,h-.074,'Drawn linen')
    if drape==5:
        f.trim(x,-.071,z+h*.364,w-.056,.006,h*.166,'Drawn linen')
    pane(f,x,-.077,z,w-.039,h-.039)
    f.trim(x,-.092,z,.022,.039,h,bar)
    for v in [-.157,.184]:
        f.trim(x,-.091,z+h*v,w,.034,.019,bar)
    f.trim(x,-.054,z-h/2-.038,w+.146,.173,.054,frame)
    if lintel:
        top=z+h/2+.049
        f.trim(x,-.051,top,w+.154,.136,.066,frame)
        if lintel==2:
            for side in [-1,1]:
                f.line((x+side*(w/2+.103),-.105,top+.036),(x,-.105,top+.153),.03,frame)
            f.relief([(x-w/2-.051,top+.026),(x+w/2+.051,top+.026),(x,top+.142)],
                     -.004,.072,'Dressed stone')
        else:
            f.trim(x,-.081,top+.026,.092,.046,.089,'Lime')


def storefront(f,x,space,h,door,round_top,glow):
    w=min(space*.73,.722)
    foot=.036 if door else .178
    head=h-.137
    for k,(width,tone) in enumerate([(w+.115,'Dressed stone'),(w,'Wrought iron'),
                                    (w-.094,'Hearth' if door else glow)]):
        top=head-.044*k
        if round_top:
            arch(f,x,-.076-k*.029,foot,width,top-foot,.035,tone)
        else:
            f.trim(x,-.091-k*.029,(top+foot)*.5,width,.037,top-foot,tone)
    transom=head-(w*.5 if round_top else .298)
    if round_top:
        for i in range(1,6):
            a=i*pi/6
            f.line((x,-.182,transom),(x+(w-.078)*.5*cos(a),-.182,transom+(w-.075)*.5*sin(a)),
                   .013,'Wrought iron')
        f.trim(x,-.152,head,.103,.131,.134,'Lime')
    else:
        f.trim(x,-.144,head+.023,w+.191,.159,.051,'Plaster')
    pane(f,x,-.171,.5*(transom+foot),w-.046,transom-foot)
    f.trim(x,-.174,transom,w,.053,.044,'Wrought iron')
    f.trim(x,-.174,(head+foot)*.5,.027,.039,head-foot-.087,'Wrought iron')
    f.trim(x,-.167,foot+.086,w,.069,.159,'Spar varnish' if door else 'Wrought iron')
    if door:
        paint='Bottle' if x<.05 else 'Painted sash'
        for side in [-1,1]:
            f.trim(x+side*w*.196,-.187,foot+.293,w*.31,.052,.413,paint)
            f.trim(x+side*w*.197,-.215,foot+.293,w*.231,.03,.324,paint)
        f.trim(x+w*.083,-.222,foot+.476,.032,.054,.106,'Brass')
        f.trim(x,-.188,.022,w+.174,.37,.057,'Sandstone')
    else:
        f.trim(x,-.196,foot+.041,w+.137,.246,.074,'Dressed stone')
        f.trim(x,-.177,foot+.51,.93*w,.044,.021,'Painted sash')
        # Low silhouettes of bottles and stoneware behind the shop glass.
        for k in [-2,-1,1,2]:
            y=foot+.182
            dh=.04*(1+round(x*31+k*7)%3)
            f.trim(x+.138*w*k,-.169,y+dh*.5,.062,.007,dh,'Sash molding')


def long_roof(f,w,depth,h,rise,roof,mat):
    # Tin sheets folded over a mansard or a simpler saddle roof. A narrow
    # standing seam catches the last light without striping the entire roof.
    profile=[(-.126,h+.023)]
    if roof=='mansard':
        profile.append((depth*.161,h+rise*.765))
    profile.append((depth/2,h+rise))
    profile.extend((depth-v,z) for v,z in reversed(profile[:-1]))
    for y0,y1 in zip(profile,profile[1:]):
        a,z0=y0
        b,z1=y1
        tilt=atan2(z1-z0,b-a)
        distance=sqrt((b-a)**2+(z1-z0)**2)
        panel=f.mass(0,(a+b)/2,(z0+z1)/2,w+.088,distance+.052,.086,mat)
        panel.rotation_euler.x=tilt
        clay=mat=='Terracotta'
        n=round(w/(.153 if clay else .217))
        if a<depth/2:
            for i in range(n):
                x=w*((i+.5)/n-.5)
                f.line((x,a-.044*sin(tilt),z0+.044*cos(tilt)),
                       (x,b-.044*sin(tilt),z1+.044*cos(tilt)),
                       .026 if clay else .012,'Clay pantile' if clay else 'Tin rib')
            if clay:
                rows=round(distance/.163)
                for k in range(1,rows):
                    y=a+(b-a)*k/rows-.043*sin(tilt)
                    z=z0+(z1-z0)*k/rows+.043*cos(tilt)
                    f.line((-w/2,y,z),(w/2,y,z),.014,'Clay pantile')
            if a<0 and mat in ('Black roof','Smoked slate'):
                # Shallow snow rail on the steepest side of the folded sheets.
                for k in range(6):
                    x=w*(k/5-.5)*.94
                    f.line((x,-.112,h+.039),(x,-.213,h+.17),.012,'Soot')
                for i in range(2):
                    y,z=-.213+.052*i,h+.17-.064*i
                    f.line((-w*.47,y,z),(w*.47,y,z),.013,'Tin rib')
    for sign in [-1,1]:
        edge=f.offset(sign*w/2,0,0,pi/2)
        edge.relief([(0,h-.041),(depth,h-.041)]+list(reversed(profile)),.026,.052,mat)
    f.line((-w*.5,-.151,h-.019),(w*.5,-.151,h-.019),.041,'Tar')
    f.line((-w*.5,depth/2,h+rise+.03),(w*.5,depth/2,h+rise+.03),.056,mat)


def dutch_roof(f,w,depth,h,rise,wall,frame,mat,narrow):
    # Raised scrollwork gable in front of the transverse ridge.
    for side in [-1,1]:
        a=atan2(rise*.774,w/2)
        roof=f.mass(side*w/4,depth*.5,h+.387*rise,w*.5/cos(a),depth,.078,mat)
        roof.rotation_euler.y=side*a
    f.relief([(-w/2,h),(w/2,h),(0,h+rise*.772)],depth,.992*depth,mat)
    edge=[(1,0),(1,.153),(.924,.172),(.79,.193),(.678,.24),(.59,.32),(.525,.437),
          (.505,.503),(.536,.52),(.535,.553),(.456,.574),(.456,.817)]
    if narrow:
        edge=[(1,0),(1,.102),(.83,.125),(.733,.188),(.642,.282),(.603,.397),
              (.7,.403),(.702,.455),(.52,.466),(.343,.777)]
    crown=[(.532*cos(j*pi/16),.822+.178*sin(j*pi/16)) for j in range(17)]
    if narrow: crown=[(.383,.784),(.317,.863),(.177,.943),(0,1),(-.177,.943),(-.317,.863),(-.383,.784)]
    profile=[(u*w*.5,v*rise+h) for u,v in edge+crown+[(-x,y) for x,y in reversed(edge)]]
    f.relief(profile,.091,.183,wall)
    for p,q in zip(profile,profile[1:]):
        f.line((p[0],-.107,p[1]),(q[0],-.107,q[1]),.027,frame)
    for t,k in [(.172,.942),(.547,.582),(.827,.588)]:
        if not narrow:
            f.trim(0,-.123,h+t*rise,w*k,.163,.057,frame)
    for side in [-1,1]:
        f.trim(side*(w*.5-.063),-.055,h-.017,.169,.157,.118,frame)
        if not narrow:
            sash(f.offset(0,-.103,0),.137*w*side,h+rise*.357,.288,.521,'Dormant',frame)
    if narrow:
        arch(f,0,-.103,h+.423,w*.172,rise*.318,.026,'Dormant')
        f.trim(0,-.131,h+.381,w*.437,.116,.069,'Plaster')
        f.trim(0,-.149,h+.686,.022,.024,.553,frame)
        f.trim(0,-.149,h+.734,w*.17,.024,.021,frame)
    else:
        arch(f,0,-.103,h+.613*rise,.231,.375,.032,'Dormant')
        for side in [-1,1]:
            x=side*w*.392
            arch(f,x,-.097,h+.071,.132,.227,.023,'Soot')
            f.trim(x,-.116,h+.045,.181,.091,.046,frame)
            f.trim(side*w*.216,-.137,h+rise*.681,.062,.091,rise*.248,frame)
        f.line((0,-.093,h+.9*rise),(0,-.125,h+.9*rise),.066,'Wrought iron',n=12)


def dormer(f,x,h,mat,arched,glow):
    g=f.offset(x,.134,h+.167)
    g.trim(0,.41,.246,.467,.857,.53,mat)
    if arched:
        arch(g,0,-.022,0,.523,.687,.066,mat,.172)
        arch(g,0,-.089,.076,.352,.516,.033,'Lime',.112)
        arch(g,0,-.124,.093,.289,.458,.017,glow,.091)
        for i in range(10):
            def peak(j):
                a=j*pi/10
                return (.265*cos(a),-.122,.523+.174*sin(a))
            g.line(peak(i),peak(i+1),.034,'Tin rib')
    else:
        g.trim(0,-.041,.297,.345,.091,.466,'Lime')
        g.trim(0,-.106,.29,.291,.085,.413,glow)
        g.relief([(-.256,.517),(.256,.517),(0,.685)],-.041,.059,mat)
        for sign in [-1,1]:
            tile=g.mass(.129*sign,.309,.608,.352,.914,.054,mat,.01)
            tile.rotation_euler.y=sign*.548
    g.trim(0,-.157,.274,.019,.039,.449,'Painted sash')
    g.trim(0,-.149,.276,.292,.041,.02,'Painted sash')
    g.trim(0,-.095,.041,.436,.164,.044,'Lime')


def attic(f,width,z,wall,frame,curved):
    """A barrel cornice or a straight pediment over the outer merchant houses."""
    w=width*.785
    f.trim(0,-.099,z+.047,w+.237,.23,.109,frame)
    if curved:
        arch(f,0,.137,z+.091,w,1.296,.249,wall,.756)
        crest=[(w*.509*cos(i*pi/20),z+.637+.759*sin(i*pi/20)) for i in range(21)]
        arch(f,0,-.116,z+.208,.586,.843,.068,'Dressed stone')
        arch(f,0,-.185,z+.27,.454,.708,.032,'Nordic glass')
        f.trim(0,-.225,z+.614,.029,.028,.707,'Lime')
        f.trim(0,-.224,z+.721,.451,.029,.024,'Lime')
        f.trim(0,-.176,z+.226,.718,.224,.069,frame)
        for sign in [-1,1]:
            f.trim(sign*w*.448,-.131,z+.421,.113,.149,.632,frame)
        ball(f(0,-.105,z+1.495),(.076,)*3,'Vasa gold')
    else:
        crest=[(-w*.56,z+.131),(0,z+1.364),(w*.56,z+.131)]
        f.relief([(w*.56,z+.104),(0,z+1.354),(-w*.56,z+.104)],.154,.276,wall)
        for offset,r,tone in [(0,.344,frame),(.039,.264,'Nordic glass')]:
            rod(f(0,-.109-offset,z+.587),f(0,-.154-offset,z+.587),r,tone,n=32)
        f.trim(0,-.199,z+.587,.546,.023,.037,'Lime')
        f.trim(0,-.199,z+.587,.036,.023,.546,'Lime')
    for p,q in zip(crest,crest[1:]):
        f.line((p[0],-.126,p[1]),(q[0],-.126,q[1]),.061,frame,n=10)


def town_house(index,left,right,eave,bays,wall,roof,mat,front=4.5):
    local=Random(611+73*index)
    origin=((left+right)/2+front*sin(quay.angle))/cos(quay.angle)
    f=quay.offset(origin,front,0)
    w=(right-left)/cos(quay.angle)
    depth=3.28+local.uniform(-.26,.52)
    h=eave-quay.origin.z
    base=eave*.247
    frame='Salmon trim' if wall in ['Coral','Venetian','Sunset'] else 'Plaster' if wall in ['Falun','Saffron','Custard'] else 'Lime'
    group('09  •  Skeppsbron')
    f.mass(0,depth*.5,h*.5,w-.013,depth,h,wall,.019)
    plinth='Lime' if index%3==0 or index==5 else wall
    f.trim(0,0,base/2,w,.11,base,plinth)
    f.trim(0,-.024,.096,w,.181,.189,'Putty')
    for i in range(5):
        f.trim(0,-.061,base*(i+1)/6,w,.013,.012,'Dressed stone' if plinth=='Lime' else frame)
    for i in range(bays+1):
        f.trim(w*(i/bays-.5),-.058,base*.533,.126,.104,.935*base,'Dressed stone' if plinth=='Lime' else wall)
    for z,d,t in [(base,.193,.087),(base+.073,.126,.041),(h-.082,.151,.068)]:
        f.trim(0,-.048,z,w+.013,d,t,frame)
    for sign in [-1,1]:
        f.trim(sign*(w/2-.05),-.039,(base+h)/2,.102,.081,h-base-.096,frame if index%3==0 else wall)
        pipe=sign*(w/2-.036)
        f.line((pipe,-.124,.208),(pipe,-.124,h-.025),.032,'Soot')
        f.line((pipe,-.124,.224),(pipe,-.217,.13),.035,'Soot')
        for z in [base+.146,h*.61,h-.241]:
            f.line((pipe,-.124,z),(pipe,-.124,z+.039),.048,'Tin rib')
    for i in range(1,bays,2):
        shop_lamp(f,w*(i/bays-.5),base*.721)
    floors=3
    pitch=(h-base)/floors
    door=local.randrange(bays)
    for i in range(bays):
        x=w*((i+.5)/bays-.5)
        storefront(f,x,w/bays,base,i==door,index%4!=1,local.choice(['Cafe','Cafe','Hearth','Curtain']))
        for j in range(floors):
            middle=base+pitch*(.503+j)
            width=min(.481,w/bays*.441)
            lintel=2 if j==0 and index%3!=0 else int(j!=floors-1)
            glow=local.choice(['Hearth','Curtain','Nordic glass','Dormant','Cafe'] if j<2 else
                              ['Nordic glass','Dormant','Dormant','Curtain','Hearth'])
            sash(f,x,middle,width,pitch*(.54 if j==floors-1 else .594),glow,frame,lintel)
        if i+1<bays and index in (2,5,6,9,10,13):
            # Small forged wall anchors between the windows.
            for k in range(3):
                p=x+w/(2*bays)
                z=base+pitch*(k+.924)
                f.line((p-.021,-.059,z-.113),(p+.021,-.059,z+.113),.012,'Wrought iron')
                f.line((p-.049,-.055,z),(p+.049,-.055,z),.017,'Soot')
    if index in (4,5,11,12):
        sign=-1 if index in (5,12) else 1
        side=f.offset(sign*w/2,depth/2,0,sign*pi/2)
        for level in [base,h-.075]:
            side.trim(0,0,level,depth,.179,.081,frame)
        for i in range(4):
            x=depth*((i+.5)/4-.5)
            storefront(side,x,depth/4,base,i==2,True,'Hearth')
            for j in range(3):
                sash(side,x,base+pitch*(.503+j),.372,pitch*.607,'Dormant',frame,1)
    if roof=='scroll':
        rise=1.916 if w<2 else 2.341
        dutch_roof(f,w,depth,h,rise,wall,frame,mat,w<2)
    else:
        rise=local.uniform(1.024,1.348) if roof=='gable' else 1.446
        long_roof(f,w,depth,h,rise,roof,mat)
    group('10  •  Lime stucco and tin roofs')
    if roof=='scroll' and w<2:
        ball(f(0,-.103,h+rise+.029),(.074,)*3,'Brass')
    elif roof in ('pediment','round'):
        attic(f,w,h,wall,frame,roof=='round')
    elif roof!='scroll':
        dormers=max(1,bays-1)
        dormer_base=f.offset(0,-.181,0) if roof=='mansard' else f
        for i in range(dormers):
            dormer(dormer_base,w*((i+.5)/dormers-.5),h,mat,index%3!=0,
                   local.choice(['Dormant','Hearth','Nordic glass']))
    # Raised brick chimney with folded flashing, deep cap and clay pots.
    x=(-.316 if index==6 else .31 if index==7 else local.choice([-.316,.267]))*w
    top=h+(1.966 if roof=='scroll' else 1.782)
    f.mass(x,depth*.56,h+.719,.337,.45,1.431,'Soot')
    f.mass(x,depth*.56,top-.203,.321,.392,.537,'Soot')
    f.trim(x,depth*.56,top-.32,.356,.424,.046,'Flashing')
    f.trim(x,depth*.56,top-.021,.404,.469,.067,'Soot')
    f.mass(x,depth*.56,top+.073,.453,.496,.089,'Black roof')
    for side in [-1,1]:
        pot='Clay pantile' if index%4==0 else 'Soot'
        end=top+(.221 if side<0 else .274)
        u=x+side*.083
        f.line((u,depth*.56,top+.097),(u,depth*.56,end),.066,pot,.054,n=10)
        f.line((u,depth*.56,end-.022),(u,depth*.56,end+.014),.064,pot,n=10)
        f.line((u,depth*.56,end+.014),(u,depth*.56,end+.017),.044,'Tar',n=10)
    detail.flush('Facade joinery')
    group('09  •  Waterfront glass')
    panes.flush('Window glass')


def camera_point(p):
    return C*p.x-S*p.y,S*p.x+C*p.y,p.z


def embankment():
    group('09  •  Skeppsbron quay')
    # Carry the stone walk past both ends of the row, including the wider
    # stretch seen down the right-hand side of the perspective view.
    quay.mass(2.75,6.36,-1.24,89.5,12.5,2.44,'Putty')
    # Broad capstones and a narrow strip of darkened granite along the tide line.
    group('10  •  Granite revetment')
    random=Random(181)
    colors=[]
    for i,(tone,shade) in enumerate([('bfa890','7a6d65'),('ceb8a2','97877a'),
                                    ('b09d8f','827b73'),('af9a8b','776d67')]):
        color='Paving '+str(i)
        colors.append(color)
        surface(color,tone,.69,texture=(shade,(6,5,7),.019))
    surface('Tide line','68645c',.32,texture=('3f4540',(3,6,7),.03))
    surface('Pavement','cebdab',.67,texture=('968379',(2,5,3),.017))
    surface('Road','a0958a',.78,texture=('696563',(3,8,7),.023))
    quay.mass(2.75,.158,-.85,89.5,.302,1.649,'Basalt')
    for row in range(5):
        step=.711 if row==0 else .688
        for i in range(-int(41.5/step),int(47/step)+1):
            s=(i+.5*(row%2))*step
            if row==0:
                quay.mass(s,.137,-.064,step-.014,.563,.211,'Pavement',.017)
            else:
                quay.mass(s,random.uniform(.134,.157),-.163-(row-.5)*.331,
                          step-.012,.436,.323,'Tide line' if row==4 else random.choice(colors),.019)
    # Staggered setts along the roadway and a flagstone walk on either side.
    for i in range(25):
        v=.413+i*.201
        pavement=v<1.24 or v>2.43
        w=.56 if pavement else .291
        for k in range(-round(41.5/w),round(47/w)+1):
            x=w*(k+.5*(i%2))
            if v>4.7 and (-6.5<x<13.7 or x<-6.5 and v>5.08):
                continue
            h=(.037 if pavement else -.007)+random.uniform(-.004,.004)
            mat='Pavement' if pavement else 'Road'
            quay.trim(x,v,h-.035,w-.009,.194,.07,mat)
    for i in range(-50,58):
        for v in [1.324,2.519]:
            quay.trim(i*.821,v,.024,.81,.179,.108,'Dressed stone')
    # Two narrow gränder run from the shops back to the stone courts.
    for start,count in [(-6.344,4),(11.962,5)]:
        for i in range(31):
            for j in range(count):
                s=start+(j+.5*(i%2))*.316
                quay.trim(s,4.804+.216*i,.006,.309,.209,.047,'Pavement')
    for i in range(-50,58):
        quay.trim(i*.821,9.429,.006,.821,1.862,.047,'Road')
        for v in [8.486,10.36]:
            quay.trim(i*.821,v,.024,.81,.173,.108,'Dressed stone')
    detail.flush('Paving and setts')
    group('10  •  Moorings')
    for start,stop in [(-41.4,-12.77),(-12.21,-2.681),(-2.08,8.076),(8.741,15),(15.76,47.1)]:
        a,b,z=camera_point(quay(start,.152,.035))
        c,d,_=camera_point(quay(stop,.152,.035))
        city_rail(a,b,c,d,z,.55)
    for s in [-12.49,-2.398,8.411,15.36]:
        for dx in [-.164,.164]:
            quay.line((s+dx,-.237,-1.418),(s+dx,-.237,.155),.023,'Wrought iron')
            quay.line((s+dx,-.237,.155),(s+dx,.118,.155),.023,'Wrought iron')
            quay.line((s+dx,.118,.155),(s+dx,.118,.02),.023,'Wrought iron')
        for j in range(9):
            z=.037-j*.17
            quay.line((s-.164,-.237,z),(s+.164,-.237,z),.017,'Wrought iron')
    for x in [-37.18,-33.15,-29.44,-25.438,-21.239,-17,-13.14,-8.97,-5.81,-2.81,-.193,
              4.63,6.213,10.23,14.49,18.72,21.539,25.684,29.916,34.331,38.465,42.34]:
        quay.trim(x,.026,.069,.253,.218,.067,'Wrought iron')
        for z,height,r,tip in [(.069,.149,.078,.061),(.218,.044,.109,.094)]:
            quay.line((x,.026,z),(x,.026,z+height),r,'Wrought iron',tip,12)
    for x in [-36.228,-32.36,-28.391,-24.765,-20.83,-17.21,-13.517,-9.21,-5.87,-1.67,1.175,
              3.799,5.42,9.66,14.13,18.362,22.174,26.659,30.16,34.352,38.55,42.425]:
        quay.trim(x,-.138,-.861,.125,.116,1.22,'Bark')
        for z in [-.469,-1.139]:
            quay.trim(x,-.138,z,.146,.153,.087,'Wrought iron')
    detail.flush('Ladders, fenders and bollards')
    for s in [-37.264,-33.057,-29.038,-24.884,-21,-17.224,-12.773,-8.451,-5.874,-2.005,
              2.706,6.622,8.993,12.341,16.63,20.72,24.991,29.157,33.197,37.332,41.441]:
        p=camera_point(quay(s,.402,.049))
        height=2.147
        post=city_lamp(*p,h=height,power=0,rot=quay.angle)
        for slot in post.material_slots:
            if slot.material==city_material('opal'):
                slot.material=material('Quay lantern')
        lamp('Harbour light',quay(s,.247,.049+.848*height),83,.217,'ff982d')
        # Recessed lights beneath the coping wash the face of the wall.
        quay.trim(s,-.145,-.179,.264,.112,.049,'Wrought iron')
        if abs(s)<13:
            lamp('Coping light',quay(s,-.211,-.21),.66,.253,'ffb26d',quay(s,-.061,-.784))
    for s,h,w in [(-14.166,2.88,1.023),(-4.433,3.497,1.127),(10.588,3.159,1.16)]:
        flag(quay(s,.271,.054),h,w,s)
        quay.line((s,.271,.04),(s,.271,.378),.069,'Wrought iron',.04)
    detail.flush('Flagstaffs')


def shop_lamp(f,x,h):
    p=f(x,-.401,h)
    f.line((x,-.075,h+.126),(x,-.409,h+.126),.021,'Wrought iron')
    f.line((x,-.075,h-.12),(x,-.329,h+.126),.016,'Wrought iron')
    for bottom,top,r,tip,tone in [(-.142,-.101,.042,.081,'Wrought iron'),
                                 (-.101,.081,.061,.088,'Lamp glass'),
                                 (.081,.161,.115,.022,'Wrought iron')]:
        detail.tube(p+up*bottom,p+up*top,r,tone,tip,8)
    # Beyond the portrait crop the glass alone carries the light.
    if -17<camera_point(p)[0]<21:
        lamp('Lantern',p-f.y*.061,6.38,.13,'ffa941')


def cafe_table(f):
    table=f(0,0,.329)
    detail.tube(table-up*.319,table,.028,'Wrought iron')
    detail.tube(table,table+up*.034,.254,'Light oak',n=18)
    detail.tube(table+up*.034,table+up*.145,.048,'Lamp glass',n=8)
    for sign in [-1,1]:
        s=sign*.381
        f.trim(s,0,.193,.262,.313,.044,'Spar varnish')
        for y in [-.117,.117]:
            f.line((s-sign*.088,y,0),(s+sign*.104,y,.283),.018,'Wrought iron')
            f.line((s+sign*.096,y,0),(s-sign*.106,y,.193),.018,'Wrought iron')
            f.line((s+sign*.122,y,.172),(s+sign*.166,y,.496),.016,'Wrought iron')
        for h in [.312,.388,.464]:
            f.trim(s+sign*.149,0,h,.041,.277,.056,'Light oak')


def parasol(f,r):
    f.line((0,0,0),(0,0,1.683),.024,'Light oak')
    for i in range(10):
        def rim(j,z):
            a=pi*j/5
            return (r*cos(a),r*sin(a),z)
        f.line((0,0,1.607),rim(i,1.305),.012,'Light oak')
        detail.append([f(0,0,1.639),f(*rim(i,1.31)),f(*rim(i+1,1.31)),
                       f(*rim(i+1,1.235)),f(*rim(i,1.235))],
                      [(0,1,2),(1,4,3,2)],'Silk')
    cafe_table(f)


def bench(f):
    for x in [-.49,.49]:
        for sign in [-1,1]:
            f.line((x,.179*sign,.016),(x,.126*sign,.25),.023,'Wrought iron')
        f.line((x,.152,.169),(x,.197,.554),.018,'Wrought iron')
    for i in range(4):
        f.trim(0,(i-1.5)*.088,.252,1.298,.079,.041,'Spar varnish')
        f.trim(0,.174+.008*i,.321+.068*i,1.298,.044,.058,'Spar varnish')


def terrace():
    group('10  •  Waterside cafés')
    for s,v in [(-17.335,5.0),(2.326,4.49),(15.83,5.21)]:
        f=quay.offset(s,v,0)
        width=2.73 if s==2.326 else 2.021
        h=1.159 if s>5 else 1.316
        # A striped retractable awning over two café tables.
        for i in range(19):
            x=width*((i+.5)/19-.5)
            cloth='Silk' if i%2 else ('Custard' if s==2.326 else 'Oxide')
            panel=f.mass(x,-.737,h-.084,width/19,1.295,.024,cloth,.003)
            panel.rotation_euler.x=.267
            f.trim(x,-1.351,h-.299,width/19,.031,.123,cloth)
        for sign in [-1,1]:
            x=sign*width*.483
            f.line((x,-.071,h+.094),(x,-1.35,h-.257),.019,'Brass')
            f.line((x,-.078,h-.678),(x,-1.35,h-.257),.016,'Brass')
            cafe_table(f.offset(sign*.583,-.907,.051,sign*.191))
        lamp('Terrace',f(0,-.811,h-.332),13.1,.671,'ffb356')
    parasol(quay.offset(-7.149,3.361,.042),.949)
    parasol(quay.offset(8.721,3.244,.042),.776)
    for s in [-35.77,-30.942,-26.54,-20.02,-15.44,-10.24,-3.533,.012,10.66,18.45,
              22.133,27.62,31.16,36.641,40.24]:
        bench(quay.offset(s,.814,.036))
    # Small trees in pots and flowering tubs divide the shop entrances.
    for s in [-35.943,-32.271,-27.39,-23.816,-19.95,-18.74,-13.26,-9.09,-4.56,-2.082,.578,
              4.565,7.06,10.13,12.83,17.89,21.16,23.479,26.528,29.173,32.248,35.462,39.573,43.12]:
        v=3.66 if -6.5<s<12 else 4.17
        city_tree(*camera_point(quay(s,v,.047)),h=1.517,spread=1.12,well=True)
        city_planter(*camera_point(quay(s-.489,v-.128,.05)),w=.564,depth=.337,h=.269,
                     mat='timber',rot=quay.angle)
    detail.flush('Café seating')
    # A lamp in either lane between the merchant houses.
    group('11  •  Gränder')
    for s,v in [(-7.09,7.9),(10.2,7.4)]:
        city_lamp(*camera_point(quay(s,v,.041)),h=1.873,power=5.234,rot=quay.angle)


# --- Strömmen --------------------------------------------------------------------------------
# The harbour in front of the quay. Skeppsholmen's granite corner lies at the viewer's right hand with
# af Chapman alongside. The Djurgården ferry comes over from Slussen, an archipelago steamer goes out.
surface('Hemp','bd9969',.64)
surface('Holmen lawn','7d9147',.86,texture=('48662c',(1.3,1.3,1.3),.03))
surface('Holmen gravel','dcc6a3',.88,texture=('b8a07f',(5,5,5),.012))
surface('Mast buff','e6ac5f',.43,texture=('bd7f3e',(9,9,1),.004))
surface('Ferry blue','1c4d86',.33,.08)
surface('Funnel buff','f3c65f',.37)
surface('Canvas','fff6e6',.72)
surface('Boot top','8c3226',.42)
surface('Buoy orange','ee6a2a',.41)
sea=-1.052
quay=Frame(xyz(0,-11.96,.306),.349)
lens=bd.Lens()


def ease(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def afloat(u,top,heading,level=0.):
    """A frame on the water at this place in the picture. Its x axis points to the bow, in degrees from right."""
    z=sea+level-lens.z
    v=(.5-top)*lens.rise
    a=z*(bd.focus*lens.c+v*lens.s)/(v*lens.c-bd.focus*lens.s)
    return Frame(xyz(lens.x+u*(a*lens.c-z*lens.s)/bd.focus,lens.d+a,sea+level),heading*pi/180)


def facing(f):
    """The side of a boat that turns to the viewer: 1 for port."""
    return 1 if cos(f.angle)<0 else -1


class Heeled(Frame):
    """A sailing deck that leans over to one side."""
    def __init__(self,f,lean):
        super().__init__(f.origin,f.angle)
        self.lean=lean

    def __call__(self,x,y,z):
        a=self.lean
        return super().__call__(x,y*cos(a)+z*sin(a),z*cos(a)-y*sin(a))


class Hull:
    """Lofted sides from the waterline to the rail, with a planked deck a little below it.

    Each level is (metres, share of the rail height). There is one tone between every two levels."""
    def __init__(self,name,f,l,b,free,levels,tones,*,stem=.3,stern=.2,full=.6,sharp=2.,sheer=.35,
                 well=.1,deck='Weather deck',n=20):
        self.l,self.b,self.free,self.sheer=l,b,free,sheer
        self.stem,self.stern,self.full,self.sharp=stem,stern,full,sharp
        rows=len(levels)
        vs,fs,ids=[],[],[]
        for side in (-1,1):
            for i in range(n+1):
                for metres,share in levels:
                    t=i/n
                    h=metres+share*self.rail(t)
                    q=min(1.,max(0.,h/self.rail(t)))
                    vs.append(f(self.x(t,q),side*self.half(t,q),h))
        ring=(n+1)*rows
        for s in (0,1):
            for i in range(n):
                for j in range(rows-1):
                    a=s*ring+i*rows+j
                    face=(a,a+rows,a+rows+1,a+1)
                    fs.append(face if s==0 else face[::-1])
                    ids.append(j)
        for j in range(rows-1):
            fs.append((ring+j,j,j+1,ring+j+1))
            ids.append(j)
        base=len(vs)
        for i in range(n+1):
            t=i/n
            h=self.rail(t)-(well(t) if callable(well) else well)
            vs.extend(f(self.x(t,1.)*.995,side*self.half(t,1.)*.98,h) for side in (-1,1))
        for i in range(n):
            a=base+2*i
            fs.append((a,a+2,a+3,a+1))
            ids.append(rows-1)
        mesh(name,vs,fs,tones+[deck],True,ids)

    def rail(self,t):
        return self.free*(1+self.sheer*(max(0.,(t-.42)/.58)**2+.5*max(0.,(.4-t)/.4)**2))

    def half(self,t,q):
        wide=(self.full+(1-self.full)*sin(pi/2*min(1.,t/.34))**.8)*(1-max(0.,(t-.5)/.5)**self.sharp)
        low=.94-.46*abs(2*t-1)**3
        return .5*self.b*wide*(low+(1-low)*q**.6)

    def x(self,t,q):
        a=-self.l/2+self.stern*(1-q)**1.4
        b=self.l/2-self.stem*(1-q)**1.4
        return a+(b-a)*t

    def side(self,x,h):
        """Half the beam at x and height h."""
        t=(x+self.l/2)/self.l
        for _ in range(3):
            q=min(1.,max(0.,h/self.rail(t)))
            a,b=self.x(0.,q),self.x(1.,q)
            t=min(1.,max(0.,(x-a)/(b-a)))
        return self.half(t,q)

    def top(self,x):
        return self.rail(min(1.,max(0.,x/self.l+.5)))


def glass_pane(f,x,y,z,w,h,side,tone):
    """One pane just proud of a cabin side."""
    a=w/2*side
    detail.append([f(x+a,y,z-h/2),f(x-a,y,z-h/2),f(x-a,y,z+h/2),f(x+a,y,z+h/2)],[(0,1,2,3)],tone)


def end_pane(f,x,y,z,w,h,side,tone):
    a=w/2*side
    detail.append([f(x,y-a,z-h/2),f(x,y+a,z-h/2),f(x,y+a,z+h/2),f(x,y-a,z+h/2)],[(0,1,2,3)],tone)


lit=('Lamplit cabin','Hearth','Lamplit cabin','Nordic glass','Lamplit cabin','Curtain')


def cabin(f,x0,x1,w,z0,z1,wall,pane=(.2,.25),pitch=.3,glass=lit,roof=None,rise=.54,brim=.07):
    """A deckhouse with windows along the visible side and at both ends."""
    f.trim((x0+x1)/2,0,(z0+z1)/2,x1-x0,w,z1-z0,wall)
    z=z0+(z1-z0)*rise
    s=facing(f)
    count=max(1,round((x1-x0-.06)/pitch))
    for i in range(count):
        x=x0+(x1-x0)*(i+.5)/count
        glass_pane(f,x,s*(w/2+.008),z,*pane,s,glass[i%len(glass)])
    count=max(1,round((w-.06)/pitch))
    for i in range(count):
        y=w*((i+.5)/count-.5)
        for x,e in ((x0-.008,-1),(x1+.008,1)):
            end_pane(f,x,y,z,*pane,e,glass[(i+1)%len(glass)])
    if roof:
        f.trim((x0+x1)/2,0,z1+.02,x1-x0+2*brim,w+2*brim,.045,roof)


def plank(f,outline,z,thick,tone):
    detail.prism([f(x,y,z) for x,y,_ in outline],up*thick,tone)


def railing(f,points,h,tone,levels=(1.,),post='Ivory enamel',r=.012):
    """Stanchions at every point and rails between them."""
    for a,b in zip(points,points[1:]):
        for q in levels:
            f.line((a[0],a[1],a[2]+h*q),(b[0],b[1],b[2]+h*q),r,tone,n=3)
    for x,y,z in points:
        f.line((x,y,z),(x,y,z+h),r,post,n=3)


def ensign(f,x,y,z,h,width,phase):
    """The Swedish flag on a stern staff, coarse enough for a boat."""
    flag(f(x,y,z),h,width,phase,1,False)


def jolly(f,l=1.25):
    Hull('Lifeboat',f,l,.4*l,.17*l,[(0,0),(0,.82),(0,1.)],['Ivory enamel','Spar varnish'],
         stem=.1,stern=.08,full=.3,sharp=2.4,sheer=.5,well=.03,deck='Canvas',n=8)


def full_rigger(f):
    """af Chapman: a white steel hull and three buff masts with five yards each."""
    group('11  •  af Chapman')
    s=facing(f)
    hull=Hull('Chapman • hull',f,15.4,2.5,1.3,[(-.2,0),(.13,0),(0,.5),(0,.95),(0,1.)],
              ['Boot top','Ivory enamel','Ivory enamel','Spar varnish'],stem=1.35,stern=1.05,full=.5,
              sharp=2.2,sheer=.42,well=lambda t:.05+.3*ease((t-.17)/.03)*ease((.87-t)/.03),n=30)
    # Two rows of ports along the side, gilded scrolls at the bow and the counter.
    for i in range(27):
        x=-6.3+i*.44
        for h,r,step in ((.73,.058,1),(.4,.05,2)):
            if i%step: continue
            y=hull.side(x,h*hull.top(x)/1.3)+.012
            z=h*hull.top(x)/1.3
            detail.append([f(x+r*cos(k*pi/4)*s,s*y,z+r*sin(k*pi/4)) for k in range(8)],[tuple(range(8))[::-1]],
                          'Saloon lantern' if (i*7+step)%5<2 else 'Nordic glass')
    for x0,x1,h0,h1 in ((5.35,6.95,.72,.93),(-7.35,-6.2,.95,.86)):
        for j in range(5):
            a,b=x0+(x1-x0)*j/5,x0+(x1-x0)*(j+.8)/5
            za,zb=(h0+(h1-h0)*q/5 for q in (j,j+.8))
            f.line((a,s*(hull.side(a,za*hull.top(a))+.015),za*hull.top(a)),
                   (b,s*(hull.side(b,zb*hull.top(b))+.015),zb*hull.top(b)),.05,'Vasa gold',.02,4)
    main=1.0
    cabin(f,.5,3.05,1.3,main,1.72,'Ivory enamel',(.24,.27),.36,roof='Weather deck')
    cabin(f,-3.1,-1.25,1.2,main,1.7,'Ivory enamel',(.24,.27),.36,roof='Weather deck')
    cabin(f,4.5,5.3,.9,main,1.55,'Mahogany',(.17,.2),.3,roof='Spar varnish')
    cabin(f,-6.35,-5.35,.95,hull.top(-5.8)-.05,hull.top(-5.8)+.5,'Mahogany',(.2,.22),.32,roof='Spar varnish')
    f.trim(-3.75,0,main+.1,.5,.72,.2,'Spar varnish')
    # Bulwark rails on the poop and the forecastle head.
    for side in (-1,1):
        for x0,x1,count in ((-7.45,-5.1,8),(5.75,7.3,6)):
            line=[]
            for j in range(count+1):
                x=x0+(x1-x0)*j/count
                line.append((x,side*hull.half(min(1.,x/15.4+.5),1.)*.95,hull.top(x)))
            railing(f,line,.31,'Spar varnish',(1.,.55))
    for x,y in ((-2.3,.86),(1.75,.86),(-2.3,-.86),(1.75,-.86)):
        jolly(f.offset(x,y,1.86))
        for dx in (-.42,.42):
            f.line((x+dx,y*1.32,main+.1),(x+dx,y*1.36,2.2),.022,'Ivory enamel',n=4)
            f.line((x+dx,y*1.36,2.2),(x+dx,y,2.26),.02,'Ivory enamel',n=4)
    f.line((5.95,0,hull.top(5.95)-.05),(5.95,0,hull.top(5.95)+.24),.12,'Vermilion',.09,8)
    f.line((-7.0,-.17,hull.top(-7)+.22),(-7.0,.17,hull.top(-7)+.22),.17,'Spar varnish',n=10)

    def mast(x,h,spread,rake):
        """Lower mast, topmast and topgallant, with yards braced round to the light."""
        def at(t,ahead=0.):
            return x+ahead-rake*h*t,0.,main-.05+h*t
        for a,b,r,tip,ahead in ((0,.42,.095,.078,0),(.375,.73,.062,.05,.09),(.68,1.,.042,.016,.15)):
            f.line(at(a,ahead),at(b,ahead),r,'Mast buff',tip,8)
        for t,w in ((.41,.34),(.715,.2)):
            px,_,pz=at(t,.05)
            f.trim(px,0,pz,.8*w*2,2*w,.05,'Ivory enamel')
        turn=-.42
        for t,half,r in ((.30,1.,.055),(.435,.92,.05),(.545,.86,.047),(.70,.67,.04),(.85,.48,.031)):
            px,_,pz=at(t,.17)
            half*=spread
            for side in (-1,1):
                end=(px+side*half*sin(turn),side*half*cos(turn),pz+.0)
                f.line((px,0,pz),end,r,'Mast buff',r*.5,6)
                f.line((end[0]*.98+px*.02,end[1]*.98,pz),at(t+.115,.08),.008,'Tar',n=3)
            # The harbour stow of a furled sail on top of each yard
            for side in (-1,1):
                f.line((px,0,pz+r+.022),(px+side*.86*half*sin(turn),side*.86*half*cos(turn),pz+r+.018),
                       .046*half/spread+.012,'Canvas',.016,5)
        for side in (-1,1):
            feet=[(x-.12-.21*k,side*hull.side(x-.12-.21*k,hull.top(x)),hull.top(x)) for k in range(5)]
            px,_,pz=at(.405)
            for p in feet:
                f.line(p,(px,side*.24,pz),.012,'Tar',n=3)
            for j in range(1,10):
                q=j/10
                a,b=(tuple(p[i]+((px,side*.24,pz)[i]-p[i])*q for i in range(3)) for p in (feet[0],feet[-1]))
                f.line(a,b,.007,'Tar',n=3)
            for k in range(3):
                f.line((px-.16*k,side*.31,pz+.03),at(.70,.05),.009,'Tar',n=3)
            for t,back in ((.72,1.15),(.95,1.5)):
                xb=x-back
                f.line((xb,side*hull.side(xb,hull.top(xb)),hull.top(xb)),at(t,.1),.009,'Tar',n=3)
        return at

    fore,aft,mizzen=mast(4.05,8.9,2.35,.025),mast(-.35,9.4,2.45,.035),mast(-4.55,7.9,1.8,.045)
    # Steeved bowsprit and jib-boom, and the stays that come down to it.
    root=(6.7,0,hull.top(6.7)-.1)
    tip=(10.35,0,hull.top(6.7)+1.12)
    def sprit(t): return tuple(a+(b-a)*t for a,b in zip(root,tip))
    f.line(root,sprit(.55),.1,'Mast buff',.075,8)
    f.line(sprit(.45),tip,.06,'Mast buff',.022,8)
    for a,b in ((fore(.40),sprit(.42)),(fore(.70),sprit(.62)),(fore(.72),sprit(.8)),(fore(.96),sprit(.98)),
                (aft(.41),fore(.02)),(aft(.71),fore(.40)),(aft(.96),fore(.71)),
                (mizzen(.41),aft(.02)),(mizzen(.71),aft(.40)),(mizzen(.96),aft(.70))):
        f.line(a,b,.01,'Tar',n=3)
    f.line(sprit(.5),(sprit(.5)[0],0,sprit(.5)[2]-.75),.022,'Mast buff',n=5)
    for a in (sprit(.97),(7.35,0,.55)):
        f.line(a,(sprit(.5)[0],0,sprit(.5)[2]-.72),.01,'Tar',n=3)
    # Spanker boom and gaff with the stowed sail.
    x,_,z=mizzen(.12)
    f.line((x,0,z),(x-3.1,0,z+.24),.045,'Mast buff',.03,6)
    f.line((x-.1,0,z+.09),(x-2.8,0,z+.31),.09,'Canvas',.045,6)
    x,_,z=mizzen(.36)
    f.line((x,0,z),(x-2.1,0,z+.95),.036,'Mast buff',.02,6)
    f.line((x-2.05,0,z+.93),mizzen(.62),.008,'Tar',n=3)
    ensign(f,-7.55,0,hull.top(-7.5),1.7,1.1,2.1)
    # Lamps along the houses, and a gangway with a white awning to the quay.
    for i,x in enumerate((-6.8,-4.9,-3.3,-1.1,.35,3.2,5.45,6.9)):
        z=(hull.top(x)+.44) if abs(x)>4.6 else 1.86
        f.line((x,s*.5,z-.05),(x,s*.5,z+.05),.042,'Lamp glass',n=6)
    for x,y,z,power in ((-1.05,.95,1.75,13),(3.4,.95,1.75,13),(-5.6,.9,2.05,9)):
        lamp('Chapman',f(x,s*y,z),power,.2,'ffb765')
    f.trim(-.62,s*1.72,1.16,.56,1.5,.05,'Weather deck')
    for x in (-.9,-.34):
        railing(f,[(x,s*(1.0+.36*k),1.18) for k in range(5)],.36,'Ivory enamel')
    f.trim(-.62,s*1.78,1.72,.74,1.1,.04,'Ferry blue')
    for dx in (-.32,.32):
        for y in (1.28,2.28):
            f.line((-.62+dx,s*y,1.15),(-.62+dx,s*y,1.72),.018,'Ivory enamel',n=4)
    detail.flush('Chapman • rigging')
    return hull


def archipelago_steamer(f):
    """A Waxholm boat under way: white, two decks, a raked buff funnel."""
    group('11  •  Outward steamer')
    s=facing(f)
    hull=Hull('Steamer • hull',f,7.9,1.66,.6,[(-.18,0),(.07,0),(0,.84),(0,1.)],['Oxide','Ivory enamel','Spar varnish'],
              stem=.14,stern=.75,full=.55,sharp=2.3,sheer=.55,well=.1,n=22)
    cabin(f,-2.75,1.85,1.3,.5,1.1,'Ivory enamel',(.2,.28),.3)
    deck=rounded_deck(-3.45,2.55,.8,.75,.42)
    plank(f,deck,1.1,.06,'Ivory enamel')
    plank(f,rounded_deck(-3.38,2.48,.74,.7,.38),1.16,.012,'Weather deck')
    cabin(f,-1.75,.75,.94,1.17,1.7,'Mahogany',(.21,.24),.3)
    cabin(f,1.1,1.85,1.05,1.17,1.82,'Ivory enamel',(.2,.23),.27,('Nordic glass',),'Spar varnish',.66)
    plank(f,rounded_deck(-3.3,.95,.76,.66,.2),1.74,.045,'Ivory enamel')
    rim=[(x,y,1.16) for x,y,_ in deck[::4]]
    railing(f,rim+rim[:1],.3,'Spar varnish',(1.,.5))
    for x in (-2.95,-2.1,-1.2,-.3,.6):
        for y in (-.73,.73):
            f.line((x,y,1.16),(x,y,1.75),.016,'Ivory enamel',n=4)
    for y in (-.5,.5):
        jolly(f.offset(-2.2,y,1.84),1.05)
    for a,b,r,tone in ((1.75,2.62,.17,'Funnel buff'),(2.62,2.86,.175,'Tar')):
        f.line((-.35-.09*(a-1.75),0,a),(-.35-.09*(b-1.75),0,b),r,tone,n=14)
    f.line((-.53,0,1.76),(-.62,0,2.7),.025,'Brass',n=5)
    for y in (-.34,.34):
        f.line((.45,y,1.77),(.45,y,2.03),.045,'Ivory enamel',n=6)
        f.line((.43,y,2.02),(.56,y,2.05),.05,'Vermilion',.08,6)
    f.line((2.12,0,1.16),(2.02,0,3.5),.035,'Spar varnish',.017,6)
    f.line((-2.75,0,1.78),(-2.85,0,2.95),.03,'Spar varnish',.015,6)
    for a,b in (((2.02,0,3.45),(3.85,0,1.0)),((2.03,0,3.42),(-2.85,0,2.9)),((-2.85,0,2.9),(-3.8,0,1.1))):
        f.line(a,b,.008,'Tar',n=3)
    for i in range(12):
        # Dressed with small lamps from the forward mast to the after one
        t=i/11
        p=f(2.03-4.88*t,0,3.4-.5*t-.16*sin(pi*t))
        detail.tube(p,p-up*.05,.022,'Lamp glass',n=4)
    f.line((2.04,0,2.7),(2.04,0,2.79),.04,'Lamp glass',n=6)
    ensign(f,-3.72,0,hull.top(-3.7),1.1,.72,.4)
    for x,power in ((-1.6,4.5),(1.0,4.)):
        lamp('Steamer saloon',f(x,s*.93,1.42),power,.2,'ffb35a')
    detail.flush('Steamer • decks')


def djurgarden_ferry(f):
    """The short blue and white boat between Slussen and Djurgården."""
    group('11  •  Djurgårdsfärjan')
    s=facing(f)
    Hull('Ferry • hull',f,5.7,1.7,.5,[(-.18,0),(.05,0),(0,.66),(0,1.)],['Boot top','Ferry blue','Ivory enamel'],
         stem=.25,stern=.12,full=.82,sharp=3.4,sheer=.24,well=.1,n=16)
    cabin(f,-2.35,1.6,1.4,.4,1.08,'Ivory enamel',(.3,.33),.37)
    f.trim(-.37,0,.52,3.97,1.415,.07,'Funnel buff')
    plank(f,rounded_deck(-2.65,1.95,.8,.2,.35),1.08,.055,'Ivory enamel')
    plank(f,rounded_deck(-2.58,1.88,.74,.17,.3),1.135,.012,'Weather deck')
    cabin(f,.72,1.5,.95,1.14,1.72,'Ivory enamel',(.22,.24),.28,('Nordic glass',),'Ferry blue',.62)
    f.trim(1.11,0,1.24,.8,.965,.1,'Ferry blue')
    rim=[(x,y,1.14) for x,y in ((.6,.75),(-.2,.75),(-1.,.75),(-1.8,.75),(-2.5,.75),(-2.6,0),(-2.5,-.75),
                                (-1.8,-.75),(-1.,-.75),(-.2,-.75),(.6,-.75))]
    railing(f,rim,.33,'Ivory enamel',(1.,.5))
    for x in (-2.35,-.95,.4):
        for y in (-.68,.68):
            f.line((x,y,1.14),(x,y,1.74),.02,'Ivory enamel',n=4)
    plank(f,rounded_deck(-2.45,.55,.74,.12,.12),1.74,.05,'Canvas')
    for x in (-1.95,-1.4,-.85,-.3):
        f.trim(x,0,1.27,.09,1.05,.2,'Spar varnish')
    f.line((1.0,0,1.76),(.94,0,2.5),.022,'Ivory enamel',.012,5)
    f.line((.97,-.24,2.2),(.97,.24,2.2),.012,'Ivory enamel',n=4)
    f.line((.95,0,2.46),(.95,0,2.54),.035,'Lamp glass',n=6)
    for x in (-1.9,-.6,.35):
        f.trim(x,s*.5,1.715,.16,.1,.03,'Lamp glass')
    ensign(f,-2.6,0,1.1,.95,.62,1.7)
    lamp('Ferry deck',f(-.8,s*.95,1.5),6.,.2,'ffbe72')
    detail.flush('Ferry • decks')


def sloop(f,l,paint,trim=.26,heel=.17,ribbon=None):
    """A wooden yacht close to the wind. The sails belly out to leeward, which is the viewer's right."""
    group('11  •  Sailing yachts')
    lee=1 if sin(f.angle)<0 else -1
    Hull('Yacht • hull',f,l,.26*l,.105*l,[(-.1,0),(.015*l,0),(0,.9),(0,1.)],['Boot top',paint,'Spar varnish'],
         stem=.17*l,stern=.21*l,full=.3,sharp=1.8,sheer=.4,well=.015,deck='Light oak',n=14)
    f.trim(.02*l,0,.13*l,.27*l,.13*l,.05*l,'Mahogany')
    for x in (-.05,.05):
        glass_pane(f,x*l,facing(f)*.068*l,.135*l,.05*l,.022*l,facing(f),'Nordic glass')
    g=Heeled(f,heel*lee)
    g.line((.1*l,0,.1*l),(.085*l,0,1.47*l),.011*l,'Spar varnish',.006*l,6)
    boom=(.09*l-.43*l*cos(trim),lee*.43*l*sin(trim),.235*l)
    g.line((.09*l,0,.225*l),boom,.009*l,'Spar varnish',n=5)
    def cloth(luff,leech,belly,roach):
        """A sail between two edges, each a function of the height 0 to 1."""
        vs=[]
        for i in range(7):
            for j in range(10):
                u,v=i/6,j/9
                a,b=Vector(luff(v)),Vector(leech(v))
                p=a.lerp(b,u*(1+roach*sin(pi*v)))
                p.y+=lee*belly*sin(pi*u**.8)*(b-a).length
                vs.append(g(*p))
        mesh('Sails',vs,[(i*10+j,i*10+j+10,i*10+j+11,i*10+j+1) for i in range(6) for j in range(9)],'Canvas',True)
    top=(.086*l,0,1.42*l)
    cloth(lambda v:(.092*l-.006*l*v,0,(.25+1.17*v)*l),
          lambda v:tuple(p+(q-p)*v for p,q in zip((boom[0],boom[1],.25*l),(top[0]-.012*l,0,top[2]))),.13,.09)
    tack,head,clew=(.47*l,0,.13*l),(.105*l,0,1.12*l),(.05*l,lee*.13*l,.19*l)
    cloth(lambda v:tuple(p+(q-p)*v for p,q in zip(tack,head)),
          lambda v:tuple(p+(q-p)*v for p,q in zip(clew,(head[0]-.005*l,0,head[2]))),.12,-.05)
    for a,b in ((tack,head),((-.49*l,0,.115*l),(.085*l,0,1.46*l)),
                ((.08*l,-lee*.12*l,.1*l),(.088*l,0,1.1*l))):
        g.line(a,b,.0035*l,'Tar',n=3)
    if ribbon:
        # A coloured band across the head of the mainsail
        a,b=(tuple(p+(q-p)*v for p,q in zip((boom[0],boom[1],.25*l),(top[0],0,top[2]))) for v in (.7,.77))
        detail.append([g(.088*l,lee*.012,(.25+1.17*.7)*l),g(a[0],a[1]+lee*.012,a[2]),
                       g(b[0],b[1]+lee*.012,b[2]),g(.088*l,lee*.012,(.25+1.17*.77)*l)],[(0,1,2,3),(3,2,1,0)],ribbon)
    for x,y,tone in ((-.2,-.05,'Vermilion'),(-.27,.045,'Ferry blue')):
        g.line((x*l,y*l,.1*l),(x*l,y*l,.19*l),.022*l,tone,.016*l,6)
        g.line((x*l,y*l,.195*l),(x*l,y*l,.225*l),.013*l,'Limestone',n=6)
    detail.flush('Yacht • fittings')


def motor_launch(f):
    """A varnished Pettersson boat, straight stem and canoe stern."""
    group('11  •  Motor boats')
    s=facing(f)
    Hull('Launch • hull',f,3.3,.88,.33,[(-.12,0),(.035,0),(0,.9),(0,1.)],['Boot top','Mahogany','Ivory enamel'],
         stem=.05,stern=.3,full=.34,sharp=2.1,sheer=.6,well=.03,deck='Light oak',n=16)
    cabin(f,-.1,.95,.56,.32,.6,'Mahogany',(.17,.13),.25,roof='Ivory enamel',brim=.03)
    cabin(f,-.62,-.1,.62,.32,.8,'Mahogany',(.17,.19),.24,roof='Ivory enamel',brim=.05)
    f.trim(-1.02,0,.35,.62,.52,.05,'Canvas')
    f.line((.72,0,.6),(.72,0,1.05),.012,'Spar varnish',n=4)
    f.line((-.35,0,.84),(-.35,0,.92),.03,'Lamp glass',n=6)
    for x,y,tone in ((-.92,.1,'Ivory enamel'),(-1.12,-.12,'Ferry blue')):
        f.line((x,y,.37),(x,y,.66),.06,tone,.045,6)
        f.line((x,y,.68),(x,y,.78),.038,'Limestone',n=6)
    ensign(f,-1.5,0,.36,.7,.42,3.)
    detail.flush('Launch • fittings')


def regatta(f,l):
    """A broad reach down Strömmen, seen over the masts of af Chapman."""
    group('11  •  Gotland Runt')
    # A matte weave keeps the blue dye legible on the rounded shoulder when
    # indirect and direct light are combined into the phone texture.
    for name,dye,glow in (('Baltic nylon','127eb4',.094),('Ocean nylon','0e4581',.085),
                          ('Buttercup nylon','ffbb27',.133)):
        cloth = surface(name,dye,.81,glow=glow)
        cloth.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .09
    Hull('Racer • topsides',f,l,.282*l,.091*l,
         [(-.15,0),(0,.23),(0,.32),(0,.86),(0,.95),(0,1.)],
         ['Tar','Ivory enamel','Ferry blue','Swedish gold','Mahogany'],
         stem=.052*l,stern=.061*l,full=.55,sharp=1.94,sheer=.27,well=.022,deck='Light oak')
    cabin(f,-.66,.56,.66,.42,.708,'Ivory enamel',(.202,.108),pitch=.285,roof='Weather deck')
    f.trim(-1.27,0,.464,.94,.77,.041,'Mahogany')
    f.trim(-1.27,0,.489,.85,.68,.018,'Tar')
    ensign(f,-.492*l,0,.491,.979,.477,1.71)
    g=Heeled(f,.116)
    def at(x,y,z):
        return g(x*l,y*l,z*l)
    def cord(a,b,tone='Tar',r=.009):
        detail.tube(at(*a),at(*b),r,tone,n=4)
    mast=(.055,0,1.276)
    boom=(-.36,.216,.235)
    detail.tube(at(.074,0,.096),at(*mast),.046,'Flashing',.025)
    cord((.072,0,.229),boom,'Flashing',.036)
    for side in (-1,1):
        cord((.02,.13*side,.095),(.062,0,.95))
        cord((.061,0,.63),(.061,.081*side,.63),'Flashing',.016)
    cord((-.49,0,.116),mast)
    cord((.49,0,.116),(.058,0,1.09))

    def nylon(name,point,nu,nv,palette,colour):
        verts=[at(*point(i/nu,j/nv)) for i in range(nu+1) for j in range(nv+1)]
        faces,tones=[],[]
        for i in range(nu):
            for j in range(nv):
                k=i*(nv+1)+j
                faces.append((k,k+nv+1,k+nv+2,k+1))
                tones.append(colour(i,j))
        mesh(name,verts,faces,palette,True,tones)

    def main(u,v):
        foot=(1-.92*v)*(1+.09*sin(pi*v))
        return (.069-.014*v-.429*foot*u,
                .217*foot*u+.061*foot*sin(pi*u),.243+.998*v+.004*u)
    nylon('Racer • mainsail',main,7,16,['Canvas','Ferry blue'],
          lambda i,j: int(j in (12,14)))
    for v in (.242,.493,.742,.94):
        cord(main(0,v),main(1,v),'Weather deck',.007)
    # The two lower corners have separate sheets. The rounded shoulder
    # rises well beyond the bow and the broad foot curves back round the jib stay.
    def kite(u,v):
        fullness=sin(v*pi)**.79
        span=1-v
        bow=.167*sin(u*pi)*span**.69
        return (.066+(.022+.452*u)*span+.256*fullness*u+.518*bow,
                -.012-(.294-.277*u)*span-.096*fullness-bow,
                1.205-(.961+.077*u)*span-.049*span*sin(u*pi))
    def stripe(i,j):
        if j<2 or j>=21:
            return 1
        if j in (2,15):
            return 3
        if j in (8,9,10):
            return 2
        if j in (7,11):
            return 3
        return int(i<2 or i>11 or j in (3,14))
    nylon('Racer • spinnaker',kite,14,24,
          ['Baltic nylon','Ocean nylon','Buttercup nylon','Canvas'],stripe)
    cord((.47,0,.101),kite(1,0),'Flashing',.019)
    cord((-.326,-.098,.102),kite(0,0),'Hemp')
    cord(kite(.5,1),mast)
    cord(boom,(-.253,0,.113),'Hemp')
    for x,y,shirt in ((-1.78,-.291,'Vermilion'),(-1.316,-.352,'Canvas'),
                      (-.813,-.502,'Buoy orange'),(-.347,-.533,'Vermilion')):
        f.line((x,y,.46),(x+.036,y-.042,.697),.093,shirt,.072)
        f.line((x+.031,y-.04,.689),(x+.067,y-.045,.811),.056,'Peach')
        f.line((x+.061,y-.04,.784),(x+.068,y-.042,.842),.062,'Tar',.045)
        f.line((x+.017,y-.075,.643),(x+.168,y-.13,.524),.034,'Limestone')
    for p,r in ((mast,.05),((.502,0,.118),.043),((-.493,0,.145),.04)):
        detail.tube(at(*p),at(*p)+up*.061,r,'Saloon lantern')
    lamp('Racer • cockpit',f(-1.08,-.18,1.08),7.4,.19,'ffbe78')
    lamp('Racer • foredeck',at(.433,-.337,.149),16.,.65,'ffdda8',at(.294,-.14,.635))
    detail.flush('Racer • crew, sheets and spars')


def taxi_boat(f):
    group('11  •  Motor boats')
    Hull('Taxi boat • hull',f,3.,.95,.36,[(-.12,0),(.05,0),(0,.55),(0,1.)],['Boot top','Ivory enamel','Ferry blue'],
         stem=.5,stern=.05,full=.86,sharp=2.3,sheer=.45,well=.05,deck='Ivory enamel',n=14)
    cabin(f,-.75,.5,.7,.34,.68,'Ivory enamel',(.24,.17),.3,('Nordic glass','Nordic glass','Lamplit cabin'),'Ivory enamel',brim=.03)
    detail.append([f(.5,-.33,.68),f(.5,.33,.68),f(.86,.25,.42),f(.86,-.25,.42)],[(0,3,2,1)],'Nordic glass')
    f.line((-.5,0,.72),(-.55,0,1.02),.015,'Ivory enamel',n=4)
    f.line((-.55,0,1.),(-.55,0,1.06),.03,'Lamp glass',n=6)
    detail.flush('Taxi boat • fittings')


def mooring_buoy(f):
    for a,b,r,tip,tone in ((-.2,.02,.42,.46,'Boot top'),(.02,.2,.46,.46,'Buoy orange'),(.2,.27,.465,.465,'Ivory enamel'),
                           (.27,.4,.46,.4,'Buoy orange'),(.4,.44,.4,.1,'Buoy orange')):
        f.line((0,0,a),(0,0,b),r,tone,tip,16)
    for i in range(10):
        a,b=(.13*Vector((cos(k*pi/5),0,sin(k*pi/5))) for k in (i,i+1))
        f.line((a.x,0,.55+a.z),(b.x,0,.55+b.z),.026,'Wrought iron',n=5)
    detail.flush('Mooring buoy')


def stroller(f,x,y,z,coat,trousers='Tar',h=.42):
    """A passer-by, no more than a coat, a pair of legs and a head from this distance."""
    f.line((x,y,z),(x,y,z+.48*h),.1*h,trousers,.12*h,5)
    f.line((x,y,z+.46*h),(x,y,z+.84*h),.15*h,coat,.1*h,6)
    f.line((x,y,z+.86*h),(x,y,z+h),.068*h,'Peach',.055*h,6)


def kayak(f,paint):
    Hull('Kayak',f,1.55,.26,.1,[(-.03,0),(0,.7),(0,1.)],[paint,'Ivory enamel'],stem=.12,stern=.12,full=.1,
         sharp=1.6,sheer=.5,well=.01,deck=paint,n=10)
    stroller(f,-.05,0,-.05,paint,'Tar',.4)
    f.line((.12,-.52,.22),(.12,.52,.36),.014,'Light oak',n=4)
    for y,z in ((-.5,.22),(.5,.36)):
        f.trim(.12,y,z,.03,.16,.07,'Vermilion')


def gull(p,angle,span):
    """Bent wings and a short body."""
    a=Vector((cos(angle),sin(angle),0))
    b=Vector((-sin(angle),cos(angle),0))
    for side in (-1,1):
        tip,elbow=p+b*side*span*.5-a*.12*span-up*.03*span,p+b*side*span*.24+up*.09*span
        points=[p+a*.09*span,elbow+a*.07*span,tip,elbow-a*.08*span,p-a*.08*span]
        detail.append(points,[(0,1,3,4),(1,2,3)],'Ivory enamel')
        detail.append(points,[(4,3,1,0),(3,2,1)],'Ivory enamel')
    detail.tube(p-a*.2*span,p+a*.17*span,.035*span,'Ivory enamel',.02*span,5)


holm=afloat(1.0,.918,33.,.5)


def skeppsholmen():
    """The island's western corner: coping, a gravel walk, lamps, a red boathouse and old limes on the grass."""
    group('11  •  Skeppsholmen')
    holm.mass(30,-28,-1.03,60,56,1.98,'Holmen gravel')
    random=Random(1782)
    # The south wall turns to the viewer. Granite courses, darker at the waterline.
    for row,(z,h,tones) in enumerate(((-.17,.22,('Paving 0','Paving 1','Paving 2')),(-.4,.23,('Paving 2','Paving 3')),
                                      (-.63,.24,('Tide line',)))):
        for i in range(44):
            holm.trim(-.02+random.uniform(-.012,.012),-.32-(i+.5*(row%2))*.6,z,.3,.588,h-.012,random.choice(tones))
    detail.flush('Holmen • revetment')
    for i in range(52):
        holm.trim(.4+i*.8,-.196,-.02,.79,.448,.17,'Dressed stone')
    for i in range(33):
        holm.trim(.196,-.82-i*.8,-.02,.448,.79,.17,'Dressed stone')
    for i in range(66):
        for j in range(3):
            holm.trim(.72+(i+.5*(j%2))*.62,-.66-j*.47,-.025,.61,.46,.08,'Pavement')
    for i in range(38):
        for j in range(3):
            holm.trim(.66+j*.47,-2.2-(i+.5*(j%2))*.62,-.025,.46,.61,.08,'Pavement')
    detail.flush('Paving and setts')

    def lawn(i,j):
        """Rises gently to the church hill behind the viewer's shoulder, with one rounded corner."""
        a,b=i/34,j/26
        s,v=3.7+38*a,3.65+24*b
        q=max(0.,1-(s-3.7)/2.6)*max(0.,1-(v-3.65)/2.6)
        s,v=s+1.1*q,v+1.1*q
        rise=.035+.95*ease((v-4)/20)+.05*sin(.9*s+.4*v)*ease((v-4)/3)
        return holm(s,-v,rise if i and j else -.02)
    grid_mesh('Orchards',34,26,lambda i,j:lawn(i,26-j),'Holmen lawn')
    for i in range(40):
        holm.trim(4.9+i*.9,-3.6,.01,.89,.11,.1,'Dressed stone')
    for i in range(24):
        holm.trim(3.65,-4.9-i*.9,.01,.11,.89,.1,'Dressed stone')
    for x in (.55,4.2,7.9,11.4,15.,18.8,22.6):
        holm.line((x,-.24,.06),(x,-.24,.23),.09,'Wrought iron',.07,8)
        holm.line((x,-.24,.23),(x,-.24,.28),.12,'Wrought iron',.1,8)
    for dx in (-.15,.15):
        holm.line((-.2,-4.2+dx,-.78),(-.2,-4.2+dx,.02),.022,'Wrought iron',n=5)
    for j in range(5):
        holm.line((-.2,-4.35,-.7+.16*j),(-.2,-4.05,-.7+.16*j),.016,'Wrought iron',n=5)
    for y in (-1.9,-6.6,-9.2):
        holm.trim(-.22,y,-.42,.12,.12,.7,'Bark')
    for x,y,power in ((1.3,-1.5,58),(7.2,-2.05,58),(13.4,-2.05,58),(19.8,-2.05,52),(26.4,-2.05,0),(33,-2.05,0),(2.05,-9.2,54)):
        p=holm(x,y,.02)
        post=city_lamp(*camera_point(p),h=2.0,power=0,rot=holm.angle)
        for slot in post.material_slots:
            if slot.material==city_material('opal'):
                slot.material=material('Quay lantern')
        if power:
            lamp('Holmen light',p+up*1.72,power,.21,'ff9f38')
    for x in (4.3,10.2,16.8):
        bench(holm.offset(x,-3.05,.02,pi))
    # Life ring on its red board.
    holm.line((2.6,-1.95,0),(2.6,-1.95,.62),.024,'Ivory enamel',n=5)
    detail.append([holm(2.6+dx,-1.98,z) for dx,z in ((-.17,.38),(.17,.38),(.17,.76),(-.17,.76))],[(0,1,2,3)],'Vermilion')
    # The boathouse in Falu red, white corner boards and a tiled roof.
    b=holm.offset(18.4,-6.1,.05)
    w,l,h=3.4,2.1,1.35
    b.trim(0,0,h/2,w,l,h,'Falun')
    for x in (-w/2,w/2):
        for y in (-l/2,l/2):
            b.trim(x,y,h/2,.12,.12,h,'Ivory enamel')
    for y in (-1,1):
        detail.append([b(x,y*(l/2+.2),h-.12) for x in (-w/2-.18,w/2+.18)]+[b(x,0,h+.92) for x in (w/2+.18,-w/2-.18)],
                      [(0,1,2,3) if y<0 else (3,2,1,0)],'Clay pantile')
    for x in (-w/2,w/2):
        detail.append([b(x,-l/2,h),b(x,l/2,h),b(x,0,h+.8)],[(0,1,2),(2,1,0)],'Falun')
    for i,x in enumerate((-1.2,-.4,1.15)):
        b.trim(x,-l/2-.01,.78,.36,.05,.5,'Ivory enamel')
        b.trim(x,-l/2-.03,.78,.27,.04,.41,lit[i])
    b.trim(.42,-l/2-.02,.5,.46,.05,.98,'Ivory enamel')
    b.trim(.42,-l/2-.04,.48,.36,.04,.88,'Oxidised copper')
    b.trim(.9,.35,h+1.0,.3,.3,.6,'Porcelain')
    detail.flush('Holmen • boathouse')
    coats=('Swedish blue','Vermilion','Custard','Bottle','Ivory enamel','Falun','Slate','Coral')
    for i,(x,y) in enumerate(((3.0,-1.2),(3.25,-1.38),(5.4,-2.5),(9.1,-1.3),(9.35,-1.1),(11.9,-2.6),(12.2,-2.5),
                              (16.9,-1.7),(20.9,-1.35),(21.2,-1.5),(1.6,-5.4),(1.9,-5.6),(1.1,-11.9),(11.2,-6.4),(11.5,-6.6))):
        stroller(holm,x,y,.02 if y>-4 or x<3 else .09,coats[i*3%8],('Tar','Slate','Basalt')[i%3])
    detail.flush('Holmen • strollers')
    for x,y,h,spread in ((13.4,-6.,3.7,1.75),(22.9,-5.3,4.1,1.8),(27.6,-5.6,4.4,1.75),(6.6,-12.2,3.7,1.8),
                         (14.6,-12.,4.5,1.75),(20.,-11.,4.6,1.85),(10.4,-17.4,4.6,1.8),(16.4,-17.6,4.9,1.8),
                         (22.,-16.8,4.8,1.8)):
        city_tree(*camera_point(holm(x,y,.05+.9*ease((-y-4)/20))),h=h,spread=spread)
    def path(i,j):
        # A gravel path from the gangway up between the trees
        t=i/22
        v=3.62+21*t
        s=10.6+3.4*t+1.3*sin(4.2*t)+(j-.5)*1.05
        return holm(s,-v,.06+.95*ease((v-4)/20)+.05*sin(.9*s+.4*v)*ease((v-4)/3)+.02*sin(pi*(j+.5)/2))
    grid_mesh('Gravel',22,1,lambda i,j:path(i,1-j),'Holmen gravel')
    for x in (6.6,14.2):
        a=holm(x,-3.95,.05)
        city_planter(*camera_point(a),w=1.7,depth=.5,h=.3,mat='timber',rot=holm.angle)
    # Hawsers from the ship to the bollards.
    for a,b in ((chapman(7.0,1.0*facing(chapman),1.75),holm(4.2,-.24,.2)),
                (chapman(-6.9,.8*facing(chapman),1.45),holm(15.,-.24,.2)),
                (chapman(-5.4,1.1*facing(chapman),1.35),holm(7.9,-.24,.2))):
        previous=a
        for i in range(1,9):
            t=i/8
            q=a.lerp(b,t)-up*(.5*t*(1-t))
            detail.tube(previous,q,.017,'Hemp',n=4)
            previous=q
    detail.flush('Holmen • moorings')


# Where the boats lie, as (across the picture, down the picture, heading). The wind blows from the left.
chapman=holm.offset(4.9,1.78,-.5,pi)
outward=afloat(12.9,.702,192.)
ferry=afloat(-5.8,.728,-9.)
racer=afloat(1.72,.711,-17.)
yachts=((afloat(-15.4,.868,222.),3.5,'Mahogany',None),(afloat(-19.4,.70,134.),3.,'Ivory enamel','Ferry blue'),
        (afloat(19.2,.668,226.),2.7,'Ivory enamel','Vermilion'))
launch=afloat(-6.9,.903,168.)
taxi=afloat(11.6,.772,157.)
buoy_at=afloat(-10.4,.812,20.)
paddlers=((afloat(-11.3,.957,24.),'Buoy orange'),(afloat(-13.2,.972,31.),'Funnel buff'))
# x, y, length, beam, strength of the wash, spread of the arms, metres of trail
wakes=[(f.origin,f.angle,l,b,power,spread,trail) for f,l,b,power,spread,trail in (
    (outward,7.8,1.6,.95,.17,24.),(ferry,5.6,1.65,1.,.2,17.),(yachts[0][0],3.2,.7,.42,.16,6.),
    (yachts[1][0],2.8,.6,.4,.16,5.),(yachts[2][0],2.5,.5,.4,.16,4.5),(launch,3.2,.8,.7,.19,9.),
    (taxi,2.9,.95,1.1,.24,15.),(racer,5.12,1.421,.773,.155,12.3))]


def wash(p):
    """Foam and lift from the bow waves and the churned water behind each stern."""
    foam=lift=0.
    for o,angle,l,b,power,spread,trail in wakes:
        dx,dy=p.x-o.x,p.y-o.y
        c,s=cos(angle-yaw),sin(angle-yaw)
        back=l/2-(dx*c+dy*s)
        if not -.35<back<trail: continue
        side=abs(dy*c-dx*s)
        if side>b+spread*back+1.: continue
        fade=1-max(0.,back)/trail
        arm=.5*b*min(1.,(max(0.,back)/(.38*l))**.6)+.05+spread*max(0.,back-.25*l)
        width=.21+.03*back
        crest=exp(-((side-arm)/width)**2)*fade**1.3*min(1.,(back+.35)/.5)
        foam=max(foam,power*crest)
        lift+=.045*power*crest
        if back>.93*l:
            half=.46*b+.045*(back-l)
            churn=ease((half+.16-side)/.3)*fade**1.7*(.6+.4*min(1.,side/half)**2)
            foam=max(foam,1.15*power*churn)
    return min(1.45,1.55*foam),lift


def harbour_water():
    """The swell of water() on a grid that widens with the frame and ends under the quay."""
    wet_stone(sea)
    near,far=-107,5
    nx,ny=250,610
    white=[]
    def swell(i,j):
        d=near+(far-near)*j/ny
        k=lens.scale(d)
        x=(i/nx-.5)*2.06*(24.6+.093*bd.focus*abs(1-lens.pivot*k/bd.focus))/k
        shear=.54*cos(x*.68+d*.33)+.42*sin(.51*x-.43*d)
        gust=.68+.19*sin(.72*x+.6*d)+.13*sin(.33*x-.78*d)
        z=.023*sin(.39*x+1.64*d+shear)+.012*sin(1.17*x-2.36*d+.81*sin(.48*d))
        z+=gust*(.008*sin(1.03*x+6.95*d+2*shear)+.003*sin(2.41*x-13.7*d+cos(x*2)+shear))
        p=xyz(x,d,0)
        foam,lift=wash(p)
        white.append(foam)
        p.z=sea+z*(1-.007*max(0,d))+lift
        return p
    inlet=grid_mesh('Inlet',nx,ny,swell,'Fjord')
    inlet.data.attributes.new(name='Wash',type='FLOAT',domain='POINT').data.foreach_set('value',white)

    nt=material('Fjord').node_tree
    bs=nt.nodes['Principled BSDF']
    nt.nodes['Bump'].inputs['Distance'].default_value=.034
    place=nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    # Lay the fine ripples along the shore.
    turn=nt.nodes.new('ShaderNodeMapping')
    turn.inputs['Rotation'].default_value=(0,0,yaw-.14)
    nt.links.new(place,turn.inputs[0])
    nt.links.new(turn.outputs[0],nt.nodes['Vector Math'].inputs[0])
    def grain(scale,stretch,lo,hi):
        across=nt.nodes.new('ShaderNodeMapping')
        across.inputs['Scale'].default_value=stretch
        across.inputs['Rotation'].default_value=(0,0,yaw)
        nt.links.new(place,across.inputs[0])
        noise=nt.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=scale
        noise.inputs['Detail'].default_value=3.
        nt.links.new(across.outputs[0],noise.inputs[0])
        ramp=nt.nodes.new('ShaderNodeMapRange')
        ramp.interpolation_type='SMOOTHSTEP'
        for slot,v in (('From Min',lo),('From Max',hi)):
            ramp.inputs[slot].default_value=v
        nt.links.new(noise.outputs['Fac'],ramp.inputs[0])
        return ramp
    # Long lanes of ruffled water between smoother ones.
    lanes=grain(1.,(.05,.19,1.),.4,.66)
    lanes.inputs['To Min'].default_value=.1
    lanes.inputs['To Max'].default_value=.2
    nt.links.new(lanes.outputs[0],bs.inputs['Roughness'])
    wash_at=nt.nodes.new('ShaderNodeAttribute')
    wash_at.attribute_name='Wash'
    lace=grain(3.6,(.62,1.5,1.),.27,.73)
    total=nt.nodes.new('ShaderNodeMath')
    total.operation='ADD'
    nt.links.new(wash_at.outputs['Fac'],total.inputs[0])
    nt.links.new(lace.outputs[0],total.inputs[1])
    cover=nt.nodes.new('ShaderNodeMapRange')
    cover.interpolation_type='SMOOTHSTEP'
    cover.inputs['From Min'].default_value=1.
    cover.inputs['From Max'].default_value=1.42
    nt.links.new(total.outputs[0],cover.inputs[0])
    spray=nt.nodes.new('ShaderNodeBsdfDiffuse')
    spray.inputs['Color'].default_value=color('eaf4f2')
    mix=nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(cover.outputs[0],mix.inputs[0])
    nt.links.new(bs.outputs[0],mix.inputs[1])
    nt.links.new(spray.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs['Surface'])


group('10  •  Saltsjön')
harbour_water()
german_church()
steamer()
embankment()
# Keep four-storey blocks at comparable heights the length of Skeppsbron.
# The turn in the quay and the perspective lens supply the foreshortening.
for i,params in enumerate([
    (-23.1,-19.18,5.61,4,'Porcelain','gable','Smoked slate',5.02),
    (-19.18,-15.98,5.94,3,'Wheat','mansard','Black roof',5.02),
    (-15.98,-13.25,5.72,3,'Coral','pediment','Oxidised copper',5.02),
    (-13.25,-10.62,5.99,3,'Saffron','gable','Terracotta',5.02),
    (-10.62,-7.82,6.12,3,'Sunset','mansard','Black roof',5.02),
    (-6.24,-3.09,5.982,3,'Venetian','scroll','Soot'),
    (-3.09,-.716,5.838,3,'Coral','mansard','Smoked slate'),
    (-.716,2.56,5.507,4,'Saffron','gable','Black roof'),
    (2.56,4.123,5.173,2,'Wheat','gable','Soot'),
    (4.123,5.537,5.36,2,'Custard','scroll','Black roof'),
    (5.537,7.791,5.78,3,'Falun','gable','Smoked slate'),
    (7.791,9.647,5.43,3,'Porcelain','mansard','Terracotta'),
    (10.76,13.846,5.95,4,'Wheat','gable','Oxidised copper',5.38),
    (13.846,16.142,5.29,3,'Venetian','round','Black roof',5.38),
    (16.142,19.82,5.76,4,'Peach','gable','Terracotta',5.38),
    (-25.32,-23.1,5.66,3,'Sunset','mansard','Black roof',5.02),
    (19.82,23.32,5.34,4,'Porcelain','mansard','Smoked slate',5.38),
    (23.32,26.73,5.81,4,'Sunset','gable','Black roof',5.38),
    (-28.47,-25.32,5.31,4,'Wheat','gable','Terracotta',5.02),
    (-31.92,-28.47,5.96,4,'Coral','gable','Smoked slate',5.02),
    (26.73,29.617,5.61,3,'Saffron','mansard','Black roof',5.38),
    (29.617,32.593,5.93,3,'Venetian','scroll','Soot',5.38),
    (32.593,35.28,5.421,3,'Porcelain','gable','Terracotta',5.38),
    (-35.26,-31.92,5.482,4,'Porcelain','mansard','Black roof',5.02),
    (-38.58,-35.26,6.101,4,'Saffron','pediment','Smoked slate',5.02),
    (35.28,38.82,5.777,4,'Wheat','mansard','Smoked slate',5.38),
    (38.82,41.77,5.483,3,'Sunset','gable','Black roof',5.38),
]):
    town_house(i,*params)
terrace()
skeppsholmen()
full_rigger(chapman)
archipelago_steamer(outward)
djurgarden_ferry(ferry)
regatta(racer,5.12)
for deck,length,paint,ribbon in yachts:
    sloop(deck,length,paint,ribbon=ribbon)
motor_launch(launch)
taxi_boat(taxi)
mooring_buoy(buoy_at)
group('11  •  Paddlers and gulls')
for deck,paint in paddlers:
    kayak(deck,paint)
for u,top,height,angle,span in ((-4.4,.705,1.3,2.6,.5),(-3.5,.722,1.8,2.9,.46),(-4.9,.738,.8,2.4,.48),(16.6,.70,1.5,3.4,.46),
                                (17.4,.688,2.,3.1,.44),(-7.6,.862,1.2,.4,.5),(-1.9,.956,1.4,.9,.52)):
    gull(afloat(u,top,0.,height).origin,angle,span)
detail.flush('Paddlers and gulls')


# --- The city beyond the front row -----------------------------------------------------------
# Stadsholmen falls away to its western quays. Riddarfjärden opens behind it, between the cliffs
# of Södermalm and the long waterfront of Kungsholmen, as far as Västerbron and Mälaren's woods.
from civic import frieze, lathe, polygon, rings
from mathutils import noise
from numpy import interp


# Beyond this depth everything is part of the painted sky.
PAINT = 96.


def air(d):
    """The share of haze at a depth. One scale for districts, rock and landmarks."""
    return .5*min(1.,max(0.,(d-4)/146))**.75


def small(d):
    """How much a quay, a tree or a boat shrinks with its distance."""
    return float(interp(d,(10,50,80,120,150),(1.,.74,.52,.36,.3)))


class Stadsdel(bd.City):
    """A district on terrain of its own, seen through the common haze.

    skin=True leaves the ground to strand(). Street blocks would hang over the edge of the rock.
    """
    def __init__(self, name, seed, lie, skin=False, **look):
        super().__init__(name,seed,top=.41,**look)
        self.lie, self.haze, self.skin = lie, (4.,0.,150.,.5), skin

    def ground(self, x, d):
        return self.lie(x,d)

    def _floor(self, *block):
        if not self.skin:
            super()._floor(*block)


group('12  •  Riddarfjärden')
fjord = bd.water('Riddarfjärden',near=46.,far=150.,level=-4.6,top=.407,deep='2b566e',
                 haze=(.05,.36),sky=.3,glitter=3.)


# Western shore of the old town, as the depth reached at each x.
def western(x):
    return float(interp(x,(-40,-24,-15,-12,-9,-4,4,13,18,30,60),(3,5,14,27,37,43,46,45,38,40,52)))


def stadsholmen(x, d):
    e = d-.364*x
    crest = float(interp(x,(-22,-9,-4,13,20,40),(1.15,1.,.35,.3,.7,1.)))
    return .24+crest*ease((e-1)/11)-(3.55+crest)*ease((e-11)/32)


# The waterline on either side of the fjord, as x at each depth.
def southern(d):
    return float(interp(d,(6,12,18,26,36,46,56,68,82,98,116,150),
                        (-33,-24,-19,-17.2,-16.8,-17,-16.4,-15.4,-14.2,-13.2,-12.8,-11)))


def northern(d):
    return float(interp(d,(44,52,60,67,70.5,72.5,76,84,90,98,112,126,150),
                        (23,20,17.4,15.4,14.4,7.4,6.2,6.4,9.,7.7,4.9,1.,-1)))


def heights(x, d):
    """Södermalm: a quay, the bare rock face and the plateau of Mariaberget."""
    k, w = small(d), fjord.base(d)
    t = (southern(d)-x)/k
    plateau = float(interp(d,(6,18,30,46,60,80,100,120),(7.9,7.7,6.3,4.6,3.2,1.9,1.2,.7)))
    rise = plateau*(.8*ease((t-1.35)/.75)+.2*ease((t-1.9)/1.5))+.09*plateau*min(3.,max(0.,(t-5)/9))
    return w+.34*k+rise


def malm(x, d):
    """Kungsholmen and Norrmalm: a low quay, then streets that climb a little."""
    k, w = small(d), fjord.base(d)
    t = (x-northern(d))/k
    return w+.32*k+1.5*k*ease((t-3)/22)


def strand(name, shore, side, lie, offsets, finish, near, far):
    """The quay wall and the ground of a shore that recedes from the viewer, in one skin."""
    rows, d = [], near
    while d < far:
        k = small(d)
        edge = side*fjord.lens.reach(d)*1.04
        row = [(shore(d),d,fjord.base(d)-.4*k)]
        for t in offsets:
            x = shore(d)+side*t*k
            if abs(x) > abs(edge):
                x = edge
            z = lie(x,d)
            if side < 0 and 1.4 < t < 4.:
                p = Vector((x*.8,d*1.1,z*.9))
                x += side*k*max(0.,.32+.6*noise.noise(p)+.5*noise.noise(p*2.6))
                z += k*(.4*noise.noise(p*1.9+Vector((3,1,7)))-.2)
            row.append((x,d,z))
        row.append((edge,d,lie(edge,d)))
        rows.append(row)
        d += (.72 if side < 0 else 1.25)*k
    painted = next((i for i,row in enumerate(rows) if row[0][1] > PAINT),len(rows))
    for start,stop in [(i,min(i+10,painted)) for i in range(0,painted,10)]+[
            (i,min(i+10,len(rows)-1)) for i in range(max(0,painted-6),len(rows)-1,10)]:
        b = city_parts()
        part = rows[start:stop+1]
        for p,q in zip(part,part[1:]):
            for i in range(len(p)-1):
                quad = [p[i],p[i+1],q[i+1],q[i]]
                if side < 0:
                    quad.reverse()
                b.face(quad,finish(i,p[i],p[i+1]))
        bd.put(b,name,0.,0.,0.,haze=air(sum(r[0][1] for r in part)/len(part)),paint=stop > painted)


def shimmer(name, lamps, tone='ffb562'):
    """Lamp light on dark water: soft, broken streaks towards the viewer below each (x, d)."""
    lens, vs, fs, share = fjord.lens, [], [], []
    for i,(x,d,reach) in enumerate(lamps):
        u, top = lens.see(x,d,fjord.base(d))
        k = len(vs)
        for j in range(7):
            t, q = j/6, d
            # Walk towards the viewer until the streak is long enough in the frame.
            while lens.see(x,q,fjord.base(q))[1] < top+t*reach/lens.rise:
                q -= .1
            for v in (-1,0,1):
                vs.append(xyz(lens.x+(u+v*(.05+.05*t))/lens.scale(q,fjord.base(q)),q,fjord.base(q)+.03))
                share.append((1-abs(v))*min(1.,.35+4*t)*(1-t)**1.2)
        fs.extend((k+3*j+c,k+3*j+c+1,k+3*j+c+4,k+3*j+c+3) for j in range(6) for c in (0,1))
    mat = surface(name,tone,.5)
    mat.cycles.emission_sampling = 'NONE'
    nt = mat.node_tree
    new, link = nt.nodes.new, nt.links.new
    glow, clear, both, fade, chop, cut, a, b = (new('ShaderNode'+n) for n in (
        'Emission','BsdfTransparent','AddShader','Attribute','TexNoise','MapRange','Math','Math'))
    fade.attribute_name = 'Share'
    a.operation = b.operation = 'MULTIPLY'
    place, spread = new('ShaderNodeNewGeometry'), new('ShaderNodeVectorMath')
    spread.operation, spread.inputs[1].default_value = 'MULTIPLY', (.5,3.1,.5)
    link(place.outputs['Position'],spread.inputs[0])
    link(spread.outputs[0],chop.inputs['Vector'])
    for slot,v in zip(cut.inputs[1:5],(.4,.62,.05,1.)):
        slot.default_value = v
    link(chop.outputs[0],cut.inputs[0])
    link(cut.outputs[0],a.inputs[0])
    link(fade.outputs['Fac'],a.inputs[1])
    link(a.outputs[0],b.inputs[0])
    strength = b.inputs[1]
    for moment, phase in moments:
        key(strength,'default_value',dict(night=.95,dusk=.6,evening=.03,dawn=.12,day=0.)[phase],moment)
    glow.inputs[0].default_value = color(tone)
    link(b.outputs[0],glow.inputs[1])
    link(glow.outputs[0],both.inputs[0])
    link(clear.outputs[0],both.inputs[1])
    link(both.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    ob = mesh('Valley • '+name,vs,fs,mat,True)
    ob.data.attributes.new('Share','FLOAT','POINT').data.foreach_set('value',share)
    ob.visible_shadow = ob.visible_diffuse = False


def turned(a, u, v):
    """A point u along and v out from side a of a tower. Side 0 looks towards the viewer."""
    return u*cos(a)+v*sin(a), u*sin(a)-v*cos(a)


def pane(b, a, u, v, z, w, h, tone, x=0., y=0., steps=4):
    """A round-headed opening on side a, v from the axis at (x, y)."""
    r = min(w/2,h*.45)
    outline = [(-w/2,0),(w/2,0)]+[(w/2*cos(i*pi/steps),h-r+r*sin(i*pi/steps)) for i in range(steps+1)]
    points = [(turned(a,u+p,v),z+q) for p,q in outline]
    b.face([(x+p[0],y+p[1],q) for p,q in points],tone)


def city_hall(h):
    """Stadshuset: the square tower with its lantern and three crowns, and two wings on the water."""
    b = city_parts()
    m = h/106
    brick, light = '98432c', 'b86a4c'
    lathe(b,0,0,[(-.1*h,12.2*m),(0,11.9*m),(74*m,10.2*m),(74*m,10.9*m),(77*m,10.9*m),(77*m,9.6*m)],brick,4,pi/4)
    for k in range(4):
        a = k*pi/2
        for j in range(9):
            for u in (-3.4,0,3.4):
                pane(b,a,u*m,(8.52-.0163*7*(j+.8))*m,(6+7.2*j)*m,1.25*m,3.6*m,'cool',steps=2)
        for u in (-3.7,-1.25,1.25,3.7):
            pane(b,a,u*m,7.35*m,66.5*m,1.7*m,6*m,'smoke',steps=2)
    # The copper lantern stands open on slender columns.
    lathe(b,0,0,[(77*m,4.7*m),(87*m,4.7*m)],'39423f',8,pi/8)
    for k in range(12):
        b.vertical(6.4*m*cos(k*pi/6),6.4*m*sin(k*pi/6),77*m,87*m,.62*m,'copper',n=4)
    lathe(b,0,0,[(87*m,8.4*m),(88.6*m,8.4*m),(91.5*m,4.2*m),(95.5*m,4.*m),(96*m,4.9*m),(99*m,1.6*m),
                 (102*m,.5*m)],'copper',12)
    for k in range(3):
        a = k*2*pi/3-pi/2
        x, y = 2.5*m*cos(a), 2.5*m*sin(a)
        b.tube((0,0,100*m),(x,y,102*m),.35*m,'bronze',n=4)
        lathe(b,x,y,[(101.6*m,1.45*m),(103*m,1.6*m),(105.6*m,2.3*m)],'ffc53d',6)
    # South front to the left of the tower, east front to the right, and the blue hall behind them.
    wall = bd.facade(brick,5.4*m,8.4*m,pane=(.34,.62),frame=light,glass=('2a2c33','7d8794'),lit=.34)
    for x,y,w,l,t in ((-52,20,92,27,27),(-6,62,27,80,24),(-88,58,26,78,24),(-48,84,66,30,30)):
        b.block(x*m,y*m,t*m/2,w*m,l*m,t*m,wall)
        run, deep = max(w-l,3), max(l-w,3)
        frieze(b,x*m,y*m,[(t*m,(w+2.4)*m,(l+2.4)*m),((t+10)*m,run*m,deep*m)],'copper')
    for i in range(13):
        pane(b,0,(-12-6.6*i)*m,-6.2*m,0,4.6*m,8.6*m,'smoke')
        b.vertical((-8.7-6.6*i)*m,6*m,0,8*m,.7*m,'stone',n=5)
    for i in range(9):
        pane(b,pi/2,(29+8*i)*m,7.7*m,2*m,3.6*m,9*m,'honey' if i%3==1 else 'cool')
    for x,y in ((-96,8),(-52,7.5),(6,100),(-28,7.5)):
        lathe(b,x*m,y*m,[(24*m,3.6*m),(36*m,3.4*m),(37*m,4.4*m),(41*m,3.4*m),(44*m,1.2*m),(50*m,.2*m)],'copper',8)
    # Garden terrace with its stone steps down to the water.
    b.block(-46*m,-14*m,-3*m,118*m,40*m,7*m,'stone')
    b.block(-46*m,-13*m,.6*m,104*m,26*m,.8*m,'6f8a4c')
    for x in (-20,-72):
        b.vertical(x*m,-26*m,0,15*m,1.1*m,'stone',.8*m,n=8)
        b.block(x*m,-26*m,17*m,2.2*m,2.2*m,4*m,'bronze')
    return b


def openwork_spire(h):
    """Riddarholmskyrkan: brick nave, burial chapels and the cast-iron lattice of its spire."""
    b = city_parts()
    m = h/90
    brick = 'b4694f'
    b.block(0,-27*m,8*m,23*m,56*m,16*m,brick)
    b.add([(x*m,y*m,z*m) for y in (-56,1) for x,z in ((-12.5,15.6),(12.5,15.6),(0,29))],
          [(0,2,5,3),(1,4,5,2)],'3c4146')
    b.face([(-11.5*m,-55*m,15.6*m),(11.5*m,-55*m,15.6*m),(0,-55*m,28*m)],brick)
    lathe(b,0,-55*m,[(0,10*m),(15*m,10*m),(15*m,10.8*m),(24*m,1*m)],brick,8,pi/8)
    for s in (-1,1):
        for i in range(5):
            pane(b,s*pi/2,s*(-49+10*i)*m,11.6*m,3*m,4*m,10*m,'cool',steps=2)
        for y in (-42,-18):
            b.block(s*16*m,y*m,6*m,11*m,13*m,12*m,'d9b38c')
            lathe(b,s*16*m,y*m,[(12*m,7*m),(17*m,5.4*m),(20*m,2*m),(24*m,.3*m)],'copper',8,pi/8)
    lathe(b,0,6*m,[(-.1*h,8.4*m),(44*m,8.1*m),(44*m,9*m),(46*m,9*m)],brick,4,pi/4)
    for k in range(4):
        a = k*pi/2
        for u in (-2.4,2.4):
            pane(b,a,u*m,5.95*m,29*m,2.6*m,11*m,'smoke',y=6*m,steps=2)
        pane(b,a,0,6*m,14*m,2.4*m,8*m,'cool',y=6*m,steps=2)
        x, y = turned(a,5.6*m,5.6*m)
        lathe(b,x,6*m+y,[(43*m,1.4*m),(50*m,1.3*m),(57*m,.15*m)],'iron',4,pi/4)
    def at(k, t):
        r = 6.6*m*(1-t)+.25*m*t
        return r*cos(k*pi/4+pi/8), 6*m+r*sin(k*pi/4+pi/8), (45+42*t)*m
    levels = (0,.17,.34,.51,.68,.85,1.)
    for k in range(8):
        b.tube(at(k,0),at(k,1),.62*m,'iron',.3*m,n=4)
        for i,(p,q) in enumerate(zip(levels,levels[1:])):
            b.tube(at(k,p),at(k+1,p),.34*m,'iron',n=3)
            if i < 4:
                b.tube(at(k,p),at(k+1,q),.26*m,'iron',n=3)
    b.tube((0,6*m,86*m),(0,6*m,90*m),.3*m,'bronze',n=4)
    return b


def islet(w, l, rise=.4):
    """Riddarholmen: the quay, the square around the church and its palaces."""
    b = city_parts()
    n = 26
    shore = [((1+.05*sin(5*k*2*pi/n))*w/2*cos(k*2*pi/n),(1+.04*sin(3*k*2*pi/n))*l/2*sin(k*2*pi/n)) for k in range(n)]
    rings(b,[[(x,y,-.5) for x,y in shore],[(x,y,rise) for x,y in shore]],'a4998a')
    b.face([(.9*x,.88*y,rise+.02) for x,y in shore],'b9ad9b')
    for x,y,a,c,h,turn,tone,roof in (
            (-4.6,.8,3.4,1.7,1.75,.25,'f2dcae','4c5157'),(-2.,2.9,3.2,1.6,1.6,-.1,'e7b98a','7c4a3c'),
            (-1.9,-1.9,2.1,1.5,1.45,.3,'f3e8d2','4c5157'),(1.9,3.6,3.4,1.6,1.55,.05,'e9c48c','6f9384'),
            (4.9,2.6,2.6,1.6,1.4,-.5,'f0dfc0','4c5157')):
        wall = bd.facade(tone,.26,.36,pane=(.42,.6),lit=.34)
        c1, s1 = cos(turn), sin(turn)
        def at(u, v, z):
            return x+u*c1-v*s1, y+u*s1+v*c1, z
        ring = [(-a/2,-c/2),(a/2,-c/2),(a/2,c/2),(-a/2,c/2)]
        for (u,v),(i,j) in zip(ring,ring[1:]+ring[:1]):
            b.face([at(u,v,0),at(i,j,0),at(i,j,h),at(u,v,h)],wall)
        low = [at(u*1.05,v*1.1,h) for u,v in ring]
        top = [at(u*.62,v*.12,h+.55) for u,v in ring]
        for k in range(4):
            b.face([low[k],low[(k+1)%4],top[(k+1)%4],top[k]],roof)
        b.face(top,roof)
    for k in range(30):
        a = k*2*pi/30
        x, y = .93*w/2*cos(a), .9*l/2*sin(a)
        if y < 1.5:
            r = .34+.07*sin(3.7*k)
            lathe(b,x,y,[(rise,.1*r),(rise+.7*r,.95*r),(rise+1.5*r,.8*r),(rise+2.1*r,.12*r)],
                  ('4f6a3a','5f7a43','47603a')[k%3],6,k)
    return b


def royal_palace(pitch, storey):
    """Kungliga slottet: four plain storeys, a flat roof behind a balustrade and the royal flag."""
    b = city_parts()
    nx, ny, n = 24, 14, 4
    w, l, h = nx*pitch, ny*pitch, n*storey
    wall = bd.facade('cb9468',pitch,storey,pane=(.42,.62),frame='ecd9bb',lit=.24)
    trim = 'e4c9a6'
    b.block(0,0,h/2-.75*h,w,l,2.5*h,wall)
    for z,o,t in ((1.02*storey,.05,.06),(h,.16,.13),(h+.42*storey,.05,.07)):
        for a,span,deep in ((0,w,l),(pi/2,l,w),(pi,w,l),(-pi/2,l,w)):
            x, y = turned(a,0,deep/2)
            b.block(x,y,z,*((span+2*o,2*o) if abs(cos(a)) > .5 else (2*o,span-2*o)),t,trim)
    b.block(0,0,h+.05*storey,w-.3,l-.3,.12*storey,'6d8f80')
    for a,span,deep,count in ((0,w,l,34),(pi/2,l,w,20),(-pi/2,l,w,20)):
        for i in range(count):
            x, y = turned(a,((i+.5)/count-.5)*span,deep/2+.02)
            b.block(x,y,h+.2*storey,.09,.09,.4*storey,trim)
    # Centre piece with its columns, and the low wings towards the water.
    b.block(0,-l/2-.1,h/2,6*pitch,.3,h*1.02,trim)
    for i in range(6):
        b.vertical((i-2.5)*pitch,-l/2-.34,1.05*storey,h*.97,.1*pitch,'f0dcbc',n=6)
    for i in range(5):
        for z in (1.25,2.3,3.2):
            pane(b,0,(i-2)*pitch,l/2+.262,z*storey,.44*pitch,.62*storey,'cool',steps=2)
    for s in (-1,1):
        b.block(s*(w/2-2*pitch),-l/2-3*pitch,.9*storey,4*pitch,6*pitch,1.8*storey,wall)
        b.block(s*(w/2-2*pitch),-l/2-3*pitch,1.84*storey,4.4*pitch,6.4*pitch,.14*storey,trim)
    z = h+.5*storey
    b.vertical(0,0,z-.4*storey,z+1.25*storey,.04,'joinery',n=5)
    for i in range(6):
        a, c = .03+i*.14, .03+(i+1)*.14
        sway = lambda u: (.05*sin(5*u),z+(1.2-.12*u)*storey)
        (y,t),(v,q) = sway(a), sway(c)
        g = .46*storey
        for lo,hi in ((0,.4),(.6,1)):
            b.face([(a,y,t-g*hi),(c,v,q-g*hi),(c,v,q-g*lo),(a,y,t-g*lo)],'Swedish gold' if i==2 else 'Swedish blue')
        b.face([(a,y,t-g*.6),(c,v,q-g*.6),(c,v,q-g*.4),(a,y,t-g*.4)],'Swedish gold')
    b.lattice = pitch,storey,nx,ny
    return b


def katarina_lift(h, run):
    """Katarinahissen: the dark lattice shaft and the footbridge to the top of the cliff at -x."""
    b = city_parts()
    w, deep, top = .15*h, .1*h, .86*h
    steel = '35383d'
    corner = [(-w/2,-deep/2),(w/2,-deep/2),(w/2,deep/2),(-w/2,deep/2)]
    for x,y in corner:
        b.vertical(x,y,-.2*h,top,.011*h,steel,n=4)
    n = 7
    for j in range(n):
        z, t = top*j/n, top*(j+1)/n
        for p,q in zip(corner,corner[1:]+corner[:1]):
            b.tube((*p,t),(*q,t),.006*h,steel,n=3)
            b.tube((*p,z),(*q,t),.0045*h,steel,n=3)
            b.tube((*q,z),(*p,t),.0045*h,steel,n=3)
    b.vertical(-.03*h,0,0,top,.018*h,'6d6152',n=6)
    b.vertical(.035*h,0,0,top,.018*h,'6d6152',n=6)
    b.block(0,0,top+.02*h,1.3*w,1.5*deep,.04*h,steel)
    b.block(0,0,top+.075*h,1.12*w,1.24*deep,.07*h,'8a7a66')
    for a,span,out in ((0,1.12*w,.63*deep),(pi/2,1.24*deep,.565*w)):
        for i in range(5):
            b.face([(*turned(a,((i+.5)/5-.5)*span*.92+q*.076*span,out),top+z*h) for q,z in
                    ((-1,.052),(1,.052),(1,.1),(-1,.1))],'amber')
    frieze(b,0,0,[(top+.11*h,1.34*w,1.5*deep),(top+.14*h,.6*w,.5*deep),(top+.145*h,.02*w,.02*deep)],'copper')
    b.vertical(0,0,top+.13*h,h,.006*h,'bronze',n=4)
    # Footbridge with the long, lit restaurant hanging below it.
    b.block(-run/2,0,top,run,.75*deep,.014*h,steel)
    for y in (-.36*deep,.36*deep):
        for z in (top-.05*h,top+.035*h):
            b.tube((0,y,z),(-run,y,z),.005*h,steel,n=4)
        for i in range(12):
            x, u = -run*i/12, -run*(i+1)/12
            b.tube((x,y,top-.05*h),(u,y,top+.035*h),.0035*h,steel,n=3)
            b.tube((u,y,top-.05*h),(u,y,top+.035*h),.0035*h,steel,n=3)
    b.block(-.36*run,0,top-.082*h,.46*run,.7*deep,.062*h,'5a5249')
    for i in range(14):
        x = -.36*run+((i+.5)/14-.5)*.45*run
        b.face([(x+u*.0125*run,-.352*deep,top+z*h) for u,z in ((-1,-.098),(1,-.098),(1,-.064),(-1,-.064))],'amber')
    return b


def brewery(l):
    """Münchenbryggeriet: a fortress of red brick at the foot of the rock."""
    b = city_parts()
    m = l/110
    brick = bd.facade('a8482f',4.6*m,6.*m,pane=(.4,.6),frame='c9785a',lit=.3)
    for x,y,w,d,h in ((-34,0,44,26,25),(6,-3,38,30,33),(40,0,32,24,24)):
        b.block(x*m,y*m,h*m/2-6*m,w*m,d*m,(h+12)*m,brick)
        b.block(x*m,y*m,(h+1)*m,(w+2)*m,(d+2)*m,2.2*m,'c9785a')
        frieze(b,x*m,y*m,[((h+2)*m,w*m,d*m),((h+9)*m,.7*w*m,.12*d*m)],'4f5a5c')
        for u in (-.34,0,.34):
            polygon(b,[((x+u*w-4.4)*m,h*m),((x+u*w+4.4)*m,h*m),((x+u*w+4.4)*m,(h+5)*m),((x+u*w)*m,(h+11)*m),
                       ((x+u*w-4.4)*m,(h+5)*m)],(y-d/2-1.3)*m,3*m,'a8482f')
    for x,y,h in ((-13,-16,38),(25,-16,38),(56,-11,30)):
        lathe(b,x*m,y*m,[(-8*m,3.6*m),(h*m,3.4*m),(h*m,4.2*m),((h+2)*m,4.2*m)],'a8482f',8)
        lathe(b,x*m,y*m,[((h+2)*m,4.4*m),((h+12)*m,.2*m)],'copper',8)
    b.vertical(36*m,8*m,0,52*m,2.*m,'a8482f',1.5*m,n=8)
    return b


def cliff_house(h):
    """Laurinska huset and its neighbours: gables and pointed copper turrets on the edge of the rock."""
    b = city_parts()
    m = h/38
    wall = bd.facade('b5523a',3.2*m,3.9*m,pane=(.42,.58),frame='e2b595',lit=.36)
    for x,y,w,d,t,g in ((-13,2,17,16,21,11),(3,0,16,18,25,12),(18,3,15,15,19,9)):
        b.block(x*m,y*m,t*m/2-3*m,w*m,d*m,(t+6)*m,wall)
        for s,f in ((-1,1),(1,-1)):
            e = [((x-w/2)*m,t*m),((x+w/2)*m,t*m),((x+.28*w)*m,(t+.5*g)*m),(x*m,(t+g)*m),((x-.28*w)*m,(t+.5*g)*m)]
            b.face([(u,(y+s*(d/2+.2))*m,z) for u,z in e][::f],'b5523a')
        b.add([((x+u*(w/2+.5))*m,(y+v*d/2)*m,(t+(g-.4)*(1-abs(u)))*m) for v in (-1,1) for u in (-1,0,1)],
              [(0,1,4,3),(1,2,5,4)],'4a5458')
    for x,y,t,r in ((-22,-5,24,3.4),(11.5,-9,29,3.8),(26,-4,21,3.)):
        lathe(b,x*m,y*m,[(-3*m,r*m),(t*m,r*m),(t*m,1.25*r*m),((t+1)*m,1.25*r*m)],'c4674b',8,pi/8)
        lathe(b,x*m,y*m,[((t+1)*m,1.3*r*m),((t+4)*m,.8*r*m),((t+12)*m,.05*r*m)],'copper',8,pi/8)
        for a in (-pi/4,0,pi/4):
            pane(b,a,0,.94*r*m,(t-5)*m,1.5*m,3.4*m,'honey',x*m,y*m,steps=2)
    return b


surface('Bridge lamp','4a4b50',.5,glow=5).node_tree.nodes['Principled BSDF'].inputs[
    'Emission Color'].default_value = color('ffb765')


def western_bridge(length, h):
    """Västerbron: two shallow steel arches under a humped roadway, with viaducts at both ends."""
    b = city_parts()
    steel, stone = '3b564e', 'a4998a'
    w, n = .035*length, 48
    def road(s):
        return h*(.6+.4*(1-(2*s-1)**2))
    def at(s):
        return (s-.5)*length
    for i in range(n):
        s, t = i/n, (i+1)/n
        for y,f in ((-w/2,1),(w/2,-1)):
            b.face([(at(s),y,road(s)-.075*h),(at(t),y,road(t)-.075*h),(at(t),y,road(t)+.03*h),(at(s),y,road(s)+.03*h)][::f],steel)
        b.face([(at(s),-w/2,road(s)),(at(t),-w/2,road(t)),(at(t),w/2,road(t)),(at(s),w/2,road(s))],'77767a')
        b.face([(at(s),w/2,road(s)-.075*h),(at(t),w/2,road(t)-.075*h),(at(t),-w/2,road(t)-.075*h),(at(s),-w/2,road(s)-.075*h)],steel)
    spans = ((.2,.49),(.52,.83))
    for a,c in spans:
        for y in (-.42*w,.42*w):
            def bow(q):
                s = a+(c-a)*q
                return at(s), y, .1*h+(road(s)-.13*h)*(1-(2*q-1)**2)
            arc = [bow(i/14) for i in range(15)]
            for p,q in zip(arc,arc[1:]):
                b.tube(p,q,.05*h,steel,n=4)
            for i,p in enumerate(arc[1:-1]):
                z = road(p[0]/length+.5)-.07*h
                if z-p[2] > .06*h:
                    b.tube(p,(p[0],y,z),.017*h,steel,n=3)
    for s in (.2,.505,.83):
        b.block(at(s),0,.02*h,.03*length,1.3*w,.36*h,stone)
        b.block(at(s),0,(road(s)-.07*h)/2,.011*length,.9*w,road(s)-.07*h,stone)
    for s in (.02,.065,.11,.155,.875,.92,.965):
        b.block(at(s),0,(road(s)-.07*h)/2-.2*h,.009*length,.8*w,road(s)+.33*h,stone)
    for i in range(25):
        s = (i+.5)/25
        b.block(at(s),-w/2,road(s)+.13*h,.003*length,.02*h,.04*h,'Bridge lamp')
    return b


# Södermalm first: rock, then what stands along its edge.
group('12  •  Södermalm')
ROCK = '6f5d53','5b4d48','82705f'
def rock_or_street(i, p, q):
    if i < 3:
        return ('857a6c','a99b88','a99b88')[i]
    if i < 13:
        lump = noise.noise(Vector((p[0]*.6,p[1]*.6,p[2]*.9)))
        crack = noise.noise(Vector((p[0]*2.1,p[1]*2.4,p[2]*.5)))
        return '4f6237' if lump > .3 or i > 10 and lump > -.1 else ROCK[int((crack+1)*7.3)%3]
    return '6f7c4d' if noise.noise(Vector((p[0]*.23,p[1]*.2,4.))) > -.12 else '9a9080'
strand('Mariaberget',southern,-1,heights,(0,.5,1.35,1.46,1.57,1.68,1.8,1.92,2.05,2.25,2.6,3.,3.6,6.,11.,20.,34.),
       rock_or_street,6.,121.)
soder = Stadsdel('Södermalm',1639,heights,skin=True,near=14.,far=118.,shrink=.3,turn=-.22,storey=.98,pitch=.62,
                 cell=(11.,9.),street=.5,start=8.,paint=PAINT)


def edge(d, t):
    return southern(d)-t*small(d)


bd.put(katarina_lift(8.6,6.6),'Katarinahissen',-14.,17.,.1,.42,haze=air(17.)*.7)
soder.put(cliff_house(3.5),edge(47,5.),47.,.2,name='Mariaberget • Laurinska huset',haze=air(47.)*.8,flood=.15)
soder.put(bd.church(3.5,spires=2,wall='a5553c',trim='c98a6c',roof='9a4a35',head='helm',slim=.95,nave=.6),
          edge(84,8.),84.,.35,name='Högalidskyrkan',haze=air(84.)*.7,flood=.4)
soder.reserve(-25.5,20.5,6.,5.,.3)
soder.put(bd.domed(6.,4.4,wall='e9c27c',cap='3b4a4a',turrets=4,wings=1.,portico=False),
          -26.8,26.,.3,name='Katarina kyrka',haze=air(26.)*.8,flood=.22)
bd.put(brewery(4.6),'Münchenbryggeriet',edge(77,1.1),77.,fjord.base(77.)+.2,-.62,haze=air(77.)*.7,flood=.12)
for j in range(70):
    d = 12+j*1.45
    r = small(d)
    soder.tree(edge(d,.95+.1*sin(j)),d,.36*r)
    if j%2:
        soder.tree(edge(d,4.6+.7*sin(j*2.4)),d,.42*r)
    if j%4 == 1:
        soder.spark(edge(d,.3),d,1.2)
SODER_ROOFS = '3f4247','a8553c','4c4f56','8c4636','3b3e43','6f9384'
soder.fill(kinds=('old','quarter','quarter'),where=lambda x,d: x < edge(d,5.2),
           walls=('f0cf96','e7b27f','efe2c8','d98d6b','e3c39a','c9775a'),roofs=SODER_ROOFS,
           floors=(3,4,4,5),roof=('gable','mansard','hip'),rise=.42,parks=.08,squares=0.,leafy=.6,lit=.34,lamps=2)
soder.stats()

# Kungsholmen and Norrmalm.
group('12  •  Kungsholmen')
def quay_or_street(i, p, q):
    return ('958b7d','c2b49e','8a9465','9b9186')[min(i,3)]
strand('Norr Mälarstrand',northern,1,malm,(0,.7,1.4,2.4,4.,7.,12.,20.,34.),quay_or_street,44.,128.)
norr = Stadsdel('Kungsholmen',1911,malm,skin=True,near=44.,far=126.,shrink=.36,turn=.24,storey=.46,pitch=.4,
                cell=(12.5,10.4),street=.5,start=43.,paint=PAINT)
norr.reserve(7.6,80.,8.,7.,-.62)
bd.put(city_hall(4.9),'Stadshuset',8.,79.,fjord.base(79.)+.36,-.62,haze=air(79.)*.6,flood=.42)
norr.put(bd.church(7.,wall='b06a4c',trim='c98a6c',roof='4c4f56',cap='copper',head='needle',slim=.75),
         27.,60.,.7,name='Klara kyrka',haze=air(60.)*.8,flood=.3)
for k in range(5):
    norr.put(bd.skyscraper(4.1,.55,1.4,style='ribbon',tone='c9d3d6',pitch=.16,storey=.19,podium=False),
             35.+k*2.05,66.+k*.6,.55,name='Hötorget',haze=air(68.))
for k,(x,d,h) in enumerate(((39.5,104.,4.4),(42.,106.,3.7))):
    norr.put(bd.skyscraper(h,1.05,1.05,style='stone',crown='notch',tone='a08a78',pitch=.21,storey=.2,podium=False),
             x,d,.5,name='Norra Tornen',haze=air(104.))
norr.put(bd.domed(1.7,1.2,wall='f0e3cc',portico=False,wings=1.),17.8,88.,.3,name='Kungsholms kyrka',haze=air(88.),flood=.3)
norr.put(bd.tower(2.5,.85,wall='b98a6c',cap='copper',head='tiers',storeys=4),13.2,92.,.3,name='Rådhuset',
         haze=air(92.)*.8,flood=.3)
for j in range(80):
    d = 46+j*1.02
    norr.tree(northern(d)+1.05*small(d),d,.42*small(d))
    if j%3 == 0:
        norr.spark(northern(d)+.35*small(d),d,1.5)
norr.fill(kinds=('quarter',),where=lambda x,d: x > northern(d)+2.3*small(d),
          walls=('f1e2c4','e8c79b','dcae86','f4ecdc','d9c0a2','cf9a78'),roofs=('4c4f56','55595c','8c5546','6f9384','5f5350'),
          floors=(4,5,5,6),roof=('mansard','mansard','flat','gable'),rise=.3,parks=.09,squares=0.,leafy=.55,lit=.34,lamps=2)
norr.stats()

# The old town itself, between the front row and its western quays.
group('12  •  Stadsholmen')
gamla = Stadsdel('Gamla stan',1252,stadsholmen,near=2.,far=62.,shrink=.5,turn=.43,storey=1.2,pitch=.78,
                 cell=(11.4,9.4),street=.42,start=-16.)
gamla.reserve(-.14,7.17,2.5,2.5,-.523)
gamla.reserve(1.38,9.8,5.4,3.6,1.048)
gamla.reserve(-.9,3.9,3.6,4.4,.364)
# Slottsbacken is the open slope between the palace, Storkyrkan and the quay.
gamla.reserve(17.4,17.5,16.,11.,.25)
gamla.reserve(9.6,15.5,3.4,7.,.25)
gamla.put(royal_palace(.44,1.32),17.2,28.,.18,name='Kungliga slottet',haze=air(28.)*.8,flood=.2,sink=.2)
storkyrkan = bd.tower(7.6,1.62,wall='e0a050',trim='f0dcb4',head='helm',cap='copper',share=.68,storeys=4,clock=False)
for k in range(4):
    for r,out,tone in ((.36,.87,'bronze'),(.3,.885,'22303c')):
        storkyrkan.face([(*turned(k*pi/2,r*cos(i*pi/8),out),3.34+r*sin(i*pi/8)) for i in range(16)],tone)
    for u,z in ((.13,.12),(-.05,.22)):
        a, c = turned(k*pi/2,-.03,.9), turned(k*pi/2,.03,.9)
        e, g = turned(k*pi/2,u+.02,.9), turned(k*pi/2,u-.02,.9)
        storkyrkan.face([(*a,3.34),(*c,3.34),(*e,3.34+z),(*g,3.34+z)],'ffc53d')
gamla.put(storkyrkan,10.2,21.,.3,name='Storkyrkan',haze=air(21.)*.8,flood=.45)
for j in range(22):
    # Lime trees on Logården and a double row up the slope.
    gamla.tree(11.6+j*.62,14.2+.42*(j*.62)-1.1*(j%2),.62)
bd.put(islet(15.,11.),'Riddarholmen',2.6,55.,fjord.base(55.),.1,haze=air(55.)*.8,flood=.06)
bd.put(openwork_spire(6.7),'Riddarholmskyrkan',3.2,54.,fjord.base(54.)+.4,.45,haze=air(54.)*.6,flood=.4)
bd.put(bd.tower(2.3,1.5,wall='f3ead6',trim='e4d6bb',head='tent',cap='55595c',share=.74,sides=16,storeys=3,clock=False),
       'Birger Jarls torn',-3.9,52.6,fjord.base(52.6)+.4,haze=air(53.)*.8,flood=.3)
# Black tin on most of the old town, then copper and a few roofs of red tin and tile.
GAMLA_ROOFS = '363a40','44423f','3d4147','4a4643','33373d','44423f','5f8a78','6f9a84','a8452f','b5573a'
gamla.fill(kinds=('old',),where=lambda x,d: d-.364*x > 1.2 and d < western(x)-1.,
           walls=('f0b868','e59a55','f3dcae','d9805c','f0c98c','c96a4c','ead9bd','e8a88a'),
           roofs=GAMLA_ROOFS,
           floors=(3,4,4,4),old=('gable','gabled','gable'),rise=.62,parks=0.,squares=0.,leafy=.5,lit=.46,lamps=0,
           paving='a3968a',apron=.4)
gamla.stats()


def seamed(mat, pitch, course, depth):
    """Standing seams or rows of tiles, drawn along the slope of whatever roof has this material."""
    nt = mat.node_tree
    base = nt.nodes['Principled BSDF'].inputs['Base Color']
    def node(kind, *values, **options):
        n = nt.nodes.new('ShaderNode'+kind)
        for k,v in options.items():
            setattr(n,k,v)
        for slot,v in zip(n.inputs,values):
            if isinstance(v,(int,float,tuple)):
                slot.default_value = v
            elif v is not None:
                nt.links.new(v,slot)
        return n
    geo = node('NewGeometry')
    eave = node('VectorMath',geo.outputs['True Normal'],(0.,0.,1.),operation='CROSS_PRODUCT').outputs[0]
    eave = node('VectorMath',eave,operation='NORMALIZE').outputs[0]
    along = node('VectorMath',eave,geo.outputs['Position'],operation='DOT_PRODUCT').outputs['Value']
    height = node('SeparateXYZ',geo.outputs['Position']).outputs[2]
    shade = None
    for value,step,edge in ((along,pitch,.3 if course else .13),(height,course,.24)):
        if not step:
            continue
        wave = node('Math',node('Math',value,step,operation='DIVIDE').outputs[0],operation='FRACT').outputs[0]
        line = node('MapRange',node('Math',node('Math',wave,.5,operation='SUBTRACT').outputs[0],
                                    operation='ABSOLUTE').outputs[0],.5-edge,.5,0.,1.).outputs[0]
        shade = line if shade is None else node('Math',shade,line,operation='MAXIMUM').outputs[0]
    dark = node('MapRange',shade,0.,1.,1.06,1-depth).outputs[0]
    tinted = node('VectorMath',base.links[0].from_socket,None,operation='SCALE')
    nt.links.new(dark,tinted.inputs['Scale'])
    nt.links.new(tinted.outputs[0],base)


# Tiles and folded tin on the near roofs, and someone at home behind every other dormer.
evening = Random(77)
finished = set()
for ob in [o for o in sc.objects if o.name.startswith(('Gamla stan • blocks','Södermalm • blocks'))]:
    slots = [m.name for m in ob.data.materials]
    for mat in ob.data.materials:
        tone = mat.name.removeprefix('Distance • ').split()[0]
        if mat.name in finished or tone not in GAMLA_ROOFS+SODER_ROOFS:
            continue
        finished.add(mat.name)
        clay = int(tone[:2],16) > 1.4*int(tone[2:4],16)
        seamed(mat,*(.24,.3,.34) if clay else (.46,0.,.42))
    if 'Town • cool' in slots:
        ob.data.materials.append(city_material('amber'))
        for face in ob.data.polygons:
            if face.material_index == slots.index('Town • cool') and evening.random() < .55:
                face.material_index = len(slots)
for x,d,power in ((-2.9,5.6,26),(4.6,14.6,26),(8.4,17.,34),(13.4,17.6,44),(20.6,19.6,44),(-9.4,11.4,26)):
    lamp('Gamla stan • lykta',xyz(x,d,stadsholmen(x,d)+2.1),power,.4,'ffb469')

group('12  •  Riddarfjärden')
shimmer('Lantern light',[(northern(d)-.1,d,1.1) for d in (72.6,76.,80.,84.,88.,92.,96.5,101.,106.,111.,117.,123.)]
        +[(southern(d)+.1,d,1.) for d in (66.,71.,76.,81.,87.,93.,99.,106.,113.)]
        +[(-6.9+x,119.4,r) for x,r in ((-4.7,.5),(-3.3,.8),(-2.2,.6),(-.8,.9),(.3,.55),(1.7,.75),(2.6,.5),(4.3,.7))]
        +[(x,49.9,.8) for x in (-3.2,-.4,7.6)])

# Västerbron closes the fjord. The woods of Bromma and Ekerö lie behind it.
group('12  •  Mälaren')
bd.put(western_bridge(12.4,2.05),'Västerbron',-6.7,120.,fjord.base(120.),.12,haze=.24,paint=True,sky=.1)
bd.hills('Långholmen',[(-31,.3),(-8,.32),(-5.6,.3),(-4.2,.18),(-3.2,.0),(31,0)],d=128.,foot=.4108,haze=.36,woods=('3b5440','5d7046'),canopy=.1,seed=3)
bd.hills('Bromma',[(-31,.4),(-21,.5),(-14,.3),(-8,.44),(-5,.36),(-2.6,.16),(-.6,.2),(1.6,.42),(4,.5),(7,.3),(11,.52),(15,.34),(22,.5),(31,.4)],
         d=165.,foot=.4075,haze=.4,sky=.08,woods=('35503f','4f6748'),canopy=.1,seed=5)
bd.hills('Ekerö',[(-31,.8),(-18,.62),(-10,.86),(-6.5,.74),(-3,.9),(1,.6),(6,.82),(9.5,.64),(14,.9),(19,.66),(25,.95),(31,.7)],
         d=195.,foot=.4075,haze=.6,sky=.16,woods=('3a5548','50685a'),canopy=.05,seed=8)
for kind,l,u,top,turn,hull in (('ferry',2.5,1.9,.4335,.35,'f2ede2'),('ferry',2.3,-3.3,.4295,2.8,'f2ede2'),
                               ('sail',.95,-1.9,.4425,.5,'f2ede2'),('sail',.8,-4.6,.4245,2.4,'f2ede2'),
                               ('sail',.75,1.9,.4215,.7,'f2ede2'),('tug',.9,-5.4,.4365,.4,'8f3a2c'),
                               ('sail',.6,-2.6,.4185,.3,'f2ede2')):
    x, d = fjord.spot(u,top)
    fjord.put(bd.ship(l,kind,hull=hull),x,d,turn,name='Riddarfjärden • '+kind)
