"""Skeppsbron, Gamla Stan. The German Church and an archipelago steamer."""

from random import Random
from hillside import aim_camera, foliage

# Look over the steamship's upper deck towards the courtyards. The long
# lens holds the waterline and Tyska kyrkan in the same portrait crop.
distance = 258
angle = 10.75
aim_camera(xyz(0,-distance*cos(angle*pi/180),3.56+distance*sin(angle*pi/180)),angle,368)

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


def flag(p,height,width,phase):
    """The hoist is five units to the vertical bar on a 16 by 10 field."""
    rod(p,p+up*height,.019,'Limestone',.013)
    ball(p+up*(height+.031),(.039,)*3,'Vasa gold')
    root=p+up*(height-.08)
    def silk(i,j):
        t,v=i/32,j/20
        wave=sin(t*7.4+phase-.97*v)+.28*sin(t*15.4+phase)
        return root+xyz(.914*t+.031*wave*t,.165*wave*t,-.625*(1-v)-t*(.25+.083*wave))*width
    banner=grid_mesh('Svenska flaggan',32,20,silk,['Swedish blue','Swedish gold'])
    banner['breeze'] = 1.0
    for face in banner.data.polygons:
        i,j=divmod(face.index,20)
        face.material_index=int(10<=i<14 or 8<=j<12)
    for v in [0,20]:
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
    shell(promenade,1.90,1.951,'Light oak')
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
    quay.mass(2.75,12.11,-1.24,89.5,24,2.44,'Putty')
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
    group('11  •  Courtyard gardens')
    for s,v,h in [(-14.43,11.543,2.81),(-11.32,12.34,3.31),(-3.21,10.98,2.46),
                  (2.64,10.987,2.753),(12.79,9.977,2.136)]:
        city_tree(*camera_point(quay(s,v,.031)),h=h,spread=.972,well=True)
        if s<10:
            bench(quay.offset(s-.058,v-.794,.029))
    for s,v in [(-7.49,10.127),(-5.423,6.674),(4.611,10.114),(12.164,6.116)]:
        city_lamp(*camera_point(quay(s,v,.041)),h=1.873,power=5.234,rot=quay.angle)
    detail.flush('Courtyard benches')


def lantern_cupola(x,d,z,r,angle):
    turret=Frame(xyz(x,d,z),angle)
    taper(turret,0,.544,r,r*.832,'Oxidised copper')
    taper(turret,.511,.084,r*.972,r*.919,'Copper edge')
    taper(turret,.596,.319,r*.548,r*.548,'Copper shadow')
    for i in range(8):
        a=i*pi/4
        u,v=r*.61*cos(a),r*.61*sin(a)
        turret.line((u,v,.596),(u,v,.916),.026,'Lime')
    taper(turret,.902,.163,r*.746,r*.396,'Copper edge')
    taper(turret,1.05,.293,r*.412,.029,'Oxidised copper')
    gilded_cross(turret,1.317,.274)


