"""The White Tower on the Thermaic Gulf, looking past the port towards Mount Olympus."""
from math import atan2, cos, exp, hypot, pi, radians, sin
from random import Random

from mathutils import noise

import backdrop as bd
from civic import saloon, strollers, tyre_offset
from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, foliage, key, moments, sunrise, sunset


pitch, distance, target = 12.7, 190., 5.
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 436.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

sea = -.52
tower = -1.8, 0.
away = xyz(0.,1.,0.)


def far(d):
    """Forced perspective along the old seafront, from full size by the tower to the port."""
    return 1. if d<4. else exp((4.-d)/25.)


def project(u, d, v):
    """Place a point at depth d on the picture plane, u right and v up from its centre."""
    dz = (v*(distance+d*cos(angle))-focus*d*sin(angle))/(focus*cos(angle)+v*sin(angle))
    return u*(distance+d*cos(angle)-dz*sin(angle))/focus, d, target+dz


class Route:
    """A curved shore or street. Stations run away from the viewer, offsets to its right."""
    def __init__(self, points):
        curve, last = [], len(points)-1
        for i in range(last):
            knots = [points[min(last,max(0,j))] for j in range(i-1,i+3)]
            for k in range(24):
                t = k/24.
                curve.append(tuple(.5*(2.*b+(c-a)*t+(2.*a-5.*b+4.*c-e)*t*t+(3.*b-a-3.*c+e)*t**3)
                                   for a,b,c,e in zip(*knots)))
        self.curve = curve+[points[-1]]
        self.stations = [0.]
        for a,b in zip(self.curve,self.curve[1:]):
            self.stations.append(self.stations[-1]+hypot(b[0]-a[0],b[1]-a[1]))
        self.length = self.stations[-1]

    def at(self, s, offset=0.):
        low, high = 1, len(self.curve)-1
        while low < high:
            i = (low+high)//2
            low, high = (i+1,high) if self.stations[i]<s else (low,i)
        a, b = self.curve[low-1], self.curve[low]
        t = (s-self.stations[low-1])/(self.stations[low]-self.stations[low-1])
        dx, dy = b[0]-a[0], b[1]-a[1]
        k = offset/hypot(dx,dy)
        return a[0]+dx*t+dy*k, a[1]+dy*t-dx*k

    def turn(self, s):
        (x,d),(u,v) = self.at(max(0.,s-.2)),self.at(min(self.length,s+.2))
        return atan2(v-d,u-x)*180./pi

    def station(self, d):
        """The first station at a given distance from the viewer."""
        return next((s for s,(_,y) in zip(self.stations,self.curve) if y>=d),self.length)

    def pace(self, s, offset):
        """Metres gained beside the route for every metre along it."""
        s = min(s,self.length-.6)
        (x,d),(u,v) = self.at(s,offset),self.at(s+.5,offset)
        return max(.35,2.*hypot(u-x,v-d))


quay = Route([(-46.,-42.),(-36.,-36.5),(-27.,-30.8),(-19.8,-24.6),(-14.4,-17.8),(-10.9,-11.),
              (-8.9,-4.6),(-7.4,.8),(-4.9,5.2),(-1.2,7.5),(2.6,8.4),(5.6,9.2),(7.7,10.8),
              (9.1,13.4),(9.6,16.5),(8.8,20.),(6.9,22.8),(4.5,25.),(2.5,26.3)])
road = Route([(1.4,-78.),(1.1,-58.),(1.1,-44.),(1.5,-32.),(2.3,-20.),(3.6,-9.),(5.3,0.),
              (7.6,5.),(10.,8.8),(11.6,12.8),(11.8,16.8),(10.4,20.8),(8.,23.9),(5.4,26.2),(3.4,27.8)])
alexandrou = Route([(-58.,-76.5),(-46.,-66.5),(-34.,-57.),(-23.,-49.4),(-13.,-44.),(-5.,-40.8),(1.1,-39.4)])


class Miniature(Frame):
    """A frame that shrinks everything in it, including the thickness of posts and beams."""
    def child(self, *args, **options):
        other = Frame.child(self,*args,**options)
        other.__class__ = Miniature
        return other

    def _solid(self, draw, a, b, *sizes):
        k = self.z.length
        full = Frame.__new__(Frame)
        full.origin, full.parts = self.origin, self.parts
        full.x, full.d, full.z = (v.normalized() for v in (self.x,self.d,self.z))
        draw(full,[v*k for v in a],[v*k for v in b],*(None if v is None else v*k for v in sizes))

    def tube(self, a, b, radius, mat, end=None, n=7):
        self._solid(lambda f,p,q,r,e:Frame.tube(f,p,q,r,mat,e,n),a,b,radius,end)

    def beam(self, a, b, width, depth, mat):
        self._solid(lambda f,p,q,w,l:Frame.beam(f,p,q,w,l,mat),a,b,width,depth)


def scaled(f, k):
    f.x, f.d, f.z = f.x*k, f.d*k, f.z*k
    f.__class__ = Miniature
    return f


# --- Materials ---------------------------------------------------------------------------

def finishes():
    for name,tone,shade,scale,bump in (
        ('Wall ivory','fff3df','ead6b6',(1.9,1.9,.9),.006),
        ('Wall white','fffaf0','e9dcc6',(1.7,1.7,.8),.005),
        ('Wall cream','f7e6c4','dcc096',(1.8,1.8,.9),.006),
        ('Wall sand','eed3a8','cfa978',(1.9,1.9,.9),.006),
        ('Wall apricot','edc39a','cc9468',(1.9,1.9,.9),.006),
        ('Wall rose','e8c6b2','c99c86',(1.9,1.9,.9),.006),
        ('Wall dove','dcdcd4','b7b8b2',(1.9,1.9,.9),.006),
        ('Bare concrete','c9c0b2','a59b8c',(2.4,2.4,1.6),.01),
        ('White paint','fffaf1','e6d9c6',(3.,3.,3.),.003),
        ('Terracotta terrace','c98f6b','a96a4b',(3.1,3.1,3.1),.006),
        ('Cement tile','dccbad','bda784',(2.6,2.6,2.6),.006),
        ('Grey felt','aaa39a','8a837b',(2.1,2.1,2.1),.008),
        ('Roof tile','c8714b','984a30',(9.,3.,3.),.02),
        ('Limestone','efdfc0','cdb58e',(3.,3.,5.),.012),
        ('Dressed stone','ead6b0','c9ad80',(3.,3.,5.),.012),
        ('Quay stone','dccbac','b19a78',(2.7,2.7,5.),.014),
        ('Granite setts','c3b8a8','a3978a',(4.,4.,4.),.006),
        ('Pavement','e4d6bd','cbb897',(2.2,2.2,2.2),.004),
        ('Asphalt','6c6a6f','55545b',(1.9,1.9,1.9),.004),
        ('Boardwalk','a87b55','7e573a',(1.2,7.,2.),.01),
        ('Lawn','7d9a49','587634',(1.6,1.6,1.6),.02),
        ('Garden gravel','ead8b4','cfb68c',(6.,6.,6.),.006),
        ('Oak door','6d4028','41241a',(9.,9.,1.5),.008),
        ('Teak','a4683c','6f4124',(2.,8.,8.),.008),
        ('Salt timber','6b4630','41291f',(2.,8.,8.),.01),
        ('Deck','c79a63','96693f',(2.,9.,4.),.006),
        ('Brick','b9694c','8a4632',(6.,6.,9.),.012),
        ('Cycle path','b9776a','9a5d53',(3.,3.,3.),.004),
        ('Byzantine brick','cf8a63','a45f45',(2.6,2.6,9.),.012),
        ('Headland earth','8f9a5c','6b7a45',(1.4,1.4,1.4),.04),
        ('Dry headland','b7a873','8d8a59',(1.,1.,1.),.03),
        ('Beach','e3cfa4','c4a878',(3.,3.,3.),.01),
        ('Upper town earth','a5a276','7d8459',(.9,.9,.9),.03),
    ):
        surface(name,tone,.78,texture=(shade,scale,bump))
    for name,tone,rough,metal in (('Steel','cfd2d6',.3,.75),('Iron','3d3f45',.45,.4),
                                  ('Tank','e9ebee',.32,.35),('Collector','22314f',.14,.35),
                                  ('Dark glass','35424e',.13,.2),('Recess','7f7468',.8,0.),
                                  ('Road paint','f3eee2',.7,0.),('Rubber','2a2a2e',.7,0.),
                                  ('Greek blue','1f62b5',.6,0.),('Greek white','fbfbf8',.6,0.),
                                  ('Loophole','43352b',.9,0.),('Honey brass','e3b155',.3,.7),
                                  ('Honey paint','e9b23c',.5,0.),('Coach red','c62f2b',.35,.1),
                                  ('Umbrella steel','dfe4ec',.36,.4),('Umbrella shade','aeb9c9',.36,.4),('Bronze','4f4638',.4,.6),
                                  ('Hull red','a8362c',.5,0.),('Navy','24405f',.5,0.),('Ship green','2f6655',.5,0.),
                                  ('Sailcloth','fffaf0',.7,0.),('Crane grey','65727f',.5,.2),('Crane cab','c9a13f',.5,0.),
                                  ('Crane blue','3b6fa5',.5,.1),('Lead','8d9a9c',.5,.3),
                                  ('Skin','d9a07c',.7,0.),('Denim','3d4a63',.8,0.),('Rose bloom','e0557a',.7,0.),
                                  ('Lantana','f2a53a',.7,0.),('White bloom','fff6ec',.7,0.),('Violet bloom','8f63b8',.7,0.)):
        surface(name,tone,rough,metal)
    for name,tone in (('Cloth green','3f7f5c'),('Cloth blue','3573ad'),('Cloth orange','e58a3a'),
                      ('Cloth straw','f0d79f'),('Cloth russet','b9543a'),('Cloth white','fff6e6'),
                      ('Cloth wine','8f3347'),('Cloth teal','2f8a8d')):
        surface(name,tone,.8)
    # Rooms are lit one by one. The dark flats mirror the sky instead.
    for i,(tone,glow) in enumerate((('ffc06a',2.3),('ffd08c',1.6),('ff9f4d',1.4),
                                    ('ffe2b0',.8),('6d7f8f',0.),('7f8f9c',0.),('5b6a78',0.))):
        pane = surface('Flat window %d'%i,'3a4753' if glow else tone,.16,.15)
        if glow:
            shader = pane.node_tree.nodes['Principled BSDF']
            shader.inputs['Emission Color'].default_value = color(tone)
            for frame,phase in moments:
                k = dict(night=1.,dusk=.95,evening=.55,dawn=.4,day=.02)[phase]
                key(shader.inputs['Emission Strength'],'default_value',glow*k,frame)
    surface('Shop light','ffcf8a',.4,glow=2.6)
    surface('Lamp glass','ffe3b0',.3,glow=4.)
    surface('Beacon','ff4a35',.4,glow=3.)
    for family,tones in {'Pine':('2f4a2c','3d5f33','4f7539','668a43','86a453','a3b866','bccb7f'),
                         'Plane':('3a5a2b','4b7231','62893a','7da046','9ab654','b4c768','cbd787'),
                         'Cypress':('1c3626','274830','345b38','476f40','5f8549','789a56','93ad67')}.items():
        for i,tone in enumerate(tones):
            foliage('%s leaf %d'%(family,i),tone,(tones[max(0,i-1)],(7.,7.,7.),.02))
    surface('Pine bark','8a5a42',.85,texture=('5c392b',(9.,9.,2.),.03))


    city_paving(material('Pavement'),.62,.62)
    city_paving(material('Granite setts'),.3,.16)


def masonry():
    """Coursed rubble wrapped around the drum, with the ghosts of old whitewash."""
    stone = surface('Tower stone','e6cd9f',.86,texture=('bd9a6b',(2.7,2.7,8.4),.02))
    stone['bake_density'] = 1.7
    tree = stone.node_tree
    add, link = tree.nodes.new, tree.links.new
    shader = tree.nodes['Principled BSDF']
    def math(op, a, b=None):
        n = add('ShaderNodeMath')
        n.operation = op
        for s,v in zip(n.inputs,(a,b)):
            if isinstance(v,(int,float)):
                s.default_value = v
            elif v is not None:
                link(v,s)
        return n.outputs[0]
    offset = add('ShaderNodeVectorMath')
    offset.operation = 'SUBTRACT'
    link(add('ShaderNodeNewGeometry').outputs['Position'],offset.inputs[0])
    offset.inputs[1].default_value = xyz(*tower,0.)
    def along(axis):
        n = add('ShaderNodeVectorMath')
        n.operation = 'DOT_PRODUCT'
        link(offset.outputs[0],n.inputs[0])
        n.inputs[1].default_value = axis
        return n.outputs['Value']
    # The seam of the unrolled wall lies at the back.
    turn = math('ARCTAN2',along(xyz(1.,0.,0.)),along(xyz(0.,-1.,0.)))
    height = along(xyz(0.,0.,1.))
    uv = add('ShaderNodeCombineXYZ')
    link(math('MULTIPLY',turn,2.95),uv.inputs[0])
    link(height,uv.inputs[1])
    wobble = add('ShaderNodeTexNoise')
    wobble.inputs['Scale'].default_value = 3.1
    link(uv.outputs[0],wobble.inputs['Vector'])
    bent = add('ShaderNodeVectorMath')
    bent.operation = 'MULTIPLY_ADD'
    link(wobble.outputs['Color'],bent.inputs[0])
    bent.inputs[1].default_value = (.17,.1,0.)
    link(uv.outputs[0],bent.inputs[2])
    brick = add('ShaderNodeTexBrick')
    link(bent.outputs[0],brick.inputs[0])
    for slot,value in (('Color1',color('f2dfba')),('Color2',color('c39b6c')),('Mortar',color('b89a72')),
                       ('Scale',1.),('Brick Width',.225),('Row Height',.092),('Mortar Size',.009),
                       ('Mortar Smooth',.7),('Bias',-.16)):
        brick.inputs[slot].default_value = value
    base = add('ShaderNodeMixRGB')
    base.inputs[0].default_value = .66
    link(shader.inputs['Base Color'].links[0].from_socket,base.inputs[1])
    link(brick.outputs['Color'],base.inputs[2])
    def patch(source, scale, low, high, tone, amount, blend='MIX'):
        stretch = add('ShaderNodeVectorMath')
        stretch.operation = 'MULTIPLY'
        stretch.inputs[1].default_value = scale
        link(uv.outputs[0],stretch.inputs[0])
        cloud = add('ShaderNodeTexNoise')
        cloud.inputs['Scale'].default_value = 1.
        cloud.inputs['Detail'].default_value = 4.
        link(stretch.outputs[0],cloud.inputs['Vector'])
        fade = add('ShaderNodeMapRange')
        fade.inputs['From Min'].default_value, fade.inputs['From Max'].default_value = low, high
        fade.inputs['To Max'].default_value = amount
        link(cloud.outputs['Fac'],fade.inputs[0])
        mix = add('ShaderNodeMixRGB')
        mix.blend_type = blend
        link(fade.outputs[0],mix.inputs[0])
        link(source,mix.inputs[1])
        mix.inputs[2].default_value = color(tone)
        return mix.outputs[0]
    face = patch(base.outputs[0],(.8,.55,1.),.54,.68,'fbecd0',.5)
    face = patch(face,(2.6,.32,1.),.55,.74,'9c7c5c',.5,'MULTIPLY')
    link(face,shader.inputs['Base Color'])


