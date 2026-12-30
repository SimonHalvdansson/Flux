"""Split. The bell tower of St Domnius above the sea wall of Diocletian's Palace, seen from over the harbour.

The camera hangs over the city harbour and looks north-north-east, bearing 25 degrees. The Riva and the sea front of the palace run almost square
across the picture, their right end a little farther away, so that we see the south side of everything and a little of its west side.
From the notes: the Riva from 8 degrees on the left across the picture, the middle of the palace at 23, the bell tower at 25, far right Mosor
(78 degrees, 1,339 m), whose ridge falls towards the left. The evening sun stands on the left.
Between them, placed from memory: the red arcades of the Prokurative at the west end of the Riva, the octagonal Venetian tower, the small belfry over
the Iron Gate, the Brass Gate, the Vestibule, the cathedral to the right of the bell tower, the south-east corner tower, the market, St Dominic, the
harbour office and the ferry quay. Behind the town the bay of Kaštela with the cranes of the shipyard, Kozjak above it and the gap of Klis.

Heights are about 1:6, the front of the palace is some 1:8 long, boats and people are a little larger. The horizon stands for about 60 degrees; the
palace is drawn far larger than that, so whatever lies beside it has moved outwards, and Mosor inwards.
The notes give the height of the tower (57 m), the plan of the sea front (solid below, an open gallery above, changed by later houses), palms and
lamps on the Riva and the bearings above. Everything else is from memory: storeys and openings of the tower, cathedral, Vestibule, belfries,
Venetian tower and Prokurative, the outline of both ranges, the fortress, the shipyard, the stadium, and the ferry quay on the right (the notes
only have a reference point in the basin, left of the palace). Free inventions: every house, shop, stall and boat.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt, tan
from random import Random

import numpy as np

from city_kit import city_bond, city_pantiles, city_parts, city_paving
from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

nagib, cilj = 11.6, 4.6
aim_camera(xyz(0.,-focus*cos(radians(nagib)),cilj+focus*sin(radians(nagib))),nagib,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,cilj))

import backdrop as bd  # reads the camera

lens = bd.Lens()
more = -.62                             # the sea
otklon = 4.                             # the Riva against the picture plane, in degrees
rub, procelje = -4.7, 1.9               # edge of the quay and front of the palace, measured inland along the Riva
kraj, zal = .455, .424                  # where the town ends in the frame, and the far shore of the bay
KAT = .5                                # a storey


# --- Materials ----------------------------------------------------------------------------------------------

for name,tone,shade in (
        ('Kamen','efe5d2','cdbfa2'), ('Bijeli kamen','f6efe1','dccfb8'), ('Sivi kamen','cfc6b6','a89d8b'), ('Žbuka bijela','f8f2e5','ded3bf'), ('Žbuka krem','f3e3c4','d8c29b'),
        ('Žbuka oker','e6c088','c49a60'), ('Žbuka ružičasta','eac3a8','c99a7e'), ('Žbuka siva','ddd6c8','b9b0a0'), ('Prokurative','b9543f','8f3b2d'), ('Ploče','e0d6c4','c4b7a1'), 
        ('Pločnik','cdbfa6','ab9b82'), ('Asfalt','948c82','7a7269'), ('Kora','8a7058','5c4735'), ('Deblo palme','96795b','6b543e'),
        ('Drvo','a06a43','74482c'), ('Lakirano drvo','b8713a','85491f'), ('Paluba','c79c69','9c7446'), ('Daske','a98f70','81694e'), ('Terasa','c98d67','a56c4c')):
    surface(name,tone,.82,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone,shade,course in (
        ('Zidine','dccdaf','ad9c7b',.2), ('Bunja','d4c5a8','a39372',.25), ('Kuća od kamena','dccfb7','b3a486',.1), ('Kuća od sivca','cfc4b0','a0947f',.1), ('Zvonik','f5edde','d6c8ae',.13), ('Kosina','e6d9c2','bfb096',.11), ('Opeka','c98f6c','9a6248',.06), ('Obala','d6ccb9','a89c86',.22), ('Mokra obala','7a7462','565342',.22)):
    city_bond(surface(name,tone,.84,texture=(shade,(2.6,2.8,3.1),.016)),course=course)
for name,tone in (
        ('Bijela','fdfaf2'), ('Crvena','cf3b30'), ('Modra','2c63a8'), ('Tamnomodra','1f3459'), ('Plava','74b3d8'), ('Zelena','2f8a62'), ('Tamnozelena','2c5b48'), ('Žuta','f3c446'), ('Narančasta','ea7a37'), ('Tirkizna','41b0ab'),
        ('Ružičasta','e28ba0'), ('Ljubičasta','9f93c6'), ('Crna','26272c'), ('Koža','dfa27a'), ('Tamna koža','a46d4a'), ('Svijetla koža','eebc98'), ('Kosa','392a22'), ('Plava kosa','a9814f'),
        ('Platno','fbf6ea'), ('Sirovo platno','ead9b6'), ('Jedro','f6ecd6'), ('Šav','cdbb99'), ('Škure','3f7355'), ('Tamne škure','2f5a45'), ('Sive škure','7f9486'), ('Vrata','6b4530'), ('Okvir','f7f1e4'), ('Sjena','4a4038'),
        ('Mreža','3f7f78'), ('Guma','2b2b30'), ('Antivegetativ','8e3a30'), ('Svijetlosiva','ccd1d3'), ('Siva','8e979d')):
    surface(name,tone,.55)
surface('Željezo','2c3034',.45,.4)
surface('Cink','a9a9a5',.55,.2)
surface('Inoks','cfd4d6',.25,.7)
surface('Mjed','c8953f',.34,.6)
city_paving(material('Ploče'),.72,.36,radians(otklon))
kupe = [city_pantiles('Kupa '+name,tone,shade,rib=.17,course=.1) for name,tone,shade in
        (('crvena','c67249','8d4c33'), ('stara','b67452','7f5038'), ('svijetla','d59567','a26643'), ('tamna','a96749','734231'))]


def svjetlo(name, tone, rough, metal, glow, share):
    """A surface with a light of its own that follows the hours."""
    bs = surface(name,tone,rough,metal).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(glow)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',share.get(phase,0.),frame)


svjetlo('Kugla','fff4da',.3,0.,'ffdc9a',dict(dawn=1.,day=.08,evening=.9,dusk=4.4,night=8.))
svjetlo('Crveno svjetlo','d8322b',.35,0.,'ff2a1c',dict(dawn=.7,day=.1,evening=.45,dusk=3.,night=5.))
svjetlo('Zeleno svjetlo','1f9a5c',.35,0.,'22ff86',dict(dawn=.7,day=.1,evening=.45,dusk=3.,night=5.))
svjetlo('Brodsko staklo','25343f',.16,.35,'ffc880',dict(dawn=.35,day=0.,evening=.14,dusk=1.2,night=2.))
svjetlo('Tamni luk','5a4c40',.7,0.,'ffa95a',dict(dawn=.05,day=0.,evening=.03,dusk=.22,night=.42))
svjetlo('Izlog','4b4238',.25,.1,'ffbf75',dict(dawn=.5,day=.05,evening=.55,dusk=1.7,night=2.4))

stakla = []
for i,(base,shade,tint,gain) in enumerate((
        ('4a6a82','2a3d52','986549',.02), ('55656f','2e3440','c78747',.05), ('41576a','252c3c','ffc065',.6),
        ('45464c','202128','ffbe73',1.6), ('52463f','292227','ef8b35',1.2), ('57534f','2a2830','ffd291',2.1))):
    stakla.append('Staklo %d'%i)
    bs = surface(stakla[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.3,'day':.015,'evening':.3,'dusk':.85,'night':1.05}[phase]*gain,frame)

for family,tones in (
        ('Palma',('2c4a2b','3b5e31','4a7238','5f8841','789c4a','93b159','afc26f')),
        ('Bor',('203b28','2b4d2f','3a6035','4c733c','638746','7d9b52','9db063')),
        ('Platana',('27482b','355c31','467138','5c8641','769b4b','92ae5b','aec36e')),
        ('Maslina',('4a5b42','5b6d4e','6e815b','83966a','99aa7c','aebc90','c3cea6')),
        ('Čempres',('1f3828','28472f','345838','456b41','5b7f4b','759356','92a866')),
        ('Bugenvilija',('7d1f52','9c2963','b93774','cf4d88','dd6b9c','e98fb2','f2b2c8')),
        ('Lavanda',('5c5a86','6f6aa0','857db8','9c93cb','b1a8da','7d8f6a','93a47c'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('d3322f','e85f7d','f0b040','f6f1e6')):
    foliage('Cvijet %d'%i,tone,(tone,(9.,9.,9.),.02))


def staklo(rng, toplo=False):
    return stakla[rng.choice((2,3,3,4,4,5) if toplo else (0,0,1,1,2,2,3,3,4,5))]


# --- The lie of the land --------------------------------------------------------------------------------------

def suave(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


grad = bd.City('Split',305,near=6.5,far=94.,top=kraj,level=.95,turn=.2,shrink=.4,cell=(7.4,6.2),storey=.5,pitch=.38,street=.5,haze=(.02,.36),start=14.4,paint=62.)


def tlo(x, d):
    """Ground of the town: level behind the quay, a little higher inside the palace, then falling away with the kit city."""
    a = radians(otklon)
    if -23.9 < x*cos(a)+d*sin(a) < -18.5 and d*cos(a)-x*sin(a) < 8.:                # the square of the Prokurative
        return 0.
    if d >= 6.5:
        return grad.ground(x,d)
    return .95*suave(((d*cos(a)-x*sin(a))-2.3)/max(.5,6.5*cos(a)-x*sin(a)-2.3))


def riva(name='Riva'):
    """The axes of the water front: x along the quay, d inland, level with the paving."""
    return Frame(name,0.,0.,0.,otklon)


def mjesto(s, t):
    """Camera-local (x, d) of a place given along the water front."""
    a = radians(otklon)
    return s*cos(a)-t*sin(a), s*sin(a)+t*cos(a)


# --- Kozjak, the gap of Klis and Mosor ---------------------------------------------------------------------------

kozjak = ((-31.,2.05),(-27.5,2.3),(-24.,2.62),(-21.,2.78),(-18.,2.72),(-15.5,2.9),(-13.,2.74),(-11.,2.86),(-9.,2.62),(-7.2,2.52),(-5.4,2.58),(-3.6,2.4),(-1.8,2.3),(-.2,2.34),(1.4,2.12),(2.8,2.),(4.,1.72),(5.,1.3),(5.9,.9),(6.9,.62),(8.4,.4),(11.,.22),(16.,.1),(31.,.05))
mosor = ((-31.,.05),(3.,.05),(6.,.2),(8.,.5),(9.4,.95),(10.6,1.6),(11.8,2.3),(13.,2.75),(14.2,3.2),(15.4,3.5),(16.6,3.95),(17.8,4.05),(19.,4.4),(20.4,4.5),(21.8,4.3),(23.4,4.36),(25.4,4.),(28.,3.7),(31.,3.4))


def greben(name, profil, d, *, haze, sky, seed, litica=.46, pojas=.2, sirina=7., suma=.24, golo=0., gube=.09, stijena=('c2b7a5','7d736a'), zeleno=('5b7150','8b8b60')):
    """A limestone ridge in the painted distance: a grey wall below a long crest, scree under it, scrub and pines at the foot.
    litica is the share of the height that the wall takes, pojas its width on the slope, golo how bare the slope is, gube how deep its folds."""
    us = np.linspace(-31.,31.,731)
    nf, nw = 230, 62
    ws = np.linspace(0.,sirina,nf+1)
    px, ph = np.array(profil).T
    top = float(ph.max())
    line = sum(np.interp(us+o,px,ph) for o in (-.44,-.22,0.,.22,.44))/5.
    pun = np.clip(line/(.55*top),.06,1.)
    line = line+pun*top*(.03*bd._fractal(us*.8,us*0+3.1,seed,4)+.012*bd._fractal(us*3.9,us*0+9.4,seed+5,4,.6))
    U, W = np.meshgrid(us,ws,indexing='ij')
    F = W/sirina
    base = np.interp(U+.5*bd._noise(U*.3,W*.35+2.,seed+2)*np.minimum(1.,3.*F),us,line)
    pun = np.clip(base/(.55*top),.06,1.)
    # The wall steps forward in buttresses and back into gullies, higher in some places than in others.
    # It has two tiers with a ledge between them, whose buttresses do not stand above each other.
    dio = np.clip(litica*(1.+1.1*bd._noise(U*.23,W*0.+5.,seed+9)+.55*bd._noise(U*.83,W*0.+2.,seed+10)),.05,.8)
    siri = pojas*(1.+.5*bd._noise(U*.37,W*0.+8.,seed+11))
    def stuba(od, broj, jako):
        rebra = bd._fractal(U*broj+.4*W,W*.3+1.,seed+broj*7,4,.6)*np.clip(.55+1.1*bd._noise(U*.41,W*0.+3.,seed+broj*5),.12,1.)
        q = np.clip((F-od+jako*rebra)/(.34*siri),0.,1.)
        return q*q*(3.-2.*q)
    visina = np.clip(.52+.5*bd._noise(U*.31,W*0.+7.,seed+12),.2,.85)
    haut = base*(1.-dio*(visina*stuba(.02,1,.05)+(1.-visina)*stuba(.03+.62*siri,2,.06))-(1.-dio)*np.clip((F-.6*siri)/(1.-.6*siri),0.,1.)**.78)
    haut = haut+gube*top*pun*bd._fractal(U*.75,W*.7,seed+13,4)*np.sin(pi*np.minimum(1.,F*1.1))**.7
    gu, gw = np.gradient(haut,us,ws)
    cut, cu, cw, prof = np.zeros_like(haut), np.zeros_like(haut), np.zeros_like(haut), .12
    for k,tile in enumerate((.7,1.5,3.1)):
        h, a, b = bd._gullies(U*tile+3.7*k,W*tile*.7,-1.35*gu-cu,-1.35*gw-cw,seed+17*k)
        cut = cut+prof*(h-.55)/tile*.6
        cu, cw = cu+a*prof*1.2, cw+b*prof*1.2
        prof *= .78
    haut = haut+cut*np.clip(F*8.,.1,1.)*np.clip((1.-F)*2.6,0.,1.)*pun
    # Beds of limestone, nearly level, that break off as ledges.
    sloj = .27
    z = (haut+.05*U+.2*bd._fractal(U*.3,W*.3,seed+19,3))/sloj
    r = z-np.floor(z)
    zid = np.clip((dio*base+haut-base+.12*top)/(.12*top),0.,1.)*np.clip(F*12.,0.,1.)*pun
    haut = haut+sloj*.5*zid*(np.clip((r-.5)*3.2,-.5,.5)-(r-.5))
    gu, gw = np.gradient(haut,us,ws)
    strmo = np.sqrt(gu*gu+gw*gw)
    udub = bd._blur(haut,6)-haut
    mrlja, sitno = bd._fractal(U*1.2,W*1.5,seed+23,4), bd._fractal(U*5.3,W*6.1,seed+29,3,.6)
    sipar = np.clip((udub-.03)*8.,0.,1.)*np.clip(1.4-F*2.2,0.,1.)*np.clip(2.2-strmo,0.,1.)
    grmlje = np.clip(1.5-1.7*golo-2.2*np.clip(strmo-.55,0.,1.)-.8*zid+.9*mrlja+.6*sitno+1.2*np.clip(udub,0.,.2)-.5*haut/top,0.,1.)*(1.-.7*sipar)
    borovi = np.clip((suma*top-haut+.5*mrlja+1.6*np.clip(udub,-.1,.2))/.3,0.,1.)
    haut = haut+.05*borovi*(.5+.75*bd._noise(U*6.3,W*7.3,seed+31)+.45*bd._noise(U*12.9,W*14.7,seed+37))
    gu, gw = np.gradient(haut,us,ws)
    norm = np.sqrt(gu*gu+gw*gw+1.)
    sun, suns = [], bd._suns()
    for when in ('evening','dawn','day'):
        x, w, v = suns[when]
        sun.append(np.clip((-gu*x-gw*w+v)/norm,0.,1.)*bd._shadow(haut,us[1]-us[0],ws[1],suns[when]))
    sun[2] = .66*sun[2]
    open_ = np.clip(1.-(bd._blur(haut,5)-haut)/.16*.5,.4,1.35)*(.66+.3/norm)
    def tone(h):
        return np.array(color(h)[:3])
    def blend(a, b, t):
        return a*(1.-t[...,None])+b*t[...,None]
    tint = blend(tone(stijena[0]),tone(stijena[1]),np.clip(.42+.9*bd._fractal(U*1.7,z*.5,seed+41,4),0.,1.))
    tint = blend(tint,tone('c79a78'),.3*np.clip(1.7*bd._fractal(U*2.6+.4*z,z*.35,seed+43,3)-.05,0.,1.)*zid)
    tint = blend(tint,tone('dcd3c3'),.6*sipar)
    tint = blend(tint,blend(tone(zeleno[0]),tone(zeleno[1]),np.clip(.5+1.2*bd._noise(U*.8,W*1.3,seed+47),0.,1.)),.9*grmlje)
    tint = blend(tint,blend(tone('2f4d38'),tone('4d7045'),np.clip(.5+1.3*bd._noise(U*2.9,W*3.3,seed+53),0.,1.)),borovi)
    # Rows of the mesh stand closer together where the face is steep.
    run = np.sqrt(np.diff(ws)**2+np.mean(np.abs(np.diff(haut[line > .4*top],axis=1)),0)**2)
    arc = np.concatenate(((0.,),np.cumsum(run)))
    row = np.interp(np.linspace(0.,arc[-1],nw+1),arc,np.arange(nf+1.))
    lo = np.minimum(nf-1,row.astype(int))
    part = row-lo
    def pick(v):
        t = part[None,:,None] if v.ndim == 3 else part[None]
        return v[:,lo]*(1.-t)+v[:,lo+1]*t
    haut, tint, open_, *sun = (pick(v) for v in (haut,tint,open_,*sun))
    ws = np.interp(row,np.arange(nf+1.),ws)
    points, foot, climb = np.empty((len(us),nw+1,3)), (.5-zal)*lens.rise, .2
    for j in range(nw+1):
        depth = d-ws[j]/lens.scale(d)*.9
        v = foot+climb*(1.-ws[j]/sirina)+haut[:,j]*(1.-climb/top)-1.*max(0.,ws[j]/sirina-.94)/.06
        a = depth-lens.d
        b = a*(v*lens.c-focus*lens.s)/(focus*lens.c+v*lens.s)
        points[:,j] = np.stack((lens.x+us*(a*lens.c-b*lens.s)/focus,np.full_like(us,depth),lens.z+b),1)
    mist = np.clip(haze+.2*(1.-np.clip(haut/(.5*top),0.,1.))**1.4*(1.-haze),0.,.97)
    below = points[:,-1:].copy()
    below[:,0,2] -= bd.SKIRT/lens.scale(d)
    points = np.concatenate((points,below),1)
    tint, open_, mist, *sun = (np.concatenate((v,v[:,-1:]),1) for v in (tint,open_,mist,*sun))
    world = np.stack((C*points[...,0]+S*points[...,1],-S*points[...,0]+C*points[...,1],points[...,2]),-1)
    n = nw+2
    i, j = np.meshgrid(np.arange(len(us)-1),np.arange(nw+1),indexing='ij')
    k = (i*n+j).ravel()
    mean = '%02x%02x%02x'%tuple(round(255*float(v)**(1/2.2)) for v in tint.reshape(-1,3).mean(0))
    ob = mesh('Valley • '+name,world.reshape(-1,3).tolist(),np.stack((k,k+1,k+n+1,k+n),1).tolist(),bd._painted(name,haze,sky,(9.,.1),mean),True)
    def field(label, kind, slot, data):
        ob.data.attributes.new(label,kind,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())
    rgba = np.ones((*mist.shape,4))
    rgba[...,:3] = np.stack(sun,-1)
    field('Sunlight','FLOAT_COLOR','color',rgba)
    rgba = rgba.copy()
    rgba[...,:3] = tint
    field('Tint','FLOAT_COLOR','color',rgba)
    field('Openness','FLOAT','value',open_)
    field('Mist','FLOAT','value',mist)
    ob.visible_shadow = ob.visible_diffuse = False
    return bd.Range(lens,us,line,nw,points)


def naselje(rng, name, breg, count, u0, u1, t0, t1, veil, k=1.):
    """Small pale houses under tiled roofs on a painted slope, some of them with light."""
    b, e = city_parts(), k/lens.scale(breg.points[0,0,1])
    zidovi, crijep = [bd._matter(t,veil,.05) for t in ('fbf4e6','efe2cb','e6d3b6')], [bd._matter(t,veil,.05) for t in ('c4714c','a9603f')]
    okno, svjetla = bd._matter('4a5560',veil,.05), bd._spark('ffc27a',4.,veil)
    for _ in range(count):
        x, d, z = breg.slope(rng.uniform(u0,u1),rng.uniform(t0,t1))
        w, h = rng.uniform(.17,.3)*e, rng.uniform(.13,.2)*e
        d -= .25*e
        zid, krov = rng.choice(zidovi), rng.choice(crijep)
        b.block(x,d,z+.35*h,w,.18*e,1.3*h,zid)
        b.add([(x-.56*w,d-.11*e,z+h),(x+.56*w,d-.11*e,z+h),(x+.4*w,d,z+1.42*h),(x-.4*w,d,z+1.42*h)],[(0,1,2,3)],krov)
        for i in range(2):
            b.block(x+(i-.5)*.42*w,d-.095*e,z+.62*h,.2*w,.004,.4*h,svjetla if rng.random() < .4 else okno)
    ob = b.draw('Valley • '+name,0,0,0)
    ob.visible_shadow = False


def tvrdava(breg, u):
    """The fortress of Klis: a long wall in steps on its rock, towers at both ends."""
    b, (x,d,z) = city_parts(), breg.crest(u)
    e = 1.35/lens.scale(d)
    zid, sjena, krov = (bd._matter(t,.12,.04) for t in ('eadcc2','a89a86','a9623f'))
    for a,w,h,o in ((-.62,.5,.13,0.),(-.22,.46,.2,.02),(.2,.5,.25,.04),(.6,.46,.17,.02)):
        b.block(a*e,(.1-o)*e,(h-.3)*.5*e,w*e,.24*e,(h+.3)*e,zid)
        b.block(a*e,(.1-o)*e,(h+.006)*e,(w+.02)*e,.26*e,.014*e,sjena)
    for a,w,h in ((-.86,.13,.2),(-.02,.12,.34),(.42,.15,.36),(.84,.12,.24)):
        b.block(a*e,0.,(h-.3)*.5*e,w*e,w*e,(h+.3)*e,zid)
    b.add([(.12*e,-.02*e,.26*e),(.36*e,-.02*e,.26*e),(.33*e,.08*e,.33*e),(.15*e,.08*e,.33*e)],[(0,1,2,3)],krov)
    bd.put(b,'Klis',x,d-.2*e,z-.05*e,0.,haze=.12,paint=True)


def poljud():
    """The stadium at Poljud: an oval bowl between two bent roofs like the halves of a shell."""
    b, n = city_parts(), 30
    beton, krov, rub_, trava = (bd._matter(t,.18,.08) for t in ('e9e4da','dfe8ee','ffffff','6f9a4e'))
    def oval(s, z):
        return [(s*2.5*cos(2*pi*k/n),s*1.75*sin(2*pi*k/n),z) for k in range(n)]
    a, c, e, g = oval(.86,0.), oval(1.,.52), oval(.94,.55), oval(.55,.12)
    for p,q,m in ((a,c,beton),(c,e,rub_),(e,g,beton)):
        for k in range(n):
            b.face([p[k],p[(k+1)%n],q[(k+1)%n],q[k]],m)
    b.face(g,trava)
    for s in (-1,1):
        def at(i, j):
            u, t = 2.*i/14.-1., j/4.
            return (2.55*u,s*(1.78*sqrt(1.-.86*u*u)*(1.-t)+t*.62*(1.-u*u)+t*.5*abs(u)),.5+.12*t*(1.-u*u)+.95*(1.-u*u)**.8*(.45+.55*t))
        for i in range(14):
            for j in range(4):
                q = [at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)]
                b.face(q if s < 0 else q[::-1],krov)
                b.face(q[::-1] if s < 0 else q,krov)
            b.tube(at(i,4),at(i+1,4),.035,rub_,n=4)
    return b


def obzor(rng):
    """The bay behind the town, villages along its far shore, Kozjak, the gap of Klis, Mosor, and a last pale range in the gap."""
    zaljev = bd.water('Kaštelanski zaljev',near=93.,far=166.,level=lens.at(0.,kraj+.012,93.)[1],top=zal,deep='3f7f96',haze=(.16,.34),glitter=1.8)
    for u,top,l,kind,turn,hull in ((-9.3,.4345,5.2,'ferry',.12,'24487c'),(3.2,.4315,6.4,'cargo',pi-.1,'8a3b30'),(-17.,.4322,4.4,'cruise',.05,'f0ece4')):
        x, d = zaljev.spot(u,top)
        bd.put(bd.ship(l,kind,hull=hull),'Zaljev • brod %.0f'%u,x,d,zaljev.base(d),turn,haze=.24,paint=True,sky=.1)
    for u,top in ((-12.6,.4362),(-6.1,.4378),(-1.9,.4332),(6.,.4356),(-20.,.4372)):
        x, d = zaljev.spot(u,top)
        bd.put(bd.ship(.75,'sail'),'Zaljev • jedro %.0f'%u,x,d,zaljev.base(d),.3,haze=.2,paint=True,sky=.1)
    bd.mountains('Svilaja',[(-31.,.8),(-8.,.9),(0.,1.15),(3.6,1.4),(5.6,1.62),(7.2,1.8),(8.8,1.72),(10.6,1.5),(14.,1.2),(31.,.8)],244.,zal,haze=.6,sky=.2,rugged=.45,treeline=.3,rock=('c9c2c0','9c95a0'),seed=5,detail=.6)
    greben('Mosor',mosor,216.,haze=.36,sky=.12,seed=61,litica=.15,pojas=.24,sirina=9.,suma=.14,golo=.34,gube=.17,stijena=('cac1b4','877e7a'),zeleno=('667757','8c8a66'))
    greben('Kozjak',kozjak,190.,haze=.25,sky=.08,seed=17)
    stijena = bd.mountains('Klis • stijena',[(-31.,.0),(4.6,.0),(5.9,.28),(6.9,.85),(7.5,1.36),(7.9,1.5),(9.4,1.54),(9.9,1.38),(10.7,.85),(12.2,.42),(15.,.2),(31.,.1)],180.,zal,haze=.16,sky=.06,rugged=.6,treeline=.5,rock=('bdb2a0','81766d'),cover=('53694a','7d8056'),seed=8,detail=1.1)
    tvrdava(stijena,8.75)
    obala = bd.hills('Kaštela',[(-31.,.62),(-26.,.5),(-21.,.66),(-16.,.48),(-11.,.6),(-6.5,.44),(-2.,.52),(2.5,.36),(6.,.3),(9.,.46),(12.,.72),(16.,.9),(20.,.82),(25.,1.),(31.,.9)],168.,zal,haze=.18,woods=('47684b','839159'),canopy=.05,seed=3,detail=.8,lights=(70,-24.,24.),
                    skirt=lambda u: 0. if u < 8.6 else 2.6)
    naselje(rng,'Kaštela • sela',obala,150,-24.,9.,.55,.97,.2)
    naselje(rng,'Solin • kuće',obala,70,8.,24.,.2,.95,.18)


def daleki_grad(rng):
    """The landmarks of the newer town and the town itself, white and tiled, with the shipyard on the bay behind it."""
    grad.hill(25.,62.,15.,2.4,16.)
    grad.hill(-24.,58.,12.,1.2,12.)
    for u,top,b,turn,k,veil in (
            (-4.9,.4615,bd.gantry(3.,3.9,tone='3f78a8'),.12,1.,.12), (-1.7,.4605,bd.crane(2.7,'slewing',tone='d9a13c'),.4,1.,.12), (-7.2,.4612,bd.crane(2.5,'slewing',tone='3f78a8'),-.5,1.,.12), (2.6,.4608,bd.crane(2.3,'slewing',tone='d9a13c'),.9,1.,.12),
            (-3.4,.4575,bd.ship(5.4,'cargo',hull='a5432f'),.1,1.,.14), (-15.2,.4695,poljud(),.16,1.35,.08),
            (16.4,.4665,bd.skyscraper(4.1,1.3,1.2,style='glass',crown='slope'),.35,1.,.2), (12.4,.4725,bd.skyscraper(3.6,1.3,1.2,style='slab'),.3,1.,.1)):
        grad.put(b,*grad.spot(u,top),turn,haze=veil,scale=k)
    grad.put(bd.church(4.6,1,wall='stone',head='pyramid',cap='b9683f',slim=.8),*grad.spot(-12.2,.492),.3,flood=.25)
    grad.put(bd.church(4.,1,wall='cream',head='needle',cap='copper',slim=.75),*grad.spot(7.6,.483),-.5,flood=.25)
    grad.put(bd.church(3.6,1,wall='white',head='pyramid',cap='b9683f',slim=.8),*grad.spot(19.2,.487),.5,flood=.25)
    def cetvrt(x, d):
        u = lens.see(x,d,grad.ground(x,d))[0]
        t = (d-14.)/80.
        if d > 74. and -17. < u < 7.5:
            return rng.choice(('villas','villas','village','park','copse'))
        if t < .14:
            return 'old'
        if t < .34:
            return rng.choice(('old','quarter','quarter','quarter','park'))
        if t < .72 or u > 8.:
            return rng.choice(('quarter','estate','estate','quarter','villas','park') if u > 3. or u < -9. else ('quarter','quarter','villas','estate','park'))
        return rng.choice(('quarter','villas','villas'))
    grad.fill(cetvrt,walls=('f6efe0','ede0c8','f2e4c8','e9d6b8','f1ece2','e4cdb0'),roofs=('c2744c','b0623f','cb8560','a95f41'),trees=('4b6b3b','39583a','5f7c45','7d9150'),
              roof=('hip','hip','gable','flat'),floors=(3,3,4,4,5),old=('gable','gable','gabled'),rise=.2,lit=.3,lamps=5,cypress=.22,pines=.34,paving='c4b59c',lawn='7d9156',slabs=(4,5,6,8),drape=True)
    grad.stats()


# --- Pieces ---------------------------------------------------------------------------------------------------

def ploha(f, x, d, z, w, h, mat):
    """An upright panel that looks at the viewer."""
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def pod(f, x, d, z, w, l, mat):
    """A level panel."""
    f.face([(x+i*w*.5,d+j*l*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def tokar(f, razine, mat, n=8, faza=None, kapa=True, x=0., d=0.):
    """Stack regular polygons given as (height, radius)."""
    faza = pi/n if faza is None else faza
    krug = [(cos(faza+2*pi*i/n),sin(faza+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in razine for u,v in krug],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(razine)-1) for i in range(n)]
            +([tuple(range(n*len(razine)-n,n*len(razine)))] if kapa else []),mat)


def vijenac(f, w, l, z, h=.1, van=.07, mat='Kamen', x=0., d=0.):
    """A cornice round a rectangle centred on (x, d). Its top is at z."""
    rows = ((z-h,.004),(z-.6*h,.4*van),(z-.45*h,.85*van),(z-.08*h,van),(z,van),(z+.02,.008))
    f.shape([(x+i*(w*.5+e),d+j*(l*.5+e),v) for v,e in rows for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
            [(4*k+i,4*k+(i+1)%4,4*k+4+(i+1)%4,4*k+4+i) for k in range(5) for i in range(4)],mat)


def lukovi(f, x0, x1, zs, z1, n, d0, d1, mat, stup=.045, koraka=6, ledja=True):
    """A slab from x0 to x1 with n round arches cut out of it. They spring at zs from supports of width stup, the slab ends at z1."""
    r = ((x1-x0)-(n-1)*stup)/(2.*n)
    for i in range(n):
        c = x0+r+i*(2.*r+stup)
        arc = [(c-r*cos(pi*k/koraka),zs+r*sin(pi*k/koraka)) for k in range(koraka+1)]
        for (a,p),(b,q) in zip(arc,arc[1:]):
            f.face([(a,d0,p),(b,d0,q),(b,d0,z1),(a,d0,z1)],mat)
            if ledja:
                f.face([(b,d1,q),(a,d1,p),(a,d1,z1),(b,d1,z1)],mat)
            f.face([(a,d0,p),(a,d1,p),(b,d1,q),(b,d0,q)],mat)
        if i < n-1:
            a, b = c+r, c+r+stup
            f.face([(a,d0,zs),(b,d0,zs),(b,d0,z1),(a,d0,z1)],mat)
            if ledja:
                f.face([(b,d1,zs),(a,d1,zs),(a,d1,z1),(b,d1,z1)],mat)
            f.face([(a,d1,zs),(b,d1,zs),(b,d0,zs),(a,d0,zs)],mat)
    return r


def stup(f, x, d, z0, z1, r, mat='Kamen', n=6):
    """A column with its base and capital."""
    f.box(x,d,z0+.35*r,2.7*r,2.7*r,.7*r,mat)
    f.tube((x,d,z0+.7*r),(x,d,z1-1.5*r),r,mat,.86*r,n=n)
    f.shape([(x+i*e,d+j*e,z) for z,e in ((z1-1.6*r,.9*r),(z1,1.5*r)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],mat)


def krug(f, x, z, r, d, mat, n=8):
    f.face([(x+r*cos(2*pi*i/n),d,z+r*sin(2*pi*i/n)) for i in range(n)],mat)


def lucno(f, x, z, w, h, mat, d=0., n=6, okvir=None, rub_=.045):
    """A round-arched opening on a wall. h is the height of the springing above the sill z."""
    def crta(e):
        return [(x-w*.5-e,z-(e > 0.)*.02)]+[(x-(w*.5+e)*cos(pi*i/n),z+h+(w*.5+e)*sin(pi*i/n)) for i in range(n+1)]+[(x+w*.5+e,z-(e > 0.)*.02)]
    if okvir:
        f.face([(u,d-.008,v) for u,v in reversed(crta(rub_))],okvir)
    f.face([(u,d-.014,v) for u,v in reversed(crta(0.))],mat)


# --- Planting ---------------------------------------------------------------------------------------------------

def palma(f, h, rng, blizu=True):
    """A date palm of the Riva: a stout trunk, a round head of feathered fronds, the lowest ones hang."""
    nagnuta, r = rng.uniform(-.03,.03)*h, .036*h**.6
    f.tube((0.,0.,-.05),(nagnuta*.4,0.,h*.5),r*1.25,'Deblo palme',r*.95,n=7 if blizu else 5)
    f.tube((nagnuta*.4,0.,h*.5),(nagnuta,0.,h),r*.95,'Deblo palme',r*1.35,n=7 if blizu else 5)
    kruna = f.child(nagnuta,0.,h,name='Crown clusters • palme')
    prvi = len(kruna.parts.faces)
    kruna.lump(0.,0.,.01,r*2.,r*2.,r*2.2,'Palma 1',rng,n=6)
    broj, koraka = (24,6) if blizu else (15,4)
    for i in range(broj):
        a, y = 2.39996*i+rng.uniform(-.12,.12), i/(broj-1.)
        l = .56*h**.5*rng.uniform(.88,1.1)*(1.-.16*y)
        mat = 'Palma %d'%min(6,int(.8+3.7*y+rng.random()*1.8))
        def at(t):
            q = l*t*(1.-.2*(1.-y)*t)
            return q*cos(a),q*sin(a),l*((.3+1.*y)*t-(1.16-.5*y)*t*t)
        hrbat = [at(j/koraka) for j in range(koraka+1)]
        for j in range(koraka):
            p, q = hrbat[j], hrbat[j+1]
            u, v = [(.078 if blizu else .14)*l*sin(pi*(.08+.9*k/koraka)) for k in (j,j+1)]
            for s in (-1,1):
                rub_ = [(p[0]-s*u*sin(a),p[1]+s*u*cos(a),p[2]-.55*u),(q[0]-s*v*sin(a),q[1]+s*v*cos(a),q[2]-.55*v)]
                kruna.face([p,q,rub_[1],rub_[0]][::s],mat)
                if blizu and j:
                    leaf(kruna,p,l*(.29-.022*j),l*.05,a+s*(1.1-.075*j),-l*(.09+.02*j),mat)
    if blizu:
        for i in range(3):                                                      # hanging bunches of dates
            a = 2.1*i+rng.random()
            kruna.lump(.11*cos(a),.11*sin(a),-.05,.035,.035,.06,'Palma 5',n=5,bands=2)
    kruna.finish_crown(prvi)


def stablo(f, name, family, h, r, rng, count=7, ravno=.65, deblo=True, tonovi=(2,4)):
    """A crown made of sprays around a short trunk."""
    if deblo:
        f.tube((0.,0.,-.05),(.03*h,0.,h*.62),.05*h**.7,'Kora',.03*h**.7,n=6)
    kruna = f.child(name=name)
    prvi = len(kruna.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.42,.58)
        kruna.spray(q*cos(a),q*sin(a),h*.78+(r*.3-q*.42)*ravno+rng.uniform(-.04,.04)*h,s,s,s*(ravno+.05),'%s %d'%(family,rng.randint(*tonovi)),rng,n=6)
    kruna.finish_crown(prvi)


def platana(f, h, r, rng):
    """A plane tree: a short trunk that forks low under a full round crown."""
    f.tube((0.,0.,-.05),(.02*h,0.,.46*h),.036*h**.7,'Kora',.028*h**.7,n=6)
    for a in (.4,2.5,4.6):
        f.tube((.02*h,0.,.44*h),(.02*h+.5*r*cos(a),.5*r*sin(a),.72*h),.018*h**.7,'Kora',.01*h**.7,n=4)
    kruna = f.child(name='Plane trees')
    prvi = len(kruna.parts.faces)
    for n,q,z,s in ((6,.62,.6,.42),(5,.4,.8,.44),(1,.0,.94,.42)):
        for i in range(n):
            a = 2*pi*(i+rng.uniform(-.2,.2))/n+z
            e = r*s*rng.uniform(.9,1.12)
            kruna.spray(q*r*cos(a),q*r*sin(a),h*(z+rng.uniform(-.03,.03)),e,e,e*.82,'Platana %d'%rng.choice((3,3,4) if z < .7 else (4,4,5)),rng,n=6)
    kruna.finish_crown(prvi)


def bor(f, h, rng, count=6):
    """An Aleppo or umbrella pine with a leaning, forked trunk below a flat crown."""
    for s in (-1,1):
        f.tube((.02*h,0.,.5*h),(.02*h+s*.2*h,.08*s*h,.76*h),.022*h**.7,'Kora',.012*h**.7,n=4)
    stablo(f,'Pinus pinea','Bor',h,.43*h,rng,count,.42)


def cempres(f, h, rng):
    f.tube((0.,0.,-.05),(0.,0.,.2*h),.03*h**.7,'Kora',n=5)
    kruna = f.child(name='Crown clusters • čempresi')
    prvi = len(kruna.parts.faces)
    for i in range(5):
        t = (i+.4)/5
        r = .11*h*(1.12-.86*t)
        kruna.spray(0.,0.,h*(.12+.84*t),r,r,.15*h,'Čempres %d'%(1+i//2),rng,n=6)
    kruna.finish_crown(prvi)


def bugenvilija(f, tocke, r, rng):
    """Sprays of magenta bracts at (x, d, z) points of a frame."""
    g = f.child(name='Bougainvillea • zidovi')
    for x,d,z in tocke:
        s = r*rng.uniform(.75,1.2)
        g.spray(x,d,z,s,s*.7,s*.85,'Bugenvilija %d'%rng.randint(1,4),rng,n=5)


def lonci(f, tocke, rng, k=1.):
    """Clay pots with geraniums, given as (x, z), in front of a wall or on a sill."""
    g = f.child(name='Terrace flowers • geraniji')
    for x,z in tocke:
        f.box(x,-.035,z,.07*k,.06*k,.06*k,'Terasa')
        g.lump(x,-.045,z+.06*k,.06*k,.05*k,.05*k,rng.choice(('Cvijet 0','Cvijet 0','Cvijet 1','Cvijet 3')),rng,n=5,bands=2)
        g.lump(x+.02*k,-.03,z+.035*k,.065*k,.04*k,.03*k,'Platana 3',rng,n=5,bands=2)


# --- Houses ---------------------------------------------------------------------------------------------------------

ispred = []                             # what stands in front: (from x, to x, depth and height of the ridge)
skure = ('Škure','Škure','Škure','Tamne škure','Tamne škure','Sive škure')


def vidi_se(x, d):
    """The lowest point of a front at depth d that any view shows above the roofs before it."""
    return max([-9.]+[z-(d-q)*.25 for a,b,q,z in ispred if q < d-.1 and a < x < b])


def stoji(a, b, t, vrh):
    """Note a building from a to b along the Riva, its ridge t metres inland, for the ones behind it."""
    ispred.append((mjesto(a,t)[0],mjesto(b,t)[0],mjesto((a+b)*.5,t)[1],vrh))


def prozor(f, x, z, w, h, rng, *, okvir='Kamen', boja='Škure', stanje=None, toplo=False, d=0.):
    """A window in a stone surround. Its green shutters stand open, one of them, or both are closed."""
    stanje = stanje or rng.choice(('otvoreno','otvoreno','otvoreno','pola','zatvoreno','bez'))
    ploha(f,x,d-.009,z+h*.5,w+.085,h+.085,okvir)
    if stanje == 'zatvoreno':
        for s in (-1,1):
            ploha(f,x+s*w*.252,d-.024,z+h*.5,w*.48,h*.99,boja)
    else:
        for s in (-1,1):
            ploha(f,x+s*w*.245,d-.015,z+h*.5,w*.43,h*.93,staklo(rng,toplo))
        for s in (-1,1) if stanje == 'otvoreno' else (rng.choice((-1,1)),) if stanje == 'pola' else ():
            f.box(x+s*w*.8,d-.02,z+h*.5,w*.46,.026,h*1.02,boja)
    f.box(x,d-.03,z-.03,w+.12,.055,.028,okvir)


def rublje(f, x, z, w, rng, d=-.09):
    """Washing on a line between two brackets of a front."""
    for s in (-1,1):
        f.box(x+s*w*.5,d*.5,z,.012,-d,.012,'Željezo')
    f.tube((x-w*.5,d,z),(x+w*.5,d,z),.004,'Željezo',n=3)
    n = max(3,round(w/.13))
    for i in range(n):
        if rng.random() < .86:
            a, h = x+w*((i+.5)/n-.5), rng.uniform(.12,.22)
            f.face([(a-.05,d-.003,z-h),(a+.05,d-.012,z-h),(a+.05,d-.003,z),(a-.05,d-.003,z)],rng.choice(('Bijela','Bijela','Plava','Crvena','Žuta','Ružičasta','Bijela')))


def balkon(f, x, z, w, rng, d=0., van=.16):
    """A small balcony on stone brackets with an iron rail."""
    f.box(x,d-van*.5,z-.025,w,van,.05,'Kamen')
    for s in (-1,1):
        f.box(x+s*w*.36,d-van*.35,z-.09,.045,van*.6,.08,'Kamen')
        f.box(x+s*w*.49,d-van*.5,z+.22,.014,van,.014,'Željezo')
    f.box(x,d-van+.008,z+.22,w,.016,.016,'Željezo')
    n = max(4,round(w/.075))
    for i in range(n+1):
        ploha(f,x+w*(i/n-.5)*.97,d-van,z+.11,.011,.22,'Željezo')
    if rng.random() < .6:
        lonci(f.child(0.,d-van-.01),[(x+w*u,z+.1) for u in ((-.3,.3) if w < .4 else (-.36,0.,.36))],rng,.95)


def dimnjak(f, x, d, z, h):
    """A chimney with a little tiled roof on it."""
    f.box(x,d,z+h*.5,.14,.14,h,'Žbuka bijela')
    f.box(x,d,z+h+.035,.1,.1,.07,'Sjena')
    for s in (-1,1):
        f.face([(x+s*.12,d-.1,z+h+.065),(x+s*.12,d+.1,z+h+.065),(x,d+.1,z+h+.13),(x,d-.1,z+h+.13)][::s],kupe[0])
    f.face([(x-.12,d-.1,z+h+.065),(x+.12,d-.1,z+h+.065),(x,d-.1,z+h+.13)],'Žbuka krem')


def dvovodni(f, w, l, z, nagib_, mat, zid, x=0., d=0., vuk=.06):
    """A tiled roof with its ridge along x over a house whose front stands at depth d."""
    h = nagib_*l*.5
    low, a, b = z-nagib_*vuk, x-w*.5-.03, x+w*.5+.03
    f.face([(a,d-vuk,low),(b,d-vuk,low),(b,d+l*.5,z+h),(a,d+l*.5,z+h)],mat)
    f.face([(b,d+l+vuk,low),(a,d+l+vuk,low),(a,d+l*.5,z+h),(b,d+l*.5,z+h)],mat)
    f.face([(x+w*.5,d,z),(x+w*.5,d+l,z),(x+w*.5,d+l*.5,z+h)],zid)
    f.face([(x-w*.5,d+l,z),(x-w*.5,d,z),(x-w*.5,d+l*.5,z+h)],zid)
    f.face([(a,d-vuk,low-.035),(b,d-vuk,low-.035),(b,d-vuk,low),(a,d-vuk,low)],'Terasa')
    f.tube((a,d+l*.5,z+h+.006),(b,d+l*.5,z+h+.006),.026,mat,n=5)
    return z+h


def zabatni(f, w, l, z, nagib_, mat, zid, x=0., d=0., vuk=.05):
    """A tiled roof whose gable looks at the viewer."""
    h = nagib_*w*.5
    low, a, b = z-nagib_*vuk, d-.05, d+l+.03
    for s in (-1,1):
        f.face([(x+s*(w*.5+vuk),a,low),(x+s*(w*.5+vuk),b,low),(x,b,z+h),(x,a,z+h)][::s],mat)
        f.face([(x+s*(w*.5+vuk),a,low-.035),(x+s*(w*.5+vuk),a,low),(x,a,z+h),(x,a,z+h-.035)][::s],'Terasa')
    f.face([(x-w*.5,d,z),(x+w*.5,d,z),(x,d,z+h)],zid)
    f.tube((x,a,z+h+.006),(x,b,z+h+.006),.026,mat,n=5)
    return z+h


def cetverovodni(f, w, l, z, nagib_, mat, x=0., d=0., vuk=.07):
    """A hipped roof over a rectangle whose front stands at depth d."""
    a, b = w*.5+vuk, l*.5+vuk
    m = min(a,b)
    p, q, low, h = max(.03,a-m), max(.03,b-m), z-nagib_*vuk, nagib_*m
    c = d+l*.5
    ring = [(x-a,c-b,low),(x+a,c-b,low),(x+a,c+b,low),(x-a,c+b,low)]
    if a > b:
        r, s = (x-p,c,low+h), (x+p,c,low+h)
        strane = ([ring[0],ring[1],s,r],[ring[1],ring[2],s],[ring[2],ring[3],r,s],[ring[3],ring[0],r])
        grbe = ((0,r),(1,s),(2,s),(3,r))
    else:
        r, s = (x,c-q,low+h), (x,c+q,low+h)
        strane = ([ring[0],ring[1],r],[ring[1],ring[2],s,r],[ring[2],ring[3],s],[ring[3],ring[0],r,s])
        grbe = ((0,r),(1,r),(2,s),(3,s))
    for strana in strane:
        f.face(strana,mat)
    for i in range(4):
        a_, b_ = ring[i], ring[(i+1)%4]
        f.face([(*a_[:2],low-.035),(*b_[:2],low-.035),b_,a_],'Terasa')
    f.tube(r,s,.024,mat,n=5)
    for i,e in grbe:
        f.tube(ring[i],e,.02,mat,n=4)
    return low+h


def luminar(f, x, l, z, nagib_, mat, zid, rng, d=0.):
    """A dormer with a gable of its own, as many roofs of the old town have."""
    t = .2*l
    z0 = z+nagib_*t
    f.box(x,d+t+.16,z0+.12,.3,.34,.3,zid)
    ploha(f,x,d+t-.018,z0+.13,.17,.2,'Kamen')
    ploha(f,x,d+t-.024,z0+.13,.12,.15,staklo(rng))
    zabatni(f,.32,.42,z0+.27,.75,mat,zid,x,d+t-.01,.04)


def krovna_terasa(f, w, l, z, zid, rng, x=0., d=0.):
    """A roof terrace behind a parapet: tiles, a pergola or washing, pots."""
    t, h = .07, .17
    for a,b,p,q in ((0.,t*.5,w,t),(0.,l-t*.5,w,t),(-w*.5+t*.5,l*.5,t,l-2*t),(w*.5-t*.5,l*.5,t,l-2*t)):
        f.box(x+a,d+b,z+h*.5,p,q,h,zid)
    pod(f,x,d+l*.5,z+.012,w-2*t,l-2*t,'Terasa')
    if rng.random() < .55:
        c = d+l*.45
        for i in (-1,1):
            for j in (-1,1):
                f.box(x+i*(w*.5-.16),c+j*.3,z+.24,.03,.03,.47,'Drvo')
        for j in (-1,1):
            f.box(x,c+j*.3,z+.485,w-.2,.035,.03,'Drvo')
        n = max(3,round(w/.2))
        for i in range(n):
            f.box(x+(w-.3)*(i/(n-1)-.5),c,z+.512,.025,.78,.022,'Drvo')
        v = f.child(name='Garden trunks • loza')
        for i in range(max(3,round(w/.26))):
            v.spray(x+rng.uniform(-.4,.4)*w,c+rng.uniform(-.26,.26),z+.56,.17,.17,.07,'Platana %d'%rng.randint(2,4),rng,n=5)
    else:
        rublje(f.child(x,d+l*.5),0.,z+.42,w*.72,rng,-.01)
        for s in (-1,1):
            f.tube((x+s*w*.36,d+l*.5,z),(x+s*w*.36,d+l*.5,z+.43),.009,'Željezo',n=3)
    lonci(f.child(x,d),[(w*rng.uniform(-.4,.4),z+h+.03) for _ in range(rng.choice((2,3)))],rng)
    if rng.random() < .5:
        a = rng.choice((-1,1))
        bugenvilija(f,[(x+a*w*(.42-.1*i),d-.03,z+h*(1.1-.3*(i%2))) for i in range(3)],.12,rng)
    return z+h


zidovi = ('Kuća od kamena','Kuća od kamena','Kuća od kamena','Kuća od sivca','Žbuka bijela','Žbuka krem','Žbuka krem','Žbuka oker','Žbuka ružičasta','Žbuka siva')


def kuca(f, w, l, katova, rng, *, krov=None, vidi=-9., zid=None, dolje=-.9, prizemlje=True, x=0., d=0.):
    """A house of the old town. vidi is the height from which its front shows. Returns the height of its ridge."""
    zid = zid or rng.choice(zidovi)
    h = KAT*katova+.1
    od = max(dolje,min(vidi-.4,h-.5))
    f.box(x,d+l*.5,(od+h)*.5,w,l,h-od,zid)
    okvir_, boja = rng.choice(('Kamen','Kamen','Bijeli kamen','Okvir')), rng.choice(skure)
    n = max(1,round(w/rng.uniform(.46,.58)))
    r = rng.random()
    for i in range(katova):
        z = KAT*i+.13
        if z+.32 < vidi:
            continue
        for j in range(n):
            a = x+w*((j+.5)/n-.5)
            if i == 0 and prizemlje:
                if j == int(r*n):
                    lucno(f,a,.0,.24,.3,'Vrata',d,6,okvir_)
                else:
                    prozor(f,a,z+.05,.17,.2,rng,okvir=okvir_,boja=boja,stanje='bez',d=d)
            elif (i+j) == katova-2 and r < .3 and i:
                ploha(f,a,d-.009,z+.13,.27,.47,okvir_)
                for s in (-1,1):
                    ploha(f,a+s*.05,d-.015,z+.12,.085,.4,staklo(rng))
                balkon(f,a,z-.1,min(.5,w/n*.9),rng,d)
            else:
                prozor(f,a,z,.165,.25,rng,okvir=okvir_,boja=boja,d=d)
    if r > .8 and katova > 2 and KAT*(katova-1) > vidi:
        rublje(f,x+rng.uniform(-.1,.1)*w,KAT*(katova-1)+.1,.55*w,rng,d-.09)
    mat, krov, p = rng.choice(kupe), krov or rng.choice(('dvo','dvo','dvo','zabat','cetiri','cetiri','terasa')), rng.uniform(.34,.42)
    if krov == 'terasa':
        return krovna_terasa(f,w,l,h,zid,rng,x,d)
    f.box(x,d-.015,h-.03,w,.07,.05,okvir_)
    if krov == 'zabat':
        vrh = zabatni(f,w,l,h,p,mat,zid,x,d)
        if w > 1.1:
            prozor(f,x,h-.02,.13,.15,rng,okvir=okvir_,boja=boja,stanje='bez',d=d-.002)
    elif krov == 'cetiri':
        vrh = cetverovodni(f,w,l,h,p,mat,x,d)
    else:
        vrh = dvovodni(f,w,l,h,p,mat,zid,x,d)
        if rng.random() < .4:
            luminar(f,x+rng.uniform(-.22,.22)*w,l,h,p,mat,zid,rng,d)
    if rng.random() < .6:
        dimnjak(f,x+rng.choice((-1,1))*rng.uniform(.12,.3)*w,d+l*rng.uniform(.38,.46),h+.1,rng.uniform(.3,.42))
    return vrh


# --- Diocletian's Palace: the front to the sea --------------------------------------------------------------------------

zid_h, galerija = 3.05, (1.72,1.92,2.42,2.74)        # top of the wall; string course, sills, springing and top of the gallery
zapad, istok = -13., 8.7                             # ends of the palace along the Riva
kula_w = 2.05
polje = .604                                         # a bay of the gallery
lode = (-9.0,-1.95,5.2)                              # the three wider openings of the gallery
kuce_na_zidu = (                                     # houses that stand in front of the wall: from, to, storeys, plaster, roof
    (-10.95,-9.75,6,'Žbuka oker','cetiri'), (-9.75,-8.3,5,'Kuća od kamena','dvo'), (-8.3,-7.35,7,'Žbuka krem','zabat'),
    (1.02,2.2,6,'Žbuka ružičasta','cetiri'), (2.2,3.25,5,'Žbuka bijela','dvo'))
kuce_u_zidu = (                                      # houses that rise above the wall: from, to, storeys above it, finish, roof
    (-7.35,-6.1,1,'Kuća od kamena','dvo'), (-6.1,-4.95,0,'Žbuka krem','terasa'), (-4.95,-3.55,2,'Žbuka krem','cetiri'), (-.35,1.02,0,'Kuća od kamena','terasa'),
    (3.25,4.3,1,'Žbuka bijela','dvo'), (4.3,5.35,0,'Kuća od kamena','terasa'), (5.35,6.6,1,'Kuća od kamena','cetiri'))


def pokriveno(a, b):
    """Whether a house stands in front of this stretch of the wall."""
    return any(p < b-.05 and q > a+.05 for p,q,*_ in kuce_na_zidu)


def galerija_luk(f, x, rng, vrsta):
    """One bay of the gallery, set back .13 behind the wall: open, glazed, walled up round a window, or blind."""
    z0, r, d = galerija[1], .19, .13
    zs = galerija[2]
    otvor = [(x-r,z0),(x+r,z0)]+[(x+r*cos(pi*i/8),zs+r*sin(pi*i/8)) for i in range(9)]
    mat = {'otvoreno': 'Tamni luk', 'staklo': stakla[rng.choice((2,3,4))], 'zazidano': rng.choice(('Žbuka krem','Kuća od sivca','Žbuka siva')), 'slijepo': 'Kuća od sivca'}[vrsta]
    f.face([(u,d,v) for u,v in otvor],mat)
    for s in (-1,1):
        f.face([(x+s*r,0.,z0),(x+s*r,d,z0),(x+s*r,d,zs),(x+s*r,0.,zs)][::-s],'Zidine')
    f.face([(x-r,0.,z0),(x+r,0.,z0),(x+r,d,z0),(x-r,d,z0)],'Kamen')
    if vrsta == 'staklo':
        f.box(x,d-.012,zs-.02,2*r,.02,.03,'Okvir')
        for s in (-1,1):
            f.box(x+s*.066,d-.01,(z0+zs)*.5+.09,.02,.018,zs-z0+.2,'Okvir')
        f.box(x,d-.01,z0+.2,2*r,.018,.02,'Okvir')
    elif vrsta == 'zazidano':
        prozor(f,x,z0+.1,.15,.24,rng,okvir='Kamen',boja=rng.choice(skure),stanje=rng.choice(('zatvoreno','bez','pola')),d=d)
    # The moulded arch and the half column on its bracket.
    for i in range(8):
        a, b = pi*i/8, pi*(i+1)/8
        f.face([(x+(r+e)*cos(t),-.022,zs+(r+e)*sin(t)) for t,e in ((a,0.),(a,.055),(b,.055),(b,0.))],'Kamen')
        f.face([(x+(r+e)*cos(t),v,zs+(r+e)*sin(t)) for t,e,v in ((a,.055,-.022),(a,.055,0.),(b,.055,0.),(b,.055,-.022))],'Kamen')


def polustup(f, x):
    z0, z1 = galerija[1]-.02, galerija[3]
    f.box(x,-.045,z0-.045,.12,.09,.07,'Kamen')
    f.face([(x-.045,-.004,z0-.17),(x+.045,-.004,z0-.17),(x+.05,-.085,z0-.08),(x-.05,-.085,z0-.08)],'Kamen')
    f.tube((x,-.03,z0-.01),(x,-.03,z1-.1),.042,'Kamen',.037,n=7)
    f.shape([(x+i*e,-.03+j*e,z) for z,e in ((z1-.11,.036),(z1-.03,.066),(z1,.066)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[(4*k+i,4*k+(i+1)%4,4*k+4+(i+1)%4,4*k+4+i) for k in range(2) for i in range(4)],'Kamen')


def loda(f, x):
    """A wide opening of the gallery: a high arch between two straight ones, over which the cornice bends."""
    z0, zs, d = galerija[1]-.02, 2.52, .3
    f.face([(x-.86,d,z0),(x+.86,d,z0),(x+.86,d,3.0),(x-.86,d,3.0)],'Tamni luk')
    f.face([(x-.86,0.,z0),(x+.86,0.,z0),(x+.86,d,z0),(x-.86,d,z0)],'Kamen')
    for s in (-1,1):
        f.face([(x+s*.86,0.,z0),(x+s*.86,d,z0),(x+s*.86,d,2.6),(x+s*.86,0.,2.6)][::-s],'Zidine')
        f.box(x+s*.61,.05,2.62,.5,.124,.13,'Kamen')                             # the straight lintels
        f.box(x+s*.385,.06,2.9,.11,.13,.33,'Zidine')
        for e in (.36,.84):
            stup(f,x+s*e,.0,z0,2.555,.05,'Bijeli kamen',8)
    lukovi(f,x-.33,x+.33,zs+.14,3.12,1,-.01,.16,'Zidine',koraka=10)
    for i in range(10):
        a, b = pi*i/10, pi*(i+1)/10
        f.face([(x+(.33+e)*cos(t),-.05,zs+.14+(.33+e)*sin(t)) for t,e in ((a,0.),(a,.1),(b,.1),(b,0.))],'Kamen')
        f.face([(x+(.33+e)*cos(t),v,zs+.14+(.33+e)*sin(t)) for t,e,v in ((a,.1,-.05),(a,.1,.02),(b,.1,.02),(b,.1,-.05))],'Kamen')
        f.face([(x+.33*cos(t),v,zs+.14+.33*sin(t)) for t,v in ((a,.0),(a,-.05),(b,-.05),(b,.0))],'Kamen')
    f.box(x,.12,z0+.13,1.62,.025,.02,'Kamen')
    for i in range(17):
        tokar(f,[(z0,.02),(z0+.05,.013),(z0+.12,.02)],'Bijeli kamen',5,x=x-.76+.095*i,d=.12,kapa=False)


def procelje_palace(rng):
    """The sea front: a solid lower half, the gallery of arches and half columns above, houses in front of it, in it and on it."""
    f = riva('Palača • zid').child(0.,procelje)
    a, b = zapad+kula_w, istok-kula_w
    z0, z1, zs, z2 = galerija[0], galerija[1]-.02, galerija[2], galerija[3]
    f.face([(a,0.,-.1),(b,0.,-.1),(b,0.,z0),(a,0.,z0)],'Bunja')
    f.box((a+b)*.5,-.035,.09,b-a,.07,.38,'Bunja')
    f.box((a+b)*.5,-.035,z0+.035,b-a,.09,.07,'Kamen')
    n = round((b-a)/polje)
    korak = (b-a)/n
    osi = [a+korak*(i+.5) for i in range(n)]
    lodje = [i for i in (min(range(1,n-1),key=lambda i: abs(osi[i]-x)) for x in lode) if not pokriveno(osi[i]-.4,osi[i]+.4)]
    sire = {j for i in lodje for j in (i-1,i,i+1)}
    for i,x in enumerate(osi):                                                      # the wall between and above the openings
        p, q = x-korak*.5, x+korak*.5
        f.face([(p,0.,z0),(q,0.,z0),(q,0.,z1),(p,0.,z1)],'Zidine')
        if i in sire:
            continue
        f.face([(p,0.,z1),(x-.19,0.,z1),(x-.19,0.,zs),(p,0.,zs)],'Zidine')
        f.face([(x+.19,0.,z1),(q,0.,z1),(q,0.,zs),(x+.19,0.,zs)],'Zidine')
        f.face([(p,0.,zs),(x-.19,0.,zs),(x-.19,0.,z2),(p,0.,z2)],'Zidine')
        f.face([(x+.19,0.,zs),(q,0.,zs),(q,0.,z2),(x+.19,0.,z2)],'Zidine')
        lukovi(f,x-.19,x+.19,zs,z2,1,0.,.13,'Zidine',koraka=8,ledja=False)
        skriveno = pokriveno(p,q)
        galerija_luk(f,x,rng,'slijepo' if skriveno else rng.choice(('otvoreno','otvoreno','staklo','staklo','zazidano','zazidano','slijepo')))
        if not skriveno:
            polustup(f,p)
            if i+1 == n or i+1 in sire:
                polustup(f,q)
    for i in lodje:
        x, w = osi[i], 1.5*korak
        for s in (-1,1):
            f.face([(x+s*.86,0.,z1),(x+s*w,0.,z1),(x+s*w,0.,z2),(x+s*.86,0.,z2)][::s],'Zidine')
            f.face([(x+s*.33,0.,2.66),(x+s*.86,0.,2.66),(x+s*.86,0.,z2),(x+s*.33,0.,z2)][::s],'Zidine')
        loda(f,x)
    # Architrave, frieze and cornice. They stop at the arches of the three wide openings.
    rez = [a]+[v for i in lodje for v in (osi[i]-.44,osi[i]+.44)]+[b]
    for p,q in zip(rez[::2],rez[1::2]):
        f.box((p+q)*.5,.1,z2+.05,q-p,.26,.1,'Kamen')
        f.box((p+q)*.5,.13,z2+.16,q-p,.26,.12,'Zidine')
        f.box((p+q)*.5,.07,z2+.255,q-p,.34,.07,'Kamen')
        f.box((p+q)*.5,.26,z2+.24,q-p,.12,.16,'Zidine')
    f.box((a+b)*.5,.45,1.55,b-a,.24,3.0,'Zidine')                                      # the back of the wall
    # The Brass Gate below the middle, and small old windows beside it.
    x = osi[min(lodje,key=lambda i: abs(osi[i]-lode[1]))]
    f.box(x,-.05,.42,.78,.1,.86,'Kamen')
    lucno(f,x,.0,.42,.46,'Tamni luk',-.1,8,'Bijeli kamen',.07)
    f.box(x,-.09,.88,.9,.14,.06,'Kamen')
    f.light('Mjedena vrata',(x,-.25,.62),3.,.1,'ffb468')
    for s in (-5.6,-3.6,-.3,4.2,6.1):
        f.light('Palača • reflektor',(s,-1.05,.95),15.,.3,'ffc78c',(s,0.,2.5))
    for s in (-.95,.95,-1.9,1.75):
        prozor(f,x+s,1.12,.15,.2,rng,stanje='bez',d=0.)
    bugenvilija(f,[(-3.75+.17*i,-.05,1.2+.16*sin(1.7*i)) for i in range(6)]+[(6.05+.15*i,-.05,1.3+.12*sin(2.3*i)) for i in range(4)],.15,rng)
    for i in range(6):                                                                     # wild caper and fig in the joints
        u = rng.uniform(a,b)
        if not pokriveno(u-.1,u+.1):
            f.child(name='Olive leaves • zid').spray(u,-.03,rng.uniform(.5,1.6),.1,.06,.1,'Maslina %d'%rng.randint(1,3),rng,n=5)


def kula(rng):
    """The south-east corner tower, the best preserved of the palace. The one at the other end has turned into a house."""
    f = riva('Palača • kula').child(istok-kula_w*.5,procelje-.42)
    w, h = kula_w, 3.72
    f.box(0.,w*.5,h*.5-.1,w,w,h+.2,'Zidine')
    f.box(0.,w*.5,.1,w+.1,w+.1,.4,'Bunja')
    vijenac(f,w,w,1.84,.1,.06,'Kamen',0.,w*.5)
    vijenac(f,w,w,3.06,.1,.07,'Kamen',0.,w*.5)
    vijenac(f,w,w,h+.03,.12,.09,'Kamen',0.,w*.5)
    for lado in (0,3):
        g = f.child(0.,w*.5,0.,90.*lado)
        for s in (-1,1):
            lucno(g,s*.46,2.12,.3,.36,('Tamni luk',stakla[3])[lado == 0 and s > 0],-w*.5,8,'Kamen',.06)
            ploha(g,s*.46,-w*.5-.012,.98,.07,.36,'Sjena')
        ploha(g,0.,-w*.5-.012,3.38,.09,.24,'Sjena')
    t = .09
    for x,d,p,q in ((0.,t*.5,w,t),(0.,w-t*.5,w,t),(-w*.5+t*.5,w*.5,t,w-2*t),(w*.5-t*.5,w*.5,t,w-2*t)):
        f.box(x,d,h+.14,p,q,.24,'Zidine')
    pod(f,0.,w*.5,h+.05,w-2*t,w-2*t,'Terasa')
    for s in (-.62,.1,.66):
        f.child(name='Olive leaves • kula').spray(s,.3+.2*rng.random(),h+.3,.2,.18,.16,'Maslina %d'%rng.randint(1,3),rng,n=5)
    f.light('Kula',(-.3,-2.2,.25),20.,.35,'ffc585',(-.1,0.,2.4))


def naslonjene_kuce(rng):
    """The houses in front of the wall and on it, the low shops along the Riva, and the house that has swallowed the western tower."""
    f = riva('Palača • kuće').child(0.,procelje)
    for i,(a,b,n,zid,krov) in enumerate(kuce_na_zidu):
        w, van = b-a, (.5,.42,.56,.48,.4)[i]
        g = f.child((a+b)*.5,-van,0.,0.,'Palača • kuće %d'%(1+i//2))
        vrh = kuca(g,w-.03,van+.95,n,rng,krov=krov,zid=zid,vidi=.62)
        izlog(g,w-.03,rng)
        stoji(a,b,procelje+.4,vrh)
    for i,(a,b,n,zid,krov) in enumerate(kuce_u_zidu):
        w = b-a
        g = f.child((a+b)*.5,.02 if krov != 'terasa' else .36,zid_h-.02,0.,'Palača • na zidu')
        if n:
            h = kuca(g,w-.03,1.25,n,rng,krov=krov,zid=zid,dolje=-.3,prizemlje=False)
        else:
            g.box(0.,.5,-.4,w-.03,1.,.86,zid)
            h = krovna_terasa(g,w-.03,1.,.03,zid,rng)
        stoji(a,b,procelje+.7,zid_h+h)
    g = riva('Palača • zapadna kula').child(zapad+kula_w*.5,procelje-.38)
    vrh = kuca(g,kula_w,1.95,7,rng,krov='cetiri',zid='Kuća od kamena',vidi=.0)
    for i in (2,4):
        g.box(0.,-.02,KAT*i+.04,kula_w+.06,.07,.05,'Kamen')
    stoji(zapad,zapad+kula_w,procelje+.5,vrh)
    stoji(istok-kula_w,istok,procelje+.6,3.9)
    # Low shops under the wall, each with a flat or a lean-to roof.
    g = riva('Palača • dućani').child(0.,procelje)
    for a,b,n in ((-7.33,-2.7,4),(-1.2,1.,2),(3.28,6.6,3)):
        sir = [rng.uniform(.8,1.2) for _ in range(n)]
        for w in [w*(b-a)/sum(sir) for w in sir]:
            ducan(g.child(a+w*.5,-.42),w-.03,.45,rng)
            a += w


def ducan(f, w, l, rng):
    """A single-storey shop against the wall: glass front, sign board, awning."""
    h, zid = rng.uniform(.6,.7), rng.choice(('Žbuka bijela','Žbuka krem','Kuća od kamena','Žbuka siva'))
    f.box(0.,l*.5,h*.5,w,l,h,zid)
    izlog(f,w,rng)
    if rng.random() < .5:
        mat = rng.choice(kupe)
        f.face([(-w*.5-.03,-.06,h-.01),(w*.5+.03,-.06,h-.01),(w*.5+.03,l-.01,h+.19),(-w*.5-.03,l-.01,h+.19)],mat)
        f.face([(-w*.5-.03,-.06,h-.045),(w*.5+.03,-.06,h-.045),(w*.5+.03,-.06,h-.01),(-w*.5-.03,-.06,h-.01)],'Terasa')
        for s in (-1,1):
            f.face([(s*w*.5,0.,h),(s*w*.5,l,h),(s*w*.5,l,h+.17)][::s],zid)
    else:
        f.box(0.,l*.5-.015,h+.02,w+.05,l+.05,.05,'Kamen')
        lonci(f,[(w*u,h+.075) for u in (-.36,0.,.34)],rng)


def izlog(f, w, rng, z=.0, h=.46):
    """A shop window with a door, lit in the evening."""
    ploha(f,0.,-.008,z+h*.5+.01,w-.12,h+.04,'Okvir')
    n = max(2,round(w/.42))
    vrata = rng.randrange(n)
    for i in range(n):
        a = (w-.16)*((i+.5)/n-.5)
        ploha(f,a,-.014,z+(h*.5 if i == vrata else h*.56),(w-.16)/n-.04,h-.04 if i == vrata else h*.8,'Izlog')


# --- The bell tower, the cathedral and what stands around the Peristyle ----------------------------------------------------------

zvonik_u = .3, 11., 7.                  # foot of the bell tower and its turn


def kat_zvonika(f, w, z0, z1, polja, lukova, *, prsa=.16, stup_=.036, ugao=.25, dvostruki=False):
    """One open storey: piers at the corners, on every side `polja` openings with `lukova` small round arches on columns."""
    m, h = 'Zvonik', z1-z0
    for i in (-1,1):
        for j in (-1,1):
            f.box(i*(w-ugao)*.5,j*(w-ugao)*.5,(z0+z1)*.5,ugao,ugao,h,m)
    pod(f,0.,0.,z0+.02,w-.1,w-.1,'Kamen')
    sred, dub = .13, .17
    s = (w-2*ugao-(polja-1)*sred)/polja
    for strana in range(4):
        g = f.child(0.,0.,0.,90.*strana)
        q = -w*.5+.02                                                               # the arches stand a little behind the piers
        g.box(0.,q+dub*.5,z0+prsa*.5,w-2*ugao,dub,prsa,m)
        g.box(0.,q+dub*.5-.012,z0+prsa+.014,w-2*ugao,dub+.035,.028,'Kamen')
        for i in range(polja):
            a = -w*.5+ugao+i*(s+sred)
            r = (s-(lukova-1)*.05)/(2.*lukova)
            zs = z1-.13-r-(.1 if dvostruki else 0.)
            lukovi(g,a,a+s,zs,z1,lukova,q,q+dub,m,.05,6)
            for k in range(1,lukova):
                x = a+k*(2*r+.05)-.025
                stup(g,x,q+dub*.5,z0+prsa+.028,zs,stup_,'Bijeli kamen',7)
            if dvostruki:                                                               # a blind arch round each pair
                R = s*.5-.01
                for t in range(8):
                    u, v = pi*t/8, pi*(t+1)/8
                    c, k_ = a+s*.5, .62
                    g.face([(c+(R+e)*cos(b),q-.02,zs+k_*(R+e)*sin(b)+.05) for b,e in ((u,-.045),(u,0.),(v,0.),(v,-.045))],'Kamen')
            if i:
                g.box(a-sred*.5,q+dub*.5-.01,(z0+z1)*.5+prsa*.5,sred,dub+.02,h-prsa,m)
                g.tube((a-sred*.5,q-.012,z0+prsa+.03),(a-sred*.5,q-.012,z1-.06),.028,'Bijeli kamen',n=5)
        for e in (-1,1):                                                                # slender shafts on the corners
            g.tube((e*(w*.5-.035),-w*.5-.004,z0+.05),(e*(w*.5-.035),-w*.5-.004,z1-.05),.03,'Bijeli kamen',n=5)


def zvonik():
    """St Domnius' bell tower: five open storeys that grow lighter upwards, a narrower one on top and a steep stone pyramid."""
    x, d, giro = zvonik_u
    f = Frame('Zvonik sv. Duje',x,d,tlo(x,d),giro)
    f.x, f.d, f.z = f.x*.94, f.d*.94, f.z*.87                                      # 57 m against the 18 m of the wall
    w = 2.06
    f.box(0.,0.,.62,w+.14,w+.14,1.44,'Zvonik')
    vijenac(f,w+.14,w+.14,1.42,.12,.07)
    for strana in range(4):
        lucno(f.child(0.,0.,0.,90.*strana),0.,.1,.8,.62,'Tamni luk',-w*.5-.07,10,'Kamen',.09)
    katovi = ((1.42,2.78,w,2,2,True,.27),(2.92,4.24,w-.04,2,2,True,.26),(4.38,5.62,w-.08,2,2,False,.25),(5.76,6.92,w-.12,2,3,False,.24))
    for i,(z0,z1,q,polja,lukova,dvostruki,ugao) in enumerate(katovi):
        kat_zvonika(f,q,z0,z1,polja,lukova,ugao=ugao,dvostruki=dvostruki)
        f.box(0.,0.,z1+.045,q-.02,q-.02,.09,'Zvonik')
        vijenac(f,q,q,z1+.14,.14,.09 if i < 3 else .13)
        n = 11
        for strana in range(4):                                                          # small brackets under each cornice
            g = f.child(0.,0.,0.,90.*strana)
            for k in range(n):
                g.box((q-.1)*(k/(n-1.)-.5),-q*.5-.028,z1-.035,.05,.05,.07,'Kamen')
        f.light('Zvonik • kat',(0.,0.,z0+.55),7.,.16,'ffc987')
    # The narrower storey stands free behind a parapet.
    z, v = 7.06, 1.42
    for strana in range(4):
        g = f.child(0.,0.,0.,90.*strana)
        g.box(0.,-.86,z+.1,1.8,.07,.2,'Zvonik')
        g.box(0.,-.86,z+.215,1.84,.1,.03,'Kamen')
        g.box(.86,-.86,z+.17,.15,.15,.34,'Zvonik')
        g.shape([(.86+i*.085,-.86+j*.085,z+.34) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(.86,-.86,z+.56)],[(k,(k+1)%4,4) for k in range(4)],'Kamen')
    f.box(0.,0.,z+.09,v+.06,v+.06,.22,'Zvonik')
    kat_zvonika(f,v,z+.2,z+1.32,1,3,prsa=.13,ugao=.2)
    f.box(0.,0.,z+1.36,v-.02,v-.02,.08,'Zvonik')
    vijenac(f,v,v,z+1.46,.15,.11)
    f.light('Zvonik • vrh',(0.,0.,z+.75),5.,.14,'ffc987')
    # The pyramid, with a ledge near its foot, the gilded ball and the cross.
    z += 1.47
    def kruna(rows, mat):
        f.shape([(i*e,j*e,q) for q,e in rows for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
                [(4*k+i,4*k+(i+1)%4,4*k+4+(i+1)%4,4*k+4+i) for k in range(len(rows)-1) for i in range(4)],mat)
    kruna([(z,.7),(z+.13,.68),(z+1.62,.045)],'Kosina')
    for i in (-1,1):
        for j in (-1,1):
            f.tube((i*.69,j*.69,z+.13),(i*.045,j*.045,z+1.62),.026,'Kamen',.014,n=5)
    f.lump(0.,0.,z+1.68,.075,.075,.08,'Mjed',n=8,bands=4)
    f.tube((0.,0.,z+1.74),(0.,0.,z+2.12),.015,'Željezo',n=4)
    f.box(0.,0.,z+1.97,.2,.02,.024,'Željezo')
    for a,b,watt in ((-2.6,-3.4,60.),(2.2,-3.6,46.)):
        f.light('Zvonik • reflektor',(a,b,3.2),watt,.4,'ffc98e',(0.,0.,6.4))


def katedrala(rng):
    """Diocletian's mausoleum: an eight-sided stone body among the columns that once surrounded it, under a tiled pyramid. The choir lies behind."""
    x, d, giro = zvonik_u
    f = Frame('Katedrala',x,d,tlo(x+3.,d),otklon+2.)
    c, e = 3.15, .55
    tokar(f,[(-.5,2.5),(.42,2.5),(.45,2.42)],'Bunja',8,x=c,d=e)
    for i in range(24):                                                              # the ring of columns and its entablature
        a = 2*pi*(i+.5)/24
        stup(f,c+2.18*cos(a),e+2.18*sin(a),.45,1.95,.075,'Bijeli kamen',6)
    tokar(f,[(1.95,2.12),(1.95,2.34),(2.06,2.34),(2.1,2.42),(2.18,2.42),(2.18,2.12)],'Kamen',8,x=c,d=e,kapa=False)
    tokar(f,[(2.16,2.36),(2.5,1.72)],kupe[1],8,x=c,d=e,kapa=False)
    r = 1.78
    tokar(f,[(.4,r),(3.62,r)],'Kuća od kamena',8,x=c,d=e,kapa=False)
    tokar(f,[(3.02,r+.002),(3.05,r+.05),(3.1,r+.05),(3.13,r+.002)],'Kamen',8,x=c,d=e,kapa=False)
    tokar(f,[(3.54,r+.002),(3.6,r+.07),(3.66,r+.14),(3.72,r+.14)],'Kamen',8,x=c,d=e)
    for i in range(8):
        g = f.child(c,e,0.,45.*i)
        lucno(g,0.,2.62,.24,.2,'Tamni luk',-r*cos(pi/8),6,'Kamen',.05)
    z, R = 3.72, r+.17
    tokar(f,[(z,R),(z+.05,R+.02),(z+1.28,.12)],kupe[0],8,x=c,d=e,kapa=False)
    for i in range(8):
        a = pi/8+pi*i/4
        f.tube((c+R*cos(a),e+R*sin(a),z+.05),(c+.12*cos(a),e+.12*sin(a),z+1.28),.03,kupe[2],n=5)
    tokar(f,[(z+1.24,.16),(z+1.34,.13),(z+1.42,.18),(z+1.5,.05)],'Kamen',8,x=c,d=e)
    f.tube((c,e,z+1.48),(c,e,z+1.82),.013,'Željezo',n=4)
    f.box(c,e,z+1.7,.15,.016,.02,'Željezo')
    g = f.child(c+2.95,e-.4)
    h = cetverovodni(g,2.3,1.9,2.55,.42,kupe[1])
    g.box(0.,.95,.9,2.3,1.9,3.3,'Kuća od kamena')
    vijenac(g,2.3,1.9,2.55,.1,.06,'Kamen',0.,.95)
    for s in (-.7,0.,.7):
        lucno(g,s,1.35,.26,.5,stakla[3],0.,8,'Kamen',.06)
    ispred.append((x+4.8,x+7.4,d+1.,h+tlo(x,d)))
    f.light('Katedrala',(c-.4,-3.1,1.9),26.,.35,'ffc78a',(c,e,3.))


def vestibul(rng):
    """The Vestibule behind the middle of the sea front: a round hall of stone and brick. Its dome is lost, plants grow on the rim."""
    x, d = -1.75, 5.7
    f = Frame('Vestibul',x,d,tlo(x,d),otklon)
    r, n = 1.12, 20
    krug_ = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    vrh = [2.84+.07*sin(.94*i)+.035*sin(2.2*i+1.) for i in range(n)]
    for z0,z1,m in ((-.6,1.5,'Kuća od kamena'),(1.5,1.72,'Opeka'),(1.72,2.2,'Kuća od kamena'),(2.2,2.4,'Opeka'),(2.4,None,'Kuća od kamena')):
        for i in range(n):
            j = (i+1)%n
            (a,b),(p,q) = krug_[i], krug_[j]
            za, zb = (z1,z1) if z1 else (vrh[i],vrh[j])
            f.face([(r*a,r*b,z0),(r*p,r*q,z0),(r*p,r*q,zb),(r*a,r*b,za)],m)
            if z0 > 1.6:
                f.face([(.8*p,.8*q,z0),(.8*a,.8*b,z0),(.8*a,.8*b,za),(.8*p,.8*q,zb)],'Opeka')
            if not z1:
                f.face([(r*a,r*b,za),(r*p,r*q,zb),(.8*p,.8*q,zb),(.8*a,.8*b,za)],'Sivi kamen')
    f.face([(.8*a,.8*b,1.74) for a,b in krug_],'Sjena')
    g = f.child(name='Olive leaves • vestibul')
    for i in (2,7,11,15,18):
        a, b = krug_[i]
        g.spray(.97*a*r,.97*b*r,vrh[i]+.04,.13,.13,.09,'Maslina %d'%rng.randint(1,3),rng,n=5)
    f.light('Vestibul',(0.,0.,2.1),7.,.2,'ffb976')
    ispred.append((x-r,x+r,d,2.9+tlo(x,d)))


def gospa(rng):
    """Our Lady of the Belfry over the Iron Gate: a small tower of the 11th century with pairs of arches, beside it the town clock."""
    x, d = -7.55, 12.8
    f = Frame('Gospa od Zvonika',x,d,tlo(x,d),otklon+5.)
    w = .86
    f.box(0.,0.,1.3,w,w,3.7,'Kuća od kamena')
    for z0,z1,q in ((3.15,3.95,w),(4.05,4.75,w-.05)):
        vijenac(f,q,q,z0+.02,.07,.04)
        kat_zvonika(f,q,z0,z1,1,2,prsa=.1,stup_=.03,ugao=.16)
        f.box(0.,0.,z1+.04,q-.02,q-.02,.08,'Zvonik')
    vijenac(f,w-.05,w-.05,4.86,.09,.06)
    e = w*.5+.03
    f.shape([(-e,-e,4.87),(e,-e,4.87),(e,e,4.87),(-e,e,4.87),(0.,0.,5.42)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],kupe[1])
    f.tube((0.,0.,5.4),(0.,0.,5.62),.012,'Željezo',n=4)
    g = f.child(1.15,-.2)                                                            # the clock with its 24 hours
    g.box(0.,.35,1.4,.82,.7,3.9,'Kuća od kamena')
    vijenac(g,.82,.7,3.36,.08,.05,'Kamen',0.,.35)
    ploha(g,0.,-.012,2.72,.68,.68,'Kamen')
    krug(g,0.,2.72,.29,-.02,'Modra',18)
    for k in range(12):
        a = 2*pi*k/12
        krug(g,.235*sin(a),2.72+.235*cos(a),.018,-.028,'Mjed',5)
    g.beam((0.,-.03,2.72),(.1,-.03,2.88),.022,.008,'Mjed')
    f.child(1.15,-.2).face([(.41*cos(pi*i/10),.05,3.36+.34*sin(pi*i/10)) for i in range(11)],'Kamen')
    f.light('Gospa',(-.5,-1.7,3.1),26.,.25,'ffc98e',(0.,0.,4.3))
    f.light('Gospa',(0.,0.,3.55),2.4,.1,'ffc987')
    ispred.append((x-.5,x+1.7,d,5.+tlo(x,d)))


# --- The flag -------------------------------------------------------------------------------------------------------------------

def zastava(name, f, x, d, z, w, smjer):
    """The flag of Croatia at a point of a frame: red, white and blue with the chequered shield in the middle."""
    n, m, b, tocke, polja = 22, 12, city_parts(), [], {}
    for i in range(n+1):
        for j in range(m+1):
            u, v = i/n, j/m
            nabor = sin(8.6*u+.7*v)+.25*sin(15.7*u-1.4*v)
            tocke.append((w*(.945+.022*nabor)*u,.13*w*u*nabor,-w*(.6*v+u*(.1+.07*nabor))))
    for i in range(n):
        for j in range(m):
            boja = ('d22f2f','f4f4f0','2a4b9b')[j//4]
            if 9 <= i < 14 and 3 <= j < 8+(10 <= i < 13):
                boja = ('d22f2f','f4f4f0')[(i+j)%2]
            t = i*(m+1)+j
            polja.setdefault(boja,[]).append((t,t+1,t+m+2,t+m+1))
    for boja,lica in polja.items():
        rabi = sorted({v for q in lica for v in q})
        novo = {v: i for i,v in enumerate(rabi)}
        b.add([tocke[v] for v in rabi],[tuple(novo[v] for v in q) for q in lica],boja)
    p = f.p(x,d,z)
    b.draw(name,p.x*C-p.y*S,p.x*S+p.y*C,p.z,radians(smjer))['breeze'] = 1.


# --- People, tables, canopies -------------------------------------------------------------------------------------------------

koze = ('Koža','Koža','Svijetla koža','Svijetla koža','Tamna koža')
odjeca = ('Bijela','Bijela','Platno','Modra','Plava','Crvena','Žuta','Tirkizna','Ružičasta','Narančasta','Tamnomodra','Zelena','Ljubičasta')


def glava(f, rng, x, d, z, h, koza):
    f.lump(x,d,z,.065*h,.07*h,.085*h,koza,n=6,bands=2)
    if rng.random() < .17:
        tokar(f,[(z+.05*h,.145*h),(z+.065*h,.145*h),(z+.07*h,.075*h),(z+.13*h,.06*h)],'Sirovo platno',7,x=x,d=d)
    else:
        f.tube((x,d+.012*h,z+.02*h),(x,d+.012*h,z+.1*h),.077*h,rng.choice(('Kosa','Kosa','Kosa','Plava kosa','Crna','Siva')),.045*h,n=6)


def osoba(f, rng, h=.34):
    """Someone on a stroll, in trousers, shorts or a summer dress."""
    h *= rng.uniform(.88,1.08)
    koza, gore = rng.choice(koze), rng.choice(odjeca)
    korak, haljina, kratko = rng.uniform(.03,.11)*h, rng.random() < .32, rng.random() < .5
    noge = koza if haljina or kratko else rng.choice(('Tamnomodra','Sirovo platno','Svijetlosiva','Bijela'))
    for s in (-1,1):
        f.tube((s*.05*h,s*korak,0.),(s*.045*h,0.,.46*h),.036*h,noge,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*korak,.46*h),.028*h,koza,n=3)
    if haljina:
        f.tube((0.,0.,.27*h),(0.,0.,.56*h),.15*h,gore,.085*h,n=6)
    elif kratko:
        f.tube((0.,0.,.32*h),(0.,0.,.52*h),.115*h,rng.choice(odjeca),.1*h,n=6)
    f.tube((0.,0.,.5*h),(0.,0.,.8*h),.09*h,gore,.118*h,n=6)
    glava(f,rng,0.,0.,.9*h,h,koza)


def skupina(f, x, d, z, n, rng, h=.34):
    """A couple or a small group around a point of a frame."""
    a = rng.uniform(0.,2*pi)
    for k in range(n):
        r = (k-(n-1)*.5)*.18
        osoba(f.child(x+r*cos(a)+rng.uniform(-.03,.03),d+r*sin(a)+rng.uniform(-.03,.03),z,rng.uniform(0.,360.)),rng,h)


def sjedi(f, rng, h=.34, z=.1, gore=None, ruke=0.):
    """Someone on a seat whose top is at z, looking towards negative depth. ruke stretches the arms forward."""
    koza, gore = rng.choice(koze), gore or rng.choice(odjeca)
    f.tube((0.,.02*h,z),(0.,.04*h,z+.36*h),.1*h,gore,.118*h,n=6)
    for s in (-1,1):
        f.tube((s*.055*h,.0,z+.05*h),(s*.07*h,-.24*h,z+.05*h),.055*h,rng.choice((koza,'Tamnomodra','Sirovo platno')),.045*h,n=4)
        f.tube((s*.07*h,-.24*h,z+.05*h),(s*.07*h,-.24*h,max(.0,z-.2*h)),.042*h,koza,n=3)
        f.tube((s*.115*h,.03*h,z+.32*h),(s*.1*h,(-.12-ruke)*h,z+.16*h+.1*ruke*h),.028*h,koza,n=3)
    glava(f,rng,0.,.03*h,z+.46*h,h,koza)


def stol(f, rng, stolice=3):
    """A café table. About half of the chairs are taken."""
    tokar(f,[(-.01,.014),(.155,.014),(.156,.1),(.172,.1)],'Bijela',8)
    ton, a = rng.choice(('Tamnomodra','Drvo','Bijela','Tirkizna')), rng.uniform(0.,360.)
    for i in range(stolice):
        g = f.child(0.,0.,0.,a+360.*i/stolice)
        g.box(0.,-.2,.045,.075,.075,.09,ton)
        g.box(0.,-.244,.15,.085,.012,.13,ton)
        if rng.random() < .55:
            sjedi(g.child(0.,-.19,0.,180.),rng,.32,.09)


def tenda(f, w, l, h, mat='Platno', uspon=.3):
    """A white canopy of the Riva: cloth drawn tight over four slender posts, higher at the back."""
    n, m = 6, 3
    def at(i, j):
        u, v = i/n, j/m
        return (u-.5)*w,(v-.5)*l,h+uspon*v-.05*sin(pi*u)*(1.-.5*v)-.022*sin(pi*v)
    for i in range(n):
        for j in range(m):
            f.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],mat)
        a, b = at(i,0), at(i+1,0)
        f.face([(a[0],a[1]-.004,a[2]-.065),(b[0],b[1]-.004,b[2]-.065),b,a],mat)
    for s,i in ((-1,0),(1,n)):
        for j in range(m):
            a, b = at(i,j), at(i,j+1)
            f.face([(a[0],a[1],a[2]-.05),(b[0],b[1],b[2]-.05),b,a][::s],mat)
        for j,z in ((-1,h),(1,h+uspon)):
            f.tube((s*(w*.5-.02),j*(l*.5-.02),0.),(s*(w*.5-.02),j*(l*.5-.02),z-.01),.013,'Bijela',n=4)


