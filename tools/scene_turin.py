"""Turin • the Mole above the porticoes and the western Alps.

The landmark uses a local square grid in full-size metres, with its
origin in the centre of the cinema. Street coordinates follow the tram
lines. The intervening side streets run at right angles to the tracks.
"""
from math import radians
from random import Random
from mathutils.noise import noise
from city_districts import District
from city_plots import fit_plot
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour
from city_kit import roof_light
from hillside import aim_camera, color, foliage, key, moments

incline=7.47
distance=238
# Keep the bottom edge of the sky behind the low passes when looking
# down the avenue at the maximum tilt. The last summit is 289 m away.
aim_camera(xyz(0,-distance*cos(radians(incline)),6.934+distance*sin(radians(incline))),
           incline,sky_distance=299)
mole_origin=(1.051,1.125)
mole_angle=radians(42.6)
mole_scale=.0894
mole_span=.0996
avenue=(-5.473,0)
angle=radians(14.6)


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def road(u,v,z=0):
    return *move(*avenue,angle,u,v),z


def landmark(u,v,z):
    return *move(*mole_origin,mole_angle,u*mole_span,v*mole_span),z*mole_scale


def tower(p,label,rot=0):
    ob=p.draw(label,*mole_origin,0,mole_angle+rot)
    ob.scale=(mole_span,mole_span,mole_scale)
    return ob


def tower_light(name,point,power,size,tint,target=None):
    light=xyz(*landmark(*point))
    aim=xyz(*landmark(*target)) if target else None
    return lamp(name,light,power,size,tint,aim)


group('09  •  Via Montebello')
surface('Setts','8a7d71',.719,texture=('554d47',(4,4,1),.02))
surface('Asphalt','706965',.756,texture=('38383e',(2,2,2),.018))
surface('Grey paving','c9b89c',.799,texture=('826c58',(3,3,4),.017))
surface('Bands','e4c6a2',.712,texture=('b69574',(7,4,3),.009))
surface('Paving joints','827569',.739,texture=('655448',(5,7,8),.012))
surface('Gardens','94a34e',.867,texture=('546b35',(.771,.373,1.5),.011))
surface('Bianco','faecd2',.529,texture=('dcc7aa',(.411,.377,.422),.009))
surface('Travertine','ead2ae',.681,texture=('c1aa8a',(.331,.271,.719),.019))
surface('Rosso','bd8260',.641,texture=('a5624d',(.618,.861,.514),.017))
surface('Deep granite','a18c73',.571,texture=('6c5b54',(.532,.483,.711),.013))
surface('Grigio','a79b8c',.701,texture=('716359',(.623,.423,.721),.012))
surface('Granite','e0d5bf',.591,texture=('b29079',(.363,.511,.311),.022))
surface('Piedmont','eed2a2',.679,texture=('c9a980',(.661,.772,.813),.011))
surface('Gneiss','988e80',.573,.098,('685d54',(.871,.667,.399),.017))
surface('Pale gneiss','c8b9a3',.567,.132,('908370',(.688,.341,.471),.021))
surface('Luserna','b8b4aa',.56,.118,('827a74',(.766,.813,.518),.019))
surface('Pale Luserna','d2cab8',.513,.127,('a39b8d',(.781,.833,.57),.021))
surface('Dark Luserna','7a736a',.552,.113,('45484a',(.821,.864,.611),.021))
surface('Copper gutter','665544',.411,.626,('3f312b',(.712,.146,1.314),.021))
surface('Charcoal','423939',.451,.624,('292629',(.629,.14,1.137),.013))
surface('Railing','503d30',.446,.711,('282329',(.678,.451,.737),.011))
surface('Gilding','ffce63',.294,.737,('e59121',(.821,.921,.617),.009))
surface('Star','fff6bd',.281,.483,glow=3.63)
surface('Lamps','ffd584',.263,.119,glow=3.96)
surface('Gallery','efbb72',.254,.241,('765443',(.561,.667,.531),.006),1.517)
surface('Glass','4b4851',.216,.282,('1c2532',(.692,.567,.618),.006),.071)
surface('Smoked glass','342a28',.224,.22,('191822',(.673,.541,.712),.006))
for name in ('Glass','Gallery'):
    tree=material(name).node_tree
    bs=tree.nodes['Principled BSDF']
    tree.links.new(bs.inputs['Base Color'].links[0].from_socket,bs.inputs['Emission Color'])
grid_mesh('Road bed',112,190,lambda i,j: xyz(i-56,j-148,0),'Setts')


def column(p,x,y,z,h,r,stone='Bianco'):
    p.vertical(x,y,z+.18*r,z+h-.581*r,r,stone,.794*r,n=7)
    p.block(x,y,z+.23*r,2.813*r,2.813*r,.467*r,'Travertine')
    p.vertical(x,y,z+.41*r,z+.777*r,r*1.246,stone,r*1.136,n=8)
    p.vertical(x,y,z+h-1.327*r,z+h-.418*r,.838*r,'Travertine',1.344*r,n=8)
    p.block(x,y,z+h-.228*r,2.912*r,2.912*r,.497*r,stone)


def trim(p,z,w,h,col):
    p.block(0,0,z+h*.5,w,w,h,col)


def cornice(p,z,w,h):
    trim(p,z,w*.963,.471*h,'Granite')
    frieze(p,0,0,[(z+.451*h,w*.951,w*.951),(z+.823*h,w,w)],'Travertine')
    trim(p,z+.796*h,w,.211*h,'Bianco')


def pediment(p,y,z,w,h,depth):
    polygon(p,[(-w/2,z),(w/2,z),(0,z+h)],y,depth,'Travertine')
    polygon(p,[(-w*.396,z+h*.089),(w*.396,z+h*.089),(0,z+h*.892)],
            y-.074*h,.137*h,'Rosso')
    for s in (-1,1):
        p.tube((w*.522*s,y-.1*h,z-.013*h),(0,y-.1*h,z+1.081*h),.112*h,'Bianco',n=5)
    p.block(0,y-.011*h,z,w*1.067,.349*h,.162*h,'Bianco')


def panel(p,x,y,z,w,h,lit,mullions=1):
    p.block(x,y-.033,z+h/2,w+.139,.131,h+.257,'Grigio')
    p.block(x,y-.107,z+h/2,w,.079,h,'Gallery' if lit else 'Glass')
    if mullions:
        for j in range(mullions):
            u=((j+1)/(mullions+1)-.5)*w
            p.block(x+u,y-.173,z+h/2,.097,.111,h,'Charcoal')
        for v in (.284,.758):
            p.block(x,y-.181,z+h*v,w,.093,.079,'Charcoal')
    p.block(x,y-.211,z-.168,w+.354,.516,.245,'Bianco')


group('10  •  The Mole Antonelliana')
# The entrance portico projects in front of the first order. Two lower
# pavilions on the side elevations contain the staircases.
p=city_parts()
trim(p,-.163,42.59,2.412,'Grigio')
trim(p,1.921,43.113,.693,'Travertine')
trim(p,2.411,41.322,16.037,'Piedmont')
cornice(p,18.049,44.244,1.582)
frieze(p,0,0,[(19.477,43.947,43.947),(22.584,36.84,36.84)],'Gneiss')
for side in (-1,1):
    p.block(side*21.312,0,10.612,4.814,15.222,21.347,'Travertine')
    p.block(side*21.312,0,20.924,5.708,15.927,.873,'Bianco')
    frieze(p,side*21.312,0,[(21.235,5.834,16.064),(23.473,1.207,9.522)],'Luserna')
for j in range(7):
    p.block(0,-26.281+j*.458,.136+j*.338,22.151,.996,.416,'Granite')
p.block(0,-22.635,1.071,22.118,4.643,2.213,'Travertine')
for j in range(6):
    column(p,(j-2.5)*3.851,-23.997,2.138,15.672,.753)
p.block(0,-22.682,18.342,23.221,6.183,1.478,'Granite')
pediment(p,-25.782,19.072,23.512,4.912,6.092)
tower(p,'Mole • pronaos')
for k in range(4):
    p=city_parts()
    for i in range(9):
        x=(i-4)*4.466
        if k%2 and abs(x)<8:
            panel(p,x,-23.736,6.314,2.151,10.996,i==3)
        else:
            panel(p,x,-20.671,4.079,2.527,5.441,i%3==2)
            panel(p,x,-20.671,11.123,2.527,5.476,i%4==0)
        if k%2==0 or abs(x)>8:
            p.block(x-2.163,-20.718,10.274,.814,.811,15.521,'Travertine')
    p.block(20.211,-20.74,10.274,.871,.892,15.521,'Travertine')
    tower(p,'Mole • first order',k*pi/2)