# --- The White Tower ---------------------------------------------------------------------

def around(r, a, z=0.):
    """A point on a circle about the tower. Angle zero faces the viewer, positive turns right."""
    return r*sin(a), -r*cos(a), z


def turned(name, rows, mat, n=96, smooth=True):
    """A smooth surface of revolution about the tower axis from (radius, height) rows."""
    def ring(i, j):
        r,z = rows[j]
        x,d,_ = around(r,2.*pi*i/n)
        return xyz(tower[0]+x,tower[1]+d,z)
    vs = [ring(i,j) for j in range(len(rows)) for i in range(n)]
    fs = [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rows)-1) for i in range(n)]
    return mesh(name,vs,fs,mat,smooth)


def disc(f, r0, r1, z, mat, n=48, a0=0., a1=2.*pi):
    for i in range(n):
        a,b = a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n
        if r0:
            f.face([around(r1,a,z),around(r1,b,z),around(r0,b,z),around(r0,a,z)],mat)
        else:
            f.face([around(r1,a,z),around(r1,b,z),(0.,0.,z)],mat)


def curved(f, r0, r1, a0, a1, z0, z1, mat, n=1):
    """A block of ring masonry between two radii, angles and heights."""
    for i in range(n):
        a,b = a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n
        vs = [around(r,t,z) for z in (z0,z1) for t in (a,b) for r in (r1,r0)]
        fs = [(0,2,6,4),(1,5,7,3),(4,6,7,5),(0,1,3,2)]
        if i==0:
            fs.append((0,4,5,1))
        if i==n-1:
            fs.append((2,3,7,6))
        f.shape(vs,fs,mat)


def panel(f, x, d, z, w, h, mat):
    f.face([(x-w/2.,d,z-h/2.),(x+w/2.,d,z-h/2.),(x+w/2.,d,z+h/2.),(x-w/2.,d,z+h/2.)],mat)


def slab(f, x, d, z, w, length, mat):
    f.face([(x-w/2.,d-length/2.,z),(x+w/2.,d-length/2.,z),(x+w/2.,d+length/2.,z),(x-w/2.,d+length/2.,z)],mat)


def arched(w, h, n=8, r=None):
    """Outline of an opening with a round head, anticlockwise from the lower left."""
    r = w/2. if r is None else r
    return [(-w/2.,0.),(w/2.,0.)]+[(w/2.*cos(pi*i/n),h-r+r*sin(pi*i/n)) for i in range(n+1)]


def drum(z):
    """The walls lean in a little on their way up."""
    return 3.06-.13*max(0.,min(6.3,z-.3))/6.3


def shot(f, a, z, w, h, arch=False):
    """A deep window in the drum with a dressed surround."""
    x,d,_ = around(drum(z+h/2.)-.006,a)
    g = f.child(x,d,z,a*180./pi)
    if arch:
        outer, inner = arched(w+.17,h+.1), arched(w,h)
        g.prism([(x,z-.03) for x,z in outer],-.03,.06,'Dressed stone')
        g.face([(x,-.034,z) for x,z in inner],'Loophole')
    else:
        g.box(0.,.0,h/2.,w+.11,.05,h+.1,'Dressed stone')
        panel(g,0.,-.029,h/2.,w,h,'Loophole')
    return g


def white_tower():
    f = Frame('Λευκός Πύργος',*tower)
    turned('Λευκός Πύργος • drum',[(3.06,-.05)]+[(drum(.3+.525*i),.3+.525*i) for i in range(13)],'Tower stone')
    turned('Λευκός Πύργος • plinth',[(3.17,-.05),(3.17,.24),(3.05,.31)],'Tower stone',smooth=False)
    turned('Λευκός Πύργος • cordon',[(2.92,6.52),(3.03,6.58),(3.05,6.64),(3.01,6.7),(2.96,6.72)],'Limestone')
    turned('Λευκός Πύργος • breastwork',[(2.96,6.7),(2.965,7.34)],'Tower stone')
    turned('Λευκός Πύργος • inner wall',[(2.64,7.34),(2.64,6.75)],'Tower stone')
    disc(f,1.4,2.66,6.76,'Cement tile')
    turned('Λευκός Πύργος • turret',[(1.52,6.72),(1.5,8.42)],'Tower stone',64)
    turned('Λευκός Πύργος • turret cordon',[(1.5,8.33),(1.57,8.38),(1.57,8.45),(1.51,8.48)],'Limestone',64)
    disc(f,0.,1.42,8.47,'Cement tile',32)
    n = 28
    for i in range(n):
        a = 2.*pi*(i+.5)/n
        half = pi/n
        curved(f,2.64,2.965,a-half,a+half,7.32,7.4,'Limestone')
        curved(f,2.65,2.962,a-half*.62,a+half*.62,7.4,7.83,'Tower stone')
        curved(f,2.62,2.99,a-half*.66,a+half*.66,7.83,7.89,'Limestone')
    n = 16
    for i in range(n):
        a = 2.*pi*(i+.5)/n
        half = pi/n
        curved(f,1.24,1.505,a-half,a+half,8.46,8.62,'Tower stone')
        curved(f,1.24,1.505,a-half*.6,a+half*.6,8.62,9.,'Tower stone')
        curved(f,1.22,1.53,a-half*.65,a+half*.65,9.,9.05,'Limestone')
    # The ramp winds up inside the outer wall and looks out through narrow slots.
    windows = [(a,z) for z,row in ((1.5,(-1.04,.66)),(2.62,(-.46,1.12)),(3.72,(-1.2,.2)),
                                   (4.8,(-.66,.86)),(5.72,(-1.42,.46,1.44))) for a in row]
    for a,z in windows:
        shot(f,a,z,.22,.4,True)
    for i in range(34):
        a = (-2.7+i*.437+pi)%(2.*pi)-pi
        z = .95+i*.152
        if abs(a)<1.56 and all(hypot(3.*(a-b),z-c-.1)>.62 for b,c in windows+[(-.08,.7),(-.08,1.5),(.02,5.6)]):
            shot(f,a,z,.12,.25)
    for i in range(9):
        a = -1.4+i*.35
        shot(f,a,6.94,.11,.2)
    for a in (-1.16,.02,1.2):
        x,d,_ = around(2.95,a)
        g = f.child(x,d,5.62,a*180./pi)
        for s in (-1,0,1):
            g.prism([(s*.21-.05,-.24),(s*.21+.05,-.24),(s*.21+.05,.02),(s*.21-.05,.02)],-.2,.3,'Limestone')
            g.prism([(s*.21-.05,-.1),(s*.21+.05,-.1),(s*.21+.05,.02),(s*.21-.05,.02)],-.3,.2,'Limestone')
        g.box(0.,-.13,.34,.62,.36,.68,'Tower stone')
        g.box(0.,-.13,.71,.68,.42,.07,'Limestone')
        panel(g,0.,-.315,.36,.1,.24,'Loophole')
    for a in (-.9,-.1,.8):
        x,d,_ = around(1.505,a)
        g = f.child(x,d,7.3,a*180./pi)
        g.prism([(x,z-.03) for x,z in arched(.4,.72)],-.03,.05,'Limestone')
        g.face([(x,-.034,z) for x,z in arched(.26,.62)],'Loophole' if a+.1 else 'Oak door')
    # The gate, a marble frame under a relieving arch and three broad steps.
    x,d,_ = around(3.04,-.08)
    g = f.child(x,d,0.,-.08*180./pi)
    g.prism([(x,z) for x,z in arched(1.14,1.62,10)],-.12,.2,'Limestone')
    g.prism([(x,z) for x,z in arched(.86,1.42,10)],-.14,.04,'Tower stone')
    g.prism([(x,z) for x,z in arched(.66,1.12,10)],-.16,.04,'Limestone')
    g.face([(x,-.165,z) for x,z in arched(.52,1.02,10)],'Oak door')
    g.box(0.,-.17,.5,.022,.02,.98,'Iron')
    for i in range(3):
        g.box(0.,-.22-.14*(2-i),.05+i*.055,1.3-.14*i,.3,.055+.055*i,'Limestone')
    g.box(0.,-.02,1.96,.5,.06,.24,'White paint')
    # Flag of Greece on the turret.
    f.tube((0.,0.,8.45),(0.,0.,11.24),.042,'White paint',.024,n=8)
    f.lump(0.,0.,11.27,.06,.06,.06,'Honey brass',n=6)


def galanolefki():
    """Nine stripes and a cross in the canton, streaming away from the pole."""
    w, h, cols, rows = 1.62, 1.08, 27, 18
    def silk(i, j):
        u,v = i/cols,j/rows
        wave = .11*sin(7.4*u+.8*v)*u+.03*sin(15.*u-1.3*v)*u
        return xyz(tower[0]+w*u*(.97-.02*v),tower[1]+wave,10.12+h*v-.12*u*u+.05*sin(5.9*u)*u)
    cloth = grid_mesh('Γαλανόλευκη',cols,rows,silk,['Greek blue','Greek white'])
    for k,p in enumerate(cloth.data.polygons):
        i,j = divmod(k,rows)
        stripe = (rows-1-j)//2
        white = stripe%2
        if i<10 and stripe<5:
            white = i in (4,5) or stripe==2
        p.material_index = int(white)
    cloth['breeze'] = 1.


# --- Olympus and the gulf ----------------------------------------------------------------

def olympus():
    bd.air(evening='a79dc4',day='a3c3e6')
    v0 = 1.12
    foot = .5-v0/48.28
    def profile(*crest):
        return [(u,(v-v0)*.955) for u,v in crest]
    bd.mountains('Βέρμιο',profile((-40,1.2),(4,2.2),(8,3.),(11,4.),(14.5,4.6),(17,4.3),(20.5,4.9),(24,4.5),(40,3.)),
                 175.,foot,haze=.7,sky=.3,rugged=.5,seed=5,snow=3.1,detail=.62)
    bd.mountains('Όσσα',profile((-40,1.6),(-24,2.3),(-20.5,2.7),(-18,3.5),(-16.6,4.5),(-15.6,5.),(-14.8,4.6),
                                (-13.2,3.5),(-11.4,2.7),(-8.5,2.2),(-4,1.6),(40,1.2)),
                 165.,foot,haze=.58,sky=.2,rugged=.62,seed=11,snow=3.2,detail=.7)
    bd.mountains('Όλυμπος',profile((-40,1.),(-14,1.5),(-11.6,2.3),(-9.8,2.9),(-7.6,3.5),(-5.6,4.2),(-3.6,5.),
                                   (-2.,5.7),(-.6,6.2),(.8,6.4),(1.7,6.8),(2.4,6.75),(3.2,7.25),(3.8,7.2),(4.3,7.6),
                                   (4.65,7.28),(5.,7.45),(5.6,6.9),(6.3,6.75),(7.,7.05),(7.6,6.8),(8.8,6.1),
                                   (10.2,5.3),(11.8,4.5),(13.6,3.8),(16.,3.2),(19,2.9),(22,2.4),(40,1.4)),
                 140.,foot,haze=.36,sky=.06,rugged=.66,seed=3,snow=3.3,spread=14.,treeline=.4,mist=.26,
                 rock=('9a93a0','68607a'),cover=('4d6356','6c7b5c'),detail=.92)
    # The foothills and the beaches of Pieria under the mountain.
    bd.hills('Πιερία',profile((-40,1.5),(-22,1.75),(-16,1.6),(-11,1.75),(-7,2.),(-3,2.2),(1,2.),(5,2.4),(9,2.7),
                              (13,2.9),(18,2.6),(24,2.3),(40,1.9)),
             96.,foot+.002,haze=.36,seed=8,lights=150,canopy=.03,detail=.62)
    # Forest above the upper town, on the landward side.
    bd.hills('Σέιχ Σου',profile((-40,.2),(9.,.3),(12.,1.8),(15.,3.1),(18.,4.2),(21.,4.9),(24.,5.5),(27.,5.7),(40.,5.)),
             78.,foot+.002,haze=.24,seed=21,canopy=.1,detail=.6)