def rooftops():
    # Leave a gap in the inner courtyards so the church clock stays visible.
    group('11  •  Lanes of Gamla Stan')
    for x,w,eave,angle,wall,roof,cover in [
            (-22.19,2.89,1.992,-.184,'rose','gable','tile'),
            (-19.02,3.67,2.173,.14,'cream','hip','zinc'),
            (-15.37,3.48,1.836,.05,'ochre','gable','redtile'),
            (-12.21,2.66,1.231,-.29,'rose','front','slate'),
            (-9.949,2.32,2.029,.29,'brick','gable','slate'),
            (-7.13,2.79,2.041,.454,'sandstone','mansard','slate'),
            (-4.49,2.43,1.554,.155,'rose','hip','copper'),
            (-2.17,2.23,1.617,.098,'ochre','front','tile'),
            (.208,2.06,1.224,.189,'cream','hip','zinc'),
            (2.07,1.753,1.642,.38,'ochre','gable','redtile'),
            (4.767,3.34,2.345,-.357,'cream','mansard','slate'),
            (7.62,2.429,1.827,.114,'rose','hip','tile'),
            (10.18,2.184,2.101,.55,'white','gable','slate'),
            (13.88,4.68,2.32,.139,'sandstone','hip','copper'),
            (17.142,2.471,1.699,-.383,'redbrick','hip','slate'),
            (19.58,2.181,1.761,-.316,'rose','gable','tile'),
            (22.083,2.76,2.113,.153,'ochre','mansard','slate'),
            (-25.438,3.21,2.112,-.11,'ochre','hip','tile'),
            (-28.89,3.12,1.677,.183,'white','gable','slate'),
            (25.594,3.71,2.432,.216,'white','hip','slate'),
            (29.637,3.81,2.36,.16,'rose','gable','tile'),
            (33.216,3.04,2.48,.154,'ochre','hip','zinc'),
            (-32.213,3.29,2.137,.206,'cream','mansard','slate'),
            (-35.536,3.16,1.746,-.097,'rose','hip','tile'),
            (36.499,3.23,2.33,.231,'cream','gable','tile'),
            (39.684,3.17,2.241,.203,'rose','hip','slate')]:
        d=3.043+.218*x+.13*max(0,x-22)+.23*max(0,x-33)
        h=3.56+eave-.075*d
        rise=.777+min(.319,w*.094)
        city_house(x,d,quay.origin.z,w,2.646,h-quay.origin.z,wall,roof,angle,floors=4,bays=round(w/.618),
                   roof_h=rise,roof_mat=cover,detail=1,dormers=round(w/1.11),chimney=w<3)
        if x==4.767: lantern_cupola(x,d,h+rise-.211,.284,angle)
        if x==-15.37: lantern_cupola(x,d,h+rise-.211,.316,angle)
    detail.flush('Rooftop lanterns')

    group('11  •  Linden crowns')
    grove=Random(429)
    def hill(x,d):
        crest=.237*sin(.822*x)+.316*sin(.47*x+.217*d)+.161*cos(1.44*x)
        return .142+(2.771+crest)*exp(-((d-17.114)/5.562)**2)-max(0,d-19.5)*.28
    grid_mesh('Orchards',285,53,lambda i,j:
              xyz(i*.311-43.947,j*.419+6,hill(i*.311-43.947,j*.419+6)),'Meadow')
    for x,d,top in [(-22.769,13.533,4.59),(-21.554,12.762,5.744),(-20.41,11.448,5.375),
                    (20.327,11.729,4.756),(21.474,12.972,5.264),(22.934,12.535,5.581),
                    (-24.93,12.43,5.72),(-27.6,14.12,5.24),(-29.89,11.64,5.88),
                    (25.477,13.118,5.29),(27.44,14.6,4.953),(29.94,14.32,5.364),
                    (32.383,15.448,5.94),(34.69,15.22,5.371),
                    (-33.25,13.17,5.86),(-36.21,12.78,5.14),
                    (36.84,16.84,5.38),(39.18,18.65,5.1)]:
        base=hill(x,d)-.064
        city_tree(x,d,base,top-base,spread=1.192)
    for i in range(33):
        x=-19.45+i*1.218+grove.uniform(-.341,.359)
        d=grove.uniform(9.53,14.96)
        if -1.79<x<4.63 and d<12.639:
            d+=3.49
        crest=3.283+.524*sin(.52*x)+.397*cos(x*1.46)+grove.uniform(-.42,.568)
        top=3.76+(crest-.1685*d)/.9857
        z=hill(x,d)-.062
        city_tree(x,d,z,top-z,spread=grove.uniform(.971,1.282))
    # Younger lime trees below the taller crowns leave a dense green edge
    # on the skyline, while keeping the belfry and the palace in clear air.
    lime=Batch([foliage('Linden '+h,h) for h in ('637047','899356','777d3d','b7aa54','475941')])
    for i in range(27):
        x=-19.21+i*1.473+grove.uniform(-.35,.342)
        d=grove.uniform(15.61,18.344)
        h=2.924+.411*cos(x*.643)-.1685*d
        z=3.76+h/.9857+grove.uniform(-.138,.456)
        root=xyz(x,d,hill(x,d)-.126)
        fork=root.lerp(xyz(x,d,z),.54)
        detail.tube(root,fork,.047,'Bark',.031)
        for _ in range(5):
            radius=grove.uniform(.42,.86)
            center=xyz(x+grove.uniform(-.56,.56),d+grove.uniform(-.85,.85),
                       z-grove.uniform(.314,.836))
            detail.tube(fork,center,.028,'Bark',.017)
            for k in range(8):
                a=k*2.399
                bud=center+xyz(.474*cos(a),.474*sin(a),grove.uniform(-.31,.417))*radius
                detail.tube(center,bud,.013,'Bark',.005,5)
                for _ in range(33):
                    t=grove.uniform(0,2*pi)
                    vec=xyz(cos(t),sin(t),grove.uniform(-.51,.879))*radius
                    offset=grove.uniform(-.051,.233)
                    tip=bud+vec*(offset+grove.uniform(.17,.241))
                    lime.leaf(bud,tip,radius*.082,t+1.57-yaw,
                              grove.choice([0,1,2,2,3,4,4]),radius*.054)
    detail.flush('Linden branches')
    lime.flush('Linden canopy')['breeze'] = .31