# The recessed glazing is visible between the twenty columns on each
# face. Round-headed lights occupy every other bay in the upper gallery.
p=city_parts()
trim(p,22.168,34.822,11.796,'Grigio')
trim(p,22.364,38.844,.581,'Bianco')
cornice(p,32.126,40.616,1.57)
trim(p,33.581,37.742,7.924,'Piedmont')
trim(p,34.206,38.523,.321,'Bianco')
cornice(p,40.837,40.169,1.654)
trim(p,41.328,40.126,.166,'Gilding')
tower(p,'Mole • drum')
for k in range(4):
    p=city_parts()
    for i in range(19):
        x=(i-9)*(37.067/19)
        panel(p,x,-17.422,23.439,1.627,8.142,(i+2*k)%6 not in (0,1),0)
        column(p,x-.975,-18.534,22.853,9.361,.379)
    for i in range(8):
        x=(i-3.5)*4.573
        arch(p,x,-18.937,34.802,3.458,5.404,1.729,'Smoked glass')
        arch(p,x,-18.994,35.133,2.871,4.603,1.437,'Gallery' if (i+k)%4 else 'Glass')
        archivolt(p,x,-19.242,38.523,1.688,1.689,.364,.421,'Bianco')
        p.block(x,-19.079,36.955,.153,.119,3.654,'Charcoal')
        p.block(x,-19.102,38.347,2.986,.134,.173,'Charcoal')
        for s in (-1,1):
            p.block(x+s*1.843,-19.048,36.624,.423,.482,3.822,'Travertine')
            p.block(x+s*1.831,-19.173,38.428,.666,.587,.394,'Bianco')
            p.tube((x,-19.108,38.374),(x+s*.978,-19.108,39.327),.064,'Charcoal',n=5)
        p.block(x,-19.169,34.731,4.016,.636,.288,'Granite')
    tower(p,'Mole • loggia',k*pi/2)


def vault(t):
    return 19.728-7.297*t-9.731*t*t


def dome_point(u,t,m=0):
    r=vault(t)+m
    return u*r,-r,42.349+40.55*t


# Four curved webs meet in the hips of the vault. Each stone course
# gets narrower towards the crown. The raised seams and iron clips
# follow the true surface so each one catches a different evening light.
luserna=Random(10718)
p=city_parts()
trim(p,42.374,39.957,.369,'Copper gutter')
trim(p,42.581,39.823,.181,'Pale gneiss')
tower(p,'Mole • cornice')
for k in range(4):
    p=city_parts()
    for i in range(18):
        u=i/9-1
        for j in range(22):
            t=j/22
            tone=luserna.choice(['Luserna']*8+['Pale Luserna']*3+['Gneiss'])
            p.add([dome_point(a,b) for a,b in [(u,t),(u+1/9,t),(u+1/9,t+1/22),(u,t+1/22)]],
                  [(0,1,2,3)],tone)
        for j in range(11):
            t=j/11
            p.tube(dome_point(u,t,.056),dome_point(u,t+1/11,.056),
                   .206 if i==0 else .123,'Dark Luserna',n=5)
            if j%2 and i:
                X,Y,Z=dome_point(u,t,.164)
                p.block(X,Y,Z,.284,.181,.339,'Pale gneiss')
    for j in range(1,18):
        t=j/22
        p.tube(dome_point(-1,t,.019),dome_point(1,t,.019),.058,'Dark Luserna',n=4)
    tower(p,'Mole • Luserna vault',k*pi/2)


def balcony(p,r,z,n=20,h=1.138):
    for i in range(n):
        a,b=i*2*pi/n,(i+1)*2*pi/n
        p.vertical(r*cos(a),r*sin(a),z,z+h,.071*h,'Railing',n=5)
        p.tube((r*cos(a),r*sin(a),z+h),(r*cos(b),r*sin(b),z+h),.086*h,'Railing',n=5)


# Square temple, then the round lantern and its open gallery. The lower
# terrace is the lookout, the upper one carries the base of the spire.
group('11  •  Tempietto')
p=city_parts()
frieze(p,0,0,[(76.275,11.618,11.618),(79.596,10.919,10.919),(80.992,13.154,13.154)],'Granite')
trim(p,80.882,12.64,3.179,'Piedmont')
cornice(p,83.638,14.317,1.362)
trim(p,84.864,6.711,16.186,'Gallery')
cornice(p,92.132,13.296,1.409)
cornice(p,99.921,12.411,1.541)
trim(p,101.263,12.711,.341,'Copper gutter')
frieze(p,0,0,[(101.483,12.634,12.634),(103.374,9.181,9.181)],'Pale Luserna')
tower(p,'Mole • square lantern')
for k in range(4):
    p=city_parts()
    for z,w,h in [(85.018,11.364,7.18),(93.411,10.19,6.591)]:
        for i in range(5):
            x=(i/5-.5)*w
            column(p,x,-w/2,z,h,.434,'Granite')
            p.block(x*.593,-3.388,z+h*.493,.241,.314,h,'Charcoal')
            p.vertical(x,-w/2-.951,z-.042,z+1.01,.091,'Railing',n=6)
        for high in (.561,1.069):
            p.block(0,-w/2-.95,z+high,w+1.978,.127,.122,'Railing')
        p.block(0,-3.437,z+h*.737,6.686,.266,.271,'Railing')
    for i in range(7):
        p.block((i-3)*1.683,-6.374,82.316,.676,.141,1.753,'Glass')
    tower(p,'Mole • viewing terrace',k*pi/2)
p=city_parts()
lathe(p,0,0,[(102.618,5.281),(103.185,6.921),(104.006,6.985)],'Bianco',20)
for low,high,r in [(103.943,111.091,5.842),(112.075,118.341,4.078),(119.369,124.617,3.116)]:
    p.vertical(0,0,low-.111,high+.146,r*.661,'Gallery',r*.642,n=12)
    for i in range(8):
        a=i*pi/4
        column(p,r*cos(a),r*sin(a),low,high-low,.071*r)
    lathe(p,0,0,[(high-.211,r*1.081),(high+.337,r*1.212),(high+1.114,r*1.225)],'Deep granite',16)
    balcony(p,r*1.153,high+1.068,h=.963)
# The first octagonal taper carries successively lighter balconies. Two
# last pyramids lead up to the little silver star.
for z,t,r,s in [(125.601,147.752,3.181,1.442),(149.464,155.028,1.328,.988),
                (156.022,161.913,.973,.393)]:
    lathe(p,0,0,[(z,r),(t,s)],'Gneiss',8,pi/8)
    for i in range(8):
        a=i*pi/4+pi/8
        p.tube((r*cos(a),r*sin(a),z),(s*cos(a),s*sin(a),t),.106,'Dark Luserna',.075,n=5)
for z,r in [(130.104,4.513),(134.787,4.131),(139.267,3.667),(143.736,3.168),
            (147.962,3.011),(154.996,2.583),(161.883,2.106)]:
    lathe(p,0,0,[(z-.419,r*.67),(z,r),(z+.414,r),(z+.627,r*.594)],'Gneiss',12)
    balcony(p,r*.901,z+.391,12,.661)
p.vertical(0,0,147.671,149.614,1.573,'Gneiss',1.327,n=8)
p.vertical(0,0,154.921,156.118,1.077,'Gneiss',.971,n=8)
p.vertical(0,0,161.841,166.074,.274,'Gilding',.143,n=8)
lathe(p,0,0,[(165.135,.284),(165.872,.579),(166.464,.22)],'Gilding',9)
for i in range(12):
    a=i*pi/6
    p.tube((0,0,165.922),(1.582*cos(a),.749*sin(3*a),165.922+1.578*sin(a)),
           .297,'Star',.019,n=5)
tower(p,'Mole • spire and star')

group('12  •  Piedmont')
# Two receding ranges. The high chain has its own watershed, with the
# isolated triangular summit of Monviso to the left. Fold the scarp into
# the snow gullies, then break up the cornices on the exposed ribs.
peaks=[(-59,5.8),(-56,7.3),(-52,5.1),(-48.7,6.8),(-45.4,5.7),(-42,7.34),
       (-40.9,6.22),(-40.1,6.29),(-38.2,5.97),(-36.5,7.34),(-34.2,5.83),
       (-33.7,6.16),(-32.1,5.48),(-29.7,7.33),(-28.3,6.84),(-27.5,6.82),
       (-26.1,7.11),(-23.7,5.16),(-22.4,6.29),(-19.7,7.03),(-18.8,6.16),
       (-17.6,6.3),(-16.5,5.57),(-15.4,5.76),(-14.31,6.23),(-12.78,5.47),
       (-11.4,6.71),(-10.63,6.38),(-9.21,7.64),(-8.81,7.69),(-8.19,8.61),
       (-6.94,6.92),(-6.7,7.16),(-5.18,6.32),(-4.37,5.56),(-3.42,5.82),
       (-2.61,5.67),(-1.72,6.04),(-.36,5.3),(1.32,5.54),(2.31,6.01),
       (3.23,5.76),(4.31,6.26),(5.31,5.73),(6.12,6.06),(7.34,6.59),
       (8.08,6.23),(9.77,7.34),(10.62,6.94),(11.28,7.44),(12.63,6.4),
       (13.52,6.64),(15.13,5.44),(17.25,6.84),(17.8,6.52),(18.11,6.72),
       (19.17,5.97),(21.37,7.29),(22.4,6.72),(22.9,7.11),(24.63,6.21),
       (25.81,6.34),(26.18,6.29),(28.51,7.72),(29.4,7.04),(29.84,7.13),
       (31.04,6.21),(32.46,6.32),(33.43,6.971),(33.77,7.44),(34.467,6.98),
       (35.46,6.53),(36.23,5.84),(38.47,6.41),(39.81,5.91),(41.78,6.781),
       (43.28,6.33),(45.32,7.34),(47.23,6.178),(51.46,6.88),(54,6.2),(59,6.6)]


