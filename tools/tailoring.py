"""Re-cut the 34 fitted school covers at their measured support planes.

The original white ribbon was a flat polygon floating above the rounded
edges. Here the seam forms part of the top; the drape has continuous
arc-length UVs instead of a separate sideways projection on every pleat.
"""
import numpy as np
from detail_mesh import join, orient, replace, patch, ring_faces, unit, vertices


def perimeter():
    # Rounded rectangle: radius 46 mm, straight parts 361 and 559 mm.
    points=[];normal=[];coarse=[]
    for j,sign in enumerate(([1,1],[-1,1],[-1,-1],[1,-1])):
        center=np.array(sign)*[.1805,.2795]
        angle=np.linspace(j,j+1,6)*np.pi*.5
        for a in angle:
            coarse.append(len(points))
            points.append(center);normal.append([np.cos(a),np.sin(a)])
        dest=center.copy()
        dest[j%2]*=-1.
        for k in np.linspace(0.,1.,(24,36)[j%2])[1:-1]:
            points.append(center*(1-k)+dest*k)
            normal.append(normal[-1])
    return np.asarray(points),np.asarray(normal),np.asarray(coarse)


def covers(scene):
    deck={b.material:b for b in scene if b.name.startswith('CL8H · 08')}
    table=deck['deskCover']
    piping,hem=deck['deskPipe'],deck['deskHem']
    centers,normals,anchors=perimeter()
    uv0=centers+.046*normals
    ds=np.linalg.norm(uv0-np.roll(uv0,1,axis=0),axis=1)
    s=np.r_[0,np.cumsum(ds[1:])]
    angle=s*(2*np.pi/ds.sum())
    count=len(anchors)
    stitch=ring_faces(np.arange(count),np.arange(count)+count)
    sides=[];edges=[];skirts=[]
    for j,old in enumerate(table.v.reshape(34,224,10)):
        low,high=old[:,:3].min(0).astype(float),old[:,:3].max(0).astype(float)
        if not np.allclose(high-low,[.453,.033,.651],atol=.00001):
            raise ValueError('unexpected desk dimensions')
        reference=(low+high)*.5
        def ring(r,y,slant):
            xz=centers[anchors]+normals[anchors]*r
            p=reference+np.column_stack((xz[:,0],np.full(count,y),xz[:,1]))
            co,si=np.cos(np.radians(slant)),np.sin(np.radians(slant))
            n=np.column_stack((normals[anchors,0]*co,np.full(count,si),normals[anchors,1]*co))
            return vertices(p,n,p[:,::2]/.33)
        # Preserve the measured atlas charts on both planar faces.
        def atlas(f,top):
            plane=old[(old[:,8]>0)&(old[:,4]*(1 if top else -1)>.99)]
            st=np.column_stack((plane[:,[0,2]]-reference[::2],np.ones(len(plane))))
            uv=np.linalg.lstsq(st,plane[:,8:],rcond=None)[0]
            f[:,8:]=np.column_stack((f[:,[0,2]]-reference[::2],np.ones(len(f))))@uv
            if len(plane)!=16 or np.max(np.abs(st@uv-plane[:,8:]))>1.e-6:
                raise ValueError('non-planar cloth atlas')
            return f
        def cap(f):
            return orient(f,[[0,k,k+1] for k in range(1,len(f)-1)])
        inner=atlas(ring(.032,.0165,90),True)
        bound=atlas(ring(.0376,.0165,90),True)
        edges.append(orient(np.concatenate((inner,bound)),stitch))
        sides.append(cap(inner))
        profile=[bound,ring(.0415,.01563,62),ring(.0449,.0127,31),ring(.046,.0085,0),
                 ring(.046,-.0085,0),ring(.038,-.0165,-90)]
        for k,(a,b) in enumerate(zip(profile,profile[1:])):
            q=np.concatenate((a,b)).copy()
            q[:,8:]=0
            if k>=2:
                q[:,6:8]=np.column_stack((np.tile(s[anchors],2),-q[:,1]))/.33
            sides.append(orient(q,stitch))
        sides.append(cap(atlas(profile[-1],False)))

        # Flared warp with a separate weft at the hem. The short sides
        # are kept close to the table so paired desks never share a fold.
        phase=(j*2.3999632297)%(2*np.pi)
        lay=.71*np.sin(3*angle+phase)+.33*np.cos(7*angle-phase)
        vset=[]
        for t,h,roll in [(0.,-.0085,0.),(.42,-.0424,0.),(.94,-.0889,0.),
                         (1.,-.0932,.0009),(1.,-.0944,-.0005)]:
            fold=(.59*np.sin(17*angle+phase+.59*t+lay)+.27*np.cos(23*angle-.46*t+phase)
                  +.14*np.cos(10*angle+.71*phase))
            sag=t*t*(.0044*lay+.0023*fold+.0018*np.cos(4*angle+phase))
            d=roll+t*(.0058+(.003+.006*t)*fold)
            xz=uv0+normals*d[:,None]*[1.,.50]
            p=reference+np.column_stack((xz[:,0],h+sag,xz[:,1]))
            across=unit(np.roll(p,-1,axis=0)-np.roll(p,1,axis=0))
            n=np.cross([0.,1.,0.],across)
            n[:,1]=(-.65 if roll<0 else -.09 if roll>0 else .067*t+.082*t*fold)
            uv=np.column_stack((s,-h-sag))/.33+[.197*j,.362*j]
            v=vertices(p,n,uv)
            q=np.concatenate((v,v[:1]))
            q[-1,6]+=ds.sum()/.33
            vset.append(q)
        skirts.append(orient(np.concatenate(vset),patch(len(vset),len(s)+1)))
    replace(table,sides)
    replace(piping,edges)
    replace(hem,skirts)
    piping.header[7]=b'linen.jpg'
    piping.header[9:14]=[.467,.542,.613,.707,0.]
    # Same dyed cloth around the corner, not a second opaque dark plate.
    table.header[9:13]=[.183,.318,.565,.712]
    hem.header[9:13]=[.16,.267,.488,.761]
    return dict(fitted=len(skirts),seams=len(edges),fold_columns=len(s),hem_triangles=len(hem.t))
