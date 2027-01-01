"""Sintra • the terraces of Pena above the Serra.

The curved yellow west tower, tiled south front and red former
convent have independent footprints. A rocky promontory carries
the terraces and a forest falls away to the lower gardens.
"""
from math import atan2, hypot, radians
from mathutils.noise import noise
from random import Random
from city_districts import District, ridge
from city_plots import Plots, fit_plot
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, aim_camera, color, foliage, key, lighting, moments

incline=10.373
distance=260.117
eye=xyz(0,-distance*cos(radians(incline)),5.13+distance*sin(radians(incline)))
aim_camera(eye,incline,sky_distance=369)
palace=(.111,4.773)
axis=radians(19.817)
scale=.304
rock_level=.817
# In palace coordinates this is just below the deepest part of the Serra.
# Carry the masonry through both the sculpted and the coarser mobile hill.
foot=-36.
kitchens=(-25.613,3.417)
clock=(16.648,6.816)
old=radians(-31.617)


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def site(x,y,z=0):
    return *move(*palace,axis,x*scale,y*scale),rock_level+z*scale


def court(x,d):
    x,d=move(0,0,-axis,x-palace[0],d-palace[1])
    return x/scale,d/scale


def draw(p,label,x=0,y=0,z=0,a=0):
    ob=p.draw(label,*site(x,y,z),axis+a)
    ob.scale=(scale,)*3
    for i in getattr(p,'domes',()):
        ob.data.polygons[i].use_smooth=True
    return ob


def panel(p,x,y,z,w,L,h,m):
    p.block(x,y,z+h*.5,w,L,h,m)


def retaining_wall(p,x,y,z,w,L,h,m):
    panel(p,x,y,z,w,L,h,m)
    panel(p,x,y,foot,w+.11,L+.11,z-foot+.073,'Bedrock')


def rail(p,x,y,z,X,Y,Z,r,m,n=5):
    p.tube((x,y,z),(X,Y,Z),r,m,n=n)


def pane(p,x,y,z,w,h,m):
    p.add([(x+u,y,z+v) for u,v in [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]],[(0,1,2,3)],m)


def oval(p,x,y,z,w,d,h,m,n=10):
    lathe(p,x,y,[(z+h*t,r*w) for t,r in [(-1,.114),(-.742,.707),
          (-.317,.941),(.231,.977),(.767,.633),(.992,.129)]],m,n,stretch=d/w)


def ease(t):
    s=min(1,max(0,t))
    return s*s*(3-2*s)


def bond(name,light,dark,w,h,stone=True):
    m=city_bond(surface(name,light,.733,texture=(dark,(1.713,2.367,2.193),.022)),stone)
    brick=next(n for n in m.node_tree.nodes if n.type=='TEX_BRICK')
    brick.inputs['Brick Width'].default_value=w
    brick.inputs['Row Height'].default_value=h
    brick.inputs['Mortar Size'].default_value=h*.042
    return m


surface('Saffron','ffca21',.711,texture=('e39707',(.613,.488,.744),.021))
surface('Yellow ochre','f6b824',.733,texture=('dc850f',(.411,.726,.599),.019))
surface('Gold limewash','ffda5d',.743,texture=('dea024',(.327,.471,.671),.022))
surface('Vermilion','cf3a2b',.737,texture=('982325',(.531,.317,.419),.021))
surface('Lake','bc332b',.72,texture=('84202a',(.524,.455,.626),.02))
surface('Rose pink','de6e51',.711,texture=('a53b2d',(.427,.714,.441),.024))
surface('Pale stone','f4e9d0',.718,texture=('c0b09e',(.773,1.812,.723),.017))
surface('Lime','fff8df',.691,texture=('dfd3bb',(.831,.922,1.761),.019))
surface('Carved stone','e1d1b2',.671,texture=('a68f74',(1.313,.917,1.273),.026))
surface('Rough stone','b4a08b',.753,texture=('7a665d',(.838,.683,.351),.023))
surface('Paving','d5bb9f',.731,texture=('aa8762',(2.821,2.514,1.612),.017))
surface('Moorish blue','355d76',.416,.16,('23445e',(1.321,.374,.471),.009))
surface('Sea green','78b7a1',.464,.173,('40818d',(.412,.936,.472),.012))
surface('Cobalt','245190',.476,.166,('153863',(2.279,.571,1.416),.011))
surface('Lead','426477',.521,.573,('233340',(.589,.911,.673),.013))
surface('Seams','7996a4',.411,.463,('476574',(.571,.723,.614),.014))
surface('Leaf gold','fada78',.342,.573,('bf7715',(.843,.758,1.172),.009),glow=.137)
surface('Glazed yellow','ffce59',.396,.24,('df9729',(.776,.417,.526),.014))
surface('Old copper','62847d',.418,.371,('304d4e',(.783,.724,1.417),.016))
surface('Dark bronze','584840',.433,.51,('302323',(.819,1.316,.934),.013))
surface('Wrought iron','46474d',.417,.677,('171b23',(.873,.661,1.337),.011))
surface('Teak','8f5034',.716,texture=('592d21',(2.616,4.619,.373),.016))
surface('Oak','533427',.731,texture=('2a2024',(2.177,3.768,.476),.017))
surface('Lime frame','f7f1d8',.683,texture=('cbb593',(.651,.791,.573),.019))
surface('Lantern','ffe291',.337,glow=3.418)
surface('Warm glass','f9a845',.34,.194,('a55524',(.782,1.743,.415),.012),glow=1.641)
surface('Gallery glass','35465a',.461,.193,('1e2232',(.423,.673,1.171),.008))
surface('Embrasure','453336',.745,texture=('271e29',(2.114,1.243,.433),.019))
surface('Tiles','da673c',.731,texture=('a94524',(2.864,1.417,4.667),.021))
surface('Tile ridge','e68243',.716,texture=('b75024',(1.817,.973,2.357),.018))
bond('Bedrock','c5ab90','826f64',1.734,.783)
bond('Buttress','d2c0af','908170',1.327,.643)
bond('Lias','e3d1ba','b4a498',.867,.441)
bond('Monastery tiles','d16236','aa3c27',.361,.229,False)
bond('Kitchen tiles','ea7b46','ac4824',.316,.271,False)

glass=['Gallery glass','smoke','Gallery glass','cool','curtain','smoke','honey','amber']
windows=Random(1846)


def wedge(p,x,y,z,w,L,h,a,m,cap=1):
    # A radial stone, narrowed at the crown if used as a merlon.
    rings(p,[[(*move(x,y,a,s*w*.5*k,t*L*.5*k),H)
              for s,t in [(-1,-1),(1,-1),(1,1),(-1,1)]]
             for H,k in [(z,1),(z+h,cap)]],m)


def battlements(p,x,y,z,L,h,m,a=0,n=0):
    n=n or max(2,round(L/(1.19*h)))
    pitch=L/n
    wedge(p,x,y,z-.381*h,L,.537*h,.574*h,a,m)
    for j in range(n):
        u,v=move(x,y,a,(j-(n-1)*.5)*pitch,0)
        wedge(p,u,v,z,.593*pitch,.531*h,.741*h,a,m)
        wedge(p,u,v,z+.702*h,.634*pitch,.571*h,.297*h,a,m,.194)


def crown(p,x,y,z,r,n,h,m,stone='Pale stone',corbel=True):
    lathe(p,x,y,[(z-.517*h,r*.971),(z-.171*h,r+.132*h),
          (z+.099*h,r+.19*h)],stone,max(16,n))
    for j in range(n):
        a=j*2*pi/n
        X,Y=move(x,y,a,0,-r)
        if corbel:
            wedge(p,X,Y,z-.617*h,.264*h,.459*h,.537*h,a,stone,.791)
        w=pi*r/n
        wedge(p,X,Y,z,.993*w,.447*h,.753*h,a,m)
        wedge(p,X,Y,z+.719*h,1.121*w,.504*h,.311*h,a,m,.177)


def dome(p,x,y,z,r,h,m,rib,count=16,cap='Leaf gold'):
    profile=[(z+h*sin(j*pi/17),r*cos(j*pi/17)) for j in range(9)]
    first=len(p.fs)
    lathe(p,x,y,profile,m,count*2)
    if not hasattr(p,'domes'):
        p.domes=[]
    p.domes.extend(range(first,len(p.fs)-2))
    lathe(p,x,y,[(z-.04*h,1.013*r),(z+.053*h,1.037*r)],rib,count*2)
    for j in range(count):
        a=j*2*pi/count
        for (Z,R),(H,Q) in zip(profile,profile[1:]):
            rail(p,x+(R+.009*r)*cos(a),y+(R+.009*r)*sin(a),Z,
                 x+(Q+.009*r)*cos(a),y+(Q+.009*r)*sin(a),H,.016*r,rib,5)
    p.vertical(x,y,z+h*.973,z+h*1.041,r*.143,cap,n=8)
    p.vertical(x,y,z+h*1.01,z+h*1.311,r*.043,cap,r*.019,n=6)
    oval(p,x,y,z+h*1.186,r*.091,r*.091,h*.084,cap,7)


def turret(p,x,y,z,r,h,m,top='Lead',cone=True):
    lathe(p,x,y,[(z-.381*r,.119*r),(z,.719*r),(z+.321*r,.849*r),
          (z+.452*r,r)],'Pale stone',9)
    lathe(p,x,y,[(z+.341*r,1.07*r),(z+.568*r,1.116*r)],'Lime',9)
    p.vertical(x,y,z+.527*r,z+h,r,m,n=12)
    p.vertical(x,y,z+h-.133*r,z+h+.147*r,1.141*r,'Pale stone',n=12)
    for j in range(4):
        a=j*pi/2
        wedge(p,*move(x,y,a,0,-r),z+1.274*r,.303*r,.137*r,.837*r,a,'Embrasure')
    if cone:
        lathe(p,x,y,[(z+h+.091*r,1.176*r),(z+h+.457*r,.841*r),
              (z+h+2.113*r,.057*r)],top,10)
        p.vertical(x,y,z+h+1.971*r,z+h+2.561*r,.082*r,'Leaf gold',n=5)
        oval(p,x,y,z+h+2.226*r,.163*r,.163*r,.167*r,'Leaf gold',6)
    else:
        dome(p,x,y,z+h+.11*r,1.076*r,.996*r,top,'Glazed yellow',7)


def window(p,x,y,z,w,h,kind=0,m=None,detail=True):
    # Kind 0 is the round arch, 1 is a Moorish ogee, 2 a twin
    # lancet with a little roundel in the spandrel.
    m=m or windows.choice(glass)
    rise=.56*w if kind==0 else .69*w
    t=.137*w
    line=z+h-rise
    if kind==0:
        arch(p,x,y-.078,z,w,h,rise,m,8)
        archivolt(p,x,y-.216,line,w*.5,rise,t,.267,'Pale stone',8)
    elif kind==1:
        arc=[(.5,0),(.576,.174),(.513,.337),(.39,.472),(.177,.571),(0,.69)]
        points=[(x-.5*w,z),(x+.5*w,z)]
        points.extend((x+w*u,line+w*v) for u,v in arc)
        points.extend((x-w*u,line+w*v) for u,v in reversed(arc[:-1]))
        pane_mat=m if detail else 'Embrasure'
        p.add([(u,y-.086,v) for u,v in points],[tuple(range(len(points)))],pane_mat)
        for s in (-1,1):
            for (u,v),(U,V) in zip(arc,arc[1:]):
                rail(p,x+s*u*w,y-.17,line+w*v,x+s*U*w,y-.17,line+w*V,
                     .054*w,'Pale stone',5)
    else:
        arch(p,x,y-.067,z-.133,w*1.117,h+.284,rise,'Carved stone',9)
        archivolt(p,x,y-.223,line+.141,w*.537,rise,.123*w,.254,'Pale stone',8)
        for s in (-1,1):
            u=x+s*w*.231
            arch(p,u,y-.126,z,.378*w,h-.477*w,.267*w,m,7)
            archivolt(p,u,y-.198,z+h-.744*w,.191*w,.266*w,.044*w,.214,'Lime',7)
        rail(p,x,y-.171,line+.126*w,x,y-.233,line+.126*w,.111*w,'Embrasure',8)
        panel(p,x,y-.16,z,.083*w,.211,h-.714*w,'Lime')
    for s in (-1,1):
        u=x+s*.557*w
        panel(p,u,y-.137,z,t,.26,line-z+.111,'Pale stone')
        panel(p,u,y-.14,line-.173,.206*w,.378,.211,'Lime')
    panel(p,x,y-.137,z-.171,1.381*w,.438,.214,'Lime')
    if not detail or kind==2: return
    for k in (.434,.79):
        panel(p,x,y-.121,z+k*(line-z),w,.071,.053,'Lime frame')
    panel(p,x,y-.124,z,.066,.078,h-.04,'Lime frame')
    for j in range(4):
        a=(j+.5)*pi/4
        rail(p,x,y-.121,line,x+.47*w*cos(a),y-.121,line+.94*rise*sin(a),
             .023,'Lime frame',4)


def terrace(p,x,y,z,w,L,m='Pale stone',fence=True):
    panel(p,x,y,z-.214,w,L,.241,m)
    if not fence: return
    Y=y-L*.5
    panel(p,x,Y,z+.973,w,.222,.192,m)
    for i in range(1+round(w/.526)):
        u=x-w*.5+w*i/round(w/.526)
        lathe(p,u,Y,[(z,.127),(z+.376,.159),(z+.831,.083),
                      (z+1.017,.117)],m,5)
    for s in (-1,1):
        u=x+s*w*.5
        panel(p,u,y,z+.927,.211,L,.211,m)
        for t in (-1,1):
            panel(p,u,y+t*L*.5,z,.317,.338,1.261,m)
            oval(p,u,y+t*L*.5,z+1.331,.186,.186,.206,m,7)

