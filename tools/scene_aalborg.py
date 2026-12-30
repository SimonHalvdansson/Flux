"""Aalborg. From Nørresundby across the Limfjord, looking south-south-west (bearing about 200 degrees).

The panorama is squeezed to about half its true width. The castle stands further right than it does, clear of
the Utzon Center, and the cement works with their quarry are folded in from outside the frame on the left.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from country_homes import Frame, finish, haze
from city_kit import city_paving
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 13., 2.4
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
sea, skyline = -.5, .42          # the quays lie at 0


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Tegl rød','a4604d','7c4537'), ('Tegl mørk','7f5042','5b3a30'), ('Tegl gul','d0b07e','a88a5b'), ('Tegl lys','e2d5bc','beae92'),
        ('Puds hvid','f3eee2','d6cdbc'), ('Puds creme','ecdcb8','cdb98c'), ('Puds gul','e3bd77','c39a57'), ('Puds grå','c9c8c3','9f9e99'), ('Puds rosa','dcb29a','b88f75'),
        ('Beton','cbc7bd','9b968c'), ('Beton mørk','908d87','6b6863'), ('Tagtegl','b2634a','87493a'), ('Tagtegl brun','8a5a4b','633d33'), ('Skifer','666f78','474f59'),
        ('Kobber','6aa58f','4a7c68'), ('Spir','46525a','303a42'), ('Zink','adb6ba','828d92'), ('Aluplade','bfc7ca','959fa3'), ('Græstag','83995a','5f7843'), ('Tagpap','63656b','484a50'),
        ('Belægning','b8b0a4','a0978a'), ('Fliser','d3cabb','aca290'), ('Asfalt','6d6f75','4f5057'), ('Cykelsti','7d8a96','606c78'), ('Granit','b9b0a3','8d8478'),
        ('Kajmur','a89d8f','796f64'), ('Græs','7f9e52','5a783b'), ('Trædæk','c0a988','947e5e'), ('Eg','b0815a','825b3c'), ('Træ','8a6246','5c3e2c'), ('Bark','75604c','4d3e30'),
        ('Bindingsværk','9c3f33','752c24'), ('Grus','cbbfa9','a99d87')):
    surface(name,tone,.78,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Hvid','fbf9f3'), ('Rød','cb3429'), ('Dannebrog','c8202f'), ('Blå','2a62a6'), ('Lyseblå','6aa9cf'), ('Marineblå','1f3560'), ('Grøn','2f8159'), ('Gul','f3bf3a'), ('Orange','ea752c'),
        ('Sort','26272c'), ('Turkis','3fb3ae'), ('Rosa','dc6a8b'), ('Lilla','9d8fc4'), ('Sejldug','f7f1e3'), ('Bundmaling','8f3b2e'), ('Brogrøn','62857d'), ('Hud','dba078'), ('Hud mørk','a46d4a'),
        ('Hår','3a2a22'), ('Hår lyst','b28f5c'), ('Gummi','2a2a2e'), ('Dør','4c3a30')):
    surface(name,tone,.55)
city_paving(material('Belægning'),1.1,1.1,radians(-6.))
for i,tone in enumerate(('d3dce0','c6d0d5','dde4e7')):
    surface('Sejlmetal %d'%i,tone,.36,.42)
surface('Sejlfals','f0f4f5',.4,.3)
surface('Stål','c3c9cb',.25,.7)
surface('Jern','2e3335',.42,.4)
surface('Guld','e2b13e',.3,.75)
surface('Glas','35505f',.18,.3)
surface('Glastag','a9c3cb',.16,.25)
surface('Lanterne','ffd693',.32,glow=6.)
surface('Hvidt lys','fff0c8',.3,glow=8.)
surface('Rødt lys','ff3a2c',.32,glow=6.)
surface('Grønt lys','36e79a',.32,glow=5.)


def lys(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[('dawn','day','evening','dusk','night').index(phase)],frame)


def glasser(name, kinds, tones):
    """A family of panes: (tone, shade, light, strength)."""
    for i,(base,shade,tint,gain) in enumerate(kinds):
        surface('%s %d'%(name,i),base,.3,.15,(shade,(6.,6.,2.),.001))
        lys('%s %d'%(name,i),tint,gain,tones)
    return ['%s %d'%(name,i) for i in range(len(kinds))]


vindue = glasser('Vindue',(('4d6a7e','2d4154','986549',.02), ('5c6f7d','323b4a','c78747',.05), ('465d70','293240','ffc065',.6),
                           ('4a4b50','232329','ffbe73',1.6), ('564a43','2a2327','ef9340',1.25), ('625c5b','2b2a32','ffcf8c',2.)),(.5,.02,.5,.95,1.05))
sejlglas = glasser('Sejlglas',(('2f4d5e','1f3645','ffa95a',.2), ('35576a','25404f','ffb062',.4), ('3c6073','2a4757','ffb86c',.62), ('446a7d','325162','ffc078',.86)),(.1,.02,.07,.95,1.))
foyerglas = glasser('Foyerglas',(('30505f','213a47','ffb062',.4), ('38596a','284654','ffb86c',.6), ('426575','315361','ffc27c',.82)),(.1,.02,.08,.95,1.))
surface('Koøje','3a5362',.3,.15)
lys('Koøje','ffba6c',1.15,(.1,.02,.12,1.,1.05))

for family,tones in (
        ('Lind',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76')),
        ('Bøg',('28452c','365734','486b3a','5f8143','779650','92ab5e','aebf72')),
        ('Pil',('4a6142','5f7a4d','789258','92aa65','abbe77','c1ce8c','d5dca4')),
        ('Busk',('3c5733','4f6d3a','648343','7c994f','96ac5f','b0bf74','c9cf8d'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('c33d5e','f2b63c','8d8fd0','f0e6d2')):
    foliage('Blomst %d'%i,tone,(tone,(9.,9.,9.),.02))


def rude(rng, varm=False):
    return vindue[rng.choice((2,3,3,4,4,5) if varm else (0,0,0,1,1,2,2,3,4,5))]


# --- Plan geometry ---------------------------------------------------------------------------

def world(f, x, d):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,0.)
    return p.x*C-p.y*S, p.x*S+p.y*C


def ease(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def across(line, x):
    for (a,y),(b,z) in zip(line,line[1:]):
        if x <= b:
            return y+(z-y)*(x-a)/(b-a) if x > a else y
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


# The shores as (x, d). West of the road bridge the fjord turns away towards Egholm.
syd = [(-40.,-.4),(-22.,-1.6),(-8.,-2.8),(5.2,-4.12),(7.4,-5.2),(10.4,-5.2),(12.,-4.),(16.,.4),(22.,7.),(34.,17.),(60.,36.)]
nord = [(-40.,-31.5),(-20.,-31.),(-8.,-30.2),(4.,-30.),(13.,-30.5),(17.,-23.),(21.5,-14.5),(28.,-6.),(40.,6.),(60.,24.)]
bassin = [(-6.9,-30.1),(-6.7,-36.8),(-5.9,-37.6),(2.2,-37.8),(3.,-37.),(3.1,-30.05)]      # harbour of Nørresundby
bag = [(-40.,14.4),(-14.,14.4),(-7.2,14.2),(-5.4,12.4),(-3.6,10.3),(-1.4,9.1),(1.5,8.4),(1.7,14.9),(9.9,14.9),(10.1,7.7),(11.6,7.4),(14.,8.8),(20.,14.),(34.,26.),(60.,44.)]      # our own ground ends here
bro_a, bro_b = (6.9,-5.), (11.3,-30.4)      # both ends of the road bridge


# --- Building blocks -------------------------------------------------------------------------

def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def skive(f, points, d, mat, ud=-1.):
    """An upright face over an outline in (x, z), turned towards negative depth or, with ud=1, away from it."""
    area = sum(a*w-b*z for (a,z),(b,w) in zip(points,points[1:]+points[:1]))
    f.face([(x,d,z) for x,z in (points if area*ud < 0. else points[::-1])],mat)


def runde(f, x, d, z, r, mat, n=14):
    f.face([(x+r*cos(2*pi*i/n),d,z+r*sin(2*pi*i/n)) for i in range(n)],mat)


def prisme(f, loop, z0, z1, mat, top=None):
    """Upright walls over an outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def drej(f, levels, mat, n=8, phase=None, lid=True):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(r*u,r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)


def baand(f, line, r0, r1, z, mat):
    """A strip between two offsets of a sampled line. z is a height or a function of (x, d)."""
    for a,b in zip(line,line[1:]):
        f.face([(x,d,z(x,d) if callable(z) else z) for x,d in (beside(a,r1),beside(b,r1),beside(b,r0),beside(a,r0))],mat)


def hus(f, w, l, n, mur, tag, rng, *, h=.4, takt=.36, glas=(.15,.21), sokkel=.2, kviste=True):
    """A house on a w by l plot that looks towards negative depth: n storeys and a tiled roof."""
    top = n*h+.06
    f.box(0.,0.,(top-sokkel)*.5,w,l,top+sokkel,mur)
    f.box(0.,0.,top,w+.07,l+.07,.05,'Hvid')
    for a,m,t in ((0.,l,w),(180.,l,w),(90.,w,l),(-90.,w,l)):
        e, k = f.child(0.,0.,0.,a).child(0.,-m*.5), max(1,round((t-.1)/takt))
        door = rng.randrange(k)
        for j in range(n):
            for i in range(k):
                x = ((i+.5)/k-.5)*(t-.1)
                if j == 0 and a in (0.,180.) and i == door:
                    panel(e,x,-.012,.17,.17,.34,rng.choice(('Grøn','Dør','Blå','Rød')))
                    continue
                panel(e,x,-.008,(j+.56)*h+.03,glas[0]+.045,glas[1]+.045,'Hvid')
                panel(e,x,-.014,(j+.56)*h+.03,*glas,rude(rng))
    rise, over = .46*min(w,l), .06
    a, b = w*.5+over, l*.5+over
    f.child(0.,0.,0.,90.).prism([(-b,top),(b,top),(0.,top+rise)],-a,2*a,tag)
    for s in (-1,1):
        f.face([(s*(a+.004),-s*l*.46,top),(s*(a+.004),s*l*.46,top),(s*(a+.004),0.,top+rise*.9)],mur)
        panel(f.child(s*(a+.008),0.,0.,90.*s),0.,0.,top+.3*rise,.13,.17,rude(rng))
    if kviste:
        for i in range(max(0,round(w/.7)-1)):
            for a in (0.,180.):
                e = f.child(((i+1)/round(w/.7)-.5)*w,0.,0.,a)
                e.box(0.,-l*.3,top+rise*.42,.22,.26,.22,'Hvid')
                e.box(0.,-l*.3,top+rise*.42+.13,.28,.34,.04,tag)
                panel(e,0.,-l*.3-.135,top+rise*.42,.14,.15,rude(rng))
    f.box(rng.uniform(-.3,.3)*w,.05*l,top+rise,.13,.16,.32,'Tegl rød')
    return top


def blok(f, w, l, n, rng, mur='Puds hvid', tag='Tagpap', h=.38, altan=True, top_etage=True):
    """A new block of flats: tall windows, glazed balconies and a set-back storey under a flat roof."""
    top = n*h
    f.box(0.,0.,top*.5,w,l,top,mur)
    f.box(0.,0.,top+.02,w-.12,l-.12,.06,tag)
    for s in (-1,1):
        f.box(s*(w*.5-.03),0.,top+.056,.06,l,.11,mur)
        f.box(0.,s*(l*.5-.03),top+.056,w-.12,.06,.11,mur)
    if top_etage:
        f.box(.06*w,.04*l,top+.2,.62*w,.62*l,.34,'Glas')
        f.box(.06*w,.04*l,top+.39,.7*w,.7*l,.05,'Hvid')
        for i in range(5):
            f.box((.06+(i/4-.5)*.61)*w,(.04-.31)*l-.004,top+.2,.03,.02,.34,mur)
    for a,m,t in ((0.,l,w),(90.,w,l),(-90.,w,l)):
        e, k = f.child(0.,0.,0.,a).child(0.,-m*.5), max(2,round(t/.4))
        for j in range(n):
            z = (j+.52)*h
            for i in range(k):
                x = ((i+.5)/k-.5)*(t-.14)
                panel(e,x,-.008,z,.24,.28,'Hvid' if mur != 'Hvid' else 'Aluplade')
                panel(e,x,-.013,z,.2,.24,rude(rng) if j else vindue[rng.choice((3,5,4,1))])
                if altan and j and i%2 == a%4//2:
                    e.box(x,-.1,z-.14,.34,.2,.03,'Beton')
                    e.box(x,-.19,z-.055,.33,.01,.14,'Glastag')
    return top


# --- People, traffic and street furniture ------------------------------------------------------

def lygte(f, h=.72, watts=3., taendt=True):
    f.tube((0.,0.,0.),(0.,0.,h),.02*h,'Jern',.014*h,n=5)
    f.tube((0.,0.,h),(0.,0.,1.06*h),.03*h,'Jern',.1*h,n=6)
    f.lump(0.,0.,1.11*h,.075*h,.075*h,.06*h,'Lanterne',n=7)
    if taendt:
        f.light('Lygte',(0.,-.02,.96*h),watts*h*h,.12*h,'ffc27c')


def person(f, rng, h=.25, sidder=False):
    h *= rng.uniform(.88,1.1)
    cloth = rng.choice(('Hvid','Hvid','Blå','Rød','Gul','Lyseblå','Grøn','Rosa','Lilla','Marineblå','Orange','Turkis'))
    legs, skin = rng.choice(('Marineblå','Marineblå','Puds creme','Dør','Zink')), rng.choice(('Hud','Hud','Hud','Hud mørk'))
    low = -.36*h if sidder else 0.
    for s in (-1,1):
        if sidder:
            f.tube((s*.05*h,0.,.12*h),(s*.05*h,-.26*h,.1*h),.055*h,legs,.045*h,n=4)
            f.tube((s*.05*h,-.26*h,.1*h),(s*.05*h,-.28*h,-.14*h),.045*h,legs,n=4)
        else:
            step = rng.uniform(.02,.1)*h
            f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
            f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h+low),(0.,0.,.8*h+low),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h+low,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h+low),(0.,.01*h,1.*h+low),.076*h,rng.choice(('Hår','Hår lyst','Hår lyst','Træ')),.045*h,n=6)


def folk(name, spots, rng, h=.25):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.15
            person(f.child(x+r*cos(a)+rng.uniform(-.03,.03),d+r*sin(a)+rng.uniform(-.03,.03),z,rng.uniform(0.,360.)),rng,h)


def bil(f, l, lak, van=False):
    """A small car, its nose towards +x."""
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,lak)
    top = .42*k if van else .36*k
    a, b, c, e = ((-.48,.3,-.46,.18) if van else (-.4,.26,-.28,.1))
    low = [(a*k,-.2*k),(b*k,-.2*k),(b*k,.2*k),(a*k,.2*k)]
    up = [(c*k,-.165*k),(e*k,-.165*k),(e*k,.165*k),(c*k,.165*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*k),(*low[j],.22*k),(*up[j],top),(*up[i],top)],lak if van and i != 1 else 'Glas')
    f.box((c+e)*.5*k,0.,top+.008*k,(e-c)*k+.02*k,.35*k,.025*k,lak)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Gummi',n=7)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Hvidt lys')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Rødt lys')


def bus(f, l, farve='Hvid'):
    f.box(0.,0.,.17*l,l,.22*l,.22*l,farve)
    f.box(0.,0.,.205*l,l*.985,.225*l,.08*l,'Vindue 4')
    for i in range(6):
        f.box((i/5-.5)*.95*l,0.,.205*l,.014*l,.23*l,.09*l,farve)
    f.box(0.,0.,.075*l,.99*l,.224*l,.03*l,'Blå')
    for u in (-.32,.32):
        for s in (-1,1):
            f.tube((u*l,s*.09*l,.045*l),(u*l,s*.114*l,.045*l),.045*l,'Gummi',n=8)


