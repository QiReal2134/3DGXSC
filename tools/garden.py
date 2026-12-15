"""Clear the garden's curving sett paths using the authored path polygons."""
import numpy as np


def paths(scene):
    surfaces = []
    for b in scene:
        if b.name.startswith("16  花园") and b.material in {"archPaving", "archStone"}:
            tops = b.v[b.t, :3]
            walk = (np.ptp(tops[:,:,1], axis=1)<.0001) & (tops[:,0,1]>.214)
            surfaces.append(tops[walk,:,::2])
    return np.concatenate(surfaces).astype(float)


def distance(xz, tris):
    """Exact unsigned horizontal clearance to a union of closed triangles."""
    if not len(tris):
        return np.full(len(xz), np.inf)
    edge = np.roll(tris, -1, axis=1)-tris
    le = (edge*edge).sum(-1)
    ab = np.maximum(1.e-12,le)
    out = []
    for start in range(0, len(xz), 128):
        d = xz[start:start+128, None, None, :]-tris
        sign = d[:,:,:,0]*edge[:,:,1]-d[:,:,:,1]*edge[:,:,0]
        inside = (sign.min(-1)>=0) | (sign.max(-1)<=0)
        proj = np.clip((d*edge).sum(-1)/ab, 0, 1)
        diff = d-proj[:,:,:,None]*edge
        d2 = np.min((diff*diff).sum(-1), axis=2)
        out.append(np.sqrt(np.where(inside, 0., d2).min(1)))
    return np.concatenate(out)


def shrubs(garden):
    cards = []
    for b in garden:
        if not b.material.startswith("bushCard"):
            continue
        parts = b.v.reshape(-1,4,10)
        cards.extend(part for part in parts if part[:2,1].mean()<.3)
    roots = np.stack([a[:2,:3].mean(0) for a in cards])
    # All 16 cards of each shrub use the same tiny authored ground offset.
    # Height alone is not unique; require local proximity as well.
    used = np.zeros(len(cards), bool)
    groups = []
    for i, p in enumerate(roots):
        if used[i]:
            continue
        sel = (np.abs(roots[:,1]-p[1])<.0000002)&(np.linalg.norm(roots[:,::2]-p[::2],axis=1)<.60)
        if sel.sum()!=16 or used[sel].any():
            raise ValueError("unexpected garden shrub")
        used[sel] = True
        groups.append([cards[k] for k in np.flatnonzero(sel)])
    return groups


def locations(groups):
    return np.stack([np.stack(g)[:,:2,::2][:,:,:2].mean((0,1)) for g in groups])