group('09  •  Palácio Novo')
# The kitchen tower and the circular end of the great hall.
p=city_parts()
lathe(p,0,0,[(foot,10.927),(-11.781,10.927),(-4.317,10.481),(-2.236,10.083)],'Buttress',36)
lathe(p,0,0,[(-2.411,10.173),(3.121,9.891),(21.417,9.891)],'Saffron',48)
for z,r,h,m in [(-.214,10.064,.391,'Carved stone'),(5.146,10.061,.183,'Pale stone'),
                (11.074,10.134,.186,'Pale stone'),(16.661,10.091,.231,'Pale stone'),
                (20.612,10.047,.407,'Yellow ochre'),(21.117,10.413,.316,'Pale stone')]:
    p.vertical(0,0,z,z+h,r,m,n=48)
# Small consoles support the projecting upper ring.
for j in range(38):
    a=j*pi/19
    wedge(p,*move(0,0,a,0,-9.961),20.411,.534,.837,1.277,a,'Yellow ochre')
    wedge(p,*move(0,0,a,0,-10.183),20.996,.717,.714,.374,a,'Pale stone')
    wedge(p,*move(0,0,a,0,-10.157),20.326,.383,.513,.344,a,'Carved stone',1.316)
crown(p,0,0,21.844,10.313,38,.914,'Saffron','Pale stone',False)
lathe(p,0,0,[(21.13,9.184),(22.143,9.346),(22.687,9.017)],'Lead',48)
dome(p,0,0,22.561,9.147,7.136,'Lead','Seams',24,'Pale stone')
lathe(p,0,0,[(29.611,1.277),(29.881,1.193),(30.216,1.319)],'Pale stone',14)
p.vertical(0,0,29.941,31.684,.811,'Embrasure',n=10)
for j in range(8):
    a=j*pi/4
    p.vertical(cos(a),sin(a),30.13,31.67,.137,'Lime',n=6)
p.vertical(0,0,31.671,31.957,1.247,'Pale stone',n=12)
lathe(p,0,0,[(31.843,1.196),(32.347,.893),(33.137,.316),(33.883,.14)],
      'Leaf gold',12)
p.vertical(0,0,33.781,34.719,.073,'Leaf gold',n=6)
oval(p,0,0,34.147,.227,.227,.218,'Leaf gold',8)
draw(p,'Palácio da Pena • blue dome',*kitchens)
for j in range(-5,4):
    a=j*2*pi/15
    p=city_parts()
    for i,z in enumerate((1.231,6.346,12.331,17.593)):
        h=(2.413,3.274,3.141,2.214)[i]
        w=(1.362,1.736,1.741,1.281)[i]
        window(p,0,0,z,w,h,1 if i==2 else 0,detail=i in (1,2))
    draw(p,'Cozinha • arched lights',*move(*kitchens,a,0,-9.903),0,a)

# Flat-roofed return around the service court. The smaller projecting
# drums have their own corbel rings and stair entrances.
p=city_parts()
retaining_wall(p,-29.681,12.983,-7.713,18.997,23.371,20.918,'Yellow ochre')
panel(p,-31.611,17.614,13.074,14.992,14.117,3.683,'Saffron')
for s in (-1,1):
    battlements(p,-29.641+s*9.417,12.847,13.231,23.333,.873,'Pale stone',pi/2)
    battlements(p,-31.611+s*7.313,17.611,16.771,14.173,.974,'Gold limewash',pi/2)
battlements(p,-33.616,1.381,13.271,11.171,.918,'Pale stone')
turret(p,-38.941,1.447,10.483,1.187,4.174,'Yellow ochre','Lead')
lathe(p,-37.617,19.61,[(9.241,3.411),(19.411,3.411)],'Yellow ochre',18)
crown(p,-37.617,19.61,19.391,3.481,17,1.097,'Saffron')
draw(p,'Cozinha • courtyard')
p=city_parts()
for j in range(6):
    for z in (3.177,8.183):
        window(p,(j-2.5)*3.341,0,z,1.341,2.781,detail=False)
draw(p,'Cozinha • west side',-39.163,12.973,0,-pi/2)

group('10  •  Torre do Relógio')
# The square brick tower turns with the medieval cloister.
p=city_parts()
panel(p,0,0,8.117,8.183,8.137,20.677,'Vermilion')
panel(p,0,0,26.673,8.471,8.417,6.817,'Vermilion')
for z,w,h,m in [(14.171,8.777,.317,'Lime'),(17.283,8.421,.257,'Pale stone'),
                (22.061,8.671,.316,'Pale stone'),(26.611,8.713,.344,'Lime'),
                (27.116,8.941,.467,'Pale stone'),(33.227,8.941,.411,'Pale stone')]:
    panel(p,0,0,z,w,w,h,m)
for j in range(4):
    a=j*pi/2
    x,y=move(0,0,a,0,-4.133)
    battlements(p,x,y,27.413,7.927,.919,'Lime',a,7)
    battlements(p,x,y,33.671,8.617,.877,'Lime',a,8)
    X,Y=move(0,0,a,-4.013,-4.013)
    panel(p,X,Y,15.418,.261,.241,10.441,'Rose pink')
    turret(p,X,Y,30.164,.964,4.732,'Vermilion','Lead')
    for k in range(5):
        u,v=move(x,y,a,1.261*(k-2),-.083)
        wedge(p,u,v,25.721,.421,.531,1.213,a,'Carved stone',1.337)
# A small, open bell cote set between the four sentries.
p.vertical(0,0,32.771,34.417,1.841,'Lake',n=8)
for j in range(6):
    a=j*pi/3
    p.vertical(1.337*cos(a),1.337*sin(a),34.241,35.871,.171,'Lime',n=6)
lathe(p,0,0,[(34.441,.889),(34.697,.684),(35.179,.47),(35.541,.377)],'Dark bronze',9)
lathe(p,0,0,[(35.681,1.669),(35.916,1.761),(36.372,.819),(36.714,.197)],'Lead',12)
p.vertical(0,0,36.611,37.662,.083,'Leaf gold',n=6)
rail(p,-.317,0,37.36,.317,0,37.36,.067,'Leaf gold')
draw(p,'Torre do Relógio • sentries',*clock,0,old)
for a in (old,old+pi/2):
    p=city_parts()
    u,v=move(*clock,a,0,-4.251)
    for s in (-1,1):
        window(p,1.031*s,.114,23.014,1.253,2.633,1)
        window(p,.947*s,.114,18.013,1.186,2.471,0)
    z=30.327
    for i,(r,m) in enumerate([(2.117,'Lake'),(1.934,'Pale stone'),(1.773,'Lime')]):
        rail(p,0,-.071-.076*i,z,0,-.157-.076*i,z,r,m,28)
    for j in range(12):
        t=j*pi/6
        w=.094 if j%3==0 else .058
        rail(p,1.341*cos(t),-.349,z+1.341*sin(t),1.641*cos(t),-.349,z+1.641*sin(t),
             w,'Wrought iron',4)
    rail(p,-.851,-.413,z+.521,0,-.413,z,.097,'Wrought iron')
    rail(p,0,-.416,z,1.173,-.416,z+.677,.073,'Wrought iron')
    rail(p,0,-.432,z,0,-.511,z,.172,'Leaf gold',7)
    draw(p,'Torre do Relógio • dial',u,v,0,a)

group('11  •  Salão Nobre')
def azulejos():
    # Diamond rosettes in blue, chalk and green. Compute the repeat
    # from local wall axes so it also turns the corners of the hall.
    m=surface('Azulejos','829ea7',.477,.137)
    nt=m.node_tree
    coords=nt.nodes.new('ShaderNodeTexCoord')
    v=nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(coords.outputs['Object'],v.inputs[0])
    def op(kind,a,b=None):
        n=nt.nodes.new('ShaderNodeMath')
        n.operation=kind
        nt.links.new(a,n.inputs[0])
        if isinstance(b,float): n.inputs[1].default_value=b
        elif b is not None: nt.links.new(b,n.inputs[1])
        return n.outputs[0]
    u=op('ADD',v.outputs['X'],v.outputs['Y'])
    a=op('COSINE',op('MULTIPLY',u,6.14))
    b=op('COSINE',op('MULTIPLY',v.outputs['Z'],6.14))
    diamond=op('ABSOLUTE',op('ADD',a,b))
    pattern=op('MULTIPLY',diamond,.5)
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    r=ramp.color_ramp
    r.elements[0].color=color('326374')
    r.elements[1].color=color('255b77')
    for i,t in [(.091,'335477'),(.179,'b4c6c6'),(.312,'d6dadb'),
                (.424,'7295ac'),(.514,'496585'),(.626,'b1d2df'),(.791,'ebecd8')]:
        r.elements.new(i).color=color(t)
    nt.links.new(pattern,ramp.inputs[0])
    nt.links.new(ramp.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])


azulejos()
hall=(-6.717,4.713)
p=city_parts()
retaining_wall(p,0,0,-6.681,24.861,19.117,27.517,'Azulejos')
panel(p,.341,6.711,8.641,21.341,9.771,10.741,'Saffron')
for z,h,m in [(.174,.613,'Carved stone'),(6.317,.271,'Pale stone'),
              (10.313,.317,'Lime'),(12.116,.315,'Pale stone'),
              (18.873,.217,'Lime'),(20.417,.431,'Pale stone')]:
    panel(p,0,0,z,25.171,19.481,h,m)
battlements(p,0,-9.471,20.931,24.784,1.114,'Pale stone')
battlements(p,0,9.471,20.931,24.784,1.114,'Pale stone')
for s in (-1,1):
    battlements(p,s*12.316,0,20.931,19.117,1.114,'Pale stone',pi/2)
    x=s*11.871
    lathe(p,x,-9.317,[(7.316,.347),(7.891,1.076),(8.661,1.279),
                      (20.874,1.346)],'Lias',12)
    for z in (9.617,12.417,18.944,20.173):
        p.vertical(x,-9.317,z,z+.163,1.417,'Pale stone',n=12)
    crown(p,x,-9.317,20.811,1.491,9,.697,'Lime')
    p.vertical(x,-9.317,20.831,22.417,1.263,'Lias',n=12)
    dome(p,x,-9.317,22.371,1.473,1.481,'Glazed yellow','Leaf gold',9)
    for j in range(2):
        u=s*(5.871+3.47*j)
        window(p,u,-9.541,13.371,2.011,4.417,1)
        window(p,u,-9.547,7.647,1.586,2.136,0)
        polygon(p,[(u-1.49,17.721),(u+1.49,17.721),(u,18.534)],-9.721,.267,'Pale stone')
        panel(p,u,-9.811,17.644,3.417,.417,.217,'Lime')
        for t in (-1,1):
            oval(p,u+t*1.294,-9.914,18.014,.127,.137,.134,'Carved stone',6)
    terrace(p,s*7.661,-10.316,12.741,6.719,1.831)
    for j in range(5):
        u=s*(4.517+j*1.531)
        panel(p,u,-9.917,12.014,.281,1.247,.573,'Pale stone')
        rail(p,u,-9.731,11.441,u,-10.914,12.721,.141,'Carved stone')
draw(p,'Salão Nobre • tiled walls',*hall)

# A pair of golden, tiled cupolas flank the central Triton arch.
p=city_parts()
for s in (-1,1):
    x=s*3.684
    lathe(p,x,0,[(7.31,.717),(10.491,.691),(11.471,1.124),
                  (22.263,1.113)],'Pale stone',12)
    p.vertical(x,0,19.171,22.631,1.167,'Carved stone',n=12)
    lathe(p,x,0,[(22.413,1.217),(22.631,1.416),(22.933,1.471)],'Pale stone',12)
    p.vertical(x,0,22.761,24.514,1.341,'Azulejos',n=12)
    for j in (-1,0,1):
        a=j*.947
        wedge(p,*move(x,0,a,0,-1.173),20.431,.511,.123,1.421,a,'Embrasure')
    dome(p,x,0,24.421,1.725,1.981,'Glazed yellow','Leaf gold',10)
panel(p,0,.471,7.147,6.871,2.053,14.718,'Lias')
window(p,0,-.621,15.213,3.617,4.911,2)
for s in (-1,1):
    panel(p,s*2.381,-.637,13.973,.386,.533,6.281,'Pale stone')
    turret(p,s*2.374,-.736,19.413,.371,1.476,'Lime','Carved stone')
arch(p,0,-.681,6.493,4.817,5.883,2.783,'Embrasure')
arch(p,0,-.737,6.497,4.013,5.514,2.523,'Oak')
archivolt(p,0,-.932,9.441,2.346,2.854,.361,.713,'Carved stone')
for s in (-1,1):
    panel(p,s*2.441,-.819,6.473,.631,.883,3.173,'Pale stone')
terrace(p,0,-1.113,14.737,5.041,1.507)
draw(p,'Pena • portal and cupolas',hall[0],hall[1]-10.531)

group('12  •  Palácio Velho')
def former(p,label,u=0,v=0,z=0,a=0):
    return draw(p,label,*move(*clock,old,u,v),z,old+a)


