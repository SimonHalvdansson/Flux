"""Brașov. The Black Church and the trumpeters' tower from the hill of the White Tower, below the wooded wall of Tâmpa.

The camera looks along 140 degrees, to the south-east, so the west and the evening sun lie on the right. White Tower 45.6429 N 25.5866 E,
Black Church 45.6410 N 25.5880 E, Council House 45.6424 N 25.5890 E, Tâmpa 45.6342 N 25.5928 E. The streets of the old town run along
46 degrees and cross the picture almost level. The church turns its long north side to us, the choir on the left and the tower on the right.

Drawn closer together than they stand: the Council House (twice as far to the left), the Orthodox church, the Black Tower, Catherine's Gate and
St Nicholas in the Schei. Postăvaru lies well outside the frame on the right. The letters on Tâmpa are 6 m tall, here about six times that.
"""
from math import acos, atan2, cos, exp, hypot, log, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 18., 226., 4.7
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import archivolt, frieze, lathe, rings, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments

plots, paint = Plots(), Random(1477)

for name,tone,shade in (
        ('Tencuială crem','f3e2bf','d5ba8b'), ('Tencuială galbenă','edcb85','cc9f53'), ('Tencuială ocru','d9a468','b27a45'),
        ('Tencuială roz','e4b09b','c1846d'), ('Tencuială verde','c3cdaa','96a47c'), ('Tencuială albastră','bccbd1','8b9ea8'),
        ('Tencuială cenușie','d3cabd','aea192'), ('Tencuială albă','f6eedf','d9ccb7'), ('Galben sfat','f2dda3','d2b06c'),
        ('Stuc','fbf3e4','e2d5bf'), ('Var','f5f0e6','d3cabb'), ('Caldarâm','a99c8c','7f7466'), ('Curte','a99c86','7f755f'),
        ('Iarbă','7f9448','56703a'), ('Alee','c9b796','a3916f')):
    surface(name,tone,.77,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Piatră neagră','706b65','423f3b'), ('Cioplitură','968e84','645d55'), ('Piatră de zid','cfc4af','9c917c'),
                        ('Piatră deschisă','d9cfbe','aea28f'), ('Stâncă','a59d90','736b61'), ('Piatră turn','7b746c','4f4a45')):
    surface(name,tone,.76,texture=(shade,(2.6,2.8,3.1),.02))
for name in ('Piatră neagră','Piatră de zid','Piatră turn'):
    city_bond(material(name),course=.155)
city_paving(material('Caldarâm'),.42,.21,.07)
# The October organ recital. Warm panes with a border of blue glass in the
# stone tracery, lit from inside as the street lamps come up.
for name,shade,glow,strength in (('Vitraliu','394c58','ffbd68',.92),('Sticlă albastră','315677','57aada',.75),
                                 ('Sticlă aurie','94653e','ffb544',1.7),('Sticlă albă','75878c','ffe3ae',1.5)):
    node = surface(name,shade,.4,texture=('232531',(3.,3.,3.),.003)).node_tree.nodes['Principled BSDF']
    node.inputs['Emission Color'].default_value = color(glow)
    for frame,phase in moments:
        key(node.inputs['Emission Strength'],'default_value',strength*dict(day=0.,evening=.22,dusk=.88,night=1.,dawn=.05)[phase],frame)
for name,tone,shade in (('Țiglă','a7694c','724739'), ('Țiglă închisă','88553f','5a3a2e'), ('Țiglă deschisă','bb845e','8c5f47'),
                        ('Țiglă veche','977560','675144'), ('Țiglă roșie','a65e44','733f2e'), ('Țiglă arsă','7f5b48','584033'),
                        ('Țiglă neagră','664a40','40302a'), ('Țiglă sfat','704a3e','493129')):
    city_bond(surface(name,tone,.74,texture=(shade,(1.2,1.4,2.1),.02)),course=.115)
surface('Smalț galben','e3b04a',.4,texture=('b98230',(3.,3.,3.),.008))
surface('Smalț negru','39332f',.4,texture=('231f1d',(3.,3.,3.),.008))
surface('Tablă','8d9a94',.5,.25,('66736f',(3.1,3.3,1.4),.012))
surface('Aur','edbd5a',.3,.65)
surface('Fier','2f3331',.45,.35)
surface('Lemn','6f4a31',.62,texture=('462c1d',(4.,4.,.6),.012))
surface('Pânză','fbf2df',.7)
surface('Lucarnă','2e2a28',.6)
city_paving(surface('Piața','d6c8b1',.74,texture=('a59885',(2.4,2.6,2.9),.012)),.62,.31,.07)
roofs = ('Țiglă','Țiglă închisă','Țiglă deschisă','Țiglă veche','Țiglă roșie','Țiglă arsă')
plasters = ('Tencuială crem','Tencuială galbenă','Tencuială ocru','Tencuială roz','Tencuială verde','Tencuială crem',
            'Tencuială albastră','Tencuială cenușie','Tencuială albă')
panes = ('cool','cool','cool','smoke','curtain','cool','honey','amber','honey','curtain')
glows = []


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


# --- The map -----------------------------------------------------------------------------
# a runs along the streets to the south-west, b across them, away from us.
grid = .07


def oras(a, b):
    return a*cos(grid)-b*sin(grid), a*sin(grid)+b*cos(grid)


def harta(x, d):
    return x*cos(grid)+d*sin(grid), d*cos(grid)-x*sin(grid)


white, black = (-6.95,-29.2), (13.8,-26.6)


def versant(x, d):
    """The slope of Warthe, from the promenade up to our feet, with a level spot for each of the two towers."""
    t = -23.9-harta(x,d)[1]
    z = .02+.135*soft(t,.6)+.1*sin(.5*x+.21*d)*min(1.,max(0.,t)/8.)
    for (a,b),h,r in ((white,1.75,2.9),(black,1.,1.9)):
        k = exp(-(hypot(x-a,d-b)/r)**4)
        z += (h-z)*k
    return z


def banda(p, a0, a1, b0, b1, z, m, step=2.):
    """A level strip between two lines of the town, in pieces that the light can be baked on."""
    n = max(1,round((a1-a0)/step))
    for i in range(n):
        u, v = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n
        p.face([(*oras(a,b),z) for a,b in ((u,b0),(v,b0),(v,b1),(u,b1))],m)


group('09  •  Pârâul Graft și promenada')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .016
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .12


def unda(i, j):
    a, b = -31.+.25*i, -22.05+1.7*j/10
    h = .008*sin(2.9*a+3.*b)+.005*sin(6.3*a-2.*b+sin(a))
    return xyz(*oras(a,b),-.14+h)


grid_mesh('Graft',248,10,unda,'Fjord')
p = city_parts()
for b in (-20.36,-22.04):
    for i in range(62):
        q = Plot(p,*oras(-30.5+i,b),0.,grid)
        q.block(0,0,-.2,1.,.2,.44,'Piatră de zid')
        q.block(0,0,.04,1.,.26,.05,'Piatră deschisă')
p.draw('Malul Graftului',0,0,0)
p = city_parts()
banda(p,-31.,31.,-20.28,-19.1,.0,'Iarbă',1.)
p.draw('Bank',0,0,0)
p = city_parts()
banda(p,-31.,31.,-23.95,-22.12,.02,'Alee',1.)
p.draw('Allée',0,0,0)
p = city_parts()
for i in range(15):
    b = -19.1+2.*i
    for a0,a1 in ((-31.,-15.),(-15.,-3.),(-3.,31.)):
        if a0 != -15. or not -7.2 < b < 4.8:
            banda(p,a0,a1,b,b+2.,0.,'Caldarâm',2.)
p.draw('Road bed',0,0,0)


def coasta(i, j):
    x = -33.+.55*i
    d = oras(x,-23.9)[1]-.55*(74-j)
    return xyz(x,d,versant(x,d))


grid_mesh('Castle hill',120,74,coasta,'Iarbă')


# --- Gothic stonework ----------------------------------------------------------------------
def cutie(q, u0, u1, v0, v1, z0, z1, m):
    q.block((u0+u1)/2,(v0+v1)/2,(z0+z1)/2,u1-u0,v1-v0,z1-z0,m)


def flach(f, u0, u1, z0, z1, y, m):
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def ogiva(u, z, w, h, n=5):
    """Outline of a pointed opening with its sill at z. The arcs are struck from the opposite corners."""
    a, s = acos(.5), z+h-w*sin(acos(.5))
    right = [(u-w/2+w*cos(a*i/n),s+w*sin(a*i/n)) for i in range(n+1)]
    return [(u-w/2,z),(u+w/2,z)]+right+[(2*u-x,y) for x,y in right[-2::-1]]


def fereastra_gotica(f, u, y, z, w, h, lights=3, glass='Vitraliu', m='Cioplitură'):
    """Glass, mullions, circles in the head, a sill and a moulding that stands out of the wall."""
    f.face([(a,y-.012,b) for a,b in ogiva(u,z,w,h)],glass)
    lines = [o[1:]+o[:1] for o in (ogiva(u,z,w,h),ogiva(u,z,w+.12,h+.09))]
    n = len(lines[0])
    f.add([(a,y-s,b) for line,s in ((0,0.),(0,.06),(1,.06),(1,0.)) for a,b in lines[line]],
          [(q*n+j,(q+1)*n+j,(q+1)*n+j+1,q*n+j+1) for q in range(3) for j in range(n-1)],m)
    foot = h-.95*w
    if glass == 'Vitraliu' and foot > .35:
        # Each lancet has a roundel framed in the blue border, and two
        # fine saddle bars. The tower's open louvres stay dark.
        for i in range(lights):
            axis = u+((i+.5)/lights-.5)*w
            r = .44*w/lights
            amber = (i+lights)%2
            flach(f,axis-r,axis+r,z+.05,z+foot,y-.016,'Sticlă albastră')
            flach(f,axis-.7*r,axis+.7*r,z+.116,z+foot-.04,y-.020,'Sticlă albă' if amber else glass)
            mid = z+.54*foot
            f.face([(axis+r*cos(a*pi/4),y-.024,mid+1.45*r*sin(a*pi/4)) for a in range(8)],
                   'Sticlă aurie' if amber else 'Sticlă albastră')
        for height in (.28,.78):
            f.block(u,y-.033,z+foot*height,w,.015,.017,'Fier')
    for i in range(1,lights):
        f.block(u+(i/lights-.5)*w,y-.026,z+foot/2+.05,.026,.028,foot+.1,m)
    for a,b,r in ((-.24*w,.12*w,.2*w),(.24*w,.12*w,.2*w),(0.,.46*w,.2*w)):
        if glass == 'Vitraliu':
            f.face([(u+a+(r-.023)*cos(t*pi/4),y-.019,z+foot+b+(r-.023)*sin(t*pi/4)) for t in range(8)],
                   'Sticlă albastră' if a else 'Sticlă aurie')
        archivolt(f,u+a,y-.036,z+foot+b,r-.02,r-.02,.022,.024,m,8,0,2*pi)
    f.block(u,y-.04,z-.03,w+.16,.1,.06,m)


