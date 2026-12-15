"""Fit the seven wooden flower beds and replace faceted flower proxies.

The self-service library batch also contains *outdoor* planters. They are
not shelf geometry, despite sharing the same object and several materials.
"""
from collections import defaultdict
import numpy as np
from bindery import cut
from botany import unit, read_plant_variants
from garden import distance, paths

# Anchors surveyed on the supported v10 triangle soup, after garden.clear_garden.
# Each preserves the original bed's neighbourhood but clears the stepping stones.
SITES = np.array([[8., .150, -23.2], [51.923, .263, -29.323], [53.5, .230, -43.5],
                  [1.863, .230, -35.688], [30.333, .263, -44.284],
                  [13., .263, -43.3], [37.803, .263, -43.484]])
UP = np.array([0.,1.,0.])


def joined(parts):
    vertices, faces, idx = [], [], 0
    for v, t in parts:
        vertices.append(v)
        faces.append(t+idx)
        idx += len(v)
    return np.concatenate(vertices).astype("<f4"), np.concatenate(faces).astype("<u4")


def surface(parts, name, v):
    height, width = v.shape[:2]
    idx = np.arange(height*width).reshape(height,width)[:-1,:-1].ravel()[:,None,None]
    tri = idx+np.array([[0,1,width+1],[0,width+1,width]])
    parts[name].append((v.reshape(-1,10),tri.reshape(-1,3)))


def revolve(parts, name, site, profile, sides, phase, wood=False):
    """Radial profiles run from the foot up and inward over the lip."""
    phi = np.arange(sides+1)*2*np.pi/sides
    radial = np.stack([np.cos(phi),phi*0,-np.sin(phi)],axis=1)
    h, r = np.asarray(profile).T
    n = unit(np.stack([np.gradient(h),-np.gradient(r)],axis=1))
    v = np.zeros((len(h),sides+1,10))
    v[:,:,:3] = site+radial[None]*r[:,None,None]+UP*h[:,None,None]
    v[:,:,3:6] = n[:,None,:1]*radial+n[:,None,1:]*UP
    if wood:
        # Vertical staves, continuous grain. The metal hoops have their own
        # UV origin and share no coincident faces with the wood.
        v[:,:,6] = h[:,None]*1.8+phase
        v[:,:,7] = phi[None,:]*r.max()*1.42+phase
    else:
        v[:,:,6:8] = v[:,:,:3:2]*2.16+phase
    surface(parts,name,v)


def vessel(parts, site, phase):
    # The lower ring supports eight shrubs. Its soil, not empty air, now
    # meets the root collars. The upper tub has an inner lip and its own soil.
    for y0,y1,r in ((.00015,.116,1.014),(.09615,.522,.461)):
        revolve(parts,"gardenOak11",site,[(y0,r-.027),(y0+.004,r-.009),(y0+.012,r),
                (y1-.007,r),(y1-.001,r-.003),(y1,r-.008),(y1,r-.028),
                (y1-.004,r-.034),(y1-.02,r-.034)],72,phase,True)
        for y in ([y1-.055] if y1<.2 else [y0+.051,y1-.058]):
            revolve(parts,"gardenHoop11",site,[(y,r+.00015),(y+.002,r+.004),
                    (y+.024,r+.004),(y+.026,r+.00015)],72,phase)
    revolve(parts,"soil",site,[(.096,.980),(.096,.461)],72,phase)
    # Triangle fan at the upper soil centre (no zero-area quads at the pole).
    phi=np.arange(72)*np.pi/36
    v=np.zeros((73,10))
    v[1:,0],v[1:,2]=.427*np.cos(phi),-.427*np.sin(phi)
    v[:,:3]+=site+UP*.502
    v[:,4]=1
    v[:,6:8]=v[:,:3:2]*2.46
    i=np.arange(72)
    parts["soil"].append((v,np.stack([0*i,i+1,(i+1)%72+1],axis=1)))


