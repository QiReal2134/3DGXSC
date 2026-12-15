"""Build the v11.1 campus from an unmodified v10 GXP; never rewrite the input.

Requires Windows, Python 3.11+, NumPy. The source hash check is intentional:
the authored classroom grouping and support planes are specific to this mesh.
The output is reopened and checked before promotion. All coordinates are metres.
"""
from __future__ import annotations
from pathlib import Path
from dataclasses import dataclass
from collections import Counter, defaultdict
import argparse, ctypes as ct, hashlib, io, json, os, struct, tempfile
import numpy as np
from botany import potted, sprigs, unit
from garden import clear_garden
from stationery import detail
from bindery import jackets, shelves, reading_corner, lending_library
from planters import planters, hedgerow_blooms
from ceramics import vessels
from context_city import repair_city
from classroom_detail import frames
from tailoring import covers
from streets import roadway
from road_paint import transfer
from horizon import skyline
from fenestration import windows
from joinery import cabinets, trays
from surface_uv import finish_charts
from noticeboards import fit_papers,gate_letters

HEADER = struct.Struct("<5I96s40s36s36s10f")
SOURCE = "ac6a34d94f13b3ec384f0cc2d8bc12310ba519d5303424aaaa75a86e30dbfd0f"
SOLID, LEAF, CITY = 8192, 1, 2048

def sha(buf):
    return hashlib.sha256(buf).hexdigest()

def file_sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def xpress(raw, expected=None):
    """XPRESS_HUFF, matching native/archive.hpp; never launch an extractor."""
    dll = ct.WinDLL("cabinet.dll", use_last_error=True)
    pack = expected is None
    mode = "Compressor" if pack else "Decompressor"
    start, end = getattr(dll, "Create"+mode), getattr(dll, "Close"+mode)
    codec = dll.Compress if pack else dll.Decompress
    handle, size = ct.c_void_p(), ct.c_size_t(expected or 0)
    if not start(4, None, ct.byref(handle)):
        raise ct.WinError(ct.get_last_error())
    try:
        n = ct.c_size_t(len(raw))
        if pack:
            codec(handle, raw, n, None, 0, ct.byref(size))
        require(0 < size.value < 768*1024**2, "invalid GXP block size")
        output = ct.create_string_buffer(size.value)
        if not codec(handle, raw, n, output, ct.c_size_t(len(output)), ct.byref(size)):
            raise ct.WinError(ct.get_last_error())
        require(pack or size.value == expected, "invalid decompressed length")
        return output.raw[:size.value]
    finally:
        end(handle)

def blocks(path):
    with path.open("rb") as f:
        magic, count = struct.unpack("<4sI", f.read(8))
        require(magic == b"GXP9" and 0 < count <= 65536, "expected release GXP9")
        names = set()
        for _ in range(count):
            key, n, raw = struct.unpack("<48sII", f.read(56))
            key = key.rstrip(b"\0").decode("ascii")
            require(key not in names and 0 < n < 768*1024**2, "invalid resource index")
            names.add(key)
            buf = f.read(n)
            require(len(buf) == n, "short block")
            yield key, buf, raw
        require(not f.read(1), "unexpected trailing bytes")

@dataclass
class Batch:
    header: list
    v: np.ndarray
    t: np.ndarray

    @property
    def name(self):
        return self.header[5].split(b"\0")[0].decode("utf8", "replace")

    @property
    def material(self):
        return self.header[6].split(b"\0")[0].decode("ascii")

    @property
    def flags(self):
        return self.header[1]

def parse(buf):
    src = io.BytesIO(buf)
    tag, count = struct.unpack("<4sI", src.read(8))
    require(tag == b"GXM7" and count < 17000, "bad scene header")
    result = []
    for _ in range(count):
        h = list(HEADER.unpack(src.read(HEADER.size)))
        v = np.frombuffer(src.read(h[2]*40), "<f4").reshape((-1, 10)).copy()
        t = np.frombuffer(src.read(h[4]*12), "<u4").reshape((-1, 3))
        require(len(v) == h[2] and len(t) == h[4] and np.isfinite(v).all(), "bad mesh")
        require(not t.size or t.max() < len(v), "out-of-bounds index")
        result.append(Batch(h, v, t))
    require(not src.read(1), "mesh length")
    return result

