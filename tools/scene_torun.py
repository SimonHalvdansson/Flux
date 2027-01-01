"""Toruń. The brick Gothic old town on the Vistula, seen across the river from the raftsmen's bank.

The camera looks north-north-east, at about 11 degrees, from the left bank just upstream of the road bridge. The river wall
runs at some 87 degrees and recedes to the right by the angle OŚ. North is at the back, so every church shows its long south
side, with the tower in the west, on the left. The bearings are those from the cathedral: Leaning Tower and road bridge
in front of it to the left, town hall and St Mary's farther back on the left, Bridge Gate and castle on the right. The
panorama is squeezed from some 100 degrees, its order is kept. The evening sun stands on the left, over the bridge.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 10., 200., 2.95
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,450.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from civic import arch, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import TreeSpan, color, foliage

OŚ = .22                    # the river wall against the picture plane
WODA, BULWAR = -1., -.36    # the water and the boulevard below the streets of the town
los = Random(1233)

for name,tone,shade in (
        ('Tynk kremowy','f3e2bd','d6bd90'), ('Tynk ochra','e9bf72','c79750'), ('Tynk róż','e3a58c','c17f69'), ('Tynk zielony','bccaa2','92a57c'),
        ('Tynk błękitny','b7cbd3','8ba4b0'), ('Tynk biały','f8f1e3','dfd4c0'), ('Tynk szary','d6cec1','b1a798'), ('Tynk łososiowy','ecc09a','cc9670'),
        ('Tynk blend','e8d3b6','c9ab89'), ('Granit','a79f95','7e766d'), ('Bruk','938980','6f665d'), ('Płyty','c6bba9','a29683'),
        ('Asfalt','75736f','5e5c59'), ('Żwir','cfbd9b','ab9774'), ('Piasek','dcc89f','bda67a'), ('Trawa','809648','5b7736'),
        ('Trawa sucha','a3a257','7a823f'), ('Słoma','d8b765','a98440'), ('Słoma ciemna','b8934d','8a6a35'), ('Otoczaki','9c948b','6e675f')):
    surface(name,tone,.8,texture=(shade,(2.2,2.4,2.9),.014))
city_bond(surface('Ciosy','b8ab98',.8,texture=('8b7f6e',(3.3,3.5,4.2),.018)),True)
for name,tone,shade in (('Dachówka','cb5a38','98402a'), ('Dachówka ciemna','a84c33','783424'), ('Dachówka jasna','d9774d','ae5533'),
                        ('Dachówka stara','ab6750','794838'), ('Dachówka katedry','c9532f','983822')):
    city_pantiles(name,tone,shade,rib=.12,course=.075)
city_bond(surface('Łupek','5a6371',.6,texture=('3b4350',(1.2,1.4,2.1),.02)),course=.12)
surface('Patyna','79ab93',.5,.25,('4d8170',(3.1,3.3,1.4),.012))
surface('Złoto','f2c05c',.3,.7)
surface('Żelazo','30363a',.45,.35)
surface('Stal','93a0a4',.5,.3,('67757b',(2.2,2.2,2.2),.006))
surface('Drewno','8a5d3d',.65,texture=('5a3925',(4.,4.,.6),.012))
surface('Drewno jasne','b98a58',.7,texture=('835c37',(3.,3.,.7),.012))
surface('Bale','a8794c',.75,texture=('6b4a2e',(5.,5.,5.),.014))
surface('Płótno','f4e6c8',.8,texture=('d9c39a',(2.,2.,2.),.01))
surface('Papa','6d6a69',.85,texture=('545150',(2.,2.,2.),.01))
surface('Latarnia','ffe0a6',.3,glow=5.4)
surface('Piana','eaf2f1',.4)
surface('Żar','ff9a3c',.5,glow=4.2)


def cegła(name, tone, shade, *, row=.085, width=.24, joint='e4c8a8', share=.45):
    """Brickwork with uneven firing and pale joints that turn round the corners."""
    nt = surface(name,tone,.82,texture=(shade,(1.2,1.4,1.8),.012)).node_tree
    add, link, shader = nt.nodes.new, nt.links.new, nt.nodes['Principled BSDF']
    split, along, uv = add('ShaderNodeSeparateXYZ'), add('ShaderNodeMath'), add('ShaderNodeCombineXYZ')
    brick, fired, pointed, part = (add('ShaderNode'+k) for k in ('TexBrick','MixRGB','MixRGB','Math'))
    link(nt.nodes['Texture Coordinate'].outputs['Object'],split.inputs[0])
    for k in (0,1):
        link(split.outputs[k],along.inputs[k])
    link(along.outputs[0],uv.inputs[0])
    link(split.outputs[2],uv.inputs[1])
    link(uv.outputs[0],brick.inputs['Vector'])
    brick.squash, brick.squash_frequency = .5, 2
    for socket,v in (('Scale',1.),('Brick Width',width),('Row Height',row),('Mortar Size',.075*row),('Mortar Smooth',.6),
                     ('Bias',-.25),('Color1',color('ffffff')),('Color2',color('b39388'))):
        brick.inputs[socket].default_value = v
    fired.blend_type, fired.inputs[0].default_value = 'MULTIPLY', .8
    link(shader.inputs['Base Color'].links[0].from_socket,fired.inputs[1])
    link(brick.outputs['Color'],fired.inputs[2])
    part.operation, part.inputs[1].default_value = 'MULTIPLY', share
    link(brick.outputs['Fac'],part.inputs[0])
    link(part.outputs[0],pointed.inputs[0])
    link(fired.outputs[0],pointed.inputs[1])
    pointed.inputs[2].default_value = color(joint)
    link(pointed.outputs[0],shader.inputs['Base Color'])


for name,tone,shade in (('Cegła','c97852','a35a3d'), ('Cegła jasna','dc9b6c','bb7a50'), ('Cegła ciemna','99513a','763e2b'),
                        ('Cegła stara','b37753','8c583f'), ('Cegła katedry','cf7e55','aa6042'), ('Cegła muru','be7a56','985a40')):
    cegła(name,tone,shade)
dachy = ('Dachówka','Dachówka ciemna','Dachówka jasna','Dachówka','Dachówka stara')
tynki = ('Tynk kremowy','Tynk ochra','Tynk róż','Tynk zielony','Tynk błękitny','Tynk biały','Tynk łososiowy','Tynk szary')
szyby = ('cool','smoke','honey','cool','curtain','cool','amber','smoke','cool','honey')


class Działka(city_parts):
    """Local axes inside a shared mesh: u along the front, v away from the viewer, w up. lean tips it over towards +u."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1., lean=0.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale
        self.lc, self.ls = cos(lean), sin(lean)

    def local(self, u, v, w=0.):
        x, d, z = self.at
        u, w = u*self.lc+w*self.ls, w*self.lc-u*self.ls
        return x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w

    def point(self, u, v, w=0.):
        p = self.local(u,v,w)
        return self.into.point(*p) if isinstance(self.into,Działka) else p

    def add(self, vs, fs, m):
        self.into.add([self.local(*v) for v in vs],fs,m)


