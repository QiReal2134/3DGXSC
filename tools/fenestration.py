"""Bay-by-bay fit of the six curtains and the two faces of the window frames.

Rooms are cloned, so this is applied once in template space. The original
three panes (and exactly four vertices per pane) remain the daylight sampler.
Use the opening in the wall, NOT the exported aluminium which straddled it.
"""
import numpy as np
from detail_mesh import (bent_tube, join, new_batch, orient, patch, replace,
                         solid_box, subset, tube, unit, vertices)

PROFILE = 'CL8H · 02 三跨钢窗'
GAP = .00016


def fit(v, axis, low, high):
    a = v[:,axis]
    if high-low <= .00001 or np.ptp(a) < .00001:
        raise ValueError("collapsed reveal")
    a[:] = low + (a.astype(float)-a.min())*((high-low)/float(np.ptp(a)))


def drapes(mid,side,width,tied,station,hem):
    # A pleat is a continuous strand from its hook to the hem. Parameterise
    # U using the laid-out length of the gathered heading, not world X.
    cols=73
    u=np.linspace(0.,1.,cols)
    phase=station*1.531+.173
    freq=(6 if width>.37 else 5)*2*np.pi
    ys=np.unique(np.r_[np.linspace(0.,1.,14),[.728,.758,.775,.784,.806,.816,.841,.863,.964,.985,.989]])
    top=8.5535
    position=[]
    for f in ys:
        cinch=np.exp(-((f-.797)/.139)**2) if tied else .0
        curve=f*f*(3-2*f)
        # Stitched fabric bands are part of the shell, never a separate
        # box through the bundle. Keep the hem out of the cabinet top.
        band=1. if tied and .784<=f<=.806 else 0.
        wave=freq*u+.28*np.sin(u*12.5+f*2.18+phase)+.91*curve+.11*np.cos(phase+f*7)
        flute=np.sin(wave)+.191*np.sin(wave*2.+.49*f)
        puff=.005*np.sin(16.*u+phase)+.0035*np.sin(8.*u+2.3*f)
        span=width*(.982-.067*np.sin(f*np.pi)-.381*cinch+.043*f)
        offset=(.019+.027*f)+(.017+.059*f)*cinch
        x=mid+side*(1.368-offset-u*span+.008*f*np.sin(2.2*f+phase))
        drop=hem+.011*flute+.013*np.cos(5.13*u+phase)
        y=(1.-f)*top+f*(hem+(drop-hem)*f**3)
        z=-24.536+.134*curve+.018*cinch+(.0175+.016*f)*flute*(1-.54*cinch)+puff*f
        z+=band*.0021+.0015*(f>=.989)
        position.append(np.column_stack((x,y,z)))
    p=np.asarray(position)
    du=np.gradient(p,axis=1)
    dv=np.gradient(p,axis=0)
    n=unit(np.cross(du,dv))
    if n[:,:,2].mean()<0:n=-n
    length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[0],axis=0),axis=1))]
    st=np.stack((np.broadcast_to(length,p.shape[:2]),top-p[:,:,1]),axis=-1)*1.42
    v=vertices(p.reshape(-1,3),n.reshape(-1,3),st.reshape(-1,2))
    t=patch(len(ys),cols)
    q=ys[t//cols].mean(1)
    trim=(q>.989)|((q>.784)&(q<.806)&tied)
    def section(mask):
        ids,idx=np.unique(t[mask],return_inverse=True)
        return orient(v[ids],idx.reshape(-1,3))
    return section(~trim),section(trim)


def handles(front,centres):
    """Keep the sliding rails and seat a bent lever on each meeting stile.

    Old grips were two interpenetrating boxes in mid-air beside each
    mullion. The stile, rose and single bent stem all have finite depth.
    """
    sash=front['sash']
    if len(sash.v)!=18*24 or len(front['silver'].v)!=6*24:
        raise ValueError('sliding sash inventory')
    frames=[subset(sash,(sash.t[:,0]//24)%3!=2)]
    pulls=[]
    for mid in centres:
        for sign in (-1.,1.):
            x=mid+sign*.042
            frames.append(solid_box([x,7.1845,-24.6137],
                                    [.0386,1.38664,.0424],scale=2.4))
            frames.append(tube([x,7.175,-24.59232],[x,7.175,-24.57932],
                               .0176,.0151,16,repeat=3.))
            path=[(0.,0.,.0119,0.),(.003,0.,.0119,0.),(.006,0.,.0094,0.)]
            for a in np.linspace(0.,90.,8):
                path.append((.023+.019*np.sin(np.radians(a)),
                             .019*(np.cos(np.radians(a))-1),.0094,-a))
            path.extend([(.042,-.029,.010, -90.),(.042,-.105,.0105,-90.),
                         (.042,-.112,.0098,-90.),(.042,-.114,.0078,-90.)])
            pulls.append(bent_tube([x,7.175,-24.57914],[0.,1.],path,14,3.))
    replace(sash,frames)
    replace(front['silver'],pulls)
    return len(pulls)


def windows(scene,Batch):
    def select(key):
        return {b.material:b for b in scene if b.name.startswith('CL8H · '+key)}
    front=select('02')
    rear=select('12')
    wall=select('01')
    panes=front['day'].v.reshape(-1,4,10)
    x0=np.mean(panes[:,:,0].astype(float),axis=1)
    if not np.allclose(x0,[25.45,22.,18.55],atol=.00001):
        raise ValueError("teaching window datums")
    # Limits of the actual rendered openings. The shell extends past the
    # glazing, so unmodified chart borders must not become extra casters.
    jambs=wall['talc'].v.reshape(-1,24,10)[-4:]
    y0=float(wall['putty'].v[:,1].max())
    y1=float(wall['talc'].v.reshape(-1,24,10)[4,:,1].min())
    if abs(y0-6.384)>.00001 or abs(y1-8.558)>.00001:
        raise ValueError("window head / breast changed")
    outer,inner,bead=[],[],[]
    cloth={'blind':[],'blind2':[]}
    trim=[]
    specs=[[(.42,False),(.33,False)],[(.31,True),(.39,True)],[(.325,True),(.48,False)]]
    def profile(sink,a,b,l,h,back,face):
        if min(b-a,h-l,face-back)<.0003:
            raise ValueError('collapsed transom')
        sink.append(solid_box([(a+b)*.5,(l+h)*.5,(back+face)*.5],
                              [b-a,h-l,face-back],scale=1.89))
    for i,mid in enumerate(x0):
        left=float(jambs[i+1,:,0].max())+GAP
        right=float(jambs[i,:,0].min())-GAP
        if abs(right-left-2.75)>.001:raise ValueError('jamb spacing')
        for target in [front['skim'],front['sheet'],rear['frameGray'],rear['sash']]:
            q=target.v.reshape(3,24,10)[i]
            fit(q,0,left,right)
        sill=front['skim'].v.reshape(3,24,10)[i]
        fit(sill,1,y0+GAP,6.405)
        rod=front['sheet'].v.reshape(3,24,10)[i]
        fit(rod,1,8.55365,8.58780)
        cap=rear['frameGray'].v.reshape(3,24,10)[i]
        fit(cap,1,y0-.007,6.405)
        fit(cap,2,-24.772,-24.7627)
        lip=rear['sash'].v.reshape(3,24,10)[i]
        fit(lip,1,8.538,y1-GAP)
        fit(lip,2,-24.7498,-24.7402)
        pane=panes[i]
        fit(pane,0,left,right)
        fit(pane,1,6.4052,y1-GAP)
        pane[:,2]=-24.693
        # A mitred frame: through horizontal rails, separate vertical
        # bars for the ventilator and sliding lights. The glazing is held
        # between two independently extruded faces without sharing Z.
        bars=[(6.40525,6.4528),(7.930,7.99),(8.509,y1-GAP)]
        for dest,back,face in [(outer,-24.740,-24.69323),(inner,-24.69277,-24.6352)]:
            for l,h in bars:profile(dest,left,right,l,h,back,face)
            for (a,b) in ((left,left+.054),(mid-.697,mid-.647),
                          (mid+.646,mid+.696),(right-.054,right)):
                for l,h in [(bars[0][1]+GAP,7.93-GAP),(7.99+GAP,8.509-GAP)]:
                    profile(dest,a,b,l,h,back,face)
            profile(dest,mid-.020,mid+.020,6.4528+GAP,7.93-GAP,back,face)
        # Recessed weather seals at the bottom and upper horizontal joins.
        for lo,hi in [(6.446,6.4527),(7.9301,7.9365),(8.5091,8.515)]:
            profile(bead,left+.001,right-.001,lo,hi,-24.63505,-24.6321)
        for j,(width,tied) in enumerate(specs[i]):
            # The two low cabinets occupy the inter-bay piers, not the
            # outer ends of the outer windows. The other drapes hang long.
            over_case=not ((i==0 and j==0) or (i==2 and j==1))
            hem=6.588+(.016 if i==1 else .0) if over_case else 6.133
            panel,band=drapes(mid,1 if j==0 else -1,width,tied,2*i+j,hem)
            cloth['blind2' if width>.39 else 'blind'].append(panel)
            trim.append(band)
    replace(front['stile'],inner)
    replace(rear['stile'],outer)
    for k,pieces in cloth.items():
        replace(front[k],pieces)
    scene.extend([new_batch(Batch,PROFILE,'curtainBraid',join(trim),[.197,.342,.481],.63,
                            1048576|512,albedo='linen.jpg'),
                  new_batch(Batch,PROFILE,'windowSeal',join(bead),[.034,.042,.052],.59,1048576)])
    # Sheet cladding wraps the outside of the shell; it used to overlap
    # the core and itself along the four piers and the two spandrels.
    cladding=rear['archClad'].v.reshape(6,24,10)
    for j,q in enumerate(cladding):
        fit(q,2,-24.7623,-24.7506)
        if j<4:
            fit(q,1,y0-GAP,y1+GAP)
            if j==0:fit(q,0,x0[j]+1.375,27.65)
            elif j==3:fit(q,0,16.35,x0[-1]-1.375)
            else:fit(q,0,x0[j]+1.375,x0[j-1]-1.375)
        else:
            if j==4:fit(q,1,5.4849,y0-2*GAP)
            else:fit(q,1,y1+2*GAP,9.083)
    return dict(bays=len(x0),sashes=len(inner)+len(outer),beads=len(bead),levers=handles(front,x0),
                fabrics=len(trim),raised_hems=4,glazing_depth_mm=.23,
                curtain_triangles=sum(len(p[1]) for p in cloth['blind']+cloth['blind2']+trim))
