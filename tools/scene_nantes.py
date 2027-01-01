"""Nantes • the drawbridges and the western towers of the Château des ducs.

u follows the rampart towards the Jacobins and v goes in across the moat.
The waterline is the common height datum for the entrance and both banks.
"""
from math import radians
from random import Random
from city_districts import District
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from hillside import TreeSpan, aim_camera, color, foliage, key, lighting, moments

incline=13.8
distance=235.517
eye=xyz(0,-distance*cos(radians(incline)),4.85+distance*sin(radians(incline)))
aim_camera(eye,incline,sky_distance=480)
import backdrop as bd  # reads the camera
castle=(-1.367,1.643)
axis=radians(27.1)
deck=1.741


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def site(u,v,z=0):
    return *move(*castle,axis,u,v),z


def street(x,d):
    return move(0,0,-axis,x-castle[0],d-castle[1])


def draw(p,name,u=0,v=0,z=0,a=0):
    return p.draw(name,*site(u,v,z),axis+a)


def panel(p,x,y,z,w,L,h,m):
    p.block(x,y,z+h*.5,w,L,h,m)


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


def bond(name,light,dark,w,h):
    m=city_bond(surface(name,light,.733,texture=(dark,(1.713,2.367,2.193),.022)),True)
    brick=next(n for n in m.node_tree.nodes if n.type=='TEX_BRICK')
    brick.inputs['Brick Width'].default_value=w
    brick.inputs['Row Height'].default_value=h
    brick.inputs['Mortar Size'].default_value=h*.045
    if 'granite' in name:
        brick.inputs['Color2'].default_value=color('b69f90')
        brick.inputs['Mortar'].default_value=color('928479')
    return m