def encode(scene):
    buf = io.BytesIO()
    buf.write(struct.pack("<4sI", b"GXM7", len(scene)))
    for b in scene:
        if b.header[4] != len(b.t):
            b.header[3] = len(b.t)  # changed batches now consist of triangles
        b.header[2], b.header[4] = len(b.v), len(b.t)
        buf.write(HEADER.pack(*b.header))
        buf.write(b.v.astype("<f4", copy=False).tobytes())
        buf.write(b.t.astype("<u4", copy=False).tobytes())
    return buf.getvalue()

def duplicates(scene, fix):
    # Canonical vertices, independent of winding or material split. The 0.5 mm
    # bins only nominate duplicates; require all original corners to agree.
    keys, indices, total = [], [], 0
    for b in scene:
        p = b.v[b.t, :3]
        area = .5*np.linalg.norm(np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]), axis=1)
        ids = np.flatnonzero(area > .0001)
        if len(ids):
            q = np.rint(p[ids]*2000).astype("<i4")
            order = np.lexsort((q[:, :, 2], q[:, :, 1], q[:, :, 0]), axis=1)
            keys.append(q[np.arange(len(ids))[:, None], order].reshape(-1, 9))
            indices.append(ids+total)
        total += len(b.t)
    keys = np.concatenate(keys).view("V36").ravel()
    indices = np.concatenate(indices)
    order = np.argsort(keys, kind="stable")
    pairs = np.flatnonzero(keys[order[1:]] == keys[order[:-1]])
    starts = np.r_[0, np.cumsum([len(b.t) for b in scene])]
    removed, counts = defaultdict(set), Counter()
    for j in pairs:
        first, second = indices[order[j:j+2]]
        a, b = np.searchsorted(starts, [first, second], side="right")-1
        ta, tb = first-starts[a], second-starts[b]
        left, right = scene[a], scene[b]
        p = left.v[left.t[ta], :3]
        q = right.v[right.t[tb], :3]
        error = np.max(np.min(np.linalg.norm(p[:, None, :]-q[None, :, :], axis=2), axis=1))
        if error > .00025:
            continue
        require(bool(left.flags & SOLID) == bool(right.flags & SOLID), "mixed solidity")
        # At the stone/coping junction retain the paving finish, not the wall.
        if left.material == "archClad" and right.material == "archStone":
            a, b, ta, tb = b, a, tb, ta
        removed[b].add(tb)
        counts[scene[b].material+" -> "+scene[a].material] += 1
    if fix:
        for i, ids in removed.items():
            scene[i].t = np.delete(scene[i].t, sorted(ids), axis=0)
    return {"over_1cm2_candidates": len(pairs), "coincident": sum(map(len, removed.values())),
            "groups": dict(counts)}

def chunks(a, step):
    require(len(a) % step == 0, "unexpected authored component stride")
    return a.reshape((-1, step, a.shape[1]))

def center(a):
    return (a[:, :3].min(0)+a[:, :3].max(0))*.5

def xz(a):
    return a[:, :3:2]

def box(a):
    return np.array([xz(a).min(0), xz(a).max(0)])

def gap(a, b):
    return float(np.max(np.maximum(a[0]-b[1], b[0]-a[1])))

