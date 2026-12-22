"""Architectural details for the smaller-scale city sets. Camera-axis metres.

The helper functions append faces to a city_parts batch, including their
returns. Use flat panels only for the glass or a relief backed by masonry.
"""
from math import cos, sin, pi, sqrt
from random import Random

from city_kit import city_parts


def rings(b, rows, finish, caps=True):
    """Loft a run of equal-size polygons. Order each ring CCW from above."""
    n = len(rows[0])
    vs = [v for row in rows for v in row]
    faces = [(i, j, j+n, i+n) for start in range(0, len(vs)-n, n)
             for i in range(start,start+n) for j in (start+(i+1-start)%n,)]
    if caps:
        faces.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
    b.add(vs, faces, finish)


def lathe(b, x, y, profile, finish, sides=12, rot=0, *, stretch=1, caps=True):
    """Stack horizontal outlines described by absolute elevation and radius."""
    circle = [(cos(rot+i*2*pi/sides),stretch*sin(rot+i*2*pi/sides)) for i in range(sides)]
    rings(b, [[(x+u*r,y+v*r,z) for u,v in circle] for z,r in profile], finish, caps)


def polygon(b, points, y, thickness, finish):
    """A facade ornament. Supply a counterclockwise outline in X and Z."""
    vs = [(u,v,h) for v in (y,y+thickness) for u,h in points]
    n = len(points)
    faces = [tuple(range(n)),tuple(reversed(range(n,2*n)))]
    faces.extend((i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n))
    b.add(vs,faces,finish)


def archivolt(b, x, y, z, rx, rz, border, depth, finish, steps=10, start=0, stop=pi):
    """Round or segmental arch, from the spring line listed in z."""
    vs, faces = [], []
    for i in range(steps+1):
        a = start+(stop-start)*i/steps
        k = len(vs)
        vs.extend((x+(rx+r)*cos(a),y+d,z+(rz+r)*sin(a))
                  for r,d in [(0,0),(border,0),(border,depth),(0,depth)])
        if i:
            faces.extend((k-4+j,k-4+(j+1)%4,k+(j+1)%4,k+j) for j in range(4))
    faces.extend([(3,2,1,0),tuple(range(len(vs)-4,len(vs)))])
    b.add(vs,faces,finish)


def arch(b, x, y, bottom, w, h, rise, finish, steps=10):
    """A recessed pane in a wall with a solid backing."""
    z = bottom+h-rise
    profile = [(x-w*.5,bottom),(x+w*.5,bottom)]
    profile.extend((x+.5*w*cos(i*pi/steps),z+rise*sin(i*pi/steps)) for i in range(steps+1))
    b.add([(u,y,v) for u,v in profile], [tuple(range(len(profile)))], finish)


