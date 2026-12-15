"""Join mouldings to the actual v10 classroom, after pairing and settling desks.

All dimensions are local to the fitted seat or table, not to a QA camera.
Keep the chair seat and the existing lower pedestal, collision flags and IDs.
"""
import numpy as np
from detail_mesh import bent_tube, join, orient, replace, ring_faces, subset, unit, vertices


def backrest():
    """Curved injection-moulded backrest with 15 through-vents.

    The old flat-ended reinforcing tubes crossed the slots. The two thick
    portions of this single shell now form the sockets, outside the apertures.
    The bottom of each socket is flat so the steel terminates against a face.
    """
    def surface(uv, side):
        u, v = uv.T
        t = np.abs(u)
        height = np.maximum(0., (v-.232)/.036)
        z = u*(.945+.19*v)
        # Draw in the outer corners instead of folding two hard facets.
        z -= np.sign(u)*np.maximum(0., (t-.173)/.023)**1.5 * (
             .013*height**2 + .005*np.maximum(0., (.02-v)/.02)**2)
        y = .1295+v + height*(.011*np.exp(-((t-.092)/.054)**2)
                               -.006*np.exp(-(t/.037)**2) - .008*(t/.196)**5)
        bow = .187+.146*v-.032*(u/.196)**2
        # Rear moulding dies away progressively at the crown. Keep the
        # visible vent walls clear of the thickened sockets at both ends.
        boss = np.clip((t-.124)/.021,0,1)*np.clip((.196-t)/.022,0,1)
        boss = boss*boss*(3-2*boss)
        boss *= 1-np.clip((v-.154)/.077,0,1)**1.7
        thick = .0105 + .0008*np.cos(v*14) + .041*boss
        x = -bow + .00525 - side*thick
        return np.column_stack((x,y,z))
    def skin(coords, side):
        uv = np.array(coords, dtype=float)
        p = surface(uv,side)
        du = surface(uv+[.00016,0],side)-surface(uv-[.00016,0],side)
        dv = surface(uv+[0,.00016],side)-surface(uv-[0,.00016],side)
        n = unit(np.cross(dv,du))*(1-2*side)
        return vertices(p,n,uv*[2.09,-2.09])
    # Sampled slots meet on identical boundaries, including vent jambs.
    # Keep the normal chart continuous around the concave shoulder.
    parts = []
    us = [-.124, -.044, .044, .124]
    vs = np.linspace(.014,.234,6)
    def boundary(l,r,a,b):
        # Four extrema and four intermediate points. The outer edges
        # are shared by adjacent cells; curvature follows the whole back.
        u,y=(l+r)*.5,(a+b)*.5
        return np.array([[r,a],[r,y],[r,b],[u,b],[l,b],[l,y],[l,a],[u,a]])
    def opening(u,v,w,r):
        d=r*np.sqrt(.5)
        return np.array([[w,-r],[w+d,-d],[w+r,0.],[w+d,d],[w,r],[0.,r],
                         [-w,r],[-w-d,d],[-w-r,0.],[-w-d,-d],[-w,-r],[0.,-r]])+[u,v]
    ids=np.arange(12)
    spans=[0,2,4,5,6,8,10,11,12]
    surround=[]
    for i,(j,k) in enumerate(zip(spans,spans[1:])):
        anchor=(i+1)%8 if i in (1,5) else i
        surround.append([i,(i+1)%8,8+(k if anchor==i else j)%12])
        surround.extend([[anchor,8+s,8+(s+1)%12] for s in range(j,k)])
    for col,(l,r) in enumerate(zip(us,us[1:])):
        for row,(a,b) in enumerate(zip(vs,vs[1:])):
            outer=boundary(l,r,a,b)
            mid=(a+b)*.5+(-.0034 if col==1 else .0020)
            half=(.5*(r-l)-.0117)*(1-.023*abs(row-2))
            hole=opening((l+r)*.5,mid,half,.00565)
            for side in (0,1):
                q=skin(hole,side)
                mesh=np.concatenate((skin(outer,side),q))
                parts.append(orient(mesh,surround))
            p0,p1=surface(hole,0),surface(hole,1)
            across=unit(p1-p0)
            edge=unit(np.roll(p0,-1,axis=0)-np.roll(p0,1,axis=0))
            inward=unit(np.cross(across,edge))
            if np.sum((p0-p0.mean(0))*inward)>0:inward=-inward
            strip=[]
            for p,sgn in [(p0,-1.),(p1,1.)]:
                strip.append(vertices(p,inward+sgn*across*.32,p[:,1:3]*2.09))
            parts.append(orient(np.concatenate(strip),ring_faces(ids,ids+12)))

    # Outside the slotted area, use curved shoulder and edge strips.
    xs = np.array(sorted(set([-.196,-.184,-.174,-.145,-.134,.134,.145,.174,.184,.196]+
                [x for l,r in zip(us,us[1:]) for x in (l,(l+r)*.5,r)])))
    ys = np.array(sorted(set([0.,.254,.268]+
                [y for a,b in zip(vs,vs[1:]) for y in (a,(a+b)*.5,b)])))
    def grid(x,y):
        uv = np.stack(np.meshgrid(x,y),axis=-1).reshape(-1,2)
        i=np.arange(len(x)*len(y)).reshape(len(y),len(x))[:-1,:-1].ravel()
        t=(i[:,None,None]+np.array([[0,1,len(x)+1],[0,len(x)+1,len(x)]])).reshape(-1,3)
        for side in (0,1):parts.append(orient(skin(uv,side),t))
    grid(xs,ys[ys<=vs[0]])
    grid(xs,ys[ys>=vs[-1]])
    for x in (xs[xs<=us[0]],xs[xs>=us[-1]]):
        grid(x,ys[(ys>=vs[0])&(ys<=vs[-1])])
    # Round over the exposed edges along the perimeter. The mounting
    # plane stays at 129.5 mm; no tongue projects into a metal post.
    for axis,sign,line in [(0,-1,ys),(0,1,ys),(1,-1,xs),(1,1,xs)]:
        extreme=sign*.196 if axis==0 else (.268 if sign>0 else 0.)
        uv=np.full((len(line),2),extreme)
        uv[:,1-axis]=line
        front=skin(uv,0);back=skin(uv,1)
        direction=np.zeros(3);direction[2-axis]=sign
        edge_profile=[]
        for mix,bulge in [(0,0.),(.29,1.),(.71,1.),(1.,0.)]:
            p=front[:,:3]*(1-mix)+back[:,:3]*mix
            offset=.00235*bulge if axis==0 or sign>0 else 0.
            edge_weight=np.ones((len(line),1));edge_weight[[0,-1]]=0
            d=direction+np.array([.52*(1.-2.*mix),0,0])
            edge_profile.append(vertices(p+direction*offset*edge_weight,d,p[:,1:3]*2.09))
        n=len(line)
        k=np.arange(n*4).reshape(4,n)[:-1,:-1].ravel()
        t=(k[:,None,None]+np.array([[0,n,1],[1,n,n+1]])).reshape(-1,3)
        parts.append(orient(np.concatenate(edge_profile),t))
    mesh=join(parts)
    # Close the moulding even where a cap and two radii meet. Validate
    # edge incidence on welded positions (UV seams are not cracks).
    from collections import Counter
    v,t=mesh
    idx=np.unique(v[:,:3],axis=0,return_inverse=True)[1].reshape(-1)[t]
    edges=Counter(map(tuple,np.stack((idx,np.roll(idx,-1,1)),axis=2).reshape(-1,2)))
    if not all(n==1 and edges[b,a]==1 for (a,b),n in edges.items()):
        raise ValueError("open or folded seat moulding")
    return mesh


