"""Tromsø. The Arctic Cathedral on the far shore, seen across the harbour of the island on an autumn evening.

The camera hangs over the harbour side of the island (69.6554 N, 18.9513 E) and looks east-south-east, bearing 120 degrees, across
Tromsøysundet. The low sun stands in the west, behind the viewer in truth and on the right in the picture. True bearings:
the Arctic Cathedral 120, the middle of Tromsø Bridge 115, Tromsdalstinden 125, the cable car to Storsteinen 139 and the wooden
cathedral of the island 164 degrees. Every landmark stands on its true side of the others and shows the side that faces the island.

Moved or drawn freely: the church is pulled nearer and turned 27 degrees, so that the row of its shells shows beside the glass gable.
The bridge runs more across the picture than it does from here, where one looks along it, and has 25 pairs of piers instead of 58 spans. The
cable car and the wooden cathedral are drawn in from the right, and the ledge of Storsteinen stands lower than Tromsdalstinden to leave the sun its place.
From memory, not checked: the outlines of the ranges, the steps between the shells, the spire of the wooden cathedral, the
colours of houses and cabins, the harpooner on the square and the plan of the streets.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_bond, city_paving, city_parts
from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

helling, blikk = 13.5, 2.75
aim_camera(xyz(0.,-focus*cos(radians(helling)),blikk+focus*sin(radians(helling))),helling,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,blikk))

import backdrop as bd  # reads the camera

lens = bd.Lens()
hav = -.55                              # the water
fot = .466                              # where the birch woods above Tromsdalen end in the frame


# --- Finishes ----------------------------------------------------------------------------------

def bordkledd(name, tone, shade, bord=.082):
    """Painted weatherboards. The shadow under each lap follows the height and turns every corner."""
    nt = surface(name,tone,.62,texture=(shade,(2.7,2.7,.7),.003)).node_tree
    new, link = nt.nodes.new, nt.links.new
    bs = nt.nodes['Principled BSDF']
    split, rows, lap, ramp, mix = (new('ShaderNode'+k) for k in ('SeparateXYZ','Math','Math','ValToRGB','MixRGB'))
    link(new('ShaderNodeNewGeometry').outputs['Position'],split.inputs[0])
    rows.operation, lap.operation = 'DIVIDE', 'FRACT'
    rows.inputs[1].default_value = bord
    link(split.outputs['Z'],rows.inputs[0])
    link(rows.outputs[0],lap.inputs[0])
    a, b = ramp.color_ramp.elements
    a.position, b.position = .08, .3
    a.color, b.color = (.42,.39,.41,1.), (1.,1.,1.,1.)
    link(lap.outputs[0],ramp.inputs[0])
    mix.blend_type, mix.inputs[0].default_value = 'MULTIPLY', .75
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(ramp.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])
    return name


def lysende(name, tone, glow, share, rough=.35, shade=None):
    """A surface with a light of its own that follows the hours."""
    bs = surface(name,tone,rough,0.,shade and (shade,(5.,5.,3.),.002)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(glow)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',share.get(phase,0.),frame)
    return name


for name,tone,shade in (
        ('Betong','c6c1b7','a19b90'), ('Lys betong','dcd8ce','bdb7ab'), ('Våt mur','5e5d55','403f3b'), ('Granitt','a9a59d','7f7b75'), ('Heller','b9b2a6','978f83'), ('Lyse heller','cfc8bb','aea698'), ('Brostein','8f8880','6b655f'),
        ('Asfalt','66686e','505258'), ('Grus','b5a68b','938566'), ('Høstgress','a3964e','7c763a'), ('Strandeng','a48e4c','7b703e'), ('Bed','6f563f','4d3a2a'),
        ('Tre','8f7357','675040'), ('Grått tre','9c9387','756c61'), ('Dekk','b08a5e','86673f'), ('Pæl','6b5744','463a30'), ('Never','e9e4d9','a79f94'), ('Bark','6e5a48','4a3b30'), ('Berg','8d8982','66625e'), ('Teglpipe','9a5a44','6f3f30')):
    surface(name,tone,.82,texture=(shade,(2.4,2.6,3.),.012))
for name,tone in (
        ('Hvit','f4f1e8'), ('Skipshvit','f6f5f0'), ('Skipssvart','23252b'), ('Rød','bd3a2f'), ('Mørkerød','8a2f29'), ('Bunnstoff','8c3a2f'), ('Blå','3a6d9f'), ('Marineblå','2b415f'), ('Grønn','44785c'), ('Mørkegrønn','2f5545'),
        ('Gul','eebb44'), ('Oransje','de7230'), ('Turkis','4a9c9c'), ('Sjøgrå','8f9aa0'), ('Dør','6a4a38'), ('Hud','dba27c'), ('Hår','4a3527'), ('Gummi','2b2c30'), ('Duk','f1e9d8'), ('Not','4b7d72'), ('Bronse','7b8068'), ('Rosa','cf8a86')):
    surface(name,tone,.5)
surface('Jern','34383d',.45,.4)
surface('Stål','c4cacd',.3,.6)
surface('Sink','a3a7a9',.5,.2,('7e8286',(2.,2.,1.4),.006))
surface('Bølgeblikk','8f9698',.5,.25,('6c7276',(9.,9.,.5),.01))
surface('Lykt','ffd08a',.32,glow=6.)
surface('Baklys','ff3a2c',.32,glow=5.)
for name,tone,shade in (
        ('rød','a84034','7f2d26'), ('oker','cf9a48','a37434'), ('hvit','ece7dc','cdc6b8'), ('gul','e6c375','c09a52'), ('blå','7494a8','536f85'), ('grønn','81977b','5f775c'), ('mørkerød','85322b','602420'),
        ('grå','b7bab6','93979a'), ('krem','ead8b4','c9b48a'), ('rust','b26a40','874a2c')):
    bordkledd('Panel '+name,tone,shade)
bordkledd('Domkirkegul','eac774','c9a25a',.07)
for name,tone,shade,course in (('Skifer','5a606b','3f444e',.1), ('Rød panne','9d5341','713a2e',.1), ('Brun panne','775046','51362f',.1), ('Grå panne','7c7f84','5a5d63',.1), ('Spirskifer','55665f','3b4a47',.09)):
    city_bond(surface(name,tone,.7,texture=(shade,(1.2,1.4,2.1),.014)),course=course)
city_bond(surface('Kaistein','b0aaa0',.8,texture=('87827a',(2.4,2.6,3.),.014)),course=.26)
city_paving(material('Heller'),.6,.4,0.)
city_paving(material('Brostein'),.3,.19,0.)

ruter = []
for i,(base,shade,tint,gain) in enumerate((
        ('4a6377','2c3b4c','986549',.02), ('55636b','2f3440','c78747',.05), ('42525f','262c3b','ffc065',.7),
        ('46464a','212127','ffbe73',1.9), ('52463d','292226','f79a3f',1.5), ('57534f','2a2830','ffd291',2.4))):
    ruter.append(lysende('Rute %d'%i,base,tint,{k: v*gain for k,v in dict(dawn=.3,day=.015,evening=.3,dusk=.85,night=1.05).items()},.22,shade))
lysende('Positionslys rød','c8322b','ff2a1c',dict(dawn=.7,day=.1,evening=.5,dusk=3.,night=5.))
lysende('Positionslys grønn','1f9a5c','22ff86',dict(dawn=.7,day=.1,evening=.5,dusk=3.,night=5.))


def rute(rng, varm=False):
    return ruter[rng.choice((2,3,3,4,4,5) if varm else (0,0,1,1,2,3,3,4,4,5))]


for family,tones in (
        ('Høstbjørk',('7d5620','a8761f','c79226','dcab32','eabf45','f3d267','f8e18e')),
        ('Rogn',('6e2a1c','94381f','b84c22','d2682a','e08436','eaa24a','f1be6c')),
        ('Gran',('1f3527','294631','35573a','446a44','557c4e','6a8f5b','84a56c'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))


# --- Small helpers -------------------------------------------------------------------------------

def glatt(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def avstand(p, a, b):
    """Distance of a point from the stretch between two others."""
    u, v = b[0]-a[0], b[1]-a[1]
    t = min(1.,max(0.,((p[0]-a[0])*u+(p[1]-a[1])*v)/(u*u+v*v)))
    return hypot(p[0]-a[0]-t*u,p[1]-a[1]-t*v)


def flate(f, x, d, z, w, h, mat):
    """An upright panel around (x, z) that faces the front."""
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def gulv(f, punkter, z, mat):
    """A level sheet over a counterclockwise outline."""
    f.face([(*p,z) for p in punkter],mat)


def blokk(f, x0, x1, d0, d1, z0, z1, mat, lokk=None):
    """A box given by its limits, without an underside."""
    a, b, c, e = (x0,d0), (x1,d0), (x1,d1), (x0,d1)
    for p,q in ((a,b),(b,c),(c,e),(e,a)):
        f.face([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],mat)
    f.face([(*p,z1) for p in (a,b,c,e)],lokk or mat)


def tårn(f, nivåer, mat, n=8, fase=None, lokk=True, x=0., d=0.):
    """Regular polygons stacked at (height, radius)."""
    fase = pi/n if fase is None else fase
    ring = [(cos(fase+2*pi*i/n),sin(fase+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in nivåer for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(nivåer)-1) for i in range(n)]
            +([tuple(range(n*len(nivåer)-n,n*len(nivåer)))] if lokk else []),mat)


def vegg(f, w, l, hvor):
    """The wall of a w x l house that looks forward, right, left or back. Its own x axis runs along the wall."""
    return f if hvor == 'f' else f.child(w*.5,l*.5,0.,90.) if hvor == 'h' else f.child(-w*.5,l*.5,0.,-90.) if hvor == 'v' else f.child(0.,l,0.,180.)


# --- Timber houses ---------------------------------------------------------------------------------

def vindu(f, x, z, w, h, rng, *, karm='Hvit', varm=False, to=True, gesims=True, d=0.):
    """A casement window: white casing, panes and a small cornice."""
    flate(f,x,d-.012,z,w+.1,h+.1,karm)
    n = 2 if to else 1
    b = w/n
    for i in range(n):
        lys = rute(rng,varm)
        u = x+(i-(n-1)*.5)*b
        flate(f,u,d-.019,z-.17*h,b-.03,.6*h,lys)
        flate(f,u,d-.019,z+.325*h,b-.03,.31*h,lys)
    if gesims:
        f.box(x,d-.035,z+h*.5+.075,w+.17,.07,.035,karm)


def pipe(f, x, d, z, h, rng, k=1.):
    m = rng.choice(('Teglpipe','Teglpipe','Hvit','Granitt'))
    blokk(f,x-.13*k,x+.13*k,d-.11*k,d+.11*k,z-.5*k,z+h,m)
    f.box(x,d,z+h+.02*k,.33*k,.29*k,.05*k,'Granitt')
    f.box(x,d,z+h+.09*k,.15*k,.12*k,.09*k,'Teglpipe')


def saltak(f, w, l, h, m, mat, *, ut=.13, gavl=.13, kant='Hvit', y=0.):
    """A saddle roof with its ridge along the depth: slopes, white barge boards, a ridge cap and gutters."""
    bratt = (m-h)/(w*.5)
    a, low = w*.5+ut, h-bratt*ut
    p, q = y-gavl, y+l+gavl
    for s in (-1,1):
        f.face([(s*a,p,low+.05),(s*a,q,low+.05),(0.,q,m+.05),(0.,p,m+.05)][::s],mat)
        f.face([(s*a,p,low-.03),(s*a,q,low-.03),(s*a,q,low+.05),(s*a,p,low+.05)][::s],kant)
        f.face([(s*a,p,low-.07),(s*a,p,low+.055),(0.,p,m+.055),(0.,p,m-.07)][::-s],kant)
        f.face([(s*a,q,low-.07),(s*a,q,low+.055),(0.,q,m+.055),(0.,q,m-.07)][::s],kant)
        f.tube((s*(a+.03),p+.02,low+.005),(s*(a+.03),q-.02,low+.005),.03,'Sink',n=5)
    f.tube((0.,p+.01,m+.055),(0.,q-.01,m+.055),.04,mat,n=5)


def ark(f, w, l, h, m, s, y, vegg_, mat, rng, b=.44, a=.52):
    """A dormer with its own small gable on the slope that looks left (-1) or right (1), y metres along the ridge."""
    g = f.child(s*w*.5,y,0.,90.*s)
    r = (m-h)/(w*.5)
    y0 = .2
    z0 = h+r*y0+.05
    ze, zp = z0+a, z0+a+.62*b
    inn = lambda z: (z-h-.05)/r
    g.face([(-b,y0,z0-.06),(b,y0,z0-.06),(b,y0,ze),(0.,y0,zp),(-b,y0,ze)],vegg_)
    for t in (-1,1):
        g.face([(t*b,y0,z0-.06),(t*b,inn(ze),ze),(t*b,y0,ze)][::t],vegg_)
        g.face([(t*(b+.07),y0-.08,ze-.05),(t*(b+.07),inn(ze-.05),ze-.05),(0.,inn(zp+.03),zp+.03),(0.,y0-.08,zp+.03)][::t],mat)
        g.face([(t*(b+.07),y0-.08,ze-.12),(t*(b+.07),y0-.08,ze-.045),(0.,y0-.08,zp+.035),(0.,y0-.08,zp-.05)][::-t],'Hvit')
    vindu(g,0.,z0+.5*a,.4,.42,rng,d=y0,gesims=False)


def trehus(f, w, l, h, farge, mat, rng, *, bratt=.85, etg=2, foran=3, langs=4, sider='fhv', mål=(.32,.46), mur=.16, piper=1, arker=(), ut=.13, bånd=True, kant='Hvit', loft=1, varm=False, hopp=None):
    """A timber house. Its gable looks forward, w wide and l deep, h to the eaves. Windows only on the walls that anybody sees."""
    m = h+bratt*w*.5
    blokk(f,-w*.5-.03,w*.5+.03,-.03,l+.03,-.05,mur,'Granitt')
    for y,s in ((0.,1),(l,-1)):
        f.face([(-w*.5,y,mur),(w*.5,y,mur),(w*.5,y,h),(0.,y,m),(-w*.5,y,h)][::s],farge)
    for s in (-1,1):
        f.face([(s*w*.5,0.,mur),(s*w*.5,l,mur),(s*w*.5,l,h),(s*w*.5,0.,h)][::s],farge)
        for y in (0.,l):
            f.box(s*w*.5,y,(h+mur)*.5-.02,.1,.1,h-mur-.04,kant)
    e = (h-mur)/etg
    for hvor in sider:
        g = vegg(f,w,l,hvor)
        bred, n = (l,langs) if hvor in 'hv' else (w,foran)
        for k in range(etg):
            z = mur+e*(k+.54)
            for i in range(n):
                if hopp and hopp(hvor,k,i):
                    continue
                vindu(g,bred*((i+.5)/n-.5)*(.92 if n > 1 else 1.),z,*mål,rng,varm=varm)
            if k and bånd:
                g.box(0.,-.008,mur+e*k,bred-.12,.04,.05,kant)
        if hvor in 'fb' and loft:
            for i in range(loft):
                vindu(g,(i-(loft-1)*.5)*.62,h+.36*(m-h),mål[0]*.95,mål[1]*.88,rng,gesims=False,varm=varm)
    saltak(f,w,l,h,m,mat,ut=ut,kant=kant)
    for i in range(piper):
        pipe(f,.16*w*(1 if i%2 else -1),l*(.3+.42*i) if piper > 1 else l*rng.uniform(.4,.65),m-.1*w,.52,rng)
    for s,y in arker:
        ark(f,w,l,h,m,s,y,farge,mat,rng)
    return m


def dør(f, x, z, w, h, mat='Dør', trapp=0):
    """A panelled door with its frame, and steps in front of it."""
    flate(f,x,-.014,z+h*.5+.03,w+.13,h+.12,'Hvit')
    flate(f,x,-.021,z+h*.5,w,h,mat)
    flate(f,x,-.027,z+h*.78,w*.62,h*.26,ruter[3])
    for i in range(trapp):
        f.box(x,-.12-.13*i,z-.045-.075*i,w+.24+.1*i,.26,.08,'Granitt')


def brygge(f, w, l, h, farge, mat, rng, *, etg=3, bratt=.95, sider='fhv', dører='Hvit'):
    """A wharf: small windows, loading doors on every floor below a hoist in the gable."""
    m = trehus(f,w,l,h,farge,mat,rng,bratt=bratt,etg=etg,foran=3,langs=max(3,round(l/1.05)),sider=sider,mål=(.24,.32),mur=.1,piper=0,ut=.12,bånd=False,loft=0,
               hopp=lambda hvor,k,i: hvor == 'f' and i == 1)
    e = (h-.1)/etg
    for k in range(etg+1):
        z = .1+e*k+.06
        b, a = (.66,.74*e) if k < etg else (.5,.62*(m-h))
        flate(f,0.,-.012,z+a*.5,b+.12,a+.08,'Hvit')
        for s in (-1,1):
            flate(f,s*b*.25,-.019,z+a*.5,b*.5-.025,a-.03,dører)
            for u,v in ((.2,.8),):
                f.box(s*b*.25,-.024,z+a*u,b*.5-.05,.012,.04,'Mørkegrønn')
                f.box(s*b*.25,-.024,z+a*v,b*.5-.05,.012,.04,'Mørkegrønn')
    # The hoist under its small roof.
    f.box(0.,-.36,m-.36,.09,.8,.1,'Tre')
    for s in (-1,1):
        f.face([(s*.32,-.66,m-.2),(s*.32,-.12,m-.2),(0.,-.12,m+.07),(0.,-.66,m+.07)][::s],mat)
    f.tube((0.,-.68,m-.42),(0.,-.68,m-1.15),.01,'Jern',n=3)
    f.box(0.,-.68,m-1.2,.05,.05,.1,'Jern')
    return m


# --- People, trees and things in the street -----------------------------------------------------------

def folk(f, rng, h=.36):
    """Someone in an autumn jacket."""
    h *= rng.uniform(.88,1.08)
    jakke = rng.choice(('Rød','Blå','Marineblå','Gul','Oransje','Turkis','Mørkegrønn','Sjøgrå','Hvit','Mørkerød','Rosa'))
    bukse = rng.choice(('Marineblå','Marineblå','Jern','Dør','Sjøgrå'))
    steg = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*steg,0.),(s*.045*h,0.,.46*h),.045*h,bukse,.055*h,n=4)
        f.tube((s*.115*h,0.,.76*h),(s*.15*h,-s*steg,.45*h),.034*h,jakke,n=3)
    f.tube((0.,0.,.4*h),(0.,0.,.81*h),.115*h,jakke,.115*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,'Hud',n=6,bands=2)
    f.tube((0.,.01*h,.91*h),(0.,.01*h,1.01*h),.078*h,rng.choice(('Hår','Hår','Rød','Marineblå','Gul','Hvit')),.045*h,n=6)


def folkeliv(f, steder, rng, h=.36):
    """Couples and small groups around (x, d, how many)."""
    for x,d,antall in steder:
        a = rng.uniform(0.,2*pi)
        for k in range(antall):
            r = (k-(antall-1)*.5)*.2
            folk(f.child(x+r*cos(a)+rng.uniform(-.03,.03),d+r*sin(a)+rng.uniform(-.03,.03),.02,rng.uniform(0.,360.)),rng,h)


def bjørk(f, h, rng, navn='gate', family='Høstbjørk', n=8):
    """A birch: a pale stem that forks, and a tall, loose crown."""
    lut, r0 = rng.uniform(-.05,.05)*h, .032*h**.7
    f.tube((0.,0.,-.05),(lut,0.,.5*h),r0,'Never' if family == 'Høstbjørk' else 'Bark',.62*r0,n=6)
    f.tube((lut,0.,.5*h),(1.5*lut,.02*h,.92*h),.6*r0,'Never' if family == 'Høstbjørk' else 'Bark',.2*r0,n=5)
    for i in range(3):
        a = 2.1*i+rng.random()
        z = (.36+.1*i)*h
        f.tube((.75*lut,0.,z),(.75*lut+.17*h*cos(a),.17*h*sin(a),z+.2*h),.34*r0,'Never' if family == 'Høstbjørk' else 'Bark',.12*r0,n=4)
    krone = f.child(name='Birch canopy • '+navn)
    først = len(krone.parts.faces)
    for i in range(n):
        t = (i+.35)/n
        a = 2.39996*i+rng.random()*.7
        r = h*.155*sin(pi*(.24+.72*t))**.8
        s = h*rng.uniform(.125,.165)*(1.2-.5*t)
        krone.spray(1.2*lut+r*cos(a),r*sin(a),h*(.4+.53*t),s,s,s*1.28,'%s %d'%(family,rng.randint(2,4)),rng,n=6)
    krone.finish_crown(først)


def gatelykt(f, h=1.25, lys=True, watt=15., armer=1):
    """A cast-iron lamp with one lantern on top, or two on arms."""
    tårn(f,[(0.,.065*h),(.05*h,.065*h),(.08*h,.038*h),(.24*h,.022*h),(.8*h,.015*h)],'Jern',6,lokk=False)
    for q in ((0.,) if armer == 1 else (-.15*h,.15*h)):
        if q:
            f.line([(0.,0.,.76*h),(.6*q,0.,.84*h),(q,0.,.83*h)],.011*h,'Jern',n=4)
        tårn(f,[(.8*h,.03*h),(.83*h,.045*h),(.93*h,.07*h)],'Lykt',6,x=q)
        tårn(f,[(.93*h,.082*h),(.955*h,.075*h),(1.*h,.01*h)],'Jern',6,x=q)
    if lys:
        f.light('Gatelykt',(0.,-.03,.86*h),watt*h*h,.12*h,'ffc27c')


def benk(f, w=.62):
    f.box(0.,0.,.12,w,.17,.025,'Tre')
    f.box(0.,.085,.21,w,.02,.11,'Tre')
    for s in (-1,1):
        f.box(s*w*.4,.01,.055,.03,.15,.11,'Jern')


def bil(f, l, farge, kasse=False):
    """A car along x, its nose towards +x. kasse makes a van of it."""
    b = .4*l
    for x in (-.3,.31):
        for s in (-1,1):
            f.tube((x*l,s*.4*b,.082*l),(x*l,s*.515*b,.082*l),.08*l,'Gummi',n=9)
            f.tube((x*l,s*.51*b,.082*l),(x*l,s*.525*b,.082*l),.045*l,'Stål',n=7)
    topp = .47*l if kasse else .335*l
    under = [(-.5*l,.06*l),(.5*l,.06*l),(.5*l,.17*l),(.27*l,.215*l),(-.5*l,.215*l)]
    f.prism(under,-.5*b,b,farge)
    bak, foran = (-.495*l,.23*l) if kasse else (-.42*l,.2*l)
    tb, tf = (-.49*l,.08*l) if kasse else (-.3*l,.06*l)
    ned, opp = [(bak,-.47*b),(foran,-.47*b),(foran,.47*b),(bak,.47*b)], [(tb,-.41*b),(tf,-.41*b),(tf,.41*b),(tb,.41*b)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*ned[i],.215*l),(*ned[j],.215*l),(*opp[j],topp),(*opp[i],topp)],'Rute 1' if not kasse or i == 1 else farge)
    f.face([(*p,topp) for p in opp],farge)
    if not kasse:
        for s in (-1,1):
            f.beam((-.1*l,s*.452*b,.215*l),(-.1*l,s*.415*b,topp),.03*l,.012*l,farge)
    for s in (-1,1):
        f.box(.5*l,s*.35*b,.145*l,.012*l,.2*b,.035*l,'Lykt')
        f.box(-.5*l,s*.38*b,.165*l,.012*l,.16*b,.035*l,'Baklys')


def pullert(f, x, d, k=1.):
    tårn(f,[(.02,.07*k),(.1*k,.05*k),(.14*k,.085*k),(.18*k,.065*k)],'Jern',7,x=x,d=d)


def fiskekasser(f, x, d, rng, n=6):
    """Fish boxes in small stacks."""
    for i in range(n):
        a, b = x+.27*(i%3)+rng.uniform(-.02,.02), d+.2*(i//3%2)
        for k in range(rng.choice((1,2,2,3))):
            f.box(a,b,.065+.1*k,.25,.17,.09,('Blå','Hvit','Oransje','Blå')[(i+k)%4])


def notbunke(f, x, d, rng, farge='Not', k=1.):
    """A heap of net with its floats."""
    f.lump(x,d,.09*k,.36*k,.24*k,.13*k,farge,rng,n=10,bands=3)
    for i in range(6):
        f.lump(x+rng.uniform(-.28,.28)*k,d+rng.uniform(-.18,.1)*k,.17*k,.045*k,.045*k,.04*k,rng.choice(('Oransje','Gul','Hvit')),n=5,bands=2)


def markedsbod(f, duk, rng):
    """A stall under a striped awning."""
    f.box(0.,0.,.26,1.25,.6,.05,'Tre')
    f.box(0.,-.275,.12,1.23,.02,.22,duk)
    for x in (-.6,.6):
        for d in (-.33,.33):
            f.tube((x,d,0.),(x,d,.86+.12*(d > 0)),.017,'Hvit',n=4)
    n = 7
    for i in range(n):
        x0, x1 = -.72+1.44*i/n, -.72+1.44*(i+1)/n
        mat = duk if i%2 else 'Duk'
        f.face([(x0,-.52,.8),(x1,-.52,.8),(x1,.4,1.02),(x0,.4,1.02)],mat)
        f.face([(x0,-.52,.7),(x1,-.52,.7),(x1,-.52,.8),(x0,-.52,.8)],mat)
    for i in range(9):
        f.lump(-.5+.125*i,rng.uniform(-.18,.12),.32,.06,.07,.05,rng.choice(('Oransje','Rød','Gul','Grønn','Mørkerød','Hvit')),n=6,bands=2)


def fangstmann(f):
    """The harpooner of the square: a man stands in the bow of his little boat, on a plinth of rough granite."""
    tårn(f,[(0.,.62),(.12,.6),(.14,.46),(.55,.4)],'Granitt',7)
    b = f.child(0.,0.,.55,-24.)
    skrog(b,1.15,.36,'Bronse','Bronse',dyp=.15,spiss=True,dekk='Bronse',bunn='Bronse')
    m = b.child(.22,0.,.12,90.)
    h = 1.02
    for s in (-1,1):
        m.tube((s*.09*h,-s*.1*h,0.),(s*.04*h,0.,.46*h),.05*h,'Bronse',.06*h,n=5)
    m.tube((0.,0.,.42*h),(0.,-.05*h,.8*h),.1*h,'Bronse',.13*h,n=7)
    m.lump(0.,-.07*h,.91*h,.07*h,.075*h,.09*h,'Bronse',n=7)
    m.tube((.12*h,-.04*h,.76*h),(.2*h,.1*h,.98*h),.035*h,'Bronse',n=4)
    m.tube((-.12*h,-.05*h,.76*h),(-.05*h,-.32*h,.78*h),.035*h,'Bronse',n=4)
    m.tube((.22*h,.34*h,1.05*h),(.02*h,-.75*h,.8*h),.013*h,'Bronse',n=4)


# --- The quays -----------------------------------------------------------------------------------------

# The tip of the northern wharf, the harbour basin between its two banks and the steamer quay on the right.
innerst, tupp, utenfor = (-9.8,-38.6), (-3.5,-23.4), (-5.8,-19.6)
sørtupp, sørinne = (.4,-21.7), (-.6,-38.6)
vest, øst, nær = -38., 40., -76.
lang = hypot(tupp[0]-innerst[0],tupp[1]-innerst[1])
ux, ud = (tupp[0]-innerst[0])/lang, (tupp[1]-innerst[1])/lang
bryggevei = degrees(atan2(ud,ux))       # the direction of the northern bank
kanter = [((vest,-18.8),utenfor),(utenfor,tupp),(tupp,innerst),(innerst,sørinne),(sørinne,sørtupp),(sørtupp,(øst,-20.7))]


def ved_bryggen(s, ut=0.):
    """A point s metres along the northern bank from its inner end and `ut` metres out from its edge, over the water."""
    return innerst[0]+ux*s+ud*ut, innerst[1]+ud*s-ux*ut


def sørkant(d, inn=0.):
    """x on the southern bank of the basin, `inn` metres behind its edge."""
    return sørinne[0]+(d-sørinne[1])/(sørtupp[1]-sørinne[1])*(sørtupp[0]-sørinne[0])+inn


def øya():
    """The flat ground of the island, its paving and the walls of its quays."""
    g = Frame('Road bed')
    gulv(g,[(vest,nær),(innerst[0],nær),innerst,(vest,innerst[1])],0.,'Brostein')
    gulv(g,[(vest,innerst[1]),innerst,tupp,utenfor,(vest,-18.8)],0.,'Brostein')
    gulv(g,[(innerst[0],nær),(sørinne[0],nær),sørinne,innerst],0.,'Brostein')
    gulv(g,[(sørinne[0],nær),(øst,nær),(øst,-20.7),sørtupp,sørinne],0.,'Brostein')
    for punkter in ([(vest,-57.6),(øst,-57.6),(øst,-55.6),(vest,-55.6)],                         # Storgata
                    [(-4.9,-55.6),(-3.3,-55.6),(-3.3,-46.4),(-4.9,-46.4)],[(-4.9,nær),(-3.3,nær),(-3.3,-57.6),(-4.9,-57.6)],
                    [(2.6,-31.2),(øst,-31.2),(øst,-28.9),(2.6,-28.9)],                            # the street behind the steamer quay
                    [(bro_x(-55.6)-.78,-55.6),(bro_x(-55.6)+.78,-55.6),(bro_x(-25.4)+.78,-25.4),(bro_x(-25.4)-.78,-25.4)]):
        gulv(g,punkter,.006,'Asfalt')
    m, k = Frame('Kaier • murer'), Frame('Quay coping')
    for a,b in kanter:
        for z0,z1,mat in ((hav-.9,hav+.12,'Våt mur'),(hav+.12,.02,'Kaistein')):
            m.face([(*b,z0),(*a,z0),(*a,z1),(*b,z1)],mat)
    # The coping, mitred at the corners.
    linje = [kanter[0][0]]+[b for _,b in kanter]
    normal = [((b[1]-a[1])/hypot(b[0]-a[0],b[1]-a[1]),-(b[0]-a[0])/hypot(b[0]-a[0],b[1]-a[1])) for a,b in kanter]
    indre = []
    for i,p in enumerate(linje):
        n0, n1 = normal[max(0,i-1)], normal[min(len(normal)-1,i)]
        q = .3/(1.+n0[0]*n1[0]+n0[1]*n1[1])
        indre.append((p[0]+(n0[0]+n1[0])*q,p[1]+(n0[1]+n1[1])*q))
    for i in range(len(kanter)):
        k.face([(*linje[i+1],.02),(*linje[i],.02),(*indre[i],.02),(*indre[i+1],.02)],'Granitt')
    # Flagstones round the basin and on the square, with paler bands.
    t = Frame('Quay • paving • torget')
    gulv(t,[(-9.7,-46.4),(-1.4,-46.4),(-1.4,-39.),(-9.7,-39.)],.014,'Heller')
    for i in range(5):
        gulv(t,[(-9.1+1.86*i,-46.3),(-8.95+1.86*i,-46.3),(-8.95+1.86*i,-39.1),(-9.1+1.86*i,-39.1)],.02,'Lyse heller')
    for d in (-44.6,-42.4,-40.2):
        gulv(t,[(-9.6,d),(-1.5,d),(-1.5,d+.15),(-9.6,d+.15)],.026,'Lyse heller')
    s = Frame('Quay • paving • dampskipskaia')
    gulv(s,[(.36,-28.7),(24.6,-28.7),(24.6,-21.3),(.74,-22.2)],.012,'Heller')
    for i in range(8):
        gulv(s,[(3.4+2.9*i,-28.6),(3.55+2.9*i,-28.6),(3.55+2.9*i,-22.2),(3.4+2.9*i,-22.2)],.018,'Lyse heller')
    # Kerbs along the streets.
    r = Frame('Kaier • kantstein')
    for x0,x1,d in ((vest,bro_x(-55.45)-.8,-55.45),(bro_x(-55.45)+.8,-5.,-55.45),(-3.2,øst,-55.45),(vest,-5.,-57.75),(-3.2,øst,-57.75),(2.6,øst,-31.35),(2.6,øst,-28.75)):
        r.box((x0+x1)*.5,d,.03,x1-x0,.12,.07,'Granitt')
    # A timber deck on piles in front of the northern wharves.
    q = Frame('Kaier • treverk',*ved_bryggen(0.),0.,bryggevei)
    q.box(lang*.5+.1,-.42,-.03,lang-.5,.9,.07,'Grått tre')
    for i in range(15):
        for d in (-.12,-.8):
            q.tube((.6+1.1*i,d,hav-.8),(.6+1.1*i,d,-.06),.055,'Pæl',n=6)
        q.tube((.6+1.1*i,-.86,hav-.5),(.6+1.1*i,-.86,.05),.06,'Pæl',n=6)
    for i in range(48):
        q.box(.52+.33*i,-.42,.0085,.02,.88,.006,'Pæl')
    for i in range(8):
        pullert(q,1.4+2.05*i,-.74,.8)


def bryggerekka(rng):
    """The wharves of the northern bank step down towards the sound."""
    s = .35
    for w,h,l,farge,mat,dører in ((2.9,3.05,3.7,'Panel grønn','Skifer','Hvit'),(3.05,3.35,3.9,'Panel rød','Grå panne','Grønn'),(2.8,3.0,4.1,'Panel hvit','Rød panne','Blå'),
                                  (2.75,2.7,4.1,'Panel oker','Skifer','Mørkerød'),(2.35,2.05,3.6,'Panel mørkerød','Bølgeblikk','Hvit')):
        x, d = ved_bryggen(s+w*.5,-.32)
        f = Frame('Brygge • '+farge.split()[1],x,d,0.,bryggevei)
        brygge(f,w,l,h,farge,mat,rng,etg=3 if h > 2.5 else 2,sider='fv' if s < 1. else 'f',dører=dører)
        z = .1+(h-.1)/(3 if h > 2.5 else 2)-.03
        for u in (-.62,.62):
            f.line([(u,0.,z+.06),(u,-.13,z+.1),(u,-.17,z+.05)],.008,'Jern',n=4)
            f.tube((u,-.17,z+.05),(u,-.17,z+.02),.018,'Jern',.055,n=8)
            f.lump(u,-.17,z+.005,.026,.026,.026,'Lykt',n=6)
        f.light('Bryggelys',(0.,-.5,z-.02),3.6,.1,'ffc27c')
        s += w+.14


def kaiene(rng):
    """Everything that stands on the quays: lamps, crates, nets, a crane, vans and people."""
    b = Frame('Kai • ting')
    for d in (-37.2,-34.2,-30.6,-27.,-23.4):
        gatelykt(b.child(sørkant(d,.62),d),1.3)
    for i in range(7):
        gatelykt(b.child(4.6+3.*i,-22.5+.045*i),1.4,armer=2 if i < 5 else 1,lys=i < 6)
    for i in range(9):
        pullert(b,2.6+2.5*i,-21.35+.068*i)
    for i in range(6):
        pullert(b,sørkant(-36.4+2.55*i,.16),-36.4+2.55*i)
    fiskekasser(b,sørkant(-35.9,.5),-35.9,rng,6)
    fiskekasser(b,sørkant(-32.3,.5),-32.3,rng,5)
    notbunke(b,sørkant(-33.6,.9),-33.6,rng)
    notbunke(b,sørkant(-29.2,.8),-29.2,rng,'Oransje',.85)
    fiskekasser(b,sørkant(-25.6,.6),-25.6,rng,6)
    # Goods for the steamer on trolleys, a forklift and two vans.
    for i,(x,d) in enumerate(((6.2,-23.6),(7.1,-23.9),(10.4,-23.3),(11.6,-23.7),(13.,-23.2))):
        b.box(x,d,.07,.6,.42,.04,'Tre')
        for k in range(3):
            b.box(x-.15+.29*(k%2),d,.18+.17*(k//2),.26,.36,.16,('Tre','Hvit','Blå','Grønn','Oransje')[(i+k)%5])
    bil(b.child(8.6,-25.2,0.,8.),1.15,'Hvit',True)
    bil(b.child(12.,-25.9,0.,172.),1.15,'Rød',True)
    bil(b.child(2.9,-26.6,0.,95.),1.,'Blå')
    # A slewing crane on its portal.
    k = b.child(17.2,-22.9,0.,0.)
    for x in (-.55,.55):
        for d in (-.5,.5):
            k.tube((x,d,0.),(.7*x,.7*d,1.5),.06,'Mørkegrønn',n=5)
    k.box(0.,0.,1.52,1.,.95,.12,'Mørkegrønn')
    k.box(-.1,0.,1.95,.85,.7,.75,'Grønn')
    flate(k,-.1,-.36,2.05,.6,.34,'Rute 3')
    k.box(-.1,0.,2.35,.95,.8,.06,'Mørkegrønn')
    for s in (-1,1):
        k.tube((.2,s*.2,1.75),(-2.3,s*.05,4.3),.04,'Mørkegrønn',.025,n=5)
        k.tube((.1,s*.2,2.38),(.35,s*.12,3.2),.03,'Mørkegrønn',n=4)
        k.tube((.35,s*.1,3.2),(-2.3,s*.04,4.3),.012,'Jern',n=3)
    for i in range(7):
        t = (i+.5)/7.
        k.beam((.2-2.5*t,-.2+.15*t,1.75+2.55*t),(.2-2.5*t,.2-.15*t,1.75+2.55*t+.001),.03,.03,'Mørkegrønn')
    k.tube((-2.3,0.,4.3),(-2.3,0.,2.2),.01,'Jern',n=3)
    k.box(-2.3,0.,2.14,.1,.1,.14,'Gul')
    # The low shed where the passengers wait.
    skur = Frame('Kai • venteskur',22.4,-26.7,0.,-1.)
    trehus(skur.child(0.,0.,0.,0.),3.2,2.4,1.5,'Panel hvit','Rød panne',rng,etg=1,foran=4,langs=2,mål=(.34,.6),bratt=.6,piper=0,loft=0,varm=True)
    # On the quays in the evening.
    p = Frame('Folk • kaier')
    folkeliv(p,[(.3,-36.6,1),(.8,-31.4,2),(1.,-27.9,2),(1.4,-24.3,2),(4.6,-24.,3),(5.4,-22.2,2),(6.5,-24.8,1),(7.6,-22.3,3),(9.3,-23.6,2),(9.8,-22.2,2),(11.2,-24.7,3),(12.6,-22.1,1),(14.4,-24.6,2),(15.6,-22.6,2),(18.9,-24.4,2),(21.,-24.2,3)],rng)
    q = p.child(*ved_bryggen(0.),0.,bryggevei)
    folkeliv(q,[(2.1,-.4,2),(5.2,-.38,1),(7.9,-.42,2),(10.7,-.4,2),(13.4,-.35,1)],rng)
    t = Frame('Kai • ting',*ved_bryggen(0.),0.,bryggevei)
    fiskekasser(t,3.6,-.6,rng,4)
    fiskekasser(t,12.,-.6,rng,3)
    notbunke(t,9.1,-.42,rng,'Not',.8)


def torget(rng):
    """The square at the head of the harbour: the harpooner, stalls, benches, birches and lamps."""
    t = Frame('Torget • ting')
    fangstmann(t.child(-5.3,-41.5,.014,0.))
    for x,d,turn,duk in ((-8.5,-42.5,14.,'Rød'),(-8.2,-44.3,6.,'Blå'),(-6.5,-45.4,-4.,'Grønn')):
        markedsbod(t.child(x,d,.014,turn),duk,rng)
    for x,d,turn in ((-7.3,-39.7,180.),(-3.7,-39.6,180.),(-2.,-42.6,90.),(-3.6,-44.,0.)):
        benk(t.child(x,d,.014,turn))
    for x,d in ((-9.3,-39.5),(-6.6,-39.3),(-4.2,-39.2),(-1.7,-39.4),(-5.4,-46.1),(-2.5,-46.1)):
        gatelykt(t.child(x,d,.014),1.35)
    for x,d,h in ((-2.4,-44.9,2.3),(-9.2,-46.,2.5),(-7.4,-46.6,2.2)):
        bjørk(Frame('Bjørk • stammer',x,d,.014,rng.uniform(0.,360.)),h,rng,'torget')
        t.child(x,d,.018).box(0.,0.,.03,.5,.5,.05,'Bed')
    norsk_flagg(t.child(-2.9,-39.9,.02),2.9,.8)
    folkeliv(Frame('Folk • torget'),[(-7.6,-41.8,2),(-7.1,-43.9,3),(-5.5,-43.9,2),(-3.9,-40.6,2),(-6.,-40.2,1),(-3.2,-42.4,3),(-2.6,-41.2,2),(-4.6,-44.9,2),(-3.,-45.6,1),(-9.1,-40.7,2),(-4.,-47.6,2)],rng)


# --- The wooden cathedral -----------------------------------------------------------------------------------

def spissvindu(f, x, z, w, h, rng, varm=True, d=0.):
    """A tall pointed window. z is the sill."""
    def bue(b, topp, ned):
        k = [(-b,ned),(b,ned),(b,topp-1.5*b),(.72*b,topp-.72*b),(0.,topp),(-.72*b,topp-.72*b),(-b,topp-1.5*b)]
        return k
    f.face([(x+u,d-.014,z+v) for u,v in bue(w*.5+.06,h+.09,-.06)],'Hvit')
    for s in (-1,1):
        b = w*.5
        k = [(.014,0.),(b-.012,0.),(b-.012,h-1.5*b),(.72*b,h-.74*b),(.014,h-.05)]
        k = [(s*u,v) for u,v in k][::s]
        f.face([(x+u,d-.021,z+v) for u,v in k],rute(rng,varm))
    f.box(x,d-.035,z-.075,w+.18,.07,.035,'Hvit')


def domkirken(rng):
    """Tromsø domkirke, yellow boards of 1861. The viewer sees the north side and a little of the west front below the steeple."""
    f = Frame('Domkirken',5.75,-45.2,.05,52.)
    w, l, h, bratt = 3.5, 6.2, 2.45, 1.02
    gul = 'Domkirkegul'
    m = h+bratt*w*.5
    blokk(f,-w*.5-.05,w*.5+.05,-.05,l+.05,-.06,.2,'Granitt')
    for y,s in ((0.,1),(l,-1)):
        f.face([(-w*.5,y,.2),(w*.5,y,.2),(w*.5,y,h),(0.,y,m),(-w*.5,y,h)][::s],gul)
    for s in (-1,1):
        f.face([(s*w*.5,0.,.2),(s*w*.5,l,.2),(s*w*.5,l,h),(s*w*.5,0.,h)][::s],gul)
    saltak(f,w,l,h,m,'Spirskifer',ut=.16,gavl=.14)
    # Five bays on the long side, divided by white pilasters.
    n = vegg(f,w,l,'v')
    for i in range(6):
        n.box((i/5.-.5)*(l-.1),-.03,1.3,.11,.08,2.2,'Hvit')
    for i in range(5):
        spissvindu(n,((i+.5)/5.-.5)*l,.72,.42,1.32,rng)
    n.box(0.,-.02,2.3,l-.16,.05,.06,'Hvit')
    # The choir at the east end, lower and narrower.
    k = f.child(0.,l,0.,0.)
    cw, cl, ch = 2.5, 1.5, 1.95
    cm = ch+bratt*cw*.5
    blokk(k,-cw*.5-.04,cw*.5+.04,.06,cl+.04,-.06,.18,'Granitt')
    for s in (-1,1):
        k.face([(s*cw*.5,0.,.18),(s*cw*.5,cl,.18),(s*cw*.5,cl,ch),(s*cw*.5,0.,ch)][::s],gul)
        k.box(s*cw*.5,cl,1.,.1,.1,1.7,'Hvit')
    k.face([(cw*.5,cl,.18),(-cw*.5,cl,.18),(-cw*.5,cl,ch),(0.,cl,cm),(cw*.5,cl,ch)],gul)
    saltak(k,cw,cl-.16,ch,cm,'Spirskifer',ut=.13,gavl=.12,y=.16)
    spissvindu(vegg(k,cw,cl,'v'),0.,.62,.36,1.05,rng)
    # The steeple stands half in front of the west gable.
    b, y = .82, -.28
    for z0,z1,c,mat in ((-.06,.24,b+.05,'Granitt'),(.24,5.05,b,gul),(5.05,5.2,b+.09,'Hvit')):
        blokk(f,-c,c,y-c,y+c,z0,z1,mat)
    for s in (-1,1):
        for e in (-1,1):
            f.box(s*b,y+e*b,2.65,.13,.13,4.75,'Hvit')
            tårn(f,[(5.2,.12),(5.55,.12),(5.62,.15),(6.35,.012)],'Hvit',4,x=s*(b-.06),d=y+e*(b-.06))
    for hvor,turn in (('f',0.),('h',90.),('v',-90.)):
        g = f.child(b*sin(radians(turn)),y-b*cos(radians(turn)),0.,turn)
        for z in (2.62,3.92):
            g.box(0.,-.02,z,2*b-.14,.06,.07,'Hvit')
        for x in (-.24,.24):
            spissvindu(g,x,4.12,.26,.72,rng)
        spissvindu(g,0.,2.86,.4,.9,rng)
        if hvor == 'v':
            spissvindu(g,0.,1.,.36,1.2,rng)
    # Door in the west with its small gable.
    v = f.child(0.,y-b,0.,0.)
    blokk(v,-.52,.52,-.42,-.02,-.02,1.35,gul)
    v.face([(-.52,-.42,1.35),(.52,-.42,1.35),(0.,-.42,1.95)],gul)
    for s in (-1,1):
        v.face([(s*.62,-.5,1.26),(s*.62,-.01,1.26),(0.,-.01,2.),(0.,-.5,2.)][::s],'Spirskifer')
        v.face([(s*.62,-.5,1.2),(s*.62,-.5,1.28),(0.,-.5,2.02),(0.,-.5,1.93)][::-s],'Hvit')
    dør(v.child(0.,-.42),0.,.1,.56,1.02,'Dør',3)
    # The octagonal spire on its broach, and the cross.
    a = b+.05
    tårn(f,[(5.2,a*1.414),(5.75,a*.98)],'Spirskifer',4,x=0.,d=y,lokk=False)
    tårn(f,[(5.6,a*.93),(6.2,a*.76),(10.6,.03)],'Spirskifer',8,x=0.,d=y)
    for i in range(4):
        g = f.child(0.,y,0.,90.*i)
        g.face([(-.17,-.86,5.72),(.17,-.86,5.72),(.17,-.86,6.02),(0.,-.86,6.28),(-.17,-.86,6.02)],'Hvit')
        g.face([(-.1,-.87,5.78),(.1,-.87,5.78),(.1,-.87,5.98),(0.,-.87,6.12),(-.1,-.87,5.98)],'Rute 1')
        for s in (-1,1):
            g.face([(s*.22,-.9,5.96),(s*.22,-.5,5.96),(0.,-.5,6.34),(0.,-.9,6.34)][::s],'Spirskifer')
    f.lump(0.,y,10.66,.07,.07,.07,'Gul',n=8)
    f.box(0.,y,10.95,.03,.03,.5,'Gul')
    f.box(0.,y,11.02,.28,.036,.036,'Gul')
    f.light('Domkirken • flomlys',(-3.1,.6,.3),17.,.3,'ffd9a0',(-1.2,1.2,2.6))
    f.light('Domkirken • flomlys',(-3.1,4.6,.3),17.,.3,'ffd9a0',(-1.2,3.9,1.9))
    f.light('Domkirken • spir',(-2.4,-2.6,2.6),30.,.3,'ffd9a0',(-.2,y,6.6))
    f.light('Domkirken • dør',(0.,-2.6,1.4),5.,.15,'ffc27c')


def sti(g, a, b, w, z, mat):
    """A straight path between two points."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    p, q = (b[1]-a[1])/l*w*.5, -(b[0]-a[0])/l*w*.5
    gulv(g,[(a[0]+p,a[1]+q),(b[0]+p,b[1]+q),(b[0]-p,b[1]-q),(a[0]-p,a[1]-q)],z,mat)


