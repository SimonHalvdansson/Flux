"""Oradea. The Zion (Neolog) Synagogue on the south bank of the Crișul Repede, its great ribbed dome mirrored in the calm
water above a low weir.

The camera stands over the north bank and looks due south, some 180 degrees and 10.4 down. The river flows from left (east)
to right (west), the far bank runs at the angle OS to the picture plane. On the left the cable-stayed Bridge of the
Intellectuals crosses upstream. On the right the bridge of Saint Ladislaus leads the tram into Union Square: the bishop's
palace at its back, the town hall with the clock tower on its corner by the river. The Moon Church and the Black Eagle stand
on the far side of the square, so they show between the dome and that tower. Farther out the fortress on the left, Felix and
the hill of Betfia at 140 to 150 degrees, the blue Apuseni behind them, and on the right the plain with the evening sun.
The panorama is squeezed from some 130 degrees. Its order is kept but for the town hall, which stands beyond the bridge in
truth, at 264 degrees. The vineyard hills lie in the north, behind the viewer.

Everything on the two banks and on the water is written down turned over, east on the right: întoarce() at the end turns it
about the axis of the view. The far town, the fortress, the hills and the steam are written as they are seen.
"""
from math import atan, atan2, cos, exp, hypot, pi, radians, sin, sqrt, tan, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target, ochi = 10.4, 190., 3.45, 1.
tilt = radians(pitch)
aim_camera(xyz(ochi,-distance*cos(tilt),target+distance*sin(tilt)),pitch,450.)
sc['orbit_target'] = tuple(xyz(ochi,0.,target))

import backdrop as bd  # reads the camera above
from civic import lathe, polygon, rings, saloon, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments

OS = .12                    # the quay against the picture plane
SUS, JOS = -.9, -1.45       # the river above and below the weir, the streets are at 0
CHEI = -.78                 # the promenade on the near bank, close to the water
zar = Random(1692)
lens = bd.Lens()

for name,tone,shade in (
        ('Tencuială crem','f6e6c4','dcc79c'), ('Tencuială ocru','efc06a','cc9746'), ('Tencuială roz','eba79b','cf8579'), ('Tencuială verde','a5c79c','7fa57b'),
        ('Tencuială albastră','a4c3d6','7a9cb6'), ('Tencuială mentă','c3dcc4','9cbca2'), ('Tencuială somon','f2ba95','d1916f'), ('Tencuială liliac','cbb7d0','a792ae'),
        ('Stuc','fbf5e8','e2d9c6'), ('Vultur','f3dfc6','d6bb9b'), ('Zid galben','f4dba2','d9b877'), ('Dungi','cb7e55','a85f3e'),
        ('Piatră','bdb09c','938773'), ('Piatră albă','ddd3c0','b9ad97'), ('Pavaj','b3a797','94887a'), ('Dale','cdbfa9','aa9b84'), ('Asfalt','7a7773','615f5c'),
        ('Prundiș','b3a893','847b69'), ('Iarbă','7f9a48','587b37'), ('Pajiște','8ca552','648a3e'), ('Alee','d8c19a','b69d76'), ('Beton','c4bdb1','a39c90'),
        ('Pistă','c4715a','a3553f'), ('Bolovani','8f8a80','65615a')):
    surface(name,tone,.8,texture=(shade,(2.2,2.4,2.9),.014))
city_bond(surface('Zid de chei','b9ab96',.82,texture=('8a7d6a',(3.1,3.3,3.9),.018)),True)
city_paving(surface('Piața Unirii','cfc1ab',.8,texture=('ad9e88',(1.6,1.8,2.),.01)),.62,.31,OS)
for name,tone,shade in (('Țiglă','cc5f3c','99452c'), ('Țiglă veche','aa5a42','7d3e2e'), ('Țiglă deschisă','da7a4e','b05636'), ('Țiglă brună','8f5140','683729')):
    city_pantiles(name,tone,shade,rib=.12,course=.075)
city_bond(surface('Solzi verzi','5f8f6c',.5,texture=('3e6b4f',(1.3,1.5,2.),.012)),course=.1)
surface('Tablă','a9b9c3',.4,.42,('7d8f9b',(1.4,1.6,.7),.008))
surface('Nervuri','cbd6dc',.38,.45)
surface('Aramă','6fae97',.5,.25,('4a8571',(3.1,3.3,1.4),.012))
surface('Aur','f4c258',.28,.75)
surface('Fier','2f3a3b',.45,.35)
surface('Oțel alb','eef0ee',.42,.1)
surface('Lemn','9a6a43',.65,texture=('694428',(4.,4.,.6),.012))
surface('Lemn auriu','c9965a',.6,texture=('97683a',(4.,4.,.8),.008))
surface('Felinar','ffe2aa',.3,glow=5.2)
surface('Spumă','f4f9f8',.42,texture=('c4dcde',(2.6,2.6,2.6),.02))
surface('Pânză de apă','4f8b92',.12,.05,('86b3b6',(6.,2.,3.),.012))
surface('Fir de apă','a8cccd',.25,texture=('d6e8e8',(6.,2.,3.),.012))
surface('Dâră','86b0b4',.3)
surface('Bazin','6cc4c8',.08,texture=('9fdcdc',(2.,2.,2.),.006))
surface('Bronz','5c7466',.45,.4)
# The great windows are dark by day and glow when the lamps inside are lit.
surface('Vitraliu','31465a',.14)
vitraliu = material('Vitraliu').node_tree.nodes['Principled BSDF']
vitraliu.inputs['Emission Color'].default_value = color('ffae55')
for frame, phase in moments:
    key(vitraliu.inputs['Emission Strength'],'default_value',dict(night=1.35,dusk=1.,dawn=.1,evening=.03).get(phase,0.),frame)
țigle = ('Țiglă','Țiglă veche','Țiglă deschisă','Țiglă','Țiglă brună')
geamuri = ('cool','smoke','honey','cool','curtain','cool','amber','smoke','cool','honey')


