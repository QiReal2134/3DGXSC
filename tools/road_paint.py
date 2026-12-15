"""Thin road paint, trimmed to the original driveable perimeter at 20 mm.

Paint does not carry a player, block a ray or cast a shadow. The earlier
solids stood 22–40 mm above asphalt, including a centre line visible through
the gate's yellow box and across the stripes of the pedestrian crossings.
"""
import numpy as np
from detail_mesh import join, new_batch, orient, replace, subset, vertices
from context_city import boxes, separation

PAINT = 256|4096
LEVEL=.02092


def film(p):
    xz=np.asarray(p)
    v=vertices(np.column_stack((xz[:,0],np.full(len(xz),LEVEL),xz[:,1])),
               [0.,1.,0.],xz*.69)
    return orient(v,[[0,k,k+1] for k in range(1,len(p)-1)])


def gate():
    """A single non-overlapping union of borders and diagonal ribbons."""
    lo=np.array([73.033,35.844])
    hi=np.array([77.968,46.156])
    edge=.103
    parts=[]
    def rect(x0,z0,x1,z1):
        return np.array([[x0,z0],[x1,z0],[x1,z1],[x0,z1]],float)
    for x in [lo[0],hi[0]-edge]:
        parts.append(film(rect(x,lo[1],x+edge,hi[1])))
    for z in [lo[1],hi[1]-edge]:
        parts.append(film(rect(lo[0]+edge,z,hi[0]-edge,z+edge)))
    inner=rect(*(lo+edge),*(hi-edge))
    def clip(poly,axis,bound):
        if not len(poly):return []
        out=[];p=poly[-1];a=p@axis-bound
        for q in poly:
            b=q@axis-bound
            if (a<0)!=(b<0):out.append(p+(q-p)*(a/(a-b)))
            if b>=0:out.append(q)
            a=b;p=q
        return out
    def band(p,u,a,b):
        return clip(clip(p,u,a),-u,-b)
    axis0=np.array([1.,-1.]);axis1=np.array([1.,1.])
    gap=1.376
    radius=.078/np.sqrt(2)
    for j,axis in enumerate([axis0,axis1]):
        for i in range(-14,15):
            t=lo@axis+i*gap
            strip=band(inner,axis,t-radius,t+radius)
            if len(strip)<3:continue
            if j==0:
                parts.append(film(strip))
            else:
                for k in range(-14,15):
                    r=lo@axis0+k*gap
                    section=band(strip,axis0,r+radius,r+gap-radius)
                    if len(section)>=3:parts.append(film(section))
    return join(parts),rect(*lo,*hi)


def transfer(scene,Batch):
    materials={b.material:b for b in scene if b.name.startswith("01  ")}
    drive,original=materials["lane"],materials["pale"]
    hatch=next(b for b in scene if b.name.startswith("21  ") and b.material=="archAmber")
    t=drive.v[drive.t,:3][:,:,[0,2]].astype(float)
    u,v=(t[:,1]-t[:,0]),(t[:,2]-t[:,0])
    det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    def supported(xz):
        p=xz[:,None]-t[None,:,0]
        a=(v[:,1]*p[:,:,0]-v[:,0]*p[:,:,1])/det
        b=(u[:,0]*p[:,:,1]-u[:,1]*p[:,:,0])/det
        return np.all(np.any((a>=-.000005)&(b>=-.000005)&(a+b<=1.000005),axis=1))
    amber,outline=gate()
    curb=[];dashes=[];walk=[]
    for q,tris in boxes(original):
        xz=q[:4,:3:2].astype(float)
        h=q[:,1].min()
        if h>.12:curb.append((q,tris))
        elif h>.035:walk.append(xz)
        else:dashes.append(xz)
    if len(curb)!=9 or len(dashes)!=119 or len(walk)!=24 or not supported(outline):
        raise ValueError('unexpected road marking layout')
    if not all(map(supported,walk)):raise ValueError('zebra crossing outside lane')
    # Retire centre markings in actual openings, not only the identical
    # surface intersections. A dash between two zebra bars is also wrong.
    crossings=[]
    for q in np.array(walk).reshape(3,-1,2):
        l,h=q.min(0),q.max(0)
        crossings.append(np.array([l,[h[0],l[1]],h,[l[0],h[1]]]))
    valid=[q for q in dashes if supported(q) and
           all(separation(q,r)>.58 for r in crossings+[outline])]
    if len(valid)<98:raise ValueError('missing centre paint')
    replace(original,curb)
    total=len(hatch.v)
    replace(hatch,[subset(hatch,hatch.v[hatch.t,1].min(1)>.3)])
    if total-len(hatch.v)!=600:raise ValueError('gate/bollard split')
    title="01b  路面标线"
    scene.extend([new_batch(Batch,title,'schoolPaint',join(list(map(film,walk+valid))),
                            [.678,.661,.578],.712,PAINT,albedo='blacktop.jpg'),
                  new_batch(Batch,title,'schoolBox',amber,[.796,.477,.043],.636,
                            PAINT,albedo='blacktop.jpg')])
    return dict(centre_before=len(dashes),centre_after=len(valid),crossing_bars=len(walk),
                gate_triangles=len(amber[1]),clearance_mm=round((LEVEL-.02)*1000,3))
