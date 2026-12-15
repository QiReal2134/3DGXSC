"""Read-only linear QA for the street shadow and wet-film diagnostic passes.

G is the raster receiver, independent of ray output. R includes confidence
and a bit that is set only after an actual shadow test / wet reflection.
B is occlusion (lamps) or water coverage (film); NOT colour photography.
"""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image


def evaluate(root, names, mode):
    rows=[]
    for name in names:
        path=root/(name+".png")
        with Image.open(path) as image:
            r,g,b=np.asarray(image.convert("RGB")).transpose(2,0,1)
        mask=g>=254
        n=int(mask.sum())
        valid=mask & (r>=128)
        count=int(valid.sum())
        row=dict(name=name,width=int(g.shape[1]),height=int(g.shape[0]),
                 eligible=n,matched=count,fraction=count/n if n else None,
                 low=int((valid & (b<16)).sum()),high=int((valid & (b>=160)).sum()),
                 mean_blue=float(b[valid].mean()/255) if count else None,
                 sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        rows.append(row)
        print(mode,name,n,count,"--" if not n else f"{count/n:.2%}",row["low"],row["high"])
    totals={k:sum(row[k] for row in rows) for k in ("eligible","matched","low","high")}
    if not totals["eligible"]:raise ValueError(mode+": no eligible pixels")
    totals["fraction"]=totals["matched"]/totals["eligible"]
    print(mode,"total",totals)
    return {**totals,"views":rows}


def verify(result):
    for mode,data in result.items():
        # A receiver-free image is valid only for the specified dry indoor
        # control. Sparse distant geometry remains in the weighted total.
        for row in data["views"]:
            if row["name"]=="court":
                if row["eligible"]>128:raise ValueError(mode+": indoor control contaminated")
            elif row["eligible"]<256 or row["fraction"]<.70:
                raise ValueError(f"{mode}: insufficient ray data at {row['name']}")
        if data["fraction"]<.91 or data["low"]<.07*data["matched"] or data["high"]<.01*data["matched"]:
            raise ValueError(mode+": missing coverage, contrast, shelter or water variation")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("lamps",type=Path)
    p.add_argument("film",type=Path)
    p.add_argument("views",type=Path)
    p.add_argument("--report",type=Path,required=True)
    a=p.parse_args()
    names=[s.split()[0] for s in a.views.read_text("utf-8-sig").splitlines()
           if s.strip() and not s.lstrip().startswith("#")]
    if not names or len(set(names))!=len(names):raise ValueError("empty / duplicate view")
    data={m:evaluate(getattr(a,m),names,m) for m in ("lamps","film")}
    if any((x["width"],x["height"])!=(y["width"],y["height"])
           for x,y in zip(data["lamps"]["views"],data["film"]["views"])):
        raise ValueError("diagnostic resolution mismatch")
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")
    verify(data)
    print("PASS actual local shadow and rain-film operations sampled by visible receivers")
