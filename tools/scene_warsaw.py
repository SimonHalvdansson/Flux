"""Warsaw. Summer light across Castle Square and the distant glass towers.

The Vistula escarpment, old streets and skyline share the same camera
coordinates. Small façades still have their own roofs and return walls.
Beyond the Old Town the view opens to the south-west: Marszałkowska and the
Palace of Culture in the middle, the Vistula and Praga on the left.
"""
from math import ceil, exp, hypot, radians
from random import Random
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from city_districts import District
from city_plots import Plots, prune
from hillside import TreeSpan, aim_camera, foliage, key, moments

blocks = Plots()
angle = 14.
distance = focus*1.12
sight = radians(angle)
aim_camera(xyz(0,-distance*cos(sight),3.75+distance*sin(sight)),angle,480)
import backdrop as bd


def point(x,d,rot,u,v):
    return x+u*cos(rot)-v*sin(rot), d+u*sin(rot)+v*cos(rot)


def panel(b,corners,tone):
    b.add(corners,[tuple(range(len(corners)))],tone)


def rect(b,x,y,z,w,h,tone):
    panel(b,[(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],tone)


def fill_light(name,where,target,size,power,tone='ffd095'):
    source = lamp(name,xyz(*where),power,size,tone,xyz(*target))
    for frame, phase in moments:
        dim = dict(night=1,dawn=.33,day=.015,evening=.119,dusk=.78)[phase]
        key(source.data,'energy',power*dim,frame)


surface('Castle rose','d8573c',.74,texture=('9c3326',(3.6,3.6,4.2),.005))
surface('Vasa red','cc4d35',.73,texture=('97332b',(3.1,3.1,3.7),.008))
surface('Warm limestone','f9e8cc',.71,texture=('d5b998',(5,5,4.7),.006))
surface('Dressed pier','d9bc9d',.71,texture=('a48c72',(5.7,5.7,6.3),.006))
surface('Gilt relief','ffcd56',.34,.62,glow=.37)
surface('Enamel','26292c',.39,.31)
surface('Zegar gold','ffc044',.29,.66,glow=.64)
surface('Portal shadow','332529',.77)
surface('Oak door','84462b',.55,texture=('452225',(13,17,1),.005))
surface('Turned copper','5e887c',.43,.47,('2a4646',(3.6,3.6,2.3),.007))
surface('Weathered green','8aaaa0',.45,.42,('4c7670',(4.8,6.3,6.1),.005))
surface('Copper seam','263b3c',.36,.39)
surface('Black rail','292728',.43,.51)
surface('Brick parapet','bc6347',.73,texture=('89442f',(6,7,3),.007))
surface('Mazovian tile','e46937',.63,texture=('a03c25',(4.7,6.4,5.2),.008))
surface('Gable tile','c14b2f',.65,texture=('84281c',(4.7,4.9,3.9),.006))
surface('Slate blue','5a677c',.47,.28,('414456',(4.4,4.7,4.6),.005))
# The long rows on either side of the square turn almost edge-on
# to the lens. Bake the ridges into the colour on those roofs.
street_tiles = {}
for finish, light, dark in [('Gable tile','c14b2f','84281c'),('Mazovian tile','e46937','a03c25'),
                            ('tile','bd5b36','853e29'),('redtile','d86639','a34029')]:
    street_tiles[finish] = city_pantiles('Piwna • '+finish,light,dark,rib=.118,course=.083)
surface('Flag white','fff8ed',.73)
surface('Flag red','dd0737',.69)
surface('Old silver','dfe2dc',.4,.43)

stone = 'Warm limestone'
copper = 'Turned copper'
gold = 'Gilt relief'
glasses = ('cool','cool','smoke','curtain','honey','amber','smoke','honey')


def sash(b,x,y,z,w,h,glass,*,frame=stone,detail=1,pediment=False):
    """A recessed casement, its stone surround, sill and optional pediment."""
    edge = w*.087
    rect(b,x,y-.006,z-edge,w+edge*2,h+edge*2,'Portal shadow')
    rect(b,x,y-.012,z,w,h,glass)
    if not detail:
        return
    rect(b,x,y-.021,z,w*.048,h,'earth')
    rect(b,x,y-.022,z+h*.598,w,w*.059,'earth')
    for side in (-1,1):
        u = x+side*(w+edge)*.5
        # Stop the jambs at the sill and lintel. The side faces of the three
        # stones would otherwise overlap when seen down the street.
        b.block(u,y-.022,z+h/2,edge,.044,h,frame)
    b.block(x,y-.019,z+h+.5*edge,w+edge*2,.051,edge,frame)
    b.block(x,y-.038,z-.628*edge,w+edge*3.2,.095,edge*1.257,frame)
    if detail>1:
        for a in (.281,.814):
            rect(b,x,y-.022,z+h*a,w,w*.027,'earth')
        if pediment:
            y -= .031
            b.block(x,y,z+h+edge*1.426,w*1.422,.094,.042,frame)
            polygon(b,[(x-w*.692,z+h+edge*1.704),(x+w*.692,z+h+edge*1.704),
                       (x,z+h+edge*1.704+w*.243)],y-.038,.049,frame)


def clay_roof(b,w,d,z,rise,tile,*,hip=0,detail=True):
    """Ridge along X. Lapped rows, rounded clay pans and a shaded fascia."""
    a, c = w/2, d/2
    crest = a-min(hip,.89*a)
    b.block(0,0,z-.018,w,d,.047,'earth')
    b.tube((-crest,0,z+rise),(crest,0,z+rise),.038,tile,n=7)
    for side in (-1,1):
        u = Vector((-a,side*c,z))
        v = Vector((a,side*c,z))
        p = Vector((crest,0,z+rise))
        q = Vector((-crest,0,z+rise))
        panel(b,[u,v,p,q] if side<0 else [q,p,v,u],tile)
        if hip:
            panel(b,[(a*side,-c*side,z),(a*side,c*side,z),(crest*side,0,z+rise)],tile)
        if not detail:
            continue
        n = max(6,round(w/.118))
        for i in range(1,n):
            k = i/n
            start,end = u.lerp(v,k),q.lerp(p,k)
            delta = Vector((.025,0,0))
            peak = up*.018
            b.add([start-delta,start+peak,start+delta,end-delta,end+peak,end+delta],
                  [(0,1,4,3),(1,2,5,4)] if side<0 else [(3,4,1,0),(4,5,2,1)],tile)
        if tile!='Slate blue':
            count = max(4,round(rise/.109))
            for j in range(1,count):
                t = j/count
                left,right = u.lerp(q,t),v.lerp(p,t)
                fall = up*.014
                b.add([left,right,right+fall,left+fall,u.lerp(q,t+.354/count),
                       v.lerp(p,t+.354/count)],[(0,1,2,3),(3,2,5,4)],tile)
        b.tube(u,v,.028,'Black rail',n=5)


def dormer(b,x,y,z,s,glass,tile):
    # Project through the slates with a full little gable, cheek and lintel.
    b.block(x,y,z,.371*s,.514*s,.361*s,'Dressed pier')
    b.block(x,y-.261*s,z,.383*s,.032*s,.354*s,stone)
    rect(b,x,y-.282*s,z-.128*s,.222*s,.273*s,glass)
    rect(b,x,y-.284*s,z-.128*s,.018*s,.273*s,'earth')
    vs = [(x+u*s,y+v*s,z+k*s) for v in (-.32,.262)
          for u,k in [(-.237,.158),(0,.313),(.237,.158)]]
    b.add(vs,[(0,1,4,3),(1,2,5,4)],tile)
    b.add(vs,[(0,2,1),(3,4,5)],stone)


def chimney(b,x,y,z,s=1):
    b.block(x,y,z-.236*s,.229*s,.247*s,.472*s,'Brick parapet')
    b.block(x,y,z-.019*s,.294*s,.298*s,.063*s,stone)
    for k in (-1,1):
        b.vertical(x+k*.055*s,y,z,z+.104*s,.047*s,'earth',n=6)


def cartouche(b,x,y,z,s):
    """A gilt frame, a crowned eagle and the red shield above the gate."""
    outline = [(-.319,.312),(-.292,-.129),(-.181,-.263),(0,-.381),
               (.181,-.263),(.292,-.129),(.319,.312)]
    for r,dy,tone in [(1,0,gold),(.86,.023,'Vasa red')]:
        polygon(b,[(x+u*r*s,z+v*r*s) for u,v in outline],y-dy,.038,tone)
    for side in (-1,1):
        wing = [(.01,.07),(.221,.178),(.197,.035),(.136,-.039),(.041,-.023)]
        polygon(b,[(x+u*s*side,z+v*s) for u,v in wing],y-.056,.022,'Old silver')
        b.tube((x+.026*s*side,y-.078,z-.104*s),(x+.139*s*side,y-.091,z-.148*s),
               .022*s,gold,n=5)
    lathe(b,x,y-.076,[(z-.217*s,.089*s),(z-.112*s,.044*s),(z+.019*s,.081*s),
                       (z+.139*s,.031*s),(z+.184*s,.046*s)],'Old silver',6,stretch=.62)
    b.block(x,y-.049,z+.353*s,.284*s,.067,.067*s,gold)
    for k in range(-1,2):
        b.vertical(x+k*.099*s,y-.049,z+.37*s,z+(.494-.029*abs(k))*s,
                   .042*s,gold,.026*s,6)


def arc_gate(b,x,y,z,w,h):
    r = .5*w
    spring = z+h-r
    arch(b,x,y-.014,z,w,h,r,'Portal shadow',16)
    for side in (-1,1):
        u = x+side*r*1.127
        b.block(u,y-.051,(z+spring)/2,.138*w,.127,spring-z,'Dressed pier')
        for j in range(4):
            b.block(u,y-.119,z+(j+.5)*(spring-z)/4,.192*w,.051,(spring-z)*.212,stone)
        b.block(u,y-.121,spring,.221*w,.214,.086*w,stone)
        for j in range(3):
            upper = z+(.122+j*.23)*(spring-z)
            rect(b,x+.319*w*side,y-.024,upper,.161*w,.196*(spring-z),'Oak door')
    archivolt(b,x,y-.119,spring,r,r,.138*w,.133,stone,14)
    for i in range(9):
        a = i*pi/9
        archivolt(b,x,y-.143,spring,r,r,.164*w,.033,'Dressed pier',2,a+.016,a+pi/9-.016)
    polygon(b,[(x-.062*w,z+h-.021*w),(x+.062*w,z+h-.021*w),
               (x+.097*w,z+h+.193*w),(x-.097*w,z+h+.193*w)],y-.169,.129,stone)
    arch(b,x,y-.02,z,.377*w,.687*h,.174*w,'honey',8)
    rect(b,x,y-.029,z,.043*w,.652*h,'earth')


def clock(b,z,r,detail):
    """A gilt chapter ring, raised Roman numerals and two cut metal hands."""
    tone = 'Zegar gold'
    n = 44 if detail else 16
    b.tube((0,.014,z),(0,-.034,z),r,'Enamel',n=n)
    for scale, width in ((.944,.078),(.706,.037),(.476,.044)):
        archivolt(b,0,-.068,z,r*scale,r*scale,r*width,.041,tone,n,0,2*pi)
    if detail:
        for j,label in enumerate(('XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI')):
            a = j*pi/6
            def mark(u,t,y=-.083):
                return r*(t*sin(a)+u*cos(a)),y,z+r*(t*cos(a)-u*sin(a))
            for k,letter in enumerate(label):
                x = (k-.5*(len(label)-1))*.108
                for side in ((0,) if letter=='I' else (-1,1)):
                    start = x-side*(.043 if letter=='X' else 0)
                    end = x+side*.044
                    panel(b,[mark(start-.022,.535),mark(start+.022,.535),
                             mark(end+.022,.689),mark(end-.022,.689)],tone)
            for k in (-1,0,1):
                u = .13*k
                panel(b,[mark(u-.021,.819),mark(u,.755),mark(u+.021,.819),mark(u,.911)],tone)
    for hour, reach in ((10.13,.492),(1.6,.763)):
        a = hour*pi/6
        profile = [(-.058,-.172),(.058,-.172),(.051,reach*.693),
                   (.107,reach*.713),(0,reach),(-.107,reach*.713),(-.051,reach*.693)]
        polygon(b,[(r*(u*cos(a)+v*sin(a)),z+r*(v*cos(a)-u*sin(a))) for u,v in profile],
                -.103,.023,tone)
    b.tube((0,-.133,z),(0,-.098,z),r*.095,gold,n=10)


def bell_cap(b,x,y,z,s,detail=True):
    # The foot of the copper dome flares over the stone cornice. At the
    # shoulder the profile reverses and pinches into a second small lantern.
    profile = [(0,1.09),(.061,1.086),(.109,.938),(.154,.787),(.218,.667),
               (.282,.731),(.356,.817),(.569,.87),(.821,.821),(1.041,.678),
               (1.249,.491),(1.495,.297),(1.694,.236),(1.736,.305)]
    lathe(b,x,y,[(z+s*h,s*r) for h,r in profile],copper,16,pi/16)
    for j in range(16 if detail else 8):
        a = (2*j+1)*pi/16 if detail else (2*j+1)*pi/8
        for (u,r),(v,t) in zip(profile[5:],profile[6:]):
            b.tube((x+r*s*cos(a),y+r*s*sin(a),z+u*s),(x+t*s*cos(a),y+t*s*sin(a),z+v*s),
                   .012*s,'Weathered green',n=4)
    for h, r in ((.183,.768),(1.718,.321),(1.842,.237),(2.18,.154)):
        b.vertical(x,y,z+h*s,z+(h+.049)*s,r*s,'Copper seam',n=12)
    lathe(b,x,y,[(z+h*s,r*s) for h,r in [
        (1.752,.291),(1.847,.162),(1.946,.104),(2.017,.184),(2.103,.208),
        (2.159,.139),(2.226,.092),(2.313,.047),(2.586,.018)]],copper,12)
    for h,r in [(2.317,.079),(2.611,.067)]:
        lathe(b,x,y,[(z+(h-r)*s,.016*s),(z+h*s,r*s),(z+(h+r)*s,.011*s)],gold,9)
    b.vertical(x,y,z+2.55*s,z+2.821*s,.014*s,gold,.006*s,6)
    if detail:
        polygon(b,[(x,y1) for y1 in (z+2.583*s,z+2.738*s)]+
                [(x-.223*s,z+2.694*s),(x-.129*s,z+2.621*s)],y,.024,gold)


def roof_lights(x,d,z,rot):
    for j in range(4):
        a = rot+j*pi/2
        b = city_parts()
        arch(b,0,-.016,.483,.391,.456,.147,'Enamel',10)
        archivolt(b,0,-.088,.797,.192,.157,.042,.16,gold,8)
        for side in (-1,1):
            b.block(side*.211,-.008,.642,.049,.146,.303,'Weathered green')
        b.block(0,-.016,.468,.49,.19,.076,'Copper seam')
        for i in range(3):
            rect(b,0,-.036,.543+i*.072,.357,.039,'Drip bronze')
        b.draw('Castle tower • copper dormer',*point(x,d,a,0,-.888),z,a)


surface('Drip bronze','aa895e',.53,.47)
castle_x, castle_d, castle_rot = 4.656,1.641,radians(-21.4)


def castle_tower():
    group('09  •  Wieża Zegarowa')
    b = city_parts()
    b.block(0,0,2.937,1.931,1.931,5.874,'Castle rose')
    for z,w,h,tone in [(.114,2.037,.224,'Dressed pier'),(1.527,2.033,.094,stone),
                       (2.851,2.011,.073,stone),(2.929,2.106,.082,'Dressed pier'),
                       (4.421,2.021,.099,'Dressed pier'),(4.50,2.222,.089,stone),
                       (5.83,2.046,.067,stone),(5.929,2.169,.116,'Dressed pier'),
                       (6.001,2.246,.084,stone)]:
        b.block(0,0,z,w,w,h,tone)
    for u in (-1,1):
        for v in (-1,1):
            for z,h in [(1.476,2.786),(3.701,1.421),(5.157,1.253)]:
                b.block(.922*u,.922*v,z,.108,.108,h,'Vasa red')
    bell_cap(b,0,0,6.036,1.056)
    b.draw('Royal Castle • clock tower',castle_x,castle_d,0,castle_rot)
    roof_lights(castle_x,castle_d,6.061,castle_rot)

    for j in range(4):
        a = castle_rot+j*pi/2
        x,d = point(castle_x,castle_d,a,0,-.966)
        f = city_parts()
        clock(f,5.283,.514,j<2)
        f.block(0,-.163,4.734,2.111,.037,.04,'Black rail')
        f.block(0,-.163,4.577,2.112,.037,.034,'Black rail')
        for i in range(-9,10):
            f.block(i*.116,-.163,4.642,.014,.023,.173,'Black rail')
        sash(f,0,0,3.089,.313,.476,'smoke',detail=2,pediment=True)
        if j==0:
            arc_gate(f,0,0,.051,.787,1.117)
            for sign in (-1,1):
                for i in range(7):
                    f.block(sign*.704,-.071,.119+.203*i,.421,.146,.187,stone)
                f.block(.691*sign,-.066,2.071,.183,.14,1.009,'Dressed pier')
                f.block(.691*sign,-.106,2.683,.248,.198,.182,stone)
            f.block(0,-.073,2.081,1.035,.163,.926,'Dressed pier')
            cartouche(f,0,-.211,2.092,1.027)
            cartouche(f,0,-.077,4.036,.511)
        else:
            for z in (.477,1.823):
                sash(f,0,0,z,.378,.509,'honey',detail=1)
        f.draw('Royal Castle • royal arms and clock',x,d,0,a)

    for u,level,power in [(-.021,1.8,21),(.311,5.18,38)]:
        fill_light('Castle wash',(*point(castle_x,castle_d,castle_rot,u,-2.842),level-.918),
                   (*point(castle_x,castle_d,castle_rot,0,-.921),level),1.28,power)
    fill_light('Copper cupola',(*point(castle_x,castle_d,castle_rot,-1.645,-2.45),7.112),
               (castle_x,castle_d,6.694),1.476,21,'ffb56c')


def castle_front():
    b, r = city_parts(), Random(476)
    w, depth = 14.671, 3.151
    b.block(0,0,1.433,w,depth,2.866,'Castle rose')
    for z,h,widen,tone in [(.089,.173,.043,'Dressed pier'),(2.788,.066,.083,stone),
                           (2.871,.085,.132,'Dressed pier'),(2.939,.052,.187,stone)]:
        b.block(0,0,z,w+widen,depth+widen,h,tone)
    clay_roof(b,w+.151,depth+.153,2.984,1.243,'Mazovian tile',hip=.281)
    for side in (-1,1):
        for i in range(7):
            x = side*(1.491+i*.895)
            for j in range(3):
                z,h = ((.269,.454),(1.06,.708),(2.131,.43))[j]
                sash(b,x,-depth/2,z,.358,h,r.choice(glasses),detail=2)
            if i in (1,3,5):
                dormer(b,x,-1.034,3.368,.823,r.choice(glasses),'Gable tile')
            if i in (1,4):
                chimney(b,x,.183,4.537,.971)
        for j in (2,5):
            x = side*(1.043+j*.895)
            b.vertical(x,-depth/2-.041,.137,2.961,.024,'Copper seam',n=6)
    blocks.reserve(*point(castle_x,castle_d,castle_rot,0,depth/2-.087),
                   w+.187,depth+.187,castle_rot,fixed=True)
    b.draw('Royal Castle • west wing',*point(castle_x,castle_d,castle_rot,0,depth/2-.087),0,castle_rot)
    for side in (-1,1):
        u = side*w/2
        b = city_parts()
        b.vertical(0,0,0,3.497,.467,'Castle rose',n=8)
        for z in (.166,2.817,3.391):
            b.vertical(0,0,z,z+.068,.514,stone,n=8)
        bell_cap(b,0,0,3.466,.51,False)
        for j in range(3):
            sash(b,0,-.469,.284+j*.927,.227,.417,r.choice(glasses))
        blocks.reserve(*point(castle_x,castle_d,castle_rot,u,.257),1.04,1.04,castle_rot,fixed=True)
        b.draw('Royal Castle • turret',*point(castle_x,castle_d,castle_rot,u,.257),0,
               castle_rot-pi/8)
        fill_light('West wing wash',(*point(castle_x,castle_d,castle_rot,u*.812,-2.462),.861),
                   (*point(castle_x,castle_d,castle_rot,u*.853,0),2.745),1.662,22.4)


def castle_court():
    # The polygon closes behind the entrance wing, around the inner court.
    corners = [(-6.253,2.613),(-6.008,8.824),(-.823,12.564),
               (6.632,8.442),(6.487,2.647)]
    r = Random(377)
    for (x,y),(u,v) in zip(corners,corners[1:]):
        b = city_parts()
        a = castle_rot+atan2(v-y,u-x)
        mid = point(castle_x,castle_d,castle_rot,(x+u)/2,(y+v)/2)
        width = hypot(u-x,v-y)+.719
        b.block(0,0,1.354,width,2.114,2.708,'Castle rose')
        b.block(0,0,2.692,width+.113,2.194,.12,stone)
        clay_roof(b,width+.112,2.245,2.787,.988,'Gable tile',hip=.69,detail=False)
        for k in range(7):
            cx = (k-3)*width/7
            for row in range(3):
                sash(b,cx,-1.061,.278+.82*row,.31,.487,r.choice(glasses))
                rect(b,cx,1.064,.278+.82*row,.31,.487,r.choice(glasses))
            if k in (1,3,5):
                chimney(b,cx,.145,3.926,.723)
        blocks.reserve(*mid,width+.113,2.245,a,fixed=True)
        b.draw('Royal Castle • grand courtyard',*mid,0,a)


def castle():
    castle_tower()
    castle_front()
    castle_court()


def banner(x,d,z,width,height):
    group('10  •  Biało-czerwona')
    rod(xyz(x,d,z),xyz(x,d,z+height),.015,'Old silver',.011,7)
    ball(xyz(x,d,z+height+.02),(.025,)*3,gold)
    def cloth(i,j):
        u,v = i/24,j/14
        wave = sin(8.47*u-.49*v)+.29*cos(u*12.3+v)
        return xyz(x+width*u*.94,d+width*u*wave*.181,
                   z+height-.061+width*((v-1)*.625-u*(.207+.058*wave)))
    cloth = grid_mesh('Flaga Polski',24,14,cloth,['Flag white','Flag red'])
    cloth['breeze'] = 1.
    for f in cloth.data.polygons:
        f.material_index = int(f.index%14 < 7)


surface('Strzegom granite','d6bfa7',.62,texture=('a48e7b',(9,13,8),.006))
surface('Red granite','cba991',.47,texture=('8c6d68',(12,6,12),.006))
surface('Cast bronze','514337',.48,.57,('282823',(12,10,12),.005))
surface('Bronze patina','6b7457',.47,.47,('293f38',(8,8,8),.007))
surface('Bronze edge','ad8a5c',.4,.49,glow=.038)
surface('Polished plaques','4b423c',.35,.62)
bronze = 'Cast bronze'
verde = 'Bronze patina'
edge = 'Bronze edge'
column_x, column_d = -5.373,-4.924


def royal_bronze():
    """Small cast figure with a coronet, a draped mantle and raised sabre."""
    b = city_parts()
    for sign in (-1,1):
        heel = (sign*.094,-.03*sign,.061)
        knee = (sign*.097,-.045-.027*sign,.314)
        b.tube(heel,knee,.046,bronze,.041,7)
        b.tube(knee,(sign*.077,0,.488),.054,bronze,.069,7)
        b.tube(heel,(sign*.116,-.149,.04),.044,bronze,.03,7)
        b.vertical(sign*.098,-.05,.283,.331,.055,edge,.048,7)
    # The mantle is gathered at the shoulders, widening freely behind
    # the bent knee and catching a narrow highlight along the hem.
    cape = []
    for z,r,drop in [(.114,.223,.115),(.211,.209,.057),(.446,.153,.038),
                     (.623,.142,.015),(.814,.173,.014),(.893,.083,.033)]:
        row = []
        for i in range(21):
            a = -.51+i*(pi+1.02)/20
            width = r*(1+.157*sin(i*2.356))
            row.append((width*cos(a)-.154*(1-z)**2,
                        width*sin(a)+.038+.143*(1-z)**2,z+drop*(.7*cos(a)+.16*cos(i))))
        cape.append(row)
    for j in range(5):
        for i in range(20):
            panel(b,[cape[j][i],cape[j][i+1],cape[j+1][i+1],cape[j+1][i]],
                  edge if j==0 else verde)
    lathe(b,0,-.009,[(.386,.151),(.44,.178),(.57,.112),(.718,.139),
                      (.799,.155),(.834,.114),(.872,.061)],bronze,12,stretch=.772)
    for z,r in [(.428,.179),(.55,.126),(.794,.148)]:
        b.vertical(0,-.009,z,z+.022,r,edge,n=10)
    b.tube((-.108,-.113,.794),(.109,-.119,.571),.019,edge,n=6)
    # Head, beard and crown.
    lathe(b,0,-.044,[(.816,.053),(.856,.084),(.946,.089),(.985,.059)],bronze,9)
    b.tube((0,-.099,.883),(0,-.138,.789),.052,bronze,.017,7)
    b.tube((0,-.099,.927),(-.015,-.152,.888),.024,bronze,.015,5)
    b.vertical(0,-.044,.948,.991,.092,edge,.104,9)
    for j in range(7):
        a = j*2*pi/7
        b.vertical(.083*cos(a),-.044+.083*sin(a),.982,1.041,.018,edge,.009,5)
    # Left hand rests against the cross. The right lifts the sabre clear
    # of the shoulder on the other side of the figure.
    for sign, hand in [(-1,(-.292,-.11,.794)), (1,(.238,-.16,.672))]:
        upper = (.133*sign,0,.767)
        elbow = (.216*sign,-.024,.625)
        b.tube(upper,elbow,.062,verde,.043,7)
        b.tube(elbow,hand,.041,bronze,.034,7)
        b.vertical(hand[0],hand[1],hand[2]-.036,hand[2]+.034,.046,edge,n=7)
    b.tube((-.264,-.11,.699),(-.318,-.11,.89),.022,bronze,n=6)
    b.tube((-.376,-.11,.89),(-.263,-.11,.852),.017,edge,n=5)
    polygon(b,[(-.331,.863),(-.294,.876),(-.427,1.172),(-.548,1.297),
               (-.458,1.161)],-.117,.021,'Old silver')
    b.tube((.153,-.16,.062),(.323,-.16,1.483),.038,bronze,n=4)
    b.tube((.065,-.16,1.169),(.503,-.16,1.116),.038,bronze,n=4)
    ob = b.draw('Sigismund • bronze sculpture',column_x,column_d,5.851,-.116)
    ob.scale = (1.083,)*3


def corinthian_cap(b,z):
    lathe(b,0,0,[(z,.231),(z+.034,.288),(z+.117,.263),(z+.218,.302),
                 (z+.318,.402),(z+.376,.399)],bronze,16)
    for row in (0,1):
        for j in range(12):
            a = pi*(j+.5*row)/6
            radial = Vector((cos(a),sin(a),0))
            side = Vector((-sin(a),cos(a),0))
            p = radial*(.258+.032*row)+up*(z+.038+.122*row)
            mid = p+radial*.049+up*.103
            tip = p+radial*.114+up*.126
            for sign in (-1,1):
                panel(b,[p,mid+side*.067*sign,tip,mid+radial*.041],verde)
            b.tube(p,tip,.012,edge,n=4)
    for j in range(4):
        a = (j+.5)*pi/2
        v = Vector((cos(a),sin(a),0))
        t = Vector((-sin(a),cos(a),0))
        p = v*.419+up*(z+.259)
        b.tube(p-t*.089,p+t*.089,.081,verde,n=8)
        b.tube(p-t*.094,p+t*.095,.046,edge,n=8)


def column():
    group('09  •  Kolumna Zygmunta')
    b = city_parts()
    s = 'Strzegom granite'
    # A circular apron surrounds the four square steps.
    b.vertical(0,0,.006,.073,1.749,s,n=48)
    for j in range(4):
        z = .062+j*.102
        w = 2.186-.281*j
        frieze(b,0,0,[(z,w,w),(z+.097,w,w),(z+.116,w-.039,w-.039)],s)
    frieze(b,0,0,[(.467,1.168,1.168),(.531,1.168,1.168),(.617,1.014,1.014),
                   (.668,.995,.995),(.725,.846,.846),(1.36,.846,.846),(1.44,1.,1.),
                   (1.527,1.094,1.094)],'Red granite')
    b.block(0,0,1.571,1.057,1.057,.093,s)
    lathe(b,0,0,[(1.605,.457),(1.694,.457),(1.729,.362),(1.77,.406),
                 (1.804,.405),(1.848,.327),(1.894,.312)],bronze,24)
    lathe(b,0,0,[(1.883,.243),(2.214,.239),(4.481,.193),(4.623,.192)],s,24)
    for z,r in ((1.863,.345),(1.921,.261),(4.548,.222),(4.614,.243)):
        b.vertical(0,0,z,z+.036,r,edge,n=20)
    corinthian_cap(b,4.644)
    b.block(0,0,5.029,.838,.838,.077,bronze)
    b.block(0,0,5.097,.749,.749,.062,s)
    b.vertical(0,0,5.118,5.238,.326,bronze,.274,12)
    b.draw('Sigismund • granite and acanthus',column_x,column_d,0,.187).scale = (1.197,1.197,1.119)
    for side in range(4):
        a = side*pi/2+.187
        b = city_parts()
        b.block(0,-.431,1.049,.629,.057,.577,edge)
        b.block(0,-.462,1.049,.571,.028,.531,'Polished plaques')
        for j in range(8):
            rect(b,0,-.481,.882+j*.048,.356+.107*sin(.76*j),.012,edge)
        for sign in (-1,1):
            b.vertical(sign*.374,-.43,.681,1.427,.038,bronze,n=7)
            b.vertical(sign*.389,-.408,1.436,1.651,.078,edge,.041,8)
        b.draw('Sigismund • plaques',column_x,column_d,0,a).scale = (1.197,1.197,1.119)

    b = city_parts()
    for j in range(14):
        def chain(t):
            a = (j+t)*2*pi/14
            return 1.944*cos(a),1.944*sin(a),.286-.449*t*(1-t)
        x,y,z = chain(0)
        lathe(b,x,y,[(.024,.109),(.08,.106),(.132,.081),(.317,.063),
                     (.351,.081),(.423,.029)],'Enamel',8)
        b.vertical(x,y,.417,.454,.042,edge,.014,6)
        for k in range(5):
            b.tube(chain(k/5),chain((k+1)/5),.01,'Black rail',n=4)
    b.draw('Castle Square • chains',column_x,column_d,0).scale = (1.197,1.197,1)
    royal_bronze()
    for z,w in ((1.65,6.4),(5.36,13.7),(6.681,19.7)):
        fill_light('Light on the monument',(column_x-.926,column_d-1.314,z-1.035),
                   (column_x,column_d,z),.874,w,'ffbd7a')


surface('Palace façade','f0d0a5',.72,texture=('b09478',(8,9,11),.006))
surface('Midtown stone','bc9474',.71)
surface('Steel glazing','6686a3',.36,.31,('35466a',(3.81,4.91,5.24),.003))
surface('Cobalt glass','365177',.21,.39,('2a3148',(4.4,5.6,5.2),.003))
surface('Roof beacon','ff6242',.48,glow=1.23)
surface('Office light','ffc888',.52,glow=.87)

# The castle stands on the edge of the escarpment. Behind the Old Town the ground
# drops to the Vistula on the left and more gently towards Śródmieście on the right.
town = bd.City('Śródmieście',1944,near=20.,far=114.,top=.411,level=-1.2,turn=.17,shrink=.32,
               storey=.54,pitch=.4,cell=(9.4,7.9),haze=(.05,.5),start=16.)
town.plots = blocks
# The Vistula sweeps past below the Old Town, then runs away towards the plain. It narrows with
# the distance at the bridges, where the change of width does not show.
wisla = [([(-46.,40.5),(-30.,40.6),(-18.,40.1),(-12.4,40.),(-9.2,40.6),(-6.6,42.3),(-5.1,44.9),(-4.6,48.),
           (-4.6,51.)],11.),
         ([(-4.6,51.),(-4.4,58.),(-5.2,66.)],6.8),
         ([(-5.2,66.),(-6.4,73.),(-9.,80.)],4.6),
         ([(-9.,80.),(-13.,87.),(-20.,92.5),(-32.,96.),(-46.,98.)],3.2)]


def escarpment(x,d):
    reach = 9.+13.*min(1.,max(0.,(x+8.)/12.))
    return town.base(d)+1.16*exp(-(max(0.,d-16.)/reach)**2)


town.ground = escarpment


def shore(x,d):
    """Distance from the water. Negative in the river."""
    found = 99.
    for way,width in wisla:
        for (a,b),(p,q) in zip(way,way[1:]):
            t = min(1.,max(0.,((x-a)*(p-a)+(d-b)*(q-b))/((p-a)**2+(q-b)**2)))
            found = min(found,hypot(x-a-t*(p-a),d-b-t*(q-b))-width/2)
    return found


def palace():
    """Stepped stone mass and a tall clock lantern on the Warsaw skyline."""
    b, r = city_parts(), Random(526)
    stonework = 'Palace façade'
    blocks_of_stone = [(0,0,0,.92,4.02),(0,0,.89,1.46,2.66),(0,0,1.43,3.08,1.24),
                       (0,0,3.05,3.36,1.08),(0,0,3.33,3.93,.72)]
    blocks_of_stone += [(i*1.03,j*1.03,.89,1.94,.67) for i in (-1,1) for j in (-1,1)]
    for u,v,bottom,z,w in blocks_of_stone:
        b.block(u,v,(z+bottom)*.5,w,w,z-bottom,stonework)
        b.block(u,v,z,w+.104,w+.097,.093,'Midtown stone')
        b.block(u,v,z+.041,w+.089,w+.084,.056,stone)
        n = round(w/.172)
        floors = max(1,round((z-bottom)/.229))
        for i in range(n):
            x = w*((i+.5)/n-.5)
            for k in range(floors):
                mid = bottom+(k+.49)*(z-bottom)/floors
                tone = r.choice(('Cobalt glass','Cobalt glass','Midtown stone','Steel glazing','Office light'))
                b.block(u+x,v-w/2-.008,mid,.088,.022,.129,tone)
                b.block(u+w/2+.008,v+x,mid,.019,.088,.129,tone)
            if 1.8<z<3.2:
                b.block(u+x-.069,v-w/2-.047,(z+bottom)*.5,.047,.11,z-bottom+.173,stonework)
                b.block(u+w/2+.047,v+x+.069,(z+bottom)*.5,.11,.047,z-bottom+.173,stonework)
        for i in (-1,1):
            for j in (-1,1):
                x,y = u+i*(w/2-.046), v+j*(w/2-.046)
                b.block(x,y,z+.118,.144,.147,.23,stonework)
                b.vertical(x,y,z+.228,z+.424,.088,'Midtown stone',.011,5)
    b.block(0,0,4.161,.583,.583,.444,stonework)
    for u,v in [(0,-1),(1,0)]:
        b.tube((.287*u,.287*v,4.166),(.319*u,.319*v,4.166),.181,'Midtown stone',n=12)
        b.tube((.319*u,.319*v,4.166),(.336*u,.336*v,4.166),.142,'opal',n=12)
    frieze(b,0,0,[(4.369,.671,.671),(4.458,.587,.587),(4.683,.289,.289)],'Midtown stone')
    lathe(b,0,0,[(4.663,.171),(4.794,.084),(4.889,.091),(5.298,.034),
                 (5.318,.06),(5.389,.047),(5.577,.016)],'Midtown stone',10)
    b.vertical(0,0,5.541,5.924,.012,'Old silver',n=5)
    b.vertical(0,0,5.914,5.954,.019,'Roof beacon',n=6)
    return b


def curtain(tone,lit=.36,**look):
    return bd.facade(tone,.17,.22,lit=lit,**dict(dict(pane=(.9,.8),frame='6f8394',glass=('3f5f7a','8fb2c9')),**look))


def slab(outline,h,w,l,wall,masts=()):
    """A tower from its front elevation: points in shares of w and h, counterclockwise."""
    b = city_parts()
    pts = [(u*w,t*h) for u,t in outline]
    b.face([(x,-l/2,z) for x,z in pts],wall)
    b.face([(x,l/2,z) for x,z in reversed(pts)],wall)
    for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1]):
        flat = z > 0 and abs(z-v) < .3*abs(x-u)
        b.face([(x,-l/2,z),(x,l/2,z),(u,l/2,v),(u,-l/2,v)],'6d7681' if flat else wall)
    for u,z0,z1,r in masts:
        b.vertical(u*w,0,z0*h,z1*h,r,'e4e6e6',.3*r,n=5)
        b.block(u*w,0,z1*h,*([.06]*3),'Roof beacon')
    return b