def contrafort(f, u, y, w, stages, m, slope=1.2):
    """A buttress on the wall v = y. stages lists (height, projection) from the ground up."""
    o = [(y,-.1),(y-stages[0][1],-.1)]
    for (h,e),(_,g) in zip(stages,[*stages[1:],(0.,0.)]):
        o += [(y-e,h),(y-g,h+slope*(e-g))]
    n = len(o)
    f.add([(u+s*w/2,v,z) for s in (-1,1) for v,z in o],
          [tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m)


def pinaclu(q, u, v, z, w, h, m='Cioplitură'):
    """A square pinnacle with four gables and a spirelet."""
    q.block(u,v,z+.24*h,w,w,.48*h,m)
    rings(q,[[(u+a*r,v+b*r,z+t*h) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))] for t,r in ((.46,.68*w),(.52,.68*w),(.56,.42*w),(.96,.05*w))],m)
    q.block(u,v,z+.97*h,.4*w,.4*w,.05*h,m)


# --- Roofs and houses ------------------------------------------------------------------------
def acoperis(q, w, l, h, rise, m, wall, hip=0., over=.13, verge=.07, trim='Stuc', ends=(1,-1)):
    """A roof with its ridge along u over a body w x l. hip is 0 for a gable, 1 for a full hip, in between for a clipped gable."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top, r = a+verge, b+over, h-k*over, h+rise, .62*hip*l/2
    z = e+(top-e)*(1-hip)
    for s in (1,-1):
        side = [(-A,-B,e),(A,-B,e)]
        if 0 < hip < 1:
            side += [(A,-B*hip,z),(A-r,0,top),(r-A,0,top),(-A,-B*hip,z)]
        else:
            side += [(A-r,0,top),(r-A,0,top)]
        q.face([(s*u,s*v,t) for u,v,t in side],m)
        q.face([(s*u,s*v,t) for u,v,t in ((-A,-B,e-.07),(A,-B,e-.07),(A,-B,e),(-A,-B,e))],trim)
        if s not in ends:
            continue
        if hip:
            q.face([(s*u,s*v,t) for u,v,t in ((A,-B*hip,z),(A,B*hip,z),(A-r,0,top))],m)
        if hip < 1:
            y = h+rise*(1-hip)
            q.face([(s*u,s*v,t) for u,v,t in ((a,-b,h),(a,b,h),(a,b*hip,y),(a,-b*hip,y))][:4 if hip else 3],wall)
            for v in (((A,-B,e-.07),(A,-B*hip,z-.07),(A,-B*hip,z),(A,-B,e)),((A,B*hip,z-.07),(A,B,e-.07),(A,B,e),(A,B*hip,z))):
                q.face([(s*u,s*i,t) for u,i,t in v],trim)
        else:
            q.face([(s*u,s*v,t) for u,v,t in ((A,-B,e-.07),(A,B,e-.07),(A,B,e),(A,-B,e))],trim)
    q.block(0,0,top+.01,2*(A-r)-.04,.08,.05,m)


def fereastra(f, u, y, z, w, h, trim='Stuc', detail=1):
    flach(f,u-w/2-.03,u+w/2+.03,z-.03,z+h+.03,y-.012,trim)
    flach(f,u-w/2,u+w/2,z,z+h,y-.021,paint.choice(panes))
    flach(f,u-.01,u+.01,z,z+h,y-.027,trim)
    flach(f,u-w/2,u+w/2,z+.64*h-.01,z+.64*h+.01,y-.027,trim)
    if detail > 1:
        f.block(u,y-.035,z-.05,w+.12,.07,.035,trim)
        f.block(u,y-.035,z+h+.055,w+.1,.07,.04,trim)


def lucarna(q, u, b, h, k, t, w, f, wall, roof):
    """A gabled dormer on the slope above v = -b. k is the slope, t its place on the way up."""
    v = -b*(1-t)
    z, crest = h+k*(v+b), f+.5*w
    back, ridge = v+f/k, v+crest/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+crest),(u-w/2,v,z+f)],wall)
    flach(q,u-.3*w,u+.3*w,z+.16*f,z+.92*f,v-.012,paint.choice(('Lucarnă','cool','cool','honey')))
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wall)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wall)
    e, o = w/2+.045, z+f-.04
    q.face([(u+e,v-.06,o),(u+e,back,o),(u,ridge,z+crest+.02),(u,v-.06,z+crest+.02)],roof)
    q.face([(u,v-.06,z+crest+.02),(u,ridge,z+crest+.02),(u-e,back,o),(u-e,v-.06,o)],roof)


def ochi(q, u, b, h, k, t, w, roof):
    """The low eyelid that airs a Saxon loft."""
    v, r = -b*(1-t), .36*w
    z = h+k*(v+b)
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u,v,z+r)],'Lucarnă')
    for s in (-1,1):
        f = [(u,v-.03,z+r+.02),(u+s*(w/2+.03),v-.03,z),(u,v+r/k,z+r+.02)]
        q.face(f if s > 0 else f[::-1],roof)


def horn(q, u, v, z0, z1, w=.19):
    q.block(u,v,(z0+z1)/2,w,w*1.3,z1-z0,paint.choice(('brick','Tencuială albă','Tencuială cenușie','brick')))
    q.block(u,v,z1,w*1.35,w*1.65,.05,'Piatră deschisă')
    q.block(u,v,z1+.06,w*.6,w*.8,.08,'Țiglă închisă')


def casa(p, x, d, w, l, floors, turn=0., *, wall='Tencuială crem', roof='Țiglă', s=.55, rise=None, hip=0., front=False, shop=False,
         dormers=0, stacks=1, detail=1, z=0., trim='Stuc', bays=None):
    """A town house, w along the street and l deep, its front towards -v. front=True turns the gable to the street."""
    q = Plot(p,x,d,z,turn)
    n, h = bays or max(2,round(w/.54)), floors*s+.2
    q.block(0,0,h/2-.1,w,l,h+.2,wall)
    for side,facing in enumerate((cos(turn),-sin(turn),-cos(turn),sin(turn))):
        if facing < .05:
            continue
        f, across = Plot(q,0,0,0,side*pi/2), side%2 == 0
        span, y = (w,-l/2) if across else (l,-w/2)
        m = n if across else max(2,round(l/.66))
        t = span/m
        flach(f,-span/2,span/2,0.,.13,y-.014,'Piatră deschisă')
        for j in range(floors):
            for i in range(m):
                u, base = (i+.5)*t-span/2, .2+j*s
                if j == 0 and shop and side == 0:
                    flach(f,u-.43*t,u+.43*t,.02,.86*s+.1,y-.012,trim)
                    flach(f,u-.37*t,u+.37*t,.08,.78*s+.1,y-.021,paint.choice(('honey','amber','cool','honey','smoke')))
                elif j == 0 and i == m//2 and across:
                    # The gateway into the yard.
                    f.face([(a,y-.012,b) for a,b in ogiva(u,0.,min(.42,.8*t),.8*s+.12)],trim)
                    f.face([(a,y-.021,b) for a,b in ogiva(u,0.,min(.34,.66*t),.72*s+.1)],'Lemn')
                else:
                    fereastra(f,u,y,base+.17*s,min(.27,.46*t),.56*s,trim,detail)
        if floors > 1:
            f.block(0,y-.012,.2+s,span+.03,.05,.045,trim)
    q.block(0,0,h-.04,w+.09,l+.09,.08,trim)
    rise = rise or 1.12*(w if front else l)/2
    g = Plot(q,0,0,0,pi/2) if front else q
    W, L = (l,w) if front else (w,l)
    acoperis(g,W,L,h,rise,roof,wall,hip,trim=trim)
    k = 2*rise/L
    ends = ((1,cos(turn)),(-1,-cos(turn))) if front else ((1,-sin(turn)),(-1,sin(turn)))
    for e,facing in ends:
        if facing > .05 and hip < 1:
            f = Plot(g,0,0,0,(-pi/2 if front else pi/2)*e)
            for u in (-.16*L,.16*L):
                fereastra(f,u,-W/2,h+.1*rise,.18,.2*rise,trim)
            if hip < .5:
                fereastra(f,0,-W/2,h+.46*rise,.16,.16*rise,trim)
    if not front:
        for g,facing in ((q,cos(turn)),(Plot(q,0,0,0,pi),-cos(turn))):
            if facing < .05:
                continue
            room = .86*w-.6*hip*l
            count = min(dormers,int(room/.44))
            for i in range(count):
                lucarna(g,((i+.5)/count-.5)*room,l/2,h,k,.24,min(.34,.5*w/count),.2*rise,wall,roof)
            for u in paint.sample((-.34,-.12,.12,.34),2):
                ochi(g,u*(w-.8*hip*l),l/2,h,k,.6 if dormers else paint.choice((.32,.5)),.34,roof)
    for i in range(stacks):
        u, v = (.3 if i else -.32)*w*paint.uniform(.6,1.05), paint.uniform(.06,.24)*l
        if front:
            u, v = .24*w*(1 if i else -1), paint.uniform(-.3,.3)*l
        horn(q,u,v,h,h+rise+paint.uniform(.02,.22))


def sir(name, seed, a0, a1, b, way=0, *, w=(1.9,3.1), l=(2.3,2.8), floors=(2,2,3), s=.55, hips=(0.,0.,.4,.4,1.), fronts=.12, gaps=.04,
        wings=.55, shop=0., detail=1, dormers=(0,1,2,2,3), rise=1.12, tall=.24):
    """Houses side by side along the line b of the town, from a0 to a1. way=1 turns their fronts away from us."""
    r, p, a, last = Random(seed), city_parts(), a0, ('','')
    while a1-a > 1.2:
        k, m = r.uniform(*w), r.uniform(*l)
        if a1-a-k < 1.3:
            k = min(a1-a,1.25*w[1])
        x, d = oras(a+k/2,b+(m/2 if not way else -m/2))
        a += k+(r.uniform(.7,1.3) if r.random() < gaps else 0.)
        turn = grid+way*pi+r.uniform(-.012,.012)
        if not plots.fits(x,d,.86*k,.86*m,turn):
            continue
        plots.reserve(x,d,k,m,turn,fixed=True)
        last = r.choice([q for q in plasters if q != last[0]]), r.choice([q for q in roofs if q != last[1]])
        front, n = r.random() < fronts and k < 2.7, r.choice(floors)
        casa(p,x,d,k,m,n,turn,wall=last[0],roof=last[1],s=s*r.uniform(.94,1.08),front=front,hip=0. if front else r.choice(hips),
             rise=rise*(k if front else m)/2*r.uniform(.9,1.12),shop=r.random() < shop,dormers=r.choice(dormers),stacks=r.choice((1,2,2)),
             detail=detail)
        if r.random() < wings:
            # A lower wing runs back into the yard.
            i, o = r.uniform(1.,1.35), r.uniform(1.2,1.9)
            u, v = r.uniform(-.5,.5)*(k-i), (m+o)/2-.05
            u, v = x+u*cos(turn)-v*sin(turn), d+u*sin(turn)+v*cos(turn)
            if plots.fits(u,v,.8*i,.8*o,turn):
                plots.reserve(u,v,i,o,turn,fixed=True)
                casa(p,u,v,i,o,max(1,n-1),turn,wall=r.choice(plasters),roof=r.choice(roofs),s=.85*s,front=True,rise=.5*i*r.uniform(.8,1.1),
                     stacks=r.choice((0,1)))
    p.draw(name,0,0,0)


group('10  •  Biserica Neagră')
neagra = 1.75, 3.4, 0., -.18, 1.08
p = city_parts()
c = Plot(p,*neagra)  # u runs west along the nave, v south. Its north side looks at us.
stone, dressed, tiles = 'Piatră neagră', 'Cioplitură', 'Țiglă neagră'
nave, aisle, eaves, ridge = (-1.7,4.4), 1.95, 2.95, 5.95
cutie(c,*nave,-aisle,aisle,-.2,eaves,stone)
half, start = 1.3, -4.85
apse = [(start+half*cos(pi/2+i*pi/7),half*sin(pi/2+i*pi/7)) for i in range(8)]
rings(c,[[(u,v,z) for u,v in [(nave[0]+.2,-half),(nave[0]+.2,half)]+apse] for z in (-.2,eaves)],stone)
for z,o in ((.32,.05),(1.0,.03)):
    rings(c,[[(start+(u-start)*(1+o/half) if u < start else u,v*(1+o/half),t) for u,v in [(nave[0],-half),(nave[0],half)]+apse]
             for t in (z-.04,z)],dressed)
    cutie(c,nave[0]-o,nave[1],-aisle-o,aisle+o,z-.04,z,dressed)
# The great roof, hipped above the chancel arch, and the lower one of the choir with its many-sided end.
B, e = aisle+.14, eaves-.02
for s in (1,-1):
    c.face([(u,-s*v,z) for u,v,z in ((nave[0]-.12,B,e),(nave[1]+.1,B,e),(nave[1]+.1,0,ridge),(nave[0]+1.25,0,ridge))][::s],tiles)
c.face([(nave[0]-.12,B,e),(nave[0]-.12,-B,e),(nave[0]+1.25,0,ridge)],tiles)
c.block((nave[0]+1.25+nave[1]+.1)/2,0,ridge+.02,nave[1]-nave[0]-1.15,.1,.07,tiles)
cutie(c,nave[0]-.1,nave[1],-aisle-.1,aisle+.1,eaves-.13,eaves-.03,dressed)
top, r = 5.05, (half+.1)/half
edge = [(start+(u-start)*r,v*r) for u,v in apse]
tip = (start+.12,0,top)
for (a,b),(u,v) in zip(edge,edge[1:]):
    c.face([(a,b,eaves+.02),(u,v,eaves+.02),tip],tiles)
c.face([(*edge[-1],eaves+.02),(nave[0]+.6,-half*r,eaves+.02),(nave[0]+.6,0,top),tip],tiles)
c.face([(nave[0]+.6,half*r,eaves+.02),(*edge[0],eaves+.02),tip,(nave[0]+.6,0,top)],tiles)
c.block((start+.12+nave[0]+.6)/2,0,top+.02,nave[0]+.48-start,.09,.06,tiles)
k = (ridge-eaves)/aisle
for t,n in ((.16,6),(.42,5),(.67,4)):
    for i in range(n):
        u = nave[0]+.35+.9*t+(nave[1]-nave[0]-.6-.9*t)*(i+.5)/n
        lucarna(c,u,aisle,eaves,k,t,.27,.17,'Lemn',tiles)
for i in range(4):
    lucarna(c,start+.45+.78*i,half,eaves,(top-eaves)/half,.3,.24,.15,'Lemn',tiles)
# The north side: five bays between tall buttresses, a porch before the second one from the west.
bay = (nave[1]-nave[0]-.25)/5
for i in range(6):
    u = nave[0]+.1+bay*i
    contrafort(c,u,-aisle,.27,((1.3,.56),(2.3,.38)),stone)
    c.block(u,-aisle-.29,1.36,.33,.6,.05,dressed)
    pinaclu(c,u,-aisle-.17,2.5,.23,1.35)
for i in range(5):
    u = nave[0]+.1+bay*(i+.5)
    if i == 3:
        fereastra_gotica(c,u,-aisle,1.62,.56,1.1)
        cutie(c,u-.4,u+.4,-aisle-.62,-aisle,-.1,1.12,stone)
        cutie(c,u-.44,u+.44,-aisle-.06,-aisle+.1,1.05,1.57,dressed)
        g = Plot(c,u,-aisle-.31,0,pi/2)
        acoperis(g,.62,.8,1.12,.42,tiles,stone,over=.07,trim=dressed)
        f = Plot(c,u,-aisle-.62)
        f.face([(a,-.014,b) for a,b in ogiva(0,0.,.46,.92)],dressed)
        f.face([(a,-.024,b) for a,b in ogiva(0,0.,.34,.8)],'Lemn')
        pinaclu(c,u-.4,-aisle-.6,1.1,.12,.55)
        pinaclu(c,u+.4,-aisle-.6,1.1,.12,.55)
    else:
        fereastra_gotica(c,u,-aisle,.72,.6,1.98)
# The choir: slender windows, a statue on every buttress and an openwork gallery at the eaves.
for i in range(3):
    u = start+.02+1.03*i
    if i:
        contrafort(c,u,-half,.22,((1.15,.5),(2.2,.34)),stone)
        pinaclu(c,u,-half-.16,2.4,.2,1.2)
        lathe(c,u,-half-.36,[(1.42,.05),(1.62,.055),(1.76,.03),(1.8,.045),(1.86,.03)],dressed,6)
    fereastra_gotica(c,u+.515,-half,.66,.46,1.95,2)
for i in range(8):
    a = pi/2+i*pi/7
    f = Plot(c,start,0,0,a+pi/2)
    if sin(a) < .3:
        contrafort(f,0,-half,.22,((1.15,.5),(2.2,.34)),stone)
        pinaclu(f,0,-half-.16,2.4,.2,1.2)
        lathe(f,0,-half-.36,[(1.42,.05),(1.62,.055),(1.76,.03),(1.8,.045),(1.86,.03)],dressed,6)
    if i < 7 and sin(a+pi/14) < .3:
        f = Plot(c,start,0,0,a+pi/14+pi/2)
        fereastra_gotica(f,0,-half*cos(pi/14),.66,.38,1.95,2)


def balustrada(q, a, b, z, h=.3, m=dressed):
    """Rails, posts and a row of rings between two points."""
    n = max(1,round(hypot(b[0]-a[0],b[1]-a[1])/.27))
    f = Plot(q,a[0],a[1],z,atan2(b[1]-a[1],b[0]-a[0]))
    L = hypot(b[0]-a[0],b[1]-a[1])
    f.block(L/2,0,h,L,.09,.05,m)
    f.block(L/2,0,.02,L,.09,.05,m)
    for i in range(n+1):
        f.block(L*i/n,0,h/2,.035,.05,h,m)
        if i < n:
            archivolt(f,L*(i+.5)/n,-.02,h/2+.01,.07,.07,.03,.04,m,8,0,2*pi)


r = (half+.12)/half
rail = [(start+(u-start)*r,v*r) for u,v in apse]
for a,b in zip(rail,rail[1:]):
    if a[1]+b[1] < .8:
        balustrada(c,a,b,eaves+.03)
balustrada(c,rail[-1],(nave[0]-.05,-half*r),eaves+.03)
# The west front: a stump on the left of the portal and the one tower that was finished.
cutie(c,4.4,6.05,-2.2,-.55,-.2,3.2,stone)
frieze(c,5.22,-1.37,((3.14,1.85,1.85),(3.24,1.85,1.85),(4.15,.5,.1)),tiles)
cutie(c,4.4,5.85,-.6,.6,-.2,3.5,stone)
acoperis(Plot(c,5.1,0),1.5,1.3,3.5,1.15,tiles,stone,over=.05,trim=dressed)
cutie(c,4.4,6.1,.5,2.2,-.2,6.05,stone)
for z in (1.05,2.35,3.6,4.95,6.0):
    cutie(c,4.36,6.14,.46,2.24,z-.05,z+.02,dressed)
    if z < 3.4:
        cutie(c,4.4,6.09,-2.24,-.51,z-.05,z+.02,dressed)
west = Plot(c,0,0,0,pi/2)
for v in (-2.1,-.65,.62,2.08):
    contrafort(west,v,-6.05,.24,((1.3,.42),(2.5,.26)) if v < 0 else ((1.4,.42),(3.3,.28)),stone)
for u in (4.52,5.98):
    contrafort(c,u,-2.2,.24,((1.3,.42),(2.5,.26)),stone)
fereastra_gotica(west,-1.37,-6.05,1.5,.4,1.3,2)
fereastra_gotica(west,1.35,-6.1,1.4,.4,1.5,2)
fereastra_gotica(c,5.25,-2.2,1.25,.5,1.5,2)
west.face([(a,-5.864,b) for a,b in ogiva(0,0.,.8,1.35)],dressed)
west.face([(a,-5.874,b) for a,b in ogiva(0,0.,.56,1.12)],'Lemn')
fereastra_gotica(west,0.,-5.85,1.7,.62,1.6)
for f,u,y in ((Plot(c),5.25,.5),(west,1.35,-6.1)):
    for o in (-.24,.24):
        fereastra_gotica(f,u+o,y,3.85,.27,.85,1,'Lucarnă')
    fereastra_gotica(f,u,y,5.05,.24,.5,1,'Lucarnă')
for o,s in ((-.6,1),(.6,1)):
    c.block(5.25+o,.5,5.2,.12,.06,1.5,dressed)
west.block(1.35,-6.2,5.0,1.3,.3,.06,dressed)
balustrada(west,(.7,-6.32),(2.0,-6.32),5.02,.24)
west.face([(1.35+.3*cos(2*pi*i/18),-6.13,5.6+.3*sin(2*pi*i/18)) for i in range(18)],'Var')
archivolt(west,1.35,-6.15,5.6,.28,.28,.05,.05,'Aur',18,0,2*pi)
rings(c,[[(5.25+a*r,1.35+b*r,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
         for z,r in ((6.02,.98),(6.1,.98),(6.35,.84),(6.8,.66),(8.3,.1),(8.42,.04))],tiles)
c.vertical(5.25,1.35,8.3,9.05,.02,'Aur',.012,6)
lathe(c,5.25,1.35,[(8.5,.02),(8.56,.075),(8.63,.09),(8.7,.075),(8.76,.02)],'Aur',10)
c.block(5.25,1.35,8.93,.2,.02,.03,'Aur')
p.draw('Biserica Neagră',0,0,0)
plots.reserve(neagra[0]+.1,neagra[1],14.2,5.8,neagra[3],fixed=True)


group('11  •  Casa Sfatului')
sfat = *oras(-7.,-.8), 0., grid
p = city_parts()
q = Plot(p,*sfat)
w, l, h = 3.5, 2.8, 2.05
q.block(0,0,h/2-.05,w,l,h+.1,'Galben sfat')
for side,facing in enumerate((cos(grid),-sin(grid),-cos(grid),sin(grid))):
    if facing < .05:
        continue
    f, across = Plot(q,0,0,0,side*pi/2), side%2 == 0
    span, y, n = (w,-l/2,7) if across else (l,-w/2,5)
    flach(f,-span/2,span/2,0.,.16,y-.014,'Piatră deschisă')
    for j in range(2):
        for i in range(n):
            u = (i+.5)*span/n-span/2
            if across and abs(u) < .6:
                continue
            fereastra(f,u,y,.32+.95*j,.24,.52,'Stuc',2)
    f.block(0,y-.02,1.08,span+.04,.06,.06,'Stuc')
    for s in (-1,1):
        f.block(s*(span/2-.08),y-.012,h/2,.16,.05,h,'Stuc')
q.block(0,0,h,w+.18,l+.18,.12,'Stuc')
acoperis(q,w,l,h+.05,1.35,'Țiglă sfat','Galben sfat',1.,over=.12)
for i,u in enumerate((-1.05,1.05)):
    lucarna(q,u,l/2,h+.05,2*1.35/l,.22,.34,.26,'Galben sfat','Țiglă sfat')
# The projecting centre with its portal, the loggia and the crown on the coat of arms.
cutie(q,-.68,.68,-l/2-.2,-l/2+.1,0.,2.03,'Galben sfat')
f = Plot(q,0,-l/2-.2)
for u in (-.42,0.,.42):
    f.face([(a,-.012,b) for a,b in [(u-.15,1.2),(u+.15,1.2)]+[(u+.15*cos(pi*i/8),1.62+.15*sin(pi*i/8)) for i in range(9)]],'smoke')
    archivolt(f,u,-.03,1.62,.15,.15,.04,.05,'Stuc',8)
for u in (-.63,-.21,.21,.63):
    f.vertical(u,-.05,1.2,1.62,.032,'Stuc',n=8)
f.block(0,-.05,1.16,1.44,.14,.07,'Stuc')
f.face([(a,-.012,b) for a,b in [(-.24,0.),(.24,0.)]+[(.24*cos(pi*i/8),.62+.24*sin(pi*i/8)) for i in range(9)]],'Stuc')
f.face([(a,-.022,b) for a,b in [(-.17,0.),(.17,0.)]+[(.17*cos(pi*i/8),.6+.17*sin(pi*i/8)) for i in range(9)]],'Lemn')
f.block(0,.08,2.0,1.46,.34,.07,'Stuc')
outline = [(-.68,2.03),(.68,2.03),(.62,2.3),(.42,2.4),(.36,2.68),(.16,2.8),(0,2.92),(-.16,2.8),(-.36,2.68),(-.42,2.4),(-.62,2.3)]
f.add([(u,y,z) for y in (0.,.3) for u,z in outline],[tuple(range(11)),tuple(range(21,10,-1))]+
      [(i,i+11,(i+1)%11+11,(i+1)%11) for i in range(11)],'Galben sfat')
f.face([(.17*sin(2*pi*i/14),-.014,2.44+.21*cos(2*pi*i/14)) for i in range(14)][::-1],'Stuc')
f.face([(.1*sin(2*pi*i/10),-.024,2.43+.13*cos(2*pi*i/10)) for i in range(10)][::-1],'Aur')
# The tower from which the trumpeters played.
t = Plot(q,0,.42)
k = .66
t.block(0,0,2.9,2*k,2*k,5.8,'Galben sfat')
for z in (3.3,4.35):
    t.block(0,0,z,2*k+.1,2*k+.1,.07,'Stuc')
for side,facing in enumerate((1.,-.07,-1.,.07)):
    if facing < .05:
        continue
    g = Plot(t,0,0,0,side*pi/2)
    for s in (-1,1):
        g.block(s*(k-.07),-k-.01,4.05,.14,.05,3.4,'Stuc')
    fereastra(g,0,-k,3.5,.22,.5,'Stuc',2)
    fereastra(g,0,-k,4.48,.24,.4,'Stuc',2)
    g.face([(.29*cos(2*pi*i/20),-k-.03,5.45+.29*sin(2*pi*i/20)) for i in range(20)],'Var')
    archivolt(g,0,-k-.05,5.45,.27,.27,.05,.05,'Aur',18,0,2*pi)
    g.block(0,-k-.045,5.53,.025,.012,.19,'Fier')
    g.block(.06,-k-.045,5.45,.14,.012,.025,'Fier')
t.block(0,0,5.0,2*k+.44,2*k+.44,.08,'Lemn')
for s in (-1,1):
    for a,b in (((-k-.2,s*(k+.2)),(k+.2,s*(k+.2))),((s*(k+.2),-k-.2),(s*(k+.2),k+.2))):
        g = Plot(t,*a,5.04,atan2(b[1]-a[1],b[0]-a[0]))
        L = 2*k+.4
        g.block(L/2,0,.22,L,.05,.04,'Lemn')
        for i in range(12):
            g.block(L*i/11,0,.1,.03,.03,.22,'Lemn')
t.block(0,0,5.82,2*k+.2,2*k+.2,.1,'Stuc')
rows, base, peak = 9, 5.87, 7.75
for side in range(4):
    g = Plot(t,0,0,0,side*pi/2)
    for j in range(rows):
        z0, z1 = base+(peak-base)*j/rows, base+(peak-base)*(j+1)/rows
        r0, r1 = ((k+.17)*(1-(j+o)/rows)**.94 for o in (0,1))
        n = max(1,round(8*(1-j/rows)))
        for i in range(n):
            u, v = 2*i/n-1, 2*(i+1)/n-1
            tone = 'Smalț galben' if (i+j)%4 == 0 or (i-j)%4 == 0 else 'Smalț negru'
            pts = [(u*r0,-r0,z0),(v*r0,-r0,z0),(v*r1,-r1,z1),(u*r1,-r1,z1)]
            g.face(pts if j < rows-1 else pts[:2]+[(0,0,peak)],tone)
for a in (-1,1):
    for b in (-1,1):
        rings(t,[[(a*k+u*r,b*k+v*r,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,r in ((5.87,.13),(6.2,.13),(6.62,.015))],'Smalț negru')
t.vertical(0,0,7.65,8.3,.02,'Aur',.01,6)
lathe(t,0,0,[(7.8,.02),(7.86,.07),(7.92,.02)],'Aur',8)
p.draw('Casa Sfatului',0,0,0)
plots.reserve(sfat[0],sfat[1],4.6,4.4,grid,fixed=True)


group('12  •  Piața Sfatului')
p = city_parts()
banda(p,-15.,-3.,-7.1,4.9,0.,'Piața',1.5)
p.draw('Piața Sfatului',0,0,0)
plots.reserve(*oras(-9.,-1.1),12.,12.,grid,fixed=True)
plots.reserve(*oras(3.4,-3.),14.,6.6,grid,fixed=True)
plots.reserve(*oras(-6.9,-14.),2.7,13.,grid,fixed=True)
r, p = Random(31), city_parts()
a = -15.2
for i,(w,floors,front) in enumerate(((2.6,3,False),(2.1,3,True),(3.,3,False),(2.3,4,True),(2.7,3,False))):
    # The merchants' houses on the far side. Their fronts look at us across the square.
    x, d = oras(a+w/2,4.95+1.35)
    casa(p,x,d,w-.02,2.7,floors,grid,wall=('Tencuială ocru','Tencuială crem','Tencuială verde','Tencuială albă','Tencuială roz')[i],
         roof=roofs[(2*i+1)%6],s=.55,front=front,hip=0. if front else .4,shop=True,detail=2,dormers=0 if front else 3,stacks=2)
    plots.reserve(x,d,w,2.7,grid,fixed=True)
    a += w
b = -6.5
for i,(w,floors) in enumerate(((2.5,3),(2.9,3),(2.3,2),(2.8,3))):
    x, d = oras(-15.05-1.3,b+w/2)
    casa(p,x,d,w-.02,2.6,floors,grid+pi/2,wall=('Tencuială albastră','Tencuială galbenă','Tencuială cenușie','Tencuială crem')[i],
         roof=roofs[(3*i+2)%6],hip=(0.,.4,1.,.4)[i],shop=True,dormers=2,stacks=1,rise=1.38+.09*((3*i)%4))
    plots.reserve(x,d,2.6,w,grid,fixed=True)
    b += w
p.draw('Casele din piață',0,0,0)

p = city_parts()
x, d = oras(-11.6,-4.2)
fountain = x, d
lathe(p,x,d,[(0.,.95),(.09,.95),(.1,.82),(.3,.82),(.34,.88),(.38,.88)],'Piatră deschisă',16)
p.face([(x+.76*cos(2*pi*i/16),d+.76*sin(2*pi*i/16),.385) for i in range(16)],'Fjord')
lathe(p,x,d,[(.38,.2),(.55,.09),(.8,.08),(.84,.36),(.89,.38),(.9,.1),(1.15,.05),(1.2,.13),(1.26,.03)],'Piatră deschisă',12)
for i in range(9):
    a, b = (-14.+1.05*i,3.5) if i < 6 else (-13.9,-3.+1.7*(i-6))
    x, d = oras(a+r.uniform(-.12,.12),b+r.uniform(-.2,.2))
    p.vertical(x,d,0.,.78,.018,'Lemn',n=5)
    lathe(p,x,d,[(.66,.44),(.69,.44),(.86,.02)],('Pânză','Pânză','Țiglă roșie')[i%3],8)
    for u,v in ((-.24,-.1),(.22,.14)):
        p.vertical(x+u,d+v,0.,.2,.02,'Fier',n=4)
        p.vertical(x+u,d+v,.2,.22,.1,'Pânză',n=7)
p.draw('Fântâna și terasele',0,0,0)


group('13  •  Orașul vechi')
streets = ((-30.,-19.9),(-18.4,-8.3),(-5.5,10.3),(11.9,30.))
for i,(a0,a1) in enumerate(streets):
    sir(f'După Ziduri {i}',100+i,a0,a1,-17.8,floors=(2,2,2,3))
    sir(f'Strada Barițiu {i}',120+i,a0,a1,-10.2,1,floors=(2,2,3,3) if i != 2 else (2,2,2))
sir('Curtea bisericii',140,-4.3,10.2,-8.8,floors=(1,1,2),s=.5,l=(1.9,2.2),wings=0.,dormers=(0,1,2),rise=1.05)
sir('Strada Mureșenilor 0',150,-30.,-17.9,-8.8,floors=(2,2,3))
sir('Strada Mureșenilor 1',151,11.9,30.,-8.8,floors=(2,2,3))
for i,(a0,a1) in enumerate(((-30.,-23.6),(11.9,30.))):
    sir(f'Strada Hirscher {i}',160+i,a0,a1,-1.9,1,floors=(2,3,3))
    sir(f'Strada Castelului {i}',170+i,a0,a1,-.4,floors=(2,2,3))
sir('Strada Republicii 0',180,-30.,-18.,6.8,1,floors=(2,3,3))
sir('Strada Republicii 1',181,11.9,30.,6.8,1,floors=(2,3,3))

# The Orthodox church of 1896 stands in a yard behind the houses of the square.
p = city_parts()
q = Plot(p,*oras(-20.6,-2.6),0.,grid-.12)


def dungi(q, u0, u1, v0, v1, z0, z1, n):
    """Byzantine walls: courses of brick between bands of plaster."""
    for i in range(n):
        a, b = z0+(z1-z0)*i/n, z0+(z1-z0)*(i+1)/n
        o = .012 if i%2 else 0.
        cutie(q,u0-o,u1+o,v0-o,v1+o,a,b,'Țiglă roșie' if i%2 else 'Tencuială crem')


def cupola(q, u, v, z, r, h, cap='Tablă', n=16):
    """A drum with arched lights under a dome and a gilded cross."""
    lathe(q,u,v,[(z,r),(z+h,r),(z+h+.01,1.12*r),(z+h+.07,1.12*r)],'Tencuială crem',n)
    lathe(q,u,v,[(z+.45*h,1.015*r),(z+.55*h,1.015*r)],'Țiglă roșie',n)
    for i in range(n//2):
        f = Plot(q,u,v,z,2*pi*i/(n//2)+pi/n)
        flach(f,-.09*r/.6,.09*r/.6,.2*h,.85*h,-r-.012,'smoke')
    y = z+h+.07
    lathe(q,u,v,[(y+1.06*r*sin(i*pi/14),1.06*r*cos(i*pi/14)) for i in range(7)],cap,n)
    y += 1.04*r
    q.vertical(u,v,y-.05,y+.42*r+.12,.018,'Aur',n=5)
    q.block(u,v,y+.3*r+.06,.24*r+.06,.02,.03,'Aur')


dungi(q,-1.9,1.9,-.85,.85,0.,1.5,10)
acoperis(q,3.8,1.7,1.5,.55,'Tablă','Tencuială crem',0.,over=.08)
dungi(q,-.72,.72,-1.25,1.25,0.,1.7,11)
acoperis(Plot(q,0,0,0,pi/2),2.5,1.44,1.7,.5,'Tablă','Tencuială crem',0.,over=.08)
cupola(q,0.,0.,1.95,.62,.7)
for u in (-1.5,1.5):
    dungi(q,u-.42,u+.42,-.98,.98,0.,1.95,13)
    cupola(q,u,-.5,1.95,.32,.45,n=12)
    cupola(q,u,.5,1.95,.32,.45,n=12)
f = Plot(q,0,-1.262)
f.face([(a,-.012,b) for a,b in [(-.36,.62),(.36,.62)]+[(.36*cos(pi*i/10),1.12+.36*sin(pi*i/10)) for i in range(11)]],'smoke')
f.face([(a,-.02,b) for a,b in [(-.2,0.),(.2,0.)]+[(.2*cos(pi*i/8),.36+.2*sin(pi*i/8)) for i in range(9)]],'Lemn')
for u in (-1.5,1.5):
    f = Plot(q,u,-.99)
    f.face([(a,-.012,b) for a,b in [(-.12,.6),(.12,.6)]+[(.12*cos(pi*i/8),1.3+.12*sin(pi*i/8)) for i in range(9)]],'smoke')
p.draw('Biserica Adormirea Maicii Domnului',0,0,0)
plots.reserve(*oras(-20.6,-2.6),4.6,3.6,grid,fixed=True)


group('14  •  Zidul cetății și turnurile')


def zid(p, a0, a1, b, h=1.35, m='Piatră de zid'):
    """The town wall under its coping of tiles, with loopholes and here and there a buttress."""
    n = max(1,round((a1-a0)/1.05))
    L = (a1-a0)/n
    for i in range(n):
        q = Plot(p,*oras(a0+(a1-a0)*(i+.5)/n,b),0.,grid)
        q.block(0,0,h/2-.1,L,.3,h+.2,m)
        q.block(0,-.17,.2,L,.08,.6,m)
        acoperis(q,L-.14,.36,h,.2,'Țiglă veche',m,over=.07,trim=m,ends=())
        flach(q,-.035,.035,.72*h,.72*h+.22,-.163,'Lucarnă')
        if i%3 == 1:
            contrafort(q,L/2,-.15,.22,((.62*h,.3),),m,.8)


p = city_parts()
for a0,a1 in ((-31.,-8.3),(-5.5,-4.4),(-2.2,31.)):
    zid(p,a0,a1,-19.05)
for a in (-8.3,-5.5):
    # Two piers where the lane leaves the town.
    q = Plot(p,*oras(a,-19.05),0.,grid)
    q.block(0,0,.85,.46,.46,1.9,'Piatră de zid')
    frieze(q,0,0,((1.78,.6,.6),(1.84,.6,.6),(2.2,.04,.04)),'Țiglă veche')
q = Plot(p,*oras(-6.9,-21.2),0.,grid)
for i in range(8):
    # A humped bridge carries the lane over the Graft.
    v0, v1 = -1.05+2.1*i/8, -1.05+2.1*(i+1)/8
    z0, z1 = (.02+.24*(1-(v/1.05)**2) for v in (v0,v1))
    q.face([(-.8,v0,z0),(.8,v0,z0),(.8,v1,z1),(-.8,v1,z1)],'Caldarâm')
    for s in (-1,1):
        q.block(s*.84,(v0+v1)/2,(z0+z1)/2+.02,.14,.265,.4,'Piatră de zid')
        q.block(s*.84,(v0+v1)/2,(z0+z1)/2+.24,.2,.27,.05,'Piatră deschisă')
p.draw('Zidul cetății',0,0,0)
p = city_parts()
q = Plot(p,*oras(-3.3,-20.9),0.,grid)
w, l, h = 2.2, 3.3, 3.35
q.block(0,0,h/2-.3,w,l,h+.6,'Piatră de zid')
q.block(0,0,h-.55,w+.16,l+.16,.09,'Piatră deschisă')
for side in (0,1,3):
    f = Plot(q,0,0,0,side*pi/2)
    span, y = (w,-l/2) if side == 0 else (l,-w/2)
    for i in range(3 if side == 0 else 5):
        fereastra(f,(i-(1 if side == 0 else 2))*.62,y,h-.4,.2,.26,'Piatră deschisă')
    for u in (-.55,.55):
        flach(f,u-.03,u+.03,1.7,2.05,y-.014,'Lucarnă')
f = Plot(q,0,-l/2)
f.face([(a,-.014,b) for a,b in ogiva(.3,.55,.5,.95)],'Piatră deschisă')
f.face([(a,-.024,b) for a,b in ogiva(.3,.55,.38,.84)],'Lemn')
for i in range(4):
    f.block(.3,-.12-.17*i,.24-.07*i,.8,.18,.62-.14*i,'Piatră deschisă')
acoperis(Plot(q,0,0,0,pi/2),l,w,h,1.25,'Țiglă','Piatră de zid',1.,over=.16)
p.draw('Bastionul Graft',0,0,0)

# The White Tower is a horseshoe on plan. Its round side looks uphill, at us.
p = city_parts()
q = Plot(p,*white,versant(*white),.12,1.12)
shoe = [(1.25,1.0),(-1.25,1.0)]+[(1.35*cos(pi+i*pi/16),1.35*sin(pi+i*pi/16)) for i in range(17)]


def horseshoe(k):
    return [(u*k,v*k) for u,v in shoe]


rings(q,[[(u,v,z) for u,v in horseshoe(k)] for z,k in ((-.6,1.05),(.5,1.02),(2.55,.98),(2.72,1.1),(3.0,1.1))],'Var')
rings(q,[[(u,v,z) for u,v in horseshoe(.9)] for z in (2.9,3.02)],'Lemn')
ring = horseshoe(1.05)
for i,((a,b),(u,v)) in enumerate(zip(ring,ring[1:]+ring[:1])):
    L = hypot(u-a,v-b)
    n = max(1,round(L/.52))
    for j in range(n):
        if n > 1 or i%2 == 0:
            o = (j+.5)/n
            Plot(q,a+(u-a)*o,b+(v-b)*o,0,atan2(v-b,u-a)).block(0,0,3.18,.26 if n > 1 else L,.16,.4,'Var')
for i in range(16):
    f = Plot(q,0,0,0,pi+pi*(i+.5)/16+pi/2)
    for j,(z,h) in enumerate(((.45,.26),(1.,.28),(1.55,.28),(2.08,.26))):
        if (i+2*j)%4 == 1:
            y = -1.35*(1.022-.0195*z)*cos(pi/32)-.012
            flach(f,-.075,.075,z-.03,z+h+.03,y,'Piatră deschisă')
            flach(f,-.045,.045,z,z+h,y-.01,'Lucarnă')
    f.block(0,-1.4,2.6,.1,.18,.2,'Var')
rings(q,[[(u,v,z) for u,v in horseshoe(k)] for z,k in ((1.36,1.012),(1.42,1.03),(1.47,1.008))],'Var',caps=False)
q.vertical(0,.2,3.,4.7,.025,'Fier',.014,6)
tricolour('Steagul de pe Turnul Alb',*q.point(.02,.2,4.66),.95,['1f3f94','f5c92f','c22a32'],-.12,vertical=True)
p.draw('Turnul Alb',0,0,0)

# The Black Tower: square, of dark stone, on its rock, under the glass roof of its last repair.
p = city_parts()
q = Plot(p,*black,versant(*black),.1,1.1)
q.block(0,0,1.2,1.7,1.7,3.,'Piatră turn')
q.block(0,0,2.72,1.86,1.86,.09,'Piatră deschisă')
for side in (0,1,3):
    f = Plot(q,0,0,0,side*pi/2)
    for u,z in ((-.4,.9),(.4,1.5),(0.,2.1)):
        flach(f,u-.04,u+.04,z,z+.3,-.864,'Lucarnă')
rings(q,[[(a*r,b*r,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,r in ((2.76,.84),(3.5,.02))],'cool')
for a in (-1,1):
    for b in (-1,1):
        q.tube((a*.86,b*.86,2.76),(0,0,3.54),.025,'Fier',n=5)
p.draw('Turnul Negru',0,0,0)


def bolovan(p, x, d, z, w, h, r, m='Stâncă'):
    """A block of limestone with flat faces."""
    n = 7
    p_, turn = [], r.uniform(0,6)
    for t,k in ((-.4,1.),(.45,.95),(.85,.68),(1.,.3)):
        p_.append([(x+k*w*cos(turn+2*pi*i/n)*r.uniform(.8,1.12),d+.7*k*w*sin(turn+2*pi*i/n)*r.uniform(.8,1.12),z+h*t*r.uniform(.92,1.08)) for i in range(n)])
    rings(p,p_,m)


r, p = Random(66), city_parts()
for i in range(26):
    a = r.uniform(pi*.8,pi*2.2)
    q_ = r.uniform(1.15,2.3)
    x, d = black[0]+q_*cos(a), black[1]+.8*q_*sin(a)
    bolovan(p,x,d,versant(x,d),r.uniform(.25,.6),r.uniform(.3,.9)*(2.6-q_)/1.4,r)
p.draw('Stânca Turnului Negru',0,0,0)


def drum(name, points, width, m, lift=.035, step=.4):
    """A path laid over the slope."""
    way = [points[0]]
    for (a,b),(u,v) in zip(points,points[1:]):
        n = max(1,round(hypot(u-a,v-b)/step))
        way += [(a+(u-a)*i/n,b+(v-b)*i/n) for i in range(1,n+1)]
    p, rows = city_parts(), []
    for i,(x,d) in enumerate(way):
        a, b = way[max(0,i-1)], way[min(len(way)-1,i+1)]
        L = hypot(b[0]-a[0],b[1]-a[1])
        nx, nd = -(b[1]-a[1])/L, (b[0]-a[0])/L
        rows.append([(x+nx*o*width,d+nd*o*width,versant(x+nx*o*width,d+nd*o*width)+lift) for o in (-.5,0.,.5)])
    for s,t in zip(rows,rows[1:]):
        for i in (0,1):
            p.face([s[i],t[i],t[i+1],s[i+1]],m)
    p.draw(name,0,0,0)
    return way


p = city_parts()
for i in range(15):
    a = -27.4+3.9*i
    if -9. < a < -1.6:
        continue
    q = Plot(p,*oras(a,-23.72),0.,grid+pi)
    q.block(0,0,.13,.72,.2,.035,'Lemn')
    q.block(0,.1,.24,.72,.03,.15,'Lemn')
    for u in (-.28,.28):
        q.block(u,0,.06,.05,.18,.12,'Fier')
p.draw('Bănci',0,0,0)
walk = drum('Towpath',[(-32.,-34.),(-26.,-34.4),(-20.,-33.6),(-14.5,-32.4),(-10.,-32.2),(-6.,-32.),(-1.6,-31.),(4.,-30.4),(9.,-30.4),(12.,-29.9),
                       (16.,-29.4),(21.,-30.6),(26.,-31.2),(32.,-31.4)],1.15,'Alee')
wild = drum('Gravel',[(-32.,-45.),(-25.,-43.6),(-18.,-42.2),(-11.,-42.6),(-4.,-41.2),(3.,-41.6),(10.,-40.4),(17.,-41.4),(24.,-40.6),(32.,-41.6)],.9,'Alee')
p = city_parts()
steps = 25
for i in range(steps):
    # From the bastion up to the White Tower.
    t = (i+.5)/steps
    x, d = -3.1-2.75*t, -23.95-3.8*t
    f = Plot(p,x,d,versant(x,d),2.506)
    f.block(0,0,-.02,1.,.2,.16,'Piatră deschisă')
    for u in (-.55,.55):
        f.block(u,0,.08,.12,.2,.44,'Piatră de zid')
p.draw('Scările Turnului Alb',0,0,0)


group('15  •  Orașul')
horizon, skyline = .399, .432
town = bd.City('Brașov',1235,near=13.5,far=92.,top=skyline,level=-.03,turn=.16,shrink=.42,cell=(9.6,8.),storey=.56,pitch=.42,
               haze=(.05,.34),paint=58.,start=8.4)
town.reserve(neagra[0],neagra[1]+3.,15.,9.,neagra[3])
town.reserve(*oras(-9.,2.),14.,12.,grid)


def poarta():
    """Catherine's Gate: a tower with a spire and a turret on every corner, the sign that the town held the right of the sword."""
    b = city_parts()
    b.block(0,0,1.25,1.5,1.5,2.5,'Tencuială crem')
    b.block(0,0,2.5,1.7,1.7,.12,'Stuc')
    b.block(0,-.8,.55,1.1,.3,1.1,'Tencuială crem')
    b.face([(a,-.965,z) for a,z in [(-.34,0.),(.34,0.)]+[(.34*cos(pi*i/8),.55+.34*sin(pi*i/8)) for i in range(9)]],'Lucarnă')
    for u,z in ((-.36,1.5),(.36,1.5),(0.,2.05)):
        flach(b,u-.09,u+.09,z,z+.28,-.765,'smoke')
    rings(b,[[(a*r,c*r,z) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,r in ((2.56,.8),(2.95,.52),(4.7,.02))],'Țiglă')
    for a in (-1,1):
        for c in (-1,1):
            b.block(.68*a,.68*c,2.75,.32,.32,.5,'Tencuială crem')
            rings(b,[[(.68*a+u*r,.68*c+v*r,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,r in ((2.98,.2),(3.75,.01))],'Țiglă')
    return b


def bastion(sides, r, h, turn=0., towers=3):
    """An open bastion whose galleries carry a ring of tiles that slopes to the yard."""
    b = city_parts()
    ring = [(r*cos(turn+2*pi*i/sides),r*sin(turn+2*pi*i/sides)) for i in range(sides)]
    rings(b,[[(u*k,v*k,z) for u,v in ring] for z,k in ((-.4,1.06),(.5,1.),(h,1.))],'Zid palid')
    lanes = [[(u*k,v*k,z) for u,v in ring] for z,k in ((h-.03,1.1),(h+.62*(1 if sides < 9 else .8),.72),(h+.1,.5))]
    rings(b,lanes,'Țiglă',caps=False)
    for (a,c),(u,v) in zip(ring,ring[1:]+ring[:1]):
        L = hypot(u-a,v-c)
        f = Plot(b,(a+u)/2,(c+v)/2,0,atan2(v-c,u-a))
        for row in (.45,.72):
            for i in range(max(1,round(L/.55))):
                o = (i+.5)*L/max(1,round(L/.55))-L/2
                flach(f,o-.05,o+.05,row*h,row*h+.17*h,-.015,'Lucarnă')
    for i in range(towers):
        u, v = ring[(i*sides//max(1,towers)+sides//2)%sides]
        b.block(u*.86,v*.86,(h+.4)/2,.66,.66,h+1.2,'Zid palid')
        rings(b,[[(u*.86+a*q_,v*.86+c*q_,z) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,q_ in ((h+.98,.44),(h+1.8,.02))],'Țiglă')
    return b


def sinagoga():
    """The great synagogue of 1901: striped brick, a tall gable with a rose and two stair turrets."""
    b = city_parts()
    dungi(b,-1.1,1.1,-1.6,1.6,0.,1.9,12)
    acoperis(Plot(b,0,0,0,pi/2),3.2,2.2,1.9,1.,'Tablă','Tencuială crem')
    for u in (-1.,1.):
        dungi(b,u-.24,u+.24,-1.85,-1.35,0.,2.5,16)
        lathe(b,u,-1.6,[(2.5,.32),(2.6,.32),(2.75,.24),(2.95,.02)],'Tablă',8)
    archivolt(b,0,-1.66,1.75,.42,.42,.07,.05,'Stuc',14,0,2*pi)
    b.face([(.42*cos(2*pi*i/14),-1.64,1.75+.42*sin(2*pi*i/14)) for i in range(14)],'curtain')
    for u in (-.5,0.,.5):
        b.face([(a,-1.64,z) for a,z in [(u-.14,0.),(u+.14,0.)]+[(u+.14*cos(pi*i/6),.8+.14*sin(pi*i/6)) for i in range(7)]],'smoke')
    return b


def sfantul_nicolae():
    """St Nicholas in the Schei: a tall middle tower with four corner turrets between two lesser ones."""
    b = city_parts()
    b.block(0,1.6,.8,1.7,3.6,1.6,'Tencuială albă')
    acoperis(Plot(b,0,1.6,0,pi/2),3.6,1.7,1.6,1.,'Țiglă arsă','Tencuială albă')
    for u,w,h,s in ((0.,.95,3.3,2.3),(-1.05,.6,1.9,1.4),(1.05,.6,1.9,1.4)):
        b.block(u,-.3,h/2,w,w,h,'Tencuială albă')
        b.block(u,-.3,h,w+.12,w+.12,.08,'Stuc')
        flach(b,u-.12*w,u+.12*w,.66*h,.86*h,-.3-w/2-.014,'smoke')
        rings(b,[[(u+a*r,-.3+c*r,z) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,r in ((h+.04,.54*w),(h+.2*s,.3*w),(h+s,.015))],'Tablă')
        if w > .8:
            for a in (-1,1):
                for c in (-1,1):
                    rings(b,[[(u+a*.42+i*r,-.3+c*.42+j*r,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,r in ((h,.11),(h+.35,.11),(h+.95,.01))],'Tablă')
        b.vertical(u,-.3,h+s-.05,h+s+.3,.02,'Aur',n=4)
    return b


surface('Zid palid','e2d5bd',.76,texture=('b9aa90',(2.4,2.6,2.9),.015))
b = city_parts()
casa(b,0,0,4.6,2.6,3,.0,wall='Tencuială galbenă',roof='Țiglă veche',hip=1.,dormers=4,stacks=2,detail=2)
town.put(b,10.6,11.8,.16,name='Colegiul Honterus',haze=.04)
town.put(poarta(),*town.spot(15.2,.51),.12,name='Poarta Ecaterinei',haze=.04,flood=.12)
town.put(sinagoga(),*town.spot(12.9,.484),.2,name='Sinagoga',haze=.06,scale=.95,flood=.1)
town.put(sfantul_nicolae(),*town.spot(17.6,.452),-.25,name='Sfântul Nicolae din Șchei',haze=.12,flood=.3,scale=1.1)

# The other town wall, along the foot of Tâmpa, with the bastions of the guilds.
foot_d = 70.
k = town.lens.scale(foot_d)
b = city_parts()
for i in range(44):
    x0, x1 = (-9.4+20.6*(i+o)/44 for o in (0,1))
    x0, x1 = x0/k, x1/k
    z = town.ground(x0,foot_d)
    b.block((x0+x1)/2,foot_d,z+.6,x1-x0+.01,.35,2.1,'Zid palid')
    b.block((x0+x1)/2,foot_d,z+1.7,x1-x0+.01,.6,.13,'Țiglă veche')
    if i%2:
        flach(b,(x0+x1)/2-.07,(x0+x1)/2+.07,z+1.,z+1.4,foot_d-.19,'Lucarnă')
bd.put(b,'Zidul sub Tâmpa',0,0,0,haze=.17,paint=True,sky=.08,flood=.18)
for u,name,made in ((10.9,'Bastionul Țesătorilor',bastion(6,2.2,2.5,.3,3)),(-2.4,'Bastionul Postăvarilor',bastion(12,1.25,2.5,0.,0)),
                    (4.6,'Bastionul Funarilor',bastion(6,1.3,2.4,.5,1)),(-7.,'Turnul Vânătorilor',bastion(4,1.,2.9,.8,1))):
    town.reserve(u/k,foot_d,4.4,3.,.0)
    bd.put(made,name,u/k,foot_d-.4,town.ground(u/k,foot_d),0.,haze=.15,paint=True,sky=.08,flood=.3)


def quarter(x, d):
    u = x*town.lens.scale(d)
    r = town.rng.random()
    if u > -9.8 and d > 62.:
        return 'park' if d < 74. or r < .75 else 'copse'
    if u > -10.5 or d < 36.:
        return 'old' if r < .8 else 'quarter' if r < .87 else 'park'
    if d < 54.:
        return 'quarter' if r < .8 else 'park'
    if d < 66.:
        return 'estate' if r < .3 and u < -13. else 'quarter' if r < .66 else 'industry' if r < .84 else 'park'
    return 'village' if r < .16 else 'field' if r < .88 else 'copse'


town.avenue([(-5.2,8.6),(-4.6,24.),(-3.9,44.),(-3.3,62.)],1.3)
town.avenue([(-17.5,8.6),(-19.5,30.),(-22.5,66.)],1.5)
town.avenue([(12.6,8.6),(14.6,30.),(17.6,60.)],1.3)
town.fill(quarter,walls=('f3dfba','e8c79a','efe3cc','d9b98c','e6b99c','d8d3c4','cfd0b8'),roofs=('a3654a','89553e','b37e5f','805a48','99735b'),
          old=('gabled','gable','gable'),rise=.56,lamps=5,lit=.32,glow=1.4)


group('16  •  Tâmpa și munții')
bd.air(day='93b4dc',evening='a79fc4')
bd.plain('Câmpia Bârsei',77,near=86,far=172,level=town.base(86.)-.06,top=horizon,haze=(.2,.4),paint=60.,shrink=.3,woods=.05,villages=.12,
         where=lambda x,d: x*town.lens.scale(d) < -7.)
tampa = bd.hills('Tâmpa',[(-40,-.6),(-20,-.5),(-13.6,-.2),(-11.4,.3),(-9.8,1.1),(-8.3,2.6),(-6.6,4.5),(-4.8,5.9),(-3.,6.75),(-1.,7.1),(1.4,7.2),(3.4,7.15),
                          (5.,6.7),(6.6,5.85),(8.4,4.8),(10.2,3.8),(12.2,2.95),(14.5,2.3),(17,2.1),(20,2.2),(24,2.6),(30,2.8),(40,2.8)],
                 d=114.,foot=.4305,haze=.07,woods=('2c4631','4d6936'),canopy=.12,mist=.1,seed=5,detail=.6,spread=11.)
piatra = bd.mountains('Piatra Mare',[(-40,0),(0,.4),(4,2.),(6.4,3.9),(8.2,5.),(9.6,5.5),(11.2,5.25),(12.6,5.7),(14,5.),(15.4,3.9),(17,2.8),(20,1.6),(40,1.)],
             d=158.,foot=.424,haze=.34,rugged=.95,treeline=.5,snow=4.7,seed=8,detail=.66)
postavaru = bd.mountains('Postăvaru',[(-40,0),(12,1.),(14.6,3.),(16.6,4.9),(18.4,6.1),(19.8,5.8),(21.6,4.9),(24,4.2),(28,3.),(40,2.)],
             d=150.,foot=.426,haze=.28,rugged=.7,treeline=.6,snow=5.35,seed=14,detail=.66)
bd.hills('Dealurile Întorsurii',[(-40,1.2),(-26,1.25),(-21,1.),(-16,1.3),(-11,.95),(-6,1.2),(0,1.),(8,.8),(40,.6)],d=186.,foot=horizon-.0015,
         haze=.4,seed=21,detail=.5)
bd.mountains('Ciucaș',[(-40,.6),(-24,1.1),(-20,1.9),(-17.4,2.5),(-15.6,2.3),(-13,1.7),(-9,1.2),(-4,.8),(40,.4)],d=206.,foot=horizon-.003,haze=.46,sky=.14,
             rugged=.75,treeline=.4,snow=2.45,seed=33,detail=.5)

r = Random(960)
lens = town.lens
surface('Pârtie','dfe3d6',.8)
b = city_parts()
for u,drift,t0,t1,wide in ((18.1,.9,.1,.8,.16),(17.2,-.5,.2,.72,.12),(19.5,1.1,.16,.74,.13),(18.7,-.2,.42,.86,.11)):
    # The ski runs of Poiana Brașov.
    line = []
    for i in range(27):
        t = t0+(t1-t0)*i/26
        x, d, z = postavaru.slope(u+drift*i/26+.16*sin(.5*i+u),t)
        line.append((x,d-.7,z+.03,wide*(.7+.5*i/26)/lens.scale(d)))
    for (x,d,z,w),(a,c,q_,v) in zip(line,line[1:]):
        b.face([(a-v/2,c,q_),(a+v/2,c,q_),(x+w/2,d,z),(x-w/2,d,z)],'Pârtie')
bd.put(b,'Pârtiile din Poiana Brașov',0,0,0,haze=.3,paint=True,sky=.12)
sign = (-.9,2.7,.62)  # left and right end of the name and the height of a letter, in frame metres
upper, lower = (lens.see(*tampa.slope(u,t)) for u,t in ((-2.7,.1),(-5.6,.95)))
span = tampa.slope(-4.,.95)[1]-2.5


def rope(t):
    """The cable, by its place in the picture, a little slack."""
    return lower[0]+(upper[0]-lower[0])*t, lower[1]+(upper[1]-lower[1])*t+.026*t*(1-t)-.006


letters = {'B': [((0,0),(0,1)),((0,1),(.42,1)),((.42,1),(.57,.86)),((.57,.86),(.57,.67)),((.57,.67),(.42,.53)),((0,.53),(.44,.53)),((.44,.53),(.6,.39)),
                 ((.6,.39),(.6,.14)),((.6,.14),(.44,0)),((.44,0),(0,0))],
           'R': [((0,0),(0,1)),((0,1),(.42,1)),((.42,1),(.58,.86)),((.58,.86),(.58,.64)),((.58,.64),(.42,.5)),((.42,.5),(0,.5)),((.3,.5),(.6,0))],
           'A': [((0,0),(.32,1)),((.32,1),(.64,0)),((.12,.32),(.52,.32))],
           'S': [((.6,.84),(.44,1)),((.44,1),(.16,1)),((.16,1),(.02,.86)),((.02,.86),(.02,.66)),((.02,.66),(.16,.53)),((.16,.53),(.44,.47)),
                 ((.44,.47),(.6,.34)),((.6,.34),(.6,.14)),((.6,.14),(.44,0)),((.44,0),(.16,0)),((.16,0),(0,.16))],
           'O': [((.16,0),(.46,0)),((.46,0),(.62,.16)),((.62,.16),(.62,.84)),((.62,.84),(.46,1)),((.46,1),(.16,1)),((.16,1),(0,.84)),((0,.84),(0,.16)),
                 ((0,.16),(.16,0))],
           'V': [((0,1),(.32,0)),((.32,0),(.64,1))]}
middle = tampa.slope((sign[0]+sign[1])/2,.12)
k = lens.scale(middle[1],middle[2])
board = .3005  # between the price and the time on the phone
surface('Litere','fffaf0',.55,glow=3.2)
b = city_parts()
front = middle[1]-5.
for i,letter in enumerate('BRASOV'):
    left = sign[0]+(sign[1]-sign[0])*(i+.1)/6
    for (a,c),(u,v) in letters[letter]:
        a, c, u, v = (q_*sign[2] for q_ in (.8*a,c,.8*u,v))
        L = hypot(u-a,v-c)
        n, m = (-(v-c)/L*.05,(u-a)/L*.05), ((u-a)/L*.034,(v-c)/L*.034)
        pts = [(a-m[0]-n[0],c-m[1]-n[1]),(u+m[0]-n[0],v+m[1]-n[1]),(u+m[0]+n[0],v+m[1]+n[1]),(a-m[0]+n[0],c-m[1]+n[1])]
        pts = [lens.at(left+x,board+(.31-y)/lens.rise,front) for x,y in pts]
        b.face([(x,front,z) for x,z in pts],'Litere')
bd.put(b,'Literele de pe Tâmpa',0,0,0,haze=.02,paint=True)

for i,h in enumerate(('1b392f','2e4c36','3d643a','5a793e','899740','aba144','8f4c26','be602c','d88737','dfa540','edc462')):
    foliage(f'Pădure {i}',h)
woods = city_parts()
for _ in range(5300):
    u, t = r.uniform(-11.6,24.), r.random()**.9
    x, d, z = tampa.slope(u,t)
    s, top = lens.see(x,d,z)
    if top > skyline+.004:
        continue
    if sign[0]-.15 < u < sign[1]+.15 and abs((board-top)*lens.rise) < .5:
        continue
    if any(abs(s-a) < .11 and abs(top-c-.004) < .008 for a,c in map(rope,(i/30 for i in range(31)))):
        continue
    side = tampa.slope(u-.35,t)[2]-tampa.slope(u+.35,t)[2]
    tone = 2.1+1.1*side+r.uniform(-1.1,1.1)+.9*sin(1.7*u+7.*t)
    h = r.uniform(.25,.45)/lens.scale(d)
    if sin(2.2*u+1.3)+sin(5*t+.7*u) > .9 or r.random() < .06:
        # Firs between the beeches.
        w, m = .36*h, f'Pădure {max(0,min(3,round(tone-.9)))}'
        a = r.uniform(0,2)
        for z0,z1,q_ in ((.05,.72,1.),(.4,1.08,.66)):
            woods.add([(x+q_*w*cos(a+i*pi/3),d+q_*w*sin(a+i*pi/3),z+z0*h) for i in range(6)]+[(x,d,z+z1*h)],[(i,(i+1)%6,6) for i in range(6)],m)
    else:
        # The beeches turn a stand at a time. A few red maples remain in
        # the cooler gullies, along with the dark spires of the firs.
        autumn = .85*sin(.72*u+9*t)+.53*sin(2.7*u-8.4*t)+.65*cos(1.35*u+2.6*t)+.46*sin(18*u+53*t)
        tint = max(6,min(10,round(6.4+.64*tone+.76*sin(1.8*u)))) if autumn>.5 and tone>.35 else max(0,min(5,round(tone)))
        w, m = .45*h, f'Pădure {tint}'
        a = r.uniform(0,2)
        rows = [[(x+q_*w*cos(a+i*pi/3)*(1.12 if i%2 else .92),d+q_*w*sin(a+i*pi/3),z+t_*h) for i in range(6)] for t_,q_ in ((-.05,.7),(.38,1.),(.78,.72))]
        woods.add(rows[0]+rows[1]+rows[2]+[(x,d,z+h)],[(i+6*j,(i+1)%6+6*j,(i+1)%6+6*j+6,i+6*j+6) for j in (0,1) for i in range(6)]
                  +[(12+i,12+(i+1)%6,18) for i in range(6)],m)
for i in range(170):
    # An unbroken line of beeches along the crest.
    u = -9.+.17*i+r.uniform(-.05,.05)
    x, d, z = tampa.crest(u)
    h = r.uniform(.24,.36)/lens.scale(d)
    if sign[0]-.1 < u < sign[1]+.1:
        h *= .6
    a, w, m = r.uniform(0,2), .46*h, f'Pădure {r.choice((1,2,2,3,3,4))}'
    if sin(.72*u)+.48*sin(2.7*u)+.65*cos(1.35*u) > .64:
        m = f'Pădure {7+i%4}'
    rows = [[(x+q_*w*cos(a+i_*pi/3),d+q_*w*sin(a+i_*pi/3),z+t_*h) for i_ in range(6)] for t_,q_ in ((-.2,.8),(.36,1.),(.76,.7))]
    woods.add(rows[0]+rows[1]+rows[2]+[(x,d,z+h)],[(i_+6*j,(i_+1)%6+6*j,(i_+1)%6+6*j+6,i_+6*j+6) for j in (0,1) for i_ in range(6)]
              +[(12+i_,12+(i_+1)%6,18) for i_ in range(6)],m)
bd.put(woods,'Pădurea de pe Tâmpa',0,0,0,haze=.08,paint=True,sky=.05)
b = city_parts()
for _ in range(34):
    # Limestone shows between the trees below the summit.
    u, t = r.gauss(3.4,2.2), r.uniform(.03,.3)
    x, d, z = tampa.slope(u,t)
    if sign[0]-.4 < u < sign[1]+.4 and t < .3:
        continue
    w, h = r.uniform(.12,.3)/k, r.uniform(.08,.22)/k
    rings(b,[[(x+q_*w*cos(i*pi/3.5+j)*r.uniform(.8,1.1),d+q_*.5*w*sin(i*pi/3.5+j),z+t_*h) for i in range(7)] for j,(t_,q_) in enumerate(((-.3,1.),(.5,.95),(1.,.55)))],'Stâncă')
bd.put(b,'Stâncile de pe Tâmpa',0,0,0,haze=.1,paint=True,sky=.05)
b = city_parts()
for s in (-.07,.07):
    line = [lens.at(rope(i/16)[0]+s,rope(i/16)[1],span) for i in range(17)]
    for (x,z),(u,v) in zip(line,line[1:]):
        b.tube((x,span,z),(u,span,v),.017/k,'Fier',n=4)
for t,s in ((.3,-.07),(.66,.07)):
    x, z = lens.at(rope(t)[0]+s,rope(t)[1],span)
    b.block(x,span-.1,z-.09/k,.03/k,.03/k,.18/k,'Fier')
    b.block(x,span-.1,z-.31/k,.412/k,.22/k,.304/k,'Cabină')
    for col in (-1,0,1):
        b.block(x+.128*col/k,span-.1-.115/k,z-.26/k,.106/k,.017/k,.132/k,'honey' if col != 1 else 'amber')
    b.block(x,span-.1,z-.15/k,.43/k,.25/k,.03/k,'Pânză')
for (u,top),w,h in ((upper,.62,.32),(lower,.72,.36)):
    d = tampa.slope(u,.1 if u > -4. else .95)[1]-.8
    x, z = lens.at(u,top,d)
    b.block(x,d,z+.3*h/k,w/k,.4/k,(h+.3)/k,'Tencuială albă')
    b.block(x,d-.04,z+.5*h/k,.8*w/k,.4/k,.34*h/k,'honey')
    b.block(x,d,z+.98*h/k,(w+.12)/k,.5/k,.07/k,'Țiglă arsă')
surface('Cabină','c5402d',.4,texture=('96301f',(3.,3.,3.),.005))
bd.put(b,'Telecabina Tâmpa',0,0,0,haze=.04,paint=True)


group('17  •  Copaci')
crowns = Batch([foliage('Frunze '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f','213d2c','2d5038','41684a',
                 '66391f','a64a23','db7829','edaa3c','efc25a','b78d2e','774320','a36f25')])
twigs, wood = city_parts(), Random(5150)
linden, beech, birch, maple, fir = (0,1,2,3), (0,1,10,3), (20,21,19,18), (14,15,16,17), (11,12,13,9)


def sprig(p, r, h, shade, n, leaf=1.):
    """Leaves around the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*wood.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wood.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            e = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*wood.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],wood.choice(shade[1:] if u > -.1 else shade[:2]))


def copac(x, d, z, h, spread=1., shade=linden, sprigs=18, n=9, leaf=1., low=.32):
    span = TreeSpan(x,d,z,crowns,twigs)
    lean = wood.uniform(-.06,.06)*h
    twigs.tube((x,d,z-.08),(x+lean,d,z+(low+.12)*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)*wood.uniform(.82,1.16)
        c = x+lean+w*cos(a), d+w*sin(a), z+h*(low+(.86-low)*t)
        if j%2 == 0:
            twigs.tube((x+lean,d,z+(low+.05)*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        sprig(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def brad(x, d, z, h):
    """A fir: tiers of drooping boughs, each a ragged pair of blades."""
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.08),(x,d,z+.92*h),.022*h,'Bark',.003*h,5)
    tiers = 17
    for j in range(tiers):
        t = (j/(tiers-1))**.82
        r, n = h*(.2*(1-t)**.85+.022), max(5,round(12*(1-t)+4))
        for i in range(n):
            a = 2*pi*(i+.5*(j%2))/n+wood.uniform(-.12,.12)
            out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
            q = r*wood.uniform(.8,1.12)
            p = xyz(x,d,z+h*(.1+.9*t))
            e = p+out*q-up*(q*wood.uniform(.3,.5)+.012*h)
            m = p.lerp(e,.58)+up*.05*q
            w = side*q*.32
            crowns.face([p,m-w,e,m+w],fir[wood.choice((0,1,1,2))])
            for s in (-1,1):
                f = m+out*.1*q+side*s*q*.52-up*q*.16
                crowns.face([p.lerp(m,.5),m-out*q*.12+side*s*.18*q,f,m+out*q*.16+side*s*.1*q],fir[wood.choice((0,1,2,3))])
    span.finish()


def tufa(x, d, z, r, shade=linden):
    """A bush."""
    span = TreeSpan(x,d,z,crowns,twigs)
    for j in range(6):
        a = 2.4*j
        sprig(xyz(x+.5*r*cos(a),d+.5*r*sin(a),z+r*(.35+.09*j)),.55*r,.42*r,shade,8,.9)
    span.finish()


def crang():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


r = Random(12)
# What must stay in sight: the towers, the bastion and the lane, as (left, right, highest, lowest) in the frame.
views = [(-10.,-5.4,.655,.8),(-5.4,-1.6,.65,.785),(-8.9,-5.6,.6,.745),(13.,16.6,.66,.79)]


def ascunde(x, d, z, h):
    s, top = lens.see(x,d,z+h)
    foot = lens.see(x,d,z)[1]
    w = .3*h*lens.scale(d)
    return any(s+w > a and s-w < b and top < q_ and foot > c for a,b,c,q_ in views)


for i in range(24):
    a = -29.+2.5*i+r.uniform(-.4,.4)
    x, d = oras(a,-19.75 if i%2 else -23.75)
    h = r.uniform(1.7,2.3)
    if not ascunde(x,d,0.,h):
        copac(x,d,0.,h,1.,linden,16,9)
crang()
near_walk = lambda x,d: min(hypot(x-a,d-b) for a,b in walk+wild)
for i in range(96):
    for _ in range(60):
        x = r.uniform(-23.,23.)
        d = r.uniform(-60.,-50.) if i < 26 else r.uniform(-52.,-36.5) if i < 58 else r.uniform(-52.,-25.)
        t = -harta(x,d)[1]-24.
        tall = min(4.4,1.5+.13*t+.045*abs(x))*r.uniform(.8,1.12)
        z = versant(x,d)-.05
        if near_walk(x,d) < 1.1 or not plots.fits(x,d,1.35,1.35) or ascunde(x,d,z,tall) or lens.see(x,d,z+tall)[1] > 1.02:
            continue
        plots.reserve(x,d,1.35,1.35,fixed=True)
        if r.random() < (.44 if abs(x) > 9 else .26):
            brad(x,d,z,1.22*tall)
        else:
            copac(x,d,z,tall,r.uniform(1.05,1.3),r.choice((linden,beech,beech,maple,birch)),24,12,.84,r.uniform(.2,.32))
        break
for x,d,h in ((14.2,-37.6,3.3),(17.6,-36.4,3.5),(20.4,-38.4,3.8),(12.4,-46.6,3.4),(16.8,-46.8,3.7),(21.6,-45.8,3.9)):
    if plots.fits(x,d,1.35,1.35) and near_walk(x,d) > .9:
        plots.reserve(x,d,1.35,1.35,fixed=True)
        copac(x,d,versant(x,d)-.05,h,1.2,r.choice((linden,beech,maple)),24,12,.84,.24)
crang()
for i in range(90):
    x, d = r.uniform(-24.,24.), r.uniform(-58.,-25.2)
    z = versant(x,d)-.05
    if near_walk(x,d) > .95 and plots.fits(x,d,.6,.6) and not ascunde(x,d,z,.5):
        plots.reserve(x,d,.6,.6,fixed=True)
        tufa(x,d,z,r.uniform(.35,.6),r.choice((linden,beech,maple,birch)))
crang()
for x,d,h in ((-3.9,-2.4,1.9),(-1.2,-3.,2.2),(1.6,-3.2,1.8),(4.4,-2.8,2.1),(9.7,1.2,2.4),(9.9,3.6,2.6),(9.5,-1.6,2.)):
    copac(x,d,0.,h,.95,linden,18,10)
for i in range(400):
    # Fruit trees and walnuts in whatever yard has room.
    a, b = r.uniform(-28.,28.), r.choice((r.uniform(-15.6,-12.6),r.uniform(-6.6,-4.2),r.uniform(1.8,4.4)))
    x, d = oras(a,b)
    h = r.uniform(1.5,2.3)
    if plots.fits(x,d,.8,.8):
        plots.reserve(x,d,1.,1.,fixed=True)
        copac(x,d,0.,h,1.05,r.choice((linden,beech,maple,birch)),14,8,1.)
crang()


group('18  •  Oameni și lumini')
r = Random(404)
summer = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
walks = []
for _ in range(80):
    x, d = oras(r.uniform(-14.4,-3.4),r.uniform(-6.8,4.4))
    if (abs(x-sfat[0]) > 2.3 or abs(d-sfat[1]) > 2.1) and hypot(x-fountain[0],d-fountain[1]) > 1.2:
        walks.append((x,d,0.,r.choice((1,2,2,3))))
walks += [(*oras(r.uniform(-7.9,-6.3),r.uniform(-18.6,-8.)),0.,r.choice((1,2,2))) for _ in range(16)]
walks += [(*oras(r.uniform(-24.,24.),r.uniform(-23.6,-22.4)),.02,2) for _ in range(22)]
walks += [(r.uniform(-4.,9.),r.uniform(-3.,.1),0.,r.choice((1,2,2,3))) for _ in range(18)]
for _ in range(24):
    x, d = r.choice(walk+wild)
    walks.append((x,d+r.uniform(-.3,.3),versant(x,d)+.04,2))
strollers('Brașoveni',9,walks,summer,.33)


def felinar(p, x, d, z, h=1.15):
    p.vertical(x,d,z,z+.1,.05,'Fier',n=6)
    p.vertical(x,d,z+.1,z+h,.02,'Fier',n=5)
    lathe(p,x,d,[(z+h,.04),(z+h+.05,.075),(z+h+.19,.095)],'opal',6)
    lathe(p,x,d,[(z+h+.19,.12),(z+h+.27,.02)],'Fier',6)


p = city_parts()
posts = [(*oras(a,-22.35),.02,1.6) for a in (-26.,-21.,-16.,-11.6,-5.6,-.6,4.4,9.4,14.4,19.4,24.4)]
posts += [(*oras(a,b),0.,1.9) for a,b in ((-14.3,-6.4),(-14.4,1.6),(-10.2,-6.2),(-10.4,3.),(-4.,-5.6),(-4.,2.2),(-8.3,-10.6),(-5.95,-13.4),(-8.3,-16.4))]
posts += [(*oras(a,b),0.,1.7) for a,b in ((-2.4,-5.6),(1.6,-5.9),(5.6,-5.6),(9.4,-5.4),(11.1,-12.),(11.1,-6.4),(11.1,-.6),(11.1,4.6),(16.,-5.2),(21.,-5.2),(26.,-5.2),
                                         (17.,-1.2),(23.,-1.2),(-19.1,-12.),(-19.1,-15.6),(-25.,-5.2),(-18.4,-5.4),(-22.8,.6),(-26.,-1.2))]
posts += [(x,d+.75,versant(x,d+.75),2.6) for x,d in walk[8::17]]
posts += [(x,d+.6,versant(x,d+.6),3.4) for x,d in wild[20::19]]
for x,d,z,power in posts:
    felinar(p,x,d,z)
    lamp('Felinar',xyz(x,d,z+1.45),44.*power,.1,'ffc47c')
p.draw('Felinare',0,0,0)
c = Plot(city_parts(),*neagra)
for u,v,z,k,power in ((-5.2,-4.2,.25,2.2,115.),(-2.6,-4.8,.25,2.2,130.),(.4,-4.9,.25,2.4,145.),(3.2,-4.9,.25,2.4,145.),(6.4,-4.2,.25,3.4,130.),
                      (7.6,-2.6,1.6,6.4,210.),(8.4,.8,.4,5.4,150.)):
    x, d, _ = c.point(u,v)
    a, b, _ = c.point(min(u*.96,5.4),-.6 if z < 1. and u < 8. else 1.)
    lamp('Biserica Neagră • reflector',xyz(x,d,z),power,.8,'ffcf98',xyz(a,b,k))
c = Plot(city_parts(),*sfat)
for u,v,z,k,power in ((-1.9,-3.9,.3,2.,70.),(1.9,-3.9,.3,2.,70.),(-1.5,-2.,2.5,5.6,60.),(1.5,-2.,2.5,5.6,60.)):
    lamp('Casa Sfatului • reflector',xyz(*c.point(u,v)[:2],z),power,.6,'ffdca6',xyz(*c.point(0.,0.)[:2],k))
for (x,d),s in ((white,1.),(black,-1.)):
    lamp('Turnuri • reflector',xyz(x+2.*s,d-2.6,versant(x+2.*s,d-2.6)+.25),60.,.5,'ffe0b4',xyz(x,d,3.))
