"""Ludwigshafen. The great chemical works on the left bank of the Rhine, from above the mouth of the Neckar in Mannheim.

The camera looks west-south-west (bearing 240 degrees) and the river runs from left to right, to the north. The works fill the
far bank from the Kurt Schumacher bridge downstream, in rows that grow paler. From here the bridge and the city centre lie due
south, so both are drawn in from the left by some 60 degrees, in their true order: museum and theatre, the mast over the station,
Hemshof, Ebert Park. The bridge keeps its own bearing (about 246 degrees). It runs away from the viewer, and its one A of steel
stands on the Mannheim bank, on the point between the Rhine and the Neckar, with the cables in a single plane. The Haardt lies
where it belongs, with the Kalmit (231 degrees) and Hambach Castle left of the middle. The Donnersberg (289) has moved in from
the right. In front lies the Friesenheimer Insel with its path under poplars.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from hillside import TreeSpan, aim_camera, color, foliage, key, moments, sunrise, sunset
from mathutils import Vector

pitch, distance, target = 13., 200., 6.35
tilt = radians(pitch)
aim_camera(xyz(0,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)

import backdrop as bd  # reads the camera above
from civic import lathe, rings, strollers

WASSER = -.75              # the river. The works stand at nought.
ALPHA = radians(13.)       # the quay against the picture plane
KAI = 13.5                 # its distance behind the origin
lens = bd.Lens()
stadt = bd.City('Ludwigshafen',67,near=36.,far=112.,top=.424,turn=.27,shrink=.42,cell=(8.2,6.6),storey=.42,pitch=.33,
                haze=(.08,.5),sky=.12,paint=70.,start=14.)
boden = stadt.ground


# --- Lines on the map --------------------------------------------------------------------

def glatt(points, runden=3):
    for _ in range(runden):
        points = [points[0]]+[(a+t*(u-a),b+t*(v-b)) for (a,b),(u,v) in zip(points,points[1:]) for t in (.25,.75)]+[points[-1]]
    return points


def ufer(points):
    """A shore as d(x)."""
    xs, ds = zip(*sorted(points))
    return lambda x: np.interp(x,xs,ds)


def bahn(points, schritt=.5, runden=3):
    """Stations (x, d, bearing, s) along a smoothed line."""
    p = np.array(glatt(points,runden))
    s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(p,axis=0).T))])
    t = np.linspace(0.,s[-1],max(1,round(s[-1]/schritt))+1)
    x, d = np.interp(t,s,p[:,0]), np.interp(t,s,p[:,1])
    h = np.unwrap(np.arctan2(np.gradient(d),np.gradient(x)))
    return list(zip(x.tolist(),d.tolist(),h.tolist(),t.tolist()))


def neben(q, o):
    """The point o metres to the left of a station."""
    return q[0]-o*sin(q[2]), q[1]+o*cos(q[2])


def ziehen(b, weg, profil, m, z=lambda q: 0.):
    """Sweep an outline of (offset to the left, height) along the stations, counterclockwise as seen from behind."""
    for a,c in zip(weg,weg[1:]):
        for (o,h),(p,k) in zip(profil,profil[1:]):
            b.face([(*neben(a,o),h+z(a)),(*neben(c,o),h+z(c)),(*neben(c,p),k+z(c)),(*neben(a,p),k+z(a))],m)


def werk(s, o):
    """A place in the works: s metres down the river, o metres back from the quay."""
    return s*cos(ALPHA)+o*sin(ALPHA), KAI-s*sin(ALPHA)+o*cos(ALPHA)


links = ufer(glatt([(-64,55),(-40,38),(-28,29.5),(-20,23.5),(-13.5,18.9),(-9.5,16.2)])+[(-7.,KAI+7*.2309),(60.,KAI-60*.2309)])
zunge = glatt([(-64,31),(-40,20),(-27,13),(-19,8.5),(-13,4.5),(-9.4,1.5),(-6.8,-1.4),(-4.6,-4.6),(-5.8,-7.4),(-9,-9.6),(-14,-11.2),
               (-24,-12.8),(-40,-14),(-64,-15)])
spitze = max(range(len(zunge)),key=lambda i: zunge[i][0])
oben, unten = ufer(zunge[:spitze+1]), ufer(zunge[spitze:])
ZUNGE = zunge[spitze][0]
insel = ufer(glatt([(-64,-43.6),(-30,-39.6),(-14,-37.2),(0,-35),(14,-33),(30,-30),(64,-25.5)]))


# --- Finishes ----------------------------------------------------------------------------

def mantel(name, tone, dunkel, rau, metall, bahnen=.3, tief=.75):
    """Sheet cladding in courses with a dark joint between them, and streaks that run down."""
    mat = surface(name,tone,rau,metall,(dunkel,(1.5,1.5,.4),.003))
    g = bd._Graph(mat)
    z = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs[2]
    weg = g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('DIVIDE',z,bahnen)),.5))
    fuge = g.math('MULTIPLY',g.math('SUBTRACT',weg,.5-.02/bahnen),bahnen/.012,clamp=True)
    grund = g.bs.inputs['Base Color'].links[0].from_socket
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',fuge,tief),grund,color(bd._shade(dunkel,.62))))
    return mat


def rippen(name, tone, dunkel, teilung, rau=.6, metall=0., tief=.8):
    """Trapezoidal sheets and sheet piles: upright ribs on every wall."""
    mat = surface(name,tone,rau,metall,(bd._shade(tone,.86),(.9,.9,.5),.003))
    g = bd._Graph(mat)
    ort = g.node('NewGeometry')
    quer = g.node('VectorMath',ort.outputs['True Normal'],ort.outputs['Position'],operation='CROSS_PRODUCT').outputs[0]
    weg = g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('DIVIDE',g.node('SeparateXYZ',quer).outputs[2],teilung)),.5))
    nut = g.math('MULTIPLY',g.math('SUBTRACT',weg,.27),9.,clamp=True)
    grund = g.bs.inputs['Base Color'].links[0].from_socket
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',nut,tief),grund,color(dunkel)))
    return mat


mantel('Alu','d9dcde','b4babf',.3,.76)
mantel('Alu matt','bcc3c7','99a1a7',.42,.62,.36)
mantel('Alu warm','ded8cb','bcb3a3',.36,.52,.27)
mantel('Tank','f3f0e9','dcd7cd',.5,0.,.33,.3)
mantel('Tank creme','ece0c4','cdbf9f',.52,0.,.33,.3)
surface('Flansch','8f979d',.42,.6,('737b81',(4,4,4),.002))
surface('Stahl','9ea7ac',.5,.45,('828b91',(3,3,3),.002))
surface('Rost','6d7478',.62,.35,('565c60',(5,5,5),.002))
surface('Geländer','e3bb3f',.5,.1)
surface('Geländer hell','cdd2d3',.46,.3)
surface('Leiter','5c6368',.55,.3)
surface('Beton','c2bbae',.82,texture=('a29b8f',(1.6,1.8,1.1),.006))
surface('Beton hell','d6d0c4',.8,texture=('bdb6a9',(.7,.7,.25),.006))
surface('Beton dunkel','8f8a81',.84,texture=('716d66',(1.9,1.9,1.1),.006))
surface('Dach','8b8b88',.86,texture=('74746f',(.8,.8,.8),.004))
surface('Dach hell','c9c6bd',.82,texture=('aeaba2',(.8,.8,.8),.004))
for name,tone in (('Gerüst blau','668aa3'),('Gerüst grün','7fa090'),('Gerüst beige','beb299'),('Gerüst rot','a85a40'),('Gerüst grau','959da1')):
    surface(name,tone,.55,.2,(bd._shade(tone,.8),(3,3,3),.002))
for name,tone in (('Rohr gelb','e2b440'),('Rohr rot','bb4a32'),('Rohr grün','578f66'),('Rohr blau','4878a4'),('Rohr weiß','ecebe4')):
    surface(name,tone,.45,.1,(bd._shade(tone,.84),(2,2,2),.002))
rippen('Blech weiß','eeece5','c9c7c0',.11)
rippen('Blech blau','87a5b8','6a8799',.11)
rippen('Blech grau','b0b5b5','8f9596',.12)
rippen('Blech creme','ddd0b4','bcae92',.13)
rippen('Spundwand','8a7f73','5b534b',.24,.8)
surface('Asphalt','6c6a6b',.88,texture=('565556',(1.3,1.3,1.3),.004))
surface('Pflaster','b6aea1',.9,texture=('978f83',(1.7,1.7,1.7),.006))
surface('Lack weiß','f5f3ec',.36,texture=('e2dfd6',(1.6,1.6,1.6),.002))
surface('Lack rot','b8392b',.4,texture=('962c22',(1.6,1.6,1.6),.002))
surface('Lack blau','2f5f8f',.38,texture=('234a72',(1.6,1.6,1.6),.002))
surface('Lack grün','2f6a55',.4,texture=('235342',(1.6,1.6,1.6),.002))
surface('Lack schwarz','2b2e33',.45,texture=('1d1f23',(1.6,1.6,1.6),.002))
surface('Schiffsglas','3a4a56',.16,.35)
surface('Lack braun','8a4a3a',.55,texture=('6c382c',(2,2,2),.003))
SPARK = bd._spark('ffdca8',9.), bd._spark('ffdca8',9.), bd._spark('f1f5ff',8.), bd._spark('ffc27a',9.), bd._spark('f1f5ff',8.)
HINDERNIS, GLUT = bd._spark('ff4a30',10.), bd._spark('ff8a3c',7.)
ROHRE = 'Alu matt','Alu matt','Stahl','Rohr weiß','Rohr gelb','Alu matt','Rohr grün','Rohr rot','Stahl','Rohr blau'


# --- Parts of the works. x runs down the river, y inland, z up ----------------------------

def licht(b, x, y, z, g=.034, ton=None):
    """A lamp: a few lit faces, no light of its own."""
    b.block(x,y,z,g,g,g,ton or SPARK[int(91*abs(x+1.7*y+2.3*z))%5])


def rund(weg, q=.15, k=3):
    """Round the corners of a run of pipe."""
    p = [Vector(v) for v in weg]
    out = [p[0]]
    for a,e,c in zip(p,p[1:],p[2:]):
        u, v = a-e, c-e
        s = min(q,.49*u.length,.49*v.length)
        u, v = e+u.normalized()*s, e+v.normalized()*s
        out += [u.lerp(e,i/k).lerp(e.lerp(v,i/k),i/k) for i in range(k+1)]
    return out+[p[-1]]


def rohr(b, weg, r, m, n=6):
    """A pipe through the points, mitred at every bend."""
    p = [Vector(v) for v in weg]
    t = [(q-a).normalized() for a,q in zip(p,p[1:])]
    s = t[0].orthogonal().normalized()
    o, vs = t[0].cross(s), []
    for i,q in enumerate(p):
        lauf = t[max(0,i-1)]
        e = (lauf+t[min(i,len(t)-1)]).normalized()
        for k in range(n):
            u = (s*cos(k*tau/n)+o*sin(k*tau/n))*r
            vs.append(q+u-lauf*(u.dot(e)/lauf.dot(e)))
        if 0 < i < len(t):
            s, o = s-e*(2*s.dot(e)), o-e*(2*o.dot(e))
    fs = [(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(p)-1) for k in range(n)]
    b.add(vs,fs+[tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))],m)


def gelaender(b, weg, z, h=.125, m='Geländer', r=.0075, feld=.36):
    for (x,y),(u,v) in zip(weg,weg[1:]):
        n = max(1,round(hypot(u-x,v-y)/feld))
        for k in (.52,1.):
            b.tube((x,y,z+k*h),(u,v,z+k*h),r,m,n=3)
        for i in range(n):
            p, q = x+(u-x)*i/n, y+(v-y)*i/n
            b.tube((p,q,z),(p,q,z+h),r,m,n=3)


def buehne(b, x, y, r, z, a0, a1, *, breit=.17, rail='Geländer', lampen=2, pfosten=True):
    """A platform round a vessel between two angles, with its handrail and lamps."""
    n = max(3,round((a1-a0)/.5))
    w = [a0+(a1-a0)*i/n for i in range(n+1)]
    def at(a, q, h):
        return x+q*cos(a), y+q*sin(a), h
    o = r+breit
    for a,c in zip(w,w[1:]):
        b.face([at(a,r,z),at(a,o,z),at(c,o,z),at(c,r,z)],'Rost')
        b.face([at(a,r,z-.03),at(c,r,z-.03),at(c,o,z-.03),at(a,o,z-.03)],'Rost')
        b.face([at(a,o,z-.03),at(c,o,z-.03),at(c,o,z),at(a,o,z)],'Stahl')
        for h in (.065,.125) if pfosten else (.1,):
            b.tube(at(a,o-.01,z+h),at(c,o-.01,z+h),.0075,rail,n=3)
    if pfosten:
        for a in w[::2] if n > 3 else w:
            b.tube(at(a,o-.01,z),at(a,o-.01,z+.125),.0085,rail,n=3)
    for i in range(lampen):
        licht(b,*at(a0+(a1-a0)*(i+.5)/lampen,o+.012,z+.17))


def kolonne(b, x, y, h, r, rng, *, m='Alu', stufe=0., schritt=1.1, fein=2, blick=-1.6, dampf=None, rail='Geländer'):
    """A distillation column: skirt, clad shell, heads, platforms, ladders and the vapour line that comes down from its top."""
    n = 16 if fein > 1 else 11
    kopf, kurz = h-.5*r, r*(.78 if stufe else 1.)
    lathe(b,x,y,[(0,1.12*r),(.08,1.12*r),(.1,.96*r),(.38,.96*r)],'Beton',n,caps=False)
    lathe(b,x,y,[(.36,r)]+([(stufe*h,r),(stufe*h+.7*r,kurz)] if stufe else [])+
          [(kopf,kurz),(h-.24*r,.87*kurz),(h-.07*r,.5*kurz),(h,.04)],m,n)
    def q(z):
        return r if not stufe or z < stufe*h else kurz
    z = rng.uniform(.9,1.3)
    while z < kopf-.4:
        if fein > 1 and not stufe*h-.1 < z < stufe*h+r:
            lathe(b,x,y,[(z-.02,1.055*q(z)),(z+.02,1.055*q(z))],'Flansch',n)
        z += rng.uniform(.8,1.3)
    unten, z, seite = 0., rng.uniform(.8,1.1)*schritt, rng.choice((-1,1))
    while z < kopf-.45*schritt:
        s = rng.uniform(2.3,4.3)
        a = blick-s*rng.uniform(.38,.62)
        if not stufe*h-.15 < z < stufe*h+r+.1:
            buehne(b,x,y,q(z),z,a,a+s,lampen=2 if fein else 1,pfosten=fein > 0,rail=rail)
            w = blick+seite*rng.uniform(.5,.95)
            p = q(unten if unten else z)+.07
            b.tube((x+p*cos(w),y+p*sin(w),unten),(x+p*cos(w),y+p*sin(w),z+.13),.02,'Leiter',n=4)
            unten, seite = z, -seite
        z += schritt*rng.uniform(.75,1.3)
    buehne(b,x,y,kurz,kopf,0.,tau,lampen=3 if fein else 2,pfosten=fein > 0,rail=rail)
    w = blick-seite*.7
    p = q(unten)+.07
    b.tube((x+p*cos(w),y+p*sin(w),unten),(x+p*cos(w),y+p*sin(w),kopf+.13),.02,'Leiter',n=4)
    if dampf is not None:
        # The vapour line leaves the head, bends over and follows the shell to the pipe rack.
        k, c, s = .3*kurz+.02, cos(dampf), sin(dampf)
        weg = [(x,y,h-.05),(x,y,h+.34*r+.1),(x+(r+k+.07)*c,y+(r+k+.07)*s,h+.34*r+.1),(x+(r+k+.07)*c,y+(r+k+.07)*s,1.25)]
        rohr(b,rund(weg,.32*r+.08,4),k,'Alu matt' if m == 'Alu' else 'Alu',9)
        for z in (.3*h,.55*h,.8*h):
            b.block(x+(q(z)+.05)*c,y+(q(z)+.05)*s,z,.12+k,.12+k,.05,'Stahl')
    if fein > 1:
        for _ in range(3):
            w, z, k = blick+rng.uniform(-1.5,1.5), rng.uniform(.35,.9)*h, rng.choice((.018,.026,.034))
            p = q(z)+k+.02
            lo = r+k+.02
            weg = [(x+lo*cos(w),y+lo*sin(w),.05),(x+lo*cos(w),y+lo*sin(w),min(z,stufe*h-.1) if stufe else z)]
            if stufe and z > stufe*h:
                weg += [(x+p*cos(w),y+p*sin(w),stufe*h+.7*r),(x+p*cos(w),y+p*sin(w),z)]
            rohr(b,weg+[(x+(p-.08)*cos(w),y+(p-.08)*sin(w),z+.05)],k,rng.choice(('Rohr weiß','Stahl','Alu matt','Rohr gelb')),5)
        b.tube((x+.5*kurz,y,kopf),(x+.5*kurz,y,h+.3),.014,rail,n=4)                              # the davit
        b.tube((x+.5*kurz,y,h+.29),(x+.5*kurz-.34,y-.1,h+.29),.011,rail,n=4)


def trommel(b, p, q, r, m='Alu', n=12, z=None):
    """A lying vessel with dished ends, on saddles that reach down to z."""
    p, q = Vector(p), Vector(q)
    l, a = (q-p).length, (q-p).normalized()
    s = Vector((0,0,1)).cross(a).normalized()
    o = a.cross(s)
    reihe = [(-.42*r,.12),(-.3*r,.62),(-.12*r,.9),(0,1.),(l,1.),(l+.12*r,.9),(l+.3*r,.62),(l+.42*r,.12)]
    rings(b,[[p+a*t+(s*cos(k*tau/n)+o*sin(k*tau/n))*r*f for k in range(n)] for t,f in reihe],m)
    for t in (.2,.8) if z is not None else ():
        c = p.lerp(q,t)
        b.block(c.x,c.y,(z+c.z-.4*r)/2,*((.09,1.3*r) if abs(a.x) > .5 else (1.3*r,.09)),c.z-.4*r-z,'Beton')


def rohrbruecke(b, p, q, hoehe, rng, *, breite=.8, lagen=2, feld=1.15, m='Stahl', kuehler=0., lampen=True):
    """A pipe rack from p to q: portal frames with decks of pipes. kuehler puts fans over that share of it."""
    l = hypot(q[0]-p[0],q[1]-p[1])
    e = (q[0]-p[0])/l, (q[1]-p[1])/l
    def at(u, v, z):
        return p[0]+u*e[0]-v*e[1], p[1]+u*e[1]+v*e[0], z
    k = max(1,round(l/feld))
    top = hoehe+(.36 if kuehler else 0.)
    for i in range(k+1):
        u = l*i/k
        for v in (-breite/2,breite/2):
            b.tube(at(u,v,0),at(u,v,top+.02),.034,m,n=4)
        for j in range(lagen):
            b.tube(at(u,-breite/2,hoehe-.34*j-.035),at(u,breite/2,hoehe-.34*j-.035),.026,m,n=4)
        if lampen and i%2 == 0:
            licht(b,*at(u,-breite/2-.05,hoehe+.1))
    for j in range(lagen):
        v, z = -breite/2+.06, hoehe-.34*j-.004
        while v < breite/2-.05:
            r = rng.choice((.02,.026,.03,.038,.05))
            b.tube(at(-.12*rng.random(),v+r,z+r),at(l+.12*rng.random(),v+r,z+r),r,rng.choice(ROHRE),n=6)
            v += 2*r+.02
    if kuehler:
        for v in (-breite/2,breite/2):
            b.tube(at(0,v,top),at(l,v,top),.03,m,n=4)
        n = round(l*kuehler/.72)
        for i in range(n):
            u = l/2+(i-(n-1)/2)*.72
            c = at(u,0,top+.09)
            w = (.68,breite+.14) if abs(e[0]) > .5 else (breite+.14,.68)
            b.block(*c,*w,.13,'Alu warm')
            for v in (-.21,.21):
                lathe(b,*at(u,v*breite/.8,0)[:2],[(top+.15,.16),(top+.235,.175)],'Rost',10)


def gestell(b, x, y, w, l, stufen, hub, rng, *, m='Gerüst blau', nx=3, ny=2, treppe=1, inhalt=.9, rail='Geländer'):
    """A process structure: columns, beams and grated floors with drums, exchangers and vessels on them."""
    hoch = stufen*hub
    px = [x-w/2+w*i/(nx-1) for i in range(nx)]
    py = [y-l/2+l*i/(ny-1) for i in range(ny)]
    for u in px:
        for v in py:
            b.block(u,v,(hoch+.3)/2,.08,.08,hoch+.3,m)
    for k in range(stufen):
        z = hub*(k+1)
        for v in py:
            b.block(x,v,z-.06,w,.05,.075,m)
        for u in px:
            b.block(u,y,z-.062,.05,l,.054,m)
        b.block(x,y,z-.004,w+.2,l+.2,.024,'Rost')
        a, c = w/2+.09, l/2+.09
        gelaender(b,[(x-a,y-c),(x+a,y-c),(x+a,y+c),(x-a,y+c),(x-a,y-c)],z+.008,m=rail)
        for u,v in zip(px,px[1:]):
            licht(b,(u+v)/2,y-c-.01,z-.075,.036)
            if rng.random() < .4:                       # a brace in this bay
                b.tube((u,y-l/2-.01,hub*k),(v,y-l/2-.01,z-.05),.016,m,n=4)
    for k in range(stufen+1):
        z, frei = hub*k+.01, hub-.12 if k < stufen else 1.2
        for i in range(nx-1):
            u, v = (px[i]+px[i+1])/2, w/(nx-1)
            if rng.random() > inhalt:
                continue
            art = rng.choice(('trommel','stehend','stehend','tauscher','kasten','trommel'))
            t = rng.choice(('Alu','Alu matt','Tank','Alu warm','Rohr blau','Alu'))
            if art == 'trommel':
                r = min(.36*frei,rng.uniform(.13,.2))
                trommel(b,(u-.3*v,y+rng.uniform(-.15,.1)*l,z+1.5*r),(u+.3*v,y,z+1.5*r),r,t,10,z)
            elif art == 'stehend':
                for s in (-.24,.2):
                    r = rng.uniform(.1,.15)
                    lathe(b,u+s*v,y+rng.uniform(-.2,.15)*l,[(z,.6*r),(z+.06,r),(z+.78*frei,r),(z+.88*frei,.7*r),(z+.92*frei,.15*r)],t,9)
            elif art == 'tauscher':
                for j in range(2):
                    for s in (-.16,.16):
                        h = z+.12+.21*j
                        b.tube((u-.36*v,y+s*l,h),(u+.3*v,y+s*l,h),.075,'Alu matt',n=8)
                        b.tube((u+.3*v,y+s*l,h),(u+.4*v,y+s*l,h),.09,rng.choice(('Rohr rot','Rohr blau','Rohr grün')),n=8)
            else:
                b.block(u,y+.1*l,z+.3*frei,.55*v,.45*l,.6*frei,rng.choice(('Blech weiß','Blech grau','Blech blau')))
    for _ in range(nx):
        u, v = rng.uniform(x-.45*w,x+.45*w), y+rng.choice((-.42,.42))*l
        b.tube((u,v,.05),(u,v,hoch*rng.uniform(.6,1.05)),rng.choice((.022,.03,.042)),rng.choice(ROHRE),n=6)
    if treppe:
        u = x+treppe*(w/2+.24)
        for k in range(stufen):
            v0, v1 = (y-.42*l,y+.42*l) if k%2 == 0 else (y+.42*l,y-.42*l)
            b.tube((u,v0,hub*k+.02),(u,v1,hub*(k+1)-.01),.05,'Rost',n=4)
            b.tube((u+treppe*.055,v0,hub*k+.15),(u+treppe*.055,v1,hub*(k+1)+.12),.008,rail,n=3)
        for v in (-.42*l,.42*l):
            b.tube((u,y+v,0),(u,y+v,hoch+.1),.022,m,n=4)


def ofen(b, x, y, rng, haus):
    """A cracking furnace: the radiant box on legs, the narrower convection bank above it and a stack of its own."""
    w, l = .74, 1.5
    for s in (-1,1):
        for t in (-.6,0,.6):
            b.block(x+.31*s,y+t,.22,.07,.07,.44,'Stahl')
    b.block(x,y,1.3,w,l,1.76,haus)
    for i in range(5):
        b.block(x,y,.56+.37*i,w+.06,l+.06,.036,'Stahl')
    for u in (-.25,0,.25):
        b.block(x+u,y,1.3,.032,l+.04,1.74,'Stahl')
    for t in (-.5,-.17,.17,.5):
        b.block(x,y+t,1.3,w+.04,.032,1.74,'Stahl')
    for u in (-.125,.125):
        for z in (.66,1.03):
            b.block(x+u,y-l/2-.003,z,.05,.02,.05,GLUT)
    def kasten(a, c, z):
        return [(x-a,y-c,z),(x+a,y-c,z),(x+a,y+c,z),(x-a,y+c,z)]
    rings(b,[kasten(.37,.72,2.18),kasten(.22,.46,2.46),kasten(.22,.46,3.12),kasten(.1,.1,3.4)],haus)
    for z in (2.62,2.84,3.06):
        b.block(x,y,z,.5,.97,.03,'Stahl')
    lathe(b,x,y,[(3.36,.115),(4.55,.1)],'Alu matt',11)
    lathe(b,x,y,[(4.3,.112),(4.4,.112)],'Lack rot',11)
    lathe(b,x,y,[(4.5,.112),(4.56,.112)],'Flansch',11)
    trommel(b,(x,y-.62,2.92),(x,y-.02,2.92),.105,'Alu',10)
    for u in (-.24,-.12,0,.12,.24):                         # the quench lines
        rohr(b,[(x+u,y-.62,2.14),(x+u,y-.62,2.62),(x+.4*u,y-.56,2.84)],.026,'Alu',5)
    for z in (.44,1.2,2.2):
        b.block(x,y-l/2-.13,z,w+.18,.22,.024,'Rost')
        gelaender(b,[(x-w/2-.09,y-l/2-.24),(x+w/2+.09,y-l/2-.24)],z+.012)
        licht(b,x-.22,y-l/2-.25,z+.17)
        licht(b,x+.22,y-l/2-.25,z+.17)
    buehne(b,x,y,.11,3.78,0,tau,breit=.13,lampen=1)


def kugel(b, x, y, r, *, m='Tank', a=-.9):
    """A pressure sphere on its ring of legs, with a stair that winds up to the top."""
    c = 1.3*r
    lathe(b,x,y,[(c+r*sin(t),max(.03,r*cos(t))) for t in (radians(-90+15*i) for i in range(13))],m,20)
    for k in range(10):
        w, v = k*tau/10, (k+1)*tau/10
        p, q = (x+.98*r*cos(w),y+.98*r*sin(w)), (x+.98*r*cos(v),y+.98*r*sin(v))
        b.tube((*p,0),(*p,c),.042*r+.012,m,n=7)
        b.tube((*p,.08),(*q,.75*c),.009,'Stahl',n=3)
        b.tube((*p,.75*c),(*q,.08),.009,'Stahl',n=3)
    lathe(b,x,y,[(c-.022,1.014*r),(c+.022,1.014*r)],'Stahl',20)
    weg = []
    for i in range(23):
        t = i/22
        h = 2.3*r*1.0*t
        q = r+.09 if h < c else sqrt(max(.0,(r+.07)**2-(h-c)**2))
        weg.append((x+max(q,.26*r)*cos(a+2.6*t),y+max(q,.26*r)*sin(a+2.6*t),max(.03,h)))
    rohr(b,weg,.036,'Rost',4)
    rohr(b,[(u,v,z+.12) for u,v,z in weg],.008,'Geländer',3)
    buehne(b,x,y,.03,2.31*r,0,tau,breit=.27*r,lampen=2)
    b.vertical(x,y,2.28*r,2.55*r,.03,'Rohr rot',n=6)


def tank(b, x, y, r, h, *, m='Tank', a=-1.9, fein=True, n=22):
    """A storage tank with a low cone roof, a winding stair and a rail around the rim."""
    lathe(b,x,y,[(0,r),(h,r)],m,n,caps=False)
    lathe(b,x,y,[(h-.05,1.02*r),(h,1.02*r),(h+.13*r,.06)],'Dach hell',n)
    lathe(b,x,y,[(.45*h,1.012*r),(.45*h+.025,1.012*r)],'Stahl',n)
    if not fein:
        return
    weg = [(x+(r+.05)*cos(a+1.5*t),y+(r+.05)*sin(a+1.5*t),.03+t*(h-.02)) for t in (i/9 for i in range(10))]
    rohr(b,weg,.034,'Rost',4)
    rohr(b,[(u,v,z+.12) for u,v,z in weg],.008,'Geländer',3)
    ring = [(x+.99*r*cos(k*tau/12),y+.99*r*sin(k*tau/12)) for k in range(13)]
    gelaender(b,ring,h,.1,feld=9.)
    licht(b,x+1.03*r*cos(a+1.5),y+1.03*r*sin(a+1.5),h+.2)
    b.vertical(x,y,h+.1*r,h+.1*r+.12,.03,'Stahl',n=6)


def silo(b, x, y, n, r, h, *, m='Alu'):
    """Hoppers for plastic pellets, side by side on a steel table."""
    for i in range(n):
        u = x+(i-(n-1)/2)*2.06*r
        lathe(b,u,y,[(.3,.12*r),(.3+1.1*r,r),(h,r),(h+.3*r,.3*r)],m,12)
        for s in (-.7,.7):
            for t in (-.7,.7):
                b.tube((u+s*r,y+t*r,0),(u+s*r,y+t*r,.3+1.2*r),.03,'Stahl',n=4)
    w = n*2.06*r
    b.block(x,y,h+.34*r+.02,w,.55*r,.03,'Rost')
    gelaender(b,[(x-w/2,y-.27*r),(x+w/2,y-.27*r)],h+.34*r+.03)
    for i in range(n):
        licht(b,x+(i-(n-1)/2)*2.06*r,y-.3*r,h+.34*r+.2)


def halle(b, x, y, w, l, h, wand, rng, *, dach='Dach', lueftung=3, band='Blech grau'):
    """A production hall: clad walls, a parapet, and fans, ducts and coolers on its flat roof."""
    b.block(x,y,h/2,w,l,h,wand)
    b.block(x,y,h+.02,w+.07,l+.07,.1,band)
    b.block(x,y,h+.074,w-.09,l-.09,.016,dach)
    for _ in range(lueftung):
        u, v = x+rng.uniform(-.4,.4)*w, y+rng.uniform(-.34,.34)*l
        art = rng.random()
        if art < .4:
            lathe(b,u,v,[(h+.08,.07),(h+.24,.07),(h+.25,.1),(h+.31,.1)],'Stahl',9)
        elif art < .75:
            b.block(u,v,h+.2,rng.uniform(.3,.55),.3,.24,rng.choice(('Blech weiß','Alu matt','Blech grau')))
        else:
            rohr(b,rund([(u-.5,v,h+.1),(u-.5,v,h+.32),(u+.4,v,h+.32),(u+.4,v,h+.1)],.1,3),.06,'Alu',7)


def schornstein(b, x, y, h, r, *, m='Beton', ringe=4, rauch=0.):
    """A tall stack with warning bands, two galleries and red lights."""
    k = 14
    def q(z):
        return r*(1-.4*(z/h)**.8)
    stufen = [0.]+[h*(1-.078*(ringe*2-1-i)) for i in range(2*ringe)]
    for i,(p,c) in enumerate(zip(stufen,stufen[1:])):
        zwischen = [(p+(c-p)*j/3,q(p+(c-p)*j/3)) for j in range(4)] if i == 0 else [(p,q(p)),(c,q(c))]
        lathe(b,x,y,zwischen,m if i == 0 else ('Lack rot','Lack weiß')[(i+1)%2] if i < 2*ringe else m,k,caps=i == 2*ringe-1)
    for z in (.62*h,.965*h):
        buehne(b,x,y,q(z),z,0,tau,breit=.13,lampen=0,pfosten=False,rail='Geländer hell')
        for a in (.6,2.7,4.8):
            licht(b,x+(q(z)+.13)*cos(a),y+(q(z)+.13)*sin(a),z+.03,.05,HINDERNIS)
    b.tube((x,y-r-.02,0),(x,y-q(h)-.03,.96*h),.018,'Leiter',n=4)
    if rauch:
        b.plumes = getattr(b,'plumes',[])
        b.plumes.append((x,y,.985*h,.7*q(h),rauch))


def kuehlturm(b, x, y, h, rauch=0.):
    """The waisted shell of a cooling tower on its ring of raking legs."""
    k = 32
    kontur = ((.07,.4),(.2,.345),(.35,.297),(.5,.264),(.64,.247),(.75,.244),(.87,.254),(1.,.272))
    lathe(b,x,y,[(z*h,r*h) for z,r in kontur],'Beton hell',k,caps=False)
    lathe(b,x,y,[(h,.272*h),(1.006*h,.262*h),(.93*h,.249*h),(.8*h,.236*h)],'Beton dunkel',k,caps=False)
    for i in range(22):
        a, c = i*tau/22, (i+(.5,-.5)[i%2])*tau/22
        b.tube((x+.435*h*cos(a),y+.435*h*sin(a),0),(x+.4*h*cos(c),y+.4*h*sin(c),.078*h),.011*h,'Beton',n=4)
    lathe(b,x,y,[(0,.47*h),(.028*h,.47*h),(.03*h,.445*h)],'Beton dunkel',k)
    for i in range(6):
        a = i*tau/6-.4
        licht(b,x+.276*h*cos(a),y+.276*h*sin(a),1.005*h,.055,HINDERNIS)
    if rauch:
        b.plumes = getattr(b,'plumes',[])
        b.plumes.append((x,y,.95*h,.24*h,rauch))


def zellenkuehler(b, x, y, n, rng):
    """A row of cooling cells: louvred walls and a fan stack on each."""
    w = .8*n
    b.block(x,y,.42,w,.95,.84,'Blech creme')
    b.block(x,y,.14,w+.03,.98,.2,'Rost')
    b.block(x,y,.86,w+.08,1.03,.05,'Beton')
    for i in range(n):
        u = x+(i-(n-1)/2)*.8
        lathe(b,u,y,[(.88,.32),(1.0,.29),(1.16,.31)],'Tank',14,caps=False)
        lathe(b,u,y,[(1.05,.285),(1.06,.285)],'Rost',14)


# --- Setting the parts on their ground ----------------------------------------------------

def luft(d):
    """The air in front of the works: every row a step paler."""
    return float(np.interp(d,(18.,24.,31.,41.,54.),(0.,.05,.13,.22,.3)))


def stellen(b, name, s, o, dreh=0., *, haze=None, flut=0., lean=.5):
    """Place a batch in the works. Its plumes keep the distance of their stacks."""
    x, d = werk(s,o)
    a, z = dreh-ALPHA, boden(x,d)
    rauch, b.plumes = getattr(b,'plumes',[]), []
    haze = luft(d) if haze is None else haze
    bd.put(b,'Werk • '+name,x,d,z,a,haze=haze,flood=flut)
    for i,(u,v,h,r,hoch) in enumerate(rauch):
        bd.plume(f'Werk • {name} {i}',x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a),z+h,hoch,mouth=r,lean=lean,haze=min(.4,haze+.05),
                 seed=3+i+round(7*s),paint=False,wide=.16)


def flach(b, x, y, w, l, m, z=.022):
    """A road or yard laid on the ground."""
    b.block(x,y,z-.012,w,l,.024,m)


# --- The Rhine ---------------------------------------------------------------------------

group('10  •  Rhein')

# Everything under way, as (x, d, heading in degrees, length, strength of the wake).
fahrt = dict(Schubverband=(3.3,-8.2,167.,13.8,.9),Containerschiff=(-8.6,-26.2,-11.,17.4,.9),Wasserschutz=(5.4,-20.,24.,2.3,.8),
             Frachter=(23.4,-4.6,167.,12.6,.8),Ausflug=(-19.8,12.4,146.,7.4,.6),Motorboot=(19.6,-20.6,-14.,1.9,.7))


def strom():
    """Grey-green river water. Foam, gusts and the path of light below the sun are painted on the mesh."""
    g = bd._Graph(material('Fjord'))
    nt, bs = g.nt, g.bs
    nt.nodes['Bump'].inputs['Distance'].default_value = .022
    bs.inputs['Roughness'].default_value, bs.inputs['Metallic'].default_value = .11, .36
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = color('294a45'), color('5c837a')
    def feld(label, art='Fac'):
        return g.node('Attribute',attribute_name=label).outputs[art]
    def korn(scale, low, high):
        at = g.node('VectorMath',feld('Ort','Vector'),scale,operation='MULTIPLY').outputs[0]
        return g.node('MapRange',g.node('TexNoise',at,None,1.,2.8).outputs[0],low,high,0.,1.).outputs[0]
    g.set(bs.inputs['Base Color'],g.blend(feld('Wind'),ramp.outputs[0],color('a3b7ac')))
    pfad = g.blend(g.daily({p: float(p == 'dawn') for p in ('dawn','day','evening','dusk','night')}),feld('Abend'),feld('Morgen'))
    g.set(bs.inputs['Emission Strength'],g.math('MULTIPLY',pfad,korn((1.5,4.6,1.),.5,.64)))
    for frame,phase in moments:
        key(bs.inputs['Emission Color'],'default_value',color('ffc583',dict(dawn=.6,evening=1.5,dusk=.2).get(phase,0.)),frame)
    weiss = g.node('BsdfDiffuse',color('f4faf8')).outputs[0]
    spitzen = g.math('SMOOTH_MIN',g.math('MULTIPLY',feld('Schaum'),korn((2.6,3.4,1.),.3,.62)),
                     g.math('MULTIPLY',feld('Schaum'),korn((8.,11.,1.),.34,.6)),.1)
    end = nt.nodes['Material Output'].inputs['Surface']
    g.set(end,g.node('MixShader',spitzen,bs.outputs[0],weiss).outputs[0])
    d = np.concatenate([np.arange(-47.,-33.,.7),np.arange(-33.,13.,.28),np.arange(13.,42.1,.65)])
    n = 236
    X = np.array([lens.reach(v)+4. for v in d])[:,None]*np.linspace(-1.,1.,n+1)
    D = np.broadcast_to(d[:,None],X.shape)
    auf = (X < ZUNGE-.7) & (D < oben(X)-.9) & (D > unten(X)+.9)
    land = (D > links(X)+.9) | (D < insel(X)-1.2) | auf
    Z = .011*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.007*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D))
    schaum, fein = np.zeros(X.shape), np.interp(D,(-34.,-33.,12.,14.),(.7,.22,.22,.6))
    for x,y,grad,l,kraft in fahrt.values():
        t = radians(grad)
        s, v = (X-x)*cos(t)+(D-y)*sin(t), (D-y)*cos(t)-(X-x)*sin(t)
        b = .1*l
        weit = np.maximum(0.,.42*l-s)
        bug = np.exp(-((np.abs(v)-.5*b-.2*weit)/(fein*.7+.045*weit))**2)*np.exp(-weit/(.42*l))*(s < .47*l)
        heck = np.exp(-(v/(np.maximum(fein,.36*b)+.05*np.maximum(0.,-s-.4*l)))**2)*np.exp(-np.maximum(0.,-s-.5*l)/(.36*l+1.))*(s < -.46*l)
        schaum = np.maximum(schaum,kraft*np.maximum(.62*bug,.8*heck))
        Z += .025*kraft*bug
    for rand_ in (np.abs(D-insel(X)-.5),np.where(X < ZUNGE+.5,np.minimum(np.abs(D-oben(X)-.7),np.abs(D-unten(X)+.7)),9.)):
        schaum = np.maximum(schaum,.42*np.exp(-(rand_/.3)**2)*np.clip(.5+np.sin(1.3*X+.7*D)*np.cos(.6*X-.4*D),0.,1.))
    U = X*np.array([lens.scale(v,WASSER) for v in d])[:,None]
    boe = np.clip(.5+1.6*bd._fractal(.13*X+.05*D,.33*D-.06*X,31,3),0.,1.)
    felder = dict(Schaum=np.clip(schaum,0.,1.),Wind=np.clip(.06+.34*boe+.004*np.maximum(0.,D),0.,.5),
                  **{label:np.exp(-((U-at)/(.75+.028*np.maximum(0.,8.-D)))**2)*np.interp(D,(-40.,-22.,2.,12.),(.12,.75,1.,1.))
                     for label,at in (('Abend',sunset),('Morgen',sunrise))})
    trocken = land[:-1,:-1] & land[1:,:-1] & land[1:,1:] & land[:-1,1:]
    i, j = np.nonzero(~trocken)
    q = i*(n+1)+j
    ecken = np.stack((q,q+1,q+n+2,q+n+1),1)
    benutzt = np.zeros(X.size,bool)
    benutzt[ecken.ravel()] = True
    neu = np.cumsum(benutzt)-1
    orte = np.stack((X.ravel(),D.ravel(),(WASSER+Z).ravel()),1)[benutzt]
    ob = mesh('Rhein',[xyz(*p) for p in orte.tolist()],[tuple(f) for f in neu[ecken].tolist()],'Fjord',True)
    for label,werte in felder.items():
        ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',werte.ravel()[benutzt].astype(np.float32))
    ob.data.attributes.new('Ort','FLOAT_VECTOR','POINT').data.foreach_set('vector',(orte*(1.,1.,0.)).astype(np.float32).ravel())


strom()

# --- Banks ---------------------------------------------------------------------------------

group('11  •  Ufer')
surface('Uferwiese','86a04c',.92,texture=('5f7c37',(.42,.42,.42),.02))
surface('Hafengras','82984f',.92,texture=('62793c',(.6,.6,.6),.02))
surface('Steinwurf','9b9488',.9,texture=('5d584f',(2.6,2.6,2.6),.05))
surface('Kiesweg','d2c4a6',.92,texture=('b5a688',(2.2,2.2,2.2),.006))


def hang(t):
    """Height of the near bank t metres back from the water."""
    return float(np.interp(t,(-1.3,-.2,1.4,2.4,5.,12.,46.),(WASSER-.5,WASSER-.02,.0,.12,.28,.4,.5)))


def insel_z(x, d):
    t = float(insel(x))-d
    return hang(t)+(.03*sin(.6*x)*cos(.45*d) if t > 2.4 else 0.)


def ufer_nah():
    zeilen = [1.3+45.*(j/60)**1.35 for j in range(61)]
    def punkt(i, j):
        x = -34+68*i/136
        d = float(insel(x))-zeilen[j]
        return xyz(x,d,insel_z(x,d))
    grid_mesh('Bank',136,60,lambda i,j: punkt(136-i,j),'Uferwiese')
    b, r = city_parts(), Random(3)
    linie = bahn([(x,float(insel(x))) for x in range(-36,37,4)],.5)
    ziehen(b,linie,[(-1.45,.0),(-.2,WASSER-.02),(1.3,WASSER-.5)],'Steinwurf')
    for q in linie:
        for _ in range(3):                                # rubble along the edge of the water
            o = r.uniform(-1.4,.5)
            k = r.uniform(.07,.2)
            x, d = neben((q[0]+r.uniform(-.25,.25),q[1],q[2]),o)
            stein(b,x,d,hang(-o),k,r)
    b.draw('Uferböschung',0,0,0)
    b = city_parts()
    ziehen(b,WEG,[(-.55,.035),(.55,.035)],'Kiesweg',lambda q: insel_z(q[0],q[1]))
    b.draw('Towpath',0,0,0)


def stein(b, x, d, z, k, r):
    n, a = 6, r.uniform(0,tau)
    ring = [(x+k*r.uniform(.8,1.2)*cos(a+i*tau/n),d+k*r.uniform(.8,1.2)*sin(a+i*tau/n)) for i in range(n)]
    rings(b,[[(p,q,z-.5*k) for p,q in ring],[(x+.92*(p-x),d+.92*(q-d),z+.35*k) for p,q in ring],
             [(x+.5*(p-x),d+.5*(q-d),z+.7*k) for p,q in ring]],'Steinwurf')


WEG = bahn([(x,float(insel(x))-5.4) for x in range(-36,37,4)],.6)
ufer_nah()


def zungenboden():
    n, m = 90, 8
    def punkt(i, j):
        x = -62+(ZUNGE-.05+62)*(1-(1-i/n)**1.6)
        a, c = float(unten(x)), float(oben(x))
        return xyz(x,a+(c-a)*j/m,.05)
    grid_mesh('Canal bank',n,m,punkt,'Hafengras')
    b, r = city_parts(), Random(4)
    linie = bahn(zunge,.55,0)
    ziehen(b,linie,[(-.25,.045),(.0,.045),(1.15,WASSER-.45)],'Steinwurf')
    for q in linie:
        for _ in range(2):
            o, k = r.uniform(.1,.95), r.uniform(.05,.13)
            x, d = neben((q[0]+r.uniform(-.2,.2),q[1],q[2]),o)
            stein(b,x,d,.045-1.08*o,k,r)
    b.draw('Neckarspitze • Böschung',0,0,0)


zungenboden()


def linkes_ufer():
    """The quay on the left bank: sheet piles, a concrete coping, fenders and ladders."""
    linie = bahn([(-64.,55.),(-40,38),(-28,29.5),(-20,23.5),(-13.5,18.9),(-9.5,16.2),(-7.,float(links(-7.)))],.8)+[
        (x,float(links(x)),-ALPHA,0.) for x in np.arange(-6.2,60.,.8).tolist()]
    b = city_parts()
    ziehen(b,linie,[(0.,WASSER-.6),(0.,-.02)],'Spundwand')
    ziehen(b,linie,[(-.06,-.08),(-.06,.05),(.2,.05),(.2,-.02)],'Beton')
    for k,q in enumerate(linie[::2]):
        x, d = neben(q,-.05)
        if q[0] > -6.5:
            b.vertical(x,d,WASSER-.3,-.04,.045,'Lack schwarz',n=6)
        if k%3 == 0:
            x, d = neben(q,.1)
            b.vertical(x,d,.05,.13,.035,'Lack schwarz',.05,n=7)
    b.draw('Kaimauer',0,0,0)
    # The ground of the works and of the town, in three strips of air.
    for k,(o0,o1,haze) in enumerate(((.15,9.,0.),(9.,19.,.08),(19.,34.,.17),(34.,62.,.27))):
        def punkt(i, j):
            x, o = -58+116*i/92, o0+(o1-o0)*j/8
            d = min(float(links(x))+o,69.6+.01*o)             # the painted plain takes over at 70 m
            return xyz(x,d,boden(x,d)-.045)
        grid_mesh(('Road bed','Compacted gravel','Service lane','Gravel')[k],92,8,punkt,bd._matter('aaa499',haze,.1,shade=.8,grain=.9,pools=.5))


linkes_ufer()


# --- The works -----------------------------------------------------------------------------

group('12  •  Werk')


def rheinfront():
    """Along the quay: a road, the harbour line with tank wagons, a rack of pipes and trees."""
    b, r = city_parts(), Random(21)
    flach(b,18.,1.75,48.,.74,'Asphalt')
    flach(b,18.,.72,48.,.62,'Pflaster',.02)
    for y in (.6,.83):
        b.block(18.,y,.035,48.,.022,.03,'Stahl')
    for i in range(9):                                      # tank wagons
        x = 1.6+1.36*i
        kesselwagen(b,x,.715,r.choice(('Alu matt','Tank','Lack schwarz','Alu','Rohr grün','Alu matt')))
    for x in (-2.6,9.4,15.2,22.,28.3):
        tankwagen(b,x,1.62 if r.random() < .5 else 1.9,r)
    for x in np.arange(-5.,42.,2.4).tolist():
        b.tube((x,2.28,0),(x,2.28,.98),.016,'Stahl',n=5)
        b.tube((x,2.28,.98),(x,1.98,1.02),.012,'Stahl',n=4)
        licht(b,x,1.96,1.0,.05,SPARK[0])
    stellen(b,'Kai',0,0,haze=0.)
    b = city_parts()
    rohrbruecke(b,(-5.2,0),(40.,0),1.02,r,breite=.74,lagen=2,m='Stahl')
    stellen(b,'Rohrbrücke am Rhein',0,2.75,haze=0.)


def kesselwagen(b, x, y, m):
    b.block(x,y,.115,1.2,.2,.04,'Lack schwarz')
    trommel(b,(x-.5,y,.29),(x+.5,y,.29),.135,m,10)
    b.vertical(x,y,.41,.47,.05,'Stahl',n=7)
    for s in (-.42,-.28,.28,.42):
        b.tube((x+s,y-.11,.085),(x+s,y+.11,.085),.05,'Lack schwarz',n=7)


def tankwagen(b, x, y, r):
    """A road tanker."""
    trommel(b,(x-.36,y,.24),(x+.34,y,.24),.105,'Alu',9)
    b.block(x-.02,y,.12,.8,.17,.04,'Lack schwarz')
    b.block(x+.55,y,.19,.2,.2,.22,r.choice(('Lack rot','Lack blau','Lack weiß','Rohr gelb')))
    b.block(x+.565,y,.25,.18,.17,.07,'cool')
    for s in (-.3,-.18,.32,.58):
        b.tube((x+s,y-.105,.06),(x+s,y+.105,.06),.055,'Lack schwarz',n=7)


def steiger(s, l=3.6):
    """A loading jetty: a deck on piles, dolphins, a footbridge from the quay and the articulated arms."""
    b = city_parts()
    b.block(0,0,.02,l,.7,.09,'Beton')
    for x in (-.42*l,-.14*l,.14*l,.42*l):
        for y in (-.24,.24):
            b.vertical(x,y,WASSER-.5,-.02,.055,'Stahl',n=7)
    gelaender(b,[(-l/2+.03,.32),(l/2-.03,.32)],.065,m='Geländer')
    for x in (-l/2-1.1,l/2+1.1):
        for k in range(3):
            a = k*tau/3+.5
            b.tube((x+.26*cos(a),.26*sin(a),WASSER-.5),(x+.12*cos(a),.12*sin(a),.1),.05,'Stahl',n=6)
        b.vertical(x,0,.08,.17,.2,'Beton',n=8)
        licht(b,x,0,.21,.05,SPARK[0])
    b.block(.38*l,1.12,.05,.26,1.56,.05,'Rost')
    for u in (-.12,.12):
        gelaender(b,[(.38*l+u,.36),(.38*l+u,1.88)],.075,m='Geländer hell')
    for i in range(3):                                        # arms: riser, inner arm, outer arm, counterweight
        x = -.3*l+.42*i
        m = ('Rohr weiß','Rohr gelb','Rohr weiß')[i]
        b.vertical(x,-.05,.06,.86,.04,m,n=7)
        rohr(b,[(x,.24,.72),(x,-.05,.88),(x,-.62,1.28),(x,-.96,.62)],.026,m,6)
        b.block(x,.28,.7,.12,.12,.14,'Lack rot')
    b.block(-.46*l,.05,.24,.3,.42,.36,'Blech weiß')
    b.block(-.46*l,.05,.3,.31,.43,.12,'honey')
    rohr(b,rund([(.02*l,.2,.12),(.02*l,1.2,.14),(.02*l,2.5,.14)],.1),.035,'Alu matt',6)
    rohr(b,rund([(.08*l,.2,.12),(.08*l,1.2,.14),(.08*l,2.5,.14)],.1),.028,'Rohr gelb',6)
    for x in (-.2*l,.1*l,.3*l):
        b.tube((x,.3,.06),(x,.3,.8),.014,'Stahl',n=4)
        licht(b,x,.27,.82,.055,SPARK[1])
    stellen(b,'Steiger',s,-1.9,haze=0.)


def destillation():
    """The heart of the works: nine silver columns that climb to the middle, between open structures full of vessels."""
    b, r = city_parts(), Random(1865)
    flach(b,0,0,7.,5.,'Beton')
    for x,y,h,q,stufe,m,dampf in (
            (-.15,.35,8.7,.5,.62,'Alu',.35),(-1.6,.7,7.4,.42,0.,'Alu',2.8),(1.25,.5,7.9,.37,0.,'Alu warm',.3),(-2.85,.25,5.6,.46,0.,'Alu',None),
            (2.45,.7,6.2,.33,.55,'Alu',.5),(.62,1.8,6.8,.3,0.,'Alu matt',None),(-.9,-.62,4.4,.28,0.,'Alu warm',None),
            (1.95,-.62,3.6,.34,0.,'Tank',None),(-2.2,1.95,6.2,.33,0.,'Alu matt',2.6)):
        kolonne(b,x,y,h,q,r,stufe=stufe,m=m,dampf=dampf,rail=r.choice(('Geländer','Geländer','Geländer hell')))
    for x,y,h in ((-.15,.35,8.7),(1.25,.5,7.9),(-1.6,.7,7.4)):
        licht(b,x,y,h+.2,.06,HINDERNIS)
    stellen(b,'Destillation',-.2,5.75,haze=0.)
    b = city_parts()
    gestell(b,-2.5,-1.35,1.8,1.05,3,.62,r,m='Gerüst blau',nx=3)
    gestell(b,.5,-1.55,1.5,.8,2,.6,r,m='Gerüst grau',nx=3,treppe=0)
    gestell(b,3.05,1.9,1.3,1.1,6,.62,r,m='Gerüst blau',nx=2)
    gestell(b,-.75,1.95,1.5,.9,5,.62,r,m='Gerüst grün',nx=2,treppe=0)
    for y in (-1.25,-1.85):
        trommel(b,(1.75,y,.5),(3.05,y,.5),.2,'Tank' if y > -1.5 else 'Alu',12,.0)
    stellen(b,'Destillation • Gerüste',-.2,5.75,haze=0.)


def spaltanlage():
    """The steam cracker: a row of furnaces, each with its stack, and a rack with fans behind it."""
    r = Random(77)
    b = city_parts()
    flach(b,0,.1,6.6,4.4,'Beton')
    for i in range(6):
        ofen(b,-2.5+1.0*i,0.,r,('Blech creme','Blech weiß')[i in (2,3)])
    stellen(b,'Spaltöfen',6.75,5.2,haze=0.)
    b = city_parts()
    rohrbruecke(b,(-3.1,0),(3.1,0),1.7,r,breite=.9,lagen=3,m='Gerüst grau',kuehler=.96)
    stellen(b,'Spaltöfen • Kühler',6.75,7.3)
    b = city_parts()
    for i in range(7):                                       # gas bottles on their side, heads to the river
        trommel(b,(-2.55+.84*i,-.42,.42),(-2.55+.84*i,.62,.42),.27,'Tank',14,0.)
        gelaender(b,[(-2.55+.84*i,-.4),(-2.55+.84*i,.6)],.69,.09,feld=9.)
    b.block(0,1.02,.32,6.2,.05,.64,'Beton')
    stellen(b,'Gasflaschen',6.75,3.55,haze=0.)


def kugelgas():
    b, r = city_parts(), Random(12)
    flach(b,0,.4,2.3,3.6,'Beton')
    kugel(b,-.56,-.55,.53)
    kugel(b,.6,-.4,.53,a=-1.4)
    tank(b,-.55,1.35,.47,.8)
    tank(b,.55,1.45,.47,.8)
    b.block(0,-1.32,.1,2.3,.05,.2,'Beton')
    stellen(b,'Kugeltanks',-5.,4.95,haze=0.)


rheinfront()
steiger(-3.,3.2)
steiger(4.7)
steiger(19.4)
destillation()
spaltanlage()
kugelgas()

# --- Behind the river front ---

def zweite_reihe():
    r = Random(1913)
    b = city_parts()                                         # behind the spheres: low halls
    halle(b,-.9,0,1.9,2.4,1.25,'Blech weiß',r)
    halle(b,1.05,.3,1.5,1.9,1.55,'Blech blau',r)
    stellen(b,'Hallen Süd',-4.7,11.9)
    b = city_parts()                                         # behind the columns: reactors in their tall frame
    gestell(b,.2,0,3.3,1.5,6,.64,r,m='Gerüst blau',nx=4)
    for x,y,h,q,m,dampf in ((-3.1,.1,6.4,.36,'Alu',2.9),(-2.15,.9,5.,.28,'Alu matt',None),(2.75,.2,6.7,.35,'Alu',.3),(3.6,.6,5.2,.3,'Alu warm',None)):
        kolonne(b,x,y,h,q,r,m=m,dampf=dampf,fein=1)
    stellen(b,'Reaktoren',-1.9,12.3)
    b = city_parts()                                         # behind the furnaces: halls, spheres
    halle(b,0,-1.55,2.5,1.8,1.7,'Blech weiß',r,lueftung=5)
    for x in (-1.7,-.35):
        kugel(b,x,1.7,.58,a=-1.2)
    stellen(b,'Hallen Mitte',1.9,12.6)
    b = city_parts()
    halle(b,0,0,2.3,1.9,1.5,'Blech creme',r)
    kugel(b,-.6,2.,.62,a=-1.2)
    kugel(b,.85,2.1,.62,a=-1.)
    stellen(b,'Hallen am Kühlturm',9.7,12.)
    b = city_parts()
    kuehlturm(b,0,0,6.,3.6)
    stellen(b,'Kühlturm',5.15,13.4)
    b = city_parts()
    zellenkuehler(b,0,0,4,r)
    zellenkuehler(b,0,1.5,4,r)
    stellen(b,'Zellenkühler',2.4,16.8)


def nordteil():
    """Downstream: tanks, a second group of columns, halls and silos, as far as the picture goes."""
    r = Random(1925)
    b = city_parts()
    flach(b,0,0,6.6,4.8,'Beton')
    for x,y,h,q,stufe,m,dampf in ((-2.3,.3,6.2,.4,0.,'Alu',2.8),(-.9,.6,7.6,.42,.6,'Alu',.4),(.35,.2,5.4,.34,0.,'Alu warm',None),
                                  (1.5,.7,6.7,.36,0.,'Alu',.3),(2.6,.2,4.4,.4,0.,'Alu',None),(-1.6,1.7,5.6,.3,0.,'Alu matt',None),(.8,1.8,6.1,.3,0.,'Alu matt',None)):
        kolonne(b,x,y,h,q,r,stufe=stufe,m=m,dampf=dampf)
    gestell(b,-2.,-1.3,1.9,1.,3,.62,r,m='Gerüst grün')
    gestell(b,1.1,-1.4,2.2,.9,2,.62,r,m='Gerüst grau',nx=4,treppe=0)
    stellen(b,'Destillation Nord',13.5,5.8,haze=0.)
    b = city_parts()
    flach(b,0,0,6.8,4.8,'Beton')
    for i in range(4):
        tank(b,-2.4+1.6*i,-1.2,.7,1.05+.12*(i%2),m=('Tank','Tank','Tank creme','Tank')[i])
        tank(b,-2.4+1.6*i,.75,.7,1.35-.1*(i%3),m='Tank')
    b.block(0,-2.15,.12,6.7,.05,.24,'Beton')
    stellen(b,'Tanklager Nord',20.8,5.8,haze=0.)
    b = city_parts()
    for i in range(3):
        kugel(b,-2.+2.*i,-.6,.8,a=-1.+.2*i)
    gestell(b,3.6,.2,1.6,1.4,5,.62,r,m='Gerüst beige',nx=2)
    kolonne(b,5.3,.2,6.4,.4,r,dampf=.3)
    kolonne(b,6.5,.6,5.2,.34,r,m='Alu warm')
    halle(b,9.6,0,4.2,3.2,2.1,'Blech blau',r,lueftung=6)
    stellen(b,'Kugeln Nord',27.2,5.8,haze=0.)
    b = city_parts()
    silo(b,-1.6,0,6,.36,2.7)
    halle(b,2.8,.2,3.3,2.3,2.1,'Blech weiß',r,lueftung=5)
    stellen(b,'Silos',13.6,12.6)
    b = city_parts()
    gestell(b,0,0,3.4,1.5,5,.64,r,m='Gerüst rot',nx=4)
    kolonne(b,2.6,.4,6.8,.4,r,fein=1,dampf=.3)
    kolonne(b,3.7,.2,5.2,.33,r,fein=1,m='Alu warm')
    kolonne(b,-2.6,.2,5.6,.36,r,fein=1)
    stellen(b,'Reaktoren Nord',21.4,12.8)
    b = city_parts()
    halle(b,0,0,4.4,2.6,2.4,'Blech creme',r,lueftung=6)
    for i in range(3):
        tank(b,3.6+1.7*i,0,.74,1.5,fein=False)
    stellen(b,'Hallen Nord',28.6,13.)


def dritte_reihe():
    """The power station with its stacks, and what stands beside it."""
    r = Random(1951)
    b = city_parts()
    schornstein(b,-1.,0,6.3,.27,rauch=2.6)
    schornstein(b,.05,.7,5.6,.24,rauch=2.2)
    halle(b,1.9,.2,2.4,1.8,3.1,'Blech grau',r,lueftung=4)
    halle(b,3.6,0,1.2,1.7,2.3,'Blech weiß',r)
    stellen(b,'Kraftwerk',-6.1,20.4)
    b = city_parts()
    halle(b,-1.9,.2,2.6,1.7,1.7,'Blech blau',r)
    halle(b,2.2,.1,2.5,1.9,2.6,'Blech creme',r)
    stellen(b,'Kesselhaus',2.9,20.8)
    b = city_parts()
    for x,h in ((-2.,5.9),(4.6,6.4),(6.1,5.7)):
        schornstein(b,x,.3,h,.25,rauch=2.6 if x == 4.6 else 0.)
    for x,h,q in ((-.4,5.2,.32),(.5,4.4,.28),(1.5,5.6,.3),(9.4,5.,.3),(10.3,5.8,.32)):
        kolonne(b,x,-.4,h,q,r,fein=0,schritt=1.3)
    halle(b,3.1,-.4,1.8,1.8,2.5,'Blech weiß',r)
    halle(b,7.9,-.2,1.9,1.9,2.2,'Blech blau',r)
    stellen(b,'Kraftwerk Nord',12.6,20.8)
    # Farther back only the outlines count: frames with their windows drawn by the shader, halls, columns and tanks.
    rahmen = [bd.facade(t,.3,.42,pane=(.78,.74),frame=u,glass=('46525b','78868f'),lit=.4,glow=1.5) for t,u in (('8fa0ab','b9c4ca'),('8fa598','bccabd'),('b0a68f','d8cfba'))]
    for reihe,(o,a,c) in enumerate(((27.5,-6.6,30.),(33.5,-9.4,34.),(38.8,-10.4,36.))):
        s, k = a, (.8,.68,.58)[reihe]
        while s < c:
            b = city_parts()
            w = r.uniform(2.6,4.2)*k
            for _ in range(4):
                x, y, art = r.uniform(-.5,.5)*w, r.uniform(-1.,1.)*k, r.random()
                if art < .34:
                    h = r.uniform(3.2,6.)*k
                    kolonne(b,x,y,h,.32*k,r,fein=0,schritt=1.5*k)
                elif art < .56:
                    b.block(x,y,1.5*k,1.3*k,1.1*k,3.*k*r.uniform(.8,1.3),r.choice(rahmen))
                elif art < .82:
                    halle(b,x,y,2.*k,1.5*k,r.uniform(1.,2.)*k,r.choice(('Blech weiß','Blech blau','Blech grau','Blech creme')),r,lueftung=1)
                else:
                    tank(b,x,y,.6*k,1.2*k,fein=False,n=14)
            if r.random() < .2:
                schornstein(b,0,0,6.4*k,.26*k,rauch=0.)
            stellen(b,f'Hinterland {reihe}{round(s)}',s,o)
            s += w+.35


zweite_reihe()
nordteil()
dritte_reihe()

# --- Kurt Schumacher bridge ------------------------------------------------------------------

group('13  •  Kurt-Schumacher-Brücke')
FUSS, RICHTUNG = (-8.5,.9), radians(84.)                        # the pylon, and the deck on its way over the river
surface('Brücke weiß','f0f1ee',.45,.1,texture=('d9dbd8',(1.2,1.2,1.2),.002))
surface('Schiene','8d8f90',.4,.5)
FAHRBAHN = 1.42


def achse(t):
    """The straight part of the deck, t metres beyond the pylon."""
    return FUSS[0]+t*cos(RICHTUNG), FUSS[1]+t*sin(RICHTUNG)


stadtweg = [(-46.,-4.2),(-33.,-6.6),(-22.,-8.4),(-15.,-8.9),(-10.7,-8.1),*(achse(t) for t in (-7.,-5.,0.,5.,10.,15.)),(-6.35,24.),(-5.9,34.),(-5.6,47.)]


def schumacherbruecke():
    ganz, w = bahn(stadtweg,.7), 1.16
    def hoch(q):
        return boden(*q[:2])+float(np.interp(q[1],(18.,34.),(FAHRBAHN,.06)))
    for name,von,bis,haze in (('Kurt-Schumacher-Brücke',-20.,19.,0.),('Hochstraße Nord',19.,33.,.09),('Hochstraße Nord 2',33.,60.,.18)):
        teil = [i for i,q in enumerate(ganz) if von <= q[1] < bis]
        b, weg = city_parts(), ganz[teil[0]:teil[-1]+2]        # one station more, so that the parts meet
        ziehen(b,weg,[(-.5,-.3),(-w,-.2),(-w,.05),(-w+.07,.05),(-w+.07,.0),(w-.07,.0),(w-.07,.05),(w,.05),(w,-.2),(.5,-.3),(-.5,-.3)],'Brücke weiß',hoch)
        for o in (-.66,.66):
            ziehen(b,weg,[(o-.4,.012),(o+.4,.012)],'Asphalt',hoch)
        ziehen(b,weg,[(-.2,.014),(.2,.014)],'Beton',hoch)
        for o in (-.13,-.05,.05,.13):
            ziehen(b,weg,[(o-.008,.024),(o+.008,.024)],'Schiene',hoch)
        for o in (-w+.03,w-.03) if von < 30. else ():
            for h in (.1,.16):
                ziehen(b,weg,[(o-.006,h),(o+.006,h),(o+.006,h-.012),(o-.006,h-.012),(o-.006,h)],'Geländer hell',hoch)
        for k,q in enumerate(weg):
            if k%5 == 2:
                for o in (-w+.03,w-.03):
                    x, d = neben(q,o)
                    z = hoch(q)
                    b.tube((x,d,z+.04),(x,d,z+.62),.012,'Stahl',n=4)
                    u, v = neben(q,.78*o)
                    b.tube((x,d,z+.62),(u,v,z+.64),.01,'Stahl',n=4)
                    b.block(u,v,z+.63,.06,.06,.03,SPARK[1])
            nass = float(oben(q[0]))-.6 < q[1] < float(links(q[0]))+.6 or q[1] < float(unten(q[0])) if q[0] < ZUNGE else False
            if k%6 == 0 and not nass and hoch(q)-boden(*q[:2]) > .5 and hypot(q[0]-FUSS[0],q[1]-FUSS[1]) > 2.4:
                for o in (-.5,.5):
                    x, d = neben(q,o)
                    b.tube((x,d,boden(x,d)-.3),(x,d,hoch(q)-.24),.12,'Beton',n=8)
            if k%8 == 4:                                      # traffic
                for o,m in ((-.66,wuerfel.choice(LACK)),(.66,wuerfel.choice(LACK))):
                    if wuerfel.random() < .62:
                        wagen(b,*neben(q,o),hoch(q)+.012,q[2]+(pi if o > 0 else 0.),m)
        bd.put(b,name,0,0,0,haze=haze)
    # The pylon: x runs along the deck to Ludwigshafen, y across it.
    b = city_parts()
    spitze_z, gabel = 10.2, 7.8
    for s in (-1,1):
        rings(b,[[(-a,s*y-c,z),(a,s*y-c,z),(a,s*y+c,z),(-a,s*y+c,z)] for z,y,a,c in ((-.3,.74,.21,.14),(FAHRBAHN,.58,.2,.13),(gabel,.1,.16,.095),(gabel+.3,.08,.16,.08))],'Brücke weiß')
    rings(b,[[(-a,-c,z),(a,-c,z),(a,c,z),(-a,c,z)] for z,a,c in ((gabel-.1,.156,.17),(spitze_z,.13,.13))],'Brücke weiß')
    b.block(0,0,FAHRBAHN-.36,.5,1.8,.2,'Beton')
    b.block(0,0,.02,1.,2.3,.34,'Beton')
    licht(b,0,0,spitze_z+.05,.07,HINDERNIS)
    for z,x in ((9.9,13.6),(9.2,9.3),(8.5,5.),(9.8,-5.8),(8.9,-3.3)):
        for o in (-.06,.06):
            b.tube((0,o,z),(x,o*1.1,FAHRBAHN+.02),.022,'Brücke weiß',n=5)
        b.block(x,0,FAHRBAHN+.05,.3,.2,.08,'Brücke weiß')
    b.draw('Pylon',*FUSS,0,RICHTUNG)


LACK = 'Lack weiß','Lack weiß','Lack rot','Lack blau','Lack schwarz','Alu matt','Lack grün','Alu matt'
wuerfel = Random(8)


def wagen(b, x, d, z, a, m, l=.52):
    """A car. x, d is its middle and a its heading."""
    c, s = cos(a), sin(a)
    def quer(u, w, h):
        return [(x+u*c-v*s,d+u*s+v*c,z+h) for v in (-w,w)]
    def schale(reihe, m):
        rings(b,[[p,q,r,t] for p,q,r,t in ((*quer(u0,w,h)[::-1],*quer(u1,w,h)) for u0,u1,w,h in reihe)],m)
    schale([(-.48*l,.48*l,.17*l,.05*l),(-.5*l,.5*l,.19*l,.12*l),(-.49*l,.46*l,.185*l,.2*l)],m)
    schale([(-.44*l,.2*l,.17*l,.2*l),(-.32*l,.06*l,.135*l,.33*l)],'Schiffsglas')
    schale([(-.33*l,.07*l,.14*l,.328*l),(-.31*l,.05*l,.13*l,.345*l)],m)
    for u in (-.3,.3):
        (p,q,_), (v,w,_) = quer(u*l,.2*l,0.)
        b.tube((p,q,z+.075*l),(v,w,z+.075*l),.075*l,'Lack schwarz',n=8)


schumacherbruecke()

# --- The town ----------------------------------------------------------------------------------

group('14  •  Ludwigshafen')


def abstand(weg, x, d):
    return min(hypot(q[0]-x,q[1]-d) for q in weg)


decke = bahn(stadtweg,.6)
hochstrasse = [q for q in bahn(stadtweg,1.) if q[1] > 14.]          # the road on the town side


def frei(x, d):
    """Where the town may stand: behind its river road, off the works and clear of the elevated road."""
    o, s = (d-KAI)*cos(ALPHA)+x*sin(ALPHA), x*cos(ALPHA)-(d-KAI)*sin(ALPHA)
    if d < float(links(x))+1.5 or (s > -5.3-.13*max(0.,o-8.) and o < 41.5 and x > -11.):
        return False
    return d > 45 or abstand(hochstrasse,x,d) > 1.5


def viertel(x, d):
    r = stadt.rng.random()
    if d > 84:
        return 'field' if r < .74 else 'copse' if r < .86 else 'village'
    if d > 66:
        return 'villas' if r < .5 else 'field' if r < .78 else 'copse' if r < .88 else 'quarter'
    if d > 44:
        return 'quarter' if r < .66 else 'villas' if r < .88 else 'park' if r < .95 or x > -14. else 'estate'
    return 'quarter' if r < .74 else ('estate' if x < -12. else 'quarter') if r < .86 else 'park' if r < .95 else 'square'


def museum():
    """Wilhelm Hack Museum: a plain hall behind a long wall of painted tiles in free shapes and strong colours."""
    b, w, h = city_parts(), 2.7, 1.05
    b.block(0,.9,.64,3.,1.7,1.28,'Beton hell')
    b.block(.5,1.1,1.55,1.4,1.1,.6,'Beton hell')
    b.block(0,-.06,.56,w,.06,h,'Lack weiß')
    def feld(punkte, m, tief):
        b.face([(u*w/2,-.094-.004*tief,.05+v*h) for u,v in punkte],m)
    def fleck(u, v, a, c, m, tief, dreh=0.):
        feld([(u+(a*cos(t)*cos(dreh)-c*sin(t)*sin(dreh))/(w/2),v+(a*cos(t)*sin(dreh)+c*sin(t)*cos(dreh))/h) for t in (i*tau/14 for i in range(14))],m,tief)
    for u0,u1,m in ((-1.,-.74,'Lack rot'),(-.3,-.12,'Rohr gelb'),(.42,.56,'Lack blau'),(.86,1.,'Rohr gelb')):
        feld([(u0,.04),(u1,.0),(u1-.03,1.),(u0+.02,.97)],m,0)
    for i,(u,v,a,c,m,t) in enumerate(((-.56,.56,.3,.24,'Lack schwarz',0.),(-.56,.56,.2,.15,'Lack rot',.2),(-.05,.62,.24,.2,'Lack blau',.4),(.2,.4,.36,.26,'Lack schwarz',-.3),
                        (.2,.4,.27,.18,'Rohr grün',-.3),(.7,.6,.27,.25,'Lack rot',0.),(.7,.6,.12,.1,'Lack schwarz',0.),(-.84,.3,.16,.16,'Lack schwarz',0.))):
        fleck(u,v,a,c,m,1+.7*i,t)
    for p,q in (((-.95,.86),(-.42,.14)),((-.36,.1),(.08,.92)),((.3,.94),(.52,.1)),((.55,.12),(.95,.88))):
        feld([(p[0]-.012,p[1]),(q[0]-.012,q[1]),(q[0]+.012,q[1]),(p[0]+.012,p[1])],'Lack schwarz',8)
    return b


def pfalzbau():
    b = city_parts()
    b.block(0,0,.42,3.4,2.2,.84,'Beton hell')
    b.block(0,-1.12,.34,3.1,.06,.5,'honey')
    for i in range(12):
        b.block(-1.55+.282*i,-1.16,.36,.04,.05,.6,'Beton hell')
    b.block(0,-1.1,.72,3.6,.3,.12,'Lack weiß')
    b.block(.5,.35,1.2,1.5,1.2,1.5,'Alu matt')
    return b


def bahnhofspylon():
    """The mast over the main station: an A on spread legs that carries the elevated road."""
    b, h = city_parts(), 5.4
    for s in (-1,1):
        b.tube((0,.78*s,-.2),(0,.05*s,h),.12,'Beton hell',.07,n=6)
    b.block(0,0,.34*h,.16,1.0,.12,'Beton hell')
    b.block(0,0,1.1,8.6,.9,.16,'Beton hell')
    b.block(0,0,1.19,8.6,.8,.03,'Asphalt')
    for k in (1,2,3):
        for s in (-1,1):
            b.tube((0,0,h*(.62+.11*k)),(s*1.35*k,0,1.2),.018,'Brücke weiß',n=4)
    for x in (-3.9,3.9):
        b.block(x,0,.45,.2,.5,1.2,'Beton hell')
    licht(b,0,0,h+.05,.07,HINDERNIS)
    return b


def ebertpark():
    """The two towers at the head of the park, with the low hall between them."""
    b = city_parts()
    for s in (-.78,.78):
        b.block(s,0,.85,.5,.5,1.7,'Tank creme')
        b.block(s,0,1.72,.58,.58,.08,'Tank')
        rings(b,[[(s+a*u,a*v,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,a in ((1.76,.29),(1.95,.2),(2.1,.19),(2.36,.03))],'copper')
        for z in (.45,1.,1.42):
            b.block(s,-.255,z,.12,.02,.24,'cool')
    b.block(0,.05,.45,1.1,.44,.9,'Tank creme')
    rings(b,[[(u*.56,.05+v*.26,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] if not i else [(-.5,.05,z),(.5,.05,z),(.5,.06,z),(-.5,.06,z)] for i,z in enumerate((.9,1.2))],'slate')
    for i in range(4):
        b.block(-.36+.24*i,-.175,.4,.12,.02,.5,'honey')
    return b


for q in hochstrasse[::2]:
    stadt.reserve(*q[:2],2.4,3.4,q[2])
stadt.put(museum(),-11.15,21.3,-.12,name='Wilhelm-Hack-Museum',haze=.06)
stadt.put(pfalzbau(),-14.6,24.6,-.1,name='Pfalzbau',haze=.08)
stadt.put(bahnhofspylon(),-8.3,41.,1.5,name='Pylon am Hauptbahnhof',haze=.14)
stadt.put(ebertpark(),-6.85,57.,.1,name='Ebertpark',haze=.16,flood=.3,scale=1.2)
stadt.put(bd.church(4.2,1,wall='sandstone',roof='slate',head='needle',cap='slate'),-3.3,46.,.9+pi,name='Kirche im Hemshof',flood=.3)
stadt.put(bd.church(4.4,2,wall='sandstone',roof='slate',head='helm',cap='slate'),-17.5,38.,.8,name='St. Ludwig',flood=.3)
stadt.put(bd.skyscraper(5.,1.4,1.,style='ribbon',tone='d8d4ca',pitch=.2,storey=.26),-14.4,36.,.3,name='Hochhaus 1')
stadt.put(bd.skyscraper(4.6,1.2,1.2,style='glass',pitch=.2,storey=.26),-20.5,33.,.4,name='Hochhaus 2')
stadt.put(bd.skyscraper(4.9,2.3,.8,style='slab',tone='e6ded0',pitch=.24,storey=.28),-24.5,43.,.35,name='Hochhaus 3')
stadt.put(bd.church(3.4,1,wall='white',roof='slate',head='onion',cap='copper'),5.2,86.,.7,name='Oggersheim',flood=.3)
stadt.put(bd.tower(2.6,.7,wall='brick',head='tent',sides=8,top=1.4,clock=False),-2.4,64.,.3,name='Wasserturm')
stadt.fill(kinds=viertel,where=frei,fit=True,walls=('b5654c','c47c5e','e8dcc4','ddcdb0','a95a45','efe6d6','cdb79a','d9c4a0'),
           roofs=('8c4c3a','9a5640','74504a','6d6a68','a65a41'),roof=('hip','gable','flat','gable'),floors=(4,4,5,5),slabs=(6,8,11),
           lit=.34,lamps=4,crops=('8f9f55','a7ab58','c0ac62','7d9150','95a35a','b3a35e'),leafy=.9)
stadt.stats()

# --- Horizon ---------------------------------------------------------------------------------

group('15  •  Horizont')
haardt = bd.hills('Haardt',[(-27,1.4),(-22,1.75),(-18.5,1.6),(-15.5,2.05),(-12.6,1.9),(-10.4,2.3),(-8.7,2.75),(-7.7,2.6),(-6.5,3.),(-5.6,2.7),(-4.8,1.8),
                            (-4.2,1.55),(-2.8,2.4),(-1.6,2.15),(0,2.05),(1.7,1.8),(3.1,2.15),(4.6,1.85),(6.2,1.75),(7.6,1.15),(8.5,1.05),(9.8,1.75),(11.6,1.8),(13.6,1.3),
                            (15.6,.9),(18,.62),(21,.5),(27,.45)],d=186.,foot=.4232,haze=.34,woods=('33503f','5b7550'),canopy=.03,lights=36,detail=.75)
bd.hills('Pfälzerwald',[(-27,2.1),(-20,2.5),(-13,2.65),(-9,2.4),(-4.4,2.6),(0,2.65),(5,2.5),(8,2.05),(12,1.85),(17,1.3),(27,.9)],
         d=205.,foot=.4232,haze=.56,sky=.26,detail=.5)
bd.hills('Donnersberg',[(-27,.05),(8,.1),(10.4,.7),(12.2,1.8),(13.4,2.45),(15.2,2.7),(17,2.6),(18.4,2.),(20.2,1.15),(23,.6),(27,.4)],
         d=196.,foot=.4232,haze=.48,sky=.22,detail=.5)
bd.hills('Weinstraße',[(-27,.55),(-19,.65),(-12,.6),(-8.4,.86),(-7.4,.82),(-5,.58),(0,.66),(6,.6),(11,.52),(16,.45),(27,.4)],
         d=172.,foot=.4236,haze=.24,woods=('8a9455','b3ae6c'),canopy=.0,rugged=.2,lights=70,detail=.5)


schlossberg = bd.hills('Schlossberg',[(-27,.05),(-10.4,.1),(-9.3,.75),(-8.3,1.5),(-7.6,1.72),(-6.9,1.45),(-6.,.8),(-5.,.1),(27,.05)],
                      d=178.,foot=.4232,haze=.3,woods=('33503f','5b7550'),canopy=.03,detail=.5)


def horizont():
    x, d, z = schlossberg.crest(-7.6)
    bd.put(bd.castle(.62,.92,wall='sandstone',towers=2,style='fort'),'Hambacher Schloss',x,d-1.,z-.12,.25,haze=.16,flood=.08,paint=True)
    x, d, z = haardt.crest(-6.4)
    bd.put(bd.tv_tower(.9,lattice=True),'Kalmit',x,d-1.,z-.06,haze=.22,paint=True)
    x, d, z = haardt.crest(-2.8)
    bd.put(bd.tower(.5,.16,wall='sandstone',head='merlons',clock=False),'Weinbiet',x,d-1.,z-.04,haze=.24,paint=True)


horizont()

# --- Ships ------------------------------------------------------------------------------------

group('17  •  Schiffe')
for name,tone in (('rot','a8442f'),('blau','2f618f'),('grün','4c7a5a'),('gelb','d3a53c'),('grau','8d959a'),('weiß','dcdcd6'),('braun','7d4a38'),('hellblau','6f9fb6')):
    rippen('Container '+name,tone,bd._shade(tone,.74),.075,.6)
KISTEN = ('rot','blau','grün','gelb','grau','weiß','braun','hellblau','rot','blau')
surface('Salz','efece3',.9,texture=('d8d3c6',(1.4,1.4,1.4),.02))
surface('Deck','7e8a86',.8,texture=('69746f',(1.5,1.5,1.5),.003))
KAHN = (-.5,-.4),(-.48,-.5),(.4,-.5),(.47,-.36),(.5,-.12),(.5,.12),(.47,.36),(.4,.5),(-.48,.5),(-.5,.4)
LEICHTER = (-.5,-.5),(.46,-.5),(.5,-.42),(.5,.42),(.46,.5),(-.5,.5)


def rumpf(b, x, y, l, w, rows, plan=KAHN):
    """A hull in bands of (low, high, size below, size above, finish)."""
    for z0,z1,s0,s1,m in rows:
        rings(b,[[(x+u*l*s,y+v*w*s,z) for u,v in plan] for z,s in ((z0,s0),(z1,s1))],m)


def bullauge(b, x, y, z, l, n, h=.1, q=.6):
    """A row of windows on a wall that faces the side y."""
    for i in range(n):
        b.block(x+l*((i+.5)/n-.5),y,z,q*l/n,.014,h,'honey' if (i*7+n)%3 < 2 else 'Schiffsglas')


def brueckenhaus(b, x, w, z, l=.62, h=.32, hub=0.):
    """A wheelhouse with windows all round, its mast, radar and lights."""
    if hub:
        b.block(x,0,z+hub/2,.8*l,.72*w,hub,'Lack weiß')
        z += hub
    b.block(x,0,z+.2*h,l,w,.4*h,'Lack weiß')
    b.block(x,0,z+.64*h,.95*l,.95*w,.5*h,'Schiffsglas')
    for u in (-.475,.475):
        for v in (-.475,-.16,.16,.475):
            b.block(x+u*l,v*w,z+.64*h,.03,.03,.5*h,'Lack weiß')
    b.block(x,0,z+.94*h,1.14*l,1.1*w,.04,'Lack weiß')
    b.vertical(x-.1*l,0,z+h,z+h+.55,.013,'Lack weiß',n=5)
    b.block(x-.1*l,0,z+h+.3,.035,.36,.03,'Lack weiß')
    b.tube((x-.1*l,-.2,z+h+.42),(x-.1*l,.2,z+h+.42),.009,'Lack weiß',n=3)
    licht(b,x-.1*l,0,z+h+.57,.04,SPARK[2])
    for v,m in ((-.56*w,HINDERNIS),(.56*w,SPARK[4])):
        b.block(x+.2*l,v,z+.8*h,.06,.03,.05,m)


def heck(b, x, w, z, kamin=True, auto=None):
    """The stern: living quarters, wheelhouse, a funnel, a car under its crane and the flag. x is the end of the ship."""
    b.block(x+1.05,0,z+.17,1.5,.8*w,.34,'Lack weiß')
    for s in (-1,1):
        bullauge(b,x+1.05,s*(.4*w+.003),z+.2,1.4,5)
    b.block(x+1.05,0,z+.355,1.62,.88*w,.03,'Lack weiß')
    brueckenhaus(b,x+1.45,.62*w,z+.37)
    gelaender(b,[(x+.3,-.42*w),(x+1.1,-.42*w)],z+.37,.1,'Geländer hell')
    if kamin:
        b.block(x+.62,.18*w,z+.5,.22,.2,.26,'Lack rot')
        b.vertical(x+.62,.18*w,z+.63,z+.72,.04,'Lack schwarz',n=6)
    if auto:
        wagen(b,x+.72,-.17*w,z+.37,0.,auto,.5)
    b.tube((x+.06,0,z),(x-.02,0,z+.52),.01,'Lack weiß',n=4)
    for i,m in enumerate(('Lack schwarz','Lack rot','Rohr gelb')):
        b.block(x-.13,0,z+.49-.055*i,.26,.008,.055,m)


def reling(b, x0, x1, w, z, m='Geländer hell'):
    for s in (-1,1):
        gelaender(b,[(x0,s*.47*w),(x1,s*.47*w)],z,.1,m,.006,.45)


def anker(b, x, w, z):
    """Winches, bollards and the mast at the bow."""
    for s in (-1,1):
        b.tube((x-.3,s*.12*w,z+.06),(x-.3,s*.3*w,z+.06),.055,'Lack schwarz',n=7)
        b.vertical(x-.1,s*.24*w,z,z+.08,.03,'Lack schwarz',n=6)
    b.vertical(x-.18,0,z,z+.55,.012,'Lack weiß',n=4)
    licht(b,x-.18,0,z+.57,.04,SPARK[2])


def ablegen(b, name, z=0.):
    x, d, grad, _, _ = fahrt[name]
    b.draw('Schiff • '+name,x,d,WASSER+z,radians(grad))


def schubverband():
    """A pusher behind two lighters side by side: one with salt, one under its covers."""
    b, r = city_parts(), Random(4)
    for y,m in ((-.7,'Lack schwarz'),(.7,'Lack braun')):
        rumpf(b,2.5,y,11.4,1.36,((-.3,.03,.97,.985,'Lack rot'),(.03,.28,.985,1.,m),(.28,.31,1.004,1.004,'Stahl')),LEICHTER)
        for s in (-1,1):
            b.block(2.2,y+.53*s,.4,9.4,.04,.2,'Lack grün' if y < 0 else 'Gerüst grau')
        for u in (-2.5,6.9):
            b.block(u,y,.4,.04,1.06,.2,'Lack grün' if y < 0 else 'Gerüst grau')
        if y < 0:
            for i in range(6):                                # salt in heaps, as the grab left it
                u = -1.7+1.55*i
                ring = [(cos(k*tau/12)*r.uniform(.86,1.05),sin(k*tau/12)*r.uniform(.9,1.02)) for k in range(12)]
                rings(b,[[(u+.86*q*k,y+.5*q*v,z) for k,v in ring] for q,z in ((1.,.34),(.72,.52),(.36,.68),(.06,.74))],'Salz')
        else:
            for i in range(14):
                b.block(-2.17+.672*i,y,.54+.022*(i%2),.7,1.14,.05,('Gerüst grau','Alu matt')[i%2])
        for u in (-3.,7.6):
            for v in (-.4,.4):
                b.vertical(u,y+v,.3,.39,.035,'Lack schwarz',n=6)
        gelaender(b,[(7.2,y-.62),(8.05,y-.5),(8.05,y+.5),(7.2,y+.62)],.31,.11,'Geländer hell',.006,.4)
        licht(b,7.95,y,.55,.045,SPARK[2])
        b.vertical(7.95,y,.3,.53,.01,'Lack weiß',n=4)
    rumpf(b,-5.75,0,4.9,1.9,((-.3,.04,.96,.98,'Lack rot'),(.04,.36,.98,1.,'Lack blau'),(.36,.41,1.006,1.006,'Lack weiß')),((-.5,-.42),(-.46,-.5),(.5,-.5),(.5,.5),(-.46,.5),(-.5,.42)))
    b.block(-5.5,0,.6,3.2,1.4,.4,'Lack weiß')
    for s in (-1,1):
        bullauge(b,-5.5,s*.704,.63,3.,8,.12)
    b.block(-5.5,0,.815,3.4,1.56,.035,'Lack blau')
    b.block(-4.9,0,1.,1.5,1.1,.34,'Lack weiß')
    for s in (-1,1):
        bullauge(b,-4.9,s*.554,1.02,1.4,4,.11)
    b.block(-4.9,0,1.185,1.64,1.26,.035,'Lack weiß')
    brueckenhaus(b,-4.75,1.,1.2,.8,.34,.12)
    gelaender(b,[(-7.05,-.7),(-5.75,-.7)],.83,.1,'Geländer hell')
    for y in (-.36,.36):
        b.block(-6.5,y,.98,.34,.24,.32,'Lack rot')
        b.vertical(-6.5,y,1.14,1.3,.05,'Lack schwarz',n=7)
    reling(b,-8.1,-3.4,1.9,.41)
    b.tube((-8.1,0,.41),(-8.2,0,.98),.01,'Lack weiß',n=4)
    for i,m in enumerate(('Lack schwarz','Lack rot','Rohr gelb')):
        b.block(-8.32,0,.95-.06*i,.3,.008,.06,m)
    b.vs = [tuple(.84*q for q in v) for v in b.vs]
    ablegen(b,'Schubverband')


def containerschiff():
    b, r, l, w = city_parts(), Random(18), 17.4, 1.46
    rumpf(b,0,0,l,w,((-.4,.02,.955,.98,'Lack rot'),(.02,.34,.98,1.,'Lack blau'),(.34,.39,1.004,1.004,'Lack weiß')))
    b.block(.6,0,.45,13.,1.32,.14,'Gerüst grau')
    for i in range(8):
        for lage in range(r.choice((2,3,3,3,4))):
            for j in range(4):
                if lage > 1 and r.random() < .14:
                    continue
                b.block(-5.05+1.58*i,-.483+.322*j,.53+.31*lage+.155,1.5,.305,.3,'Container '+r.choice(KISTEN))
    heck(b,-l/2,w,.39,auto='Lack rot')
    reling(b,-l/2+.2,-l/2+2.,w,.39)
    anker(b,l/2-.3,w,.39)
    ablegen(b,'Containerschiff')


def tanker(name, s, l, gas, seite='Lack grün'):
    """A tanker at its jetty. A gas tanker carries a row of white pressure vessels, the other one a deck full of pipes."""
    b, w, r = city_parts(), 1.44, Random(len(name))
    rumpf(b,0,0,l,w,((-.4,.02,.955,.98,'Lack rot'),(.02,.3,.98,1.,seite),(.3,.35,1.004,1.004,'Lack weiß')))
    vorn, hinten = l/2-1., -l/2+2.05
    b.block((vorn+hinten)/2,0,.38,vorn-hinten,1.2,.06,'Deck')
    if gas:
        n = 4
        k = (vorn-hinten)/n
        for i in range(n):
            u = hinten+k*(i+.5)
            for y in (-.3,.3):
                trommel(b,(u-.37*k,y,.6),(u+.37*k,y,.6),.27,'Tank',16,.4)
            b.block(u,0,.92,.86*k,.2,.03,'Rost')
            b.vertical(u,0,.86,1.06,.11,'Tank',n=10)
            b.vertical(u,0,1.06,1.1,.125,'Rohr gelb',n=10)
        for y,m in ((-.07,'Rohr gelb'),(.0,'Rohr weiß'),(.07,'Rohr grün')):
            b.tube((hinten,y,.96),(vorn,y,.96),.022,m,n=6)
        gelaender(b,[(hinten,-.12),(vorn,-.12)],.93,.11,'Geländer',.006,.5)
    else:
        for i in range(9):
            u = hinten+(vorn-hinten)*(i+.5)/9
            for y in (-.34,.34):
                b.vertical(u,y,.4,.5,.09,'Rohr rot' if i%3 else 'Rohr weiß',n=9)
            b.tube((u,-.56,.47),(u,.56,.47),.02,'Rohr weiß',n=5)
        for y,m,q in ((-.12,'Rohr weiß',.034),(-.03,'Rohr gelb',.026),(.05,'Rohr weiß',.034),(.14,'Rohr rot',.026)):
            b.tube((hinten,y,.56),(vorn,y,.56),q,m,n=6)
        b.block((hinten+vorn)/2,.27,.6,vorn-hinten,.16,.025,'Rost')
        gelaender(b,[(hinten,.2),(vorn,.2)],.61,.1,'Geländer',.006,.5)
    for y in (-.5,.5):
        b.vertical((hinten+vorn)/2+.4,y,.35,1.,.03,'Rohr gelb',n=6)      # deck cranes
        b.tube(((hinten+vorn)/2+.4,y,.98),((hinten+vorn)/2-.7,y*.6,1.1),.022,'Rohr gelb',n=5)
    heck(b,-l/2,w,.35,auto=r.choice(('Lack weiß','Lack blau')))
    for z in (1.62,1.72):                                     # blue cones: dangerous goods
        b.vertical(-l/2+1.38,.0,z-.09,z,.05,'Lack blau',.005,n=7)
    reling(b,-l/2+.2,l/2-.9,w,.35)
    anker(b,l/2-.3,w,.35)
    x, d = werk(s,-3.12)
    b.draw('Schiff • '+name,x,d,WASSER,pi-ALPHA)


def frachter():
    b, l, w = city_parts(), 12.6, 1.4
    rumpf(b,0,0,l,w,((-.4,.02,.955,.98,'Lack rot'),(.02,.27,.98,1.,'Lack schwarz'),(.27,.33,1.004,1.004,'Rohr gelb')))
    for s in (-1,1):
        b.block(.6,s*.52,.45,9.,.05,.24,'Lack braun')
    for i in range(13):
        b.block(-3.55+.69*i,0,.6+.024*(i%2),.7,1.12,.05,('Alu matt','Gerüst grau')[i%2])
    heck(b,-l/2,w,.33,auto='Lack blau')
    reling(b,-l/2+.2,-l/2+2.,w,.33)
    anker(b,l/2-.3,w,.33)
    ablegen(b,'Frachter')


def ausflugsschiff():
    """The white excursion boat, bound for Speyer."""
    b, r, l, w = city_parts(), Random(5), 7.4, 1.36
    rumpf(b,0,0,l,w,((-.3,.1,.95,.985,'Lack blau'),(.1,.3,.985,1.,'Lack weiß'),(.3,.34,1.012,1.012,'Lack weiß')))
    for z,u0,u1,k in ((.34,-.45,.34,.86),(.72,-.42,.1,.78)):
        c, q = (u0+u1)/2*l, (u1-u0)*l
        b.block(c,0,z+.17,q,k*w,.26,'Schiffsglas')
        b.block(c,0,z+.05,q+.01,k*w+.014,.09,'Lack weiß')
        b.block(c,0,z+.35,q+.1,k*w+.12,.045,'Lack weiß')
        n = round(q/.3)|1
        for i in range(n+1):
            for v in (-1,1):
                b.block(c-q/2+q*i/n,v*(k*w/2+.004),z+.2,.034,.02,.26,'Lack weiß')
        for i in range(0,n,2):
            for v in (-1,1):
                b.block(c-q/2+q*(i+.5)/n,v*(k*w/2+.003),z+.2,.8*q/n,.012,.2,'honey')
    brueckenhaus(b,.16*l,.6*w,.72,.6,.32)
    for i in range(16):
        u, v = (-.38+.028*i)*l, r.choice((-.24,-.1,.1,.24))*w
        b.vertical(u,v,1.09,1.27,.05,r.choice(KLEIDER),.06,n=5)
        b.vertical(u,v,1.27,1.35,.034,'c1845a',.03,n=5)
    gelaender(b,[(-.43*l,-.4*w),(.08*l,-.4*w),(.08*l,.4*w),(-.43*l,.4*w),(-.43*l,-.4*w)],1.09,.13,'Geländer hell',.007,.5)
    b.block(0,-.507*w,.22,.7*l,.012,.04,'Lack rot')
    b.block(0,.507*w,.22,.7*l,.012,.04,'Lack rot')
    ablegen(b,'Ausflug')


def polizeiboot():
    b, l, w = city_parts(), 2.3, .62
    rumpf(b,0,0,l,w,((-.12,.02,.9,.95,'Lack blau'),(.02,.2,.95,1.,'Lack blau'),(.2,.235,1.01,1.01,'Lack weiß')))
    b.block(-.1,0,.31,1.15,.46,.16,'Lack weiß')
    b.block(-.02,0,.45,.72,.42,.15,'Schiffsglas')
    for u in (-.37,.06,.33):
        for v in (-.21,.21):
            b.block(u,v,.45,.04,.03,.15,'Lack weiß')
    b.block(-.02,0,.54,.84,.5,.035,'Lack weiß')
    b.block(.1,0,.585,.07,.3,.05,bd._spark('4a86ff',9.))
    b.vertical(-.2,0,.55,.95,.011,'Lack weiß',n=4)
    b.block(-.2,0,.8,.03,.24,.02,'Lack weiß')
    b.block(-.78,0,.27,.34,.36,.08,'Schiffsglas')
    gelaender(b,[(.55,-.24),(1.05,-.07),(1.05,.07),(.55,.24)],.23,.1,'Geländer hell',.006,.3)
    ablegen(b,'Wasserschutz')


def motorboot():
    b, l, w = city_parts(), 1.9, .56
    rumpf(b,0,0,l,w,((-.12,.02,.9,.95,'Lack weiß'),(.02,.2,.95,1.,'Lack weiß'),(.2,.225,1.01,1.01,'Lack braun')))
    b.block(.05,0,.27,.9,.4,.12,'Lack weiß')
    b.block(.1,0,.36,.5,.36,.1,'Schiffsglas')
    b.block(.08,0,.42,.56,.4,.03,'Lack weiß')
    for u,v,m in ((-.55,-.1,'c0563f'),(-.6,.12,'e9e2d2')):
        b.vertical(u,v,.2,.4,.05,m,.06,n=5)
        b.vertical(u,v,.4,.48,.034,'c1845a',.03,n=5)
    ablegen(b,'Motorboot')


KLEIDER = 'c0563f','e9e2d2','4f7f9f','d9b050','8c9f6a','f3efe6','7a5a86','e08a5a','35506b'
schubverband()
containerschiff()
tanker('Gastanker',4.4,11.8,True)
tanker('Tankschiff',20.,12.4,False,'Lack braun')
frachter()
ausflugsschiff()
polizeiboot()
motorboot()

# --- The point between the Rhine and the Neckar -------------------------------------------------

group('18  •  Neckarspitze')


def lager():
    """The container yard of the harbour in Mannheim: a paved field, stacks and the gantry crane over them."""
    b, r = city_parts(), Random(40)
    ecken = [(-29.,-4.9),(-15.,-6.2),(-13.4,-1.6),(-17.2,4.9),(-29.,11.4)]
    b.face([(*q,.1) for q in ecken],'Pflaster')
    for p,q in zip(ecken,ecken[1:]+ecken[:1]):
        b.face([(*p,.0),(*q,.0),(*q,.1),(*p,.1)],'Beton')
    b.draw('Containerhafen • Platz',0,0,0)
    lage_ = -20.4,.9,radians(-24.)
    b = city_parts()
    for y,x0,n,hoch in ((-3.4,-5.4,6,2),(-1.75,-5.8,7,3),(-1.37,-5.8,7,4),(-.99,-5.8,7,3),(.9,-5.9,6,3),(1.28,-5.9,6,4),(1.66,-5.9,6,2)):
        for i in range(n):
            for lage in range(r.randint(1,hoch)):
                b.block(x0+1.66*i+r.uniform(-.02,.02),y,.1+.33*lage+.165,1.58,.34,.32,'Container '+r.choice(KISTEN))
    b.draw('Containerhafen • Stapel',*lage_[:2],0,lage_[2])
    b = city_parts()                                          # the gantry straddles the stacks
    for y in (-2.5,2.4):
        for x in (-.95,.95):
            b.tube((x,y,.1),(.5*x,y,2.5),.07,'Rohr gelb',n=4)
        b.block(0,y,.2,2.4,.18,.18,'Rohr gelb')
        b.block(0,y,1.4,1.5,.07,.07,'Rohr gelb')
    for x in (-.36,.36):
        b.block(x,.0,2.6,.13,8.2,.2,'Rohr gelb')
    b.block(0,-.8,2.8,.9,.8,.22,'Lack weiß')
    b.block(0,-1.6,2.32,.3,.34,.3,'Schiffsglas')
    for x in (-.25,.25):
        b.tube((x,-.8,2.6),(x,-.8,1.92),.01,'Lack schwarz',n=3)
    b.block(0,-.8,1.88,1.5,.3,.06,'Lack rot')
    b.block(0,-.8,1.69,1.58,.33,.32,'Container blau')
    for y in (-3.9,-.0,3.9):
        for x in (-.44,.44):
            licht(b,x,y,2.46,.07,SPARK[1])
    b.draw('Containerhafen • Portalkran',lage_[0]+1.7*cos(lage_[2]),lage_[1]+1.7*sin(lage_[2]),0,lage_[2])
    b = city_parts()
    for x,y,a,m in ((-15.5,-4.2,.1,'Lack rot'),(-15.,-2.9,.2,'Lack blau'),(-17.4,3.4,2.6,'Lack weiß')):
        lastzug(b,x,y,.11,a,m,r)
    halle(b,-15.7,.2,1.8,1.1,.8,'Blech weiß',r,lueftung=1)
    b.draw('Containerhafen • Fahrzeuge',0,0,0)


def lastzug(b, x, d, z, a, m, r):
    """A lorry with a container on its trailer."""
    c, s = cos(a), sin(a)
    def kiste(u, w, l, q, z0, z1, f):
        ecken = [(x+p*c-v*s,d+p*s+v*c) for p,v in ((u-l/2,w-q/2),(u+l/2,w-q/2),(u+l/2,w+q/2),(u-l/2,w+q/2))]
        rings(b,[[(*e,z+z0) for e in ecken],[(*e,z+z1) for e in ecken]],f)
    kiste(-.2,0,1.6,.28,.1,.15,'Lack schwarz')
    kiste(-.25,0,1.5,.31,.16,.47,'Container '+r.choice(KISTEN))
    kiste(.82,0,.3,.3,.08,.44,m)
    kiste(.86,0,.24,.306,.27,.38,'Schiffsglas')
    for u in (-.85,-.7,-.55,.3,.45,.85):
        p, q = (x+u*c+.15*s,d+u*s-.15*c), (x+u*c-.15*s,d+u*s+.15*c)
        b.tube((*p,z+.07),(*q,z+.07),.07,'Lack schwarz',n=8)


def spitze_der_zunge():
    """The harbour light and the board with the nought of the Neckar at the very end of the land."""
    b = city_parts()
    b.vertical(0,0,-.1,.16,.42,'Beton',.38,n=12)
    lathe(b,0,0,[(.16,.17),(.62,.15)],'Lack weiß',14)
    lathe(b,0,0,[(.62,.15),(1.02,.135)],'Lack grün',14)
    lathe(b,0,0,[(1.02,.135),(1.42,.12)],'Lack weiß',14)
    buehne(b,0,0,.1,1.42,0,tau,breit=.14,lampen=0,rail='Geländer hell')
    b.vertical(0,0,1.44,1.66,.085,bd._spark('9affc0',10.),n=9)
    lathe(b,0,0,[(1.66,.12),(1.7,.12),(1.8,.02)],'Lack grün',10)
    b.block(0,-.165,.36,.1,.03,.24,'Lack grün')
    b.draw('Hafenfeuer',-5.35,-4.9,.05,.35)
    b = city_parts()
    for x in (-.2,.2):
        b.block(x,.03,.4,.05,.05,.8,'Stahl')
    b.block(0,0,.84,.58,.035,.7,'Lack weiß')
    n, a, c = 18, (.1,.15), (.17,.235)
    for i in range(n):
        p, q = i*tau/n, (i+1)*tau/n
        b.face([(a[0]*cos(p),-.0215,.84+c[0]*sin(p)),(a[1]*cos(p),-.0215,.84+c[1]*sin(p)),(a[1]*cos(q),-.0215,.84+c[1]*sin(q)),(a[0]*cos(q),-.0215,.84+c[0]*sin(q))],'Lack schwarz')
    b.draw('Neckarkilometer',-7.5,-7.3,.05,.12)


lager()
spitze_der_zunge()

# --- Cranes on the quay --------------------------------------------------------------------------

def hafenkran(s, dreh, m='Rohr gelb'):
    """A slewing crane on its portal, with a lattice jib and a grab."""
    b = city_parts()
    for x in (-.55,.55):
        for y in (-.5,.5):
            b.tube((x,y,0),(.5*x,.5*y,1.35),.06,m,n=4)
            b.block(x,y,.07,.24,.12,.14,'Lack schwarz')
    for y in (-.5,.5):
        b.block(0,y,.45,.98,.05,.07,m)
    b.block(0,0,1.4,.8,.8,.12,m)
    b.vertical(0,0,1.46,1.62,.24,'Stahl',n=12)
    c, si = cos(dreh), sin(dreh)
    def dreht(u, v, z):
        return u*c-v*si, u*si+v*c, z
    def kiste(u, v, z, l, w, h, f):
        rings(b,[[dreht(u+p*l/2,v+q*w/2,z+t*h/2) for p,q in ((-1,-1),(1,-1),(1,1),(-1,1))] for t in (-1,1)],f)
    kiste(-.15,0,1.9,1.2,.56,.5,m)
    kiste(-.75,0,1.85,.3,.7,.5,'Beton dunkel')
    kiste(.46,-.2,2.,.3,.3,.44,'Schiffsglas')
    fuss, kopf = [(.4,-.16,2.05),(.4,.16,2.05),(.2,0.,2.35)], [(3.6,-.05,4.5),(3.6,.05,4.5),(3.55,0.,4.62)]
    punkte = [[dreht(*(p+(q-p)*i/9 for p,q in zip(a,e))) for i in range(10)] for a,e in zip(fuss,kopf)]
    for kante in punkte:
        b.tube(kante[0],kante[-1],.032,m,n=4)
    for i in range(9):
        for k in range(3):
            b.tube(punkte[k][i],punkte[(k+1)%3][i+1],.011,m,n=3)
    b.tube(dreht(-.1,0,2.26),dreht(-.35,0,3.4),.04,m,n=4)
    b.tube(dreht(-.35,0,3.4),dreht(3.55,0,4.6),.014,'Lack schwarz',n=3)
    b.tube(dreht(-.35,0,3.4),dreht(-.75,0,2.1),.014,'Lack schwarz',n=3)
    b.tube(dreht(3.6,0,4.5),dreht(3.6,0,1.5),.01,'Lack schwarz',n=3)
    x, y, _ = dreht(3.6,0,0)
    lathe(b,x,y,[(1.12,.2),(1.36,.19),(1.52,.03)],'Lack rot',8)
    licht(b,*dreht(3.6,0,4.68),.06,HINDERNIS)
    licht(b,*dreht(.5,.3,2.4),.07,SPARK[2])
    stellen(b,'Hafenkran',s,.95,haze=0.)


hafenkran(12.2,-.5)
hafenkran(27.4,-2.4,'Rohr blau')

# --- Trees -----------------------------------------------------------------------------------

group('16  •  Bäume')
LAUB = '35582d','4b7530','658f3c','84a446','a0b858','587f3a','8dac50','b4c668','72883f','99ad6c','c9b45a'
kronen = Batch([foliage('Laub '+h,h) for h in LAUB])
zweige, wuchs = city_parts(), Random(1926)
LINDE, AHORN, WEIDE, PAPPEL = (0,1,2,3,4), (5,2,6,7), (5,8,9,7), (0,1,5,2,6)


def tuff(p, r, h, ton, n, blatt=.78):
    """Leaves around the end of a branch, lighter on top."""
    for j in range(n):
        a, u = 2.4*j+wuchs.uniform(-.4,.4), wuchs.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-blatt)
        mid, t = base.lerp(tip,.52)+up*.1*h*blatt, side*r*blatt*wuchs.uniform(.2,.33)
        kronen.face([base,mid-t,tip,mid+t],wuchs.choice(ton[1:] if u > .15 else ton[:2]))
        for _ in range(3):
            q = p.lerp(tip,wuchs.uniform(.35,1.05))
            e = q+(out*.3+side*wuchs.choice((-.42,.42))+up*wuchs.uniform(-.3,.24))*r*blatt
            w = (e-q).cross(up).normalized()*r*blatt*wuchs.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*blatt
            kronen.face([q,m-w,e,m+w],wuchs.choice(ton[1:] if u > -.1 else ton[:2]))


def baum(x, d, h, z, ton=LINDE, breit=1., aeste=20, n=12):
    """A broad crown on a short stem."""
    span = TreeSpan(x,d,z,kronen,zweige)
    zweige.tube((x,d,z-.05),(x,d,z+.42*h),.026*h,'Bark',.015*h,6)
    for j in range(aeste):
        t, a = (j+.5)/aeste, 2.4*j+wuchs.uniform(-.2,.2)
        w = breit*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            zweige.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wuchs.uniform(.17,.21)*(18/aeste)**.36
        tuff(xyz(*c),k*breit,k,ton,n)
    span.finish()


def pappel(x, d, h, z, buschel=54, n=14):
    """A Lombardy poplar."""
    span = TreeSpan(x,d,z,kronen,zweige)
    zweige.tube((x,d,z-.05),(x,d,z+.8*h),.016*h,'Bark',.004*h,6)
    lean = wuchs.uniform(-.02,.02)*h
    for j in range(buschel):
        t, a = (j+.5)/buschel, 2.4*j
        w = h*.075*sin(pi*(.14+.82*t))**.7
        k = h*(34/buschel)**.4
        tuff(xyz(x+w*cos(a)+lean*t,d+w*sin(a),z+h*(.1+.84*t)),.088*k,.075*k,PAPPEL,n,.76)
    span.finish()


def weide(x, d, h, z):
    """A willow by the water, with hanging twigs."""
    span = TreeSpan(x,d,z,kronen,zweige)
    zweige.tube((x,d,z-.05),(x+.03*h,d,z+.4*h),.04*h,'Bark',.026*h,7)
    for j in range(24):
        t, a = (j+.5)/24, 2.4*j+wuchs.uniform(-.2,.2)
        w = h*(.1+.27*sin(pi*(.2+.6*t)))
        c = x+w*cos(a), d+w*sin(a), z+h*(.5+.38*t)
        if j%2 == 0:
            zweige.tube((x+.03*h,d,z+.38*h),c,.012*h,'Bark',.004*h,4)
        tuff(xyz(*c),.15*h,.12*h,WEIDE,6)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        for i in range(3):
            q = xyz(*c)+out*.05*h*(i+1)+side*wuchs.uniform(-.07,.07)*h
            for k in range(4):
                e = q-up*.075*h+out*.006*h
                kronen.face([q,q.lerp(e,.5)-side*.017*h,e,q.lerp(e,.5)+side*.017*h],wuchs.choice(WEIDE))
                q = e+up*.012*h
    span.finish()


def busch(x, d, h, z, ton=LINDE):
    """A shrub, leafy down to the ground and wider than it is tall."""
    span = TreeSpan(x,d,z,kronen,zweige)
    for a in (.4,2.5,4.6):
        zweige.tube((x,d,z-.04),(x+.3*h*cos(a),d+.3*h*sin(a),z+.6*h),.022*h,'Bark',.01*h,4)
    dreh = wuchs.uniform(0,tau)
    n = 12 if h < 1. else 16
    for j in range(n):
        a, t = 2.4*j+dreh, (j+.5)/n
        w = .56*h*sqrt(1-t*t*.92)*(1. if j%3 else .5)
        tuff(xyz(x+w*cos(a),d+w*sin(a),z+h*(.2+.58*t)),.36*h,.3*h,ton,9)
    span.finish()


def pflanzen():
    """Hand the finished trees over to Blender."""
    global zweige
    zweige.draw('Crown clusters • branches',0,0,0)
    zweige = city_parts()
    if kronen.vs:
        kronen.flush('Crown clusters')['breeze'] = .34


def am_ufer(x, t):
    """A place on the near bank, t metres back from the water."""
    d = float(insel(x))-t
    return x, d, insel_z(x,d)


for x,t,h,n in ((6.1,4.1,5.2,54),(7.5,3.8,6.2,58),(8.9,4.2,5.6,54),(10.6,3.8,6.4,54),(12.4,4.3,5.7,48),(14.3,3.9,6.2,48),(20.6,4.1,5.8,46),(22.8,4.3,6.2,46),
                (-11.2,8.6,5.6,42),(-12.7,8.2,6.,42),(-14.3,8.6,6.5,42),(-16.1,8.2,6.1,42),(-18.,8.8,6.4,42)):
    X, D, Z = am_ufer(x,t)
    pappel(X,D,h,Z,n,13)
pflanzen()
for x,t,h in ((-19.9,2.6,2.7),(17.4,2.6,2.8),(25.2,2.7,2.9),(-24.6,2.6,2.9)):
    X, D, Z = am_ufer(x,t)
    weide(X,D,h,Z)
for x in np.arange(-26.,27.,.92).tolist():                    # scrub along the rubble
    if wuchs.random() < .66 and abs(x+2.6) > .9:
        X, D, Z = am_ufer(x+wuchs.uniform(-.3,.3),wuchs.uniform(1.6,2.3))
        busch(X,D,wuchs.uniform(.42,.95),Z,wuchs.choice((LINDE,WEIDE,AHORN)))
pflanzen()
for x,t,h in ((-20.6,15.,4.9),(-9.3,18.2,3.6),(-23.8,12.6,4.6),(13.2,18.6,4.3),(17.4,16.,4.8),(21.4,14.4,5.),(24.8,17.5,4.8)):
    X, D, Z = am_ufer(x,t)
    baum(X,D,h,Z,wuchs.choice((LINDE,AHORN,LINDE)),1.14,44,13)
for x,t,h in ((-7.3,10.4,.95),(-6.6,11.6,1.2),(-7.9,12.3,1.1),(-5.6,12.9,.8),(6.3,9.8,.9),(7.1,10.9,1.15),(5.9,12.,.8),(-3.6,17.2,1.1),(-2.2,18.4,1.3),(-.9,17.6,.9),
              (3.2,17.8,1.25),(4.5,18.8,1.1),(-6.4,17.9,1.3),(7.9,17.,1.2),(9.4,18.2,1.1),(-11.4,17.2,1.1),(-16.,18.2,1.2),(-17.4,16.8,1.05),(.9,20.2,1.2),(-4.9,20.,1.2),(6.2,20.4,1.3)):
    X, D, Z = am_ufer(x,t)
    busch(X,D,h,Z,wuchs.choice((LINDE,WEIDE,AHORN)))
pflanzen()
for x,o,h in ((-5.9,1.5,1.8),(-6.6,-1.2,1.6),(-7.4,3.6,1.7),(-9.6,-1.,1.5),(-11.4,4.6,1.8),(-12.3,5.6,1.9),(-10.9,6.2,1.7)):
    d = float(unten(x))+1.2+max(0.,o+1.2)
    if abstand(decke,x,d) > 1.75:
        baum(x,d,h,.05,wuchs.choice((LINDE,AHORN,WEIDE)),1.05,20,12)
for x in np.arange(-26.,-9.4,1.75).tolist():
    busch(x,float(unten(x))+wuchs.uniform(.35,.6),wuchs.uniform(.5,.8),.05,wuchs.choice((LINDE,WEIDE)))
pflanzen()
for x in np.arange(-32.,-9.,1.3).tolist():
    d = float(links(x))+.95
    if not -13.4 < x < -9.:
        baum(x,d,wuchs.uniform(1.15,1.5),boden(x,d),LINDE,1.05,17,10)
for q in hochstrasse[4:-3:2]:
    for o in (-1.62,1.62):
        x, d = neben(q,o)
        if hypot(x+11.15,d-21.3) > 2.6:
            baum(x,d,wuchs.uniform(.95,1.25),boden(x,d),LINDE,1.,13,9)
for s,o in ((-5.6,2.05),(-4.7,2.1),(-3.8,2.05),(3.2,2.05),(10.9,2.1),(11.9,2.05),(17.2,2.1),(24.4,2.05),(25.3,2.1)):
    x, d = werk(s,o)
    baum(x,d,wuchs.uniform(.75,1.),0.,LINDE,1.,14,9)
pflanzen()

# --- The near bank ------------------------------------------------------------------------------------

group('19  •  Friesenheimer Insel')
city_pantiles('Ziegel','a2573d','74392a',rib=.075,course=.05)
surface('Putz hell','efe2c6',.85,texture=('ddcdac',(.9,.9,.9),.008))
surface('Laden','55705a',.6,texture=('435a48',(3,3,3),.003))
surface('Holz','8d6b4a',.8,texture=('6c4f35',(2.5,2.5,2.5),.006))
surface('Haut','c98f68',.8)
for name,tone in (('Halm 0','6f8a3e'),('Halm 1','93a850'),('Halm 2','b3bd68'),('Halm 3','c8c07c'),('Mohn','cf4630'),('Margerite','f6f2e4'),('Hahnenfuß','ecc53c'),('Salbei','6f63a8'),
                  ('Wolle','e9e0cc'),('Wolle dunkel','5a4c41')):
    surface(name,tone,.9)


def orderstation():
    """The old landing house at the end of the island: two storeys, a hipped roof, shutters and a flight of steps."""
    b, w, l, h = city_parts(), 3.,1.9, 1.5
    b.block(0,0,.08,w+.1,l+.1,.36,'Beton')
    b.block(0,0,.26+h/2,w,l,h,'Putz hell')
    for z in (.98,.26+h):
        b.block(0,0,z,w+.07,l+.07,.05,'Lack weiß')
    def ring(a, c, z):
        return [(-a,-c,z),(a,-c,z),(a,c,z),(-a,c,z)]
    rings(b,[ring(w/2+.2,l/2+.2,.3+h),ring(w/2+.2,l/2+.2,.35+h),ring(w/2-l/2+.05,.02,1.25+h)],'Ziegel')
    for x in (-.75,.75):
        b.block(x,-.62,.62+h,.42,.6,.34,'Putz hell')
        b.block(x,-.928,.63+h,.22,.02,.22,'Schiffsglas')
        rings(b,[[(x-.27,-.98,.78+h),(x+.27,-.98,.78+h),(x+.27,-.2,.78+h),(x-.27,-.2,.78+h)],[(x-.02,-.98,.96+h),(x+.02,-.98,.96+h),(x+.02,-.2,.96+h),(x-.02,-.2,.96+h)]],'Ziegel')
    for z in (.6,1.36):
        for i in range(5):
            x = -1.16+.58*i
            if z < 1. and i == 2:
                b.block(0,-l/2-.01,.55,.3,.04,.58,'Laden')
                b.block(0,-l/2-.22,.19,.6,.44,.12,'Beton')
                b.block(0,-l/2-.34,.1,.7,.68,.1,'Beton')
                b.block(0,-l/2-.2,.95,.62,.44,.04,'Laden')
                continue
            b.block(x,-l/2-.004,z,.25,.02,.4,'Lack weiß')
            b.block(x,-l/2-.012,z,.2,.02,.35,'honey' if (2*i+round(z))%5 < 3 else 'Schiffsglas')
            for v in (-.034,.034):
                b.block(x+v,-l/2-.02,z,.012,.02,.36,'Lack weiß')
            for v in (-.19,.19):
                b.block(x+v,-l/2-.014,z,.12,.03,.4,'Laden')
        for y in (-.5,.2,.7):
            for v in (-1,1):
                b.block(v*(w/2+.004),y,z,.02,.25,.4,'Lack weiß')
                b.block(v*(w/2+.012),y,z,.02,.2,.35,'Schiffsglas')
    b.block(.35,.3,1.3+h,.2,.2,.6,'Beton')
    X, D, Z = am_ufer(-13.8,12.4)
    b.draw('Orderstation',X,D,Z-.04,.12)
    b = city_parts()                                           # the garden: fence, gate, tables under parasols
    def zaun(p, q):
        n = max(1,round(hypot(q[0]-p[0],q[1]-p[1])/.16))
        for i in range(n):
            x, d = p[0]+(q[0]-p[0])*i/n, p[1]+(q[1]-p[1])*i/n
            b.block(x,d,insel_z(x,d)+.15,.05,.03,.34,'Lack weiß')
        for k in (.1,.24):
            b.tube((*p,insel_z(*p)+k),(*q,insel_z(*q)+k),.013,'Lack weiß',n=4)
    ecken = [(X-3.9,D-3.),(X+3.6,D-2.6),(X+3.9,D+1.9),(X-3.7,D+1.5)]
    zaun(ecken[0],(X-.6,D-2.83)); zaun((X+.5,D-2.77),ecken[1]); zaun(ecken[1],ecken[2]); zaun(ecken[3],ecken[0])
    for x,d,m in ((X+2.5,D-1.4,'Lack rot'),(X+2.9,D+.4,'Lack weiß'),(X-2.6,D-1.6,'Rohr gelb')):
        z = insel_z(x,d)
        b.vertical(x,d,z,z+.62,.012,'Holz',n=5)
        lathe(b,x,d,[(z+.52,.36),(z+.68,.03)],m,8)
        b.vertical(x,d,z+.2,z+.23,.17,'Holz',n=9)
        for k in range(4):
            b.block(x+.28*cos(k*tau/4+.4),d+.28*sin(k*tau/4+.4),z+.07,.09,.09,.13,'Holz')
    b.draw('Orderstation • Garten',0,0,0)


def bank(x, t):
    """A bench with its back to the viewer."""
    b = city_parts()
    for u in (-.2,.2):
        b.block(u,0,.055,.03,.13,.11,'Stahl')
    for v in (-.045,0.,.045):
        b.block(0,v,.12,.5,.035,.018,'Holz')
    for z in (.17,.215):
        b.block(0,-.075,z,.5,.016,.032,'Holz')
    X, D, Z = am_ufer(x,t)
    b.draw('Bank am Weg',X,D,Z,atan2(float(insel(x+1.))-float(insel(x-1.)),2.))


def radler(x, t, richtung, kleid, h=.29, r=Random(3)):
    """A cyclist on the towpath."""
    b = city_parts()
    for u in (-.34*h,.34*h):
        b.tube((u,-.014*h,.2*h),(u,.014*h,.2*h),.2*h,'Lack schwarz',n=11)
        b.tube((u,-.02*h,.2*h),(u,.02*h,.2*h),.15*h,'Halm 1',n=11)
    for p,q in (((-.34,.2),(-.1,.56)),((-.1,.56),(.26,.58)),((.26,.58),(.34,.2)),((-.34,.2),(.02,.22)),((.02,.22),(.26,.56)),((.26,.58),(.24,.72))):
        b.tube((p[0]*h,0,p[1]*h),(q[0]*h,0,q[1]*h),.022*h,'Lack rot' if kleid == 'e9e2d2' else 'Lack blau',n=4)
    for s in (-1,1):
        b.tube((-.1*h,.05*s*h,.7*h),(.1*h,.06*s*h,.54*h),.05*h,'35506b',n=4)
        b.tube((.1*h,.06*s*h,.54*h),(.02*h,.06*s*h,(.26-.08*s)*h),.04*h,'c98f68',n=4)
        b.tube((.04*h,.1*s*h,1.*h),(.24*h,.1*s*h,.72*h),.032*h,kleid,n=4)
    b.tube((-.1*h,0,.66*h),(.04*h,0,1.06*h),.1*h,kleid,.12*h,n=6)
    b.vertical(.07*h,0,1.08*h,1.26*h,.07*h,'c98f68',.075*h,n=6)
    b.vertical(.06*h,0,1.2*h,1.31*h,.085*h,r.choice(('Lack weiß','49342a','Lack rot')),.05*h,n=6)
    X, D, Z = am_ufer(x,t)
    a = atan2(float(insel(x+1.))-float(insel(x-1.)),2.)
    b.draw('Radler',X,D,Z+.035,a+(pi if richtung < 0 else 0.))


def schaf(b, x, d, a, r, dunkel=False):
    k, z, m = r.uniform(.8,1.1), insel_z(x,d), 'Wolle dunkel' if dunkel else 'Wolle'
    c, s = cos(a), sin(a)
    def at(u, v, h):
        return x+k*(u*c-v*s), d+k*(u*s+v*c), z+k*h
    rings(b,[[at(u,q*.062*cos(i*tau/7),.115+q*.058*sin(i*tau/7)) for i in range(7)] for u,q in ((-.115,.45),(-.08,.95),(.03,1.),(.095,.8),(.12,.4))],m)
    tief = r.random() < .6
    b.tube(at(.1,0,.14),at(.17,0,.06 if tief else .19),.026*k,'Wolle dunkel',.018*k,n=5)
    for u in (-.07,.07):
        for v in (-.03,.03):
            b.tube(at(u,v,0.),at(u,v,.09),.01*k,'Wolle dunkel',n=3)


def herde():
    b, r = city_parts(), Random(12)
    plaetze = []
    while len(plaetze) < 26:
        x, t = r.gauss(11.4,2.6), r.gauss(11.6,1.5)
        if 7. < t < 15.6 and all(hypot(x-u,t-v) > .42 for u,v in plaetze):
            plaetze.append((x,t))
            schaf(b,x,float(insel(x))-t,r.uniform(-.9,.9)+(pi if r.random() < .35 else 0.),r,len(plaetze)%13 == 4)
    b.draw('Schafe',0,0,0)


def wiese():
    """Tufts of grass and flowers on the bank. They are painted on the ground, so they stay off the path."""
    b, r = city_parts(), Random(167)
    for _ in range(5200):
        x, t = r.uniform(-29.,29.), 2.5+18.5*r.random()**.8
        if 4.6 < t < 6.2 or abs(x) > 12. and r.random() < .4:
            continue
        d = float(insel(x))-t
        z, h = insel_z(x,d)-.01, r.uniform(.07,.2)
        for _ in range(3):
            u, v, w = x+r.uniform(-.16,.16), d+r.uniform(-.1,.1), r.uniform(-.05,.05)
            b.face([(u-.016,v,z),(u+.016,v,z),(u+w,v,z+h*r.uniform(.7,1.2))],'Halm %d'%r.choice((0,1,1,2,2,3)))
    for _ in range(64):                                       # flowers in drifts
        x, t = r.uniform(-15.,16.), r.choice((r.uniform(2.8,4.4),r.uniform(6.6,16.)))
        m, breit = r.choice(('Mohn','Margerite','Margerite','Hahnenfuß','Hahnenfuß','Salbei')), r.uniform(.4,1.3)
        for _ in range(round(17*breit)):
            u, w = x+r.gauss(0.,breit), t+r.gauss(0.,.34)
            if w < 2.5 or 4.6 < w < 6.2:
                continue
            v = float(insel(u))-w
            z, k = insel_z(u,v)+r.uniform(.08,.18), r.uniform(.03,.05)
            b.face([(u-k,v,z),(u,v-k,z-.004),(u+k,v,z),(u,v+k,z+.01)],m)
    b.draw('Ground cover • Rheinwiese',0,0,0)


def buhne():
    """A groyne of rough stone."""
    b, r = city_parts(), Random(9)
    d0 = float(insel(-2.6))
    for i in range(110):
        t = r.random()
        stein(b,-2.6+.9*t+r.gauss(0.,.34*(1.15-.5*t)),d0-1.+4.4*t,WASSER+.1+r.uniform(-.04,.16)*(1.2-t)+.35*max(0.,.25-t),r.uniform(.11,.24),r)
    b.draw('Buhne',0,0,0)


orderstation()
herde()
wiese()
buhne()
for x in (-7.6,-3.4,1.7,4.6,12.3,17.,-20.4):
    bank(x,4.35)
for x,r_,m in ((-6.3,1,'c0563f'),(-5.5,1,'e9e2d2'),(-1.2,-1,'4f7f9f'),(2.7,1,'d9b050'),(3.5,1,'c0563f'),(9.4,-1,'e9e2d2'),(16.4,1,'8c9f6a'),(17.2,1,'d9b050'),(-14.6,-1,'c0563f'),(-21.,1,'4f7f9f')):
    radler(x,5.2 if r_ > 0 else 5.65,r_,m)


def leute():
    def fuss(x, d, z):
        return insel_z(x,d)
    am = [(x,am_ufer(x,t)[1],0.,n) for x,t,n in ((-7.6,4.36,2),(1.7,4.36,2),(-3.4,4.34,1),(.3,5.5,2),(5.9,5.4,3),(-8.8,5.5,2),(-2.2,2.6,2),(-.2,8.6,3),(-4.6,8.2,2),(13.4,5.5,2),(20.6,5.4,3),(-17.6,5.5,2),
                                                 (-24.,5.4,2),(8.4,9.4,1),(24.6,5.5,2),(-11.2,13.2,2),(-16.2,14.2,3),(-11.6,11.4,3))]
    strollers('Spaziergänger',31,am,KLEIDER,.29,ground=fuss)
    strollers('Neckarspitze • Leute',32,[(-6.1,-6.2,.05,3),(-5.6,-3.9,.05,2),(-8.3,-8.8,.05,2),(-10.6,-.6,.05,2),(-12.2,1.2,.05,3)],KLEIDER,.27)
    r = Random(33)
    kai = []
    for i in range(20):
        x = -10.-1.15*i+r.uniform(-.4,.4)
        d = float(links(x))+r.uniform(.4,1.4)
        kai.append((x,d,boden(x,d),r.choice((1,2,2,3))))
    strollers('Rheinufer • Leute',34,kai,KLEIDER,.25)
    arbeiter = []
    for i in range(16):
        x, d = werk(-4.4+2.5*i+r.uniform(-.8,.8),r.choice((.34,1.2,2.55)))
        arbeiter.append((x,d,0.,r.choice((1,1,2))))
    strollers('Werk • Leute',35,arbeiter,('d9822b','d9b050','e9e2d2','35506b'),.2)


leute()

# --- Lights ----------------------------------------------------------------------------------------

group('20  •  Licht')


def leuchten():
    """Real lamps, few and far between. The hundreds of small lights in the works are lit faces."""
    warm, weiss = 'ffc98a', 'e6efff'
    def im_werk(s, o, z, watt, ton=warm):
        x, d = werk(s,o)
        lamp('Werklicht',xyz(x,d,z),watt,.16,ton)
    for s,o,z,watt,ton in ((-2.9,3.4,1.5,26,warm),(-1.2,3.1,2.6,34,weiss),(.7,3.3,1.7,30,warm),(2.2,3.3,2.9,30,weiss),(-1.9,3.9,5.,30,warm),(.6,4.1,6.2,34,weiss),(2.6,4.4,4.6,24,warm),
                           (4.6,3.2,1.7,24,warm),(6.6,3.2,1.8,24,warm),(8.8,3.2,1.7,24,warm),(-5.,3.,1.,14,weiss),(4.,9.6,3.4,30,weiss),(8.8,9.8,2.4,34,weiss),(5.6,9.2,5.2,30,warm),
                           (11.2,3.4,2.,28,warm),(12.9,3.4,4.,32,weiss),(14.8,3.4,2.2,28,warm),(16.4,3.8,3.8,24,weiss),(19.6,2.9,1.5,22,warm),(22.6,2.9,1.6,22,warm),(26.2,3.,1.6,22,weiss),
                           (-1.6,10.,4.2,30,warm),(12.4,10.4,2.6,26,weiss),(19.8,10.4,3.,28,warm),(-6.2,16.6,2.6,28,warm),(1.6,17.6,2.2,26,warm),(11.4,17.8,2.8,28,warm)):
        im_werk(s,o,z,watt,ton)
    for x in (-3.4,1.4,6.2,11.,15.8,20.6,25.4):               # the quay road, under its own lanterns
        im_werk(x-.2,1.7,.92,7,warm)
    weg = [q for q in bahn(stadtweg,1.) if q[1] < 32.]
    for q in weg[20::5]:
        lamp('Brückenlicht',xyz(q[0],q[1],FAHRBAHN+.6 if q[1] < 20. else boden(*q[:2])+.9),7.,.1,'ffd9a6')
    for x in (-14.4,-18.2,-22.,-26.):
        d = float(links(x))+1.7
        city_lamp(x,d,boden(x,d),1.05,'modern',6.)
    for x in (-10.2,-12.3):
        d = float(links(x))+1.1
        city_lamp(x,d,boden(x,d),.95,'modern',5.)
    for x,y in ((-21.,-1.6),(-17.4,-.6),(-23.,4.)):
        lamp('Hafenlicht',xyz(x,y,2.3),16.,.12,'ffd9a6')
    for x in (-24.4,-19.,-13.,-8.6,-4.4,-.2,4.,8.2,12.6,17.8,23.4):
        X, D, Z = am_ufer(x,4.55)
        city_lamp(X,D,Z,.98,'modern',6.5)
    X, D, Z = am_ufer(-13.8,15.4)
    lamp('Orderstation',xyz(X,D,Z+.8),7.,.1,'ffc57f')


leuchten()