def cyklist(f, rng, h=.27):
    """A cyclist riding towards +x."""
    for x in (-.3,.3):
        f.tube((x*h,-.012,.2*h),(x*h,.012,.2*h),.2*h,'Gummi',n=10)
        f.tube((x*h,-.014,.2*h),(x*h,.014,.2*h),.15*h,'Zink',n=10)
    f.line([(-.3*h,0.,.2*h),(-.06*h,0.,.55*h),(.26*h,0.,.56*h),(.3*h,0.,.2*h)],.02*h,rng.choice(('Rød','Blå','Sort','Turkis','Hvid')),n=4)
    for s in (-1,1):
        f.line([(-.08*h,s*.05*h,.66*h),(.1*h,s*.06*h,.5*h),(.02*h,s*.06*h,(.24-.08*s)*h)],.045*h,'Marineblå',n=4)
        f.tube((.06*h,s*.09*h,.98*h),(.27*h,s*.1*h,.68*h),.03*h,'Hud',n=3)
    f.tube((-.08*h,0.,.62*h),(.05*h,0.,1.04*h),.1*h,rng.choice(('Hvid','Gul','Rød','Lyseblå','Grøn','Orange')),.12*h,n=6)
    f.lump(.09*h,0.,1.15*h,.075*h,.07*h,.085*h,'Hud',n=6,bands=2)
    f.lump(.08*h,0.,1.19*h,.085*h,.08*h,.07*h,rng.choice(('Hår','Hår lyst','Hvid','Rød')),n=6,bands=2)


def trae(f, family, h, r, rng, count=7, name='Crown clusters • Linde', stamme=True):
    """A broadleaf crown made of sprays around a short trunk."""
    if stamme:
        f.tube((0.,0.,-.02),(.03*h,0.,h*.62),.05*h**.7,'Bark',.03*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.42,.58)
        crown.spray(q*cos(a),q*sin(a),h*.76+(r*.3-q*.42)*.8+rng.uniform(-.04,.04)*h,s,s,s*.82,'%s %d'%(family,rng.randint(2,4)),rng,n=6)
    crown.finish_crown(first)


def alle(name, points, step, rng, family='Lind', h=1.2, r=.58, count=6):
    """A row of trees along a line."""
    f = Frame(name)
    for p in curve(points,step):
        q = rng.uniform(.88,1.12)
        trae(f.child(p[0]+rng.uniform(-.1,.1),p[1]+rng.uniform(-.1,.1)),family,h*q,r*q,rng,count)


def busk(f, r, rng, blomst=None):
    g = f.child(name='Terrace flowers • Bede')
    g.lump(0.,0.,r*.8,r,r,r*.85,'Busk %d'%rng.randint(1,3),rng,n=7)
    if blomst is not None:
        for i in range(5):
            a = 2.4*i+rng.random()
            g.lump(r*.72*cos(a),r*.72*sin(a),r*rng.uniform(.8,1.5),r*.26,r*.26,r*.24,'Blomst %d'%blomst,rng,n=5,bands=2)


def baenk(f, w=.5):
    f.box(0.,0.,.11,w,.15,.03,'Eg')
    f.box(0.,.08,.2,w,.025,.09,'Eg')
    for s in (-1,1):
        f.box(s*w*.38,0.,.05,.03,.13,.1,'Jern')


def parasol(f, rng, dug):
    """A café table below a parasol, with its guests."""
    f.tube((0.,0.,0.),(0.,0.,.5),.012,'Hvid',n=5)
    drej(f,[(.4,.3),(.42,.29),(.54,.012)],dug,8)
    f.tube((0.,0.,.15),(0.,0.,.165),.1,'Hvid',n=8)
    for a in (20.,140.,260.):
        g = f.child(0.,0.,0.,a+rng.uniform(-20.,20.)).child(0.,-.18)
        g.box(0.,0.,.07,.09,.09,.02,'Eg')
        g.box(0.,-.04,.13,.09,.015,.1,'Eg')
        if rng.random() < .8:
            tone = rng.choice(('Hvid','Blå','Rød','Gul','Lyseblå','Grøn','Rosa'))
            g.tube((0.,0.,.08),(0.,0.,.19),.032,tone,.026,n=5)
            g.lump(0.,0.,.22,.022,.022,.028,'Hud',n=5,bands=2)
            g.lump(0.,-.006,.235,.025,.025,.024,rng.choice(('Hår','Hår lyst','Træ')),n=5,bands=2)


vind = 18.                             # where the wind blows to. The flags follow it, and move in the app


def flag(f, h, l, o=0.):
    """Dannebrog on its white pole."""
    f.tube((0.,0.,0.),(0.,0.,h),.011+.006*h,'Hvid',.008,n=5)
    f.lump(0.,0.,h,.02,.02,.02,'Guld',n=5,bands=2)
    us, vs = (0.,.11,.22,.324,.432,.55,.67,.78,.89,1.), (0.,.143,.286,.4286,.5714,.714,.857,1.)
    b = city_parts()
    points = [(l*u,.1*l*u*sin(6.4*u+.5*v),-.757*l*v-.1*l*u*u) for u in us for v in vs]
    for tone in ('Hvid','Dannebrog'):
        faces = [(i*8+j,i*8+j+1,i*8+j+9,i*8+j+8) for i in range(9) for j in range(7) if (i == 3 or j == 3) == (tone == 'Hvid')]
        used = sorted({k for quad in faces for k in quad})
        b.add([points[k] for k in used],[tuple(used.index(k) for k in quad) for quad in faces],tone)
    q = f.p(0.,0.,.985*h)
    b.draw('Dannebrog',C*q.x-S*q.y,S*q.x+C*q.y,q.z,radians(vind+o))['breeze'] = 1.


# --- Utzon Center ------------------------------------------------------------------------------

def kurve(run, low, top, a, b, n=12):
    """The concave sweep of a sail from the eave at run up to the ridge at 0, as (x, z). a and b are its slopes at both ends."""
    a, b = radians(a), radians(b)
    return [(run*(1.-(sin(t)-sin(a))/(sin(b)-sin(a))),low+(top-low)*(cos(a)-cos(t))/(cos(a)-cos(b))) for t in [a+(b-a)*i/n for i in range(n+1)]]


def metalsejl(f, points, side, y0, y1, rng):
    """One sheet of a roof with its thickness and standing seams. side is the way it faces, along x."""
    n, t = len(points), .075
    inner, out = [], []
    for i,(x,z) in enumerate(points):
        (a,c), (b,e) = points[max(0,i-1)], points[min(n-1,i+1)]
        k = hypot(b-a,e-c)
        out.append((side*(e-c)/k,abs(b-a)/k))
        w = t if side*x < -1e-6 else min(t,x/out[-1][0])      # thins out at the ridge, or it would show through the other sheet
        inner.append((x-w*out[-1][0],z-w*out[-1][1]))
    m = round((y1-y0)/.27)
    ys = [y0+(y1-y0)*j/m for j in range(m+1)]
    tones = [rng.randrange(3) for _ in range(m)]
    for i in range(n-1):
        (x,z), (u,w), (a,c), (b,e) = points[i], points[i+1], inner[i], inner[i+1]
        for j in range(m):
            f.face([(x,ys[j],z),(x,ys[j+1],z),(u,ys[j+1],w),(u,ys[j],w)][::int(side)],'Sejlmetal %d'%tones[j])
        f.face([(a,y0,c),(b,y0,e),(b,y1,e),(a,y1,c)][::int(side)],'Puds hvid')
        for y,ud in ((y0,-1.),(y1,1.)):
            skive(f,[(x,z),(u,w)]+[q for q,r in (((b,e),(u,w)),((a,c),(x,z))) if hypot(q[0]-r[0],q[1]-r[1]) > 1e-4],y,'Sejlfals',ud)
        (p,q), (r,s) = out[i], out[i+1]
        for y in ys[1:-1]:
            for o in (-1,1):
                f.face([(x,y+.014*o,z),(x+.024*p,y,z+.024*q),(u+.024*r,y,w+.024*s),(u,y+.014*o,w)][::-int(side*o)],'Sejlfals')
    for i in (0,-1):                        # the eave and the edge of the ridge
        (x,z), (a,c) = points[i], inner[i]
        if hypot(x-a,z-c) < 1e-4:
            continue
        f.face([(x,y0,z),(a,y0,c),(a,y1,c),(x,y1,z)][::int(side) if i == 0 else -int(side)],'Sejlfals')
    return inner


def sejl(f, a, b, l, low, top, rng, va, vb, lip=(0.,.2), sokkel=.85):
    """A hall between two metal sheets that sweep up into a sharp ridge, a and b metres wide on the left and right.

    The gable towards negative depth is glass above a base of white concrete. lip lets one sheet rise above the other.
    """
    sheets = []
    for run,h,v,side,over in ((-a,low[0],va,-1.,lip[0]),(b,low[1],vb,1.,lip[1])):
        points = kurve(run,h,top,*v)
        if over:
            points.append((-side*over*cos(radians(v[1])),top+over*sin(radians(v[1]))))
        sheets.append((metalsejl(f,points,side,-l*.5,l*.5,rng),over))
    under = sorted(p for q,over in sheets for p in (q[:-1] if over else q))
    def loft(x):
        return across(under,x)-.01
    for y,ud in ((-l*.5+.17,-1.),(l*.5-.17,1.)):
        k = round((a+b-.2)/.31)
        xs = [-a+.1+(a+b-.2)*i/k for i in range(k+1)]
        rows = [sokkel+.4*i for i in range(int((top-sokkel)/.4)+1)]+[top]
        for i,(x,u) in enumerate(zip(xs,xs[1:])):
            h, g = loft(x), loft(u)
            skive(f,[(x,0.),(u,0.),(u,min(g,sokkel)),(x,min(h,sokkel))],y,'Puds hvid',ud)
            if ud > 0.:
                skive(f,[(x,sokkel),(u,sokkel),(u,max(g,sokkel+.002)),(x,max(h,sokkel+.001))],y,'Puds hvid',ud)
                continue
            for j,(z,w) in enumerate(zip(rows,rows[1:])):
                if max(h,g) <= z+.02:
                    break
                def at(t):
                    return x+(u-x)*t, h+(g-h)*t
                cut = [t for t in ((q-h)/(g-h) for q in (z,w)) if 0. < t < 1.] if abs(g-h) > 1e-6 else []
                ts = sorted([0.,1.]+cut)
                ts = [t for t in ts if at(t)[1] >= z-1e-6]
                poly = [(at(t)[0],z) for t in (ts[0],ts[-1])]+[(at(t)[0],min(w,at(t)[1])) for t in reversed(ts)]
                poly = [p for q,p in enumerate(poly) if hypot(p[0]-poly[q-1][0],p[1]-poly[q-1][1]) > .004]
                if len(poly) > 2:
                    skive(f,poly,y,sejlglas[min(3,max(0,round(3.3*(1.-(z-sokkel)/(top-sokkel))+rng.uniform(-.6,.6))))],ud)
            if i and h > sokkel+.04:
                f.box(x,y-.02,(sokkel+h)*.5,.026,.05,h-sokkel,'Hvid')
        if ud > 0.:
            continue
        for z in rows[1:-1]:
            run = [x for x in [xs[0]+(xs[-1]-xs[0])*i/160. for i in range(161)] if loft(x) > z]
            if run and run[-1]-run[0] > .1:
                f.box((run[0]+run[-1])*.5,y-.02,z,run[-1]-run[0],.04,.022,'Hvid')
        for x,u in zip(xs[::2],xs[2::2]):           # piers of the base, glass and pale brick between them
            panel(f,(x+u)*.5,y-.006,sokkel*.46,u-x-.1,sokkel*.74,rng.choice((sejlglas[3],sejlglas[3],vindue[3],'Tegl lys',vindue[2])))
            f.box(x,y-.03,sokkel*.5,.08,.08,sokkel,'Hvid')
        f.box((b-a)*.5,y-.03,sokkel,a+b-.2,.09,.07,'Hvid')
    for x,s,h in ((-a+.1,-1.,low[0]),(b-.1,1.,low[1])):
        g = f.child(x,0.,0.,90.*s)
        k, m = round((l-.34)/.42), l-.34
        panel(g,0.,0.,h*.5-.03,m,h-.06,'Puds hvid')
        for i in range(k):
            y = ((i+.5)/k-.5)*m
            panel(g,y,-.006,h*.46,m/k-.1,h*.6,rng.choice((sejlglas[3],vindue[3],'Tegl lys',vindue[2])))
            g.box(y-.5*m/k,-.03,h*.5-.03,.07,.07,h-.06,'Hvid')


def lavt(f, w, l, h, rng, tag='Grus'):
    """A low wing: white concrete frame, pale brick and glass, a flat roof behind its parapet."""
    f.box(0.,0.,h*.5,w,l,h,'Tegl lys')
    f.box(0.,0.,h+.01,w-.08,l-.08,.06,tag)
    for s in (-1,1):
        f.box(s*(w*.5-.03),0.,h+.03,.08,l+.02,.13,'Hvid')
        f.box(0.,s*(l*.5-.03),h+.03,w-.1,.08,.13,'Hvid')
    for a,m,t in ((0.,l,w),(90.,w,l),(-90.,w,l)):
        e, k = f.child(0.,0.,0.,a).child(0.,-m*.5), max(1,round(t/.5))
        for i in range(k):
            x = ((i+.5)/k-.5)*t
            panel(e,x,-.008,h*.48,t/k-.12,h*.7,rng.choice((*vindue[2:],'Tegl lys')))
        for i in range(k+1):
            e.box((i/k-.5)*(t-.06),-.02,h*.5,.07,.06,h,'Hvid')


def pyramide(f, x, d, z, r, h):
    """A pyramid roof with a skylight in its peak."""
    c = .34
    for i in range(4):
        a, b = [(r*sqrt(2.)*cos(pi*(k*.5+.25)),r*sqrt(2.)*sin(pi*(k*.5+.25))) for k in (i,i+1)]
        f.face([(x+a[0],d+a[1],z),(x+b[0],d+b[1],z),(x+c*b[0],d+c*b[1],z+h*(1.-c)),(x+c*a[0],d+c*a[1],z+h*(1.-c))],'Sejlmetal %d'%(i%3))
        f.face([(x+c*a[0],d+c*a[1],z+h*(1.-c)),(x+c*b[0],d+c*b[1],z+h*(1.-c)),(x,d,z+h)],'Sejlglas 2')


utzon_sted = -.8, 2.5, -7.