def kirkeparken(rng):
    """The park around the church: worn autumn grass, gravel paths, a white fence, birches and rowans."""
    f = Frame('Continuous park')
    gulv(f,[(-1.2,-55.1),(16.5,-55.1),(16.5,-38.75),(.7,-38.75),(-1.2,-41.4)],.03,'Høstgress')
    g = Frame('Quay • paving • grusganger')
    sti(g,(6.3,-45.95),(10.2,-48.35),1.1,.036,'Grus')
    sti(g,(10.,-48.),(10.,-55.05),.9,.041,'Grus')
    sti(g,(9.8,-48.2),(16.45,-43.4),.8,.046,'Grus')
    sti(g,(-1.1,-51.4),(9.7,-49.6),.7,.051,'Grus')
    k = Frame('Kaier • kantstein')
    for a,b in (((-1.24,-55.16),(9.5,-55.16)),((10.5,-55.16),(16.54,-55.16)),((.7,-38.69),(16.54,-38.69))):
        k.box((a[0]+b[0])*.5,a[1],.03,b[0]-a[0],.1,.09,'Granitt')
    h = Frame('Torget • ting')
    for a,b in ((-1.1,9.4),(10.6,16.4)):
        n = round((b-a)/.21)
        for i in range(n+1):
            h.box(a+(b-a)*i/n,-54.95,.24,.05,.03,.36,'Hvit')
        for z in (.15,.32):
            h.box((a+b)*.5,-54.93,z,b-a,.02,.035,'Hvit')
    for x,d,s,sort in ((8.6,-42.6,2.5,0),(10.9,-41.2,2.7,0),(13.,-42.9,2.6,1),(15.2,-40.8,2.6,0),(12.7,-46.8,2.5,0),(15.2,-46.4,2.7,0),(13.6,-50.4,2.6,0),(15.6,-53.2,2.6,1),(11.8,-53.8,2.3,0),(8.1,-53.9,2.2,0),(4.3,-54.,2.1,1),(.5,-53.9,2.3,0),(-.5,-49.9,2.,0),(6.4,-40.2,2.3,0),(3.4,-39.6,2.1,0)):
        bjørk(Frame('Bjørk • stammer',x,d,.03,rng.uniform(0.,360.)),s,rng,'kirkeparken',('Høstbjørk','Rogn')[sort])
    for x,d,turn in ((9.2,-51.6,90.),(10.9,-50.6,-90.),(12.4,-45.1,34.),(3.2,-51.5,-9.)):
        benk(h.child(x,d,.036,turn))
    for x,d in ((9.35,-47.),(10.75,-52.6),(13.6,-44.7),(2.4,-50.2),(6.9,-50.7)):
        gatelykt(h.child(x,d,.036),1.3)
    folkeliv(Frame('Folk • kirkeparken'),[(8.6,-46.9,3),(10.1,-49.8,2),(12.2,-46.1,2),(15.,-44.2,2),(1.2,-51.,2),(5.4,-50.4,1),(10.,-53.4,2),(7.4,-46.,2)],rng)


