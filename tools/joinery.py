"""Seat the locker fronts, cabinet hardware and desk trays in the v10 shell.

Keep the digit strokes and room layout. Re-form the perimeter of each
powder-coated steel leaf and turn the projecting pulls into recessed cups.
No changes to the walkable floor or the positions of the storage banks.
"""
import numpy as np
from detail_mesh import (join, new_batch, orient, replace, ring_faces, solid_box,
                         subset, tube, vertices)
from fenestration import fit


def mid(q):
    p=q[:,:3].astype(float)
    return (p.min(0)+p.max(0))*.5


def section(center,side,profiles,first=True,last=True):
    """Roll-formed rectangular sections, each with its own smooth normals.

    A profile is (width, height, radius, distance from front, slope in
    degrees). Following the profile past 90 degrees returns into a pocket.
    """
    parts=[];tris=[]
    idx=np.arange(12)
    angles=np.concatenate([np.linspace(a,a+np.pi/2,3) for a in np.arange(4)*np.pi/2])
    radial=np.column_stack((np.cos(angles),np.sin(angles)))
    quadrant=np.repeat([[1,1],[-1,1],[-1,-1],[1,-1]],3,axis=0)
    def cap(v,direction):
        p=v[:,:3]
        q=np.asarray(center[:2])
        parts.append(vertices(p,[0.,0.,side*direction],(p[:,:2]-q)*2.69))
        k=np.arange(1,len(v)-1)
        tris.append(np.column_stack((k*0,k,k+1))+(len(parts)-1)*len(v))
    for i,(w,h,r,d,a) in enumerate(profiles):
        xy=quadrant*([w*.5,h*.5]-np.array([r,r]))+radial*r
        p=center+np.column_stack((xy,np.full(len(idx),side*d)))
        n=np.column_stack((radial*np.cos(np.radians(a)),np.full(len(idx),side*np.sin(np.radians(a)))))
        # Vary UV origin between adjacent identical panels without changing
        # the real-world texel density or projecting a face edge-on.
        st=p[:,:2]*2.8+[d*.75,d*1.54]
        parts.append(vertices(p,n,st))
        if i:tris.append(ring_faces(idx+(i-1)*12,idx+i*12))
    if first:cap(parts[0],-1)
    if last:cap(parts[len(profiles)-1],1)
    return orient(np.concatenate(parts),np.concatenate(tris))


def plate(p,sign,w,h,deep,top,rad,roll):
    return section(p,sign,[(w,h,rad,deep,0),(w,h,rad,top-roll,0),
                           (w-.59*roll,h-.59*roll,rad-.29*roll,top-.29*roll,45),
                           (w-2*roll,h-2*roll,rad-roll,top,90)])


