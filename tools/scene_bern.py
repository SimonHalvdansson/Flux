"""Bern. From high above the Altenberg on the north bank of the Aare, looking south-south-east (155 degrees).

A panorama of some 75 degrees is pressed into one picture, so the river bends round the foot of the old town: it comes
from the Nydegg on the left, fills the foreground and leaves under the Kornhaus Bridge, which sets out from the viewer's
own bank on the right. The Minster shows its north side, with the tower at the western end on the right. Its axis is
turned by 7 degrees towards the evening sun, the clock tower by some 70 degrees so that a dial can be read. Eiger, Mönch
and Jungfrau have moved in from the left. Behind the roofs lie Kirchenfeld, the Gurten and the hills of the Aare valley,
then the Niesen and the Stockhorn chain, and the High Alps over everything.
"""
from math import atan2, hypot, radians, sqrt
from random import Random

import numpy as np

import backdrop as bd
from civic import lathe, rings, saloon, tyre_offset
from hillside import TreeSpan, aim_camera, color, foliage, key, lighting, moments

tilt, reach = radians(12.5), 190.
aim_camera(xyz(0,-reach*cos(tilt),2.32+reach*sin(tilt)),12.5,480)
PEGEL, UFER = -3.1, -2.5            # the river, and the walks beside it


def weich(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def dreh(x,y,a,u,v):
    return x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)


def glatt(points,n=5):
    """A smooth curve through the points, n steps for each of them."""
    out,p = [],[points[0],*points,points[-1]]
    for a,b,c,e in zip(p,p[1:],p[2:],p[3:]):
        for t in (i/n for i in range(n)):
            out.append(tuple(.5*(2*w+(y-v)*t+(2*v-5*w+4*y-z)*t*t+(3*w-v-3*y+z)*t**3) for v,w,y,z in zip(a,b,c,e)))
    return out+[tuple(points[-1])]


# The edge of the old town and the waterline below it, in pairs, downstream from the Nydegg. Then the outer bank.
KANTE,INNEN = (glatt([row[i] for row in (
    ((60,37),(60,40)),((22,35),(22,38.4)),((2,33),(0,36.4)),((-4,29.6),(-6,31.6)),((-6.6,24.6),(-8.6,25)),
    ((-8.2,19.5),(-10.3,19.6)),((-9.1,14.6),(-11.2,14.4)),((-8.6,10),(-10.8,9.4)),((-7.5,6),(-9.5,4.7)),
    ((-6.2,3),(-8.1,.8)),((-4.5,.8),(-6.,-2.)),((-2.3,-.6),(-3.4,-3.8)),((.2,-1.1),(-.4,-4.6)),((2.7,-1.25),(2.7,-4.9)),
    ((5.2,-1.25),(6.,-4.8)),((8.2,-.8),(9.6,-4.)),((11.8,.5),(13.6,-2.4)),((15.8,2.7),(18.,0.)),((20.6,6.3),(23.,3.7)),
    ((26,11.3),(28.6,8.7)),((33,18),(35.6,15.4)),((44,29),(46.6,26.4)))]) for i in (0,1))
AUSSEN = glatt([(60,42),(22,41.4),(2,40),(-7,37.6),(-12.8,33),(-15.2,27),(-16.4,20),(-17.2,14),(-17.8,8),(-18.3,2),(-18.4,-5),
                (-18,-13),(-16.8,-21.5),(-14.2,-30),(-10,-37.6),(-4.6,-42.6),(1.2,-44.2),(6,-41.6),(9.1,-35.4),(10.9,-28),
                (12.1,-21.4),(13.4,-16),(15.5,-11.9),(19,-8.6),(24.4,-4.8),(31,.4),(40,8),(52,20)])


class Abstand:
    """Signed distance from a line, kept in a table. Positive on the left of somebody who follows it."""
    x0,d0,h = -66.,-84.,.4
    def __init__(self,line):
        X,D = np.meshgrid(self.x0+self.h*np.arange(331),self.d0+self.h*np.arange(501),indexing='ij')
        best = np.full(X.shape,1e9)
        for (a,b),(p,q) in zip(line,line[1:]):
            u,v = p-a,q-b
            t = np.clip(((X-a)*u+(D-b)*v)/(u*u+v*v),0.,1.)
            e,f = X-a-t*u,D-b-t*v
            r = np.hypot(e,f)
            best = np.where(r < np.abs(best),np.copysign(r,u*f-v*e),best)
        self.t = best

    def __call__(self,x,d):
        a,b = (np.clip((np.asarray(v,float)-o)/self.h,0,n-1.001) for v,o,n in ((x,self.x0,331),(d,self.d0,501)))
        i,j = a.astype(int),b.astype(int)
        a,b = a-i,b-j
        t = self.t
        out = (t[i,j]*(1-a)+t[i+1,j]*a)*(1-b)+(t[i,j+1]*(1-a)+t[i+1,j+1]*a)*b
        return out if np.ndim(out) else float(out)


stadtein,feld_i,feld_a = (Abstand(line) for line in (KANTE,INNEN,AUSSEN))
draussen = lambda x,d:-feld_a(x,d)

stadt = bd.City('Bern',1102,near=3.,far=100.,top=.4555,turn=-.3,shrink=.36,cell=(5.2,4.3),storey=.32,pitch=.235,street=.34,
                haze=(.02,.4),paint=62.,start=1.2)
plots = stadt.plots


def pegel(d):
    """The river falls away with the ground of the far city."""
    return PEGEL-max(0.,PEGEL-stadt.base(d)+1.35*stadt.size(d))


def ufer(d):
    return pegel(d)+(UFER-PEGEL)*stadt.size(d)


def boden(x,d):
    z = stadt.base(d)
    if x > -4. and d > 30.:
        return z
    t = stadtein(x,d)
    if t > -.4:
        return z+.4*weich((t-1.5)/2.2)*(1-weich((d-7)/9.))
    s,g,low = draussen(x,d),stadt.size(d),ufer(d)
    if s < -.5:
        return low
    # A slope on the left, two garden terraces before the viewer and on the right.
    hang = low+(z+.35*g-low)*weich((s-1.1)/(2.2+3.4*weich((12.-d)/9.)))
    stufen = low+.36*weich((s-2.4)/.2)+.75*weich((s-6.6)/2.4)+1.1*weich((s-10.5)/5.)
    return hang+(stufen-hang)*weich((x+15.5)/7.)*(1-weich((d-8)/6.))


stadt.ground = boden


# --- Materials ---------------------------------------------------------------------------

for name,tones in {'Pflaster': 'a9a497 86827a', 'Platten': 'c4beac a09a89', 'Kies': 'd3c7a8 b0a283', 'Asphalt': '7b7a78 5f5f60',
                   'Wiese': '7da04c 547434', 'Böschung': '6f9147 486a30', 'Erde': '7a5f43 553f2c', 'Quader': 'b3b39f 878a78',
                   'Quader hell': 'cac7b2 a19f8b', 'Quader dunkel': '8f927f 6b6f60', 'Stützmauer': 'aca88f 7f7d68',
                   'Granit': 'b9b8b0 8f8f8a', 'Putz weiß': 'f3eee0 d8cfba', 'Putz creme': 'ece0c0 cdbb94', 'Putz ocker': 'd9b377 b58c52', 'Kupfer': '7fb39c 4f8672',
                   'Blech': '8e989b 687175', 'Holz': '96673d 663f25', 'Holz dunkel': '64432c 41291b', 'Holz grau': 'a3937c 7a6b58',
                   'Schindeln': '6f6154 4b4038', 'Stahl': '7d8c86 5c6b66', 'Zytglogge': 'c9c0a4 a39878'}.items():
    tone,shade = tones.split()
    surface(name,tone,.78,texture=(shade,(3.1,3.3,3.9),.01))
SANDSTEIN = [f'Sandstein {i}' for i in range(6)]
for name,tones in zip(SANDSTEIN,('a9ae90 858b6e','9aa288 767e65','b7b698 92927a','929a82 6f7762','a8a98a 838568','bfbd9f 99977c')):
    tone,shade = tones.split()
    surface(name,tone,.8,texture=(shade,(2.6,2.8,3.4),.01))
ZIEGEL = [f'Ziegel {i}' for i in range(6)]
for name,(tone,shade) in zip(ZIEGEL,(('8a5a49','5f3b2f'),('98654f','6b4536'),('774c3e','52332a'),('86604f','5d4136'),
                                     ('6b4a3d','493129'),('a17059','704d3d'))):
    city_bond(surface(name,tone,.78,texture=(shade,(2.6,2.6,2.6),.014)),course=.06)
for name in ('Quader','Quader hell','Quader dunkel','Stützmauer','Granit'):
    city_bond(material(name),True,course=.13)
# The Minster is modelled in full metres, so its grain is coarser.
for name,tone,shade in (('Münsterstein','b9ba9d','8d907a'),('Münsterstein hell','cdcab0','a19f88'),('Münsterstein dunkel','9da088','74786a'),
                        ('Maßwerk','d9d5bd','aeab95')):
    city_bond(surface(name,tone,.76,texture=(shade,(.16,.17,.11),.12)),True,course=1.2)
city_bond(surface('Kirchendach','7f4f40',.78,texture=('563429',(.26,.26,.26),.1)),course=.8)
for name,tone,rough in (('Öffnung','35342e',.9),('Tür','52392a',.7),('Rahmen','ece6d6',.6),('Laden grün','56705a',.6),
                        ('Laden grau','7f8a84',.6),('Laden rot','8a4436',.6),('Schaum','f2f8f5',.5),('Schaum leicht','c4e2da',.5),
                        ('Schaum fein','98cabf',.5),('Lack weiß','f5f3ec',.35),('Lack rot','c4281f',.35),('Lack blau','2f6aa8',.35),
                        ('Lack gelb','eebb34',.4),('Lack orange','ec7328',.35),('Lack schwarz','25282b',.4),('Lack grau','a8afb2',.4),('Tuch écru','f1e4c8',.8),
                        ('Tuch rot','c23b2e',.8),('Tuch blau','3c78a8',.8),('Tuch grün','4f7f5a',.8),('Zifferblau','27406e',.5),('Zifferrot','b03a2c',.5),
                        ('Bär','4b3728',.95),('Bär hell','6c523d',.95)):
    surface(name,tone,rough)
surface('Eisen','32343a',.45,.5)
surface('Gold','dca43e',.35,.8)
surface('Rinde','6f5b4b',.85,texture=('493a2f',(5.,5.,2.),.01))
for name,tone in (('Geranie','d0262f'),('Rose','e2607c'),('Rose hell','f6d3cf'),('Sonnenblume','f2b52b'),('Tomate','d8432c'),
                  ('Mohn','dc4526'),('Kornblume','5570cf'),('Margerite','f6f2e4')):
    foliage(name,tone)
for i,tone in enumerate(('2f4a20','47692b','628337','7f9c45','9fb253','c0c269','a9b98a')):
    foliage(f'Blatt {i}',tone)
scheiben = 'cool','cool','smoke','smoke','curtain','amber','honey'
for name,tone,glow in (('Schallladen','3f4038',.1),('Kirchenfenster','474b5f',.24)):
    shader = surface(name,tone,.35,glow=glow).node_tree.nodes['Principled BSDF']
    shader.inputs['Emission Color'].default_value = color('ffa552')
# Floodlights and trams burn from dusk to dawn.
wache = dict(night=1.,dusk=.85,evening=.16,dawn=.4,day=.01)
shader = surface('Wagenfenster','55646c',.2,.2).node_tree.nodes['Principled BSDF']
shader.inputs['Emission Color'].default_value = color('ffbf72')
for frame,phase in moments:
    key(shader.inputs['Emission Strength'],'default_value',1.1*wache[phase],frame)
for name,paint,tint,power in (('Lampion rot','d82b24','ff3620',2.5),('Lampion weiß','fff3d7','ffd49a',4.6)):
    paper = surface(name,paint,.66).node_tree.nodes['Principled BSDF']
    paper.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(paper.inputs['Emission Strength'],'default_value',power*wache[phase],frame)


def lampion(b,x,d,z,w,m):
    """A folded paper lantern on a little brass base. z is the lower rim."""
    lathe(b,x,d,[(z-.147*w,.51*w),(z,.57*w)],'Gold',8)
    lathe(b,x,d,[(z+t*w,r*w) for t,r in ((0.,.55),(.41,.91),(.98,1.),(1.58,.91),(2.,.55))],m,9)
    lathe(b,x,d,[(z+2.*w,.56*w),(z+2.19*w,.37*w)],'Gold',8)


# --- Walls -------------------------------------------------------------------------------

