"""Angers. The striped castle on its rock above the Maine, seen from high over the Doutre on the west bank.

The camera looks east-south-east (110 degrees), so the evening sun stands on the right. One unit is about six metres. The Maine comes
from the left and runs to the right and towards the viewer. On the map it does so at 38 degrees to the picture, here at 27, which turns
the river front of the castle a little more towards us. The castle shows its western corner: the river front on the left of it, the
side of the boulevard on the right. It has its seventeen towers at half their real intervals. The Tour du Moulin rises above the others.
From left to right as on the map: Ronceray abbey on the near bank, Pont de Verdun, the cathedral at the top of its long stairs,
the castle, Pont de la Basse-Chaîne. The bridges and the abbey have moved in from beyond the edges, the cathedral stands closer.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

from hillside import TreeSpan, aim_camera, color, focus, foliage, key, moments

pitch, cible = 12.2, 4.4
pente = radians(pitch)
aim_camera(xyz(0.,-focus*cos(pente),cible+focus*sin(pente)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,cible))

import backdrop as bd  # reads the camera above
from city_details import ground_patch
from city_plots import Plots
from civic import arch, archivolt, lathe, rings, strollers, tricolour

plots, sort = Plots(), Random(1230)


def feu(*args):
    """A light that the river does not mirror as a white blot."""
    lamp(*args).visible_glossy = False


EAU, HAUT, COUR, VILLE = -.95, 7., 6.6, 1.7              # the river, top and court of the castle, the old town

# --- Materials ---------------------------------------------------------------------------
for name,tone,shade in (
        ('Enduit crème','f3e6ca','d9c49e'), ('Enduit blanc','f6f0e3','dacfbd'), ('Enduit sable','ead5ae','c9ad7e'),
        ('Enduit rose','e6c0a9','c4937d'), ('Enduit gris','d8d3c8','b3aca0'), ('Enduit ocre','e3bd84','bf935a'),
        ('Pavé','b3a898','897f73'), ('Pavé clair','c9bda9','a39783'), ('Asphalte','77757a','5c5a60'),
        ('Herbe','8aa353','607c3b'), ('Pré','9cb060','6f8a43'), ('Sable','dccba8','bba57e'), ('Terre','94795a','6c553e'),
        ('Buis','55763a','3a572a'), ('Vigne','7d9a43','55722f'), ('Lavande','9483b8','6b5c92'), ('Béton','dcd7cb','bab3a5')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade in (('Tuffeau','f3e8d2','dbc9a7'), ('Tuffeau ancien','e8d9ba','c9b48c'), ('Pierre du quai','bdb09c','958973'), ('Moellon','8f8780','67615f')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.6,2.8,3.1),.013)),True)
# Schist lies in thin beds.
city_bond(surface('Schiste','655f60',.82,texture=('414149',(1.7,1.7,12.),.03)),True,course=.097)
city_bond(surface('Tuffeau patiné','d8cbb4',.84,texture=('b7a992',(2.2,2.2,3.8),.023)),True,course=.125)
surface('Étendard','1d4072',.77)
surface('Rocher','8f867b',.9,texture=('5d575a',(2.3,2.3,13.),.05))
surface('Rocher sombre','6f6a6b',.9,texture=('4a474d',(2.3,2.3,13.),.05))
for name,tone,shade in (('Ardoise','566274','3a4454'), ('Ardoise bleue','61708a','424f66'), ('Ardoise sombre','485263','323b4a'), ('Ardoise claire','707c8e','505a6a')):
    city_bond(surface(name,tone,.56,texture=(shade,(1.4,1.6,2.3),.013)),course=.07)
for name,tone,shade in (('Brique','b3614a','86402f'), ('Torchis crème','f4e6c9','dac49b'), ('Torchis blanc','f7f1e4','ddd1bb'), ('Torchis jaune','efd091','d0a660'),
                        ('Torchis brique','c98063','a35d45'), ('Bois rouge','8d3429','632218'), ('Bois brun','64452f','42291b'), ('Bois gris','727f87','515c64'),
                        ('Bois vert','4d7560','34543f'), ('Bois bleu','44708f','2d4d66'), ('Bois','8a5f41','593a26'), ('Ponton','b08a63','855f3f')):
    surface(name,tone,.68,texture=(shade,(3.1,3.3,2.2),.008))
for name,tone,rough,metal in (('Zinc','9aa8b4',.42,.4), ('Fonte','3f4a4c',.45,.3), ('Acier','c3cacf',.4,.35), ('Or','e6b553',.3,.65), ('Toile','fbf4e2',.75,0.),
                              ('Voile','fffaf0',.7,0.), ('Coque blanche','f8f5ec',.4,0.), ('Marquage','f1eee4',.7,0.)):
    surface(name,tone,rough,metal)
surface('Meurtrière','1f1e24',.8)
surface('Bassin','7fb0bb',.12)
surface('Verre de lanterne','ffd795',.3,glow=2.4)
shader = surface('Vitrail','4b5a70',.22,.2,glow=.3).node_tree.nodes['Principled BSDF']
shader.inputs['Emission Color'].default_value = color('ffb464')
for frame,phase in moments:                              # church windows, dark by day
    key(shader.inputs['Emission Strength'],'default_value',dict(night=.75,dusk=.55,evening=.3,dawn=.22).get(phase,.02),frame)
ardoises = 'Ardoise','Ardoise bleue','Ardoise sombre','Ardoise','Ardoise claire'
enduits = 'Tuffeau','Enduit crème','Tuffeau ancien','Enduit blanc','Tuffeau','Enduit sable','Enduit gris','Enduit rose','Tuffeau ancien'
colombes = (('Bois brun','Torchis crème'), ('Bois rouge','Torchis crème'), ('Bois gris','Torchis blanc'), ('Bois brun','Torchis brique'),
            ('Bois vert','Torchis blanc'), ('Bois rouge','Torchis jaune'), ('Bois bleu','Torchis blanc'))


# --- Geometry ----------------------------------------------------------------------------
class Cadre(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up. lean tips it over, as old houses do."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1., lean=(0.,0.)):
        super().__init__()
        self.into, self.at, self.lean, self.turn = into, (x,d,z), lean, turn
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        u, v = u+self.lean[0]*w, v+self.lean[1]*w
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Cadre) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        a, b = self.lean
        self.into.add([(x+self.c*(u+a*w)-self.s*(v+b*w),d+self.s*(u+a*w)+self.c*(v+b*w),z+self.k*w) for u,v,w in vs],fs,m)


def doux(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def entre(a, b, t):
    return tuple(p+(q-p)*t for p,q in zip(a,b))


def plat(f, u, y, z, w, h, m):
    """An upright pane in the plane v = y, centred on u, from z up."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def planche(f, low, m, t=.04):
    """A sloping board over four corners: left and right of the near edge, then of the far edge."""
    f.add([*low,*((u,v,w+t) for u,v,w in low)],((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),m)


# The river: s metres downstream, t metres across towards the castle, both from its middle in front of the river front.
FLOT = radians(27.)
cf, sf = cos(FLOT), sin(FLOT)
RIVE = 11.5                                              # half the width of the river


def rive(s, t):
    return s*cf+t*sf, -22.-s*sf+t*cf


def lieu(x, d):
    return x*cf-(d+22.)*sf, x*sf+(d+22.)*cf


ville = bd.City('Angers',1230,near=15.,far=92.,top=.4165,level=VILLE,turn=.36,shrink=.4,cell=(8.6,7.2),storey=.5,pitch=.4,street=.55,
                haze=(.04,.44),paint=70.,start=2.)
# The corners of the castle, and the number of towers from each to the next.
NORD, OUEST, SUD, EST, FOND = rive(-11.8,16.2), rive(0.,16.2), (17.85,3.1), (13.4,10.6), (1.3,6.4)
cotes = (NORD,OUEST,3), (OUEST,SUD,4), (SUD,EST,3), (EST,FOND,4), (FOND,NORD,3)
BASSE = (9.5,-39.7), (17.1,-17.8)                        # Pont de la Basse-Chaîne, from the near bank to the far one
VERDUN = rive(-14.6,-RIVE), rive(-14.6,RIVE)


def le_long_du_pont(pont, x, d):
    """Distance beyond the near end of a bridge, and to the side of its axis."""
    (a,b), (c,e) = pont
    l = hypot(c-a,e-b)
    return ((x-a)*(c-a)+(d-b)*(e-b))/l, ((x-a)*(e-b)-(d-b)*(c-a))/l


BERGE = -.74                                             # the towpath at the water's edge on the near bank


def terrain(x, d):
    """Height of the ground on both banks. The near one slopes down to a towpath, so the boats lie open to view."""
    s, t = lieu(x,d)
    if t < 0.:
        return BERGE+(-.1-BERGE)*doux((-t-12.9)/2.6)+.14*doux((-t-15.6)/5.)
    if t < 13.62 and s < -13.5 or t < 13.6:
        return 0.
    z = ville.ground(x,d)-(VILLE-.75)*(1.-doux((t-13.7)/15.))
    return z*(doux((t-13.6)/2.) if s > -13.5 else 1.)


def rampe(a):
    """The roadway of the near approach to a bridge, a metres beyond its near end."""
    return -.05+.97*doux((a+7.4)/7.)


def sol(x, d):
    """The same with the ramps of the bridges on it."""
    z = terrain(x,d)
    if lieu(x,d)[1] < -10.:
        for pont in (BASSE,VERDUN):
            a, o = le_long_du_pont(pont,x,d)
            if -7.4 < a < .5 and abs(o) < 1.05:
                z = max(z,rampe(a))
    return z


def dedans(x, d, marge=0.):
    """Whether a point lies within marge of the castle."""
    for a,b,_ in cotes:
        l = hypot(b[0]-a[0],b[1]-a[1])
        if ((x-a[0])*(b[1]-a[1])-(d-a[1])*(b[0]-a[0]))/l > marge:
            return False
    return True


def bati(x, d):
    """Where the far town may stand."""
    s, t = lieu(x,d)
    return t > 26.8 and not dedans(x,d,2.2) and not (-8.8 < x < -.4 and d < 13.5) and not (x > 12. and d < 3.5)


def bande(p, points, large, m, lift=.014, pas=1.1):
    """A street or path with mitred bends that follows the ground."""
    fin = [points[0]]
    for (a,b),(c,e) in zip(points,points[1:]):
        n = max(1,round(hypot(c-a,e-b)/pas))
        fin += [(a+(c-a)*i/n,b+(e-b)*i/n) for i in range(1,n+1)]
    angles = [atan2(v-d,u-x) for (x,d),(u,v) in zip(fin,fin[1:])]
    bords = []
    for i,(x,d) in enumerate(fin):
        s, t = angles[max(0,i-1)], angles[min(i,len(angles)-1)]
        k = .5*large/cos(.5*(s-t))
        bords.append([(x-j*k*sin(.5*(s+t)),d+j*k*cos(.5*(s+t))) for j in ((-1,0,1) if large > 1. else (-1,1))])
    for a,b in zip(bords,bords[1:]):
        for j in range(len(a)-1):
            p.face([(*q,sol(*q)+lift) for q in (a[j],b[j],b[j+1],a[j+1])],m)
        for q,r in ((a[0],b[0]),(b[-1],a[-1])):           # edges down into the ground, whose mesh is coarser
            p.face([(*q,sol(*q)-.14),(*r,sol(*r)-.14),(*r,sol(*r)+lift),(*q,sol(*q)+lift)],m)


def courbe(points, n=6):
    """A smooth line through a list of points."""
    q, out = [points[0],*points,points[-1]], []
    for a,b,c,e in zip(q,q[1:],q[2:],q[3:]):
        for i in range(n):
            t = i/n
            out.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in range(len(b))))
    return out+[points[-1]]


def profil(p, s0, s1, rows, m, pas=1.4):
    """Extrude a cross section of (t, z) along the river. It faces to the left of its own direction."""
    n = max(1,round((s1-s0)/pas))
    for i in range(n):
        a, b = s0+(s1-s0)*i/n, s0+(s1-s0)*(i+1)/n
        for (t,z),(r,h) in zip(rows,rows[1:]):
            p.face([(*rive(a,t),z),(*rive(b,t),z),(*rive(b,r),h),(*rive(a,r),h)],m)


# --- The river and its quays -------------------------------------------------------------
# What is under way on the river: kind, place, bearing against the stream's own, length, beam and how much water it stirs up.
routes = [('promenade',6.4,7.4,pi+.03,5.4,1.2,1.), ('gabare',-4.9,.9,.12,3.6,.8,.4), ('toue',12.6,-4.6,pi+.12,2.3,.6,.25), ('huit',1.6,-6.1,.04,3.3,.5,.3),
          ('quatre',-9.4,-5.2,pi-.05,2.2,.4,.25), ('huit',-24.,3.4,.03,3.2,.5,.3), ('canot',-20.5,-3.6,pi+.2,1.3,.45,.9),
          ('derive',.9,3.6,.55,1.05,.4,.22), ('derive',3.3,1.1,.35,1.05,.4,.22), ('derive',5.,3.9,.6,1.05,.4,.22), ('derive',7.6,1.4,.3,1.05,.4,.22),
          ('derive',9.7,4.1,.5,1.05,.4,.22), ('derive',10.4,-.9,.4,1.05,.4,.22), ('derive',5.9,-1.9,pi+.5,1.05,.4,.22), ('derive',18.6,2.2,.4,1.05,.4,.22)]

group('09  •  La Maine')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .024
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .1
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('1f5260'), color('639ba4')
# The wakes are a field on the water. Foam closes where it is high and breaks up into flecks where it is low.
ecume, grain, seuil, blanc, corps = (nt.nodes.new('ShaderNode'+k) for k in ('Attribute','TexNoise','MapRange','BsdfDiffuse','MixShader'))
ecume.attribute_name = 'Ecume'
grain.inputs['Scale'].default_value = 3.4
somme = nt.nodes.new('ShaderNodeMath')
somme.operation = 'MULTIPLY_ADD'
somme.inputs[1].default_value = 1.35
seuil.inputs['From Min'].default_value, seuil.inputs['From Max'].default_value = 1.,1.35
blanc.inputs[0].default_value = color('f2faf8')
nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'],grain.inputs[0])
nt.links.new(ecume.outputs['Fac'],somme.inputs[0])
nt.links.new(grain.outputs['Fac'],somme.inputs[2])
nt.links.new(somme.outputs[0],seuil.inputs[0])
for a,b in ((seuil.outputs[0],corps.inputs[0]),(shader.outputs[0],corps.inputs[1]),(blanc.outputs[0],corps.inputs[2]),(corps.outputs[0],nt.nodes['Material Output'].inputs['Surface'])):
    nt.links.new(a,b)


def onde(i, j):
    s, t = -64.+.4*i, -11.7+23.4*j/64
    a = sin(.5*s+.7*t)
    return xyz(*rive(s,t),EAU+.013*sin(1.6*s+1.1*t+a)+.008*sin(3.7*s-1.3*t+.6*a)+.005*sin(2.3*t+5.1*s))


def sillage(s, t):
    """White water at the bow and behind the boats under way."""
    out = 0.
    for _,a,b,cap,l,large,force in routes:
        u, v = (s-a)*cos(cap)+(t-b)*sin(cap), abs((t-b)*cos(cap)-(s-a)*sin(cap))
        q = .5*l-u                                        # behind the bow
        if -.2 < q < 4.*l and v < 2.5:
            bras = exp(-((v-.5*large*min(1.,q/(.22*l))-.16*max(0.,q-.12*l))/(.09+.03*q))**2)*exp(-max(0.,q)/(1.5*l**.6))
            suite = exp(-(v/(.42*large+.09*max(0.,q-l)))**2)*exp(-(q-l)/(1.9*l**.6)) if q > .97*l else 0.
            out = max(out,force*max(.9*bras,suite))
    return out


maine = grid_mesh('La Maine',320,64,onde,'Fjord')
maine.data.attributes.new(name='Ecume',type='FLOAT',domain='POINT').data.foreach_set('value',
    [sillage(*(lambda x,d: lieu(x,d))(C*v.co.x-S*v.co.y,S*v.co.x+C*v.co.y)) for v in maine.data.vertices])

group('10  •  Les rives')
CALE = 4., 6.                                             # a paved slipway cuts through the quay


def nappe(name, ss, ts, mat, enfoncer=lambda x,d: 0.):
    """Ground along the river over the lines s and t. mat(s, t) names the finish of a cell, or None for a hole."""
    p, m = [xyz(x,d,terrain(x,d)-enfoncer(x,d)) for x,d in (rive(s,t) for s in ss for t in ts)], len(ts)
    fs, ids, slots = [], [], {}
    for i in range(len(ss)-1):
        for j in range(m-1):
            if (k := mat((ss[i]+ss[i+1])/2,(ts[j]+ts[j+1])/2)):
                fs.append((i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1))
                ids.append(slots.setdefault(k,len(slots)))
    return mesh(name,p,fs,list(slots),indices=ids)


