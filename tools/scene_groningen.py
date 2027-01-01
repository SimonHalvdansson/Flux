"""Groningen. The Groninger Museum on its islands in the Verbindingskanaal, looking north (358 degrees) from above the station.

The evening sun stands on the left. Beyond the singel rise the Aa church, the Martini tower and the Forum, then the flat
Ommeland with ditches, canals, church mounds and turbines, up to a strip of the Wadden Sea.
"""
from math import atan2, cos, exp, hypot, log, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 13., 230., 3.4
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from civic import lathe, polygon, rings, strollers
from dutch_gables import gabled_roof, gevel, spiegel
from hillside import TreeSpan, color, foliage

paint, water_level = Random(1994), -.7

for name,tone,shade in (
        ('Wit','f1ece0','d6cfbf'), ('Crème','eadfc4','cbbb98'), ('Zandgeel','dcc391','b89c69'), ('Lichtgrijs','d2cfc7','aaa69b'),
        ('Klinkers','9a7f71','745d52'), ('Plein','aba08f','8a7f72'), ('Stoep','b9aea1','968b80'), ('Arduin','999c9c','74787b'),
        ('Asfalt','7a7b7f','5f6064'), ('Fietspad','b4553c','8f412e'), ('Gras','7f9d50','587639'), ('Ballast','9a8f86','746a63'),
        ('Beton','cfcabf','aaa499'), ('Perron','a59b8e','857b70')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade in (('Baksteen','a75c46','77402f'), ('Baksteen donker','8a4c3c','5d3327'), ('Baksteen licht','bd8063','925b43'),
                        ('Groninger rood','9c4735','733024'), ('Kaaimuur','96705d','6d4e40'), ('Bentheimer','cdc4b2','a1967f')):
    city_bond(surface(name,tone,.78,texture=(shade,(2.2,2.4,3.),.014)))
for name,tone,shade in (('Pannen','b75f42','86422d'), ('Pannen donker','8f4b39','643225'), ('Pannen licht','c67d58','975739'),
                        ('Pannen zwart','55565d','383a41'), ('Leien','626d7a','414b58')):
    city_bond(surface(name,tone,.7,texture=(shade,(1.2,1.4,2.1),.02)),course=.115)
for name,tone,rough,metal in (
        ('Goudlaminaat','f0b22c',.3,.45), ('Goud licht','f7c445',.3,.45), ('Goud diep','e5a523',.3,.45), ('Goud voeg','a87620',.5,.2),
        ('Zinkdak','9aa5ad',.5,.1), ('Haag','4f6f3a',.9,0.), ('Scheepsgroen','2f5a45',.5,0.), ('Scheepsrood','8f3a2e',.5,0.),
        ('Scheepsblauw','2c4a68',.5,0.), ('Mosterd','d9a441',.6,0.), ('Zeegroen','7fb0a0',.6,0.),
        ('Roze','eba3ae',.6,0.), ('Roze licht','f3bcc2',.6,0.), ('Berkenbast','d9d6cc',.8,0.), ('Turkoois','8fd0c0',.6,0.), ('Turkoois licht','b2dfd0',.6,0.),
        ('Aluminium','b4bcc4',.32,.5), ('Aluminium donker','87909a',.4,.4), ('Staal blauw','a9c0d2',.4,.25),
        ('Staal grijs','8995a1',.42,.3), ('Staal licht','cfd9e0',.4,.2), ('Roest','b0583a',.6,.1), ('Lijn','2b3036',.6,0.),
        ('Brugblauw','4fa5d8',.5,0.), ('Goud','f0bd55',.3,.7), ('Gietijzer','2c3936',.45,.35), ('Eik','6f4b34',.6,0.),
        ('Zeil','fbf3e0',.7,0.), ('Oker geel','dcb05c',.75,0.), ('Oker licht','ecd08d',.75,0.), ('Bentheimer licht','ded6c6',.8,0.),
        ('Dolomiet','e4dac6',.7,0.), ('NS geel','f2c230',.45,.05), ('NS blauw','27407c',.45,.05),
        ('Arriva wit','eef0f0',.45,.05), ('Arriva blauw','2fa3b5',.45,.05)):
    surface(name,tone,rough,metal)
# Glass of trains, buses and boats: dark by day, lit from inside after sunset.
surface('Lichtraam','3f4b55',.25,glow=.34)
material('Lichtraam').node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1.,.6,.27,1.)
for name,tint,glow in (('Museumblauw','1974cd',.87),('IJsblauw','5ce6ee',1.26),
                       ('Meloen','ff6758',.82),('Robijn','cb2355',.48),('Torenrand','ffc260',1.45)):
    surface(name,tint,.39,.13,glow=glow)
surface('Kalksteen','d9c7ad',.68,texture=('9a9080',(6.,5.,2.5),.02))
surface('Kajuit','37495b',.26,glow=1.05)
material('Kajuit').node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color('ffca7c')
daken = ('Pannen','Pannen donker','Pannen licht','Pannen zwart','Leien','Pannen','Pannen zwart')
muren = ('Baksteen','Wit','Baksteen donker','Baksteen licht','Crème','Baksteen','Lichtgrijs','Baksteen donker','Zandgeel')
ruiten = ('cool','smoke','honey','cool','curtain','cool','amber','smoke','cool','honey','cool','amber')
mozaiek = ('e05a4a','f0b83c','3f9fc4','f4ead2','5dae7c','8a5fa8','ef8fa0','2f5f8f')


class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def soft(t, w):
    """A ramp that starts at zero with a bend of width w."""
    return t if t > 30*w else w*log(1+exp(t/w))


def glad(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def bocht(x):
    """The canal bends away to the north towards both road bridges."""
    return .12*(soft(x-9.,2.)+soft(-x-9.,2.))


A0, A1 = -18.7, -16.3   # the mouth of the A, the old harbour canal


def noord(x):
    return 4.4+bocht(x)


def zuid(x):
    """The basin opposite the station widens around the museum."""
    return -12.4+6.2*glad((abs(x)-9.5)/6.5)+bocht(x)


def weg(x):
    """Middle of the Stationsweg."""
    return -17.7+.5*bocht(x)


def langs(edge, x, o):
    """A point o metres beyond an edge, and the bearing of the edge there."""
    t = atan2(edge(x+.3)-edge(x-.3),.6)
    return x-o*sin(t), edge(x)+o*cos(t), t


def stappen(a, b, stap):
    n = max(1,round((b-a)/stap))
    return [a+(b-a)*i/n for i in range(n+1)]


def ribbon(p, xs, lo, hi, z, m, sub=1):
    for a,b in zip(xs,xs[1:]):
        for k in range(sub):
            p.face([(x,lo(x)+(hi(x)-lo(x))*t/sub,z) for x,t in ((a,k),(b,k),(b,k+1),(a,k+1))],m)


def bank_wall(p, xs, edge, z0, z1, m, way=1):
    for a,b in zip(xs,xs[1:]):
        p.face([(a,edge(a),z0),(b,edge(b),z0),(b,edge(b),z1),(a,edge(a),z1)][::way],m)


def plaat(q, pts, dikte, m, rand=None):
    """A plate of any outline in space. The points run counterclockwise seen from its face."""
    n = [sum(a[i]*b[j]-a[j]*b[i] for a,b in zip(pts,pts[1:]+pts[:1])) for i,j in ((1,2),(2,0),(0,1))]
    k = dikte/hypot(*n)
    terug = [tuple(p[i]-k*n[i] for i in range(3)) for p in pts]
    q.face(pts,m)
    q.face(terug[::-1],rand or m)
    for i in range(len(pts)):
        j = (i+1)%len(pts)
        q.face([pts[j],pts[i],terug[i],terug[j]],rand or m)


group('09  •  Verbindingskanaal')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .018
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .09
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('24403f'), color('5f8478')


def golf(i, j):
    x = -34.5+i*.3
    # Leave a column of waves inside each wall of the A. Rounding this
    # narrow arm inwards exposed a sliver of sky behind the moored tjalken.
    lo, hi = zuid(x)-.4, (18.8 if A0-.31 < x < A1+.31 else noord(x))+.4
    d = lo+(hi-lo)*j/52
    t = sin(.9*x+.5*d)+.5*sin(.3*x-1.1*d)
    h = .01*cos(1.9*x-.7*d+t)+.005*sin(4.1*x+1.3*d+.6*t)+.003*sin(2.3*x-6.2*d)
    return xyz(x,d,water_level+h)


grid_mesh('Verbindingskanaal',230,52,golf,'Fjord')
oevers = (stappen(-35.,A0,.7),stappen(A1,35.,.7))
zuidkant = stappen(-35.,35.,.7)
p = city_parts()
for xs in oevers:
    ribbon(p,xs,lambda x: noord(x)+.36,lambda x: 18.8,0.,'Klinkers',4)
ribbon(p,zuidkant,lambda x: -90.,lambda x: zuid(x)-.36,0.,'Klinkers',6)
p.draw('Road bed',0,0,0)
p = city_parts()
for xs in oevers:
    ribbon(p,xs,noord,lambda x: noord(x)+.36,0.,'Arduin')
ribbon(p,zuidkant,lambda x: zuid(x)-.36,zuid,0.,'Arduin')
p.draw('Quay coping',0,0,0)
p = city_parts()
for xs in oevers:
    bank_wall(p,xs,noord,water_level-.4,0.,'Kaaimuur')
bank_wall(p,zuidkant,zuid,water_level-.4,0.,'Kaaimuur',-1)
p.face([(A0,18.8,-1.1),(A0,noord(A0),-1.1),(A0,noord(A0),0.),(A0,18.8,0.)][::-1],'Kaaimuur')
p.face([(A1,18.8,-1.1),(A1,noord(A1),-1.1),(A1,noord(A1),0.),(A1,18.8,0.)],'Kaaimuur')
p.face([(A0,18.8,-1.1),(A1,18.8,-1.1),(A1,18.8,0.),(A0,18.8,0.)],'Kaaimuur')
p.draw('Kaaimuren',0,0,0)


group('10  •  Onderdelen')
def raam(f, u, y, z, w, h, lijst='Wit', fijn=1, glas=None):
    """A window in the wall v = y. fijn = 2 adds a sill and sash bars."""
    k = .034
    f.face([(u+a*(w/2+k),y-.012,z+b) for a,b in ((-1,-k),(1,-k),(1,h+k),(-1,h+k))],lijst)
    f.face([(u+a*w/2,y-.022,z+b) for a,b in ((-1,0),(1,0),(1,h),(-1,h))],glas or paint.choice(ruiten))
    if fijn > 1:
        f.block(u,y-.04,z-.05,w+.13,.08,.035,lijst)
        f.block(u,y-.031,z+h/2,.026,.014,h,lijst)
        f.block(u,y-.025,z+.58*h,w,.012,.028,lijst)


def spits(w, h, n=4):
    """Outline of a pointed window, w wide and h high."""
    z = h-.866*w
    boog = [(-w/2+w*cos(pi/3*i/n),z+w*sin(pi/3*i/n)) for i in range(n+1)]
    return [(-w/2,0.),(w/2,0.),*boog,*[(-u,v) for u,v in boog[-2::-1]]]


def galm(f, u, y, z, w, h, m='reveal', rand=None, stijlen=0):
    """A pointed opening with a stone border and mullions."""
    if rand:
        f.face([(u+a,y-.01,z+b) for a,b in spits(w+.1,h+.08)],rand)
    f.face([(u+a,y-.02,z+b) for a,b in spits(w,h)],m)
    for i in range(stijlen):
        f.block(u+((i+1)/(stijlen+1)-.5)*w,y-.03,z+(h-.6*w)/2,.03,.02,h-.6*w,rand or 'Bentheimer licht')


def zadel(q, u, v, w, l, h, rise, dak, muur=None, over=.05, turn=0.):
    """A saddle roof over a body of w x l. The ridge runs along l."""
    r = Plot(q,u,v,h,turn)
    a, b, k = w/2, l/2, 2*rise/w
    for t in (-1,1):
        r.face([(t*(a+over),-t*b,-k*over),(t*(a+over),t*b,-k*over),(0,t*b,rise),(0,-t*b,rise)],dak)
        if muur:
            r.face([(t*a,t*b,0),(-t*a,t*b,0),(0,t*b,rise)],muur)


def schilddak(q, w, l, h, rise, dak, over=.07):
    """A hipped roof with its ridge along the longer side."""
    a, b = w/2+over, l/2+over
    e, f = max(.02,a-.85*b), max(.02,b-.85*a)
    voet = [(-a,-b),(a,-b),(a,b),(-a,b)]
    rings(q,[[(u,v,h-.05) for u,v in voet],[(u,v,h) for u,v in voet],
             [(s*e,t*f,h+rise) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]],dak)


def kapel(q, u, v0, t, h, k, w, f, muur, dak):
    """A dormer t metres up a roof of pitch k that starts at v0 and the height h."""
    v, z = v0+t, h+k*t
    back = v+f/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u-w/2,v,z+f)],'Wit')
    raam(q,u,v,z+.16*f,.62*w,.68*f,'Wit')
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],muur)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],muur)
    q.block(u,(v+back)/2-.03,z+f+.02,w+.1,back-v+.06,.045,dak)


def schouw(q, u, v, z0, z1, w=.17):
    q.block(u,v,(z0+z1)/2,w,w*1.3,z1-z0,paint.choice(('Baksteen','Baksteen donker','Baksteen licht')))
    q.block(u,v,z1,w*1.3,w*1.6,.045,'Arduin')
    for s in (-1,1):
        q.block(u,v+s*.05,z1+.06,.06,.06,.09,'Pannen donker')


lichten = []


