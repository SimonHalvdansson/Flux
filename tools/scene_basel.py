"""Basel. From high above the Rhine below the Middle Bridge, looking upstream to the south-east (140 degrees).

Both banks close in towards the Wettstein Bridge and the houses shrink with them, so that the Minster can stand large on
its terrace over Grossbasel, on the right. Kleinbasel lies low on the left with its long steps. The two stepped office
towers have moved nearly 30 degrees towards the middle, and the Minster is turned by as much to keep its spires apart:
it shows its north side, with the choir towards the river. Behind them the valley leads to the weir of Birsfelden,
between the Dinkelberg with the mast of St Chrischona and the wooded plateau of Gempen.
"""
from math import atan2, copysign, exp, hypot, radians, sqrt
from random import Random

import backdrop as bd
from city_plots import Plots
from civic import frieze, lathe, rings, strollers
from hillside import TreeSpan, aim_camera, color, foliage, key, moments

tilt, reach = radians(12.), 220.
aim_camera(xyz(0,-reach*cos(tilt),4+reach*sin(tilt)),12.,480)

# Waterlines as (x, d), from the viewer upstream.
KLEIN = [(-43,-73),(-30.5,-50),(-25,-38),(-20.8,-27),(-17.9,-17),(-16,-8.5),(-15.2,-5.5),(-11.9,1.6),(-8.6,8.4),
         (-6.5,14.6),(-5.5,21),(-4.8,27),(-4.2,34),(-4.2,42),(-5.3,50),(-8.4,58),(-14.8,66),(-25,73),(-36,79)]
GROSS = [(-4.6,-73),(2.4,-52),(5.9,-41),(8.9,-31),(11.4,-22),(13,-16),(13.8,-12.6),(10.4,-9.3),(7.5,-5.4),(5.2,-1.2),
         (3.4,2.8),(1.85,6.),(-.78,10.2),(-1.25,13),(-1.2,17),(-.6,22.9),(-.5,29),(-.7,36),(-1.3,44),(-3.1,52),(-6.4,60),
         (-12.6,68),(-22,75),(-33,81)]


def dreh(x,y,a,u,v):
    return x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)


