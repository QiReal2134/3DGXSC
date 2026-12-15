"""Take the raised placeholder dashes off the classroom stationery.

All 32 prints use the existing wall locations. Use real front triangles,
not decals over a second coplanar face. The 4 head strips have their own
backing, as do the 12 printed leaflets, 15 notes and weekly timetable.
"""
import numpy as np
from detail_mesh import (join,new_batch,orient,replace,solid_box,subset,tube)
from fenestration import fit


def fit_papers(scene,Batch):
    def table(key):
        return {b.material:b for b in scene if b.name.startswith('CL8H · '+key)}
    wall=table('05')
    # The rear frame and white bulletin boards used to cut through the
    # projecting horizontal dado. Keep a 0.2 mm assembly clearance.
    fit(wall['bronze'].v,0,16.5707,16.6403)
    fit(table('04')['bronze'].v[:24],0,27.2961,27.4292)
    for k,b in enumerate(wall['sheet'].v.reshape(-1,24,10)):
        if not k:fit(b,0,27.3945,27.4293)
        else:fit(b,0,16.5707,16.6075)
    prints=[];stock=[];pins=[]
    def clipped(q,offset,wh,front,back):
        # Looking toward the rear -X, negative Z is right. At +X it is left.
        sign=1. if front>back else -1.
        ll=q[:,:3].min(0).astype(float)
        hh=q[:,:3].max(0).astype(float)
        center=(ll+hh)*.5
        center[0]=(back+front)*.5
        size=hh-ll;size[0]=abs(front-back)
        v,t=solid_box(center,size,scale=2.63)
        visible=v[t,3].mean(1)*sign>.99
        if visible.sum()!=2:raise ValueError('flat front face')
        def split(mask):
            ids,idx=np.unique(t[mask],return_inverse=True)
            return v[ids].copy(),idx.reshape(-1,3)
        stock.append(orient(*split(~visible)))
        face,tri=split(visible)
        x=face[:,2].astype(float)
        y=face[:,1].astype(float)
        st=np.column_stack((.5-sign*(x-x.mean())/np.ptp(x),(y.max()-y)/np.ptp(y)))
        face[:,6:8]=(np.array(offset)+[4.,4.]+st*(np.array(wh)-[8.,8.]))/[3584.,2048.]
        prints.append(orient(face,tri))
    for j,k in enumerate(('vellum','paper')):
        for i,q in enumerate(wall[k].v.reshape(6,24,10)):
            page=j*6+i
            x0,x1=(27.39236,27.39427) if i<2 else (16.60964,16.60773)
            clipped(q,[(page%4)*640,(page//4)*544],[640,544],x0,x1)
            sign=1 if i>=2 else -1
            # Small cast-shadow brass pins are separate from the print.
            for end in (-1,1):
                p=np.array([x0+sign*.00016,q[:,1].max()-.016,
                            (q[:,2].max()-.021) if end==1 else (q[:,2].min()+.021)])
                pins.append(tube(p,p+[sign*.0035,0,0],.0049,.0056,9,repeat=3.8))
    for j,q in enumerate(wall['sheet'].v.reshape(-1,24,10)):
        a=q.copy()
        a[:,1]=q[:,1].max()-.009-.077*(q[:,1]<q[:,1].mean())
        a[:,2]=q[:,2].mean()+(q[:,2]-q[:,2].mean())*.979
        x0,x1=(27.387,27.39422) if not j else (16.615,16.60778)
        clipped(a,[0,1640+101*j],[1360,101],x0,x1)
        if j==3:
            card=q.copy()
            fit(card,1,6.902,7.633)
            fit(card,2,-17.062,-16.564)
            clipped(card,[2580,0],[1004,1610],16.6103,16.60781)
    for j,q in enumerate(wall['rosePaper'].v.reshape(15,24,10)):
        clipped(q,[1376+231*(j%5),1632+138*(j//5)],[231,138],27.4479,27.45071)
    # Keep the aluminium chalk tray, not the 36 miniature bars representing
    # type on a sheet. Remove only this wall's obsolete dummy batches.
    silver=wall['silver']
    replace(silver,[subset(silver,silver.t[:,0]<24)])
    remove={id(wall[k]) for k in ['jade','iron','felt','titleOrange','vellum','paper','rosePaper','walnut']}
    scene[:]=[b for b in scene if id(b) not in remove]
    for k,items,colour,rough,metal in [
            ('noticePaper11',stock,[.77,.75,.69],.67,0.),
            ('noticePrint11',prints,[.96,.961,.95],.63,0.),
            ('noticePin11',pins,[.389,.16,.048],.32,.65)]:
        scene.append(new_batch(Batch,'CL8H · 05 班级园地',k,join(items),colour,rough,1048576|8192,metal=metal))
    if len(prints)!=32 or len(pins)!=24:raise ValueError("incomplete notices")
    return dict(prints=len(prints),pins=len(pins),boards=4,raised_rules_removed=36)


def gate_letters(scene):
    back=next(b for b in scene if b.name.startswith('21  ') and b.material=='archLED')
    title=next(b for b in scene if b.name=='高新三初欢迎您' and b.material=='red')
    s=float(back.v[:,0].max())
    before=s-float(title.v[:,0].min())
    if not .016<before<.018:raise ValueError('gate identifier or panel changed')
    fit(title.v,0,s+.00032,float(title.v[:,0].max()))
    title.header[6]=b'gateLegend'
    title.header[1]|=16|131072|262144  # illuminated outdoor sign cladding
    title.header[9:14]=[.782,.054,.032,.383,.082]
    title.header[16]=1.62
    return dict(characters=7,interlock_before_mm=round(before*1000,3),
                standoff_mm=round((float(title.v[:,0].min())-s)*1000,3))