def smooth(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def miasto(u, v):
    """From the axes of the old town, u along the river wall and v inland, to the scene."""
    return u*cos(OŚ)-v*sin(OŚ), -12.6+u*sin(OŚ)+v*cos(OŚ)


def w_murach(x, d, margin=0.):
    """Inside the block of the old town that is modelled house by house."""
    u, v = x*cos(OŚ)+(d+12.6)*sin(OŚ), (d+12.6)*cos(OŚ)-x*sin(OŚ)
    return -7.4-margin < u < 16.8+margin and -3.4-margin < v < 15.6+margin


class Linia:
    """A smooth line through (x, d) points. at(s, o) lies s metres along it and o metres to its left."""
    def __init__(self, points, step=.5):
        way = np.array(bd._walk(points,step))
        self.p, self.t = way[:,:2], way[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])

    def at(self, s, o=0.):
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def przy(self, x):
        """The station at x, for a line that starts out from left to right."""
        n = int(np.argmax(self.p[:,0] >= x)) or len(self.p)-1
        return float(self.s[n])

    def od(self, x, d):
        """The signed distance from the line, positive on its left. Takes numbers or arrays."""
        q, a, b = np.stack([np.ravel(x),np.ravel(d)],1).astype(float), self.p[:-1], np.diff(self.p,axis=0)
        out = []
        for part in np.array_split(q,max(1,len(q)//3000)):
            r = part[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            away = r-t[:,:,None]*b
            far = np.hypot(away[:,:,0],away[:,:,1])
            k = far.argmin(1)
            i = np.arange(len(part))
            out.append(far[i,k]*np.where(b[k,0]*r[i,k,1]-b[k,1]*r[i,k,0] >= 0,1.,-1.))
        out = np.concatenate(out)
        return float(out[0]) if np.ndim(x) == 0 else out.reshape(np.shape(x))


# The right bank with the town. Upstream, to the right, the river comes round the castle from the railway bridge.
brzeg = Linia([(-70.,-30.),(-40.,-24.4),(-24.,-21.),(-14.,-19.1),miasto(-9.,-3.4),miasto(13.4,-3.4),(16.4,-11.),(18.1,-7.),(18.5,1.),(18.,12.),
               (18.2,22.),(20.6,31.),(27.,38.),(38.,43.),(70.,50.)])
ostrogi = -11.4, 1.6, 13.6    # the groynes of the near bank


def lewy(x):
    """The water's edge of the near bank. Sand gathers beside the groynes, the river eats into the bays between them."""
    k = min(abs(x-g) for g in ostrogi)
    return -55.9+1.5*exp(-(k/1.9)**2)+.2*sin(1.1*x+.4)+.12*sin(2.7*x)


ławice = ((-5.6,-33.4,4.7,1.3,.1,.3),(-.4,-35.3,1.5,.5,.2,.2),(12.6,-37.6,4.4,1.45,.16,.42),(5.2,-31.6,1.7,.42,.12,.17),(-16.5,-47.5,3.2,1.,.05,.3))


def mielizna(x, d):
    """How near the closest sandbank lies: 1 on its edge at mean water, less on the sand."""
    best = 9.
    for a,b,l,w,turn,_ in ławice:
        u, v = (x-a)*cos(turn)+(d-b)*sin(turn), (d-b)*cos(turn)-(x-a)*sin(turn)
        t = atan2(v/w,u/l)
        best = min(best,hypot(u/l,v/w)/(1+.13*sin(2*t+a)+.08*sin(5*t+2*b)))
    return best


# --- The river ------------------------------------------------------------------------------------------------------------

group('09  •  Wisła')


def fala(x, d):
    t = .6*sin(.52*d+.7*x)+.5*sin(.7*x-.35*d)
    return .017*sin(.5*x+1.6*d+t)+.01*cos(1.4*x-2.7*d+.7*t)+.005*sin(4.9*d+1.3*x+t)


def rzeka():
    """One sheet for the whole river, cut out where the banks cover it. It keeps the depth of the shoals in an attribute."""
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .03
    shader = nt.nodes['Principled BSDF']
    shader.inputs['Roughness'].default_value = .09
    ramp = shader.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = color('275163'), color('6fa0a6')
    shoal, blend = nt.nodes.new('ShaderNodeAttribute'), nt.nodes.new('ShaderNodeMixRGB')
    shoal.attribute_name = 'Płycizna'
    nt.links.new(shoal.outputs['Fac'],blend.inputs[0])
    nt.links.new(ramp.outputs[0],blend.inputs[1])
    blend.inputs[2].default_value = color('c2b184')
    nt.links.new(blend.outputs[0],shader.inputs['Base Color'])
    xs, ds = np.arange(-46.,46.1,.5), np.concatenate([np.arange(-90.,-8.,.36),np.arange(-8.,52.,.8)])
    x, d = np.meshgrid((xs[1:]+xs[:-1])/2,(ds[1:]+ds[:-1])/2,indexing='ij')
    lens = bd.Lens()
    reach = np.array([lens.reach(max(q,-80.))+2. for q in d[0]])
    keep = (brzeg.od(x,d) < .9) & (d > np.vectorize(lewy)(x)-1.) & (np.abs(x) < reach)
    index, vs, fs = {}, [], []
    def corner(i, j):
        if (i,j) not in index:
            index[i,j] = len(vs)
            vs.append((float(xs[i]),float(ds[j])))
        return index[i,j]
    for i,j in zip(*np.nonzero(keep)):
        fs.append(tuple(corner(*q) for q in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))))
    sheet = mesh('Wisła',[xyz(x,d,WODA+fala(x,d)) for x,d in vs],fs,'Fjord',True)
    shallow = [max(.9*smooth((1.75-mielizna(x,d))/.85),.8*smooth(1-(d-lewy(x))/2.6)) for x,d in vs]
    sheet.data.attributes.new('Płycizna','FLOAT','POINT').data.foreach_set('value',shallow)
    # Far upstream the air lies over the water.
    bd._fade(material('Fjord'),(4.,0.,46.,.3),.1)


rzeka()
for k,(a,b,l,w,turn,h) in enumerate(ławice):
    def piach(i, j):
        r, t = 1.3*i/12, tau*j/54
        q = r*(1+.13*sin(2*t+a)+.08*sin(5*t+2*b))
        u, v = l*q*cos(t), w*q*sin(t)
        x, d = a+u*cos(turn)-v*sin(turn), b+u*sin(turn)+v*cos(turn)
        return xyz(x,d,WODA+h*(1-r*r)+.02*sin(3.1*u+k)*sin(4.3*v)*(1-r*r))
    grid_mesh('Fine shingle',12,54,piach,'Piasek')


# --- The banks ------------------------------------------------------------------------------------------------------------

group('10  •  Bulwar Filadelfijski')


def pas(name, line, s0, s1, profile, m, step=.7):
    """Sweep a section of (offset, height) points along a line. Heights may be functions of the station."""
    n = max(2,round((s1-s0)/step))
    def vertex(i, j):
        s = s0+(s1-s0)*i/n
        o, z = profile[j]
        x, d, _ = line.at(s,o)
        return xyz(x,d,z(s) if callable(z) else z)
    return grid_mesh(name,n,len(profile)-1,vertex,m)


lewa, prawa = brzeg.przy(miasto(-8.,-3.4)[0]), brzeg.przy(miasto(13.6,-3.4)[0])
koniec, pół = brzeg.s[-1], prawa+15.
for near,far in (('Trawa','Trawa dalsza'),('Żwir','Żwir dalszy')):
    surface(far,*(('8a9d55',.8,0,('688340',(2.2,2.4,2.9),.014)) if near == 'Trawa' else ('cfbd9b',.8,0,('ab9774',(2.2,2.4,2.9),.014))))
    bd._fade(material(far),(4.,.02,50.,.34),.1)
skarpa = [(-1.2,-1.5),(-.3,-1.14),(.1,-.96),(.6,-.78),(1.3,-.5),(2.1,-.34),(2.9,-.3),(3.8,-.16),(4.8,-.07),(5.6,-.05)]
pas('Bank',brzeg,0.,lewa,skarpa[:-1]+[(5.6,-.06),(9.,-.06),(13.,-.07),(19.,-.08),(27.,-.09)],'Trawa')
pas('Shore',brzeg,prawa,pół,skarpa,'Trawa')
pas('Shore',brzeg,pół,koniec,skarpa,'Trawa dalsza')
pas('Towpath',brzeg,0.,lewa,[(2.2,-.32),(2.25,-.27),(2.95,-.25),(3.,-.3)],'Żwir')
pas('Towpath',brzeg,prawa,pół,[(2.2,-.32),(2.25,-.27),(2.95,-.25),(3.,-.3)],'Żwir')
pas('Towpath',brzeg,pół,koniec-6.,[(2.2,-.32),(2.25,-.27),(2.95,-.25),(3.,-.3)],'Żwir dalszy')


def płat(name, u0, u1, v0, v1, z, m, n=1.):
    """A level piece of ground on the axes of the old town."""
    a, b = max(1,round((u1-u0)/n)), max(1,round((v1-v0)/n))
    return grid_mesh(name,a,b,lambda i,j: xyz(*miasto(u0+(u1-u0)*i/a,v0+(v1-v0)*j/b),z),m)


płat('Road bed',-8.,13.6,-2.3,-.9,BULWAR,'Płyty')
p = city_parts()
fuga = Działka(p,*miasto(2.8,-.9),BULWAR-.01,OŚ)
fuga.block(0,0,.008,21.6,.07,.073,'Ciosy')
p.draw('Krawężnik bulwaru',0,0,0)
płat('Continuous park',-8.,13.6,-.9,.36,BULWAR+.03,'Trawa')
płat('Road bed',-7.1,12.3,1.,17.6,0.,'Bruk')
płat('Road bed',12.3,16.8,9.,17.6,0.,'Bruk')
p = city_parts()
for i in range(5):
    # Broad stone steps lead down to the river along the whole front.
    for k in range(9):
        u0, u1 = -8.+2.4*k, -8.+2.4*(k+1)
        q = Działka(p,*miasto((u0+u1)/2,-3.4+.22*(i+.5)+(.6 if i == 4 else 0.)),0.,OŚ)
        top = WODA+.1+(BULWAR-WODA-.1)*(i+1)/5+(.012 if i == 4 else 0.)
        # Each lower tread projects slightly at the two open ends.
        side = (4-i)*.013*((k == 8)-(k == 0))
        q.block(side/2,.3 if i < 4 else -.45,top-.3,u1-u0+abs(side),.9 if i < 4 else .5,.6,'Ciosy')
p.draw('Schody bulwaru',0,0,0)


# --- Brick Gothic ---------------------------------------------------------------------------------------------------------

group('11  •  Mury, bramy i Krzywa Wieża')


def ostry(w, h, n=4):
    """The outline of a lancet from its sill: two corners, then the head from right to left."""
    s = h-.866*w
    bok = [(w*cos(i*pi/3/n)-w/2,s+w*sin(i*pi/3/n)) for i in range(n+1)]
    return [(-w/2,0.),(w/2,0.),*bok,*((-u,z) for u,z in bok[-2::-1])]


def lancet(f, u, y, z, w, h, m, n=4):
    f.face([(u+a,y,z+b) for a,b in ostry(w,h,n)],m)


def arkada(f, y, u0, u1, z0, z1, n, w, h, m, gł=.08, dół=0., tło=None, szyba=None, słupki=1):
    """A layer of masonry with n pointed recesses, in front of the plane y+gł. tło is the finish at their back."""
    t = (u1-u0)/n
    osie = [u0+(i+.5)*t for i in range(n)]
    g = [u0,*(o+s*w/2 for o in osie for s in (-1,1)),u1]
    for a,b in zip(g[::2],g[1::2]):
        f.block((a+b)/2,y+gł/2,(z0+z1)/2,b-a,gł,z1-z0,m)
    łuk = ostry(w,h)[:1:-1]
    for i,o in enumerate(osie):
        if dół:
            f.block(o,y+gł/2,z0+dół/2,w,gł,dół,m)
        polygon(f,[(o+w/2,z1),(o-w/2,z1),*((o+u,z0+dół+z) for u,z in łuk)],y,gł,m)
        if tło:
            lancet(f,o,y+gł-.006,z0+dół,w,h,tło)
        if szyba:
            k = .1*w if tło else 0.
            lancet(f,o,y+gł-.014,z0+dół+k,w-2*k,h-2*k,szyba if isinstance(szyba,str) else szyba[i%len(szyba)])
            for j in range(słupki):
                f.block(o+((j+1)/(słupki+1)-.5)*w,y+gł-.03,z0+dół+.43*h,.05*w+.012,.03,.86*h,'Tynk blend')
    return osie


def gzyms(q, w, l, z, m='Tynk blend', out=.05, h=.07):
    """A string course round a block."""
    q.block(0,0,z,w+2*out,l+2*out,h,m)


def blanki(q, u0, u1, y, z, gr, m, w=.2, h=.2):
    """Battlements along a wall top."""
    n = max(1,round((u1-u0)/(1.9*w)))
    for i in range(n+1):
        u = u0+w/2+(u1-u0-w)*i/n
        q.block(u,y,z+h/2,w,gr,h,m)
        q.block(u,y,z+h+.015,w+.04,gr+.05,.04,'Dachówka ciemna')


def zęby(q, w, z, rise, n, y, gr, m, okap='Tynk blend', over=.06, u0=0., sterczyny=False, wnęki=0):
    """A crow-stepped gable on a wall of width w. sterczyny sets a pinnacle on every step, wnęki puts lancets between them."""
    a, s = w/2, w/2/n
    bok = [(a-s*k,z+rise*(k+t)/n+(over if t else over*(k > 0))) for k in range(n) for t in (0,1)]
    polygon(q,[(u0+u,h) for u,h in ((-a,z),*bok,*((-u,h) for u,h in bok[:0:-1]))],y,gr,m)
    for k in range(n):
        top = z+rise*(k+1)/n+over
        for t in (-1,1) if k < n-1 else (0,):
            u = u0+t*(a-s*(k+.5))
            q.block(u,y+gr/2,top+.018,(s if t else 2*s)+.04,gr+.06,.045,okap)
            if sterczyny:
                r = min(.3*s,.09)
                q.block(u,y+gr/2,top+.04+1.5*r,2*r,2*r,3.2*r,m)
                lathe(q,u,y+gr/2,[(top+4.2*r,1.7*r),(top+7.4*r,.02)],'Dachówka ciemna',4,pi/4)
            if wnęki and k < n:
                h = rise*(k+1)/n*(.86 if t else .8)
                b = min(.5*s if t else s,.16)
                if h > 1.6*b:
                    lancet(q,u,y-.012,z+.03,b+.05,h+.03,'Cegła ciemna')
                    lancet(q,u,y-.02,z+.05,b,h,'Tynk blend')


def spad(q, w, l, h, rise, m, wall=None, okap=.07, wzdłuż=False, listwa='Drewno'):
    """A saddle roof over a body of w x l whose eaves are at h. The ridge runs away from the front, or along it."""
    r = Działka(q,0.,0.,0.,pi/2) if wzdłuż else q
    if wzdłuż:
        w, l = l, w
    a, b, k = w/2, l/2, 2*rise/w
    A, e = a+okap, h-k*okap
    for t in (-1,1):
        r.face([(t*A,t*-b,e),(t*A,t*b,e),(0,t*b,h+rise),(0,t*-b,h+rise)],m)
        if wall:
            r.face([(t*-a,t*b,h),(t*a,t*b,h),(0,t*b,h+rise)][::-t],wall)
        r.block(t*A,0,e+.01,.05,l,.05,listwa)
    r.block(0,0,h+rise+.01,.1,l,.06,m)


def mur(p, u0, u1, h=1.32, korona='blanki'):
    """A stretch of the river wall, from the boulevard up."""
    q, w = Działka(p,*miasto((u0+u1)/2,.18),0.,OŚ), u1-u0
    q.block(0,0,(h+BULWAR)/2-.1,w,.36,h-BULWAR+.2,'Cegła muru')
    q.block(0,-.02,BULWAR+.1,w,.38,.3,'Otoczaki')
    n = max(1,round(w/.62))
    for i in range(n):
        u = (i+.5)*w/n-w/2
        if i%2:
            q.face([(u-.03,-.187,.62*h),(u+.03,-.187,.62*h),(u+.03,-.187,.86*h),(u-.03,-.187,.86*h)],'reveal')
        elif korona == 'blanki':
            lancet(q,u,-.187,.12,.28,.62*h,'Cegła ciemna')
            lancet(q,u,-.193,.15,.2,.52*h,'Cegła stara')
    q.block(0,-.01,h-.12,w,.44,.05,'Cegła jasna')
    if korona == 'blanki':
        blanki(q,-w/2,w/2,-.08,h,.2,'Cegła muru')
    else:
        q.face([(-w/2,-.27,h-.05),(w/2,-.27,h-.05),(w/2,.08,h+.2),(-w/2,.08,h+.2)],'Dachówka stara')
        q.face([(-w/2,.08,h+.2),(w/2,.08,h+.2),(w/2,.27,h),(-w/2,.27,h)],'Dachówka stara')


def brama(q, w, l, h, ow, oh, wnęki, m, *, szer=.2, do=.72):
    """A gatehouse with an open passage, and a stage of plastered recesses above it. Its foot is on the boulevard."""
    b, z1, y = (w-ow)/2, BULWAR+oh+.24, -l/2
    q.face([(-ow/2,y-.5,BULWAR+.04),(ow/2,y-.5,BULWAR+.04),(ow/2,do,.012),(-ow/2,do,.012)],'Bruk')
    for s in (-1,1):
        q.block(s*(ow+b)/2,.04,(z1+BULWAR)/2-.1,b,l-.08,z1-BULWAR+.2,m)
        q.block(s*(ow+b)/2,-.03,BULWAR+.12,b+.06,l+.06,.34,'Otoczaki')
        q.face([(s*w/2-s*.02,y-.002,BULWAR+.3),(s*w/2-s*.02,y-.002,BULWAR+.31),(s*w/2-s*.03,y-.002,BULWAR+.31)],m)
    polygon(q,[(ow/2,z1),(-ow/2,z1),*((u,BULWAR+z) for u,z in ostry(ow,oh,6)[:1:-1])],y,l,m)
    for k,(r,gł) in enumerate(((.1,.07),(.2,.035))):
        # Two orders of moulded brick round the arch.
        out, inn = ostry(ow+2*r,oh+r,6)[1:]+[(-(ow/2+r),0.)], ostry(ow+2*r-.16,oh+r-.08,6)[1:]+[(-(ow/2+r-.08),0.)]
        for (a,b_),(c,e),(f,g),(i,j) in zip(out,out[1:],inn,inn[1:]):
            q.add([(u,v,BULWAR+z) for v in (y-gł,y) for u,z in ((f,g),(a,b_),(c,e),(i,j))],[(0,1,2,3),(1,5,6,2),(0,3,7,4)],'Cegła jasna' if k else 'Cegła ciemna')
    q.block(0,.04,(z1+h)/2,w,l-.08,h-z1,m)
    q.block(0,y+.02,z1+.03,w+.04,.12,.07,'Cegła jasna')
    arkada(q,y-.04,-w/2,w/2,z1+.06,h-.12,wnęki,szer,h-z1-.36,m,.08,.07,'Tynk blend')
    gzyms(q,w,l,h-.06,'Cegła jasna',.06,.1)


def krzywa_wieża(p):
    """The Leaning Tower. Its foot gave way on the clay. It leans to the left here so that one sees it."""
    q = Działka(p,*miasto(-6.25,.35),BULWAR-.1,OŚ,1.,-.105)
    w, h = 1.22, 3.45
    q.block(0,0,h/2-.2,w,w,h+.4,'Cegła katedry')
    q.block(0,0,.2,w+.06,w+.06,.5,'Otoczaki')
    for k in (0,3):
        f = Działka(q,0,0,0,k*pi/2)
        arkada(f,-w/2-.05,-w/2,w/2,.5,2.2,2,.3,1.35,'Cegła katedry',.06,.14,'Cegła ciemna')
        for u in (-.26,.26):
            okno(f,u,-w/2-.012,2.4,.18,.3,'Tynk blend',2)
        okno(f,0,-w/2-.012,2.95,.18,.26,'Tynk blend',2)
        f.block(0,-w/2-.03,2.27,w+.08,.09,.07,'Tynk blend')
    q.block(0,0,h+.02,w+.12,w+.12,.09,'Cegła jasna')
    r = w/2+.1
    rings(q,[[(-r,-r,h+.06),(r,-r,h+.06),(r,r,h+.06),(-r,r,h+.06)],[(-.05,-.05,h+.86),(.05,-.05,h+.86),(.05,.05,h+.86),(-.05,.05,h+.86)]],'Dachówka')


def okno(f, u, y, z, w, h, rama, fein=1, szyba=None):
    """A window on the wall v = y. fein = 2 adds the sill and the bars."""
    k = .034
    f.face([(u+a*(w/2+k),y-.012,z+b) for a,b in ((-1,-k),(1,-k),(1,h+k),(-1,h+k))],rama)
    f.face([(u+a*w/2,y-.022,z+b) for a,b in ((-1,0),(1,0),(1,h),(-1,h))],szyba or los.choice(szyby))
    if fein > 1:
        f.block(u,y-.04,z-.055,w+.14,.08,.04,rama)
        f.block(u,y-.028,z+h/2,.024,.014,h,rama)
        f.block(u,y-.026,z+.62*h,w,.012,.024,rama)


# Along the wall: Leaning Tower, Monastery Gate, Sailors' Gate and Bridge Gate, then the castle.
KLASZTORNA, ŻEGLARSKA, MOSTOWA = -4.05, -1.1, 7.75
p = city_parts()
for u0,u1,korona in ((-7.1,-6.75,'blanki'),(-5.75,-4.75,'daszek'),(-3.35,-2.2,'blanki'),(0.,3.4,'daszek'),(3.4,6.7,'blanki'),(8.8,11.6,'blanki')):
    mur(p,u0,u1,1.32,korona)
krzywa_wieża(p)
q = Działka(p,*miasto(KLASZTORNA,.3),0.,OŚ)
brama(q,1.42,.95,2.2,.62,1.22,3,'Cegła',szer=.24)
zęby(q,1.42,2.2,.62,3,-.47,.2,'Cegła','Cegła jasna',.03,sterczyny=True,wnęki=1)
spad(q,1.36,.9,2.2,.6,'Dachówka ciemna','Cegła')
q = Działka(p,*miasto(ŻEGLARSKA,.35),0.,OŚ)
brama(q,2.2,1.1,2.05,.86,1.36,6,'Cegła jasna',szer=.2)
blanki(q,-1.1,1.1,-.46,2.05,.18,'Cegła jasna',.22,.22)
blanki(Działka(q,0,0,0,-pi/2),-.55,.55,-1.01,2.05,.18,'Cegła jasna',.22,.22)
spad(q,1.9,.7,2.04,.42,'Dachówka stara',okap=0.,wzdłuż=True)
for s in (-1,1):
    lathe(q,s*1.08,-.5,[(BULWAR-.1,.17),(2.5,.17),(2.54,.21),(2.62,.21),(3.05,.02)],'Cegła',8,pi/8)


def zaokrąglony(w, l, r, z, n=5):
    """A ring with rounded corners, as the Bridge Gate has them."""
    ring = []
    for k,(i,j) in enumerate(((1,-1),(1,1),(-1,1),(-1,-1))):
        for m in range(n+1):
            a = -pi/2+k*pi/2+m*pi/2/n
            ring.append((i*(w/2-r)+r*cos(a),j*(l/2-r)+r*sin(a),z))
    return ring


q = Działka(p,*miasto(MOSTOWA,.42),0.,OŚ)
w, l, r = 2.05,1.5,.42
rings(q,[zaokrąglony(w+k,l+k,r+k/2,z) for z,k in ((BULWAR-.1,.1),(BULWAR+.3,.08),(BULWAR+.32,0.),(2.3,0.))],'Cegła katedry')
for z,k,h in ((1.42,.08,.07),(2.02,.09,.07),(2.3,.16,.1)):
    rings(q,[zaokrąglony(w+e*k,l+e*k,r+e*k/2,t) for t,e in ((z,0),(z+.02,1),(z+h,1),(z+h+.02,0))],'Cegła jasna')
lancet(q,0,-l/2-.02,BULWAR,1.02,1.72,'Cegła ciemna',6)
lancet(q,0,-l/2-.03,BULWAR,.86,1.58,'Cegła jasna',6)
lancet(q,0,-l/2-.04,BULWAR,.72,1.42,'reveal',6)
q.block(0,-l/2-.05,BULWAR+.5,.5,.02,.9,'honey')
for u in (-.36,0.,.36):
    lancet(q,u,-l/2-.02,1.56,.2,.42,'Tynk blend')
for i in range(20):
    # Battlements that follow the round corners.
    ring = zaokrąglony(w+.1,l+.1,r+.05,2.42,5)
    x, y, z = ring[(i*6//5)%24]
    q.block(x*.97,y*.97,2.52,.17,.17,.24,'Cegła katedry')
rings(q,[zaokrąglony(w-.3,l-.3,.3,2.4),zaokrąglony(.7,.1,.04,2.98)],'Dachówka')
p.draw('Mury miejskie i bramy',0,0,0)


# --- The cathedral of the two Saints John ---------------------------------------------------------------------------------

group('12  •  Katedra Świętych Janów')
KATEDRA = .8,10.            # the middle of the tower on the axes of the old town


def zegar(f, y, z, r):
    """The raftsmen's clock on the river side, with its single hand, the finger of God."""
    def koło(a, b, out, m, n=40):
        for i in range(n):
            t, s = tau*i/n, tau*(i+1)/n
            pts = [(k*sin(e),out,z+k*cos(e)) for k,e in ((a,s),(a,t),(b,t),(b,s))]
            f.face(pts if a else pts[1:],m)
    koło(.9*r,1.1*r,y-.03,'Złoto')
    koło(0.,.93*r,y-.02,'Tynk biały')
    koło(.56*r,.6*r,y-.026,'Złoto')
    for i in range(24):
        t = tau*i/24
        k, h = .76*r, (.2 if i%2 == 0 else .11)*r
        a, b = (sin(t),cos(t)), (cos(t)*.034*r,-sin(t)*.034*r)
        f.face([(a[0]*(k+e*h/2)+g*b[0],y-.028,z+a[1]*(k+e*h/2)+g*b[1]) for e,g in ((-1,-1),(-1,1),(1,1),(1,-1))][::-1],'Żelazo')
    # A gilded cuff ends in a dark hand. Keep the two fingers legible
    # against the pale dial even at the scale of the first tab.
    t = -2.2
    def hand(e,g,out):
        return r*(sin(t)*e+cos(t)*g),y-out,z+r*(cos(t)*e-sin(t)*g)
    def stroke(a,b,c,d,m,out=.042):
        f.face([hand(e,g,out) for e,g in ((a,-c),(a,c),(b,d),(b,-d))],m)
    stroke(-.29,.45,.05,.06,'Żelazo')
    stroke(.403,.532,.109,.074,'Złoto',.048)
    stroke(.516,.685,.071,.103,'Żelazo',.052)
    for i in (-1,1):
        f.tube(hand(.62,i*.046,.056),hand(.895 if i < 0 else .833,i*.047,.056),
               .032*r,'Żelazo',.019*r,n=5)
    f.tube((0,y-.04,z),(0,y-.085,z),.087*r,'Złoto',n=12)


def przypora(f, u, y, w, h1, h2, d1, d2, m):
    """A buttress in two steps with tiled weatherings."""
    for h0,h,dep in ((0.,h1,d1),(h1,h2,d2)):
        f.block(u,y-dep/2,(h0+h)/2,w,dep,h-h0,m)
        t = d2 if h == h1 else 0.
        f.add([(u+i*(w/2+.02),y-j,z) for i in (-1,1) for j,z in ((dep+.03,h-.02),(t,h-.02),(t,h+.75*(dep-t)))],
              [(0,3,5,2),(0,2,1),(3,4,5)],'Dachówka ciemna')


def katedra(p):
    q, m = Działka(p,*miasto(*KATEDRA),0.,OŚ), 'Cegła katedry'
    a, h = 1.36, 9.1
    # The tower: a solid core, and in front of it four stages of brickwork with deep recesses.
    q.block(0,0,h/2-.2,2*a-.16,2*a-.16,h+.4,m)
    q.block(0,0,.2,2*a+.14,2*a+.14,.5,'Otoczaki')
    for k in (0,3,1):
        f = Działka(q,0,0,0,k*pi/2)
        b = a if k%2 == 0 else a-.08
        arkada(f,-a,-b,b,0.,2.5,1 if k == 3 else 2,.5 if k == 3 else .42,1.9,m,.08,.3,'Cegła ciemna','smoke',1)
        arkada(f,-a,-b,b,2.5,4.62,3,.44,1.72,m,.08,.18,'Tynk blend')
        if k == 0:
            f.block(0,-a+.04,5.72,2*b,.08,2.2,m)
            for s in (-1,1):
                for z in (4.86,5.76):
                    lancet(f,s*1.03,-a-.012,z,.2,.72,'Tynk blend')
            zegar(f,-a-.02,5.74,.72)
        else:
            arkada(f,-a,-b,b,4.62,6.82,3,.44,1.8,m,.08,.18,'Tynk blend')
        arkada(f,-a,-b,b,6.82,h-.3,3,.5,1.5,m,.08,.16,'Tynk blend',('reveal','smoke','reveal'),1)
        for s in (-1,1):
            f.block(s*(a-.09),-a-.035,h/2,.22,.09,h-.06,m)
        for z in (2.5,4.62,6.82):
            f.block(0,-a-.045,z,2*a+.1,.11,.08,'Cegła jasna')
            f.block(0,-a-.02,z-.1,2*a+.04,.06,.07,'Tynk blend')
        for i in range(13):
            # A frieze of small arches under the parapet.
            f.block((i-6)*.21,-a-.05,h-.24,.07,.1,.16,m)
            # Infill above the lancets prevents a row of holes where the
            # shaded tower core drops out of the mobile mesh.
            f.block((i-6)*.21,-a+.018,h-.219,.21,.044,.183,m)
    gzyms(q,2*a,2*a,h-.1,'Cegła jasna',.1,.12)
    for k in range(4):
        f = Działka(q,0,0,0,k*pi/2)
        e = a+.05 if k%2 == 0 else a-.17
        f.block(0,-a+.06,h+.1,2*e,.2,.3,m)
        blanki(f,-e+(0. if k%2 == 0 else .12),e-(0. if k%2 == 0 else .12),-a+.06,h+.24,.2,m,.24,.17)
    r = a-.06
    rings(q,[[(-r,-r,h+.12),(r,-r,h+.12),(r,r,h+.12),(-r,r,h+.12)],[(-.04,-.04,h+.92),(.04,-.04,h+.92),(.04,.04,h+.92),(-.04,.04,h+.92)]],'Dachówka katedry')
    lathe(q,0,0,[(h+.86,.03),(h+.96,.1),(h+1.05,.1),(h+1.14,.025),(h+1.5,.012)],'Złoto',8)
    # The nave: three aisles of one height under a single long roof.
    u0, u1, b, okap, kalenica = a-.05, a+4.95, 2.2, 4.7, 7.55
    n = 4
    mid, long = (u0+u1)/2, u1-u0
    q.block(mid,0,okap/2-.2,long,2*b-.2,okap+.4,m)
    for s in (0,2):
        f = Działka(q,mid if s == 0 else mid,0,0,s*pi/2)
        arkada(f,-b,-long/2,long/2,2.3,okap,n,.66,1.98,m,.1,.24,None,('cool','smoke','cool','honey'),2)
        f.block(0,-b-.03,okap-.22,long+.02,.12,.12,'Cegła jasna')
        f.block(0,-b-.01,okap-.33,long,.06,.06,'Tynk blend')
        for i in range(n+1):
            przypora(f,-long/2+long*i/n+(.1 if i == 0 else -.1 if i == n else 0.),-b,.24,2.5,4.2,.82,.34,m)
        # The chapels between the buttresses.
        f.block(0,-b-.29,1.06,long-.04,.62,2.12,m)
        for i in range(n):
            u = -long/2+long*(i+.5)/n
            lancet(f,u,-b-.612,.62,.62,1.32,'Cegła jasna')
            lancet(f,u,-b-.624,.68,.5,1.18,('cool','honey','smoke','cool')[i])
            for t in (-.085,.085):
                f.block(u+t,-b-.635,1.16,.026,.024,.96,'Tynk blend')
        f.face([(-long/2,-b-.68,2.06),(long/2,-b-.68,2.06),(long/2,-b,2.62),(-long/2,-b,2.62)],'Dachówka katedry')
        f.block(0,-b-.64,2.04,long,.08,.07,'Cegła jasna')
    r = Działka(q,mid,0.)
    spad(r,long-.2,2*b,okap,kalenica-okap,'Dachówka katedry',okap=.12,wzdłuż=True,listwa='Cegła ciemna')
    for s,wall in ((-1,m),(1,m)):
        zęby(Działka(q,u0 if s < 0 else u1,0.,0.,-pi/2 if s < 0 else pi/2),2*b,okap,kalenica-okap+.12,6,-.02,.22,wall,'Cegła jasna',.1,sterczyny=s > 0)
    for j,(z,cnt) in enumerate(((5.35,5),(6.3,4))):
        # Little lucarnes ventilate the loft.
        k = (kalenica-okap)/b
        for i in range(cnt):
            u = u0+.55+(long-1.1)*(i+.5*(j+1 if j else 1)-(0. if j == 0 else .5))/cnt
            v = -b+(z-okap)/k
            lukarna(q,u,v,z,.26,.18,.2,k,'Dachówka ciemna')
    # The older, lower choir with its straight end.
    c, long2, o2, k2 = 1.36, 2.55, 3.85, 5.9
    mid2 = u1+long2/2
    q.block(mid2,0,o2/2-.2,long2,2*c-.16,o2+.4,m)
    for s in (0,2):
        f = Działka(q,mid2,0,0,s*pi/2)
        arkada(f,-c,-long2/2,long2/2,.9,o2,3,.46,2.3,m,.08,.36,None,('cool','smoke','cool'),1)
        f.block(0,-c+.04,.45,long2,.08,.9,m)
        f.block(0,-c-.03,o2-.22,long2,.12,.12,'Cegła jasna')
        for i in range(4):
            przypora(f,-long2/2+long2*i/3-(.12 if i == 3 else 0.),-c,.2,1.9,3.3,.5,.24,m)
    r = Działka(q,mid2,0.)
    spad(r,long2-.15,2*c,o2,k2-o2,'Dachówka katedry',okap=.1,wzdłuż=True,listwa='Cegła ciemna')
    f = Działka(q,u1+long2,0.,0.,pi/2)
    f.block(0,.06,o2/2,2*c+.06,.2,o2,m)
    zęby(f,2*c+.06,o2,k2-o2+.1,5,-.04,.2,m,'Cegła jasna',.08,sterczyny=True,wnęki=1)
    # A low sacristy with a pent roof leans against the choir.
    q.block(mid2+.1,-c-.55,.75,1.5,.9,1.5,'Cegła jasna')
    q.face([(mid2-.72,-c-1.08,1.44),(mid2+.92,-c-1.08,1.44),(mid2+.92,-c-.05,1.95),(mid2-.72,-c-.05,1.95)],'Dachówka')
    for i in range(3):
        okno(q,mid2-.35+.45*i,-c-1.,.62,.16,.42,'Tynk biały',1)


def lukarna(q, u, v, z, w, f, d, k, dach, wall='Drewno', szyba='reveal'):
    """A gabled dormer whose front stands at v, on a slope of pitch k."""
    back, crest = v+f/k, f+.5*w
    far = v+crest/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+crest),(u-w/2,v,z+f)],wall)
    q.face([(u-.3*w,v-.012,z+.03),(u+.3*w,v-.012,z+.03),(u+.3*w,v-.012,z+.9*f),(u-.3*w,v-.012,z+.9*f)],szyba)
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wall)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wall)
    e, o = w/2+.04, z+f-.035
    q.face([(u+e,v-.05,o),(u+e,back,o),(u,far,z+crest+.02),(u,v-.05,z+crest+.02)],dach)
    q.face([(u,v-.05,z+crest+.02),(u,far,z+crest+.02),(u-e,back,o),(u-e,v-.05,o)],dach)


