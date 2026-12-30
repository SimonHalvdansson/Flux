"""Leipzig • the Markt and the astronomic clock.

The clock, the arcades, the hall and the paving share one metre grid.
Local x runs south along the square, y east through the Rathaus portal.
Blocks outside the market have smaller successive district scales.
"""
from math import atan2, hypot, radians
from random import Random
from city_districts import District
from city_kit import roof_light, roof_trim
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from hillside import TreeSpan, aim_camera, foliage, key, lighting, moments

incline=11.6
distance=252.2
eye=xyz(0,-distance*cos(radians(incline)),5.5+distance*sin(radians(incline)))
aim_camera(eye,incline,sky_distance=480)
import backdrop as bd
lens=bd.Lens()
square=.219
hall=(.319,4.161)
axis=radians(26.131)
scale=.3128
tower=(-15.373,-6.464)
portal=-10.8
front=-8.972


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def site(x,y,z):
    return *move(*hall,axis,x*scale,y*scale),square+z*scale


def rathaus(p,label,x=0,y=0,z=0,a=0):
    ob=p.draw(label,*site(x,y,z),axis+a)
    ob.scale=(scale,)*3
    return ob


def rail(p,x,y,z,X,Y,Z,r,m,n=5):
    p.tube((x,y,z),(X,Y,Z),r,m,n=n)


def pane(p,x,y,z,w,h,m):
    p.add([(x+u,y,z+v) for u,v in [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]],[(0,1,2,3)],m)


def bond(name,light,dark,w,h,stone=False):
    m=city_bond(surface(name,light,.742,texture=(dark,(2.212,2.023,2.416),.021)),stone)
    tex=next(n for n in m.node_tree.nodes if n.type=='TEX_BRICK')
    tex.inputs['Brick Width'].default_value=w
    tex.inputs['Row Height'].default_value=h
    return m


def panel(p,x,y,z,w,L,h,m):
    p.block(x,y,z+h*.5,w,L,h,m)


def vault(p,x,y,z,rx,rz,w,ceiling,length,m,n=12):
    # A masonry spandrel with a continuous soffit. The opening stays
    # empty all the way to the back wall of the arcade.
    row=[(x+w*.5,z),(x+rx,z)]
    row.extend((x+rx*cos(i*pi/n),z+rz*sin(i*pi/n)) for i in range(1,n+1))
    row.append((x-w*.5,z))
    vs=[]
    faces=[]
    for j,(u,h) in enumerate(row):
        k=len(vs)
        vs.extend([(u,y,h),(u,y,ceiling),(u,y+length,ceiling),(u,y+length,h)])
        if j:
            for a in range(4):
                faces.append((k-4+a,k-4+(a+1)%4,k+(a+1)%4,k+a))
    faces.extend(((3,2,1,0),(k,k+1,k+2,k+3)))
    p.add(vs,faces,m)


surface('Marigold','ffdd99',.739,texture=('daa05d',(.817,.693,.621),.018))
surface('Stair yellow','ffe9b2',.748,texture=('e1ab71',(.821,.613,.614),.019))
surface('Limestone','ffe6bd',.699,texture=('dac19c',(2.179,2.881,1.737),.015))
surface('Rochlitz','bc7255',.729,texture=('834232',(.695,.469,.397),.018))
surface('Rose granite','cc9776',.689,texture=('915845',(1.731,1.727,1.156),.022))
surface('Smalt','35587d',.481,.293,('163655',(1.391,.891,.965),.009))
surface('Lapislazuli','183554',.395,.468,('0b1730',(.671,.461,.828),.006))
surface('Leaf gold','ffcf55',.324,.667,('c8872b',(.897,1.386,1.289),.008),glow=.174)
surface('Wrought iron','364149',.437,.658,('222635',(.314,.617,.822),.013))
surface('Turret copper','669e86',.454,.492,('325f59',(.227,.718,.164),.026))
surface('Sheet copper','487669',.397,.574,('224346',(.513,.822,.217),.011))
surface('Old pewter','70787e',.464,.511,('393f4a',(.662,1.314,.483),.017))
surface('Ashlar','b5a494',.781,texture=('917564',(.429,.718,.891),.022))
surface('Dark oak','5c392b',.693,texture=('331e18',(2.781,1.176,.247),.018))
surface('Recess','342932',.717,texture=('141215',(.616,1.411,1.413),.016))
surface('Joinery','ecd4b1',.69,texture=('caab86',(.381,1.693,1.172),.017))
surface('Bookstall','ffc674',.311,.179,('994327',(4.561,2.497,.814),.014),glow=1.648)
surface('Restaurant','ffcf87',.298,.161,('a76a35',(3.415,2.122,1.727),.007),glow=1.259)
surface('Lantern','fff2bb',.358,.12,glow=4.975)
bond('Crown tiles','c64b2e','8e3024',.327,.219)
bond('Pantiles','de6734','913623',.281,.231)
bond('Red granite','b7795a','985039',1.921,.513,True)
bond('Pedestal','b1967c','806954',1.223,.627,True)
glazing=['cool','smoke','Lapislazuli','curtain','smoke','amber','honey']
glass=Random(3675)

group('09  •  From Markt to Naschmarkt')
# Two unequal series of stone arcades flank the passage through the
# block. The stair turret is beside the entrance, not behind the door.
left,right=portal-2.816,portal+2.816
sides=[(-46.6,left,7),(right,46.6,11)]


def pier(p,x,y):
    for z,w,h,m in [(.015,.812,.379,'Pedestal'),(.386,.774,.331,'Rochlitz'),
                    (.713,.687,1.627,'Rose granite'),(2.318,.851,.127,'Rochlitz')]:
        panel(p,x,y,z,w,.75,h,m)


def gallery(a,b,n,label,x=0,y=0,rot=0,end=False):
    p=city_parts()
    bay=(b-a)/n
    w=bay*.5-.343
    edge=-10.273 if not end else 0
    wall=edge+2.146
    for j in range(n+1):
        pier(p,a+j*bay,edge+.361)
    for j in range(n):
        u=a+(j+.5)*bay
        vault(p,u,edge,2.413,w,1.873,bay,4.977,.723,'Rose granite')
        archivolt(p,u,edge-.092,2.411,w-.009,1.864,.227,.143,'Rochlitz',12)
        for k in (0,1,2):
            t=pi*(.221+.279*k)
            archivolt(p,u,edge-.141,2.411,w-.059,1.814,.317,.173,
                      'Limestone',2,t-.057,t+.057)
        arch(p,u,wall-.016,.081,bay-.719,4.261,1.726,'Dark oak')
        arch(p,u,wall-.047,.209,bay-1.081,3.981,1.555,
             glass.choice(['Bookstall','Restaurant','amber','honey','curtain']))
        for s in (-1,1):
            panel(p,u+s*bay*.132,wall-.102,.127,.106,.133,3.809,'Dark oak')
        panel(p,u,wall-.111,2.418,bay-.984,.164,.193,'Dark oak')
        if not end:
            rail(p,u,edge+1.123,3.812,u,edge+1.123,4.813,.043,'Wrought iron')
            lathe(p,u,edge+1.123,[(3.351,.137),(3.826,.293)],'Lantern',6)
            lathe(p,u,edge+1.123,[(3.824,.331),(4.016,.112)],'Wrought iron',6)
    panel(p,(a+b)*.5,edge+1.048,4.782,b-a,2.314,.291,'Rochlitz')
    panel(p,(a+b)*.5,edge+.113,4.956,b-a+.271,.621,.223,'Limestone')
    panel(p,(a+b)*.5,edge+.311,5.158,b-a+.311,.952,.087,'Old pewter')
    # Iron parapet and panels of the gallery facing the square.
    rail(p,a,edge+.118,6.306,b,edge+.118,6.306,.056,'Wrought iron')
    rail(p,a,edge+.118,5.544,b,edge+.118,5.544,.032,'Wrought iron')
    for j in range(5*n+1):
        u=a+j*bay/5
        p.vertical(u,edge+.118,5.138,6.347,.047 if j%5 else .118,
                   'Wrought iron',n=5)
        if j%5==0:
            p.vertical(u,edge+.118,6.331,6.512,.147,'Leaf gold',.061,n=5)
    # A hair higher at the ends, where the corner piers of two arcades meet.
    rathaus(p,label,x,y,.008 if end else 0,rot)


p=city_parts()
for a,b,n in sides:
    start=max(-44.371,a)
    stop=min(44.371,b)
    panel(p,(start+stop)*.5,.533,-.213,stop-start,17.28,5.191,'Rochlitz')
    gallery(a,b,n,'Rathaus • Markt loggia')
for s in (-1,1):
    gallery(-9.721,9.723,4,'Rathaus • end gallery',s*46.608,0,s*pi*.5,True)
# The passage is barrel-vaulted and continuous from one side to the other.
vault(p,portal,-8.166,2.193,2.619,2.277,right-left,5.173,17.381,'Rose granite',16)
for s in (-1,1):
    panel(p,portal+s*2.716,.519,0,.216,17.291,2.939,'Pedestal')
    panel(p,portal+s*2.818,-9.483,.012,.929,2.673,2.476,'Rochlitz')
    lathe(p,portal+s*2.817,-10.858,[(.137,.58),(.562,.56),(.729,.446),
          (.817,.338),(2.111,.308),(2.196,.381),(2.328,.482)],'Limestone',10)
    for q in (-1,1):
        u=portal+s*2.817+q*.268
        rail(p,u,-10.892,2.228,u,-11.317,2.228,.231,'Rose granite',9)
        rail(p,u,-11.317,2.228,u,-11.339,2.228,.12,'Leaf gold',9)
vault(p,portal,-10.749,2.374,2.391,1.94,5.671,4.919,2.656,'Rochlitz',16)
archivolt(p,portal,-10.926,2.371,2.391,1.941,.282,.233,'Limestone',14)
for i in range(11):
    t=pi*(i+.5)/11
    archivolt(p,portal,-10.996,2.371,2.476,2.027,.183,.114,
              'Rose granite',2,t-.071,t+.071)
panel(p,0,.103,4.938,93.176,18.15,7.214,'Marigold')
for z,w,d,h,m in [(5.17,93.37,18.39,.293,'Rose granite'),
                  (5.813,93.34,18.48,.238,'Rochlitz'),
                  (10.493,93.498,18.445,.218,'Rochlitz'),
                  (10.772,93.267,18.421,.495,'Smalt'),
                  (11.264,93.474,18.573,.204,'Rose granite'),
                  (11.504,93.738,18.862,.262,'Limestone'),
                  (11.781,94.041,19.162,.276,'Rochlitz')]:
    panel(p,0,.103,z,w,d,h,m)
rathaus(p,'Rathaus • porch and upper storey')

group('10  •  The six market gables')
def window(p,x,y,z,w,h,pane_mat=None,trim='Rochlitz',light='Joinery',rich=False):
    pane_mat=pane_mat or glass.choice(glazing)
    pane(p,x,y-.011,z,w,h,trim)
    pane(p,x,y-.032,z+.063*h,w*.833,h*.851,pane_mat)
    panel(p,x,y-.092,z-.067,w+.241,.238,.139,trim)
    if rich:
        for s in (-1,1):
            panel(p,x+s*w*.463,y-.054,z,w*.091,.149,h,trim)
        panel(p,x,y-.094,z+h-.069,w+.196,.253,.141,trim)
        panel(p,x,y-.049,z+.051*h,.059,.121,h*.908,light)
        panel(p,x,y-.057,z+.667*h,w*.844,.119,.063,light)


def facade(p,width,bays,z,height,y):
    step=width/bays
    for j in range(bays):
        u=step*(.5+j)-width*.5
        if y<0 and abs(u+13.362)<6.02: continue
        for s in (-1,1):
            window(p,u+s*step*.197,y,z,step*.338,height,rich=True)