class Loc(city_parts):
    """Local axes inside a shared mesh: u along the front, v away from the viewer, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), scale
        self.c, self.s = cos(turn)*scale, sin(turn)*scale

    def local(self, u, v, w=0.):
        x, d, z = self.at
        return x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w

    def add(self, vs, fs, m):
        self.into.add([self.local(*v) for v in vs],fs,m)


def neted(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def oraș(u, v):
    """From the axes of the town, u along the quay and v inland, to the scene."""
    return u*cos(OS)-v*sin(OS), -9.+u*sin(OS)+v*cos(OS)


def sud(x):
    """The foot of the quay. Below the footbridge the river turns away, towards the sunset."""
    return -9.+tan(OS)*x+(.011*(x-15.)**2 if x > 15. else 0.)


def nord(x):
    """The edge of the near bank."""
    return -53.2+.22*sin(.23*x+.6)+.09*sin(.61*x)+.055*max(0.,x-9.)-.05*max(0.,-x-11.)


class Linie:
    """A smooth line through (x, d) points. at(s, o) lies s metres along it and o metres to its left."""
    def __init__(self, points, step=.5):
        way = np.array(bd._walk(points,step))
        self.p, self.t = way[:,:2], way[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])

    def at(self, s, o=0.):
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)


def bandă(name, line, s0, s1, profile, m, step=.7):
    """Sweep a section of (offset, height) points along a line. Heights may be functions of the station."""
    n = max(2,round((s1-s0)/step))
    def vertex(i, j):
        s = s0+(s1-s0)*i/n
        o, z = profile[j]
        x, d, _ = line.at(s,o)
        return xyz(x,d,z(s) if callable(z) else z)
    return grid_mesh(name,n,len(profile)-1,vertex,m)


# The weir runs askew: from the near bank by the footbridge round to the quay below the clock tower. All the water upstream is still.
prag = Linie([(22.,-58.),(18.,-54.8),(13.4,-51.9),(8.6,-49.7),(4.2,-46.8),(-.2,-41.8),(-3.2,-33.5),(-4.6,-24.),(-5.2,-15.),(-5.3,-9.5)],.35)
_px, _pd = prag.p[::-1,0], prag.p[::-1,1]


def pe_prag(x):
    return float(np.interp(x,_px,_pd))


# --- The river ------------------------------------------------------------------------------------------------------------

group('09  •  Crișul Repede')


def undă(x, d, k=1.):
    t = .6*sin(.5*d+.7*x)+.5*sin(.7*x-.35*d)
    return k*(.0022*sin(.45*x+1.1*d+t)+.0011*cos(1.3*x-1.9*d+.7*t))


bancuri = ((-3.6,-46.6,2.3,.6,-.85,.2),(3.,-50.9,2.1,.45,-.4,.18),(-7.2,-37.,2.4,.7,-1.1,.22),(-7.6,-27.5,2.,.5,-1.35,.2),(-9.2,-47.5,1.9,.55,-.35,.17),(7.4,-51.7,1.3,.26,-.16,.13))


def vad(x, d):
    """How near the closest gravel bank lies: 1 on its edge, less on the stones."""
    best = 9.
    for a,b,l,w,turn,_ in bancuri:
        u, v = (x-a)*cos(turn)+(d-b)*sin(turn), (d-b)*cos(turn)-(x-a)*sin(turn)
        t = atan2(v/w,u/l)
        best = min(best,hypot(u/l,v/w)/(1+.13*sin(2*t+a)+.08*sin(5*t+2*b)))
    return best


def apa():
    """A mirror above the weir, and below it the shallow river that runs on over gravel."""
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .0035
    shader = nt.nodes['Principled BSDF']
    shader.inputs['Roughness'].default_value = .05
    ramp = shader.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = color('2c5a60'), color('5f9698')
    shoal, blend = nt.nodes.new('ShaderNodeAttribute'), nt.nodes.new('ShaderNodeMixRGB')
    shoal.attribute_name = 'Vad'
    nt.links.new(shoal.outputs['Fac'],blend.inputs[0])
    nt.links.new(ramp.outputs[0],blend.inputs[1])
    blend.inputs[2].default_value = color('b9ae88')
    nt.links.new(blend.outputs[0],shader.inputs['Base Color'])
    def sheet(name, x0, x1, low, high, level, rough, rows):
        n = round((x1-x0)/.5)
        def vertex(i, j):
            x = x0+(x1-x0)*i/n
            a, b = low(x), high(x)
            d = a+(b-a)*j/rows
            return xyz(x,d,level+undă(x,d,rough))
        ob = grid_mesh(name,n,rows,vertex,'Fjord')
        shallow = []
        for i in range(n+1):
            x = x0+(x1-x0)*i/n
            a, b = low(x), high(x)
            for j in range(rows+1):
                d = a+(b-a)*j/rows
                near = .75*neted(1-(d-nord(x))/2.2)
                shallow.append(max(.9*neted((1.8-vad(x,d))/.9),near) if level == JOS else .6*neted(1-(d-nord(x)-.6)/1.6))
        ob.data.attributes.new('Vad','FLOAT','POINT').data.foreach_set('value',shallow)
    sheet('Crișul • lin',-5.3,46.,lambda x: max(nord(x)-.7,pe_prag(x)-.1),lambda x: sud(x)+.3+.9*neted((x-15.4)/1.4),SUS,1.,84)
    sheet('Crișul • vad',-46.,22.,lambda x: nord(x)-.7,lambda x: pe_prag(x)-.3 if x > -5.3 else sud(x)+.3,JOS,4.5,70)


apa()
for k,(a,b,l,w,turn,h) in enumerate(bancuri):
    def pietriș(i, j):
        q, t = 1.3*i/10, tau*j/46
        q *= 1+.13*sin(2*t+a)+.08*sin(5*t+2*b)
        u, v = l*q*cos(t), w*q*sin(t)
        x, d = a+u*cos(turn)-v*sin(turn), b+u*sin(turn)+v*cos(turn)
        r = 1.3*i/10
        return xyz(x,d,JOS+h*(1-r*r)+.025*sin(3.1*u+k)*sin(4.3*v)*(1-r*r))
    grid_mesh('Fine shingle',10,46,pietriș,'Prundiș')


def cascadă():
    """Water over a sill of laid stone: glassy on the crest, in white strands on the way down, foam at its foot."""
    r = Random(77)
    n, L = 640, prag.s[-1]-.2
    profile = ((.34,SUS-.02),(.1,SUS+.006),(-.05,SUS-.01),(-.16,SUS-.06),(-.28,SUS-.15),(-.4,SUS-.25),(-.52,SUS-.35),(-.66,SUS-.44),(-.84,JOS+.05),(-1.05,JOS+.045),(-1.3,JOS+.03),(-1.6,JOS-.02))
    c = len(profile)
    way = [.1+L*i/n for i in range(n+1)]
    foot = [.16*sin(1.7*s)+.12*sin(4.3*s+1.)+.09*sin(9.1*s+.4)+r.uniform(-.05,.05) for s in way]
    def punct(i, q):
        """The point on the sheet of water at station i, q rows down from the crest."""
        j = min(int(q),c-2)
        (o0,z0), (o1,z1), t = profile[j], profile[j+1], q-j
        x, d, _ = prag.at(way[i],-(o0+(o1-o0)*t)+foot[i]*max(0.,(q-4)/(c-5)))
        return x, d, z0+(z1-z0)*t+(.013*sin(2.1*i+3.7*q) if 2.2 < q < c-1.2 else 0.)
    b, vs, lines = city_parts(), [], []
    for i,s in enumerate(way):
        # Smooth water reaches down in tongues before it breaks up into white strands.
        e = min(7.4,max(2.2,3.7+1.5*sin(2.3*s+1.4*sin(.8*s))+.9*sin(5.1*s+.6)+.6*sin(11.3*s+2.)+r.uniform(-.25,.25)))
        f = min(c-1.6,e+.35+.5*(1+sin(8.7*s+1.))+r.uniform(0.,.5))
        lines.append([0.,1.,2.,*(2+(e-2)*k/3 for k in (1,2,3)),*(e+(f-e)*k/2 for k in (1,2)),*(f+(c-1-f)*k/5 for k in (1,2,3,4,5))])
        vs += [punct(i,q) for q in lines[-1]]
    k, faces = len(lines[0]), {'Pânză de apă':[],'Fir de apă':[],'Spumă':[]}
    for i in range(n):
        thin = r.random()
        for j in range(k-1):
            m = 'Pânză de apă' if j < 5 else 'Fir de apă' if j < 7 or thin < .13 or (j > k-3 and thin > .6) else 'Spumă'
            faces[m].append((i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1))
    for m,q in faces.items():
        b.add(vs,q,m)
    # Boulders break the edge here and there.
    for i in range(104):
        s = r.uniform(1.,L)
        if i%5 == 0:
            x, d, _ = prag.at(s,r.uniform(.1,.4))
            piatră(b,x,d,SUS-.5,r.uniform(.24,.4),r.uniform(.54,.68),r)
        else:
            x, d, _ = prag.at(s,r.uniform(.7,2.))
            k = r.uniform(.08,.17) if i%4 else r.uniform(.2,.34)
            piatră(b,x,d,JOS-.05,k,.08+.75*k,r)
    b.draw('Pragul de sub sinagogă',0,0,0)
    # The foam drifts off downstream and dissolves into the lines of the current.
    b = city_parts()
    for i in range(1050):
        s, far = r.uniform(.6,L), r.random()**2.6*4.6
        x, d, t = prag.at(s,1.35+far)
        if d < nord(x)+.4 or vad(x,d) < 1.05:
            continue
        line = i%5 == 4
        a = r.uniform(.3,.8) if line else r.uniform(.04,.15)*(1-.12*far)
        w = r.uniform(.012,.022) if line else a*r.uniform(.45,.8)
        turn = .12+r.uniform(-.12,.12) if line else t+pi/2+r.uniform(-.7,.7)
        pts = [(x+e*a*cos(turn)-f*w*sin(turn),d+e*a*sin(turn)+f*w*cos(turn)) for e,f in ((-1,-.3),(-.5,-1.),(.4,-.8),(1,-.1),(.6,.8),(-.3,1.),(-.8,.5))]
        b.face([(e,f,JOS+undă(e,f,4.5)+.016) for e,f in pts],'Dâră' if line else 'Spumă')
    b.draw('Spuma pragului',0,0,0).visible_shadow = False


def piatră(p, x, d, z, r, h, rng, m=None):
    a0, rr = rng.uniform(0,6.), [r*rng.uniform(.75,1.2) for _ in range(7)]
    def ring(k, c):
        return [(x+k*q*cos(a0+tau*i/7),d+k*q*sin(a0+tau*i/7),z+c*rng.uniform(.88,1.1)) for i,q in enumerate(rr)]
    rings(p,[ring(1.,-.15),ring(1.03,.4*h),ring(.88,.8*h),ring(.55,h)],m or rng.choice(('Bolovani','Piatră','Bolovani')))


cascadă()


# --- The quay of the town ------------------------------------------------------------------------------------------------

group('10  •  Cheiul sudic')


def pe_chei(name, x0, x1, profile, m, step=.7):
    """Sweep a section of (metres inland, height) along the far bank."""
    n = max(2,round((x1-x0)/step))
    def vertex(i, j):
        x = x0+(x1-x0)*i/n
        t = atan((sud(x+.05)-sud(x-.05))/.1)
        o, z = profile[j]
        return xyz(x-o*sin(t),sud(x)+o*cos(t),z)
    return grid_mesh(name,n,len(profile)-1,vertex,m)


CAP = 15.6                  # here the wall ends and a green bank begins
pe_chei('Zidul cheiului',-46.,CAP,[(-.12,-2.6),(0.,-.1)],'Zid de chei')
pe_chei('Coronament',-46.,CAP,[(0.,-.1),(-.07,-.1),(-.07,.05),(.26,.05),(.26,-.02)],'Piatră albă')
pe_chei('Road bed',-46.,CAP,[(.24,.012),(1.75,.012)],'Dale')
pe_chei('Bank',CAP,46.,[(-1.6,-2.5),(-.4,-1.95),(.1,-1.7),(.9,-1.05),(1.9,-.35),(2.8,-.06),(4.4,0.)],'Iarbă',.8)
pe_chei('Towpath',CAP,46.,[(2.75,-.03),(2.8,.02),(3.7,.03),(3.75,0.)],'Alee',.8)
pe_chei('Bank',CAP,46.,[(4.3,.004),(8.,-.004),(13.,-.01),(19.,-.015)],'Pajiște',1.4)


def tablier(name, u0, u1, v0, v1, z, m, n=1.4):
    """A level piece of ground on the axes of the town."""
    a, b = max(1,round((u1-u0)/n)), max(1,round((v1-v0)/n))
    return grid_mesh(name,a,b,lambda i,j: xyz(*oraș(u0+(u1-u0)*i/a,v0+(v1-v0)*j/b),z),m)


tablier('Continuous park',-46.,-13.2,1.7,28.,-.055,'Pajiște')
tablier('Road bed',-13.3,-5.5,1.7,24.,.004,'Piața Unirii')
tablier('Road bed',-5.6,CAP+1.4,1.7,24.,0.,'Pavaj')


# --- Joinery and stucco ---------------------------------------------------------------------------------------------------

def geam(f, u, y, z, w, h, rama='Stuc', arc=0., fin=2, sticlă=None, cap=None):
    """A window on the wall v = y. arc is the rise of its head. fin = 2 adds sill and bars, cap a tile above it."""
    def contur(e):
        a, t = w/2+e, z+h+e-arc
        head = [(u+a*cos(pi*i/6),t+arc*sin(pi*i/6)) for i in range(7)] if arc else [(u+a,t),(u-a,t)]
        return [(u-a,z-e),(u+a,z-e),*head]
    f.face([(a,y-.014,b) for a,b in contur(.036)],rama)
    f.face([(a,y-.026,b) for a,b in contur(0.)],sticlă or zar.choice(geamuri))
    if fin > 1:
        f.block(u,y-.045,z-.055,w+.13,.09,.04,rama)
        # Bars keep off the half and the quarters of the pane.
        f.block(u+.045*w,y-.034,z+.46*h,.022,.014,.92*h,rama)
        f.block(u,y-.036,z+.64*h,w,.016,.022,rama)
    if cap:
        f.block(u,y-.03,z+h+.075,.62*w,.05,.05,cap)


def inel(q, w, l, z, h, m, out=.05):
    """A string course or a stripe round a block."""
    q.block(0,0,z,w+2*out,l+2*out,h,m)


def disc(f, u, y, z, r, m, n=10):
    f.face([(u+r*cos(tau*i/n),y,z+r*sin(tau*i/n)) for i in range(n)],m)


def acoperiș(q, w, l, h, rise, m, over=.08, fel='patru', x0=0., y0=0.):
    """A hipped or mansard roof over a body of w x l with its eaves at h."""
    a, b = w/2+over, l/2+over
    def ring(i, j, z):
        return [(x0-i,y0-j,z),(x0+i,y0-j,z),(x0+i,y0+j,z),(x0-i,y0+j,z)]
    if fel == 'mansardă':
        i, j = max(.05,a-.42*rise), max(.05,b-.42*rise)
        rings(q,[ring(a,b,h),ring(i,j,h+.72*rise),ring(max(.03,i-.8*j) if i > j else .03,max(.03,j-.8*i) if j > i else .03,h+rise)],m)
    else:
        rings(q,[ring(a,b,h),ring(max(.03,a-.8*b) if a > b else .03,max(.03,b-.8*a) if b > a else .03,h+rise)],m)
    for s in (-1,1):
        q.block(x0,y0+s*b,h+.005,2*a,.05,.05,'Stuc')
        q.block(x0+s*a,y0,h+.004,.05,2*b-.05,.05,'Stuc')


def horn(q, u, v, z0, z1, m='Țiglă brună'):
    """A chimney stack with two pots."""
    q.block(u,v,(z0+z1)/2,.17,.24,z1-z0,m)
    q.block(u,v,z1+.02,.23,.3,.05,'Stuc')
    for s in (-1,1):
        q.vertical(u,v+.065*s,z1+.04,z1+.14,.036,'Țiglă',.03,6)


def bulb(q, u, v, z, r, m, n=12, k=1., vârf='Aur'):
    """A small onion on a neck, with its ball."""
    lathe(q,u,v,[(z-.02,.82*r),(z+.04*k,1.08*r),(z+.05*k,.86*r),(z+.55*r*k,1.06*r),(z+1.05*r*k,.92*r),(z+1.5*r*k,.5*r),(z+1.9*r*k,.17*r),(z+2.4*r*k,.05*r)],m,n)
    lathe(q,u,v,[(z+2.35*r*k,.02*r),(z+2.45*r*k,.13*r),(z+2.6*r*k,.13*r),(z+2.7*r*k,.03*r)],vârf,6)


# --- The Zion Synagogue ---------------------------------------------------------------------------------------------------

group('11  •  Sinagoga Neologă Sion')
SIN = 4.15, 4.55            # its middle on the axes of the town
LAT, ÎNALT = 5.3, 4.55


def maur(w, h, n=12):
    """The outline of a horseshoe arch from its sill."""
    r = .56*w
    zc = h-r
    a0 = -acos_(.5*w/r)
    return [(-w/2,0.),(w/2,0.),*((r*cos(a0+(pi-2*a0)*i/n),zc+r*sin(a0+(pi-2*a0)*i/n)) for i in range(n+1))]


def acos_(v):
    return atan2(sqrt(max(0.,1-v*v)),v)


def fereastră_maură(f, u, y, z, w, h, fin=2, sticlă='Vitraliu'):
    """One of the great windows: three lights below, and a lacework rosette of wood and coloured glass in the arch."""
    for e,o,m in ((.13,.02,'Stuc'),(.075,.034,'Dungi'),(.035,.048,'Lemn auriu')):
        f.face([(u+a*(1+2*e/w),y-o,z-e*.5+b*(1+1.4*e/h)) for a,b in maur(w,h)],m)
    f.face([(u+a,y-.06,z+b) for a,b in maur(w,h)],sticlă)
    r = .56*w
    zc = z+h-r
    if fin < 2:
        return
    for t in (-.19,.19):
        f.block(u+t*w,y-.07,z+(zc-z)*.47,.03,.02,(zc-z)*.94,'Lemn auriu')
    for t in (.3,.62):
        f.block(u,y-.074,z+(zc-z)*t,w,.02,.026,'Lemn auriu')
    f.block(u,y-.078,zc-.44*r,1.02*w,.03,.05,'Lemn auriu')
    for i in range(8):
        # Eight petals round an open eye.
        a = tau*i/8
        f.face([(u+k*r*cos(a+e),y-.068,zc+k*r*sin(a+e)) for k,e in ((.36,0.),(.55,-.27),(.76,-.24),(.88,0.),(.76,.24),(.55,.27))],('honey','amber')[i%2])
        a += pi/8
        f.tube((u+.26*r*cos(a),y-.074,zc+.26*r*sin(a)),(u+.94*r*cos(a),y-.074,zc+.94*r*sin(a)),.013,'Lemn auriu',n=3)
    disc(f,u,y-.07,zc,.24*r,'honey',10)
    pts = [(u+.27*r*cos(tau*i/10),y-.076,zc+.27*r*sin(tau*i/10)) for i in range(10)]
    for p0,p1 in zip(pts,pts[1:]+pts[:1]):
        f.tube(p0,p1,.016,'Lemn auriu',n=3)


def creneluri(f, u0, u1, y, z, n, m, h=.24, gr=.12):
    """The stepped crest of the parapet."""
    t = (u1-u0)/n
    for i in range(n):
        u = u0+(i+.5)*t
        f.block(u,y,z+.32*h,.72*t,gr,.64*h,m)
        f.block(u,y,z+.82*h,.36*t,gr-.02,.36*h,m)


def latura(f, y, fin=2):
    """One front of the cube: a bay on each side of a projecting middle with four pilasters and three great windows."""
    b, out, top = 1.52, .3, 4.98
    f.block(0,y-out/2+.02,top/2-.1,2*b,out+.04,top+.2,'Zid galben')
    for i in range(11):
        f.block(0,y-out/2+.02,.62+.37*i,2*b+.02,out+.06,.115,'Dungi')
    f.block(0,y-out/2+.015,.2,2*b+.1,out+.13,.6,'Piatră')
    w = y-out
    for u in (-1.41,-.49,.49,1.41):
        f.block(u,w-.05,2.3,.2,.12,4.2,'Zid galben')
        f.block(u,w-.055,.58,.27,.16,.24,'Stuc')
        f.block(u,w-.055,4.36,.27,.16,.14,'Stuc')
        f.block(u,w-.02,4.98,.2,.2,1.1,'Zid galben')
        f.block(u,w-.02,5.5,.27,.27,.07,'Stuc')
        bulb(f,u,w-.02,5.54,.12,'Tablă',10,1.2)
    for i,u in enumerate((-.95,0.,.95)):
        fereastră_maură(f,u,w,1.3,.56,2.72,fin)
        geam(f,u,w,.5,.32,.42,'Stuc',.14,min(fin,2),'curtain')
        f.block(u,w-.03,1.14,.74,.09,.08,'Stuc')
    for i,u in enumerate((-2.06,2.06)):
        fereastră_maură(f,u,y,1.3,.56,2.5,fin)
        geam(f,u,y,.5,.32,.42,'Stuc',.14,min(fin,2),'cool')
        f.block(u,y-.03,1.14,.74,.08,.08,'Stuc')
    for z,h,o in ((4.44,.07,.05),(4.72,.1,.1)):
        f.block(0,w-.03,z,2*b+.08,o+.06,h,'Stuc')
    for i in range(15):
        f.block(-b+.1+(2*b-.2)*i/14,w-.045,4.6,.08,.09,.16,'Dungi')
    creneluri(f,-b+.24,b-.24,w+.06,4.98,9,'Zid galben',.3)


def cupola(q):
    """The drum with its sixteen windows, the great bulbous dome with ribs of sheet metal, and the lantern."""
    lathe(q,0,0,[(4.5,2.12),(4.92,2.1),(4.96,2.0)],'Zid galben',32)
    lathe(q,0,0,[(4.93,1.93),(5.98,1.93)],'Zid galben',32,caps=False)
    for z,h in ((5.06,.1),(5.78,.09)):
        lathe(q,0,0,[(z,1.93),(z+.005,1.955),(z+h,1.955),(z+h+.005,1.93)],'Dungi',32,caps=False)
    lathe(q,0,0,[(5.9,1.93),(5.93,2.06),(6.0,2.08),(6.03,2.17),(6.1,2.17),(6.12,2.02)],'Stuc',32)
    for i in range(16):
        f = Loc(q,0,0,0,tau*(i+.5)/16)
        geam(f,0,-1.945,5.14,.36,.68,'Stuc',.18,1,('honey','amber','honey','cool')[i%4])
        f.block(.02,-1.985,5.44,.026,.016,.6,'Stuc')
        g = Loc(q,0,0,0,tau*i/16)
        g.vertical(0,-1.97,5.08,5.78,.058,'Stuc',.05,7)
        g.block(0,-1.97,5.82,.17,.15,.08,'Stuc')
        g.block(0,-1.97,5.06,.17,.15,.07,'Stuc')
    prof = [(6.1,2.06),(6.22,2.18),(6.45,2.29),(6.75,2.35),(7.05,2.34),(7.35,2.26),(7.65,2.11),(7.95,1.89),(8.22,1.62),(8.46,1.31),(8.68,.97),(8.86,.66),(8.98,.44)]
    lathe(q,0,0,prof,'Tablă',32,tau/64,caps=False)
    for i in range(32):
        a = tau*(i+.5)/32
        c, s = cos(a), sin(a)
        big = i%2 == 0
        w, up_ = (.042,.05) if big else (.014,.018)
        for (z0,r0),(z1,r1) in zip(prof,prof[1:]):
            if not big and z0 > 8.4:
                continue
            k0, k1 = min(1.,r0/1.2), min(1.,r1/1.2)
            vs = [(r0*c-w*k0*s,r0*s+w*k0*c,z0),(r0*c+w*k0*s,r0*s-w*k0*c,z0),((r0+up_)*c,(r0+up_)*s,z0),
                  (r1*c-w*k1*s,r1*s+w*k1*c,z1),(r1*c+w*k1*s,r1*s-w*k1*c,z1),((r1+up_)*c,(r1+up_)*s,z1)]
            q.add(vs,[(1,2,5,4),(2,0,3,5)],'Nervuri' if big else 'Tablă')
    lathe(q,0,0,[(8.93,.5),(8.97,.56),(9.06,.56),(9.1,.42),(9.16,.36)],'Nervuri',16)
    lathe(q,0,0,[(9.12,.31),(9.72,.31)],'Stuc',16,caps=False)
    for i in range(8):
        f = Loc(q,0,0,0,tau*i/8)
        geam(f,0,-.318,9.2,.13,.42,'Stuc',.065,1,'amber')
    lathe(q,0,0,[(9.68,.32),(9.72,.42),(9.79,.42),(9.82,.33)],'Nervuri',16)
    lathe(q,0,0,[(9.8,.34),(9.9,.4),(10.02,.39),(10.16,.27),(10.28,.14),(10.4,.05)],'Tablă',16)
    lathe(q,0,0,[(10.37,.02),(10.43,.075),(10.52,.075),(10.58,.02),(10.7,.014)],'Aur',10)
    for t in (0.,pi):
        # The star of David.
        pts = [(.2*sin(t+tau*i/3),0.,10.88+.2*cos(t+tau*i/3)) for i in range(3)]
        for a,b in zip(pts,pts[1:]+pts[:1]):
            q.tube(a,b,.021,'Aur',n=4)


def sinagoga(p):
    q = Loc(p,*oraș(*SIN),0.,OS+.05)
    a = LAT/2
    q.block(0,0,ÎNALT/2-.11,LAT,LAT,ÎNALT+.2,'Zid galben')
    for i in range(11):
        inel(q,LAT,LAT,.62+.37*i,.115,'Dungi',.012)
    inel(q,LAT,LAT,.2,.6,'Piatră',.05)
    for z,h,o in ((4.3,.06,.05),(4.5,.1,.12)):
        inel(q,LAT,LAT,z,h,'Stuc',o)
    for k in range(4):
        f = Loc(q,0,0,0,k*pi/2)
        latura(f,-a,2 if k in (0,1,3) else 1)
        for s in (-1,1):
            creneluri(f,s*1.95-.42,s*1.95+.42,-a+.08,4.54,3,'Zid galben',.3)
    for i in (-1,1):
        for j in (-1,1):
            u, v = i*(a-.14), j*(a-.14)
            q.block(u,v,2.55,.62,.62,5.1,'Zid galben')
            for n in range(12):
                q.block(u,v,.62+.37*n,.645,.645,.115,'Dungi')
            q.block(u,v,.2,.74,.74,.6,'Piatră')
            q.block(u,v,5.1,.76,.76,.1,'Stuc')
            lathe(q,u,v,[(5.14,.27),(5.62,.27),(5.65,.35),(5.72,.35)],'Zid galben',8,pi/8)
            for k in range(4):
                f = Loc(q,u,v,0,k*pi/2)
                geam(f,0,-.256,5.2,.12,.32,'Stuc',.06,1,'smoke')
            bulb(q,u,v,5.72,.28,'Tablă',12,1.15)
    b = a-.12
    rings(q,[[(-b,-b,4.56),(b,-b,4.56),(b,b,4.56),(-b,b,4.56)],[(-1.6,-1.6,5.0),(1.6,-1.6,5.0),(1.6,1.6,5.0),(-1.6,1.6,5.0)]],'Tablă')
    cupola(q)
    # A small garden terrace on the river side.
    q.block(0,-a-.62,.05,4.7,.62,.1,'Dale')


p = city_parts()
sinagoga(p)
p.draw('Sinagoga Sion',0,0,0)


# --- The town hall and its clock tower ------------------------------------------------------------------------------------

group('12  •  Primăria și turnul cu ceas')
PRIM = -3.32, 4.55
PW, PL, PH = 4.15, 5.2, 3.45


def ceas(f, y, z, r):
    def inele(a, b, out, m, n=28):
        for i in range(n):
            t, s = tau*i/n, tau*(i+1)/n
            pts = [(k*sin(e),out,z+k*cos(e)) for k,e in ((a,s),(a,t),(b,t),(b,s))]
            f.face(pts if a else pts[1:],m)
    inele(.86*r,1.08*r,y-.03,'Aur')
    inele(0.,.92*r,y-.02,'Stuc')
    for i in range(12):
        t = tau*i/12
        k, h, w = .72*r, (.22 if i%3 == 0 else .13)*r, .035*r
        a, b = (sin(t),cos(t)), (cos(t)*w,-sin(t)*w)
        f.face([(a[0]*(k+e*h/2)+g*b[0],y-.034,z+a[1]*(k+e*h/2)+g*b[1]) for e,g in ((-1,-1),(-1,1),(1,1),(1,-1))][::-1],'Fier')
    for t,k,w,o in ((.62,.74,.05,.05),(-.95,.52,.07,.044)):
        a, b = (sin(t),cos(t)), (cos(t)*w*r,-sin(t)*w*r)
        f.face([(a[0]*e*r+g*b[0],y-o,z+a[1]*e*r+g*b[1]) for e,g in ((-.14,-1),(-.14,1),(k,.4),(k,-.4))][::-1],'Fier')


def balustradă(f, u0, u1, y, z, h=.24, m='Stuc', pas=.13, gr=.07):
    """A stone balustrade on a wall top."""
    n = max(2,round((u1-u0)/pas))
    f.block((u0+u1)/2,y,z+.02,u1-u0,gr+.03,.04,m)
    f.block((u0+u1)/2,y,z+h,u1-u0,gr+.03,.05,m)
    for i in range(n):
        f.block(u0+(i+.5)*(u1-u0)/n,y,z+h/2,.05,.05,h,m)


def coloană(f, u, v, z0, z1, r, m='Stuc'):
    lathe(f,u,v,[(z0,1.4*r),(z0+.06,1.4*r),(z0+.09,1.05*r),(z1-.14,.88*r),(z1-.1,1.25*r),(z1-.03,1.45*r),(z1,1.45*r)],m,9)


def turnul(p):
    """Fifty metres high, square, with two galleries above each other and a clock on every side."""
    q, a = Loc(p,*oraș(PRIM[0]-PW/2+.6,PRIM[1]-PL/2+.52),0.,OS), .62
    q.block(0,0,3.7,2*a,2*a,7.6,'Tencuială crem')
    q.block(0,0,.28,2*a+.14,2*a+.14,.76,'Piatră')
    for i in range(17):
        # Rusticated corners.
        for s in (-1,1):
            for t in (-1,1):
                k = .3 if i%2 else .22
                q.block(s*(a-k/2+.018),t*(a-k/2+.018),.82+.36*i,k,k,.26,'Stuc')
    for z,h,o in ((3.72,.12,.09),(5.86,.1,.08),(7.38,.12,.14),(7.52,.1,.24)):
        inel(q,2*a,2*a,z,h,'Stuc',o)
    for k in range(4):
        f = Loc(q,0,0,0,k*pi/2)
        for z,h in ((1.1,.5),(2.3,.6)):
            geam(f,0,-a-.004,z,.26,h,'Stuc',.13,2)
        for u in (-.2,.2):
            geam(f,u,-a-.009,4.12,.22,1.2,'Stuc',.11,1,'smoke')
        f.block(0,-a-.03,3.98,.8,.08,.07,'Stuc')
        ceas(f,-a-.02,6.62,.46)
        for i in range(9):
            f.block(-a+.02+(2*a-.04)*i/8,-a-.1,7.4,.07,.2,.14,'Stuc')
        balustradă(f,-a-.16,a+.16,-a-.16,7.56,.26)
        # The open stage between the galleries.
        geam(f,0,-.505,7.78,.4,.98,'Stuc',.2,1,'reveal')
        for s in (-1,1):
            f.block(s*.4,-.52,8.25,.16,.08,1.36,'Stuc')
        balustradă(f,-.6,.6,-.6,9.02,.2,pas=.12)
    q.block(0,0,8.25,.98,.98,1.42,'Tencuială crem')
    for z,h,o in ((8.88,.08,.06),(8.98,.08,.16)):
        inel(q,.98,.98,z,h,'Stuc',o)
    lathe(q,0,0,[(9.0,.36),(9.72,.36),(9.74,.46),(9.82,.46)],'Tencuială crem',8,pi/8)
    for k in range(8):
        f = Loc(q,0,0,0,k*pi/4)
        geam(f,0,-.336,9.1,.15,.5,'Stuc',.075,1,'amber')
    lathe(q,0,0,[(9.8,.47),(9.9,.45),(10.06,.36),(10.26,.29),(10.5,.24),(10.76,.12),(10.98,.045)],'Aramă',12)
    lathe(q,0,0,[(10.94,.02),(11.,.07),(11.09,.07),(11.15,.02),(11.5,.01)],'Aur',8)


def primăria(p):
    q = Loc(p,*oraș(*PRIM),0.,OS)
    q.block(0,0,PH/2-.1,PW,PL,PH+.2,'Tencuială crem')
    q.block(0,0,.5,PW+.08,PL+.08,1.24,'Piatră albă')
    for z in (.32,.55,.78,1.0):
        inel(q,PW,PL,z,.03,'Piatră',.048)
    for z,h,o in ((1.16,.08,.08),(2.36,.05,.04),(3.32,.07,.07),(3.45,.09,.16)):
        inel(q,PW,PL,z,h,'Stuc',o)
    def rând(f, y, us, fin=2):
        for i,u in enumerate(us):
            geam(f,u,y-.045,.3,.3,.66,'Stuc',.15,min(fin,1),zar.choice(('cool','honey','amber')))
            geam(f,u,y,1.42,.28,.68,'Stuc',0.,fin)
            if i%2 == 0:
                f.face([(u-.24,y-.04,2.2),(u+.24,y-.04,2.2),(u,y-.04,2.32)],'Stuc')
            else:
                f.block(u,y-.03,2.21,.44,.07,.05,'Stuc')
            geam(f,u,y,2.56,.27,.5,'Stuc',.07,fin)
    front = [-.42+.5*i for i in range(5)]
    rând(q,-PL/2,front)
    for u in (-.67,-.17,.33,.83,1.33,1.83):
        q.block(u,-PL/2-.03,2.28,.1,.07,2.0,'Stuc')
    balustradă(q,-.75,PW/2,-PL/2-.06,PH+.05)
    # The main front with its columns looks on the square, to the left.
    f = Loc(q,0,0,0,-pi/2)
    rând(f,-PW/2,[-1.0+.5*i for i in range(8)])
    f.block(.75,-PW/2-.24,.54,2.0,.5,1.3,'Piatră albă')
    f.block(.75,-PW/2-.26,3.24,2.1,.56,.24,'Stuc')
    for u in (-.15,.45,1.05,1.65):
        coloană(f,u,-PW/2-.36,1.2,3.12,.085)
    polygon(f,[(-.32,3.36),(1.82,3.36),(.75,3.92)],-PW/2-.5,.5,'Tencuială crem')
    for k in (1,2):
        f = Loc(q,0,0,0,k*pi/2)
        a, b = (PL,PW) if k == 1 else (PW,PL)
        n = round(a/.5)
        rând(f,-b/2,[-a/2+(i+.5)*a/n for i in range(n)],1)
    acoperiș(q,PW-.1,PL-.1,PH+.04,1.12,'Țiglă',.02)
    for u,v in ((.9,.7),(1.1,-1.2),(-.8,1.5)):
        horn(q,u,v,3.9,4.62)
    for i in range(3):
        lucarnă(q,-.1+.75*i,-PL/2+.52,PH+.32,.3,.26,1.12/(.8*PW/2+.1),'Țiglă','Stuc')


def lucarnă(q, u, v, z, w, f, k, dach, wall, sticlă='smoke'):
    """A dormer with a round head whose front stands at v, on a slope of pitch k."""
    far = v+(f+.4*w)/k
    arc = [(u+.5*w*cos(pi*i/4),z+f+.4*w*sin(pi*i/4)) for i in range(5)]
    q.face([(u-w/2,v,z),(u+w/2,v,z),*((a,v,b) for a,b in arc)],wall)
    q.face([(u-.31*w,v-.014,z+.03),(u+.31*w,v-.014,z+.03),(u+.31*w,v-.014,z+.92*f),(u-.31*w,v-.014,z+.92*f)],sticlă)
    for s in (-1,1):
        q.face([(u+s*w/2,v,z),(u+s*w/2,v+f/k,z+f),(u+s*w/2,v,z+f)][::s],wall)
    big = [(u+.6*w*cos(pi*i/4),z+f-.02+.5*w*sin(pi*i/4)) for i in range(5)]
    for (a,b),(c,e) in zip(big,big[1:]):
        q.face([(a,v-.05,b),(a,v+(b-z)/k+.02,b),(c,v+(e-z)/k+.02,e),(c,v-.05,e)],dach)


p = city_parts()
primăria(p)
turnul(p)
p.draw('Primăria',0,0,0)


# --- Fronts of the Secession ----------------------------------------------------------------------------------------------

group('13  •  Palate Secession')
FORME = {
    'val':      ((1,0),(1,.1),(.93,.2),(.76,.25),(.64,.36),(.6,.54),(.5,.69),(.33,.74),(.25,.84),(.16,.96),(0,1)),
    'clopot':   ((1,0),(.98,.08),(.86,.17),(.7,.34),(.6,.57),(.48,.8),(.28,.95),(0,1)),
    'potcoavă': ((1,0),(1,.17),(.86,.2),(.74,.21),(.79,.42),(.75,.66),(.57,.87),(.31,.97),(0,1)),
    'lalea':    ((1,0),(1.03,.14),(.97,.3),(.82,.37),(.66,.35),(.6,.46),(.64,.64),(.53,.85),(.3,.96),(0,1)),
    'scut':     ((1,0),(1,.2),(.84,.22),(.77,.34),(.73,.52),(.55,.54),(.5,.64),(.46,.8),(.28,.87),(.2,.97),(0,1)),
}


def contur(fel, a, h, n=3):
    """The curved outline of a gable, from its right foot over the crest to the left one."""
    pts = [*FORME[fel],(-FORME[fel][-2][0],FORME[fel][-2][1])]
    half = []
    for i in range(len(pts)-2):
        p0, p1, p2, p3 = pts[max(0,i-1)], pts[i], pts[i+1], pts[i+2]
        for j in range(n):
            t = j/n
            half.append(tuple(.5*(2*q+(r-o)*t+(2*o-5*q+4*r-s)*t*t+(3*q-o-3*r+s)*t**3) for o,q,r,s in zip(p0,p1,p2,p3)))
    half = [(a*x,h*max(0.,z)) for x,z in half]
    return half+[(0.,h)]+[(-x,z) for x,z in half[::-1]]


def fronton(f, u, y, z, a, h, fel, zid, accent, fin=2, gr=.16, geam_=True):
    """A gable of the Secession with its white coping, a window and an inlay of glazed tiles."""
    line = contur(fel,a,h,3 if fin > 1 else 2)
    polygon(f,[(u+x,z+b) for x,b in line],y,gr,zid)
    k = .06 if fin > 1 else .05
    for (x0,z0),(x1,z1) in zip(line,line[1:]):
        c0, c1 = (x0*(1-k/a),z0-k*(.3+.7*z0/h)), (x1*(1-k/a),z1-k*(.3+.7*z1/h))
        f.face([(u+x0,y-.045,z+z0+.02),(u+x1,y-.045,z+z1+.02),(u+c1[0],y-.045,z+c1[1]),(u+c0[0],y-.045,z+c0[1])][::-1],'Stuc')
        f.face([(u+x0,y-.045,z+z0+.02),(u+x0,y+gr+.02,z+z0+.02),(u+x1,y+gr+.02,z+z1+.02),(u+x1,y-.045,z+z1+.02)],'Stuc')
        f.face([(u+c0[0],y-.045,z+c0[1]),(u+c1[0],y-.045,z+c1[1]),(u+c1[0],y+.004,z+c1[1]),(u+c0[0],y+.004,z+c0[1])],'Stuc')
    if geam_:
        for t in (-.2,.2) if a > .8 else (0.,):
            geam(f,u+t*a,y,z+.12*h,.24*min(1.,a),.36*h,'Stuc',.1*min(1.,a),fin)
        floare(f,u,y-.012,z+.72*h,.15*min(h,1.1),accent,fin)
        if fin > 1:
            for s in (-1,1):
                disc(f,u+s*.62*a,y-.012,z+.16*h,.05,accent,8)
    lathe(f,u,y+gr/2,[(z+h,.03),(z+h+.05,.07),(z+h+.13,.07),(z+h+.2,.015)],'Stuc',7)


def floare(f, u, y, z, r, accent, fin=2):
    """A folk flower in glazed tiles."""
    disc(f,u,y,z,1.05*r,'Stuc',14 if fin > 1 else 8)
    for i in range(6 if fin > 1 else 4):
        a = tau*i/(6 if fin > 1 else 4)+pi/2
        disc(f,u+.6*r*cos(a),y-.008,z+.6*r*sin(a),.3*r,accent,7)
    disc(f,u,y-.014,z,.26*r,'Aur',8)


def balcon(f, u, y, z, w, accent=None):
    """A balcony whose iron belly bulges outwards."""
    f.block(u,y-.14,z,w,.28,.05,'Stuc')
    n = max(4,round(w/.075))
    for i in range(n+1):
        a = u-w/2+.02+(w-.04)*i/n
        f.tube((a,y-.25,z+.02),(a,y-.31,z+.1),.008,'Fier',n=3)
        f.tube((a,y-.31,z+.1),(a,y-.26,z+.25),.008,'Fier',n=3)
    f.block(u,y-.26,z+.255,w,.024,.022,'Fier')
    for s in (-1,1):
        f.block(u+s*(w/2-.01),y-.13,z+.255,.022,.26,.022,'Fier')


def cupă(q, u, v, z, r, m, k=1., n=12):
    """The bell-shaped cap of a corner turret."""
    lathe(q,u,v,[(z,1.16*r),(z+.05,1.2*r),(z+.09,1.1*r),(z+.5*r*k,1.05*r),(z+1.0*r*k,.88*r),(z+1.5*r*k,.56*r),(z+1.9*r*k,.3*r),(z+2.3*r*k,.17*r),(z+2.7*r*k,.13*r),(z+3.0*r*k,.02*r)],m,n)
    lathe(q,u,v,[(z+2.95*r*k,.02),(z+3.*r*k+.04,.06),(z+3.*r*k+.12,.06),(z+3.*r*k+.34,.008)],'Aur',6)


def palat(p, u, v, w, l, h, zid, accent, dach, fel, *, fin=2, et=3, erker=0, colț=0, balcoane=True, od=0., rise=1., gh=None, ga=None, gu=0., mansardă=False, turn=OS, at=None, z=0.):
    """A town house of about 1908 whose front stands at v, u is its middle. Nothing below od is ever seen.

    erker puts closed oriels on the front, colț a turret on the right (1) or the left (-1) corner.
    ga and gh are half the width and the height of the gable, gu its place."""
    x, d = at or oraș(u,v+l/2)
    q, y = Loc(p,x,d,z,turn), -l/2
    q.block(0,0,h/2-.1,w,l,h+.2,zid)
    h0 = .98 if h > 2.4 else .8
    step = (h-.14-h0)/(et-1)
    n = max(3,round(w/.47))
    if od < .4:
        q.block(0,0,.12,w+.06,l+.06,.44,'Piatră albă')
    for side in (0,1,3):
        f = Loc(q,0,0,0,side*pi/2)
        a, b = (w,l) if side == 0 else (l,w)
        m = n if side == 0 else max(2,round(a/.55))
        fi = fin if side == 0 else min(fin,1)
        t = (a-.1)/m
        for i in range(m):
            c = -a/2+.05+(i+.5)*t
            if od < .5 and side == 0:
                geam(f,c,-b/2,.2,.66*t,h0-.36,'Stuc',.2*t,fi,zar.choice(('honey','amber','cool','curtain','honey')))
            for k in range(et-1):
                low = h0+k*step+.13
                if low+.3 < od:
                    continue
                round_ = (.05,.12,.0)[(k+(1 if side else 0))%3]
                geam(f,c,-b/2,low,.26,step-.34,'Stuc',round_,fi,None,accent if fi > 1 and k == 0 else None)
        for k in range(et-1):
            low = h0+k*step
            if low > od:
                f.block(0,-b/2-.02,low,a+.02,.08,.06,'Stuc')
        if side == 0 and fin > 1:
            for i in range(m+1):
                c = -a/2+.05+i*t
                f.block(c,-b/2-.016,(h0+h)/2,.065,.05,h-h0-.1,'Stuc')
                disc(f,c,-b/2-.046,h-.32,.046,accent,8)
                f.block(c,-b/2-.044,h-.5,.03,.012,.2,accent)
        f.block(0,-b/2-.05,h-.04,a+.1,.14,.09,'Stuc')
    for e in range(erker):
        # Closed oriels swell out of the wall over two floors.
        c = (0. if erker == 1 else (-.27,.27)[e])*w+(gu if erker == 1 else 0.)
        r, z0, z1 = .34, h0+.08, h-.12
        ring = lambda k, zz: [(c+r*k*a_,y-b_*k,zz) for a_,b_ in ((-1.15,-.02),(-.72,.24),(.72,.24),(1.15,-.02))]
        rings(q,[ring(.5,z0-.3),ring(1.,z0),ring(1.,z1)],zid)
        rings(q,[ring(1.08,z1),ring(1.08,z1+.06),ring(.7,z1+.22),ring(.1,z1+.3)],'Aramă')
        for k in range(et-1):
            low = h0+k*step+.2
            if low > od:
                geam(q,c,y-.244,low,.36,step-.4,'Stuc',.08,fin,('honey','cool')[k%2])
        if fin > 1:
            floare(q,c,y-.262,z0+step-.13,.09,accent)
    if fin > 1 and balcoane:
        for i in range(n):
            c = -w/2+.05+(i+.5)*(w-.1)/n
            if i%3 == 1 and not (erker and abs(c-(gu if erker == 1 else 0.)) < .7):
                balcon(q,c,y,h0+step+.06,.42)
    a, gh = ga or .34*w, gh or .3*w+.25
    if fel:
        fronton(q,gu,y-.03,h,a,gh,fel,zid,accent,fin)
        # A little cross roof runs back from the gable.
        for s in (-1,1):
            q.face([(gu+s*.8*a,y+.1,h+.02),(gu+s*.8*a,y+.62*l,h+.02),(gu,y+.62*l,h+.78*gh),(gu,y+.1,h+.78*gh)][::s],dach)
    if fin > 1:
        for s in (-1,1):
            room = w/2-a-abs(gu) if fel else 0.
            if room > .2:
                for c in np.arange(gu+s*(a+.14),s*(w/2-.04),s*.27) if s*gu <= 0 else ():
                    q.block(float(c),y-.01,h+.1,.12,.12,.2,'Stuc')
    acoperiș(q,w,l,h,rise,dach,.07,'mansardă' if mansardă else 'patru')
    horn(q,-.3*w,.12*l,h+.35*rise,h+rise+.26)
    if w > 2.:
        horn(q,.32*w,.2*l,h+.3*rise,h+rise+.2)
    if colț:
        r, s = .4, colț
        lathe(q,s*(w/2-.12),y+.12,[(h0-.32,.1),(h0-.02,r),(h+.5,r),(h+.53,1.12*r),(h+.6,1.12*r)],zid,10)
        for i in range(10):
            f = Loc(q,s*(w/2-.12),y+.12,0,tau*i/10)
            for k in range(et-1):
                if h0+k*step+.12 > od-.2:
                    geam(f,0,-.955*r,h0+k*step+.13,.15,step-.34,'Stuc',.05,1)
            geam(f,0,-.955*r,h+.12,.14,.3,'Stuc',.07,1,'honey')
        cupă(q,s*(w/2-.12),y+.12,h+.6,r,'Aramă')
    return q


R, V, O, A, M, SO, LI, C = ('Tencuială '+k for k in ('roz','verde','ocru','albastră','mentă','somon','liliac','crem'))
T, TV, TD, TB = 'Țiglă','Țiglă veche','Țiglă deschisă','Țiglă brună'
p = city_parts()
# Along the quay, on both sides of the synagogue.
palat(p,-.02,1.95,1.95,4.4,3.15,R,'3f8a86',TB,'lalea',erker=1,ga=.86,gh=1.2,rise=.95)
palat(p,8.45,1.95,2.45,4.3,3.2,V,'c9543c',T,'val',erker=1,ga=1.02,gh=1.35,rise=1.05)
palat(p,10.95,1.95,2.3,4.2,3.35,O,'3d6f9a',TV,'potcoavă',colț=1,ga=.72,gh=1.05,gu=-.25,rise=1.05,mansardă=True)
palat(p,13.25,1.95,2.15,4.2,2.95,A,'e0a03c',TD,'clopot',erker=1,ga=.84,gh=1.15,rise=1.)
p.draw('Palate la Criș',0,0,0)
p = city_parts()
# The far side of Independence Street. Only the upper floors look over the first row.
palat(p,6.9,9.4,2.5,4.,3.3,SO,'4f8a5a',TV,'scut',fin=1,od=1.5,ga=.9,gh=1.15)
palat(p,9.55,9.4,2.6,4.,3.2,C,'b5473a',T,None,fin=1,od=1.5,colț=-1,rise=1.15,mansardă=True)
palat(p,12.2,9.4,2.5,4.,3.45,R,'3d6f9a',TB,'clopot',fin=1,od=1.5,ga=.95,gh=1.2)
palat(p,14.7,9.4,2.3,4.,3.,M,'c9543c',TD,None,fin=1,od=1.2,rise=1.05)
palat(p,17.05,8.8,2.1,4.,2.8,LI,'d9a03a',T,'potcoavă',fin=1,od=.6,ga=.7,gh=1.)
for u,w,h,zid,dach,fel,rise in ((5.75,2.6,2.7,A,TB,None,1.),(8.45,2.6,2.9,O,T,None,1.1),(11.1,2.5,2.6,V,TV,'potcoavă',.9),(13.7,2.5,2.8,SO,TD,None,1.),(16.2,2.3,2.5,C,T,None,.95)):
    palat(p,u,15.4,w,3.8,h,zid,'3f8a86',dach,fel,fin=1,od=1.6,ga=.8,gh=1.,rise=rise,mansardă=u in (8.45,13.7))
p.draw('Palate pe strada Independenței',0,0,0)


# --- Union Square ---------------------------------------------------------------------------------------------------------

group('14  •  Piața Unirii')


def vulturul(p):
    """The Black Eagle: two unequal wings under fancy gables, and between them the way into the glazed passage."""
    q, y, h = Loc(p,*oraș(-.58,16.9),0.,OS), -1.7, 3.75
    for c,w,fel,ga,gh in ((-1.55,1.75,'lalea',.8,1.4),(1.5,1.95,'val',.9,1.5)):
        q.block(c,0,h/2,w,3.4,h,'Vultur')
        n = round(w/.44)
        for i in range(n):
            u = c-w/2+(i+.5)*w/n
            for k,(z,hh,arc) in enumerate(((1.02,.52,.13),(1.76,.5,.05),(2.46,.52,.13),(3.12,.4,0.))):
                geam(q,u,y,z,.25,hh,'Stuc',arc,2,None,'b5665a' if k == 2 else None)
            geam(q,u,y,.18,.32,.62,'Stuc',.12,1,'honey')
        for z in (.92,1.66,3.04):
            q.block(c,y-.03,z,w+.02,.08,.06,'b98572' if z == 3.04 else 'Stuc')
        r = .36
        ring = lambda k, zz: [(c+r*k*a_,y-b_*k,zz) for a_,b_ in ((-1.1,-.02),(-.75,.26),(.75,.26),(1.1,-.02))]
        rings(q,[ring(.4,1.3),ring(1.,1.62),ring(1.,3.1)],'Vultur')
        rings(q,[ring(1.08,3.1),ring(1.08,3.16),ring(.66,3.34),ring(.08,3.4)],'Aramă')
        for z in (1.8,2.5):
            geam(q,c,y-.264,z,.38,.48,'Stuc',.1,2,'honey')
        q.block(c,y-.05,h-.04,w+.08,.16,.1,'Stuc')
        fronton(q,c,y-.03,h,ga,gh,fel,'Vultur','b5473a')
        acoperiș(q,w,3.4,h,1.05,TB,.06,'mansardă',c)
        horn(q,c+.3*w,.6,h+.4,h+1.3)
    # The bay of the passage: a tall arch with stained glass, the third gable and the eagle.
    q.block(-.05,.1,1.6,1.35,3.2,3.2,'Vultur')
    for e,o,m in ((.14,.02,'Stuc'),(.07,.034,'b98572')):
        geam(q,-.05,y+.1-o,.02,.74+2*e,1.72+e,m,.4+e,1,m)
    geam(q,-.05,y+.04,.02,.74,1.72,'Stuc',.38,1,'amber')
    for i,m in enumerate(('3d6f9a','b5473a','d9a03a','4f8a5a','3d6f9a')):
        q.block(-.33+.14*i,y+.002,1.5,.1,.012,.24,m)
    geam(q,-.05,y+.1,2.0,.62,.74,'Stuc',.3,2,'honey')
    fronton(q,-.05,y+.06,3.2,.62,1.12,'potcoavă','Vultur','d9a03a',geam_=False)
    f = Loc(q,-.05,y,0.)
    f.face([(-.05,-.02,3.44),(.05,-.02,3.44),(.1,-.02,3.62),(.34,-.02,3.86),(.3,-.02,3.94),(.12,-.02,3.84),(.05,-.02,3.94),(.07,-.02,4.03),(0.,-.02,4.08),(-.06,-.02,4.02),(-.05,-.02,3.94),
            (-.12,-.02,3.84),(-.3,-.02,3.94),(-.34,-.02,3.86),(-.1,-.02,3.62)],'Fier')
    # The glass vault of the passage with its lantern dome shows between the wings.
    n = 8
    for i in range(6):
        for j in range(n):
            a, b = pi*j/n, pi*(j+1)/n
            v0, v1 = y+.45+.46*i, y+.45+.46*(i+1)-.03
            q.face([(-.05+.5*cos(a),v0,3.2+.62*sin(a)),(-.05+.5*cos(a),v1,3.2+.62*sin(a)),(-.05+.5*cos(b),v1,3.2+.62*sin(b)),(-.05+.5*cos(b),v0,3.2+.62*sin(b))],'honey' if (i+j)%3 else 'cool')
    lathe(q,-.05,.2,[(3.7,.44),(3.92,.44),(4.2,.34),(4.4,.16),(4.46,.05)],'honey',12)
    lathe(q,-.05,.2,[(3.88,.45),(3.9,.48),(3.95,.48),(3.97,.44)],'Aramă',12)


def turn_baroc(q, u, v, a, h, coif, m='Tencuială crem', fin=2, clopot=True):
    """A square church tower of half width a with corner pilasters and a baroque helm that ends at h+coif."""
    q.block(u,v,h/2-.1,2*a,2*a,h+.2,m)
    for z in (.5*h,.76*h,h-.03):
        q.block(u,v,z,2*a+.14,2*a+.14,.09,'Stuc')
    for k in range(4):
        f = Loc(q,u,v,0,k*pi/2)
        for s in (-1,1):
            f.block(s*(a-.09),-a-.02,.76*h,.14,.06,.44*h,'Stuc')
        if clopot:
            geam(f,0,-a,.8*h,.62*a,.15*h,'Stuc',.28*a,fin,'reveal')
    c, k = coif, 1.08*a
    lathe(q,u,v,[(h,1.3*k),(h+.03*c,1.32*k),(h+.1*c,1.16*k),(h+.2*c,1.08*k),(h+.32*c,.78*k),(h+.4*c,.5*k),(h+.44*c,.42*k)],'Aramă',8,pi/8)
    lathe(q,u,v,[(h+.43*c,.34*k),(h+.56*c,.34*k),(h+.57*c,.46*k),(h+.6*c,.46*k)],'Stuc',8,pi/8)
    lathe(q,u,v,[(h+.59*c,.44*k),(h+.66*c,.44*k),(h+.74*c,.3*k),(h+.82*c,.1*k),(h+.86*c,.03*k)],'Aramă',8,pi/8)
    q.tube((u,v,h+.84*c),(u,v,h+c),.018,'Aur',n=5)
    q.block(u,v,h+.95*c,.15,.03,.03,'Aur')


def navă(q, u0, u1, b, h, rise, m, dach, y=0., n=5, fin=2):
    """The long nave of a church, its apse towards the east on the left."""
    mid, long = (u0+u1)/2, u1-u0
    q.block(mid,y,h/2-.1,long,2*b,h+.2,m)
    for s in (0,2):
        f = Loc(q,mid,y,0,s*pi/2)
        for i in range(n):
            geam(f,-long/2+(i+.5)*long/n,-b,.34*h,.3,.44*h,'Stuc',.15,fin)
        for i in range(n+1):
            f.block(-long/2+.05+(long-.1)*i/n,-b-.02,h/2,.12,.07,h,'Stuc')
        f.block(0,-b-.05,h-.04,long+.06,.14,.12,'Stuc')
    a, c = long/2+.08, b+.1
    rings(q,[[(mid-a,y-c,h),(mid+a,y-c,h),(mid+a,y+c,h),(mid-a,y+c,h)],[(mid-a+.7*c,y-.03,h+rise),(mid+a,y-.03,h+rise),(mid+a,y+.03,h+rise),(mid-a+.7*c,y+.03,h+rise)]],dach)
    lathe(q,u0,y,[(-.1,.78*b),(.86*h,.78*b),(.87*h,.86*b),(.9*h,.86*b),(h+.42*rise,.04)],m,14)


def luna(q, x, y, z, r):
    """The ball in the church tower turns once in a lunar month. One half is gilded, the other black."""
    n, m = 16, 8
    def pt(i, j):
        a, b = tau*i/n+.5, pi*(j/m-.5)
        return x+r*cos(b)*cos(a), y+r*cos(b)*sin(a), z+r*sin(b)
    for i in range(n):
        for j in range(m):
            pts = [pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)]
            q.face(pts if 0 < j < m-1 else (pts[1:] if j == 0 else pts[:3]),'Aur' if cos(tau*(i+.5)/n+.5) > 0 else 'Fier')


def biserica_cu_lună(p):
    """The tower stands in the west, on the right, as the orthodox rite asks. Its ball looks down on the square."""
    q = Loc(p,*oraș(.78,13.7),0.,OS)
    navă(Loc(q,0,0,0,pi),-3.9,-.4,1.05,2.9,1.15,'Tencuială crem',T,n=4)
    turn_baroc(q,0,0,.66,6.35,2.15)
    for k in range(4):
        f = Loc(q,0,0,0,k*pi/2)
        ceas(f,-.665,5.27+.12,.27)
    for k in (0,3):
        f = Loc(q,0,0,0,k*pi/2)
        disc(f,0,-.675,4.36,.5,'Stuc',20)
        disc(f,0,-.69,4.36,.42,'3a4a5e',20)
        luna(f,0,-.72,4.36,.33)


def sfântul_ladislau(p):
    """The small yellow church beside the bridge."""
    q = Loc(p,*oraș(-14.3,5.6),0.,OS)
    navă(q,-4.1,-.3,.9,2.1,.95,'Tencuială ocru',T,n=4)
    turn_baroc(q,0,0,.56,4.35,1.75,'Tencuială ocru')
    for k in range(4):
        ceas(Loc(q,0,0,0,k*pi/2),-.565,3.02,.2)
    geam(Loc(q,0,0,0,0),0,-.56,1.2,.3,.8,'Stuc',.15,2)
    geam(Loc(q,0,0,0,pi/2),0,-.56,.05,.4,1.,'Stuc',.2,2,'curtain')


def solzi(q, a, b, c, d_, nu, nv, model):
    """Lay glazed tiles on the roof plane a, b (eaves), c, d_ (ridge). model picks a colour for each cell."""
    def at(s, t):
        lo = [p0+(p1-p0)*s for p0,p1 in zip(a,b)]
        hi = [p0+(p1-p0)*s for p0,p1 in zip(d_,c)]
        return tuple(e+(g-e)*t for e,g in zip(lo,hi))
    for i in range(nu):
        for j in range(nv):
            pts = [at(i/nu,j/nv),at((i+1)/nu,j/nv),at((i+1)/nu,(j+1)/nv),at(i/nu,(j+1)/nv)]
            q.face(pts if hypot(*(e-g for e,g in zip(pts[2],pts[3]))) > .004 else pts[:3],model(i,j))


def episcopia(p):
    """The palace of the Greek Catholic bishop, with towers, loggias, and lozenges of glazed tiles on its steep roofs."""
    q = Loc(p,*oraș(-7.85,17.1),0.,OS)
    w, l, h = 4.7, 3.1, 2.85
    def tigle_(i, j):
        k = abs((i%8)-3.5)+abs((j%8)-3.5)
        return 'Stuc' if 2.9 < k < 4.1 else ('Țiglă brună' if k < 1.5 else 'd9a03a' if k < 2.9 else 'Solzi verzi')
    q.block(0,0,h/2-.1,w,l,h+.2,'Tencuială ocru')
    q.block(0,0,.3,w+.08,l+.08,.8,'Piatră albă')
    for z,o in ((.98,.05),(1.92,.05),(2.78,.1)):
        inel(q,w,l,z,.08,'Stuc',o)
    for k in (0,1,3):
        f = Loc(q,0,0,0,k*pi/2)
        a, b = (w,l) if k == 0 else (l,w)
        n = round(a/.5)
        for i in range(n):
            u = -a/2+(i+.5)*a/n
            for z,hh in ((.2,.62),(1.12,.62),(2.06,.54)):
                geam(f,u,-b/2,z,.28,hh,'Stuc',.14,2 if k == 0 else 1)
    a, b, r = w/2+.1, l/2+.1, 1.75
    lo = [(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h)]
    hi = [(-a+b*.8,-.02,h+r),(a-b*.8,-.02,h+r),(a-b*.8,.02,h+r),(-a+b*.8,.02,h+r)]
    solzi(q,lo[0],lo[1],hi[1],hi[0],40,16,tigle_)
    solzi(q,lo[1],lo[2],hi[2],hi[1],24,16,tigle_)
    solzi(q,lo[2],lo[3],hi[3],hi[2],40,16,tigle_)
    solzi(q,lo[3],lo[0],hi[0],hi[3],24,16,tigle_)
    q.block(0,0,h+r+.02,2*(a-b*.8)+.1,.09,.08,'Aramă')
    # A gabled middle with a loggia of three arches on columns.
    f = Loc(q,-.35,-l/2-.12,0.)
    f.block(0,.1,1.6,1.75,.5,3.2,'Tencuială ocru')
    for z in (1.08,2.02):
        geam(f,0,-.152,z,1.36,.66,'Stuc',0.,1,'reveal')
        for i in range(4):
            coloană(f,-.66+.44*i,-.2,z-.02,z+.56,.035)
        for i in range(3):
            geam(f,-.44+.44*i,-.165,z+.02,.3,.6,'Stuc',.14,1,('honey','cool','amber')[i])
        balustradă(f,-.7,.7,-.2,z-.06,.17,pas=.1,gr=.05)
    geam(f,0,-.152,.02,.42,.86,'Stuc',.2,2,'honey')
    for s in (-1,1):
        geam(f,.58*s,-.152,.22,.28,.62,'Stuc',.14,2,'cool')
    f.block(0,-.17,.97,1.8,.08,.07,'Stuc')
    polygon(f,[(.95,3.2),(-.95,3.2),(-.95,3.24),(0,4.55),(.95,3.24)][::-1],-.16,.2,'Tencuială ocru')
    for s in (-1,1):
        solzi(f,*(((-1.02,-.24,3.16),(-1.02,1.5,3.16),(0,1.5,4.62),(0,-.24,4.62)) if s < 0 else ((1.02,1.5,3.16),(1.02,-.24,3.16),(0,-.24,4.62),(0,1.5,4.62))),10,12,tigle_)
    disc(f,0,-.18,3.72,.22,'Stuc',14)
    disc(f,0,-.19,3.72,.16,'honey',14)
    # The round tower on the corner of the square, and a square one on the other side.
    x, y = w/2-.12, -l/2+.12
    lathe(q,x,y,[(-.1,.5),(3.75,.5),(3.78,.6),(3.88,.6)],'Tencuială ocru',16)
    for i in range(16):
        f = Loc(q,x,y,0,tau*i/16)
        if i%2 == 0:
            for z,hh in ((1.2,.5),(2.1,.5)):
                geam(f,0,-.5,z,.17,hh,'Stuc',.085,1)
        geam(f,0,-.5,3.08,.12,.42,'Stuc',.06,1,'honey')
    n = 9
    for j in range(n):
        for i in range(16):
            r0, r1 = .66*(1-j/n), .66*(1-(j+1)/n)
            a0, a1 = tau*i/16, tau*(i+1)/16
            z0, z1 = 3.86+1.7*j/n, 3.86+1.7*(j+1)/n
            pts = [(x+r0*cos(a0),y+r0*sin(a0),z0),(x+r0*cos(a1),y+r0*sin(a1),z0),(x+r1*cos(a1),y+r1*sin(a1),z1),(x+r1*cos(a0),y+r1*sin(a0),z1)]
            q.face(pts if j < n-1 else pts[:3],('Solzi verzi','Stuc','Țiglă brună','d9a03a')[(i+j)%4])
    lathe(q,x,y,[(5.5,.02),(5.56,.07),(5.64,.07),(5.9,.01)],'Aur',6)
    x = -w/2+.42
    q.block(x,y+.3,1.9,1.0,1.0,4.,'Tencuială ocru')
    for z in (3.0,3.86):
        q.block(x,y+.3,z,1.14,1.14,.09,'Stuc')
    for k in range(4):
        f = Loc(q,x,y+.3,0,k*pi/2)
        for s in (-.2,.2):
            geam(f,s,-.5,3.16,.2,.5,'Stuc',.1,1,'smoke')
            for z in (.24,1.14,2.1):
                geam(f,s,-.5,z,.2,.56,'Stuc',.1,1)
    lo = [(x+i*.62,y+.3+j*.62,3.9) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for e in range(4):
        tip = (x,y+.3,5.3)
        solzi(q,lo[e],lo[(e+1)%4],tip,tip,12,12,tigle_)


p = city_parts()
vulturul(p)
biserica_cu_lună(p)
sfântul_ladislau(p)
p.draw('Piața Unirii • palate și biserici',0,0,0)
p = city_parts()
episcopia(p)
p.draw('Palatul episcopal greco-catolic',0,0,0)


# --- The bridge of Saint Ladislaus ----------------------------------------------------------------------------------------

group('15  •  Podul Sfântul Ladislau')
POD0, POD1 = (-7.55,-9.75), (-16.9,-57.6)
SPRE = atan2(POD1[1]-POD0[1],POD1[0]-POD0[0])
LUNG = hypot(POD1[0]-POD0[0],POD1[1]-POD0[1])
LAT_POD = 1.52
pod = Loc(None,*POD0,0.,SPRE)                 # u towards the viewer, v to the right in the picture
PILE = 9.6, 19.4, 29.2, 39.


def cale(s):
    """The crown of the road. It rises a little towards the middle of the river."""
    return .03+.42*max(0.,sin(pi*min(1.,max(0.,s/LUNG))))


def podul(p):
    q = Loc(p,*POD0,0.,SPRE)
    ends = (-.2,*PILE,LUNG-2.2)
    n = 14
    for a,b in zip(ends,ends[1:]):
        for i in range(n):
            s0, s1 = a+(b-a)*i/n, a+(b-a)*(i+1)/n
            z0, z1 = (-.98+(cale(s)-.26+.98)*max(0.,sin(pi*(s-a)/(b-a)))**.55 for s in (s0,s1))
            t0, t1 = cale(s0)-.04, cale(s1)-.04
            for v in (-LAT_POD,LAT_POD):
                q.face([(s0,v,z0),(s1,v,z1),(s1,v,t1),(s0,v,t0)][::-1 if v > 0 else 1],'Piatră albă')
                w = v+.03*(1 if v > 0 else -1)
                # A moulded ring follows each arch.
                q.face([(s0,w,z0-.0),(s1,w,z1-.0),(s1,w,min(z1+.11,t1)),(s0,w,min(z0+.11,t0))][::-1 if v > 0 else 1],'Stuc')
            q.face([(s0,-LAT_POD,z0),(s0,LAT_POD,z0),(s1,LAT_POD,z1),(s1,-LAT_POD,z1)],'Beton')
    m = 46
    def strip(v0, v1, up_, mat, u0=-.4, u1=LUNG):
        for i in range(m):
            a, b = u0+(u1-u0)*i/m, u0+(u1-u0)*(i+1)/m
            q.face([(a,v0,cale(a)+up_),(b,v0,cale(b)+up_),(b,v1,cale(b)+up_),(a,v1,cale(a)+up_)],mat)
    strip(-.98,.98,0.,'Asfalt')
    for s in (-1,1):
        a, b = sorted((s*.98,s*(LAT_POD+.1)))
        strip(a,b,.055,'Dale')
        for i in range(m):
            e, f = -.4+(LUNG+.4)*i/m, -.4+(LUNG+.4)*(i+1)/m
            q.face([(e,s*.98,cale(e)),(f,s*.98,cale(f)),(f,s*.98,cale(f)+.055),(e,s*.98,cale(e)+.055)][::s],'Piatră albă')
            q.face([(e,s*(LAT_POD+.1),cale(e)-.1),(f,s*(LAT_POD+.1),cale(f)-.1),(f,s*(LAT_POD+.1),cale(f)+.055),(e,s*(LAT_POD+.1),cale(e)+.055)][::-s],'Stuc')
        for t in (.2,.42):
            strip(s*t-.013,s*t+.013,.008,'zinc')
    for u in PILE:
        rings(q,[[(u-.34*k,-1.5,z),(u-.2*k,-1.95*k,z),(u+.2*k,-1.95*k,z),(u+.34*k,-1.5,z),(u+.34*k,1.5,z),(u+.2*k,1.95*k,z),(u-.2*k,1.95*k,z),(u-.34*k,1.5,z)] for z,k in ((-2.5,1.12),(-.86,1.))],'Zid de chei')
        rings(q,[[(u-.38,-1.5,z),(u-.22,-2.0,z),(u+.22,-2.0,z),(u+.38,-1.5,z),(u+.38,1.5,z),(u+.22,2.0,z),(u-.22,2.0,z),(u-.38,1.5,z)] for z in (-.86,-.76)],'Piatră albă')
    for s in (-1,1):
        v = s*(LAT_POD+.02)
        k = round((LUNG-1.)/1.62)
        for i in range(k+1):
            u = .1+(LUNG-1.4)*i/k
            z = cale(u)+.055
            q.block(u,v,z+.17,.14,.12,.36,'Piatră albă')
            if i == k:
                break
            e = .1+(LUNG-1.4)*(i+1)/k
            grilaj(q,(u+.07,v,z),(e-.07,v,cale(e)+.055),.3)
    for u in (0.,*PILE,LUNG-2.2):
        # Candelabra on the piers.
        for s in (-1,1):
            candelabru(q,u,s*(LAT_POD+.02),cale(u)+.38,1.05)


def grilaj(q, a, b, h, k=1):
    """A panel of Art Nouveau ironwork between two posts: rails, and whiplash curves that meet in a bud."""
    def at(t, w):
        return tuple(e+(f-e)*t for e,f in zip(a[:2],b[:2]))+(a[2]+(b[2]-a[2])*t+w,)
    for w,r in ((.035,.012),(h,.016),(.8*h,.008)):
        q.tube(at(0,w),at(1,w),r,'Fier',n=4)
    for s in (0,1):
        line = [(.03,.1),(.12,.62),(.27,.74),(.38,.5),(.31,.24),(.22,.34)]
        for (t0,w0),(t1,w1) in zip(line,line[1:]):
            q.tube(at(t0 if s == 0 else 1-t0,w0*h),at(t1 if s == 0 else 1-t1,w1*h),.009,'Fier',n=3)
        q.tube(at(.5,.1*h),at(.38 if s == 0 else .62,.78*h),.009,'Fier',n=3)
    q.tube(at(.5,.3*h),at(.5,.62*h),.022,'Aur',.006,n=5)


def candelabru(q, u, v, z, h=1.):
    """A lamp standard with two curled arms."""
    lathe(q,u,v,[(z-.06,.06),(z+.05,.05),(z+.1,.024),(z+.9*h,.016)],'Fier',6)
    for s in (-1,1):
        pts = [(u,v,z+.62*h),(u+s*.1,v,z+.58*h),(u+s*.2,v,z+.66*h),(u+s*.21,v,z+.76*h)]
        for a,b in zip(pts,pts[1:]):
            q.tube(a,b,.011,'Fier',n=3)
        lathe(q,u+s*.21,v,[(z+.74*h,.03),(z+.78*h,.066),(z+.86*h,.066),(z+.91*h,.02)],'Felinar',7)
    lathe(q,u,v,[(z+.88*h,.035),(z+.93*h,.08),(z+1.03*h,.08),(z+1.09*h,.02)],'Felinar',7)


def rail(line, s0, s1, o, m='zinc'):
    """Two rails sunk into the paving of the square."""
    for t in (-.11,.11):
        bandă('Șine',line,s0,s1,[(o+t-.013,.016),(o+t+.013,.016)],city_material(m),.4)


def tramvai(p, line, s0, o, z=0., n=4, up_=None):
    """A low-floor tram in red and pale grey. Its sections follow the curve of the track."""
    for i in range(n):
        s = s0+1.13*i
        x, d, t = line.at(s,o)
        q = Loc(p,x,d,up_(s) if up_ else z,t)
        q.block(0,0,.17,1.07,.38,.24,'c8202c')
        q.block(0,0,.385,1.06,.37,.24,'smoke')
        q.block(0,0,.4,1.075,.26,.2,'honey')
        q.block(0,0,.56,1.07,.38,.12,'c8202c')
        q.block(0,0,.64,.62,.24,.06,'b9bcc0')
        for a in (-.37,-.12,.13,.38):
            for e in (-1,1):
                q.block(a,e*.186,.385,.05,.014,.24,'eceae6')
        q.block(0,0,.285,1.075,.392,.03,'eceae6')
        q.block(0,0,.045,.7,.3,.07,'Fier')
        if i < n-1:
            q.block(.565,0,.34,.08,.3,.46,'Fier')
        for e in ((-1,) if i == 0 else (1,) if i == n-1 else ()):
            q.face([(e*.545,-e*.16,.28),(e*.545,e*.16,.28),(e*.56,e*.15,.51),(e*.56,-e*.15,.51)],'smoke')
            for v in (-.12,.12):
                q.block(e*.545,v,.16,.02,.05,.04,'Felinar')
        if i == 1:
            for a,b in (((0,.66),(.14,.8)),((.14,.8),(0,.93))):
                q.tube((a[0],0,a[1]),(b[0],0,b[1]),.011,'Fier',n=4)
            q.tube((0,-.14,.93),(0,.14,.93),.011,'Fier',n=4)


p = city_parts()
podul(p)
p.draw('Podul Sfântul Ladislau',0,0,0)
# The track comes off the bridge, swings through the square and leaves it behind the little church.
șină = Linie([pod.local(LUNG,0)[:2],pod.local(24.,0)[:2],pod.local(4.,0)[:2],pod.local(.2,0)[:2],(-7.15,-7.2),(-7.35,-3.4),(-8.5,.2),(-11.2,2.3),(-15.,2.6),(-22.,1.7),(-33.,.3)],.4)
S0 = LUNG+.2
for o in (-.31,.31):
    rail(șină,S0-.2,șină.s[-1],o)
p = city_parts()
tramvai(p,șină,S0+1.7,-.31,.016,4)
tramvai(p,șină,LUNG-16.5,.31,n=4,up_=lambda s: cale(LUNG-s)+.012)
p.draw('Tramvaie',0,0,0)


for u,v,turn,m in ((26.4,.44,0.,'e9e6df'),(30.6,-.44,pi,'35557a'),(37.2,.44,0.,'d9b04a')):
    x, d, _ = pod.local(u,v)
    saloon('Mașină',x,d,cale(u)+.004,.92,SPRE+turn,m)


# --- The footbridge -------------------------------------------------------------------------------------------------------

group('16  •  Podul Intelectualilor')
PAS0, PAS1 = (16.5,sud(16.5)+2.9), (21.6,-56.5)
PAS = atan2(PAS1[1]-PAS0[1],PAS1[0]-PAS0[0])
PASL = hypot(PAS1[0]-PAS0[0],PAS1[1]-PAS0[1])
PILON = 17.


def tablia(s):
    t = s/PASL
    return (.03+(CHEI+.05-.03)*t)+1.05*max(0.,sin(pi*t))**.9


def pasarela(p):
    """The cable-stayed footbridge of 1974: one steel pylon, a ribbon of a deck, a fan of stays to both sides."""
    q = Loc(p,*PAS0,0.,PAS)
    n = 50
    for i in range(n):
        a, b = PASL*i/n, PASL*(i+1)/n
        z0, z1 = tablia(a), tablia(b)
        for v0,v1,e,m in ((-.36,.36,0.,'Pistă'),):
            q.face([(a,v0,z0+e),(b,v0,z1+e),(b,v1,z1+e),(a,v1,z0+e)],m)
        q.face([(a,-.4,z0-.16),(a,.4,z0-.16),(b,.4,z1-.16),(b,-.4,z1-.16)],'Oțel alb')
        for s in (-1,1):
            q.face([(a,s*.4,z0-.16),(b,s*.4,z1-.16),(b,s*.4,z1+.03),(a,s*.4,z0+.03)][::-s],'Oțel alb')
            q.face([(a,s*.4,z0+.03),(b,s*.4,z1+.03),(b,s*.36,z1+.03),(a,s*.36,z0+.03)][::-s],'Oțel alb')
            for w,r in ((.3,.014),(.17,.007),(.1,.007)):
                q.tube((a,s*.38,z0+w),(b,s*.38,z1+w),r,'Oțel alb',n=3)
            q.vertical(a,s*.38,z0+.02,z0+.3,.011,'Oțel alb',n=4)
    z = tablia(PILON)
    top = z+5.7
    for s in (-1,1):
        rings(q,[[(PILON+i*w/2,s*c+j*w/2,h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for h,c,w in ((JOS-.5,.8,.3),(z,.64,.26),(top,.12,.17))],'Oțel alb')
    q.block(PILON,0,z-.3,.24,1.5,.16,'Oțel alb')
    q.block(PILON,0,z+3.6,.16,.62,.13,'Oțel alb')
    q.block(PILON,0,top,.26,.5,.2,'Oțel alb')
    rings(q,[[(PILON+.6*k*cos(tau*i/12),1.25*k*sin(tau*i/12),h) for i in range(12)] for h,k in ((SUS-1.1,1.08),(SUS+.3,1.),(SUS+.34,.9))],'Beton')
    for i,a in enumerate((14.6,11.2,7.8,4.4)):
        for s in (-1,1):
            q.tube((PILON,s*.13,top-.15*i),(PILON-a,s*.4,tablia(PILON-a)+.03),.011,'Oțel alb',n=3)
    for i,a in enumerate((29.,23.4,17.8,12.2,6.6)):
        for s in (-1,1):
            q.tube((PILON,s*.13,top-.15*i),(PILON+a,s*.4,tablia(PILON+a)+.03),.011,'Oțel alb',n=3)
    for u in (33.,42.):
        for s in (-.26,.26):
            q.vertical(u,s,JOS-.6,tablia(u)-.12,.07,'Beton',n=8)
    for s,e in ((-.6,1.4),(PASL-.9,1.8)):
        q.block(s,0,tablia(max(0.,min(PASL,s)))-.75,e,1.1,1.36,'Zid de chei')


p = city_parts()
pasarela(p)
p.draw('Podul Intelectualilor',0,0,0)


# --- The city towards the south ---------------------------------------------------------------------------------------------

group('17  •  Orașul spre sud')
TOP, NEAR, FAR = .42, 17., 106.


def liber(x, d):
    """The kit starts behind the streets that are drawn house by house, and leaves the glacis of the fortress open."""
    if hypot((x-FORT[0])/11.4,(d-FORT[1])/11.) < 1.:
        return False
    x = 2*ochi-x                                    # the near town is turned over
    return d > 13. if x < -13. else d > (13.4 if x < 4.4 else 12.4 if x < 15.5 else 9.)


city = bd.City('Oradea',1696,near=NEAR,far=FAR,top=TOP,level=-.03,turn=.21,shrink=.38,cell=(8.6,7.4),storey=.5,haze=(.03,.4),paint=74.,start=4.)


def unde(u, d):
    """The x that appears at u at depth d."""
    return lens.x+u/lens.scale(d,city.base(d) if d > NEAR else 0.)


def cetatea():
    """The star of the fortress: five bastions in brick round the prince's palace, and the moat fed by warm springs."""
    b, n = city_parts(), 5
    def stea(k, r=0.):
        pts = []
        for i in range(n):
            a = tau*i/n-pi/2+.18
            pts += [((q*k+r)*cos(a+t),(q*k+r)*sin(a+t)) for q,t in ((5.0,-.24),(6.5,-.27),(8.3,0.),(6.5,.27),(5.0,.24))]
        return pts
    def ring(z, k, r=0.):
        return [(x,y,z) for x,y in stea(k,r)]
    rings(b,[ring(-1.4,1.,3.2),ring(.1,1.,2.5),ring(.16,1.,2.1)],'8aa552',False)
    rings(b,[ring(.16,1.,2.1),ring(.18,1.,1.9),ring(-.1,1.,1.7)],'dcc7a4',False)
    rings(b,[ring(-.08,1.,1.75),ring(-.07,1.,1.7)],'6fb4bd')
    rings(b,[ring(-.2,1.,.2),ring(1.25,1.,0.)],'b9694a',False)
    rings(b,[ring(1.2,1.,.07),ring(1.35,1.,.07),ring(1.36,1.,-.12)],'dcc7a4',False)
    rings(b,[ring(1.36,1.,-.12),ring(1.38,1.,-.5)],'8fae5a')
    for i in range(n):
        # The five wings of the palace close the court.
        a = tau*(i+.5)/n-pi/2+.18
        q = Loc(b,2.6*cos(a),2.6*sin(a),1.36,a+pi/2)
        q.block(0,0,.5,3.5,1.,1.1,'f0dfb8')
        a_, b_ = 1.84, .58
        rings(q,[[(-a_,-b_,1.05),(a_,-b_,1.05),(a_,b_,1.05),(-a_,b_,1.05)],[(-a_+.45,-.03,1.6),(a_-.45,-.03,1.6),(a_-.45,.03,1.6),(-a_+.45,.03,1.6)]],'b4583d')
        for k in range(7):
            for s in (-1,1):
                q.block(-1.44+.48*k,s*.506,.55,.2,.02,.34,('8a7a66','ffce7a')[(i+k)%3 == 0])
        # Trees on the bastions.
        a = tau*i/n-pi/2+.18
        for q_,t in ((6.6,.0),(5.7,.14),(5.6,-.13)):
            k = 1.+.2*sin(9*i+31*t)
            lathe(b,q_*cos(a+t),q_*sin(a+t),[(1.36,.05),(1.62,.05),(1.63,.26*k),(1.74,.42*k),(1.95,.5*k),(2.16,.45*k),(2.33*k,.28),(2.42*k,.08)],('5f8244','6f9350','54773d')[(i+round(10*t))%3],12,i+t)
    q = Loc(b,.2,-.1,1.3,.3)
    q.block(0,0,1.1,.7,.7,2.2,'f0dfb8')
    lathe(q,0,0,[(2.2,.55),(2.3,.55),(2.7,.32),(3.1,.12),(3.5,.02)],'6f9d8a',8,pi/8)
    # The ground climbs a little, so that the star shows its shape.
    b.vs = [(x,y,z+.085*y) for x,y,z in b.vs]
    return b