def cabinets(scene,Batch):
    parts={b.material:b for b in scene if b.name.startswith('CL8H · 07')}
    # The 44 labels precede the maintenance cabinet doors. The yellow
    # material also contains a detergent bottle: do not trim that cylinder.
    grey,yellow=parts['lockerGrey'],parts['yellowDoor']
    tags=parts['sheet']
    label=tags.v[:44*24].reshape(-1,24,10)
    grip=parts['schoolMetal'].v.reshape(-1,24,10)
    if len(grey.v)!=528 or len(yellow.v)!=588 or len(grip)!=44 or len(tags.v)!=1200:
        raise ValueError('unexpected room locker inventory')
    # Cabinet backs must clear the dado, skirting, sill and electrical strip.
    for key in ('lockerSide','lockerSeam','binGray'):
        core=parts[key].v.reshape(3,24,10)
        for i,q in enumerate(core):
            y0,y1=float(q[:,1].min()),float(q[:,1].max())
            if key=='lockerSide':
                y0+=.00018;y1-=.00018
            if key=='lockerSeam':y0+=.00012
            fit(q,1,y0,y1)
            if i:fit(q,2,max(float(q[:,2].min()),-24.4686),float(q[:,2].max()))
            else:fit(q,2,float(q[:,2].min()),min(-16.3763,float(q[:,2].max())))
    casings=[];wells=[];badges=[];latches=[];bolts=[];slots=[];labels=set()
    for material in (grey,yellow):
        leaves=[]
        for q in material.v[:528].reshape(-1,24,10):
            p=mid(q)
            side=1 if p[2]<-20 else -1
            p[2]=float(np.max(side*q[:,2]))*side
            w,h,_=np.ptp(q[:,:3].astype(float),axis=0)
            if abs(w-.391)>.00002 or abs(h-.302)>.00002:raise ValueError('unexpected locker leaf')
            k=int(np.argmin(np.linalg.norm(grip[:,:,:3].mean(1)-p,axis=1)))
            tag=mid(label[k]);g=mid(grip[k])
            if k in labels or abs(tag[0]-p[0])>.15 or abs(g[0]-p[0])>.14:
                raise ValueError('locker number not paired with its door')
            labels.add(k)
            leaves.append(plate(p,side,w,h,-.02165,0.,.0063,.0023))
            tag[2]=g[2]=p[2]
            badges.append(plate(tag,side,.079,.034,.00018,.0061,.0035,.0012))
            casings.append(section(g,side,[
                (.054,.092,.007,.0002,0),(.054,.092,.007,.009,0),
                (.052,.09,.0062,.0112,56),(.050,.088,.0055,.0115,90),
                (.036,.078,.005,.0115,90),(.032,.074,.004,.010,137),
                (.031,.073,.0035,.002,180)],False,False))
            # A dark backplate inside the handle (0.25 mm behind the return)
            # rather than a second dark box sticking through the bright frame.
            wells.append(plate(g,side,.050,.089,.00034,.00175,.006,.00035))
            catch=g+[-side*.008,0.,0.]
            latches.append(plate(catch,side,.012,.068,.00194,.00795,.0033,.0013))
            lock=g+[.0,.069,0.]
            def at(t):return lock+[0.,0.,side*t]
            bolts.append(tube(at(.00016),at(.0035),.0108,.00965,14,repeat=4.))
            slots.append(solid_box(at(.00381),[.0022,.011,.00032],scale=4.))
        if material is yellow:leaves.append(subset(material,material.t[:,0]>=528))
        replace(material,leaves)
        material.header[12:14]=[.337,.074]
    # Three-digit embossed plates lie 0.16 mm above the white badge.
    v=parts['sash'].v
    for z,front,side in ((-16.767,-16.7545,-1),(-24.103,-24.1155,1)):
        sel=np.abs(v[:,2]-z)<.00003
        if sel.sum()<200:raise ValueError('missing original number strokes')
        v[sel,2]=front+side*.00626
    replace(tags,badges+[subset(tags,tags.t[:,0]>=44*24)])
    replace(parts['schoolMetal'],casings)
    replace(parts['lockerRecess'],wells)
    parts['lockerRecess'].header[9:14]=[.046,.053,.055,.55,.04]
    for name,surfaces,colour,rough,metal in [
        ('catch11',latches,[.162,.174,.173],.317,.45),
        ('key11',bolts,[.521,.503,.453],.28,.69),
        ('keySlot11',slots,[.015,.021,.026],.61,.06)]:
        scene.append(new_batch(Batch,'CL8H · 07 储物柜五金',name,join(surfaces),
                               colour,rough,1048576,metal=metal))
    # The cleaning cupboard shares the return wall but is not a locker.
    # Shorten only its back and its overhanging support tabs.
    q=parts['frameGray'].v[:24]
    fit(q,2,-16.6578,-16.3706)
    fit(q,1,5.49312,6.09184)
    fit(parts['frameGray'].v[24:],1,5.49312,6.587)
    fit(parts['skim'].v,2,-16.6855,-16.355)
    for q in tags.v[-5*24:-2*24].reshape(3,24,10):
        if q[:,1].min()<6.9:raise ValueError('cupboard bracket order')
        fit(q,2,-16.4815,-16.3544)
    return dict(doors=len(labels),recessed_pulls=len(wells),retained_numbers=len(badges),
                keyholes=len(slots),banks=3,minimum_leaf_gap_mm=.35)


def trays(scene):
    """Correct telescoping joints before the shoe and seat rebuild."""
    items={b.material:b for b in scene if b.name.startswith('CL8H · 08')}
    cases=items['tray'].v.reshape(42,4,24,10)
    metal=items['schoolMetal'].v.reshape(42,2,42,10)
    tubes=items['schoolTube'].v.reshape(42,840,10)
    below=[]
    for t,steel,legs in zip(cases,metal,tubes):
        # Horizontal support rolls stop below the case. Steel columns
        # sit between the rubber collar and the underside of these rolls.
        for j in (0,1):
            post=legs[j*126+42:j*126+84]
            bar=legs[j*126+84:j*126+126]
            fit(post,1,float(post[:,1].min()),5.82182)
            bar[:,1]+=6.09385-float(bar[:,1].max())
            fit(steel[j],1,5.84514,float(bar[:,1].min())-.00016)
        # The moulded side cheeks originally sank into the worktop and
        # crossed the rear plate, and the plate penetrated the tray floor.
        front=float(t[1,:,0].min())
        center=mid(t[0])[[0,2]]
        below.append(center)
        top=6.210
        for k in range(1,4):
            fit(t[k],1,6.11117,top-.00016)
            if k>=2:fit(t[k],0,float(t[k,:,0].min()),front-.00017)
    # The eight rigid tops sit one millimetre above the fitted covers.
    # Match each case to its own contact plane, rather than lifting all.
    for q in items['desk'].v.reshape(-1,224,10):
        idx=np.argmin(np.linalg.norm(np.asarray(below)-mid(q)[[0,2]],axis=1))
        for cheek in cases[idx,1:]:fit(cheek,1,6.11117,float(q[:,1].min())-.00017)
    return dict(cases=len(cases),height_adjusters=84,top_rails=84)