def suncobran(f, r, h, mat, rng):
    """A market umbrella."""
    f.tube((0.,0.,0.),(0.,0.,h+.1),.012,'Bijela',n=4)
    a = rng.uniform(0.,1.)
    tokar(f,[(h-.05,r),(h,r),(h+.17,.02)],mat,8,a,kapa=False)


def svjetiljka(f, h, dva=False):
    """A tall white lamp of the promenade with one or two flat heads."""
    f.box(0.,0.,.03,.09,.09,.06,'Kamen')
    f.tube((0.,0.,.05),(0.,0.,h),.02,'Bijela',.013,n=5)
    for s in ((-1,1) if dva else (1,)):
        f.tube((0.,0.,h-.01),(0.,-s*.2,h+.03),.01,'Bijela',n=4)
        f.box(0.,-s*.24,h+.025,.075,.17,.028,'Kugla')
        f.box(0.,-s*.24,h+.044,.085,.18,.012,'Bijela')


def klupa(f, w=.5):
    f.box(0.,0.,.045,w*.8,.1,.09,'Kamen')
    f.box(0.,0.,.1,w,.15,.022,'Drvo')
    f.box(0.,.075,.18,w,.018,.09,'Drvo')
    for s in (-1,1):
        f.box(s*w*.36,.08,.14,.02,.02,.1,'Željezo')


