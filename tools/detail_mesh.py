"""Small indexed parametric surfaces used by site furniture. Positions in metres."""
import numpy as np


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1.e-12)


def ring_faces(a, b):
    """Closed strips: each ring contains single, not repeated, end points."""
    a, b = np.asarray(a), np.asarray(b)
    if len(a) != len(b):
        raise ValueError("section vertex count")
    c, d = np.roll(b, -1), np.roll(a, -1)
    return np.stack((np.stack((a, b, c), 1), np.stack((a, c, d), 1)), 1).reshape(-1, 3)


def patch(rows, cols):
    a = np.arange(rows*cols).reshape(rows, cols)
    p = a[:-1, :-1].ravel()
    return (p[:, None, None]+np.array([[0, cols, cols+1], [0, cols+1, 1]])).reshape(-1, 3)


def vertices(p, n, uv=None):
    out = np.zeros((len(p), 10), dtype='<f4')
    out[:, :3], out[:, 3:6] = p, unit(np.asarray(n, dtype=float))
    out[:, 6:8] = uv if uv is not None else np.asarray(p)[:, :3:2]
    return out


def orient(v, t):
    """Match winding to smooth normals; never normalize a degenerate face."""
    t = np.array(t, dtype='<u4', copy=True).reshape(-1, 3)
    p = v[t, :3].astype(float)
    cross = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])
    if (np.linalg.norm(cross, axis=1) < 1e-10).any():
        raise ValueError("degenerate trim")
    flip = (cross * v[t, 3:6].sum(1)).sum(1) < 0.
    t[flip] = t[flip, ::-1]
    return v, t


def join(parts):
    positions, faces, count = [], [], 0
    for v, t in parts:
        positions.append(v)
        faces.append(t+count)
        count += len(v)
    return np.concatenate(positions).astype('<f4'), np.concatenate(faces).astype('<u4')


def solid_box(mid, size, basis=None, scale=1., offset=(0., 0.)):
    """Six independent charts. Repeat in metres, not in object coordinates."""
    b = np.eye(3) if basis is None else np.asarray(basis, float)
    h = np.asarray(size, float)*.5
    if h.min() < .00001:
        raise ValueError("empty box")
    rows = []
    for axis in range(3):
        a, c = (axis+1) % 3, (axis+2) % 3
        for sign in (-1, 1):
            n = b[axis]*sign
            p = np.array([mid+n*h[axis]+b[a]*i*h[a]+b[c]*j*h[c]
                          for i, j in [(-1,-1),(-1,1),(1,1),(1,-1)]])
            st = np.column_stack((p@b[a], -p@b[c]))*scale+offset
            rows.append(vertices(p, n, st))
    t = (np.arange(6)[:, None, None]*4+np.array([[0,1,2],[0,2,3]])).reshape(-1,3)
    return orient(np.concatenate(rows), t)


def tube(start, end, r0, r1=None, sides=10, caps=(True, True), repeat=1.):
    """Tapered enameled tube, with a separate normal chart at each end."""
    a, b = np.asarray(start, float), np.asarray(end, float)
    length = np.linalg.norm(b-a)
    if length < 1.e-5:
        raise ValueError("zero-length support")
    d = (b-a)/length
    t = unit(np.cross(d, [1.,0.,0.] if abs(d[0]) < .9 else [0.,1.,0.]))
    u = np.cross(d, t)
    r1 = r0 if r1 is None else r1
    theta = np.arange(sides+1) * (np.pi*2/sides)
    radial = np.cos(theta[:,None])*t + np.sin(theta[:,None])*u
    radial[-1] = radial[0]
    n = radial+d*((r0-r1)/length)
    vs, ts = [], [patch(2, sides+1)]
    for origin, r, h in ((a,r0,0.), (b,r1,length)):
        uv = np.column_stack((theta*(r0+r1)*.5, np.full_like(theta, h)))*repeat
        vs.append(vertices(origin+radial*r, n, uv))
    for cap, origin, r, normal in ((caps[0],a,r0,-d), (caps[1],b,r1,d)):
        if not cap:
            continue
        idx = np.arange(1, sides-1)
        ts.append(np.column_stack((idx*0, idx, idx+1))+sum(map(len,vs)))
        uv = np.column_stack((radial[:-1]@t, radial[:-1]@u))*r*repeat
        vs.append(vertices(origin+radial[:-1]*r, normal, uv))
    return orient(np.concatenate(vs), np.concatenate(ts))


def new_batch(Batch, title, key, mesh, tint, rough, flags, metal=0., emission=0.,
              albedo='', normal='', spec=.38, strength=0.):
    v, t = mesh
    label = (title+' · '+key).encode('utf8')
    if len(label) >= 96 or len(key) >= 40:
        raise ValueError("GXM7 label too long")
    h = [0, flags, len(v), len(t), len(t), label, key.encode('ascii'), albedo.encode('ascii'),
         normal.encode('ascii'), *tint, rough, metal, 1., 0., emission, spec, strength]
    return Batch(h, v, t)


def replace(batch, parts):
    batch.v, batch.t = join(parts)


def bent_tube(root, direction, sections, sides=10, repeat=1.):
    """Seamless roll-bent tube in the vertical plane of direction (XZ).

    Each section is (horizontal, vertical, radius, angle in degrees).
    Angles describe the tangent from horizontal toward vertical, allowing
    both straight collars and bends without overlapping cylinders.
    """
    base=np.asarray(root,dtype=float)
    front=np.array([direction[0],0.,direction[1]],float)
    up=np.array([0.,1.,0.])
    axis=np.cross(front,up)
    phi=np.arange(sides+1)*(2*np.pi/sides)
    vs,ts=[],[patch(len(sections),sides+1)]
    distance=0.
    caps=[]
    for j,(d,h,r,a) in enumerate(sections):
        p=base+d*front+h*up
        if j:distance+=np.linalg.norm(p-last)
        last=p
        co,si=np.cos(np.radians(a)),np.sin(np.radians(a))
        bend=co*up-si*front
        radial=np.cos(phi[:,None])*bend+np.sin(phi[:,None])*axis
        radial[-1]=radial[0]
        st=np.column_stack((phi*r,np.full(sides+1,distance)))*repeat
        vs.append(vertices(p+r*radial,radial,st))
        if j==0 or j==len(sections)-1:
            st=np.column_stack((np.cos(phi),np.sin(phi)))*r*repeat
            caps.append(vertices(p+r*radial[:-1],(co*front+si*up)*(-1 if not j else 1),st[:-1]))
    k=np.arange(1,sides-1)
    for cap in caps:
        ts.append(np.column_stack((k*0,k,k+1))+sum(map(len,vs)))
        vs.append(cap)
    return orient(np.concatenate(vs),np.concatenate(ts))


def subset(batch, mask):
    t = batch.t[mask]
    used, idx = np.unique(t, return_inverse=True)
    return batch.v[used], idx.reshape(-1, 3).astype('<u4')