def zlota(h):
    """Złota 44. One corner is cut away along the curve of a sail."""
    curve = [(.44-.94*cos(a),.4+.6*sin(a)) for a in (pi/2*(1-i/9) for i in range(10))]
    return slab([(-.5,0),(.5,0),(.5,.94)]+curve,h,.27*h,.17*h,curtain('9db4c4'))


def warsaw_spire(h):
    """The waist narrows, and two glass horns stand up beside the roof."""
    side = [(.5-.105*sin(pi*min(1.,1.08*t)),t) for t in (i/10 for i in range(11))]
    top = [(.5*cos(a),.985-.15*sin(a)) for a in (pi*i/8 for i in range(1,8))]
    return slab([(-side[0][0],0)]+side+top+[(-u,t) for u,t in reversed(side[1:])],h,.31*h,.16*h,curtain('86a0b4'))


def varso(h):
    b = slab([(-.5,0),(.5,0),(.5,.655),(.12,.655),(.12,.735),(-.5,.735)],h,.165*h,.12*h,curtain('8fa9bd'),
             [(-.33,.73,1.,.055)])
    for u,t in ((-.5,.75),(.5,.67),(.12,.75)):
        b.block(u*.165*h,-.06*h,t*h/2,.05,.05,t*h,'e4e6e6')
    return b