def airlight(name,density,tones):
    mat=surface(name,*tones[:2],texture=tones[2])
    tree=mat.node_tree
    out=tree.nodes['Material Output'].inputs['Surface']
    air=tree.nodes.new('ShaderNodeEmission')
    hues=dict(dawn='9aa3ca',day='95b7dc',evening='8396be',dusk='725e8d',night='1b2e56')
    for frame,phase in moments:
        key(air.inputs[0],'default_value',color(hues[phase]),frame)
    mix=tree.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=density
    tree.links.new(air.outputs[0],mix.inputs[2])
    tree.links.new(out.links[0].from_socket,mix.inputs[1])
    tree.links.new(mix.outputs[0],out)
    return mat


def crest(x):
    for (u,h),(v,k) in zip(peaks,peaks[1:]):
        if x<=v:
            return h+(k-h)*(x-u)/(v-u)
    return peaks[-1][1]


def stratum(u,v,layer=0):
    return noise((u,v,31.13+layer*3.142))


alpine=[
    airlight('Range • granite',.776,('777477',.87,('465475',(1.182,.817,1.614),.059))),
    airlight('Range • shaded cliff',.719,('4c5575',.89,('232943',(1.62,1.82,1.671),.047))),
    airlight('Range • neve',.496,('dedde6',.948,('adbbd4',(.931,.871,1.14),.014))),
    airlight('Range • sunlit snow',.447,('fffbef',.956,('ebf0fc',(1.294,1.081,1.271),.017)))
]
slopes=[]
quads=[]
patches=[]
rows=53
for i in range(1481):
    x=(i-740)*.0741
    top=crest(x)
    fall=(crest(x+.167)-crest(x-.167))/.334
    for j in range(rows+1):
        t=j/rows
        g=1.12*sin(.463*x+1.79)+.469*sin(.647*x)
        u=x+t*g+.076*stratum(.866*x,2.9*t)
        d=49.57-11.483*t+1.07*sin(.203*x+.385*t)+.328*cos(.741*x+2.816*t)
        flow=x+(.381+3.177*sin(.253*x))*t+.406*stratum(.672*u,1.572*t)
        ridges=stratum(1.036*flow,4.279*t)
        grain=stratum(3.181*flow+4.719*t,11.933*t,1)
        split=stratum(6.733*flow+5.972*t,26.946*t,2)
        face=.919*ridges+.386*grain+.174*split
        z=(1-t)*top-1.776*t+face*(.535+.823*sin(t*pi))
        z+=.091*stratum(15.46*u,.318*d,3)
        slopes.append(xyz(u,d,(z-6)*.687+2.921))
        if i and j:
            k=len(slopes)-1
            quads.append((k-rows-2,k-1,k,k-rows-1))
            snow=z-4.607-.677*abs(fall)+.577*ridges+1.157*grain+1.382*split
            snow+=.261*sin(.841*u)+.411*stratum(.884*u,.671*z,4)
            patches.append((3 if snow>.462 else 2) if snow>0 else (1 if ridges<-.13 else 0))
mesh('Alpine relief • western Alps',slopes,quads,alpine,indices=patches)
# A broken second ridge disappears behind the darker, round wooded
# shoulders of the nearer one. Continue both well beyond the camera.
ridge_air=airlight('Range • foothills',.729,('5d6e89',.931,('353958',(.681,.883,.679),.041)))
valley_air=airlight('Range • vineyards',.511,('61775a',.925,('303954',(.831,.583,.816),.048)))


def spur(i,j,layer):
    x=(i-478)*.126
    d=29.798+j*.343+layer*5.611
    k=41.84+layer*5.611-d
    y=x+.317*k
    z=2.83+.574*cos(y*.483+2.813*layer)+.716*sin(y*.178+layer)
    z+=.327*sin(1.176*y)+.41*stratum(1.249*x,.62*d,5)
    z+=.198*stratum(.471*x+1.791*d,.501*d,6)
    z-=.056*k*k
    return xyz(x,d,(z-2.83)*.563+.521+layer*.349)


grid_mesh('Alpine relief • upper valley',956,47,lambda i,j:spur(i,j,1),ridge_air)
grid_mesh('Alpine relief • foothills',956,47,lambda i,j:spur(i,j,0),valley_air)

group('13  •  The old town')
surface('Butter','f1dcad',.732,texture=('ceae77',(.664,1.992,1.873),.016))
surface('Rose stucco','dba181',.717,texture=('b3735d',(.813,1.661,1.442),.013))
surface('Cream stucco','f6e5c5',.723,texture=('dcc49a',(.962,.699,1.345),.014))
surface('Ochre stucco','dfa967',.731,texture=('ba7452',(1.341,.914,1.171),.014))
surface('Dove stucco','d7bcac',.714,texture=('b29e8e',(.932,.656,1.447),.017))
surface('Green shutters','375149',.651,texture=('1f3534',(2,6,8),.016))
surface('Forest shutters','627965',.625,texture=('475748',(3,5,7),.014))
surface('Arcade shadow','42332f',.714,texture=('201e26',(1,1,1),.018))
surface('Weathered tiles','a3553c',.697,texture=('642e28',(4,7,2),.016))
surface('Venetian red','cb6745',.73,texture=('8a3828',(5,5,4),.023))
surface('Pan tiles','e18b57',.682,texture=('a75030',(4,7,2),.022))
surface('Sienna','b85838',.731,texture=('813326',(5,5,4),.021))
surface('Slate tiles','687887',.646,texture=('3c414b',(6,8,4),.026))
surface('Lead roof','616470',.483,.351,('383945',(1,2,2),.015))
surface('Ridge cap','da7b54',.731,texture=('954625',(6,7,4),.013))
surface('Roof shadow','853821',.772,texture=('58201b',(5,5,4),.011))
walls=['Butter','Rose stucco','Cream stucco','Piedmont','Dove stucco','Ochre stucco','cream']
# Let the laps follow the roof pitch. Thin horizontal planes above
# the tiles broke up into dots on the shallow view along Via Po.
tiles=['Venetian red','Sienna','Weathered tiles','Sienna',city_material('tile'),
       'Venetian red','Pan tiles']
for tile in dict.fromkeys(tiles+['Slate tiles']):
    city_bond(city_material(tile),course=.078)
town=Random(147)
outer=District('Turin • western streets',123,.415)
station=District('Turin • copper roofs',3214,.234,spaced_dormers=True)
avenues=District('Turin • townhouses',1278,.073,spaced_dormers=True)
courts=District('Turin • courtyards',433,.026,spaced_dormers=True)


def streetwall(section,lo,hi,d,span,width,length,height,variation):
    x=lo
    while x+width*.672<hi:
        w=min(hi-x,town.uniform(width*.792,width*1.373))
        wall=town.choice(walls)
        roof=town.choice(tiles)
        if town.random()<.057:
            roof='Slate tiles'
        h=height+town.uniform(-variation,variation)
        rot=town.uniform(-.168,.167)
        x0=x+w/2
        front,depth=fit_plot(w,length,rot)
        section.house(x0,d+town.uniform(-span,span),-.032,front,depth,h,3 if h<2.061 else 4,
                      wall,roof,rot,style='hip' if town.random()<.634 else 'gable',
                      rise=depth*town.uniform(.127,.227),bays=5,
                      dormers=d<30.78 or town.random()<.373,chimneys=town.randint(1,2))
        x+=w+town.uniform(.126,.451)


# The rotated grid of Via Po reaches 25.7 m at its northern corner.
for row in (40.369,37.416,34.426,31.23,27.856):
    streetwall(outer if row>33 else station,-49,49,row,.137,3.794 if row>33 else 4.27,
               2.412 if row>33 else 2.857,1.427 if row>33 else 1.794,.546)
for x,d,h,w in [(-37.94,30.14,3.447,1.21),(-30.92,34.729,3.863,1.278),
                (-24.38,26.419,3.821,1.513),(-18.14,31.918,4.173,.763),
                (-12.67,30.64,3.448,1.235),(-6.701,28.914,3.321,.753),
                (4.164,35.247,3.113,1.086),(13.311,32.339,3.469,.778),
                (18.136,29.641,4.014,1.323),(26.781,30.861,3.277,.93),
                (33.777,28.471,3.781,1.234),(41.477,30.121,4.314,1.126)]:
    outer.lantern(x,d,.183,h,w,'Piedmont','Lead roof',dome=w>1.046,rot=town.uniform(-.4,.4))

group('14  •  Via Po')
# A pair of tracks shares the avenue with the local traffic. Porticoes
# face one another across the street. The tracks continue through the
# paved plazas and remain level at every junction.
surface('Rail','a9a6a3',.381,.758,('564844',(1.373,.718,.332),.014))
surface('Wire','332f39',.437,.741)
surface('Paint','efdaba',.692,texture=('c1b098',(5,7,1),.011))
surface('Kerb','ebcfae',.726,texture=('b0947d',(1,4,3),.013))
surface('Gaslight','ffdaa4',.252,.117,glow=6.214)
p=city_parts()
p.block(0,-44,.008,3.733,132,.027,'Asphalt')
p.block(0,-43,.015,1.777,133,.034,'Setts')
for s in (-1,1):
    p.block(1.771*s,-44,.022,.047,132,.018,'Paint')
    p.block(s*2.559,-44,.016,1.422,132,.086,'Grey paving')
    p.block(s*1.879,-44,.036,.107,132,.066,'Kerb')
    for t in (-1,1):
        u=s*.501+t*.147
        p.block(u,-44,.032,.084,132,.019,'Charcoal')
        p.block(u,-44,.041,.036,132,.018,'Rail')
    for j in range(117):
        v=21.414-j*1.129
        p.block(s*2.637,v,.059,1.387,.009,.007,'Paving joints')
