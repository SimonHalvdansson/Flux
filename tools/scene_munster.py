"""Münster. The gabled Prinzipalmarkt sweeps round the Domburg to St. Lamberti.

The market is one curve: up the left, round to the Rathaus and back to the open spire,
with the green Domplatz on its inner side. About 1:9 at the church. Behind it the old
town, the Promenade, the Aasee and the Münsterland shrink under a low wooded horizon.
"""
from math import hypot, radians
from random import Random
import backdrop as bd
from city_plots import Plots
from civic import frieze, lathe, rings, strollers
from hillside import TreeSpan, aim_camera, foliage, key, moments

pitch, aim = 14., 3.63
sight = radians(pitch)
aim_camera(xyz(0,-focus*cos(sight),aim+focus*sin(sight)),pitch,420)
sc['orbit_target'] = tuple(xyz(0,0,aim))
lens = bd.Lens()


def quader(name, light, dark, course, *, brick=False, rough=.8):
    """Ashlar, brick or roof tiles with courses to scale."""
    m = city_bond(surface(name,light,rough,texture=(dark,(3.1,3.1,5.2),.006)),not brick)
    bond = next(n for n in m.node_tree.nodes if n.type=='TEX_BRICK')
    for slot,size in (('Brick Width',course*2.3),('Row Height',course),('Mortar Size',course*.03)):
        bond.inputs[slot].default_value = size
    return m


quader('Lambertistein','e6d5ae','a89068',.085)
quader('Baumberger','e4cf9c','b89b68',.075)
quader('Baumberger hell','ecdab0','c4aa7a',.075)
quader('Baumberger grau','d8cbb0','a2937a',.075)
quader('Ziegelmauer','b45c42','843a2b',.045,brick=True)
quader('Schlossziegel','c4674a','94452f',.03,brick=True)
surface('Werkstein','f6ead0',.7,texture=('d1bd96',(6,6,8),.004))
surface('Gesims','c9b48a',.76,texture=('97815c',(6,5,8),.005))
surface('Schatten','4a3b34',.8)
surface('Gewölbe','7d6653',.8,texture=('5a4639',(4,4,4),.004))
surface('Kirchenfenster','474b57',.26,.3,('262a35',(9,6,5),.001),.7)
surface('Schalllade','a08d74',.8,texture=('75644f',(4,4,30),.004))
city_bond(surface('Schieferdach','59636f',.5,.12,('3a424e',(5,5,9),.004)),course=.062)
surface('Grünspan','7dac98',.5,.28,('547f70',(5,5,3),.004))
surface('Kupfernaht','669784',.5,.3)
surface('Eisenkäfig','2b2a2f',.45,.6)
surface('Zifferblatt','20242f',.4,.2)
surface('Vergoldung','ffc552',.3,.7,glow=.5)
surface('Schaufenster','ffc67a',.3,.1,('d98b45',(4,4,3),.001),2.2)
city_paving(surface('Kopfsteinpflaster','a8978a',.86,texture=('7a6c65',(9,9,9),.012)),.13,.09,.5)
surface('Pflaster','b3a596',.86,texture=('877a70',(5,5,5),.012))
surface('Rinne','d4c7b0',.8,texture=('a99b85',(6,6,6),.006))
surface('Domplatz','8d9c4b',.9,texture=('5d7536',(2.4,2.4,4),.03))
dach = []
for i,(light,dark) in enumerate((('b9593e','8c4030'),('a54e3a','7b382c'),('bf6b4b','954a35'),
                                 ('8f4a3a','68332a'),('a3644f','764335'))):
    m = surface(f'Hohlziegel {i}',light,.68,texture=(dark,(4,4,6),.006))
    dach.append(city_bond(m,course=.07).name)
putz = {'creme':('eee0bf','d2bd92'),'weiß':('f2ecdc','d6cbb2'),'ocker':('e8c888','c79f5c'),
        'rosé':('e7c4a8','c99b7c'),'grau':('dcd8cc','b5afa1')}
for name,(light,dark) in putz.items():
    surface('Putz '+name,light,.82,texture=(dark,(2.6,2.6,3.1),.004))


class Wand:
    """One elevation. u runs along it, z up and `out` towards the street."""
    def __init__(self, b, x=0., y=0., turn=0.):
        self.b, self.x, self.y, self.c, self.s = b, x, y, cos(turn), sin(turn)

    def at(self, u, z, out=0.):
        return self.x+self.c*u+self.s*out, self.y+self.s*u-self.c*out, z

    def face(self, outline, out, m):
        self.b.face([self.at(u,z,out) for u,z in outline],m)

    def slab(self, outline, front, back, m, edge=None):
        """A plate with its edges, for gables and everything that stands proud of a wall."""
        n = len(outline)
        self.face(outline,front,m)
        vs = [self.at(u,z,o) for o in (front,back) for u,z in outline]
        self.b.add(vs,[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],edge or m)

    def band(self, u, z, w, h, front, m, back=None):
        outline = [(u-w/2,z),(u+w/2,z),(u+w/2,z+h),(u-w/2,z+h)]
        if back is None:
            self.face(outline,front,m)
        else:
            self.slab(outline,front,back,m)

    def rod(self, a, c, r, m, n=4, tip=None):
        self.b.tube(self.at(*a),self.at(*c),r,m,tip,n)


def bogen(w, rise, n=4):
    """Half an arch from the right springing to the crown, mirrored to the left one."""
    r = w/2
    if rise > r*1.02:
        shift = (rise*rise-r*r)/w
        a = atan2(rise,shift)
        side = [((r+shift)*cos(a*i/n)-shift,(r+shift)*sin(a*i/n)) for i in range(n+1)]
    else:
        side = [(r*cos(pi/2*i/n),rise*sin(pi/2*i/n)) for i in range(n+1)]
    return side+[(-u,z) for u,z in side[-2::-1]]


def rippe(f, u, z, w, rise, band, front, back, m, n=4):
    """A moulded arch. The opening stays clear."""
    rows = [[f.at(u+p,z+q,front),f.at(u+s,z+t,front),f.at(u+s,z+t,back),f.at(u+p,z+q,back)]
            for (p,q),(s,t) in zip(bogen(w,rise,n),bogen(w+2*band,rise+band*1.3,n))]
    rings(f.b,rows,m)


def laube(f, w, n, top, wall, trim, *, rise=None, column=False, pier=.1, deep=.15, walk=.48):
    """The arcade: arches on piers, a walkway behind them and the lit shops at its back."""
    span = (w-pier*n)/n
    q = min(.26,span/2) if rise is None else rise
    spring = top-.075-q
    for i in range(n):
        u = w*((i+.5)/n-.5)
        line = [(u+p,spring+z) for p,z in bogen(span,q)][::-1]
        for (a,z),(c,t) in zip(line,line[1:]):
            f.face([(a,z),(c,t),(c,top),(a,top)],0.,wall)
            f.b.face([f.at(a,z),f.at(a,z,-deep),f.at(c,t,-deep),f.at(c,t)],trim)
        rippe(f,u,spring,span,q,.028,.014,-.01,trim)
        light = choose(['Schaufenster','Schaufenster','honey','amber','smoke'])
        f.band(u,.05,span*.92,top*.62,-walk+.01,light)
        f.band(u,.05+top*.4,span*.96,.03,-walk+.016,'Schatten')
        f.band(u,.05,.018,top*.62,-walk+.016,'Schatten')
    for i in range(n+1):
        u = w*(i/n-.5)
        half = pier if 0<i<n else pier/2
        u += 0 if 0<i<n else pier/4*(1 if i==0 else -1)
        if column and 0<i<n:
            f.band(u,spring,half,top-spring,0.,wall,-deep)
            x, y, _ = f.at(u,0,-deep/2)
            lathe(f.b,x,y,[(0,.066),(.06,.07),(.08,.05),(spring-.07,.047),(spring-.05,.052),
                           (spring,.078)],trim,8)
        else:
            f.band(u,0,half,top,0.,wall,-deep)
            f.band(u,spring-.035,half+.02,.035,.012,trim,-deep-.01)
            f.band(u,0,half+.016,.07,.01,'Gesims',-deep-.01)
    f.band(0,0,w,top,-walk,'Gewölbe')
    f.b.face([f.at(-w/2,top,-deep),f.at(-w/2,top,-walk),f.at(w/2,top,-walk),f.at(w/2,top,-deep)],'Schatten')
    f.b.face([f.at(-w/2,.03,.03),f.at(w/2,.03,.03),f.at(w/2,.03,-walk),f.at(-w/2,.03,-walk)],'Gesims')


panes = ('cool','smoke','curtain','cool','smoke','amber','honey','honey','smoke')


def fenster(f, u, z, w, h, r, trim='Werkstein', *, out=0., cross=True, glass=None, sill=True, flach=False):
    """An upright window with a stone frame and a cross of glazing bars. flach is for the side streets."""
    f.band(u,z-.018,w+.044,h+.036,out+.012,trim,None if flach else out)
    f.band(u,z,w,h,out+.016,glass or r.choice(panes))
    if cross:
        f.band(u,z,.014,h,out+.02,trim)
        f.band(u,z+h*.63,w,.014,out+.02,trim)
    if sill and not flach:
        f.band(u,z-.034,w+.07,.02,out+.035,trim,out)


def spitz(f, u, z, w, h, m='Kirchenfenster', trim='Werkstein', *, out=0., lights=2, rise=None):
    """A pointed window: moulded frame, mullions, small arches and a rose in the head."""
    rise = min(.95*w,.48*h) if rise is None else rise
    spring = z+h-rise
    f.face([(u-w/2,z),(u+w/2,z)]+[(u+p,spring+q) for p,q in bogen(w,rise)],out+.006,m)
    band = .1*w
    rippe(f,u,spring,w,rise,band,out+.05,out,trim)
    for s in (-1,1):
        f.band(u+s*(w+band)/2,z,band,spring-z,out+.05,trim,out)
    f.band(u,z-.045,w*1.3,.045,out+.07,trim,out)
    cell = w/lights
    for i in range(1,lights):
        f.band(u+cell*i-w/2,z,.06*w,spring-z+.24*rise,out+.026,trim,out+.006)
    if lights > 1:
        for i in range(lights):
            rippe(f,u+cell*(i+.5)-w/2,spring-.02*h,cell*.84,cell*.7,.07*cell,out+.024,out+.008,trim,3)
        x, y, t = f.at(u,spring+.52*rise,out+.006)
        ring = [(u+.17*w*cos(k*pi/4),t+.17*w*sin(k*pi/4)) for k in range(8)]
        core = [(u+.1*w*cos(k*pi/4),t+.1*w*sin(k*pi/4)) for k in range(8)]
        for k in range(8):
            f.face([ring[k],ring[(k+1)%8],core[(k+1)%8],core[k]],out+.024,trim)


def fiale(b, x, y, z, h, w, m='Werkstein', *, base=.4, turn=pi/4):
    """A pinnacle with a stem, a small gabled collar and a crocketed tip."""
    k = w*.7071
    lathe(b,x,y,[(z,k),(z+base*h,k)],m,4,turn)
    lathe(b,x,y,[(z+base*h,k*1.3),(z+(base+.06)*h,k*1.3),(z+(base+.09)*h,k*.86),(z+h*.97,k*.1)],m,4,turn)
    if h > .3:
        for t in (.3,.55,.78):
            v = z+(base+.09+(.88-base)*t)*h
            q = k*(.92-.8*t)
            lathe(b,x,y,[(v,q),(v+.03*h,q*1.55),(v+.05*h,q*.9)],m,4,turn)
    lathe(b,x,y,[(z+h*.93,k*.1),(z+h*.965,k*.42),(z+h,k*.05)],m,4,turn)


def satteldach(b, a, eave, rise, y0, y1, m, *, lip=.05, ridge='Hohlziegel 3'):
    """A saddle roof with its ridge along y, tiled down to the gutters."""
    k = rise/a
    for s in (-1,1):
        low = (s*(a+lip),eave-lip*k)
        ring = [(low[0],y0,low[1]),(low[0],y1,low[1]),(0,y1,eave+rise),(0,y0,eave+rise)]
        b.face(ring if s>0 else ring[::-1],m)
        b.tube((low[0],y0,low[1]+.004),(low[0],y1,low[1]+.004),.014,'zinc',n=4)
    b.tube((0,y0,eave+rise),(0,y1,eave+rise),.022,ridge,n=5)


def gaube(b, s, y, a, eave, rise, m, r, w=.2):
    """A dormer on the side s of a saddle roof."""
    k = rise/a
    x = a*.62
    z = eave+(a-x)*k
    h = .2
    f = Wand(b,s*x,y,s*pi/2)
    f.band(0,z-.02,w,h,0.,'Putz weiß')
    f.band(0,z+.015,w*.72,h*.7,.006,r.choice(panes))
    back = x-h/k
    for t in (-1,1):
        pts = [(s*x,y+t*w/2,z-.02),(s*x,y+t*w/2,z+h-.02),(s*back,y+t*w/2,z+h-.02)]
        b.face(pts if s*t<0 else pts[::-1],'Putz weiß')
    top = [(s*(x+.04),y-w*.62,z+h-.035),(s*(x+.04),y+w*.62,z+h-.035),
           (s*(back-.06),y+w*.62,z+h+.03),(s*(back-.06),y-w*.62,z+h+.03)]
    b.face(top if s>0 else top[::-1],m)


def umriss(kind, a, g, steps=5):
    """Right half of a gable from the eaves to the top, as (u, z)."""
    if kind == 'staffel':
        s, h = a/(steps-.45), g/steps
        pts = [(a,0)]
        for k in range(steps):
            pts += [(a-k*s,(k+1)*h),(a-(k+1)*s if k<steps-1 else 0.,(k+1)*h)]
        return pts
    if kind == 'volute':
        pts = [(a,0),(a,.06*g)]
        for (u,z),(v,t) in (((.97,.06),(.62,.36)),((.6,.42),(.33,.7))):
            pts += [(a*(v+(u-v)*(1-sin(pi/2*i/5))),g*(z+(t-z)*(1-cos(pi/2*i/5)))) for i in range(6)]
            pts += [(a*v,g*(t+.03)),(a*(v+.04),g*(t+.03)),(a*(v+.04),g*(t+.055))]
        return pts+[(a*.31,g*.86),(a*.36,g*.86),(0,g)]
    if kind == 'bogen':
        # Three steps, each with a half-round shell in the manner of the Weser Renaissance.
        pts = [(a,0),(a,.17*g)]
        for u,v,z in ((1.,.64,.17),(.64,.3,.5)):
            c, q = (u+v)/2, (u-v)/2
            pts += [(a*(c+q*cos(pi*i/6)),g*z+a*q*sin(pi*i/6)*1.05) for i in range(1,6)]
            pts += [(a*v,g*z),(a*v,g*(z+.33))]
        return pts+[(a*.3*cos(pi/2*i/4),g*.83+g*.17*sin(pi/2*i/4)) for i in range(1,5)]
    if kind == 'schweif':
        pts = [(a,0),(a,.08*g)]
        pts += [(a*(1-.62*sin(pi/2*i/7)),g*(.08+.56*(1-cos(pi/2*i/7)))) for i in range(1,8)]
        pts += [(a*.38,g*.7),(a*.44,g*.7),(a*.44,g*.74)]
        return pts+[(a*.4*cos(pi/2*i/5),g*(.76+.24*sin(pi/2*i/5))) for i in range(6)]
    return [(a,0),(a,.05*g),(a*.93,.05*g),(.05*a,g),(0,g)]


