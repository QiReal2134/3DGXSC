"""Geometry-only imports for the v11 campus; the runtime loads DX textures.

We use only mesh-local attributes of the three named nursery variants. Node
translations lay out the vendor's contact sheet and are NOT plant transforms.
The glTF's optional preview images are not required for this mesh import.
"""
from pathlib import Path
import hashlib
import json
import numpy as np


def read_plant_variants():
    root = Path(__file__).resolve().parents[1] / "author" / "nursery"
    def original(name, expected):
        src = (root / name).read_bytes()
        if hashlib.sha256(src).hexdigest() != expected:
            raise ValueError("unexpected plant source: " + name)
        return src
    doc = json.loads(original("periwinkle_plant_1k.gltf",
        "df781eea76123fc6eee97e6e8d466743e3a5fb08e1a2c3f5025a57e090d2cc55"))
    buf = original("periwinkle_plant.bin",
        "f039855d84d59f764838285c2b041a5cf255d103afc856e219a62482826d9655")
    def read(i):
        a = doc["accessors"][i]
        b = doc["bufferViews"][a["bufferView"]]
        dims = {"VEC3":3, "VEC2":2, "SCALAR":1}[a["type"]]
        dtype = np.dtype({5123:"<u2", 5125:"<u4", 5126:"<f4"}[a["componentType"]])
        step = b.get("byteStride", dims*dtype.itemsize)
        offset = b.get("byteOffset", 0)+a.get("byteOffset", 0)
        return np.ndarray((a["count"], dims), dtype, buf, offset, (step, dtype.itemsize))

    plants = []
    for mesh in (0, 1, 4):
        part = doc["meshes"][mesh]["primitives"][0]
        p, n, uv = [read(part["attributes"][key]) for key in ("POSITION", "NORMAL", "TEXCOORD_0")]
        t = read(part["indices"]).astype("<u4").reshape(-1, 3)
        if t.max() >= len(p) or not np.isfinite(p).all() or p[:, 1].max() < .05:
            raise ValueError("invalid nursery mesh")
        plants.append((p, n, uv, t))
    return plants


def potted(soil):
    """Fit actual root collars to the planter centres and respect shelf depth."""
    rng = np.random.default_rng(110831)
    plants = read_plant_variants()
    vv, tt, count = [], [], 0
    heights = []
    for i, rim in enumerate(soil):
        variant = (1, 0, 2, 1, 2, 0, 1, 0, 2, 0)[i]
        at = (rim[:, :3].min(0)+rim[:, :3].max(0))*.5
        at[1] = rim[:, 1].max()-.003
        radius = np.ptp(rim[:, 0])*.5
        angle = rng.random()*np.pi*2
        top = 0.
        for k in range(3):
            p, n, uv, t = plants[variant if not k else 1]
            angle += 2.39996+rng.uniform(-.26,.26)
            c, s = np.cos(angle), np.sin(angle)
            turn = np.array([[c,0,-s], [0,1,0], [s,0,c]])
            v = np.zeros((len(p), 10), "<f4")
            # A tall centre stem + two shorter rooted plants. Only the
            # nursery display offsets are discarded, never flower vertices.
            planted = p@turn
            height = rng.uniform(.207, .277) if i else .175
            if k:
                height *= rng.uniform(.51,.84)
            crown = np.linalg.norm(planted[:, ::2], axis=1).max()
            scale = min(height/p[:, 1].max(), (.122 if i else .086)/crown)
            offset = np.array([s,0.,c])*radius*(.52 if k else .075)
            v[:, :3] = at+offset+planted*scale
            v[:, 3:6], v[:, 6:8] = n@turn, uv
            vv.append(v)
            tt.append(t+count)
            count += len(v)
            top = max(top,float(np.ptp(v[:, 1])))
        heights.append(round(top, 4))
    return np.concatenate(vv), np.concatenate(tt), heights


def unit(p):
    return p/np.maximum(.000001, np.linalg.norm(p, axis=-1, keepdims=True))


def sprigs(mesh, rng, bush):
    """Fold small scanned branchlets around the central ribs of the crown.

    Attach at a point on the actual segmented primary rib, never a distant
    billboard. The source atlas region is a continuous branch, stem at (719,
    636). The two side panels follow a fluted section; tip normals lean down.
    """
    spine = mesh[:, 1:, 1, :3]
    shaft = spine[:, 1]-spine[:, 0]
    size = np.linalg.norm(shaft, axis=-1, keepdims=True)*2
    right = unit(mesh[:, 1, 2, :3]-mesh[:, 1, 0, :3])
    facing = unit(np.cross(right, shaft))
    outputs = []
    for side in (-1, 1, 0):
        n = len(mesh)
        rnd = lambda a,b: rng.uniform(a, b, (n,1))
        along = rnd(.13,.69) if side else rnd(.61,.89)
        root = spine[:, 0]+along*shaft
        span = np.minimum(size*rnd(.24,.51), .32 if bush else .57)
        bias = side*rnd(.58,1.28) if side else rnd(-.22,.22)
        axis = unit(unit(shaft)*rnd(.39,1.15)+right*bias+facing*rnd(-.9,.95))
        rolled = right+facing*rnd(-1.5,1.5)
        width = unit(rolled-axis*np.sum(rolled*axis,axis=-1,keepdims=True))
        normal = unit(np.cross(width,axis))
        half = rnd(.182,.262)*span
        bend = normal*rnd(-.19,.19)*span
        v = np.zeros((n, 3, 2, 10), "<f4")
        for j in range(3):
            t = .5*j
            for k in (0,1):
                xyz = root+axis*t*span+width*(k-.507)*2*half+bend*(4*t*(1-t))
                xyz[:, 1] -= span[:, 0]*.127*t*t
                v[:, j, k, :3] = xyz
                v[:, j, k, 6:8] = ((557+k*320)/1024., (637-t*602)/1024.)
        pos = v[:, :, :, :3]
        v[:, :, :, 3:6] = unit(np.cross(np.gradient(pos, axis=2), np.gradient(pos, axis=1)))
        outputs.append(v.reshape(-1, 10))
    verts = np.concatenate(outputs)
    cells = np.array([(0,1,3),(0,3,2),(2,3,5),(2,5,4)], "<u4")
    faces = np.arange(len(verts)//6, dtype="<u4")[:, None, None]*6+cells
    return verts, faces.reshape(-1,3)
