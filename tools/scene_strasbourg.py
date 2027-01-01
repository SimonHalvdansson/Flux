"""Strasbourg. From above the Barrage Vauban over the Ponts Couverts to the cathedral.

The Ill divides at the covered bridges. The channels of Petite France narrow towards the
Grande Île, and the houses shrink with them, so that the cathedral can stand over the roofs
at a third of the scale of the towers in front. Behind it lie the Neustadt, the European
quarter and the Rhine. The Black Forest closes the plain. Below the viewer lie the roof
terrace of the dam, the market on the left quay and the boats in the basin.
"""
from math import atan2, exp, hypot, radians, sqrt
from random import Random

import backdrop as bd
from city_plots import Plots
from civic import archivolt, frieze, lathe, rings, strollers, tricolour
from hillside import TreeSpan, aim_camera, color, foliage, key, moments

tilt, reach = radians(12.5), 237.
aim_camera(xyz(0,-reach*cos(tilt),4+reach*sin(tilt)),12.5,490)
niveau = -.86                                   # of the water
dom, dom_scale, dom_turn = (-1.,3.3), .0765, -.49


def rotate(x,y,a,u,v):
    return x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)


def on(line,t,k=1):
    """Follow a polyline sorted on coordinate k and return the other one."""
    for p,q in zip(line,line[1:]):
        if t <= q[k]:
            break
    return p[1-k]+(q[1-k]-p[1-k])*(t-p[k])/(q[k]-p[k])


def taille(d):
    """Scale of the houses. They lose half their size between the towers and the cathedral."""
    return exp(-.055*(max(-13.,min(d,9.))+12))


# Water's edges as (x, d), from the viewer downstream.
rive_nord = [(-3.6,-92),(-5.4,-74),(-7.4,-58),(-9.9,-43),(-12.4,-30),(-14.7,-20),(-15.7,-13),(-16.,-8.6),
             (-18.6,-4.4),(-23.6,-1.6),(-34.,.4),(-52.,1.8)]
bourreau = [(-9.6,-17.2),(-10.9,-14.6),(-11.2,-11.4),(-12.2,-7),(-13.2,-3.6),(-12.8,-1.2)], \
           [(-8.8,-17.2),(-7.7,-14.6),(-7.6,-11.4),(-7.4,-7),(-7.1,-3.6),(-6.9,-1.2)]
altheim = [(-4.6,-17.6),(-5.6,-14.4),(-5.7,-10.6),(-5.5,-6.4),(-5.3,-3.2),(-5.2,-1.)], \
          [(-3.8,-17.6),(-2.7,-14.4),(-1.7,-10.6),(-1.8,-6.4),(-1.9,-3.2),(-1.9,-1.)]
moulins = [(8.1,-37),(7.2,-30),(6.8,-21),(6.9,-13.6),(4.5,-9.4),(2.7,-6.),(1.6,-3.2),(1.1,-1.)], \
          [(9.1,-37),(10.4,-30),(11.4,-21),(11.7,-13.6),(11.6,-9.4),(11.1,-6.),(10.4,-3.2),(9.4,-1.)]
finkwiller = [(21.,-92),(19.2,-60),(18.1,-40),(17.3,-24),(16.4,-13),(15.8,-7.6),(16.6,-3.8),(20.4,-.6),
              (24.4,2.2),(26.,5.2)]
grande_ile = [(-52.,5.2),(-36.,4.2),(-26.,2.8),(-19.4,1.5),(-15.,.9),(-6.,1.),(2.,1.1),(9.6,1.7),(15.6,3.3),
              (19.4,5.2)]


# --- Materials ---------------------------------------------------------------------------

for name,tones in {'Pavé': 'b8a894 93836f', 'Dallage': 'cdbca4 a6957e', 'Gravier': 'd6c3a0 b49c78',
                   'Asphalte': '78736f 5d5a59', 'Pelouse': '7d9449 566d31', 'Brique': 'a9644c 74402f',
                   'Brique des tours': 'bfa485 90765c', 'Grès patiné': 'ccb595 a2886c',
                   'Grès des Vosges': 'c79a80 966853', 'Grès clair': 'dcb89d b38a6f',
                   'Crépi blanc': 'f5eee0 dccfba', 'Crépi crème': 'f3e2bf d5bb8f', 'Crépi ocre': 'e8b867 c48a42',
                   'Crépi saumon': 'e3ab8d c07f63', 'Crépi bleu': 'b7c6cb 8fa3ac', 'Crépi tilleul': 'c9cda9 a3aa82',
                   'Crépi rouge': 'bd6a52 934936', 'Colombage': '5b3b2b 3c251b',
                   'Colombage roux': '7d4932 553021'}.items():
    tone,shade = tones.split()
    surface(name,tone,.78,texture=(shade,(3.1,3.3,3.9),.01))
for i,(tone,shade) in enumerate((('9d543d','6f3628'),('b26c4f','814833'),('87493a','5e3127'),('94624c','694233'),
                                ('84654f','5a4534'),('8a7762','5e4e3e'))):
    city_bond(surface(f'Tuile {i}',tone,.76,texture=(shade,(2.6,2.6,2.6),.014)),course=.075)
for name in ('Brique','Brique des tours'):
    city_bond(material(name),course=.085)
city_bond(material('Grès des Vosges'),True,course=.17)
# The cathedral is modelled in full metres, so its grain is coarser.
for name,tone,shade in (('Grès rose','d99f8b','a86d5d'),('Grès sombre','ac7061','7a4c42'),('Dalle','b98f80','8a6457'),
                        ('Dentelle','e9bfad','bf8473'),('Cuivre','86ab99','5b8273')):
    surface(name,tone,.75,texture=(shade,(.16,.17,.11),.12))
ecumes = 'Écume','Écume légère','Écume fine'
for name,tone,rough in (('Cuivre clair','a5c5b2',.6),('Embrasure','3f2a26',.9),('Porte','3b2a24',.7),
                        ('Menuiserie','efe6d4',.6),('Vantail','4c665f',.6),('Vantail clair','6f8b82',.6),
                        ('Écume','f3f8f7',.5),('Écume légère','c9dadd',.5),('Écume fine','8fabb8',.5),
                        ('Coque blanche','f4f1ea',.35),('Coque bleue','274a78',.35),
                        ('Toile écrue','f1e4c8',.8),('Toile rouge','b8473a',.8)):
    surface(name,tone,rough)
surface('Ferronnerie','2f3035',.45,.5)
surface('Or','d9a441',.35,.8)
surface('Écorce','6d5848',.85,texture=('4a3a30',(5.,5.,2.),.01))
for name,tone in (('Géranium rouge','c8283a'),('Géranium rose','ec7f9b'),('Géranium corail','ee6a4a'),
                  ('Lavande','8d78c9'),('Camomille','fbf3d8')):
    foliage(name,tone)
for i,tone in enumerate(('33491f','4b672a','668236','839c44','a3b552','c6c36a')):
    foliage(f'Feuille {i}',tone)
vitres = 'cool','cool','smoke','smoke','curtain','amber','honey'
for name,tone,glow in (('Abat-son','4a3230',.12),('Vitrail','46475a',.16),('Rosace','56516e',.4)):
    shader = surface(name,tone,.35,glow=glow).node_tree.nodes['Principled BSDF']
    shader.inputs['Emission Color'].default_value = color('ffa552')
# Floodlights and the saloons of the boats burn from dusk to dawn.
veille = dict(night=1.,dusk=.85,evening=.16,dawn=.4,day=.01)
shader = surface('Salon','5d707a',.2,.2).node_tree.nodes['Principled BSDF']
shader.inputs['Emission Color'].default_value = color('ffb765')
for frame,phase in moments:
    key(shader.inputs['Emission Strength'],'default_value',.8*veille[phase],frame)


# --- Walls -------------------------------------------------------------------------------

class Face:
    """A wall seen from the street. u runs along it, z up and out towards the viewer."""
    def __init__(self,b,x=0.,y=0.,a=0.,out=0.):
        self.b,self.c,self.s = b,cos(a),sin(a)
        self.x,self.y = x+out*self.s,y-out*self.c

    def at(self,u,z,out=0.):
        return self.x+u*self.c+out*self.s, self.y+u*self.s-out*self.c, z

    def flat(self,outline,out,m):
        self.b.add([self.at(u,z,out) for u,z in outline],[tuple(range(len(outline)))],m)

    def raised(self,outline,out,m,back=0.,closed=False):
        """Relief on masonry. Leave the rear open unless the sky shows behind it."""
        n = len(outline)
        faces = [tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        if closed:
            faces.append(tuple(reversed(range(n))))
        self.b.add([self.at(u,z,o) for o in (back,out) for u,z in outline],faces,m)

    def bar(self,u,z,w,h,out,m,back=0.):
        self.raised([(u-w/2,z),(u+w/2,z),(u+w/2,z+h),(u-w/2,z+h)],out,m,back)

    def brace(self,u,z,p,q,w,out,m,back=0.):
        k = .5*w/hypot(p-u,q-z)
        a,c = (q-z)*k,(u-p)*k
        self.raised([(u-a,z-c),(u+a,z+c),(p+a,q+c),(p-a,q-c)],out,m,back)

    def line(self,u,z,p,q,w,out,m):
        k = .5*w/hypot(p-u,q-z)
        a,c = (q-z)*k,(u-p)*k
        self.flat([(u+a,z+c),(p+a,q+c),(p-a,q-c),(u-a,z-c)],out,m)

    def ring(self,outer,inner,out,m,back=0.):
        """Moulding between two open paths with the same number of points."""
        n = len(outer)
        vs = [self.at(u,z,o) for o in (back,out) for path in (outer,inner) for u,z in path]
        self.b.add(vs,[q for i in range(n-1) for q in ((i+2*n,i+2*n+1,i+3*n+1,i+3*n),
                   (i,i+1,i+2*n+1,i+2*n),(i+n+1,i+n,i+3*n,i+3*n+1))],m)


def ogive(u,z,w,h,rise=None,n=4):
    """Pointed opening, counterclockwise from the lower left."""
    r = w/2
    rise = rise or min(.92*w,.55*h)
    k = (r*r+rise*rise)/w
    t = atan2(rise,k-r)
    side = [(u+r-k+k*cos(t*i/n),z+h-rise+k*sin(t*i/n)) for i in range(n+1)]
    return [(u-r,z),(u+r,z)]+side+[(2*u-p,q) for p,q in side[-2::-1]]


def round_head(u,z,w,h,n=6):
    r = w/2
    return [(u-r,z),(u+r,z)]+[(u+r*cos(pi*i/n),z+h-r+r*sin(pi*i/n)) for i in range(n+1)]


def lancet(f,u,z,w,h,glass,out=0.,lights=2,band=.13,head=ogive,m='Dentelle'):
    """Traceried window: dark reveal, coloured glass, moulded arch, mullions and an eye."""
    e = band*w
    f.flat(head(u,z,w,h),out+.06*w,'Embrasure')
    f.flat(head(u,z+.03*w,.88*w,h-.09*w),out+.09*w,glass)
    outer,inner = head(u,z-.02*h,w+2*e,h+.02*h+1.3*e),head(u,z-.02*h,w,h+.02*h)
    f.ring(outer[1:]+outer[:1],inner[1:]+inner[:1],out+.24*w,m)
    rise = min(.92*w,.55*h) if head is ogive else w/2
    for i in range(1,lights):
        f.bar(u+w*(i/lights-.5),z,.055*w,h-rise,out+.15*w,m)
    if lights > 1:
        r = .2*w
        for i in range(lights):
            p,c = w/lights,u+w*((i+.5)/lights-.5)
            small,cut = [ogive(c,z+h-1.5*rise,k*p,rise*t,n=2) for k,t in ((1,.72),(.74,.6))]
            f.ring(small[1:]+small[:1],cut[1:]+cut[:1],out+.13*w,m)
        eye = [(u+r*cos(i*pi/4),z+h-.52*rise+r*sin(i*pi/4)) for i in range(9)]
        f.ring(eye,[(u+.62*(p-u),z+h-.52*rise+.62*(q-z-h+.52*rise)) for p,q in eye],out+.14*w,m)


def fiale(b,x,y,z,w,h,m='Grès rose',cap='Dentelle'):
    """Square pinnacle with a gabled shoulder."""
    b.block(x,y,z+.22*h,w,w,.44*h,m)
    b.block(x,y,z+.45*h,1.22*w,1.22*w,.05*h,cap)
    k = .5*w
    b.add([(x-k,y-k,z+.47*h),(x+k,y-k,z+.47*h),(x+k,y+k,z+.47*h),(x-k,y+k,z+.47*h),(x,y,z+h)],
          [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],cap)


def wimperg(f,u,z,w,h,out,m='Dentelle',back=0.):
    """Steep openwork gable over a portal or a window."""
    k = .1*w
    outer = [(u+w/2,z),(u,z+h),(u-w/2,z)]
    inner = [(u+w/2-1.7*k,z),(u,z+h-2.*k*h/w),(u-w/2+1.7*k,z)]
    f.ring(outer,inner,out,m,back)
    for s in (-1,1):
        for i in range(1,5):
            t = i/5
            f.bar(u+s*w/2*(1-t)+s*.03*w,z+h*t-.02*w,.07*w,.07*w,out+.02*w,m,back)
    f.bar(u,z+h,.09*w,.2*h,out,m,back)


# --- Water, quays and bridges ------------------------------------------------------------

def offset(line,k,closed=False):
    """The same line moved k metres to its left, mitred at the corners."""
    n = len(line)
    out = []
    for i,(x,d) in enumerate(line):
        (p,q),(u,v) = [line[(i+j)%n] if closed else line[min(n-1,max(0,i+j))] for j in (-1,1)]
        sides = [(-dy/hypot(dx,dy),dx/hypot(dx,dy)) for dx,dy in ((x-p,d-q),(u-x,v-d)) if dx or dy]
        a,b = sides[0],sides[-1]
        s = 1+a[0]*b[0]+a[1]*b[1]
        out.append((x+k*(a[0]+b[0])/s,d+k*(a[1]+b[1])/s))
    return out


def pas(line,step):
    """Points and headings at a regular step along a line."""
    out,rest = [],step/2
    for (x,d),(u,v) in zip(line,line[1:]):
        l = hypot(u-x,v-d)
        while rest < l:
            out.append((x+(u-x)*rest/l,d+(v-d)*rest/l,atan2(v-d,u-x)))
            rest += step
        rest -= l
    return out


def quai(name,line,closed=False,lip=.05):
    """Sandstone wall and coping. The land lies to the left of the line."""
    b = city_parts()
    outer,inner = offset(line,-.05,closed),offset(line,.2,closed)
    n = len(line)
    for i in range(n if closed else n-1):
        j = (i+1)%n
        p,q,a,c,e,g = line[i],line[j],outer[i],outer[j],inner[i],inner[j]
        b.face([(*p,-1.4),(*q,-1.4),(*q,-.08),(*p,-.08)],'Grès des Vosges')
        b.face([(*a,-.1),(*c,-.1),(*c,lip),(*a,lip)],'Grès clair')
        b.face([(*a,lip),(*c,lip),(*g,lip),(*e,lip)],'Grès clair')
        b.face([(*g,-.05),(*e,-.05),(*e,lip),(*g,lip)],'Grès clair')
    b.draw('Quai • '+name,0,0,0)


def terre(name,left,right,mat,nx=8,step=1.6,z=0.):
    """Ground between two edges that both run from the viewer downstream."""
    rows = sorted({p[1] for p in left+right})
    ds = [rows[0]]
    for a,b in zip(rows,rows[1:]):
        n = max(1,round((b-a)/step))
        ds.extend(a+(b-a)*i/n for i in range(1,n+1))
    def point(i,j):
        a,b = on(left,ds[j]),on(right,ds[j])
        return xyz(a+(b-a)*i/nx,ds[j],z)
    return grid_mesh(name,nx,len(ds)-1,point,mat)


def ruban(name,line,v0,v1,z,m,step=1.2):
    """A strip of paving or lawn between two distances from a line."""
    way = []
    for (x,d),(u,v) in zip(line,line[1:]):
        n = max(1,round(hypot(u-x,v-d)/step))
        way.extend((x+(u-x)*i/n,d+(v-d)*i/n) for i in range(n))
    way.append(line[-1])
    rows = [offset(way,v0+(v1-v0)*j/3) for j in range(4)]
    ob = grid_mesh(name,len(way)-1,3,lambda i,j:xyz(*rows[3-j][i],z),m)
    return ob


def garde(b,line,z,h=.25,gap=.115,m='Ferronnerie'):
    """Wrought-iron railing along points (x, d)."""
    for (x,d),(u,v) in zip(line,line[1:]):
        l = hypot(u-x,v-d)
        n = max(1,round(l/gap))
        for t,r in ((h,.013),(.18*h,.009)):
            b.tube((x,d,z+t),(u,v,z+t),r,m,n=4)
        for i in range(n+1):
            p,q = x+(u-x)*i/n,d+(v-d)*i/n
            r = .013 if i%8==0 else .0055
            b.vertical(p,q,z,z+h*(1.08 if i%8==0 else 1.),r,m,n=3)


def geraniums(name,places):
    """Flower boxes at (x, d, z, width, angle), all in one mesh of loose petals and leaves."""
    b,c = city_parts(),city_parts()
    r = Random(len(places))
    for x,d,z,w,a in places:
        s = .055*(w/.4)**.35
        b.add([(*rotate(x,d,a,u,v),z+h) for h in (-.9*s,.2*s) for u,v in ((-w/2,-s),(w/2,-s),(w/2,s),(-w/2,s))],
              [(0,1,5,4),(4,5,6,7)]+[(1,2,6,5),(3,0,4,7)]*(w > .3),'Colombage roux')
        red = r.choice(('Géranium rouge','Géranium rouge','Géranium rose','Géranium corail'))
        for i in range(max(5,round(w/(.62*s)))):
            u = w*r.uniform(-.52,.52)
            p = Vector((*rotate(x,d,a,u,-.5*s+r.uniform(-1.3,.5)*s),z+r.uniform(-.7,1.6)*s))
            for j in range(3):
                t,k = r.uniform(0,2*pi),s*r.uniform(.5,.95)
                side = Vector((cos(t),.5*sin(t),r.uniform(-.5,.5)))*k
                rise = Vector((-.4*sin(t),-.55,.75))*k
                m = red if j or i%3 else r.choice(('Feuille 2','Feuille 3'))
                c.face([p-side,p-rise*.5+side*.2,p+side,p+rise],m)
    b.draw(name+' • bacs',0,0,0)
    ob = c.draw(name+' • geraniums',0,0,0)
    ob['breeze'] = .2


fleurs = []


def pont(name,p,q,spans,width=1.35,deck=.3,spring=-.52,flowers=True):
    """Low segmental arches in sandstone. The upstream side looks towards the viewer."""
    b = city_parts()
    length,a = hypot(q[0]-p[0],q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])
    x,d = (p[0]+q[0])/2,(p[1]+q[1])/2
    pitch,half = length/spans,.5*length/spans-.24
    for f in (Face(b,0,0,0,width/2),Face(b,0,0,pi,width/2)):
        for i in range(spans):
            c = (i+.5)*pitch-length/2
            bow = [(c-half*cos(pi*k/12),spring+(deck-.2-spring)*sin(pi*k/12)**.8) for k in range(13)]
            for (u,z),(v,w) in zip(bow,bow[1:]):
                f.flat([(u,z),(v,w),(v,deck),(u,deck)],0,'Grès des Vosges')
            f.ring([(c-(half+.13)*cos(pi*k/12),spring+(deck-.08-spring)*sin(pi*k/12)**.8) for k in range(13)][::-1],
                   bow[::-1],.035,'Grès clair')
            for u in (c-half-.12,c+half+.12):
                f.flat([(u-.12,-1.4),(u+.12,-1.4),(u+.12,deck),(u-.12,deck)],0,'Grès des Vosges')
        f.bar(0,deck-.03,length,.09,.07,'Grès clair')
        for i in range(1,spans):
            # Cutwaters split the current in front of each pier.
            u = i*pitch-length/2
            bec = [f.at(u+s*.25,z,o) for z in (-1.4,spring+.14) for s,o in ((-1,0),(0,.42),(1,0))]
            b.add(bec+[f.at(u,deck-.16,0)],[(0,1,4,3),(1,2,5,4),(3,4,6),(4,5,6)],'Grès clair')
    for i in range(spans):
        c = (i+.5)*pitch-length/2
        bow = [(c-half*cos(pi*k/12),spring+(deck-.2-spring)*sin(pi*k/12)**.8) for k in range(13)]
        for (u,z),(v,w) in zip(bow,bow[1:]):
            b.face([(u,-width/2,z),(u,width/2,z),(v,width/2,w),(v,-width/2,w)],'Grès sombre')
    b.block(0,0,deck+.02,length+.3,width,.08,'Pavé')
    for s in (-1,1):
        b.block(0,s*(width/2-.03),deck+.09,length,.14,.1,'Grès clair')
        garde(b,[(-length/2,s*(width/2-.03)),(length/2,s*(width/2-.03))],deck+.14,.2)
    if flowers:
        n = round(length/.95)
        for i in range(n):
            u = length*((i+.5)/n-.5)
            fleurs.append((*rotate(x,d,a,u,-width/2-.05),deck+.33,.5,a))
    b.draw('Pont • '+name,x,d,0,a)