def gredica(f, w, l, rng):
    """A low stone bed full of lavender."""
    f.box(0.,0.,.05,w,l,.1,'Bijeli kamen')
    g = f.child(name='Terrace flowers • lavanda')
    n = max(3,round(w/.17))
    for i in range(n):
        for j in (-1,1):
            x, d, r = w*((i+.5)/n-.5), j*l*.22, rng.uniform(.085,.115)
            g.lump(x,d,.13,r,r,.075,'Lavanda %d'%rng.choice((5,6)),rng,n=6,bands=2)
            for _ in range(3):
                a, b = x+rng.uniform(-.07,.07), d+rng.uniform(-.06,.06)
                g.lump(a,b,.2+rng.uniform(-.015,.02),.034,.034,.05,'Lavanda %d'%rng.randint(1,4),rng,n=5,bands=2)


# --- The town inside the palace and on both sides of it ----------------------------------------------------------------------------

# Kept free by the rows of houses: Vestibule, bell tower, cathedral, Our Lady, the Venetian tower.
slobodno = ((-3.05,-.45,4.2,7.1), (-1.05,1.6,9.6,12.5), (.7,7.9,8.9,14.4), (-8.4,-5.7,12.,13.9), (-15.9,-13.5,1.5,5.2))


def red(rng, t, s0, s1, katovi, vrtovi=.08):
    """A row of old houses with its fronts about t metres inland, here and there a garden with a tree. The rows farther back run level with the picture."""
    s, k = s0, max(0.,1.-(t-4.3)/8.3)
    while s < s1-.55:
        w, l = min(rng.uniform(.95,1.7),s1-s), rng.uniform(1.4,1.72)
        x, d = s+w*.5-t*.07, t+rng.uniform(-.1,.1)+.07*k*(s+w*.5)
        if any(a < x+w*.5 and x-w*.5 < b and c < d+l and d < e for a,b,c,e in slobodno):
            s += .22
            continue
        z = tlo(x,d)
        if rng.random() < vrtovi:
            g = Frame('Grad • vrtovi',x,d+.7,z)
            r = rng.random()
            if r < .45:
                for q in (-.22,.2):
                    cempres(g.child(q,q*.8),rng.uniform(2.5,3.3),rng)
            elif r < .75:
                bor(g,rng.uniform(2.5,2.9),rng)
            else:
                palma(g,rng.uniform(2.3,2.7),rng,False)
            s += .8
            continue
        n = rng.choice(katovi)
        if -1.3 < x < 8. and d < 9.:
            n = min(n,3+(x > 1.8 and rng.random() < .3))
        f = Frame('Grad • red %.0f'%t,x,d,z,otklon*k+rng.uniform(-3.,3.))
        vrh = kuca(f,w-.02,l,n,rng,vidi=min(vidi_se(x+q*w,d) for q in (-.4,0.,.4))-z)
        ispred.append((x-w*.5,x+w*.5,d+l*.5,z+vrh))
        s += w+rng.choice((0.,0.,0.,0.,.3))


