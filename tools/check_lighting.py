"""Regression gate for --inspect-dxr PNGs (NumPy and Pillow, no image edits).

R = depth/normal reconstruction confidence, G = eligible foreground coverage,
B = reconstructed occlusion. Black sky/grass/people/water and mixed MSAA edges
are not used as a denominator. A success log or enabled device is not a pass.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image


def inspect(folder, names):
    rows = []
    for name in names:
        path = folder/(name+".png")
        with Image.open(path) as image:
            pixels = np.asarray(image.convert("RGB"))
            r, g, b = pixels.transpose((2, 0, 1))
            eligible = g >= 254
            n = int(eligible.sum())
            if n < 256:
                raise ValueError(f"{name}: not enough eligible surface pixels ({n})")
            valid = int((r[eligible] >= 128).sum())
            rows.append(dict(name=name, width=image.width, height=image.height,
                             eligible=n, matched=valid, fraction=valid/n,
                             mean_confidence=float(r[eligible].mean()/255),
                             mean_occlusion=float(b[eligible].mean()/255),
                             sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    if len(rows) == 0 or len(set(names)) != len(rows):
        raise ValueError("missing views or duplicate names")
    result = dict(views=rows, eligible=sum(r["eligible"] for r in rows),
                  matched=sum(r["matched"] for r in rows))
    result["fraction"] = result["matched"]/result["eligible"]
    result["minimum"] = min(r["fraction"] for r in rows)
    return result


def paired(runtime, control, names):
    """Use exactly the same pixels for both builds, even at moving edges."""
    rows = []
    for name in names:
        with Image.open(runtime/(name+".png")) as image, Image.open(control/(name+".png")) as counter:
            a, b = (np.asarray(frame.convert("RGB")) for frame in (image, counter))
            eligible = (a[:,:,1] >= 254) & (b[:,:,1] >= 254)
            n = int(eligible.sum())
            if n < 256:
                raise ValueError(f"{name}: empty paired mask")
            rows.append(dict(name=name, eligible=n,
                             runtime=int((eligible & (a[:,:,0]>=128)).sum()),
                             control=int((eligible & (b[:,:,0]>=128)).sum())))
    totals = {key:sum(row[key] for row in rows) for key in ("eligible","runtime","control")}
    return {**totals, "runtime_fraction":totals["runtime"]/totals["eligible"],
            "control_fraction":totals["control"]/totals["eligible"], "views":rows}


def summary(tag, data):
    print(tag, len(data["views"]), "views",
          f'{data["matched"]:,}/{data["eligible"]:,} pixels ({data["fraction"]:.3%})')
    for r in data["views"]:
        print(f'{r["name"]:16} confidence>=.5 {r["fraction"]:7.2%}'
              f' mean {r["mean_confidence"]:.3f} occlusion {r["mean_occlusion"]:.3f}')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("lists", type=Path, nargs="+", help="matching --views file(s)")
    p.add_argument("--report", type=Path)
    p.add_argument("--control", type=Path, help="optional diagnostic build with reciprocal-Z bug")
    args = p.parse_args()
    names = [s.split()[0] for file in args.lists for s in file.read_text(encoding="utf-8-sig").splitlines()
             if s.strip() and not s.lstrip().startswith("#")]
    result = inspect(args.folder, names)
    summary("Runtime", result)
    if args.control:
        old = inspect(args.control, names)
        if not all((x["width"],x["height"]) == (y["width"],y["height"])
                   for x,y in zip(result["views"],old["views"])):
            raise ValueError("control resolution mismatch")
        summary("Control", old)
        result["control"] = old
        both = paired(args.folder,args.control,names)
        result["paired"] = both
        print(f'Common mask {both["eligible"]:,}: release {both["runtime_fraction"]:.4%},'
              f' control {both["control_fraction"]:.4%}')
    if args.report:
        args.report.parent.mkdir(parents=True,exist_ok=True)
        args.report.write_text(json.dumps(result,indent=2)+"\n", encoding="utf-8")
    if result["fraction"] < .80 or result["minimum"] < .50:
        raise SystemExit("DXR depth / raster reconstruction mismatch")
    if args.control and both["runtime_fraction"] - both["control_fraction"] < .50:
        raise SystemExit("negative control did not expose the reciprocal-depth defect")
    print("PASS DXR visibility is sampled on the corresponding visible surfaces")


if __name__ == "__main__":
    main()
