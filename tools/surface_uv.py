"""Finish unwrapped caps/returns without changing positions or light charts.

The original 'wall' art contains windows, so some authors pinned edge faces
to one neutral texel. Give those faces an independent plaster material at
draw time, not a wall of windows lying horizontally. Retain the 24-vertex
box chart layout required by the building fit tests.
"""
import numpy as np


def areas(b):
    p=b.v[b.t,:3].astype(float)
    uv=b.v[b.t,6:8].astype(float)
    face=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    u,v=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
    area2=np.linalg.norm(face,axis=1)
    delta=np.abs(u[:,0]*v[:,1]-v[:,0]*u[:,1])
    bad=(area2>2.e-10)&(delta<np.maximum(1.e-10,area2*5.e-6))
    return bad,face,area2


def project(p,axis,timber=False):
    # Plank grain runs down the long direction of the stand. End faces
    # deliberately turn the grain; the former two-axis projection made
    # the upright returns sample a single stripe through the wood scan.
    cols=(2,2 if timber else 0,0)
    rows=(1,0 if timber else 2,1)
    scale=(1/2.30,1/1.28) if timber else (.74,.74)
    a,b=cols[axis],rows[axis]
    return np.column_stack((p[:,a]*scale[0],1+p[:,b]*(1 if axis==1 else -1)*scale[1]))


def finish_charts(scene):
    summary=dict(checked_batches=0,plaster_returns=0,wood_faces=0,prop_faces=0,
                 affected_area_m2=0.,repaired_triangles=0,remaining=0)
    excluded=1|2|8|16|32|131072  # opacity maps, lenses, water, screens
    for b in scene:
        if b.flags & excluded or not len(b.t):continue
        summary['checked_batches']+=1
        bad,faces,area=areas(b)
        timber=b.material in ('standTimber','standFascia')
        count=int(bad.sum())
        if not count and not timber:continue
        summary['repaired_triangles']+=count
        summary['affected_area_m2']+=float(.5*area[bad].sum())
        if b.flags&2048 and b.header[7].startswith(b'wall'):
            # A façade has independent UVs per quad. Only its deliberately
            # blank caps and short returns may be reassigned to plaster.
            used=np.unique(b.t[bad])
            if np.intersect1d(used,b.t[~bad]).size or (b.v[used,8]>0).any():
                raise ValueError("return overlaps elevation or baked chart: "+b.material)
            for i in range(3):
                ids=np.unique(b.t[bad&(np.argmax(np.abs(faces),axis=1)==i)])
                b.v[ids,6:8]=project(b.v[ids,:3].astype(float),i)
                b.v[ids,8:10]=[-2.,0.]  # unbaked, distinct draw range in the player
            summary['plaster_returns']+=count
        else:
            p=b.v[:,:3].astype(float)
            if timber:
                c,s=.935896824,.352274233
                p=(p+[29.,0.,-25.]) @ np.array([[c,0,s],[0,1,0],[-s,0,c]])
                tri=p[b.t]
                faces=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
                bad=area>2.e-10
                summary['wood_faces']+=int(bad.sum())
            else:
                summary['prop_faces']+=count
            # Duplicate only the affected chart seam. Positions, vertex
            # normals, light UVs, face order and material remain unchanged.
            groups=np.argmax(np.abs(faces),axis=1)
            t=b.t.copy()
            parts=[b.v];length=len(b.v)
            for i in range(3):
                sel=bad&(groups==i)
                if not np.any(sel):continue
                ids,idx=np.unique(b.t[sel],return_inverse=True)
                v=b.v[ids].copy()
                v[:,6:8]=project(p[ids],i,timber)
                t[sel]=idx.reshape(-1,3)+length
                length+=len(v)
                parts.append(v)
            used,remap=np.unique(t,return_inverse=True)
            v=np.concatenate(parts)[used]
            t=remap.reshape(-1,3).astype('<u4')
            if not np.array_equal(b.v[b.t,:6],v[t,:6]) or not np.array_equal(b.v[b.t,8:],v[t,8:]):
                raise ValueError("chart changed geometry: "+b.material)
            b.v,b.t=v,t
        left=int(areas(b)[0].sum())
        if left:raise ValueError(f"{b.material}: {left} collapsed UVs after projection")
    summary['affected_area_m2']=round(summary['affected_area_m2'],4)
    return summary
