"""Innsbruck. From above the market hall on the right bank of the Inn, looking north-north-east (20 degrees).

A panorama of some 65 degrees is pressed into one picture. The row of Mariahilf stands straight across the river, the old
town at the far end of the Inn Bridge has moved in from the right, so that town tower, cathedral and Golden Roof fit beside
it. The house with the Golden Roof stands in the front row and looks at the viewer, and the cathedral shows its western front.
Behind the roofs Hötting climbs to the terrace of Hungerburg, then come the woods, alps, scree and gullies of the Nordkette
with the two stations of its cable car, and the paler Karwendel in the gap on the right. The dip in the crest above
Mariahilf is deeper than the real one: the evening sun stands in it.
"""
from bisect import bisect_right
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

import backdrop as bd
from civic import lathe, rings, saloon, tricolour, tyre_offset
from hillside import TreeSpan, aim_camera, color, foliage, key, lighting, moments

neigung, ferne = radians(12.5), 190.
aim_camera(xyz(0,-ferne*cos(neigung),2.32+ferne*sin(neigung)),12.5,480)
WASSER = -1.45                       # the Inn below its quays


def weich(t):
    t = np.clip(t,0.,1.)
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


# Both quays, downstream. The left one passes Mariahilf and St. Nikolaus, the right one the market and the old town.
LINKS = glatt([(-60,-22.6),(-46,-17.),(-36,-13.7),(-27,-11.4),(-18,-9.6),(-10,-8.2),(-4.6,-7.2),(-.7,-6.3),(.3,-5.5),(.72,-3.4),
               (.9,0),(1.1,5),(1.5,11),(2.2,19),(3.1,28),(4.3,38),(5.6,48)])
RECHTS = glatt([(-23,-88),(-17.5,-76),(-12.6,-66),(-8,-57.6),(-3.4,-50),(.8,-43),(4.2,-35.6),(6.8,-28),(8.5,-21),(9.2,-15),
                (8.7,-11.2),(7.3,-8.2),(6.,-5.4),(5.2,-1.6),(4.75,3),(4.45,9),(4.45,16),(4.9,25),(5.6,36),(6.5,48)])


class Abstand:
    """Signed distance from a line, kept in a table. Positive on the left of somebody who follows it."""
    x0,d0,h,n,m = -62.,-92.,.4,311,371

    def __init__(self,line):
        X,D = np.meshgrid(self.x0+self.h*np.arange(self.n),self.d0+self.h*np.arange(self.m),indexing='ij')
        self.t = np.full(X.shape,1e9)
        for (a,b),(p,q) in zip(line,line[1:]):
            u,v = p-a,q-b
            t = np.clip(((X-a)*u+(D-b)*v)/(u*u+v*v),0.,1.)
            e,f = X-a-t*u,D-b-t*v
            r = np.hypot(e,f)
            self.t = np.where(r < np.abs(self.t),np.copysign(r,u*f-v*e),self.t)

    def __call__(self,x,d):
        a,b = (np.clip((np.asarray(v,float)-o)/self.h,0,n-1.001) for v,o,n in ((x,self.x0,self.n),(d,self.d0,self.m)))
        i,j = a.astype(int),b.astype(int)
        a,b,t = a-i,b-j,self.t
        out = (t[i,j]*(1-a)+t[i+1,j]*a)*(1-b)+(t[i,j+1]*(1-a)+t[i+1,j+1]*a)*b
        return out if np.ndim(out) else float(out)


drüben = Abstand(LINKS)                                        # metres inland from the left quay
hier = (lambda tafel:lambda x,d:-tafel(x,d))(Abstand(RECHTS))  # and from the right one


class Weg:
    """A quay as a walk: s metres downstream from the place next to (x0, d0), o metres inland. Returns the bearing too."""
    def __init__(self,line,x0,d0,land):
        self.line,self.land,self.l = line,land,[0.]
        for (a,b),(p,q) in zip(line,line[1:]):
            self.l.append(self.l[-1]+hypot(p-a,q-b))
        self.null = min((hypot(x-x0,d-d0),l) for (x,d),l in zip(line,self.l))[1]

    def __call__(self,s,o=0.):
        s += self.null
        i = min(len(self.line)-2,max(0,bisect_right(self.l,s)-1))
        (x,d),(u,v) = self.line[i],self.line[i+1]
        t,a = (s-self.l[i])/(self.l[i+1]-self.l[i]),atan2(v-d,u-x)
        return *dreh(x+(u-x)*t,d+(v-d)*t,a,0,self.land*o),a


links,rechts = Weg(LINKS,-.7,-6.3,1),Weg(RECHTS,.8,-43.,-1)


def laengs(line,X,D):
    """Metres along the line to the place next to each point."""
    best,weg,s = np.full(X.shape,1e9),np.zeros(X.shape),0.
    for (a,b),(p,q) in zip(line,line[1:]):
        l = hypot(p-a,q-b)
        t = np.clip(((X-a)*(p-a)+(D-b)*(q-b))/(l*l),0.,1.)
        r = np.hypot(X-a-t*(p-a),D-b-t*(q-b))
        best,weg = np.where(r < best,r,best),np.where(r < best,s+t*l,weg)
        s += l
    return weg


stadt = bd.City('Innsbruck',1138,near=4.,far=80.,top=.468,turn=-.24,shrink=.36,cell=(7.,5.8),storey=.5,pitch=.36,street=.42,
                haze=(.03,.42),start=-2.)
stadt.hill(-15.,46.,19.,1.3,30.)
base,size = stadt.base,stadt.size


def pegel(d):
    """The river falls away with the ground of the far city."""
    return base(d)+WASSER*size(d)


# --- Materials ---------------------------------------------------------------------------

for name,tones in {'Quader':'b4b0a4 87837a','Quader hell':'d0cbbd a8a295','Beton':'c3beb2 9c978c','Beton hell':'d8d3c6 b3ada0','Pflaster':'b3aca0 8f887d',
                   'Holz':'96673d 663f25','Holz dunkel':'64432c 41291b','Holz grau':'b0a18a 82735f','Blech':'8e989b 687175','Sockel':'b7ae9e 90877a',
                   'Kupfer':'6fae94 47806b','Kupfer dunkel':'5f8f7d 40695a','Leder':'6b4a30 48301e'}.items():
    tone,shade = tones.split()
    surface(name,tone,.78,texture=(shade,(3.1,3.3,3.9),.01))
for name in ('Quader','Quader hell'):
    city_bond(material(name),True,course=.14)
PUTZ = {name:tones.split() for name,tones in dict(
    zitrone='f3dc6e dcbd4f',rosa='eba9a8 d38a88',himmel='a9c8e2 88abc9',minze='a8d8b8 86ba99',orange='eeab5e d18d42',weiß='f6f1e5 ded5c2',lachs='e79b80 ca7b61',
    creme='f2e5bb d8c896',flieder='cab7d8 ac97bd',grün='bfcf8c a0b16a',rot='cf7062 ae5449',türkis='94cbc6 73aca9',ocker='e2be78 c39c56',sand='e6d6b4 c9b68f',
    perle='dfe0da c2c2b8',blass='efd3c4 d3b3a2').items()}
for name,(tone,shade) in PUTZ.items():
    surface('Putz '+name,tone,.82,texture=(shade,(1.3,1.4,2.3),.008))
DACH = [city_pantiles(f'Dach {i}',tone,shade,rib=.085,course=.07) for i,(tone,shade) in enumerate(
    (('a5604b','7a4436'),('8f5444','683b30'),('b47158','875040'),('7c5b50','59403a'),('95705f','6d5045')))]
for name,tone,rough in (('Öffnung','35342e',.9),('Tür','553a29',.7),('Tür grün','3f5c49',.6),('Rahmen','f3eee2',.6),('Zier','f1ebdc',.7),('Zier ocker','d9b678',.7),
                        ('Laden grün','4f7158',.6),('Laden braun','7d5638',.6),('Laden rot','b4402f',.6),('Lack weiß','f5f3ec',.35),('Lack rot','c4281f',.35),
                        ('Lack blau','2f6aa8',.35),('Lack gelb','f0bd35',.4),('Lack orange','ee7a2a',.35),('Lack grün','3f9a5f',.35),('Lack schwarz','25282b',.4),
                        ('Lack grau','a8afb2',.4),('Tuch rot','c8372c',.8),('Tuch weiß','f6f0e2',.8),('Tuch grün','4f8a5c',.8),('Tuch gelb','efc04c',.8),
                        ('Tuch blau','4a7fae',.8),('Schaum','f4faf4',.5),('Schaum leicht','d3ebdd',.5),('Schaum fein','add6c2',.5),('Gummi','2b2c2e',.8),
                        ('Asphalt','77787a',.9),('Platten','c6bfb0',.85)):
    surface(name,tone,rough)
surface('Eisen','32343a',.45,.5)
surface('Messing','eab54a',.28,.75)
surface('Gold','e2a93c',.32,.8)
for i,tone in enumerate(('ffc648','f2ad2a','ffdb7a','cf8a1e')):
    surface(f'Goldschindel {i}',tone,.26,.42)
surface('Rinde','6f5b4b',.85,texture=('493a2f',(5.,5.,2.),.01))
for i,tone in enumerate(('2f4a20','47692b','628337','7f9c45','9fb253','c0c269','a9b98a')):
    foliage(f'Blatt {i}',tone)
for name,tone in (('Kerze','f7f1e2'),('Geranie','d0262f'),('Rose','e2607c'),('Rose hell','f6d3cf'),('Dotter','f2b52b'),('Kornblume','5d74cf'),('Margerite','f6f2e4')):
    foliage(name,tone)
scheiben = 'cool','cool','smoke','smoke','curtain','amber','honey'
wache = dict(night=1.,dusk=.85,evening=.16,dawn=.4,day=.01)   # floodlights and vehicles from dusk to dawn
shader = surface('Wagenfenster','55646c',.2,.2).node_tree.nodes['Principled BSDF']
shader.inputs['Emission Color'].default_value = color('ffbf72')
for frame,phase in moments:
    key(shader.inputs['Emission Strength'],'default_value',1.1*wache[phase],frame)


def kiesel():
    """Grey river gravel, every pebble in its own tone."""
    g = bd._Graph(surface('Kies','bdb9ae',.88,texture=('8d8a82',(3.,3.2,3.6),.012)))
    ort = g.node('NewGeometry').outputs['Position']
    stein = g.node('TexVoronoi',ort,None,9.5)
    ton = g.node('SeparateXYZ',stein.outputs['Color']).outputs[0]
    ton = g.blend(ton,color('949086'),color('dbd6c9'))
    ton = g.blend(g.node('MapRange',stein.outputs['Distance'],.28,.62,0.,.6).outputs[0],ton,color('77736a'))
    g.set(g.bs.inputs['Base Color'],g.blend(g.node('MapRange',g.noise(.6,3.),.35,.65,0.,.4).outputs[0],ton,color('a7a294')))