def lantaarn(p, x, d, z=0., h=1.1, watt=0., arm=0., turn=0.):
    """A lamp post, with a lantern on top or on an arm over the road."""
    p.vertical(x,d,z,z+.14,.045,'Gietijzer',.028,n=6)
    p.vertical(x,d,z+.14,z+h,.019,'Gietijzer',n=5)
    u, v = x+arm*cos(turn), d+arm*sin(turn)
    if arm:
        p.tube((x,d,z+h-.05),(u,v,z+h+.02),.014,'Gietijzer',n=4)
    lathe(p,u,v,[(z+h,.032),(z+h+.12,.058)],'opal',4,pi/4)
    lathe(p,u,v,[(z+h+.12,.074),(z+h+.18,.012)],'Gietijzer',4,pi/4)
    if watt:
        lichten.append(((u,v,z+h-.08),watt))


def huis(p, x, d, z, w, l, h, lagen, muur, dak, turn=0., stijl='trap', rise=None, *, assen=None, fijn=2, lijst='Wit', kapellen=0,
         schouwen=1, winkel=False):
    """A town house, w x l on plan and h to the eaves. Its front looks towards -v."""
    q = Plot(p,x,d,z,turn)
    s, a, b = h/lagen, w/2, l/2
    assen = assen or max(2,round(w/(.86*s)))
    q.block(0,0,h/2,w,l,h,muur)
    for side,facing in enumerate((cos(turn),-sin(turn),-cos(turn),sin(turn))):
        if facing < .08:
            continue
        span, out = (l,a) if side%2 else (w,b)
        n = max(1,round(span*assen/w)) if side%2 else assen
        f, t = Plot(q,0,0,0,side*pi/2), span/n
        deur = paint.randrange(n)
        for j in range(lagen):
            for i in range(n):
                u = (i+.5)*t-span/2
                if side == j == 0 and i == deur:
                    f.block(u,-out-.01,.02,.36*s+.12,.12,.05,'Arduin')
                    f.face([(u+c*.18*s,-out-.02,e) for c,e in ((-1,.04),(1,.04),(1,.7*s),(-1,.7*s))],paint.choice(('2f4a3c','5a2f28','27384e','3c3a38')))
                    f.face([(u+c*.18*s,-out-.02,e) for c,e in ((-1,.73*s),(1,.73*s),(1,.9*s),(-1,.9*s))],'honey')
                elif winkel and j == side == 0:
                    raam(f,u,-out,.08,.8*t,.68*s,lijst,1,paint.choice(('honey','amber','cool','honey')))
                else:
                    raam(f,u,-out,(j+.2)*s,min(.5*t,.42*s),.62*s,lijst,fijn if side == 0 else 1)
        f.block(0,-out,.04,span+.02,.05,.08,'Arduin')
    if stijl in ('trap','klok','hals','tuit'):
        rise = rise or .72*w
        k = 0.
        gabled_roof(q,stijl,w,l,h,rise,dak,muur,lijst,over=.05,step_width=1.7)
        for u,v in ((-.18*w,.12),(.18*w,.12),(0,.5)) if stijl != 'hals' else ((0,.14),(0,.56)):
            raam(q,u,-b,h+v*rise,.24*s,.4*s,lijst,fijn)
        top = h+.4*rise
    elif stijl == 'schild':
        rise = rise or .3*min(w,l)
        k = rise/(.5*l) if l < w else rise/(.5*l-(.5*l-.425*w))
        schilddak(q,w,l,h,rise,dak)
        top = h+.7*rise
    elif stijl == 'mansarde':
        rise = rise or .34*l
        k, voet = 0., [(-a-.05,-b-.06),(a+.05,-b-.06),(a+.05,b+.06),(-a-.05,b+.06)]
        knik = [(-a+.0,-b+.2),(a-.0,-b+.2),(a-.0,b-.2),(-a+.0,b-.2)]
        rings(q,[[(u,v,h) for u,v in voet],[(u,v,h+.72*rise) for u,v in knik],
                 [(-a+.02,-.05,h+rise),(a-.02,-.05,h+rise),(a-.02,.05,h+rise),(-a+.02,.05,h+rise)]],dak)
        n = max(1,assen-1)
        for i in range(n):
            u = ((i+.5)/n-.5)*.9*w
            q.block(u,-b+.12,h+.36*rise,.34*s,.32,.56*rise,'Wit')
            raam(q,u,-b-.04,h+.16*rise,.2*s,.4*rise)
        top = h+rise
    else:
        rise = rise or .42*l
        k = 2*rise/l
        zadel(q,0,0,l,w,h,rise,dak,muur,.07,pi/2)
        top = h+rise
    q.block(0,0,h-.03,w+.07,l+.07,.07,lijst)
    for i in range(kapellen if k else 0):
        kapel(q,((i+.5)/kapellen-.5)*(.86*w if stijl == 'lijst' else .5*w),-b,.2*b,h,k,min(.5*s,.6*w/kapellen),.46*s,muur,'Arduin')
    for i in range(schouwen):
        schouw(q,(.3 if i else -.34)*w*paint.uniform(.85,1.1),paint.uniform(.02,.2)*l,h+.1,top+paint.uniform(.2,.42)*s)


def rij(name, seed, x0, x1, line, w=(1.5,2.3), l=(3.3,4.1), h=(1.35,1.95), *, stijlen=('trap','klok','hals','lijst','tuit'),
        skip=None, fijn=2, winkel=False):
    """Houses side by side with their fronts on the curve d = line(x), from x0 to x1."""
    r, p = Random(seed), city_parts()
    x, last = x0, (None,None)
    while x < x1:
        k, m, e = r.uniform(*w), r.uniform(*l), r.uniform(*h)
        t = atan2(line(x+k/2+.3)-line(x+k/2-.3),.6)
        a = x+k/2*cos(t)-m/2*sin(t)
        b = line(x+k/2*cos(t))+m/2*cos(t)
        if skip and skip(x,x+k):
            x += .25
            continue
        x += k*cos(t)
        stijl = r.choice(stijlen)
        last = r.choice([q for q in muren if q != last[0]]), r.choice([q for q in daken if q != last[1]])
        huis(p,a,b+r.uniform(-.1,.12),0.,k,m,e,max(2,round(e/.62)),*last,t,stijl,fijn=fijn,winkel=winkel and r.random() < .7,
             kapellen=r.choice((0,1,2)) if stijl in ('lijst','schild') else 0,schouwen=r.choice((1,1,2)))
    p.draw(name,0,0,0)


group('11  •  Groninger Museum')
MX, MD, MT = 0., -3., -.13


def om(p, u=0., v=0., w=0., turn=0.):
    """A frame on the axis of the museum: u along the canal, v towards the city."""
    return Plot(Plot(p,MX,MD,0.,MT),u,v,w,turn)


def paneel(q, y, u0, u1, z0, z1, nu, nz, kleuren, voeg=.03, scheef=0.):
    """Cladding on the wall v = y in slabs of slightly different tints. scheef sets them a little out of true."""
    a, h = (u1-u0)/nu, (z1-z0)/nz
    for i in range(nu):
        for j in range(nz):
            u, z, m = u0+i*a, z0+j*h, paint.choice(kleuren)
            e, f = (scheef*paint.uniform(-1,1) for _ in range(2))
            q.face([(u+(voeg/2 if s < 0 else a-voeg/2),y+e*s+f*t,z+(voeg/2 if t < 0 else h-voeg/2)) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],m)


def bekleed(q, w, l, z0, z1, kern, kleuren, maat, voeg=.03, uit=.02, scheef=0.):
    """A box of w x l with slabs of about maat metres on the sides that show."""
    q.block(0,0,(z0+z1)/2,w,l,z1-z0,kern)
    nz = max(1,round((z1-z0)/maat[1]))
    for k in (0,1,3):
        span, out = (w,l) if k == 0 else (l,w)
        paneel(Plot(q,0,0,0,k*pi/2),-out/2-uit,-span/2,span/2,z0,z1,max(1,round(span/maat[0])),nz,kleuren,voeg,scheef)


p = city_parts()
q = om(p)
# The islands. The middle one swells out in front of the entrance.
ovaal = [(3.4*cos(a),-2.2+2.5*sin(a)) for a in (pi+pi*i/16 for i in range(17))]
omtrek = ((-4.45,-2.2),*ovaal,(4.15,-2.2),(4.15,2.1),(-4.45,2.1))
plaat(q,[(u,v,0.) for u,v in omtrek],.16,'Plein','Wit')
plaat(q,[(.9*u,.88*v,-.15) for u,v in omtrek],1.,'Kaaimuur')
for k,m in ((.9,'Roze licht'),(.82,'Plein'),(.6,'Turkoois licht'),(.53,'Plein')):
    q.face([(k*u,-2.2+k*(v+2.2),.006+.01*(1-k)) for u,v in ovaal],m)
for u,w in ((-6.2,3.82),(5.8,3.65)):
    q.block(u,0,-.62,w,4.5,.9,'Beton')
TW, TL, TH = 3.4, 2.6, 9.9
g = om(p,0.,.2)
bekleed(g,TW,TL,0.,TH,'Goud voeg',('Goudlaminaat','Goudlaminaat','Goudlaminaat','Goud licht','Goud diep'),(.43,.5),.02,.02,.007)
g.block(0,0,TH+.012,TW-.2,TL-.2,.03,'Ballast')
for u,v,k in ((-.8,.4,.5),(.5,-.3,.7),(1.,.6,.4)):
    g.block(u,v,TH+.09,k,.4,.14,'Staal grijs')
for t in (-1,1):
    g.block(0,t*(TL/2-.03),TH+.05,TW+.08,.12,.14,'Goud licht')
    g.block(t*(TW/2-.03),0,TH+.05,.12,TL-.16,.14,'Goud licht')
    g.block(t*(TW/2-.024),-TL/2-.013,TH/2,.056,.074,TH,'Goud licht')
    g.block(t*(TW/2-.104),-TL/2-.056,TH/2,.024,.014,TH-.15,'Torenrand')
g.block(0,-TL/2-.061,TH-.09,TW-.17,.03,.027,'Torenrand')
# The framed portal lines up with the footbridge.
f = om(p,0.,-1.25)
f.block(0,0,1.08,1.84,.5,2.16,'Goud diep')
for i in range(11):
    for j in range(13):
        if 1 < i < 9 and j < 10:
            continue
        u, z = (i-5)*.166, .083+j*.166
        f.face([(u-.076,-.262,z-.076),(u+.076,-.262,z-.076),(u+.076,-.262,z+.076),(u-.076,-.262,z+.076)],paint.choice(mozaiek))
f.face([(-.58,-.27,.02),(.58,-.27,.02),(.58,-.27,1.64),(-.58,-.27,1.64)],'Lichtraam')
for u in (-.29,0.,.29):
    f.block(u,-.285,.83,.025,.02,1.62,'Lijn')
for s in (-1,1):
    f.block(s*.587,-.311,.82,.033,.14,1.64,'IJsblauw')
    f.block(s*.915,-.26,1.072,.048,.066,2.18,'Robijn')
    f.block(s*.121,-.341,.412,.022,.057,.187,'Goud')
f.block(0,-.373,.947,1.37,.38,.057,'Museumblauw')
f.block(0,-.568,.943,1.32,.018,.022,'IJsblauw')
for z in (1.306,1.616):
    f.block(0,-.294,z,1.158,.038,.027,'Lijn')
for s,kleuren,kern in ((-1,('Turkoois','Turkoois licht','Turkoois'),'6fae9f'),(1,('Roze','Roze licht','Roze'),'c98590')):
    b = om(p,s*(TW/2+.71),.1)
    bekleed(b,1.4,2.3,0.,2.7,kern,kleuren,(.35,.45))
    b.block(0,0,2.72,1.5,2.4,.08,'Wit')
p.draw('Groninger Museum • gouden toren',0,0,0)

# De Lucchi's fort of Groningen brick carries Starck's round pavilion.
p = city_parts()
q = om(p,-6.2,0.,0.,-.04)