def classroom(scene):
    """Fix the authored template, then instantiate it as usual, not 8 copies."""
    v = {b.material: b.v for b in scene if b.name.startswith("CL8H · 08")}
    rubber, tube, seats = (chunks(v[k], stride) for k, stride in
                            [("rubber", 276), ("schoolTube", 840), ("seatBlue", 1188)])
    tables = np.array([center(obj[:180])[[0, 2]] for obj in rubber])
    tops = [center(a)[[0, 2]] for m in ["desk", "deskCover"] for a in chunks(v[m], 224)]
    require(len(tables) == len(tops) == 42 and
            all(np.min(np.linalg.norm(tables-top, axis=1)) < .00005 for top in tops),
            "chair/desk pairing unavailable")
    nearest = lambda c: int(np.argmin(np.linalg.norm(tables-c, axis=1)))
    chair_moves, before, after = [], [], []
    for i, (shoe, rail, seat) in enumerate(zip(rubber, tube, seats)):
        origin = tables[i]
        rel = center(seat[:224])[[0, 2]]-origin
        # Move foot caps, tubes, moulded seat and the backrest as ONE object.
        # Keep the small hand-placed skew but maintain clearance to the next row.
        new = np.clip(rel, [-.424, -.029], [-.395, .029])
        if i+6 < len(tables):
            clear = float(xz(seat)[:, 0].min()-(tables[i+6, 0]+.253))
            before.append(clear)
            new[0] = max(new[0], rel[0]+.023-clear)
            after.append(clear+float(new[0]-rel[0]))
        delta = new-rel
        for obj in (shoe[180:], rail[288:], seat):
            xz(obj)[:] += delta
        chair_moves.append(float(np.linalg.norm(delta)))
    require(min(after) > .0229, "chair intersects the following desk")

    # Original bags touched both a desk foot and the forward chair tube.
    # Relocate to the free bay behind the footrest and below the desk tray.
    bag_count = 0
    for body, pocket in zip(chunks(v["schoolBag"], 258), chunks(v["schoolBagB"], 168)):
        c = center(body)[[0, 2]]
        origin = tables[nearest(c)]
        delta = origin+[-.101, .092]-c
        for part in (body, pocket):
            xz(part)[:] += delta
            part[:, 1] -= .00185
        bag_count += 1
    # Never rest a notebook on top of its own label. Actual top of the cloth
    # and desk is 6.243; use a 0.12 mm contact gap and a 0.6 mm paper label.
    top = 6.24312
    stacks, bottles, pencils = defaultdict(dict), defaultdict(list), {}
    for key in ("paper", "felt", "sage", "ochre", "rosePaper", "sheet", "bottle", "sash"):
        for part in chunks(v[key], 24):
            bottom, h = float(part[:, 1].min()), float(np.ptp(part[:, 1]))
            if bottom < 6.24:
                continue
            i = nearest(center(part)[[0, 2]])
            if h > .025 or key in ("bottle", "sash"):
                bottles[i].append(part)
                continue
            component = "pages" if h > .01 else "cover" if h > .0025 else "label"
            layer = int(bottom > {"pages":6.26, "cover":6.27, "label":6.28}[component])
            stacks[i].setdefault(layer, {})[component] = part
    for key in ("classInk", "pencil"):
        for part in chunks(v[key], 36):
            pencils[nearest(center(part)[[0, 2]])] = part
    require(len(pencils) == 21 and len(bottles) == 6 and len(stacks) == 18, "missing desk props")
    blockers = defaultdict(list)
    for i, parts in bottles.items():
        require(len(parts) == 6, "water bottle or cap not intact")
        for part in parts:
            part[:, 1] += top-6.245
        blockers[i].append(box(np.concatenate(parts)))
    moved_books = levels = 0
    for i, stack in stacks.items():
        base = None
        for level, obj in sorted(stack.items()):
            require(set(obj) == {"pages", "cover", "label"}, "incomplete notebook")
            levels += 1
            c = center(obj["pages"])[[0, 2]]
            xy = tables[i]+np.clip(c-tables[i], [-.043, -.109], [.043, .096])
            if level:
                xy = base+np.clip(xy-base, [-.022, -.032], [.022, .032])
            else:
                base = xy.copy()
            mat = box(obj["cover"])+xy-c
            if i in bottles and gap(mat, blockers[i][0]) < .012:
                xy[1] = tables[i, 1] + (-.032 if blockers[i][0][:, 1].mean() > tables[i, 1] else .032)
            if np.linalg.norm(c-xy) > .0001:
                moved_books += 1
            bottom = top+.02172*level
            for role, part in obj.items():
                xz(part)[:] += xy-c
                local = part[:, 1]-part[:, 1].min()
                if role == "label":
                    local *= .3
                part[:, 1] = local+bottom+{"pages":0., "cover":.018, "label":.021}[role]
            blockers[i].append(box(obj["cover"]))
    conflicts = moved_pencils = 0
    for i, pencil in pencils.items():
        bounds = box(pencil)
        if any(gap(bounds, o) < 0 for o in blockers[i]):
            conflicts += 1
        pencil[:, 1] += top-pencil[:, 1].min()
        # Closest feasible spot on the same desk, not an arbitrary Y offset.
        candidates = [(a, b) for a in np.arange(-.15, .151, .015)
                               for b in np.arange(-.09, .481, .012)]
        candidates.append((0., 0.))
        for delta in sorted(candidates, key=lambda d: d[0]*d[0]+d[1]*d[1]):
            q = bounds+delta
            if np.any(np.abs(q-tables[i]) > [.204, .300]):
                continue
            if any(gap(q, o) < .009 for o in blockers[i]):
                continue
            xz(pencil)[:] += delta
            moved_pencils += int(np.linalg.norm(delta) > .0001)
            break
        else:
            raise ValueError("no free pencil position")
    require(all(gap(box(p), other) >= .00899 for i, p in pencils.items()
                for other in blockers[i]), "prop intersection")
    v["deskPipe"][:, 1] -= .00095
    return dict(closeups=detail(scene,stacks,Batch), desks=len(tables), copies=8, chairs_adjusted=sum(d > .0001 for d in chair_moves),
                min_chair_row_clearance_mm=[round(1000*min(x), 2) for x in (before, after)],
                bags_reseated=bag_count, book_stacks=len(stacks), notebooks=levels,
                notebooks_realigned=moved_books, water_bottles=len(bottles), pencils=len(pencils),
                pencil_aabb_overlaps_before=conflicts, pencil_aabb_overlaps_after=0,
                pencils_realigned=moved_pencils)