# --- Boats -----------------------------------------------------------------------------------------------

def skrog(f, l, b, ton, kant, *, dyp=.15, spiss=False, dekk='Dekk', bunn='Bunnstoff'):
    """A hull along x with its bow towards +x: antifouling, topsides, a coloured sheer strake and a deck behind low bulwarks."""
    if spiss:
        snitt = (-.5,.04,1.3),(-.44,.4,1.1),(-.32,.76,.95),(-.1,1.,.86),(.12,.98,.87),(.3,.74,1.),(.42,.38,1.18),(.5,.03,1.44)
    else:
        snitt = (-.5,.74,.96),(-.38,.92,.9),(-.16,1.,.85),(.08,.98,.88),(.27,.77,1.),(.41,.4,1.18),(.51,.02,1.44)
    før = None
    for u,k,h in snitt:
        r, topp = b*.5*k, dyp*l*h
        sider = [[(u*(.94 if j == 0 else .975 if j == 1 else 1.)*l,s*r*w,z) for j,(w,z) in enumerate(((.25,-.1*l),(.88,.02*l),(.99,.72*topp),(1.02,topp),(.9,topp),(.88,topp-.035*l)))] for s in (-1,1)]
        if før:
            for m,c in enumerate(sider):
                for j,mat in enumerate((bunn,ton,kant,kant,ton)):
                    q = [før[m][j],c[j],c[j+1],før[m][j+1]]
                    f.face(q[::-1] if m else q,mat)
            f.face([før[0][-1],sider[0][-1],sider[1][-1],før[1][-1]],dekk)
        else:
            f.face(sider[0][:4]+sider[1][3::-1],ton)
        før = sider


def hytte(f, x0, x1, w, z0, h, tone, tak, rng, *, skrå=.03, ruter_=2, foran=2):
    """A deckhouse with a raking front, windows all round and a lid that overhangs."""
    ned, opp = [(x0,-w*.5),(x1,-w*.5),(x1,w*.5),(x0,w*.5)], [(x0,-w*.47),(x1-skrå,-w*.47),(x1-skrå,w*.47),(x0,w*.47)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*ned[i],z0),(*ned[j],z0),(*opp[j],z0+h),(*opp[i],z0+h)],tone)
    f.box((x0+x1-skrå)*.5,0.,z0+h+.012,x1-x0+.05,w*1.06,.024,tak)
    l = x1-x0-skrå
    for s in (-1,1):
        for i in range(ruter_):
            a, b = x0+l*(i+.14)/ruter_, x0+l*(i+.86)/ruter_
            f.face([(a,s*(w*.4905),z0+.5*h),(b,s*(w*.4905),z0+.5*h),(b,s*(w*.4785),z0+.86*h),(a,s*(w*.4785),z0+.86*h)][::-s],rute(rng))
    for i in range(foran):
        a, b = w*.92*((i+.1)/foran-.5), w*.92*((i+.9)/foran-.5)
        f.face([(x1-.5*skrå+.006,a,z0+.5*h),(x1-.5*skrå+.006,b,z0+.5*h),(x1-.86*skrå+.006,b,z0+.86*h),(x1-.86*skrå+.006,a,z0+.86*h)],rute(rng))