def gulf():
    """Deep blue water with a path of low sun on the open side of the tower."""
    water = material('Fjord')
    tree = water.node_tree
    add, link = tree.nodes.new, tree.links.new
    shader = tree.nodes['Principled BSDF']
    a,b = tree.nodes['Color Ramp'].color_ramp.elements
    a.color,b.color = color('0f4a68'),color('2b86a2')
    shader.inputs['Roughness'].default_value = .12
    shader.inputs['Metallic'].default_value = .24
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    def math(op, *values):
        n = add('ShaderNodeMath')
        n.operation = op
        for s,v in zip(n.inputs,values):
            if isinstance(v,(int,float)):
                s.default_value = v
            else:
                link(v,s)
        return n.outputs[0]
    def along(axis):
        n = add('ShaderNodeVectorMath')
        n.operation = 'DOT_PRODUCT'
        link(position,n.inputs[0])
        n.inputs[1].default_value = axis
        return n.outputs['Value']
    position = add('ShaderNodeNewGeometry').outputs['Position']
    x, d = along(xyz(1.,0.,0.)), along(away)
    scale = math('DIVIDE',math('MULTIPLY_ADD',d,cos(angle),distance),focus)
    # The path stands under the sun and narrows towards the horizon.
    sun_at = add('ShaderNodeValue').outputs[0]
    for frame,phase in moments:
        key(sun_at,'default_value',sunrise if phase=='dawn' else sunset,frame)
    centre = math('ABSOLUTE',math('SUBTRACT',math('DIVIDE',x,scale),sun_at))
    width = math('MULTIPLY_ADD',d,-.034,1.72)
    core = math('SUBTRACT',1.,math('DIVIDE',centre,width))
    uv = add('ShaderNodeCombineXYZ')
    link(math('MULTIPLY',x,1.5),uv.inputs[0])
    link(math('MULTIPLY',d,4.6),uv.inputs[1])
    ripple = add('ShaderNodeTexNoise')
    ripple.inputs['Scale'].default_value = 1.
    ripple.inputs['Detail'].default_value = 3.
    link(uv.outputs[0],ripple.inputs['Vector'])
    glint = add('ShaderNodeMapRange')
    glint.interpolation_type = 'SMOOTHSTEP'
    link(math('MULTIPLY_ADD',core,.34,ripple.outputs['Fac']),glint.inputs[0])
    glint.inputs['From Min'].default_value, glint.inputs['From Max'].default_value = .66, .8
    path = add('ShaderNodeEmission')
    blend = add('ShaderNodeMixShader')
    strength = math('MULTIPLY',glint.outputs[0],1.)
    for frame,phase in moments:
        tone,k = dict(night=('9fb4e8',.0),dawn=('ffd0b0',.0),day=('ffffff',.0),
                      evening=('ffd9a0',.86),dusk=('ff9c78',.5))[phase]
        key(path.inputs[0],'default_value',color(tone,1.25),frame)
        key(strength.node.inputs[1],'default_value',k,frame)
    out = tree.nodes['Material Output'].inputs['Surface']
    link(strength,blend.inputs[0])
    link(out.links[0].from_socket,blend.inputs[1])
    link(path.outputs[0],blend.inputs[2])
    link(blend.outputs[0],out)

    def swell(i, j):
        d = 31.5-(280-j)*.285
        x = (i-150)*.323
        roll = .7*sin(.86*x+.46*d)+.3*sin(.52*x-.95*d)
        z = .014*sin(1.03*x+2.25*d+roll)+.01*cos(.72*x-4.3*d+.8*roll)+.006*sin(2.*x+7.2*d+1.8*roll)
        return xyz(x,d,sea+z*(1.-.018*max(0.,d)))
    grid_mesh('Θερμαϊκός',300,280,swell,'Fjord')


# --- Polykatoikies -----------------------------------------------------------------------

walls = ('Wall ivory','Wall ivory','Wall white','Wall white','Wall cream','Wall cream','Wall sand',
         'Wall apricot','Wall rose','Wall dove')
cloths = ('Cloth green','Cloth blue','Cloth orange','Cloth straw','Cloth russet','Cloth white','Cloth wine','Cloth teal')
storey, shopfront = .74, .92


def pane(rng, lit=.42):
    return 'Flat window %d'%(rng.choice((0,0,1,1,2,3)) if rng.random()<lit else rng.choice((4,5,6)))


def bush(f, x, d, z, r, rng):
    tone = rng.randint(0,4)
    f.lump(x,d,z,r,.9*r,1.05*r,'Plane leaf %d'%tone,rng,n=6,bands=3)
    f.lump(x+.4*r,d,z+.55*r,.62*r,.6*r,.6*r,'Plane leaf %d'%min(6,tone+1),rng,n=5,bands=3)


def washing(f, x, d, w, rng):
    """Sheets and shirts on the roof, drying in the sea breeze."""
    for s in (-1,1):
        f.tube((x+s*w/2.,d,0.),(x+s*w/2.,d,.6),.014,'Steel',n=4)
    f.tube((x-w/2.,d,.57),(x+w/2.,d,.57),.006,'Steel',n=3)
    at = x-w/2.+.05
    while at<x+w/2.-.12:
        a,h = rng.uniform(.12,.3),rng.uniform(.18,.4)
        f.face([(at,d-.03,.56-h),(at+a,d+.02,.56-h),(at+a,d,.57),(at,d,.57)],
               rng.choice(('Cloth white','Cloth white','Cloth straw','Cloth blue','Wall rose','Cloth russet')))
        at += a+.04


def sunblind(f, x, z, w, cloth, rng, out=.44, drop=.24):
    """A canvas awning with stripes, wound out over a balcony or a shop."""
    n = max(3,round(w/.2)) if cloth not in ('Cloth white','Cloth straw') and rng.random()<.62 else 1
    for i in range(n):
        a,b = x-w/2.+w*i/n,x-w/2.+w*(i+1)/n
        mat = cloth if i%2==0 else 'Cloth white'
        f.face([(a,-out,z-drop),(b,-out,z-drop),(b,-.01,z),(a,-.01,z)],mat)
        f.face([(a,-out,z-drop-.065),(b,-out,z-drop-.065),(b,-out,z-drop),(a,-out,z-drop)],mat)


def front(f, w, floors, rng, detail, trim, parapet, cloth):
    """Storeys of continuous balconies with doors, blinds and plants behind the parapet."""
    bays = max(2,round(w/.92))
    step = w/bays
    for i in range(floors):
        z = shopfront+i*storey
        for j in range(bays):
            x = (j-(bays-1)/2.)*step
            wide = step*(.74 if (i*3+j)%4 else .5)
            if detail:
                panel(f,x,-.008,z+.31,wide+.07,.58,'White paint')
            panel(f,x,-.014,z+.31,wide,.52,pane(rng))
            if detail>1:
                panel(f,x,-.018,z+.31,.03,.52,'White paint')
                if rng.random()<.3:
                    panel(f,x,-.02,z+.47,wide,.2,'Cement tile')
        f.box(0.,-.22,z-.03,w*.98,.44,.06,trim)
        if detail:
            f.box(0.,-.425,z+.14,w*.98,.03,.28,parapet)
            for s in (-1,1):
                f.box(s*(w*.49-.015),-.22,z+.14,.03,.4,.28,parapet)
        else:
            panel(f,0.,-.442,z+.12,w*.98,.25,parapet)
        if detail and bays>2:
            for j in range(1,bays):
                if (j+bays)%2==0:
                    f.box((j-bays/2.)*step,-.2,z+.35,.035,.36,.7,trim)
        for j in range(bays):
            if rng.random()<(.3 if detail else .17):
                sunblind(f,(j-(bays-1)/2.)*step,z+storey-.07,step*.94,
                         cloth if rng.random()<.76 else rng.choice(cloths),rng)
        if detail>1:
            for j in range(rng.randint(1,3)):
                x = rng.uniform(-.44,.44)*w
                f.lump(x,-.37,z+.31,rng.uniform(.09,.2),.07,rng.uniform(.07,.13),
                       'Plane leaf %d'%rng.randint(0,4),rng,n=5,bands=2)
    if detail:
        for j in range(bays):
            x = (j-(bays-1)/2.)*step
            panel(f,x,-.012,.4,step*.84,.68,'Shop light' if rng.random()<.5 else 'Dark glass')
            f.box((j-bays/2.)*step,-.03,.45,.09,.08,.9,trim)
        for j in range(bays):
            if rng.random()<.5:
                sunblind(f,(j-(bays-1)/2.)*step,.86,step*.92,rng.choice(cloths),rng,.5,.22)
    else:
        panel(f,0.,-.012,.42,w*.94,.6,'Shop light' if rng.random()<.6 else 'Dark glass')


def plain(f, w, floors, rng, detail):
    """A party wall with a few kitchen windows."""
    for i in range(floors):
        for x in ((-.27,.27) if w>2.6 else (0.,)):
            if rng.random()<.7:
                panel(f,x*w,-.01,shopfront+(i+.46)*storey,.34,.38,pane(rng))


def heater(f, x, d, z, rng):
    """Solar water heater. Every roof in the city has a few, all facing the open gulf."""
    own = atan2(f.x.dot(away),f.x.dot(xyz(1.,0.,0.)))*180./pi
    f, w = f.child(x,d,z,rng.uniform(268.,284.)-own), rng.uniform(.34,.5)
    f.face([(-w/2.,-.34,.07),(w/2.,-.34,.07),(w/2.,.16,.44),(-w/2.,.16,.44)],'Collector')
    f.face([(-w/2.,-.34,.05),(-w/2.,.16,.42),(w/2.,.16,.42),(w/2.,-.34,.05)],'Tank')
    for s in (-1,1):
        f.beam((s*w*.42,.16,0.),(s*w*.42,.16,.42),.025,.025,'Steel')
    f.tube((-w*.56,.2,.47),(w*.56,.2,.47),.095,'Tank',n=8)


def rooftop(f, w, l, rng, detail, trim):
    """Set-back flat with its terrace, stair head, heaters and aerials."""
    floor = rng.choice(('Terracotta terrace','Cement tile','Cement tile','Grey felt','Terracotta terrace'))
    slab(f,0.,l/2.,.008,w*.985,l*.985,floor)
    if not detail:
        for x,d,a,b in ((0.,.03,w,.06),(0.,l-.03,w,.06),(w/2.-.03,l/2.,.06,l),(.03-w/2.,l/2.,.06,l)):
            f.box(x,d,.09,a,b,.18,trim)
        f.box(rng.uniform(-.25,.25)*w,l*rng.uniform(.5,.68),.24,w*rng.uniform(.3,.5),l*.3,.48,trim)
        for i in range(rng.randint(1,3)):
            heater(f,rng.uniform(-.36,.36)*w,rng.uniform(.18,.4)*l,.01,rng)
        return
    for x,d,a,b in ((0.,.035,w,.07),(0.,l-.035,w,.07),(w/2.-.035,l/2.,.07,l-.14),(.035-w/2.,l/2.,.07,l-.14)):
        f.box(x,d,.13,a,b,.26,trim)
    top = 0.
    if rng.random()<.72:
        # The retiré, a recessed top floor behind a planted terrace.
        a,b = w*rng.uniform(.66,.84),l*rng.uniform(.44,.56)
        shift = rng.choice((-1,1))*(w-a)*.38
        g = f.child(shift,l*.36)
        g.box(0.,b/2.,.33,a,b,.66,rng.choice(walls))
        g.box(0.,b/2.-.04,.69,a+.2,b+.24,.06,trim)
        n = max(2,round(a/.8))
        for j in range(n):
            x = (j-(n-1)/2.)*a/n
            panel(g,x,-.01,.31,a/n*.82,.5,pane(rng,.5))
        if rng.random()<.6:
            sunblind(g,0.,.64,a*.9,rng.choice(cloths),rng,.62,.24)
        elif rng.random()<.7:
            for x in (-.46,0.,.46):
                g.tube((x*a,-.7,0.),(x*a,-.7,.58),.022,'White paint',n=4)
            for j in range(7):
                g.box((j/6.-.5)*a*.96,-.36,.6,.035,.78,.035,'White paint')
        top = .72
        roof = g.child(0.,0.,top)
        slab(roof,0.,b/2.-.04,.004,a+.18,b+.22,rng.choice(('Grey felt','Grey felt','Cement tile','Terracotta terrace')))
        spots = [(rng.uniform(-.4,.4)*a,rng.uniform(.2,.8)*b) for _ in range(3)]
        for x,d in spots[:rng.randint(1,3)]:
            heater(roof,x,d,.01,rng)
        head = roof
        head.box(-.3*a,b*.72,.24,.6,.62,.5,trim)
    else:
        f.box(-.2*w,l*.66,.32,.9,.8,.64,trim)
        f.box(-.2*w,l*.66,.66,1.04,.94,.05,'Grey felt')
        panel(f,-.2*w,l*.66-.41,.29,.34,.52,'Oak door')
        n = rng.randint(3,6)
        for i in range(n):
            heater(f,(i/(n-1.)-.5)*w*.74,l*(.27+.1*(i%2)),.01,rng)
    # Pots, chairs and washing on the terrace.
    for i in range(rng.randint(4,9)):
        x = rng.uniform(-.44,.44)*w
        d = .22 if i%2 else l-.24
        f.box(x,d,.13,.16,.16,.22,'Terracotta terrace')
        bush(f,x,d,.35,rng.uniform(.12,.2),rng)
    if rng.random()<.55:
        washing(f,rng.uniform(-.2,.2)*w,l*rng.uniform(.82,.93),w*rng.uniform(.28,.42),rng)
    for i in range(rng.randint(1,3)):
        x,d,h = rng.uniform(-.42,.42)*w,rng.uniform(.55,.9)*l,rng.uniform(.8,1.3)
        f.tube((x,d,.1),(x,d,h),.014,'Steel',n=4)
        for j in range(3):
            f.beam((x-.15+.03*j,d,h-.07*j),(x+.15-.03*j,d,h-.07*j),.012,.012,'Steel')


def polykatoikia(f, w, l, floors, rng, detail=1):
    """A post-war block of flats. Faces that nobody can see stay plain."""
    tone = rng.choice(walls)
    trim = rng.choice(('White paint','White paint','White paint','Wall cream','Bare concrete'))
    parapet = trim if rng.random()<.62 else rng.choice(walls)
    cloth = rng.choice(cloths)
    h = shopfront+floors*storey
    f.box(0.,l/2.,h/2.-.15,w,l,h+.3,tone)
    for turn,x,d,width in ((0.,0.,0.,w),(90.,w/2.,l/2.,l),(180.,0.,l,w),(270.,-w/2.,l/2.,l)):
        side = f.child(x,d,0.,turn)
        facing = side.d.normalized().dot(away)
        if facing>.3:
            front(side,width,floors,rng,detail,trim,parapet,cloth)
        elif facing>-.2:
            plain(side,width,floors,rng,detail)
    rooftop(f.child(0.,0.,h),w,l,rng,detail,trim)


# --- Ground ------------------------------------------------------------------------------

def ribbon(name, route, s0, s1, left, right, z, mat, step=.8):
    """A strip of paving between two offsets of a route."""
    f = Frame(name)
    n = max(1,round((s1-s0)/step))
    edge = [[(*route.at(s0+(s1-s0)*i/n,side(s0+(s1-s0)*i/n) if callable(side) else side),z)
             for i in range(n+1)] for side in (left,right)]
    for i in range(n):
        f.face([edge[0][i],edge[1][i],edge[1][i+1],edge[0][i+1]],mat)


def soft(points, rounds=2):
    """Round the corners of a bed or a lawn."""
    for _ in range(rounds):
        points = [tuple(.75*a+.25*b if k==0 else .25*a+.75*b for a,b in zip(p,q))
                  for p,q in zip(points,points[1:]+points[:1]) for k in (0,1)]
    return points