# Widen the pavements on both sides of the cinema. Two quieter,
# brick-lined squares look out onto the avenue.
for u,v,w,L in [(6.324,-1.15,7.092,12.374),(-7.218,-1.316,8.317,11.541),
                (-7.194,-14.872,8.617,11.728),(19.808,11.317,6.984,11.647),
                (-12.061,-54.706,9.716,12.712)]:
    p.block(u,v,.012,w,L,.077,'Bands')
    p.block(u,v,.038,w-.316,L-.319,.033,'Grey paving')
    for i in (-1,1):
        p.block(u+i*(w*.5-.562),v,.054,.061,L-.97,.008,'Bands')
        p.block(u,v+i*(L*.5-.562),.054,w-.97,.061,.008,'Bands')
for j in range(-2,9):
    v=-1.641-13.221*j-6.611
    p.block(0,v,.023,1.792,1.396,.027,'Asphalt')
    for s in (-1,1):
        p.block(s*25.715,v,.012,45.374,1.58,.017,'Asphalt')
        if v> -54:
            for i in range(12):
                p.block((i-5.5)*.286,v+s*.478,.034,.111,.419,.013,'Paint')
p.draw('Road bed',*avenue,0,angle)


def pane(p,x,y,z,w,h,m):
    p.add([(x+u,y,z+v) for u,v in [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]],[(0,1,2,3)],m)


def balustrade(p,x,y,z,w,h):
    p.block(x,y-.105,z+.011,w,.238,.041,'Travertine')
    p.block(x,y-.219,z+h,w,.019,.024,'Railing')
    for s in (-1,1):
        p.block(x+s*(w/2-.007),y-.119,z+h,.021,.21,.024,'Railing')
        p.block(x+s*w*.37,y-.077,z-.06,.038,.161,.104,'Grigio')
    n=max(5,int(w/.061))
    for j in range(n):
        p.block(x+(j/(n-1)-.5)*w,y-.218,z+h/2,.012,.014,h,'Railing')


def windows(p,w,y,base,storey,floors,n,shutters,deluxe=False):
    tone=estate.choice(['Green shutters','Forest shutters','Railing'])
    pitch=w/n
    a=min(.427*storey,.499*pitch)
    for level in range(floors):
        for j in range(n):
            x=(j-(n-1)*.5)*pitch
            terrace=deluxe and level==0 and j%3==1
            h=storey*(.775 if terrace else .627 if level+1<floors else .542)
            z=base+(level+.829)*storey-h
            m=estate.choice(['cool','cool','smoke','Glass','curtain','honey','amber'])
            pane(p,x,y-.009,z-.037,a+.087,h+.081,'Bianco')
            pane(p,x,y-.014,z,a,h,m)
            if shutters:
                for s in (-1,1):
                    pane(p,x+s*a*.746,y-.031,z-.014,a*.416,h+.036,tone)
            if deluxe:
                p.block(x,y-.029,z-.021,a+.127,.086,.047,'Travertine')
                pane(p,x,y-.023,z,.018,h,'Granite')
                if terrace:
                    balustrade(p,x,y,z-.025,min(.731,pitch*.931),.178)
                if level==0:
                    p.block(x,y-.043,z+h+.046,a+.146,.099,.038,'Bianco')
                    if j%3==1:
                        polygon(p,[(x-a*.642,z+h+.051),(x+a*.642,z+h+.051),(x,z+h+.148)],
                                y-.074,.096,'Granite')


def shops(p,w,y,h,n,m,arches):
    pitch=w/n
    r=pitch*.367
    rise=min(.295*h,r)
    spring=.916*h-rise
    depth=.518 if arches else .004
    # Model the deep returns of the vaulted passage. The glazing and
    # doors stay on the inner wall and disappear behind the piers.
    p.block(0,y+depth+.072,h*.5,w,.147,h,m)
    for j in range(n):
        x=(j-(n-1)*.5)*pitch
        material=estate.choice(['Gallery','amber','honey','cool','curtain'])
        pane(p,x,y+depth-.009,.047,pitch*.837,h*.789,'Arcade shadow')
        for i in (-1,1):
            pane(p,x+i*.181*pitch,y+depth-.021,.123,.324*pitch,h*.629,material)
        if arches:
            pts=[(x+r*cos(pi-i*pi/8),spring+rise*sin(pi-i*pi/8)) for i in range(9)]
            polygon(p,pts+[(x+r,h+.016),(x-r,h+.016)],y,.263,m)
            archivolt(p,x,y-.036,spring,r,rise,.064,.112,'Travertine',8)
            p.block(x,y-.061,.946*h,.103,.089,.127,'Bianco')
            if j%2==0:
                p.vertical(x,y+.225,h-.174,h-.027,.018,'Railing',n=5)
                p.vertical(x,y+.225,h-.25,h-.169,.046,'Gaslight',.074,n=7)
        else:
            p.block(x,y-.017,h*.849,.773*pitch,.128,.054,'Railing')
    if arches:
        for j in range(n+1):
            width=pitch-2*r
            edge=j in (0,n)
            x=(j-n*.5)*pitch
            if edge:
                x+=.25*width if not j else -.25*width
                width*=.511
            p.block(x,y+.141,h*.5,width,.286,h+.013,m)
            p.block(x,y+.112,.127,width+.078,.412,.269,'Grigio')
            p.block(x,y+.11,spring,width+.112,.41,.081,'Bianco')
    p.block(0,y,h-.009,w+.177,.144,.097,'Travertine')


def rooftops(p,w,L,e,rise,m,detail):
    # Hipped pan-tile roofs. A warm ridge tile crowns each hip and
    # little paired chimney pots stand at different heights below it.
    a,b=w/2+.064,L/2+.082
    ridge=a-min(.759*b,.787*a)
    corners=[(-a,-b,e),(a,-b,e),(a,b,e),(-a,b,e),(-ridge,0,e+rise),(ridge,0,e+rise)]
    p.add(corners,[(0,1,5,4),(5,2,3,4),(1,2,5),(3,0,4)],m)
    p.block(0,0,e-.023,a*2,b*2,.044,'Roof shadow')
    for i,j in [(0,4),(1,5),(2,5),(3,4),(4,5)]:
        p.tube(corners[i],corners[j],.039,'Ridge cap',n=6)
    obstacles=[]
    for s in (-1,1):
        if detail:
            p.tube((-a,b*s,e),(a,b*s,e),.031,'Copper gutter',n=6)
        n=2 if w>7 else 1
        for j in range(n):
            x=(j-(n-1)*.5)*ridge*1.451+s*estate.uniform(-.24,.014)
            # Sink each cheek into the pitched roof. The cap meets
            # the tile at its uphill end and sheds water past the sill.
            y=s*b*.741
            z=e+.259*rise
            h=.317*rise
            p.block(x,s*b*.56,z+h*.5-.027,.47,.362*b,h+.054,'Travertine')
            p.block(x,y+.014*s,z+h*.5,.356,.034,.76*h,estate.choice(['smoke','amber','cool']))
            p.block(x,s*b*.56,z+h+.023,.566,.405*b,.049,'Lead roof')
            if detail:
                p.block(x,y+.037*s,z+h*.5,.026,.023,.82*h,'Travertine')
                p.block(x,y+.024*s,z+.021,.473,.116,.031,'Bianco')
            obstacles.append((x,s*b*.56,.518,.207*b+.213))
    for i in range(estate.randint(2,4)):
        x=estate.uniform(-.61,.61)*a
        y=estate.uniform(-.627,.638)*b
        height=estate.uniform(.137,.461)
        x=min((k for k in (x, *[j*.45 for j in range(-9,10)])
               if all(abs(k-u)>=dx or abs(y-v)>=dy for u,v,dx,dy in obstacles)),
              key=lambda k:abs(k-x))
        obstacles.append((x,y,.443,.411))
        top=e+rise*(1-abs(y/b)*.692)+height
        p.block(x,y,(e+top)*.5,.27,.241,top-e,'Rosso')
        p.block(x,y,top,.348,.328,.069,'Travertine')
        for j in (-1,1):
            p.block(x+.081*j,y,top+.099,.122,.152,.123,'Roof shadow')


estate=Random(6619)


def palazzo(u,v,w,L,h,rise,m,tile,deluxe):
    p=city_parts()
    shops_h=min(1.043,h*.337)
    floors=2 if h<3.004 else 3
    base=shops_h+.017
    size=(h-base)/floors
    p.block(0,0,(h+shops_h)/2,w,L,h-shops_h+.037,m)
    p.block(0,0,shops_h/2,w-1.064,L-1.022,shops_h,'Arcade shadow')
    for z,k,thick in [(shops_h,1,.097),(h-.079,.4,.121),(h,.93,.116)]:
        p.block(0,0,z,w+k*.176,L+k*.17,thick,'Travertine')
    rooftops(p,w,L,h+.059,rise,tile,deluxe)
    x,d,z=road(u,v,.046)
    p.draw('Palazzo • roof and cornice',x,d,z,angle-pi/2)
    for i in range(4):
        p=city_parts()
        width,y=(w,-L/2) if i%2==0 else (L,-w/2)
        n=round(width/.814)
        face=i in (0,1)
        shops(p,width,y,shops_h,n,m,face and deluxe)
        windows(p,width,y,base,size,floors,n,i!=2,face and deluxe)
        if face:
            for side in (-1,1):
                p.block(side*(width/2-.036),y-.046,(base+h)*.5,.143,.102,h-base,'Travertine')
        p.draw('Palazzo • porticoes',x,d,z,angle+(i-1)*pi/2)
    if deluxe:
        for v0 in (-w*.372,-w*.057,w*.277):
            lamp('Portico',xyz(*road(u-L/2+.157,v+v0,shops_h-.177)),8,.176,'ffb961')