p=city_parts()
# The former monastery has four wings around an open cloister.
for x,y,w,L,H,m in [(-8.411,6.741,5.331,20.671,18.191,'Lake'),
                     (4.341,14.714,20.334,5.471,16.516,'Vermilion'),
                     (12.477,5.837,6.721,14.213,17.346,'Lake'),
                     (4.483,-.471,19.774,5.713,16.481,'Vermilion')]:
    retaining_wall(p,x,y,-5.316,w,L,H+5.361,m)
    panel(p,x,y,H-.216,w+.337,L+.441,.357,'Pale stone')
    for s in (-1,1):
        battlements(p,x,y+s*L*.48,H+.11,w,.887,'Rose pink')
        battlements(p,x+s*w*.482,y,H+.11,L,.887,'Vermilion',pi/2)
for x,y in [(-10.947,16.718),(15.781,12.814),(15.711,-1.013),(14.211,-3.117)]:
    turret(p,x,y,13.687,1.141,5.071,'Vermilion','Lead')
for x in (-4.414,7.481,11.211):
    window(p,x,-3.381,12.043,1.677,2.971,1)
    window(p,x,-3.381,8.641,1.331,2.214,detail=False)
# A chapel rises above the rear wing.
panel(p,5.413,13.213,10.717,8.181,11.413,9.114,'Vermilion')
frieze(p,5.413,13.213,[(19.571,8.711,11.967),(22.171,.163,9.441)],'Monastery tiles')
for x in (1.341,9.497):
    turret(p,x,8.116,17.193,.577,3.347,'Rose pink','Carved stone')
rail(p,5.411,8.317,22.013,5.411,8.317,24.116,.117,'Pale stone')
rail(p,4.719,8.317,23.447,6.097,8.317,23.447,.117,'Pale stone')
former(p,'Mosteiro • convent')

# A wing of yellow loggias below the red clock.
p=city_parts()
retaining_wall(p,0,0,-7.441,25.473,7.817,20.271,'Yellow ochre')
for z in (3.717,7.166,12.716):
    panel(p,0,0,z,25.816,8.157,.217,'Pale stone')
for j in range(8):
    x=(j-3.5)*2.916
    window(p,x,-3.931,8.477,1.533,3.323,1)
    window(p,x,-3.927,4.917,1.223,1.457,detail=False)
battlements(p,0,-3.931,12.977,25.416,.917,'Gold limewash')
terrace(p,0,-4.711,7.617,24.917,1.941)
for j in range(10):
    x=(j-4.5)*2.583
    panel(p,x,-4.173,6.719,.474,1.427,.743,'Carved stone')
    rail(p,x,-3.934,6.214,x,-5.183,7.534,.227,'Pale stone')
for s in (-1,1):
    turret(p,s*12.531,-3.716,9.643,1.174,4.663,'Saffron','Glazed yellow',False)
former(p,'Terraço da Rainha • loggia',3.171,-7.241)

p=city_parts()
retaining_wall(p,0,0,-8.,8.317,12.141,19.414,'Vermilion')
battlements(p,0,-5.977,11.431,8.431,.937,'Pale stone')
for s in (-1,1):
    battlements(p,s*4.136,0,11.431,11.917,.974,'Pale stone',pi/2)
    turret(p,s*3.983,-5.921,8.827,.891,3.437,'Rose pink','Lead')
window(p,0,-6.08,6.211,2.713,3.781,2)
former(p,'Terraço do Rei • lookout',19.614,-.36)

group('13  •  Serra de Sintra')
surface('Fern floor','6d8337',.83,texture=('263720',(.561,.516,.602),.047))
surface('Granite lichen','c7be9e',.78,texture=('645d45',(1.943,.671,.783),.071))
surface('Coarse granite','b0a192',.761,texture=('665b52',(2.119,1.271,.849),.077))
surface('Joint granite','928e81',.768,texture=('494945',(1.779,2.461,.811),.086))
surface('Rose granite','c2aa8f',.75,texture=('746256',(1.889,1.457,1.147),.063))


fountain=(2.773,-57.914)
basin=-6.117
lake=(-4.417,-31.371,-6.713)


def inlet(x,d):
    """Distance from the curving middle of the pond in bank radii."""
    v=(d-lake[1])/8.461
    u=(x-lake[0]-.671*sin(3.237*v))/6.171
    return hypot(u,v)


def path(d):
    return (1.314+3.713*sin(.167*(d+42.717))+.837*cos(.317*d)
            +1.676*exp(-((d+27.841)/4.117)**2)+7.477*ease((d+27.113)/12.761))


def terrain(x,d):
    u,v=court(x,d)
    n=.463*noise((x*.141,d*.153,.53))+.371*noise((x*.329,d*.291,.117))
    r=hypot((u+.717)*.0247,(v-.48)*.0437)+n*.077
    shoulder=1-ease((r-.657)/.873)
    woods=1-ease((r-1.671)/1.97)
    undulation=.914*sin(.193*x+.617)*sin(.163*d)+.476*cos(.327*d-.115*x)
    z=-7.373+.018*max(0,-d-42)+2.41*woods+5.468*shoulder
    z+=(1-.96*shoulder)*(undulation+n*1.611)
    # Across the valley, a spine of granite under the castle and a
    # lower shelf for the white houses on the opposite hillside.
    z+=8.014*exp(-((x-25.31)/11.873)**2-((d-28.671)/8.813)**2)
    z+=2.051*exp(-((x-37.113)/8.811)**2-((d-25.11)/8.411)**2)
    z+=1.617*exp(-((x-19.117)/4.987)**2-((d-21.411)/8.673)**2)
    z+=4.617*exp(-((x+27.6)/13.473)**2-((d-24.731)/12.617)**2)
    # The garden walk is cut into the slope. Keep the small square at
    # the pavilion level, then let the stair path climb to the terraces.
    t=ease((d+32.341)/16.716)
    path_z=-6.611+.511*sin(.113*d+.427)+1.473*t
    w=(1-ease((abs(x-path(d))-1.214)/2.117))*(1-ease((d+21.4)/9.1))
    z+=w*(path_z-z)
    # Sink the bed under the animated water. The raised lip of ground
    # extends under the mossy coping even on the coarser phone grid.
    bank=inlet(x,d)
    if bank<1.66:
        bed=lake[2]-.97+1.347*ease((bank-.817)/.254)
        z=bed+(z-bed)*ease((bank-1.19)/.47)
    r=hypot(x-fountain[0],d-fountain[1])
    return z+(basin-z)*(1-ease((r-5.118)*.237))


def mountain(i,j):
    x,d=(i-122)*.5,-132.+j*.489
    return xyz(x,d,terrain(x,d))


grid_mesh('Castle hill',244,361,mountain,'Fern floor')


def vale_dos_lagos():
    """A quiet reach of the lakes, brought nearer to the fountain.
    Pointed merlons echo the Moorish castle on the ridge."""
    group('13b  •  Vale dos Lagos')
    x,d,level=lake
    nt=material('Fjord').node_tree
    bs=nt.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value=.103
    nt.nodes['Bump'].inputs['Distance'].default_value=.014
    greens=bs.inputs['Base Color'].links[0].from_node.color_ramp
    greens.elements[0].color,greens.elements[1].color=color('17443c'),color('739044')
    def water(i,j):
        u,v=(i-36)*.2,(j-46)*.2
        # Follow the bend so the four corners stay below the bank.
        ripple=.008*sin(3.127*u+6.037*v)+.004*cos(7.647*u-5.193*v)
        return xyz(x+u+.671*sin(3.237*v/8.461),d+v,level+ripple-.86*ease((hypot(u/6.171,v/8.461)-1.02)/.107))
    grid_mesh('Lago da Pena',72,92,water,'Fjord')

    def edge(a,r,z):
        v=r*sin(a)
        return 6.171*r*cos(a)+.671*sin(3.237*v),8.461*v,z
    rng=Random(672)
    p=city_parts()
    for i in range(89):
        a,b=2*pi*i/89,2*pi*(i+1)/89
        cap=rng.uniform(.333,.453)
        front=rng.uniform(.943,.96)
        rings(p,[[edge(a,front,h),edge(a,1.064,h),edge(b,1.064,h),edge(b,front,h)]
                 for h in (-.618,cap)],rng.choice(('Granite lichen','Coarse granite','Joint granite')))
        X,Y,Z=edge((a+b)*.5,.986,cap)
        if i%5!=1:
            oval(p,X,Y,Z,.318,.316,.138,rng.choice(('697a26','839f44','4d7121')),7)
        if i%3==1:
            for k in range(8):
                X,Y,_=edge(a+.007*k,rng.uniform(.919,.96),0)
                p.tube((X,Y,-.081),(X+rng.uniform(-.121,.11),Y+.131,rng.uniform(.393,.811)),
                       .032,'56792e',.004,n=4)
    p.draw('Vale • margem de musgo',x,d,level)

    p=city_parts()
    # Leave open space under the arch between the two small towers.
    p.vertical(0,0,-.491,.141,1.66,'Granite lichen',1.47,n=14)
    p.vertical(0,0,.133,.217,1.46,'Carved stone',n=14)
    for u,v,r,h in ((-.747,.076,.582,1.97),(.797,.071,.486,1.48)):
        lathe(p,u,v,[(.176,1.056*r),(.391,1.042*r),(.497,r),(h,r*.926)],'Pale stone',14)
        crown(p,u,v,h,r*.967,9,.223,'Carved stone',corbel=False)
        for j in range(5):
            a=2*j*pi/5
            X,Y=move(u,v,a,0,-r*.97)
            wedge(p,X,Y,.267,.217,.093,.373,a,'Embrasure')
            wedge(p,X,Y,.893,.09,.074,.258,a,'Embrasure')
    for v in (-.317,.29):
        archivolt(p,0,v,.562,.384,.411,.224,.086,'Carved stone')
        battlements(p,0,v,1.091,.967,.211,'Pale stone',n=5)
    panel(p,0,0,1.043,1.141,.654,.083,'Pale stone')
    for i in range(7):
        panel(p,0,-.597-.137*i,.183-.032*i,.564,.143,.056,'Granite lichen')
    p.draw('Vale • pateira',x-1.447,d+1.764,level,-.292)
    lamp('Vale • castelo',xyz(x-1.637,d-.157,level+.536),8.617,.48,'ffca73',
         xyz(x-1.446,d+1.634,level+.891))

    def swan(u,v,a):
        p=city_parts()
        oval(p,0,0,.122,.534,.252,.209,'Lime',14)
        for s in (-1,1):
            oval(p,-.107,s*.134,.219,.427,.144,.193,'Lime')
            for j in range(4):
                p.tube((-.076,s*.17,.257),(-.644+j*.061,s*.164,.464-j*.054),
                       .113,'Pale stone' if j%2 else 'Lime',.012,n=6)
        neck=[(.287,.211,.124),(.441,.346,.103),(.476,.493,.071),(.419,.633,.067),
              (.396,.803,.067),(.469,.919,.083),(.558,.947,.085)]
        for (X,Z,r),(U,W,q) in zip(neck,neck[1:]):
            p.tube((X,0,Z),(U,0,W),r,'Lime',q,n=9)
        oval(p,.577,0,.937,.151,.108,.113,'Lime')
        oval(p,.679,0,.933,.054,.109,.068,'1e242b')
        p.tube((.697,0,.899),(.841,0,.823),.056,'ed6f1d',.02,n=7)
        for i in range(3):
            for s in (-1,1):
                last=None
                for j in range(15):
                    t=.553+j*.164
                    at=(.773*cos(t)-.13*i,s*(.367+.109*i)*sin(t),.019)
                    if last: p.tube(last,at,.011,'a6b995',n=4)
                    last=at
        p.draw('Lago • cisne',x+u,d+v,level,a)
    swan(1.076,-1.163,-.357)
    swan(2.871,-2.174,2.674)
    lamp('Vale • reflexo',xyz(x+2.177,d-3.931,level+3.477),18.63,1.417,'ffebc7',
         xyz(x+1.637,d-1.691,level+.271))
    p=city_parts()
    for a in (1.717,2.573,3.914,4.497,5.427):
        for i in range(9):
            X,Y,_=edge(a+rng.uniform(-.271,.241),rng.uniform(.713,.881),0)
            r=rng.uniform(.091,.164)
            p.vertical(X,Y,.009,.023+r*.094,r,rng.choice(('76a138','617e36','9cb251')),n=7)
            if i%4: continue
            for j in range(6):
                t=j*pi/3
                p.tube((X,Y,.035),(X+r*cos(t)*.75,Y+r*sin(t)*.75,.124),.034,'fff0df',.017,n=4)
            p.vertical(X,Y,.034,.107,.033,'ffce46',n=5)
    p.draw('Lago • nenúfares',x,d,level)


vale_dos_lagos()

# Each landing carries straight runs of steps clear of the boulders.
start_x,start_d=path(-15.074),-15.074
start_h=(terrain(start_x,start_d)-rock_level+.074)/scale
ramp=[(*court(start_x,start_d),start_h),(13.471,-46.617,-12.817),
      (13.471,-36.116,-12.817),(31.716,-30.441,-5.414),(39.177,-27.871,-2.617),
      (39.177,-14.121,4.317),(34.187,-14.121,5.911)]


def ramp_height(x,d,margin):
    u,v=court(x,d)
    for (X,Y,Z),(U,V,H) in zip(ramp,ramp[1:]):
        a,b=U-X,V-Y
        t=max(0.,min(1.,((u-X)*a+(v-Y)*b)/(a*a+b*b)))
        if hypot(u-X-t*a,v-Y-t*b)*scale<margin:
            return rock_level+scale*(Z+(H-Z)*t)
    return None

group('14  •  Pátio dos Arcos')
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



