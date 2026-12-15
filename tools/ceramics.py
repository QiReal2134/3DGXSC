"""Fit revolved ceramic shells and recessed soil to the actual cabinet tops."""
import numpy as np


def vessels(scene, Batch):
    pairs, soil = [], []
    for obj in scene:
        if not obj.name.startswith(("CL8H · 06", "CL8H · 07")):
            continue
        if obj.material=="potClay":
            pairs.extend(obj.v.reshape((-1,120,10)))
        if obj.material=="soil":
            soil.extend(obj.v.reshape((-1,60,10)))
    if len(soil)!=10 or len(pairs)!=len(soil):
        raise ValueError("expected ten pots in the teaching template")
    scene[:]=[b for b in scene if not (b.name.startswith(("CL8H · 06","CL8H · 07")) and
                                      b.material in {"potClay","soil"})]
    lathe = {
        "potClay":((.449,.142,.075),.724),
        "terracotta11":((.32,.084,.042),.641),
        "bisque11":((.584,.44,.30),.586),
        "soil":((.138,.091,.055),.919),
    }
    parts = {k:[] for k in lathe}
    imprints = []
    rng=np.random.default_rng(110864)
    sides = 48
    phi=np.arange(sides+1)*2*np.pi/sides
    radial=np.stack([np.cos(phi),np.zeros_like(phi),-np.sin(phi)],axis=-1)
    up=np.array([0.,1.,0.])
    for i,(old,top) in enumerate(zip(pairs,soil)):
        o=(old[:,:3].min(0)+old[:,:3].max(0))*.5
        if np.max(abs(o[::2]-(top[:,:3:2].min(0)+top[:,:3:2].max(0))*.5))>.001:
            raise ValueError("unpaired soil and planter")
        # The reference shell stood exactly 1 mm above its supporting shelf.
        o[1]=old[:,1].min()-.00086
        h,r=float(np.ptp(old[:,1])),float(np.ptp(old[:,0]))*.5
        name=("bisque11","potClay","terracotta11","potClay","terracotta11",
              "bisque11","potClay","terracotta11","potClay","terracotta11")[i]
        # y / h, r / R. Follow the foot inward, return over the rolled rim,
        # then descend the inside wall to the edge of the potting mix.
        profile=np.array([(0,.0),(0,.618),(.009,.648),(.037,.658),(.049,.657),
                          (.062,.681),(.077,.699),(.581,.852),(.766,.904),
                          (.788,.916),(.796,.958),(.804,.972),(.822,.982),
                          (.845,.983),(.853,.974),(.861,.983),(.958,.998),
                          (.981,1.),(.995,.992),(1.,.968),(.996,.935),
                          (.983,.914),(.965,.907),(.913,.898),(.886,.889)])
        # Every revolution shares its seam position; the two UVs differ.
        y, radius = profile[:,0]*h,profile[:,1]*r
        normal = np.stack([np.gradient(y),-np.gradient(radius)],axis=1)
        normal /= np.linalg.norm(normal,axis=1)[:,None]
        pts = np.zeros((len(y),sides+1,10),"<f4")
        pts[:,:,:3] = o+radial[None,:,:]*radius[:,None,None]+up*y[:,None,None]
        pts[:,:,3:6] = normal[:,None,:1]*radial+normal[:,None,1:]*up
        pts[:,:,6] = .13*i+phi[None,:]*r*1.46
        pts[:,:,7] = 1.-y[:,None]*1.46
        ids=np.arange(sides)
        def segment(j):
            a=ids+j*(sides+1)
            b=a+sides+1
            return np.stack([a,a+1,b+1],1),np.stack([a,b+1,b],1)
        faces=[]
        for j in range(len(y)-1):
            first, second = segment(j)
            if j:
                faces.append(first)
            faces.append(second)
        parts[name].append((pts.reshape(-1,10),np.concatenate(faces)))
        # Small height differences break the old perfectly planar pile of
        # soil. Lock the perimeter to the inside of the lip, use planar UVs.
        q=np.zeros((7,sides+1,10),"<f4")
        rr=np.linspace(0.,radius[-1],7)
        q[:,:,:3]=o+radial[None,:,:]*rr[:,None,None]+up*y[-1]
        q[1:-1,:sides,1]+=rng.uniform(-.0012,.0016,(5,sides))
        q[:,-1,1]=q[:,0,1]
        q[:,:,4]=1.
        q[:,:,6:8]=q[:,:,:3:2]*4.5
        faces=[]
        for j in range(6):
            first, second = segment(j)
            if j:
                faces.append(first[:,::-1])
            faces.append(second[:,::-1])
        parts["soil"].append((q.reshape(-1,10),np.concatenate(faces)))
        imprints.append(q[-1,:sides])
    tris=0
    for name,objects in parts.items():
        positions, indices=[],[]
        offset=0
        for v,t in objects:
            positions.append(v)
            indices.append(t+offset)
            offset+=len(v)
        v,t=np.concatenate(positions),np.concatenate(indices).astype("<u4")
        tris+=len(t)
        pigment,rough=lathe[name]
        hdr=[0,1048576|8192,len(v),len(t),len(t),
             ("CL8H · 07 柜顶花器 · "+name).encode("utf8"),name.encode("ascii"),
             b"",b"",*pigment,rough,0.,1.,0.,0.,.36,.22]
        scene.append(Batch(hdr,v,t))
    return imprints, tris