def zapadne_kuce(rng):
    """Between the palace and the Prokurative: the octagonal Venetian tower on its square and a large house on the Riva."""
    f = riva('Riva • zapadne kuće')
    for a,b,n,zid,krov in ((-17.3,-15.6,5,'Žbuka krem','cetiri'),):
        g = f.child((a+b)*.5,1.75)
        vrh = kuca(g,b-a-.03,1.8,n,rng,krov=krov,zid=zid,vidi=.62)
        izlog(g,b-a-.03,rng)
        stoji(a,b,2.6,vrh)
    x, d = mjesto(-14.45,3.7)
    f = Frame('Mletačka kula',x,d,tlo(x,d),otklon)
    r, q = .84, .84*cos(pi/8)
    tokar(f,[(-1.,r+.1),(.5,r+.06),(.52,r),(3.12,r-.03)],'Kuća od kamena',8,kapa=False)
    tokar(f,[(1.74,r-.01),(1.77,r+.03),(1.83,r+.03),(1.86,r-.01)],'Kamen',8,kapa=False)
    for i in range(8):
        g = f.child(0.,0.,0.,45.*i)
        for j in (-.27,-.09,.09,.27):
            g.box(j,-q-.03,3.06,.06,.17,.13,'Kamen')
        g.box(0.,-q-.075,3.3,.74,.1,.36,'Kuća od kamena')
        for j in (-.25,0.,.25):
            g.box(j,-q-.075,3.56,.14,.1,.16,'Kuća od kamena')
        lucno(g,0.,2.05,.15,.24,'Tamni luk',-q+.008,6,'Kamen',.04)
    pod(f,0.,0.,3.2,1.3,1.3,'Terasa')
    ispred.append((x-.9,x+.9,d,3.6+tlo(x,d)))
    f.light('Mletačka kula',(.3,-2.1,.35),14.,.3,'ffc98e',(0.,0.,2.2))
    palma(f.child(-1.2,-.7,-.1),2.2,rng)
    platana(f.child(1.2,.1,-.1),1.9,.62,rng)