def ground():
    """Quay wall, the wide paved seafront, the avenue and the city floor."""
    n = int(quay.length*1.5)
    rim = [quay.at(quay.length*i/n) for i in range(n+1)]
    outline = rim+[(1.6,26.55),(-2.2,26.1),(-2.4,27.4),(1.8,28.7),(6.,31.),(46.,33.),(46.,-90.),(-46.,-90.)]
    Frame('Road bed').face([(x,d,0.) for x,d in outline],'Pavement')
    wall = Frame('Προκυμαία')
    for a,b in zip(outline[:n+5],outline[1:]):
        wall.face([(*a,sea-1.),(*a,0.),(*b,0.),(*b,sea-1.)],'Quay stone')
    ribbon('Quay coping',quay,0.,quay.length,0.,.34,.022,'Quay stone')
    ribbon('Quay coping',quay,0.,quay.station(-7.),.62,1.42,.03,'Boardwalk')
    ribbon('Quay coping',quay,0.,quay.station(-8.),2.5,2.9,.026,'Cycle path')
    for half,z,mat in ((1.62,.018,'Granite setts'),(1.48,.034,'Asphalt')):
        ribbon('Road bed',road,0.,road.length,lambda s:-half*far(road.at(s)[1]),
               lambda s:half*far(road.at(s)[1]),z,mat)
    ribbon('Road bed',alexandrou,0.,alexandrou.length,-1.5,1.5,.03,'Asphalt')
    street = Frame('Road bed')
    street.face([(11.1,-90.,.03),(13.4,-90.,.03),(17.,-8.,.03),(15.,-8.,.03)],'Asphalt')
    street.face([(-9.4,-90.,.026),(-7.4,-90.,.026),(-6.9,-42.6,.026),(-8.9,-43.4,.026)],'Asphalt')
    marks = Frame('Marble tiles • lane markings')
    s = 2.
    while s<road.length-2.:
        k = far(road.at(s)[1])
        for off in (-.5,.46):
            marks.face([(*road.at(s,off*k),.046),(*road.at(s,(off+.045)*k),.046),
                        (*road.at(s+.62*k,(off+.045)*k),.046),(*road.at(s+.62*k,off*k),.046)],'Road paint')
        s += 1.5*k
    for d in (-31.,-11.2,3.4,19.):
        s = road.station(d)
        k = far(d)
        for i in range(8):
            off = (-1.28+i*.36)*k
            marks.face([(*road.at(s,off),.047),(*road.at(s,off+.2*k),.047),
                        (*road.at(s+.8*k,off+.2*k),.047),(*road.at(s+.8*k,off),.047)],'Road paint')


# --- Planting ----------------------------------------------------------------------------

def pine(f, h, r, rng, detail=True):
    """Aleppo and umbrella pines with leaning trunks and layered crowns."""
    crown = f.child(name='Crown clusters • pines')
    first = len(crown.parts.faces)
    lean = rng.uniform(-.14,.14)*h
    branch = (lean*.6,.03,.55*h)
    f.tube((0.,0.,-.02),branch,h*.031,'Pine bark',h*.02,n=6)
    center = (lean,.05,h-.3*r)
    crown.tube(branch,center,h*.02,'Pine bark',.009*h,n=5)
    start, shade, n = rng.uniform(0.,6.), rng.choice((0,0,1,1,2)), 6 if detail else 4
    for i in range(n+1):
        a = start+i*2.*pi/n
        spread = r*rng.uniform(.48,.74) if i<n else 0.
        x,d,z = center[0]+spread*cos(a),center[1]+spread*sin(a),center[2]-spread*rng.uniform(.1,.55)
        size = r*rng.uniform(.38,.62)
        if i<n:
            crown.tube(branch,(x,d,z),.013*h,'Pine bark',.004*h,n=4)
        tone = shade+rng.choice((0,1,1,2))
        crown.lump(x,d,z,size,.9*size,.52*size,'Pine leaf %d'%tone,rng,n=7)
        crown.lump(x+size*.2,d,z+.3*size,size*.76,.68*size,.44*size,'Pine leaf %d'%(tone+1),rng,n=6)
        for j in range(7 if detail else 3):
            q = j*2.39+a
            p = x+.78*size*cos(q),d+.76*size*sin(q),z+.2*size
            for k in (-1,1):
                leaf(crown,p,.17,.07,q+.7*k,rng.uniform(-.12,.1),'Pine leaf %d'%(tone+1+(k==1)))
    crown.finish_crown(first)


def shade_tree(f, h, r, rng, detail=True):
    """Clipped limes and planes of the streets."""
    crown = f.child(name='Crown clusters • street trees')
    first = len(crown.parts.faces)
    f.tube((0.,0.,-.02),(.02*h,0.,.5*h),.03*h,'Pine bark',.02*h,n=6)
    tone = rng.choice((1,1,2,2,3))
    n = 5 if detail else 3
    for i in range(n+1):
        a = i*2.*pi/n+rng.uniform(-.3,.3)
        out = .52*r if i<n else 0.
        x,d,z = out*cos(a),out*sin(a),h-r*(.95 if i<n else .5)+rng.uniform(-.08,.08)*h
        size = r*rng.uniform(.52,.68)
        crown.spray(x,d,z,size,size,size*.86,'Plane leaf %d'%tone,rng,n=6)
    crown.finish_crown(first)


