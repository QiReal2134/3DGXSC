"""Sewn classroom bags, built in millimetres in the collision-corrected frame.

The main compartment and the pouch share their mounting plane. Zipper tape,
piping, reinforcement, carry loop and pulls are geometry, not painted shadow.
"""
import numpy as np

CLOTH = {
    "schoolBag": ((.102,.157,.247),.808,0),
    "schoolBagB": ((.187,.302,.396),.753,0),
    "bagPetrol": ((.059,.179,.176),.800,0),
    "bagHeather": ((.162,.207,.267),.794,0),
    "bagBinding": ((.031,.049,.078),.731,0),
    "bagWebbing": ((.085,.107,.127),.762,0),
    "bagPiping": ((.372,.453,.523),.558,.035),
    "bagZip": ((.258,.273,.298),.421,.62),
    "bagPull": ((.757,.323,.076),.514,.026),
    "bagTape": ((.712,.740,.674),.416,.131)
}


def unit(v):
    return v/np.maximum(1.e-10,np.linalg.norm(v,axis=-1,keepdims=True))


def sew(dst, origin, instance):
    main = ("schoolBag","bagPetrol","schoolBag","bagHeather","schoolBag","bagPetrol")[instance]
    pocket = "schoolBagB" if main=="schoolBag" else "bagHeather"
    def place(p):
        return origin+.001*np.asarray(p)
    def fabric(name,p,u,v):
        dst.patch(name,place(p),np.array(u)*.001,np.array(v)*.001)
    def strip(key,a,b,na,nb,uv):
        count = len(a)
        idx = np.arange(count-1)
        faces = np.vstack([np.stack([idx,idx+1,idx+count+1],1),
                           np.stack([idx,idx+count+1,idx+count],1)])
        vertices = np.vstack([a,b])
        normals = np.vstack([na,nb])
        tri = vertices[faces]
        cross = np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        back = (cross*normals[faces[:,0]]).sum(1)<0
        faces[back] = faces[back,::-1]
        dst.add(key,place(vertices),normals,uv,faces)
    def shell(outline, centre, ribs, front, rear=None):
        # An arched top, small radius at the foot, curved side gussets.
        # Rib order is back to front. Each seam is shared exactly.
        ys,zs = np.array(outline,dtype=float).T
        loops = np.array([np.stack((np.full_like(ys,x),centre+(ys-centre)*sy,zs*sz),1)
                          for x,sy,sz,_ in ribs])
        loops[:,:,1] = np.maximum(0,loops[:,:,1])  # even piping rests on, not in, the floor
        curve = unit(np.roll(loops,-1,axis=1)-np.roll(loops,1,axis=1))
        normals = unit(np.cross(curve,unit(np.gradient(loops,axis=0))))
        if (normals[1,:,:]*np.stack((ys*0,ys-centre,zs),1)).sum()<0:
            normals = -normals
        normals[-1]=[-1,0,0]
        if rear:
            normals[0]=[1,0,0]
        loops = np.concatenate((loops,loops[:,:1,:]),1)
        normals = np.concatenate((normals,normals[:,:1,:]),1)
        arclength = np.r_[0,np.cumsum(np.linalg.norm(np.diff(loops[len(ribs)//2],axis=0),axis=1))]
        for j in range(1,len(loops)):
            a,b = loops[j-1:j+1]
            uv = np.column_stack((np.r_[a[:,0],b[:,0]],np.tile(arclength,2)))*.0024
            strip(ribs[j][3],a,b,normals[j-1],normals[j],uv)
        for side,key,n in [(-1,front,-1),(0,rear,1)]:
            if not key:
                continue
            ring = loops[side,:-1]
            idx = np.arange(len(ring))
            v = np.vstack([ring,ring.mean(0)])
            faces = np.stack((idx,(idx+1)%len(ring),np.full_like(idx,len(ring))),1)
            if np.cross(v[1]-v[0],v[-1]-v[0])[0]*n<0:
                faces = faces[:,::-1]
            dst.add(key,place(v),np.array([n,0,0]),v[:,[2,1]]*[.0024,-.0024],faces)
    def arch(bottom,half,shoulder,rise,r):
        # Going around the cross-section, including the straight side panels.
        q=[(bottom,-half+r),(bottom,half-r)]
        for a in np.linspace(0,np.pi/2,5)[1:]:
            q.append((bottom+r*(1-np.cos(a)),half-r+r*np.sin(a)))
        q.extend([(y,half) for y in (bottom+r+12,shoulder-14)])
        for a in np.linspace(0,np.pi,17):
            q.append((shoulder+rise*np.sin(a),half*np.cos(a)))
        q.extend([(y,-half) for y in (shoulder-14,bottom+r+12)])
        for a in np.linspace(0,np.pi/2,5)[:-1]:
            q.append((bottom+r*(1-np.sin(a)),-half+r-r*np.cos(a)))
        return q
    edge="bagBinding"
    shell(arch(0,90,265,76,22),150,
          [(59,.899,.847,None),(56,.98,.963,edge),(48,1,1,edge),
           (42,1,1,main),(39,1.004,1.008,"bagPiping"),(36,1,1,edge),
           (5,1,1,main),(1,.997,.993,edge),(-2,.998,.998,"bagZip"),
           (-6,1,1,edge),(-40,1,1,main),(-44,1.004,1.01,edge),
           (-47,1,1,"bagPiping"),(-54,.994,.988,main),
           (-62,.964,.926,main),(-65,.91,.856,main)],main,edge)
    shell(arch(24,71,181,37,19),116,
          [(-65,1,1,None),(-70,1,1,pocket),(-73,.992,.99,edge),
           (-75,.997,1,"bagZip"),(-78,1,1,edge),(-83,.984,.976,pocket),
           (-89,.932,.919,pocket),(-91,.868,.842,pocket)],pocket)
    # Reinforced loop. A swept flattened section has no open sliced ends.
    t=np.linspace(0,np.pi,19)
    z=35*np.cos(t)
    y=341+44*np.sin(t)-6.57*np.cos(t)**2
    centres=np.stack([np.full_like(y,17.),y,z],1)
    tangent=unit(np.gradient(centres,axis=0))
    side=np.tile([1.,0.,0.],(len(t),1))
    radial=unit(np.cross(side,tangent))
    for sign in (-1,1):
        i=centres+radial*(sign*2.5)
        uv=np.column_stack((np.repeat([0.,.054],len(t)),np.tile(t*.086,2)))
        strip(edge,i-side*9,i+side*9,radial*sign,radial*sign,uv)
        i=centres+side*(sign*9)
        strip("bagWebbing",i-radial*2.5,i+radial*2.5,side*sign,side*sign,uv)
    for sign in (-1,1):
        # Side reinforcement, reflective strip, runner and a hanging pull.
        # Mesh winding follows the outside of the respective gusset.
        def sideband(name,z,x,y,w,h):
            fabric(name,[x if sign>0 else x+w,y,sign*z],[sign*w,0,0],[0,h,0])
        sideband("bagWebbing",91.15,-34,37,68,98)
        sideband(edge,91.54,-34,126,68,9)
        sideband("bagTape",91.72,-30,113,60,4)
        for a in range(8):
            sideband("bagPiping",91.8,-30+a*7.6,131,3.6,.75)
        h=232+sign*(instance*5-18)
        sideband("bagZip",91.31,-5,h,9,16)
        sideband(edge,91.63,-4,h-21,7,26)
        sideband("bagPull",91.92,-5,h-25,9,16)
        sideband("bagWebbing",92.,-2,h-21,3,7)
    # Edge tape and contrasting bar tacks on the small compartment.
    def frontband(name,x,y,z,w,h):
        fabric(name,[-x,y,z],[0,0,w],[0,h,0])
    frontband(edge,91.24,134,-50,100,10)
    frontband("bagZip",91.49,138,-49,98,1.8)
    frontband("bagPull",91.93,116,-43,6.3,24)
    frontband("bagTape",91.24,62,-38,76,6)
    frontband(edge,65.31,246,-27,54,24)
    frontband("bagTape",65.67,254,-17,7,8)
    frontband("bagPiping",65.67,255,-6,23,2)
    frontband("bagPiping",65.67,260,-6,16,2)
    # Two padded, loose shoulder straps behind the bag, with short buckles.
    for sign in (-1,1):
        y=np.array([38,65,96,152,214,266,293,306.])
        x=np.array([57.5,61.,62.,64.,66.,64.,60.,57.])
        z=sign*np.array([49,46,42,39,37,35,32,28])
        c=np.stack([x,y,z],1)
        n=unit(np.cross(np.gradient(c,axis=0),np.array([0,0,1.])))
        for low,high,key in ((-13,-11,edge),(-11,11,"bagWebbing"),(11,13,edge)):
            uv=np.column_stack((np.repeat([low,high],len(y)),np.tile(y,2)))*.0024
            strip(key,c+[0,0,low],c+[0,0,high],n,n,uv)
        fabric(edge,[62.8,86,sign*42-14],[0,18,0],[0,0,28])
        fabric("bagZip",[63,94,sign*42-13],[0,2,0],[0,0,26])