def tour(name,x,d,a,h,w,faite):
    """Fourteenth-century brick tower: slits, a row of openings under the eaves and a weathered hipped roof.

    faite is half the length of the ridge.
    """
    b,r = city_parts(),Random(name)
    b.block(0,0,h/2-.5,w,w,h+1.,'Brique des tours')
    frieze(b,0,0,[(-1.4,w+.24,w+.24),(.28,w+.14,w+.14),(.36,w+.01,w+.01)],'Grès patiné')
    n = round((h-1.3)/.21)
    for i in range(n):
        for s in (-1,1):
            for t in (-1,1):
                u,v = (.4,.23) if (i+(s*t>0))%2 else (.23,.4)
                u,v = u*r.uniform(.86,1.1),v*r.uniform(.86,1.1)
                b.block(s*(w/2-u/2+.02),t*(w/2-v/2+.02),.42+.21*(i+.5),u,v,.195,'Grès patiné')
    for k in range(4):
        f = Face(b,0,0,k*pi/2,w/2)
        for i in range(4):
            f.flat(round_head((i-1.5)*.22*w,h-.7,.092*w,.43,4),.014,'Embrasure')
        for j,z in enumerate((.37,.5,.63,.75)):
            for i in range(3+j%2):
                u,v = (i-1-.5*(j%2))*.2*w+r.uniform(-.04,.04),z*h+r.uniform(-.05,.05)
                f.flat([(u-.026,v),(u+.026,v),(u+.026,v+.2),(u-.026,v+.2)],.014,'Embrasure')
        for u,z in ((-.44,.2),(.4,.2)) if k%2 else ((.46,.17),(-.36,.27),(.3,.29)):
            fenetre(f,u,z*h,.2,.34,0.,r,0,'Grès des Vosges')
        if k%2 == 0:
            f.bar(-.42,0,.52,.84,.15,'Grès patiné')
            f.flat(round_head(-.42,0,.34,.68,4),.156,'Porte')
    # The slopes flatten towards the eaves.
    e,rise = w/2+.1,.6*w
    rows = (h-.03,e,e),(h+.24,.8*e,.8*e),(h+rise,faite,.03)
    frieze(b,0,0,[(h-.13,w+.02,w+.02),(h-.03,2*e,2*e)],'Colombage')
    frieze(b,0,0,[(z,2*u,2*v) for z,u,v in rows],'Tuile 5')
    for (z,u,v),(y,p,q) in zip(rows,rows[1:]):
        for s,t in ((1,1),(1,-1),(-1,1),(-1,-1)):
            b.tube((s*u,t*v,z+.01),(s*p,t*q,y+.01),.032,'Tuile 4',n=4)
    b.tube((-faite,0,h+rise),(faite,0,h+rise),.036,'Tuile 4',n=4)
    for k in range(4):
        # One small dormer on each slope.
        f = Face(b,0,0,k*pi/2,0)
        o,z = .62*e,h+.46
        f.raised([(-.13,z),(.13,z),(.13,z+.2),(0,z+.31),(-.13,z+.2)],o+.1,'Tuile 4',.2)
        f.flat([(-.08,z+.04),(.08,z+.04),(.08,z+.19),(-.08,z+.19)],o+.108,'Embrasure')
        for s in (-1,1):
            roof = (s*.18,z+.16,o+.15),(0,z+.34,o+.15),(0,z+.34,.1),(s*.18,z+.16,.1)
            b.face([f.at(*p) for p in roof][::s],'Tuile 5')
    b.vertical(.7*faite,0,h+rise,h+rise+.55,.011,'Ferronnerie',n=4)
    b.draw('Tour • '+name,x,d,0,a)


# --- Houses ------------------------------------------------------------------------------

def bloc(b,x,d,a,w,q,z0,z1,m,floor=False):
    vs = [(*rotate(x,d,a,s*w/2,t*q/2),z) for z in (z0,z1) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    b.add(vs,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]+[(3,2,1,0)]*floor,m)


def fenetre(f,u,z,w,h,out,r,detail,frame='Menuiserie',volets=None,arched=False,bord=1.25):
    """Casement with a cross of glazing bars. Every pane draws its own light. bord is the width of the frame."""
    shape = (lambda k:round_head(u,z+(1-k)*.3*h,k*w,h*(1+.6*(k-1)),4)) if arched else (
        lambda k:[(u-k*w/2,z-(k-1)*.4*w),(u+k*w/2,z-(k-1)*.4*w),(u+k*w/2,z+h+(k-1)*.4*w),(u-k*w/2,z+h+(k-1)*.4*w)])
    if detail > 1:
        f.raised(shape(bord),out+.09*w,frame,out)
    else:
        f.flat(shape(bord),out+.05*w,frame)
    out += .1*w if detail > 1 else .07*w
    f.flat(shape(.94),out,r.choice(vitres))
    if detail:
        t = .045*w
        out += .03*w
        f.flat([(u-t,z),(u+t,z),(u+t,z+h),(u-t,z+h)],out,frame)
        f.flat([(u-w/2,z+.62*h-t),(u+w/2,z+.62*h-t),(u+w/2,z+.62*h+t),(u-w/2,z+.62*h+t)],out+.002,frame)
    if volets:
        for s in (-1,1):
            c = u+s*w*.93
            f.flat([(c-.27*w,z-.04*h),(c+.27*w,z-.04*h),(c+.27*w,z+1.03*h),(c-.27*w,z+1.03*h)],out+.07*w,volets)


def pans_de_bois(f,z,h,w,bays,out,k,r,detail,wood,volets=None,boxes=0.):
    """One storey of posts, rails and braces with its windows.

    Timbers that cross lie a few millimetres apart. In one plane they would bake as black specks.
    """
    t = .072*k
    def bois(u,v,p,q,s,rang):
        if detail > 1:
            f.brace(u,v,p,q,s*t,out+.024*k+.0025*rang,wood,out)
        else:
            f.line(u,v,p,q,s*t,out+.012*k+.0025*rang,wood)
    pitch = w/bays
    wide = min(.46*pitch,.4*h)
    sill,head = z+.36*h,z+.86*h
    for y,s,rang in ((z+.5*t,1.25,1),(z+h-.5*t,1.,0),(sill-.09*h,.85,0)):
        bois(-w/2,y,w/2,y,s,rang)
    figure = r.randrange(3)
    for i in range(bays):
        c = (i+.5-bays/2)*pitch
        for s in (-1,1):
            bois(c+s*(wide/2+.75*t),z,c+s*(wide/2+.75*t),z+h,1.,2)
        if figure == 0:
            bois(c-wide/2,z+t,c+wide/2,sill-.1*h,.8,4)
            bois(c+wide/2,z+t,c-wide/2,sill-.1*h,.8,5)
        elif figure == 1:
            for s in (-1,1):
                bois(c+s*.05*wide,sill-.1*h,c+s*wide/2,z+t,.8,4+(s > 0))
        fenetre(f,c,sill,wide,head-sill,out,r,detail,volets=volets if pitch > 2.6*wide else None,bord=1.13)
        if r.random() < boxes:
            fleurs.append((*f.at(c,0,out+.05*k)[:2],sill-.03*k,wide*1.25,atan2(f.s,f.c)))
    for i in range(bays+1):
        u = min(w/2-t/2,max(t/2-w/2,(i-bays/2)*pitch))
        bois(u,z,u,z+h,1.1,3)
    room = (pitch-wide)/2-1.3*t
    if room > .8*t:
        for s in (-1,1):
            bois(s*(w/2-t),z+h*.92,s*(w/2-t-room),z+.5*h,.85,4)
            bois(s*(w/2-t),z+h*.08,s*(w/2-t-room),z+.5*h,.85,5)


def lucarnes(f,zr,slope,w,rows,k,r,detail,m,reach=0.):
    """Rows of small shed dormers. f passes through the ridge, zr is its height."""
    for j,(p,n) in enumerate(rows):
        s = (.33-.055*j)*k
        h = .3*k*(1-.16*j)
        z = zr-p*slope
        q = p-h/(slope-.42)
        for i in range(n):
            u = (w-.5*k)*((i+.5)/n-.5)
            f.flat([(u-s/2,z-.03*k),(u+s/2,z-.03*k),(u+s/2,z+h),(u-s/2,z+h)],p,'Colombage')
            for t,out,mat in ((.33,.02,r.choice(vitres)),(.03,.03,'Menuiserie'))[:1+(detail > 0)]:
                f.flat([(u-t*s,z+.07*k),(u+t*s,z+.07*k),(u+t*s,z+.84*h),(u-t*s,z+.84*h)],p+out*k,mat)
            e = .66*s
            f.b.face([f.at(u-e,z+h-.03*k,p+.07*k),f.at(u+e,z+h-.03*k,p+.07*k),
                      f.at(u+e,zr-q*slope+.02*k,q),f.at(u-e,zr-q*slope+.02*k,q)],m)
            f.b.face([f.at(u-e,z+h-.075*k,p+.07*k),f.at(u+e,z+h-.075*k,p+.07*k),
                      f.at(u+e,z+h-.03*k,p+.07*k),f.at(u-e,z+h-.03*k,p+.07*k)],m)
            for o in (-1,1):
                cheek = [f.at(u+o*s/2,z,p),f.at(u+o*s/2,zr-q*slope,q),f.at(u+o*s/2,z+h,p)]
                f.b.face(cheek if o > 0 else cheek[::-1],'Colombage')


def toit(b,x,d,z,a,w,span,k,slope,m,*,croupe=0.,over=.1,gable=None,wood=None,detail=1,r=None):
    """Steep tiled roof with a kick at the eaves. The ridge runs along the front. Returns its height."""
    eave,knee = span+.14*k,.72*span
    zr = z+.894*span*slope+.02*k
    zk,ze = zr-knee*slope,zr-knee*slope-(eave-knee)*.62*slope
    cut = croupe*span*slope
    zh,vh,o,back = zr-cut,cut/slope,w/2+over*k,.62*cut/slope
    for s in (1,-1):
        def at(u,v,h):
            return *rotate(x,d,a,s*u,s*v),h
        b.face([at(-o,-eave,ze),at(o,-eave,ze),at(o,-knee,zk),at(-o,-knee,zk)],m)
        b.face([at(-o,-eave,ze-.05*k),at(o,-eave,ze-.05*k),at(o,-eave,ze),at(-o,-eave,ze)],m)
        ridge = [at(o,-vh,zh),at(o-back,0,zr),at(back-o,0,zr),at(-o,-vh,zh)] if croupe else [at(o,0,zr),at(-o,0,zr)]
        b.face([at(-o,-knee,zk),at(o,-knee,zk)]+ridge,m)
        if croupe:
            b.face([at(o,-vh,zh),at(o,vh,zh),at(o-back,0,zr)],m)
        f = Face(b,x,d,a+s*pi/2,w/2)
        top = [(vh,zh-.05*k),(-vh,zh-.05*k)] if croupe else [(0,zr-.05*k)]
        if gable:
            f.flat([(-span,z),(span,z)]+top,0,gable)
        # Barge boards close the edge of the tiles.
        edge = [(-eave,ze),(-knee,zk)]+([(-vh,zh),(vh,zh)] if croupe else [(0,zr)])+[(knee,zk),(eave,ze)]
        for (p,q),(u,v) in zip(edge,edge[1:]):
            b.face([f.at(p,q-.09*k,over*k),f.at(u,v-.09*k,over*k),f.at(u,v,over*k),f.at(p,q,over*k)],wood or m)
        if gable and wood and f.c > -.3:
            rise = zr-z
            for t in (.03,.36,.68):
                e = span*(1-t)*.97 if t > .1 else span
                if not croupe or z+t*rise < zh-.1*k:
                    f.line(-e,z+t*rise+.035*k,e,z+t*rise+.035*k,.07*k,.012*k,wood)
            for u in (-.42,0,.42):
                u *= span
                f.line(u,z,u,z+.36*rise,.07*k,.012*k+.0025,wood)
            for e in (-1,1):
                f.line(e*.8*span,z+.04*rise,e*.45*span,z+.36*rise,.07*k,.012*k+.005,wood)
            for u,t,g in ((-.21,.09,.2),(.21,.09,.2),(0,.44,.17)):
                fenetre(f,u*span,z+t*rise,g*k,.3*k,.012*k,r,min(1,detail))
    return zr


def maison(b,x,d,a,w,q,k,r,*,floors=3,wall='Crépi blanc',wood='Colombage',tiles='Tuile 0',base='Crépi crème',
           bays=3,slope=1.32,croupe=0.,rows=2,detail=2,volets=None,boxes=0.,loft=False,z=0.,sides=True,storey=.66):
    """Alsatian town house. The front looks along (sin a, -cos a), k is the scale at this depth."""
    h = storey*k
    lean = .045*k if wood else 0.
    side = max(1,round(q/(.78*k)))
    for i in range(floors):
        deep = q+2*lean*i
        m = base if i == 0 else wall
        bloc(b,x,d,a,w,deep,z+i*h-(.3 if i==0 else 0),z+(i+1)*h,m,floor=i>0 and lean>0)
        for g in range(4):
            f = Face(b,x,d,a+g*pi/2,(w if g%2 else deep)/2)
            if f.c < -.12 or g%2 and not sides:
                continue
            wide,n = (deep,side) if g%2 else (w,bays)
            if wood and i:
                if loft and i == floors-1:
                    # Open gallery under the eaves, where the tanners hung their hides.
                    u,low,high = wide/2-.05*k,z+(i+.3)*h,z+(i+.94)*h
                    f.flat([(-u,low),(u,low),(u,high),(-u,high)],.01*k,'Embrasure')
                    for j in range(3*n+1):
                        f.bar(wide*(j/(3*n)-.5)*.97,z+i*h,.06*k,h,.035*k,wood)
                    for y in (.02,.27,.92):
                        f.bar(0,z+(i+y)*h,wide,.07*h,.04*k,wood)
                else:
                    pans_de_bois(f,z+i*h,h,wide,n,0.,k,r,detail,wood,volets,boxes if not g%2 else boxes*.4)
                continue
            f.bar(0,z+(i+1)*h-.05*k,wide,.05*k,.025*k,'Grès clair')
            door = r.randrange(n) if i == 0 and not g%2 else -1
            for j in range(n):
                u = (j+.5-n/2)*wide/n
                if j == door:
                    f.flat(round_head(u,z,.36*k,.56*k,4),.012*k,'Grès clair')
                    f.flat(round_head(u,z,.27*k,.5*k,4),.02*k,'Porte')
                else:
                    fenetre(f,u,z+(i+.3)*h,min(.25*k,.42*wide/n),.5*h,0.,r,detail,
                            'Grès clair' if i == 0 or not wood else 'Menuiserie',volets,arched=i==0 and wood is not None)
                    if i and r.random() < boxes:
                        fleurs.append((*f.at(u,0,.05*k)[:2],z+(i+.27)*h,.34*k,atan2(f.s,f.c)))
    top = z+floors*h
    span = q/2+lean*(floors-1)
    zr = toit(b,x,d,top,a,w,span,k,slope,tiles,croupe=croupe,over=.1 if sides else .03,gable=wall,wood=wood,
              detail=detail,r=r)
    fit = max(1,round((w-.2*k)/((.62 if w < 4*k else 1.15)*k)))
    plan = [((.7-.21*j)*span,max(1,fit-j)) for j in range(rows)]
    for g in (0,1):
        f = Face(b,x,d,a+g*pi,0)
        if f.c > -.25:
            lucarnes(f,zr,slope,w,plan,k,r,detail,tiles)
    for s in (-1,1):
        if r.random() < .6:
            u,v = s*w*r.uniform(.2,.38),span*r.uniform(-.3,.3)
            c,y = rotate(x,d,a,u,v),zr-abs(v)*slope
            b.block(*c,y+.1*k,.17*k,.17*k,.52*k,r.choice(('Brique','Crépi crème','Grès des Vosges')))
            b.block(*c,y+.38*k,.22*k,.22*k,.05*k,'Grès clair')
    return zr


def galerie(f,z,w,k,boxes=True):
    """Wooden balcony along a front, with turned balusters and geraniums."""
    out,h = .3*k,.27*k
    f.bar(0,z-.05*k,w,.06*k,out,'Colombage roux')
    for y,t in ((z+h,.035),(z+.03*k,.03)):
        f.bar(0,y,w,t*k,out,'Colombage roux',out-.035*k)
    n = round(w/(.1*k))
    for i in range(n+1):
        f.bar(w*(i/n-.5),z,.022*k,h,out-.005,'Colombage roux',out-.03*k)
    m = max(2,round(w/(.8*k)))
    for i in range(m+1):
        f.bar(w*(i/m-.5)*.985,z-.05*k,.05*k,.72*k,out+.004,'Colombage',out-.05*k)
    if boxes:
        for i in range(m):
            fleurs.append((*f.at(w*((i+.5)/m-.5),0,out+.04*k)[:2],z+.86*h,.86*w/m,atan2(f.s,f.c)))


# --- Cathedral, in metres from the middle of the west front ------------------------------

def west_front(b):
    f = Face(b)
    b.block(0,8.5,33,47.6,17,66,'Grès rose')
    f.bar(0,0,51.4,1.8,4.4,'Grès sombre')
    bays = (-16.45,11.6),(0.,14.4),(16.45,11.6)
    side = Face(b,23.8,8.5,pi/2)
    for x in (-23.9,-8.9,8.9,23.9):
        for z,h,w,out in ((1.8,19.4,3.4,4.),(21.2,21.6,3.1,3.),(42.8,22.4,2.7,2.)):
            f.bar(x,z,w,h,out,'Grès rose')
            for s in (-1,1):
                f.bar(x+s*(w/2-.3),z,.45,h-1.,out+.3,'Dentelle',out)
            fiale(b,x,-out+.5,z+h-1.6,1.5,8.4 if z < 40 else 6.4)
            f.raised(ogive(x,z+h*.38,w*.62,h*.34,n=2),out+.12,'Embrasure',out)
            f.bar(x,z+h*.4,.8,h*.2,out+.55,'Dentelle',out)
    for z,h,out in ((19.9,1.2,1.7),(42.3,.8,1.9),(46.4,.7,1.9),(64.6,1.4,2.6)):
        f.bar(0,z,50.4,h,out,'Dentelle')
        side.bar(0,z,17,h,out,'Dentelle')
    for x,w in bays:
        # Portal: four receding orders below an openwork gable.
        k = 1.25 if x==0 else 1.
        for i in range(4):
            q = k*(8.6-1.25*i)
            a = ogive(x,1.8,q,k*(12.6-.9*i))
            c = ogive(x,1.8,q-1.*k,k*(12.6-.9*i)-.95*k)
            f.ring(a[1:]+a[:1],c[1:]+c[:1],2.6-.6*i,'Dentelle' if i%2 else 'Grès rose')
        f.flat(ogive(x,1.8,4.1*k,9.*k),.3,'Embrasure')
        f.flat([(x-1.9*k,1.8),(x+1.9*k,1.8),(x+1.9*k,6.8*k),(x-1.9*k,6.8*k)],.4,'Porte')
        f.bar(x,1.8,.5,5.2*k,.7,'Dentelle')
        f.bar(x,6.8*k,4.*k,.5,.6,'Dentelle')
        wimperg(f,x,12.2*k,9.8*k,11.6*k,2.6,back=1.9)
        for s in (-1,1):
            fiale(b,x+s*5.2*k,-2.2,9.*k,1.1,11.*k)
        # Gallery of small arches below each stage.
        n = round(w/1.25)
        for z in (21.2,43.1):
            for i in range(n):
                f.flat(ogive(x+w*((i+.5)/n-.5),z,.78*w/n,2.6,n=2),.5,'Embrasure')
            for i in range(n+1):
                f.bar(x+w*(i/n-.5),z,.24,3.1,1.1,'Dentelle',.4)
    # The rose in its square of open stonework.
    z,r = 33.4,6.9
    f.bar(0,25.6,15.2,16.2,.25,'Embrasure')
    circle = [(cos(i*pi/16),sin(i*pi/16)) for i in range(33)]
    f.flat([(r*u,z+r*v) for u,v in circle[:-1]],.5,'Rosace')
    for p,q,out in (8.1,7.2,1.7),(7.3,6.5,1.2),(3.1,2.6,.95),(1.2,.6,1.):
        f.ring([(p*u,z+p*v) for u,v in circle],[(q*u,z+q*v) for u,v in circle],out,
               'Grès rose' if p == 7.3 else 'Dentelle',.4)
    for i in range(16):
        a = i*pi/8
        f.brace(1.1*cos(a),z+1.1*sin(a),5.3*cos(a),z+5.3*sin(a),.24,.9,'Dentelle',.5)
        a += pi/16
        eye = [(5.65*cos(a)+.95*u,z+5.65*sin(a)+.95*v) for u,v in circle[::4]]
        f.ring(eye,[(5.65*cos(a)+.6*u,z+5.65*sin(a)+.6*v) for u,v in circle[::4]],.9,'Dentelle',.5)
    for s in (-1,1):
        for t in (-1,1):
            eye = [(s*6.4+1.25*u,z+t*6.6+1.25*v) for u,v in circle[::4]]
            f.ring(eye,[(s*6.4+.7*u,z+t*6.6+.7*v) for u,v in circle[::4]],1.2,'Dentelle',.2)
        f.bar(s*7.45,25.2,.5,17.,1.5,'Dentelle')
    # Tall windows in both towers, bell openings and the belfry between them.
    for x in (-16.45,16.45):
        lancet(f,x,25.2,6.2,15.6,'Vitrail',.2)
        wimperg(f,x,36.6,8.4,9.4,1.9,back=1.5)
        for s in (-1,1):
            lancet(f,x+s*2.75,48.4,3.5,14.6,'Abat-son',.2)
    for u in (-4.6,0,4.6):
        lancet(f,u,49.6,3.1,12.6,'Abat-son',.2)
    side.bar(0,1.8,15.4,1.,.6,'Grès sombre')
    lancet(side,.4,24.6,6.4,16.4,'Vitrail',.1)
    lancet(side,.4,5.,5.6,12.4,'Vitrail',.1)
    for s in (-1,1):
        lancet(side,.4+s*2.7,48.4,3.4,14.6,'Abat-son',.1)
        for z,h,w,out in ((1.8,19.4,3.2,3.4),(21.2,21.6,2.9,2.5),(42.8,22.4,2.5,1.6)):
            side.bar(s*7.1,z,w,h,out,'Grès rose')
            fiale(b,23.8+out-.6,8.5+s*7.1,z+h-1.4,1.3,7.2)
    # The harp: free-standing shafts in front of every storey.
    for x,w in bays:
        for z,h in ((24.4,17.2),(47.2,16.6)):
            if x==0 and z < 40:
                continue
            for i in range(-4,5):
                if abs(i) in (0,2) and z < 40:
                    continue
                u = x+i*w/9.4
                f.bar(u,z,.26,h,1.85,'Dentelle',1.55)
                f.raised([(u-.62,z+h),(u+.62,z+h),(u,z+h+1.7)],1.95,'Dentelle',1.45)
    for i in range(-3,4):
        side.bar(i*2.05,24.4,.26,17.2,1.5,'Dentelle',1.2)
        side.bar(i*2.05,47.2,.26,16.6,1.5,'Dentelle',1.2)
    # Parapet, corner pinnacles and the watchmen's lodge on the platform.
    for g,length in ((f,51.),(side,18.5)):
        n = round(length/1.7)
        for i in range(n+1):
            g.bar(length*(i/n-.5),66,.3,1.5,2.4,'Dentelle',2.1)
        g.bar(0,67.4,length,.35,2.5,'Dentelle',2.)
    b.block(0,8.3,66.15,50,19,.4,'Dalle')
    for x,y in ((24.6,-1.),(24.6,17.4),(8.4,-1.6)):
        fiale(b,x,y,66,1.3,5.2)
    b.block(14.2,9.4,69.2,9.4,6.6,5.8,'Grès rose')
    frieze(b,14.2,9.4,[(72.1,10.6,7.8),(75.2,5.4,.4)],'Tuile 2')
    lodge = Face(b,14.2,6.1)
    for i in (-1,0,1):
        lodge.flat([(i*2.8-.6,68.2),(i*2.8+.6,68.2),(i*2.8+.6,70.8),(i*2.8-.6,70.8)],.05,'honey')