class Wand:
    """A wall seen from outside. u runs along it, z up and out towards the viewer."""
    def __init__(self,b,x=0.,y=0.,a=0.,out=0.):
        self.b,self.c,self.s = b,cos(a),sin(a)
        self.x,self.y = x+out*self.s,y-out*self.c

    def at(self,u,z,out=0.):
        return self.x+u*self.c+out*self.s, self.y+u*self.s-out*self.c, z

    def flat(self,outline,out,m):
        self.b.add([self.at(u,z,out) for u,z in outline],[tuple(range(len(outline)))],m)

    def raised(self,outline,out,m,back=0.):
        n = len(outline)
        self.b.add([self.at(u,z,o) for o in (back,out) for u,z in outline],
                   [tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)

    def bar(self,u,z,w,h,out,m,back=0.):
        self.raised([(u-w/2,z),(u+w/2,z),(u+w/2,z+h),(u-w/2,z+h)],out,m,back)

    def ring(self,outer,inner,out,m,back=0.):
        """Moulding between two open paths with the same number of points."""
        n = len(outer)
        vs = [self.at(u,z,o) for o in (back,out) for path in (outer,inner) for u,z in path]
        self.b.add(vs,[q for i in range(n-1) for q in ((i+2*n,i+2*n+1,i+3*n+1,i+3*n),
                   (i,i+1,i+2*n+1,i+2*n),(i+n+1,i+n,i+3*n,i+3*n+1))],m)


def spitz(u,z,w,h,rise=None,n=4):
    """Pointed opening, counterclockwise from the lower left."""
    r = w/2
    rise = rise or min(.92*w,.55*h)
    k = (r*r+rise*rise)/w
    t = atan2(rise,k-r)
    side = [(u+r-k+k*cos(t*i/n),z+h-rise+k*sin(t*i/n)) for i in range(n+1)]
    return [(u-r,z),(u+r,z)]+side+[(2*u-p,q) for p,q in side[-2::-1]]


def rund(u,z,w,h,n=6):
    r = w/2
    return [(u-r,z),(u+r,z)]+[(u+r*cos(pi*i/n),z+h-r+r*sin(pi*i/n)) for i in range(n+1)]


def kreis(u,z,r,n=16):
    return [(u+r*cos(2*pi*i/n),z+r*sin(2*pi*i/n)) for i in range(n+1)]


def kasten(b,x,d,a,w,q,z0,z1,m,floor=False,top=False):
    vs = [(*dreh(x,d,a,s*w/2,t*q/2),z) for z in (z0,z1) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    b.add(vs,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]+[(3,2,1,0)]*floor+[(4,5,6,7)]*top,m)


def fenster(f,u,z,w,h,r,detail,frame='Quader hell',laden=None):
    """Casement in a frame of sandstone. Every pane draws its own light."""
    def shape(k):
        e = (k-1)*.4*w
        return [(u-k*w/2,z-e),(u+k*w/2,z-e),(u+k*w/2,z+h+e),(u-k*w/2,z+h+e)]
    out = .05*w
    if detail > 1:
        f.raised(shape(1.32),.1*w,frame)
        out = .11*w
    else:
        f.flat(shape(1.3),.05*w,frame)
        out = .07*w
    f.flat(shape(.94),out,r.choice(scheiben))
    if detail:
        t = .05*w
        out += .03*w
        f.flat([(u+t,z),(u+t,z+h),(u-t,z+h),(u-t,z)],out,'Rahmen')
        f.flat([(u-w/2,z+.62*h-t),(u+w/2,z+.62*h-t),(u+w/2,z+.62*h+t),(u-w/2,z+.62*h+t)],out+.002,'Rahmen')
    if laden:
        for s in (-1,1):
            c = u+s*w*.98
            f.flat([(c-.3*w,z-.04*h),(c+.3*w,z-.04*h),(c+.3*w,z+1.03*h),(c-.3*w,z+1.03*h)],out+.07*w,laden)


def gauben(f,zr,slope,w,rows,k,r,detail,m,wall):
    """Rows of small gabled dormers. f passes through the ridge, zr is its height."""
    for j,(p,n) in enumerate(rows):
        s,h = (.36-.06*j)*k,.32*k*(1-.16*j)
        z = zr-p*slope
        q = p-h/(slope-.42)
        for i in range(n):
            u = (w-.5*k)*((i+.5)/n-.5)
            f.flat([(u-s/2,z-.03*k),(u+s/2,z-.03*k),(u+s/2,z+h),(u-s/2,z+h)],p,wall)
            for t,out,mat in ((.33,.02,r.choice(scheiben)),(.03,.03,'Rahmen'))[:1+(detail > 0)]:
                f.flat([(u-t*s,z+.07*k),(u+t*s,z+.07*k),(u+t*s,z+.84*h),(u-t*s,z+.84*h)],p+out*k,mat)
            e = .66*s
            f.b.face([f.at(u-e,z+h-.03*k,p+.07*k),f.at(u+e,z+h-.03*k,p+.07*k),
                      f.at(u+e,zr-q*slope+.02*k,q),f.at(u-e,zr-q*slope+.02*k,q)],m)
            f.b.face([f.at(u-e,z+h-.075*k,p+.07*k),f.at(u+e,z+h-.075*k,p+.07*k),
                      f.at(u+e,z+h-.03*k,p+.07*k),f.at(u-e,z+h-.03*k,p+.07*k)],m)
            for o in (-1,1):
                cheek = [f.at(u+o*s/2,z,p),f.at(u+o*s/2,zr-q*slope,q),f.at(u+o*s/2,z+h,p)]
                f.b.face(cheek if o > 0 else cheek[::-1],wall)


def dach(b,x,d,z,a,w,span,k,slope,m,*,walm=0.,over=.1,giebel=None,kick=.14):
    """Steep tiled roof with a kick at the eaves. The ridge runs along the front. Returns its height."""
    eave,knee = span+kick*k,.72*span
    zr = z+.894*span*slope+.02*k
    zk,ze = zr-knee*slope,zr-knee*slope-(eave-knee)*.62*slope
    o = w/2+over*k
    if walm >= 1:
        # Hipped on all four sides. A narrow house keeps a stump of ridge.
        e0,e1 = w/2+kick*k,max(.03,w/2-.82*span)
        ek = e1+(e0-e1)*.72*span/eave
        rows = [(e0,eave,ze),(ek,knee,zk),(e1,.012,zr)]
        for (p,q,h),(u,v,g) in zip(rows,rows[1:]):
            lo,hi = [[(*dreh(x,d,a,s*i,t*j),l) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for i,j,l in ((p,q,h),(u,v,g))]
            for i in range(4):
                b.face([lo[i],lo[(i+1)%4],hi[(i+1)%4],hi[i]],m)
        for i,(s,t) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
            u,v = ((-1,-1),(1,-1),(1,1),(-1,1))[(i+1)%4]
            b.face([(*dreh(x,d,a,s*e0,t*eave),ze-.05*k),(*dreh(x,d,a,u*e0,v*eave),ze-.05*k),
                    (*dreh(x,d,a,u*e0,v*eave),ze),(*dreh(x,d,a,s*e0,t*eave),ze)],m)
        return zr
    cut = walm*span*slope
    zh,vh,back = zr-cut,cut/slope,.62*cut/slope
    for s in (1,-1):
        def at(u,v,h):
            return *dreh(x,d,a,s*u,s*v),h
        b.face([at(-o,-eave,ze),at(o,-eave,ze),at(o,-knee,zk),at(-o,-knee,zk)],m)
        b.face([at(-o,-eave,ze-.05*k),at(o,-eave,ze-.05*k),at(o,-eave,ze),at(-o,-eave,ze)],m)
        first = [at(o,-vh,zh),at(o-back,0,zr),at(back-o,0,zr),at(-o,-vh,zh)] if walm else [at(o,0,zr),at(-o,0,zr)]
        b.face([at(-o,-knee,zk),at(o,-knee,zk)]+first,m)
        if walm:
            b.face([at(o,-vh,zh),at(o,vh,zh),at(o-back,0,zr)],m)
        f = Wand(b,x,d,a+s*pi/2,w/2)
        top = [(vh,zh-.05*k),(-vh,zh-.05*k)] if walm else [(0,zr-.05*k)]
        if giebel:
            f.flat([(-span,z),(span,z)]+top,0,giebel)
        edge = [(-eave,ze),(-knee,zk)]+([(-vh,zh),(vh,zh)] if walm else [(0,zr)])+[(knee,zk),(eave,ze)]
        for (p,q),(u,v) in zip(edge,edge[1:]):
            b.face([f.at(p,q-.09*k,over*k),f.at(u,v-.09*k,over*k),f.at(u,v,over*k),f.at(p,q,over*k)],m)
    return zr


def haus(b,x,d,a,w,q,k,r,*,floors=4,wall='Sandstein 0',tiles='Ziegel 0',bays=3,slope=1.05,walm=0.,rows=1,detail=2,
         laden=None,frame='Quader hell',z=0.,tief=.5,storey=.66,blumen=0.,kick=.2,schlot=1.):
    """Town house of grey-green sandstone. The front looks along (sin a, -cos a), k is the scale at this depth."""
    h = storey*k
    side = max(1,round(q/(.8*k)))
    kasten(b,x,d,a,w,q,z-tief,z+floors*h,wall)
    for g in range(4):
        f = Wand(b,x,d,a+g*pi/2,(w if g%2 else q)/2)
        if f.c < -.12:
            continue
        wide,n = (q,side) if g%2 else (w,bays)
        f.bar(0,z+h-.03*k,wide,.05*k,.035*k,frame)
        f.bar(0,z+floors*h-.12*k,wide,.08*k,.05*k,frame)
        for i in range(floors):
            for j in range(n):
                u = (j+.5-n/2)*wide/n
                fenster(f,u,z+(i+.27)*h,min(.28*k,.36*wide/n if laden else .42*wide/n),.54*h,r,detail,frame,
                        laden if wide/n > .62*k else None)
                if blumen and i and detail > 1 and r.random() < blumen:
                    f.bar(u,z+(i+.27)*h-.09*k,.36*k,.05*k,.1*k,'5f7d3a',.02*k)
                    f.bar(u+.01*k,z+(i+.27)*h-.045*k,.34*k,.07*k,.13*k,'Geranie',.02*k)
    top = z+floors*h
    zr = dach(b,x,d,top,a,w,q/2,k,slope,tiles,walm=walm,giebel=wall,kick=kick,over=.1 if walm else .04)
    for g in (1,3) if walm < 1 else ():
        f = Wand(b,x,d,a+g*pi/2,w/2)
        if f.c > .15:
            for u in (-.3*k,.3*k):
                fenster(f,u,top+.15*k,.2*k,.3*k,r,detail,frame)
    fit = max(1,round((w-.2*k-(1.2*q/2 if walm >= 1 else 0))/((.62 if w < 4*k else .95)*k)))
    plan = [((.7-.23*j)*q/2,max(1,fit-j)) for j in range(rows)]
    for g in (0,1):
        f = Wand(b,x,d,a+g*pi,0)
        if f.c > -.25:
            gauben(f,zr,slope,w-(1.1*q/2 if walm >= 1 else 0),plan,k,r,detail,tiles,wall)
    for s in (-1,1):
        if r.random() < .8*schlot:
            u,v = s*w*r.uniform(.16,.28 if walm >= 1 else .38),q/2*r.uniform(-.3,.3)
            c,y = dreh(x,d,a,u,v),zr-abs(v)*slope
            t = r.choice(('Ziegel 2','Quader hell','Putz creme'))
            b.block(*c,y+.12*k,.19*k,.19*k,.6*k,t)
            b.block(*c,y+.44*k,.25*k,.25*k,.05*k,'Quader hell')
    return zr


# --- Lines and ground --------------------------------------------------------------------

def fein(line,step):
    out = []
    for (x,d),(u,v) in zip(line,line[1:]):
        n = max(1,round(hypot(u-x,v-d)/step))
        out.extend((x+(u-x)*i/n,d+(v-d)*i/n) for i in range(n))
    return out+[line[-1]]


def zwischen(line,test):
    """The points of a line that pass a test."""
    return [p for p in line if test(*p)]


def streifen(name,paths,m,batch=None):
    """Faces between neighbouring paths, laid from the left of the line to its right. m is one material or one per strip."""
    b = batch or city_parts()
    for k,(p,q) in enumerate(zip(paths,paths[1:])):
        mat = m[k%len(m)] if isinstance(m,(tuple,list)) else m
        if mat:
            for i in range(len(p)-1):
                b.face([p[i],q[i],q[i+1],p[i+1]],mat)
    return None if batch else b.draw(name,0,0,0)


def gelaende(name,xs,ds,z,wo,mat,ganz=False):
    """A grid of ground or water, kept only where wo(x, d) holds at a corner of the cell, or at all four with ganz."""
    X,D = np.meshgrid(xs,ds,indexing='ij')
    keep = wo(X,D)
    ecken = np.stack((keep[:-1,:-1],keep[1:,:-1],keep[:-1,1:],keep[1:,1:]))
    cell = ecken.all(0) if ganz else ecken.any(0)
    n = len(ds)
    i,j = np.nonzero(cell)
    quads = np.stack((i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1),1)
    used,quads = np.unique(quads,return_inverse=True)
    quads = quads.reshape(-1,4)
    X,D = X.ravel()[used],D.ravel()[used]
    return mesh(name,[xyz(x,d,z(x,d)) for x,d in zip(X.tolist(),D.tolist())],quads.tolist(),mat,True),X,D


# --- The Minster, in metres. x runs along the axis to the west, y to the south -------------

MÜNSTER,ACHSE,MASS = (.9,4.2),-radians(10.),.0737
M,MH,MD = 'Münsterstein','Münsterstein hell','Münsterstein dunkel'


def fiale(b,x,y,z,w,h,m=M,cap='Maßwerk'):
    """Square pinnacle with a gabled shoulder and a pointed top."""
    b.block(x,y,z+.21*h,w,w,.42*h,m)
    b.block(x,y,z+.43*h,1.3*w,1.3*w,.05*h,cap)
    k = .52*w
    b.add([(x-k,y-k,z+.45*h),(x+k,y-k,z+.45*h),(x+k,y+k,z+.45*h),(x-k,y+k,z+.45*h),(x,y,z+h)],
          [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],cap)
    b.block(x,y,z+.9*h,.5*w,.5*w,.04*h,cap)


def maßwerk(f,u,z,w,h,glass='Kirchenfenster',lights=2,band=.13,head=spitz,m='Maßwerk',out=0.):
    """Traceried window: dark reveal, glass, moulded arch, mullions and an eye."""
    e = band*w
    f.flat(head(u,z,w,h),out+.06*w,'Öffnung')
    f.flat(head(u,z+.03*w,.88*w,h-.09*w),out+.09*w,glass)
    outer,inner = head(u,z-.02*h,w+2*e,h+.02*h+1.3*e),head(u,z-.02*h,w,h+.02*h)
    f.ring(outer[1:]+outer[:1],inner[1:]+inner[:1],out+.24*w,m)
    rise = min(.92*w,.55*h) if head is spitz else w/2
    for i in range(1,lights):
        f.bar(u+w*(i/lights-.5),z,.06*w,h-rise,out+.15*w,m,out)
    if lights > 1:
        r = .2*w
        f.ring(kreis(u,z+h-.55*rise,r,8),kreis(u,z+h-.55*rise,.6*r,8),out+.14*w,m,out)
        f.bar(u,z+h-1.02*rise,.94*w,.05*w,out+.13*w,m,out)


def pfeiler(f,u,w,stufen,m=M,cap='Maßwerk'):
    """Buttress on a wall. stufen holds (height, projection) from the ground up, with a sloping weathering on each."""
    z0 = 0.
    for i,(z1,o) in enumerate(stufen):
        n = stufen[i+1][1] if i+1 < len(stufen) else 0.
        f.bar(u,z0,w-.06*i,z1-z0,o,m)
        t = 1.3*(o-n)
        e = w/2-.03*i
        f.b.face([f.at(u-e,z1,o),f.at(u+e,z1,o),f.at(u+e,z1+t,n),f.at(u-e,z1+t,n)],cap)
        for s in (-1,1):
            f.b.face([f.at(u+s*e,z1,o),f.at(u+s*e,z1,n),f.at(u+s*e,z1+t,n)][::s],m)
        z0 = z1


def bruestung(f,u0,u1,z,h,out,step=1.6,m='Maßwerk'):
    """Openwork parapet along a wall."""
    n = max(1,round((u1-u0)/step))
    f.bar((u0+u1)/2,z+.86*h,u1-u0,.17*h,out,m,out-.35)
    f.bar((u0+u1)/2,z,u1-u0,.16*h,out+.02,m,out-.37)
    for i in range(n):
        f.bar(u0+(i+.5)*(u1-u0)/n,z+.16*h,.26,.7*h,out-.04,m,out-.3)


def muensterturm(b):
    """The only tower: a square shaft up to the first gallery and two octagons."""
    stufen = ((0.,12.5,16.2,3.),(12.5,23.4,15.6,2.6),(23.4,34.8,15.,2.1),(34.8,46.,14.4,1.6))
    for i,(z0,z1,w,o) in enumerate(stufen):
        b.block(0,0,(z0+z1)/2,w,w,z1-z0,M)
        b.block(0,0,z1-.1,w+1.1,w+1.1,.7,'Maßwerk')
        for a in (0,pi/2,-pi/2):
            f = Wand(b,0,0,a,w/2)
            for s in (-1,1):
                u = s*(w/2-1.5)
                f.bar(u,z0,2.5,z1-z0-1.4,o,M)
                f.b.face([f.at(u-1.25,z1-1.4,o),f.at(u+1.25,z1-1.4,o),f.at(u+1.25,z1-.2,.2),f.at(u-1.25,z1-.2,.2)],'Maßwerk')
                for t in (-1,1):
                    f.b.face([f.at(u+t*1.25,z1-1.4,o),f.at(u+t*1.25,z1-1.4,0),f.at(u+t*1.25,z1-.2,.2)][::t],M)
                fiale(b,*f.at(u,0,o+.1)[:2],z1-4.6,1.3,7.4)
            if i == 1:
                maßwerk(f,0,z0+1.4,5.4,8.4,lights=4)
            elif i == 2:
                for s in (-1,1):
                    maßwerk(f,s*2.2,z0+1.3,2.9,8.9,'Schallladen',2)
            elif i == 3:
                for s in (-1,1):
                    maßwerk(f,s*2.1,z0+1.2,2.9,8.6,'Schallladen',2)
            else:
                for s in (-1,1):
                    maßwerk(f,s*2.1,2.6,2.7,7.6,'Öffnung',2)
    for g in range(4):
        bruestung(Wand(b,0,0,g*pi/2,7.4),-7.4,7.4,46.2,1.9,.25)
    # First octagon, held by four slender stair turrets.
    z0,z1 = 46.,62.6
    lathe(b,0,0,[(z0,6.3),(z1,6.1)],M,8,pi/8)
    for i in range(8):
        f = Wand(b,0,0,i*pi/4,5.72)
        if f.c > -.8:
            maßwerk(f,0,z0+1.7,2.9,12.6,'Schallladen',2)
        a = i*pi/4+pi/8
        b.vertical(6.25*cos(a),6.25*sin(a),z0,z1,.62,'Maßwerk',n=5)
        bruestung(Wand(b,0,0,i*pi/4,6.5),-2.75,2.75,z1+.7,1.7,.1,1.1)
    lathe(b,0,0,[(z1-.6,6.3),(z1,7.2),(z1+.7,7.2)],'Maßwerk',8,pi/8)
    for s in (-1,1):
        for t in (-1,1):
            x,y = 5.55*s,5.55*t
            lathe(b,x,y,[(z0,1.5),(z1+1.2,1.4)],M,8,pi/8)
            lathe(b,x,y,[(z1+1.,1.75),(z1+1.7,1.75)],'Maßwerk',8,pi/8)
            lathe(b,x,y,[(z1+1.7,1.45),(z1+9.,.1)],'Maßwerk',8,pi/8)
            for j in range(3):
                lathe(b,x,y,[(z0+4.2*(j+1)-.2,1.66),(z0+4.2*(j+1)+.2,1.66)],'Maßwerk',8,pi/8)
    # Second octagon with a gable over every window.
    z0,z1 = 62.6,74.6
    lathe(b,0,0,[(z0,4.95),(z1,4.75)],M,8,pi/8)
    for i in range(8):
        f = Wand(b,0,0,i*pi/4,4.45)
        if f.c > -.8:
            maßwerk(f,0,z0+1.9,2.1,8.6,'Schallladen',2)
        f.raised([(-1.75,z1-1.8),(1.75,z1-1.8),(0,z1+3.6)],.75,'Maßwerk',.2)
        a = i*pi/4+pi/8
        fiale(b,5.25*cos(a),5.25*sin(a),z1-8.,1.05,13.2)


def muensterhelm(b):
    """The openwork spire: eight crocketed ribs, rings and circles of tracery, and nothing between them."""
    fuss,spitze,r0,r1 = 74.4,98.4,4.5,.42
    def weit(z):
        return r0+(r1-r0)*((z-fuss)/(spitze-fuss))**.94
    stufen = [74.6,79.2,83.4,87.2,90.6,93.6,96.2]
    lathe(b,0,0,[(fuss-.2,r0+.5),(fuss+.5,r0+.5)],'Maßwerk',8,pi/8)
    for i in range(8):
        a = i*pi/4+pi/8
        way = [fuss+(spitze-fuss)*j/6 for j in range(7)]
        for p,q in zip(way,way[1:]):
            b.tube((weit(p)*cos(a),weit(p)*sin(a),p),(weit(q)*cos(a),weit(q)*sin(a),q),.5-.014*(p-fuss),'Maßwerk',n=5)
        for j in range(14):
            z = fuss+1.6+1.6*j
            r = weit(z)+.5
            b.block(r*cos(a),r*sin(a),z,.6,.6,.62,'Münsterstein hell')
        c = a+pi/4
        for j,z in enumerate(stufen):
            p,q = [(weit(z)*cos(t),weit(z)*sin(t),z) for t in (a,c)]
            b.tube(p,q,.3-.02*j,'Maßwerk',n=4)
            if j+1 < len(stufen):
                # A ring of tracery in each field of the spire.
                m,h = (z+stufen[j+1])/2,stufen[j+1]-z
                w = weit(m)*cos(pi/8)
                f = Wand(b,0,0,a+pi/8+pi/2,w)
                s = min(.42*h,.8*w*.4142)
                f.ring(kreis(0,m,s,8),kreis(0,m,.62*s,8),.14,'Maßwerk',-.14)
    lathe(b,0,0,[(spitze-.5,.5),(spitze+.1,.5),(spitze+.5,1.15),(spitze+.9,.4),(spitze+1.4,.8),(spitze+1.8,.3),(spitze+2.6,.06)],
          'Münsterstein hell',8,pi/8)


def strebebogen(b,x,w=1.05):
    """Flying buttress from the pinnacled pier of the aisle to the wall of the nave."""
    p0,p1,z0,z1 = -16.6,-6.4,13.2,20.4
    unten = [(p1+(p0-p1)*(1-cos(pi*i/12)),z0-1.6+(z1-z0-.2)*sin(pi*i/12)) for i in range(7)][::-1]
    lines = [(p0,z0+.9),(p1,z1)]+[(y,z) for y,z in unten[::-1]]
    n = len(lines)
    vs = [(x+s*w/2,y,z) for s in (-1,1) for y,z in lines]
    b.add(vs,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],MH)


def langhaus(b):
    """Five bays with chapels between the buttresses, a clerestory and a steep roof."""
    x0,x1 = -48.,-7.5
    joch = (x1-x0)/5
    c,l = (x0+x1)/2,x1-x0
    b.block(c,0,5.4,l,33.,10.8,M)
    b.block(c,0,11.,l,12.8,22.,M)
    for s in (-1,1):
        # Aisle roofs lean against the nave.
        f = Wand(b,c,0,0 if s < 0 else pi,16.5)
        b.face([f.at(-l/2,10.6,.7),f.at(l/2,10.6,.7),f.at(l/2,15.4,-10.2),f.at(-l/2,15.4,-10.2)],'Kirchendach')
        f.bar(0,10.1,l,.6,.8,'Maßwerk')
        f.bar(0,0,l,1.2,.4,MD)
        g = Wand(b,c,0,0 if s < 0 else pi,6.4)
        g.bar(0,21.2,l,.8,.6,'Maßwerk')
        for i in range(5):
            u = -l/2+(i+.5)*joch
            if s < 0:
                maßwerk(f,u,2.2,4.3,7.2,lights=3)
            maßwerk(g,u,15.6,4.2,5.4,lights=3)
        for i in range(6):
            u = -l/2+i*joch
            pfeiler(f,u,1.5,((7.,2.7),(12.4,2.2)))
            fiale(b,*f.at(u,0,1.)[:2],11.6,1.7,9.6)
            g.bar(u,15.2,1.1,6.2,.6,M)
            fiale(b,*g.at(u,0,.4)[:2],20.,1.1,6.)
    for i in range(6):
        strebebogen(b,x0+i*joch)
    dachfirst(b,x0-.2,x1+.1,7.4,21.8,36.)


def dachfirst(b,x0,x1,half,z0,z1,m='Kirchendach'):
    """Gabled roof along the axis of the church."""
    for s in (-1,1):
        side = [(x0,s*half,z0),(x1,s*half,z0),(x1,0,z1),(x0,0,z1)]
        b.face(side if s < 0 else side[::-1],m)
    b.tube((x0,0,z1),(x1,0,z1),.22,'Maßwerk',n=5)
    for x,s in ((x0,-1),(x1,1)):
        b.face([(x,-half*.92,z0),(x,half*.92,z0),(x,0,z1-.6)][::s],M)


def chor(b):
    """The choir: two bays and five sides of an octagon, with tall windows between slender buttresses."""
    x0,x1,r = -65.,-48.,6.4
    def rand(k,z):
        return [(x1,-k,z),(x0,-k,z)]+[(x0-k*sin(t),-k*cos(t),z) for t in (pi/8+i*pi/4 for i in range(4))]+[(x0,k,z),(x1,k,z)]
    def mantel(p,q,m):
        for i in range(len(p)-1):
            b.face([p[i+1],p[i],q[i],q[i+1]],m)
    mantel(rand(r,0.),rand(r,20.8),M)
    mantel(rand(r+.6,20.),rand(r+.6,20.9),'Maßwerk')
    eave = rand(r+1.,20.8)
    first = (x0,0,34.)
    b.face([eave[1],eave[0],(x1,0,34.),first],'Kirchendach')
    b.face([eave[-1],eave[-2],first,(x1,0,34.)],'Kirchendach')
    for i in range(1,6):
        b.face([eave[i+1],eave[i],first],'Kirchendach')
    b.tube((x0,0,34.),(x1,0,34.),.22,'Maßwerk',n=5)
    b.vertical(x0,0,33.8,38.4,.16,'Gold',.05,6)
    rim = rand(r,0.)
    for i in range(1,6):
        (x,y,_),(u,v,_) = rim[i],rim[i+1]
        a = atan2(y-v,x-u)
        f = Wand(b,(x+u)/2,(y+v)/2,a)
        if f.c > -.5:
            maßwerk(f,0,4.4,2.9,13.8,lights=2)
    f = Wand(b,(x0+x1)/2,0,0,r)
    for u in (-4.3,4.3):
        maßwerk(f,u,4.4,3.6,13.8,lights=3)
    for x,y,t in [(x1-8.5,-r,-pi/2)]+[(p[0],p[1],atan2(p[1],p[0]-x0)) for p in rim[1:7]]:
        u,v = x+1.5*cos(t),y+1.5*sin(t)
        lathe(b,u,v,[(0,1.5),(9.,1.3),(17.4,1.05)],M,4,t+pi/4)
        fiale(b,u,v,17.,1.35,9.6)
    # The low sacristy on the north side.
    b.block(-55.,-10.4,4.2,11.,8.,8.4,M)
    b.face([(-61.,-14.9,8.2),(-49.,-14.9,8.2),(-49.,-6.4,13.6),(-61.,-6.4,13.6)],'Kirchendach')
    b.face([(-60.5,-14.4,8.2),(-60.5,-6.4,13.4),(-60.5,-6.4,8.2)],M)
    f = Wand(b,-55.,0,0,14.4)
    for u in (-3.4,0,3.4):
        maßwerk(f,u,2.4,1.7,4.4,lights=1)


def am_muenster(x,y,z=0.):
    """A point by the Minster, in its own metres."""
    return *dreh(*MÜNSTER,ACHSE,x*MASS,y*MASS),boden(*MÜNSTER)+z*MASS


def muenster():
    for bauen,label in ((langhaus,'Langhaus'),(chor,'Chor'),(muensterturm,'Turm'),(muensterhelm,'Helm')):
        b = city_parts()
        bauen(b)
        b.draw('Münster • '+label,*MÜNSTER,boden(*MÜNSTER)-.02,ACHSE).scale = (MASS,)*3
    plots.reserve(*dreh(*MÜNSTER,ACHSE,-32.*MASS,0),88*MASS,38*MASS,ACHSE,fixed=True)


# --- River and ground --------------------------------------------------------------------

def mass(d):
    """Height of a grown-up. The near bank is drawn larger than the old town."""
    return (.2+.55*weich((-d-7.)/31.))*stadt.size(d)


def laengen(line):
    out = [0.]
    for p,q in zip(line,line[1:]):
        out.append(out[-1]+hypot(q[0]-p[0],q[1]-p[1]))
    return out


TIEF = min(range(len(AUSSEN)),key=lambda i:AUSSEN[i][1])
WEG = laengen(AUSSEN)


def am_ufer(s,off=0.):
    """A point off metres inland on the outer bank, and the heading of the bank. s counts the metres downstream from the
    place nearest to the viewer."""
    s += WEG[TIEF]
    i = min(len(WEG)-2,max(0,next((i for i,w in enumerate(WEG) if w > s),len(WEG)-1)-1))
    (x,d),(u,v) = AUSSEN[i],AUSSEN[i+1]
    t,a = (s-WEG[i])/(WEG[i+1]-WEG[i]),atan2(v-d,u-x)
    return *dreh(x+(u-x)*t,d+(v-d)*t,a,0,-off),a


def schnitte(line,profil):
    """Paths along a line. profil(x, d) lists (metres to the right, height), or None and a lift for the ground itself."""
    rows = []
    for (x,d),(p,q),(u,v) in zip(line,[line[0],*line],[*line[1:],line[-1]]):
        l = hypot(u-p,v-q)
        rows.append([])
        for o,z,*lift in profil(x,d):
            X,D = x+o*(v-q)/l,d-o*(u-p)/l
            rows[-1].append((X,D,boden(X,D)+sum(lift) if z is None else z))
    return [list(p) for p in zip(*rows)]


group('10  •  Aare')


def aare():
    """Milky green water from the glaciers. Paler streaks follow the current round the bend."""
    def welle(x,d):
        return pegel(d)+.008*sin(1.3*x+1.9*d+.7*sin(.8*x+.9*d))+.005*sin(2.3*x+4.4*d+.7*cos(1.9*d))
    ob,X,D = gelaende('Inlet',np.arange(-20.,49.,.46),np.arange(-46.4,41.,.43),welle,
                      lambda x,d:(feld_i(x,d) < .42)&(draussen(x,d) < .42),'Fjord')
    best,weg,s = np.full(X.shape,1e9),np.zeros(X.shape),0.
    for (a,b),(p,q) in zip(INNEN,INNEN[1:]):
        l = hypot(p-a,q-b)
        t = np.clip(((X-a)*(p-a)+(D-b)*(q-b))/(l*l),0.,1.)
        r = np.hypot(X-a-t*(p-a),D-b-t*(q-b))
        best,weg = np.where(r < best,r,best),np.where(r < best,s+t*l,weg)
        s += l
    innen,aussen = np.maximum(0.,-feld_i(X,D)),np.maximum(0.,-draussen(X,D))
    quer = innen/np.maximum(innen+aussen,.01)
    quer = quer+.016*np.sin(.8*weg+5.*quer)*np.sin(pi*quer)
    ob.data.attributes.new('Strom','FLOAT_VECTOR','POINT').data.foreach_set(
        'vector',np.stack((.21*weg,24.*quer,0.*weg),1).astype(np.float32).ravel())
    ob.data.attributes.new('Seicht','FLOAT','POINT').data.foreach_set(
        'value',np.exp(-np.minimum(innen,aussen)/.7).astype(np.float32))
    g = bd._Graph(material('Fjord'))
    lauf = g.node('Attribute',attribute_name='Strom').outputs['Vector']
    def faden(scale,detail,shift,low,high):
        at = g.node('VectorMath',lauf,(shift,shift,shift),operation='ADD').outputs[0]
        return g.node('MapRange',g.node('TexNoise',at,None,scale,detail,.62).outputs[0],low,high,0.,1.).outputs[0]
    ton = g.blend(faden(.62,4.,0.,.32,.68),color('178577'),color('5cc4ae'))
    ton = g.blend(g.math('MULTIPLY',faden(2.1,4.,7.,.52,.72),.42),ton,color('b4ead9'))
    ton = g.blend(g.math('MULTIPLY',g.node('Attribute',attribute_name='Seicht').outputs['Fac'],.5),ton,color('93cfae'))
    g.set(g.bs.inputs['Base Color'],ton)
    g.bs.inputs['Metallic'].default_value = 0.
    g.bs.inputs['Roughness'].default_value = .2
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .02


aare()

group('11  •  Ufer')
HANG = (0.,0.),(0.,.27),(.27,.31),(.27,.5),(.52,.6),(.52,.76),(.8,.985),(.84,1.),(1.,1.)


def am_hang(k,s):
    """A point on the slope below the old town. k is a place in KANTE, s the share of the way down to the river."""
    i = min(len(KANTE)-2,int(k))
    (x,d),(u,v) = ([a[e]+(b[e]-a[e])*(k-i) for e in (0,1)] for a,b in ((line[i],line[i+1]) for line in (KANTE,INNEN)))
    for (s0,f0),(s1,f1) in zip(HANG,HANG[1:]):
        if s0 < s1 and s <= s1:
            f = f0+(f1-f0)*max(0.,s-s0)/(s1-s0)
            break
    top,low = boden(x,d),ufer(v)
    return x+(u-x)*s,d+(v-d)*s,top+(low-top)*f,atan2(KANTE[i+1][1]-KANTE[i][1],KANTE[i+1][0]-KANTE[i][0])


def bei(x):
    """The place in KANTE where the edge of the plateau passes x, on the side of the viewer."""
    i = next(i for i in range(30,len(KANTE)-1) if KANTE[i+1][0] >= x)
    return i+(x-KANTE[i][0])/(KANTE[i+1][0]-KANTE[i][0])


STUFEN = [[] for _ in HANG]
for (x,d),(u,v) in zip(KANTE,INNEN):
    top,low = boden(x,d),ufer(v)
    for path,(s,f) in zip(STUFEN,HANG):
        path.append((x+(u-x)*s,d+(v-d)*s,top+(low-top)*f))
for name,i,m in (('Worn stone',0,'Stützmauer'),('Bank',1,'Wiese'),('Worn stone',2,'Stützmauer'),('Bank',3,'Wiese'),
                 ('Worn stone',4,'Stützmauer'),('Bank',5,'Böschung'),('Bank',6,'Böschung'),('Gravel',7,'Kies')):
    streifen(name,STUFEN[i:i+2],m)
b = city_parts()
for path in (STUFEN[0],STUFEN[2],STUFEN[4]):
    # Copings on the retaining walls.
    rows = []
    for (x,d,z),(p,q,_),(u,v,_) in zip(path,[path[0],*path],[*path[1:],path[-1]]):
        l = hypot(u-p,v-q)
        if d < 24.:
            rows.append([(x+o*(v-q)/l,d-o*(u-p)/l,z+e) for o,e in ((-.07,-.03),(-.07,.05),(.07,.05),(.07,-.05))])
    streifen(None,[list(r) for r in zip(*rows)],'Quader hell',b)
b.draw('Mauerkronen',0,0,0)

oben = lambda k:(lambda d:pegel(d)+k*stadt.size(d))
streifen('Quay coping',schnitte(INNEN,lambda x,d:((-.2,oben(.42)(d)),(-.2,oben(.66)(d)),(0.,oben(.66)(d)),(0.,oben(-.5)(d)))),
         'Quader')
streifen('Quay coping',schnitte(AUSSEN,lambda x,d:((0.,oben(-.5)(d)),(0.,oben(.66)(d)),(.2,oben(.66)(d)),(.2,oben(.42)(d)))),
         'Quader')


def aussenufer(line,kies,mauer,krone,wiese,breit):
    """The walk on the outer bank, a low wall that rises towards the right, and the ground behind it."""
    def profil(x,d):
        t = weich((x+15.5)/7.)*(1-weich((d-8)/6.))
        low,p = ufer(d),1.05+1.32*t
        rows = [(.18,low),(p,low),(p+.03,low+.38*t+.03),(p+.17,low+.38*t+.03),(p+.17,low+.38*t-.03)]
        return rows+[(p+.17+breit*j/11,None,-.02-.1*(j == 11)) for j in range(1,12)]
    rows = schnitte(line,profil)
    for name,i,j,m in (('Gravel',0,2,kies),('Worn stone',1,3,mauer),('Quay coping',2,5,krone),('Bank',4,16,wiese)):
        streifen(name,rows[i:j],m)


def luft(tone,**look):
    """Ground with the haze of the city around it."""
    return bd._matter(tone,stadt.haze,stadt.sky,**look)


nah = next(i for i,(x,d) in enumerate(AUSSEN) if x < 0 and d < 13.)
fern = next(i for i,(x,d) in enumerate(AUSSEN) if x < 3.)
aussenufer(AUSSEN[nah:],'Kies','Stützmauer','Quader hell','Wiese',7.)
aussenufer(AUSSEN[fern:nah+1],luft('c9bfa4'),luft('a39f88'),luft('b9b6a2'),luft('728a50',shade=.72,grain=.9),4.6)
gelaende('Bank',np.arange(-44.,60.,.8),np.arange(-76.,14.,.8),lambda x,d:boden(x,d)-.05,lambda x,d:draussen(x,d) > 5.6,'Wiese',True)
streifen('Road bed',schnitte(zwischen(KANTE,lambda x,d:d < 25),lambda x,d:((-2.6,None,-.03),(-1.8,None,-.02),(-.9,None),(0.,None))),
         'Pflaster')
gelaende('Road bed',np.arange(-10.,40.,.6),np.arange(-1.,14.,.5),lambda x,d:boden(x,d)-.05,lambda x,d:stadtein(x,d) > 2.,'Pflaster',
         True)

group('12  •  Altstadt')


def zeile(name,line,sign,off,seed,*,k=.5,size=(1.75,2.6),floors=(4,5),detail=2,walm=0.,rows=(1,2),jitter=0.,tief=.5,blumen=0.,
          walls=SANDSTEIN,laeden=('Laden grün','Laden grau',None,None),fest=False,gleich=.03):
    """A terrace of houses beside a line. sign is 1 on its left, and they look towards the line."""
    b,r = city_parts(),Random(seed)
    s,step,wand,ton = 0.,0.,None,None
    way = fein(line,.2)
    weg = laengen(way)
    def at(s):
        i = next((i for i,l in enumerate(weg) if l > s),len(way)-1)
        t = (s-weg[i-1])/max(1e-6,weg[i]-weg[i-1])
        return [way[i-1][e]+(way[i][e]-way[i-1][e])*t for e in (0,1)]
    while True:
        step = .014-step                        # Neighbours never share a plane.
        p = at(s)
        m = k*stadt.size(p[1])
        w,q = size[0]*m*r.uniform(.84,1.2),size[1]*m*r.uniform(.97,1.03)
        rest = weg[-1]-s
        if rest < .62*size[0]*m:
            break
        if rest < 1.62*size[0]*m:
            w = rest
        e = at(min(weg[-1]-1e-4,s+w))
        a = atan2(e[1]-p[1],e[0]-p[0])
        x,d = dreh(*p,a,w/2,sign*(off+q/2+step+r.uniform(0,jitter)))
        z = boden(x,d)+step
        wand = r.choice([m for m in walls if m != wand])
        ton = r.choice([m for m in ZIEGEL if m != ton])
        if plots.reserve(x,d,w-.06,q,a,fixed=fest):
            haus(b,x,d,a+(pi if sign < 0 else 0),w-.004,q,m*(1+r.uniform(-gleich,gleich)),r,floors=r.choice(floors),wall=wand,
                 tiles=ton,bays=max(2,round(w/(.62*m))),slope=r.uniform(.98,1.1),walm=1 if r.random() < walm else 0,
                 rows=r.choice(rows),detail=detail,laden=r.choice(laeden),z=z,tief=tief,blumen=blumen)
        s += w+.004
    b.draw(name,0,0,0)


muenster()
for x,d,w,l in ((3.9,1.6,2.9,5.),(4.6,4.6,2.2,2.2)):
    plots.reserve(x,d,w,l,fixed=True)           # The square at the head of the bridge.
zeile('Postgasse',zwischen(fein(KANTE,.2),lambda x,d:d < 13.4 and x < 2.5),1,.34,5,blumen=.5,fest=True)
zeile('Hodlerstrasse',zwischen(fein(KANTE,.2),lambda x,d:x > 5.45 and d < 14),1,.34,9,blumen=.25,fest=True,size=(1.9,2.7))


def zifferblatt(f,u,z,r):
    """A dial in blue, red and gold with twelve plain marks and two hands."""
    for k,out,m in ((1.08,.2,'Gold'),(1.,.26,'Zifferblau'),(.7,.32,'Gold'),(.65,.38,'Zifferrot'),(.24,.5,'Gold')):
        f.flat(kreis(u,z,k*r,24)[:-1],out,m)
    for i in range(12):
        c,s = cos(i*pi/6),sin(i*pi/6)
        f.flat([(u+r*(p*c-q*s),z+r*(p*s+q*c)) for p,q in ((.76,-.035),(.94,-.035),(.94,.035),(.76,.035))],.34,'Gold')
    for t,l,w in ((2.35,.9,.05),(.5,.6,.07)):
        c,s = cos(t),sin(t)
        f.flat([(u+r*(p*c-q*s),z+r*(p*s+q*c)) for p,q in ((-.2,-w),(l-.1,-w),(l,0),(l-.1,w),(-.2,w))],.58,'Gold')


def zytglogge(x,d,a,k=.081):
    """The clock tower: a square shaft, wide eaves under a steep tiled roof, and a lantern with the bells."""
    b,w = city_parts(),10.6
    b.block(0,0,12.6,w,w,27.2,'Zytglogge')
    for g in range(4):
        f = Wand(b,0,0,g*pi/2,w/2)
        f.bar(0,-1.,w+.5,2.2,.4,'Quader dunkel')
        for s in (-1,1):
            for i in range(13):
                f.bar(s*(w/2-(.8,.6)[i%2]),1.2+1.92*i,(1.6,1.2)[i%2],1.9,.16,'Quader')
        for z in (8.7,14.9):
            f.bar(0,z,w+.7,.5,.45,'Quader hell')
        if g%2:
            for z in (3.4,10.6,16.6,21.4):
                for u in (-2.1,2.1):
                    f.flat(rund(u,z,1.5,2.7),.06,'Quader hell')
                    f.flat(rund(u,z+.2,1.1,2.3),.12,'smoke' if z < 20 else 'honey')
            continue
        f.flat(rund(0,0,5.6,7.6,8),.08,'Quader hell')
        f.flat(rund(0,0,4.6,7.,8),.14,'Öffnung')
        for u in (-2.8,0,2.8):
            f.flat(rund(u,10.4,1.7,3.2),.06,'Quader hell')
            f.flat(rund(u,10.6,1.2,2.8),.12,'honey')
        f.flat([(-4.5,15.8),(4.5,15.8),(4.5,25.2),(-4.5,25.2)],.05,'Putz ocker')
        zifferblatt(f,0,20.5,3.9)
    dachring = lambda h,z:[(s*h,t*h,z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    b.face(dachring(7.2,25.8)[::-1],'Holz dunkel')
    rings(b,[dachring(h,z) for z,h in ((25.8,7.25),(26.2,7.3),(28.6,5.4),(33.,3.9),(39.6,1.85))],'Ziegel 4',False)
    for g in range(4):
        # A dormer on every side of the roof.
        f = Wand(b,0,0,g*pi/2,4.6)
        f.raised([(-1.,29.6),(1.,29.6),(1.,31.9),(0,33.2),(-1.,31.9)],.35,'Zytglogge',-1.)
        f.flat(rund(0,30.,1.1,1.9),.42,'Öffnung')
        for s in (-1,1):
            b.face([f.at(0,33.5,.6),f.at(0,33.5,-1.3),f.at(s*1.4,31.6,-1.3),f.at(s*1.4,31.6,.6)][::s],'Ziegel 4')
    b.block(0,0,39.7,4.4,4.4,.5,'Quader hell')
    for s in (-1,1):
        for t in (-1,1):
            b.block(1.45*s,1.45*t,42.,.5,.5,4.4,'Putz ocker')
    lathe(b,0,0,[(40.6,1.),(41.4,.92),(42.4,.55),(42.9,.2)],'Gold',10)
    b.block(0,0,44.2,4.3,4.3,.4,'Quader hell')
    rings(b,[dachring(h,z) for z,h in ((44.4,2.5),(45.6,1.7),(53.4,.09))],'Ziegel 4')
    lathe(b,0,0,[(53.,.16),(53.6,.42),(54.2,.42),(54.8,.08),(57.,.05)],'Gold',8)
    b.draw('Zytglogge',x,d,boden(x,d)-.02,a).scale = (k,)*3


zytglogge(4.55,4.6,radians(33.))


def nydegg(x,d,a,k=.084):
    """Small church at the lower end of the old town, with one slender spire."""
    b = city_parts()
    l,w,h = 21.,11.,10.
    b.block(l/2,0,h/2-1.5,l,w,h+3.,'Quader')
    for s in (-1,1):
        side = [(-.4,s*(w/2+.7),h-.5),(l+.3,s*(w/2+.7),h-.5),(l+.3,0,h+8.6),(-.4,0,h+8.6)]
        b.face(side[::1 if s < 0 else -1],'Ziegel 4')
        f = Wand(b,l/2,0,0 if s < 0 else pi,w/2)
        for i in range(4):
            maßwerk(f,(i-1.5)*5.,2.2,1.9,6.4)
            f.bar((i-2)*5.,0,.8,7.8,1.,'Quader')
    for u,t in ((0,-1),(l,1)):
        b.face([(u,-t*w/2,h-.3),(u,t*w/2,h-.3),(u,0,h+8.2)],'Quader')
    r = .46*w
    lathe(b,l,0,[(-3.,r),(h-.6,r)],'Quader',8,pi/8)
    lathe(b,l,0,[(h-.8,1.12*r),(h+7.4,.1)],'Ziegel 4',8,pi/8)
    t = 5.6
    b.block(2.2,-6.4,11.,t,t,28.,'Quader')
    for z in (8.,16.4,24.8):
        b.block(2.2,-6.4,z,t+.7,t+.7,.45,'Quader hell')
    for g in range(4):
        f = Wand(b,2.2,-6.4,g*pi/2,t/2)
        maßwerk(f,0,17.8,2.1,5.6,'Schallladen')
        f.flat(kreis(0,13.2,1.25,14)[:-1],.1,'opal')
        f.ring(kreis(0,13.2,1.5,14),kreis(0,13.2,1.2,14),.16,'Gold')
        f.raised([(-t/2,25.),(t/2,25.),(0,29.6)],.05,'Quader',-.3)
    lathe(b,2.2,-6.4,[(25.2,.7*t),(29.,.36*t),(47.,.07)],'Kupfer',8,pi/8)
    b.vertical(2.2,-6.4,46.8,49.4,.12,'Gold',.05,5)
    b.draw('Nydeggkirche',x,d,boden(x,d),a).scale = (k,)*3
    plots.reserve(*dreh(x,d,a,.8,-.1),2.,1.4,a,fixed=True)


nydegg(-8.7,15.6,-.3)


def bundeshaus(x,d,a,k=.062):
    """The Federal Palace: a domed hall between two long wings, all of green-grey sandstone."""
    b = city_parts()
    def riegel(x0,x1,y,h,n,floors,dach_=2.6):
        c,l = (x0+x1)/2,x1-x0
        b.block(c,y+9.,h/2-2.,l,18.,h+4.,'Quader')
        for g in (0,1,3):
            f = Wand(b,c,y+9.,g*pi/2,(l if g%2 else 18.)/2)
            wide = 18. if g%2 else l
            f.bar(0,h-.9,wide+1.2,1.,.7,'Quader hell')
            f.bar(0,.36*h,wide+.8,.5,.4,'Quader hell')
            m = n if g == 0 else 4
            for j in range(floors):
                z = h*(j+.24)/floors
                for i in range(m):
                    u = (i+.5-m/2)*wide/m
                    f.flat(rund(u,z-.3,.62*wide/m,.68*h/floors),.08,'Quader hell')
                    f.flat(rund(u,z,.44*wide/m,.56*h/floors),.16,'honey' if (3*i+5*j+int(x0))%5 == 0 else 'smoke')
        rings(b,[[(c+s*(l/2+.9-t),y+9.+r*(9.9-t),z) for s,r in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,t in
                 ((h,0.),(h+dach_,5.4),(h+dach_+.5,6.4))],'Blech')
    for s in (-1,1):
        for x0,x1,y,h,n,floors in ((19.,78.,4.,19.,15,4),(78.,98.,2.,22.,5,4)):
            riegel(*sorted((s*x0,s*x1)),y,h,n,floors)
        # A square turret with its own small dome beside the hall.
        b.block(s*16.4,2.,15.,7.4,7.4,34.,'Quader')
        f = Wand(b,s*16.4,2.,0,3.7)
        for z in (3.,11.,19.,26.):
            f.flat(rund(0,z,3.2,5.4),.1,'Quader hell')
            f.flat(rund(0,z+.3,2.3,4.6),.18,'smoke')
        b.block(s*16.4,2.,32.3,8.6,8.6,.9,'Quader hell')
        lathe(b,s*16.4,2.,[(32.6,3.7),(34.4,3.6)],'Quader hell',12)
        lathe(b,s*16.4,2.,[(34.4,3.9),(36.4,3.6),(38.6,2.5),(40.,1.1),(41.,.5),(43.6,.06)],'Kupfer',12)
    b.block(0,9.,12.,29.,27.,28.,'Quader')
    f = Wand(b,0,9.,0,13.5)
    f.bar(0,8.6,29.6,.9,.7,'Quader hell')
    f.bar(0,22.6,30.4,1.2,1.,'Quader hell')
    for i in range(7):
        u = (i-3)*3.9
        f.flat(rund(u,10.2,3.1,10.6,8),.12,'Quader hell')
        f.flat(rund(u,10.6,2.3,9.8,8),.2,'honey' if i%2 else 'smoke')
        f.flat(rund(u,1.,2.9,6.6),.12,'Quader hell')
        f.flat(rund(u,1.,2.1,6.),.2,'Öffnung')
    f.raised([(-10.,23.8),(10.,23.8),(0,29.4)],1.1,'Quader hell',-1.)
    f.flat([(-7.8,24.4),(7.8,24.4),(0,28.6)],1.16,'Quader')
    b.block(0,9.5,28.,23.,23.,5.,'Quader')
    b.block(0,9.5,30.8,24.2,24.2,.8,'Quader hell')
    lathe(b,0,9.5,[(31.,10.6),(40.6,10.4)],'Quader',16,pi/16)
    lathe(b,0,9.5,[(40.4,11.5),(41.4,11.5)],'Quader hell',16,pi/16)
    for i in range(16):
        f = Wand(b,0,9.5,i*pi/8,10.35)
        if f.c > -.3:
            f.flat(rund(0,33.,2.3,5.8),.1,'Quader hell')
            f.flat(rund(0,33.3,1.6,5.),.18,'honey')
    profil = [(41.4,11.1),(44.4,10.7),(48.4,9.2),(52.,6.7),(54.6,3.9),(56.,2.3)]
    lathe(b,0,9.5,profil,'Kupfer',24)
    for i in range(12):
        # Ribs, partly gilded on the real dome.
        t = i*pi/6
        for (z,r),(w,q) in zip(profil,profil[1:]):
            b.tube(((r+.1)*cos(t),9.5+(r+.1)*sin(t),z),((q+.1)*cos(t),9.5+(q+.1)*sin(t),w),.26,'Gold' if i%2 else 'Kupfer',n=4)
    lathe(b,0,9.5,[(55.8,3.),(56.6,3.)],'Quader hell',12)
    lathe(b,0,9.5,[(56.6,1.9),(60.4,1.8)],'honey',8)
    lathe(b,0,9.5,[(60.4,2.3),(61.,2.2),(62.6,.5),(63.2,.2)],'Kupfer',12)
    b.vertical(0,9.5,63.,66.4,.16,'Gold',n=5)
    b.block(0,9.5,65.2,1.9,.3,.34,'Gold')
    b.draw('Bundeshaus',x,d,.4,a).scale = (k,)*3
    plots.reserve(*dreh(x,d,a,0,.55),12.4,1.5,a,fixed=True)


bundeshaus(13.4,8.8,-.06)


# --- Trees, people and lamps -------------------------------------------------------------

laub,staemme,laternen = {},city_parts(),city_parts()
GRUEN = dict(linde=(0,1,2,3),kastanie=(0,1,1,2),obst=(1,2,3,3),weide=(2,3,4,4),silber=(1,2,6,4))
KLEIDER = 'c8503c','f0e6d2','3f6d8f','d9a23c','6f8f5a','8d6b94','2f3a4a','e3a08c'
HAUT = 'ebad87','d99a72','c1845a','a36643'
HAAR = '49342a','322a23','c9a279','8a6a4c'


def bueschel(c,p,w,r,tones,n,size=.13):
    """A dark heart of foliage under a skin of loose leaves."""
    rows = []
    for i,(z,k) in enumerate(((-.78,.44),(-.24,.84),(.42,.78),(.84,.34))):
        ring = [2*pi*(j+.31*i)/6 for j in range(6)]
        rows.append([p+Vector((cos(t)*(q:=w*k*r.uniform(.86,1.08)),sin(t)*q,.86*w*z)) for t in ring])
    rings(c,rows,f'Blatt {tones[0]}')
    for j in range(n):
        t,z = 2.4*j+r.uniform(-.4,.4),r.uniform(-.8,1.)
        q = sqrt(1-z*z)
        ray = Vector((q*cos(t),q*sin(t),z))
        at = p+Vector((ray.x,ray.y,.86*z))*w*r.uniform(.82,1.14)
        u = ray.orthogonal().normalized()
        v,s = ray.cross(u),r.uniform(0,2*pi)
        long = (u*cos(s)+v*sin(s))*w*size*r.uniform(1.2,1.9)
        flat = (v*cos(s)-u*sin(s)+ray*r.uniform(-.8,.8))*w*size
        c.face([at-long,at-flat,at+long,at+flat],f'Blatt {tones[r.choice((1,2,2,3,3) if z > .1 else (0,1,1,2))]}')


def baum(x,d,h,kind='linde',n=11,leaves=60,z=None,group='Lime trees',size=.14,breit=1.):
    z = boden(x,d) if z is None else z
    c = laub.setdefault(group,city_parts())
    r = Random(round(x*317)+round(d*1291))
    span = TreeSpan(x,d,z,c)
    fork = Vector((x+.03*h,d,z+.36*h))
    staemme.tube((x,d,z-.05),fork,.034*h,'Rinde',.02*h,n=6)
    for i in range(n):
        a,t = 2.4*i+r.uniform(-.2,.2),i/max(1,n-1)
        out = breit*h*.25*sqrt(max(0.,1-(1.7*t-.62)**2))*r.uniform(.8,1.12) if t < .93 else 0.
        p = Vector((x+out*cos(a),d+out*sin(a),z+h*(.47+.4*t)))
        if i < 7:
            staemme.tube(fork,p,.013*h,'Rinde',.004*h,n=3)
        bueschel(c,p,h*r.uniform(.14,.19),r,GRUEN[kind],leaves,size)
    span.finish()


def busch(x,d,w,kind='linde',leaves=26,z=None,group='Bank scrub'):
    z = boden(x,d) if z is None else z
    c = laub.setdefault(group,city_parts())
    span,r = TreeSpan(x,d,z,c),Random(round(x*213)+round(d*911))
    a = r.uniform(0,2*pi)
    for i,(o,k) in enumerate(((.1,.78),(.62,.56),(.7,.48))[:1 if w < .25 else 3]):
        bueschel(c,Vector((x+o*w*cos(a+2.3*i),d+o*w*sin(a+2.3*i),z+.62*k*w)),k*w,r,GRUEN[kind],leaves,.2)
    span.finish()


def trauerweide(x,d,h,lean=0.,z=None,straehnen=110):
    """Weeping willow. Its strands hang down almost to the water."""
    z = boden(x,d) if z is None else z
    c,r = laub.setdefault('Riverside avenue',city_parts()),Random(round(x*91)+round(d*57))
    span = TreeSpan(x,d,z,c)
    X,D = x+lean*h*cos(.6),d+lean*h*sin(.6)
    staemme.tube((x,d,z-.05),(X,D,z+.5*h),.045*h,'Rinde',.026*h,7)
    for i in range(9):
        a,w = 2.4*i,h*.27*sqrt((i+.5)/9)
        p = Vector((X+w*cos(a),D+w*sin(a),z+h*(.84-.9*(w/h)**1.5)))
        staemme.tube((X,D,z+.48*h),p,.016*h,'Rinde',.006*h,n=4)
        bueschel(c,p,.15*h,r,GRUEN['weide'],34,.15)
    for i in range(straehnen):
        a,w = 2.4*i+r.uniform(-.2,.2),h*r.uniform(.2,.43)
        aus,q = Vector((cos(a),sin(a),0)),Vector((-sin(a),cos(a),0))
        p = Vector((X+w*cos(a),D+w*sin(a),z+h*(.98-1.15*(w/h)**1.5)))
        m = r.choice(GRUEN['weide'][1:])
        for j in range(r.randint(6,10)):
            e = p-Vector((0,0,.062*h))+aus*r.uniform(-.008,.014)*h+q*r.uniform(-.012,.012)*h
            s = q*.017*h*(1-.05*j)+aus*r.uniform(-.008,.008)*h
            c.face([p-s*.6,e-s,e+s,p+s*.6],f'Blatt {m if j%3 else r.choice(GRUEN["weide"])}')
            p = e
    span.finish()


def mensch(b,x,d,z,h,r,hemd=None):
    """Somebody on foot, h tall."""
    a,hose,haut = r.uniform(0,2*pi),r.choice(('293445','443b3a','4a595f','c9b79a')),r.choice(HAUT)
    for s in (-.055,.055):
        b.tube((x+s*h*cos(a),d+s*h*sin(a),z),(x+.5*s*h*cos(a),d+.5*s*h*sin(a),z+.45*h),.041*h,hose,n=4)
    b.vertical(x,d,z+.39*h,z+.81*h,.105*h,hemd or r.choice(KLEIDER),.138*h,n=6)
    b.vertical(x,d,z+.81*h,z+.95*h,.06*h,haut,.083*h,n=6)
    b.vertical(x,d,z+.915*h,z+h,.093*h,r.choice(HAAR),.062*h,n=6)


def gruppe(b,x,d,z,n,h,r):
    a = r.uniform(0,2*pi)
    for j in range(n):
        o = (j-(n-1)/2)*.42*h
        mensch(b,x+o*cos(a),d+o*sin(a),z,h*r.uniform(.9,1.1)*(r.uniform(.64,1.) if j > 1 else 1.),r)


def leute(name,seed,groups,h=None):
    b,r = city_parts(),Random(seed)
    for x,d,z,n in groups:
        gruppe(b,x,d,z,n,h or mass(d),r)
    b.draw(name,0,0,0)


def schirm(b,x,d,z,h,w,m):
    """Parasol with a pale valance."""
    b.vertical(x,d,z,z+h,.018*h,'Lack weiß',n=5)
    lathe(b,x,d,[(z+.76*h,w),(z+.8*h,1.01*w)],'Lack weiß',8)
    lathe(b,x,d,[(z+.8*h,1.02*w),(z+1.02*h,.05*w)],m,8)


def laterne(x,d,z=0.,h=.9,power=0.):
    """Cast-iron street lamp. All of them share one mesh, and only some carry a real light."""
    b = laternen
    lathe(b,x,d,[(z,.05*h),(z+.1*h,.034*h),(z+.2*h,.018*h),(z+.78*h,.013*h),(z+.8*h,.045*h)],'Eisen',6)
    lathe(b,x,d,[(z+.8*h,.042*h),(z+.92*h,.068*h)],'opal',6)
    lathe(b,x,d,[(z+.92*h,.08*h),(z+.97*h,.035*h),(z+h,.008*h)],'Eisen',6)
    if power:
        ob = lamp('Laterne',xyz(x,d,z+.86*h),power,.1*h,'ffc27c')
        for frame,phase in moments:
            key(ob.data,'energy',power*wache[phase],frame)


def scheinwerfer(name,p,q,power,size,tint='ffc17c'):
    """Floodlight from p towards q, camera-local."""
    ob = lamp(name,xyz(*p),power,size,tint,xyz(*q))
    ob.visible_glossy = False                   # No bright spot on the river.
    for frame,phase in moments:
        key(ob.data,'energy',power*wache[phase],frame)


def gischt(b,x,y,a,l,w,z,t=0.):
    """A sliver of foam, 2l long and 2w wide, lying along the direction a. It thins out as t goes to 1."""
    c,s = cos(a),sin(a)
    b.face([(x-l*c,y-l*s,z),(x+w*s,y-w*c,z),(x+l*c,y+l*s,z),(x-w*s,y+w*c,z)],
           ('Schaum','Schaum leicht','Schaum fein')[min(2,int(3*t))])

# --- Bridges -----------------------------------------------------------------------------

group('13  •  Kornhausbrücke')
K0,K1 = (6.,-4.5),(14.2,-16.)
KR,KL = atan2(K1[1]-K0[1],K1[0]-K0[0]),hypot(K1[0]-K0[0],K1[1]-K0[1])


def kornhaus(u,v=0.):
    """u along the bridge from the pier below the old town towards the viewer's bank, v across."""
    return dreh(*K0,KR,u,v)


def fahrbahn(u):
    return .016+.03*max(0.,u+4.1)


def fachwerkbogen(b,u0,u1,z0,zk,n,rippen=(-.44,.44),stark=1.):
    """Lattice arch of steel with posts up to the deck. zk is the height of its upper chord at the crown."""
    c,h = (u0+u1)/2,(u1-u0)/2
    def ober(t):
        return z0+.17*stark+(zk-z0-.17*stark)*(1-t*t)
    def unter(t):
        return z0-.13*stark+(zk-.2*stark-z0+.13*stark)*(1-t*t)
    ts = [2*i/n-1 for i in range(n+1)]
    for y in rippen:
        for s,t in zip(ts,ts[1:]):
            p,q = c+h*s,c+h*t
            for f in (ober,unter):
                b.tube((p,y,f(s)),(q,y,f(t)),.036*stark,'Stahl',n=4)
            b.tube((p,y,ober(s)),(q,y,unter(t)),.014*stark,'Stahl',n=3)
            b.tube((p,y,unter(s)),(q,y,ober(t)),.014*stark,'Stahl',n=3)
            b.tube((p,y,unter(s)),(p,y,ober(s)),.017*stark,'Stahl',n=3)
        for t in ts[2:-2:2]:
            u = c+h*t
            z = fahrbahn(u)-.2
            if z-ober(t) > .06:
                b.tube((u,y,ober(t)),(u,y,z),.02*stark,'Stahl',n=4)
    for i,t in enumerate(ts[1:-1]):
        u = c+h*t
        b.tube((u,rippen[0],unter(t)),(u,rippen[1],unter(t)),.014*stark,'Stahl',n=3)
        if i%2:
            b.tube((u,rippen[0],ober(t)),(u,rippen[1],ober(t)),.016*stark,'Stahl',n=3)


def kornhausbruecke():
    b,w = city_parts(),1.16
    u0,u1 = -4.1,KL+15.
    n = round((u1-u0)/.5)
    for i in range(n):
        u,v = u0+(u1-u0)*i/n,u0+(u1-u0)*(i+1)/n
        p,q = fahrbahn(u),fahrbahn(v)
        for y0,y1,h,m in ((-w/2,-.36,.03,'Platten'),(-.36,.36,0.,'Asphalt'),(.36,w/2,.03,'Platten')):
            b.face([(u,y0,p+h),(v,y0,q+h),(v,y1,q+h),(u,y1,p+h)],m)
        for y in (-.36,.36):
            b.face([(u,y,p),(v,y,q),(v,y,q+.03),(u,y,p+.03)][::1 if y > 0 else -1],'Platten')
        for y in (-.25,-.1,.1,.25):
            b.face([(u,y-.009,p+.006),(v,y-.009,q+.006),(v,y+.009,q+.006),(u,y+.009,p+.006)],'Eisen')
        for s in (-1,1):
            # Cornice and a lattice girder under the deck.
            y = s*(w/2+.03)
            b.add([(e,k,z) for e,h in ((u,p),(v,q)) for k,z in ((y,h-.05),(y,h+.04),(s*w/2-.05*s,h+.04),(s*w/2-.05*s,h-.05))],
                  [(0,4,5,1),(1,5,6,2),(3,7,4,0)] if s < 0 else [(0,1,5,4),(1,2,6,5),(3,0,4,7)],'Quader hell')
            y = s*.47
            b.tube((u,y,p-.22),(v,y,q-.22),.02,'Stahl',n=4)
            b.tube((u,y,p-.05),(v,y,q-.22),.011,'Stahl',n=3)
            b.tube((u,y,p-.22),(v,y,q-.05),.011,'Stahl',n=3)
            y = s*(w/2+.01)
            b.tube((u,y,p+.2),(v,y,q+.2),.011,'Stahl',n=4)
            b.tube((u,y,p+.07),(v,y,q+.07),.007,'Stahl',n=3)
            for j in range(4):
                e = u+(v-u)*j/4
                b.vertical(e,y,fahrbahn(e)+.03,fahrbahn(e)+.2,.009 if j == 0 else .0045,'Stahl',n=3)
        b.face([(u,-w/2,p-.05),(u,w/2,p-.05),(v,w/2,q-.05),(v,-w/2,q-.05)],'Stahl')
    fachwerkbogen(b,.42,KL-.42,-2.35,fahrbahn(KL/2)-.2,24)
    for t in (.16,.53,.84):
        u = t*KL
        scheinwerfer('Kornhausbrücke • Bogen',(*kornhaus(u,-1.52),PEGEL+.28),
                     (*kornhaus(u,-.29),fahrbahn(u)-.6),41.,.28,'ffc696')
    fachwerkbogen(b,-3.6,-.42,-1.05,fahrbahn(-2)-.2,8,stark=.7)
    for i in range(2):
        a = KL+.42+i*6.6
        fachwerkbogen(b,a,a+5.76,-1.35,fahrbahn(a+2.9)-.2,14,stark=.8)
    for u,z0,l in ((0.,PEGEL-.7,.84),(KL,PEGEL-.5,.84),(KL+6.6,-2.6,.6),(KL+13.2,-2.6,.6)):
        z1 = fahrbahn(u)
        for z,h,e in ((z0,-2.2-z0,.16),(-2.2,z1+2.15,0.)):
            b.block(u,0,z+h/2,l+e,1.42+e,h,'Quader')
        b.block(u,0,-2.17,l+.24,1.66,.09,'Quader hell')
        for y in (-.82,.82):
            b.block(u,y,(z1-2.1)/2+.1,.5*l,.24,z1+2.3,'Quader hell')
            b.block(u,y,z1+.3,.44*l,.3,.36,'Quader')
            b.block(u,y,z1+.5,.52*l,.37,.06,'Quader hell')
            b.block(u,y,z1+.06,.6*l,.38,.08,'Quader hell')
    b.block(-4.05,0,-.75,.7,1.5,1.5,'Quader')
    b.draw('Kornhausbrücke',*K0,0,KR)


def tram(u0,v,teile=6,sense=1,k=.62):
    """Low red tram. The front looks along the bridge when sense is 1."""
    b = city_parts()
    for i in range(teile):
        u = u0+i*k
        a,z = .03,fahrbahn(u)+.012
        def quad(p,q,y0,y1,h0,h1,m):
            vs = [(u+e*k,v+y*k,z+a*e*k+h*k) for h in (h0,h1) for e,y in ((p,y0),(q,y0),(q,y1),(p,y1))]
            b.add(vs,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],m)
        l = -.49 if i or sense > 0 else -.44
        r = .49
        for w,h0,h1,m in ((.185,.03,.1,'Lack schwarz'),(.2,.1,.27,'Lack rot'),(.19,.27,.48,'Wagenfenster'),(.2,.48,.57,'Lack rot')):
            quad(l,r,-w,w,h0,h1,m)
        for e in (l+.03,-.16,.16,r-.03):
            for y in (-1,1):
                quad(e-.022,e+.022,y*.193-.006,y*.193+.006,.27,.48,'Lack schwarz')
        quad(-.3,.3,-.13,.13,.57,.62,'Blech')
        if i < teile-1:
            quad(.49,.51,-.16,.16,.06,.5,'Lack schwarz')
        for end in ((-1,) if i == 0 else (1,) if i == teile-1 else ()):
            e = l if end < 0 else r
            for w,s,h0,h1,m in ((.175,.07,.06,.25,'Lack rot'),(.17,.05,.25,.47,'Wagenfenster')):
                quad(min(e,e+end*s),max(e,e+end*s),-w,w,h0,h1,m)
            for y in (-.11,.11):
                quad(min(e+end*.07,e+end*.08),max(e+end*.07,e+end*.08),y-.03,y+.03,.13,.18,'opal')
    u,z = u0+k*(teile//2),fahrbahn(u0+k*(teile//2))
    for p,q in (((-.06,.38),(.1,.47)),((.1,.47),(0,.56))):
        b.tube((u+p[0],v,z+p[1]),(u+q[0],v,z+q[1]),.008,'Eisen',n=4)
    b.draw('Tram',*K0,0,KR)


def steinbruecke(name,p,q,z0,z1,boegen,w,tief,*,woelb=0.,brust=.14,nase=0.,k=1.):
    """Stone bridge from p to q, seen with p on the left. boegen lists (centre, span, spring line, rise)."""
    b,l = city_parts(),hypot(q[0]-p[0],q[1]-p[1])
    ober = lambda u:z0+(z1-z0)*u/l+4*woelb*u*(l-u)/(l*l)
    boegen = [(c,s,zk,min(h,ober(c)-.3*k-zk)) for c,s,zk,h in boegen]
    n,felder,rest = 14,[],0.
    for c,s,zk,h in boegen:
        us = [c-s/2*cos(pi*i/n) for i in range(n+1)]
        zs = [zk+h*sin(pi*i/n) for i in range(n+1)]
        felder.append((rest,us[0],tief,tief))
        felder.extend(zip(us,us[1:],zs,zs[1:]))
        rest = us[-1]
    felder.append((rest,l,tief,tief))
    for g in (0,1):
        f = Wand(b,l/2,0,g*pi,w/2)
        s = 1-2*g
        for u,v,lo,li in felder:
            f.flat([(s*(e-l/2),z) for e,z in ((u,lo),(v,li),(v,ober(v)),(u,ober(u)))][::s],0,'Quader')
        for c,t,zk,h in boegen:
            ring = [[(s*(c-l/2)+(t/2+e)*cos(pi*i/n),zk+(h+e)*sin(pi*i/n)) for i in range(n+1)] for e in (.15*k,0.)]
            f.ring(*ring,.03*k,'Quader hell')
        for i in range(16):
            u,v = l*i/16,l*(i+1)/16
            f.raised([(s*(e-l/2),z) for e,z in ((u,ober(u)-.07*k),(v,ober(v)-.07*k),(v,ober(v)),(u,ober(u)))][::s],.05*k,'Quader hell')
            f.raised([(s*(e-l/2),z) for e,z in ((u,ober(u)),(v,ober(v)),(v,ober(v)+brust),(u,ober(u)+brust))][::s],.02*k,'Quader',-.06*k)
            b.face([f.at(s*(e-l/2),ober(e)+brust+.007*k,o) for e,o in ((u,.02*k),(v,.02*k),(v,-.06*k),(u,-.06*k))][::s],'Quader hell')
    for c,s,zk,h in boegen:
        us = [c-s/2*cos(pi*i/n) for i in range(n+1)]
        zs = [zk+h*sin(pi*i/n) for i in range(n+1)]
        for u,v,lo,li in zip(us,us[1:],zs,zs[1:]):
            b.face([(u,w/2,lo),(v,w/2,li),(v,-w/2,li),(u,-w/2,lo)],'Quader dunkel')
        for u,o in ((us[0],1),(us[-1],-1)):
            b.face([(u,-w/2,tief),(u,w/2,tief),(u,w/2,zk),(u,-w/2,zk)][::o],'Quader dunkel')
    for i in range(16):
        u,v = l*i/16,l*(i+1)/16
        b.face([(u,-w/2,ober(u)+.01),(v,-w/2,ober(v)+.01),(v,w/2,ober(v)+.01),(u,w/2,ober(u)+.01)],'Pflaster')
    for (c,s,zk,h),(e,t,*_) in zip(boegen,boegen[1:]) if nase else ():
        # Cutwaters on the piers.
        m,r = (c+s/2+e-t/2)/2,(e-t/2-c-s/2)/2+.04*k
        rings(b,[[(m+o*r,y,z) for o,y in ((-1,-w/2),(0,-w/2-nase),(1,-w/2),(1,w/2),(0,w/2+nase),(-1,w/2))]
                 for z in (tief,zk+.42*h)]+[[(m+o*.2*r,y,zk+.8*h) for o,y in
                 ((-1,-w/2),(0,-w/2-.02),(1,-w/2),(1,w/2),(0,w/2+.02),(-1,w/2))]],'Quader hell')
    b.draw(name,*p,0,atan2(q[1]-p[1],q[0]-p[0]))
    return lambda u,v=0.:(*dreh(*p,atan2(q[1]-p[1],q[0]-p[0]),u,v),ober(u)+.012)


kornhausbruecke()
tram(1.1,-.175)
tram(16.4,.175,sense=-1)
leute('Kornhausbrücke • Passanten',21,[(*kornhaus(u,s*r.uniform(.42,.52)),fahrbahn(u)+.035,r.choice((1,2,2)))
      for r in (Random(3),) for s in (-1,1) for u in (r.uniform(-3.4,24.) for _ in range(20))],.2)
for u,v,tone in ((8.2,.18,'Lack weiß'),(11.6,-.18,'Lack blau'),(13.,.18,'Lack grau')):
    saloon('Auto',*kornhaus(u,v),fahrbahn(u)+tyre_offset(.42),.42,KR+(pi if v > 0 else 0),tone)
for i in range(5):
    for s in (-1,1):
        u = 2.35+4.71*i-.6*(i > 2)
        if abs(u-KL) > .8:
            laterne(*kornhaus(u,s*.53),fahrbahn(u)+.03,.62,9. if (i+s)%2 and i < 3 else 0.)

d = 14.6
nydeggbruecke = steinbruecke('Nydeggbrücke',(-20.7,15.7),(-8.7,13.9),boden(-20.7,15.7)+.03,boden(-8.7,13.9)+.04,
    ((2.35,1.2,ufer(d)+.55,1.),(6.55,5.6,pegel(d)+.2,2.7),(10.55,1.1,ufer(d)+.3,1.25)),.95,pegel(d)-.4,woelb=.12)
d = 6.7
untertor = steinbruecke('Untertorbrücke',(-19.6,7.5),(-9.5,5.9),ufer(d)+.42,ufer(d)+.3,
    ((3.05,2.3,pegel(d)+.12,.8),(5.95,2.4,pegel(d)+.12,.94),(8.75,2.2,pegel(d)+.12,.8)),.6,pegel(d)-.4,woelb=.34,nase=.3,brust=.12,k=.8)
r = Random(8)
leute('Untertor • Passanten',22,[(*untertor(u,r.uniform(-.18,.18)),r.choice((1,2,2))) for u in (r.uniform(.6,9.4) for _ in range(9))],
      .19)
leute('Nydegg • Passanten',23,[(*nydeggbruecke(u,s*r.uniform(.28,.38)),r.choice((1,2,2)))
      for u,s in ((r.uniform(.6,11.4),r.choice((-1,1))) for _ in range(12))],.18)

def kornhausplatz():
    """The square between the bridge and the clock tower, with the tram lines and a painted fountain."""
    gelaende('Open forum',np.arange(1.4,6.8,.4),np.arange(-1.2,8.6,.4),lambda x,d:boden(x,d)+.018,lambda x,d:stadtein(x,d) > .02,
             'Platten',True)
    way = glatt([kornhaus(-3.9),(3.12,-.35),(3.02,.8),(3.2,2.4),(3.5,4.4),(3.7,6.4),(3.8,8.4)],6)
    hoch = lambda o,m:(lambda x,d:((-o,None,m),(o,None,m)))
    streifen('Road bed',schnitte(way,hoch(.36,.026)),'Asphalt')
    for o in (-.25,-.1,.1,.25):
        streifen('Gleise',schnitte(way,lambda x,d:((o-.009,None,.031),(o+.009,None,.031))),'Eisen')
    b,r = city_parts(),Random(4)
    x,d = 4.2,1.75
    z = boden(x,d)+.018
    lathe(b,x,d,[(z,.2),(z+.03,.2),(z+.03,.16),(z+.1,.17)],'Granit',8)
    lathe(b,x,d,[(z+.085,.15),(z+.09,.15)],'cool',8)
    lathe(b,x,d,[(z+.1,.05),(z+.14,.032),(z+.3,.03),(z+.32,.05),(z+.35,.05)],'Zifferblau',8)
    lathe(b,x,d,[(z+.2,.036),(z+.23,.036)],'Gold',8)
    mensch(b,x,d,z+.35,.19,r,'c4281f')
    for i,(x,d) in enumerate(((4.9,2.6),(5.05,3.1),(4.75,3.2))):
        schirm(b,x,d,boden(x,d)+.018,.27,.17,('Tuch rot','Tuch écru')[i%2])
    b.draw('Brunnen und Schirme',0,0,0)
    leute('Kornhausplatz • Passanten',29,[(x,d,boden(x,d)+.02,r.choice((1,2,2,3))) for x,d in
          ((r.choice((r.uniform(2.55,2.75),r.uniform(3.7,5.3))),r.uniform(-.6,4.)) for _ in range(20))],.19)
    for x,d in ((5.15,.35),(5.2,1.35),(2.62,2.9),(2.75,4.2),(5.35,6.3)):
        baum(x,d,r.uniform(.78,.95),'linde',7,30,group='Lime trees',size=.18)
    for x,d in ((3.95,.1),(3.9,3.1),(2.65,1.3)):
        laterne(x,d,boden(x,d)+.018,.5,5.)


kornhausplatz()

group('14  •  Kettensteg')
STEG = am_hang(bei(-2.),1.)[:2],am_ufer(7.6,.25)[:2]


def stegbei(d):
    """Where the footbridge crosses the depth d."""
    (x,y),(u,v) = STEG
    return x+(u-x)*(d-y)/(v-y)


def kettensteg():
    """Slender footbridge on two chains, from the walk below the old town to the walk of the Altenberg."""
    p,q = STEG
    a,l,n = atan2(q[1]-p[1],q[0]-p[0]),hypot(q[0]-p[0],q[1]-p[1]),60
    b = city_parts()
    def an(t):
        """Heading place, deck height, half width and height of a grown-up."""
        m = .2+.5*t**1.3
        return l*t,UFER+.04+.95*t*(1-t)*2,.62*m,m
    kopf = lambda t:2.7*(.3+(an(1)[3]-.3)*t)
    def kette(t):
        return an(t)[1]+.1+(kopf(t)-.1)*abs(2*t-1)**2
    ts = [i/n for i in range(n+1)]
    for i,(s,t) in enumerate(zip(ts,ts[1:])):
        (u,z,w,m),(v,y,e,o) = an(s),an(t)
        b.face([(u,-w,z),(v,-e,y),(v,e,y),(u,w,z)],'Holz grau' if i%2 else 'Holz')
        for k in (-1,1):
            b.add([(u,k*w,z-.16*m),(v,k*e,y-.16*o),(v,k*e,y+.03),(u,k*w,z+.03)],[(0,1,2,3)[::-k]],'Stahl')
            for h,r in ((.62,.028),(.34,.014)):
                b.tube((u,k*w,z+h*m),(v,k*e,y+h*o),r*m,'Stahl',r*o,n=4)
            b.vertical(u,k*w,z,z+.62*m,.022*m,'Stahl',n=4)
            f = k*(w+.05*m)
            b.tube((u,f,kette(s)),(v,k*(e+.05*o),kette(t)),.032*m,'Eisen',.032*o,n=4)
            if kette(s) > z+.7*m:
                b.vertical(u,f,z,kette(s),.012*m,'Eisen',n=3)
            # A chain of alternating lanterns above the handrail for 1 August.
            if i%3 == 1:
                b.vertical(u,k*w,z+.612*m,z+.795*m,.025*m,'Eisen',n=5)
                lampion(b,u,k*w,z+.8*m,.139*m,'Lampion rot' if i%2 else 'Lampion weiß')
                if k < 0 and i%6 == 1:
                    scheinwerfer('Kettensteg • Lampion',(*dreh(*p,a,u,-w),z+1.04*m),
                                 (*dreh(*p,a,u,0.),z),31.*m*m,.17*m)
    for t in (0.,1.):
        u,z,w,m = an(t)
        for k in (-1,1):
            y = k*(w+.1*m)
            b.block(u,y,(z+PEGEL)/2-.2,.5*m,.42*m,z-PEGEL+.5,'Quader')
            b.vertical(u,y,z,z+kopf(t),.085*m,'Stahl',.055*m,8)
            b.block(u,y,z+.12*m,.3*m,.3*m,.24*m,'Quader hell')
            lathe(b,u,y,[(z+kopf(t),.09*m),(z+kopf(t)+.1*m,.09*m),(z+kopf(t)+.24*m,.02*m)],'Stahl',8)
            b.tube((u,y,z+kopf(t)-.05*m),(u+(1 if t else -1)*2.4*m,y,z-.1),.03*m,'Eisen',n=4)
        for h in (.8,.93):
            b.tube((u,-w-.1*m,z+h*kopf(t)),(u,w+.1*m,z+h*kopf(t)),.04*m,'Stahl',n=5)
    b.draw('Kettensteg',*p,0,a)
    b,r = city_parts(),Random(16)
    for i in range(17):
        t = .06+.9*(i+r.uniform(-.3,.3))/17
        u,z,w,m = an(t)
        gruppe(b,*dreh(*p,a,u,r.uniform(-.45,.45)*w),z+.005,r.choice((1,1,2,2,3)),m,r)
    b.draw('Kettensteg • Leute',0,0,0)


kettensteg()

# --- Gardens on the slope ----------------------------------------------------------------

group('15  •  Gärten')
GEMÜSE = ('Blatt 3','Blatt 4'),('Blatt 2','Blatt 3'),('Blatt 6','Blatt 5'),('Blatt 1','Tomate'),('Blatt 3','Sonnenblume'),('Blatt 2','Rose')
beete,blueten = city_parts(),city_parts()


def staude(c,x,d,z,w,h,m):
    """A low bush of six leaves around a tip."""
    a = 1.7*x+2.9*d
    ring = [(x+w*cos(a+i*pi/3),d+w*sin(a+i*pi/3),z+(.5+.1*(i%2))*h) for i in range(6)]
    c.add([(x,d,z+.86*h)]+ring+[(x+.5*w*cos(a+i*pi/3),d+.5*w*sin(a+i*pi/3),z) for i in range(6)],
          [(0,1+i,1+(i+1)%6) for i in range(6)]+[(1+(i+1)%6,1+i,7+i,7+(i+1)%6) for i in range(6)],m)


def beet(x,d,z,a,w,q,k,r):
    """A bed of earth with rows of vegetables or flowers."""
    kasten(beete,x,d,a,w,q,z-.05*k,z+.07*k,'Erde',top=True)
    gruen,bunt = r.choice(GEMÜSE)
    n,m = max(2,round(w/(.34*k))),max(1,round(q/(.4*k)))
    h = k*r.uniform(.2,.42)
    for i in range(n):
        for j in range(m):
            X,D = dreh(x,d,a,((i+.5)/n-.5)*w,((j+.5)/m-.5)*q)
            staude(blueten,X,D,z+.05*k,.15*k,h*r.uniform(.8,1.2),bunt if (i+2*j)%3 == 0 else gruen)


def hecke(p,q,w,h,r,tones=(1,2,3),n=0,group='Clipped hedges',z=None):
    """A clipped hedge or a row of vines from p to q."""
    c,l = laub.setdefault(group,city_parts()),hypot(q[0]-p[0],q[1]-p[1])
    span = TreeSpan(*p,boden(*p) if z is None else z,c)
    m = max(1,round(l/(1.2*h)))
    a = atan2(q[1]-p[1],q[0]-p[0])
    rows = []
    for i in range(m+1):
        x,d = p[0]+(q[0]-p[0])*i/m,p[1]+(q[1]-p[1])*i/m
        o,e = boden(x,d) if z is None else z,h*r.uniform(.86,1.1)
        rows.append([(*dreh(x,d,a,0,-v*w*r.uniform(.85,1.1)),o+t*e) for v,t in ((-.4,0),(-.5,.6),(-.28,1.),(.28,1.),(.5,.6),(.4,0))])
    for s,t in zip(rows,rows[1:]):
        for i in range(5):
            c.face([s[i],s[i+1],t[i+1],t[i]],f'Blatt {tones[0] if i in (0,4) else tones[1]}')
    for s,o in ((rows[0],1),(rows[-1],-1)):
        c.face(s[::o],f'Blatt {tones[0]}')
    for i in range(n or round(26*l/h*.3)):
        x,d = dreh(*p,a,l*r.random(),w*r.uniform(-.5,.5))
        o = (boden(x,d) if z is None else z)+h*r.uniform(.5,1.08)
        e = Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.2,.6)))*.3*h
        f = Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.6,.6)))*.16*h
        at = Vector((x,d,o))
        c.face([at-e,at-f,at+e,at+f],f'Blatt {r.choice(tones[1:])}')
    span.finish()