def swietokrzyski(l,h):
    """One pylon on the Praga side holds the long river span in two fans of stays."""
    b = city_parts()
    road, x = .2*h, -.3*l
    b.block(0,0,road,l,.46,.05*h,'dfe3e4')
    b.block(0,0,road+.035*h,l,.36,.02*h,'6b6a6c')
    for y in (-.27,.27):
        b.tube((x,y,0),(x,.05*y,.7*h),.034*h,'dfe3e4',.03*h,n=6)
    b.vertical(x,0,.68*h,h,.036*h,'dfe3e4',.024*h,8)
    b.block(x,0,1.01*h,*([.05*h]*3),'Roof beacon')
    for k in range(1,10):
        for end in (-.49*l,.42*l):
            for y in (-.2,.2):
                b.tube((x,.1*y,h*(.66+.034*k)),(x+(end-x)*k/9,y,road),.0052*h,'f2efe8',n=3)
    for i in range(3):
        b.block(l*(.02+.17*i),0,.5*road,.13,.4,road,'b8b2a8')
    for i in range(13):
        b.block((i/12-.5)*.96*l,-.24,road+.07*h,.035,.035,.035,bd._spark('ffc27a',7.))
    return b


def national_stadium(w):
    """A red and white basket, a ring of leaning masts and the needle over the pitch."""
    b, n = city_parts(), 72
    l, h = .84*w, .235*w
    def oval(s,z):
        return [(s*w/2*cos(k*2*pi/n),s*l/2*sin(k*2*pi/n),z*h) for k in range(n)]
    rows = [oval(.9,0),oval(.94,.36),oval(.99,.7),oval(1.03,1.)]
    for j,(p,q) in enumerate(zip(rows,rows[1:])):
        for k in range(n):
            b.face([p[k],p[(k+1)%n],q[(k+1)%n],q[k]],'Flag red' if (k+3*j)%9 < 5 else 'Flag white')
    rings(b,[oval(1.03,1.),oval(.96,1.08),oval(.42,1.02)],'e8e4dc',False)
    rings(b,[oval(.42,1.),oval(.8,.72),oval(.55,.1)],'honey',False)
    b.face(oval(.55,.1),'6b8a4a')
    for k in range(0,n,3):
        a = k*2*pi/n
        x, y = w/2*cos(a), l/2*sin(a)
        b.tube((.98*x,.98*y,.5*h),(1.12*x,1.12*y,1.5*h),.008*w,'Old silver',.004*w,n=4)
        b.tube((1.12*x,1.12*y,1.5*h),(0,0,1.32*h),.0022*w,'Old silver',n=3)
    b.vertical(0,0,1.02*h,2.3*h,.009*w,'Old silver',.003*w,n=6)
    b.block(0,0,2.3*h,*([.018*w]*3),'Roof beacon')
    return b