def haute_tour(b,x,y):
    """The open octagon, its four stair turrets and the stepped spire above."""
    k = 6.75
    for i in range(8):
        a = (i+.5)*pi/4
        u,v = x+k*cos(a),y+k*sin(a)
        b.vertical(u,v,66,99.4,1.12,'Grès rose',.86,6)
        b.vertical(x+(k+.9)*cos(a),y+(k+.9)*sin(a),66,97.6,.34,'Dentelle',.26,4)
        fiale(b,x+(k+.5)*cos(a),y+(k+.5)*sin(a),98.6,1.15,8.2)
        f = Face(b,x,y,i*pi/4+pi/2,k*cos(pi/8))
        for z,h,top in ((67.6,17.6,86.6),(88.,8.8,98.8)):
            w = 3.7
            arch_line = ogive(0,z,w,h)[2:]
            mid = len(arch_line)//2
            e = w/2+.5
            f.raised([(e,arch_line[0][1]),(e,top),(0,top)]+arch_line[mid::-1],.4,'Grès rose',-.5,True)
            f.raised([(0,top),(-e,top),(-e,arch_line[-1][1])]+arch_line[:mid-1:-1],.4,'Grès rose',-.5,True)
            f.raised([(-.17,z),(.17,z),(.17,z+h*.93),(-.17,z+h*.93)],.2,'Dentelle',-.2,True)
            f.raised([(-w/2,z+h*.5),(w/2,z+h*.5),(w/2,z+h*.54),(-w/2,z+h*.54)],.3,'Dentelle',-.3,True)
        f.raised([(-2.6,88.),(2.6,88.),(2.6,89.5),(-2.6,89.5)],.7,'Dentelle',.3,True)
        wimperg(f,0,95.6,4.4,6.4,.7,back=.2)
    for z,r,h in ((65.9,8.3,1.),(86.6,7.9,1.1),(98.8,7.8,1.)):
        lathe(b,x,y,[(z,r-.4),(z+.3*h,r),(z+h,r)],'Dentelle',8,pi/8)
    for i in range(4):
        a = pi/4+i*pi/2
        u,v = x+9.*cos(a),y+9.*sin(a)
        b.vertical(u,v,65.,97.5,.75,'Grès rose',.6,6)
        for j in range(6):
            t = j*pi/3
            b.vertical(u+1.55*cos(t),v+1.55*sin(t),66,96.4,.25,'Dentelle',.2,4)
        for j in range(12):
            t = 2.5*j
            z = 67+j*2.5
            lathe(b,u,v,[(z,1.75),(z+.42,1.75)],'Dentelle' if j%3 else 'Grès rose',6)
            b.tube((u,v,z+1.),(u+1.6*cos(t),v+1.6*sin(t),z+1.7),.3,'Grès rose',n=4)
        lathe(b,u,v,[(96.4,2.1),(97.3,2.1),(98.6,1.2),(105.4,.08)],'Dentelle',6)
        b.tube((u,v,87.),(x+7.*cos(a),y+7.*sin(a),87.),.6,'Dentelle',n=4)
    # Small turrets climb the eight ribs, set back tier by tier.
    def ring_at(j):
        return 99.8+4.1*j,6.35*(1-j/8.1)
    for j in range(7):
        (z,r),(top,q) = ring_at(j),ring_at(j+1)
        w = .72-.045*j
        for i in range(8):
            a,c = (i+.5)*pi/4,(i+1.5)*pi/4
            u,v = x+r*cos(a),y+r*sin(a)
            b.vertical(u,v,z-.5,z+4.3,w,'Grès rose',.82*w,6)
            b.vertical(u,v,z+4.3,z+4.75,1.3*w,'Dentelle',1.3*w,6)
            b.vertical(u,v,z+4.75,z+7.,.95*w,'Dentelle',.05,6)
            b.tube((u,v,z),(x+r*cos(c),y+r*sin(c),z),.3,'Dentelle',n=4)
            m,e = (a+c)/2,cos(pi/8)
            b.tube((x+r*e*cos(m),y+r*e*sin(m),z),(x+q*e*cos(m),y+q*e*sin(m),top),.2,'Dentelle',n=4)
            b.tube((u,v,z+2.2),(x+(r+q)/2*e*cos(m),y+(r+q)/2*e*sin(m),z+2.2),.14,'Dentelle',n=4)
    b.vertical(x,y,120.,134.,.62,'Grès rose',.5,6)
    lathe(b,x,y,[(127.8,1.),(128.3,1.75),(129.2,1.75),(129.4,1.2),(132.6,1.1),(133.,1.7),(133.8,1.6),
                 (134.4,.75),(137.6,.42),(138.2,.85),(138.8,.5),(141.,.12)],'Dentelle',8,pi/8)
    b.vertical(x,y,140.6,143.2,.2,'Or',.12,5)
    for a in (0,pi/2):
        b.tube((x-1.05*cos(a),y-1.05*sin(a),139.6),(x+1.05*cos(a),y+1.05*sin(a),139.6),.26,'Dentelle',n=4)


def nave(b):
    """Seven bays under a steep copper roof, the crossing tower and the southern transept."""
    b.block(0,48,16.5,17,62,33,'Grès rose')
    b.block(0,47.4,6.8,35.4,61,13.6,'Grès rose')
    copper = 'Cuivre'
    for s in (-1,1):
        b.face([(s*18.3,17,13.6),(s*18.3,78,13.6),(s*8.4,78,18.6),(s*8.4,17,18.6)][::s],copper)
    b.add([(-9.6,17,33),(9.6,17,33),(9.6,82,33),(-9.6,82,33),(0,17,50),(0,82,50)],
          [(0,3,5,4),(4,1,2,5),(0,4,1)],copper)
    b.tube((0,17,50.1),(0,80,50.1),.45,'zinc',n=5)
    clear = Face(b,8.5,17,pi/2)
    aisle = Face(b,17.7,17,pi/2)
    for g,z in ((clear,32.4),(aisle,13.)):
        g.bar(30.5,z,61,.9,.8,'Dentelle')
        for i in range(44):
            g.bar(.7+i*1.4,z+.9,.24,1.1,.7,'Dentelle',.45)
        g.bar(30.5,z+1.9,61,.3,.8,'Dentelle',.35)
    for i in range(8):
        u = i*8.7
        if i < 7:
            lancet(clear,u+4.35,20.2,6.3,11.6,'Vitrail',.05,3)
            lancet(aisle,u+4.35,3.,6.,9.6,'Vitrail',.05,3)
        clear.bar(u,17,1.3,16.,.9,'Grès rose')
        aisle.bar(u,0,1.9,17.6,2.9,'Grès rose')
        y = 17+u
        fiale(b,19.4,y,17.6,1.9,11.4)
        # Two flying arches to each pier.
        for z,q in ((18.6,24.6),(23.4,29.6)):
            path = [(18.8-10.*t,z+(q-z)*(1-(1-t)**2)) for t in (0,.25,.5,.75,1.)]
            for (p,h),(r,k) in zip(path,path[1:]):
                b.add([(e,y+o,c) for o in (-.45,.45) for e,c in ((p,h),(p,h+1.),(r,k+1.),(r,k))],
                      [(0,1,2,3),(7,6,5,4),(1,5,6,2),(0,3,7,4)],'Dentelle')
        for j in range(1,3):
            if i < 7:
                e = 9.6*(1-j*.3)
                h = 33+17*j*.3
                b.block(e+.4,y+4.35,h+.7,1.6,1.3,1.6,copper)
                e += 1.22
                b.face([(e,y+3.8,h+.1),(e,y+4.9,h+.1),(e,y+4.9,h+1.2),(e,y+3.8,h+1.2)],'smoke')
    for i in range(1,21):
        y = 17+i*3.05
        b.tube((0,y,50.05),(9.62,y,33.02),.13,'Cuivre clair',n=4)
    # Chapelle Sainte-Catherine beside the transept.
    b.block(23.4,69,8.,11.4,16.6,16,'Grès rose')
    b.add([(17.6,60.6,16),(29.2,60.6,16),(29.2,77.4,16),(17.6,77.4,16),(17.6,64,21),(17.6,74,21)],
          [(0,1,4),(1,2,5,4),(2,3,5)],copper)
    chapel = Face(b,29.1,69,pi/2)
    for s in (-1,1):
        lancet(chapel,s*4.,2.4,4.6,11.2,'Vitrail',.05)
        fiale(b,29.6,69+s*8.,14.,1.4,6.6)
    b.block(0,86,13.5,60,17,27,'Grès rose')
    b.add([(-30.6,77,27),(30.6,77,27),(30.6,95,27),(-30.6,95,27),(-30.6,86,39.5),(30.6,86,39.5)],
          [(0,1,5,4),(2,3,4,5)],copper)
    b.add([(30.,77.5,27),(30.,94.5,27),(30.,86,39)],[(0,1,2)],'Grès rose')
    south = Face(b,30.,86,pi/2)
    for s in (-1,1):
        lancet(south,s*3.9,2.,3.8,7.4,'Porte',.05,1,head=round_head)
        lancet(south,s*3.9,11.4,3.,7.2,'Vitrail',.05,1,head=round_head)
        eye = [(s*3.9+2.7*cos(i*pi/8),22.6+2.7*sin(i*pi/8)) for i in range(17)]
        south.flat(eye[:-1],.1,'Rosace')
        south.ring([(s*3.9+3.3*cos(i*pi/8),22.6+3.3*sin(i*pi/8)) for i in range(17)],eye,.8,'Dentelle')
        for i in range(8):
            a = i*pi/4
            south.brace(s*3.9,22.6,s*3.9+2.7*cos(a),22.6+2.7*sin(a),.26,.4,'Dentelle')
        b.block(29.6,86+s*8.6,16.5,2.6,2.6,33,'Grès rose')
        fiale(b,29.6,86+s*8.6,32,2.2,8.4)
    south.bar(0,9.8,17,.8,.8,'Dentelle')
    south.bar(0,26.4,18,.9,.9,'Dentelle')
    # Crossing tower of the 1870s: arcaded octagon and a steep copper roof.
    lathe(b,0,86,[(30,9.4),(45.6,9.4),(45.8,10.1),(46.8,10.1)],'Grès rose',8,pi/8)
    for i in range(8):
        f = Face(b,0,86,i*pi/4+pi/2,9.4*cos(pi/8))
        for u in (-2.2,0,2.2):
            lancet(f,u,38.4,1.7,5.6,'Embrasure',.02,1,.2,round_head)
        f.bar(0,36.6,7.2,.8,.7,'Dentelle')
        f.raised([(-3.6,46.8),(3.6,46.8),(0,52.)],.35,'Grès rose',-1.4)
        f.flat(ogive(0,47.4,1.5,2.8,n=2),.4,'Embrasure')
        a = (i+.5)*pi/4
        fiale(b,9.6*cos(a),86+9.6*sin(a),45.6,1.2,6.6)
        b.tube((9.7*cos(a),86+9.7*sin(a),46.9),(0,86,62.2),.24,'Cuivre clair',n=4)
    lathe(b,0,86,[(46.8,9.8),(47.2,9.7),(62.,.35)],copper,8,pi/8)
    b.vertical(0,86,61.6,66.4,.3,'Or',.08,5)
    # Choir and the pair of stair turrets.
    b.block(0,101,12.5,20,14,25,'Grès rose')
    b.add([(-10.6,94,25),(10.6,94,25),(10.6,108.4,25),(-10.6,108.4,25),(0,94,36),(0,108.4,36)],
          [(0,3,5,4),(4,1,2,5),(2,3,5)],copper)
    for s in (-1,1):
        b.vertical(s*12.6,97,0,33,2.6,'Grès rose',2.5,10)
        b.vertical(s*12.6,97,32.6,33.6,3.1,'Dentelle',3.1,10)
        b.vertical(s*12.6,97,33.6,42.4,2.9,copper,.1,10)


def cathedrale():
    parts = [city_parts() for _ in range(3)]
    west_front(parts[0])
    haute_tour(parts[1],-16.45,8.5)
    nave(parts[2])
    for b,label in zip(parts,('Façade','Flèche','Nef et croisée')):
        b.draw('Cathédrale • '+label,*dom,0,dom_turn).scale = (dom_scale,)*3


# --- Trees, boats, people and lamps ------------------------------------------------------

habits = 'c8503c','f0e6d2','3f6d8f','d9a23c','6f8f5a','8d6b94','2f3a4a','e3a08c'
feuillage,troncs = {},city_parts()
verts = dict(platane=(1,2,3,4),peuplier=(0,1,2,2),tilleul=(0,1,2,3),saule=(2,3,4,5),marronnier=(0,1,1,2))


def houppe(c,p,w,r,tones,n,size=.13):
    """A dark heart of foliage under a skin of loose leaves."""
    rows = []
    for i,(z,k) in enumerate(((-.78,.44),(-.24,.84),(.42,.78),(.84,.34))):
        ring = [2*pi*(j+.31*i)/6 for j in range(6)]
        rows.append([p+Vector((cos(t)*(q:=w*k*r.uniform(.86,1.08)),sin(t)*q,.86*w*z)) for t in ring])
    rings(c,rows,f'Feuille {tones[0]}')
    for j in range(n):
        t,z = 2.4*j+r.uniform(-.4,.4),r.uniform(-.8,1.)
        q = sqrt(1-z*z)
        ray = Vector((q*cos(t),q*sin(t),z))
        at = p+Vector((ray.x,ray.y,.86*z))*w*r.uniform(.82,1.14)
        u = ray.orthogonal().normalized()
        v,s = ray.cross(u),r.uniform(0,2*pi)
        long = (u*cos(s)+v*sin(s))*w*size*r.uniform(1.2,1.9)
        flat = (v*cos(s)-u*sin(s)+ray*r.uniform(-.8,.8))*w*size
        tone = tones[r.choice((1,2,2,3,3) if z > .1 else (0,1,1,2))]
        c.face([at-long,at-flat,at+long,at+flat],f'Feuille {tone}')


def arbre(x,d,h,kind='platane',n=11,leaves=60,z=0.,group='Plane trees',size=.14):
    c = feuillage.setdefault(group,city_parts())
    r = Random(round(x*317)+round(d*1291))
    span = TreeSpan(x,d,z,c)
    foot,fork = Vector((x,d,z-.05)),Vector((x+.03*h,d,z+.36*h))
    troncs.tube(foot,fork,.034*h,'Écorce',.02*h,n=6)
    for i in range(n):
        a,t = 2.4*i+r.uniform(-.2,.2),i/max(1,n-1)
        out = h*.25*sqrt(max(0.,1-(1.7*t-.62)**2))*r.uniform(.8,1.12) if t < .93 else 0.
        p = Vector((x+out*cos(a),d+out*sin(a),z+h*(.47+.4*t)))
        if i < 7:
            troncs.tube(fork,p,.013*h,'Écorce',.004*h,n=3)
        houppe(c,p,h*r.uniform(.14,.19),r,verts[kind],leaves,size)
    span.finish()


def peuplier(x,d,h,z=0.):
    """Lombardy poplar, a slim column of foliage."""
    c = feuillage.setdefault('Linden canopy • Peupliers',city_parts())
    r = Random(round(x*173)+round(d*59))
    span = TreeSpan(x,d,z,c)
    troncs.tube((x,d,z-.05),(x,d,z+.8*h),.02*h,'Écorce',.006*h,n=6)
    for i in range(12):
        t,a = i/11,2.4*i
        p = Vector((x+.018*h*cos(a),d+.018*h*sin(a),z+h*(.13+.81*t)))
        houppe(c,p,h*(.05+.045*sin(pi*(.16+.72*t)))*r.uniform(.92,1.08),r,verts['peuplier'],44,.2)
    span.finish()


def saule(x,d,h,z=0.):
    """Weeping willow whose shoots nearly touch the water."""
    c = feuillage.setdefault('Linden canopy • Saules',city_parts())
    r = Random(round(x*211)+round(d*97))
    span = TreeSpan(x,d,z,c)
    fork = Vector((x+.04*h,d,z+.42*h))
    troncs.tube((x,d,z-.05),fork,.045*h,'Écorce',.026*h,n=6)
    for i in range(13):
        a = 2.4*i+r.uniform(-.2,.2)
        out = h*(.3 if i < 8 else .15)*r.uniform(.75,1.1)
        p = Vector((x+out*cos(a),d+out*sin(a),z+h*(.66+.024*i)))
        troncs.tube(fork,p,.013*h,'Écorce',.004*h,n=3)
        houppe(c,p,h*r.uniform(.11,.15),r,verts['saule'],26,.18)
        for j in range(11):
            b = a+r.uniform(-1.5,1.5)
            top = p+Vector((cos(b),sin(b),0))*h*r.uniform(.05,.15)
            low = max(z-.1,top.z-h*r.uniform(.34,.62))
            side = Vector((-sin(b),cos(b),0))*h*.017
            def shoot(t):
                return top+Vector((cos(b),sin(b),0))*.05*h*sin(2.4*t)+Vector((0,0,(low-top.z)*t))
            for k in range(5):
                q,s = shoot(k/5),shoot((k+1.35)/5)
                m = f'Feuille {r.choice((2,3,3,4,5))}'
                c.face([q-side,s-side*.35,s+side*.35,q+side],m)
                c.face([q+side*1.6+Vector((0,0,.03*h)),s*.5+q*.5,s+side*2.1,q*.5+s*.5+side*2.5],m)
    span.finish()


def foule(name,seed,groups,scale=.385):
    """People in groups (x, d, z, number)."""
    strollers(name,seed,groups,habits,scale)


lanternes = city_parts()


def reverbere(x,d,z=0.,h=.95,power=0.):
    """Cast-iron street lamp. All of them share one mesh, and only some carry a real light."""
    b = lanternes
    lathe(b,x,d,[(z,.05*h),(z+.1*h,.034*h),(z+.2*h,.018*h),(z+.78*h,.013*h),(z+.8*h,.045*h)],'Ferronnerie',6)
    lathe(b,x,d,[(z+.8*h,.042*h),(z+.92*h,.068*h)],'opal',6)
    lathe(b,x,d,[(z+.92*h,.08*h),(z+.97*h,.035*h),(z+h,.008*h)],'Ferronnerie',6)
    if power:
        lamp('Réverbère',xyz(x,d,z+.86*h),power,.1*h,'ffc27c')