def utzon(rng):
    """Boat hall and auditorium on the harbour front, the library behind them, low workshops around a courtyard."""
    g = Frame('Utzon Center • Plateau',*utzon_sted[:2],0.,utzon_sted[2])
    for i,(w,l,z) in enumerate(((10.5,8.5,.07),(10.2,8.2,.14),(9.9,7.9,.21))):
        g.box(0.,0.,z*.5,w,l,z,'Granit' if i < 2 else 'Fliser')
    f = Frame('Utzon Center',*utzon_sted[:2],.21,utzon_sted[2])
    stejl, bred = (50.,87.), (4.,82.)
    baadehal, auditorium, bibliotek = f.child(-3.15,-1.45,0.,-24.), f.child(2.15,-1.3,0.,-24.), f.child(-.75,2.55,0.,24.)
    sejl(baadehal,.8,2.45,3.3,(1.35,.95),4.75,rng,stejl,bred)
    sejl(auditorium,.9,2.6,3.2,(1.5,1.05),5.3,rng,stejl,bred,sokkel=.95)
    sejl(bibliotek,2.55,.95,3.1,(1.1,1.55),6.4,rng,bred,stejl,lip=(.22,0.),sokkel=.95)
    lavt(f.child(-3.35,2.35),2.7,2.7,1.02,rng)
    for x in (-4.,-2.7):
        for d in (1.72,2.98):
            pyramide(f,x,d,1.05,.58,.62)
    lavt(f.child(2.95,2.35),3.4,2.5,1.02,rng)
    for x in (2.1,3.5):
        pyramide(f,x,2.35,1.05,.58,.62)
    # The glazed walk around the courtyard, with the café looking out over the water.
    f.box(-.55,-2.2,.45,1.9,1.5,.9,'Vindue 5')
    f.box(-.55,-2.2,.94,2.1,1.7,.08,'Hvid')
    for x in (-1.05,-.05):
        pyramide(f,x,-2.2,.98,.44,.5)
    for i in range(7):
        f.box(-1.5+.317*i,-2.97,.45,.05,.05,.9,'Hvid')
        if i < 6:
            panel(f,-1.342+.317*i,-2.956,.45,.25,.8,vindue[rng.choice((3,5,5,4))])
    for x,d,w,l in ((.55,.35,3.4,.7),(-1.6,.2,.7,2.2)):
        f.box(x,d,.42,w,l,.84,'Vindue 4')
        f.box(x,d,.87,w+.12,l+.12,.07,'Hvid')
    for at,to,watt in (((-4.6,-5.2,1.2),(-3.4,-1.8,2.9),25.),((.6,-5.4,1.3),(1.8,-1.8,3.2),27.),((5.4,-3.6,1.),(3.2,-1.2,1.8),17.),((.6,-1.2,2.),(-.6,2.6,4.4),20.)):
        f.light('Utzon Center',at,watt,.6,'ffe0b4',to)
    t = Frame('Utzon Center • Forplads',*utzon_sted[:2],.22,utzon_sted[2])
    for i in range(5):
        parasol(t.child(-1.75+.62*i,-3.45+.1*(i%2)),rng,('Hvid','Rød','Hvid','Gul','Hvid')[i])


# --- Musikkens Hus and Nordkraft ----------------------------------------------------------------

def ruder(f, t, h0, h1, rng, etage=.42, tom=.2):
    """Storeys of metal cladding with broken ribbons of glass on the wall in front of f."""
    for j in range(int((h1-h0)/etage)):
        z, x = h0+(j+.5)*etage, -t*.5+.1
        while x < t*.5-.2:
            w = min(rng.uniform(.16,.6),t*.5-.1-x)
            if rng.random() > tom:
                panel(f,x+w*.5,-.008,z,w-.04,.17,rude(rng,True))
            x += w+.05


def koeje(f, x, z, r):
    """One of the round windows in its deep white ring."""
    runde(f,x,-.011,z,r*1.2,'Hvid',18)
    runde(f,x,-.017,z,r,'Koøje',18)


def musikkens_hus(rng):
    """The concert hall, a grey cube, in the arms of folded metal blocks. A glazed foyer below a waving roof closes the side to the fjord."""
    g = Frame('Musikkens Hus • Plads',-9.1,6.,0.,-5.)
    for i,(w,l) in enumerate(((7.5,9.7),(7.2,9.4))):
        g.box(0.,-.1,.05*(i+1),w,l,.1*(i+1),'Fliser' if i else 'Granit')
    f = Frame('Musikkens Hus',-9.1,6.,.2,-5.)
    h = 4.3
    f.box(.1,2.6,h*.5,3.3,3.9,h,'Beton')
    f.box(.1,2.6,h+.02,3.1,3.7,.08,'Tagpap')
    f.box(.5,3.,h+.2,1.5,1.7,.36,'Aluplade')
    for a,m,t in ((0.,3.9,3.3),(90.,3.3,3.9),(-90.,3.3,3.9)):
        e = f.child(.1,2.6,0.,a).child(0.,-m*.5)
        for i in range(1,6):
            e.box((i/6-.5)*t,0.,h*.5,.016,.014,h-.02,'Beton mørk')
        for i in range(1,8):
            e.box(0.,0.,i*h/8,t-.02,.012,.016,'Beton mørk')
        for x,z,r in {0.:((-1.28,3.72,.2),(-.7,3.98,.12),(-.42,3.5,.14),(.14,3.8,.25),(.72,3.52,.11),(1.05,3.94,.16),(1.4,3.6,.11)),
                      90.:((-1.5,3.7,.22),(-1.,3.2,.13),(-.62,3.86,.15),(-.1,3.36,.25),(.5,3.8,.12),(.86,3.2,.17),(1.34,3.66,.22)),
                      -90.:((-1.3,3.8,.15),(-.6,3.6,.24),(.2,3.86,.14),(.9,3.6,.2),(1.5,3.9,.12))}[a]:
            koeje(e,x,z,r)
    # Folded blocks to the left and right. Their upper storeys lean out over the square.
    for s,x0,x1,d0,top,z in ((-1,-3.25,-1.55,-2.,3.3,1.5),(1,1.75,3.2,-1.7,2.85,1.15)):
        loop = [(x0,d0),(x1,d0+.1*s),(x1,4.7),(x0,4.7)]
        prisme(f,loop,0.,z,'Beton mørk')
        nose = [(x0-.12*(s < 0),d0-.75-.25*(s < 0)),(x1+.12*(s > 0),d0-.75-.25*(s > 0)),(x1+.12*(s > 0),4.8),(x0-.12*(s < 0),4.8)]
        prisme(f,nose,z,top,'Aluplade','Tagpap')
        f.box((x0+x1)*.5,1.6,top+.03,x1-x0-.1,5.6,.05,'Zink')
        for (a,b),(c,e),k in ((nose[0],nose[1],0),(nose[1],nose[2],1),(nose[3],nose[0],2)):
            t = hypot(c-a,e-b)
            g = f.child((a+c)*.5,(b+e)*.5,0.,degrees(atan2(e-b,c-a)))
            if k == 0:
                for x,q,r in (((-.42,.5,.3),(.4,.62,.2),(.08,.2,.12)) if s < 0 else ((-.34,.56,.17),(.32,.46,.28))):
                    koeje(g,x,z+(top-z)*q,r)
                panel(f.child((x0+x1)*.5,d0+.05,0.,degrees(atan2(.1*s,x1-x0))),0.,-.06,z*.45,x1-x0-.3,z*.66,'Foyerglas 1')
            else:
                ruder(g,t,z+.08,top-.04,rng)
                for i in range(1,round(t/.5)):
                    g.box((i/round(t/.5)-.5)*t,0.,(z+top)*.5,.012,.012,top-z,'Zink')
    # The foyer leans forward. A white net of steel carries its glass.
    def at(u, v):
        return -1.55+3.3*u,-1.75+.25*u-.65*v,v*(2.4+.42*u)
    nx, nz = 12, 7
    for i in range(nx):
        for j in range(nz):
            p = [at((i+a)/nx,(j+b)/nz) for a,b in ((0,0),(1,0),(1,1),(0,1))]
            f.face(p,foyerglas[min(2,max(0,round(2.4*(1.-j/(nz-1))+rng.uniform(-.35,.35))))])
            q, r = (p[0],p[2]) if (i+j)%2 else (p[1],p[3])
            f.tube((q[0],q[1]-.012,q[2]),(r[0],r[1]-.012,r[2]),.011,'Hvid',n=4)
    for i in range(nx+1):
        a, b = at(i/nx,0.), at(i/nx,1.)
        f.tube((a[0],a[1]-.012,a[2]),(b[0],b[1]-.012,b[2]),.013,'Hvid',n=4)
    a, b = at(0.,1.), at(1.,1.)
    f.face([a,b,(1.75,.65,3.2),(-1.55,.65,3.05)],'Glastag')
    def roof(u, v, low=0.):
        return -2.65+5.2*u,-3.35+.35*sin(2.4*u)+(3.98-.35*sin(2.4*u))*v,3.2+.3*sin(6.2*u+.7)*(1.-.35*v)+.32*v-low
    nx, nz = 20, 6
    for i in range(nx):
        for j in range(nz):
            q = [(i+a,j+b) for a,b in ((0,0),(1,0),(1,1),(0,1))]
            f.face([roof(a/nx,b/nz) for a,b in q],'Sejlmetal %d'%(i%3))
            f.face([roof(a/nx,b/nz,.09) for a,b in q[::-1]],'Puds hvid')
        for v,k in ((0.,1),(1.,-1)):
            f.face([roof(i/nx,v,.09),roof((i+1)/nx,v,.09),roof((i+1)/nx,v),roof(i/nx,v)][::k],'Sejlfals')
    for j in range(nz):
        for u,k in ((0.,-1),(1.,1)):
            f.face([roof(u,j/nz,.09),roof(u,(j+1)/nz,.09),roof(u,(j+1)/nz),roof(u,j/nz)][::k],'Sejlfals')
    for u,lean in ((.08,.12),(.3,-.1),(.5,.1),(.7,-.1),(.92,-.12)):
        x, d, z = roof(u,.1,.09)
        f.tube((x+lean,d+.2,0.),(x,d,z),.035,'Hvid',n=7)
    f.box(.1,5.4,1.5,6.2,1.3,3.,'Aluplade')
    f.light('Musikkens Hus',(.1,-5.2,1.),30.,.6,'ffdcae',(.1,-1.2,2.))
    f.light('Musikkens Hus',(3.4,-5.,.8),15.,.5,'ffe6c4',(2.4,-2.2,2.2))
    f.light('Musikkens Hus',(-3.4,-5.2,.8),16.,.5,'ffe6c4',(-2.4,-2.6,2.4))


def musikkens_plads(rng):
    """Young trees in planters on both sides of the hall."""
    f = Frame('Musikkens Plads')
    for x,d in ((-13.7,1.4),(-13.6,3.6),(-13.5,5.8),(-13.4,8.),(-5.5,8.6),(-5.6,6.7)):
        f.box(x,d,.11,.6,.6,.22,'Beton')
        trae(f.child(x,d,.2),'Lind',1.2*rng.uniform(.9,1.1),.55,rng,7)


def nordkraft(rng):
    """The old power station: a tall boiler house and the turbine hall under its barrel roof. Its two chimneys came down long ago."""
    x, d = -6.35,17.4
    by.reserve(x+.2,d+.4,5.,4.6)
    f = Frame('Nordkraft',x,d,by.ground(x,d)-.05,-9.)
    f.box(-1.,.2,1.65,1.9,2.6,3.3,'Beton')
    f.box(-.9,.5,3.5,1.3,1.5,.5,'Beton')
    f.box(-1.,.2,3.33,1.98,2.68,.07,'Zink')
    for a,t,k in ((0.,1.9,4),(90.,2.6,5)):
        e = f.child(-1.,.2,0.,a).child(0.,-(2.6 if a == 0. else 1.9)*.5)
        for i in range(k):
            panel(e,((i+.5)/k-.5)*t,-.01,1.75,.2,2.5,vindue[(3,5,2,4,3)[i]])
            for z in (.95,1.45,1.95,2.45):
                e.box(((i+.5)/k-.5)*t,-.012,z,.2,.012,.03,'Beton')
    w, l, n = 2.1, 3.6, 12
    f.box(1.05,.6,.8,w,l,1.6,'Tegl rød')
    arch = [(1.05+w*.52*cos(pi*i/n),1.6+.62*sin(pi*i/n)) for i in range(n+1)]
    for (p,q),(r,s) in zip(arch,arch[1:]):
        f.face([(p,-1.28,q),(p,2.48,q),(r,2.48,s),(r,-1.28,s)],'Zink')
    skive(f,arch,-1.22,'Beton')
    for i in range(5):
        u = (i-2)*.36
        panel(f,1.05+u,-1.24,1.05+.5*(.42-abs(u)*.36),.22,1.5+(.42-abs(u)*.36),vindue[(3,5,5,5,3)[i]])
    f.light('Nordkraft',(1.2,-2.4,.4),16.,.3,'ffd6a0',(.6,-1.2,1.6))


# --- The castle and the old town ----------------------------------------------------------------

def floej(f, w, l, n, rng, h=.5, bindingsvaerk=(), kviste=3):
    """A wing of the castle: thick white walls, small windows, a red tiled roof. bindingsvaerk lists the sides with timber."""
    top = n*h
    f.box(0.,0.,top*.5-.1,w,l,top+.2,'Puds hvid')
    for a,m,t in ((0.,l,w),(90.,w,l),(180.,l,w),(-90.,w,l)):
        e, k = f.child(0.,0.,0.,a).child(0.,-m*.5), max(1,round(t/.46))
        for j in range(n):
            for i in range(k):
                x, z = ((i+.5)/k-.5)*(t-.06), (j+.55)*h
                panel(e,x,-.006,z,.17,.23,'Bindingsværk' if a in bindingsvaerk else 'Hvid')
                panel(e,x,-.012,z,.12,.18,vindue[rng.choice((2,3,3,4,5,1))])
        if a in bindingsvaerk:
            for i in range(2*k+1):
                e.box((i/(2*k)-.5)*(t-.04),-.012,top*.5,.034,.024,top,'Bindingsværk')
            for z in (.02,h*.96,h*1.06,top-.02):
                e.box(0.,-.014,z,t,.028,.036,'Bindingsværk')
            for i in (0,2*k-1):
                a0, b0 = [(q/(2*k)-.5)*(t-.04) for q in (i,i+1)]
                e.beam((a0,-.014,h*1.08),(b0,-.014,top-.04),.03,.024,'Bindingsværk')
    rise, b = .62*l, l*.5+.06
    f.child(0.,0.,0.,90.).prism([(-b,top),(b,top),(0.,top+rise)],-w*.5-.05,w+.1,'Tagtegl')
    for s in (-1,1):
        f.face([(s*(w*.5+.054),-s*l*.46,top),(s*(w*.5+.054),s*l*.46,top),(s*(w*.5+.054),0.,top+rise*.9)],'Puds hvid')
    for i in range(kviste):
        x = ((i+.5)/kviste-.5)*w*.86
        for s in (-1,1):
            f.box(x,s*l*.29,top+rise*.42,.2,.22,.22,'Puds hvid')
            f.child(x,s*l*.29).prism([(-.14,top+rise*.42+.11),(.14,top+rise*.42+.11),(0.,top+rise*.42+.24)],-.15,.3,'Tagtegl')
            panel(f.child(x,s*(l*.29+.112),0.,0. if s < 0 else 180.),0.,0.,top+rise*.42,.12,.13,rude(rng,True))
    for u in (-.32,.3):
        f.box(u*w,0.,top+rise+.04,.15,.17,.34,'Tegl rød')
        f.box(u*w,0.,top+rise+.22,.19,.21,.04,'Hvid')


def vold(f, a, b, z, n=28):
    """A grass rampart: a rounded rectangle with sloping sides."""
    def ring(p, q, h):
        out = []
        for i in range(n):
            c, s = cos(2*pi*(i+.5)/n), sin(2*pi*(i+.5)/n)
            out.append((p*abs(c)**.5*(1. if c > 0. else -1.),q*abs(s)**.5*(1. if s > 0. else -1.),h))
        return out
    low, mid, top = ring(a,b,-.02), ring(a-.5,b-.5,z*.86), ring(a-.68,b-.68,z)
    for p,q in ((low,mid),(mid,top)):
        for i in range(n):
            f.face([p[i],p[(i+1)%n],q[(i+1)%n],q[i]],'Græs')
    f.face(top,'Græs')