def turn_de_control():
    b = city_parts()
    lathe(b,0,0,[(0,.3),(2.2,.26),(2.25,.5),(2.7,.6),(2.75,.4),(3.1,.02)],'eceae4',10)
    lathe(b,0,0,[(2.3,.53),(2.66,.6)],'smoke',10,caps=False)
    b.block(3.6,.4,.6,5.,2.2,1.2,'e4e2dc')
    b.block(3.6,-.72,.62,4.6,.04,.6,'honey')
    return b


FORT = unde(-16.2,31.5), 31.5
FORT_Z = .62
city.reserve(*FORT,21.,20.)
bd.put(cetatea(),'Cetatea Oradea',*FORT,FORT_Z,0.,haze=.08,flood=.3,scale=.86)
bd._fade(surface('Glacis','8ea556',.8,0,('66853f',(2.2,2.4,2.9),.014)),(8.,.02,50.,.2),.1)


def glacis(i, j):
    x, d = -42.+33.*i/40, 9.+36.*j/36
    return xyz(x,d,city.ground(x,d)-.045)


grid_mesh('Continuous park',40,36,glacis,'Glacis')
for u,d,h,head,wall in ((-7.7,30.,5.6,'helm','cream'),(-20.4,52.,4.6,'onion','cream'),(8.6,31.,6.2,'spire','cream'),(15.8,40.,5.2,'onion','ochre'),(-4.4,56.,4.,'dome','cream'),(3.4,46.,4.4,'needle','cream')):
    city.put(bd.church(h,1,wall=wall,roof='redtile',head=head),unde(u,d),d,.35,flood=.3)
