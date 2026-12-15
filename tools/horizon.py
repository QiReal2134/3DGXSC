"""Distant, non-navigable infill behind the original residential elevations.

Keep the surveyed 61-building group entirely separate. These are scenic
blocks with metre-scaled floor charts, roof edges and service enclosures;
not an assertion about any named building in the real neighbourhood.
"""
import numpy as np
from collections import defaultdict
from detail_mesh import solid_box, join, new_batch
from context_city import separation


def skyline(scene,Batch):
    rng=np.random.default_rng(586109)
    surfaces=defaultdict(list)
    roofs=[];occupied=[];total=0
    # Ground floor to ground floor. Lots have generous open ends; the
    # last 230 metres of the city are never used to host an original tower.
    up=np.array([0.,1.,0.])
    outer=[q for q in scene if q.name.startswith(('ENV 0','01  '))]
    core=[q for q in outer if q.name.startswith(('ENV 03','ENV 04','ENV 05','ENV 07','ENV 08'))]
    boundary=max(float(np.abs(b.v[:,::2][:,:2]).max()) for b in core)
    lower=1.e6
    for ring in range(3):
        for side in range(4):
            axis=np.pi*.5*side
            spacing=48.+ring*4
            radius=259.+ring*57.
            for along in np.arange(-radius+25.,radius-18.,spacing):
                if ring and rng.uniform()<.21:continue
                pos=(radius+rng.uniform(-8.,8.))*np.array([np.cos(axis),0.,np.sin(axis)])
                pos+=(along+rng.uniform(-6.,6.))*np.array([-np.sin(axis),0.,np.cos(axis)])
                a=axis+rng.uniform(-.11,.11)
                if rng.uniform()<.26:a+=np.pi*.5
                u=np.array([-np.sin(a),0.,np.cos(a)])
                v=np.array([np.cos(a),0.,np.sin(a)])
                basis=np.stack([u,up,v])
                w=float(rng.integers(6,12))*3.1
                d=float(rng.integers(4,7))*3.1
                h=float(rng.choice([5,6,8,9,12,14,16,18,23]))*3.1
                pad=np.array([pos+u*dx*(w*.5+.53)+v*dz*(d*.5+.53)
                              for dx,dz in [(-1,-1),(1,-1),(1,1),(-1,1)]])[:,::2]
                gap=max(float(pad[:,k].min()) if pos[2*k]>0 else float(-pad[:,k].max())
                        for k in [0,1])-boundary
                if gap<9.:continue
                if any(np.linalg.norm(other.mean(0)-pad.mean(0))<62 and
                       separation(other,pad)<6.5 for other in occupied):continue
                lower=min(lower,gap)
                occupied.append(pad)
                style=int(rng.integers(6))
                shell,t=solid_box(pos+(h-.058)*.5*up,[w,h+.058,d],basis)
                # Cycle a separate elevation seed and UV origin on each
                # face; wall art always has whole window bays and floors.
                for i,q in enumerate(shell.reshape(6,4,10)):
                    if abs(q[0,4])>.5:
                        q[:,6:8]=.006
                        continue
                    x=q[:,0].astype(float)*q[0,5]-q[:,2].astype(float)*q[0,3]
                    bays=round(np.ptp(x)/3.1)
                    q[:,6]=(x-x.min())/np.ptp(x)*bays*.25+(i*2+total%5)
                    q[:,7]=1-q[:,1]/12.4
                    q[:,9]=(657+(total*7+i)%365)/1024.
                surfaces[style].append((shell,t))
                roofs.append(solid_box(pos+(h+.191)*up,[w+.689,.381,d+.679],basis,.46))
                roofs.append(solid_box(pos+u*w*rng.uniform(-.17,.17)+(h+1.506)*up,
                                       [w*.398,2.247,d*.409],basis,.57))
                total+=1
    for style,parts in sorted(surfaces.items()):
        pigment=[[.589,.61,.617],[.754,.655,.556],[.754,.77,.762]][style%3]
        scene.append(new_batch(Batch,"ENV 09 · 远景","rearBay"+str(style),join(parts),
                               pigment,.716,2048,albedo="wallFlat.jpg" if style<3 else "wallBalcony.jpg"))
    scene.append(new_batch(Batch,"ENV 09 · 远景","rearRoof",join(roofs),
                           [.548,.52,.495],.73,2048,albedo="plaster.jpg"))
    return dict(background_blocks=total,roof_parts=len(roofs),minimum_inner_gap_m=round(lower,3))