def slot(rng):
    """Aalborghus on its ramparts: whitewashed towards the harbour, red timber around the courtyard."""
    x, d, turn = 4.85, 11.2, -8.
    vold(Frame('Continuous park',x,d,0.,turn),3.05,3.3,.5)
    f = Frame('Aalborghus Slot',x,d,.5,turn)
    f.box(.1,.1,.012,2.6,2.5,.024,'Fliser')
    floej(f.child(0.,-1.72),4.1,.92,2,rng,.45,(180.,),4)
    floej(f.child(-1.6,.2,0.,90.),2.9,.86,2,rng,.52,(0.,),3)        # its front looks right, into the courtyard
    floej(f.child(.05,2.2),4.1,.95,2,rng,.68,(0.,90.),4)
    f.box(1.8,.2,.45,.3,2.8,.9,'Puds hvid')
    f.child(1.8,.2,0.,0.).prism([(-.2,.9),(.2,.9),(0.,1.04)],-1.4,2.8,'Tagtegl')
    drej(f.child(1.75,-1.72),[(0.,.34),(1.35,.34)],'Puds hvid',8)
    drej(f.child(1.75,-1.72),[(1.35,.4),(1.42,.4),(1.95,.02)],'Tagtegl',8)
    f.light('Aalborghus Slot',(-1.2,-3.1,.1),17.,.25,'ffd9a2',(-.8,-2.1,.9))
    f.light('Aalborghus Slot',(1.4,-3.2,.1),17.,.25,'ffd9a2',(1.,-2.1,.9))
    f.light('Aalborghus Slot',(.2,.2,.9),12.,.2,'ffc98a',(.2,1.5,1.1))
    t = Frame('Aalborghus • Træer',x,d,0.,turn)
    for a,b,h in ((-2.5,-2.7,1.15),(2.5,-2.75,1.2),(2.75,-1.2,1.25),(2.8,.6,1.3),(2.7,2.3,1.3),(-2.8,1.4,1.3),(-2.7,2.8,1.3)):
        trae(t.child(a,b,.1),'Lind' if a > 0. else 'Bøg',h,.6*h,rng,7)
    by.reserve(x,d+.2,6.4,6.8,radians(turn))


def jens_bang(rng):
    """The merchant's stone house of 1624: five storeys of brick and sandstone below three pointed gables."""
    x, d = 3.75, 17.6
    by.reserve(x,d,2.9,2.1,radians(-8.))
    f = Frame('Jens Bangs Stenhus',x,d,by.ground(x,d)-.04,-8.)
    w, l, h = 2.4, 1.4, .4
    top = 5*h
    f.box(0.,0.,top*.5,w,l,top,'Tegl rød')
    for a,m,t in ((0.,l,w),(90.,w,l),(-90.,w,l)):
        e, k = f.child(0.,0.,0.,a).child(0.,-m*.5), round(t/.3)
        for j in range(5):
            e.box(0.,-.012,(j+1)*h,t+.03,.04,.045,'Tegl lys')
            for i in range(k):
                xx = ((i+.5)/k-.5)*(t-.04)
                panel(e,xx,-.006,(j+.5)*h,.2,.29,'Tegl lys')
                panel(e,xx,-.012,(j+.5)*h,.13,.22,rude(rng,j == 0))
    f.child(0.,0.,0.,90.).prism([(-l*.5-.03,top),(l*.5+.03,top),(0.,top+.72)],-w*.5,w,'Tagtegl')
    side = [(.37,0.),(.37,.16),(.28,.22),(.29,.36),(.19,.44),(.19,.58),(.1,.66),(.08,.8),(0.,.98)]
    for i in (-1,0,1):
        g = f.child(.79*i,-l*.5+.02,top)
        outline = side+[(-a,z) for a,z in side[-2::-1]]
        g.prism(outline,-.05,.1,'Tegl lys')
        skive(g,[(a*.8,.02+z*.88) for a,z in outline],-.056,'Tegl rød')
        g.prism([(-.33,.0),(.33,.0),(0.,.66)],.05,.62,'Tagtegl')
        for z,q in ((.17,.15),(.42,.1)):
            for s in (-1,1):
                panel(g,s*q*.5 if z > .2 else s*.12,-.06,z,.09,.14,rude(rng,True))
        g.lump(0.,0.,1.02,.03,.03,.04,'Tegl lys',n=6)
    f.light('Jens Bangs Stenhus',(0.,-2.,.3),12.,.2,'ffd29a',(0.,-.6,1.7))


def budolfi(rng):
    """The cathedral: a white tower with clocks below the dark Baroque spire. The choir points east, to the left."""
    x, d = 6.05, 19.
    by.reserve(x-1.4,d+.1,4.4,2.,radians(-10.))
    f = Frame('Budolfi Kirke',x,d,by.ground(x,d)-.05,-10.)
    w = .86
    f.box(0.,0.,.25,w,w,.5,'Puds hvid')
    hall, f = f, f.child(0.,0.,.45)
    f.box(0.,0.,1.05,w,w,2.1,'Puds hvid')
    for z,q in ((.9,.05),(1.5,.05),(2.08,.13)):
        f.box(0.,0.,z,w+q,w+q,.06,'Hvid')
    for a in (0.,90.,-90.):
        e = f.child(0.,0.,0.,a).child(0.,-w*.5)
        runde(e,0.,-.012,1.8,.17,'Guld',16)
        runde(e,0.,-.018,1.8,.145,'Marineblå',16)
        e.beam((0.,-.022,1.8),(.05,-.022,1.9),.018,.006,'Guld')
        e.beam((0.,-.022,1.8),(-.08,-.022,1.77),.018,.006,'Guld')
        for s in (-1,1):
            panel(e,s*.17,-.008,1.2,.13,.38,'Vindue 1')
    drej(f,[(2.1,.62),(2.18,.62),(2.32,.5),(2.42,.33),(2.52,.29)],'Spir',8)
    drej(f,[(2.52,.23),(2.86,.23)],'Hvid',8)
    for i in range(8):
        e = f.child(0.,0.,0.,45.*i)
        panel(e,0.,-.217,2.69,.1,.24,'Vindue 4')
    drej(f,[(2.86,.32),(2.9,.32),(2.95,.24),(3.06,.33),(3.18,.35),(3.31,.26),(3.42,.14),(3.47,.12)],'Spir',8)
    drej(f,[(3.47,.1),(3.66,.1)],'Hvid',8)
    drej(f,[(3.66,.15),(3.69,.15),(3.72,.1),(3.8,.155),(3.88,.15),(3.98,.08),(4.06,.045),(4.72,.012)],'Spir',8)
    f.lump(0.,0.,4.72,.05,.05,.05,'Guld',n=8)
    f.beam((-.1,0.,4.86),(.1,0.,4.86),.05,.02,'Guld')
    f.tube((0.,0.,4.72),(0.,0.,4.9),.01,'Guld',n=4)
    g = hall.child(-1.85,.05)                                       # nave, aisles and choir
    g.box(0.,0.,.5,2.9,1.15,1.,'Puds hvid')
    g.child(0.,0.,0.,90.).prism([(-.62,1.),(.62,1.),(0.,1.72)],-1.45,2.9,'Tagtegl')
    prisme(g,[(-1.45,-.42),(-1.45,.42),(-1.8,.26),(-1.8,-.26)][::-1],0.,.95,'Puds hvid')
    for i in range(6):
        panel(g,(i-2.5)*.46,-.584,.56,.15,.56,'Vindue 3')
        g.box((i-3)*.46,-.6,.42,.07,.1,.84,'Hvid')
    f.light('Budolfi',(.9,-1.5,.3),24.,.25,'ffe0b0',(0.,0.,1.7))
    f.light('Budolfi',(-.7,-1.3,1.2),20.,.2,'ffdca8',(0.,-.2,2.9))


def aalborgtaarnet():
    """The lattice tower of 1933 on its wooded hill, a restaurant at its head."""
    b, h, steel = city_parts(), 1., '8d9aa3'
    rows = [(0.,.115),(.14,.09),(.28,.07),(.42,.055),(.56,.045),(.7,.038),(.8,.036)]
    for (p,r),(q,s) in zip(rows,rows[1:]):
        for k in range(3):
            a, e = 2*pi*k/3+.5, 2*pi*(k+1)/3+.5
            b.tube((r*cos(a),r*sin(a),p),(s*cos(a),s*sin(a),q),.0085,steel,n=4)
            b.tube((r*cos(a),r*sin(a),p),(s*cos(e),s*sin(e),q),.0045,steel,n=3)
            b.tube((r*cos(e),r*sin(e),p),(s*cos(a),s*sin(a),q),.0045,steel,n=3)
            b.tube((s*cos(a),s*sin(a),q),(s*cos(e),s*sin(e),q),.0045,steel,n=3)
    b.vertical(0.,0.,.8,.83,.05,steel,.098,n=12)
    b.vertical(0.,0.,.83,.875,.092,'amber',.092,n=12)
    b.vertical(0.,0.,.875,.895,.104,'eef0ee',.098,n=12)
    b.vertical(0.,0.,.895,.92,.04,'eef0ee',.036,n=8)
    b.vertical(0.,0.,.92,1.06,.006,'eef0ee',.003,n=4)
    b.block(0.,0.,1.06,.018,.018,.018,bd._spark('ff4a30',9.))
    return b


# --- The bridges ---------------------------------------------------------------------------------