city.put(turn_de_control(),unde(10.4,92.),92.,.1,name='Aeroport',haze=.34)
for u,d,h,w in ((-2.55,70.,3.1,2.1),(-1.1,75.,3.7,1.6),(.55,71.,2.9,2.2),(-13.4,66.,3.2,2.3),(-11.5,71.,3.7,1.6),(-15.4,72.,3.3,1.9)):
    # The slabs of Nufărul, on the road to the baths. They stand beside the hills, not before them.
    city.put(bd.skyscraper(h,w,.9,style='slab'),unde(u,d),d,.22)


def cartiere(x, d):
    u, r = (x-lens.x)*lens.scale(d), city.rng.random()
    if d < 34.:
        if u < -9.6 and d < 24.:
            return 'villas'
        return 'quarter' if r < .72 else 'old' if r < .9 else 'park'
    if d < 54.:
        return city.rng.choice(('quarter','old','villas','quarter','park') if u < 6. else ('quarter','villas','villas','park'))
    if d < 74.:
        if -4. < u < 1.6 or -16.5 < u < -10.4:
            return city.rng.choice(('estate','villas','estate','copse'))
        return city.rng.choice(('villas','villas','copse','park') if u < 3. else ('villas','field','copse','field'))
    return city.rng.choice(('villas','copse','village','copse') if u < 2. else ('field','field','copse','field','village'))