def giebelhaus(x, d, rot, w, seed, kind, wall, *, eave=1.72, g=1.1, depth=2.35, arches=3, floors=2,
               axes=3, roof=None, trim='Werkstein', top=.64, back=False):
    """A merchant's house on the Prinzipalmarkt. Its front stands on (x, d) and faces -y.

    back is for houses that turn their garden side to the viewer. Their front stays bare.
    """
    r = Random(seed)
    b = city_parts()
    f = Wand(b)
    a = w/2
    roof = roof or r.choice(dach)
    if back:
        f.band(0,0,w,eave,0.,wall)
    else:
        laube(f,w,arches,top,wall,trim)
        f.band(0,top,w,eave-top,0.,wall)
        f.band(0,top-.02,w,.045,.03,trim,-.02)
        storey = (eave-top)/floors
        cell = w/axes
        for k in range(floors):
            z = top+storey*(k+.2)
            for i in range(axes):
                fenster(f,cell*(i+.5)-a,z,min(.17,cell*.5),storey*.62,r,trim)
            if k:
                f.band(0,top+storey*k-.01,w,.028,.022,trim,-.01)
    f.band(0,eave-.02,w,.05,.04,trim,-.02)
    half = umriss(kind,a,g)
    line = [(u,eave+z) for u,z in half]
    outline = line+[(-u,z) for u,z in (line[-2::-1] if line[-1][0]==0 else line[::-1])]
    f.slab(outline,0.,-.1,wall,trim)
    b.face([f.at(u,z,-.1) for u,z in outline[::-1]],wall)
    # Windows climb into the gable as far as it is wide enough.
    if kind == 'staffel':
        steps = 5
        s, h = a/(steps-.45), g/steps
        for k in range(steps):
            for q in (-1,1) if k<steps-1 else (0,):
                f.band(q*(a-(k+.5)*s),eave+(k+1)*h,s+.02 if q else 2*(a-k*s)+.02,.024,.02,trim,-.12)
                if r.random()<.9 and k%2==0 and q:
                    lathe(b,q*(a-(k+.5)*s),.05,[(eave+(k+1)*h+.02,.036),(eave+(k+1)*h+.07,.036),
                                                 (eave+(k+1)*h+.15,.004)],trim,4,pi/4)
        for q in (-1,1):
            for u,t in ((.33,.62),(.0,.94)) if seed%2 else ((.36,.55),):
                f.band(q*u*a*1.02,eave+.04,.03,g*t-.08,.018,trim,0.) if u or q>0 else None
    if kind in ('volute','bogen','schweif'):
        for z,u in (((.39,.68),(.725,.42)) if kind=='volute' else ((.17,1.),(.5,.66)) if kind=='bogen' else ((.7,.46),)):
            f.band(0,eave+g*z-.015,2*a*u,.03,.03,trim,-.11)
            for q in (-1,1):
                b.vertical(q*a*(u-.05),.05,eave+g*z,eave+g*z+.17,.026,trim,.004,4)
        if kind == 'volute':
            for q in (-1,1):
                for u,z in ((.86,.12),(.53,.475)):
                    b.tube((q*a*u,.0,eave+g*z),(q*a*u,-.022,eave+g*z),.055,trim,n=8)
    if not back:
        for u in (-.2*w,0,.2*w) if w>1.1 else (0,):
            fenster(f,u,eave+.1*g,.145,.22*g+.04,r,trim)
        fenster(f,0,eave+.48*g,.13,.18*g,r,trim)
        b.tube((0,0,eave+.79*g),(0,-.012,eave+.79*g),.055,trim,n=8)
        b.tube((0,-.012,eave+.79*g),(0,-.016,eave+.79*g),.036,'smoke',n=8)
    b.vertical(0,.05,eave+g,eave+g+.13,.018,trim,.004,4)
    # Party walls, back and roof.
    for s in (-1,1):
        q = Wand(b,s*a,depth/2,s*pi/2)
        q.band(0,0,depth,eave,0.,wall)
    p = Wand(b,0,depth,pi)
    p.face([(-a,0),(a,0),(a,eave),(0,eave+g*.8),(-a,eave)],0.,wall)
    if back:
        for k in range(floors+1):
            for u in (-.27*w,.27*w):
                fenster(p,u,.18+k*.55,.17,.31,r,trim)
        fenster(p,0,eave+.12,.15,.25,r,trim)
    satteldach(b,a,eave,g*.8,.09,depth+.04,roof)
    if r.random()<.45:
        gaube(b,-1 if r.random()<.5 else 1,depth*r.uniform(.4,.62),a,eave,g*.8,roof,r)
    u, y = r.choice((-1,1))*a*.32, depth*r.uniform(.68,.86)
    z = eave+g*.8*(1-.32)
    b.block(u,y,z+.17,.12,.15,.5,'Ziegelmauer')
    b.block(u,y,z+.43,.15,.18,.03,'Gesims')
    b.draw('Prinzipalmarkt • Giebelhaus',x,d,0,rot)


def curve(points, n=20):
    """Smooth centre line through the control points, by arc length."""
    path = []
    P = [points[0]]+points+[points[-1]]
    for a,b,c,e in zip(P,P[1:],P[2:],P[3:]):
        for i in range(n):
            t = i/n
            path.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3)
                              for p,q,r,s in zip(a,b,c,e)))
    path.append(points[-1])
    run = [0.]
    for p,q in zip(path,path[1:]):
        run.append(run[-1]+hypot(q[0]-p[0],q[1]-p[1]))

    def at(s, out=0.):
        """Point and heading at s, `out` metres to the right-hand (outer) side."""
        s = min(run[-1]-1e-6,max(0.,s))
        i = sum(v<=s for v in run)-1
        t = (s-run[i])/(run[i+1]-run[i])
        (x,d),(u,v) = path[i],path[i+1]
        h = atan2(v-d,u-x)
        return x+(u-x)*t+out*sin(h),d+(v-d)*t-out*cos(h),h
    at.length = run[-1]
    return at


markt = curve([(-15.2,-62),(-10.6,-53),(-6.,-45.6),(-1.1,-39.4),(3.4,-33.6),(6.8,-27.4),(7.9,-21.4),
               (7.,-15.8),(4.4,-11.9),(.9,-9.3),(-2.1,-6.6),(-3.7,-3.2),(-4.2,.6),(-4.4,3.9),
               (-3.1,6.1),(.5,6.6),(5.4,6.)])
kerb = 1.72


def front(s0, s1, side):
    """Chord between two stations of the building line: centre, turn and width."""
    (x0,d0,_), (x1,d1,_) = (markt(s,side*kerb) for s in (s0,s1))
    if side > 0:
        x0, d0, x1, d1 = x1, d1, x0, d0
    return (x0+x1)/2, (d0+d1)/2, atan2(d1-d0,x1-x0), hypot(x1-x0,d1-d0)


def dachstuhl(b, a, c, half, eave, ridge, m, *, wall=None, lip=.05, seam=None, step=.17, cap=None):
    """A saddle roof with its ridge above the plan line from a to c. seam adds standing seams."""
    length = hypot(c[0]-a[0],c[1]-a[1])
    u, v = (c[0]-a[0])/length, (c[1]-a[1])/length

    def p(s, t, z):
        return a[0]+u*s-v*t, a[1]+v*s+u*t, z
    drop = lip*(ridge-eave)/half
    for q in (-1,1):
        ring = [p(0,q*(half+lip),eave-drop),p(length,q*(half+lip),eave-drop),p(length,0,ridge),p(0,0,ridge)]
        b.face(ring if q<0 else ring[::-1],m)
        if seam:
            n = round(length/step)
            for i in range(1,n):
                b.tube(p(i*length/n,q*(half+lip),eave-drop+.006),p(i*length/n,0,ridge+.006),.009,seam,n=3)
        b.tube(p(0,q*(half+lip),eave-drop),p(length,q*(half+lip),eave-drop),.018,cap or m,n=4)
    b.tube(p(-.01,0,ridge),p(length+.01,0,ridge),.024,cap or m,n=5)
    if wall:
        b.face([p(.03,half,eave),p(.03,-half,eave),p(.03,0,ridge-.02)],wall)
        b.face([p(length-.03,-half,eave),p(length-.03,half,eave),p(length-.03,0,ridge-.02)],wall)


def strebe(b, x, y, turn, w, stages, m, *, top=None, trim='Gesims'):
    """A buttress leaning against (x, y). stages are (height, depth) from the ground up."""
    f = Wand(b,x,y,turn)
    line = [(0.,0.),(stages[0][1],0.)]
    for i,(z,q) in enumerate(stages):
        step = stages[i+1][1] if i+1<len(stages) else 0.
        line += [(q,z),(step,z+(q-step)*1.25)]
    for s in (-1,1):
        ring = [f.at(s*w/2,z,o) for o,z in line]
        b.face(ring if s>0 else ring[::-1],m)
    for i,((o,z),(q,t)) in enumerate(zip(line[1:],line[2:])):
        b.face([f.at(-w/2,z,o),f.at(w/2,z,o),f.at(w/2,t,q),f.at(-w/2,t,q)],m if o==q else trim)
    if top:
        q = stages[-1]
        fiale(b,*f.at(0,0,q[1]/2)[:2],q[0]-.02,top,w*.9,turn=turn+pi/4)


def zifferblatt(f, u, z, r, out):
    """A dark dial with a gilded ring, hours and hands."""
    x, y = f.at(u,z,out)[:2]
    f.rod((u,z,out-.02),(u,z,out),r*1.12,'Werkstein',16)
    f.rod((u,z,out),(u,z,out+.008),r,'Zifferblatt',16)
    for k in range(24):
        a, c = k*pi/12, (k+1)*pi/12
        f.face([(u+r*q*cos(t),z+r*q*sin(t)) for q,t in ((.86,a),(.97,a),(.97,c),(.86,c))],out+.013,'Vergoldung')
        if k%2 == 0:
            f.face([(u+r*q*cos(t),z+r*q*sin(t)) for q,t in ((.62,a-.05),(.8,a-.05),(.8,a+.05),(.62,a+.05))],
                   out+.013,'Vergoldung')
    for a,q,w in ((2.2,.52,.09),(.55,.76,.055)):
        f.face([(u+r*(e*cos(a)-t*sin(a)),z+r*(e*sin(a)+t*cos(a))) for e,t in ((-.1,-w),(q,-w*.4),(q,w*.4),(-.1,w))],
               out+.017,'Vergoldung')


def kaefig(f, u, z, out):
    """One of the three iron cages of 1536."""
    w, h, q = .17, .33, .13
    x, y, _ = f.at(u,0,out+q/2+.03)
    for i in range(5):
        for j in range(4):
            if i in (0,4) or j in (0,3):
                p, t = u+(i/4-.5)*w, out+.03+j/3*q
                f.rod((p,z,t),(p,z+h,t),.0085,'Eisenkäfig')
    for t in (0.,.3,.62,1.):
        for a,c in (((-.5,0),(.5,0)),((.5,0),(.5,1)),((.5,1),(-.5,1)),((-.5,1),(-.5,0))):
            f.rod((u+a[0]*w,z+t*h,out+.03+a[1]*q),(u+c[0]*w,z+t*h,out+.03+c[1]*q),.011,'Eisenkäfig')
    f.band(u,z-.012,w+.02,.024,out+q+.04,'Eisenkäfig',out+.02)
    for k in (-1,1):
        f.rod((u+k*w/2,z+h,out+.03+q/2),(u,z+h+.1,out+.03+q/2),.011,'Eisenkäfig')
    f.rod((u,z+h+.1,out+.03+q/2),(u,z+h+.13,out),.012,'Eisenkäfig')


def bruestung(f, u, z, w, h, m='Werkstein', *, out=0., cells=None):
    """A pierced parapet of small arches."""
    n = cells or max(2,round(w/(.62*h)))
    f.band(u,z+h*.86,w,h*.14,out+.012,m,out-.03)
    f.band(u,z,w,h*.12,out+.012,m,out-.03)
    for i in range(n+1):
        f.band(u+w*(i/n-.5)*(1-.1/n),z+h*.12,w/n*.2,h*.74,out,m,out-.02)
    for i in range(n):
        rippe(f,u+w*((i+.5)/n-.5),z+h*.56,w/n*.62,w/n*.42,.12*w/n,out,out-.018,m,2)


def durchbrochener_helm(b, z0, z1, r0, m='Lambertistein', trim='Werkstein'):
    """The open spire: eight ribs with crockets, and a rose and two bars in every bay."""
    rows = (0.,.125,.245,.36,.47,.575,.675,.77,.86,.94,1.)

    def p(i, t):
        r = .026+(r0-.026)*(1-t)**1.05
        a = (i+.5)*pi/4
        return Vector((r*cos(a),r*sin(a),z0+(z1-z0)*t))
    for j,(t,u) in enumerate(zip(rows,rows[1:])):
        thick = .036-.02*t
        for i in range(8):
            a, c, e, g = p(i,t), p(i+1,t), p(i,u), p(i+1,u)
            b.tube(a,e,thick,m,thick*.92,5)
            b.tube(a,c,thick*.72,trim if j%2==0 else m,n=4)
            out = Vector((a.x,a.y,0)).normalized()
            for k in (.25,.72):
                q = a.lerp(e,k)
                b.tube(q,q+out*thick*1.9+up*.05,thick*.95,trim,thick*.5,4)
            if j < 7:
                mid = (a+c+e+g)/4
                side = (c-a)/2*.62
                rise = ((e+g)/2-(a+c)/2)*.34
                ring = [mid+side*cos(k*pi/3)+rise*sin(k*pi/3) for k in range(6)]
                for k in range(6):
                    b.tube(ring[k],ring[(k+1)%6],.0105,trim,n=3)
                for q,k in ((a,3.5),(c,5.5),(e,2.5),(g,.5)):
                    v = mid+side*cos(k*pi/3)+rise*sin(k*pi/3)
                    b.tube(q,v,.0095,m,n=3)
    lathe(b,0,0,[(z1-.03,.05),(z1+.03,.085),(z1+.07,.03),(z1+.13,.022),(z1+.16,.06),(z1+.2,.02)],trim,8)
    b.vertical(0,0,z1+.18,z1+.44,.011,'Vergoldung',n=4)
    b.block(0,0,z1+.35,.13,.018,.02,'Vergoldung')