def sjark(f, l, ton, kant, rng, tak='Hvit'):
    """A small fishing boat of the coast: wheelhouse forward of the middle, mast and boom, net drum and floats."""
    skrog(f,l,.35*l,ton,kant,dyp=.155)
    z = .1*l
    hytte(f,-.03*l,.19*l,.21*l,z,.215*l,'Skipshvit',tak,rng,skrå=.035*l)
    f.box(.265*l,0.,z+.045*l,.13*l,.15*l,.05*l,'Skipshvit')
    topp = z+.24*l
    f.tube((.05*l,0.,topp),(.03*l,0.,topp+.34*l),.011*l,'Oransje' if tak != 'Oransje' else 'Hvit',.007*l,n=5)
    f.box(.035*l,0.,topp+.2*l,.012*l,.16*l,.012*l,'Stål')
    f.box(.055*l,0.,topp+.08*l,.05*l,.1*l,.022*l,'Hvit')
    f.lump(.03*l,0.,topp+.352*l,.012*l,.012*l,.014*l,'Lykt',n=5,bands=2)
    f.tube((-.05*l,0.,z+.02*l),(-.05*l,0.,z+.36*l),.012*l,'Stål',n=5)
    f.tube((-.05*l,0.,z+.3*l),(-.4*l,0.,z+.38*l),.009*l,'Stål',n=4)
    for a,b in (((.03*l,0.,topp+.32*l),(.49*l,0.,.21*l)),((.03*l,0.,topp+.32*l),(-.47*l,-.1*l,.14*l)),((.03*l,0.,topp+.32*l),(-.47*l,.1*l,.14*l))):
        f.tube(a,b,.0028*l,'Jern',n=3)
    f.tube((-.33*l,-.09*l,z+.06*l),(-.33*l,.09*l,z+.06*l),.052*l,rng.choice(('Not','Oransje','Grønn')),n=9)
    for s in (-1,1):
        f.tube((-.33*l,s*.092*l,z+.06*l),(-.33*l,s*.105*l,z+.06*l),.066*l,'Stål',n=9)
        for x in (-.22,.02,.2):
            f.lump(x*l,s*.186*l*(1. if x < .1 else .92),.09*l,.02*l,.017*l,.03*l,rng.choice(('Oransje','Hvit','Oransje')),n=6)
    for i in range(3):
        f.box(-.17*l+.012*l*i,(-.06+.06*i)*l,z+.03*l,.08*l,.055*l,.05*l,('Blå','Hvit','Oransje')[i])
    f.box(.5*l,0.,.2*l,.012*l,.02*l,.03*l,'Hvit')


def snekke(f, l, ton, rng):
    """A double-ended motor boat in varnish or white with a small cabin."""
    skrog(f,l,.36*l,ton,'Tre' if ton == 'Hvit' else 'Hvit',dyp=.15,spiss=True)
    hytte(f,.0,.24*l,.2*l,.1*l,.12*l,'Hvit' if ton != 'Hvit' else 'Tre','Hvit',rng,skrå=.05*l,ruter_=2,foran=2)
    f.box(-.22*l,0.,.12*l,.05*l,.26*l,.02*l,'Tre')
    f.tube((-.3*l,0.,.1*l),(-.34*l,0.,.24*l),.008*l,'Stål',n=4)
    f.face([(-.36*l,-.004*l,.18*l),(-.36*l,-.004*l,.24*l),(-.45*l,-.004*l,.23*l),(-.45*l,-.004*l,.17*l)],'Rød')


def robåt(f, l, rng, ton='Tre', ror=True):
    """A clinker rowing boat of the north with high stems, and somebody at the oars."""
    skrog(f,l,.3*l,ton,'Rød' if ton != 'Rød' else 'Hvit',dyp=.12,spiss=True,bunn=ton)
    for x in (-.24,.02,.24):
        f.box(x*l,0.,.1*l,.05*l,.26*l,.015*l,'Dekk')
    if ror:
        folk(f.child(.02*l,0.,.04*l,-90.),rng,.3)
        for s in (-1,1):
            f.tube((.06*l,s*.07*l,.17*l),(.16*l,s*.5*l,.0),.007*l,'Dekk',n=4)


def seil(f, at, m, k, mat):
    g = [[at(i/k,j/m) for i in range(k+1)] for j in range(m+1)]
    for j in range(m):
        for i in range(k):
            f.face([g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]],mat)


def seilbåt(f, l, stripe, rng, vind=0.):
    """A sailing boat. vind is the side her sails fill to, 0 leaves her moored under bare poles."""
    skrog(f,l,.29*l,'Hvit',stripe,dyp=.135)
    hytte(f,-.12*l,.22*l,.15*l,.09*l,.075*l,'Skipshvit','Skipshvit',rng,skrå=.09*l,ruter_=3,foran=1)
    mx, h = .1*l, 1.28*l
    f.tube((mx,0.,.1*l),(mx,0.,h),.011*l,'Skipshvit',.008*l,n=5)
    f.tube((mx,-.075*l,.66*l),(mx,.075*l,.66*l),.004*l,'Stål',n=3)
    for a in ((.49*l,0.,.18*l),(-.49*l,0.,.14*l),(mx,-.13*l,.13*l),(mx,.13*l,.13*l)):
        f.tube((mx,0.,h-.02*l),a,.0022*l,'Jern',n=3)
    if vind:
        v = vind
        f.tube((mx,0.,.24*l),(-.36*l,.12*l*v,.24*l),.009*l,'Skipshvit',n=4)
        seil(f,lambda u,t: (mx-.012*l-.44*l*u*(1.-t)**.85,v*(.12*l*u*(1.-t)+.075*l*sin(pi*u)*(1.-.7*t)),.255*l+t*.97*l),6,4,'Duk')
        seil(f,lambda u,t: (.47*l-(.47*l-mx)*(.98*t+(1.-t)*u*.96),v*(.02*l+.075*l*sin(pi*u)*(1.-t)+.06*l*u*(1.-t)),.2*l+t*.92*l*(1.-.02*u)),6,4,'Duk')
    else:
        f.tube((mx,0.,.25*l),(-.36*l,0.,.24*l),.03*l,stripe,.022*l,n=6)


def måke(f, w):
    """A gull on stiff wings."""
    f.lump(0.,0.,0.,.09*w,.24*w,.075*w,'Hvit',n=6)
    f.tube((0.,-.2*w,.01*w),(0.,-.32*w,-.005*w),.035*w,'Gul',.01*w,n=4)
    for s in (-1,1):
        f.face([(s*.05*w,-.1*w,.03*w),(s*.3*w,-.14*w,.13*w),(s*.3*w,.03*w,.12*w),(s*.05*w,.1*w,.03*w)][::s],'Hvit')
        f.face([(s*.3*w,-.14*w,.13*w),(s*.52*w,.02*w,.08*w),(s*.3*w,.03*w,.12*w)][::s],'Sjøgrå')


for navn,tone in (('Flaggrød','b9303a'),('Flagghvit','f4f1ea'),('Flaggblå','26406e')):
    surface(navn,tone,.6)


def norsk_flagg(f, h, l, o=0.):
    """A Norwegian flag on a white pole. The cloth is an object of its own, so that the breeze can move it."""
    f.tube((0.,0.,0.),(0.,0.,h),.012+.005*h,'Hvit',.008,n=6)
    f.lump(0.,0.,h+.015,.022,.022,.022,'Gul',n=6)
    us, vs = (0,2,4,6,7,9,10,12,14,16,18,20,22), (0,3,6,7,9,10,13,16)
    b = city_parts()
    punkt = [(l*u/22.,.1*l*u/22.*sin(.3*u+.05*v),-l*v/22.-.1*l*(u/22.)**2) for u in us for v in vs]
    n = len(vs)
    def farge(i, j):
        u, v = us[i], vs[j]
        return 'Flaggblå' if u == 7 or v == 7 else 'Flagghvit' if u in (6,9) or v in (6,9) else 'Flaggrød'
    for tone in ('Flaggrød','Flagghvit','Flaggblå'):
        flater = [(i*n+j,i*n+j+1,i*n+j+n+1,i*n+j+n) for i in range(len(us)-1) for j in range(n-1) if farge(i,j) == tone]
        brukt = sorted({k for q in flater for k in q})
        b.add([punkt[k] for k in brukt],[tuple(brukt.index(k) for k in q) for q in flater],tone)
    q = f.p(0.,0.,.985*h)
    b.draw('Norsk flagg',C*q.x-S*q.y,S*q.x+C*q.y,q.z,radians(16.+o))['breeze'] = 1.


def avrundet(x0, x1, b, nese, n=7):
    """The outline of a deck with a rounded front, counterclockwise."""
    k = [(x1-nese+nese*sin(pi*.5*i/n),-b*cos(pi*.5*i/n)) for i in range(n+1)]
    return [(x0,-b)]+k+[(u,-d) for u,d in k[-2::-1]]+[(x0,b)]


def skive(f, omriss, z0, z1, mat, topp=None):
    """An upright prism over a counterclockwise outline, without an underside."""
    for a,b in zip(omriss,omriss[1:]+omriss[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in omriss],topp or mat)


def hurtigrute(f, l, rng):
    """The coastal steamer, black below and white above with a red line between, and no name on her. The bow is at +x and the viewer sees the +d side."""
    b, h = .15*l, .083*l
    snitt = ((-.5,.5,1.04),(-.475,.76,1.01),(-.42,.95,.98),(-.3,1.,.96),(.12,1.,.96),(.25,.9,1.),(.35,.66,1.08),(.43,.36,1.18),(.485,.1,1.28),(.505,.012,1.32))
    lag = (0.,'Bunnstoff'),(.2,'Skipssvart'),(.7,'Skipssvart'),(.78,'Rød'),(1.,'Skipshvit')
    før = None
    for u,k,t in snitt:
        def rail(s):
            ut = [((u-.02*max(0.,(u-.2)/.3))*l,s*b*.5*k*.5,-.3*h)]
            for j,(z,_) in enumerate(lag):
                w = .8+.2*z**.7 if u > -.4 else .7+.3*z
                ut.append(((u-.045*max(0.,(u-.2)/.3)*(1.-z)+(.03*(z-1.) if u < -.45 else 0.))*l*1.,s*b*.5*k*w,z*h*t))
            return ut
        sider = [rail(-1),rail(1)]
        if før:
            for m,c in enumerate(sider):
                for j in range(len(lag)):
                    q = [før[m][j],c[j],c[j+1],før[m][j+1]]
                    f.face(q[::-1] if m else q,lag[j][1] if j else 'Bunnstoff')
            f.face([før[0][-1],sider[0][-1],sider[1][-1],før[1][-1]],'Dekk')
        else:
            for j in range(len(lag)):
                f.face([sider[0][j],sider[0][j+1],sider[1][j+1],sider[1][j]],lag[j][1] if j else 'Bunnstoff')
        før = sider
    # Portholes, the side port with the ramp for the goods and the anchor.
    q = f.child(0.,b*.5,0.,180.)
    for i in range(27):
        x = (-.4+.0245*i)*l
        if -.05 < x/l < .06:
            continue
        ned = .03*max(0.,x/l-.2)*l
        tårn_ = q.child(-x,.012+.55*ned,.6*h,0.)
        flate(tårn_,0.,0.,0.,.011*l,.011*l,rute(rng))
        flate(tårn_,.0,-.006+.004,.29*h,.011*l,.0095*l,rute(rng,True))
    flate(q,-.005*l,-.003,.52*h,.062*l,.5*h,'Mørkerød')
    flate(q,-.005*l,-.008,.52*h,.05*l,.44*h,'Rute 5')
    # White decks, shorter and shorter, with an open gallery on each.
    e, z = .0285*l, .965*h
    for n,(x0,x1,w,nese) in enumerate(((-.47,.27,.985,.07),(-.44,.235,.95,.065),(-.36,.2,.9,.06))):
        z0 = z+n*e
        skive(f,avrundet(x0*l,x1*l,b*.5*w*.93,nese*l),z0,z0+e-.004*l,'Skipshvit')
        skive(f,avrundet((x0-.006)*l,(x1+.006)*l,b*.5*w,nese*l),z0+e-.004*l,z0+e,'Skipshvit','Dekk')
        q = f.child(0.,b*.5*w*.93,0.,180.)
        langs = x1-nese-x0-.02
        antall = round(langs/(.0215 if n != 1 else .027))
        for i in range(antall):
            x = x0+.012+langs*(i+.5)/antall
            flate(q,-x*l,-.005,z0+.5*e,(.011 if n != 1 else .019)*l,.0125*l,rute(rng,i%3 == 0))
        for i in range(round((x1-x0-nese)/.045)):
            x = (x0+.01+.045*i)*l
            f.box(x,b*.5*w*.985,z0+.5*e,.0025*l,.003*l,e-.004*l,'Skipshvit')
        # A rail along the edge of the deck above.
        for z1 in (.45,.95):
            f.tube(((x0+.0)*l,b*.5*w*.985,z0+e+z1*.013*l),((x1-nese)*l,b*.5*w*.985,z0+e+z1*.013*l),.0011*l,'Skipshvit',n=3)
    topp = z+3*e
    # The bridge with its wings and a band of windows.
    skive(f,avrundet(.05*l,.165*l,b*.42,.04*l),topp,topp+.027*l,'Skipshvit')
    f.box(.135*l,0.,topp+.0135*l,.028*l,b*1.02,.02*l,'Skipshvit')
    for i in range(7):
        a = pi*.5*(i-3)/3.6
        k = f.child((.125+.04*cos(a)+.0015)*l,b*.42*sin(a)*1.012,0.,90.+degrees(a)*.62)
        flate(k,0.,0.,topp+.0165*l,.0165*l,.0115*l,'Rute 4' if i%2 else 'Rute 1')
    q = f.child(0.,b*.51,0.,180.)
    flate(q,-.135*l,-.004,topp+.0165*l,.023*l,.0095*l,'Rute 1')
    q = f.child(0.,b*.42,0.,180.)
    for i in range(3):
        flate(q,-(.062+.021*i)*l,-.004,topp+.0165*l,.015*l,.0115*l,rute(rng))
    f.box(.1*l,0.,topp+.029*l,.135*l,b*.9,.0045*l,'Skipshvit')
    # The funnel: red with a white band and a black top, raked aft.
    for z0,z1,mat in ((0.,.036,'Rød'),(.036,.046,'Skipshvit'),(.046,.056,'Rød'),(.056,.07,'Skipssvart')):
        def ring(z):
            c = -.03-.16*z
            return [((c+.034*cos(2*pi*i/14))*l,.021*sin(2*pi*i/14)*l,topp+z*l) for i in range(14)]
        p, r = ring(z0), ring(z1)
        for i in range(14):
            j = (i+1)%14
            f.face([p[i],p[j],r[j],r[i]],mat)
        if z1 > .065:
            f.face(r,'Jern')
    f.box(-.03*l,0.,topp+.008*l,.1*l,b*.52,.016*l,'Skipshvit')
    f.box(-.24*l,0.,topp+.01*l,.09*l,b*.5,.02*l,'Skipshvit')
    # Masts, derricks on the foredeck, the hatch and the flag.
    for x,z0,z1 in ((.085,topp+.03*l,.09),(-.3,topp,.1)):
        f.tube((x*l,0.,z0),((x-.006)*l,0.,z0+z1*l),.0036*l,'Skipshvit',.002*l,n=5)
        f.box((x-.004)*l,0.,z0+.62*z1*l,.004*l,.05*l,.003*l,'Skipshvit')
        f.lump((x-.006)*l,0.,z0+z1*l+.004*l,.004*l,.004*l,.005*l,'Lykt',n=5,bands=2)
    fz = 1.04*h
    f.box(.315*l,0.,fz+.006*l,.05*l,.055*l,.02*l,'Grønn')
    f.tube((.285*l,0.,fz),(.283*l,0.,fz+.115*l),.0045*l,'Gul',.003*l,n=6)
    for s in (-1,1):
        f.tube((.286*l,s*.01*l,fz+.02*l),(.39*l,s*.022*l,fz+.082*l),.0024*l,'Gul',n=4)
    f.tube((.283*l,0.,fz+.112*l),(.5*l,0.,1.3*h),.0009*l,'Jern',n=3)
    f.tube((.283*l,0.,fz+.112*l),(.081*l,0.,topp+.112*l),.0009*l,'Jern',n=3)
    f.tube((.081*l,0.,topp+.112*l),(-.305*l,0.,topp+.097*l),.0009*l,'Jern',n=3)
    f.tube((-.305*l,0.,topp+.097*l),(-.49*l,0.,1.03*h),.0009*l,'Jern',n=3)
    # Lifeboats in their davits.
    for i in range(4):
        x = -.33+.083*i
        k = f.child(x*l,b*.46,topp+.011*l)
        skrog(k,.062*l,.02*l,'Oransje','Hvit',dyp=.2,spiss=True,dekk='Oransje',bunn='Oransje')
        k.box(0.,0.,.0145*l,.04*l,.014*l,.008*l,'Oransje')
        for s in (-1,1):
            f.tube(((x+.022*s)*l,b*.38,topp),((x+.022*s)*l,b*.47,topp+.033*l),.002*l,'Skipshvit',n=4)
    for i in range(10):
        folk(f.child((-.4+.066*i)*l,b*.43,z+(1 if i%3 else 2)*e if i < 9 else fz,rng.uniform(120.,240.)),rng,.3)
    norsk_flagg(f.child(-.488*l,0.,1.02*h),.078*l,.052*l)
    for x in (-.34,-.12,.1):
        f.light('Kystruta',(x*l,b*.85,z+1.7*e),6.,.3,'ffd59a',(x*l,b*.4,z+.3*e))
    f.light('Kystruta • skorstein',(-.03*l,b*.6,topp+.02*l),3.4,.2,'ffd59a',(-.037*l,0.,topp+.045*l))


# kind, x, d, heading, length, strength of the wake, colour, sheer or roof
flåte = [('sjark',-2.1,-17.2,232.,1.9,.9,'Hvit','Blå'), ('sjark',1.,-7.7,184.,1.5,.8,'Blå','Hvit'), ('seilbåt',4.2,-5.9,170.,1.45,.35,'Marineblå',1.), ('snekke',-1.7,-9.6,24.,1.15,.75,'Hvit',''),
         ('robåt',-5.6,-15.6,38.,.95,.2,'Tre',''), ('seilbåt',-2.9,-6.4,12.,1.3,.3,'Rød',-1.), ('snekke',11.6,-8.1,200.,1.2,.7,'Tre',''),
         ('seilbåt',-19.4,-10.4,18.,2.,.35,'Turkis',-1.), ('sjark',-26.5,-14.2,8.,2.,.8,'Rød','Hvit'), ('snekke',-14.6,-7.4,190.,1.2,.7,'Hvit',''), ('sjark',19.6,-10.6,176.,1.9,.85,'Hvit','Rød'),
         ('seilbåt',24.6,-7.4,168.,1.7,.3,'Oransje',1.), ('snekke',28.6,-14.4,14.,1.4,.7,'Tre',''), ('seilbåt',-30.8,-8.2,164.,1.6,.3,'Blå',1.)]