aerials=Random(4125)


def skyline(section,x,d,z,w,L,h,s,a,rise,shed):
    p=city_parts()
    u=w*.5+.04*s
    v=L*.5+.044*s
    ridge=u-min(.86*v,.82*u) if shed=='hip' else u
    e=h+.008*s
    top=e+rise
    for side in (-1,1):
        p.tube((-u,v*side,e),(u,v*side,e),.028,'Copper gutter',n=4)
    if aerials.random()<.417:
        # A small roof light on the pitch opposite the dormers.
        i=aerials.choice([1,-1])
        roof_light(p,0,(v,e),(0,top),s,'Lead roof','cool' if i>0 else 'smoke')
    if aerials.random()<.247:
        r=.424*ridge
        mast=top+aerials.uniform(.484,.87)
        p.vertical(r,0,top-.138,mast,.017,'Charcoal',n=5)
        for y0 in (-.143,0,.143):
            p.block(r,y0,mast-.127,.453,.014,.017,'Wire')
        p.block(r,0,mast-.127,.027,.338,.022,'Railing')
    section.finish(p,x,d,z,a)

# The central streets are lined with long palazzi. Divide the outer
# blocks among two or three owners, with small rear yards and breaks
# for trees. The highest roofs stay to either side of Via Po.
blocks=Random(25767)
places={(1,0),(-1,0),(-1,1),(-1,3),(-2,4),(3,-1),(4,4),(-5,2),(2,6),(-5,7)}
frontages={(1,1),(1,2),(1,3),(1,4),(1,-1),(-1,2),(-1,4),(2,1),(2,0),(-2,1)}
for k in range(-8,9):
    if k==0:
        continue
    u=(6.12+(abs(k)-1)*6.951)*(1 if k>0 else -1)
    for j in range(-3,10):
        v=-1.641-13.221*j
        x,d,z=road(u,v)
        if (abs(x)>46+.159*min(0,d) or d< -127.6 or d>20.013
                or (k,j) in places):
            continue
        L=blocks.uniform(4.783,5.624)
        h=blocks.uniform(2.407,3.244)
        if k==1:
            L=5.901
        if (k,j) in frontages:
            specific={(1,1):(3.046,.702),(1,2):(3.361,.799),(-1,2):(2.732,.663),
                      (-1,4):(2.739,.647),(1,-1):(2.597,.576)}
            h,rise=specific.get((k,j),(h,h*.214))
            palazzo(u,v,11.244,L,h,rise,blocks.choice(walls),blocks.choice(tiles),k==1 and j in (1,2,3))
            continue
        if 14<d:
            h*=.734
        if -2<=k<=0 and 0<j<6:
            h*=.901
        n=blocks.choice([1,2,2,2,2,3]) if d> -63 else blocks.choice([1,2,2])
        if d>14 or k>3 and j%3==0:
            n=blocks.choice([2,3])
        reach=blocks.uniform(10.117,11.842)
        lots=[blocks.uniform(.721,1.438) for _ in range(n)]
        cursor=v-reach/2
        if k>1 and abs(k)<5 or k< -1 and j<6:
            h*=.883
        for q in range(n):
            f=reach*lots[q]/sum(lots)
            v0=cursor+f*.5
            cursor+=f
            x,d,z=road(u+blocks.uniform(-.188,.177),v0,-.023)
            level=h+blocks.uniform(-.521,.493)
            section=station if d>14 else avenues if d> -21 else courts
            w=f-blocks.uniform(.164,.276)
            roof=blocks.choice(tiles)
            if blocks.random()<.071:
                roof='Slate tiles'
            sideways=w<L or n==2 and blocks.random()<.436
            front,depth=(L,w) if sideways else (w,L)
            rotation=angle if sideways else angle-pi/2
            shed=blocks.choice(['hip','gable','gable','hip'])
            tint=blocks.choice(walls)
            rise=depth*blocks.uniform(.126,.198)
            floors=3 if level<2.727 else 4
            near=-132<d<14 and abs(x)<36
            section.house(x,d,z,front,depth,level,floors,tint,roof,rotation,style=shed,
                          rise=rise,bays=max(3,round(front/.862)),dormers=blocks.random()<.694,
                          chimneys=2 if n>1 else 4,trim='Travertine',roof_detail=near)
            if near:
                skyline(section,x,d,z,front,depth,level,level/floors,rotation,rise,shed)
for row in (-135.929,-140.738,-145.477):
    streetwall(courts,-22,22,row,.17,4.138,4.317,2.932,.371)

group('15  •  A Baroque square')
surface('Raw umber','5d3a29',.725,texture=('361f1d',(4,7,1),.012))
surface('Burnished bronze','976a3f',.413,.647,('56381f',(.531,.781,.522),.011))
surface('Cupola','737781',.489,.412,('363c48',(.731,1.412,1.23),.016))
surface('Lead seam','c7af88',.519,.393,('766453',(.689,.818,2.091),.013))
surface('Ivory stone','f9e3b9',.586,texture=('cead8b',(2.471,1.821,1.941),.011))
surface('Soft stucco','e3b486',.635,texture=('ae7554',(1.663,2.114,1.813),.012))
chapel=(-8.042,-16.104)
church_angle=angle+.329
church_origin=road(*chapel,.054)


def church(p,name,rot=0):
    ob=p.draw(name,*church_origin,church_angle+rot)
    ob.scale=(1.087,)*3
    return ob


def gilded_cross(p,x,y,z,h):
    p.vertical(x,y,z,z+h,.048*h,'Gilding',.033*h,n=7)
    p.block(x,y,z+.686*h,h*.611,.073*h,.078*h,'Gilding')
    lathe(p,x,y,[(z,.103*h),(z+.107*h,.159*h),(z+.236*h,.067*h)],'Burnished bronze',8)


def niche(p,x,y,z,w,h,m):
    rise=w*.461
    arch(p,x,y-.018,z,w,h,rise,'Arcade shadow')
    arch(p,x,y-.025,z+.038,w-.091,h-.079,rise-.033,m)
    archivolt(p,x,y-.086,z+h-rise,w*.5,rise,.076,.093,'Ivory stone',7)
    for s in (-1,1):
        p.block(x+s*(w*.5+.027),y-.039,z+(h-rise)*.5,.077,.091,h-rise,'Ivory stone')
    p.block(x,y-.058,z-.03,w+.219,.153,.083,'Bianco')
    p.block(x,y-.041,z+h*.471,.022,.032,h*.949,'Charcoal')
    p.block(x,y-.043,z+h-rise,w,.044,.033,'Charcoal')


# Crossing and stone entrance, set at an angle between the rows of
# palazzi and the tram line. Keep the drum and dome clear of the trees.
p=city_parts()
p.block(0,-.218,1.053,3.426,4.993,2.184,'Soft stucco')
p.block(0,0,1.099,4.362,2.475,2.288,'Piedmont')
p.block(0,-.213,1.959,3.552,5.132,.148,'Ivory stone')
p.block(0,.023,2.141,4.469,2.614,.136,'Travertine')
frieze(p,0,-.203,[(2.096,3.656,5.233),(2.782,1.327,4.276)],'Weathered tiles')
frieze(p,0,0,[(2.226,4.659,2.661),(2.821,3.547,.464)],'Venetian red')
p.block(0,-2.713,1.026,3.687,.446,2.166,'Piedmont')
p.block(0,-2.721,1.991,4.012,.573,.149,'Ivory stone')
p.block(0,-2.681,2.477,2.271,.447,.938,'Soft stucco')
p.block(0,-2.727,2.934,2.732,.571,.129,'Bianco')
for i in range(3):
    p.block(0,-3.141-i*.094,.146-i*.051,2.686,.629,.064,'Travertine')
for s in (-1,1):
    for x in (.536,.835,1.593):
        column(p,x*s,-3.02,.163,1.782,.083,'Ivory stone')
    for x in (.617,.931):
        column(p,x*s,-2.963,2.062,.823,.062,'Bianco')
    niche(p,s*1.221,-2.939,.47,.349,1.018,'Smoked glass')
    p.tube((1.731*s,-2.781,2.003),(1.023*s,-2.781,2.87),.088,'Ivory stone',n=6)
    p.tube((1.731*s,-2.855,2.157),(1.731*s,-3.009,2.157),.142,'Bianco',n=10)
niche(p,0,-2.955,.173,.652,1.403,'Raw umber')
niche(p,0,-2.907,2.139,.558,.576,'amber')
pediment(p,-3.112,1.57,1.131,.216,.329)
pediment(p,-3.092,2.961,2.757,.514,.388)
gilded_cross(p,0,-2.893,3.492,.346)
church(p,'Baroque church • entrance')
p=city_parts()
lathe(p,0,0,[(2.324,1.577),(2.677,1.648),(2.831,1.483),(4.228,1.483),
             (4.317,1.623),(4.441,1.623)],'Soft stucco',12,pi/12)