def lambertiturm(b, st='Lambertistein', trim='Werkstein'):
    t, z4 = .68, 4.42
    b.block(0,0,.1,1.54,1.54,.2,'Gesims')
    b.block(0,0,z4/2,2*t,2*t,z4,st)
    for z in (1.27,2.5,3.42,z4-.05):
        b.block(0,0,z,2*t+.1,2*t+.1,.055,trim)
        b.block(0,0,z-.045,2*t+.05,2*t+.05,.04,'Gesims')
    for k in range(4):
        a = k*pi/2
        f = Wand(b,t*sin(a),-t*cos(a),a)
        for s in (-1,1):
            strebe(b,*f.at(s*(t-.1),0)[:2],a,.19,((1.2,.4),(2.42,.29),(3.7,.17)),st)
            for z,o in ((1.24,.33),(2.46,.22)):
                fiale(b,*f.at(s*(t-.1),0,o)[:2],z,.62,.11,turn=a+pi/4)
        if k == 3:
            # West portal under a gable.
            spitz(f,0,.04,.52,.95,'Schatten',lights=2)
        elif k != 1:
            spitz(f,0,.36,.5,.82,'Kirchenfenster',lights=3)
        for u in (-.21,.21):
            spitz(f,u,1.42,.3,.98,'Kirchenfenster' if k!=1 else 'Schatten',lights=2)
            spitz(f,u,3.5,.3,.82,'Schalllade',lights=2)
        f.band(0,2.6,.98,.74,.016,trim,0.)
        for s in (-1,1):
            f.band(s*.42,2.66,.1,.62,.022,st)
        zifferblatt(f,0,2.97,.3,.045)
        bruestung(f,0,z4,2*t+.16,.2,out=.08)
    south = Wand(b,0,-t)
    for u,z in ((0,4.1),(-.33,3.62),(.33,3.62)):
        kaefig(south,u,z,.05)
    for x in (-1,1):
        for y in (-1,1):
            fiale(b,x*t,y*t,z4-.1,1.28,.24)
            fiale(b,x*(t+.12),y*(t-.2),z4-.05,.6,.1)
            fiale(b,x*(t-.2),y*(t+.12),z4-.05,.6,.1)

    # The octagon stands open on eight piers, round the lit cabin of the tower keeper.
    z5, r = 6.22, .6
    lathe(b,0,0,[(z4,.27),(5.3,.27),(5.42,.1)],'Gesims',8,pi/8)
    for k in range(8):
        a = k*pi/4
        f = Wand(b,.25*sin(a),-.25*cos(a),a)
        f.band(0,4.86,.1,.24,.008,'honey')
    for k in range(8):
        a = (k+.5)*pi/4
        x, y = r*cos(a), r*sin(a)
        lathe(b,x,y,[(z4,.1),(z4+.1,.085),(z5,.068)],st,6,a)
        lathe(b,x*1.12,y*1.12,[(z4,.05),(z5-.3,.04)],trim,5,a)
        fiale(b,x*1.12,y*1.12,z5-.34,.92,.115,turn=a)
        f = Wand(b,r*.924*sin(k*pi/4),-r*.924*cos(k*pi/4),k*pi/4)
        w = .36
        rippe(f,0,5.64,w-.05,.34,.03,.03,-.05,trim)
        rippe(f,-.08,5.42,.13,.13,.016,.0,-.03,trim,3)
        rippe(f,.08,5.42,.13,.13,.016,.0,-.03,trim,3)
        f.band(0,z4+.16,.025,.98,.01,trim,-.02)
        line = [(u,5.64+z) for u,z in bogen(w-.05,.34)][::-1]
        for (u,z),(v,q) in zip(line,line[1:]):
            f.face([(u,z),(v,q),(v,z5),(u,z5)],.0,st)
        # A gablet over each opening breaks through the parapet.
        for s in (-1,1):
            f.rod((s*.17,5.86,.05),(0,z5+.34,.05),.017,trim)
            for q in (.3,.62):
                f.rod((s*.17*(1-q),5.86+q*(z5+.34-5.86),.05),(s*(.17*(1-q)+.035),5.91+q*(z5+.34-5.86),.05),.018,trim)
        f.rod((0,z5+.3,.05),(0,z5+.46,.05),.022,trim,4,.004)
        f.band(0,z5-.03,.47,.05,.05,trim,-.06)
    durchbrochener_helm(b,z5,9.42,.53)


def lamberti():
    group('11  •  St. Lamberti')
    x0, d0, rot = -1., 0., radians(-14)
    st, trim = 'Lambertistein', 'Werkstein'
    b = city_parts()
    lambertiturm(b)
    bd.put(b,'St. Lamberti • Turm',x0,d0,0,rot,flood=.2)

    b = city_parts()
    a, w, x1, x2, eave, ridge = 1.5, 1.09, .6, 4.96, 2.3, 4.2
    b.block((x1+x2)/2,0,eave/2,x2-x1,2*a,eave,st)
    b.block((x1+x2)/2,0,.09,x2-x1+.1,2*a+.12,.18,'Gesims')
    b.block((x1+x2)/2,0,eave-.03,x2-x1+.08,2*a+.16,.07,trim)
    dachstuhl(b,(x1-.06,0),(x2+.03,0),a,eave,ridge,'Schieferdach',wall=st,lip=.12,cap='zinc')
    for side in (-1,1):
        f = Wand(b,0,side*a,0 if side<0 else pi)
        for k in range(4):
            u = (x1+w*(k+.5))*(-side)
            if side<0 and k in (0,2):
                spitz(f,u,.03,.36,.62,'Schatten',out=.02,lights=2)
                for s in (-1,1):
                    f.rod((u+s*.27,.5,.09),(u,1.04,.09),.022,trim)
                    fiale(b,*f.at(u+s*.29,0,.08)[:2],.3,.62,.09)
                f.face([(u-.25,.52),(u+.25,.52),(u,1.)],.075,st)
                spitz(f,u,1.06,.58,.92,lights=3)
            else:
                spitz(f,u,.58,.58,1.4,lights=3)
            for j in range(5):
                rippe(f,u+(j-2)*.15,2.07,.11,.09,.014,.022,0.,trim,2)
        for k in range(5):
            u = (x1+w*k)*(-side)
            strebe(b,*f.at(u,0)[:2],0 if side<0 else pi,.17,((.95,.4),(1.78,.27)),st,top=1.02)
    for k in range(5):
        for j,h in enumerate((.3,.62)):
            y, z = -(a+.02)*(1-h), eave+(ridge-eave)*h
            u = x1+.55+k*.86+(.43 if j else 0)
            if u < x2-.2:
                b.face([(u-.07,y-.075,z-.06),(u+.07,y-.075,z-.06),(u,y-.075,z+.1)],'Schatten')
                b.face([(u-.1,y-.1,z-.06),(u,y-.1,z+.13),(u,y+.1,z+.13)],'Schieferdach')
                b.face([(u+.1,y-.1,z-.06),(u,y+.1,z+.13),(u,y-.1,z+.13)],'Schieferdach')
    # Choir and the polygonal south chapel with its stair turret.
    c, e2, r2 = .86, 2.2, 3.6
    b.block(5.62,0,e2/2,1.4,2*c,e2,st)
    lathe(b,6.3,0,[(0,.98),(.16,.98),(.18,.93),(e2,.93),(e2+.02,1.),(e2+.07,1.)],st,8,pi/8)
    dachstuhl(b,(4.9,0),(6.32,0),c,e2,r2,'Schieferdach',lip=.1,cap='zinc')
    lathe(b,6.32,0,[(e2+.05,1.03),(r2,.02)],'Schieferdach',8,pi/8)
    b.vertical(6.32,0,r2-.05,r2+.34,.02,'Vergoldung',.008,5)
    for k in range(-1,4):
        f = Wand(b,6.3+.86*sin(k*pi/4),-.86*cos(k*pi/4),k*pi/4)
        spitz(f,0,.5,.36,1.42,lights=2)
        for s in (-1,1):
            strebe(b,*f.at(s*.36,0)[:2],k*pi/4+s*pi/8,.12,((.9,.3),(1.7,.2)),st,top=.8)
    lathe(b,5.42,-1.28,[(0,.72),(.14,.72),(.16,.68),(1.95,.68),(1.97,.74),(2.02,.74)],st,8,pi/8)
    lathe(b,5.42,-1.28,[(2.,.77),(2.87,.02)],'Schieferdach',8,pi/8)
    for k in (-1,0,1):
        f = Wand(b,5.42+.63*sin(k*pi/4),-1.28-.63*cos(k*pi/4),k*pi/4)
        spitz(f,0,.42,.3,1.3,lights=2)
    lathe(b,4.86,-1.68,[(0,.17),(2.5,.17),(2.52,.2),(2.58,.2)],st,8,pi/8)
    lathe(b,4.86,-1.68,[(2.57,.2),(3.12,.01)],'Schieferdach',8,pi/8)
    bd.put(b,'St. Lamberti • Halle und Chor',x0,d0,0,rot,flood=.17)


def rathaus(x, d, rot, w):
    """The Gothic town hall: seven stepped bays between eight pinnacled shafts."""
    b = city_parts()
    f = Wand(b)
    st, trim = 'Baumberger hell', 'Werkstein'
    a, top, eave, depth, crown = w/2, .82, 1.78, 3.3, 3.42
    laube(f,w,4,top,st,trim,rise=.3,column=True,pier=.11,walk=.56)
    f.band(0,top,w,eave-top,0.,st)
    f.band(0,top-.02,w+.05,.05,.045,trim,-.02)
    f.band(0,eave-.05,w+.05,.05,.05,trim,-.02)
    for i in range(4):
        u = w*((i+.5)/4-.5)
        spitz(f,u,.97,.36,.68,'honey' if i in (1,2) else 'Kirchenfenster',trim,lights=2)
    for i in range(5):
        u = w*(i/4-.5)*(.95 if i in (0,4) else 1)
        f.band(u,1.02,.06,.03,.07,trim,0.)
        lathe(b,*f.at(u,0,.045)[:2],[(1.05,.03),(1.2,.036),(1.24,.02),(1.28,.026),(1.31,.012)],'Gesims',6)
        fiale(b,*f.at(u,0,.045)[:2],1.36,.36,.075)
    for j in range(14):
        rippe(f,w*((j+.5)/14-.5),eave-.16,w/14*.66,.07,.012,.02,0.,trim,2)
    # The gable climbs in steps. Its upper edge is open tracery against the sky.
    cell = w/7
    heights = [eave+(crown-eave)*t for t in (.36,.62,.84,1.)]
    outline = [(-a,eave)]
    for i in range(7):
        z = heights[min(i,6-i)]
        outline += [(-a+cell*i,z),(-a+cell*(i+1),z)]
    outline += [(a,eave)]
    f.slab([(-u,z) for u,z in outline],0.,-.11,st,trim)
    b.face([f.at(-u,z,-.11) for u,z in outline[::-1]],st)
    for i in range(7):
        k = min(i,6-i)
        z, u = heights[k], -a+cell*(i+.5)
        n = (1,2,2,3)[k]
        h = (z-eave-.1)/n
        for j in range(n):
            spitz(f,u,eave+.06+j*h,cell*.56,h*.84,'Kirchenfenster' if (i==3 or j==0) and k else 'Schatten',trim,
                  lights=2,rise=cell*.4)
        # Open ogee on top of each step.
        for s in (-1,1):
            f.rod((u+s*cell*.36,z,-.03),(u,z+.26,-.03),.016,trim)
        rippe(f,u,z+.02,cell*.5,cell*.42,.02,0.,-.05,trim,3)
        f.rod((u,z+.24,-.03),(u,z+.36,-.03),.02,trim,4,.004)
        f.band(u,z-.012,cell+.02,.03,.03,trim,-.13)
    for i in range(8):
        u = -a+cell*i
        k = min(i,7-i)
        z = heights[min(k,3)] if k<4 else heights[3]
        lathe(b,*f.at(u*(.985 if i in (0,7) else 1),0,.03)[:2],[(eave-.02,.052),(z+.02,.045)],trim,4,pi/4)
        fiale(b,*f.at(u*(.985 if i in (0,7) else 1),0,.03)[:2],z,.44 if k<2 else .52,.085,base=.25)
    for s in (-1,1):
        q = Wand(b,s*a,depth/2,s*pi/2)
        q.band(0,0,depth,eave,0.,st)
        for j in range(4):
            fenster(q,(j-1.5)*.72,1.,.24,.5,r,trim)
    p = Wand(b,0,depth,pi)
    p.face([(-a,0),(a,0),(a,eave),(0,crown-.12),(-a,eave)],0.,st)
    satteldach(b,a,eave,crown-eave-.12,.1,depth+.05,'Hohlziegel 1',lip=.07)
    for y in (1.,1.9,2.7):
        for s in (-1,1):
            gaube(b,s,y,a,eave,crown-eave-.12,'Hohlziegel 1',r,.24)
    b.draw('Historisches Rathaus',x,d,0,rot)


def stadtweinhaus(x, d, rot, w):
    """Renaissance neighbour of the town hall, with the small arcaded balcony in front."""
    b = city_parts()
    f = Wand(b)
    st, trim = 'Baumberger', 'Werkstein'
    a, top, eave, depth, g = w/2, .74, 1.92, 3., 1.42
    laube(f,w,3,top,st,trim)
    f.band(0,top,w,eave-top,0.,st)
    for z in (top-.02,1.31,eave-.03):
        f.band(0,z,w+.03,.05,.04,trim,-.02)
    for k in range(2):
        for i in range(4):
            fenster(f,w*((i+.5)/4-.5),top+.12+k*.58,.2,.38,r,trim)
    half = umriss('volute',a,g)
    line = [(u,eave+z) for u,z in half]
    outline = line+[(-u,z) for u,z in line[-2::-1]]
    f.slab(outline,0.,-.11,st,trim)
    b.face([f.at(u,z,-.11) for u,z in outline[::-1]],st)
    for z,u in ((.39,.68),(.725,.42)):
        f.band(0,eave+g*z-.02,2*a*u+.06,.045,.045,trim,-.12)
        for q in (-1,1):
            fiale(b,q*a*(u-.03),.04,eave+g*z,.3,.07,base=.2)
    for q in (-1,1):
        fiale(b,q*(a-.05),.04,eave+.03,.36,.08,base=.2)
        for u,z,rr in ((.85,.12,.075),(.53,.475,.06)):
            b.tube((q*a*u,0,eave+g*z),(q*a*u,-.03,eave+g*z),rr,trim,n=9)
            b.tube((q*a*u,-.03,eave+g*z),(q*a*u,-.04,eave+g*z),rr*.45,'Gesims',n=7)
    for u in (-.32,0,.32):
        fenster(f,u*w*.75,eave+.1*g,.16,.3,r,trim)
    for u in (-.14,.14):
        fenster(f,u*w*.9,eave+.45*g,.14,.26,r,trim)
    b.tube((0,0,eave+.84*g),(0,-.02,eave+.84*g),.07,trim,n=9)
    fiale(b,0,.04,eave+g-.02,.3,.07,base=.15)
    # Sentenzbogen: three arches carry a parapet in front of the hall.
    q = Wand(b,0,-.42)
    pw, ph = 1.1, .72
    laube(q,pw,3,ph,st,trim,column=True,pier=.07,deep=.42,walk=.42)
    bruestung(q,0,ph+.02,pw+.05,.19,out=.02)
    for s in (-1,1):
        e = Wand(b,s*pw/2,-.21,s*pi/2)
        e.band(0,.0,.42,ph,0.,st)
        bruestung(e,0,ph+.02,.42,.19,out=.02)
    b.block(0,-.21,ph+.01,pw+.08,.5,.04,trim)
    for s in (-1,1):
        q = Wand(b,s*a,depth/2,s*pi/2)
        q.band(0,0,depth,eave,0.,st)
    p = Wand(b,0,depth,pi)
    p.face([(-a,0),(a,0),(a,eave),(0,eave+g*.8),(-a,eave)],0.,st)
    satteldach(b,a,eave,g*.8,.1,depth+.05,'Hohlziegel 0',lip=.07)
    for y in (.9,1.9):
        for s in (-1,1):
            gaube(b,s,y,a,eave,g*.8,'Hohlziegel 0',r,.22)
    b.draw('Stadtweinhaus',x,d,0,rot)