def sole(size, height):
    """Tapered foot with a four-millimetre raised bumper and radiused corners."""
    hx,hz=np.asarray(size)*.5
    ring=[]
    for x,z,angle in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
        for deg in (angle,angle+45,angle+90):
            a=np.radians(deg)
            ring.append([x*(hx-.006)+.006*np.cos(a),z*(hz-.006)+.006*np.sin(a),
                         np.cos(a),np.sin(a)])
    ring=np.asarray(ring)
    count=len(ring)
    loop=[];faces=[]
    profile=[(0.,-.002,-.62),(.003,0.,0.),(height-.005,0.,.03),(height,-.003,.74)]
    for k,(y,taper,ny) in enumerate(profile):
        xz=ring[:,:2]+ring[:,2:]*taper
        xyz=np.column_stack((xz[:,0],np.full(count,y),xz[:,1]))
        nn=np.column_stack((ring[:,2],np.full(count,ny),ring[:,3]))
        loop.append(vertices(xyz,nn,np.column_stack((np.arange(count)*.027,np.full(count,y)))*3))
        if k:faces.append(ring_faces(np.arange(count)+(k-1)*count,np.arange(count)+k*count))
    for k,ny in ((0,-1), (3,1)):
        p=loop[k][:,:3]
        i=np.arange(1,count-1)
        faces.append(np.column_stack((i*0,i,i+1))+len(loop)*count)
        loop.append(vertices(p,[0,ny,0],p[:,:3:2]*4.))
    return orient(np.concatenate(loop),np.concatenate(faces))