def gable(p,w,z,H,levels,deep=False):
    """Corniced, rolled shoulders with a curled leaf at each step."""
    h=H/(levels+.632)
    u=w/(levels+.129)*.483
    for i in range(levels):
        W=w-2*u*i
        b=z+h*i
        panel(p,0,.351,b,W,.733,h+.047,'Marigold')
        panel(p,0,.297,b-.037,W+.262,1.173,.146,'Rochlitz')
        panel(p,0,.246,b+.115,W+.194,.947,.104,'Limestone')
        n=max(1,round(W/3.198)) if deep else (2 if i<1 else 1)
        for j in range(n):
            a=(.5+j)*W/n-W*.5
            window(p,a,-.053,b+.307*h,min(1.38,W*.541/n),h*.532,rich=i==0)
        for s in (-1,1):
            a=s*(W*.5-.238)
            panel(p,a,-.097,b+.184,.267,.271,h-.227,'Rose granite')
            # A shallow curved quadrant turns one cornice into the next.
            if i:
                for j in range(6):
                    t=j*pi/12
                    T=(j+1)*pi/12
                    def curl(angle):
                        return (a+s*u*(1-cos(angle)),-.199,b+.212+h*.682*(1-sin(angle)))
                    X,y,Z=curl(t)
                    A,Y,B=curl(T)
                    rail(p,X,y,Z,A,Y,B,.091,'Rochlitz',5)
                    p.add([(X,0,b+.112),(A,0,b+.112),(A,0,B),(X,0,Z)],
                          [(0,1,2,3) if s>0 else (3,2,1,0)],'Marigold')
            if i<levels-1:
                rail(p,a,-.134,b+.8*h,a,-.326,b+.8*h,.164,'Rochlitz',8)
                rail(p,a,-.318,b+.8*h,a,-.361,b+.8*h,.081,'Limestone',8)
                p.vertical(a,.281,b+.941*h,b+1.138*h,.142,'Rose granite',.071,n=7)
    b+=h
    W+=.191
    panel(p,0,.263,b-.017,W,.937,.164,'Rochlitz')
    polygon(p,[(-W*.5,b+.132),(W*.5,b+.132),(0,z+H)],-.167,.834,'Marigold')
    for s in (-1,1):
        rail(p,s*.512*W,-.221,b+.149,0,-.221,z+H,.119,'Rochlitz',5)
    rail(p,0,-.173,b+.197*h,0,-.293,b+.197*h,.137,'Rose granite',8)
    p.vertical(0,.181,z+H-.159,z+H+.519,.091,'Leaf gold',.032,n=6)


p=city_parts()
facade(p,92.613,17,6.436,3.536,front)
# The gold inscription follows the deep blue frieze beneath the eaves.
for i in range(174):
    x=(i-86.5)*.531
    if i%11 in (0,10): continue
    pane(p,x,-9.134,10.883,glass.uniform(.114,.229),.267,'Leaf gold')
    if i%4==1:
        pane(p,x,-9.135,10.886,.426,.056,'Leaf gold')
for s in (-1,1):
    p.block(s*46.426,-8.894,8.294,.389,.538,4.483,'Rochlitz')
rathaus(p,'Rathaus • council chamber windows')