def dom():
    """St. Paul: two square west towers, two transepts and copper roofs throughout."""
    b = city_parts()
    st, trim, cu = 'Baumberger grau', 'Werkstein', 'Grünspan'

    def vessel(a, c, half, eave, ridge):
        dachstuhl(b,a,c,half,eave,ridge,cu,wall=st,lip=.07,seam='Kupfernaht',cap='Kupfernaht')
    # Towers. The upper storeys carry paired sound arches between flat pilasters.
    for y in (-1.22,1.22):
        b.block(.62,y,1.62,1.22,1.22,3.24,st)
        for z in (.9,1.75,2.5,3.2):
            b.block(.62,y,z,1.3,1.3,.06,trim)
        lathe(b,.62,y,[(3.23,.93),(3.29,.93),(4.98,.02)],cu,4,pi/4)
        for k in range(4):
            c, t = cos(k*pi/2+pi/4), sin(k*pi/2+pi/4)
            b.tube((.62+.93*c,y+.93*t,3.3),(.62,y,4.99),.018,'Kupfernaht',n=4)
            f = Wand(b,.62+.61*sin(k*pi/2),y-.61*cos(k*pi/2),k*pi/2)
            for u in (-.55,-.19,.19,.55):
                f.band(u,.06,.07,3.1,.03,trim,0.)
            for z,h in ((1.86,.52),(2.6,.5)):
                for u in (-.37,0,.37):
                    spitz(f,u,z,.2,h,'Schatten',trim,lights=2 if u==0 else 1,rise=.1)
            spitz(f,0,1.05,.2,.55,'Kirchenfenster',trim,lights=1,rise=.1)
        b.vertical(.62,y,4.95,5.32,.012,'Vergoldung',n=4)
    b.block(.7,0,1.35,1.3,1.3,2.7,st)
    vessel((.1,0),(1.6,0),.66,2.7,3.35)

    def querhaus(x, w, half, eave, ridge, rich):
        b.block(x,0,eave/2,w,2*half,eave,st)
        vessel((x,-half),(x,half),w/2,eave,ridge)
        for s in (-1,1):
            f = Wand(b,x,s*half,0 if s<0 else pi)
            f.face([(-w/2,eave-.02),(w/2,eave-.02),(0,ridge+.06)],.012,st)
            for q in (-1,1):
                f.rod((q*w*.52,eave-.03,.02),(0,ridge+.08,.02),.035,trim)
                strebe(b,*f.at(q*w*.44,0)[:2],0 if s<0 else pi,.17,((eave*.55,.2),(eave*.92,.12)),st,
                       top=.62 if rich else None)
            spitz(f,0,.62,.62,eave*.66,'Kirchenfenster',trim,lights=3)
            for q in (-.5,.5):
                spitz(f,q,.8,.2,.8,'Kirchenfenster',trim,lights=1)
            if rich:
                for q,h in ((-.36,.22),(-.12,.52),(.12,.52),(.36,.22)):
                    spitz(f,q,eave+.05,.15,h,'Schatten',trim,out=.012,lights=1)
            f.b.tube(f.at(0,ridge-.36,.01),f.at(0,ridge-.36,.03),.11,trim,n=10)
            f.b.tube(f.at(0,ridge-.36,.03),f.at(0,ridge-.36,.036),.075,'Kirchenfenster',n=10)
    querhaus(1.98,1.55,1.95,1.85,2.92,False)
    querhaus(6.2,1.55,2.1,1.9,3.,True)
    # Nave with two wide bays and cross gables over the aisles.
    b.block(4.1,0,1.05,2.8,1.5,2.1,st)
    vessel((2.7,0),(8.6,0),.75,2.05,2.92)
    b.block(4.1,0,.62,2.8,2.76,1.24,st)
    for s in (-1,1):
        f = Wand(b,0,s*1.38,0 if s<0 else pi)
        for x in (3.42,4.78):
            vessel((x,s*1.42),(x,s*.3),.66,1.24,1.98)
            spitz(f,x*(1 if s<0 else -1),.36,.66,1.22,'Kirchenfenster',trim,out=.045,lights=3)
        for x in (2.76,4.1,5.44):
            strebe(b,x,s*1.38,0 if s<0 else pi,.16,((.8,.26),(1.2,.16)),st)
    # Choir, ambulatory and three low chapels.
    b.block(7.7,0,1.05,1.9,1.4,2.1,st)
    lathe(b,8.6,0,[(0,.72),(2.05,.72),(2.1,.78)],st,8,pi/8)
    lathe(b,8.6,0,[(2.06,.8),(2.92,.02)],cu,8,pi/8)
    lathe(b,8.45,0,[(0,1.42),(.98,1.42),(1.02,1.47)],st,12,pi/12)
    lathe(b,8.45,0,[(1.02,1.5),(1.42,.74)],cu,12,pi/12)
    b.block(7.7,0,.5,1.6,2.8,1.,st)
    for k in range(-1,5):
        a = k*pi/5-.1
        f = Wand(b,8.45+1.37*sin(a),-1.37*cos(a),a)
        spitz(f,0,.3,.3,.58,'Kirchenfenster',trim,lights=1)
        f = Wand(b,8.6+.67*sin(k*pi/4),-.67*cos(k*pi/4),k*pi/4)
        spitz(f,0,1.35,.26,.6,'Kirchenfenster',trim,lights=1)
    # Ridge turret over the crossing and the porch called Paradies.
    lathe(b,6.2,0,[(2.9,.15),(3.35,.13),(3.4,.19),(4.3,.01)],cu,8,pi/8)
    b.vertical(6.2,0,4.28,4.5,.01,'Vergoldung',n=4)
    b.block(1.98,-2.35,.46,1.3,.85,.92,st)
    frieze(b,1.98,-2.35,[(.92,1.42,.96),(1.34,.6,.05)],cu)
    f = Wand(b,1.98,-2.775)
    for u in (-.4,0,.4):
        spitz(f,u,.05,.28,.7,'Schatten',trim,lights=1)
    return b


def ueberwasser():
    """Our Lady's church across the Aa. Its tower lost the spire to a storm and stayed blunt."""
    b = city_parts()
    st, trim = 'Baumberger grau', 'Werkstein'
    w, top = .92, 2.98
    b.block(0,0,top/2,w,w,top,st)
    for z in (.75,1.5,2.25,top-.03):
        b.block(0,0,z,w+.08,w+.08,.05,trim)
    for k in range(4):
        f = Wand(b,w/2*sin(k*pi/2),-w/2*cos(k*pi/2),k*pi/2)
        for z,h in ((.12,.55),(.84,.58),(1.58,.6),(2.32,.6)):
            for u in (-.2,.2):
                spitz(f,u,z,.26,h,'Kirchenfenster' if z<2 else 'Schatten',trim,lights=1)
        for s in (-1,1):
            strebe(b,*f.at(s*(w/2-.07),0)[:2],k*pi/2,.13,((1.4,.16),(2.4,.1)),st)
        bruestung(f,0,top,w+.06,.17,out=.03,cells=5)
    for x in (-1,1):
        for y in (-1,1):
            lathe(b,x*w*.46,y*w*.46,[(top-.1,.12),(top+.3,.11),(top+.33,.14),(top+.62,.01)],trim,8)
    lathe(b,0,0,[(top,.55),(top+.24,.02)],'Schieferdach',4,pi/4)
    b.block(1.85,0,.62,2.8,1.5,1.24,st)
    dachstuhl(b,(.4,0),(3.25,0),.75,1.24,2.15,'Schieferdach',wall=st,cap='zinc')
    for i in range(4):
        f = Wand(b,0,-.75)
        spitz(f,.8+i*.68,.25,.32,.84,'Kirchenfenster',trim,lights=2)
        strebe(b,.46+i*.68,-.75,0,.1,((.6,.2),(1.,.13)),st)
    return b


def schloss():
    """Schlaun's palace: red brick laced with sandstone, a curved centre and its lantern."""
    b = city_parts()
    br, st = 'Schlossziegel', 'Werkstein'
    eave = 1.12

    def fluegel(x, y, w, depth, n, rise=.42):
        b.block(x,y,eave/2,w,depth,eave,br)
        b.block(x,y,eave,w+.07,depth+.07,.05,st)
        b.block(x,y,.07,w+.03,depth+.03,.14,'Gesims')
        frieze(b,x,y,[(eave+.02,w+.05,depth+.05),(eave+rise*.72,w-.16,depth-.16),
                      (eave+rise,max(.05,w-.7),max(.04,depth-.7))],'Schieferdach')
        f = Wand(b,x,y-depth/2)
        for i in range(n):
            u = w*((i+.5)/n-.5)
            for z,h in ((.2,.3),(.58,.3),(.93,.12)):
                f.band(u,z-.02,w/n*.62,h+.04,.012,st)
                f.band(u,z,w/n*.4,h,.016,choose(['cool','smoke','cool','honey','curtain']))
            if i%2 == 0:
                f.band(u,eave+.07,w/n*.5,.16,-.02,'Putz weiß')
                f.band(u,eave+.09,w/n*.3,.11,-.015,'honey')
        for i in range(0,n+1,2):
            f.band(w*(i/n-.5)*.985,.12,.06,eave-.12,.02,st,0.)
        return f
    fluegel(0,0,6.,.9,18)
    for s in (-1,1):
        fluegel(s*2.75,-.55,.95,1.5,4,.5)
    lathe(b,0,-.38,[(0,.62),(eave+.16,.62),(eave+.2,.68),(eave+.25,.68)],st,20)
    for i in range(-3,4):
        a = i*pi/9
        f = Wand(b,.615*sin(a),-.38-.615*cos(a),a)
        for z,h in ((.16,.36),(.62,.34),(1.02,.16)):
            f.band(0,z,.12,h,.008,choose(['honey','cool','smoke']))
        f.band(.107,.1,.035,eave+.04,.02,'Baumberger',0.)
    f = Wand(b,0,-.92)
    f.slab([(-.5,eave+.24),(.5,eave+.24),(0,eave+.52)],.0,-.14,st)
    lathe(b,0,-.1,[(eave+.2,.6),(eave+.42,.46),(eave+.5,.3)],'Schieferdach',12)
    lathe(b,0,-.1,[(eave+.48,.2),(eave+.86,.2),(eave+.88,.25),(eave+.92,.25)],st,8,pi/8)
    for k in range(8):
        f = Wand(b,.19*sin(k*pi/4),-.1-.19*cos(k*pi/4),k*pi/4)
        f.band(0,eave+.56,.08,.24,.006,'honey')
    lathe(b,0,-.1,[(eave+.92,.25),(eave+1.03,.22),(eave+1.1,.1),(eave+1.16,.06),(eave+1.3,.01)],'Grünspan',10)
    b.vertical(0,-.1,eave+1.28,eave+1.5,.01,'Vergoldung',n=4)
    return b


def petri():
    """The brick church of the Jesuits, with two stair turrets beside the choir."""
    b = city_parts()
    br, st, cu = 'Ziegelmauer', 'Werkstein', 'Grünspan'
    b.block(0,0,.9,3.8,1.3,1.8,br)
    dachstuhl(b,(-1.9,0),(1.9,0),.65,1.8,2.7,'Hohlziegel 1',wall=br,lip=.07)
    b.block(0,0,.52,3.4,2.3,1.04,br)
    frieze(b,0,0,[(1.04,3.5,2.4),(1.42,3.4,1.3)],'Hohlziegel 1')
    lathe(b,1.9,0,[(0,.66),(1.8,.66),(1.84,.72),(1.88,.72)],br,8,pi/8)
    lathe(b,1.9,0,[(1.86,.74),(2.66,.02)],'Hohlziegel 1',8,pi/8)
    for s in (-1,1):
        f = Wand(b,0,s*1.15,0 if s<0 else pi)
        for i in range(5):
            u = -1.36+i*.68
            spitz(f,u,.22,.3,.68,'Kirchenfenster',st,lights=2)
            f.band(u+.34,0,.1,1.02,.06,st,0.) if i<4 else None
        f = Wand(b,0,s*.65,0 if s<0 else pi)
        for i in range(5):
            spitz(f,-1.36+i*.68,1.38,.24,.36,'Kirchenfenster',st,lights=1)
        lathe(b,1.45,s*.84,[(0,.23),(2.6,.23),(2.62,.29),(2.68,.29)],br,10)
        lathe(b,1.45,s*.84,[(2.68,.3),(2.82,.25),(2.96,.1),(3.04,.1),(3.4,.005)],cu,10)
        for z in (.8,1.6,2.3):
            lathe(b,1.45,s*.84,[(z,.25),(z+.05,.25)],st,10)
    return b


def clemens():
    """Schlaun's round church: brick between sandstone pilasters under a copper dome."""
    b = city_parts()
    br, st, cu = 'Ziegelmauer', 'Werkstein', 'Grünspan'
    lathe(b,0,0,[(0,1.28),(.16,1.28),(.18,1.2),(2.1,1.2),(2.12,1.32),(2.24,1.32)],br,24)
    lathe(b,0,0,[(2.04,1.26),(2.1,1.26),(2.12,1.36),(2.25,1.36)],st,24)
    for k in range(12):
        a = k*pi/6
        f = Wand(b,1.19*sin(a),-1.19*cos(a),a)
        f.face([(-.17,.7),(.17,.7)]+[(u,1.62+z) for u,z in bogen(.34,.17)],.012,'Kirchenfenster')
        rippe(f,0,1.62,.34,.17,.045,.04,0.,st,3)
        for s in (-1,1):
            f.band(s*.19,.68,.04,.94,.04,st,0.)
        f = Wand(b,1.19*sin(a+pi/12),-1.19*cos(a+pi/12),a+pi/12)
        f.band(0,.16,.17,1.9,.07,st,0.)
    lathe(b,0,0,[(2.25,1.37),(2.55,1.24),(2.92,.9),(3.14,.52),(3.22,.32)],cu,24)
    for k in range(12):
        a, last = k*pi/6, None
        for z,q in ((2.25,1.37),(2.55,1.24),(2.92,.9),(3.14,.52)):
            p = q*sin(a), -q*cos(a), z+.01
            if last:
                b.tube(last,p,.022,'Kupfernaht',n=4)
            last = p
    lathe(b,0,0,[(3.2,.28),(3.6,.28),(3.62,.35),(3.68,.35)],st,8)
    lathe(b,0,0,[(3.68,.35),(3.82,.27),(3.92,.1),(4.16,.01)],cu,8)
    b.vertical(0,0,4.14,4.4,.012,'Vergoldung',n=4)
    return b