def reben(p,q,h,r,ende,dicht=60):
    """Vines on wires between posts. The last piece of a row ends with a post of its own."""
    c,l = laub.setdefault('Bank scrub',city_parts()),hypot(q[0]-p[0],q[1]-p[1])
    a = atan2(q[1]-p[1],q[0]-p[0])
    span = TreeSpan(*p,boden(*p),c)
    n = max(1,round(l/.9))
    for i in range(n+ende):
        x,d = dreh(*p,a,l*i/n,0)
        staemme.vertical(x,d,boden(x,d)-.05,boden(x,d)+1.08*h,.022,'Holz grau',n=5)
    for i in range(round(l*dicht)):
        u = l*r.random()
        x,d = dreh(*p,a,u,r.gauss(0,.085))
        t = r.random()**.8
        at = Vector((x,d,boden(x,d)+h*(.22+.8*t*(.86+.14*sin(5*u)))))
        e = Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.7,.7))).normalized()*.1
        f = e.cross(Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-1,1)))).normalized()*.075
        c.face([at-e,at-f,at+e,at+f],f'Blatt {r.choice((1,2,2,3) if t < .5 else (2,3,4,5))}')
    span.finish()


def rosenstock(x,d,w,r,z=None):
    z = boden(x,d) if z is None else z
    c = laub.setdefault('Bank scrub',city_parts())
    span = TreeSpan(x,d,z,c)
    p = Vector((x,d,z+.6*w))
    bueschel(c,p,w,r,GRUEN['linde'],20,.17)
    m = r.choice(('Rose','Rose','Rose hell','Geranie'))
    for _ in range(16):
        ray = Vector((r.gauss(0,1),r.gauss(0,1)-.4,abs(r.gauss(.3,.8)))).normalized()
        at = p+Vector((ray.x,ray.y,.9*ray.z))*w*1.08
        u = ray.orthogonal().normalized()*.17*w
        v = ray.cross(u)
        c.face([at-u,at-v,at+u,at+v],m)
    span.finish()