def horizon():
    group('13  •  Śródmieście, Powiśle and Praga')
    r = Random(1596)
    for way,width in wisla:
        town.river(way,width,trees=False)
    # Lamp posts on the near bank would stand like dots before the water. None float on it either.
    light = town.spark
    def spark(x,d,height=1.):
        if shore(x,d) > (.9 if d < 39. else -.12):
            light(x,d,height)
    town.spark = spark
    town.avenue([(1.,17.),(1.9,30.),(2.6,42.),(3.,54.)],1.7)
    town.avenue([(7.,30.),(10.,46.),(14.,62.),(23.,84.),(36.,104.)],1.5)
    town.avenue([(-15.,52.),(-17.5,62.),(-23.,80.),(-30.,98.)],1.3)
    def skyline(name,u,top,parts,turn=0.,**look):
        x,d = town.spot(u,top)
        look.setdefault('haze',.72*town.air(d))
        return town.put(parts,x,d,turn,name=name,**look)
    skyline('Pałac Kultury i Nauki',1.05,.4275,palace(),-.19,flood=.4,haze=.14)
    town.reserve(*town.spot(1.05,.4325),4.6,3.4,-.19)
    skyline('Centrum LIM',-.8,.4255,bd.skyscraper(3.9,.74,.6,tone='56707f',pitch=.15,storey=.2,lit=.42),-.19)
    skyline('Oxford Tower',-1.5,.4245,bd.skyscraper(3.3,.6,.6,style='fins',tone='5b6470',pitch=.15,storey=.2),.2)
    skyline('Złota 44',5.8,.4245,zlota(4.5),-.24)
    skyline('Varso Tower',6.6,.4225,varso(6.1),.2)
    skyline('InterContinental',7.15,.4265,bd.skyscraper(3.5,.8,.62,style='stone',crown='notch',tone='c3bdb2',pitch=.15,storey=.2),.12)
    skyline('Rondo 1',7.72,.4265,slab([(-.5,0),(.5,0),(.5,.7),(.3,.79),(0,.83),(-.5,.85)],4.5,.95,.7,curtain('6f95a0'),[(-.4,.84,1.,.03)]),-.3)
    skyline('Warsaw Spire',8.6,.4225,warsaw_spire(5.),.25)
    skyline('Skyliner',10.6,.4225,bd.skyscraper(4.2,.95,.7,crown='notch',tone='7f9ab0',pitch=.16,storey=.22),-.2)
    skyline('Q22',11.4,.4265,slab([(-.5,0),(.5,0),(.5,.74),(.16,.86),(-.5,.7)],4.4,.95,.7,curtain('7793aa'),[(.16,.84,1.,.03)]),.3)
    skyline('Warsaw Trade Tower',12.7,.422,bd.skyscraper(4.4,.9,.8,crown='mast',tone='6f8ba1',pitch=.16,storey=.22),-.1)
    skyline('Warsaw Hub',13.9,.4215,bd.skyscraper(3.1,.8,.7,tone='8da3b1',pitch=.16,storey=.22),.2)
    skyline('Warsaw Hub',14.8,.422,bd.skyscraper(3.1,.8,.7,tone='8da3b1',pitch=.16,storey=.22),.2)
    skyline('Błękitny Wieżowiec',10.9,.4335,bd.skyscraper(2.6,1.,.8,tone='4f7ba6',pitch=.17,storey=.24),.15)
    skyline('Świętej Trójcy',2.3,.4385,bd.domed(2.7,1.7,wall='cream',wings=1.1,drum=.24),-.2,flood=.35)
    skyline('Święty Krzyż',.1,.4365,bd.church(3.,2,wall='stone',roof='tile',head='helm',nave=.9),.5,flood=.4)
    skyline('Wszystkich Świętych',8.4,.4335,bd.church(2.9,2,wall='cream',roof='slate',head='tent',nave=.9),-.5,flood=.35)
    # Praga lies on the far bank, with the stadium in the bend of the river.
    skyline('Stadion Narodowy',-7.9,.4335,national_stadium(4.8),0.,flood=.5,haze=.16)
    town.reserve(-11.4,50.6,7.8,9.8)
    town.put(swietokrzyski(9.6,3.1),-5.1,51.5,-.04,name='Most Świętokrzyski',sink=.3,flood=.3,haze=.12)
    town.put(bd.bridge(7.6,.8,'arch',spans=4,tone='6f7d88',deck=.5),-5.2,66.2,.06,name='Most Poniatowskiego',sink=.2,haze=.26)
    town.put(bd.bridge(6.4,1.5,'stayed',spans=2,tone='ddd8d0',deck=.2),-8.9,79.5,.3,name='Most Siekierkowski',sink=.2,haze=.34)
    for u,top,turn,kind in ((-6.3,.4505,.12,'ferry'),(-1.9,.4535,-.4,'ferry'),(-2.6,.4335,1.2,'tug')):
        x,d = town.spot(u,top)
        b = bd.ship(1.7,kind,hull='7c3a34',tone='f4efe6')
        bd.put(b,'Statek na Wiśle',x,d,town.base(d)-.45*town.size(d),turn,haze=.1,sky=.05)
    skyline('Święty Florian',-15.3,.4395,bd.church(3.7,2,wall='redbrick',roof='slate',cap='slate',head='needle',nave=.8),.45,flood=.35)
    skyline('Maria Magdalena',-10.9,.4405,bd.domed(2.5,1.5,wall='cream',cap='bronze',turrets=4,wings=1.,portico=False),.3,flood=.35)
    for u,top,h in ((-3.7,.4135,2.5),(-3.35,.4132,2.7),(-3.,.413,2.4)):
        skyline('Siekierki',u,top,bd.chimney(h,steam=1.6),haze=.44)
    skyline('Kawęczyn',-17.6,.4155,bd.chimney(4.2,steam=1.2),haze=.4)
    # Lawns and low bushes on the slope below the Old Town leave the view of the water open.
    town.reserve(-23.4,25.5,48.,18.)
    town.reserve(-1.6,39.,5.4,9.)
    for _ in range(170):
        x, d = r.uniform(-34.,1.), r.uniform(17.5,40.)
        if shore(x,d) > 1.3:
            town.tree(x,d,r.uniform(.3,.52) if d < 22. else r.uniform(.16,.3))
    def kinds(x,d):
        near = shore(x,d)
        if x < 1.2 and d < 44.5:
            return 'park'
        if d > 90.:
            return r.choice(('copse','copse','villas','field','estate'))
        if d > 46. and x < -6.:
            if near < 3.2:
                return 'park'
            return r.choice(('quarter','quarter','quarter','park') if d < 62. else ('estate','villas','quarter','copse'))
        if d < 26.:
            return 'old'
        if 5. < x < 15. and 34. < d < 43.:
            return 'park'
        return r.choice(('quarter','quarter','quarter','quarter','square','estate') if d < 70. else
                        ('estate','quarter','villas','park','quarter'))
    town.fill(kinds=kinds,where=lambda x,d: d > 16.4,leafy=.8,lamps=8,floors=None,
              walls=('ecdcc0','e2c19a','d9b196','f0e8d8','c9b7a0','c3c2ba','d99f82'),
              roofs=('a9543b','8f4b3a','94604c','74686a','7e5a4e'),slabs=(4,5,6,7))
    # Banks beside the joint of the first two reaches, where the river narrows.
    b, lawn = city_parts(), bd._matter('7b8c55',town.haze,town.sky,shade=.7,grain=.9)
    for low,high in ((-10.7,-8.4),(-.9,1.6)):
        rows = [[(x,d,town.base(d)-.07) for x in (low,high)] for d in (50.6,52.5,54.5,57.)]
        for (p,q),(s,t) in zip(rows,rows[1:]):
            b.face([p,q,t,s],lawn)
    b.draw('Praga and Powiśle • banks',0,0,0)
    town.stats()
    # No hills: two lines of forest close the Mazovian plain.
    bd.hills('Puszcza Kampinoska',[(-34,.4),(-24,.5),(-15,.34),(-7,.46),(1,.36),(8,.5),(16,.4),(24,.52),(34,.42)],
             d=186.,foot=.4085,haze=.62,sky=.16,seed=8)
    bd.hills('Las Kabacki',[(-34,.3),(-26,.36),(-18,.2),(-11,.33),(-3,.22),(4,.34),(11,.24),(19,.36),(26,.26),(34,.34)],
             d=160.,foot=.4108,haze=.48,sky=.08,seed=5)


surface('Honey stucco','f0aa3c',.75,texture=('b3732e',(4,4,4.2),.006))
surface('Shell pink','e88d71',.75,texture=('b56250',(4,4,4.2),.006))
surface('Buttermilk','f8db94',.78,texture=('c5944b',(4,4,4.2),.006))
surface('Pale malachite','87a99e',.69,texture=('486c6e',(4,4,4.2),.006))
surface('Mineral blue','7d96a8',.74,texture=('52657a',(4,4,4.2),.006))
surface('Cinnamon','ae5b43',.75,texture=('854135',(4,4,4.2),.006))
surface('Alabaster','f9ead7',.74,texture=('d8b999',(4,4,4.2),.006))
surface('Baltic brick','ae422d',.75,texture=('75281e',(5,5,4.2),.009))
city_bond(material('Baltic brick'))


def shop(b,x,z,w,h,glass,door=False):
    r = .448*w
    top = z+h-.229*w
    arch(b,x,-.012,z,w,h,.229*w,'Portal shadow')
    arch(b,x,-.023,z,.84*w,h-.044,.202*w,glass)
    archivolt(b,x,-.081,top,r,.226*w,.079*w,.091,stone,8)
    for side in (-1,1):
        b.block(x+side*w*.492,-.044,(top+z)/2,.076*w,.106,top-z,stone)
        b.block(x+side*w*.492,-.064,top,.154*w,.129,.074,stone)
        rect(b,x+side*w*.229,-.034,z,.023,h*.737,'earth')
    rect(b,x,-.033,z,.033,h-.021,'earth')
    rect(b,x,-.039,top-.077,w-.063,.052,'earth')
    if door:
        rect(b,x,-.049,z,.729*w,h*.331,'Oak door')
        b.block(x,-.143,z+.048,w,.292,.099,'Dressed pier')