def haus(w, depth, eave, rise, wall, roof, r, rot, *, floors=3, trim='Werkstein', walm=False, shop=False):
    """A plain town house about its own centre, ridge along y. Hidden walls stay bare."""
    b = city_parts()
    a, q = w/2, depth/2
    storey = eave/floors
    for turn,half,span in ((0,q,w),(pi/2,a,depth),(pi,q,w),(-pi/2,a,depth)):
        f = Wand(b,half*sin(turn),-half*cos(turn),turn)
        f.band(0,0,span,eave,0.,wall)
        gable = turn in (0,pi) and not walm
        if gable:
            f.face([(-span/2,eave),(span/2,eave),(0,eave+rise)],0.,wall)
        if cos(turn+rot) < .1:
            continue
        f.band(0,0,span,.06,.012,'Gesims')
        n = max(1,round(span/.44))
        for k in range(floors):
            for i in range(n):
                u, z = span*((i+.5)/n-.5), storey*(k+.24)
                if k==0 and shop and gable:
                    f.band(u,.05,span/n*.8,storey*.72,.012,choose(['Schaufenster','honey','smoke']))
                    f.band(u,.05+storey*.5,span/n*.84,.03,.02,'Schatten')
                elif k==0 and i==n//2 and gable:
                    f.band(u,.02,.22,storey*.78,.012,trim)
                    f.band(u,.02,.16,storey*.7,.018,'bottle')
                else:
                    fenster(f,u,z,.16,storey*.56,r,trim,flach=True)
        if gable:
            for u in (-.17,.17) if w>1.2 else (0,):
                fenster(f,u*w,eave+.12*rise,.14,min(.28,.36*rise),r,trim,flach=True)
            if rise>.8:
                fenster(f,0,eave+.56*rise,.12,.2,r,trim,cross=False,flach=True)
            for s in (-1,1):
                f.rod((s*(a+.05),eave-.05*rise/a,.03),(0,eave+rise,.03),.022,trim)
    b.block(0,0,eave-.025,w+.05,depth+.05,.05,trim)
    if walm:
        frieze(b,0,0,[(eave,w+.13,depth+.13),(eave+rise,.03,max(.03,depth-w*.92))],roof)
        b.tube((0,-max(.02,q-a*.92),eave+rise),(0,max(.02,q-a*.92),eave+rise),.022,'Hohlziegel 3',n=5)
    else:
        satteldach(b,a,eave,rise,-q-.05,q+.05,roof)
    for s in (-1,1):
        # Dormers and skylights on slopes that face the viewer.
        if s*sin(rot+0.) > -.25 and (not walm or depth>1.5*w):
            n = max(1,round(depth/.9)) if not walm else max(1,round((depth-w)/.8))
            for i in range(n):
                y = (depth if not walm else depth-.8*w)*((i+.5)/n-.5)
                if r.random()<.5:
                    gaube(b,s,y,a,eave,rise,roof,r,.2)
    u, y = r.choice((-1,1))*a*.3, depth*r.uniform(-.3,.3)*(.5 if walm else 1)
    z = eave+rise*.7
    b.block(u,y,z+.14,.13,.17,.52,'Ziegelmauer')
    b.block(u,y,z+.41,.17,.21,.035,'Gesims')
    return b


def setze(ziel, b, x, d, z, rot):
    """Add a finished batch to a larger one, so that a whole block is one object."""
    c, s, k = cos(rot), sin(rot), len(ziel.vs)
    ziel.vs.extend((x+c*u-s*v,d+s*u+c*v,z+w) for u,v,w in b.vs)
    ziel.fs.extend(tuple(k+i for i in f) for f in b.fs)
    slot = {i: ziel.slots.setdefault(m,len(ziel.slots)) for m,i in b.slots.items()}
    ziel.ids.extend(slot[i] for i in b.ids)


grund = Plots()
laub, fernlaub = [[foliage('Lindenlaub '+h,h) and 'Lindenlaub '+h for h in tones] for tones in (
    ('38532a','4d6b2c','6a8433','8a9a3e','b0ab4a'),('46603c','5a763e','728a47','8b9b54','a5a864'))]


def busch(b, x, d, z, r0, h, tone, r):
    """A rounded mass of leaves, the shaded core of a crown or a hedge."""
    n = 6
    rows = [[(x+r0*q*r.uniform(.84,1.16)*cos(k*pi*2/n+t),d+r0*q*r.uniform(.84,1.16)*sin(k*pi*2/n+t),z+h*e)
             for k in range(n)] for q,e,t in ((.55,.06,0.),(1.,.42,.4),(.72,.82,.1))]
    k = len(b.vs)
    rings(b,rows,tone,False)
    b.add([(x,d,z+h*1.02)]+rows[-1],[(0,1+i,1+(i+1)%n) for i in range(n)],tone)


def linde(x, d, h, kronen, holz, *, dense=1., spread=1., z=None, tones=laub):
    """A linden with a domed crown. Fine leaves break its outline against the light."""
    r = Random(round(x*977+d*3511+h*61))
    z = G(x,d) if z is None else z
    span = TreeSpan(x,d,z,kronen)
    holz.tube((x,d,z-.03),(x,d,z+.42*h),.026*h,'Bark',.016*h,6)
    for i in range(8):
        a, ring = i*2.4+r.uniform(-.2,.2), (.19,.19,.19,.19,.19,.1,.1,.02)[i]
        q = h*r.uniform(.145,.185)*spread
        u, v = x+cos(a)*ring*h*spread, d+sin(a)*ring*h*spread
        base = z+h*((.32 if i<5 else .52 if i<7 else .63)+r.uniform(-.03,.03))
        holz.tube((x,d,z+.38*h),(u,v,base+q),.011*h,'Bark',.005*h,3)
        busch(kronen,u,v,base,q,q*1.95,tones[r.choice((0,0,1,1))],r)
        for k in range(round(46*dense)):
            a = k*2.4+r.uniform(-.3,.3)
            e = r.uniform(-.75,1.)
            w = sqrt(1-e*e)
            p = Vector((u+q*1.02*w*cos(a),v+q*1.02*w*sin(a),base+q*(.98+.98*e)))
            out = Vector((w*cos(a),w*sin(a),e))
            size = h*r.uniform(.022,.04)
            side = Vector((-sin(a),cos(a),r.uniform(-.6,.6)))*size
            tip = p+out*size*r.uniform(.9,2.1)-up*size*.5
            shade = tones[min(4,max(0,round(1.9+1.5*e+r.uniform(-1.,1.))))]
            kronen.add([p-side,p+side,tip+side*.6,tip-side*.6],[(0,1,2,3)],shade)
    span.finish()


def fahne(x, d, z, rot, tones, size=.95):
    """A long festival banner on a pole that leans out from the gable."""
    b = city_parts()
    w = .27
    for i,tone in enumerate(tones):
        a, c = w*(i/len(tones)-.5), w*((i+1)/len(tones)-.5)
        rows = 6
        for j in range(rows):
            def p(u, k):
                t = k/rows
                return u, -.36+.06*sin(t*5.+x)*t, -size*t
            b.face([p(a,j+1),p(c,j+1),p(c,j),p(a,j)],tone)
    ob = b.draw('Prinzipalmarkt • Fahnen',x,d,z,rot)
    ob['breeze'] = .6


tones_rad = ('b8322a','26465e','2f6b4f','d9d4c8','23252b','c98a2c','7e2f4c','4d87a5')


def rad(b, x, d, h, tone, *, s=.34, rider=None, r=None, z=None):
    """A Leeze. rider names the jacket, None leaves the bicycle parked on its stand."""
    z = G(x,d)+.02 if z is None else z
    c, q = cos(h), sin(h)

    def p(u, v, w):
        return x+s*(u*c-v*q), d+s*(u*q+v*c), z+s*w
    for u in (-.31,.31):
        ring, core = [[(u+q*cos(k*pi/4),.21+q*sin(k*pi/4)) for k in range(8)] for q in (.2,.15)]
        for k in range(8):
            j = (k+1)%8
            b.face([p(ring[k][0],0,ring[k][1]),p(ring[j][0],0,ring[j][1]),
                    p(core[j][0],0,core[j][1]),p(core[k][0],0,core[k][1])],'iron')
    for a,e in (((-.31,.21),(-.12,.5)),((-.31,.21),(-.03,.2)),((-.03,.2),(.2,.52)),((-.12,.5),(.2,.52)),
                ((.31,.21),(.18,.62)),((-.03,.2),(-.14,.58))):
        b.tube(p(a[0],0,a[1]),p(e[0],0,e[1]),.022*s,tone,n=3)
    b.tube(p(.17,-.15,.64),p(.17,.15,.64),.02*s,'iron',n=3)
    b.tube(p(-.23,0,.6),p(-.05,0,.6),.035*s,'earth',n=4)
    if rider:
        skin, hair = r.choice((('e2b08c','5a4030'),('c68f68','2c2420'),('ecc3a0','b98a4c')))
        trousers = r.choice(('2f3a4c','4a4038','6b6256','23262e'))
        for t in (-1,1):
            knee = p(.09+.06*t,.07*t,.5+.05*t)
            b.tube(p(-.12,.06*t,.64),knee,.055*s,trousers,.045*s,4)
            b.tube(knee,p(.02-.03*t,.07*t,.2+.05*t),.042*s,trousers,.035*s,4)
            b.tube(p(.02,.1*t,1.02),p(.16,.14*t,.68),.035*s,rider,.03*s,4)
        b.tube(p(-.13,0,.6),p(.02,0,1.08),.1*s,rider,.115*s,6)
        b.tube(p(.03,0,1.08),p(.06,0,1.32),.07*s,skin,.085*s,6)
        b.tube(p(.045,0,1.24),p(.055,0,1.37),.092*s,hair,.06*s,6)


def staender(b, x, d, h, n, r, step=.115):
    """A rack with n bicycles, side by side, across the heading h."""
    for i in range(n):
        if r.random()<.92:
            u = (i-(n-1)/2)*step
            rad(b,x+u*sin(h),d-u*cos(h),h+r.uniform(-.12,.12),r.choice(tones_rad),s=.33*r.uniform(.94,1.06))


def marktstand(b, x, d, rot, tone, r):
    """A stall of the Domplatz market: striped awning, trestle and crates of goods."""
    c, q = cos(rot), sin(rot)
    z = G(x,d)

    def p(u, v, w):
        return x+u*c-v*q, d+u*q+v*c, z+w
    w, t = .9, .5
    for u in (-w/2,w/2):
        for v in (-t/2,t/2):
            b.tube(p(u,v,0),p(u,v,.5),.011,'zinc',n=4)
    n = 7
    for i in range(n):
        a, e = (w+.12)*(i/n-.5), (w+.12)*((i+1)/n-.5)
        m = tone if i%2==0 else 'f4efe2'
        b.face([p(a,-t*.8,.46),p(e,-t*.8,.46),p(e,0,.64),p(a,0,.64)],m)
        b.face([p(e,t*.7,.48),p(a,t*.7,.48),p(a,0,.64),p(e,0,.64)],m)
        b.face([p(a,-t*.8,.4),p(e,-t*.8,.4),p(e,-t*.8,.46),p(a,-t*.8,.46)],m)
    for u in (-.27,0,.27):
        v = -t*.45
        ring = [p(u+s*.13,v+k*.09,.2) for k in (-1,1) for s in (-1,1)]
        b.add(ring+[(i,j,k-.18) for i,j,k in ring],[(0,1,3,2),(4,5,1,0),(5,7,3,1),(7,6,2,3),(6,4,0,2)],'timber')
        for k in range(5):
            i, j = u+r.uniform(-.1,.1), v+r.uniform(-.06,.06)
            tone2 = r.choice(('c93b2b','e39a2c','6f9a3a','e6cf5a','b24a6a','f0e6d0','8a3f6b'))
            b.tube(p(i,j,.2),p(i,j,.245),.034,tone2,.02,5)
    lights.append(p(0,-.1,.5))


def schirm(b, x, d, tone, s=1., z=None):
    """A square parasol over a round table and four chairs."""
    z = G(x,d)+.015 if z is None else z
    b.vertical(x,d,z,z+.52*s,.011*s,'timber',n=4)
    a = .27*s
    ring = [(x-a,d-a,z+.44*s),(x+a,d-a,z+.44*s),(x+a,d+a,z+.44*s),(x-a,d+a,z+.44*s)]
    tip = x, d, z+.56*s
    for i in range(4):
        p, q = ring[i], ring[(i+1)%4]
        b.face([p,q,tip],tone)
        b.face([(p[0],p[1],p[2]-.035*s),(q[0],q[1],q[2]-.035*s),q,p],tone)
    b.vertical(x,d,z+.15*s,z+.165*s,.09*s,'joinery',n=8)
    for i in range(4):
        u, v = x+.16*s*cos(i*pi/2+.5), d+.16*s*sin(i*pi/2+.5)
        b.block(u,v,z+.055*s,.07*s,.07*s,.11*s,'timber')


lights = []


def stadthausturm(x, d, rot):
    """All that is left of the old Stadthaus: a clock tower with a copper hood."""
    b = city_parts()
    st, trim, w = 'Baumberger', 'Werkstein', 1.24
    y = w/2
    b.block(0,y,1.56,w,w,3.12,st)
    b.block(0,y,.08,w+.1,w+.1,.16,'Gesims')
    for z in (1.02,1.66,2.3,3.08):
        b.block(0,y,z,w+.1,w+.1,.055,trim)
    for k in range(4):
        a = k*pi/2
        f = Wand(b,w/2*sin(a),y-w/2*cos(a),a)
        f.face([(-.27,.17),(.27,.17)]+[(u,.58+z) for u,z in bogen(.54,.27)],.008,'Schatten')
        rippe(f,0,.58,.54,.27,.07,.05,0.,trim)
        for s in (-1,1):
            f.band(s*.305,.16,.07,.42,.05,trim,0.)
            f.band(s*(w/2-.055),.16,.11,2.9,.03,trim,0.)
        for z in (1.17,1.81):
            for u in (-.24,.24):
                fenster(f,u,z,.2,.38,r,trim)
        zifferblatt(f,0,2.68,.26,.03)
        bruestung(f,0,3.12,w+.2,.2,out=.1)
        f = Wand(b,.43*sin(a),y-.43*cos(a),a)
        for u in (-.17,.17):
            f.face([(u-.11,3.4),(u+.11,3.4)]+[(u+p,3.68+z) for p,z in bogen(.22,.11)],.006,'Schalllade')
            rippe(f,u,3.68,.22,.11,.03,.03,0.,trim,3)
        for s in (-1,1):
            fiale(b,s*(w/2+.06),y+(w/2+.06)*(1 if k%2 else -1),3.1,.6,.12) if k<2 else None
    b.block(0,y,3.1,w+.22,w+.22,.05,trim)
    b.block(0,y,3.5,.86,.86,.86,st)
    b.block(0,y,3.94,1.,1.,.06,trim)
    lathe(b,0,y,[(3.96,.62),(4.08,.6),(4.2,.44),(4.34,.28),(4.44,.2),(4.48,.2)],'Grünspan',8,pi/8)
    lathe(b,0,y,[(4.48,.15),(4.75,.15),(4.78,.21),(4.84,.18),(5.,.07),(5.32,.008)],'Grünspan',8,pi/8)
    for k in range(4):
        f = Wand(b,.14*sin(k*pi/2),y-.14*cos(k*pi/2),k*pi/2)
        f.band(0,4.52,.08,.2,.003,'honey')
    b.vertical(0,y,5.3,5.55,.012,'Vergoldung',n=4)
    bd.put(b,'Stadthausturm',x,d,0,rot,flood=.09)


