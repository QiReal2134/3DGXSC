"""Fit the street furniture to the exported cross streets, not to a camera.

Units are metres. The city is scenic (CITY7), outside the interactive
school. Keep its original road axes and contacts with the playable site.
"""
import numpy as np
from context_city import boxes, footprint, separation, street_objects, street_trees, towers
from detail_mesh import bent_tube, join, new_batch, orient, replace, solid_box, vertices

CITY, EMIT, NO_SHADOW, PAINT, PAVING = 2048, 16, 4096, 256, 65536
SIDE, KERB, JOIN = 1.724, .174, .001
WALK_TOP = .151
LABEL = 'ENV 07 · 道路设施'


def without(lo,hi,obstacles):
    """Ordered union subtraction. Never run the sidewalk across a junction."""
    for a,b in sorted(obstacles):
        if a>hi:
            break
        if a>lo+.04:
            yield lo,a
        lo=max(lo,b)
    if hi>lo+.04:
        yield lo,hi


def crossing(q):
    return (q[:,::2].min(0), q[:,::2].max(0))


def rectangle(lo,hi):
    return np.array([lo,[hi[0],lo[1]],hi,[lo[0],hi[1]]],float)


def plan(batch):
    return [q[:4,:3:2].astype(float) for q,_ in boxes(batch)]


def oriented(along,across,height,travel,width,depth,axis):
    # The cross-street coordinate is axis; the tangent is 1-axis.
    a=np.eye(3)[2*axis]
    b=np.eye(3)[2-2*axis]
    up=np.eye(3)[1]
    return across*a+along*b+up*height,[width,depth,travel],np.array([a,up,b])


def stripe(mid,across,y,length,width,axis):
    p,d,b=oriented(mid,across,y,length,width,0.,axis)
    v=np.array([p+b[0]*(i*width*.5)+b[2]*(j*length*.5)
                for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]])
    return orient(vertices(v,[0,1,0],v[:,::2]*1.47),[[0,1,2],[2,3,0]])


def illumination(placements):
    castings,heads,lamps=[],[],[]
    # 100 mm base collar, rolled tapered shaft, then a single swept swan
    # neck. The front ring ends just short of the rear wall of the casting.
    for (x,z),ground,direction in placements:
        pole=[(0.,.00012,.166,90),(0.,.058,.166,90),(0.,.077,.129,90),
              (0.,.384,.119,90),(0.,.417,.095,90),(0.,.455,.089,90),
              (0.,6.882,.058,90)]
        for a in (18.,36.,54.,72.,90.):
            t=np.radians(a)
            pole.append((.86*(1-np.cos(t)),6.882+.86*np.sin(t),.058-a*.00014,90-a))
        pole.append((1.5473,7.742,.042,0.))
        base=np.array([x,ground,z])
        castings.append(bent_tube(base,direction,pole,12,1.16))
        across=np.array([direction[0],0.,direction[1]])
        sky=np.array([0.,1.,0.])
        axes=[across,sky,np.cross(across,sky)]
        centre=base+2.04*across+7.742*sky
        heads.append(solid_box(centre,[.985,.133,.344],axes,1.33))
        # Separate the lens and the housing with a 0.2 mm reveal. Reserve
        # the entire underside as one measured emitter, including in DXR.
        lamps.append(solid_box(centre-.0812*sky,[.842,.029,.246],axes))
    return join(castings),join(heads),join(lamps)


def campus_poles(scene):
    # The original west row was inside the campus fence; the east row
    # was in the tree belt behind the opposite pavement. Fit on the real
    # granite/stone strips, outside the accessible crossing and tree wells.
    result=[]
    for x,y,side,zlist in [
        (70.499,.15,1,[-73.5,-54.,-13.5,7.,55.,71.5]),
        (78.513,.162,-1,[-76.,-56.,-14.5,6.5,60.,74.])]:
        for z in zlist:
            result.append(([x,z],y,[side,0.]))
    # A paired crossing at the north gate and staggered poles to either
    # side of the school entrance. Preserve the open sightline between them.
    for z in [-35.72,25.26]:
        result.append(([70.499,z],.15,[1.,0.]))
    for z in [-35.41,34.02,48.43]:
        result.append(([78.513,z],.162,[-1.,0.]))
    return result