# The upper court projects from the tiled façade, leaving an
# uninterrupted vaulted gallery along the old pilgrim path.
p=city_parts()
retaining_wall(p,-4.68,-10.343,-6.513,25.214,10.831,12.677,'Lias')
panel(p,-4.68,-10.341,6.139,25.728,11.336,.334,'Paving')
for z in (1.411,6.141):
    panel(p,-4.63,-15.641,z,25.621,.661,.217,'Pale stone')
for j in range(6):
    x=-14.751+4.074*j
    y=-15.913
    vault(p,x,y,8.644,1.413,1.381,4.074,10.453,.594,'Carved stone',8)
    panel(p,x,y,6.371,4.083,.857,.839,'Pale stone')
    archivolt(p,x,y-.146,8.643,1.437,1.394,.121,.271,'Lime',8)
    for s in (-1,1):
        panel(p,x+1.731*s,y+.257,6.857,.647,.657,1.833,'Carved stone')
        panel(p,x+1.73*s,y+.244,8.514,.733,.794,.227,'Pale stone')
    panel(p,x,y+.211,10.373,4.107,.927,.248,'Pale stone')
    if j%2:
        window(p,x,y+.147,2.186,1.136,1.867,0,detail=False)
for x in (-16.717,7.47):
    turret(p,x,-15.831,7.713,.884,3.731,'Lias','Glazed yellow',False)
battlements(p,-4.684,-15.714,10.683,24.727,.916,'Pale stone')
# The covered walk above the long yellow retaining wall.
retaining_wall(p,-9.474,-15.813,-10.76,32.413,8.117,12.217,'Yellow ochre')
panel(p,-9.474,-15.813,-10.841,32.87,8.531,.536,'Carved stone')
panel(p,-9.474,-15.813,1.411,32.417,8.317,.326,'Paving')
panel(p,-9.371,-19.714,1.621,32.913,.661,.451,'Pale stone')
battlements(p,-9.447,-19.773,2.131,32.737,.913,'Pale stone')
for j in range(7):
    u=-17.713+j*3.549
    panel(p,u,-19.917,-1.614,.677,.239,1.177,'Carved stone')
    pane(p,u,-20.063,-1.516,.321,.917,'Embrasure')
    wedge(p,u,-19.916,.383,.6,.761,1.251,0,'Carved stone',1.271)
draw(p,'Pena • court and battlements')

p=city_parts()
# Yellow bastion with a round tile-roofed shelter on the upper walk.
lathe(p,0,0,[(-18.711,6.944),(-6.41,6.437),(-4.311,6.267),
              (7.917,6.267)],'Saffron',28)
p.vertical(0,0,foot,-5.217,6.711,'Bedrock',n=28)
p.vertical(0,0,1.661,1.863,6.337,'Pale stone',n=28)
crown(p,0,0,8.073,6.433,29,.981,'Pale stone','Carved stone')
p.vertical(0,1.771,7.611,11.417,3.431,'Yellow ochre',n=20)
lathe(p,0,1.771,[(11.313,3.767),(11.649,3.734),(13.871,.263)],'Kitchen tiles',20)
p.vertical(0,1.771,13.763,14.417,.147,'Leaf gold',n=7)
for j in range(14):
    a=j*pi/7
    rail(p,3.74*cos(a),1.771+3.74*sin(a),11.627,
         .267*cos(a),1.771+.267*sin(a),13.874,.061,'Tile ridge',4)
draw(p,'Pena • round bastion',-24.511,-16.661)
for j in range(-3,3):
    a=j*pi/5
    p=city_parts()
    window(p,0,0,3.413,1.473,2.613,1)
    window(p,0,0,-2.871,1.243,2.343,detail=False)
    draw(p,'Bastion • windows',*move(-24.511,-16.661,a,0,-6.257),0,a)
    p=city_parts()
    window(p,0,0,8.911,.817,1.716,detail=False)
    draw(p,'Bastion • lantern',*move(-24.511,-14.89,a,0,-3.43),0,a)
p=city_parts()
retaining_wall(p,-24.73,-8.671,-10.611,14.773,10.383,16.917,'Yellow ochre')
panel(p,-30.717,-8.216,6.217,4.373,12.113,.417,'Paving')
battlements(p,-32.193,-8.241,6.631,12.373,.847,'Pale stone',pi/2)
draw(p,'Bastion • return')

group('15  •  Entrance terraces')
# Three vaulted openings at the edge of the promontory. Slender kneeling
# piers extend below the rock line on the outside of the hill.
p=city_parts()
for i in range(3):
    x=9.317+i*8.347
    vault(p,x,-20.271,.184,3.289,4.413,8.347,5.817,4.373,'Buttress',12)
    archivolt(p,x,-20.463,.174,3.271,4.411,.476,.573,'Lias',12)
    for s in (-1,1):
        u=x+3.716*s
        retaining_wall(p,u,-18.027,-19.681,.917,4.387,19.938,'Buttress')
        panel(p,u,-18.031,-.167,1.076,4.947,.449,'Carved stone')
        panel(p,u,-20.317,foot,.433,.727,.214-foot,'Rough stone')
panel(p,17.437,-15.227,foot,23.631,2.217,5.563-foot,'Bedrock')
panel(p,17.437,-13.219,5.471,25.497,14.817,.437,'Paving')
panel(p,17.437,-20.023,5.577,25.623,.941,.351,'Pale stone')
battlements(p,17.417,-20.171,5.973,25.61,1.176,'Pale stone')
for x in (5.217,13.491,21.834,30.171):
    panel(p,x,-20.316,foot,.747,.716,5.964-foot,'Buttress')
    turret(p,x,-20.291,4.471,.726,3.213,'Carved stone','Old copper',False)
retaining_wall(p,32.319,-14.421,-13.617,5.411,12.017,19.477,'Vermilion')
battlements(p,32.417,-20.261,5.913,5.511,1.007,'Pale stone')
retaining_wall(p,35.411,-8.716,-12.711,3.747,12.136,19.137,'Lake')
battlements(p,36.917,-8.716,6.431,12.173,.917,'Pale stone',pi*.5)
turret(p,34.897,-20.167,3.871,1.187,4.117,'Vermilion','Lead')
draw(p,'Entrada • arches and ramparts')

p=city_parts()
# A small conical lookout in alternating azulejos.
lathe(p,0,0,[(foot,2.361),(-7.671,2.361),(.817,2.147),(8.171,2.147)],'Lias',16)
crown(p,0,0,8.211,2.337,14,.671,'Pale stone')
p.vertical(0,0,8.177,11.77,1.621,'Carved stone',n=14)
p.vertical(0,0,11.417,11.817,2.173,'Pale stone',n=16)
for j in range(7):
    t=j*2*pi/7
    wedge(p,*move(0,0,t,0,-1.584),8.917,.477,.271,1.941,t,'Embrasure')
for j in range(16):
    for i in range(10):
        a=j*pi/8
        b=a+pi/8
        z=11.773+.537*i
        r=2.219-.211*i
        p.add([(R*cos(t),R*sin(t),H) for R,t,H in [(r,a,z),(r,b,z),
               (r-.211,b,z+.537),(r-.211,a,z+.537)]],[(0,1,2,3)],
              'Lime' if (i+j)%2 else 'Moorish blue')
p.vertical(0,0,17.114,17.778,.074,'Leaf gold',n=6)
oval(p,0,0,17.496,.171,.171,.184,'Leaf gold',6)
draw(p,'Terraço das Cocheiras • watchtower',4.141,-20.317)