def prokurative(rng):
    """The Prokurative: three red wings with white arcades round a square that opens to the sea."""
    os_ = -20.05
    f = riva('Prokurative').child(os_,2.45)
    crv, bij = 'Prokurative', 'Bijeli kamen'
    def krilo(g, w, l, n, z):
        g.box(0.,l*.5,1.6,w,l,1.42,crv)                                          # the floors above the arcade
        g.box(0.,l*.5+.2,.3,w,l-.4,1.3,crv)
        ploha(g,0.,.392,.42,w-.12,.84,'Tamni luk')
        for i in range(n):
            a = w*((i+.5)/n-.5)
            ploha(g,a,.385,.34,w/n-.16,.52,'Izlog')
        r = lukovi(g,-w*.5,w*.5,.5,.9,n,-.02,.12,bij,.1,8)
        for i in range(n+1):
            a = min(w*.5-.05,max(-w*.5+.05,-w*.5-.05+i*(2*r+.1)))
            stup(g,a,.05,z,.5,.045,bij,6)
        for h,v in ((.93,.05),(1.62,.04),(2.3,.1)):
            g.box(0.,-.01-v*.5,h,w+.02,v+.03,.05,bij)
        for i in range(n):
            a = w*((i+.5)/n-.5)
            lucno(g,a,1.05,.17,.3,stakla[rng.choice((1,2,2,3,4))],0.,8,bij,.055)
            ploha(g,a,-.009,1.94,.26,.42,bij)
            ploha(g,a,-.016,1.94,.17,.33,stakla[rng.choice((0,1,2,3,4))])
        for i in range(n+1):                                                        # flat pilasters
            a = min(w*.5-.03,max(-w*.5+.03,w*(i/n-.5)))
            g.box(a,-.012,1.6,.05,.03,1.32,bij)
    for s in (-1,1):
        g = f.child(s*2.12,0.)
        krilo(g,1.05,4.9,2,0.)
        cetverovodni(g,1.05,4.9,2.34,.3,kupe[0])
    g = f.child(0.,4.55,0.)
    krilo(g,3.2,1.1,7,.0)
    dvovodni(g,3.2,1.1,2.34,.3,kupe[0],crv)
    g.box(0.,-.02,2.52,1.1,.14,.32,crv)
    g.face([(-.62,-.1,2.68),(.62,-.1,2.68),(0.,-.1,2.98)],bij)
    g.face([(-.62,-.1,2.68),(0.,-.1,2.98),(0.,.1,2.98),(-.62,.1,2.68)],bij)
    g.face([(0.,-.1,2.98),(.62,-.1,2.68),(.62,.1,2.68),(0.,.1,2.98)],bij)
    krug(g,0.,2.76,.09,-.105,'Modra',10)
    for i in range(5):
        skupina(f,rng.uniform(-1.3,1.3),rng.uniform(.4,3.8),0.,rng.choice((1,2,2,3)),rng)
    for a,b in ((-1.,2.6),(-.2,3.2),(.75,2.5),(.2,1.7)):
        stol(f.child(a,b),rng)
    f.light('Prokurative',(0.,3.4,1.2),9.,.2,'ffc588')
    f.light('Prokurative',(0.,.2,1.1),8.,.2,'ffc588')
    for a,b in ((-2.65,-1.58),(1.58,2.65)):
        stoji(os_+a,os_+b,4.5,2.6)
    stoji(os_-1.6,os_+1.6,7.6,2.9)


def pazar(rng):
    """The market outside the east wall of the palace, under umbrellas and plane trees."""
    f = riva('Pazar')
    boje = ('Bijela','Crvena','Zelena','Žuta','Bijela','Modra','Narančasta','Bijela')
    roba = ('Crvena','Narančasta','Žuta','Zelena','Ljubičasta','Platana 5','Crvena','Ružičasta')
    k = 0
    for j,t in enumerate((1.35,2.35,3.4,4.5)):
        for i in range(4):
            s = 9.55+.98*i+.3*(j%2)+rng.uniform(-.1,.1)
            x, d = mjesto(s,t)
            g = Frame('Pazar',x,d,tlo(x,d),otklon+rng.uniform(-9.,9.))
            g.box(0.,0.,.1,.62,.3,.2,'Drvo')
            for q in range(4):
                a = -.22+.148*q
                g.box(a,0.,.215,.13,.27,.05,'Daske')
                h = g.child(a,0.,.24,name='Terrace flowers • tržnica' if q%2 else None)
                for _ in range(4):
                    h.lump(rng.uniform(-.035,.035),rng.uniform(-.09,.09),.01,.035,.035,.03,rng.choice(roba) if not q%2 else 'Cvijet %d'%rng.randint(0,3),rng,n=5,bands=2)
            suncobran(g.child(rng.uniform(-.08,.08),.12),.5,.6,boje[k%8],rng)
            osoba(g.child(rng.uniform(-.2,.2),.27,0.,rng.uniform(-30.,30.)),rng)
            if rng.random() < .7:
                skupina(g,rng.uniform(-.2,.2),-.36,0.,rng.choice((1,1,2)),rng)
            k += 1
    for s,t,h in ((9.65,5.5,2.2),(11.,5.75,2.35),(12.3,5.4,2.1),(13.35,1.9,1.9)):
        x, d = mjesto(s,t)
        platana(Frame('Pazar',x,d,tlo(x,d)),h,.78,rng)
    x, d = mjesto(11.,2.9)
    f = Frame('Pazar',x,d,tlo(x,d))
    f.light('Pazar',(-.6,0.,.9),7.,.2,'ffc588')


def dominik(rng):
    """St Dominic by the Silver Gate: a plain stone front with a rose window and a small belfry."""
    x, d = mjesto(14.15,4.2)
    f = Frame('Sv. Dominik',x,d,tlo(x,d),otklon-3.)
    w, l, h = 1.95, 4.2, 2.15
    f.box(0.,l*.5,h*.5-.4,w,l,h+.8,'Kuća od kamena')
    zabatni(f,w,l,h,.62,kupe[0],'Kuća od kamena')
    for s in (-1,1):
        f.box(s*(w*.5-.07),-.025,h*.5,.14,.06,h,'Kamen')
        lucno(f,s*.58,.95,.2,.55,stakla[3],0.,8,'Kamen',.05)
    f.box(0.,-.02,.06,w+.06,.09,.4,'Kamen')
    krug(f,0.,1.72,.28,-.012,'Kamen',18)                                              # the rose: nine round lights in a stone disc
    krug(f,0.,1.72,.075,-.02,stakla[4],10)
    for i in range(8):
        a = pi*(i+.5)/4
        krug(f,.17*cos(a),1.72+.17*sin(a),.05,-.02,stakla[(4,2,5,4)[i%4]],8)
    lucno(f,0.,.0,.4,.62,'Vrata',0.,8,'Kamen',.09)
    f.face([(-.36,-.09,1.12),(.36,-.09,1.12),(0.,-.09,1.36)],'Kamen')
    g = f.child(w*.5+.36,.55)
    g.box(0.,.31,1.3,.62,.62,4.2,'Kuća od kamena')
    g = g.child(0.,.31)
    vijenac(g,.62,.62,3.42,.08,.05)
    kat_zvonika(g,.62,3.42,4.12,1,1,prsa=.1,ugao=.14)
    vijenac(g,.62,.62,4.24,.1,.06)
    e = .35
    g.shape([(-e,-e,4.25),(e,-e,4.25),(e,e,4.25),(-e,e,4.25),(0.,0.,4.8)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],kupe[1])
    f.light('Sv. Dominik',(-.2,-1.9,.5),13.,.3,'ffc98e',(0.,0.,1.7))
    ispred.append((x-1.,x+1.7,d+1.,2.7+tlo(x,d)))


