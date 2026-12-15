"""Blender background test: independent triangle/triangle checks, in metres.

blender -b --factory-startup --python-exit-code 3 -P tools/check_fit.py -- before.gxp after.gxp
"""
import sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from prepare_scene import blocks, parse, xpress, require, sha
from itertools import combinations
from context_city import towers, street_objects, street_trees, boxes


def check_city(mesh, repaired):
    """Test actual triangles, not only the plan rectangles used to place them."""
    def merged(parts):
        positions, triangles, count = [], [], 0
        for q,t in parts:
            positions.extend(q[:,:3].tolist())
            triangles.extend((t+count).tolist())
            count += len(q)
        return BVHTree.FromPolygons(positions,triangles,all_triangles=True)

    buildings = towers(mesh)
    blocks = [merged(home) for home in buildings]
    street = street_objects(mesh)
    trees = street_trees(street)
    require(len(trees)==130 and len(blocks)==61, "incomplete blocks or trees")
    def street_group(*keys):
        return merged((street[key].v,street[key].t) for key in keys)
    roads = street_group("asphalt")
    lanes = merged((b.v,b.t) for b in mesh if b.name.startswith("01  ") and b.material=="lane")
    beds = street_group("cityLawn")
    wood = street_group("bark","twig")
    crowns = street_group("leafCard0","leafCard1","leafCard2","leafCard3")
    venue = merged((b.v,b.t) for b in mesh if b.name.startswith("ENV 02"))
    result = {"tower/tower":sum(len(a.overlap(b)) for a,b in combinations(blocks,2)),
              "tree/street":len(wood.overlap(roads)), "bed/street":len(beds.overlap(roads)),
              "tree/school lane":len(wood.overlap(lanes)), "bed/school lane":len(beds.overlap(lanes))}
    for key,other in (("street",roads),("venue",venue),("street trees",wood),
                      ("leaf planes",crowns),("beds",beds),("school lane",lanes)):
        result["tower/"+key] = sum(len(a.overlap(other)) for a in blocks)
    # Include intra-building checks. Select whole boxes by their measured
    # profiles, without importing the coordinates or placement algorithm.
    panels, lips, hoods, shell = [], [], [], []
    for home in buildings[:21]:
        for q,t in home:
            depth,width = np.linalg.norm(np.diff(q[:3,:3:2],axis=0), axis=1)
            height = np.ptp(q[:,1])
            group = shell
            if 5.97 < width < 6.18 and height>17 and .63 < depth < 1.4:
                group = panels
            elif 5.97 < width < 6.32 and .155 < height < .195 and .26 < depth < .68:
                group = lips
            elif .132 < height < .134:
                group = hoods
            group.append((q,t))
    require(len(panels)==84, "balcony panel inventory")
    glazing, sills, backing = (merged(items) for items in (panels,lips,shell))
    result["bay/sill"] = len(glazing.overlap(sills))
    result["bay/walls"] = len(glazing.overlap(backing))
    result["sill/walls"] = len(sills.overlap(backing))
    if repaired:
        require(len(lips)==1244 and len(hoods)==1104, "missing apartment shades")
        shade = merged(hoods)
        result["hood/others"] = sum(len(shade.overlap(b)) for b in (glazing,sills,backing))
        old = {"artGlass":40, "artCast":45, "artRed":90, "dark":320}
        originals, added = [], []
        for b in mesh:
            if not b.name.startswith("ENV 02"):
                continue
            if b.material not in old:
                originals.append((b.v,b.t))
            else:
                items = list(boxes(b))
                originals.extend(items[:old[b.material]])
                added.extend(items[old[b.material]:])
        new = merged(added)
        result["new venue windows/shell"] = len(new.overlap(merged(originals)))
        result["new venue windows/trees"] = len(new.overlap(wood))+len(new.overlap(crowns))
    print("City triangle intersections (61 towers; 130 trees)",result)
    if repaired:
        require(not any(result.values()),"city clearance regression")
    # The original 12 'ivory' parts were walls, including 17 mm of
    # overlap inside the lamp casting. Test the working output materials
    # and the actual transferred flag, not just the scene-builder report.
    new={b.material:b for b in mesh if b.name.startswith("ENV 07")}
    def group(batches):
        return merged((b.v,b.t) for b in batches)
    fence=group(b for b in mesh if b.name.startswith(("18a  ","21  ")))
    roadside=group(b for b in mesh if b.name.startswith("01a  ") or
                   b.name.startswith("树冠 · 支梢 ") and b.v[:,0].max()>76.)
    if not new:
        mast=street_group("cityDark")
        print("Original lamp intersections", {"lens/case+arm":len(mast.overlap(street_group("ivory"))),
                "pole/fence":len(mast.overlap(fence)), "pole/branches":len(mast.overlap(wood))+len(mast.overlap(crowns))})
        return
    mast,head,lens,walk,kerb,paint=(group([new[k]]) for k in
        ["cityMast","streetCase","streetLED","cityWalk","cityKerb","lanePaint"])
    trees8=[b for b in mesh if b.name.startswith("ENV 08")]
    new_crown=group(trees8)
    new_stem=group(b for b in trees8 if b.material in {"bark","twig"})
    ntrees=next(len(b.v)//240 for b in trees8 if b.material=="bark")
    require(ntrees>90 and len(trees8)==6,"incomplete avenue")
    cases=list(boxes(new["streetCase"]))
    lights=list(boxes(new["streetLED"]))
    require(len(lights)==len(cases)>=72 and new["streetLED"].flags&2064==2064 and
            new["streetLED"].header[16]>1.35,"missing street luminaires")
    for (lens_v,_),(head_v,_) in zip(lights,cases):
        gap=head_v[:,1].min()-lens_v[:,1].max()
        delta=lens_v[:,:3:2].mean(0)-head_v[:,:3:2].mean(0)
        require(.00015<gap<.00025 and np.linalg.norm(delta)<.00025,"lamp misregistration")
    # A downward ray from every support plane must land on a real paved
    # face just below, not the underlay, a flower bed, or an access lane.
    pavement=group([new["cityWalk"]]+[b for b in mesh if (b.name.startswith("01  ") and b.material=="stone")
                    or (b.name.startswith("01a  ") and b.material=="pave")])
    contact=[]
    for pole in new["cityMast"].v.reshape(len(cases),-1,10):
        y=float(pole[:,1].min())
        base=pole[pole[:,1]<y+.001,:3]
        for position in base:
            _,_,_,distance=pavement.ray_cast(position,(0,-1,0),.002)
            require(distance is not None and .00004<distance<.00024, "unsupported street mast")
            contact.append(distance)
    def pairs(a,*others):
        return sum(len(a.overlap(b)) for b in others)
    result={"lens/case":pairs(lens,head), "mast/head+lens":pairs(mast,head,lens),
            "mast/fence+gate":pairs(mast,fence), "mast/school sidewalk":pairs(mast,roadside),
            "lamp/branches":sum(pairs(t,wood,crowns,new_crown) for t in (mast,head,lens)),
            "mast/paving":pairs(mast,roads,walk,kerb,lanes,pavement),
            "new trees/towers":pairs(new_crown,*blocks),"new trees/street":pairs(new_crown,roads),
            "new trunks/walk":pairs(new_stem,walk,kerb),"walk/curb":pairs(walk,kerb),
            "walk/street+beds":pairs(walk,roads,beds),"kerb/street+beds":pairs(kerb,roads,beds),
            "walk+kerb/towers":pairs(walk,*blocks)+pairs(kerb,*blocks),
            "crossing/old paint":pairs(paint,street_group("concreteCurb"))}
    print("Street furniture",len(cases),"lights;",ntrees,"new trees; measured base gaps mm",
          round(min(contact)*1000,3),round(max(contact)*1000,3),result)
    require(not any(result.values()),"street fixture interference")
    marking={b.material:b for b in mesh if b.name.startswith("01b  ")}
    require(set(marking)=={"schoolPaint","schoolBox"},"missing school paint")
    depths=[]
    for b in marking.values():
        require((b.flags&256) and not (b.flags&8192),"paint is not a step")
        for p in np.vstack([b.v[:,:3],b.v[b.t,:3].mean(1)]):
            _,_,_,height=lanes.ray_cast(p,(0,-1,0),.003)
            require(height is not None and .00081<height<.00105,"marking outside perimeter")
            depths.append(height)
    require(not pairs(group([marking["schoolBox"]]),group([marking["schoolPaint"]])),
            "dash in keep-clear panel")
    print("School paint: supported samples",len(depths),"gap mm",
          round(min(depths)*1000,3),round(max(depths)*1000,3))
    far=[b for b in mesh if b.name.startswith("ENV 09")]
    bodies=[merged([(q,t)]) for b in far if b.material.startswith('rearBay') for q,t in boxes(b)]
    neighbour=sum(len(a.overlap(b)) for a,b in combinations(bodies,2))
    outer=group(far)
    contact=pairs(outer,roads,mast,head,lens,walk,kerb,new_crown,*blocks)
    require(len(bodies)>90 and not neighbour and not contact,"distant infill interference")
    print("Scenic infill",len(bodies),"block/block",neighbour,"block/original street",contact)


def check_joinery(mesh, enforce):
    """Actual triangle pairs on the shared room, before GPU instancing.

    Each group is assembled from the decoded GXP, not the source layout.
    Contact between the two charts of a sewn seam, bolts and their own
    top faces, and dirt/roots in a pot are not independent parts.
    """
    def select(number):
        return {b.material:b for b in mesh if b.name.startswith("CL8H · "+number)}
    front, rear, cases, desks = map(select, ("02","12","07","08"))
    def tree(group, keys, mask=None):
        pts, faces = [], []
        for key in keys.split():
            b=group[key]
            t=b.t if mask is None else b.t[mask(b)]
            require(len(t)>0, "empty fit selection: "+key)
            faces.extend((t+len(pts)).tolist())
            pts.extend(b.v[:,:3].tolist())
        return BVHTree.FromPolygons(pts,faces,all_triangles=True)
    def count(a,*others):
        return sum(len(a.overlap(b)) for b in others)
    new="curtainBraid" in front
    if enforce:
        require(new and "windowSeal" in front and len(front["day"].v)==12 and
                len(front["silver"].v)>6*24, "incomplete window assembly")
    cloth=tree(front,"blind blind2"+(" curtainBraid" if new else ""))
    sill=tree(front,"skim")
    inner,outer=tree(front,"stile"),tree(rear,"stile")
    sash,lever=tree(front,"sash"),tree(front,"silver")
    glazing=tree(front,"day")
    ledge,body,plinth=(tree(cases,k) for k in ("binGray","lockerSide","lockerSeam"))
    # The yellow batch also holds a bottle in the cleaning alcove.
    # Only the 44 numbered door labels are in front of the casework.
    def bank(b):
        p=b.v[b.t,:3]
        return (p[:,:,2].max(1)<-16.70)&(p[:,:,0].min(1)>19.21)
    panels=tree(cases,"yellowDoor lockerGrey",bank)
    badges=tree(cases,"sheet",bank)
    bezel=tree(cases,"schoolMetal")
    cavities=tree(cases,"lockerRecess")
    steel,adjust,trays=(tree(desks,k) for k in ("schoolTube","schoolMetal","tray"))
    collars=tree(desks,"rubber",lambda b:b.v[b.t,1].min(1)>5.80)
    result={
        "curtain/cabinet":count(cloth,body,ledge,panels),
        "curtain/rail":count(cloth,tree(front,"sheet")),
        "curtain/window":count(cloth,glazing,sash,lever,inner,sill),
        "sill/cabinet":count(sill,body,ledge),
        "sill/frames":count(sill,inner,outer,tree(rear,"archClad frameGray")),
        "inner/outer":count(inner,outer),
        "inner/outer lip":count(inner,tree(rear,"sash")),
        "sash/frame":count(sash,inner),
        "handle/sash":count(lever,sash,inner),
        "glazing/surround":count(glazing,inner,outer,sash,sill,tree(rear,"sash")),
        "locker/caps":count(body,ledge,plinth),
        "locker/doors":count(panels,body,ledge,plinth),
        "doors/badges":count(panels,badges),
        "doors/pulls":count(panels,bezel,cavities),
        "pulls/recess":count(bezel,cavities),
        "tray/tube":count(trays,steel),
        "tray/adjuster":count(trays,adjust),
        "adjuster/tube":count(adjust,steel),
        "collar/tube":count(collars,steel),
    }
    if new:
        result["seal/frame"]=count(tree(front,"windowSeal"),inner,glazing,sash)
        result["pull/latch"]=count(tree(cases,"catch11"),bezel,cavities,panels)
        result["lock/front"]=count(tree(cases,"key11"),panels,bezel,tree(cases,"keySlot11"))
        result["number/badge"]=count(tree(cases,"sash",bank),badges)
        # A missing batch or label must not look like zero interpenetration.
        for k,n in (("sheet",44),("lockerGrey",22),("yellowDoor",22)):
            require(int(bank(cases[k]).sum())==n*92,"incomplete locker selection: "+k)
    print("Room joinery triangle pairs:",result)
    if enforce:
        require(not any(result.values()),"classroom assembly interference")


def check_signage(mesh,enforce):
    def tree(batch):
        return BVHTree.FromPolygons(batch.v[:,:3].tolist(),batch.t.tolist(),all_triangles=True)
    def item(prefix,key):
        return next(b for b in mesh if b.name.startswith(prefix) and b.material==key)
    gate=item('21  ','archLED')
    legend=next(b for b in mesh if b.name=='高新三初欢迎您')
    clearance=round(1000*float(legend.v[:,0].min()-gate.v[:,0].max()),3)
    letters=len(tree(gate).overlap(tree(legend)))
    print("School entrance letters/LED triangle pairs",letters,"gap mm",clearance)
    panels={b.material:tree(b) for b in mesh if b.name.startswith('CL8H · 05')}
    rail=tree(item('CL8H · 01','sheet'))
    pairs={"board/dado":sum(len(rail.overlap(panels[k])) for k in ["sheet","bronze"]),
           "frame/slate":len(panels["bronze"].overlap(panels["chalkB"]))}
    if "noticePrint11" not in panels:
        pairs["fake rules/paper"]=sum(len(panels[k].overlap(panels[q]))
             for k in ["silver","titleOrange","felt"] for q in ["vellum","paper"])
    else:
        for k in ["noticePrint11","noticePaper11","noticePin11"]:
            pairs[k+"/board"]=len(panels[k].overlap(panels["sheet"]))
            pairs[k+"/rail"]=len(panels[k].overlap(rail))
        pairs["pins/print"]=len(panels["noticePin11"].overlap(panels["noticePrint11"]))
        pairs["slate/print"]=len(panels["slateArt11"].overlap(panels["bronze"]))
    print("Rear slate and bulletin boards:",pairs)
    if enforce:
        require("noticePrint11" in panels and not any(pairs.values()),"bulletin support or pin intersection")
        require(not letters and .29<clearance<.36 and legend.flags&16,"entrance letter fit or material")


def evaluate(path, enforce=False):
    for key, raw, size in blocks(path):
        if key == "campus.mesh":
            raw = xpress(raw, size) if size else raw
            break
    mesh = parse(raw)
    table = {b.material:b for b in mesh if b.name.startswith("CL8H · 08")}
    print("MESH", path, sha(raw))
    check_joinery(mesh, enforce)
    check_signage(mesh, enforce)
    check_city(mesh, "binding11" in table)
    def tree(selection):
        verts, faces = [], []
        for key, which in selection.items():
            b = table[key]
            faces += (b.t[which(b)]+len(verts)).tolist()
            verts += b.v[:, :3].tolist()
        require(len(faces) > 0, "empty test selection")
        return BVHTree.FromPolygons(verts, faces, all_triangles=True)
    def all_faces(b):
        return slice(None)
    def above(b):
        return b.v[b.t, 1].min(1) >= 6.242
    # The exporter emits 24 vertices per box and 72 per cylinder. Split
    # using the component height, not each triangle: bottle caps are flat.
    def tall_parts(b):
        groups = b.v[:, 1].reshape((-1, 24))
        tall = np.ptp(groups, axis=1) > .025
        return tall[b.t[:, 0]//24]
    def boxes(b):
        return above(b) & ~tall_parts(b)
    def cylinder(b):
        return above(b) & tall_parts(b)
    bags = tree({k:all_faces for k in table if k.startswith(("schoolBag","bag"))})
    pencils = tree({k:all_faces for k in table if k.startswith("pencil") or k=="classInk"})
    books = tree({**{k:boxes for k in ["paper","rosePaper","felt","sage","ochre","sheet"]},
                  **{k:all_faces for k in table if k in {"binding11","bookRule11","edgeInk11","labelFoil11","coverPrint11"}}})
    tables = tree({k:all_faces for k in ["desk","deskCover","deskHem","tray","schoolMetal"]})
    rails = tree({"schoolTube":all_faces,"rubber":all_faces})
    chairs = tree({"seatBlue":all_faces})
    # Independent height bands in the exported template. Test all steel
    # against both seat parts; omit only the desk's sliding rubber collars
    # (a deliberate sleeve joint, well above the eight rubber feet).
    def backs(b):
        return b.v[b.t,1].min(1)>6.045
    def pans(b):
        return b.v[b.t,1].max(1)<5.96
    def feet(b):
        return b.v[b.t,1].max(1)<5.56
    steel = tree({"schoolTube":all_faces})
    forms = {"foot/tube":tree({"rubber":feet}),"seat pan/tube":tree({"seatBlue":pans}),
             "back/tube":tree({"seatBlue":backs})}
    joins = {k:len(steel.overlap(v)) for k,v in forms.items()}
    print("Seat assembly triangle intersections per classroom:",joins)
    if len(table["seatBlue"].v)!=42*1188:
        require(not any(joins.values()), "seat shell or pedestal interference")
    bottles = tree({**{k:cylinder for k in ["bottle","sheet","felt","schoolMetal","sash"] if k in table},
                    **{k:all_faces for k in table if k.startswith("vessel")}})
    data = {}
    for key, a, b in [("bag/rail", bags, rails), ("pencil/book", pencils, books),
                      ("bottle/book",bottles,books), ("pencil/bottle", pencils, bottles),
                      ("seat/desk",chairs,tables), ("bag/seat",bags,chairs),
                      ("bag/desk",bags,tables), ("pencil/desk",pencils,tables),
                      ("book/desk",books,tables), ("bottle/desk",bottles,tables)]:
        data[key] = len(a.overlap(b))
    print("Triangle intersections per classroom:", data)
    table = {b.material:b for b in mesh if b.name.startswith("16  花园")}
    pavement = tree({"archPaving":all_faces, "archStone":all_faces})
    trunks = tree({"bark":all_faces,"soil":all_faces})
    hedge = tree({k:all_faces for k in table if k.startswith("bushCard")})
    garden = {"trunks+rootbeds/path":len(trunks.overlap(pavement)),
              "shrub_planes/path":len(hedge.overlap(pavement))}
    print("Garden overlaps (conservative unmasked branch planes)",garden)
    # Seven planters are incorrectly named after the nearby book machine in
    # the source model. Include the full assembly, not just the timber pot.
    table = {b.material:b for b in mesh if b.name.startswith("31  ")}
    selection = {k:all_faces for k in table if k.startswith("bushCard")}
    if "gardenOak11" in table:
        selection.update({k:all_faces for k in table if k in {"gardenOak11","gardenHoop11","soil","botany11"}})
    else:
        selection.update({k:lambda b:b.v[b.t,2].min(1)>-49. for k in ("wood","clay","red","yellow")})
    beds=tree(selection)
    shelf=tree({"pale":all_faces})
    panels=tree({"glass":all_faces})
    terminal=tree({"dark":all_faces})
    protective=tree({"lite":all_faces})
    books_outside=tree({k:(lambda b:b.v[b.t,2].max(1)<-51.7)
                for k in table if k in {"clay","blue","yellow","teal","wood2","concrete","spinePrint11"}})
    outdoor={"beds/path":len(beds.overlap(pavement)), "ledge/glass":len(shelf.overlap(panels)),
             "books/ledge":len(books_outside.overlap(shelf)), "books/glass":len(books_outside.overlap(panels)),
             "terminal/touch glass":len(terminal.overlap(protective))}
    housing=tree({"snow":all_faces})
    frame=tree({"kioskJamb11":all_faces,"kioskSeal11":all_faces}) if "kioskJamb11" in table else None
    table = {b.material:b for b in mesh if b.name.startswith("27  主楼")}
    plinth=tree({"archReveal":all_faces})
    outdoor["case/plinth"]=len(housing.overlap(plinth))
    if frame:
        outdoor["trim/adjacent parts"]=sum(len(frame.overlap(obj)) for obj in (plinth,housing,shelf,panels,books_outside))
    print("Outdoor bookcases and raised beds",outdoor)
    if frame:
        require(not any(outdoor.values()),"outdoor cabinet or raised beds intersect")
    # Additional regressions apply only to the new topology. Check all
    # printed spines against shelf sides & boards, and ceramic bases against
    # their support. Root tips intentionally go into soil, not the shell.
    table = {b.material:b for b in mesh if b.name.startswith("LIB8 · 03")}
    book_blocks = tree({k:all_faces for k in table if k not in {"maple","cedar","oak"}})
    cedar = tree({"cedar":all_faces})
    embedded = len(book_blocks.overlap(cedar))
    print("Library book / case back and ledge triangle contacts", embedded)
    if "spinePrint11" in table:
        require(not embedded, "library blocks still embedded in cedar")
        spine = tree({"spinePrint11":all_faces})
        frame = tree({k:all_faces for k in ["maple","cedar","oak"]})
        table = {b.material:b for b in mesh if b.name.startswith("CL8H · 07")}
        clay = tree({k:all_faces for k in ["bisque11","potClay","terracotta11"]})
        top = tree({"binGray":all_faces})
        nursery = tree({"botany11":all_faces})
        extra = {"spine/shelf":len(spine.overlap(frame)),
                 "pot/shelf":len(clay.overlap(top)),
                 "plant/ceramic":len(nursery.overlap(clay))}
        table = {b.material:b for b in mesh if b.name.startswith("CL8H · 06")}
        nook = tree({"spinePrint11":all_faces})
        shelf = tree({"sheet":all_faces})
        extra["reading corner/shelf"] = len(nook.overlap(shelf))
        print("New mesh-only checks", extra)
        require(not any(extra.values()),"binding or nursery crossings")
    return data, garden

if __name__ == "__main__":
    src, dst = map(Path, sys.argv[sys.argv.index("--")+1:])
    (a, ga), (b, gb) = evaluate(src), evaluate(dst,True)
    print("ALL EIGHT ROOMS", sum(a.values())*8, "->", sum(b.values())*8)
    require(not any(b.values()), "review remaining triangle pairs")
    require(not any(gb.values()), "garden crossings")
    print("PASS independent furniture, prop, garden and city BVH checks")
