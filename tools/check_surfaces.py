"""Independent post-serialization audit of opaque triangle UV Jacobians.

Checks the on-disk GXP, not the per-generator reports. Texel mapping is
required on physically non-degenerate solids. Opacity charts, glass,
lights, water and screens have specialist shaders and are reported separately.
"""
from pathlib import Path
import argparse, json
import numpy as np
from prepare_scene import blocks, parse, xpress, file_sha


def audit(path):
    mesh=next((xpress(b,n) if n else b for name,b,n in blocks(path) if name=="campus.mesh"))
    batches=parse(mesh)
    total=skipped=problem=ignored=returns=surfaces=0
    fails=[]
    for b in batches:
        if b.flags & (1|2|8|16|32|131072):
            skipped+=len(b.t)
            continue
        surfaces+=1
        q=b.v[b.t].astype(np.float64)
        d=q[:,1:]-q[:,:1]
        # Use a determinant and Gram matrix, without importing the UV builder.
        u,v=d[:,0,:3],d[:,1,:3]
        gram=np.maximum((u*u).sum(1)*(v*v).sum(1)-(u*v).sum(1)**2,0)
        det=np.abs(np.linalg.det(d[:,:,6:8]))
        real=gram>(2.e-10)**2
        mask=real & (det<np.maximum(1.e-10,5.e-6*np.sqrt(gram)))
        bad=int(np.count_nonzero(mask))
        total+=int(real.sum())
        ignored+=len(real)-int(real.sum())
        problem+=bad
        if bad:fails.append(dict(batch=b.name,faults=bad))
        if b.flags&2048 and b.header[7].startswith(b"wall"):
            markers=q[:,:,8]<-1.5
            if np.any(markers.all(1)!=markers.any(1)):
                raise ValueError("incomplete return: "+b.name)
            returns+=int(markers.all(1).sum())
    print(path,"checked batches",surfaces,"nondegenerate opaque triangles",total,
          "collapsed charts",problem,"specialist triangles",skipped,
          "near-degenerate geometry",ignored,"separate plaster",returns)
    return dict(sha256=file_sha(path),opaque_batches=surfaces,checked_triangles=total,
                inactive_charts=problem,specialist_triangles=skipped,
                tiny_geometry_excluded=ignored,plaster_faces=returns,defects=fails)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scene",type=Path)
    p.add_argument("--before",type=Path)
    p.add_argument("--report",type=Path)
    args=p.parse_args()
    data={}
    if args.before:data["before"]=audit(args.before)
    current=data["after"]=audit(args.scene)
    if args.report:
        args.report.parent.mkdir(exist_ok=True,parents=True)
        args.report.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    if current["inactive_charts"] or current["plaster_faces"]!=3552 or current["checked_triangles"]<1000000:
        raise ValueError("missing or collapsed surface charts")
    print("PASS independent decoded triangle / UV checks")


if __name__=="__main__":main()