def cypress(f, h, rng):
    crown = f.child(name='Crown clusters • cypresses')
    first = len(crown.parts.faces)
    f.tube((0.,0.,-.02),(0.,0.,h*.4),h*.022,'Pine bark',h*.015,n=5)
    r = h*rng.uniform(.085,.12)
    for i in range(6):
        size = r*(1.-.13*i)
        crown.lump(.03*sin(i*1.9),0.,h*(.2+i*.14),size,size,.17*h,'Cypress leaf %d'%(rng.randint(0,2)+i//2),rng,n=6)
    crown.finish_crown(first)


def palm(f, h, rng):
    """Date palms of the seafront, a stout trunk under a full crown."""
    tilt = rng.uniform(-.08,.08)
    f.tube((0.,0.,-.02),(tilt,.03,h),.085,'Pine bark',.06,8)
    crown = f.child(tilt,.03,h,name='Crown clusters • palms')
    first = len(crown.parts.faces)
    crown.lump(0.,0.,-.02,.13,.13,.17,'Pine leaf 4',rng)
    for i in range(26):
        a, lift = i*2.39996, 1.-i/26.
        length = rng.uniform(.68,.82)*(1.-.25*lift)
        tone = 'Pine leaf %d'%(1+round(2.4*lift)+rng.randint(0,1))
        def point(t):
            return (length*t*cos(a)*(1.-.12*t*lift),length*t*sin(a)*(1.-.12*t*lift),
                    length*((.35+1.05*lift)*t-(.95+.3*lift)*t*t))
        for j in range(1,10):
            p, w = point(j/9.), .3*sin(pi*(.16+.8*j/9.))
            for s in (-1,1):
                leaf(crown,p,length*w,.052,a+s*(1.12-.06*j),-.03-.03*j/9.,tone)
        crown.tube(point(0.),point(.5),.012,tone,.007,3)
    crown.finish_crown(first)


def hedge(points, z, rng, h=.2, w=.17, closed=True):
    f = Frame('Clipped hedges • garden')
    for (x,d),(u,v) in zip(points,points[1:]+points[:1] if closed else points[1:]):
        length = hypot(u-x,v-d)
        g = f.child((x+u)/2.,(d+v)/2.,z,atan2(v-d,u-x)*180./pi)
        g.box(0.,0.,h/2.,length+w*.6,w,h*rng.uniform(.94,1.06),'Plane leaf %d'%rng.randint(0,1))


def flowers(points, z, rng, count):
    """Roses and lantana in small drifts."""
    f = Frame('Terrace flowers • beds')
    for x,d in points:
        tone = rng.choice(('Rose bloom','Rose bloom','Lantana','White bloom','Violet bloom'))
        for _ in range(count):
            u,v = x+rng.gauss(0.,.16),d+rng.gauss(0.,.13)
            f.lump(u,v,z+.07,.07,.07,.07,tone if rng.random()<.6 else 'Plane leaf %d'%rng.randint(1,4),rng,n=5,bands=2)


def park():
    """Pine gardens in front of the tower, with the axis to its gate left open."""
    rng = Random(1912)
    f = Frame('Garden of the tower',*tower)
    paving = Frame('Gravel',*tower)
    disc(paving,3.1,3.72,.03,'Garden gravel',64)
    disc(paving,4.75,5.6,.026,'Garden gravel',64)
    lawn = Frame('Continuous park',*tower)
    for a0,a1 in ((.34,2.5),(2.75,2.*pi-.5)):
        disc(lawn,3.72,4.7,.05,'Lawn',44,a0,a1)
        rim = [around(4.72,a0+(a1-a0)*i/40.) for i in range(41)]
        hedge([(tower[0]+x,tower[1]+d) for x,d,_ in rim],.02,rng,.22,.16,False)
        for i in range(15):
            x,d,_ = around(4.2,a0+(a1-a0)*(i+.5)/15.)
            flowers([(tower[0]+x,tower[1]+d)],.05,rng,6)
    turf = Frame('Continuous park')
    beds = (((-.5,-22.),(.1,-22.),(1.,-12.),(1.9,-6.6),(.6,-6.2),(-.5,-8.4)),
            ((-3.4,-8.6),(-5.,-8.),(-7.3,-12.2),(-8.7,-15.4),(-3.4,-15.4)),
            ((-3.4,-17.2),(-6.8,-17.2),(-7.6,-19.6),(-10.4,-20.8),(-13.6,-20.4),(-17.6,-25.2),(-11.8,-25.4),(-3.4,-25.4)),
            ((-.6,-36.),(-.6,-24.),(-1.3,-24.),(-2.,-36.)),
            ((-12.8,-27.),(-18.8,-26.6),(-25.6,-32.),(-23.6,-37.4),(-12.8,-33.4)),
            ((-27.4,-33.4),(-35.4,-38.),(-32.4,-45.),(-25.2,-39.6)))
    for bed in beds:
        shape = soft(list(bed))
        turf.face([(x,d,.05) for x,d in reversed(shape)],'Lawn')
        hedge(shape,.02,rng)
        cx,cd = sum(x for x,_ in shape)/len(shape),sum(d for _,d in shape)/len(shape)
        flowers([(cx+(x-cx)*.84,cd+(d-cd)*.84) for x,d in shape[::3]],.05,rng,7)
    trees = Frame('Πεύκα')
    for x,d,h,r in ((1.5,-7.4,2.9,1.),(.5,-13.6,3.3,1.15),(-.2,-19.4,3.5,1.2),(2.9,1.9,2.6,.95),
                    (-5.7,-18.9,3.4,1.25),(-4.4,-22.6,3.7,1.35),(-8.6,-22.6,3.8,1.4),(-11.8,-22.7,3.6,1.3),
                    (-6.8,-25.2,3.4,1.2),(-14.6,-24.4,3.4,1.25),(-10.4,-25.,3.1,1.1),(-17.6,-28.6,3.5,1.3),
                    (-21.4,-31.6,3.7,1.4),(-23.6,-34.4,3.3,1.2),(-28.4,-36.4,3.6,1.3),(-31.4,-40.2,3.7,1.35),
                    (-15.2,-31.9,3.8,1.4),(-19.4,-34.2,3.5,1.3),(-4.5,-13.9,2.5,.85),(-34.,-41.6,3.5,1.3),
                    (-1.2,-28.4,3.3,1.15),(-1.5,-34.4,3.6,1.25),(-2.9,-38.,3.1,1.1),(-13.4,-37.,3.4,1.25)):
        pine(trees.child(x,d,.04,rng.uniform(0.,360.)),h*rng.uniform(.95,1.06),r,rng)
    for x,d,h in ((-3.95,-16.4,2.3),(-.95,-9.1,1.8),(-9.3,-20.9,2.7),(-13.1,-21.4,2.5),(-18.6,-27.6,2.6),(-26.4,-35.4,2.8),
                  (-12.4,-29.9,2.9),(-2.9,-30.2,2.7),(-11.7,-26.2,2.6)):
        cypress(trees.child(x,d,.04),h,rng)
    for x,d in ((5.6,8.),(7.6,9.9),(-.6,6.1),(1.9,7.2)):
        palm(trees.child(x,d,.02,rng.uniform(0.,360.)),rng.uniform(1.9,2.4),rng)
    s = 6.
    while s<road.station(-1.):
        for off in (-2.05,1.98):
            x,d = road.at(s,off)
            if off>0. or not -12.5<d<-9.5:
                shade_tree(trees.child(x,d,.02,rng.uniform(0.,360.)),rng.uniform(1.7,2.3),rng.uniform(.5,.62),rng)
        s += 3.1
    s = 2.
    while s<alexandrou.length-3.:
        x,d = alexandrou.at(s,-2.1)
        shade_tree(trees.child(x,d,.02,rng.uniform(0.,360.)),rng.uniform(1.8,2.4),rng.uniform(.56,.76),rng)
        s += 2.9
    for i in range(20):
        d = -72.+i*3.3
        x = 12.25+(d+90.)*.0445
        shade_tree(trees.child(x+(-1.25 if i%2 else 1.3),d,.02,rng.uniform(0.,360.)),rng.uniform(1.7,2.2),.6,rng,False)
    for i in range(17):
        d = -78.+i*2.05
        x = -8.4+(d+90.)*.0105+(1.32 if i%2 else -1.36)
        shade_tree(trees.child(x,d,.02,rng.uniform(0.,360.)),rng.uniform(1.7,2.3),rng.uniform(.5,.68),rng)
    s = quay.station(-40.)
    while s<quay.station(-9.):
        x,d = quay.at(s,3.4)
        shade_tree(trees.child(x,d,.02,rng.uniform(0.,360.)),rng.uniform(1.6,2.1),rng.uniform(.5,.66),rng)
        s += 2.7


# --- Seafront sculpture and pavilions ----------------------------------------------------

def umbrellas():
    """Zongolopoulos, 1997. Open steel umbrellas climb into the wind above the quay."""
    rng = Random(1997)
    f = Frame('Ομπρέλες • Ζογγολόπουλος',-7.55,-6.9,.03,-22.)
    f.box(0.,0.,.03,2.9,1.2,.06,'Granite setts')
    n, taken = 12, []
    for i in range(27):
        options = []
        for _ in range(24):
            x,h = rng.uniform(-1.25,1.25),rng.uniform(1.1,3.9)
            if h<3.95-.5*abs(x+.3):
                options.append((min([hypot(x-u,h-v) for u,v in taken]+[9.]),x,h))
        _,x,h = max(options)
        taken.append((x,h))
        root = .72*x,.34*sin(i*2.1)
        tip = x,root[1]+rng.uniform(-.12,.12),h
        f.tube((*root,.03),tip,.021,'Steel',.014,n=5)
        top = f.child(*tip)
        r, slope = rng.uniform(.32,.42), .24*x+rng.uniform(-.42,.42)
        def rib(k, s):
            a = 2.*pi*k/n
            u,v = r*s*cos(a),r*s*sin(a)
            return u,v,.42*r*(1.-s*s)-u*slope
        for k in range(n):
            mat = 'Umbrella steel' if k%2 else 'Umbrella shade'
            top.face([rib(k,1.),rib(k+1,1.),rib(k+1,.62),rib(k,.62)],mat)
            top.face([rib(k,.62),rib(k+1,.62),(0.,0.,.43*r)],mat)
        top.tube((0.,0.,.3*r),(0.,0.,.66*r),.011,'Steel',.004,n=4)
    for x in (-.9,0.,.9):
        f.light('Umbrella uplight',(x,-.7,.1),9.,.2,'e8e4ff',(x*.8,.1,2.6))


def alexander():
    """Alexander on Bucephalus, with a rank of sarissas and shields beside him."""
    f = Frame('Μέγας Αλέξανδρος',-8.95,-17.9,.03,24.)
    for i in range(3):
        f.box(0.,0.,.05+.09*i,2.3-.3*i,1.5-.26*i,.1,'Limestone')
    f.box(0.,0.,.72,1.25,.56,.92,'Wall white')
    f.box(0.,0.,1.2,1.38,.68,.07,'Limestone')
    b = f.child(0.,0.,1.22)
    m = 'Bronze'
    b.lump(0.,0.,.62,.42,.155,.17,m,n=8,bands=5)
    b.tube((.26,0.,.68),(.55,0.,1.08),.12,m,.07,n=7)
    b.tube((.52,0.,1.08),(.72,0.,.97),.07,m,.042,n=6)
    for x,s,pts in ((.27,1,((.27,.62),(.5,.47),(.45,.27))),(.24,-1,((.24,.6),(.44,.6),(.52,.4))),
                    (-.29,1,((-.29,.6),(-.42,.34),(-.36,.02))),(-.27,-1,((-.27,.6),(-.3,.32),(-.22,.02)))):
        b.line([(u,.08*s,z) for u,z in pts],.045,m,n=5)
    b.line([(-.4,0.,.68),(-.56,0.,.62),(-.62,0.,.3)],.045,m,n=5)
    b.tube((-.02,0.,.72),(.02,0.,1.12),.1,m,.12,n=7)
    b.lump(.03,0.,1.25,.07,.065,.09,m,n=7)
    b.tube((.02,.1,1.06),(.24,.2,1.2),.035,m,n=5)
    b.tube((-.02,-.1,1.06),(.2,-.12,.9),.035,m,n=5)
    b.tube((.24,.2,1.18),(.28,.2,1.55),.014,m,n=4)
    b.face([(-.06,.06,1.1),(-.06,-.1,1.1),(-.52,-.12,.72),(-.52,.1,.76)],m)
    w = f.child(-2.5,.5)
    w.box(0.,0.,.22,2.1,.24,.44,'Limestone')
    for i in range(8):
        x = -.88+i*.25
        w.tube((x,0.,.4),(x+.05,0.,2.7-.03*i),.014,m,.008,n=4)
        if i%2==0:
            w.tube((x+.12,-.14,.62),(x+.12,-.2,.62),.17,m,.15,n=12)
    f.light('Statue uplight',(1.1,-1.4,.2),12.,.2,'ffd9a0',(0.,0.,1.8))


def royal_theatre():
    """Βασιλικό Θέατρο in the gardens, a tall portico under a tiled stage house."""
    f = Frame('Βασιλικό Θέατρο',-7.4,-31.2,0.,3.)
    f.box(0.,2.5,1.05,6.6,4.2,2.1,'Wall ivory')
    f.box(0.,2.5,2.13,6.8,4.4,.08,'Limestone')
    slab(f,0.,2.5,2.18,6.4,4.,'Cement tile')
    f.box(0.,2.7,1.5,3.9,3.,3.,'Wall cream')
    f.box(0.,2.7,3.03,4.1,3.2,.08,'Limestone')
    tiled(f.child(0.,2.7,3.07),4.2,3.3,.72)
    for i in range(3):
        f.box(0.,-.55-.16*(2-i),.05+.05*i,4.4-.2*i,.34,.05+.05*i,'Limestone')
    for i in range(8):
        f.tube((-1.96+i*.56,-.42,.14),(-1.96+i*.56,-.42,2.1),.075,'White paint',.062,n=8)
    f.box(0.,-.12,2.2,4.3,.86,.2,'White paint')
    f.box(0.,-.12,2.34,4.46,.98,.06,'Limestone')
    for i in range(7):
        g = f.child(-1.68+i*.56,.4)
        g.face([(x,-.012,z+.14) for x,z in arched(.34,1.5)],'Shop light' if i%2 else 'Flat window 1')
    for s in (-1,1):
        for i in range(2):
            panel(f,s*(2.55+i*.44),.388,1.06,.26,1.1,'Flat window 1')
            f.box(s*(2.55+i*.44),.37,.48,.36,.06,.05,'White paint')
        g = f.child(s*4.1,-1.6)
        g.tube((0.,0.,0.),(0.,0.,.16),.62,'Limestone',n=20)
        g.tube((0.,0.,.1),(0.,0.,.165),.52,'Dark glass',n=20)
        g.tube((0.,0.,.1),(0.,0.,.46),.05,'Limestone',.03,n=6)
        g.lump(0.,0.,.5,.12,.12,.05,'White bloom',n=7)
    f.light('Portico',(0.,-.1,1.7),9.,.3,'ffcf90')


def tiled(f, w, l, rise, mat='Roof tile'):
    """Hipped tile roof with a little overhang."""
    a,b = w/2.,l/2.
    k = max(0.,a-b)
    r = max(0.,b-a)
    ridge = [(-k,-r,rise),(k,r,rise)]
    f.face([(-a,-b,0.),(a,-b,0.),(k,-r,rise)]+([(-k,-r,rise)] if k else []),mat)
    f.face([(a,b,0.),(-a,b,0.),(-k,r,rise)]+([(k,r,rise)] if k else []),mat)
    f.face([(a,-b,0.),(a,b,0.),(k,r,rise)]+([(k,-r,rise)] if r else []),mat)
    f.face([(-a,b,0.),(-a,-b,0.),(-k,-r,rise)]+([(-k,r,rise)] if r else []),mat)


def macedonian_studies():
    """The theatre by the tower square. A low corner keeps the bay in view."""
    f = Frame('Εταιρεία Μακεδονικών Σπουδών',7.6,-9.,0.,-10.)
    f.box(0.,1.9,1.2,4.6,3.8,2.4,'Wall white')
    f.box(0.,1.9,2.44,4.8,4.,.1,'Limestone')
    slab(f,0.,1.9,2.5,4.4,3.6,'Cement tile')
    f.box(.4,2.4,2.8,2.6,2.,.6,'Wall ivory')
    slab(f,.4,2.4,3.11,2.6,2.,'Grey felt')
    for i in range(9):
        f.box(-2.08+i*.52,-.3,1.1,.12,.12,2.2,'White paint')
    f.box(0.,-.2,2.28,4.6,.4,.18,'White paint')
    for i in range(8):
        panel(f,-1.82+i*.52,-.012,1.05,.36,1.7,'Shop light' if i%3 else 'Flat window 0')
    for i in range(4):
        heater(f,-1.6+i*.9,1.1,2.52,Random(i))


def parasol(f, r, h, cloth):
    f.tube((0.,0.,0.),(0.,0.,h),.016,'Teak',n=4)
    n = 8
    for i in range(n):
        a,b = 2.*pi*i/n,2.*pi*(i+1)/n
        f.face([(r*cos(a),r*sin(a),h-.32*r),(r*cos(b),r*sin(b),h-.32*r),(0.,0.,h)],cloth)
        f.face([(r*cos(a),r*sin(a),h-.32*r-.05),(r*cos(b),r*sin(b),h-.32*r-.05),
                (r*cos(b),r*sin(b),h-.32*r),(r*cos(a),r*sin(a),h-.32*r)],cloth)


def cafe(x, d, turn, columns, rows, cloth):
    f = Frame('Καφέ στην παραλία',x,d,.03,turn)
    for i in range(columns):
        for j in range(rows):
            g = f.child((i-(columns-1)/2.)*.78,j*.78,0.)
            if (i+j)%2==0:
                parasol(g,.44,.78,cloth)
            g.tube((0.,0.,.2),(0.,0.,.215),.12,'White paint',n=8)
            g.tube((0.,0.,0.),(0.,0.,.2),.012,'Iron',n=4)
            for k in range(3):
                a = 2.1*k+i
                g.box(.2*cos(a),.2*sin(a),.1,.09,.09,.02,'Teak')
                g.box(.245*cos(a),.245*sin(a),.17,.03,.09,.14,'Teak')


def periptero(x, d, turn):
    """The yellow street kiosk, half hidden by its papers and fridges."""
    f = Frame('Περίπτερο',x,d,.03,turn)
    f.box(0.,0.,.36,.52,.52,.72,'Honey paint')
    f.box(0.,0.,.76,.94,.94,.06,'Cloth green')
    for t in range(4):
        g = f.child(0.,0.,0.,t*90.)
        panel(g,0.,-.264,.46,.4,.3,'Shop light')
        g.box(0.,-.34,.16,.44,.14,.26,('Cloth white','Cloth blue','Cloth russet','Cloth straw')[t])
    f.box(-.66,.1,.24,.2,.26,.46,'Cloth blue')


# --- Traffic and people ------------------------------------------------------------------

def bus(f, body, stripe, double=False):
    """Three metres of city bus, or an open red sightseeing coach."""
    f.box(0.,0.,.4,2.9,.66,.56,body)
    f.box(0.,0.,.17,2.86,.62,.1,'Rubber')
    f.box(0.,0.,.31,2.91,.67,.08,stripe)
    for s in (-1,1):
        g = f.child(0.,0.,0.,0. if s<0 else 180.)
        for i in range(7):
            panel(g,-1.18+i*.39,-.336,.52,.33,.24,'Dark glass' if i%3 else 'Flat window 3')
        for x in (-.95,.95):
            g.tube((x,-.35,.15),(x,-.28,.15),.15,'Rubber',n=10)
        e = f.child(0.,0.,0.,90.*s)
        panel(e,0.,-1.456,.5,.56,.32,'Dark glass')
    if double:
        for s in (-1,1):
            f.box(0.,s*.31,.8,2.8,.03,.24,body)
            f.box(s*1.4,0.,.8,.03,.62,.24,body)
        for i in range(8):
            for s in (-1,1):
                f.box(-1.1+i*.3,s*.15,.77,.05,.2,.16,'Cloth blue')
        slab(f,0.,0.,.69,2.8,.62,'Cement tile')
    else:
        f.box(0.,0.,.7,2.8,.6,.05,'White paint')
        f.box(-.5,0.,.75,.8,.4,.08,'Tank')


def traffic():
    """Cars, blue and white taxis and buses on the avenue and along the bay."""
    rng = Random(231)
    paints = ('White paint','White paint','Steel','Iron','Hull red','Wall dove','Navy','Cloth russet','Wall sand')
    lanes = ((-1.,180.),(-.02,180.),(.96,0.))
    taken = {road.station(-24.):(0,'bus'),road.station(-13.):(2,'red'),road.station(-49.):(2,'bus')}
    for s,(lane,kind) in taken.items():
        off,flip = lanes[lane]
        x,d = road.at(s,off)
        f = Frame('Λεωφορεία',x,d,.04,road.turn(s)+flip)
        bus(f,*(('Coach red','White paint',True) if kind=='red' else ('White paint','Cloth blue')))
        f.light('Headlamps',(1.6,0.,.3),2.4,.2,'ffe7b8',(3.,0.,.02))
    for lane,(off,flip) in enumerate(lanes):
        s = 3.+lane*1.7
        while s<road.length-3.:
            x,d = road.at(s)
            k = far(d)
            if all(abs(s-t)>3.2 or lane!=l for t,(l,_) in taken.items()):
                x,d = road.at(s,off*k)
                length = 1.08*k*rng.uniform(.94,1.06)
                turn = radians(road.turn(s)+flip)
                taxi = rng.random()<.16
                saloon('Κυκλοφορία',x,d,.036-tyre_offset(length),length,turn,
                       'Cloth blue' if taxi else rng.choice(paints))
                if taxi:
                    f = Frame('Ταξί',x,d,.036,road.turn(s)+flip)
                    f.box(-.082*length,0.,.33*length,.44*length,.3*length,.02*length,'White paint')
                    f.box(-.06*length,0.,.36*length,.06*length,.12*length,.04*length,'Honey paint')
            s += k*rng.uniform(2.1,9.)
    for i in range(18):
        d = -70.+i*3.6
        x = 12.25+(d+90.)*.0445
        length = 1.06*rng.uniform(.95,1.05)
        saloon('Κυκλοφορία',x+(.4 if i%2 else -.42),d,.036-tyre_offset(length),length,
               radians(87.5+(180. if i%2==0 else 0.)),rng.choice(paints))


    for i in range(9):
        d = -76.+i*3.6+rng.uniform(-.4,.4)
        length = 1.06*rng.uniform(.95,1.05)
        saloon('Κυκλοφορία',-8.4+(d+90.)*.0105+(.44 if i%2 else -.46),d,.032-tyre_offset(length),length,
               radians(89.4+(180. if i%2==0 else 0.)),rng.choice(paints))


def bicycle(f, rng):
    for s in (-1,1):
        f.tube((s*.13,-.006,.09),(s*.13,.006,.09),.088,'Rubber',n=12)
    f.line([(-.13,0.,.09),(-.04,0.,.2),(.1,0.,.2),(-.0,0.,.09),(-.13,0.,.09)],.009,rng.choice(cloths),n=4)
    f.tube((.13,0.,.09),(.1,0.,.27),.009,'Steel',n=4)
    f.tube((.1,-.05,.27),(.1,.05,.27),.007,'Steel',n=4)
    cloth = rng.choice(('Cloth white','Cloth blue','Cloth russet','Cloth teal','Honey paint'))
    f.tube((-.05,0.,.25),(.03,0.,.43),.045,cloth,.055,n=6)
    f.lump(.05,0.,.5,.035,.035,.045,'Skin',n=6)
    for s in (-1,1):
        f.line([(-.04,s*.03,.25),(.05,s*.04,.2),(.0,s*.04,.07 if s>0 else .12)],.018,'Denim',n=4)
        f.tube((.03,s*.05,.41),(.1,s*.05,.28),.014,cloth,n=4)


def promenade():
    """Evening walkers from the tower to the end of Nea Paralia."""
    rng = Random(88)
    paths = []
    s = quay.station(-41.)
    while s<quay.station(6.):
        x,d = quay.at(s,rng.choice((.95,1.1,1.9,2.1,2.25)))
        if hypot(x+7.55,d+6.9)>1.7:
            paths.append((x,d,.032,rng.choice((1,2,2,3))))
        s += rng.uniform(.5,1.25)
    for _ in range(34):
        paths.append((rng.uniform(-2.9,-1.),rng.uniform(-26.,-5.6),.02,rng.choice((1,2,2,3))))
    for _ in range(22):
        a = rng.uniform(-2.4,2.9)
        x,d,_ = around(rng.uniform(4.95,5.5),a)
        paths.append((tower[0]+x,tower[1]+d,.03,rng.choice((1,2,2))))
    for _ in range(26):
        paths.append((rng.uniform(-.5,4.4),rng.uniform(5.1,6.6),.02,rng.choice((1,2,3))))
    for s,off in ((s,o) for s in range(8,int(road.station(1.)),2) for o in (-2.55,2.7)):
        if rng.random()<.62:
            x,d = road.at(s+rng.uniform(-.7,.7),off+rng.uniform(-.12,.12))
            paths.append((x,d,.02,rng.choice((1,2,2))))
    small = []
    for i in range(34):
        s = quay.station(9.)+i*.62
        if s<quay.length-.6:
            x,d = quay.at(s,rng.uniform(.5,1.)*far(quay.at(s)[1]))
            small.append((x,d,.03,rng.choice((1,2,2))))
    strollers('Βόλτα στη Νίκης',77,small,['f6eee0','c4553f','2f6da3','e4b04e','2f3b52'],.2)
    for i in range(0,len(paths),40):
        strollers('Βόλτα στην παραλία',300+i,paths[i:i+40],
                  ['f6eee0','c4553f','2f6da3','e4b04e','3f7f6a','2f3b52','d98b9a','8a5a86'],.4)
    for i in range(11):
        s = quay.station(-39.)+i*3.7+rng.uniform(-.8,.8)
        if s>quay.station(-8.6):
            break
        x,d = quay.at(s,2.7+(.09 if i%2 else -.09))
        bicycle(Frame('Ποδηλάτες',x,d,.03,quay.turn(s)+(0. if i%2 else 180.)),rng)
    benches = Frame('Παγκάκια')
    s = quay.station(-40.)
    while s<quay.station(4.):
        x,d = quay.at(s,1.66)
        b = benches.child(x,d,.02,quay.turn(s)+180.)
        if hypot(x+7.55,d+6.9)>1.8:
            b.box(0.,0.,.11,.5,.15,.03,'Teak')
            b.box(0.,.08,.2,.5,.03,.12,'Teak')
            for t in (-.19,.19):
                b.box(t,0.,.05,.03,.13,.1,'Iron')
        s += 2.35
    for i in range(int(quay.length/1.6)):
        x,d = quay.at(.6+i*1.6,.17)
        k = far(d)
        benches.tube((x,d,.02),(x,d,.02+.12*k),.045*k,'Iron',.055*k,n=7)


def floodlight(at, watts, radius, tone, toward):
    """Comes on at dusk, so the low sun alone models the tower in the evening."""
    ob = lamp('Tower floodlight',xyz(tower[0]+at[0],tower[1]+at[1],at[2]),watts,radius,tone,
              xyz(tower[0]+toward[0],tower[1]+toward[1],toward[2]))
    for frame,phase in moments:
        key(ob.data,'energy',watts*dict(night=1.15,dusk=1.05,evening=.1,dawn=.12,day=0.)[phase],frame)


def street_lamps():
    """Only some of the globes carry a real light. The rest glow."""
    s, i = quay.station(-42.), 0
    while s<quay.station(7.):
        x,d = quay.at(s,1.58)
        if hypot(x+7.6,d+7.)>2.4:
            city_lamp(x,d,.02,1.95,'modern',power=15. if i%2==0 else 0.)
            i += 1
        s += 3.6
    s, i = 5., 0
    while s<road.length-1.:
        x,d = road.at(s)
        k = far(d)
        for off in (-1.8,1.8) if d<4. else (-1.8,):
            x,d = road.at(s,off*k)
            city_lamp(x,d,.02,2.3*k,'modern',power=(16.*k*k if (i%3==0 or d>4.) else 0.))
            i += 1
        s += 5.1*k
    for x,d in ((-3.1,-25.),(-.75,-21.),(-3.1,-17.),(-.7,-13.),(-3.1,-9.6),(-.72,-6.4)):
        city_lamp(x,d,.02,1.5,'globe',power=7.)
    for i in range(7):
        d = -66.+i*8.4
        city_lamp(12.25+(d+90.)*.0445+1.15,d,.02,2.2,'modern',power=12. if i%2 else 0.)
    f = Frame('Λευκός Πύργος',*tower)
    for a,w in ((-1.5,52.),(-.75,58.),(.05,46.),(.85,58.),(1.6,52.)):
        x,d,_ = around(4.9,a)
        f.box(x,d,.08,.18,.18,.14,'Iron')
        floodlight((x,d,.2),w,.34,'ffb765',(x*.5,d*.5,4.6))
    for x in (-1.1,1.2):
        floodlight((x,-2.05,6.9),10.,.2,'ffc27c',(x*.5,-.9,8.2))
    floodlight((-.7,-1.,8.6),8.,.2,'fff0d8',(.7,0.,11.))


# --- Boats -------------------------------------------------------------------------------

def hull(f, l, beam, paint, stripe, sheer=1., transom=False, bottom='Hull red'):
    """Planking, stripe, rail and deck follow a common set of stations."""
    last = None
    for u,b,h in ((-.49,.68 if transom else .32,.97),(-.41,.87 if transom else .68,.87),(-.23,.98,.76),
                  (-.04,1.,.71),(.16,.89,.74),(.35,.6,.93),(.46,.23,1.12),(.512,.013,1.35)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((u*.97,.0,-.1*l),(u*.975,.7,-.035*l),(u*.985,.88,.015*l),(u,1.,.62*top),(u,1.04,.92*top),
                 (u,1.05,top),(u,.92,top),(u,.87,top*.8))
        points = [[(x*l,s*r*w,z) for x,w,z in rails] for s in (-1,1)]
        if last:
            for k,side in enumerate(points):
                for j,mat in enumerate((bottom,bottom,paint,stripe,'Teak','Teak','Teak')):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,mat)
            f.face([last[0][-1],points[0][-1],points[1][-1],last[1][-1]],'Deck')
        if u in (-.49,.512):
            end = points[0]+list(reversed(points[1][1:]))
            f.face(end if u<0. else end[::-1],paint)
        last = points


def sail(f, foot, head, clew, side, l, stripe):
    def p(u, t):
        v = [u*b+(1.-u)*a for a,b in zip(foot,clew)]
        x,d,z = [(1.-t)*a+t*b for a,b in zip(v,head)]
        bend = sin(pi*u)*sin(pi*(.3+.7*t))
        return x,d+side*l*.09*bend,z-l*.027*bend*(1.-t)
    for i in range(6):
        for j in range(8):
            a,b,h,k = i/6.,(i+1)/6.,j/8.,(j+1)/8.
            vs = [p(a,h),p(b,h),p(b,k)]+([p(a,k)] if j<7 else [])
            f.face(vs,stripe if j==1 else 'Sailcloth')


def yacht(f, l, stripe):
    hull(f,l,.28*l,'White paint',stripe,.84,True)
    f.box(-.05*l,0.,.13*l,.38*l,.18*l,.09*l,'White paint')
    for s in (-1,1):
        panel(f.child(turn=90.+s*90.),.05*l*s,-.092*l,.14*l,.28*l,.035*l,'Dark glass')
    f.tube((.03*l,0.,.14*l),(.014*l,0.,1.2*l),.011*l,'Steel',.005*l,n=5)
    f.tube((.03*l,0.,.23*l),(-.43*l,0.,.25*l),.011*l,'Teak',n=4)
    sail(f,(.016*l,0.,.25*l),(.01*l,0.,1.13*l),(-.43*l,.04*l,.27*l),1.,l,stripe)
    sail(f,(.43*l,0.,.17*l),(.04*l,0.,1.14*l),(.07*l,-.06*l,.28*l),-1.,l,'Sailcloth')


def karavaki(f, l, rng, lit=True):
    """The wooden excursion boats that leave from the foot of the tower."""
    hull(f,l,.27*l,'Salt timber','Honey paint',1.25)
    f.box(-.02*l,0.,.135*l,.5*l,.2*l,.05*l,'Teak')
    f.box(-.32*l,0.,.21*l,.24*l,.21*l,.13*l,'Salt timber')
    f.box(-.32*l,0.,.285*l,.28*l,.24*l,.02*l,'Honey paint')
    for s in (-1,1):
        g = f.child(turn=90.+s*90.)
        for i in range(3):
            panel(g,s*(.32+(i-1)*.07)*l,-.107*l,.215*l,.045*l,.05*l,'Shop light')
    f.box(-.02*l,0.,.265*l,.32*l,.2*l,.012*l,'Cloth white')
    for x in (-.16,.12):
        for s in (-1,1):
            f.tube((x*l,s*.09*l,.14*l),(x*l,s*.09*l,.26*l),.006*l,'Teak',n=4)
    tops = []
    for x,h in ((.17,.86),(-.17,.76)):
        f.tube((x*l,0.,.12*l),(x*l-.02*l,0.,h*l),.013*l,'Teak',.007*l,n=6)
        tops.append((x*l-.02*l,0.,h*l))
        for z in (.52,.68):
            f.tube((x*l,-.15*l,z*h*l*1.05),(x*l,.15*l,z*h*l*1.05),.008*l,'Teak',n=4)
            f.tube((x*l,-.13*l,z*h*l*1.05-.018*l),(x*l,.13*l,z*h*l*1.05-.018*l),.017*l,'Sailcloth',n=6)
    f.tube((.45*l,0.,.18*l),(.66*l,0.,.27*l),.01*l,'Teak',.006*l,n=5)
    lines = [((.65*l,0.,.265*l),tops[0]),(tops[0],tops[1]),(tops[1],(-.48*l,0.,.2*l))]
    for a,b in lines:
        f.tube(a,b,.0035*l,'Iron',n=3)
        if lit:
            for j in range(1,9):
                p = tuple(u+(v-u)*j/9. for u,v in zip(a,b))
                f.lump(p[0],p[1],p[2]-.012*l,.007*l,.007*l,.009*l,'Lamp glass',n=4,bands=2)
    for i in range(9):
        x,d = rng.uniform(-.14,.3)*l,rng.uniform(-.07,.07)*l
        f.tube((x,d,.13*l),(x,d,.21*l),.013*l,rng.choice(cloths),n=5)
        f.lump(x,d,.225*l,.012*l,.012*l,.014*l,'Skin',n=5,bands=2)
    if lit:
        f.light('Excursion boat',(-.05*l,-.16*l,.24*l),7.,.25,'ffc27a')


def varka(f, l, paint):
    hull(f,l,.34*l,'White paint',paint,1.1)
    for j in (-1,0,1):
        f.box(j*.2*l,0.,.1*l,.07*l,.28*l,.02*l,'Teak')


def cargo(f, l, kind, paint):
    """Ships at anchor, waiting for a berth."""
    b = .15*l
    for z0,z1,mat in ((-.03,.012,'Hull red'),(.012,.07,paint)):
        rows = []
        for z in (z0,z1):
            flare = 1.+.6*(z-.01)
            rows.append([(-.5*l,-.4*b,z*l),(-.46*l,-.5*b,z*l),(.34*l,-.5*b,z*l),(.5*l*flare,0.,z*l+(.02*l if z>.05 else 0.)),
                         (.34*l,.5*b,z*l),(-.46*l,.5*b,z*l),(-.5*l,.4*b,z*l)])
        n = len(rows[0])
        f.shape(rows[0]+rows[1],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))],mat)
    f.box(-.38*l,0.,.13*l,.09*l,.86*b,.13*l,'White paint')
    f.box(-.37*l,0.,.2*l,.07*l,1.02*b,.022*l,'White paint')
    for i in range(3):
        panel(f,-.38*l,-.436*b,(.1+.03*i)*l,.075*l,.011*l,'Flat window 1' if i else 'Dark glass')
    f.box(-.45*l,0.,.15*l,.04*l,.4*b,.13*l,'Hull red')
    f.tube((-.36*l,0.,.2*l),(-.36*l,0.,.27*l),.004*l,'Steel',n=4)
    if kind=='box':
        tones = ('Cloth russet','Cloth blue','Cloth teal','Honey paint','Wall dove','Cloth green','Coach red')
        for i in range(9):
            h = 2+(i*7)%3
            for j in range(h):
                f.box((-.28+i*.066)*l,0.,(.085+.026*j)*l,.06*l,.9*b,.024*l,tones[(i*3+j*5)%7])
    else:
        for i in range(4):
            x = (-.24+i*.15)*l
            f.box(x,0.,.082*l,.1*l,.7*b,.025*l,'Bare concrete')
            if i<3:
                f.tube((x+.075*l,0.,.07*l),(x+.075*l,0.,.18*l),.007*l,'Honey paint',n=5)
                f.tube((x+.075*l,0.,.16*l),(x+.005*l,0.,.21*l),.005*l,'Honey paint',n=4)
    f.tube((.4*l,0.,.08*l),(.4*l,0.,.16*l),.003*l,'Steel',n=4)
    f.lump(.4*l,0.,.165*l,.006*l,.006*l,.006*l,'Lamp glass',n=5,bands=2)
    f.lump(-.36*l,0.,.275*l,.007*l,.007*l,.007*l,'Lamp glass',n=5,bands=2)


