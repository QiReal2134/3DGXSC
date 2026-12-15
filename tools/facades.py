"""Depth and chart registration for the off-campus apartment and venue façades."""
import numpy as np
from context_city import boxes, basis


def box_like(ref, origin, axes, x, z, y, w, d, h):
    """A new box in a measured local frame, using the existing vertex layout."""
    if min(w,d,h) <= 0:
        raise ValueError("empty architectural trim")
    q = ref.copy()
    # In GXM7 the first face goes (+x,-z), (+x,+z), (-x,+z), (-x,-z).
    signs = np.where((ref[:,:3:2]-ref[:4,:3:2].astype(float).mean(0)) @ basis(ref).T>0,1.,-1.)
    u, v = -signs[:,1], signs[:,0]
    q[:,:3:2] = origin + np.column_stack((z+v*d/2,-x-u*w/2)) @ axes
    high = ref[:,1] > ref[:8,1].mean()
    q[:,1] = y+h*high
    for start, normal in zip(range(0,24,4),[(0,-1,0),(0,1,0),(-1,0,0),(0,0,1),(1,0,0),(0,0,-1)]):
        face = q[start:start+4]
        nx,ny,nz = normal
        face[:,3:6] = [0,ny,0]
        face[:,3:6:2] = nz*axes[0]-nx*axes[1]
        p = face[:,:3]
        face[:,6] = (p[:,0] if ny else p[:,0]*face[0,5]-p[:,2]*face[0,3])/2.8
        face[:,7] = 1+(p[:,2] if ny else -p[:,1])/2.8
    return q


def append_boxes(batch, additions):
    if not additions:
        return
    offsets = len(batch.v)+np.arange(len(additions),dtype="<u4")[:,None,None]*24
    faces = offsets+batch.t[None,:12,:]
    batch.v = np.concatenate([batch.v,*additions])
    batch.t = np.concatenate([batch.t,faces.reshape(-1,3)])


def register_charts(scene):
    """A whole number of bays per façade, even on the 20° sports axis.

    Don't project the window print onto the 95 mm returns, or split rooms
    at corners. The Y channel of the unused light UV holds an elevation ID
    shared by DXR and raster. X remains negative, i.e. never a baked chart.
    """
    seed = 0
    for b in scene:
        if not b.name.startswith(("ENV 03","ENV 04","ENV 05")) or not b.header[7].startswith(b"wall"):
            continue
        for q,_ in boxes(b):
            if np.any(q[:,8]>0):
                raise ValueError("do not overwrite a light chart")
            q[:,6:8] = [.006,.006]
            for face in q[8:].reshape(4,4,10):
                n = face[0,3:6]
                s = face[:,0].astype(float)*n[2]-face[:,2].astype(float)*n[0]
                width = np.ptp(s)
                if width < 2.4:
                    continue
                modules = 4 if b.material.startswith("citySide") else round(width/3.1)
                face[:,6] = (s-s.min())/width*(modules*.25)
                face[:,7] = 1.-face[:,1]/12.4
                seed += 1
                face[:,9] = seed/1024
    if not 0 < seed < 1024:
        raise ValueError("invalid city elevation count")
    return seed