def gable(b,width,depth,h,rise,tile,wall,style):
    half = width*.5
    a = half+.036
    z = h+rise
    b.add([(u,y,v) for y in (0,depth) for u,v in ((-half,h),(half,h),(0,z))],
          [(0,1,2),(5,4,3)],wall)
    for side in (-1,1):
        vs = [(side*a,0,h),(side*a,depth,h),(0,depth,z),(0,0,z)]
        panel(b,vs if side>0 else vs[::-1],tile)
        for i in range(1,round(depth/.146)):
            y = depth*i/round(depth/.146)
            b.tube((side*a,y,h),(0,y,z),.011,tile,n=4)
        b.tube((side*a,-.058,h),(0,-.058,z+.028),.036,stone,n=5)
    if style=='step':
        for i in range(5):
            w = width*(1-i*.217)
            b.block(0,.017,h+rise*(i+.5)/5,w,.114,rise/5,wall)
            b.block(0,-.01,h+rise*(i+1)/5,w+.067,.187,.041,stone)
    if style=='baroque':
        for i in range(5):
            w = width*(1-i*.139)
            b.block(0,.017,h+rise*(i+.5)/6,w,.117,rise/6,wall)
            b.block(0,-.01,h+rise*(i+1)/6,w+.065,.152,.039,stone)
        polygon(b,[(-.303*width,h+rise*.846),(.303*width,h+rise*.846),
                   (0,z+.176)],-.089,.167,stone)
        for sign in (-1,1):
            for j in range(2):
                u = sign*width*(.437-.131*j)
                height = h+rise*(.23+j*.345)
                b.tube((u,.027,height),(u,-.089,height),.108,stone,n=9)
                b.tube((u,-.091,height),(u,-.117,height),.067,wall,n=9)
        b.vertical(0,0,z+.111,z+.319,.051,gold,.013,6)
    sash(b,0,-.066,h+.098,.294*width,.426*rise,'cool',pediment=style=='front')


def townhouse(x,d,w,depth,h,rot,wall,tile,bays,floors,style,seed,adorn=False):
    b, r = city_parts(), Random(seed)
    step, s = w/bays,h/floors
    b.block(0,depth/2,h/2,w,depth,h,wall)
    # Run the foundation under the paving and into the lower side lanes.
    blocks.reserve(*point(x,d,rot,0,depth/2-.08),w+.102,depth+.34,rot,fixed=True)
    b.block(0,depth/2,.056,w+.044,depth+.041,.251,'Dressed pier')
    for z,ht,widen,tone in [(h-.111,.069,.047,'Dressed pier'),(h-.035,.074,.094,stone),
                            (s+.018,.051,.044,stone)]:
        b.block(0,depth/2,z,w+widen,depth+widen,ht,tone)
    for j in range(1,floors):
        for i in range(bays):
            u = (i-(bays-1)/2)*step
            a = min(step*.516,s*.509)
            height = s*(.644 if j==1 else .574)
            sash(b,u,0,(j+.188)*s,a,height,r.choice(glasses),detail=2,pediment=j==1 and adorn)
            if adorn and j>1:
                # Sgraffito diamonds and scrolls between the stone surrounds.
                z = (j+.013)*s
                for side in (-1,1):
                    v = u+side*.259*a
                    polygon(b,[(v-.081,z),(v,z-.054),(v+.081,z),(v,z+.054)],
                            -.027,.023,stone)
            if j==1 and i==bays//2 and style=='baroque':
                b.block(u,-.122,s*1.156,step*.912,.253,.054,'Dressed pier')
                b.block(u,-.238,s*1.436,step*.892,.027,.031,'Black rail')
                for k in range(-3,4):
                    b.vertical(u+step*.141*k,-.238,s*1.167,s*1.444,.011,'Black rail',n=4)
    for i in range(bays):
        u = (i-(bays-1)/2)*step
        shop(b,u,.045,step*.769,s*.812,r.choice(('amber','honey','curtain')),i==0)
    for side in (-1,1):
        b.vertical(side*(w/2-.069),-.054,.107,h,.023,'Copper seam',n=6)
        for j in range(floors):
            b.block(side*(w/2-.079),-.049,s*(j+.221),.069,.067,.072,'Drip bronze')
    if style in ('baroque','front','step'):
        gable(b,w,depth,h,min(w*.496,s*1.57),tile,wall,style)
    else:
        rise = .409*depth
        roof = city_parts()
        clay_roof(roof,w+.038,depth+.159,h+.012,rise,street_tiles.get(tile,tile),
                  hip=.498 if style=='hip' else 0,detail=tile not in street_tiles)
        roof.draw('Piwna • tile ridges',*point(x,d,rot,0,depth/2),0,rot)
        for side in (-1,1):
            u = w*side/2
            panel(b,[(u,0,h),(u,depth,h),(u,depth/2,h+rise)],wall)
        count = max(1,bays-1)
        for j in range(count):
            u = w*((j+.5)/count-.5)*.832
            dormer(b,u,.266*depth,h+.417*rise,min(.923,s),r.choice(glasses),tile)
        chimney(b,w*r.choice((.32,-.31)),.527*depth,h+rise+.389,s*1.186)
    b.draw('Piwna • tenements',x,d,0,rot)
    if abs(rot)>.641:
        # The open ends facing the square have their own set of windows.
        side = -1 if rot>0 else 1
        end = city_parts()
        for i in range(3):
            u = depth*(i-1)*.302
            for j in range(floors):
                sash(end,u,0,(j+.22)*s,min(.395*s,.183*depth),.512*s,r.choice(glasses))
        if style=='ridge':
            sash(end,0,0,h+.141,.218*depth,.156*depth,'smoke')
        end.draw('Piwna • end gables',*point(x,d,rot,side*w/2,depth/2),0,rot+side*pi/2)


def old_town():
    group('10  •  Piwna and Świętojańska')
    x,d = -3.812,7.278
    for i,(width,eave,turn,wall,tile,bays,n,roof) in enumerate([
            (1.867,2.379,16.2,'Shell pink','Gable tile',3,3,'ridge'),
            (2.284,2.742,16.4,'Buttermilk','Mazovian tile',3,3,'ridge'),
            (2.166,3.215,17.6,'Honey stucco','Slate blue',3,4,'ridge'),
            (2.369,3.183,17.4,'Cinnamon','Gable tile',3,4,'baroque'),
            (2.521,3.326,15.1,'Mineral blue','Mazovian tile',4,4,'ridge'),
            (2.167,3.024,15.4,'Alabaster','Slate blue',3,3,'front'),
            (2.317,3.225,16.6,'Honey stucco','Mazovian tile',3,4,'ridge'),
            (2.788,3.126,17.1,'Shell pink','Gable tile',4,4,'ridge'),
            (2.036,2.757,19.2,'Pale malachite','Slate blue',3,3,'baroque')]):
        a = radians(turn)
        mid = point(x,d,a,-width/2,0)
        townhouse(*mid,width-.067,2.124,eave,a,wall,tile,bays,n,roof,817+i,i not in (0,2,7))
        x,d = point(x,d,a,-width-(.143 if i==3 else .064),0)


def cathedral():
    """Brick step-gable of St John's archcathedral above the older roofs."""
    group('11  •  St John’s')
    x,d,rot = -14.107,11.234,.329
    b = city_parts()
    red = 'Baltic brick'
    b.block(0,3.44,1.751,3.457,6.886,3.502,red)
    for side in (-1,1):
        panel(b,[(side*1.742,0,3.512),(side*1.742,6.93,3.512),
                 (0,6.93,5.041),(0,0,5.341)],'Slate blue')
        for i in range(24):
            y = 6.93*(i+.5)/24
            b.tube((side*1.742,y,3.518),(0,y,5.345-.3*y/6.93),.016,'Copper seam',n=4)
        for j in range(6):
            b.block(side*1.744,(j+.5)*1.129,1.483,.193,.219,3.049,red)
    for j in range(7):
        w = 3.639-j*.493
        b.block(0,-.037,3.582+.318*j,w,.147,.323,red)
        b.block(0,-.044,3.728+.318*j,w+.057,.202,.044,'Dressed pier')
    for j in range(-6,7):
        z = 5.661-.31*abs(j)
        u = j*.25
        b.block(u,-.113,(z+2.214)/2,.059,.166,z-2.214,'Brick parapet')
        if j:
            rect(b,u-.119*abs(j)/j,-.116,2.216,.118,z-2.446,'Vasa red')
    for j in (-1,0,1):
        arch(b,j*.32,-.213,1.37,.293,2.378-.216*abs(j),.397,'Enamel')
    b.block(0,-.239,1.316,1.287,.19,.128,stone)
    b.vertical(0,-.144,5.691,6.168,.022,gold,n=5)
    b.tube((-.143,-.144,5.976),(.143,-.144,5.976),.021,gold,n=5)
    blocks.reserve(*point(x,d,rot,0,3.33),3.73,7.26,rot,fixed=True)
    b.draw('St John’s • brick gable',x,d,0,rot).scale = (1,1,.896)


walls = ('Cinnamon','Shell pink','Honey stucco','Buttermilk','Pale malachite',
         'cream','white','rose','Mineral blue','Alabaster','terracotta')
tiles = ('Mazovian tile','Gable tile','tile','redtile','Slate blue','tile')


def infill(row,x,d,z,w,depth,h,floors,wall,roof,rot,**features):
    # The stone eaves on diverging streets need a little room behind
    # their neighbours. Keep the centre line and number of window bays.
    for scale in (1.,.96,.89,.81,.72):
        if blocks.reserve(x,d,w*scale+.121,depth*scale+.121,rot):
            floor = min(z,-.04)
            row.house(x,d,floor,w*scale,depth*scale,h+z-floor,floors,wall,roof,rot,**features)
            return


def back_lanes():
    group('12  •  Old Town, the back lanes')
    street = District('Warsaw terraces',908,.087)
    r = street.rng
    x = -39.
    while x<39:
        w = r.uniform(1.938,3.474)
        mid = x+w*.5
        x += w+r.uniform(.117,.706)
        if -17.6<mid<-11.2 or -1.434<mid<15.75:
            continue
        turn = .184*cos(x*.717+8.52)+r.uniform(-.126,.126)
        d = 12.+r.uniform(-.471,.548)
        floors = r.choice((2,3,3,4))
        # The low roofs behind the monument leave a clean silhouette for
        # the upraised sword and cross.
        h = (floors*.473+.624)*(1-.549*exp(-.274*(mid+6.137)**2))
        infill(street,mid,d,-.148,w,r.uniform(1.577,2.294),h,floors,r.choice(walls),r.choice(tiles),turn,
               style=r.choice(('gable','hip','hip','front')),rise=r.uniform(.463,.914),
               chimneys=1,dormers=r.random()<.538,bays=r.randint(2,4))


surface('Rose cobbles','d6c1b0',.79,texture=('947d72',(17,17,13),.008))
surface('Joint sand','9b887f',.85,texture=('6d5852',(12,12,12),.008))
surface('Granite edging','a69c97',.77,texture=('796c66',(12,15,11),.013))
surface('Granite step','e5ccb5',.77,texture=('b39d8d',(12,15,11),.013))
for j,tone in enumerate(('d5baa6','b6a194','baa291','e0c6b2','bcaa9e','c3b1a7','a49388','d8c8bb')):
    surface('Porphyry '+str(j),tone,.79,texture=('88796f',(15,13,12),.007))


def walk(t):
    """The pale bands of granite run up to the castle portal."""
    return 1.514+2.718*sin(.105*t+1.512)-.028*t


def kerb(t):
    return 2.916+.0126*t


def pave():
    group('11  •  Castle Square setts')
    b, r = city_parts(), Random(3612)
    # A single bed under the bowed rows, then a narrower strip following
    # the bend towards Krakowskie Przedmieście. The two beds share a seam.
    panel(b,[(-14.67,-16.3,-.002),(14.67,-16.3,-.002),
             (14.67,8.47,-.002),(-14.67,8.47,-.002)],'Joint sand')
    for j in range(66):
        a = 16.3+j
        panel(b,[(walk(t)+s*7.24,-t,-.002) for s,t in
                 ((-1,a+1),(1,a+1),(1,a),(-1,a))],'Joint sand')
    row, t = 0,-8.054
    while t<81:
        s = 1+.012*max(0,t-4)
        pitch = .219*s
        end = t+.166*s
        # Rows bow between the runners. Leave a narrow bevel where the
        # individual granite setts meet the mortar, visible in grazing light.
        def place(x,v,z):
            m = t+(end-t)*v
            u = x+(walk(m) if t>16 else 0)
            bow = .183*s*cos(1.278*(u-walk(m))+.029*m)
            return u,-m+bow,z
        half = 14.373 if t<=16 else 6.911
        n = ceil(half/pitch)
        for j in range(-n,n):
            x = (j+.5*(row%2))*pitch
            z = r.uniform(.012,.021)
            corners = [(x,.951),(x+pitch*.947,.951),(x+pitch*.947,.013),(x,.013)]
            vs = [place(u,v,z) for u,v in corners]
            vs.extend(place(x+(u-x)*1.031,v*1.037,-.004) for u,v in corners)
            b.add(vs,[(0,1,2,3),(4,5,1,0),(7,4,0,3)],'Porphyry '+str(r.randrange(8)))
        t = end
        row += 1
    for side in (-1,1):
        t = .637
        while t<80:
            end = t+.528+.004*t
            for a,c,mat in [(-.348,-.273,'Granite edging'),(-.264,.103,'Granite step'),
                            (.116,.191,'Granite edging')]:
                vs = [(walk(m)+side*(kerb(m)+width),-m,.032) for m,width in
                      [(end-.009,a),(end-.009,c),(t,c),(t,a)]]
                panel(b,vs if side>0 else vs[::-1],mat)
            t = end
    for row in range(10):
        a = 1.91+.162*row
        count = round(2*pi*a/.279)
        for i in range(count):
            q = 2*pi*(i+.5*(row%2))/count
            v = q+2*pi*.963/count
            mat = 'Granite edging' if row in (1,4,8) else 'Granite step' if row in (2,3) else (
                'Porphyry '+str(r.choice((0,1,3,4,7))))
            panel(b,[(column_x+rad*cos(t),column_d+rad*sin(t),.047) for rad,t in
                     [(a,q),(a+.154,q),(a+.154,v),(a,v)]],mat)
    for side in (-1,1):
        t = 15.879
        while t<84:
            end = t+.816+.004*t
            for i in range(7):
                a = 6.451+i*.922
                u = .013 if i else .072
                mat = 'Granite edging' if not i else 'Porphyry '+str(r.choice((0,1,2,4,5,7)))
                vs = [(walk(m)+side*(a+k),-m,.029) for m,k in
                      [(end-.013,0),(end-.013,.918-u),(t,.918-u),(t,0)]]
                panel(b,vs if side>0 else vs[::-1],mat)
            t = end
    b.draw('Ground cover • granite paving',0,0,0)