city.fill(cartiere,walls=('f0dcb8','e8b8a2','b7cfae','a8c1d2','edc887','ebdfcb','dba68c','cbbcd2'),roofs=('bb6245','a8523b','c7734f','8f4f3c','9d624c','7f6b64'),
          roof=('hip','mansard','gable','hip'),parks=.07,squares=.03,lamps=4,where=liber,rise=.4,slabs=(4,5,7,8),lit=.28,leafy=.36)
city.stats()

# --- The horizon ------------------------------------------------------------------------------------------------------------

group('18  •  Dealul Betfia, Munții Apuseni și Câmpia de Vest')
bd.mountains('Codru-Moma',[(-27,3.1),(-22,3.7),(-17.5,3.2),(-13,3.75),(-10.6,2.9),(-9.,2.0),(-7.2,1.75),(-5.6,2.0),(-2.6,2.35),(.4,1.9),(3.6,1.5),(7,.8),(11,.4),(16,.2),(27,.1)],
             d=186.,foot=TOP-.003,haze=.5,rugged=.66,seed=4,sky=.16,cover=('4d6470','66786f'),treeline=.9)
bd.mountains('Pădurea Craiului',[(-27,2.6),(-21,2.2),(-16,2.7),(-11.5,2.0),(-8,1.6),(-4.5,1.4),(-1,1.5),(3,1.0),(6.5,.45),(11,.2),(18,.1),(27,.08)],
             d=158.,foot=TOP-.001,haze=.36,rugged=.48,seed=9,sky=.14,cover=('415c58','5c7560'),treeline=1.,canopy=.03)
betfia = bd.hills('Dealul Șomleu',[(-27,1.1),(-21,1.2),(-16.5,1.7),(-13,1.3),(-9.6,1.4),(-7.6,1.35),(-5.6,1.3),(-2,1.),(2,.6),(6,.26),(12,.14),(20,.12),(27,.1)],
                  d=128.,foot=TOP+.002,haze=.24,seed=12,lights=46,woods=('3b5a44','70864e'))


def baie():
    """A bath house of the spa with a glazed dome, the steam rises from it."""
    b = city_parts()
    b.block(0,0,.45,3.2,1.6,1.1,'f1e6cf')
    b.block(0,-.82,.5,2.8,.04,.5,'honey')
    b.block(0,0,1.04,3.4,1.8,.1,'b4583d')
    lathe(b,0,0,[(1.05,.72),(1.5,.72),(1.52,.8),(1.7,.72),(1.95,.42),(2.05,.12)],'9fc3c6',10)
    return b


for i,(u,t,h,w) in enumerate(((-9.6,.56,2.1,1.7),(-6.3,.6,2.3,1.6),(-12.6,.7,2.3,1.7),(-14.4,.62,2.,2.))):
    # The hotels of the spa stand at the edge of the woods.
    x, d, z = betfia.slope(u,t)
    bd.put(bd.skyscraper(h,w,.9,style='slab'),f'Băile Felix {i}',x,d-1.,z-.15,.15,haze=.24,paint=True)
for i,(u,t,h,lean) in enumerate(((-8.3,.74,3.0,.5),(-11.6,.76,2.8,.55))):
    x, d, z = betfia.slope(u,t)
    bd.put(baie(),f'Baia termală {i}',x,d-2.,z-.1,.1,haze=.2,paint=True)
    bd.plume(f'Abur Felix {i}',x,d-2.,z+1.78,h,mouth=.42,lean=lean,haze=.16,seed=20+i,paint=True)


# --- The near bank --------------------------------------------------------------------------------------------------------

group('19  •  Malul nordic')


def gazon(t):
    """The lawn behind the cycle track rises gently towards the viewer. t counts from the water's edge."""
    return CHEI+.03+.032*max(0.,t-5.)


def mal(name, x0, x1, profile, m, step=.7):
    """Sweep a section of (metres from the water's edge, height) along the near bank, the last point at the water."""
    n = max(2,round((x1-x0)/step))
    def vertex(i, j):
        x = x0+(x1-x0)*i/n
        t, z = profile[j]
        t = t(x) if callable(t) else t
        return xyz(x,nord(x)-t,z(x) if callable(z) else z)
    return grid_mesh(name,n,len(profile)-1,vertex,m)


mal('Parapetul malului',-26.,28.,[(.3,CHEI-.02),(.3,CHEI+.06),(-.1,CHEI+.06),(-.1,JOS-.8)],'Piatră albă')
mal('Road bed',-26.,28.,[(2.52,CHEI),(1.4,CHEI),(.28,CHEI)],'Dale')
mal('Bordură',-26.,28.,[(2.66,CHEI),(2.66,CHEI+.05),(2.5,CHEI+.05),(2.5,CHEI-.02)],'Piatră albă')
mal('Bank',-26.,28.,[(3.68,CHEI+.03),(2.64,CHEI+.03)],'Iarbă')
mal('Bordură',-26.,28.,[(3.8,CHEI),(3.8,CHEI+.05),(3.66,CHEI+.05),(3.66,CHEI-.02)],'Piatră albă')
mal('Road bed',-26.,28.,[(5.,CHEI+.004),(3.78,CHEI+.004)],'Pistă')
mal('Bordură',-26.,28.,[(5.12,CHEI),(5.12,CHEI+.05),(4.98,CHEI+.05),(4.98,CHEI-.02)],'Piatră albă')
mal('Continuous park',-26.,28.,[(t,gazon(t)) for t in (27.,23.,19.,16.,13.,10.5,8.5,6.7,5.1)],'Pajiște')


def alee(x):
    """The middle of the winding path over the lawn."""
    return 9.3+.9*sin(.21*x+.5)+.35*sin(.47*x)


mal('Towpath',-26.,28.,[(lambda x: alee(x)+.55,lambda x: gazon(alee(x)+.55)+.014),(lambda x: alee(x)-.55,lambda x: gazon(alee(x)-.55)+.014)],'Alee',.5)
p = city_parts()
for i in range(66):
    # The dashes of the cycle track.
    x = -24.+.78*i
    t = atan2(nord(x+.2)-nord(x-.2),.4)
    q = Loc(p,x,nord(x)-4.39,CHEI+.012,t)
    q.face([(-.2,-.022,0),(.2,-.022,0),(.2,.022,0),(-.2,.022,0)],'Stuc')
p.draw('Marcajul pistei',0,0,0)

# The road comes off the bridge on a low embankment.
rampă = Linie([pod.local(LUNG-.4,0)[:2],pod.local(LUNG+6.,0)[:2],pod.local(LUNG+20.,0)[:2]])
for name,m,profile in (('Zidul rampei','Zid de chei',[(-1.66,CHEI-.3),(-1.66,.12)]),('Zidul rampei','Zid de chei',[(1.66,.12),(1.66,CHEI-.3)]),
                       ('Trotuarul rampei','Dale',[(-1.7,.12),(-.98,.1)]),('Trotuarul rampei','Dale',[(.98,.1),(1.7,.12)]),('Road bed','Asfalt',[(-1.,.03),(1.,.03)])):
    bandă(name,rampă,0.,rampă.s[-1],[(o,z) for o,z in profile],m)