def balconies(scene, homes):
    """Set glazing back from projecting ends. The old 6.17 m glazing box
    protruded directly through its own floor edges and cheek walls."""
    target = {k:next(b for b in scene if b.name.startswith(k) and b.material=="cityPale")
              for k in ("ENV 03","ENV 04")}
    extra = {k:[] for k in target}
    bays = ledges = shades = 0
    for index, home in enumerate(homes[:21]):
        group = "ENV 03" if index<9 else "ENV 04"
        core = home[0][0]
        origin = core[:4,:3:2].astype(float).mean(0)
        axes = basis(core)
        height = core[:,1].max()
        floors = round(height/3.1)
        depth, width = np.linalg.norm(np.diff(core[:3,:3:2].astype(float),axis=0),axis=1)
        back = depth/2
        slabs, faces = {}, {}
        for q,_ in home:
            coords = (q[:4,:3:2]-origin) @ axes.T
            d,w = np.ptp(coords,axis=0)
            z,x = coords.mean(0)
            sign, side = int(np.sign(z)), int(np.sign(-x))
            if abs(w-6.17)<.001 and abs(d-1.39)<.001:
                faces[sign,side] = q
            if abs(w-6.31)<.001 and abs(d-.269)<.001:
                j = round((q[:,1].min()+.143)/3.1)
                slabs[sign,side,j] = q
        if len(faces)!=4:
            raise ValueError("missing apartment returns")
        for (sign,side),panel in faces.items():
            x = (width/2-3.29)*side
            # Start beyond the corner pilasters (+.2265 m) and stop just
            # under the coping. Matching the coping datum exactly would
            # leave two coincident faces at the top of every bay.
            panel[:] = box_like(core,origin,axes,x,sign*(back+.547),0.,5.978,.637,height-.241)
            bays += 1
            for j in range(floors):
                # Match the painted reveal: the sill runs from 0.56 to 0.76 m
                # on each 3.1 m chart. Preserve the top coping and side posts.
                slab = box_like(core,origin,axes,x,sign*(back+1.2045),j*3.1+.551,5.976,.677,.193)
                if (sign,side,j) in slabs:
                    slabs[sign,side,j][:] = slab
                else:
                    extra[group].append(slab)
                ledges += 1
        # Thin centre-bay hoods stop at the two balcony cheek walls. If a
        # building has a service riser, the canopy also breaks around it.
        end = width/2-6.515
        ranges = [(-end,-1.078),(1.078,end)] if width>24 else [(-end,end)]
        for left,right in ranges:
            for j in range(1,floors):
                for sign in (-1,1):
                    out = .24 if sign<0 or floors<10 else .372
                    extra[group].append(box_like(core,origin,axes,(left+right)/2,
                        sign*(back+.082+out/2),3.1*j-.158,right-left,out,.133))
                    shades += 1
    for key in target:
        append_boxes(target[key],extra[key])
    return dict(recessed_bays=bays, balcony_sills=ledges, sun_hoods=shades,
                registered_faces=register_charts(scene))


def venue(scene):
    """Finish the rear and ends of the low-rise block visible above the pitch.

    Follow the existing 3.99 m levels. Actual glass, mullions and cast sills
    occupy separate planes; keep them inside the roof clearance.
    """
    table = {b.material:b for b in scene if b.name.startswith("ENV 02")}
    core = table["artClad"].v[:24]
    origin = core[:4,:3:2].astype(float).mean(0)
    axes = basis(core)
    depth,width = np.linalg.norm(np.diff(core[:3,:3:2].astype(float),axis=0),axis=1)
    extra = {k:[] for k in ("artGlass","artCast","dark","artRed")}
    for side, count, span in [(0,10,4.572),(-1,3,4.13),(1,3,4.13)]:
        a = axes if side==0 else np.array([-side*axes[1],side*axes[0]])
        distance = (depth if side==0 else width)/2
        def piece(k,x,z,y,w,d,h):
            extra[k].append(box_like(core, origin, a, x, distance+z+d/2, y, w,d,h))
        for j in range(4):
            base = 1.10+j*3.99
            for i in range(count):
                x = (i-(count-1)/2)*span
                half = 1.842 if not side else 1.49
                piece("artGlass",x,.001,base,half*2,.052,2.303)
                piece("artCast",x,.001,base-.109,half*2+.24,.337,.106)
                piece("artCast",x,.001,base+2.306,half*2+.34,.397,.114)
                for dx in (-half,-half/3,half/3,half):
                    piece("dark",x+dx,.054,base,.071,.075,2.303)
                for dx in (-half*2/3,0,half*2/3):
                    piece("dark",x+dx,.054,base+1.738,2*half/3-.073,.064,.062)
                if i%3==0:
                    piece("artRed",x+half+.117,.001,base,.104,.49,2.302)
    for key in extra:
        append_boxes(table[key],extra[key])
    return len(extra["artGlass"])