def kapetanija(rng):
    """The harbour office at the east end of the Riva, with a clock turret and the flag, and the houses behind the ferry quay."""
    f = riva('Lučka kapetanija').child(17.35,1.15)
    w, l, h = 2.7, 1.7, 1.72
    f.box(0.,l*.5,h*.5,w,l,h,'Žbuka krem')
    f.box(0.,l*.5-.02,.09,w+.05,l+.05,.18,'Kamen')
    for z,v in ((.62,.05),(1.16,.03),(1.7,.09)):
        f.box(0.,-v*.5+.01,z,w+.04,v+.03,.045,'Bijeli kamen')
    for i in range(7):
        a = w*((i+.5)/7-.5)
        if i in (2,3,4):
            lucno(f,a,.02,.24,.36,'Izlog' if i != 3 else 'Vrata',0.,8,'Bijeli kamen',.05)
        else:
            prozor(f,a,.2,.18,.28,rng,okvir='Bijeli kamen',stanje='bez')
        prozor(f,a,.74,.18,.3,rng,okvir='Bijeli kamen',boja='Tamne škure')
        prozor(f,a,1.24,.18,.28,rng,okvir='Bijeli kamen',boja='Tamne škure')
    cetverovodni(f,w,l,h,.4,kupe[0])
    g = f.child(0.,.42)
    g.box(0.,0.,1.95,.62,.62,.9,'Žbuka krem')
    vijenac(g,.62,.62,2.42,.08,.06,'Bijeli kamen')
    krug(g,0.,2.08,.2,-.318,'Bijeli kamen',14)
    krug(g,0.,2.08,.17,-.325,'Bijela',14)
    g.beam((0.,-.33,2.08),(0.,-.33,2.2),.014,.004,'Crna')
    g.beam((0.,-.33,2.08),(.08,-.33,2.06),.014,.004,'Crna')
    e = .36
    g.shape([(-e,-e,2.43),(e,-e,2.43),(e,e,2.43),(-e,e,2.43),(0.,0.,2.72)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],kupe[0])
    g.tube((0.,0.,2.7),(0.,0.,3.7),.016,'Bijela',.01,n=5)
    zastava('Zastava • kapetanija',g,.02,0.,3.66,.85,8.)
    f.light('Kapetanija',(0.,-.7,.75),6.,.15,'ffc588')
    stoji(16.,18.7,2.,2.05)
    f = riva('Istočna obala • kuće')
    s = 19.3
    for w,n,zid,krov in ((1.75,4,'Žbuka krem','cetiri'),(1.5,5,'Žbuka ružičasta','dvo'),(1.9,4,'Kuća od kamena','cetiri'),(1.6,5,'Žbuka oker','dvo')):
        g = f.child(s+w*.5,2.1)
        vrh = kuca(g,w-.03,1.8,n,rng,krov=krov,zid=zid,vidi=.0)
        izlog(g,w-.03,rng)
        stoji(s,s+w,2.95,vrh)
        s += w


def stari_grad(rng):
    """The roofs of the old town, row behind row up to the city of the kit."""
    red(rng,4.35,-12.7,8.5,(4,4,5))
    red(rng,6.35,-12.7,8.6,(4,4,5))
    for t,a,b in ((4.4,-17.2,-15.9),(6.35,-17.2,-13.1),(4.4,-27.,-22.9),(6.35,-27.,-22.9),(6.6,9.,12.9),(4.5,16.2,27.),(6.5,16.2,27.)):
        red(rng,t,a,b,(3,4,4,5),.12)
    for t in (8.45,10.5,12.55):
        red(rng,t,-27.,27.5,(4,4,5,5) if t > 9. else (4,4,4,5),.1)


def tlo_grada():
    """The paving of the Riva and the ground of the town. Everything on the water front lies at one height."""
    kut = 17.5
    g = riva('Riva • tlo').child(name='Open forum')
    g.face([(-34.,rub+.3,0.),(kut-.1,rub+.3,0.),(kut-.1,procelje+.42,0.),(-34.,procelje+.42,0.)],'Ploče')
    g = riva('Luka • tlo').child(name='Road bed')
    g.face([(kut-.1,rub+.3,0.),(kut+12.4,rub-17.9,0.),(48.,rub-17.9,0.),(48.,procelje+.42,0.),(kut-.1,procelje+.42,0.)],'Asfalt')
    n, m = 72, 18
    def at(i, j):
        s = -36.+i
        d1 = 14.5
        x0, d0 = mjesto(s,procelje+.4)
        d = d0+(d1-d0)*j/m
        return (x0,d,tlo(x0,d)-(.03 if j == m else .004)-.02*(j == 0))
    f = Frame('Tlo').child(name='Bank')
    for i in range(n):
        for j in range(m):
            f.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],'Pločnik')
    # Edge of the quay: a wall of large blocks, dark and wet at the foot, under a white coping.
    f = riva('Riva • obala')
    f.box((kut-34.)*.5,rub+.25,-.55,kut+34.,.5,1.04,'Obala')
    f.box((kut-34.)*.5,rub+.2,-.62,kut+34.,.42,.3,'Mokra obala')
    f.box((kut-34.)*.5,rub+.15,-.0,kut+34.06,.36,.07,'Bijeli kamen')
    g = f.child(kut,rub,0.,-55.7)
    g.box(12.,.25,-.55,24.,.5,1.04,'Obala')
    g.box(12.,.2,-.62,24.,.42,.3,'Mokra obala')
    g.box(12.,.15,.0,24.,.36,.07,'Bijeli kamen')
    for i in range(19):
        s = -22.+2.1*i
        f.tube((s,rub+.13,.03),(s,rub+.13,.13),.045,'Crna',.055,n=7)
    for i in range(6):
        g.tube((1.+1.3*i,.14,.03),(1.+1.3*i,.14,.14),.05,'Žuta',.06,n=7)


def promenada(rng):
    """The Riva: canopies of the cafés below the wall, a row of date palms before them, beds of lavender, lamps, benches and people on their evening stroll."""
    f, p = riva('Riva • namještaj'), riva('Riva • palme')
    for i in range(25):
        s = -22.7+1.62*i
        if s < 15.8:
            palma(p.child(s+rng.uniform(-.1,.1),-1.12+rng.uniform(-.06,.06),0.,rng.uniform(0.,360.)),rng.uniform(1.98,2.48),rng)
            tokar(f,[(0.,.17),(.03,.17),(.035,.12)],'Bijeli kamen',8,x=s,d=-1.12)
    for i in range(24):                                                                    # a second row where no canopies stand behind it
        s = -21.9+1.62*i
        if s < -13.4 or s > 8.4 or i == 12:
            if s < 16.2:
                palma(p.child(s+rng.uniform(-.08,.08),-3.3,0.,rng.uniform(0.,360.)),rng.uniform(1.45,1.85),rng)
        if s < 15.:
            gredica(f.child(s+.81,-3.3),1.05,.4,rng)
    vrata = -1.95
    for a,b in ((-17.2,-15.7),(-12.95,8.6)):
        n = round((b-a)/1.24)
        for i in range(n):
            s = a+(b-a)*(i+.5)/n
            if abs(s-vrata) < .6:
                continue
            g = f.child(s,.24,0.,0.,'Riva • tende')
            tenda(g,(b-a)/n-.07,1.36,rng.uniform(.5,.54))
            for q,v in ((-.28,-.25),(.28,-.3),(.02,.3)):
                stol(f.child(s+q+rng.uniform(-.05,.05),.24+v+rng.uniform(-.06,.06)),rng)
            if i%2 == 0:
                f.light('Riva • terase',(s,.1,.42),2.6,.12,'ffc27c')
    for i in range(13):
        s = -21.1+3.05*i
        if s < 16.8:
            svjetiljka(f.child(s,-4.05),1.25,True)
            f.light('Riva • svjetiljke',(s,-4.05,1.12),9.,.12,'ffcf98')
            klupa(f.child(s+1.5,-2.65),.6)
            if rng.random() < .8:
                sjedi(f.child(s+1.5+rng.uniform(-.15,.15),-2.65),rng,.34,.11)
    for _ in range(62):
        s, t = rng.uniform(-22.,17.), rng.choice((-1.6,-1.85,-2.1,-2.4,-3.95,-4.2))+rng.uniform(-.12,.12)
        skupina(f,s,t,0.,rng.choice((1,2,2,2,3)),rng)
    # A newspaper kiosk, an ice cream cart, a cyclist or two.
    for s in (-14.2,9.3):
        g = f.child(s,.35)
        tokar(g,[(0.,.34),(.62,.34)],'Tamnozelena',6)
        tokar(g,[(.62,.46),(.68,.46),(.92,.06),(.98,.04)],'Zelena',6)
        for i in range(6):
            q = g.child(0.,0.,0.,60.*i)
            ploha(q,0.,-.34*cos(pi/6)-.006,.4,.24,.3,'Izlog')
    g = f.child(3.6,-1.75,0.,20.)
    g.box(0.,0.,.17,.42,.22,.2,'Bijela')
    g.box(0.,0.,.285,.46,.26,.03,'Ružičasta')
    suncobran(g.child(.12,.0),.36,.62,'Ružičasta',rng)
    for s in (-1,1):
        g.tube((s*.14,-.13,.07),(s*.14,-.1,.07),.07,'Crna',n=8)
    osoba(g.child(-.1,.24,0.,10.),rng)


# --- The harbour --------------------------------------------------------------------------------------------------------------------

# What is under way, as (x, d, heading, length, half beam in lengths, strength of the wake).
plovi = ((-2.95,-38.8,14.,7.4,.13,.42), (4.6,-46.3,160.,3.9,.12,.5), (-13.9,-27.,24.,4.3,.13,.5), (14.8,-39.,196.,6.4,.15,1.), (-9.3,-52.,10.,3.7,.16,.6), (2.7,-28.2,168.,1.5,.17,.8))
mol_os = ((-34.,-9.2),(-20.,-10.8),(-12.6,-13.4))                                  # the mole of the small harbour, from the left to its head
gat_os = ((30.,-9.),(7.4,-18.02))                                                      # the ferry pier


def udaljenost(X, D, line):
    """Distance of points from a chain of stretches."""
    best = None
    for a,b in zip(line,line[1:]):
        u, v = b[0]-a[0], b[1]-a[1]
        t = np.clip(((X-a[0])*u+(D-a[1])*v)/(u*u+v*v),0.,1.)
        q = np.hypot(X-a[0]-t*u,D-a[1]-t*v)
        best = q if best is None else np.minimum(best,q)
    return best


