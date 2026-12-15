"""Build close-up details in local prop frames after the desk spacing pass."""
from collections import defaultdict
import numpy as np
from satchel import CLOTH, sew

# Scene-linear colours. These remain multiplied by the PBR finishes selected
# in native/materials.hpp; the geometry provides true silhouettes and bevels.
PALETTE = {
    **CLOTH,
    "binding11":((.055,.098,.135),.68,0), "bookRule11":((.091,.165,.22),.78,0),
    "edgeInk11":((.42,.36,.26),.72,0), "labelFoil11":((.72,.55,.27),.305,.42),
    "vesselMint":((.201,.471,.443),.294,.095), "vesselIndigo":((.046,.091,.179),.315,.086),
    "vesselIvory":((.807,.771,.658),.324,.072), "vesselSteel":((.404,.434,.46),.271,.79),
    "vesselSeal":((.021,.025,.031),.595,0), "vesselLid":((.076,.084,.093),.32,.04),
    "pencilWood11":((.677,.415,.198),.587,0), "pencilLead11":((.019,.023,.031),.512,.06),
    "pencilBrass11":((.606,.505,.383),.287,.79), "pencilEraser11":((.61,.267,.215),.75,0)
}


class Details:
    def __init__(self):
        self.vertices = defaultdict(list)
        self.faces = defaultdict(list)
        self.count = defaultdict(int)

    def add(self, key, pos, normals, uv, faces):
        v = np.zeros((len(pos), 10), "<f4")
        v[:,:3],v[:,3:6],v[:,6:8] = pos,normals,uv
        self.vertices[key].append(v)
        self.faces[key].append(np.asarray(faces,dtype="<u4")+self.count[key])
        self.count[key] += len(v)

    def patch(self, key, o, u, v):
        n = np.cross(u,v)
        normal = n/np.linalg.norm(n)
        self.add(key, [o,o+u,o+u+v,o+v], normal,
                 np.array([[0,0],[1,0],[1,1],[0,1]])*[np.linalg.norm(u),np.linalg.norm(v)],
                 [(0,1,2),(0,2,3)])

    def band(self, key, o, axis, radial, start, end, sides, ridges=0.):
        """A tapered segment with UV seam and continuous radial normals."""
        y0, r0 = start
        y1, r1 = end
        a = np.linspace(0,np.pi*2,sides+1)
        ortho = np.cross(axis,radial)
        circle = np.cos(a)[:,None]*radial+np.sin(a)[:,None]*ortho
        profile = 1-ridges*(1+np.cos(a[:,None]*(sides//2)))*.5
        normal = circle*(y1-y0)+axis*(r0-r1)
        normal /= np.maximum(1.e-8,np.linalg.norm(normal,axis=1)[:,None])
        pts = np.concatenate([o+axis*y+circle*profile*r for y,r in (start,end)])
        uv = np.concatenate([np.column_stack((a*max(r0,r1),np.full_like(a,y))) for y in (y0,y1)])
        k = sides+1
        tris = []
        for i in range(sides):
            if r0>0:
                tris.append((i,i+1,i+k+1))
            if r1>0:
                tris.append((i,i+k+1,i+k))
        self.add(key, pts, np.tile(normal,(2,1)), uv, tris)

    def bottle(self, origin, h, body):
        # Closed, rounded base, two millimetre foot, a brushed collar, dark
        # gasket and hand-grip ridges. The maximum radius is still 37 mm.
        cap = "vesselLid"
        seal = "vesselSeal"
        band = "vesselSteel"
        path = [(0,0,seal),(0,.031,seal),(.0018,.033,seal),(.0038,.034,band),
                (.006,.0354,body),(.009,.036,body),(h-.019,.036,body),
                (h-.013,.0354,body),(h-.009,.0342,body),(h-.005,.0318,band),
                (h-.003,.0318,seal),(h-.001,.035,seal),(h,.0362,band),
                (h+.003,.0368,cap),(h+.006,.037,cap),(h+.026,.037,cap),
                (h+.028,.0367,cap),(h+.031,.035,cap),(h+.033,.032,cap),
                (h+.034,.029,band),(h+.034,.027,cap),(h+.032,.025,cap),
                (h+.032,0,cap)]
        for i,(start,end) in enumerate(zip(path,path[1:])):
            self.band(end[2],origin,np.array([0,1,0]),np.array([1,0,0]),
                      start[:2],end[:2],48,.018 if i==14 else 0)

    def book(self, obj):
        cover,label = obj["cover"],obj["label"]
        # The chart is 264 mm high by 199 mm wide. Do not assume the book
        # is axis-aligned: both the user-facing label and spine follow yaw.
        p = cover[4:8,:3].astype(float)
        u = p[3]-p[0]
        v = p[1]-p[0]
        u /= np.linalg.norm(u)
        v /= np.linalg.norm(v)
        up = np.array([0.,1.,0.])
        origin = p[0]+up*.00008
        self.patch("binding11",origin,u*.0124,v*.264)
        self.patch("labelFoil11",origin+.015*u,u*.00081,v*.264)
        self.patch("binding11",origin-u*.00006-up*.02098,up*.02098,v*.264)
        for j in (.019,.025,.232,.238):
            self.patch("labelFoil11",origin+v*j-u*.00012-up*.018,up*.015,v*.0025)
        c = label[:,:3].mean(0).astype(float)
        c[1] = label[:,1].max()+.000042
        for a in (-1,1):
            self.patch("bookRule11",c+u*(a*.057)-v*.015,u*.00068,v*.030)
            self.patch("bookRule11",c-u*.057+v*(a*.015),u*.114,v*.00071)
        for j in (-.005,.005):
            self.patch("bookRule11",c-u*.035+v*j,u*.083,v*.00053)
            self.patch("bookRule11",c-u*.049+v*(j-.0025),u*.008,v*.004)
        # Separate deckled fore-edge rulings, below the cover overhang.
        a = obj["pages"][4,:3].astype(float)+u*.19608
        for j in range(1,8):
            self.patch("edgeInk11",a-up*(j*.00214),v*.260,up*.00028)

    def pencil(self, part, ink):
        # Keep the actual shaft inside the old footprint: shave the end back
        # before adding a 13 mm tip, and reserve space for the ferrule/eraser.
        pts = part[:24,:3].reshape(6,4,3)
        start = pts[:,0,:].mean(0).astype(float)
        end = pts[:,3,:].mean(0).astype(float)
        axis = end-start
        length = np.linalg.norm(axis)
        if not .13 < length < .16:
            raise ValueError("pen length")
        axis /= length
        radial = (pts[0,0]-start)
        radial /= np.linalg.norm(radial)
        span = (part[:,:3]-start)@axis
        u = np.clip((span-.0001)/(length-.0002),0,1)
        front,back = (.009,.013) if ink else (.014,.017)
        part[:,:3] += axis*(front*(1-u)-back*u)[:,None]
        point = "pencilLead11"
        metal = "pencilBrass11"
        self.band(point,start,axis,radial,(0,0),(.003,.0011),6)
        self.band(metal if ink else "pencilWood11",start,axis,radial,(.003,.0011),(front,.0042),6)
        self.band(metal,start,axis,radial,(length-back,.0042),(length-.006,.0042),6)
        self.band(point if ink else "pencilEraser11",start,axis,radial,(length-.006,.0042),(length,.0037),6)
        self.band(point if ink else "pencilEraser11",start,axis,radial,(length,.0037),(length,0),6)

    def batches(self, Batch):
        for name, vv in self.vertices.items():
            v, t = np.concatenate(vv), np.concatenate(self.faces[name])
            color,rough,metal = PALETTE[name]
            solid = name.startswith(("vessel","pencil")) or name in {"schoolBag","schoolBagB","bagPetrol","bagHeather"}
            header = [0,1048576|(8192 if solid else 4096),len(v),len(t),len(t),
                      ("CL8H · 08 课桌用品 · "+name).encode("utf8"),name.encode("ascii"),
                      b"",b"",*color,rough,metal,1.,0.,0.,.39,.21]
            yield Batch(header,v,t)


def detail(scene, stacks, Batch):
    result = Details()
    for stack in stacks.values():
        for obj in stack.values():
            result.book(obj)
    bodies = next(b for b in scene if b.name.startswith("CL8H · 08") and b.material=="schoolBag")
    for index,body in enumerate(bodies.v.reshape(6,258,10)):
        base = body[:168,:3].astype(float)
        centre = (base.min(0)+base.max(0))*.5
        centre[1] = base[:,1].min()
        sew(result,centre,index)
    scene[:] = [b for b in scene if not (b.name.startswith("CL8H · 08") and b.material in {"schoolBag","schoolBagB"})]
    bottles = pens = 0
    colors = {"bottle":"vesselMint","sheet":"vesselIvory","felt":"vesselIndigo","schoolMetal":"vesselSteel"}
    for b in scene:
        if not b.name.startswith("CL8H · 08"):
            continue
        if b.material in {"pencil","classInk"}:
            for part in b.v.reshape((-1,36,10)):
                result.pencil(part,b.material=="classInk")
                pens += 1
            continue
        if b.material not in {*colors,"sash"}:
            continue
        if len(b.v)%24:
            continue
        parts = b.v.reshape(-1,24,10)
        cyl = (parts[:,:,1].min(1)>6.242)&(np.ptp(parts[:,:,1],axis=1)>.025)
        if not cyl.any():
            continue
        if b.material!="sash":
            for cup in parts[cyl].reshape((-1,72,10)):
                origin = (cup[:,:3].max(0)+cup[:,:3].min(0))*.5
                origin[1] = cup[:,1].min()
                result.bottle(origin.astype(float),float(np.ptp(cup[:,1])),colors[b.material])
                bottles += 1
        keep = ~cyl[b.t[:,0]//24]
        used, inverse = np.unique(b.t[keep], return_inverse=True)
        b.v = b.v[used]
        b.t = inverse.reshape((-1,3)).astype("<u4")
        if b.material=="sheet":
            b.header[13] = 0.  # paper labels, not the old shared metallic cup
    if bottles!=6 or pens!=21:
        raise ValueError("missing classroom stationery")
    scene[:] = [b for b in scene if len(b.t)]
    added = list(result.batches(Batch))
    scene.extend(added)
    return {"sewn_satchels":6,"vessels":bottles,"pens":pens,"finishes":len(added),"triangles":sum(len(b.t) for b in added)}