def foliage_batch(name, key, flags, pigment, verts, faces):
    h = [0, flags|LEAF, len(verts), len(faces), len(faces),
         name.encode("utf8"), key.encode("ascii"), b"shrub.png", b"",
         *pigment, .63, 0., 1., .33, 0., .31, .37]
    return Batch(h, verts, faces)


def indoor_plants(scene):
    pots, dropped = [], 0
    for b in scene:
        if not b.name.startswith(("CL8H · 06", "CL8H · 07")):
            continue
        if b.material == "soil":
            pots.extend(chunks(b.v, 60))
        if b.material not in {"jade", "leafMid", "leafDark", "sage"}:
            continue
        # Some green book jackets share a leaf material! Retain both their
        # light charts and original collision flags; only remove old fronds.
        keep = (b.v[b.t, 1].min(1)<7.19 if b.name.startswith("CL8H · 06")
                else np.zeros(len(b.t), dtype=bool))
        dropped += int((~keep).sum())
        used, inverse = np.unique(b.t[keep], return_inverse=True)
        b.v = b.v[used]
        b.t = inverse.reshape((-1,3)).astype("<u4")
    require(len(pots)==10 and dropped>3000, "unexpected planter count")
    scene[:] = [b for b in scene if len(b.t)]
    pots, shells = vessels(scene, Batch)
    verts, faces, heights = potted(pots)
    scene.append(foliage_batch("CL8H · 07 花盆 · 长春花", "botany11", 1048576,
                               (1.29,1.31,1.22), verts, faces))
    return {"pots":len(pots), "copies":8, "heights_m":heights,
            "old_triangles":dropped, "new_triangles":len(faces), "ceramics_triangles":shells}


def shade_curves(scene):
    """Join shading normals at coincident points, not the UV/atlas seams.

    Only affect curved surfaces. Reject corner angles >= 77 degrees (flat
    cylinder caps, sharp corners, desk bottoms etc.). No change to collision.
    """
    changed = 0
    for b in scene:
        if b.material not in {"bark","twig","deskCover","desk","deskHem","seatBlue",
            "bottle","sash","potClay","potDark","schoolTube","schoolMetal","schoolBag",
            "schoolBagB","pencil","classInk","sheet","felt","poolDrain","hoopOrange"}:
            continue
        if not b.material in {"bark","twig","hoopOrange","poolDrain"} and not b.name.startswith("CL8H"):
            continue
        normals = b.v[:, 3:6]
        keys = np.ascontiguousarray(b.v[:, :3]).view("V12").ravel()
        order = np.argsort(keys, kind="stable")
        sorted_keys = keys[order]
        adjacent = np.flatnonzero(sorted_keys[:-1]==sorted_keys[1:])
        acc = normals.copy()
        for d in range(1, 13):
            adjacent = adjacent[adjacent+d<len(order)]
            adjacent = adjacent[sorted_keys[adjacent]==sorted_keys[adjacent+d]]
            if not len(adjacent):
                break
            left, right = order[adjacent], order[adjacent+d]
            allow = np.sum(normals[left]*normals[right], axis=1)>.225
            left, right = left[allow], right[allow]
            acc[left] += normals[right]
            acc[right] += normals[left]
        acc = unit(acc)
        valid = np.sum(acc*acc,axis=1)>.9
        changed += int((valid & (np.sum(acc*normals,axis=1)<.9995)).sum())
        normals[valid] = acc[valid]
    return changed