def st_anne():
    group('11  •  Krakowskie Przedmieście')
    x,d,a = 17.926,-5.538,radians(-27.)
    white = 'Alabaster'
    b = city_parts()
    b.block(0,2.711,1.911,4.423,5.422,3.821,white)
    b.block(0,0,.551,4.549,.513,1.102,'Dressed pier')
    b.block(0,0,3.748,4.732,.63,.244,'Dressed pier')
    b.block(0,0,3.871,4.826,.721,.094,white)
    polygon(b,[(-2.489,3.914),(2.489,3.914),(0,4.842)],-.313,.32,white)
    for side in (-1,1):
        panel(b,[(side*2.259,0,3.824),(side*2.259,5.436,3.824),
                 (0,5.436,4.809),(0,0,4.809)],copper)
        b.tube((side*2.49,-.346,3.908),(0,-.346,4.826),.077,stone,n=6)
        b.tube((side*2.082,-.331,3.918),(0,-.331,4.671),.029,'Dressed pier',n=5)
        for u in (.652,1.849):
            cx, v = side*u,-.295
            lathe(b,cx,v,[(.354,.193),(.518,.184),(.602,.137),(3.296,.116),
                          (3.424,.147),(3.557,.199),(3.635,.209)],white,12)
            for i in range(9):
                q = i*2*pi/9
                b.tube((cx+.131*cos(q),v+.131*sin(q),.61),
                       (cx+.115*cos(q),v+.115*sin(q),3.31),.012,stone,n=4)
        for z in (1.136,2.432):
            arch(b,side*1.238,-.04,z,.615,.976,.318,'Dressed pier')
            lathe(b,side*1.238,-.102,[(z,.147),(z+.449,.071),(z+.586,.126),
                                      (z+.649,.044),(z+.771,.079)],white,7)
    arc_gate(b,0,-.268,.199,.795,1.363)
    sash(b,0,0,2.004,.691,.927,'cool',detail=2,pediment=True)
    for j in range(6):
        b.block(0,-.464-.106*j,.027*(6-j),4.729+.119*j,.123,.054*(6-j),stone)
    b.vertical(0,-.187,4.819,5.356,.027,gold,n=6)
    b.tube((-.131,-.187,5.178),(.131,-.187,5.178),.023,gold,n=5)
    blocks.reserve(*point(x,d,a,0,2.49),4.76,5.94,a,fixed=True)
    blocks.reserve(*point(x,d,a,-4.264,.45),1.96,2.02,a,fixed=True)
    b.draw('St Anne • Corinthian portico',x,d,0,a)
    b = city_parts()
    b.block(0,0,2.417,1.811,1.814,4.834,white)
    for z in (.278,1.641,3.438,4.759):
        b.block(0,0,z,1.942,1.932,.113,'Dressed pier')
    for z in (.404,1.764,3.592):
        for side in (-1,1):
            arch(b,.43*side,-.922,z,.504,1.027,.253,'Portal shadow')
            archivolt(b,.43*side,-1.022,z+.774,.252,.252,.058,.133,'Dressed pier',8)
    frieze(b,0,0,[(4.818,1.97,1.977),(4.949,1.756,1.748),(5.229,.947,.939)],copper)
    b.block(0,0,5.323,.88,.88,.197,'Weathered green')
    b.draw('St Anne • bell tower',*point(x,d,a,-4.264,.45),0,a)


def side_streets():
    group('12  •  Beyond the square')
    district = District('Castle quarter',7144,.019)
    r = district.rng
    # Rows recede from the cafés at different angles on the two sides.
    x,d = -12.11,-.643
    for i in range(4):
        a = radians(55.4)
        w = (2.655,2.901,2.41,2.913)[i]
        townhouse(*point(x,d,a,-w/2,0),w-.069,2.644,3.21+.35*sin(i),a,
                  ('Honey stucco','Shell pink','Buttermilk','Pale malachite')[i],
                  r.choice(tiles),3,4,'ridge' if i!=1 else 'baroque',661+i,True)
        x,d = point(x,d,a,-w-.079,0)
    for side in (-1,1):
        x = 22.295 if side>0 else -21.447
        for d in (5.49,-.944 if side<0 else -.15,-6.116):
            for i in range(4):
                mid = x+side*(2.285+4.216*i)
                infill(district,mid,d,-.02,3.839,3.03,r.uniform(2.45,3.936),4,r.choice(walls),
                               r.choice(tiles),r.uniform(-.21,.23),style='hip',bays=5,dormers=True)
        start = 12.528 if side<0 else 13.318
        for i in range(14):
            t = start+2.054+.082*i
            width = 4.154+.154*i
            cx = side*(10.553+.0121*t)+.514*sin(t*.217)
            depth = 3.064+.043*min(i,8)
            height = (3.147+.064*i)*r.uniform(.824,1.267)
            a = -side*pi/2+.119*cos(.437*t)
            if i<4:
                townhouse(cx,-t,width,depth,height,a,r.choice(walls),r.choice(tiles),
                          4,4,'ridge' if i!=2 else 'baroque',8172+side+i,i%2==1)
            else:
                infill(district,cx+side*depth*.5,-t,0,width,depth,height,3,
                               r.choice(walls),r.choice(tiles),a,style=r.choice(('gable','hip')),
                               bays=4,dormers=True,chimneys=2)
            x = side*17.931
            while abs(x) < 34.-.079*t:
                w = r.uniform(3.332,4.72)
                infill(district,x+side*w*.5,-t+r.uniform(-.133,.133),-.02,w,depth,
                               height*r.uniform(.898,1.372),4,r.choice(walls),r.choice(tiles),
                               r.uniform(-.223,.223),style=r.choice(('hip','gable','front')),
                               bays=r.choice((4,5)),chimneys=r.choice((1,2)),dormers=True)
                x += side*(w+r.uniform(.18,1.451))
            start += width+r.uniform(.738,1.16)


# The side streets use broader, regular granite courses. The square
# itself has the hand-fitted, bowed setts and radial bands above.
def pavement_material():
    nt = material('Rose cobbles').node_tree
    bs = nt.nodes['Principled BSDF']
    tile = nt.nodes.new('ShaderNodeTexBrick')
    nt.links.new(nt.nodes['Texture Coordinate'].outputs['Object'],tile.inputs['Vector'])
    for slot, value in [('Scale',1.),('Brick Width',.506),('Row Height',.314),
                        ('Mortar Size',.009),('Mortar Smooth',.747)]:
        tile.inputs[slot].default_value = value
    tile.inputs['Color1'].default_value = (.95,.89,.81,1)
    tile.inputs['Color2'].default_value = (.562,.546,.549,1)
    tile.inputs['Mortar'].default_value = (.344,.337,.331,1)
    tint = nt.nodes.new('ShaderNodeMixRGB')
    tint.blend_type = 'MULTIPLY'
    tint.inputs[0].default_value = .658
    nt.links.new(bs.inputs['Base Color'].links[0].from_socket,tint.inputs[1])
    nt.links.new(tile.outputs['Color'],tint.inputs[2])
    nt.links.new(tint.outputs[0],bs.inputs['Base Color'])


surface('Cream canvas','fff0cf',.76,texture=('ebc59d',(14,15,6),.004),glow=.136)
surface('Paprika canvas','cd462b',.73,texture=('a63123',(12,12,7),.005))
surface('Café green','297860',.63,texture=('174235',(4,4,7),.005))
surface('Café wood','bc7846',.52,texture=('73422c',(7,7,2),.006))
surface('Candle','ffb34b',.38,glow=4.93)
surface('Amber lantern','fff2b1',.37,glow=5.52)


def paving(x,d):
    # The radial setts around the column stand above the square. Beyond
    # its outer edge the cafés and walkers stand on the lower street.
    if 1.91<hypot(x-column_x,d-column_d)<3.522:
        return .046
    if d>=-16:
        return .016 if abs(x)<14.37 else -.012
    return .028 if abs(x-walk(-d))>6.48 else .016


def parasol(x,d,scale,rot,striped=False):
    b = city_parts()
    lathe(b,0,0,[(0,.174),(.042,.165),(.056,.021),(.917,.017)],'Café wood',7)
    for j in range(10):
        a,c = j*pi/5,(j+1)*pi/5
        color = 'Paprika canvas' if striped and j%2 else 'Cream canvas'
        arc = [(0,0,.934),(.289*cos(a),.289*sin(a),.885),
               (.631*cos(a),.631*sin(a),.726),(.608*cos((a+c)/2),.608*sin((a+c)/2),.728),
               (.631*cos(c),.631*sin(c),.726),(.289*cos(c),.289*sin(c),.885)]
        b.add(arc,[(0,1,5),(1,2,3,5),(3,4,5)],color)
        for i in (2,3):
            u,v = arc[i:i+2]
            panel(b,[u,v,(v[0],v[1],.673),(u[0],u[1],.673)],color)
        b.tube(arc[1],arc[2],.009,'Cut canvas',n=4)
    b.vertical(0,0,.925,.973,.029,edge,n=6)
    b.draw('Castle Square • parasol',x,d,paving(x,d),rot).scale = (scale,)*3
    lamp('Under the parasol',xyz(x+.078*scale,d,.596*scale),1.32*scale**2,
         .161*scale,'ffb065')


surface('Cut canvas','cc9766',.69)


def bistro(x,d,rot,s,variant,*,shade=False):
    b = city_parts()
    lathe(b,0,0,[(0,.118),(.028,.122),(.052,.047),(.248,.034),(.264,.148)],
          'Black rail',8)
    b.vertical(0,0,.251,.282,.224,'Café wood',n=12)
    b.vertical(.116,0,.281,.373,.029,'Candle',n=6)
    b.vertical(-.068,-.076,.282,.291,.071,'Alabaster',n=8)
    b.vertical(-.059,.061,.282,.339,.036,'Alabaster',n=7)
    for j in range(3):
        a = j*2*pi/3+.161
        u,v = cos(a),sin(a)
        x0, d0 = .326*u,.326*v
        b.vertical(x0,d0,.131,.159,.112,'Café wood',n=8)
        for side in (-1,1):
            q,p = -.081*side*v,.081*side*u
            b.tube((x0+q+.057*u,d0+p+.057*v,.009),
                   (x0+q-.05*u,d0+p-.05*v,.166),.012,'Black rail',n=4)
            b.tube((x0+q-.065*u,d0+p-.065*v,.011),
                   (x0+q+.11*u,d0+p+.11*v,.341),.011,'Black rail',n=4)
        b.tube((.437*u-.094*v,.437*v+.094*u,.309),(.437*u+.094*v,.437*v-.094*u,.309),
               .034,'Café green' if variant%2 else 'Café wood',n=5)
    b.draw('Krakowskie • café furniture',x,d,paving(x,d),rot).scale = (s,)*3
    if shade:
        parasol(x,d,s,rot,variant%4==2)