def båt(f, kind, l, a, b, rng):
    if kind == 'sjark':
        sjark(f,l,a,b,rng,tak=rng.choice(('Hvit','Hvit','Oransje','Blå')))
    elif kind == 'seilbåt':
        seilbåt(f,l,a,rng,b if isinstance(b,float) else 0.)
    elif kind == 'snekke':
        snekke(f,l,a,rng)
    else:
        robåt(f,l,rng,a,ror=b != 'tom')


def havna(rng):
    """Everything afloat: boats on the sound, the fishing boats of the basin and the steamer at her quay."""
    f = Frame('Båter • sundet')
    for kind,x,d,kurs,l,_,a,b in flåte:
        k = f.child(x,d,hav,kurs)
        båt(k,kind,l,a,b,rng)
        if kind == 'sjark':
            folk(k.child(-.2*l,.02*l,.1*l,rng.uniform(0.,360.)),rng,.3)
    # A floating jetty in the basin and boats on both sides of it.
    b = Frame('Båter • havna')
    p = b.child(-4.6,-37.9,hav,bryggevei+2.)
    p.box(4.4,0.,.09,8.8,.62,.14,'Grått tre')
    for i in range(23):
        p.box(.2+.38*i,0.,.163,.02,.6,.008,'Pæl')
    for i in range(5):
        for s in (-1,1):
            p.tube((.5+1.95*i,s*.36,-.5),(.5+1.95*i,s*.36,.62),.05,'Pæl',n=6)
    p.box(-.35,0.,.33,1.1,.5,.04,'Grått tre')
    for i,(kind,l,a,c) in enumerate((('snekke',1.3,'Hvit',''),('robåt',1.05,'Tre','tom'),('seilbåt',1.75,'Marineblå',0),('snekke',1.35,'Tre',''))):
        båt(p.child(1.05+1.95*i,.88,0.,97.+rng.uniform(-4.,4.)),kind,l,a,c,rng)
    for i,(kind,l,a,c) in enumerate((('robåt',1.05,'Rød','tom'),('seilbåt',1.6,'Rød',0),('snekke',1.3,'Hvit',''),('robåt',1.,'Hvit','tom'))):
        båt(p.child(1.15+1.95*i,-.86,0.,-94.+rng.uniform(-4.,4.)),kind,l,a,c,rng)
    folkeliv(p,[(2.,.02,2),(6.6,0.,1)],rng)
    # Fishing boats along the northern wharves and the quay opposite.
    n = b.child(*ved_bryggen(0.),0.,bryggevei)
    for s,l,a,c,snu in ((2.6,2.3,'Hvit','Blå',0),(5.8,2.55,'Blå','Hvit',180),(9.1,2.2,'Hvit','Grønn',0),(12.2,2.45,'Rød','Hvit',0),(15.,1.7,'Grønn','Hvit',180)):
        k = n.child(s,-1.33-.02*l,hav,float(snu)+rng.uniform(-2.,2.))
        sjark(k,l,a,c,rng,tak=rng.choice(('Hvit','Oransje','Hvit')))
        for e in (-.42,.42):
            n.tube((s+e*l,-1.1,hav+.16*l),(s+1.25*e*l,-.76,.09),.008,'Dekk',n=3)
    s = b.child(*sørinne,0.,degrees(atan2(sørtupp[1]-sørinne[1],sørtupp[0]-sørinne[0])))
    for t,l,a,c,snu in ((2.6,2.1,'Blå','Hvit',0),(6.1,2.5,'Hvit','Rød',180),(9.6,2.3,'Mørkegrønn','Hvit',0),(13.2,2.6,'Hvit','Blå',180)):
        k = s.child(t,.52+.02*l,hav,float(snu)+rng.uniform(-2.,2.))
        sjark(k,l,a,c,rng,tak=rng.choice(('Hvit','Blå','Hvit')))
        for e in (-.42,.42):
            s.tube((t+e*l,.3,hav+.16*l),(t+1.2*e*l,-.14,.1),.008,'Dekk',n=3)
    for t in (1.2,4.3,7.9,11.4,15.):
        for z in (hav+.1,hav+.32):
            s.tube((t,.03,z),(t,.13,z),.1,'Gummi',n=9)
    # The steamer, her gangway and her moorings.
    x, d, l = skip
    h = Frame('Kystruta',x,d,hav,181.4)
    hurtigrute(h,l,rng)
    bd.plume('Kystruta',x+.55,d+.02,hav+3.13,1.8,mouth=.15,lean=.62,wide=.12,haze=.04,seed=5,paint=False)
    g = Frame('Kai • ting')
    g.beam((x+.9,-21.25,.05),(x-.35,-20.42,.5),.22,.03,'Grått tre')
    for s in (-1,1):
        g.tube((x+.9,-21.25+s*.1,.22),(x-.35,-20.42+s*.1,.68),.012,'Hvit',n=4)
    for a,c in ((-.46,2.3),(-.37,1.5),(.3,-1.3),(.44,-1.6)):
        g.tube((x+a*l,d-.42-.5*(a > -.4),hav+1.12),(x+a*l+c,-21.35,.12),.011,'Dekk',n=3)
    m = Frame('Måker')
    for x,d,z,w,t in ((-6.2,-29.,2.7,.42,30.),(-5.4,-31.,3.1,.42,70.),(-1.2,-24.5,2.2,.4,-40.),(-.4,-13.6,2.4,.4,15.),(3.1,-10.4,3.,.38,150.),(-8.,-20.,2.9,.4,-100.),(1.9,-27.6,2.5,.4,60.),(-3.3,-34.6,2.,.42,-10.),(12.6,-17.,3.2,.4,120.),(-16.,-16.4,2.6,.4,40.),(21.,-16.,2.8,.4,-60.)):
        måke(m.child(x,d,z,t),w)


# --- Water ----------------------------------------------------------------------------------------------------

skip = 4.9, -19.5, 13.2                 # the steamer: x, d, length


def vann():
    """The sound: dark blue, paler along the shores, with silky lanes, wakes, foam and the paths of the low sun."""
    tre = material('Fjord').node_tree
    ny, link = tre.nodes.new, tre.links.new
    bs = tre.nodes['Principled BSDF']
    tre.nodes['Bump'].inputs['Distance'].default_value = .022
    for slot,verdi in (('Roughness',.16),('Metallic',.2),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = verdi
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('10395f')
    ramp.color_ramp.elements[1].color = color('1f6390')
    ut = ramp.outputs[0]
    def felt(navn):
        node = ny('ShaderNodeAttribute')
        node.attribute_name = navn
        return node.outputs['Fac']
    def regn(op, a, b):
        node = ny('ShaderNodeMath')
        node.operation = op
        for plugg,v in zip(node.inputs,(a,b)):
            if isinstance(v,float):
                plugg.default_value = v
            else:
                link(v,plugg)
        return node
    for navn,tone in (('Grunne','3d8f98'),('Silke','6fa6c4')):
        mix = ny('ShaderNodeMixRGB')
        link(felt(navn),mix.inputs[0])
        link(ut,mix.inputs[1])
        mix.inputs[2].default_value = color(tone)
        ut = mix.outputs[0]
    link(ut,bs.inputs['Base Color'])
    def korn(skala, lav, høy):
        støy, bånd, mål = ny('ShaderNodeTexNoise'), ny('ShaderNodeMapRange'), ny('ShaderNodeVectorMath')
        mål.operation = 'MULTIPLY'
        mål.inputs[1].default_value = skala
        link(ny('ShaderNodeNewGeometry').outputs['Position'],mål.inputs[0])
        link(mål.outputs[0],støy.inputs[0])
        støy.inputs['Scale'].default_value, støy.inputs['Detail'].default_value = 1., 2.6
        bånd.inputs['From Min'].default_value, bånd.inputs['From Max'].default_value = lav, høy
        link(støy.outputs['Fac'],bånd.inputs[0])
        return bånd.outputs[0]
    # The sun goes down on the right and comes up on the left. At night the warm church and the green sky lie on the water.
    glitter, strøk = korn((1.5,4.6,1.),.5,.68), korn((1.1,3.4,1.),.4,.66)
    lys = [bs.outputs[0]]
    for navn,tone,andel,mønster in (('Kveld','ffbe86',dict(evening=1.05,dusk=.16),glitter),('Morgen','ffc9a0',dict(dawn=.75),glitter),('Kirkelys','ffb765',dict(night=.62,dusk=.4,evening=.05),strøk),('Nordlys','4fe6a0',dict(night=.075,dusk=.012),strøk)):
        styrke = regn('MULTIPLY',felt(navn),1.)
        for ramme,fase in moments:
            key(styrke.inputs[1],'default_value',andel.get(fase,0.),ramme)
        skinn, sum_ = ny('ShaderNodeEmission'), ny('ShaderNodeAddShader')
        skinn.inputs[0].default_value = color(tone)
        link(regn('MULTIPLY',styrke.outputs[0],mønster).outputs[0],skinn.inputs[1])
        link(lys[-1],sum_.inputs[0])
        link(skinn.outputs[0],sum_.inputs[1])
        lys.append(sum_.outputs[0])
    hvit, flate_ = ny('ShaderNodeBsdfDiffuse'), ny('ShaderNodeMixShader')
    hvit.inputs[0].default_value = color('eef7f6')
    link(regn('MULTIPLY',felt('Skum'),korn((5.2,5.2,1.),.2,.6)).outputs[0],flate_.inputs[0])
    link(lys[-1],flate_.inputs[1])
    link(hvit.outputs[0],flate_.inputs[2])
    link(flate_.outputs[0],tre.nodes['Material Output'].inputs['Surface'])
    felter = {k:[] for k in ('Skum','Grunne','Silke','Kveld','Morgen','Kirkelys','Nordlys')}
    n, m, fremst, bakerst = 210, 156, -39.6, -2.2
    pilarer = [punkt for punkt in brupunkter() if punkt[1] > -19.2]
    x, d, l = skip
    def bølge(i, j):
        t = j/m
        d = fremst+(bakerst-fremst)*t**.92
        # The basin is narrow, the sound fills the whole picture.
        vid = glatt((d+27.5)/4.8)
        a, b = -11.6+(-38.-.16*d+11.6)*vid, 1.2+(40.+.16*d-1.2)*vid
        x = a+(b-a)*i/n
        skum = 0.
        for kind,p,q,kurs,l,kraft,*_ in flåte:
            c, s = cos(radians(kurs)), sin(radians(kurs))
            bak, side = -((x-p)*c+(d-q)*s)-.2*l, abs((d-q)*c-(x-p)*s)
            if kraft and bak > -.7*l and side < 2.*l:
                k = max(0.,bak)
                kant = exp(-((side-.13*l-.19*k)/(.06+.03*k))**2)*(bak > 0. or side > .05*l)
                skum = max(skum,kraft*(kant+.9*exp(-(side/(.1*l+.04*k))**2)*(bak > .25*l))*exp(-k/(1.7*l+.8)))
        kai = min(avstand((x,d),p,q) for p,q in kanter)
        land = max(0.,strand(x)-d)
        w = min(kai,land)
        skum = max(skum,.5*exp(-((land-.12-.06*sin(2.3*x+1.7*d))/.1)**2),.3*exp(-((kai-.06-.04*sin(2.9*x+2.1*d))/.07)**2))
        for p,q in pilarer:
            if abs(x-p) < .6 and abs(d-q) < .6:
                skum = max(skum,.55*exp(-((hypot(x-p,d-q)-.2)/.09)**2))
        tråd = (.5+.5*sin(.62*d+.19*x+1.6*sin(.11*x)))*(.5+.5*cos(.31*d-.23*x+.8))
        u = x*lens.scale(d)
        åpen = min(1.,max(0.,(land+.2)/1.6))
        verdier = dict(Skum=min(1.,skum),Grunne=.5*exp(-land/1.1)+.18*exp(-kai/.9),Silke=max(0.,min(.5,.4*tråd**1.5)),
                       Kveld=exp(-((u-sunset)/(.62+.05*max(0.,-9.-d)))**2)*åpen,Morgen=exp(-((u-sunrise)/(.62+.05*max(0.,-9.-d)))**2)*åpen,
                       Kirkelys=exp(-((x-kirke[0]+.35*(d+3.)*.12)/(1.5+.03*max(0.,-5.-d)))**2)*exp(-max(0.,-4.-d)/17.),Nordlys=åpen*exp(-((u+4.)/15.)**2))
        for navn,v in verdier.items():
            felter[navn].append(v)
        rull = .7*sin(.746*x+.681*d)+.4*cos(1.413*x-.841*d)
        return xyz(x,d,hav+.012*sin(.8*x+3.3*d+rull)+.008*cos(.947*x-5.2*d+.67*rull)+.018*felter['Skum'][-1])
    ob = grid_mesh('Tromsøysundet',n,m,bølge,'Fjord')
    for navn,verdier in felter.items():
        ob.data.attributes.new(name=navn,type='FLOAT',domain='POINT').data.foreach_set('value',verdier)


# --- The mainland -------------------------------------------------------------------------------------------

kirke = 1.1, 2., .36, -27.               # the gable of the Arctic Cathedral: x, d, floor, turn
nivå = .05                              # the flat foreshore
dal = bd.City('Tromsdalen',1965,near=10.2,far=80.,top=.443,level=nivå,turn=.24,shrink=.4)
dal.hill(-27.,50.,17.,.9,20.)
dal.hill(27.,48.,16.,1.2,20.)


def strand(x):
    """The shore of the mainland."""
    return -3.7+.42*sin(.21*x+.6)+.2*sin(.57*x)+.0035*max(0.,abs(x)-12.)**2


def fastland(x, d):
    z = dal.ground(x,d)-1.2+1.2*glatt((d-strand(x)+.75)/1.7)
    r = hypot((x-3.3)/9.4,(d-6.)/8.8)
    return z+(kirke[2]-nivå)*glatt((1.12-r)/.34)


def teppe(navn, hjørner, mat, løft=.014, nx=10, ny=10):
    """A sheet that follows the ground of the mainland between four corners, counterclockwise."""
    a, b, c, e = hjørner
    f = Frame(navn)
    def p(i, j):
        s, t = i/nx, j/ny
        x, d = ((a[k]*(1-s)+b[k]*s)*(1-t)+(e[k]*(1-s)+c[k]*s)*t for k in (0,1))
        return x, d, fastland(x,d)+løft
    for i in range(nx):
        for j in range(ny):
            f.face([p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)],mat)


def vei(navn, punkter, b, mat, løft=.02, steg=.7):
    """A road that follows the ground of the mainland."""
    f = Frame(navn)
    linje = [punkter[0]]
    for p,q in zip(punkter,punkter[1:]):
        n = max(1,round(hypot(q[0]-p[0],q[1]-p[1])/steg))
        linje += [(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n) for i in range(1,n+1)]
    kant = []
    for i,(x,d) in enumerate(linje):
        p, q = linje[max(0,i-1)], linje[min(len(linje)-1,i+1)]
        l = hypot(q[0]-p[0],q[1]-p[1])
        ux_, ud_ = (q[0]-p[0])/l, (q[1]-p[1])/l
        kant.append([(x+s*ud_*b*.5,d-s*ux_*b*.5,fastland(x+s*ud_*b*.5,d-s*ux_*b*.5)+løft) for s in (-1,0,1)])
    for p,q in zip(kant,kant[1:]):
        for k in (0,1):
            f.face([p[k+1],q[k+1],q[k],p[k]],mat)


dalluft = 10.,.04,82.,.34


def landet(rng):
    """Shore, foreshore, roads and the ground of Tromsdalen up to the edge of the birch woods."""
    n = 210
    bred = lambda i: -39.+78.*i/n
    grid_mesh('Shore turf',n,34,lambda i,j: xyz(bred(i),(d := strand(bred(i))-.9+(10.2-strand(bred(i))+.9)*(j/34.)**1.12),fastland(bred(i),d)),'Strandeng')
    def mark(i, j):
        d = 10.2+70.*(j/64.)**1.1
        x = bred(i)*(1.+.24*(d-10.2)/70.)
        return xyz(x,d,fastland(x,d))
    grid_mesh('Glacial valley',n,64,mark,bd._matter('a08d48',dalluft,.1,shade=.74,grain=.9,rough=.95))
    # Boulders along the shore.
    s = Frame('Strandstein')
    for i in range(230):
        x = -38.+76.*rng.random()
        if -4.9 < x < -2.6:
            continue
        d = strand(x)+rng.uniform(-.55,.12)
        r = rng.uniform(.07,.2)
        s.lump(x,d,fastland(x,d)+.3*r,r*rng.uniform(.9,1.5),r,r*.75,'Berg',rng,n=6,bands=3)
    # Forecourt, car parks and roads round the church.
    x0, d0, _, turn = kirke
    c_, s_ = cos(radians(turn)), sin(radians(turn))
    lokal = lambda x,d: (x0+x*c_-d*s_,d0+x*s_+d*c_)
    teppe('Quay • paving • kirkeplassen',[lokal(-4.2,-3.),lokal(3.9,-2.),lokal(3.9,.4),lokal(-4.2,.4)],'Lyse heller',.016,12,8)
    teppe('Quay • paving • kirkeveien',[lokal(3.35,.45),lokal(4.7,.45),lokal(3.9,10.6),lokal(2.7,10.6)],'Lyse heller',.016,4,16)
    teppe('Service lane',[(-9.4,1.4),(-5.2,.6),(-4.6,4.8),(-9.,5.6)],'Asfalt',.018,8,8)
    teppe('Service lane',[(8.7,1.5),(13.6,1.9),(13.8,4.7),(9.2,4.4)],'Asfalt',.018,8,8)
    vei('Wheel tracks',[(-3.6,-2.72),(-4.6,.2),(-4.6,3.4),(-3.9,7.4),(-3.1,11.2)],.8,'Asfalt',.024)
    vei('Wheel tracks',[(-38.,1.6),(-24.,-.2),(-14.,-.9),(-8.,-.9),(-4.6,.2)],.62,'Asfalt',.02)
    vei('Wheel tracks',[(-1.3,-2.),(4.,-2.),(8.4,-.6),(12.,.2),(20.,-.3),(38.,1.2)],.5,'Asfalt',.02)
    vei('Wheel tracks',[(-4.5,.3),(-2.9,-1.4),(-1.3,-2.)],.5,'Asfalt',.028)


