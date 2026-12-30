"""Kiel. The fjord from the inner end of the Hörn, looking north-north-east (bearing about 29 degrees) to the open Baltic."""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from country_homes import Frame, finish, haze
from city_kit import city_paving
from hillside import aim_camera, color, focus, foliage, key, moments

pitch, target = 14., 2.
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
sea, quay, horizon = -1.1, -.7, 41.
skyline = lens.see(0.,horizon,sea)[1]
sun_at = -2.3                    # where the sun stands over the open Baltic in the evening


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Klinker','9b5a4b','754237'), ('Klinker dunkel','77493f','55322a'), ('Klinker hell','b47d66','8d5a49'), ('Gelbklinker','cda873','a7824f'),
        ('Putz weiß','f1ebde','d2c8b6'), ('Putz creme','ead8b2','cbb286'), ('Putz grau','c7c6c1','9d9c98'), ('Putz blau','b9ccd6','8ea7b5'),
        ('Putz rosa','dfb9a2','b98c74'), ('Putz grün','c2cbb0','96a081'), ('Sandstein','dfd0b3','b6a380'), ('Sandstein dunkel','c4b08d','988462'),
        ('Beton','c8c4ba','98938a'), ('Gesims','d9d1c2','aca28f'), ('Rahmen','f3efe5','d8d1c2'),
        ('Ziegel','ad604a','824636'), ('Ziegel braun','82584c','5d3d34'), ('Schiefer','626b75','444c56'), ('Kies','b9ae9c','8f8474'),
        ('Kupfer','67a48d','467a65'), ('Zink','a6afb2','7c878a'), ('Gründach','83995a','5f7843'), ('Teer','56575d','3d3e44'),
        ('Pflaster','b3aca1','9b9286'), ('Platten','d0c6b5','a99e8a'), ('Asphalt','6b6d73','4d4e55'), ('Radweg','ab5a44','863f31'),
        ('Granit','b6ada0','8a8175'), ('Kaimauer','a3988b','756c61'), ('Rasen','7d9c50','587539'), ('Ufer','6d8a4e','4b6a3a'),
        ('Sand','ead6ac','c8ad7c'), ('Schotter','8f8479','6b6159'), ('Steg','bda585','917a5b'), ('Eiche','b0815a','825b3c'), ('Holz','8a6246','5c3e2c'), ('Rinde','75604c','4d3e30'),
        ('Hallenblech','dfe3e4','b5bcc0'), ('Hallenblau','7fa3bd','587d99'), ('Grundierung','a5523c','7c3828')):
    fine = 3.4 if name.startswith('Sandstein') else 1.
    surface(name,tone,.78,texture=(shade,(2.5*fine,2.8*fine,3.1*fine),.012))
for name,tone in (
        ('Weiß','fbf9f3'), ('Rot','cb3429'), ('Blau','2a62a6'), ('Hellblau','6aa9cf'), ('Nachtblau','1f3560'), ('Grün','2f8159'), ('Gelb','f3bf3a'),
        ('Orange','ea752c'), ('Schwarz','26272c'), ('Marinegrau','a9b3b9'), ('Marinegrau dunkel','75828b'), ('Kranblau','2f74b8'), ('Kranblau dunkel','235a94'),
        ('Unterwasser','8f3b2e'), ('Ocker','dba84f'), ('Segeltuch','f7f1e3'), ('Lohe','a4502f'), ('Haut','dba078'), ('Haut dunkel','a46d4a'),
        ('Haar','3a2a22'), ('Haar blond','b28f5c'), ('Gummi','2a2a2e'), ('Tür','4c3a30'), ('Lila','9d8fc4'), ('Rosa','dc6a8b'), ('Türkis','3fb3ae')):
    surface(name,tone,.55)
city_paving(material('Pflaster'),1.1,1.1,radians(6.))
surface('Eisen','2e3335',.42,.4)
surface('Edelstahl','c3c9cb',.25,.7)
surface('Gold','e2b13e',.3,.75)
surface('Glas','2f4756',.18,.3)
surface('Glasdach','a9c3cb',.16,.25)
surface('Laterne','ffd693',.32,glow=6.)
surface('Weißlicht','fff0c8',.3,glow=8.)
surface('Rotlicht','ff3a2c',.32,glow=6.)
surface('Grünlicht','36e79a',.32,glow=5.)


def leuchten(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[('dawn','day','evening','dusk','night').index(phase)],frame)


fenster = []
for i,(base,shade,tint,gain) in enumerate((
        ('4d6a7e','2d4154','986549',.02), ('5c6f7d','323b4a','c78747',.05), ('465d70','293240','ffc065',.6),
        ('4a4b50','232329','ffbe73',1.6), ('564a43','2a2327','ef9340',1.25), ('625c5b','2b2a32','ffcf8c',2.))):
    fenster.append('Fenster %d'%i)
    surface(fenster[-1],base,.24,.2,(shade,(6.,6.,2.),.001))
    leuchten(fenster[-1],tint,gain,(.5,.02,.5,.95,1.05))