def lamp_standard(x,d,h,rot=0,arms=2,power=1.):
    b = city_parts()
    iron = 'Black rail'
    lathe(b,0,0,[(0,.074),(.043,.073),(.067,.057),(.166,.047),(.199,.042),
                 (.214,.036),(.231,.026),(.677,.015),(.697,.02),(.733,.01)],iron,9)
    for z,r in [(.078,.058),(.218,.031),(.612,.024),(.667,.024)]:
        b.vertical(0,0,z,z+.017,r,edge,n=8)
    if arms>1:
        for sign in (-1,1):
            profile = [(0,0,.715),(.047*sign,0,.756),(.084*sign,0,.757),
                       (.153*sign,0,.734),(.163*sign,0,.768)]
            for a,c in zip(profile,profile[1:]):
                b.tube(a,c,.009,iron,n=5)
            b.tube((0,0,.608),(.153*sign,0,.734),.008,iron,n=5)
        b.vertical(0,0,.703,.89,.018,iron,.006,7)
        b.vertical(0,0,.888,.933,.022,gold,.003,7)
    else:
        b.vertical(0,0,.706,.788,.016,iron,.024,7)
    for u in (-.157,.157) if arms>1 else (0,):
        lathe(b,u,0,[(.756,.021),(.786,.049),(.811,.059)],iron,6)
        lathe(b,u,0,[(.805,.036),(.832,.06),(.916,.073),(.931,.067)],'Amber lantern',6)
        for j in range(6):
            a = j*pi/3
            b.tube((u+.041*cos(a),.041*sin(a),.807),
                   (u+.078*cos(a),.078*sin(a),.928),.005,iron,n=4)
        lathe(b,u,0,[(.924,.087),(.937,.091),(.959,.052),(.986,.021),(.998,.014)],iron,6)
        b.vertical(u,0,.992,1.024,.011,edge,.004,5)
    b.draw('Castle Square • gas lamps',x,d,paving(x,d),rot).scale = (h,)*3
    lamp('A pool of warm light',xyz(x,d,.857*h),power*4.01*h*h,.184*h,'ffb564')


def terraces():
    group('10  •  Café terraces')
    for i,(x,d,s) in enumerate([(-9.827,1.947,1.14),(-8.344,2.521,1.077),(-6.921,2.988,1.043),
                                (-5.729,3.947,1.121),(-4.366,4.377,1.088),(-11.214,-1.94,1.219),
                                (-12.342,-3.18,1.192),(-13.27,-4.442,1.121),
                                (11.918,-5.554,1.353),(13.304,-6.971,1.513),
                                (14.965,-7.889,1.317),(16.424,-8.481,1.284)]):
        bistro(x,d,i*.598,s,i,shade=i%4!=3)
    for j,(x,d,h) in enumerate([(-10.718,2.197,1.266),(-7.909,1.215,1.253),
                                (-4.381,3.273,1.235),(-1.158,2.729,1.37),
                                (6.372,-1.873,1.468),(9.444,-3.731,1.374),
                                (-2.181,-10.317,1.882),(7.832,-8.977,1.878),
                                (-11.41,-6.942,1.59),(11.112,-11.317,1.739)]):
        lamp_standard(x,d,h,.144*cos(j),1 if j<6 else 2)
    # The café strip is on the outer side of each granite course, leaving
    # an uninterrupted walk toward the castle between the trees.
    for side in (-1,1):
        for j,t in enumerate((16.51,24.37,32.35,41.78,50.72,61.38,72.364)):
            t += side*.916
            x = side*7.856+.628*sin(.238*t)
            s = 1.446+.0143*t
            tables = j not in ((1,4,5) if side<0 else (2,4))
            if tables:
                for k in range(-1,2):
                    bistro(x+.217*k,-t+k*s*1.473,.836*j+k,s,j+k,
                           shade=k==0 or k==-side and j in (0,3,6))
            if j not in ((0,4) if side<0 else (1,3,6)):
                # Keep lanterns and their arms clear of the canvas.
                edge = walk(t)*side+kerb(t)+.82
                if tables:
                    edge = min(edge,x*side-.927*s)
                lamp_standard(side*edge,-t,1.596+t*.023,
                              .225*side,2 if j%2 else 1,.794)


trees = [('294022','455d28','648036','8f9f31','c3ba45'),
         ('3f4921','566526','73832e','a6a536','d8bd43'),
         ('223b2b','3c6235','647e36','8a9e42','c1b639')]
for palette in trees:
    for tone in palette:
        foliage('Warsaw leaf '+tone,tone)


def cluster(b,center,w,h,m):
    # Fold the leaf mass into small lobes. Each meets a ring of sprays and
    # the high leaves pick up the last rim of light over the roofs.
    x,y,z = center
    rows = []
    for j,(v,r) in enumerate(((-.74,.47),(-.16,1.),(.447,.973),(.88,.631),(1.152,.12))):
        row = []
        for i in range(7):
            a = (i+.26*j)*2*pi/7
            rr = r*w*(1+.131*cos(a*3+x))
            row.append((x+rr*cos(a),y+rr*sin(a),z+h*(v+.096*sin(a*2+y))))
        rows.append(row)
    rings(b,rows,m)


def chestnut(x,d,h,palette=0,spread=1,detail=1,well=False):
    r = Random(round(481*x+6621*d+253*h))
    shades = ['Warsaw leaf '+v for v in trees[palette]]
    b, crown = city_parts(), city_parts()
    if well:
        b.vertical(0,0,.006,.093,.141*h,'Granite step',n=14)
        b.vertical(0,0,.087,.097,.121*h,'earth',n=14)
    first_branch = len(b.vs)
    span = TreeSpan(x,d,-.012,crown)
    fork = Vector((.021*h,-.012*h,.458*h))
    b.tube((0,0,-.093),fork,.024*h,'Bark',.014*h,7)
    for i in range(7):
        a = i*2.413+r.uniform(-.252,.271)
        radial = Vector((cos(a),sin(a),0))
        reach = h*spread*(.149 if i<4 else .093 if i<6 else .028)
        bend = fork+radial*reach*.647+up*h*r.uniform(.063,.118)
        tip = fork+radial*reach+up*h*(.176+i*.042)
        b.tube(fork,bend,.012*h,'Bark',.008*h,5)
        b.tube(bend,tip,.008*h,'Bark',.003*h,5)
        for j in range(2+int(detail==2)):
            a = 2.37*j+r.uniform(-.124,.371)
            q = tip+Vector((cos(a)*spread,sin(a)*spread,.341))*h*.084
            width = h*spread*r.uniform(.097,.144)
            index = r.choice((0,1,1,2)) if i<5 else r.choice((1,1,2))
            cluster(crown,q,width*.899,width,shades[index])
            for k in range((9,46,103)[detail]):
                a = k*2.398+r.uniform(-.32,.32)
                slope = r.uniform(-.87,1.)
                lateral = sqrt(1.-slope*slope)
                axis = Vector((cos(a)*lateral,sin(a)*lateral,slope))
                start = q+axis*width*r.uniform(.64,1.03)
                length = h*r.uniform(.028,.074)
                end = start+axis*length-up*h*.024
                mid = start.lerp(end,.476)+up*h*.014
                side = Vector((-sin(a),cos(a),r.uniform(-.36,.36)))*length*.432
                tone = r.choice((0,1,1,2)) if slope<-.244 else r.choice((1,2,2,3,3,4))
                panel(crown,[start,mid+side,end,mid-side],shades[tone])
    walls = list(blocks.walls(x,d,h*(.394*spread+.096)))
    if walls:
        prune(b.vs,first_branch,0.,0.,walls)
        prune(crown.vs,0,0.,0.,walls)
    span.finish()
    b.draw('Warsaw • chestnut boughs',x,d,-.012)
    if d>11:
        ob = tree_haze.finish(crown,x,d,-.012)
    else:
        ob = crown.draw('Chestnut canopy • Warsaw',x,d,-.012)
    ob['breeze'] = .308


tree_haze = District('Chestnut canopy • east',448,.101)


def avenues():
    group('12  •  Chestnuts and courtyard trees')
    r = Random(27133)
    # The city covers all rows but the first. Drawing their numbers all the same
    # keeps the trees around the square as they are.
    for d in (14.976,19.638,23.784,28.046,32.193):
        for i in range(29):
            x = r.uniform(-36,36)
            if d<16 and (-17.69<x<-11.4 or -.896<x<14.973):
                continue
            if -7.926<x<-4.726:
                continue
            h = r.uniform(1.548,2.819)*(1-.0137*(d-15))
            if abs(x+2.64)<1.89:
                h *= .67
            tree = d+r.uniform(-.47,.47),h,r.randrange(3),r.uniform(.94,1.44)
            if d<16:
                chestnut(x,*tree,0)
    for i,(x,d,h,spread) in enumerate([
            (-3.537,4.628,3.183,1.028),(-10.681,3.493,3.183,1.05),
            (-11.923,1.118,2.937,.81),(-9.687,-1.514,3.493,1.111),
            (-9.863,-8.256,3.236,.977),(8.847,-6.443,3.457,1.127),
            (10.832,-4.427,2.798,1.072),(14.716,-6.345,3.315,.886),
            (15.647,-1.918,3.834,1.072),(-17.242,-.138,3.827,1.094),
            (-21.26,-3.612,3.608,.993),(-19.186,7.919,3.365,1.191),
            (-9.174,10.092,3.066,1.182),(17.082,6.027,3.699,1.113),
            (19.416,7.933,4.778,1.081),(20.186,-8.351,4.331,1.162)]):
        chestnut(x,d,h,i%3,spread,2 if abs(x)<12 else 1,d<0)
    for side in (-1,1):
        for j,t in enumerate((12.882,20.331,28.149,36.821,46.728,56.261,66.023,79.52)):
            t += side*.913+.568*cos(j*3.84)
            t += (-2.17,.621,.601*side,.0,1.42,-1.44,.647,0)[j]
            x = side*(7.942 if j==0 else 6.931+1.671*sin(1.581*j))
            h = (2.493+.0412*t)*r.uniform(.823,1.216)
            chestnut(x,-t,h,r.randrange(3),r.uniform(.91,1.249),2,True)
        for j in range(21):
            t = 6.872+j*3.36
            x = side*r.uniform(16.152,16.551)
            if side<0 and t<14:
                continue
            chestnut(x,-t,r.uniform(3.871,5.321),j%3,r.uniform(.917,1.22),1)


flower_colors = ('ed2b55','ffbad0','fff1de','dd3f85','b72538','fda6a4','a37be4','f6c33b')
for tone in flower_colors:
    surface('Pelargonium '+tone,tone,.59,glow=.227)


def urn(x,d,s,k):
    s *= .629
    r = Random(round(646*x+3193*d))
    b = city_parts()
    tone = ('Dressed pier','Café green','Brick parapet')[k%3]
    lathe(b,0,0,[(.023,.221),(.091,.231),(.338,.326),(.353,.354),
                 (.389,.354),(.402,.341)],tone,12)
    b.vertical(0,0,.391,.409,.326,'earth',n=12)
    if not k%2:
        b.vertical(0,0,.132,.156,.266,'Drip bronze',n=12)
    z = paving(x,d)-.023*s
    b.draw('Krakowskie • flower pots',x,d,z).scale = (s,)*3
    petals = city_parts()
    shades = ((0,0,1,2),(0,3,3,4),(2,5,6,6),(2,4,5,7))[k%4]
    for i in range(48):
        a = i*2.393
        u = r.uniform(.045,.379)
        start = Vector((cos(a)*u*.668,sin(a)*u*.668,.389))
        center = Vector((cos(a)*u,sin(a)*u,.896-u*.867+r.uniform(-.114,.094)))
        axis = (center-start).normalized()
        side = Vector((-sin(a),cos(a),r.uniform(-.15,.154)))
        width = r.uniform(.042,.069)
        for j in range(4):
            p = start.lerp(center,j*.253)
            q = p+side*((-1)**j)*.126+axis*.063
            mid = p.lerp(q,.58)+up*.052
            delta = (q-p).cross(side+up).normalized()*width
            panel(petals,[p,mid+delta,q,mid-delta],'Warsaw leaf '+r.choice(trees[k%3]))
        if i%3:
            tone = 'Pelargonium '+flower_colors[r.choice(shades)]
            radius = r.uniform(.058,.097)
            for j in range(5):
                q = j*2*pi/5
                direction = Vector((cos(q),sin(q),.292))
                p = center+radius*direction
                delta = Vector((-sin(q),cos(q),.162))*radius*.604
                panel(petals,[center,p-.28*radius*direction+delta,p,p-.28*radius*direction-delta],tone)
            petals.vertical(center.x,center.y,center.z,center.z+.034,.021,'Pelargonium f6c33b',n=5)
    ob = petals.draw('Terrace flowers • geraniums',x,d,z)
    ob.scale = (s,)*3
    ob['breeze'] = .322


def planters():
    group('10  •  Summer flower markets')
    for i,(x,d,s) in enumerate([(-8.75,.891,.957),(-7.046,1.717,.813),
                                (-4.211,2.936,.823),(-3.188,3.821,.724),
                                (-9.433,-3.871,1.216),(-8.62,-4.213,1.068),
                                (-2.934,-9.927,1.493),(-3.823,-10.131,1.146),
                                (-1.356,-10.442,1.251),(6.66,-8.421,1.329),
                                (7.093,-9.292,1.125),(8.763,-8.212,1.011),
                                (1.614,-.519,.827),(6.857,-1.831,.879)]):
        urn(x,d,s,i)
    for side in (-1,1):
        for i,t in enumerate((15.846,24.313,33.024,38.559,49.136,57.418,65.774)):
            t += side*1.525
            if i==2 and side<0 or i>=5 and side>0:
                continue
            if i==1 and side<0:
                t -= 1.093
            s = 1.012+.0191*t
            x = walk(t)+side*(kerb(t)+1.566)
            urn(x,-t,s,i)
            if i%2:
                urn(x-.612*s*side,-t-.376*s,.804*s,i+1)
                urn(x+.211*s*side,-t+.707*s,.741*s,i+2)