def panel_normals(scene):
    """A rounded fillet is tangent to the flat top and to the vertical edge.

    A simple mean at the join tips the *entire* top towards the side panels.
    At grazing angles the interpolated normal can change hemisphere inside
    a single triangle and generate a diagonal highlight. Preserve the actual
    fillet geometry, changing only the shading normals at its two ends.
    """
    counts = {"desks":0, "seats":0}
    for b in scene:
        if not b.name.startswith("CL8H · 08") or b.material not in {"desk", "deskCover", "seatBlue"}:
            continue
        seat = b.material == "seatBlue"
        panels = b.v.reshape(-1, 1188 if seat else 224, 10)[:, :224]
        for panel in panels:
            y, n = panel[:, 1], panel[:, 3:6]
            levels, sizes = np.unique(y, return_counts=True)
            require(sizes.tolist() == [48,64,64,48], "panel bevel topology changed")
            lo, hi = y==levels[0], y==levels[-1]
            side = ~(lo | hi)
            n[lo], n[hi] = [0,-1,0], [0,1,0]
            n[side, 1] = 0
            n[side] = unit(n[side])
            require(np.allclose(np.linalg.norm(n,axis=1), 1), "invalid panel normal")
        counts["seats" if seat else "desks"] += len(panels)
    require(counts == {"desks":42, "seats":42}, "desk or seat inventory changed")
    return counts


def crowns(scene):
    """Bend the large intersecting branch planes about their real root edges.

    Keep the original UV silhouette and stem attachment. Each branch gains
    a raised spine, drooping tips, smaller sprigs and a continuous normal field. Both DXR
    and shadow-map alpha tests see the exact same geometry as the player.
    """
    rng = np.random.default_rng(110423)
    quads = extra = 0
    additions = []
    leaves = np.random.default_rng(501022)
    for b in scene:
        if not b.flags & LEAF or b.flags & CITY:
            continue
        if not b.material.startswith(("leafCard", "bushCard")):
            continue
        cards = chunks(b.v, 4)
        n = len(cards)
        require(np.allclose(cards[:, :, 6:8], [[0,1],[1,1],[1,0],[0,0]]) and
                len(b.t) == 2*n, "unexpected foliage geometry")
        a, e, c, d = (cards[:, j] for j in range(4))
        size = np.minimum(np.linalg.norm(a[:, :3]-e[:, :3], axis=1),
                          np.linalg.norm(a[:, :3]-d[:, :3], axis=1))[:, None]
        normal = a[:, 3:6]
        curl = rng.uniform(.088, .185, (n, 1))*size
        twist = rng.uniform(-.146, .146, (n, 1))*size
        mesh = np.empty((n, 3, 3, 10), dtype="<f4")
        for y in range(3):
            for x in range(3):
                u, v = x*.5, y*.5
                p = (a*(1-u)+e*u)*(1-v)+(d*(1-u)+c*u)*v
                p[:, :3] += normal*(curl*4*u*(1-u)*(.17+.83*v)+twist*(2*u-1)*4*v*(1-v))
                p[:, 1] -= size[:, 0]*(.055*v*v+.037*(2*u-1)**2*v)
                mesh[:, y, x] = p
        # Average one-sided derivatives at the edges and across the spine.
        pos = mesh[:, :, :, :3]
        nrm = np.cross(np.gradient(pos, axis=2), np.gradient(pos, axis=1))
        nrm /= np.maximum(.000001, np.linalg.norm(nrm, axis=-1, keepdims=True))
        mesh[:, :, :, 3:6] = nrm
        base = np.arange(n, dtype="<u4")[:, None, None]*9
        cells = []
        for j in (0, 1, 3, 4):
            cells += [(j,j+1,j+4), (j,j+4,j+3)]
        b.v = mesh.reshape(-1, 10)
        b.t = (base+np.asarray(cells, dtype="<u4")).reshape(-1, 3)
        bush = b.material.startswith("bushCard")
        vv, tt = sprigs(mesh, leaves, bush)
        pigment = [(1.24,1.13,1.10),(1.38,1.24,1.18),(.94,1.03,.95),(1.54,1.39,1.16)]
        additions.append(foliage_batch("树冠 · 支梢 " + str(len(additions)), "leafSpray11", 0,
                                        pigment[int(b.material[-1])], vv, tt))
        quads += n
        extra += 6*n + len(tt)
    scene.extend(additions)
    return {"branch_cards":quads, "leaf_sprays":quads*3, "additional_triangles":extra}