def lueur(name,p,q,power,size,tint='ffc17c'):
    """Floodlight from p towards q, camera-local."""
    ob = lamp(name,xyz(*p),power,size,tint,xyz(*q))
    for frame,phase in moments:
        key(ob.data,'energy',power*veille[phase],frame)


def ecume(b,x,y,a,l,w,z,t=0.):
    """A sliver of foam, 2l long and 2w wide, lying along the direction a. It thins out as t goes to 1."""
    c,s = cos(a),sin(a)
    b.face([(x-l*c,y-l*s,z),(x+w*s,y-w*c,z),(x+l*c,y+l*s,z),(x-w*s,y+w*c,z)],ecumes[min(2,int(3*t))])


def bateau(x,d,a,l=5.8):
    """Flat glass-roofed excursion boat with its passengers."""
    b,r = city_parts(),Random(5)
    w = .2*l
    plan = [(-.5,-.36),(-.47,-.5),(.3,-.5),(.44,-.3),(.5,0),(.44,.3),(.3,.5),(-.47,.5),(-.5,.36)]
    def hull(z0,z1,s0,s1,m):
        rings(b,[[(u*l*s,v*w*s,z) for u,v in plan] for z,s in ((z0,s0),(z1,s1))],m)
    hull(-.12,.1,.95,.985,'Coque bleue')
    hull(.1,.24,.985,1.,'Coque blanche')
    hull(.24,.27,1.012,1.012,'Coque bleue')
    for v in (-1,1):
        b.block(-.03*l,v*.44*w,.4,.78*l,.012,.24,'Salon')
        b.face([(p*l,v*q*w,z) for p,q,z in ((-.42,.44,.52),(.36,.44,.52),(.36,.3,.66),(-.42,.3,.66))][::-v],'Salon')
        for i in range(12):
            u = (-.42+.071*i)*l
            b.tube((u,v*.445*w,.27),(u,v*.445*w,.53),.011,'Coque blanche',n=4)
            b.tube((u,v*.445*w,.53),(u,v*.3*w,.67),.011,'Coque blanche',n=4)
        for i in range(17):
            if r.random() < .8:
                u = (-.4+.045*i)*l
                b.vertical(u,v*.24*w,.24,.4,.055,r.choice(habits[:6]),.07,n=5)
                b.vertical(u,v*.24*w,.4,.5,.036,r.choice(('ebad87','c1845a','a36643')),.03,n=5)
    b.block(-.03*l,0,.675,.79*l,.62*w,.02,'Coque blanche')
    for i in range(6):
        b.block((-.36+.13*i)*l,0,.69,.08*l,.4*w,.012,'cool')
    b.block(-.45*l,0,.44,.05*l,.7*w,.4,'Coque blanche')
    b.vertical(-.485*l,0,.27,.95,.012,'Ferronnerie',n=4)
    b.block(-.52*l,0,.84,.05*l,.008,.15,'Géranium rouge')
    b.block(.47*l,0,.3,.03,.05,.04,'honey')
    b.block(-.03*l,-.505*w,.17,.5*l,.012,.05,'Géranium rouge')
    for v in (-.12,.12):
        b.block(-.03*l,v*w,.655,.72*l,.03,.012,'honey')
    b.draw('Bateau • Petite France',x,d,niveau+.02,a)
    for u in (-1.4,.9):
        lamp('Bateau • salon',xyz(*rotate(x,d,a,u,0),niveau+.95),5.,.2,'ffc684')
    # The bow wave breaks up as it spreads. Behind the stern the water churns.
    b = city_parts()
    for s in (-1,1):
        for i in range(60):
            t = (i+.8*r.random())/60
            k = (1-.6*t)*r.uniform(.6,1.2)
            ecume(b,(.5-1.6*t)*l,s*w*(.12+1.45*t**.8)+r.uniform(-.09,.09)*t,atan2(s*w*1.2*max(t,.03)**-.2,-1.75*l),
                  .4*k,(.02+.03*t)*k,.02+.0015*(i%8),1.3*t)
    for i in range(80):
        t = r.random()**1.4
        k = (1-.4*t)*r.uniform(.5,1.2)
        ecume(b,-.5*l-3.8*t,w*r.uniform(-.34,.34)*(1+.5*t),r.uniform(-.14,.14),
              .34*k,.034*k,.02+.0002*i,t*r.uniform(.8,1.3))
    b.draw('Bateau • sillage',x,d,niveau+.012,a)


def deversoir(p,q,reach,seed):
    """A low weir from p to q. The water slips over the sill and runs off in streaks of foam."""
    b,r = city_parts(),Random(seed)
    l,a = hypot(q[0]-p[0],q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])
    b.block(l/2,0,-.12,l,.2,.3,'Grès des Vosges')
    b.face([(0,.06,.05),(l,.06,.05),(l,.42,.013),(0,.42,.013)],'Écume')
    n = round(64*l*sqrt(reach))
    for i in range(n):
        t = r.random()**2
        k = r.uniform(.5,1.2)
        # Neighbours follow each other in i, so they never share a height.
        ecume(b,.03+(l-.06)*(i+r.random())/n,.36+reach*t,pi/2+r.uniform(-.16,.16),
              (.36+.2*t)*k,.034*k,.014+.0015*(i%9),t*r.uniform(.8,1.5))
    b.draw('Déversoir',*p,niveau,a)


def banc(b,x,d,z,a,w=.44):
    for v,h,t in ((0,.105,.016),(.075,.2,.07)):
        u = rotate(x,d,a,0,v)
        bloc(b,*u,a,w,.12 if v==0 else .014,z+h-t/2,z+h+t/2,'Colombage roux',True)
    for s in (-1,1):
        bloc(b,*rotate(x,d,a,s*.4*w,.02),a,.02,.1,z,z+.1,'Ferronnerie')


def parasol(b,x,d,z,m,r=.3):
    b.vertical(x,d,z,z+.5,.012,'Menuiserie',n=4)
    lathe(b,x,d,[(z+.44,r),(z+.6,.02)],m,8)
    b.vertical(x,d,z+.12,z+.145,.12,'Menuiserie',n=8)
    for i in range(3):
        a = 2.1*i+x
        b.block(x+.2*cos(a),d+.2*sin(a),z+.06,.07,.07,.12,'Colombage roux')


def massif(name,places,palette):
    """Perennials as low cushions of leaves with flowers on top."""
    c,r = city_parts(),Random(len(places))
    for x,d,z,w in places:
        p,m = Vector((x,d,z)),r.choice(palette)
        for j in range(15):
            t,k = 2.4*j+r.random(),r.uniform(.35,1.)
            out = Vector((cos(t)*k,sin(t)*k,0))*w
            side = Vector((-sin(t),cos(t),0))*w*.2
            top = p+out+Vector((0,0,w*(1.05-.6*k)*r.uniform(.8,1.2)))
            c.face([p+out*.3,top-side,top+out*.24,top+side],f'Feuille {r.choice((1,2,3))}')
            if j%2:
                q = top+Vector((0,0,.14*w))
                c.face([q-side*.6,q+out*.12-Vector((0,0,.1*w)),q+side*.6,q+Vector((0,0,.2*w))-out*.05],m)
    ob = c.draw(name,0,0,0)
    ob['breeze'] = .22


def lierre(name,places):
    """Ivy over the quay walls. A place is an outline with the water on its right, then where, how wide, how deep."""
    c,r = city_parts(),Random(len(places))
    for line,t,w,drop in places:
        p,q = line[int(t)],line[int(t)+1]
        t %= 1
        f = Face(c,p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,atan2(q[1]-p[1],q[0]-p[0]))
        for i in range(round(260*w*drop)):
            u = r.uniform(-1,1)
            z,s = .06-drop*(1-u*u)*r.random(),r.uniform(.05,.09)
            leaf = [(k*pi/2+r.uniform(-.3,.3),s*(1.3 if k%2 else .8)) for k in range(4)]
            c.face([f.at(u*w+l*cos(e),z+l*sin(e),.05+r.uniform(-.02,.06)) for e,l in leaf],
                   f'Feuille {r.choice((0,1,1,2,2,3))}')
    ob = c.draw(name,0,0,0)
    ob['breeze'] = .12


def ecluse(p,q,d,h=.04):
    """Mitre gates across the lock channel from x = p to q. They point against the stream."""
    b = city_parts()
    mid,rise = (p+q)/2,.16*(q-p)
    for x in (p,q):
        l,a = hypot(mid-x,rise),atan2(-rise,mid-x)
        front = Face(b,(x+mid)/2,d-rise/2,a if x < mid else a+pi,.05)
        c = (x+mid)/2,d-rise/2
        bloc(b,*c,a,l,.1,niveau-.3,h,'Vantail',True)
        for z in (-.68,-.44,-.2):
            front.bar(0,z,l,.05,.05,'Vantail clair')
        for i in range(7):
            front.bar(l*((i+.5)/7-.5),niveau-.1,.045,h-niveau,.035,'Vantail clair')
        bloc(b,*c,a,l,.24,h,h+.04,'Colombage roux',True)
        garde(b,[rotate(*c,a,-l/2,0),rotate(*c,a,l/2,0)],h+.04,.2,.16)
        # Balance beam over the quay.
        bloc(b,*rotate(x,d,a,-.6,0),a,1.5,.1,h+.05,h+.15,'Menuiserie',True)
    b.draw('Écluse • portes',0,0,0)


# --- Life on the near banks ----------------------------------------------------------------

surface('Dalles claires','dccdb3',.77,texture=('b8aa94',(7.,7.,7.),.008))
surface('Pelouse fraîche','93b255',.78,texture=('668f3e',(2.,2.,1.),.019))
surface('Gravier doré','e0c794',.76,texture=('c0ae8f',(8.,9.,9.),.014))
surface('Pont en bois','b98a58',.72,texture=('8d6239',(2.,9.,3.),.01))
surface('Remous','cfdcdc',.31,.04)
blanc,ampoule = 'Coque blanche','opal'
vie = Random(1686)


class Repere(city_parts):
    """Local axes inside a shared set of parts."""
    def __init__(self,into,x=0.,y=0.,z=0.,a=0.,k=1.):
        super().__init__()
        self.into,self.o,self.k = into,(x,y,z),k
        self.c,self.s = cos(a)*k,sin(a)*k
        self.size = k*getattr(into,'size',1.)

    def at(self,u,v,w=0.):
        x,y,z = self.o
        p = x+self.c*u-self.s*v,y+self.s*u+self.c*v,z+self.k*w
        return self.into.at(*p) if isinstance(self.into,Repere) else p

    def add(self,vs,fs,m):
        x,y,z = self.o
        self.into.add([(x+self.c*u-self.s*v,y+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


# People, legs, trunk and arms in units of the body's height, looking along x.
peaux = 'a36643','c1845a','ebad87','875644','dca07a'
cheveux = '49342a','322a23','c9a279','6b4a30','8f8a84'
vestes = ('f4efe2','e9e4da','d3dfe6','8fb0c6','456981','b3383a','e58a9a','efbb68','f0d9a8','7d5a8c','3e7d68','d2603f','6fa3a8','9c1323')
pantalons = '293445','443b3a','4a595f','594236','c9bda4','5b7a94','e4dccb'
poses = {
    'debout':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.04,.165,.47)]),
    'marche':([(0,.04,.48),(.13,.045,0)],(0,.46,.01,.81),[(0,.13,.79),(.1,.16,.49)]),
    'montre':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.2,.14,.72)]),
    'accoudé':([(0,.045,.48),(-.05,.055,0)],(0,.46,.1,.8),[(.09,.13,.78),(.27,.13,.6)]),
    'assis':([(0,.06,.06),(.24,.08,.2),(.41,.08,.02)],(0,.02,-.06,.39),[(-.05,.13,.37),(.14,.13,.17)]),
    'chaise':([(0,.06,.27),(.25,.07,.27),(.26,.07,0)],(0,.25,-.03,.62),[(-.02,.13,.6),(.16,.12,.33)]),
    'allongé':([(0,.05,.05),(.46,.06,.04)],(0,.05,-.36,.07),[(-.33,.13,.07),(-.08,.18,.04)]),
    'rame':([(0,.06,.08),(.2,.08,.2),(.36,.08,.06)],(0,.04,-.05,.42),[(-.03,.13,.4),(.2,.08,.26)]),
    'vélo':([(-.13,.05,.53),(.07,.06,.4),(-.02,.06,.13)],(-.14,.5,.04,.83),[(.02,.13,.8),(.21,.12,.57)])}


def passant(f,u,v,w=0.,a=0.,pose='debout',h=.4,veste=None,bas=None):
    g = Repere(f,u,v,w,a,h*vie.uniform(.93,1.07)/getattr(f,'size',1.))
    jambe,(x0,z0,x1,z1),(p,q) = poses[pose]
    veste,bas,peau = veste or vie.choice(vestes),bas or vie.choice(pantalons),vie.choice(peaux)
    for s in (-1,1):
        k = s if pose=='marche' else 1
        for i,j in zip(jambe,jambe[1:]):
            g.tube((i[0]*k,i[1]*s,i[2]),(j[0]*k,j[1]*s,j[2]),.044,bas,n=4)
        g.tube((p[0],p[1]*s,p[2]),(q[0]*(-k if pose=='marche' else 1),q[1]*s,q[2]),.03,peau,n=3)
    t,e = Vector((x1-x0,0,z1-z0)).normalized(),Vector((x1,0,z1))
    g.tube((x0,0,z0),e,.1,veste,.122,n=6)
    g.tube(e+t*.01,e+t*.15,.06,peau,.075,n=5)
    g.tube(e+t*.125,e+t*.2,.084,vie.choice(cheveux),.05,n=5)


def groupe(f,u,v,w,a,count,pose='marche',spread=.2,h=.4):
    """A few people side by side, a child among them now and then."""
    for i in range(count):
        t = (i-(count-1)/2)*spread
        passant(f,u-t*sin(a)+vie.uniform(-.05,.05),v+t*cos(a)+vie.uniform(-.05,.05),w,a+vie.uniform(-.2,.2),pose,.66*h if i==2 else h)


def causerie(f,u,v,w,count,r=.2,h=.4):
    a = vie.uniform(0,2*pi)
    for i in range(count):
        t = a+i*2*pi/count+vie.uniform(-.3,.3)
        passant(f,u+r*cos(t),v+r*sin(t),w,t+pi,vie.choice(('debout','debout','montre')),h)


def pique_nique(f,u,v,w,a,count=3):
    m,s = vie.choice((('c8402f','f4e6cf'),('3f7f96','f2ead6'),('e9b44c','fff3da'),('b65a7a','f6e2d8')))
    g = Repere(f,u,v,w,a)
    g.block(0,0,.006,.62,.5,.012,m)
    for k in (-1,0,1):
        g.block(.19*k,0,.0145,.05,.48,.005,s)
    for k,(i,j) in enumerate([(-.19,.02),(.17,.08),(0,-.2)][:count]):
        passant(g,i,j,.018,vie.uniform(0,2*pi),'allongé' if k==1 and vie.random()<.45 else 'assis')


def ombrelle(f,u,v,w,r,h,m,s=None):
    """A parasol of eight panels with a short valance."""
    f.vertical(u,v,w,w+h,.013,'e9e2d2',n=5)
    ring = [(u+r*cos(k*pi/4),v+r*sin(k*pi/4)) for k in range(9)]
    for k in range(8):
        p,q,c = ring[k],ring[k+1],m if k%2 else s or m
        f.face([(*p,w+h-.3*r),(*q,w+h-.3*r),(u,v,w+h+.02)],c)
        f.face([(*p,w+h-.3*r-.045),(*q,w+h-.3*r-.045),(*q,w+h-.3*r),(*p,w+h-.3*r)],c)


def tablee(f,u,v,w,count=3,a=0.):
    """A round café table with four chairs and a candle."""
    f.vertical(u,v,w,w+.15,.016,'Ferronnerie',n=5)
    f.vertical(u,v,w+.145,w+.158,.13,'fbf3e2',n=9)
    f.vertical(u+.03,v-.03,w+.158,w+.2,.018,ampoule,.02,n=5)
    for k in range(4):
        t = a+k*pi/2
        g = Repere(f,u+.235*cos(t),v+.235*sin(t),w,t+pi)
        g.block(-.01,0,.082,.1,.11,.012,'7c5233')
        g.block(-.062,0,.15,.012,.11,.07,'7c5233')
        for j in (-.05,.05):
            g.block(-.01,j,.038,.09,.008,.076,'Ferronnerie')
        if k<count:
            passant(g,-.02,0,0,0,'chaise')


def siege(f,u,v,w,a,count=2,l=.66,h=.4):
    """A bench looking along x."""
    g = Repere(f,u,v,w,a)
    g.block(0,0,.084,.13,l,.018,'8a5a35')
    g.block(-.075,0,.165,.018,l,.075,'80502f')
    for s in (-1,1):
        g.block(-.02,.4*l*s,.038,.12,.024,.074,'Ferronnerie')
    for k in range(count):
        passant(g,-.01,(k-(count-1)/2)*.21+.03,0,vie.uniform(-.3,.3),'chaise',h)


def velo(f,u,v,w,a,m,rider=False):
    g = Repere(f,u,v,w,a,.38)
    for x in (-.3,.3):
        archivolt(g,x,-.01,.2,.15,.15,.034,.02,'2b2d33',9,0,2*pi)
    for p,q in [((-.3,0,.2),(-.04,0,.18)),((-.04,0,.18),(-.14,0,.5)),((-.04,0,.18),(.23,0,.47)),
                ((-.13,0,.45),(.23,0,.47)),((.3,0,.2),(.2,0,.57)),((.2,-.12,.57),(.2,.12,.57))]:
        g.tube(p,q,.02,m,n=4)
    g.block(-.15,0,.51,.13,.07,.03,'2b2d33')
    if rider:
        passant(f,u,v,w,a,'vélo')


def guirlande(f,p,q,count,sag,r=.03):
    """A string of bulbs that glow at night."""
    last = p
    for k in range(1,count+1):
        t = k/count
        now = tuple(i+(j-i)*t for i,j in zip(p,q))
        now = (*now[:2],now[2]-4*sag*t*(1-t))
        f.tube(last,now,.006,'Ferronnerie',n=3)
        if k<count:
            lathe(f,now[0],now[1],[(now[2]-1.9*r,.4*r),(now[2]-r,r),(now[2]-.2*r,.4*r)],ampoule,5)
        last = now


def cigogne(f,u,v,w,a,h=.42,nid=False):
    """A white stork, standing or on her eggs."""
    g = Repere(f,u,v,w-(.36*h if nid else 0),a,h)
    if not nid:
        g.tube((-.03,.03,.45),(-.02,.03,0),.014,'d8542f',n=4)
        g.tube((-.03,-.03,.45),(.02,-.035,.25),.014,'d8542f',n=4)
        g.tube((.02,-.035,.25),(.05,-.035,0),.014,'d8542f',n=4)
    g.tube((-.2,0,.47),(.13,0,.55),.1,'fbf7ec',.125,n=8)
    g.tube((.12,0,.55),(.2,0,.62),.12,'fbf7ec',.05,n=8)
    g.tube((-.38,0,.4),(-.12,0,.5),.03,'26262b',.128,n=7)
    g.tube((.17,0,.58),(.2,0,.84),.055,'fbf7ec',.036,n=6)
    g.tube((.18,0,.84),(.28,0,.86),.046,'fbf7ec',.03,n=6)
    g.tube((.27,0,.86),(.5,0,.8),.017,'d8542f',.005,n=4)


def cygne(f,u,v,a,k=1.,gris=False):
    g,m = Repere(f,u,v,0,a,k),'b9b0a2' if gris else 'fbf7ec'
    g.tube((-.15,0,.05),(.1,0,.07),.065,m,.075,n=7)
    g.tube((-.14,0,.075),(-.26,0,.14),.055,m,.012,n=5)
    g.tube((.09,0,.09),(.17,0,.25),.026,m,.018,n=5)
    g.tube((.155,0,.262),(.225,0,.24),.026,m,.016,n=5)
    g.tube((.222,0,.241),(.262,0,.228),.012,'e2743a',.005,n=3)


# --- Light trees and flowers ---
teinte = ('5f9240','86b44e','abcc62','cfe482','7fa565','a1c278','c0d892','e2edbe','4f8242','6ea553','92c068','b8d67e','5d8a48','fbf4e6','f2c9d2','8fae62',
          'd8323c','f0923f','f0a7bb','f6cf52','9a83d0')
tilleul,platane,marronnier = (0,1,2,3),(4,5,6,7),(8,9,10,11)
roses,mele,lavande = (16,16,18,14),(16,17,19,18,13),(20,20,13,18)


def feuille(tone):
    """Leaves of the near trees let more of the low sun through."""
    m = foliage('Rives • '+tone,tone)
    for node in m.node_tree.nodes:
        if node.type=='MIX_SHADER':
            node.inputs[0].default_value = .47
    return m


couronnes,rameaux = Batch([feuille(t) for t in teinte]),city_parts()