clothes = ('3d749b','c33e28','e9bc48','eee2c4','31575c','e45f36','8d3941',
           'e8d1aa','3c5e7d','558975','472d46','fff0e0')


def visitor(x,d,z,a,h,r):
    """A stationary scale figure, striding, pausing or carrying a satchel."""
    b = city_parts()
    shirt = r.choice(clothes)
    pants = r.choice(('423842','26304b','44433b','294468','817357'))
    hair = r.choice(('3b261e','251d20','cd9652','643c2c','b4a592'))
    skin = r.choice(('ba6f46','8d5038','d49a73','e7b892'))
    stride = r.uniform(.024,.141)
    for side in (-1,1):
        x0 = side*.066
        knee = (x0,-side*stride*.419-.033,.249)
        ankle = (x0,-side*stride,.053)
        b.tube((x0*.811,0,.487),knee,.057,pants,.042,5)
        b.tube(knee,ankle,.043,pants,.032,5)
        b.tube(ankle,(x0,ankle[1]-.085,.031),.039,'earth',.029,5)
        elbow = (side*.134,side*stride*.6,.624)
        hand = (side*.146,side*stride-.033,.491)
        b.tube((side*.112,0,.763),elbow,.047,shirt,.034,5)
        b.tube(elbow,hand,.032,skin,.027,5)
    lathe(b,0,0,[(.456,.119),(.595,.095),(.738,.147),(.784,.104)],
          shirt,7,stretch=.762)
    if r.random()<.268:
        b.vertical(0,0,.332,.556,.176,shirt,.101,7)
    if r.random()<.248:
        b.block(.148,0,.478,.099,.174,.134,'Café wood')
        b.tube((.14,0,.483),(.102,.013,.779),.021,'earth',n=4)
    b.vertical(0,0,.766,.889,.052,skin,n=6)
    lathe(b,0,-.018,[(.813,.053),(.883,.083),(.953,.076)],skin,7)
    lathe(b,0,0,[(.921,.098),(.984,.072),(1,.032)],hair,7)
    if r.random()<.17:
        b.vertical(0,0,.933,.957,.137,'Buttermilk',n=8)
        b.vertical(0,0,.953,1.022,.089,'Buttermilk',.069,8)
    b.draw('Castle Square • pedestrians',x,d,z,a).scale = (h,)*3


def passers_by():
    group('10  •  A summer afternoon')
    strollers('Old town • café guests',291,[
        (-10.087,1.189,.018,2),(-8.757,1.711,.016,3),(-6.377,2.011,.017,2),
        (-3.171,2.66,.016,2),(-.277,1.453,.016,1),(1.322,.214,.016,2),
        (4.607,-.108,.016,3),(6.868,-.371,.016,1),(7.541,-2.427,.016,2),
        (11.741,-4.267,.016,2),(13.869,-4.367,.016,3),
        (-11.616,-.734,.016,3),(-12.235,-4.388,.016,2)],clothes,.431)
    r = Random(263)
    for x,d,a,n in [(-8.285,-5.172,1.172,2),(-6.586,-7.421,-.552,2),
                    (-3.169,-3.849,.828,1),(-2.17,-1.391,-.729,2),(-.117,-6.339,1.866,2),
                    (2.686,-1.951,.714,3),(3.892,-.347,3.47,1),(5.941,-4.877,-.567,2),
                    (3.614,-7.777,2.186,2),(-6.462,-10.453,.987,2),
                    (-11.298,-5.278,.643,3),(10.499,-8.62,1.442,2),
                    (13.467,-10.945,.816,2),(-15.773,-11.011,1.719,3)]:
        for i in range(n):
            u = x+(i-(n-1)*.5)*.319
            v = d+.171*cos(i*1.797)
            visitor(u,v,paving(u,v),a+r.uniform(-.414,.441),r.uniform(.513,.614),r)
    for t,u,n in [(12.914,-.732,2),(17.393,1.643,1),(18.196,-1.185,2),
                  (23.866,1.336,3),(31.644,-1.719,1),(34.961,-1.052,2),
                  (43.762,1.627,2),(46.256,-.641,3),(57.617,-1.872,2),(67.241,1.875,1)]:
        a = pi if u>0 else 0
        for i in range(n):
            x = walk(t)+u+(.369+.005*t)*(i-(n-1)*.5)
            h = r.uniform(.53,.641)+.0119*t
            if i==2:
                h *= .693
            d = -t+.467*sin(1.251*t+4.71*i)
            visitor(x,d,paving(x,d),a+r.uniform(-.617,.561),h,r)


def dorozka(x,d,turn):
    """A dorożka at the foot of the column. Local metres, facing left."""
    b = city_parts()
    trim, lacquer, leather = 'Gilt relief','Enamel','442a20'
    velvet, grey, mane = '9f2930','f5ecd9','978778'

    # A grey in harness with one foreleg forward. The shoulders, neck and
    # jowls meet in sloping sections. A dark mane follows the crest.
    rings(b,[[(t,w*cos(a),z+h*sin(a)) for a in (i*pi/4 for i in range(8))]
             for t,w,z,h in [(-2.75,.12,1.25,.19),(-2.58,.31,1.28,.361),
                             (-2.21,.34,1.23,.366),(-1.84,.3,1.255,.304),
                             (-1.53,.32,1.307,.327),(-1.31,.191,1.34,.219)]],grey)
    rings(b,[[(u+w*cos(i*pi/4),r*sin(i*pi/4),z) for i in range(8)]
             for u,w,r,z in ((-2.49,.26,.22,1.24),(-2.66,.309,.201,1.581),
                             (-2.868,.25,.149,1.967),(-3.053,.138,.111,2.146))],grey)
    b.tube((-2.38,0,1.56),(-2.813,0,2.106),.112,mane,.089,n=6)
    b.tube((-2.813,0,2.102),(-3.13,0,2.139),.089,mane,.069,n=6)
    b.tube((-3.034,0,2.044),(-3.46,0,1.698),.203,grey,.108)
    b.tube((-3.407,0,1.745),(-3.508,0,1.652),.122,'5f5653',.095)
    b.tube((-1.375,0,1.512),(-1.189,0,1.057),.109,mane,.15)
    b.tube((-1.189,0,1.057),(-1.102,0,.419),.15,mane,.06)
    for s in (-1,1):
        b.tube((-3.04,s*.096,2.15),(-2.981,s*.133,2.37),.068,grey,.009,n=5)
        b.tube((-3.089,s*.181,2.111),(-3.204,s*.153,1.825),.026,leather,n=5)
        b.tube((-3.179,s*.166,1.992),(-3.218,s*.145,1.951),.027,lacquer,n=5)
        b.tube((-3.203,s*.15,1.833),(-3.439,s*.118,1.797),.02,leather,n=5)
        for front in (False,True):
            hip = -2.51 if front else -1.54
            knee = hip+(-.101 if front else .179)
            foot = hip+s*(.274 if front else -.156)
            v = s*.187
            b.tube((hip,v,1.251),(knee,v,.62),.156,grey,.075,n=6)
            b.tube((knee,v,.644),(foot,v,.182),.074,grey,.055,n=6)
            b.tube((foot,v,.184),(foot-.058,v,.088),.064,mane,.053,n=6)
            b.tube((foot-.06,v,.109),(foot-.09,v,0.),.069,lacquer,.094,n=6)
        # Collar, traces, shafts and reins to the driver's hands.
        b.tube((-2.462,s*.239,1.64),(-2.687,s*.314,1.047),.055,leather,n=6)
        b.tube((-2.6,s*.347,1.227),(.45,s*.487,.76),.034,leather,n=6)
        b.tube((-2.632,s*.391,1.079),(.46,s*.493,.728),.039,'Café wood',n=6)
        b.tube((-3.322,s*.144,1.796),(-1.881,s*.354,1.489),.014,lacquer,n=4)
        b.tube((-1.881,s*.354,1.489),(-.023,s*.204,1.643),.014,lacquer,n=4)

    # A sprung box on four spoked wheels, high at the rear.
    for u,r in ((.226,.392),(2.019,.538)):
        b.tube((u,-.762,r),(u,.762,r),.073,lacquer,n=6)
        for side in (-1,1):
            v = side*.733
            for k in range(16):
                a,t = pi*k/8,pi*(k+1)/8
                rim = (u+r*cos(a),v,r+r*sin(a))
                b.tube(rim,(u+r*cos(t),v,r+r*sin(t)),.038,lacquer,n=5)
                if k%2==0:
                    b.tube((u,v,r),rim,.022,'Café wood',n=4)
            b.tube((u,v,r),(u,v+.093*side,r),.077,trim,n=6)
    b.block(1.132,0,.656,2.643,1.14,.143,lacquer)
    b.block(1.684,0,.864,1.556,1.191,.338,velvet)
    b.block(1.977,0,1.084,.59,1.197,.153,velvet)
    b.block(2.27,0,1.287,.113,1.229,.43,lacquer)
    b.block(.304,0,.922,.364,1.098,.574,lacquer)
    b.block(.304,0,1.245,.443,1.186,.111,velvet)
    for s in (-1,1):
        b.block(1.706,s*.604,1.035,1.566,.041,.044,trim)
        b.block(1.119,s*.721,.428,.558,.319,.059,'Café wood')
        b.vertical(.48,s*.579,1.14,1.481,.036,lacquer,n=5)
        b.vertical(.48,s*.579,1.427,1.592,.086,'Amber lantern',n=6)
        b.vertical(.48,s*.579,1.592,1.664,.107,lacquer,.018,6)
        # Folded leather hood propped on brass ribs.
        for k in range(3):
            b.tube((1.94,s*.623,1.061),(2.325+.09*k,s*.644,1.636-.143*k),.023,trim,n=5)
    b.tube((2.38,-.658,1.475),(2.38,.658,1.475),.165,leather)
    # Driver and two passengers.
    for u,v,z,coat,hat in ((.3,0,1.293,lacquer,lacquer),(1.94,.268,1.131,'246567','f1cb8e'),
                           (1.919,-.266,1.131,'cb5744','643127')):
        lathe(b,u,v,[(z,.192),(z+.407,.224),(z+.516,.116)],coat,7,stretch=1.12)
        b.vertical(u,v,z+.49,z+.732,.133,'e0a16e',.123,7)
        b.vertical(u,v,z+.707,z+.748,.213,hat,n=9)
        b.vertical(u,v,z+.748,z+(.954 if not v else .832),.147,hat,.134,8)
        for s in (-1,1):
            b.tube((u,v+s*.19,z+.399),(u-.32,v+s*.185,z+(.35 if not v else .17)),
                   .072,coat,.053,n=5)
            b.tube((u,v+s*.109,z),(u-.371,v+s*.106,z-.128),.087,lacquer,.069,n=5)
    scale = .413
    b.draw('Plac Zamkowy • dorożka',x,d,paving(x,d),turn).scale=(scale,)*3
    for side in (-1,1):
        fill_light('Carriage lamps',(*point(x,d,turn,.26*scale,side*.742*scale),1.52*scale),
                   (*point(x,d,turn,-1.91*scale,side*.336*scale),.79*scale),.221,3.35,'ffbf76')


def benches():
    for x,d,a in [(-5.767,-12.381,.377),(-6.921,-22.34,-.491),
                  (4.681,-22.386,-1.331),(-7.688,-24.131,1.315),
                  (-6.136,-47.724,.699),(9.396,-46.643,-.584),
                  (8.172,-49.28,-1.212),(-7.762,-55.945,.694)]:
        b = city_parts()
        for i in range(4):
            b.block(0,(i-1.5)*.071,.23,1.349,.063,.043,'Café wood')
        for i in range(3):
            b.block(0,.139+.018*i,.304+.076*i,1.356,.044,.061,'Café wood')
        for side in (-1,1):
            for v in (-1,1):
                b.tube((.537*side,.134*v,.01),(.537*side,.087*v,.206),.023,
                       'Black rail',n=5)
            b.tube((.537*side,.087,.179),(.537*side,.206,.513),.017,'Black rail',n=5)
            b.block(.537*side,0,.197,.033,.297,.036,'Black rail')
        b.draw('Krakowskie • benches',x,d,paving(x,d),a).scale = (.597-.00992*d,)*3


pavement_material()
group('11  •  Plac Zamkowy')
grid_mesh('Road bed',19,28,lambda i,j:xyz(i*6-57,j*4-95,-.012),'Rose cobbles')
castle()
banner(*point(castle_x,castle_d,castle_rot,-4.869,1.5),4.096,.865,1.368)
column()
old_town()
cathedral()
back_lanes()
st_anne()
side_streets()
pave()
terraces()
avenues()
planters()
passers_by()
dorozka(2.284,-5.81,.318)
benches()
horizon()