def materijal_mora():
    """Clear blue-green water: turquoise over the pale bottom by the quays, darker farther out, silky lanes, foam and the path of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.13),('Metallic',.3),('Specular IOR Level',.4)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0f5a72')
    ramp.color_ramp.elements[1].color = color('2290a0')
    out = ramp.outputs[0]
    def polje_(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    def racun(op, a, b):
        node = add('ShaderNodeMath')
        node.operation = op
        for socket,v in zip(node.inputs,(a,b)):
            if isinstance(v,float):
                socket.default_value = v
            else:
                link(v,socket)
        return node
    for label,tone in (('Dubina','0b3f58'),('Plitko','5ccabb'),('Dah','8cc6cf')):
        mix = add('ShaderNodeMixRGB')
        link(polje_(label),mix.inputs[0])
        link(out,mix.inputs[1])
        mix.inputs[2].default_value = color(tone)
        out = mix.outputs[0]
    link(out,bs.inputs['Base Color'])
    def zrno(scale, low, high):
        noise, band, size = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeVectorMath')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.6
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]
    # The sun sets on the left and rises on the right. Each has a path of its own.
    parts = []
    for label,share in (('Zapad',dict(evening=1.15,dusk=.16)),('Istok',dict(dawn=.8))):
        node = racun('MULTIPLY',polje_(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        parts.append(node.outputs[0])
    sjaj = racun('ADD',*parts).outputs[0]
    link(racun('MULTIPLY',sjaj,zrno((1.5,4.6,1.),.52,.68)).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    bijelo, povrsina = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    bijelo.inputs[0].default_value = color('f5fbfa')
    cipka = racun('SMOOTH_MIN',racun('MULTIPLY',polje_('Pjena'),zrno((3.4,3.4,1.),.2,.5)).outputs[0],racun('MULTIPLY',polje_('Pjena'),zrno((10.,10.,1.),.26,.46)).outputs[0])
    cipka.inputs[2].default_value = .1
    link(cipka.outputs[0],povrsina.inputs[0])
    link(bs.outputs[0],povrsina.inputs[1])
    link(bijelo.outputs[0],povrsina.inputs[2])
    link(povrsina.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


def jadran():
    """The water of the harbour from the quay to the viewer, its rows parallel to the Riva."""
    materijal_mora()
    redovi, korak = [-.35], .17
    while redovi[-1] < 73.:
        redovi.append(redovi[-1]+korak)
        korak = min(.72,korak*1.03)
    off = np.array(redovi)
    k = tan(radians(otklon))
    u = np.linspace(-1.,1.,221)[:,None]
    X = u*np.array([lens.reach(rub-o)+4.6 for o in off])
    OFF = np.broadcast_to(off,X.shape)
    D = rub/cos(radians(otklon))+k*X-OFF
    vani = np.clip((-D-15.)/14.,0.,1.)                                                 # livelier outside the piers
    Z = (.35+.65*vani)*(.016*np.sin(.8*X+3.1*D+.7*np.sin(.746*X+.681*D))+.011*np.cos(.947*X-4.7*D+.5*np.cos(1.413*X-.841*D)))
    pjena = np.zeros(X.shape)
    pjena = np.maximum(pjena,.3*np.exp(-((OFF-.07-.05*np.sin(2.3*X))/.07)**2))
    m = udaljenost(X,D,mol_os)
    pjena = np.maximum(pjena,.75*np.exp(-((m-1.25-.1*np.sin(3.*X+2.*D))/.15)**2)*(D < -8.))
    for x,d,smjer,l,b,snaga in plovi:                                                  # white water round whatever is under way
        t = radians(smjer)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), np.abs((D-d)*cos(t)-(X-x)*sin(t))
        iza, q = np.maximum(0.,-s-.3*l), .47*l-s
        krak = np.exp(-((v-.03*l-.3*q)/(.07+.045*np.maximum(0.,q)))**2)*np.exp(-np.maximum(0.,q)/(1.1*l))*(q > 0.)*(v > b*l)
        bok = b*l*(1.-np.clip((s/l-.1)/.42,0.,1.)**1.6)
        uz = np.exp(-(np.maximum(0.,v-bok)/.1)**2)*np.clip(q/.1,0.,1.)*(s > -.52*l)
        brazda = np.exp(-(v/(.05+.75*b*l+.06*iza))**2)*np.exp(-iza/(1.9*l+1.))*(s < -.38*l)
        pjena = np.maximum(pjena,snaga*np.maximum(np.maximum(.8*krak,.62*uz),brazda))
        Z += .03*snaga*krak
    mrlja = np.clip(.5+1.5*bd._fractal(.2*X+.1*D,.16*D-.05*X,31,3),0.,1.)
    gat = udaljenost(X,D,gat_os)
    plitko = np.maximum(.72*np.exp(-np.maximum(0.,OFF)/(1.5+1.6*mrlja)),np.maximum(.6*np.exp(-np.maximum(0.,m-.8)/1.6),.4*np.exp(-np.maximum(0.,gat-.8)/1.3)))
    plitko = np.maximum(plitko,.3*mrlja*np.clip((-D-34.)/12.,0.,1.))                     # paler again over sand close to the viewer
    dubina = np.clip(1.8*bd._fractal(.13*X+3.,.21*D+1.,47,4)+.1,0.,1.)*np.clip((OFF-5.)/5.,0.,1.)
    svila = np.clip(.5+.5*np.sin(.62*D+.9*np.sin(.11*X+.4)+.07*X),0.,1.)*np.clip(.5+.5*np.cos(.31*D-.23*X+.8),0.,1.)
    V = X*np.vectorize(lambda d: lens.scale(d,more))(D)
    polja = dict(Pjena=np.clip(pjena,0.,1.), Plitko=np.clip(plitko,0.,1.), Dubina=.6*dubina, Dah=np.clip(.44*svila**1.5,0.,.5),
                 **{label: np.exp(-((V-at)/(.65+.05*np.maximum(0.,OFF-6.)))**2)*np.clip((OFF-1.)/6.,0.,1.) for label,at in (('Zapad',sunset),('Istok',sunrise))})
    n = X.shape[1]
    tocke = [xyz(*p) for p in np.stack((X.ravel(),D.ravel(),(more+Z).ravel()),1).tolist()]
    i, j = np.meshgrid(np.arange(X.shape[0]-1),np.arange(n-1),indexing='ij')
    q = (i*n+j).ravel()
    ob = mesh('Jadran',tocke,np.stack((q+1,q,q+n,q+n+1),1).tolist(),'Fjord',True)
    for label,values in polja.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel().astype(np.float32))


def trup(f, l, b, presjeci, pojasi, paluba='Paluba', *, pad=.05, gaz=.05, rub_=None, krma=None):
    """A hull along x with its bow towards +x. presjeci: (position, share of the half beam, height of the deck) in hull lengths,
    pojasi: (share of the height, colour) from the waterline up. Returns the point of the skin at (position, share of the height, side)."""
    us, ks, hs = zip(*presjeci)
    def koza(u, q, s, vani=0.):
        k, h = float(np.interp(u,us,ks)), float(np.interp(u,us,hs))
        pie = .88-.5*max(0.,(u-.1)/.42)**1.3
        w = k*(pie+(1.-pie)*max(0.,q)**.8) if q >= 0. else .55*k*pie
        return float(u-pad*max(0.,(u-.2)/.31)*(1.-max(0.,q)))*l, s*(b*.5*w+vani), h*l*q if q >= 0. else -gaz*l
    rez = [-1.,0.]+[q for q,_ in pojasi]
    boje = [pojasi[0][1]]+[m for _,m in pojasi]
    for u0,u1 in zip(us,us[1:]):
        for s in (-1,1):
            for q0,q1,m in zip(rez,rez[1:],boje):
                f.face([koza(u0,q0,s),koza(u1,q0,s),koza(u1,q1,s),koza(u0,q1,s)][::-s],m)
        f.face([koza(u0,1.,-1),koza(u1,1.,-1),koza(u1,1.,1),koza(u0,1.,1)],paluba)
    f.face([koza(us[0],q,-1) for q in reversed(rez)]+[koza(us[0],q,1) for q in rez],krma or pojasi[-1][1])
    if rub_:
        for s in (-1,1):
            f.line([koza(u,1.,s) for u in us],.008*l,rub_,n=4)
    return koza


def nadgradje(f, dolje_, z0, gore, z1, mat, krov=None):
    """A deckhouse between two outlines, each given from aft to the bow as (x, half width)."""
    def petlja(line):
        return [(x,-w) for x,w in line]+[(x,w) for x,w in reversed(line)]
    a, b = petlja(dolje_), petlja(gore)
    for i in range(len(a)):
        j = (i+1)%len(a)
        f.face([(*a[i],z0),(*a[j],z0),(*b[j],z1),(*b[i],z1)],mat)
    f.face([(*p,z1) for p in b],krov or mat)


def jedro(f, kutovi, trbuh, mat, m=9, k=6, sav=None):
    """A bellied sail over four corners (tack, clew, peak, throat). trbuh is the draught along each axis."""
    a, b, c, d = [np.array(p,float) for p in kutovi]
    v = np.array(trbuh,float)
    def at(u, t):
        return tuple(((a*(1-u)+b*u)*(1-t)+(d*(1-u)+c*u)*t+v*sin(pi*u**.85)*(.25+.75*sin(pi*(.12+.8*t)))*(1.-.35*t)).tolist())
    mreza = [[at(i/k,j/m) for i in range(k+1)] for j in range(m+1)]
    for j in range(m):
        for i in range(k):
            f.face([mreza[j][i],mreza[j][i+1],mreza[j+1][i+1],mreza[j+1][i]],mat)
    if sav:
        for j in range(1,m):
            for i in range(k):
                f.tube(mreza[j][i],mreza[j][i+1],.006,sav,n=3)


def trajekt(x, d, smjer, l, rng):
    """A white car ferry at her pier: garage deck below, two decks with windows, bridge, funnel, boats and travellers in the sun."""
    f = Frame('Trajekt',x,d,more,smjer)
    b = .205*l
    presjeci = ((-.5,.88,.11),(-.47,.96,.11),(-.3,1.,.11),(0.,1.,.11),(.2,.98,.112),(.29,.88,.116),(.37,.7,.122),(.43,.46,.128),(.475,.2,.134),(.5,.03,.137))
    koza = trup(f,l,b,presjeci,((.09,'Tamnomodra'),(.4,'Bijela'),(.45,'Tirkizna'),(.93,'Bijela'),(1.,'Svijetlosiva')),'Svijetlosiva',gaz=.02,pad=.075)
    # Openings of the garage deck, portholes in the bow, the rubbing strake, anchor and visor.
    for i in range(15):
        u = -.44+.044*i
        f.face([koza(p,q,1,.012) for p,q in ((u,.6),(u+.03,.6),(u+.03,.8),(u,.8))][::-1],'Brodsko staklo')
    for i in range(7):
        u = -.41+.075*i
        krug_ = [koza(u+.0045*cos(a),.24+.04*sin(a),1,.012) for a in (pi*j/4 for j in range(8))]
        f.face(krug_[::-1],'Brodsko staklo')
    f.line([koza(-.5+.0333*i,.53,1,.0) for i in range(27)],.0035*l,'Svijetlosiva',n=4)
    f.line([koza(.4,q,1,.004) for q in (.1,.35,.65,1.)],.0015*l,'Siva',n=3)
    f.box(*koza(.445,.55,1,.01),.014*l,.008*l,.02*l,'Siva')
    def paluba(z0, z1, line, prozora, vis=.0, krov='Svijetlosiva'):
        a = [(u*l,w*l) for u,w in line]
        z2, z3 = z0+.3*(z1-z0), z0+.8*(z1-z0)
        nadgradje(f,a,z0*l,a,z2*l,'Bijela')
        nadgradje(f,a,z2*l,a,z3*l,'Brodsko staklo')
        nadgradje(f,a,z3*l,[(p,q+vis*l) for p,q in a],z1*l,'Bijela',krov)
        for (u0,w0),(u1,w1) in zip(a,a[1:]):
            n = max(1,round(prozora*(u1-u0)/l))|1                                       # never a bar in the middle of the glass
            for i in range((u0 > a[0][0])*1,n+1):
                t = i/n
                f.box(u0+(u1-u0)*t,(w0+(w1-w0)*t)+.002*l,(z2+z3)*.5*l,.008*l,.006*l,(z3-z2)*l,'Bijela')
    p1 = ((-.4,.08),(-.1,.091),(.18,.09),(.255,.074),(.29,.04))
    p2 = ((-.27,.075),(-.08,.083),(.15,.082),(.215,.064),(.24,.03))
    p3 = ((.04,.066),(.14,.068),(.186,.05),(.2,.022))
    paluba(.11,.146,p1,44,.004)
    paluba(.146,.181,p2,44,.004)
    paluba(.181,.214,p3,30,.005,'Bijela')
    f.box(.15*l,0.,.192*l,.026*l,.205*l,.022*l,'Bijela')                              # wings of the bridge
    f.box(.151*l,0.,.2045*l,.03*l,.21*l,.004*l,'Bijela')
    # Funnel with a coloured band, mast, radar.
    def dimnjak_(z0, z1, k, mat):
        a = [(-.175-.02*k-.05,.024),(-.12,.028),(-.095,.012)]
        nadgradje(f,[((u-.10*(z0-.181))*l,w*l) for u,w in a],z0*l,[((u-.10*(z1-.181))*l,w*l) for u,w in a],z1*l,mat)
    dimnjak_(.181,.222,0.,'Bijela')
    dimnjak_(.222,.238,0.,'Tirkizna')
    dimnjak_(.238,.254,0.,'Bijela')
    dimnjak_(.254,.262,0.,'Crna')
    f.tube((.09*l,0.,.21*l),(.082*l,0.,.288*l),.004*l,'Bijela',.0025*l,n=5)
    for z,w in ((.25,.05),(.27,.034)):
        f.box(.085*l,0.,z*l,.004*l,w*l,.003*l,'Bijela')
    f.box(.093*l,0.,.236*l,.008*l,.045*l,.005*l,'Bijela')
    f.lump(.06*l,.028*l,.222*l,.011*l,.011*l,.012*l,'Bijela',n=9,bands=4)
    f.lump(.082*l,0.,.289*l,.004*l,.004*l,.004*l,'Kugla',n=5,bands=2)
    # Rails round the open decks.
    for z,line in ((.1465,((-.4,.083),(-.27,.0875))),(.1815,((-.27,.078),(-.08,.086),(.035,.0855))),(.1105,((-.488,.093),(-.42,.099)))):
        top = [(u*l,w*l,(z+.017)*l) for u,w in line]
        for h in (1.,.5):
            f.line([(p,q,z*l+(r-z*l)*h) for p,q,r in top],.0011*l,'Bijela',n=3)
        for p,q in zip(top,top[1:]):
            n = max(1,round((q[0]-p[0])/(.02*l)))
            for i in range(n+1):
                t = i/n
                a, c = p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t
                f.tube((a,c,z*l),(a,c,(z+.017)*l),.0009*l,'Bijela',n=3)
    f.line([(u*l,w,z) for u,w,z in ((p/l,q,r+.012*l) for p,q,r in (koza(.24+.026*i,1.,1) for i in range(11)))],.0013*l,'Bijela',n=3)
    # Orange boats in their davits, life rafts, benches and an awning on the sun deck.
    for u in (-.2,-.1,.0):
        f.lump(u*l,.099*l,.166*l,.036*l,.012*l,.0105*l,'Narančasta',n=10,bands=4)
        f.box(u*l,.099*l,.1595*l,.058*l,.017*l,.005*l,'Bijela')
        for e in (-.026,.026):
            f.line([((u+e)*l,.083*l,.15*l),((u+e)*l,.088*l,.181*l),((u+e)*l,.1*l,.181*l),((u+e)*l,.1*l,.172*l)],.0016*l,'Bijela',n=3)
    for u in (.075,.095,.115):
        f.tube(((u-.007)*l,.078*l,.1535*l),((u+.007)*l,.078*l,.1535*l),.006*l,'Bijela',n=8)
    for u in (-.24,-.215,-.045,-.02,.005):
        for w in (-.04,.045):
            f.box(u*l,w*l,.1855*l,.008*l,.045*l,.007*l,'Modra')
    f.box(-.335*l,0.,.187*l,.11*l,.15*l,.003*l,'Platno')
    for u in (-.38,-.29):
        for w in (-.07,.07):
            f.tube((u*l,w*l,.146*l),(u*l,w*l,.186*l),.0016*l,'Bijela',n=3)
    g = f.child(name='Trajekt • putnici')
    for u,w,z in ((-.31,.075,.146),(-.345,.06,.146),(-.36,.077,.146),(-.383,.02,.146),(-.25,.07,.1815),(-.17,.075,.1815),(-.06,.078,.1815),(-.03,.07,.1815),(.02,.076,.1815),(-.455,.075,.1105),(.33,.04,.119),(.37,.02,.123)):
        osoba(g.child(u*l,w*l,z*l,rng.uniform(0.,360.)),rng,.31)
    f.tube((-.49*l,0.,.11*l),(-.505*l,0.,.17*l),.0022*l,'Bijela',n=4)
    zastava('Zastava • trajekt',f,-.504*l,0.,.169*l,.62,smjer+168.)
    f.light('Trajekt',(-.33*l,.03*l,.17*l),7.,.14,'ffd29a')
    f.light('Trajekt',(-.14*l,.06*l,.23*l),7.,.14,'ffd29a')
    f.light('Trajekt',(.3*l,.03*l,.18*l),9.,.14,'ffe0b4',(.42*l,.0,.12*l))
    f.light('Trajekt',(-.1*l,.42*l,.16*l),42.,.4,'ffe3bd',(-.02*l,.1*l,.07*l))
    f.light('Trajekt',(.26*l,.4*l,.16*l),30.,.4,'ffe3bd',(.3*l,.08*l,.07*l))


def zastavice(f, a, b, n, rng, spust=.0):
    """Signal flags on a line between two points."""
    boje = ('Crvena','Bijela','Modra','Žuta','Bijela','Zelena')
    def at(t):
        return tuple(p+(q-p)*t for p,q in zip(a,b))[:2]+(a[2]+(b[2]-a[2])*t-spust*4.*t*(1.-t),)
    f.line([at(i/8) for i in range(9)],.004,'Željezo',n=3)
    for i in range(n):
        p, q = at((i+.22)/n), at((i+.78)/n)
        f.face([(p[0],p[1]-.004,p[2]-.0),(p[0]*.5+q[0]*.5,p[1]*.5+q[1]*.5-.012,p[2]*.5+q[2]*.5-.15),(q[0],q[1]-.004,q[2])],boje[i%6])


def brod(x, d, smjer, l, rng):
    """A wooden excursion ship with two masts and furled sails, passengers under the awning, flags from bow to stern."""
    f = Frame('Brod',x,d,more,smjer)
    b = .27*l
    koza = trup(f,l,b,((-.5,.5,.185),(-.44,.7,.168),(-.32,.9,.144),(-.14,1.,.126),(.06,.99,.122),(.2,.88,.13),(.31,.67,.146),(.4,.4,.168),(.465,.17,.19),(.505,.02,.206)),
                ((.08,'Antivegetativ'),(.14,'Bijela'),(.62,'Drvo'),(.7,'Žuta'),(.88,'Lakirano drvo'),(1.,'Bijela')),'Paluba',pad=.1,rub_='Lakirano drvo',krma='Drvo')
    m = 'Lakirano drvo'
    for q,h in ((.8,.006),(1.,.012)):                                                    # the carved transom with its windows
        a, c = koza(-.5,q,-1), koza(-.5,q,1)
        f.tube((a[0]-.004*l,a[1],a[2]),(c[0]-.004*l,c[1],c[2]),h*l*.6,'Žuta' if q < 1. else m,n=5)
    for w in (-.03,0.,.03):
        f.box(-.501*l,w*l,.118*l,.004*l,.019*l,.026*l,'Brodsko staklo')
    for s in (-1,1):
        for q in (.3,.46):
            f.line([koza(-.48+.06*i,q,s,.002) for i in range(16)],.0028*l,'Drvo',n=3)
        for i in range(7):
            u = -.38+.085*i
            f.box(*koza(u,.55,s,.006),.02*l,.01*l,.014*l,'Brodsko staklo')
        for i in range(13):                                                                # stanchions and rail
            u = -.42+.06*i
            p = koza(u,1.,s)
            f.tube((p[0],p[1]*.97,p[2]),(p[0],p[1]*.97,p[2]+.045*l),.0028*l,m,n=4)
        f.line([(p[0],p[1]*.97,p[2]+.045*l) for p in (koza(-.42+.06*i,1.,s) for i in range(13))],.0045*l,m,n=4)
        for u in (-.3,-.1,.08):
            f.lump(*koza(u,.36,s,.02),.02*l,.012*l,.02*l,'Guma',n=8)
    # The house aft with a terrace on its roof, the awning above it.
    k1 = [(-.4*l,.085*l),(-.1*l,.1*l),(-.03*l,.085*l)]
    nadgradje(f,k1,.13*l,k1,.195*l,'Bijela',m)
    nadgradje(f,[(p-.006*l*(i == 0),q+.004*l) for i,(p,q) in enumerate(k1)],.192*l,[(p-.01*l*(i == 0),q+.012*l) for i,(p,q) in enumerate(k1)],.203*l,m,'Paluba')
    for s in (-1,1):
        for i in range(6):
            u = -.365+.055*i
            f.box(u*l,s*(.0885+.0142*(u+.4)/.3)*l,.17*l,.034*l,.004*l,.028*l,'Brodsko staklo')
    for s in (-1,1):
        top = [(-.4*l,s*.092*l,.243*l),(-.1*l,s*.106*l,.243*l),(-.03*l,s*.092*l,.243*l)]
        f.line(top,.0035*l,m,n=3)
        for i in range(9):
            t = i/8
            p = tuple(p+(q-p)*t for p,q in zip(top[0],top[1]))
            f.tube((p[0],p[1],.2*l),p,.0022*l,m,n=3)
        for u in (-.39,-.25,-.11):
            f.tube((u*l,s*.09*l,.2*l),(u*l,s*.09*l,.335*l),.0035*l,'Bijela',n=4)
    n = 8
    for i in range(n):
        for s in (-1,1):
            p, q = (-.41+.32*i/n)*l, (-.41+.32*(i+1)/n)*l
            h = [.342*l+.006*l*sin(pi*3*j/n)**2 for j in (i,i+1)]
            f.face([(p,0.,h[0]+.018*l),(q,0.,h[1]+.018*l),(q,s*.105*l,h[1]-.004*l),(p,s*.105*l,h[0]-.004*l)][::-s],'Platno')
            f.face([(p,s*.105*l,h[0]-.004*l),(q,s*.105*l,h[1]-.004*l),(q,s*.106*l,h[1]-.022*l),(p,s*.106*l,h[0]-.022*l)][::-s],'Platno')
    # Bowsprit, masts, booms with furled sails, crosstrees, shrouds.
    f.tube((.42*l,0.,.185*l),(.72*l,0.,.262*l),.011*l,m,.006*l,n=6)
    jarboli = ((.13,1.02,.4),(-.215,.86,.3))
    for u,h,g_ in jarboli:
        f.tube((u*l,0.,.12*l),((u-.012)*l,0.,h*l),.0135*l,m,.007*l,n=7)
        z = .3 if u > 0 else .4
        f.tube((u*l,0.,z*l),((u-g_*.8)*l,.0,(z+.02)*l),.008*l,m,.006*l,n=5)
        for i in range(6):                                                              # the sail in its gaskets
            a, c = u-.02-g_*.12*i, u-.02-g_*.12*(i+1)
            f.tube((a*l,0.,(z+.03+.003*i)*l),((c+.004)*l,0.,(z+.032+.003*i)*l),.0165*l*(1.-.07*i),'Jedro',.0155*l*(1.-.07*i),n=7)
            f.tube(((c+.006)*l,0.,(z+.031)*l),((c-.002)*l,0.,(z+.031)*l),.0185*l*(1.-.07*i),'Drvo',n=7)
        for t,w in ((.58,.13),(.8,.1)):
            q = (u-.012*t)*l
            f.tube((q,-w*l,t*h*l),(q,w*l,t*h*l),.0055*l,m,n=5)
            f.tube((q-.004*l,-w*.92*l,(t*h+.013)*l),(q-.004*l,w*.92*l,(t*h+.013)*l),.0085*l,'Jedro',n=6)
        for s in (-1,1):
            for e in (-.045,.0,.045):
                f.tube(koza(u-.02+e,1.,s),((u-.008)*l,0.,.78*h*l),.0018*l,'Željezo',n=3)
            for i in range(1,8):                                                         # ratlines
                t = i/10
                p, q = [tuple(a+(c-a)*t for a,c in zip(koza(u-.02+e,1.,s),((u-.008)*l,0.,.78*h*l))) for e in (-.045,.045)]
                f.tube(p,q,.0011*l,'Željezo',n=3)
    for h in (.98,.72):
        f.tube((.7*l,0.,.258*l),(.119*l,0.,h*l),.002*l,'Željezo',n=3)
    f.tube((.118*l,0.,1.*l),(-.226*l,0.,.85*l),.0018*l,'Željezo',n=3)
    zastavice(f,(.71*l,0.,.262*l),(.118*l,0.,1.01*l),13,rng,.03*l)
    zastavice(f,(.118*l,0.,1.01*l),(-.227*l,0.,.86*l),6,rng,.03*l)
    zastavice(f,(-.227*l,0.,.86*l),(-.5*l,0.,.34*l),9,rng,.02*l)
    f.box(.03*l,0.,.142*l,.07*l,.07*l,.035*l,m)
    f.box(.25*l,0.,.152*l,.05*l,.06*l,.025*l,m)
    f.box(-.45*l,0.,.187*l,.05*l,.1*l,.03*l,'Bijela')
    g = f.child(name='Brod • putnici')
    for u,w,z in ((.0,-.09,.127),(.05,.06,.127),(.09,-.085,.127),(.17,-.075,.131),(.205,.02,.134),(.29,-.03,.147),(.33,.03,.152),(.38,-.01,.166),(-.36,-.06,.204),(-.2,.05,.204),(-.13,-.075,.204)):
        osoba(g.child(u*l,w*l,z*l,rng.uniform(0.,360.)),rng,.36)
    for u,w,a in ((-.33,-.055,0.),(-.28,-.055,0.),(-.23,-.06,0.),(-.17,-.06,0.),(-.3,.05,180.)):
        g.box(u*l,w*l,.211*l,.2,.12,.09,m)
        sjedi(g.child(u*l,w*l,.204*l,a),rng,.36,.1)
    f.tube((-.49*l,0.,.18*l),(-.525*l,0.,.33*l),.0035*l,m,n=4)
    zastava('Zastava • brod',f,-.524*l,0.,.328*l,.5,smjer+165.)
    for u,z in ((-.4,.315),(-.03,.26),(.47,.215)):
        f.lump(u*l,0.,z*l,.011*l,.011*l,.015*l,'Kugla',n=6)
    f.light('Brod',(-.25*l,-.02*l,.31*l),6.,.12,'ffc27c')
    f.light('Brod',(.06*l,-.03*l,.26*l),5.,.12,'ffc27c')
    f.light('Brod',(.05*l,-.45*l,.2*l),20.,.3,'ffd4a0',(0.,-.1*l,.1*l))


def falkusa(x, d, smjer, l, rng):
    """A gajeta falkuša, the old open fishing boat of the island of Vis, pointed at both ends, under her lateen sail."""
    f = Frame('Gajeta falkuša',x,d,more,smjer)
    koza = trup(f,l,.3*l,((-.51,.03,.2),(-.46,.3,.168),(-.35,.68,.138),(-.18,.94,.12),(.0,1.,.116),(.18,.92,.122),(.33,.66,.142),(.43,.34,.17),(.485,.12,.196),(.515,.02,.214)),
                ((.12,'Antivegetativ'),(.2,'Bijela'),(.66,'Drvo'),(.76,'Bijela'),(1.,'Lakirano drvo')),'Paluba',pad=.09,rub_='Drvo')
    f.tube((.505*l,0.,.2*l),(.525*l,0.,.29*l),.014*l,'Drvo',.008*l,n=5)
    f.tube((-.5*l,0.,.19*l),(-.515*l,0.,.25*l),.012*l,'Drvo',.008*l,n=5)
    f.box(-.02*l,0.,.12*l,.44*l,.17*l,.014*l,'Drvo')                                  # the open well
    for u in (-.2,-.05,.1):
        f.box(u*l,0.,.133*l,.035*l,.25*l,.014*l,'Lakirano drvo')
    v = 1.                                                                               # side to which the sail bellies
    f.tube((.08*l,0.,.1*l),(.12*l,0.,.84*l),.016*l,'Lakirano drvo',.011*l,n=7)
    nisko, visoko = (.47*l,v*.02*l,.25*l), (-.33*l,v*.05*l,1.34*l)
    f.tube(nisko,visoko,.013*l,'Lakirano drvo',.006*l,n=6)
    skuta = (-.43*l,v*.16*l,.24*l)
    jedro(f,(nisko,skuta,visoko,tuple(p+(q-p)*.985 for p,q in zip(nisko,visoko))),(-.01*l,v*.12*l,0.),'Jedro',14,9,'Šav')
    f.tube(skuta,(-.4*l,0.,.17*l),.003*l,'Željezo',n=3)
    for s in (-1,1):
        f.tube(koza(.02,1.,s),(.119*l,0.,.82*l),.0028*l,'Željezo',n=3)
    f.tube((-.47*l,0.,.26*l),(-.36*l,.03*l,.24*l),.007*l,'Drvo',n=4)
    f.box(-.525*l,0.,.1*l,.02*l,.016*l,.24*l,'Drvo')
    g = f.child(name='Falkuša • posada')
    sjedi(g.child(-.38*l,.02*l,.14*l,90.),rng,.38,.05,'Bijela',.2)
    sjedi(g.child(-.2*l,-.05*l,.13*l,170.),rng,.38,.05,'Modra')
    sjedi(g.child(-.04*l,.06*l,.13*l,10.),rng,.38,.05,'Crvena')
    osoba(g.child(.25*l,.0,.135*l,120.),rng,.38)
    f.lump(-.12*l,.05*l,.15*l,.06*l,.05*l,.035*l,'Mreža',rng,n=8,bands=4)


def izletnik(f, l, rng, boja):
    """A white excursion boat of the islands with a long awning, seen from her bow."""
    trup(f,l,.34*l,((-.5,.8,.15),(-.34,.95,.14),(-.1,1.,.138),(.12,.95,.146),(.28,.76,.165),(.39,.48,.19),(.47,.2,.216),(.515,.02,.236)),
         ((.1,'Antivegetativ'),(.6,'Bijela'),(.74,boja),(1.,'Bijela')),'Paluba',pad=.09,rub_=boja)
    k = [(-.08*l,.1*l),(.1*l,.1*l),(.14*l,.06*l)]
    nadgradje(f,k,.145*l,k,.22*l,'Bijela')
    nadgradje(f,k,.22*l,[(p-.01*l,q) for p,q in k],.3*l,'Brodsko staklo')
    nadgradje(f,[(-.13*l,.13*l),(.12*l,.13*l),(.17*l,.07*l)],.3*l,[(-.13*l,.125*l),(.12*l,.125*l),(.165*l,.065*l)],.32*l,'Bijela')
    f.box(-.3*l,0.,.33*l,.38*l,.3*l,.014*l,rng.choice(('Platno','Platno',boja)))
    for u in (-.47,-.3,-.13):
        for s in (-1,1):
            f.tube((u*l,s*.14*l,.14*l),(u*l,s*.14*l,.325*l),.006*l,'Bijela',n=4)
    for s in (-1,1):
        f.box(-.3*l,s*.11*l,.17*l,.34*l,.04*l,.03*l,'Drvo')
        f.lump(.05*l,s*.175*l,.09*l,.035*l,.02*l,.035*l,'Guma',n=7)
        f.lump(.25*l,s*.14*l,.1*l,.03*l,.02*l,.03*l,boja,n=7)
    f.line([(.2*l,-.13*l,.23*l),(.36*l,-.09*l,.27*l),(.49*l,0.,.3*l),(.36*l,.09*l,.27*l),(.2*l,.13*l,.23*l)],.0045*l,'Inoks',n=3)
    f.tube((.02*l,0.,.31*l),(.01*l,0.,.52*l),.007*l,'Bijela',n=4)
    f.box(.01*l,0.,.46*l,.01*l,.1*l,.008*l,'Bijela')
    f.lump(.01*l,0.,.53*l,.012*l,.012*l,.012*l,'Kugla',n=5,bands=2)
    if rng.random() < .8:
        osoba(f.child(.3*l,rng.uniform(-.03,.03)*l,.165*l,rng.uniform(0.,360.)),rng)


def pasara(f, l, rng, boja, *, motor=True, tenda_=False, posada=0):
    """A small wooden boat of the harbour."""
    rub_ = rng.choice(('Modra','Crvena','Tamnozelena','Drvo','Žuta')) if boja == 'Bijela' else 'Bijela'
    trup(f,l,.38*l,((-.5,.72,.19),(-.3,.95,.175),(-.02,1.,.17),(.2,.86,.185),(.36,.55,.215),(.46,.22,.25),(.52,.02,.28)),((.14,'Antivegetativ'),(.72,boja),(.86,rub_),(1.,boja)),'Paluba',pad=.09,rub_='Lakirano drvo')
    if tenda_:
        f.shape([(-.48*l,-.15*l,.2*l),(-.48*l,.15*l,.2*l),(.25*l,.13*l,.215*l),(.25*l,-.13*l,.215*l),(-.4*l,0.,.32*l),(.2*l,0.,.31*l)],[(0,3,5,4),(3,2,5),(2,1,4,5),(1,0,4)],rng.choice(('Modra','Tamnozelena','Sirovo platno','Plava')))
    else:
        f.box(-.06*l,0.,.183*l,.46*l,.22*l,.01*l,'Sjena')
        for u in (-.24,-.04,.16):
            f.box(u*l,0.,.2*l,.07*l,.32*l,.02*l,'Daske')
        if rng.random() < .5:
            f.lump(.27*l,0.,.22*l,.09*l,.08*l,.05*l,rng.choice(('Mreža','Narančasta','Mreža')),rng,n=7,bands=3)
    if motor:
        f.box(-.55*l,0.,.22*l,.09*l,.1*l,.16*l,rng.choice(('Crna','Siva','Tamnomodra')))
        f.box(-.545*l,0.,.05*l,.04*l,.04*l,.24*l,'Siva')
    for i in range(posada):
        sjedi(f.child((-.32+.3*i)*l,0.,.16*l,90.),rng,.36,.06)


def jedrilica(x, d, smjer, l, rng):
    """A cruising yacht under white sails."""
    f = Frame('Jedrilica',x,d,more,smjer)
    trup(f,l,.29*l,((-.5,.78,.13),(-.36,.93,.122),(-.16,1.,.117),(.06,.98,.12),(.25,.78,.132),(.4,.43,.148),(.51,.02,.168)),((.1,'Antivegetativ'),(.2,'Tamnomodra'),(.86,'Bijela'),(1.,'Tamnomodra')),'Paluba')
    nadgradje(f,[(-.14*l,.08*l),(.2*l,.062*l),(.29*l,.024*l)],.118*l,[(-.135*l,.066*l),(.14*l,.05*l),(.2*l,.02*l)],.17*l,'Bijela')
    for s in (-1,1):
        f.box(.02*l,s*.075*l,.147*l,.2*l,.006*l,.018*l,'Brodsko staklo')
    mx, h, v = .09*l, 1.3*l, 1.
    f.tube((mx,0.,.1*l),(mx,0.,h),.013*l,'Inoks',.009*l,n=5)
    f.tube((mx,-.09*l,.6*h),(mx,.09*l,.6*h),.0045*l,'Inoks',n=3)
    for s in (-1,1):
        f.line([(mx-.02*l,s*.135*l,.12*l),(mx,s*.09*l,.6*h),(mx,0.,.97*h)],.0028*l,'Cink',n=3)
    f.tube((mx,0.,.24*l),(-.38*l,.11*v*l,.25*l),.01*l,'Inoks',n=5)
    jedro(f,((mx-.015*l,0.,.27*l),(-.37*l,.11*v*l,.27*l),(mx-.05*l,.004*l,1.27*l),(mx-.012*l,0.,1.27*l)),(-.01*l,v*.075*l,0.),'Platno',11,6,'Šav')
    jedro(f,((.47*l,0.,.18*l),(-.04*l,.13*v*l,.2*l),(mx+.02*l,0.,1.15*l),(mx+.025*l,0.,1.14*l)),(0.,v*.075*l,0.),'Platno',10,6)
    for u,s in ((-.3,.05),(-.36,-.05),(-.2,-.06)):
        sjedi(f.child(u*l,s*l,.12*l,rng.uniform(40.,140.)),rng,.36,.06)


def katamaran(x, d, smjer, l, rng):
    """A fast passenger catamaran on her way in from the islands."""
    f = Frame('Katamaran',x,d,more,smjer)
    for s in (-1,1):
        trup(f.child(0.,s*.115*l),l,.1*l,((-.5,.9,.09),(-.2,1.,.09),(.1,1.,.094),(.3,.8,.1),(.43,.4,.108),(.51,.04,.115)),((.2,'Tamnomodra'),(.7,'Bijela'),(1.,'Bijela')),'Svijetlosiva',gaz=.02)
    f.box(-.06*l,0.,.085*l,.84*l,.3*l,.03*l,'Bijela')
    def kat(z0, z1, line):
        a = [(u*l,w*l) for u,w in line]
        nadgradje(f,a,z0*l,a,(z0+.012)*l,'Bijela')
        nadgradje(f,a,(z0+.012)*l,[(p-.012*l,q-.004*l) for p,q in a],(z1-.008)*l,'Brodsko staklo')
        nadgradje(f,[(p-.012*l,q-.002*l) for p,q in a],(z1-.008)*l,[(p-.014*l,q-.004*l) for p,q in a],z1*l,'Bijela')
    kat(.1,.155,((-.4,.15),(-.1,.158),(.2,.15),(.3,.11),(.34,.05)))
    kat(.155,.2,((-.24,.12),(0.,.125),(.12,.11),(.2,.075),(.225,.03)))
    f.box(-.33*l,0.,.18*l,.14*l,.2*l,.004*l,'Platno')
    for u in (-.39,-.27):
        for s in (-1,1):
            f.tube((u*l,s*.095*l,.155*l),(u*l,s*.095*l,.18*l),.002*l,'Bijela',n=3)
    f.tube((-.02*l,0.,.2*l),(-.04*l,0.,.27*l),.005*l,'Bijela',.003*l,n=4)
    f.box(-.03*l,0.,.235*l,.01*l,.07*l,.005*l,'Bijela')
    g = f.child(name='Katamaran • putnici')
    for u,w in ((-.36,-.05),(-.33,.04),(-.3,-.07),(-.28,.02)):
        osoba(g.child(u*l,w*l,.155*l,rng.uniform(0.,360.)),rng,.33)
    f.light('Katamaran',(-.1*l,.4*l,.2*l),14.,.3,'ffe0b4',(0.,.1*l,.1*l))


def koca(x, d, smjer, l, rng):
    """A small trawler of wood that comes home with gulls round her."""
    f = Frame('Koća',x,d,more,smjer)
    trup(f,l,.36*l,((-.5,.62,.17),(-.4,.84,.155),(-.2,1.,.145),(.05,1.,.15),(.24,.86,.17),(.38,.56,.205),(.47,.22,.24),(.52,.03,.27)),((.14,'Antivegetativ'),(.62,'Modra'),(.78,'Bijela'),(1.,'Crvena')),'Paluba',rub_='Bijela')
    k = [(-.34*l,.085*l),(-.08*l,.085*l)]
    nadgradje(f,k,.15*l,[(-.33*l,.08*l),(-.1*l,.08*l)],.36*l,'Bijela')
    f.box(-.215*l,0.,.372*l,.3*l,.2*l,.018*l,'Modra')
    for s in (-1,1):
        for u in (-.27,-.16):
            f.box(u*l,s*.0835*l,.29*l,.07*l,.006*l,.07*l,'Brodsko staklo')
        for i in range(4):
            f.lump((-.3+.18*i)*l,s*.18*l,.11*l,.022*l,.014*l,.022*l,'Guma',n=7)
    f.box(-.088*l,0.,.295*l,.012*l,.12*l,.07*l,'Brodsko staklo')
    f.tube((.06*l,0.,.15*l),(.05*l,0.,.8*l),.014*l,'Drvo',.009*l,n=5)
    f.tube((.05*l,0.,.3*l),(-.3*l,0.,.62*l),.009*l,'Drvo',n=4)
    for u in (.5,-.34):
        f.tube((.05*l,0.,.78*l),(u*l,0.,.27*l if u > 0 else .38*l),.003*l,'Cink',n=3)
    f.lump(-.42*l,0.,.21*l,.06*l,.1*l,.06*l,'Mreža',rng,n=8,bands=4)
    for i in range(5):
        f.box((.12+.055*i)*l,(-.07,.05,-.03,.07,.0)[i]*l,.185*l+.01*i,.05*l,.08*l,.035*l,('Bijela','Plava','Narančasta','Plava','Bijela')[i])
    osoba(f.child(.02*l,-.08*l,.15*l,-30.),rng,.4)
    osoba(f.child(.3*l,.02*l,.18*l,60.),rng,.4)
    f.light('Koća',(.03*l,-.0,.42*l),4.,.1,'ffd9a0')


def galeb(f, w):
    """A gull on stiff wings."""
    f.lump(0.,0.,0.,.085*w,.23*w,.07*w,'Bijela',n=6)
    f.tube((0.,-.2*w,.01*w),(0.,-.31*w,-.005*w),.032*w,'Žuta',.01*w,n=4)
    f.face([(-.05*w,.18*w,.0),(.05*w,.18*w,.0),(.075*w,.32*w,.0),(-.075*w,.32*w,.0)],'Bijela')
    for s in (-1,1):
        f.face([(s*.05*w,-.1*w,.03*w),(s*.3*w,-.14*w,.13*w),(s*.3*w,.03*w,.12*w),(s*.05*w,.1*w,.03*w)][::s],'Svijetlosiva')
        f.face([(s*.3*w,-.14*w,.13*w),(s*.56*w,-.02*w,.07*w),(s*.3*w,.03*w,.12*w)][::s],'Svijetlosiva')


def matejuska(rng):
    """The small harbour of the fishermen at the west end of the Riva: a mole with boulders on its outer side, wooden boats, nets, a light."""
    f = Frame('Mol')
    for (x0,d0),(x1,d1) in zip(mol_os,mol_os[1:]):
        a, l = degrees(atan2(d1-d0,x1-x0)), hypot(x1-x0,d1-d0)
        g = f.child(x0,d0,0.,a)
        dolje_ = .012*(a > -20. and x0 > -25.)                                       # the two decks meet at the bend, one a little lower
        g.box(l*.5,0.,-.6-dolje_,l+.3,1.3-dolje_,1.1,'Obala')
        g.box(l*.5,0.,-.03-dolje_,l+.34,1.36-dolje_,.06,'Kamen')
        n = int(l/.36)
        for i in range(n):
            for q in (0,1,2):
                r = rng.uniform(.13,.3)*(1.1-.1*q)
                k = g.child(l*(i+rng.random())/n,-.8-.24*q+rng.uniform(-.09,.09),-.26-.17*q+rng.uniform(-.06,.06),rng.uniform(0.,180.))
                k.lump(0.,0.,0.,r*rng.uniform(.9,1.4),r*rng.uniform(.7,1.),r*rng.uniform(.6,.85),rng.choice(('Sivi kamen','Kamen','Sivi kamen','Kuća od sivca')),rng,n=7,bands=4)
    x, d = mol_os[-1]
    g = f.child(x-.5,d+.1)
    tokar(g,[(0.,.28),(.12,.28),(.14,.16),(.95,.12),(.97,.2),(1.02,.2)],'Bijela',10)
    tokar(g,[(1.02,.1),(1.2,.1)],'Zeleno svjetlo',8)
    tokar(g,[(1.2,.14),(1.32,.02)],'Zelena',8)
    f.light('Matejuška',(x-.5,d+.1,1.35),2.5,.08,'5dffa8')
    for i in range(6):
        a, b = mol_os[1], mol_os[2]
        t = .12+.15*i
        g = f.child(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t+.25)
        if i%2:
            g.lump(0.,0.,.06,.24,.17,.12,'Mreža',rng,n=9,bands=3)
        else:
            skupina(g,0.,0.,0.,rng.choice((1,2)),rng)
    f = Frame('Matejuška • barke')
    boje = ('Bijela','Bijela','Modra','Bijela','Tamnozelena','Lakirano drvo','Bijela','Plava','Crvena')
    for i in range(9):                                                                  # stern to the mole
        t = .3+.082*i
        a, b = (mol_os[0],mol_os[1]) if t < .5 else (mol_os[1],mol_os[2])
        q = (t-.3)/.2*.45+.5 if t < .5 else (t-.5)/.5*1.12+.04
        x, d = a[0]+(b[0]-a[0])*q, a[1]+(b[1]-a[1])*q
        if x < -13.4:
            pasara(f.child(x,d+1.7,more,82.+rng.uniform(-8.,8.)),rng.uniform(1.25,1.65),rng,boje[i%9],motor=False,tenda_=rng.random() < .3)
    for i in range(6):                                                                  # stern to the Riva
        x, d = mjesto(-20.9+1.15*i,rub-1.05)
        pasara(f.child(x,d,more,-86.+rng.uniform(-6.,6.)),rng.uniform(1.25,1.6),rng,boje[(i*2+1)%9],motor=rng.random() < .5,tenda_=rng.random() < .4)


def vozilo(f, l, boja, kabina=True):
    """A car in the queue for the ferry, or a van when it has no separate cabin."""
    f.box(0.,0.,.155*l,l,.42*l,.17*l,boja)
    a, b = ((-.44,.17),(.2,.17)) if kabina else ((-.48,.19),(.34,.19)), ((-.34,.145),(.05,.145)) if kabina else ((-.47,.175),(.26,.175))
    z = .37 if kabina else .47
    nadgradje(f,[(u*l,w*l) for u,w in a],.238*l,[(u*l,w*l) for u,w in b],z*l,'Staklo 0',boja)
    for u in (-.3,.3):
        f.tube((u*l,-.215*l,.075*l),(u*l,.215*l,.075*l),.078*l,'Guma',n=8)
    f.box(.5*l,0.,.16*l,.012*l,.34*l,.035*l,'Svijetlosiva')


def trajektna_luka(rng):
    """The ferry quay on the right: a low glass terminal, cars, vans and two coaches in their lanes, lamps and palms."""
    f = riva('Trajektna luka')
    g = f.child(21.9,-.9)
    g.box(0.,.55,.09,4.4,1.1,.18,'Kamen')
    g.box(0.,.56,.435,4.38,1.08,.5,'Izlog')
    for i in range(12):
        g.box(-2.2+.4*i,-.012,.42,.045,.04,.6,'Bijela')
    g.box(0.,.5,.76,4.75,1.55,.13,'Bijela')
    g.box(0.,.5,.7,4.5,1.4,.02,'Svijetlosiva')
    for i in range(5):
        g.tube((-2.1+1.05*i,-.2,0.),(-2.1+1.05*i,-.2,.7),.022,'Bijela',n=5)
    g.box(-.9,.6,.95,.9,.6,.25,'Svijetlosiva')
    for _ in range(7):
        skupina(g,rng.uniform(-2.2,1.6),rng.uniform(-.65,-.35),0.,rng.choice((1,2,2)),rng)
    boje = ('Bijela','Svijetlosiva','Crvena','Siva','Tamnomodra','Bijela','Modra','Crna','Bijela','Žuta','Svijetlosiva','Tirkizna')
    k = 0
    for red_,(t,s0) in enumerate(((-2.35,18.5),(-2.95,18.35),(-3.55,18.55),(-4.15,18.7),(-5.35,19.2))):
        s = s0
        while s < 24.:
            if rng.random() < .12:
                s += .9
                continue
            l = rng.uniform(.74,.84)
            vozilo(f.child(s+.4,t,0.,180.+rng.uniform(-1.5,1.5)),l,boje[k%12],rng.random() < .78)
            s += l+rng.uniform(.12,.2)
            k += 1
    for s,t,boja in ((20.9,-4.76,'Bijela'),(23.4,-4.76,'Tirkizna')):                       # two coaches
        g = f.child(s,t)
        g.box(0.,0.,.32,2.05,.46,.48,boja)
        g.box(-.01,-.004,.39,1.98,.462,.17,'Staklo 0')
        for u in (-.66,.6,.78):
            g.tube((u,-.235,.085),(u,.235,.085),.088,'Guma',n=8)
    for s,t,h in ((18.3,-.55,2.),(19.1,-.6,1.8),(17.9,-1.6,1.9)):
        palma(f.child(s,t,0.,rng.uniform(0.,360.)),h,rng)
    g = f.child(17.5,rub,0.,-55.7)
    for i in range(3):
        svjetiljka(g.child(1.1+2.4*i,.62),1.55,True)
    g.light('Trajektna luka',(1.1,.62,1.4),9.,.12,'ffd9a6')
    f.light('Trajektna luka',(21.4,-1.25,.6),6.,.2,'ffd0a0')


def luka(rng):
    """The ferry pier on the right, the boats along the Riva and everything under way before them."""
    (x0,d0),(x1,d1) = gat_os
    a, l = degrees(atan2(d1-d0,x1-x0)), hypot(x1-x0,d1-d0)
    f = Frame('Gat',x0,d0,0.,a)                                                       # x runs towards the head, the viewer's side is +d
    f.box(l*.5,0.,-.6,l,1.7,1.08,'Obala')
    f.box(l*.5,0.,-.64,l+.06,1.76,.26,'Mokra obala')
    f.box(l*.5,0.,-.035,l+.05,1.76,.07,'Kamen')
    for i in range(9):
        for s in (-1,1):
            f.tube((l-.5-1.6*i,s*.72,0.),(l-.5-1.6*i,s*.72,.12),.05,'Žuta',.06,n=7)
    g = f.child(l-.45,0.)
    tokar(g,[(0.,.24),(.1,.24),(.12,.13),(.85,.1),(.87,.17),(.91,.17)],'Bijela',10)
    tokar(g,[(.91,.09),(1.07,.09)],'Crveno svjetlo',8)
    tokar(g,[(1.07,.12),(1.17,.02)],'Crvena',8)
    for i in range(3):
        svjetiljka(f.child(l-2.6-4.2*i,-.5,0.,180.),1.5)
        f.light('Gat',(l-2.6-4.2*i,-.3,1.35),8.,.12,'ffd9a6')
    for i in range(7):
        skupina(f,l-rng.uniform(1.4,9.),rng.uniform(-.45,.5),0.,rng.choice((1,2,2)),rng)
    trajekt(8.65,-20.05,201.75,13.6,rng)
    # Boats for the islands, their sterns to the Riva, small ones between them.
    f = Frame('Riva • brodice')
    for s,l,boja in ((-9.6,2.7,'Modra'),(-6.2,3.1,'Tamnozelena'),(-3.95,2.6,'Modra'),(2.2,3.,'Crvena'),(5.4,2.7,'Modra')):
        x, d = mjesto(s,rub-.62*l)
        izletnik(f.child(x,d,more,-86.+rng.uniform(-3.,3.)),l,rng,boja)
        if s in (-6.2,2.2):
            f.child(x,d,more,-86.).light('Riva • brodice',(-.3*l,0.,.3*l),2.6,.1,'ffc27c')
        q = f.child(x,d,more,-86.)
        q.box(-.6*l,0.,.21*l,.24*l,.09*l,.012*l,'Daske')
    for s,l,boja in ((-12.,1.5,'Bijela'),(-7.9,1.3,'Plava'),(-4.7,1.25,'Bijela'),(-1.5,1.4,'Lakirano drvo'),(-.1,1.3,'Bijela'),(.9,1.35,'Modra'),(3.9,1.3,'Bijela'),(7.2,1.45,'Bijela'),(8.6,1.35,'Tamnozelena'),(10.1,1.5,'Bijela'),(11.6,1.4,'Crvena')):
        x, d = mjesto(s,rub-.72*l)
        pasara(f.child(x,d,more,-86.+rng.uniform(-7.,7.)),l,rng,boja,motor=rng.random() < .6,tenda_=rng.random() < .3)
    brod(*plovi[0][:4],rng)
    falkusa(*plovi[1][:4],rng)
    jedrilica(*plovi[2][:4],rng)
    katamaran(*plovi[3][:4],rng)
    koca(*plovi[4][:4],rng)
    x, d, smjer, l = plovi[5][:4]
    pasara(Frame('Barke',x,d,more,smjer),l,rng,'Bijela',posada=2)
    pasara(Frame('Barke',-7.4,-20.,more,34.),1.6,rng,'Modra',motor=False,posada=2)
    f = Frame('Galebovi')
    for x,d,z,w,a in ((1.4,-44.,1.3,.8,-60.),(2.6,-43.,2.,.72,-40.),(-6.7,-46.5,1.1,.74,120.),(-1.2,-47.5,.9,.8,60.),(7.2,-34.,2.4,.7,20.),(-14.6,-40.,2.,.8,-30.),(-7.6,-50.5,2.5,.8,70.),(-10.6,-51.,1.9,.76,-20.),(12.,-30.,4.,.7,40.)):
        galeb(f.child(x,d,z,a),w)


group('01  •  Mosor')
obzor(Random(1339))
daleki_grad(Random(305))
group('02  •  Dioklecijanova palača')
procelje_palace(Random(3))
naslonjene_kuce(Random(11))
kula(Random(5))
zapadne_kuce(Random(14))
group('03  •  Zvonik i katedrala')
zvonik()
katedrala(Random(4))
vestibul(Random(6))
gospa(Random(8))
group('04  •  Stari grad')
prokurative(Random(9))
dominik(Random(13))
kapetanija(Random(16))
stari_grad(Random(1905))
tlo_grada()
group('05  •  Riva')
pazar(Random(21))
promenada(Random(22))
group('06  •  Jadran')
jadran()
matejuska(Random(23))
luka(Random(24))
trajektna_luka(Random(25))
finish()