def bouquet(p,w,h,tint,n,size=.2):
    """Leaves round the end of a branch, each about size metres long with two small ones beside it."""
    for j in range(n):
        a,u = 2.4*j+vie.uniform(-.4,.4),vie.uniform(-.9,1.)
        out,side = xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        end = p+out*w*sqrt(1-.8*u*u)*vie.uniform(.72,1.08)+up*h*u
        way = (out*.8+side*vie.uniform(-.7,.7)+up*vie.uniform(-.55,.45)).normalized()*size*vie.uniform(.75,1.2)
        shade = tint[1:] if u>.02 else tint[:2]
        base,t = end-way,way.cross(up).normalized()*size*vie.uniform(.2,.28)
        mid = base.lerp(end,.5)+up*.07*size
        couronnes.face([base,mid-t,end,mid+t],vie.choice(shade))
        for s in (-1,1):
            q = p.lerp(end,vie.uniform(.45,1.1))
            e = q+(out*.3+side*.5*s+up*vie.uniform(-.3,.3)).normalized()*size*.72
            t = (e-q).cross(up).normalized()*size*.17
            m = q.lerp(e,.55)+up*.05*size
            couronnes.face([q,m-t,e,m+t],vie.choice(shade))


def feuillu(x,d,h,tint=platane,z=0.,wide=1.,ends=46,n=9,low=.34):
    """A young tree: separate clouds of light leaves on a forked trunk."""
    row = TreeSpan(x,d,z,couronnes,rameaux)
    rameaux.tube((x,d,z-.05),(x,d,z+.45*h),.026*h,'Écorce',.016*h,7)
    for j in range(ends):
        t,a = (j+.5)/ends,2.4*j+vie.uniform(-.2,.2)
        w = wide*h*.33*sin(pi*(.22+.71*t))*(1. if j%3 else .5)*vie.uniform(.9,1.1)
        c = x+w*cos(a),d+w*sin(a),z+h*(low+.04+(.87-low)*t)
        if j%3==1:
            rameaux.tube((x,d,z+(low+.05)*h),c,.012*h,'Écorce',.003*h,4)
        bouquet(xyz(*c),.125*h*wide**.5,.1*h,tint,n,.045*h+.07)
    for j in range(64):                                  # broad leaves in the shade close the gaps
        a,t = 2.4*j,(j+.5)/64
        w = .26*wide*h*sin(pi*(.16+.74*t))*vie.uniform(.2,1.)
        size = .052*h
        p = xyz(x+w*cos(a),d+w*sin(a),z+h*(low+.06+(.8-low)*t))
        out,side = xyz(cos(a),sin(a),0)*size,xyz(-sin(a),cos(a),vie.uniform(-.5,.5))*.72*size
        couronnes.face([p-out,p-side+up*.4*size,p+out-up*.4*size,p+side+up*.4*size],vie.choice(tint[:2]))
    row.finish()


def buisson(x,d,r,z=0.,tint=marronnier,bloom=None):
    """A round shrub, in flower if bloom names a tint."""
    row = TreeSpan(x,d,z,couronnes)
    for j in range(7):
        a,w = 2.4*j,r*.66*sqrt((j+.3)/7)
        bouquet(xyz(x+w*cos(a),d+w*sin(a),z+r*(.72-.5*(w/r)**2)),.44*r,.42*r,tint,8,.07+.14*r)
    if bloom:
        for j in range(round(20+60*r)):
            a,e = 2.4*j,vie.uniform(.1,1.35)
            p = xyz(x+r*1.02*cos(a)*cos(e),d+r*1.02*sin(a)*cos(e),z+r*(.3+.86*sin(e)))
            s,t = xyz(.045,0,0),xyz(0,.018,.04)
            couronnes.face([p-s,p-t,p+s,p+t],bloom)
    row.finish()


def fleur(p,h,bloom):
    """A garden flower: three blades and two heads turned to the walk."""
    for k in range(3):
        a = vie.uniform(0,pi)
        s = xyz(cos(a),sin(a),0)
        tip = p+up*h*vie.uniform(.7,1.)+s*h*vie.uniform(-.4,.4)
        couronnes.face([p-s*.016,p.lerp(tip,.55)+s*.03,tip,p.lerp(tip,.55)-s*.03],vie.choice((1,2,9,10)))
    for k in range(2):
        q = p+up*h*vie.uniform(.8,1.12)+xyz(vie.uniform(-.06,.06),vie.uniform(-.05,.05),0)
        s,t = xyz(vie.uniform(.034,.05),0,0),xyz(0,.022,vie.uniform(.034,.05))
        couronnes.face([q-s,q-t,q+s,q+t],bloom)


def corbeille(f,ring,tones,step=.2,height=.17,w=0.):
    """Flowers inside an outline in the frame f."""
    xs,ys = zip(*ring)
    n = len(ring)
    y = min(ys)+step/2
    while y<max(ys):
        x = min(xs)+step/2
        while x<max(xs):
            u,v = x+vie.uniform(-.4,.4)*step,y+vie.uniform(-.4,.4)*step
            inside = False
            for (p,q),(s,t) in zip(ring,ring[1:]+ring[:1]):
                if (q>v)!=(t>v) and u<(s-p)*(v-q)/(t-q)+p:
                    inside = not inside
            if inside:
                fleur(xyz(*f.at(u,v,w)),height,vie.choice(tones))
            x += step
        y += step


# --- Boats. The bow is at +u and the waterline at zero. ---
eaux = Random(610)
cabine = 'honey','amber','cool','honey','curtain','honey'


def coque(f,l,w,rows,bow=.3,stern=.8,sheer=0.,n=5):
    """Shells stacked along the height: rows of (height and size pairs, colour)."""
    side = [(-.5*l,.5*w*stern),(-.36*l,.5*w)]
    side += [((.5-bow+bow*k/n)*l,.5*w*(1-(k/n)**2.1)) for k in range(n)]
    shape = [(x,-y) for x,y in side]+[(.5*l,0)]+[(x,y) for x,y in side[::-1]]
    for profile,m in rows:
        rings(f,[[(x*k,y*k,z+sheer*max(0,x/l+.1)**2*(z>.05)) for x,y in shape] for z,k in profile],m)


def sillage(f,l,w,reach,power=1.):
    """Two arms of broken water from the bow and a wash behind the stern."""
    count = [0]

    def eclat(x,y,a,long,wide):
        count[0] += 1                                    # neighbours never share a level
        c,s,z = cos(a),sin(a),.02+.03*(count[0]*.618034%1)
        f.face([(x+i*c-j*s,y+i*s+j*c,z) for i,j in
                ((-.5*long,0),(-.05*long,-.5*wide),(.5*long,0),(.05*long,.5*wide))],'Remous')
    n = round(17*power*reach**.5)
    for s in (-1,1):
        for k in range(n):
            t = ((k+eaux.random())/n)**1.35
            y = s*(.5*w*min(1,.25+5*t)+.34*t*reach+eaux.uniform(-.05,.05)*(1+4*t))
            eclat(.47*l-t*reach,y,s*-.36+eaux.uniform(-.12,.12),(.62-.34*t)*eaux.uniform(.6,1.2)*w**.4,.1*(1-.62*t)*eaux.uniform(.6,1.3))
    n = round(30*power*reach**.5)
    for k in range(n):
        t = ((k+eaux.random())/n)**1.2
        eclat(-.5*l-t*reach,eaux.gauss(0,.2*w*(1+1.1*t)),eaux.uniform(-.16,.16),
              (.66-.3*t)*eaux.uniform(.5,1.2)*w**.4,(.13-.07*t)*eaux.uniform(.6,1.4))


def lisse(f,x0,x1,y,z,h=.17,step=.3,m=blanc):
    """A rail on both sides of a deck."""
    n = max(2,round((x1-x0)/step))
    for s in (-1,1):
        for t in (.55*h,h):
            f.block((x0+x1)/2,s*y,z+t,x1-x0,.014,.014,m)
        for k in range(n+1):
            f.block(x0+(x1-x0)*k/n,s*y,z+.5*h-.004,.015,.015,h,m)


def a_flot(name,draw,x,d,a,k=1.,trail=None,**more):
    """Put a boat on the river, with its wake if it is under way."""
    b = city_parts()
    f = Repere(b,x,d,niveau,a,k)
    draw(f,**more)
    if trail:
        sillage(f,*trail)
    b.draw(name,0,0,0)
    return f


def peniche(f,l=8.2,w=1.5,tone='26433f',cafe=False):
    """An old barge at its moorings. The hold carries a wooden deck, the wheelhouse stands aft."""
    coque(f,l,w,[([(-.2,.95),(.03,.98)],'7a2d26'),([(.025,.985),(.27,1.)],tone),([(.265,1.01),(.33,1.012)],blanc),
                 ([(.325,.97),(.34,.96)],'Pont en bois')],.15,.86,.35)
    for s in (-1,1):                                     # portholes
        for k in range(7):
            f.block((-.36+.1*k)*l,s*.5*w,.16,.12,.02,.075,cabine[k%6])
    x0 = -.4*l
    f.block(x0,0,.56,.86,.96,.44,blanc)                  # wheelhouse
    f.block(x0+.02,0,.65,.88,.98,.18,'honey')
    for k in range(4):
        for s in (-1,1):
            f.block(x0-.38+.27*k,s*.495,.65,.035,.014,.2,blanc)
    f.block(x0,0,.795,1.04,1.14,.035,'Géranium rouge' if cafe else 'c98a3c')
    f.block(x0-.62,0,.5,.03,.5,.32,'Colombage roux')
    f.vertical(x0-.2,0,.81,1.5,.016,blanc,.01,5)
    p,q = f.at(x0-.2,0,1.48),f.at(x0-1.2,0,1.48)
    tricolour('Ill • pavillon',*p,.34,('2b4a8f','f4f1ea','c8303a'),atan2(q[1]-p[1],q[0]-p[0]),vertical=True)
    lisse(f,-.3*l,.36*l,.46*w,.33,.17,.42)
    for x,s in ((.4,1),(.4,-1),(-.47,1),(-.47,-1)):
        f.vertical(x*l,s*.2*w,.33,.44,.035,'Ferronnerie',n=6)
    pots = [(x,s) for x in (-.24,-.15,-.06,.03,.12,.21,.3) for s in (-1,1)]
    for i,(x,s) in enumerate(pots):                      # flower pots along the rail
        u,v = x*l+vie.uniform(-.1,.1),s*.4*w
        f.vertical(u,v,.34,.45,.05,('b9603f','4f7fa0','d9c39c')[i%3],.065,7)
        for j in range(5):
            fleur(xyz(*f.at(u+vie.uniform(-.05,.05),v+vie.uniform(-.05,.05),.44)),.15,(16,18,19,13,17,20)[i%6])
    if cafe:
        for i,u in enumerate((-.225,-.115,-.005,.105,.215)):
            for s in (-1,1):
                tablee(f,u*l+.12*s,s*.27*w,.34,vie.choice((2,3,3,4)),.4*i)
                ombrelle(f,u*l+.12*s,s*.27*w,.34,.33,.62,*(('c8362f','fff4de') if (i+(s>0))%2 else ('f6eedd',)))
        passant(f,.02*l,0,.34,2.,'debout',.38,'f4efe2','293445')
        for x,z in ((.42*l,1.5),(.06*l,1.42)):
            f.vertical(x,0,.34,z,.018,blanc,.012,5)
        guirlande(f,(x0-.2,0,1.44),(.06*l,0,1.4),13,.13)
        guirlande(f,(.06*l,0,1.4),(.42*l,0,1.48),11,.12)
    else:
        f.block(.02*l,0,.45,.4*l,.62*w,.22,blanc)        # the skylight over the hold
        f.block(.02*l,0,.57,.42*l,.68*w,.03,'Pont en bois')
        for k in range(6):
            for s in (-1,1):
                f.block((-.145+.066*k)*l,s*.312*w,.46,.24,.014,.12,cabine[k])
        tablee(f,-.1*l,0,.585,2)
        ombrelle(f,-.1*l,0,.585,.36,.62,'e9b44c','fff4de')
        for k,m in enumerate(('c8362f','2f5f9a')):       # two bicycles and a pair of deck chairs
            velo(f,(.08+.07*k)*l,(-.17+.2*k)*w,.585,.35-.5*k,m)
        for v in (-.2,.2):
            f.face([(.185*l-.16,v-.08,.6),(.185*l-.16,v+.08,.6),(.185*l+.14,v+.08,.79),(.185*l+.14,v-.08,.79)],'3f7f96' if v<0 else 'e58a9a')
            f.face([(.185*l+.14,v-.08,.786),(.185*l+.14,v+.08,.786),(.185*l-.16,v+.08,.596),(.185*l-.16,v-.08,.596)],'Pont en bois')
        passant(f,.33*l,.05,.34,2.6,'debout',.38)
        passant(f,-.27*l,-.1,.34,.4,'debout',.38)


def huit(f,l,w,m,crew,step,top):
    """A racing shell with its cox. The crew look aft."""
    coque(f,l,w,[([(-.02,.86),(.045,1.),(.07,.88)],m)],.43,.08)
    for k in range(crew):
        x = (k-(crew-1)/2)*step+.15
        passant(f,x,0,.03,pi,'rame',.36,top,'2a3350')
        s = 1 if k%2 else -1
        f.tube((x-.1,.04*s,.17),(x+.09,.74*s,.035),.009,'e8dcc0',n=3)
        f.block(x+.1,.78*s,.03,.06,.15,.012,'c8362f')
    passant(f,-(crew-1)/2*step-.36,0,.03,0,'assis',.3,'f6cf52')


def kayak(f,m,top=None):
    """A paddler in a long kayak."""
    coque(f,1.2,.17,[([(-.04,.7),(.03,1.),(.065,.8)],m)],.46,.1)
    g = Repere(f,-.05,0,0)
    passant(g,0,0,.03,0,'rame',.36,top)
    g.tube((.13,-.27,.25),(.13,.27,.11),.009,'2b2d33',n=3)
    for t,z in ((-1,.26),(1,.1)):
        g.block(.13,.3*t,z,.05,.1,.013,'f4efe2')


def barque(f):
    """The flat punt of the Ill fishermen, held by its pole."""
    plan = [(-.86,-.15),(-.5,-.23),(.5,-.23),(.88,-.13),(.88,.13),(.5,.23),(-.5,.23),(-.86,.15)]
    rings(f,[[(u*k,v*k,z+.1*max(0,abs(u)-.5)*(z>0)) for u,v in plan] for z,k in ((-.06,.88),(.13,1.),(.15,1.),(.15,.93),(.05,.88))],'6b4a34')
    f.add([(u*.88,v*.88,.055) for u,v in plan],[tuple(range(8))],'b08a5c')
    for x in (-.42,.3):
        f.block(x,0,.13,.12,.4,.02,'c99a63')
    passant(f,-.4,0,.14,.5,'chaise',.4,'6f8f5a')
    lathe(f,-.42,0,[(.375,.1),(.385,.1),(.39,.05),(.43,.045)],'ecd08f',8)
    f.tube((-.24,.1,.32),(.72,.78,.62),.007,'3b2f28',.003,n=3)
    f.vertical(.36,-.06,.06,.17,.05,'8fa3ad',n=7)
    f.vertical(-.8,.26,-.6,.95,.016,'a9825a',n=4)


def roseliere(x,d,p,q,seed):
    """A low island of reeds, 2p wide and 2q deep."""
    b,c,r = city_parts(),city_parts(),Random(seed)
    edge = [(p*k*cos(t),q*k*sin(t)) for t,k in ((i*pi/9,r.uniform(.86,1.1)) for i in range(18))]
    rings(b,[[(x+u*k,d+v*k,niveau+z) for u,v in edge] for z,k in ((-.16,1.14),(.03,1.),(.07,.84))],'8a8a55')
    for i in range(620):
        t,k = 2.4*i,sqrt(r.random())*1.04
        u,v = p*k*cos(t),q*k*sin(t)
        h = r.uniform(.3,.72)*(1.12-.4*k)
        court = u > .2*p and v < .1*q                    # the stork keeps the near corner short
        if court:
            h *= .27
        s,e = r.uniform(0,pi),r.uniform(-.13,.13)
        foot,tip = Vector((x+u,d+v,niveau+.02)),Vector((x+u+e,d+v+.4*e,niveau+.02+h))
        w = Vector((cos(s),.6*sin(s),0))*r.uniform(.02,.036)
        c.face([foot-w,foot+w,foot.lerp(tip,.6)+w*1.1,tip,foot.lerp(tip,.6)-w*1.1],f'Feuille {r.choice((2,3,3,4,4,5))}')
        if i%17==0 and not court:
            b.vertical(x+u,d+v,niveau+.02,niveau+.1+h,.008,'9c9a5a',n=3)
            b.vertical(x+u,d+v,niveau+.06+h,niveau+.19+h,.021,'6b4327',n=5)
    cigogne(b,x+.5*p,d-.42*q,niveau+.06,2.7,.5)
    b.draw('Ill • îlot',0,0,0)
    ob = c.draw('Quayside planting • Roselière',0,0,0)
    ob['breeze'] = .3


# --- The site ----------------------------------------------------------------------------

group('10  •  Ill')


def rides():
    """Greenish river water. Ripples too short for the mesh go into the normal and draw out the reflections."""
    nt = material('Fjord').node_tree
    nodes,link = nt.nodes,nt.links.new
    a,b = nodes['Color Ramp'].color_ramp.elements
    a.color,b.color = color('163e48'),color('478c98')
    nodes['Principled BSDF'].inputs['Roughness'].default_value = .09
    nodes['Bump'].inputs['Distance'].default_value = .02
    place = nodes.new('ShaderNodeNewGeometry').outputs['Position']
    def math(op,*values):
        n = nodes.new('ShaderNodeMath')
        n.operation = op
        for socket,v in zip(n.inputs,values):
            if isinstance(v,(int,float)):
                socket.default_value = v
            else:
                link(v,socket)
        return n.outputs[0]
    def wave(u,v):
        n = nodes.new('ShaderNodeVectorMath')
        n.operation = 'DOT_PRODUCT'
        link(place,n.inputs[0])
        n.inputs[1].default_value = xyz(u,v,0.)
        return n.outputs['Value']
    bend = math('MULTIPLY',math('SINE',wave(.51,-.43)),.9)
    gust = math('MULTIPLY_ADD',math('SINE',wave(.36,.31)),.3,.7)
    height = 0.
    for u,v,h in ((1.03,6.95,.009),(2.41,-13.7,.0045),(4.43,16.1,.002)):
        height = math('MULTIPLY_ADD',math('SINE',math('ADD',wave(u,v),bend)),h,height)
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 1.
    bump.inputs['Distance'].default_value = 1.
    link(math('MULTIPLY',height,gust),bump.inputs['Height'])
    link(bump.outputs[0],nodes['Bump'].inputs['Normal'])


rides()


def nappe(x0,x1,d0,d1):
    nx,ny = round((x1-x0)/.6),round((d1-d0)/.42)
    def wave(i,j):
        x,d = x0+.6*i,d0+.42*j
        return xyz(x,d,niveau+.011*sin(1.31*x+1.9*d+.67*sin(.8*x+.9*d))+.007*sin(2.3*x+4.4*d+.7*cos(1.9*d)))
    grid_mesh('Inlet',nx,ny,wave,'Fjord')


# One continuous grid through all four channels. Separate strips used to
# simplify differently in the phone mesh and left a line across the water.
nappe(-19.2,27.,-93.,9.48)
nappe(-54.,-19.2,-5.64,9.48)
nappe(27.,33.,-5.64,9.48)

wide = 52.
terre('Road bed',[(-wide,-92),(-wide,4.8)],rive_nord,'Pavé',14)
for side in (bourreau,altheim,moulins):
    terre('Road bed',*side,'Pavé',5)
terre('Road bed',finkwiller,[(wide,-92),(wide,5.2)],'Pavé',14)
quai('Rive nord',rive_nord)
quai('Finkwiller',finkwiller[::-1])
quai('Grande Île',grande_ile)
for label,(left,right) in (('Bourreau',bourreau),('Altheim',altheim),('Moulins',moulins)):
    quai(label,right+left[::-1],True)
grid_mesh('Road bed',90,6,lambda i,j:xyz(x:=-wide+71.4*i/90,(q:=on(grande_ile,x,0))+(5.25-q)*j/6,0.),'Pavé')

group('11  •  Ponts Couverts')
tours = (('Bourreau',-17.4,-13.3,.08,4.8,2.3,.2),('Henri',-9.3,-13.3,.05,4.9,2.46,.5),
         ('Hans von Altheim',-4.2,-12.7,.02,5.2,2.42,.16),('Français',9.25,-12.3,-.05,4.95,2.42,.24))
for place in tours:
    tour(*place)
ponts = (('Bourreau',(-16.1,-13.2),(-10.6,-13.3),3),('Moulins',(-8.,-13.2),(-5.4,-12.8),1),
         ('Ponts Couverts',(-2.9,-12.7),(7.95,-12.3),4),('Écluse',(11.,-12.3),(16.9,-12.1),2))
for bridge in ponts:
    pont(*bridge)

group('12  •  Petite France')
murs = ['Crépi '+tone for tone in ('blanc blanc blanc blanc blanc crème crème crème ocre ocre '
                                   'saumon tilleul bleu rouge').split()]
tuiles = 'Tuile 0','Tuile 1','Tuile 2','Tuile 3','Tuile 4'
bois = 'Colombage','Colombage','Colombage roux'
plots = Plots()