sea=-1.052
quay=Frame(xyz(0,-11.96,.306),.349)
surface('Hemp','bd9969',.64)
group('10  •  Saltsjön')
water(sea,setback=distance-focus)
inlet=material('Fjord').node_tree
inlet.nodes['Bump'].inputs['Distance'].default_value=.034
inlet.nodes['Principled BSDF'].inputs['Roughness'].default_value=.119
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
rooftops()

# The old town continues uphill through copper, slate and terracotta
# roofs. Keep the clock face on the lower side of the central saddle.
from city_districts import District

group('12  •  Old town beyond the lindens')
box(xyz(0,29,-.86),(108,22,1.74),'Putty',0,-yaw)
for i,(d,turn,veil) in enumerate(((21.55,.104,.09),(27.3,-.066,.173),(34.81,.034,.306))):
    quarter = District('Old town lanes',1788+i,veil)
    r = quarter.rng
    x = -49.
    while x < 49:
        w = r.uniform(2.35,4.34)
        mid = x+w/2
        x += w + r.uniform(.015,.286)
        if (i == 1 and abs(mid+10.35)<w*.5+1.25 or
                i == 2 and abs(mid-12.3)<w*.5+4.9):
            continue
        n = r.choice((4,5,5,6))
        grade = .68*sin(mid*.37-i*.57)+.32*cos(mid*.79)-1.74*exp(-.063*mid**2)
        h = 4.81+grade+(n-5)*.74-i*.25
        quarter.house(mid,d+.412*cos(mid*.316)+turn*4,.01,w,3.52,h,n,
                      r.choice(('ochre','rose','redbrick','stone','cream','white','sandstone')),
                      r.choice(('slate','tile','copper','slate','redtile','zinc')),turn,
                      style=r.choice(('gable','hip','hip','front')), dormers=i<2,
                      chimneys=r.choice((1,2)))
    if i==1:
        # A second belfry to the west of Tyska kyrkan.
        quarter.lantern(-10.35,d,.01,7.94,1.61,'ochre',rot=turn)
    if i==2:
        quarter.house(12.3,d,.01,9.65,4.68,5.34,4,'sandstone','copper',turn,
                      style='hip',rise=1.16,bays=12,dormers=True,chimneys=2)
        for side in (-1,1):
            quarter.lantern(12.3+side*3.92,d-1.85,.01,7.32,1.29,'cream',dome=True)