def brunnen(name, x, d):
    """A stone column in an octagonal basin."""
    b = city_parts()
    lathe(b,0,0,[(0,.44),(.05,.44),(.051,.36),(.2,.36),(.22,.39),(.25,.39)],'Werkstein',8,pi/8)
    b.vertical(0,0,.24,.256,.33,'cool',n=8)
    lathe(b,0,0,[(.25,.11),(.44,.09),(.48,.13),(.52,.06),(.92,.05),(.96,.11),(1.04,.11),(1.08,.05),(1.32,.01)],
          'Baumberger',8)
    b.draw(name,x,d,G(x,d))


def bus(x, d, rot, z=.02, k=.135):
    b = city_parts()
    b.block(0,0,1.75*k,12.*k,2.5*k,2.7*k,'f3f1ea')
    b.block(0,0,3.16*k,11.4*k,2.2*k,.18*k,'dfe3e2')
    b.block(0,0,2.15*k,11.5*k,2.54*k,1.05*k,'cool')
    b.block(6.*k,0,2.05*k,.06*k,2.2*k,1.5*k,'cool')
    b.block(0,0,.75*k,11.8*k,2.55*k,.34*k,'2f93a8')
    for s in (-1,1):
        for u in (-3.6,3.4):
            b.tube((u*k,s*k,.48*k),(u*k,s*1.28*k,.48*k),.48*k,'iron',n=9)
        b.block(6.03*k,s*.85*k,.9*k,.06*k,.42*k,.24*k,'opal')
        b.block(-6.03*k,s*.95*k,1.1*k,.06*k,.24*k,.4*k,'b43020')
    b.draw('Stadtbus',x,d,z,rot)


def auto(b, x, d, rot, tone, k=.52):
    c, s, z = k*cos(rot), k*sin(rot), G(x,d)+.02

    def tub(rows, m):
        rings(b,[[(x+(u0+a*l/2)*c-e*w/2*s,d+(u0+a*l/2)*s+e*w/2*c,z+h*k) for a,e in ((-1,-1),(1,-1),(1,1),(-1,1))]
                 for h,l,w,u0 in rows],m)
    tub([(.03,.8,.36,0),(.07,.8,.36,0)],'iron')
    tub([(.06,.98,.38,0),(.12,1.,.41,0),(.19,.98,.4,0),(.22,.9,.37,0)],tone)
    tub([(.215,.6,.36,-.06),(.32,.4,.31,-.08)],'cool')
    tub([(.32,.4,.31,-.08),(.335,.36,.28,-.08)],tone)


def laterne(b, x, d, watt, h=.6):
    """A plain street light for the lanes. The market has cast-iron ones."""
    z = G(x,d)
    b.vertical(x,d,z,z+.8*h,.022*h,'iron',.014*h,5)
    b.vertical(x,d,z+.8*h,z+.92*h,.045*h,'opal',.075*h,6)
    b.vertical(x,d,z+.92*h,z+h,.09*h,'iron',.01,6)
    if watt:
        lamp('Laterne',xyz(x,d,z+.84*h),watt,.1*h,'ffc57f')


def strahler(p, q, watt, size=.3):
    """A floodlight that comes on as the sun goes down."""
    ob = lamp('Strahler',xyz(*p),watt,size,'ffc98a',xyz(*q))
    for frame,phase in moments:
        key(ob.data,'energy',watt*{'night':1.,'dawn':.3,'day':0.,'evening':.1,'dusk':.8}[phase],frame)


def baeume(name, stellen, dense=1., tones=laub):
    """Lindens at (x, d, height), all of them in one crown object."""
    kronen, holz = city_parts(), city_parts()
    for x,d,h in stellen:
        linde(x,d,h,kronen,holz,dense=dense,tones=tones)
    kronen.draw('Linden canopy • '+name,0,0,0)['breeze'] = .35
    holz.draw(name+' • Stämme',0,0,0)


r = Random(1648)
group('10  •  Prinzipalmarkt')
kinds = ('staffel','volute','staffel','spitz','bogen','staffel','schweif')
stone = ('Baumberger','Baumberger hell','Putz creme','Baumberger','Baumberger grau','Putz weiß',
         'Baumberger hell','Ziegelmauer','Putz ocker','Baumberger','Putz rosé')
farben = (('d8b23a','c0392e','f2ecdc'),('c0392e','f2ecdc'),('2f5f8a','f2ecdc'),('d8b23a','c0392e','f2ecdc'),
          ('3a7a55','f2ecdc','c0392e'))