def rangee(name,line,sign,t0,t1,seed,*,size=(2.6,2.1),floors=3,off=.42,detail=2,coord=1,lofts=.16,sides=True):
    """A terrace of houses along a quay. sign tells on which side of the line they stand."""
    b,r = city_parts(),Random(seed)
    t,step = t0,0.
    while t < t1:
        q,s = [(on(line,v),v) if coord == 1 else (v,on(line,v,0)) for v in (t,t+.5)]
        step = .016-step    # Neighbours never share a plane, neither their walls nor their tiles.
        a = atan2(s[1]-q[1],s[0]-q[0])
        k = taille(q[1])
        w,dep = size[0]*k*r.uniform(.78,1.2),size[1]*k*r.uniform(.94,1.06)
        x,d = rotate(*q,a,w/2,sign*(off*k**.5+dep/2+step))
        turn = a if sign > 0 else a+pi
        look = dict(floors=r.choice((floors,floors,max(2,floors-1))),wall=r.choice(murs),wood=r.choice(bois),
                    tiles=r.choice(tuiles),detail=detail,boxes=.55,z=step)
        if plots.reserve(x,d,w,dep,turn):
            if r.random() < .3:
                # Some gables face the water.
                maison(b,x,d,turn+pi/2,dep,w,k,r,bays=2,slope=1.45,croupe=r.choice((0,.32)),rows=1,**look)
            else:
                maison(b,x,d,turn,w,dep,k,r,bays=r.choice((2,3)),slope=r.uniform(1.25,1.45),
                       croupe=r.choice((0,0,.3)),rows=r.choice((2,2,3)),loft=r.random()<lofts,sides=sides,**look)
        t += (w+.02)*(sin(a) if coord == 1 else cos(a))
    b.draw('Petite France • '+name,0,0,0)


def tanneurs():
    """Maison des Tanneurs, 1572: galleries over the water and open drying lofts."""
    b,r = city_parts(),Random(1572)
    q,s = (on(moulins[0],-11.9),-11.9),(on(moulins[0],-11.4),-11.4)
    a = atan2(s[1]-q[1],s[0]-q[0])
    x,d = rotate(*q,a,1.75,-1.55)
    plots.reserve(x,d,3.5,2.4,a+pi)
    maison(b,x,d,a+pi,3.4,2.3,1.02,r,bays=4,slope=1.4,croupe=.3,rows=3,loft=True,tiles='Tuile 4')
    front = Face(b,x,d,a+pi,1.15)
    galerie(front,.72,3.3,1.02)
    galerie(front,1.4,3.3,1.02)
    b.draw('Maison des Tanneurs',0,0,0)


tanneurs()
rangee('Quai des Moulins',moulins[0],-1,-9.,-1.5,21,size=(2.8,2.2),off=.36)
rangee('Rue des Moulins',moulins[1],1,-10.6,-1.5,22)
rangee('Place Benjamin Zix',offset(moulins[0],-3.),-1,-7.6,-1.6,28,size=(2.4,1.9),off=0,detail=1)
rangee('Quai de la Petite France',altheim[1],1,-10.2,-1.5,23,size=(2.5,1.8),off=.3)
rangee('Rue des Dentelles',altheim[0],-1,-9.6,-1.5,29,size=(2.3,1.5),off=.2,detail=1)
rangee('Rue du Bain-aux-Plantes',bourreau[0],-1,-10.6,-1.5,24)
rangee('Impasse du Bourreau',bourreau[1],1,-9.8,-1.5,25)
rangee('Quai Turckheim',rive_nord,1,-10.8,-4.8,26,size=(2.8,2.3))

group('13  •  Grande Île')
plots.reserve(*rotate(*dom,dom_turn,0,48*dom_scale),58*dom_scale,122*dom_scale,dom_turn,fixed=True)
plots.reserve(*rotate(*dom,dom_turn,-.6,-1.3),1.5,2.6,dom_turn,fixed=True)
rangee('Quai Saint-Thomas',grande_ile,1,-46.,19.,31,size=(2.5,2.),off=.8,detail=0,coord=0)
rangee('Grand’Rue',offset(grande_ile,1.55),1,-24.,13.,32,size=(2.5,2.),off=.36,detail=0,coord=0,sides=False)

group('14  •  Rives')
# Left bank: the Commanderie Saint-Jean and the houses towards the old station.
b,r = city_parts(),Random(1371)
q = on(rive_nord,-31.),-31.
a = atan2(13.,-2.5)
aile = rotate(*q,a,0,6.7)
for (x,d),turn,w,n in ((aile,a,13.,12),((-26.2,-21.6),.12,11.5,10)):
    plots.reserve(x,d,w,3.,turn)
    maison(b,x,d,turn,w,2.8,1.04,r,wood=None,base='Crépi blanc',tiles='Tuile 2',bays=n,slope=1.34,croupe=.3,detail=1)
x,d = -19.6,-21.
lathe(b,x,d,[(-.1,.86),(3.1,.86),(3.1,.98),(3.2,.98)],'Crépi blanc',12)
lathe(b,x,d,[(3.2,1.06),(5.2,.04)],'Tuile 2',12)
for i in range(4):
    for g in range(-2,3):
        fenetre(Face(b,x,d,g*.52,.87),0,.4+.68*i,.2,.36,0,r,0,'Grès clair')
b.draw('Commanderie Saint-Jean',0,0,0)
bd.put(bd.church(5.2,1,wall='cream',trim='sandstone',roof='tile',cap='tile',head='tent',slim=1.15,nave=.9),
       'Saint-Jean',-26.5,-13.2,0.,.35,flood=.25)
plots.reserve(-26.5,-12.6,3.,7.,.35)
quai_nord = [(-52.,1.8),(-34.,.4),(-23.6,-1.6),(-18.6,-4.4)]
rangee('Quai Desaix',quai_nord,-1,-46.,-20.,35,off=.9,detail=0,coord=0)
rangee('Rue Déserte',offset(quai_nord,-4.4),-1,-46.,-19.,36,off=.4,detail=0,coord=0)
rangee('Rue Sainte-Marguerite',offset(quai_nord,-8.6),-1,-46.,-20.,37,off=.4,detail=0,coord=0)

# Right bank: Finkwiller, the hospital gate and the long roof of the civil hospital.
rangee('Quai Finkwiller',finkwiller,-1,-58.,3.,27,size=(2.9,2.3),off=1.7,detail=1)
rangee('Quai Finkwiller amont',finkwiller,-1,-63.4,-58.6,43,size=(2.9,2.3),off=1.7,detail=1)
b = city_parts()
maison(b,30.2,-10.5,-.32,12.,3.2,1.,Random(1717),wall='Crépi crème',wood=None,tiles='Tuile 3',bays=11,slope=1.6,
       croupe=.24,rows=4,detail=0)
plots.reserve(30.2,-10.5,12.5,3.6,-.32)
b.draw('Hôpital civil',0,0,0)
bd.put(bd.tower(5.2,1.35,wall='cream',trim='sandstone',head='tent',cap='tile',share=.7),
       'Porte de l’Hôpital',24.6,-4.6,0.,-.25,flood=.3)
plots.reserve(24.6,-4.6,2.,2.,-.25)
rangee('Rue Finkwiller',offset(finkwiller,-6.2),-1,-54.,1.,38,size=(2.7,2.2),off=.3,detail=0)
rangee('Rue de la Glacière',offset(finkwiller,-10.4),-1,-50.,0.,39,size=(2.7,2.2),off=.3,detail=0)
rangee('Quai des Bateliers',[(27.,1.4),(52.,4.)],-1,27.,50.,40,off=.5,detail=0,coord=0)

group('15  •  Cathédrale Notre-Dame')
cathedrale()

group('16  •  Strasbourg')
ville = bd.City('Strasbourg',67,near=5.,far=83.,top=.4585,turn=.34,shrink=.5,cell=(4.9,4.),storey=.27,
                pitch=.2,street=.3,haze=(.03,.4),paint=58.)
ville.reserve(*rotate(*dom,dom_turn,0,60*dom_scale),58*dom_scale,112*dom_scale,dom_turn)
# The Ill bends round the old town and leads the eye away to the European quarter.
cours = [(22.7,1.),(23.2,5.),(23.6,9.),(21.4,15.),(15.,21.),(7.4,27.),(1.4,34.),(-3.,43.),(-9.5,54.),(-18.,66.),
         (-30.,80.),(-34.5,86.)]
ville.river(cours,5.,drop=.32,trees=False)
# Keep the trees off the quay in front, and the lamps where they are small enough to read as lamps.
plante,allume = ville.tree,ville.spark
ville.tree = lambda x,d,*a:d > 6.4 and plante(x,d,*a)
ville.spark = lambda x,d,*a:d > 26 and allume(x,d,*a)
r = Random(12)
for s in (-1,1):
    for x,d,a in pas(offset(cours,3.05*s),1.7):
        if 12 < d < 78:
            ville.tree(x+r.uniform(-.1,.1),d+r.uniform(-.4,.4),.27*ville.size(d)*r.uniform(.7,1.))
        elif 5.4 < d < 12:
            arbre(x,d,r.uniform(.8,1.),'tilleul',7,22,ville.ground(x,d),'Linden canopy • Quais',.2)
ville.avenue([(-13.,24.),(-3.,31.),(7.5,35.5),(20.,43.)],1.3)


def quartier(x,d):
    if d < 20:
        return 'old'
    if d < 44:
        return 'park' if hypot(x+11.5,1.3*(d-22.5)) < 3.4 or hypot(x-6.,d-37.) < 3.6 else 'quarter'
    if d > 67:
        # Low meadows let the Rhine shine behind the last houses. The port lies on the right.
        return 'industry' if x > 13 and d < 79 else 'field'
    if x > 9:
        return 'park' if hypot(x-12.,.8*(d-60)) < 4 else 'estate'
    return 'park' if hypot(x+15.,.7*(d-52)) < 5.5 else 'villas' if d > 56 else 'quarter'


def parlement():
    """The European Parliament: an open ring of offices in front of the curved chamber."""
    b = city_parts()
    glass = bd.facade('b4b9b8',.22,.24,pane=(1.,.7),frame='c6cac8',glass=('2c4250','6f8c9a'),lit=.4)
    ring = [(cos(i*pi/16),sin(i*pi/16)) for i in range(33)]
    for (a,c),(e,g) in zip(ring,ring[1:]):
        gap = c < -.2 and abs(a) < .5
        top = 1.55 if gap else 2.9
        for r,s in ((1.75,1),(1.05,-1)):
            b.face([(r*a,r*c,0),(r*e,r*g,0),(r*e,r*g,top),(r*a,r*c,top)][::s],glass)
        b.face([(1.75*a,1.75*c,top),(1.75*e,1.75*g,top),(1.05*e,1.05*g,top),(1.05*a,1.05*c,top)],'zinc')
        if gap:
            b.block(.7*(a+e),.7*(c+g),top+.3,.07,.5,.6,'c6cac8')
    lathe(b,3.4,.5,[(0,1.9),(.95,2.),(1.05,1.8),(1.3,.6)],'zinc',20,stretch=.62)
    lathe(b,3.4,.5,[(.2,1.96),(.8,2.03)],glass,20,stretch=.62)
    return b


def saint_pierre():
    """Saint-Pierre-le-Jeune: the largest dome of Alsace behind two square towers of red sandstone."""
    red,trim = 'bd8670','cf9c86'
    b = bd.domed(4.4,3.2,wall=red,cap='copper',portico=False)
    b.block(0,-1.3,.95,1.62,.8,1.9,red)
    b.add([(-.88,-1.74,1.88),(.88,-1.74,1.88),(0,-1.74,2.62),(-.88,-.8,1.88),(.88,-.8,1.88),(0,-.8,2.62)],
          [(0,3,5,2),(4,1,2,5)],'copper')
    f = Face(b,0,-1.3,0,.4)
    f.flat([(-.81,1.9),(.81,1.9),(0,2.58)],0,red)
    f.flat([(.34*cos(i*pi/6),1.42+.34*sin(i*pi/6)) for i in range(12)],.012,'smoke')
    for u in (-.4,0,.4):
        f.flat(round_head(u,.06,.24,.56,3),.012,'smoke')
    for x in (-1.22,1.22):
        frieze(b,x,-1.46,[(0,.84,.84),(3.05,.84,.84)],red)
        for z in (.95,1.95,3.05):
            b.block(x,-1.46,z,.92,.92,.07,trim)
        frieze(b,x,-1.46,[(3.08,.98,.98),(3.95,.03,.03)],'copper')
        for k in range(4):
            f = Face(b,x,-1.46,k*pi/2,.42)
            for u in (-.18,.18):
                f.flat(round_head(u,2.1,.19,.6,3),.012,'smoke')
    return b


gothique = dict(wall='c49a86',trim='d9b8a4',pointed=True)
for name,parts,x,d,a,flood in (
        ('Saint-Thomas',bd.church(4.2,1,roof='94573f',cap='8c5a45',head='pyramid',slim=1.5,crossing='turret',
                                  **gothique),8.6,8.4,-.5,.3),
        ('Temple Neuf',bd.church(4.8,1,roof='slate',cap='slate',head='spire',**gothique),-7.6,10.,-.5,.3),
        ('Saint-Pierre-le-Jeune',saint_pierre(),-15.6,15.,.2,.25),
        ('Saint-Paul',bd.church(5.6,2,wall='a98875',trim='bd9d8a',roof='slate',cap='85695b',head='spire',
                                pointed=True),-4.8,25.5,-.5,.3),
        ('Palais du Rhin',bd.domed(3.7,3.,wall='d6c6a3',cap='8f4f3d',wings=1.9),-11.6,28.4,.34,.25),
        ('Palais universitaire',bd.castle(1.7,5.,wall='stone',roof='zinc',style='palace',keep=False),5.6,33.6,.5,.2),
        ('Parlement européen',parlement(),-9.6,58.6,.2,0.)):
    ville.put(parts,x,d,a,name=name,flood=flood)
for x,d,h in ((15.,53.,2.5),(19.5,55.,2.9),(24.,52.,2.6)):
    ville.put(bd.skyscraper(h,1.1,2.6,style='slab',pitch=.15,storey=.17),x,d,.34)
for x,h in ((14.6,2.3),(18.4,2.5),(21.6,2.4)):
    ville.put(bd.crane(h,'harbour',tone='4a7f9c'),x,80.6,1.2+.02*x)
b = city_parts()
for i in range(5):
    b.vertical(.52*i,0,0,1.7,.27,'d8d2c6',n=10)
b.block(1.04,0,1.8,2.7,.4,.3,'c9c1b4')
b.block(-.5,0,1.25,.5,.6,2.5,'d8d2c6')
ville.put(b,16.4,79.4,.1,name='Port du Rhin • silos')
ville.fill(quartier,walls=('f0e6d3','e9d3ad','dba888','f4eee2','d9b98f','c9b7a0'),
           roofs=('a5553c','8f4735','b56b4c','6d5650','5b5a63'),trees=('4d6638','6b8245','3c5736','7a8a4c'),
           leafy=1.15,lamps=5)

group('17  •  Rhin')
rhin = bd.water('Rhin',near=82.6,far=98.,level=ville.base(83.)-.12,top=.4492,deep='4b8096',haze=(.16,.24),
                glitter=1.1)
rhin.put(bd.ship(3.6,'cargo'),-17.,88.5,.08)
rhin.put(bd.ship(3.2,'container'),17.,92.,3.05)
plaine = bd.plain('Ortenau',8,near=98.,far=136.,level=rhin.base(98.)+.04,top=.4432,haze=(.32,.5))


def traversee(name,x,turn,h,kind,**look):
    """A bridge from bank to bank. The deck follows the painted water, which falls away from the viewer."""
    length = 16.4/sin(turn)
    parts = bd.bridge(length,h,kind,**look)
    fall = (rhin.base(98.)-rhin.base(82.6))/length
    parts.vs = [(u,v,z+fall*u) for u,v,z in parts.vs]
    bd.put(parts,name,x,90.3,rhin.base(90.3),turn,haze=.26,paint=True)


traversee('Pont de l’Europe',6.6,1.06,.8,'beam',width=.5,tone='a9b2b8',deck=.4)
traversee('Passerelle des Deux Rives',10.8,1.1,2.2,'stayed',width=.42,tone='e2e3e4',deck=.13,spans=2)
bd.put(bd.church(2.,1,wall='cream',head='spire',cap='slate'),'Kehl',9.8,101.,plaine.ground(9.8,101.),.3,
       haze=.36,flood=.3,paint=True)

group('18  •  Forêt-Noire')
bd.mountains('Hochschwarzwald',
             [(-26,1.5),(-20,1.3),(-14,1.55),(-9,1.75),(-4.5,1.55),(0,1.9),(4,2.2),(9,1.9),(12.5,2.35),(16,2.6),
              (19,2.2),(23,2.45),(26,2.)],
             d=205.,foot=.4405,haze=.66,sky=.22,rugged=.34,seed=9,treeline=1.6,cover=('3d5560','4f6462'))
crete = bd.mountains('Hornisgrinde',
                     [(-26,1.1),(-21,1.4),(-17,1.15),(-12,1.3),(-8.5,1.12),(-5,1.3),(-1.5,1.42),(1.4,1.72),(3.6,2.16),
                      (5.6,2.5),(7.2,2.56),(8.9,2.44),(10.8,1.94),(13.6,1.6),(17,1.8),(20,1.45),(26,1.3)],
                     d=170.,foot=.4422,haze=.42,sky=.08,rugged=.5,seed=4,treeline=1.6,cover=('27434f','37544f'))
bd.put(bd.tv_tower(2.,wide=.8),'Hornisgrinde • émetteur',*crete.crest(7.),haze=.36,paint=True)
for u,h in (5.1,1.2),(8.3,1.15):
    bd.put(bd.turbine(h,angle=u),'Hornisgrinde • éolienne',*crete.crest(u),haze=.34,paint=True)
collines = bd.hills('Vorberge',
                    [(-26,.8),(-20,.6),(-13,.92),(-8,.6),(-2,.58),(3,.86),(7,.7),(12,1.08),(17,.7),(22,.95),(26,.7)],
                    d=140.,foot=.4442,haze=.34,woods=('37574a','6f8152'),lights=30)
bd.put(bd.castle(.75,1.1,wall='sandstone',towers=2,style='fort'),'Schauenburg',*collines.crest(11.6),.3,
       haze=.34,flood=.3,paint=True)
sc['orbit_target'] = tuple(xyz(0,-2,2.6))

group('19  •  Barrage Vauban')
haut = 1.5


def barrage(u,v):
    """On the panoramic terrace: u along its edge, v out over the water."""
    return rotate(-1.,-66.6,-.05,u,v)


def bande(name,v0,v1,z,m,nx=40,ny=2,u0=-31.,u1=31.):
    return grid_mesh(name,nx,ny,lambda i,j:xyz(*barrage(u0+(u1-u0)*i/nx,v0+(v1-v0)*j/ny),z),m)


def allee(u):
    """Middle of the winding walk through the roof garden."""
    return -7.9+1.5*sin(.42*(u+15.))


def longue_vue(f,u,v,a):
    """A telescope on its pillar."""
    f.vertical(u,v,0,.05,.09,'Grès clair',.075,8)
    f.vertical(u,v,.05,.3,.026,'Ferronnerie',.02,6)
    g = Repere(f,u,v,.33,a)
    g.tube((-.15,0,-.03),(.17,0,.03),.036,'3d5a6e',.05,n=8)
    g.tube((.17,0,.03),(.2,0,.036),.057,'Or',n=8)
    g.tube((-.21,0,-.04),(-.15,0,-.03),.024,'Or',n=6)


def kiosque(f,u,v):
    """An eight-sided refreshment kiosk under a copper roof."""
    g = Repere(f,u,v,0,pi/8)
    lathe(g,0,0,[(-.02,.8),(.05,.8),(.05,.74)],'Grès clair',8)
    lathe(g,0,0,[(.05,.6),(.3,.6),(.3,.68),(.335,.68),(.335,.5)],'4f7a6b',8)
    lathe(g,0,0,[(.3,.45),(.74,.45)],'honey',8)
    for k in range(8):
        a = k*pi/4
        g.vertical(.6*cos(a),.6*sin(a),.3,.76,.022,'f6eedd',n=5)
    n = 24
    for k in range(n):                                   # the striped awning
        p,q = [(cos(t),sin(t)) for t in (2*pi*k/n,2*pi*(k+1)/n)]
        m = ('c8362f','fff4de')[k%2]
        g.face([(1.02*p[0],1.02*p[1],.6),(1.02*q[0],1.02*q[1],.6),(.6*q[0],.6*q[1],.78),(.6*p[0],.6*p[1],.78)],m)
        g.face([(1.02*p[0],1.02*p[1],.53),(1.02*q[0],1.02*q[1],.53),(1.02*q[0],1.02*q[1],.6),(1.02*p[0],1.02*p[1],.6)],m)
    lathe(g,0,0,[(.775,.66),(.82,.68),(.9,.55),(1.04,.36),(1.12,.22),(1.2,.2)],'Cuivre clair',8)
    lathe(g,0,0,[(1.2,.17),(1.32,.17)],'honey',8)
    lathe(g,0,0,[(1.32,.22),(1.36,.21),(1.47,.05),(1.5,.02)],'Cuivre clair',8)
    lathe(g,0,0,[(1.49,.02),(1.54,.045),(1.59,.02),(1.7,.006)],'Or',7)
    for k in range(16):
        a = k*pi/8
        lathe(g,1.04*cos(a),1.04*sin(a),[(.47,.012),(.5,.03),(.53,.012)],ampoule,5)
    for k,m in enumerate(('c8362f','f6cf52','3e7d68','e58a9a','f6eedd','efbb68')):
        g.vertical(.64*cos(.3*k-2.2),.64*sin(.3*k-2.2),.335,.42,.03,m,.024,6)