group('16  •  Across the Serra')
def haze(tone,opacity):
    m=surface('Atlantic light '+tone,tone,.86)
    nt=m.node_tree
    shader=nt.nodes['Principled BSDF']
    shader.inputs['Specular IOR Level'].default_value=.124
    tint=nt.nodes.new('ShaderNodeEmission')
    tones=dict(dawn='dbb2c8',day='99b9df',evening='9a93a4',dusk='925f78',night='25355a')
    for frame,phase in moments:
        key(tint.inputs[0],'default_value',color(tones[phase]),frame)
    mix=nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=opacity
    nt.links.new(shader.outputs[0],mix.inputs[1])
    nt.links.new(tint.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    return m


hills=Random(8629)
for j,(d0,z0,m) in enumerate([(74.171,-3.877,haze('576882',.727)),(63.611,-2.773,haze('5c6473',.581))]):
    jitter=[hills.uniform(-.051,.057) for i in range(961)]

    def horizon(i,k):
        x=(i-480)*.169
        d=d0+(k-11)*.483
        a=x+.174*(k-11)*cos(.367*x+.115*k)
        h=z0+.503*cos(.381*a+1.613*j)+.289*sin(.236*a+.734*j)
        h+=.273*sin(.727*a+j)+.143*cos(1.473*a+3.141*j)+jitter[i]*exp(-.261*(k-11)**2)
        h+=1.193*exp(-((x+18.113)/10.263)**2)+1.212*exp(-((x-26.611)/11.711)**2)
        h-=1.143*exp(-((x-2.123)/8.419)**2)
        h+=.726*noise(Vector((.392*a,.477*d,.862)))+.294*noise(Vector((.996*a,.598*d,6.748)))
        return xyz(x,d,h-.053*(k-11)**2)

    grid_mesh('Wooded ridge • Cascais',960,15,horizon,m)

forest=['284a3c','516e42','285447','536843','688743','305446','42633f']
ridge('Monte da Lua',6538,51.133,-1.468,.741,.331,forest,trees=1583)
ridge('Downs',6517,41.441,-1.971,1.17,.239,forest,trees=1124)

group('17  •  Granite outcrops')
# Rounded, split boulders with a common dip, bedded in the ground.
quarry=Random(9171)
cracks=[]
stones=['Granite lichen','Granite lichen','Coarse granite','Joint granite','Rose granite']


def granite(p,x,d,z,w,L,h,a):
    limit=ramp_height(x,d,w+1.317)
    if limit is not None: z=min(z,limit-1.247*h)
    n=quarry.choice((6,7,8,9))
    outline=[(w*cos(i*2*pi/n)*quarry.uniform(.891,1.114),
              L*sin(i*2*pi/n)*quarry.uniform(.876,1.169)) for i in range(n)]
    slide=quarry.uniform(.071,.239)
    rows=[]
    for t,r in [(-1.,.641),(-.331,.97),(.348,.978),(.881,.773),(1.,.414)]:
        row=[]
        for u,v in outline:
            k=r*quarry.uniform(.891,1.11)
            X,D=move(x,d,a,u*k+t*w*slide,v*k+.166*L*t)
            H=z+h*(t+.137*v/L-.081*u/w+quarry.uniform(-.077,.071))
            row.append((X,D,H))
        rows.append(row)
    rings(p,rows,quarry.choice(stones))
    if -13<d<8 and abs(x)<17 and h>.831 and limit is None:
        cracks.append((rows[3][round(n*.75)],w))


p=city_parts()
for u,v,span,H in [(-37.146,4.713,2.844,2.416),(-36.274,-5.314,2.776,2.816),
                    (-32.917,-10.717,2.637,2.431),(-29.31,-17.614,2.074,1.493),
                    (-25.761,-23.681,2.367,2.471),(-22.741,-25.617,2.491,2.311),
                    (-18.317,-24.617,1.717,1.971),(-11.417,-21.673,1.817,1.814),
                    (-4.617,-21.613,1.617,1.117),(1.137,-22.916,1.841,1.771),
                    (22.471,-20.741,1.571,1.411),(31.131,-19.713,2.341,2.787),
                    (36.411,-16.31,2.321,2.741),(33.118,-8.917,2.437,2.517),
                    (37.617,1.741,2.973,2.719)]:
    x,d,_=site(u,v)
    for j in range(5):
        X=x+quarry.uniform(-1.847,1.141)
        D=d+quarry.uniform(-1.927,1.327)
        z=terrain(X,D)
        w=quarry.uniform(.364,.767)*span
        h=max(.627,min(H*quarry.uniform(.523,1.311),rock_level+.611-z))
        granite(p,X,D,z-.397,w,w*quarry.uniform(.754,1.014),h,quarry.uniform(.227,1.338))
for j in range(73):
    x=quarry.uniform(-13.617,15.571)
    d=quarry.uniform(-11.416,-3.941)
    z=terrain(x,d)
    r=quarry.uniform(.283,1.313)
    granite(p,x,d,z-.286*r,r,r*quarry.uniform(.681,.991),
            r*quarry.uniform(.774,1.771),quarry.uniform(.434,1.176))
for face in p.draw('Serra • weathered granite',0,0,0).data.polygons:
    face.use_smooth=True

group('18  •  Castelo dos Mouros')
bond('Castle ashlar','b69976','81684e',.571,.227)
castle=District('Castelo • ramparts',1823,.182)
p=city_parts()
for j in range(91):
    x=quarry.uniform(17.613,34.617)
    d=quarry.uniform(23.931,28.741)
    z=terrain(x,d)
    w=quarry.uniform(.417,1.041)
    granite(p,x,d,z-.521,w,.791*w,1.133*w,quarry.uniform(.087,1.441))
castle.finish(p,0,0,0)
ridge_wall=[(15.471,24.117),(17.541,25.117),(19.427,25.431),(20.819,26.44),
        (23.731,26.619),(26.241,27.483),(27.64,27.927),(30.114,27.883),
        (31.711,26.313),(33.726,26.16),(36.261,25.763)]
for j,(x,d) in enumerate(ridge_wall):
    z=terrain(x,d)
    if j:
        X,D=ridge_wall[j-1]
        a=atan2(d-D,x-X)
        p=city_parts()
        L=hypot(d-D,x-X)
        for i in range(6):
            u=L*(i+.5)/6
            t=terrain(X+u*cos(a),D+u*sin(a))+1.314
            # Step the face at each joint. Courses still lap at the back, but
            # adjacent stones no longer share a sliver of visible surface.
            panel(p,u,0,t-2.831,L/6+.013,.461+.019*(i%2),2.817,'Castle ashlar')
            panel(p,u,0,t-.046,L/6+.017,.517+.019*(i%2),.111,'Carved stone')
            panel(p,u,0,t+.031,L*.091,.363,.239,'Rough stone')
        castle.finish(p,X,D,0,a)
    if j in (3,6,8): continue
    h=3.217 if j==5 else 2.167
    w=1.931 if j==5 else 1.361
    p=city_parts()
    panel(p,0,0,-1.446,w,w,h+1.431,'Castle ashlar')
    panel(p,0,0,h-.18,w+.131,w+.131,.211,'Rough stone')
    for s in (-1,1):
        for i in range(4):
            panel(p,(i-1.5)*.271*w,s*w*.443,h,.143*w,.177,.317,'Carved stone')
        for i in (-1,0,1):
            panel(p,w*.443*s,.263*i*w,h,.177,.141*w,.317,'Carved stone')
        panel(p,s*.216,-w*.51,h-.972,.096,.083,.491,'Embrasure')
    castle.finish(p,x,d,z,.197)

group('19  •  Tritão')
# Shell canopy, sea creature and stone branches cut in relief above
# the passage. The torso bridges the archivolt and upper balcony.
surface('Triton','877c61',.729,texture=('52544b',(1.511,.685,1.073),.031))
p=city_parts()
for j in range(13):
    a=(j-6)*.184
    rail(p,0,-1.371,12.134,1.944*sin(a),-1.416,12.167+.921*cos(a),
         .147,'Carved stone')
oval(p,0,-1.533,12.814,.484,.333,.686,'Triton')
oval(p,0,-1.606,13.538,.291,.317,.397,'Triton')
oval(p,0,-1.516,13.814,.418,.384,.237,'Rough stone')
for s in (-1,1):
    rail(p,s*.347,-1.513,13.214,s*.723,-1.541,13.713,.144,'Triton')
    rail(p,s*.721,-1.537,13.71,s*.634,-1.683,14.484,.136,'Triton')
    rail(p,s*.113,-1.537,12.611,s*.441,-1.973,12.316,.19,'Triton')
    rail(p,s*.441,-1.966,12.318,s*1.281,-1.616,12.609,.164,'Triton')
    for j in range(4):
        oval(p,s*(1.137+j*.417),-1.141,12.831-.213*j,.326,.281,.371,'Triton')
    points=[(1.871,14.616),(2.301,15.413),(2.249,16.716),
            (2.386,18.036),(1.711,19.311),(.541,19.916),(.743,20.617)]
    for (x,z),(X,Z) in zip(points,points[1:]):
        rail(p,s*x,-1.063,z,s*X,-1.047,Z,.137,'Carved stone')
        oval(p,X*s,-1.021,Z,.203,.214,.241,'Pale stone',7)
    for j in range(3):
        t=14.716+j*1.473
        rail(p,s*2.237,-1.117,t,s*2.871,-.791,t+1.117,.076,'Pale stone')
        oval(p,s*2.874,-.782,t+1.036,.271,.314,.317,'Carved stone')
# Radiating shell and a little carved crown above the twin opening.
rail(p,0,-.864,20.671,0,-1.141,20.671,.741,'Lime',14)
rail(p,0,-1.141,20.671,0,-1.226,20.671,.617,'Carved stone',14)
for j in range(5):
    t=j*2*pi/5+pi/2
    oval(p,.341*cos(t),-1.247,20.671+.341*sin(t),.176,.123,.157,'Lime',6)
draw(p,'Tritão • shell and window',hall[0],hall[1]-10.531)

group('20  •  Vila de Sintra')
surface('Whitewash','fff6e7',.739,texture=('e5c9a7',(2.19,1.697,1.049),.028))
surface('Lemon stucco','ffe097',.761,texture=('ce9c61',(2.61,2.252,1.36),.032))
surface('Apricot','f7bc84',.71,texture=('d8855a',(1.49,2.669,1.514),.033))
surface('Blue stucco','add6dd',.768,texture=('6e939e',(2.374,1.553,.732),.034))
surface('Dusty pink','fab8a6',.711,texture=('c06f57',(1.736,1.862,.729),.038))
surface('Clay tile','c9683e',.717,texture=('8c3928',(6.72,4.18,4.959),.024))
surface('Sun tile','e97f49',.722,texture=('ad4223',(4.381,5.06,4.017),.031))
surface('Old tile','b55435',.761,texture=('793926',(4.71,5.941,5.07),.033))
town=Random(23871)
walls=['Whitewash']*6+['Lemon stucco','Apricot','Dusty pink','Blue stucco']
roofs=['Clay tile','Sun tile','Old tile','tile','Clay tile']

village=District('Vila • roofscape',5739,.134)
inland=District('Vila • beyond the pass',7394,.231)
chimneys=(-24.736,21.713)
zv=terrain(*chimneys)+.293
plaza=District('Palácio da Vila',5366,.103)
p=city_parts()
# At town scale, the two characteristic conical kitchen chimneys.
for s in (-1,1):
    x=1.317*s
    panel(p,x,0,-1.611,2.711,3.171,3.613,'Whitewash')
    lathe(p,x,0,[(1.817,1.399),(2.311,1.274),(5.814,.441),
                  (5.984,.477),(6.112,.421)],'Whitewash',16)
    p.vertical(x,0,5.871,5.923,.477,'Pale stone',n=12)
    p.vertical(x,0,6.096,6.117,.33,'Rough stone',n=12)
panel(p,0,-2.316,-1.316,7.124,2.717,3.277,'Whitewash')
frieze(p,0,-2.316,[(1.834,7.416,2.933),(2.748,5.993,.074)],'Clay tile')
for j in range(7):
    arch(p,(j-3)*.876,-3.71,.771,.313,.717,.191,'Gallery glass',5)
for s in (-1,1):
    panel(p,s*3.716,-1.163,-1.71,1.944,4.613,4.189,'Whitewash')
    frieze(p,s*3.716,-1.163,[(2.356,2.217,4.917),(3.113,.046,2.713)],'Sun tile')
    for j in (-1,1):
        arch(p,s*3.716+j*.417,-3.497,1.273,.31,.741,.163,'Gallery glass',5)
plaza.finish(p,*chimneys,zv,.178)
lots=Plots()
lots.reserve(*move(*chimneys,.178,0,-1.013),9.83,6.36,.178)
for i in range(11):
    for j in range(21):
        x=-51.914+j*2.193+town.uniform(-.125,.125)
        d=8.717+i*2.912+town.uniform(-.34,.34)
        if x> -16.17 and d<19: continue
        if abs(x-chimneys[0])<6.044 and abs(d-chimneys[1]+1.7)<5.517: continue
        if town.random()<.317: continue
        w=town.uniform(1.411,2.324)
        L=town.uniform(1.217,1.924)
        h=town.uniform(1.214,1.977)
        wall,roof=town.choice(walls),town.choice(roofs)
        a=town.uniform(-.141,.163)
        w,L=fit_plot(min(w,2.079),L,a)
        if not lots.reserve(x,d,w+.096,L+.096,a): continue
        # A lower floor on the downhill side keeps the ridges level.
        z=terrain(x,d)-1.21
        (village if d<21 else inland).house(
            x,d,z,w,L,h+1.142,4,wall,roof,a,style='hip',rise=L*.285,
            bays=3,chimneys=int(i%3==0),roof_detail=d<21)

group('21  •  The park')
woods=Random(37814)
forest_rng=Random(74108)
branches=city_parts()
greens=['1d4329','32612c','49792e','779534','96ae36','bdd149','536e26',
        '748045','6c987a','92b78e','adb04a','376b52','b2b88c','9d9136',
        'd5ac3b','487341','849d39','dbb744']
leaves=Batch([foliage('Sintra canopy '+t,t) for t in greens])
shades=[(0,1,2),(1,2,3),(0,11,15),(6,2,4),(0,7,8),(1,15,16),
        (2,16,5),(6,3,10),(1,7,9),(1,2,16),(6,13,14)]


def flush():
    global branches
    branches.draw('Forest canopy • trunks',0,0,0)
    branches=city_parts()
    if leaves.vs:
        leaves.flush('Forest canopy')['breeze']=.342


def crownlet(c,r,h,shade,detail):
    shadow,green,lit=shade
    # An asymmetric heart, with a broken fringe of small leaf sprays.
    rim=[]
    for i in range(7):
        a=2*pi*i/7
        rim.append(c+xyz(r*.539*cos(a),r*.539*sin(a),h*woods.uniform(-.133,.151)))
    bottom=c-up*h*.516
    top=c+up*h*.49
    for i,v in enumerate(rim):
        u=rim[(i+1)%7]
        leaves.face([bottom,u,v],woods.choice((shadow,shadow,green)))
        leaves.face([v,u,top],woods.choice((shadow,green,green,lit)))
    N=31 if detail else 19
    for i in range(N):
        a=i*2.399+woods.uniform(-.213,.241)
        t=woods.uniform(-.717,1.)
        edge=xyz(-sin(a),cos(a),0)
        side=xyz(cos(a),sin(a),0)
        reach=side*r*sqrt(1-t*t)+up*h*t
        bud=c+reach*.416
        point=c+reach*woods.uniform(.897,1.246)
        mid=bud.lerp(point,.547)+up*h*.134
        v=edge*r*woods.uniform(.179,.329)
        tone=woods.choice((green,lit,green) if t>.129 else (green,shadow))
        leaves.face([bud,mid+v,point,mid-v],tone)
        if detail or i%2:
            for s in (-1,1):
                stem=mid+v*s*.394
                tip=point+s*v*woods.uniform(.591,1.114)+up*h*woods.uniform(-.111,.091)
                body=stem.lerp(tip,.416)+up*h*.083
                b=v*woods.uniform(.231,.537)
                leaves.face([stem,body+b,tip,body-b],woods.choice((green,tone,lit)))


def tree(x,d,z,h,spread=1,pine=False,tone=None,fine=False):
    span = TreeSpan(x, d, z, leaves, branches)
    base=Vector((x,d,z-.121))
    fork=base+Vector((woods.uniform(-.037,.049),-.017,.507 if pine else .29))*h
    branches.tube(base,fork,.042*h,'Bark',.023*h,n=5)
    shade=shade_pine if pine else (tone or woods.choice(shades))
    count=(12 if fine else 8) if not pine else (10 if fine else 7)
    for i in range(count):
        t=i*2.399+woods.uniform(-.312,.264)
        k=(i+.5)/count
        radial=spread*woods.uniform(.727,1.167)*(.297 if pine else .226)
        radial*=1.14-.927*k*k
        elevation=(.746+.163*k if pine else .414+.417*k)
        tip=base+Vector((radial*cos(t),radial*sin(t),elevation))*h
        joint=fork.lerp(tip,.474)-up*h*(.037 if pine else .014)
        if i%2 or pine or fine:
            branches.tube(fork,joint,h*.016,'Bark',h*.009,n=4)
            branches.tube(joint,tip,h*.009,'Bark',h*.004,n=4)
        r=h*woods.uniform(.173,.249)
        crownlet(xyz(*tip),r*spread,(.519 if pine else .967)*r,shade,fine)
    span.finish()


shade_pine=(0,6,2)


def cypress(x,d,z,h,spread=1):
    span = TreeSpan(x, d, z, leaves, branches)
    shade=woods.choice([(0,1,4),(0,2,4),(1,4,5),(0,1,8),(1,7,8)])
    r=woods.uniform(.066,.104)*h*spread
    branches.vertical(x,d,z-.127,z+.824*h,.214*r,'Bark',.071*r,n=5)
    lean=woods.uniform(-.373,.317)*r
    for i in range(93):
        t=(i+.31)/93
        a=i*2.399+woods.uniform(-.21,.195)
        k=(.6+.451*sin((t+.091)*pi))*(1-.876*t*t)*woods.uniform(.772,1.174)
        base=xyz(x+t*lean,d,z+(.119+t*.817)*h)
        out=xyz(cos(a),sin(a),0)
        side=xyz(-sin(a),cos(a),0)
        end=base+out*r*k+up*h*(.098-.031*t)
        v=side*r*k*.594
        mid=base.lerp(end,.744)-up*.037*h
        tone=woods.choice((shade[0],shade[1],shade[1],shade[2]))
        leaves.face([base,mid+v,end,mid-v],tone)
        for j in (-1,1):
            core=mid+j*v*.511
            tip=core+out*k*r*.341+up*woods.uniform(.047,.139)*h
            edge=v*.49
            leaves.face([core,core+edge+up*h*.047,tip,core-edge+up*h*.047],
                        woods.choice((tone,tone,shade[2])))
    span.finish()



# The oaks and pines on each ridge are recoloured in small groups so
# the canopy reads as a succession of slopes even at phone scale.
for i in range(13):
    for j in range(41):
        x=(j-20)*2.437+forest_rng.uniform(-.743,.771)
        d=34.731-i*2.967+forest_rng.uniform(-1.037,1.091)
        z=terrain(x,d)
        u,v=court(x,d)
        if -42<u<41 and -22<v<29: continue
        castle_hill=14.171<x<37.717 and d>18
        if castle_hill and 25<d<30: continue
        if x< -16.117 and d>9:
            if abs(x+24.73)<7 and 12.717<d<26.713: continue
            if forest_rng.random()<.637: continue
            H=forest_rng.uniform(1.374,2.841)
        elif castle_hill:
            H=forest_rng.uniform(1.473,2.319) if d>22 else forest_rng.uniform(2.14,3.716)
        else:
            H=forest_rng.uniform(3.937,6.684)
        if d<18 and x< -15.417:
            H*=.613+.387*ease((abs(x+23.714)-3.711)*.184)
        if abs(x)<12.871 and d<5:
            H=min(H,-1.616-z+max(0.,abs(x)-6.517)*.337)
        if not lots.fits(x,d,.34,.34): continue
        limit=ramp_height(x,d,1.173)
        if limit is not None: continue
        limit=ramp_height(x,d,2.571)
        if limit is not None:
            H=min(H,(limit-z-.173)*.72)
        if H<.941: continue
        if (j+2*i)%9==1:
            cypress(x,d,z,H*1.347,1.431)
        else:
            tree(x,d,z,H,1.347,(i+3*j)%8==1,forest_rng.choice(shades[:8]))
    if i%3==0: flush()

for i in range(31):
    for j in range(25):
        x=(j-12)*3.731+forest_rng.uniform(-1.197,1.233)
        d=-4.317-i*3.711+forest_rng.uniform(-1.171,1.184)
        if abs(x)>43+.221*d: continue
        if abs(x-path(d))<3.417 or hypot(x-fountain[0],d-fountain[1])<8.183: continue
        if inlet(x,d)<1.23: continue
        if abs(x-2.417)<6.584 and -77<d< -63: continue
        z=terrain(x,d)
        u,v=court(x,d)
        if -39.116<u<38.121 and -25.717<v: continue
        if 7.317<x<17.381 and -17.717<d< -3.311: continue
        elevation=1.717*noise((x*.131,d*.197,.113))+.671*sin(.137*d+.171*x)
        H=forest_rng.uniform(4.773,7.617)+elevation
        if d> -31.871 and abs(x)<19.137:
            cap=-1.827+.149*(-d-5)+.313*max(0,abs(x)-6.731)
            H=min(H,cap-z)
        if -30<d and x< -15.414:
            H*=.711+.289*ease((abs(x+23.714)-3.714)*.17)
        if ramp_height(x,d,1.451) is not None: H*=.274
        if d<lake[1] and abs(x-lake[0])<7.9:
            H=min(H,.871+(lake[1]-d-6.167)*.176)
        if H<1.411: continue
        fine=abs(x)<16.371 and -98.771<d< -7.433
        if (i+3*j)%13==2:
            cypress(x,d,z,H*1.214,1.311)
        else:
            tree(x,d,z,H,forest_rng.uniform(.973,1.337),i%4==1 and j%3,
                 forest_rng.choice(shades),fine)
    if i%4==2: flush()

for x,d,Z,H,w in [(-13.41,-1.317,-.14,4.413,1.21),(-12.317,-2.713,.11,4.947,1.217),
                  (-10.483,-5.313,-.271,3.741,1.341),(-8.311,-5.714,-.127,4.267,1.121),
                  (-5.861,-4.373,-.417,3.931,1.171),(-3.817,-7.171,-.847,3.717,1.347),
                  (-.316,-5.174,-1.514,3.247,1.214),(3.117,-5.616,-.713,4.613,1.317),
                  (4.417,-4.711,-.314,4.471,1.172),(11.331,-.417,-.143,4.471,1.173),
                  (13.871,-1.743,1.116,5.711,1.113),(15.831,3.747,1.781,5.877,1.113)]:
    z=terrain(x,d)
    h=min(Z-z,H)
    if ramp_height(x,d,1.337) is not None: continue
    if h>1.331: tree(x,d,z,h,w,False,forest_rng.choice(shades),True)
flush()

group('22  •  Fonte dos Passarinhos')
surface('Roseira tile','7ea6b4',.446,.114,('325069',(6.417,2.314,5.627),.013))
surface('Weathered dome','daa94a',.671,.094,('876e3a',(2.319,1.867,2.631),.028))
surface('Pavilion band','c49448',.657,.083,('8b6333',(1.417,1.473,4.739),.021))
surface('Fountain pool','5f9a9b',.234,.317,('164b54',(1.281,2.146,7.471),.011))
surface('Fountain jet','a4d3d3',.171,.348,glow=.23)
surface('Valley path','d5bd95',.757,texture=('927759',(4.179,4.621,3.177),.034))
surface('Paving stone','c0ad91',.757,texture=('97806d',(4.41,4.713,3.176),.031))
facing=radians(-13.941)
shrine=.493


def spring(u,v,h=0):
    return *move(*fountain,facing,u*shrine,v*shrine),basin+h*shrine


def set_stone(p,label,u=0,v=0,h=0,a=0):
    ob=p.draw(label,*spring(u,v,h),facing+a)
    ob.scale=(shrine,)*3
    return ob


# Eight facets, the front three open into the domed room. The
# blue-and-yellow rosettes follow the reveal of each arch.
p=city_parts()
for i,(z,r,m) in enumerate([(-.63,5.471,'Buttress'),(.141,5.173,'Pale stone'),
                           (.336,4.841,'Paving stone')]):
    p.vertical(0,0,z,z+(.811 if i==0 else .213),r,m,n=24)
for z,r,h,m in [(5.463,4.683,.237,'Pale stone'),(5.659,4.717,.316,'Roseira tile'),
                (5.941,4.874,.196,'Carved stone'),(6.114,4.871,.174,'Pale stone')]:
    lathe(p,0,0,[(z,r),(z+h,r)],m,8,pi/8)
# A shallow stone dome, weathered at its thick equatorial band.
profile=[(6.216,4.337),(6.486,4.341),(7.113,4.191),(7.416,4.076),
         (8.117,3.784),(8.647,3.281),(9.213,2.381),(9.641,1.237),(9.816,.147)]
first=len(p.fs)
lathe(p,0,0,profile,'Weathered dome',32)
dome_faces=range(first,len(p.fs)-2)
lathe(p,0,0,[(6.717,4.337),(7.311,4.217)],'Pavilion band',32)
for z,r in [(6.636,4.369),(7.286,4.316)]:
    lathe(p,0,0,[(z,r),(z+.11,r-.043)],'Carved stone',32)
for j in range(57):
    a=2*pi*j/57
    x,y=move(0,0,a,0,-4.291)
    wedge(p,x,y,6.877,.091,.107,.317+.121*sin(5*a),a,'Weathered dome')
    wedge(p,*move(x,y,a,.161,0),6.831,.211,.11,.117,a,'Weathered dome')
lathe(p,0,0,[(9.764,.561),(9.831,.591),(10.13,.257),(10.277,.11)],'Pavilion band',10)
oval(p,0,0,10.367,.216,.213,.241,'Pavilion band',7)
# A little central basin and drinking jet stand inside the open screen.
lathe(p,0,0,[(.411,.971),(.741,1.136),(1.183,1.241),(1.316,1.441),
             (1.321,1.224),(1.074,1.187)],'Carved stone',14,caps=False)
p.vertical(0,0,1.083,1.139,1.197,'Fountain pool',n=16)
p.vertical(0,0,1.11,1.621,.217,'Old copper',.119,n=7)
p.vertical(0,0,1.611,2.077,.047,'Fountain jet',.031,n=5)
pavilion=set_stone(p,'Fonte dos Passarinhos • dome and bowl')
for i in dome_faces:
    pavilion.data.polygons[i].use_smooth=True

for j in range(-3,5):
    a=j*pi/4
    p=city_parts()
    r=4.314
    w=2*r*(2**.5-1)
    if abs(j)<=1 or j==4:
        vault(p,0,-.153,3.414,1.013,1.293,w,5.571,.571,'Azulejos',10)
        for s in (-1,1):
            panel(p,s*(w*.25+.513),.134,.513,w*.5-1.021,.583,2.911,'Azulejos')
            panel(p,s*1.174,-.163,.527,.221,.217,2.917,'Lime')
            panel(p,s*1.174,-.192,3.171,.341,.267,.247,'Carved stone')
            panel(p,s*1.143,-.183,.513,.41,.267,.384,'Pale stone')
        archivolt(p,0,-.214,3.417,1.024,1.347,.179,.273,'Pale stone',10)
        if j:
            for k in range(7):
                x=(k-3)*.301
                p.vertical(x,-.181,.524,3.413+1.317*sqrt(1-x*x),.041,'Wrought iron',n=4)
            for z in (.787,2.113,3.371):
                panel(p,0,-.174,z,2.137,.113,.081,'Wrought iron')
    else:
        panel(p,0,.117,.514,w,.581,5.047,'Azulejos')
        rail(p,0,-.196,2.883,0,-.246,2.883,.913,'Embrasure',16)
        archivolt(p,0,-.311,2.883,.913,.913,.16,.194,'Pale stone',16,0,2*pi)
        for k in (-1,0,1):
            x=k*.417
            H=sqrt(.913**2-x*x)
            p.vertical(x,-.281,2.883-H,2.883+H,.051,'Wrought iron',n=5)
    for s in (-1,1):
        panel(p,s*w*.469,-.171,.464,.116,.111,4.883,'Cobalt')
        panel(p,s*w*.423,-.171,.464,.114,.113,4.883,'Glazed yellow')
        for k in range(9):
            u=s*1.396
            z=1.116+.417*k
            polygon(p,[(u,z-.19),(u+.146,z),(u,z+.19),(u-.146,z)],-.224,.081,
                    'Cobalt' if k%2 else 'Leaf gold')
    for k in range(8):
        u=(k-3.5)*w/8
        polygon(p,[(u,4.871),(u+.231,5.114),(u,5.337),(u-.231,5.114)],-.191,.087,
                'Cobalt' if k%2 else 'Glazed yellow')
    set_stone(p,'Fonte dos Passarinhos • tilework',*move(0,0,a,0,-r),0,a)

p=city_parts()
p.vertical(0,0,-.736,.064,9.316,'Paving stone',n=36)
p.vertical(0,0,.051,.091,8.846,'Valley path',n=36)
set_stone(p,'Fonte dos Passarinhos • clearing')

group('23  •  Vale dos Lagos')
def path_surface(i,j):
    d=-114.137+j*.236
    x=path(d)+(i-5)*.247
    return xyz(x,d,terrain(x,d)+.071)


grid_mesh('Road bed',10,420,path_surface,'Valley path')
p=city_parts()
for s in (-1,1):
    for j in range(186):
        d=-114.14+j*.533
        if hypot(path(d)-fountain[0],d-fountain[1])<4.834: continue
        x=path(d)+s*1.237
        a=atan2(.53,path(d+.531)-path(d))
        wedge(p,x,d,terrain(x,d)-.013,.638,.196,.189,a,'Paving stone')
p.draw('Marble tiles • path edge',0,0,0)

group('24  •  The Pilgrims’ Way')
# A run of shallow steps, a flat landing under the gateway, then
# a second climb turning up the side of the red wing.
flights=[]
for i,((x,y,z),(u,v,h)) in enumerate(zip(ramp,ramp[1:])):
    L=hypot(u-x,v-y)
    a=atan2(v-y,u-x)
    n=max(1,round((h-z)/.157))
    flights.append((x,y,z,h,a,L,n))
    p=city_parts()
    for j in range(n):
        q=(j+.5)*L/n
        H=z+(h-z)*(j+1)/n
        panel(p,q,0,H-1.314,L/n+.027,4.636,1.169,'Lias')
        panel(p,q,0,H-.167,L/n+.087,4.747,.184,'Paving')
    # Retaining spandrels and handrails follow the incline, including
    # the underside seen through the arches.
    polygon(p,[(0,foot),(L,foot),(L,h-.663),(0,z-.663)],
            -2.114,4.227,'Buttress')
    for s in (-1,1):
        y0=s*2.191
        polygon(p,[(0,z-.877),(L,h-.877),(L,h+.813),(0,z+.813)],
                y0-.213,.427,'Vermilion' if i>1 else 'Buttress')
        rail(p,0,y0,z+.836,L,y0,h+.836,.239,'Carved stone',5)
        if i!=1:
            for j in range(1,max(2,round(L*.214))):
                t=j/max(2,round(L*.214))
                X=t*L
                H=z+t*(h-z)
                panel(p,X,y0,H-.914,.847,.841,2.017,'Pale stone')
                panel(p,X,y0,H+1.064,1.017,1.016,.231,'Lias')
                oval(p,X,y0,H+1.443,.194,.193,.231,'Pale stone')
    draw(p,'Pena • rising stair',x,y,0,a)
    p=city_parts()
    p.vertical(0,0,foot,h,3.113,'Lias',n=12)
    draw(p,'Pena • landing',u,v)

p=city_parts()
vault(p,0,-1.673,3.841,2.117,2.537,9.377,7.673,3.347,'Buttress',14)
for s in (-1,1):
    panel(p,s*3.377,0,-9.617,2.631,3.347,13.466,'Buttress')
    panel(p,s*2.167,-1.714,0,.411,.547,4.117,'Lias')
    panel(p,s*2.774,-1.737,0,.714,.67,4.137,'Pale stone')
    panel(p,s*3.974,-1.714,0,.643,.871,7.414,'Carved stone')
    panel(p,s*2.417,-1.827,3.713,1.214,.871,.261,'Lime')
    turret(p,s*4.177,-1.241,5.116,1.113,3.774,'Carved stone','Lead')
    turret(p,s*4.177,1.317,5.113,.927,3.331,'Carved stone','Lead')
    window(p,s*3.477,-1.723,4.491,.674,1.326,detail=False)
archivolt(p,0,-2.047,3.841,2.141,2.536,.221,.773,'Pale stone',14)
archivolt(p,0,-1.881,3.841,2.613,2.947,.413,.641,'Azulejos',14)
for j in range(17):
    t=j*pi/16
    rail(p,2.337*cos(t),-1.941,3.841+2.73*sin(t),2.69*cos(t),-1.941,
         3.841+3.164*sin(t),.099,'Pale stone')
panel(p,0,0,7.613,9.781,3.741,.421,'Pale stone')
battlements(p,0,-1.608,8.117,8.373,1.417,'Lias',n=7)
# A shield under the pediment.
polygon(p,[(-.671,7.661),(-.471,6.914),(0,6.477),(.471,6.914),
           (.671,7.661)],-2.131,.327,'Lake')
for x,z in [(0,7.391),(0,7.127),(0,6.881),(-.24,7.127),(.24,7.127)]:
    panel(p,x,-2.187,z,.143,.121,.162,'Lime')
oval(p,0,-1.911,7.731,.671,.391,.264,'Leaf gold',8)
draw(p,'Pena • portal',13.471,-41.731,-12.817)

# A connecting balcony and slender pilasters at the obscured western return.
p=city_parts()
for i in range(6):
    z=-6.147+i*.933
    panel(p,0,-.117,z,20.471,.341,.731,'Lias')
panel(p,0,-.171,-.416,20.171,.411,.317,'Pale stone')
panel(p,0,-.214,1.717,20.714,.487,.371,'Carved stone')
for j in range(6):
    window(p,(j-2.5)*3.331,-.137,.161,.891,1.254,detail=False)
draw(p,'Palácio Novo • basement',-39.14,12.973,0,-pi/2)

group('25  •  The castle flags')
# The green and red modern flag and earlier phases of the Portuguese
# colours on the castle ridge. The hoist is the first vertex.
surface('Portugal green','17804a',.734,texture=('095326',(1.134,1.217,.371),.011))
surface('Portugal red','f02b29',.725,texture=('ba1717',(1.211,2.314,.617),.01))
surface('Flag white','fffcec',.751,texture=('e7e4d7',(1.417,.867,.561),.009))
for index in (2,5,7):
    x,d=ridge_wall[index]
    z=terrain(x,d)+(3.217 if index==5 else 2.417)
    width=1.624 if index==5 else 1.086
    h=1.816*width
    p=city_parts()
    p.vertical(0,0,-.237,h+.157,.039,'Pale stone',.026,n=5)
    oval(p,0,0,h+.137,.077,.077,.077,'Leaf gold',6)
    p.draw('Castelo • flagpole',x,d,z)

    def ribbon(i,j):
        t,v=i/30,j/20
        w=.121*sin(t*7.441+.681*v)+.037*cos(t*17.341-.174*v)
        return t*width,t*width*w,-width*(v*2/3+.084*t+.064*t*sin(7.81*t-.813*v))

    def field(i,j):
        if index==2:
            return 'Cobalt' if 13<=i<=16 or 8<=j<=11 else 'Flag white'
        if index==7:
            return 'Portugal green'
        u,v=i-11.5,j-9.5
        if abs(u)<2.47 and abs(v)<2.61:
            if abs(u)<1.51 and abs(v)<1.51: return 'Flag white'
            return 'Portugal red'
        if u*u+v*v<15.614: return 'Leaf gold'
        return 'Portugal green' if i<12 else 'Portugal red'

    p=city_parts()
    for i in range(30):
        for j in range(20):
            p.add([ribbon(i+u,j+v) for u,v in [(0,0),(0,1),(1,1),(1,0)]],
                  [(0,1,2,3)],field(i,j))
    p.draw('Castelo • flags',x,d,z+h,-.123)['breeze']=1.

group('26  •  The visitors')
coats=['32679b','df5137','f1bb48','53714b','c45f73','fff3db','304276','ae662d']
walk=[]
for x,y,h,n in [(-14.4,-16.88,1.753,2),(-10.87,-17.71,1.751,3),
                (-3.617,-18.44,1.757,1),(1.281,-17.81,1.754,2),
                (-13.78,-12.77,6.487,1),(-6.33,-10.73,6.474,2),
                (-.311,-12.617,6.474,2),(8.36,-18.33,5.927,2),
                (16.616,-17.47,5.921,3),(23.31,-18.17,5.931,2),
                (29.991,-17.88,5.924,1)]:
    walk.append((*site(x,y,h),n))
for i,a in enumerate((.51,.17,.53,.438,.34)):
    x,y,z=ramp[i]
    u,v,h=ramp[i+1]
    walk.append((*site(x+(u-x)*a,y+(v-y)*a,z+(h-z)*a+.071),2 if i%2 else 1))


def footing(x,d,level):
    # Locate the actual tread under each visitor on the rising path.
    u,v=court(x,d)
    for X,Y,z,h,a,L,n in flights:
        along,across=move(0,0,-a,u-X,v-Y)
        if 0<along<L and abs(across)<1.9:
            j=min(n,1+int((along+.0435)*n/L))
            return rock_level+scale*(z+(h-z)*j/n+.017)
    return level


strollers('Pena • on the terraces',3846,walk,coats,.524,ground=footing)
walk=[(*spring(x,y,.127),n) for x,y,n in [(-3.416,-5.416,2),(.831,-6.343,1),
                                         (5.773,-2.617,2),(-6.344,-1.77,1)]]
for j,d in enumerate((-104.37,-87.31,-72.24,-67.14,-64.81,-52.74,-48.18,-42.11,
                      -34.413,-31.874,-24.717,-17.31)):
    x=path(d)+.29*sin(j*3.117+.314)
    walk.append((x,d,terrain(x,d)+.093,2 if j%3 else 1))


def path_level(x,d,level):
    if hypot(x-fountain[0],d-fountain[1])<8.846*shrine:
        return basin+.091*shrine
    return terrain(x,d)+.071


strollers('Fonte dos Passarinhos • visitors',1671,walk,coats,.63,ground=path_level)


def lantern(x,d,z,h=.817,a=0):
    p=city_parts()
    p.vertical(0,0,-.031,.141*h,.093*h,'Wrought iron',n=6)
    p.vertical(0,0,.113*h,.716*h,.051*h,'Wrought iron',.031*h,n=5)
    p.vertical(0,0,.671*h,.793*h,.093*h,'Dark bronze',.07*h,n=6)
    p.vertical(0,0,.745*h,.931*h,.073*h,'Lantern',.127*h,n=6)
    p.vertical(0,0,.907*h,.991*h,.153*h,'Wrought iron',.051*h,n=6)
    p.vertical(0,0,.963*h,1.071*h,.031*h,'Dark bronze',n=5)
    for t in (0.,pi):
        rail(p,.071*h*cos(t),0,.741*h,.111*h*cos(t),0,.921*h,.013*h,'Wrought iron',4)
    p.draw('Pena • lantern',x,d,z,a)
    lamp('Pena • lantern',xyz(x,d,z+.831*h),5.79*h,.347*h,'ffad54')


for d in (-103.711,-88.731,-77.416,-67.613,-51.447,-40.281,-31.771,-21.81,-16.487):
    x=path(d)+1.417
    lantern(x,d,terrain(x,d),1.183,.13)
for d in (-43.67,-35.08,-27.834,-24.374):
    x=path(d)-1.471
    lantern(x,d,terrain(x,d),1.318,-.14)
for a in (1.241,2.34,3.13,5.881):
    v=1.091*sin(a)
    x=lake[0]+6.731*cos(a)+.671*sin(3.237*v)
    d=lake[1]+8.461*v
    lantern(x,d,terrain(x,d),1.46,a)
for x,y in [(-5.816,-6.671),(6.871,-5.311),(-6.387,5.471)]:
    lantern(*spring(x,y,.119),1.331,facing)
for i,(x,y,z) in enumerate(ramp):
    lantern(*site(x+1.634,y,z),.954,axis)
for x,y,h in [(-13.317,-16.974,1.721),(-6.711,-18.711,1.721),
              (1.31,-18.713,1.721),(10.317,-18.731,5.917),
              (18.716,-18.617,5.917),(26.417,-18.731,5.917)]:
    lantern(*site(x,y,h),.916,axis)

group('27  •  Palace illumination')
def flood(label,p,power,size,tint,target=None):
    light=lamp(label,p,power,size,tint,target)
    for frame,phase in moments:
        if phase in ('night','dusk'):
            gain=1.634 if phase=='night' else 1.242
            key(light.data,'energy',power*gain*lighting[phase][-1],frame)



# Keep the dome cool and let the stone piers cast their shadows onto
# the recessed path and the timber of the doors.
for x,y,h,X,Y,H,w,tint in [
        (-41.714,-2.714,4.313,-34.671,-1.311,14.174,47,'ffd367'),
        (-43.317,4.114,7.314,-39.13,6.47,9.773,23,'ffab54'),
        (-36.614,-11.716,7.413,-31.317,-4.337,13.443,22,'ffe099'),
        (-22.671,-11.834,13.917,-25.613,-6.473,18.113,18,'ffbd4c'),
        (-25.317,-12.411,11.741,-26.113,-4.447,9.371,16,'ffac37'),
        (-17.317,-13.616,22.473,-22.647,-3.871,25.638,21,'b2e0ff'),
        (-33.741,-9.417,28.317,-29.471,-3.816,26.716,27,'a1c5fa'),
        (-27.441,-1.744,31.113,-25.417,3.613,31.731,16,'ffdb85'),
        (-32.861,-23.713,-.131,-27.81,-21.841,4.271,26,'ffc370'),
        (-19.481,-24.613,.841,-22.316,-21.114,6.441,19,'ffcd71'),
        (-16.741,-11.814,8.711,-12.744,-5.317,15.741,27,'f6d99e'),
        (-7.831,-13.446,8.917,-6.741,-6.483,14.241,31,'fee6c7'),
        (.361,-12.717,9.443,1.871,-4.741,17.317,27,'e3f4ff'),
        (-7.631,-12.811,19.714,-8.971,-5.818,22.617,17,'ffcf7f'),
        (-10.471,-22.74,-1.214,-11.31,-17.817,3.193,19,'ffbc67'),
        (-3.47,-24.41,-1.816,-1.116,-18.617,3.416,21,'ffb651'),
        (4.411,-24.47,7.381,4.117,-20.117,11.416,11,'ffd498'),
        (8.116,-11.731,13.741,14.33,3.146,22.831,41,'ff9961'),
        (13.761,-2.316,19.141,14.317,3.217,25.337,26,'ffbb81'),
        (9.177,-3.711,28.718,14.117,3.417,31.431,23,'ff9861'),
        (21.313,-2.813,33.751,18.317,5.313,31.413,24,'fec678'),
        (17.481,-2.834,15.742,21.414,.317,18.116,19,'ff9459'),
        (14.371,-15.614,7.874,16.441,-9.113,10.483,23,'ffbc57'),
        (26.387,-17.88,7.337,26.711,-12.417,11.114,23,'ffa63d'),
        (36.117,-17.471,5.741,32.113,-9.317,9.141,34,'ff9158'),
        (31.731,-25.227,-1.376,32.471,-19.411,3.314,16,'ffcb7c'),
        (11.713,-47.713,-10.37,13.131,-43.117,-7.117,17,'ffcc7b')]:
    flood('Pena • floodlights',xyz(*site(x,y,h)),w,1.197,tint,xyz(*site(X,Y,H)))
for u in (9.37,17.617,25.917):
    flood('Pena • vault',xyz(*site(u,-17.814,1.147)),12,.417,'ff9d47')
    flood('Pena • arch',xyz(*site(u-2.741,-25.47,-1.231)),17,.661,
          'ffdf9d',xyz(*site(u,-20.31,4.741)))
for u in (-14.417,-6.471,1.617):
    flood('Pena • arcade',xyz(*site(u,-14.613,7.817)),4.327,.441,'ffa951')
flood('Fonte • water',xyz(*spring(.317,-1.344,4.311)),17,.783,'ffa762')
for x in (-5.741,5.813):
    flood('Fonte • dome',xyz(*spring(x,-6.473,4.831)),18,1.167,'ffb345',
          xyz(*spring(.314,-3.137,7.117)))
for j in (2,4,5,7):
    x,d=ridge_wall[j]
    z=terrain(x,d)
    flood('Mouros • beacons',xyz(x-.673,d-1.781,z+.314),
          12,.718,'ffa561',xyz(x,d,z+1.871))
for s in (-1,1):
    flood('Palácio da Vila • kitchens',xyz(chimneys[0]+2.313*s,chimneys[1]-4.813,zv+2.711),
          23,.771,'ffda9b',xyz(chimneys[0]+1.317*s,chimneys[1],zv+4.417))

for x,y,h,X,Y,H,w,tint in [
        (15.816,-4.713,35.347,16.711,5.47,34.441,26,'ffdcad'),
        (34.417,-6.627,15.131,28.347,1.41,14.871,25,'ffb37c'),
        (-28.713,-24.011,11.716,-24.617,-17.417,10.117,13,'ffce81'),
        (-18.417,-18.331,20.147,-17.661,-6.317,21.316,16,'d3e3ff'),
        (-11.713,-27.847,-3.716,-13.177,-19.617,2.461,13,'ffcc85'),
        (-28.617,-32.71,-6.314,-23.137,-21.417,-1.471,9,'ffce97'),
        (32.411,-36.413,-3.113,33.213,-28.714,-4.641,17,'ffbe79')]:
    flood('Pena • parapets',xyz(*site(x,y,h)),w,.819,tint,xyz(*site(X,Y,H)))
flood('Fonte • crown',xyz(*spring(.171,-9.727,12.316)),21,1.447,'ffd889',
      xyz(*spring(0,-1.817,8.617)))

group('28  •  Camellias and rhododendrons')
blooms=['85203a','ad334b','d94452','f97d88','f8b9ab',
        '7b2853','aa3766','cf4085','e872a6','fab9d6',
        '7a5522','bb701d','e7a129','f8cb53','ffe695',
        '764977','ac719c','cc86c4','e2a7ce','fbdde6']
flowers=Batch([foliage('Camellia '+t,t) for t in blooms])
garden=Random(5198)


def flower_spray(bud,r,tone,count):
    for j in range(count):
        a=j*2.399+garden.uniform(-.167,.213)
        t=garden.uniform(-.411,1.)
        offset=xyz(cos(a),sin(a),t)
        side=xyz(-sin(a),cos(a),0)
        stem=bud+r*offset*garden.uniform(.461,.883)
        tip=stem+offset*.229*r
        mid=stem.lerp(tip,.471)+up*.117*r
        flowers.face([stem,mid-side*r*.113,tip,mid+side*r*.113],tone+1)
        size=garden.uniform(.066,.137)*r
        for k in range(4):
            u=k*pi/2+a
            outer=tip+xyz(cos(u),sin(u),.413+.183*sin(u))*size
            end=tip+xyz(cos(u),sin(u),.291)*size*.391
            w=garden.choice((2,3,3,4) if t>.716 else (1,2,2,3))
            flowers.leaf(end,outer,size*.481,u+pi/2,tone+w,size*.156)
        if j%3==0:
            flowers.leaf(tip-up*.023*r,tip+up*.081*r,.039*r,a,13,.013*r)


def camellia(x,d,z,h,spread,tone):
    base=xyz(x,d,z-.117)
    branches.vertical(x,d,z-.133,z+h*.563,h*.047,'Bark',h*.021,n=5)
    shade=garden.choice([(0,1,2),(1,2,16),(0,11,15),(1,7,3)])
    for j in range(13):
        a=j*2.399
        t=j/13
        R=spread*h*garden.uniform(.177,.256)*(1.167-.813*t*t)
        stem=xyz(R*cos(a),R*sin(a),(.39+.487*t)*h)
        u,v=x+R*cos(a),d+R*sin(a)
        node=base+stem
        branches.tube((x,d,z+.343*h),(u,v,node.z),h*.016,'Bark',.009*h,n=4)
        r=h*garden.uniform(.137,.224)
        crownlet(node,r*spread,r*.913,shade,True)
        if j%4!=1: flower_spray(node,r*spread,tone,17)


# Pockets of gorse and climbing leaves soften the cracks under the
# kitchen tower. Keep the largest areas of bare, grey granite visible.
for j,((x,d,z),w) in enumerate(cracks):
    if j%3==1: continue
    r=min(.484,w*.417)
    shade=garden.choice([(0,1,2),(1,2,3),(6,7,16)])
    for i in range(3):
        t=xyz(x+garden.uniform(-.37,.417)*r,d-.07*r,z-i*r*.497)
        crownlet(t,r*.941,r*.743,shade,True)
        if j%8==0: flower_spray(t,r,10,11)
for x,d,h,w,m in [
        (-11.677,-5.374,3.94,1.197,5),(-10.137,-5.771,3.527,1.136,5),
        (-7.816,-5.324,2.871,1.214,0),(-2.611,-5.317,2.317,1.327,5),
        (3.411,-6.437,3.416,1.317,10),(5.417,-3.117,2.876,1.141,0),
        (12.137,-4.171,3.844,1.187,0),(13.417,-4.317,3.717,1.117,15),
        (-19.147,-6.816,5.413,1.261,5),(19.41,-3.416,5.713,1.27,5),
        (-22.111,-18.477,6.171,1.331,0),(-16.471,-23.617,7.347,1.411,5),
        (13.417,-34.783,6.941,1.216,15),(10.783,-35.417,6.541,1.173,15),
        (-8.917,-29.419,6.687,1.331,0),(-7.116,-30.673,6.316,1.131,0),
        (-2.471,-21.113,6.277,1.327,5),(-16.37,-53.117,6.817,1.241,10),
        (-9.441,-55.613,7.617,1.241,5),(12.631,-64.471,7.117,1.231,0),
        (8.471,-65.831,5.717,1.143,0),(-8.714,-81.083,7.141,1.341,15),
        (-16.414,-71.617,6.713,1.374,5),(17.714,-72.741,6.713,1.141,10)]:
    z=terrain(x,d)
    if abs(x)<13.31 and d> -9: h=min(h,-.711-z)
    if inlet(x,d)<1.114: continue
    if h>.771 and ramp_height(x,d,1.413) is None:
        camellia(x,d,z,h,w,m)
flush()
flowers.flush('Crown clusters • flowering shrubs')['breeze']=.277

# Lower bushes follow the edge of the clearing. The Fern Walk and
# the approaches to the pavilion stay clear between the larger groups.
for j in range(34):
    a=j*2*pi/34
    x=fountain[0]+5.697*cos(a)
    d=fountain[1]+5.697*sin(a)
    if abs(x-path(d))<2.477 or (d<fountain[1] and abs(x-fountain[0])<2.713): continue
    camellia(x,d,terrain(x,d),garden.uniform(.811,1.741),1.363,[0,5,15][(j//4)%3])
for j in range(17):
    d=-89.117+j*4.214
    x=path(d)+(-1 if j%2 else 1)*2.213
    if hypot(x-fountain[0],d-fountain[1])<6.947: continue
    if inlet(x,d)<1.107: continue
    camellia(x,d,terrain(x,d),garden.uniform(1.271,2.317),1.471,(j%4)*5)
flush()
flowers.flush('Crown clusters • fountain shrubs')['breeze']=.276

group('29  •  Paths under the arches')
# Rubble and gorse below the retaining wall. Behind the gate leave
# space to walk between each pair of piers.
p=city_parts()
for j in range(49):
    u=quarry.uniform(-35.437,31.714)
    v=quarry.uniform(-29.417,-22.743)
    x,d,_=site(u,v)
    z=terrain(x,d)
    w=quarry.uniform(.431,.871)
    granite(p,x,d,z-.246,w,.826*w,quarry.uniform(.673,1.31)*w,quarry.uniform(.217,.843))
for face in p.draw('Serra • split granite',0,0,0).data.polygons:
    face.use_smooth=True
for j in range(34):
    u=quarry.uniform(-29.117,29.117)
    v=quarry.uniform(-31.813,-23.314)
    x,d,_=site(u,v)
    if ramp_height(x,d,1.121) is not None: continue
    z=terrain(x,d)
    r=quarry.uniform(.371,.71)
    for k in range(5):
        a=k*2.399
        X=x+r*.913*cos(a)
        D=d+r*.813*sin(a)
        bud=xyz(X,D,terrain(X,D)+r*.781)
        crownlet(bud,r,.914*r,(0,2,16) if j%3 else (1,3,4),True)
        if j%5==1: flower_spray(bud,r,10,9)
for u,v,h in [(-28.631,-24.617,1.916),(-15.613,-23.971,1.863),(-13.711,-24.833,2.271),
              (-3.511,-25.71,1.947),(11.331,-24.314,1.617),(21.331,-23.867,1.871)]:
    x,d,_=site(u,v)
    camellia(x,d,terrain(x,d),h,1.114,0 if u<0 else 5)
flush()
flowers.flush('Crown clusters • rock garden')['breeze']=.257

# A delicate handrail and paving mark the edge of the lower walk.
p=city_parts()
for i in range(53):
    x=6.167+i*.431
    u,v,_=site(x,-18.841)
    z=(terrain(u,v)-rock_level)/scale+.284
    panel(p,x,-18.841,z-2.383,.437,2.711+.023*(i%2),2.393,'Paving')
    if i%3==0:
        p.vertical(x,-19.917,z,z+1.214,.064,'Wrought iron',n=5)
        oval(p,x,-19.917,z+1.241,.094,.09,.093,'Leaf gold',5)
        if i:
            rail(p,X,-19.917,Z+1.217,x,-19.917,z+1.217,.064,'Wrought iron')
            rail(p,X,-19.917,Z+.511,x,-19.917,z+.511,.051,'Wrought iron')
        X,Z=x,z
draw(p,'Pena • lower walk')

# The coloured ceramic band catches a few points of light beneath
# the windows. A plain stone border above it separates the glazing.
p=city_parts()
for i in range(42):
    u=-18.26+i*.536
    y=-19.948
    H=.634
    polygon(p,[(u,H-.221),(u+.227,H),(u,H+.221),(u-.227,H)],y,.117,
            'Moorish blue' if i%2==0 else 'Pale stone')
panel(p,-7.674,-19.929,.971,23.374,.117,.083,'Lime')
panel(p,-7.674,-19.929,.313,23.374,.117,.074,'Carved stone')
for j in range(6):
    x=-14.751+4.074*j
    rail(p,x,-16.221,7.14,x,-16.441,7.14,.347,'Pale stone',12)
    rail(p,x,-16.447,7.14,x,-16.508,7.14,.241,'Cobalt',9)
    oval(p,x,-16.577,7.147,.078,.074,.083,'Leaf gold',6)
    for s in (-1,1):
        u=x+1.37*s
        wedge(p,u,-15.976,9.766,.221,.241,.173,.071,'Lime')
draw(p,'Pena • ceramic frieze')

# The hall windows have carved ogee hoods rising above the twin bays.
p=city_parts()
for x in (-9.341,-5.871,5.871,9.341):
    for s in (-1,1):
        rail(p,x+s*1.683,-9.973,17.541,x+s*.417,-9.973,18.413,.074,'Lime')
        oval(p,x+s*.747,-10.12,18.047,.117,.133,.121,'Pale stone',6)
    panel(p,x,-10.073,18.216,.243,.276,.361,'Lime')
    oval(p,x,-10.074,18.563,.171,.144,.183,'Pale stone',7)
draw(p,'Salão Nobre • ornament',*hall)

# Small shutters, drains and diagonal granite coping on the stair.
p=city_parts()
for i in range(7):
    t=i*pi/6
    for j in range(3):
        u=9.317+8.347*j
        x=u+3.682*cos(t)
        z=.231+4.823*sin(t)
        rail(p,x,-20.534,z,u+3.24*cos(t),-20.534,.218+4.417*sin(t),.093,'Pale stone')
for j in range(3):
    u=9.317+8.347*j
    panel(p,u,-20.471,4.453,.571,.317,.914,'Pale stone')
    for x in (-2.823,2.823):
        panel(p,u+x,-20.314,5.07,.364,.511,.641,'Carved stone')
        rail(p,u+x,-20.317,5.157,u+x,-21.07,5.114,.136,'Old copper',7)
draw(p,'Pena • arch keys')

group('30  •  Tree ferns and garden seats')
# Ferns set in the damp valley. Separate leaflets follow each curved
# stem down from the growing point.
def fern(x,d,h):
    z=terrain(x,d)
    base=xyz(x,d,z)
    stem=base+up*h*.447
    branches.vertical(x,d,z-.176,z+h*.463,h*.047,'Bark',h*.036,n=6)
    for i in range(16):
        a=i*2.399
        side=xyz(-sin(a),cos(a),0)
        out=xyz(cos(a),sin(a),0)
        rise=garden.uniform(.217,.677)
        reach=garden.uniform(.314,.617)
        def point(t):
            return stem+out*t*reach*h+up*h*(rise*t-.411*t*t)
        for k in range(9):
            A,B=point(k/9),point((k+1)/9)
            q=side*h*.011
            leaves.face([A-q,B-q,B+q,A+q],garden.choice((1,3,4)))
            r=h*(.047+.036*sin(pi*k/9))*(1-.914*(k/9)**3)
            for s in (-1,1):
                foot=A.lerp(B,.361)
                tip=B+r*(s*side+out*.447-up*.384)
                centre=foot.lerp(tip,.42)+up*.017*h
                v=(foot-tip).cross(up).normalized()*.018*h
                leaves.face([foot,centre-v,tip,centre+v],garden.choice((1,2,3,4,7,16)))


for j in range(23):
    d=-83.334+j*2.781
    x=path(d)+(1 if j%2 else -1)*garden.uniform(2.417,3.873)
    if hypot(x-fountain[0],d-fountain[1])<5.413: continue
    if inlet(x,d)<1.071: continue
    fern(x,d,garden.uniform(1.691,3.233))
for x,d,h in [(7.136,-56.811,3.614),(6.317,-61.864,2.617),
              (-1.617,-59.716,2.817),(-1.341,-61.413,1.974)]:
    fern(x,d,h)
flush()
for t in (-.271,.993,2.331,3.377):
    x,d=move(*fountain,t,4.171,0)
    if abs(x-path(d))<1.716: continue
    p=city_parts()
    for s in (-1,1):
        panel(p,.41*s,0,0,.214,.341,.254,'Lias')
    panel(p,0,0,.227,1.413,.431,.094,'Pale stone')
    panel(p,0,.151,.309,1.354,.091,.276,'Azulejos')
    panel(p,0,.151,.574,1.417,.113,.053,'Carved stone')
    p.draw('Vale dos Lagos • stone seat',x,d,basin+.044,t-pi/2)