def belag(name,zonen,asphalt=(),strasse=0.,fuge=(.44,.29)):
    """Paving set out along the quay. zonen lists the tones by their distance from the water, asphalt the strips without
    joints, strasse half the width of a road that has its own line."""
    g = bd._Graph(surface(name,'b3aca0',.86,texture=('8f887d',(2.6,2.8,3.3),.005)))
    lage = g.node('Attribute',attribute_name='Lage').outputs['Vector']
    s,o,q = g.node('SeparateXYZ',lage).outputs
    ab,unter,mal = (lambda v,w:g.math('GREATER_THAN',v,w)),(lambda v,w:g.math('LESS_THAN',v,w)),(lambda v,w:g.math('MULTIPLY',v,w))
    ton = color(zonen[0][1])
    for wo,tone in zonen[1:]:
        ton = g.blend(ab(o,wo),ton,color(tone))
    glatt_ = 0.
    for u,v in asphalt:
        glatt_ = g.math('MAXIMUM',glatt_,mal(ab(o,u),unter(o,v)))
    strich = unter(g.math('PINGPONG',s,.55),.3)
    if strasse:
        glatt_ = g.math('MAXIMUM',glatt_,unter(q,strasse))
        ton = g.blend(unter(q,strasse+.07),ton,color('dcd7cb'))
        ton = g.blend(unter(q,strasse),ton,color('797a7c'))
        ton = g.blend(mal(unter(q,.03),unter(g.math('PINGPONG',g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position']).outputs[0],.5),.28)),ton,color('eeebe2'))
    for u,v in asphalt[:1]:
        ton = g.blend(mal(mal(ab(o,.5*(u+v)-.018),unter(o,.5*(u+v)+.018)),strich),ton,color('eeebe2'))
    platte = g.node('TexBrick',lage)
    for k,v in {'Color1':color('ffffff'),'Color2':color('e6dfd3'),'Mortar':color('a1988c'),'Scale':1.,'Mortar Size':.007,'Brick Width':fuge[0],'Row Height':fuge[1]}.items():
        platte.inputs[k].default_value = v
    ton = g.blend(g.math('MULTIPLY',g.math('SUBTRACT',1.,glatt_),.75),ton,platte.outputs['Color'],'MULTIPLY')
    g.set(g.bs.inputs['Base Color'],g.blend(1.,ton,g.node('MapRange',g.noise(1.1,4.),.3,.7,.86,1.05).outputs[0],'MULTIPLY'))
    return name


kiesel()


# --- Walls and houses --------------------------------------------------------------------

class Teil:
    """A corner of a batch with an origin, a bearing and a scale of its own."""
    def __init__(self,b,x,d,z=0.,a=0.,k=1.):
        self.b,self.o,self.k,self.c,self.s = b,(x,d,z),k,cos(a)*k,sin(a)*k

    def at(self,p):
        return self.o[0]+p[0]*self.c-p[1]*self.s, self.o[1]+p[0]*self.s+p[1]*self.c, self.o[2]+p[2]*self.k

    def add(self,vs,fs,m):
        self.b.add([self.at(p) for p in vs],fs,m)

    def face(self,points,m):
        self.b.face([self.at(p) for p in points],m)

    def tube(self,p,q,r,m,tip=None,n=5):
        self.b.tube(self.at(p),self.at(q),r*self.k,m,None if tip is None else tip*self.k,n)

    def vertical(self,x,y,z0,z1,r,m,tip=None,n=6):
        self.tube((x,y,z0),(x,y,z1),r,m,tip,n)

    def block(self,x,y,z,w,d,h,m):
        self.add([(x+i*w/2,y+j*d/2,z+l*h/2) for l in (-1,1) for j in (-1,1) for i in (-1,1)],
                 [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m)


class Wand:
    """A wall seen from outside. u runs along it, z up and out towards the viewer."""
    def __init__(self,b,x=0.,y=0.,a=0.,out=0.):
        self.b,self.a,self.c,self.s = b,a,cos(a),sin(a)
        self.x,self.y = x+out*self.s,y-out*self.c

    def at(self,u,z,out=0.):
        return self.x+u*self.c+out*self.s, self.y+u*self.s-out*self.c, z

    def seite(self,u,o,v,p):
        """The wall over a line in the plan from (u, o) to (v, p), and its length."""
        (x,y,_),(i,j,_) = self.at(u,0,o),self.at(v,0,p)
        return Wand(self.b,(x+i)/2,(y+j)/2,atan2(j-y,i-x)),hypot(i-x,j-y)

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
        self.b.add([self.at(u,z,o) for o in (back,out) for path in (outer,inner) for u,z in path],
                   [q for i in range(n-1) for q in ((i+2*n,i+2*n+1,i+3*n+1,i+3*n),(i,i+1,i+2*n+1,i+2*n),(i+n+1,i+n,i+3*n,i+3*n+1))],m)


def eckig(u,z,w,h):
    return [(u-w/2,z),(u+w/2,z),(u+w/2,z+h),(u-w/2,z+h)]


def rund(u,z,w,h,n=6):
    r = w/2
    return [(u-r,z),(u+r,z)]+[(u+r*cos(pi*i/n),z+h-r+r*sin(pi*i/n)) for i in range(n+1)]


def kreis(u,z,r,n=12):
    return [(u+r*cos(2*pi*i/n),z+r*sin(2*pi*i/n)) for i in range(n)]


def kasten(b,x,d,a,w,q,z0,z1,m,top=False):
    vs = [(*dreh(x,d,a,s*w/2,t*q/2),z) for z in (z0,z1) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    b.add(vs,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]+[(4,5,6,7)]*top,m)


def fenster(f,u,z,w,h,r,k=1.,rahmen='Rahmen',laden=None,kopf=False,blumen=False,platz=9.):
    e = .032*k
    f.raised(eckig(u,z-e,w+2*e,h+2*e),.02*k,rahmen)
    f.flat(eckig(u,z,w,h),.025*k,r.choice(scheiben))
    f.flat(eckig(u+.04*w,z,.024*k,h),.03*k,'Rahmen')
    f.flat(eckig(u,z+.63*h,w,.024*k),.034*k,'Rahmen')
    f.bar(u,z-e-.028*k,w+3.4*e,.028*k,.05*k,rahmen)
    if kopf:
        f.bar(u,z+h+e,w+3.6*e,.036*k,.055*k,rahmen)
    if laden:
        # Neighbouring shutters share the pier between two windows.
        l = min(.46*w,(platz-w-2*e)/2-.008*k)
        for s in (-1,1):
            f.bar(u+s*(w/2+e+l/2+.002*k),z-.6*e,l,h+1.2*e,.03*k,laden)
    if blumen:
        m = r.choice(('Geranie','Geranie','Rose'))
        f.bar(u,z-e-.05*k,w+1.6*e,.05*k,.1*k,'Blatt 1',.05*k)
        for i in range(5):
            f.bar(u+(i/4-.5)*w*.92,z-e+r.uniform(-.02,.01)*k,.07*k,.06*k,r.uniform(.09,.12)*k,m,.045*k)


def bogen(f,u,w,h,k,zier,fill='Öffnung',pane=None,out=.03):
    """An opening under a round arch with its moulding."""
    f.flat(rund(u,0.,w,h),.006*k,fill)
    if pane:
        f.flat(rund(u,.02*k,.84*w,.93*h),.012*k,pane)
    a,c = rund(u,0.,w+.08*k,h+.04*k),rund(u,0.,w,h)
    f.ring(a[1:]+a[:1],c[1:]+c[:1],out*k,zier)


def dach(b,x,d,z,a,w,span,k,slope,m,*,walm=0.,over=.1,giebel=None,kick=.14):
    """Tiled roof with a kick at the eaves. The ridge runs along the front. Returns its height."""
    eave,knee = span+kick*k,.72*span
    zr = z+.894*span*slope+.02*k
    zk,ze = zr-knee*slope,zr-knee*slope-(eave-knee)*.62*slope
    o = w/2+over*k
    if walm >= 1:
        # Hipped on all four sides. A narrow house keeps a stump of ridge.
        e0,e1 = w/2+kick*k,max(.03,w/2-.82*span)
        rows = [(e0,eave,ze),(e1+(e0-e1)*.72*span/eave,knee,zk),(e1,.012,zr)]
        ecken = (-1,-1),(1,-1),(1,1),(-1,1)
        for (p,q,h),(u,v,g) in zip(rows,rows[1:]):
            lo,hi = [[(*dreh(x,d,a,s*i,t*j),l) for s,t in ecken] for i,j,l in ((p,q,h),(u,v,g))]
            for i in range(4):
                b.face([lo[i],lo[(i+1)%4],hi[(i+1)%4],hi[i]],m)
        for i,(s,t) in enumerate(ecken):
            u,v = ecken[(i+1)%4]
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
        if giebel:
            f.flat([(-span,z),(span,z)]+([(vh,zh-.05*k),(-vh,zh-.05*k)] if walm else [(0,zr-.05*k)]),0,giebel)
        rand = [(-eave,ze),(-knee,zk)]+([(-vh,zh),(vh,zh)] if walm else [(0,zr)])+[(knee,zk),(eave,ze)]
        for (p,q),(u,v) in zip(rand,rand[1:]):
            b.face([f.at(p,q-.09*k,over*k),f.at(u,v-.09*k,over*k),f.at(u,v,over*k),f.at(p,q,over*k)],m)
    return zr


def gauben(f,zr,slope,w,p,n,k,r,m,wall):
    """A row of n small gabled dormers. f passes through the ridge, zr is its height."""
    s,h,z = .34*k,.32*k,zr-p*slope
    q = p-h/max(.2,slope-.42)
    for i in range(n):
        u = (w-.5*k)*((i+.5)/n-.5)
        f.flat([(u-s/2,z-.03*k),(u+s/2,z-.03*k),(u+s/2,z+h),(u-s/2,z+h)],p,wall)
        for t,out,mat in ((.33,.02,r.choice(scheiben)),(.03,.03,'Rahmen')):
            f.flat([(u-t*s,z+.07*k),(u+t*s,z+.07*k),(u+t*s,z+.84*h),(u-t*s,z+.84*h)],p+out*k,mat)
        e = .66*s
        f.b.face([f.at(u-e,z+h-.03*k,p+.07*k),f.at(u+e,z+h-.03*k,p+.07*k),f.at(u+e,zr-q*slope+.02*k,q),f.at(u-e,zr-q*slope+.02*k,q)],m)
        f.b.face([f.at(u-e,z+h-.075*k,p+.07*k),f.at(u+e,z+h-.075*k,p+.07*k),f.at(u+e,z+h-.03*k,p+.07*k),f.at(u-e,z+h-.03*k,p+.07*k)],m)
        for o in (-1,1):
            f.b.face([f.at(u+o*s/2,z,p),f.at(u+o*s/2,zr-q*slope,q),f.at(u+o*s/2,z+h,p)][::o],wall)


def erker(f,u,z0,n,s,w,p,wand,zier,deckung,r,k=1.,eckig_=False,blumen=False):
    """A bay window on a corbel, n storeys of height s, with a small roof of its own."""
    e = (.12 if eckig_ else .62)*p
    plan = [(u-w/2,0.),(u-w/2+e,p),(u+w/2-e,p),(u+w/2,0.)]
    z1 = z0+n*s
    for i,((a,o),(c,q)) in enumerate(zip(plan,plan[1:])):
        g,l = f.seite(a,o,c,q)
        g.flat(eckig(0,z0,l,z1-z0),0.,wand)
        for j in range(n):
            if l > .16*k:
                fenster(g,0,z0+(j+.27)*s,min(.28*k,.56*l),.5*s,r,k,zier,blumen=blumen and i == 1 and j == 0)
        for z,h in ((z0-.01*k,.05*k),(z1-.05*k,.07*k)):
            g.bar(0,z,l+.03*k,h,.025*k,zier)
        # The corbel tapers back to the wall, the roof leans against it.
        m = [f.at(u+(t-u)*.62,z0-.24*k,.06*b_) for t,b_ in ((a,o),(c,q))]
        f.b.face([m[0],m[1],f.at(c,z0,q),f.at(a,z0,o)],wand)
        t = [f.at(u+(v-u)*1.12,z1+.02*k,b_*1.16) for v,b_ in ((a,o),(c,q))]
        h = [f.at(u+(v-u)*.5,z1+.02*k+.2*k+.3*p,.0+.12*b_) for v,b_ in ((a,o),(c,q))]
        f.b.face([t[0],t[1],h[1],h[0]],deckung)


def krone(b,f,x,d,a,w,q,h,kind,wand,zier,deckung,r,k=1.):
    """The top of a house: parapet, stepped or curved gable, open gable, half-hipped roof or eaves with dormers."""
    c,schild = dreh(x,d,a,0,q/2),kind in ('gerade','stufen','bogen')
    if schild:
        dach(b,*dreh(x,d,a,0,q/2+.06*k),h-.05*k,a+pi/2,q-.16*k,w/2-.006*k,k,.42 if kind == 'gerade' else .62,deckung,over=0.,kick=0.)
    if kind == 'gerade':
        f.bar(0,h-.07*k,w+.02*k,.1*k,.07*k,zier)
        f.raised(eckig(0,h-.1*k,w,.33*k),.004,wand,-.12*k)
        f.bar(0,h+.23*k,w+.04*k,.04*k,.035*k,zier,-.15*k)
        for i in range(3):
            # Small openings light the loft behind the parapet.
            f.flat(eckig((i-1)*.3*w,h+.08*k,.13*k,.09*k),.009,'Öffnung')
    elif kind == 'stufen':
        st,hw = .2*k,(.5*w,.35*w,.2*w)
        pts = [(w/2,h+st),(hw[1],h+st),(hw[1],h+2*st),(hw[2],h+2*st),(hw[2],h+3*st)]
        f.raised([(-w/2,h-.1*k),(w/2,h-.1*k)]+pts+[(-u,z) for u,z in pts[::-1]],.004,wand,-.12*k)
        f.bar(0,h-.05*k,w+.01*k,.05*k,.04*k,zier)
        for i in range(2):
            for s in (-1,1):
                f.bar(s*(hw[i]+hw[i+1])/2,h+(i+1)*st,hw[i]-hw[i+1]+.05*k,.035*k,.035*k,zier,-.15*k)
        f.bar(0,h+3*st,2*hw[2]+.06*k,.04*k,.035*k,zier,-.15*k)
        fenster(f,0,h+.14*k,.17*k,.26*k,r,k,zier)
    elif kind == 'bogen':
        pts = [(w/2,h+.08*k)]+[(w/2-.24*w*sin(t),h+.08*k+.28*k*(1-cos(t))) for t in (pi/8*i for i in range(1,5))]
        pts += [(.26*w*cos(t),h+.36*k+.3*k*sin(t)) for t in (pi/10*i for i in range(1,6))]
        pts += [(-u,z) for u,z in pts[-2::-1]]
        f.raised([(-w/2,h-.1*k),(w/2,h-.1*k)]+pts,.004,wand,-.12*k)
        f.ring([(1.05*u,h+1.05*(z-h)+.025*k) for u,z in pts],pts,.035*k,zier,-.15*k)
        f.bar(0,h-.05*k,w+.01*k,.05*k,.05*k,zier)
        f.raised(kreis(0,h+.3*k,.1*k),.02*k,zier)
        f.flat(kreis(0,h+.3*k,.075*k),.026*k,r.choice(scheiben))
    elif kind in ('giebel','walm'):
        dach(b,*c,h,a+pi/2,q+.02*k,w/2,k,.92,deckung,walm=.36 if kind == 'walm' else 0.,over=.09,giebel=wand,kick=.08)
        g = Wand(b,x,d,a,.01*k)
        g.bar(0,h-.04*k,w-.01,.045*k,.03*k,zier)
        for u in (-.15*w,.15*w):
            fenster(g,u,h+.13*k,.15*k,.24*k,r,k,zier)
    else:
        f.bar(0,h-.09*k,w-.01,.08*k,.05*k,zier)
        zr = dach(b,*c,h,a,w,q/2,k,.85,deckung,over=.01,giebel=wand,kick=.1)
        gauben(Wand(b,*c,a),zr,.85,w,.66*q/2,max(1,round(w/(.75*k))),k,r,deckung,wand)
    for i in range(r.choice((1,2,2))):
        u,v = (-1)**i*w*r.uniform(.2,.34),q*r.uniform(.3,.62)
        y = h+(.34*k if schild else .42*k)
        b.block(*dreh(x,d,a,u,v),y,.2*k,.17*k,.6*k,r.choice(('Dach 1','Sockel','Putz sand')))
        b.block(*dreh(x,d,a,u,v),y+.31*k,.25*k,.22*k,.05*k,'Sockel')
        for s in (-1,1):
            b.vertical(*dreh(x,d,a,u+s*.055*k,v),y+.33*k,y+.42*k,.035*k,'Dach 0',n=6)


def buergerhaus(b,x,d,a,w,q,h,r,*,wand,deckung='Dach 0',zier='Zier',floors=4,bays=3,oben='gerade',unten='laden',laden=None,erker_=(),kopf=(1,),
                k=1.,tief=.4,blumen=0.,seite=False,markise=None):
    """A town house between its neighbours. (x, d) is the middle of the front, h the height of its eaves. erker_ lists
    bay windows as (place along the front, first floor, floors, width)."""
    s = h/(floors+.16)
    eg = 1.16*s
    kasten(b,*dreh(x,d,a,0,q/2),a,w,q,-tief,h,wand)
    f = Wand(b,x,d,a)
    f.bar(0,-tief,w-.006,tief+.13*k,.028*k,'Sockel')
    f.bar(0,eg-.05*k,w-.004,.05*k,.04*k,zier)
    if unten == 'laden':
        t = r.choice((-1,1))
        bogen(f,t*.31*w,.21*w,.82*eg,k,zier,pane=r.choice(('Tür','Tür','Tür grün')))
        f.raised(eckig(-t*.14*w,.13*k,.52*w,.62*eg),.03*k,'Holz dunkel')
        for i in (-1,0,1):
            f.flat(eckig(-t*.14*w+i*.168*w,.17*k,.15*w,.52*eg),.036*k,r.choice(('honey','amber','cool','honey')))
        if markise:
            z,u0 = .84*eg,-t*.14*w
            n = 6
            for i in range(n):
                p,q_ = u0+(i/n-.5)*.58*w,u0+((i+1)/n-.5)*.58*w
                m = markise if i%2 else 'Tuch weiß'
                b.face([f.at(p,z-.13*k,.3*k),f.at(q_,z-.13*k,.3*k),f.at(q_,z+.03*k,.04*k),f.at(p,z+.03*k,.04*k)],m)
                b.face([f.at(p,z-.19*k,.3*k),f.at(q_,z-.19*k,.3*k),f.at(q_,z-.13*k,.3*k),f.at(p,z-.13*k,.3*k)],m)
    elif unten == 'tor':
        bogen(f,0,.27*w,.84*eg,k,zier,pane=r.choice(('Tür','Tür grün')))
        for s_ in (-1,1):
            bogen_ = rund(s_*.32*w,.26*k,.17*w,.5*eg)
            f.raised(rund(s_*.32*w,.23*k,.17*w+.07*k,.5*eg+.07*k),.02*k,zier)
            f.flat(bogen_,.026*k,r.choice(scheiben+('honey',)))
    else:
        # The arcades of the old town.
        n = 2 if w < 1.25*k else 3
        for i in range(n):
            bogen(f,((i+.5)/n-.5)*w*.96,.74*w/n,.8*eg,k,zier,pane=r.choice(('honey','smoke','amber')))
    breit = min(.27*k,.5*w/bays)
    decken = [(u,first,first+count) for u,first,count,_ in erker_]
    weite = {u:l for u,_,_,l in erker_}
    for i in range(1,floors):
        z = eg+(i-1)*s
        for j in range(bays):
            u = (j+.5-bays/2)*.94*w/bays
            if any(first <= i < last and abs(u-v) < weite[v]/2+breit/2+.02*k for v,first,last in decken):
                continue
            fenster(f,u,z+.24*s,breit,.55*s,r,k,zier,laden,kopf=i in kopf,blumen=r.random() < blumen,platz=.94*w/bays)
        if i == 1 or r.random() < .3:
            f.bar(0,z+.98*s-.02*k,w-.004,.026*k,.02*k,zier) if i < floors-1 else None
    for u,first,count,l in erker_:
        erker(f,u,eg+(first-1)*s+.1*s,count,s*.98,l,.23*k,wand,zier,r.choice(('Kupfer dunkel','Blech',deckung)),r,k,blumen=r.random() < 2*blumen)
    if seite:
        g = Wand(b,*dreh(x,d,a,-w/2,q/2),a-pi/2)
        for i in range(1,floors):
            for j in range(max(1,round(q/(.62*k)))):
                n = max(1,round(q/(.62*k)))
                fenster(g,(j+.5-n/2)*.92*q/n,eg+(i-1)*s+.24*s,breit,.55*s,r,k,zier,laden,platz=.92*q/n)
        g.bar(0,-tief,q-.01,tief+.13*k,.028*k,'Sockel')
        g.bar(0,eg-.05*k,q-.004,.05*k,.04*k,zier)
    krone(b,f,x,d,a,w,q,h,oben,wand,zier,deckung,r,k)


# --- Trees, people and lamps -------------------------------------------------------------

laub,staemme,laternen = {},city_parts(),city_parts()
GRUEN = dict(linde=(0,1,2,3),kastanie=(0,1,2,3),obst=(1,2,3,3),weide=(2,3,4,4),silber=(1,2,6,4),birke=(1,2,3,4))
KLEIDER = 'c8503c','f0e6d2','3f6d8f','d9a23c','6f8f5a','8d6b94','2f3a4a','e3a08c','eeeae0','4a6f9c'
HAUT = 'ebad87','d99a72','c1845a','a36643'
HAAR = '49342a','322a23','c9a279','8a6a4c'
HOSEN = '293445','443b3a','4a595f','c9b79a'


def bueschel(c,p,w,r,tones,n,size=.13):
    """A dark heart of foliage under a skin of loose leaves."""
    rows = []
    for i,(z,k) in enumerate(((-.78,.44),(-.24,.84),(.42,.78),(.84,.34))):
        rows.append([p+Vector((cos(t)*(q:=w*k*r.uniform(.86,1.08)),sin(t)*q,.86*w*z)) for t in (2*pi*(j+.31*i)/6 for j in range(6))])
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


def baum(x,d,h,kind='linde',n=11,leaves=60,z=0.,group='Lime trees',size=.14,breit=1.,kerzen=0):
    c = laub.setdefault(group,city_parts())
    r = Random(round(x*317)+round(d*1291))
    span = TreeSpan(x,d,z,c)
    fork = Vector((x+.03*h,d,z+.36*h))
    staemme.tube((x,d,z-.05),fork,.034*h,'Rinde',.02*h,n=6)
    for i in range(n):
        a,t = 2.4*i+r.uniform(-.2,.2),i/max(1,n-1)
        out = breit*h*.25*sqrt(max(0.,1-(1.7*t-.62)**2))*r.uniform(.8,1.12) if t < .93 else 0.
        p,w = Vector((x+out*cos(a),d+out*sin(a),z+h*(.47+.4*t))),h*r.uniform(.14,.19)
        if i < 7:
            staemme.tube(fork,p,.013*h,'Rinde',.004*h,n=3)
        bueschel(c,p,w,r,GRUEN[kind],leaves,size)
        for j in range(kerzen):
            # The white candles of the horse chestnut stand upright on the crown.
            t_,e = 2.4*j+a+r.uniform(-.3,.3),r.uniform(.05,.95)
            q = sqrt(1-e*e)*w*1.02
            f = p+Vector((q*cos(t_),q*sin(t_),.88*e*w))
            c.tube(f,f+Vector((r.uniform(-.02,.02),r.uniform(-.02,.02),.052*h)),.0125*h,'Kerze',.003*h,n=4)
    span.finish()


def kastanie(x,d,h,group='Chestnut canopy',n=14,leaves=150):
    baum(x,d,h,'kastanie',n,leaves,0.,group,.105,1.08,6)


def busch(x,d,w,kind='linde',leaves=26,z=0.,group='Bank scrub'):
    c = laub.setdefault(group,city_parts())
    span,r = TreeSpan(x,d,z,c),Random(round(x*213)+round(d*911))
    a = r.uniform(0,2*pi)
    for i,(o,k) in enumerate(((.1,.78),(.62,.56),(.7,.48))[:1 if w < .25 else 3]):
        bueschel(c,Vector((x+o*w*cos(a+2.3*i),d+o*w*sin(a+2.3*i),z+.62*k*w)),k*w,r,GRUEN[kind],leaves,.2)
    span.finish()


def mensch(b,x,d,z,h,r,hemd=None):
    """Somebody on foot, h tall. Larger figures have arms."""
    a,hose,haut,hemd = r.uniform(0,2*pi),r.choice(HOSEN),r.choice(HAUT),hemd or r.choice(KLEIDER)
    for s in (-.055,.055):
        b.tube((x+s*h*cos(a),d+s*h*sin(a),z),(x+.5*s*h*cos(a),d+.5*s*h*sin(a),z+.45*h),.041*h,hose,n=4)
    b.vertical(x,d,z+.39*h,z+.81*h,.105*h,hemd,.138*h,n=6)
    b.vertical(x,d,z+.81*h,z+.95*h,.06*h,haut,.083*h,n=6)
    b.vertical(x,d,z+.915*h,z+h,.093*h,r.choice(HAAR),.062*h,n=6)
    if h > .6:
        for s in (-1,1):
            p = (x+s*.13*h*cos(a),d+s*.13*h*sin(a),z+.77*h)
            q = (x+s*.17*h*cos(a+.3),d+s*.17*h*sin(a+.3)-.03*h,z+.5*h)
            b.tube(p,q,.034*h,hemd,.026*h,n=4)
            b.vertical(q[0],q[1],q[2]-.05*h,q[2]+.01*h,.026*h,haut,n=4)


def gruppe(b,x,d,z,n,h,r):
    a = r.uniform(0,2*pi)
    for j in range(n):
        o = (j-(n-1)/2)*.42*h
        mensch(b,x+o*cos(a),d+o*sin(a),z,h*r.uniform(.9,1.1)*(r.uniform(.64,1.) if j > 1 else 1.),r)


def sitzen(b,x,d,z,a,k,r,hemd=None,hose=None):
    """Somebody who sits and looks along a."""
    at = lambda u,v,h:(*dreh(x,d,a,u*k,v*k),z+h*k)
    haut,hemd,hose = r.choice(HAUT),hemd or r.choice(KLEIDER),hose or r.choice(HOSEN)
    b.tube(at(0,0,.03),at(-.04,0,.34),.085*k,hemd,.105*k,n=6)
    for s in (-1,1):
        b.tube(at(0,.06*s,.07),at(.24,.09*s,.1),.05*k,hose,.04*k,n=5)
        b.tube(at(.24,.09*s,.1),at(.32,.09*s,-.1),.038*k,hose,.028*k,n=4)
        b.tube(at(-.03,.11*s,.31),at(.12,.14*s,.14),.028*k,hemd,n=4)
    b.tube(at(-.04,0,.34),at(-.035,0,.47),.055*k,haut,.075*k,n=6)
    b.tube(at(-.05,0,.43),at(-.04,0,.53),.082*k,r.choice(HAAR),.05*k,n=6)


def rad(b,x,d,z,a,k,farbe):
    """A bicycle. The nose points along a, k is the length of the wheelbase."""
    q = Teil(b,x,d,z,a,k)
    for u in (-.5,.5):
        q.tube((u,-.02,.33),(u,.02,.33),.33,'Gummi',n=12)
        q.tube((u,-.03,.33),(u,.03,.33),.26,'Lack grau',n=10)
    for (u,h),(v,i) in (((-.5,.33),(-.18,.86)),((-.18,.82),(.36,.88)),((-.1,.33),(.36,.84)),((.5,.33),(.34,1.02)),((-.5,.33),(-.1,.33)),((-.1,.33),(-.18,.86))):
        q.tube((u,0,h),(v,0,i),.035,farbe,n=4)
    q.tube((.34,-.2,1.02),(.34,.2,1.02),.03,'Eisen',n=4)
    return q


def radler(b,x,d,z,a,k,hemd,helm='Lack weiß'):
    """Somebody on a bicycle."""
    q = rad(b,x,d,z,a,k,hemd)
    q.tube((-.2,0,.95),(.02,0,1.52),.17,hemd,.2,6)
    q.tube((.02,0,1.52),(.08,0,1.74),.09,'d99a72',.12,6)
    q.tube((.06,0,1.7),(.04,0,1.88),.15,helm,.07,6)
    for s in (-1,1):
        q.tube((-.16,s*.1,.92),(.12,s*.12,.7+.12*s),.09,'39506a',.07,5)
        q.tube((.12,s*.12,.7+.12*s),(-.08,s*.12,.3+.1*s),.06,'39506a',.05,4)
        q.tube((.02,s*.18,1.46),(.32,s*.2,1.06),.055,hemd,n=4)


def schirm(b,x,d,z,h,w,m):
    """Parasol with a pale valance."""
    b.vertical(x,d,z,z+h,.018*h,'Lack weiß',n=5)
    lathe(b,x,d,[(z+.76*h,w),(z+.8*h,1.01*w)],'Tuch weiß',8)
    lathe(b,x,d,[(z+.8*h,1.02*w),(z+1.02*h,.05*w)],m,8)


def tisch(b,x,d,z,k,r,gaeste=3):
    b.vertical(x,d,z,z+.42*k,.03*k,'Eisen',n=5)
    lathe(b,x,d,[(z+.42*k,.27*k),(z+.45*k,.27*k)],'Holz',8)
    for i in range(2):
        b.vertical(x+(i-.4)*.2*k,d-.05*k,z+.45*k,z+.55*k,.03*k,('honey','Lack weiß')[i],n=5)
    for i in range(gaeste):
        a = 2*pi*(i+r.uniform(-.2,.2))/gaeste
        X,D = x+.5*k*cos(a),d+.5*k*sin(a)
        b.block(X,D,z+.12*k,.2*k,.2*k,.24*k,'Tuch grün')
        sitzen(b,X,D,z+.24*k,a+pi,k,r)


def parkbank(b,x,d,a,r,gaeste=0):
    """A park bench that looks along (sin a, -cos a)."""
    q = Teil(b,x,d,0.,a)
    for u in (-.5,.5):
        q.block(u,.02,.15,.05,.36,.3,'Eisen')
        q.tube((u,.18,.28),(u,.26,.68),.022,'Eisen',n=4)
    for v in (-.13,0.,.13):
        q.block(0,v,.32,1.32,.11,.035,'Holz')
    for z in (.45,.6):
        q.block(0,.21,z,1.32,.035,.11,'Holz')
    for i in range(gaeste):
        p = q.at(((i-(gaeste-1)/2)*.46+r.uniform(-.06,.06),.03,.32))
        sitzen(b,p[0],p[1],p[2],a-pi/2+r.uniform(-.2,.2),.82,r)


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


def scheinwerfer(name,p,q,power,groesse,tint='ffc17c'):
    """Floodlight from p towards q, camera-local."""
    ob = lamp(name,xyz(*p),power,groesse,tint,xyz(*q))
    ob.visible_glossy = False                   # No bright spot on the river.
    for frame,phase in moments:
        key(ob.data,'energy',power*wache[phase],frame)


def gischt(b,x,y,a,l,w,z,t=0.):
    """A sliver of foam, 2l long and 2w wide, lying along the direction a. It thins out as t goes to 1."""
    c,s = cos(a),sin(a)
    b.face([(x-l*c,y-l*s,z),(x+w*s,y-w*c,z),(x+l*c,y+l*s,z),(x-w*s,y+w*c,z)],('Schaum','Schaum leicht','Schaum fein')[min(2,int(3*t))])


# --- River and banks ---------------------------------------------------------------------

def netz(name,X,D,Z,keep,mat,lage=None,glatt_=True):
    """A grid of ground or water. keep marks its cells, lage adds three values to every corner."""
    n = X.shape[1]
    i,j = np.nonzero(keep)
    used,quads = np.unique(np.stack((i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1),1),return_inverse=True)
    x,d,z = (np.broadcast_to(v,X.shape).ravel()[used].tolist() for v in (X,D,Z))
    ob = mesh(name,[xyz(*p) for p in zip(x,d,z)],quads.reshape(-1,4).tolist(),mat,glatt_)
    if lage:
        ob.data.attributes.new('Lage','FLOAT_VECTOR','POINT').data.foreach_set(
            'vector',np.stack([np.broadcast_to(v,X.shape).ravel()[used] for v in lage],1).astype(np.float32).ravel())
    return ob,used


def streifen(name,paths,m,b=None):
    """Faces between neighbouring paths, laid from the left of the line to its right."""
    p_ = b or city_parts()
    for p,q in zip(paths,paths[1:]):
        for i in range(len(p)-1):
            p_.face([p[i],q[i],q[i+1],p[i+1]],m)
    return None if b else p_.draw(name,0,0,0)


def schnitte(line,profil):
    """Paths along a line. profil(x, d) lists (metres to the right, height)."""
    rows = []
    for (x,d),(p,q),(u,v) in zip(line,[line[0],*line],[*line[1:],line[-1]]):
        l = hypot(u-p,v-q)
        rows.append([(x+o*(v-q)/l,d-o*(u-p)/l,z) for o,z in profil(x,d)])
    return [list(p) for p in zip(*rows)]


group('10  •  Inn')
MITTE = glatt([(-60,-50),(-40,-42),(-24,-35),(-12,-28.5),(-4,-22),(1.6,-15.5),(3.7,-10),(3.7,-5),(3.,0),(2.8,6),(2.9,13),(3.4,21),(4.2,30),(5.2,40),(6.1,48)])


def inn():
    """Milky jade-green water from the glaciers of the Engadine and the Oetztal. Paler threads follow the current."""
    X,D = np.meshgrid(np.arange(-33.,11.,.47),np.arange(-74.,47.,.44),indexing='ij')
    l,r = -drüben(X,D),-hier(X,D)
    nah = (l > -.42)&(r > -.42)
    keep = nah[:-1,:-1]|nah[1:,:-1]|nah[:-1,1:]|nah[1:,1:]
    grund = np.array([pegel(d) for d in D[0].tolist()])[None,:]
    Z = grund+.008*np.sin(1.3*X+1.9*D+.7*np.sin(.8*X+.9*D))+.005*np.sin(2.3*X+4.4*D+.7*np.cos(1.9*D))
    l,r = np.maximum(l,0.),np.maximum(r,0.)
    quer,weg = l/np.maximum(l+r,.01),laengs(MITTE,X,D)
    quer = quer+.014*np.sin(.7*weg+5.*quer)*np.sin(pi*quer)
    netz('Inlet',X,D,Z,keep,'Fjord',(.17*weg,22.*quer,np.exp(-np.minimum(l,r)/.8)))
    g = bd._Graph(material('Fjord'))
    lage = g.node('Attribute',attribute_name='Lage').outputs['Vector']
    ufer = g.node('SeparateXYZ',lage).outputs[2]
    lauf = g.node('VectorMath',lage,(1.,1.,0.),operation='MULTIPLY').outputs[0]
    def faden(scale,detail,shift,low,high):
        at = g.node('VectorMath',lauf,(shift,shift,shift),operation='ADD').outputs[0]
        return g.node('MapRange',g.node('TexNoise',at,None,scale,detail,.62).outputs[0],low,high,0.,1.).outputs[0]
    ton = g.blend(faden(.62,4.,0.,.32,.68),color('3f8f74'),color('86cba8'))
    ton = g.blend(g.math('MULTIPLY',faden(2.1,4.,7.,.52,.72),.45),ton,color('d3eedd'))
    ton = g.blend(g.math('MULTIPLY',ufer,.5),ton,color('b3d6b4'))
    g.set(g.bs.inputs['Base Color'],ton)
    g.bs.inputs['Metallic'].default_value = 0.
    g.bs.inputs['Roughness'].default_value = .2
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .02


inn()

group('11  •  Ufer')


def boden(name,line,feld,xs,ds,mat,wo,weg=None):
    """Level ground behind a quay. The corners that would hang over the river are drawn back to its edge."""
    X,D = np.meshgrid(xs,ds,indexing='ij')
    t,e = feld(X,D),.1
    gx,gd = feld(X+e,D)-feld(X-e,D),feld(X,D+e)-feld(X,D-e)
    l,zug = np.maximum(np.hypot(gx,gd),1e-6),np.maximum(0.,-t)
    P,Q = X+gx/l*zug,D+gd/l*zug
    land,frei_ = t > 0,wo(X,D)|(t <= 0)
    ecken = lambda v:np.stack((v[:-1,:-1],v[1:,:-1],v[:-1,1:],v[1:,1:]))
    keep = ecken(land).any(0)&ecken(frei_).all(0)
    Z = np.array([base(d) for d in Q.ravel().tolist()]).reshape(Q.shape)
    q = weg(P,Q) if weg else 0*P+99.
    return netz(name,P,Q,Z,keep,mat,(laengs(line,P,Q),np.maximum(t,0.),q),False)


STRASSE = [(8.9,-11.6),(12.,-12.9),(17.,-14.2),(23.,-15.2),(30.,-16.)]       # from the bridge towards the market place
boden('Road bed',LINKS,drüben,np.arange(-31.,2.6,.42),np.arange(-20.,24.,.42),
      belag('Pflaster links',((0.,'cbc5b7'),(.72,'dad5c8'),(.79,'7b7c7e'),(1.6,'dad5c8'),(1.66,'c2b9aa')),((.79,1.6),)),
      lambda x,d:drüben(x,d) < np.where(d < 1.,4.4,2.2))
boden('Road bed',RECHTS,hier,np.arange(-12.,29.,.62),np.arange(-74.,32.,.62),
      belag('Pflaster rechts',((0.,'d2cabb'),(1.5,'efe9dc'),(1.56,'b98c7a'),(2.3,'efe9dc'),(2.36,'c9bca4')),((1.56,2.3),),1.3),
      lambda x,d:np.where(d < 1.4,hier(x,d) < 40.,hier(x,d) < 1.9),
      lambda x,d:np.min([np.hypot(x-a-(t:=np.clip(((x-a)*(p-a)+(d-b)*(q-b))/((p-a)**2+(q-b)**2),0.,1.))*(p-a),d-b-t*(q-b))
                         for (a,b),(p,q) in zip(STRASSE,STRASSE[1:])],0))
streifen('Worn stone',schnitte(LINKS,lambda x,d:((0.,base(d)+.01),(.17*size(d),pegel(d)-.6))),'Quader')
streifen('Worn stone',schnitte(RECHTS,lambda x,d:((-.17*size(d),pegel(d)-.6),(0.,base(d)+.01))),'Quader')
streifen('Mauerkronen',schnitte(LINKS,lambda x,d:tuple((o*size(d),base(d)+z*size(d)) for o,z in ((-.15,-.05),(-.15,.075),(.06,.075),(.06,-.06)))),'Quader hell')
BRUESTUNG = [p for p in RECHTS if p[1] < -13.4]
streifen('Mauerkronen',schnitte(BRUESTUNG,lambda x,d:((-.05,-.09),(-.05,.24),(-.09,.25),(-.09,.31),(.33,.31),(.33,.25),(.29,.24),(.29,-.05))),'Quader hell')
streifen('Mauerkronen',schnitte([p for p in RECHTS if p[1] > -8.6],lambda x,d:tuple((o*size(d),base(d)+z*size(d)) for o,z in ((-.06,-.06),(-.06,.075),(.15,.075),(.15,-.05)))),'Quader hell')


def huegel(name,X,D,Z):
    ob,_ = netz(name,X,D,Z,np.ones((X.shape[0]-1,X.shape[1]-1),bool),'Kies')
    return ob


def kiesbank():
    """Gravel at the foot of the left quay."""
    s = np.arange(-34.,-4.9,.34)
    breit = 3.3*np.exp(-((s+21)/8.)**2)+1.5*np.exp(-((s+8.4)/2.1)**2)+.5*bd._noise(s*.6,0*s,3)-.35
    T = np.array([0.,.18,.42,.66,.86,1.])
    H = np.array([.5,.42,.3,.17,.05,-.16])
    ort = np.array([[links(u,.12-(.12+max(.1,w))*t)[:2] for t in T.tolist()] for u,w in zip(s.tolist(),breit.tolist())])
    X,D = ort[...,0],ort[...,1]
    voll = np.clip(breit/1.6,.0,1.)[:,None]
    Z = np.array([pegel(d) for d in D.ravel().tolist()]).reshape(D.shape)+np.where(H > 0,H*voll,H)-.14*(1-np.clip(breit/.4,0,1))[:,None]
    Z = Z+.07*(bd._noise(X*1.3,D*1.3,5)-.5)*voll*(T < 1)
    # Paths run away from the viewer towards the quay, so turn the grid to face up.
    huegel('Gravel',X[:,::-1],D[:,::-1],Z[:,::-1])


INSEL = (-4.6,-25.6,.62,5.2,1.45)                   # a bar in the river: middle, bearing, half length and half width


def insel(u,v):
    """The point u, v metres from the middle of the bar, along and across it."""
    return dreh(*INSEL[:2],INSEL[2],u,v)


def inselhoehe(u,v):
    a,b = INSEL[3:]
    k = 1-(u/a)**2-(v/(b*(1-.32*u/a)))**2
    return .46*np.clip(k,-1,1)**1 if k > 0 else .3*max(-1.,k)


def bank():
    U,V = np.meshgrid(np.linspace(-1.12,1.12,46)*INSEL[3],np.linspace(-1.25,1.25,15)*INSEL[4],indexing='ij')
    V = V*np.sqrt(np.clip(1.24-(U/INSEL[3])**2,.05,1))+.22*np.sin(.7*U+1.)
    X,D = dreh(INSEL[0],INSEL[1],INSEL[2],U,V)
    Z = np.array([inselhoehe(u,v) for u,v in zip(U.ravel().tolist(),V.ravel().tolist())]).reshape(U.shape)
    Z = Z+.09*(bd._noise(X*1.6,D*1.6,8)-.5)*(Z > -.1)
    huegel('Gravel',X,D,WASSER+Z)


kiesbank()
bank()


def stein(b,x,d,z,w,r,m='Quader'):
    """A boulder or a cobble, flattened by the river."""
    a,n = r.uniform(0,6.2),6
    rows = [[(x+k*w*cos(a+2*pi*i/n)*(q:=r.uniform(.85,1.12)),d+k*w*.74*sin(a+2*pi*i/n)*q,z+h*w) for i in range(n)] for h,k in ((-.3,.86),(.12,1.),(.44,.62))]
    rings(b,rows,m)


def geroell():
    b,r = city_parts(),Random(61)
    for i in range(170):
        s = r.uniform(-33.,-5.4)
        w = 3.3*exp(-((s+21)/8.)**2)+1.5*exp(-((s+8.4)/2.1)**2)-.1
        if w > .2:
            o = r.uniform(.1,1.02)*w
            x,d,_ = links(s,-o)
            stein(b,x,d,pegel(d)+max(-.03,.42*(1-o/w)*min(1.,w/1.6)),r.choice((.07,.09,.12,.2)),r,r.choice(('Quader','Quader hell','Beton','Sockel')))
    for i in range(110):
        t,q = r.uniform(0,2*pi),sqrt(r.uniform(.2,1.05))
        u,v = INSEL[3]*q*cos(t),INSEL[4]*q*sin(t)
        stein(b,*insel(u,v),WASSER+max(-.04,inselhoehe(u,v)),r.choice((.06,.08,.11,.17)),r,r.choice(('Quader','Quader hell','Beton','Sockel')))
    # Boulders guard the piers and the upstream tip of the bar.
    for x,d,w in ((*insel(-5.5,.1),.42),(*insel(-5.9,-.5),.3),(*insel(-5.1,-.7),.26),(2.6,-14.6,.34),(3.4,-15.4,.26),(-13.4,-17.2,.36),(-14.4,-16.6,.28),(-19.,-28.,.4),
                  (-20.,-27.2,.3),(4.6,-29.4,.36),(5.2,-28.4,.26)):
        stein(b,x,d,pegel(d)-.02,w,r,'Quader')
    # Driftwood
    for u,v,l,a in ((-3.2,.3,1.1,.4),(-2.9,.1,.8,.75),(2.6,-.35,1.2,-.2)):
        x,d = insel(u,v)
        z = WASSER+inselhoehe(u,v)
        c = (x+l*cos(a),d+l*sin(a),z+.16)
        b.tube((x,d,z+.05),c,.06,'Holz grau',.028,6)
        for t,e in ((.55,.7),(.78,-.8)):
            p = Vector((x,d,z+.05)).lerp(Vector(c),t)
            b.tube(p,p+Vector((.3*cos(a+e),.3*sin(a+e),.12)),.026,'Holz grau',.01,4)
    b.draw('Steine',0,0,0)
    for u,v,w in ((-1.9,.25,.44),(-1.1,-.3,.36),(-.3,.3,.5),(.7,-.1,.4),(1.5,.3,.34)):
        busch(*insel(u,v),w,'silber' if w > .4 else 'weide',34,WASSER+inselhoehe(u,v)-.05)
    r = Random(8)
    for s in (-30.,-27.4,-25.2,-22.6,-20.4,-17.6,-14.2,-9.4,-7.9):
        x,d,_ = links(s,-r.uniform(.25,.7))
        busch(x,d,r.uniform(.3,.5),r.choice(('silber','weide','obst')),30,pegel(d)+.24)
    # Ivy hangs over the coping of the old quay.
    for i,s in enumerate((-31.,-28.4,-24.,-19.4,-16.2,-12.4,-10.8,-6.3,-4.2,-1.9)):
        for j in range(4):
            x,d,_ = links(s+r.uniform(-.7,.7),-.16)
            busch(x,d,r.uniform(.17,.24),'linde' if i%2 else 'obst',22,-.42-.3*j*r.random()-.12*(i%3))


geroell()


# --- Mariahilf ---------------------------------------------------------------------------

group('12  •  Mariahilf')
FRONT = lambda x:float(np.interp(x,[-46,-26,-18,-10,-4.6,-.4],[-14.6,-8.95,-7.35,-5.95,-4.95,-4.15]))
# Width, eaves, storeys, bays, plaster, top, ground floor, bay windows, shutters, awning. From the bridge upstream.
REIHE = ((1.5,4.05,4,3,'orange','gerade','laden',((0.,2,2,.62),),None,'Tuch rot'),
         (1.36,4.5,5,2,'himmel','stufen','tor',(),None,None),
         (1.52,4.1,4,3,'zitrone','bogen','laden',((-.42,2,2,.5),(.42,2,2,.5)),None,'Tuch grün'),
         (1.3,4.62,5,2,'weiß','gerade','tor',((0.,2,3,.56),),None,None),
         (1.56,4.2,4,3,'rosa','giebel','laden',(),'Laden grün','Tuch blau'),
         (1.38,4.55,5,2,'minze','stufen','tor',((.3,2,3,.48),),None,None),
         (1.62,4.05,4,3,'creme','walm','laden',(),'Laden braun','Tuch rot'),
         (1.36,4.6,5,2,'lachs','gerade','tor',((0.,2,3,.56),),None,None),
         (1.5,4.2,4,3,'türkis','bogen','laden',(),None,'Tuch gelb'),
         (1.34,4.5,5,2,'zitrone','stufen','tor',((-.3,2,3,.46),),None,None),
         (1.66,4.05,4,3,'flieder','traufe','laden',((0.,2,2,.62),),None,'Tuch grün'),
         (1.42,4.5,5,3,'weiß','gerade','tor',(),'Laden grün',None),
         (1.5,4.15,4,3,'rot','bogen','laden',((.44,2,2,.48),),None,'Tuch rot'),
         (1.36,4.55,5,2,'himmel','giebel','tor',(),None,None),
         (1.64,4.1,4,3,'grün','walm','laden',((0.,2,2,.62),),'Laden braun','Tuch blau'),
         (1.38,4.6,5,2,'rosa','gerade','tor',(),None,None),
         (1.56,4.1,4,3,'orange','stufen','laden',(),'Laden grün','Tuch grün'),
         (1.44,4.4,5,3,'creme','gerade','tor',((0.,2,2,.6),),None,None),
         (1.6,4.1,4,3,'minze','walm','laden',(),None,'Tuch rot'))


def mariahilf():
    """The coloured row: narrow houses shoulder to shoulder, four or five storeys high."""
    x,fugen = -.4,[]
    b = city_parts()
    for i,(w,h,floors,bays,farbe,oben,unten,erker_,laden,markise) in enumerate(REIHE):
        if not i%5 and i:
            b.draw(f'Mariahilf • {i//5}',0,0,0)
            b = city_parts()
        m = x-w/2
        a = atan2(FRONT(m+.7)-FRONT(m-.7),1.4)
        buergerhaus(b,m,FRONT(m)+(0.,.05,.02,.07)[i%4],a,w,2.7+.2*(i%3),h,Random(300+i),wand='Putz '+farbe,deckung=DACH[(0,3,1,4,2)[i%5]],
                    zier='Zier ocker' if farbe in ('weiß','creme') and i%2 else 'Zier',floors=floors,bays=bays,oben=oben,unten=unten,
                    laden=laden,erker_=erker_,kopf=((1,),(1,2),(2,))[i%3],blumen=(.0,.18,.0,.3)[i%4],markise=markise,tief=.12)
        fugen.append(x)
        x -= w+.012
    b.draw('Mariahilf • Ende',0,0,0)
    return fugen


FUGEN = mariahilf()


def mariahilfkirche():
    """The round baroque church of the parish: an octagon under a low dome with a lantern, and a porch towards the river."""
    b,w = city_parts(),'Putz creme'
    lathe(b,0,0,[(-.4,1.12),(4.36,1.12)],w,8,pi/8)
    lathe(b,0,0,[(4.34,1.17),(4.44,1.22),(4.52,1.22)],'Zier',8,pi/8)
    lathe(b,0,0,[(4.52,1.22),(4.66,1.13),(4.96,1.),(5.26,.76),(5.48,.46),(5.58,.28)],'Blech',16,pi/16)
    lathe(b,0,0,[(5.52,.25),(5.98,.235)],w,8,pi/8)
    lathe(b,0,0,[(5.98,.29),(6.06,.31),(6.22,.2),(6.34,.07),(6.6,.015)],'Kupfer dunkel',10)
    lathe(b,0,0,[(6.56,.04),(6.62,.065),(6.68,.025)],'Gold',8)
    for i in range(8):
        f = Wand(b,0,0,-pi+i*pi/4,1.12*cos(pi/8))
        if f.c < -.2:
            continue
        f.raised(rund(0,2.9,.36,1.1),.03,'Zier')
        f.flat(rund(0,2.95,.27,1.),.036,'honey')
        for s in (-1,1):
            f.bar(s*.4,-.4,.08,4.76,.045,'Zier')
        g = Wand(b,0,0,-pi+i*pi/4,.24*cos(pi/8))
        g.flat(rund(0,5.62,.1,.26),.01,'Öffnung')
    return b


stadt.put(mariahilfkirche(),-7.55,4.4,.1,name='Mariahilfkirche',haze=.03,scale=.9)


def uferstrasse():
    """The road along the row: railing, small trees, lamps, parked cars, people."""
    b,r = city_parts(),Random(12)
    paar = [links(-30.+.62*i,.02) for i in range(50)]
    paar = [p for p in paar if p[0] < .2]
    for (x,d,_),(u,v,_) in zip(paar,paar[1:]):
        b.vertical(x,d,.06,.36,.013,'Eisen',n=4)
        for z in (.35,.25,.15):
            b.tube((x,d,z),(u,v,z),.012 if z > .3 else .008,'Eisen',n=4)
    b.draw('Geländer • Mariahilf',0,0,0)
    # Trees and lamps stand before the party walls and leave the fronts free.
    for i,x in enumerate(FUGEN[1:]):
        s = next(s for s in (.1*k for k in range(20,-400,-1)) if links(s,.42)[0] <= x)
        X,D,_ = links(s,.42)
        if i%2:
            laterne(X,D,0.,.98,26. if i in (1,3,5,9,13) else 0.)
        else:
            baum(X,D,1.75+.2*(i%3),('linde','kastanie','birke')[i%3],8,30,0.,'Lime trees',.17)
            lathe(b:=city_parts(),X,D,[(0.,.2),(.05,.2)],'Kies',8)
            b.draw('Baumscheibe',0,0,0)
    lack = 'e9e6df','b8403a','35557a','3c3f45','d9d6cf','5d7f5a','c9b48a','6f8fa3'
    for i,s in enumerate((-2.6,-4.1,-6.9,-8.4,-11.6,-15.4,-16.9,-20.8,-24.4)):
        x,d,a = links(s,1.42)
        saloon('Auto',x,d,-tyre_offset(1.02),1.02,a+pi,lack[(3*i+1)%8])
    for i,s in enumerate((-5.4,-13.2,-19.)):
        x,d,a = links(s,.99)
        saloon('Auto',x,d,-tyre_offset(1.02),1.02,a,lack[(5*i+2)%8])
    b = city_parts()
    for s,o,n in ((-.9,.36,2),(-2.1,1.9,2),(-3.3,.3,1),(-4.7,.32,3),(-5.6,1.92,2),(-7.3,.34,2),(-8.8,1.9,3),(-10.4,.3,2),(-12.3,1.9,2),(-14.,.34,3),(-16.4,.3,1),(-18.3,1.9,2),
                  (-20.2,.32,2),(-22.4,1.92,2),(-25.,.34,2)):
        x,d,_ = links(s,o)
        gruppe(b,x,d,0.,n,.45,r)
    for s,o,m in ((-3.9,.58,'c8503c'),(-9.6,.55,'3f6d8f'),(-15.1,.58,'d9a23c'),(-21.5,.56,'6f8f5a')):
        x,d,a = links(s,o)
        radler(b,x,d,0.,a+pi*(s < -12),.28,m)
    b.draw('Leute • Mariahilf',0,0,0)


uferstrasse()


# --- The bridge --------------------------------------------------------------------------

group('13  •  Innbrücke')
A,B = (.02,-5.62),(8.98,-11.72)
BR,BL = atan2(B[1]-A[1],B[0]-A[0]),hypot(B[0]-A[0],B[1]-A[1])
PFEILER = .32*BL,.68*BL
auf = lambda u,v:dreh(*A,BR,u,v)
hoch = lambda u:.02+.15*sin(pi*min(1.,max(0.,u/BL)))


def innbruecke():
    """Three flat spans of concrete that thicken over the piers. A tall road between two broad footways."""
    b,n = city_parts(),32
    unten = lambda u:hoch(u)-.3-.36*max(exp(-((u-p)/1.05)**2) for p in PFEILER)-.2*(exp(-(u/.8)**2)+exp(-((BL-u)/.8)**2))
    us = [-.12+(BL+.95)*i/n for i in range(n+1)]
    baender = ((-1.12,-.66,'Platten'),(-.66,-.03,'Asphalt'),(-.03,.0,'Lack weiß'),(.0,.66,'Asphalt'),(.66,1.12,'Platten'))
    for i,(u,v) in enumerate(zip(us,us[1:])):
        for p,q,m in baender:
            m = 'Asphalt' if m == 'Lack weiß' and i%2 else m
            b.face([(u,p,hoch(u)),(v,p,hoch(v)),(v,q,hoch(v)),(u,q,hoch(u))],m)
        for s in (-1,1):
            # Edge beam, the haunched girder behind it and the soffit.
            for y,z0,z1,m in ((1.17,lambda t:hoch(t)-.11,lambda t:hoch(t)+.05,'Beton hell'),(.9,unten,lambda t:hoch(t)-.1,'Beton')):
                b.face([(u,s*y,z0(u)),(v,s*y,z0(v)),(v,s*y,z1(v)),(u,s*y,z1(u))][::-s],m)
            b.face([(u,s*1.17,hoch(u)+.05),(v,s*1.17,hoch(v)+.05),(v,s*1.1,hoch(v)+.05),(u,s*1.1,hoch(u)+.05)][::-s],'Beton hell')
            b.face([(u,s*1.17,hoch(u)-.11),(v,s*1.17,hoch(v)-.11),(v,s*.9,hoch(v)-.1),(u,s*.9,hoch(u)-.1)][::s],'Beton')
        b.face([(u,.9,unten(u)),(v,.9,unten(v)),(v,-.9,unten(v)),(u,-.9,unten(u))],'Beton')
    for p in PFEILER:
        plan = [(-.24,-.86),(0,-1.3),(.24,-.86),(.24,.86),(0,1.3),(-.24,.86)]
        grund = pegel(auf(p,0)[1])
        rings(b,[[(p+k*x,k*y,z) for x,y in plan] for k,z in ((1.12,grund-.7),(1.06,grund+.16),(1.,grund+.18),(1.,unten(p)-.12),(1.1,unten(p)-.1),(1.1,unten(p)+.02))],'Quader hell')
    b.draw('Innbrücke',*A,0,BR)
    b,r = city_parts(),Random(4)
    m = 24
    for s in (-1,1):
        for i in range(m+1):
            u = .06+(BL-.12)*i/m
            b.block(u,s*1.13,hoch(u)+.2,.028,.028,.3,'Eisen')
            if i < m:
                v = .06+(BL-.12)*(i+1)/m
                for z in (.35,.26,.17,.09):
                    b.tube((u,s*1.13,hoch(u)+z),(v,s*1.13,hoch(v)+z),.014 if z > .3 else .007,'Eisen',n=4)
                if i%3 == 1:
                    # Window boxes with geraniums hang outside the rail.
                    w = (u+v)/2
                    b.block(w,s*1.2,hoch(w)+.25,.36,.1,.09,'Holz dunkel')
                    for j in range(9):
                        b.block(w+(j/8-.5)*.34,s*(1.2+r.uniform(-.02,.04)),hoch(w)+.31+r.uniform(-.02,.03),.06,.08,.07,r.choice(('Geranie','Geranie','Rose','Blatt 2')))
    b.draw('Innbrücke • Geländer',*A,0,BR)
    for u,p in ((1.7,26.),(BL/2,26.),(BL-1.7,26.)):
        laterne(*auf(u,-1.02),hoch(u),1.05,p)
        laterne(*auf(u,1.02),hoch(u),1.05,0.)
    b = city_parts()
    for u,v,n in ((.9,-.9,2),(2.2,-.88,1),(3.4,-.92,3),(4.6,.9,2),(5.6,-.9,2),(6.5,.9,1),(7.4,-.9,2),(8.6,-.88,2),(9.6,.9,2),(10.2,-.9,1)):
        gruppe(b,*auf(u,v),hoch(u),n,.46,r)
    radler(b,*auf(2.9,-.5),hoch(2.9),BR,.29,'c8503c')
    radler(b,*auf(7.9,.5),hoch(7.9),BR+pi,.29,'3f6d8f','Lack gelb')
    b.draw('Leute • Innbrücke',0,0,0)
    saloon('Auto',*auf(1.4,.33),hoch(1.4)-tyre_offset(1.05),1.05,BR+pi,'e9e6df')
    saloon('Auto',*auf(8.9,-.34),hoch(8.9)-tyre_offset(1.05),1.05,BR,'35557a')


def bus(u,v,l=2.7,w=.62):
    """A plain red city bus."""
    b = city_parts()
    for x0,x1,z0,z1,m,e in ((-l/2,l/2,.1,.36,'Lack rot',0.),(-l/2+.02,l/2-.02,.36,.66,'Wagenfenster',.012),(-l/2,l/2,.66,.8,'Lack rot',0.),(-l/2+.4,l/2-.3,.8,.87,'Lack grau',.12)):
        b.block((x0+x1)/2,0,(z0+z1)/2,x1-x0,w-2*e,z1-z0,m)
    for i in range(8):
        x = -l/2+.14+(l-.28)*i/7
        for s in (-1,1):
            b.block(x,s*(w/2-.004),.51,.045,.02,.3,'Lack rot' if i%3 else 'Lack schwarz')
    for x in (-.31*l,.3*l):
        for s in (-1,1):
            b.tube((x,s*(w/2-.07),.1),(x,s*(w/2+.012),.1),.1,'Gummi',n=10)
    for s in (-1,1):
        b.block(l/2+.004,s*.22,.24,.02,.1,.07,'opal')
        b.block(-l/2-.004,s*.22,.24,.02,.08,.07,'b43020')
    b.draw('Stadtbus',*auf(u,v),hoch(u),BR+(pi if v > 0 else 0.))


innbruecke()
bus(4.9,.34)


# --- Old town ----------------------------------------------------------------------------

group('14  •  Altstadt')
ZEILE = lambda x:-2.3-.3*(x-5.75)                   # the fronts of the old town
SCHRÄG = -atan2(.3,1.)


def goldenes_dachl():
    """The late Gothic house with its show balcony. Two storeys of loggia stand on pillars under a roof of gilded shingles."""
    b,r,w,h,q = city_parts(),Random(1500),1.86,3.72,2.5
    kasten(b,0,q/2,0.,w,q,-.3,h,'Putz weiß')
    f = Wand(b,0,0,0.)
    f.bar(0,-.3,w-.006,.42,.028,'Sockel')
    for u in (-.74,.74):
        bogen(f,u,.3,.66,1.,'Quader hell',pane='honey')
    for i in range(4):
        z = .86+i*.7
        for u in ((-.77,.77) if i < 3 else (-.72,-.28,.28,.72)):
            fenster(f,u,z+.14,.21 if i < 3 else .25,.4,r,1.,'Zier ocker',kopf=i < 3,blumen=i == 1)
        f.bar(0,z-.03,w-.004,.03,.025,'Zier ocker')
    f.bar(0,h-.08,w-.01,.08,.055,'Zier ocker')
    zr = dach(b,0,q/2,h,0.,w,q/2,1.,.95,DACH[1],over=.03,giebel='Putz weiß',kick=.1)
    gauben(Wand(b,0,q/2,0.),zr,.95,w,.66*q/2,3,1.,r,DACH[1],'Putz weiß')
    # The oriel: vaulted porch, closed storey with coats of arms, open loggia with reliefs.
    t,l = .58,1.14
    bogen(f,0,.7,.7,1.,'Quader hell',pane='smoke')
    for s in (-1,1):
        b.block(s*(l/2-.06),-t+.06,.33,.11,.11,.72,'Quader hell')
        b.block(s*(l/2-.06),-t+.06,.66,.15,.15,.06,'Quader hell')
    kasten(b,0,-t/2,0.,l,t,.7,1.44,'Putz sand',True)
    o = Wand(b,0,-t,0.)
    o.ring([(l/2,0.),(l/2,.7),(-l/2,.7),(-l/2,0.)],[(l/2-.12,0.),(l/2-.12,.46),(-l/2+.12,.46),(-l/2+.12,0.)],.002,'Quader hell',-.1)
    for i in range(6):
        u = (i-2.5)*.18
        o.raised(eckig(u,.77,.125,.17),.02,('Lack rot','Zier','Lack gelb','Tuch blau','Zier','Lack rot')[i])
        o.flat(eckig(u,.8,.06,.1),.026,('Lack gelb','Tuch rot','Lack schwarz','Zier','Tuch grün','Zier')[i])
    for i in range(4):
        fenster(o,(i-1.5)*.262,1.03,.16,.3,r,.8,'Zier ocker')
    seiten = [Wand(b,s*l/2,-t/2,s*pi/2) for s in (-1,1)]
    for g in seiten:
        fenster(g,0,1.03,.2,.3,r,.8,'Zier ocker')
        g.bar(0,.77,.36,.17,.02,'Lack rot')
    b.block(0,-t/2-.02,1.46,l+.08,t+.06,.05,'Quader hell')
    # Loggia: painted back wall, ten reliefs on the parapet, slender columns.
    f.flat(eckig(0,1.5,l-.1,.62),.006,'Putz lachs')
    for i in range(5):
        f.flat(eckig((i-2)*.2,1.72,.12,.3),.012,('Putz ocker','Putz rot','Putz türkis','Putz rosa','Putz grün')[i])
    o.bar(0,1.485,l,.24,.0,'Putz sand',-.05)
    for i in range(8):
        u = (i-3.5)*.139
        o.raised(eckig(u,1.51,.11,.185),.018,'Zier')
        o.flat(rund(u,1.525,.05,.14),.024,('Putz lachs','Putz ocker','Putz türkis')[i%3])
    for s in (-1,1):
        b.block(s*(l/2-.025),-t/2,1.605,.05,t-.02,.24,'Putz sand')
        b.block(s*(l/2-.03),-t+.03,1.92,.05,.05,.42,'Quader hell')
        b.block(s*.16,-t+.03,1.92,.04,.04,.42,'Quader hell')
        b.block(s*(l/2-.03),-.1,1.92,.05,.05,.42,'Quader hell')
    o.bar(0,1.725,l+.03,.03,.02,'Quader hell',-.07)
    b.block(0,-t/2,2.13,l+.02,t+.02,.05,'Holz dunkel')
    # Gilded shingles in overlapping rows, hipped at both ends. No two of them catch the light in the same way.
    n,z0,z1,o_ = 10,2.13,2.98,.024
    def rand(k,ab):
        return (l/2+.09)*(1-.3*k)+ab,(t+.1)*(1-k)+ab,z0+(z1-z0)*k
    for i in range(n):
        (a,c,z),(e,g_,y) = rand(i/n,o_),rand((i+1)/n,.004)
        for s,count in ((0,15),(-1,7),(1,7)):
            for j in range(count):
                p,q_ = ((j+f)/count+(.5/count if i%2 and 0 < j+f < count else 0.) for f in (0,1))
                if s:
                    ecken = [(s*a,-c+c*p,z),(s*a,-c+c*q_,z),(s*e,-g_+g_*q_,y),(s*e,-g_+g_*p,y)][::s]
                else:
                    ecken = [(-a+2*a*p,-c,z),(-a+2*a*q_,-c,z),(-e+2*e*q_,-g_,y),(-e+2*e*p,-g_,y)]
                b.face(ecken,f'Goldschindel {r.choice((0,0,1,1,2,3))}')
        b.face([(-a,-c,z-.02),(a,-c,z-.02),(a,-c,z),(-a,-c,z)],'Goldschindel 3')
        for s in (-1,1):
            b.face([(s*a,-c,z-.02),(s*a,0.,z-.02),(s*a,0.,z),(s*a,-c,z)][::s],'Goldschindel 3')
    b.block(0,-.03,z1+.02,.9,.07,.05,'Gold')
    for s in (-1,1):
        b.vertical(s*.44,-.03,z1+.03,z1+.18,.022,'Gold',.006,6)
    for u in (-.78,.8):
        b.block(u,q/2+.2,zr+.02,.18,.18,.62,DACH[1])
        b.block(u,q/2+.2,zr+.35,.23,.23,.05,'Sockel')
    return b


def stadtturm():
    """Town tower: square shaft with dials, viewing gallery, round upper storey, onion cap and lantern."""
    b,w,m = city_parts(),1.24,'Putz perle'
    b.block(0,0,2.2,w,w,6.,m)
    for z,h,o in ((.9,.07,.05),(2.6,.06,.05),(4.02,.06,.05)):
        b.block(0,0,z,w+2*o,w+2*o,h,'Quader hell')
    for a in (0.,pi/2,-pi/2,pi):
        f = Wand(b,0,0,a,w/2)
        for s in (-1,1):
            # Dressed stones at the corners.
            for i in range(15):
                f.bar(s*(w/2-(.09 if i%2 else .065)),.98+i*.27,.18 if i%2 else .13,.2,.02,'Quader hell')
        for z in (3.1,1.4,2.1):
            f.raised(rund(0,z,.26,.42),.02,'Quader hell')
            f.flat(rund(0,z+.03,.17,.33),.026,'Öffnung')
        f.raised(kreis(0,4.52,.36,20),.03,'Quader hell')
        f.flat(kreis(0,4.52,.31,20),.036,'Lack weiß')
        for i in range(12):
            t = pi*i/6
            f.flat([(p[0]+.25*cos(t),p[1]+4.52+.25*sin(t)) for p in ((-.014,-.014),(.014,-.014),(.014,.014),(-.014,.014))],.041,'Lack schwarz')
        for t,l,k in ((1.05,.17,.02),(-.35,.25,.014)):
            c,s = cos(t),sin(t)
            f.flat([(-k*s,4.52+k*c),(k*s,4.52-k*c),(l*c+k*s*.5,4.52+l*s-k*c*.5),(l*c-k*s*.5,4.52+l*s+k*c*.5)][::-1],.046,'Gold')
        # The gallery rests on corbels.
        for i in range(6):
            f.raised([((i-2.5)*.22-.04,5.0),((i-2.5)*.22+.04,5.0),((i-2.5)*.22+.04,5.2),((i-2.5)*.22-.04,5.2)],.13,'Quader hell')
    b.block(0,0,5.24,w+.36,w+.36,.1,'Quader hell')
    for a in (0.,pi/2,-pi/2,pi):
        f = Wand(b,0,0,a,w/2+.16)
        f.bar(0,5.53,w+.3,.03,.0,'Eisen',-.03)
        for i in range(17):
            f.bar((i-8)*.094,5.29,.018,.24,-.004,'Eisen',-.022)
    for s in (-1,1):
        for t in (-1,1):
            # Little turrets on the corners of the shaft.
            x,y = s*(w/2-.03),t*(w/2-.03)
            lathe(b,x,y,[(5.29,.15),(5.86,.15)],m,8)
            lathe(b,x,y,[(5.86,.19),(5.93,.2),(6.05,.11),(6.2,.05),(6.4,.008)],'Kupfer',8)
    lathe(b,0,0,[(5.29,.5),(6.56,.5)],m,16)
    lathe(b,0,0,[(6.5,.54),(6.56,.6),(6.62,.6)],'Quader hell',16)
    for i in range(8):
        f = Wand(b,0,0,i*pi/4+pi/8,.5*cos(pi/16))
        f.flat(rund(0,5.56,.18,.7),.012,'Öffnung')
        f.flat(rund(0,5.6,.12,.34),.02,'amber')
    lathe(b,0,0,[(6.6,.62),(6.68,.66),(6.82,.71),(7.,.7),(7.16,.6),(7.3,.44),(7.42,.3),(7.56,.21),(7.7,.18)],'Kupfer',20)
    for i in range(8):
        t = i*pi/4+pi/8
        b.block(.155*cos(t),.155*sin(t),7.83,.04,.04,.28,'Zier')
    b.vertical(0,0,7.68,7.98,.09,'Öffnung',n=8)
    lathe(b,0,0,[(7.95,.22),(8.,.23),(8.1,.19),(8.22,.1),(8.34,.05),(8.6,.018)],'Kupfer',12)
    lathe(b,0,0,[(8.56,.03),(8.63,.06),(8.7,.03)],'Gold',8)
    b.vertical(0,0,8.68,8.86,.012,'Gold',.004,5)
    return b


def dom():
    """The baroque cathedral of Saint James: two towers with green caps, a curved front and the dome over the choir."""
    b,m = city_parts(),'Putz sand'
    for s in (-1,1):
        b.block(s*.62,0,1.75,.56,.56,3.5,m)
        for z in (1.62,2.5,3.44):
            b.block(s*.62,0,z,.64,.64,.07,'Quader hell')
        for a in (0.,pi/2,-pi/2):
            f = Wand(b,s*.62,0,a,.28)
            f.flat(rund(0,2.66,.24,.6),.012,'Öffnung')
            f.flat(rund(0,1.78,.2,.46),.012,'smoke')
            f.raised(eckig(0,.3,.36,1.1),.02,'Quader hell')
        lathe(b,s*.62,0,[(3.46,.36),(3.56,.38),(3.72,.33),(3.86,.2),(3.96,.15),(4.1,.15),(4.14,.19),(4.24,.15),(4.36,.06),(4.7,.01)],'Kupfer',12,pi/12)
    f = Wand(b,0,.02,0.,0.)
    b.block(0,.22,1.3,.72,.4,2.6,'Quader hell')
    f.flat(rund(0,.0,.3,.7),.012,'Tür')
    f.flat(rund(0,1.05,.34,.7),.012,'honey')
    f.raised([(-.36,2.56),(.36,2.56),(.3,2.76),(.12,2.98),(-.12,2.98),(-.3,2.76)],.02,m,-.12)
    kasten(b,0,2.1,0.,1.5,3.4,0,2.05,m)
    dach(b,0,2.1,2.05,pi/2,3.4,.75,.9,.9,DACH[1],over=.02,giebel=m,kick=.08)
    for s in (-1,1):
        g = Wand(b,s*.75,2.1,s*pi/2)
        for i in range(4):
            g.flat(rund((i-1.5)*.78,.7,.3,1.),.012,'honey')
    lathe(b,0,3.7,[(1.9,.82),(3.05,.82)],m,12,pi/12)
    lathe(b,0,3.7,[(3.03,.88),(3.12,.9),(3.3,.84),(3.62,.64),(3.86,.36),(3.94,.22)],'Kupfer',18)
    lathe(b,0,3.7,[(3.92,.17),(4.2,.16)],m,8)
    lathe(b,0,3.7,[(4.2,.21),(4.32,.16),(4.5,.04),(4.72,.01)],'Kupfer',8)
    for i in range(12):
        Wand(b,0,3.7,i*pi/6,.82*cos(pi/12)).flat(rund(0,2.3,.18,.5),.012,'honey')
    return b


def hofburg():
    """The imperial palace: long pale yellow wings with round towers at the corners."""
    b,m,w,h,q = city_parts(),'Putz blassgelb',7.,2.1,3.
    r = Random(3)
    kasten(b,0,q/2,0.,w,q,-.2,h,m)
    dach(b,0,q/2,h,0.,w,q/2,1.,.62,DACH[3],walm=1.,kick=.06)
    for a,x,y,l,n in ((0.,0,0,w,14),(-pi/2,-w/2,q/2,q,5),(pi/2,w/2,q/2,q,5)):
        f = Wand(b,x,y,a)
        for z,k in ((.7,.05),(h-.1,.1)):
            f.bar(0,z,l,k,.04,'Zier')
        for i in range(n):
            u = ((i+.5)/n-.5)*l*.96
            for z,k in ((.2,.34),(.86,.42),(1.48,.32)):
                f.flat(eckig(u,z-.03,.22,k+.06),.012,'Zier')
                f.flat(eckig(u,z,.16,k),.02,r.choice(scheiben))
    f = Wand(b,0,0,0.)
    f.raised([(-.9,h),(.9,h),(.5,h+.42),(-.5,h+.42)],.05,m,-.2)
    f.bar(0,h+.42,1.1,.05,.08,'Zier',-.24)
    for x in (-w/2,w/2):
        lathe(b,x,.1,[(-.2,.52),(h+.12,.52)],m,16)
        lathe(b,x,.1,[(h+.1,.56),(h+.18,.6),(h+.4,.5),(h+.66,.24),(h+.78,.1),(h+1.1,.015)],'Kupfer',16)
        for i in range(7):
            g = Wand(b,x,.1,(i-3)*.5,.52)
            for z,k in ((.2,.34),(.86,.42),(1.48,.32)):
                g.flat(eckig(0,z,.13,k),.012,r.choice(scheiben))
    return b


def ottoburg():
    """The tower-like Gothic house at the head of the bridge: bay windows on its corners, red and white shutters."""
    b,r,m,w,h = city_parts(),Random(1494),'Putz perle',1.9,3.75
    kasten(b,0,w/2,0.,w,w,-.3,h,m)
    dach(b,0,w/2,h,0.,w,w/2,1.,1.35,DACH[1],walm=1.,kick=.12)
    s = .84
    for a,x,y in ((0.,0,0),(-pi/2,-w/2,w/2),(pi/2,w/2,w/2)):
        f = Wand(b,x,y,a)
        f.bar(0,-.3,w-.006,.42,.028,'Sockel')
        f.bar(0,h-.07,w,.07,.05,'Quader hell')
        bogen(f,0,.42,.7,1.,'Quader hell',pane='honey')
        for u in (-.62,.62):
            f.raised(eckig(u,.26,.22,.32),.02,'Quader hell')
            f.flat(eckig(u,.29,.16,.26),.026,'smoke')
        for i in range(1,4):
            for u in (-.27,.27):
                fenster(f,u,.92+(i-1)*s+.18,.2,.42,r,1.,'Quader hell')
                for t in (-1,1):
                    for j in range(4):
                        f.bar(u+t*.175,.92+(i-1)*s+.15+j*.12,.1,.12,.03,'Laden rot' if j%2 else 'Lack weiß')
        for t in (-1,1):
            erker(f,t*.7,1.02,3,s*.93,.42,.24,m,'Quader hell',DACH[1],r)
    return b


def altstadt():
    """The front row towards the river. The house with the Golden Roof stands second."""
    x = 5.76
    for i,(w,h,floors,bays,farbe,oben,erker_,laden) in enumerate((
            (.8,3.35,4,2,'rosa','giebel',((0.,2,2,.44),),None),
            (1.86,0,0,0,'','',(),None),
            (1.16,3.55,4,2,'minze','gerade',((.28,1,3,.44),),None),
            (1.3,3.9,5,3,'creme','traufe',(),'Laden grün'),
            (1.44,3.45,4,3,'lachs','bogen',((0.,1,2,.56),),None),
            (1.34,3.8,4,3,'weiß','walm',(),'Laden braun'),
            (1.56,3.5,4,3,'himmel','gerade',((-.4,1,3,.48),),None),
            (1.62,3.9,5,3,'ocker','traufe',(),'Laden grün'),
            (1.48,3.5,4,3,'blass','stufen',((0.,1,2,.58),),None),
            (1.82,3.85,4,4,'sand','walm',(),'Laden braun'),
            (1.64,3.5,4,3,'grün','gerade',((.4,1,3,.5),),None),
            (1.9,3.9,5,4,'weiß','traufe',(),'Laden grün'))):
        m = x+w/2*cos(SCHRÄG)
        x += (w+.015)*cos(SCHRÄG)
        if not h:
            goldenes_dachl().draw('Goldenes Dachl',m,ZEILE(m)+.03,0,SCHRÄG)
            continue
        b = city_parts()
        buergerhaus(b,m,ZEILE(m)+(0.,.06,.02)[i%3],SCHRÄG,w,2.6,h,Random(500+i),wand='Putz '+farbe,deckung=DACH[(1,3,0,4)[i%4]],
                    zier='Zier ocker' if farbe == 'weiß' else 'Zier',floors=floors,bays=bays,oben=oben,unten='lauben',laden=laden,erker_=erker_,
                    kopf=((1,),(2,))[i%2],blumen=(.25,.0,.12)[i%3])
        b.draw(f'Altstadt • {i}',0,0,0)
    stadtturm().draw('Stadtturm',7.72,1.5,.36,-.16)
    ottoburg().draw('Ottoburg',11.6,-7.5,0,-.36)
    stadt.reserve(7.7,1.5,2.4,2.4)
    stadt.put(dom(),5.75,11.6,-.12,name='Dom St. Jakob',haze=.05,scale=.98)
    stadt.put(hofburg(),13.4,7.4,-.2,name='Hofburg',haze=.04)


surface('Putz blassgelb','f0dda0',.82,texture=('d6bf7c',(1.3,1.4,2.3),.008))
altstadt()


def nikolaus():
    """The left bank below the bridge: the houses of St. Nikolaus along the bend and the slender spire of their church."""
    for i,(s,w,h,farbe,oben,a) in enumerate(((3.4,1.2,3.3,'türkis','giebel',.95),(6.,1.2,3.6,'zitrone','gerade',.96),(9.2,1.24,3.3,'lachs','walm',.95),(12.8,1.3,3.6,'weiß','stufen',.94),
                                              (16.8,1.4,3.4,'himmel','giebel',.9),(21.,1.5,3.6,'rosa','gerade',.86),(25.4,1.6,3.4,'creme','walm',.8),(30.,1.7,3.6,'minze','giebel',.72),
                                              (35.,1.8,3.4,'orange','walm',.62),(40.,1.9,3.5,'weiß','giebel',.5),(45.,2.,3.4,'lachs','walm',.4))):
        x,d,_ = links(s,.78*size(max(4.,-6.+s)))
        k = size(d)
        b = city_parts()
        buergerhaus(b,0.,0.,0.,w*k,2.*k,h*k,Random(900+i),wand='Putz '+farbe,deckung=DACH[i%5],floors=4,bays=2,oben=oben,unten='tor',k=k,seite=True,tief=.3)
        bd.veil(b,min(.14,.012*max(0.,d)),0.,.1)
        b.draw(f'St. Nikolaus • {i}',x,d,base(d),a)
    b,m = city_parts(),'Putz sand'
    b.block(0,0,1.2,.74,.74,2.6,m)
    for a in (0.,pi/2,-pi/2):
        f = Wand(b,0,0,a,.37)
        for z in (.5,1.7):
            f.flat(rund(0,z,.2,.52),.012,'Öffnung')
        f.raised([(-.37,2.5),(.37,2.5),(0,3.1)],.02,m,-.1)
    lathe(b,0,0,[(2.5,.5),(3.,.36),(5.1,.012)],'Kupfer dunkel',8,pi/8)
    b.vertical(0,0,5.05,5.35,.016,'Gold',n=5)
    kasten(b,0,1.9,0.,1.5,3.1,0,1.5,m)
    dach(b,0,1.9,1.5,pi/2,3.1,.75,.9,1.2,DACH[3],over=.02,giebel=m,kick=.06)
    stadt.put(b,-.3,20.,.4,name='Kirche St. Nikolaus',haze=.08,scale=.98)



def altstadtufer():
    """Trees, benches and strollers on both banks below the bridge."""
    b,r = city_parts(),Random(18)
    for s,o in ((44.8,.62),(48.4,.62),(52.,.6),(56.4,.6),(61.,.55),(66.,.5)):
        x,d,_ = rechts(s,o*size(d_:=max(4.,-14.+.9*(s-34))))
        baum(x,d,(1.9+.3*(round(s)%3))*size(d),('linde','birke','kastanie')[round(s)%3],8,34,base(d),'Riverside avenue',.16)
    for s,o in ((1.6,.5),(4.7,.42),(7.8,.42),(11.2,.42),(14.8,.4),(18.8,.4),(23.2,.36),(27.6,.36),(32.4,.34),(37.4,.32)):
        x,d,_ = links(s,o)
        baum(x,d,(1.5+.24*(round(s)%3))*size(d),('birke','linde')[round(s)%2],7,30,base(d),'Riverside avenue',.17)
    for s,o,n,wo in ((1.,.62,2,links),(3.2,.4,2,links),(6.2,.4,1,links),(9.6,.42,2,links),(37.4,.8,2,rechts),(39.8,.5,3,rechts),(42.8,.5,1,rechts),(46.2,.5,2,rechts),(50.,.5,2,rechts)):
        x,d,_ = wo(s,o)
        gruppe(b,x,d,base(d),n,.46*size(d),r)
    b.draw('Leute • Innufer',0,0,0)


nikolaus()
altstadtufer()


def altstadtplatz():
    """The open ground between the bridge and the old town: limes, cafe tables, a fountain, a tram at its stop."""
    r,b = Random(44),city_parts()
    for x,o,h in ((13.4,-2.1,2.3),(15.5,-2.,2.5),(17.7,-2.1,2.3),(19.9,-2.,2.5),(22.,-2.1,2.4)):
        d = ZEILE(x)+o
        baum(x,d,h,'linde',10,60,0.,'Lime trees',.13)
        lathe(b,x,d,[(0.,.3),(.12,.3)],'Quader hell',10)
    for i,(x,o) in enumerate(((8.7,-1.2),(9.7,-1.3),(14.4,-1.1),(16.6,-1.),(18.7,-1.1),(20.9,-1.))):
        d = ZEILE(x)+o
        tisch(b,x,d,0.,.5,r,3)
        schirm(b,x+.05,d+.08,0.,.92,.56,('Tuch rot','Tuch weiß','Tuch grün')[i%3])
    x,d = 15.6,-9.
    lathe(b,x,d,[(0.,1.),(.26,1.),(.26,.9),(.2,.9)],'Quader hell',16,caps=False)
    lathe(b,x,d,[(.02,.9),(.2,.9)],'Brunnenwasser',16)
    lathe(b,x,d,[(.1,.16),(.9,.12),(.94,.2),(1.,.16),(1.6,.09)],'Quader hell',8)
    mensch(b,x,d,1.6,.55,r,'Kupfer')
    b.draw('Platz am Marktgraben',0,0,0)
    tram(16.4,-14.55,-.2)


def tram(x,d,a):
    """A low red tram in five sections."""
    b,w,l = city_parts(),.64,1.28
    for i in range(5):
        m = (i-2)*(l+.07)
        b.block(m,0,.2,l,w,.24,'Lack rot')
        b.block(m,0,.5,l-.02,w-.03,.36,'Wagenfenster')
        b.block(m,0,.74,l,w,.14,'Lack rot')
        b.block(m,0,.84,l*.8,w*.7,.07,'Lack grau')
        for j in range(4):
            for s in (-1,1):
                b.block(m+(j-1.5)*l/3.2,s*(w/2-.006),.5,.05,.02,.36,'Lack rot' if j%3 else 'Lack schwarz')
        if i < 4:
            b.block(m+l/2+.035,0,.46,.1,w-.1,.64,'Lack schwarz')
        b.block(m,0,.05,.7*l,w-.12,.09,'Lack schwarz')
    for s in (-1,1):
        e = s*2*(l+.07)+s*l/2
        b.add([(e,-w/2,.08),(e,w/2,.08),(e+s*.2,w/2-.1,.3),(e+s*.2,-w/2+.1,.3),(e,w/2,.81),(e,-w/2,.81)],[(0,1,2,3),(3,2,4,5),(1,4,2),(0,3,5)] if s > 0 else [(3,2,1,0),(5,4,2,3),(2,4,1),(5,3,0)],'Lack rot')
        b.block(e+s*.12,0,.55,.1,.4,.24,'Wagenfenster')
        for t in (-1,1):
            b.block(e+s*.19,t*.16,.27,.04,.08,.05,'opal' if s < 0 else 'b43020')
    b.tube((.2,0,.86),(.55,0,1.12),.014,'Eisen',n=4)
    b.tube((.55,0,1.12),(.25,0,1.36),.014,'Eisen',n=4)
    b.block(.25,0,1.37,.05,.44,.02,'Eisen')
    b.draw('Straßenbahn',x,d,0,a)


surface('Brunnenwasser','8cc4b4',.15)
altstadtplatz()

group('15  •  Stadt')


def frei(x,d):
    """Where the far city may stand. What the front rows hide stays empty."""
    if x < 4.4:
        return d > 9. and drüben(x,d) > 2.9
    return hier(x,d) > 1.6 and d > 6.5


def kinds(x,d):
    r = stadt.rng.random()
    if x < 4.4:
        return 'old' if d < 18 else 'villas' if r < .5 else 'field' if r < .72 else 'copse' if r < .9 else 'quarter'
    return 'old' if d < 18 else 'quarter' if r < .55 else 'villas' if r < .78 else 'park' if r < .9 else 'field'


stadt.fill(kinds,where=frei,fit=True,drape=True,lamps=0,leafy=.5,walls=('f0dcb8','e9c9a4','e7b9a0','f1ead9','d9d3bd','e4d6b0','cfd6c4'),
           roofs=('9a5d49','85503f','a96b52','74564a','8b6a5b','7f7a76'),trees=('48683a','6f8f45','3a5a34','8f9f52'))
stadt.stats()

group('16  •  Nordkette')
TON = {k:np.array(color(v)[:3]) for k,v in dict(fels='b0aba0',schatten='646873',warm='b39b78',geröll='c1b9a8',schnee='fdfcfd',alm='97a65c',latschen='4c6140',
                                                fichte='21392a',tanne='335239',lärche='86a04a',buche='6c8f40').items()}
# Couloirs that keep their snow into May: place, lean, upper and lower end, width.
RINNEN = ((-23.6,.2,5.2,3.2,.16),(-20.6,-.25,5.2,3.,.18),(-17.8,.15,5.2,3.4,.15),(-15.1,.3,5.6,2.9,.17),(-12.2,-.2,5.3,3.2,.15),(-10.7,.25,5.1,3.4,.13),(-8.6,.35,4.9,3.,.15),
          (-7.3,-.3,4.5,3.1,.12),(-5.1,.3,5.,3.1,.14),(-3.3,.28,5.5,2.9,.17),(-2.9,-.2,5.4,3.7,.1),(-1.45,.22,5.4,3.1,.15),(.2,-.3,5.4,2.9,.18),(1.9,.25,5.5,3.3,.13),
          (3.2,-.2,5.4,3.,.17),(4.9,.35,5.5,2.9,.16),(6.2,-.25,4.7,3.2,.12),(8.4,.2,4.4,3.,.13),(9.7,-.2,4.2,2.9,.13),(12.1,.25,3.9,2.8,.12))


def nadelwald(mat):
    """Draw spruces where the third value of the attribute Lage says so, and thin beds in the bare limestone above them."""
    g = bd._Graph(mat)
    u,hoch_,wald = g.node('SeparateXYZ',g.node('Attribute',attribute_name='Lage').outputs['Vector']).outputs
    mal = lambda a,b:g.math('MULTIPLY',a,b)
    ort = g.node('CombineXYZ',mal(u,12.5),mal(hoch_,6.6)).outputs[0]
    baum_ = g.node('TexVoronoi',ort,None,1.,voronoi_dimensions='2D')
    quer = g.node('SeparateXYZ',g.node('VectorMath',ort,baum_.outputs['Position'],operation='SUBTRACT').outputs[0]).outputs
    hell = g.node('MapRange',quer[1],-.5,.55,.5,1.42).outputs[0]
    hell = mal(hell,g.node('MapRange',g.node('SeparateXYZ',baum_.outputs['Color']).outputs[0],0.,1.,.72,1.25).outputs[0])
    bank_ = g.node('TexNoise',g.node('CombineXYZ',mal(u,5.),g.math('ADD',mal(hoch_,8.),mal(u,2.6))).outputs[0],None,1.,4.,.62).outputs[0]
    kahl = g.node('MapRange',bank_,.34,.66,.86,1.13).outputs[0]
    faktor = g.math('ADD',mal(wald,hell),mal(g.math('SUBTRACT',1.,wald),kahl))
    for n in list(g.nt.nodes):
        if n.type == 'VECT_MATH' and n.operation == 'SCALE' and n.inputs['Scale'].is_linked and n.inputs['Scale'].links[0].from_node.type == 'MAP_RANGE':
            g.set(n.inputs['Scale'],mal(n.inputs['Scale'].links[0].from_socket,faktor))
    return mat


def nordkette(name,profil,rippen,d,foot,*,seed=7,haze=.1,sky=.1,extent=31.,tief=7.2,nw=104):
    """The southern wall of the Karwendel: ribs and snow gullies over scree, alps and spruce woods. Painted sky like
    backdrop.mountains(), whose light it shares."""
    lens,rng = bd.Lens(),Random(seed)
    profil = sorted(profil)
    px,ph = (np.array(v,float) for v in zip(*profil))
    nu = round(2*extent/.042)
    us,ws = np.linspace(-extent,extent,nu+1),tief*np.linspace(0,1,nw+1)**1.05
    grat = np.interp(us,px,ph)
    grat = grat+.12*bd._fractal(us*1.3,us*0+3.1,seed,3)-.24*np.abs(bd._fractal(us*3.1,us*0+9.4,seed+5,4,.62))+.06
    U,W = np.meshgrid(us,ws,indexing='ij')
    s = lambda v:np.clip(v,0.,1.)
    t,nah = W/tief,np.minimum(1.,W/1.6)
    H = np.interp(U+.6*bd._noise(U*.25,W*.3,seed+2)*nah,us,grat)
    boden = .8*weich(t/.62)-1.2*s((t-.93)/.07)
    glatt_ = H*np.clip(1-t/.9,0,1)**1.5+boden
    form = H*np.clip(1-t/.86,0,1)**1.62+boden
    for u in rippen:
        # A rib leads down from every summit. Scree and snow collect in the bowls between them.
        h = float(np.interp(u,px,ph))
        for lehn,lang,wo in ((rng.uniform(-.3,.3),1.,0.),(rng.choice((-1,1))*rng.uniform(.5,.75),rng.uniform(.6,.8),rng.uniform(.6,1.4))):
            quer = np.abs(U-u-lehn*np.maximum(0,W-wo)-.8*bd._noise(W*.5,W*0+u+wo,seed+7)*nah)
            rippe = h*np.clip(1-t/.86/lang,0,1)**rng.uniform(.78,.95)+boden-rng.uniform(.7,1.)*quer-.12*wo
            form = np.maximum(form,np.minimum(rippe,H+.02))
    form = form+.22*bd._fractal(U*.8,W*.8,seed+11,4)*np.sin(pi*np.minimum(1.,t*1.12))**.7
    unten = weich((t-.24)/.24)
    form = form+(glatt_+.16*bd._fractal(U*.7,W*.7,seed+12,3)-form)*.86*unten
    step_u,step_w = us[1]-us[0],tief/nw
    carve,cu,cw = (np.zeros_like(form) for _ in range(3))
    gu,gw = np.gradient(form,us,ws)
    tiefe = .5
    for k,tile in enumerate((.62,1.27,2.6,5.3)):
        h,a,b = bd._gullies(U*tile+3.7*k,W*tile,-1.35*gu-cu,-1.35*gw-cw,seed+17*k)
        carve = carve+tiefe*(h-.55)/tile*.6
        cu,cw,tiefe = cu+a*tiefe*1.2,cw+b*tiefe*1.2,tiefe*.54
    relief = form+carve*np.clip(t*8,.12,1)*(1-.8*unten)
    fleck = lambda f,g,k,n=4:bd._fractal(U*f,relief*g,seed+k,n)
    def misch(a,b,share):
        return a*(1-share[...,None])+b*share[...,None]
    hohl,mulde = (bd._blur(relief,max(2,round(w/step_u)))-relief for w in (.24,.8))
    fein,grob = (v/v[(t < .4)].std() for v in (hohl,mulde))
    # Tongues of wood climb the ribs, avalanches keep the gullies open.
    grenze = 2.62+.7*fleck(.5,.4,23)+.5*fleck(3.3,2.6,24)-.12*grob
    wald = s((grenze-relief)/.16)
    for k,(u,tal,breit,lehn) in enumerate(((-18.6,1.2,.16,.3),(-13.9,1.5,.11,-.2),(-11.7,1.3,.14,.25),(-8.3,1.55,.1,-.3),(-3.55,1.5,.13,.35),(-2.7,1.9,.08,-.2),
                                           (1.35,1.45,.12,-.35),(4.75,1.6,.1,.3),(6.35,1.3,.13,-.2),(11.3,1.2,.13,.3),(16.6,1.1,.14,-.2))):
        # Avalanches keep narrow lanes open that fan out towards the alps.
        weg = np.abs(U-u-lehn*(relief-2.2)-.4*(bd._noise(relief*1.3+k,0*W+k,seed+51)-.5))/(breit*(.45+1.1*s((relief-tal)/1.4)))
        wald = wald*(1-s((1.15-weg)/.3)*s((relief-tal)/.2))
    relief = relief+.034*wald*(.4+1.1*bd._noise(U*9.1,W*8.3,seed+31)+.9*bd._noise(U*15.1,W*14.,seed+33))
    gu,gw = np.gradient(relief,us,ws)
    norm = np.sqrt(gu*gu+gw*gw+1)
    sonne = []
    for phase in ('evening','dawn','day'):
        x,w,z = bd._suns()[phase]
        sonne.append(s((-gu*x-gw*w+z)/norm)*bd._shadow(relief,step_u,step_w,(x,w,z)))
    offen = np.clip(1-.2*fein-.05*grob,.36,1.3)*(.7+.3/norm)
    fels = misch(TON['schatten'],TON['fels'],s(.62+1.1*bd._fractal(U*1.9+.5*relief,W*1.1+2.8*relief,seed+41,4)))
    fels = misch(fels,TON['warm'],.55*s(1.5*fleck(.8,1.1,45)))
    fels = misch(fels,TON['geröll'],s((3.7+.6*fleck(1.3,.6,46)-relief)/.35)*s(.2+.5*grob))
    alm = misch(TON['alm'],TON['latschen'],s(.35+4.*fleck(4.2,5.,61)))
    ton = misch(fels,alm,s((3.62+.6*fleck(.6,.5,63)+.7*fleck(4.1,3.2,64,3)-.2*grob-relief)/.6))
    grün = misch(TON['fichte'],TON['tanne'],s(.5+1.5*fleck(1.6,1.9,43)))
    grün = misch(grün,TON['lärche'],.7*s(4.*fleck(4.6,6.,71,3)-1.)*s((relief-1.1)/.5))
    grün = misch(grün,TON['buche'],.8*s((1.-relief)/.4+.9*fleck(1.4,1.7,73)))
    ton = misch(ton,grün,wald)
    schnee = s((fein+.9*grob+1.5*fleck(.9,.5,47)-1.75+.6*(relief-4.1))/.35)*s((relief-2.9)/.5)
    for k,(u,lehn,hoch_,tief_,breit) in enumerate(RINNEN):
        # Wide where they begin, a tongue of old avalanche snow where they end.
        lauf = s((hoch_-relief)/(hoch_-tief_))
        rand = breit*(.35+1.1*lauf**.7*(1-.55*lauf))*(1+.7*(bd._noise(relief*2.6+k,U*1.5,seed+91)-.5))
        weg = np.abs(U-u-lehn*(hoch_-relief)-.35*(bd._noise(relief*1.1+3.*k,0*W+k,seed+77)-.5))
        schnee = np.maximum(schnee,s((rand-weg)/.05)*s((relief-tief_)/.12)*s((hoch_+.25-relief)/.3))
    ton = misch(ton,TON['schnee'],schnee)
    points = np.empty((nu+1,nw+2,3))
    basis = (.5-foot)*lens.rise
    for j in range(nw+1):
        depth = d-ws[j]/lens.scale(d)*.9
        v,a = basis+relief[:,j],depth-lens.d
        b = a*(v*lens.c-ferne*lens.s)/(ferne*lens.c+v*lens.s)
        points[:,j] = np.stack((lens.x+us*(a*lens.c-b*lens.s)/ferne,0*us+depth,lens.z+b),1)
    # The foot runs on below the city for the last tab.
    points[:,-1] = points[:,-2]-(0,0,2.6/lens.scale(d))
    luft = np.clip(haze+.2*s(1-relief/2.8)**1.3*(1-haze)*1.6,0,.97)
    voll = np.ones((nu+1,nw+1,1))
    lage = np.stack((U,relief,wald),-1)
    daten = [np.concatenate((v,v[:,-1:]),1) for v in (np.concatenate((np.stack(sonne,-1),voll),-1),np.concatenate((ton,voll),-1),offen,luft,lage)]
    # Half the columns are enough beside the phone's picture.
    wahl = np.nonzero((np.abs(us) < 11.6) | (np.arange(nu+1)%2 == 0))[0]
    points,daten = points[wahl],[v[wahl] for v in daten]
    welt = np.stack((C*points[...,0]+S*points[...,1],-S*points[...,0]+C*points[...,1],points[...,2]),-1)
    n = nw+2
    i,j = np.meshgrid(np.arange(len(wahl)-1),np.arange(nw+1),indexing='ij')
    k = (i*n+j).ravel()
    ob = mesh('Valley • '+name,welt.reshape(-1,3).tolist(),np.stack((k,k+1,k+n+1,k+n),1).tolist(),nadelwald(bd._painted(name,haze,sky,(9.,.15),'8f8f88')),True)
    for label,kind,slot,v in zip(('Sunlight','Tint','Openness','Mist','Lage'),('FLOAT_COLOR','FLOAT_COLOR','FLOAT','FLOAT','FLOAT_VECTOR'),
                                 ('color','color','value','value','vector'),daten):
        ob.data.attributes.new(label,kind,'POINT').data.foreach_set(slot,v.astype(np.float32).ravel())
    ob.visible_shadow = ob.visible_diffuse = False
    return bd.Range(lens,us[wahl],grat[wahl],nw,points)


KAMM = [(-33,4.4),(-31,4.7),(-27.5,5.4),(-25,5.),(-22.6,6.),(-21,5.5),(-19.4,6.1),(-17.6,5.5),(-16,6.1),(-14.4,5.7),(-13,6.),(-11.6,5.4),(-10.3,5.6),(-9,5.05),
        (-8,4.75),(-7.2,4.6),(-6.4,4.55),(-5.6,4.95),(-4.8,5.5),(-3.9,5.85),(-3.1,5.5),(-2.2,5.95),(-1.3,5.45),(-.4,5.7),(.5,5.3),(1.5,5.55),(2.6,5.8),(3.4,5.45),
        (4.3,6.),(5.2,5.5),(6,4.85),(6.9,4.5),(7.8,4.6),(9,4.2),(10.2,4.45),(11.6,4.),(13,3.9),(14.6,3.4),(16.2,3.),(18,2.4),(20,1.9),(22,1.4),(25,1.),(31,.6),(33,.5)]
bd.mountains('Karwendel',[(-31,2.),(9,2.),(10.5,3.4),(11.8,4.),(12.8,3.8),(14,4.6),(15.2,4.85),(16.4,4.2),(17.6,4.3),(18.8,3.5),(20,3.6),(21.4,3.),(23,3.1),(25,2.4),
             (28,2.),(31,1.6)],d=222.,foot=.457,haze=.44,sky=.24,snow=3.3,seed=9,detail=.7)
kette = nordkette('Nordkette',KAMM,(-27.5,-22.6,-19.4,-16.,-12.6,-9.6,-4.,-1.9,1.4,4.3,7.8,10.4,13.),196.,.457)
terrasse = bd.hills('Hungerburg',[(-31,1.9),(-24,2.1),(-19,1.8),(-15,2.),(-11.5,1.65),(-8.6,1.8),(-6.4,1.6),(-4.4,1.66),(-2.6,1.8),(-1.4,2.),(2.6,2.),(3.8,1.7),(5.4,1.3),(7,1.3),
                                 (9,.95),(12,1.05),(15,.8),(19,.85),(24,.55),(31,.4)],d=150.,foot=.4605,haze=.08,seed=21,detail=.9,woods=('4b6b3a','8aa552'),mist=.08,canopy=.05)


def bergbahn():
    """Villas among orchards and larches up to Hungerburg, the station of its funicular under white glass shells, and the
    cable car over Seegrube to the Hafelekar."""
    lens,r = bd.Lens(),Random(88)
    def punkt(berg,u,h,fuss):
        """The place on a range that appears h frame metres above its foot."""
        i = int(np.argmin(np.abs(berg.us-u)))
        return tuple(float(v) for v in min(berg.points[i][:berg.rows+1],key=lambda p:abs((fuss-lens.see(*p)[1])*lens.rise-h)))
    k = lens.scale(148.)
    b,c = city_parts(),city_parts()
    laerche,obst,tanne_ = (bd._matter(t,.1) for t in ('86a14b','a3b765','3d5c3c'))
    for i in range(330):
        u,t = r.uniform(-20.,15.),r.uniform(.04,.94)
        x,d,z = terrasse.slope(u,t)
        if i%3 or abs(u-.6) < 1.3 and t < .3:
            for _ in range(4):
                x,d,z = terrasse.slope(u+r.gauss(0,.3),min(.95,max(.02,t+r.gauss(0,.06))))
                h = r.uniform(.14,.3)/k
                m = r.choice((laerche,laerche,obst,tanne_,tanne_))
                c.vertical(x,d-.05,z-.1*h,z+h,(.22 if m is tanne_ else .34)*h,m,.05*h,6)
            continue
        w,h = r.uniform(.22,.36)/k,r.uniform(.15,.23)/k
        q = Teil(b,x,d-.3/k,z-.05*h,r.uniform(-.5,.5))
        q.block(0,0,.5*h,w,.7*w,h,r.choice(('efe6d2','f2ddb4','e9d0bd','f5f1e6')))
        e,m = .58*w,r.choice(('8f5747','7a5244','6f6259'))
        q.face([(-e,-.46*w,h),(e,-.46*w,h),(e,0,1.62*h),(-e,0,1.62*h)],m)
        q.face([(e,.46*w,h),(-e,.46*w,h),(-e,0,1.62*h),(e,0,1.62*h)],m)
        for s in (-1,1):
            q.face([(s*w/2,-.35*w,h),(s*w/2,.35*w,h),(s*w/2,0,1.5*h)][::s],'efe6d2')
        for j in (-1,0,1):
            q.block(j*.3*w,-.352*w,.55*h,.14*w,.01*w,.4*h,r.choice(('honey','smoke','cool')))
    bd.veil(b,.08).draw('Valley • Villen',0,0,0).visible_shadow = False
    c.draw('Valley • Obstgärten',0,0,0).visible_shadow = False
    # The roof of the station flows like ice over three concrete stems: one sheet with two swells and drooping rims.
    x,d,z = terrasse.crest(.7)
    b,n,m = city_parts(),34,8
    breit = lambda u:.27+.09*cos(3.4*u+.6)-.16*abs(u/1.05)**5
    def schale(i,j,ab=0.):
        u,v = 1.05*(2*i/n-1),2*j/m-1
        kamm = .2+.3*exp(-((u-.3)/.34)**2)+.2*exp(-((u+.56)/.24)**2)-.12*abs(u/1.05)**4
        return u,v*breit(u),kamm*(1-.42*v*v)-ab
    for i in range(n):
        for j in range(m):
            b.face([schale(i,j),schale(i+1,j),schale(i+1,j+1),schale(i,j+1)],'Lack weiß')
        b.face([schale(i,0,.035),schale(i+1,0,.035),schale(i+1,0),schale(i,0)],'Schaum leicht')
    b.block(0,.1,.06,1.7,.22,.2,'honey')
    b.block(0,0,-.09,2.,.5,.14,'Beton')
    for u in (-.62,.3,.8):
        b.block(u,-.04,.04,.12,.16,.22,'Beton hell')
    bd.put(b,'Station Hungerburg',x,d-.5,z,0.,haze=.04,paint=True,scale=1/k)
    # Cable car: red cabins on a thin rope in two sections.
    k = lens.scale(190.)
    p = [(x,d-2.,z+.3/k),punkt(kette,-4.75,3.45,.457),kette.crest(-2.25)]
    b = city_parts()
    for (x,d,z),(w,h),m in zip(p[1:],((.62,.2),(.5,.17)),('b9a48c','a9a59d')):
        q = Teil(b,x,d-.6/k,z-.06/k,0.,1/k)
        q.block(0,0,h/2,w,.3,h,m)
        q.block(0,-.151,.55*h,.8*w,.01,.36*h,'honey')
        q.face([(-.55*w,-.2,h),(.55*w,-.2,h),(.55*w,.2,h+.09),(-.55*w,.2,h+.09)],'Lack grau')
        q.block(-.3*w,0,h+.06,.12,.12,.24,'Beton hell')
    for (e,f),wo in zip(zip(p,p[1:]),((.3,.72),(.55,))):
        e,f = (Vector((v[0],v[1]-3.,v[2]+.16/k)) for v in (e,f))
        n = 10
        seil = lambda t:e.lerp(f,t)-Vector((0,0,.5/k*t*(1-t)))
        for i in range(n):
            b.tube(seil(i/n),seil((i+1)/n),.009/k,'Lack schwarz',n=3)
        for t in wo:
            q = Teil(b,*seil(t),0.,1/k)
            q.block(0,0,-.05,.02,.02,.1,'Lack schwarz')
            q.block(0,0,-.17,.19,.12,.15,'Lack rot')
            q.block(0,-.062,-.155,.15,.004,.06,'cool')
    bd.veil(b,.06).draw('Valley • Nordkettenbahn',0,0,0).visible_shadow = False


bergbahn()

# --- The market on the near bank ---------------------------------------------------------

group('17  •  Markt')
blueten = city_parts()
surface('Specksteine','a8402f',.6)


def staude(x,d,r,farben):
    """Three leaves and mostly a blossom."""
    span = TreeSpan(x,d,.1,blueten)
    a,h = r.uniform(0,6.2),r.uniform(.14,.26)
    for j in range(3):
        t = a+2.1*j
        e,f = Vector((cos(t),sin(t),.8))*h*.7,Vector((-sin(t),cos(t),0))*.07
        p = Vector((x,d,.13))
        blueten.face([p,p+.6*e-f,p+e,p+.6*e+f],f'Blatt {r.choice((1,2,3))}')
    if r.random() < .75:
        p,m = Vector((x,d-.03,.15+h)),r.choice(farben)
        for j in range(2):
            t = a+1.57*j
            u,v = Vector((cos(t),sin(t),.35))*.065,Vector((-sin(t)*.6,cos(t)*.6,.9)).normalized()*.05
            blueten.face([p-u,p-v,p+u,p+v],m)
    span.finish()


def beet(s0,s1,o,w=.62,seed=0):
    """A raised bed of box and spring flowers between the cycle path and the terrace."""
    r,n = Random(seed),max(2,round((s1-s0)/.5))
    b = city_parts()
    rand = [rechts(s0+(s1-s0)*i/n,o-w/2)[:2] for i in range(n+1)]+[rechts(s1+(s0-s1)*i/n,o+w/2)[:2] for i in range(n+1)]
    rand = rand[::-1]
    mitte = (sum(p[0] for p in rand)/len(rand),sum(p[1] for p in rand)/len(rand))
    innen = [(x+(mitte[0]-x)*.03,d+(mitte[1]-d)*.06) for x,d in rand]
    if sum(a*q-p*b_ for (a,b_),(p,q) in zip(rand,rand[1:]+rand[:1])) < 0:
        rand,innen = rand[::-1],innen[::-1]
    rings(b,[[(x,d,-.02) for x,d in rand],[(x,d,.2) for x,d in rand],[(x,d,.2) for x,d in innen],[(x,d,.15) for x,d in innen]],'Quader hell')
    b.draw('Beeteinfassung',0,0,0)
    farben = r.choice((('Geranie','Margerite'),('Dotter','Kornblume'),('Rose','Rose hell','Margerite'),('Dotter','Geranie','Margerite')))
    for i in range(round((s1-s0)*27)):
        x,d,_ = rechts(r.uniform(s0+.12,s1-.12),o+r.uniform(-.42,.42)*w)
        staude(x,d,r,farben)


def rondell(x,d,w):
    """A round bed with a lantern in the middle, benches around it, and the bicycles of the market guests."""
    b,r = city_parts(),Random(77)
    lathe(b,x,d,[(-.02,w),(.2,w),(.2,w-.09),(.15,w-.1)],'Quader hell',28)
    b.draw('Beeteinfassung',0,0,0)
    for i in range(210):
        q,t = (w-.2)*sqrt(r.uniform(.02,1.)),r.uniform(0,2*pi)
        staude(x+q*cos(t),d+q*sin(t),r,('Geranie',) if q > .62*w else ('Dotter','Margerite'))
    laterne(x,d,.14,1.6,170.)
    b = city_parts()
    for u,v,a,n in ((-2.1,-.6,-.95,2),(-.1,-2.1,0.,1),(2.1,-.7,.9,2)):
        parkbank(b,x+u,d+v,a,r,n)
    b.draw('Parkbänke',0,0,0)
    b = city_parts()
    for i,m in enumerate(('Lack rot','Lack blau','Lack grün','Lack gelb','Lack weiß','Lack blau')):
        p = dreh(x-.8,d+4.1,-.3,.44*(i-2.5),0.)
        rad(b,*p,0.,pi/2-.3+r.uniform(-.09,.09),.5,m)
        b.vertical(p[0]+.2,p[1]+.02,0.,.4,.016,'Eisen',n=4)
    b.draw('Fahrräder',0,0,0)


def markthalle():
    """The market hall: a long glazed front between plastered piers, striped awnings and a lantern along the ridge."""
    b,r,l,q,h,n = city_parts(),Random(9),8.6,4.2,1.95,7
    kasten(b,0,q/2,0.,l,q,-.1,h,'Putz creme')
    f = Wand(b,0,0,0.)
    f.bar(0,h-.12,l,.12,.07,'Zier')
    for i in range(n):
        u,w = (i+.5-n/2)*l/n,.8*l/n
        f.flat(eckig(u,.02,w+.06,1.62),.01,'Laden grün')
        for j in range(3):
            for z,k in ((.08,.8),(.94,.62)):
                f.flat(eckig(u+(j-1)*w/3,z,w/3-.045,k),.016,r.choice(('honey','honey','amber','cool')) if z < .5 else r.choice(('cool','honey')))
        # An awning over every bay, red and green by turns.
        m = ('Tuch rot','Tuch grün','Tuch gelb')[i%3]
        for j in range(6):
            p,q_ = u+(j/6-.5)*w*1.1,u+((j+1)/6-.5)*w*1.1
            t = m if j%2 else 'Tuch weiß'
            b.face([f.at(p,1.04,.8),f.at(q_,1.04,.8),f.at(q_,1.42,.03),f.at(p,1.42,.03)],t)
            b.face([f.at(p,.93,.8),f.at(q_,.93,.8),f.at(q_,1.04,.8),f.at(p,1.04,.8)],t)
    for s,g in ((-1,Wand(b,-l/2,q/2,-pi/2)),(1,Wand(b,l/2,q/2,pi/2))):
        for i in range(3):
            g.flat(eckig((i-1)*1.25,.3,.9,1.2),.01,'Laden grün')
            for j in range(2):
                g.flat(eckig((i-1)*1.25+(j-.5)*.42,.36,.36,1.06),.016,r.choice(('honey','cool','honey')))
    dach(b,0,q/2,h,0.,l,q/2,1.,.4,'Blech',over=.22,giebel='Putz creme',kick=.26)
    for i in range(33):
        # Standing seams on the sheet metal.
        u = (i/32-.5)*(l+.36)
        for s in (-1,1):
            b.tube((u,q/2+s*(q/2+.2),h-.055),(u,q/2+s*.03,h+.894*.4*q/2+.03),.014,'Lack grau',n=4)
    z = h+.894*.4*q/2-.22
    kasten(b,0,q/2,0.,.7*l,1.,z,z+.62,'Rahmen')
    for a in (0.,pi):
        g = Wand(b,0,q/2,a,.5)
        for i in range(12):
            g.flat(eckig((i-5.5)*.7*l/12.3,z+.3,.7*l/12.3-.05,.26),.012,'honey' if i%3 else 'cool')
    dach(b,0,q/2,z+.62,0.,.7*l,.5,1.,.4,'Blech',over=.12,giebel='Rahmen',kick=.14)
    return b


def ware(q,kind,w,r):
    """What lies on the counter of a stall, w wide."""
    if kind == 'blumen':
        for i in range(12):
            x,y = (i%6-2.5)*w/6.4,-.72-.24*(i//6)
            q.vertical(x,y,.0,.2,.075,('Lack grün','Lack grau','Holz dunkel')[i%3],.095,8)
            m = ('Geranie','Dotter','Rose','Margerite','Kornblume','Rose hell')[(i*5+i//6)%6]
            for j in range(9):
                t,o = 2.4*j,.03*sqrt(j)
                p = Vector(q.at((x+o*cos(t),y+o*sin(t),.33+.05*r.random()-.02*sqrt(j))))
                u,v = Vector((.045,0,.012)),Vector((0,.018,.045))
                blueten.face([p-u,p-v,p+u,p+v],m if j%3 else f'Blatt {2+j%2}')
    elif kind == 'käse':
        for i in range(15):
            x,y = (i%5-2)*w/5.4,-.42-.13*(i//5)
            lathe(q,x,y,[(.44-.07*(i//5),.085),(.51-.07*(i//5),.085)],('Lack gelb','Zier ocker','Dotter')[i%3],8)
        for i in range(4):
            lathe(q,(i-1.5)*w/4.6,.1,[(.44,.12),(.58,.12)],'Zier ocker',9)
    elif kind == 'speck':
        for i in range(9):
            q.block((i-4)*w/10,-.2,.86,.07,.05,.26,('Specksteine','Leder','8a3524')[i%3])
        q.tube((-w/2,-.2,1.),(w/2,-.2,1.),.012,'Eisen',n=4)
        for i in range(12):
            q.block((i%6-2.5)*w/6.6,-.42-.17*(i//6),.46-.05*(i//6),.17,.11,.07,('Specksteine','c9776a','8a3524')[i%3])
    else:
        # Crates of apples lean towards the customers.
        for i in range(8):
            x,y,z = (i%4-1.5)*w/4.2,-.46-.3*(i//4),.4-.15*(i//4)
            q.block(x,y,z,.9*w/4.2,.27,.1,'Holz')
            m = ('Lack rot','9fbf4a','Lack gelb','d9573f')[(i+i//4)%4]
            for j in range(15):
                u,v = x+(j%5-2)*.17*w/4.2,y+(j//5-1)*.085
                lathe(q,u,v,[(z+.045,.022),(z+.075,.043),(z+.115,.03)],m,5)


def stand(x,d,a,w,tones,kind,seed,kunden=(-.55,.55)):
    """A market stall under a striped canopy, open towards the viewer."""
    b,r = city_parts(),Random(seed)
    q = Teil(b,x,d,0.,a)
    for i in (-1,1):
        q.vertical(i*w/2,-.42,0,1.06,.024,'Lack weiß',n=5)
        q.vertical(i*w/2,.42,0,1.3,.024,'Lack weiß',n=5)
    n = 2*round(w/.36)+1
    for i in range(n):
        u,v = (i/n-.5)*(w+.24),((i+1)/n-.5)*(w+.24)
        m = tones[i%2]
        q.face([(u,-.72,1.),(v,-.72,1.),(v,.1,1.36),(u,.1,1.36)],m)
        q.face([(u,.1,1.36),(v,.1,1.36),(v,.62,1.22),(u,.62,1.22)],m)
        q.face([(u,-.72,.86),(.5*(u+v),-.72,.83),(v,-.72,.86),(v,-.72,1.),(u,-.72,1.)],m)
    for i in (-1,1):
        s = i*(w+.24)/2
        q.face([(s,-.72,1.),(s,.62,1.0),(s,.62,1.22),(s,.1,1.36)][::i],tones[0])
    q.block(0,-.25,.2,w,.5,.4,'Holz')
    q.block(0,-.25,.415,w+.06,.56,.03,'Holz grau')
    q.block(0,.55,.55,w,.04,1.1,tones[0])
    ware(q,kind,w,r)
    p = q.at((r.uniform(-.2,.2)*w,.2,0))
    mensch(b,p[0],p[1],0.,.78,r,'f6f2e6')
    for i in range(2+seed%2):
        p = q.at((r.uniform(*kunden)*w,-1.25-.35*r.random(),0))
        mensch(b,p[0],p[1],0.,.78*r.uniform(.9,1.06),r)
    b.draw(f'Marktstand • {kind}',0,0,0)


def musikant(b,x,d,a,k,r,was):
    """A bandsman in Tyrolean dress: black hat with a feather, red waistcoat, leather breeches, white stockings."""
    q,haut = Teil(b,x,d,0.,a,k),r.choice(HAUT[:3])
    for s in (-1,1):
        q.block(s*.06,-.03,.02,.06,.13,.04,'Lack schwarz')
        q.tube((s*.06,0,.03),(s*.058,0,.26),.034,'Lack weiß',.04)
        q.tube((s*.058,0,.25),(s*.04,0,.49),.052,'Leder',.062)
    q.tube((0,0,.46),(0,0,.8),.1,'Lack rot',.125,7)
    q.vertical(0,0,.45,.5,.108,'Lack schwarz',n=7)
    for s in (-1,1):
        q.tube((s*.045,-.098,.5),(s*.055,-.118,.79),.014,'Tuch grün',n=4)
    q.vertical(0,0,.8,.95,.052,haut,.07)
    q.vertical(0,0,.935,.955,.135,'Lack schwarz',n=9)
    q.vertical(0,0,.955,1.05,.078,'Lack schwarz',.058,7)
    q.vertical(0,0,.957,.978,.083,'Lack grün',n=7)
    q.tube((.06,.02,.99),(.1,.07,1.2),.016,'Lack weiß',.005,4)
    def arm(s,p):
        e = (s*.18,-.05,.6)
        q.tube((s*.13,0,.77),e,.04,'Tuch weiß',.036)
        q.tube(e,p,.034,'Tuch weiß',.026)
        q.tube(p,(p[0]-s*.02,p[1]-.03,p[2]),.026,haut,n=4)
    if was == 'tuba':
        arm(-1,(-.1,-.17,.62)), arm(1,(.1,-.17,.55))
        q.tube((.02,-.19,.46),(-.02,-.17,.78),.07,'Messing',.09,8)
        q.tube((-.02,-.17,.78),(-.08,-.13,1.12),.055,'Messing',.17,10)
        q.tube((.02,-.27,.6),(.02,-.12,.6),.11,'Messing',n=9)
    elif was in ('trompete','posaune'):
        l = .3 if was == 'trompete' else .5
        arm(-1,(-.05,-.22,.84)), arm(1,(.05,-.2,.82))
        q.tube((0,-.08,.875),(0,-.1-l,.84),.013,'Messing',n=4)
        q.tube((0,-.1-l,.84),(0,-.2-l,.83),.018,'Messing',.07,8)
        q.block(0,-.2,.82,.03,.12,.06,'Messing')
    elif was == 'horn':
        arm(-1,(-.08,-.16,.68)), arm(1,(.1,-.14,.62))
        q.tube((-.03,-.18,.52),(.04,-.17,.74),.045,'Messing',.05,7)
        q.tube((.04,-.17,.74),(.1,-.14,.98),.04,'Messing',.115,9)
    elif was == 'klarinette':
        arm(-1,(-.03,-.17,.64)), arm(1,(.03,-.2,.56))
        q.tube((0,-.08,.86),(0,-.24,.48),.017,'Lack schwarz',.032,5)
    elif was == 'trommel':
        arm(-1,(-.2,-.2,.62)), arm(1,(.2,-.2,.62))
        q.tube((-.12,-.27,.52),(.12,-.27,.52),.24,'Lack weiß',n=14)
        q.tube((-.09,-.27,.52),(.09,-.27,.52),.247,'Lack rot',n=14)
        for s in (-1,1):
            q.tube((s*.2,-.24,.62),(s*.14,-.3,.6),.03,'Holz',n=5)
    elif was == 'becken':
        for s in (-1,1):
            arm(s,(s*.12,-.2,.68))
            q.tube((s*.06,-.22,.69),(s*.075,-.22,.69),.13,'Messing',.05,12)
    elif was == 'stab':
        arm(-1,(-.24,-.16,.9)), arm(1,(.26,-.12,.98))
        q.tube((.24,-.15,.98),(.3,-.26,1.12),.008,'Lack weiß',n=3)


def kapelle(x,d,a):
    """A brass band plays between the quay and the terrace."""
    b,r = city_parts(),Random(1809)
    ort = lambda u,v:dreh(x,d,a,u,v)
    for j,(v,namen) in enumerate(((-.2,('klarinette','klarinette','trompete','trompete','klarinette')),(1.15,('horn','trompete','posaune','horn','trompete','horn')),
                                  (2.5,('tuba','posaune','trommel','becken','tuba')))):
        n = len(namen)
        for i,was in enumerate(namen):
            t = i-(n-1)/2
            u,w = .9*t,v-.085*t*t
            musikant(b,*ort(1.08*u,1.12*w),a-.13*t+r.uniform(-.06,.06),.98*r.uniform(.96,1.05),r,was)
    musikant(b,*ort(.1,-1.9),a+pi,.98,r,'stab')
    b.draw('Blaskapelle',0,0,0)


def markt():
    r = Random(31)
    markthalle().draw('Markthalle',15.2,-31.2,0,-.62)
    for i,(s,o,w,tones,kind) in enumerate(((-1.9,6.2,1.7,('Tuch rot','Tuch weiß'),'blumen'),(1.6,8.6,1.7,('Tuch grün','Tuch weiß'),'käse'),(6.2,8.9,1.7,('Tuch rot','Tuch weiß'),'speck'),
                                         (10.7,8.9,1.8,('Tuch gelb','Tuch weiß'),'äpfel'),(15.4,8.4,1.7,('Tuch blau','Tuch weiß'),'blumen'))):
        x,d,_ = rechts(s,o)
        stand(x,d,-.42+.05*(i%2),w,tones,kind,40+i,(-.55,.55) if i else (.12,.6))      # the band stands to the left of the flowers
    stand(9.4,-49.6,-.34,1.8,('Tuch gelb','Tuch weiß'),'käse',53)
    stand(13.6,-44.2,-.3,1.8,('Tuch rot','Tuch weiß'),'speck',54)
    stand(17.,-40.6,-.26,1.8,('Tuch blau','Tuch weiß'),'äpfel',55)
    stand(14.6,-21.,-.2,1.8,('Tuch rot','Tuch weiß'),'äpfel',51)
    stand(17.4,-21.8,-.28,1.8,('Tuch grün','Tuch weiß'),'käse',52)
    # Tables in front of the hall and along the terrace.
    b = city_parts()
    for i,(s,o) in enumerate(((3.6,5.4),(7.2,5.2),(9.4,6.2),(12.4,5.2),(15.,5.6),(18.2,5.),(20.8,5.8),(13.8,7.2),(17.6,7.8),(8.6,11.4),(12.4,11.),(4.6,11.),(20.4,8.4),(23.4,6.2),(1.2,11.4),(.2,16.2),(3.2,17.4),(6.4,16.6))):
        x,d,_ = rechts(s,o)
        x,d = x+r.uniform(-.2,.2),d+r.uniform(-.2,.2)
        tisch(b,x,d,0.,.8,r,3+i%2)
        schirm(b,x+.08,d+.1,0.,1.42,.86,('Tuch rot','Tuch weiß','Tuch gelb','Tuch rot','Tuch grün')[i%5])
        b.vertical(x+.08,d+.1,0.,.06,.16,'Quader',n=8)
    b.draw('Gastgarten',0,0,0)
    for i,(s,o,h) in enumerate(((-3.6,9.9,4.2),(-.2,13.2,4.2),(3.9,13.6,4.),(8.2,14.6,3.8),(19.6,11.6,3.6),(24.2,8.8,3.4),(-9.8,14.8,4.6),(27.2,13.2,3.4))):
        x,d,_ = rechts(s,o)
        kastanie(x,d,h)
    for i,(s0,s1) in enumerate(((-12.4,-10.2),(.4,3.),(4.4,7.),(8.6,11.2),(12.8,15.4),(17.,19.6),(21.2,23.8),(25.4,27.8))):
        beet(s0,s1,3.05,.66,60+i)
    kapelle(1.9,-51.5,-.1)
    rondell(13.1,-57.2,1.35)
    # Somebody sits on the wall nearly everywhere, legs over the river.
    b = city_parts()
    for s,n in ((-13.4,2),(-11.6,1),(-9.9,3),(-7.4,2),(-5.3,2),(-3.1,3),(-.4,2),(2.2,1),(4.6,3),(8.,2),(10.8,2),(14.4,3),(18.,1),(20.7,2),(24.4,2),(28.,3)):
        for j in range(n):
            x,d,a = rechts(s+.52*(j-(n-1)/2),.1)
            sitzen(b,x,d,.32,a+pi/2+r.uniform(-.3,.3),.82,r)
    for s,o,rueck,m,h in ((-11.3,1.75,0,'c8503c','Lack weiß'),(-7.9,2.12,1,'3f6d8f','Lack gelb'),(-2.6,1.75,0,'d9a23c','Lack rot'),(3.4,2.12,1,'6f8f5a','Lack weiß'),(9.6,1.75,0,'e2559a','Lack weiß'),
                          (10.6,1.76,0,'3f6d8f','Lack blau'),(16.4,2.12,1,'c8503c','Lack weiß'),(22.4,1.76,0,'f0e6d2','Lack rot'),(27.8,2.1,1,'d9a23c','Lack weiß')):
        x,d,a = rechts(s,o)
        radler(b,x,d,0.,a+pi*rueck,.46,m,h)
    for s,o,n in ((-12.6,.9,2),(-6.,.95,2),(-1.6,.9,2),(1.2,1.,1),(6.2,.9,2),(12.6,.95,3),(16.6,.9,2),(19.6,.95,1),(26.,.9,2),(30.6,.9,2)):
        x,d,_ = rechts(s,o)
        gruppe(b,x,d,0.,n,.79,r)
    for x,d,n in ((-1.6,-55.4,2),(5.6,-53.4,3),(6.3,-51.6,2),(-.8,-52.7,2),(4.2,-55.6,2),(-.4,-56.2,2),(8.6,-46.6,2),(9.4,-49.8,3),(12.8,-44.6,2),(11.2,-41.4,2),(14.6,-39.4,3),(12.4,-33.,2),(11.8,-27.4,2),
                  (13.2,-24.4,3),(16.4,-24.6,2),(19.2,-23.6,2),(11.4,-20.4,2),(18.,-18.6,3),(13.,-17.2,2),(20.6,-19.6,2),(15.6,-47.4,2),(10.6,-51.4,2),(8.2,-51.6,2),(12.2,-47.8,3),(16.,-43.2,2),(18.6,-43.2,2),(14.8,-49.6,3),(7.4,-54.4,2),(3.,-54.2,1),(16.2,-54.6,3),(10.4,-61.4,2),(4.8,-58.4,3),(1.4,-60.6,2)):
        gruppe(b,x,d,0.,n,.77,r)
    b.draw('Leute • Markt',0,0,0)
    b = city_parts()
    for x,d,n in ((8.4,-6.6,2),(9.8,-8.8,3),(7.6,-4.6,2),(13.6,-7.8,2),(15.2,-9.4,3),(17.2,-8.2,2),(19.4,-9.8,2),(21.2,-10.8,3),(13.8,-10.6,2),(10.2,-6.1,2),(18.6,-11.4,1),(16.2,-11.2,2)):
        gruppe(b,x,d,0.,n,.5,r)
    b.draw('Leute • Altstadt',0,0,0)
    for i,s in enumerate((-13.,-1.6,6.,13.8,21.6,29.4)):
        x,d,_ = rechts(s,2.66)
        laterne(x,d,0.,1.6,190.)
    for x,d in ((9.6,-7.4),(13.4,-11.),(19.4,-12.4),(12.4,-18.8),(17.4,-18.9),(21.4,-20.4)):
        laterne(x,d,0.,1.25,100.)
    for x,d in ((5.9,-54.4),(11.4,-46.4)):
        laterne(x,d,0.,1.6,190.)
    for i,(x,d,palette) in enumerate(((11.9,-17.,('c8202e','f4f1ea','c8202e')),(13.1,-17.35,('f4f1ea','c8202e')),(14.3,-17.7,('c8202e','f4f1ea')))):
        b = city_parts()
        b.vertical(x,d,0.,3.5,.035,'Lack weiß',.022,8)
        lathe(b,x,d,[(3.48,.02),(3.54,.05),(3.6,.02)],'Gold',8)
        b.draw('Fahnenmast',0,0,0)
        tricolour(f'Fahne • {i}',x+.03,d,3.42,1.15,palette,-.2)


markt()

# --- River life --------------------------------------------------------------------------

group('18  •  Fluss')
HELME = 'Lack gelb','Lack weiß','Lack blau','Lack orange','Lack grün'


def wildwasser(q,u,v,h,a,k,r,helm,seite,weste='Lack rot',paddel='Lack gelb'):
    """Somebody in a red life jacket and a helmet, kneeling at the edge of a raft with a paddle on the given side."""
    p = Teil(q.b,*q.at((u,v,h)),a,k)
    haut = r.choice(HAUT)
    p.tube((-.02,0,0),(.07,0,.42),.15,weste,.19,7)
    p.tube((.02,-.16,.17),(.04,.16,.17),.06,'Lack schwarz',n=4)
    p.tube((.07,0,.42),(.09,0,.54),.07,haut,.1,6)
    lathe(p,.1,0,[(.52,.12),(.6,.145),(.69,.12),(.74,.05)],helm,8)
    for s in (-1,1):
        p.tube((-.02,s*.1,.05),(.28,s*.15,.02),.085,'293445',.07,5)
    lang,tief = (.24,seite*.2,.56),(.42,seite*.52,-.24)
    p.tube(lang,tief,.022,'Lack schwarz',n=4)
    p.tube(tief,(.46,seite*.58,-.4),.03,paddel,.085,4)
    p.tube((.08,seite*.17,.38),(.24+.09,seite*.2+seite*.16,.2),.05,weste,.04,4)
    p.tube((.08,-seite*.16,.38),lang,.05,weste,.04,4)


def raft(x,d,a,l,tone,n,seed):
    """Rubber raft on its way down to the bridge, n paddlers on each side and a guide at the stern."""
    b,r,z = city_parts(),Random(seed),pegel(d)+.03
    q,w,rohr = Teil(b,x,d,z,a),.23*l,.062*l
    oval = []
    for t in (2*pi*i/20 for i in range(20)):
        c,s = cos(t),sin(t)
        oval.append((.46*l*abs(c)**.6*(1 if c > 0 else -1),w*abs(s)**.55*(1 if s > 0 else -1),rohr+.075*l*max(0.,abs(c)-.55)/.45))
    for p,e in zip(oval,oval[1:]+oval[:1]):
        q.tube(p,e,rohr,tone,n=8)
    q.face([(u,.96*v,.04) for u,v,_ in oval],'Lack grau')
    for u in (-.22*l,0.,.22*l):
        q.tube((u,-w,.055*l),(u,w,.055*l),.042*l,'Lack grau',n=7)
    q.tube((.4*l,-.1*l,.17*l),(.4*l,.1*l,.17*l),.012*l,'Lack weiß',n=4)
    k = .2*l
    for i in range(n):
        u = (.27-.5*i/max(1,n-1))*l
        for s in (-1,1):
            wildwasser(q,u,s*w*.98,2*rohr-.01,r.uniform(-.14,.14),k*r.uniform(.95,1.05),r,HELME[(i+seed)%5],s)
    wildwasser(q,-.41*l,0.,2*rohr+.05,.1,1.05*k,r,'Lack weiß',1,'Lack blau','Lack orange')
    # Spray at the bow and the sides, a wake that opens behind.
    for i in range(26):
        t = i/26
        for s in (-1,1):
            u,v = (.52-1.5*t)*l,s*(w+rohr*.9)*(.35+.75*min(1.,2.4*t)+.55*max(0.,t-.6))
            X,D = dreh(x,d,a,u+r.uniform(-.04,.04)*l,v+r.uniform(-.02,.04)*l*s)
            gischt(b,X,D,a+pi-s*(.75 if t < .15 else .22),r.uniform(.05,.1)*l*(1.2-.5*t),.018*l,z+.002+.0012*i+.0006*(s > 0),.8*t)
    b.draw(f'Schlauchboot • {seed}',0,0,0)


def kajak(b,x,d,a,l,tone,r,helm):
    """A short river kayak with a double paddle."""
    z = pegel(d)+.02
    q = Teil(b,x,d,z,a)
    rows = [(-.5,.012,.1),(-.4,.055,.085),(-.2,.1,.09),(.06,.108,.1),(.26,.085,.1),(.42,.045,.12),(.5,.01,.14)]
    vs = [(u*l,e*w*l,h) for u,w,top in rows for e,h in ((0.,-.05),(1.,.02),(.82,.06*1.),(0.,top*l*.72),(-.82,.06),(-1.,.02))]
    q.add(vs,[(6*j+i,6*j+6+i,6*j+6+(i+1)%6,6*j+(i+1)%6) for j in range(6) for i in range(6)]+[tuple(range(6)),(41,40,39,38,37,36)],tone)
    k = .27*l
    p = Teil(b,*q.at((-.05*l,0,.05*l)),a,k)
    haut = r.choice(HAUT)
    p.vertical(0,0,-.02,.08,.27,'Lack schwarz',.2,8)
    p.tube((0,0,.04),(.03,0,.52),.16,'Lack rot',.2,7)
    p.tube((.03,0,.52),(.05,0,.64),.07,haut,.1,6)
    lathe(p,.05,0,[(.62,.12),(.71,.15),(.8,.12),(.85,.05)],helm,8)
    t = r.uniform(.25,.55)*r.choice((-1,1))
    c,s = cos(t),sin(t)
    p.tube((.3,-.95*c,.4-.95*s),(.3,.95*c,.4+.95*s),.02,'Lack schwarz',n=4)
    for e in (-1,1):
        p.tube((.3,e*.86*c,.4+e*.86*s),(.3,e*1.16*c,.4+e*1.16*s),.05,'Lack weiß',.09,4)
        p.tube((.04,e*.18,.46),(.3,e*.36*c,.4+e*.36*s),.05,'Lack rot',.04,4)
    for i in range(12):
        t = i/12
        for s in (-1,1):
            X,D = dreh(x,d,a,(.5-1.4*t)*l,s*(.05+.12*t)*l)
            gischt(b,X,D,a+pi-s*.2,.07*l*(1.2-.6*t),.014*l,z+.001+.0015*i+.0007*(s > 0),.25+.7*t)


def angler(b,x,d,z,a,k,r):
    """Somebody in waders at the tip of the gravel with a bent rod."""
    q = Teil(b,x,d,z,a,k)
    for s in (-1,1):
        q.tube((.02,s*.07,0),(0,s*.045,.5),.055,'4a5a3c',.065)
    q.tube((0,0,.46),(.02,0,.82),.115,'4a5a3c',.14,6)
    q.vertical(.02,0,.82,.96,.055,'d99a72',.075)
    q.vertical(.02,0,.94,.965,.13,'c9b79a',n=8)
    q.vertical(.02,0,.965,1.05,.075,'c9b79a',.055,6)
    for s in (-1,1):
        q.tube((.02,s*.13,.78),(.24,s*.05,.66),.034,'c8503c',.028,4)
    p = [(.2,0,.62),(.55,0,1.1),(.95,0,1.52),(1.4,0,1.78),(1.85,0,1.82),(2.15,0,1.62)]
    for i,(e,f) in enumerate(zip(p,p[1:])):
        q.tube(e,f,.016-.002*i,'Holz dunkel',n=4)
    q.tube(p[-1],(2.75,.1,-.12),.0045,'Lack weiß',n=3)
    q.block(-.35,.25,.09,.22,.16,.18,'Tuch grün')


def fluss():
    r = Random(20)
    raft(-3.7,-36.2,.74,3.7,'Lack blau',3,1)
    raft(2.9,-22.8,.98,2.9,'Lack orange',3,2)
    raft(-13.6,-33.4,.5,3.3,'Lack gelb',3,3)
    b = city_parts()
    for x,d,a,l,tone,helm in ((5.3,-18.4,1.05,1.75,'Lack gelb','Lack weiß'),(-.6,-29.8,.8,2.,'Lack orange','Lack blau'),(-9.4,-39.6,.62,2.2,'Lack grün','Lack gelb'),
                              (-7.6,-20.6,.42,1.75,'Lack rot','Lack weiß'),(-16.4,-22.4,.34,1.8,'Lack blau','Lack gelb'),(-6.6,-46.4,.75,2.3,'Lack gelb','Lack rot'),
                              (1.7,-33.8,.95,2.,'Lack rot','Lack weiß')):
        kajak(b,x,d,a,l,tone,r,helm)
    b.draw('Kajaks',0,0,0)
    b = city_parts()
    x,d = insel(4.5,-.12)
    angler(b,x,d,WASSER+inselhoehe(4.5,-.12)+.03,-.5,.64,r)
    x,d,_ = links(-9.,-1.2)
    angler(b,x,d,pegel(d)+.14,-1.9,.5,r)
    for x,d in (insel(-2.4,-.5),):
        gruppe(b,x,d,WASSER+inselhoehe(-2.4,-.5)-.02,2,.6,r)
    b.draw('Angler',0,0,0)
    # The current breaks at the piers, at boulders and along the gravel.
    b = city_parts()
    for p in PFEILER:
        for i in range(34):
            t = r.random()
            x,d = auf(p+r.uniform(-.28,.28)*(1+1.4*t),-1.32+(4.6*t if i%4 else -.12))
            gischt(b,x,d,1.05+r.uniform(-.2,.2),.2*(1.25-.6*t),.022,pegel(d)+.016+.0005*i,.85*t)
    for x,d,w in ((*insel(-5.7,-.2),.8),(3.,-15.,.6),(-13.8,-16.9,.6),(-19.5,-27.6,.7),(4.9,-28.9,.6)):
        for i in range(24):
            t = r.random()
            u,v = dreh(x,d,.6,-.4*w+3.4*w*t,r.uniform(-.75,.75)*w*(.7+t))
            gischt(b,u,v,.6+r.uniform(-.25,.25),.24*w*(1.4-t),.035*w,pegel(v)+.016+.0005*i,.9*t)
    for i in range(80):
        # Little standing waves in the fast water above the bridge.
        t = r.random()
        s,o = r.uniform(18.,33.),r.uniform(-3.6,-.5)
        x,d,a = rechts(s,o)
        gischt(b,x,d,a+r.uniform(-.2,.2),r.uniform(.12,.3),.024,pegel(d)+.018+.0003*i,r.uniform(.2,.95))
    for i in range(90):
        t = r.uniform(0,2*pi)
        x,d = insel(INSEL[3]*1.05*cos(t),INSEL[4]*1.12*sin(t)*(1-.3*cos(t)))
        gischt(b,x,d,INSEL[2]+r.uniform(-.15,.15)+.35*sin(2*t),r.uniform(.12,.28),.022,WASSER+.018+.0003*i,r.uniform(.2,.9))
    b.draw('Gischt',0,0,0)


fluss()

group('19  •  Licht')


def lichterkette(punkte,h,b,n=9):
    """A string of small bulbs that sags between two points."""
    for (x,d),(u,v) in punkte:
        way = [Vector((x+(u-x)*t,d+(v-d)*t,h-.45*4*t*(1-t)*.5)) for t in (i/n for i in range(n+1))]
        for p,q in zip(way,way[1:]):
            b.tube(p,q,.007,'Lack schwarz',n=3)
        for p in way[1:-1]:
            lathe(b,p.x,p.y,[(p.z-.09,.018),(p.z-.055,.036),(p.z-.01,.014)],'honey',6)


def licht():
    b = city_parts()
    masten = [rechts(s,o)[:2] for s,o in ((2.6,4.2),(8.2,4.1),(14.,4.),(20.2,4.1),(17.,8.6),(11.2,8.),(5.4,8.2))]
    for x,d in masten:
        b.vertical(x,d,0.,2.1,.024,'Holz dunkel',n=5)
    lichterkette([(masten[i],masten[j]) for i,j in ((0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(6,0),(6,1),(5,2))],2.08,b)
    b.draw('Lichterketten',0,0,0)
    for i,(p,q,power,groesse) in enumerate((((6.3,-.9,5.3),(7.7,1.5,7.2),46.,.5),((9.1,-1.2,5.3),(7.75,1.5,6.7),34.,.5),((5.,1.,4.6),(7.4,1.6,8.),30.,.4))):
        scheinwerfer(f'Stadtturm • Licht {i}',p,q,power,groesse,'ffd9a4')
    scheinwerfer('Goldenes Dachl • Licht',(6.5,-5.,1.),(7.3,-3.,2.5),30.,.4,'ffd08a')
    scheinwerfer('Dom • Licht',(4.6,8.,3.),(5.8,11.6,3.7),36.,.6,'ffd9a4')
    scheinwerfer('Dom • Kuppel',(7.6,12.,4.6),(6.3,15.,4.4),20.,.6,'ffd9a4')
    scheinwerfer('Mariahilf • Kuppel',(-9.4,.9,4.9),(-7.5,4.4,5.),30.,.5,'ffd9a4')
    scheinwerfer('Ottoburg • Licht',(10.,-9.8,.4),(11.5,-7.4,2.3),24.,.6,'ffc98c')
    for i,s in enumerate((-2.2,-5.6,-8.9,-12.9,-17.4,-22.)):
        x,d,a = links(s,.25)
        u,v,_ = links(s,2.6)
        scheinwerfer(f'Mariahilf • Licht {i}',(x,d,.3),(u,v,2.2),30.,1.2,'ffc98c')
    for i,x in enumerate((9.6,14.2,18.6)):
        scheinwerfer(f'Altstadt • Licht {i}',(x-.6,ZEILE(x)-2.2,.4),(x,ZEILE(x),2.2),24.,1.2,'ffc98c')
    for i,(s,o,power) in enumerate(((5.4,6.,130.),(11.4,6.4,130.),(17.4,6.6,130.),(1.,8.4,110.),(-5.6,5.,110.))):
        x,d,_ = rechts(s,o)
        ob = lamp(f'Terrasse • Licht {i}',xyz(x,d,2.),power,.3,'ffc27c')
        ob.visible_glossy = False
        for frame,phase in moments:
            key(ob.data,'energy',power*wache[phase],frame)
    for i,u in enumerate((-2.8,0.,2.8)):
        x,d = dreh(15.2,-31.2,-.62,u,-.9)
        ob = lamp(f'Markthalle • Licht {i}',xyz(x,d,.86),26.,.2,'ffc27c')
        for frame,phase in moments:
            key(ob.data,'energy',26.*wache[phase],frame)


licht()
sc['orbit_target'] = tuple(xyz(0,-4,2.))

for name,c in laub.items():
    c.draw(name,0,0,0)['breeze'] = .36
staemme.draw('Baumstämme',0,0,0)
laternen.draw('Laternen',0,0,0)
blueten.draw('Quayside planting',0,0,0)