def grădiniță(p, x, t, l, w=.66):
    """The low clipped hedge round a bed of roses."""
    q = Loc(p,x,nord(x)-t,CHEI+.03,atan2(nord(x+.2)-nord(x-.2),.4))
    for s in (-1,1):
        q.block(0,s*w/2,.075,l,.09,.17,'4f7a3a')
        q.block(s*(l/2-.045),0,.075,.09,w-.09,.165,'567f3f')


p, balustru = city_parts(), city_parts()
GARD = [-14.7+1.9*i for i in range(22)]
for i,x in enumerate(GARD):
    d = nord(x)-.1
    balustru.block(x,d,CHEI+.27,.17,.17,.46,'Piatră albă')
    balustru.block(x,d,CHEI+.52,.24,.24,.06,'Stuc')
    if i%2 == 0:
        lathe(balustru,x,d,[(CHEI+.55,.05),(CHEI+.58,.04),(CHEI+.64,.13),(CHEI+.72,.16),(CHEI+.74,.14)],'Stuc',9)
    else:
        lathe(balustru,x,d,[(CHEI+.55,.05),(CHEI+.6,.09),(CHEI+.69,.09),(CHEI+.75,.02)],'Aur',8)
    if i < len(GARD)-1:
        e = GARD[i+1]
        grilaj(p,(x+.085,d,CHEI+.08),(e-.085,nord(e)-.1,CHEI+.08),.36)
balustru.draw('Stâlpii balustradei',0,0,0)
p.draw('Balustradă Secession',0,0,0)
p = city_parts()
ROZE = (-4.6,-2.9,-.05,1.75,3.55,5.35,7.05,11.2,12.9,-10.4)
for x in ROZE:
    grădiniță(p,x,3.17,1.35)


def bancă(p, x, d, z, turn):
    """A garden bench with curled iron ends."""
    q = Loc(p,x,d,z,turn)
    for u in (-.3,.3):
        for a,b in (((-.1,0.),(-.06,.17)),((.1,0.),(.09,.17)),((.09,.17),(.15,.34)),((-.06,.17),(.09,.17)),((-.1,.17),(-.1,.25)),((-.1,.25),(.1,.25))):
            q.tube((u,a[0],a[1]),(u,b[0],b[1]),.012,'Fier',n=4)
    for i in range(3):
        q.block(0,-.06+.07*i,.175,.68,.05,.022,'Lemn')
    for i in range(2):
        q.block(0,.115+.02*i,.25+.07*i,.68,.02,.05,'Lemn')


for x in (-2.55,.85,4.45,-9.3,11.4,15.4):
    bancă(p,x,nord(x)-2.18,CHEI+.004,pi+atan2(nord(x+.2)-nord(x-.2),.4))
for x in (-6.4,3.2,14.2):
    bancă(p,x,nord(x)-alee(x)-.85,gazon(alee(x)+.85)+.01,.05)


def șevalet(p, x, d, z, turn):
    """A painter has set the dome and its reflection on canvas."""
    q = Loc(p,x,d,z,turn)
    for a,b in (((-.17,0.),(-.03,.02)),((.17,0.),(.03,.02)),((0.,.24),(0.,.03))):
        q.tube((a[0],a[1],0.),(b[0],b[1],.72),.012,'Lemn auriu',n=4)
    q.block(0,-.03,.27,.4,.05,.025,'Lemn auriu')
    def pânză(pts, m, o):
        q.face([(u,-.02+.1*(w-.28)-.004*o,w) for u,w in pts],m)
    pânză([(-.2,.28),(.2,.28),(.2,.72),(-.2,.72)],'Stuc',0)
    pânză([(-.185,.47),(.185,.47),(.185,.705),(-.185,.705)],'f0c3a0',1)
    pânză([(-.185,.295),(.185,.295),(.185,.47),(-.185,.47)],'4f8d96',1)
    pânză([(-.185,.455),(.185,.455),(.185,.49),(-.185,.49)],'8a9a62',2)
    for k,(m,dome) in enumerate((('d99b6a','8ba3b3'),('a98a72','6f929e'))):
        s, w0 = (1,.475) if k == 0 else (-1,.45)
        pânză([(-.05,w0),(.09,w0),(.09,w0+s*.09),(-.05,w0+s*.09)][::s],m,3)
        pânză([(.02+.068*cos(pi*i/8),w0+s*(.09+.075*sin(pi*i/8))) for i in range(9)][::s],dome,3)
    # The painter in a straw hat, brush in hand.
    omul(q,-.3,-.16,0.,.43,'5d86a4','d9c9a4',hat='e3c987')
    q.tube((-.25,-.13,.3),(-.05,-.05,.42),.017,'5d86a4',n=4)
    q.tube((-.05,-.05,.42),(.03,-.03,.46),.006,'Lemn',n=3)
    q.block(.32,-.12,.09,.2,.14,.16,'Lemn')


def omul(q, u, v, z, h, shirt, pants, hat=None, skin='c1845a'):
    for s in (-1,1):
        q.tube((u+s*.035*h/.42,v,z),(u+s*.012,v,z+.46*h),.042*h,pants,n=4)
    q.vertical(u,v,z+.4*h,z+.81*h,.11*h,shirt,.14*h,n=7)
    q.vertical(u,v,z+.81*h,z+.97*h,.06*h,skin,.085*h,n=7)
    if hat:
        lathe(q,u,v,[(z+.93*h,.19*h),(z+.955*h,.19*h),(z+.97*h,.1*h),(z+1.05*h,.07*h)],hat,9)
    else:
        q.vertical(u,v,z+.93*h,z+1.01*h,.095*h,'3b2c25',.06*h,n=7)


șevalet(p,2.62,nord(2.6)-1.35,CHEI+.004,.05)


def chioșc(p, x, d, z, turn):
    """A little pavilion of the Secession that sells coffee and ice."""
    q = Loc(p,x,d,z,turn)
    lathe(q,0,0,[(-.3,.86),(.08,.86),(.1,.78),(.55,.78),(.58,.84),(.64,.84)],'Tencuială mentă',8,pi/8)
    lathe(q,0,0,[(.64,.7),(1.42,.7)],'honey',8,pi/8,caps=False)
    for i in range(8):
        f = Loc(q,0,0,0,tau*i/8)
        f.block(.0,-.655,1.32,.56,.02,.16,'Tencuială mentă')
        for u in (-.29,.29):
            f.block(u,-.665,1.02,.05,.05,.78,'Stuc')
        for u in (-.1,.12):
            f.block(u,-.662,.98,.018,.014,.62,'Stuc')
        g = Loc(q,0,0,0,tau*(i+.5)/8)
        g.block(0,-.73,1.02,.08,.08,.86,'Stuc')
        if i in (0,1,7):
            for k in range(5):
                a, b = -.3+.12*k, -.3+.12*(k+1)
                f.face([(a,-.7,1.34),(b,-.7,1.34),(b*1.25,-1.08,1.16),(a*1.25,-1.08,1.16)][::-1],('c8504a','Stuc')[k%2])
        floare(f,0,-.795,.34,.09,'c9543c',1)
    lathe(q,0,0,[(1.42,.86),(1.5,.98),(1.56,.96),(1.64,.82),(1.8,.72),(2.05,.5),(2.2,.28),(2.32,.17),(2.44,.16),(2.5,.23),(2.6,.2),(2.74,.07),(2.9,.02)],'Aramă',16,pi/16)
    lathe(q,0,0,[(2.86,.02),(2.93,.05),(3.,.05),(3.16,.008)],'Aur',7)


def umbrelă(p, x, d, z, m, r=.42, h=.72):
    p.vertical(x,d,z,z+h+.1,.013,'Lemn auriu',n=5)
    for i in range(8):
        a, b = tau*i/8+.2, tau*(i+1)/8+.2
        p.face([(x+r*cos(a),d+r*sin(a),z+h-.03),(x+r*cos(b),d+r*sin(b),z+h-.03),(x,d,z+h+.15)],m if i%2 else 'Stuc')
    p.vertical(x,d,z+.02,z+.24,.03,'Fier',n=5)
    lathe(p,x,d,[(z+.24,.15),(z+.265,.15)],'Stuc',9)
    for a in (.4,2.3,4.4):
        p.block(x+.27*cos(a),d+.27*sin(a),z+.1,.11,.11,.17,'Lemn')
        p.block(x+.33*cos(a),d+.33*sin(a),z+.24,.05,.1,.14,'Lemn')


KX, KT = 12.7, 6.7
chioșc(p,KX,nord(KX)-KT,gazon(KT)-.02,.12)
for x,t,m in ((10.9,6.4,'c8504a'),(14.5,6.5,'3f8a86'),(11.3,8.0,'e0b04a'),(14.2,8.,'c8504a')):
    umbrelă(p,x,nord(x)-t,gazon(t),m)
for x,t,m,turn in ((-3.4,6.4,'c8584c',.2),(1.9,7.4,'5d86a4',-.3),(7.1,7.,'e0b04a',.5),(-10.6,6.9,'5f8a5a',.1)):
    # Picnics on the grass.
    q = Loc(p,x,nord(x)-t,gazon(t)+.012,turn)
    for i in range(5):
        q.face([(-.42+.168*i,-.3,0),(-.42+.168*(i+1),-.3,0),(-.42+.168*(i+1),.3,0),(-.42+.168*i,.3,0)],m if i%2 == 0 else 'Stuc')
    q.block(.22,.1,.05,.17,.12,.1,'Lemn auriu')
    for u,v,c in ((-.2,.05,'eff0ea'),(.12,-.16,'d9835a')):
        q.vertical(u,v,.02,.2,.09,c,.07,n=7)
        q.vertical(u,v,.2,.28,.034,'c1845a',.045,n=6)
        q.vertical(u,v,.27,.31,.05,'3b2c25',.03,n=6)
        q.tube((u,v,.05),(u+.2,v-.05,.04),.035,'44546a',n=4)
p.draw('Promenada nordică',0,0,0)


# --- Planting -------------------------------------------------------------------------------------------------------------

group('20  •  Sălcii, tei și plopi')
frunze = Batch([foliage('Frunză '+h,h) for h in
                ('31502b','42682f','5c8839','7ca144','a2b955','517b49','7f9f5b','a4b567','c0c17c','396239','6d8d3f','ab9a4c','cfa654','8f3f3a','b7605a')])
crengi, verde = city_parts(), Random(1168)
tei, plop, salcie, castan, mesteacăn, arțar = (0,1,2,3), (1,9,2,3), (5,6,7,8), (0,1,9,10), (2,3,4,7), (13,13,14,14)