def chevalet(f,u,v,a):
    """A painter at his easel. The cathedral is nearly finished."""
    g = Repere(f,u,v,0,a)
    for p,q in (((-.14,-.03,0),(-.02,.03,.58)),((.14,-.03,0),(.02,.03,.58)),((0,.22,0),(0,.04,.55))):
        g.tube(p,q,.011,'8a5a35',n=4)
    g.block(0,-.025,.2,.36,.05,.018,'8a5a35')
    g.block(0,0,.375,.44,.02,.33,'fbf4e6')
    def touche(x,z,w,h,m,y=-.0125):
        g.face([(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],m)
    touche(0,.225,.4,.3,'a9cbe4')
    touche(0,.225,.4,.1,'4f97a3',-.0145)
    touche(0,.318,.4,.03,'8a5a3c',-.0165)
    touche(.03,.325,.09,.08,'d98f78',-.0185)
    touche(.005,.4,.035,.06,'d98f78',-.0185)
    g.face([(-.013,-.0185,.46),(.023,-.0185,.46),(.005,-.0185,.515)],'d98f78')
    for x in (-.13,.14):
        touche(x,.32,.05,.075,'a48a68',-.0185)
        g.face([(x-.032,-.0185,.395),(x+.032,-.0185,.395),(x,-.0185,.43)],'6d5540')
    passant(g,-.36,-.26,0,.75,'montre',.45,'5b7a94','443b3a')
    g.vertical(-.33,-.245,.44,.462,.075,'9c1323',.06,8)
    g.block(-.62,-.3,.08,.2,.13,.025,'8a5a35')            # paints on a folding stool
    for k,m in enumerate(('c8362f','f6cf52','2f5f9a','3e7d68')):
        g.block(-.68+.04*k,-.3,.1,.025,.08,.015,m)
    for s in (-1,1):
        g.tube((-.62+.08*s,-.36,0),(-.62-.08*s,-.24,.075),.008,'8a5a35',n=3)


def terrasse():
    b = city_parts()
    f = Repere(b,-1.,-66.6,haut,-.05)
    bande('Road bed',-3.3,0,haut,'Dalles claires')
    bande('Field',-26,-3.3,haut-.02,'Pelouse fraîche',40,12)
    f.block(0,.02,-1.175,62,.2,2.45,'Grès clair')
    for u0,u1 in ((-31,-11.9),(-10.7,3.6),(11.7,17.6),(18.8,31)):
        f.block((u0+u1)/2,-3.34,-.03,u1-u0,.1,.17,'Grès clair')
    for k in range(27):                                  # bands of red sandstone in the flags
        f.block(-28.6+2.2*k,-1.68,.002,.13,3.1,.012,'Grès des Vosges')
    garde(b,[barrage(-31,-.02),barrage(31,-.02)],haut+.05,.24,.16)
    # The walk winds from bed to bed, with a way up from the flags at either end.
    way = [barrage(u/2.,allee(u/2.)) for u in range(-62,63)]
    ruban('Gravel',way,-.55,.55,haut-.004,'Gravier doré')
    ruban('Gravel',[barrage(-11.3,-6.3),barrage(-11.3,-3.28)],-.5,.5,haut,'Gravier doré')
    ruban('Gravel',[barrage(18.2,-6.3),barrage(18.2,-3.28)],-.5,.5,haut,'Gravier doré')
    ruban('Gravel',[barrage(*p) for p in ((-3.8,-9.3),(-5.3,-12.6),(-9.4,-16.4),(-10.6,-26.))][::-1],-.5,.5,haut,'Gravier doré')
    ruban('Gravel',[barrage(*p) for p in ((11.2,-9.3),(12.9,-12.4),(12.2,-17.),(14.,-26.))][::-1],-.5,.5,haut,'Gravier doré')
    # A paved round for the kiosk and its tables.
    ring = [(7.6+4.1*cos(k*pi/16),-4.95+1.72*sin(k*pi/16)) for k in range(32)]
    f.add([(*p,.012) for p in ring]+[(*p,-.1) for p in ring],
          [tuple(range(32))]+[(k,k+32,(k+1)%32+32,(k+1)%32) for k in range(32)],'Dalles claires')
    kiosque(f,7.2,-4.1)
    for u,v,n in ((4.7,-4.7,3),(5.5,-5.75,2),(7.1,-6.1,4),(9.1,-4.3,3),(8.8,-5.75,2),(10.4,-5.2,4)):
        tablee(f,u,v,.012,n,.5*u)
        ombrelle(f,u,v,.012,.36,.64,*(('c8362f','fff4de') if round(10*u)%2 else ('f6eedd',)))
    for u,v,a in ((6.5,-3.1,-1.),(6.75,-2.95,-1.2),(8.1,-3.15,-2.3),(8.3,-3.3,-2.6)):
        passant(f,u,v,0,a,'debout',.44)
    # Along the railing.
    for u,a in ((-18.4,1.75),(-11.8,1.5),(-5.4,1.35),(.7,1.55),(6.2,1.75),(13.4,1.9),(19.8,1.8)):
        longue_vue(f,u,-.36,a)
    for u,h,a in ((-18.35,.44,1.75),(-5.45,.44,1.35),(.7,.44,1.55),(13.5,.44,1.9)):
        passant(f,u-.3*cos(a),-.36-.3*sin(a),0,a,'montre',h)
    passant(f,-11.8,-.64,0,1.5,'montre',.34)
    passant(f,-11.5,-.8,0,1.9,'debout',.44)
    for u,n in ((-19.7,2),(-16.9,3),(-13.9,2),(-12.9,1),(-10.3,2),(-7.7,3),(-6.6,1),(-4.1,2),(-1.6,3),(-.2,1),(1.6,2),(2.5,1),(4.5,3),(5.5,1),(7.2,2),(8.5,2),(11.4,3),(12.5,1),(14.5,2),(15.6,2),(17.9,3),(21.3,2)):
        for k in range(n):
            t = u+.27*(k-(n-1)/2)
            passant(f,t,-.4+vie.uniform(-.03,.03),0,pi/2+vie.uniform(-.35,.35),vie.choice(('accoudé','accoudé','debout','montre')),.3 if k==2 else .44)
    for u in (-21.2,-15.4,-9.,-2.9,3.3,9.7,16.7,22.6):   # troughs of summer flowers
        f.block(u,-.33,.09,1.1,.26,.2,'Grès clair')
        corbeille(f,[(u-.5,-.43),(u+.5,-.43),(u+.5,-.22),(u-.5,-.22)],(roses,mele)[round(u)%2],.1,.15,.17)
    chevalet(f,-3.1,-1.95,.35)
    for u,v,a in ((-4.05,-2.5,.75),(-3.8,-2.72,.9),(-2.5,-2.7,1.6)):
        passant(f,u,v,0,a,'debout',.44)
    for u,n in ((-19.4,2),(-14.6,1),(-8.3,2),(-6.2,3),(-.5,2),(2.4,1),(12.9,2),(16.4,3),(20.6,2)):
        siege(f,u,-2.86,0,pi/2,n,.76,.44)
    for u,v,a,n in ((-20.8,-1.5,0,2),(-17.2,-1.7,pi,3),(-15.8,-2.1,.1,2),(-12.9,-1.4,pi,2),(-9.6,-1.75,0,3),(-7.1,-1.3,pi,2),(-5.4,-1.55,.1,2),
                    (-1.1,-1.5,pi,2),(1.5,-1.85,0,3),(3.9,-1.45,pi,2),(9.6,-1.7,pi,3),(11.6,-1.35,.1,2),(14.4,-1.75,pi,2),(18.6,-1.6,0,3),(21.4,-1.9,pi,2),(-18.6,-2.3,0,1),(-11.6,-2.2,pi,1),(-6.6,-2.3,.1,2),(.2,-2.4,pi,1),(-2.2,-1.15,0,1),(2.8,-1.,pi,2),(7.4,-2.,.1,2),(12.9,-2.1,pi,1),(16.9,-1.2,pi,2)):
        groupe(f,u,v,0,a,n,'marche',.24,.44)
    for u,v,n in ((-10.9,-2.5,3),(5.2,-2.2,3),(15.2,-2.5,4)):
        causerie(f,u,v,0,n,.24,.44)
    # In the garden.
    for u,s,n in ((-18.,1,2),(-14.,-1,2),(-9.2,1,3),(-5.6,-1,2),(-1.4,1,1),(2.2,-1,2),(13.,1,2),(16.4,-1,3),(20.,1,2)):
        v = allee(u)
        groupe(f,u,v+.05*s,-.01,atan2(allee(u+.2)-v,.2)+(pi if s<0 else 0),n,'marche',.24,.44)
    for u,v,a in ((-7.8,-12.,.3),(-14.2,-11.6,1.1),(.6,-12.2,-.4),(6.9,-11.2,.7),(-1.9,-14.6,.2),(16.6,-12.2,1.3)):
        pique_nique(f,u,v,-.02,a,vie.choice((2,3)))
    b.draw('Barrage • terrasse',0,0,0)
    # Beds between the flags and the lawn, along the walk and in the turns.
    for (u0,u1),tones in (((-24.6,-12.),mele),((-10.5,-7.4),lavande),((-7.2,-1.8),roses),((-1.6,3.2),mele),((12.2,17.4),lavande),((19.,24.8),roses)):
        n = max(3,round((u1-u0)/.6))
        us = [u0+(u1-u0)*k/n for k in range(n+1)]
        corbeille(f,[(u,-3.48) for u in us]+[(u,-4.25-.28*sin(1.1*u)) for u in us[::-1]],tones,.19,.18,-.02)
    for u,v,q,tones,bloom in ((-4.,-6.7,1.,mele,18),(14.8,-6.4,1.,roses,13),(-17.6,-6.4,.9,lavande,18),(3.9,-10.4,1.1,roses,13),(-11.2,-10.,1.1,mele,18),(18.6,-10.2,1.1,mele,13)):
        corbeille(f,[(u+q*cos(k*pi/9),v+.8*q*sin(k*pi/9)) for k in range(18)],tones,.2,.17,-.02)
        buisson(*f.at(u,v)[:2],.4,haut,marronnier,bloom)
    for s,u0,u1,tones in ((-1,-9.4,-5.3,roses),(-1,-3.1,-.6,roses),(-1,6.4,10.6,mele),(-1,12.9,15.6,mele),(1,-16.8,-13.6,mele)):
        us = [u0+(u1-u0)*k/12 for k in range(13)]
        corbeille(f,[(u,allee(u)+.68*s) for u in us]+[(u,allee(u)+1.05*s) for u in us[::-1]],tones,.19,.17,-.02)
    for u,v,h,tint in ((-17.9,-8.9,2.1,tilleul),(-19.8,-12.4,2.7,platane),(-14.9,-14.4,2.4,marronnier),(-7.2,-10.1,1.7,tilleul),(19.9,-7.6,2.1,tilleul),
                       (21.4,-12.,2.7,platane),(15.,-14.8,2.4,tilleul),(4.6,-15.4,2.2,platane),(-24.4,-9.,2.4,tilleul),(25.6,-8.6,2.5,marronnier)):
        feuillu(*f.at(u,v)[:2],h,tint,haut-.02)
    for i in range(7):
        reverbere(*barrage(-19.2+6.5*i,-3.05),haut,1.,24. if i in (1,2,3,5) else 0.)
    lamp('Barrage • kiosque',xyz(*f.at(7.2,-5.2,.62)),9.,.25,'ffc27c')


terrasse()

group('20  •  Promenades')
bord = [(-7.05,-61.5)]+[p for p in rive_nord if -60 < p[1] < -13.5]+[(-15.6,-14.8)]


def etal(f,x,d,a,cloth,kind):
    """A market stall. Its customers stand on the side of -y."""
    g = Repere(f,x,d,.02,a)
    for u in (-.62,.62):
        for y,h in ((-.36,.56),(.34,.84)):
            g.vertical(u,y,-.02,h,.014,blanc,n=5)
    n = 10
    for i in range(n):
        x0,x1 = -.7+1.4*i/n,-.7+1.4*(i+1)/n
        g.face([(x0,-.52,.52),(x1,-.52,.52),(x1,.4,.88),(x0,.4,.88)],cloth[i%2])
        g.face([(x0,-.52,.43),(x1,-.52,.43),(x1,-.52,.52),(x0,-.52,.52)],cloth[i%2])
    g.block(0,-.1,.1,1.24,.44,.2,('8a5f3c','5d7a5c','7c3b36')[kind%3])
    g.block(0,-.1,.212,1.3,.5,.024,'f3e6cf')
    g.block(0,.33,.42,1.2,.02,.44,'d9c39c')
    if kind==0:                                          # fruit and vegetables in crates
        for k in range(12):
            u,v,m = -.52+.208*(k%6),-.22+.22*(k//6),vie.choice(('c8362f','f0923f','f6cf52','6ea553','7d3f63','b8d67e'))
            g.block(u,v,.245,.18,.19,.045,'b98a58')
            for j in range(4):
                g.vertical(u-.045+.09*(j%2),v-.045+.09*(j//2),.26,.31,.042,m,.022,6)
    elif kind==1:                                        # cut flowers in buckets
        for k in range(12):
            u,v = -.54+.216*(k%6),-.24+.24*(k//6)
            g.vertical(u,v,.224,.32,.045,('8fa3ad','4f7fa0')[k%2],.06,7)
            for j in range(5):
                fleur(xyz(*g.at(u+vie.uniform(-.05,.05),v+vie.uniform(-.05,.05),.31)),.15,(16,18,19,13,17,20,14)[k%7])
    elif kind==2:                                        # cheeses and loaves
        for k in range(12):
            u,v = -.52+.208*(k%6),-.22+.22*(k//6)
            if k%2:
                g.vertical(u,v,.224,.28,.08,('f0d9a8','e2a53a','f4efe2')[k%3],n=9)
            else:
                g.block(u,v,.255,.16,.09,.06,'b9783c')
                g.block(u+.02,v+.09,.25,.15,.07,.05,'c98f4a')
    else:                                                # blue and brown pottery, jam and honey
        for k in range(14):
            u,v = -.54+.18*(k%7),-.22+.22*(k//7)
            lathe(g,u,v,[(.224,.035),(.27,.06),(.32,.045),(.34,.05)],('4f7fa0','a4572f','d9c39c','3f6d8f')[k%4],7)
    passant(g,vie.uniform(-.3,.3),.16,0,-pi/2,'debout')
    for u in (-.42,.02,.44)[:vie.choice((2,3,3))]:
        passant(g,u,-.66+vie.uniform(-.12,.05),0,pi/2+vie.uniform(-.4,.4),vie.choice(('debout','montre')))


def cheval(f,u,v,w,a,m,saddle,k=1.):
    """A carved horse in full stride."""
    g = Repere(f,u,v,w,a,.62*k)
    g.tube((-.26,0,.24),(.24,0,.27),.1,m,.1,n=7)
    g.tube((.2,0,.28),(.38,0,.52),.08,m,.048,n=6)
    g.tube((.35,0,.53),(.52,0,.42),.052,m,.034,n=5)
    g.tube((-.28,0,.3),(-.42,0,.12),.04,'Or',.014,n=4)
    for s in (-1,1):
        for (x,z),(X,Z) in (((.2,.2),(.38,.12)),((.38,.12),(.36,-.04)),((-.22,.2),(-.36,.08)),((-.36,.08),(-.46,-.05))):
            g.tube((x,.05*s,z),(X,.055*s,Z),.036,m,.024,n=4)
    g.block(-.02,0,.35,.2,.21,.04,saddle)


def manege(f,x,d,z,k):
    """The old carousel: a striped tent over two rings of horses."""
    g,r,h = Repere(f,x,d,z,.13,k),2.15,3.5
    lathe(g,0,0,[(-.1,1.16*r),(.075,1.16*r),(.075,1.09*r),(.12,1.09*r)],'a4472f',30)
    lathe(g,0,0,[(.121,1.05*r),(.14,1.05*r)],'dcb074',30)
    low,eave,n = .14,.58*h,24
    for i in range(12):                                  # the drum with its mirrors
        p,q = [(.3*r*cos(t),.3*r*sin(t)) for t in (i*pi/6,(i+1)*pi/6)]
        g.face([(*p,low),(*q,low),(*q,eave),(*p,eave)],('Or','fff1cf','c23b3a','cfe3ea')[i%4])
    e,m,rim,neck = 1.13*r,.42*r,eave+.07*h,eave+.27*h
    for i in range(n):
        p,q,o = [(cos(t),sin(t)) for t in (2*pi*i/n,2*pi*(i+1)/n,2*pi*(i+.5)/n)]
        tone = ('2f6aa0','fff4de')[i%2]
        g.face([(e*p[0],e*p[1],rim),(e*q[0],e*q[1],rim),(m*q[0],m*q[1],neck),(m*p[0],m*p[1],neck)],tone)
        g.face([(m*p[0],m*p[1],neck),(m*q[0],m*q[1],neck),(0,0,.95*h)],tone)
        g.face([(e*p[0],e*p[1],eave-.02*h),(e*o[0],e*o[1],eave-.065*h),(e*q[0],e*q[1],eave-.02*h),
                (e*q[0],e*q[1],rim),(e*p[0],e*p[1],rim)],('Or','c8362f')[i%2])
        g.face([(.3*r*q[0],.3*r*q[1],eave),(.3*r*p[0],.3*r*p[1],eave),(e*p[0],e*p[1],eave-.01),(e*q[0],e*q[1],eave-.01)],'f3dca4')
        lathe(g,e*p[0]*1.02,e*p[1]*1.02,[(rim-.02,.02),(rim+.03,.055),(rim+.08,.02)],ampoule,5)
        if i%2:
            lathe(g,.72*r*p[0],.72*r*p[1],[(eave-.09,.015),(eave-.05,.045),(eave-.01,.015)],ampoule,5)
    lathe(g,0,0,[(.94*h,.12),(.965*h,.05),(.98*h,.09),(1.01*h,.09),(1.03*h,.02),(1.12*h,.008)],'Or',8)
    for i in range(16):
        t,s = (.88,1.) if i%2 else (.62,.86)
        a = i*pi/8+.1
        u,v,w = t*r*cos(a),t*r*sin(a),low+.13+.1*(1+sin(2.3*i))
        g.tube((u,v,low),(u,v,eave),.018,'Or',n=5)
        cheval(g,u,v,w,a+pi/2,('fbf6ea','6b4028','fbf6ea','2b2a2e','c98f57')[i%5],('c8362f','2f5f9a','e2a53a')[i%3],s)
        if i%3:
            passant(g,u,v,w+.12*s,a+pi/2,'assis',.27)


def nid(f,x,d,z):
    """A stork's nest on a chimney."""
    f.block(x,d,z+.18,.3,.3,.72,'Grès des Vosges')
    f.block(x,d,z+.52,.4,.4,.06,'Grès clair')
    top = z+.56
    lathe(f,x,d,[(top-.02,.14),(top+.07,.3),(top+.17,.36),(top+.19,.28),(top+.1,.08)],'7a5f45',11)
    for i in range(46):
        a,q = 2.4*i,vie.uniform(.24,.36)
        p = x+q*cos(a),d+q*sin(a),top+vie.uniform(.03,.19)
        f.tube(p,(p[0]-.3*sin(a+vie.uniform(-.5,.5)),p[1]+.3*cos(a),p[2]+vie.uniform(-.05,.07)),.011,vie.choice(('7a5f45','9a7f5c','5d4835')),n=3)
    cigogne(f,x-.06,d-.1,top+.16,.25,.56)
    cigogne(f,x+.1,d+.12,top+.18,2.7,.5,True)


def rive_gauche():
    b = city_parts()
    f = Repere(b)
    ruban('Road bed',offset(bord,.22),0,2.2,.012,'Dallage')
    # The market square, with the lawns of the Commanderie behind it.
    lisiere = [(-13.2,-61.5),(-14.6,-57.),(-17.4,-53.),(-20.4,-49.4),(-21.1,-45.),(-20.4,-41.),(-17.8,-39.4),(-17.6,-36.),(-18.8,-28.),(-19.2,-23.4)]
    terre('Road bed',lisiere,[p for p in offset(bord,2.42) if p[1] < -23.],'Dalles claires',8,1.6,.014)
    terre('Field',[(-34.,-61.5),(-34.,-23.4)],lisiere,'Pelouse fraîche',12,1.6,.02)
    ruban('Gravel',[(-20.6,-45.4),(-23.4,-43.7),(-27.6,-44.2),(-34,-42.6)],-.45,.45,.035,'Gravier doré')
    ruban('Gravel',[(-20.7,-47.2),(-22.7,-41.),(-23.6,-33.),(-25.2,-23.6)],-.4,.4,.032,'Gravier doré')
    ruban('Gravel',[(-15.2,-55.6),(-18.2,-56.4),(-20.8,-59.2),(-22.,-61.5)],-.45,.45,.035,'Gravier doré')
    for (x,d),(u,v) in zip(lisiere[:6],lisiere[1:7]):
        a,l = atan2(v-d,u-x),hypot(u-x,v-d)
        if d not in (-57.,-49.4):                        # open where the paths leave the square
            bloc(b,(x+u)/2,(d+v)/2,a,l,.1,-.05,.07,'Grès clair')
    # Striped awnings between the old wing and the quay, and a few more on the square.
    toiles = [(m,'fff4de') for m in ('c8362f','3e8a5f','2f6aa0','e9a83a','c8362f','d2603f','3e8a5f')]
    for i,d in enumerate((-36.9,-33.7,-30.5,-27.3,-24.2)):
        mur = -16.14-(d+38.4)*.1925
        etal(f,mur+.95,d+.1,vie.uniform(-.06,.1),toiles[(2*i)%7],i%4)
        etal(f,mur+2.5,d-.25,vie.uniform(-.02,.16),toiles[(2*i+1)%7],(i+2)%4)
    for i,(x,d,a) in enumerate(((-19.4,-41.3,.5),(-20.,-44.,.75),(-19.8,-46.9,.95))):
        etal(f,x,d,a,toiles[(3*i+2)%7],(1,0,3)[i])
    manege(f,-15.9,-44.7,.014,.64)
    for k in range(26):                                  # families round the carousel
        a,q = 2.4*k,vie.uniform(1.95,2.6)
        x,d = -15.9+q*cos(a),-44.7+q*sin(a)
        if x < -18.2 and d > -46.:
            continue
        passant(f,x,d,.014,a+pi+vie.uniform(-.5,.5),vie.choice(('debout','debout','montre','marche')),.27 if k%3==1 else .4)
    # Café tables under the planes.
    for d,rows in ((-48.9,(3.2,4.4)),(-50.6,(1.,2.1,3.2,4.3)),(-52.3,(1.,2.1,3.3,4.4)),(-54.,(1.1,2.2,3.3,4.4)),(-55.7,(1.,2.1,3.2,4.3)),(-57.4,(1.1,2.2,3.3))):
        for j,v in enumerate(rows):
            x = on(rive_nord,d)-v
            tablee(f,x,d+.2*(j%2),.014,vie.choice((2,3,3,4)),d+j)
            ombrelle(f,x,d+.2*(j%2),.014,.36,.64,*(('c8362f','fff4de') if (round(d)+j)%3==0 else ('f6eedd',) if (round(d)+j)%3==1 else ('e9b44c','fff4de')))
    for x,d in ((-10.6,-51.5),(-12.2,-54.9)):            # waiters
        passant(f,x,d,.014,vie.uniform(0,6),'marche',.4,'f4efe2','293445')
    for i,(x,d,a) in enumerate(pas(offset(bord,.5),4.6)):
        if d > -47.:
            siege(f,x,d,.012,a-pi/2,vie.choice((1,2,2)))
    for x,d,a,m in ((-12.6,-46.9,1.9,'3f7f96'),(-14.6,-29.6,1.8,'c8362f')):
        velo(f,x,d,.014,a,m,True)
    for i in range(6):                                   # bicycles against the wall of the lawn
        velo(f,-16.55-.33*i,-53.5+.36*i,.014,-.7+vie.uniform(-.1,.1),('c8362f','3f7f96','e9b44c','2b2d33','8fb0c6','3e7d68')[i])
    for x,d,n in ((-13.4,-47.4,3),(-18.,-49.9,3),(-13.2,-41.4,2),(-18.4,-47.9,4),(-14.6,-49.,2),(-13.6,-59.2,3)):
        causerie(f,x,d,.014,n)
    for x,d,a,n in ((-15.6,-51.8,.6,3),(-12.9,-43.6,1.8,2),(-17.,-51.2,2.4,2),(-13.1,-38.9,-1.4,3),(-12.2,-60.,1.2,2),(-19.2,-39.7,.2,2),
                    (-24.6,-43.9,.2,2),(-22.4,-41.7,1.7,2),(-19.,-57.2,.9,3),(-23.4,-35.,1.6,2),(-29.,-44.,3.,2)):
        groupe(f,x,d,.03,a,n)
    for x,d,a in ((-17.9,-54.6,.4),(-22.8,-50.4,1.1),(-24.6,-47.,.2),(-19.2,-60.6,.7),(-26.4,-39.4,.5)):
        pique_nique(f,x,d,.02,a,vie.choice((2,3)))
    garde(b,offset(bord,.08),.05,.22,.14)
    # The storks come back every spring to the chimney of the old wing.
    nid(f,-17.68,-37.8,3.72)
    b.draw('Rive nord • place',0,0,0)
    for x,d,h,tint in ((-14.05,-24.4,2.4,tilleul),(-13.05,-31.6,2.6,platane),(-11.95,-39.4,2.7,tilleul),(-10.15,-47.3,2.7,platane),(-9.9,-53.3,2.8,tilleul),(-8.9,-59.4,2.6,platane),
                       (-13.8,-52.9,2.8,platane),(-19.5,-50.7,2.5,tilleul),(-23.2,-28.6,2.4,tilleul),(-25.4,-33.2,2.7,marronnier),(-22.2,-37.6,2.3,platane),
                       (-23.6,-46.6,2.6,platane),(-21.6,-52.6,2.7,tilleul),(-24.4,-55.4,2.9,marronnier),(-16.9,-58.8,2.5,tilleul),(-20.2,-57.6,2.3,platane),
                       (-28.4,-38.4,2.8,tilleul),(-28.,-50.,2.8,platane),(-32.4,-13.6,1.9,tilleul),(-22.4,-16.4,2.1,platane),(-30.6,-15.4,2.1,tilleul),(-24.4,-18.,1.9,marronnier)):
        feuillu(x,d,h,tint)
    for ring,tones in ((((-15.4,-56.9),(-14.9,-57.),(-13.5,-61.),(-14.1,-61.)),roses),(((-20.9,-49.),(-20.5,-49.2),(-17.8,-52.6),(-18.4,-52.9)),mele),
                       (((-21.7,-44.6),(-21.2,-44.7),(-20.6,-41.4),(-21.1,-41.2)),roses)):
        corbeille(f,list(ring),tones,.18,.18,.02)
    for x,d,r_,bloom in ((-21.6,-48.2,.36,18),(-16.1,-55.,.3,13),(-22.,-43.1,.34,13),(-18.3,-54.,.32,18),(-20.4,-39.9,.34,None)):
        buisson(x,d,r_,.02,marronnier,bloom)
    for i,(x,d,a) in enumerate(pas(offset(bord,2.72),5.6)):
        reverbere(x,d,.012,1.05,30. if i%3 else 0.)
    lamp('Manège',xyz(-15.4,-46.6,1.15),14.,.4,'ffbe72')
    for d in (-35.,-28.6):
        lamp('Marché',xyz(-14.6,d,.95),9.,.3,'ffc27c')
    r = Random(9)
    foule('Rive nord • promeneurs',12,[(x+r.uniform(-.25,.25),d,.012,r.choice((1,2,2,3)))
                                       for x,d,a in pas(offset(bord,1.45),1.9) if d > -47.])


rive_gauche()

for x,d,h in ((-19.9,-12.7,4.5),(-20.8,-12.1,4.9),(-10.72,-11.5,4.3),(-5.42,-11.1,4.2),(11.05,-11.4,4.4)):
    peuplier(x,d,h)

# Green tip of the island above the French tower.
gauche,droite = offset(moulins[0],-.8),offset(moulins[1],.8)
terre('Field',gauche[:3]+[(7.75,-15.2)],droite[:3]+[(10.8,-15.2)],'Pelouse',6,1.2,.02)
saule(8.75,-34.3,2.1)
for x,d,h,tint in ((8.2,-29.4,2.2,tilleul),(10.2,-26.4,2.4,platane),(7.9,-21.6,2.,platane),(10.7,-18.4,2.,tilleul)):
    feuillu(x,d,h,tint)
foule('Pointe • flâneurs',13,[(7.4,-26.6,0.,2),(9.2,-25.6,.02,3),(11.,-25.8,0.,2),(9.,-19.4,.02,2),
                              (7.15,-18.6,0.,2),(11.3,-20.,0.,1),(8.9,-15.6,0.,3),(9.3,-31.2,.02,2)])
b = city_parts()
garde(b,[moulins[0][i] for i in (3,2,1,0)]+list(moulins[1][:4]),.05,.2,.14)
for x,d,a in ((7.55,-21.,1.6+pi),(7.8,-27.6,1.6+pi),(11.1,-22.,1.6),(9.6,-34.9,.6)):
    banc(b,x,d,0.,a)
b.draw('Pointe • mobilier',0,0,0)
for x,d in ((7.3,-24.8),(11.2,-24.),(8.6,-36.),(7.35,-16.4)):
    reverbere(x,d,power=13.)
# Right bank.
ruban('Road bed',offset(finkwiller[1:7],-.22),0,-1.25,.012,'Dallage')
for i,(x,d,a) in enumerate(pas(offset(finkwiller[1:5],-.95),6.6)):
    feuillu(x,d,(2.1,1.9,2.2)[i%3],(tilleul,platane)[i%2])
for x,d,h in ((26.9,-57.8,2.3),(29.3,-55.6,2.5),(31.6,-58.4,2.4)):
    feuillu(x,d,h)
for x,d,a in pas(offset(finkwiller[1:6],-.4),5.):
    reverbere(x,d,power=15.)
foule('Finkwiller • passants',14,[(x,d,.012,r.choice((1,2,2,3))) for x,d,a in pas(offset(finkwiller[1:6],-.6),3.1)])

group('21  •  Ponts et quais')
for (_,(x,d),(u,v),_),n in zip(ponts,(2,0,4,2)):
    for i in range(n):
        t = (i+.5)/n
        reverbere(x+(u-x)*t,d+(v-d)*t+.52,.36,.9,13.)
        if n==4:
            # Low, broad lights graze the sandstone and reflect in the current.
            a,b = x+(u-x)*t,d+(v-d)*t
            lueur('Voûte • Ill',(a-.14,b-1.49,-.57),(a+.54,b-.18,.14),9.,.72,'ffb36c')
foule('Ponts Couverts • passants',15,[(x,-12.9-.02*x+r.uniform(-.35,.3),.37,r.choice((1,2,2,3))) for x in
      (-15.2,-13.9,-12.6,-11.2,-7.2,-6.2,-2.1,-1.,.3,1.4,2.7,4.,5.1,6.3,7.2,11.8,13.1,14.6,15.9)])
passants = []
for line,k,t0 in ((moulins[0],-.2,-11.),(altheim[1],.16,-11.5),(altheim[0],-.12,-11.5),(bourreau[1],.22,-11.5),
                  (bourreau[0],-.22,-11.5),(moulins[1],.22,-11.)):
    way = [p for p in offset(line,k) if t0 < p[1] < -1.2]
    passants.extend((x,d,.0,r.choice((1,1,2,2))) for x,d,a in pas(way,1.5))
foule('Petite France • passants',16,passants,.26)
foule('Place de la Cathédrale',17,[(*rotate(*dom,dom_turn,u,v),0.,n) for u,v,n in
      ((-1.6,-.7,3),(-.9,-1.1,2),(-.2,-.6,3),(.3,-1.2,2),(.9,-.75,2),(1.6,-.9,3),(-1.2,-1.6,2),(.1,-1.9,3),
       (1.1,-1.6,2))],.16)
b = city_parts()
garde(b,offset(grande_ile,.06),.05,.12,.12)
b.draw('Grande Île • garde-corps',0,0,0)
for x,d,a in pas(offset(grande_ile,.17),1.55):
    if not -2.6 < x < 1.8 and plots.fits(x,d,.5,.5):
        arbre(x,d,Random(x).uniform(.68,.86),'tilleul',7,22,group='Linden canopy • Quais',size=.2)
for x,d,a in pas(offset(grande_ile,.2),3.1):
    if -30 < x:
        reverbere(x,d,h=.5,power=4.)
for x,d in ((-1.35,-9.6),(-1.5,-5.6),(3.4,-8.2),(2.2,-5.2),(-7.9,-10.6),(-7.6,-6.4),(-11.6,-10.),(-12.2,-6.)):
    reverbere(x,d,h=.62,power=6.)
# Café tables below the tanners' house.
b = city_parts()
for i,(x,d) in enumerate(((5.7,-12.7),(6.4,-13.),(7.1,-13.3))):
    parasol(b,x,d+1.5-.5*i,0.,('Toile écrue','Toile rouge','Toile écrue')[i],.3)
for i,(x,d) in enumerate(((-1.9,-11.9),(-2.3,-11.2),(-2.,-10.5))):
    parasol(b,x-.35,d,0.,'Toile écrue',.24)
b.draw('Terrasses',0,0,0)
saule(-1.75,-11.55,1.5)
saule(4.75,-10.6,1.35)

group('22  •  Bateaux')
bateau(-1.4,-31.5,1.02)
bateau(2.5,-47.2,2.66,6.6)
ecluse(10.75,16.43,-4.6)
bateau(14.3,-27.,1.62,4.9)
deversoir((-15.2,-17.4),(-10.4,-16.1),3.4,3)
deversoir((-8.35,-15.9),(-5.,-16.1),4.6,4)


def navigation():
    """Everything else that floats: two barges at the quays, oarsmen, an angler and the birds."""
    lignes = city_parts()
    cafe = a_flot('Ill • péniche café',peniche,-7.72,-50.2,1.736+pi,1.,cafe=True,tone='23405a')
    logis = a_flot('Ill • péniche',peniche,16.94,-36.4,1.63+pi,.98,tone='2f5a44')
    for g,rive,s in ((cafe,rive_nord,-1),(logis,finkwiller,1)):
        for u in (3.3,-3.6):                             # mooring lines to bollards on the quay
            p = g.at(u,.55*s,.36)
            q = on(rive,p[1])+.32*s,p[1]
            lignes.tube(p,(*q,.13),.013,'d8cbb0',n=4)
            lignes.vertical(*q,.04,.18,.045,'Ferronnerie',.055,6)
    p,q = cafe.at(.6,-.62,.34),(on(rive_nord,-50.8)-.3,-50.8)
    a = atan2(q[1]-p[1],q[0]-p[0])                       # the gangway
    for z,w,m in ((.0,.5,'Pont en bois'),):
        lignes.add([(p[0]+w*.5*s*sin(a),p[1]-w*.5*s*cos(a),p[2]+.02) for s in (-1,1)]+[(q[0]+w*.5*s*sin(a),q[1]-w*.5*s*cos(a),.08) for s in (1,-1)],[(0,1,2,3)],m)
    lignes.draw('Ill • amarres',0,0,0)
    glow = lambda name,g,x,y,z,power: lamp(name,xyz(*g.at(x,y,z)),power,.25,'ffc27c')
    for u in (-1.5,1.4):
        glow('Péniche café',cafe,u,0,1.15,6.)
    a_flot('Ill • quatre barré',huit,-4.3,-39.6,.32,1.12,(2.9,.2,2.2,.5),l=2.9,w=.2,m='fbf3e2',crew=4,step=.44,top='c8362f')
    for x,d,a,m,top in ((7.3,-42.4,1.9,'e9b53a','c93f30'),(8.7,-43.9,2.2,'c8362f','f4efe2'),(7.,-45.2,1.75,'2f8f9a','e9b53a')):
        a_flot('Ill • kayaks',kayak,x,d,a,1.12,(1.2,.2,1.2,.35),m=m,top=top)
    a_flot('Ill • barque',barque,3.7,-55.5,2.8,1.05)
    roseliere(7.3,-53.1,1.55,1.25,53)
    b = city_parts()
    g = Repere(b,0,0,niveau)
    for x,d,a,k,gris in ((-3.5,-56.2,.5,1.15,False),(-2.6,-56.9,.9,1.1,False),(-3.4,-57.1,.7,.7,True),(-4.1,-56.9,.6,.68,True),(4.6,-51.6,2.5,1.1,False),(9.6,-50.6,.4,1.1,False),
                         (-3.6,-23.4,.4,1.,False),(-2.7,-24.3,.9,1.,False),(3.6,-19.2,2.6,1.,False),(-5.9,-46.2,2.2,1.1,False),(13.2,-44.6,1.2,1.1,False),(14.1,-45.8,1.,1.05,False)):
        cygne(g,x,d,a,k,gris)
    b.draw('Ill • cygnes',0,0,0)


def joute(f,shirt,paint):
    """The Alsatian pass. Oars up, helm ahead of the raised rear platform."""
    coque(f,3.55,.51,[([(-.06,.78),(.11,1.)],paint),
                     ([(.11,1.),(.155,1.01),(.16,.88)],blanc),
                     ([(.16,.88),(.07,.76)],'Pont en bois')],.35,.52,.14,4)
    f.block(-.26,0,.092,2.34,.23,.05,'Pont en bois')
    for i in range(4):
        u = 1.02-.49*i
        side = 1 if i%2 else -1
        passant(f,u,0,.12,pi,'rame',.45,shirt,blanc)
        p = (u-.08,side*.09,.17)
        q = (u-.19,side*.22,.83+.03*i)
        f.tube(p,q,.014,'dfa868',n=4)
        f.tube(q,(q[0]-.03,side*.256,q[2]+.19),.039,paint,.046,n=5)
    passant(f,-.92,0,.14,0,'chaise',.44,blanc,shirt)
    f.tube((-.84,.06,.28),(-1.15,.51,.02),.018,'ad744a',n=4)
    for v in (-.13,.13):
        f.tube((-1.16,v,.11),(-1.45,v,.34),.034,paint,n=4)
    f.block(-1.46,0,.341,.6,.35,.055,paint)
    # Front knee bent, back foot braced. The padded head faces across the gap.
    g = Repere(f,-1.45,0,.37,-.83)
    for foot,knee in (((-.19,-.023,0.),(-.11,-.036,.117)),((.17,.027,0.),(.147,.03,.15))):
        g.tube(foot,knee,.024,blanc,n=4)
        g.tube(knee,(-.024,0,.203),.031,blanc,n=4)
    g.tube((-.024,0,.197),(.034,0,.35),.057,shirt,.068,n=6)
    g.tube((.038,0,.349),(.055,0,.435),.035,'d3946c',n=6)
    g.vertical(.056,0,.411,.46,.046,'432c23',.03,6)
    g.tube((-.18,-.05,.30),(1.01,-.05,.351),.014,'f1c37b',n=5)
    g.tube((1.,-.05,.351),(1.09,-.05,.354),.031,blanc,.045,n=5)
    for v,u in ((-.05,.071),(.05,.22)):
        g.tube((.023,v,.32),(u,-.05,.313),.019,'e2a378',n=4)


navigation()
for side,team,shirt,paint in ((1,'Strasbourg','d12532','eca91e'),(-1,'Zurich','2065cc','2359a5')):
    a = .23
    x,d = rotate(1.22,-23.75,a,side*.96,side*.61)
    a_flot('Joutes • '+team,joute,x,d,a+(pi if side<0 else 0.),1.06,(3.55,.51,1.46,.54),
           shirt=shirt,paint=paint)
lueur('Joutes • bassin',(-.3,-27.,1.92),(1.22,-23.75,-.5),27.,1.5,'ffdfb4')

for name,c in feuillage.items():
    ob = c.draw(name,0,0,0)
    ob['breeze'] = .36
troncs.draw('Arbres • troncs',0,0,0)
rameaux.draw('Crown clusters • rameaux',0,0,0)
couronnes.flush('Crown clusters • rives')
lanternes.draw('Réverbères',0,0,0)
ouest,milieu,est = [right+left[::-1] for left,right in (bourreau,altheim,moulins)]
rive_sud = finkwiller[::-1]
lierre('Quayside planting • Lierre',
       ((ouest,.45,.55,.6),(ouest,10.6,.6,.62),(milieu,.6,.7,.66),(milieu,10.5,.55,.55),(est,.5,.7,.55),
        (est,13.3,1.,.66),(est,14.6,.9,.6),(rive_sud,5.4,1.,.66),(rive_sud,6.2,1.3,.7),(rive_sud,6.75,.9,.6),
        (rive_sud,7.3,1.2,.66)))
geraniums('Petite France',fleurs)

group('23  •  Lumière')


def parvis(u,v,z):
    """A point by the cathedral, in its own metres."""
    return *rotate(*dom,dom_turn,u*dom_scale,v*dom_scale),z*dom_scale


for p,q,power,size,tint in (((-30,-40,6),(-14,0,36),170.,1.,'ffc489'),((26,-38,6),(10,0,34),150.,1.,'ffc489'),
                            ((-44,-14,60),(-16,8,104),70.,.8,'ffc489'),((14,-20,68),(-16,8,112),60.,.8,'ffc489'),
                            ((52,42,30),(8,52,24),80.,1.,'ffb876'),((52,88,34),(16,86,24),55.,1.,'ffb876')):
    lueur('Cathédrale • projecteur',parvis(*p),parvis(*q),power,size,tint)
for (_,x,d,*_),u in zip(tours,(2.,.1,0.,-.65)):
    lueur('Tour • projecteur',(x+u,d-3.3,.12),(x,d-.6,3.4),50.,.6)