def broen(rng):
    """The road bridge of 1933: haunched steel girders on granite piers, a bascule between four small towers."""
    (a,b), (c,e) = bro_a, bro_b
    n = hypot(c-a,e-b)
    f = Frame('Limfjordsbroen',a,b,0.,degrees(atan2(e-b,c-a)))
    def top(s):
        return .3+.92*sin(pi*min(1.,max(0.,s/n)))**.85
    west = 1.36                             # half the width between the railings
    profile = [(-west-.06,-.2),(-west-.06,.05),(-1.1,.05),(-1.1,.03),(-.84,.03),(-.84,0.),(.84,0.),(.84,.03),(1.1,.03),(1.1,.05),(west+.06,.05),(west+.06,-.2),(-west-.06,-.2)]
    finish_ = ('Brogrøn','Fliser','Fliser','Cykelsti','Granit','Asfalt','Granit','Cykelsti','Fliser','Fliser','Brogrøn','Beton mørk')
    m = 56
    for i in range(m):
        s, t = n*i/m, n*(i+1)/m
        for (y,z),(p,q),mat in zip(profile,profile[1:],finish_):
            f.face([(s,y,top(s)+z),(t,y,top(t)+z),(t,p,top(t)+q),(s,p,top(s)+q)],mat)
        if i%2:
            for y in (-.42,.42):
                f.box((s+t)*.5,y,top((s+t)*.5)+.004,.2,.022,.008,'Hvid')
        f.box((s+t)*.5,0.,top((s+t)*.5)+.004,.4,.03,.008,'Hvid')
    f.box(-.1,0.,.22,.2,1.68,.2,'Asfalt')   # sill under the street
    support = [0.,.148,.296,.444,.556,.704,.852,1.]
    for i,(p,q) in enumerate(zip(support,support[1:])):
        for y in (-1.2,1.2):                # the girders are deepest over the piers
            for k in range(10):
                pts = []
                for u in (k/10,(k+1)/10):
                    s = n*(p+(q-p)*u)
                    pts.append((s,top(s)-.2,top(s)-.3-(.42 if i != 3 else .22)*(2.*u-1.)**2))
                (s,z,w), (t,g,h) = pts
                for o,k_ in ((-.06,1),(.06,-1)):
                    f.face([(s,y+o,w),(t,y+o,h),(t,y+o,g),(s,y+o,z)][::k_],'Brogrøn')
                f.face([(s,y-.06,w),(s,y+.06,w),(t,y+.06,h),(t,y-.06,h)],'Brogrøn')
                if k:
                    for o in (-.066,.066):
                        f.box(s,y+o,(z+w)*.5,.022,.012,z-w-.02,'Beton mørk')
    for t in support[1:-1]:
        s, klap = n*t, t in (.444,.556)
        r, half, high = (.5,1.95,top(s)-.24) if klap else (.2,1.42,top(s)-.7)
        prisme(f,[(s-r,-half+r),(s-.4*r,-half),(s+.4*r,-half),(s+r,-half+r),(s+r,half-r),(s+.4*r,half),(s-.4*r,half),(s-r,half-r)],sea-.6,high,'Granit')
        f.box(s,0.,high+.03,2.*r+.1,2.*half-.1,.07,'Beton')
        if not klap:
            continue
        for side in (-1,1):                 # control towers
            g = f.child(s,side*1.68,high+.06)
            z = top(s)-high
            g.box(0.,0.,.5*(z+1.),.44,.44,z+1.,'Tegl lys')
            g.box(0.,0.,z+.05,.52,.52,.06,'Granit')
            g.box(0.,0.,z+1.02,.52,.52,.06,'Kobber')
            for k in range(4):
                e_ = g.child(0.,0.,0.,90.*k)
                panel(e_,0.,-.226,z+.76,.3,.3,'Vindue 5')
                for x in (-.05,.05):
                    e_.box(x,-.23,z+.76,.02,.012,.3,'Kobber')
                panel(e_,0.,-.226,z+.32,.09,.2,'Vindue 1')
            drej(g,[(z+1.05,.42),(z+1.12,.38),(z+1.38,.12),(z+1.44,.12)],'Kobber',4)
            drej(g,[(z+1.44,.05),(z+1.62,.008)],'Kobber',6)
    s = n*.5
    for y in (-1.,1.):                      # the joint of the two leaves
        f.box(s,.55*y,top(s)+.006,.05,1.5,.012,'Jern')
    for t in (.41,.59):                     # barriers
        for y in (-1.02,1.02):
            z = top(n*t)
            f.box(n*t,y,z+.17,.06,.06,.3,'Rød')
            for i in range(7):
                f.box(n*t+(.03 if t < .5 else -.03),y,z+.34+.09*i,.03,.03,.09,'Rød' if i%2 else 'Hvid')
            f.lump(n*t,y,z+.36,.035,.035,.035,'Rødt lys',n=5,bands=2)
    posts = round(n/.4)
    for side in (-1,1):
        y = side*(west-.01)
        for i in range(posts):
            s, t = n*i/posts, n*(i+1)/posts
            f.tube((s,y,top(s)+.05),(s,y,top(s)+.3),.011,'Brogrøn',n=4)
            for z in (.12,.21,.3):
                f.tube((s,y,top(s)+z),(t,y,top(t)+z),.013 if z > .25 else .006,'Brogrøn',n=4)
        for i in range(10):
            s = n*(i+.5)/10
            if .43 < s/n < .57:
                continue
            z = top(s)+.05
            f.tube((s,y,z),(s,y,z+.98),.018,'Jern',.012,n=5)
            f.tube((s,y,z+.96),(s,y-side*.26,z+1.02),.01,'Jern',n=4)
            f.lump(s,y-side*.27,z+.99,.045,.045,.03,'Lanterne',n=6)
            if i%3 == (1 if side > 0 else 0):
                f.light('Limfjordsbroen',(s,y-side*.3,z+.9),8.,.1,'ffc684',(s,0.,z))
    v = Frame('Limfjordsbroen • Trafik',a,b,0.,degrees(atan2(e-b,c-a)))
    busy = []
    for _ in range(90):
        s, side, lane = rng.uniform(.02,.97)*n, rng.choice((-1,1)), rng.choice((.21,.63))
        if len(busy) == 19 or any(q == (side,lane) and abs(s-t) < 1.1 for t,q in busy):
            continue
        busy.append((s,(side,lane)))
        g = v.child(s,side*lane,top(s)+.004,180. if side > 0 else 0.)
        if len(busy) in (3,11):
            bus(g,1.35,('Gul','Hvid')[len(busy)//11])
        else:
            bil(g,.52,rng.choice(('Hvid','Zink','Rød','Blå','Marineblå','Sort','Gul','Lyseblå')),rng.random() < .2)
    for _ in range(13):
        s, side = rng.uniform(.03,.97)*n, rng.choice((-1,1))
        cyklist(v.child(s,side*.97,top(s)+.035,180. if side > 0 else 0.),rng)
    for _ in range(13):
        s, side = rng.uniform(.03,.97)*n, rng.choice((-1,1))
        for k in range(rng.choice((1,1,2))):
            person(v.child(s+.14*k,side*1.23,top(s)+.055,rng.choice((90.,-90.))),rng)


def gitter(f, l, h, w, felter, mat='Zink'):
    """One lattice span along x: two trusses, their portals and the track between them."""
    for y in (-w*.5,w*.5):
        for z in (0.,h):
            f.tube((0.,y,z),(l,y,z),.032,mat,n=4)
        for i in range(felter+1):
            x = l*i/felter
            f.tube((x,y,0.),(x,y,h),.018,mat,n=4)
            if i < felter:
                f.tube((x,y,0.),(x+l/felter,y,h),.013,mat,n=3)
                f.tube((x,y,h),(x+l/felter,y,0.),.013,mat,n=3)
    for i in range(felter+1):
        x = l*i/felter
        f.tube((x,-w*.5,h),(x,w*.5,h),.014,mat,n=3)
        f.tube((x,-w*.5,-.02),(x,w*.5,-.02),.02,mat,n=3)
    f.box(l*.5,0.,.02,l,w*.5,.03,'Beton mørk')
    for y in (-.09,.09):
        f.box(l*.5,y,.05,l,.018,.03,'Stål')


def jernbanebroen(rng):
    """The railway bridge of 1938: nine lattice spans with a bascule in the middle, and the footway beside the track."""
    a, b, c, e = 15.7,.2,22.3,-13.2
    n = hypot(c-a,e-b)
    f = Frame('Jernbanebroen',a,b,.42,degrees(atan2(e-b,c-a)))
    l = n/9
    for i in range(9):
        gitter(f.child(l*i+.04,0.),l-.08,.62,.6,5)
        f.box(l*(i+.5),.5,.02,l,.3,.04,'Trædæk')
        f.tube((l*i,.64,.26),(l*(i+1),.64,.26),.01,'Hvid',n=4)
        for k in range(4):
            f.tube((l*(i+k/4),.64,.03),(l*(i+k/4),.64,.26),.008,'Hvid',n=4)
        if i:
            klap = i in (4,5)
            f.box(l*i,.08,(-.06+sea-.42-.6)*.5,.5 if klap else .26,1.3,.5+.42+.6-.06-.0,'Granit')
    for s,k in ((4.*l,1.),(5.*l,-1.)):      # portal and counterweight of the bascule
        for y in (-.36,.36):
            f.tube((s,y,0.),(s-.12*k,y,1.45),.04,'Zink',n=5)
        f.box(s-.2*k,0.,1.42,.42,.8,.26,'Beton mørk')
    f.box(4.*l,.95,.55,.34,.34,1.1,'Tegl rød')
    drej(f.child(4.*l,.95),[(1.1,.3),(1.36,.02)],'Kobber',4)
    t = f.child(2.05*l,0.,.07)
    for i in range(3):                      # a regional train on its way into town
        g = t.child(1.42*i,0.)
        g.box(0.,0.,.2,1.36,.34,.3,'Rød')
        g.box(0.,0.,.37,1.32,.28,.05,'Zink')
        for s in (-1,1):
            q = g.child(0.,s*.172,0.,0. if s < 0 else 180.)
            panel(q,0.,-.002,.25,1.22,.12,'Vindue 4')
            q.box(0.,0.,.1,1.34,.01,.035,'Hvid')


# --- Boats -----------------------------------------------------------------------------------

def skrog(f, l, bredde, farve, stribe, spring=1., spejl=False, daek='Eg'):
    """Swept hull along x with a sheer stripe, a gunwale and an inboard side."""
    last = None
    for u,b,h in ((-.49,.72 if spejl else .3,.97),(-.4,.9 if spejl else .66,.87),(-.2,.99,.8),(0.,1.,.76),
                  (.2,.9,.82),(.36,.64,.97),(.46,.27,1.14),(.512,.013,1.34)):
        r, top = bredde*.5*b, h*spring*l*.143
        rails = ((.0,-.11*l),(.72,-.035*l),(.95,.4*top),(1.02,.88*top),(1.05,top),(.9,top),(.86,.76*top))
        flanks = [[((u*.98 if j < 2 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j,tone in enumerate(('Bundmaling',farve,farve,stribe,stribe,'Træ')):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],daek)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],farve)
        last = flanks


def dug(f, a, b, c, bug, mat, n=4, stribe=None):
    """A bellied triangular sail between tack a, clew b and head c."""
    rows = []
    for j in range(n+2):
        t = j/(n+1.)
        row = []
        for i in range(n+1):
            u = i/n
            p = [a[k]+(b[k]-a[k])*u*(1.-t)+(c[k]-a[k])*t for k in range(3)]
            q = sin(pi*u)*(1.-t)*sin(pi*min(1.,.3+.7*t))
            row.append(tuple(p[k]+bug[k]*q for k in range(3)))
        rows.append(row)
    for j,(low,up) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            f.face([low[i],low[i+1],up[i+1],up[i]],stribe if stribe and j in (1,2) else mat)


def sejlbaad(f, l, farve, bov=1., sejl_oppe=True):
    """A yacht. bov is the side on which the sails belly out."""
    skrog(f,l,.29*l,'Hvid',farve,.85,True)
    f.box(-.02*l,0.,.13*l,.36*l,.17*l,.06*l,'Hvid')
    f.box(0.,0.,.135*l,.27*l,.176*l,.026*l,'Glas')
    m = 1.32*l
    f.tube((.08*l,0.,.1*l),(.08*l,0.,m),.01*l,'Stål',.006*l,n=4)
    f.tube((.08*l,0.,.23*l),(-.4*l,.06*l*bov,.25*l),.012*l,'Stål',n=4)
    if not sejl_oppe:
        f.tube((.06*l,0.,.27*l),(-.36*l,.05*l*bov,.285*l),.026*l,farve,n=5)
        for x in (.5,-.48):
            f.tube((.08*l,0.,.98*m),(x*l,0.,.13*l),.004*l,'Stål',n=3)
        return
    dug(f,(.06*l,0.,.27*l),(-.39*l,.07*l*bov,.28*l),(.07*l,0.,.99*m),(0.,.09*l*bov,0.),'Sejldug',4,farve)
    dug(f,(.5*l,0.,.17*l),(.02*l,.13*l*bov,.24*l),(.1*l,0.,.9*m),(0.,.08*l*bov,0.),'Sejldug',4)
    person(f.child(-.3*l,.03*l,.12*l),Random(round(100*l)),.17*l)


def skonnert(f, l):
    """Prinses Juliana, a white two-masted schooner of 1931 with her sails furled."""
    skrog(f,l,.22*l,'Hvid','Marineblå',.9)
    for x,w in ((-.27,.15),(-.02,.18),(.24,.08)):
        f.box(x*l,0.,.15*l,w*l,.11*l,.055*l,'Hvid')
        f.box(x*l,0.,.18*l,(w+.02)*l,.125*l,.008*l,'Eg')
        for s in (-1,1):
            panel(f.child(x*l,s*.0555*l,0.,0. if s < 0 else 180.),0.,-.002,.152*l,w*.8*l,.024*l,'Vindue 5')
    f.tube((.46*l,0.,.15*l),(.7*l,0.,.21*l),.011*l,'Eg',.006*l,n=5)
    for x,h in ((.19,.74),(-.14,.8)):
        f.tube((x*l,0.,.05*l),(x*l,0.,h*l),.013*l,'Eg',.006*l,n=6)
        for s in (-1,1):
            for o in (-.05,-.01):
                f.tube((x*l,0.,.62*h*l),((x+o)*l,s*.1*l,.12*l),.0028*l,'Sort',n=3)
        f.tube((x*l,0.,.24*l),((x-.27)*l,0.,.26*l),.009*l,'Eg',n=4)
        f.tube(((x-.01)*l,0.,.265*l),((x-.25)*l,0.,.285*l),.021*l,'Sejldug',n=6)
    for a,b in (((.19,.71),(.69,.21)),((.19,.52),(.5,.15)),((-.14,.77),(.19,.71)),((-.14,.77),(-.47,.13))):
        f.tube((a[0]*l,0.,a[1]*l),(b[0]*l,0.,b[1]*l),.0028*l,'Sort',n=3)
    f.tube((.3*l,0.,.2*l),(.66*l,0.,.215*l),.014*l,'Sejldug',n=5)


def rutebaad(f, l, farve='Blå'):
    """An excursion boat with an open sun deck."""
    skrog(f,l,.24*l,'Hvid',farve,.9)
    f.box(-.04*l,0.,.15*l,.7*l,.19*l,.1*l,'Hvid')
    f.box(-.04*l,0.,.205*l,.74*l,.21*l,.012*l,farve)
    for s in (-1,1):
        g = f.child(-.04*l,s*.095*l,0.,90.+90.*s)
        for i in range(12):
            panel(g,(i/11-.5)*.64*l,-.004*l,.155*l,.042*l,.05*l,vindue[(3,5,4)[i%3]])
        f.box(-.12*l,s*.1*l,.25*l,.56*l,.005*l,.005*l,'Stål')
    f.box(.2*l,0.,.25*l,.13*l,.15*l,.08*l,'Hvid')
    panel(f.child(.267*l,0.,0.,90.),0.,-.003*l,.262*l,.13*l,.04*l,'Glas')
    f.tube((.17*l,0.,.29*l),(.16*l,0.,.42*l),.006*l,'Hvid',n=4)
    f.lump(.16*l,0.,.42*l,.01*l,.01*l,.01*l,'Hvidt lys',n=5,bands=2)
    r = Random(3)
    for i in range(10):
        person(f.child(-.36*l+.05*l*i,r.uniform(-.06,.06)*l,.212*l,r.uniform(0.,360.)),r,.085*l)


def coaster(f, l):
    """A coaster with her bridge aft, two deck cranes and closed hatches."""
    skrog(f,l,.18*l,'Marineblå','Hvid',.66,True,'Beton mørk')
    for x in (-.14,.04,.22):
        f.box(x*l,0.,.085*l,.155*l,.115*l,.035*l,'Kobber')
        for i in range(5):
            f.box((x+(i/4-.5)*.14)*l,0.,.105*l,.006*l,.118*l,.008*l,'Beton')
    for x,z,w,b,h in ((-.36,.12,.15,.135,.09),(-.37,.185,.12,.125,.045),(-.362,.228,.085,.15,.042)):
        f.box(x*l,0.,z*l,w*l,b*l,h*l,'Hvid')
        f.box(x*l,0.,(z+h*.5)*l,(w+.012)*l,(b+.012)*l,.005*l,'Beton')
        for s in (-1,1):
            g = f.child(x*l,s*(b*.5*l+.004),0.,0. if s < 0 else 180.)
            for i in range(5):
                panel(g,(i/4-.5)*w*.78*l,0.,z*l,.013*l if z < .2 else .02*l,.016*l if z < .2 else .024*l,vindue[(3,5,2,4,3)[i]])
    panel(f.child(-.318*l,0.,0.,90.),0.,0.,.232*l,.13*l,.022*l,'Glas')
    f.box(-.42*l,0.,.25*l,.045*l,.05*l,.07*l,'Rød')
    f.box(-.42*l,0.,.27*l,.047*l,.052*l,.014*l,'Hvid')
    f.tube((-.37*l,0.,.25*l),(-.37*l,0.,.36*l),.004*l,'Hvid',n=5)
    f.tube((.42*l,0.,.1*l),(.42*l,0.,.24*l),.005*l,'Hvid',n=5)
    for x in (-.05,.13):
        f.tube((x*l,.045*l,.07*l),(x*l,.045*l,.2*l),.009*l,'Gul',n=7)
        f.tube((x*l,.045*l,.19*l),((x+.13)*l,.01*l,.235*l),.006*l,'Gul',n=5)


def jolle(f, l, farve, rng, fisker=True):
    """A clinker dinghy with an outboard, or with somebody at the oars."""
    skrog(f,l,.36*l,farve,'Hvid',1.05,True)
    for x in (-.22,.08):
        f.box(x*l,0.,.1*l,.07*l,.3*l,.02*l,'Eg')
    f.box(-.51*l,0.,.13*l,.07*l,.08*l,.14*l,'Sort')
    if fisker:
        person(f.child(-.2*l,0.,.1*l,rng.uniform(0.,360.)),rng,.26*min(1.2,l))


def kajak(f, l, rng):
    f.lump(0.,0.,.01,.5*l,.075*l,.05*l,rng.choice(('Orange','Rød','Gul','Turkis')),n=8,bands=5)
    f.tube((0.,0.,.03*l),(.02*l,0.,.26*l),.055*l,rng.choice(('Hvid','Blå','Rød')),n=6)
    f.lump(.02*l,0.,.31*l,.04*l,.04*l,.05*l,'Hud',n=6,bands=2)
    f.tube((.06*l,-.36*l,.1*l),(.06*l,.36*l,.27*l),.009*l,'Sort',n=4)
    for s in (-1,1):
        f.box(.06*l,s*.35*l,(.185+.082*s)*l,.02*l,.1*l,.05*l,'Gul')


def boeje(f, h, farve):
    drej(f,[(-.1*h,.24*h),(.08*h,.24*h),(.14*h,.12*h),(.8*h,.05*h)],farve,8)
    f.lump(0.,0.,.9*h,.08*h,.08*h,.09*h,'Rødt lys' if farve == 'Rød' else 'Grønt lys',n=6)


# Everything under way as (x, d, heading, length, strength of the wake).
rute = -7.4, -17.4, 172., 3.3, 1.
sejlere = ((-.6,-12.6,152.,1.95,'Blå'),(2.7,-19.6,28.,2.3,'Rød'),(-12.6,-12.8,24.,1.9,'Turkis'),(-3.4,-23.4,160.,2.2,'Marineblå'),(-17.6,-20.6,155.,2.3,'Rød'),
           (12.7,-14.2,20.,1.9,'Blå'),(16.6,-9.4,158.,1.6,'Orange'))
koelvand = [rute]+[(x,d,yaw,.8*l,.45) for x,d,yaw,l,_ in sejlere]+[(6.1,-24.2,205.,1.05,.8)]


def flaade(rng):
    f = Frame('Limfjorden • Både')
    rutebaad(f.child(*rute[:2],sea+.03,rute[2]),rute[3])
    for i,(x,d,yaw,l,farve) in enumerate(sejlere):
        sejlbaad(f.child(x,d,sea+.02,yaw),l,farve,1. if yaw > 90. else -1.)
    jolle(f.child(6.1,-24.2,sea+.02,205.),1.05,'Blå',rng)
    for x,d,yaw in ((1.,-26.3,170.),(.1,-27.2,160.),(-1.,-26.6,175.),(-9.8,-26.8,20.),(-10.9,-26.1,12.),(3.,-9.8,100.)):
        kajak(f.child(x,d,sea+.02,yaw),.95,rng)
    skonnert(Frame('Prinses Juliana',14.55,-2.55,sea+.03,227.),4.9)
    for x,d,farve in ((-5.2,-20.6,'Grøn'),(5.,-14.6,'Rød'),(-13.8,-24.4,'Grøn'),(15.,-15.8,'Rød')):
        boeje(f.child(x,d,sea),.62,farve)


def maager(rng):
    f = Frame('Måger')
    for i in range(26):
        x, d, z = ((rng.uniform(-9.,6.),rng.uniform(-30.,-20.),rng.uniform(.5,2.4)) if i < 12 else (rng.uniform(-6.,5.),rng.uniform(-9.,-3.),rng.uniform(1.,3.6)) if i < 20
                   else (rng.uniform(-16.,14.),rng.uniform(-16.,-6.),rng.uniform(1.,4.)))
        g, lift, k = f.child(x,d,z,rng.uniform(0.,360.)), rng.uniform(-.03,.08), .8
        g.lump(0.,0.,0.,.085*k,.03*k,.032*k,'Hvid',n=5)
        for s in (-1,1):
            g.face([(.045*k,s*.02*k,.01),(.02*k,s*.13*k,.02+lift),(-.03*k,s*.13*k,.02+lift),(-.045*k,s*.02*k,.01)][::s],'Hvid')
            g.face([(.02*k,s*.13*k,.02+lift),(-.05*k,s*.27*k,.01+.6*lift),(-.03*k,s*.13*k,.02+lift)][::s],'Zink')


# --- The Limfjord -------------------------------------------------------------------------------

def vand():
    """Fjord water with lanes of wind, the wakes of the boats and a path of light under the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.13),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('12505f')
    ramp.color_ramp.elements[1].color = color('2e7d8b')
    def field(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    def math(op, a, b):
        node = add('ShaderNodeMath')
        node.operation = op
        for socket,v in zip(node.inputs,(a,b)):
            if isinstance(v,float):
                socket.default_value = v
            else:
                link(v,socket)
        return node
    mix = add('ShaderNodeMixRGB')
    link(field('Vind'),mix.inputs[0])
    link(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('7db4c2')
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
    # The sun sets on one side and rises on the other. Each has a path of its own.
    parts = []
    for label,share in (('Aften',dict(evening=1.3,dusk=.14)),('Morgen',dict(dawn=.8))):
        node = math('MULTIPLY',field(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        parts.append(node.outputs[0])
    link(math('MULTIPLY',math('ADD',*parts).outputs[0],grain((2.4,2.4,1.),.5,.67)).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f2fbfa')
    link(math('MULTIPLY',field('Skum'),grain((5.2,5.2,1.),.2,.6)).outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    fields = {'Skum':[],'Vind':[],'Aften':[],'Morgen':[]}
    near = [(-40.,-33.),(-14.,-33.),(-8.,-38.6),(4.4,-38.8),(9.,-32.6),(14.,-31.6),(18.,-23.6),(22.5,-15.6),(29.,-7.),(40.,3.)]     # below the quays of the north side
    def swell(i, j):
        x = -31.+64.*i/190.
        a, b = across(near,x), across(syd,x)+1.1
        d = a+(b-a)*(j/150.)**.92
        roll = .7*sin(.746*x+.681*d)+.4*cos(1.413*x-.841*d)
        froth = 0.
        for p,q,yaw,l,power in koelvand:
            c, s = cos(radians(yaw)), sin(radians(yaw))
            back, side = -((x-p)*c+(d-q)*s)-.2*l, abs((d-q)*c-(x-p)*s)
            if back > -.6*l and side < 2.*l:
                k = max(0.,back)
                rim = exp(-((side-.13*l-.2*k)/(.07+.03*k))**2)*(back > 0. or side > .1*l)
                froth = max(froth,power*(rim+.9*exp(-(side/(.1*l+.04*k))**2)*(back > 0.))*exp(-k/(1.8*l+1.)))
        away, u = min(1.,max(0.,(d+30.)/40.)), x*lens.scale(d)
        fields['Skum'].append(min(1.,froth))
        fields['Vind'].append(max(0.,min(.6,(.08+.4*away)*(.5+.5*sin(.52*d+.9*sin(.11*x+.4)+.07*x)*cos(.27*d-.05*x+1.))+.1*away)))
        for label,place in (('Aften',sunset),('Morgen',sunrise)):
            fields[label].append(exp(-((u-place)/(1.5+.05*max(0.,-d)))**2)*min(1.,max(0.,(d+34.)/16.)))
        z = .013*sin(.8*x+3.3*d+roll)+.008*cos(.947*x-5.2*d+.67*roll)+.02*fields['Skum'][-1]
        return xyz(x,d,sea+z)
    ob = grid_mesh('Limfjorden',190,150,swell,'Fjord')
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)


# --- Quays and streets -------------------------------------------------------------------------

def plads(f, loop, z, mat):
    """A level surface over an outline, whichever way round it is given."""
    area = sum(a*e-b*c for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]))
    f.face([(x,d,z) for x,d in (loop if area > 0. else loop[::-1])],mat)


def kaj(line, trin=1.25, bis=9.):
    """A quay wall with its coping along a line that has the land on its left. Fenders and ladders where it is near."""
    f, k = Frame('Kajmure'), Frame('Quay coping')
    land = [((b-e)/hypot(c-a,e-b),(c-a)/hypot(c-a,e-b)) for (a,b),(c,e) in zip(line,line[1:])]
    gehr = []                               # the coping is mitred where two stretches meet
    for (p,q),(u,v) in zip(land[:1]+land,land+land[-1:]):
        r = .22/max(.4,1.+p*u+q*v)
        gehr.append((r*(p+u),r*(q+v)))
    for (a,b),(c,e),(s,t),(p,q),(u,v) in zip(line,line[1:],land,gehr,gehr[1:]):
        n = hypot(c-a,e-b)
        f.face([(a,b,sea-.7),(c,e,sea-.7),(c,e,-.06),(a,b,-.06)],'Kajmur')
        k.face([(a,b,.05),(c,e,.05),(c+u,e+v,.05),(a+p,b+q,.05)],'Granit')
        k.face([(a,b,-.06),(c,e,-.06),(c,e,.05),(a,b,.05)],'Granit')
        k.face([(c+u,e+v,.05),(c+u,e+v,-.02),(a+p,b+q,-.02),(a+p,b+q,.05)],'Granit')
        for i in range(int(n/trin)):
            x, d = a+(c-a)*(i+.5)*trin/n, b+(e-b)*(i+.5)*trin/n
            if abs(x) < 24. and d < bis and abs(t) > .3:      # seen edge on they join into a black bar
                f.box(x-.04*s,d-.04*t,-.22,.07,.07,.4,'Gummi' if i%5 else 'Gul')


def kajer():
    """The paved ground of both shores and their quays."""
    s, b = [p for p in syd if p[0] < 40.], [p for p in bag if p[0] < 40.]
    n = [p for p in nord if p[0] < -6.]+bassin+[p for p in nord if 4. < p[0] < 41.]
    g = Frame('Bank')
    plads(g,s+b[::-1],0.,'Belægning')
    plads(g,n+[(40.,-80.),(-40.,-80.)],0.,'Belægning')
    for loop in ([(-34.,14.2),(-6.4,13.9),(-6.4,19.),(-34.,20.5)],[(.2,8.5),(1.8,8.3),(1.8,14.),(.2,14.)]):       # under the jagged edge of the town
        plads(g,loop,-.06,'Belægning')
    kaj(s)
    kaj(n[::-1])


def rampe(x, d):
    """The road lies a little higher at both ends of the bridge, and where it runs into the avenue of the town."""
    return .3*(1.-ease((d-bro_a[1])/3.2))+.027*ease((d-12.)/3.5) if d > -20. else .3*(1.-ease((bro_b[1]-d)/4.6))


vesterbro = [(6.9,-5.),(6.78,-4.3),(6.92,-2.9),(7.5,-.8),(8.1,3.),(8.5,8.),(8.95,16.5)]      # leaves the bridge along its axis
nyhavnsgade = [(-36.,13.4),(-14.,13.4),(-7.7,13.1),(-4.9,10.2),(-2.,8.1),(1.6,7.2),(5.,6.85),(7.6,6.75)]
havnepromenade = [(9.3,6.7),(11.4,6.3),(14.,7.6),(20.,12.8),(31.,22.2)]
opkoersel = [(11.3,-30.4),(12.05,-35.),(13.2,-41.),(14.9,-49.),(17.,-58.),(19.6,-70.)]       # up to the bridge from Nørresundby
strandgade = [(-34.,-43.2),(-16.,-43.),(-4.,-43.4),(6.,-43.),(12.6,-42.4)]


def gade(points, w, rng, *, lift=0., cykel=True, trafik=0, name='Gader', ab=0., bis=1., boden=None):
    """Asphalt between cycle tracks and pavements, with centre marks and traffic that keeps to the right."""
    line, z = curve(points,.8), boden or (lambda x, d: 0.)
    k = .3 if cykel else 0.
    kant = w*.5+k+.3
    baand(Frame('Service lane'),line,-kant,kant,lambda x,d: z(x,d)+.02+.6*lift,'Fliser')
    if cykel:
        for s in (-1,1):
            baand(Frame('Towpath'),line,*sorted((s*(w*.5+.02),s*(w*.5+k))),lambda x,d: z(x,d)+.034+.6*lift,'Cykelsti')
    baand(Frame('Road bed'),line,-w*.5,w*.5,lambda x,d: z(x,d)+.03+lift,'Asfalt')
    if boden:
        f = Frame('Kajmure')
        for a,b in zip(line,line[1:]):
            for r,o in ((kant,1),(-kant,-1)):
                p, q = beside(a,r), beside(b,r)
                if max(z(*p),z(*q)) > .02:
                    f.face([(*p,0.),(*q,0.),(*q,z(*q)+.02+.6*lift),(*p,z(*p)+.02+.6*lift)][::o],'Granit')
    m, v = Frame(name+' • Striber'), Frame(name+' • Trafik')
    for i,p in enumerate(line[1:-1]):
        if i%2 == 0:
            m.child(*p[:2],z(*p[:2])+.04+lift,degrees(p[2])).box(0.,0.,0.,.36,.035,.01,'Hvid')
    busy = []
    for _ in range(6*trafik):
        i, side = int(rng.uniform(ab,bis)*(len(line)-1)), rng.choice((-1,1))
        if len(busy) == trafik or any(s == side and abs(i-j) < 3 for j,s in busy):
            continue
        busy.append((i,side))
        x, d = beside(line[i],side*w*.25)
        g = v.child(x,d,z(x,d)+.03+lift,degrees(line[i][2])+(0. if side > 0 else 180.))
        if len(busy)%7 == 2:
            bus(g,1.35,'Gul')
        else:
            bil(g,.52,rng.choice(('Hvid','Zink','Rød','Blå','Marineblå','Sort','Gul','Lyseblå')),rng.random() < .2)
    if cykel:
        for _ in range(trafik*2//3):
            i, side = int(rng.uniform(ab,bis)*(len(line)-1)), rng.choice((-1,1))
            x, d = beside(line[i],side*(w*.5+.16))
            cyklist(v.child(x,d,z(x,d)+.036+.6*lift,degrees(line[i][2])+(0. if side > 0 else 180.)),rng)


def plaene(loop, lift=.045):
    """A lawn over an outline, with a granite kerb."""
    plads(Frame('Continuous park'),loop,lift,'Græs')
    area = sum(a*e-b*c for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]))
    k = Frame('Worn stone')
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        k.face([(a,b,0.),(c,e,0.),(c,e,lift+.004),(a,b,lift+.004)][::1 if area > 0. else -1],'Granit')


def oval(x, d, w, l, turn=0., n=22, wob=.05):
    c, s = cos(radians(turn)), sin(radians(turn))
    out = []
    for i in range(n):
        a = 2*pi*i/n
        r = 1.+wob*sin(3*a+x)
        u, v = .5*w*r*cos(a), .5*l*r*sin(a)
        out.append((x+u*c-v*s,d+u*s+v*c))
    return out


# --- The harbour front of Aalborg ---------------------------------------------------------------

def langs(x, ind=0.):
    """A point of the southern quay at x, ind metres inland."""
    return x, across(syd,x)+ind


def havnefront(rng):
    """Steps down to the water, timber decks, flags and strollers in front of the Utzon Center and Musikkens Hus."""
    turn = degrees(atan2(-1.32,13.2))
    for x,w in ((-1.7,6.4),(-10.4,5.)):
        f = Frame('Havnetrapper',x,across(syd,x),0.,turn)
        for i in range(4):
            f.box(0.,-.17-.34*i,-.09*i-.32,w,.34,.64+.01,'Trædæk' if i < 3 else 'Granit')
        f.box(0.,.62,.03,w+.6,1.1,.06,'Trædæk')
        for i in range(round(w/.42)):
            f.box((i+.5)/round(w/.42)*w-w*.5,.62,.063,.012,1.1,.006,'Træ')
        for _ in range(11):
            i = rng.randrange(1,4)
            person(f.child(rng.uniform(-.46,.46)*w,-.02-.34*(i-1),.09-.09*(i-1),rng.uniform(-14.,14.)),rng,.25,True)
    k = Frame('Havnefronten')
    for i in range(12):
        x = -20.5+2.36*i
        if -4.6 < x < 3.6:
            continue
        lygte(k.child(*langs(x,.52)),.82,4.2,i%2 == 0)
    for i in range(3):
        flag(k.child(*langs(3.2+.55*i,.62)),1.75,.52,3.*i)
    for x in (-7.2,-6.5,-13.8,-14.6,4.4,5.):
        baenk(k.child(*langs(x,.72),0.,turn))
    # A clinker boat from the workshop stands on its trailer in front of the boat hall.
    x, d = -4.6,-1.75
    b = k.child(x,d,.17,64.)
    skrog(b,1.25,.42,'Eg','Hvid',1.05,True)
    k.box(x,d,.06,.3,.9,.05,'Jern')
    cykler = k.child(*langs(-6.2,1.7),0.,turn)
    for i in range(9):                      # parked bicycles
        g = cykler.child(.13*i-.5,0.,0.,90.+rng.uniform(-8.,8.))
        for s in (-.08,.08):
            g.tube((s,-.006,.055),(s,.006,.055),.055,'Gummi',n=9)
        g.line([(-.08,0.,.055),(-.02,0.,.15),(.07,0.,.15),(.08,0.,.055)],.007,rng.choice(('Rød','Blå','Sort','Turkis','Hvid')),n=3)
    folk('Havnefronten • Folk',[(*langs(rng.uniform(-20.,6.),rng.uniform(.35,1.3)),.01,rng.choice((1,1,2,2,3))) for _ in range(46)]
         +[(*world(Frame('Utzon Center • Plateau',*utzon_sted[:2],0.,utzon_sted[2]),rng.uniform(-4.6,4.6),rng.uniform(-3.8,-3.5)),.215,rng.choice((1,2,2,3))) for _ in range(9)]
         +[(-9.1+rng.uniform(-3.,3.),6.-rng.uniform(3.6,4.5),.205,rng.choice((1,2,2,3))) for _ in range(12)],rng)


def havnebad(rng):
    """The harbour bath: a timber pontoon around four pools, one of them for diving."""
    x, d = 3.45,-6.9
    f = Frame('Aalborg Havnebad',x,d,sea,-7.)
    w, l, z = 4.2, 2.1, .17
    cuts = ((-1.25,-.22,1.3,1.1),(.2,-.3,1.1,.95),(1.4,-.45,.8,.65),(1.45,.42,.7,.42))
    xs, ds = sorted({-w*.5,w*.5,*(a+s*p*.5 for a,b,p,q in cuts for s in (-1,1))}), sorted({-l*.5,l*.5,*(b+s*q*.5 for a,b,p,q in cuts for s in (-1,1))})
    for a,c in zip(xs,xs[1:]):              # the deck between the pools
        for b,e in zip(ds,ds[1:]):
            m, n = (a+c)*.5, (b+e)*.5
            if not any(abs(m-p) < u*.5 and abs(n-q) < v*.5 for p,q,u,v in cuts):
                f.face([(a,b,z),(c,b,z),(c,e,z),(a,e,z)],'Trædæk')
    for p,q,u,v in cuts:
        for s in (-1,1):
            f.box(p+s*u*.5,q,z-.05,.05,v+.05,.14,'Hvid')
            f.box(p,q+s*v*.5,z-.05,u-.05,.05,.14,'Hvid')
        f.box(p,q,-.02,u-.05,v-.05,.1,'Turkis')
    for s in (-1,1):
        f.box(s*(w*.5-.03),0.,.03,.06,l,.26,'Træ')
        f.box(0.,s*(l*.5-.03),.03,w-.12,.06,.26,'Træ')
    for i in (-1,0,1):                      # ropes of the lanes
        for k in range(12):
            f.lump(-1.25+.32*i,-.7+.087*k,.045,.02,.03,.02,'Rød' if k%3 else 'Hvid',n=5,bands=2)
    f.box(.2,.32,.55,.3,.3,.06,'Hvid')      # diving platform
    for a in (.08,.32):
        for b in (.2,.44):
            f.tube((a,b,z),(a,b,.55),.018,'Hvid',n=5)
    f.box(.2,.06,.585,.13,.5,.02,'Lyseblå')
    f.line([(.06,.46,.58),(.06,.46,.8),(.34,.46,.8),(.34,.46,.58)],.01,'Stål',n=4)
    f.box(-.35,.78,z+.22,.62,.36,.44,'Rød')
    f.box(-.35,.78,z+.46,.74,.46,.04,'Hvid')
    panel(f,-.35,.594,z+.25,.36,.2,'Vindue 5')
    f.box(1.9,1.35,.28,.4,1.1,.04,'Trædæk')
    for a,b in ((-1.6,-.4),(-1.2,-.05),(-.95,-.52),(.1,-.4),(1.3,-.5),(1.5,.4)):
        f.lump(a,b,.06,.035,.035,.04,'Hud',n=6,bands=2)
    for a,b,k in ((-1.9,.6,2),(-1.2,.72,3),(.7,.7,2),(1.,.0,2),(-.42,-.85,2),(.95,-.9,2),(1.95,-.1,1),(-1.95,-.6,1),(.2,.32,0)):
        for i in range(k):
            person(f.child(a+.14*i,b+rng.uniform(-.06,.06),z,rng.uniform(0.,360.)),rng)
    for a,b in ((-1.7,.42),(-1.45,.42),(1.05,-.02),(.85,.45)):
        f.box(a,b,z+.012,.1,.22,.02,rng.choice(('Gul','Rosa','Hvid','Lyseblå')))
    f.light('Havnebad',(-.35,.45,.8),5.,.12,'ffd29a')


def jomfru_ane_park(rng):
    """Lawns, birches and a kiosk between the Utzon Center and the bridge."""
    plaene(oval(5.42,.3,1.7,3.4,-6.))
    plaene(oval(5.7,4.4,1.9,2.6,4.))
    f = Frame('Jomfru Ane Parken')
    for x,d,h in ((5.1,1.3,1.35),(6.1,.6,1.2),(5.2,-.8,1.15),(6.2,3.6,1.4),(5.2,4.7,1.45),(6.1,5.3,1.3)):
        trae(f.child(x,d,.04),'Pil' if d < 2. else 'Lind',h,.52*h,rng,7)
    f.box(6.,-2.3,.24,.62,.5,.48,'Hvid')
    f.box(6.,-2.3,.5,.78,.66,.05,'Blå')
    panel(f,6.,-2.555,.27,.46,.26,'Vindue 5')
    for i in range(4):
        parasol(f.child(4.85+.5*(i%2),-2.05-.5*(i//2)),rng,('Gul','Hvid','Turkis','Hvid')[i])
    folk('Jomfru Ane Parken • Folk',[(rng.uniform(4.6,6.4),rng.uniform(-1.6,5.4),.05,rng.choice((1,2,2,3))) for _ in range(14)],rng)
    for x,d in ((4.6,2.6),(6.5,-1.2)):
        lygte(f.child(x,d),.8,4.)


def vestre_havnepromenade(rng):
    """New flats along the water west of the bridge, then the brick distillery with its stack."""
    f = Frame('Vestre Havnepromenade')
    for x,d,w,l,n,mur in ((10.7,-1.7,2.1,2.4,5,'Puds hvid'),(10.9,2.9,2.1,2.4,6,'Tegl gul'),(13.6,2.2,2.1,2.3,4,'Tegl mørk')):
        blok(f.child(x,d,0.,8. if x < 12. else 42.),w,l,n,rng,mur)
    s = Frame('Spritfabrikken',18.,7.,0.,46.)
    for x,d,w,l,h in ((-1.5,0.,1.6,2.4,1.9),(.6,.1,2.4,2.2,2.6),(2.7,0.,1.6,2.6,1.6)):
        s.box(x,d,h*.5,w,l,h,'Tegl rød')
        s.box(x,d,h+.02,w+.08,l+.08,.08,'Tegl lys')
        for a,m,t in ((0.,l,w),(90.,w,l),(-90.,w,l)):
            e = s.child(x,d,0.,a).child(0.,-m*.5)
            for i in range(round(t/.36)):
                for j in range(int(h/.5)):
                    panel(e,((i+.5)/round(t/.36)-.5)*t,-.008,.3+.5*j,.2,.32,rude(rng))
    s.tube((1.2,.6,2.6),(1.2,.6,5.1),.19,'Tegl rød',.13,n=12)
    s.tube((1.2,.6,4.7),(1.2,.6,4.85),.155,'Hvid',.15,n=12)
    alle('Vestre Havnepromenade • Lind',[(12.3,-2.7),(15.6,1.1),(21.,6.9),(29.,13.8)],1.35,rng,h=1.15,r=.5)
    for x in (11.4,14.6,18.4):
        lygte(f.child(*langs(x,.5)),.85,4.4)
    folk('Vestre Havnepromenade • Folk',[(*langs(rng.uniform(9.,21.),rng.uniform(.4,1.)),.01,rng.choice((1,2,2))) for _ in range(16)],rng)


def oestre_havn(rng):
    """Flats, silos and a coaster on the eastern harbour."""
    f = Frame('Østre Havn')
    for x,d,w,l,n,mur,turn in ((-15.,1.9,2.2,2.5,6,'Tegl mørk',-4.),(-15.1,8.,2.3,2.8,8,'Puds hvid',-4.),(-18.4,2.4,2.3,2.6,5,'Puds hvid',-3.),(-22.,2.6,2.5,2.8,7,'Tegl gul',-3.),
                              (-18.7,8.6,2.4,2.8,6,'Tegl rød',-3.),(-25.6,3.,2.4,2.8,5,'Puds hvid',-2.),(-26.,9.,2.6,3.,6,'Tegl mørk',-2.)):
        blok(f.child(x,d,0.,turn),w,l,n,rng,mur)
    s = Frame('Siloerne',-22.4,9.3,0.,-4.)
    for i in range(3):
        for j in range(2):
            s.tube((-.86+.86*i,-.43+.86*j,0.),(-.86+.86*i,-.43+.86*j,4.3),.44,'Beton',n=14)
    s.box(0.,0.,4.5,2.7,1.8,.4,'Beton')
    s.box(1.75,0.,2.6,.9,1.6,5.2,'Beton')
    for z in (1.,1.8,2.6,3.4,4.2,4.8):
        panel(s,1.75,-.808,z,.5,.3,rude(rng,True))
    plaene([(-16.6,-.2),(-13.4,-.5),(-13.4,-1.3),(-16.6,-1.)])
    alle('Østre Havn • Lind',[(-27.,-.3),(-20.,-.7),(-13.2,-1.1)],1.6,rng,h=1.2,r=.52)
    for d in (4.8,5.6):
        alle('Østre Havn • Gårde',[(-23.8,d+.3),(-13.4,d-.4)],2.6,rng,'Bøg',h=1.15,r=.5)
    coaster(Frame('Coaster',-18.9,-2.75,sea+.03,-4.),6.6)


def gader_syd(rng):
    gade(vesterbro,1.5,rng,trafik=9,name='Vesterbro',boden=rampe,ab=.12)
    gade(nyhavnsgade,1.1,rng,lift=.006,trafik=11,name='Nyhavnsgade')
    gade(havnepromenade,1.1,rng,lift=.006,trafik=6,name='Vestre Havnepromenade')
    alle('Nyhavnsgade • Lind',[(-30.,12.2),(-13.4,12.2)],1.7,rng,h=1.25,r=.56)
    alle('Nyhavnsgade • Bøg',[(-4.4,7.9),(-1.6,6.95),(1.2,6.3)],1.3,rng,'Bøg',h=1.25,r=.54)
    for x,d in ((-17.,12.1),(-5.6,10.3),(2.4,5.95),(9.5,2.6),(12.6,5.7),(17.4,9.6)):
        lygte(Frame('Gadelygter',x,d),1.05,4.4)


# --- Nørresundby -----------------------------------------------------------------------------------

def lystbaadehavn(rng):
    """The small harbour of Nørresundby: jetties, dinghies, a mole with its light and tarred huts."""
    f = Frame('Nørresundby Havn')
    f.box(-4.5,-30.2,.0,4.95,.5,.08,'Trædæk')               # timber jetty on the eastern side
    for i in range(7):
        for o in (-.18,.18):
            f.tube((-6.8+.76*i,-30.2+o,sea-.6),(-6.8+.76*i,-30.2+o,-.04),.045,'Træ',n=6)
    b = f.child(-2.2,-30.2,.05)
    drej(b,[(0.,.13),(.5,.09)],'Rød',10)
    drej(b,[(.5,.13),(.54,.13)],'Hvid',10)
    drej(b,[(.54,.07),(.66,.07)],'Lanterne',8)
    drej(b,[(.66,.1),(.76,.01)],'Rød',8)
    b.light('Molefyr',(0.,-.2,.62),4.,.08,'ffb066')
    for d in (-32.7,-35.3):
        f.box(-3.95,d,sea+.17,5.1,.3,.08,'Trædæk')
        for i in range(6):
            x = -6.1+.95*i
            f.tube((x,d+.17,sea-.5),(x,d+.17,.08),.034,'Træ',n=6)
            for s in (-1,1):
                if i < 5 and rng.random() < .88:
                    g = f.child(x+.48,d+s*.86,sea+.02,90.*s)
                    if rng.random() < .55:
                        sejlbaad(g,1.3*rng.uniform(.85,1.12),rng.choice(('Blå','Rød','Marineblå','Grøn','Turkis')),sejl_oppe=False)
                    else:
                        jolle(g,1.05*rng.uniform(.9,1.1),rng.choice(('Blå','Hvid','Rød','Eg','Lyseblå','Gul')),rng,False)
    for i,(x,d) in enumerate(((1.5,-33.8),(1.4,-35.6))):
        jolle(f.child(x,d,sea+.02,84.),1.5-.2*i,('Lyseblå','Rød')[i],rng,False)
    h = Frame('Fiskerhuse')
    for i in range(4):                      # tarred huts of the fishermen
        g = h.child(-8.1-.12*(i%2),-31.7-1.62*i,0.,33.+rng.uniform(-3.,3.))
        w, l = 1.02, 1.3
        g.box(0.,0.,.27,w,l,.54,('Sort','Bindingsværk','Sort','Sort','Bindingsværk')[i])
        g.child(0.,0.).prism([(-w*.5-.06,.5),(w*.5+.06,.5),(0.,.92)],-l*.5-.05,l+.1,('Tagpap','Tagtegl')[i%2])
        g.prism([(-w*.5,.53),(w*.5,.53),(0.,.84)],-l*.5-.056,.02,('Sort','Bindingsværk','Sort','Sort','Bindingsværk')[i])
        panel(g,-.16,-l*.5-.008,.22,.24,.42,'Hvid')
        panel(g,-.16,-l*.5-.014,.21,.19,.38,'Grøn')
        panel(g,.24,-l*.5-.008,.3,.2,.2,'Hvid')
        panel(g,.24,-l*.5-.014,.3,.15,.15,'Vindue 5')
    for x,d in ((-7.1,-32.),(-7.15,-34.4)):                  # nets and boxes on the quay
        for i in range(3):
            f.box(x+.1*(i%2),d+.22*i,.06+.0*i,.2,.16,.11,('Blå','Gul','Hvid')[i])


def cafe_nord(rng):
    """A pavilion of glass and timber beside the harbour, with its terrace."""
    f = Frame('Caféen ved havnen',5.3,-33.4,0.,-3.)
    f.box(0.,0.,.03,3.4,2.6,.06,'Trædæk')
    f.box(.3,.35,.36,2.3,1.35,.62,'Vindue 5')
    for i in range(9):
        f.box(.3+(i/8-.5)*2.3,-.33,.36,.045,.03,.62,'Eg')
    f.box(1.1,.35,.36,.72,1.4,.64,'Eg')
    f.box(.25,.2,.71,2.9,2.05,.08,'Græstag')
    f.box(.25,.2,.665,2.94,2.09,.05,'Hvid')
    for i in range(5):
        parasol(f.child(-1.35+.62*i,-1.2+.12*(i%2),.06),rng,('Hvid','Rød','Hvid','Gul','Hvid')[i])
    f.light('Café',(-.2,-1.,.62),7.,.2,'ffcf92')


def strandpark(rng):
    """Lawns, paths and trees between the harbour and Strandgade."""
    sti = Frame('Fine shingle')
    baand(sti,curve([(-22.,-36.),(-15.,-35.2),(-10.,-37.4),(-5.,-39.6),(1.,-39.9),(6.,-38.),(10.4,-35.8)],.6),-.32,.32,.012,'Grus')
    for loop in (oval(-15.6,-33.2,9.4,2.3,3.),oval(-14.,-38.9,8.4,3.8,-8.),oval(-1.,-41.2,7.6,1.5,-2.,wob=.02),oval(7.9,-39.9,4.6,2.8,6.),oval(9.1,-33.6,1.9,3.4,8.),oval(-21.8,-39.5,5.,3.6,4.)):
        plaene(loop)
    t = Frame('Strandparken • Træer')
    for x,d,h,k in ((-19.6,-33.4,1.7,'Lind'),(-16.8,-33.,1.5,'Bøg'),(-13.,-33.3,1.6,'Lind'),(-11.4,-32.9,1.35,'Pil'),(-17.2,-38.4,1.8,'Bøg'),(-14.6,-39.8,1.7,'Lind'),(-12.4,-38.2,1.5,'Lind'),
                    (-11.,-40.2,1.7,'Bøg'),(-21.6,-38.8,1.8,'Lind'),(-20.,-40.6,1.6,'Bøg'),(-3.8,-41.2,1.4,'Lind'),(-1.2,-41.,1.5,'Lind'),(1.6,-41.3,1.4,'Lind'),(7.,-39.6,1.6,'Bøg'),
                    (9.2,-40.4,1.5,'Lind'),(8.9,-33.,1.4,'Pil'),(9.3,-34.6,1.3,'Lind'),(8.4,-38.8,1.3,'Pil')):
        trae(t.child(x,d,.04),k,h,.56*h,rng,9)
    b = Frame('Strandparken')
    for x,d,a in ((-9.6,-31.2,-2.),(-11.8,-31.3,-2.),(-14.4,-31.4,-2.),(7.2,-31.2,2.),(-6.2,-38.7,20.),(.4,-39.2,-6.),(4.2,-38.1,-22.)):
        baenk(b.child(x,d,.02,a+180.))
    for x,d in ((-18.6,-31.6),(-10.4,-31.),(3.7,-30.7),(8.2,-31.1),(-8.6,-38.8),(2.4,-40.6),(9.9,-37.4),(-15.2,-36.4)):
        lygte(Frame('Strandparken • Lygter',x,d),.9,5.2)
    for i,(x,d) in enumerate(((-6.4,-29.95),(4.6,-30.75))):
        flag(b.child(x,d-.35),2.,.6,4.*i)
    for x,d,farver in ((-9.,-39.9,(0,3)),(4.7,-40.3,(1,2)),(-18.9,-36.9,(1,0))):
        for i in range(12):
            r = .12*sqrt(i)
            busk(b.child(x+1.5*r*cos(2.4*i),d+r*sin(2.4*i),.03),rng.uniform(.1,.14),rng,farver[i%2])
    for x,d in ((-15.8,-33.6),(-14.2,-32.8),(-13.2,-38.6),(-15.8,-38.),(7.6,-40.5),(8.6,-39.4),(-10.,-39.2)):
        g = b.child(x,d,.052,rng.uniform(-30.,30.))
        g.box(0.,0.,.006,.56,.4,.012,rng.choice(('Rød','Lyseblå','Gul','Hvid','Turkis','Orange')))
        for k in range(rng.choice((2,2,3))):       # picnics on the lawns
            p, tone = g.child(-.17+.17*k,rng.uniform(-.08,.08),.012,rng.uniform(-40.,40.)), rng.choice(('Hvid','Blå','Rød','Gul','Grøn','Rosa'))
            p.tube((0.,.03,0.),(0.,.04,.13),.042,tone,.034,n=6)
            p.lump(0.,.035,.165,.028,.028,.034,'Hud',n=6,bands=3)
            p.lump(0.,.045,.182,.031,.031,.028,rng.choice(('Hår','Hår lyst','Træ')),n=6,bands=3)
    # Kayaks of the rowing club on the grass beside the quay.
    for i in range(5):
        b.lump(-20.6+.26*i,-32.,.1,.05,.5,.05,('Orange','Gul','Turkis','Rød','Hvid')[i],n=7,bands=5)
    folk('Nørresundby • Folk',[(rng.uniform(-20.,-8.4),rng.uniform(-31.9,-31.3),.02,rng.choice((1,1,2,2,3))) for _ in range(13)]
         +[(rng.uniform(3.6,11.),rng.uniform(-31.8,-30.9),.02,rng.choice((1,2,2,3))) for _ in range(9)]
         +[(rng.uniform(-6.,-2.6),-30.2,.06,1) for _ in range(4)]+[(rng.uniform(-6.,2.),rng.uniform(-39.2,-38.2),.02,rng.choice((1,2,2,3))) for _ in range(10)],rng,.27)
    for x,d,a in ((-12.6,-36.,-20.),(-2.4,-39.95,-2.),(8.6,-36.7,24.)):
        cyklist(b.child(x,d,.02,a),rng,.29)


def noerresundby(rng):
    """Old houses along Strandgade with gardens behind them, new flats beside the road to the bridge."""
    gade(opkoersel,1.72,rng,trafik=8,name='Vesterbrogade',boden=rampe,ab=.05,bis=.7)
    gade(strandgade,1.05,rng,lift=.008,trafik=7,name='Strandgade',ab=.3)
    h, t = Frame('Strandgade • Huse'), Frame('Strandgade • Haver')
    murer = ('Puds gul','Puds hvid','Tegl rød','Puds creme','Puds rosa','Puds hvid','Tegl gul','Puds grå','Tegl rød')
    raekker = (((-19.4,-45.2),(-2.75,-46.4)),((-.6,-46.5),(10.6,-45.5)),((-18.6,-51.6),(-3.,-52.7)),((-.85,-52.8),(12.6,-51.8)),((-17.6,-57.8),(-3.3,-58.7)),((-1.15,-58.8),(14.2,-57.9)))
    for row,((a,b),(c,e)) in enumerate(raekker):
        length, i, x = hypot(c-a,e-b), 0, 0.
        g = h.child(a,b,0.,degrees(atan2(e-b,c-a)))
        while x < length-.8:
            w = min(rng.uniform(1.7,2.7),length-x)
            if i%5 == 3 and length-x > 3.:  # a gate between the houses with a tree behind it
                trae(t.child(*world(g,x+.5,rng.uniform(-.3,.3))),'Bøg',1.6,.75,rng,8)
                x, i = x+1.1, i+1
                continue
            if length-x-w < 1.3:
                w = length-x
            n, l = rng.choice((2,2,1) if row < 2 else (1,1,2,2)), rng.uniform(1.5,1.8)
            hus(g.child(x+w*.5,rng.uniform(-.12,.12),0.,rng.uniform(-1.5,1.5)),w-.03,l,n,murer[(i*4+row*2+rng.randrange(2))%9],rng.choice(('Tagtegl','Tagtegl','Tagtegl','Tagtegl brun','Skifer')),rng,
                h=.5,takt=.42,glas=(.19,.26))
            x, i = x+w, i+1
    lane = [(-2.3,-70.),(-2.2,-58.),(-1.85,-50.),(-1.6,-44.)]
    baand(Frame('Fine shingle'),curve(lane,.8),-.62,.62,.014,'Grus')
    for d,o in ((-61.,.42),(-55.6,-.42),(-49.6,.44)):
        bil(h.child(across([(q,p) for p,q in lane],d)+o,d,.015,90.),.55,rng.choice(('Rød','Blå','Hvid','Zink')))
    for d,o in ((-47.4,.8),(-54.2,-.85),(-60.4,.8)):
        lygte(Frame('Gadelygter',across([(q,p) for p,q in lane],d)+o,d),1.05,7.)
    for d,s in [(d,s) for d in (-46.4,-52.6,-58.6) for s in (-1,1)]:       # hollyhocks along the gables
        for i in range(5):
            x = across([(q,p) for p,q in lane],d)+s*.86
            busk(h.child(x+rng.uniform(-.05,.05),d-.62+.31*i,.02),rng.uniform(.09,.13),rng,rng.choice((0,3,2)))
    folk('Havnegade • Folk',[(-1.9+rng.uniform(-.4,.4),d,.02,k) for d,k in ((-45.4,2),(-48.,1),(-51.6,3),(-57.2,2))],rng,.27)
    cyklist(h.child(-1.7,-46.6,.02,88.),rng,.29)
    for d,a,b,k in ((-48.4,-19.4,-3.,-.07),(-49.5,-.7,12.,.08),(-54.7,-18.,-3.2,-.065),(-55.7,-.9,14.,.065),(-61.,-17.6,-3.5,-.06),(-61.8,-1.2,15.4,.05),(-66.5,-17.6,-3.5,-.0),(-66.5,-1.2,17.,.0)):
        plads(Frame('Continuous park'),[(a,d-1.5),(b,d-1.5+k*(b-a)),(b,d+1.5+k*(b-a)),(a,d+1.5)],.03,'Græs')
        for i in range(int((b-a)/1.75)):
            x, y = a+.9+1.75*i, d+k*(.9+1.75*i)
            if rng.random() < .62:
                art, u = rng.choice(('Lind','Bøg','Pil','Bøg')), rng.uniform(1.15,1.75)
                trae(t.child(x+rng.uniform(-.3,.3),y+rng.uniform(-.7,.7)),art,u,.52*u,rng,8)
            else:
                for q in range(4):
                    busk(t.child(x+.34*q-.5,y+rng.uniform(-.8,.8),.02),rng.uniform(.16,.24),rng,rng.choice((None,0,1,2,3)))
            if i%4 == 1:                    # sheds and greenhouses
                g = t.child(x+.8,y-.5,.03,rng.uniform(-8.,8.))
                g.box(0.,0.,.2,.62,.5,.4,rng.choice(('Bindingsværk','Sort','Kobber')))
                g.prism([(-.37,.39),(.37,.39),(0.,.62)],-.29,.58,'Tagpap')
                panel(g,0.,-.256,.18,.18,.34,'Hvid')
            elif i%4 == 3:
                g = t.child(x+.8,y-.4,.03,rng.uniform(-8.,8.))
                g.box(0.,0.,.17,.6,.8,.34,'Glastag')
                g.prism([(-.32,.34),(.32,.34),(0.,.55)],-.42,.84,'Glastag')
                for q in (-1,1):
                    g.box(.3*q,0.,.34,.03,.84,.03,'Hvid')
                g.box(0.,0.,.55,.03,.84,.03,'Hvid')
    f = Frame('Nørresundby • Nye huse')
    for x,d,w,l,n,mur,turn in ((16.6,-31.6,2.3,2.5,5,'Puds hvid',58.),(19.6,-26.4,2.3,2.5,6,'Tegl gul',58.),(17.6,-37.4,2.2,2.6,4,'Tegl mørk',74.),(22.6,-21.6,2.3,2.6,5,'Puds hvid',56.),(21.,-34.,2.4,2.6,6,'Tegl rød',62.)):
        blok(f.child(x,d,0.,turn),w,l,n,rng,mur,h=.42)
    plaene([beside(p,-1.49) for p in curve(opkoersel,.8) if -54. < p[1] < -33.]+[(19.8,-56.),(22.8,-55.4),(24.2,-51.),(23.2,-46.),(21.4,-42.2),(19.4,-40.4),(16.9,-39.7),(15.5,-38.2),(14.9,-35.2),(14.1,-32.9)])
    plaene(oval(19.,-30.6,3.,1.8,58.))
    b = Frame('Nørresundby • Træer')
    for x,d,q in ((14.,-34.6,1.35),(14.5,-37.,1.4),(15.,-39.4,1.5),(15.7,-41.8,1.5),(16.4,-44.4,1.6),(17.,-47.,1.6),(18.2,-30.4,1.35),(19.7,-31.6,1.4),(17.4,-41.8,1.7),(19.2,-42.6,1.8),(18.,-44.6,1.7),(19.8,-45.,1.6),(20.2,-49.4,1.8),(21.6,-51.4,1.7),(19.6,-53.,1.7),
                  (16.7,-27.6,1.3),(18.7,-23.2,1.25),(20.8,-19.4,1.2),(22.8,-16.,1.2)):
        trae(b.child(x,d,.03),'Bøg' if q > 1.55 else 'Lind',q,.55*q,rng,9)
    alle('Vesterbrogade • Lind',[(9.9,-34.),(10.6,-41.4)],1.8,rng,h=1.4,r=.6,count=8)
    alle('Vesterbrogade • Bøg',[(16.3,-46.4),(18.,-54.),(19.6,-61.)],1.9,rng,'Bøg',h=1.6,r=.72,count=8)
    for x,d in ((-14.6,-44.1),(-8.,-44.3),(4.4,-44.1),(13.9,-38.2),(17.8,-52.),(18.2,-25.2),(-11.6,-55.4),(6.4,-55.),(16.8,-34.2),(-12.4,-48.9),(8.,-49.3)):
        lygte(Frame('Gadelygter',x,d),1.1,6.)


# --- The country behind the town ------------------------------------------------------------------

def horisont():
    """Chalk hills, the dark edge of Rold Skov, and wooded Skovbakken with the tower. The cement works and its white quarry close the east."""
    bd.hills('Rold Skov',[(-31.,.62),(-20.,.75),(-13.,.95),(-7.,1.22),(-2.,1.3),(2.,1.12),(6.,.9),(12.,.8),(20.,.7),(31.,.6)],195.,skyline,haze=.46,woods=('38564f','5b7a62'),seed=5)
    kridt = bd.hills('Kridtbakkerne',[(-31.,.7),(-24.,.98),(-18.,.86),(-12.6,.5),(-6.,.62),(-1.,.5),(3.,.38),(12.,.66),(16.,.88),(20.,.7),(31.,.5)],160.,skyline,haze=.32,woods=('58775a','a7b47c'),seed=12,lights=30)
    skov = bd.hills('Skovbakken',[(-31.,.02),(.4,.03),(2.,.2),(3.6,.56),(4.9,.86),(6.1,1.2),(7.1,1.46),(8.,1.52),(9.2,1.36),(10.3,1.08),(12.,.98),(13.6,.68),(15.4,.42),(17.6,.14),(31.,.02)],128.,skyline,haze=.27,woods=('34584a','66855a'),seed=9)
    bd.put(aalborgtaarnet(),'Aalborgtårnet',*skov.crest(7.9),haze=.1,flood=.25,paint=True,scale=3.5)
    for i,(u,h) in enumerate(((-12.7,2.5),(-11.5,2.7),(-10.4,2.4),(12.9,2.5),(14.5,2.8),(16.2,2.5))):
        bd.put(bd.turbine(h,angle=.3+.7*i),'Vindmølle %d'%i,*kridt.crest(u),.3,haze=.24,paint=True)
    f, tone, k = Frame('Valley • Kridtgraven'), bd._matter('ece5d4',.16).name, 1./lens.scale(150.)
    rng, edge = Random(4), []
    for i in range(19):
        x, z = lens.at(-20.8+.3*i,skyline-.0092,150.)
        edge.append((x,z,k*.42*ease(i/3.)*(1.-ease((i-14.)/4.))*rng.uniform(.75,1.15)))
    for (x,z,a),(p,q,b) in zip(edge,edge[1:]):
        f.face([(x,150.,z),(p,150.,q),(p,150.5,q+b),(x,150.5,z+a)],tone)


# -------------------------------------------------------------------------------------------------

by = bd.City('Aalborg',1342,near=16.,far=96.,top=skyline,level=-.03,turn=-.16,shrink=.4,cell=(8.6,7.6),storey=.4,pitch=.34,haze=(.03,.44),start=8.)
rng = Random(1008)
haze(['Tegl rød','Tegl mørk','Tegl gul','Tegl lys','Puds hvid','Puds creme','Puds grå','Beton','Beton mørk','Tagtegl','Skifer','Kobber','Spir','Zink','Aluplade','Bindingsværk','Hvid','Guld','Granit'],10.,40.,.24)
group('09  •  Limfjorden')
vand()
kajer()
flaade(rng)
maager(rng)
group('10  •  Utzon Center')
utzon(rng)
havnefront(rng)
havnebad(rng)
jomfru_ane_park(rng)
group('11  •  Musikkens Hus')
musikkens_hus(rng)
musikkens_plads(rng)
nordkraft(rng)
oestre_havn(rng)
group('12  •  Aalborghus og den gamle by')
slot(rng)
jens_bang(rng)
budolfi(rng)
gader_syd(rng)
vestre_havnepromenade(rng)
group('13  •  Broerne')
broen(rng)
jernbanebroen(rng)
group('14  •  Nørresundby')
lystbaadehavn(rng)
cafe_nord(rng)
strandpark(rng)
noerresundby(rng)
group('15  •  Aalborg')
by.put(bd.church(3.7,spires=1,wall='brick',roof='redtile',cap='copper',head='needle'),*by.spot(-2.5,.457),pi,flood=.3,name='Vor Frue Kirke',haze=.08)
by.put(bd.skyscraper(3.3,1.7,.8,style='ribbon',tone='f2ede0'),*by.spot(1.75,.452),-.2,name='Hotel Hvide Hus',haze=.1)
for u,h in ((-17.7,2.9),(-16.7,3.3),(-13.4,2.6)):
    by.put(bd.chimney(h,tone='d9d5cc',steam=1.5 if h > 3. else 0.),*by.spot(u,.4275),name='Aalborg Portland',haze=.2)
by.reserve(8.9,15.6,2.9,2.6)
by.avenue([(8.9,14.),(9.3,30.),(9.4,58.),(9.,92.)],1.9)
by.fill(lambda x,d: 'old' if d < 40. and x > -4. and x < 15. else 'quarter' if d < 62. else 'villas' if d < 84. else 'copse',
        walls=('f1ebdc','e6d3ac','b4705a','a05c49','d9bf8f','efe7d6'),roofs=('a95742','9c4f3d','b4634b','7f6f69'),roof=('gable','gable','hip','flat'),
        floors=(2,3,3,4),where=lambda x,d: d > across(bag,x)-.4,lamps=6,lit=.4,leafy=1.1,trees=('44623f','547347','6b8650','3a5540'),apron=.5,fit=True)
by.stats()
horisont()
finish()