def tree_rows(scene,Batch,street,places,supports,obstacles):
    """Seed the open ground beyond the two outer sidewalks, not in them.

    Copy complete trees, preserving UVs, bark, individual twigs and the
    four leaf-atlas colours. Retain only unobstructed crowns. The root
    ring is below the *lower* terrain surface, including outside the verge.
    """
    trees=street_trees(street)
    groups={k:[] for k in ('bark','twig','leafCard0','leafCard1','leafCard2','leafCard3')}
    old=np.array([t[0][20:25,:3:2].mean(0) for t in trees])
    poles=np.array([c[0] for c in supports])
    planted=[]
    contours=[(q.min(0),q.max(0)) for q in obstacles]
    low,high=np.array(contours).transpose(1,0,2)
    rng=np.random.default_rng(410982)
    for road,side,pos in places:
        if road==4 and -94<pos[1]<108 and side>0:continue
        pt=pos+rng.uniform(-.42,.42,size=2)
        if min(np.linalg.norm(old-pt,axis=1)) < 7.7:continue
        if planted and min(np.linalg.norm(planted-pt,axis=1)) < 8.3:continue
        if min(np.linalg.norm(poles-pt,axis=1)) < 4.4:continue
        t=trees[int(rng.integers(len(trees)))]
        a=rng.uniform(0,2*np.pi)
        rot=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]])
        scale=rng.uniform(.706,.974)
        root=t[0][20:25,:3].astype(float).mean(0)
        new=[pt[0],-.106,pt[1]]
        flat=np.concatenate(t)[:,:3]
        pts=((flat-root)@rot*scale+new)[:,::2]
        lo,hi=pts.min(0)-.14,pts.max(0)+.14
        near=np.flatnonzero(((lo<high)&(hi>low)).all(1))
        if any(separation(rectangle(lo,hi),obstacles[i])<=0 for i in near):continue
        planted.append(pt)
        for i,v in enumerate(t):
            item=v.copy()
            item[:,:3]=(v[:,:3]-root)@rot*scale+new
            item[:,3:6]=v[:,3:6]@rot
            if i<2:
                key=('bark','twig')[i]
                tri=street[key].t[:len(street[key].t)//len(trees)]
            else:
                key=next(k for k in groups if k.startswith('leafCard') and np.shares_memory(v,street[k].v))
                tri=street[key].t[:2]
            groups[key].append((item,tri))
    for key,data in groups.items():
        q=street[key]
        vs,ts=join(data)
        h=q.header.copy()
        h[5]=('ENV 08 · 行道树 · '+key).encode('utf8')
        h[2:5]=[len(vs),len(ts),len(ts)]
        scene.append(Batch(h,vs,ts))
    return len(planted)


def roadway(scene,Batch):
    street=street_objects(scene)
    roads=[q for q,_ in boxes(street['asphalt'])]
    beds=plan(street['cityLawn'])
    apartments=[footprint(home) for home in towers(scene)]
    if len(roads)!=8 or len(beds)!=7 or len(street['ivory'].v)!=12*24:
        raise ValueError('unexpected street inventory')
    # Continue the three open-ended approaches beyond the last junction.
    # The other five ends face real building lots and must not be extended.
    continuations=[]
    for i,coord,sign,end in ((5,2,-1,-217.),(5,2,1,217.),(6,0,-1,-217.)):
        q=roads[i]
        at=(q[:,coord]*sign).max()
        outer=q[:,coord]*sign>=at-.001
        q[outer,coord]=end
        mid=float(q[:,2-coord].mean())
        for pos in np.arange(float(at)+3.2,abs(end)-1.5,6.):
            continuations.append(stripe(sign*pos,mid,float(q[:,1].max())+.00112,
                                        2.95,.108,0 if coord==2 else 1))
    supports=campus_poles(scene)
    poles=len(street['ivory'].v)//24
    sidewalks=[];curbs=[];paint=[];grate=[];slats=[];strips=[]
    crosswalks=[];corners=[];locations=[]
    area=0.
    for j in range(4,8):
        q=roads[j]
        # Anchor the road sub-base on the lower of the two terrain planes.
        q[q[:,1]<0,1]=-.058 if j<6 else -.062
        axis=0 if j<6 else 1
        other=1-axis
        lo,hi=crossing(q[:,:3].astype(float))
        width=hi[axis]-lo[axis]
        middle=(hi[axis]+lo[axis])*.5
        y=float(q[:,1].max())
        s0,s1=lo[other],hi[other]
        crossings=[]
        for k,r in enumerate(roads):
            if k==j:continue
            a,b=crossing(r[:,:3].astype(float))
            # Treat the north service lane as a T at the eastern street.
            if a[axis] < hi[axis] and b[axis] > lo[axis] and a[other]<s1 and b[other]>s0:
                crossings.append((a[other],b[other],k))
        # Leave space on each approach for a real crossing and a stop line.
        for a,b,k in crossings:
            if k<4:continue
            for start,sign in [(a,-1),(b,1)]:
                at=start+sign*2.54
                if not s0+4.5<at<s1-4.5:continue
                n=int((width-.76)/.79)
                for u in np.linspace(-.5*width+.66,.5*width-.66,n):
                    paint.append(stripe(at,middle+u,y+.00116,2.52,.392,axis))
                # Stop line is only on the arriving half, not across both lanes.
                half=(-1. if axis==0 else 1.)*sign
                paint.append(stripe(start+sign*5.025,middle+half*width*.249,y+.00114,.245,width*.401,axis))
                crosswalks.append(rectangle(*crossing(paint[-1][0][:,:3])))
                for v in (-1.,1.):
                    c=np.array([middle+v*width*.5,at])[::1 if not axis else -1]
                    corners.append(c)
                crosswalks.append(rectangle(*crossing(np.array(
                    [[middle-width*.5,0.,at-1.33],[middle+width*.5,0.,at+1.33]])[:,::1 if not axis else -1])))
        pole_ranges=list(without(s0,s1,[(a-.03,b+.03) for a,b,_ in crossings]))
        for side in [-1,1]:
            edge=middle+side*width*.5
            curb_width=KERB
            def position(d,s):
                return np.array([edge+side*d,s])[::1 if not axis else -1]
            cuts=[]
            for a,b,k in crossings:
                if k<4 and axis==0 and side>0:
                    continue
                gap=SIDE+JOIN if j<6 and k>=4 else JOIN
                cuts.append((a-gap,b+gap))
            # Beds have priority over paving. Leave only a curb on the
            # narrow return along the original 25-tree strip at x=108.
            gaps=[]
            for bed in beds:
                al,ar=bed[:,axis].min(),bed[:,axis].max()
                if ar<min(edge,edge+side*SIDE) or al>max(edge,edge+side*SIDE):continue
                gaps.append((bed[:,other].min()-.012,bed[:,other].max()+.012))
            for a,b in without(s0,s1,cuts+gaps):
                mid=.5*(a+b)
                pos=position((SIDE+KERB)*.5,mid)
                h=.061
                sidewalks.append(solid_box(*oriented(mid,pos[axis],(WALK_TOP-h)*.5,
                                    b-a,SIDE-KERB-JOIN*2,WALK_TOP+h,axis),scale=.48))
                strips.append((j,side,axis,a,b,edge))
                area+=(SIDE-KERB)*(b-a)
            for a,b in without(s0,s1,cuts):
                mid=.5*(a+b)
                # Metric expansion joints, chamfered by the kerb material.
                pos=position(KERB*.5,mid)
                curbs.append(solid_box(*oriented(mid,pos[axis],.0495,b-a,KERB-JOIN*2,.211,
                                                 axis),scale=1.0))
                skip=[(l-4.65,r+4.65) for l,r,_ in crossings]
                for l,r in without(a,b,skip):
                    paint.append(stripe(.5*(l+r),edge-side*.426,y+.00105,r-l,.108,axis))
                    for c in np.arange(l+6.25,r-1.,24.75):
                        drain=edge-side*.188
                        grate.append(stripe(c,drain,y+.00157,.594,.266,axis))
                        for k in range(11):
                            slats.append(stripe(c+(k-5)*.053,drain,y+.00288,.017,.242,axis))
            locations.extend((j,side,position(SIDE+2.37,u)) for a,b in pole_ranges
                             for u in np.arange(a+5.2,b-4.2,10.8))
        # Staggered rather than facing pairs on the outer streets. Every
        # pole is inside a completed sidewalk strip, never on a crossing.
        for a,b in pole_ranges:
            if b-a<8.:continue
            n=max(1,int(np.rint((b-a)/20.8)))
            for num,u in enumerate(np.linspace(a+6.27,b-6.27,n) if n>1 else [(a+b)*.5]):
                sign=1 if (num+j)%2 else -1
                for side in [sign,-sign]:
                    match=[d for d in strips if d[0]==j and d[1]==side and d[3]+.45<u<d[4]-.45]
                    if not match:continue
                    x=match[0][5]+side*.537
                    p=np.array([x,u])[::1 if not axis else -1]
                    direction=np.array([-side,0.])[::1 if not axis else -1]
                    supports.append((p,WALK_TOP,direction))
                    break
                else:raise ValueError('streetlight cannot meet its footing')
    # Remove centre dashes through zebra stripes and approach stop lines.
    markings=street['concreteCurb']
    keep=[]
    for v,t in boxes(markings):
        p=v[:4,:3:2].astype(float)
        if any(separation(p,r)<.71 for r in crosswalks):continue
        # Paint is a film, not a row of raised pavers 6 mm high.
        top=v[:,1].min()+.001
        v[v[:,1]>top,1]=top
        keep.append((v,t))
    retired=len(markings.v)//24-len(keep)
    replace(markings,keep)
    markings.header[1]|=PAINT|NO_SHADOW
    markings.header[9:12]=[.68,.533,.171]
    # Preserve the original flags of campus roads. Only the outer scenic
    # props are added here. All sources resolve from the existing PBR bank.
    for key in ('cityDark','ivory'):
        scene[:]=[b for b in scene if b is not street[key]]
    stems,housings,lenses=illumination(supports)
    def add(key,mesh,colour,rough,flags=CITY,**kwargs):
        b=new_batch(Batch,LABEL,key,mesh,colour,rough,flags,**kwargs)
        scene.append(b)
        return b
    add('cityWalk',join(sidewalks),[.409,.413,.388],.71,CITY|PAVING,albedo='pavers.jpg')
    add('cityKerb',join(curbs),[.45,.426,.369],.742,CITY|PAVING,albedo='plaster.jpg')
    add('lanePaint',join(paint),[.642,.65,.604],.59,CITY|NO_SHADOW|PAINT)
    add('laneAmber',join(continuations),[.68,.533,.171],.64,CITY|NO_SHADOW|PAINT,albedo='blacktop.jpg')
    add('gully',join(grate),[.025,.028,.027],.78,CITY|NO_SHADOW|PAINT,metal=.22)
    add('ironGrate',join(slats),[.147,.157,.149],.48,CITY|NO_SHADOW|PAINT,metal=.62)
    add('cityMast',stems,[.177,.211,.228],.417,metal=.43)
    add('streetCase',housings,[.132,.163,.182],.405,metal=.5)
    add('streetLED',lenses,[.975,.868,.68],.339,CITY|EMIT|NO_SHADOW,emission=4.6)
    clearances=[]
    for part in sidewalks+curbs:
        rect=rectangle(*crossing(part[0][:,:3].astype(float)))
        clearances.extend(separation(rect,q) for q in beds+apartments)
    if min(clearances)<.0007:raise ValueError('overhanging street front: '+str(min(clearances)))
    trees=tree_rows(scene,Batch,street,locations,supports,beds+apartments+plan(street['asphalt']))
    return dict(reseated=poles,additional=len(supports)-poles,lamps=len(supports),
                painted_crossings=len(corners)//2,sidewalks=len(sidewalks),area_m2=round(float(area),1),
                grates=len(grate),retired_dashes=retired,kerbs=len(curbs),min_frontage_m=round(min(clearances),4),
                lens_case_mm=.2,footing_mm=.12,extra_trees=trees,school_road_lamps=17)