def zeile(side, s, stop, seed):
    """A run of merchants' houses, shoulder to shoulder along the building line."""
    i = 0
    while s < stop-.6:
        w = min(stop-s,r.uniform(1.08,1.52))
        x,d,rot,wide = front(s,s+w,side)
        k = (i*3+seed)%len(kinds)
        eave = r.uniform(1.6,1.86)
        giebelhaus(x,d,rot,wide+.004,seed+i,kinds[k],stone[(i*4+seed)%len(stone)],
                   eave=eave,g=r.uniform(1.,1.28),arches=3 if w>1.25 else 2,
                   axes=4 if w>1.38 else 3,top=.64+.02*(i%3),back=side>0 and s<43.5)
        grund.reserve(x-1.2*sin(rot),d+1.2*cos(rot),wide,2.5,rot,fixed=True)
        if i%3 and not (side>0 and s<43.5):
            fahne(x,d,eave+.34,rot,farben[(i//2+seed)%len(farben)])
        s += w
        i += 1


zeile(-1,1.,49.,3)
zeile(1,25.4,57.7,40)
rathaus(*front(57.7,59.75,1))
stadtweinhaus(*front(59.75,61.4,1))
zeile(1,61.4,62.7,91)
for s0,s1 in ((57.7,59.75),(59.75,61.4)):
    x,d,rot,w = front(s0,s1,1)
    grund.reserve(x-1.6*sin(rot),d+1.6*cos(rot),w,3.4,rot,fixed=True)
    fahne(x+.42*w*cos(rot),d+.42*w*sin(rot),1.75,rot,farben[0],.9)
x,d,rot,_ = front(23.6,24.84,1)
stadthausturm(x,d,rot)
grund.reserve(x-.62*sin(rot),d+.62*cos(rot),1.5,1.5,rot,fixed=True)
lamberti()
grund.reserve(1.9,-.8,8.6,4.2,radians(-14),fixed=True)

# The old town, inside the Promenade and up to the water meadows.
ufer = 27.6
stadt = bd.City('Altstadt',1534,near=5.6,far=ufer,top=.5-1.16/lens.rise,shrink=.5,turn=.37,
                cell=(6.4,5.),storey=.4,pitch=.29,street=.4,haze=(.03,.15))
G = stadt.ground
stadt.far = 25.7

group('12  •  St.-Paulus-Dom')
w = dom()
w.vs = [tuple(.92*c for c in v) for v in w.vs]
stadt.put(w,-8.5,15.4,radians(-33),name='St.-Paulus-Dom',haze=.04,flood=.16,clear=.5)
stadt.reserve(-9.6,6.,16.,8.8)
stadt.reserve(1.,6.4,9.4,3.6)
group('13  •  Weitere Türme')
stadt.put(ueberwasser(),-6.4,19.9,radians(-24),name='Überwasserkirche',haze=.08,flood=.12)
stadt.put(schloss(),5.4,23.7,radians(-7),name='Schloss',haze=.09,flood=.12)
stadt.reserve(5.2,19.9,7.8,5.6)
stadt.put(bd.church(2.75,1,wall='Baumberger',roof='Hohlziegel 1',cap='Grünspan',head='helm',slim=1.1),
          8.4,13.,.5,name='St. Martini',haze=.08,flood=.1)
stadt.put(bd.church(2.9,1,wall='Baumberger grau',roof='Schieferdach',cap='Schieferdach',head='needle',slim=.95),
          10.4,23.6,.7,name='Heilig Kreuz',haze=.1,flood=.12)
stadt.put(bd.church(3.1,1,wall='Ziegelmauer',roof='Hohlziegel 3',cap='Schieferdach',head='needle',slim=.9),
          16.6,20.,.6,name='Herz Jesu',haze=.09,flood=.1)
stadt.put(bd.church(2.5,2,wall='Baumberger',roof='Hohlziegel 1',cap='Grünspan',head='pyramid'),
          20.4,12.2,.5,name='St. Mauritz',haze=.06,flood=.1)
turm = city_parts()
lathe(turm,0,0,[(0,.42),(1.15,.4),(1.2,.46),(1.3,.46)],'Baumberger grau',14)
lathe(turm,0,0,[(1.3,.5),(1.92,.02)],'Hohlziegel 3',14)
stadt.put(turm,-13.4,18.6,name='Buddenturm',haze=.08,flood=.1)
klinik = city_parts()
for x in (-.6,.6):
    lathe(klinik,x,0,[(0,.44),(2.05,.44)],'Putz grau',18)
    for k in range(13):
        lathe(klinik,x,0,[(.1+k*.15,.447),(.16+k*.15,.447)],'smoke' if (k*7+x>0)%3 else 'honey',18)
    lathe(klinik,x,0,[(2.05,.3),(2.2,.3)],'Putz weiß',12)
klinik.block(0,.25,.95,.6,.4,1.9,'Putz weiß')
stadt.put(klinik,-17.8,24.2,.3,name='Bettentürme',haze=.1)

group('14  •  Altstadt und Promenade')


def promenade(a, off=0.):
    """The linden ring where the town wall stood, as a point at the angle a."""
    return (30.+off)*sin(a), (21.3+off)*cos(a)


bogen_links, bogen_rechts = [[promenade(radians(a)) for a in span] for span in (range(-86,3,4),range(18,87,4))]
stadt.avenue(bogen_links,2.,trees=False).avenue(bogen_rechts,2.,trees=False)
q = Random(1764)
ring = []
for a0,a1 in ((-84.,3.),(17.,84.)):
    for off in (-.62,.62):
        a = a0
        while a < a1:
            x, d = promenade(radians(a),off)
            if 5.8 < d and abs(x) < 25.5 and stadt.plots.fits(x,d,.6,.6):
                ring.append((x,d,stadt.size(d)*q.uniform(1.95,2.45)))
            a += 57.3*q.uniform(1.15,1.5)*stadt.size(d)/hypot(30.*cos(radians(a)),21.3*sin(radians(a)))
baeume('Promenade',ring,.5,fernlaub)
stadt.fill(kinds=lambda x,d: 'old' if (x/30)**2+(d/21.3)**2<1. else 'villas' if abs(x-5)>5 or d<24. else 'park',
           roofs=('b85a3c','a34a33','c4683f','8e4636','5c6470'),old=('gable','gabled','gable'),
           walls=('efe0bd','e8d3a2','dccfb4','f4ecd9','b4664a','e2c69a'),leafy=1.1,lamps=5,paving='a3958a',
           trees=('55703a','72883f','456238','839247'))

group('15  •  Domburg und Vorstadt')
wohnen = ('Putz creme','Putz weiß','Ziegelmauer','Baumberger','Putz ocker','Putz grau','Ziegelmauer','Putz rosé')
hoefe = []


def ring_zeile(off, facing, lo, hi):
    """Houses along a lane that runs parallel to the market at the offset `off`."""
    block, s = city_parts(), lo
    while s < hi:
        x,d,h = markt(s,off)
        u,v,_ = markt(s+1.,off)
        pace = max(.35,hypot(u-x,v-d))
        size = 1-.0085*max(0.,d+18.)
        w, depth = r.uniform(1.25,2.3)*size, r.uniform(1.9,2.4)*size
        x,d,h = markt(s+w/2/pace,off)
        rot = (h+pi if facing>0 else h)+r.uniform(-.07,.07)
        s += (w+(.03 if r.random()<.62 else r.uniform(.3,1.1)))/pace
        U,V = lens.see(x,d,1.)
        offen = off<0 and (d>-14.8 or (x>-4.6 and d>-20.6))
        if abs(U)>27 or V>1.07 or d>4.5 or offen or not grund.fits(x,d,w+.06,depth+.1,rot):
            if abs(U)<25 and V<1.03 and not offen and d<4 and grund.fits(x,d,1.,1.):
                hoefe.append((x,d))
            continue
        grund.reserve(x,d,w,depth,rot,fixed=True)
        # Low houses in front of the Clemensgarten keep it in view.
        floors = 2 if abs(x-17.5)<4.6 and -18.<d<-12. else r.choice((2,3,3,4))
        eave = floors*r.uniform(.46,.54)*size
        wall, roof = r.choice(wohnen), r.choice(dach+dach[:3]+['Schieferdach'])
        if w > 1.7 and r.random()<.8:
            b = haus(depth,w,eave,r.uniform(.8,1.)*size,wall,roof,r,rot+pi/2,floors=floors,walm=r.random()<.3)
            setze(block,b,x,d,0,rot+pi/2)
        else:
            b = haus(w,depth,eave,r.uniform(.42,.52)*w*size,wall,roof,r,rot,floors=floors,shop=True)
            setze(block,b,x,d,0,rot)
    block.draw('Domburg • Häuserzeile',0,0,0)


for name,b,x,d,rot,w,l in (('Petrikirche',petri(),-14.8,-13.6,.32,5.6,3.2),
                          ('Clemenskirche',clemens(),13.2,-4.6,.2,3.4,3.4)):
    bd.put(b,name,x,d,0,rot,flood=.12)
    grund.reserve(x,d,w,l,rot,fixed=True)
palais = city_parts()
for x,d,rot,w,l,floors,wall in ((-20.8,2.7,pi/2,1.6,7.4,3,'Schlossziegel'),(-18.2,6.4,0.,1.5,4.2,3,'Schlossziegel')):
    # The bishop's palace closes the west side of the square.
    setze(palais,haus(w,l,floors*.5,.62,wall,'Schieferdach',r,rot,floors=floors,walm=True),x,d,0,rot)
    grund.reserve(x,d,w+.2,l+.2,rot,fixed=True)
f = Wand(palais,-19.9,1.9-.08)
f.slab([(-.62,0),(.62,0),(.62,1.52),(-.62,1.52)],.08,0.,'Schlossziegel')
f.slab([(-.72,1.5),(.72,1.5),(0,1.98)],.12,-.3,'Werkstein')
for u in (-.6,-.22,.22,.6):
    f.band(u,0,.07,1.5,.11,'Werkstein',.08)
for z in (.55,1.05):
    for u in (-.41,0,.41):
        fenster(f,u,z,.17,.32,r,out=.08)
f.band(0,.02,.26,.42,.1,'timber')
palais.draw('Bischöfliches Palais',0,0,0)

b = city_parts()
plan = [(-25.,-10.2),(-18.4,-9.4),(-17.6,-5.6),(-25.,-4.6)]
for (x,d),(u,v) in zip(plan,plan[1:]+plan[:1]):
    b.face([(x,d,0),(u,v,0),(u,v,1.86),(x,d,1.86)],'Baumberger hell')
b.face([(x,d,1.8) for x,d in plan],'Putz grau')
f = Wand(b,-21.7,-9.8,atan2(.8,6.6))
f.band(-.2,.08,5.6,.46,.012,'Schaufenster')
f.band(1.2,.92,2.2,.6,.012,'cool')
f.band(-1.9,1.,1.1,.5,.012,'honey')
for i in range(12):
    f.band(-2.9+i*.5,.08,.035,.46,.02,'Schatten')
for i in range(5):
    # Saw-tooth roof lights over the galleries.
    x = -23.8+i*1.15
    b.face([(x,-8.6,1.81),(x,-5.9,1.81),(x,-5.9,2.06),(x,-8.6,2.06)],'cool')
    b.face([(x,-8.6,2.06),(x,-5.9,2.06),(x+.8,-5.9,1.81),(x+.8,-8.6,1.81)],'zinc')
    b.face([(x,-8.6,1.81),(x,-8.6,2.06),(x+.8,-8.6,1.81)],'zinc')
b.draw('LWL-Museum',0,0,0)
grund.reserve(-21.4,-7.4,7.6,5.8,fixed=True)
garten = 17.4, -7.7, .17
grund.reserve(*garten[:2],5.2,9.,garten[2],fixed=True)
x,d,rot = markt(16.4,4.8)
grund.reserve(x,d,5.6,6.4,rot,fixed=True)   # Syndikatplatz
for off,facing in ((-6.3,-1),(-10.1,1),(-13.3,-1),(-17.2,1),(-20.4,-1),(-24.3,1),
                   (6.4,1),(10.2,-1),(13.4,1),(17.2,-1),(20.4,1),(24.2,-1),(27.4,1)):
    ring_zeile(off,facing,0. if off<0 else 7.,58. if off<0 else 66.)

spiegel = G(0,ufer)-.1
weite = lens.recede(33.,spiegel+.1,74.,.5-3.74/lens.rise)


def ufer_nah(x):
    """Near shore of the Aasee. The lake narrows to a point on the right."""
    return 28.4+.42*sin(.31*x+.9)+.2*sin(.83*x)+max(0.,x-10.5)**2*.075


def ufer_fern(x):
    return 33.5+.5*sin(.19*x+2.1)+.25*sin(.52*x+.4)-max(0.,x-12.)*.12


def aasee():
    group('16  •  Aasee')
    nodes = material('Fjord').node_tree.nodes
    nodes['Bump'].inputs['Distance'].default_value = .018
    nodes['Principled BSDF'].inputs['Roughness'].default_value = .15

    def welle(i, j):
        # The water has to end at the far bank, where the ground falls away from the eye.
        x = .31*i-31.
        far = ufer_fern(x)+.2
        near = min(ufer_nah(x)-.4,far-.02)
        d = near+(far-near)*j/30
        z = .012*sin(.9*x+2.1*d)+.006*sin(2.3*x-4.1*d+1.3*sin(.7*x))
        return xyz(x,d,spiegel+z-.5*(j==30))
    grid_mesh('Inlet',160,30,welle,'Fjord')
    surface('Aaseewiese','7f8f56',.9,texture=('5d7039',(1.6,1.6,3),.02))

    def wiese(i, j):
        x, t = i*.6-36, j/9
        end = min(ufer_nah(x),36.)
        d = 25.2+(end-25.2)*t
        z = G(x,d)+.02 if d<27.2 else spiegel+.06
        return xyz(x,d,z-(.5 if j==9 else 0.))
    grid_mesh('Shore turf',120,9,wiese,'Aaseewiese')
    b = city_parts()
    for x in range(-30,30):
        ring = [(u,ufer_nah(u)-a) for u,a in ((x,.86),(x+1,.86),(x+1,.62),(x,.62))]
        b.face([(u,d,G(u,d)+.05) for u,d in ring],'Rinne')
    b.draw('Ground cover • Uferweg',0,0,0)
    b = city_parts()
    for i in range(26):
        x = -25.+2.*i
        d = ufer_nah(x)-.55
        b.vertical(x,d,G(x,d),G(x,d)+.27,.011,'iron',n=4)
        b.block(x,d,G(x,d)+.3,.055,.055,.07,'opal')
    b.draw('Aasee • Uferlaternen',0,0,0)
    # Claes Oldenburg's Giant Pool Balls.
    surface('Sichtbeton','efe9db',.7,texture=('cfc6b4',(4,4,4),.004))
    b = city_parts()
    for x,d in ((.62,27.3),(1.5,26.8),(2.36,27.4)):
        z = G(x,d)
        lathe(b,x,d,[(z+.36*(1-cos(k*pi/10)),max(.002,.36*sin(k*pi/10))) for k in range(11)],'Sichtbeton',18)
    ob = b.draw('Giant Pool Balls',0,0,0)
    ob.data.polygons.foreach_set('use_smooth',[True]*len(ob.data.polygons))
    for x,d,l,a in ((-15.8,31.2,.42,.3),(-13.,30.1,.46,2.9),(-10.9,32.1,.36,.2),(-4.2,31.1,.44,.4),(-2.6,32.3,.34,2.8),
                    (.9,30.5,.48,.2),(2.7,31.8,.38,3.),(4.3,30.4,.44,.5),(6.7,31.9,.36,2.7),(8.8,30.6,.44,.1),
                    (-19.4,32.3,.36,.4),(-21.6,30.6,.44,2.9),(12.4,31.6,.36,.4)):
        bd.put(bd.ship(l,'sail'),'Aasee • Segelboote',x,d,spiegel,a,haze=.1)
    bd.put(bd.ship(1.05,'ferry',hull='f1ece2'),'Aasee • Solaaris',-7.2,30.7,spiegel,.15,haze=.12)


def muehle(h):
    """The post mill of the open-air museum: a timber house on a trestle."""
    b = city_parts()
    for s in (-1,1):
        b.tube((s*.2*h,-.2*h,0),(0,0,.3*h),.022*h,'timber',n=4)
        b.tube((s*.2*h,.2*h,0),(0,0,.3*h),.022*h,'timber',n=4)
    b.vertical(0,0,0,.34*h,.03*h,'timber',n=6)
    b.block(0,0,.52*h,.28*h,.36*h,.42*h,'earth')
    dachstuhl(b,(0,-.2*h),(0,.2*h),.15*h,.73*h,.95*h,'timber',wall='earth',lip=.03*h)
    b.tube((0,-.18*h,.72*h),(0,-.27*h,.73*h),.02*h,'iron',n=5)
    for k in range(4):
        a = .62+k*pi/2
        c, s = cos(a), sin(a)

        def at(t, u):
            return h*(t*c-u*s), -.27*h, h*(.73+t*s+u*c)
        b.tube(at(0,0),at(.48,0),.009*h,'joinery',n=4)
        sail = [at(.09,.005),at(.48,.005),at(.48,.085),at(.09,.085)]
        b.face(sail,'linen')
        b.face([(x,y+.004*h,z) for x,y,z in reversed(sail)],'linen')
    return b


def muensterland():
    """Hedgerow country. Every belt is a little paler, up to the wooded hills."""
    group('17  •  Münsterland')
    q = Random(817)
    tones = {'Weide':('86a247','5f7c36'),'Wiese':('9cb052','789540'),'Weizen':('e3c363','bd9b45'),
             'Gerste':('d2b765','ab8f48'),'Mais':('5b7a33','40602a'),'Raps':('e6d045','bda634'),
             'Stoppel':('cda970','a88656')}
    for name,(light,dark) in tones.items():
        surface(name,light,.92,texture=(dark,(1.3,1.3,2),.01))
    hecke = [foliage('Wallhecke '+h,h) and 'Wallhecke '+h for h in ('35502a','4a662b','5e7838')]
    cuts = (33.,35.4,38.2,41.6,45.8,51.,57.5,65.,74.)
    phase = [q.uniform(0,6) for _ in cuts]

    def edge(j, x):
        if j == 0:
            return ufer_fern(x)
        return cuts[j]+(.16*(cuts[min(j+1,8)]-cuts[j-1])*sin(.21*x+phase[j]) if j<8 else 0.)

    def blob(b, x, d, h, w=1.):
        z, k = weite(d)-.03, 5 if d<45 else 4
        form = ((.5,0.,0.),(.62,.5,.5),(.36,.88,.2)) if d<45 else ((.58,0.,0.),(.42,.8,.4))
        rings(b,[[(x+w*h*e*cos(i*2*pi/k+t),d+w*h*e*sin(i*2*pi/k+t),z+h*v) for i in range(k)] for e,v,t in form],
              q.choice(hecke))
    for j in range(8):
        b, green = city_parts(), city_parts()
        k = .85**j
        x, last = -40.-q.uniform(0,4), None
        while x < 40:
            w = q.uniform(2.6,6.4)*(.62+.38*k)
            tone = last = q.choice([t for t in tones if t!=last and (t!='Raps' or q.random()<.35)])
            n = max(1,round(w/1.3))
            for i in range(n):
                u, v = x+w*i/n, x+w*(i+1)/n
                low = .24 if j==0 else 0.
                ring = (u,edge(j,u)+low), (v,edge(j,v)+low), (v,edge(j+1,v)), (u,edge(j+1,u))
                b.face([(a,c,weite(c)) for a,c in ring],tone)
                if j == 0:
                    b.face([(u,edge(0,u)-.1,spiegel-.2),(v,edge(0,v)-.1,spiegel-.2),
                            (v,edge(0,v)+low,weite(edge(0,v)+low)),(u,edge(0,u)+low,weite(edge(0,u)+low))],'Weide')
            # Hedge banks follow the far side and the cross boundary of the parcel.
            u = x
            while u < x+w:
                if q.random() < .84:
                    tall = 1.9 if q.random()<.14 else 1.
                    blob(green,u,edge(j+1,u)-.06,q.uniform(.13,.27)*k*tall,q.uniform(.9,1.5))
                u += q.uniform(.16,.34)*k*1.3
            for t in (.15,.35,.55,.75):
                if q.random()<.7:
                    blob(green,x,edge(j,x)+(edge(j+1,x)-edge(j,x))*t,q.uniform(.12,.22)*k,1.2)
            if j == 0:
                # Willows and alders on the far bank.
                for i in range(round(w/.42)):
                    u, h = x+q.uniform(0,w), q.uniform(.22,.62)
                    v = edge(0,u)+.34+q.uniform(0,.3)
                    for a,e in ((0.,1.),(.34,.74),(-.3,.8),(.08,.6)):
                        blob(green,u+a*h,v-.2*abs(a),h*e*q.uniform(.9,1.1),.8)
            elif q.random()<.3 and w>3:
                # A farm under its own oaks: a long red roof and a few barns.
                u = x+w*q.uniform(.3,.7)
                v = edge(j,u)+(edge(j+1,u)-edge(j,u))*.5
                for a,c,l in ((0,0,.62),(.62,.2,.42),(-.5,.35,.36)):
                    f = city_parts()
                    f.block(0,0,.08*k,l*k,.24*k,.16*k,q.choice(('Ziegelmauer','Putz weiß')))
                    dachstuhl(f,(-l*k/2,0),(l*k/2,0),.12*k,.16*k,.32*k,q.choice(dach),wall='Ziegelmauer',lip=.02)
                    setze(b,f,u+a*k,v+c*k,weite(v+c*k),q.uniform(-.3,.3))
                for a in (-.95,-.75,.98,1.2,.3):
                    blob(green,u+a*k,v+.5*k,q.uniform(.3,.46)*k,.95)
            elif q.random()<.42:
                # A small wood of oak and beech.
                u, v = x+w*q.uniform(.3,.7), edge(j,x)+(edge(j+1,x)-edge(j,x))*q.uniform(.3,.7)
                for i in range(26):
                    t, e = q.uniform(0,2*pi), sqrt(q.random())
                    blob(green,u+1.7*k*e*cos(t),v+.7*e*sin(t),q.uniform(.3,.44)*k,q.uniform(.8,1.1))
            x += w
        for parts,label in ((b,'Felder'),(green,'Wallhecken')):
            ob = bd.put(parts,f'Münsterland • {label} {j+1}',0,0,0,haze=.06+.042*j,paint=True)
            ob.data.polygons.foreach_set('use_smooth',[parts is green]*len(ob.data.polygons))

    for x,d,h,head,wall in ((-9.8,44.,1.15,'needle','Baumberger grau'),(7.6,47.,1.2,'needle','Ziegelmauer'),
                            (15.8,42.,1.25,'helm','Baumberger grau'),(-22.,48.,1.1,'spire','Ziegelmauer'),
                            (1.4,58.,.95,'needle','Baumberger grau'),(27.,50.,1.1,'spire','Ziegelmauer')):
        dorf = city_parts()
        for i in range(12):
            f = city_parts()
            l = q.uniform(.26,.4)
            f.block(0,0,.08,l,.2,.16,q.choice(('Putz weiß','Ziegelmauer','Putz creme')))
            dachstuhl(f,(-l/2,0),(l/2,0),.1,.16,.29,q.choice(dach),wall='Putz creme',lip=.02)
            if i%3:
                f.block(q.uniform(-.1,.1),-.1,.085,.05,.012,.06,'Schaufenster')
            u, v = x+q.uniform(-1.7,1.7), d+q.uniform(-1.4,.9)
            setze(dorf,f,u,v,weite(v),q.uniform(-.4,.4))
        bd.put(dorf,'Münsterland • Dorf',0,0,0,haze=.2,paint=True)
        bd.put(bd.church(h,1,wall=wall,roof='Hohlziegel 3',cap='Schieferdach',head=head),
               'Münsterland • Dorfkirche',x,d,weite(d),.6,haze=.2,flood=.1,paint=True)
    bd.put(muehle(1.4),'Mühlenhof • Bockwindmühle',3.35,34.7,weite(34.7),-.25,haze=.08)
    bd.put(bd.windmill(.95),'Münsterland • Windmühle',-15.3,41.,weite(41.),.2,haze=.16,paint=True)
    bd.put(bd.tv_tower(3.1),'Fernmeldeturm',20.6,37.,weite(37.),haze=.18)
    for x,d,h,a in ((-12.6,60,1.75,.2),(-11.,66,1.6,.9),(-14.6,67,1.5,1.5),(9.8,62,1.7,.6),(11.9,68,1.5,1.2),
                    (13.3,63,1.6,.1),(-24.5,64,1.6,.5),(22.6,64,1.7,.8),(24.6,69,1.5,.2)):
        bd.put(bd.turbine(h,angle=a),'Münsterland • Windkraft',x,d,weite(d)-.05,.12,haze=.22,paint=True)
    fuss = .5-3.52/lens.rise
    bd.hills('Teutoburger Wald',[(-27,.62),(-20,.8),(-14,.66),(-8,.9),(-3,.74),(3,.98),(9,1.1),(14,.9),(19,1.08),
                                 (27,.84)],d=122.,foot=fuss,haze=.6,seed=9)
    bd.hills('Baumberge',[(-27,.66),(-21,.6),(-15,.4),(-9,.26),(-4,.32),(2,.2),(8,.3),(14,.46),(20,.6),(27,.54)],
             d=98.,foot=fuss+.002,haze=.36,seed=4,lights=70)


aasee()
muensterland()

group('18  •  Plätze und Linden')
q = Random(1225)
rasen = (((-12.9,-2.3),(-7.5,-2.6),(-8.2,6.4),(-12.6,8.)),((-18.4,-1.9),(-14.1,-2.2),(-13.8,8.4),(-17.9,9.4)),
         ((-16.9,-9.2),(-14.5,-9.2),(-14.2,-3.4),(-16.6,-3.3)),
         ((1.75,17.6),(4.55,17.5),(4.5,21.7),(1.9,21.9)),((5.85,17.4),(8.7,17.2),(8.6,21.1),(5.8,21.4)))


def im_garten(u, v):
    """From the axes of the Clemensgarten to the scene."""
    x, d, a = garten
    return x+u*cos(a)-v*sin(a), d+u*sin(a)+v*cos(a)


surface('Buchs','4d6a34',.85,texture=('34502a',(7,7,7),.02))
hecken = city_parts()
for u in (-1.1,1.1):
    for v in (-2.25,2.25):
        rasen += (tuple(im_garten(u+a*.82,v+e*1.75) for a,e in ((-1,-1),(1,-1),(1,1),(-1,1))),)
        for s in (-1,1):
            hecken.block(u+s*.82,v,.11,.13,3.63,.22,'Buchs')
            hecken.block(u,v+s*1.75,.11,1.77,.13,.22,'Buchs')
            for w in (-1.3,0,1.3):
                hecken.vertical(u+s*.55,v+w,.02,.58,.14,'Buchs',.01,7)
hecken.draw('Clipped hedges • Clemensgarten',*garten[:2],0,garten[2])
kante = city_parts()
for quad in rasen:
    def flaeche(i, j, quad=quad):
        u, v = i/8, j/10
        weights = (1-u)*(1-v), u*(1-v), u*v, (1-u)*v
        x, d = (sum(w*p[k] for w,p in zip(weights,quad)) for k in (0,1))
        return xyz(x,d,G(x,d)+.04)
    grid_mesh('Continuous park',8,10,flaeche,'Domplatz')
    for (x,d),(u,v) in zip(quad,quad[1:]+quad[:1]):
        for i in range(8):
            a, c = ((x+(u-x)*t/8,d+(v-d)*t/8) for t in (i,i+1))
            kante.tube((*a,G(*a)+.03),(*c,G(*c)+.03),.035,'Rinne',n=4)
kante.draw('Domplatz • Einfassung',0,0,0)

b = city_parts()
markisen = ('c23b30','2f6f9f','3f8a55','d79a2b','c23b30','7a3f6b','2f6f9f')
staende = [(x-1.28*i,d+.1*i) for x,d,n in ((-6.3,-8.7,6),(-7.1,-6.5,6),(-8.2,-4.4,4)) for i in range(n)]
for i,(x,d) in enumerate(staende):
    marktstand(b,x+q.uniform(-.1,.1),d,-.07+q.uniform(-.05,.05),markisen[i%7],q)
b.draw('Wochenmarkt',0,0,0)
brunnen('Lambertibrunnen',.12,-4.4)
brunnen('Clemensgarten • Brunnen',*garten[:2])

baeume('Domplatz',[(*markt(s,-2.6)[:2],q.uniform(1.4,1.65)) for s in (64.6,67.,69.4,71.8,74.2,76.6)]+
       [(x,d,q.uniform(1.25,1.5)) for x,d in (
           (-12.2,-1.3),(-12.1,1.2),(-12.,3.7),(-11.9,6.2),(-14.8,-1.),(-14.7,1.5),(-14.5,4.),(-14.4,6.5),
           (-17.7,-1.),(-17.6,1.7),(-17.4,4.4),(-17.2,7.1),(-16.3,-8.4),(-15.1,-6.9),(-17.2,-4.3),(-15.1,-4.3),
           (-12.6,-10.6),(-9.8,-11.),(-6.8,-11.2),(-19.6,-12.4),(-17.6,-11.9),(-21.7,-12.8),(-8.7,-1.8),
           (-6.6,6.9),(-5.2,7.9),(-13.,10.),(-15.4,10.9),(-17.8,11.4))])
baeume('Michaelisplatz',[(x,d,q.uniform(1.25,1.55)) for x,d in (
    (-3.4,-17.8),(-1.1,-18.4),(1.3,-18.7),(3.1,-17.6),(-2.5,-15.3),(-.2,-15.9),(2.,-16.),(-4.4,-13.4),(-1.5,-12.9))])
baeume('Lambertikirchplatz',[(1.7,-4.75,1.15),(2.9,-4.2,1.05)],1.4)
baeume('Syndikatplatz',[(*markt(s,o)[:2],h) for s,o,h in (
    (13.8,4.5,1.3),(16.1,4.9,1.45),(18.4,4.6,1.35),(14.6,6.9,1.25),(17.3,7.1,1.4),(20.8,4.7,1.2))],1.3)
baeume('Alter Steinweg',[(x,d,1.15) for x,d in ((6.6,4.2),(8.1,4.9),(9.5,4.4),(7.4,6.3))],.8)
baeume('Schlossplatz',[(x+q.uniform(-.1,.1),17.9+1.05*k,q.uniform(.82,1.))
                       for x in (1.5,4.75,5.6,9.) for k in range(4)],.6,fernlaub)
baeume('Clemensgarten',[(*im_garten(u,v),q.uniform(1.15,1.4)) for u in (-2.3,2.3) for v in (-3.9,-2.,2.,3.9)])
wiesen = [(-27.+1.5*i+q.uniform(-.5,.5),26.3+q.uniform(-.3,1.3)-.02*i,q.uniform(.62,1.)) for i in range(36)]
wiesen = [t for t in wiesen if q.random()<.62]
wiesen += [(q.uniform(14.5,25),q.uniform(27.6,32.4),q.uniform(.6,.95)) for i in range(26)]
# The sculptures stay in view.
baeume('Aaseewiesen',[(x,d,h) for x,d,h in wiesen if d<ufer_nah(x)-.35 and not -.8<x<3.6],.35,fernlaub)
gassen = []
for off in (7.75,14.7,18.4,-7.6,-14.6):
    s = 25. if off>0 else 6.
    while s < 66:
        x,d,_ = markt(s,off)
        if d<4.2 and grund.fits(x,d,.62,.62):
            gassen.append((x,d,q.uniform(1.4,1.75)))
            grund.reserve(x,d,.7,.7,fixed=True)
        s += q.uniform(1.8,4.6)
baeume('Gassen',gassen)
gaerten = []
for x,d in hoefe:
    if len(gaerten)<90 and grund.fits(x,d,.86,.86):
        gaerten.append((x,d,q.uniform(.85,1.25)))
        grund.reserve(x,d,.8,.8,fixed=True)
baeume('Höfe',gaerten,.8)

group('19  •  Leezen, Menschen, Cafés')
b = city_parts()
stellen = [(s+q.uniform(-.4,.4),-1) for s in range(2,49,3)]+[(s,1) for s in (3,7,10.5,14,18,21.5)]
stellen += [(s,-1) for s in (50.5,53.5,59.5,62.8,67.3,70.,72.4,75.)]+[(s,1) for s in (50.5,53.5,56.5,59.5,62.8,65.,67.3)]
for s,side in stellen:
    x,d,h = markt(s,1.47*side)
    staender(b,x,d,h+pi/2-.2*side,q.randint(6,11),q)
for x,d,h,n in ((-5.4,-12.3,.2,9),(-3.4,-14.2,-.2,9),(.6,-14.4,.5,10),(3.,-14.6,.9,8),(-7.9,7.9,2.5,10),
                (-10.4,9.7,2.5,10),(-6.3,4.9,1.6,8),(1.5,-3.6,1.3,8),(-13.5,-10.2,0.,12),(-10.9,-9.9,.1,10),
                (-8.,-9.9,.1,9)):
    staender(b,x,d,h,n,q)
b.draw('Leezen • abgestellt',0,0,0)

busse = (14.,.62,0.), (65.8,-.62,pi)
for s,off,turn in busse:
    x,d,h = markt(s,off)
    bus(x,d,h+turn)
b = city_parts()
jacken = ('c8402f','2f5f8a','e2b13c','3f7f5a','ede6d6','6a4a7a','d9743a','31414f','b9c4c8','a8324a')
fahrten = [(-13.4,-1.5,1.6),(-13.3,3.,-1.5),(-10.,-3.2,.1),(-15.6,-2.7,3.1),(-6.9,.4,1.7),(-7.,3.1,-1.4),
           (-9.4,8.9,-.5),(-12.4,8.9,2.6),(-19.,-2.6,.05),(-3.,-11.,-.7),(-4.6,-10.4,2.6),(1.8,-13.2,2.2),
           (-6.4,-15.6,.3)]
for i in range(70):
    # Keep to the right. A few turn off towards the church and the Domplatz.
    s, side = q.uniform(.5,77) if i<54 else q.uniform(60,79), q.choice((-1,1))
    x,d,h = markt(s,side*q.uniform(.22,1.))
    if all(abs(s-e)>1.3 for e,_,_ in busse):
        fahrten.append((x,d,h+(0 if side>0 else pi)+(q.uniform(-.1,.1) if i<54 else q.choice((0,.5,-.5)))))
for x,d,h in fahrten:
    rad(b,x,d,h,q.choice(tones_rad),s=.36,rider=q.choice(jacken),r=q)
b.draw('Leezen • unterwegs',0,0,0)

leute = [markt(q.uniform(1,77),q.choice((-1,1))*q.uniform(1.3,1.66))[:2] for i in range(70)]
leute += [(q.uniform(-14.5,-5.6),q.choice((-9.7,-7.6,-5.4,-3.3))+q.uniform(-.25,.25)) for i in range(64)]
for lo,hi,near,far,n in ((-13.7,-13.1,-2,9,12),(-4.5,3.5,-18.5,-11.6,16),(-1.,1.2,-6.3,-3.,12),(-12,-6,8.4,9.2,12),
                         (-7.2,-6.8,-2,7,10)):
    leute += [(q.uniform(lo,hi),q.uniform(near,far)) for i in range(n)]
strollers('Münster • Passanten',48,[(x,d,G(x,d)+.02,q.choice((1,2,2,3))) for x,d in leute
                                    if grund.fits(x,d,.2,.2)],jacken,.255)

b = city_parts()
creme, rot, blau = 'f4ead4', 'c23b30', '2f6f9f'
for s,off,n,tone in ((4.6,-1.4,3,creme),(12.4,-1.4,2,rot),(21.,-1.4,3,creme),(30.4,-1.4,2,blau),(38.6,-1.4,3,creme),
                     (45.6,-1.4,2,rot),(51.8,1.4,3,creme),(56.2,1.4,2,rot),(60.8,1.42,2,creme),(50.4,-2.5,3,creme),
                     (51.,-3.4,2,rot),(54.6,-2.4,3,creme)):
    for k in range(n):
        schirm(b,*markt(s+.62*k,off)[:2],tone,.86)
for x,d,tone in ((.35,-6.05,creme),(1.,-5.75,rot),(-.35,-5.55,creme),(-2.2,-14.1,creme),(-1.4,-14.3,creme),
                 (.5,-13.2,rot),(1.3,-14.6,creme),(-3.6,-16.4,rot),(-11.4,10.3,creme),(-12.2,10.7,creme)):
    schirm(b,x,d,tone)
b.draw('Cafés • Schirme',0,0,0)

b = city_parts()
lacke = ('b8322b','e8e4dc','31475f','8d959c','2c3136','d9a43a','5f7f8c','efece6')
for off in (8.3,15.3,19.,-8.2,-15.2,-22.4):
    s = 2.
    while s < 66:
        x,d,h = markt(s,off+q.choice((-.3,.3)))
        if d<4 and abs(lens.see(x,d,0)[0])<24 and grund.fits(x,d,.6,.34,h):
            auto(b,x,d,h+q.choice((0,pi)),q.choice(lacke))
        s += q.uniform(1.1,3.4)
b.draw('Domburg • Autos',0,0,0)

group('20  •  Laternen')
for s,side in [(s,-1) for s in (*range(3,49,5),52,58,63.6,69,71.5,77)]+[(s,1) for s in (5,10,15.5,20.5,55,61,66.4,74,81)]:
    x,d,_ = markt(s,side*1.28)
    city_lamp(x,d,G(x,d)+.01,.66,'classic',17.)
b = city_parts()
stellen = [(-7.1,-1.),(-7.3,5.),(-13.4,-2.8),(-13.4,2.4),(-13.3,7.6),(-9.6,-3.2),(-5.7,-10.6),(-10.6,-10.),
           (-16.4,-2.6),(-3.,-13.6),(1.2,-17.3),(.9,-3.9),(-6.9,9.),(-11.,10.6),(7.9,5.6),(5.2,18.3),(5.2,21.)]
stellen += [markt(s,off)[:2] for off in (8.3,15.3,22.3,-8.2,-15.2) for s in range(8 if off<0 else 30,64,7)]
for x,d in stellen:
    if d>4 or grund.fits(x,d,.2,.2):
        laterne(b,x,d,14.)
b.draw('Domburg • Laternen',0,0,0)
for p in lights[::2]:
    lamp('Marktstand',xyz(*p),6.,.12,'ffd08a')
x,d,_ = markt(58.6,-1.6)
strahler((x,d,.25),(5.2,-9.4,2.4),30.)
strahler((-3.4,-3.6,.3),(-1.,-.5,4.6),34.)
strahler((1.2,-4.6,.3),(2.2,-1.8,1.9),16.)
for z,watt in ((5.75,13.),(7.,9.)):
    lamp('Türmerstube',xyz(-1,0,z),watt,.1,'ffb866')

group('09  •  Boden')
grid_mesh('Road bed',36,31,lambda i,j:xyz(i*2.4-43.2,-68+j*2.4,G(0,-68+j*2.4)-.02),'Pflaster')
strasse, roggenmarkt = city_parts(), city_parts()
steps = 140
for i in range(steps):
    s, t = (k*markt.length/steps for k in (i,i+1))
    # Behind the church the street lies on the ground of the old town.
    hinten = markt(s)[1] > 4.7
    for lo,hi,m,z in ((-1.62,1.62,'Kopfsteinpflaster',.006),(-1.2,-1.1,'Rinne',.011),(1.1,1.2,'Rinne',.011)):
        ring = [markt(e,o)[:2] for e,o in ((s,hi),(t,hi),(t,lo),(s,lo))]
        (roggenmarkt if hinten else strasse).face([(x,d,G(x,d)+z+.01*hinten) for x,d in ring],m)
strasse.draw('Ground cover • Prinzipalmarkt',0,0,0)
roggenmarkt.draw('Roggenmarkt',0,0,0)
