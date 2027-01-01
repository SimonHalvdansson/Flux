"""Brick gables and the saddle roofs behind them in the Dutch canal towns.

All dimensions in house coordinates. The street is towards negative y.
"""
from civic import lathe, polygon


def spiegel(rechts):
    """Mirror a right half-outline, running from the foot to the crown."""
    return [(-rechts[0][0],rechts[0][1]), *rechts, *((-u,h) for u,h in rechts[:0:-1])]


def gevel(q, soort, w, z, rise, y, dik, muur, dek, *, step_width=1.8):
    """A stepped, bell, neck or spout gable. y is the front, z the eaves."""
    a = w/2
    if soort == 'trap':
        n = 5 if w > step_width else 4
        s = a/n
        polygon(q,spiegel([(a-s*k,z+rise*(k+t)/n+(.06 if t else .06*(k > 0)))
                           for k in range(n) for t in (0,1)]),y,dik,muur)
        for k in range(n):
            for t in (-1,1) if k < n-1 else (0,):
                q.block(t*(a-s*(k+.5)),y+dik/2,z+rise*(k+1)/n+.08,(s if t else 2*s)+.05,dik+.06,.04,dek)
        return
    if soort == 'klok':
        r = [(a,z),(a,z+.1*rise),(.9*a,z+.2*rise),(.7*a,z+.34*rise),(.52*a,z+.55*rise),
             (.42*a,z+.8*rise),(.42*a,z+.92*rise),(.2*a,z+1.06*rise)]
    elif soort == 'hals':
        r = [(a,z),(a,z+.08*rise),(.44*a,z+.1*rise),(.42*a,z+.98*rise),(.3*a,z+1.1*rise),(.04,z+1.2*rise)]
        # Carved stone shoulders return around the narrow neck. Recess the eye
        # of each scroll in a raised boss, on the street side of the house.
        shoulder = [(.39,.073),(.995,.073),(.995,.157),(.882,.165),(.74,.207),
                    (.615,.31),(.54,.435),(.544,.527),(.61,.562),(.65,.62),
                    (.635,.688),(.574,.73),(.39,.74)]
        for t in (-1,1):
            polygon(q,[(t*u*a,z+h*rise) for u,h in shoulder[::t]],y-.018,dik+.036,dek)
            if y < 0:
                u,h = t*.541*a,z+.63*rise
                q.tube((u,y-.015,h),(u,y-.05,h),.094*a,dek,n=8)
                q.tube((u,y-.047,h),(u,y-.055,h),.049*a,muur,n=6)
        q.block(0,y+dik/2,z+.98*rise,.98*a,dik+.083,.056,dek)
        if y < 0:
            h = z+1.2*rise
            lathe(q,0,y+dik/2,[(h,.058),(h+.05,.041),(h+.107,.07),(h+.193,.012)],dek,7)
    else:
        r = [(a,z),(a,z+.1*rise),(.2*a,z+.9*rise),(.2*a,z+1.12*rise)]
    polygon(q,spiegel(r),y,dik,muur)
    for (u,h),(U,H) in zip(r[1:],r[2:]):
        for t in (-1,1):
            q.tube((t*u,y,h),(t*U,y,H),.03,dek,n=4)
    q.block(0,y+dik/2,r[-1][1],2*r[-1][0]+.08,dik+.06,.045,dek)


def gabled_roof(q, style, w, length, z, rise, tiles, wall, stone, *, over=.04, step_width=1.8):
    """Seat both ends inside the brickwork, even where the facade pulls in."""
    a, b, depth = w/2, length/2, .16
    end = b-.65*depth
    for side in (-1,1):
        x, y = side*(a+over), side*end
        low = z-rise*over/a
        q.face([(x,-y,low),(x,y,low),(0,y,z+rise),(0,-y,z+rise)],tiles)
        # The curving silhouette can dip below the roof pitch. Close the end
        # with brick behind the carved stone, all the way to the ridge.
        q.face([(side*a,y,z),(-side*a,y,z),(0,y,z+rise)],wall)
    for front in (-b,b-depth):
        gevel(q,style,w,z,rise,front,depth,wall,stone,step_width=step_width)
