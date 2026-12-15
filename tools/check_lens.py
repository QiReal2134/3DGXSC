"""Regress real in-camera depth of field with two same-pose GPU photo series.

The rectangles are fixed before capture, in 1920x1080 coordinates. The first
covers a focused prop edge, the second distant context through/across it.
This checks local contrast, not a perceptual score or a synthetic blur fit.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from PIL import Image

REGIONS = {
    "handle": ((839,450,1035,625), (1190,80,1740,680)),
    "flask":  ((875,427,1045,669), (1120,45,1670,315)),
    "tag":    ((913,518,1043,595), (40,166,270,610)),
    "spout":  ((853,468,1059,635), (1109,39,1748,320)),
    "mint":   ((899,437,1016,618), (1130,18,1755,295)),
}


def picture(path):
    with Image.open(path) as im:
        if im.size != (1920,1080) or im.mode not in ("RGB","RGBA"):
            raise ValueError(f"expected 1920x1080 RGB(A): {path}")
        rgb=np.asarray(im,dtype=np.float32)[:,:,:3]
    return rgb[:,:,0]*.2126+rgb[:,:,1]*.7152+rgb[:,:,2]*.0722


def contrast(lum, box):
    x,y,r,b=box
    p=lum[y:b,x:r]
    # RMS luminance variation over a two-pixel baseline. Both axes count;
    # the orthogonal three-tap low-pass deemphasizes one-pixel ray noise.
    dx=p[:,2:]-p[:,:-2]
    dy=p[2:]-p[:-2]
    sx=.25*(dx[2:]+dx[:-2]+2*dx[1:-1])
    sy=.25*(dy[:,2:]+dy[:,:-2]+2*dy[:,1:-1])
    return float(np.sqrt(np.mean(sx*sx+sy*sy)))


def measure(standard,lens):
    data={}
    for name,(subject,background) in REGIONS.items():
        pair=[d/(name+".png") for d in (standard,lens)]
        a,b=map(picture,pair)
        record=dict(standard_sha256=hashlib.sha256(pair[0].read_bytes()).hexdigest(),
                    lens_sha256=hashlib.sha256(pair[1].read_bytes()).hexdigest())
        for key,box in (("subject",subject),("background",background)):
            p,q=contrast(a,box),contrast(b,box)
            if p<1:raise ValueError("region has no reference contrast: "+name)
            record[key]=dict(rect=box,standard=p,lens=q,ratio=q/p)
        data[name]=record
        print(name,*(f"{key}: {record[key]['ratio']:.3f}" for key in ("subject","background")))
    # At large focus distances the scene remains nearly sharp.
    a,b=[picture(d/"garden.png") for d in (standard,lens)]
    data["distant_control"]=dict(mean_abs_difference=float(np.mean(np.abs(a-b))))
    print("distant control mean absolute luminance difference",data["distant_control"])
    return data


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("standard",type=Path)
    p.add_argument("lens",type=Path)
    p.add_argument("--report",type=Path,required=True)
    a=p.parse_args()
    data=measure(a.standard,a.lens)
    a.report.parent.mkdir(exist_ok=True,parents=True)
    a.report.write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")
    for name in REGIONS:
        row=data[name]
        subject=row["subject"]["ratio"]
        background=row["background"]["ratio"]
        if not (.65<subject<1.20 and background<.50 and subject>1.7*background):
            raise ValueError("focus plane lost or no optical falloff: "+name)
    if data["distant_control"]["mean_abs_difference"]>3:
        raise ValueError("distant image changed too much")
    print("PASS resolved subject, defocused context, stable distant control")


if __name__=="__main__":main()