def taps(q, w, l, w1, l1, z0, z1, m):
    rings(q,[[(s*a/2,t*b/2,z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for a,b,z in ((w,l,z0),(w1,l1,z1))],m)


def leeuw(q,side):
    """Pair of carved lions on the corner piers of the brick pavilion."""
    r = Plot(q,side*1.69,-2.03,1.965,side*.17)
    r.block(0,0,.046,.474,.506,.092,'Kalksteen')
    lathe(r,0,.072,[(.077,.131),(.168,.191),(.319,.102),(.442,.125),(.474,.085)],'Kalksteen',8)
    for s in (-1,1):
        lathe(r,s*.132,.044,[(.092,.071),(.203,.098),(.286,.051)],'Kalksteen',7)
        r.tube((.088*s,-.044,.354),(.102*s,-.137,.114),.055,'Kalksteen',.035,6)
        r.block(.104*s,-.161,.127,.114,.137,.075,'Kalksteen')
    lathe(r,0,-.062,[(.339,.088),(.452,.174),(.573,.181),(.642,.113),(.683,.051)],'Kalksteen',9)
    for s in (-1,1):
        r.vertical(s*.107,-.112,.589,.683,.049,'Kalksteen',.028,6)
        r.tube((.063*s,-.202,.558),(.063*s,-.231,.556),.018,'Eik',n=6)
    lathe(r,0,-.201,[(.434,.051),(.489,.092),(.552,.047)],'Kalksteen',7)


taps(q,3.62,4.3,3.34,4.,-.2,1.75,'Groninger rood')
for s in (-1,1):
    leeuw(q,s)
    for t in (-1,1):
        r = Plot(q,s*1.69,t*2.03)
        taps(r,.52,.52,.42,.42,-.2,1.9,'Groninger rood')
        r.block(0,0,1.93,.5,.5,.07,'Lichtgrijs')
q.block(0,0,1.78,3.42,4.08,.08,'Lichtgrijs')
for i in range(5):
    q.block((i-2)*.56,-2.1,.95,.09,.08,.72,'reveal')
    r = Plot(q,0,0,0,pi/2)
    r.block((i-2)*.66,-1.76,.95,.09,.08,.72,'reveal')
R, N = 1.8, 24
lathe(q,0,0,[(1.8,R-.3),(2.02,R-.3)],'Lijn',36)
lathe(q,0,0,[(2.02,R-.05),(3.72,R-.05),(3.72,.2)],'Aluminium donker',48)
for i in range(N):
    r = Plot(q,0,0,0,2*pi*i/N)
    b = R*sin(pi/N)-.012
    y = -R*cos(pi/N)
    r.face([(-b,y,2.),(b,y,2.),(b,y,3.7),(-b,y,3.7)],'Aluminium')
    if cos(2*pi*i/N) > -.2:
        # A vase in relief on every plate.
        k = (1.,.8,1.12)[i%3]
        helft = [(.05,2.28),(.1*k,2.42),(.17*k,2.66),(.19*k,2.86),(.13*k,3.06),(.06,3.2),(.07,3.3),(.11,3.4)]
        polygon(r,spiegel(helft),y-.05,.055,'Staal licht')
lathe(q,0,0,[(3.7,R+.05),(3.84,R+.05),(3.84,R-.16),(3.76,R-.16)],'Aluminium',48)
lathe(q,0,0,[(3.76,.7),(4.02,.62),(4.06,.02)],'cool',16)
p.draw('Groninger Museum • Starck en De Lucchi',0,0,0)

# Coop Himmelb(l)au: plates of steel that seem to have been thrown on the east pavilion.
p = city_parts()
q = om(p,5.8,0.,0.,.03)
taps(q,3.45,4.3,3.45,4.3,-.2,1.5,'e8ded0')
for k,(span,out) in enumerate(((3.45,4.3),(4.3,3.45))):
    f = Plot(q,0,0,0,k*pi/2)
    for i in range(150):
        u, z = paint.uniform(-.49,.49)*span, paint.uniform(-.1,1.42)
        a, b, t = paint.uniform(.05,.11), .028, paint.uniform(-.7,.7)
        f.face([(u+e*a*cos(t)-g_*b*sin(t),-out/2-.008-.0004*(i%9),z+e*a*sin(t)+g_*b*cos(t)) for e,g_ in ((-1,-1),(1,-1),(1,1),(-1,1))],
               paint.choice(('5b93bd','e07f86','f0c65a','7fb58c','4a6fa5','d9674f','9a7fb8','8fc4d6')))
s = Plot(q,0,0,1.5,0.,.93)
platen = ((((-1.95,-2.,0),(-.3,-2.35,0),(-.1,-2.6,1.95),(-2.2,-2.25,1.4)),'Staal blauw'),
          (((-.42,-2.32,.05),(.5,-2.2,0),(.86,-2.66,2.15),(-.2,-2.72,1.6)),'Roest'),
          (((.44,-2.24,0),(2.05,-1.9,.1),(2.6,-2.5,1.35),(.66,-2.76,1.85)),'Staal licht'),
          (((2.,-1.9,0),(1.95,1.95,0),(2.4,2.1,1.5),(2.5,-2.3,1.2)),'Staal grijs'),
          (((-1.9,1.95,0),(-1.95,-2.,0),(-2.25,-2.2,1.42),(-2.1,2.05,2.05)),'Staal licht'),
          (((-2.3,-2.3,1.4),(-.05,-2.65,1.95),(.35,.4,2.6),(-2.15,2.1,2.05)),'Staal blauw'),
          (((.4,-2.8,1.8),(2.65,-2.5,1.3),(2.45,2.1,1.55),(.55,1.3,2.45)),'Staal grijs'),
          (((-1.6,-1.2,1.75),(.5,-1.55,2.05),(.95,-1.35,3.05),(-1.3,-1.,2.7)),'Staal licht'),
          (((.1,-.5,2.1),(2.05,-1.2,1.75),(2.5,-1.05,2.5),(.35,-.2,3.3)),'Roest'),
          (((-2.7,-1.7,1.05),(-1.5,-2.75,1.2),(-1.1,-2.6,2.15),(-2.4,-1.4,2.)),'Staal grijs'),
          (((1.3,-2.95,.6),(2.75,-2.55,.75),(2.95,-2.35,1.75),(1.55,-2.85,1.5)),'Staal blauw'))
for pts,m in platen:
    plaat(s,pts,.07,m,'Staal grijs')
    # Dark joints give the overlapping steel sheets their depth in full sun.
    for a,b in zip(pts,pts[1:]):
        s.tube(a,b,.024,'Lijn',n=5)
    # The architects' scribbles were cut out along the lines of the enlarged sketch.
    a, b, c, e = pts
    for i in range(4):
        t, u = paint.uniform(.1,.9), paint.uniform(.1,.9)
        i0 = [a[j]+(b[j]-a[j])*t for j in range(3)]
        i1 = [e[j]+(c[j]-e[j])*u for j in range(3)]
        k0, k1 = sorted(paint.uniform(0,1) for _ in range(2))
        n = (b[1]-a[1])*(e[2]-a[2])-(b[2]-a[2])*(e[1]-a[1]), (b[2]-a[2])*(e[0]-a[0])-(b[0]-a[0])*(e[2]-a[2]), (b[0]-a[0])*(e[1]-a[1])-(b[1]-a[1])*(e[0]-a[0])
        k = .012/hypot(*n)
        s.tube(*[tuple(i0[j]+(i1[j]-i0[j])*t+k*n[j] for j in range(3)) for t in (k0,k1)],.013,'Lijn',n=3)
s.block(0,-.2,.85,3.2,3.4,1.7,'honey')
for a,b in (((-1.4,-1.8,1.3),(-2.9,-3.1,2.7)),((.2,-1.6,1.9),(1.,-3.4,2.95)),((1.6,-1.,1.7),(3.1,-1.9,2.9)),((-.4,-.4,2.3),(-.9,-1.1,3.6))):
    s.tube(a,b,.03,'c03f2e',n=5)
p.draw('Groninger Museum • Coop Himmelblau',0,0,0)


group('12  •  Bruggen')
BX, BY, _ = om(None,0.,-4.62).point(0.,0.)
KX = .9                                    # where the footbridge meets the quay


def loopbrug():
    """The footbridge from the station to the portal, with a row of lamps."""
    p = city_parts()
    L, t = hypot(KX-BX,zuid(KX)-BY), atan2(KX-BX,BY-zuid(KX))
    q = Plot(p,KX,zuid(KX),0.,t)
    q.block(0,L/2,-.02,1.9,L+.1,.1,'Beton')
    q.block(0,L/2,.034,1.3,L+.08,.012,'Fietspad')
    for v in (.2*L,.5*L,.8*L):
        q.block(0,v,-.6,1.5,.16,1.1,'Beton')
    for s in (-1,1):
        q.block(s*.93,L/2,.38,.05,L,.035,'Brugblauw')
        q.block(s*.93,L/2,.1,.03,L,.025,'Brugblauw')
        for i in range(24):
            q.block(s*.93,(i+.5)/24*L,.2,.022,.022,.36,'Wit' if i%2 else 'Brugblauw')
    for i in range(4):
        for s in (-1,1):
            x, d, _ = q.point(s*.86,(i+.5)/4*L)
            lantaarn(p,x,d,.02,.95,1.4 if s < 0 else 0.)
    # The large blue entrance arch on the station bank. Recess the turquoise
    # lining behind the blue reveal so the two bands separate in free orbit.
    for s in (-1,1):
        q.block(s,0,.714,.18,.244,1.42,'Museumblauw')
        q.block(s*.894,.012,.714,.043,.132,1.432,'IJsblauw')
        q.block(s,0,.122,.281,.336,.216,'Lichtgrijs')
    arc = [(cos(j*pi/22),1.416+.637*sin(j*pi/22)) for j in range(23)]
    for a,b in zip(arc,arc[1:]):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.11,'Museumblauw',n=8)
        q.tube((.894*a[0],.012,.852*a[1]+.21),(.894*b[0],.012,.852*b[1]+.21),
               .026,'IJsblauw',n=6)
    # A miniature of the island plan turned on its side, with a seat facing
    # the bridge and the round pavilion at its head.
    f = Plot(q,-.707,.51*L,.04,.35)
    f.block(0,0,.072,.349,.511,.144,'Staal grijs')
    for s in (-1,1):
        f.tube((s*.14,0,.13),(s*.058,0,.431),.056,'Robijn',.04,5)
    f.block(.05,0,.226,.49,.272,.043,'IJsblauw')
    f.block(0,0,.559,.14,.107,.426,'Goud licht')
    f.block(0,0,.717,.534,.12,.068,'Museumblauw')
    f.tube((0,-.083,.932),(0,.054,.932),.151,'Meloen',n=14)
    f.tube((0,-.101,.932),(0,-.081,.932),.085,'Zeegroen',n=12)
    p.draw('Museumbrug',0,0,0)
    return q, L


brug, brug_lengte = loopbrug()


def ophaalbrug():
    """The sky-blue drawbridge that takes the cyclists on into town."""
    p = city_parts()
    x0, d0, _ = om(None,-3.75,2.05).point(0,0)
    x1, d1 = -4.3, noord(-4.3)
    L, t = hypot(x1-x0,d1-d0), atan2(x0-x1,d1-d0)
    q = Plot(p,x0,d0,0.,t)
    q.block(0,L/2,-.02,1.35,L+.2,.09,'Brugblauw')
    q.block(0,L/2,.03,1.2,L+.2,.012,'Fietspad')
    for s in (-1,1):
        q.block(s*.68,L/2,.36,.04,L,.035,'Brugblauw')
        for i in range(12):
            q.block(s*.68,(i+.5)/12*L,.2,.022,.022,.34,'Brugblauw')
        q.block(s*.78,.5*L,1.7,.17,.2,4.1,'Brugblauw')
        q.tube((s*.78,.5*L+1.5,3.3),(s*.78,.5*L-1.9,4.2),.07,'Brugblauw',.05,n=5)
        q.tube((s*.78,.5*L-1.84,4.18),(s*.7,.5*L-2.,.05),.014,'Wit',n=4)
    q.block(0,.5*L,3.62,1.7,.24,.2,'Brugblauw')
    q.block(0,.5*L+1.45,3.28,1.96,.46,.46,'Brugblauw')
    q.block(0,.5*L-1.86,4.18,1.62,.08,.08,'Brugblauw')
    p.draw('Werkmanbrug',0,0,0)


ophaalbrug()
HX = 18.4                                  # the road bridge into the Herestraat


def boogbrug(name, a, b, w, hoog, bogen, banen, palen, watt=0.):
    """A bridge on round arches from a to b. bogen: (middle, half span), banen: strips of the deck, palen: posts along u."""
    p, L = city_parts(), hypot(b[0]-a[0],b[1]-a[1])
    q = Plot(p,(a[0]+b[0])/2,(a[1]+b[1])/2,0.,atan2(b[1]-a[1],b[0]-a[0]))
    voet = water_level+.12

    def dek(u):
        return .02+hoog*(1-(2*u/L)**2)

    def welf(u, c, r):
        return voet+(dek(c)-.16-voet)*sqrt(max(0.,1-((u-c)/r)**2))
    us = {-L/2,L/2}
    for c,k in bogen:
        us |= {c+k*cos(pi*i/12) for i in range(13)}
        for s in (-1,1):
            e = [(c+s*k,-w/2,-1.),(c+s*k,w/2,-1.),(c+s*k,w/2,voet),(c+s*k,-w/2,voet)]
            q.face(e if s < 0 else e[::-1],'Kaaimuur')
    us = sorted(us)
    for s,t in zip(us,us[1:]):
        boog = next(((c,k) for c,k in bogen if abs((s+t)/2-c) < k),None)
        S, T = (welf(s,*boog),welf(t,*boog)) if boog else (-1.,-1.)
        for v0,v1,m in banen:
            q.face([(s,v0,dek(s)),(t,v0,dek(t)),(t,v1,dek(t)),(s,v1,dek(s))],m)
        q.face([(s,-w/2,S),(t,-w/2,T),(t,-w/2,dek(t)),(s,-w/2,dek(s))],'Kaaimuur')
        q.face([(t,w/2,T),(s,w/2,S),(s,w/2,dek(s)),(t,w/2,dek(t))],'Kaaimuur')
        if boog:
            q.face([(s,w/2,S),(t,w/2,T),(t,-w/2,T),(s,-w/2,S)],'Kaaimuur')
    n = round(L/.45)
    for s in (-1,1):
        for i in range(n):
            u, t = ((i+k)/n*L-L/2 for k in (0,1))
            v, e = s*(w/2-.05), .3
            q.face([(u,v-.05*s,dek(u)),(t,v-.05*s,dek(t)),(t,v-.05*s,dek(t)+e),(u,v-.05*s,dek(u)+e)][::-s],'Zandgeel')
            q.face([(u,v+.05*s,dek(u)),(t,v+.05*s,dek(t)),(t,v+.05*s,dek(t)+e),(u,v+.05*s,dek(u)+e)][::s],'Zandgeel')
            q.face([(u,v-.08,dek(u)+e),(t,v-.08,dek(t)+e),(t,v+.08,dek(t)+e),(u,v+.08,dek(u)+e)],'Wit')
        for u in palen:
            q.block(u,s*(w/2-.05),dek(u)+.2,.24,.24,.5,'Zandgeel')
            x, d, _ = q.point(u,s*(w/2-.05))
            lantaarn(p,x,d,dek(u)+.44,.75,watt if s > 0 or abs(u) < 2. else 0.)
    p.draw(name,0,0,0)
    return q, dek


here, here_dek = boogbrug('Herebrug',(HX-.5,noord(HX-.5)),(HX+.3,zuid(HX+.3)),2.8,.5,((0.,1.55),(-3.4,1.35),(3.4,1.35)),
                          ((-1.4,-1.05,'Stoep'),(-1.05,-.7,'Fietspad'),(-.7,.7,'Asfalt'),(.7,1.05,'Fietspad'),(1.05,1.4,'Stoep')),
                          (-5.,-1.75,1.75,5.),1.5)
boogbrug('A-brug',(A0,18.2),(A1,18.2),1.9,.24,((0.,1.),),((-.95,.95,'Klinkers'),),(-1.1,1.1),.9)


group('13  •  Stationsgebied')
p = city_parts()
ribbon(p,zuidkant,lambda x: weg(x)-1.25,lambda x: weg(x)+1.25,.012,'Asfalt')
for s in (-1,1):
    ribbon(p,zuidkant,lambda x: weg(x)+(1.55 if s > 0 else -2.35),lambda x: weg(x)+(2.35 if s > 0 else -1.55),.014,'Fietspad')
for x in stappen(-33.,33.,1.3):
    p.face([(x-.3,weg(x)-.022,.016),(x+.3,weg(x)-.022,.016),(x+.3,weg(x)+.022,.016),(x-.3,weg(x)+.022,.016)],'Wit')
for x in (1.,-10.4):
    for i in range(7):
        d = weg(x)-1.02+.34*i
        p.face([(x-.75,d-.085,.018),(x+.75,d-.085,.018),(x+.75,d+.085,.018),(x-.75,d+.085,.018)],'Wit')
ribbon(p,stappen(-35.,35.,1.),lambda x: -31.6,lambda x: weg(x)-2.62,.01,'Plein',3)
for a,b,m in ((-1.4,-1.05,'Stoep'),(-1.05,-.7,'Fietspad'),(-.7,.7,'Asfalt'),(.7,1.05,'Fietspad'),(1.05,1.4,'Stoep')):
    p.face([(HX+.3+a,weg(HX)+1.25,.028),(HX+.3+b,weg(HX)+1.25,.028),(HX+.3+b,zuid(HX+.3)+.02,.028),(HX+.3+a,zuid(HX+.3)+.02,.028)],m)
for xs in oevers:
    ribbon(p,xs,lambda x: noord(x)+1.12,lambda x: noord(x)+1.9,.012,'Asfalt')
for a,b,m in ((-1.05,-.7,'Fietspad'),(-.7,.7,'Asfalt'),(.7,1.05,'Fietspad')):
    p.face([(HX-.52+a,noord(HX)+.3,.016),(HX-.52+b,noord(HX)+.3,.016),(HX-1.1+b,18.8,.016),(HX-1.1+a,18.8,.016)],m)
# The walk from the station doors to the footbridge.
LOPER = ((-7.6,-31.2),(-4.6,-26.6),(-.6,-22.2),(.9,-20.4),(.9,-15.4),(KX,zuid(KX)-.4))
zomen = []
for i,(x,d) in enumerate(LOPER[:4]):
    (a,b),(c,e) = LOPER[max(0,i-1)], LOPER[min(3,i+1)]
    t = atan2(e-b,c-a)
    zomen.append(((x+.95*sin(t),d-.95*cos(t),.022),(x-.95*sin(t),d+.95*cos(t),.022)))
for (a,b),(c,e) in zip(zomen,zomen[1:]):
    p.face([a,c,e,b],'Klinkers')
p.draw('Stationsplein',0,0,0)


def ellips(x, d, a, b, n=28, turn=0.):
    return [(x+a*cos(t)*cos(turn)-b*sin(t)*sin(turn),d+a*cos(t)*sin(turn)+b*sin(t)*cos(turn)) for t in (2*pi*i/n for i in range(n))]


GAZON = ((5.9,-24.6,3.4,2.3,.1),(15.6,-22.7,4.4,1.45,.02))
p = city_parts()
for x0,x1 in ((-35.,-11.),(11.,35.)):
    ribbon(p,stappen(x0,x1,.6),lambda x: weg(x)+2.75,lambda x: zuid(x)-1.5,.02,'Gras',3)
for x,d,a,b,t in GAZON:
    p.face([(*q,.07) for q in ellips(x,d,a,b,turn=t)],'Gras')
ribbon(p,stappen(-35.,35.,2.),lambda x: -72.,lambda x: -58.4,.02,'Gras',4)
p.draw('Continuous park',0,0,0)
PADEN = (((-27.,-10.6),(-21.4,-11.8),(-16.,-9.8),(-12.4,-12.1)),((12.2,-12.3),(14.4,-10.4),(17.2,-10.9)),((20.,-10.6),(23.,-9.6),(27.,-10.8)))
p = city_parts()
for pad in PADEN:
    lijn = [(a+(c-a)*t,b+(e-b)*glad(t)) for (a,b),(c,e) in zip(pad,pad[1:]) for t in (0.,.25,.5,.75)]+[pad[-1]]
    for (a,b),(c,e) in zip(lijn,lijn[1:]):
        p.face([(a,b-.24,.03),(c,e-.24,.03),(c,e+.24,.03),(a,b+.24,.03)],'Stoep')
p.draw('Gravel • paden',0,0,0)
p = city_parts()
for x,d,a in ((-20.2,-11.1,0.),(-17.6,-9.9,0.),(-14.4,-10.3,0.),(14.9,-9.8,0.),(22.6,-9.1,0.),(4.2,-20.9,0.),(8.2,-21.1,0.),(-3.4,-28.4,.8)):
    q = Plot(p,x,d,0.,a)
    q.block(0,0,.13,.62,.16,.03,'Eik')
    q.block(0,.08,.23,.62,.03,.1,'Eik')
    for t in (-.24,.24):
        q.block(t,0,.06,.03,.14,.12,'Gietijzer')
p.draw('Banken',0,0,0)
p = city_parts()
for x,d,a,b,t in GAZON:
    binnen, buiten = ellips(x,d,a,b,turn=t), ellips(x,d,a+.09,b+.09,turn=t)
    for i in range(28):
        j = (i+1)%28
        p.face([(*buiten[i],0.),(*buiten[j],0.),(*buiten[j],.1),(*buiten[i],.1)],'Arduin')
        p.face([(*buiten[i],.1),(*buiten[j],.1),(*binnen[j],.1),(*binnen[i],.1)],'Arduin')
p.draw('Gazonranden',0,0,0)


def spoor(p, d):
    ribbon(p,[-34.,0.,34.],lambda x: d-.62,lambda x: d+.62,.03,'Ballast')
    for i in range(150):
        p.block((i-74.5)*.45,d,.045,.13,.56,.04,'Eik')
    for s in (-1,1):
        p.block(0,d+s*.165,.085,68.,.03,.04,'Staal grijs')


p = city_parts()
for d in (-39.5,-41.1,-45.,-46.6,-50.5,-52.1,-55.2,-56.8):
    spoor(p,d)
p.draw('Sporen',0,0,0)
PERRONS = ((-37.6,2.3),(-43.05,2.1),(-48.55,2.1))
p = city_parts()
for d,w in PERRONS:
    p.block(0,d,.12,60.,w,.24,'Perron')
    for s in (-1,1):
        p.block(0,d+s*(w/2-.1),.245,60.,.09,.02,'Wit')


def kap(p, x0, x1, d, w, z=1.12):
    """A platform canopy on slender columns, with a strip of glass along the ridge."""
    for x in stappen(x0+.5,x1-.5,1.7):
        p.vertical(x,d,.24,z,.035,'Brugblauw',.028,n=6)
        for s in (-1,1):
            p.tube((x,d,z-.24),(x,d+s*.42*w,z-.03),.018,'Brugblauw',n=4)
    c, l = (x0+x1)/2, x1-x0
    for s in (-1,1):
        e = [(x0,d+s*w/2,z-.02),(x1,d+s*w/2,z-.02),(x1,d+s*.2,z+.17),(x0,d+s*.2,z+.17)]
        p.face(e if s < 0 else e[::-1],'Zinkdak')
        p.block(c,d+s*w/2,z-.05,l+.04,.05,.1,'Wit')
        g_ = [(x0,d+s*.2,z+.17),(x1,d+s*.2,z+.17),(x1,d,z+.27),(x0,d,z+.27)]
        p.face(g_ if s < 0 else g_[::-1],'cool')
    for x in (x0,x1):
        p.block(x,d,z+.02,.05,w,.09,'Wit')


kap(p,-24.6,1.4,-37.5,1.7)
kap(p,-19.,-3.4,-43.05,1.5)
kap(p,5.4,19.,-43.05,1.5)
p.draw('Perrons',0,0,0)


def trein(p, x, d, n, soort, L=5.2):
    """A train of n cars, the first one on the right."""
    romp, band = ('NS geel','NS blauw') if soort == 'NS' else ('Arriva wit','Arriva blauw')
    for i in range(n):
        q = Plot(p,x-i*(L+.08),d,.1)
        profiel = [(-.27,.12),(.27,.12),(.29,.3),(.29,.62),(.22,.78),(-.22,.78),(-.29,.62),(-.29,.3)]
        def ring(u, k, e=0.):
            return [(u+e*(z > .5),v*k,z) for v,z in profiel]
        rings(q,[ring(-L/2,.74 if i == n-1 else 1.,.2 if i == n-1 else 0.),ring(-L/2+.5,1.),ring(L/2-.5,1.),
                 ring(L/2,.74 if i == 0 else 1.,-.2 if i == 0 else 0.)],romp)
        for s in (-1,1):
            for j in range(8):
                q.block(((j+.5)/8-.5)*(L-1.3),s*.293,.55,(L-1.3)/8-.06,.012,.2,'cool' if (i*3+j)%5 == 1 else 'Lichtraam')
            q.block(0,s*.294,.25,L-1.1,.012,.1,band)
            for u in (-.3*L,.3*L):
                q.block(u,s*.296,.42,.32,.016,.56,band)
        q.block(0,0,.83,.5*L,.34,.08,'Staal grijs')
        for u in (-.34*L,.34*L):
            q.block(u,0,.05,.9,.4,.12,'Lijn')


p = city_parts()
for x,d,n,soort in ((8.2,-41.1,3,'Arriva'),(24.6,-39.5,2,'Arriva'),(9.4,-46.6,4,'NS'),(-9.6,-50.5,3,'NS'),(14.8,-52.1,3,'Arriva'),(2.4,-56.8,4,'NS')):
    trein(p,x,d,n,soort)
p.draw('Treinen',0,0,0)


def boograam(f, u, y, z, w, h, n=10):
    """A round-headed window with stone tracery."""
    for k,e,m in ((w/2+.07,-.012,'Zandgeel'),(w/2,-.024,'honey')):
        f.face([(u-k,y+e,z),(u+k,y+e,z),*((u+k*cos(pi*i/n),y+e,z+h+k*sin(pi*i/n)) for i in range(n+1))],m)
    for i in range(1,4):
        f.block(u+(i/4-.5)*w,y-.035,z+h/2+.1,.035,.02,h+.2,'Zandgeel')
    f.block(u,y-.035,z+h,w,.02,.04,'Zandgeel')


def station():
    """The brick station of 1896, seen from the side of the platforms."""
    p, x0, d0 = city_parts(), -14.6, -34.
    for s in (-1,1):
        huis(p,x0+s*5.,d0,0.,6.,2.5,1.62,2,'Baksteen','Leien',0.,'schild',1.,assen=8,lijst='Zandgeel',kapellen=3,schouwen=2)
        huis(p,x0+s*9.2,d0,0.,2.6,3.3,2.1,3,'Baksteen','Leien',0.,'schild',1.6,assen=3,lijst='Zandgeel',schouwen=1)
        p.vertical(x0+s*9.2,d0,3.6,4.2,.02,'Goud',n=4)
    huis(p,x0,d0,0.,4.4,3.4,2.3,3,'Baksteen','Leien',0.,'schild',1.75,assen=6,lijst='Zandgeel',schouwen=2)
    q = Plot(p,x0,d0-1.74)
    q.block(0,0,1.5,2.3,.2,3.,'Baksteen')
    gevel(q,'trap',2.3,3.,1.,-.1,.2,'Baksteen','Zandgeel')
    boograam(q,0,-.1,1.25,1.5,.85)
    for s in (-1,1):
        lathe(q,s*1.28,0,[(0,.17),(3.3,.17),(3.34,.23),(3.44,.23),(4.05,.01)],'Baksteen',8,pi/8)
    for z in (.5,1.2,1.62):
        q.block(0,-.03,z,2.36,.2,.05,'Zandgeel')
        for s in (-1,1):
            p.block(x0+s*5.,d0-1.255,z,6.02,.04,.05,'Zandgeel')
    p.draw('Hoofdstation',0,0,0)


station()


def cel(q, u0, v0, u1, v1, gat, z, m, kant):
    """One bay of a deck around an oval hole."""
    cu, cv, ru, rv = gat
    hoeken = [atan2(v-cv,u-cu)%(2*pi) for u in (u0,u1) for v in (v0,v1)]
    a = sorted({*(2*pi*i/20 for i in range(20)),*hoeken})
    def zoom(t):
        c, s = cos(t), sin(t)
        k = min(((u1 if c > 0 else u0)-cu)/c if abs(c) > 1e-6 else 1e9,((v1 if s > 0 else v0)-cv)/s if abs(s) > 1e-6 else 1e9)
        return cu+k*c, cv+k*s
    for s,t in zip(a,a[1:]+a[:1]):
        b, c = (cu+ru*cos(s),cv+rv*sin(s)), (cu+ru*cos(t),cv+rv*sin(t))
        q.face([(*b,z),(*zoom(s),z),(*zoom(t),z),(*c,z)],m)
        q.face([(*b,z),(*c,z),(*c,z-.13),(*b,z-.13)],kant)


BALKON, HOOG = (-14.4,-25.2,11.6,6.6,.03), .62
GATEN = ((-3.9,1.5,1.05,.8),(-.2,1.75,1.2,.7),(3.7,1.45,1.05,.85),(-3.7,-1.7,1.2,.75),(.1,-1.5,.95,.85),(3.9,-1.7,1.15,.8))
p = city_parts()
q = Plot(p,*BALKON[:2],0.,BALKON[4])
W, B = BALKON[2:4]
for i,g_ in enumerate(GATEN):
    k, j = i%3, i < 3
    cel(q,(k/3-.5)*W,0. if j else -B/2,((k+1)/3-.5)*W,B/2 if j else 0.,g_,HOOG,'Lichtgrijs','Wit')
for s in (-1,1):
    q.block(0,s*(B/2-.02),HOOG-.06,W,.05,.14,'Wit')
    q.block(s*(W/2-.02),0,HOOG-.06,.05,B,.14,'Wit')
    q.block(0,s*(B/2-.06),HOOG+.2,W,.02,.02,'Staal grijs')
    for i in range(24):
        q.block(((i+.5)/24-.5)*W,s*(B/2-.06),HOOG+.1,.018,.018,.2,'Staal grijs')
for i in range(5):
    for v in (-2.9,0.,2.9):
        q.vertical((i-2)*2.55,v,0.,HOOG-.1,.05,'Staal licht',n=6)
# Ramps lead up from the square.
for u,v,w in ((W/2+1.3,.6,1.6),(-W/2-1.3,-.4,1.6)):
    t = 1 if u > 0 else -1
    e = [(u-t*1.3,v-w/2,HOOG),(u+t*1.3,v-w/2,.012),(u+t*1.3,v+w/2,.012),(u-t*1.3,v+w/2,HOOG)]
    q.face(e if t > 0 else e[::-1],'Lichtgrijs')
    k = [(u-t*1.3,v-w/2,0.),(u+t*1.3,v-w/2,.012),(u-t*1.3,v-w/2,HOOG)]
    q.face(k if t > 0 else k[::-1],'Wit')
p.draw('Stadsbalkon',0,0,0)
balkon = q


def peerd(x, d, turn):
    """Peerd van Ome Loeks: the innkeeper from the folk song holds back his white horse."""
    p, m = city_parts(), 'Wit'
    q = Plot(p,x,d,.07,turn,1.15)
    q.block(0,0,.12,1.5,.62,.24,'Arduin')
    q.block(0,0,.27,1.36,.5,.06,m)
    q.tube((-.34,0,.96),(.22,0,1.03),.16,m,.17,8)
    q.tube((.16,0,1.06),(.42,0,1.5),.13,m,.08,7)
    q.tube((.38,0,1.52),(.62,0,1.32),.08,m,.05,6)
    q.tube((-.42,0,1.04),(-.62,0,.6),.05,m,.02,5)
    for u,v,e in ((-.36,.08,-.05),(-.34,-.08,.06),(.22,.08,-.03),(.24,-.08,.12)):
        q.tube((u,v,.96),(u+e,v,.3),.062,m,.036,6)
    lathe(q,.62,-.18,[(.3,.07),(.62,.08),(.92,.12),(1.06,.05),(1.13,.07),(1.24,.03)],m,7)
    q.tube((.62,-.14,.98),(.56,-.02,1.32),.032,m,n=5)
    p.draw('Peerd van Ome Loeks',0,0,0)


peerd(5.9,-24.6,.12)


def fiets(p, x, d, a, z=.02, k=1.2, rijder=None):
    """A bicycle, with someone upright in the saddle if rijder names a coat."""
    q = Plot(p,x,d,z,a,k)
    m = rijder and '2f3a4c' or lot.choice(('2f3a4c','23262b','7a2f2b','3d6a72','c9c4b8','23262b','35506b'))
    for u in (-.088,.088):
        q.tube((u,-.006,.056),(u,.006,.056),.056,'Lijn',n=8)
    for a_,b_ in (((-.088,0,.056),(-.04,0,.15)),((-.04,0,.12),(.055,0,.14)),((-.02,0,.05),(.05,0,.13)),((.088,0,.056),(.055,0,.19)),
                  ((.05,-.045,.19),(.05,.045,.19))):
        q.tube(a_,b_,.008,m,n=3)
    if not rijder:
        q.block(-.045,0,.158,.05,.03,.016,'Lijn')
        return
    for s in (-1,1):
        q.tube((-.035,.018*s,.15),(.01+.015*s,.022*s,.04),.016,'2f3a4c',n=4)
        q.tube((-.02,.03*s,.25),(.05,.035*s,.185),.011,rijder,n=4)
    q.vertical(-.032,0,.14,.27,.034,rijder,.03,n=6)
    q.vertical(-.028,0,.27,.325,.02,'c98f68',.022,n=6)
    q.vertical(-.03,0,.305,.34,.026,lot.choice(('49342a','322a23','c9a279')),.016,n=6)


lot = Random(50)
SINGEL = (-24.6,-21.8,-14.9,-11.4,9.4,12.7,15.6,21.4,24.6)   # the trees along the north quay
p = city_parts()
for v in (-2.75,-.15,2.75):                       # hundreds of bicycles shelter under the deck
    for i in range(70):
        u = ((i+.5)/70-.5)*(W-.8)
        if lot.random() < .8 and (v > 2. or v < -2. or min(hypot((u-a)/b,(v-c)/e) for a,c,b,e in GATEN) < 1.35):
            fiets(p,*balkon.point(u,v)[:2],pi/2+lot.uniform(-.1,.1))
for x0,d0,n,t in ((2.8,-14.6,22,0.),(-6.4,-14.6,22,0.),(3.,-29.6,30,0.),(3.,-30.5,30,0.)):
    for i in range(n):
        if lot.random() < .86:
            fiets(p,x0+.16*i,d0,pi/2+lot.uniform(-.1,.1))
# A long bicycle shed with stonecrop on its roof.
p.block(3.8,-34.,1.04,11.4,1.9,.1,'Wit')
p.block(3.8,-34.,1.1,11.2,1.7,.05,'Haag')
for i in range(8):
    for t in (-.8,.8):
        p.vertical(-1.6+1.54*i,-34.+t,0.,1.,.03,'Staal grijs',n=5)
for t in (-.42,.42):
    for i in range(66):
        if lot.random() < .84:
            fiets(p,-1.5+.163*i,-34.+t,pi/2+lot.uniform(-.1,.1))
p.draw('Fietsenstalling',0,0,0)


def bus(p, x, d, a, kleur, L=2.7):
    q = Plot(p,x,d,.02,a)
    profiel = [(-.27,.08),(.27,.08),(.275,.5),(.22,.62),(-.22,.62),(-.275,.5)]
    rings(q,[[(u,v*k,z) for v,z in profiel] for u,k in ((-L/2,.94),(-L/2+.08,1.),(L/2-.1,1.),(L/2,.9))],'Arriva wit')
    for s in (-1,1):
        q.block(-.02,s*.276,.41,L-.3,.012,.2,'Lichtraam')
        q.block(-.02,s*.276,.2,L-.24,.012,.14,kleur)
        for u in (-.32*L,.3*L):
            q.block(u,s*.262,.07,.2,.05,.16,'Lijn')
        q.block(s*(L/2),0,.4,.02,.42,.24,'cool')
    q.block(0,0,.65,.62*L,.36,.07,'Lichtgrijs')


def auto(p, x, d, a, kleur):
    q = Plot(p,x,d,.02,a)
    def bak(rows, m):
        rings(q,[[(o+c*l,e*w,z) for c,e in ((-1,-.8),(-.92,-1),(.9,-1),(1,-.75),(1,.75),(.9,1),(-.92,1),(-1,.8))] for o,l,w,z in rows],m)
    bak([(0,.44,.18,.05),(0,.45,.185,.12),(-.01,.42,.175,.18)],kleur)
    bak([(-.05,.31,.16,.18),(-.07,.21,.135,.29)],'cool')
    q.block(-.07,0,.297,.41,.26,.016,kleur)
    for s in (-1,1):
        for u in (-.28,.28):
            q.block(u,.17*s,.055,.16,.045,.11,'Lijn')


# Bus stops on the east side of the square.
p = city_parts()
for d in (-27.2,-29.3,-31.4):
    p.block(16.4,d,.05,13.,.62,.1,'Stoep')
    for i in range(4):
        x = 11.4+3.3*i
        p.block(x,d,.98,2.1,.52,.05,'Wit')
        p.block(x,d,1.01,1.9,.4,.03,'Zinkdak')
        for s in (-1,1):
            p.vertical(x+s*.9,d+.1,.1,.96,.025,'Staal grijs',n=5)
        p.block(x-.3,d+.12,.26,.9,.14,.03,'Eik')
        p.block(x+.86,d+.02,.5,.04,.34,.5,'honey')
p.draw('Bushaltes',0,0,0)
p = city_parts()
for x,d,a,m in ((12.6,-28.25,0.,'5a9e4b'),(17.4,-28.25,0.,'3f7fc0'),(14.2,-30.35,0.,'d9552f'),(19.4,-30.35,0.,'3f7fc0'),(15.,-26.1,0.,'e39a2c'),
                (-6.2,weg(-6.2)-.62,0.,'3f7fc0'),(9.4,weg(9.4)+.62,pi,'5a9e4b')):
    bus(p,x,d,a,m)
for x,s,m in ((-15.4,-1,'b23a33'),(-19.7,1,'2d3f59'),(-23.2,-1,'e9e6df'),(4.4,-1,'8b9198'),(14.6,-1,'e9e6df'),(17.2,1,'4c6b58'),(21.8,-1,'d9b23c'),(24.4,1,'3b3d42')):
    auto(p,x,weg(x)+.62*s,0. if s < 0 else pi,m)
for x in stappen(-26.,26.,1.02):
    X, D, t = langs(noord,x,.92)
    if not (A0-1.6 < x < A1+1.6 or abs(x-HX+.3) < 2.1 or -8.6 < x < 7.6 or min(abs(x-b) for b in SINGEL) < .45) and lot.random() < .62:
        auto(p,X,D+.12,t+(pi if lot.random() < .5 else 0.),lot.choice(('b23a33','2d3f59','8b9198','e9e6df','3b3d42','4c6b58','c9ccce')))
bus(p,*here.point(-1.4,-.36)[:2],-pi/2+.06,'5a9e4b')
p.vs = [(x,d,z+here_dek(-1.4)*(HX-1.6 < x < HX+1.6 and zuid(HX)+.2 < d < noord(HX)-.2)) for x,d,z in p.vs]
auto(p,HX+.65,-9.4,pi/2,'b23a33')
auto(p,HX+.65,-12.2,pi/2,'e9e6df')
auto(p,HX-.05,-11.,-pi/2,'2d3f59')
p.draw('Verkeer',0,0,0)


group('14  •  Singelhuizen')
OPEN = ((-6.5,-4.),(HX-2.3,HX+.9),(A0-.9,A1+.9))     # two streets into the old town, and the harbour canal
DOORKIJK = ((-7.9,-3.6),(3.1,5.7))                # low gardens let the Aa church and the Martini tower through


def vrij(*gaten):
    return lambda a, b: any(a < q and b > p for p,q in gaten)


rij('Singelhuizen • eerste rij',7,-31.,31.,lambda x: noord(x)+2.4,w=(1.4,2.7),h=(1.3,1.9),skip=vrij(*OPEN),
    stijlen=('trap','klok','hals','lijst','schild','mansarde','tuit','lijst'))
rij('Singelhuizen • tweede rij',12,-31.,31.,lambda x: noord(x)+8.7,w=(1.25,1.9),l=(2.8,3.4),h=(1.05,1.5),skip=vrij(*OPEN,*DOORKIJK),
    stijlen=('trap','trap','klok','hals','tuit','lijst'),fijn=1,winkel=True)


group('15  •  Binnenstad en Ommeland')
lens = bd.Lens()
grond = lens.recede(16.,0.,178.,.4065)
town = bd.City('Binnenstad',1040,near=16.,far=72.,top=.44,level=0.,turn=.24,shrink=.42,start=6.,storey=.54,pitch=.4,street=.52,
               cell=(8.4,7.),haze=(.03,.2))
town.lamp_radius = .031
polder = bd.plain('Ommeland',1469,near=30.,far=178.,top=.4065,turn=.5,shrink=.3,cell=(3.6,10.),haze=(.04,.28),fill=False)
town.base, polder.base = lambda d: grond(d)-.03, lambda d: grond(d)-.06
polder.street, polder.warp = .17, .06


def martinitoren():
    """97 m of Bentheim sandstone: three square stages, an octagon and an open crown. In tens of metres."""
    b, m, licht = city_parts(), 'Bentheimer', 'Bentheimer licht'
    for z0,z1,w,nis,breed,pijler in ((0.,2.1,1.5,(0.,),.42,.26),(2.1,3.9,1.42,(-.2,.2),.26,.2),(3.95,5.45,1.16,(-.2,.2),.24,.16)):
        b.block(0,0,(z0+z1)/2,w,w,z1-z0,m)
        for i in (-1,1):
            for j in (-1,1):
                b.block(i*w/2,j*w/2,(z0+z1)/2,pijler,pijler,z1-z0,licht)
        for k in (0,1,3):
            t = Plot(b,0,0,0,k*pi/2)
            for u in nis:
                galm(t,u*w,-w/2,z0+.14*(z1-z0),breed*w,.76*(z1-z0),'reveal',licht,1)
        b.block(0,0,z1,w+.3,w+.3,.1,licht)
        for i in range(6):
            for s in (-1,1):
                b.block((i/5-.5)*(w+.22),s*(w+.22)/2,z1+.14,.07,.07,.2,licht)
                b.block(s*(w+.22)/2,(i/5-.5)*(w+.22),z1+.14,.07,.07,.2,licht)
    lathe(b,0,0,[(5.45,.56),(6.85,.54),(6.9,.68),(7.,.68)],m,8,pi/8)
    for k in range(8):
        t = Plot(b,0,0,0,k*pi/4)
        galm(t,0,-.52,5.7,.24,1.,'reveal',licht)
        t.block(0,-.62,7.08,.4,.05,.16,licht)
    lathe(b,0,0,[(6.95,.24),(7.9,.24)],'reveal',8,pi/8)
    for k in range(8):
        a = k*pi/4+pi/8
        b.vertical(.42*cos(a),.42*sin(a),6.95,7.9,.075,licht,n=5)
    lathe(b,0,0,[(7.86,.54),(7.98,.54),(8.12,.4),(8.4,.22),(8.62,.17)],'Leien',8,pi/8)
    for k in range(6):
        b.vertical(.12*cos(k*pi/3),.12*sin(k*pi/3),8.6,8.95,.03,licht,n=4)
    lathe(b,0,0,[(8.92,.17),(9.06,.2),(9.2,.1),(9.62,.012)],'Leien',8)
    # A horse turns with the wind.
    b.block(0,0,9.72,.26,.03,.09,'Goud')
    b.block(.13,0,9.8,.07,.03,.14,'Goud')
    b.vs = [(1.2*x,1.2*y,z) for x,y,z in b.vs]
    return b


def kerkschip(b, u, v, w, l, h, rise, m, dak='Leien', ramen=5, turn=0.):
    """A nave along u with pointed windows and buttresses on the side that shows."""
    q = Plot(b,u,v,0.,turn)
    q.block(0,0,h/2,l,w,h,m)
    zadel(q,0,0,w,l,h,rise,dak,m,.05,pi/2)
    for i in range(ramen):
        galm(q,((i+.5)/ramen-.5)*l,-w/2,.22*h,.5*l/ramen,.68*h,'cool','Bentheimer licht',1)
    for i in range(ramen+1):
        q.block((i/ramen-.5)*l,-w/2-.07,.42*h,.12,.18,.84*h,m)
    return q


def martinikerk():
    b = city_parts()
    kerkschip(b,0,0,2.7,4.4,1.7,1.25,'Baksteen',ramen=5)
    kerkschip(b,3.2,0,1.9,2.2,2.2,1.05,'Baksteen',ramen=3)
    lathe(b,4.3,0,[(0,.98),(2.2,.98),(2.24,1.04),(3.2,.02)],'Leien',8,pi/8)
    lathe(b,2.1,0,[(2.7,.16),(3.5,.16),(3.55,.22),(4.2,.01)],'Leien',8)
    return b


def aakerk():
    """The yellow tower of 1718 in front of a tall brick basilica. In tens of metres."""
    b, m, licht = city_parts(), 'Oker geel', 'Oker licht'
    b.block(0,0,1.9,1.2,1.2,3.8,m)
    for z,w in ((1.25,1.32),(2.5,1.32),(3.8,1.42)):
        b.block(0,0,z,w,w,.09,licht)
    for i in (-1,1):
        for j in (-1,1):
            b.block(i*.56,j*.56,1.9,.16,.16,3.8,licht)
    for k in (0,1,3):
        t = Plot(b,0,0,0,k*pi/2)
        galm(t,0,-.6,.1,.44,.95,'Eik',licht)
        for z,h in ((1.5,.78),(2.7,.86)):
            for u in (-.22,.22):
                galm(t,u,-.6,z,.2,h,'reveal',licht)
    for z0,z1,r in ((3.84,4.95,.5),(5.45,6.1,.26)):
        lathe(b,0,0,[(z0,r),(z1,r),(z1+.02,r+.12),(z1+.12,r+.12)],m,8,pi/8)
        for k in range(8):
            galm(Plot(b,0,0,0,k*pi/4),0,-.95*r,z0+.14,.4*r,.78*(z1-z0),'reveal',licht)
    lathe(b,0,0,[(5.07,.6),(5.2,.52),(5.32,.36),(5.45,.3)],'Leien',8,pi/8)
    lathe(b,0,0,[(6.22,.36),(6.36,.36),(6.52,.2),(6.62,.1),(6.76,.14),(6.86,.08),(7.4,.01)],'Leien',8,pi/8)
    b.block(0,0,7.5,.3,.04,.1,'Goud')
    kerkschip(b,2.3,0,1.5,3.4,2.1,1.1,'Baksteen',ramen=5)
    kerkschip(b,2.3,-1.,.7,3.,1.1,.3,'Baksteen',ramen=5)
    q = Plot(b,3.2,0,0,pi/2)
    kerkschip(q,0,0,1.4,3.6,2.1,1.05,'Baksteen',ramen=3)
    galm(b,3.2,-1.8,.4,.62,1.5,'cool','Bentheimer licht',2)
    lathe(b,4.4,0,[(0,.75),(2.1,.75),(2.14,.8),(3.1,.02)],'Leien',8,pi/8)
    return b


def forum():
    """45 m of cream stone, folded and cut open by a glass front. In tens of metres."""
    b, m = city_parts(), 'Dolomiet'
    links = [(-2.1,0.),(-.5,0.),(-.62,4.5),(-1.35,4.5),(-2.35,2.7)]
    rechts = [(.62,0.),(2.05,0.),(2.4,1.9),(1.75,4.5),(.5,4.5)]
    for pts in (links,rechts):
        polygon(b,pts,-1.6,3.2,m)
    b.block(0,.1,2.2,1.35,2.9,4.4,'smoke')
    for i in range(9):
        b.block(0,-1.36,.25+.5*i,1.28,.03,.3,'honey' if i in (1,2,4,7) else 'cool')
        b.block(0,-1.37,.02+.5*i,1.3,.05,.06,m)
    for a,z in ((-.3,1.),(.3,2.),(-.3,3.)):
        b.tube((a,-1.42,z),(-a,-1.42,z+.95),.05,'Staal licht',n=4)
    for pts in (((-1.75,.8),(-1.1,.7),(-1.05,1.05),(-1.8,1.15)),((1.,2.6),(1.9,2.7),(1.75,3.1),(1.02,3.)),((-1.4,3.),(-.9,3.),(-.9,3.4),(-1.2,3.4))):
        b.face([(u,-1.612,z) for u,z in pts],'honey')
    return b


def academie():
    """The university: brick and pale stone, a stepped middle and a slim spire."""
    b, m, licht = city_parts(), 'Baksteen', 'Zandgeel'
    b.block(0,0,.95,5.2,1.6,1.9,m)
    schilddak(b,5.2,1.6,1.9,.9,'Leien')
    for u in (-2.2,2.2,0.):
        w = 1.5 if u == 0 else 1.
        b.block(u,-.85,1.15,w,.2,2.3,m)
        gevel(Plot(b,u,0.),'trap',w,2.3,.8,-.96,.2,m,licht)
    for z in (.62,1.25,1.9):
        b.block(0,-.82,z,5.24,.05,.07,licht)
    for i in range(12):
        for j in range(3):
            raam(b,(i-5.5)*.42,-.96 if abs((i-5.5)*.42) < .75 else -.8,.2+.62*j,.2,.4,licht)
    b.block(.9,.3,2.2,.62,.62,4.4,m)
    for z in (2.9,3.6,4.4):
        b.block(.9,.3,z,.74,.74,.08,licht)
    for k in (0,1,3):
        galm(Plot(b,.9,.3,0,k*pi/2),0,-.31,3.66,.24,.6,'reveal',licht)
    lathe(b,.9,.3,[(4.44,.34),(5.,.34),(5.05,.42),(5.4,.24),(5.7,.12),(6.7,.01)],'Leien',8,pi/8)
    return b


def nieuwekerk():
    """A square church of 1660 with a tall roof and a small turret in the middle."""
    b = city_parts()
    b.block(0,0,.7,2.4,1.1,1.4,'Baksteen')
    b.block(0,0,.7,1.1,2.4,1.4,'Baksteen')
    for turn in (0.,pi/2):
        zadel(b,0,0,1.1,2.4,1.4,.8,'Leien','Baksteen',.05,turn)
    lathe(b,0,0,[(1.9,.34),(2.6,.34),(2.64,.42),(2.95,.2),(3.1,.2),(3.6,.01)],'Leien',8,pi/8)
    return b


def zet(name, u, d, parts, turn=.1, **look):
    """Stand a landmark of the town at depth d, u metres from the middle of the frame."""
    look.setdefault('haze',.7*town.air(d))
    return town.put(parts,u/lens.scale(d,town.base(d)),d,turn,name=name,**look)


# The old town lies on the northern tip of a ridge of sand, the Hondsrug.
town.hill(4.9/lens.scale(47.,town.base(47.)),47.,8.,.75,7.)
zet('Der Aa-kerk',-6.3,33.,aakerk(),.1,scale=.74,flood=.34,haze=.03)
zet('Martinitoren',4.2,46.,martinitoren(),.1,scale=.535,flood=.42,haze=.06)
zet('Martinikerk',5.5,46.4,martinikerk(),.1,scale=.6,flood=.2,haze=.08)
zet('Forum',7.75,45.,forum(),.14,scale=.66,flood=.12,haze=.05)
zet('Academiegebouw',-3.1,48.,academie(),.14,scale=.56,flood=.26,haze=.09)
zet('Nieuwe Kerk',-9.6,50.,nieuwekerk(),.2,scale=.7,flood=.2,haze=.12)
zet('Sint-Jozefkathedraal',18.4,38.,bd.church(3.6,1,wall='redbrick',trim='stone',roof='slate',cap='slate',head='needle'),.2,flood=.3,haze=.08)
for u,d,h,w,l in ((13.4,49.,1.9,2.3,1.),(15.,51.,1.5,2.,.9),(16.2,47.,2.1,1.3,1.),(12.,52.,1.3,1.8,.8)):
    zet('UMCG',u,d,bd.skyscraper(h,w,l,style='ribbon',tone='e6e2d8',podium=False),.15)

town.river([(-17.5,17.),(-17.2,24.),(-15.6,34.),(-14.6,46.),(-14.9,60.),(-15.4,76.)],2.3,drop=.55)
town.avenue([(-5.4,12.),(-4.6,24.),(-3.6,40.),(-3.2,56.)],1.35,trees=False)
town.avenue([(HX-1.1,17.),(16.6,28.),(14.4,42.),(12.9,56.)],1.6,trees=False)
town.avenue([(10.9,20.),(10.4,32.),(9.4,44.),(9.2,56.)],1.,trees=False)
# The Boterdiep leaves the city due north and crosses the Van Starkenborgh canal.
boterdiep = [(3.4,54.),(3.5,70.),(4.1,90.),(5.4,120.),(8.4,178.)]
reitdiep = [(-9.6,54.),(-10.4,76.),(-9.2,94.),(-12.6,118.),(-11.,142.),(-14.6,178.)]
starkenborgh = [(-46.,75.),(-24.,79.),(-6.,82.),(4.,83.),(20.,81.),(48.,75.)]


def rand(x):
    """Where the town stops and the clay starts."""
    return 56.5+2.4*sin(.14*x+1.)+1.6*sin(.39*x)


r = Random(1614)


def wijk(x, d):
    if d > rand(x)-9.:
        return r.choice(('villas','villas','park','quarter'))
    if d < 40.:
        return r.choice(('old','old','old','quarter','old','park' if d > 26. else 'old'))
    return r.choice(('old','quarter','quarter','old','villas','park'))


def ommuurd(x, d):
    achter = 9.2 if any(p < x < q for p,q in DOORKIJK) else 13.4
    return d < rand(x) and d > noord(x)+achter and not (A0-1. < x < A1+1. and d < 18.)


town.fill(wijk,where=ommuurd,apron=.5,walls=('ae6048','c98a6a','8f4f3d','eae0cf','d9b98c','b87258','d8d2c6'),
          roofs=('b0593f','8f4938','565a64','bf6c4c','6b5a58','4c515c'),old=('gabled','gabled','gable'),roof=('gable','gable','hip','flat'),
          trees=('49683a','688444','3a5936','7f9550'),floors=(3,3,4),rise=.55,lit=.34,lamps=5,paving='a2918a',leafy=1.1)
town.stats()

gras, nat = bd._matter('7f9f4e',polder.haze,polder.sky), bd._wet(polder.haze,polder.sky)
for lijn,breed in ((boterdiep,1.1),(reitdiep,.9),(starkenborgh,1.7)):
    vaart = bd._walk(lijn,1.)
    for low,high,rise,m in ((-breed-.7,-breed+.05,.1,gras),(breed-.05,breed+.7,.1,gras),(-breed,breed,.07,nat)):
        polder._strip(vaart,low,high,rise,m)
    for x,d,u,v in vaart[::2]:
        polder.reserve(x,d,2.4,2*breed+1.4,atan2(v,u))


def wierdekerk(h):
    """A brick village church with a saddleback tower."""
    b, w = city_parts(), .34*h
    b.block(0,0,.36*h,w,w,.72*h,'Baksteen')
    zadel(b,0,0,w,w,.72*h,.28*h,'Pannen donker','Baksteen',.02)
    for z in (.42,.54):
        for u in (-.2,.2):
            b.block(u*w,-w/2-.01,z*h,.16*w,.03,.09*h,'reveal')
    b.block(w/2+.5*h,0,.17*h,h,.44*h,.34*h,'Baksteen licht')
    zadel(b,w/2+.5*h,0,.44*h,h,.34*h,.26*h,'Pannen',None,.02,pi/2)
    return b


def verte(name, u, top, parts, haze=.34, turn=.2, **look):
    """Paint a thing on the plain, u metres from the middle of the frame."""
    x, d = polder.spot(u,top)
    bd.put(parts,name,x,d,polder.ground(x,d)-.05,turn,haze=haze,paint=True,**look)


kerken = ((-16.2,.4205,1.15),(-8.6,.4165,1.05),(-3.9,.4205,1.1),(11.2,.4175,1.15),(18.8,.4215,1.2),(7.,.413,.95),(-12.4,.4125,.95),(2.6,.4125,.9))
wierde = Random(9)
for u,top,h in kerken:
    x, d = polder.spot(u,top)
    polder.hill(x,d,2.6,.5)
    polder.reserve(x+.4,d,2.8,2.2)
    for i in range(9):
        a = i*.7+.3
        polder.tree(x+1.5*cos(a)+.3,d+1.3*sin(a),wierde.uniform(.2,.36))
for u,top,h in kerken:
    verte('Wierde • kerk',u,top,wierdekerk(h),.24,flood=.2)
polder.tree = lambda x,d,r_,z=None: d > rand(x)+.6 and bd.City.tree(polder,x,d,r_,z)
polder.fill(kinds=lambda x,d: r.choices(('field','copse','villas'),(.9,.05,.05))[0] if d > rand(x)+3. else 'field',where=lambda x,d: d > rand(x)-11.,paving='b4cbd6',glow=0.,
            lamps=0,leafy=.3,crops=('86a83f','76983a','9fb54a','678a34','b3bd58','8dae4c'),walls=('b4694c','e8dfd0','c98362'),
            roofs=('b0573f','7a5248','565a70'),trees=('49683a','5f7c40','3a5936'))
polder.stats()
bd.water('Waddenzee',near=172.,far=214.,level=grond(172.)-.12,top=.4005,haze=(.1,.34),glitter=1.5)
for name,profiel in (('Rottumerplaat',[(-9.8,-.4),(-9.2,.02),(-7.6,.08),(-5.6,.06),(-4.8,.01),(-4.3,-.4)]),
                     ('Rottumeroog',[(-3.6,-.4),(-3.1,.02),(-2.4,.07),(-1.4,.05),(-.8,-.4)]),
                     ('Schiermonnikoog',[(-30.,.05),(-24.,.07),(-20.,.12),(-16.5,.08),(-14.8,.02),(-14.,-.4)])):
    bd.hills(name,profiel,d=212.,foot=.4009,haze=.3,woods=('6f8258','b9ab84'),seed=len(name),canopy=.04,skirt=0)
for u,a in ((12.4,.2),(13.4,.8),(14.4,1.4),(15.4,.5),(16.4,1.1),(17.4,.3),(18.4,1.6),(-19.6,.4),(-18.7,1.),(-20.6,1.5)):
    verte('Windpark',u,.4085,bd.turbine(3.1,angle=a,tone='e4e4e0'),.16)



group('16  •  Woonschepen')
def pot(q, u, v, z, k=1.):
    """A flower pot with a round shrub."""
    lathe(q,u,v,[(z,.05*k),(z+.1*k,.065*k)],'Pannen donker',6)
    lathe(q,u,v,[(z+.08*k,.05*k),(z+.16*k,.1*k),(z+.25*k,.07*k),(z+.3*k,.01)],lot.choice(('Haag','7f9d50','c9566a','5f8f4a')),6)


def parasol(p, x, d, z=0., s=.42, h=.78, m='Zeil'):
    p.vertical(x,d,z,z+h,.016,'Gietijzer',n=4)
    lathe(p,x,d,[(z+h-.17,s),(z+h-.13,s),(z+h,.03)],m,8,pi/8,caps=False)


def tafel(p, x, d, z, a):
    q = Plot(p,x,d,z,a)
    q.vertical(0,0,0,.17,.02,'Gietijzer',n=4)
    q.vertical(0,0,.16,.18,.12,'Wit',n=8)
    for s in (-1,1):
        q.block(s*.23,0,.1,.11,.11,.02,'Eik')
        q.block(s*.28,0,.17,.02,.11,.14,'Eik')


def woonark(p, x, d, a, L, kleur, puntdak=False):
    """A floating house on a concrete hull, with a deck full of pots."""
    q = Plot(p,x,d,water_level,a)
    q.block(0,0,.1,L,1.1,.42,'Beton')
    q.block(0,0,.33,L+.08,1.2,.04,'Eik')
    u0, l = -.07*L, .78*L
    q.block(u0,.06,.66,l,.84,.64,kleur)
    if puntdak:
        zadel(q,u0,.06,.84,l,.98,.34,'Pannen zwart',kleur,.07,pi/2)
    else:
        q.block(u0,.06,1.,l+.18,1.02,.06,'Wit')
        q.block(u0+.2*l,.1,1.07,.5,.3,.1,'cool')
    n = max(3,round(l/.52))
    for i in range(n):
        if i == n//2:
            q.face([(u0+((i+.5)/n-.5)*l+c*.13,-.372,z) for c,z in ((-1,.36),(1,.36),(1,.9),(-1,.9))],'2f4a3c')
        else:
            raam(q,u0+((i+.5)/n-.5)*l,-.36,.5,.32,.32,'Wit')
    raam(Plot(q,u0,.06,0.,pi/2),0,-l/2,.5,.4,.32,'Wit')
    for i in range(4):
        pot(q,.36*L+.07*L*(i%2),-.44+.27*i,.35)
    tafel(q,.42*L,-.1,.35,.4)


def tjalk(p, x, d, a, L, romp, dek='Scheepsgroen', mast=2.7):
    """A flat-bottomed sailing barge with leeboards, now somebody's home."""
    q = Plot(p,x,d,water_level,a)
    vorm = [(-.5,.26),(-.47,.62),(-.38,.92),(-.1,1.),(.2,1.),(.38,.9),(.47,.6),(.5,.26)]

    def ring(k, z):
        zij = [(u*L*(1-.05*(1-k)),.13*L*w*k,z+.5*u*u) for u,w in vorm]
        return [(u,-w,z) for u,w,z in zij]+[(u,w,z) for u,w,z in zij[::-1]]
    rings(q,[ring(.82,-.14),ring(.98,.1),ring(1.,.26)],romp,False)
    rings(q,[ring(1.,.26),ring(1.05,.29),ring(1.05,.35),ring(.95,.35)],'Mosterd',False)
    q.face(ring(.95,.31),'Eik')
    q.block(-.25*L,0,.56,.28*L,.19*L,.4,'Wit')
    q.block(-.25*L,0,.78,.31*L,.21*L,.05,dek)
    for i in range(3):
        raam(q,-.25*L+(i-1)*.085*L,-.095*L,.5,.05*L,.17,'Eik')
    for i in range(4):
        q.block(.02*L+.075*L*i,0,.47,.07*L,.18*L,.2,dek)
    if mast:
        q.vertical(.32*L,0,.3,mast,.034,'Eik',.018,n=6)
        q.tube((.3*L,0,.86),(-.3*L,0,1.06),.02,'Eik',n=4)
        q.tube((.27*L,0,.95),(-.26*L,0,1.14),.055,'Zeil',.04,n=6)
        for u,v in ((.5*L,0),(.1*L,.13*L),(.1*L,-.13*L)):
            q.tube((.32*L,0,mast-.1),(u,v,.42),.006,'Lijn',n=3)
    for s in (-1,1):
        q.face([(.04*L+.075*L*cos(t),s*.142*L,.22+.17*sin(t)) for t in ((-s*2*pi*i/12) for i in range(12))],'Eik')
    pot(q,-.05*L,-.06*L,.32,.8)


def rondvaart(p, x, d, a, L=3.8):
    """A low tour boat under a glass roof."""
    q = Plot(p,x,d,water_level,a)
    vorm = [(-.5,.8),(-.42,1.),(.2,1.),(.38,.78),(.47,.42),(.5,.08)]

    def ring(k, z, m=1.):
        return [(u*L*m,-.125*L*w*k,z) for u,w in vorm]+[(u*L*m,.125*L*w*k,z) for u,w in vorm[::-1]]
    rings(q,[ring(.8,-.12),ring(.98,.08),ring(1.,.22)],'Scheepsblauw',False)
    rings(q,[ring(1.,.22),ring(1.04,.24),ring(1.04,.29),ring(.9,.29)],'Wit')
    rings(q,[ring(.86,.28,.8),ring(.84,.48,.78),ring(.6,.6,.72)],'Kajuit')
    rings(q,[ring(.62,.6,.74),ring(.6,.64,.72)],'Brugblauw')
    q.block(-.102*L,0,.644,.485*L,.423,.024,'cool')
    for i in range(8):
        u = (-.333+.066*i)*L
        q.block(u,0,.671,.022,.476,.034,'Wit')
        for s in (-1,1):
            q.tube((u,s*.11*L,.28),(u,s*.109*L,.465),.022,'Eik',n=4)
            q.tube((u,s*.109*L,.465),(u,s*.078*L,.612),.022,'Eik',n=4)
            if i%3 == 0:
                q.vertical(u,s*.132*L,.046,.285,.047,'Robijn',.054,n=6)
    q.vertical(.29*L,0,.492,.795,.018,'Gietijzer',n=6)
    q.vertical(.29*L,0,.772,.849,.041,'Torenrand',n=6)


p = city_parts()
for x,L,m,soort in ((-22.4,4.4,'Scheepsrood',0),(-13.4,4.3,'Lijn',2),(10.7,3.5,'Scheepsblauw',1),(14.6,3.7,'Lijn',2),(22.4,4.2,'Mosterd',0)):
    X, D, t = langs(noord,x,-.86)
    tjalk(p,X,D,t+(pi if x < 0 else 0.),L,m) if soort == 2 else woonark(p,X,D,t,L,m,soort == 1)
for x,L,m,soort in ((-22.8,4.2,'Wit',0),(-18.2,4.5,'Scheepsrood',2),(14.7,3.3,'Zeegroen',1),(22.6,4.2,'Lijn',2)):
    X, D, t = langs(zuid,x,.92)
    tjalk(p,X,D,t,L,m,'Scheepsrood' if m == 'Lijn' else 'Scheepsgroen') if soort == 2 else woonark(p,X,D,t,L,m,soort == 1)
for d,m in ((9.6,'Scheepsgroen'),(14.2,'Lijn')):
    tjalk(p,A0+.75,d,pi/2,3.6,m,'Scheepsrood',2.3)
rondvaart(p,-6.6,-8.3,.05)
p.draw('Woonschepen',0,0,0)


def kano(p, x, d, a, kleur):
    q = Plot(p,x,d,water_level,a)
    vorm = [(-.5,.05),(-.3,.7),(0.,1.),(.3,.7),(.5,.05)]
    for k,z,K,Z,m in ((.6,0.,1.,.09,kleur),(1.,.09,.7,.05,'Eik')):
        rings(q,[[(u,-.11*w*e,h) for u,w in vorm]+[(u,.11*w*e,h) for u,w in vorm[::-1]] for e,h in ((k,z),(K,Z))],m,m == 'Eik')
    for u in (-.16,.14):
        q.vertical(u,0,.06,.22,.034,lot.choice(('c9503f','3f6a8f','e2ad55')),.042,n=6)
        q.vertical(u,0,.23,.29,.03,'c98f68',.02,n=6)
        q.tube((u+.08,-.2,.08),(u+.02,.2,.27),.008,'Eik',n=3)


p = city_parts()
for x,d,a,m in ((5.4,-10.6,.35,'c9503f'),(6.7,-9.9,.5,'e39a2c'),(-10.4,-4.2,-.4,'3f8f6a'),(12.4,-1.9,.2,'c9503f'),(-15.4,-.6,.1,'e39a2c')):
    kano(p,x,d,a,m)
p.draw('Kano’s',0,0,0)


group('17  •  Linden, berken en kastanjes')
crowns = Batch([foliage('Blad '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f')])
twigs, wood = city_parts(), Random(5150)
linde, wilg, kastanje, berk = (1,2,3,4), (5,6,7,8), (0,1,10,3), (10,3,4,7)


def twijg(p, w, h, tint, n, leaf=1.):
    """Leaves around the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*w*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*w*leaf*wood.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wood.choice(tint[1:] if u > .15 else tint[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            e = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*w*leaf
            s = (e-q).cross(up).normalized()*w*leaf*wood.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*w*leaf
            crowns.face([q,m-s,e,m+s],wood.choice(tint[1:] if u > -.1 else tint[:2]))


def boom(x, d, h, spread=1., tint=linde, takken=24, n=12, leaf=.8, z=0.):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Berkenbast' if tint is berk else 'Bark',.015*h,6)
    for j in range(takken):
        t, a = (j+.5)/takken, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/takken)**.36
        twijg(xyz(*c),k*spread,k,tint,n,leaf)
    span.finish()


def treurwilg(x, d, h, lean=0., z=0.):
    """A weeping willow. The strands hang almost to the water."""
    span = TreeSpan(x,d,z,crowns,twigs)
    X, D = x+lean*h*.5, d-.06*h
    twigs.tube((x,d,z-.05),(X,D,z+.5*h),.04*h,'Bark',.024*h,6)
    for j in range(18):
        a, w = 2.4*j, h*.32*sqrt((j+.5)/18)
        c = X+w*cos(a), D+w*sin(a), z+h*(.9-.9*(w/h)**1.6)
        twigs.tube((X,D,z+.48*h),c,.014*h,'Bark',.005*h,4)
        twijg(xyz(*c),.13*h,.1*h,wilg,8)
    for j in range(96):
        a, w = 2.4*j+wood.uniform(-.2,.2), h*wood.uniform(.16,.46)
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.93-1.05*(w/h)**1.6))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tint = wood.choice(wilg)
        for i in range(wood.randint(7,12)):
            e = q-up*.056*h+out*wood.uniform(-.006,.012)*h+side*wood.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.024*h-up*.03*h
                crowns.face([q,q.lerp(t,.5)-out*.008*h-side*.004*h,t,q.lerp(t,.5)+out*.008*h+side*.004*h],
                            tint if i%3 else wood.choice(wilg))
            q = e
    span.finish()


def bos():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


for x in SINGEL:
    boom(*langs(noord,x,.72)[:2],wood.uniform(2.,2.4),.95)
bos()
for x,d,h in ((-7.3,13.2,1.5),(-6.9,15.4,1.6),(-4.,14.6,1.4),(3.5,13.4,1.5),(5.2,14.2,1.4),(4.3,16.,1.5),(-19.7,13.4,2.),(-14.9,14.4,1.9),(-19.7,10.4,2.),
              (-19.8,16.4,1.9),(HX-2.35,8.4,1.8),(HX-2.5,11.4,1.7),(HX-2.6,14.6,1.7),(HX+.6,11.6,1.7),(HX+.4,14.8,1.7)):
    boom(x,d,h,1.,wood.choice((linde,kastanje)),16,9)
bos()
for x,d,h in ((-21.,-13.2,3.7),(-22.6,-8.6,3.2),(21.6,-13.4,3.6),(23.4,-8.8,3.2)):
    boom(x,d,h,1.,kastanje,40,15,.62)
bos()
treurwilg(*langs(zuid,-14.1,-.75)[:2],2.7,.12)
treurwilg(*langs(zuid,12.7,-.75)[:2],2.5,-.12)
treurwilg(*langs(zuid,21.9,-.75)[:2],2.7,.1)
bos()
for x,d,h in ((-18.6,-9.2,2.8),(-16.4,-12.9,3.),(-13.3,-13.6,2.3),(12.8,-13.7,2.3),(15.,-12.6,2.8),(16.6,-9.,2.4)):
    boom(x,d,h,1.,linde,32,14,.72)
bos()
for x,h in ((-6.8,1.9),(-4.2,2.),(4.,1.9),(9.6,2.1),(12.4,2.2),(15.2,2.),(20.4,2.2)):
    boom(*langs(weg,x,-3.1)[:2],h,.92)
bos()
for i,h in ((0,2.5),(1,2.2),(2,2.6),(3,2.4),(5,2.5)):
    x, d, _ = balkon.point(*GATEN[i][:2])
    boom(x,d,h,.8,berk,22,11)
for x,d,h in ((3.4,-25.9,1.7),(8.4,-25.6,1.8),(8.1,-23.4,1.6),(13.,-22.4,1.9),(15.6,-23.1,2.),(18.4,-22.4,2.2)):
    boom(x,d,h,1.,wood.choice((linde,kastanje)))
bos()
for x,d,h in ((10.7,-34.,2.5),(13.2,-34.6,2.2),(15.6,-33.9,2.7),(18.2,-34.5,2.4),(20.6,-34.,2.8)):
    boom(x,d,h)
bos()
for x,d,h in ((-18.6,-60.6,2.9),(-15.2,-61.6,2.5),(-11.6,-60.8,2.8),(11.8,-61.2,2.6),(14.6,-60.6,2.9),(18.4,-61.4,2.7)):
    boom(x,d,h,1.,linde,20,10)
bos()

# Beds of flowers on the lawns and around the white horse.
bloei = Batch([foliage('Bloem '+h,h) for h in ('d8506a','f0b83c','f4ead2','9a62a8','e07f3f','4f7f3f','6f9f4c')])


def perk(x, d, a, b, n, kleuren, z=.05, turn=0.):
    for _ in range(n):
        t, k = wood.uniform(0,2*pi), sqrt(wood.random())
        u, v = a*k*cos(t), b*k*sin(t)
        q = xyz(x+u*cos(turn)-v*sin(turn),d+u*sin(turn)+v*cos(turn),z)
        h, w = wood.uniform(.07,.15), wood.uniform(.028,.045)
        e, f = xyz(cos(t),sin(t),0), xyz(-sin(t),cos(t),0)
        for i in range(2):
            s = (e if i else f)*w*1.5
            bloei.face([q-s*.4,q+s*.4,q+s+up*h*.8,q-s+up*h*.8],wood.choice((5,6)))
        top = q+up*h
        bloei.face([top-e*w-f*w*.3,top-f*w+e*.2*w,top+e*w+up*.4*w,top+f*w+up*.3*w],wood.choice(kleuren))


for i in range(16):
    a = 2*pi*i/16
    perk(5.9+2.75*cos(a),-24.6+1.8*sin(a),.42,.2,34,((0,2),(1,4),(3,2))[i%3],.08)
for x,d,a,b,k in ((-19.2,-13.4,1.3,.4,(1,4)),(-15.6,-11.4,1.1,.36,(0,2)),(14.3,-11.6,1.,.34,(3,2)),(16.,-13.9,.9,.3,(1,2)),(15.6,-21.9,1.6,.3,(0,1)),
                  (-20.4,-8.9,1.,.34,(3,1)),(21.9,-11.6,1.,.36,(0,4))):
    perk(x,d,a,b,150,k)
bloei.flush('Terrace flowers')['breeze'] = .3


group('18  •  Stadjers en licht')
r = Random(404)
zomer = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
eiland = lambda u, v: om(None,u,v).point(0.,0.)[:2]
wandel = [(*eiland(r.uniform(-2.8,2.8),r.uniform(-4.1,-1.7)),0.,r.choice((1,2,2,3))) for _ in range(26)]
wandel += [(*eiland(r.uniform(-4.1,-3.4),r.uniform(-1.8,1.8)),0.,r.choice((1,2))) for _ in range(6)]
wandel += [(*brug.point(r.uniform(-.7,.7),r.uniform(.2,brug_lengte))[:2],.05,r.choice((1,2,2))) for _ in range(9)]
wandel += [(*langs(zuid,r.uniform(-9.,9.),-r.uniform(.5,1.9))[:2],0.,r.choice((1,2,2,3))) for _ in range(24)]
wandel += [(*langs(noord,x,r.uniform(.5,2.))[:2],0.,r.choice((1,2,2,3))) for x in (r.uniform(-25.,25.) for _ in range(44)) if not A0-1.2 < x < A1+1.2]
wandel += [(HX-.75+s*1.35-.05*(d-6.),d,.02,r.choice((1,2,3))) for d,s in ((r.uniform(7.,17.),r.choice((-1,1))) for _ in range(14))]
wandel += [(x+r.uniform(-.4,.4),d,0.,r.choice((1,2,2))) for x,d in ((r.choice((A0-.8,A1+.7)),r.uniform(6.,16.)) for _ in range(12))]
wandel += [(r.uniform(-6.2,-4.4),r.uniform(7.,17.),0.,r.choice((1,2,2,3))) for _ in range(14)]
for (a,b),(c,e) in zip(LOPER,LOPER[1:]):
    wandel += [(a+(c-a)*t+r.uniform(-.8,.8),b+(e-b)*t,.02,r.choice((1,2,2,3))) for t in (r.random() for _ in range(9)) if not -20.2 < b+(e-b)*t < -15.2]
wandel += [(r.uniform(-8.,10.),r.uniform(-31.,-21.),.02,r.choice((1,2,3))) for _ in range(26)]
wandel += [(*balkon.point(r.uniform(-5.4,5.4),r.uniform(-3.,3.))[:2],HOOG,2) for _ in range(16)]
wandel += [(x+r.uniform(-1.,1.),d-.2,.1,r.choice((1,2,3))) for d in (-27.2,-29.3,-31.4) for x in (11.4,14.7,18.)]
wandel = [w for w in wandel if w[2] == HOOG or hypot((w[0]-5.9)/3.6,(w[1]+24.6)/2.5) > 1.]
wandel = [w for w in wandel if w[2] != HOOG or min(hypot((w[0]-x)/(a+.1),(w[1]-d)/(b+.1)) for x,d,a,b in ((*balkon.point(*g_[:2])[:2],*g_[2:]) for g_ in GATEN)) > 1.]
for d,w in PERRONS:
    wandel += [(r.uniform(-22.,20.),d+r.uniform(-.36,.36)*w,.24,r.choice((1,1,2,3))) for _ in range(24)]
strollers('Stadjers',9,wandel,zomer,.36)
p = city_parts()
for x,s in [(r.uniform(-26.,26.),s) for s in (-1,1) for _ in range(15)]:
    X, D, t = langs(weg,x,s*1.95+r.uniform(-.2,.2))
    if abs(x-.9) > 1.3:
        fiets(p,X,D,t if s < 0 else t+pi,rijder=r.choice(zomer))
for v in (.4,1.5,2.7,3.6):
    fiets(p,*brug.point(r.uniform(-.35,.35),v)[:2],pi/2+r.choice((0.,pi)),.05,rijder=r.choice(zomer))
for t in (.12,.3,.52,.7,.9):
    fiets(p,-7.6+(.9+7.6)*t+r.uniform(-.4,.4),-31.2+10.8*t,atan2(10.8,8.5)+r.choice((0.,pi)),rijder=r.choice(zomer))
for x in (r.uniform(-30.,30.) for _ in range(16)):
    X, D, t = langs(noord,x,r.uniform(1.6,2.1))
    if not A0-1. < x < A1+1.:
        fiets(p,X,D,t+r.choice((0.,pi)),rijder=r.choice(zomer))
for d,s in ((7.4,1),(9.6,-1),(11.8,1),(14.6,-1)):
    fiets(p,HX-.55-.05*(d-5.)+.87*s,d,s*pi/2,rijder=r.choice(zomer))
for u,s in ((-4.1,1),(-.6,-1),(2.2,1),(3.9,-1)):
    fiets(p,*here.point(u,.87*s)[:2],-s*pi/2,here_dek(u)+.02,rijder=r.choice(zomer))
p.draw('Fietsers',0,0,0)


def zitter(p, x, d, a, kleur):
    """Someone who sits on the edge of the quay with the legs over the water."""
    q = Plot(p,x,d,0.,a)
    q.vertical(0,.02,.01,.17,.036,kleur,.046,n=6)
    q.vertical(0,.01,.18,.25,.026,r.choice(('ebad87','c1845a','a36643')),.03,n=6)
    q.vertical(0,.02,.235,.27,.034,r.choice(('49342a','322a23','c9a279')),.022,n=6)
    for s in (-1,1):
        q.tube((s*.024,0.,.03),(s*.024,-.12,.03),.018,'293445',n=4)


p = city_parts()
for x in (r.uniform(-9.4,9.4) for _ in range(34)):
    if abs(x-KX) > 1.3:
        X, D, t = langs(zuid,x,-.08)
        zitter(p,X,D,t+pi,r.choice(zomer))
for x in [(.6+2.3*i)*s for i in range(11) for s in (-1,1)]:
    for kade,o in ((zuid,-.2),(noord,.2)):
        X, D, _ = langs(kade,x,o)
        if not (abs(X-KX) < 1.3 and o < 0 or A0-.5 < X < A1+.5 or abs(X-HX) < 1.9 or abs(X+4.3) < 1.):
            lathe(p,X,D,[(0,.06),(.04,.06),(.06,.04),(.16,.038),(.18,.06),(.23,.05)],'Gietijzer',7)
p.draw('Aan de kade',0,0,0)
p = city_parts()
for x,d,a in ((-9.6,-6.6,.4),(-10.2,-6.,.9),(3.,-10.2,2.8),(10.4,-8.2,2.2),(10.9,-7.5,2.6),(-13.6,1.2,.2),(8.9,1.4,3.),(14.9,-3.4,2.4)):
    q = Plot(p,x,d,water_level,a)
    q.tube((-.1,0,.04),(.08,0,.045),.055,'Wit',.04,n=6)
    q.tube((.08,0,.06),(.12,0,.17),.014,'Wit',n=5)
    q.tube((.12,0,.17),(.165,0,.155),.016,'Wit',.008,n=5)
p.draw('Zwanen',0,0,0)

p = city_parts()
for x,d in ((-1.9,-3.6),(-2.6,-2.9),(2.,-3.7),(2.7,-3.)):
    parasol(p,*eiland(x,d),0.,.42,.8,'Zeil' if x < 0 else 'Roze licht')
    tafel(p,*eiland(x+.1,d-.1),0.,x)
for x in (-9.4,-10.6,9.2,10.4,11.6):
    X, D, _ = langs(noord,x,1.8)
    parasol(p,X,D,0.,.44,.8,'Zeil')
    tafel(p,X,D-.1,0.,x)
p.draw('Terrassen',0,0,0)

p = city_parts()
for i,x in enumerate((-23.4,-20.4,-15.6,-12.6,-9.4,8.6,11.2,14.2,16.3,20.4,23.4)):
    lantaarn(p,*langs(noord,x,.7)[:2],0.,1.05,1.3 if i%4 != 2 else 0.)
for i,x in enumerate((-24.2,-20.6,-16.6,-12.2,-7.4,-3.8,4.4,7.8,10.8,14.2,20.8,24.)):
    lantaarn(p,*langs(zuid,x,-.7)[:2],0.,1.05,1.3 if i%4 != 1 else 0.)
for i,x in enumerate((-23.4,-18.4,-12.,-5.4,2.9,7.6,13.8,20.4)):
    X, D, t = langs(weg,x,-2.55)
    lantaarn(p,X,D,0.,1.35,1.7 if i%4 != 3 else 0.,.5,t+pi/2)
for x,d,k in ((-6.,-29.4,1.6),(-3.6,-24.2,1.6),(1.6,-24.6,1.4),(2.4,-28.4,1.5),(10.8,-27.6,1.6),(-21.4,-30.6,1.4),(-5.4,8.4,1.4),(-5.,12.4,1.4),(12.7,9.,1.4),(12.6,13.,0.)):
    lantaarn(p,x,d,0.,1.15,k)
for d,xs in ((-37.5,(-20.,-10.,-1.)),(-43.05,(-14.,12.)),(-48.55,(-6.,8.))):
    for x in xs:
        lichten.append(((x,d,1.),1.5))
p.draw('Lantaarns',0,0,0)

for (x,d,z),k in lichten:
    # The lantern glass shows in the water, not the light source inside it.
    lamp('Groningen • licht',xyz(x,d,z),32.*k,.1,'ffc47c').visible_glossy = False
# The museum's own lights: the tower stands in gold above the water, the pavilions glow beside it.
lamp('Museum • koper',xyz(*eiland(-.61,-2.74),9.46),147.,2.69,'ffd897',
     xyz(*eiland(.48,-1.1),6.47)).visible_glossy = False
for side in (-1,1):
    lamp('Museum • leeuw',xyz(*eiland(-6.2+side*1.68,-3.48),1.2),16.,.42,'e5e3ff',
         xyz(*eiland(-6.2+side*1.68,-2.11),2.31)).visible_glossy = False
lamp('Museum • oost',xyz(*eiland(6.31,-4.21),1.46),51.,1.3,'7ec8ff',
     xyz(*eiland(5.81,-1.74),2.97)).visible_glossy = False
for u,v,watt,maat,naar in ((-2.9,-4.7,230.,.5,(-.5,-1.1,6.4)),(2.9,-4.7,230.,.5,(.5,-1.1,7.8)),(3.9,1.9,60.,.4,(1.7,.4,6.)),(-4.3,-3.8,56.,.5,(-6.1,-1.6,2.9)),
                         (4.,-4.2,64.,.5,(5.8,-2.,3.2)),(-3.75,2.,34.,.4,(-4.1,4.4,3.4))):
    lamp('Museum • schijnwerper',xyz(*eiland(u,v),.25),watt,maat,'ffd08a',xyz(*eiland(*naar[:2]),naar[2]))
lamp('Hoofdstation • schijnwerper',xyz(-14.6,-40.4,3.4),90.,.6,'ffcf96',xyz(-14.6,-35.6,2.6))
lamp('Peerd • schijnwerper',xyz(7.6,-29.4,2.4),18.,.5,'ffe2b8',xyz(5.9,-24.6,1.4))