def floral(parts, root, tip, radius, key, rng):
    """Real calyx-to-tip stem, and a curved five-petal scan; never face camera."""
    ray=unit(tip-root)
    ref=UP if abs(ray[1])<.94 else np.array([1.,0.,0.])
    x=unit(np.cross(ray,ref))
    z=np.cross(ray,x)
    # Four-sided stems: a close-up should still connect the bloom to a shoot.
    phi=np.arange(5)*np.pi/2
    n=np.cos(phi)[:,None]*x+np.sin(phi)[:,None]*z
    stem=np.zeros((2,5,10))
    stem[:,:,:3]=np.stack([root,tip])[:,None,:]+n*min(.0025,radius*.073)
    stem[:,:,3:6]=n
    stem[:,:,6]=np.linspace(0,.06,5)
    stem[1,:,7]=np.linalg.norm(tip-root)*2
    surface(parts,"pedicel11",stem)
    angle=rng.uniform(0.,6.283185)
    axis=unit(.78*ray+np.array([.24*np.sin(angle),.54,.24*np.cos(angle)]))
    x=unit(np.cross(axis,[np.cos(angle),0,np.sin(angle)]))
    z=np.cross(axis,x)
    u,v=np.meshgrid(np.linspace(-1.,1.,5),np.linspace(-1.,1.,5))
    bend=(u*u+v*v)*.224+u*v*.095
    a=np.zeros((5,5,10))
    a[:,:,:3]=tip+radius*(u[:,:,None]*x+v[:,:,None]*z+bend[:,:,None]*axis)
    a[:,:,3:6]=unit(axis-(u*.448+.095*v)[:,:,None]*x-(v*.448+.095*u)[:,:,None]*z)
    a[:,:,6]=(414+126*u)/1024.
    a[:,:,7]=(369+133*v)/1024.
    surface(parts,key,a)


def append_batches(scene,Batch,parts,prefix):
    # In linear colour, tint only the flower scan; leaves retain their real
    # spectrum. Materials use a common mip chain, including secondary rays.
    pigments={"roseVinca11":(1.66,.64,.37),"ivoryVinca11":(1.56,5.50,1.92),
              "coralVinca11":(1.79,1.64,.23),"botany11":(1.58,1.57,1.39)}
    solids={"gardenOak11":((.29,.129,.064),.64,.0,b"oak.jpg",8192),
            "gardenHoop11":((.186,.193,.191),.351,.68,b"",8192),
            "soil":((.111,.068,.039),.917,.0,b"",8192),
            "pedicel11":((.082,.173,.027),.828,.0,b"",0)}
    total=0
    for key, objects in parts.items():
        v,t=joined(objects)
        if key in pigments:
            rgb,rough,metal,texture,flags=pigments[key],.622,0.,b"shrub.png",1
        else:
            rgb,rough,metal,texture,flags=solids[key]
        h=[0,flags,len(v),len(t),len(t),(prefix+" · "+key).encode("utf8"),
           key.encode("ascii"),texture,b"",*rgb,rough,metal,1.,.33 if flags==1 else 0.,0.,.35,.33]
        scene.append(Batch(h,v,t))
        total+=len(t)
    return total