def etoffe(s, t):
    if CALE[0] < s < CALE[1] and t > -15.6:
        return None
    if 13.1 < s < 18.4 and -30.5 < t < -20.9:
        return 'Pavé clair'                              # the little square
    return 'Pavé clair' if t > -12.9 else 'Herbe' if t > -20.9 else 'Pavé clair' if t > -22.4 else 'Pavé'


bords = sorted({-62.+i for i in range(125)} | {13.1,18.4})
lignes = [-57.,-52.,-48.,-44.,-40.,-36.,-33.,-30.5,-28.,-26.,-24.,-22.4,-21.6,-20.9,-19.9,-18.8,-17.7,-16.6,-15.6,-15.1,-14.6,-14.1,-13.6,-13.2,-12.9,-12.2,-RIVE]
nappe('Road bed',bords,lignes,etoffe)
p = city_parts()
for s0,s1 in ((-62.,CALE[0]),(CALE[1],62.)):
    profil(p,s0,s1,[(-RIVE+.04,BERGE+.04),(-RIVE+.04,BERGE-.1),(-RIVE,BERGE-.1),(-RIVE,EAU-1.4)],'Pierre du quai')
    profil(p,s0,s1,[(-RIVE-.3,BERGE-.05),(-RIVE-.3,BERGE+.05),(-RIVE+.04,BERGE+.05)],'Tuffeau ancien')
q = Cadre(p,*rive(CALE[0],-15.6),0.,-FLOT)
L, B = CALE[1]-CALE[0], 5.4
cale = lambda v: -.1-1.3*v/B
# The sides change places with the sloping towpath where the slipway
# enters the Maine. Run the paving underneath both returns at that joint.
ground_patch('Pavé', (CALE[0]-.35,CALE[0]+2.35), (-15.8,-9.8),
             lambda u,v: min(cale(v+15.6),terrain(*rive(CALE[0],v))), cells=(6,12), place=rive, below=.05)
q.face([(0,0,cale(0)),(L,0,cale(0)),(L,B,cale(B)),(0,B,cale(B))],'Pavé')
for k in range(1,10):
    z = cale(.42*k)
    q.face([(0,.42*k,z+.012),(L,.42*k,z+.012),(L,.42*k+.07,z-.005),(0,.42*k+.07,z-.005)],'Pierre du quai')
for u,k in ((0,CALE[0]),(L,CALE[1])):
    for a,b in zip(lignes,lignes[1:]):
        if a > -15.61:
            v = [(u,a+15.6,cale(a+15.6)-.02),(u,b+15.6,cale(b+15.6)-.02),(u,b+15.6,terrain(*rive(k,b))+.02),(u,a+15.6,terrain(*rive(k,a))+.02)]
            q.face(v,'Pierre du quai')
            q.face(v[::-1],'Pierre du quai')
profil(p,-62.,62.,[(RIVE,EAU-1.4),(RIVE,-.1)],'Pierre du quai')
profil(p,-62.,62.,[(RIVE-.04,-.1),(RIVE-.04,.05),(RIVE+.3,.05),(RIVE+.3,0.)],'Tuffeau ancien')
profil(p,-62.,-13.6,[(13.62,-.1),(13.66,.95),(13.86,.95),(13.86,.6)],'Moellon')
p.draw('Murs des quais',0,0,0)
nappe('Road bed',[-62.+4*i for i in range(32)],[RIVE+.2,12.3,13.6],lambda s,t: 'Pavé clair' if t < 12.3 else 'Asphalte')


def verger(s, t):
    return 'Herbe' if s > -13.5 and not (s < -.5 and t > 24.) else 'Pavé'


nappe('Road bed',[-62.+1.24*i for i in range(101)],[13.6,14.1,14.6,15.2,16.,17.,18.2,19.6,21.2,23.,25.,27.,29.,31.,34.,37.,40.,43.],verger,
      lambda x,d: .02+(.2*doux((lieu(x,d)[1]-27.)/3.) if bati(x,d) else 0.))

# --- The castle --------------------------------------------------------------------------
group('11  •  Le château')
GROSSE = 1.13                                            # radius of the towers in sight
tours = [(*entre(a,b,i/n),k,i) for k,(a,b,n) in enumerate(cotes) for i in range(n)]


def pied(x, d):
    """Where the walls stand: high on the rock over the river, lower along the boulevard."""
    s, t = lieu(x,d)
    if t > 17.5 and x < 6.:
        return 1.7
    return 2.4-1.*doux((s+11.8)/12.) if t < 17.5 else 1.2+.2*doux((x-8.)/9.)


# Broad courses of tuffeau in the schist, at the same heights on every tower and wall.
rayures, z = [(HAUT-.12,HAUT-.5,'Schiste')], HAUT-.5
for _ in range(5):
    rayures += [(z,z-.35,'Tuffeau'),(z-.35,z-.77,'Schiste')]
    z -= .77


def couches(z0):
    """The bands above a foot at z0, with the batter cut into steps."""
    for top,low,m in rayures:
        if top > z0+.02:
            yield max(z0,low), top, m
    z = rayures[-1][1]
    while z > z0+.02:
        yield max(z0,z-.45), z, 'Schiste'
        z -= .45


def fruit(z, z0):
    """How far the batter stands out."""
    return .32*max(0.,1.-(z-z0)/1.25)**1.3


MOULIN = HAUT+1.19