for family,tones in (
        ('Linde',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76')),
        ('Buche',('28452c','365734','486b3a','5f8143','779650','92ab5e','aebf72')),
        ('Strauch',('3c5733','4f6d3a','648343','7c994f','96ac5f','b0bf74','c9cf8d'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('c33d5e','f2b63c','8d8fd0','f0e6d2')):
    foliage('Blüte %d'%i,tone,(tone,(9.,9.,9.),.02))


def scheibe(rng, warm=False):
    return fenster[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


# --- Plan geometry ---------------------------------------------------------------------------

def world(f, x, d):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,0.)
    return p.x*C-p.y*S, p.x*S+p.y*C


def ease(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def across(line, d):
    for (a,x),(b,y) in zip(line,line[1:]):
        if d <= b:
            return x+(y-x)*(d-a)/(b-a) if d > a else x
    return line[-1][1]


def curve(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
    fine.append(points[-1])
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n:
            t = walked/n
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out+[(*fine[-1],out[-1][2])]


def beside(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


# The shores by depth. In the west the city quays, Kiellinie and the canal mouth at Holtenau, in the east the ferry quay and the yard.
west = [(-90.,-6.6),(-5.,-6.6),(3.,-6.1),(7.6,-5.5),(8.,-4.5),(14.4,-4.4),(14.8,-5.),(17.2,-4.9),(17.6,-4.2),(20.8,-4.2),(21.2,-5.2),(28.2,-5.),(28.6,-4.7),
        (32.,-4.8),(33.6,-5.2),(34.8,-6.2),(35.6,-8.6),(37.,-8.4),(37.8,-5.8),(38.8,-4.9),(40.,-4.3),(41.2,-4.1),(47.,-4.)]
ost = [(-90.,5.8),(-4.7,5.8),(-4.5,9.8),(-2.8,9.6),(12.4,2.6),(13.,2.4),(24.6,2.2),(25.,5.2),(32.4,5.2),(33.,7.4),(34.6,7.2),(35.4,5.2),(37.,4.4),(38.6,2.7),(40.,1.5),(41.2,1.2),(47.,1.1)]
hafen = 5.8, 15.6, -18.4, -12.8            # Germaniahafen
natur = 33.                                 # beaches and grass from here on


def far(d):
    """How much houses and boats shrink on their way to the horizon."""
    return 1.-.55*ease((d-4.)/42.)**.75


def boden(x, d):
    """Flat quays, then the slopes on both sides of the fjord."""
    left, right = across(west,d)-x, x-across(ost,d)
    rise = 1.5*ease((left-4.)/17.)*ease((d-3.)/18.) if left > 0. else 2.1*ease((right-14.)/12.)*ease((d-15.)/14.)
    return quay+rise


def stadtboden(x, d):
    """Ground for the houses of the kit. It drops away behind the horizon."""
    return boden(x,min(d,horizon))+.04-1.4*max(0.,d-horizon+.7)


# --- Building blocks -------------------------------------------------------------------------

def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prism(f, loop, z0, z1, mat, top=None):
    """Upright walls over an outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def lathe(f, levels, mat, n=8, phase=None, lid=True):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(r*u,r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)


def ribbon(f, line, r0, r1, z, mat):
    """A strip between two offsets of a sampled line, level or z above the ground if z is a pair (ground, z)."""
    for a,b in zip(line,line[1:]):
        f.face([(x,d,z if isinstance(z,float) else z[0](x,d)+z[1]) for x,d in (beside(a,r1),beside(b,r1),beside(b,r0),beside(a,r0))],mat)


glyphs = {'O':((0,0,0,4),(2,0,2,4),(0,0,2,0),(0,4,2,4)), 'S':((0,0,2,0),(2,0,2,2),(0,2,2,2),(0,2,0,4),(0,4,2,4)), 'L':((0,0,0,4),(0,0,2,0)),
          'K':((0,0,0,4),(0,2,2,4),(0,2,2,0)), 'I':((1,0,1,4),), 'E':((0,0,0,4),(0,0,2,0),(0,2,1.6,2),(0,4,2,4))}


def schrift(f, text, x, d, z, h, mat):
    """Block letters on a wall, centred on x."""
    k, step = h/4., .84*h
    for i,c in enumerate(text):
        o = x+(i-(len(text)-1)*.5)*step-k
        for a,b,p,q in glyphs[c]:
            f.beam((o+a*k,d,z+b*k),(o+p*k,d,z+q*k),.19*h,.02,mat)


def haus(f, w, l, n, wand, dach, rng, *, h=.36, takt=.3, laden=True, form='sattel', glas=(.15,.21), sockel=.25):
    """A house on a w by l plot that looks towards negative depth: n storeys and a roof."""
    top = n*h+.08
    f.box(0.,0.,(top-sockel)*.5,w,l,top+sockel,wand)
    f.box(0.,0.,top,w+.07,l+.07,.05,'Gesims')
    for a,m,t in ((0.,l,w),(90.,w,l),(-90.,w,l)):
        e, k = f.child(0.,0.,0.,a).child(0.,-m*.5), max(1,round((t-.1)/takt))
        for j in range(n):
            if j == 0 and laden:
                for i in range(max(1,k//2)):
                    s = t*.92/max(1,k//2)
                    panel(e,(i+.5)*s-.46*t,-.012,.46*h,.8*s,.66*h,fenster[rng.choice((3,4,5,5,2))])
                e.box(0.,-.03,.86*h,t*.96,.07,.05,rng.choice(('Rot','Weiß','Grün','Blau','Schiefer','Gelb')))
                continue
            for i in range(k):
                x = ((i+.5)/k-.5)*(t-.1)
                panel(e,x,-.008,(j+.56)*h+.04,glas[0]+.045,glas[1]+.045,'Rahmen')
                panel(e,x,-.014,(j+.56)*h+.04,*glas,scheibe(rng))
    if form == 'flach':
        f.box(0.,0.,top+.06,w-.1,l-.1,.06,dach)
        for s in (-1,1):
            f.box(s*(w*.5-.03),0.,top+.09,.06,l,.14,wand)
            f.box(0.,s*(l*.5-.03),top+.09,w-.12,.06,.14,wand)
        for i in range(max(1,int(w*l/1.4))):
            q = rng.uniform(.14,.4)
            f.box(rng.uniform(-.34,.34)*w,rng.uniform(-.3,.3)*l,top+.17+.012*i,q,q*rng.uniform(.6,1.),.18,rng.choice(('Zink','Beton','Weiß')))
        return top
    rise, over = .42*min(w,l), .05
    a, b = w*.5+over, l*.5+over
    if form == 'walm':
        r = max(0.,a-b)
        ridge = [(-r,0.,top+rise),(r,0.,top+rise)]
        for quad in ([(-a,-b,top),(a,-b,top),ridge[1],ridge[0]],[(a,b,top),(-a,b,top),ridge[0],ridge[1]],
                     [(a,-b,top),(a,b,top),ridge[1]],[(-a,b,top),(-a,-b,top),ridge[0]]):
            f.face(quad,dach)
    else:
        f.child(0.,0.,0.,90.).prism([(-b,top),(b,top),(0.,top+rise)],-a,2*a,dach)
        for s in (-1,1):
            f.face([(s*(a+.004),-s*l*.46,top),(s*(a+.004),s*l*.46,top),(s*(a+.004),0.,top+rise*.9)],wand)
        for i in range(max(0,round(w/.62)-1)):
            x = ((i+1)/round(w/.62)-.5)*w
            f.box(x,-l*.3,top+rise*.42,.2,.26,.2,'Rahmen')
            f.box(x,-l*.3,top+rise*.42+.12,.26,.34,.04,dach)
            panel(f,x,-l*.3-.135,top+rise*.42,.13,.14,scheibe(rng))
    f.box(rng.uniform(-.3,.3)*w,.06*l,top+rise,.12,.16,.3,'Klinker dunkel')
    return top


# --- People, traffic and street furniture ------------------------------------------------------

def laterne(f, h=.72, watts=3., licht=True):
    f.tube((0.,0.,0.),(0.,0.,h),.02*h,'Eisen',.014*h,n=5)
    f.tube((0.,0.,h),(0.,0.,1.06*h),.03*h,'Eisen',.1*h,n=6)
    f.lump(0.,0.,1.11*h,.075*h,.075*h,.06*h,'Laterne',n=7)
    if licht:
        f.light('Laterne',(0.,-.02,.96*h),watts*h*h,.12*h,'ffc27c')


def mensch(f, rng, h=.25):
    h *= rng.uniform(.88,1.1)
    cloth = rng.choice(('Weiß','Weiß','Blau','Rot','Gelb','Hellblau','Grün','Rosa','Lila','Nachtblau','Orange','Türkis'))
    legs, skin = rng.choice(('Nachtblau','Nachtblau','Putz creme','Tür','Zink')), rng.choice(('Haut','Haut','Haut','Haut dunkel'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Haar','Haar blond','Holz','Sand')),.045*h,n=6)


def leute(name, spots, rng, h=.25):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.15
            mensch(f.child(x+r*cos(a)+rng.uniform(-.03,.03),d+r*sin(a)+rng.uniform(-.03,.03),z,rng.uniform(0.,360.)),rng,h)


def auto(f, l, lack, van=False):
    """A small car, its nose towards +x."""
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,lack)
    top = .42*k if van else .36*k
    a, b, c, e = ((-.48,.3,-.46,.18) if van else (-.4,.26,-.28,.1))
    low = [(a*k,-.2*k),(b*k,-.2*k),(b*k,.2*k),(a*k,.2*k)]
    up = [(c*k,-.165*k),(e*k,-.165*k),(e*k,.165*k),(c*k,.165*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*k),(*low[j],.22*k),(*up[j],top),(*up[i],top)],lack if van and i != 1 else 'Glas')
    f.box((c+e)*.5*k,0.,top+.008*k,(e-c)*k+.02*k,.35*k,.025*k,lack)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Gummi',n=7)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Weißlicht')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Rotlicht')


def bus(f, l, farbe='Weiß'):
    f.box(0.,0.,.17*l,l,.22*l,.22*l,farbe)
    f.box(0.,0.,.205*l,l*.985,.225*l,.08*l,'Fenster 4')
    for i in range(6):
        f.box((i/5-.5)*.95*l,0.,.205*l,.014*l,.23*l,.09*l,farbe)
    f.box(0.,0.,.075*l,.99*l,.224*l,.03*l,'Grün')
    for u in (-.32,.32):
        for s in (-1,1):
            f.tube((u*l,s*.09*l,.045*l),(u*l,s*.114*l,.045*l),.045*l,'Gummi',n=8)


def lastzug(f, l, plane, kabine=None):
    """An articulated lorry, or only its parked trailer."""
    f.box(-.08*l,0.,.19*l,.8*l,.17*l,.2*l,plane)
    f.box(-.08*l,0.,.08*l,.76*l,.1*l,.03*l,'Eisen')
    if kabine:
        f.box(.41*l,0.,.16*l,.14*l,.165*l,.21*l,kabine)
        panel(f.child(.481*l,0.,0.,90.),0.,-.002,.21*l,.14*l,.07*l,'Glas')
    for u in (-.4,-.33,-.26,.27,.42)[:None if kabine else 4]:
        for s in (-1,1):
            f.tube((u*l,s*.05*l,.045*l),(u*l,s*.088*l,.045*l),.042*l,'Gummi',n=6)


def baum(f, family, h, r, rng, count=7, name='Crown clusters • Linden', stamm=True):
    """A broadleaf crown made of sprays around a short trunk."""
    if stamm:
        f.tube((0.,0.,-.02),(.03*h,0.,h*.62),.05*h**.7,'Rinde',.03*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.42,.58)
        crown.spray(q*cos(a),q*sin(a),h*.76+(r*.3-q*.42)*.8+rng.uniform(-.04,.04)*h,s,s,s*.82,
                    '%s %d'%(family,rng.randint(2,4)),rng,n=6)
    crown.finish_crown(first)


def flagge(f, h, l, tuch, wind=0., n=8, m=4, hoch=.68):
    """A flag on its pole. tuch is a colour, or a function of the squares counted from the lower hoist. hoch is the hoist for a fly of one."""
    f.tube((0.,0.,0.),(0.,0.,h),.011+.006*h,'Weiß',.008,n=5)
    w = hoch*l
    def at(i, j):
        u = i/n
        return u*l*cos(wind)+.012,u*l*sin(wind)+.07*l*sin(5.*u+wind)*u,h-w+w*j/m-.1*l*u*u
    for i in range(n):
        for j in range(m):
            f.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],tuch(i,j) if callable(tuch) else tuch)


def norwegen(i, j):
    """22 by 16 squares."""
    return 'Nachtblau' if i in (7,8) or j in (7,8) else 'Weiß' if 6 <= i < 10 or 6 <= j < 10 else 'Rot'


def deutsch(i, j):
    return ('Gelb','Rot','Schwarz')[j]


def radler(f, rng, h=.27):
    """A cyclist riding towards +x."""
    for x in (-.3,.3):
        f.tube((x*h,-.012,.2*h),(x*h,.012,.2*h),.2*h,'Gummi',n=10)
        f.tube((x*h,-.014,.2*h),(x*h,.014,.2*h),.15*h,'Zink',n=10)
    f.line([(-.3*h,0.,.2*h),(-.06*h,0.,.55*h),(.26*h,0.,.56*h),(.3*h,0.,.2*h)],.02*h,rng.choice(('Rot','Blau','Schwarz','Türkis','Weiß')),n=4)
    cloth, skin = rng.choice(('Weiß','Gelb','Rot','Hellblau','Grün','Orange')), 'Haut'
    for s in (-1,1):
        f.line([(-.08*h,s*.05*h,.66*h),(.1*h,s*.06*h,.5*h),(.02*h,s*.06*h,(.24-.08*s)*h)],.045*h,'Nachtblau',n=4)
        f.tube((.06*h,s*.09*h,.98*h),(.27*h,s*.1*h,.68*h),.03*h,skin,n=3)
    f.tube((-.08*h,0.,.62*h),(.05*h,0.,1.04*h),.1*h,cloth,.12*h,n=6)
    f.lump(.09*h,0.,1.15*h,.075*h,.07*h,.085*h,skin,n=6,bands=2)
    f.lump(.08*h,0.,1.19*h,.085*h,.08*h,.07*h,rng.choice(('Haar','Haar blond','Weiß','Rot')),n=6,bands=2)


def zelt(f, k, dach='Segeltuch', streifen='Blau'):
    """A pagoda tent of the Kiel Week, with its counter and a string of bulbs."""
    for x in (-1,1):
        for d in (-1,1):
            f.tube((x*.46*k,d*.46*k,0.),(x*.46*k,d*.46*k,.62*k),.018*k,'Weiß',n=4)
    lathe(f,[(.62*k,.72*k),(.72*k,.44*k),(.9*k,.17*k),(1.14*k,.012)],dach,4)
    for a in (0.,90.,180.,270.):
        e = f.child(0.,0.,0.,a)
        e.box(0.,-.5*k,.61*k,1.02*k,.012,.09*k,streifen)
        for i in range(3):
            e.lump((i-1)*.36*k,-.52*k,.54*k,.022*k,.022*k,.026*k,'Laterne',n=5,bands=2)
    f.box(0.,-.3*k,.17*k,.8*k,.16*k,.34*k,'Holz')
    f.box(0.,-.3*k,.35*k,.86*k,.22*k,.03*k,'Weiß')


def strandkorb(f, k, stoff):
    """A hooded wicker beach chair."""
    f.box(0.,0.,.2*k,.62*k,.46*k,.32*k,'Weiß')
    f.box(0.,-.02*k,.37*k,.5*k,.4*k,.04*k,stoff)
    f.shape([(s*x*k,y*k,z*k) for s in (-1,1) for x,y,z in ((.31,.23,.36),(.31,.33,.98),(.31,-.16,1.),(.31,-.2,.8),(.31,-.02,.36))],
            [(0,1,2,3,4),(9,8,7,6,5),(0,5,6,1),(1,6,7,2),(2,7,8,3)],'Eiche')
    panel(f,0.,.2*k,.66*k,.54*k,.5*k,stoff)


def bank(f, w=.5):
    f.box(0.,0.,.11,w,.15,.03,'Eiche')
    f.box(0.,.08,.2,w,.025,.09,'Eiche')
    for s in (-1,1):
        f.box(s*w*.38,0.,.05,.03,.13,.1,'Eisen')


def schirm(f, rng, tuch):
    """A café table below a parasol, with its guests."""
    f.tube((0.,0.,0.),(0.,0.,.5),.012,'Weiß',n=5)
    lathe(f,[(.4,.3),(.42,.29),(.54,.012)],tuch,8)
    f.tube((0.,0.,.15),(0.,0.,.165),.1,'Weiß',n=8)
    for a in (20.,140.,260.):
        g = f.child(0.,0.,0.,a+rng.uniform(-20.,20.)).child(0.,-.18)
        g.box(0.,0.,.07,.09,.09,.02,'Eiche')
        g.box(0.,-.04,.13,.09,.015,.1,'Eiche')
        if rng.random() < .8:
            tuch = rng.choice(('Weiß','Blau','Rot','Gelb','Hellblau','Grün','Rosa'))
            g.tube((0.,0.,.08),(0.,0.,.19),.032,tuch,.026,n=5)
            g.lump(0.,0.,.22,.022,.022,.028,'Haut',n=5,bands=2)
            g.lump(0.,-.006,.235,.025,.025,.024,rng.choice(('Haar','Haar blond','Holz')),n=5,bands=2)


def busch(f, r, rng, bloom=None):
    g = f.child(name='Terrace flowers • Beete')
    g.lump(0.,0.,r*.8,r,r,r*.85,'Strauch %d'%rng.randint(1,3),rng,n=7)
    if bloom is not None:
        for i in range(5):
            a = 2.4*i+rng.random()
            g.lump(r*.72*cos(a),r*.72*sin(a),r*rng.uniform(.8,1.5),r*.26,r*.26,r*.24,'Blüte %d'%bloom,rng,n=5,bands=2)


# --- Boats -----------------------------------------------------------------------------------

def rumpf(f, l, beam, farbe, streifen, sheer=1., spiegel=False, deck='Eiche'):
    """Swept hull along x with a sheer stripe, a gunwale and an inboard side."""
    last = None
    for u,b,h in ((-.49,.72 if spiegel else .3,.97),(-.4,.9 if spiegel else .66,.87),(-.2,.99,.8),(0.,1.,.76),
                  (.2,.9,.82),(.36,.64,.97),(.46,.27,1.14),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.11*l),(.72,-.035*l),(.95,.4*top),(1.02,.88*top),(1.05,top),(.9,top),(.86,.76*top))
        flanks = [[((u*.98 if j < 2 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j,tone in enumerate(('Unterwasser',farbe,farbe,streifen,streifen,'Holz')):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],deck)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],farbe)
        last = flanks


def tuch(f, a, b, c, bauch, mat, n=4, streifen=None):
    """A bellied triangular sail between tack a, clew b and head c."""
    rows = []
    for j in range(n+2):
        t = j/(n+1.)
        row = []
        for i in range(n+1):
            u = i/n
            p = [a[k]+(b[k]-a[k])*u*(1.-t)+(c[k]-a[k])*t for k in range(3)]
            q = sin(pi*u)*(1.-t)*sin(pi*min(1.,.3+.7*t))
            row.append(tuple(p[k]+bauch[k]*q for k in range(3)))
        rows.append(row)
    for j,(low,up) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            f.face([low[i],low[i+1],up[i+1],up[i]],streifen if streifen and j in (1,2) else mat)


def yacht(f, l, band, wind=1., segel=True, spi=None):
    """A sailing yacht. spi names the two colours of a spinnaker."""
    rumpf(f,l,.29*l,'Weiß',band,.85,True)
    f.box(-.02*l,0.,.13*l,.36*l,.17*l,.06*l,'Weiß')
    f.box(0.,0.,.135*l,.27*l,.176*l,.026*l,'Glas')
    m = 1.32*l
    f.tube((.08*l,0.,.1*l),(.08*l,0.,m),.01*l,'Edelstahl',.006*l,n=4)
    f.tube((.08*l,0.,.23*l),(-.4*l,.06*l*wind,.25*l),.012*l,'Edelstahl',n=4)
    if not segel:
        f.tube((.06*l,0.,.27*l),(-.36*l,.05*l*wind,.285*l),.026*l,band,n=5)
        for x in (.5,-.48):
            f.tube((.08*l,0.,.98*m),(x*l,0.,.13*l),.004*l,'Edelstahl',n=3)
        return
    tuch(f,(.06*l,0.,.27*l),(-.39*l,.07*l*wind,.28*l),(.07*l,0.,.99*m),(0.,.09*l*wind,0.),'Segeltuch',4,band)
    if not spi:
        tuch(f,(.5*l,0.,.17*l),(.02*l,.13*l*wind,.24*l),(.1*l,0.,.9*m),(0.,.08*l*wind,0.),'Segeltuch',4)
        return
    # The spinnaker balloons ahead of the forestay.
    rows = []
    for j in range(6):
        t = j/5.
        w = .33*l*(1.-.9*t**2.2)
        rows.append([(.42*l+.32*l*sin(pi*(.12+.72*t))*cos(1.35*u)-.28*l*t*t,wind*(.1*l+w*sin(1.35*u)),.3*l+(.86*m-.3*l)*t) for u in (-1.,-.6,-.2,.2,.6,1.)])
    for j,(low,up) in enumerate(zip(rows,rows[1:])):
        for i in range(5):
            f.face([low[i],low[i+1],up[i+1],up[i]],spi[0] if (i in (1,3)) != (j > 2) else spi[1])


def opti(f, l, segel, wind=1.):
    """A child in an Optimist dinghy below its sprit sail."""
    prism(f,[(-.5*l,-.2*l),(.4*l,-.17*l),(.5*l,0.),(.4*l,.17*l),(-.5*l,.2*l)],-.02*l,.15*l,'Weiß','Eiche')
    f.tube((.28*l,0.,.1*l),(.28*l,0.,.98*l),.016*l,'Eiche',n=5)
    f.face([(.27*l,0.,.27*l),(-.45*l,.17*wind*l,.26*l),(-.36*l,.24*wind*l,1.2*l),(.27*l,0.,.93*l)][::int(wind)],segel)
    f.tube((-.16*l,-.1*wind*l,.14*l),(-.17*l,-.12*wind*l,.36*l),.06*l,'Orange',.05*l,n=6)
    f.lump(-.17*l,-.12*wind*l,.42*l,.045*l,.045*l,.05*l,'Haut',n=6,bands=2)


def gaffel(f, l, segel='Lohe', masten=2, gesetzt=True):
    """A gaff-rigged ship of the coasting trade with tanned sails."""
    rumpf(f,l,.25*l,'Schwarz','Weiß',1.05)
    f.box(-.24*l,0.,.16*l,.16*l,.12*l,.09*l,'Eiche')
    f.box(.12*l,0.,.13*l,.2*l,.11*l,.04*l,'Grün')
    f.tube((.46*l,0.,.18*l),(.74*l,0.,.26*l),.012*l,'Eiche',.006*l,n=5)
    stand = ((.17,.92),(-.2,.8)) if masten == 2 else ((.08,1.),)
    for x,h in stand:
        f.tube((x*l,0.,.05*l),(x*l,0.,h*l),.014*l,'Eiche',.007*l,n=6)
        for s in (-1,1):
            f.tube((x*l,0.,.72*h*l),((x-.03)*l,s*.12*l,.14*l),.003*l,'Schwarz',n=3)
        foot, reach = .25*l, .33*l if masten == 2 else .5*l
        a, b, c, e = (x*l-.02*l,0.,foot),(x*l-reach,.05*l,foot+.02*l),(x*l-.78*reach,.07*l,.8*h*l),(x*l-.02*l,0.,.63*h*l)
        f.tube(a,b,.01*l,'Eiche',n=4)
        if not gesetzt:
            f.tube((a[0],0.,foot+.03*l),(b[0],b[1],foot+.045*l),.025*l,segel,n=5)
            continue
        f.tube(e,c,.008*l,'Eiche',n=4)
        g = [[tuple((p[k]+(q[k]-p[k])*u)+(.05*l*sin(pi*u)*sin(pi*(.2+.7*t)) if k == 1 else 0.) for k in range(3)) for u in (0.,.33,.67,1.)]
             for t,p,q in [(t,[a[k]+(e[k]-a[k])*t for k in range(3)],[b[k]+(c[k]-b[k])*t for k in range(3)]) for t in (0.,.3,.65,1.)]]
        for low,up in zip(g,g[1:]):
            for i in range(3):
                f.face([low[i],low[i+1],up[i+1],up[i]],segel)
        tuch(f,e,(c[0],c[1],c[2]+.01*l),(x*l,0.,.97*h*l),(0.,.02*l,0.),segel,2)
    x, h = stand[0]
    f.tube((x*l,0.,.95*h*l),(.73*l,0.,.26*l),.003*l,'Schwarz',n=3)
    if gesetzt:
        tuch(f,(.72*l,0.,.27*l),(.24*l,.07*l,.24*l),(x*l+.02*l,0.,.86*h*l),(0.,.05*l,0.),'Segeltuch',3)
        tuch(f,(.52*l,0.,.21*l),(.2*l,.05*l,.23*l),(x*l+.01*l,0.,.7*h*l),(0.,.04*l,0.),segel,3)


def bark(f, l, brass=.55):
    """The sail training ship Gorch Fock: white barque with a golden bow, full sail set."""
    last = None
    for u,b,h in ((-.4,.5,.074),(-.37,.8,.068),(-.2,1.,.058),(.05,1.,.056),(.2,.9,.062),(.31,.6,.073),(.38,.22,.084),(.415,.01,.09)):
        rails = [(b*q,z*l) for q,z in ((.8,-.01),(.9,.006),(1.,.03),(1.02,h-.012),(1.02,h),(.94,h))]
        flanks = [[((u if j > 1 else u*.96)*l,s*w*.066*l,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j,tone in enumerate(('Unterwasser','Weiß','Weiß','Gold' if u > .33 or u < -.3 else 'Weiß','Eiche')):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],'Eiche')
        else:
            f.face(flanks[0]+flanks[1][::-1],'Weiß')
        last = flanks
    for x,w,h in ((-.3,.12,.022),(-.1,.1,.02),(.15,.09,.02)):
        f.box(x*l,0.,(.06+h*.5)*l,w*l,.06*l,h*l,'Weiß')
        f.box(x*l,0.,(.06+h)*l,w*l+.02*l,.07*l,.004*l,'Eiche')
    f.tube((.37*l,0.,.085*l),(.55*l,0.,.125*l),.008*l,'Weiß',.004*l,n=6)
    masts = ((.22,.5),(-.02,.51),(-.25,.44))
    for i,(x,h) in enumerate(masts):
        f.tube((x*l,0.,.04*l),(x*l,0.,h*l),.0085*l,'Ocker',.003*l,n=6)
        for s in (-1,1):
            f.tube((x*l,0.,.58*h*l),((x-.02)*l,s*.06*l,.064*l),.0016*l,'Schwarz',n=3)
        if i == 2:
            continue
        c, s = cos(brass), sin(brass)
        yards = [(.115,.155),(.2,.15),(.262,.138),(.33,.118),(.395,.094),(.455,.07)]
        def at(k, u, t=0.):
            z, w = yards[k]
            return [(x+.012)*l+(-s*u*w+.0)*l,c*u*w*l,z*l]
        for k in range(1,6):
            f.tube(at(k,-1.),at(k,1.),.0036*l,'Ocker',n=4)
        for k in range(5):
            rows = []
            for t in (0.,.33,.67,1.):
                row = []
                for u in (-.95,-.5,0.,.5,.95):
                    p, q = at(k,u), at(k+1,u)
                    belly = .03*l*sin(pi*(.15+.7*t))*(1.-.45*u*u)
                    row.append((p[0]+(q[0]-p[0])*t+c*belly,p[1]+(q[1]-p[1])*t+s*belly,p[2]+(q[2]-p[2])*(.04+.9*t)))
                rows.append(row)
            for low,up in zip(rows,rows[1:]):
                for j in range(4):
                    f.face([low[j],low[j+1],up[j+1],up[j]],'Segeltuch')
    # Spanker, staysails and jibs.
    x, h = masts[2]
    f.tube((x*l,0.,.11*l),((x-.17)*l,.03*l,.115*l),.004*l,'Ocker',n=4)
    f.tube((x*l,0.,.27*l),((x-.12)*l,.03*l,.33*l),.003*l,'Ocker',n=4)
    tuch(f,((x-.01)*l,0.,.12*l),((x-.165)*l,.03*l,.125*l),((x-.01)*l,0.,.27*l),(0.,.02*l,0.),'Segeltuch',3)
    tuch(f,((x-.01)*l,0.,.27*l),((x-.165)*l,.03*l,.125*l),((x-.12)*l,.03*l,.33*l),(0.,.01*l,0.),'Segeltuch',3)
    tuch(f,((x-.01)*l,0.,.28*l),((x-.115)*l,.03*l,.335*l),((x-.005)*l,0.,.42*l),(0.,.01*l,0.),'Segeltuch',3)
    for (a,p),(b,q) in zip(masts,masts[1:]):
        for low,up in ((.1,.52),(.2,.75)):
            tuch(f,((a-.03)*l,0.,low*l),((b+.03)*l,.03*l,(low+.01)*l),((b+.012)*l,0.,up*q*l),(0.,.02*l,0.),'Segeltuch',3)
    for a,b,z in ((.55,.3,.44),(.5,.28,.36),(.45,.27,.29),(.41,.26,.22)):
        tuch(f,(a*l,0.,(.08+.08*(a-.35))*l+.012*l),((b-.02)*l,.035*l,.1*l),((masts[0][0]+.012)*l,0.,z*l),(0.,.022*l,0.),'Segeltuch',3)
        f.tube((a*l,0.,.1*l),(masts[0][0]*l,0.,(z+.02)*l),.0013*l,'Schwarz',n=3)
    f.tube((masts[2][0]*l,0.,.43*l),(-.4*l,0.,.08*l),.0013*l,'Schwarz',n=3)


def foerdeschiff(f, l, band='Blau'):
    """A harbour ferry with an open sun deck."""
    rumpf(f,l,.24*l,'Weiß',band,.9)
    f.box(-.04*l,0.,.15*l,.7*l,.19*l,.1*l,'Weiß')
    f.box(-.04*l,0.,.205*l,.74*l,.21*l,.012*l,band)
    for s in (-1,1):
        g = f.child(-.04*l,s*.095*l,0.,90.+90.*s)
        for i in range(12):
            panel(g,(i/11-.5)*.64*l,-.004*l,.155*l,.042*l,.05*l,fenster[(3,5,4)[i%3]])
        f.box(-.12*l,s*.1*l,.25*l,.56*l,.005*l,.005*l,'Edelstahl')
    f.box(.2*l,0.,.25*l,.13*l,.15*l,.08*l,'Weiß')
    panel(f.child(.267*l,0.,0.,90.),0.,-.003*l,.262*l,.13*l,.04*l,'Glas')
    f.tube((-.1*l,0.,.21*l),(-.115*l,0.,.33*l),.035*l,band,.032*l,n=9)
    f.tube((.17*l,0.,.29*l),(.16*l,0.,.42*l),.006*l,'Weiß',n=4)
    f.lump(.16*l,0.,.42*l,.01*l,.01*l,.01*l,'Weißlicht',n=5,bands=2)


def fregatte(f, l):
    """A grey navy ship with a pyramid mast and a gun on the bow."""
    last = None
    for u,b,h in ((-.5,.86,.05),(-.3,1.,.052),(.1,1.,.056),(.3,.72,.066),(.43,.32,.078),(.51,.01,.09)):
        flanks = [[((u-(.03 if j < 1 and u > .2 else 0.))*l,s*w*b*.066*l,z*l) for j,(w,z) in enumerate(((.8,-.01),(.94,.012),(1.,h)))] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j in range(2):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,'Marinegrau')
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],'Marinegrau dunkel')
        else:
            f.face(flanks[0]+flanks[1][::-1],'Marinegrau')
        last = flanks
    for x,w,b,z,h in ((-.22,.2,.1,.05,.05),(.02,.3,.11,.05,.035),(.12,.12,.1,.085,.045),(-.06,.1,.07,.085,.03)):
        f.box(x*l,0.,(z+h*.5)*l,w*l,b*l,h*l,'Marinegrau')
    panel(f.child(.181*l,0.,0.,90.),0.,0.,.115*l,.08*l,.012*l,'Glas')
    lathe(f.child(.09*l,0.),[(.13*l,.034*l),(.21*l,.012*l),(.25*l,.006*l)],'Marinegrau',4)
    lathe(f.child(-.08*l,0.),[(.11*l,.03*l),(.16*l,.012*l)],'Marinegrau',4)
    f.lump(.09*l,0.,.185*l,.016*l,.016*l,.016*l,'Weiß',n=7)
    f.box(.31*l,0.,.085*l,.05*l,.04*l,.03*l,'Marinegrau dunkel')
    f.tube((.33*l,0.,.088*l),(.4*l,0.,.1*l),.004*l,'Marinegrau dunkel',n=4)
    f.lump(.09*l,0.,.252*l,.006*l,.006*l,.006*l,'Rotlicht',n=4,bands=2)


def uboot(f, l):
    """A submarine beside the pier: a dark round back, the sail and its fins."""
    f.lump(0.,0.,-.01*l,.5*l,.055*l,.05*l,'Schwarz',n=10,bands=8)
    f.box(.1*l,0.,.06*l,.13*l,.032*l,.09*l,'Schwarz')
    f.box(.12*l,0.,.085*l,.03*l,.1*l,.006*l,'Schwarz')
    f.tube((.11*l,0.,.1*l),(.11*l,0.,.15*l),.004*l,'Marinegrau',n=4)
    f.box(-.46*l,0.,.02*l,.05*l,.008*l,.07*l,'Schwarz')


def ruderachter(f, l, rng):
    """A rowing eight with its cox."""
    f.lump(0.,0.,.012*l,.5*l,.022*l,.022*l,'Gelb',n=8,bands=7)
    for i in range(9):
        x = (.27-.068*i)*l
        if i:
            s = 1 if i%2 else -1
            f.tube((x,0.,.05*l),(x-.02*l,s*.2*l,.012*l),.004*l,'Weiß',n=3)
            f.box(x-.024*l,s*.215*l,.012*l,.014*l,.045*l,.004*l,'Rot')
        f.tube((x,0.,.02*l),(x+.012*l,0.,.075*l),.016*l,'Weiß' if i else 'Rot',n=5)
        f.lump(x+.014*l,0.,.092*l,.012*l,.012*l,.014*l,rng.choice(('Haut','Haar blond','Haar')),n=5,bands=2)


def paddler(f, l, rng):
    """A kayak, or a rider standing on his board."""
    f.lump(0.,0.,.01,.5*l,.075*l,.05*l,rng.choice(('Orange','Rot','Gelb','Türkis')),n=8,bands=5)
    f.tube((0.,0.,.03*l),(.02*l,0.,.26*l),.055*l,rng.choice(('Weiß','Blau','Rot')),n=6)
    f.lump(.02*l,0.,.31*l,.04*l,.04*l,.05*l,'Haut',n=6,bands=2)
    f.tube((.06*l,-.36*l,.1*l),(.06*l,.36*l,.27*l),.009*l,'Schwarz',n=4)
    for s in (-1,1):
        f.box(.06*l,s*.35*l,(.185+.082*s)*l,.02*l,.1*l,.05*l,'Gelb')


def tonne(f, h, farbe):
    """A lateral buoy of the fairway."""
    lathe(f,[(-.1*h,.24*h),(.08*h,.24*h),(.14*h,.12*h),(.8*h,.05*h)],farbe,8)
    f.lump(0.,0.,.9*h,.08*h,.08*h,.09*h,'Rotlicht' if farbe == 'Rot' else 'Grünlicht',n=6)


# --- The Oslo ferry --------------------------------------------------------------------------

stern, laenge = (7.6,-2.6), 16.              # she lies with her stern to the Hörn, bow down the fjord


def faehre(f, l, rng):
    """The Oslo ferry, bow towards +x: flush white sides, lifeboats in their recess, tiers of cabins and the open stern gate."""
    b = .08*l
    last = None
    for u,q,h in ((-.5,.9,.08),(-.485,.98,.08),(-.43,1.,.08),(.2,1.,.08),(.29,.94,.081),(.36,.8,.084),(.42,.56,.089),(.465,.28,.095),(.5,.02,.101)):
        rails = ((.84,-.014),(.92,0.),(.945,.006),(.985,.034),(.988,.039),(1.,h))
        lean = max(0.,u-.24)*.36
        flanks = [[((u-lean*(1.-max(0.,z)/h))*l,s*q*w*b,z*l) for w,z in rails] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j,tone in enumerate(('Unterwasser','Unterwasser','Nachtblau','Hellblau','Weiß')):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],'Gründach' if u > .3 else 'Weiß')
        else:
            f.face(flanks[0][:4]+flanks[1][:4][::-1],'Nachtblau')
            f.face(flanks[0][3:]+flanks[1][3:][::-1],'Weiß')
        last = flanks
    def deck(a, e, w, z0, z1, mat, nose=.03, heel=.01):
        prism(f,[(a*l,-.8*w),((a+heel)*l,-w),((e-nose)*l,-w),(e*l,-.5*w),(e*l,.5*w),((e-nose)*l,w),((a+heel)*l,w),(a*l,.8*w)],z0*l,z1*l,mat)
    step = .0131
    top = .1+6*step
    for k,(a,e) in enumerate(((-.484,.352),(-.484,.35),(-.482,.345),(-.475,.338),(-.462,.328),(-.446,.316),(-.41,.275))):
        z, h = (.1+step*(k-1),step) if k else (.08,.02)
        w = b*(.76 if k == 0 else .9 if k == 6 else 1.)
        deck(a,e,w,z,z+h,'Weiß')
        # The rim stands a little above the deck. In one plane with it, the deck's edge would turn black.
        deck(a-.004,e+.003,b*1.012 if k < 6 else .92*b,z+h-.0026,z+h+.0004,'Nachtblau' if k == 6 else 'Weiß')
        n = round((e-a-.05)*l/.27)
        for s in (-1,1):
            g = f.child((a+e-.02)*.5*l,s*w,0.,90.+90.*s)
            for i in range(n):
                x = ((i+.5)/n-.5)*(e-a-.05)*l
                if k == 0:
                    panel(g,x,-.006,(z+.42*h)*l,.2,.15,fenster[(5,4,3)[i%3]])
                elif k == 5 and s*x < -.12*l:
                    panel(g,x,-.006,(z+.45*h)*l,.25,.13,'Glas' if i%3 else fenster[5])
                else:
                    panel(g,x,-.006,(z+.45*h)*l,.15,.115,fenster[(5,3,0,4,2,3,1,4,5,0,3)[(i*7+3*k+i//9)%11]])
        g = f.child(e*l,0.,0.,90.)
        for i in range(5):
            panel(g,(i-2)*w*.19,-.006,(z+.45*h)*l,w*.16,.12,fenster[(1,3,0,4,2)[(i+k)%5]])
        g = f.child(a*l,0.,0.,-90.)
        for i in range(7 if k else 0):
            panel(g,(i-3)*w*.215,-.006,(z+.45*h)*l,w*.185,.13,fenster[(5,3,4,5,3,5,4)[(i+2*k)%7]])
        f.box((a+.004)*l,0.,(z+h+.004)*l,.012,1.5*w,.012,'Edelstahl')
    # Windows in the hull, the glazed stairwells that rise through the decks and the lifeboats.
    for s in (-1,1):
        g = f.child(0.,s*b*1.002,0.,90.+90.*s)
        for z in (.05,.064):
            for i in range(38):
                panel(g,-s*(-.4+.0168*i)*l,-.005,z*l,.11,.09,fenster[(0,1,3,2,0,4,1)[(i*3+int(1000*z))%7]])
        for u,m in ((.075,.05),(-.31,.036)):
            mid, tall = (.1+2.5*step)*l, 4.8*step*l
            panel(g,-s*u*l,-.022,mid,m*l,tall,fenster[5])
            for i in range(5):
                g.box(-s*u*l+(i/4-.5)*m*l,-.026,mid,.02,.02,tall,'Weiß')
            for i in range(1,5):
                g.box(-s*u*l,-.026,(.1+step*i)*l,m*l,.02,.02,'Weiß')
        for i in range(8):
            x = -s*(-.28+.062*i+(.03 if i > 3 else 0.))*l
            g.lump(x,.05,.0915*l,.025*l,.0095*l,.0075*l,'Orange',n=8,bands=4)
            g.box(x,.05,.0878*l,.046*l,.018*l,.0045*l,'Weiß')
            for e in (-.02,.02):
                g.beam((x+e*l,.02,.081*l),(x+e*l,.02,.0985*l),.03,.06,'Weiß')
    # Bridge with its wings, sun deck, pool, dome and funnel.
    f.box(.292*l,0.,(top-.5*step)*l,.034*l,2.22*b,.85*step*l,'Weiß')
    panel(f.child(.3096*l,0.,0.,90.),0.,-.004,(top-.42*step)*l,2.16*b,.42*step*l,'Glas')
    f.box(.292*l,0.,(top+.002)*l,.04*l,2.28*b,.0035*l,'Weiß')
    deck(-.39,.262,.84*b,top,top+.0016,'Steg')
    for s in (-1,1):
        f.box(-.06*l,s*.87*b,(top+.006)*l,.64*l,.02,.012*l,'Glasdach')
        for i in range(30):
            f.lump((-.37+.0215*i)*l,s*.87*b,(top+.0135)*l,.022,.022,.022,'Laterne',n=4,bands=2)
    f.box(-.33*l,0.,(top+.002)*l,.09*l,.95*b,.006*l,'Weiß')
    f.box(-.33*l,0.,(top+.003)*l,.07*l,.7*b,.006*l,'Türkis')
    f.box(-.03*l,0.,(top+.008)*l,.13*l,1.1*b,.016*l,'Weiß')
    f.child(0.,0.,0.,90.).prism([(-.55*b,(top+.016)*l),(.55*b,(top+.016)*l),(0.,(top+.033)*l)],.01*l,.07*l,'Glasdach')
    f.box(.19*l,0.,(top+.008)*l,.11*l,1.2*b,.016*l,'Weiß')
    for i in range(26):                     # deck chairs and travellers by the pool
        x, y = rng.uniform(-.39,-.27)*l, rng.choice((-1,1))*rng.uniform(.52,.76)*b
        if i%2:
            f.box(x,y,(top+.004)*l,.14,.05,.03,rng.choice(('Blau','Weiß','Gelb')))
        else:
            mensch(f.child(x,y,(top+.0016)*l,rng.uniform(0.,360.)),rng,.13)
    f.prism([(-.236*l,top*l),(-.112*l,top*l),(-.136*l,(top+.068)*l),(-.228*l,(top+.076)*l)],-.3*b,.6*b,'Nachtblau')
    for z,h,tone in ((.03,.006,'Weiß'),(.039,.0045,'Hellblau')):
        f.prism([((-.2345+.09*z)*l,(top+z)*l),((-.1115-.35*z)*l,(top+z)*l),((-.1115-.35*(z+h))*l,(top+z+h)*l),((-.2345+.09*(z+h))*l,(top+z+h)*l)],-.307*b,.614*b,tone)
    f.prism([(-.23*l,(top+.0745)*l),(-.137*l,(top+.0665)*l),(-.1385*l,(top+.073)*l),(-.2295*l,(top+.081)*l)],-.26*b,.52*b,'Schwarz')
    for x in (-.215,-.195,-.172):
        f.tube((x*l,0.,(top+.066)*l),((x-.004)*l,0.,(top+.09)*l),.006*l,'Schwarz',n=7)
    f.tube((.225*l,0.,(top+.014)*l),(.216*l,0.,(top+.075)*l),.007*l,'Weiß',.003*l,n=6)
    for z,w in ((.04,.05),(.056,.034)):
        f.box(.22*l,0.,(top+z)*l,.008*l,w*l,.004*l,'Weiß')
    f.lump(.216*l,0.,(top+.077)*l,.004*l,.004*l,.004*l,'Weißlicht',n=5,bands=2)
    for x,s,r in ((.17,-.5,.011),(.17,.5,.011),(-.09,-.45,.009),(-.09,.45,.009)):
        f.lump(x*l,s*b,(top+.018+r)*l,r*l,r*l,r*l,'Weiß',n=9,bands=5)
    # The gate at the stern is open over the link span.
    g = f.child(-.5*l,0.,0.,-90.)
    panel(g,0.,-.01,.029*l,1.1*b,.036*l,'Schwarz')
    panel(g,0.,-.016,.041*l,1.*b,.01*l,fenster[5])
    for s in (-1,1):
        g.box(s*.62*b,-.02,.031*l,.08*b,.05,.044*l,'Hellblau')
    schrift(g,'OSLO',0.,-.018,.0555*l,.019*l,'Nachtblau')
    flagge(f.child(-.462*l,0.,.1524*l,-162.),.066*l,.062*l,norwegen,.15,22,16)
    for u,y,z,w,v in ((-.3,2.6,.05,26.,-.2),(.02,2.6,.05,26.,.06),(.3,2.4,.05,20.,.27)):
        f.light('Bordwand',(u*l,y*b,z*l),w,.3,'ffe9cc',(v*l,b,.11*l))
    f.light('Schornstein',(-.17*l,1.1*b,(top+.02)*l),5.,.1,'ffe9cc',(-.17*l,.3*b,(top+.045)*l))
    for s in (-1,1):                        # mooring lines
        f.tube((-.49*l,s*.8*b,.07*l),(-.55*l,s*1.25*b,.03*l),.012,'Sand',n=4)
    f.tube((.44*l,-.3*b,.088*l),(.4*l,-1.2*b,.028*l),.012,'Sand',n=4)
    f.tube((.465*l,0.,.095*l),(.465*l,0.,.125*l),.003*l,'Weiß',n=5)
    f.lump(.465*l,0.,.126*l,.003*l,.003*l,.003*l,'Weißlicht',n=5,bands=2)


def norwegenkai(rng):
    """The ferry terminal with its gangway, the link span and lanes of lorries behind the stern gate."""
    kai = Frame('Norwegenkai',*stern,quay,115.)
    f = kai.child(1.9,-4.6,0.,180.)         # faces the ship
    f.box(0.,0.,.55,8.2,2.1,1.1,'Putz weiß')
    f.box(0.,0.,1.14,8.5,2.4,.08,'Zink')
    f.box(.9,.1,1.4,5.2,1.6,.5,'Putz weiß')
    f.box(.9,.1,1.69,5.5,1.9,.06,'Zink')
    for i in range(6):
        f.box(-3.3+.5*i,rng.uniform(-.4,.4),1.24,.3,.4,.14,rng.choice(('Zink','Beton','Glasdach')))
    for a,m,t in ((0.,2.1,8.2),(-90.,8.2,2.1),(90.,8.2,2.1)):
        e, k = f.child(0.,0.,0.,a).child(0.,-m*.5), round(t/.27)
        for z,h in ((.29,.4),(.84,.28)):
            panel(e,0.,-.006,z,t-.12,h+.04,'Zink')
            for i in range(k):
                panel(e,((i+.5)/k-.5)*(t-.14),-.012,z,(t-.14)/k-.035,h,fenster[rng.choice((0,1,2,3,5,5,2,0))])
    for i in range(18):
        panel(f,.9+(i-8.5)*.28,-.71,1.42,.24,.26,fenster[(5,2,0,3,1,5)[i%6]])
    # The gangway reaches across the quay to the ship.
    g = kai.child(3.4,-2.5)
    g.box(0.,0.,1.36,.36,2.2,.36,'Glasdach')
    for s in (-1,1):
        for z in (1.17,1.55):
            g.box(s*.19,0.,z,.03,2.2,.05,'Weiß')
    for y in (-.8,.3):
        g.tube((0.,y,0.),(0.,y,1.17),.05,'Weiß',n=6)
    for x,tuch,m in ((-1.6,norwegen,16),(-.9,deutsch,3)):
        flagge(kai.child(x,-3.2,0.,-162.),1.5,.55,tuch,.2,22 if m == 16 else 8,m)
    # Link span up to the open stern gate, with a lorry rolling on board.
    q = kai.child(name='Norwegenkai • Rampe')
    q.box(-.85,0.,.02,1.75,1.9,.08,'Asphalt')
    for s in (-1,1):
        q.box(-.45,s*1.04,.16,.14,.14,.52,'Gelb')
    lastzug(q.child(-1.15,.3,.07),1.3,'Rot','Weiß')
    # Behind the terminal: taxis and coaches, a row of trees and parked trailers.
    v = kai.child(name='Norwegenkai • Vorfahrt')
    v.box(1.6,-6.55,.01,7.4,1.,.05,'Asphalt')
    v.box(2.2,-8.85,.01,5.8,1.7,.05,'Asphalt')
    for i in range(5):
        auto(v.child(-1.7+.66*i,-6.32,.035),.52,'Putz creme')
    for x,farbe in ((2.3,'Weiß'),(4.1,'Hellblau')):
        bus(v.child(x,-6.35,.035),1.5,farbe)
    auto(v.child(.2,-6.8,.035,180.),.52,'Rot')
    auto(v.child(3.1,-6.8,.035,180.),.52,'Zink',True)
    for i in range(9):
        lastzug(v.child(-.35+.63*i,-8.85,.035,90.),1.5,('Weiß','Rot','Hellblau','Weiß','Orange','Grün','Zink','Blau','Gelb')[i],(None,None,'Weiß',None,'Rot',None,None,'Weiß',None)[i])
    for i in range(7):
        baum(v.child(-1.7+1.1*i,-7.5),'Linde',rng.uniform(.95,1.15),rng.uniform(.42,.5),rng,6)
    leute('Norwegenkai • Reisende',[(*world(kai,rng.uniform(-1.8,5.),rng.uniform(-6.,-5.75)),quay+.02,rng.choice((1,2,2,3))) for _ in range(11)],rng,.23)
    a = Frame('Norwegenkai • Vorstau',11.3,-8.6,quay)
    a.box(0.,0.,.01,9.4,5.4,.05,'Asphalt')
    for i in range(8):
        a.box(-3.9+1.02*i,-.2,.04,.035,4.6,.012,'Weiß')
    for i in range(7):
        for j in range(3):
            if rng.random() < .84:
                x, y = -3.4+1.02*i, -1.7+1.55*j+rng.uniform(-.1,.1)
                if i in (1,2,4):
                    lastzug(a.child(x,y,.035,90.),1.35,rng.choice(('Weiß','Blau','Orange','Hellblau','Rot','Zink','Grün')),rng.choice(('Weiß','Rot','Blau','Gelb')))
                else:
                    for s in (-.24,.24):
                        for e in (-.36,.36):
                            auto(a.child(x+s,y+e,.035,90.),.5,rng.choice(('Weiß','Zink','Rot','Blau','Nachtblau','Schwarz','Gelb')),rng.random() < .3)
    for x,y in ((-4.9,-1.6),(-4.9,1.6),(4.9,-1.6),(4.9,1.6)):
        a.tube((x,y,0.),(x,y,1.5),.025,'Zink',n=5)
        a.box(x*.97,y,1.5,.3,.12,.05,'Weißlicht')
        a.light('Vorstau',(x*.94,y,1.45),7.,.2,'ffe2b8',(x*.4,y,0.))
    leute('Norwegenkai • Leute',[(*world(kai,x,-2.6+rng.uniform(-.5,.5)),quay,rng.choice((1,2,3))) for x in (-1.6,-.8,.2,1.1,2.2,4.4)],rng,.22)


# --- The great gantry ------------------------------------------------------------------------

kran = 5.7, 19.8


def goliath(f, w, h):
    """The 900 tonne portal crane of the shipyard: a stiff leg on the right, a hinged one on the left."""
    g = .1*h                                # depth of the girder
    f.box(0.,0.,h-g*.5,w+1.1,.4,g,'Kranblau')
    f.box(0.,0.,h-g-.02,w+1.14,.48,.05,'Kranblau dunkel')
    f.box(0.,0.,h+.02,w+1.14,.48,.05,'Kranblau dunkel')
    n = round((w+1.)/.42)
    for i in range(n+1):
        f.box((i/n-.5)*(w+1.05),0.,h-g*.5,.03,.425,g,'Kranblau dunkel')
    for s in (-1,1):
        f.tube((-w*.5-.55,s*.23,h+.17),(w*.5+.55,s*.23,h+.17),.01,'Weiß',n=3)
        for i in range(2*n+1):
            f.tube(((i/n*.5-.5)*(w+1.1),s*.23,h+.04),((i/n*.5-.5)*(w+1.1),s*.23,h+.17),.007,'Weiß',n=3)
        # Stiff leg, hinged leg and their bogies.
        f.beam((w*.5,s*1.02,.24),(w*.5-.08,s*.16,h-g),.46,.3,'Kranblau')
        f.tube((-w*.5,s*1.02,.2),(-w*.5+.06,s*.05,h-g),.1,'Kranblau',.12,n=8)
        for x in (-w*.5,w*.5):
            f.box(x,s*1.02,.16,.3,.52,.16,'Kranblau dunkel')
            for e in (-.17,0.,.17):
                f.tube((x-.1,s*1.02+e,.07),(x+.1,s*1.02+e,.07),.07,'Eisen',n=8)
    f.box(w*.5-.03,0.,.36*h,.34,1.28,.2,'Kranblau')
    f.box(w*.5,0.,.17,.24,2.1,.14,'Kranblau dunkel')
    f.box(-w*.5,0.,.17,.18,2.1,.12,'Kranblau dunkel')
    f.tube((-w*.5+.02,-.6,.42*h),(-w*.5+.02,.6,.42*h),.06,'Kranblau',n=6)
    for i in range(7):                      # stairs up the stiff leg
        a, b = (.05+.115*i)*h, (.05+.115*(i+1))*h
        s, y = 1 if i%2 else -1, 1.-.92*a/h
        f.tube((w*.5+.27,s*.3-y*.45,a),(w*.5+.26,-s*.3-y*.45,b),.018,'Weiß',n=3)
    f.box(.17*w,0.,h+.18,1.05,.52,.24,'Weiß')
    f.box(.17*w,0.,h+.32,.7,.4,.06,'Rot')
    f.box(-.16*w,0.,h-g-.12,.8,.5,.16,'Weiß')
    f.box(.36*w,-.1,h-g-.2,.34,.34,.28,'Weiß')
    panel(f,.36*w,-.275,h-g-.19,.28,.13,'Fenster 5')
    # The deckhouse of the new ship hangs in the hooks.
    for x in (-.7,.7):
        for e in (-.2,.2):
            f.tube((x*1.1+e,0.,h-g),(x+.4*e,0.,.7*h),.009,'Eisen',n=3)
            f.tube((x+e,0.,.69*h),(x*.86+1.2*e,0.,.6*h),.008,'Eisen',n=3)
    f.box(0.,0.,.695*h,1.9,.12,.09,'Gelb')
    f.box(0.,0.,.54*h,1.7,1.9,.12*h,'Marinegrau')
    f.box(0.,.2,.62*h,1.2,1.1,.05*h,'Marinegrau')
    for i in range(6):
        panel(f,(i-2.5)*.26,-.955,.545*h,.14,.13,'Schwarz')
    for x in (-w*.5-.52,w*.5+.52):
        f.lump(x,0.,h+.12,.05,.05,.06,'Rotlicht',n=6)
    for i in range(6):
        f.lump((i/5-.5)*w*.9,-.24,h-g-.06,.04,.04,.035,'Weißlicht',n=5,bands=2)
    for x in (-.32*w,.32*w):
        f.light('Portalkran',(x,-2.2,h-2.2),15.,.2,'dfe9ff',(x,0.,h-.3))


# --- The footbridge --------------------------------------------------------------------------

steg_d = -6.2


def rollbruecke(rng):
    """The footbridge across the Hörn: two fixed approaches and the narrow truss that rolls back for boats.

    The folding bridge that made this crossing famous was lifted out in November 2026.
    """
    f = Frame('Hörnbrücke',0.,steg_d,quay+.14)
    a, b, w = -2.5, 1.75, .74
    def gelaender(p, q, n, tone='Weiß'):
        """Rails on both sides of a span from p to q, both (x, z), n posts apart."""
        l = hypot(q[0]-p[0],q[1]-p[1])
        u, v = (q[0]-p[0])/l, (q[1]-p[1])/l
        def at(t, up):
            return p[0]+(q[0]-p[0])*t-v*up, p[1]+(q[1]-p[1])*t+u*up
        for s in (-1,1):
            y = s*w*.5
            for i in range(n+1):
                (x,z), (c,e) = at(i/n,-.03), at(i/n,.22)
                f.tube((x,y,z),(c,y,e),.011,tone,n=4)
            for up,r in ((.22,.016),(.15,.005),(.09,.005)):
                (x,z), (c,e) = at(0.,up), at(1.,up)
                f.tube((x,y,z),(c,y,e),r,'Edelstahl' if up < .2 else 'Eiche',n=4)
    def deck(p, q):
        """Oak planks on a steel frame."""
        l = hypot(q[0]-p[0],q[1]-p[1])
        u, v = (q[0]-p[0])/l, (q[1]-p[1])/l
        f.beam((p[0]+v*.045,0.,p[1]-u*.045),(q[0]+v*.045,0.,q[1]-u*.045),.05,w*.96,'Weiß')
        n = max(3,round(l/.1))
        for i in range(n):
            s, t = (i+.08)/n*l, (i+.92)/n*l
            f.beam((p[0]+u*s,0.,p[1]+v*s),(p[0]+u*t,0.,p[1]+v*t),.03,w,'Eiche')
    for p,q in (((-6.9,0.),(a,0.)),((b,0.),(6.1,0.))):
        deck(p,q)
        gelaender(p,q,12)
        for s in (-1,1):
            f.box((p[0]+q[0])*.5,s*.27,-.1,q[0]-p[0],.07,.1,'Zink')
    for x in (-4.75,a-.05,b+.05,3.95):
        for s in (-1,1):
            f.tube((x,s*.28,sea-quay-.7),(x,s*.28,-.17),.075,'Beton',n=9)
        f.box(x,0.,-.18,.2,.86,.08,'Beton')
    # The truss rests on both approaches. Its drive and the rails it rolls back on are on the east side.
    p, q, lift, high, half = a-.5, b+.5, .07, .4, .25
    f.box((p+q)*.5,0.,lift-.02,q-p,2*half,.05,'Zink')
    n = round((q-p)/.1)
    for i in range(n):
        f.box(p+(q-p)*(i+.5)/n,0.,lift+.02,.086,2*half-.05,.02,'Eiche')
    n = 14
    for o in (-half,half):
        for z,r in ((lift-.02,.03),(lift+high,.026)):
            f.tube((p,o,z),(q,o,z),r,'Weiß',n=6)
        for i in range(n+1):
            x = p+(q-p)*i/n
            f.tube((x,o,lift),(x,o,lift+high),.014,'Weiß',n=4)
            if i < n:
                u, v = (0.,high) if i%2 else (high,0.)
                f.tube((x,o,lift+u),(x+(q-p)/n,o,lift+v),.01,'Weiß',n=4)
        f.box(b+2.1,o*1.04,.012,3.9,.03,.024,'Edelstahl')
        for x in (b+.12,b+.42):
            f.tube((x,o*1.04-.03,.04),(x,o*1.04+.03,.04),.04,'Schwarz',n=9)
    f.box(b+.95,.52,.14,.42,.26,.34,'Weiß')
    f.box(b+.95,.52,.325,.46,.3,.03,'Zink')
    # Barriers stand open beside both ends.
    for x,o in ((a-.62,-1.),(b+.62,1.)):
        f.box(x+.1*o,-.42,.13,.05,.05,.26,'Rot')
        for i in range(6):
            f.box(x+.1*o,-.42,.3+.1*i,.03,.03,.1,'Rot' if i%2 else 'Weiß')
        f.lump(x+.1*o,-.42,.92,.03,.03,.03,'Rotlicht',n=6)
    for x in (a+.22,b-.2):
        for y in (-1.,-.7,.7,1.):
            f.tube((x,y,-1.1),(x,y,.05),.06,'Holz',n=7)
            f.tube((x,y,.05),(x,y,.1),.066,'Weiß',n=7)
    for x in (-5.9,-4.3,3.2,4.9):
        f.lump(x,-.39,.24,.03,.03,.03,'Laterne',n=6)
        f.light('Hörnbrücke',(x,-.1,.5),1.6,.1,'ffd29a')
    for i in range(36):                     # small lights along both railings and the truss
        x = -6.2+.33*i
        span = p < x < q
        for s in (-1,1):
            f.lump(x,s*(half if span else .5*w),lift+high+.035 if span else .24,.022,.022,.022,'Laterne',n=5,bands=2)
    f.light('Hörnbrücke',(.5*(a+b),-1.5,.5),9.,.2,'ffe2b8',(.5*(a+b),0.,.2))
    f.light('Hörnbrücke',(b+1.8,-1.2,.9),4.,.15,'ffd9a0',(b+1.8,0.,.1))
    spots = [(a-1.4,-.12,2),(a-2.3,.1,2),(a+.7,.02,2),(a+1.9,-.03,1),(b-.9,.03,2),(b+1.9,-.12,2),(b+2.8,.1,2),(b+3.6,-.1,1)]
    leute('Hörnbrücke • Leute',[(x,steg_d+y*.9,quay+.16,k) for x,y,k in spots],rng,.24)


# --- Town hall and old town ------------------------------------------------------------------

def rathaus(f):
    """The town hall of 1911 with its tower after the Venetian campanile."""
    w, h = .92, 6.5
    f.box(0.,1.3,.85,3.9,2.1,1.7,'Sandstein')
    f.box(0.,1.3,1.72,4.,2.2,.07,'Gesims')
    a, ridge = 2., [(-1.1,1.3,2.65),(1.1,1.3,2.65)]
    low = [(-a,.2,1.75),(a,.2,1.75),(a,2.4,1.75),(-a,2.4,1.75)]
    for quad in ([low[0],low[1],ridge[1],ridge[0]],[low[2],low[3],ridge[0],ridge[1]],[low[1],low[2],ridge[1]],[low[3],low[0],ridge[0]]):
        f.face(quad,'Ziegel')
    for x in (-1.5,1.5):                    # gabled wings
        f.box(x,.2,.95,.72,.2,1.9,'Sandstein')
        f.prism([(x-.4,1.9),(x+.4,1.9),(x,2.5)],.08,.5,'Sandstein')
    for x in (-1.72,-1.5,-1.28,-.98,-.72,.72,.98,1.28,1.5,1.72):
        y = .09 if 1.2 < abs(x) < 1.8 else .24
        for j,(z,q) in enumerate(((.3,.24),(.72,.27),(1.16,.24),(1.52,.15))):
            panel(f,x,y-.012,z,.13,q,fenster[(0,3,4,2,5,1,3)[(j*3+int(9*x))%7]])
    # The shaft: pilaster strips, slits, clock, balcony, belfry and copper spire.
    f.box(0.,0.,.9,w+.12,w+.12,1.8,'Sandstein dunkel')
    f.box(0.,0.,2.45,w,w,3.24,'Sandstein')
    for a in (0.,90.,-90.):
        e = f.child(0.,0.,0.,a).child(0.,-w*.5-.06)
        for x in (-.46,-.155,.155,.46):
            e.box(x,-.012,.92,.09,.05,1.72,'Sandstein')
        e.box(0.,-.02,1.8,w+.22,.07,.07,'Gesims')
        e.box(0.,-.02,.07,w+.2,.08,.14,'Granit')
        for x in (-.307,0.,.307):
            for j,z in enumerate((.56,.96,1.36)):
                if x or j or a:
                    panel(e,x,-.008,z,.13,.24,'Gesims')
                    panel(e,x,-.014,z,.085,.19,fenster[(3,0,4,2,5)[(int(9*x)+2*j+int(a)//90)%5]])
        if not a:
            e.box(0.,-.05,.3,.3,.1,.6,'Gesims')
            panel(e,0.,-.105,.24,.18,.42,'Tür')
            e.tube((0.,-.1,.45),(0.,-.112,.45),.09,'Fenster 5',n=12)
    for a in (0.,90.,180.,-90.):
        e = f.child(0.,0.,0.,a).child(0.,-w*.5)
        for x in (-.4,-.14,.14,.4):
            e.box(x,-.015,2.75,.085,.04,2.2,'Gesims')
        for x in (-.27,0.,.27):
            for j in range(4 if x else 3):
                panel(e,x,-.006,1.95+.27*j,.055,.14,'Schiefer')
            e.tube((x,-.004,3.8),(x,-.012,3.8),.07,'Schiefer',n=8)
        c = e.child(0.,-.03,3.36)
        c.tube((0.,.03,0.),(0.,0.,0.),.245,'Weiß',n=20)
        c.tube((0.,.03,0.),(0.,.012,0.),.275,'Gold',n=20)
        for i in range(12):
            q = pi*i/6
            c.beam((.17*cos(q),-.006,.17*sin(q)),(.215*cos(q),-.006,.215*sin(q)),.018,.008,'Schwarz')
        for q,r,k in ((.35*pi,.19,.022),(.93*pi,.13,.028)):
            c.beam((0.,-.012,0.),(r*cos(q),-.012,r*sin(q)),k,.008,'Schwarz')
        e = f.child(0.,0.,0.,a).child(0.,-w*.5-.15)
        e.box(0.,0.,4.28,w+.32,.03,.03,'Gesims')
        for i in range(9):
            e.box((i/8-.5)*(w+.28),0.,4.19,.035,.03,.17,'Gesims')
        e = f.child(0.,0.,0.,a).child(0.,-.33)
        for x in (-.2,0.,.2):
            panel(e,x,-.008,4.52,.1,.36,'Fenster 4')
            e.tube((x,-.008,4.7),(x,0.,4.7),.05,'Fenster 4',n=10)
        e.box(0.,-.02,4.9,.7,.05,.05,'Gesims')
    for z,q,t,mat in ((3.98,w+.2,.1,'Gesims'),(4.07,w+.34,.07,'Sandstein'),(4.5,.66,.92,'Sandstein'),(4.99,.8,.07,'Gesims')):
        f.box(0.,0.,z,q,q,t,mat)
    lathe(f,[(5.02,.54),(5.3,.42),(5.98,.13),(6.02,.13)],'Kupfer',4)
    lathe(f,[(6.02,.09),(6.2,.09),(6.22,.13),(h-.12,.015)],'Kupfer',8)
    f.lump(0.,0.,h-.07,.05,.05,.05,'Gold',n=8)
    for x in (-.75,.75):
        f.light('Rathausturm',(x,-1.3,2.1),13.,.2,'ffcf98',(.35*x,0.,3.8))


def oper(f):
    """The brick opera house with its tall front and copper roof."""
    f.box(0.,1.3,.75,2.1,2.6,1.5,'Klinker')
    f.box(0.,.9,1.75,1.5,1.4,.6,'Klinker')
    f.prism([(-1.1,1.5),(1.1,1.5),(.55,1.95),(-.55,1.95)],-.02,2.6,'Kupfer')
    f.prism([(-.8,2.),(.8,2.),(0.,2.6)],.16,1.58,'Kupfer')
    f.box(0.,-.06,.8,1.5,.16,1.6,'Sandstein')
    for x in (-.5,-.17,.17,.5):
        panel(f,x,-.15,.95,.2,.6,'Fenster 5')
        f.tube((x,-.14,1.25),(x,-.157,1.25),.1,'Fenster 5',n=12)
        panel(f,x,-.15,.3,.18,.36,'Fenster 3')


# --- Streets ---------------------------------------------------------------------------------

def strasse(points, w, rng, *, lift=0., rad=False, verkehr=0, step=.8, name='Straßen', ab=0., bis=1.):
    """Asphalt between two pavements on the lie of the land, with centre marks and traffic keeping to the right."""
    line = curve(points,step)
    ribbon(Frame('Service lane'),line,-w*.5-.34,w*.5+.34,(boden,.02+.6*lift),'Platten')
    ribbon(Frame('Road bed'),line,-w*.5,w*.5,(boden,.035+lift),'Asphalt')
    if rad:
        ribbon(Frame('Towpath'),line,w*.5+.36,w*.5+.62,(boden,.025),'Radweg')
    m, v = Frame(name+' • Markierung'), Frame(name+' • Verkehr')
    for i,p in enumerate(line):
        if i%2 == 0:
            m.child(*p[:2],boden(*p[:2])+.045+lift,degrees(p[2])).box(0.,0.,0.,.36,.035,.01,'Weiß')
    busy = []
    for _ in range(6*verkehr):
        i, side = int(rng.uniform(ab,bis)*(len(line)-1)), rng.choice((-1,1))
        if len(busy) == verkehr or any(s == side and abs(i-j) < 2.2/step for j,s in busy):
            continue
        busy.append((i,side))
        x, d = beside(line[i],side*w*.25)
        g = v.child(x,d,boden(x,d)+.035+lift,degrees(line[i][2])+(0. if side > 0 else 180.))
        if len(busy) % 6 == 1:
            bus(g,1.3,rng.choice(('Weiß','Weiß','Gelb')))
        else:
            auto(g,.52,rng.choice(('Weiß','Zink','Rot','Blau','Nachtblau','Schwarz','Gelb','Hellblau')),rng.random() < .2)
    if rad:
        for _ in range(verkehr//2):
            i = int(rng.uniform(ab,bis)*(len(line)-1))
            radler(v.child(*beside(line[i],w*.5+.49),quay+.03,degrees(line[i][2])+rng.choice((0.,180.))),rng)
    return line


def rasen(loop, lift=.05):
    """A lawn over an outline, with a granite kerb."""
    Frame('Continuous park').face([(x,d,quay+lift) for x,d in loop],'Rasen')
    k = Frame('Worn stone')
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        k.face([(a,b,quay),(c,e,quay),(c,e,quay+lift+.004),(a,b,quay+lift+.004)],'Granit')


def oval(x, d, w, l, turn=0., n=22, wob=.05):
    c, s = cos(radians(turn)), sin(radians(turn))
    out = []
    for i in range(n):
        a = 2*pi*i/n
        r = 1.+wob*sin(3*a+x)
        u, v = .5*w*r*cos(a), .5*l*r*sin(a)
        out.append((x+u*c-v*s,d+u*s+v*c))
    return out


def allee(name, points, step, rng, family='Linde', h=1.2, r=.58, *, count=6, z=None):
    """A row of trees along a line."""
    f = Frame(name)
    for p in curve(points,step):
        x, d = p[0]+rng.uniform(-.1,.1), p[1]+rng.uniform(-.1,.1)
        q = rng.uniform(.88,1.12)
        baum(f.child(x,d,quay if z is None else z(x,d)),family,h*q,r*q,rng,count)


# --- The station and the quarter around it ----------------------------------------------------

def halle(f, w, l, h, joche):
    """A glazed train shed, open towards the viewer."""
    n = 12
    def at(t, y, k=1.):
        return -w*.5*k*cos(pi*t),y,h*.42+(h*.58)*k*sin(pi*t)
    for j in range(joche):
        a, b = l*j/joche, l*(j+1)/joche
        for i in range(n):
            f.face([at(i/n,a),at((i+1)/n,a),at((i+1)/n,b),at(i/n,b)],'Glasdach' if 1 < i < 10 else 'Zink')
            f.beam(at(i/n,a,1.01),at((i+1)/n,a,1.01),.05,.05,'Eisen')
        for i in (2,4,6,8,10):
            f.tube(at(i/n,a,1.01),at(i/n,b,1.01),.018,'Eisen',n=4)
        for s in (-1,1):
            f.box(s*w*.5,(a+b)*.5,h*.21,.09,b-a,h*.42,'Klinker hell')
            f.box(s*(w*.5+.03),a,h*.24,.14,.13+.01*s,h*.48,'Sandstein')
    for i in range(n):                      # the fan of glass over the platforms
        p, q = at(i/n,.02,.97), at((i+1)/n,.02,.97)
        f.face([(p[0],.02,h*.62),(q[0],.02,h*.62),(q[0],.02,max(q[2],h*.62)),(p[0],.02,max(p[2],h*.62))],'Glasdach')
        if 1 < i < 11:
            f.tube((p[0],0.,h*.62),(p[0],0.,max(p[2],h*.62)),.012,'Weiß',n=3)
    f.box(0.,0.,h*.62,w*.96,.05,.05,'Weiß')


def zug(f, wagen, farbe='Rot', l=1.75):
    """A train whose driving car faces negative depth."""
    for i in range(wagen):
        g = f.child(0.,i*(l+.05))
        g.box(0.,l*.5,.24,.36,l,.34,farbe)
        g.box(0.,l*.5,.42,.3,l*.98,.05,'Zink')
        for s in (-1,1):
            e = g.child(s*.183,l*.5,0.,90.*s)
            panel(e,0.,-.002,.29,l*.94,.12,'Fenster 4')
            e.box(0.,0.,.135,l*.98,.01,.04,'Weiß' if farbe != 'Weiß' else 'Rot')
        if i == 0:
            panel(g,0.,-.004,.29,.28,.13,'Glas')
            for s in (-1,1):
                g.lump(s*.12,-.01,.14,.025,.015,.02,'Weißlicht',n=5,bands=2)


def bahnhof(rng):
    """Main station: tracks from the south, four glazed sheds and the brick head building."""
    f = Frame('Hauptbahnhof',-14.9,-22.,quay,-2.)
    Frame('Gravel').face([(*world(f,x,d),quay+.014) for x,d in ((-4.3,-44.),(3.9,-44.),(3.9,1.),(-4.3,1.))],'Schotter')
    for x in (-2.55,-.85,.85,2.55):
        halle(f.child(x,0.),1.68,9.,1.75,8)
        f.box(x,-6.,.09,.62,14.,.13,'Platten')
        for s in (-1,1):
            f.box(x+s*.28,-6.,.158,.04,14.,.02,'Weiß')
        for j in range(3):
            y = -1.7-2.9*j
            f.box(x,y,.66,.56,2.3,.04,'Zink')
            for e in (-.8,.8):
                f.tube((x,y+e,.1),(x,y+e,.66),.025,'Eisen',n=5)
        f.lump(x,-12.6,.75,.05,.05,.05,'Laterne',n=6)
        f.tube((x,-12.6,.1),(x,-12.6,.72),.018,'Eisen',n=4)
        f.light('Bahnsteig',(x,-5.6,.6),4.,.2,'ffdcae')
    for i in range(5):
        x = -3.4+1.7*i
        for s in (-1,1):
            f.box(x+s*.12,-17.5,.055,.025,53.,.03,'Eisen')
        for j in range(66):
            f.box(x,-43.6+.52*j,.035,.44,.12,.02,'Beton')
    for j in range(6):                      # overhead line
        y = -4.6-5.*j
        for s in (-1,1):
            f.tube((s*4.05,y,0.),(s*4.05,y,1.15),.028,'Zink',n=5)
        f.box(0.,y,1.13,8.1,.04,.05,'Zink')
        for i in range(5):
            f.tube((-3.4+1.7*i,y,1.12),(-3.4+1.7*i,y,.92),.012,'Eisen',n=3)
    for i in range(5):
        f.tube((-3.4+1.7*i,-44.,.9),(-3.4+1.7*i,0.,.9),.006,'Eisen',n=3)
    for i in range(4):                      # sidings between the platform tracks
        x = -2.55+1.7*i
        for s in (-1,1):
            f.box(x+s*.12,-29.5,.055,.025,28.,.03,'Eisen')
        for j in range(54):
            f.box(x,-43.4+.52*j,.035,.44,.12,.02,'Beton')
        f.box(x,-15.4,.14,.36,.1,.16,'Rot')
        f.tube((x+.36,-16.4,0.),(x+.36,-16.4,.8),.02,'Zink',n=4)
        f.box(x+.36,-16.42,.8,.1,.05,.2,'Schwarz')
        f.lump(x+.36,-16.46,.85,.025,.02,.025,'Rotlicht' if i%2 else 'Grünlicht',n=5,bands=2)
    for x,y,u in ((-1.7,-19.6,-.85),(3.4,-19.8,2.55),(0.,-23.,-.85),(1.7,-22.4,2.55)):   # points
        line = curve([(x,y-1.3),(x,y),(u,y+3.),(u,y+4.3)],.13)
        for px,py,a in line[::3]:
            f.child(px,py,.038,degrees(a)).box(0.,0.,0.,.12,.44,.022,'Beton')
        for r in (-.12,.12):
            for p,q in zip(line[::4],line[4::4]):
                f.beam((*beside(p,r),.058),(*beside(q,r),.058),.025,.03,'Eisen')
    zug(f.child(-2.55,-27.),5,'Rot')
    zug(f.child(.85,-24.4),4,'Blau')
    zug(f.child(-1.7,-4.4),4)
    zug(f.child(1.7,-9.6),6,'Weiß')
    zug(f.child(3.4,-7.4),5)
    zug(f.child(-3.4,-17.),4)
    zug(f.child(0.,-14.2),7,'Weiß')
    b = Frame('Hauptbahnhof • Böschung')
    for i in range(26):                     # bushes and young trees between the tracks and Kaistraße
        d = -46.+1.*i
        x = -10.98-.016*(-22.-d)
        if i%2:
            baum(b.child(x-.04,d,quay),'Buche',rng.uniform(.8,1.05),rng.uniform(.34,.42),rng,5)
        busch(b.child(x,d+.45,quay),rng.uniform(.13,.19),rng,rng.choice((None,None,0,1,3)))
    leute('Hauptbahnhof • Leute',[(*world(f,x+rng.uniform(-.15,.15),-rng.uniform(.6,12.)),quay+.155,rng.choice((1,2,3))) for x in (-2.55,-.85,.85,2.55) for _ in range(6)],rng,.22)
    g = Frame('Hauptbahnhof • Empfang',-14.55,-12.2,quay,-2.)
    haus(g.child(0.,.9),7.2,2.1,3,'Gelbklinker','Ziegel braun',rng,h=.46,takt=.42,form='walm',glas=(.2,.28))
    for x in (-3.3,3.3):
        haus(g.child(x,.7),1.5,2.4,4,'Gelbklinker','Kupfer',rng,h=.46,takt=.42,form='walm',glas=(.2,.28))


def zeile(name, x, d, turn, plan, rng, *, l=1.5, h=.36):
    """A row of houses. plan holds (width, storeys, wall, roof, form)."""
    f = Frame(name,x,d,quay,turn)
    u = -.5*sum(p[0] for p in plan)
    for w,n,wand,dach,form in plan:
        haus(f.child(u+w*.5,rng.uniform(-.03,.03)),w-.02,l,n,wand,dach,rng,h=h,form=form)
        u += w


reihen = (((1.6,4,'Klinker','Ziegel','sattel'),(1.9,5,'Putz weiß','Ziegel braun','walm'),(1.5,4,'Putz creme','Ziegel','sattel')),
          ((1.8,5,'Klinker dunkel','Schiefer','walm'),(1.5,4,'Putz grau','Ziegel braun','sattel'),(1.7,4,'Klinker hell','Ziegel','sattel')),
          ((2.2,4,'Putz weiß','Kies','flach'),(1.6,5,'Klinker','Ziegel braun','sattel'),(1.8,4,'Putz rosa','Ziegel','walm')),
          ((1.6,4,'Putz creme','Ziegel braun','sattel'),(1.7,4,'Klinker hell','Ziegel','walm'),(1.6,5,'Putz blau','Schiefer','sattel')))


def bahnhofsviertel(rng):
    """The blocks between the station and the old town, and the offices on Bollhörnkai."""
    for i,(x,d,turn,plan,l) in enumerate(((-13.1,-5.6,-9.,0,1.6),(-19.,-4.9,-7.,1,1.7),(-13.,-2.2,-9.,2,1.6),(-18.8,-1.2,-7.,3,1.6),(-12.8,1.6,-10.,1,1.7),(-18.8,2.8,-8.,2,1.7),
                                          (-21.6,-15.,84.,3,1.6),(-21.6,-22.,84.,0,1.6),(-21.6,-29.,84.,1,1.6),(-24.,-9.,-7.,0,1.6),(-24.4,-3.8,-7.,2,1.6),(-24.6,1.2,-7.,1,1.6))):
        zeile('Bahnhofsviertel %d'%i,x,d,turn,reihen[plan],rng,l=l)
    modern(Frame('Bollhörnkai',-11.2,-8.6,quay,-6.),1.9,1.8,5,rng,'Putz weiß')
    f = Frame('Höfe')
    strasse([(-19.7,-36.),(-19.55,-20.),(-19.4,-8.6)],1.3,rng,lift=.006,name='Sophienblatt')
    for i in range(7):                      # coaches and taxis on Sophienblatt
        bus(f.child(-19.85,-13.4-2.6*i,quay+.045,88.),1.5,('Weiß','Gelb','Weiß','Hellblau')[i%4])
        auto(f.child(-19.2,-12.4-2.6*i,quay+.045,90.),.52,('Gelb','Weiß','Zink','Rot')[i%4])
    for i in range(6):
        baum(f.child(-20.6,-12.-3.4*i,quay),'Linde',1.2,.55,rng,5)
    for i in range(5):
        baum(f.child(-10.95,-13.4-2.1*i,quay),'Buche',.95,.42,rng,5)
    for x,d in ((-15.8,-3.9),(-12.6,-4.),(-14.5,-.3),(-17.,.8),(-11.4,-.4),(-20.8,-3.2),(-21.6,.8)):
        baum(f.child(x,d,quay),'Linde',1.1,.5,rng,5)


# --- The Gaarden side: Kai-City and Germaniahafen ----------------------------------------------

def modern(f, w, l, n, rng, wand='Putz weiß', dach='Kies', h=.38, band=True):
    """An office block with ribbons of glass, or one with single windows, balconies and a roof garden."""
    top = n*h
    f.box(0.,0.,top*.5,w,l,top,wand)
    f.box(0.,0.,top+.02,w-.12,l-.12,.06,'Gründach' if not band else dach)
    for s in (-1,1):
        f.box(s*(w*.5-.03),0.,top+.056,.06,l,.11,wand)
        f.box(0.,s*(l*.5-.03),top+.056,w-.12,.06,.11,wand)
    f.box(.12*w,.05*l,top+.18,.4*w,.42*l,.28,'Glas' if band else wand)
    f.box(.12*w,.05*l,top+.34,.46*w,.48*l,.04,'Zink')
    for _ in range(3):
        f.box(rng.uniform(-.4,-.18)*w,rng.uniform(-.36,.36)*l,top+.11,.22,.18,.14,'Zink')
    for a,m,t in ((0.,l,w),(90.,w,l),(-90.,w,l)):
        e = f.child(0.,0.,0.,a).child(0.,-m*.5)
        k = max(2,round(t/.34))
        for j in range(n):
            z = (j+.52)*h
            if band and j:
                panel(e,0.,-.006,z,t-.14,.2,'Glas')
            for i in range(k):
                x = ((i+.5)/k-.5)*(t-.14)
                if not j:
                    panel(e,x,-.008,.46*h,.8*(t-.14)/k,.74*h,fenster[rng.choice((3,5,4,1))])
                elif rng.random() < (.72 if band else 1.):
                    if not band:
                        panel(e,x,-.008,z,.19,.27,'Rahmen')
                    panel(e,x,-.012,z,(t-.14)/k-.05 if band else .15,.2 if band else .23,scheibe(rng))
                if j and not band and i%3 == 1:
                    e.box(x,-.09,z-.13,.3,.18,.03,'Beton')
                    e.box(x,-.175,z-.05,.3,.01,.13,'Glasdach')
            if band:
                e.box(0.,-.02,(j+1)*h-.06,t,.04,.06,wand)


def kaicity(rng):
    """Offices, brick flats and Halle 400 between Hörn and Werftstraße."""
    f = Frame('Kai-City')
    for x,d,w,l,n,wand,band in ((9.2,-24.,2.6,4.4,5,'Putz weiß',True),(13.2,-23.8,2.5,4.2,4,'Klinker hell',False),(17.6,-23.8,2.6,4.2,5,'Putz grau',True),
                                (9.2,-32.6,2.6,4.8,4,'Klinker dunkel',False),(13.3,-32.8,2.5,4.4,5,'Putz weiß',True)):
        modern(f.child(x,d,quay,6.),w,l,n,rng,wand,band=band)
    g = Frame('Halle 400',18.,-32.6,quay,6.)
    for x in (-1.45,1.45):
        g.box(x,0.,.75,2.8,6.6,1.5,'Klinker')
        g.prism([(x-1.5,1.5),(x+1.5,1.5),(x+.9,2.15),(x-.9,2.15)],-3.35,6.7,'Schiefer')
        g.box(x,0.,2.17,1.1,6.,.08,'Glasdach')
        g.prism([(x-1.2,1.5),(x+1.2,1.5),(x+.8,2.08),(x-.8,2.08)],-3.4,.1,'Klinker')
        for i in (-1,0,1):
            panel(g,x+.75*i,-3.31,.72,.5,1.02,'Sandstein')
            panel(g,x+.75*i,-3.32,.72,.4,.9,'Fenster 4')
            for e in (-.1,0.,.1):
                g.box(x+.75*i+e,-3.325,.72,.018,.01,.9,'Eisen')
            for e in (.42,.72,1.02):
                g.box(x+.75*i,-3.325,e,.4,.01,.018,'Eisen')
        for i in range(7):
            panel(g.child(x-1.4,(i-3)*.86,0.,-90.),0.,-.008,.78,.42,.8,'Fenster 4')
    for loop in (((7.6,-27.3),(10.6,-27.3),(10.6,-26.6),(7.6,-26.6)),((11.9,-27.2),(15.2,-27.2),(15.2,-26.4),(11.9,-26.4)),
                 ((7.5,-37.4),(10.6,-37.4),(10.6,-35.4),(7.5,-35.4)),((11.9,-37.4),(15.4,-37.4),(15.4,-35.4),(11.9,-35.4)),((11.9,-30.3),(15.2,-30.3),(15.2,-29.3),(11.9,-29.3))):
        rasen(loop)
    t = Frame('Kai-City • Bäume')
    for x,d in ((7.9,-27.),(9.3,-26.9),(10.4,-27.),(12.3,-26.8),(13.7,-26.9),(15.,-26.7),(8.,-36.6),(9.5,-36.2),(12.4,-36.6),(14.6,-36.1),(12.4,-29.8),(14.6,-29.8),(20.6,-27.),(18.4,-27.2),(16.,-20.4),(19.,-20.6)):
        baum(t.child(x,d,quay),'Buche',rng.uniform(1.,1.35),rng.uniform(.5,.64),rng,6)
    allee('Germaniahafen • Linden',[(6.55,-33.),(6.55,-20.)],2.1,rng)
    for i in range(6):
        laterne(Frame('Kai-City • Laternen',6.15,-33.4+2.75*i,quay),.8,3.)
    v = Frame('Kai-City • Parkplätze')
    for i in range(12):
        auto(v.child(8.1+.52*i if i < 5 else 12.3+.52*(i-5),-30.7 if i < 5 else -30.9,quay+.01,90.),.52,rng.choice(('Weiß','Zink','Rot','Blau','Schwarz','Gelb')))
    c = Frame('Kai-City • Café')
    for i in range(12):
        schirm(c.child(7.05+.62*(i%2)+rng.uniform(-.06,.06),-25.9+.86*(i//2)-(6.6 if i > 5 else 0.),quay+.01),rng,('Weiß','Rot','Gelb','Weiß','Türkis','Orange')[i%6])
    leute('Kai-City • Leute',[(rng.uniform(6.1,7.3),rng.uniform(-34.,-19.4),quay+.01,rng.choice((1,2,2,3))) for _ in range(16)],rng,.25)


def germaniahafen(rng):
    """Traditional ships in the basin opposite the station."""
    f = Frame('Germaniahafen')
    for x,d,yaw,l,segel in ((8.3,-13.75,176.,3.4,'Lohe'),(12.1,-13.8,182.,3.1,'Segeltuch'),(9.6,-17.45,4.,2.8,'Lohe'),(13.2,-17.3,-3.,2.9,'Grün')):
        gaffel(f.child(x,d,sea+.02,yaw),l,segel,2,False)
    for i in range(7):
        x = 6.6+1.35*i
        f.lump(x,-12.35,quay+.62,.04,.04,.04,'Laterne',n=6)
        f.tube((x,-12.35,quay),(x,-12.35,quay+.6),.016,'Eisen',n=4)
        if i%3 == 0:
            f.light('Germaniahafen',(x,-12.5,quay+.6),2.4,.12,'ffc98a')
    leute('Germaniahafen • Leute',[(rng.uniform(6.4,15.),-12.2+rng.uniform(-.2,.3),quay+.01,rng.choice((1,2,2))) for _ in range(9)],rng,.24)


# --- The Hörn and its park -------------------------------------------------------------------

def hoern(rng):
    """Boats of the inner basin: pontoons, the museum steamer, rowers and paddlers."""
    f = Frame('Hörn • Stege')
    for d in (-32.6,-29.2,-25.8):
        f.box(3.3,d,sea+.16,4.6,.34,.12,'Steg')
        for i in range(5):
            f.tube((1.2+1.05*i,d+.2,sea-.5),(1.2+1.05*i,d+.2,sea+.62),.045,'Holz',n=6)
            for s in (-1,1):
                if rng.random() < .85:
                    yacht(f.child(1.5+.95*i,d+s*.92,sea+.02,90.*s),1.25*rng.uniform(.85,1.1),rng.choice(('Blau','Rot','Nachtblau','Grün','Türkis')),segel=False)
    dampfer(Frame('Museumsschiff',-5.45,-18.6,sea+.03,90.),6.2)
    b = Frame('Hörn • Boote')
    ruderachter(b.child(-1.6,-25.6,sea+.03,72.),3.,rng)
    for x,d,yaw in ((-3.4,-30.4,40.),(-2.6,-31.6,55.),(-.6,-33.6,10.),(-4.1,-12.2,80.),(.6,-19.6,120.)):
        paddler(b.child(x,d,sea+.02,yaw),.85,rng)
    yacht(b.child(1.05,-9.4,sea+.02,72.),1.7,'Rot',segel=False)
    foerdeschiff(b.child(3.9,-20.6,sea+.03,98.),2.6,'Türkis')


def dampfer(f, l):
    """The buoy tender Bussard of 1905: black hull, tall ochre funnel, derrick on the foremast."""
    rumpf(f,l,.21*l,'Schwarz','Schwarz',.78)
    f.box(-.02*l,0.,.13*l,.34*l,.15*l,.07*l,'Eiche')
    f.box(-.02*l,0.,.168*l,.37*l,.17*l,.008*l,'Weiß')
    f.box(.11*l,0.,.2*l,.08*l,.11*l,.06*l,'Eiche')
    f.box(.11*l,0.,.233*l,.1*l,.13*l,.007*l,'Weiß')
    for s in (-1,1):
        g = f.child(-.02*l,s*.075*l,0.,90.+90.*s)
        for i in range(8):
            panel(g,(i/7-.5)*.3*l,-.005,.135*l,.022*l,.03*l,fenster[(3,5,4,2)[i%4]])
        f.box(-.1*l,s*.1*l,.19*l,.12*l,.028*l,.022*l,'Weiß')
    panel(f.child(.151*l,0.,0.,90.),0.,-.004,.207*l,.09*l,.026*l,'Fenster 5')
    panel(f.child(.069*l,0.,0.,-90.),0.,-.004,.207*l,.09*l,.026*l,'Fenster 5')
    f.tube((-.06*l,0.,.16*l),(-.068*l,0.,.38*l),.03*l,'Ocker',.028*l,n=12)
    f.tube((-.0675*l,0.,.365*l),(-.069*l,0.,.4*l),.0295*l,'Schwarz',.029*l,n=12)
    for x,h in ((.26,.52),(-.26,.46)):
        f.tube((x*l,0.,.1*l),((x-.01)*l,0.,h*l),.009*l,'Ocker',.005*l,n=6)
        for s in (-1,1):
            f.tube(((x-.008)*l,0.,.9*h*l),((x-.03)*l,s*.085*l,.12*l),.002*l,'Schwarz',n=3)
    f.tube((.255*l,0.,.13*l),(.41*l,0.,.33*l),.006*l,'Ocker',n=5)
    f.tube((.25*l,0.,.49*l),(.41*l,0.,.33*l),.002*l,'Schwarz',n=3)
    f.tube((.25*l,0.,.49*l),(-.27*l,0.,.44*l),.002*l,'Schwarz',n=3)
    for i in range(14):                     # bunting from mast to mast
        t = (i+.5)/14
        x, z = (.25-.52*t)*l, (.49-.05*t-.03*sin(pi*t))*l
        f.face([(x-.012*l,0.,z),(x+.012*l,0.,z),(x,.01,z-.028*l)],('Rot','Gelb','Blau','Weiß')[i%4])
    f.light('Museumsschiff',(-.02*l,-.2*l,.26*l),2.6,.12,'ffc98a')


ende = [(-6.6,-31.),(-6.45,-33.6),(-5.8,-35.2),(-4.5,-36.3),(-2.4,-36.9),(-.4,-37.),(1.6,-36.9),(3.7,-36.3),(5.,-35.2),(5.65,-33.6),(5.8,-31.)]


def hoernpark(rng):
    """Steps, lawns and paths around the inner end of the Hörn, the swimming hall and the street behind."""
    s = Frame('Worn stone')
    for i in range(3):                      # granite steps down to the water
        pts = [(-.4+(x+.4)*(.9-.03*i),-34.+(d+34.)*(.92-.13*i)) for x,d in ende[2:9]]
        z = quay-.09-.1*i
        s.face([(x,d,z) for x,d in pts]+[(x,d-.9,z) for x,d in reversed(pts)],'Granit')
        for a,b in zip(pts,pts[1:]):
            s.face([(*b,z-.1),(*a,z-.1),(*a,z),(*b,z)],'Granit')
    rund = curve([(-7.4,-31.6),(-7.1,-35.4),(-4.9,-37.7),(-.4,-38.4),(4.1,-37.7),(6.4,-35.4),(6.6,-34.2)],.5)
    ribbon(Frame('Towpath'),rund,-.4,.4,quay+.03,'Platten')
    for x,d,w,l,turn in ((-4.9,-41.4,5.2,4.4,12.),(4.4,-41.6,5.4,4.6,-10.),(-.3,-46.2,8.6,3.6,0.),(-7.4,-46.4,3.4,3.6,0.),(7.2,-47.,3.6,2.6,0.)):
        rasen(oval(x,d,w,l,turn))
    t = Frame('Hörnpark • Bäume')
    for x,d,h in ((-6.7,-41.6,1.5),(-4.9,-43.,1.6),(-3.,-42.,1.4),(3.2,-43.,1.5),(5.6,-42.4,1.6),(6.4,-40.6,1.4),(-8.2,-45.6,1.7),(1.4,-46.6,1.6),(-1.8,-46.9,1.7),(-3.4,-45.8,1.5),(7.8,-46.8,1.7),(-6.6,-47.2,1.6),(3.2,-46.2,1.5)):
        baum(t.child(x,d,quay+.03),'Buche' if x > 0 else 'Linde',h,.8*h/1.5,rng,8)
    b = Frame('Hörnpark')
    for i in range(7):
        x, d = -5.8+.72*i, -39.9+.3*sin(1.3*i)
        strandkorb(b.child(x-(1.2 if i > 3 else 0.),d,quay+.05,rng.uniform(-24.,24.)),.42,('Blau','Rot','Gelb','Türkis')[i%4])
    for i in range(6):
        bank(b.child(-3.6+1.35*i,-38.95,quay+.03,rng.uniform(-6.,6.)))
    for x,d,farben in ((-2.4,-45.1,(0,3)),(.5,-44.95,(1,2)),(-4.4,-40.1,(1,0)),(3.9,-40.2,(2,3))):   # flower beds
        for i in range(13):
            r = .12*sqrt(i)
            busch(b.child(x+1.5*r*cos(2.4*i),d+r*sin(2.4*i),quay+.04),rng.uniform(.1,.14),rng,farben[i%2])
    for x,d in ((-6.4,-38.2),(-2.6,-39.2),(1.9,-39.2),(5.8,-38.2)):
        laterne(Frame('Hörnpark • Laternen',x,d,quay),.85,5.)
    leute('Hörnpark • Leute',[(rng.uniform(-6.,6.),rng.uniform(-41.8,-37.6),quay+.05,rng.choice((1,2,3))) for _ in range(20)]
          +[(rng.uniform(-3.4,2.4),-36.35+rng.uniform(-.2,.1),quay-.08,2) for _ in range(6)],rng,.27)
    for x,d,a in ((-5.6,-37.2,-40.),(3.,-38.,12.),(5.7,-36.3,58.)):
        radler(b.child(x,d,quay+.035,a),rng)
    for x,d in ((-5.6,-40.6),(-3.6,-40.7),(-5.3,-42.6),(3.4,-41.),(4.8,-40.9),(4.2,-42.4),(-2.8,-46.),(-1.,-45.6),(.6,-45.8),(2.,-45.5),(-7.8,-46.6),(7.,-47.2)):
        g = b.child(x+rng.uniform(-.2,.2),d,quay+.052,rng.uniform(-30.,30.))
        g.box(0.,0.,.006,.56,.4,.012,rng.choice(('Rot','Hellblau','Gelb','Weiß','Türkis','Orange')))
        for k in range(rng.choice((1,2,2,3))):       # picnics on the lawns
            p, farbe = g.child(-.17+.17*k,rng.uniform(-.08,.08),.012,rng.uniform(-40.,40.)), rng.choice(('Weiß','Blau','Rot','Gelb','Grün','Rosa'))
            p.tube((0.,.03,0.),(0.,.04,.13),.042,farbe,.034,n=6)
            p.lump(0.,.035,.165,.028,.028,.034,'Haut',n=6,bands=3)
            p.lump(0.,.045,.182,.031,.031,.028,rng.choice(('Haar','Haar blond','Holz')),n=6,bands=3)
            for s in (-1,1):
                p.tube((s*.022,.01,.022),(s*.035,-.13,.018),.018,rng.choice(('Nachtblau','Haut','Putz creme')),n=4)
    # Hörnbad: a glazed hall below a sweeping roof, with an open-air pool.
    f = Frame('Hörnbad',13.6,-43.4,quay,4.)
    f.box(0.,0.,.5,7.6,3.2,1.,'Putz weiß')
    n = 12
    for i in range(n):
        (x,z), (u,v) = [((q/n-.5)*8.2,1.12+.34*sin(pi*q/n*1.15)) for q in (i,i+1)]
        f.face([(x,-1.9,z),(u,-1.9,v),(u,1.9,v),(x,1.9,z)],'Zink')
        f.face([(x,-1.9,z-.09),(u,-1.9,v-.09),(u,-1.9,v),(x,-1.9,z)],'Weiß')
    panel(f,0.,-1.606,.52,7.4,.96,'Zink')
    for i in range(30):
        for j,(z,h) in enumerate(((.27,.4),(.73,.4))):
            panel(f,(i-14.5)*.243,-1.612,z,.21,h,fenster[(5,1,0,3,0,2,5,1,0,3,4)[(i*3+5*j)%11]])
    f.box(-1.2,-3.1,.02,4.4,1.5,.05,'Platten')
    f.box(-1.2,-3.1,.05,3.8,1.,.02,'Türkis')
    for i in range(7):
        strandkorb(f.child(-3.8+.74*i,-4.2,.0,rng.uniform(-20.,20.)),.36,('Blau','Gelb','Rot')[i%3])


# --- Quays and streets -------------------------------------------------------------------------

def kaimauern():
    """Paved ground on both banks as far as the beaches, quay walls and their coping."""
    x0, x1, d0, d1 = hafen
    links = [(across(west,natur),natur)]+[(x,d) for d,x in reversed(west) if -31. < d < natur]
    rechts = [(5.8,d0),(x1,d0),(x1,d1),(5.8,d1)]+[(x,d) for d,x in ost if -12. < d < natur]+[(across(ost,natur),natur)]
    f, k = Frame('Kaimauern'), Frame('Quay coping')
    line = links+ende+rechts
    line = line[:1]+[q for p,q in zip(line,line[1:]) if hypot(q[0]-p[0],q[1]-p[1]) > .05]
    land = [((e-b)/hypot(c-a,e-b),(a-c)/hypot(c-a,e-b)) for (a,b),(c,e) in zip(line,line[1:])]   # to the right of the way around the fjord
    gehrung = []                            # the coping is mitred where two stretches meet
    for (p,q),(u,v) in zip(land[:1]+land,land+land[-1:]):
        r = .22/(1.+p*u+q*v)
        gehrung.append((r*(p+u),r*(q+v)))
    for (a,b),(c,e),(s,t),(p,q),(u,v) in zip(line,line[1:],land,gehrung,gehrung[1:]):
        n, s, t = hypot(c-a,e-b), .22*s, .22*t
        f.face([(a,b,sea-.7),(c,e,sea-.7),(c,e,quay),(a,b,quay)],'Kaimauer')
        k.face([(a,b,quay+.05),(c,e,quay+.05),(c+u,e+v,quay+.05),(a+p,b+q,quay+.05)],'Granit')
        k.face([(a,b,quay-.06),(c,e,quay-.06),(c,e,quay+.05),(a,b,quay+.05)],'Granit')
        k.face([(c+u,e+v,quay+.05),(c+u,e+v,quay-.02),(a+p,b+q,quay-.02),(a+p,b+q,quay+.05)],'Granit')
        if b < 14. and n > 1.2:             # fenders and ladders
            for i in range(int(n/1.1)):
                x, d = a+(c-a)*(i+.5)*1.1/n, b+(e-b)*(i+.5)*1.1/n
                f.box(x-.2*s,d-.2*t,quay-.2,.07,.07,.42,'Gummi' if i%4 else 'Gelb')
    g = Frame('Bank')
    g.face([(-44.,natur,quay),(-44.,-66.,quay),(-.4,-66.,quay),*[(x,d,quay) for x,d in reversed(links+ende[:6])]],'Pflaster')
    g.face([(-.4,-66.,quay),(44.,-66.,quay),(44.,natur,quay),*[(x,d,quay) for x,d in reversed(ende[5:]+rechts)]],'Pflaster')


werftstr = [(24.5,-50.),(22.4,-34.),(20.4,-22.),(17.9,-13.),(17.,-6.),(18.6,3.),(20.6,13.),(23.,24.),(25.2,35.)]
werft_x = [(d,x) for x,d in werftstr]


def an_der_werftstr(d, r):
    """A point r metres to the right of Werftstraße at a depth, and the heading of the street."""
    p = min(curve(werftstr,.4),key=lambda p: abs(p[1]-d))
    return (*beside(p,r),degrees(p[2]))


def strassen(rng):
    """Kaistraße in the west, Werftstraße in the east, the grid of Kai-City and Gablenzstraße in the south."""
    strasse([(-9.9,-46.),(-9.9,-30.),(-9.7,-10.),(-9.2,0.),(-8.95,4.7)],1.24,rng,rad=True,verkehr=18,name='Kaistraße',ab=.2,bis=.94)
    strasse(werftstr,1.2,rng,lift=.07,verkehr=16,name='Werftstraße',ab=.3,bis=.92)
    strasse([(11.2,-38.),(11.2,-28.4),(11.,-19.6)],.7,rng,lift=.004,verkehr=2,name='Hafenstraße')
    strasse([(7.4,-28.4),(12.,-28.4),(16.,-28.4)],.7,rng,lift=.008,verkehr=1,name='Am Germaniahafen')
    strasse([(-9.6,-49.4),(0.,-49.8),(12.,-49.6),(27.,-48.6)],1.3,rng,lift=.012,verkehr=9,name='Gablenzstraße')
    for x,d in ((-10.9,-38.),(-10.9,-31.),(-10.8,-24.),(-10.7,-17.),(-10.5,-10.),(-10.2,-3.),(12.,-36.5),(11.9,-26.),(15.6,-30.),*[an_der_werftstr(d,.8)[:2] for d in (-16.,-9.6,-3.2,3.2,9.6,16.)]):
        laterne(Frame('Straßenlaternen',x,d,boden(x,d)+.05),1.05,3.6)
    allee('Kaistraße • Linden',[(-7.95,-33.),(-7.95,-6.),(-7.5,2.),(-6.95,7.4)],1.75,rng,h=1.25,r=.62)
    allee('Gablenzstraße • Linden',[(-8.,-51.),(26.,-50.4)],2.3,rng,'Buche',h=1.4,r=.7)
    b = Frame('Werftstraße • Linden')
    for i in range(38):
        d, r = -18.+1.15*i, 1.22 if i%2 else -1.24
        if r > 0. or d < 9.:
            x, d, _ = an_der_werftstr(d,r)
            baum(b.child(x,d,boden(x,d)),'Linde',rng.uniform(1.,1.2),rng.uniform(.46,.56),rng,6)
    allee('Gablenzstraße • Vorgärten',[(-8.4,-57.2),(27.,-56.6)],1.5,rng,'Linde',h=1.,r=.62,count=5)
    rasen([(-9.,-60.),(30.,-59.4),(30.,-56.),(-9.,-56.6)])
    for i,(x,plan) in enumerate(((-5.,0),(.8,1),(6.6,3),(12.4,2),(18.2,0),(24.,1))):
        zeile('Gablenzstraße %d'%i,x,-54.4,1.,reihen[plan],rng,l=1.8)


def gaardener_seite(rng):
    """Brick tenements with shops along Werftstraße and a football pitch between them and the hill of Gaarden."""
    for i,(d,plan) in enumerate(((-15.6,1),(-10.,0),(-4.4,3),(1.2,2))):
        x, d, a = an_der_werftstr(d,2.35)
        zeile('Werftstraße %d'%i,x,d,a-180.,reihen[plan],rng,l=1.6)
    x, d, a = an_der_werftstr(7.4,3.05)
    f = Frame('Sportplatz',x,d,quay+.07,a-90.)
    rasen([world(f,u,v) for u,v in ((-1.75,-2.7),(1.75,-2.7),(1.75,2.7),(-1.75,2.7))],.07)
    for u,v,w,l in ((-1.35,0.,.035,4.4),(1.35,0.,.035,4.4),(0.,-2.2,2.735,.035),(0.,2.2,2.735,.035),(0.,0.,2.665,.035),
                    *[(0.,s*1.6,1.3,.03) for s in (-1,1)],*[(p*.65,s*1.9,.03,.56) for p in (-1,1) for s in (-1,1)]):
        f.box(u,v,.006,w,l,.012,'Weiß')
    for i in range(18):
        p, q = [(.42*cos(pi*k/9),.42*sin(pi*k/9),.008) for k in (i,i+1)]
        f.beam(p,q,.03,.01,'Weiß')
    for s in (-1,1):
        for u in (-.3,.3):
            f.tube((u,s*2.2,0.),(u,s*2.2,.26),.014,'Weiß',n=5)
        f.tube((-.3,s*2.2,.26),(.3,s*2.2,.26),.014,'Weiß',n=5)
        for v in (-1.7,1.7):
            f.tube((s*1.62,v,0.),(s*1.62,v,1.5),.02,'Zink',n=5)
            f.box(s*1.56,v,1.5,.05,.24,.1,'Weißlicht')
    f.light('Flutlicht',(-1.4,0.,1.6),16.,.3,'fff0d2',(.2,0.,0.))
    leute('Sportplatz • Spieler',[(*world(f,rng.uniform(-1.2,1.2),rng.uniform(-2.,2.)),quay+.07,1) for _ in range(15)],rng,.22)
    b = Frame('Sportplatz • Bäume')
    for u,v in ((-1.2,-3.1),(.2,-3.2),(1.5,-3.),(2.1,-1.6),(2.2,.2),(2.1,1.8),(1.2,3.1),(-.4,3.2),(-1.5,3.)):
        x, d = world(f,u,v)
        baum(b.child(x,d,boden(x,d)),'Buche',rng.uniform(1.,1.3),rng.uniform(.48,.6),rng,6)
    leute('Werftstraße • Leute',[(*an_der_werftstr(rng.uniform(-18.,12.),rng.choice((-.8,.8,.95)))[:2],quay+.06,rng.choice((1,1,2,2,3))) for _ in range(26)],rng,.24)


def promenade(rng):
    """Bahnhofskai and Bollhörnkai during the Kiel Week: tents, flags, lamps and strollers."""
    for i in range(9):
        d = -31.+4.4*i
        laterne(Frame('Kailaternen',across(west,d)-.55,d,quay),.8,5.)
    z, tones = Frame('Kieler Woche • Zelte'), ('Blau','Rot','Türkis','Orange','Gelb')
    for i in range(9):
        d = -3.9+1.22*i
        zelt(z.child(across(west,d)-.72,d,quay+.01,82.),.62,'Segeltuch' if i%3 else 'Weiß',tones[i%5])
        if i%2 == 0:
            z.light('Zelte',(across(west,d)-.3,d-.2,quay+.4),3.4,.12,'ffc27c')
    for i in range(12):
        d = -15.4+1.9*i
        flagge(z.child(across(west,d)-.32,d,quay,24.),1.35,.26,('Blau','Weiß')[i%2],.2,3,4,2.1)
    leute('Bahnhofskai • Leute',[(across(west,d)-rng.uniform(.5,1.1),d,quay+.01,rng.choice((1,2,2,3))) for d in [rng.uniform(-34.,-4.) for _ in range(26)]]
          +[(across(west,d)-rng.uniform(1.05,1.6),d,quay+.01,rng.choice((2,3,3))) for d in [rng.uniform(-4.4,6.8) for _ in range(20)]],rng,.24)


# --- The shipyard ----------------------------------------------------------------------------

def werkhalle(f, w, l, h, wand, streifen, tore=1, saege=False):
    """A shipyard hall with tall gates, light bands and a ribbed roof."""
    f.box(0.,0.,h*.5,w,l,h,wand)
    f.box(0.,0.,h*.9,w+.03,l+.03,h*.12,streifen)
    n = max(2,round(l/(.9 if saege else 1.1)))
    if saege:
        g = f.child(0.,0.,0.,90.)
        for i in range(n):
            y = (i/n-.5)*l
            g.prism([(y,h),(y+l/n,h),(y+.12,h+.42)],-w*.5,w,'Zink')
            f.face([(-w*.48,y+.008,h+.05),(w*.48,y+.008,h+.05),(w*.48,y+.095,h+.36),(-w*.48,y+.095,h+.36)],'Glasdach')
    else:
        f.prism([(-w*.5-.05,h),(w*.5+.05,h),(0.,h+.09*w)],-l*.5-.05,l+.1,'Zink')
        for i in range(n):
            y = ((i+.5)/n-.5)*l
            for s in (-1,1):
                f.beam((s*w*.4,y,h+.03*w),(s*w*.12,y,h+.083*w),.03,.34,'Glasdach')
    for i in range(tore):
        x = ((i+.5)/tore-.5)*w
        panel(f,x,-l*.5-.012,h*.38,.74*w/tore,h*.72,'Marinegrau dunkel')
        for k in range(1,6):
            f.box(x+(k/6-.5)*.74*w/tore,-l*.5-.016,h*.38,.02,.01,h*.72,streifen)
    for a,m,t in ((-90.,w,l),(90.,w,l)):
        e, n = f.child(0.,0.,0.,a).child(0.,-m*.5), max(2,round(t/.42))
        for i in range(n):
            panel(e,((i+.5)/n-.5)*t*.96,-.008,h*.62,t/n*.74,h*.16,fenster[(0,3,1,4,0,3,5)[(i*3)%7]])


hallen = ((12.8,15.4,9.,3.4,4.2,1.5,'Hallenblech','Kranblau',2,False),(17.2,16.8,9.,3.,5.,1.3,'Klinker','Klinker dunkel',2,True),
          (13.6,23.,9.,3.8,6.8,2.5,'Hallenblau','Weiß',1,False),(18.2,24.6,9.,3.,6.,1.5,'Hallenblech','Hallenblau',1,False),
          (20.6,31.4,9.,2.8,4.4,1.3,'Klinker hell','Zink',2,True),(20.05,18.7,9.,1.3,2.5,.9,'Klinker dunkel','Zink',1,False),(14.8,31.2,9.,3.2,4.,1.4,'Hallenblech','Rot',1,False))


def werft(rng):
    """Submarine hall, docks, the great gantry and the ships of the yard."""
    f = Frame('Werft • Hallen')
    for x,d,turn,w,l,h,wand,streifen,tore,saege in hallen:
        werkhalle(f.child(x,d,boden(x,d)-.05,turn),w,l,h,wand,streifen,tore,saege)
    goliath(Frame('Werft • Portalkran',*kran,quay,4.),6.1,4.85)
    # Building dock below the gantry, with a hull in red primer between its scaffolds.
    h = Frame('Werft • Baudock',kran[0]-.1,kran[1]-.6,quay,4.)
    for s in (-1,1):
        h.box(s*2.3,0.,.3,.3,9.,.6,'Beton')
        for y in (-3.1,3.1):
            h.box(s*3.05+.1,y,.03,.06,6.2,.05,'Eisen')
        for i in range(8):
            h.tube((s*1.42,-3.+.8*i,0.),(s*1.42,-3.+.8*i,1.8),.02,'Edelstahl',n=3)
        for z in (.6,1.1,1.6):
            h.box(s*1.42,-.2,z,.2,6.,.025,'Holz')
    rumpf(h.child(0.,.4,.52,-90.),6.4,2.4,'Grundierung','Marinegrau',1.1)
    h.box(0.,1.9,1.62,1.6,2.,.5,'Marinegrau')
    for x,d,turn,hh in ((3.4,25.2,150.,2.5),(10.6,13.9,120.,2.7),(10.2,28.2,60.,2.4),(6.2,31.6,140.,2.2)):
        bd.put(bd.crane(hh,'slewing',tone='3f80bd'),'Werft • Kran %d'%round(10*d),x,d,boden(x,d)-.03,radians(turn),haze=.04+.007*d)
    # Outfitting piers with frigates and a submarine.
    p = Frame('Werft • Ausrüstungspier')
    for d,x0,x1 in ((27.4,1.8,5.6),(31.,2.1,5.6)):
        p.box((x0+x1)*.5,d,quay-.18,x1-x0,.5,.36,'Beton')
        for i in range(4):
            x = x0+.2+i*(x1-x0-.4)/3
            p.lump(x,d-.2,quay+.3,.03,.03,.03,'Weißlicht',n=5,bands=2)
            p.tube((x,d-.2,quay),(x,d-.2,quay+.3),.012,'Eisen',n=3)
    s = Frame('Marineschiffe')
    uboot(s.child(3.6,26.8,sea+.03,178.),2.5)
    fregatte(s.child(3.3,28.2,sea+.02,181.),3.6)
    fregatte(s.child(3.6,31.8,sea+.02,178.),2.9)
    # Plates, hull sections and containers on the yard.
    y = Frame('Werft • Lager')
    for _ in range(620):
        x, d = rng.uniform(9.9,24.),rng.uniform(13.2,33.)
        if x > across(werft_x,d)-1.5 or any(abs(x-a) < w*.5+.75 and abs(d-b) < l*.5+.75 for a,b,_,w,l,*_ in hallen) or rng.random() < .55:
            continue
        g, k = y.child(x,d,boden(x,d)-.02,9.+rng.choice((0.,90.))), rng.random()
        if k < .3:
            g.box(0.,0.,.1,.5,.2,.2,rng.choice(('Rot','Blau','Orange','Grün','Zink','Weiß')))
        elif k < .5:
            g.box(0.,0.,.2,rng.uniform(.5,.9),rng.uniform(.4,.7),.4,rng.choice(('Grundierung','Marinegrau','Zink')))
        elif k < .7:
            for i in range(4):
                g.box(0.,0.,.02+.03*i,.6-.03*i,.34,.02,'Eisen' if i%2 else 'Zink')
        else:
            auto(g.child(z=.02),.5,rng.choice(('Weiß','Weiß','Zink','Rot','Blau','Gelb')),rng.random() < .5)
    m = Frame('Werft • Mauer')
    for i in range(16):
        x, d, a = an_der_werftstr(9.8+1.02*i,-1.08)
        g = m.child(x,d,boden(x,d)-.03,a)
        g.box(0.,0.,.2,1.03,.06,.4,'Klinker')
        g.box(0.,0.,.41,1.03,.09,.03,'Sandstein')
        g.box(-.5,0.,.25,.11,.11,.5,'Klinker')
    # Gate, offices and car park between the ferry terminal and the halls.
    modern(Frame('Werft • Verwaltung',14.4,10.6,quay,14.),3.2,1.5,5,rng,'Klinker hell',h=.34,band=False)
    c = Frame('Werft • Parkplatz',11.,10.1,quay,20.)
    c.box(0.,0.,.01,3.6,3.4,.05,'Asphalt')
    for j in range(4):
        for i in range(7):
            if rng.random() < .85:
                auto(c.child(-1.5+.5*i,-1.25+.86*j,.04,90.),.48,rng.choice(('Weiß','Zink','Rot','Blau','Nachtblau','Schwarz','Gelb','Hellblau')),rng.random() < .15)
    rasen(oval(14.8,7.6,3.4,2.4,20.))
    rasen(oval(9.,13.,1.9,1.,10.))
    b = Frame('Werft • Bäume')
    for x,d in ((13.8,7.2),(14.8,8.1),(15.8,7.6),(15.2,6.8),(12.9,8.3),(9.2,12.4),(8.9,8.),(13.2,12.3),(16.8,9.8),(17.2,8.4),(17.,11.6),(17.6,13.2),(18.6,12.),(12.6,7.),(16.4,6.6)):
        baum(b.child(x,d,quay),'Buche',rng.uniform(1.,1.25),rng.uniform(.48,.6),rng,6)
    for x,d in ((10.8,16.8),(10.9,22.),(15.4,20.),(19.8,20.6),(11.4,28.8),(4.6,24.4)):
        y.tube((x,d,boden(x,d)),(x,d,boden(x,d)+1.5),.025,'Zink',n=5)
        y.box(x,d,boden(x,d)+1.52,.3,.12,.06,'Weißlicht')
        y.light('Werftlicht',(x,d,boden(x,d)+1.45),6.,.2,'ffe2b8',(x,d-.6,boden(x,d)))


# --- The fjord -------------------------------------------------------------------------------

def wasser():
    """Baltic water with bands of wind, the wakes of the boats and a path of light under the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.13),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0e4763')
    ramp.color_ramp.elements[1].color = color('24738f')
    def field(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    def product(a, b):
        node = add('ShaderNodeMath')
        node.operation = 'MULTIPLY'
        link(a,node.inputs[0])
        link(b,node.inputs[1])
        return node.outputs[0]
    mix = add('ShaderNodeMixRGB')
    link(field('Wind'),mix.inputs[0])
    link(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('77b0c6')
    link(mix.outputs[0],bs.inputs['Base Color'])
    def grain(scale, low, high):
        noise, band, size = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeVectorMath')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.6
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]
    link(product(field('Sonne'),grain((2.6,2.6,1.),.5,.66)),bs.inputs['Emission Strength'])
    for frame,phase in moments:
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.5,'evening':1.5,'dusk':.16}.get(phase,0.)),frame)
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f2fbfa')
    link(product(field('Schaum'),grain((5.2,5.2,1.),.2,.6)),surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    fields = {'Schaum':[],'Wind':[],'Sonne':[]}
    # The outlines run below the quays and change slowly: a jump from one row to the next creases the water.
    links = [(-90.,-8.2),(-4.,-8.2),(8.,-7.3),(28.,-6.9),(33.,-7.6),(35.4,-10.3),(37.2,-10.3),(38.8,-7.6),(41.,-6.1),(47.,-5.6)]
    mitte = [(-90.,7.4),(-8.,7.4),(-4.6,11.4),(-2.6,11.4),(12.6,4.6),(23.,4.1),(25.6,6.9),(31.5,7.),(33.4,9.1),(34.8,8.9),(38.,5.2),(41.3,2.9),(47.,2.7)]
    def swell(i, j):
        d = -38.+(horizon+38.)*(j/200.)**.92
        left, right = across(links,d), across(mitte,d)
        rand = right+.3+(hafen[1]+.9-right)*ease((-7.-d)/5.)
        x = left+(right-left)*i/126. if i <= 126 else right+(rand-right)*(i-126)/24.
        roll = .7*sin(.746*x+.681*d)+.4*cos(1.413*x-.841*d)
        froth = 0.
        for a,b,yaw,l,power in kielwasser:
            c, s = cos(radians(yaw)), sin(radians(yaw))
            back, side = -((x-a)*c+(d-b)*s)-.2*l, abs((d-b)*c-(x-a)*s)
            if back > -.6*l and side < 2.*l:
                k = max(0.,back)
                rim = exp(-((side-.13*l-.2*k)/(.07+.03*k))**2)*(back > 0. or side > .1*l)
                froth = max(froth,power*(rim+.9*exp(-(side/(.1*l+.04*k))**2)*(back > 0.))*exp(-k/(1.8*l+1.)))
        away = min(1.,max(0.,(d-6.)/30.))
        u = x*lens.scale(d)
        fields['Schaum'].append(min(1.,froth))
        fields['Wind'].append(max(0.,min(.6,(.08+.5*away)*(.5+.5*sin(.62*d+.9*sin(.11*x+.4)+.07*x)*cos(.31*d-.05*x+1.))+.12*away)))
        fields['Sonne'].append(exp(-((u-sun_at)/(.4+.03*max(0.,horizon-d)))**2)*min(1.,max(0.,(d-2.)/14.)))
        z = .013*sin(.8*x+3.3*d+roll)+.008*cos(.947*x-5.2*d+.67*roll)+.02*fields['Schaum'][-1]
        return xyz(x,d,sea+z)
    ob = grid_mesh('Kieler Förde',150,200,swell,'Fjord')
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)


gorch = -1.9, 16.2, 40., 6.
linien = ((-1.75,4.1,80.,2.5,'Blau'),(1.6,23.6,-86.,1.8,'Rot'),(-3.6,33.6,-60.,1.2,'Blau'))
regatta = ((.4,5.6,150.,1.6,'Rot',None),(-1.9,8.4,30.,1.4,'Blau',None),(-3.2,26.4,24.,1.15,'Blau',('Rot','Weiß')),(-.3,28.,150.,1.1,'Rot',('Blau','Gelb')),
           (-1.9,30.6,30.,1.,'Blau',('Türkis','Weiß')),(1.,31.4,150.,.95,'Nachtblau',None),(-3.7,31.6,20.,.95,'Grün',None),(-.6,33.8,30.,.9,'Blau',('Orange','Weiß')),
           (1.9,34.2,152.,.85,'Rot',None),(-2.9,35.6,24.,.85,'Rot',('Gelb','Blau')),(.5,36.2,148.,.8,'Blau',('Rosa','Weiß')),(-1.4,37.8,150.,.75,'Blau',None),
           (1.5,38.4,30.,.72,'Grün',('Rot','Weiß')),(-.2,39.4,30.,.7,'Rot',None),(-2.9,39.6,150.,.66,'Blau',None),(.9,40.4,150.,.62,'Blau',None))
kielwasser = [(x,d,yaw,l,1.) for x,d,yaw,l,_ in linien]+[(x,d,yaw,.8*l,.45) for x,d,yaw,l,*_ in regatta]+[(*gorch[:2],gorch[2],.75*gorch[3],.8)]


def flotte(rng):
    """The Kiel Week: Gorch Fock among yachts, harbour ferries and an old gaffer."""
    f = Frame('Kieler Woche')
    for x,d,yaw,l,band in linien:
        foerdeschiff(f.child(x,d,sea+.03,yaw),l,band)
    for i,(x,d,yaw,l,band,spi) in enumerate(regatta):
        yacht(f.child(x,d,sea+.02,yaw),l,band,1. if i%2 else -1.,True,spi)
    for i,(x,d) in enumerate(((-2.2,-12.6),(-.9,-14.1),(.5,-12.9),(-.2,-16.4),(1.7,-14.7))):
        opti(f.child(x,d,sea+.02,(150.,28.)[i%2]+rng.uniform(-9.,9.)),.8,('Weiß','Gelb','Weiß','Rot','Weiß')[i],(-1.,1.)[i%2])
    gaffel(f.child(-3.9,5.6,sea+.02,30.),2.2)
    foerdeschiff(f.child(-4.55,24.6,sea+.03,90.),1.9,'Blau')
    for x,d,farbe in ((-.9,24.6,'Grün'),(-3.6,24.,'Rot'),(1.2,29.6,'Grün'),(-2.4,33.,'Rot'),(.2,35.,'Grün')):
        tonne(f.child(x,d,sea),.62*far(d)+.1,farbe)
    x, d, yaw, l = gorch
    g = Frame('Gorch Fock',x,d,sea+.03,yaw)
    bark(g,l)
    flagge(g.child(-.392*l,0.,.074*l,186.),.075*l,.062*l,deutsch,.12,8,3)
    for u,s in ((.2,-1.),(-.12,-1.)):
        g.light('Gorch Fock',(u*l,s*.32*l,.03*l),13.,.2,'ffe0b4',(u*l,0.,.26*l))


def moewen(rng):
    """Gulls over the bridge, the basin and the old town."""
    f = Frame('Möwen')
    for i in range(30):
        x, d, z = ((rng.uniform(-6.,5.),rng.uniform(-30.,-10.),rng.uniform(.2,1.8)) if i < 12 else (rng.uniform(-5.,1.),rng.uniform(-4.,12.),rng.uniform(.3,2.4)) if i < 22
                   else (rng.uniform(-10.,8.),rng.uniform(0.,14.),rng.uniform(5.4,7.6)))
        g, lift, k = f.child(x,d,z,rng.uniform(0.,360.)), rng.uniform(-.03,.08), .8
        g.lump(0.,0.,0.,.085*k,.03*k,.032*k,'Weiß',n=5)
        for s in (-1,1):
            g.face([(.045*k,s*.02*k,.01),(.02*k,s*.13*k,.02+lift),(-.03*k,s*.13*k,.02+lift),(-.045*k,s*.02*k,.01)][::s],'Weiß')
            g.face([(.02*k,s*.13*k,.02+lift),(-.05*k,s*.27*k,.01+.6*lift),(-.03*k,s*.13*k,.02+lift)][::s],'Zink')


# --- The outer fjord -------------------------------------------------------------------------

def strand(x, d, s):
    """Height of the natural shore s metres inland."""
    return sea-.22+(boden(x,d)-.05-sea+.22)*ease((s+.35)/1.5)


def ufer():
    """Rising ground below the houses on both banks, with beaches at the outer fjord."""
    far_end = horizon+1.2
    for name,line,side in (('Northern shore',west,-1.),('Shore',ost,1.)):
        def vertex(i, j):
            d = 2.+(far_end-2.)*(i/70. if side < 0. else 1.-i/70.)
            wild = d > natur-.01
            start = -.35 if wild else .3
            s = start+(lens.reach(d)+4.-side*across(line,d)*1.-start)*(j/40.)**1.5
            x = across(line,d)+side*s
            return xyz(x,d,strand(x,d,s) if wild else boden(x,d)-.07)
        grid_mesh(name,70,40,vertex,bd._matter('7b9460',(2.,.02,horizon,.46)).name)
    f = Frame('Fine shingle')
    for line,side,a,b in ((west,-1.,38.4,41.),(ost,1.,35.6,41.)):
        n = 26
        for i in range(n):
            quad = []
            for d,s in ((a+(b-a)*i/n,-.3),(a+(b-a)*i/n,.55),(a+(b-a)*(i+1)/n,.55),(a+(b-a)*(i+1)/n,-.3)):
                x = across(line,d)+side*s
                quad.append((x,d,strand(x,d,s)+.03))
            f.face(quad if side > 0. else quad[::-1],'Sand')


def drachen(f, farben, k):
    """A kite with its tail."""
    f.face([(0.,0.,-.5*k),(.36*k,0.,.1*k),(0.,0.,.42*k),(-.36*k,0.,.1*k)],farben[0])
    f.face([(0.,-.01,-.5*k),(.36*k,-.01,.1*k),(0.,-.01,.12*k)],farben[1])
    for i in range(4):
        f.face([(.1*k*sin(2.*i),0.,(-.62-.2*i)*k),(.1*k*sin(2.*i)+.1*k,0.,(-.68-.2*i)*k),(.1*k*sin(2.*i)-.02*k,0.,(-.76-.2*i)*k)],farben[i%2])


def aussenfoerde(rng):
    """Canal locks at Holtenau, Friedrichsort light, the memorial at Laboe and kites over the beaches."""
    f = Frame('Friedrichsort',-4.35,40.2,sea+.1)
    lathe(f,[(-.2,.42),(.05,.38)],'Granit',10)
    lathe(f,[(.05,.14),(.11,.14),(.86,.09)],'Weiß',12)
    for z,r in ((.13,.143),(.22,.137),(.72,.105),(.81,.099)):
        lathe(f.child(z=z),[(0.,r),(.045,r-.003)],'Grün',12)
    lathe(f,[(.86,.14),(.9,.14)],'Weiß',12)
    lathe(f,[(.9,.08),(1.01,.08)],'Laterne',10)
    lathe(f,[(1.01,.105),(1.1,.02)],'Grün',10)
    # The memorial rises like the stern of a ship, 72 m of brick above the beach.
    m = Frame('Ehrenmal Laboe',1.95,40.1,quay-.12,-6.)
    m.prism([(-.12,0.),(.98,0.),(.68,.1),(.44,.3),(.3,.6),(.225,1.),(.2,1.4),(.22,1.78),(.02,1.78),(-.02,1.3),(-.075,.6)],-.1,.2,'Klinker dunkel')
    m.box(.12,0.,1.8,.24,.25,.05,'Sandstein')
    m.box(.12,0.,1.72,.205,.208,.05,'Fenster 4')
    m.box(.7,.05,.05,1.5,.5,.1,'Sandstein')
    uboot(m.child(-.6,-.45,-.14,8.),.75)
    # Holtenau: two lock chambers, their gates, the brick lighthouse and a ship on its way in.
    h = Frame('Schleuse Holtenau')
    for d in (35.5,36.3,37.1):
        h.box(-9.1,d,quay-.2,2.6,.16,.5,'Beton')
    for x in (-8.2,-10.1):
        for d in (35.9,36.7):
            h.box(x,d,quay-.18,.1,.66,.4,'Marinegrau dunkel')
    h.box(-8.9,36.3,quay+.25,.5,.2,.5,'Klinker')
    h.box(-8.9,36.3,quay+.55,.6,.28,.12,'Glas')
    t = Frame('Leuchtturm Holtenau',-6.35,38.3,quay)
    t.box(0.,.16,.12,.44,.26,.26,'Klinker')
    t.child(0.,.16,0.,90.).prism([(-.15,.25),(.15,.25),(0.,.36)],-.24,.48,'Schiefer')
    lathe(t,[(.05,.1),(.8,.072)],'Klinker',10)
    lathe(t,[(.8,.1),(.84,.1)],'Weiß',10)
    lathe(t,[(.84,.06),(.95,.06)],'Laterne',8)
    lathe(t,[(.95,.085),(1.06,.01)],'Schwarz',8)
    bd.put(bd.ship(2.,'container',hull='2f4f6f'),'Frachter',-6.7,36.4,sea,radians(174.),haze=.26)
    bd.put(bd.ship(.8,'ferry'),'Fähre am Horizont',.3,40.7,sea,.4,haze=.34)
    k = Frame('Drachen')
    for x,d,z,farben in ((3.9,37.6,1.4,('Rot','Gelb')),(4.6,38.6,1.75,('Blau','Weiß')),(-5.3,39.4,1.35,('Orange','Weiß')),(-5.9,39.,1.8,('Türkis','Gelb')),(3.4,38.8,2.1,('Rosa','Weiß'))):
        drachen(k.child(x,d,z,rng.uniform(-25.,25.)),farben,.34)


def ostseekai(rng):
    """Schwedenkai, the cruise terminal and the state parliament along Kiellinie."""
    modern(Frame('Schwedenkai',-5.95,10.8,quay,-2.),1.5,4.2,3,rng,'Putz weiß',h=.36)
    f = Frame('Ostseekai',-6.45,24.6,quay,-1.)
    f.box(0.,0.,.3,1.2,5.2,.6,'Putz weiß')
    f.box(0.,0.,.63,1.36,5.4,.06,'Zink')
    panel(f,0.,-2.62,.32,1.06,.38,'Lichtfassade')
    for s in (-1,1):
        panel(f.child(s*.61,0.,0.,90.*s),0.,0.,.32,5.,.38,'Lichtfassade')
    g = Frame('Landtag',-6.15,30.7,quay,-4.)
    haus(g,1.35,.8,4,'Klinker','Ziegel braun',rng,h=.17,takt=.15,laden=False,form='walm',glas=(.07,.1))
    g.box(.2,-.6,.16,.55,.4,.32,'Glas')
    g.box(.2,-.6,.34,.62,.46,.03,'Zink')


def kiellinie(rng):
    """Young trees and strollers along the water, lorries for Gothenburg and the square in front of the town hall."""
    f = Frame('Kiellinie')
    for i in range(9):
        d = 28.1+.54*i
        x, k = across(west,d)-.4, far(d)
        baum(f.child(x,d,boden(x,d)),'Linde',k*rng.uniform(1.,1.2),.5*k,rng,5)
    for i,(plane,kabine) in enumerate((('Blau','Gelb'),('Weiß','Weiß'),('Grün','Rot'))):
        lastzug(f.child(-4.87,8.9+1.55*i,quay+.01,90.),1.3,plane,kabine)
    leute('Kiellinie • Leute',[(across(west,d)-rng.uniform(.25,.5),d,quay+.01,rng.choice((1,2,2,3))) for d in [rng.uniform(14.,32.) for _ in range(20)]]
          +[(rng.uniform(-10.4,-7.),rng.uniform(9.4,12.2),quay+.05,rng.choice((1,2,3))) for _ in range(12)],rng,.21)


def offene_see():
    """Kiel Bight behind the horizon. It only shows when a tilt lifts the eye over the near sea, a bay between slanting shores."""
    d = 118.
    bucht = [(*lens.at(u,skyline+.0008+low,d),) for u,low in (
        (-21.,.12),(-16.,.06),(-13.4,.031),(-12.1,.02),(-10.4,.0135),(-9.5,.0075),(-8.4,.0035),(-7.6,0.),
        (6.4,0.),(7.1,.004),(8.4,.0075),(9.6,.0145),(11.3,.02),(12.9,.032),(15.5,.06),(20.,.12))]
    z = max(p[1] for p in bucht)
    tree = surface('Ostsee','000000',1.).node_tree
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Specular IOR Level'].default_value = 0.
    bs.inputs['Emission Strength'].default_value = 1.
    place, split, rise, mix = (tree.nodes.new('ShaderNode'+k) for k in ('NewGeometry','SeparateXYZ','MapRange','MixRGB'))
    rise.inputs['From Min'].default_value, rise.inputs['From Max'].default_value = z-2.7, z
    for out,into in ((place.outputs['Position'],split.inputs[0]),(split.outputs[2],rise.inputs[0]),
                     (rise.outputs[0],mix.inputs[0]),(mix.outputs[0],bs.inputs['Emission Color'])):
        tree.links.new(out,into)
    tones = dict(dawn=('596b89','757f96'),day=('8bb2ce','a0b6c3'),evening=('7191b1','8295a9'),dusk=('404a74','384976'),night=('0b3663','07305a'))
    for frame,phase in moments:
        for slot,tone in zip((1,2),tones[phase]):
            key(mix.inputs[slot],'default_value',color(tone),frame)
    Frame('Valley • Ostsee').face([(x,d,h) for x,h in reversed(bucht)],'Ostsee')


def kuesten():
    """The low moraine coasts of Dänischer Wohld and Probstei on both sides of the open sea."""
    bd.hills('Dänischer Wohld',[(-30.,1.5),(-24.,1.35),(-19.,1.5),(-15.,1.2),(-11.,1.05),(-8.,.8),(-6.,.62),(-4.6,.42),(-3.6,.3),(-3.,.1),(-2.7,-.05)],150.,skyline,haze=.5,woods=('5a7468','8a9a72'))
    bd.hills('Schilksee',[(-30.,.9),(-22.,.95),(-16.,.8),(-10.,.62),(-7.,.5),(-5.,.3),(-4.2,.12),(-3.8,-.05)],125.,skyline,haze=.32,woods=('49684f','7c8f5c'))
    bd.hills('Probstei',[(1.6,-.05),(2.1,.16),(3.,.34),(5.,.5),(8.,.7),(12.,.95),(17.,1.2),(22.,1.1),(30.,1.3)],150.,skyline,haze=.5,woods=('5a7468','93a072'))
    bd.hills('Heikendorf',[(3.2,-.05),(4.,.2),(6.,.42),(9.,.7),(13.,.85),(18.,1.),(24.,.9),(30.,1.)],125.,skyline,haze=.32,woods=('49684f','7c8f5c'))


# -------------------------------------------------------------------------------------------------

rng = Random(1865)
surface('Lichtfassade','5f7b93',.24,.2)
leuchten('Lichtfassade','6f8cff',1.3,(.5,.02,.35,1.,1.1))
haze(['Klinker','Klinker dunkel','Klinker hell','Putz weiß','Putz creme','Putz grau','Sandstein','Sandstein dunkel','Gesims','Rahmen','Beton','Ziegel','Ziegel braun','Schiefer','Kupfer',
      'Zink','Kies','Hallenblech','Hallenblau','Grundierung','Weiß','Rot','Blau','Hellblau','Nachtblau','Grün','Gelb','Orange','Türkis','Rosa','Schwarz','Segeltuch','Lohe','Ocker','Gold',
      'Marinegrau','Marinegrau dunkel','Kranblau','Kranblau dunkel','Eiche','Holz','Granit','Sand','Unterwasser'],14.,48.,.36)
haze(['%s %d'%(k,i) for k in ('Linde','Buche') for i in range(7)],8.,44.,.48)
group('09  •  Kieler Förde')
kuesten()
offene_see()
wasser()
flotte(rng)
moewen(rng)
group('10  •  Norwegenkai')
faehre(Frame('Oslofähre',stern[0]-.4226*.5*laenge,stern[1]+.9063*.5*laenge,sea,115.),laenge,rng)
norwegenkai(rng)
group('11  •  Hörn')
kaimauern()
rollbruecke(rng)
hoern(rng)
hoernpark(rng)
strassen(rng)
gaardener_seite(rng)
promenade(rng)
bahnhof(rng)
bahnhofsviertel(rng)
kaicity(rng)
germaniahafen(rng)
group('12  •  Werft')
werft(rng)
group('13  •  Altstadt und Kiellinie')
rathaus(Frame('Rathaus',-8.2,13.4,boden(-8.2,13.4)-.05,-8.))
oper(Frame('Opernhaus',-12.,13.,boden(-12.,13.)-.05,-8.))
ostseekai(rng)
kiellinie(rng)
group('14  •  Außenförde')
ufer()
aussenfoerde(rng)
stadt = bd.City('Kiel',24,near=4.6,far=horizon,top=skyline+.002,level=quay+.04,turn=-.22,shrink=.42,cell=(6.4,5.2),storey=.36,pitch=.3,street=.46,haze=(.0,.33))
stadt.ground = stadtboden
stadt.reserve(-8.2,14.6,4.6,4.,-.14)
stadt.reserve(-12.,14.3,2.6,3.4,-.14)
stadt.reserve(-6.45,24.6,1.7,5.8)
stadt.reserve(-6.15,30.6,2.1,1.9)
stadt.put(bd.church(4.5,wall='brick',roof='9c5140',cap='copper',head='needle',nave=.56),-6.15,19.4,-1.06,name='St. Nikolai',haze=.1,flood=.35,scale=.94)
stadt.avenue([(-6.1,28.2),(-5.85,31.6),(-6.4,33.6)],.62)
stadt.avenue([(-8.96,4.6),(-8.7,7.6),(-8.3,11.4)],1.3)


def westlich(x, d):
    return x < across(west,d)-(2.2 if d < 21. else 1.) and (d > 5.4 or x < -22.) and not (34.4 < d < 37.8 and x > -11.4)


def oestlich(x, d):
    return x > (across(ost,d)+1. if d > natur else 17.6 if d > 29. else across(werft_x,d)+(3.8 if d < 3.6 else 5. if d < 10.6 else 1.6))


ziegelrot = dict(roofs=('a95c48','81544a','666b72','774f43'),trees=('44623f','547347','6b8650','3a5540'))
stadt.fill(lambda x,d: 'old' if hypot(x+7.4,d-18.) < 4. else 'copse' if 25. < d < 36. and x < -10. and sin(.7*x+.4*d) > .1 else 'villas' if d > 27. else 'quarter',
           walls=('9b5a4b','7f4e43','efe9dc','e6d5b2','c7c6c1','b47d66','dbb8a4'),roof=('gable','hip','hip','flat'),floors=(3,4,4,5),where=westlich,lamps=3,lit=.32,leafy=.8,**ziegelrot)
stadt.stats()
gaarden = bd.City('Gaarden',11,near=-19.,far=horizon,top=skyline+.002,level=quay+.04,turn=-.15,shrink=.5,cell=(6.6,5.6),storey=.42,pitch=.34,street=.5,warp=.06,haze=(.0,.35))
gaarden.ground = stadtboden
for p in curve(werftstr,1.5):
    gaarden.reserve(*p[:2],1.5,2.1,p[2])
gaarden.reserve(20.6,31.4,3.4,5.,radians(9.))
gaarden.fill(lambda x,d: 'copse' if d > 33. and sin(.8*x+.6*d) > .35 else 'villas' if d > 30. else 'quarter',
             walls=('9b5a4b','7f4e43','efe9dc','e6d5b2','c7c6c1','b47d66'),roof=('gable','hip','flat'),floors=(3,4,4),where=oestlich,lamps=2,lit=.3,leafy=.8,**ziegelrot)
gaarden.stats()
finish()