def planters(scene,Batch):
    rng=np.random.default_rng(110735)
    objects=[b for b in scene if b.name.startswith("31  ")]
    parts=defaultdict(list)
    centres=[]
    buds=0
    for b in objects:
        if b.material not in {"clay","red","yellow","wood"}:
            continue
        discard=b.v[b.t,2].min(1)>-49.
        pos=b.v[np.unique(b.t[discard]),:3]
        if b.material=="wood":
            centres=pos.reshape(-1,72,3).mean(1)[:,::2]
        else:
            buds+=len(pos.reshape(-1,60,3))
        cut(b,discard)
    if buds!=70 or len(centres)!=7 or np.linalg.norm(centres-SITES[:,::2],axis=1).max()>2.5:
        raise ValueError("outdoor planter inventory changed")
    scene[:]=[b for b in scene if len(b.t)]
    gap=distance(SITES[:,::2],paths(scene))
    if gap.min()<1.21:
        raise ValueError("planter too close to path")
    counts=np.zeros(7,int)
    for b in objects:
        if not b.material.startswith("bushCard"):
            continue
        for card in b.v.reshape(-1,4,10):
            root=card[:2,:3].mean(0)
            i=int(np.linalg.norm(centres-root[::2],axis=1).argmin())
            counts[i]+=1
            radial=(card[:,:3:2]-centres[i])
            radius=np.linalg.norm(radial,axis=1)[:,None]
            # Preserve the circlet and root orientation, but contain hanging
            # fronds between the timber tub and the nearest pedestrian edge.
            card[:,:3:2]=SITES[i,::2]+radial/radius*np.clip(.80+(radius-.78)*.80,.516,1.126)
            card[:,1]=SITES[i,1]+.093+(card[:,1]-root[1])*.94
    if not np.all(counts==128):
        raise ValueError("incomplete planter shrubs")
    p,n,uv,t=read_plant_variants()[1]
    for i,site in enumerate(SITES):
        vessel(parts,site,rng.random())
        for j in range(10):
            angle=2.399963*j+i*1.783+rng.uniform(-.11,.11)
            d=np.array([np.cos(angle),0,np.sin(angle)])
            point=site+UP*.498+d*(.31*np.sqrt((j+.64)/10.))
            height=rng.uniform(.255,.402)+.073*(1-j/9.)
            a=rng.random()*6.283185
            co,si=np.cos(a),np.sin(a)
            rot=np.array([[co,0,-si],[0,1,0],[si,0,co]])
            v=np.zeros((len(p),10))
            v[:,:3]=point+(p@rot)*(height/p[:,1].max())
            v[:,3:6]=n@rot
            v[:,6:8]=uv
            parts["botany11"].append((v,t))
            for k in range(4):
                phi=angle+k*2.39996
                tip=point+UP*(height*rng.uniform(.82,1.12))+.073*np.array([np.cos(phi),0,np.sin(phi)])
                root=v[np.argmin(np.linalg.norm(v[:,:3]-tip+UP*.059,axis=1)),:3]
                key=("roseVinca11","ivoryVinca11","coralVinca11")[(i+j//3)%3]
                floral(parts,root,tip,rng.uniform(.024,.038),key,rng)
    return {"beds":7,"relocated":int((np.linalg.norm(centres-SITES[:,::2],axis=1)>.02).sum()),
            "supported_shrubs":int(counts.sum()//16),"floating_proxies_replaced":buds,
            "rooted_plants":70,"extra_blooms":280,"min_path_distance_m":round(float(gap.min()),4),
            "triangles":append_batches(scene,Batch,parts,"31  室外花箱")}


def hedgerow_blooms(scene,Batch):
    """Anchor existing little garden flowers to the post-bend branch ribs."""
    rng=np.random.default_rng(110738)
    kinds={"flower":"roseVinca11","rustBloom":"coralVinca11","petal":"ivoryVinca11"}
    count=total=0
    for prefix in ("16  ","18  ","AT8 ","BA8 "):
        parts=defaultdict(list)
        groups=[b for b in scene if b.name.startswith(prefix)]
        old=[b for b in groups if b.material in kinds]
        if not old:
            continue
        ribs=np.concatenate([b.v.reshape(-1,9,10)[:,[4,7],:3].reshape(-1,3)
                             for b in groups if b.material.startswith("bushCard")])
        for b in old:
            for block in b.v.reshape(-1,50,10):
                origin=block[:,:3].mean(0)
                idx=np.argmin(np.sum((ribs-origin)**2,axis=1))
                root=ribs[idx].astype(float)
                shoot=unit(origin-root+UP*.051)
                tip=root+shoot*rng.uniform(.029,.082)
                floral(parts,root,tip,rng.uniform(.018,.034),kinds[b.material],rng)
                count+=1
        scene[:]=[b for b in scene if not (b.name.startswith(prefix) and b.material in kinds)]
        total+=append_batches(scene,Batch,parts,prefix+"花篱")
    return {"curved_blooms":count, "triangles":total}