p = city_parts()
katedra(p)
p.draw('Katedra Świętych Janów',0,0,0)


# --- Burghers' houses and granaries ---------------------------------------------------------------------------------------

group('13  •  Domy i spichrze')


def falisty(a, r):
    """The outline of a baroque gable of half width a, from its right foot to its left."""
    bok = [(a,0.),(a,.1*r)]+[(a+.38*a*cos(t),.5*r+.4*r*sin(t)) for t in (-pi/2-pi/2*i/4 for i in range(1,5))]
    bok += [(.68*a,.5*r),(.68*a,.57*r)]+[(.66*a+.3*a*cos(t),.86*r+.28*r*sin(t)) for t in (-pi/2-pi/2*i/4 for i in range(1,5))]
    bok += [(.42*a,.86*r),(.42*a,.91*r)]+[(.4*a*cos(t),.91*r+.17*r*sin(t)) for t in (pi/2*i/4 for i in range(1,5))]
    return bok+[(-u,z) for u,z in bok[-2::-1]]


def komin(q, u, v, z0, z1, m='Cegła ciemna'):
    q.block(u,v,(z0+z1)/2,.17,.22,z1-z0,m)
    q.block(u,v,z1,.23,.28,.05,'Tynk blend')
    for s in (-1,1):
        q.vertical(u,v+.06*s,z1+.02,z1+.12,.035,'Dachówka',.03,6)


def dom(p, u, v, w, l, h, rise, wall, roof, gable, *, od=1.1, bok=False, n=0, trim='Tynk blend', rama='Tynk biały', z=0., drzwi=False, at=None, turn=OŚ):
    """A town house whose front stands at v. Everything below od is hidden by the houses or walls in front."""
    x, d = at or miasto(u+w/2,v+l/2)
    q, y = Działka(p,x,d,z,turn), -l/2
    m = 'Tynk blend' if wall.startswith('Cegła') else trim
    q.block(0,0,h/2-.15,w,l,h+.3,wall)
    n = n or max(2,round(w/.4))
    ww, step = min(.21,.5*w/n), .56
    def piętra(f, y, w, n, ładnie=2, od=od):
        top = h-.17
        while top-.36 > od:
            for i in range(n):
                a = -w/2+.05+(i+.5)*(w-.1)/n
                okno(f,a,y,top-.36,ww,.36,rama,ładnie)
                if m == trim and ładnie > 1 and top > h-.3:
                    f.block(a,y-.03,top+.055,ww+.12,.07,.035,trim)
            top -= step
            if top > od and ładnie > 1:
                f.block(0,y-.015,top+.1,w,.04,.045,trim)
    piętra(q,y,w,n)
    if bok:
        piętra(Działka(q,0,0,0,-pi/2),-w/2,l,max(2,round(l/.5)),od=.2 if u < -6.5 else od)
    q.block(0,y-.02,h-.03,w+.03,.09,.08,trim)
    if not wall.startswith('Cegła'):
        for s in (-1,1):
            q.block(s*(w/2-.045),y-.012,(h+od)/2,.09,.03,h-od,trim)
    if gable == 'kalenica':
        spad(q,w,l,h,rise,roof,wall,wzdłuż=True)
        k, c = 2*rise/l, max(1,round(w/.62))
        for i in range(c):
            lukarna(q,-w/2+(i+.5)*w/c,y+.24,h+.24*k,.27,.25,.2,k,roof,wall,los.choice(szyby))
        komin(q,los.choice((-.3,.3))*w,.12,h+.6*rise,h+rise+.32)
        return q
    spad(q,w,l,h,rise*(.8 if gable == 'fala' else .94),roof,wall)
    if gable == 'schodki' or gable == 'gotyk':
        zęby(q,w+.04,h,rise,4 if w > 1.1 else 3,y-.03,.17,wall,trim,.05,sterczyny=gable == 'gotyk',wnęki=gable == 'gotyk')
        if gable == 'schodki':
            for a,e in ((-.17*w,.1*rise),(.17*w,.1*rise),(0.,.5*rise)):
                okno(q,a,y-.035,h+e+.02,.8*ww,.26,rama,1)
    elif gable == 'fala':
        polygon(q,[(a,h+b) for a,b in falisty(w/2+.02,rise)],y-.04,.15,wall)
        obrys = falisty(w/2+.03,rise+.02)
        for (a,b),(c,e) in zip(obrys,obrys[1:]):
            # The white edge that follows the curve.
            q.add([(a,y-.075,h+b),(a,y+.12,h+b),(c,y+.12,h+e),(c,y-.075,h+e)],[(0,1,2,3)],trim)
            f = .93
            q.face([(a,y-.075,h+b),(c,y-.075,h+e),(c*f,y-.075,h+e*f+.02),(a*f,y-.075,h+b*f+.02)],trim)
        okno(q,0,y-.045,h+.12*rise,1.1*ww,.34,rama,2)
        lathe(Działka(q,0,y-.05,h+.7*rise),0,0,[(-.07,.02),(0.,.08),(.07,.02)],trim,8)
    else:
        for s in (-1,1):
            # Plain verges of brick.
            q.add([(s*(w/2+.05),y-.05,h-.06),(s*(w/2+.05),y+.1,h-.06),(0,y+.1,h+rise+.03),(0,y-.05,h+rise+.03),
                   (s*(w/2-.03),y-.05,h-.08),(0,y-.05,h+rise-.07)],[(0,3,2,1)[::s],(0,4,5,3)[::s]],trim)
        for a,e in ((-.16*w,.1*rise),(.16*w,.1*rise),(0.,.46*rise)):
            okno(q,a,y,h+e+.02,.8*ww,.27,rama,1)
    komin(q,los.choice((-.24,.24))*w,los.uniform(-.1,.5),h+.35*rise,h+rise+.2)
    return q


def spichrz(p, u, v, w, l, h, rise, m='Cegła', roof='Dachówka', *, od=1.1, bok=False, z=0.):
    """A granary: thick brick walls, small openings, and loading doors one above the other under a hoist."""
    q, y = Działka(p,*miasto(u+w/2,v+l/2),z,OŚ), -l/2
    q.block(0,0,h/2-.15,w,l,h+.3,m)
    spad(q,w,l,h,.94*rise,roof,m)
    zęby(q,w+.05,h,rise,5,y-.03,.18,m,'Cegła jasna',.05,sterczyny=False,wnęki=1)
    def otwory(f, y, w, wrota):
        n = max(3,round(w/.42))|1
        top = h-.14
        while top-.26 > od-.1:
            for i in range(n):
                a = -w/2+(i+.5)*w/n
                if wrota and i == n//2:
                    arch(f,a,y-.012,top-.38,.3,.42,.08,'Cegła jasna',6)
                    arch(f,a,y-.022,top-.38,.24,.38,.06,'Drewno',6)
                    f.block(a,y-.03,top-.19,.02,.014,.36,'Drewno jasne')
                else:
                    arch(f,a,y-.012,top-.25,.24,.27,.07,'Cegła jasna',6)
                    arch(f,a,y-.02,top-.24,.17,.23,.05,'reveal' if los.random() < .75 else 'honey',6)
                    for s in (-1,1):
                        f.block(a+s*.13,y-.02,top-.14,.07,.03,.2,'Drewno')
            top -= .47
            f.block(0,y-.015,top+.07,w,.04,.045,'Cegła jasna')
    otwory(q,y,w,True)
    if bok:
        otwory(Działka(q,0,0,0,-pi/2),-w/2,l,False)
    q.block(0,y-.2,h+.62*rise,.06,.46,.07,'Drewno')
    q.face([(-.13,y-.44,h+.62*rise+.05),(0,y-.44,h+.62*rise+.15),(0,y,h+.62*rise+.15),(-.13,y,h+.62*rise+.05)],'Dachówka ciemna')
    q.face([(0,y-.44,h+.62*rise+.15),(.13,y-.44,h+.62*rise+.05),(.13,y,h+.62*rise+.05),(0,y,h+.62*rise+.15)],'Dachówka ciemna')
    q.tube((0,y-.4,h+.62*rise),(0,y-.4,h-.1),.008,'Żelazo',n=3)
    return q


