"""The streets beyond the first block, in camera-local metres.

These houses keep solid volumes, roof pitches, dormers and chimney stacks.
The more distant windows are a single pane each. A little aerial perspective
is baked into the materials to separate successive blocks at phone scale.
"""
from math import cos, hypot, sin, pi
from random import Random

from city_kit import city_bond, city_material, city_parts, roof_light, roof_trim
from hillside import C, S, color, grid_mesh, key, moments, surface, xyz


class District:
    def __init__(self, name, seed, haze, *, spaced_dormers=False, roof_course=None, clear=None):
        self.spaced_dormers = spaced_dormers
        self.roof_course = roof_course
        # Two depths. The air is clear up to the first and reaches the full haze at the second.
        self.clear = clear
        self.name = name
        self.rng = Random(seed)
        self.haze = haze
        self.mats = {}

    def finish(self, parts, x, d, z, rot=0):
        # Preserve the material indices and the original colours in the
        # studio. Only the light scattered along the line of sight changes.
        parts.slots = {self.tone(m): i for m, i in parts.slots.items()}
        return parts.draw(self.name, x, d, z, rot)

    def tone(self, name):
        if name in self.mats:
            return self.mats[name]
        mat = city_material(name).copy()
        if self.roof_course and name in ('tile','redtile','slate'):
            city_bond(mat,course=self.roof_course)
        mat.name = self.name + ' • ' + mat.name.removeprefix('Town • ')
        nt = mat.node_tree
        out = nt.nodes['Material Output'].inputs['Surface']
        aerial = nt.nodes.new('ShaderNodeMixShader')
        aerial.inputs[0].default_value = self.haze
        if self.clear:
            ahead = nt.nodes.new('ShaderNodeVectorMath')
            ahead.operation = 'DOT_PRODUCT'
            ahead.inputs[1].default_value = S, C, 0.
            nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'],ahead.inputs[0])
            air = nt.nodes.new('ShaderNodeMapRange')
            for socket, value in zip(air.inputs[1:5],(*self.clear,0.,self.haze)):
                socket.default_value = value
            nt.links.new(ahead.outputs['Value'],air.inputs[0])
            nt.links.new(air.outputs[0],aerial.inputs[0])
        sky = nt.nodes.new('ShaderNodeEmission')
        palette = dict(dawn='e9b8b7', day='bcd7f1', evening='efd2ba',
                       dusk='896c8a', night='2c3656')
        for frame, phase in moments:
            key(sky.inputs[0], 'default_value', color(palette[phase]), frame)
        nt.links.new(out.links[0].from_socket, aerial.inputs[1])
        nt.links.new(sky.outputs[0], aerial.inputs[2])
        nt.links.new(aerial.outputs[0], out)
        self.mats[name] = mat
        return mat

    def house(self, x, d, z, w, depth, h, floors, wall, roof, rot=0, *,
              style='gable', rise=None, bays=None, dormers=False, chimneys=1, trim='joinery',
              roof_detail=False, standing_seams=False, skylights=False):
        """Build a compact block. h is to the cornice, z is the street."""
        p = city_parts()
        r = self.rng
        s = h / floors
        a, b = w/2, depth/2
        bays = bays or max(2, round(w/(s*.82)))
        p.block(0, 0, h/2, w, depth, h, wall)
        p.block(0, 0, h-.03*s, w+.083*s, depth+.083*s, .074*s, trim)
        if floors >= 4:
            p.block(0, 0, 1.07*s, w+.055*s, depth+.055*s, .048*s, trim)
        panes = ('cool', 'smoke', 'cool', 'curtain', 'smoke', 'cool', 'amber', 'honey')

        def windows(side, span, count):
            pitch = span / count
            width = min(.46*pitch, .45*s)
            for j in range(floors):
                low, high = (j+.22)*s, (j+.77)*s
                for i in range(count):
                    u = (i+.5)*pitch - span/2
                    corners = [(u-width/2, low), (u+width/2, low),
                               (u+width/2, high), (u-width/2, high)]
                    if side:
                        vs = [(side*(a+.012*s), side*t, k) for t,k in corners]
                    else:
                        vs = [(t, -b-.012*s, k) for t,k in corners]
                    if self.haze < .2:
                        # A narrow light reveal on the two nearer rows.
                        surround = []
                        for j,(t,k) in enumerate(corners):
                            t += (-1 if j in (0,3) else 1)*.041*s
                            k += (-1 if j < 2 else 1)*.046*s
                            surround.append((side*(a+.006*s),side*t,k) if side else (t,-b-.006*s,k))
                        p.add(surround, [(0,1,2,3)], trim)
                    p.add(vs, [(0,1,2,3)], r.choice(panes))
        windows(0, w, bays)
        if abs(sin(rot)) > .13:
            windows(-1 if rot>0 else 1, depth, max(2,round(depth*bays/w)))

        rafter = rise if rise is not None else min(depth*.412, 1.06*s)
        e = h+.008*s
        ridge = e+rafter
        if style == 'front':
            p.add([(u,v,k) for v in (-b,b) for u,k in ((-a,e),(a,e),(0,ridge))],
                  [(0,1,2),(5,4,3)], wall)
            p.add([(u,v,k) for v in (-b-.04*s,b+.04*s)
                   for u,k in ((-a-.047*s,e),(a+.047*s,e),(0,ridge))],
                  [(0,2,5,3),(2,1,4,5)], roof)
            p.block(0,-b,e+.29*rafter,.34*s,.055*s,.365*rafter,r.choice(panes))
        elif style == 'terrace':
            # Keep the roof inside the parapet. The edge of a full-width
            # slab shares a plane with the stone and can bake black lines.
            p.block(0,0,e+.039*s,w-.16*s,depth-.16*s,.078*s,roof)
            for side in (-1,1):
                p.block(0,side*(b-.04*s),e+.103*s,w,.08*s,.206*s,'stone')
                p.block(side*(a-.04*s),0,e+.103*s,.08*s,depth-.16*s,.206*s,'stone')
            # A row of low planters on the sunny side of a glazed stair.
            p.block(-.11*a,.241*b,e+.181*s,.612*a,.47*b,.221*s,'zinc')
            for j in (-1,0,1):
                p.block((j*.191-.11)*a,.241*b,e+.297*s,.165*a,.396*b,.018*s,'cool')
                p.block(j*.457*a,-.586*b,e+.152*s,.371*a,.23*b,.157*s,'brick')
                p.block(j*.457*a,-.586*b,e+.254*s,.323*a,.183*b,.116*s,'739045')
            ridge = e+.089*s
        elif style == 'flat':
            p.block(0,0,e+.036*s,w,depth,.072*s,roof)
            if roof_detail:
                # Raised roof light, with a folded zinc curb and three glazed bays.
                u, v = -.175*a, .28*b
                p.block(u,v,e+.125*s,.621*a,.61*b,.185*s,'zinc')
                for j in (-1,0,1):
                    p.block(u+j*.191*a,v,e+.218*s,.168*a,.515*b,.014*s,'cool')
                for side in (-1,1):
                    p.block(0,side*(b-.04*s),e+.116*s,w,.08*s,.102*s,'stone')
                    p.block(side*(a-.04*s),0,e+.116*s,.08*s,depth-.16*s,.102*s,'stone')
            else:
                p.block(-.22*a,.28*b,e+.135*s,.65*a,.61*b,.254*s,'zinc')
            ridge = e+.082*s
        else:
            # Gables and hips share the two broad planes. The short ends
            # either close in masonry or turn into the sloping end roofs.
            ax = a+.04*s
            bx = b+.044*s
            end = ax-min(.86*bx,.82*ax) if style == 'hip' else ax
            corners = [(-ax,-bx,e),(ax,-bx,e),(ax,bx,e),(-ax,bx,e),
                       (-end,0,ridge),(end,0,ridge)]
            p.add(corners, [(0,1,5,4),(5,2,3,4)], roof)
            p.add(corners, [(1,2,5),(3,0,4)], roof if style == 'hip' else wall)
            if roof_detail:
                roof_trim(p,((e,2*ax,2*bx),(ridge,2*end,0.)),s,roof,
                          metal=standing_seams or roof in ('zinc','copper'))
            if dormers:
                n = max(1, round(bays*.66))
                room = 2*end if style == 'hip' else w
                # The trapezoid of a hipped roof has a much shorter ridge.
                # Keep a visible strip of tile between dormers. Draw the
                # original set of windows first to preserve the street plan.
                glass = [r.choice(panes) for _ in range(n)]
                if self.spaced_dormers:
                    n = min(n, max(1, round(room/(.78*s))))
                    width = min(.423*s, room/(1.57*n))
                else:
                    width = min(.39*s, room/(1.68*n))
                for j in range(n):
                    u = ((j+.5)/n-.5)*room
                    k = e+.52*rafter
                    p.block(u,-.46*b,k-.17*rafter,width,.57*b,.38*rafter,trim)
                    p.block(u,-.76*b,k-.16*rafter,.72*width,.05*b,.26*rafter,glass[j])
                    p.block(u,-.46*b,k+.024*rafter,width*1.17,.68*b,.056*s,'slate')
            elif skylights:
                # The outer edge of the sash must clear the hip at its
                # upper corners. Keep narrow roof planes to one opening.
                inside = ax-(ax-end)*(.46+.32*s/hypot(bx,rafter))-.28*s
                if inside>0:
                    for u in ((-.51*s,.51*s) if inside>.51*s else (0.,)):
                        roof_light(p,u,(-bx,e),(0,ridge),s)
        for i in range(chimneys):
            u = .54*a*(1 if i%2 else -1)
            v = r.uniform(-.27,.28)*b
            top = ridge+r.uniform(.10,.36)*s
            if roof_detail:
                # Keep the flues clear of dormers, skylights and one another.
                if chimneys>3:
                    u = 1.45*a*(i/(chimneys-1)-.5)
                elif i>=2:
                    u = -.76*a
                v = abs(v)+.08*b
                top = max(top,ridge+.32*s)
            p.block(u,v,(h+top)/2,.22*s,.255*s,top-h,'brick')
            p.block(u,v,top,.278*s,.303*s,.064*s,'stone')
            if roof_detail:
                p.block(u,v,top+.077*s,.165*s,.188*s,.101*s,'iron')
        self.finish(p,x,d,z,rot)

    def lantern(self, x, d, z, height, width, body, metal='copper', *, dome=False, rot=0):
        """An open lantern, above either a drum and dome or a slender belfry."""
        p = city_parts()
        h, r = height, width/2
        if dome:
            p.vertical(0,0,0,.565*h,r,body,n=20)
            for i in range(20):
                a = 2*pi*i/20
                p.vertical(r*cos(a),r*sin(a),.388*h,.545*h,.047*r,'stone',n=5)
            rings = [(.54,1.065),(.579,1.03),(.654,.942),(.725,.78),
                     (.786,.512),(.81,.241),(.823,.229)]
            for (a,u),(b,v) in zip(rings,rings[1:]):
                p.vertical(0,0,h*a,h*b,r*u,metal,r*v,n=20)
            for i in range(16):
                a = 2*pi*i/16
                for (u,v),(w,k) in zip(rings[1:],rings[2:]):
                    p.tube((r*v*cos(a),r*v*sin(a),h*u),
                           (r*k*cos(a),r*k*sin(a),h*w),.018*r,'bronze',n=4)
            top, cap, rad = .822*h, .913*h, .15*r
        else:
            p.block(0,0,.274*h,width,width,.548*h,body)
            for k in (.446,.548):
                p.block(0,0,k*h,width*1.12,width*1.12,.034*h,'stone')
            p.vertical(0,0,.561*h,.643*h,r*1.36,metal,r*.651,n=8)
            top, cap, rad = .641*h, .735*h, .56*r
        for i in range(8):
            a = pi*i/4
            p.vertical(rad*cos(a),rad*sin(a),top,cap,rad*.14,metal,n=5)
        p.vertical(0,0,top,cap,.42*rad,'honey')
        p.vertical(0,0,cap,cap+.02*h,1.45*rad,metal,1.22*rad,n=8)
        p.vertical(0,0,cap+.02*h,.981*h,1.22*rad,metal,rad*.092,n=8)
        p.vertical(0,0,.97*h,h,.09*rad,'bronze')
        self.finish(p,x,d,z,rot)