def translate(mesh, shift):
    v,t=mesh
    q=v.copy()
    q[:,:3]+=shift
    return q,t


def frames(scene):
    deck={b.material:b for b in scene if b.name.startswith('CL8H · 08')}
    seats, tube_batch, rubber=(deck[k] for k in ['seatBlue','schoolTube','rubber'])
    v=seats.v.reshape(42,1188,10)
    centre=(v[:,:224,:3].min(1).astype(float)+v[:,:224,:3].max(1))*.5
    # Original back banks, their protruding plastic tubes and two exposed
    # post ends are replaced together. Keep all 42 seat pans, not proxies.
    back=backrest()
    seats.header[12]=.441
    pans=subset(seats,(seats.t[:,0]%1188)<224)
    replace(seats,[pans]+[translate(back,p) for p in centre])
    rails=tube_batch.v.reshape(42,840,10)
    shoes=rubber.v.reshape(42,276,10)
    ends=[sole([.056,.052],.0525),sole([.065,.047],.054)]
    fitted=[]
    new_steel=[]
    # The previous upright passed diagonally through the outer corner of
    # the seat pan. Turn below and behind it; approach the socket vertically.
    rail_shape=[(-.143,-.0301,.0134,0.)]
    for deg in (0,22.5,45,67.5,90):
        a=np.radians(deg)
        rail_shape.append((.188+.026*np.sin(a),-.0041-.026*np.cos(a),.0134,deg))
    rail_shape.extend([(.214,.023,.0134,90),(.212,.038,.0134,105),
                       (.195,.078,.0134,105),(.193,.094,.0134,90),(.193,.12933,.0134,90)])
    hanger=bent_tube([0.,0.,0.],[-1.,0.],rail_shape,10,2.2)
    crossing=0
    min_cap=1.
    for rail,pieces,p in zip(rails,shoes,centre):
        for side,foot,start in [(-1,0,0),(1,90,126),(-1,180,288),(1,228,546)]:
            # Recess each end to the inner wall of the rubber, not inside
            # a solid box. The top is 5-8 mm above the crest of the tube.
            bar=rail[start:start+42]
            last_x=bar[:,0].copy()
            for k,sgn in [(foot,1),(foot+24,-1)]:
                q=pieces[k:k+24,:3]
                lo,hi=q.min(0).astype(float),q.max(0).astype(float)
                center=(lo+hi)/2
                height=.0525 if foot<180 else .054
                sel=(last_x>last_x.mean()) if sgn>0 else (last_x<last_x.mean())
                if not sel.any() or abs(float(last_x[sel].mean())-center[0])>.011:
                    raise ValueError("detached or inverted pedestal")
                crossing+=int(bar[:,1].max()>hi[1])
                stop=center[0]-sgn*((hi[0]-lo[0])*.5+.000125)
                bar[sel,0]=stop
                clearance=lo[1]+height-float(bar[:,1].max())
                min_cap=min(min_cap,clearance)
                size=(hi-lo)[::2]
                key=(foot<180)
                if not np.allclose(size,[.056,.052] if key else [.065,.047],atol=6e-6):
                    raise ValueError("foot size changed")
                fitted.append(translate(ends[0 if key else 1],[center[0],lo[1]+.00004,center[2]]))
            if foot>=180:
                new_steel.append(translate(hanger,p+[0,0,side*.151]))
    keep=(tube_batch.t[:,0]%840)
    keep=~(((keep>=378)&(keep<546))|((keep>=636)&(keep<804)))
    replace(tube_batch,[subset(tube_batch,keep),*new_steel])
    # Height adjusters (two per desk) must not be removed with the old shoes.
    i=rubber.t[:,0]%276
    collars=subset(rubber,((i>=48)&(i<90))|((i>=138)&(i<180)))
    replace(rubber,[collars,*fitted])
    rubber.header[9:13]=[.058,.065,.078,.55]
    if crossing!=336 or len(fitted)!=336 or min_cap<.005:
        raise ValueError(f"rubber boot clearance: {len(fitted)} {crossing} {min_cap}")
    return dict(backs=len(centre), through_vents=len(centre)*15, mounted_posts=len(new_steel),
                back_triangles=len(back[1]), boots=len(fitted), protruding_ends_before=crossing,
                min_top_clearance_mm=round(float(min_cap)*1000,3), tube_to_boot_gap_mm=.125)