for z,r,h,m in [(2.764,1.67,.082,'Bianco'),(2.912,1.532,.054,'Granite'),
                (4.16,1.561,.078,'Travertine'),(4.387,1.682,.079,'Bianco')]:
    lathe(p,0,0,[(z,r),(z+h,r)],m,12,pi/12)
for i in range(12):
    a=pi*i/6
    q=city_parts()
    niche(q,0,-1.437,3.065,.339,.961,'Gallery' if i%3 else 'Glass')
    column(q,.392,-1.486,2.877,1.413,.077)
    church(q,'Baroque church • clerestory',a)
dome=[(4.46,1.557),(4.719,1.547),(4.984,1.483),(5.229,1.334),(5.444,1.152),
      (5.628,.926),(5.773,.663),(5.817,.458)]
lathe(p,0,0,dome,'Cupola',36)
for i in range(12):
    a=pi*(i+.5)/6
    for (z,r),(t,s) in zip(dome,dome[1:]):
        p.tube((r*cos(a),r*sin(a),z),(s*cos(a),s*sin(a),t),.041,'Lead seam',n=5)
lathe(p,0,0,[(5.783,.461),(5.844,.516),(5.961,.475)],'Ivory stone',16)
p.vertical(0,0,5.939,6.427,.254,'Gallery',n=12)
for i in range(8):
    a=pi*i/4
    column(p,.382*cos(a),.382*sin(a),5.957,.489,.049,'Granite')
lathe(p,0,0,[(6.441,.482),(6.503,.491),(6.541,.384)],'Ivory stone',16)
lathe(p,0,0,[(6.517,.386),(6.628,.378),(6.744,.297),(6.818,.151),(6.913,.081)],'Cupola',16)
gilded_cross(p,0,0,6.879,.492)
church(p,'Baroque church • lead dome')
for j in (1,-1):
    point=move(*church_origin[:2],church_angle,j*2.333,-3.719)
    aim=move(*church_origin[:2],church_angle,0,-2.746)
    lamp('Church porch',xyz(*point,.316),24,.618,'ffb771',xyz(*aim,1.862))
    point=move(*church_origin[:2],church_angle,j*2.834,-2.384)
    lamp('Cupola',xyz(*point,2.977),47,.482,'ffbe81',xyz(*church_origin[:2],4.002))


def belltower(u,v,size):
    p=city_parts()
    p.block(0,0,1.56,1.193,1.193,3.249,'Rosso')
    p.block(0,0,3.721,1.212,1.212,1.087,'Piedmont')
    for z in (2.718,3.273,4.184):
        cornice(p,z,1.433,.148)
    p.vertical(0,0,4.247,5.011,.376,'Burnished bronze',n=8)
    for j in (-1,1):
        for i in (-1,1):
            p.block(.517*i,.517*j,4.732,.189,.188,.867,'Travertine')
    cornice(p,5.124,1.451,.119)
    lathe(p,0,0,[(5.207,.937),(5.403,.612),(5.621,.412),(6.074,.171),(6.166,.133)],
          'Lead roof',8,pi/8)
    gilded_cross(p,0,0,6.138,.318)
    ob=p.draw('Belfry',*road(u,v),angle)
    ob.scale=(size,)*3
    for i in range(4):
        p=city_parts()
        for x in (-.263,.263):
            niche(p,x,-.601,2.112,.198,.51,'Gallery')
            p.block(x*2,-.614,1.357,.085,.106,2.729,'Travertine')
        archivolt(p,0,-.619,4.751,.438,.338,.113,.311,'Ivory stone',8)
        p.tube((0,-.603,3.763),(0,-.719,3.763),.411,'Railing',n=16)
        p.tube((0,-.717,3.763),(0,-.732,3.763),.347,'Lamps',n=16)
        for t in (.773,2.374):
            p.tube((0,-.741,3.763),(.263*cos(t),-.74,3.763+.263*sin(t)),.023,'Charcoal',n=5)
        ob=p.draw('Belfry • clock',*road(u,v),angle+i*pi/2)
        ob.scale=(size,)*3


# Second cupola and the slender campanile beyond the rooftops.
belltower(17.637,10.351,.881)
p=city_parts()
p.block(0,0,1.322,4.626,7.677,2.672,'Piedmont')
p.block(0,0,2.522,4.774,7.798,.181,'Travertine')
frieze(p,0,0,[(2.628,4.831,7.877),(3.282,.672,6.372)],'Sienna')
pediment(p,-3.951,2.683,4.826,.753,1.129)
for i in range(6):
    column(p,(i-2.5)*.743,-3.951,.022,2.621,.112)
    if i<5:
        niche(p,(i-2)*.743,-3.849,.166,.364,1.911,'Gallery')
p.draw('Basilica',*road(20.749,11.877,.037),angle)
avenues.lantern(*road(20.749,11.858,1.834),3.728,2.857,'Travertine','Lead roof',dome=True)

group('16  •  The trams')
surface('Torino green','2d6851',.361,.279,('124035',(1.431,.738,.691),.009))
surface('Torino cream','fde5ae',.384,.276,('e2b46c',(1.117,.772,.879),.007))
surface('Forest enamel','103d37',.388,.218,('082421',(2.113,1.127,1.078),.008))
surface('Tram glass','5e7773',.229,.577,('1a2933',(3,1,2),.003),.188)
surface('Tram lamp','fff1ae',.264,.394,glow=7.511)
surface('Brake lamp','e93416',.231,.327,glow=1.491)
surface('Insulator','a14a25',.61,.24)
cable=1.413


def tram(u,v,rotation):
    # A pair of green and cream articulated cars. Chamfered end windows,
    # a sprung pantograph and a shared bogie at the flexible joint.
    p=city_parts()
    r=.304
    half=.966
    joint=1.044

    def shell(y,rows,m):
        rings(p,[[(k*x,y+half*d*s,h) for x,d in
                 [(-.591,-1),(.591,-1),(1,-.899),(1,.899),
                  (.591,1),(-.591,1),(-1,.899),(-1,-.899)]]
                 for h,k,s in rows],m)

    p.block(0,0,.303,.432,4.014,.347,'Arcade shadow')
    for i in range(-2,3):
        p.block(0,.065*i,.471,.571,.041,.667,'Charcoal')
    for s in (-1,1):
        y=joint*s
        shell(y,[(.124,.286,.972),(.247,r,1),(.414,r,1)],'Torino green')
        shell(y,[(.404,.308,1.004),(.454,.307,1.005)],'Torino cream')
        shell(y,[(.452,.302,1),(.737,.293,.991)],'Tram glass')
        shell(y,[(.729,.304,1.002),(.792,.319,1.013)],'Torino cream')
        shell(y,[(.782,.326,1.015),(.842,.283,.967),(.861,.171,.951)],'Grigio')
        p.block(0,y,.881,.342,.743,.117,'Gneiss')
        for i in range(4):
            p.block(0,y+.14*(i-1.5),.951,.355,.042,.026,'Charcoal')
        for k in (-1,1):
            for j in range(8):
                t=y+(j-3.5)*.246
                p.block(k*.299,t,.594,.035,.033,.321,'Torino cream')
            p.block(k*.302,y,.669,.019,1.761,.026,'Forest enamel')
            p.block(k*.302,y,.277,.023,1.769,.021,'Torino cream')
            # Folding doors with brass frames.
            for j in (0,1):
                t=y+s*(.447+j*.161)
                p.block(k*.313,t,.437,.022,.154,.627,'Torino cream')
                p.block(k*.326,t,.593,.017,.119,.254,'Gallery')
                p.block(k*.326,t,.262,.017,.119,.207,'Torino green')
            p.block(k*.181,y+s*.964,.592,.034,.038,.332,'Torino cream')
            p.block(k*.119,y+s*.958,.669,.119,.021,.123,'Glass')
            p.tube((k*.148,y+s*.914,.253),(k*.148,y+s*.979,.253),.053,'Ivory stone',n=10)
            p.tube((k*.148,y+s*.971,.253),(k*.148,y+s*.993,.253),.041,
                   'Tram lamp' if s<0 else 'Brake lamp',n=10)
        p.block(0,y+s*.958,.598,.027,.041,.327,'Torino cream')
        p.block(0,y+s*.974,.177,.465,.073,.083,'Charcoal')
        p.block(0,y+s*.977,.752,.222,.049,.118,'Forest enamel')
        p.block(0,y+s*1.007,.753,.104,.019,.057,'Gaslight')
        p.block(0,y+s*.972,.341,.129,.019,.061,'Gilding')
    for y in (-1.691,-1.333,-.157,.157,1.333,1.691):
        p.tube((-.207,y,.117),(.207,y,.117),.044,'Charcoal',n=8)
        for side in (-1,1):
            p.tube((.113*side,y,.117),(.181*side,y,.117),.116,'Charcoal',n=12)
    for s in (-1,1):
        p.vertical(.152*s,-.394,.849,.966,.029,'Insulator',n=6)
        for j in (-1,1):
            p.tube((.149*s,-.399,.94),(.133*s,-.399+.321*j,1.139),.018,'Railing',n=5)
            p.tube((.133*s,-.399+.321*j,1.139),(.113*s,-.399,cable-.051),.016,'Railing',n=5)
    p.block(0,-.399,cable-.053,.497,.051,.021,'Wire')
    x,d,h=road(u,v,.049)
    p.draw('Articulated tram',x,d,h,angle+rotation)
    spot=move(x,d,angle+rotation,0,-2.141)
    aim=move(x,d,angle+rotation,0,-3.217)
    lamp('Tram headlight',xyz(*spot,.338),3,.159,'ffe09e',xyz(*aim,.043))