def laube(b,x,d,z,a,k,r):
    """Garden shed with a felt roof."""
    m = r.choice(('Holz','Holz dunkel','Holz grau','Laden rot'))
    kasten(b,x,d,a,1.5*k,1.1*k,z-.2*k,z+1.05*k,m)
    f = Wand(b,x,d,a,.55*k)
    f.flat([(-.5*k,z),(-.12*k,z),(-.12*k,z+.84*k),(-.5*k,z+.84*k)],.02*k,'Holz dunkel')
    f.flat([(.12*k,z+.4*k),(.55*k,z+.4*k),(.55*k,z+.8*k),(.12*k,z+.8*k)],.03*k,'curtain')
    for s in (-1,1):
        at = lambda u,v,h:(*dreh(x,d,a,u*k,s*v*k),z+h*k)
        b.face([at(-.9*s,-.74,.92),at(.9*s,-.74,.92),at(.9*s,0,1.5),at(-.9*s,0,1.5)],r.choice(('Ziegel 2','Blech','Ziegel 4')))
    for u in (-.75,.75):
        b.face([(*dreh(x,d,a,u*k,v*k),z+h*k) for v,h in ((-.55,1.03),(.55,1.03),(0,1.45))][::1 if u > 0 else -1],m)


def fahne(x,d,z,h,s,a=0.):
    """The square flag of the country on a white pole."""
    b = city_parts()
    b.vertical(0,0,0,h,.03*s,'Lack weiß',.02*s,6)
    b.block(0,0,h+.03*s,.06*s,.06*s,.06*s,'Gold')
    b.draw('Fahnenmast',x,d,z,a)
    b,n = city_parts(),16
    def at(i,j):
        u,v = i/n,j/n
        curl = sin(u*7.4+.7*v)+.25*sin(u*14.3-v*1.3)
        return s*(.95+.02*curl)*u+.03*s,.11*s*u*curl,h-.05*s-s*(v+u*(.05+.05*curl))
    kreuz = lambda i,j:(3 <= i < 13 and 6 <= j < 10) or (6 <= i < 10 and 3 <= j < 13)
    for i in range(n):
        for j in range(n):
            b.face([at(i,j),at(i,j+1),at(i+1,j+1),at(i+1,j)],'Lack weiß' if kreuz(i,j) else 'Lack rot')
    b.draw('Fahne',x,d,z,a)['breeze'] = 1.