def smoc(p, r, h, shade, n, leaf=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+verde.uniform(-.4,.4), verde.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        end = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(end,1.08-leaf)
        mid, t = base.lerp(end,.52)+up*.1*h*leaf, side*r*leaf*verde.uniform(.2,.33)
        frunze.face([base,mid-t,end,mid+t],verde.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(end,verde.uniform(.35,1.05))
            e = q+(out*.3+side*verde.choice((-.42,.42))+up*verde.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*verde.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            frunze.face([q,m-w,e,m+w],verde.choice(shade[1:] if u > -.1 else shade[:2]))


def copac(x, d, z, h, spread=1., shade=tei, sprigs=24, n=11, leaf=.8, trunchi=.42):
    span = TreeSpan(x,d,z,frunze,crengi)
    crengi.tube((x,d,z-.12),(x,d,z+trunchi*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+verde.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(trunchi-.1+.54*t)
        if j%2 == 0:
            crengi.tube((x,d,z+(trunchi-.06)*h),c,.011*h,'Bark',.004*h,4)
        k = h*verde.uniform(.16,.2)*(18/sprigs)**.36
        smoc(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def plopul(x, d, z, h):
    span = TreeSpan(x,d,z,frunze,crengi)
    crengi.tube((x,d,z-.12),(x,d,z+.8*h),.02*h,'Bark',.004*h,5)
    for j in range(46):
        t, a = (j+.5)/46, 2.4*j
        w = h*.085*min(1.,3.4*(t+.08))*(1.08-t)**.55
        smoc(xyz(x+w*cos(a),d+w*sin(a),z+h*(.09+.85*t)),h*.066*(1.15-.6*t),h*.085,plop,7)
    span.finish()


def salcia(x, d, z, h, lean=0., șuvițe=190):
    """A weeping willow whose strands hang down to the railing."""
    span = TreeSpan(x,d,z,frunze,crengi)
    X, D = x+lean*h*.5, d+.05*h
    crengi.tube((x,d,z-.12),(X,D,z+.5*h),.04*h,'Bark',.024*h,7)
    for j in range(34):
        a, w = 2.4*j, h*.34*sqrt((j+.5)/34)
        c = X+w*cos(a), D+w*sin(a), z+h*(.92-1.*(w/h)**1.6)
        if j%2:
            crengi.tube((X,D,z+.46*h),c,.012*h,'Bark',.004*h,4)
        smoc(xyz(*c),.12*h,.1*h,salcie,14,.8)
    for j in range(șuvițe):
        a, w = 2.4*j+verde.uniform(-.2,.2), h*(.15+.29*sqrt(verde.random()))
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.94-1.05*(w/h)**1.6))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        shade = verde.choice(salcie)
        for i in range(verde.randint(6,11)):
            e = q-up*.056*h+out*verde.uniform(-.004,.012)*h+side*verde.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.028*h-up*.03*h
                frunze.face([q,q.lerp(t,.5)-out*.01*h-side*.004*h,t,q.lerp(t,.5)+out*.01*h+side*.004*h],shade if i%3 else verde.choice(salcie))
            q = e
    span.finish()


def tufă(x, d, z, r, shade=None, n=16):
    span = TreeSpan(x,d,z,frunze,crengi)
    shade = shade or verde.choice((tei,salcie,mesteacăn))
    for j in range(n):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/n)
        smoc(xyz(x+w*cos(a),d+w*sin(a),z+r*(1.05-.9*(w/r)**2)*verde.uniform(.7,1.)),.42*r,.36*r,shade,12,.8)
    span.finish()


def crâng(name='Crown clusters'):
    global crengi
    crengi.draw(name+' • crengi',0,0,0)
    crengi = city_parts()
    frunze.flush(name)['breeze'] = .34


# The near bank. The river stays open in the middle.
for x,t,h,lean in ((-6.15,3.17,3.1,-.05),(8.2,3.17,3.3,.06),(-13.2,3.2,4.5,.05),(14.6,3.2,4.7,-.05),(18.6,3.2,5.,0.)):
    salcia(x,nord(x)-t,CHEI,h,lean)
crâng('Crown clusters • sălcii')
for x,t,h,sp,shade in ((-10.9,8.6,3.7,1.1,tei),(-14.4,7.6,4.6,1.1,castan),(-12.6,12.4,4.2,1.15,mesteacăn),(-8.3,12.6,3.,1.15,arțar),(8.9,12.6,3.1,1.15,tei),(16.9,12.6,4.1,1.1,castan),(17.6,8.4,4.9,1.1,tei),(20.6,8.,5.2,1.1,castan)):
    copac(x,nord(x)-t,gazon(t),h,sp,shade,46,15,.72)
for x,t,r in ((-15.1,5.9,.42),(-9.2,6.6,.34),(8.4,8.4,.36),(17.2,6.4,.42),(-6.1,12.4,.36),(5.8,13.,.38),(11.6,9.3,.34)):
    tufă(x,nord(x)-t,gazon(t),r)
crâng()
# The quay of the town, the square and the park beside the small church.
for u in (-3.25,-1.02,7.12,9.72,12.08,14.5):
    copac(*oraș(u,1.12),.01,1.32,.9,tei,20,10,.7,.5)
for u,v,h in ((-12.75,8.4,1.9),(-12.8,10.7,2.1),(-12.7,13.1,2.),(-10.35,14.45,1.5),(-9.05,14.45,1.4),(-6.5,14.5,1.45),(-5.95,12.6,1.7)):
    copac(*oraș(u,v),.0,h,1.02,verde.choice((tei,castan,tei)),24,11,.8)
for u,v,h in ((-20.4,3.1,2.5),(-22.9,2.7,2.7),(-25.4,2.9,2.8),(-28.,3.,2.9),(-14.6,9.4,2.3),(-16.6,10.6,2.6),(-18.9,9.6,2.7),(-20.9,11.8,2.9),(-15.3,13.4,2.4),(-17.7,14.6,2.6),(-22.6,14.8,2.8),(-25.,11.6,3.),(-27.4,14.,3.),
              (-13.9,16.6,2.3),(-20.2,16.4,2.5)):
    copac(*oraș(u,v),-.06,h,1.08,verde.choice((tei,castan,mesteacăn,tei,arțar)),24,11,.82)
# The green bank below the footbridge.
for x,t,h,kind in ((19.3,5.7,2.9,'t'),(21.7,6.6,3.1,'t'),(24.4,5.8,3.2,'t'),(27.4,6.4,3.2,'t'),(18.2,9.8,2.3,'t'),(23.4,2.1,3.4,'s'),(27.6,2.2,3.6,'s'),(16.7,10.6,3.4,'p'),(17.4,12.4,3.6,'p')):
    d = sud(x)+t
    if kind == 's':
        salcia(x,d,-.3,h,0.,120)
    elif kind == 'p':
        plopul(x,d,0.,h)
    else:
        copac(x,d,-.01,h,1.08,verde.choice((tei,castan,mesteacăn)),26,11,.82)
for x,t,r in ((17.6,1.9,.34),(18.8,1.5,.3),(20.6,1.7,.42),(22.2,1.4,.36),(25.4,1.6,.44),(19.9,4.9,.3)):
    tufă(x,sud(x)+t,-.45 if t < 2. else 0.,r,salcie)
crâng()
# Trees on the glacis in front of the fortress.
r = Random(1241)
for i in range(26):
    a = r.uniform(pi*1.02,pi*1.98)
    k = r.uniform(9.9,11.6)
    x, d = FORT[0]+k*cos(a), FORT[1]+k*sin(a)
    if d > 20.4:
        copac(x,d,city.ground(x,d)-.05,r.uniform(1.,1.5),1.1,r.choice((tei,castan,mesteacăn)),12,9,.95)
crâng('Crown clusters • glacis')
for a,b,l,w,turn,h in bancuri[:5]:
    # Willow scrub on the gravel.
    for _ in range(2):
        u, v = r.uniform(-.45,.45)*l, r.uniform(-.3,.3)*w
        tufă(a+u*cos(turn)-v*sin(turn),b+u*sin(turn)+v*cos(turn),JOS+.75*h,r.uniform(.2,.32),salcie,11)
crâng()
stuf = Random(55)


def rogoz(x, d, z, h, n=11):
    """Sedge and tall grass at the water."""
    for _ in range(n):
        a, b, k = x+stuf.uniform(-.2,.2), d+stuf.uniform(-.16,.16), h*stuf.uniform(.6,1.15)
        root, w = xyz(a,b,z-.05), xyz(1,stuf.uniform(-.6,.6),0)*.017
        frunze.face([root-w,root+w,root+up*k+xyz(stuf.uniform(-.08,.16)*k,stuf.uniform(-.1,.1)*k,0)],stuf.choice((1,2,3,6,7,10,11)))


for a,b,l,w,turn,h in bancuri:
    for _ in range(9):
        q, t = stuf.uniform(.55,1.02), stuf.uniform(0,tau)
        u, v = l*q*cos(t), w*q*sin(t)
        rogoz(a+u*cos(turn)-v*sin(turn),b+u*sin(turn)+v*cos(turn),JOS+h*(1-q*q),stuf.uniform(.2,.4))
for i in range(80):
    x = stuf.uniform(16.2,28.)
    t = stuf.uniform(1.05,2.2)
    rogoz(x,sud(x)+t,-.95+.66*(t-1.05),stuf.uniform(.3,.5))
for i in range(420):
    x, t = stuf.uniform(-17.,21.), stuf.uniform(5.3,17.)
    if abs(t-alee(x)) > .7 and hypot(x-KX,t-KT) > 1.2:
        rogoz(x,nord(x)-t,gazon(t),stuf.uniform(.1,.2),6)
frunze.flush('Crown clusters • rogoz')['breeze'] = .3
flori = Batch([foliage('Floare '+h,h) for h in ('d8344a','ef6f86','f6c93a','fbf3e4','8a5fb0','e8622f','5b83c6')])


def floricele(x, d, z, rx, rd, h, shades, n):
    for _ in range(n):
        a, b = x+verde.uniform(-rx,rx), d+verde.uniform(-rd,rd)
        q, k, s = xyz(a,b,z+h*verde.uniform(.7,1.15)), verde.uniform(.024,.04), verde.choice(shades)
        for i in range(3):
            c = pi*i/3
            flori.face([q+xyz(cos(c)*e*k,sin(c)*e*k,f*k) for e,f in ((-1,0),(0,-.7),(1,0),(0,.7))],s)


for i,x in enumerate(ROZE):
    d = nord(x)-3.17
    for _ in range(34):
        smoc(xyz(x+verde.uniform(-.56,.56),d+verde.uniform(-.2,.2),CHEI+.1),.1,.09,tei,2,.9)
    floricele(x,d,CHEI+.06,.56,.22,.16,((0,1),(1,3),(2,5),(0,3))[i%4],58)
def val(s, x, d):
    """Two lines swing out of a bud and curl up, as on the fronts across the river."""
    pts = [(.0,.0),(.55,.28),(1.25,.36),(1.95,.12),(2.45,-.35),(2.4,-.86),(1.95,-1.0),(1.62,-.74),(1.76,-.44)]
    return Linie([(x+s*a,d+b) for a,b in pts],.12)


for s,x,t0 in ((1,1.3,12.2),(-1,.7,12.2),(1,-10.6,14.4),(-1,-11.2,14.4)):
    way = val(s,x,nord(x)-t0)
    for i in range(round(way.s[-1]/.085)):
        a = .085*i
        k = .3*(1-.72*a/way.s[-1])
        x1, d1, _ = way.at(a,verde.uniform(-.7,.7)*k)
        z1 = gazon(nord(x1)-d1)
        smoc(xyz(x1,d1,z1+.03),.08,.07,tei,1,.9)
        for o,shades in ((-.62,(3,)),(0.,(0,)),(.62,(2,))):
            x1, d1, _ = way.at(a,o*k)
            floricele(x1,d1,z1+.02,.05,.05,.1,shades,2)
for i in range(130):
    x, t = verde.uniform(-16.,20.), verde.uniform(5.4,16.)
    if abs(t-alee(x)) > .8 and hypot(x-KX,t-KT) > 1.3 and not (11. < t < 14.5 and abs(x-1.) < 3.2):
        floricele(x,nord(x)-t,gazon(t),.26,.16,.12,((3,),(2,),(4,),(0,),(3,2))[i%5],6)
for i,x in enumerate(GARD[::2]):
    floricele(x,nord(x)-.1,CHEI+.74,.12,.12,.06,((0,1),(1,3),(5,2))[i%3],16)
CUTII = [-24.+1.62*i for i in range(24)]
p = city_parts()
for i,x in enumerate(CUTII):
    if -9.9 < x < -5.4 or x > 15.:
        continue
    # Boxes of geraniums hang on the wall of the quay and colour the water below.
    q = Loc(p,x,sud(x)-.13,0.,OS)
    q.block(0,0,-.02,.8,.17,.13,'Lemn')
    for _ in range(9):
        smoc(xyz(x+verde.uniform(-.34,.34),sud(x)-.16+verde.uniform(-.04,.04),.05),.09,.08,tei,2,.9)
    floricele(x,sud(x)-.18,-.05,.38,.08,.12,((0,0,1),(1,3),(0,5),(1,4))[i%4],30)
p.draw('Lădițe cu mușcate',0,0,0)
frunze.flush('Crown clusters • mușcate')['breeze'] = .16


# --- Life on the quay, in the square and in the park ----------------------------------------------------------------------

group('21  •  Viața orașului')
p = city_parts()
gard = [-27.+.92*i for i in range(47)]
for a,b in zip(gard,gard[1:]):
    # A plain iron railing on the quay, open at the bridge.
    if b < 15.5 and not (-9.9 < b and a < -5.4):
        da, db = sud(a)+.08, sud(b)+.08
        p.vertical(a,da,.05,.42,.018,'Fier',n=5)
        lathe(p,a,da,[(.41,.01),(.44,.032),(.48,.03),(.5,.006)],'Aur',6)
        for z,k in ((.4,.014),(.27,.007),(.13,.007)):
            p.tube((a,da,z),(b,db,z),k,'Fier',n=4)


def felinar(p, x, d, z, h=1.12, turn=OS):
    candelabru(Loc(p,x,d,z,turn),0.,0.,0.,h)


CHEI_SUD = (-25.5,-20.4,-15.6,-11.2,-4.35,-.15,1.35,6.95,10.95,14.9)
for x in CHEI_SUD:
    felinar(p,x,sud(x)+.42,.012)


def călăreț(p, x, d, z, turn):
    """A rider of bronze on a high plinth."""
    q = Loc(p,x,d,z,turn)
    q.block(0,0,.08,2.1,1.5,.16,'Piatră albă')
    q.block(0,0,.24,1.6,1.05,.16,'Piatră albă')
    q.block(0,0,.86,1.12,.62,1.1,'Dale')
    q.block(0,0,1.44,1.26,.76,.1,'Piatră albă')
    q.block(0,-.315,.9,.6,.03,.44,'Bronz')
    z = 1.49
    for u,v,lift in ((-.3,-.09,0.),(-.24,.1,0.),(.27,-.09,0.),(.34,.1,.14)):
        q.tube((u,v,z+lift),(u+(.05 if u < 0 else -.02),v,z+.36),.032,'Bronz',.05,n=6)
    q.tube((-.33,0,z+.46),(.3,0,z+.48),.135,'Bronz',.14,n=9)
    q.tube((.26,0,z+.52),(.47,0,z+.84),.1,'Bronz',.065,n=8)
    q.tube((.44,0,z+.84),(.63,0,z+.7),.062,'Bronz',.035,n=7)
    for a,b in (((-.44,.5),(-.56,.36)),((-.56,.36),(-.57,.14))):
        q.tube((a[0],0,a[1]+z),(b[0],0,b[1]+z),.045,'Bronz',.03,n=5)
    q.vertical(-.02,0,z+.54,z+.94,.1,'Bronz',.115,n=8)
    q.vertical(-.02,0,z+.94,z+1.1,.045,'Bronz',.06,n=7)
    lathe(q,-.02,0,[(z+1.08,.07),(z+1.14,.075),(z+1.2,.02)],'Bronz',8)
    for s in (-1,1):
        q.tube((0,s*.12,z+.58),(.1,s*.17,z+.3),.04,'Bronz',.03,n=5)
    q.tube((0,-.1,z+.86),(.24,-.16,z+.98),.028,'Bronz',n=5)
    q.tube((0,.1,z+.86),(.2,.08,z+.68),.028,'Bronz',n=5)


STATUIE = oraș(-9.75,4.55)
q = Loc(p,*STATUIE,0.,OS)
n = 16
for i in range(n):
    # A star of pale stone is laid round the monument.
    a, b = tau*i/n, tau*(i+.5)/n
    c = tau*(i-.5)/n
    r1, r0 = (2.55 if i%4 == 0 else 2.05 if i%2 == 0 else 1.75), 1.1
    q.face([(r0*cos(c),r0*sin(c),.011),(r1*cos(a),r1*sin(a),.011),(r0*cos(b),r0*sin(b),.011),(.7*r0*cos(a),.7*r0*sin(a),.011)],'Piatră albă' if i%2 == 0 else 'Țiglă deschisă')
călăreț(p,*STATUIE,.0,-.35)
for a in (.9,2.4,3.9,5.4):
    q.block(1.5*cos(a),1.5*sin(a),.1,.8,.4,.2,'Piatră albă')
    x, d, _ = q.local(1.5*cos(a),1.5*sin(a))
    floricele(x,d,.2,.34,.16,.1,(0,2,1),44)
for u,v in ((-11.7,2.7),(-12.2,6.3),(-7.95,2.6),(-11.6,9.6),(-6.35,9.2),(-10.9,13.1),(-7.6,13.3)):
    felinar(p,*oraș(u,v),0.,1.2)
for u,v,m in ((-11.95,8.5,'c8504a'),(-12.,10.3,'e0b04a'),(-11.1,11.6,'c8504a'),(8.2,1.05,'3f8a86'),(10.4,1.05,'e8d6b0'),(13.2,1.05,'c8504a'),(-2.1,1.1,'e0b04a')):
    umbrelă(p,*oraș(u,v),.012,m,.38,.7)
for u,v,t in ((-9.1,2.6,pi),(-10.7,2.5,pi),(-12.4,4.9,-pi/2),(-7.4,14.2,0.),(-9.7,14.2,0.)):
    bancă(p,*oraș(u,v),.012,OS+t)
for u,v in ((-6.05,5.2),(-6.05,6.7),(-6.05,8.2)):
    # Tubs with clipped trees before the portico of the town hall.
    x, d = oraș(u,v)
    p.block(x,d,.16,.36,.36,.32,'Lemn')
    tufă(x,d,.3,.27,tei,9)
p.draw('Piața Unirii • mobilier',0,0,0)


def ștrand(p, x, d, turn):
    """A thermal pool in the park, with warm blue water."""
    q = Loc(p,x,d,-.05,turn)
    q.block(0,0,.03,6.2,3.5,.1,'Dale')
    q.face([(a*2.6+c*.35,b*1.15+s*.35,.088) for a,b,c,s in ((-1,-1,-1,0),(-1,-1,0,-1),(1,-1,0,-1),(1,-1,1,0),(1,1,1,0),(1,1,0,1),(-1,1,0,1),(-1,1,-1,0))],'Piatră albă')
    q.face([(a*2.5+c*.3,b*1.05+s*.3,.095) for a,b,c,s in ((-1,-1,-1,0),(-1,-1,0,-1),(1,-1,0,-1),(1,-1,1,0),(1,1,1,0),(1,1,0,1),(-1,1,0,1),(-1,1,-1,0))],'Bazin')
    for u,v,c in ((-1.6,.4,'c1845a'),(-.7,-.5,'ebad87'),(.4,.5,'a36643'),(1.5,-.3,'ebad87'),(1.9,.6,'c1845a'),(-2.1,-.6,'ebad87')):
        lathe(q,u,v,[(.08,.05),(.13,.055),(.2,.05),(.24,.01)],c,7)
    for i in range(6):
        q.block(-2.4+.95*i,-1.98,.14,.24,.62,.06,'Stuc')
    q.block(3.9,.9,.6,1.3,2.,1.3,'Tencuială mentă')
    acoperiș(Loc(q,3.9,.9,0.),1.3,2.,1.25,.5,'Țiglă')
    geam(Loc(q,3.9,.9,0.),0.,-1.,.1,.34,.8,'Stuc',.17,2,'honey')


p = city_parts()
ȘTRAND = -22.6, -6.2
ștrand(p,*ȘTRAND,OS)
for x,d,m in ((-24.6,-7.9,'c8504a'),(-21.6,-7.9,'e0b04a')):
    umbrelă(p,x,d,-.05,m,.5,.8)
p.draw('Ștrandul termal',0,0,0)
for i,(u,w,h) in enumerate(((-1.2,.8,1.7),(1.1,.7,1.4))):
    bd.plume(f'Ștrand {i}',2*ochi-ȘTRAND[0]-u,ȘTRAND[1]+.1,.06,h,mouth=w,lean=.45,wide=.3,haze=.04,seed=31+i,paint=False)
for i,(x,d,z) in enumerate(((-4.8,-8.35,-.15),(4.2,-8.6,-.18))):
    # The moat never freezes, warm springs feed it.
    bd.plume(f'Șanțul cetății {i}',FORT[0]+.86*x,FORT[1]+.86*d,FORT_Z+.86*(z+.085*d)+.1,1.5,mouth=.75,lean=.5,wide=.32,haze=.1,seed=41+i,paint=False)


def facultatea(p, x, d, turn):
    """A long yellow school of about 1900 behind the trees of the right bank."""
    q = Loc(p,x,d,0.,turn)
    w, l, h = 6.4, 2.6, 2.9
    q.block(0,0,h/2-.1,w,l,h+.2,'Zid galben')
    q.block(0,0,.3,w+.08,l+.08,.8,'Piatră albă')
    q.block(0,-l/2-.1,1.4,1.7,.4,2.96,'Zid galben')
    for z,o in ((.98,.05),(1.96,.05),(2.86,.12)):
        inel(q,w,l,z,.08,'Stuc',o)
    for i in range(12):
        u = -w/2+.32+(w-.64)*i/11
        if abs(u) < .9:
            continue
        for z,hh,arc in ((.24,.54,0.),(1.14,.66,.14),(2.1,.58,0.)):
            geam(q,u,-l/2,z,.28,hh,'Stuc',arc,2)
    for u in (-.5,0.,.5):
        geam(q,u,-l/2-.3,1.14,.32,1.4,'Stuc',.16,2,'honey')
        geam(q,u,-l/2-.3,.1,.3,.7,'Stuc',.15,1,'curtain')
    q.block(0,-l/2-.1,2.92,1.84,.52,.09,'Stuc')
    balustradă(q,-.86,.86,-l/2-.26,2.96,.2)
    for s in (-1,1):
        f = Loc(q,0,0,0,s*pi/2)
        for i in range(4):
            for z,hh in ((1.14,.62),(2.1,.56)):
                geam(f,-.9+.6*i,-w/2,z,.28,hh,'Stuc',.0,1)
    acoperiș(q,w,l,h,1.15,'Țiglă veche')
    for u in (-2.2,2.2):
        horn(q,u,.4,h+.5,h+1.35)


p = city_parts()
facultatea(p,21.4,6.,.06)
for x in (18.6,22.4,26.2):
    felinar(p,x,sud(x)+4.1,.02)
for x in (19.6,24.):
    bancă(p,x,sud(x)+3.9,.03,.25)
p.draw('Facultatea de medicină',0,0,0)


# --- On the water ---------------------------------------------------------------------------------------------------------

group('22  •  Caiace, rațe și lebede')


def pe_apă(x, d):
    """The level of the river at a point, above or below the weir."""
    return SUS+undă(x,d) if d > pe_prag(x) and x > -5.3 else JOS+undă(x,d,4.5)


def caiac(p, x, d, turn, culoare, vestă, casca, bate=1):
    """A kayak and its paddler, one blade in the water."""
    q = Loc(p,x,d,pe_apă(x,d),turn,1.12)
    form = ((-.62,.02),(-.45,.05),(-.22,.085),(.05,.1),(.28,.08),(.48,.045),(.64,.012))
    def ring(k, z, sheer):
        side = [(u*(.9+.1*k),v*k,z+sheer*(u/.62)**2) for u,v in form]
        return [(u,-v,w) for u,v,w in side]+[(u,v,w) for u,v,w in side[::-1]]
    rings(q,[ring(.7,-.05,.03),ring(1.,.03,.05),ring(1.,.055,.05)],culoare,False)
    rings(q,[ring(1.,.055,.05),ring(.5,.09,.045),ring(.04,.1,.045)],'Stuc',False)
    lathe(q,-.03,0,[(.08,.075),(.125,.07),(.13,.045)],'Fier',9)
    q.vertical(-.05,0,.1,.33,.062,vestă,.08,n=8)
    q.vertical(-.045,0,.33,.44,.03,'c1845a',.042,n=7)
    lathe(q,-.045,0,[(.4,.05),(.44,.052),(.485,.035),(.5,.006)],casca,9)
    lo, hi = (.13,-.44*bate,.06), (.05,.4*bate,.42)
    q.tube(lo,hi,.009,'Fier',n=4)
    for s,t in ((-1,.36),(1,.66)):
        hand = tuple(a+(b-a)*(t if bate > 0 else 1-t) for a,b in zip(lo,hi))
        q.tube((-.05,s*.07,.3),hand,.021,vestă,.017,n=5)
    for (a,b,c),(e,f,g) in ((lo,hi),(hi,lo)):
        k = 1/hypot(e-a,f-b,g-c)
        u = tuple((m-n)*k*.17 for m,n in zip((a,b,c),(e,f,g)))
        for s in (1,-1):
            q.face([(a-.2*u[0],b-.2*u[1],c-.2*u[2]),(a+.4*u[0]+.045,b+.4*u[1],c+.4*u[2]),(a+u[0],b+u[1],c+u[2]),(a+.4*u[0]-.045,b+.4*u[1],c+.4*u[2])][::s],casca)


def dâră(p, x, d, turn, L, b, seed):
    """The quiet wash behind a boat."""
    r = Random(seed)
    for i in range(24):
        t = i/24
        for s in (-1,1):
            u, v = -.5*L-1.5*t-r.uniform(0,.1), s*(b+.24*t+r.uniform(-.03,.03))
            a, w = r.uniform(.05,.13)*(1.1-t), r.uniform(.008,.016)*(1.2-t)
            pts = [(u+e*a,v+f*w-s*e*a*.16) for e,f in ((-1,-.5),(0,-1.),(1,0.),(0,1.),(-.8,.6))]
            line = [(x+m*cos(turn)-n*sin(turn),d+m*sin(turn)+n*cos(turn)) for m,n in pts]
            p.face([(e,f,pe_apă(e,f)+.012) for e,f in line],'Dâră' if i%3 else 'Spumă')


def rață(p, x, d, turn, k=1., drake=True):
    q = Loc(p,x,d,pe_apă(x,d)-.012,turn,k)
    body, back = ('b9b3a8','5e5347') if drake else ('8f7352','6f583e')
    rings(q,[[(u+a*cos(j*pi/4),b*sin(j*pi/4),h) for j in range(8)] for u,a,b,h in ((0.,.1,.05,-.02),(0.,.135,.068,.03),(-.012,.12,.058,.07),(-.02,.06,.03,.088))],body)
    q.tube((-.09,0,.05),(-.17,0,.085),.03,back,.008,n=5)
    q.tube((.08,0,.05),(.1,0,.115),.026,'eceae2' if drake else body,.022,n=6)
    lathe(q,.105,0,[(.1,.018),(.125,.034),(.155,.032),(.175,.008)],'2f6b4a' if drake else '7d6446',7)
    q.tube((.13,0,.135),(.175,0,.128),.014,'e0a93c',.008,n=4)


def lebădă(p, x, d, turn, k=1.):
    q = Loc(p,x,d,pe_apă(x,d)-.02,turn,k)
    rings(q,[[(u+a*cos(j*pi/5),b*sin(j*pi/5),h+.05*max(0.,-cos(j*pi/5))*(i > 1)) for j in range(10)] for i,(u,a,b,h) in enumerate(((0.,.18,.09,-.03),(0.,.25,.125,.06),(-.03,.23,.115,.13),(-.06,.13,.06,.18)))],'fbfaf5')
    q.tube((-.2,0,.12),(-.33,0,.19),.05,'fbfaf5',.01,n=6)
    neck = ((.19,.08),(.27,.19),(.25,.32),(.27,.41),(.33,.42))
    for (a,b),(c,e) in zip(neck,neck[1:]):
        q.tube((a,0,b),(c,0,e),.034,'fbfaf5',.03,n=7)
    q.tube((.33,0,.42),(.4,0,.395),.024,'e58a3c',.008,n=5)


p = city_parts()
for i,(x,d,turn,c,v,h,b) in enumerate(((9.4,-35.2,2.84,'d9482f','e8b23a','f3f0e6',1),(8.3,-38.6,2.9,'3a78b0','d9482f','e8b23a',-1),(-1.,-24.6,.24,'e8b23a','3a78b0','d9482f',1),
                                        (-2.4,-19.4,.39,'4f9a5e','e8622f','f3f0e6',-1),(6.1,-27.4,-.16,'d9482f','4f9a5e','f3f0e6',1),(-6.4,-50.2,-.64,'8a5fb0','e8b23a','d9482f',1),(14.2,-25.5,2.64,'e8b23a','d9482f','f3f0e6',1))):
    caiac(p,x,d,turn,c,v,h,b)
    dâră(p,x,d,turn,1.4,.06,60+i)
for x,d,turn,k in ((11.2,-44.4,2.64,1.25),(12.2,-45.2,2.94,1.25),(-.2,-32.6,.54,1.2),(15.6,-41.,2.24,1.3)):
    lebădă(p,x,d,turn,k)
r = Random(23)
for x,d,turn,n in ((8.4,-43.4,2.74,5),(5.4,-39.6,3.34,4),(2.,-34.8,.44,5),(-8.6,-41.6,1.34,4),(16.2,-33.,2.94,4),(4.4,-19.6,2.84,3),(20.4,-40.,2.84,4),(-6.6,-44.4,-2.74,3),(-.6,-51.8,2.94,3)):
    for i in range(n):
        a, b = x-.34*i*cos(turn)+r.uniform(-.14,.14), d-.34*i*sin(turn)+r.uniform(-.2,.2)
        rață(p,a,b,turn+r.uniform(-.3,.3),1.35 if i < 2 else r.uniform(.8,1.25),i%2 == 0)
p.draw('Caiace și păsări de apă',0,0,0)


def pescăruș(p, x, d, z, turn, k=1.):
    """A gull at rest."""
    q = Loc(p,x,d,z,turn,k)
    rings(q,[[(u+a*cos(j*pi/3),b*sin(j*pi/3),h) for j in range(6)] for u,a,b,h in ((0.,.05,.03,.05),(0.,.1,.045,.09),(-.01,.09,.045,.13),(-.02,.03,.02,.15))],'f6f4ee')
    q.tube((-.03,0,.13),(-.17,0,.11),.03,'9aa3aa',.006,n=5)
    lathe(q,.09,0,[(.12,.015),(.15,.034),(.18,.03),(.2,.008)],'f6f4ee',6)
    q.tube((.115,0,.16),(.155,0,.15),.01,'e2a63a',.003,n=4)
    for s in (-1,1):
        q.tube((0,s*.015,0),(0,s*.015,.06),.006,'e2a63a',n=3)


def stârc(p, x, d, z, turn, k=1.):
    """A grey heron in the shallows."""
    q = Loc(p,x,d,z,turn,k)
    for s in (-1,1):
        q.tube((0,s*.025,-.1),(0,s*.025,.3),.009,'8a7f66',n=3)
    q.tube((-.17,0,.27),(.07,0,.38),.04,'8c979f',.055,n=6)
    for a,b in zip(((.05,.38),(.13,.47),(.09,.58),(.12,.67)),((.13,.47),(.09,.58),(.12,.67),(.17,.68))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.02,'d9dde0',.018,n=5)
    q.tube((.17,0,.68),(.29,0,.665),.012,'d9a23a',.003,n=4)


p, r = city_parts(), Random(8)
for a,b,l,w,turn,h in bancuri:
    # Pebbles and driftwood on the gravel bars, a few gulls.
    for i in range(46):
        q, t = sqrt(r.uniform(0.,1.25)), r.uniform(0,tau)
        u, v = l*q*cos(t), w*q*sin(t)
        x, d = a+u*cos(turn)-v*sin(turn), b+u*sin(turn)+v*cos(turn)
        if d > nord(x)+.3:
            k = r.uniform(.035,.1) if i%7 else r.uniform(.1,.17)
            piatră(p,x,d,JOS+h*(1-min(1.,q*q))-.03,k,.05+.7*k,r,r.choice(('Bolovani','Piatră','Prundiș','Piatră albă')))
    for i in range(4):
        q, t = r.uniform(0.,.7), r.uniform(0,tau)
        u, v = l*q*cos(t), w*q*sin(t)
        pescăruș(p,a+u*cos(turn)-v*sin(turn),b+u*sin(turn)+v*cos(turn),JOS+h*(1-q*q)-.01,r.uniform(0,tau),1.3)
q = Loc(p,-3.3,-46.4,JOS+.2,-1.1)
q.tube((-.7,0,0),(.6,.1,.12),.06,'Piatră',.035,n=6)
q.tube((.2,.06,.08),(.5,-.2,.24),.03,'Piatră',.01,n=5)
for x,d,turn,k in ((2.2,-51.5,2.84,1.35),(-6.,-39.2,.44,1.3),(-7.3,-29.9,2.74,1.3),(6.2,-52.,.24,1.25)):
    stârc(p,x,d,JOS+.05,turn,k)
for i,x in enumerate((-9.1,-1.5,6.1)):
    pescăruș(p,x,nord(x)-.1,CHEI+.08+.36,.4+i,1.1)


def undițar(p, x, d, z, turn, coat):
    """An angler in waders with a long rod."""
    q = Loc(p,x,d,z,turn)
    omul(q,0,0,0,.46,coat,'5a6248','6e7a52')
    q.tube((.03,.03,.3),(.18,.02,.32),.02,coat,n=4)
    q.tube((.1,.02,.29),(1.5,0,.86),.01,'Lemn',.004,n=3)


undițar(p,-2.2,-47.4,JOS+.02,2.64,'c9503f')
undițar(p,-8.2,-35.4,JOS+.08,.34,'3f6a8f')
p.draw('Pietriș și păsări',0,0,0)


# --- People, bicycles and flags -------------------------------------------------------------------------------------------

group('23  •  Orădeni')
haine = ['c9503f','e2ad55','eff0ea','3f6a8f','5e7f63','8d5f86','d9835a','b7c3b0','f0c9b8','39506a','e8e2d2','a6505a']
r = Random(1113)
tălpi = [(*oraș(r.uniform(-4.9,15.4),r.uniform(.5,1.6)),.012,r.choice((1,2,2,3))) for _ in range(26)]
tălpi += [(*oraș(r.uniform(-26.,-10.4),r.uniform(.5,1.5)),.012,r.choice((1,2,2))) for _ in range(9)]
for u,v,n in ((-12.4,2.9,2),(-11.,3.6,3),(-9.6,2.2,2),(-8.2,3.4,2),(-11.7,5.6,1),(-8.1,5.9,2),(-10.2,7.4,3),(-8.9,8.9,2),(-6.4,4.4,2),(-6.2,7.4,2),(-6.9,9.9,3),(-10.4,12.8,2),(-8.6,13.4,2),(-6.4,12.9,2),
              (-12.3,12.,2),(-11.3,14.6,1),(-8.8,11.4,2),(-6.3,2.4,3),(-7.1,14.9,2)):
    tălpi.append((*oraș(u+r.uniform(-.2,.2),v+r.uniform(-.2,.2)),.012,n))
strollers('Orădeni',21,tălpi,haine,.37)
plimbare = [(x,nord(x)-t,CHEI+.004,n) for x,t,n in ((-12.8,1.3,2),(-10.6,1.8,1),(-8.6,1.1,3),(-6.6,1.7,2),(-4.9,1.05,2),(-3.75,1.75,1),(-1.6,1.2,2),(-.55,1.75,3),(1.2,1.15,2),(4.0,1.0,1),(5.4,1.6,2),(6.7,1.1,2),(8.6,1.6,2),(10.2,1.,1),(13.,1.4,2),(16.6,1.3,2),(18.8,1.6,1))]
plimbare += [(x,nord(x)-alee(x)+o,gazon(alee(x))+.02,n) for x,o,n in ((-12.2,.1,2),(-7.6,-.1,2),(-2.4,.15,3),(1.4,-.1,2),(6.4,.1,2),(10.9,0.,1),(16.2,.1,2))]
strollers('La plimbare',22,plimbare,haine,.42)
strollers('Pe pod',23,[(*pod.local(u,s*1.28)[:2],cale(u)+.06,n) for u,s,n in ((3.4,1,2),(8.,1,1),(12.6,1,2),(16.8,1,3),(22.4,1,2),(27.,1,1),(32.6,1,2),(37.,1,2),(6.,-1,2),(14.6,-1,1),(24.4,-1,2),(34.,-1,2))],haine,.37)
pas = Loc(None,*PAS0,0.,PAS)
strollers('Pe pasarelă',24,[(*pas.local(u,v)[:2],tablia(u)+.01,n) for u,v,n in ((3.4,.1,2),(7.6,-.1,1),(11.9,.1,2),(15.2,0.,1),(20.6,.1,2),(25.4,-.1,2),(30.8,.1,1))],haine,.36)
strollers('Pe malul drept',25,[(x,sud(x)+t,.03,n) for x,t,n in ((17.9,3.2,2),(20.4,3.3,2),(23.,3.2,1),(25.6,3.3,3),(18.4,7.6,2),(22.,8.4,2))]
          +[(x,d,-.045,n) for x,d,n in ((-19.4,-7.6,2),(-25.4,-6.,2),(-17.,-2.6,2),(-20.6,-1.6,2))],haine,.36)


def biciclist(p, x, d, z, turn, shirt, k=1.12):
    """Somebody on a bicycle."""
    q = Loc(p,x,d,z,turn,k)
    for u in (-.15,.15):
        for i in range(12):
            a, b = tau*i/12, tau*(i+1)/12
            q.tube((u+.1*cos(a),0,.105+.1*sin(a)),(u+.1*cos(b),0,.105+.1*sin(b)),.009,'Fier',n=3)
        for i in range(3):
            c = pi*i/3+.3
            q.tube((u-.1*cos(c),0,.105-.1*sin(c)),(u+.1*cos(c),0,.105+.1*sin(c)),.003,'zinc',n=3)
    for a,b in (((-.15,.105),(-.05,.26)),((-.05,.26),(.12,.27)),((-.02,.1),(.12,.27)),((-.15,.105),(-.02,.1)),((-.02,.1),(-.05,.27)),((.15,.105),(.11,.32))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.011,shirt,n=4)
    q.tube((.11,-.05,.33),(.11,.05,.33),.009,'Fier',n=4)
    q.block(-.055,0,.285,.09,.045,.022,'Fier')
    q.tube((-.05,0,.29),(.02,0,.47),.056,shirt,.068,n=7)
    for s in (-1,1):
        q.tube((.01,s*.05,.44),(.11,s*.045,.34),.018,shirt,.014,n=4)
        q.tube((-.05,s*.03,.29),(.045,s*.035,.2+.03*s),.032,'39465a',.024,n=5)
        q.tube((.045,s*.035,.2+.03*s),(-.01,s*.035,.08+.04*s),.022,'39465a',.016,n=5)
    lathe(q,.035,0,[(.47,.02),(.51,.046),(.56,.045),(.6,.012)],'c1845a',8)
    lathe(q,.03,0,[(.55,.052),(.585,.045),(.612,.01)],shirt,8)


p = city_parts()
for x,t,way,shirt in ((-11.6,4.7,0,'e2ad55'),(-5.7,4.08,1,'3f6a8f'),(-1.15,4.72,0,'d9482f'),(.15,4.7,0,'eff0ea'),(4.75,4.08,1,'5e7f63'),(9.1,4.72,0,'8d5f86'),(13.6,4.1,1,'d9835a'),(17.4,4.7,0,'3f6a8f')):
    biciclist(p,x,nord(x)-t,CHEI+.01,atan2(nord(x+.2)-nord(x-.2),.4)+pi*(1-way),shirt)
for u,v,t,shirt in ((3.1,.72,0.,'d9482f'),(12.2,.7,pi,'eff0ea'),(-13.6,.8,0.,'3f6a8f'),(-9.8,8.2,.5,'e2ad55')):
    biciclist(p,*oraș(u,v),.014,OS+t,shirt,.98)
for x,t,c in ((-7.3,1.35,'8a5a3a'),(5.9,1.95,'e9e2d2'),(2.0,1.55,'4a3b30')):
    # Dogs.
    q = Loc(p,x,nord(x)-t,CHEI+.004,.2,1.1)
    q.tube((-.09,0,.12),(.09,0,.125),.036,c,.04,n=6)
    q.tube((.09,0,.14),(.15,0,.2),.03,c,.028,n=5)
    q.tube((.14,0,.2),(.2,0,.18),.024,c,.012,n=5)
    q.tube((-.1,0,.13),(-.16,0,.2),.012,c,.006,n=3)
    for u in (-.07,.07):
        for s in (-1,1):
            q.tube((u,s*.022,0),(u,s*.022,.1),.011,c,n=4)
p.draw('Biciclete și câini',0,0,0)
STEAG = ('2f55a4','f2c62f','c9302c')
p = city_parts()
for i,(x,d,z,h,w) in enumerate(((*oraș(-1.62,2.18),PH+.04,1.85,.95),(*oraș(-4.75,3.05),PH+.04,1.7,.85),(-15.,nord(-15.)-3.2,CHEI,3.6,1.2),(16.7,nord(16.7)-3.2,CHEI,3.6,1.2))):
    p.vertical(x,d,z,z+h,.022,'Stuc',.014,6)
    lathe(p,x,d,[(z+h-.01,.02),(z+h+.03,.04),(z+h+.08,.03),(z+h+.1,.006)],'Aur',7)
    tricolour(f'Tricolor {i}',x+.02,d,z+h-.05,w,STEAG,.18,vertical=True)
p.draw('Catarge',0,0,0)
flori.flush('Quayside planting • trandafiri și mușcate')['breeze'] = .18


# --- Light ----------------------------------------------------------------------------------------------------------------

group('24  •  Lumini')
p = city_parts()
MAL_LUMINI = (-12.4,-8.9,-5.75,-1.5,2.65,6.2,10.05,13.95,18.)
for x in MAL_LUMINI:
    felinar(p,x,nord(x)-3.1,CHEI+.03,1.5,atan2(nord(x+.2)-nord(x-.2),.4))
for x in (-10.4,-4.6,3.4,8.9,16.4):
    t = alee(x)+.95
    felinar(p,x,nord(x)-t,gazon(t),1.35,.4)
p.draw('Felinare',0,0,0)


def lumină(name, x, d, z, watts, tint='ffc47c', size=.1):
    return lamp(name,xyz(x,d,z),watts,size,tint)


def reflector(x, d, z, watts, cel, size=.3, tint='ffd2a0'):
    lamp('Reflector',xyz(x,d,z),watts,size,tint,xyz(*cel)).visible_glossy = False


for i,x in enumerate(CHEI_SUD):
    lumină('Chei • felinar',x,sud(x)+.42,1.2,48.)
for x in MAL_LUMINI:
    lumină('Promenadă • felinar',x,nord(x)-3.1,CHEI+1.6,62.)
for x in (-10.4,3.4,16.4):
    lumină('Gazon • felinar',x,nord(x)-alee(x)-.95,gazon(alee(x)+.95)+1.45,44.)
for u in (0.,*PILE[:3]):
    lumină('Pod • candelabru',*pod.local(u,LAT_POD+.02,cale(u)+1.42),40.,'ffd09a')
for u,v in ((-11.7,2.7),(-12.2,6.3),(-7.95,2.6),(-6.35,9.2),(-10.9,13.1),(-7.6,13.3)):
    lumină('Piață • felinar',*oraș(u,v),1.3,44.)
# The synagogue: washed from the quay, its dome from the corner turrets.
for u,cel,w in ((2.3,(2.6,2.,2.9),27.),(4.15,(4.15,1.6,3.3),34.),(6.,(5.7,2.,2.9),27.)):
    reflector(*oraș(u,.32),.62,w,(*oraș(*cel[:2]),cel[2]))
for u,v,z,w in ((.95,3.2,5.,60.),(7.35,3.2,5.,60.),(4.15,.3,5.6,30.)):
    reflector(*oraș(u,v),z,w,(*oraș(4.15,4.),7.8),.5,'e9efff')
lumină('Sinagoga • lanternă',*oraș(4.15,3.9),9.45,10.,'ffcf90',.05)
# The clock tower, the Moon Church, the Black Eagle and the bishop's palace.
for u,v,z,w,cel in ((-5.2,.2,.7,48.,(-4.8,2.4,4.8)),(-2.9,1.1,4.1,88.,(-4.75,2.4,7.4)),(-7.1,.5,1.1,96.,(-4.9,2.5,7.8)),(-2.7,.3,.62,24.,(-2.7,1.95,2.5)),
                      (-.3,12.1,4.2,55.,(.78,13.1,6.4)),(1.9,11.7,4.6,50.,(.78,13.1,6.)),(-2.7,13.6,4.2,70.,(-2.1,15.2,4.)),(-1.1,13.5,3.9,60.,(-.6,15.2,4.)),
                      (-9.2,12.9,.3,60.,(-8.8,15.6,2.6)),(-6.9,12.6,.3,60.,(-6.4,15.6,3.)),(-8.,13.,1.6,66.,(-7.9,16.6,4.2)),
                      (-16.6,3.4,.1,40.,(-16.2,4.7,1.6)),(-14.2,3.4,.1,44.,(-14.3,5.,3.4))):
    reflector(*oraș(u,v),z,w,(*oraș(*cel[:2]),cel[2]))
for u,w in ((-.02,30.),(8.45,36.),(10.95,36.),(13.25,34.)):
    reflector(*oraș(u,.62),.1,w,(*oraș(u,1.95),2.4))
# The footbridge, the weir, the pool and the fortress.
for u in (7.8,17.8,27.):
    lumină('Pasarelă',*pas.local(u,0.,tablia(u)+1.),24.,'ffe2bd').visible_glossy = False
x, d, _ = pas.local(PILON-1.5,0.)
reflector(x,d,tablia(PILON)+.2,70.,(*pas.local(PILON,0.)[:2],tablia(PILON)+4.6),.3,'fff0dc')
for s,w in ((14.,26.),(27.,30.),(39.,30.),(50.,26.)):
    x, d, _ = prag.at(s,3.4)
    reflector(x,d,JOS+.7,w,(*prag.at(s,.3)[:2],SUS-.2),.8,'cfeaf2')
lumină('Ștrand',ȘTRAND[0],ȘTRAND[1],.5,26.,'8fe6ea',.5).visible_glossy = False
for x,d in ((-6.,-7.6),(0.,-9.2),(6.,-7.2)):
    lamp('Cetate • reflector',xyz(FORT[0]+.86*x,FORT[1]+.86*d-1.2,FORT_Z+.086*d+.5),34.,.5,'ffd2a0',xyz(FORT[0]+.6*x,FORT[1]+.5*d,FORT_Z+.4)).visible_glossy = False
for x in (18.6,22.4):
    lumină('Mal drept • felinar',x,sud(x)+4.1,1.2,40.)
lumină('Chioșc',KX,nord(KX)-KT,gazon(KT)+1.05,16.,'ffc98a',.12)


# --- East to the left -----------------------------------------------------------------------------------------------------


def întoarce():
    """Turn both banks and the river over about the axis of the view, and let everything else stand."""
    from mathutils import Matrix
    axis, middle, flat = xyz(1.,0.,0.), xyz(ochi,0.,0.), Matrix.Scale(-1.,4,(1.,0.,0.))
    glass = Matrix.Translation(middle) @ Matrix.Scale(-1.,4,axis) @ Matrix.Translation(-middle)
    done = set()
    for part in sc.collection.children:
        if part.name[:2] not in ('09',*map(str,range(10,17)),*map(str,range(19,25))):
            continue
        for ob in part.objects:
            if ob.name.startswith(('Crown clusters • glacis','Cetate')) or '• steam' in ob.name:
                continue
            if ob.name.startswith('Tricolor'):      # a flag still flies to the right of its pole
                ob.location = glass @ ob.location+.04*axis
                continue
            if ob.type == 'MESH' and ob.data.name not in done:
                done.add(ob.data.name)
                ob.data.transform(flat)
                ob.data.flip_normals()
            ob.matrix_basis = glass @ ob.matrix_basis @ flat
            if 'crown_faces' in ob:                 # first face, last face and the root of every tree
                ob['crown_faces'] = [-v if i%5 == 2 else v for i,v in enumerate(ob['crown_faces'])]


întoarce()