# Continuous tiled main roof, parallel to the long face.
p=city_parts()
eaves=12.016
ridge_top=22.829
profile=[(-9.604,eaves),(9.695,eaves),(0,ridge_top)]
p.add([(q*46.598,y,z) for q in (-1,1) for y,z in profile],
      [(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],'Crown tiles')
rail(p,-46.723,0,ridge_top,46.724,0,ridge_top,.146,'Pantiles',8)
for x in [-36.382,-25.712,-1.438,12.573,25.681,39.333]:
    W=8.394
    q=city_parts()
    gable(q,W,eaves,7.293,2)
    rathaus(q,'Rathaus • curled dormer',x,-9.468)
    # The two cheek walls turn back into the main roof.
    p.add([(x+a,y,z) for y in (-9.061,-2.224)
           for a,z in [(-.431*W,12.346),(.431*W,12.346),(0,18.867)]],
          [(1,4,5,2),(2,5,3,0)],'Crown tiles')
    for s in (-1,1):
        panel(p,x+s*3.018,-6.793,12.134,.186,4.528,1.372,'Marigold')
    rail(p,x,-9.112,18.871,x,-2.393,18.871,.119,'Pantiles',6)
for x in [-42.624,-30.731,-21.352,-6.11,5.738,18.887,32.561,44.471]:
    for j,z in enumerate([14.633,18.834]):
        y=-9.604*(ridge_top-z)/(ridge_top-eaves)-.481
        panel(p,x,y+.545,z-.414,1.413,1.381,1.157,'Crown tiles')
        panel(p,x,y-.178,z-.263,.866,.073,.91,'Recess')
        frieze(p,x,y+.687,[(z+.721,1.812,2.019),(z+1.253,.129,1.329)],'Crown tiles')
for x in [-39.379,-21.937,3.963,20.536,34.231]:
    panel(p,x,1.644,19.318,1.64,1.162,3.742,'Rose granite')
    panel(p,x,1.644,22.857,1.967,1.398,.331,'Rochlitz')
rathaus(p,'Rathaus • red tile pitches')
for s in (-1,1):
    p=city_parts()
    facade(p,17.843,4,6.362,3.633,0)
    gable(p,19.471,eaves,12.416,4,True)
    for j in range(33):
        if j%7: pane(p,(j-16)*.516,-.147,10.873,.163,.282,'Leaf gold')
    rathaus(p,'Rathaus • stepped end',s*46.748,0,0,s*pi*.5)

group('11  •  The astronomical clock')
def stair(p,z0,z1,r,m):
    outline=[(-2.916,-3.615),(2.916,-3.615),(4.138,-1.746),(4.138,1.746),
             (2.916,3.615),(-2.916,3.615),(-4.138,1.746),(-4.138,-1.746)]
    rings(p,[[(x*r,y*r,h) for x,y in outline] for h in (z0,z1)],m)


def dial(p,x,y,z,r):
    panel(p,x,y,z-r,2*r,.181,2*r,'Smalt')
    for side in (-1,1):
        panel(p,x+side*r,y-.118,z-r,.129,.176,2*r,'Leaf gold')
        panel(p,x,y-.119,z+side*r-.074,2*r+.067,.174,.148,'Leaf gold')
    for k,t,m in [(1,.174,'Leaf gold'),(.933,.216,'Lapislazuli'),(.703,.246,'Leaf gold'),
                  (.632,.284,'Smalt'),(.525,.308,'Lapislazuli')]:
        rail(p,x,y-.114,z,x,y-t,z,r*k,m,36)
    for i in range(12):
        a=i*pi/6
        if i%3==0: marks=[-.094,.094]
        elif i%3==1: marks=[0]
        else: marks=[-.127,0,.127]
        for v in marks:
            rail(p,x+r*.722*sin(a)+v*cos(a),y-.264,z+r*.722*cos(a)-v*sin(a),
                 x+r*.901*sin(a)+v*cos(a),y-.264,z+r*.901*cos(a)-v*sin(a),
                 .053,'Leaf gold',4)
        # Stars around the centre.
        rail(p,x+r*.188*sin(a),y-.342,z+r*.188*cos(a),
             x+r*.336*sin(a+.133),y-.342,z+r*.336*cos(a+.133),.066,'Leaf gold',4)
    for i in range(4):
        a=pi*(.25+.5*i)
        u=x+r*1.118*sin(a)
        v=z+r*1.118*cos(a)
        rail(p,u,y-.122,v,u,y-.232,v,.291,'Leaf gold',9)
        rail(p,u,y-.194,v,u,y-.314,v,.149,'Rochlitz',9)
    for a,L in ((-.946,.618),(.978,.848)):
        X,Z=r*sin(a),r*cos(a)
        rail(p,x-X*.213,y-.411,z-Z*.213,x+X*L,y-.411,z+Z*L,.098,'Leaf gold',6)
        rail(p,x+X*.47,y-.367,z+Z*.47,x+X*.47,y-.454,z+Z*.47,.182,'Leaf gold',7)
    rail(p,x,y-.278,z,x,y-.493,z,.436,'Leaf gold',12)
    # The moon ball sits above the dial in its own dark surround.
    rail(p,x,y,z+r+.047,x,y-.448,z+r+.047,.541,'Wrought iron',12)
    lathe(p,x,y-.517,[(z+r-.337,.118),(z+r+.039,.384),
                      (z+r+.419,.123)],'Leaf gold',10)


def onion(p,profile,cover,rib,n):
    lathe(p,0,0,profile,cover,n,pi/n)
    for i in range(n):
        t=pi*(2*i+1)/n
        u,v=cos(t),sin(t)
        for (z,a),(Z,b) in zip(profile,profile[1:]):
            rail(p,u*a,v*a,z,u*b,v*b,Z,rib,'Sheet copper',4)


p=city_parts()
stair(p,4.993,24.241,1,'Stair yellow')
for z,h,r,m in [(10.557,.254,1.034,'Rose granite'),(11.095,.319,1.029,'Limestone'),
                (15.174,.181,1.031,'Rochlitz'),(22.413,.343,1.034,'Rochlitz'),
                (22.713,.316,1.077,'Limestone'),(23.593,.234,1.079,'Rose granite'),
                (23.816,.284,1.119,'Rochlitz')]:
    stair(p,z,z+h,r,m)
for s in (-1,1):
    for z,h in [(11.97,2.211),(23.127,.388)]:
        window(p,s*1.187,-3.614,z,.911,h,'Recess')
    panel(p,s*2.862,-3.614,5.151,.133,.192,17.356,'Rose granite')
    q=city_parts()
    for j in range(4):
        window(q,0,0,13.018+2.377*j,.903,1.438,rich=False)
    rathaus(q,'Turm • stair slits',tower[0]+s*4.148,tower[1],0,s*pi*.5)
dial(p,0,-3.646,18.953,2.532)
# A flared copper helm, an open lantern, and a smaller double onion.
lathe(p,0,0,[(23.898,4.898),(24.369,4.889),(24.517,4.562)],'Sheet copper',8,pi/8)
onion(p,[(24.377,4.678),(24.817,4.526),(25.973,4.243),(27.143,3.698),
         (28.151,2.879),(28.829,2.183),(29.443,1.81),(29.797,1.798),
         (30.118,2.029)],'Turret copper',.058,16)
for i in range(8):
    a=(i+.5)*pi/4
    x,y=3.96*cos(a),3.96*sin(a)
    p.vertical(x,y,25.132,26.237,.513,'Sheet copper',n=8)
    p.vertical(x,y,26.167,26.826,.563,'Sheet copper',.131,n=8)
    x,y=2.003*cos(a),2.003*sin(a)
    lathe(p,x,y,[(30.229,.274),(30.697,.292),(30.883,.18),
                 (33.716,.172),(33.949,.298),(34.118,.313)],'Sheet copper',7)
    X,Y=2.003*cos(a+pi/4),2.003*sin(a+pi/4)
    rail(p,x,y,31.051,X,Y,31.051,.094,'Sheet copper',6)
lathe(p,0,0,[(30.112,2.118),(30.262,2.483),(30.383,2.497)],'Sheet copper',8,pi/8)
lathe(p,0,0,[(31.642,.846),(31.927,.621),(32.826,.46),(33.349,.106)],'Old pewter',10)
p.vertical(0,0,33.236,34.267,.148,'Wrought iron',n=8)
onion(p,[(34.058,2.562),(34.392,2.441),(34.846,1.773),(35.063,1.352),
         (35.498,1.391),(35.932,1.598),(36.523,1.583),(37.064,1.271),
         (37.488,.743),(38.311,.281),(38.812,.088)],'Turret copper',.051,12)
p.vertical(0,0,38.337,41.218,.119,'Leaf gold',.064,n=8)
lathe(p,0,0,[(38.688,.129),(38.862,.416),(39.192,.517),(39.531,.423),
             (39.727,.142)],'Leaf gold',12)
polygon(p,[(-1.427,40.373),(-.738,40.369),(-.313,40.521),(.174,40.364),
           (1.379,40.618),(.191,40.796),(-.421,41.021),(-.733,40.817),
           (-1.397,40.943),(-1.116,40.612)],-.071,.147,'Leaf gold')
rathaus(p,'Rathausturm • helm and moon clock',*tower)

# The covered musicians' balcony straddles the arched gateway.
p=city_parts()
mid=-13.47
panel(p,0,-9.478,5.134,10.461,1.335,4.224,'Stair yellow')
panel(p,0,-10.788,5.077,10.71,3.61,.319,'Dark oak')
panel(p,0,-10.792,5.376,10.892,3.796,.156,'Limestone')
for s in (-1,0,1):
    u=s*3.643
    arch(p,u,-10.169,5.467,2.134,3.304,.921,'Rose granite')
    arch(p,u,-10.201,5.496,1.804,3.156,.823,'Restaurant')
    panel(p,u,-10.219,5.461,.122,.111,3.065,'Dark oak')
for i in range(5):
    u=(i-2)*2.538
    p.vertical(u,-12.26,5.471,9.17,.127,'Dark oak',n=8)
    panel(p,u,-12.26,8.892,.483,.43,.279,'Leaf gold')
    rail(p,u,-10.011,3.751,u,-12.367,5.143,.121,'Dark oak',6)
for i in range(26):
    u=(i-12.5)*.403
    panel(p,u,-12.424,5.468,.081,.134,1.654,'Wrought iron')
for v in (5.648,6.173,6.878,7.132):
    panel(p,0,-12.478,v,10.489,.187,.102,'Wrought iron')
for i in range(4):
    u=(i-1.5)*2.556
    polygon(p,[(u-.626,6.864),(u-.486,6.113),(u,5.798),(u+.486,6.113),
               (u+.626,6.864)],-12.683,.128,'Leaf gold')
    for j in range(3):
        pane(p,u,-12.691,6.24+.183*j,.789,.081,'Smalt')
frieze(p,0,-10.823,[(9.133,11.573,4.136),(9.414,11.142,3.977),
                    (10.761,8.284,.918)],'Old pewter')
rathaus(p,'Rathaus • musicians’ balcony',mid)

group('12  •  Markt')
surface('Grey setts','ceab92',.821,texture=('968171',(6.472,6.813,1.377),.024))
surface('Granitpflaster','d9c3a8',.786,texture=('a89081',(5.411,5.791,.943),.038))
surface('Granite border','847672',.821,texture=('5e514d',(4.761,5.784,.791),.036))
surface('Basalt','3e3f48',.726,texture=('242324',(2.471,2.543,.817),.034))
# The paving ends where the city behind the town hall begins.
grid_mesh('Bank',184,211,lambda i,j: xyz((i-92)*.706,-112.299+j*.596,square),
          'Granitpflaster')

group('13  •  The skyline beyond the Naschmarkt')
surface('Saxon cream','ffdda6',.756,texture=('cfad7d',(3.284,2.761,.926),.028))
surface('Oyster','e9dacb',.729,texture=('b6a586',(1.731,2.478,.718),.027))
surface('Thyme','b8c39c',.731,texture=('7f9865',(1.532,3.571,.664),.026))
surface('Powder','c6d5d9',.763,texture=('8197ae',(3.416,.817,.714),.023))
surface('Sun-dried','df9669',.719,texture=('b76c4d',(2.619,1.881,1.049),.024))
surface('Yellow sandstone','e6c288',.768,texture=('ac7b50',(2.698,3.612,1.246),.034))
surface('School slate','5b6174',.504,.337,('2d3645',(4.193,1.211,.873),.012))
surface('Tower granite','c7c6bd',.643,.216,('989ba8',(3.764,2.192,3.227),.009))
surface('Shadow glass','5d738d',.251,.414,('23374d',(.922,1.311,.611),.003))
surface('Silver glass','9bb7c8',.219,.452,('496382',(1.972,1.762,2.733),.006))
surface('Porphyry','857a6f',.79,texture=('5f564f',(1.9,1.9,2.6),.03))
surface('Fair blue','2f6fd6',.38,.1,glow=1.45)
roofs=['Crown tiles','Pantiles','redtile','School slate','Old pewter','School slate','tile']
pale=Random(1417)
# Behind the town hall the ground falls away towards the lowlands. The camera looks
# east-south-east, from the main station on the left to the new lakes on the right.
stadt=bd.City('Leipzig',1497,start=8.6,near=13.,far=108.,level=.189,top=.4165,turn=.3,shrink=.3,
              cell=(11.5,9.2),storey=.72,pitch=.42,haze=(.04,.37),paint=87.)


def spot(u,d):
    """The ground at depth d that appears u metres right of the centre of the frame."""
    return lens.x+u/lens.scale(d,stadt.ground(lens.x,d)),d


# City-Hochhaus. Three slightly concave elevations wrap a tall spine.
# The crown rises in a sweep, like the pages of an open book.
p=city_parts()
spine=[(-1.41,-1.137),(1.318,-1.024),(.131,1.477)]
outline=[]
for i,(x,y) in enumerate(spine):
    X,Y=spine[(i+1)%3]
    for j in range(9):
        f=j/9
        curve=.056*sin(f*pi)
        outline.append((x+f*(X-x)-curve*(Y-y),y+f*(Y-y)+curve*(X-x)))


def level(h,k=1):
    return [(x*k,y*k,h) for x,y in outline]


rings(p,[level(0),level(7.714)],'Tower granite')
for j in range(29):
    z=.293+.253*j
    for i,(x,y) in enumerate(outline):
        if i%9==8: continue
        X,Y=outline[(i+1)%27]
        m=pale.choice(['Silver glass','Silver glass','Shadow glass','Shadow glass'])
        if pale.random()<.093: m='Restaurant'
        p.add([(u*1.011,v*1.011,h) for u,v,h in
               [(x,y,z),(X,Y,z),(X,Y,z+.171),(x,y,z+.171)]],[(0,1,2,3)],m)
for i in range(0,27,3):
    x,y=outline[i]
    p.vertical(x,y,2.911,7.749,.033,'Tower granite',n=5)
rings(p,[level(7.701,1.008),level(7.962,1.008)],'Shadow glass')
crest=[(x,y,8.067+1.404*((x+1.41)/2.728)**3.18) for x,y in outline]
rings(p,[level(7.957),crest],'Tower granite')
for (x,y,z),(X,Y,Z) in zip(crest,crest[1:]+crest[:1]):
    rail(p,x,y,z,X,Y,Z,.032,'Limestone')
p.vertical(1.267,-.992,8.819,10.274,.044,'Old pewter',.022,n=6)
p.vertical(-1.391,-1.118,7.979,8.407,.037,'Old pewter',n=5)
stadt.put(p,9.75,23.862,-.306,name='City-Hochhaus',haze=.05,scale=1.25)

# St Nicholas. A pair of square masses nestle against the taller
# Baroque octagon, with the steep roof of the nave behind.
p=city_parts()
panel(p,0,1.527,0,3.916,6.171,3.721,'Oyster')
frieze(p,0,1.513,[(3.681,4.138,6.354),(5.713,.082,5.72)],'School slate')
for s in (-1,1):
    x=s*1.343
    panel(p,x,-1.521,2.12,1.182,1.482,2.227,'Saxon cream')
    for z in (3.347,4.263):
        panel(p,x,-1.521,z,1.387,1.585,.128,'Oyster')
    for t in (-1,1):
        arch(p,x+t*.24,-2.27,3.574,.287,.576,.146,'Recess',6)
    frieze(p,x,-1.52,[(4.368,1.449,1.717),(5.904,.092,.441)],'School slate')
    p.vertical(x,-1.524,5.801,6.172,.022,'Leaf gold',n=5)
for z,r,h,m in [(3.179,1.183,1.724,'Yellow sandstone'),(4.877,1.23,.131,'Limestone'),
                (4.981,1.085,.984,'Saxon cream'),(5.941,1.131,.146,'Limestone'),
                (6.083,1.047,.639,'Oyster'),(6.701,1.129,.109,'Limestone')]:
    p.vertical(0,-1.659,z,z+h,r,m,n=8)
for s in (-1,1):
    arch(p,s*.361,-2.673,5.263,.267,.529,.119,'Recess',6)
rail(p,0,-2.509,6.372,0,-2.755,6.372,.281,'Smalt',12)
rail(p,0,-2.741,6.372,0,-2.779,6.372,.089,'Leaf gold',8)
lathe(p,0,-1.659,[(6.771,1.168),(7.093,.931),(7.362,.557),(7.613,.439),
                   (7.961,.426),(8.221,.116)],'Sheet copper',8,pi/8)
p.vertical(0,-1.659,8.147,8.718,.05,'Leaf gold',.017,n=6)
stadt.put(p,-10.273,26.428,.294,name='St Nicholas',haze=.07,flood=.4,scale=1.1)


def double_m(p,z,s,turn=0):
    """The two stacked letters of the Leipzig Fair."""
    c,q=cos(turn)*s,sin(turn)*s
    letter=[(-.5,0),(-.47,.52),(0,.13),(.47,.52),(.5,0)]
    for k in (0,1):
        for (a,b),(u,v) in zip(letter,letter[1:]):
            p.tube((a*c,a*q,z+(b+.5*k)*s),(u*c,u*q,z+(v+.5*k)*s),.082*s,'Fair blue',n=5)


def wintergarten(h):
    """The octagonal tower by the main station. The sign of the trade fair turns on its roof."""
    p=bd.skyscraper(h,1.75,style='round',tone='cfbb9c',pitch=.21,storey=.25)
    lathe(p,0,0,[(h,.52),(1.045*h,.52),(1.05*h,.14),(1.09*h,.1)],'c9c2b4',8)
    double_m(p,1.09*h,.2*h,.16)
    return p


def kroch(h):
    """The first high-rise of the city. Two bronze giants strike the bells over its clock."""
    p=bd.skyscraper(.86*h,1.75,1.25,style='stone',tone='f0e6d3',pitch=.22,storey=.42,podium=False)
    panel(p,0,0,.85*h,1.86,1.36,.03*h,'Limestone')
    panel(p,0,-.3,.87*h,1.05,.5,.1*h,'Limestone')
    rail(p,0,-.54,.8*h,0,-.7,.8*h,.4,'Smalt',16)
    rail(p,0,-.66,.8*h,0,-.73,.8*h,.12,'Leaf gold',8)
    for s in (-1,1):
        p.vertical(s*.62,-.3,.87*h,.965*h,.1,'Turret copper',.13,n=6)
        p.vertical(s*.62,-.3,.965*h,h,.07,'Turret copper',.03,n=6)
        rail(p,s*.6,-.3,.95*h,s*.28,-.3,.99*h,.045,'Turret copper')
    for u,z in ((0,1.03),(-.24,.985),(.24,.985)):
        lathe(p,u,-.3,[((z-.035)*h,.15),((z-.015)*h,.1),(z*h,.03)],'Leaf gold',8)
    return p


def paulinum():
    """The university hall, a steep pale roof in memory of the lost church."""
    p=city_parts()
    slope='93a7b4'
    panel(p,0,0,0,2.9,8.,2.7,'Limestone')
    p.add([(x,y,z) for y in (-4.06,4.06) for x,z in ((-1.5,2.7),(1.5,2.7),(0,5.5))],
          [(0,3,5,2),(4,1,2,5)],slope)
    for y,s in ((-4.02,1),(4.02,-1)):
        p.add([(x,y,z) for x,z in ((-1.45,2.7),(1.45,2.7),(0,5.42))],[(0,1,2)[::s]],'Limestone')
    # Standing seams, two rows of skylights and the tall window over the portal.
    for i in range(14):
        y=-3.9+i*.6
        for s in (-1,1):
            rail(p,s*1.5,y,2.73,0,y,5.53,.035,'zinc',3)
            if i%2:
                for t in (.3,.58):
                    x,z=s*1.5*(1-t),2.7+2.8*t
                    p.add([(x+s*(.05-w*.16),y+.12+v*.36,z+.05+w*.3) for w,v in ((0,0),(0,1),(1,1),(1,0))],
                          [(0,1,2,3)[::s]],'cool')
    rail(p,0,-4.1,5.52,0,4.1,5.52,.07,'zinc',4)
    arch(p,.1,-4.05,.5,1.5,3.7,.75,'cool',10)
    for u in (-.4,.1,.6):
        p.block(u,-4.07,2.2,.06,.05,3.3,'Limestone')
    for i in range(7):
        for s in (-1,1):
            p.block(s*1.46,-3.3+i*1.1,1.5,.05,.4,1.7,'cool')
    p.vertical(0,-1.6,5.3,6.1,.3,'Limestone',n=8)
    lathe(p,0,-1.6,[(6.1,.36),(6.5,.2),(7.7,.02)],slope,8)
    return p


def monument(h):
    """The Monument to the Battle of the Nations. Twelve guards stand watch around its head."""
    p=city_parts()
    frieze(p,0,.05*h,[(-.1*h,1.75*h,1.5*h),(.1*h,1.45*h,1.2*h)],'a39a7c')
    frieze(p,0,0,[(.1*h,.98*h,.86*h),(.2*h,.93*h,.8*h),(.2*h,.86*h,.72*h),(.5*h,.72*h,.6*h)],'Porphyry')
    frieze(p,0,0,[(.5*h,.63*h,.54*h),(.53*h,.63*h,.54*h),(.53*h,.57*h,.49*h),(.74*h,.49*h,.43*h)],'Porphyry')
    for z,r in ((.3,.8),(.4,.76)):
        frieze(p,0,0,[(z*h,r*h,(r-.13)*h),((z+.012)*h,r*h,(r-.13)*h)],'Ashlar')
    # The great arch over St Michael, and the tall windows of the hall of fame.
    arch(p,0,-.382*h,.12*h,.36*h,.31*h,.17*h,'Recess',12)
    p.block(0,-.385*h,.2*h,.12*h,.06*h,.2*h,'Ashlar')
    for turn,out in ((0,.27),(pi*.5,.29),(-pi*.5,.29)):
        for u in (-.13,0,.13):
            q=[(cos(turn)*a*h-sin(turn)*-out*h,sin(turn)*a*h+cos(turn)*-out*h,z*h)
               for a,z in ((u-.03,.56),(u+.03,.56),(u+.03,.69),(u,.715),(u-.03,.69))]
            p.add(q,[(0,1,2,3,4)],'Recess')
    lathe(p,0,0,[(.73*h,.26*h),(.76*h,.26*h),(.76*h,.205*h),(.91*h,.195*h),(.91*h,.25*h),
                 (.94*h,.25*h),(.94*h,.19*h),(1.*h,.17*h)],'Porphyry',24)
    for i in range(12):
        a=(i+.5)*pi/6
        x,y=.232*h*cos(a),.232*h*sin(a)
        p.vertical(x,y,.76*h,.87*h,.034*h,'Ashlar',.026*h,n=5)
        p.vertical(x,y,.865*h,.905*h,.02*h,'Ashlar',.016*h,n=5)
    return p


def russian_church(h):
    """The white tent roof of the memorial church, under a golden onion."""
    p=city_parts()
    panel(p,0,0,0,.36*h,.36*h,.24*h,'f4efe4')
    for turn in range(4):
        x,y=((0,-1),(1,0),(0,1),(-1,0))[turn]
        lathe(p,x*.17*h,y*.17*h,[(.24*h,.07*h),(.29*h,.045*h),(.31*h,.005*h)],'f4efe4',8)
    lathe(p,0,0,[(.24*h,.155*h),(.34*h,.15*h),(.34*h,.165*h),(.8*h,.045*h)],'f4efe4',16)
    for i in range(8):
        a=i*pi/4
        p.block(.128*h*cos(a),.128*h*sin(a),.42*h,.03*h,.03*h,.06*h,'Recess')
    lathe(p,0,0,[(.8*h,.043*h),(.83*h,.066*h),(.865*h,.06*h),(.91*h,.018*h),(.94*h,.006*h)],'Leaf gold',10)
    p.vertical(0,0,.93*h,h,.006*h,'Leaf gold',n=4)
    p.block(0,0,.972*h,.04*h,.008*h,.008*h,'Leaf gold')
    return p


def station():
    """The main station: six arched sheds behind a long front with two entrance halls."""
    p=bd.hall(9.8,6.6,2.5,naves=6,roof='8d9da3')
    panel(p,0,-3.95,0,11.6,1.3,1.75,'dac6a3')
    panel(p,0,-3.95,1.75,11.8,1.5,.16,'Limestone')
    frieze(p,0,-3.95,[(1.91,11.6,1.3),(2.25,10.9,.3)],'8c5647')
    for i in range(26):
        if abs(abs(i-12.5)-7.) > 2.2:
            p.block((i-12.5)*.43,-4.61,.95,.2,.03,1.15,'cool' if i%3 else 'honey')
    for s in (-1,1):
        panel(p,s*3.05,-4.1,0,2.1,1.7,2.7,'dac6a3')
        frieze(p,s*3.05,-4.1,[(2.7,2.3,1.9),(2.8,2.3,1.9),(3.25,1.2,.8)],'8c5647')
        arch(p,s*3.05,-4.97,.25,1.5,2.1,.75,'honey',10)
        for u in (-.37,0,.37):
            p.block(s*3.05+u,-4.99,1.2,.07,.04,1.9,'dac6a3')
    return p


def opera():
    p=city_parts()
    panel(p,0,0,0,5.4,2.6,1.9,'e6d8bd')
    panel(p,0,.5,1.9,3.,1.6,1.1,'e6d8bd')
    for z,w,l in ((1.9,5.6,2.8),(3.,3.2,1.8)):
        panel(p,0,.5 if z>2 else 0,z,w,l,.14,'Limestone')
    for i in range(10):
        p.vertical(-2.25+.5*i,-1.42,.15,1.75,.075,'Limestone',n=6)
        if i<9:
            p.block(-2.+.5*i,-1.31,.95,.26,.03,1.2,'honey')
    return p


def traffic(road,width):
    """Cars, and the blue and yellow trams. Their lamps draw the street out into the distance."""
    draw=Random(77)
    p=city_parts()
    head=surface('Distance • headlights','ffe9c2',glow=4.2)
    tail=surface('Distance • tail lights','e8402c',glow=3.1)
    for side in (-1,1):
        for lane in (.09,.22):
            d=road[0][1]+draw.uniform(0,3)
            while d<74:
                (a,c),(e,g)=next((q,r) for q,r in zip(road,road[1:]) if q[1]<=d<=r[1])
                k=stadt.size(d)
                x=a+(e-a)*(d-c)/(g-c)+side*lane*width*k
                z=stadt.ground(x,d)+.08*k
                tram=lane<.1 and draw.random()<.3
                w,l,h=(.28,2.7,.4) if tram else (.24,.54,.15)
                p.block(x,d,z+(.03+h*.5)*k,w*k,l*k,h*k,'f3c32c' if tram else
                        draw.choice(('ece8e0','34393f','a9b0b6','8a2f2a','35577c','cdc6b8')))
                p.block(x,d,z+(.03+h*(.62 if tram else 1.25))*k,w*(1.03 if tram else .84)*k,
                        l*(1.01 if tram else .5)*k,(.16 if tram else .08)*k,'2c4a78' if tram else 'smoke')
                for u in (-.33,.33):
                    p.block(x+u*w*k,d-(l*.5+.01)*k,z+.12*k,.08*k,.03*k,.06*k,tail if side>0 else head)
                d+=(l+draw.uniform(1.2,5.4))*max(.55,k)
    bd.put(p,'Leipzig • trams',0,0,0,haze=.13)


def lowlands():
    group('13  •  Leipzig and its lowlands')
    # Keep the town hall and the corner house beside it free.
    stadt.reserve(*move(*hall,axis,0,-.1),30.5,8.2,axis)
    stadt.reserve(-14.416,5.649,6.6,4.6,.298)
    # Dresdner Straße leaves Augustusplatz for the breweries of Reudnitz.
    dresdner=[spot(u,d) for u,d in ((2.1,16.),(1.8,30.),(1.55,46.),(1.35,62.),(1.1,80.),(.8,106.))]
    stadt.avenue(dresdner,2.6)
    stadt.avenue([spot(-10.6,14.),spot(-10.3,40.),spot(-9.6,78.)],2.2)
    # Between the ring and Augustusplatz.
    stadt.put(kroch(6.7),*spot(-.05,21.),.24,name='Krochhochhaus',flood=.3,haze=.05)
    stadt.put(paulinum(),*spot(3.5,30.),.42,name='Paulinum',flood=.25,haze=.07)
    stadt.put(bd.skyscraper(6.5,1.75,1.5,style='stone',tone='d0b690',crown='steps',pitch=.21,storey=.4),
              *spot(4.95,38.),.2,name='Europahaus')
    stadt.put(opera(),*spot(-12.1,27.),.2,name='Oper',flood=.3)
    stadt.put(wintergarten(7.4),*spot(-8.05,42.),.2,name='Wintergartenhochhaus',haze=.08)
    stadt.put(station(),*spot(-16.6,54.),.2,name='Hauptbahnhof',flood=.3,haze=.14,scale=1.1)
    # Reudnitz: malt, beer and brick.
    for u,d,h,k in ((-1.15,60.,5.,2.6),(-.55,64.,4.4,0),(2.6,71.,5.2,3.)):
        stadt.put(bd.chimney(h,tone='b5694d',bands=None,steam=k),*spot(u,d),name='Reudnitz')
    for u,d,h,wall,head in ((-3.7,58.,5.2,'redbrick','needle'),(-13.,64.,5.,'redbrick','spire'),
                            (3.9,74.,4.8,'c9a27c','helm'),(-20.5,60.,5.4,'cream','onion'),(9.6,70.,5.,'redbrick','spire')):
        stadt.put(bd.church(h,1,wall=wall,head=head,cap='slate' if head!='onion' else 'copper'),
                  *spot(u,d),.5,name='Vorstadtkirche',flood=.3)
    # South-east, along the axis of the old trade fair.
    stadt.put(monument(4.9),*spot(7.62,64.),.05,name='Völkerschlachtdenkmal',haze=.15,flood=.45)
    stadt.put(russian_church(5.2),*spot(10.95,45.),.2,name='Russische Gedächtniskirche',haze=.12,flood=.45)
    p=city_parts()
    for x in (-.7,.7):
        p.vertical(x,0,0,2.6,.07,'zinc',n=5)
    double_m(p,1.,1.75)
    stadt.put(p,*spot(12.2,55.),.1,name='Alte Messe')
    stadt.put(bd.skyscraper(4.8,2.1,.95,style='slab',tone='d8ccb8',pitch=.2,storey=.24),*spot(13.7,50.),.2,name='Bücherturm')
    for i,(u,d) in enumerate(((15.4,45.),(16.8,43.),(18.2,46.))):
        stadt.put(bd.skyscraper(4.6,2.3,.75,style='slab',tone=('d9cfbf','cfc4b2')[i%2],pitch=.2,storey=.22),
                  *spot(u,d),.25,name='Straße des 18. Oktober')
    stadt.put(bd.gasometer(3.4),*spot(20.3,57.),name='Panometer')

    draw=Random(58)
    def kinds(x,d):
        u=x*lens.scale(d,stadt.ground(x,d))
        # The roof of the town hall covers these blocks at every angle of the camera.
        if abs(u)<8. and d<13.+.75*(u+8.):
            return 'square'
        if hypot((u-7.6)*1.5,(d-66.)*.42)<3. or hypot((u-11.6)*1.3,(d-36.)*.4)<2.6:
            return 'park'
        if u>8.6 and d>65.:
            # Farmland, low enough to keep the lake behind it in view.
            return draw.choice(('field','field','village','copse') if d<84. else ('field',)*7+('copse',))
        if -2.6<u<4. and 54.<d<70.:
            return draw.choice(('industry','industry','quarter'))
        if d<46.:
            return draw.choice(('quarter',)*11+('old','square','park'))
        if d<70.:
            if u<-14.5 or 15.<u<19.:
                return draw.choice(('estate','quarter'))
            return draw.choice(('quarter',)*5+('villas','villas','park'))
        if d<86.:
            return draw.choice(('villas','villas','quarter','village','copse','park'))
        return draw.choice(('field','field','field','copse','village'))
    stadt.fill(kinds=kinds,roof=('gable','mansard','hip','gable','flat'),apron=.5,floors=(3,4,4),
               walls=('f0e1c4','e6cb9b','dba985','eae3d6','cdbfac','cdd4c4','e0b489'),
               roofs=('b0563d','bd6447','96503d','8a6250','6f7480','7c8088'),lit=.36,lamps=2,leafy=.5,
               slabs=(5,6,8,11))
    stadt.stats()

    # The lakes in the old lignite pits, then the woods and wind farms of the plain. The near end
    # of the water lies behind the monument.
    bd.water('Störmthaler See',near=109.,far=142.,level=stadt.base(108.)-.05,top=.4086,left=7.9,
             haze=(.16,.36),glitter=2.5)
    tiefland=bd.hills('Tieflandsbucht',[(-34,.62),(-26,.5),(-19,.68),(-13,.52),(-8,.62),(-3,.5),(2,.6),
                      (6.5,.48),(11,.56),(17,.46),(23,.6),(34,.52)],d=150.,foot=.4152,haze=.4,seed=4,rugged=.26,lights=70)
    bd.hills('Hohburger Berge',[(-34,.8),(-24,.74),(-17,1.05),(-12.5,.86),(-8.6,1.2),(-5.2,.9),(-1,.76),(6,.68),
                      (14,.7),(24,.8),(34,.7)],d=186.,foot=.4145,haze=.56,sky=.12,seed=11,rugged=.3)
    for i,(u,h) in enumerate(((-15.2,2.7),(-14.,2.9),(-12.9,2.6),(-4.3,2.7),(-3.1,2.9),(.15,2.6),(4.1,2.8),(5.3,2.6),
                              (11.7,2.9),(12.9,2.7),(14.2,3.),(18.6,2.7),(19.8,2.9))):
        bd.put(bd.turbine(h,angle=.4+.7*i),f'Tieflandsbucht • turbine {i}',*tiefland.crest(u),haze=.34,paint=True)
    traffic(dresdner,2.6)


lowlands()

group('14  •  Inlaid granite')
# The stone diamonds have approximately ten-metre sides. Their centre,
# opposite the clock, contains the Saxon lion and the Leipzig pales.
def inlay(p,x,y,X,Y,w,h,m):
    d=hypot(X-x,Y-y)
    u=(Y-y)*w*.5/d
    v=(x-X)*w*.5/d
    p.add([(x+u,y+v,h),(X+u,Y+v,h),(X-u,Y-v,h),(x-u,y-v,h)],[(0,1,2,3)],m)


def stone(p,outline,h,m):
    p.add([(x,y,h) for x,y in outline],[tuple(range(len(outline)))],m)


p=city_parts()
centre=(-15.373,-48.61)
for i in range(-8,9):
    for j in range(-6,7):
        x=i*7.063
        y=j*7.063
        if (i+j)%2==0:
            for s in (-1,1):
                inlay(p,x,y,x+7.063,y+s*7.063,.214,.016+.004*(s>0),'Granite border')
for s in (-1,1):
    x=56.561*s
    y=42.391*s
    for m,r in [('Rose granite',.721),('Basalt',.263)]:
        z=.018 if r>.5 else .024
        inlay(p,x,-42.391,x,42.391,r,z,m)
        inlay(p,-56.561,y,56.561,y,r,z,m)
stone(p,[(-6.742,0),(0,-6.742),(6.742,0),(0,6.742)],.021,'Grey setts')
stone(p,[(-3.122,3.181),(-3.122,-.919),(-2.436,-2.614),(0,-3.971),
         (2.436,-2.614),(3.122,-.919),(3.122,3.181)],.028,'Basalt')
stone(p,[(-2.847,2.833),(-2.847,-.897),(-2.162,-2.411),(0,-3.691),
         (2.162,-2.411),(2.847,-.897),(2.847,2.833)],.032,'e1a545')
for x in [.81,2.094]:
    y=-3.641+x*.542
    inlay(p,x,y,x,2.838,.63,.037,'2c557b')
inlay(p,0,-3.688,0,2.829,.13,.041,'Basalt')
stone(p,[(-2.557,1.477),(-1.71,1.582),(-2.412,.611),(-2.553,-.478),
         (-1.928,.027),(-.693,-.979),(-1.663,-1.937),(-2.368,-1.901),
         (-1.853,-2.167),(-.644,-1.433),(-.758,-2.613),(-1.413,-2.712),
         (-.513,-3.003),(-.289,-.916),(-1.374,.431),(-.849,1.511),
         (-1.281,2.39),(-1.821,2.197),(-2.118,2.317),(-2.079,2.035),
         (-2.681,1.917)],.042,'Basalt')
for a,b in [((-.491,-.918),(-.563,1.863)),((-.563,1.863),(-1.269,2.476)),
            ((-1.573,.281),(-2.423,1.102)),((-1.573,.281),(-2.344,-1.131))]:
    inlay(p,*a,*b,.216,.049,'Basalt')
rathaus(p,'Marble tiles • Leipzig arms',*centre)
p=city_parts()
for a,b,w in [((-53.362,-11.87),(-53.362,44.837),.284),
              ((51.924,-44.735),(51.924,33.968),.251),
              ((-73.617,-18.667),(-73.617,-96.227),.583),
              ((41.819,-18.667),(41.819,-121.228),.472)]:
    inlay(p,*a,*b,w,.012,'Grey setts')
rathaus(p,'Marble tiles • border')

group('15  •  Café terraces')
surface('Linen','fff1d2',.752,texture=('f3d793',(2.1,2.944,1.12),.018))
surface('Mustard','f5b639',.726,texture=('cf7718',(2.395,2.183,3.388),.017))
surface('Green cloth','547c58',.738,texture=('245039',(3.582,2.416,1.678),.017))
surface('Cherry cloth','d15242',.728,texture=('952f28',(1.681,2.677,2.358),.019))
surface('Auburn','a05631',.741,texture=('60422d',(5.461,3.674,.429),.019))
surface('Buttercream','e7c886',.736,texture=('b48d55',(1.17,.611,3.678),.019))
market=Random(53517)

def cafe_table(p,x,y,paint,detail):
    p.vertical(x,y,0,.317,.036,'Wrought iron',n=5)
    p.vertical(x,y,.299,.342,.251,'Linen',n=9)
    p.vertical(x,y,.327,.479,.043,'Smalt',.024,n=5)
    for s in (-1,1):
        X=x+s*.392
        p.block(X,y,.19,.252,.264,.042,paint)
        for u in (-1,1):
            Y=y+u*.113
            p.block(X+.112*s,Y,.223,.031,.034,.463,paint)
            p.block(X-.112*s,Y,.091,.031,.034,.184,paint)
        if detail:
            p.block(X+.107*s,y,.341,.043,.26,.061,paint)
        p.block(X+.109*s,y,.447,.039,.273,.058,paint)


def umbrella(p,x,y,z,r,m):
    p.vertical(x,y,0,z,.031,'Dark oak',n=6)
    p.vertical(x,y,z+.018,z+.111,.039,'Leaf gold',.027,n=5)
    for j in range(12):
        a=j*pi/6
        b=(j+1)*pi/6
        u,v=r*cos(a),r*sin(a)
        U,V=r*cos(b),r*sin(b)
        p.add([(x,y,z+.084),(x+u,y+v,z-.211),(x+U,y+V,z-.211),
               (x+U,y+V,z-.297),(x+u,y+v,z-.297)],
              [(0,1,2),(1,4,3,2)],m if j%2 else 'Linen')



def tables(label,x,y,n,direction,cloth):
    p=city_parts()
    for j in range(n):
        u=(j+.5-.5*n)*2.088
        paint=market.choice(['Auburn','Sheet copper','Dark oak'])
        for t in (-1,1):
            cafe_table(p,u,t*.642,paint,True)
        umbrella(p,u,0,market.uniform(1.091,1.213),market.uniform(.911,1.03),
                 market.choice(cloth))
    p.draw(label,*site(x,y,.021),axis+direction)


tables('Rathaus • north café',-31.467,-16.639,3,0,['Linen','Linen','Buttercream'])
tables('Rathaus • south café',8.748,-16.917,4,0,['Linen','Linen','Mustard'])
tables('Rathaus • coffee roastery',34.396,-16.138,2,0,['Linen','Buttercream'])
tables('Markt • north end',-52.491,1.229,2,pi*.5,['Linen','Cherry cloth'])

group('16  •  Potted lindens')
# A short, wide crown above a walking-height understory. Large figures
# of leaflets are reserved for the trees nearest the camera.
wood=Random(7139)
twigs=Random(5173)
leaflets=Random(2207)
greens=['182e24','365932','497139','668431','87a43b','a4ba43',
        '425c27','799732','9cbb4a','c5a838','db903d','30604f','94a751']
crowns=Batch([foliage('Linden leaf '+str(j),m) for j,m in enumerate(greens)])
branches=city_parts()


def spray(bud,r,h,shade,fine):
    dark,body,sun=shade
    # Groups of broad, palmate leaves at the end of a drooping
    # stem. The youngest leaves open above the older, darker pair.
    for j in range(21 if fine else 12):
        a=j*2.399+wood.uniform(-.339,.354)
        u=wood.uniform(-.91,1.02)
        side=xyz(-sin(a),cos(a),0)
        out=xyz(cos(a),sin(a),0)
        stem=out*r*sqrt(1-.831*u*u)+up*h*u
        base=bud+stem*.471+up*h*.121
        mid=base+stem*.218
        tip=bud+stem
        leaf=wood.choice((body,sun,body) if u>.224 else (dark,body))
        if fine:
            t=side*r*.286
            crowns.face([bud,mid-t,tip,mid+t],leaf)
        else:
            # Farther off a stem carries five short leaves. One long blade reads as a palm.
            for k in range(5):
                root=bud+stem*(.22+.19*k)+up*h*.024*(4-k)
                end=root+stem*.33+side*r*leaflets.uniform(.1,.31)*(-1 if k%2 else 1)
                end+=up*r*leaflets.uniform(-.17,.09)
                t=(end-root).cross(up).normalized()*r*leaflets.uniform(.1,.152)
                shoulder=root.lerp(end,.55)+up*.04*r
                crowns.face([root,shoulder-t,end,shoulder+t],
                            leaflets.choice((leaf,leaf,body,sun) if u>-.163 else (leaf,dark,body)))
        for k in range(4 if fine else 3):
            origin=base.lerp(tip,wood.uniform(.121,1.028))
            offset=wood.uniform(.142,.376)*(-1 if k%2 else 1)
            end=origin+(out*.253+side*offset+up*wood.uniform(-.23,.166))*r
            axis=(end-origin).cross(up).normalized()*r*wood.uniform(.086,.169)
            shoulder=origin.lerp(end,.632)+up*.041*r
            colour=wood.choice((leaf,body,sun) if u>-.163 else (dark,leaf))
            crowns.face([origin,shoulder-axis,end,shoulder+axis],colour)


def tree(x,d,z,h,spread=1,yellow=False):
    span=TreeSpan(x,d,z,crowns,branches)
    base=Vector((x,d,z-.071))
    fork=base+Vector((.021,-.008,.383))*h
    branches.tube(base,fork,.028*h,'Auburn',.017*h,n=7)
    shade=wood.choice([(2,7,5),(6,4,9),(3,9,10)]) if yellow else wood.choice([
        (0,1,7),(0,6,4),(1,2,4),(6,3,8),(1,6,2),(0,11,12)])
    fine=-109<d<13 and abs(x)<21
    n=15 if fine else 10
    for j in range(n):
        a=j*2.399+wood.uniform(-.19,.211)
        level=(j+.5)/n
        w=spread*(.477+sin((level+.1)*pi)*.47)*wood.uniform(.151,.231)
        tip=base+Vector((.026+w*cos(a),-.008+w*sin(a),.459+.429*level))*h
        joint=fork.lerp(tip,.462)+up*.034*h
        if j%2==0 or fine:
            branches.tube(fork,joint,h*.012,'Auburn',h*.007,n=5)
            branches.tube(joint,tip,h*.007,'Auburn',h*.003,n=5)
        r=wood.uniform(.134,.179)*h
        spray(xyz(*tip),spread*r,r*1.077,shade,fine)
        if d< -62 and abs(x)<24:
            # The crowns nearest the eye show a few small, curled tips.
            for i in range(23):
                t=i*2.399+a
                side=xyz(-sin(t),cos(t),0)
                axis=xyz(cos(t),sin(t),twigs.uniform(-.886,.866))
                bud=xyz(*tip)+r*axis*.681
                end=bud+r*(axis*.472+up*twigs.uniform(-.229,.177))
                edge=side*r*twigs.uniform(.079,.164)
                heart=bud.lerp(end,.497)+up*.081*r
                crowns.face([bud,heart-edge,end,heart+edge],twigs.choice(shade))
    span.finish()


def leaves_flush():
    global branches
    branches.draw('Avenue of plane trees • branches',0,0,0)
    branches=city_parts()
    crowns.flush('Avenue of plane trees')['breeze']=.342



petals=Batch([foliage('Rose leaves '+h,h) for h in ('264d23','46712a','72913c','a1b441')])
blossoms=Batch([surface('Bloom '+h,h,glow=.083) for h in
                ('a63141','eb3a55','e67c39','ffd051','f8d393','ffe8c2')])
petal_rng=Random(471)


def flowerbed(x,d,z,r,tone,shrub=1):
    # Irregular clumps, deep shadows in the centre and a ring of flowers
    # standing a little above the foliage at the sunward edge.
    for j in range(round(34*r*r)):
        a=j*2.399
        f=petal_rng.random()**.5
        X,Y=r*f*cos(a),r*f*sin(a)
        p=xyz(x+X,d+Y,z+.057)
        height=shrub*(.112+.497*sqrt(1-f*f)*petal_rng.uniform(.636,1.123))
        spray=p+up*height
        for k in range(12):
            t=k*2.4+a
            width=petal_rng.uniform(.048,.091)
            tip=spray+xyz(cos(t)*width*2.61,sin(t)*width*2.61,petal_rng.uniform(-.076,.131))
            petals.leaf(p,tip,width,t+pi*.5,petal_rng.choice([0,1,1,2,2,3]),.096)
        if j%4 and f<.958:
            spray+=up*petal_rng.uniform(.094,.154)
            h=petal_rng.choice([tone,tone,tone+1])
            for k in range(9):
                t=k*2.4
                v=xyz(cos(t)*.075,sin(t)*.075,.039+.006*k)
                blossoms.leaf(spray,spray+v,.05,t+pi*.5,h if k%2 else tone+1,.035)




def linden(x,d,h,fall=False,rot=axis):
    # Portable tubs of oak and black iron set along the walking lanes.
    p=city_parts()
    k=min(h/3.591,1.35)
    frieze(p,0,0,[(0,.837*k,.833*k),(.547*k,1.093*k,1.093*k)],'Auburn')
    for z,w in [(.121,.944),(.428,1.077),(.534,1.123)]:
        panel(p,0,0,z*k,w*k,w*k,.041*k,'Wrought iron')
    panel(p,0,0,.557*k,.984*k,.978*k,.035*k,'Dark oak')
    for j in (-.312,-.165,0,.163,.311):
        rail(p,j*k,-.417*k,.021*k,j*k*1.25,-.541*k,.497*k,.009,'Dark oak',4)
    p.draw('Linde • tree tub',x,d,square+.016,rot)
    tree(x,d,square+.515*k,h,.978,fall)
    flowerbed(x,d,square+.488*k,.56*k,0,.372)


for j,(u,v,h) in enumerate([(-56.861,-26.773,2.412),(-61.718,-40.918,2.663),
                            (-64.712,-62.711,3.513),(-56.719,-80.176,2.881),
                            (29.598,-34.716,2.749),(29.167,-53.904,3.216),
                            (28.719,-76.81,3.681)]):
    x,d,z=site(u,v,0)
    linden(x,d,h,j%3==0)
leaves_flush()

# The weekly market, keeping a path from the station to the arched
# passage. Bright fruit and bouquets sit in low crates below the awnings.
surface('Canvas white','fff0d6',.747,texture=('d0c3a5',(2.373,1.843,1.991),.021))
stalls=Random(18523)


def stall(x,d,rot,m,kind=0):
    p=city_parts()
    for sign in (-1,1):
        for t in (-1,1):
            p.vertical(sign*1.071,t*.507,.043,1.277,.024,'Auburn',n=5)
        panel(p,0,sign*.518,1.216,2.449,.057,.071,'Dark oak')
        rail(p,sign*1.079,-.486,1.223,sign*1.079,0,1.539,.028,'Dark oak',4)
        rail(p,sign*1.079,.486,1.223,sign*1.079,0,1.539,.028,'Dark oak',4)
    cloth='Canvas white' if kind!=3 else 'Linen'
    for j in range(10):
        u=(j-5)*.25
        t=m if j%2 else cloth
        p.add([(X,Y,Z) for X in (u,u+.25) for Y,Z in [
               (-.867,1.019),(-.867,1.157),(0,1.573),(.793,1.203),(.793,1.077)]],
              [(i,i+5,i+6,i+1) for i in range(4)],t)
    panel(p,0,-.314,.018,2.021,.461,.481,m)
    panel(p,0,-.333,.463,2.189,.571,.064,'Buttercream')
    panel(p,0,.431,.234,2.141,.212,.467,'Auburn')
    panel(p,0,-.594,.139,.514,.033,.251,'Linen')
    for i in range(4):
        u=(i-1.5)*.517
        panel(p,u,-.318,.519,.471,.429,.088,'Auburn')
        if kind%2:
            a,b=move(x,d,rot,u,-.314)
            flowerbed(a,b,square+.536,.269,2*(i%3),.433)
        else:
            m0=stalls.choice(['c83b2a','f29c28','f7cd4f','74943f','853c61'])
            for k in range(7):
                a=k*2.398
                r=.118 if k else 0
                p.vertical(u+r*cos(a),r*sin(a)-.312,.59,.713 if k else .798,.081,
                           m0,.047,n=5)
    p.vertical(0,0,1.134,1.337,.061,'Lantern',n=6)
    p.draw('Wochenmarkt • awning',x,d,square+.018,rot)
    lamp('Wochenmarkt • glow',xyz(x,d,square+1.049),3,.294,'ffb966')


for j,(u,v,cloth) in enumerate([(-43.148,-33.417,'Cherry cloth'),(-32.972,-33.614,'Mustard'),
                                (7.341,-32.116,'Green cloth'),(17.841,-32.613,'Cherry cloth'),
                                (-45.521,-55.421,'Green cloth'),(-35.113,-55.846,'Cherry cloth'),
                                (5.413,-56.143,'Mustard'),(15.683,-56.137,'Green cloth'),
                                (-40.569,-75.814,'Mustard'),(-29.893,-76.112,'Cherry cloth'),
                                (-5.671,-75.981,'Green cloth'),(5.161,-76.113,'Cherry cloth')]):
    x,d,z=site(u,v,0)
    stall(x,d,axis,cloth,j%4)

group('17  •  Market day')
def lamp_post(p,x,y,z,h,k=1,double=False):
    # One tapered shaft carries either a single lantern or a pair.
    lathe(p,x,y,[(z+t*h,w*k) for t,w in [(0,.096),(.122,.089),(.178,.037),
                                          (.689,.027),(.728,.063)]],'Wrought iron',5)
    if double:
        rail(p,x-.196*h,y,z+.731*h,x+.196*h,y,z+.731*h,.021*h,'Wrought iron')
    for s in (-1,1) if double else (0,):
        u=x+s*.182*h
        if double:
            rail(p,x,y,z+.589*h,u,y,z+.731*h,.011*h,'Wrought iron',4)
        p.vertical(u,y,z+.721*h,z+.887*h,.078*k,'Lantern',.122*k,n=6)
        p.vertical(u,y,z+.881*h,z+.958*h,.154*k,'Wrought iron',.034*k,n=6)
        p.vertical(u,y,z+.937*h,z+h,.037*k,'Leaf gold',.008*k,n=4)
        if not double:
            for i in (0,3):
                a=i*pi/3
                rail(p,u+.079*k*cos(a),y+.079*k*sin(a),z+.717*h,
                    u+.122*k*cos(a),y+.122*k*sin(a),z+.893*h,.012*k,'Wrought iron',4)


def light(x,d,h,rot=axis,double=False):
    p=city_parts()
    lamp_post(p,0,0,.019,h,h*.516,double)
    p.draw('Markt • gaslights',x,d,square,rot)
    lamp('Market • warm glow',xyz(x,d,square+h*.789),7.74*h,.417,'ffba69')


for i,(x,y) in enumerate([(-50.214,-18.136),(-42.72,-24.655),(-18.188,-24.551),
                          (-3.868,-24.513),(22.536,-24.683),(43.883,-23.941),
                          (-54.738,-45.562),(-53.127,-59.142),(-54.673,-78.943),
                          (24.446,-44.542),(24.479,-75.276),(-28.973,-67.726),
                          (-2.568,-68.733),(-21.762,-88.944),(4.275,-89.562)]):
    a,b,z=site(x,y,0)
    light(a,b,1.512 if i<6 else 2.263,axis,i>9)
coats=['f3c773','a14b38','497ea3','477858','eb6c42','e8d6c3','e8d6c3','304360','794359']
visitors=[]
walk=Random(991)
for v,n in [(-12.817,8),(-21.616,12),(-27.932,9),(-37.971,7),
            (-42.121,9),(-51.262,9),(-60.233,8),(-69.217,9),
            (-81.917,11),(-87.621,6)]:
    for i in range(n):
        a=-45.441 if v> -22 else -48.773
        b=42.146 if v> -22 else 13.2 if v< -80 else 19.873
        x=a+(i+walk.uniform(.122,.932))*(b-a)/n
        y=v+walk.uniform(-.791,1.161)
        if -24<x< -7 and -54<y< -42: continue
        # Walk on the market side of the tree bed by the south row.
        X,D,_=site(x,y,0)
        if hypot(X-12.53,D+19.106)<1.17:
            y+=2.58
        visitors.append((*site(x,y,.099),walk.choice([1,1,2,2,3])))
for u,v in [(-38.717,-33.412),(-11.816,-29.418),(-2.734,-33.549),
            (-11.916,-55.481),(-2.818,-50.771),(8.718,-50.399),(-11.916,-75.781)]:
    visitors.append((*site(u,v,.081),2))
strollers('Markt • bustle',4713,visitors,coats,.521)

group('18  •  Merchant houses')
surface('Apricot','e9ae81',.721,texture=('b47654',(2.459,2.771,1.823),.022))
surface('Light green','bfd1b3',.726,texture=('8ca67d',(1.431,.929,.637),.022))
surface('Smoke blue','99abbc',.737,texture=('607e8d',(.847,1.273,1.921),.018))
surface('Sand','eed6ad',.732,texture=('c79d6c',(1.751,.826,1.748),.016))
surface('Rose','d58874',.744,texture=('b8684a',(.661,1.716,1.152),.021))
surface('Zinc','788495',.487,.416,('424554',(.829,2.314,.546),.011))
surface('Fired clay','c66641',.73,texture=('7f362b',(4.927,6.642,2.616),.023))
for cover in ('Fired clay','School slate','redtile','tile'):
    city_bond(city_material(cover),course=.119 if cover=='School slate' else .146)
coats_of_paint=['Saxon cream','Rose','Apricot','Light green','Oyster','Thyme',
                'Sand','Stair yellow','Smoke blue','Powder','Saxon cream']
build=Random(51809)

def masonry(p,w,L,h,levels,material):
    # Divide the continuous walls at floor slabs so that blind lower
    # storeys behind the next roof do not need a full-height light map.
    for i in range(4):
        span,depth=(w,L) if i%2==0 else (L,w)
        for j in range(levels):
            low=j*h/levels if j else -.082
            high=(j+1)*h/levels
            a=i*pi*.5
            p.add([(*move(0,0,a,u,-depth*.5),z) for u,z in
                   [(-span*.5,low),(span*.5,low),(span*.5,high),(-span*.5,high)]],
                  [(0,1,2,3)],material)


def cornice(p,w,L,z,H,t):
    for s in (-1,1):
        panel(p,0,s*L*.5,z,w+t,t,H,'Limestone')
        panel(p,s*w*.5,0,z,t,L-t,H,'Limestone')



def bay(p,x,y,z,k,W,H,m):
    # Two projecting floors of windows above curved wooden brackets.
    lower=z-.286*k
    top=z+H*2
    for s in (-1,1):
        rail(p,x+s*W*.277,y,lower,x+s*W*.277,y-.271*k,z,.073*k,'Auburn')
    frieze(p,x,y-.151*k,[(z-.163*k,W,.457*k),(z-.067*k,1.123*W,.562*k),
                          (z,W,.553*k)],'Limestone')
    panel(p,x,y-.17*k,z,W,.437*k,H*2,m)
    for i in (0,1):
        h=z+i*H
        panel(p,x,y-.194*k,h,W+.122*k,.5*k,.113*k,'Limestone')
        for s in (-1,1):
            window(p,x+s*W*.217,y-.401*k,h+.171*H,W*.368,H*.655,
                   trim='Limestone',light='Limestone',rich=True)
    frieze(p,x,y-.174*k,[(top-.071*k,W*1.133,.613*k),(top+.322*k,W*.458,.191*k)],
           'Sheet copper')


def merchant(x,d,a,w,L,h,levels,finish,top,kind=0,detail=False):
    p=city_parts()
    step=h/levels
    front=-L*.5
    n=max(4,round(w/1.332))
    masonry(p,w,L,h,levels,finish)
    for z,H,t in [(0,.189,.112),(step-.093,.121,.116),
                  (h-.264,.079,.085),(h-.121,.146,.279)]:
        cornice(p,w,L,z,H,t)
    cover=build.choice(['Zinc','Fired clay','Crown tiles','Sheet copper','School slate','redtile'])
    if kind in (1,3):
        roof=[(h+.019,w+.336,L+.367),(h+top*.719,w-1.134,L-1.078),
              (h+top,w-2.811,.241)]
        frieze(p,0,0,roof,cover)
        for j in range(4):
            u=(j-1.5)*w*.211
            panel(p,u,front+.236,h+.027,.735,.781,.865,'Limestone')
            panel(p,u,front-.166,h+.222,.492,.077,.542,build.choice(glazing))
            panel(p,u,front-.201,h+.214,.041,.046,.563,'Limestone')
            frieze(p,u,front+.259,[(h+.872,.873,1.083),(h+1.118,.072,.944)],cover)
    else:
        roof=[(h+.016,w+.351,L+.335),(h+top,w-2.627,.181)]
        frieze(p,0,0,roof,cover)
        for i in range(3):
            u=(i-1)*w*.231
            t=front*.733
            # Set the cheeks into the pitch at the sill, including the
            # shallower upper floors beside the courtyard entrance.
            z=h+.016+(top-.016)*(t-.336+.5*roof[0][2])/(.5*roof[0][2]-.0905)
            panel(p,u,t,z-.062,.831,.671,.714,finish)
            panel(p,u,t-.349,z+.105,.541,.077,.397,build.choice(glazing))
            panel(p,u,t-.382,z+.091,.039,.037,.419,'Limestone')
            frieze(p,u,t+.101,[(z+.641,.953,1.184),(z+1.039,.068,.733)],cover)
    roof_trim(p,roof,step,cover,metal=cover in ('Zinc','Sheet copper'))
    if kind in (0,2):
        # A pair of small windows serve the courtyard side of the attic.
        for side in (-1,1):
            roof_light(p,side*w*.154,(.5*roof[0][2],h+.016),(.0905,h+top),step,'Zinc')
    for i in (-1,1):
        u=i*w*.319
        panel(p,u,.399,h+.137,.484,.536,top+.121,'Rose granite')
        panel(p,u,.399,h+top+.186,.609,.681,.17,'Rochlitz')
        for side in (-1,1):
            panel(p,u,.399+side*.131,h+top+.324,.189,.173,.206,'Dark oak')
    for j in range(levels):
        for i in range(n):
            u=(i+.5)*w/n-w*.5
            k=w/n
            z=j*step
            if j==0:
                arch(p,u,front-.036,.131,k*.81,step*.793,k*.329,'Dark oak',8)
                arch(p,u,front-.059,.188,k*.723,step*.709,k*.307,
                     build.choice(['Restaurant','Bookstall','cool','curtain','honey']),8)
                panel(p,u,front-.064,.118,.063,.121,step*.713,'Dark oak')
                panel(p,u,front-.061,step*.59,k*.777,.114,.073,'Dark oak')
            else:
                window(p,u,front,z+.186*step,k*.531,step*.61,trim='Limestone',
                       rich=detail and j<=2)
                if j==1 and detail:
                    polygon(p,[(u-k*.389,z+.829*step),(u+k*.389,z+.829*step),
                               (u,z+.986*step)],front-.163,.176,'Limestone')
    if levels>=3 and kind==1:
        bay(p,w*.158,front,step,1.041,min(1.97,w*.243),step,finish)
    if detail and kind!=3:
        m=build.choice(['Green cloth','Mustard','Cherry cloth'])
        for j in range(10):
            u=(j-5)*w*.091
            p.add([(q,y,z) for q in (u,u+w*.091) for y,z in
                   [(front-.712,step*.643),(front-.712,step*.733),(front,step*.923)]],
                  [(0,3,4,1),(1,4,5,2)],m if j%2 else 'Canvas white')
    if detail:
        for s in (-1,1):
            panel(p,s*(w*.5-.121),front-.066,.179,.174,.159,h-.481,'Limestone')
    p.draw('Hainstraße • merchants',x,d,square,a)
    if abs(sin(a))<.084: return
    side=-1 if a>0 else 1
    q=city_parts()
    count=max(3,round(L/1.42))
    for j in range(levels):
        for i in range(count):
            u=(i+.5)*L/count-L*.5
            window(q,u,0,j*step+.181*step,L/count*.537,.569*step,build.choice(glazing),
                   trim='Limestone',rich=False)
    X,D=move(x,d,a,side*w*.5,0)
    q.draw('Hainstraße • side streets',X,D,square,a+side*pi*.5)


# Centre the shops half a block depth behind the street line. Measure
# their widths along it so the ends of successive cornices stay parallel.
slope=.194
length=hypot(1.,slope)
for s in (-1,1):
    d0=6.292 if s<0 else 7.187
    for j in range(6):
        w=build.uniform(5.642,7.939)
        L=build.uniform(4.261,5.834)
        h=build.uniform(4.383,6.156)
        d=d0-w*.5/length
        a=-s*atan2(1.,-slope)
        x,d=move(s*(19.393+slope*d),d,a,0,L*.5)
        merchant(x,d,a,w,L,h,4,build.choice(coats_of_paint),1.61,j%4,True)
        d0-=(w+.47)/length

group('19  •  Courtyards off the Hainstraße')
start=(-3.927,-43.017)
road_angle=.1234


def alley(x,y):
    return move(*start,road_angle,x,y)


def barthels(a,b,u,v):
    # Four hipped roofs enclose a merchant courtyard. The bay faces
    # inward from the opposite wall, directly across from the arch.
    x,d=alley(u,v)
    p=city_parts()
    w=a*.5
    l=b*.5
    H=6.411
    for s in (-1,1):
        X=s*(w-1.129)
        panel(p,X,0,0,2.258,b,H,'Oyster')
        panel(p,X,0,H-.136,2.443,b+.169,.19,'Limestone')
        frieze(p,X,0,[(H,2.649,b+.232),(H+1.231,.118,b-1.461)],'Crown tiles')
        for j in (-1,1):
            panel(p,X,j*b*.313,H+.338,.487,.514,1.171,'Yellow sandstone')
            panel(p,X,j*b*.313,H+1.458,.592,.633,.177,'Rochlitz')
        Y=s*(l-.893)
        frieze(p,0,Y,[(H-.031,a-2.181,2.281),(H+1.134,a-2.439,.118)],'Crown tiles')
        panel(p,0,Y,H-.169,a-2.329,2.111,.183,'Limestone')
    panel(p,0,l-.929,0,a-4.514,1.871,H,'Apricot')
    for s in (-1,1):
        W=w-3.379
        panel(p,s*(1.119+W*.5),-l+.926,0,W,1.859,H,'Apricot')
    vault(p,0,-l,1.46,1.074,1.049,2.314,H,1.853,'Apricot')
    archivolt(p,0,-l-.161,1.46,1.074,1.049,.176,.207,'Limestone')
    for s in (-1,1):
        panel(p,s*1.147,-l-.074,.017,.183,.229,1.466,'Limestone')
    for q in (-l,l-1.877):
        for j in range(3):
            z=1.817*j+1.529
            for i in range(7):
                u=(i-3)*a*.133
                if abs(u)<1.336 and j==0 and q<0: continue
                m='Limestone'
                window(p,u,q,z,a*.079,1.132,build.choice(glazing),m,rich=q<0)
        panel(p,0,q-.032,3.064,a+.078,.183,.124,'Limestone')
    for side in (-1,1):
        q=city_parts()
        for j in range(4):
            for i in range(7):
                window(q,(i-3)*1.284,0,.274+1.573*j,.643,1.016,build.choice(glazing),
                       'Limestone',rich=side<0)
        X,D=move(x,d,road_angle,side*w,0)
        q.draw('Barthels Hof • court',X,D,square,road_angle+side*pi*.5)
    bay(p,0,l-1.877,2.117,1.373,2.326,1.86,'Yellow sandstone')
    p.draw('Barthels Hof • merchants’ passage',x,d,square,road_angle)
    lamp('Passage • arch lamp',xyz(x,d-l+.814,square+1.121),8,.551,'ffbb83')


barthels(11.337,10.044,10.096,-24.363)
for side in (-1,1):
    v=-.331 if side<0 else 1.512
    for j in range(11):
        w=build.uniform(7.248,9.429)
        L=build.uniform(6.221,8.387)
        if j==2 and side>0:
            # A cross street precedes the arch into Barthels Hof.
            v=-32.128
            continue
        levels=3 if j in (0,2,5,9) else 4
        h=build.uniform(1.359,1.761)*levels
        if j==0: h=3.673 if side<0 else 2.946
        U=side*(3.817+L*.5)
        x,d=alley(U,v-w*.5)
        if d< -135: break
        a=road_angle-side*pi*.5
        merchant(x,d,a,w,L,h,levels,build.choice(coats_of_paint),
                 build.uniform(1.338,1.897)-(.312 if not j and side>0 else 0),(j+side)%4,j%3==0)
        v-=w+(.457 if j%3 else 1.891)


# Low blocks at the corners give way to taller gables overlooking
# alleys. Short and tall blocks share the same shop sill and bay width.
for x,d,w,l,h,levels,roof,a in [
        (-14.416,5.649,5.637,3.312,5.104,4,'mansard',.298),
        (-10.346,-38.716,6.381,5.019,3.189,2,'hip',.213),
        (8.647,-36.451,5.976,5.181,3.138,2,'mansard',-.116),
        (-16.947,-39.362,4.446,4.981,4.228,3,'dutch',.203),
        (-22.419,-39.765,5.372,5.705,4.672,3,'mansard',.141)]:
    city_house(x,d,square,w,l,h,build.choice(coats_of_paint),roof,a,
               floors=levels,bays=5,roof_mat=build.choice(roofs),roof_h=.298*l,
               dormers=3,trim_mat='Limestone',detail=1,balconies=h>5)


town=District('Hainstraße • roofs',1761,.046,spaced_dormers=True,roof_course=.148)
for j in range(6):
    d=4.317-7.451*j
    for s in (-1,1):
        a=26.994+slope*d
        while a<56:
            w=build.uniform(5.717,8.451)
            l=build.uniform(4.826,6.149)
            h=build.uniform(4.414,6.89)
            X=s*(a+w*.5)
            Z=build.uniform(.234,.421)*l
            kind=build.choice(['hip','gable','hip','front'])
            if a<35:
                city_house(X,d,square,w,l,h,build.choice(coats_of_paint),
                           build.choice(['mansard','hip','gable','dutch']),build.uniform(-.078,.075),
                           floors=4,bays=5,roof_mat=build.choice(roofs),roof_h=Z,
                           dormers=3,detail=1)
            else:
                town.house(X,d,square,w-.29,l,h,4,build.choice(coats_of_paint),build.choice(roofs),
                           build.uniform(-.093,.088),style=kind,rise=Z,bays=5)
            a+=w+build.uniform(.32,.913)
for j in range(14):
    v=-2.321-j*7.032
    for s in (-1,1):
        u=16.13 if 2<=j<=4 and s>0 else (16.7 if j==0 and s<0 else 12.569)
        end=45.321+.156*v if j<=10 else (21 if s<0 else 14)
        while u<end:
            w=build.uniform(4.681,7.782)
            l=build.uniform(4.081,5.747)
            h=build.uniform(4.414,7.642)
            X,D=alley(s*(u+w*.5),v)
            a=build.uniform(-.181,.149)+road_angle
            if j<3 and u<27:
                city_house(X,D,square,w,l,h,build.choice(coats_of_paint),
                           build.choice(['hip','gable','mansard']),a,
                           floors=4,bays=4,roof_mat=build.choice(roofs),roof_h=.31*l,
                           dormers=3,detail=1)
            else:
                finish,roof=build.choice(coats_of_paint),build.choice(roofs)
                town.house(X,D,square,w,l,h,4,finish,roof,a,
                           style=build.choice(['hip','hip','gable']),
                           rise=.365*l,bays=4,chimneys=2,roof_detail=u<34,
                           standing_seams=roof=='Old pewter',dormers=u<29 and (j+round(u))%4==0)
            u+=w+build.uniform(.614,1.571)

group('20  •  Shops and walking lanes')
def bench(p,x,y,z,sign):
    for t in (-1,1):
        for u in (-1,1):
            p.vertical(x+t*.479,y+u*.11,z,z+(.471 if u==sign else .187),
                       .023,'Wrought iron',n=5)
    for j in (-1,0,1):
        p.block(x,y+j*.116,z+.198,1.271,.099,.048,'Dark oak')
    for j in (.314,.432):
        p.block(x,y+.114*sign,z+j,1.217,.051,.093,'Dark oak')



def cycle(p,x,y,z,m):
    # A commuter bicycle, seen in profile or propped against a neighbour.
    for s in (-1,1):
        u=x+s*.274
        for i in range(12):
            a=i*pi/6
            t=(i+1)*pi/6
            rail(p,u+.184*sin(a),y,z+.184+.184*cos(a),
                 u+.184*sin(t),y,z+.184+.184*cos(t),.021,'Wrought iron',4)
        rail(p,u,y,z+.186,x,y,z+.14,.022,m,4)
        rail(p,u,y,z+.183,x+s*.162,y,z+.361,.016,m,4)
        rail(p,x+s*.165,y,z+.366,x+s*.123,y,z+.537,.014,'Zinc',4)
    rail(p,x-.138,y,z+.361,x+.146,y,z+.374,.019,m,4)
    rail(p,x-.135,y,z+.372,x,y,z+.151,.024,m,4)
    rail(p,x-.121,y-.091,z+.547,x-.121,y+.086,z+.556,.023,'Dark oak',5)
    panel(p,x+.147,y,z+.515,.144,.084,.05,'Dark oak')


p=city_parts()
for i,(u,v) in enumerate([(-54.281,-34.831),(-55.278,-52.111)]):
    x,d,z=site(u,v,0)
    q=city_parts()
    for j in range(3):
        cycle(q,(j-1)*1.12,-.206 if j==1 else 0,.027,['Smalt','Rochlitz','Sheet copper'][j])
    q.draw('Markt • bicycles',x,d,z,axis+.411)
for x,d,h in [(-17.347,1.18,4.374),(-18.327,4.669,5.178),
              (-15.534,-9.137,3.414),(-14.683,-12.746,3.428),
              (-12.634,-21.191,4.222),(-10.877,-25.272,4.613),
              (16.461,5.657,4.832),(16.924,.021,4.436),(14.658,-6.387,4.017),
              (15.433,-9.744,3.877),(13.431,-13.411,3.839),(13.532,-15.739,4.718),
              (12.53,-19.106,5.961),(11.124,-25.771,5.171),
              (9.437,-30.421,4.86),(11.231,-30.917,4.766),
              (-7.283,-33.721,3.337),(2.896,-37.462,4.453)]:
    tree(x,d,square,h,1.127,abs(d)%5<1.3)
    if abs(x)<15:
        flowerbed(x,d,square,.839,2,.917)
leaves_flush()

# Small clumps of lime trees break the rooflines of the side streets.
for s in (-1,1):
    for j in range(14):
        d=5.711-j*3.871
        x=s*(25.22+.189*d)
        h=market.uniform(5.621,8.137)
        tree(x,d,square,h,1.214,j%5==0)
    for x,d in [(33.141,6.986),(31.181,.818),(39.261,-7.672),
                (34.071,-7.401),(37.317,-15.267),(30.183,-21.234),
                (35.641,-24.317),(34.727,-30.211),(32.032,-37.728)]:
        tree(s*x,d,square,market.uniform(5.382,8.714),1.137,d< -25)
    leaves_flush()
p=city_parts()
for s in (-1,1):
    for u in (1.56,1.671,3.609):
        inlay(p,u*s,-98.916,u*s,7.382,.064,.012,'Granite border')
    inlay(p,s*2.672,-98.916,s*2.672,7.382,1.794,.009,'Grey setts')
    for i in range(54):
        y=7.183-i*2.041
        inlay(p,s*1.686,y,s*3.61,y,.037,.013,'Granitpflaster')
p.draw('Marble tiles • promenade',*start,square,road_angle)
for s in (-1,1):
    for j in range(11):
        v=4.732-j*9.124+(1.216 if s<0 else -1.189)
        x,d=alley(s*2.822,v)
        if j%3==2:
            q=city_parts()
            for i in range(2):
                cafe_table(q,(i-.5)*1.416,0,'Dark oak',True)
            umbrella(q,0,0,1.257,1.029,'Mustard' if s>0 else 'Green cloth')
            q.draw('Hainstraße • cafés',x,d,square+.021,road_angle+s*pi*.5)
        else:
            h=market.uniform(2.634,4.016)
            linden(x,d,h,j%4==2,road_angle)
            q=city_parts()
            bench(q,0,0,.024,s)
            q.draw('Hainstraße • benches',*alley(s*2.211,v-1.711),square,road_angle+pi*.5)
        X,D=alley(s*1.971,v-3.247)
        light(X,D,2.358,road_angle,False)
        if j%4==0:
            q=city_parts()
            cycle(q,0,0,.024,'Smalt')
            cycle(q,1.112,.162,.021,'Rochlitz')
            q.draw('Hainstraße • cycles',*alley(s*2.422,v-5.913),square,road_angle+1.12)
    for j in range(13):
        u=s*market.uniform(11.429,19.733)
        v=-9.717-j*6.231
        h=market.uniform(5.274,8.628)
        tree(*alley(u,v),square,h,1.281,j%6==2)
    leaves_flush()

crowds=[]
for j in range(49):
    v=5.644-j*1.712+walk.uniform(-.344,.334)
    u=walk.uniform(-1.267,1.284)
    crowds.append((*alley(u,v),square+.039,walk.choice((1,1,2,2,3))))
for i in range(37):
    x=walk.uniform(-9.374,9.231)
    d=walk.uniform(-36.732,-26.124)
    if abs(x)>5 and d< -32.531: continue
    crowds.append((x,d,square+.037,walk.choice((1,2,3))))
strollers('Hainstraße • walkers',391,crowds,coats,.596)
petals.flush('Avenue of plane trees • flower boxes')['breeze']=.192
blossoms.flush('Trailing flowers')

group('21  •  Evening lanterns')
def flood(label,p,power,size,tint,target=None):
    light=lamp(label,p,power,size,tint,target)
    for frame,phase in moments:
        if phase in ('night','dusk'):
            gain=1.634 if phase=='night' else 1.242
            key(light.data,'energy',power*gain*lighting[phase][-1],frame)


for x in (-43,-32,-21,-7,3,14,24,35,44):
    flood('Arcade • shop lights',xyz(*site(x,-9.428,2.481)),4.1,.371,'ffbe65')
    flood('Rathaus • limestone',xyz(*site(x,-15.139,6.192)),16,1.617,'ffd698',
          xyz(*site(x,-8.872,8.754)))
for x in (-43,-28,-11,4,19,33,46):
    flood('Rathaus • roof',xyz(*site(x,-14.112,16.513)),21,2.13,'ffc787',
          xyz(*site(x,-6.472,14.733)))
for x,y,z,u,v,h,w,m in [
        (-28.571,-15.481,14.186,-15.384,-10.338,17.984,43,'ffdd9b'),
        (-9.494,-18.331,22.463,-15.316,-10.316,19.267,24,'ffc776'),
        (-22.614,-12.561,26.778,-15.472,-8.291,27.469,31,'ffe4ad'),
        (-54.457,-6.125,8.321,-46.323,-2.617,11.719,47,'ffe4ad'),
        (-49.913,6.872,15.366,-46.194,2.431,14.517,26,'ffca74')]:
    flood('Rathaus • warm stone',xyz(*site(x,y,z)),w,1.644,m,xyz(*site(u,v,h)))
flood('Turm • lantern',xyz(*site(*tower,31.638)),6,.331,'ffad61')
flood('Markt • passage',xyz(*site(portal,-6.819,3.439)),6,.441,'ffb359')
for x,d in [(-11.84,-20.814),(13.28,-11.482),(7.124,-30.224),(-5.693,-29.334)]:
    flood('Markt • reflected light',xyz(x,d,3.822),29,1.741,'ffd7a8')


def trim():
    """Leave out the blocks that no tab and no tilt of the phone brings into the picture."""
    bpy.context.view_layer.update()
    for ob in list(sc.objects):
        if ob.type!='MESH' or not ob.name.startswith(('Hainstraße •','Barthels Hof •','Town •')):
            continue
        box=[ob.matrix_world@Vector(c) for c in ob.bound_box]
        box=[(cos(yaw)*q.x-sin(yaw)*q.y,sin(yaw)*q.x+cos(yaw)*q.y,q.z) for q in box]
        if (all(abs(x-lens.x)>lens.reach(d)+2.6 for x,d,z in box) or
                min(lens.see(x,d,z)[1] for x,d,z in box)>1.1):
            bpy.data.objects.remove(ob)


trim()