def hanggaerten():
    """Kitchen gardens, roses and fruit trees on the terraces between the old town and the river."""
    b,r = city_parts(),Random(31)
    for s0,s1,weite in ((.05,.25,.62),(.29,.5,.72),(.55,.78,.9)):
        x = -8.4
        while x < 24.:
            k = bei(x) if x > -8.2 else 36.
            X,D,Z,a = am_hang(k,(s0+s1)/2)
            u,v,*_ = am_hang(k,s0)
            p,q,*_ = am_hang(k,s1)
            tief,m = hypot(p-u,q-v),.2/1.72
            w = weite*r.uniform(.75,1.2)
            x += w+.1
            if abs(X-4.4) < 1.1 or abs(X-7.2) < .8:
                continue                        # Under the bridge.
            was = r.random()
            if was < .46:
                for j in range(2):
                    o = (j-.5)*tief*.46
                    beet(*dreh(X,D,a,-.03,o),Z+(.04 if s0 > .5 else 0)*o,a,w*.8,tief*.36,2.6*m,r)
            elif was < .6:
                laube(b,X,D+.05,Z,a,m*2.2,r)
                rosenstock(X+.3*w,D-.1,.085,r,Z)
            elif was < .86:
                baum(X,D,r.uniform(.62,.95),'obst',6,22,z=Z,group='Orchards',size=.2)
            else:
                for j in range(5):
                    rosenstock(*dreh(X,D,a,(j%3-1)*w*.3+.1*(j//3),(j//3-.5)*tief*.5),r.uniform(.07,.095),r,Z)
            if r.random() < .55:
                p,q = (dreh(X,D,a,w/2+.05,o*tief) for o in (-.42,.42))
                hecke(p,q,.09,.13,r,z=Z,n=10)
    for x,s in ((-7.4,.7),(-6.2,.66),(-5.6,.74),(-4.2,.7),(-1.1,.72),(.9,.66),(2.6,.72),(8.7,.7),(10.1,.7),(11.9,.68),(13.8,.72),(15.4,.68),
                (17.6,.7),(19.8,.7),(22.,.7)):
        X,D,Z,_ = am_hang(bei(x),s)
        baum(X,D,r.uniform(1.25,1.85),r.choice(('linde','kastanie','obst','silber')),9,48,z=Z,group='Courtyard trees',size=.16)
    for i in range(46):
        X,D,Z,_ = am_hang(bei(r.uniform(-7.6,24.)),r.uniform(.72,.82))
        if abs(X-6.3) > 1.:
            busch(X,D,r.uniform(.12,.24),r.choice(('linde','silber','obst')),14,z=Z)
    # Flights of steps from the lanes down to the river, one stage beside the other.
    for x in (-5.4,1.7,9.3,17.):
        for j,(s0,s1,f0,f1) in enumerate(((0.,.16,0.,.31),(.27,.42,.3,.56),(.52,.68,.6,.8),(.72,.86,.82,1.))):
            k = bei(x+.42*(j%2))
            X,D,_,a = am_hang(k,s0+.02)
            top,low = boden(X,D+.2),UFER
            l = (s1-s0)*3.4
            for i in range(7):
                kasten(b,*dreh(X,D,a,0,-l*(i+.5)/7),a,.34,l/7+.004,top+(low-top)*f1-.2,top+(low-top)*(f0+(f1-f0)*i/7)+.03,'Granit',top=True)
    b.draw('Gartenlauben und Treppen',0,0,0)
    r = Random(5)
    groups = [(*am_hang(bei(r.uniform(-7.,23.)),r.choice((.94,.93,.92,.2,.4)))[:3],r.choice((1,1,2,2,3))) for _ in range(46)]
    leute('Langmauer • Spaziergang',12,groups)
    for i in range(12):
        x,d,z,_ = am_hang(bei(-7.4+2.35*i),.86)
        laterne(x,d,z,.52,5. if i%3 == 1 else 0.)


hanggaerten()
for x,s in ((-3.4,.12),(1.1,.4),(9.9,.12),(14.6,.4)):
    X,D,Z,_ = am_hang(bei(x),s)
    fahne(X,D,Z,.95,.3,.2)

# --- Near bank ---------------------------------------------------------------------------

group('16  •  Altenberg')


def badetreppe(s,w,stufen=6):
    """Steps into the river between red handrails."""
    b = city_parts()
    for i in range(stufen):
        b.block(0,.02+.2*(i+.5),UFER-.12*i-.31,w,.2,.62,'Granit')
    for y in (-w/2-.02,0.,w/2+.02):
        way = [(y,-.42,UFER),(y,-.42,UFER+.46),(y,.1,UFER+.46),(y,1.25,PEGEL+.42),(y,1.25,PEGEL-.3)]
        for p,q in zip(way,way[1:]):
            b.tube(p,q,.032,'Lack rot',n=6)
        b.tube((y,.62,UFER-.4),(y,.62,UFER+.18),.026,'Lack rot',n=5)
    x,d,a = am_ufer(s)
    # Red and white life rings by the handrails, on the dry side of the quay.
    u = -.5*w-.384
    b.vertical(u,-.24,UFER-.02,UFER+.863,.028,'Stahl',n=6)
    b.block(u,-.217,UFER+.778,.25,.087,.047,'Lack rot')
    def rand(i):
        return u+.223*cos(pi*i/10),-.17,UFER+.517+.223*sin(pi*i/10)
    for i in range(20):
        b.tube(rand(i),rand(i+1),.061,'Lack weiß' if i%5 < 2 else 'Lack rot',n=7)
    lampion(b,u,-.24,UFER+.874,.065,'Lampion weiß')
    scheinwerfer('Badetreppe',(*dreh(x,d,a,u,-.24),UFER+.92),(*dreh(x,d,a,0.,.41),UFER-.24),9.,.12)
    b.draw('Badetreppe',x,d,0,a)


def liegen(b,x,d,z,a,k,r):
    """Somebody who dries in the sun on a towel. k is a grown-up's height."""
    at = lambda u,v,h:(*dreh(x,d,a,u*k,v*k),z+h*k)
    tuch = r.choice(('e8452f','f0e6d2','2b78c2','f2c230','35a56b','e2559a','8fc7d6'))
    b.face([at(-.62,-.24,.014),at(.58,-.24,.014),at(.58,.24,.014),at(-.62,.24,.014)],tuch)
    b.face([at(-.62,-.24,.02),at(-.5,-.24,.02),at(-.5,.24,.02),at(-.62,.24,.02)],'Lack weiß')
    haut,hose = r.choice(HAUT),r.choice(KLEIDER)
    b.tube(at(-.34,0,.09),at(-.02,0,.08),.085*k,haut,.075*k,n=6)
    b.tube(at(-.04,0,.08),at(.1,0,.08),.088*k,hose,.08*k,n=6)
    for s in (-1,1):
        b.tube(at(.08,.045*s,.07),at(.5,.06*s,.045),.045*k,haut,.028*k,n=5)
        b.tube(at(-.3,.09*s,.08),at(-.42,.17*s,.04),.026*k,haut,n=4)
    b.tube(at(-.47,0,.08),at(-.36,0,.09),.055*k,r.choice(HAAR),.06*k,n=6)


def sitzen(b,x,d,z,a,k,r,hemd=None):
    """Somebody who sits and looks along a."""
    at = lambda u,v,h:(*dreh(x,d,a,u*k,v*k),z+h*k)
    haut = r.choice(HAUT)
    b.tube(at(0,0,.03),at(-.04,0,.34),.085*k,hemd or r.choice(KLEIDER+HAUT),.105*k,n=6)
    for s in (-1,1):
        b.tube(at(0,.06*s,.07),at(.24,.09*s,.1),.05*k,haut,.04*k,n=5)
        b.tube(at(.24,.09*s,.1),at(.32,.09*s,-.1),.038*k,haut,.028*k,n=4)
        b.tube(at(-.03,.11*s,.31),at(.12,.14*s,.14),.026*k,haut,n=4)
    b.tube(at(-.04,0,.34),at(-.035,0,.47),.055*k,haut,.075*k,n=6)
    b.tube(at(-.05,0,.43),at(-.04,0,.53),.082*k,r.choice(HAAR),.05*k,n=6)


def tisch(b,x,d,z,k,r,leute_=3):
    b.vertical(x,d,z,z+.42*k,.03*k,'Eisen',n=5)
    lathe(b,x,d,[(z+.42*k,.26*k),(z+.45*k,.26*k)],'Holz',8)
    for i in range(leute_):
        a = 2*pi*(i+r.uniform(-.2,.2))/leute_
        X,D = x+.46*k*cos(a),d+.46*k*sin(a)
        b.block(X,D,z+.12*k,.2*k,.2*k,.24*k,'Holz dunkel')
        sitzen(b,X,D,z+.24*k,a+pi,k,r)


def floss():
    """The bathing raft with its gangway."""
    b,r = city_parts(),Random(14)
    z = PEGEL+.2
    for i in range(12):
        b.block(-1.5+.273*(i+.5),0,z-.03,.25,1.9,.06,'Holz' if i%2 else 'Holz grau')
    for y in (-.7,.7):
        b.tube((-1.6,y,z-.16),(1.85,y,z-.16),.11,'Lack blau',n=7)
    for x in (-1.45,1.72):
        for y in (-.88,.88):
            b.vertical(x,y,z,z+.42,.026,'Lack rot',n=6)
        b.tube((x,-.88,z+.4),(x,.88,z+.4),.02,'Lack rot',n=5)
    for y in (-.2,.2):
        b.tube((-1.5,y,z+.34),(-1.95,y,z-.4),.024,'Lack weiß',n=5)
    for i in range(4):
        b.tube((-1.56-.1*i,-.2,z+.2-.2*i),(-1.56-.1*i,.2,z+.2-.2*i),.02,'Lack weiß',n=4)
    b.face([(.6,-.9,z),(1.1,-.9,z),(1.1,-2.4,UFER+.02),(.6,-2.4,UFER+.02)][::-1],'Holz grau')
    k = .74
    sitzen(b,-.6,.86,z,pi/2,k,r)
    sitzen(b,.05,.86,z,pi/2+.2,k,r)
    liegen(b,.95,.2,z,.3,k,r)
    mensch(b,-1.,-.3,z,k,r,'d99a72')
    mensch(b,1.35,-.55,z,k,r,'ebad87')
    x,d,a = am_ufer(-3.4,-2.2)
    b.draw('Badefloss',x,d,0,a)


def liegewiese():
    """The lawn of the river bath: towels, parasols and a hut."""
    b,r = city_parts(),Random(44)
    for s,o in ((-13.2,4.2),(-11.6,5.2),(-9.8,3.8),(-7.2,3.5),(-5.8,3.7),(-4.3,3.6),(-3.6,4.7),(-2.5,3.7),(-1.9,4.8),(-.9,3.8),(-.2,4.7),(.8,3.8),
                (1.6,4.7),(2.4,3.7),(3.2,4.6),(4.4,3.7),(5.8,3.6),(7.2,3.9),(8.6,4.3),(10.6,4.2),(12.,5.)):
        x,d,a = am_ufer(s+r.uniform(-.2,.2),o+r.uniform(-.2,.2))
        if r.random() < .8:
            liegen(b,x,d,boden(x,d),a+pi/2+r.uniform(-.9,.9),.72,r)
        else:
            sitzen(b,x,d,boden(x,d)+.02,a+pi/2+r.uniform(-.6,.6),.72,r)
    for s,o,m in ((-9.4,4.6,'Tuch rot'),(-3.,4.3,'Tuch écru'),(2.5,4.3,'Tuch blau'),(5.2,4.4,'Tuch rot')):
        x,d,_ = am_ufer(s,o)
        schirm(b,x,d,boden(x,d)-.03,1.15,.66,m)
    b.draw('Liegewiese',0,0,0)


def sonnenblumen():
    """Sunflowers at the upper edge of the lawn. They turn towards the light on the right."""
    r = Random(83)
    b,c = city_parts(),laub.setdefault('Bank scrub',city_parts())
    for i in range(84):
        x = r.uniform(-9.6,-3.7) if i%2 else r.uniform(4.,9.4)
        d = -48.7+.05*abs(x)**1.45+r.uniform(-.9,.75)
        z,h = boden(x,d),r.uniform(.62,1.02)
        span = TreeSpan(x,d,z,c)
        kopf = Vector((x+r.uniform(-.05,.09),d-.05,z+h))
        c.tube((x,d,z-.05),kopf,.02,'Blatt 2',.014,n=4)
        for j in range(5):
            a,t = 2.4*j+i,.24+.13*j
            at = Vector((x,d,z+h*t))
            e = Vector((cos(a),sin(a),.25))*r.uniform(.15,.21)
            f = Vector((-sin(a),cos(a),.1))*.07
            c.face([at,at+.5*e-f,at+e-Vector((0,0,.05)),at+.5*e+f],f'Blatt {r.choice((2,3,3))}')
        blick = Vector((r.uniform(.1,.6),-1.,r.uniform(.1,.5))).normalized()
        u = blick.cross(Vector((0,0,1))).normalized()
        v,w = u.cross(blick),r.uniform(.12,.165)
        ring = [kopf+(u*cos(t)+v*sin(t))*w*(1. if j%2 else .74) for j in range(20) for t in (-j*pi/10,)]
        c.face(ring[::-1],'Sonnenblume')
        c.face(ring,'Sonnenblume')
        for out,m in ((.025,'Rinde'),):
            c.face([kopf+blick*out+(u*cos(t)+v*sin(t))*w*.46 for t in (j*pi/5 for j in range(10))],m)
        span.finish()


def bild(x,d):
    """Where a point of the meadow lies in the picture: metres from the middle, share of the height."""
    z = 2.32-boden(x,d)
    k = 190/(190+.976*d+.2164*z)
    return x*k,.5+(.976*z-.2164*d)*k/48.28


def blumenwiese():
    """The uncut meadow at the viewer's feet: drifts of one colour each between tufts of tall grass."""
    r,c,mitten = Random(70),laub.setdefault('Bank scrub',city_parts()),[]
    reihen = [am_ufer(s,o)[:2] for s in np.arange(9.,19.,.7) for o in np.arange(8.,15.2,.7)]
    for i in range(2200):
        x,d = r.uniform(-19.,19.),r.uniform(-67.,-37.)
        u,v = bild(x,d)
        rand = -50.1+.05*abs(x)**1.45 if abs(x) < 10.5 else 0.
        if not (abs(u) < 13. and v < 1.035 or abs(u) < 23.5 and v < .87) or d > rand or draussen(x,d) < 5.8:
            continue
        if all(hypot(x-a,d-b) > 1.45 for a,b in mitten+reihen) and plots.fits(x,d,.9,.9) and len(mitten) < 124:
            mitten.append((x,d))
    for i,(x,d) in enumerate(mitten):
        z,m = boden(x,d),('Margerite','Mohn','Sonnenblume','Margerite','Kornblume','Rose','Mohn','Margerite')[i%8]
        span = TreeSpan(x,d,z,c)
        for j in range(4):
            X,D = x+r.gauss(0,.7),d+r.gauss(0,.34)
            for k in range(4):
                a,h = 1.57*k+r.uniform(-.6,.6),r.uniform(.17,.33)
                f,e = Vector((.022,0,0)),Vector((cos(a)*.11,sin(a)*.05,h))
                p = Vector((X+.05*cos(a),D+.03*sin(a),boden(X,D)-.02))
                c.face([p-f,p+f,p+e],f'Blatt {r.choice((3,4,4,5))}')
        span.finish()
        for j in range(r.randint(9,16)):
            X,D = x+r.gauss(0,.75),d+r.gauss(0,.38)
            w,s = r.uniform(.042,.07),r.uniform(0,6.)
            p,h = Vector((X,D,boden(X,D)+r.uniform(.13,.27))),Vector((r.uniform(-.3,.3),.75,.66))
            blueten.face([p+w*(cos(q)*Vector((1,0,0))+sin(q)*h) for q in (s+j*2*pi/5 for j in range(5))],m)


def rebberg():
    """A few rows of vines above the walk."""
    r = Random(61)
    for i in range(9):
        way = [am_ufer(s,8.2+.82*i)[:2] for s in (9.6,11.4,13.2,15.,16.8,18.4-.2*i)]
        for p,q in zip(way,way[1:]):
            reben(p,q,.62,r,q is way[-1])


def altenberg():
    """Timber houses, an inn with a terrace and kitchen gardens on the sunny side of the river."""
    b,r = city_parts(),Random(9)
    look = dict(floors=2,frame='Putz weiß',laden='Laden grün',slope=.86,detail=2,blumen=.9,kick=.34,storey=.62,rows=0)
    for x,d,a,w,q,k,wall,tiles,bays,walm in ((15.7,-24.2,-.95,3.3,2.3,1.,'Holz','Ziegel 3',5,0),(18.6,-30.4,-1.1,2.8,2.2,1.1,'Holz dunkel','Ziegel 0',4,0),
                                             (20.2,-14.6,-.7,1.9,1.5,.72,'Holz','Ziegel 1',4,0),(17.2,-15.6,-.8,1.6,1.4,.7,'Putz creme','Ziegel 4',3,1),
                                             (22.,-22.6,-.9,2.3,1.8,.85,'Putz weiß','Ziegel 2',4,1)):
        plots.reserve(x,d,w,q,a,fixed=True)
        haus(b,x,d,a,w,q,k,r,wall=wall,tiles=tiles,bays=bays,walm=walm,z=boden(x,d),**look)
        if walm == 0:
            # A balcony full of geraniums below the gable.
            f,h = Wand(b,x,d,a,q/2),.62*k
            f.bar(0,boden(x,d)+h-.04*k,w+.3*k,.05*k,.34*k,'Holz dunkel')
            f.bar(0,boden(x,d)+h+.24*k,w+.3*k,.04*k,.34*k,'Holz',.3*k)
            for i in range(round(w/(.16*k))):
                f.bar((i+.5)*.16*k-w/2,boden(x,d)+h,.035*k,.26*k,.33*k,'Holz',.3*k)
            f.bar(0,boden(x,d)+h+.12*k,w+.2*k,.09*k,.42*k,'5f7d3a',.35*k)
            for i in range(round(w/(.2*k))):
                f.bar((i+.5)*.2*k-w/2,boden(x,d)+h+(.19+.03*(i%2))*k,.17*k,.11*k,(.43+.02*(i%3))*k,'Geranie',.35*k)
    b.draw('Holzhäuser am Altenberg',0,0,0)
    b = city_parts()
    # The terrace of the inn.
    for i in range(3):
        for j in range(3):
            x,d,a = am_ufer(19.4+2.05*i+.5*(j%2),3.4+1.35*j)
            if draussen(x,d) < 6.6:
                schirm(b,x,d,boden(x,d)-.03,.98,.62,('Tuch rot','Tuch écru')[(i+j)%2])
                tisch(b,x+.12,d-.2,boden(x,d)-.02,.6,r)
    b.draw('Gartenwirtschaft',0,0,0)
    for s,o,w,q in ((13.4,4.3,1.5,.9),(15.2,4.4,1.4,.9),(17.1,4.4,1.4,.9),(13.8,5.7,1.6,.8),(16.,5.8,1.5,.8),(27.6,4.2,1.2,.7),(29.4,4.2,1.2,.7),
                    (31.4,4.1,1.1,.7),(28.4,5.4,1.2,.7),(30.4,5.4,1.2,.7),
                    (-12.8,5.3,1.5,.9),(-14.9,5.6,1.5,.9),(-11.9,6.9,1.4,.9),(-14.,7.3,1.6,.9),(-16.3,7.5,1.5,.9),(-13.2,8.9,1.5,.9),
                    (-15.5,9.2,1.5,.9),(-20.4,5.6,1.3,.8),(-22.4,5.8,1.3,.8)):
        x,d,a = am_ufer(s,o)
        beet(x,d,boden(x,d),a,w,q,.62,r)
    # Allotments on the left, with a hut, a hedge and somebody at work.
    b = city_parts()
    for s,o,a in ((-17.4,5.5,.55),(-10.9,8.7,-.2)):
        x,d,_ = am_ufer(s,o)
        laube(b,x,d,boden(x,d),a,.92,r)
    for s,o in ((-15.9,6.4),(-12.9,6.3),(-15.,8.2)):
        x,d,_ = am_ufer(s,o)
        mensch(b,x,d,boden(x,d),.7,r)
    b.draw('Pflanzland',0,0,0)
    for i in range(7):
        p,q = am_ufer(-10.6-1.15*i,4.25)[:2],am_ufer(-11.55-1.15*i,4.25)[:2]
        hecke(p,q,.24,.4,r,n=16)
    for s,o,h in ((-11.4,10.2,1.7),(-17.2,10.,1.9),(-19.4,8.2,1.7)):
        x,d,_ = am_ufer(s,o)
        baum(x,d,h,'obst',9,54,group='Orchards',size=.15)
    for s in (-15.6,-8.,-6.2,-1.4,.2,4.6,6.,11.8,13.6,17.8,20.4,26.,28.4):
        for i in range(4):
            x,d,a = am_ufer(s+.42*i,2.92+.1*(i%2))
            rosenstock(x,d,r.uniform(.15,.21),r)


floss()
x,d,_ = am_ufer(-5.35,-2.9)
fahne(x,d,PEGEL+.2,1.7,.52,.15)
for s,w in ((2.2,1.5),(-9.6,1.3),(15.,1.2),(24.6,1.)):
    badetreppe(s,w)
liegewiese()
sonnenblumen()
rebberg()
altenberg()
for s,o,h,lean in ((-14.6,1.7,3.5,-.16),(12.4,3.,2.7,.1),(-24.5,1.8,3.1,-.12),(-35.,1.8,2.7,-.1),(21.8,2.9,2.3,.1),(33.4,2.9,1.7,.08)):
    x,d,_ = am_ufer(s,o)
    trauerweide(x,d,h,lean)
r = Random(19)
for s,o,h,kind in ((-18.4,4.4,2.9,'linde'),(-21.6,7.4,3.3,'kastanie'),(-28.,5.2,2.7,'silber'),(-17.,8.8,3.3,'linde'),(-39.,5.,2.3,'linde'),
                   (-46.,4.6,2.,'linde'),(20.6,10.4,2.6,'kastanie'),(26.8,8.6,2.2,'linde'),(33.6,7.8,1.9,'linde'),
                   (36.6,4.6,1.6,'linde'),(38.8,7.6,1.8,'kastanie'),(41.4,5.2,1.5,'linde'),
                   (-22.8,3.2,2.3,'obst'),(-27.4,3.,2.,'linde'),
                   (-32.4,4.,2.2,'kastanie'),(-37.2,2.9,1.8,'obst'),(-41.,3.6,1.8,'silber'),(-44.6,2.7,1.6,'linde')):
    x,d,_ = am_ufer(s,o)
    if plots.fits(x,d,.6,.6):
        baum(x,d,h*r.uniform(.94,1.06),kind,12,78,group='Linden canopy',size=.125)
for x,d,h,kind in ((-7.6,-46.4,2.5,'linde'),(8.6,-45.4,2.3,'obst')):
    baum(x,d,h,kind,13,96,group='Linden canopy',size=.11)
for i in range(34):
    s = r.uniform(-84.,-56.)
    x,d,_ = am_ufer(s,r.uniform(1.5,3.8))
    if abs(d-15.6) > .9 and abs(d-7.4) > .8 and plots.fits(x,d,.3,.3):
        baum(x,d,stadt.size(d)*r.uniform(1.3,2.1),r.choice(('linde','kastanie','silber')),8,34,group='Forest canopy',size=.17)
for i in range(70):
    s = r.uniform(-46.,-14.) if i%2 else r.uniform(16.,46.)
    x,d,_ = am_ufer(s,r.uniform(2.9,9.))
    if plots.fits(x,d,.4,.4):
        busch(x,d,r.uniform(.24,.5)*(1. if d < -12 else .7),r.choice(('linde','silber','obst','weide')),24)
for i in range(420):
    # Flowers in the grass, in drifts.
    s = r.uniform(-19.,19.)
    x,d,_ = am_ufer(s,3.2+4.6*r.random())
    if sin(1.7*x+.6*d)+sin(.8*d-1.1*x) > .55:
        z,k = boden(x,d)+.06,r.uniform(.03,.05)
        blueten.face([(x-k,d,z),(x,d-k,z-.02),(x+k,d,z),(x,d+k,z+.02)],r.choice(('Lack weiß','Lack weiß','Sonnenblume','Rose','Rose hell')))
blumenwiese()
groups = []
for i in range(130):
    s = r.uniform(-52.,42.) if i%2 else r.uniform(-14.,14.)
    x,d,_ = am_ufer(s,r.uniform(.5,1. if s < -20 else 2.1))
    if all(hypot(x-u,d-v) > 1.5*mass(d) for u,v,*_ in groups) and len(groups) < 50:
        groups.append((x,d,ufer(d)+.005,r.choice((1,1,2,2,3))))
leute('Uferweg • Spaziergang',26,groups)
for s in (-40.,-31.,-22.,-13.,-5.4,5.2,11.4,19.,27.,35.):
    x,d,_ = am_ufer(s,.42 if s < -20 else 2.2)
    laterne(x,d,ufer(d),2.5*mass(d),70. if d < -24 else 24. if d < -10 else 9.)


# --- Bear park ---------------------------------------------------------------------------

def bär(b,x,d,z,a,k,kopf=0.):
    """A brown bear on four legs, k metres long."""
    at = lambda u,v,h:(*dreh(x,d,a,u*k,v*k),z+h*k)
    rows = [(-.5,.05,.34,.06),(-.42,.16,.38,.17),(-.2,.2,.41,.21),(.05,.19,.42,.2),(.24,.2,.46,.22),(.38,.13,.46,.15),(.44,.08,.45,.1)]
    vs = [at(u,w*cos(t),h+q*sin(t)) for u,w,h,q in rows for t in (i*pi/4 for i in range(8))]
    b.add(vs,[(8*j+i,8*j+(i+1)%8,8*j+8+(i+1)%8,8*j+8+i) for j in range(6) for i in range(8)]+[tuple(range(7,-1,-1))],'Bär')
    for u,v,o in ((-.34,.11,.05),(-.34,-.11,-.04),(.24,.11,-.05),(.24,-.11,.06)):
        b.tube(at(u,v,.34),at(u+o,v,.05),.095*k,'Bär',.06*k,n=6)
        b.tube(at(u+o-.02,v,.035),at(u+o+.07,v,.03),.058*k,'Bär hell',.04*k,n=5)
    c,s = cos(kopf),sin(kopf)
    h = .47-.1*abs(s)
    b.tube(at(.38,0,.46),at(.52+.04*c,.08*s,h),.13*k,'Bär',.115*k,n=7)
    b.tube(at(.5,.07*s,h),at(.62*1.02,.14*s,h),.115*k,'Bär',.075*k,n=7)
    b.tube(at(.6,.13*s,h-.02),at(.73,.18*s,h-.045),.06*k,'Bär hell',.04*k,n=6)
    b.tube(at(.72,.178*s,h-.03),at(.75,.185*s,h-.035),.026*k,'Lack schwarz',n=5)
    for v in (-.09,.09):
        b.tube(at(.52,v+.07*s,h+.09),at(.51,v*1.1+.07*s,h+.15),.036*k,'Bär hell',.026*k,n=5)


def bärenpark():
    b,r = city_parts(),Random(77)
    for s,o,a,k,kopf in ((-52.6,3.1,.5,.86,.5),(-49.2,2.5,2.5,.8,-.6)):
        x,d,_ = am_ufer(s,o)
        bär(b,x,d,boden(x,d)-.02,a,k,kopf)
    for o in (1.35,6.3):
        # Fence along the walk and along the lane above.
        way = [am_ufer(-56.4+.9*i,o)[:2] for i in range(12)]
        for (x,d),(u,v) in zip(way,way[1:]):
            z,y = boden(x,d),boden(u,v)
            b.vertical(x,d,z-.05,z+.34,.018,'Eisen',n=4)
            for h in (.12,.22,.32):
                b.tube((x,d,z+h),(u,v,y+h),.009,'Eisen',n=3)
    for s,o,w in ((-54.6,4.4,.3),(-50.8,4.2,.36),(-51.2,2.,.24),(-47.8,4.1,.28)):
        x,d,_ = am_ufer(s,o)
        z = boden(x,d)
        lathe(b,x,d,[(z-.1,w),(z+.4*w,.94*w),(z+.8*w,.5*w)],'Granit',7,s)
    b.draw('Bärenpark',0,0,0)
    groups = [(*(p := am_ufer(r.uniform(-56.,-47.),6.7)[:2]),boden(*p),r.choice((2,2,3))) for _ in range(9)]
    leute('Bärenpark • Zuschauer',78,groups,.26)


bärenpark()


# --- River life --------------------------------------------------------------------------

group('17  •  Fluss')
TASCHEN = 'f0762a','e8452f','2b78c2','f2c230','35a56b','e2559a','f0762a','2fb5c9'


def nass(d):
    """Metres of the scene for a real metre on the river, larger towards the viewer."""
    return .24+.34*weich((-d-4.)/32.)


def schwimmer(b,x,d,r,e=None):
    """Somebody who drifts along with a drop-shaped bag for the clothes."""
    e,z = e or nass(d)*r.uniform(.94,1.08),pegel(d)+.012
    a = r.uniform(0,2*pi)
    haut = r.choice(HAUT)
    lathe(b,x,d,[(z-.06*e,.24*e),(z+.06*e,.23*e),(z+.13*e,.1*e),(z+.2*e,.11*e),(z+.34*e,.135*e),(z+.43*e,.06*e)],haut,7)
    lathe(b,x,d,[(z+.3*e,.145*e),(z+.42*e,.12*e),(z+.48*e,.03*e)],r.choice(HAAR+('c8503c','f0e6d2')),7)
    for s in (-1,1):
        t = a+s*.55
        b.tube((x+.18*e*cos(t),d+.18*e*sin(t),z+.03*e),(x+.52*e*cos(a+s*.2),d+.52*e*sin(a+s*.2),z+.05*e),.055*e,haut,.04*e,n=5)
    p,q = x+.72*e*cos(a),d+.72*e*sin(a)
    tone,t = r.choice(TASCHEN),a+r.uniform(-.5,.5)
    c,s = cos(t),sin(t)
    rows = [(-.34,.1,.09),(-.2,.21,.17),(0.,.25,.2),(.2,.17,.14),(.36,.05,.05),(.42,.07,.04)]
    vs = [(p+u*e*c-w*e*s*cos(k),q+u*e*s+w*e*c*cos(k),z+.07*e+h*e*sin(k)) for u,w,h in rows for k in (i*pi/3 for i in range(6))]
    b.add(vs,[(6*j+i,6*j+6+i,6*j+6+(i+1)%6,6*j+(i+1)%6) for j in range(5) for i in range(6)]+[tuple(range(6)),(35,34,33,32,31,30)],tone)
    for i in range(3):
        t = 2.1*i+a
        gischt(b,x+.36*e*cos(t),d+.36*e*sin(t),t+1.5,.26*e,.05*e,z+.004+.002*i,.4)


def gummiboot(b,x,d,a,l,tone,n,r):
    """Rubber boat with n people in it. l is its length."""
    z,w = pegel(d)+.02,.5*l
    k = l/3.3
    oval = [(.42*l*(abs(cos(t))**.7)*(1 if cos(t) > 0 else -1),.38*w*(abs(sin(t))**.7)*(1 if sin(t) > 0 else -1))
            for t in (2*pi*i/14 for i in range(14))]
    at = lambda u,v,h:(*dreh(x,d,a,u,v),z+h)
    for (p,q),(u,v) in zip(oval,oval[1:]+oval[:1]):
        b.tube(at(p,q,.17*k),at(u,v,.17*k),.21*k,tone,n=7)
    b.face([at(u,v,.12*k) for u,v in oval],'Lack grau')
    for u in (-.14*l,.16*l):
        b.tube(at(u,-.32*w,.2*k),at(u,.32*w,.2*k),.13*k,tone,n=6)
    for i in range(n):
        u,v = ((-.27,.08),(.24,-.1),(-.02,-.14),(.05,.15))[i]
        sitzen(b,*dreh(x,d,a,u*l,v*w),z+.16*k,a+(0. if i%2 else pi)+r.uniform(-.4,.4),1.72*k,r)
    for s in (-1,1) if n > 1 else ():
        # A paddle on each side.
        p,q = at((-.27 if s > 0 else .24)*l,s*.1*w,.75*k),at((-.36 if s > 0 else .34)*l,s*.72*w,-.02*k)
        b.tube(p,q,.03*k,'Holz',n=4)
        b.tube(tuple(.212*v+.788*u for v,u in zip(p,q)),q,.053*k,'Lack gelb',.113*k,n=6)
    if n >= 3:
        h,j = dreh(x,d,a,-.423*l,0.)
        b.vertical(h,j,z+.3*k,z+1.07*k,.034*k,'Holz',n=5)
        lampion(b,h,j,z+1.09*k,.149*k,'Lampion weiß')
        scheinwerfer('Boot • Lampion',(h,j,z+1.32*k),(x,d,z+.23*k),21.*k*k,.19*k)
    for i in range(9):
        t = i/9
        for s in (-1,1):
            gischt(b,*dreh(x,d,a,(.44-1.25*t)*l,s*w*(.46+.4*t)),a+pi-s*.25,.16*k*(1.3-t),.035*k,z+.001*i,.25+t)


def schwimmring(b,x,d,k,tone,r):
    z = pegel(d)+.02
    way = [(x+.42*k*cos(i*pi/6),d+.42*k*sin(i*pi/6)) for i in range(12)]
    for i,((p,q),(u,v)) in enumerate(zip(way,way[1:]+way[:1])):
        b.tube((p,q,z+.1*k),(u,v,z+.1*k),.17*k,tone if i%4 < 2 else 'Lack weiß',n=7)
    sitzen(b,x,d,z+.04*k,r.uniform(0,6.2),1.5*k,r)


def paddler(b,x,d,a,k,r):
    """Somebody who stands on a board."""
    z = pegel(d)+.03
    at = lambda u,v,h:(*dreh(x,d,a,u*k,v*k),z+h*k)
    umriss = [(1.7,0),(1.2,.3),(0,.38),(-1.2,.32),(-1.6,.14),(-1.6,-.14),(-1.2,-.32),(0,-.38),(1.2,-.3)]
    rings(b,[[at(u,v,h) for u,v in umriss] for h in (-.05,.1)],'Lack weiß')
    b.face([at(.6*u,.6*v,.105) for u,v in umriss],'Lack blau')
    for s in (-1,1):
        b.tube(at(0,.16*s,.1),at(-.04,.09*s,.86),.085*k,r.choice(HAUT),.11*k,n=5)
    b.tube(at(-.04,0,.84),at(.06,0,1.44),.17*k,'c8503c',.21*k,n=6)
    b.tube(at(.06,0,1.44),at(.08,0,1.72),.1*k,'d99a72',.12*k,n=6)
    b.tube(at(.06,0,1.66),at(.05,0,1.82),.13*k,'49342a',.07*k,n=6)
    b.tube(at(.16,.12,1.5),at(.5,.5,0.),.025*k,'Holz',n=4)
    for s,p in ((1,(.22,.18,1.2)),(-1,(.17,.13,1.45))):
        b.tube(at(.06,.18*s,1.4),at(*p),.05*k,'d99a72',n=4)


def ente(b,x,d,a,k,erpel):
    z = pegel(d)+.012
    at = lambda u,v,h:(*dreh(x,d,a,u*k,v*k),z+h*k)
    rings(b,[[at(m*u+o,n*w,h) for u,w in ((-.5,0),(-.25,-.21),(.15,-.24),(.42,0),(.15,.24),(-.25,.21))]
             for h,m,n,o in ((-.05,.7,.6,0.),(.12,1.,1.,0.),(.28,.86,.7,-.03))],'b9b0a2' if erpel else '9a8468')
    b.face([at(-.44,-.1,.24),at(-.72,0.,.36),at(-.44,.1,.24)],'6d5640')
    b.tube(at(.24,0,.22),at(.36,0,.5),.075*k,'2f5f48' if erpel else '6d5640',n=5)
    b.tube(at(.34,0,.5),at(.5,0,.52),.1*k,'2f5f48' if erpel else '6d5640',.08*k,n=6)
    b.tube(at(.5,0,.5),at(.64,0,.49),.05*k,'Lack gelb',.03*k,n=4)


def fluss():
    r,b = Random(27),city_parts()
    # Groups drift with the stream round the outside of the bend.
    for x,d,n in ((-13.4,-6.4,4),(-14.6,.4,3),(-12.2,-12.4,4),(-9.6,-9.4,3),(-9.8,-19.4,5),(-6.8,-15.,3),(-12.,-22.4,3),(-6.6,-25.6,5),
                  (-2.8,-18.,4),(-1.4,-29.6,6),(1.6,-23.4,4),(3.4,-32.,5),(5.2,-16.4,4),(6.4,-25.6,4),(8.8,-19.4,3),(-3.4,-33.4,4),(.6,-12.4,3),
                  (10.2,-13.2,3),(-7.2,-33.4,3),(-10.4,-29.6,3),(-15.2,8.4,2),(-14.,16.6,2),(-5.9,-38.4,4),(1.2,-37.6,3),(4.9,-38.6,3),(7.6,-33.8,2)):
        for i in range(n):
            e = nass(d)
            u,v = x+r.uniform(-2.1,2.1)*e*1.7,d+(i-(n-1)/2)*e*1.5+r.uniform(-.4,.4)*e
            if min(-draussen(u,v),-feld_i(u,v)) > .5 and abs(u-stegbei(v)) > .5:
                schwimmer(b,u,v,r)
    b.draw('Schwimmer',0,0,0)
    b = city_parts()
    for x,d,a,tone,n in ((-4.6,-21.6,-.5,'Lack gelb',4),(1.9,-40.6,.12,'Lack orange',4),(3.4,-20.2,.5,'Lack blau',3),(-11.,-15.6,-1.2,'Lack grau',4),
                         (-7.4,-36.4,-.5,'Lack rot',3),(8.2,-29.2,1.,'Lack gelb',3),(-13.8,-1.6,-1.5,'Lack orange',3),(10.8,-9.4,.9,'Lack rot',3)):
        gummiboot(b,x,d,a,3.3*nass(d)*1.06,tone,n,r)
    for x,d,tone in ((-1.2,-25.2,'e2559a'),(5.4,-29.4,'f2c230'),(-9.,-24.6,'2fb5c9')):
        schwimmring(b,x,d,1.25*nass(d),tone,r)
    paddler(b,2.4,-27.4,.35,1.02*nass(-27.4),r)
    paddler(b,-12.6,-18.2,-.9,1.02*nass(-18.),r)
    b.draw('Gummiboote',0,0,0)
    b = city_parts()
    for i,(s,o) in enumerate(((-7.2,-.9),(-7.9,-1.3),(-6.5,-1.5),(8.6,-1.1),(9.4,-1.5),(9.9,-.8),(18.,-.9),(18.8,-1.4),(-16.6,-1.),(-17.4,-1.4),(-28.,-1.))):
        x,d,a = am_ufer(s,o)
        ente(b,x,d,a+r.uniform(-1.4,1.4),.95*nass(d)*.62,i%2)
    b.draw('Enten',0,0,0)
    b = city_parts()
    for u,v,l,n in ((*K0,1.5,34),(*K1,.8,0)):
        # Ripples trail behind the pier that stands in the river.
        for i in range(n):
            t = r.random()
            x,d = u+.55+2.6*t,v-.5+r.uniform(-.7,.7)*(.4+t)-.1*t
            gischt(b,x,d,r.uniform(-.1,.25),.22*(1.2-t),.018,pegel(d)+.012+.0004*i,.2+.8*t)
    b.draw('Kielwasser • Pfeiler',0,0,0)


fluss()

group('18  •  Bern')


def frei(x,d):
    """Where the far city may stand."""
    if x > -4. and d > 30.:
        return True
    if stadtein(x,d) > 1.9:
        return True
    return x < 0. and d > 3. and draussen(x,d) > 3.5+3.4*weich((12.-d)/9.)


def kinds(x,d):
    r = stadt.rng.random()
    if draussen(x,d) > 0 and x < -4 and d < 40.:
        return 'park' if r < .3 else 'villas'
    if d < 24.:
        return 'old' if r < .8 else 'quarter'
    if d < 50.:
        return 'villas' if r < .5 else 'quarter' if r < .8 else 'park'
    if d < 74.:
        return 'villas' if r < .52 else 'copse' if r < .64 else 'field' if r < .84 else 'quarter'
    return 'field' if r < .6 else 'copse' if r < .76 else 'village' if r < .86 else 'villas'


stadt.fill(kinds,where=frei,fit=True,drape=True,lamps=0,leafy=.5,walls=('c9c6ad','b8baa2','d8d1b6','e6dfca','aeb29c','dccfae'),
           roofs=('805c4c','705044','8a6553','624a40','7c6353','6e574c'),trees=('48683a','65813f','3a5a34','7f9049'))
stadt.stats()

group('19  •  Horizont')
feinheit = .8
firn = np.interp(np.linspace(-31.,31.,round(62/(.084/feinheit))+1),
                 [-31.,-14.,-9.5,-8.,-6.6,-6.1,-5.6,-3.6,-3.2,-.8,.6,5.,31.],[1.2,1.2,1.5,2.05,2.3,1.9,1.05,1.05,1.,1.,1.25,1.15,1.])[:,None]
bd.mountains('Hochalpen',[(-31,1.),(-26,1.7),(-22.6,2.1),(-20.6,1.7),(-18.2,2.7),(-17.2,2.3),(-15.4,1.9),(-13.6,2.75),(-12.9,2.3),(-11.6,2.6),
                          (-10.6,1.5),(-9.6,1.75),(-8.1,2.2),(-6.75,3.1),(-6.3,2.2),(-5.8,1.7),(-5.35,2.3),(-4.85,2.86),(-4.4,2.92),(-3.95,2.45),
                          (-3.55,1.9),(-3.05,2.55),(-2.35,3.36),(-2.,3.24),(-1.5,2.6),(-1.05,2.74),(-.6,2.1),(.4,1.9),(1.3,2.1),
                          (2.1,1.6),(2.9,2.35),(3.6,2.5),(4.3,2.1),(5.2,2.2),(6.2,1.4),(7.4,1.9),(8.3,1.5),(10,1.4),(13,1.1),(18,.9),(31,.6)],
             d=214.,foot=.456,haze=.25,sky=.25,rugged=.8,snow=firn,seed=5,detail=feinheit,rock=('8b90a2','596074'))
bd.mountains('Stockhornkette',[(-31,.1),(-6,.1),(.2,.35),(1.6,.95),(3.3,1.95),(4.9,.95),(6.,.75),(7.4,1.2),(8.5,1.95),(9.1,1.6),(10.6,1.3),
                               (12.4,1.6),(14,1.45),(15.8,1.95),(17.2,1.7),(18.6,2.1),(20.4,1.6),(23,1.8),(26,1.2),(31,.9)],
             d=196.,foot=.4565,haze=.4,sky=.18,rugged=.8,seed=11,treeline=.62,rock=('7d8086','5f656e'),cover=('44594f','56695a'),detail=.68)
# The snow glows rosy when the sun is low.
knoten = material('Range • Hochalpen').node_tree.nodes
strahl = next(n for n in knoten if n.type == 'VECT_MATH' and n.operation == 'SCALE' and n.inputs['Scale'].is_linked and
              getattr(n.inputs['Scale'].links[0].from_node,'operation','') == 'DOT_PRODUCT')
for frame,phase in moments:
    ton = color(lighting[phase][1],lighting[phase][2]/pi)
    warm = dict(evening=(1.2,.84,.8),dusk=(1.25,.78,.84),dawn=(1.15,.86,.86)).get(phase,(1.,1.,1.))
    key(strahl.inputs[0],'default_value',[t*w for t,w in zip(ton,warm)],frame)
bd.hills('Längenberg',[(-31,.9),(-24,1.1),(-17,.8),(-12,1.05),(-8,.7),(-4,.85),(0,.6),(3,.8),(6,1.05),(10,1.2),(14,1.),(20,1.1),(31,.8)],
         d=168.,foot=.458,haze=.36,lights=60,detail=.6)
gurten = bd.hills('Gurten',[(-31,.1),(8,.1),(11.4,.3),(13.6,.75),(15.2,1.6),(17.,2.25),(19.2,2.3),(21.4,1.9),(24,1.1),(31,.4)],d=136.,foot=.4605,haze=.22,detail=.7)
x,d,z = gurten.crest(18.4)
bd.put(bd.tv_tower(1.15,lattice=True,mast='8f979c'),'Gurtenturm',x,d,z-.06,haze=.2,paint=True)
sc['orbit_target'] = tuple(xyz(0,1,1.6))

for name,c in laub.items():
    c.draw(name,0,0,0)['breeze'] = .36
blueten.draw('Quayside planting',0,0,0)
beete.draw('Gartenbeete',0,0,0)
staemme.draw('Baumstämme',0,0,0)
laternen.draw('Laternen',0,0,0)

group('20  •  Licht')
for u,v,z,p,power,size in ((6.,-46.,4.,(0.,-6.,24.),60.,.5),(-40.,-44.,4.,(-30.,-8.,16.),54.,.5),(26.,-20.,6.,(4.,-4.,34.),46.,.4),
                           (12.,-24.,46.,(1.,-2.,72.),16.,.3),(-14.,-20.,44.,(-2.,-2.,70.),14.,.3)):
    scheinwerfer('Münster • Licht',am_muenster(u,v,z),am_muenster(*p),power,size,'ffd29a')
scheinwerfer('Zytglogge • Licht',(5.3,2.,.9),(4.6,4.6,2.1),44.,.4,'ffd29a')
for u,p in ((-9.,(-3.,30.)),(9.,(3.,44.))):
    x,d = dreh(13.4,8.8,-.06,u*.12,-2.4)
    scheinwerfer('Bundeshaus • Licht',(x,d,2.4),(13.4+p[0]*.06,9.3,.4+p[1]*.062),24.,.5,'ffd8a2')
for u in (2.,7.,12.):
    scheinwerfer('Kornhausbrücke • Licht',(*kornhaus(u,-3.),-1.6),(*kornhaus(u,0.),-1.),34.,.8,'ffcf98')
for (x,d),(u,v),z in (((-13.4,2.6),(-13.8,6.6),-2.),((-14.6,9.8),(-14.4,14.8),-1.2)):
    scheinwerfer('Steinbrücken • Licht',(x,d,stadt.base(d)-1.),(u,v,stadt.base(v)+z),20.,1.,'ffcf98')
for x in (-6.4,-2.,8.6,13.6):
    X,D,Z,_ = am_hang(bei(x),.9)
    scheinwerfer('Altstadt • Licht',(X,D-1.6,Z+1.),(*am_hang(bei(x),0.)[:2],.6),12.,1.,'ffc58a')
scheinwerfer('Gartenwirtschaft • Licht',(13.6,-26.6,.9),(14.2,-26.4,-2.),46.,.5,'ffc27c')
for s,o in ((-9.,4.2),(-1.,4.6),(6.4,4.4)):
    x,d,_ = am_ufer(s,o)
    scheinwerfer('Liegewiese • Licht',(x,d,1.4),(x,d+.6,-2.4),44.,.8,'ffc27c')
for x,d in ((3.9,.6),(4.,2.9)):
    lamp('Kornhausplatz • Licht',xyz(x,d,boden(x,d)+1.),12.,.3,'ffc27c')