tram(.501,2.875,pi)
tram(-.501,-30.811,0)
tram(.501,-69.863,pi)
p=city_parts()
for s in (-1,1):
    p.tube((s*.501,-99.867,cable),(s*.501,20.468,cable),.007,'Wire',n=5)
for i in range(21):
    v=20.437-i*6.014
    for s in (-1,1):
        u=s*2.019
        p.vertical(u,v,.066,1.731,.034,'Charcoal',.027,n=6)
        p.vertical(u,v,.032,.274,.059,'Railing',.048,n=7)
        p.tube((u,v,1.674),(s*.501,v,1.437),.013,'Wire',n=5)
        p.tube((u,v,1.615),(s*1.552,v,1.492),.029,'Railing',n=5)
        p.vertical(s*.501,v,1.391,1.478,.039,'Insulator',n=6)
    p.tube((-2.027,v,1.435),(2.027,v,1.435),.012,'Wire',n=5)
p.draw('Via Po • contact lines',*avenue,0,angle)

group('17  •  The plane trees')
# Tall, coppiced planes along the avenue, fuller yellow-green trees
# in the side streets and narrow, dark cypresses beside the church.
wood=Random(50271)
twigs=Random(3704)
greens=['182e24','325237','527138','668431','8d9b32','aec143',
        '425c27','799732','9cbb4a','c5a838','d6752d','30604f','94a751']
crowns=Batch([foliage('Plane leaf '+str(j),m) for j,m in enumerate(greens)])
branches=city_parts()


def spray(bud,r,h,shade,fine):
    dark,body,sun=shade
    # Groups of broad, three-lobed leaves at the end of a drooping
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
        t=side*r*.286
        crowns.face([bud,mid-t,tip,mid+t],leaf)
        for k in range(4 if fine else 3):
            origin=base.lerp(tip,wood.uniform(.121,1.028))
            offset=wood.uniform(.142,.376)*(-1 if k%2 else 1)
            end=origin+(out*.253+side*offset+up*wood.uniform(-.23,.166))*r
            axis=(end-origin).cross(up).normalized()*r*wood.uniform(.086,.169)
            shoulder=origin.lerp(end,.632)+up*.041*r
            colour=wood.choice((leaf,body,sun) if u>-.163 else (dark,leaf))
            crowns.face([origin,shoulder-axis,end,shoulder+axis],colour)


def tree(x,d,z,h,spread=1,yellow=False):
    if 7.946<x<10.732 and 7.314<d<13.49:
        h=min(h,2.483)
    base=Vector((x,d,z-.071))
    fork=base+Vector((.021,-.008,.383))*h
    branches.tube(base,fork,.028*h,'Bark',.017*h,n=7)
    shade=wood.choice([(2,7,5),(6,4,9),(3,9,10)]) if yellow else wood.choice([
        (0,1,7),(0,6,4),(1,2,4),(6,3,8),(1,6,2),(0,11,12)])
    fine=-78<d<11 and abs(x)<26
    n=14 if fine else 10
    for j in range(n):
        a=j*2.399+wood.uniform(-.19,.211)
        level=(j+.5)/n
        w=spread*(.477+sin((level+.1)*pi)*.47)*wood.uniform(.145,.229)
        tip=base+Vector((.026+w*cos(a),-.008+w*sin(a),.459+.429*level))*h
        joint=fork.lerp(tip,.462)+up*.034*h
        if j%2==0 or fine:
            branches.tube(fork,joint,h*.012,'Bark',h*.007,n=5)
            branches.tube(joint,tip,h*.007,'Bark',h*.003,n=5)
        r=wood.uniform(.12,.167)*h
        spray(xyz(*tip),spread*r,r*1.077,shade,fine)
        if d< -62 and abs(x)<24:
            # A final spray of small leaves projects past each crown
            # nearest the eye. Curl their margins towards the pavement.
            for i in range(23):
                t=i*2.399+a
                side=xyz(-sin(t),cos(t),0)
                axis=xyz(cos(t),sin(t),twigs.uniform(-.886,.866))
                bud=xyz(*tip)+r*axis*.681
                end=bud+r*(axis*.472+up*twigs.uniform(-.229,.177))
                edge=side*r*twigs.uniform(.079,.164)
                heart=bud.lerp(end,.497)+up*.081*r
                crowns.face([bud,heart-edge,end,heart+edge],twigs.choice(shade))


def plane(u,v,h,spread=1,yellow=False,z=.044):
    tree(*road(u,v,z),h,spread,yellow)


def hedges(u,v,r):
    shade=wood.choice([(0,2,4),(6,3,7),(0,1,5),(0,1,7)])
    for i in range(5):
        a=2.399*i
        spray(xyz(*road(u+r*.411*cos(a),v+r*.411*sin(a),.053+r*(.313 if i else .711))),
              r*.673,r*.675,shade,True)


def leaves_flush():
    global branches
    branches.draw('Avenue of plane trees • branches',0,0,0)
    branches=city_parts()
    crowns.flush('Avenue of plane trees')['breeze']=.342


plant=Random(314408)
# Frame the two tram stops with paired trees. The tallest ones are
# at the far end. There is a short break outside each shelter.
for side in (-1,1):
    v=20.389
    while v> -100:
        v-=plant.uniform(1.579,2.627)
        u=side*plant.uniform(2.213,2.427)
        h=plant.uniform(1.968,2.581)
        if v>6.9:
            h+=.497
        if side<0:
            if -13.273<v< -4.274 or -42.672<v< -31.975:
                continue
            if -4.274<v<5:
                h*=1.171
            if -30<v< -16:
                h*=1.101
        elif -43<v<5:
            if -2.652<v<1.682 or -39<v< -32 or -23<v< -17:
                continue
            h*=.826
        plane(u,v,h,.875 if side>0 else 1.134,plant.random()<.242)
for u,v,h,r in [(-3.921,-5.424,3.147,1.21),(-6.419,-5.187,3.436,1.141),
                (-5.682,-1.272,4.074,1.038),(-4.183,1.839,3.316,1.127),
                (-7.117,2.379,3.741,1.132),(-8.961,-3.049,4.357,1.167),
                (-8.759,2.62,3.417,.775),(-8.599,-.179,3.119,.832),
                (-8.759,-5.681,3.656,.825),(-3.787,-10.076,2.314,1.079),
                (-5.717,-10.041,3.324,.911),(-7.771,-11.114,3.762,1.082),
                (-4.736,-15.378,2.211,1.071),(-4.671,-17.497,1.944,.916),
                (-4.932,-19.553,1.902,.921),(3.512,-4.714,2.812,1.047),
                (6.889,-4.886,1.731,.957),(8.962,-4.453,1.981,.867),
                (8.963,3.877,2.679,.931),(-3.686,-36.428,1.801,.877)]:
    plane(u,v,h,r,plant.random()<.251)
for v in (-11.269,-12.341,-13.474):
    plane(-5.699,v,3.117,.415)
leaves_flush()
for s in (-1,1):
    for j in range(7):
        u=s*(9.595+j*6.951)
        v=-124.7
        while v<33:
            v+=plant.uniform(1.811,4.917)
            x,d,z=road(u,v)
            if not -125<d<23.84 or abs(x)>43.5+.08*d:
                continue
            h=plant.uniform(2.462,4.812)
            if d>11:
                h*=.716
            if d< -59:
                h*=1.142
            if abs(u)<10:
                if s<0 and -21.719<v<3.906:
                    continue
                if s>0 and -6.761<v<5.39:
                    h*=.629
            tree(x,d,z,h,plant.uniform(.769,1.202),plant.random()<.171)
    leaves_flush()
# Cross streets and leafy pockets behind the skyline.
for j in range(-2,9):
    v=-8.252-j*13.221
    for s in (-1,1):
        u=4.424
        while u<53.71:
            u+=plant.uniform(1.667,3.851)
            x,d,z=road(u*s,v)
            if abs(x)>41+.131*min(d,0) or not -123<d<23:
                continue
            if u<10 and -21.616<v< -7:
                continue
            if s<0 and u<12 and -53<v< -32:
                continue
            h=plant.uniform(2.164,4.321)
            if d>7:
                h*=.828
            tree(x,d,z,h,plant.uniform(.884,1.204),plant.random()<.238)
for row in (21.696,26.798,33.128):
    x=-47
    while x<47:
        x+=plant.uniform(.831,2.124)
        d=row+plant.uniform(-1.423,1.108)
        h=plant.uniform(1.787,3.064) if row<28 else plant.uniform(1.231,2.127)
        tree(x,d,.012,h,plant.uniform(.919,1.211),plant.random()<.119)
leaves_flush()