def weich(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def an(line,d):
    """x of a bank at depth d."""
    for p,q in zip(line,line[1:]):
        if d <= q[1]:
            break
    return p[0]+(q[0]-p[0])*(d-p[1])/(q[1]-p[1])


def abstand(line,x,d):
    """Distance from a bank, positive on the right of somebody who looks upstream."""
    best = 1e9
    for (a,b),(p,q) in zip(line,line[1:]):
        u,v = p-a,q-b
        t = min(1.,max(0.,((x-a)*u+(d-b)*v)/(u*u+v*v)))
        e,f = x-a-t*u,d-b-t*v
        r = hypot(e,f)
        if r < abs(best):
            best = copysign(r,e*v-f*u)
    return best


def links(x,d):
    return -abstand(KLEIN,x,d)


def rechts(x,d):
    return abstand(GROSS,x,d)


stadt = bd.City('Basel',714,near=14.,far=98.,top=.457,turn=.36,shrink=.36,cell=(5.4,4.5),storey=.36,pitch=.26,
                street=.34,haze=(.02,.4),paint=66.,start=-16.)


def huegel(x,d):
    """Grossbasel: level with the bridge at first, then the Minster hill, with the dip of the Birsig behind it."""
    s = rechts(x,d)
    if s <= 0:
        return 0.
    auf = weich((d+9.5)/7.5)*(1-.5*weich((d-20)/16))*(1-weich((d-44)/24))
    return .42*(1-weich((d-40)/20))+1.15*auf*weich((s-1.)/3.2)*(1-.8*weich((s-13)/7.))


def boden(x,d):
    return stadt.base(d)+huegel(x,d)*stadt.size(d)


def pegel(d):
    """The river falls away with the ground of the city, as the picture asks for."""
    return stadt.base(d)-stadt.size(d)


def geschoss(d):
    """Height of a storey at this depth."""
    return .5*exp(-.0195*(min(30.,max(-22.,d))+9))


stadt.ground = boden


# --- Materials ---------------------------------------------------------------------------

for name,tones in {'Pflaster': 'b9ac9b 948778', 'Platten': 'cfc3b2 a99c8a', 'Kies': 'd6c5a6 b39d7d',
                   'Asphalt': '7f7a76 615e5d', 'Wiese': '7a9a4a 54722f', 'Böschung': '7f9455 5a6b3b',
                   'Granit': 'c6bfb3 a1998c', 'Granit hell': 'dcd5c9 b7afa2', 'Granit dunkel': '9d968b 7a746b',
                   'Ufermauer': 'b39b88 8a7363', 'Pfalzmauer': 'b0705b 824a3a', 'Sandstein': 'c98b73 a5664f',
                   'Putz weiß': 'f5efe2 ddd1bd', 'Putz creme': 'f1e0bd d5bd92', 'Putz ocker': 'e4b565 c28c45',
                   'Putz rosa': 'e2ab95 c1816c', 'Putz blau': 'b4c6d0 8ba2b1', 'Putz grün': 'c2cca9 98a67f',
                   'Putz rot': 'b85f4b 923f34', 'Putz grau': 'd8d4ca b3ada1', 'Putz gelb': 'f0d48f d0a659',
                   'Kupfer': '7fae97 557f6d', 'Blech': '8d99a3 68737d', 'Holz': '94683f 65452a',
                   'Holz dunkel': '5d4331 3c2b20'}.items():
    tone,shade = tones.split()
    surface(name,tone,.78,texture=(shade,(3.1,3.3,3.9),.01))
for i,(tone,shade) in enumerate((('a4593e','703626'),('b26c4c','804931'),('8f4c3a','60312a'),('97674b','6b4530'),
                                ('7f5c4a','573d31'),('b97c58','8b5a3a'))):
    city_bond(surface(f'Ziegel {i}',tone,.76,texture=(shade,(2.6,2.6,2.6),.014)),course=.075)
for name in ('Granit','Granit hell','Ufermauer','Pfalzmauer'):
    city_bond(material(name),True,course=.16)
# The Minster is modelled in full metres, so its grain is coarser.
for name,tone,shade in (('Buntsandstein','b96450','87402f'),('Buntsandstein hell','cf8b71','a5624c'),
                        ('Buntsandstein dunkel','9c5243','74382d'),('Maßwerk','dea18a','b97763')):
    city_bond(surface(name,tone,.75,texture=(shade,(.16,.17,.11),.12)),True,course=1.3)
for name,tone,rough in (('Öffnung','3b2723',.9),('Tür','4a3226',.7),('Rahmen','f0e8d9',.6),
                        ('Laden grün','4f6a56',.6),('Laden braun','6c4735',.6),('Laden grau','7d8a8f',.6),
                        ('Schaum','f3f8f7',.5),('Schaum leicht','c9dadd',.5),('Schaum fein','93b7b4',.5),
                        ('Lack weiß','f5f3ec',.35),('Lack blau','27507f',.35),('Lack rot','bf3328',.4),
                        ('Lack grün','4d9a45',.35),('Lack dunkelgrün','2f6a3c',.35),('Lack schwarz','25282b',.4),
                        ('Tuch écru','f1e4c8',.8),('Tuch rot','b8473a',.8),
                        ('Roche weiß','f4f4f0',.55),('Roche Schatten','dfe1df',.6)):
    surface(name,tone,rough)
city_bond(surface('Kirchendach','9c5642',.76,texture=('6a3527',(.26,.26,.26),.1)),course=.7)
surface('Eisen','2f3035',.45,.5)
surface('Stahl','94aab0',.45,.4)
surface('Gold','d9a441',.35,.8)
surface('Rinde','75614f',.85,texture=('4d3c31',(5.,5.,2.),.01))
for name,tone in (('Geranie rot','c8283a'),('Geranie rosa','ec7f9b'),('Geranie weiß','fbf3e8')):
    foliage(name,tone)
for i,tone in enumerate(('2f4a20','47692b','628337','7f9c45','9fb253','c0c269')):
    foliage(f'Blatt {i}',tone)
scheiben = 'cool','cool','smoke','smoke','curtain','amber','honey'
for name,tone,glow in (('Schallladen','4a3230',.12),('Kirchenfenster','474b5f',.2),('Glücksrad','56516e',.45)):
    shader = surface(name,tone,.35,glow=glow).node_tree.nodes['Principled BSDF']
    shader.inputs['Emission Color'].default_value = color('ffa552')
# Floodlights, saloons and trams burn from dusk to dawn.
wache = dict(night=1.,dusk=.85,evening=.16,dawn=.4,day=.01)
for name,tone,power in (('Salon','5d707a',.8),('Wagenfenster','55646c',1.1)):
    shader = surface(name,tone,.2,.2).node_tree.nodes['Principled BSDF']
    shader.inputs['Emission Color'].default_value = color('ffbf72')
    for frame,phase in moments:
        key(shader.inputs['Emission Strength'],'default_value',power*wache[phase],frame)


def rauten(name,a,b,tones,groove=1.):
    """Glazed tiles laid in diamonds a wide and b high. They follow the eaves of any roof in object space."""
    mat = surface(name,tones[0],.42)
    nodes,link = mat.node_tree.nodes,mat.node_tree.links.new
    def math(op,*values):
        n = nodes.new('ShaderNodeMath')
        n.operation = op
        for socket,v in zip(n.inputs,values):
            if isinstance(v,(int,float)):
                socket.default_value = v
            else:
                link(v,socket)
        return n.outputs[0]
    place = nodes.new('ShaderNodeTexCoord')
    at,face = [nodes.new('ShaderNodeSeparateXYZ') for _ in range(2)]
    link(place.outputs['Object'],at.inputs[0])
    link(place.outputs['Normal'],face.inputs[0])
    turned = math('GREATER_THAN',math('ABSOLUTE',face.outputs[0]),math('ABSOLUTE',face.outputs[1]))
    along = math('ADD',math('MULTIPLY',at.outputs[1],turned),math('MULTIPLY',at.outputs[0],math('SUBTRACT',1.,turned)))
    far = 0.
    for s in (-1,1):
        t = math('FRACT',math('ADD',math('DIVIDE',along,a),math('DIVIDE',at.outputs[2],s*b)))
        edge = math('ABSOLUTE',math('SUBTRACT',t,.5))
        far = math('MAXIMUM',far,edge)
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    row = ramp.color_ramp.elements
    row[0].color,row[1].position,row[1].color = color(tones[1]),.13,color(tones[0])
    for spot,tone in ((.33,tones[2]),(.41,tones[3])):
        row.new(spot).color = color(tone)
    link(far,ramp.inputs[0])
    # Weathering and the courses of the tiles keep the pattern from looking printed.
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.4/a
    link(place.outputs['Object'],noise.inputs[0])
    wear = math('MULTIPLY_ADD',noise.outputs[0],.5,.72)
    course = math('MULTIPLY_ADD',math('LESS_THAN',math('FRACT',math('DIVIDE',at.outputs[2],.105*b)),.22),-.2*groove,1.)
    mix = nodes.new('ShaderNodeVectorMath')
    mix.operation = 'SCALE'
    link(ramp.outputs[0],mix.inputs[0])
    link(math('MULTIPLY',wear,course),mix.inputs['Scale'])
    link(mix.outputs[0],nodes['Principled BSDF'].inputs['Base Color'])


rauten('Rauten Münster',4.4,5.,('3e7258','eadfc4','8c3f2c','e3b04c'))
rauten('Rauten Kapelle',.5,.42,('3f7a58','f0dfb8','a2432e','e6b34b'),.6)
rauten('Rauten Rathaus',.8,.7,('8c3b2c','e6c65f','3f7a58','ece2cc'))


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


def fenster(f,u,z,w,h,r,detail,frame='Sandstein',laden=None):
    """Casement with a cross of glazing bars. Every pane draws its own light."""
    def shape(k):
        e = (k-1)*.4*w
        return [(u-k*w/2,z-e),(u+k*w/2,z-e),(u+k*w/2,z+h+e),(u-k*w/2,z+h+e)]
    out = .05*w
    if detail > 1:
        f.raised(shape(1.28),.09*w,frame)
        out = .1*w
    else:
        f.flat(shape(1.28),.05*w,frame)
        out = .07*w
    f.flat(shape(.94),out,r.choice(scheiben))
    if detail:
        t = .045*w
        out += .03*w
        f.flat([(u+t,z),(u+t,z+h),(u-t,z+h),(u-t,z)],out,'Rahmen')
        f.flat([(u-w/2,z+.62*h-t),(u+w/2,z+.62*h-t),(u+w/2,z+.62*h+t),(u-w/2,z+.62*h+t)],out+.002,'Rahmen')
    if laden:
        for s in (-1,1):
            c = u+s*w*.96
            f.flat([(c-.29*w,z-.04*h),(c+.29*w,z-.04*h),(c+.29*w,z+1.03*h),(c-.29*w,z+1.03*h)],out+.07*w,laden)


def kasten(b,x,d,a,w,q,z0,z1,m,floor=False,top=False):
    vs = [(*dreh(x,d,a,s*w/2,t*q/2),z) for z in (z0,z1) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    b.add(vs,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]+[(3,2,1,0)]*floor+[(4,5,6,7)]*top,m)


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


def dach(b,x,d,z,a,w,span,k,slope,m,*,walm=0.,over=.1,giebel=None):
    """Steep tiled roof with a kick at the eaves. The ridge runs along the front. Returns its height."""
    eave,knee = span+.14*k,.72*span
    zr = z+.894*span*slope+.02*k
    zk,ze = zr-knee*slope,zr-knee*slope-(eave-knee)*.62*slope
    o = w/2+over*k
    if walm >= 1:
        # Hipped on all four sides. A narrow house keeps a stump of ridge.
        e0,e1 = w/2+.14*k,max(.03,w/2-.82*span)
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


def haus(b,x,d,a,w,q,k,r,*,floors=3,wall='Putz weiß',tiles='Ziegel 0',bays=3,slope=1.2,walm=0.,rows=1,detail=2,
         laden=None,frame='Sandstein',z=0.,sockel='Putz grau',tief=.5,storey=.66,blumen=0.):
    """Basel town house. The front looks along (sin a, -cos a), k is the scale at this depth."""
    h = storey*k
    side = max(1,round(q/(.8*k)))
    kasten(b,x,d,a,w,q,z-tief,z+floors*h,wall)
    kasten(b,x,d,a,w+.05*k,q+.05*k,z-tief,z+.16*h,sockel)
    for g in range(4):
        f = Wand(b,x,d,a+g*pi/2,(w if g%2 else q)/2)
        if f.c < -.12:
            continue
        wide,n = (q,side) if g%2 else (w,bays)
        f.bar(0,z+h-.03*k,wide,.045*k,.03*k,frame)
        f.bar(0,z+floors*h-.07*k,wide,.07*k,.045*k,'Putz weiß')
        door = r.randrange(n) if not g%2 else -1
        for i in range(floors):
            for j in range(n):
                u = (j+.5-n/2)*wide/n
                if i == 0 and j == door:
                    f.flat(rund(u,z+.02*k,.38*k,.56*k,4),.035*k,frame)
                    f.flat(rund(u,z+.02*k,.28*k,.5*k,4),.042*k,'Tür')
                else:
                    fenster(f,u,z+(i+.3)*h,min(.26*k,.36*wide/n if laden else .42*wide/n),.5*h,r,detail,frame,
                            laden if i and wide/n > .62*k else None)
                    if blumen and i and detail > 1 and r.random() < blumen:
                        f.bar(u,z+(i+.3)*h-.075*k,.33*k,.05*k,.1*k,'5f7d3a',.02*k)
                        f.bar(u+.01*k,z+(i+.3)*h-.03*k,.31*k,.055*k,.115*k,r.choice(('c4303a','c4303a','e27a92')),.02*k)
    top = z+floors*h
    zr = dach(b,x,d,top,a,w,q/2,k,slope,tiles,walm=walm,giebel=wall)
    for g in (1,3) if walm < 1 else ():
        f = Wand(b,x,d,a+g*pi/2,w/2)
        if f.c > .15:
            for u in (-.36*k,.36*k):
                fenster(f,u,top+.17*k,.22*k,.34*k,r,detail,frame)
            if slope*q/2 > 1.12*k and not walm:
                fenster(f,0,top+.72*k,.16*k,.22*k,r,0,frame)
    fit = max(1,round((w-.2*k-(1.2*q/2 if walm >= 1 else 0))/((.7 if w < 4*k else 1.1)*k)))
    plan = [((.7-.23*j)*q/2,max(1,fit-j)) for j in range(rows)]
    for g in (0,1):
        f = Wand(b,x,d,a+g*pi,0)
        if f.c > -.25:
            gauben(f,zr,slope,w-(1.1*q/2 if walm >= 1 else 0),plan,k,r,detail,tiles,wall)
    for s in (-1,1):
        if r.random() < .65:
            u,v = s*w*r.uniform(.18,.3 if walm >= 1 else .38),q/2*r.uniform(-.3,.3)
            c,y = dreh(x,d,a,u,v),zr-abs(v)*slope
            b.block(*c,y+.1*k,.17*k,.17*k,.52*k,r.choice(('Ziegel 2','Putz creme','Sandstein')))
            b.block(*c,y+.38*k,.22*k,.22*k,.05*k,'Putz grau')
    return zr


# --- The Minster, in metres. u runs from the west front to the choir, v to the north ---------

def fiale(b,x,y,z,w,h,m='Buntsandstein',cap='Maßwerk'):
    """Square pinnacle with a gabled shoulder."""
    b.block(x,y,z+.22*h,w,w,.44*h,m)
    b.block(x,y,z+.45*h,1.22*w,1.22*w,.05*h,cap)
    k = .5*w
    b.add([(x-k,y-k,z+.47*h),(x+k,y-k,z+.47*h),(x+k,y+k,z+.47*h),(x-k,y+k,z+.47*h),(x,y,z+h)],
          [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],cap)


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


def sattel(b,p,q,w,z0,z1,m,first='Maßwerk'):
    """Gabled roof with its ridge from p to q, w wide at the eaves."""
    a = atan2(q[1]-p[1],q[0]-p[0])
    for s in (-1,1):
        side = [(*dreh(*e,a,0,-s*w/2),z0) for e in (p,q)]+[(*q,z1),(*p,z1)]
        b.face(side[::s],m)
    b.tube((*p,z1),(*q,z1),.16,first,n=5)


def turm(b,x,y,schaft,okt,spitze,rich,seiten):
    """One of the west towers: a square shaft, an octagon in a ring of pinnacles and a crocketed spire."""
    m = 'Buntsandstein'
    stufen = [0,.27*schaft,.5*schaft,.74*schaft,schaft]
    for i,(z0,z1) in enumerate(zip(stufen,stufen[1:])):
        w = 9.3-.2*i
        b.block(x,y,(z0+z1)/2,w,w,z1-z0,'Buntsandstein hell' if rich and i < 2 else m)
        b.block(x,y,z1,w+.8,w+.8,.55,'Maßwerk')
        for a in seiten:
            f = Wand(b,x,y,a,w/2)
            for s in (-1,1):
                f.bar(s*(w/2-.55),z0,1.1,z1-z0,.35,'Buntsandstein hell' if rich and i < 2 else m)
            if i == 3:
                maßwerk(f,0,z0+1.,3.1,z1-z0-2.2,'Schallladen',2)
            elif i == 2:
                for s in (-1,1):
                    maßwerk(f,s*1.7,z0+1.2,1.5,z1-z0-2.8,'Schallladen',1)
            elif i:
                f.flat(spitz(0,z0+2.,.9,3.6),.05,'Öffnung')
    # Gallery with openwork balustrade and corner pinnacles.
    for a in seiten:
        f = Wand(b,x,y,a,4.75)
        f.bar(0,schaft+1.45,9.4,.3,.1,'Maßwerk',-.25)
        for i in range(9):
            f.bar(-4.4+1.1*i,schaft+.25,.28,1.2,.08,'Maßwerk',-.2)
    for s in (-1,1):
        for t in (-1,1):
            fiale(b,x+s*4.,y+t*4.,schaft+.2,1.5,9.8)
            b.tube((x+s*3.6,y+t*3.6,schaft+4.4),(x+s*2.3,y+t*2.3,schaft+7.6),.22,'Maßwerk',n=4)
    z = schaft+okt
    lathe(b,x,y,[(schaft,3.75),(z,3.6)],m,8,pi/8)
    lathe(b,x,y,[(z-.3,4.15),(z+.35,4.15)],'Maßwerk',8,pi/8)
    for i in range(8):
        f = Wand(b,x,y,i*pi/4,3.38)
        if f.c > -.75 or rich:
            maßwerk(f,0,schaft+1.6,1.75,okt-2.6,'Schallladen',2)
        a = i*pi/4+pi/8
        fiale(b,x+3.85*cos(a),y+3.85*sin(a),z-1.,.62,4.6)
        f.bar(0,z+1.15,2.6,.22,.55,'Maßwerk',.3)
        for u in (-.8,0,.8):
            f.bar(u,z+.3,.2,.9,.52,'Maßwerk',.32)
    top = z+spitze
    lathe(b,x,y,[(z+.3,3.15),(top,.2)],m,8,pi/8)
    n = round(spitze/1.35)
    for i in range(1,n):
        t = i/n
        rad = 3.15+(.2-3.15)*t
        if i%4 == 0:
            lathe(b,x,y,[(z+.3+(spitze-.3)*t-.13,rad+.2),(z+.3+(spitze-.3)*t+.13,rad+.16)],'Maßwerk',8,pi/8)
        for j in range(8):
            a = j*pi/4+pi/8
            b.block(x+(rad+.16)*cos(a),y+(rad+.16)*sin(a),z+.3+(spitze-.3)*t,.42,.42,.5,'Maßwerk')
    lathe(b,x,y,[(top-.3,.25),(top+.2,.75),(top+.5,.3),(top+1.,.55),(top+1.3,.16),(top+2.2,.05)],'Maßwerk',6)


def langhaus(b):
    m = 'Buntsandstein'
    b.block(22.5,0,9.8,27.,12.4,19.6,m)
    b.block(4.5,0,12.5,8.6,12.,25.,m)
    sattel(b,(.4,0),(9.4,0),12.6,25.,34.,'Rauten Münster')
    sattel(b,(9.,0),(41.5,0),13.6,19.3,31.,'Rauten Münster')
    # Aisles with a row of chapels, under one long slope.
    for s in (1,-1):
        f = Wand(b,22.5,0,pi if s > 0 else 0,16.4)
        f.flat([(-13.5,0),(13.5,0),(13.5,9.6),(-13.5,9.6)],0,m)
        roof = [f.at(u,z,o) for u,z,o in ((-13.5,9.3,.6),(13.5,9.3,.6),(13.5,15.2,-10.2),(-13.5,15.2,-10.2))]
        b.face(roof,'Rauten Münster')
        for u in (-1,1):
            b.face([f.at(u*13.5,9.3,0),f.at(u*13.5,15.2,-10.2),f.at(u*13.5,9.3,-10.2)][::u],m)
        if s < 0:
            continue
        f.bar(0,8.9,27.,.45,.7,'Maßwerk')
        f.bar(0,.0,27.,1.1,.35,'Buntsandstein dunkel')
        for i in range(6):
            maßwerk(f,-11.25+4.5*i,2.4,2.7,5.9,lights=3)
        for i in range(7):
            u = -13.5+4.5*i
            f.bar(u,0,.95,8.4,1.5,m)
            b.add([f.at(u+v,z,o) for v in (-.475,.475) for z,o in ((8.4,1.5),(10.6,0),(8.4,0))],
                  [(0,1,4,3),(0,2,1),(3,4,5)],'Maßwerk')
        g = Wand(b,22.5,0,pi,6.2)
        g.bar(0,18.7,27.,.5,.45,'Maßwerk')
        for i in range(6):
            for v in (-.75,.75):
                maßwerk(g,-11.25+4.5*i+v,15.9,1.05,2.6,lights=1,head=rund)
            g.bar(-13.5+4.5*i,15.2,.6,3.7,.25,m)


def querhaus(b):
    """The transept. Its north gable carries the wheel of fortune above the Gallus portal."""
    m = 'Buntsandstein'
    b.block(41.5,0,9.8,11.2,38.,19.6,m)
    sattel(b,(41.5,-19.),(41.5,19.),12.4,19.3,31.,'Rauten Münster')
    for s in (1,-1):
        f = Wand(b,41.5,0,pi if s > 0 else 0,19.)
        f.flat([(-5.6,19.5),(5.6,19.5),(0,30.4)],.02,m)
        for u in (-1,1):
            f.ring([(u*6.2,19.),(0,31.3)][::u],[(u*5.2,19.),(0,29.4)][::u],.45,'Maßwerk',-.3)
        if s < 0:
            continue
        for u in (-1,1):
            f.bar(u*5.05,0,1.2,19.4,.6,m)
        f.bar(0,18.9,11.2,.5,.5,'Maßwerk')
        f.bar(0,10.2,11.2,.4,.4,'Maßwerk')
        f.flat(kreis(0,14.7,3.3,20)[:-1],.06,'Öffnung')
        f.flat(kreis(0,14.7,3.1,20)[:-1],.1,'Glücksrad')
        f.ring(kreis(0,14.7,3.75,20),kreis(0,14.7,3.05,20),.6,'Maßwerk')
        f.ring(kreis(0,14.7,.85,10),kreis(0,14.7,.4,10),.42,'Maßwerk')
        for i in range(12):
            a = i*pi/6
            c,e,k = cos(a),sin(a),.13
            f.raised([(p*c-k*q*e,14.7+p*e+k*q*c) for p,q in ((.8,-1),(3.1,-1),(3.1,1),(.8,1))],.3,'Maßwerk')
        for u in (-1.9,0,1.9):
            f.flat(rund(u,21.4,.8,2.6+(1.6 if u == 0 else 0)),.06,'Öffnung')
        f.bar(0,0,7.6,8.6,1.1,'Buntsandstein hell')
        f.bar(0,8.6,8.2,.5,1.35,'Maßwerk')
        f.flat(rund(0,.2,4.3,7.4,8),1.14,'Buntsandstein dunkel')
        f.flat(rund(0,.2,3.1,6.4,8),1.18,'Maßwerk')
        f.flat([(-1.2,.2),(1.2,.2),(1.2,4.2),(-1.2,4.2)],1.22,'Tür')
        for u in (-3.1,-2.4,2.4,3.1):
            f.bar(u,.4,.34,7.,1.4,'Maßwerk',1.1)


def chor(b):
    """High choir over a lower ambulatory, both ending in five sides of a decagon."""
    m = 'Buntsandstein'
    def rand(r,z):
        return [(47.,-r,z)]+[(57.+r*cos(a),r*sin(a),z) for a in (-pi/2+i*pi/5 for i in range(6))]+[(47.,r,z)]
    for r,z0,z1 in ((13.,0,10.4),(6.6,9.,21.6)):
        lo,hi = rand(r,z0),rand(r,z1)
        for i in range(7):
            b.face([lo[i],lo[i+1],hi[i+1],hi[i]],m)
    lo,hi = rand(13.6,10.2),rand(6.6,14.6)
    for i in range(7):
        b.face([lo[i],lo[i+1],hi[i+1],hi[i]],'Rauten Münster')
    eave = rand(7.2,21.5)
    b.face([eave[0],eave[1],(57.,0,31.),(47.,0,31.)],'Rauten Münster')
    b.face([eave[6],eave[7],(47.,0,31.),(57.,0,31.)],'Rauten Münster')
    for i in range(1,6):
        b.face([eave[i],eave[i+1],(57.,0,31.)],'Rauten Münster')
    b.tube((47.,0,31.),(57.,0,31.),.16,'Maßwerk',n=5)
    b.vertical(57.,0,31.,34.,.12,'Gold',.04,6)
    for r,z,h,w,glass in ((13.,2.6,5.4,1.7,rund),(6.6,15.,5.4,2.2,spitz)):
        chord = 2*r*sin(pi/10)
        for i in range(5):
            a = -2*pi/5+i*pi/5
            f = Wand(b,57.,0,a+pi/2,r*cos(pi/10))
            f.bar(0,z+h+1.1,chord,.45,.5,'Maßwerk')
            if f.c < -.96:
                continue
            for u in ((-1.9,1.9) if r > 10 else (0,)):
                maßwerk(f,u,z,w,h,lights=1 if r > 10 else 3,head=glass)
        for i in range(6):
            a = -pi/2+i*pi/5
            u,v = 57.+(r+.4)*cos(a),(r+.4)*sin(a)
            if r > 10:
                lathe(b,u,v,[(0,.95),(z+h+.6,.75),(z+h+2.8,.05)],m,4,a+pi/4)
            else:
                b.vertical(u,v,14.,z+h+1.4,.42,m,n=5)
                fiale(b,u,v,z+h+1.4,.75,3.8)
        f = Wand(b,52.,0,pi,r)
        f.bar(0,z+h+1.1,10.,.45,.5,'Maßwerk')
        for u in (-2.6,2.6):
            maßwerk(f,u,z,w,h,lights=1 if r > 10 else 3,head=glass)
    # Openwork parapet of the high choir.
    lo,hi = rand(6.9,22.9),rand(6.9,23.15)
    for i in range(7):
        b.face([lo[i],lo[i+1],hi[i+1],hi[i]],'Maßwerk')
        for t in (.1,.3,.5,.7,.9):
            u,v = [lo[i][k]+(lo[i+1][k]-lo[i][k])*t for k in (0,1)]
            b.vertical(u,v,21.7,22.95,.12,'Maßwerk',n=4)


# The west front stands at MÜNSTER, the choir points towards the river.
MÜNSTER, maß, achse = (7.9,12.6,1.57), .0965, atan2(-.53,-.848)


def muenster():
    parts = [city_parts() for _ in range(4)]
    langhaus(parts[0])
    querhaus(parts[0])
    chor(parts[1])
    sicht = (0,pi/2,pi)
    turm(parts[2],4.8,10.1,34.,13.,18.,True,sicht)
    turm(parts[3],4.8,-10.1,37.,10.5,15.8,False,sicht)
    for b,label in zip(parts,('Langhaus','Chor','Georgsturm','Martinsturm')):
        b.draw('Münster • '+label,*MÜNSTER,achse).scale = (maß,)*3


def am_muenster(u,v,z=0.):
    """A point by the Minster, in its own metres."""
    return *dreh(*MÜNSTER[:2],achse,u*maß,v*maß),MÜNSTER[2]+z*maß


# --- Banks, water and bridges ------------------------------------------------------------

def versatz(line,k):
    """The same line moved k metres to its left, mitred at the corners."""
    n,out = len(line),[]
    for i,(x,d) in enumerate(line):
        (p,q),(u,v) = line[max(0,i-1)],line[min(n-1,i+1)]
        sides = [(-dy/hypot(dx,dy),dx/hypot(dx,dy)) for dx,dy in ((x-p,d-q),(u-x,v-d)) if dx or dy]
        a,b = sides[0],sides[-1]
        s = 1+a[0]*b[0]+a[1]*b[1]
        out.append((x+k*(a[0]+b[0])/s,d+k*(a[1]+b[1])/s))
    return out


def schritte(line,step):
    """Points and headings at a regular step along a line."""
    out,rest = [],step/2
    for (x,d),(u,v) in zip(line,line[1:]):
        l = hypot(u-x,v-d)
        while rest < l:
            out.append((x+(u-x)*rest/l,d+(v-d)*rest/l,atan2(v-d,u-x)))
            rest += step
        rest -= l
    return out


def stueck(line,d0,d1):
    """The part of a bank between two depths."""
    return [(an(line,d0),d0)]+[p for p in line if d0 < p[1] < d1]+[(an(line,d1),d1)]


def fein(line,step):
    out = []
    for (x,d),(u,v) in zip(line,line[1:]):
        n = max(1,round(hypot(u-x,v-d)/step))
        out.extend((x+(u-x)*i/n,d+(v-d)*i/n) for i in range(n))
    return out+[line[-1]]


def profil(name,line,rows,m,step=1.1,batch=None):
    """Sweep (offset to the left, height) pairs along a line. A height may be a function of (x, d)."""
    way = fein(line,step)
    paths = []
    for o,z in rows:
        paths.append([(x,d,z(x,d) if callable(z) else z) for x,d in versatz(way,o)])
    b = batch or city_parts()
    for k,(p,q) in enumerate(zip(paths,paths[1:])):
        mat = m[k%len(m)] if isinstance(m,tuple) else m
        for i in range(len(way)-1):
            b.face([p[i],p[i+1],q[i+1],q[i]][::-1 if rows[k+1][0] < rows[k][0] else 1],mat)
    return None if batch else b.draw(name,0,0,0)


def gelaender(b,line,z,h=.2,gap=.11,m='Eisen'):
    for (x,d),(u,v) in zip(line,line[1:]):
        l = hypot(u-x,v-d)
        n = max(1,round(l/gap))
        for t,r in ((h,.012),(.2*h,.008)):
            b.tube((x,d,z+t),(u,v,z+t),r,m,n=4)
        for i in range(n+1):
            p,q = x+(u-x)*i/n,d+(v-d)*i/n
            r = .012 if i%8==0 else .005
            b.vertical(p,q,z,z+h*(1.08 if i%8==0 else 1.),r,m,n=3)


BL,BR = (-15.2,-5.5),(13.8,-12.6)
QUER = atan2(BR[1]-BL[1],BR[0]-BL[0])
LANG,BREIT = hypot(BR[0]-BL[0],BR[1]-BL[1]),2.9
MITTE = (BL[0]+BR[0])/2,(BL[1]+BR[1])/2


def bruecke(u,v=0.):
    """u along the Middle Bridge from its centre pier towards Grossbasel, v upstream."""
    return dreh(*MITTE,QUER,u,v)


def fahrbahn(u):
    return .5+.2*max(0.,1-(2*u/LANG)**2)


def mittlere_bruecke():
    """Six flat granite arches, with a seventh over the path on the Kleinbasel bank."""
    b = city_parts()
    feld = LANG/6
    bogen = [(-LANG/2+(i+.5)*feld,feld/2-.27,-.66,.86) for i in range(6)]+[(-LANG/2-1.75,1.4,-.1,.42)]
    ende = -LANG/2-3.4
    def kurve(c,half,spring,rise,k=0.,n=14):
        rad = (half*half+rise*rise)/(2*rise)
        return [(c+(half+k)*t,spring+(sqrt(max(0,rad*rad-(half*t)**2))-rad+rise)*(1+k/rise))
                for t in (-cos(pi*i/n) for i in range(n+1))]
    for s in (-1,1):
        f = Wand(b,0,0,0 if s < 0 else pi,BREIT/2)
        for c,half,spring,rise in bogen:
            bow = kurve(-s*c if s > 0 else c,half,spring,rise)
            for (u,z),(v,w) in zip(bow,bow[1:]):
                f.flat([(u,z),(v,w),(v,fahrbahn(v)),(u,fahrbahn(u))],0,'Granit')
            f.ring(kurve(-s*c if s > 0 else c,half,spring,rise,.17)[::-1],bow[::-1],.05,'Granit hell')
        for i in range(8):
            u = (-LANG/2+i*feld if i < 7 else ende+.12)*(1 if s < 0 else -1)
            w = .27 if i < 7 else .16
            f.flat([(u-w,-1.7),(u+w,-1.7),(u+w,fahrbahn(u)),(u-w,fahrbahn(u))],0,'Granit')
            if 0 < i < 6:
                # Rounded cutwater, and a pilaster that carries the lamp above it.
                nase = [(u+w*1.15*cos(pi+pi*k/8),.52*sin(pi*k/8)) for k in range(9)]
                for (p,o),(q,e) in zip(nase,nase[1:]):
                    b.face([f.at(p,-1.7,o),f.at(q,-1.7,e),f.at(q,-.42,e),f.at(p,-.42,o)],'Granit hell')
                    b.face([f.at(p,-.42,o),f.at(q,-.42,e),f.at(u,-.12,0)],'Granit hell')
                f.bar(u,-.3,.34,fahrbahn(u)+.26,.12,'Granit hell')
        n = 60
        for i in range(n):
            u,v = [(ende+(LANG/2+.3-ende)*(i+e)/n)*(1 if s < 0 else -1) for e in (0,1)]
            u,v = min(u,v),max(u,v)
            f.raised([(u,fahrbahn(u)-.13),(v,fahrbahn(v)-.13),(v,fahrbahn(v)-.03),(u,fahrbahn(u)-.03)],.1,'Granit hell')
            f.raised([(u,fahrbahn(u)-.03),(v,fahrbahn(v)-.03),(v,fahrbahn(v)+.2),(u,fahrbahn(u)+.2)],-.012,'Granit',-.1)
            f.raised([(u,fahrbahn(u)+.2),(v,fahrbahn(v)+.2),(v,fahrbahn(v)+.245),(u,fahrbahn(u)+.245)],.03,'Granit hell',-.13)
            for t in (.25,.75):
                p = u+(v-u)*t
                f.bar(p,fahrbahn(p)-.2,.07,.075,.075,'Granit hell')
    for c,half,spring,rise in bogen:
        bow = kurve(c,half,spring,rise)
        for (u,z),(v,w) in zip(bow,bow[1:]):
            b.face([(u,-BREIT/2,z),(u,BREIT/2,z),(v,BREIT/2,w),(v,-BREIT/2,w)],'Granit dunkel')
        for t in (-1,1):
            u = c+t*half
            b.face([(u,-BREIT/2,-1.7),(u,BREIT/2,-1.7),(u,BREIT/2,spring),(u,-BREIT/2,spring)][::t],'Granit dunkel')
    n = 40
    for i in range(n):
        u,v = [ende+(LANG/2+.3-ende)*(i+e)/n for e in (0,1)]
        for p,q,h,m in ((-BREIT/2+.1,-.76,.035,'Platten'),(-.76,.76,0.,'Asphalt'),(.76,BREIT/2-.1,.035,'Platten')):
            b.face([(u,p,fahrbahn(u)+h),(v,p,fahrbahn(v)+h),(v,q,fahrbahn(v)+h),(u,q,fahrbahn(u)+h)],m)
        for y in (-.76,.76):
            b.face([(u,y,fahrbahn(u)),(v,y,fahrbahn(v)),(v,y,fahrbahn(v)+.035),(u,y,fahrbahn(u)+.035)][::1 if y > 0 else -1],
                   'Granit hell')
        for y in (-.5,-.22,.22,.5):
            b.face([(u,y-.012,fahrbahn(u)+.006),(v,y-.012,fahrbahn(v)+.006),(v,y+.012,fahrbahn(v)+.006),
                    (u,y+.012,fahrbahn(u)+.006)],'Eisen')
    b.draw('Mittlere Brücke',*MITTE,0,QUER)


def kaeppelijoch():
    """The little chapel on the centre pier: red sandstone under a steep roof of coloured tiles."""
    b = city_parts()
    w,h = .92,1.05
    for z,r in ((-1.7,.86),):
        lathe(b,0,-.1,[(z,.72),(.02,.72),(.1,.8),(.2,.8)],'Granit hell',8,pi/8)
    kasten(b,0,0,0,w,w,.0,h+.2,'Buntsandstein dunkel')
    for k in range(4):
        f = Wand(b,0,0,k*pi/2,w/2)
        for s in (-1,1):
            f.bar(s*(w/2-.05),.2,.12,h-.005*(k%2),.03,'Sandstein')
        f.flat(spitz(0,.32,.42,.66),.012,'Öffnung')
        shape,rim = spitz(0,.3,.54,.76),spitz(0,.3,.42,.68)
        f.ring(shape[1:]+shape[:1],rim[1:]+rim[:1],.045,'Sandstein')
        for u in (-.12,0,.12):
            f.bar(u,.32,.016,.56,.03,'Eisen')
        f.bar(0,h+.12,w+.12,.08-.005*(k%2),.06,'Sandstein')
        # A gable on every side below the spire.
        f.raised([(-.36,h+.2),(.36,h+.2),(0,h+.74)],.05,'Sandstein',-.1)
        f.flat([(-.2,h+.25),(.2,h+.25),(0,h+.56)],.056,'Rauten Kapelle')
    frieze(b,0,0,[(h+.2,w+.14,w+.14),(h+1.62,.05,.05)],'Rauten Kapelle')
    for s,t in ((1,1),(1,-1),(-1,1),(-1,-1)):
        b.tube((s*(w/2+.07),t*(w/2+.07),h+.21),(0,0,h+1.62),.022,'Gold',n=4)
    lathe(b,0,0,[(h+1.58,.05),(h+1.66,.075),(h+1.74,.02),(h+1.98,.008)],'Gold',6)
    b.draw('Käppelijoch',*bruecke(0,BREIT/2+.42),fahrbahn(0)-.12,QUER)


def drämmli(u0,v,teile=5,low='Lack grün',high='Lack grün',sense=1):
    """A low-floor tram in the green of the city, on the rails of the bridge."""
    b = city_parts()
    for i in range(teile):
        u = u0+i*1.02
        a = atan2(fahrbahn(u+.4)-fahrbahn(u-.4),.8)
        z = fahrbahn(u)+.012
        def quad(p,q,y0,y1,h0,h1,m):
            vs = [(u+e,y,z+a*e+h) for h in (h0,h1) for e,y in ((p,y0),(q,y0),(q,y1),(p,y1))]
            b.add(vs,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],m)
        l = -.49 if i or sense > 0 else -.44
        r = .49
        quad(l,r,v-.185,v+.185,.03,.1,'Lack schwarz')
        quad(l,r,v-.19,v+.19,.1,.27,low)
        quad(l,r,v-.18,v+.18,.27,.47,'Wagenfenster')
        for e in (l+.03,-.16,.16,r-.03):
            for y in (-1,1):
                quad(e-.022,e+.022,v+y*.183-.006,v+y*.183+.006,.27,.47,'Lack schwarz')
        quad(l,r,v-.19,v+.19,.47,.56,high)
        quad(-.3,.3,v-.12,v+.12,.56,.61,'Blech')
        if i < teile-1:
            quad(.49,.53,v-.16,v+.16,.06,.5,'Lack schwarz')
        for end in ((-1,) if i == 0 else (1,) if i == teile-1 else ()):
            e = l if end < 0 else r
            quad(min(e,e+end*.05),max(e,e+end*.05),v-.165,v+.165,.06,.25,low)
            quad(min(e,e+end*.035),max(e,e+end*.035),v-.16,v+.16,.25,.46,'Wagenfenster')
            for y in (-.1,.1):
                quad(min(e+end*.05,e+end*.06),max(e+end*.05,e+end*.06),v+y-.02,v+y+.02,.14,.18,'opal')
    u,z = u0+1.02*(teile//2),fahrbahn(u0+1.02*(teile//2))
    b.tube((u-.1,v,z+.6),(u+.14,v,z+.74),.009,'Eisen',n=4)
    b.tube((u+.14,v,z+.74),(u-.02,v,z+.9),.009,'Eisen',n=4)
    b.draw('Drämmli',*MITTE,0,QUER)


def fahne(name,x,d,z,h,s,muster,a=0.,n=10):
    """A square flag on a white pole. muster gives the tone at (u, v), v from the top."""
    b = city_parts()
    b.vertical(0,0,0,h,.016,'Lack weiß',.01,6)
    b.block(0,0,h+.02,.035,.035,.035,'Gold')
    b.draw('Fahnenmast',x,d,z,a)
    b = city_parts()
    def at(i,j):
        u,v = i/n,j/n
        curl = sin(u*7.4+.7*v)+.25*sin(u*14.3-v*1.3)
        return s*(.95+.02*curl)*u+.012,.11*s*u*curl,h-.03-s*(v+u*(.05+.05*curl))
    felder = {}
    for i in range(n):
        for j in range(n):
            felder.setdefault(muster((i+.5)/n,(j+.5)/n),[]).append((i,j))
    for tone,cells in felder.items():
        spots = sorted({(i+p,j+q) for i,j in cells for p in (0,1) for q in (0,1)})
        index = {p:k for k,p in enumerate(spots)}
        b.add([at(*p) for p in spots],[tuple(index[p] for p in ((i,j),(i,j+1),(i+1,j+1),(i+1,j))) for i,j in cells],tone)
    ob = b.draw(name,x,d,z,a)
    ob['breeze'] = 1.


def stab(u,v):
    """The crosier of Basel: a crook that curls towards the pole, a knob and three prongs."""
    haken = abs(hypot(u-.41,v-.27)-.15) < .042 and not (u > .41 and v > .3)
    zinken = .64 < v < .9 and any(abs(u-.56-t*(.04+.27*sqrt(max(0,v-.66)))) < .036 for t in (-1,0,1))
    return haken or abs(u-.56) < .042 and .25 < v < .66 or abs(u-.56) < .12 and .57 < v < .65 or zinken


kreuz = lambda u,v:abs(u-.5) < .11 and abs(v-.5) < .31 or abs(v-.5) < .11 and abs(u-.5) < .31
WAPPEN = {'Schweiz': lambda u,v:'f7f4ee' if kreuz(u,v) else 'c8202c',
          'Basel-Stadt': lambda u,v:'23252a' if stab(u,v) else 'f7f4ee',
          'Zürich': lambda u,v:'f7f4ee' if u+v < 1 else '2a5fa8',
          'Bern': lambda u,v:'e8b52f' if abs(u+v-1) < .19 else 'c8202c',
          'Luzern': lambda u,v:'2a5fa8' if u < .5 else 'f7f4ee',
          'Uri': lambda u,v:'23252a' if hypot(u-.5,(v-.58)/1.15) < .2 or .16 < v < .42 and abs(abs(u-.5)-.2+.25*(v-.16)) < .05
                 else 'f0c02f',
          'Tessin': lambda u,v:'c8202c' if u < .5 else '2a5fa8',
          'Waadt': lambda u,v:'f7f4ee' if v < .5 else '2f8a4a',
          'Genf': lambda u,v:'f0c02f' if u < .5 else 'c8202c',
          'Basel-Landschaft': lambda u,v:'c8202c' if stab(1-u,v) else 'f7f4ee',
          'Zug': lambda u,v:'2a5fa8' if abs(v-.5) < .16 else 'f7f4ee',
          'Solothurn': lambda u,v:'c8202c' if v < .5 else 'f7f4ee',
          'Freiburg': lambda u,v:'23252a' if v < .5 else 'f7f4ee'}


# --- Trees, people, boats and lamps ------------------------------------------------------

kleider = 'c8503c','f0e6d2','3f6d8f','d9a23c','6f8f5a','8d6b94','2f3a4a','e3a08c'
laub,staemme = {},city_parts()
gruen = dict(platane=(1,2,3,4),linde=(0,1,2,3),kastanie=(0,1,1,2))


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


def baum(x,d,h,kind='linde',n=11,leaves=60,z=0.,group='Lime trees',size=.14):
    c = laub.setdefault(group,city_parts())
    r = Random(round(x*317)+round(d*1291))
    span = TreeSpan(x,d,z,c)
    fork = Vector((x+.03*h,d,z+.36*h))
    staemme.tube((x,d,z-.05),fork,.034*h,'Rinde',.02*h,n=6)
    for i in range(n):
        a,t = 2.4*i+r.uniform(-.2,.2),i/max(1,n-1)
        out = h*.25*sqrt(max(0.,1-(1.7*t-.62)**2))*r.uniform(.8,1.12) if t < .93 else 0.
        p = Vector((x+out*cos(a),d+out*sin(a),z+h*(.47+.4*t)))
        if i < 7:
            staemme.tube(fork,p,.013*h,'Rinde',.004*h,n=3)
        bueschel(c,p,h*r.uniform(.14,.19),r,gruen[kind],leaves,size)
    span.finish()


def leute(name,seed,groups,scale):
    strollers(name,seed,groups,kleider,scale)


laternen = city_parts()


def laterne(x,d,z=0.,h=.9,power=0.):
    """Cast-iron street lamp. All of them share one mesh, and only some carry a real light."""
    b = laternen
    lathe(b,x,d,[(z,.05*h),(z+.1*h,.034*h),(z+.2*h,.018*h),(z+.78*h,.013*h),(z+.8*h,.045*h)],'Eisen',6)
    lathe(b,x,d,[(z+.8*h,.042*h),(z+.92*h,.068*h)],'opal',6)
    lathe(b,x,d,[(z+.92*h,.08*h),(z+.97*h,.035*h),(z+h,.008*h)],'Eisen',6)
    if power:
        lamp('Laterne',xyz(x,d,z+.86*h),power,.1*h,'ffc27c')


def scheinwerfer(name,p,q,power,size,tint='ffc17c'):
    """Floodlight from p towards q, camera-local."""
    ob = lamp(name,xyz(*p),power,size,tint,xyz(*q))
    for frame,phase in moments:
        key(ob.data,'energy',power*wache[phase],frame)


def gischt(b,x,y,a,l,w,z,t=0.):
    """A sliver of foam, 2l long and 2w wide, lying along the direction a. It thins out as t goes to 1."""
    c,s = cos(a),sin(a)
    b.face([(x-l*c,y-l*s,z),(x+w*s,y-w*c,z),(x+l*c,y+l*s,z),(x-w*s,y+w*c,z)],
           ('Schaum','Schaum leicht','Schaum fein')[min(2,int(3*t))])


taschen = 'f0762a','e8452f','2b78c2','f2c230','35a56b','e2559a','2fb5c9'


def schwimmer(b,x,d,z,k,r):
    """Somebody who drifts downstream beside a floating bag with dry clothes in it."""
    a = r.uniform(0,2*pi)
    haut = r.choice(('ebad87','d99a72','c1845a','a36643'))
    lathe(b,x,d,[(z-.02*k,.07*k),(z+.05*k,.075*k),(z+.15*k,.06*k),(z+.19*k,.02*k)],haut,7)
    lathe(b,x,d,[(z+.12*k,.078*k),(z+.2*k,.045*k),(z+.215*k,.01*k)],r.choice(('49342a','322a23','c9a279','c8503c','f0e6d2')),7)
    s = .22*k
    p,q = x+s*cos(a),d+s*sin(a)
    # The bag is a fat fish with a tail fin.
    tone,t = r.choice(taschen),a+r.uniform(-.7,.7)
    rows = [(-.2,.03,.03),(-.13,.08,.07),(0.,.125,.1),(.11,.09,.075),(.17,.03,.03)]
    vs = [(p+u*k*cos(t)-w*k*sin(t)*cos(e),q+u*k*sin(t)+w*k*cos(t)*cos(e),z+.05*k+h*k*sin(e))
          for u,w,h in rows for e in (i*pi/3 for i in range(6))]
    b.add(vs,[(6*j+i,6*j+6+i,6*j+6+(i+1)%6,6*j+(i+1)%6) for j in range(4) for i in range(6)]+[(24,25,26,27,28,29)],tone)
    b.face([(p-.18*k*cos(t),q-.18*k*sin(t),z+.05*k),(p-.31*k*cos(t),q-.31*k*sin(t),z+.12*k),
            (p-.31*k*cos(t),q-.31*k*sin(t),z-.01*k)],tone)
    for i in range(3):
        e = 2.1*i+a
        gischt(b,x+.13*k*cos(e),d+.13*k*sin(e),e+1.5,.09*k,.02*k,z+.008*k+.002*i,.4)


def faehre(x,d,a,k):
    """The ferry hangs on a cable and crosses by the current alone."""
    b = city_parts()
    plan = [(-.5,-.3),(-.36,-.46),(.3,-.46),(.46,-.24),(.52,0),(.46,.24),(.3,.46),(-.36,.46),(-.5,.3)]
    l,w = 1.9*k,.62*k
    for z0,z1,s0,s1,m in ((-.1,.1,.86,.98,'Holz dunkel'),(.1,.19,.98,1.03,'Holz'),(.19,.215,1.05,1.05,'Lack weiß')):
        rings(b,[[(u*l*s,v*w*s,z*k) for u,v in plan] for z,s in ((z0,s0),(z1,s1))],m)
    b.block(-.05*l,0,.225*k,.7*l,.66*w,.02*k,'Holz')
    for s in (-1,1):
        b.block(-.05*l,s*.36*w,.3*k,.62*l,.09*w,.03*k,'Holz')
        for i in range(6):
            b.vertical((-.4+.14*i)*l,s*.44*w,.2*k,.64*k,.014*k,'Holz dunkel',n=4)
    rings(b,[[(u*l,v*w,z*k) for u,v in ((-.46,-s),(.36,-s),(.36,s),(-.46,s))] for z,s in ((.63,.54),(.68,.54),(.77,.12))],
          'Holz')
    for i in range(3):
        b.block((-.45+.32*i)*l,-.545*w,.655*k,.02*l,.012*k,.06*k,'Lack rot')
    b.vertical(.4*l,0,.2*k,1.05*k,.02*k,'Holz dunkel',n=5)
    for i,(u,v) in enumerate(((-.3,-.3),(-.18,.3),(0,-.3),(.1,.3),(.22,-.28),(.42,.12))):
        z = (.2 if i == 5 else .24)*k
        b.vertical(u*l,v*w,z,z+.2*k,.05*k,kleider[i],.06*k,n=5)
        b.vertical(u*l,v*w,z+.2*k,z+.3*k,.032*k,'d99a72',.034*k,n=5)
    b.draw('Fähre',x,d,pegel(d)+.01,a)
    return x,d,pegel(d)+1.02*k


def weidling(x,d,a,k):
    """The flat boat of the river, poled and rowed upstream along the bank by a crew of two."""
    b,z0 = city_parts(),pegel(d)
    plan = [(-.5,-.1),(-.32,-.5),(.3,-.5),(.5,-.1),(.5,.1),(.3,.5),(-.32,.5),(-.5,.1)]
    l,w = 2.7*k,.36*k
    rings(b,[[(u*l*s,v*w*s,(z+.12*u*u)*k) for u,v in plan] for z,s in ((-.04,.9),(.1,1.),(.1,.93),(.03,.88))],'Holz')
    for i,(u,m) in enumerate(((-.36,'f7f4ee'),(.3,'c8503c'))):
        s = (-1)**i
        for v in (-.05,.05):
            b.vertical(u*l+v*k,v*k,.04*k,.27*k,.028*k,'2f3a4a',.034*k,n=5)
        b.vertical(u*l,0,.27*k,.5*k,.055*k,m,.075*k,n=6)
        b.vertical(u*l,0,.5*k,.62*k,.038*k,'d99a72',.04*k,n=6)
        b.tube((u*l+.16*k,s*.06*k,.46*k),(u*l-.62*k,s*.42*k,-.06*k),.012*k,'Holz',n=4)
        b.tube((u*l,s*.05*k,.46*k),(u*l+.1*k,s*.08*k,.42*k),.02*k,m,n=4)
    b.draw('Weidling',x,d,z0+.02,a)
    c = city_parts()
    for i in range(16):
        t = i/16
        for s in (-1,1):
            gischt(c,(.42-1.3*t)*l,s*w*(.5+.9*t),pi-s*.3,.13*k,.016*k,.012,.2+t)
    c.draw('Kielwasser • Weidling',x,d,z0+.012,a)


def rumpf(b,l,w,rows):
    plan = [(-.5,-.36),(-.47,-.5),(.3,-.5),(.44,-.3),(.5,0),(.44,.3),(.3,.5),(-.47,.5),(-.5,.36)]
    for z0,z1,s0,s1,m in rows:
        rings(b,[[(u*l*s,v*w*s,z) for u,v in plan] for z,s in ((z0,s0),(z1,s1))],m)


def kielwasser(name,x,d,a,l,w,n=60,k=1.):
    b,r = city_parts(),Random(round(100*l))
    for s in (-1,1):
        for i in range(n):
            t = (i+.8*r.random())/n
            e = (1-.6*t)*r.uniform(.6,1.2)*k
            gischt(b,(.5-1.6*t)*l,s*w*(.12+1.45*t**.8)+r.uniform(-.09,.09)*t,atan2(s*w*1.2*max(t,.03)**-.2,-1.75*l),
                   .4*e,(.02+.03*t)*e,.02+.0015*(i%8),1.3*t)
    for i in range(round(1.3*n)):
        t = r.random()**1.4
        e = (1-.4*t)*r.uniform(.5,1.2)*k
        gischt(b,-.5*l-.65*l*t,w*r.uniform(-.34,.34)*(1+.5*t),r.uniform(-.14,.14),.34*e,.034*e,.02+.0002*i,t*r.uniform(.8,1.3))
    b.draw('Kielwasser • '+name,x,d,pegel(d)+.012,a)


def ausflugsschiff(x,d,a,l,k):
    """White two-deck excursion boat of the Rhine fleet."""
    b,r = city_parts(),Random(5)
    w = .2*l
    rumpf(b,l,w,((-.12*k,.12*k,.95,.985,'Lack blau'),(.12*k,.3*k,.985,1.,'Lack weiß'),(.3*k,.34*k,1.012,1.012,'Lack weiß')))
    for z,u0,u1,s in ((.34,-.45,.34,.86),(.72,-.42,.14,.8)):
        c,q = (u0+u1)/2*l,(u1-u0)*l
        b.block(c,0,(z+.17)*k,q,s*w,.26*k,'Salon')
        b.block(c,0,(z+.05)*k,q+.01,s*w+.012,.08*k,'Lack weiß')
        b.block(c,0,(z+.35)*k,q+.06*k,s*w+.1*k,.045*k,'Lack weiß')
        n = round(q/(.3*k))|1                   # Odd, so that no post hides a quarter point of the glass.
        for i in range(n+1):
            for v in (-1,1):
                b.block(c-q/2+q*i/n,v*(s*w/2+.004),(z+.2)*k,.03*k,.02*k,.26*k,'Lack weiß')
    b.block(.05*l,0,1.24*k,.09*l,.5*w,.26*k,'Salon')
    b.block(.05*l,0,1.39*k,.11*l,.56*w,.03*k,'Lack weiß')
    for i in range(16):
        u,v = (-.4+.03*i)*l,r.choice((-.24,-.1,.1,.24))*w
        b.vertical(u,v,1.09*k,1.27*k,.05*k,r.choice(kleider),.06*k,n=5)
        b.vertical(u,v,1.27*k,1.36*k,.034*k,'d99a72',.03*k,n=5)
    for v in (-1,1):
        b.tube((-.43*l,v*.4*w,1.22*k),(.0*l,v*.4*w,1.22*k),.01*k,'Eisen',n=4)
    b.vertical(-.485*l,0,.3*k,.8*k,.014*k,'Lack weiß',n=4)
    b.block(-.515*l,0,.72*k,.04*l,.008,.14*k,'Lack rot')
    b.block(0,-.505*w,.21*k,.7*l,.012,.035*k,'Lack rot')
    b.draw('Ausflugsschiff',x,d,pegel(d)+.02,a)


def frachter(x,d,a,l):
    """A Rhine barge on its way to the ports of Birsfelden, low in the water with its wheelhouse astern."""
    b,w,r = city_parts(),.115*l,Random(11)
    rumpf(b,l,w,((-.1,.06,.96,.985,'Lack schwarz'),(.06,.3,.985,1.,'Lack dunkelgrün'),(.3,.36,1.01,1.01,'Lack weiß')))
    b.block(-.02*l,0,.37,.93*l,.86*w,.02,'Blech')
    for s in (-1,1):
        b.block(.06*l,s*.36*w,.45,.68*l,.05*w,.16,'Putz grau')
    for i in range(11):
        # Hatch covers, some of them slid open over the cargo.
        u = (-.26+.064*i)*l
        if i in (4,5,8):
            b.block(u,0,.44,.06*l,.66*w,.1,'Kies')
        else:
            b.block(u,0,.55+.03*(i%2),.063*l,.78*w,.05,('Blech','Putz grau')[i%2])
    b.block(-.4*l,0,.58,.12*l,.74*w,.42,'Lack weiß')
    b.block(-.4*l,0,.62,.1*l,.75*w,.16,'Salon')
    b.block(-.375*l,0,.95,.05*l,.54*w,.32,'Lack weiß')
    b.block(-.375*l,0,1.,.052*l,.55*w,.16,'Salon')
    b.block(-.375*l,0,1.13,.062*l,.64*w,.03,'Lack weiß')
    b.vertical(-.375*l,0,1.13,1.55,.012,'Lack weiß',n=4)
    b.block(-.45*l,.18*w,.86,.4,.18,.13,'Lack rot')
    b.vertical(-.49*l,0,.36,1.1,.014,'Lack weiß',n=4)
    b.block(-.49*l-.17,0,.98,.32,.01,.24,'Lack rot')
    b.block(.46*l,0,.5,.05,.05,.26,'Lack weiß')
    b.draw('Frachtschiff',x,d,pegel(d)+.02,a)


# --- Rhine and ground --------------------------------------------------------------------

group('10  •  Rhein')


def rhein():
    """Green river water. Ripples too short for the mesh go into the normal and draw out the reflections."""
    nt = material('Fjord').node_tree
    nodes,link = nt.nodes,nt.links.new
    a,b = nodes['Color Ramp'].color_ramp.elements
    a.color,b.color = color('0f5347'),color('3f9f86')
    nodes['Principled BSDF'].inputs['Roughness'].default_value = .1
    nodes['Principled BSDF'].inputs['Metallic'].default_value = .4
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


rhein()


def strom(name,mat,d0,d1,n=46):
    m = round((d1-d0)/.42)
    def wave(i,j):
        d = d0+(d1-d0)*j/m
        a,c = an(KLEIN,d)-.5,an(GROSS,d)+.5
        x = a+(c-a)*i/n
        k = stadt.size(d)
        return xyz(x,d,pegel(d)+k*(.011*sin(1.31*x+1.9*d+.67*sin(.8*x+.9*d))+.007*sin(2.3*x+4.4*d+.7*cos(1.9*d))))
    grid_mesh(name,n,m,wave,mat)


strom('Inlet','Fjord',-66.,22.)
# Farther up the air lies on the river as it does on the city.
ferne = material('Fjord').copy()
ferne.name = 'Seine'
bd._fade(ferne,(20.,0.,70.,.3),stadt.sky)
strom('Inlet • oben',ferne,22.,66.)

group('11  •  Ufer')


def grund(name,line,side,d0,d1,mat,wide=62.,start=0.,n=26,drop=.0):
    """Ground from a bank to the edge of the scene, finer near the water."""
    m = round((d1-d0)/1.1)
    def point(i,j):
        d = d0+(d1-d0)*j/m
        x = an(line,d)+side*(start+(wide-abs(an(line,d)))*(i/n)**2)
        return xyz(x,d,boden(x,d)-drop)
    # Keep the faces upwards on both banks.
    grid_mesh(name,n,m,point if side > 0 else (lambda i,j:point(n-i,j)),mat)


def hoch(k):
    """A height that shrinks and sinks with the ground of the far city."""
    return lambda x,d:stadt.base(d)+k*stadt.size(d)


def luft(tone,**look):
    """Ground with the haze of the city around it."""
    return bd._matter(tone,stadt.haze,stadt.sky,**look)


def saum(name,line,side,d0,d1,rows,mats):
    """Hazed strips along a far bank. rows holds (offset, height above the city's ground or None for the terrain)."""
    b = city_parts()
    way = []
    for x,d,a in schritte(stueck(line,d0,d1),.8):
        k = stadt.size(d)
        way.append([(*(p := dreh(x,d,a,0,side*o*k)),stadt.base(d)+h*k if h is not None else boden(*p)-.04) for o,h in rows])
    for p,q in zip(way,way[1:]):
        for i,m in enumerate(mats):
            face = [p[i],q[i],q[i+1],p[i+1]]
            b.face(face if side < 0 else face[::-1],m)
    b.draw(name,0,0,0)


grund('Road bed',GROSS,1,-70.,15.,'Pflaster',drop=.03)
grund('Road bed',KLEIN,-1,-70.,15.,'Pflaster',start=1.4,drop=.03)
profil('Quay coping',stueck(GROSS,-70.,14.),((0.,-1.5),(0.,.36),(.06,.36),(.06,.47),(-.2,.47),(-.2,.3)),
       ('Ufermauer','Granit hell','Granit hell','Granit hell','Granit hell'))
# The long steps on the sunny bank, where the town sits on summer evenings.
stufen = []
for i in range(6):
    stufen.extend([(.02+.24*i,hoch(-1.16+.19*i)),(.02+.24*i,hoch(-1.16+.19*(i+1)))])
stufen.append((1.66,hoch(-.02)))
profil('Bank',stueck(KLEIN,-70.,19.),stufen,('Granit hell','Granit'))
profil('Gravel',stueck(KLEIN,-70.,19.),((1.6,hoch(.004)),(3.1,hoch(.004))),'Platten')
gruen_fern,weg_fern,mauer_fern = luft('687f46',shade=.7,grain=.9),luft('b9ab98',shade=.82,grain=.8,pools=.5), \
                                 luft('a98f7c',shade=.75,grain=1.3)
saum('Bank • oben',KLEIN,1,19.,66.,((0.,-1.3),(1.2,-.02),(1.8,None),(4.,None)),(gruen_fern,weg_fern,weg_fern))
saum('Bank • oben',GROSS,-1,13.6,66.,((0.,-1.3),(0.,.2),(.9,None),(1.8,None),(2.7,None),(4.2,None)),
     (mauer_fern,gruen_fern,gruen_fern,weg_fern,weg_fern))

group('12  •  Mittlere Brücke')
mittlere_bruecke()
kaeppelijoch()
drämmli(3.1,-.36)
drämmli(-11.4,.36,4)
folge = 'Genf','Schweiz','Zug','Zürich','Basel-Landschaft','Uri','Tessin','Bern','Basel-Stadt','Schweiz','Luzern','Waadt', \
        'Freiburg','Solothurn'
for i in range(14):
    u = (i-6.5)*LANG/14.
    x,d = bruecke(u,-BREIT/2+.05)
    fahne('Fahne • '+folge[i],x,d,fahrbahn(u)+.2,1.45,.6,WAPPEN[folge[i]],.12*sin(2.7*i),
          24 if folge[i] in ('Uri','Basel-Stadt','Basel-Landschaft','Bern','Zürich') else 10)
r = Random(3)
leute('Brücke • Passanten',21,[(*bruecke(u,s*r.uniform(.9,1.25)),fahrbahn(u)+.035,r.choice((1,2,2,3)))
      for s in (-1,1) for u in (r.uniform(-14.4,14.4) for _ in range(26))],.29)
for i in range(7):
    for s in (-1,1):
        if i != 3 or s < 0:
            u = max(-14.6,min(14.6,-LANG/2+LANG/6*i))
            laterne(*bruecke(u,s*(BREIT/2+.02)),fahrbahn(u)+.24,.95,17. if (i+s)%2 else 0.)


def wettsteinbruecke():
    """Three steel arches on the old stone piers, climbing towards Grossbasel."""
    (x0,d0),(x1,d1) = (-6.5,20.9),(.7,23.3)
    a,l,w = atan2(d1-d0,x1-x0),hypot(x1-x0,d1-d0),.86
    z0,z1 = boden(x0,d0)+.16,stadt.base(d1)+.92*stadt.size(d1)
    wasser = pegel(22.)
    b = city_parts()
    def bahn(u):
        return z0+(z1-z0)*u/l
    e = .55
    feld = (l-2*e)/3
    f = Wand(b,0,0,0,w/2)
    f.raised([(-.6,bahn(-.6)-.1),(l+.6,bahn(l+.6)-.1),(l+.6,bahn(l+.6)),(-.6,bahn(-.6))],.05,'Stahl',-w-.05)
    b.face([(-.6,-.36,bahn(-.6)+.008),(l+.6,-.36,bahn(l+.6)+.008),(l+.6,.36,bahn(l+.6)+.008),(-.6,.36,bahn(-.6)+.008)],'Asphalt')
    for i in range(3):
        c,h = e+(i+.5)*feld,feld/2-.1
        spring = wasser+.2
        n = 12
        def bogen(k):
            return [(c-h*t,spring+(bahn(c)-.13-spring)*(1-t*t)-k) for t in (1-2*j/n for j in range(n+1))]
        for out in (0.,-.3,-.56,-.83):
            f.ring(bogen(0.)[::-1],bogen(.09)[::-1],out,'Stahl',out-.07)
        for j in range(1,n):
            u,z = bogen(0.)[j]
            if bahn(u)-.1-z > .05:
                for out in (0.,-.83):
                    f.bar(u,z,.028,bahn(u)-.1-z,out-.02,'Stahl',out-.05)
    for i in range(4):
        u = e+i*feld
        rings(b,[[(u+p*k,q*k,z) for p,q in ((-.15,-.42),(0,-.62),(.15,-.42),(.15,.42),(0,.62),(-.15,.42))]
                 for z,k in ((wasser-.7,1.08),(wasser+.3,1.))],'Granit')
    for y in (-w/2-.03,w/2+.03):
        b.tube((-.6,y,bahn(-.6)+.13),(l+.6,y,bahn(l+.6)+.13),.009,'Eisen',n=4)
        for i in range(43):
            u = -.6+(l+1.2)*i/42
            b.vertical(u,y,bahn(u),bahn(u)+.13,.005,'Eisen',n=3)
        for i in range(6):
            u = .3+(l-.6)*i/5+(.3 if y > 0 else 0)
            b.vertical(u,y,bahn(u),bahn(u)+.52,.009,'Eisen',n=4)
            b.block(u,y,bahn(u)+.54,.05,.05,.05,'opal')
    for i in range(4):
        u = 1.5+.62*i
        z = bahn(u)
        b.block(u,-.17,z+.06,.58,.2,.1,'Lack grün')
        b.block(u,-.17,z+.17,.58,.19,.12,'Wagenfenster')
        b.block(u,-.17,z+.255,.58,.2,.05,'Lack grün')
    for u,y,m in ((.6,.17,'Lack weiß'),(4.6,-.17,'Lack rot'),(5.4,.17,'Lack blau'),(6.3,-.17,'Putz grau')):
        z = bahn(u)
        b.block(u,y,z+.055,.3,.13,.07,m)
        b.block(u,y,z+.115,.17,.12,.05,'smoke')
    bd.veil(b,stadt.air(22.)).draw('Wettsteinbrücke',x0,d0,0,a)


wettsteinbruecke()

group('13  •  Münster')
muenster()


def pfalz():
    """The terrace behind the choir, on its tall wall of red sandstone over the river."""
    b,top = city_parts(),1.6
    rand = [(2.45,5.1),(1.95,5.85),(-.7,10.15),(-1.17,13.1),(2.6,14.8),(5.2,8.)]
    b.face([(x,d,top) for x,d in rand[::-1]],'Kies')
    for i,((x,d),(u,v)) in enumerate(zip(rand[:4],rand[1:5])):
        # Seen from the water, so the wall runs downstream.
        l,a = hypot(u-x,v-d),atan2(d-v,x-u)
        f = Wand(b,(x+u)/2,(d+v)/2,a)
        f.flat([(-l/2,-1.6),(l/2,-1.6),(l/2,top),(-l/2,top)],.09,'Pfalzmauer')
        e = .004*(i%2)
        f.bar(0,top-.12-e,l+.08,.09,.15+e,'Sandstein',.05)
        f.bar(0,top-.03,l+.02,.2,.1-e,'Pfalzmauer',-.02)
        f.bar(0,top+.17,l+.06,.05+e,.13+e,'Sandstein',-.05-e)
        n = max(1,round(l/1.02))
        for j in range(n):
            p = (j+.5-n/2)*l/n
            b.add([f.at(p+s,z,o) for s in (-.13,.13) for z,o in ((-1.6,.34),(1.05,.24),(1.25,.09),(-1.6,.09))],
                  [(0,4,5,1),(1,5,6,2),(0,1,2,3),(7,6,5,4)],'Pfalzmauer')
            if n > 2 and j%2:
                f.flat(rund(p+.51*l/n,-.55,.3,.62),.095,'Öffnung')
    # Stair down to the landing of the ferry.
    f = Wand(b,.6,8.05,atan2(5.85-10.15,1.95+.7))
    for i in range(15):
        e = .005*(i%2)
        f.bar(-1.7+.14*i,-1.5,.142,2.936-.155*i,.62+e,'Pfalzmauer',.1)
        f.bar(-1.7+.14*i,1.44-.155*i,.15,.03,.65+e,'Granit hell',.1)
        f.bar(-1.7+.14*i,1.476-.155*i,.15,.155,.67+e,'Pfalzmauer',.6-e)
    b.draw('Pfalz',0,0,0)
    r = Random(9)
    for x,d in ((.75,8.75),(-.25,10.45),(.62,10.75),(-.7,11.9),(.35,12.2),(1.35,12.1),(1.1,13.5),(-.4,13.3)):
        baum(x,d,r.uniform(1.02,1.2),'kastanie',9,60,z=top,group='Chestnut canopy',size=.15)
    b = city_parts()
    for x,d,a in ((.1,9.5,.4),(.9,9.6,1.2),(1.45,10.6,.2)):
        for v,z,w in ((0,.09,.1),(-.06,.17,.02)):
            c = dreh(x,d,a,0,v)
            b.block(*c,top+z,.34,w,.02 if z < .1 else .07,'Holz')
    b.draw('Pfalz • Bänke',0,0,0)
    leute('Pfalz • Gäste',14,[(x,d,top+.005,n) for x,d,n in ((1.2,7.55,2),(.35,9.0,2),(-.35,9.85,1),(1.55,8.6,3),(2.2,6.4,2),
          (-.8,11.2,2),(.9,11.6,3))],.2)


pfalz()

group('14  •  Kleinbasel')
plots = Plots()
putze = ['Putz '+tone for tone in 'weiß weiß weiß creme creme ocker rosa blau grün gelb grau rot'.split()]
ziegel = [f'Ziegel {i}' for i in (0,0,1,1,2,3,3,4,5)]
laeden = 'Laden grün','Laden grün','Laden braun','Laden grau',None


def zeile(name,line,sign,off,seed,*,size=(1.7,2.),floors=(3,4),detail=2,ground=None,walls=None,walm=.2,rows=(1,2),
          jitter=0.,tief=.5,blumen=0.):
    """A terrace of houses beside a line. sign is 1 on its left, and they look towards the line."""
    b,r = city_parts(),Random(seed)
    s,step,wand,ton = 0.,0.,None,None
    way = fein(line,.2)
    laenge = [0.]
    for p,q in zip(way,way[1:]):
        laenge.append(laenge[-1]+hypot(q[0]-p[0],q[1]-p[1]))
    def at(s):
        i = next((i for i,l in enumerate(laenge) if l > s),len(way)-1)
        t = (s-laenge[i-1])/max(1e-6,laenge[i]-laenge[i-1])
        return [way[i-1][e]+(way[i][e]-way[i-1][e])*t for e in (0,1)]
    while True:
        step = .014-step                        # Neighbours never share a plane.
        p = at(s)
        k = geschoss(p[1])/.66
        w,q = size[0]*k*r.uniform(.78,1.24),size[1]*k*r.uniform(.94,1.06)
        rest = laenge[-1]-s
        if rest < .62*size[0]*k:
            break
        if rest < 1.62*size[0]*k:
            w = rest
        e = at(min(laenge[-1]-1e-4,s+w))
        a = atan2(e[1]-p[1],e[0]-p[0])
        x,d = dreh(*p,a,w/2,sign*(off+q/2+step+r.uniform(0,jitter)))
        z = (ground or boden)(x,d)+step
        wand = r.choice([m for m in walls or putze if m != wand])
        ton = r.choice([m for m in ziegel if m != ton])
        if plots.reserve(x,d,w-.06,q,a):
            haus(b,x,d,a+(pi if sign < 0 else 0),w-.004,q,k,r,floors=r.choice(floors),wall=wand,
                 tiles=ton,bays=max(2,round(w/(.78*k))),slope=r.uniform(1.1,1.35),
                 walm=r.choice((0,0,.35)) if r.random() > walm else 1,rows=r.choice(rows),detail=detail,
                 laden=r.choice(laeden),z=z,tief=tief,blumen=blumen)
        s += w+.004
    b.draw(name,0,0,0)


def am_ufer(line,d,off):
    """A point off metres to the right of a bank, and the heading upstream."""
    a = atan2(.4,an(line,d+.2)-an(line,d-.2))
    return *dreh(an(line,d),d,a,0,-off),a


def einzeln(name,x,d,a,w,q,k,seed,**look):
    """A single large house on a reserved plot."""
    b = city_parts()
    plots.reserve(x,d,w,q,a,fixed=True)
    haus(b,x,d,a,w,q,k,Random(seed),**look)
    b.draw(name,0,0,0)


# The inn at the bridgehead, with its terrace over the river.
x,d,a = am_ufer(KLEIN,-9.9,-4.5)
einzeln('Haus am Brückenkopf',x,d,a,4.9,2.7,.8,5,floors=4,wall='Putz weiß',tiles='Ziegel 2',bays=6,walm=1,rows=2,
        laden='Laden grau')
zeile('Unterer Rheinweg',stueck(KLEIN,-26.,-12.7),1,3.2,17,floors=(3,4),size=(1.9,2.2))
zeile('Oberer Rheinweg',stueck(KLEIN,-3.4,19.6),1,3.1,8,blumen=.22,floors=(3,4,4),walm=.12,size=(1.6,2.))
zeile('Rheingasse',stueck(KLEIN,-24.,16.),1,6.4,18,floors=(3,4),size=(1.9,2.),detail=1)
r = Random(4)
for x,d,a in schritte(versatz(stueck(KLEIN,-2.6,19.5),2.05),2.9):
    baum(x,d,geschoss(d)*r.uniform(3.2,3.9),'platane',10,64,group='Plane trees',size=.135)
for x,d,a in schritte(versatz(stueck(KLEIN,-50.,-13.),2.3),2.7):
    baum(x,d,r.uniform(2.1,2.6),'platane',12,90,group='Plane trees',size=.115)
for x,d,a in schritte(versatz(stueck(KLEIN,-24.,18.),1.75),3.5):
    if not -9. < d < -3.:
        laterne(x,d,hoch(.01)(x,d),1.5*geschoss(d),14. if len(laternen.vs)%3 else 0.)
r,gruppen = Random(6),[]
for i in range(64):
    d = r.uniform(-19.,17.5) if i%3 else r.uniform(6.,17.)
    k = r.randrange(1,6)
    x,y = dreh(*(q := am_ufer(KLEIN,d,0.))[:2],q[2],0,.14+.24*k)
    gruppen.append((x,y,hoch(-.97+.19*k)(x,y),r.choice((1,2,2,3))))
leute('Rheinbord • Gäste',31,gruppen,.23)
b = city_parts()
for i in range(7):
    # Parasols of the terrace beside the bridge.
    x,d,a = am_ufer(KLEIN,-13.2+1.02*i,-2.35-.35*(i%2))
    if d < -7.2:
        b.vertical(x,d,0,.62,.014,'Lack weiß',n=5)
        lathe(b,x,d,[(.6,.42),(.62,.42),(.8,.02)],('Tuch rot','Tuch écru')[i%2],8)
        for v in (-1,1):
            b.block(x+.22*v,d,.17,.08,.22,.02,'Holz')
        b.block(x,d,.25,.2,.2,.02,'Lack weiß')
b.draw('Terrasse',0,0,0)


def buvette(d0):
    """Summer bar on the promenade, with a string of bulbs between its poles."""
    x,d,a = am_ufer(KLEIN,d0,-2.45)
    b,z,k = city_parts(),hoch(.01)(x,d),1.5*geschoss(d0)
    b.block(0,0,.27*k,1.3*k,.6*k,.54*k,'Holz')
    b.block(0,-.31*k,.33*k,1.1*k,.012,.22*k,'honey')
    b.face([(-.78*k,-.75*k,.52*k),(.78*k,-.75*k,.52*k),(.78*k,.34*k,.72*k),(-.78*k,.34*k,.72*k)],'Tuch rot')
    b.face([(-.78*k,.34*k,.715*k),(.78*k,.34*k,.715*k),(.78*k,-.75*k,.515*k),(-.78*k,-.75*k,.515*k)],'Tuch rot')
    for i in range(4):
        u = (-2.4+1.6*i)*k
        b.vertical(u,-1.5*k,-.05,.95*k,.014*k,'Holz dunkel',n=4)
        for j in range(1,8) if i < 3 else ():
            t = j/8
            b.block(u+1.6*k*t,-1.5*k,(.93-.5*t*(1-t))*k,.035*k,.035*k,.045*k,'opal')
    for i,u in enumerate((-1.9,-1.1,1.2,2.1)):
        b.vertical(u*k,-.75*k,0,.6*k,.012*k,'Lack weiß',n=4)
        lathe(b,u*k,-.75*k,[(.57*k,.36*k),(.59*k,.36*k),(.76*k,.02*k)],('Tuch écru','Tuch rot')[i%2],8)
    b.draw('Buvette',x,d,z,a+pi)


buvette(13.4)

group('15  •  Grossbasel')
# The old university, right on the river wall, and two baroque palaces on the slope above.
x,d,a = am_ufer(GROSS,-2.7,1.16)
einzeln('Alte Universität',x,d,a+pi,4.5,1.7,.64,11,floors=5,wall='Putz weiß',tiles='Ziegel 3',bays=10,walm=1,slope=1.05,z=.42,
        laden='Laden grau')
x,d,a = am_ufer(GROSS,3.35,2.75)
einzeln('Blaues Haus',x,d,a+pi,2.35,1.35,.56,12,floors=3,wall='Putz blau',tiles='Ziegel 3',bays=6,walm=1,slope=1.15,z=1.,
        laden='Laden grün')
x,d,a = am_ufer(GROSS,5.3,2.25)
einzeln('Weißes Haus',x,d,a+pi,2.2,1.3,.55,13,floors=2,wall='Putz weiß',tiles='Ziegel 2',bays=6,walm=1,slope=1.1,z=.8,
        laden='Laden grün')


def kirche(name,x,d,z,a,l,w,h,k,*,wand='Putz creme',joche=5,turm=None,reiter=0.):
    """Parish church in metres: west front at the origin, choir at u = l. turm is (u, v, width, eaves, top)."""
    b,first,m = city_parts(),h+.95*w,'Kirchendach'
    b.block(l/2,0,h/2,l,w,h,wand)
    sattel(b,(-.4,0),(l+.2,0),w+1.6,h-.4,first,m,m)
    for u,o in ((0,-1),(l,1)):
        b.face([(u,-o*w/2,h-.3),(u,o*w/2,h-.3),(u,0,first-.5)],wand)
    r = .43*w
    lathe(b,l+.4*r,0,[(0,r),(h-.6,r)],wand,8,pi/8)
    lathe(b,l+.4*r,0,[(h-.8,1.12*r),(h+.75*w,.1)],m,8,pi/8)
    for s in (1,-1):
        f = Wand(b,l/2,0,pi if s > 0 else 0,w/2)
        for i in range(joche):
            maßwerk(f,(i+.5-joche/2)*l/joche,.2*h,.34*l/joche,.62*h)
        for i in range(joche+1):
            f.bar((i-joche/2)*l/joche,0,.9,.78*h,1.1,wand)
    for i in range(-2,3):
        f = Wand(b,l+.4*r,0,pi/2+i*pi/4,r*cos(pi/8))
        maßwerk(f,0,.2*h,.36*r,.6*h,lights=1)
    if reiter:
        u = .62*l
        lathe(b,u,0,[(first-1.5,1.3),(first+.32*reiter,1.3)],'Holz',6)
        lathe(b,u,0,[(first+.32*reiter,1.8),(first+.4*reiter,1.1),(first+reiter,.06)],'Kupfer',6)
    if turm:
        u,v,t,eaves,top = turm
        b.block(u,v,eaves/2,t,t,eaves,wand)
        for q in (.36,.68,1.):
            b.block(u,v,q*eaves,t+.8,t+.8,.5,'Sandstein')
        for g in range(4):
            f = Wand(b,u,v,g*pi/2,t/2)
            for s in (-1,1):
                f.bar(s*(t/2-.4),0,.8,eaves,.16,'Sandstein')
            maßwerk(f,0,.72*eaves,.34*t,.2*eaves,'Schallladen')
            f.flat(rund(0,.45*eaves,.16*t,.12*eaves),.05,'Öffnung')
            f.flat(kreis(0,.62*eaves,.21*t,14)[:-1],.1,'opal')
            f.ring(kreis(0,.62*eaves,.25*t,14),kreis(0,.62*eaves,.2*t,14),.2,'Gold')
            f.raised([(-t/2,eaves),(t/2,eaves),(0,eaves+.75*t)],.02,wand,-.3)
        lathe(b,u,v,[(eaves+.1,.72*t),(eaves+.28*(top-eaves),.36*t),(top,.08)],m,8,pi/8)
        b.vertical(u,v,top-.2,top+2.4,.13,'Gold',.05,5)
    b.draw(name,x,d,z,a).scale = (k,)*3


for u,v,w,l in ((12.,2.,31.,17.),):
    plots.reserve(*dreh(8.55,2.95,achse,u*.1,v*.1),w*.1,l*.1,achse,fixed=True)
kirche('St. Martin',8.55,2.95,1.57,achse,21.,10.5,10.,.1,wand='Putz weiß',joche=4,turm=(2.4,6.6,6.6,25.,45.))
zeile('Rheinsprung',stueck(GROSS,-11.7,-5.),-1,.3,31,blumen=.22,size=(1.5,2.),floors=(4,5),walm=.05,ground=lambda x,d:.42,jitter=.1,
      walls=['Putz '+t for t in 'weiß creme ocker rosa weiß gelb grün'.split()])
zeile('Rheinsprung • oben',stueck(GROSS,-.4,5.),-1,.3,36,blumen=.3,size=(1.45,1.9),floors=(3,),walm=0.,ground=lambda x,d:.42,jitter=.1,
      walls=['Putz '+t for t in 'ocker weiß rosa creme'.split()])
zeile('Martinsgasse',stueck(GROSS,-10.2,-2.),-1,2.75,33,size=(1.7,2.),floors=(3,4),walm=.1)
zeile('Stapfelberg',stueck(GROSS,-9.,-3.6),-1,5.4,34,size=(1.7,2.),floors=(3,4),walm=.1,detail=1)
# Across the square at the bridgehead.
gasse = [bruecke(LANG/2+2.1,1.55),bruecke(LANG/2+11.5,1.55)]
zeile('Eisengasse',gasse,1,.25,35,size=(1.8,2.3),floors=(4,5),walm=.1)
x,d,a = am_ufer(GROSS,-18.9,1.75)
einzeln('Grandhotel am Rhein',x,d,a+pi,6.2,2.7,.86,14,floors=5,wall='Putz creme',tiles='Ziegel 4',bays=9,walm=1,slope=1.25,rows=2)
zeile('Blumenrain',stueck(GROSS,-33.,-15.8),-1,5.,41,size=(1.9,2.4),floors=(4,5),walm=.1)
zeile('Petersgasse',stueck(GROSS,-34.,-14.),-1,8.6,42,size=(1.9,2.4),floors=(3,4),walm=.1,detail=1)
zeile('Petersberg',stueck(GROSS,-34.,-13.),-1,11.7,43,size=(1.9,2.4),floors=(4,5),walm=.1,detail=1)
plots.reserve(14.6,-38.5,7.5,3.6,2.44,fixed=True)
kirche('Predigerkirche',16.9,-40.2,.4,2.44,30.,11.,11.,.165,wand='Putz creme',joche=6,reiter=13.)
zeile('Totentanz',[(24.,-33.5),(18.6,-43.5),(17.2,-47.)],-1,.6,46,size=(1.9,2.4),floors=(3,4,5),walm=.2)
zeile('Petersgraben',[(29.,-34.5),(24.4,-43.5),(21.6,-51.),(20.4,-58.)],-1,.6,47,size=(1.9,2.4),floors=(3,4),walm=.2,detail=1)
for i,(d0,d1,off) in enumerate(((-68.,-47.5,5.9),(-68.,-46.,9.7),(-68.,-46.5,13.1),(-64.,-45.,16.9))):
    zeile(f'St. Johanns-Vorstadt {i+1}',stueck(GROSS,d0,d1),-1,off,50+i,size=(1.9,2.3),floors=(3,4),walm=.15,detail=2-(i > 1))


def rasen(name,ring,z):
    """Lawn with a low kerb."""
    b = city_parts()
    n = len(ring)
    b.face([(x,d,z) for x,d in ring],'Wiese')
    for (x,d),(u,v) in zip(ring,ring[1:]+ring[:1]):
        b.tube((x,d,z-.01),(u,v,z-.01),.035,'Granit hell',n=4)
    b.draw(name,0,0,0)


rasen('Totentanz • Rasen',[(9.3,-43.4),(12.6,-44.2),(13.6,-42.2),(11.2,-38.6),(9.6,-38.2)],.43)
rasen('Totentanz • Rasen',[(10.6,-37.6),(11.8,-37.2),(13.2,-34.9),(12.2,-33.9),(11.,-34.4)],.43)

r = Random(12)
for line,off,d0,d1,step,h in ((GROSS,-1.3,-69.,-23.,2.6,2.2),(GROSS,-3.4,-69.,-36.,2.9,2.4)):
    for x,d,a in schritte(versatz(stueck(line,d0,d1),off),step):
        baum(x,d,h*r.uniform(.9,1.12),'platane',11,64,z=.4,group='Avenue of plane trees',size=.132)
for x,d,h in ((9.9,-42.6,2.),(11.9,-43.4,2.2),(12.6,-41.8,1.9),(10.3,-39.4,2.1),(11.6,-40.6,1.8),(11.7,-36.2,1.9),(12.4,-34.6,1.7),
              (14.6,-44.4,2.),(16.4,-43.4,1.9),(8.6,-46.2,2.1),(10.6,-46.4,1.9),(13.2,-46.,1.8),(18.6,-37.6,1.8),(19.6,-35.4,1.9),(20.6,-46.6,2.),(21.4,-49.8,2.2),
              (20.2,-52.6,2.),(19.6,-56.,2.1)):
    if plots.fits(x,d,.4,.4):
        baum(x,d,h,'linde',12,80,z=.4,group='Linden canopy',size=.12)
# Small gardens and squares on the Minster hill.
for x,d,h in ((6.7,5.6,.95),(7.7,6.7,1.05),(6.9,7.4,.95),(8.9,7.6,1.1),(9.9,6.4,1.1),(8.6,5.4,1.),(10.6,8.8,1.1),(11.8,8.1,1.05),(9.6,9.6,1.15),(10.9,10.2,1.1),(12.2,9.5,1.),(9.9,11.2,1.1),(2.75,5.05,1.),
              (3.3,6.1,.95),(2.5,4.75,.8),(9.8,-.6,1.1),(10.9,1.,1.1)):
    if plots.fits(x,d,.3,.3):
        baum(x,d,h,'linde',9,54,z=boden(x,d),group='Lime trees',size=.15)
for x,d,h in ((15.,-15.6,1.7),(16.4,-14.9,1.6),(14.6,-13.9,1.5)):
    if plots.fits(x,d,.3,.3):
        baum(x,d,h,'linde',11,74,z=.4,group='Lime trees',size=.125)
leute('Münsterplatz',24,[(x,d,boden(x,d)+.005,r.choice((1,2,3))) for x,d in ((r.uniform(8.9,12.8),r.uniform(7.2,13.4)) for _ in range(20))],.2)
leute('Schifflände',23,[(14.6+r.uniform(0,6.5),-14.4+r.uniform(-1.6,.6),.4,r.choice((1,2,2,3))) for _ in range(16)] +
      [(*dreh(*(q := am_ufer(GROSS,r.uniform(-58.,-23.),r.uniform(.6,2.9)))[:2],0,0,0),.4,r.choice((1,2,3))) for _ in range(22)],.33)
for x,d,a in schritte(versatz(stueck(GROSS,-60.,-23.),-.55),4.2):
    laterne(x,d,.4,1.1,14.)

group('16  •  Fluss')
seil = [(-9.9,8.7,1.25),(-.35,9.75,1.95)]


def fluss():
    b = city_parts()
    (x,d,z),(u,v,w) = seil
    b.vertical(x,d,boden(x,d),z+.05,.035,'Holz dunkel',.025,6)
    way = [(x+(u-x)*t,d+(v-d)*t,z+(w-z)*t-1.5*t*(1-t)) for t in (i/16 for i in range(17))]
    for p,q in zip(way,way[1:]):
        b.tube(p,q,.0085,'Eisen',n=3)
    spitze = faehre(-3.7,7.6,-.28,.98)
    b.tube((spitze[0]+.7,spitze[1]-.2,spitze[2]),way[10],.006,'Eisen',n=3)
    b.block(.15,6.85,-.95,1.,.5,.1,'Holz')
    b.draw('Fährseil',0,0,0)
    faehre(5.2,-27.,.1,1.3)
    ausflugsschiff(-3.9,15.6,1.02,4.7,.6)
    kielwasser('Schiff',-3.9,15.6,1.02,4.7,.95,46,.7)
    ausflugsschiff(11.35,-20.2,1.28,7.,1.05)
    frachter(-4.6,-31.,1.02,10.5)
    kielwasser('Frachter',-4.6,-31.,1.02,10.5,1.2,90,1.25)
    weidling(-13.6,-34.5,1.2,1.2)
    weidling(-17.2,-24.6,1.2,1.1)
    weidling(-9.4,-54.5,1.25,1.35)
    r,b = Random(27),city_parts()
    # Swimmers drift down along the sunny bank, most of them in little groups.
    for x,d,n in ((-6.7,7.2,3),(-7.7,4.6,3),(-5.6,3.4,2),(-7.9,1.1,2),(-3.2,2.2,3),(-5.1,-.6,3),(-1.2,4.4,2),(-7.4,-3.2,2),
                  (-2.4,-17.,3),(-7.6,-19.5,3),(1.4,-22.5,2),(-10.6,-24.,3),(2.6,-35.,3),(-1.2,-42.5,3),(-8.8,-43.,2),(-4.4,-48.,3),
                  (-.6,-53.,2),(-11.2,-37.5,2),(-5.3,10.6,2),(-5.4,12.6,2)):
        for i in range(n):
            u,v = x+r.uniform(-.75,.75),d+(i-(n-1)/2)*r.uniform(.7,1.1)
            schwimmer(b,u,v,pegel(v)+.01,1.75*geschoss(v)+.2,r)
    b.draw('Schwimmer',0,0,0)


fluss()

group('17  •  Basel')


def rocheturm(h,l,w,oben,stufen,baender,seed):
    """White office tower. One end is upright, the other climbs like a flight of stairs."""
    b,r = city_parts(),Random(seed)
    s = h/baender
    glas = 'cool','cool','cool','smoke','smoke','amber','curtain','honey'
    for i in range(baender):
        n = min(stufen-1,int(i*stufen/baender))
        lang = l-(l-oben)*(n/max(1,stufen-1))**1.05
        c,z = lang/2-l/2,i*s
        b.block(c,0,z+.27*s,lang,w,.54*s,'Roche weiß')
        for g in range(4):
            a = g*pi/2
            wide,out = (w,lang/2) if g%2 else (lang,w/2)
            f = Wand(b,c,0,a,out-.018)
            k = max(1,round((wide-.036)/.17))
            for j in range(k):
                p,q = [(e/k-.5)*(wide-.036) for e in (j,j+1)]
                f.flat([(p,z+.54*s),(q,z+.54*s),(q,z+s),(p,z+s)],0,r.choice(glas))
    b.block(oben/2-l/2,0,h+.05,oben,w,.1,'Roche weiß')
    b.block(oben/2-l/2-.1*oben,0,h+.17,.45*oben,.5*w,.14,'Roche Schatten')
    for u in (.06,oben-.06):
        b.block(u-l/2,0,h+.13,.05,.05,.05,bd._spark('ff4a30',9.))
    return b


for x,d,top,*form in ((-8.75,48.5,.3715,1.75,.95,.46,10,27,3),(-6.05,45.,.388,1.65,.95,.42,9,23,8)):
    h = stadt.lens.at(0,top,d)[1]-boden(x,d)
    stadt.put(rocheturm(h,*form),x,d,-.873,name='Hochhaus '+'AB'[form[-1] == 8])
for x,d,h,l,w,seed in ((-7.6,41.4,.85,1.5,.6,1),(-10.6,45.2,1.1,1.6,.7,2),(-6.9,52.4,1.,1.4,.6,4),(-9.9,53.6,1.2,1.5,.7,5)):
    stadt.put(rocheturm(h,l,w,l,1,max(4,round(h/.2)),seed),x,d,-.873)
stadt.put(bd.church(2.3,1,wall='cream',roof='redtile',cap='slate',head='tent'),-9.35,20.4,2.1)
stadt.put(bd.church(3.1,1,wall='stone',roof='slate',cap='stone',head='spire'),15.4,31.,2.2)
stadt.put(bd.church(2.4,1,wall='sandstone',roof='redtile',head='needle',cap='copper'),20.6,20.,2.2)
stadt.put(bd.church(2.4,2,wall='sandstone',roof='redtile',head='spire',cap='slate'),-19.5,24.,2.2)
stadt.put(bd.skyscraper(3.4,.95,.7,style='glass'),-17.4,29.5,.5)
stadt.put(bd.skyscraper(2.5,.8,style='round',tone='8d6a55'),19.8,37.,.3)
stadt.put(bd.stadium(1.7,h=.36),3.6,52.,.3)
for x,d,h in ((-4.6,60.,.95),(-3.1,61.,1.05)):
    stadt.put(bd.crane(h,'harbour'),x,d,.6)


def stauwehr(d=56.):
    """The river power station of Birsfelden, low and white across the end of the reach."""
    x0,x1 = an(KLEIN,d)-.3,an(GROSS,d)+.3
    b,w = city_parts(),x1-x0
    b.block(0,0,.02,w,.3,.36,'Granit hell')
    for i in range(7):
        b.block((i/6-.5)*w*.98,-.02,.26,.15,.56,.62,'Roche weiß')
    b.block(0,.1,.6,w,.26,.09,'Roche weiß')
    for i in range(6):
        c = ((i+.5)/6-.5)*w*.98
        b.face([(c-.2,-.16,.2),(c+.2,-.16,.2),(c+.24,-.5,.02),(c-.24,-.5,.02)][::-1],'Schaum')
    bd.put(b,'Stauwehr',(x0+x1)/2,d,pegel(d),0.,haze=stadt.air(d))


stauwehr()


def frei(x,d):
    """Where the far city may stand."""
    a,c = links(x,d),rechts(x,d)
    if a < 0 and c < 0:
        return False
    if a > 0:
        return a > (9. if d < 16. else 1.5)
    if d < -3.:
        return c > (8.2 if d > -11. else 14.6)
    return c > (6. if d < 2. else 9.5 if d < 14. else 5. if d < 17. else 1.9)


for u,v,w,l in ((19,0,100,52),):
    stadt.reserve(*am_muenster(u,v)[:2],w*maß,l*maß,achse)
stadt.reserve(8.,3.,4.6,3.6,achse)
for line,o,d0,d1 in ((KLEIN,.95,20.,58.),(GROSS,-.75,14.5,54.),(GROSS,-1.6,24.,54.)):
    for x,d,a in schritte(versatz(stueck(line,d0,d1),o),.9):
        if stadt.rng.random() < .8:
            k = stadt.size(d)
            stadt.tree(x+stadt.rng.uniform(-.2,.2),d,stadt.rng.uniform(.24,.38)*k,boden(x,d)-.02)
stadt.fill(('old','quarter','quarter','villas'),where=frei,fit=True,drape=True,lamps=0,
           walls=('f3ead8','ead9b8','dcc3a0','f6f1e6','d3b092','cfc7b8'),
           roofs=('9c553c','86483a','ad6a4b','6f5447','8a6a55'),trees=('48683a','65813f','3a5a34','7f9049'))
stadt.stats()

group('18  •  Horizont')
bd.mountains('Alpen',[(-26,.1),(7,.1),(9.4,1.1),(11,1.55),(12.4,1.35),(14,1.95),(15.5,1.6),(17.2,2.1),(18.8,1.7),(20.6,1.95),(23,1.5),
                      (26,1.7)],d=206.,foot=.442,haze=.7,sky=.3,rugged=1.,snow=.5,seed=3,detail=.7)
bd.mountains('Tafeljura',[(-26,.9),(-14,.9),(-8,.8),(-4,.85),(-1.5,1.),(.5,.8),(3,1.15),(8,1.7),(14,1.8),(20,1.9),(26,2.1)],
             d=190.,foot=.4495,haze=.6,sky=.2,rugged=.3,seed=9,treeline=1.6,cover=('3d5560','4f6462'))
gempen = bd.hills('Gempen',[(-26,.1),(-3,.15),(-.8,.35),(.3,.72),(1.1,.5),(2.2,.8),(3.1,1.4),(3.7,1.86),(6,1.92),(10,2.05),(13.5,2.2),
                  (16,1.75),(19,1.95),(22,2.4),(26,2.5)],d=150.,foot=.4525,haze=.34)
dinkel = bd.hills('Dinkelberg',[(-26,1.35),(-21,1.7),(-16,1.7),(-12.5,1.95),(-9.4,2.05),(-7.2,1.85),(-5,1.3),(-3.4,.8),(-1.8,.4),(1,.16),
                  (26,.1)],d=140.,foot=.4535,haze=.32)


reben = bd.hills('Reben',[(-26,.35),(-19,.45),(-15.5,.95),(-13.4,1.2),(-11.4,.95),(-9.4,.5),(-7.2,.7),(-5.4,1.1),(-4.2,1.15),(-3.1,.85),
                 (-1.9,.4),(-.6,.06),(26,.02)],d=132.,foot=.4545,haze=.32,woods=('87994f','a3ab62'),canopy=0.,detail=.5)


def horizont():
    x,d,z = dinkel.crest(-8.55)
    bd.put(bd.tv_tower(3.,legs=3,pod=.5,wide=1.2,tone='a39d97'),'Sendeturm St. Chrischona',x,d,z-.12,haze=.14,paint=True)
    x,d,z = gempen.crest(4.6)
    bd.put(bd.tv_tower(.8,lattice=True),'Gempenturm',x,d,z-.05,haze=.3,paint=True)
    x,d,z = gempen.crest(.32)
    bd.put(bd.castle(.42,.7,towers=2,style='fort'),'Wartenberg',x,d,z-.05,.4,haze=.34,paint=True)
    # Pale limestone cliffs along the edge of the plateau.
    b = city_parts()
    def fels(u,t):
        p = gempen.slope(u,t)
        return p[0],p[1]-.2,p[2]
    for i in range(60):
        u,v = 3.6+.045*i,3.645+.045*i
        lo,mid = [[.05+k*sin(pi*(i+e)/60)*(.8+.3*sin(9*(i+e)/7.)) for e in (0,1)] for k in (.11,.05)]
        b.face([fels(u,lo[0]),fels(v,lo[1]),fels(v,mid[1]),fels(u,mid[0])],'9b9184')
        b.face([fels(u,mid[0]),fels(v,mid[1]),fels(v,.05),fels(u,.05)],'aca294')
    bd.put(b,'Fluh',0,0,0,haze=.48,paint=True)
    # Rows of vines run down the sunny foot of the Dinkelberg.
    b,r = city_parts(),Random(5)
    for u0,u1 in ((-15.2,-13.7),(-13.5,-12.6),(-12.4,-11.),(-6.6,-5.7),(-5.5,-4.6),(-4.45,-3.7),(-3.5,-2.6)):
        t0,t1 = r.uniform(.14,.24),.9
        for i in range(n := round((u1-u0)/.12)):
            u = u0+(u1-u0)*i/n
            way = [reben.slope(u+.12*t,t) for t in (t0+(t1-t0)*j/6 for j in range(7))]
            for p,q in zip(way,way[1:]):
                b.face([(q[0]-.035,q[1]-.12,q[2]+.03),(q[0]+.035,q[1]-.12,q[2]+.03),(p[0]+.035,p[1]-.12,p[2]+.03),
                        (p[0]-.035,p[1]-.12,p[2]+.03)],'7d9150')
    bd.put(b,'Rebzeilen',0,0,0,haze=.32,paint=True)


horizont()
sc['orbit_target'] = tuple(xyz(0,2,2.6))

for name,c in laub.items():
    c.draw(name,0,0,0)['breeze'] = .36
staemme.draw('Baumstämme',0,0,0)
laternen.draw('Laternen',0,0,0)

group('19  •  Licht')
for u,v,z,p,power,size in ((36.,42.,4.,(24.,8.,14.),62.,.5),(14.,44.,4.,(9.,10.,30.),72.,.5),(72.,28.,3.,(57.,4.,14.),46.,.4),
                           (0.,30.,40.,(4.8,10.,56.),13.,.3),(16.,-2.,36.,(5.,-9.,56.),13.,.3)):
    scheinwerfer('Münster • Licht',am_muenster(u,v,z),am_muenster(*p),power,size,'ffd29a')
for u in (-LANG/3,0.,LANG/3):
    # Wide lamps light the arches between the piers, high enough to leave no spot on the water.
    scheinwerfer('Brücke • Licht',(*bruecke(u,-BREIT/2-3.4),.5),(*bruecke(u,-BREIT/2),-.05),26.,1.1,'ffcf98')
scheinwerfer('Käppelijoch • Licht',(*bruecke(-.55,BREIT/2-1.2),fahrbahn(0)+.3),(*bruecke(0,BREIT/2+.4),fahrbahn(0)+.8),5.,.2,'ffd29a')
for x,d,z,p in ((-2.1,6.,.5,(.4,8.,.5)),(-3.3,10.4,.5,(-.9,11.6,.5)),(2.7,-1.9,.6,(4.6,.6,1.)),(5.9,-6.9,.6,(7.6,-4.,1.2))):
    scheinwerfer('Ufer • Licht',(x,d,z),p,17.,1.,'ffc58a')
for x,d in ((10.6,9.3),(12.,12.),(9.7,3.)):
    lamp('Münsterplatz • Licht',xyz(x,d,boden(x,d)+1.1),16.,.3,'ffc27c')