def frieze(b, x, y, rows, finish):
    """Loft rectangles for a hipped roof or a stepped projecting cornice."""
    rings(b, [[(x+u*w*.5,y+v*d*.5,z) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
              for z,w,d in rows],finish)


def ribbed_roof(b, x, y, eave, ridge, seams, finish, trim, width=.034):
    """Pitch two slopes between (z, length, depth) courses.

    The ribs share their edges with the roof. Keeping their undersides
    out of the texture bake avoids dark flecks on the narrow seams.
    """
    z,w,d = eave
    h,W,D = ridge
    sections = [(x-w/2,x-W/2,0.)]
    for u in seams:
        sections.extend([(u-width/2,u-width/2,0.),(u,u,width*.85),
                         (u+width/2,u+width/2,0.)])
    sections.append((x+w/2,x+W/2,0.))
    for s in (-1,1):
        face = (0,1,2,3) if s<0 else (3,2,1,0)
        for (u,U,a),(v,V,c) in zip(sections,sections[1:]):
            b.add([(u,y+s*d/2,z+a),(v,y+s*d/2,z+c),
                   (V,y+s*D/2,h+c),(U,y+s*D/2,h+a)],
                  [face], trim if a or c else finish)
        for u,_,lift in sections:
            if lift:
                for v,Z,sign in ((s*d/2,z,s),(s*D/2,h,-s)):
                    b.add([(u-width/2,y+v,Z),(u+width/2,y+v,Z),(u,y+v,Z+lift)],
                          [(0,1,2) if sign<0 else (2,1,0)],trim)
    ends = [[(x+s*length/2,y+t*depth/2,level)
             for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
            for level,length,depth in (eave,ridge)]
    b.add(ends[0]+ends[1],[(0,3,2,1),(4,5,6,7),(1,2,6,5),(3,0,4,7)],finish)


def palm_stem(palms, root, tilt, r):
    """Taper a feather palm, with a slight flare at each leaf scar."""
    def bark(t,w):
        x,d,z=root+tilt*t
        return [(x+w*r*cos(j*pi/4),d+w*r*sin(j*pi/4),z) for j in range(8)]
    base=bark(0,1.08)
    for i in range(11):
        t=.024+i*.063
        neck=bark(t,.979-.021*i)
        lip=bark(t+.019,1.103-.02*i)
        rings(palms,[base,neck],'Date palm',False)
        rings(palms,[neck,lip],'Dry frond',False)
        base=lip
    rings(palms,[base,bark(.726,.724)],'Date palm',False)


def strollers(label, seed, paths, palette, scale=.38, *, ground=None):
    """Pairs and small groups, clustered on the walk rather than the road.

    Paths supply the ground under each group centre in camera coordinates.
    For sloping paths, ground(x, d, z) can adjust it at each pair of feet.
    Body height varies relative to scale (the typical adult height).
    """
    b = city_parts()
    rng = Random(seed)
    for x,d,level,count in paths:
        a = rng.uniform(0,2*pi)
        for j in range(count):
            k = (j-(count-1)/2)*scale*.4
            u, v = x+k*cos(a), d+k*sin(a)
            z = level if ground is None else ground(u, v, level)
            h = scale*rng.uniform(.88,1.12)
            if j>=2: h *= rng.uniform(.64,1.)
            clothes = rng.choice(palette)
            pants = rng.choice(['293445','443b3a','4a595f','594236'])
            skin = rng.choice(['a36643','c1845a','ebad87','875644'])
            step = rng.uniform(.033,.09)*h
            for s in (-1,1):
                b.tube((u+s*step,v,z),(u+s*.027*h,v,z+.45*h),.041*h,pants,n=4)
            b.vertical(u,v,z+h*.388,z+h*.81,h*.108,clothes,h*.141,n=6)
            b.vertical(u,v,z+h*.81,z+h*.96,h*.061,skin,h*.085,n=6)
            b.vertical(u,v,z+h*.92,z+h,h*.095,rng.choice(['49342a','322a23','c9a279']),h*.067,n=6)
    return b.draw(label,0,0,0)


def tyre_offset(length):
    """Height of the bottom of the ten-sided tread above the car origin."""
    return (.369-.357*cos(pi/20))*length/4.54


def saloon(label, x, d, z, length, rotation, paint, *, taxi=False):
    """Small four-door saloon parked along the x axis. The nose points +x."""
    b = city_parts()
    k = length/4.54
    # Recessed, near upright rear window, a longer hood and rounded bumpers.
    def shell(sections, mat):
        rings(b,[[(k*(u+a*w),k*c*r,k*h) for a,c in
                  [(-1,-.73),(-.932,-1),(.926,-1),(1,-.72),
                   (1,.72),(.926,1),(-.932,1),(-1,.73)]]
                 for u,w,r,h in sections],mat)
    shell([(0,2.178,.86,.194),(0,2.27,.91,.579),(-.06,2.144,.895,.815),
           (-.167,2.021,.878,.891)],paint)
    shell([(-.24,1.59,.85,.872),(-.362,1.029,.71,1.416)],'cool')
    shell([(-.362,1.057,.735,1.407),(-.369,1.012,.709,1.498)],paint)
    for s in (-1,1):
        for v in (-1,1):
            b.tube((s*1.411*k,v*.699*k,.369*k),(s*1.411*k,v*.973*k,.369*k),
                   .357*k,'iron',n=10)
            b.tube((s*1.411*k,v*.962*k,.369*k),(s*1.411*k,v*.981*k,.369*k),
                   .219*k,'zinc',n=9)
            b.block(s*2.187*k,v*.566*k,.647*k,.118*k,.377*k,.158*k,
                    'b43020' if s<0 else 'opal')
        b.tube((-.227*k,.851*s*k,.837*k),(-.292*k,.722*s*k,1.458*k),.066*k,paint,n=4)
        b.block(1.004*k,s*.907*k,.966*k,.136*k,.239*k,.144*k,paint)
    b.block(2.234*k,0,.477*k,.093*k,.837*k,.162*k,'iron')
    if taxi:
        b.block(-.304*k,0,1.582*k,.395*k,.814*k,.216*k,'honey')
        for s in (-1,1):
            b.block(-.216*k,.913*s*k,.68*k,2.188*k,.019*k,.093*k,'iron')
    return b.draw(label,x,d,z,rotation)


def tricolour(label, x, d, z, width, palette, rot=0, *, vertical=False):
    """Striped cloth with a fixed hoist. Palette reads top-down or outwards."""
    cols, rows = 18, 9
    b = city_parts()
    vertices = []
    for i in range(cols+1):
        u = i/cols
        for j in range(rows+1):
            v = j/rows
            curl = sin(u*8.3+.692*v)+.26*sin(u*15.1-v*1.324)
            vertices.append((width*(.942+.024*curl)*u,.138*width*u*curl,
                             -width*(v*2/3+u*(.104+.082*curl))))
    for k,tint in enumerate(palette):
        faces = []
        for i in range(cols):
            for j in range(rows):
                if (i*len(palette)//cols if vertical else j*len(palette)//rows)==k:
                    t = i*(rows+1)+j
                    faces.append((t,t+1,t+rows+2,t+rows+1))
        used = sorted(set(v for quad in faces for v in quad))
        local = {v:i for i,v in enumerate(used)}
        b.add([vertices[i] for i in used],[tuple(local[k] for k in quad) for quad in faces],tint)
    ob = b.draw(label,x,d,z,rot)
    ob['breeze'] = 1.
    return ob