def clear_trees(garden, footprint):
    objects = {b.material:b.v for b in garden}
    soil = objects["soil"].reshape(-1,72,10)
    trees = (soil[:,:,:3:2].min(1)+soil[:,:,:3:2].max(1))*.5
    bark = objects["bark"].reshape(-1,456,10)
    twigs = objects["twig"].reshape(-1,24,24,10)
    if len(bark)!=len(twigs) or len(soil)!=16:
        raise ValueError("garden tree layout changed")
    # Re-associate all 120 peripheral and seven leader sprays by matching
    # the lower edge midpoint to its exact twig tip, not a nearest tree guess.
    tips = np.concatenate([twigs[:,:,-4:,:3].mean(2),
                           bark[:,89:96,:3].mean(1)[:,None,:]],axis=1)
    owner = [[] for _ in bark]
    for b in garden:
        if not b.material.startswith("leafCard"):
            continue
        cards = b.v.reshape(-1,4,10)
        for begin in range(0,len(cards),128):
            group = cards[begin:begin+128]
            stem = group[:,:2,:3].mean(1)
            sq = ((stem[:,None,:]-tips.reshape(-1,3))**2).sum(2)
            if sq.min(1).max()>.00001:
                raise ValueError("detached tree branch")
            for index,card in zip(sq.argmin(1)//25,group):
                owner[index].append(card)
    if any(len(cards)!=127 for cards in owner):
        raise ValueError("incomplete tree canopy")
    before = distance(trees,footprint)
    moves = []
    supported = range(1,16,3)
    for i in np.flatnonzero(before < .802):
        p = trees[i].copy()
        nearby = footprint[((footprint.max(1)>p-4).all(1))&((footprint.min(1)<p+4).all(1))]
        a = np.arange(560)*2.39996323
        candidates = p+np.sqrt(np.arange(1,len(a)+1))[:,None]*.128*np.stack([np.cos(a),np.sin(a)],axis=1)
        in_bed = ((candidates>[-1.35,-46.5])&(candidates<[52.83,-28.84])).all(1)
        gap = np.linalg.norm(candidates[:,None,:]-np.delete(trees,i,axis=0),axis=2).min(1)
        cand = candidates[in_bed&(gap>3.0)]
        free = np.flatnonzero(distance(cand,nearby)>.83)
        if not len(free):
            raise ValueError("no free tree site on lawn")
        target = cand[free[0]]
        delta = target-p
        parts = [soil[i],bark[i],twigs[i].reshape(-1,10),*owner[i]]
        if i in supported:
            k = list(supported).index(i)
            parts.extend([objects["wood"][k*108:(k+1)*108],objects["meshgreen"][k*60:(k+1)*60]])
        for obj in parts:
            obj[:,:3:2] += delta
        trees[i] = target
        moves.append(dict(tree=int(i),xz_before=p.astype(float).round(3).tolist(),
                          xz_after=target.round(3).tolist(),parts=len(parts)))
    after = distance(trees,footprint)
    if after.min()<.80:
        raise ValueError("tree/sett conflict")
    return trees, {"trees_examined":len(trees),"tree_moves":moves,
                   "min_tree_to_path_m":[round(float(d.min()),4) for d in (before,after)]}


def clear_garden(scene):
    garden = [b for b in scene if b.name.startswith("16  花园")]
    footprint = paths(garden)
    trees, report = clear_trees(garden, footprint)
    groups = shrubs(garden)
    centres = locations(groups)
    orig = centres.copy()
    every = np.stack([np.stack(g)[:,:,:3:2] for g in groups])
    radii = np.linalg.norm(every-centres[:,None,None,:], axis=-1).max((1,2))
    clearance = np.clip(radii*.93+.045, .48, 1.23)
    before = distance(centres,footprint)
    moved = []
    for j in np.argsort(before-clearance):
        if before[j]>=clearance[j]:
            continue
        xz = centres[j]
        nearby = footprint[((footprint.max(1)>xz-5).all(1))&((footprint.min(1)<xz+5).all(1))]
        # Search nearest free land, not an arbitrary vertical offset or a
        # global shrink. Keep the original size, layers and petal clusters.
        a = np.arange(420)*2.39996323
        candidates = xz+np.sqrt(np.arange(1,len(a)+1))[:,None]*.16*np.stack([np.cos(a),np.sin(a)],axis=1)
        in_bed = ((candidates>[-1.63,-47.35])&(candidates<[52.8,-28.62])).all(1)
        away = (candidates[:,0]>15.65)|(candidates[:,1]<-35.65)
        gap = np.linalg.norm(candidates[:,None,:]-trees,axis=2).min(1)
        nearest = np.linalg.norm(candidates[:,None,:]-np.delete(centres,j,axis=0),axis=2).min(1)
        safe = in_bed & away & (gap>.754) & (nearest>.55)
        cand = candidates[safe]
        available = distance(cand,nearby)
        hits = np.flatnonzero(available>=clearance[j])
        if not len(hits):
            raise ValueError("planting clearance search failed")
        centres[j] = cand[hits[0]]
        moved.append(int(j))
    delta = centres-orig
    blossoms = 0
    for b in garden:
        if b.material not in {"rustBloom","petal","flower"}:
            continue
        for flower in b.v.reshape(-1,50,10):
            x,y,z = flower[:,:3].mean(0)
            if not (-3<x<54 and -48<z<-28 and y<.83):
                continue
            j = np.linalg.norm(orig+[.21,.31]-[x,z],axis=1).argmin()
            if j in moved:
                flower[:,:3:2] += delta[j]
                blossoms += 1
    for j in moved:
        for branch in groups[j]:
            branch[:,:3:2] += delta[j]
    after = distance(locations(groups),footprint)
    if np.any(after+.00005<clearance):
        raise ValueError("garden clearance mismatch")
    return {**report,"shrubs":len(groups),"relocated":len(moved),"flowers_moved":blossoms,
            "path_centres_before":int((before<.001).sum()),"path_centres_after":int((after<.001).sum()),
            "min_centre_to_path_m":round(float(after.min()),4),
            "tree_path_clearance_m":distance(trees,footprint).round(3).tolist()}