def tour(p, x, d, r, z0, n=36):
    def ring(a, z, b, h, m):
        c = [(cos(tau*i/n),sin(tau*i/n)) for i in range(n)]
        p.add([(x+u*a,d+v*a,z) for u,v in c]+[(x+u*b,d+v*b,h) for u,v in c],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
    for lo,hi,m in couches(z0-.5):
        ring(r+fruit(lo,z0),lo,r+fruit(hi,z0),hi,'Tuffeau patiné' if m=='Tuffeau' else m)
    h = MOULIN if (x,d)==NORD else HAUT
    if h > HAUT:
        ring(r,HAUT-.12,r,HAUT+.225,'Tuffeau patiné')
        ring(r,HAUT+.225,r,h-.12,'Schiste')
        for i in range(10):
            g = Cadre(p,x,d,HAUT+.314,tau*i/10)
            g.block(0.,-r,.238,.21,.062,.476,'Tuffeau ancien')
            plat(g,0.,-r-.034,.048,.131,.384,'Meurtrière')
        lathe(p,x,d,[(h-.16,.876),(h-.112,.876),(h-.112,.641),(h-.06,.641),(h-.06,.431),(h-.016,.431)],'Ardoise claire',24)
    ring(r+.05,h-.12,r+.05,h,'Tuffeau')
    ring(r,h-.12,r+.05,h-.12,'Tuffeau')
    ring(r+.05,h,r-.2,h,'Tuffeau')
    ring(r-.2,h,r-.2,h-.16,'Tuffeau ancien')
    p.face([(x+(r-.2)*cos(tau*i/n),d+(r-.2)*sin(tau*i/n),h-.16) for i in range(n)],'Pavé clair')


p = city_parts()
for x,d,k,i in tours:
    tour(p,x,d,GROSSE if k < 2 or (k == 2 and i == 0) else 1.,pied(x,d))
ob = p.draw('Château • tours',0,0,0)
ob.data.polygons.foreach_set('use_smooth',[len(f.vertices) == 4 for f in ob.data.polygons])
p = city_parts()
CHEMIN = HAUT-.07                                        # the wall walk, a hand lower than the towers
for (a,b,*_),(c,e,*_) in zip(tours,tours[1:]+tours[:1]):
    l = hypot(c-a,e-b)
    n = (e-b)/l, (a-c)/l                                 # outwards
    za, zb = pied(a,b), pied(c,e)

    def au(k, o, z):
        x, d = entre((a,b),(c,e),.88/l+(1.-1.76/l)*k)
        return x+n[0]*o, d+n[1]*o, z
    z0 = min(za,zb)
    for lo,hi,m in couches(z0-.4):
        hi = min(hi,CHEMIN-.1)
        p.face([au(0,.2+fruit(lo,z0),lo),au(1,.2+fruit(lo,z0),lo),au(1,.2+fruit(hi,z0),hi),au(0,.2+fruit(hi,z0),hi)],'Tuffeau patiné' if m=='Tuffeau' else m)
    p.face([au(0,.25,CHEMIN-.1),au(1,.25,CHEMIN-.1),au(1,.25,CHEMIN),au(0,.25,CHEMIN)],'Tuffeau')
    p.face([au(0,.2,CHEMIN-.1),au(1,.2,CHEMIN-.1),au(1,.25,CHEMIN-.1),au(0,.25,CHEMIN-.1)][::-1],'Tuffeau')
    p.face([au(0,.25,CHEMIN),au(1,.25,CHEMIN),au(1,.12,CHEMIN),au(0,.12,CHEMIN)],'Tuffeau')
    p.face([au(1,.12,CHEMIN-.12),au(0,.12,CHEMIN-.12),au(0,.12,CHEMIN),au(1,.12,CHEMIN)],'Tuffeau ancien')
    p.face([au(0,.12,CHEMIN-.12),au(1,.12,CHEMIN-.12),au(1,-.3,CHEMIN-.12),au(0,-.3,CHEMIN-.12)],'Pavé clair')
    p.face([au(1,-.3,COUR),au(0,-.3,COUR),au(0,-.3,CHEMIN-.12),au(1,-.3,CHEMIN-.12)],'Moellon')
    if (a,b) in (NORD,OUEST) or (c,e)==OUEST:
        # Temporary banners hung clear of the stone. The gold lily is sewn
        # on the front of each one, the hem following its two pointed tails.
        f = Cadre(p,*au(.5,.386,CHEMIN),atan2(e-b,c-a))
        f.tube((-.552,0.,.09),(.552,0.,.09),.03,'Or',n=6)
        for side in (-1,1):
            f.tube((side*.43,0.,.09),(side*.43,.32,-.016),.023,'Fonte',n=5)
            f.face([(0.,0.,-1.273),(side*.394,-.051,-1.539),(side*.394,-.01,.09),(0.,0.,.09)][::side],'Étendard')
            f.face([(0.,0.,-1.341),(side*.394,-.051,-1.607),(side*.394,-.051,-1.539),(0.,0.,-1.273)][::side],'Or')
            lobe = [(0.,-.077,-.77),(side*.106,-.077,-.568),(side*.196,-.077,-.534),
                    (side*.24,-.077,-.594),(side*.231,-.077,-.683)]
            for start,end in zip(lobe,lobe[1:]):
                f.tube(start,end,.042,'Or',n=5)
        f.face([(0.,-.078,-1.056),(.089,-.078,-.525),(0.,-.078,-.298),(-.089,-.078,-.525)],'Or')
        f.block(0.,-.085,-.777,.338,.04,.064,'Or')
p.draw('Château • courtines',0,0,0)
mesh('Castle hill',[xyz(x,d,COUR) for x,d,*_ in tours],[tuple(range(len(tours)))],'Sable')
# Arrow slits.
p = city_parts()
for x,d,k,i in tours:
    if k > 1 and (k,i) != (2,0):
        continue
    a, b, _ = cotes[k]
    face = atan2(b[1]-a[1],b[0]-a[0])-(.4 if i == 0 else 0.)
    for j,o in enumerate((-.75,0.,.75)):
        f = Cadre(p,x,d,0.,face+o)
        for z in ((3.62,5.16) if j%2 else (4.39,5.93)):
            f.block(0,-GROSSE,z+.17,.187,.041,.415,'Tuffeau ancien')
            plat(f,0,-GROSSE-.025,z,.085,.34,'Meurtrière')
            plat(f,0,-GROSSE-.026,z+.076,.142,.051,'Meurtrière')
    # The pale caps used to read as featureless discs in the view from the Maine.
    h = MOULIN if (x,d)==NORD else HAUT
    for j in range(16):
        a = tau*j/16
        b = tau*(j+1)/16
        u,v = x+GROSSE*.89*cos(a), d+GROSSE*.89*sin(a)
        p.vertical(u,v,h,h+.162,.016,'Fonte',n=4)
        p.tube((u,v,h+.153),(x+GROSSE*.89*cos(b),d+GROSSE*.89*sin(b),h+.153),.014,'Fonte',n=4)
        if j%4==2:
            p.vertical(u,v,h+.155,h+.24,.041,'Verre de lanterne',n=6)
    for j in range(6):
        f = Cadre(p,x,d,HAUT-.437,face+(j-2.5)*.48)
        f.block(0.,-GROSSE-.019,0.,.147,.103,.211,'Tuffeau ancien')
        plat(f,0.,-GROSSE-.075,-.036,.075,.083,'Meurtrière')
p.draw('Château • meurtrières',0,0,0)


def contour(o, pas=.42):
    """A line o metres outside the walls, from behind the north tower round the river front to the boulevard: x, d and the bearing out."""
    out = []
    for (a,b,_),(k0,k1),coin in ((cotes[4],(.35,1.),True),(cotes[0],(0.,1.),True),(cotes[1],(0.,.62),False)):
        l = hypot(b[0]-a[0],b[1]-a[1])
        n = atan2(a[0]-b[0],b[1]-a[1])
        for i in range(m := max(1,round(l*(k1-k0)/pas))):
            x, d = entre(a,b,k0+(k1-k0)*i/m)
            out.append((x+o*cos(n),d+o*sin(n),n))
        if coin:
            c = cotes[0] if a == FOND else cotes[1]
            t = atan2(c[0][0]-c[1][0],c[1][1]-c[0][1])
            turn = (t-n)%tau
            for i in range(1,q := max(2,round(turn/.22))):
                out.append((b[0]+o*cos(n+turn*i/q),b[1]+o*sin(n+turn*i/q),n+turn*i/q))
    return out


crete = contour(1.68)
LITS = 13


def rocher(i, j):
    """The schist cliff. Its beds jut out by turns, and clefts run down through them."""
    x, d, n = crete[i]
    top = pied(x-1.7*cos(n),d-1.7*sin(n))
    o = .75*min(1.,.25+.45*top)
    low = sol(x+o*cos(n),d+o*sin(n))-.15
    k = j/LITS
    lit = (0.,.13,.02,.17,.05,.12,-.02,.15,.03,.1,0.,.12,.03,0.)[j]
    fente = -.2*max(0.,bd._fractal(.42*i,.13*j,11,2)-.12)-.12*max(0.,sin(.83*i+.4*sin(.31*i)))**6
    out = o*(1.-k)**1.2+(lit*(.55+.9*bd._fractal(.3*i,3.1*j,5,2))+fente+.16*bd._fractal(.55*i,.9*j,7,3))*sin(pi*min(1.,k+.1))**.6
    z = low+(top-low)*(k+.03*bd._fractal(.35*i,1.7*j,9,2)*sin(pi*k))
    return xyz(x+out*cos(n),d+out*sin(n),z)


p = city_parts()
points = [[rocher(i,j) for j in range(LITS+1)] for i in range(len(crete))]
falaise = grid_mesh('Falaise de schiste',len(crete)-1,LITS,lambda i,j: points[i][j],'Rocher')
falaise.data.materials.append(material('Rocher sombre'))
for f in falaise.data.polygons:
    f.use_smooth = False
    i, j = divmod(f.index,LITS)
    f.material_index = 1 if (j+int(9.+5.*bd._fractal(.035*i,.7,3,2)))%5 == 1 else 0
p = city_parts()
interieur = contour(.1)
for a,b,c,e in zip(crete,crete[1:],interieur[1:],interieur):
    p.face([(q[0],q[1],pied(q[0]-(1.7 if q in (a,b) else .1)*cos(q[2]),q[1]-(1.7 if q in (a,b) else .1)*sin(q[2]))) for q in (a,b,c,e)],'Pré')
p.draw('Castle hill',0,0,0)


def cour(a, b):
    """Inside the castle: a metres along the river front from the north tower, b metres in from it."""
    return NORD[0]+a*cf+b*sf, NORD[1]-a*sf+b*cf


def pignon(f, w, l, z, rise, m, mur, o=.06, faite='Zinc'):
    """A gabled roof with its ridge along v, over walls w wide and l long."""
    a, b = w/2+o, l/2+.03
    e = z-rise*o/(w/2)
    for s in (-1,1):
        q = [(s*a,-b,e),(s*a,b,e),(0,b,z+rise),(0,-b,z+rise)]
        f.face(q if s > 0 else q[::-1],m)
        q = [(-w/2,s*l/2,z),(w/2,s*l/2,z),(0,s*l/2,z+rise)]
        f.face(q if s < 0 else q[::-1],mur)
        for k in (-1,1):                                  # the coping of the gable
            f.tube((k*w/2,s*(l/2+.02),z),(0,s*(l/2+.02),z+rise+.03),.035,mur,n=4)
    f.tube((0,-b,z+rise),(0,b,z+rise),.03,faite,n=5)


def ogive(f, u, y, z, w, h, m, n=5):
    """A pointed pane, h to its tip."""
    r, side = h-.87*w, []
    for i in range(n+1):
        a = pi/3*i/n
        side.append((u+w/2-w*(1-cos(a)),z+r+w*sin(a)))
    f.face([(u-w/2,y,z),(u+w/2,y,z),*[(a,y,b) for a,b in side],*[(2*u-a,y,b) for a,b in side[-2::-1]]],m)


AXE = atan2(.85,-.52)-pi/2                               # the choir of a church lies towards this bearing
p = city_parts()
x, d = cour(2.95,6.7)
q = Cadre(p,x,d,COUR,AXE)                                # Sainte-Geneviève
w, l, h = 1.45, 3.3, 1.75
q.block(0,0,h/2,w,l,h,'Tuffeau')
pignon(q,w,l,h,1.55,'Ardoise','Tuffeau')
ogive(q,0,-l/2-.02,.75,.72,1.5,'Tuffeau ancien')
ogive(q,0,-l/2-.03,.82,.58,1.32,'Vitrail')
for u in (-.1,.1):
    plat(q,u,-l/2-.035,.82,.03,.98,'Tuffeau')
for u in (-.18,.0,.18):
    archivolt(q,u,-l/2-.045,1.62 if u else 1.8,.075,.085,.025,.012,'Tuffeau',8,0.,tau)
arch(q,-.45,-l/2-.02,0.,.3,.6,.15,'Bois brun')
for s in (0,pi):
    f = Cadre(q,0,0,0,s+pi/2)
    for i in range(3):
        u = (i-1)*1.02
        ogive(f,u,-w/2-.02,.5,.42,1.1,'Vitrail')
        f.block(u+.51,-w/2-.06,.7,.13,.18,1.4,'Tuffeau')
    f.block(-1.53,-w/2-.06,.7,.13,.18,1.4,'Tuffeau')
lathe(q,0,.35,[(h+1.35,.13),(h+1.75,.12)],'Ardoise sombre',8)
lathe(q,0,.35,[(h+1.75,.17),(h+2.7,.005)],'Ardoise',8)
q.vertical(0,.35,h+2.65,h+2.85,.012,'Or',n=4)
x, d = cour(7.45,8.2)
q = Cadre(p,x,d,COUR,AXE)                                # the royal lodge
q.block(0,0,.8,3.9,1.5,1.6,'Tuffeau')
f = Cadre(q,0,0,1.6,pi/2)
pignon(f,1.5,3.9,0.,1.45,'Ardoise bleue','Tuffeau')
for i in range(6):
    u = (i-2.5)*.6
    for z in (.18,.95):
        plat(q,u,-.765,z-.03,.3,.5,'Tuffeau ancien')
        plat(q,u,-.775,z,.22,.42,sort.choice(('cool','smoke','cool','honey','cool')))
    if i%2:
        q.block(u,-.55,1.78,.36,.4,.42,'Tuffeau')
        plat(q,u,-.76,1.66,.22,.3,('cool','honey','smoke')[i//2])
        pignon(Cadre(q,u,-.5,0.),.4,.5,1.98,.36,'Ardoise bleue','Tuffeau',.03)
lathe(q,-1.95,-.7,[(0,.34),(2.3,.34)],'Tuffeau',8,pi/8)
lathe(q,-1.95,-.7,[(2.3,.4),(3.35,.01)],'Ardoise bleue',8,pi/8)
for u in (-1.2,.4,1.75):
    q.block(u,.1,2.95,.16,.34,.66,'Tuffeau ancien')
    q.block(u,.1,3.3,.22,.4,.05,'Brique')
q = Cadre(p,12.9,5.5,COUR,radians(22.))                  # the governor's lodge
q.block(0,0,.65,4.4,1.4,1.3,'Tuffeau ancien')
rings(q,[[(u*a,v*b,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for a,b,z in ((2.27,.77,1.3),(2.27,.77,1.34),(1.6,.03,2.3))],'Ardoise')
for i in range(7):
    plat(q,(i-3)*.6,-.71,.15,.24,.44,sort.choice(('cool','smoke','cool','honey','cool')))
    plat(q,(i-3)*.6,-.71,.76,.24,.38,sort.choice(('cool','smoke','cool','honey','cool')))
for u in (-1.5,1.5):
    q.block(u,0,2.1,.2,.4,.9,'Brique')
p.draw('Château • chapelle et logis',0,0,0)
# Lawns in the court, then the terraces: a small vineyard on the left, clipped box and lavender on the right.
p = city_parts()
for coins in (((10.1,-2.9),(12.6,-.4),(10.4,2.),(8.4,-.6)),((13.3,.3),(16.2,3.2),(14.9,5.),(11.5,2.9)),((8.6,6.2),(11.2,7.4),(10.7,8.9),(7.,7.9))):
    p.face([(x,d,COUR+.02) for x,d in coins],'Herbe')
for i in range(6):
    x, d = cour(2.9,2.1+.42*i)
    q = Cadre(p,x,d,COUR,-FLOT)
    q.block(0,0,.13,3.6,.17,.26,'Vigne')
for i in range(2):
    for j in range(2):
        x, d = cour(6.5+3.*i,2.7+2.1*j)
        q = Cadre(p,x,d,COUR,-FLOT)
        q.block(0,0,.02,2.54,1.64,.05,'Herbe')
        for u,v,a,b in ((0,-.8,2.6,.1),(0,.8,2.6,.1),(-1.25,0,.1,1.5),(1.25,0,.1,1.5)):
            q.block(u,v,.11,a,b,.16,'Buis')
        for k in range(4):
            q.block((k-1.5)*.52,0,.1,.3,1.1,.13,'Lavande' if (i+j)%2 else ('Buis','c8505f')[k%2])
        for u in (-1.25,1.25):
            for v in (-.8,.8):
                lathe(q,u,v,[(.1,.13),(.55,.02)],'Buis',7)
p.draw('Château • jardin',0,0,0)

# --- Bridges -----------------------------------------------------------------------------
group('12  •  Les ponts')


def pont_de_pierre(p, bout, n, large, tablier, m='Pierre du quai'):
    """A masonry bridge between two points with n flat arches. tablier(u) is the height of its roadway."""
    (a,b), (c,e) = bout
    L = hypot(c-a,e-b)
    q = Cadre(p,a,b,0.,atan2(e-b,c-a))
    pile, bord = .55, .5
    w = (L-2*bord-(n-1)*pile)/n
    arches = [(bord+i*(w+pile),bord+i*(w+pile)+w) for i in range(n)]
    cuts = sorted({round(u,4) for u in [L*i/70 for i in range(71)]+[a+(b-a)*(1-cos(pi*k/14))/2 for a,b in arches for k in range(15)]})
    naissance, H = EAU+.35, large/2
    for s,t in zip(cuts,cuts[1:]):
        if t-s < .002:
            continue
        lo, vide = (-2.4,-2.4), next((g for g in arches if g[0] < (s+t)/2 < g[1]),None)
        if vide:
            i, j = vide
            fleche = tablier((i+j)/2)-.26-naissance
            lo = tuple(naissance+fleche*sqrt(max(0.,1.-((2*u-i-j)/(j-i))**2)) for u in (s,t))
            q.face([(s,H,lo[0]),(t,H,lo[1]),(t,-H,lo[1]),(s,-H,lo[0])],m)
        hi = tablier(s), tablier(t)
        q.face([(s,-H,lo[0]),(t,-H,lo[1]),(t,-H,hi[1]),(s,-H,hi[0])],m)
        q.face([(t,H,lo[1]),(s,H,lo[0]),(s,H,hi[0]),(t,H,hi[1])],m)
        q.face([(s,-H,hi[0]),(t,-H,hi[1]),(t,H,hi[1]),(s,H,hi[0])],'Asphalte')
        for v in (-1,1):                                  # a heavy parapet on a string course
            for z0,z1,y0,y1,tone in ((-.06,.03,H-.12,H+.07,'Tuffeau ancien'),(.03,.32,H-.12,H+.02,m),(.32,.4,H-.15,H+.05,'Tuffeau ancien')):
                y = sorted((v*y0,v*y1))
                q.add([(u,y_,tablier(u)+h) for h in (z0,z1) for y_ in y for u in (s,t)],((4,5,7,6),(0,1,5,4),(3,2,6,7),(1,0,2,3)),tone)
    for i,j in arches:
        q.face([(i,-H,-2.4),(i,H,-2.4),(i,H,naissance),(i,-H,naissance)],m)
        q.face([(j,H,-2.4),(j,-H,-2.4),(j,-H,naissance),(j,H,naissance)],m)
        fleche = tablier((i+j)/2)-.26-naissance
        for f,u in ((q,(i+j)/2),(Cadre(q,L,0,0,pi),L-(i+j)/2)):
            archivolt(f,u,-H-.03,naissance,(j-i)/2,fleche,.12,.04,'Tuffeau ancien',14)
        # Grazing light across the vault, clear of the moving water.
        u = (i+j)/2
        feu('Pont de Verdun • voûte',xyz(*q.point(u,-.61,EAU+.29)),31.,.35,'ffc582',
            xyz(*q.point(u,-.49,naissance+fleche)))
    for k in range(n-1):
        u = arches[k][1]+pile/2
        for v in (-1,1):
            plan = [(u-.26,v*H),(u,v*(H+.5)),(u+.26,v*H)]
            rings(q,[[(g,h,z) for g,h in plan][::-v] for z in (-2.4,.05)],m)
            top = [(u-.26,v*H,.05),(u,v*(H+.5),.05),(u+.26,v*H,.05),(u,v*H,.4)]
            for g,h in ((0,1),(1,2)):
                tri = [top[g],top[h],top[3]]
                q.face(tri if v < 0 else tri[::-1],'Tuffeau ancien')
    return q


def chaussee(q, u0, u1, H, haut, bas, m, n=8, parapet=True):
    """A walled causeway, or a short span, on the axis of a bridge. haut(u) is its roadway, bas(u) the foot of its walls."""
    for i in range(n):
        s, t = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n
        q.face([(s,-H,haut(s)),(t,-H,haut(t)),(t,H,haut(t)),(s,H,haut(s))],'Asphalte')
        q.face([(s,-H,bas(s)),(t,-H,bas(t)),(t,-H,haut(t)),(s,-H,haut(s))],m)
        q.face([(t,H,bas(t)),(s,H,bas(s)),(s,H,haut(s)),(t,H,haut(t))],m)
        for v in (-1,1) if parapet else ():
            for z0,z1,y0,y1,tone in ((-.06,.03,H-.12,H+.07,'Tuffeau ancien'),(.03,.32,H-.12,H+.02,m),(.32,.4,H-.15,H+.05,'Tuffeau ancien')):
                y = sorted((v*y0,v*y1))
                q.add([(u,y_,haut(u)+h) for h in (z0,z1) for y_ in y for u in (s,t)],((4,5,7,6),(0,1,5,4),(3,2,6,7),(1,0,2,3)),tone)


p = city_parts()
verdun = pont_de_pierre(p,VERDUN,5,1.9,lambda u: .92+.28*sin(pi*min(1.,max(0.,u/23.))))
chaussee(verdun,-7.4,0.,.95,rampe,lambda u: -1.6,'Pierre du quai',10)
chaussee(verdun,23.,25.7,.95,lambda u: .92-.1*doux((u-24.)/1.7),lambda u: .55,'Pierre du quai',4)
for u in (23.35,25.5):
    verdun.block(u,0,.25,.4,1.86,.7,'Pierre du quai')
p.draw('Pont de Verdun',0,0,0)
p = city_parts()
(a,b), (c,e) = BASSE
LONG = hypot(c-a,e-b)
basse = Cadre(p,a,b,0.,atan2(e-b,c-a))
basse.block(LONG/2,0,.86,LONG,1.9,.14,'Béton')
basse.block(LONG/2,0,.935,LONG-.02,1.3,.03,'Asphalte')
for v in (-.8,.8):
    basse.block(LONG/2,v*.985,.95,LONG-.02,.3,.05,'Pavé clair')
for i in range(4):
    u = LONG*(i+1)/5
    basse.block(u,0,-.9,.34,1.3,3.,'Béton')
    for s in (-1,1):                                      # haunches over the piers
        for y0,y1 in ((-.62,-.42),(.42,.62)):
            k = [(u+s*.17,.3),(u+s*1.7,.62),(u+s*1.7,.8),(u+s*.17,.8)]
            vs = [(g,y,h) for y in (y0,y1) for g,h in k]
            basse.add(vs,[(0,1,2,3),(7,6,5,4),(0,4,5,1)] if s > 0 else [(3,2,1,0),(4,5,6,7),(1,5,4,0)],'Béton')
for v in (-.93,.93):
    for z in (1.12,1.24):
        basse.tube((0,v,z),(LONG,v,z),.012,'Acier',n=4)
    for i in range(49):
        basse.vertical(LONG*i/48,v,.93,1.24,.01,'Acier',n=4)
chaussee(basse,-7.4,0.,1.,rampe,lambda u: -1.6,'Pierre du quai',10,False)
for i in range(8):                                         # the pavements and rails run on down the ramp
    u, t = -7.2+.9*i, -6.3+.9*i
    for v in (-1,1):
        y = sorted((v*.66,v*.96))
        basse.add([(g,h,rampe(g)+z) for z in (-.02,.05) for h in y for g in (u,t)],((4,5,7,6),(0,1,5,4),(3,2,6,7)),'Pavé clair')
        for z in (.2,.32):
            basse.tube((u,v*.95,rampe(u)+z),(t,v*.95,rampe(t)+z),.012,'Acier',n=4)
        for k in range(3):
            basse.vertical(u+.3*k,v*.95,rampe(u+.3*k),rampe(u+.3*k)+.32,.01,'Acier',n=4)
fin = lambda u: .93-.12*doux((u-LONG-2.)/2.7)
chaussee(basse,LONG,LONG+4.7,1.,fin,lambda u: .6,'Béton',6,False)
for v in (-.93,.93):
    basse.tube((LONG,v,1.24),(LONG+4.6,v,1.12),.012,'Acier',n=4)
    for i in range(13):
        basse.vertical(LONG+.38*i,v,fin(LONG+.38*i),fin(LONG+.38*i)+.31,.01,'Acier',n=4)
for u in (LONG+.4,LONG+2.9):
    basse.block(u,0,.3,.36,1.9,.8,'Béton')
p.draw('Pont de la Basse-Chaîne',0,0,0)

# --- Houses ------------------------------------------------------------------------------
group('13  •  Maisons')
vitres = 'cool','cool','smoke','curtain','cool','honey','smoke','amber','cool','cool'
peintures = '5c7f95','8a4a3c','6d7f6a','c9c3b5','4f6379','9a6f4a','7c8f9b'
stores = 'b8402f','2f6b52','d3963a','34608a','8c2f3c','c8693a','5b7f4b','ddd0b4'


def trait(f, y, a, b, e, m):
    """A flat bar on the wall, from a to b in (u, z)."""
    k = .5*e/hypot(b[0]-a[0],b[1]-a[1])
    n = -(b[1]-a[1])*k, (b[0]-a[0])*k
    f.face([(a[0]-n[0],y,a[1]-n[1]),(b[0]-n[0],y,b[1]-n[1]),(b[0]+n[0],y,b[1]+n[1]),(a[0]+n[0],y,a[1]+n[1])],m)


def croisee(f, u, y, z, w, h, cadre, soin=1, volet=None):
    """A casement. soin 2 adds the sill, the mullion and a transom."""
    plat(f,u,y-.01,z-.025,w+.05,h+.05,cadre)
    plat(f,u,y-.018,z,w,h,sort.choice(vitres))
    if volet:
        for s in (-1,1):
            plat(f,u+s*.79*w,y-.02,z,.5*w,h,volet)
    if soin > 1:
        f.block(u,y-.03,z-.03,w+.1,.05,.028,cadre)
        plat(f,u+.004,y-.024,z,.014,h,'Enduit blanc')
        plat(f,u,y-.024,z+.66*h,w,.014,'Enduit blanc')


def colombage(f, w, y, z, h, n, bois, motif):
    """A storey of timber framing: windows over a row of crosses, lozenges or struts."""
    for t,e in ((.056,.045),(.41,.03),(.955,.04)):
        f.block(0,y-.008,z+t*h,w,.024,e,bois)
    pas = w/n
    for i in range(n+1):
        plat(f,(i/n-.5)*(w-.04),y-.012,z,.036,h,bois)
    for i in range(n):
        u, a, b, c = (i+.5)*pas-w/2, .5*pas-.03, z+.06*h, z+.39*h
        croisee(f,u,y-.004,z+.46*h,.58*pas,.44*h,bois)
        if motif == 'croix':
            for s in (-1,1):
                trait(f,y-.01,(u-s*a,b),(u+s*a,c),.026,bois)
        elif motif == 'losange':
            m = (b+c)/2
            for e,g in (((u-a,m),(u,b)),((u,b),(u+a,m)),((u+a,m),(u,c)),((u,c),(u-a,m))):
                trait(f,y-.01,e,g,.026,bois)
        else:
            s = 1 if i < n/2 else -1
            trait(f,y-.01,(u-s*a,b),(u+s*a,c),.03,bois)


def batiere(q, w, l, h, rise, m, mur, over=.08, rive_=.03, trim='Zinc', dick=.035):
    """A gabled roof over a body w x l, its ridge along u and its wall plate at h."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+rive_, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,-s*B,e),(s*A,-s*B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,-s*B,e-dick),(s*A,-s*B,e-dick),(s*A,-s*B,e),(-s*A,-s*B,e)],trim)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],mur)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-dick),(s*A,0,top-dick),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],trim)


def coque(q, w, l, rows, m):
    """A hipped roof from (height, inset) courses, on both sides alike."""
    rings(q,[[(u*max(.012,w/2-r),v*max(.012,l/2-r),z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,r in rows],m)


def lucarne(q, u, b, h, k, t, w, f, mur, toit, cadre='Tuffeau'):
    """A gabled dormer on the slope above v = -b, t of the way up."""
    v = -b*(1-t)-.01
    z, first = h+k*(v+b), f+.46*w
    dos, fond, e, o = v+f/k, v+first/k, w/2+.03, z+f-.02
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+first),(u-w/2,v,z+f)],mur)
    q.face([(u+w/2,v,z),(u+w/2,dos,z+f),(u+w/2,v,z+f)],mur)
    q.face([(u-w/2,v,z+f),(u-w/2,dos,z+f),(u-w/2,v,z)],mur)
    q.face([(u+e,v-.04,o),(u+e,dos,o),(u,fond,z+first+.02),(u,v-.04,z+first+.02)],toit)
    q.face([(u,v-.04,z+first+.02),(u,fond,z+first+.02),(u-e,dos,o),(u-e,v-.04,o)],toit)
    plat(q,u,v-.01,z+.08*f,.74*w,.88*f,cadre)
    plat(q,u,v-.018,z+.14*f,.56*w,.76*f,sort.choice(vitres))


def souche(q, u, v, z0, z1, w=.13, l=.3, m=None):
    """A broad chimney stack with its pots."""
    q.block(u,v,(z0+z1)/2,w,l,z1-z0,m or sort.choice(('Brique','Tuffeau','Brique','Tuffeau ancien')))
    q.block(u,v,z1,w+.05,l+.05,.03,'Tuffeau')
    for i in (-1,1):
        q.vertical(u,v+i*.24*l,z1,z1+.09,.03,'b5694a',.024,5)


def vitrine(f, u, y, w, h, tone, store=True):
    """A shopfront with its awning."""
    plat(f,u,y-.012,.02,w,h,tone)
    plat(f,u,y-.02,.1,.86*w,.62*h,sort.choice(('honey','amber','honey','cool')))
    f.block(u,y-.03,.86*h,w,.06,.1*h,tone)
    if store:
        f.face([(u-.48*w,y-.24,.6*h),(u+.48*w,y-.24,.6*h),(u+.48*w,y-.03,.8*h),(u-.48*w,y-.03,.8*h)],tone)
        f.face([(u-.48*w,y-.24,.55*h),(u+.48*w,y-.24,.55*h),(u+.48*w,y-.24,.6*h),(u-.48*w,y-.24,.6*h)],'Toile')


def maison(p, x, d, w, l, n, turn=0., *, bois=None, mur='Enduit crème', toit='Ardoise', forme='batiere', raide=.62, lucarnes=0,
           boutique=False, souches=1, motif='croix', soin=1, volet=None, z=None, s=.54, lean=(0.,0.), cadre='Tuffeau', flancs=True):
    """A town house, w wide and l deep, with n storeys of s. Its front looks to -v. bois paints a timber front."""
    q = Cadre(p,x,d,sol(x,d) if z is None else z,turn,1.,lean)
    a, b, h, jut = w/2, l/2, n*s, .045 if bois else 0.
    q.block(0,0,h/2-.3,w,l,h+.6,mur)
    for k in range(4):
        if cos(turn+k*pi/2) < .08 or k%2 and not flancs:
            continue
        f = Cadre(q,0,0,0,k*pi/2)
        span, out = (l,a) if k%2 else (w,b)
        baies = max(1 if k%2 else 2,round(span/(.62 if k%2 else .48)))
        pas = span/baies
        plat(f,0,-out-.006,-.3,span,.36,'Moellon')
        for j in range(n):
            front, y = k%2 == 0, -out-(jut*j if k == 0 else 0.)
            if front and j == 0 and boutique and k == 0:
                m = max(1,round(w/.75))
                tone = sort.choice(stores)
                for i in range(m):
                    vitrine(f,(i+.5)*w/m-w/2,-out,.9*w/m,s,tone,sort.random() < .7)
            elif bois and front and j:
                if jut and k == 0:
                    f.block(0,-out-jut*j/2,(j+.5)*s,w,jut*j,s,mur)
                colombage(f,w,y,j*s,s,baies,bois,motif)
            else:
                for i in range(baies):
                    if k%2 and sort.random() < .35:
                        continue
                    croisee(f,(i+.5)*pas-span/2,y,(j+.22)*s,.44*pas,.58*s,cadre,soin if front else 1,volet if j and front else None)
        if soin > 1 and not k%2 and not bois:
            for j in range(1,n):
                plat(f,0,-out-.008,j*s-.02,w,.035,cadre)
    q.block(0,-jut*(n-1)/2,h-.03,w+.03,l+.06+jut*(n-1),.06,cadre if not bois else bois)
    q, l = Cadre(q,0,-jut*(n-1)/2), l+jut*(n-1)           # the roof covers the jetties too
    b = l/2
    if forme == 'pignon':                                 # the gable faces the street
        rise = raide*w*1.2
        batiere(Cadre(q,0,0,0,pi/2),l,w,h,rise,toit,mur,.05,.05,bois or 'Zinc')
        for t in (0,pi):
            if cos(turn+t) > .08:
                f, y = Cadre(q,0,0,0,t), -b-.012
                for u,o in ((-.2,.1),(.2,.1),(0.,.46)):
                    croisee(f,u*w,y+.008,h+o*rise,.2*w if o < .4 else .16*w,.24*rise,bois or cadre)
                if bois:
                    plat(f,0,y-.006,h+.38*rise,.62*w,.04,bois)
                    trait(f,y-.0145,(-.46*w,h+.02),(0.,h+.96*rise),.045,bois)
                    trait(f,y-.019,(0.,h+.96*rise),(.46*w,h+.02),.045,bois)
        if souches:
            souche(q,sort.choice((-.3,.3))*w,sort.uniform(-.2,.3)*l,h+.2*rise,h+rise+.14)
        return q
    k = 0.
    if forme == 'mansarde':
        rise = .5*l
        coque(q,w,l,[(h,-.06),(h+.02,-.05),(h+.66*rise,.2),(h+.67*rise,.17),(h+rise,min(.62*b,a-.03))],toit)
        for t in range(4):
            if cos(turn+t*pi/2) > .2 and (flancs or t%2 == 0):
                g, span, out = Cadre(q,0,0,0,t*pi/2), *((l,a) if t%2 else (w,b))
                m = max(1,round(span/.56))
                for i in range(m):
                    u = ((i+.5)/m-.5)*(span-.2)
                    g.block(u,-out+.1,h+.34*rise,.25,.26,.52*rise,cadre)
                    g.block(u,-out+.09,h+.62*rise,.31,.32,.04,'Zinc')
                    plat(g,u,-out-.04,h+.14*rise,.16,.4*rise,sort.choice(vitres))
    elif forme == 'croupe':
        rise = raide*l
        coque(q,w,l,[(h-.03,-.07),(h,-.06),(h+rise,b-.02)] if w > l+.2 else [(h-.03,-.07),(h,-.06),(h+rise*min(1.,w/l),a-.02)],toit)
        k = rise/b if w > l+.2 else 0.
    else:
        rise = raide*l
        batiere(q,w,l,h,rise,toit,mur)
        k = 2*rise/l
        if flancs:
            for t in (1,3):
                if cos(turn+t*pi/2) > .2:
                    croisee(Cadre(q,0,0,0,t*pi/2),0,-a,h+.2*rise,.15*l,.26*rise,cadre)
    if k and lucarnes:
        reste = w-(1.1*b if forme != 'batiere' else .2)
        m = max(1,min(lucarnes,int(reste/.4))) if reste > .3 else 0
        for i in range(m):
            for g,facing in ((q,cos(turn)),(Cadre(q,0,0,0,pi),-cos(turn))):
                if facing > .15:
                    lucarne(g,((i+.5)/m-.5)*reste,b,h,k,.1,.28,.32,cadre if not bois else mur,toit,bois or cadre)
    for i in range(souches):
        t = (-1,1)[i%2]
        souche(q,t*(a-.09) if forme in ('batiere','croupe') else t*.5*a,sort.uniform(-.1,.2)*l,h+.4*rise,h+rise+sort.uniform(.08,.22))
    return q


cours = []                                                # yards still to be planted


def rang(p, seed, a, b, large=(1.1,1.7), fond=(1.6,2.1), etages=(2,3,3,3,4), *, marge=(0.,0.), bois=.0, boutique=.0, soin=1,
         formes=('batiere','batiere','batiere','croupe','mansarde','pignon'), vide=0., murs=None, s=(.5,.56)):
    """Houses side by side from a to b, with their fronts on the right-hand side of that line."""
    r = Random(seed)
    L, t = hypot(b[0]-a[0],b[1]-a[1])-sum(marge), atan2(b[1]-a[1],b[0]-a[0])
    if L < .7:
        return
    ligne = Cadre(p,*a,0.,t)
    parts = [r.uniform(*large)]
    while sum(parts) < L-.5*large[0]:
        parts.append(r.uniform(*large))
    k, u, avant = L/sum(parts), marge[0], None
    for i,w in enumerate(parts):
        w *= k
        l, n = r.uniform(*fond), r.choice(etages)
        x, d, _ = ligne.point(u+w/2,l/2+r.uniform(0.,.06))
        u += w
        if r.random() < vide or not plots.fits(x,d,.8*w,.8*l,t):
            continue
        plots.reserve(x,d,w,l,t,fixed=True)
        cadre, forme = r.choice(('Tuffeau','Tuffeau','Enduit blanc')), r.choice(formes)
        look = dict(toit=r.choice(ardoises),forme=forme,raide=r.uniform(.56,.72),lucarnes=r.choice((0,1,2,2,3)),souches=r.choice((1,1,2)),
                    boutique=r.random() < boutique,soin=soin,s=r.uniform(*s),flancs=i in (0,len(parts)-1))
        if r.random() < bois:
            tone, mur = r.choice([c for c in colombes if c[0] != avant])
            avant = tone
            maison(p,x,d,w-.01,l,n,t,bois=tone,mur=mur,motif=r.choice(('croix','losange','echarpe','croix')),
                   lean=(r.uniform(-.02,.02),r.uniform(-.01,.01)),**dict(look,s=.5,forme=r.choice(('pignon','batiere','pignon'))))
        else:
            avant = r.choice([m for m in murs or enduits if m != avant])
            maison(p,x,d,w-.01,l,n,t,mur=avant,volet=r.choice(peintures) if r.random() < .4 else None,cadre=cadre,**look)


def ilot(name, seed, coins, coin=1.8, planter=True, brume=0., **options):
    """A block of houses around its yard. coins runs anticlockwise."""
    p = city_parts()
    for k,(a,b) in enumerate(zip(coins,coins[1:]+coins[:1])):
        rang(p,seed+k,a,b,marge=(coin,coin) if k%2 else (0.,0.),**options)
    if brume:
        bd.veil(p,brume)
    p.draw(name,0,0,0)
    if planter:
        cours.append(coins)


# The Doutre: a row behind the quay with a lane down to the water, and the roofs at our feet.
p = city_parts()
for i,(s,w,l,n,bois,mur,forme,motif,lean,options) in enumerate((
        (-3.1,1.25,1.9,3,'Bois brun','Torchis blanc','pignon','losange',(-.02,-.01),dict()),
        (-1.45,1.75,2.,2,None,'Enduit crème','batiere','',(0.,0.),dict(lucarnes=2,volet='8a4a3c')),
        (.2,1.4,1.9,3,'Bois vert','Torchis crème','pignon','echarpe',(.015,.0),dict()),
        (1.75,1.5,2.,3,'Bois brun','Torchis jaune','batiere','croix',(-.015,.0),dict(lucarnes=2)),
        (5.4,1.5,2.,3,'Bois rouge','Torchis blanc','pignon','losange',(-.02,.0),dict()),
        (7.,1.6,2.,3,None,'Tuffeau ancien','batiere','',(0.,0.),dict(lucarnes=2,volet='6d7f6a')),
        (8.6,1.4,1.9,3,'Bois bleu','Torchis blanc','pignon','croix',(.02,.0),dict()),
        (10.4,2.,2.,2,None,'Enduit rose','croupe','',(0.,0.),dict(lucarnes=2)),
        (12.4,1.7,2.,3,None,'Tuffeau','batiere','',(0.,0.),dict(lucarnes=2,volet='4f6379')))):
    x, d = rive(s,-23.6+l/2)
    maison(p,x,d,w-.02,l,n,-FLOT,bois=bois,mur=mur,forme=forme,motif=motif,lean=lean,boutique=i%3 != 0,soin=2,
           toit=ardoises[i%5],souches=1+i%2,raide=.66,s=.54,**options)
    plots.reserve(x,d,w,l,-FLOT,fixed=True)
p.draw('Rue Beaurepaire',0,0,0)
doutre = dict(bois=.4,boutique=.3,soin=2,etages=(2,3,3))
ilot('La Doutre',400,[rive(-22.,-33.),rive(-9.4,-33.),rive(-9.4,-26.),rive(-22.,-26.)],**doutre)
ilot('La Doutre • 2',410,[rive(-8.,-33.4),rive(2.4,-33.4),rive(2.4,-26.8),rive(-8.,-26.8)],**doutre)
ilot('La Doutre • 3',420,[rive(4.6,-33.),rive(12.6,-33.),rive(12.6,-26.6),rive(4.6,-26.6)],**doutre)
ilot('La Doutre • 4',430,[rive(19.6,-33.),rive(33.,-33.),rive(33.,-24.),rive(19.6,-24.)],**doutre)
ilot('La Doutre • 5',440,[rive(-14.,-42.),rive(1.,-42.),rive(1.,-35.4),rive(-14.,-35.4)],**doutre)
ilot('La Doutre • 6',450,[rive(3.6,-42.),rive(20.,-42.),rive(20.,-35.4),rive(3.6,-35.4)],**doutre)
# The old town between the river and the cathedral, along both sides of its stairs.
cite = dict(etages=(2,3,3,4),s=(.46,.52),large=(1.05,1.6))
ilot('Quai Ligny',500,[rive(-30.,15.4),(-8.6,-.5),(-8.3,3.4),rive(-30.,19.4)],brume=.02,bois=.1,boutique=.5,**cite)
ilot('Quai Ligny • 2',510,[rive(-46.,15.4),rive(-31.2,15.4),rive(-31.2,19.6),rive(-46.,19.6)],brume=.02,**cite)
ilot('Rue Baudrière',520,[rive(-31.,20.8),(-8.3,4.6),(-8.2,8.6),rive(-31.,25.)],brume=.04,bois=.15,**cite)
ilot('Rue Baudrière • 2',530,[rive(-46.,21.),rive(-32.2,21.),rive(-32.2,25.4),rive(-46.,25.4)],brume=.04,**cite)
ilot('Rue Saint-Laud',540,[(-5.3,2.6),(-2.4,3.),(-.6,7.),(-4.9,8.4)],brume=.03,bois=.3,planter=False,**cite)

p = city_parts()                                         # the first houses beyond the boulevard
rang(p,560,rive(14.9,15.4),rive(27.,15.4),(1.3,1.7),(1.8,2.2),(3,3,4),boutique=.4,s=(.48,.54))
rang(p,561,rive(27.,18.6),rive(16.4,18.6),(1.3,1.7),(1.8,2.2),(3,4),s=(.48,.54))
bd.veil(p,.02)
p.draw('Quai du Roi',0,0,0)

# --- The cathedral ------------------------------------------------------------------------
group('14  •  Cathédrale Saint-Maurice')


def cathedrale(q):
    """The west front: two slim spires, and a square tower with a lantern between them. One unit is six metres."""
    m = 'Tuffeau'
    q.block(0,.65,2.4,3.9,1.3,4.8,m)
    for z in (2.05,4.05,4.8):
        q.block(0,.62,z,4.02,1.42,.1,'Tuffeau ancien')
    ogive(q,0,-.02,0.,1.5,2.,'Tuffeau ancien')
    ogive(q,0,-.03,0.,1.1,1.75,'Bois brun')
    ogive(q,0,-.02,2.3,1.1,1.65,'Tuffeau ancien')
    ogive(q,0,-.03,2.36,.9,1.5,'Vitrail')
    for u in (-1.35,1.35):
        ogive(q,u,-.02,2.4,.55,1.4,'Tuffeau ancien')
        ogive(q,u,-.03,2.45,.36,1.2,'smoke')
    for u in (-1.98,-.66,.66,1.98):
        q.block(u,-.06,2.4,.2,.3,4.8,m)
    for u,top in ((-1.32,12.9),(1.32,12.2)):
        for z0,z1 in ((4.85,6.35),(6.45,7.9)):
            q.block(u,.65,(z0+z1)/2,1.2,1.2,z1-z0,m)
            q.block(u,.65,z1+.05,1.34,1.34,.1,'Tuffeau ancien')
            for k in range(4):
                f = Cadre(q,u,.65,0,k*pi/2)
                for o in (-.27,.27):
                    ogive(f,o,-.615,z0+.18,.3,z1-z0-.3,'Meurtrière')
        for k in range(4):
            a = pi/4+k*pi/2
            lathe(q,u+.76*cos(a),.65+.76*sin(a),[(7.95,.13),(8.5,.12),(9.3,.01)],m,6)
        lathe(q,u,.65,[(7.95,.58),(top,.015)],'Tuffeau ancien',8,pi/8)
        q.vertical(u,.65,top-.05,top+.35,.02,'Or',n=4)
    q.block(0,.75,5.5,1.2,1.1,1.4,m)
    for i in range(6):                                    # the companions of Saint Maurice in their gallery
        plat(q,(i-2.5)*.2,.19,5.15,.11,.7,'Tuffeau ancien')
    q.block(0,.75,7.1,1.12,1.02,1.8,m)
    for o in (-.25,.25):
        ogive(q,o,.23,6.6,.28,1.2,'Meurtrière')
    q.block(0,.75,8.05,1.24,1.14,.1,'Tuffeau ancien')
    lathe(q,0,.75,[(8.1,.5),(8.9,.48),(8.95,.55)],m,8,pi/8)
    lathe(q,0,.75,[(8.95,.52),(9.3,.44),(9.6,.24),(9.75,.1),(10.1,.09),(10.45,.01)],'Ardoise sombre',8,pi/8)
    # Three broad vaults behind it, the transept and the choir.
    q.block(0,5.6,2.,3.6,8.8,4.,m)
    pignon(Cadre(q,0,5.6,0),3.6,8.8,4.,2.,'Ardoise',m)
    q.block(0,8.2,2.,6.4,2.4,4.,m)
    pignon(Cadre(q,0,8.2,0,pi/2),2.4,6.4,4.,1.9,'Ardoise',m)
    for s in (-1,1):
        f = Cadre(q,0,5.6,0,s*pi/2)
        for i in range(3):
            u = -s*(i-1.2)*2.3-s*1.2
            ogive(f,u,-1.83,1.1,.8,2.4,'Vitrail')
            f.block(u+1.1,-2.05,1.9,.3,.5,3.8,m)


p = city_parts()
CATHEDRALE, TAILLE = (-6.55,14.6), .56
cathedrale(Cadre(p,*CATHEDRALE,sol(*CATHEDRALE)-.05,.1,TAILLE))
bd.veil(p,.06,.3)
p.draw('Cathédrale Saint-Maurice',0,0,0)
ville.reserve(-7.,18.,4.4,8.4,.1)
# The stairs of the Montée Saint-Maurice climb from the quay to its front.
p = city_parts()
for i in range(34):
    x, d = -6.35-.006*i, -1.6+.45*i
    z = sol(x,d)
    p.block(x,d+.22,z-.1+.03,1.5,.46,.26,'Pavé clair' if i%4 else 'Tuffeau ancien')
p.draw('Montée Saint-Maurice',0,0,0)

# --- The city behind ----------------------------------------------------------------------
group('15  •  La ville')


def saint_aubin(h):
    """The big square belfry of the lost abbey, with an octagon and four turrets on top."""
    b, w = city_parts(), .24*h
    b.block(0,0,.36*h,w,w,.72*h,'Tuffeau ancien')
    for z in (.3,.5,.72):
        b.block(0,0,z*h,1.08*w,1.08*w,.02*h,'Tuffeau')
    for k in range(4):
        f = Cadre(b,0,0,0,k*pi/2)
        for o in (-.22,.22):
            ogive(f,o*w,-.51*w,.53*h,.2*w,.15*h,'Meurtrière')
            ogive(f,o*w,-.51*w,.33*h,.16*w,.13*h,'Meurtrière')
        a = pi/4+k*pi/2
        lathe(b,.62*w*cos(a),.62*w*sin(a),[(.72*h,.12*w),(.86*h,.12*w),(.95*h,.01*w)],'Tuffeau',8)
    lathe(b,0,0,[(.72*h,.46*w),(.92*h,.44*w),(.93*h,.5*w)],'Tuffeau',8,pi/8)
    lathe(b,0,0,[(.93*h,.47*w),(h,.05*w)],'Ardoise',8,pi/8)
    return b


ville.put(saint_aubin(5.4),*ville.spot(-.5,.43),.25,name='Tour Saint-Aubin',haze=.1,flood=.3)
for u,t,h,look in ((-13.4,.424,4.6,dict(spires=1,head='needle')),(12.4,.418,4.4,dict(spires=1,head='spire')),(-2.4,.4115,3.6,dict(spires=1,head='needle')),
                   (17.6,.4125,3.4,dict(spires=1,head='spire'))):
    ville.put(bd.church(h,wall='cream',trim='stone',roof='slate',cap='slate',clock=False,**look),*ville.spot(u,t),.6,flood=.25)
for u,t,h,w,l,a,style in ((-20.2,.4105,2.2,2.2,.9,.4,'slab'),(-17.6,.4095,2.8,1.1,1.,.3,'slab'),(-12.6,.4095,2.,2.,.9,.25,'slab'),(-7.9,.4095,2.3,.9,.9,.3,'ribbon'),
                          (8.6,.41,2.5,.95,.9,.4,'ribbon'),(13.2,.4095,2.1,2.,.9,.35,'slab'),(15.6,.4095,2.8,1.1,1.,.3,'slab'),(20.2,.41,2.2,2.2,.9,.5,'slab')):
    ville.put(bd.skyscraper(h,w,l,style=style,tone='e6ded0',pitch=.27,storey=.27,podium=False,lit=.24),*ville.spot(u,t),a,name='Quartiers neufs')


def quartier(x, d):
    if d < 36.:
        return 'old'
    if d > 70.:                                            # the town ends in gardens and fields
        return ville.rng.choices(('villas','park','field','copse'),(3,2,3,2))[0]
    return ville.rng.choices(('quarter','old','villas','park'),(6,2,2,1.3))[0]


ville.fill(quartier,walls=('f3ead8','ebdfc6','f6f1e6','e2d5b8','ead6ba','d6ccbc','e4c4ac'),roofs=('4d586b','586476','424c5e','667185','536074'),
           roof=('gable','hip','mansard'),old=('gable','gabled','hip','gable'),lit=.3,lamps=0,where=bati,fit=True,leafy=1.1,lawn='7f9455',crops=('8a9d55','a3a95e','6f8d4c','bcae66'),
           trees=('4a6638','63803f','3b5733','7d9149'))
ville.stats()

group('16  •  L’horizon')
bd.plain('Val de Loire',49,near=88.,far=168.,level=ville.base(88.)-.05,top=.398,turn=.42,shrink=.34,cell=(9.,6.4),haze=(.26,.46),paint=60.,
                crops=('8a9d55','a3a95e','6f8d4c','bcae66','7d9450'),woods=.24,villages=.06,leafy=1.2)
bd.hills('Forêt de Chambiers',[(-34,.9),(-24,.7),(-17,.95),(-11,.62),(-5,.8),(0,.58),(5,.76),(10,.55),(16,.85),(22,.66),(34,.9)],186.,.3985,haze=.46,sky=.1,seed=4,detail=.6)
coteau = bd.hills('Coteaux du Layon',[(-34,.4),(-24,.6),(-19,1.02),(-15,.5),(-10,.86),(-5,.32),(0,.3),(4,.5),(8,1.),(12.5,1.08),(17,.55),(22,.95),(34,.5)],158.,.3988,haze=.32,sky=.06,seed=8,detail=.7)
for u,h,look in ((-3.6,3.4,dict(head='needle')),(11.4,3.,dict(head='spire')),(-14.6,3.2,dict(head='needle'))):
    x, d, z = coteau.crest(u)
    bd.put(bd.church(h,wall='cream',trim='stone',roof='slate',cap='slate',clock=False,spires=1,**look),'Clocher',x,d-.6,z-.35,.5,haze=.3,paint=True,scale=.8)
vignes = city_parts()                                    # rows of vines on the low slopes
for u0,u1,t0,t1,m in ((6.2,8.3,.12,.62,'6f8a3c'),(8.7,10.6,.1,.56,'82963f'),(11.,13.4,.1,.6,'6f8a3c'),(-11.4,-8.6,.12,.6,'82963f'),(-20.4,-17.6,.1,.6,'6f8a3c'),(20.6,23.4,.1,.6,'82963f')):
    for i in range(9):
        a, b = u0+(u1-u0)*i/9, u0+(u1-u0)*(i+.5)/9
        for e,g,tone in ((a,b,m),(b,a+(u1-u0)/9,'c3bb8c')):
            vignes.face([(x,d-.3,z+.03) for x,d,z in (coteau.slope(e+.5,t1),coteau.slope(g+.5,t1),coteau.slope(g,t0),coteau.slope(e,t0))],tone)
bd.put(vignes,'Vignes',0.,0.,0.,haze=.26,paint=True)
for u,h in ((7.6,2.2),(-19.4,2.2)):
    x, d, z = coteau.crest(u)
    bd.put(bd.tower(h,.5,wall='cream',trim='cream',cap='cream',head='flat',top=1.8,sides=16,clock=False),"Château d'eau",x,d-.4,z-.3,haze=.3,paint=True)

# --- The abbey on the near bank, and the gardens on the far one ----------------------------
group('17  •  Abbaye du Ronceray')
p = city_parts()
x, d = rive(-5.9,-19.6)
abbaye = Cadre(p,x,d,terrain(x,d),radians(20.))           # v runs along the nave, away from the viewer
w, l, h = 1.9, 5., 1.9
q = Cadre(abbaye,0,l/2,0)
q.block(0,0,h/2-.2,w,l,h+.4,'Tuffeau ancien')
pignon(q,w,l,h,1.35,'Ardoise','Tuffeau ancien',.09)
arch(q,0.,-l/2-.02,0.,.7,.9,.36,'Bois brun')
archivolt(q,0,-l/2-.05,.53,.36,.42,.1,.05,'Tuffeau',12)
for u in (-.42,0.,.42):
    ogive(q,u,-l/2-.02,1.25+(.18 if u == 0 else 0.),.24,.8,'Vitrail')
for t in (0,pi):
    f = Cadre(q,0,0,0,t+pi/2)
    for i in range(5):
        u = (i-2)*.95
        ogive(f,u,-w/2-.02,.6,.32,1.,'Vitrail')
        f.block(u+.475,-w/2-.07,.75,.14,.2,1.5,'Tuffeau')
q = Cadre(abbaye,-.1,3.5,0)                                # its square belfry
q.block(0,0,1.9,1.15,1.15,3.8,'Tuffeau ancien')
for z in (2.6,3.8):
    q.block(0,0,z,1.27,1.27,.09,'Tuffeau')
for k in range(4):
    for o in (-.26,.26):
        ogive(Cadre(q,0,0,0,k*pi/2),o,-.585,2.8,.26,.8,'Meurtrière')
coque(q,1.15,1.15,[(3.82,-.07),(3.95,.02),(4.95,.565)],'Ardoise bleue')
q.vertical(0,0,4.9,5.2,.014,'Or',n=4)
for u,v,w,l,t,k in ((-3.5,4.2,4.9,1.4,0.,4),(-5.6,1.9,4.4,1.4,pi/2,3)):  # the convent wings round their garden
    x, d, z = abbaye.point(u,v)
    maison(p,x,d,w,l,2,radians(20.)+t,mur='Tuffeau',toit='Ardoise',lucarnes=k,souches=2,soin=2,z=z,s=.62,raide=.72)
abbaye.block(-3.1,.1,.2,4.2,.12,.62,'Moellon')
abbaye.block(-3.1,.1,.53,4.26,.18,.05,'Tuffeau')
abbaye.face([(-4.7,.3,.03),(-1.2,.3,.03),(-1.2,3.4,.03),(-4.7,3.4,.03)],'Sable')
for u in (-3.9,-2.1):
    for v in (1.1,2.6):
        abbaye.block(u,v,.05,1.3,1.1,.06,'Herbe')
        for a,b,e,g in ((0,-.5,1.3,.09),(0,.5,1.3,.09),(-.6,0,.09,.92),(.6,0,.09,.92)):
            abbaye.block(u+a,v+b,.12,e,g,.14,'Buis')
p.draw('Abbaye du Ronceray',0,0,0)
for u,v,w,l in ((0.,2.5,2.4,5.6),(-3.5,4.2,5.,1.6),(-5.6,1.9,1.6,4.4),(-3.1,1.8,4.,3.4)):
    x, d, _ = abbaye.point(u,v)
    plots.reserve(x,d,w,l,radians(20.),fixed=True)

group('18  •  Jardins des douves')
(a,b), (c,e) = OUEST, SUD
CAP = atan2(e-b,c-a)


def douve(k, o):
    """A point k metres along the wall of the boulevard side and o metres out from it."""
    return OUEST[0]+k*cos(CAP)+o*sin(CAP), OUEST[1]+k*sin(CAP)-o*cos(CAP)


def haie(p, a, b, w=.12, h=.16, m='Buis', pied=0.):
    """A clipped hedge or a low wall between two points on the ground."""
    l, t = hypot(b[0]-a[0],b[1]-a[1]), atan2(b[1]-a[1],b[0]-a[0])
    n = -.5*w*sin(t), .5*w*cos(t)
    vs = [(x+k*n[0],d+k*n[1],sol(x,d)+z) for z in (pied-.12,pied+h) for x,d in (a,b) for k in (-1,1)]
    p.add(vs,((4,6,7,5),(0,2,6,4),(3,1,5,7),(1,0,4,5),(2,3,7,6)),m)


def tapis(p, coins, m, lift):
    p.face([(x,d,sol(x,d)+lift) for x,d in coins],m)


boulevard = courbe([(18.62,-13.45),(19.1,-11.),(20.6,-7.4),(23.1,-3.6),(26.4,-.2),(31.,4.)],5)
p = city_parts()
bande(p,boulevard,2.7,'Pavé clair',.02)
p.draw('Road bed',0,0,0)
p = city_parts()
bande(p,boulevard,1.7,'Asphalte',.035)
bande(p,[rive(-14.6,-17.8),rive(-14.6,-24.)],1.4,'Asphalte',.02)
bande(p,[basse.point(u,0.)[:2] for u in (-6.3,-12.4)],1.28,'Asphalte',.02)
for (x,d),(u,v) in list(zip(boulevard,boulevard[1:]))[1::2]:
    t = atan2(v-d,u-x)
    tapis(p,[((x+u)/2+i*.3*cos(t)-j*.03*sin(t),(d+v)/2+i*.3*sin(t)+j*.03*cos(t)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],'Marquage',.045)
for q in [rive(s,13.) for s in range(-60,48,2)]:           # the dashes of the quay road
    tapis(p,[(q[0]+u*cf+v*sf,q[1]-u*sf+v*cf) for u,v in ((-.4,-.025),(.4,-.025),(.4,.025),(-.4,.025))],'Marquage',.014)
p.draw('Road bed',0,0,0)
p = city_parts()
bande(p,[douve(1.9+.9*i,3.75) for i in range(15)],3.7,'Sable',.02)
p.draw('Gravel',0,0,0)
p = city_parts()
cones = []
for i in range(5):
    k0, k1 = 2.2+2.55*i, 4.35+2.55*i
    for o0,o1 in ((2.15,3.55),(3.95,5.35)):
        coins = [douve(k0,o0),douve(k0,o1),douve(k1,o1),douve(k1,o0)]
        milieu = douve((k0+k1)/2,(o0+o1)/2)
        tapis(p,coins,'Herbe',.035)
        for a,b in zip(coins,coins[1:]+coins[:1]):
            haie(p,a,b)
        for a in coins:
            haie(p,entre(a,milieu,.12),entre(a,milieu,.62),.1,.11)
        x, d = milieu
        lathe(p,x,d,[(sol(x,d)-.05,.27),(sol(x,d)+.08,.25)],('d8556a','edc04f','a26bb0','f1e3e0','e07b4a')[(i+(o0 > 3))%5],12)
        cones += [entre(a,milieu,.02) for a in coins[::2]]
for x,d in cones:
    lathe(p,x,d,[(sol(x,d),.14),(sol(x,d)+.52,.02)],'Buis',7)
for a,b in zip([douve(1.7+1.2*i,5.75) for i in range(12)],[douve(2.9+1.2*i,5.75) for i in range(12)]):  # the wall under the promenade
    haie(p,a,b,.2,.3,'Moellon')
    haie(p,a,b,.28,.05,'Tuffeau ancien',.3)
haie(p,douve(1.7,1.95),douve(1.7,5.75),.2,.3,'Moellon')
haie(p,douve(1.7,1.95),douve(1.7,5.75),.28,.05,'Tuffeau ancien',.3)
p.draw('Jardins des douves',0,0,0)
# Paths over the grass of the far bank and along the near one.
p = city_parts()
bande(p,courbe([rive(1.2,14.6),rive(4.2,16.),douve(4.4,6.9),douve(8.6,6.8),douve(12.4,6.7),douve(15.,6.8)],7),.62,'Sable',.02)
bande(p,courbe([rive(4.2,16.),rive(7.6,15.5),rive(10.8,16.6),(17.2,-10.6)],7),.55,'Sable',.022)
berge = courbe([rive(-13.4,-16.3),rive(-9.,-16.1),rive(-4.,-17.2),rive(1.,-16.5),rive(3.7,-17.),rive(6.2,-17.),rive(9.4,-16.),rive(13.,-16.9),rive(16.4,-16.2)],8)
bande(p,berge,.62,'Sable',.02)
bande(p,courbe([rive(3.55,-24.6),rive(3.6,-21.),rive(4.4,-18.2),rive(5.,-15.7)],6),.9,'Pavé clair',.026)
bande(p,courbe([rive(9.4,-16.),rive(9.7,-14.9),rive(9.6,-13.7)],6),.7,'Sable',.024)
bande(p,courbe([rive(13.,-16.9),rive(14.4,-18.8),rive(14.9,-21.)],6),.62,'Sable',.024)
bande(p,[rive(19.4,-16.2),rive(23.,-17.1),rive(28.,-16.4),rive(36.,-17.)],.62,'Sable',.02)
p.draw('Gravel',0,0,0)

# --- On the water -------------------------------------------------------------------------
group('19  •  Bateaux')
eau = Random(77)


def bateau(p, s, t, cap=0., z=0., **options):
    return Cadre(p,*rive(s,t),EAU+z,cap-FLOT,**options)


def carene(q, stations, m, pont=None):
    """A hull lofted from the bow: (u, half beam, height of the keel, height of the rail)."""
    c = [[(u,b,o),(u,-b,o),(u,-.82*b,k),(u,.82*b,k)] for u,b,k,o in stations]
    for i,(r,s) in enumerate(zip(c,c[1:])):
        for j in (1,3) if pont else (0,1,3):
            q.face([s[j],s[(j+1)%4],r[(j+1)%4],r[j]],m)
        if pont:
            (u,b,_,o), (v,e,_,h) = stations[i], stations[i+1]
            q.face([(v,.9*e,h-.05),(v,-.9*e,h-.05),(u,-.9*b,o-.05),(u,.9*b,o-.05)],pont)
            for k in (-1,1):
                for f in ([(u,k*b,o),(u,k*.9*b,o),(v,k*.9*e,h),(v,k*e,h)],[(u,k*.9*b,o),(u,k*.9*b,o-.05),(v,k*.9*e,h-.05),(v,k*.9*e,h)]):
                    q.face(f if k < 0 else f[::-1],m)
    q.face(c[-1][::-1],m)


def voile(q, a, b, c, creux, m, n=5):
    """A triangular sail from tack a and head b to clew c, bellied by creux to one side."""
    def at(i, j):
        h, w = j/n, i/n*(1-j/n)
        v = [a[k]+(b[k]-a[k])*h+(c[k]-a[k])*w for k in range(3)]
        return v[0], v[1]+creux*sin(pi*i/n)*(1-h)**.7*(.45+.55*sin(pi*min(1.,h+.15))), v[2]
    for i in range(n):
        for j in range(n):
            f = [at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)] if j < n-1 else [at(i,j),at(i+1,j),at(i,j+1)]
            q.face(f,m)
            q.face(f[::-1],m)


def assis(q, u, v, z, ton, k=1.):
    """Somebody sitting."""
    lathe(q,u,v,[(z,.034*k),(z+.1*k,.044*k),(z+.13*k,.02*k)],ton,6)
    lathe(q,u,v,[(z+.12*k,.016*k),(z+.15*k,.026*k),(z+.185*k,.012*k)],('c1845a','a36643','ebad87','49342a')[int(4*eau.random())],6)


def derive(q, tone, coque_, L=1.05):
    """A sailing dinghy, heeling a little, with a crew of two."""
    carene(q,[(L/2,.01,.0,.13),(.3*L,.12,-.05,.11),(0.,.19,-.05,.1),(-.35*L,.18,-.05,.1),(-.5*L,.15,-.03,.1)],coque_,'Ponton')
    q.vertical(.13*L,0,.05,1.5,.012,'Acier',.007,5)
    voile(q,(.11*L,0,.2),(.11*L,0,1.48),(-.46*L,.12,.23),.12,tone,6)
    voile(q,(.48*L,0,.13),(.14*L,0,1.18),(.1*L,.1,.17),.07,'Voile' if tone != 'Voile' else tone,4)
    q.tube((.12*L,0,.2),(-.46*L,.12,.21),.008,'Acier',n=4)
    assis(q,-.18*L,-.13,.08,'c9483a')
    assis(q,-.34*L,-.11,.08,'2f3e50')


def gabare(q, L=3.6):
    """A flat Loire barge with one square sail and its long rudder."""
    carene(q,[(L/2,.17,.18,.46),(.4*L,.3,.02,.33),(.24*L,.38,-.08,.24),(-.3*L,.4,-.08,.23),(-.46*L,.33,-.05,.29),(-.5*L,.3,-.02,.32)],'Bois brun','Ponton')
    for s in (-1,1):
        q.tube((.38*L,s*.29,.31),(-.44*L,s*.34,.28),.022,'Ponton',n=4)
    q.vertical(.07*L,0,0.,2.75,.035,'Bois',.02,6)
    q.tube((.09*L,-.78,2.42),(.09*L,.78,2.42),.022,'Bois',n=5)
    n, m = 6, 7
    def at(i, j):
        k, h = i/n, j/m
        return .1*L+.27*sin(pi*(.16+.84*h))*(1-.35*(2*k-1)**2), (k-.5)*(1.5-.18*sin(pi*h)), 2.4-1.72*h
    for i in range(n):
        for j in range(m):
            f = [at(i,j+1),at(i+1,j+1),at(i+1,j),at(i,j)]
            q.face(f,'Voile' if j != 2 else 'b8553c')
    q.block(-.26*L,0,.33,.62,.5,.26,'Bois')
    planche(q,[(-.26*L-.37,-.31,.45),(-.26*L+.37,-.31,.45),(-.26*L-.37,0.,.54),(-.26*L+.37,0.,.54)],'Ardoise claire',.025)
    planche(q,[(-.26*L-.37,0.,.54),(-.26*L+.37,0.,.54),(-.26*L-.37,.31,.45),(-.26*L+.37,.31,.45)],'Ardoise claire',.025)
    q.tube((-.42*L,.08,.42),(-.68*L,.12,.0),.028,'Bois',n=4)
    for u in (.18*L,-.06*L):
        q.block(u,.16,.24,.2,.16,.14,'b98a5a')
        lathe(q,u,-.15,[(.18,.07),(.25,.08),(.32,.07)],'Bois rouge',8)
    q.vertical(-.41*L,.06,.22,.5,.04,'2f3e50',.045,6)
    lathe(q,-.41*L,.06,[(.49,.02),(.53,.034),(.57,.014)],'c1845a',6)
    q.vertical(.07*L,0.,2.73,2.946,.013,'Bois',n=4)
    q.face([(.07*L,0.,2.738),(.07*L,0.,2.94),(-.092*L,.064,2.862)],'b8553c')
    for s in (-1,1):
        q.block(-.26*L,.253*s,.351,.347,.021,.098,'honey')
        q.vertical(.389*L,s*.184,.302,.48,.012,'Fonte',n=5)
        q.vertical(.389*L,s*.184,.48,.58,.046,'Verre de lanterne',n=6)
    feu('Gabare • voile',xyz(*q.point(1.435,-.21,.61)),14.,.12,'ffcc88',xyz(*q.point(.49,0.,1.373)))


def toue(q, L=2.3):
    """A small Loire boat with a cabin."""
    carene(q,[(L/2,.12,.1,.3),(.36*L,.22,.0,.2),(.1*L,.28,-.05,.15),(-.4*L,.28,-.05,.15),(-.5*L,.24,-.03,.18)],'Bois','Ponton')
    q.block(-.16*L,0,.3,.38*L,.42,.32,'Ponton')
    for k in (-1,1):
        f = Cadre(q,-.16*L,0,0,0 if k < 0 else pi)
        for o in (-.22,.22):
            plat(f,o,-.216,.27,.22,.13,'honey')
    c = [(-.26,.44),(-.17,.53),(0.,.57),(.17,.53),(.26,.44)]
    for (a,h),(b,g) in zip(c,c[1:]):
        planche(q,[(-.38*L,a,h),(.06*L,a,h),(-.38*L,b,g),(.06*L,b,g)],'Zinc',.015)
    assis(q,.2*L,.05,.13,'c9a24a',1.1)
    assis(q,-.45*L,0,.16,'3f6c93',1.1)


def aviron(q, n, L, tone):
    """A rowing shell. The blades are in the water."""
    carene(q,[(L/2,.012,0.,.07),(.36*L,.05,-.03,.06),(.1*L,.075,-.03,.055),(-.3*L,.07,-.03,.055),(-.42*L,.045,-.03,.06),(-.5*L,.012,0.,.065)],tone)
    pas = .72*L/(n+1)
    for i in range(n+1):
        u = .36*L-pas*(i+.5)
        lathe(q,u,0,[(.05,.036),(.17,.046),(.2,.022)],'Coque blanche' if i < n else 'c9483a',6)
        lathe(q,u,0,[(.19,.018),(.22,.029),(.26,.01)],'c1845a',6)
        if i == n:
            break
        k = 1 if i%2 else -1
        q.tube((u-.03,0,.15),(u-.11,k*.08,.1),.013,'c1845a',n=4)
        q.tube((u-.11,k*.05,.1),(u-.2,k*.74,.012),.009,'Ponton',n=4)
        tip = [(u-.2,k*.7,.0),(u-.23,k*.86,.0),(u-.19,k*.86,.04),(u-.17,k*.7,.04)]
        q.face(tip,tone)
        q.face(tip[::-1],tone)


def canot(q, tone, L=1.3):
    carene(q,[(L/2,.01,.03,.2),(.3*L,.16,-.04,.17),(-.1*L,.22,-.05,.14),(-.5*L,.2,-.05,.14)],'Coque blanche','Ponton')
    for s in (-1,1):
        q.tube((.3*L,s*.165,.15),(-.5*L,s*.205,.12),.014,tone,n=4)
    q.face([(.12*L,-.16,.14),(.12*L,.16,.14),(.02*L,.13,.27),(.02*L,-.13,.27)][::-1],'smoke')
    q.block(-.53*L,0,.13,.08,.1,.16,'2b2f33')
    assis(q,-.12*L,.03,.11,tone)


def promenade(q, L=5.4):
    """The white tour boat: a glazed saloon with an open deck above."""
    carene(q,[(L/2,.04,.02,.36),(.43*L,.3,-.12,.32),(.34*L,.5,-.12,.29),(.15*L,.58,-.12,.27),(-.38*L,.58,-.12,.27),(-.47*L,.5,-.12,.29),(-.5*L,.42,-.08,.3)],'Coque blanche','Ponton')
    cote = [(.34*L,.502),(.15*L,.582),(-.38*L,.582),(-.47*L,.502)]
    for (a,b),(c,e) in zip(cote,cote[1:]):
        for k in (-1,1):
            f = [(c,k*(e+.004),.11),(a,k*(b+.004),.11),(a,k*(b+.004),.18),(c,k*(e+.004),.18)]
            q.face(f if k < 0 else f[::-1],'2f6b8f')
    q.block(-.06*L,0,.42,.66*L,.94,.4,'Coque blanche')
    for k in (-1,1):
        f = Cadre(q,-.06*L,0,0,0 if k < 0 else pi)
        for i in range(11):
            plat(f,((i+.5)/11-.5)*.64*L,-.482,.35,.64*L/11-.06,.2,('honey','cool','honey','amber')[i%4])
    f = Cadre(q,.27*L,0,0,pi/2)
    for u in (-.24,.24):
        plat(f,u,-.012,.36,.38,.19,'cool')
    q.block(-.06*L,0,.635,.69*L,1.02,.04,'Coque blanche')
    q.block(.2*L,0,.78,.09*L,.6,.26,'Coque blanche')
    plat(Cadre(q,.245*L,0,0,pi/2),0,-.012,.76,.5,.12,'cool')
    q.block(.195*L,0,.925,.12*L,.7,.03,'2f6b8f')
    for k in (-1,1):
        for i in range(10):
            q.vertical(-.39*L+.056*L*i,k*.49,.65,.8,.008,'Acier',n=4)
        q.tube((-.39*L,k*.49,.8),(.13*L,k*.49,.8),.009,'Acier',n=4)
        for i in range(6):
            q.block(-.33*L+.075*L*i,k*.24,.7,.05,.34,.05,'Ponton')
            if eau.random() < .75:
                assis(q,-.33*L+.075*L*i,k*(.16+.16*eau.random()),.73,eau.choice(habits),1.1)
    for u in (-.38*L,-.12*L):
        for k in (-1,1):
            q.vertical(u,k*.45,.65,1.05,.01,'Acier',n=4)
    planche(q,[(-.41*L,-.53,1.03),(-.09*L,-.53,1.03),(-.41*L,0,1.12),(-.09*L,0,1.12)],'Toile',.018)
    planche(q,[(-.41*L,0,1.12),(-.09*L,0,1.12),(-.41*L,.53,1.03),(-.09*L,.53,1.03)],'Toile',.018)


def peniche(q, teinte, liston, cabine, L=5., w=.9, seed=0):
    """A barge turned houseboat, with a wheelhouse aft and a garden on the roof."""
    r, a = Random(seed), L/2
    plan = [(-a,-.26),(-a+.22,-.46),(-a+.6,-.5),(a-.9,-.5),(a-.35,-.36),(a-.06,-.12),(a-.06,.12),(a-.35,.36),(a-.9,.5),(-a+.6,.5),(-a+.22,.46),(-a,.26)]
    for z0,z1,k0,k1,m in ((-.1,.2,.93,1.,teinte),(.2,.29,1.03,1.03,liston)):
        rings(q,[[(u*k,v*w*k,h) for u,v in plan] for h,k in ((z0,k0),(z1,k1))],m)
    q.face([(u*.95,v*w*.88,.295) for u,v in plan],'Ponton')
    q.block(.32,0,.43,.56*L,.7*w,.29,cabine)
    q.block(.32,0,.59,.58*L,.78*w,.03,'Zinc')
    for t in (0.,pi):
        f = Cadre(q,.32,0,0,t)
        for i in range(7):
            plat(f,(i-3)*.075*L,-.35*w-.008,.35,.22,.16,r.choice(('amber','honey','cool','smoke','honey')))
    q.block(-.36*L,0,.55,.62,.72*w,.54,cabine)
    for t in range(4):
        f = Cadre(q,-.36*L,0,0,t*pi/2)
        plat(f,0,-(.31 if t%2 else .36*w)-.008,.58,.46,.18,'honey' if t%2 else 'cool')
    q.block(-.36*L,0,.84,.78,.88*w,.035,liston)
    for i in range(7):
        u, v = .32+(-.25+.083*i)*L, r.choice((-.2,.2,.1))*w
        q.block(u,v,.64,.17,.13,.08,r.choice(('b5694a','8a7f6c')))
        lathe(q,u,v,[(.67,.05),(.77,.1),(.87,.02)],r.choice(('5d7f3c','6f9148','86a052')),6)
    q.vertical(a-.32,0,.29,.8,.012,'Enduit blanc',n=4)
    for i in range(2):
        assis(q,-.12*L+.3*i,.12*w,.6,r.choice(habits),1.1)


def barque(q, tone, L=.85):
    """An open rowing boat at its mooring."""
    carene(q,[(L/2,.02,.02,.16),(.25*L,.13,-.04,.12),(-.1*L,.17,-.04,.11),(-.4*L,.15,-.04,.12),(-.5*L,.11,-.02,.14)],tone,'Ponton')
    for u in (.12*L,-.14*L,-.38*L):
        q.block(u,0,.09,.07,.26,.02,'Bois')


def cygne(q, g=1.):
    lathe(q,0,0,[(-.01,.03),(.02,.07),(.05,.075),(.08,.045),(.095,.01)],'Coque blanche',8)
    q.tube((-.03,0,.05),(-.13,0,.09),.04,'Coque blanche',tip=.008,n=6)
    q.tube((.05,0,.05),(.095,0,.12),.022,'Coque blanche',tip=.014,n=5)
    q.tube((.095,0,.12),(.08,0,.175),.014,'Coque blanche',tip=.012,n=5)
    q.tube((.075,0,.18),(.13,0,.17),.017,'Coque blanche',tip=.008,n=5)


habits = 'c9483a','3f6c93','e6dcc8','4f7a4d','d9a441','6b4a63','2f3e50','b98a5a','8fa9b8','e9e4da','7a3b3b','d07f4a'
voiles, k = ('c9483a','Voile','e0a63c','3f7fa8','Voile','c9483a','5b9a6a','e0a63c'), 0
p = city_parts()
for kind,a,b,cap,l,_,_ in routes:
    if kind == 'derive':
        derive(bateau(p,a,b,cap,.03,lean=(0.,.1 if k%2 else .06)),voiles[k%8],('Coque blanche','3f6c93','Coque blanche','c9483a')[k%4])
        k += 1
    elif kind in ('huit','quatre'):
        aviron(bateau(p,a,b,cap,.02),8 if kind == 'huit' else 4,l,('c9483a','e0a63c','3f7fa8')[k%3])
        k += kind == 'huit'
    elif kind == 'canot':
        canot(bateau(p,a,b,cap,.01),'c9483a',l)
    else:
        dict(promenade=promenade,gabare=gabare,toue=toue)[kind](bateau(p,a,b,cap),l)
for i,(s,t,cap,look) in enumerate(((-1.2,-10.75,0.,('2f4d63','d9b45a','Enduit blanc')),(-8.6,-10.7,pi,('7a2f2a','Enduit blanc','Enduit crème')),(21.4,-10.7,0.,('33513f','c9503a','Enduit blanc')),
                                   (27.4,-10.7,pi,('2b2f33','5d86a5','Enduit sable')),(-7.6,10.72,pi,('35566e','c9503a','Enduit blanc')),(-1.9,10.72,0.,('6d2f33','d9b45a','Enduit crème')),
                                   (-22.4,10.72,0.,('2f4d43','Enduit blanc','Enduit blanc')),(-28.2,10.72,pi,('3c3f45','d9b45a','5d86a5')))):
    peniche(bateau(p,s,t,cap+.01*(i%3-1)),*look,seed=i)
for i,(s,t,cap) in enumerate(((6.5,-11.05,.1),(7.7,-11.,-.08),(2.4,-11.1,.12),(12.9,-10.95,.06),(13.9,-11.,-.1),(-12.1,-11.,.05),(-5.1,-11.05,.1),(1.9,10.95,.05),(3.1,10.9,-.06),(9.6,10.95,.04),(-15.9,10.9,.1),(17.9,10.9,.02))):
    if i%4 == 3:
        canot(bateau(p,s,t,cap,.01),('3f6c93','c9483a')[i%2],1.4)
    else:
        barque(bateau(p,s,t,cap,.01),('3f7fa8','5b9a6a','c9483a','f1e3c8')[i%4])
q = bateau(p,6.4,10.75)                                   # the landing stage of the tour boat
q.block(0,0,.08,3.,.7,.2,'Pierre du quai')
q.block(0,0,.19,3.02,.72,.02,'Ponton')
planche(q,[(-.78,.1,.2),(-.42,.1,.2),(-.78,.82,.9),(-.42,.82,.9)],'Ponton',.03)
for u in (-1.3,1.3):
    q.vertical(u,.28,-.3,.75,.04,'Bois brun',n=6)
q.block(.7,.1,.42,.7,.36,.04,'2f6b8f')
for u in (.4,1.):
    q.vertical(u,.1,.2,.42,.014,'Acier',n=4)
for i in range(12):
    s, t = ((eau.uniform(5.,9.5),eau.uniform(-9.6,-7.7)) if i < 7 else (eau.uniform(-7.,-2.),eau.uniform(-9.4,-8.)))
    cygne(bateau(p,s,t,eau.uniform(0.,tau),.01),1.2)
p.draw('Bateaux',0,0,0)

# --- The terrace by the water and the square ----------------------------------------------
group('20  •  Guinguette et placette')


def parasol(q, u, v, z, ton, r=.44, h=.7):
    q.vertical(u,v,z,z+h,.013,'Bois',n=5)
    lathe(q,u,v,[(z+h-.17,r),(z+h-.13,r),(z+h+.03,.02)],ton,8,pi/8)


def table(q, u, v, z, chaises=4, phase=0., plein=.7):
    q.vertical(u,v,z,z+.13,.014,'Fonte',n=5)
    lathe(q,u,v,[(z+.13,.14),(z+.15,.14)],'Toile',10)
    for i in range(chaises):
        a = phase+tau*i/chaises
        f = Cadre(q,u+.25*cos(a),v+.25*sin(a),z,a-pi/2)
        f.block(0,0,.08,.1,.1,.014,'Bois')
        f.block(0,.05,.14,.1,.016,.12,'Bois')
        for k in (-.04,.04):
            f.vertical(k,0,0.,.08,.01,'Fonte',n=3)
        if eau.random() < plein:
            assis(f,0,0,.09,eau.choice(habits),1.15)


TERRASSE, W, H = -.36, 6.4, 2.9
p = city_parts()
g = Cadre(p,*rive(9.6,-12.15),TERRASSE,-FLOT)
g.block(0,0,-.03,W,H,.06,'Ponton')
for v in (-H/2-.012,H/2+.012):
    g.block(0,v,-.05,W+.05,.03,.12,'Bois')
for u in (-W/2-.012,W/2+.012):
    g.block(u,0,-.05,.03,H+.05,.12,'Bois')
for i in range(int(W/.32)):                                # the joints between its boards
    g.block(-W/2+.32*(i+.5),0,.0005,.016,H-.02,.005,'Bois')
for u in [-W/2+.1+i*(W-.2)/6 for i in range(7)]:
    for v in (-.2,H/2-.12):
        g.vertical(u,v,-1.6,-.05,.045,'Bois brun',n=6)
for u in [-W/2+i*W/16 for i in range(17)]:
    g.vertical(u,H/2,0.,.17,.012,'Bois',n=4)
for v in [-.35+i*(H/2+.35)/5 for i in range(5)]:
    for u in (-W/2,W/2):
        g.vertical(u,v,0.,.17,.012,'Bois',n=4)
g.tube((-W/2,H/2,.17),(W/2,H/2,.17),.016,'Bois',n=4)
for u in (-W/2,W/2):
    g.tube((u,-.35,.17),(u,H/2,.17),.016,'Bois',n=4)
q = Cadre(g,-W/2+.72,.42,0.)                               # the bar, a board hut with a striped awning
q.block(0,0,.36,1.1,1.2,.72,'Bois bleu')
for v,k in ((-.72,1),(.72,-1)):
    planche(q,[(-.68,min(v,0.),.7 if v < 0 else .98),(.68,min(v,0.),.7 if v < 0 else .98),(-.68,max(v,0.),.98 if v < 0 else .7),(.68,max(v,0.),.98 if v < 0 else .7)],'Zinc',.03)
for u in (-.55,.55):
    q.face([(u,-.6,.72),(u,.6,.72),(u,0.,.96)] if u > 0 else [(u,.6,.72),(u,-.6,.72),(u,0.,.96)],'Bois bleu')
f = Cadre(q,0,0,0,pi/2)
plat(f,0,-.562,.3,.8,.32,'honey')
f.block(0,-.62,.28,.96,.16,.04,'Ponton')
f.face([(-.5,-.95,.6),(.5,-.95,.6),(.5,-.56,.74),(-.5,-.56,.74)],'c9483a')
f.face([(-.5,-.56,.735),(.5,-.56,.735),(.5,-.95,.595),(-.5,-.95,.595)],'c9483a')
plat(q,0,-.612,.32,.5,.26,'honey')
for i,(u,v) in enumerate(((-1.1,.75),(-.1,.85),(.95,.75),(2.,.85),(2.75,.05),(-1.15,-.5),(.0,-.45),(1.1,-.55),(2.1,-.65))):
    table(g,u,v,0.,4 if i%3 else 3,.4*i,.75)
    if i in (0,2,3,6,8):
        parasol(g,u,v,.02,('Toile','c9483a','Toile','3f7fa8','e0a63c')[i%5])
for u in (-1.6,.55,2.9):                                   # lamps on a string from post to post
    for v in (-H/2+.12,H/2-.12):
        g.vertical(u,v,0.,1.08,.018,'Bois',n=5)
for (a,b),(c,e) in (((-1.6,-H/2+.12),(.55,-H/2+.12)),((.55,-H/2+.12),(2.9,-H/2+.12)),((-1.6,H/2-.12),(.55,H/2-.12)),((.55,H/2-.12),(2.9,H/2-.12)),((-1.6,-H/2+.12),(.55,H/2-.12)),((.55,H/2-.12),(2.9,-H/2+.12))):
    avant = None
    for i in range(11):
        k = i/10
        x, d, z = a+(c-a)*k, b+(e-b)*k, 1.07-.72*k*(1-k)
        if avant:
            g.tube(avant,(x,d,z),.006,'Fonte',n=3)
        avant = x, d, z
        lathe(g,x,d,[(z-.06,.007),(z-.035,.028),(z-.005,.007)],'Verre de lanterne',6)
for i in range(3):                                         # steps from the lawn
    g.block(.15,-H/2-.12-.14*i,.0+.02*i,1.2,.14,.05,'Ponton')
p.draw('Guinguette',0,0,0)
plots.reserve(*rive(9.6,-12.4),W+.4,H+1.,-FLOT,fixed=True)

p = city_parts()
PLACE = rive(15.1,-24.9)
x, d = PLACE                                               # a stone fountain in the middle of the square
z = terrain(x,d)
for z0,z1,r,m in ((0.,.07,.86,'Tuffeau ancien'),(.07,.13,.76,'Tuffeau ancien'),(.13,.33,.6,'Tuffeau')):
    lathe(p,x,d,[(z+z0-.02,r),(z+z1,r)],m,8,pi/8)
lathe(p,x,d,[(z+.33,.64),(z+.38,.64)],'Tuffeau ancien',8,pi/8)
lathe(p,x,d,[(z+.36,.54),(z+.386,.54)],'Bassin',8,pi/8)
lathe(p,x,d,[(z+.3,.12),(z+.62,.09),(z+.8,.1),(z+.86,.32),(z+.9,.33)],'Tuffeau',10)
lathe(p,x,d,[(z+.89,.28),(z+.905,.28)],'Bassin',10)
lathe(p,x,d,[(z+.9,.07),(z+1.1,.05),(z+1.16,.1),(z+1.25,.05),(z+1.3,.0)],'Tuffeau ancien',8)
plots.reserve(x,d,1.7,1.7,0.,fixed=True)
# Café tables below the houses and across the square.
for i,(a,b) in enumerate(((13.5,-22.5),(14.4,-22.1),(15.3,-22.5),(16.2,-22.1),(13.6,-27.),(14.5,-27.5),(15.4,-27.1),(13.5,-24.1))):
    x, d = rive(a,b)
    table(p,x,d,terrain(x,d),4,.7*i,.7)
    if i%2 == 0:
        parasol(p,x,d,terrain(x,d),('c9483a','Toile','3f7fa8','Toile')[i//2])
    plots.reserve(x,d,.7,.7,0.,fixed=True)


def banc(p, x, d, turn, z=None):
    q = Cadre(p,x,d,(sol(x,d) if z is None else z)+.015,turn)
    q.block(0,0,.09,.42,.13,.022,'Bois')
    q.block(0,.065,.165,.42,.02,.1,'Bois')
    for s in (-1,1):
        q.block(s*.16,0,.04,.03,.1,.08,'Fonte')


for s,t,a in ((-10.6,-15.7,0.),(-6.4,-16.2,0.),(-2.2,-16.6,0.),(1.6,-15.9,0.),(12.,-15.9,0.),(15.6,-15.9,0.),(20.6,-15.9,0.),(25.,-16.2,0.),(16.7,-24.6,-pi/2),(13.4,-25.6,pi/2),
              (3.2,15.2,pi),(8.8,15.1,pi),(6.2,16.6,pi)):
    banc(p,*rive(s,t),a-FLOT)
for k in (3.1,8.2,13.3):
    banc(p,*douve(k,6.15),CAP)
p.draw('Placette',0,0,0)

# --- Trees --------------------------------------------------------------------------------
group('21  •  Arbres')
crowns = Batch([foliage('Feuillage '+h,h) for h in
                ('2f4a2c','3f6235','56803b','749847','98ae50','4d7049','7f9f58','a6b768','c5c97b','38603c','5b8540','d8556a','edc04f','f1e3e0','a26bb0')])
twigs, wood = city_parts(), Random(3501)
tilleul, marronnier, platane, saule, peuplier = (0,1,2,3), (0,1,10,3), (5,1,6,7), (5,6,7,8), (9,1,10,4)


def rameau(p, r, h, shade, n, leaf=1.):
    """Leaves round the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*wood.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wood.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            k = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*r*leaf
            w = (k-q).cross(up).normalized()*r*leaf*wood.uniform(.1,.17)
            m = q.lerp(k,.6)+up*.05*r*leaf
            crowns.face([q,m-w,k,m+w],wood.choice(shade[1:] if u > -.1 else shade[:2]))


def arbre(x, d, z, h, large=1., shade=tilleul, sprigs=17, n=8, leaf=1.):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = large*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        rameau(xyz(*c),k*large,k,shade,n,leaf)
    span.finish()


def planter(x, d, h, z=None, **look):
    """A tree where there is room for its crown."""
    if plots.fits(x,d,.42*h,.42*h):
        arbre(x,d,sol(x,d) if z is None else z,h,**look)
        plots.reserve(x,d,.5*h,.5*h)


def buisson(x, d, z, r, shade=tilleul):
    span = TreeSpan(x,d,z,crowns,twigs)
    for i in range(3):
        a = 2.1*i+x
        rameau(xyz(x+.45*r*cos(a),d+.45*r*sin(a),z+.45*r),.75*r,.7*r,shade,9,.62)
    span.finish()


def massif(x, d, z, r, tons=(11,12,13,14)):
    """A clump of summer flowers."""
    span = TreeSpan(x,d,z,crowns,twigs)
    rameau(xyz(x,d,z+.06),r,.12,(1,2),6)
    for i in range(7):
        a, t = 2.4*i, r*sqrt((i+.5)/7)
        rameau(xyz(x+t*cos(a),d+t*sin(a),z+.17),.09,.05,(wood.choice(tons),)*2,2)
    span.finish()


# Planes on the grassy quay, lower ones where they would stand before the terrace.
for s,t,h,look in ((-12.4,-17.6,2.2,platane),(-3.4,-19.4,2.5,platane),(-.9,-19.7,2.4,platane),(1.5,-19.2,2.6,platane),(-3.9,-15.7,1.6,saule),
                   (7.4,-19.6,1.6,tilleul),(9.9,-19.8,1.45,marronnier),(12.3,-19.9,1.5,tilleul),(16.1,-18.7,1.9,platane),
                   (20.4,-18.6,2.4,platane),(22.9,-19.,2.5,platane),(25.6,-18.7,2.4,platane),(28.4,-19.,2.5,platane),(21.6,-14.9,1.5,saule),(26.4,-14.8,1.6,saule)):
    planter(*rive(s,t),h,shade=look,large=1.1,sprigs=18 if h > 2. else 13)
for s,t,h in ((13.7,-28.9,1.7),(16.9,-26.6,1.8),(17.,-23.3,1.7),(13.,-21.6,1.3)):   # limes on the square
    planter(*rive(s,t),h,shade=tilleul,large=1.1,sprigs=15)
for u,v,h in ((-3.,.9,1.),(-1.6,2.1,1.2),(-4.4,2.4,1.1),(1.6,1.2,1.6),(1.7,3.6,1.7),(-7.3,2.4,1.9)):
    x, d, _ = abbaye.point(u,v)
    if u > 0 or u < -7.:
        planter(x,d,h,shade=marronnier,sprigs=14)
    else:
        arbre(x,d,terrain(x,d),h,shade=tilleul,sprigs=12)
# The slope below the boulevard, the promenade above the moat, the old quay and the court of the castle.
for x,d,h,look in ((*rive(2.6,17.),1.7,marronnier),(*rive(5.7,17.8),1.9,tilleul),(*rive(6.3,14.7),1.5,saule),(*rive(9.4,17.6),1.9,platane),(*rive(11.6,15.2),1.6,tilleul),
                   (*rive(8.,19.2),1.7,marronnier),(*rive(11.4,18.6),1.7,tilleul),(*rive(17.4,14.6),1.5,tilleul),(*rive(20.,14.6),1.5,tilleul)):
    planter(x,d,h,shade=look,sprigs=15)
for i in range(6):
    planter(*douve(3.+2.3*i,7.5),1.5+.1*(i%3),shade=(tilleul,platane)[i%2],sprigs=14)
for i in range(9):                                         # along the boulevard
    a, b = boulevard[2+2*i], boulevard[3+2*i]
    t = atan2(b[1]-a[1],b[0]-a[0])
    for k in (-1.6,1.6):
        planter(a[0]-k*sin(t),a[1]+k*cos(t),wood.uniform(1.5,1.8),shade=platane,sprigs=13)
for i in range(15):
    planter(*rive(-44.+1.9*i,14.4),wood.uniform(1.15,1.4),shade=(tilleul,platane)[i%2],sprigs=11)
for a,b,h in ((5.2,5.3,1.),(1.5,8.6,1.2),(4.4,9.5,1.3),(9.9,10.6,1.3),(5.,8.2,1.1),(10.4,8.4,1.1)):
    x, d = cour(a,b)
    arbre(x,d,COUR,h,shade=(tilleul,marronnier)[int(10*h)%2],sprigs=12)
for x,d,h in ((12.2,.2,1.1),(13.4,1.4,1.15),(14.6,2.6,1.1),(15.6,3.5,1.1),(10.4,-2.,1.),(9.2,-.8,1.)):
    arbre(x,d,COUR,h,shade=tilleul,sprigs=12)
for i in range(7):                                         # beside the stairs
    x, d = -7.55-.02*i, .6+1.9*i
    planter(x,d,1.05+.1*(i%3),shade=(tilleul,marronnier)[i%2],sprigs=10)
# Bushes in the clefts of the rock and on its ledge.
for i in range(2,len(crete)-2,2):
    x, d, n = crete[i]
    top = pied(x-1.7*cos(n),d-1.7*sin(n))
    if i%14 in (0,2,4):
        massif(x-.16*cos(n),d-.16*sin(n),top,.303,(13,14,14))
        buisson(x-.48*cos(n),d-.48*sin(n),top-.055,.416,marronnier)
    if wood.random() < .42:                                # along the edge
        buisson(x-.1*cos(n),d-.1*sin(n),top-.04,wood.uniform(.2,.36),(saule,tilleul,platane)[i%3])
    if wood.random() < .34:                                # on a ledge
        j = wood.randint(4,9)
        q = points[i][j]
        a, b = C*q.x-S*q.y, S*q.x+C*q.y
        buisson(a,b,q.z-.05,wood.uniform(.18,.32),(tilleul,marronnier,saule)[i%3])
    if wood.random() < .5:                                 # at the foot
        o = .75*min(1.,.25+.45*top)+.12
        buisson(x+o*cos(n),d+o*sin(n),sol(x+o*cos(n),d+o*sin(n))-.02,wood.uniform(.2,.34),(tilleul,marronnier)[i//2%2])
for coins in cours:                                        # yards
    (a,b),(c,e),(m,n),(o,t) = coins
    for _ in range(max(2,round(hypot(c-a,e-b)*.45))):
        for essai in range(8):
            i, j = wood.uniform(.2,.8), wood.uniform(.3,.7)
            x = (1-j)*((1-i)*a+i*c)+j*((1-i)*o+i*m)
            d = (1-j)*((1-i)*b+i*e)+j*((1-i)*t+i*n)
            h = wood.uniform(1.5,2.3)
            if plots.fits(x,d,.5*h,.5*h):
                planter(x,d,h,shade=(tilleul,marronnier,platane,peuplier)[int(4*wood.random())],sprigs=12)
                break
for s,t,r in ((-10.4,-14.9,.3),(-1.9,-14.6,.32),(.4,-14.9,.28),(3.2,-14.5,.3),(6.5,-14.9,.26),(14.9,-14.7,.34),(18.9,-14.6,.3),(23.6,-14.5,.34),(6.6,-18.6,.26),(11.2,-18.4,.24)):
    x, d = rive(s,t)
    buisson(x,d,sol(x,d)-.03,r,(saule,tilleul)[int(2*wood.random())])
for s,t in ((5.,-19.6),(6.9,-17.6),(8.6,-17.3),(10.6,-17.5),(12.,-17.9),(14.9,-17.7),(2.8,-18.),(-6.4,-17.4),(-2.6,-17.9),(18.9,-17.2),(13.2,-24.9),(17.,-25.),(15.,-29.4),(16.3,-28.8)):
    massif(*rive(s,t),sol(*rive(s,t)),wood.uniform(.24,.32))
for i in range(6):
    massif(*douve(3.2+2.3*i,5.98),sol(*douve(3.2+2.3*i,5.98)),.2)
twigs.draw('Crown clusters • Rameaux',0,0,0)
crowns.flush('Crown clusters')['breeze'] = .34

# --- Traffic, people and lights -----------------------------------------------------------
group('22  •  Passants et lumières')
r = Random(9)
laques = 'e9e6df','2f3b4a','8c2f2c','a9b0b5','3f5d73','d8d3c6','5a5f63','c9a24a'


def voiture(p, x, d, z, turn, ton):
    q = Cadre(p,x,d,z,turn)
    q.block(0,0,.13,.82,.35,.14,ton)
    rings(q,[[(u*a-.04,v*b,h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for h,a,b in ((.2,.29,.16),(.31,.19,.14))],'smoke')
    q.block(-.04,0,.316,.38,.28,.016,ton)
    for u in (-.26,.26):
        q.tube((u,-.18,.068),(u,.18,.068),.068,'Fonte',n=8)


p = city_parts()
for i in range(26):                                        # on the quay road
    s = -46.+3.3*i+r.uniform(-1.,1.)
    k = r.choice((-1,1))
    if s < 31.:
        voiture(p,*rive(s,13.+.33*k),.02,-FLOT+(0. if k < 0 else pi),r.choice(laques))
for u,k in ((2.6,-1),(6.4,1),(9.3,-1),(14.2,1),(17.6,-1),(21.,1)):
    x, d, _ = verdun.point(u,.4*k)
    voiture(p,x,d,.94+.28*sin(pi*u/23.),verdun.turn+(0. if k < 0 else pi),r.choice(laques))
for u,k in ((3.2,1),(8.4,-1),(12.6,1),(17.4,-1),(21.4,1)):
    x, d, _ = basse.point(u,.33*k)
    voiture(p,x,d,.955,basse.turn+(0. if k < 0 else pi),r.choice(laques))
for i,k in ((2,1),(5,-1),(8,1),(11,-1),(14,1),(18,-1)):
    (x,d), (u,v) = boulevard[i], boulevard[i+1]
    t = atan2(v-d,u-x)
    voiture(p,x-.42*k*sin(t),d+.42*k*cos(t),sol(x,d)+.05,t+(0. if k < 0 else pi),r.choice(laques))
for s in (-9.,-6.6,-2.4,-.8,7.7,9.1,20.6,24.4,27.2):        # parked along the street of the Doutre
    voiture(p,*rive(s,-22.1),sol(*rive(s,-22.1))+.01,-FLOT+(pi if r.random() < .5 else 0.),r.choice(laques))
p.draw('Voitures',0,0,0)


def gens(points, nombre=(1,2,2,3), dessus=.02):
    """Small groups of people at these points on the ground, but not on the ramps of the bridges."""
    return [(x,d,sol(x,d)+dessus,r.choice(nombre)) for x,d in points
            if not any(-9. < a < .5 and abs(o) < 1.3 for a,o in (le_long_du_pont(pont,x,d) for pont in (BASSE,VERDUN)))]


def le_long(ligne, n, ecart=.2):
    return [(x+r.uniform(-ecart,ecart),d+r.uniform(-ecart,ecart)) for x,d in (ligne[int((i+r.random())*(len(ligne)-1)/n)] for i in range(n))]


strollers('Quai • promeneurs',1,gens(le_long(berge,17))+gens([rive(r.uniform(-13.,30.),r.uniform(-19.8,-14.2)) for _ in range(16)],(2,2,3))
          +gens([rive(s+r.uniform(-.6,.6),-12.2) for s in (-11.,-7.,-3.4,.4,2.6,15.,19.,24.)],(1,2),.03)
          +gens([rive(3.6+r.uniform(-.4,.4),t) for t in (-24.,-22.6,-20.6,-18.6)],(2,2,3)),habits,.34)
strollers('Placette • passants',2,gens([rive(r.uniform(13.4,17.4),r.uniform(-29.6,-21.4)) for _ in range(13)],(1,2,2,3))
          +gens([rive(s,-24.6+r.uniform(-.5,.5)) for s in (-1.4,1.6,6.,8.2,10.6)],(1,2,2)),habits,.34)
x, d, z = g.point(0,0,.006)
strollers('Guinguette • clients',3,[(*g.point(u,v)[:2],z,n) for u,v,n in ((-1.75,.1,2),(-.6,.15,1),(.5,.25,2),(1.6,.1,2),(2.75,-.9,1),(-1.7,1.1,1),(.45,-1.1,2),(1.5,1.2,1))],habits,.34)
strollers('Quai Ligny • passants',4,gens([rive(s+r.uniform(-.5,.5),12.05) for s in (-34.,-27.,-20.,-17.,-12.,-9.,-5.4,-2.,1.,3.6,5.9,7.4,10.4,16.,21.)],(1,2,2,3))
          +gens([rive(s,14.75) for s in (-33.,-28.,-24.,-20.,-17.,-15.4,-14.2)],(2,2,3))+gens([(-6.4+r.uniform(-.5,.5),d) for d in (.6,2.4,4.7,6.6,9.,11.2,13.)],(1,2,2),.2),habits,.33)
strollers('Château • chemin de ronde',17,
          [(x+u,d+v,(MOULIN if (x,d)==NORD else HAUT)-.147,n)
           for x,d,k,i in tours if k<2 for u,v,n in ((-.431,-.404,2),(.357,-.494,1))]
          +[(NORD[0]+.12,NORD[1]+.11,MOULIN-.012,3)],habits,.352)
strollers('Château • visiteurs',5,[(*cour(a,b),COUR+.03,n) for a,b,n in ((1.4,4.9,2),(4.9,4.4,3),(5.1,6.6,2),(3.6,4.7,2),(10.6,4.2,2),(9.9,6.3,3),(8.,6.1,2))]
          +[(11.4,1.4,COUR+.03,3),(12.9,-.6,COUR+.03,2),(14.4,.9,COUR+.03,2),(16.,2.2,COUR+.03,2),(12.6,3.4,COUR+.03,2)]
          +gens([douve(k,3.75) for k in (2.6,5.2,7.6,10.4,13.2)],(1,2,2))+gens([douve(k,6.75) for k in (3.8,6.6,9.4,12.)],(2,2,3))
          +gens([rive(s,t) for s,t in ((3.9,15.9),(7.4,15.6),(9.8,16.2),(5.6,16.4))],(2,2,3)),habits,.33)
strollers('Ponts • passants',6,[(*verdun.point(u,k*.68)[:2],.93+.28*sin(pi*u/23.),n) for u,k,n in ((1.6,1,2),(4.4,-1,2),(7.9,1,1),(11.2,-1,3),(13.1,1,2),(16.,-1,2),(19.6,1,2),(22.4,-1,1))]
          +[(*basse.point(u,k*.8)[:2],.98,n) for u,k,n in ((2.,-1,2),(6.1,1,1),(9.8,-1,2),(14.6,1,2),(19.4,-1,1))],habits,.32)


def lanterne(p, x, d, z, w=1., h=.66):
    p.vertical(x,d,z,z+h,.018,'Fonte',.011,6)
    p.vertical(x,d,z,z+.07,.036,'Fonte',.02,6)
    lathe(p,x,d,[(z+h,.02),(z+h+.1,.05),(z+h+.115,.05)],'Verre de lanterne',6)
    lathe(p,x,d,[(z+h+.115,.06),(z+h+.165,.006)],'Fonte',6)
    feu('Lanterne',xyz(x,d,z+h+.34),30.*w,.08,'ffc47c')


p = city_parts()
for s,t,w in ((-10.,-15.3,1.),(-5.4,-15.9,1.),(.2,-15.5,1.1),(7.4,-15.7,1.),(12.8,-15.7,1.1),(18.9,-15.4,1.),(22.4,-15.4,1.),(27.4,-15.5,1.),
              (13.2,-23.3,1.),(16.9,-22.,1.),(16.4,-28.4,1.),(3.,-24.8,.9),(3.,-20.4,.9),(-2.6,-21.1,.9),(8.4,-21.1,.9),(21.,-21.1,.9)):
    x, d = rive(s,t)
    lanterne(p,x,d,sol(x,d),w)
for s in (-37.,-31.,-25.5,-20.,-16.8,-11.6,-7.4,-3.2,1.2,5.2,9.4,17.6,22.4):
    lanterne(p,*rive(s,12.),.04,1.1)
for u in (2.4,7.6,12.8,18.):
    x, d, _ = verdun.point(u,.84)
    lanterne(p,x,d,1.3+.28*sin(pi*u/23.),.9,.5)
for u in (1.5,8.7,15.9,22.):
    x, d, _ = basse.point(u,.86)
    lanterne(p,x,d,.97,.9)
for d in (-.9,3.9,8.7):
    lanterne(p,-5.45,d,sol(-5.45,d)+.1,.8)
for i in (3,9,15):
    (x,d), (u,v) = boulevard[i], boulevard[i+1]
    t = atan2(v-d,u-x)
    lanterne(p,x+1.15*sin(t),d-1.15*cos(t),sol(x+1.15*sin(t),d-1.15*cos(t)),1.)
for k in (3.6,9.):
    lanterne(p,*douve(k,6.3),sol(*douve(k,6.3)),1.)
for a,b in ((5.2,3.8),(9.9,5.4)):
    lanterne(p,*cour(a,b),COUR,.8,.5)
lanterne(p,12.4,1.9,COUR,.8,.5)
x, d, z = abbaye.point(-3.1,-.5,0.)
lanterne(p,x,d,z,.9)
p.draw('Lanternes',0,0,0)
for u in (-.9,1.8):
    feu('Guinguette • lampions',xyz(*g.point(u,0.,.95)),26.,.3,'ffc070')
# Floodlights on the striped towers, the cathedral and the lodge.
for s_ in (-11.4,-7.8,-4.2,-.6):
    feu('Château • projecteur',xyz(*rive(s_+.5,12.2),2.7),72.,.4,'ffd2a0',xyz(*rive(s_,16.2),4.6))
for k in (3.4,8.4,13.4):
    x, d = douve(k,4.9)
    feu('Château • projecteur',xyz(x,d,sol(x,d)+2.5),84.,.4,'ffd2a0',xyz(*douve(k,0.),5.))
x, d = CATHEDRALE
for u in (-1.6,1.6):
    feu('Cathédrale • projecteur',xyz(x+u,d-3.2,VILLE+1.),26.,.2,'ffd9ac',xyz(x+.45*u,d+.3,VILLE+4.4))
x, d = cour(5.6,5.4)
feu('Logis • projecteur',xyz(x,d,COUR+.3),20.,.2,'ffd3a0',xyz(*cour(6.6,8.),COUR+1.4))
p = city_parts()                                           # the flag on the corner tower
p.vertical(*OUEST,HAUT-.2,HAUT+1.75,.025,'Acier',.014,6)
p.draw('Hampe',0,0,0)
tricolour('Drapeau',*OUEST,HAUT+1.7,.82,('2b4a8b','f4f1ea','c8313a'),.35,vertical=True)