def class_mural(scene):
    """UV the actual writing face. Keep its old edges and collision intact."""
    from detail_mesh import subset
    b=next(b for b in scene if b.name.startswith("CL8H · 05") and b.material=="chalkB")
    front=b.v[b.t,0].min(1)>b.v[:,0].max()-.00001
    require(front.sum()==2 and len(b.t)==12,"rear board topology")
    v,t=subset(b,front)
    b.v,b.t=subset(b,~front)
    # Facing -X, world -Z is screen right; V increases down the slate.
    p=v[:,[2,1]].astype(float)
    v[:,6:8]=.9938*(p.max(0)-p)/np.ptp(p,axis=0)+.0031
    h=b.header.copy()
    h[5]='CL8H · 05 四季板报 · slateArt11'.encode('utf8')
    h[6]=b'slateArt11'
    h[12]=.429
    scene.append(Batch(h,v,t))
    return dict(panels=1,front_triangles=2,edge_triangles=len(b.t),copies=8)


def pitch_ink(scene):
    """Keep overlaid line paint on its own substrate in rain.

    The exporter sent raised grass markings and lower EPDM stripes in
    one draw. Use the measured height break, never a projected pitch mask.
    Keep every source triangle, UV and paint bias.
    """
    from detail_mesh import subset
    field={b.material:b for b in scene if b.name.startswith('04  ')}
    marks=field['line']
    turf=min(field[k].v[:,1].max() for k in ('pitch1','pitch2'))
    track=field['track'].v[:,1].max()
    require(.019<turf-track<.027 and marks.flags&256,"athletics substrate")
    h=marks.v[marks.t,1]
    threshold=(turf+track)*.5
    on_grass=h.min(1)>threshold
    require((on_grass==(h.max(1)>threshold)).all() and on_grass.sum()==846,
            "ambiguous sports line attachment")
    header=marks.header.copy()
    header[5]='04  田径 · 草坪划线 · lineTurf'.encode('utf8')
    header[6]=b'lineTurf'
    header[12]=.843
    painted=Batch(header,*subset(marks,on_grass))
    marks.v,marks.t=subset(marks,~on_grass)
    scene.append(painted)
    return dict(grass=len(painted.t),track=len(marks.t))