def krone(f, x, d, z, r, h, toner, rng, n=8):
    """A small birch for the distance: a dark core and fans of leaves on the side that shows."""
    g = f.child(x,d,z)
    først = len(g.parts.faces)
    m = .54*h
    g.lump(0.,0.,m,.8*r,.8*r,.43*h,toner[1],rng,n=6,bands=3)
    for i in range(n):
        a = pi*(1.04+.92*((i*.618+rng.random()*.2)%1.))
        v = -.62+1.6*(i+rng.random())/n
        k = sqrt(max(.05,1.-min(1.,v)**2))
        p = .82*r*k*cos(a), .82*r*k*sin(a), m+.42*h*v
        for j in (0,1):
            leaf(g,p,r*rng.uniform(.5,.8),r*rng.uniform(.34,.5),a+rng.uniform(-1.,1.),h*(.12*v+rng.uniform(-.1,.12)),toner[min(4,max(0,2+round(1.6*v)+rng.choice((-1,0,0,1))))])
    g.finish_crown(først)


def gran(f, x, d, z, r, h, toner, rng):
    """A dark spruce between the birches."""
    g = f.child(x,d,z)
    først = len(g.parts.faces)
    fase = rng.random()
    for i,(a,b,w) in enumerate(((.06,.5,1.),(.3,.76,.74),(.55,1.,.46))):
        n = 6
        ring = [(r*w*rng.uniform(.8,1.15)*cos(fase+i+2*pi*k/n),r*w*rng.uniform(.8,1.15)*sin(fase+i+2*pi*k/n),h*(a+rng.uniform(-.03,.03))) for k in range(n)]
        for k in range(n):
            g.face([ring[k],ring[(k+1)%n],(0.,0.,h*b)],toner[(k+i)%3])
    g.finish_crown(først)


def tromsdalen(rng):
    """Small wooden houses along the contours, all of them drawn for this distance, with birches in gold between them."""
    vegger_ = [bd._matter(t,dalluft,.1,shade=.88,grain=1.1) for t in ('efe8da','f2ece0','e6cb8b','cf9b44','a5473a','8c3a31','8aa2b1','a2b09a','dad6cc','bd7a4a')]
    andel = 0,0,0,1,1,1,2,2,3,3,4,4,4,5,6,6,7,8,8,9
    tak_ = [bd._matter(t,dalluft,.1) for t in ('4a4f59','5b5e66','6b4941','7d4d3f','41444c')]
    pipe_ = bd._matter('96685a',dalluft,.1)
    mur_ = bd._matter('a7a29a',dalluft,.1)
    kant_ = bd._matter('f4f0e7',dalluft,.1,shade=.92)
    asfalt = bd._matter('77787c',dalluft,.1,shade=.86)
    glass = []
    for i,(tone,skinn,gain) in enumerate((('4a5866','c98a4c',.05),('4b4a4e','ffbd72',1.7),('55483c','ffa24a',1.35),('55504a','ffd49a',2.1))):
        navn = lysende('Dalvindu %d'%i,tone,skinn,{k: v*gain for k,v in dict(dawn=.35,day=.01,evening=.4,dusk=.95,night=1.1).items()},.3)
        bd._fade(material(navn),dalluft,.1,.8)
        glass.append(material(navn))
    f = Frame('Tromsdalen • hus')
    skog = Frame('Crown clusters • dalen')
    løv = [[bd._matter(t,dalluft,.1,shade=.7,grain=3.,bump=.02,rough=.95) for t in rad] for rad in (('9c6c1e','cc9329','e8b43c','f6ca55','fce182'),('a57022','d59c30','ecba46','f8d060','fee692'),('8c4a20','ba692a','d98738','eaa44c','f4c272'),('77672a','9b8836','bda649','d6bf5c','e6d47e'))]
    bar = [bd._matter(t,dalluft,.1,shade=.7,grain=3.,bump=.02,rough=.95) for t in ('26402f','31503a','3e6046')]
    def tre(x, d, r):
        """A tree of the valley, mostly a birch in gold."""
        z = fastland(x,d)-.04*r
        if rng.random() < .07 and r > .25:
            gran(skog,x,d,z,.62*r,2.7*r,bar,rng)
        else:
            krone(skog,x,d,z,r*rng.uniform(.62,.86),r*rng.uniform(1.8,2.5),løv[rng.choice((0,0,0,1,1,1,2,2,3))],rng,7 if d > 45. else 9)
    gate, lykter = Frame('Wheel tracks'), Frame('Tromsdalen • lykter')
    gnist = bd._spark('ffbf78',5.,dalluft)
    def hus(x, d, turn, s, w, l, h, bratt, v, t, to):
        z = min(fastland(x,d),fastland(x+.4*w,d),fastland(x-.4*w,d))
        g = f.child(x,d,z,turn)
        a, b, o = w*.5, l*.5, .09*s
        m = h+bratt*b
        g.face([(-a,-b,-.5*s),(a,-b,-.5*s),(a,-b,.13*s),(-a,-b,.13*s)],mur_)
        g.face([(-a,-b,.13*s),(a,-b,.13*s),(a,-b,h),(-a,-b,h)],v)
        for e in (-1,1):
            g.face([(e*a,-b,-.5*s),(e*a,b,-.5*s),(e*a,b,h),(e*a,0.,m),(e*a,-b,h)][::e],v)
            g.face([(-a-o,e*(b+o),h-bratt*o+.03*s),(a+o,e*(b+o),h-bratt*o+.03*s),(a+o,0.,m+.03*s),(-a-o,0.,m+.03*s)][::-e],t)
            g.face([(e*(a+o),-b-o,h-bratt*o-.05*s),(e*(a+o),-b-o,h-bratt*o+.035*s),(e*(a+o),0.,m+.035*s),(e*(a+o),0.,m-.05*s)][::-e],kant_)
        g.face([(-a-o,-b-o,h-bratt*o-.05*s),(a+o,-b-o,h-bratt*o-.05*s),(a+o,-b-o,h-bratt*o+.03*s),(-a-o,-b-o,h-bratt*o+.03*s)],kant_)
        n = max(2,round(w/(.44*s)))
        for k in range(to):
            zz = .13*s+(h-.13*s)*(k+.56)/to
            for i in range(n):
                if k == 0 and i == n//2:
                    g.face([(q[0]*.1*s+(i+.5-.5*n)*w/n*.94,-b-.014,q[1]) for q in ((-1,.13*s),(1,.13*s),(1,.6*s),(-1,.6*s))],tak_[2])
                    continue
                u = (i+.5-.5*n)*w/n*.94
                g.face([(u+q*.105*s,-b-.01,zz+r*.15*s) for q,r in ((-1,-1),(1,-1),(1,1),(-1,1))],kant_)
                g.face([(u+q*.08*s,-b-.018,zz+r*.122*s) for q,r in ((-1,-1),(1,-1),(1,1),(-1,1))],glass[rng.choice((0,0,0,1,1,2,3))])
        # The gable on the side that shows.
        e = 1 if x < 0. else -1
        for k,(q,zz) in enumerate(((-.22*l,.13*s+.55*(h-.13*s)/to),(.22*l,.13*s+.55*(h-.13*s)/to),(0.,h+.3*(m-h)))):
            g.face([(e*(a+.012),q+e*u*.08*s,zz+r*.12*s) for u,r in ((-1,-1),(1,-1),(1,1),(-1,1))],glass[rng.choice((0,0,1,2,3))])
        if rng.random() < .75:
            px, py, r = rng.uniform(-.32,.32)*w, rng.uniform(-.1,.14)*l, .055*s
            for p,q in (((-r,-r),(r,-r)),((r,-r),(r,r)),((-r,r),(-r,-r))):
                g.face([(px+p[0],py+p[1],m-.3*s),(px+q[0],py+q[1],m-.3*s),(px+q[0],py+q[1],m+.17*s),(px+p[0],py+p[1],m+.17*s)],pipe_)
            g.face([(px+u*r,py+v_*r,m+.17*s) for u,v_ in ((-1,-1),(1,-1),(1,1),(-1,1))],mur_)
        # A lean-to or a porch.
        if rng.random() < .5:
            q, r, e = rng.uniform(-.25,.25)*w, .24*s, .34*s
            zt = .62*s
            g.face([(q-r,-b-e,-.4*s),(q+r,-b-e,-.4*s),(q+r,-b-e,zt),(q,-b-e,zt+.2*s),(q-r,-b-e,zt)],v)
            for u in (-1,1):
                g.face([(q+u*r,-b-e,-.4*s),(q+u*r,-b,-.4*s),(q+u*r,-b,zt),(q+u*r,-b-e,zt)][::u],v)
                g.face([(q+u*(r+.05*s),-b-e-.05*s,zt-.03*s),(q+u*(r+.05*s),-b,zt-.03*s),(q,-b,zt+.23*s),(q,-b-e-.05*s,zt+.23*s)][::u],t)
            g.face([(q+u*.09*s,-b-e-.012,.3*s+k*.17*s) for u,k in ((-1,-1),(1,-1),(1,1),(-1,1))],glass[rng.choice((0,1,3))])
    def dybde(v):
        """The depth where the ground of the valley stands at v in the frame."""
        lav, høy = dal.near, dal.far
        for _ in range(40):
            midt = .5*(lav+høy)
            lav, høy = (midt,høy) if lens.see(0.,midt,dal.base(midt))[1] > v else (lav,midt)
        return midt
    fri = lambda x, d, m=0.: not (-7.6-m < x < 12.8+m and d < 14.8)
    antall = 0
    for rad,d in enumerate((7.6,12.6,*map(dybde,(.4965,.4865,.4765,.467,.4585)))):
        s = dal.size(d)
        bølge = lambda x: d+(.9*sin(.13*x/s**.5+1.7*rad)+.5*sin(.31*x+rad))*s*(1. if rad > 1 else .6)
        halv = 31.5/lens.scale(d,dal.base(d))
        # The street below this row, broken where the church stands.
        x, forrige = -halv, None
        while x < halv:
            y = bølge(x)-1.3*s
            nå = (x,y) if fri(x,y) else None
            if nå and forrige:
                (a,b), (c,e), w = forrige, nå, .2*s
                gate.face([(a,b-w,fastland(a,b-w)+.03),(c,e-w,fastland(c,e-w)+.03),(c,e+w,fastland(c,e+w)+.03),(a,b+w,fastland(a,b+w)+.03)],asfalt)
            forrige = nå
            x += 1.1*s
        x = -halv+rng.uniform(0.,1.5)*s
        while x < halv:
            w = rng.choice((1.5,1.7,1.9,2.2,2.5))*s
            x += .5*w
            y = bølge(x)+rng.uniform(-.25,.25)*s
            if fri(x,y,.9*s) and rng.random() > .08:
                snudd = rng.random() < .36
                l = rng.uniform(1.1,1.4)*s
                a = degrees(atan2(bølge(x+.3)-bølge(x-.3),.6))+rng.uniform(-8.,8.)
                hus(x,y,a+(90. if snudd else 0.),s,min(w,1.75*s) if snudd else w,l,rng.uniform(.72,1.12)*s,rng.uniform(.7,1.),vegger_[rng.choice(andel)],rng.choice(tak_),2 if rng.random() < .55 else 1)
                antall += 1
            x += .5*w+rng.uniform(.5,1.5)*s
            for _ in range(rng.choice((1,1,2,2,3))):
                a, b = x+rng.uniform(-1.6,1.2)*s, y+rng.uniform(.8,2.4)*s
                if fri(a,b):
                    tre(a,b,rng.uniform(.26,.52)*s)
            if rng.random() < .4:
                a, b = x+rng.uniform(-.5,.3)*s, y-.95*s
                if fri(a,b):
                    tre(a,b,rng.uniform(.14,.24)*s)
            if rng.random() < .42:
                a, b = x+rng.uniform(-.4,.4)*s, y-1.58*s
                if fri(a,b,.2):
                    z = fastland(a,b)
                    lykter.face([(a+u*.014,b,z+r) for u,r in ((-1,0.),(1,0.),(1,.62*s),(-1,.62*s))],asfalt)
                    lykter.face([(a+u*.05*s**.5,b-.01,z+.62*s+r*.05*s**.5) for u,r in ((-1,-1),(1,-1),(1,1),(-1,1))],gnist)
    # The birch wood begins above the last houses and reaches down between them.
    siste = d
    for _ in range(1000):
        d = 80.2-(80.2-siste-1.4)*rng.random()**1.25
        x = rng.uniform(-1.,1.)*32./lens.scale(d,dal.base(d))
        tre(x,d,rng.uniform(.55,.95)*dal.size(d))
    for a,b,r,n in ((-27.,29.,7.,50),(25.,27.,6.,46),(-15.,22.,3.2,20),(17.,19.,3.,18),(35.,20.,6.,40),(-38.,18.,6.,40),(3.4,17.2,3.6,24)):
        for _ in range(n):
            v, k = rng.uniform(0.,2.*pi), r*sqrt(rng.random())
            tre(a+k*cos(v),b+k*sin(v)*.5,rng.uniform(.36,.66)*dal.size(b))
    for _ in range(46):
        x = rng.uniform(-11.,13.)
        d = strand(x)+rng.uniform(.75,1.15)
        if not -5.2 < x < -2.2 and not 8.8 < x < 12.4 and not -14. < x < -8.6:
            tre(x,d,rng.uniform(.12,.2))
    for a,b,r,n in ((-10.,5.4,3.4,24),(-15.6,2.8,3.,22),(-22.,5.2,4.,26),(-30.,4.6,5.,30),(-5.9,9.6,1.7,14),(-3.4,13.6,2.2,14),(12.6,6.2,2.2,16),(17.6,4.6,3.2,24),(23.6,3.8,4.,26),(31.,5.,5.,30),(8.8,13.4,2.6,16)):
        for _ in range(n):
            v, k = rng.uniform(0.,2.*pi), r*sqrt(rng.random())
            x, d = a+k*cos(v), b+k*sin(v)*.55
            if d > strand(x)+2.6 and min(avstand((x,d),p,q) for p,q in ((( -4.6,.2),(-4.6,3.4)),((-4.6,3.4),(-3.1,11.2)),((-38.,1.6),(-24.,-.2)),((-24.,-.2),(-8.,-.9)),((12.,.2),(20.,-.3)),((20.,-.3),(38.,1.2)),((-7.2,1.4),(-6.9,5.2)),((9.2,3.),(13.7,3.2)))) > (.75 if x < 8. or x > 14. else 1.9):
                tre(x,d,rng.choice((.16,.2,.26,.34,.46))*rng.uniform(.85,1.2))


