"""Repair complete authored towers, including setbacks, balconies and roof trim."""
from itertools import combinations
import numpy as np


def boxes(batch):
    """Keep the original faces, normals, UVs and per-material order."""
    v = batch.v.reshape(-1, 24, 10)
    t = batch.t.reshape(-1, 12, 3)
    if not np.array_equal(t//24, np.broadcast_to(np.arange(len(v))[:, None, None], t.shape)):
        raise ValueError("unexpected building box topology")
    for i in range(len(v)):
        yield v[i], t[i]-i*24


def basis(q):
    edges = np.diff(q[:3, :3:2].astype(float), axis=0)
    return edges / np.linalg.norm(edges, axis=1, keepdims=True)


def towers(scene):
    """Associate parts by local coordinates, NOT the nearest centre.

    Some of the second row's cross streets originally had two cores in
    almost the same spot. Their different rotations disambiguate parts.
    Do not silently accept any ambiguous, missing or detached pieces.
    """
    result = []
    for group, expected in (("ENV 03", 9), ("ENV 04", 12), ("ENV 05", 40)):
        parts = [p for b in scene if b.name.startswith(group) for p in boxes(b)]
        core = [p for p in parts if p[0][:, 1].min() < -.041 and
                np.ptp(p[0][:, 1]) > 15 and min(np.ptp(p[0][:, :3:2], axis=0)) > 9]
        if len(core) != expected:
            raise ValueError("unexpected tower group")
        axes = np.array([basis(q) for q, _ in core])
        centres = np.array([q[:4, :3:2].astype(float).mean(0) for q, _ in core])
        sizes = np.array([np.linalg.norm(np.diff(q[:3, :3:2], axis=0), axis=1)/2 for q, _ in core])
        tops = np.array([q[:, 1].max() for q, _ in core])
        homes = [[p] for p in core]
        bodies = {id(q) for q, _ in core}
        for q, t in parts:
            if id(q) in bodies:
                continue
            rel = q[:4, :3:2].astype(float)-centres[:, None]
            local = np.einsum("nji,nki->njk", rel, axes)
            fits = (np.abs(local).max(axis=1) <= sizes+[1.55, .37]).all(axis=1)
            aligned = np.abs(axes[:, 1] @ basis(q)[0]) < .0005
            hit = np.flatnonzero(fits & aligned & (q[:, 1].max() < tops+4.1))
            if len(hit) != 1:
                raise ValueError(f"tower component at {q[:4, :3].mean(0)} has owners {hit}")
            homes[hit[0]].append((q,t))
        result.extend(homes)
    return result


def footprint(home):
    axes = basis(home[0][0])
    p = np.concatenate([q[:4, :3:2] for q, _ in home]) @ axes.T
    a, b = p.min(0), p.max(0)
    return np.array([a, [b[0],a[1]], b, [a[0],b[1]]]) @ axes


def separation(p, q):
    """Signed separating-axis bound for two rectangular footprints."""
    dirs = np.concatenate([np.diff(r[:3], axis=0) for r in (p,q)])
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    a, b = p@dirs.T, q@dirs.T
    return float(np.maximum(a.min(0)-b.max(0), b.min(0)-a.max(0)).max())


# Survey control points: (original rounded x,z) -> translation in metres.
# The southern neighbour, school footprint, goal, roads' main axes and all
# walkable surfaces stay fixed. Keep the same architectural families.
SETBACKS = {
    (-111,-26):(-2,0), (-52,104):(-14,0), (-147,60):(4.25,0), (-109,14):(-3,0),
    (-81,76):(-9,0), (-110,-65):(-7,0), (-85,42):(-5,0), (-149,4):(5,0),
    (-38,-111):(0,-2), (39,101):(0,4), (121,15):(1.75,0), (120,60):(1.75,0),
    (82,102):(-4,4.5), (-179,-173):(-2.1,4.5), (-139,-185):(2.5,0),
    (179,197):(0,7), (180,-186):(-4,-20), (-182,181):(-10,23),
    (-168,21):(-9,0), (-179,181):(0,-9), (188,-180):(8,1),
    (-200,-178):(-3,0), (-170,-60):(-8,0),
}


def street_objects(scene):
    return {b.material:b for b in scene if b.name.startswith(("ENV 01","ENV 06"))
            and (b.material != "cityLawn" or b.name.startswith("ENV 06"))}


def street_trees(table):
    """Reunite each trunk with its 12 twigs and 43 wind-cutout cards.

    The exporter splits the crowns into four different texture batches.
    Identify their attachment points by the end rings, not by proximity
    of a leaf tip to trunks across the carriageway.
    """
    stems = table["bark"].v.reshape(130,240,10)
    twigs = table["twig"].v.reshape(130,12,24,10)
    anchors = np.concatenate((twigs[:,:,20:24,:3].astype(float).mean(2),
                              stems[:,None,55:60,:3].astype(float).mean(2)), axis=1)
    result = [[a,b.reshape(-1,10)] for a,b in zip(stems,twigs)]
    for k in range(4):
        cards = table[f"leafCard{k}"].v.reshape(-1,4,10)
        for chunk in np.array_split(cards,32):
            roots = chunk[:,:2,:3].astype(float).mean(1)
            delta = roots[:,None]-anchors.reshape(-1,3)
            d2 = np.einsum("ijk,ijk->ij", delta, delta)
            if np.max(np.min(d2,axis=1)) > 1e-8:
                raise ValueError("detached street foliage")
            for q, owner in zip(chunk, d2.argmin(1)//13):
                result[owner].append(q)
    if any(len(tree) != 45 for tree in result):
        raise ValueError("unpaired branches")
    return result


def streetwork(table):
    roads = [q for q,_ in boxes(table["asphalt"])]
    lawns = [q for q,_ in boxes(table["cityLawn"])]
    trees = street_trees(table)
    # The road ends extended beyond the cross streets, through the next
    # avenue of trees. Change the backing layer, not the driveable campus.
    for j, end in ((2,82.355),(3,-16.6)):
        q = roads[j]
        z = np.clip(q[:,2], -85.445, end)
        q[:,7] += (z-q[:,2])/2.8
        q[:,2] = z
    # Keep the top of the curb returns above the grass underlay and below
    # the actual campus lane at +20 mm. Stagger junctions to avoid z-fights.
    for j,q in enumerate(roads):
        if j < 4:
            q[q[:,1]>-.02,1] = .001 if j<2 else .004
        elif j > 5:
            q[q[:,1]>0,1] = .006
    # Retire markings inside the four crossings rather than letting dashed
    # centrelines run through one another. All remaining stripes sit on asphalt.
    paint = table["concreteCurb"]
    pv, pt = [], []
    for q,t in boxes(paint):
        p = q[:4,:3:2].astype(float)
        hits = [i for i in range(4,8) if separation(p, roads[i][:4,:3:2]) < .5]
        if len(hits) != 1:
            continue
        q[:,1] += roads[hits[0]][:,1].max()+.0004-q[:,1].min()
        pt.append(t+len(pv)*24)
        pv.append(q)
    retired = len(paint.v)//24-len(pv)
    paint.v, paint.t = np.concatenate(pv), np.concatenate(pt)
    # Retain the original spacing jitter. Transform anchors (never scale the
    # trees) along with the shortened beds, moving the full tree rigidly.
    moved = 0
    for j,first,last,dir0,dir1,offset,width in [
            (0,0,31,2.5,10.8,0.,1.),
            (3,74,90,.1,11.6,-.94,.76),
            (6,105,130,0.,0.,.1,.475)]:
        q = lawns[j]
        a,b = np.split(q[:4,:3:2].astype(float),2)
        start,end = b.mean(0),a.mean(0)
        length = np.linalg.norm(end-start)
        along = (end-start)/length
        side = np.array([along[1],-along[0]])
        def change(p,bed):
            x = p-start
            shift = dir0-(x@along)*((dir0+dir1)/length)
            return (shift[...,None]*along + [offset,0] +
                    ((x@side)*(width-1))[...,None]*side*bed)
        delta = change(q[:,:3:2],True)
        q[:,:3:2] += delta
        q[:,6:8] += delta
        for tree in trees[first:last]:
            shift = change(tree[0][20:25,:3:2].astype(float).mean(0),False)
            for part in tree:
                part[:,:3:2] += shift
            moved += 1
    street_trees(table)  # verify every card after float32 serialization
    return dict(trees=len(trees), trees_shifted=moved, markings_retired=retired)


def clearance(homes, table):
    plans = [footprint(home) for home in homes]
    cores = [h[0][0][:4,:3:2].astype(float) for h in homes]
    roads = [q[:4,:3:2].astype(float) for q,_ in boxes(table["asphalt"])]
    beds = [q[:4,:3:2].astype(float) for q,_ in boxes(table["cityLawn"])]
    def gap(a, b=None):
        pairs = combinations(a,2) if b is None else ((i,j) for i in a for j in b)
        d = [separation(i,j) for i,j in pairs]
        return {"overlaps":sum(x<0 for x in d), "minimum_m":round(min(d),4)}
    return dict(core_core=gap(cores), core_street=gap(cores,roads),
                envelope_envelope=gap(plans), envelope_street=gap(plans,roads),
                envelope_bed=gap(plans,beds), bed_bed=gap(beds), bed_street=gap(beds,roads))


def repair_city(scene):
    homes = towers(scene)
    table = street_objects(scene)
    before = clearance(homes,table)
    used, extended = set(), 0
    turf = [q[:4,:3:2].astype(float) for q,_ in boxes(table["verge"])]
    for home in homes:
        core = home[0][0]
        key = tuple(np.rint(core[:4,:3:2].mean(0)).astype(int))
        if key in SETBACKS:
            used.add(key)
            for q,_ in home:
                q[:,:3:2] += SETBACKS[key]
        # Two ground datums: raised verge (-6 mm) and lawn (-52 mm).
        # Extend exposed footings only; do not lower decks or windows.
        p = core[:4,:3:2]
        if not any(np.all(p>=v.min(0)) and np.all(p<=v.max(0)) for v in turf):
            core[core[:,1]<-.041,1] = -.058
            extended += 1
    if used != SETBACKS.keys():
        raise ValueError("survey control points changed")
    streets = streetwork(table)
    from facades import balconies, venue
    details = balconies(scene,homes)
    details["venue_windows"] = venue(scene)
    rebuilt = towers(scene)
    after = clearance(rebuilt,table)
    if (any(q["overlaps"] for q in after.values()) or
        after["envelope_envelope"]["minimum_m"] < 3.0 or
        after["envelope_street"]["minimum_m"] < 2.0):
        raise ValueError(f"insufficient skyline separation {after}")
    return dict(buildings=len(homes), moved=len(used), footings_extended=extended,
                boxes_before=sum(map(len,homes)), boxes_after=sum(map(len,rebuilt)),
                **streets, **details, before=before, after=after)