def fleet():
    rng = Random(52)
    boats = Frame('Καΐκια και πλοία')
    s = quay.station(-15.4)
    x,d = quay.at(s,-.8)
    karavaki(boats.child(x,d,sea,quay.turn(s)+2.),4.6,rng)
    karavaki(boats.child(-10.5,8.2,sea,168.),3.7,rng)
    for x,d,l,stripe,turn in ((-16.,.4,3.3,'Cloth blue',24.),(-21.4,-13.4,3.6,'Hull red',-160.),(-14.2,15.,1.9,'Cloth teal',152.),
                              (-6.3,18.4,1.35,'Cloth russet',160.),(4.2,14.2,1.7,'Cloth blue',22.),
                              (-23.4,3.4,2.7,'Honey paint',165.)):
        yacht(boats.child(x,d,sea,turn),l,stripe)
    for s,off,paint in ((-24.,-.5,'Cloth blue'),(-27.6,-.5,'Hull red'),(-20.4,-.5,'Cloth teal'),(12.,-.42,'Cloth blue'),
                        (14.2,-.4,'Hull red'),(16.8,-.38,'Cloth teal'),(19.6,-.34,'Honey paint'),(22.,-.3,'Cloth blue')):
        t = quay.station(s)
        x,d = quay.at(t,off*(1. if s<0. else .9))
        varka(boats.child(x,d,sea,quay.turn(t)+rng.uniform(-9.,9.)),1.5*far(s),paint)
    for x,d,l,kind,paint,turn in ((-10.2,23.4,2.9,'box','Navy',172.),(-15.4,20.4,3.3,'bulk','Ship green',8.),
                                  (-6.6,29.4,1.7,'bulk','Hull red',176.),(1.95,30.6,1.7,'box','Navy',5.)):
        cargo(boats.child(x,d,sea,turn),l,kind,paint)