p = city_parts()
B, BJ, BC, BS = 'Cegła','Cegła jasna','Cegła ciemna','Cegła stara'
D, DC, DJ, DS = 'Dachówka','Dachówka ciemna','Dachówka jasna','Dachówka stara'
# First row, behind the river wall: u, width, height, rise, wall, roof, gable, side.
for u,v,w,l,h,rise,wall,roof,gable,bok in (
        (-6.95,1.15,1.32,1.9,2.05,1.0,'Tynk ochra',DC,'kalenica',True), (-5.6,.62,.92,2.3,2.25,1.05,B,D,'schodki',False),
        (-3.66,.62,1.05,2.2,2.0,1.0,'Tynk róż',D,'fala',True), (-2.6,.62,1.05,2.2,1.85,.95,'Tynk kremowy',DC,'prosty',False),
        (.62,.62,1.2,2.2,2.05,1.1,'Tynk ochra',DJ,'fala',False), (1.84,.62,1.32,2.2,1.9,1.05,BS,D,'gotyk',False),
        (5.48,.62,.9,2.3,2.2,1.05,'Tynk zielony',DC,'prosty',False), (6.4,.62,.86,2.3,1.95,1.0,'Tynk kremowy',D,'fala',False),
        (8.3,.62,1.22,2.3,2.15,1.05,'Tynk róż',DC,'schodki',True), (9.56,.62,1.1,2.3,1.95,1.0,B,DJ,'prosty',False)):
    dom(p,u,v,w,l,h,rise,wall,roof,gable,bok=bok)
spichrz(p,-.66,.6,1.26,2.4,2.35,1.25,B,D,bok=True)
spichrz(p,3.72,.6,1.72,2.5,2.62,1.45,BJ,DC,bok=True)
# The house of the brotherhood of Saint George, built against the wall near the castle.
q = dom(p,10.75,.3,1.45,2.6,2.3,1.5,'Cegła katedry',D,'gotyk',bok=False,n=3)
# Second row. The house of Copernicus shows its two high gables above the first one.
for u,v,w,l,h,rise,wall,roof,gable,bok in (
        (-6.95,3.95,1.25,2.1,1.95,1.05,B,D,'schodki',True), (-5.68,3.95,1.05,2.1,1.8,1.0,'Tynk biały',DC,'fala',False),
        (-3.62,3.9,1.02,2.2,2.1,1.55,'Cegła katedry',D,'gotyk',True), (-2.58,3.9,1.02,2.2,2.1,1.55,BJ,DC,'gotyk',False),
        (-.62,3.95,1.3,2.,1.6,.85,'Tynk róż',DJ,'kalenica',True), (.7,3.95,1.15,2.,1.5,.8,B,D,'prosty',False), (1.88,3.95,1.25,2.,1.55,.8,'Tynk kremowy',DC,'kalenica',False),
        (3.7,3.95,1.15,2.,1.5,.8,'Tynk łososiowy',D,'prosty',True), (4.88,3.95,1.2,2.,1.6,.8,BS,DJ,'kalenica',False), (6.1,3.95,1.1,2.,1.5,.85,'Tynk biały',D,'prosty',False),
        (8.3,3.95,1.2,2.1,1.9,1.05,B,D,'schodki',True), (9.55,3.95,1.15,2.1,1.8,1.,'Tynk ochra',DC,'prosty',False), (10.75,3.95,1.4,2.1,2.,1.,BS,D,'kalenica',False)):
    dom(p,u,v,w,l,h,rise,wall,roof,gable,bok=bok,od=1.35)
# The rows farther back, mostly roofs and gables from here.
for v0,wide,top in ((7.1,((-6.95,-4.5),(-3.62,-1.5),(10.5,12.3)),2.0),(10.35,((-6.95,-4.5),(-3.62,-1.2),(10.6,13.2),(13.9,16.6)),2.1),
                    (13.45,((-6.95,-4.5),(-3.62,-.2),(9.6,12.9),(13.6,16.6)),2.2)):
    for a,b in wide:
        n = round((b-a)/1.18)
        for i in range(n):
            w = (b-a)/n
            brick = los.random() < .5
            dom(p,a+i*w,v0+los.uniform(-.1,.1),w-.02,2.1,top+los.uniform(-.25,.35),los.uniform(.9,1.25),los.choice((B,BJ,BS)) if brick else los.choice(tynki),
                los.choice(dachy),los.choice(('schodki','gotyk','schodki','prosty') if brick else ('fala','kalenica','prosty','fala')),od=1.5,bok=i == 0)
p.draw('Domy Starego Miasta',0,0,0)


# --- The castle of the Teutonic Order -------------------------------------------------------------------------------------

group('14  •  Ruiny zamku krzyżackiego')


def teren(x, d):
    """The height of the grass round the castle: it follows the bank."""
    o = brzeg.od(x,d)
    return np.interp(o,*zip(*skarpa))+.03


zamek = np.array([[miasto(12.2+5.6*i/22,-3.+12.4*j/44) for j in range(45)] for i in range(23)])
wys = teren(zamek[:,:,0],zamek[:,:,1])
grid_mesh('Continuous park',22,44,lambda i,j: xyz(*zamek[i,j],float(wys[i,j])),'Trawa')


def na_trawie(u, v):
    x, d = miasto(u,v)
    return x, d, teren(x,d)


p = city_parts()
# The privy tower on its high arches is all that stands up to the eaves.
q = Działka(p,*na_trawie(15.1,2.2)[:2],-.1,OŚ+.12)
w, h = 1.35,2.75
q.block(0,0,h/2-.4,w,w,h+.8,'Cegła stara')
q.block(0,0,-.2,w+.12,w+.12,.7,'Otoczaki')
for k in (0,3):
    f = Działka(q,0,0,0,k*pi/2)
    arkada(f,-w/2-.07,-w/2,w/2,.2,2.05,2,.36,1.6,'Cegła stara',.08,.1,'Cegła ciemna')
    f.block(0,-w/2-.05,2.09,w+.1,.12,.07,'Cegła jasna')
    for u in (-.4,0.,.4):
        lancet(f,u,-w/2-.012,2.24,.17,.34,'Tynk blend')
        lancet(f,u,-w/2-.02,2.27,.11,.27,'reveal')
r = w/2+.09
rings(q,[[(-r,-r,h-.02),(r,-r,h-.02),(r,r,h-.02),(-r,r,h-.02)],[(-.3,-.03,h+.72),(.3,-.03,h+.72),(.3,.03,h+.72),(-.3,.03,h+.72)]],'Dachówka stara')
f = Działka(q,-w/2-1.35,.1,0.)                                     # the covered gallery to the castle
arkada(f,-.32,-1.35,1.35,-.1,1.5,3,.62,1.25,'Cegła stara',.62,0.)
f.block(0,0,1.62,2.7,.66,.5,'Cegła')
spad(f,2.72,.7,1.86,.3,'Dachówka stara','Cegła',wzdłuż=True)
for i in range(6):
    lancet(f,-1.1+.44*i,-.345,1.5,.12,.24,'reveal')
# Broken walls round the former courtyard.
for u,v,w,turn,hh in ((12.95,.5,1.5,.05,(1.15,.8,1.05,.5,.7)),(12.55,2.2,2.6,pi/2,(.9,1.5,1.75,1.1,1.3,.6,.9)),(14.1,4.6,2.9,0.,(1.7,1.95,1.3,1.6,1.,1.3,.7)),
                      (15.8,4.7,1.5,pi/2,(.4,.8,.55,.3)),(13.9,3.3,1.,.1,(.35,.5,.25))):
    x, d, z = na_trawie(u,v)
    f, n = Działka(p,x,d,z-.1,OŚ+turn), len(hh)
    for i,h in enumerate(hh):
        f.block(-w/2+(i+.5)*w/n,0,h/2,w/n+.01,.26,h,'Cegła stara')
        f.block(-w/2+(i+.5)*w/n+.04,0,h+.03,.6*w/n,.2,.1,'Cegła')
        if h > .85:
            lancet(f,-w/2+(i+.5)*w/n,-.142,.28,.17,.45,'Cegła ciemna')
p.draw('Ruiny zamku krzyżackiego',0,0,0)


# --- The road bridge ------------------------------------------------------------------------------------------------------

group('15  •  Most drogowy')
MOST, KU_NAM = (-8.3,-15.3), atan2(-.933,-.36)
JEZDNIA, FILARY = 1.35, (9.5,19.,28.5,38.)
most = Działka(None,*MOST,0.,KU_NAM)                   # u towards the viewer, v to the right in the picture


def mostowy(p):
    q, end = Działka(p,*MOST,0.,KU_NAM), 38.
    for u in FILARY:
        for z0,z1,k0,k1,m in ((-1.9,.46,1.14,1.,'Ciosy'),(.46,.6,1.14,1.14,'Granit'),(.6,1.02,.86,.86,'Ciosy')):
            rings(q,[[(u-.4*k,-1.05,z),(u-.18*k,-1.45*k,z),(u+.18*k,-1.45*k,z),(u+.4*k,-1.05,z),(u+.4*k,1.05,z),(u+.18*k,1.45*k,z),(u-.18*k,1.45*k,z),(u-.4*k,1.05,z)]
                     for z,k in ((z0,k0),(z1,k1))],m)
        for s in (-.86,.86):
            q.block(u,s,1.06,.3,.24,.12,'Żelazo')
    # The deck: carriageway, tram track in the middle, footways outside the trusses.
    mid, long = end/2-1., end+2.
    q.block(mid,0,JEZDNIA-.05,long,1.66,.1,'Asfalt')
    for s in (-1,1):
        q.block(mid,s*1.08,JEZDNIA-.02,long,.36,.06,'Płyty')
        q.block(mid,s*.86,JEZDNIA-.14,long,.1,.26,'Stal')
        q.block(mid,s*1.27,JEZDNIA-.07,long,.05,.14,'Stal')
        q.block(mid,s*.77,JEZDNIA+.02,long,.05,.07,'Płyty')
        for t in (.1,.32):
            q.block(mid,s*t,JEZDNIA+.006,long,.025,.012,'zinc')
        for t in (.045,.36):
            q.tube((-2.,s*1.27,JEZDNIA+t),(end,s*1.27,JEZDNIA+t),.013,'Stal',n=4)
        for k in range(int((end+2.)/.32)):
            q.block(-2.+.32*k,s*1.27,JEZDNIA+.17,.016,.016,.36,'Stal')
    for i in range(int(end/.95)):
        q.block(.3+.95*i,0,JEZDNIA-.18,.08,2.5,.12,'Stal')
    n = 10
    for a,b in zip((0.,)+FILARY,FILARY):
        # Each span has its own pair of trusses with a bowed upper chord.
        us = [a+.12+(b-a-.24)*i/n for i in range(n+1)]
        hs = [JEZDNIA+1.02+.78*sin(pi*i/n)**.85 for i in range(n+1)]
        for s in (-.86,.86):
            for i,(e,f,g,h) in enumerate(zip(us,us[1:],hs,hs[1:])):
                q.tube((e,s,g),(f,s,h),.06,'Stal',n=4)
                q.tube((e,s,JEZDNIA),(f,s,JEZDNIA),.045,'Stal',n=4)
                q.tube(*(((e,s,g),(f,s,JEZDNIA)) if i < n/2 else ((e,s,JEZDNIA),(f,s,h))),.034,'Stal',n=4)
                if i < n-1:
                    q.tube((f,s,JEZDNIA),(f,s,h),.03,'Stal',n=4)
        for i,(e,g) in enumerate(zip(us,hs)):
            q.tube((e,-.86,g),(e,.86,g),.034,'Stal',n=4)
            if i < n:
                for s in (-1,1):
                    q.tube((e,-.86*s,g),(us[i+1],.86*s,hs[i+1]),.02,'Stal',n=3)
            if i in (0,n):
                q.block(e,0,g-.13,.08,1.72,.2,'Stal')
                for s in (-1,1):
                    q.block(e,s*.86,(JEZDNIA+g)/2,.13,.13,g-JEZDNIA,'Stal')
                    q.tube((e,s*.84,g-.45),(e,s*.52,g-.22),.028,'Stal',n=4)
    # The abutment stands on the town side of the boulevard.
    q.block(-1.1,0,.06,2.2,2.62,2.36,'Ciosy')
    q.block(-1.1,0,1.2,2.3,2.74,.1,'Granit')
    for s in (-1,1):
        q.block(-.1,s*1.27,1.62,.22,.22,.62,'Ciosy')
        lathe(q,-.1,s*1.27,[(1.92,.16),(1.99,.16),(2.08,.05),(2.2,.09),(2.3,.02)],'Granit',8)


p = city_parts()
mostowy(p)
p.draw('Most Piłsudskiego',0,0,0)
droga = Linia([miejsce for miejsce in (most.local(.4,0)[:2],most.local(-1.9,0)[:2],(-7.9,-10.4),(-9.1,-5.),(-10.6,1.),(-12.2,9.))])


def nasyp(s):
    return .02+(JEZDNIA-.02)*(1-smooth((s-2.)/14.))


pas('Bank',droga,1.6,droga.s[-1],[(-1.3,nasyp),(1.2,nasyp),(3.2,-.2)],'Trawa')
pas('Mur oporowy',droga,1.6,droga.s[-1],[(-1.31,-.45),(-1.31,lambda s: nasyp(s)+.16),(-1.16,lambda s: nasyp(s)+.16),(-1.16,nasyp)],'Cegła muru')
pas('Road bed',droga,1.6,droga.s[-1],[(-1.02,lambda s: nasyp(s)+.02),(1.02,lambda s: nasyp(s)+.02)],'Asfalt')


# --- The town behind ------------------------------------------------------------------------------------------------------

group('16  •  Nowe Miasto i dalsze dzielnice')
TOP, NEAR, FAR = .432, 8., 105.


def ląd(x, d):
    return brzeg.od(x,d) > 4.4 and not w_murach(x,d,.6) and droga.od(x,d) > -99. and (d > 9. or abs(droga.od(x,d)) > 1.9)


city = bd.City('Toruń',1466,near=NEAR,far=FAR,top=TOP,level=-.03,turn=.24,shrink=.4,cell=(9.,7.6),storey=.58,haze=(.035,.42),paint=70.,start=-15.)
lens = city.lens


def gdzie(u, d):
    """The x that appears at u at depth d."""
    return lens.x+u/lens.scale(d,city.base(d) if d > NEAR else 0.)


def ratusz():
    """The town hall on the market: a brick block with tall recesses, corner turrets, and the square tower."""
    b, m = city_parts(), 'Cegła katedry'
    w, l, h = 6.4, 5., 3.0
    b.block(0,0,h/2,w,l,h,m)
    for k,(a,c,n) in enumerate(((w,l,13),(l,w,10),(w,l,13),(l,w,10))):
        f = Działka(b,0,0,0,k*pi/2)
        if k in (0,3):
            arkada(f,-c/2-.09,-a/2,a/2,.1,h-.1,n,.27,2.6,m,.09,.1,'Tynk blend',('cool','smoke','honey','cool'),0)
            for z in (1.02,1.82):
                f.block(0,-c/2-.05,z,a,.05,.09,m)
        f.block(0,-c/2-.1,h-.05,a+.2,.16,.14,'Cegła jasna')
        # A gable of the seventeenth century in the middle of every side.
        spad(Działka(f,0,-c/2+.9,0.),1.5,1.9,h-.1,1.2,'Dachówka katedry',m,okap=.02)
        zęby(Działka(f,0,0,0),1.6,h,1.35,4,-c/2-.06,.16,m,'Tynk blend',.05,sterczyny=True)
        for s in (-.32,.32):
            lancet(f,s,-c/2-.075,h+.1,.2,.42,'cool')
    r = w/2+.06
    s = l/2+.06
    rings(b,[[(-r,-s,h),(r,-s,h),(r,s,h),(-r,s,h)],[(-r+1.75,-s+1.75,h+1.55),(r-1.75,-s+1.75,h+1.55),(r-1.75,s-1.75,h+1.55),(-r+1.75,s-1.75,h+1.55)]],'Dachówka katedry')
    for i in (-1,1):
        for j in (-1,1):
            lathe(b,i*w/2,j*l/2,[(h-.7,.05),(h-.35,.28),(h+.75,.28),(h+.78,.34),(h+.86,.34),(h+1.7,.02)],m,8,pi/8)
            lathe(b,i*w/2,j*l/2,[(h+.8,.35),(h+1.75,.015)],'Dachówka ciemna',8,pi/8,caps=False)
    # The tower stands at the south-east corner.
    q, a, top = Działka(b,w/2-.75,-l/2+.75,0.), .66, 7.
    q.block(0,0,top/2,2*a-.1,2*a-.1,top,m)
    for k in range(4):
        f = Działka(q,0,0,0,k*pi/2)
        e = a if k%2 == 0 else a-.06
        arkada(f,-a,-e,e,2.8,4.6,3,.26,1.55,m,.06,.1,'Tynk blend')
        arkada(f,-a,-e,e,4.6,6.75,3,.27,1.8,m,.06,.16,'Tynk blend',('reveal','smoke','reveal'),0)
        for z in (2.8,4.6,6.75):
            f.block(0,-a-.03,z,2*a+.08,.09,.09,'Cegła jasna')
        f.block(0,-a+.02,top+.04,2*a-.2,.16,.34,m)
        blanki(f,-a+.2,a-.2,-a+.02,top+.2,.14,m,.17,.14)
    for i in (-1,1):
        for j in (-1,1):
            lathe(q,i*a,j*a,[(5.9,.03),(6.2,.2),(7.45,.2),(7.48,.25),(7.55,.25)],m,8,pi/8)
            lathe(q,i*a,j*a,[(7.52,.25),(8.15,.012)],'Dachówka ciemna',8,pi/8)
    q.tube((0,0,top),(0,0,top+1.5),.022,'Stal',.012,5)
    return b