def patch(p,x,y,z,w,L,m):
    p.add([(x+s*.5*w,y+t*.5*L,z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],m)


surface('Pale stone','f4e9d0',.718,texture=('c0b09e',(.773,1.812,.723),.017))
surface('Lime','fff8df',.691,texture=('dfd3bb',(.831,.922,1.761),.019))
surface('Carved stone','e1d1b2',.671,texture=('a68f74',(1.313,.917,1.273),.026))
surface('Paving','cebdb0',.731,texture=('aa8762',(2.821,2.514,1.612),.017))
surface('Lead','426477',.521,.573,('233340',(.589,.911,.673),.013))
surface('Seams','7996a4',.411,.463,('476574',(.571,.723,.614),.014))
surface('Leaf gold','fada78',.342,.573,('bf7715',(.843,.758,1.172),.009),glow=.137)
surface('Old copper','62847d',.418,.371,('304d4e',(.783,.724,1.417),.016))
surface('Dark bronze','584840',.433,.51,('302323',(.819,1.316,.934),.013))
surface('Wrought iron','46474d',.417,.677,('171b23',(.873,.661,1.337),.011))
surface('Teak','8f5034',.716,texture=('592d21',(2.616,4.619,.373),.016))
surface('Oak','533427',.731,texture=('2a2024',(2.177,3.768,.476),.017))
surface('Lantern','ffe291',.337,glow=3.418)
surface('Warm glass','ffb444',.34,.194,('a55524',(.782,1.743,.415),.012),glow=1.217)
surface('Gallery glass','35465a',.461,.193,('1e2232',(.423,.673,1.171),.008))
surface('Slate','545f78',.568,.124,('232b40',(2.414,2.761,6.433),.017))
surface('Purple slate','625c6d',.653,.151,('2b2d47',(2.331,2.716,6.341),.016))
surface('Grey slate','73798c',.561,.114,('3b445b',(2.115,2.773,6.417),.013))
surface('Gilt','ffd565',.437,.56,('ca7f18',(.713,.783,.607),.012),glow=.183)
surface('Café crème','ffdea4',.743,texture=('ce9d6d',(.897,1.33,1.668),.021))
surface('Weathered','c2ab83',.779,texture=('80675c',(1.893,1.373,2.116),.021))
surface('Embrasure','352833',.864,texture=('161522',(.621,.881,.417),.009))
surface('Damp stone','807862',.771,texture=('463f37',(1.741,1.742,.736),.027))
surface('Render','fffbef',.721,texture=('dbceac',(.738,.714,1.251),.016))
surface('Freestone','e1d5b7',.743,texture=('9d8d73',(1.269,1.371,2.112),.027))
surface('Tuffeau','fff2d2',.697,texture=('b6a58f',(.863,.911,1.714),.027))
surface('Lawn','94ab5a',.837,texture=('57803c',(1.811,3.893,2.114),.026))
bond('Golden granite','d8c4a4','907765',.579,.276)
bond('Coursed granite','c5b49f','7e7165',.517,.241)
bond('Plinth','a69e84','615343',.611,.263)
bond('White ashlar','fff4d8','c3ad92',.497,.221)
bond('Arch stone','e9d4b6','a69279',.521,.284)


glass=['Gallery glass','smoke','cool','curtain','Warm glass','honey','amber']
panes=Random(1499)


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


def wedge(p,x,y,z,w,L,h,a,m,cap=1):
    # A radial stone, narrowed at the crown if used as a merlon.
    rings(p,[[(*move(x,y,a,s*w*.5*k,t*L*.5*k),H)
              for s,t in [(-1,-1),(1,-1),(1,1),(-1,1)]]
             for H,k in [(z,1),(z+h,cap)]],m)


def casement(p,x,y,z,w,h,lit=False,full=True,m='Tuffeau'):
    panel(p,x,y-.021,z-.057,w+.156,.097,h+.107,'Freestone')
    tint=panes.choice(glass[4:] if lit else glass[:4])
    pane(p,x,y-.074,z,w,h,tint)
    if lit:
        for s in (-1,1):
            pane(p,x+s*.393*w,y-.078,z,.171*w,h,'curtain')
    if full:
        for t in (-1,1):
            panel(p,x+t*(w*.5+.021),y-.069,z-.033,.061,.127,h+.084,m)
        panel(p,x,y-.094,z-.054,w+.207,.167,.061,m)
        panel(p,x,y-.071,z+h,w+.154,.141,.081,m)
    if w>.394:
        panel(p,x,y-.081,z,.041,.037,h,m)
    panel(p,x,y-.081,z+h*.627,w,.044,.042,m)


def spigot(p,x,y,z,h,m='Dark bronze'):
    p.vertical(x,y,z,z+h,.051*h,m,.021*h,n=7)
    for t in (.137,.684):
        oval(p,x,y,z+h*t,h*.124,h*.124,h*.112,'Gilt',7)


def chimney(p,x,y,z,h,w=.477):
    panel(p,x,y,z,w,w*.743,h,'White ashlar')
    for t in (.831,.954):
        panel(p,x,y,z+t*h,w+.111,w*.743+.117,.089,'Pale stone')
    for s in (-1,1):
        p.vertical(x+.233*s*w,y,z+h-.094,z+h+.173,w*.179,'redbrick',n=7)


group('09  •  Douves')
nt=material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value=.019
water_shader=nt.nodes['Principled BSDF']
water_shader.inputs['Roughness'].default_value=.118
ramp=water_shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color=color('1e4340')
ramp.elements[1].color=color('59857c')


def water(i,j):
    x=(i-113)*.257
    y=j*.254-27.781
    phase=.777*sin(.643*x+.431*y)+.564*cos(.637*x-1.732*y)
    h=.009*cos(.439*x+2.843*y+phase)+.007*sin(1.447*x-3.74*y+1.144*phase)
    h+=.004*sin(4.237*x+5.134*y+.673*sin(1.134*x))+.002*sin(8.746*y-2.733*x)
    return xyz(*site(x,y,h))


def height(u,v):
    # The lawns run down towards the water in a broad arc. The drawbridge
    # has a square landing cut through them on the edge of place Marc Elder.
    a=max(0,abs(u-.337)-15.47)
    b=max(0,v-9.11,-v-12.414-3.173*ease(-u/6))
    t=sqrt(a*a+b*b)
    return -.641+(deck+.641)*ease((t-7.427)/4.017)


def lawn(i,j):
    x=(i-107)*.491
    d=-116.312+j*.517
    # It dips under the streets of the city, which start at 26 m.
    return xyz(x,d,height(*street(x,d))-.137*max(0,d-26.1)**1.471)


grid_mesh('Bank',214,286,lawn,'Lawn')
grid_mesh('Douves • remous',226,193,water,'Fjord')

group('10  •  Les tours du châtelet')
def heraldry(p,x,y,z):
    # The sculpted arms of Brittany are set into both gate towers.
    panel(p,x,y,z-.511,.911,.103,1.103,'Weathered')
    panel(p,x,y-.037,z-.44,.764,.097,.944,'Freestone')
    for s in (-1,1):
        rail(p,x+s*.487,y-.079,z-.534,x+s*.487,y-.079,z+.553,.057,'Pale stone')
    panel(p,x,y-.071,z+.457,1.128,.214,.141,'Pale stone')
    panel(p,x,y-.069,z-.517,1.013,.171,.093,'Tuffeau')
    outline=[(0,-.327),(.146,-.244),(.251,-.093),(.251,.224),
             (-.251,.224),(-.251,-.093),(-.146,-.244)]
    polygon(p,[(x+u,z+v) for u,v in outline],y-.153,.113,'Tuffeau')
    polygon(p,[(x+u*.857,z+v*.857) for u,v in outline],y-.171,.067,'Pale stone')
    for U,V in [(-.116,.092),(.109,.092),(0,-.087)]:
        polygon(p,[(x+U+u,z+V+v) for u,v in [(-.063,-.054),(.063,-.054),(0,.063)]],
                y-.196,.054,'Weathered')
    for t in (-1,0,1):
        p.vertical(x+t*.147,y-.133,z+.241,z+.356,.047,'Pale stone',.091,n=5)


def corbel(p,x,y,z,a):
    rings(p,[[(*move(x,y,a,u*w,-d),z+h)
              for u,d in [(-.5,L),(.5,L),(.5,-.139),(-.5,-.139)]]
             for h,L,w in ((0,.043,.173),(.148,.109,.181),(.213,.109,.174),
                           (.253,.194,.207),(.379,.218,.225),(.441,.314,.231),
                           (.571,.337,.251))],'Arch stone')


def drum(p,x,y,r,z,n,covered):
    lathe(p,x,y,[(-.517,r+.261),(.236,r+.267),(.417,r+.236)],'Damp stone',n)
    lathe(p,x,y,[(.271,r+.239),(1.611,r+.021),(1.748,r)],'Plinth',n)
    p.vertical(x,y,1.601,z+.571,r,'Golden granite',n=n)
    p.vertical(x,y,1.536,1.671,r+.083,'Arch stone',n=n)
    p.vertical(x,y,z-.111,z+.039,r+.047,'Freestone',n=n)
    lathe(p,x,y,[(z+.487,r+.234),(z+.561,r+.331),(z+.729,r+.339)],
          'White ashlar',n)
    p.vertical(x,y,z+.711,z+.974,r+.311,'Arch stone',n=n)
    p.vertical(x,y,z+.918,z+1.002,r+.341,'Pale stone',n=n)
    for i in range(n):
        a=i*2*pi/n
        if cos(a)<-.371:
            continue
        corbel(p,*move(x,y,a,0,-r+.037),z,a)
        if i%2==1:
            w=5.451*(r+.197)/n
            X,Y=move(x,y,a,0,-r-.177)
            wedge(p,X,Y,z+.978,w,.261,.431,a,'White ashlar')
            if covered:
                wedge(p,X,Y,z+1.374,w+.076,.341,.121,a,'Freestone')
            else:
                wedge(p,X,Y,z+1.381,w+.056,.311,.073,a,'Tuffeau')


def gate_tower(side):
    x=3.574*side
    y=-.614
    p=city_parts()
    r=2.136
    drum(p,x,y,r,4.303,36,True)
    # A square, white pavilion appears above the covered wall walk.
    lathe(p,x,y,[(5.751,2.617),(5.834,2.617),(6.677,1.173)],'Slate',32)
    p.vertical(x,y,5.727,5.791,2.647,'Seams',n=32)
    for j in range(-6,7):
        t=j*pi/8
        rail(p,x+2.62*sin(t),y-2.62*cos(t),5.829,
             x+1.174*sin(t),y-1.174*cos(t),6.677,.023,'Lead',4)
    panel(p,x,y,5.616,2.526,2.526,2.279,'Render')
    frieze(p,x,y,[(7.711,2.574,2.574),(7.83,2.734,2.734),
                  (7.921,2.764,2.764)],'Lime')
    frieze(p,x,y,[(7.857,2.933,2.933),(8.057,2.617,2.617),
                  (9.662,.538,.357)],'Slate')
    panel(p,x,y,9.634,.621,.381,.074,'Lead')
    spigot(p,x,y,9.639,.649)
    oval(p,x,y,10.217,.113,.113,.157,'Leaf gold',8)
    for s in (-1,1):
        for t in (-1,1):
            rail(p,x+s*1.342,y+t*1.316,8.011,x+s*.258,y+t*.174,9.677,.03,'Seams',5)
    chimney(p,x+.933*side,y+.861,7.736,1.437,.547)
    draw(p,'Tour du Pied de Biche' if side<0 else 'Tour de la Boulangerie')
    for j in (-1,0,1):
        p=city_parts()
        casement(p,0,0,6.719,.546,.712,j==0)
        draw(p,'Châtelet • fenêtre',*move(x,y,j*pi/2,0,-1.264),0,j*pi/2)
    for j in range(-4,5):
        a=j*pi/8
        p=city_parts()
        if j==0:
            heraldry(p,0,0,3.331)
        elif abs(j)==2:
            casement(p,0,0,2.931,.391,.829,j<0)
        elif abs(j)==4:
            casement(p,0,0,2.374,.334,.637)
        else:
            pane(p,0,-.013,1.961,.077,.534,'Embrasure')
            arch(p,0,-.014,2.411,.217,.194,.103,'Embrasure',5)
            panel(p,0,-.012,1.89,.271,.101,.062,'Freestone')
        draw(p,'Châtelet • armoiries et archères',*move(x,y,a,0,-r),0,a)


for side in (-1,1):
    gate_tower(side)

group('11  •  La Charretière et la Piétaille')
p=city_parts()
front=-1.273
panel(p,0,2.384,-.517,4.473,7.427,deck+.516,'Plinth')
panel(p,0,2.384,deck-.114,4.477,7.434,.109,'Paving')
for x,w,h,r in [(-.382,1.294,1.017,.539),(.846,.519,.749,.223)]:
    # The two faces and the piers between them each keep a plane of their own.
    vault(p,x,front-.013+.011*w,deck+h,w/2,r,w+.363,deck+1.821,7.416,'Coursed granite')
    for s in (-1,1):
        panel(p,x+s*(w/2+.053),front-.033,deck,.126,.267,h,'Arch stone')
    archivolt(p,x,front-.131,deck+h,w/2,r,.144,.291,'White ashlar')
    panel(p,x,front-.123,deck+h+r-.017,.141,.219,.219,'Pale stone')
    for u in (x-w/2,x+w/2):
        pane(p,u,front-.041,deck+h+r+.246,.15,1.037,'Embrasure')
        panel(p,u,front-.136,deck+h+r+.284,.091,.17,1.031,'Oak')
for x,w in [(-1.557,1.06),(.425,.358),(1.604,1.051)]:
    panel(p,x,front+3.717,deck,w,7.434,1.827,'Golden granite')
panel(p,0,front+1.168,deck+1.802,4.154,2.337,2.009,'Golden granite')
panel(p,0,front-.029,5.453,4.121,.194,.141,'Arch stone')
panel(p,0,front+1.378,5.573,3.137,2.773,1.997,'White ashlar')
casement(p,0,front,4.348,.593,.927,True)
casement(p,0,front,5.886,.497,.733,True)
for z in (5.714,7.153):
    panel(p,0,front-.037,z,3.271,.226,.127,'Pale stone')
for s in (-1,1):
    panel(p,s*1.162,front-.081,5.531,.313,.246,1.787,'Tuffeau')
    panel(p,s*1.163,front-.12,6.944,.436,.339,.193,'Pale stone')
# Restored semicircular pediment and the round opening below the bell.
arch(p,0,front-.069,7.173,2.633,1.117,1.038,'Pale stone',16)
archivolt(p,0,front-.171,7.241,1.287,1.049,.157,1.914,'Lime',16)
for y,r,m in ((-.04,.381,'Carved stone'),(-.117,.276,'Embrasure')):
    rail(p,0,front+y-.022,7.699,0,front+y-.102,7.699,r,m,20)
panel(p,0,front-.214,7.437,.034,.029,.543,'Dark bronze')
panel(p,0,front-.216,7.688,.472,.029,.034,'Dark bronze')
g=.119
frieze(p,0,g,[(7.463,3.417,2.518),(7.713,3.173,2.311),
             (8.743,1.217,1.374)],'Slate')
frieze(p,0,g,[(8.671,1.284,1.391),(8.831,1.017,1.131)],'Lead')
for t in (-1,1):
    for s in (-1,1):
        panel(p,t*.404,g+s*.429,8.716,.143,.143,.943,'Tuffeau')
lathe(p,0,g,[(8.916,.297),(9.013,.223),(9.271,.158),(9.336,.121)],'Dark bronze',10)
p.vertical(0,g,8.881,9.599,.044,'Gilt',n=6)
panel(p,0,g,9.532,1.131,1.26,.134,'Lead')
lathe(p,0,g,[(9.618,.907),(9.773,.764),(9.963,.691),(10.226,.346),
      (10.347,.177),(10.556,.054)],'Slate',8,rot=pi/8)
p.vertical(0,g,10.257,11.309,.037,'Dark bronze',n=7)
oval(p,0,g,10.601,.157,.157,.167,'Gilt')
# Sun and fleur-de-lys weather vane.
polygon(p,[(.017,10.886),(.732,10.749),(.567,10.987),
          (.724,11.189),(.017,11.282)],g-.026,.057,'Gilt')
rail(p,-.497,g,11.01,.683,g,11.01,.033,'Dark bronze')
rail(p,-.297,g-.047,11.01,-.297,g+.047,11.01,.147,'Gilt',12)
for i in range(10):
    a=i*pi/5
    rail(p,-.297+.121*cos(a),g,11.01+.121*sin(a),
         -.297+.229*cos(a),g,11.01+.229*sin(a),.017,'Gilt',4)
draw(p,'Porte • soleil et campanile')

p=city_parts()
for x,w,h in [(-.382,1.464,1.893),(.846,.706,1.347)]:
    # Stay on the stone landing at either end. From a low camera the
    # threshold used to show the water between the last board and the arch.
    panel(p,x,-2.803,deck-.188,w-.081,3.156,.102,'Oak')
    for j in range(17):
        panel(p,x,-4.263+.181*j,deck-.107,w,.176,.101,'Teak' if j%4 else 'Oak')
    for side in (-1,1):
        u=x+side*(w*.5-.037)
        panel(p,u,-2.81,deck-.239,.123,3.093,.159,'Oak')
        for j in range(5):
            p.vertical(u,-4.014+.639*j,deck-.147,deck+.349,.028,'Wrought iron',n=5)
        rail(p,u,-4.079,deck+.34,u,-1.364,deck+.34,.037,'Wrought iron')
        rail(p,u,-1.389,deck+1.374+h,u,-4.131,deck+.057,.032,'Wrought iron')
        for j in range(15):
            t=(j+.5)/15
            p.vertical(u,-1.389-2.742*t,deck+1.288+h-(1.317+h)*t,
                       deck+1.451+h-(1.317+h)*t,.047,'Dark bronze',n=5)
draw(p,'Porte • ponts-levis et chaînes')

group('12  •  Pont dormant')
p=city_parts()
# The masonry bridge crosses on four segmental arches. Its transverse
# axis becomes the depth axis here, opening the vaults towards the camera.
start=4.346
bay=4.367
span=4*bay
end=start+span
L=2.791
for j in range(4):
    x=start+bay*(j+.5)
    vault(p,x,-L/2,.317,1.767,.986,bay,deck-.177,L,'Golden granite',14)
    for s in (-1,1):
        v=s*L/2-.123
        archivolt(p,x,v,.317,1.764,.983,.196,.246,'Arch stone',12)
        for k in range(0,13,2):
            a=k*pi/12
            wedge(p,x+1.861*cos(a),v+.119,.228+1.088*sin(a),.139,.277,.187,0,'Freestone')
        panel(p,x,v+.073,1.263,.246,.314,.287,'Pale stone')
for i in range(5):
    x=start+bay*i
    panel(p,x,0,-.617,.879,L+.021,.941,'Coursed granite')
    for s in (-1,1):
        y=s*1.346
        p.vertical(x,y,-.431,.671,.434,'Plinth',n=10)
        p.vertical(x,y,.633,.812,.441,'Arch stone',n=10)
        p.vertical(x,y,.797,1.431,.407,'Golden granite',n=10)
    panel(p,x,0,1.391,.449,3.211,.387,'Arch stone')
    for s in (-1,1):
        y=s*1.411
        panel(p,x,y,deck-.114,.358,.394,.727,'Arch stone')
        panel(p,x,y,deck+.527,.433,.449,.144,'Pale stone')
panel(p,(start+end)*.5,0,deck-.214,span+.401,3.137,.214,'Paving')
panel(p,23.437,0,-.347,2.941,3.113,deck+.321,'Arch stone')
panel(p,22.094,0,-.347,.627,3.077,deck+.309,'Coursed granite')
# The landing lies above the promenade's paving. Ground cover on top of it would bake it black.
panel(p,23.417,0,deck-.196,3.113,3.127,.257,'Paving')
for side in (-1,1):
    y=1.411*side
    for j in range(4):
        x=start+bay*(j+.5)
        panel(p,x,y,deck-.133,bay,.177,.221,'Pale stone')
        for k in range(-7,8):
            u=x+k*.269
            p.vertical(u,y,deck+.054,deck+.537,.026,'Wrought iron',n=5)
        for h in (.154,.42,.535):
            panel(p,x,y,deck+h,bay-.291,.063,.039,'Wrought iron')
        # A stone fascia and a second, narrower drip course catch the low light.
        panel(p,x,y+.151*side,deck-.225,bay-.296,.142,.133,'Freestone')
        panel(p,x,y+.197*side,deck-.116,bay-.364,.138,.067,'Pale stone')
draw(p,'Pont dormant • voussoirs',a=-pi/2)

group('13  •  Le Grand Gouvernement et le Grand Logis')
def dormer(p,x,y,z,w=.671,fancy=True):
    panel(p,x,y+.611,z-.234,w+.259,1.341,1.096,'White ashlar')
    casement(p,x,y-.061,z,w,.727)
    polygon(p,[(x-w*.831,z+.826),(x+w*.831,z+.826),(x,z+1.431)],y-.124,1.279,'Tuffeau')
    if fancy:
        for s in (-1,1):
            rail(p,x+s*w*.871,y-.127,z+.807,x,y-.127,z+1.453,.062,'Lime')
            panel(p,x+s*w*.697,y-.046,z-.074,.089,.174,1.221,'Pale stone')
            spigot(p,x+s*w*.696,y-.046,z+1.126,.396,'Tuffeau')
        rail(p,x,y-.176,z+1.012,x,y-.091,z+1.012,.124,'Carved stone',9)
        spigot(p,x,y-.057,z+1.399,.357,'Lime')


def residence(x,y,a,L,H,n,ornate):
    p=city_parts()
    W=4.671
    if ornate:
        panel(p,0,W/2,deck-.117,L,W,H-deck+.117,'White ashlar')
    else:
        # Clear the passage all the way to the court.
        panel(p,0,W/2,deck+1.807,L,W,H-deck-1.807,'White ashlar')
        for s in (-1,1):
            width=L*.5+s*x-1.621
            panel(p,s*(1.621+width*.5)-x,W/2,deck-.117,width,W,2.013,'White ashlar')
    for z in (H-2.671,H-1.391,H-.117):
        panel(p,0,W/2,z,L+.136,W+.198,.116,'Lime')
    frieze(p,0,W/2,[(H-.02,L+.337,W+.314),(H+.221,L+.139,W),
                   (H+2.217,L-1.141,.153)],'Slate' if ornate else 'Purple slate')
    panel(p,0,W/2,H+2.184,L-1.017,.156,.107,'Lead')
    for j in range(n):
        u=(j-(n-1)*.5)*(L-.327)/n
        for k in (1,2):
            casement(p,u,0,H-k*1.295+.116,.559,.857,k==1 and j%2==1,ornate)
        if j%2==0:
            dormer(p,u,-.099,H+.034,.596,ornate)
        if j%3==1:
            chimney(p,u,W*.561,H+.619,2.141,.638)
    for s in (-1,1):
        chimney(p,s*(L*.5-.256),W*.474,H+.571,1.973,.578)
    draw(p,'Logis • lucarnes',x,y,0,a)
    for side in (-1,1):
        p=city_parts()
        for i in (-1,0,1):
            for k in (1,2):
                casement(p,i*1.214,0,H-k*1.295+.131,.517,.873,i==0,False)
        draw(p,'Logis • retour',*move(x,y,a,side*L*.5,W*.5),0,a+side*pi/2)


def rampart(x,y,X,Y,h,fortified):
    p=city_parts()
    L=sqrt((x-X)**2+(y-Y)**2)
    a=atan2(Y-y,X-x)
    panel(p,0,.577,-.613,L+.229,1.417,h+.623,'Coursed granite')
    panel(p,0,.474,-.417,L+.261,1.667,.773,'Damp stone')
    panel(p,0,.459,.317,L+.267,1.367,.973,'Plinth')
    panel(p,0,.466,1.234,L+.261,1.414,.167,'Arch stone')
    panel(p,0,.379,h-.061,L+.277,1.823,.176,'Tuffeau')
    if fortified:
        panel(p,0,-.247,h+.071,L+.131,.391,.346,'Arch stone')
        n=round(L/.733)
        for j in range(n):
            u=(j-(n-1)*.5)*L/n
            panel(p,u,-.254,h+.379,.459,.373,.476,'White ashlar')
            corbel(p,u,-.121,h-.587,0)
    else:
        panel(p,0,-.321,h+.051,L+.117,.149,.117,'Freestone')
    n=max(2,round(L/1.831))
    for j in range(n):
        u=(j-(n-1)*.5)*L/n
        pane(p,u,-.147,h-.947,.113,.411,'Embrasure')
        if j%2:
            pane(p,u,-.148,h-.739,.237,.071,'Embrasure')
    draw(p,'Rempart • talus et chemin de ronde',(x+X)/2,(y+Y)/2,0,a)


rampart(-13.617,.033,-3.791,.033,4.321,True)
rampart(-13.617,16.417,-13.617,.033,4.414,True)
rampart(3.437,.033,10.817,.033,4.101,False)
rampart(10.811,.033,20.617,3.081,4.101,False)
rampart(20.617,3.081,20.617,16.417,4.131,True)
rampart(20.617,16.417,-13.617,16.417,3.931,True)
def court(i,j):
    x=-13.13+i*.523
    y=.671+max(0,x-10.817)*.31
    return xyz(*site(x,y+(15.817-y)*j/32,deck-.039))


grid_mesh('Castle hill',64,32,court,'Paving')
p=city_parts()
panel(p,0,3.019,3.536,4.631,5.913,3.441,'White ashlar')
draw(p,'Château • cour intérieure')
residence(.576,.237,0,17.139,6.893,11,False)
residence(14.917,1.637,.301,10.771,6.433,7,True)

p=city_parts()
for x,y,r in [(10.427,-.157,2.057),(20.574,3.121,1.597)]:
    drum(p,x,y,r,4.151,28,False)
    p.vertical(x,y,5.089,5.171,r+.037,'Paving',n=24)
    for j in range(-3,4):
        a=j*pi/6
        X,Y=move(x,y,a,0,-r)
        wedge(p,X,Y,2.142,.137,.064,.441,a,'Embrasure')
        if j%2==1:
            wedge(p,X,Y,3.084,.214,.077,.473,a,'Gallery glass')
draw(p,'Tours des Jacobins et du Port')
# Taller staircase in the elbow of the two wings.
p=city_parts()
x,y=9.267,5.361
p.vertical(x,y,1.33,7.471,1.371,'White ashlar',n=8)
p.vertical(x,y,7.414,7.611,1.467,'Lime',n=8)
for j in range(8):
    a=(j+.5)*pi/4
    X,Y=move(x,y,a,0,-1.314)
    for z in (5.337,6.589):
        wedge(p,X,Y,z,.416,.137,.657,a,'Gallery glass')
lathe(p,x,y,[(7.581,1.537),(7.843,1.29),(9.496,.111)],'Slate',8)
spigot(p,x,y,9.443,.473)
draw(p,'Couronne d’Or • escalier')

group('14  •  Saint-Pierre-et-Saint-Paul')
# The west front has a single tall tracery window between the two
# flat-topped towers. The slate ridge rises almost as high as the towers.
see=(-12.1,22.1)
bearing=radians(38.619)
grand=1.3
p=city_parts()


def eglise(p,name,u=0,v=0,a=0):
    # Its towers stand 63 m tall, well above the castle.
    ob=p.draw('Cathédrale • '+name,*move(*see,bearing,grand*u,grand*v),1.474*(1-grand),bearing+a)
    ob.scale=(grand,)*3


def lancet(p,x,y,z,w,h,n=2,lit=False):
    polygon(p,[(x-w*.5,z),(x+w*.5,z),(x+w*.5,z+h-w*.657),
               (x+w*.281,z+h-w*.319),(x,z+h),(x-w*.281,z+h-w*.319),
               (x-w*.5,z+h-w*.657)],y-.069,.111,'Warm glass' if lit else 'Gallery glass')
    for i in range(1,n):
        panel(p,x+(i/n-.5)*w,y-.084,z,.039,.074,h-w*.369,'Lime')
    for s in (-1,1):
        rail(p,x+s*w*.531,y-.086,z+h-w*.673,x,y-.086,z+h+.071,.039,'Tuffeau')


def needle(p,x,y,z,h):
    p.vertical(x,y,z,z+h*.39,h*.121,'Lime',n=4)
    p.vertical(x,y,z+.321*h,z+h,.146*h,'Tuffeau',.014*h,n=4)


def tracery(p,x,y,z,r):
    # The central light is a pointed window. Keep the quatrefoil inside
    # the head, above the four smaller cusped arches.
    for i in range(16):
        a,b=i*pi/8,(i+1)*pi/8
        rail(p,x+r*cos(a),y,z+r*sin(a),x+r*cos(b),y,z+r*sin(b),.021,'Lime',5)
        r1,r2=r*(.52+.216*cos(4*a)),r*(.52+.216*cos(4*b))
        rail(p,x+r1*cos(a),y,z+r1*sin(a),x+r2*cos(b),y,z+r2*sin(b),.016,'Tuffeau',4)


panel(p,0,5.167,1.474,3.731,9.127,3.044,'White ashlar')
panel(p,0,5.311,3.661,1.827,9.561,2.993,'Render')
frieze(p,0,5.311,[(6.439,2.047,9.773),(7.344,.127,8.973)],'Grey slate')
panel(p,0,5.241,7.316,.137,9.193,.101,'Lead')
panel(p,0,.339,1.417,2.673,.842,5.521,'Render')
polygon(p,[(-1.316,6.914),(1.316,6.914),(0,7.963)],-.107,.811,'Tuffeau')
lancet(p,0,-.134,4.124,1.534,2.596,1)
for i in (-1,0,1):
    panel(p,i*.366,-.238,4.115,.047,.135,1.637,'Lime')
for i in (-2,-1,0,1):
    x=(i+.5)*.366
    for side in (-1,1):
        rail(p,x+.183*side,-.294,5.659,x,-.294,5.938,.023,'Lime')
tracery(p,0,-.307,6.111,.274)
lancet(p,0,-.134,1.653,1.141,2.184,2)
for h in (3.942,6.899):
    panel(p,0,-.134,h,2.543,.324,.087,'White ashlar')
for s in (-1,1):
    for j in range(3):
        rail(p,s*(.637+.097*j),-.314,2.941,0,-.314,3.861+j*.126,.053,'Lime')
    rail(p,1.336*s,-.168,6.954,0,-.168,8.028,.064,'Lime')
    for j in range(5):
        needle(p,s*(.234+.217*j),-.174,7.776-.173*j,.21)
    for j in range(6):
        panel(p,s*(.114+.196*j),-.278,3.986,.113,.076,.061,'Carved stone')
panel(p,0,-.111,6.797,2.181,.21,.097,'Pale stone')
p.vertical(0,0,7.711,8.257,.029,'Dark bronze',n=5)
rail(p,-.114,0,8.111,.114,0,8.111,.031,'Dark bronze')
for s in (-1,1):
    x=s*1.579
    panel(p,x,.497,1.231,1.281,1.407,6.751,'White ashlar')
    for h in (3.861,5.841,7.771):
        panel(p,x,.497,h,1.451,1.553,.131,'Lime')
    for i in range(-3,4):
        panel(p,x+i*.159,-.241,7.911,.099,.149,.177,'Lime')
        panel(p,x+s*.65,.497+i*.17,7.917,.127,.097,.193,'Lime')
    for t in (-1,1):
        lancet(p,x+t*.217,-.207,6.154,.326,1.337)
        for a in (-1,1):
            X=x+a*.539
            Y=.497+t*.681
            panel(p,X,Y,1.544,.237,.263,6.467,'Tuffeau')
            needle(p,X,Y,7.971,.657)
            for h in (3.649,5.612,7.516):
                panel(p,X,Y,h,.307,.325,.1,'Lime')
            if t<0:
                for h in (4.086,6.031):
                    panel(p,X,Y-.123,h,.116,.143,1.362,'Carved stone')
                    needle(p,X,Y-.151,h+1.364,.463)
    lancet(p,x,-.207,4.316,.573,1.379)
    lancet(p,x,-.209,1.674,.772,1.746)
    for a in (-1,1):
        rail(p,x+a*.473,-.323,2.738,x,-.323,3.572,.061,'Lime')
    for j in range(6):
        y=1.931+j*1.341
        panel(p,2.007*s,y,1.473,.346,.237,3.391,'White ashlar')
        panel(p,1.927*s,y,4.743,.401,.283,.174,'Lime')
        needle(p,s*2.033,y,4.854,.919)
        for h in (4.557,4.991):
            rail(p,s*2.033,y,h,s*.876,y,h+.986,.087,'Lime')
    frieze(p,s*1.341,5.197,[(4.197,1.331,9.011),(4.991,.099,8.977)],'Grey slate')
p.vertical(0,9.437,1.641,4.361,1.934,'White ashlar',n=12)
p.vertical(0,9.437,4.187,6.367,.979,'Render',n=12)
p.vertical(0,9.431,6.334,7.344,.991,'Grey slate',.071,n=12)
eglise(p,'massif occidental')
for s in (-1,1):
    p=city_parts()
    for a in (-1,1):
        lancet(p,.457*s+a*.231,0,6.149,.329,1.343)
    eglise(p,'baies',s*2.211,.03,s*pi/2)
    p=city_parts()
    for i in range(6):
        lancet(p,1.297+i*1.342,0,4.857,.733,1.286,3,i in (1,3))
    eglise(p,'claire-voie',s*.919,5.334-s*5.216,s*pi/2)
    for i in range(6):
        p=city_parts()
        lancet(p,0,0,2.023,.951,2.141,3,i==1 or i==4)
        panel(p,0,-.064,1.913,1.093,.161,.109,'Lime')
        eglise(p,'chapelles',s*1.871,2.592+i*1.341,s*pi/2)

group('15  •  Rue Prémion')
town=Random(1915)
town.getrandbits(120832)  # keeps the houses of the Bouffay as they were
corner=District('Rue Prémion',6143,.093)
plasters=['white','cream','rose','Café crème','White ashlar','Pale stone',
          'Tuffeau','stone','sandstone','Render','brick','cream','white']
tiles=['Slate','slate','Grey slate','Purple slate','Grey slate','Lead']


def avenue(city,x,X,d,s,h,z=deck-.223,a=0,local=False):
    while X-x>s*.437:
        w=min(X-x,s*town.uniform(.773,1.161))
        L=s*town.uniform(.637,.823)
        y=d+town.uniform(-.137,.146)
        H=h*town.uniform(.777,1.237)
        m=town.choice(plasters)
        roof=town.choice(tiles)
        angle=a+town.uniform(-.091,.074)
        if local:
            U,V=move(0,0,a,x+w*.5,y)
            u,v,_=site(U,V)
            angle+=axis-(pi if a>1 else 0)
        else:
            u,v=x+w*.5,y
        floors=max(2,round(H/(s*.247)))
        count=max(3,round(w/(s*.247)))
        style=town.choice(['hip','gable','gable'])
        if local and a==0 and abs(u)<19 and v>-93:
            city_house(u,v,z,w,L,H,m,style,angle,floors=floors,bays=count,
                       roof_mat=roof,roof_h=L*.317,dormers=2,detail=1,
                       trim_mat='Tuffeau',balconies=round(u)%3==0)
        else:
            city.house(u,v,z,w,L,H,floors,m,roof,angle,style=style,rise=L*.317,
                       bays=count,dormers=True,chimneys=1)
        x+=w+town.uniform(.03,.231)


# Streets along the outer lip of the moat.
avenue(corner,-21.731,15.113,33.343,4.577,4.077,a=pi/2,local=True)
avenue(corner,-14.716,17.811,32.316,4.657,4.061,a=-pi/2,local=True)
group('16  •  La ville jusqu’à la Loire')
# The entrance faces west-north-west, so the view runs south-east: the old town, the Loire,
# the island with the towers of Beaulieu, the tiled roofs of the south bank and the vineyards.
ville=bd.City('Nantes',1598,near=30.,far=108.,top=.3825,level=deck-.03,start=26.,turn=.34,
              cell=(10.,8.4),storey=.64,pitch=.45,haze=(.02,.33),paint=88.)
loire=[(64,41),(40,49),(20,54),(0,57.5),(-16,63),(-30,71.5),(-46,84),(-66,99),(-90,114)]
ville.river(loire,26.)


def rive(x,d):
    """Metres beyond the river, 0 on the water, negative on the side of the castle."""
    r,_,b=bd._apart(loire,x,d)
    return max(0,r-13)*(1 if d>b else -1)


ville.reserve(*move(*see,bearing,0,5.2*grand),5.7*grand,13.6*grand,bearing)
for x,d in [(21.74,27.67),(23.82,23.38)]:
    ville.reserve(x,d,5.1,4.7,axis-pi/2)
ville.avenue([(3.6,37),(6.4,44),(12,72),(15.5,88)],2.2)
ville.avenue([(18.5,34),(20.5,41),(26,68),(29,88)],2.)


def tabarly(l,h):
    # One steel pylon and two unequal fans of stays.
    b=city_parts()
    road,x=.2*h,-.18*l
    b.block(0,0,road,l,.62,.05*h,'e4e8e8')
    b.block(0,0,road+.035*h,l,.5,.02*h,'6b6a6c')
    b.vertical(x,0,0,h,.042*h,'eef1f0',.02*h,8)
    for k in range(1,11):
        for end in (-.5*l,.4*l):
            for y in (-.26,.26):
                b.tube((x,.1*y,h*(.4+.056*k)),(x+(end-x)*k/10,y,road),.0052*h,'f6f3ec',n=3)
    for t in (-.42,.3,.46):
        b.block(t*l,0,.5*road,.2,.5,road,'b8b2a8')
    for i in range(15):
        b.block((i/14-.5)*.97*l,-.32,road+.08*h,.04,.04,.04,bd._spark('ffc27a',7.))
    return b


def quai(d):
    return ville.base(d)-.45*ville.size(d)


def afloat(p,name,x,d,a,**look):
    # The water falls away with the distance, so long things are sheared along with it.
    p.vs=[(u,v,z+quai(d+sin(a)*u)-quai(d)) for u,v,z in p.vs]
    return bd.put(p,name,x,d,quai(d),a,haze=ville.air(d),sky=.1,**look)


# Keep the two fans of cables with the far shore instead of sampling
# dozens of subpixel steel strands separately against the sky.
afloat(tabarly(29.,5.4),'Pont Éric-Tabarly',-25.,67.5,1.,paint=True)
for kind,l,u,t,a in [('tug',2.1,.6,.4085,2.7),('sail',1.3,1.5,.4,.5),('sail',1.4,-2.6,.4035,2.5),
                     ('cruise',4.6,16.2,.4165,2.9),('tug',2.,-14.2,.399,2.6)]:
    afloat(bd.ship(l,kind,hull='2f4a66'),'Loire • bateaux',*ville.spot(u,t),a)
ville.put(bd.castle(3.4,8.2,style='palace',keep=False,towers=0,wall='Tuffeau',roof='Grey slate'),
          -27.9,31.4,.12,name='Musée d’Arts')
ville.put(bd.church(6.6,1,wall='Tuffeau',roof='Slate',cap='Pale stone',trim='Lime',pointed=True,clock=False),
          *ville.spot(-21.6,.4395),.55,name='Saint-Clément',flood=.25)
ville.put(bd.skyscraper(4.2,8.,2.3,style='ribbon',tone='e3ddd2',pitch=.36,storey=.42,podium=False,lit=.12),
          *ville.spot(18.8,.439),-.16,name='Hôtel-Dieu')
for u,t,h,w,l,a in [(-20.6,.4175,2.4,4.6,.9,.5),(-18.6,.4215,2.4,4.2,.9,.3)]:
    ville.put(bd.skyscraper(h,w,l,style='slab',pitch=.3,storey=.3),*ville.spot(u,t),a,name='Malakoff')
for u,t,h,w,l,a,look in [(2.4,.3912,3.7,1.4,1.2,.35,dict(style='slab',tone='efe7da')),
                         (3.8,.3902,3.2,1.2,1.3,.2,dict(style='ribbon',tone='cfd3d2')),
                         (5.5,.3908,2.9,1.5,1.1,.5,dict(style='fins',tone='e3d6c2')),
                         (-1.7,.3905,1.9,2.8,.9,.42,dict(style='slab',tone='e2dacb')),
                         (8.2,.391,1.9,2.6,.9,.25,dict(style='slab',tone='e9e2d5'))]:
    ville.put(bd.skyscraper(h,w,l,pitch=.27,storey=.27,podium=False,lit=.2,**look),*ville.spot(u,t),a,name='Beaulieu')


ville.put(bd.skyscraper(1.8,6.4,2.8,style='stone',tone='efe6d4',pitch=.45,storey=.45,podium=False),
          -10.4,39.6,.3,name='Lieu Unique')


def quartier(x,d):
    r,u=rive(x,d),x*ville.lens.scale(d)
    if r<=0:
        if -7.5<u<10.5:
            return 'field' if d>35 else None    # the roofs of the castle hide the rest
        if u<0:
            return 'old' if d<37 else 'field' if r>-15 else 'park'
        return 'quarter' if d<33 else 'park'
    return 'park' if r<5 and .2<u<1.6 else 'quarter'


murs=('f3ead8','ebdfc6','f6f1e6','dfd0b7','ead6ba','d2c8b9','e0b8a0')
for i in range(26):
    x=-6.5+i*.93
    ville.tree(x+.2*sin(9*i),44.-.23*x+.5*cos(7*i),.42+.13*sin(5*i))
ville.fill(quartier,walls=murs,roofs=('4b566d','5a6580','434c62','6b7086','55607a'),
           roof=('gable','hip','mansard'),old=('gable','hip','gable'),lit=.3,lamps=6,
           crops=('7d9a55','8aa35c','6f8f4e'),where=lambda x,d: d<88)
ville.stats()
flot=bd._open_sea(40.,400.,(.03,.9),.2,'1d5a86',1.1,ville.lens,0.)
for ob in bpy.data.objects:
    if '• river' in ob.name:
        ob.data.materials[0]=flot

sud=bd.City('Rezé',1604,near=86.,far=108.,top=.3825,level=ville.base(86.),turn=.5,shrink=.7,start=80.,cell=(5.2,4.4),
            storey=.33,pitch=.25,street=.36,haze=(.33,.42),paint=80.)
sud.base,sud.plots=lambda d: ville.base(d)-.03,ville.plots
for u,t,h in [(.9,.3855,2.7),(15.7,.3865,2.6),(-15.,.387,2.6),(6.9,.3845,2.2),(-3.1,.385,2.2)]:
    sud.put(bd.church(h,1,wall='Tuffeau',roof='a65f49',cap='Slate',head='needle'),*sud.spot(u,t),.6,haze=.2)
sud.fill(lambda x,d: 'quarter' if d<92 else 'villas',walls=murs,roofs=('a8674f','9a5a47','b5775a','6b7086'),
         floors=(2,2,3),leafy=1.4,lit=.3,lamps=0,where=lambda x,d: d>84 and rive(x,d)>=0)
vignes=bd.plain('Vignoble nantais',44,near=103.,far=152.,level=ville.base(103.),top=.3775,haze=(.36,.52),sky=.14,
                paint=90.,crops=('7c8f4d','8d9a55','6f8748','b3a665','94a35c'))
bd.hills('Coteaux de la Sèvre',[(-34,.3),(-24,.5),(-19,.34),(-14.5,.52),(-9,.3),(-4.6,.42),
                               (-1,.24),(3.4,.36),(7,.5),(11,.3),(16,.46),(21,.28),(34,.5)],
         d=158.,foot=.3782,haze=.4,detail=.7)
bd.hills('Bocage vendéen',[(-34,1.),(-25,.78),(-17,.94),(-10,.72),(-4,.86),
                          (1.4,.96),(6,.76),(12,.9),(18,.74),(24,.98),(34,.86)],
         d=186.,foot=.3782,haze=.6,detail=.5,seed=3)

group('17  •  Lieu Unique')
surface('Biscuit blue','619eac',.431,.314,('1b536b',(.979,1.614,.883),.012))
surface('Vermilion','d84632',.497,.219,('911521',(1.463,.747,.833),.011))
# The former Lefèvre-Utile factory on the far side of the old riverbed.
# Six windows, gilt ribs and a double lantern pick out the dome in wide.
lu=ville.spot(-4.4,.4355)
foot=ville.ground(*lu)-1.537*.9
p=city_parts()
p.vertical(0,0,1.537,4.983,1.213,'White ashlar',n=12)
for h,r,m in [(2.211,1.266,'Pale stone'),(4.711,1.376,'Lime'),
              (4.941,1.291,'Leaf gold'),(5.563,1.331,'Tuffeau'),
              (5.791,1.387,'Leaf gold')]:
    p.vertical(0,0,h,h+.131,r,m,n=24)
p.vertical(0,0,4.831,5.817,1.233,'Biscuit blue',n=24)
for j in range(12):
    a=j*pi/6
    X,Y=move(0,0,a,0,-1.185)
    wedge(p,X,Y,2.251,.149,.169,2.474,a,'Pale stone')
    wedge(p,X,Y,4.996,.444,.136,.564,a,'Vermilion')
    wedge(p,X,Y,5.084,.313,.184,.397,a,'Gilt')
profile=[(5.842,1.312),(6.271,1.253),(6.732,.991),(7.054,.521),(7.173,.338)]
lathe(p,0,0,profile,'Biscuit blue',24)
for j in range(6):
    a=j*pi/3
    for (h,r),(H,R) in zip(profile,profile[1:]):
        t=a+pi/6
        rail(p,r*sin(t),-r*cos(t),h,R*sin(t),-R*cos(t),H,.052,'Leaf gold')
    for k in (-1,1):
        a0=a+k*.228
        rail(p,1.317*sin(a0),-1.317*cos(a0),5.87,
             1.188*sin(a0),-1.188*cos(a0),6.613,.041,'Leaf gold')
    A,B=move(0,0,a,0,-1.121)
    C,D=move(0,0,a,0,-1.297)
    rail(p,A,B,6.177,C,D,6.177,.241,'Tuffeau',12)
    rail(p,C,D,6.177,1.031*C,1.031*D,6.177,.171,'Warm glass',12)
    oval(p,A,B,6.537,.124,.124,.156,'Gilt',7)
    for t in (-1,1):
        rail(p,A,B,6.541,*move(0,0,a,t*.427,-.931),6.771,.049,'Gilt')
for h,r,m in [(7.087,.474,'Leaf gold'),(7.171,.339,'Vermilion'),
              (7.327,.341,'Lantern'),(7.651,.396,'Gilt')]:
    p.vertical(0,0,h,h+(.339 if m=='Lantern' else .177),r,m,n=10)
for a in range(6):
    p.vertical(.324*sin(a*pi/3),-.324*cos(a*pi/3),7.267,7.777,.057,'Old copper',n=5)
p.vertical(0,0,7.793,8.039,.396,'Biscuit blue',.133,n=10)
p.vertical(0,0,8.023,8.247,.117,'Lantern',n=8)
spigot(p,0,0,8.231,.473)
p.draw('Tour LU • lanterne',*lu,foot,axis).scale=(.9,)*3
p=city_parts()
for i in (-1,0,1):
    arch(p,.447*i,0,2.737,.343,1.491-.163*abs(i),.159,'Gallery glass',6)
    archivolt(p,.447*i,-.048,4.069-.163*abs(i),.173,.159,.051,.094,'Tuffeau',6)
oval(p,0,-.141,4.337,.101,.131,.211,'Gilt',9)
for t in (-1,1):
    rail(p,0,-.108,4.317,t*.377,-.124,4.589,.064,'Leaf gold')
rail(p,.156,-.134,4.494,.584,-.163,4.567,.031,'Leaf gold',5)
p.draw('Tour LU • la Renommée',lu[0],lu[1]-1.122,foot,0).scale=(.9,)*3

group('18  •  Cours et place Marc-Elder')
surface('Pavement','e2d4bf',.72,texture=('988876',(2.871,2.919,.539),.012))
surface('Square','d8c7b1',.691,texture=('94897b',(3.474,3.614,.438),.016))
surface('Asphalt','777d8d',.748,texture=('4e515b',(1.341,1.739,.346),.017))
surface('Green Line','6eb84a',.771,texture=('2d8529',(.743,.428,1.417),.014))
surface('Pavers','8f7d75',.728,texture=('756662',(2.314,2.741,.316),.022))


def walkway(r):
    # Parallel promenades, joined by a quarter turn at either end.
    line=[(-15.133-r,j) for j in (14,9,4,-1,-6,-11)]
    for i in range(23):
        t=i*pi/44
        line.append((-15.133-r*cos(t),-15.587-r*sin(t)))
    for i in range(21):
        u=-6+i*.3
        line.append((u,-12.414-3.173*ease(-u/6)-r))
    line.extend([(1.643,-12.414-r),(2.113,-12.414-r),(8.311,-12.414-r)])
    for i in range(23):
        t=i*pi/44
        line.append((15.807+r*sin(t),-12.414-r*cos(t)))
    line.extend([(15.807+r,j) for j in (-8,-3,2,7,12,15)])
    return line


def ribbon(p,r,w,h,m):
    vs=[]
    for (x,y),(X,Y) in zip(walkway(r+w/2),walkway(r-w/2)):
        vs.extend([(x,y,h),(X,Y,h)])
    p.add(vs,[(j,j+2,j+3,j+1) for j in range(0,len(vs)-2,2)],m)


p=city_parts()
ribbon(p,12.733,2.041,deck+.023,'Pavement')
for offset in (-.917,.917):
    ribbon(p,12.733+offset,.107,deck+.041,'Pavers')
# The square fans out from the landing and narrows to the rue du Château.
p.add([(-21.177,-38.641,deck+.012),(11.637,-38.641,deck+.012),
       (11.637,-25.438,deck+.012),(-.173,-25.438,deck+.012),
       (-6,-28.427,deck+.012),(-21.177,-28.427,deck+.012)],
      [(0,1,2,3,4,5)],'Square')
patch(p,0,-25.137,deck+.029,3.221,2.613,'Paving')
patch(p,0,-73.5,deck+.011,6.117,71.017,'Pavement')
patch(p,-30.314,.841,deck+.018,2.119,37.624,'Asphalt')
patch(p,29.979,1.48,deck+.018,1.397,33.378,'Square')
for i in range(15):
    u=-18.611+i*1.971
    patch(p,u,-33.544,deck+.024,.076,9.737,'Pavers')
for i in range(4):
    patch(p,-4.77,-30.511-2.114*i,deck+.026,32.583,.083,'Pavers')
for u in (-2.667,2.667):
    patch(p,u,-73.5,deck+.024,.161,70.637,'Pavers')
# One continuous apple-green itinerary appears on the paving all over town.
ribbon(p,13.057,.084,deck+.057,'Green Line')
patch(p,.915,-65.437,deck+.049,.097,79.974,'Green Line')
draw(p,'Ground cover • la ligne verte')

# Low, open guard rail so the lawn and the water still read as one sweep.
p=city_parts()
posts=walkway(11.773)
for (x,y),(X,Y) in zip(posts,posts[1:]):
    if abs((x+X)/2)<1.761:
        continue
    L=sqrt((X-x)**2+(Y-y)**2)
    steps=max(1,round(L/.557))
    for j in range(steps):
        t=j/steps
        p.vertical(x+(X-x)*t,y+(Y-y)*t,deck,deck+.331,.023,'Wrought iron',n=5)
    for h in (.137,.31):
        rail(p,x,y,deck+h,X,Y,deck+h,.019,'Wrought iron')
for side in (-1,1):
    x=side*1.423
    rail(p,x,-21.777,deck+.448,x,-24.489,deck+.409,.032,'Wrought iron')
    rail(p,x,-21.777,deck+.174,x,-24.489,deck+.139,.021,'Wrought iron')
    for j in range(6):
        p.vertical(x,-21.814-.514*j,deck,deck+.431,.024,'Dark bronze',n=5)
draw(p,'Douves • garde-corps')

# Jean Fréour’s bronze Anne walks from the square towards her castle.
surface('Patina','52685d',.476,.514,('183938',(.864,.743,1.374),.013))
p=city_parts()
for h,w,L,m in [(0,.861,.934,'Paving'),(.09,.686,.774,'Tuffeau'),
                 (.173,.617,.691,'Freestone'),(.257,.741,.861,'Pale stone')]:
    panel(p,0,0,h,w,L,.094,m)
rows=[]
for z,w,v in [(.343,.226,.141),(.431,.217,.083),(.649,.141,.049),
              (.831,.091,0),(.917,.131,-.027),(1.013,.168,-.057),(1.071,.056,-.073)]:
    ring=[]
    for i in range(16):
        a=i*pi/8
        r=w*(1 if i%2 else .834)
        ring.append((r*cos(a),v+1.169*r*sin(a),z))
    rows.append(ring)
rings(p,rows,'Patina')
oval(p,0,-.087,1.134,.073,.074,.103,'Patina')
lathe(p,0,-.056,[(1.017,.094),(1.183,.117),(1.242,.081)],
      'Old copper',9,stretch=.72)
for s in (-1,1):
    rail(p,s*.127,-.037,.983,s*.174,-.171,.841,.057,'Patina')
    rail(p,s*.174,-.171,.841,s*.181,-.196,.706,.044,'Patina')
draw(p,'Place Marc-Elder • Anne de Bretagne',-2.754,-27.715,deck+.029,pi-.257)

group('19  •  Les jardins des douves')
surface('Bark','6e5641',.797,texture=('382b25',(2.671,4.343,.384),.017))
woods=Random(28653)
plant=Random(15534)
branches=city_parts()
greens=['1d4329','32612c','49792e','779534','96ae36','bdd149','536e26',
        '748045','6c987a','92b78e','adb04a','376b52','b2b88c','9d9136',
        'd5ac3b','487341','849d39','dbb744']
leaves=Batch([foliage('Nantes canopy '+t,t) for t in greens])
shades=[(0,1,2),(1,2,3),(0,11,15),(6,2,4),(0,7,8),(1,15,16),
        (2,16,5),(6,3,10),(1,7,9),(1,2,16),(6,13,14)]


def flush():
    global branches
    branches.draw('Lime avenue • trunks',0,0,0)
    branches=city_parts()
    if leaves.vs:
        leaves.flush('Lime avenue')['breeze']=.342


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
    span=TreeSpan(x,d,z,leaves,branches)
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



# One stood twice, the others had grown into a wall.
felled=[(31.227,7.619),(-29.394,-16.548),(-28.411,-53.765),(-26.054,-39.114),(13.414,-41.502)]


def lime(u,v,h,spread=1,tone=None,fine=False):
    x,d,_=site(u,v)
    stock=[(b,len(b.vs),len(b.fs)) for b in (leaves,branches)]
    tree(x,d,height(u,v),h,spread,tone=tone,fine=fine)
    if any(abs(u-a)+abs(v-b)<.1 for a,b in felled):
        # Cleared after it was drawn, so the dice of the other trees stay the same.
        for b,n,m in stock:
            del b.vs[n:],b.fs[m:],b.ids[m:],b.crown_faces[-1:]


for x0,x1,d,h in [(-47,-18,20.614,3.131),(-41,-18,16.116,3.727),
                  (-8,24,22.73,3.617),(18,44,23.671,3.471),(-22,-16,8.341,3.431)]:
    for i in range(max(1,int((x1-x0)/2.441))):
        x=x0+i*2.481
        y=d+plant.uniform(-1.141,1.711)
        u,v=street(x,y)
        if height(u,v)>1.196 and (abs(x+1.7)>1.917 or y>26):
            lime(u,v,h*plant.uniform(.713,1.183))
# A lime and a handful of smaller trees inside the lower courtyard.
for u,v,h in [(-11.713,3.761,4.123),(-10.673,5.847,3.716),
              (-8.717,10.313,3.057),(-5.134,11.937,3.319),
              (13.34,14.117,3.411),(17.151,10.733,3.961)]:
    tree(*site(u,v,deck),h)
flush()

for i in range(12):
    v=-13.191+i*2.741
    if abs(v-9.263)>1:
        lime(-26.343,v,plant.uniform(3.117,5.237),.886)
    lime(26.981,v+.516,plant.uniform(3.517,4.371),.881)
for i in range(12):
    v=-29.616+i*3.267
    if abs(v-9.263)>1:
        lime(-29.394,v,plant.uniform(3.671,5.333),.891)
for i in range(9):
    a=(i+.5)*pi/18
    for s in (-1,1):
        U=s*15.47+.337
        V=-12.414 if s>0 else -15.587
        r=14.417
        lime(U+s*r*cos(a),V-r*sin(a),plant.uniform(3.737,5.439),.937)
flush()

for u,v,h,t in [(-19.913,-25.813,4.467,1),(-21.816,-24.617,5.193,4),
                (-23.941,-22.317,4.741,2),(-25.613,-19.341,4.977,9),
                (4.013,-23.627,4.137,2),(7.613,-23.217,4.841,8),
                (10.276,-23.543,4.344,10),(14.171,-23.671,4.814,5)]:
    lime(u,v,h,.919,shades[t],True)
flush()

group('20  •  Le pont et ses réverbères')
p=city_parts()
lights=[]


def reverbere(u,v,z,h=1.267):
    oval(p,u,v,z+.117*h,.091*h,.091*h,.127*h,'Wrought iron',8)
    p.vertical(u,v,z,z+.797*h,h*.038,'Wrought iron',h*.023,n=6)
    p.vertical(u,v,z+.667*h,z+.727*h,h*.069,'Leaf gold',n=6)
    p.vertical(u,v,z+.723*h,z+.781*h,h*.043,'Wrought iron',h*.111,n=6)
    p.vertical(u,v,z+.767*h,z+.941*h,h*.089,'Lantern',h*.104,n=6)
    for i in range(3):
        a=2*pi*i/3
        p.vertical(u+.099*h*sin(a),v-.099*h*cos(a),z+.761*h,z+.95*h,
                   h*.01,'Wrought iron',n=4)
    p.vertical(u,v,z+.934*h,z+.979*h,h*.127,'Wrought iron',h*.081,n=6)
    p.vertical(u,v,z+.971*h,z+1.037*h,h*.074,'Wrought iron',.013,n=6)
    lights.append(site(u,v,z+h*.873))


for side in (-1,1):
    for j in (0,2,4):
        reverbere(side*1.411,-start-bay*j,deck+.647,1.178)
    for y in (-19.717,-11.73,-5.431,3.161,10.623):
        reverbere(side*27.221,y,deck,1.546)
for pt in [(-7.99,-27.33),(-15.68,-27.611),(-22.314,-25.171),
           (8.611,-24.511),(16.331,-24.377),(-24.831,-19.317)]:
    reverbere(*pt,deck,1.641)
draw(p,'Cours • réverbères')

visitors=['93272d','ca4835','266268','ffdc85','25468e','674642','516583',
          'f19549','773b6f','4f6e52','ffd6a9','f1f2e2','c86666','344055']
walkers=[(*site(u,v,deck+.017),n) for u,v,n in
         [(-.473,-4.883,2),(.27,-7.617,3),(-.571,-8.981,1),(-.991,-12.614,2),
          (.417,-14.647,3),(-.371,-16.338,1),(1.074,-19.233,1),(.513,-20.437,2),
          (-.571,-22.661,3),(.467,-23.996,2),(-1.227,-25.447,2),(-3.413,-27.621,2),
          (-7.371,-27.931,3),(-11.731,-28.217,2),(-21.317,-26.413,3),
          (3.117,-25.413,2),(7.337,-24.947,2),(15.414,-25.334,1)]]
strollers('Marc-Elder • visiteurs',39147,walkers,visitors,scale=.469)
walkers=[(*site(u,v,z),n) for u,v,z,n in [(-11.313,.751,4.436,2),
         (-9.361,.687,4.436,1),(-13.176,4.341,4.529,2),
         (-13.164,10.334,4.529,3),(10.163,-1.277,5.171,2),(20.304,2.63,5.171,1)]]
strollers('Chemin de ronde • visiteurs',28611,walkers,visitors,scale=.411)

group('21  •  Nuit au musée')
def flood(label,p,power,size,tint,target=None):
    light=lamp(label,p,power,size,tint,target)
    for frame,phase in moments:
        if phase in ('night','dusk'):
            gain=1.634 if phase=='night' else 1.242
            key(light.data,'energy',power*gain*lighting[phase][-1],frame)


for pt in lights:
    flood('Douves • lampes',xyz(*pt),7.973,.346,'ffbe61')
for s in (-1,1):
    for a in (-1.016,.151,1.184):
        u=3.574*s
        X,Y=move(u,-.614,a,0,-3.971)
        U,V=move(u,-.614,a,0,-2.147)
        flood('Tours • granit',xyz(*site(X,Y,.761)),36,.94,'ffcd87',xyz(*site(U,V,2.911)))
    flood('Tours • pavillons',xyz(*site(s*4.213,-4.277,6.413)),28,.81,
          'ffe1a7',xyz(*site(s*3.573,-1.918,7.119)))
for u,v,z,U,V,Z,w,col in [
        (-.913,-2.842,2.917,-.17,-1.317,4.043,9,'ffb964'),
        (-1.416,-4.411,6.614,.173,-1.141,7.137,24,'ffe0a5'),
        (.684,-3.711,8.871,.114,-.327,9.181,19,'ffd28c'),
        (-10.171,-2.117,.337,-10.614,.177,2.617,48,'ffc57e'),
        (-7.117,-2.113,.448,-7.013,.177,2.713,36,'ffbe73'),
        (7.013,-1.916,.379,7.037,.117,2.681,47,'ffcb79'),
        (10.371,-4.417,.619,10.127,-2.066,2.911,49,'ffce8c'),
        (15.114,-1.771,.411,15.417,1.043,2.827,64,'ffbb75'),
        (19.113,-.131,.417,18.567,2.314,2.936,47,'ffdb99'),
        (17.116,-1.617,4.917,16.317,2.381,5.661,61,'ffebb6'),
        (13.717,-3.416,6.214,12.171,.627,6.371,54,'fff1ce'),
        (7.617,-3.114,6.318,7.441,.114,6.931,36,'ffe6b2'),
        (-7.614,-3.413,6.117,-6.314,.314,5.661,37,'fff1c7'),
        (-10.717,-2.823,6.377,-8.133,1.776,5.739,37,'ffe3a6'),
        (-16.369,3.417,.616,-13.617,3.173,2.137,47,'ffc879'),
        (-16.427,9.417,.611,-13.631,9.131,2.083,44,'ffcc7b')]:
    flood('Château • façades',xyz(*site(u,v,z)),w,1.116,col,xyz(*site(U,V,Z)))
flood('Porte • passage',xyz(*site(-.327,-.679,2.643)),6.631,.363,'ffae53')
for j in range(4):
    flood('Pont • arches',xyz(*site(-.971,-start-bay*(j+.5),.714)),4.793,.416,'ffad4f')
for x,d,z,w in [(-15.431,16.017,3.817,117),(-10.319,18.261,4.671,89),
                (-20.114,20.117,3.711,79)]:
    flood('Saint-Pierre • portail',xyz(x,d,z),w,1.137,'ffebb3',xyz(*see,8.4))
flood('Tour LU • dôme',xyz(lu[0]+1.2,lu[1]-3.4,foot+2.9),41,1.116,'ffdaa7',xyz(*lu,foot+4.8))

group('22  •  Maisons du Bouffay')
surface('Red timber','c54935',.743,texture=('792225',(.641,.317,.733),.017))
surface('Blue timber','3f7893',.711,texture=('1d4558',(.481,.873,.619),.029))
surface('Green timber','467069',.731,texture=('184945',(.549,.739,.814),.021))
surface('Canvas','fef1d6',.712,texture=('e0d0c1',(1.239,1.633,.471),.018))
surface('Rosewood','8c4031',.769,texture=('41211e',(.531,.779,.219),.017))
p=city_parts()
patch(p,-30.31,-74.141,deck+.004,81.61,71.911,'Square')
patch(p,-19.813,-36.717,deck+.007,61.617,4.611,'Pavement')
patch(p,-39.714,-22.371,deck+.006,14.913,24.073,'Pavers')
patch(p,-26.471,-35.616,deck+.011,8.813,13.417,'Pavement')
patch(p,6.614,-38.174,deck+.008,10.317,5.171,'Paving')
for y in (-48.911,-58.611,-72.714,-92.713):
    patch(p,-35.241,y,deck+.019,64.715,2.933,'Pavement')
for u in (-30.343,-19.773,-12.477):
    patch(p,u,-55.613,deck+.016,2.714,36.414,'Pavement')
draw(p,'Ground cover • les venelles')


def townhouse(u,v,a,w,L,n,wood,wall,timber):
    p=city_parts()
    h=n*1.053+.157
    e=w*.347
    trim=wood if timber else 'Lime'
    y=-L*.5
    panel(p,0,0,-.137,w,L,h+.137,wall)
    panel(p,0,y-.057,0,w-.171,.184,1.167,wood)
    for i in range(3):
        x=(i-1)*w*.283
        pane(p,x,y-.151,.154,w*.241,.779,panes.choice(glass[-4:]))
        panel(p,x,y-.156,.733,w*.243,.067,.057,wood)
        panel(p,x,y-.164,.147,.047,.073,.807,wood)
    for i in range(11):
        x=(i-5)*w/11
        finish=wood if i%2 else 'Canvas'
        p.add([(x+s*w/22,y-d,z) for d,z in [(.827,.826),(.182,1.076)]
               for s in (-1,1)],[(0,1,3,2)],finish)
        panel(p,x,y-.819,.726,w/11,.043,.104,finish)
    for i in range(1,n):
        z=i*1.053+.084
        panel(p,0,0,z,w+.057,L+.133,.103,trim)
        for j in range(3):
            x=(j-1)*w*.316
            casement(p,x,y,z+.209,w*.144,.66,panes.random()<.284,True,'Lime')
            if timber:
                for s in (-1,1):
                    panel(p,x+s*w*.141,y-.043,z,.116,.093,1.054,trim)
            else:
                panel(p,x,y-.137,z+.141,w*.233,.217,.097,'Tuffeau')
    if timber:
        polygon(p,[(-w/2,h-.076),(w/2,h-.076),(0,h+e)],y,L,wall)
        for s in (-1,1):
            x=s*w/2
            rail(p,x,y-.073,h-.039,0,y-.073,h+e,.087,trim,4)
            rail(p,x,y-.076,h,.133*s,y-.073,h+.447,.074,trim,4)
            p.add([(0,y-.173,h+e+.091),(x*1.09,y-.171,h),
                   (x*1.09,-y+.114,h),(0,-y+.117,h+e+.091)],
                  [(0,1,2,3) if s>0 else (3,2,1,0)],'Slate')
        panel(p,0,y-.097,h-.137,w*1.013,.161,.149,trim)
        casement(p,0,y-.029,h+.143,.479,.566)
    else:
        frieze(p,0,0,[(h-.111,w+.311,L+.293),(h+.129,w+.247,L+.181),
                       (h+e,w-.121,.211)],panes.choice(tiles))
        panel(p,0,0,h+e-.026,w,.194,.081,'Lead')
        for dx in (-.237,.237):
            panel(p,w*dx,y+.34,h-.011,.517,.791,.641,'Tuffeau')
            pane(p,w*dx,y-.067,h+.093,.381,.413,panes.choice(glass[:4]))
            panel(p,w*dx,y+.29,h+.603,.647,.934,.119,'Lead')
    chimney(p,w*.311,.167,h+.211,e+.326,.419)
    draw(p,'Bouffay • pans de bois',u,v,deck,a)
    for s in (-1,1):
        p=city_parts()
        for i in range(1,n):
            for j in (-1,1):
                casement(p,j*L*.201,0,i*1.053+.271,.536,.691,
                         panes.random()<.211,False)
        draw(p,'Bouffay • fenêtres',*move(u,v,a,s*w/2,0),deck,a+s*pi/2)


colours=['Blue timber','Red timber','Green timber','Rosewood']
for u,v,n in [(-24.117,-30.641,3),(6.417,-28.411,4)]:
    for i in range(n):
        townhouse(u,v-3.913*i,-pi/2,3.791,4.771,3+i%2,
                  colours[i],['Render','Tuffeau','Café crème','Pale stone'][i],i in (1,3))
for i in range(5):
    townhouse(-49.817+i*3.967,-24.917,0,3.873,4.231,4-i%2,
              colours[(i+2)%4],panes.choice(plasters[:7]),i==3)

# Streets descend into the lower frame. Leave gaps between runs of roofs
# for side streets, back gardens and the tops of a few plane trees.
nearby=District('Bouffay • hôtels particuliers',1462,.019)
for a,b,y,s,h in [(-51.171,-32.711,-33.237,5.531,4.477),
                  (-51.916,-31.317,-44.214,5.431,4.617),
                  (-28.331,-13.331,-44.373,5.316,3.471),
                  (-10.347,-3.417,-44.731,5.441,3.337),
                  (-58.351,-33.441,-54.371,5.341,4.973),
                  (-29.367,-8.717,-53.974,5.616,4.733),
                  (-59.371,-34.431,-63.134,5.343,4.617),
                  (-26.361,-8.731,-64.711,5.711,4.731),
                  (-64.316,-43.917,-74.711,5.814,4.561),
                  (-22.711,-9.617,-74.580,5.631,4.171),
                  (-68.447,-41.111,-85.467,6.334,5.173),
                  (-39.771,-19.417,-87.117,5.787,3.917),
                  (-69.347,-17.417,-96.341,6.493,5.331),
                  (-71.361,-21.171,-107.811,6.391,5.831)]:
    avenue(nearby,a,b,y,s,h,a=0,local=True)
group('23  •  Terrasses et mail')
def cafe_table(p,x,y,paint,detail):
    p.vertical(x,y,0,.317,.036,'Wrought iron',n=5)
    p.vertical(x,y,.299,.342,.251,'Canvas',n=9)
    p.vertical(x,y,.327,.479,.043,'Green timber',.024,n=5)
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
    p.vertical(x,y,0,z,.031,'Teak',n=6)
    p.vertical(x,y,z+.018,z+.111,.039,'Leaf gold',.027,n=5)
    for j in range(12):
        a=j*pi/6
        b=(j+1)*pi/6
        u,v=r*cos(a),r*sin(a)
        U,V=r*cos(b),r*sin(b)
        p.add([(x,y,z+.084),(x+u,y+v,z-.211),(x+U,y+V,z-.211),
               (x+U,y+V,z-.297),(x+u,y+v,z-.297)],
              [(0,1,2),(1,4,3,2)],m if j%2 else 'Canvas')


def seat(p,u,v):
    for i in (-1,0,1):
        panel(p,u,v+.051*i,.093,.484,.043,.023,'Teak')
    for i in (0,1):
        panel(p,u,v+.071,.173+.053*i,.483,.029,.041,'Teak')
    for sign in (-1,1):
        for s in (-1,1):
            panel(p,u+sign*.176,v+.057*s,.021,.026,.027,.241 if s>0 else .123,'Wrought iron')
        panel(p,u+sign*.176,v,.143,.026,.176,.019,'Wrought iron')


for u,v,n,a,paint in [(-17.741,-33.937,4,0,'Red timber'),(-3.817,-34.751,3,0,'Blue timber'),
                      (-20.074,-30.463,3,-pi/2,'Canvas'),(2.364,-27.843,3,-pi/2,'Green timber')]:
    p=city_parts()
    for i in range(n):
        x=i*1.961
        umbrella(p,x,0,1.151,.913,paint)
        for s in (-1,1):
            cafe_table(p,x,s*.359,'Teak',True)
    ob=draw(p,'Terrasse • crêperie',u,v,deck+.036,a)
    ob.scale=(.844,)*3
    for j in range(0,n,2):
        x,y=move(u,v,a,j*1.651,.351)
        flood('Terrasse • tables',xyz(*site(x,y,deck+.816)),3.871,.373,'ffca78')
p=city_parts()
for x,y in [(-14.971,-29.871),(-11.561,-29.873),(-6.334,-29.873),(-3.613,-31.317),
            (1.641,-32.761)]:
    seat(p,x/1.73,y/1.73)
draw(p,'Jardins • bancs',0,0,deck+.044).scale=(1.73,)*3
p=city_parts()
lights=[]
for u,v in [(-17.611,-31.217),(-6.361,-31.213),(1.691,-33.741),(-21.217,-37.861),
            (-28.517,-41.137),(-18.341,-39.413),(-11.333,-40.327),(-2.631,-39.612)]:
    reverbere(u,v,deck,1.663)
draw(p,'Place • lanternes')
for pt in lights:
    flood('Place • lumière',xyz(*pt),9.171,.413,'ffca7a')
strollers('Bouffay • au marché',476,
          [(*site(u,v,deck+.027),n) for u,v,n in
           [(-16.191,-30.617,2),(-14.716,-35.36,2),(-13.311,-32.43,3),
            (-9.314,-32.114,2),(-5.147,-31.931,2),(-7.441,-35.431,1),
            (-2.341,-30.573,3),(.471,-31.319,1),(1.437,-38.711,2),(.713,-35.971,2)]],
          visitors,scale=.481)

for i in range(5):
    lime(-18.811+3.277*i,-37.491,plant.uniform(2.941,3.741),.831,
         plant.choice(shades[:6]),True)
for i in range(7):
    lime(-28.411,-31.361-i*3.734,plant.uniform(4.411,5.618))
for i in range(8):
    lime(2.681,-36.417-i*3.717,plant.uniform(3.317,4.417),.871)
for i in range(8):
    lime(-45.731+i*2.811,-39.114,plant.uniform(3.441,4.684))
flush()

for u,U,v in [(-47.311,-7.143,-49.681),(-46.313,-12.333,-59.377),
              (-48.91,-17.714,-68.841),(-49.911,-19.137,-79.413),
              (-64.771,-19.411,-89.132),(-68.231,-28.731,-101.547)]:
    for _ in range(6):
        x=plant.uniform(u,U)
        if -40.74<x<-24.44 and -81<v<-66:
            continue
        lime(x,v+plant.uniform(-.611,.611),plant.uniform(4.171,6.651))
    flush()

group('24  •  Poterne de Bon Secours')
p=city_parts()
# The second, narrower bridge is seen through the limes in landscape.
for i in range(7):
    u=-25.872+1.973*i
    for v in (-.461,.461):
        panel(p,u,v,-.237,.131,.137,1.961,'Oak')
        rail(p,u,v,.337,u+.639,v,1.674,.069,'Teak')
        rail(p,u,v,.337,u-.637,v,1.674,.069,'Teak')
    panel(p,u,0,1.544,.179,1.433,.173,'Oak')
# The posts carry a pair of continuous oak stringers, then pale weathered
# boards. Chart the tops as one walk. Sampling the sides into each narrow
# plank separately turns the sunlit crossing dark on the phone.
for side in (-1,1):
    panel(p,-20.312,.597*side,1.561,13.763,.194,.163,'Oak')
    panel(p,-20.312,.698*side,1.703,13.763,.065,.074,'Teak')
panel(p,-20.312,0,1.629,13.763,1.378,.109,'Teak')
planks=city_parts()
for j in range(75):
    patch(planks,-27.096+j*.183,0,1.779,.183,1.461,'ca8953' if j%4 else 'b37043')
draw(planks,'Allée',0,9.263)
for s in (-1,1):
    v=s*.674
    for j in range(19):
        p.vertical(-27.114+j*.749,v,1.737,2.127,.03,'Wrought iron',n=6)
    panel(p,-20.359,v,1.941,13.553,.034,.036,'Wrought iron')
    panel(p,-20.359,v,2.121,13.553,.081,.052,'bd7045')
draw(p,'Poterne • pont de secours',0,9.263)
p=city_parts()
arch(p,0,-.043,1.747,1.193,1.893,.553,'Embrasure')
arch(p,0,-.056,1.771,1.043,1.484,.383,'Oak')
archivolt(p,0,-.13,3.087,.594,.557,.157,.316,'Arch stone')
for s in (-1,1):
    panel(p,s*.677,-.044,1.79,.164,.216,1.369,'Arch stone')
    panel(p,s*.436,-.079,1.917,.067,.097,1.013,'Dark bronze')
draw(p,'Poterne • porte sur le cours',-13.757,9.263,0,-pi/2)
flood('Poterne • sortie',xyz(*site(-14.817,8.541,2.269)),8.146,.561,'ffd484')
strollers('Poterne • promenade',7365,
          [(*site(u,9.147,1.777),n) for u,n in [(-23.681,2),(-20.414,1),(-15.717,3)]],
          visitors,scale=.414)
p=city_parts()
patch(p,-21.671,22.157,deck+.014,36.617,1.514,'Pavement')
patch(p,-29.473,9.263,deck+.029,4.416,1.43,'Paving')
patch(p,-26.314,18.831,deck+.018,2.917,7.661,'Paving')
patch(p,14.611,-38.163,deck+.022,6.416,21.447,'Pavement')
draw(p,'Ground cover • Prémion')
for u,v,h in [(-19.614,20.737,3.314),(-22.183,19.343,4.167),
              (-24.417,17.937,3.416),(-27.277,18.381,3.474),
              (-26.171,12.367,3.873),(-28.674,14.441,3.716)]:
    lime(u,v,h,.917)
for i in range(7):
    lime(13.414,-26.417-i*3.017,plant.uniform(3.471,4.917))
flush()
avenue(corner,8.961,15.714,-42.34,4.711,4.136,local=True)
avenue(corner,27.714,43.167,18.943,4.317,4.316,a=-pi/2,local=True)
group('25  •  Hortensias et roseaux')
vine=Random(12637)
petals=Batch([foliage('Hortensia '+h,h) for h in
              ('224522','416421','677b29','779335','adc64c')])
blossoms=Batch([surface('Corymbes '+h,h,glow=.068) for h in
                ('4342bc','7a65d6','9589ff','b02074','ed3a9d','ff96bd',
                 'bf3738','e85641','ff9269','ab93b4','e3ccd3','fff8eb')])


def cluster(x,d,z,r,tone):
    # Small angular leaves under the bright paper-like bracts.
    bud=xyz(x,d,z)
    for j in range(13):
        a=j*2.399
        t=vine.uniform(-.777,.964)
        v=xyz(cos(a),sin(a),t)
        u=xyz(-sin(a),cos(a),0)
        endpoint=bud+r*v*vine.uniform(.683,1.179)
        shade=vine.choice((0,1,2,3) if t<.217 else (1,2,3,4))
        heart=bud.lerp(endpoint,.567)+up*.23*r
        petals.face([bud,heart-u*r*.279,endpoint,heart+u*r*.279],shade)
        for s in (-1,1):
            start=bud.lerp(endpoint,.68)
            end=start+r*(v*.449+s*u*.321)
            mid=start.lerp(end,.611)+up*.077*r
            side=(start-end).cross(up).normalized()*.157*r
            petals.face([start,mid-side,end,mid+side],vine.choice((1,2,3,4)))
        if tone is None or j%3==0:
            continue
        body=endpoint+up*r*.102
        for k in range(4):
            t=k*pi*.5+a
            w=vine.uniform(.23,.423)*r
            tip=body+xyz(cos(t)*w,sin(t)*w,(.267+.093*k)*r)
            blossoms.leaf(body,tip,w*.612,t+pi*.5,tone+vine.choice((0,1,1,2)),w*.337)


p=city_parts()
for i,(u,v) in enumerate([(-17.416,-29.784),(-12.693,-29.784),(-7.817,-29.784),
                           (-4.731,-31.341),(-3.677,-29.133),(2.427,-32.674),
                           (-5.333,-34.637),(-10.627,-33.931),(1.77,-26.763)]):
    panel(p,u,v,deck+.033,1.327,.414,.284,'Oak')
    panel(p,u,v,deck+.267,1.357,.453,.088,'Teak')
    for j in (-1,0,1):
        cluster(*site(u+j*.407,v,deck+.441),.248,(i%4)*3)
for j,(u,v) in enumerate([(-22.736,-21.471),(-18.147,-25.374),(-15.411,-26.311),
                          (-11.113,-26.31),(-6.917,-26.326),(6.714,-23.017),
                          (11.371,-22.743),(16.547,-22.907)]):
    for i in range(10):
        x=u+vine.uniform(-1.541,1.411)
        y=v+vine.uniform(-.271,.431)
        z=height(x,y)
        cluster(*site(x,y,z+.216),vine.uniform(.231,.391),3*(j%4))
draw(p,'Marc-Elder • jardinières')
# Pink, blue and ivory hydrangeas on the open banks by the postern.
# Leave a passage through the planting for the narrow bridge.
for bank in (-1,1):
    for j in range(13):
        v=vine.uniform(-12.4,7.43)
        u=bank*vine.uniform(24.2,25.13)+.337
        if v>5.2 and bank>0: continue
        for k in range(4):
            a,b=u+vine.uniform(-.22,.22),v+.51*k
            cluster(*site(a,b,height(a,b)+.27),vine.uniform(.31,.48),3*(j%4))
petals.flush('Crown clusters • hortensias')['breeze']=.232
blossoms.flush('Trailing flowers')

# The shaded toes of the walls have small clumps of ferns.
for i in range(24):
    if i%2:
        x,y=-13.904,vine.uniform(.614,7.317)
    else:
        x,y=vine.uniform(-13.413,-6.117),-.314
    cluster(*site(x,y,.173),vine.uniform(.12,.294),None)
for i in range(27):
    x=vine.uniform(5.947,9.117)
    cluster(*site(x,-.297,.121),vine.uniform(.098,.174),None)
petals.flush('Crown clusters • fougères')['breeze']=.146

reeds=Batch([foliage('Roseau '+h,h) for h in ['2d5226','5f7824','8fa43a','c1b952']])
for u,v in [(-14.611,-24.343),(-10.313,-24.417),(-6.937,-24.243),
            (-23.843,-15.614),(6.411,-21.214),(9.711,-21.381)]:
    for _ in range(177):
        x=u+vine.uniform(-1.417,1.427)
        y=v+vine.uniform(-.473,.611)
        z=height(x,y)
        if z<-.237:
            continue
        foot=xyz(*site(x,y,z-.11))
        a=vine.uniform(-pi,pi)
        H=vine.uniform(.267,.631)
        tip=foot+xyz(.419*H*cos(a),.419*H*sin(a),H)
        reeds.leaf(foot,tip,.047,a+pi/2,vine.choice((0,1,2,2,3)),.071)
reeds.flush('Crown clusters • roseaux')['breeze']=.331

group('26  •  Colverts')
for u,v,a,drake in [(-3.716,-7.914,-.911,True),(-4.433,-8.023,-.491,False),
                    (-4.999,-8.638,-.337,False)]:
    p=city_parts()
    body='f6eee1' if drake else 'c18a56'
    head='20523d' if drake else '614533'
    oval(p,0,0,.073,.219,.091,.106,body,9)
    for s in (-1,1):
        oval(p,-.047,s*.061,.087,.141,.037,.081,'7e6a60',7)
        oval(p,-.083,s*.091,.114,.054,.011,.026,'345676',6)
    p.tube((-.144,0,.093),(-.269,0,.179),.069,'392e27',.017,n=6)
    p.vertical(.129,0,.113,.204,.067,'eeeee1' if drake else body,n=8)
    oval(p,.139,0,.207,.076,.059,.073,head,8)
    oval(p,.226,0,.187,.061,.032,.022,'e79c24',7)
    draw(p,'Douves • colvert',u,v,0,a).scale=(1.21,)*3

group('27  •  Un jardin de quartier')
p=city_parts()
patch(p,-33.133,-74.147,deck+.034,17.373,15.237,'Pavement')
for u in (-37.811,-28.311):
    for v in (-77.744,-70.713):
        patch(p,u,v,deck+.057,6.131,5.416,'Lawn')
        for s in (-1,1):
            patch(p,u,v+2.663*s,deck+.064,6.137,.163,'Pale stone')
            patch(p,u+3.017*s,v,deck+.064,.141,5.417,'Pale stone')
draw(p,'Ground cover • jardin de quartier')
p=city_parts()
for i in range(5):
    u=-39.94+i*3.531
    for v in (-67.741,-80.117):
        lime(u,v,plant.uniform(3.673,5.313),.937)
        panel(p,u,v,deck+.067,.784,.811,.066,'Damp stone')
for u in (-39.913,-26.174):
    lime(u,-73.817,3.671)
    lime(u,-76.713,3.617)
for i in range(4):
    x=-34.117 if i%2==0 else -31.973
    y=-71.076 if i<2 else -76.334
    p.vertical(x,y,deck+.034,deck+.122,.143,'Wrought iron',n=6)
    p.vertical(x,y,deck+.117,deck+1.411,.041,'Wrought iron',n=6)
    oval(p,x,y,deck+1.511,.117,.117,.149,'Lantern',8)
    flood('Jardin • allée',xyz(*site(x,y,deck+1.464)),6.337,.339,'ffce8e')
draw(p,'Jardin • allée')
flush()
strollers('Jardin • promeneurs',424,
          [(*site(u,v,deck+.057),n) for u,v,n in
           [(-33.761,-77.713,2),(-32.917,-70.817,1),(-36.364,-74.117,3)]],
          visitors,scale=.484)