# --- Port, Aristotelous and the city -----------------------------------------------------

def gable(f, w, l, h, rise, wall, roof, eave=.05):
    """A shed with its ridge along the local depth."""
    f.shape([(-w/2,0.,0.),(w/2,0.,0.),(w/2,0.,h),(0.,0.,h+rise),(-w/2,0.,h),
             (-w/2,l,0.),(w/2,l,0.),(w/2,l,h),(0.,l,h+rise),(-w/2,l,h)],
            [(0,1,2,3,4),(9,8,7,6,5),(1,6,7,2),(5,0,4,9)],wall)
    for s in (-1,1):
        a,b,c = (s*(w/2+eave),-eave,h-eave*rise*2./w),(0.,-eave,h+rise+.012),(0.,l+eave,h+rise+.012)
        e = (s*(w/2+eave),l+eave,h-eave*rise*2./w)
        f.face([a,b,c,e] if s<0 else [e,c,b,a],roof)


def limani():
    """The first pier with its old warehouses, the customs house and the cranes behind them."""
    k = Frame('Λιμάνι')
    for i in range(5):
        g = scaled(k.child(-1.3+i*1.05,26.62+i*.24,0.,13.),.4)
        gable(g,2.1,2.6,1.35,.72,'Brick' if i%2 else 'Wall sand','Roof tile')
        for j in (-1,0,1):
            g.face([(j*.6+x,-.012,z) for x,z in arched(.34,.86)],'Shop light' if (i+j)%2 else 'Dark glass')
        g.tube((0.,-.02,1.62),(0.,-.012,1.62),.16,'Dark glass',n=10)
    # Two level-luffing cranes kept from the old quay.
    for x,d,turn in ((-.4,26.5,20.),(2.7,26.75,196.)):
        g = scaled(k.child(x,d,0.,turn),.46)
        for u in (-.5,.5):
            for v in (-.36,.36):
                g.beam((u,v,0.),(u*.62,v*.7,1.35),.11,.11,'Crane grey')
        g.box(0.,0.,1.4,.9,.72,.12,'Crane grey')
        g.tube((0.,0.,1.44),(0.,0.,1.62),.3,'Iron',n=10)
        g.box(-.14,0.,1.98,.98,.62,.74,'Crane cab')
        g.box(-.14,0.,2.38,1.06,.7,.06,'Lead')
        panel(g.child(.35,0.,0.,90.),0.,-.012,2.04,.44,.3,'Shop light')
        for v in (-.2,.2):
            g.beam((-.2,v,2.4),(.05,0.,3.35),.06,.06,'Crane grey')
            g.beam((.3,v,2.),(2.3,v*.25,3.75),.07,.07,'Crane grey')
        for i in range(5):
            t,q = i/5.,(i+1)/5.
            g.beam((.3+2.*t,-.2+.15*t,2.+1.75*t),(.3+2.*q,.2-.15*q,2.+1.75*q),.03,.03,'Crane grey')
        g.beam((.05,0.,3.35),(2.3,0.,3.75),.035,.035,'Iron')
        g.beam((.05,0.,3.35),(-.6,0.,2.6),.05,.05,'Crane grey')
        g.tube((2.3,0.,3.72),(2.3,0.,1.9),.016,'Iron',n=3)
    # Τελωνείο, long and low with a dome over each end pavilion.
    g = scaled(k.child(4.,28.7,0.,10.),.42)
    g.box(0.,.9,1.1,6.6,1.8,2.2,'Wall ivory')
    g.box(0.,.9,2.24,6.8,2.,.1,'Limestone')
    for i in range(12):
        x = -3.02+i*.55
        for z,w,h in ((.2,.28,.72),(1.3,.26,.62)):
            g.face([(x+u,-.012,z+v) for u,v in arched(w,h)],'Shop light' if (i*2+int(z))%3 else 'Flat window 5')
    for x in (-2.9,0.,2.9):
        g.box(x,.7,1.45,1.15,2.,2.9,'Wall white')
        g.box(x,.7,2.94,1.3,2.15,.09,'Limestone')
        for z in (.2,1.3,2.15):
            g.face([(x+u,-.32,z+v) for u,v in arched(.4,.66)],'Shop light')
        p = g.child(x,.7,2.98)
        for j in range(4):
            r0,z0 = .52*cos(j*.38),.6*sin(j*.38)
            r1,z1 = .52*cos((j+1)*.38),.6*sin((j+1)*.38)
            for i in range(10):
                a,b = 2.*pi*i/10.,2.*pi*(i+1)/10.
                p.face([(r0*cos(a),r0*sin(a),z0),(r0*cos(b),r0*sin(b),z0),(r1*cos(b),r1*sin(b),z1),(r1*cos(a),r1*sin(a),z1)],'Lead')
        p.tube((0.,0.,.56),(0.,0.,1.),.03,'Honey brass',.01,n=5)
    # Container gantries of the sixth pier, further out.
    for i,(x,d) in enumerate(((1.75,29.9),(2.75,30.2),(3.75,30.6))):
        g = scaled(k.child(x,d,-.1,16.),.42)
        tone = 'Crane blue' if i!=1 else 'Hull red'
        for a in (-.6,.6):
            for b in (-.5,.5):
                g.beam((a,b,0.),(a*.8,b,3.1),.13,.13,tone)
            g.beam((a*.8,-.5,3.),(a*.8,.5,3.),.13,.13,tone)
            g.beam((a*.9,-.5,1.5),(a*.9,.5,1.5),.1,.1,tone)
        g.beam((1.2,0.,3.2),(-3.,0.,3.2),.2,.16,tone)
        g.beam((-.3,0.,3.1),(-.3,0.,4.4),.13,.13,tone)
        g.beam((-.3,0.,4.4),(-2.6,0.,3.3),.05,.05,tone)
        g.beam((-.3,0.,4.4),(1.1,0.,3.3),.05,.05,tone)
        g.box(.5,0.,3.45,.7,.4,.34,'White paint')
        g.lump(-.3,0.,4.46,.07,.07,.07,'Beacon',n=5,bands=2)
    for x,d in ((.4,25.6),(2.4,26.),(3.4,29.4)):
        k.light('Port lamps',(x,d,.9),5.,.3,'ffcf90')


def aristotelous(f, side):
    """One of the two curved arcaded fronts that open the square towards the sea."""
    n, r = 9, 2.5
    levels = 6
    # Concave quarter circle from the seafront to the axis of the square.
    arc = [(side*(1.15+r*cos(pi/2.*i/n)),r*sin(pi/2.*i/n)) for i in range(n+1)]
    line = [(side*5.2,0.)]+arc
    top = shopfront+.2+levels*storey
    depth = 3.4
    for i,((x,d),(u,v)) in enumerate(zip(line,line[1:])):
        w = hypot(u-x,v-d)
        a = atan2(v-d,u-x)*180./pi
        g = f.child((x+u)/2.,(d+v)/2.,0.,a if side<0 else a+180.)
        g.face([(-w/2.,0.,0.),(w/2.,0.,0.),(w/2.,0.,top),(-w/2.,0.,top)],'Wall ivory')
        bays = max(1,round(w/.42))
        for j in range(bays):
            x0 = (j-(bays-1)/2.)*w/bays
            g.face([(x0+p,-.014,q) for p,q in arched(w/bays*.7,.92,6)],'Shop light' if (i+j)%2 else 'Recess')
            for t in range(levels):
                z = shopfront+.2+t*storey
                if t==levels-1:
                    g.face([(x0+p,-.014,z+.04+q) for p,q in arched(w/bays*.62,.52,5)],'Flat window 1')
                else:
                    panel(g,x0,-.014,z+.32,w/bays*.56,.44,'Flat window %d'%((i*5+j*3+t*7)%7))
        for z in (shopfront+.14,shopfront+.2+(levels-1)*storey,top):
            g.box(0.,-.06,z,w+.05,.16,.07,'White paint')
        for t in range(1,levels-1,2):
            g.box(0.,-.1,shopfront+.2+t*storey,w*.8,.2,.18,'White paint')
    x0,x1 = side*1.15,side*5.2
    cap = [(x,d,top) for x,d in line]+[(x0,depth+1.,top),(x1,depth+1.,top)]
    f.face(cap if side<0 else cap[::-1],'Terracotta terrace')
    f.face([(x1,0.,0.),(x1,depth+1.,0.),(x1,depth+1.,top),(x1,0.,top)],'Wall ivory')
    f.face([(x0,r,0.),(x0,depth+1.,0.),(x0,depth+1.,top),(x0,r,top)],'Wall ivory')
    f.box(side*3.4,2.9,top+.3,2.2,1.8,.6,'Wall white')


def seafront():
    """The even wall of Leoforos Nikis, shrinking around the bay to the port."""
    rng = Random(41)
    s, f, square = road.station(1.5), Frame('Λεωφόρος Νίκης'), road.station(23.7)
    while s<road.length-.6:
        k = far(road.at(s)[1])
        if square and s>square:
            w = 10.4
            mid = s+w*k*.5
            x,d = road.at(mid,2.15*k)
            g = scaled(f.child(x,d,0.,road.turn(mid)+180.),k)
            for side in (-1,1):
                aristotelous(g,side)
            plaza = Frame('Marble tiles • Αριστοτέλους')
            for i in range(5):
                p = [g.p(-1.05,.4+i*1.9,.03),g.p(1.05,.4+i*1.9,.03),g.p(1.05,1.3+i*1.9,.03),g.p(-1.05,1.3+i*1.9,.03)]
                plaza.parts.face(p,'Limestone')
            for i in range(8):
                shade_tree(g.child((1. if i%2 else -1.)*.82,3.4+i*.9,.02,i*40.),1.5,.5,rng,False)
            square = None
            s += w*k
            continue
        w = rng.uniform(3.4,4.5)
        mid = min(road.length,s+w*k*.5)
        x,d = road.at(mid,2.15*far(road.at(mid)[1]))
        polykatoikia(scaled(f.child(x,d,0.,road.turn(mid)+180.),k),w*.985,3.6,rng.choice((5,6,6)),rng,1)
        s += w*k
    # Awnings and parasols of the seafront cafés.
    s = road.station(9.)
    while s<road.length-1.:
        k = far(road.at(s)[1])
        x,d = road.at(s,1.86*k)
        parasol(scaled(f.child(x,d,.02),k),.42,.8,rng.choice(('Cloth white','Cloth straw','Cloth russet','Cloth white')))
        s += .92*k


def mansion(f, w, l, rng):
    """An inter-war house with a tiled roof, squeezed between the flats."""
    h = 2.6+rng.choice((0.,.7))
    tone = rng.choice(('Wall apricot','Wall rose','Wall sand','Wall cream'))
    f.box(0.,l/2.,h/2.,w,l,h,tone)
    f.box(0.,l/2.,h+.02,w+.2,l+.2,.08,'White paint')
    tiled(f.child(0.,l/2.,h+.05),w+.3,l+.3,.3*min(w,l))
    for turn,x,d,width in ((0.,0.,0.,w),(90.,w/2.,l/2.,l),(180.,0.,l,w),(270.,-w/2.,l/2.,l)):
        side = f.child(x,d,0.,turn)
        if side.d.normalized().dot(away)>.2:
            n = max(2,round(width/.7))
            for i in range(n):
                u = (i-(n-1)/2.)*width/n
                for z in (.16,.98,1.72):
                    side.face([(u+x,-.012,z+q) for x,q in arched(.3,.54)],pane(rng))
                    side.box(u,-.03,z-.03,.42,.08,.04,'White paint')


# Centre and radius of the plots kept for the two old churches.
monuments = ((14.6,20.4,3.),(20.4,15.4,3.4))