def mariacki():
    """Saint Mary's, the church of the Franciscans: one immense roof without a tower, three turrets on the east gable."""
    b, m = city_parts(), 'Cegła'
    l, w, h, rise = 9.5, 3.7, 4.2, 2.5
    b.block(0,0,h/2,l,w,h,m)
    arkada(b,-w/2-.1,-l/2,l/2,1.7,h,10,.5,2.15,m,.1,.12,'Cegła ciemna',('cool','smoke'),1)
    for i in range(11):
        b.block(-l/2+l*i/10,-w/2-.16,2.,.2,.34,4.,m)
    b.block(0,-w/2-.06,h-.04,l+.1,.14,.12,'Cegła jasna')
    spad(Działka(b,0,0,0),l,w,h,rise,'Dachówka katedry',m,okap=.1,wzdłuż=True)
    f = Działka(b,l/2,0,0,pi/2)
    zęby(f,w+.1,h,rise+.15,6,-.05,.2,m,'Cegła jasna',.06,wnęki=1)
    for v,r,z0,z1 in ((-w/2+.1,.26,3.6,6.1),(0.,.3,5.6,7.9),(w/2-.1,.26,3.6,6.1)):
        lathe(b,l/2,v,[(z0,.05),(z0+.4,r),(z1,r),(z1+.03,1.2*r),(z1+.1,1.2*r)],m,8,pi/8)
        lathe(b,l/2,v,[(z1+.06,1.2*r),(z1+1.25,.015)],'Dachówka ciemna',8,pi/8)
    return b


def hełm(h, w, *, kopuła=False, m='Tynk kremowy'):
    """A slim church tower: the baroque helm of the Holy Spirit, or a plain spire."""
    b = city_parts()
    b.block(0,1.4*w,.3*h,1.5*w,2.6*w,.6*h if not kopuła else .46*h,m)
    spad(Działka(b,0,1.4*w,0.),1.5*w,2.6*w,(.6 if not kopuła else .53)*h-.0,.13*h,'Dachówka',m)
    b.block(0,0,.3*h,w,w,.6*h,m)
    for k in (0,3):
        f = Działka(b,0,0,0,k*pi/2)
        for z in (.2,.36,.5):
            lancet(f,0,-w/2-.02,z*h,.3*w,.09*h,'smoke')
        for z in (.33,.47,.6):
            f.block(0,-w/2-.03,z*h,1.08*w,.08,.03*w+.03,'Tynk blend')
    if kopuła:
        lathe(b,0,0,[(.6*h,.62*w),(.63*h,.66*w),(.68*h,.5*w),(.71*h,.3*w),(.72*h,.3*w),(.77*h,.3*w),(.775*h,.38*w),(.8*h,.3*w),(.84*h,.12*w),(1.*h,.02)],'Patyna',12)
    else:
        lathe(b,0,0,[(.6*h,.62*w),(.62*h,.62*w),(1.*h,.015)],'Łupek',8,pi/8)
    b.tube((0,0,.99*h),(0,0,1.06*h),.016,'Złoto',n=4)
    return b


def jakub():
    """Saint James's in the New Town: a steep nave, and a tower that ends in two gable roofs side by side."""
    b, m = city_parts(), 'Cegła'
    b.block(0,0,2.1,1.5,1.5,4.2,m)
    for k in (0,3):
        f = Działka(b,0,0,0,k*pi/2)
        arkada(f,-.83,-.75,.75,.9,2.4,3,.3,1.2,m,.08,.1,'Tynk blend')
        arkada(f,-.83,-.75,.75,2.4,4.1,3,.3,1.4,m,.08,.1,'Tynk blend',('reveal','smoke'),0)
    for s in (-.38,.38):
        spad(Działka(b,s,0,0.),.76,1.6,4.2,.95,'Dachówka katedry',m,okap=.03)
        zęby(b,.8,4.2,1.,3,-.84,.12,m,'Cegła jasna',.04,u0=s)
    b.block(2.6,0,1.45,3.8,1.9,2.9,m)
    spad(Działka(b,2.6,0,0.),3.8,1.9,2.9,1.4,'Dachówka katedry',m,wzdłuż=True)
    arkada(b,-1.03,.8,4.4,.6,2.8,6,.34,1.9,m,.08,.1,None,('cool','smoke'),0)
    zęby(Działka(b,4.5,0,0,pi/2),2.,2.9,1.5,5,-.02,.14,m,'Cegła jasna',.05,sterczyny=True)
    return b


def planetarium():
    """The planetarium in a gasholder of brick."""
    b = city_parts()
    lathe(b,0,0,[(0,1.3),(2.3,1.3),(2.32,1.38),(2.46,1.38)],'Cegła',28)
    lathe(b,0,0,[(2.44,1.4),(2.8,.75),(2.9,.4),(2.97,.05)],'Papa',28)
    lathe(b,0,0,[(2.85,.3),(3.1,.3),(3.25,.05)],'Tynk biały',12)
    for i in range(14):
        f = Działka(b,0,0,0,tau*i/14)
        lancet(f,0,-1.315,.3,.26,.8,'smoke')
        lancet(f,0,-1.315,1.35,.26,.8,'cool')
    return b


KOLOR = dict(turn=OŚ,flood=.35)
city.put(ratusz(),gdzie(-7.95,8.6),8.6,OŚ,name='Ratusz Staromiejski',haze=.05,flood=.42)
city.put(mariacki(),gdzie(-12.6,17.),17.,OŚ,name='Kościół Mariacki',haze=.08,flood=.3)
city.put(hełm(6.6,.95,kopuła=True,m='Tynk biały'),gdzie(-9.9,11.6),11.6,OŚ,name='Kościół Świętego Ducha',haze=.07,flood=.5)
city.put(jakub(),gdzie(8.1,25.),25.,OŚ,name='Kościół Świętego Jakuba',haze=.12,flood=.45,scale=.86)
city.put(planetarium(),gdzie(-4.,19.),19.,0.,name='Planetarium',haze=.09,flood=.3,scale=1.12)
city.reserve(gdzie(-4.,15.),15.,3.,5.)
city.put(hełm(8.6,1.15,m='Cegła'),gdzie(11.4,34.),34.,OŚ,name='Kościół Świętej Katarzyny',haze=.17,flood=.4,scale=.9)
for u,d,h in ((-16.8,48.,3.6),(5.4,46.,3.4),(14.6,58.,3.4),(-10.4,60.,3.)):
    city.put(bd.church(h,1,wall='brick',roof='redtile',head='spire',pointed=True),gdzie(u,d),d,.5,flood=.3)
for u,d,h in ((17.6,62.,6.4),(19.,64.,5.4),(-19.2,66.,5.6),(1.6,68.,5.)):
    city.put(bd.chimney(h,steam=1.6 if u > 17 or u < -19 else 0.),gdzie(u,d),d)
for u,d,h in ((-14.2,44.,3.4),(-13.,45.,3.),(3.2,41.,3.2)):
    city.put(bd.skyscraper(h,1.6,1.1,style='slab'),gdzie(u,d),d,.3)


def dzielnice(x, d):
    if x < -8.5 and d < 14.:
        return 'park' if city.rng.random() < .55 else 'villas'
    if d < 31.:
        return 'old' if city.rng.random() < .72 else 'quarter'
    if d < 50.:
        return city.rng.choice(('quarter','quarter','estate','villas'))
    if d < 74.:
        return city.rng.choice(('estate','villas','estate','industry','copse'))
    return city.rng.choice(('villas','copse','village','field','estate','copse'))


city.fill(dzielnice,walls=('efd9b4','e0b184','cf8a68','ece2d0','c47a5c','d8c6a6','b96a4e'),roofs=('b85f42','a34f39','c4704e','8c4c3a','9a5f4a'),
          roof=('gable','hip','flat'),parks=.07,squares=.03,lamps=4,where=ląd,fit=True,rise=.4,slabs=(4,5,8,10),lit=.26)
city.stats()

# --- The horizon ----------------------------------------------------------------------------------------------------------

group('17  •  Sosnowe bory')
bd.hills('Barbarka',[(-24,.75),(-17,1.),(-11,.8),(-5,1.),(2,.75),(8,1.05),(14,.8),(20,1.),(26,.75)],d=112.,foot=TOP+.002,haze=.42,seed=5,canopy=.09,woods=('35523f','587048'))
las = bd.hills('Las Piwnicki',[(-26,1.5),(-18,1.75),(-10,1.5),(-3,1.7),(5,1.5),(12,1.8),(19,1.55),(26,1.75)],d=132.,foot=TOP-.004,haze=.56,seed=8,canopy=.08,woods=('3b594a','5f7655'))
# The turbines stand on the ridge of this wood, a little sunk in, so that no foot shows on any tab.
for u,h in ((-15.4,4.6),(-13.4,4.2),(12.6,4.4),(14.9,4.),(17.,4.6)):
    x,d,z = las.crest(u)
    bd.put(bd.turbine(h,angle=.4+u),f'Wiatrak {u}',x,d,z-.25,haze=.5,paint=True)


# --- The raftsmen's bank --------------------------------------------------------------------------------------------------

group('18  •  Kępa Bazarowa')


def łąka(x, d):
    """The height of the near bank: a strip of sand, the edge of the turf, the path, the meadow."""
    t = lewy(x)-d
    z = float(np.interp(t,(-2.2,-1.,-.3,0.,.6,1.5,2.5,3.8,5.4,8.,14.,40.),(-1.7,-1.32,-1.1,-1.,-.89,-.74,-.52,-.4,-.38,-.26,-.12,-.1)))
    return z+min(1.,max(0.,(t-1.4)/2.))*(.05*sin(.9*x+.5*d)+.035*sin(2.1*x-1.3*d))*(1-exp(-((t-4.6)/1.3)**2))


def brzegiem(t0, t1, step, name, m, lift=0., wide=30.):
    """A strip of the near bank between t0 and t1 metres from the water."""
    n, k = round(2*wide/.5), max(1,round((t1-t0)/step))
    def vertex(i, j):
        x = wide-2*wide*i/n
        d = lewy(x)-t0-(t1-t0)*j/k
        return xyz(x,d,łąka(x,d)+(lift if 0 < j < k or lift < .03 else -.06))
    return grid_mesh(name,n,k,vertex,m)


ŚCIEŻKA = 4.6
brzegiem(-2.,1.75,.25,'Fine shingle','Piasek')
brzegiem(1.6,36.,.55,'Sedge meadow','Trawa',.012)
brzegiem(ŚCIEŻKA-.6,ŚCIEŻKA+.6,.12,'Towpath','Żwir',.035)


def głaz(p, x, d, z, r, h, m):
    a0, rr = los.uniform(0,6.), [r*los.uniform(.75,1.2) for _ in range(7)]
    def ring(k, c):
        return [(x+k*q*cos(a0+tau*i/7),d+k*q*sin(a0+tau*i/7),z+c*los.uniform(.85,1.1)) for i,q in enumerate(rr)]
    rings(p,[ring(1.,-.15),ring(.94,.55*h),ring(.55,h)],m)


p = city_parts()
OSTROGA = 7.4
for k,g in enumerate(ostrogi):
    # The groynes point a little downstream. Willow shoots root in their upper ends.
    for i in range(74):
        t = i/73
        d = lewy(g)-1.+(OSTROGA+1.)*t
        for o in (los.uniform(-.42,-.1),los.uniform(.1,.42)):
            r = los.uniform(.15,.27)
            głaz(p,g-.16*(d-lewy(g))+o,d,max(WODA-.06,łąka(g,d) if d < lewy(g) else -9.),r,.34*(1-.4*t)-.35*abs(o)+los.uniform(-.03,.06),los.choice(('Granit','Otoczaki','Ciosy')))
p.draw('Ostrogi',0,0,0)


# --- Trees ----------------------------------------------------------------------------------------------------------------

group('19  •  Lipy, wierzby i trzciny')
liście = Batch([foliage('Liście '+h,h) for h in
                ('2f4a2a','40642f','587f38','759842','9db253','4f7048','7b9a55','9fb062','bcc27a','37603a','6a8b3f','a99a4e','c9ad5a')])
gałęzie, drzewny = city_parts(), Random(1473)
lipa, topola, wierzba, dąb, brzoza, trzcina = (0,1,2,3), (1,9,2,3), (5,6,7,8), (0,1,9,10), (2,3,4,7), (6,7,10,3,11,12)