def ridge(name, seed, depth, crest, relief, haze, woods, *, trees=0):
    """Model the wooded slope behind the last streets. Return its ground height."""
    belt = District('Wooded ridge • '+name,seed,haze)
    rng = belt.rng
    earth = surface(name,woods[0],.88,texture=(woods[1],(.71,.89,1.51),.064))
    # The camera is far enough away to read the treeline as a succession
    # of small groups. Roll the skyline in several different wavelengths.
    phases = [rng.random()*2*pi for _ in range(5)]
    waves = tuple(zip((.145,.318,.754,1.528,3.807),(.65,.36,.18,.097,.044),phases))

    def height(x,d):
        roll = sum(s*cos(x*f+t) for f,s,t in waves)
        hill = .119*sin(.913*x-.631*d)+.081*cos(1.418*x+.783*d)
        return crest+relief*roll+hill-.061*(depth-d)**2-.41*max(0.,abs(depth-d)-6)**2

    def vertex(i,j):
        x,d = .141*i-69.09,depth-10+j*.625
        return xyz(x,d,height(x,d)+rng.uniform(-.092,.112))

    grid_mesh(belt.name,980,23,vertex,belt.tone(earth))
    if trees:
        planting = city_parts()
        for _ in range(trees):
            x = rng.uniform(-61,61)
            d = depth+rng.uniform(-5.7,.15)
            radius = rng.uniform(.22,.47)
            for j in range(rng.randint(2,6)):
                x += radius*rng.uniform(.59,1.35)
                d += rng.uniform(-.16,.16)
                h = radius*rng.uniform(.92,2.04)
                z = height(x,d)
                tip = z+h
                ring = [(x+radius*cos(a),d+radius*sin(a),tip-rng.uniform(.15,.51)*h)
                        for a in (i*2*pi/7 for i in range(7))]
                vs = [(x,d,z-h),(x,d,tip)]+ring
                fs = [(1,2+i,2+(i+1)%7) for i in range(7)]
                fs.extend((0,2+(i+1)%7,2+i) for i in range(7))
                planting.add(vs,fs,rng.choice(woods))
        planting.slots = {belt.tone(m): i for m,i in planting.slots.items()}
        ob = planting.draw(belt.name,0,0,0)
        ob.data.polygons.foreach_set('use_smooth',[True]*len(ob.data.polygons))
    return height