group('18  •  The evening promenade')
# The old gaslights trace the tram line. High on the cinema, cooler
# floodlights rake up the grey stone while the galleries stay warm.
for u,v,h,a,b,c,power,r,tint in [
        (-31,-11,10,-17,-8,27,36,.927,'ffd098'),(-8,-33,6,-8,-19,25,41,.956,'ffd296'),
        (14,-31,11,8,-18,29,33,.917,'ffbe79'),(-28,11,11,-18,8,27,26,.889,'ffd087'),
        (1,-25,22,1,-19,33,13,.762,'ffcf8d'),(-32,-8,45,-13,-5,62,41,1.678,'bed8ff'),
        (-9,-33,43,-3,-14,61,29,1.615,'ffd7a6'),(14,-33,43,7,-14,63,33,1.661,'ffdb9e'),
        (-23,-1,76,-9,-3,66,21,1.328,'a8caff'),(2,-24,79,1,-9,69,29,1.546,'ffc992'),
        (-16,-7,73,-6,-5,89,18,.863,'ffdb89'),(6,-17,79,3,-5,92,26,.959,'ffdc89'),
        (-14,-6,97,-2,-3,112,18,.881,'ffdb8c'),(1,-14,97,2,-2,116,19,.841,'ffda98'),
        (4,-14,117,1,-2,135,23,.973,'f4e2c9'),(-13,0,117,-1,-1,136,26,1.121,'b5d9ff'),
        (-12,-4,139,-1,0,151,11,.877,'bcd6ff'),(2,-14,146,1,-1,154,22,.918,'ffcf9b')]:
    tower_light('Mole lights',(u,v,h),power,r,tint,(a,b,c))
for u,v,h,a,b,c,power in [(14.837,6.132,1.161,17.637,10.351,3.612,96),
                         (18.219,7.971,2.581,18.417,10.173,3.833,37),
                         (21.327,5.181,2.891,20.749,10.231,3.817,119),
                         (20.71,18.171,2.481,20.749,11.858,4.011,51)]:
    lamp('Basilica',xyz(*road(u,v,h)),power,1.174,'ffbb72',xyz(*road(a,b,c)))
p=city_parts()
for j in range(18):
    v=17.43-6.014*j
    for s in (-1,1):
        u=1.911*s
        if (j%2==1 and v< -52) or (s<0 and j==9):
            continue
        lathe(p,u,v,[(.041,.073),(.112,.081),(.159,.051),(.326,.036),
                     (1.116,.021),(1.176,.061)],'Railing',7)
        for y in (-1,1):
            p.tube((u,v,.896),(u,v+y*.193,1.171),.014,'Railing',n=4)
        p.block(u,v,1.168,.033,.477,.039,'Railing')
        for i in (-1,1):
            t=v+.209*i
            p.vertical(u,t,1.157,1.344,.052,'Gaslight',.081,n=6)
            p.vertical(u,t,1.337,1.401,.096,'Railing',.029,n=6)
        lamp('Avenue lantern',xyz(*road(u,v,1.251)),18,.211,'ffb86b')
p.draw('Cast-iron lamp posts',*avenue,0,angle)
for u,v in [(-3.979,-1.669),(-4.013,-4.911),(-3.597,-13.231),(-4.112,-18.779),
            (3.211,-2.442),(6.828,-4.541),(9.367,-2.461),(8.411,3.641),
            (-4.791,-34.117),(-7.812,-43.442),(-10.372,-52.416),(-12.622,-59.075)]:
    city_lamp(*road(u,v,.052),1.535,power=17,rot=angle)

group('19  •  Porticoes and public gardens')
surface('Canvas','f8e5b2',.823,texture=('d4af76',(8,3,4),.013))
surface('Aperitivo','c95236',.741,texture=('8f2e26',(8,3,4),.008))
surface('Wine','742f32',.764,texture=('462425',(7,3,3),.009))
surface('Hazel','895432',.627,texture=('51301f',(.473,5,4),.013))
p=city_parts()
p.vertical(2.869,-.744,.036,2.428,.026,'Railing',.016,n=8)
p.vertical(2.869,-.744,2.419,2.498,.044,'Gilding',.024,n=7)
p.vertical(2.869,-.744,.019,.231,.103,'Grigio',.051,n=8)
p.draw('Flagstaff',*avenue,0,angle)
tricolour('Italian colours',*road(2.869,-.744,2.373),1.108,
          ['12774a','f8f4d9','be2a2e'],.107,vertical=True)
# Lively groups at the stops, and others walking in the shade under
# the porticoes. Cars park beyond the clearance of both tram tracks.
for u,v,c in [(1.372,12.678,'7c2220'),(-1.377,8.1,'fff1ca'),(1.373,-1.755,'e7a52e'),
              (-1.423,-11.434,'862e27'),(1.399,-14.672,'fbedd5'),(-1.366,-19.372,'547369'),
              (1.453,-23.182,'8d3424'),(1.338,-29.064,'446981'),(-1.411,-38.287,'d4c18c'),
              (1.318,-45.639,'b04535'),(1.372,-62.258,'cdb384'),(-1.418,-57.681,'626779')]:
    saloon('Via Po • cars',*road(u,v,.027),.945,angle+(pi/2 if u>0 else -pi/2),c)
people=Random(446)
paths=[]
for side in (-1,1):
    for j in range(32):
        v=15-j*2.474+people.uniform(-.57,.67)
        if min(abs(v-(-8.252-k*13.221)) for k in range(-2,7))<.914:
            continue
        paths.append((*road(side*people.uniform(2.532,2.911),v,.058),people.choice((1,2,2,3))))
for u,v,count in [(3.873,1.481,2),(4.319,-3.171,2),(-3.369,-2.739,3),(-4.441,-10.813,2),
                  (-3.671,-15.771,2),(-4.179,-16.433,1),(-3.719,-35.875,3),(-3.083,-36.328,2)]:
    paths.append((*road(u,v,.056),count))
strollers('Porticoes • walkers',3318,paths,
          ['18354b','446434','8b2321','cf6538','dbab57','fff4dd','474458','b95661'],.364)


def parasol(u,v,r,cloth):
    p=city_parts()
    p.vertical(0,0,.021,.957,.023,'Hazel',n=5)
    p.vertical(0,0,.364,.413,.229,'Canvas',n=10)
    for i in range(10):
        a,b=i*pi/5,(i+1)*pi/5
        vs=[(0,0,1.019)]+[(k*r*cos(t),k*r*sin(t),h) for k,h in
                           [(.643,.914),(1,.828),(1,.751)] for t in (a,b)]
        p.add(vs,[(0,1,2),(1,3,4,2),(3,5,6,4)],'Canvas' if i%2 else cloth)
    for side in (-1,1):
        p.block(0,.316*side,.207,.193,.204,.071,'Hazel')
        p.block(0,.411*side,.308,.197,.043,.208,'Railing')
        for x in (-.068,.068):
            p.block(x,.316*side,.106,.023,.146,.163,'Railing')
    x,d,z=road(u,v,.059)
    p.draw('Café umbrellas',x,d,z,angle)
    lamp('Café lights',xyz(x,d,.761),2,.143,'ffaf65')


for i,(u,v) in enumerate([(-3.614,-13.933),(-3.886,-15.561),(-4.077,-17.013),
                          (-3.731,-39.321),(-4.264,-40.582),(-4.181,-42.133),
                          (-4.096,-43.544),(-3.553,-44.841)]):
    parasol(u,v,.664 if i>2 else .541,'Aperitivo' if i%3 else 'Canvas')


def shelter(side,v):
    p=city_parts()
    for s in (-1,1):
        p.vertical(.245*side,1.126*s,.031,.827,.024,'Forest enamel',n=6)
        p.tube((-.291*side,1.126*s,.786),(.261*side,1.126*s,.742),.024,'Forest enamel',n=6)
    p.block(0,0,.812,.773,2.748,.054,'Forest enamel')
    p.block(-.361*side,0,.793,.028,2.619,.046,'Gaslight')
    p.block(.272*side,.836,.421,.037,.552,.647,'Wine')
    p.block(.272*side,.836,.477,.056,.472,.416,'Canvas')
    p.block(.142*side,-.341,.246,.237,1.018,.057,'Hazel')
    for y in (-.773,.084):
        p.block(.142*side,y,.122,.117,.048,.227,'Forest enamel')
    p.draw('Tram shelter',*road(2.476*side,v,.056),angle)
    lamp('Stop',xyz(*road(2.245*side,v,.682)),4,.151,'ffd58b')


shelter(1,-.314)
shelter(-1,-35.842)
# Gardens tucked inside the residential blocks. The continuous strips
# of hedging are set back from the walks and clipped round the corners.
p=city_parts()
for u,v,w,L in [(-6.113,-41.304,5.749,11.662),(-13.071,-54.525,5.866,11.694),
                (26.973,-54.525,5.811,11.559),(-33.924,-28.083,5.716,11.638),
                (13.071,-80.967,5.947,11.841),(-33.924,-94.188,5.617,11.417)]:
    p.block(u,v,.033,w+.281,L+.311,.081,'Grey paving')
    p.block(u,v,.051,w,L,.069,'Gardens')
    p.block(u,v,.079,.793,L,.039,'Bands')
    p.block(u,v,.079,w,.771,.039,'Bands')
    for i in (-1,1):
        for j in (-1,1):
            x=u+i*1.839
            d=v+j*3.838
            h=1.811 if v> -50 and i>0 else plant.uniform(2.231,4.277)
            plane(x,d,h,plant.uniform(.941,1.143),plant.random()<.229,.071)
            for k in range(3):
                hedges(u+i*(1.117+k*.571),v+j*.941,.317)
            if v< -43:
                plane(x,v+j*2.113,h*.796,1.023,z=.074)
p.draw('Road bed',*avenue,0,angle)
leaves_flush()