def pęk(p, r, h, shade, n, leaf=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+drzewny.uniform(-.4,.4), drzewny.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        end = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(end,1.08-leaf)
        mid, t = base.lerp(end,.52)+up*.1*h*leaf, side*r*leaf*drzewny.uniform(.2,.33)
        liście.face([base,mid-t,end,mid+t],drzewny.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(end,drzewny.uniform(.35,1.05))
            e = q+(out*.3+side*drzewny.choice((-.42,.42))+up*drzewny.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*drzewny.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            liście.face([q,m-w,e,m+w],drzewny.choice(shade[1:] if u > -.1 else shade[:2]))


def drzewo(x, d, z, h, spread=1., shade=lipa, sprigs=24, n=11, leaf=.8):
    span = TreeSpan(x,d,z,liście,gałęzie)
    gałęzie.tube((x,d,z-.12),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+drzewny.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            gałęzie.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*drzewny.uniform(.16,.2)*(18/sprigs)**.36
        pęk(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def topolowe(x, d, z, h):
    span = TreeSpan(x,d,z,liście,gałęzie)
    gałęzie.tube((x,d,z-.12),(x,d,z+.8*h),.02*h,'Bark',.004*h,5)
    for j in range(46):
        t, a = (j+.5)/46, 2.4*j
        w = h*.085*min(1.,3.4*(t+.08))*(1.08-t)**.55
        pęk(xyz(x+w*cos(a),d+w*sin(a),z+h*(.09+.85*t)),h*.066*(1.15-.6*t),h*.085,topola,7)
    span.finish()


def wierzbowe(x, d, z, h, lean=0.):
    """A willow whose strands hang almost to the water."""
    span = TreeSpan(x,d,z,liście,gałęzie)
    X, D = x+lean*h*.5, d+.06*h
    gałęzie.tube((x,d,z-.12),(X,D,z+.5*h),.04*h,'Bark',.024*h,6)
    for j in range(34):
        a, w = 2.4*j, h*.36*sqrt((j+.5)/34)
        c = X+w*cos(a), D+w*sin(a), z+h*(.9-1.*(w/h)**1.6)
        if j%2:
            gałęzie.tube((X,D,z+.46*h),c,.012*h,'Bark',.004*h,4)
        pęk(xyz(*c),.12*h,.1*h,wierzba,15,.8)
    for j in range(190):
        a, w = 2.4*j+drzewny.uniform(-.2,.2), h*(.16+.31*sqrt(drzewny.random()))
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.92-1.05*(w/h)**1.6))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        shade = drzewny.choice(wierzba)
        for i in range(drzewny.randint(6,11)):
            e = q-up*.056*h+out*drzewny.uniform(-.004,.014)*h+side*drzewny.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.03*h-up*.03*h
                liście.face([q,q.lerp(t,.5)-out*.01*h-side*.004*h,t,q.lerp(t,.5)+out*.01*h+side*.004*h],shade if i%3 else drzewny.choice(wierzba))
            q = e
    span.finish()


def krzew(x, d, z, r, shade=None):
    span = TreeSpan(x,d,z,liście,gałęzie)
    shade = shade or drzewny.choice((lipa,wierzba,brzoza))
    for j in range(16):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/16)
        pęk(xyz(x+w*cos(a),d+w*sin(a),z+r*(1.05-.9*(w/r)**2)*drzewny.uniform(.7,1.)),.42*r,.36*r,shade,13,.8)
    span.finish()


def gaj(name='Crown clusters'):
    global gałęzie
    gałęzie.draw(name+' • gałęzie',0,0,0)
    gałęzie = city_parts()
    liście.flush(name)['breeze'] = .34


for u,v,h in ((-5.35,-.55,1.55),(-2.75,-.5,1.75),(.75,-.55,1.6),(2.2,-.5,1.8),(4.5,-.55,1.65),(6.05,-.5,1.75),(9.7,-.55,1.8),(11.1,-.5,1.6)):
    drzewo(*miasto(u,v),BULWAR+.03,h,1.05,lipa,40,14,.66)
for u,v,h in ((3.42,2.4,2.3),(3.3,4.9,2.4),(-1.2,6.7,1.9),(-4.15,6.3,2.1),(-4.1,9.8,2.4),(-4.05,12.9,2.6),(10.05,7.2,2.6),(10.1,9.7,2.7),(13.4,9.8,2.4),(13.5,12.4,2.6),(9.95,3.3,1.9)):
    drzewo(*miasto(u,v),0.,h,1.1,drzewny.choice((lipa,dąb,brzoza)),22,10,.85)
for u,v,h in ((16.9,1.6,2.1),(16.6,6.4,2.4),(14.7,7.,2.4),(17.2,9.4,2.6),(12.9,7.2,2.3),(17.4,4.2,2.)):
    x, d, z = na_trawie(u,v)
    drzewo(x,d,float(z)-.05,h,1.1,drzewny.choice((lipa,dąb,brzoza)),24,11,.82)
gaj()
for x,t,h,lean in ((5.7,3.,3.3,-.12),(-6.9,2.8,3.,.12),(-13.9,3.2,4.4,.1),(16.4,3.1,4.6,-.1),(21.6,4.4,5.2,-.1),(-20.8,3.4,5.,.1)):
    d = lewy(x)-t
    wierzbowe(x,d,łąka(x,d),h,lean)
gaj()
for x,t,h,kind in ((-17.6,7.,6.2,'t'),(18.9,7.4,6.6,'t'),(-23.6,5.6,6.4,'t'),(24.4,6.,6.6,'t'),(11.4,7.6,3.6,'d'),(-10.8,8.2,3.4,'d'),(-26.,8.,5.,'d'),(27.,8.,5.,'d')):
    d = lewy(x)-t
    topolowe(x,d,łąka(x,d),h) if kind == 't' else drzewo(x,d,łąka(x,d),h,1.15,dąb,52,17,.72)
for x,t,r in ((-3.7,2.4,.42),(-9.2,2.1,.5),(8.4,2.3,.5),(3.3,2.2,.36),(12.4,2.3,.55),(-12.,2.2,.5),(18.6,2.4,.6),(-18.2,2.4,.6),(-2.2,8.6,.5),(4.4,9.4,.55),(9.4,9.,.6),(-7.4,9.6,.6),(.8,10.6,.5)):
    d = lewy(x)-t
    krzew(x,d,łąka(x,d),r)
gaj()


def trzciny(x, d, z, h=.75, n=13):
    """A clump of reeds with brown heads."""
    for _ in range(n):
        a, b, k = x+drzewny.uniform(-.3,.3), d+drzewny.uniform(-.26,.26), h*drzewny.uniform(.6,1.15)
        root = xyz(a,b,z-.08)
        bend, w = xyz(drzewny.uniform(-.06,.2)*k,drzewny.uniform(-.1,.1)*k,0), xyz(1,drzewny.uniform(-.6,.6),0)*.022
        liście.face([root-w,root+w,root+up*k+bend],drzewny.choice(trzcina[:4]))
        if drzewny.random() < .4:
            top = root+up*(k+.1)+bend
            liście.face([top-w*.9,top+w*.9,top+up*.16+w*.4,top+up*.16-w*.4],drzewny.choice((11,12)))


for i in range(190):
    x = drzewny.uniform(-27.,27.)
    if min(abs(x-g) for g in ostrogi) > 1.3 and sin(1.7*x+.6) > -.45:
        d = lewy(x)+drzewny.uniform(-.5,.45)
        trzciny(x,d,max(WODA,łąka(x,d)),drzewny.uniform(.5,.85))
for i in range(1100):
    # Tall grass on the meadow, thick near the water and beyond the path.
    x = drzewny.uniform(-19.,19.)
    t = drzewny.choice((drzewny.uniform(1.7,3.6),drzewny.uniform(5.4,8.5),drzewny.uniform(5.5,16.)))
    d = lewy(x)-t
    z = łąka(x,d)
    for _ in range(7):
        a, b, k = x+drzewny.uniform(-.16,.16), d+drzewny.uniform(-.12,.12), drzewny.uniform(.14,.34)
        root, w = xyz(a,b,z-.03), xyz(1,drzewny.uniform(-.7,.7),0)*.018
        liście.face([root-w,root+w,root+up*k+xyz(drzewny.uniform(-.1,.12),0,0)],drzewny.choice((1,2,3,4,10,11)))
liście.flush('Crown clusters • trzciny')['breeze'] = .3
kwiaty = Batch([foliage('Kwiat '+h,h) for h in ('d9452f','f3c936','f8f1e2','7f62a6','5d86c4')])
for i in range(260):
    x, t = drzewny.uniform(-18.,18.), drzewny.choice((drzewny.uniform(2.,3.7),drzewny.uniform(5.4,13.)))
    d, shade = lewy(x)-t, drzewny.choice((0,1,2,2,3,4))
    for _ in range(7):
        a, b = x+drzewny.uniform(-.3,.3), d+drzewny.uniform(-.2,.2)
        q, r = xyz(a,b,łąka(a,b)+drzewny.uniform(.1,.24)), drzewny.uniform(.022,.036)
        for k in range(3):
            c = pi*k/3
            kwiaty.face([q+xyz(cos(c)*e*r,sin(c)*e*r,f*r) for e,f in ((-1,0),(0,-.7),(1,0),(0,.7))],shade)
kwiaty.flush('Quayside planting • łąka')['breeze'] = .2


# --- On the river ---------------------------------------------------------------------------------------------------------

group('20  •  Tratwa, szkuta i statki')
lato = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']


def poziom(x, d):
    return WODA+fala(x,d)


def kadłub(q, L, b, rows, form=((-.5,.6),(-.47,.8),(-.36,.95),(-.1,1.),(.12,.98),(.3,.8),(.42,.48),(.5,.04)), sheer=.2, rufa=0.):
    """A hull through rows of (z, share of the beam, finish of the strake below)."""
    def ring(z, k):
        side = [(u*L*(1-.05*(1-k)),v*b*k,z+sheer*max(0.,u)**2*L/3+rufa*max(0.,-u)**2*L/3) for u,v in form]
        return [(u,-v,z) for u,v,z in side]+[(u,v,z) for u,v,z in side[::-1]]
    for (a,k,_),(c,e,m) in zip(rows,rows[1:]):
        rings(q,[ring(a,k),ring(c,e)],m,False)
    return ring


def kabina(q, u0, u1, b, z, h, m, nose=.35, glass=.5):
    """A cabin with a rounded front and a band of windows."""
    def plan(k, o=0.):
        side = [(u0-o,k*.86*b),(u0+.12-o,k*b),(u1-nose+o,k*b),(u1-.3*nose+o,k*.78*b),(u1+o,k*.4*b)]
        return [(u,-v) for u,v in side]+[(u,v) for u,v in side[::-1]]
    rings(q,[[(u,v,z+t*h) for u,v in plan(k)] for t,k in ((0.,1.),(1.,.95))],m)
    rings(q,[[(u,v,z+h+t) for u,v in plan(k,.07)] for t,k in ((0.,1.05),(.04,1.05))],'Tynk biały')
    low, high = z+(.5-glass/2)*h+.06*h, z+(.5+glass/2)*h+.06*h
    n = max(2,round((u1-nose-u0-.2)/.3))
    for s in (-1,1):
        for i in range(n):
            a, c = (u0+.18+(u1-nose-u0-.22)*(i+e)/n for e in (.12,.88))
            y = s*(b*.985+.008)
            q.face([(a,y,low),(c,y,low),(c,y,high),(a,y,high)][::-s],los.choice(('cool','honey','cool','cool','honey')))


def statek(p, x, d, turn, L, hull, decks=1, flag=True):
    """An excursion boat."""
    q, b = Działka(p,x,d,poziom(x,d),turn), .1*L if decks > 1 else .14*L
    ring = kadłub(q,L,b,((-.12,.72,None),(.1,.94,hull),(.26,1.,hull),(.36,1.03,'Tynk biały')))
    q.face(ring(.31,.98),'Drewno')
    z = .3
    for k in range(decks):
        kabina(q,-.4*L+.04*L*k,(.27-.07*k)*L,b*(.8-.07*k),z,.42,'Tynk biały')
        z += .46
    for s in (-1,1):
        for t in (.12,.24):
            q.tube((-.38*L,s*b*.72,z+t),(.1*L,s*b*.72,z+t),.01,'Tynk biały',n=3)
        for i in range(9):
            q.vertical((-.38+.06*i)*L,s*b*.72,z,z+.24,.009,'Tynk biały',n=3)
    kabina(q,.02*L,.02*L+.5,b*.46,z,.34,'Tynk biały',.16,.56)
    if decks > 1:
        for i in range(6):
            w = .5*b*(-1)**i
            q.vertical((-.33+.055*i)*L,w,z+.02,z+.3,.05,los.choice(lato),.06,n=6)
            lathe(q,(-.33+.055*i)*L,w,[(z+.29,.02),(z+.33,.042),(z+.38,.04),(z+.41,.012)],'c1845a',6)
    q.vertical(-.47*L,0,.34,1.02,.013,'Tynk biały',n=4)
    if flag:
        x, d, z = q.local(-.47*L,0,1.)
        tricolour('Bandera',x,d,z,.42,('f4f0e6','c8283a'),turn+pi)
    return q


def łódka(p, x, d, turn, L, hull, ludzie=0, wiosła=True):
    """An open boat, on its own or with people in it."""
    q, b = Działka(p,x,d,poziom(x,d),turn), .16*L
    ring = kadłub(q,L,b,((-.08,.6,None),(.06,.86,hull),(.18,1.,hull),(.205,1.06,'Drewno jasne')),sheer=.3)
    q.face(ring(.05,.8),'Drewno')
    for u in (-.26,-.02,.2):
        q.block(u*L,0,.13,.07*L,1.6*b,.025,'Drewno jasne')
    for i in range(ludzie):
        u = (-.02,.24,-.28)[i]*L
        q.vertical(u,0,.13,.4,.06,lato[(i*3+round(L*7))%len(lato)],.045,n=7)
        lathe(q,u,0,[(.38,.02),(.42,.045),(.47,.045),(.51,.015)],'c1845a',7)
        for s in (-1,1) if i == 0 and wiosła else ():
            q.tube((u+.06,s*.05,.32),(u+.2,s*(b+.42),.04),.011,'Drewno jasne',n=4)
    return q


def piana(p, x, d, turn, L, b, reach, seed=1):
    """The broken wash astern of a moving boat."""
    q, r = Działka(p,x,d,0.,turn), Random(seed)
    for i in range(round(22*reach)):
        t = i/(22*reach)
        a, w = r.uniform(.18,.46)*(1-.4*t), r.uniform(.05,.13)*(1-.55*t)
        u, v = -.44*L-reach*t**1.4, r.uniform(-1,1)*b*(1.+.6*t)
        pts = [q.local(u+e*a/2,v+f*w/2)[:2] for e,f in ((-1,-.7),(-.2,-1.1),(1,-.2),(.7,.6),(0,1.),(-.9,.5))]
        p.face([(e,f,poziom(e,f)+.014) for e,f in pts],'Piana')


def flisak(q, u, v, z, wiosło=None, shirt='Tynk biały', h=.4):
    """A raftsman in a white shirt and a straw hat. wiosło is the far end of his sweep."""
    for s in (-1,1):
        q.tube((u+s*.05*h*2,v,z),(u+s*.02,v,z+.46*h),.045*h,'4a4137',n=5)
    q.vertical(u,v,z+.4*h,z+.82*h,.115*h,shirt,.14*h,n=7)
    q.vertical(u,v,z+.82*h,z+.97*h,.06*h,'c1845a',.08*h,n=6)
    lathe(q,u,v,[(z+.93*h,.2*h),(z+.96*h,.2*h),(z+.98*h,.1*h),(z+1.06*h,.07*h)],'Słoma',8)
    if wiosło:
        a, b, c = wiosło
        hand = u+.12*(1 if a > u else -1), v+.02, z+.66*h
        q.tube((u,v,z+.72*h),hand,.035*h,shirt,n=4)
        tail = 2*hand[0]-u-(a-u)*.16, hand[1]-(b-v)*.12, hand[2]+.08
        q.tube(tail,(a,b,c),.017,'Drewno jasne',.014,n=5)
        q.face([(a-.16*(a-hand[0])/abs(a-hand[0]),b-.05,c+.03),(a+.1,b-.06,c-.03),(a+.1,b+.06,c-.03),(a-.16*(a-hand[0])/abs(a-hand[0]),b+.05,c+.03)],'Drewno jasne')


def tratwa(p, x, d, turn):
    """A timber raft as they went down to Gdańsk: three linked floats, a hut of straw, long sweeps at both ends."""
    q = Działka(p,x,d,poziom(x,d),turn)
    for k in range(3):
        c = (k-1)*2.55
        for i in range(12):
            v = (i-5.5)*.158
            a, b = c-1.2+los.uniform(-.08,.05), c+1.2+los.uniform(-.05,.08)
            q.tube((a,v,.05),(b,v,.05),.083,'Bale',.07,n=7)
        for u in (-.95,-.3,.35,.98):
            q.tube((c+u,-.97,.15),(c+u,.97,.15),.036,'Drewno',n=5)
        if k < 2:
            for v in (-.6,.1,.7):
                q.tube((c+1.05,v,.14),(c+1.5,v+.05,.14),.016,'Słoma',n=4)
    # The hut, a hearth on sand, chest and barrel.
    f, w, h, a = Działka(q,-.05,0,0,pi+.42), .6, .92, .62
    for s in (-1,1):
        for i in range(7):
            # Bundles of straw, laid like shingles.
            e, g = i/7, (i+1)/7+.05
            f.face([(s*w*(1-e)*1.04,-a,.17+h*e),(s*w*(1-e)*1.04,a,.17+h*e),(s*w*(1-g)-s*.02,a-.02,.17+h*g),(s*w*(1-g)-s*.02,-a+.02,.17+h*g)][::s],'Słoma' if i%2 else 'Słoma ciemna')
    f.block(0,0,.17+h,.09,2*a+.06,.06,'Słoma ciemna')
    for e in (-1,1):
        f.face([(-w*.98,e*(a-.03),.17),(w*.98,e*(a-.03),.17),(0,e*(a-.03),.15+h)][::-e],'Słoma')
        f.face([(-.2,e*(a-.01),.17),(.2,e*(a-.01),.17),(.13,e*(a-.01),.52),(-.13,e*(a-.01),.52)][::-e],'reveal')
        for s in (-1,1):
            f.tube((s*-.13,e*a,.17+h*1.2),(s*w*1.08,e*a,.1),.022,'Drewno',n=4)
    lathe(q,1.55,.2,[(.14,.3),(.2,.26),(.21,.05)],'Piasek',10)
    for i in range(5):
        a = tau*i/5
        q.tube((1.55+.13*cos(a),.2+.13*sin(a),.2),(1.55+.02*cos(a),.2+.02*sin(a),.36),.022,'Drewno',n=4)
    lathe(q,1.55,.2,[(.2,.07),(.27,.075),(.36,.045),(.46,.008)],'Żar',7)
    lathe(q,-1.5,.5,[(.14,.13),(.28,.16),(.42,.13)],'Drewno',9)
    q.block(-1.95,-.35,.26,.34,.24,.22,'Drewno')
    q.vertical(0.95,-.55,.15,1.75,.018,'Drewno jasne',n=5)
    for (u,v),end in (((3.3,-.35),(5.1,-.75,-.06)),((3.25,.45),(5.05,.9,-.06)),((-3.3,-.4),(-5.1,-.9,-.06)),((-3.25,.4),(-5.,.75,-.06))):
        flisak(q,u,v,.14,end,los.choice(('Tynk biały','Tynk kremowy','Tynk błękitny')))
    flisak(q,1.95,-.45,.14,shirt='Tynk róż')
    x, d, z = q.local(.95,-.55,1.74)
    tricolour('Proporzec',x,d,z,.53,('3f6fb0','f4f0e6'),0.)
    # Bundles lashed to the decking and a lantern by the straw shelter.
    for i in range(3):
        c = -2.65+.26*i
        lathe(q,c,.4,[(.15,.096),(.29,.124),(.4,.1),(.425,.06)],'Słoma',8)
        q.vertical(c,.4,.314,.34,.125,'Drewno',n=8)
    q.vertical(-.83,.67,.13,.87,.023,'Drewno',n=5)
    lathe(q,-.83,.67,[(.86,.068),(1.02,.067)],'Latarnia',6)
    lathe(q,-.83,.67,[(1.02,.087),(1.09,.026)],'Żelazo',6)
    lamp('Tratwa • latarnia',xyz(*q.local(-.83,.83,1.01)),12.,.1,'ffb568')


def wianki(p):
    """Small rings of greenery carried past the raft by the evening current."""
    stream = Random(853)
    for i,(x,d) in enumerate(((-11.2,-51.5),(-10.25,-50.7),(-9.26,-51.16),(-8.55,-49.7),(-7.4,-50.26),
                              (-6.98,-48.7),(-5.48,-49.37),(-4.17,-48.48),(-2.23,-47.65),(-1.36,-48.3),
                              (2.09,-45.31),(3.04,-45.72),(4.29,-44.5),(6.54,-43.61),(7.18,-42.24),
                              (7.94,-41.94),(10.26,-40.84))):
        z = poziom(x,d)
        q = Działka(p,x,d,z,stream.uniform(-pi,pi))
        r = stream.uniform(.188,.31)
        for j in range(12):
            a,b = tau*j/12,tau*(j+1)/12
            u,v = r*cos(a),r*sin(a)
            q.tube((u,v,.036),(r*cos(b),r*sin(b),.036),.058,
                   ('507634','739943','446637')[j%3],n=4)
            if j%3 != 1:
                q.vertical(u,v,.066,.13,.028,('ffead5','e8ac42','cd4550','f3b4cd')[(i+j//2)%4],.06,n=5)
        q.vertical(0,0,.004,.05,.099,'Słoma',n=7)
        q.vertical(0,0,.05,.116,.042,'Tynk biały',n=6)
        q.vertical(0,0,.11,.206,.042,'Żar',.007,n=5)
        if i%3 == 0:
            lamp('Wianki',xyz(x,d,z+.196),2.1,.06,'ffad42')


def szkuta(p, x, d, turn, L=4.6):
    """A sailing barge of the Vistula: flat, high in the bow, one broad sail, a long rudder."""
    q, b = Działka(p,x,d,poziom(x,d),turn), .11*L
    form = ((-.5,.5),(-.44,.78),(-.3,.95),(-.05,1.),(.2,.96),(.36,.76),(.46,.42),(.52,.08))
    ring = kadłub(q,L,b,((-.1,.7,None),(.08,.9,'Drewno'),(.2,1.,'Drewno'),(.3,1.05,'Drewno'),(.34,1.08,'Drewno jasne')),form,.9,.35)
    q.face(ring(.18,.94),'Drewno jasne')
    # Cabin astern under a planked roof, cargo in barrels and sacks.
    q.block(-.31*L,0,.42,.9,1.3*b,.42,'Drewno')
    spad(Działka(q,-.31*L,0,0.),1.,1.4*b,.62,.2,'Drewno jasne','Drewno',wzdłuż=True)
    for u in (-.42,-.31,-.2):
        q.block(u*L,-.66*b,.46,.14,.02,.14,'honey')
    for i,(u,v) in enumerate(((.02,-.22),(.09,.1),(.16,-.18),(.23,.12),(.05,.3))):
        lathe(q,u*L,v,[(.18,.1),(.3,.13),(.42,.1)],los.choice(('Drewno','Bale')),9)
    m, h = -.02*L, 3.5
    q.tube((m,0,.1),(m,0,h),.04,'Drewno jasne',.022,7)
    # The sprit sail bellies out in the west wind.
    n, k = 10, 9
    def płótno(i, j):
        a, t = i/n, j/k
        low, high = 1.02+.1*a, h-.3+.42*a
        z = low+(high-low)*(1-t)
        return m-.05-a*(1.62+.12*t), -.05-.3*sin(pi*a)**.7*(.4+.6*sin(pi*(.1+.8*t))), z-.06*sin(pi*a)*t
    for i in range(n):
        for j in range(k):
            q.face([płótno(i+1,j),płótno(i,j),płótno(i,j+1),płótno(i+1,j+1)],'Płótno' if j not in (3,4) else '7d9cc4')
    q.tube((m,.03,.95),płótno(n,0),.02,'Drewno jasne',n=5)
    for s in (-1,1):
        q.tube((m,0,h-.1),(m-.3,s*b,.34),.008,'Drewno',n=3)
    q.tube(płótno(n,k),(-.4*L,0,.7),.008,'Drewno',n=3)
    q.tube((m,0,h-.1),(.5*L,0,.62),.008,'Drewno',n=3)
    q.tube((-.44*L,0,.62),(-.66*L,.1,-.06),.022,'Drewno jasne',n=5)
    for u,v,shirt in ((-.45*L,.12,'Tynk biały'),(.3*L,-.1,'c9503f'),(.36*L,.12,'3f6a8f')):
        flisak(q,u,v,.2,None,shirt)
    x, d, z = q.local(m,0,h-.02)
    tricolour('Wimpel',x,d,z,.5,('3f6fb0','f4f0e6'),turn)


p = city_parts()
tratwa(p,-1.5,-43.2,pi+.05)
wianki(p)
szkuta(p,6.4,-27.6,.06)
statek(p,*miasto(3.6,-4.6),OŚ,5.4,'2f4f6b',2)
statek(p,-3.2,-26.4,pi-.3,3.1,'b23a2e')
statek(p,17.4,-24.6,.62,4.6,'2f5a48',2)
for x,d,turn,L,hull,ludzie in ((1.7,-38.6,.5,1.5,'d9762e',2),(-9.6,-40.6,2.7,1.6,'3f6a8f',1),(11.4,-46.6,.2,1.5,'c9402f',2),(-15.4,-34.,.4,1.7,'e2ad55',2),
                               (-2.6,lewy(-2.6)+.6,.15,1.7,'Drewno',0),(-4.6,lewy(-4.6)+.55,-.1,1.6,'5e7f63',0),(8.7,lewy(8.7)+.6,.1,1.7,'b8402f',0),(21.,-12.,1.2,1.6,'eff0ea',2)):
    łódka(p,x,d,turn,L,hull,ludzie)
p.draw('Tratwa i statki',0,0,0)
p = city_parts()
for x,d,turn,L,b,reach in ((-3.2,-26.4,pi-.3,3.1,.36,3.2),(17.4,-24.6,.62,4.6,.42,4.6)):
    piana(p,x,d,turn,L,b,reach,round(10*L))
p.draw('Kilwater',0,0,0).visible_shadow = False
# The landing stage lies in front of the steps.
p = city_parts()
q = Działka(p,*miasto(3.4,-3.85),WODA,OŚ)
q.block(0,0,.12,5.6,.62,.34,'Tynk szary')
q.block(0,0,.31,5.7,.7,.05,'Drewno jasne')
for i in range(12):
    q.vertical(-2.7+.49*i,.29,.32,.62,.014,'Tynk biały',n=4)
q.tube((-2.7,.29,.6),(2.7,.29,.6),.014,'Tynk biały',n=4)
q.face([(-.3,.2,.34),(.3,.2,.34),(.3,1.2,.68),(-.3,1.2,.68)],'Drewno')
for u in (-2.4,2.4):
    q.vertical(u,.5,-.6,1.5,.05,'Drewno',.045,8)
    q.vertical(u,.18,.3,1.95,.02,'Tynk biały',.014,6)
p.draw('Przystań',0,0,0)
for u,palette in ((-2.4,('f4f0e6','c8283a')),(2.4,('3f6fb0','f4f0e6'))):
    x, d, z = q.local(u,.18,1.93)
    tricolour('Flaga',x,d,z,.62,palette,0.)


# --- The railway bridge ---------------------------------------------------------------------------------------------------

group('21  •  Most kolejowy')
p = city_parts()
A, C = (17.3,25.6), (32.5,8.6)
q, long = Działka(p,*A,0.,atan2(C[1]-A[1],C[0]-A[0])), hypot(C[0]-A[0],C[1]-A[1])
DECK, n = .72, 5
for k in range(n):
    a, b = long*k/n+.06, long*(k+1)/n-.06
    us = [a+(b-a)*i/8 for i in range(9)]
    for s in (-.36,.36):
        q.tube((a,s,DECK),(b,s,DECK),.05,'Stal',n=4)
        q.tube((a,s,DECK+.98),(b,s,DECK+.98),.05,'Stal',n=4)
        for i,(e,f) in enumerate(zip(us,us[1:])):
            q.tube((e,s,DECK+(.98 if i%2 else 0.)),(f,s,DECK+(0. if i%2 else .98)),.028,'Stal',n=4)
            q.tube((e,s,DECK+(0. if i%2 else .98)),(f,s,DECK+(.98 if i%2 else 0.)),.022,'Stal',n=4)
            q.tube((f,s,DECK),(f,s,DECK+.98),.022,'Stal',n=4)
    for e in us:
        q.tube((e,-.36,DECK+.98),(e,.36,DECK+.98),.022,'Stal',n=4)
q.block(long/2,0,DECK,long,.66,.07,'Żelazo')
for k in range(n+1):
    u = long*k/n
    rings(q,[[(u-.24*r,-.5,z),(u,-.78*r,z),(u+.24*r,-.5,z),(u+.24*r,.5,z),(u,.78*r,z),(u-.24*r,.5,z)] for z,r in ((-1.8,1.1),(DECK-.08,1.))],'Ciosy')
# Brick gate towers guard its end on the town side.
for s in (-.62,.62):
    lathe(q,-.2,s,[(-1.4,.27),(2.45,.27),(2.5,.33),(2.62,.33)],'Cegła',8,pi/8)
    lathe(q,-.2,s,[(2.6,.33),(3.2,.02)],'Dachówka ciemna',8,pi/8)
q.block(-.2,0,2.02,.34,1.1,.5,'Cegła')
q.block(-.45,0,-.3,.9,1.5,1.9,'Ciosy')
for i in range(6):
    # A regional train.
    u = 3.4+1.62*i
    q.block(u,0,DECK+.34,1.56,.42,.42,('f2b632','2f5f9e')[i%2] if i in (0,5) else 'eceae2')
    q.block(u,0,DECK+.4,1.4,.43,.16,'smoke')
    q.block(u,0,DECK+.57,1.5,.36,.06,'8f959b')
p.draw('Most kolejowy',0,0,0)
kolej = Linia([q.local(u,0)[:2] for u in (.2,-2.,-5.,-9.)])
pas('Bank',kolej,.2,kolej.s[-1],[(-2.1,-.35),(-.5,lambda s: DECK-.06*s),(.5,lambda s: DECK-.06*s),(2.1,-.35)],'Trawa')
pas('Gravel',kolej,.2,kolej.s[-1],[(-.34,lambda s: DECK+.03-.06*s),(.34,lambda s: DECK+.03-.06*s)],'Żwir')


# --- Life on the banks ----------------------------------------------------------------------------------------------------

group('22  •  Ludzie, tramwaj i ptaki')


def tramwaj(q, u0, v, z, n=3):
    """A low-floor tram, blue below and yellow above the windows. The livery is only like that of the town."""
    for i in range(n):
        u = u0+(i-(n-1)/2)*1.12
        q.block(u,v,z+.17,1.06,.36,.22,'2f5aa0')
        q.block(u,v,z+.38,1.05,.35,.24,'smoke')
        q.block(u,v,z+.38,1.06,.24,.2,'honey')
        q.block(u,v,z+.545,1.06,.36,.1,'f2c23a')
        for a in (-.36,-.12,.12,.36):
            for s in (-1,1):
                q.block(u+a,v+s*.176,z+.38,.05,.014,.24,'f4f0e6')
        q.block(u,v,z+.05,.7,.3,.08,'Żelazo')
        if i < n-1:
            q.block(u+.56,v,z+.33,.07,.3,.44,'Żelazo')
    for e in (-1,1):
        u = u0+e*((n-1)/2*1.12+.545)
        q.face([(u,v-e*.15,z+.27),(u,v+e*.15,z+.27),(u+e*.02,v+e*.14,z+.49),(u+e*.02,v-e*.14,z+.49)],'smoke')
    for a,c in (((0,.6),(.13,.74)),((.13,.74),(0,.86))):
        q.tube((u0+a[0],v,z+a[1]),(u0+c[0],v,z+c[1]),.01,'Żelazo',n=4)
    q.tube((u0,v-.13,z+.86),(u0,v+.13,z+.86),.01,'Żelazo',n=4)


p = city_parts()
q = Działka(p,*MOST,0.,KU_NAM)
tramwaj(q,3.6,.21,JEZDNIA)
tramwaj(q,21.4,-.21,JEZDNIA)
q.tube((-2.,.21,JEZDNIA+.87),(38.,.21,JEZDNIA+.87),.006,'Żelazo',n=3)
q.tube((-2.,-.21,JEZDNIA+.87),(38.,-.21,JEZDNIA+.87),.006,'Żelazo',n=3)
for u in range(0,38,5):
    # Lamps on the parapet.
    for s in (-1,1):
        q.vertical(u+1.2,s*1.27,JEZDNIA,JEZDNIA+.98,.018,'Żelazo',.013,6)
        lathe(q,u+1.2,s*1.27,[(JEZDNIA+.95,.03),(JEZDNIA+.98,.07),(JEZDNIA+1.07,.07),(JEZDNIA+1.1,.02)],'Latarnia',8)
p.draw('Tramwaj',0,0,0)
for i,(u,v,m) in enumerate(((.5,.56,'b8403a'),(7.6,.56,'e9e6df'),(10.4,-.56,'35557a'),(13.6,.56,'d9b04a'),(17.2,-.56,'e9e6df'),(18.6,.56,'5d7f5a'),(26.,.56,'b8403a'))):
    x, d, _ = most.local(u,v)
    saloon('Auto',x,d,JEZDNIA+.005,.86,KU_NAM+(pi if v > 0 else 0.),m)
for s,o,m in ((3.6,.5,'e9e6df'),(6.4,-.5,'3f5f7a'),(9.8,.5,'c9b48a'),(13.4,-.5,'b8403a')):
    x, d, t = droga.at(s,o)
    saloon('Auto',x,d,nasyp(s)+.03,.86,t+(pi if o > 0 else 0.),m)

r = Random(1410)
tłum = [(*miasto(r.uniform(-7.6,12.8),r.uniform(-2.15,-1.05)),BULWAR+.01,r.choice((1,2,2,3))) for _ in range(34)]
tłum += [(*miasto(u+r.uniform(-.25,.25),v),BULWAR+.04+max(0.,v)*.3,r.choice((1,2))) for u in (KLASZTORNA,ŻEGLARSKA,MOSTOWA) for v in (-.7,-.3)]
tłum += [(*miasto(r.uniform(-6.6,12.4),-2.88+.0*k),WODA+.1+(BULWAR-WODA-.1)*.8+.01,r.choice((1,2,2))) for k in range(9)]
tłum += [(*miasto(u,-3.85+r.uniform(-.12,.12)),WODA+.35,r.choice((1,2,2))) for u in (1.6,2.6,4.2,5.4)]
strollers('Torunianie',11,tłum,lato,.36)
spacer = [(x+r.uniform(-.3,.3),lewy(x)-ŚCIEŻKA+r.uniform(-.3,.3),0.,r.choice((1,2,2,3))) for x in (-16.,-11.6,-8.4,-5.2,-1.4,.6,3.4,7.7,10.6,15.,19.)]
spacer += [(x,lewy(x)-t,0.,n) for x,t,n in ((-3.2,8.4,2),(2.6,7.4,3),(-6.4,7.2,2),(6.6,8.2,2),(-.4,1.3,2),(4.6,1.2,1))]
strollers('Spacerowicze',12,spacer,lato,.4,ground=lambda x,d,z: łąka(x,d)+.04)
brzegowi = [(*brzeg.at(s,2.6+r.uniform(-.2,.2))[:2],-.24,r.choice((1,2,2))) for s in (brzeg.przy(-34.),brzeg.przy(-27.),brzeg.przy(-22.),brzeg.przy(-18.),brzeg.przy(-13.),prawa+7.,prawa+12.,prawa+18.,prawa+25.,prawa+33.)]
strollers('Na brzegu',13,brzegowi,lato,.36)
strollers('Na moście',14,[(*most.local(u,s*1.08)[:2],JEZDNIA+.01,n) for u,s,n in ((1.4,1,2),(4.6,1,1),(8.2,1,2),(12.3,1,2),(15.6,-1,1),(20.4,1,2),(24.,1,1))],lato,.34)


def rower(p, x, d, z, turn, shirt):
    """Somebody on a bicycle."""
    q = Działka(p,x,d,z,turn,1.05)
    for u in (-.13,.13):
        q.tube((u,-.008,.09),(u,.008,.09),.09,'iron',n=12)
    for a,b in (((-.13,.09),(-.04,.22)),((-.04,.22),(.1,.23)),((-.02,.09),(.1,.23)),((.13,.09),(.09,.29))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.011,shirt,n=4)
    q.tube((-.05,0,.24),(.02,0,.41),.055,shirt,.065,n=6)
    q.tube((.01,0,.39),(.1,0,.3),.02,shirt,n=4)
    q.tube((-.05,0,.24),(.02,0,.11),.027,'293445',n=4)
    lathe(q,.03,0,[(.42,.02),(.46,.045),(.52,.043),(.55,.01)],'c1845a',7)


def wędkarz(p, x, d, z, turn, coat):
    """An angler with a long rod, on a folding stool."""
    q = Działka(p,x,d,z,turn)
    q.vertical(0,0,0,.18,.05,'443b3a',n=6)
    q.tube((0,.03,.17),(.17,.03,.16),.028,'443b3a',n=4)
    q.vertical(0,0,.17,.34,.055,coat,.06,n=7)
    lathe(q,0,0,[(.34,.02),(.37,.043),(.42,.043),(.45,.055),(.47,.012)],'a98b5c',7)
    q.tube((.03,0,.26),(1.35,0,.78),.01,'Drewno',.004,n=3)
    q.block(-.2,.12,.06,.14,.1,.12,'3f6a8f')


def ławka(p, x, d, z, turn):
    q = Działka(p,x,d,z,turn)
    for u in (-.22,.22):
        q.block(u,0,.06,.04,.17,.16,'Żelazo')
    q.block(0,0,.15,.6,.18,.03,'Drewno jasne')
    q.block(0,.1,.26,.6,.03,.13,'Drewno jasne')


def mewa(p, x, d, z, turn, k=1.):
    """A gull at rest."""
    q = Działka(p,x,d,z,turn,k)
    rings(q,[[(u+a*cos(j*pi/3),b*sin(j*pi/3),h) for j in range(6)] for u,a,b,h in ((0.,.05,.03,.05),(0.,.1,.045,.09),(-.01,.09,.045,.13),(-.02,.03,.02,.15))],'f6f4ee')
    q.tube((-.03,0,.13),(-.17,0,.11),.03,'9aa3aa',.006,n=5)
    lathe(q,.09,0,[(.12,.015),(.15,.034),(.18,.03),(.2,.008)],'f6f4ee',6)
    q.tube((.115,0,.16),(.155,0,.15),.01,'e2a63a',.003,n=4)
    for s in (-1,1):
        q.tube((0,s*.015,0),(0,s*.015,.06),.006,'e2a63a',n=3)


def czapla(p, x, d, z, turn, k=1.):
    """A grey heron in the shallows."""
    q = Działka(p,x,d,z,turn,k)
    for s in (-1,1):
        q.tube((0,s*.025,-.1),(0,s*.025,.3),.009,'8a7f66',n=3)
    q.tube((-.17,0,.27),(.07,0,.38),.04,'8c979f',.055,n=6)
    for a,b in zip(((.05,.38),(.13,.47),(.09,.58),(.12,.67)),((.13,.47),(.09,.58),(.12,.67),(.17,.68))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.02,'d9dde0',.018,n=5)
    q.tube((.17,0,.68),(.29,0,.665),.012,'d9a23a',.003,n=4)


p = city_parts()
for x,turn,shirt in ((-13.,.05,'c9503f'),(-3.2,3.1,'3f6a8f'),(5.5,.1,'e2ad55'),(13.2,3.2,'5e7f63')):
    d = lewy(x)-ŚCIEŻKA-.12
    rower(p,x,d,łąka(x,d)+.04,turn,shirt)
for u,turn,shirt in ((-3.2,0.,'eff0ea'),(6.6,pi,'c9503f'),(9.9,0.,'e2ad55')):
    rower(p,*miasto(u,-1.95),BULWAR+.01,OŚ+turn,shirt)
for x,t,turn,coat in ((1.6,-OSTROGA+.3,2.5,'5e7f63'),(1.05,-4.,2.9,'39506a'),(-3.6,.9,1.35,'8d5f86'),(6.9,.8,1.8,'b7c3b0'),(13.2,-4.6,.5,'c9503f'),(-10.6,-3.4,.4,'39506a')):
    d = lewy(x)-t
    wędkarz(p,x if t > 0 else x-.16*(d-lewy(x)),d,łąka(x,d) if t > 0 else WODA+.26,turn,coat)
for x in (-9.9,-4.,.2,8.9,14.):
    d = lewy(x)-ŚCIEŻKA-.85
    ławka(p,x,d,łąka(x,d)+.01,pi)
for i in range(12):
    ławka(p,*miasto(-7.2+1.72*i,-1.08),BULWAR+.01,OŚ)
for i,(u,v) in enumerate(((9.1,-1.5),(9.75,-1.3),(10.4,-1.55),(11.05,-1.3),(2.95,-1.4),(3.55,-1.25))):
    x, d = miasto(u,v)
    p.vertical(x,d,BULWAR,BULWAR+.62,.014,'Drewno jasne',n=5)
    lathe(p,x,d,[(BULWAR+.5,.34),(BULWAR+.53,.33),(BULWAR+.68,.02)],('f4ead2','c9503f')[i%2],8,pi/8)
    p.vertical(x+.12,d-.05,BULWAR,BULWAR+.17,.09,'Drewno jasne',n=8)
for k,(a,b,l,w,turn,h) in enumerate(ławice):
    for i in range((13,5,14,5,9)[k]):
        t, q_ = r.uniform(0,tau), r.uniform(.1,.8)
        u, v = l*q_*cos(t), w*q_*sin(t)
        x, d = a+u*cos(turn)-v*sin(turn), b+u*sin(turn)+v*cos(turn)
        mewa(p,x,d,WODA+h*(1-q_*q_)-.01,r.uniform(0,tau),r.uniform(1.15,1.45))
for x,d,turn in ((-9.6,-34.3,.4),(-1.9,-32.6,2.6),(9.1,-38.9,-.3),(15.8,-36.4,2.8),(4.1,-32.,.2),(-4.6,-52.4,.3),(3.9,-52.6,2.9)):
    czapla(p,x,d,WODA+.06,turn,1.3)
p.draw('Wędkarze, rowery i ptaki',0,0,0)


# --- The edges of the picture ---------------------------------------------------------------------------------------------

group('23  •  Błonia i Rybaki')


def gmach(p, x, d, z, turn, w, l, h, wall, trim='Tynk blend'):
    """A public building of about 1900: tall windows, a gabled middle, a hipped roof."""
    q = Działka(p,x,d,z,turn)
    q.block(0,0,h/2-.1,w,l,h+.2,wall)
    q.block(0,0,.16,w+.08,l+.08,.4,'Ciosy')
    for k,(a,c) in enumerate(((w,l),(l,w),(w,l),(l,w))):
        if k in (0,3):
            f, n = Działka(q,0,0,0,k*pi/2), round(a/.46)
            for i in range(n):
                u = -a/2+(i+.5)*a/n
                for y,hh in ((.42,.4),(1.02,.46),(1.62,.34)):
                    if y+hh < h-.05:
                        okno(f,u,-c/2,y,.22,hh,trim,2)
            for y in (.94,h-.03):
                f.block(0,-c/2-.046,y,a+.1,.1,.08,trim)
    a, b, r = w/2+.08, l/2+.08, .95
    rings(q,[[(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h)],[(-a+b*.9,-.03,h+r),(a-b*.9,-.03,h+r),(a-b*.9,.03,h+r),(-a+b*.9,.03,h+r)]],'Dachówka')
    f = Działka(q,0,-l/2+.5,0)
    f.block(0,-.03,h/2,1.5,1.2,h,wall)
    spad(f,1.5,1.2,h,.75,'Dachówka',wall)
    zęby(f,1.54,h,.85,3,-.66,.14,wall,trim,.05)
    for u in (-.42,0.,.42):
        lancet(f,u,-.645,1.02,.26,.62,trim)
        lancet(f,u,-.655,1.06,.19,.52,'honey')
    arch(f,0,-.645,0.,.42,.72,.2,'Drewno')


p = city_parts()
gmach(p,-14.6,-3.4,-.06,.3,4.6,2.1,2.05,'Tynk kremowy')
gmach(p,-20.6,-9.6,-.06,.14,3.6,1.9,1.75,'Cegła')
for u,v,w,l,h,rise,wall,roof,gable in ((-12.6,3.6,1.5,1.9,1.7,.9,'Tynk łososiowy',D,'kalenica'),(-11.,4.2,1.4,1.9,1.9,.95,B,DC,'schodki')):
    dom(p,u,v,w,l,h,rise,wall,roof,gable,at=(u,v),turn=.32,od=.2,bok=True,z=-.05)
p.draw('Gmachy na Błoniach',0,0,0)
for x,d,h in ((-10.4,-9.,1.9),(-10.9,-6.2,2.1),(-11.4,-2.6,2.),(-12.6,.8,2.2),(-13.4,-8.6,1.8),(-16.3,-8.4,2.1),(-17.9,-6.2,2.3),(-17.4,-1.2,2.2),(-11.6,-12.8,1.6),(-15.6,-12.9,1.8),(-19.4,-13.4,2.),
              (-23.6,-11.4,2.3),(-25.,-15.,2.4),(-22.4,-6.,2.4),(-8.9,.6,1.9),(-9.2,3.8,2.1),(-9.9,6.6,2.1)):
    drzewo(x,d,-.08,h,1.12,drzewny.choice((lipa,dąb,brzoza)),20,10,.85)
for s,o,h in ((2.4,4.2,1.8),(5.2,4.6,2.),(8.6,3.9,1.9),(11.,4.7,2.1),(13.4,3.9,1.8),(16.,4.8,2.1),(18.6,4.,1.9),(21.4,4.7,2.),(24.,4.1,1.8),(26.8,4.8,1.9),(29.4,4.,1.7),(32.,4.7,1.8),(35.,4.1,1.6),(38.4,4.7,1.7),
              (41.6,4.1,1.5),(45.,4.6,1.6),(48.6,4.,1.4),(36.6,5.2,2.),(40.,5.3,2.2),(43.4,5.4,2.),(46.8,5.2,2.2),(50.4,5.1,2.),(54.,4.6,2.1),(58.,5.,2.),(62.,4.4,2.1),(9.8,1.2,1.1),(17.2,1.1,1.),(27.4,1.1,1.)):
    x, d, _ = brzeg.at(prawa+s,o)
    if abs(kolej.od(x,d)) > 1.5 or d > A[1]+6.:
        drzewo(x,d,-.1 if o > 2 else -.6,h*city.size(d),1.12,drzewny.choice((lipa,dąb,brzoza)),18,9,.9)
for i in range(46):
    x, d, _ = brzeg.at(drzewny.uniform(prawa+1.2,prawa+38.),drzewny.uniform(-.5,.25))
    trzciny(x,d,WODA,.62*city.size(d),9)
for i in range(15):
    x, d, _ = brzeg.at(prawa+2.6*i+drzewny.uniform(1.4,2.6),drzewny.uniform(.7,1.5))
    krzew(x,d,-.75,drzewny.uniform(.3,.55)*city.size(d))
for x,o,r_ in ((-8.9,.9,.4),(-10.6,1.,.5),(-13.6,1.1,.45),(-17.4,1.,.5),(-21.,1.1,.55)):
    a, d, _ = brzeg.at(brzeg.przy(x),o)
    krzew(a,d,-.72,r_)
gaj()

# A deck of planks above the reeds: from here everybody takes the picture of the town.
p = city_parts()
x, d = -2.7, lewy(-2.7)-2.1
q = Działka(p,x,d,-.3,.05)
for i in range(15):
    q.block(-1.26+.18*i,0,0,.165,1.7,.05,'Drewno jasne')
for u in (-1.3,0.,1.3):
    for v in (-.75,.75):
        q.vertical(u,v,-.8,0.,.05,'Drewno',n=6)
for a,b in (((-1.32,.84),(1.32,.84)),):
    n = max(2,round(hypot(b[0]-a[0],b[1]-a[1])/.33))
    for i in range(n+1):
        t = i/n
        q.vertical(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,0.,.3,.016,'Drewno',n=4)
    for z in (.16,.31):
        q.tube((*a,z),(*b,z),.018,'Drewno',n=4)
q.vertical(.7,.62,0.,.3,.02,'Żelazo',n=6)
q.tube((.7,.5,.31),(.7,.78,.36),.04,'Stal',.05,n=8)
for k,(x_,t,m) in enumerate(((3.6,8.6,'c9503f'),(-6.9,9.2,'3f6a8f'),(8.2,7.6,'e2ad55'))):
    # Blankets on the grass.
    d_ = lewy(x_)-t
    f = Działka(p,x_,d_,łąka(x_,d_)+.03,.3*k)
    for i in range(6):
        f.block(-.3+.12*i,0,.005,.12,.62,.02,m if i%2 else 'f1e6d2')
    f.block(.14,.12,.08,.18,.13,.12,'Słoma')
p.draw('Punkt widokowy',0,0,0)
strollers('Na pomoście',15,[(*q.local(u,v)[:2],-.27,n) for u,v,n in ((-.8,.45,2),(.2,.5,1),(.9,.2,2),(-.2,-.3,1))],lato,.4)


# --- Light ----------------------------------------------------------------------------------------------------------------

group('24  •  Światła')


def latarnia(p, x, d, z, h=1.05):
    lathe(p,x,d,[(z-.1,.05),(z+.07,.045),(z+.12,.025),(z+.97*h,.016)],'Żelazo',6)
    lathe(p,x,d,[(z+.95*h,.04),(z+.98*h,.075),(z+1.05*h,.086),(z+1.12*h,.066)],'Latarnia',8)
    lathe(p,x,d,[(z+1.12*h,.1),(z+1.17*h,.022)],'Żelazo',8)


p, światła = city_parts(), []
for i in range(11):
    x, d = miasto(-7.4+2.02*i,-2.14)
    latarnia(p,x,d,BULWAR)
    światła.append((x,d,BULWAR+1.08,64. if i%2 == 0 else 0.))
for i,x in enumerate((-16.4,-12.2,-7.9,-2.2,2.3,7.2,11.8,17.)):
    d = lewy(x)-ŚCIEŻKA+.72
    latarnia(p,x,d,łąka(x,d),1.1)
    światła.append((x,d,łąka(x,d)+1.15,58.))
for i,s in enumerate((brzeg.przy(-33.),brzeg.przy(-26.),brzeg.przy(-20.),brzeg.przy(-13.),prawa+6.,prawa+12.,prawa+19.,prawa+27.)):
    x, d, _ = brzeg.at(s,3.2)
    latarnia(p,x,d,-.25)
    światła.append((x,d,.8,56. if i%2 == 0 else 0.))
for u,v in ((3.3,3.4),(-1.1,3.2),(-4.1,3.4),(7.75,3.3),(-1.1,7.6),(10.1,6.2)):
    x, d = miasto(u,v)
    latarnia(p,x,d,0.,1.2)
    światła.append((x,d,1.3,52.))
p.draw('Latarnie',0,0,0)
for x,d,z,watts in światła:
    if watts:
        lamp('Bulwar • latarnia',xyz(x,d,z),watts,.1,'ffc47c')
for u in (3.7,13.7,23.7):
    lamp('Most • latarnia',xyz(*most.local(u,1.1,JEZDNIA+1.)),46.,.1,'ffd09a').visible_glossy = False


def reflektor(u, v, z, watts, cel, size=.3, tint='ffcf98'):
    lamp('Reflektor',xyz(*miasto(u,v),z),watts,size,tint,xyz(*miasto(*cel[:2]),cel[2])).visible_glossy = False


for u,cel,watts in ((-6.3,(-6.25,.2,2.2),46.),(-4.05,(-4.05,.1,1.9),46.),(-1.1,(-1.1,.1,1.8),50.),(1.3,(1.4,.1,1.1),34.),(5.2,(5.2,.1,1.1),34.),(7.75,(7.75,.1,1.8),50.),(10.8,(10.8,.1,1.5),40.)):
    reflektor(u,-1.6,BULWAR+.12,watts,cel)
for u,v,z,watts,cel in ((-1.6,5.8,1.9,150.,(.4,8.7,5.6)),(2.6,5.6,2.6,120.,(1.6,8.7,7.4)),(3.3,3.2,3.4,115.,(3.8,7.8,5.3)),(6.6,3.2,3.3,115.,(6.4,7.8,5.3)),(9.6,5.2,2.2,60.,(8.4,8.6,3.)),(-2.6,9.4,3.2,110.,(-.5,10.,5.6))):
    reflektor(u,v,z,watts,cel,.5)
lamp('Ognisko',xyz(-3.05,-43.7,-.36),20.,.08,'ff9c50')
for x,d,z,watts in ((*miasto(3.6,-5.8),.2,30.),(-3.4,-27.6,.1,15.),(17.2,-25.8,.2,18.)):
    lamp('Pokład • światło',xyz(x,d,z),watts,.12,'ffc98a').visible_glossy = False