def centre():
    """Rows of blocks behind the seafront and up both sides of the avenue."""
    rng = Random(77)
    f = Frame('Κέντρο')
    for r in range(1,8):
        s = road.station(-12.) if r<5 else road.station(-6.)
        while s<road.length-.4:
            k = far(road.at(s)[1])
            offset = (2.15+3.6+1.3+(r-1)*5.2)*k
            pace = road.pace(s,offset)
            w = rng.uniform(3.2,4.6)
            x,d = road.at(min(road.length,s+w*k*.5/pace),offset)
            clear = all(hypot(x-u,d-v)>m for u,v,m in monuments)
            shaded = any(abs(x*(190.+v)/(190.+d)-u)<m and v-17.<d<v for u,v,m in monuments)
            if x<27. and d<32. and not (d<-4. and x<17.) and clear and rng.random()<.97:
                q = scaled(f.child(x,d,0.,road.turn(s)+180.+rng.uniform(-3.,3.)),far(d))
                if rng.random()<.16:
                    mansion(q,w*.9,4.2,rng)
                else:
                    polykatoikia(q,w*.95,4.4,3 if shaded else rng.choice((4,5,5,6,6,7)),rng,0)
            s += w*k/pace
    # Full-size blocks on the right of the avenue, seen over their roofs.
    for j in range(8):
        d = -80.+j*8.4
        for i in range(5):
            x = road.at(road.station(d+3.))[0]+2.6+2.45+i*5.3+(2.1 if i>1 else 0.)
            if d>-20. and i<1:
                continue
            w,l = rng.uniform(4.5,5.05),rng.uniform(5.4,6.6)
            polykatoikia(Frame('Εθνικής Αμύνης • right',x+rng.uniform(-.1,.1),d,0.,-2.+rng.uniform(-1.,1.)),w,l,
                         rng.choice((4,5,5,6,6)),rng,2 if x<14. else 1)
    for j in range(4):
        d = -49.6-j*8.6
        x = road.at(road.station(d+3.))[0]-5.
        polykatoikia(Frame('Εθνικής Αμύνης • left',x,d,0.,2.),4.5,6.3,(3,4,4,5)[j],rng,2)
    # The rows of Megalou Alexandrou follow the shore on the left.
    for r in range(5):
        s, offset = .5, 2.5+r*8.
        while s<alexandrou.length-1.:
            w,l = rng.uniform(4.4,5.3),rng.uniform(5.2,6.)
            pace = alexandrou.pace(s+w*.5,offset+l)
            x,d = alexandrou.at(min(alexandrou.length,s+w*.5/pace),offset)
            turn = alexandrou.turn(min(alexandrou.length,s+w*.5/pace))
            edge = road.at(road.station(d))[0]-7.7
            if x+.5*w+l*abs(sin(radians(turn)))<edge and d>-86.:
                g = Frame('Μεγάλου Αλεξάνδρου',x,d,0.,turn+180.)
                polykatoikia(g,w*.96,l,rng.choice((3,4,4,5)) if x<-9. else 3,rng,2 if x>-16. else 1)
            s += w/pace


# --- Landmarks beyond the seafront and the far shores ------------------------------------

def cupola(f, r, rise, mat, n=20, rows=6):
    ring = [(r*cos(pi/2.*j/rows),rise*sin(pi/2.*j/rows)) for j in range(rows+1)]
    for (r0,z0),(r1,z1) in zip(ring,ring[1:]):
        for i in range(n):
            a,b = 2.*pi*i/n,2.*pi*(i+1)/n
            q = [(r0*cos(a),r0*sin(a),z0),(r0*cos(b),r0*sin(b),z0),(r1*cos(b),r1*sin(b),z1),(r1*cos(a),r1*sin(a),z1)]
            f.face(q if r1>.01 else q[:3],mat)


def agia_sofia():
    """The eighth-century cathedral, a broad brick cube under a shallow dome."""
    f = scaled(Frame('Αγία Σοφία',14.6,18.4,0.,16.),.76)
    f.box(0.,2.6,1.3,6.2,5.2,2.6,'Brick')
    tiled(f.child(0.,2.6,2.6),6.5,5.5,.6)
    f.box(0.,2.6,2.9,4.1,4.1,2.4,'Byzantine brick')
    f.box(0.,2.6,4.12,4.3,4.3,.1,'Limestone')
    d = f.child(0.,2.6,4.16)
    d.tube((0.,0.,0.),(0.,0.,.8),1.86,'Byzantine brick',n=20)
    for i in range(12):
        a = 2.*pi*i/12.
        g = d.child(1.87*sin(a),-1.87*cos(a),.12,a*180./pi)
        g.face([(x,-.03,z) for x,z in arched(.36,.58)],'Shop light')
    d.tube((0.,0.,.78),(0.,0.,.88),1.98,'Limestone',n=20)
    cupola(d.child(0.,0.,.86),1.92,.98,'Lead')
    d.tube((0.,0.,1.8),(0.,0.,2.4),.04,'Honey brass',.02,n=5)
    for turn,x,y in ((0.,0.,0.),(270.,-3.1,2.6)):
        g = f.child(x,y,0.,turn)
        for i in range(5):
            for z,h in ((.3,.95),(1.6,.6)):
                g.face([(u-2.2+i*1.1,-.02,v+z) for u,v in arched(.5,h)],'Shop light' if (i+int(z))%2 else 'Loophole')


def rotonda():
    """The Rotunda of Galerius with the last minaret of the city."""
    f = scaled(Frame('Ροτόντα',20.4,15.4,0.),.86)
    f.tube((0.,0.,0.),(0.,0.,3.5),3.,'Byzantine brick',n=32)
    f.tube((0.,0.,3.48),(0.,0.,3.62),3.12,'Limestone',n=32)
    f.tube((0.,0.,3.6),(0.,0.,4.7),2.3,'Byzantine brick',n=32)
    f.tube((0.,0.,4.68),(0.,0.,5.7),2.46,'Roof tile',.12,n=32)
    for i in range(16):
        a = 2.*pi*i/16.
        g = f.child(3.01*sin(a),-3.01*cos(a),0.,a*180./pi)
        g.face([(x,-.03,z+1.9) for x,z in arched(.5,.96)],'Shop light' if i%2 else 'Loophole')
        g.face([(x,-.03,z+.3) for x,z in arched(.72,1.1)],'Loophole')
    m = f.child(-3.7,-.6)
    m.tube((0.,0.,0.),(0.,0.,1.7),.48,'Limestone',.4,n=10)
    m.tube((0.,0.,1.7),(0.,0.,6.3),.33,'Limestone',.29,n=12)
    m.tube((0.,0.,6.),(0.,0.,6.34),.32,'Limestone',.54,n=12)
    m.tube((0.,0.,6.34),(0.,0.,7.3),.25,'Limestone',.23,n=12)
    m.tube((0.,0.,7.28),(0.,0.,8.2),.29,'Lead',.02,n=12)


def tongue(name, tip, root, half, rise, mats, nx=44, ny=18, seed=1):
    """A headland that tapers into the sea on its right."""
    def at(i, j):
        t, s = i/nx, 2.*j/ny-1.
        x = tip[0]+(root[0]-tip[0])*t
        d = tip[1]+(root[1]-tip[1])*t+.6*sin(5.*t+seed)*min(1.,3.*t)
        width = half*min(1.,(t*5.)**.6)
        lift = max(0.,1.-abs(s)**2.6)**.7
        knoll = 1.+.4*noise.noise((x*.34,d*.4,seed))
        return x,d+s*width,sea-.16+(.24+rise*min(1.,t*3.)*knoll)*lift if abs(s)<1. else sea-.2
    ob = grid_mesh(name,nx,ny,lambda i,j:xyz(*at(i,j)),list(mats))
    for k,p in enumerate(ob.data.polygons):
        i,j = divmod(k,ny)
        p.material_index = int(j<2 or j>ny-3 or i==0)
    return lambda t,s:at(t*nx,(s+1.)*ny/2.)


def cottage(f, w, l, h, rng, tiles=True):
    tone = rng.choice(('Wall ivory','Wall white','Wall cream','Wall white','Wall sand'))
    f.box(0.,l/2.,h/2.-.1,w,l,h+.2,tone)
    if tiles:
        tiled(f.child(0.,l/2.,h),w*1.12,l*1.14,.3*min(w,l),'Roof tile')
    else:
        f.box(0.,l/2.,h+.02,w*1.04,l*1.04,.04,'White paint')
    n = max(2,round(w/(.42*h)))
    for i in range(n):
        for z in ((.3,.74) if h>.34 else (.5,)):
            panel(f,(i-(n-1)/2.)*w/n,-.006,z*h,.42*w/n,.24*h,pane(rng,.5))


def headlands():
    """Karabournaki with the white Palataki, and the low cape with its lighthouse beyond."""
    rng = Random(6)
    at = tongue('Καλαμαριά',(-17.8,18.),(-46.,17.),4.6,.95,('Headland earth','Beach'),seed=2)
    f = Frame('Καλαμαριά • σπίτια')
    trees = Frame('Crown clusters • headland pines')
    for i in range(120):
        t,s = rng.uniform(.05,.95),rng.uniform(-.74,.7)
        x,d,z = at(t,s)
        if i%5<2:
            cottage(f.child(x,d,z,rng.uniform(-16.,16.)),rng.uniform(.5,1.1),rng.uniform(.4,.6),rng.uniform(.3,.62),rng,rng.random()<.6)
        else:
            r = rng.uniform(.2,.36)
            first = len(trees.parts.faces)
            trees.tube((x,d,z-.05),(x,d,z+.26),.024,'Pine bark',n=4)
            trees.lump(x,d,z+.42,r,.9*r,.6*r,'Pine leaf %d'%rng.randint(0,3),rng,n=7,bands=3)
            trees.finish_crown(first)
    x,d,z = at(.13,-.2)
    g = scaled(f.child(x,d,z,6.),.34)
    g.box(0.,.9,1.,4.2,1.8,2.2,'Wall white')
    g.box(0.,.9,2.14,4.4,2.,.1,'Limestone')
    for i in range(6):
        g.tube((-.95+i*.38,-.36,0.),(-.95+i*.38,-.36,1.9),.07,'White paint',n=6)
    g.prism([(-1.15,1.9),(1.15,1.9),(0.,2.5)],-.5,.6,'White paint')
    for i in range(9):
        panel(g,-1.84+i*.46,-.012,1.3,.22,.7,'Shop light')
        panel(g,-1.84+i*.46,-.012,.45,.22,.5,'Flat window 1')
    # Masts of the marina below the headland.
    for i in range(16):
        x,d = -20.4-i*.62,12.9+.3*sin(i*2.3)
        l = rng.uniform(.5,.85)
        hull(f.child(x,d,sea,90.+rng.uniform(-5.,5.)),l,.3*l,'White paint','Cloth blue' if i%3 else 'Hull red',1.)
        f.tube((x,d,sea),(x,d,sea+l*1.35),.013,'Steel',n=3)
    f.box(-25.,12.1,sea+.05,10.4,.24,.2,'Quay stone')
    at = tongue('Μεγάλο Έμβολο',(-8.7,27.9),(-46.,27.3),1.25,.2,('Dry headland','Beach'),40,12,seed=7)
    x,d,z = at(.035,0.)
    g = scaled(Frame('Φάρος Μεγάλου Εμβόλου',x,d,z-.04),.42)
    g.box(-.62,0.,.24,.9,.6,.48,'Wall white')
    tiled(g.child(-.62,0.,.48),1.,.7,.2)
    g.tube((0.,0.,0.),(0.,0.,1.7),.24,'White paint',.17,n=10)
    g.tube((0.,0.,1.7),(0.,0.,1.77),.27,'Iron',n=10)
    g.tube((0.,0.,1.77),(0.,0.,2.05),.13,'Lamp glass',n=8)
    g.tube((0.,0.,2.05),(0.,0.,2.24),.18,'Hull red',.03,n=8)


def upper_town():
    """Ano Poli climbs to its Byzantine walls on the right-hand skyline."""
    rng = Random(15)
    crest = ((9.,1.7),(11.,2.),(13.,2.7),(15.,3.4),(17.5,4.),(20.,4.35),(23.,4.6),(27.,4.7),(34.,4.6))
    def ridge(u):
        for (a,p),(b,q) in zip(crest,crest[1:]):
            if u<=b:
                t = max(0.,(u-a)/(b-a))
                t = t*t*(3.-2.*t)*.5+.5*t
                return p+(q-p)*t
        return crest[-1][1]
    def at(u, t):
        v = 1.2+(ridge(u)-1.2)*(t**.86)+.05*noise.noise((u*1.7,t*6.,3.))
        return project(u,37.+19.*t,v)
    grid_mesh('Valley • Άνω Πόλη',60,14,lambda i,j:xyz(*at(9.+i*25./60.,j/14.)),'Upper town earth')
    f = Frame('Valley • Άνω Πόλη • σπίτια')
    trees = Frame('Valley • Άνω Πόλη • δέντρα')
    for j in range(13):
        t = .97-j*.074
        u = 9.6+rng.uniform(0.,.6)
        while u<30.:
            x,d,z = at(u,t)
            if ridge(u)>1.9 and rng.random()<.86:
                k = (distance+d)/focus
                cottage(f.child(x,d,z-.05,rng.uniform(-14.,14.)),rng.uniform(.36,.62)*k,.4*k,rng.uniform(.2,.36)*k,rng,rng.random()<.72)
            elif ridge(u)>1.8:
                r = rng.uniform(.14,.24)
                trees.lump(x,d,z+.8*r,r,r,1.1*r,'Cypress leaf %d'%rng.randint(0,3),rng,n=6,bands=3)
            u += rng.uniform(.5,.86)
    walls = Frame('Valley • Άνω Πόλη • τείχη')
    for i in range(26):
        u,v = 15.6+i*.62,15.6+(i+1)*.62
        (x,d,z),(a,b,c) = at(u,1.),at(v,1.)
        g = walls.child((x+a)/2.,(d+b)/2.-.1,(z+c)/2.-.1,0.)
        g.box(0.,0.,.2,abs(a-x)*1.04,.2,.62,'Limestone')
        for s in (-.3,0.,.3):
            g.box(s*abs(a-x),0.,.56,.12*abs(a-x),.2,.12,'Limestone')
        if i%4==1:
            if i==5:
                g.tube((0.,0.,-.1),(0.,0.,1.15),.5,'Limestone',.47,n=14)
                for q in range(8):
                    e = 2.*pi*q/8.
                    g.box(.42*cos(e),.42*sin(e),1.2,.16,.16,.16,'Limestone')
            else:
                g.box(0.,-.05,.36,.52,.4,.96,'Limestone')
                for s in (-1,1):
                    g.box(s*.18,-.05,.9,.14,.4,.12,'Limestone')


finishes()
masonry()
group('10  •  Θερμαϊκός and Όλυμπος')
gulf()
olympus()
group('11  •  Λευκός Πύργος')
ground()
white_tower()
galanolefki()
park()
umbrellas()
alexander()
royal_theatre()
macedonian_studies()
group('12  •  Λιμάνι and the seafront')
seafront()
limani()
fleet()
headlands()
group('13  •  The city')
centre()
agia_sofia()
rotonda()
upper_town()
traffic()
promenade()
street_lamps()
cafe(2.6,5.9,12.,5,2,'Cloth white')
cafe(-5.7,-10.4,-40.,3,2,'Cloth straw')
periptero(-.4,-37.6,10.)
periptero(3.,-2.2,30.)
finish()