def compile_mesh(source):
    require(sha(source) == SOURCE, "the GXM7 source does not match the supported v10 geometry")
    scene = parse(source)
    stats = {"mesh_before": sha(source), "batches": len(scene),
             "triangles_before": sum(len(b.t) for b in scene)}
    stats["duplicates_before"] = duplicates(scene, True)
    print("Removed", stats["duplicates_before"], flush=True)
    stats["classroom_template"] = classroom(scene)
    print("Placement", stats["classroom_template"], flush=True)
    stats["bindery"] = {"covers":jackets(scene, Batch), **shelves(scene, Batch)}
    print("Binding",stats["bindery"],flush=True)
    stats["garden"] = clear_garden(scene)
    print("Garden",stats["garden"],flush=True)
    stats["planters"] = planters(scene,Batch)
    stats["bindery"]["outdoor"] = lending_library(scene,Batch)
    stats["potted"] = indoor_plants(scene)
    stats["bindery"]["reading_corner"] = reading_corner(scene, Batch)
    stats["smooth_normals"] = shade_curves(scene)
    stats["flat_panels"] = panel_normals(scene)
    stats["window_fitting"] = windows(scene,Batch)
    stats["athletic_markings"] = pitch_ink(scene)
    stats["mural"] = class_mural(scene)
    stats["noticeboards"]=fit_papers(scene,Batch)
    stats["gate_legend"]=gate_letters(scene)
    stats["locker_fitting"] = cabinets(scene,Batch)
    stats["tray_fitting"] = trays(scene)
    print("Windows, lockers and trays",stats["window_fitting"],stats["locker_fitting"],stats["tray_fitting"],flush=True)
    stats["seating"] = frames(scene)
    stats["seating"].update(covers(scene))
    print("Moulded seats", stats["seating"], flush=True)
    print("Panel tangents", stats["flat_panels"], "reading corner", stats["bindery"]["reading_corner"], flush=True)
    stats["foliage"] = crowns(scene)
    stats["flowers"] = hedgerow_blooms(scene,Batch)
    print("Exterior",stats["planters"],stats["flowers"],stats["bindery"]["outdoor"],flush=True)
    stats["skyline"] = repair_city(scene)
    stats["streetworks"] = roadway(scene,Batch)
    stats["streetworks"]["school_paint"] = transfer(scene,Batch)
    stats["streetworks"]["infill"] = skyline(scene,Batch)
    print("Street lighting and paving",stats["streetworks"],flush=True)
    print("Street setbacks", stats["skyline"], flush=True)
    stats["surface_charts"]=finish_charts(scene)
    print("Physical UV charts",stats["surface_charts"],flush=True)
    stats["batches_after"] = len(scene)
    print("Detail", stats["potted"], stats["smooth_normals"], stats["foliage"], flush=True)
    stats["triangles_after"] = sum(len(b.t) for b in scene)
    new = encode(scene)
    stats["mesh_after"] = sha(new)
    return new, stats

def build(src, dst, report):
    require(src.resolve() != dst.resolve() and report.resolve() not in {src.resolve(), dst.resolve()},
            "output paths must be distinct; keep source for rollback")
    dst.parent.mkdir(parents=True, exist_ok=True)
    metadata, stats = {}, {}
    with tempfile.NamedTemporaryFile(dir=dst.parent, suffix=".tmp", delete=False) as f:
        tmp = Path(f.name)
    try:
        with tmp.open("wb") as f:
            f.write(struct.pack("<4sI", b"GXP9", 0))
            for key, blob, raw in blocks(src):
                if key == "campus.mesh":
                    mesh, stats = compile_mesh(xpress(blob, raw) if raw else blob)
                    raw, blob = len(mesh), xpress(mesh)
                    del mesh
                metadata[key] = [sha(blob), raw]
                f.write(struct.pack("<48sII", key.encode("ascii"), len(blob), raw))
                f.write(blob)
            f.seek(4)
            f.write(struct.pack("<I", len(metadata)))
        require("campus.mesh" in metadata, "missing mesh")
        seen = {}
        for key, buf, raw in blocks(tmp):
            seen[key] = [sha(buf), raw]
            if key == "campus.mesh":
                decompressed = xpress(buf, raw)
                require(sha(decompressed) == stats["mesh_after"], "XPRESS round trip")
                stats["duplicates_after"] = duplicates(parse(decompressed), False)
                require(stats["duplicates_after"]["coincident"] == 0, "residual duplicates")
        require(seen == metadata, "serialized resource mismatch")
        stats.update(source_sha256=file_sha(src), output_sha256=file_sha(tmp),
                     unchanged_nonmesh_blocks=len(seen)-1, blocks=seen)
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(json.dumps(stats, indent=2, ensure_ascii=False)+"\n", encoding="utf8")
        os.replace(tmp, dst)
        print("PASS", dst, stats["output_sha256"], "verified blocks", len(seen),
              "foliage", stats["foliage"], "remaining", stats["duplicates_after"], flush=True)
    finally:
        tmp.unlink(missing_ok=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--report", type=Path, default=Path("build/scene-audit.json"))
    args = parser.parse_args()
    build(args.source, args.output, args.report)
