"""Bind the original artwork in tools/print_atlas.cpp to physical book faces."""
import numpy as np

ATLAS=np.array([3584,2048])


def cut(batch, discard):
    keep = batch.t[~discard]
    used, indices = np.unique(keep, return_inverse=True)
    batch.v = batch.v[used]
    batch.t = indices.reshape(-1,3).astype("<u4")


def artwork(Batch, prefix, key, vv, tt, depth):
    v, t = np.concatenate(vv), np.concatenate(tt).astype("<u4")
    header = [0, 1048576|8192, len(v), len(t), len(t),
              (prefix+" · "+key).encode("utf8"), key.encode("ascii"),
              b"", b"", .976,.969,.939,depth,0.,1.,0.,0.,.33,.12]
    return Batch(header, v, t)


def jackets(scene, Batch):
    """Replace only the two top triangles. Keep all page blocks, labels,
    authored rotations, metal trim, support planes and underside geometry.
    """
    vv, tt, count = [], [], 0
    for b in scene:
        if not b.name.startswith("CL8H · 08") or b.material not in {"ochre","rosePaper","sage","felt","paper"}:
            continue
        v = b.v.reshape(-1,24,10)
        covers = (v[:,:,1].min(1)>6.242) & (np.abs(np.ptp(v[:,:,1],axis=1)-.003)<.000008)
        if not covers.any():
            continue
        top = covers[b.t[:,0]//24] & ((b.t[:,0]%24)//4==1)
        if top.sum()!=covers.sum()*2:
            raise ValueError("expected a four-corner notebook cover")
        for obj in v[covers]:
            face = obj[4:8].copy()
            # The long edge runs toward the pupil. Horizontal U follows the
            # paper label, not world X. Inset for filtered atlas mips.
            variant = {"ochre":0, "rosePaper":1, "sage":3, "felt":2, "paper":4}[b.material]
            if variant==2 and count%2:
                variant=5
            if variant==3 and count%2:
                variant=4
            # The two ochre workbooks on a shared desk used to repeat
            # the same mathematics cover. Keep the lower copy and give
            # the upper, offset exercise book its own printed jacket.
            if variant==0 and face[:,1].mean()>6.275:
                variant=5
            origin = np.array([1024+512*(variant%2),682*(variant//2)])
            face[:,6:8] = (origin+np.array([[3,3],[3,679],[509,679],[509,3]]))/ATLAS
            vv.append(face)
            tt.append(np.array([[0,1,2],[0,2,3]])+4*count)
            count+=1
        b.t = b.t[~top]  # retain box strides for independent fitting checks
    if count!=23:
        raise ValueError("notebook inventory changed")
    scene[:] = [b for b in scene if len(b.t)]
    scene.append(artwork(Batch, "CL8H · 08 课堂笔记", "coverPrint11", vv, tt, .585))
    return count


def ledges(scene):
    """Undo the 32.5 mm book/backboard overlap in the four low wall cases.
    The previous solid back occupied the same space as the books. Recess it,
    then give every row a horizontal bearing surface, with a 0.12 mm fit.
    """
    b=next(b for b in scene if b.name.startswith("LIB8 · 03") and b.material=="cedar")
    supports, faces = [], []
    for i,block in enumerate(b.v.reshape(-1,24,10)):
        if abs(np.ptp(block[:,2])-.107)>.00005:
            continue
        q=block.copy()
        plus=float(block[:,2].mean())<4.
        sign=1 if plus else -1
        bottom=float(block[:,1].min())
        plane=float((block[:,2]*sign).max())
        front=sign*block[:,2] > plane-.05
        # Back-to-front depth 51.8 mm, no coincident faces on the oak case.
        block[:,2]=sign*np.where(front,plane-.0375,plane-.0893)
        q[:,2]=sign*np.where(front,plane+.0815,plane-.03736)
        q[:,1]=np.where(q[:,1]>bottom+.1,bottom+.00388,bottom-.01912)
        q[:,8:10]=0
        for mesh in (block,q):
            mesh[:,6]=np.where(abs(mesh[:,3])>.5,-mesh[:,2],mesh[:,0])/2.3
            mesh[:,7]=1+np.where(abs(mesh[:,4])>.5,mesh[:,2],-mesh[:,1])/1.28
        face=b.t[b.t[:,0]//24==i]%24
        faces.append(face+len(b.v)+24*len(supports))
        supports.append(q)
    if len(supports)!=12:
        raise ValueError("expected four three-tier wall cases")
    b.v=np.concatenate([b.v,*supports])
    b.t=np.concatenate([b.t,*faces]).astype("<u4")
    return len(supports)


def rolled_spine(vv, tt, count, f, style, axis, sign, a=0., beta=1., depth=.0026):
    """Ten vertices, four curved strips and one inset atlas cell."""
    origin = np.array([128*(style%8),512*(style//8)])
    right = -sign if axis==0 else sign
    points = []
    for j, s in enumerate((0.,.092,.5,.908,1.)):
        u = a+(beta-a)*s
        q = ((1-u)*f[:2]+u*f[2:]).copy()
        q[:,8:10] = 0  # no ghosts from the old strip labels
        q[:,axis] += sign*(depth*np.sin(s*np.pi)**.61)
        q[:,3+2-axis] = right*.24*(2*s-1)
        q[:,3:6] /= np.hypot(1,.24*(1-2*s))
        q[:,6:8] = (origin+np.array([[2+124*s,4],[2+124*s,508]]))/ATLAS
        points.append(q)
        if j:
            tt.append(np.array([[0,1,3],[0,3,2]])+count+2*(j-1))
    vv.append(np.concatenate(points))
    return count+10


def reading_corner(scene, Batch):
    """Replace the labels, not the mixed sign lettering or the shelf."""
    vv, tt, count, tags = [], [], 0, 0
    rng = np.random.default_rng(110647)
    for b in scene:
        if not b.name.startswith("CL8H · 06"):
            continue
        v = b.v
        if b.material=="sheet":
            size = np.ptp(v.reshape(-1,24,10)[:,:,:3], axis=1)
            blank = np.max(abs(size-[.009,.024,.037]),axis=1)<.00002
            tags += int(blank.sum())
            cut(b, blank[b.t[:,0]//24])
            continue
        if b.material not in {"felt","walnut","leafDark","paper","schoolSign","ochre","sage"}:
            continue
        sides = (abs(v[:,0]-27.067)<.00002) | (abs(v[:,0]-27.305)<.00002)
        inside = (v[:,2]>-17.51) & (v[:,2]<-16.726) & (v[:,1]<7.06)
        ids = np.flatnonzero(sides & inside).reshape(-1,24)
        front = np.zeros(len(v),dtype=bool)
        front[ids[:,12:16]] = True
        discard = front[b.t].all(1)
        if discard.sum()!=2*len(ids) or not np.all(v[front,3]<-.999):
            raise ValueError("unexpected upright book orientation")
        v[ids,1] -= .00088  # 0.12 mm above the real shelf
        for corners in ids[:,12:16]:
            face = v[corners]
            f = face[np.lexsort((-face[:,1],face[:,2]))]
            count = rolled_spine(vv,tt,count,f,int(rng.integers(32)),0,-1,depth=.0016)
        cut(b,discard)
    if count!=460 or tags!=46:
        raise ValueError("reading corner book inventory changed")
    scene.append(artwork(Batch,"CL8H · 06 阅读角", "spinePrint11", vv, tt, .668))
    return {"volumes":count//10, "replaced_blank_tags":tags, "copies":8}


def cabinet_frames(scene,Batch):
    """A recessed load-bearing side, sill, head and compressible gaskets.
    The existing grey plinth belongs to batch 27, not the cabinet batch.
    Its measured upper face is y=.305 m.
    """
    source=next(b for b in scene if b.name.startswith("31  一楼") and b.material=="snow")
    source.v[source.v[:,1]<.31,1]=.30516
    template=source.v[:24].copy()
    hi=template[:,:3]>template[:,:3].mean(0)
    parts={"kioskJamb11":[], "kioskSeal11":[]}
    def box(a,b,gasket=False):
        v=template.copy()
        v[:,:3]=np.where(hi,b,a)
        v[:,6]=np.where(abs(v[:,3])>.5,-v[:,2],v[:,0])*2.2
        v[:,7]=np.where(abs(v[:,4])>.5,v[:,2],-v[:,1])*2.2
        v[:,8:10]=0
        parts["kioskSeal11" if gasket else "kioskJamb11"].append(v)
    for x in (12.2,15.2,18.2):
        left,right=x-1.335,x+1.335
        box([x-1.46,.30517,-52.0418],[x+1.46,.386,-51.771])
        box([x-1.46,2.364,-52.0418],[x+1.46,2.489,-51.771])
        for edge,sign in ((left,-1),(right,1)):
            a,b=sorted([edge+sign*.004,edge+sign*.125])
            box([a,.3862,-52.0418],[b,2.3638,-51.771])
            a,b=sorted([edge+sign*.00014,edge+sign*.00384])
            box([a,.3901,-51.793],[b,2.3599,-51.777],True)
        for y in (.38618,2.36018):
            box([left-.00385,y,-51.793],[right+.00385,y+.00365,-51.777],True)
    for key,boxes in parts.items():
        v=np.concatenate(boxes)
        t=np.concatenate([source.t[:12]+24*j for j in range(len(boxes))]).astype("<u4")
        rgb,rough,metal=((.306,.337,.347),.337,.61) if key=="kioskJamb11" else ((.025,.032,.037),.647,0.)
        h=[0,8192,len(v),len(t),len(t),("31  自助图书馆 · "+key).encode("utf8"),
           key.encode("ascii"),b"",b"",*rgb,rough,metal,1.,0.,0.,.31,.18]
        scene.append(Batch(h,v,t))


def lending_library(scene,Batch):
    """Refit the exterior lending machines: their glazing sat *behind*
    the books, intersected the ledges and exposed floating coloured blocks.
    This is called after removal of the mixed-in wooden flower planters.
    """
    rng = np.random.default_rng(110915)
    vv, tt, screens = [], [], []
    count = 0
    for b in scene:
        if not b.name.startswith("31  一楼阅读角"):
            continue
        key=b.material
        if key in {"glass","lite","dark","snow","pale"}:
            if key=="snow":
                b.v[b.v[:,2]>-52.1,2]=-52.042
            elif key=="pale":
                b.v[:,2]=np.where(b.v[:,2]<-51.85,-52.0417,-51.801)
            elif key=="glass":
                b.v[:,2]=np.where(b.v[:,2]<-51.94,-51.788,-51.779)
            elif key=="dark":
                b.v[:,2]=np.where(b.v[:,2]<-51.76,-51.7787,-51.714)
                for block in b.v.reshape(-1,24,10):
                    f=block[block[:,5]>.999]
                    screen=f[np.lexsort((-f[:,1],f[:,0]))].copy()
                    screen[:,0]=screen[:,0].mean()+np.array([-.239,-.239,.239,.239])
                    screen[:,1]=1.515+np.array([.264,-.264,.264,-.264])
                    screen[:,2]=-51.71372
                    screen[:,8:10]=0
                    screen[:,6:8]=(np.array([3072,682*len(screens)])+
                             np.array([[3,3],[3,679],[509,3],[509,679]]))/ATLAS
                    screens.append(screen)
            else:
                b.v[:,2]=np.where(b.v[:,2]<-51.698,-51.7134,-51.709)
            continue
        if key not in {"teal","clay","yellow","blue","concrete","wood2"}:
            continue
        boxes=b.v.reshape(-1,24,10)
        if not np.allclose(np.ptp(boxes[:,:,[0,2]], axis=1),[.188,.060],atol=.00002):
            raise ValueError("unexpected dispenser block")
        discard=b.v[b.t[:,0],5]>.999
        if discard.sum()!=2*len(boxes):
            raise ValueError("book jackets missing")
        boxes[:,:,1]-=.00384
        boxes[:,:,2]-=rng.uniform(.022,.051,(len(boxes),1))
        for block in boxes:
            plane=block[block[:,5]>.999]
            f=plane[np.lexsort((-plane[:,1],plane[:,0]))].copy()
            # Split some wide placeholder cuboids into real bound sets.
            if rng.random()<.44:
                styles=rng.choice(32,size=4,replace=False)
                for i,style in enumerate(styles):
                    count=rolled_spine(vv,tt,count,f,style,2,1,.25*i,.25*(i+1))
            else:
                style=int(rng.integers(6))
                f[:,8:10]=0
                f[:,6:8]=(np.array([2048+512*(style%2),682*(style//2)])+
                          np.array([[3,3],[3,679],[509,3],[509,679]]))/ATLAS
                vv.append(f)
                tt.append(np.array([[0,1,3],[0,3,2]])+count)
                count+=4
        cut(b,discard)
    if len(screens)!=3 or len(vv)<165:
        raise ValueError("incomplete kiosk inventory")
    stock=artwork(Batch,"31  自助图书馆","spinePrint11",vv,tt,.672)
    stock.header[1]=8192
    signs=artwork(Batch,"31  自助图书馆","kioskPrint11",screens,
                  [np.array([[0,1,3],[0,3,2]])+i*4 for i in range(3)],.36)
    signs.header[1]=16|131072
    signs.header[16]=.55
    scene.extend((stock,signs))
    cabinet_frames(scene,Batch)
    return {"terminals":len(screens),"bound_volumes":len(vv),"positions":165}


def shelves(scene, Batch):
    """Give roll-bound spines to upright groups and original jacket art to
    face-out display volumes. Remove interpenetrating placeholder label boxes.
    """
    rng = np.random.default_rng(110642)
    vv, tt, count = [], [], 0
    groups = volumes = tags = editions = 0
    boards = ledges(scene)
    for b in scene:
        if not b.name.startswith("LIB8 · 03") or len(b.v)%24:
            continue
        boxes = b.v.reshape(-1,24,10)
        size = np.ptp(boxes[:,:,:3],axis=1)
        def match(x,z):
            return np.max(abs(size[:,::2]-[x,z]),axis=1)<.00008
        upright,wall,display=match(.223,.077),match(.105,.096),match(.204,.073)
        labels=match(.006,.051)|match(.173,.009)|match(.135,.011)
        if not (upright|wall|display|labels).any():
            continue
        tags+=int(labels.sum())
        ids=b.t[:,0]//24
        remove=labels[ids]
        # Prevent shadow acne at the coplanar contact with the wooden boards.
        boxes[upright,:,1]+=.00012
        boxes[display,:,1]-=.00088
        for k in np.flatnonzero(upright|wall|display):
            block=boxes[k]
            axis=0 if upright[k] else 2
            width_dim=2-axis
            signs=(-1,1) if axis==0 else ((1,) if block[:,2].mean()<4 else (-1,))
            if display[k]:
                pieces=1
                styles=[int(rng.integers(0,6))]
                editions+=1
            else:
                groups+=1
                pieces=int(rng.integers(2,4))+int(wall[k])
                volumes+=pieces
                styles=rng.choice(32,size=pieces,replace=False)
            widths=rng.uniform(.78,1.22,pieces)
            cuts=np.r_[0,np.cumsum(widths)/widths.sum()]
            for sign in signs:
                face=block[block[:,3+axis]*sign>.999]
                if len(face)!=4:
                    raise ValueError("shelf binding must have a rectangular back")
                remove|=(ids==k)&(b.v[b.t[:,0],3+axis]*sign>.999)
                right=-sign if axis==0 else sign
                f=face[np.lexsort((-face[:,1],right*face[:,width_dim]))]
                for a,beta,style in zip(cuts,cuts[1:],styles):
                    if display[k]:
                        origin=np.array([2048+512*(style%2),682*(style//2)])
                        coords=np.array([[3,3],[3,679],[509,3],[509,679]])
                        card=f.copy()
                        # The removed raised tag cast two dark bands onto this chart.
                        # Let the new jacket receive live shelf occlusion instead.
                        card[:,8:10]=0
                        card[:,6:8]=(origin+coords)/ATLAS
                        vv.append(card)
                        tt.append(np.array([[0,1,3],[0,3,2]])+count)
                        count+=4
                        continue
                    count=rolled_spine(vv,tt,count,f,style,axis,sign,a,beta)
        cut(b,remove)
    if (groups,tags,editions)!=(964,482,144):
        raise ValueError("unexpected shelf inventory")
    scene[:] = [b for b in scene if len(b.t)]
    scene.append(artwork(Batch,"LIB8 · 03 书架 · 书脊", "spinePrint11", vv, tt, .668))
    return {"bound_groups":groups, "volumes":volumes, "display_covers":editions,
            "replaced_blank_tags":tags, "new_shelf_ledges":boards, "reseated_wall_groups":192}