def forstranda(rng):
    """Boathouses, a small marina, trees, cars and people on the flat shore."""
    f = Frame('Naust')
    for x,turn,w,l,h,farge,mat in ((-9.4,4.,1.15,1.7,.72,'Panel rød','Grå panne'),(-11.3,-3.,1.05,1.6,.68,'Panel oker','Skifer'),(-13.,5.,1.2,1.7,.74,'Panel rød','Skifer'),(-16.8,-2.,1.6,2.1,.95,'Panel hvit','Grå panne'),(-20.6,3.,1.2,1.7,.75,'Panel mørkerød','Skifer'),
                              (-24.,-4.,1.7,2.2,1.,'Panel gul','Rød panne'),(-29.,3.,1.3,1.8,.8,'Panel rød','Grå panne'),(9.6,-6.,1.15,1.7,.72,'Panel rød','Skifer'),(11.4,-2.,1.1,1.6,.7,'Panel oker','Grå panne'),(15.2,3.,1.7,2.2,1.,'Panel hvit','Rød panne'),(18.6,5.,1.2,1.7,.75,'Panel rød','Skifer'),(23.4,-3.,1.8,2.4,1.1,'Panel mørkerød','Grå panne'),(29.,2.,1.3,1.8,.8,'Panel gul','Skifer')):
        d = strand(x)+.35
        g = f.child(x,d,fastland(x,d+.6)-.12,turn)
        m = h+.42*w
        blokk(g,-w*.5-.02,w*.5+.02,-.02,l+.02,-.75,.1,'Granitt')
        for y,s in ((0.,1),(l,-1)):
            g.face([(-w*.5,y,.1),(w*.5,y,.1),(w*.5,y,h),(0.,y,m),(-w*.5,y,h)][::s],farge)
        for s in (-1,1):
            g.face([(s*w*.5,0.,.1),(s*w*.5,l,.1),(s*w*.5,l,h),(s*w*.5,0.,h)][::s],farge)
            flate(g.child(s*w*.5,l*.5,0.,90.*s),0.,-.012,.5*h+.05,.22,.2,rute(rng))
            flate(g,s*w*.13,-.02,.1+.38*h,w*.25,.72*h,'Hvit' if farge != 'Panel hvit' else 'Mørkegrønn')
        saltak(g,w,l,h,m,mat,ut=.07,gavl=.07)
        flate(g,0.,-.014,h+.36*(m-h),.16,.15,rute(rng))
        for i in range(3):
            g.box(0.,-.35-.32*i,-.1-.16*i,w*.55,.05,.05,'Grått tre')
    p = Frame('Tromsdalen • brygger')
    for x,l in ((-12.2,2.6),(-22.4,3.1),(10.6,2.7),(17.,2.6),(26.2,3.)):
        d = strand(x)
        p.box(x,d-l*.5+.6,hav+.42,.42,l,.06,'Grått tre')
        for i in range(4):
            for s in (-1,1):
                p.tube((x+s*.17,d+.2-l*.27*i,hav-.5),(x+s*.17,d+.2-l*.27*i,hav+.5),.035,'Pæl',n=5)
    b = Frame('Båter • sundet')
    for i,x in enumerate((-12.2,-22.4,10.6,17.,26.2)):
        d = strand(x)
        for k in range(4):
            s = -1 if k%2 else 1
            y = d-.55-.75*(k//2)
            q = b.child(x+s*.68,y,hav,90.-90.*s+rng.uniform(-5.,5.))
            kind = ('snekke','robåt','seilbåt','robåt')[(i+k)%4]
            båt(q,kind,.95 if kind != 'seilbåt' else 1.25,rng.choice(('Hvit','Tre','Rød','Blå')),'tom' if kind == 'robåt' else 0,rng)
    # Birches on the foreshore and round the church.
    x0, d0, _, turn = kirke
    k = Frame('Bjørk • stammer',x0,d0,0.,turn)
    tre = [(-5.4,-1.8,1.7),(-5.8,.6,1.9),(-5.2,3.,2.1),(-5.7,5.4,1.9),(-5.,7.8,2.2),(-4.4,10.6,2.),(5.6,-1.6,1.5),(5.9,1.2,1.7),(5.5,4.,1.8),(5.,6.8,1.9),(4.6,9.6,2.),(1.6,12.,2.2),(-1.6,12.4,2.1)]
    for x,d,h in tre:
        g = k.child(x,d)
        q = x0+x*cos(radians(turn))-d*sin(radians(turn)), d0+x*sin(radians(turn))+d*cos(radians(turn))
        g = Frame('Bjørk • stammer',*q,fastland(*q),rng.uniform(0.,360.))
        bjørk(g,h,rng,'kirken',n=6)
    for x,d,h in ((-7.2,-1.8,1.5),(-10.4,-1.7,1.6),(-11.,2.6,1.8),(-13.4,1.,1.9),(-15.6,4.4,2.),(-18.8,.9,1.8),(-22.,3.6,2.),(-26.4,1.,1.9),(-31.,4.2,2.1),(-10.,8.,2.),(-13.2,8.8,2.1),(-2.,8.6,1.9),(-1.5,11.4,2.),(-5.7,7.4,1.9),(-5.,10.4,2.1),(-7.9,7.,1.8),(-18.,8.6,2.),(-25.,8.4,2.1),
                  (7.6,-1.8,1.4),(14.4,.9,1.8),(14.9,4.6,2.),(12.4,7.2,2.),(17.8,2.4,1.9),(21.,4.6,2.1),(24.8,1.2,1.9),(28.4,4.4,2.),(33.,2.2,2.1),(18.6,8.6,2.),(25.4,8.8,2.1),(32.,8.4,2.)):
        bjørk(Frame('Bjørk • stammer',x,d,fastland(x,d),rng.uniform(0.,360.)),h,rng,'stranda',n=5)
    # Lamps, cars and people.
    t = Frame('Kirken • ting')
    for x,d,lys in ((-3.6,-2.4,1),(3.2,-2.2,1),(-3.9,1.4,0),(-6.,1.2,0),(-9.8,3.4,1),(8.4,3.,1),(14.,3.2,0),(-8.,-1.5,0),(6.4,-1.8,0),(-15.4,-1.4,0),(-21.,-.9,0),(16.6,-.9,0),(23.,-.7,0)):
        gatelykt(t.child(x,d,fastland(x,d)),.95,lys=bool(lys),watt=16.)
    for i in range(6):
        for (a,b),(c,e),rad in (((-9.,2.),(-6.,1.4),0),((-8.7,4.6),(-5.8,4.),1)):
            u = (i+.5)/6.
            x, d = a+(c-a)*u, b+(e-b)*u
            if rng.random() < .84:
                bil(t.child(x,d,fastland(x,d)+.02,78.+180.*rad+rng.uniform(-4.,4.)),.68,rng.choice(('Hvit','Rød','Blå','Sjøgrå','Marineblå','Hvit','Gul','Jern')),rng.random() < .15)
    for i in range(7):
        x = 9.4+.62*i
        if i not in (2,5):
            bil(t.child(x,3.+.05*i,fastland(x,3.)+.02,85.+rng.uniform(-4.,4.)),.68,rng.choice(('Hvit','Rød','Blå','Sjøgrå','Grønn','Hvit')))
    # Two coaches in front of the church and traffic on the roads.
    for x,d,a,farge in ((-6.4,-.35,192.,'Skipshvit'),(6.4,-1.12,24.,'Rød')):
        buss(t.child(x,d,fastland(x,d)+.02,a),1.7,farge,rng)
    for x,d,a in ((-12.,-.86,2.),(-18.6,-.62,178.),(-27.,-.02,-4.),(16.4,-.02,-6.),(27.,.3,176.),(-4.35,5.,98.)):
        bil(t.child(x,d,fastland(x,d)+.03,a),.66,rng.choice(('Hvit','Rød','Gul','Blå')))
    x0, d0, z0, turn = kirke
    p = Frame('Folk • kirken',x0,d0,z0-.02,turn)
    folkeliv(p,[(-.3,-1.7,2),(.8,-2.2,3),(-1.7,-2.4,2),(1.9,-1.4,1),(-2.8,-1.5,2),(2.9,-2.5,2),(.1,-2.8,2),(-3.4,-2.7,1),(3.9,1.6,2),(3.9,4.4,1)],rng,.3)


def buss(f, l, farge, rng):
    b, h = .22*l, .27*l
    for x in (-.3,.3):
        for s in (-1,1):
            f.tube((x*l,s*.4*b,.045*l),(x*l,s*.51*b,.045*l),.045*l,'Gummi',n=9)
    blokk(f,-.5*l,.5*l,-.5*b,.5*b,.04*l,h,farge)
    for s in (-1,1):
        g = f.child(0.,s*.5*b,0.,90.+90.*s)
        for i in range(7):
            flate(g,(-.41+.137*i)*l,-.006,.63*h,.118*l,.36*h,rute(rng))
    for s,m in ((1,.62),(-1,.64)):
        flate(f.child(s*.5*l,0.,0.,90.*s),0.,-.006,m*h,.84*b,.44*h,'Rute 1')


# --- The Arctic Cathedral ----------------------------------------------------------------------------------------

for i,(tone,skinn,gain) in enumerate((('46525d','ffb75e',1.),('3c4752','ffa448',.86),('505d67','ffcb80',1.14),('434f5a','ffae52',.66),('4b5862','ffd395',1.3))):
    lysende('Kirkeglass %d'%i,tone,skinn,{k: v*gain for k,v in dict(dawn=.3,day=.02,evening=.2,dusk=1.3,night=1.5).items()},.16)
lysende('Lysspalte','6f7b84','ffd9a0',dict(dawn=.35,day=.02,evening=.34,dusk=1.5,night=1.7),.25)
lysende('Kors','fbfaf6','fff3dc',dict(dawn=.04,evening=.08,dusk=.7,night=1.05),.4)
surface('Aluminium','e3e8ea',.4,.08,('cfd6da',(.35,.35,4.),.002))
surface('Skallkant','f3f3ef',.5)
surface('Steinhvit','e9e6dd',.6)


def ishavskatedralen(rng):
    """Eleven pairs of tall panels lean on each other. Every pair is a little lower than the one before it and closes towards its back, and light falls out of the slits between them."""
    x0, d0, z0, turn = kirke
    k = Frame('Ishavskatedralen',x0,d0,z0,turn)
    høyde, halv, trinn, inn = 6.9, 2.95, .84, .27
    par = [(halv-.075*i,høyde*(1.-.036*i)) for i in range(12)]
    for i in range(11):
        a, h = par[i]
        b = a-inn
        g = h*(1.-inn/a*.72)
        y0, y1 = trinn*i, trinn*(i+1)
        for s in (-1,1):
            k.face([(s*a,y0,-.05),(s*b,y1,-.05),(0.,y1,g),(0.,y0,h)][::s],'Aluminium')
            # The edge that looks back at the island: a white rim and behind it the glowing slit.
            r, q = a-.085, h*(1.-.085/a)
            k.face([(s*a,y0,-.05),(0.,y0,h),(0.,y0,q),(s*r,y0,-.05)][::s],'Skallkant')
            if i:
                k.face([(s*r,y0+.012,-.05),(0.,y0+.012,q),(0.,y0+.012,h*(1.-.25/a)),(s*(a-.25),y0+.012,-.05)][::s],'Lysspalte')
        k.tube((0.,y0,h-.01),(0.,y1,g-.01),.028,'Skallkant',n=5)
    # The east end is closed with a wall of the same white.
    a, h = par[11]
    k.face([(a,trinn*11.,-.05),(-a,trinn*11.,-.05),(0.,trinn*11.,h)],'Skallkant')
    # The glass gable stands a little inside the first pair.
    y, a, h = .34, halv-.2, høyde*(1.-.2/halv)
    for s in (-1,1):
        k.face([(s*(halv-.085),.0,-.05),(0.,.0,høyde*(1.-.085/halv)),(0.,y+.03,h),(s*a,y+.03,-.05)][::s],'Skallkant')
    k.face([(-a,y+.05,-.02),(a,y+.05,-.02),(0.,y+.05,h-.02)],'Jern')
    # Its bars are uneven: none of them stands at a quarter, a half or three quarters of the gable.
    xs = [-2.7,-2.36,-2.01,-1.67,-1.31,-.97,-.62,-.29,.05,.4,.74,1.09,1.43,1.79,2.13,2.47,2.76]
    zs = [0.,.98,1.62,2.27,2.93,3.6,4.24,4.88,5.5,6.1,6.75]
    for p,q in zip(xs,xs[1:]):
        for r,t in zip(zs,zs[1:]):
            p1, q1, r1, t1 = p+.02, q-.02, r+.02, t-.02
            topp = lambda u: h*(1.-abs(u)/a)-.05
            form = [(p1,r1),(q1,r1),(q1,t1),(p1,t1)]
            # Cut the pane along the two slopes.
            for s in (-1,1):
                ny_ = []
                inne = lambda pkt: h*(1.-s*pkt[0]/a)-.05-pkt[1]
                for m,pkt in enumerate(form):
                    neste = form[(m+1)%len(form)]
                    e, g = inne(pkt), inne(neste)
                    if e >= 0.:
                        ny_.append(pkt)
                    if (e >= 0.) != (g >= 0.):
                        w = e/(e-g)
                        ny_.append((pkt[0]+(neste[0]-pkt[0])*w,pkt[1]+(neste[1]-pkt[1])*w))
                form = ny_
                if len(form) < 3:
                    break
            if len(form) < 3:
                continue
            midt = sum(u for u,_ in form)/len(form), sum(v for _,v in form)/len(form)
            # Brightest over the door and round the cross.
            nær_ = abs(midt[0])*.55+midt[1]*.3
            tone = 4 if nær_ < .75 else 2 if nær_ < 1.3 else 0 if nær_ < 2. else rng.choice((0,1,1)) if nær_ < 2.5 else 3
            k.face([(u,y,v) for u,v in form],'Kirkeglass %d'%tone)
    for u in (-1.67,-.62,.74,1.79):
        t = h*(1.-abs(u)/a)-.06
        k.box(u,y-.03,t*.5,.035,.05,t,'Skallkant')
    # The cross fills the gable from the canopy to the point.
    k.box(0.,y-.12,3.55,.24,.16,5.,'Kors')
    for s in (-1,1):
        k.box(s*.5,y-.115,3.95,.76,.15,.24,'Kors')
    # Doors under a flat canopy on thin posts, and the steps.
    for u in (-.66,-.23,.2,.63):
        k.box(u,y-.05,.4,.035,.05,.8,'Skallkant')
    k.box(0.,-.3,.9,2.7,1.2,.09,'Skallkant')
    for s in (-1,1):
        k.tube((s*1.2,-.8,-.03),(s*1.2,-.8,.86),.028,'Skallkant',n=6)
    for i in range(3):
        k.box(0.,-.75-.2*i,-.02-.055*i,3.5+.36*i,1.5,.06,'Steinhvit')
    # Low wings of concrete along both sides, the belfry frame and flag poles.
    for s in (-1,1):
        k.box(s*(halv+.16),4.6,.1,.3,7.6,.3,'Steinhvit')
    for i in range(3):
        g = k.child(-3.95+.62*i,-2.45+.42*i,-.02)
        norsk_flagg(g,2.1,.5,12.*(i-1))
    # At night light washes over the white panels, and the warm hall falls on the forecourt.
    for d,w,h_ in ((.9,30.,3.4),(4.2,24.,2.8),(7.6,18.,2.3)):
        k.light('Flomlys',(6.,d-1.2,.25),w,.4,'e4ecff',(1.5,d+.5,h_))
    k.light('Portal',(0.,-1.5,.78),9.,.3,'ffc27c')
    k.light('Portal',(0.,-1.9,2.7),16.,.7,'ffb765')


# --- The bridge -----------------------------------------------------------------------------------------------------

# The axis runs along x = bro_x(d) from the street on the island to the shore beside the church.
landfeste, brofot, brotopp = -2.7, -27., -12.2
brohøyde, broskrå = 3.25, .42
bro_x = lambda d: -3.6+broskrå*(d-landfeste)
hovedspenn = -13.8, -10.6             # the two piers of the main opening


def brobane(d):
    """Height of the roadway."""
    if d < brotopp:
        t = (d-brofot)/(brotopp-brofot)
        return .06+(brohøyde-.06)*(1.35*t-.35*t**3 if t < 0 else (t*t*(1.9-.9*t)*.35+.65*sin(.5*pi*t)))
    t = (d-brotopp)/(landfeste-brotopp)
    return .42+(brohøyde-.42)*(.72*cos(.5*pi*t)+.28*(1.-glatt(t)))


def brupunkter():
    """Where the piers stand, as (x, d)."""
    v, h = hovedspenn
    return [(bro_x(d),d) for d in [v-.78*i for i in range(14,0,-1)]+[v,h]+[h+.78*i for i in range(1,10)]]


def bru(rng):
    """Tromsøbrua: a slender road on many slim piers that climbs to the main opening over the fairway."""
    f = Frame('Tromsøbrua')
    lx = sqrt(1.+broskrå**2)
    nx, nd = 1./lx, -broskrå/lx                                  # to the right of the way
    halv = .4
    def dybde(d):
        """The box girder is deepest over the two piers of the main opening."""
        return .1+.32*max(exp(-(abs(d-v)/.78)**1.5) for v in hovedspenn)
    def snitt(d):
        x, z = bro_x(d), brobane(d)
        return [(x+nx*q,d+nd*q,z+h) for q,h in ((-halv,-.06),(-halv,.05),(-.29,.05),(-.29,.02),(.29,.02),(.29,.05),(halv,.05),(halv,-.06),(.17,-.06-dybde(d)),(-.17,-.06-dybde(d)))]
    start = -25.9
    n = 110
    før = snitt(start)
    for i in range(1,n+1):
        nå = snitt(start+(landfeste-start)*i/n)
        for j,mat in enumerate(('Lys betong','Lys betong','Lys betong','Asfalt','Lys betong','Lys betong','Lys betong','Betong','Betong','Betong')):
            k = (j+1)%10
            f.face([før[j],nå[j],nå[k],før[k]][::-1],mat)
        før = nå
    for x,d in brupunkter():
        z, stor = brobane(d)-.06-dybde(d)+.03, d in hovedspenn
        fot_ = max(hav-.8,0. if d < -19.4 else hav-.8)
        for s in (-1,1):
            q = s*.15
            f.tube((x+nx*q,d+nd*q,fot_),(x+nx*q,d+nd*q,z),.08 if stor else .04,'Lys betong',.066 if stor else .034,n=7)
        if stor:
            g = f.child(x,d,0.,degrees(atan2(1.,broskrå)))
            g.box(0.,0.,hav+.02,.42,.78,.3,'Betong')
            # Marks for the fairway, green on the island side.
            f.lump(x+nx*(halv+.03),d+nd*(halv+.03),brobane(d)-.02,.035,.035,.035,'Positionslys '+('grønn' if d == hovedspenn[0] else 'rød'),n=7)
    # Rails, lamps and cars.
    for s in (-1,1):
        punkt = [start+(landfeste-start)*i/70. for i in range(71)]
        for h in (.12,.19):
            f.line([(bro_x(d)+nx*s*(halv-.02),d+nd*s*(halv-.02),brobane(d)+h) for d in punkt],.0075,'Stål',n=3)
        for d in punkt:
            f.box(bro_x(d)+nx*s*(halv-.02),d+nd*s*(halv-.02),brobane(d)+.12,.014,.014,.15,'Stål')
    for i in range(13):
        d = -24.6+1.72*i
        s = 1 if i%2 else -1
        g = f.child(bro_x(d)+nx*s*.36,d+nd*s*.36,brobane(d)+.04)
        g.tube((0.,0.,0.),(0.,0.,.78),.014,'Stål',.01,n=5)
        g.tube((0.,0.,.78),(-s*.16,s*.04,.82),.009,'Stål',n=4)
        g.box(-s*.18,s*.045,.825,.13,.06,.018,'Stål')
        g.lump(-s*.18,s*.045,.805,.05,.032,.02,'Lykt',n=8)
        if i in (2,4,6,8,10,12):
            g.light('Brulys',(-s*.2,s*.05,.72),22.,.06,'ffd09a')
    turn = degrees(atan2(1.,broskrå))
    for d,s,farge,van in ((-23.4,1,'Rød',False),(-20.9,-1,'Hvit',False),(-18.1,1,'Hvit',True),(-15.6,-1,'Blå',False),(-13.1,1,'Gul',False),(-11.4,-1,'Hvit',False),(-9.2,1,'Rød',True),(-7.1,-1,'Sjøgrå',False),(-5.,1,'Hvit',False)):
        stig = degrees(atan2(brobane(d+.2)-brobane(d-.2),.4*lx))
        g = f.child(bro_x(d)+nx*s*.145,d+nd*s*.145,brobane(d)+.028,turn if s > 0 else turn+180.)
        # The road climbs: tilt the axes of the car with it.
        v = radians(stig*(1 if s > 0 else -1))
        x_, z_ = g.x.copy(), g.z.copy()
        g.x, g.z = x_*cos(v)+z_*sin(v), z_*cos(v)-x_*sin(v)
        bil(g,.56,farge,van)
    # The abutment on the shore and the end wall of the ramp on the island.
    g = f.child(bro_x(landfeste-.35),landfeste-.35,0.,turn)
    g.box(0.,0.,-.1,1.,.92,.9,'Betong')
    for d0_,d1_ in ((-25.9,-24.2),):
        k = 8
        for s in (-1,1):
            for i in range(k):
                a, b = d0_+(d1_-d0_)*i/k, d0_+(d1_-d0_)*(i+1)/k
                p, q = (bro_x(a)+nx*s*(halv-.03),a+nd*s*(halv-.03)), (bro_x(b)+nx*s*(halv-.03),b+nd*s*(halv-.03))
                f.face([(*p,-.02),(*q,-.02),(*q,brobane(b)-.05),(*p,brobane(a)-.05)][::-s],'Kaistein')


# --- The mountains ---------------------------------------------------------------------------------------------------

def fjell(rng):
    """Tromsdalstinden at the head of its valley, the slopes on both sides and the white ranges beyond."""
    høst = dict(cover=('b5782f','8a4f2e'),rock=('8d8791','63616f'))
    bd.mountains('Lyngen',[(-31.,3.2),(-28.,3.9),(-25.5,3.4),(-23.,4.1),(-20.6,3.6),(-18.6,4.15),(-16.5,3.4),(-14.,3.),(-9.,2.5),(-6.,2.5),(-4.4,3.05),(-3.,2.5),(-1.6,3.1),(0.,2.5),(4.,1.4),(12.,1.6),(15.,2.9),(17.2,3.8),(18.8,3.3),(20.6,4.1),(23.,3.6),(26.,4.1),(31.,3.4)],
                 244.,fot,haze=.47,sky=.14,rugged=1.,snow=.5,treeline=.1,seed=11,detail=.62,**høst)
    bd.mountains('Tromsdalstinden',[(-31.,.1),(-5.,.2),(-3.4,.9),(-1.8,1.75),(-.4,2.35),(.9,2.85),(2.1,3.6),(2.9,4.2),(3.5,4.62),(4.05,4.78),(4.65,4.55),(5.4,3.95),(6.2,3.35),(7.4,2.85),(8.8,2.3),(11.,1.4),(14.,.4),(31.,.1)],
                 214.,fot,haze=.3,sky=.1,rugged=.85,snow=2.95,treeline=.56,seed=5,detail=1.,**høst)
    bd.mountains('Nordfjellet',[(-31.,2.7),(-27.,3.3),(-23.,3.),(-20.,3.2),(-17.,3.7),(-14.,4.1),(-11.6,3.95),(-9.4,3.6),(-7.4,3.15),(-5.6,2.65),(-4.,2.),(-2.4,1.35),(-.6,.8),(2.,.3),(31.,.1)],
                 178.,fot,haze=.17,sky=.06,rugged=.75,snow=2.75,treeline=.62,seed=23,detail=.8,**høst)
    mont = bd.mountains('Fløya',[(-31.,.1),(3.,.1),(4.6,.55),(5.6,1.3),(6.5,2.3),(7.2,3.1),(7.8,3.55),(8.1,3.68),(9.1,3.72),(10.,3.9),(11.4,4.35),(13.2,4.7),(15.4,4.5),(17.4,3.9),(19.6,3.2),(22.,2.8),(25.,3.),(31.,2.5)],
                 162.,fot,haze=.12,sky=.05,rugged=.7,snow=2.95,treeline=.62,seed=37,detail=.86,**høst)
    fjellheisen(mont)
    bd.hills('Dalbunnen',[(-31.,.1),(-6.,.2),(-4.,.62),(-2.,.5),(0.,.72),(2.,.56),(4.,.78),(6.,.5),(8.,.2),(31.,.1)],
             146.,fot,haze=.15,woods=('a8852f','5d6a3a'),canopy=.12,detail=.7,seed=43,mist=.12,rock=('9a8a5a','7f6a45'),treeline=1.2)
    bd.hills('Nordlia',[(-31.,1.75),(-26.,2.),(-21.,1.6),(-16.,1.9),(-12.,1.55),(-9.,1.3),(-6.4,1.05),(-4.,.7),(-2.,.45),(1.,.2),(31.,.05)],
             128.,fot,haze=.08,woods=('c4892f','8f5a2d'),canopy=.15,detail=.72,seed=41,mist=.08,rock=('9a8a5a','7f6a45'),treeline=1.2)
    bd.hills('Sørlia',[(-31.,.05),(2.,.2),(4.6,.55),(6.4,1.),(8.6,1.4),(11.,1.65),(14.,2.),(17.,1.85),(20.,1.55),(25.,1.95),(31.,1.6)],
             122.,fot,haze=.08,woods=('bb7a2c','94502c'),canopy=.15,detail=.72,seed=59,mist=.08,rock=('9a8a5a','7f6a45'),treeline=1.2)


def fjellheisen(mont):
    """The cable car from Tromsdalen to the ledge of Storsteinen. Its cabins are drawn far too large, or nobody would see them."""
    dyp = 137.                                             # in front of the slope, behind the birch woods
    def sted(u, v, d=dyp):
        x, z = lens.at(u,v,d)
        return np.array((x,d,z))
    e = 1./lens.scale(dyp,sted(8.,.4)[2])
    luft = .1
    mørk, rød, hvit, grå = (bd._matter(t,luft,.05) for t in ('3b4048','c8352c','efece4','9a9da0'))
    lys = bd._spark('ffc889',5.,luft)
    p = city_parts()
    øvre, nedre = sted(8.02,lens.see(*mont.crest(8.))[1]+.0008), sted(5.95,.4335)
    # The upper station with its terrace, the lower one among the birches.
    p.block(øvre[0]+.02*e,øvre[1],øvre[2]-.05*e,.62*e,.4*e,.2*e,hvit)
    p.block(øvre[0]+.02*e,øvre[1],øvre[2]+.07*e,.7*e,.46*e,.04*e,mørk)
    p.block(øvre[0]+.46*e,øvre[1],øvre[2]-.1*e,.4*e,.36*e,.12*e,rød)
    p.block(nedre[0],nedre[1],nedre[2],.5*e,.4*e,.34*e,hvit)
    p.block(nedre[0],nedre[1],nedre[2]+.19*e,.58*e,.46*e,.045*e,mørk)
    for q,n,b in ((øvre+np.array((.02*e,-.21*e,-.05*e)),4,.14),(nedre+np.array((0.,-.21*e,.02*e)),3,.14)):
        for i in range(n):
            p.block(q[0]+(i-(n-1)*.5)*b*e,q[1],q[2],.08*e,.012*e,.09*e,lys)
    a, b = nedre+np.array((0.,-.3*e,.2*e)), øvre+np.array((-.26*e,-.3*e,.04*e))
    def kabel(t, s):
        q = a+(b-a)*t
        return q+np.array((s*.06*e,0.,(-.2*sin(pi*t)+.02*s)*e))
    for s in (-1,1):
        for i in range(14):
            u, v = kabel(i/14.,s), kabel((i+1)/14.,s)
            t = np.array((.011*e,0.,.006*e))
            p.add([tuple(u-t),tuple(v-t),tuple(v+t),tuple(u+t)],[(0,1,2,3)],mørk)
    for t in (.2,.52,.84):
        g = kabel(t,0.)
        p.block(g[0],g[1]+.1*e,g[2]-.28*e,.035*e,.03*e,.6*e,grå)
        p.block(g[0],g[1]+.02*e,g[2],.24*e,.03*e,.026*e,grå)
    for t,s in ((.36,1),(.68,-1)):
        g = kabel(t,s)
        p.block(g[0],g[1]-.02*e,g[2]-.06*e,.014*e,.012*e,.13*e,mørk)
        p.block(g[0],g[1]-.02*e,g[2]-.24*e,.36*e,.16*e,.23*e,rød)
        p.block(g[0],g[1]-.105*e,g[2]-.21*e,.3*e,.012*e,.09*e,mørk)
        p.block(g[0],g[1]-.02*e,g[2]-.115*e,.38*e,.18*e,.024*e,hvit)
    ob = p.draw('Valley • Fjellheisen',0,0,0)
    ob.visible_shadow = False


# --- The town in front ------------------------------------------------------------------------------------------------

farger = 'Panel hvit','Panel hvit','Panel gul','Panel oker','Panel rød','Panel krem','Panel blå','Panel grønn','Panel grå','Panel mørkerød','Panel rust'
takene = 'Skifer','Skifer','Grå panne','Rød panne','Brun panne'


def nærbyen(rng):
    """The wooden town between the harbour and the viewer. Every house shows its gable, the wall that looks towards the middle and its roof."""
    f = Frame('Trehusbyen')
    sist = [None,None]
    def hus(x, d, w, l, h, etg=2, turn=0., bryggehus=False, langs=False):
        farge = rng.choice([c for c in farger if c not in sist])
        sist.pop(0); sist.append(farge)
        if langs:
            # The long side looks at the viewer, with a gable over the door.
            g = f.child(x+.5*l,d+.5*w,0.,90.+rng.uniform(-2.5,2.5))
            mat = rng.choice(takene)
            m = trehus(g,w,l,h,farge,mat,rng,etg=etg,foran=2,langs=max(3,round(l/1.05)),sider='v'+('f' if x < 0. else 'b'),bratt=rng.uniform(.8,1.),piper=2,arker=((-1,l*.2),(-1,l*.5),(-1,l*.8)),mål=(.34,.5),hopp=lambda hvor,k,i: hvor == 'v' and k == 0 and i == 1)
            q = vegg(g,w,l,'v')
            n = max(3,round(l/1.05))
            dør(q,l*((1.5)/n-.5)*.92,.16,.42,.88,rng.choice(('Dør','Mørkegrønn','Marineblå')),2)
            return
        g = f.child(x,d,0.,turn+rng.uniform(-2.5,2.5))
        side = 'h' if x < 0. else 'v'
        if bryggehus:
            brygge(g,w,l,h,farge,rng.choice(takene),rng,etg=3 if h > 2.5 else 2,sider='f'+side,dører=rng.choice(('Hvit','Grønn','Rød','Blå')))
            return
        s = 1 if x < 0. else -1
        ark_ = rng.choice(((),((s,l*.3),(s,l*.7)),((s,l*.5),),((s,l*.28),(s,l*.72)),((s,l*.5),(-s,l*.5))))
        trehus(g,w,l,h,farge,rng.choice(takene),rng,etg=etg,foran=3 if w > 2.9 else 2,langs=max(3,round(l/1.15)),sider='f'+side,bratt=rng.uniform(.8,1.1),piper=rng.choice((1,1,2)),arker=ark_,mål=(.34,.5))
        if rng.random() < .75:
            dør(g,(.0 if w > 2.9 else .5)*rng.choice((-1,1)) if w <= 2.9 else 0.,.16,.4,.86,rng.choice(('Dør','Mørkegrønn','Marineblå','Mørkerød')),2)
        if rng.random() < .5:
            g.light('Husvegg',(.7,-.5,1.15),2.2,.1,'ffc27c') if abs(x) < 22. and rng.random() < .35 else None
    # Beside the head of the harbour and behind the outer quay. The street to the bridge stays free.
    fri = lambda x, d: abs(x-bro_x(d)) > 2.75 and abs(x-bro_x(d+5.)) > 2.75
    hus(-12.1,-46.2,3.4,4.8,2.7,turn=3.)
    hus(-16.3,-45.8,3.3,4.8,2.5,turn=2.)
    for x,h in ((-16.9,2.9),(-20.4,2.6),(-23.9,3.1),(-27.5,2.5),(-31.1,3.),(-34.8,2.6)):
        hus(x,-26.6,rng.uniform(2.7,3.1),4.4,h,bryggehus=True)
    for x in (-20.7,-24.5,-28.3,-32.1,-35.9):
        hus(x,-35.8,rng.uniform(3.,3.4),4.7,rng.uniform(2.3,2.8))
    for x in (-24.8,-28.8,-32.8,-36.8):
        hus(x,-45.4,rng.uniform(3.,3.5),4.8,rng.uniform(2.3,2.8))
    # Along Storgata: the row behind it and the row in front of it.
    for x in (-9.5,-13.6,-17.7,-28.4,-32.5,-36.6,18.8,22.8,26.8,30.8):
        hus(x,-54.8,rng.uniform(3.1,3.5),5.2,rng.uniform(2.4,2.8))
    for x,bred in ((-30.4,0),(-25.6,1),(-20.8,0),(-16.8,0),(-12.,1),(-7.3,0),(-.7,0),(4.1,1),(8.9,0),(12.9,0),(17.6,1),(22.4,0),(26.4,0),(31.2,1)):
        if bred:
            hus(x,-62.6,3.3,rng.uniform(5.2,5.6),rng.uniform(2.3,2.6),langs=True)
        else:
            hus(x,-63.4,rng.uniform(3.1,3.5),5.2,rng.uniform(2.2,2.9))
    for x in (18.6,22.6,26.6,30.6,34.6):
        hus(x,-45.4,rng.uniform(3.,3.4),4.8,rng.uniform(2.3,2.7))
    for x,h in ((16.8,2.5),(20.6,2.8),(24.4,2.4),(28.2,2.8),(32.,2.5)):
        hus(x,-38.,rng.uniform(2.9,3.3),4.6,h)
    for x,h in ((26.6,2.7),(30.2,3.),(33.8,2.6)):
        hus(x,-28.,rng.uniform(2.7,3.1),4.6,h,bryggehus=True)
    # The fish hall stays low, so that the steamer shows above it.
    g = Frame('Kai • fiskehall',9.6,-36.9,0.,0.)
    trehus(g.child(0.,2.7,0.,90.),2.6,8.4,1.25,'Panel rød','Grå panne',rng,etg=1,foran=2,langs=9,sider='v',mål=(.3,.42),bratt=.62,piper=0,loft=1)
    # Birches in gold and rowans in red in the streets.
    for x,d,h,s in ((-6.8,-52.8,2.6,0),(-11.6,-48.4,2.5,0),(-20.6,-49.4,2.8,0),(-25.,-49.6,2.7,0),(-6.6,-59.2,2.5,0),(-2.4,-59.6,2.6,1),(-2.7,-63.,2.3,0),(-15.,-59.4,2.5,0),(-10.8,-60.4,2.6,1),(5.7,-60.2,2.4,0),(9.8,-59.6,2.6,0),(14.,-60.4,2.5,1),(18.2,-59.6,2.7,0),(-23.4,-60.2,2.6,0),(26.4,-59.8,2.6,0),(22.4,-60.4,2.5,1),
                    (-16.,-40.2,2.6,0),(-22.6,-40.6,2.7,1),(-27.,-40.8,2.6,0),(-18.4,-30.8,2.5,0),(-22.6,-31.,2.7,0),(-26.4,-31.2,2.5,0),(-30.2,-31.,2.7,1),(-34.,-31.,2.6,0),(17.6,-40.,2.6,0),(22.6,-40.2,2.5,1),(26.6,-39.8,2.7,0),(20.6,-49.6,2.6,0),(24.8,-49.4,2.7,0),(28.8,-49.6,2.6,1),(33.,-49.6,2.6,0),
                    (15.2,-32.4,2.4,0),(19.4,-32.2,2.6,0),(23.4,-32.4,2.5,0),(27.4,-32.2,2.6,0),(.7,-36.8,1.9,0),(11.2,-34.2,2.1,0),(13.2,-36.4,2.2,1)):
        bjørk(Frame('Bjørk • stammer',x,d,0.,rng.uniform(0.,360.)),h,rng,'gatene',('Høstbjørk','Rogn')[s],n=7)
    # Traffic, lamps and people.
    t = Frame('Gatene • ting')
    for x,d,a,farge,van in ((-14.2,-56.1,0.,'Hvit',False),(-10.4,-57.1,180.,'Rød',False),(-1.6,-56.1,0.,'Blå',True),(3.6,-57.1,180.,'Hvit',False),(8.6,-56.1,0.,'Gul',False),(14.4,-57.1,180.,'Sjøgrå',False),(20.4,-56.1,0.,'Rød',True),(-22.6,-57.1,180.,'Grønn',False),
                            (6.4,-30.6,180.,'Hvit',True),(12.4,-29.5,0.,'Rød',False),(18.6,-30.6,180.,'Blå',False),(24.4,-29.5,0.,'Hvit',False),(bro_x(-34.4)+.34,-34.4,67.2,'Hvit',False),(bro_x(-39.4)-.34,-39.4,247.2,'Rød',False),(bro_x(-48.6)+.34,-48.6,67.2,'Blå',False)):
        bil(t.child(x,d,.012,a),.94,farge,van)
    for i,(x,d) in enumerate(((-16.4,-55.2),(-11.7,-55.2),(-6.2,-55.2),(-2.4,-55.2),(3.8,-55.2),(9.4,-55.2),(15.4,-55.2),(21.,-55.2),(-22.4,-55.2),(-3.,-51.2),(-5.3,-48.8),(-3.,-60.6),(bro_x(-31.4)-1.,-31.4),(bro_x(-37.)-1.,-37.),(bro_x(-45.4)-1.,-45.4),(bro_x(-26.)-1.,-26.),(4.6,-31.6),(9.6,-31.6),(14.6,-31.6),(19.8,-31.6),(25.,-31.6))):
        gatelykt(t.child(x,d,.01),1.35,lys=i < 6 or i in (9,10,12,13,16,18))
    folkeliv(Frame('Folk • gatene'),[(-4.4,-50.4,2),(-3.8,-53.,2),(-4.2,-58.6,2),(-3.9,-61.4,1),(-7.8,-55.1,2),(-13.,-55.2,1),(-.6,-55.1,2),(6.4,-55.1,3),(11.6,-55.2,1),(17.4,-55.1,2),(23.,-55.2,2),(-24.8,-55.1,2),(-14.2,-40.6,2),(-14.6,-34.8,1),(7.,-31.8,2),(16.4,-31.7,2)],rng)


# ---------------------------------------------------------------------------------------------------------------------------

group('09  •  Fjell')
fjell(Random(1238))
group('10  •  Tromsdalen')
landet(Random(420))
tromsdalen(Random(1960))
forstranda(Random(58))
group('11  •  Ishavskatedralen')
ishavskatedralen(Random(1965))
bru(Random(1960))
group('12  •  Sundet')
vann()
havna(Random(1893))
group('13  •  Byen')
øya()
bryggerekka(Random(1861))
kaiene(Random(7))
torget(Random(17))
domkirken(Random(1861))
kirkeparken(Random(21))
nærbyen(Random(1794))
finish()
bd.northern_lights(((-30.,30.,.367,.21,1.),(-31.,12.,.296,.17,.45)),seed=7)
