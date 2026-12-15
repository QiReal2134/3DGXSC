"""0396, 0404–0406: elevated court, the two flights and the garden fork."""
from fittings import *
C=(-4.72,-36.92);R=4.55;D=5.457;H=.227
RC=7.44; T0=1.297; T1=2.206; INNER=4.82; OUTER=10.06
def second(t,w=0):return add(C,rad(T0+(T1-T0)*t,RC+w))
def landing(t,w=0):return add(second(0,w),mul(ortho(rad(T0)),2.06*(t-1)))
def first(t,w=0):
 a=T0-pi/2;theta=1.147*(1-t);r=5.88
 centre=add(landing(0,0),rad(T0,r))
 return add(centre,rad(T0+theta+pi,r-w))
def point(j,w=0):
 if j<=16:return first(j/16,w)
 if j<=17:return landing(j-16,w)
 return second((j-17)/16,w)
def h(j):return H+(D-H)/32*min(32,j if j<=16 else max(16,j-1))
def wheel(m):
 m.group('09a  博慧楼 · 蓝色弧墙及拱口')
 # The doorway is cut out of the round skin. Its dark arched soffit
 # connects a full-depth recessed glazed chord to the outer curved edge.
 cen=-.293;da=1.003;u=rad(cen);v=ortho(u);w=R*sin(da);d=R*cos(da)
 def on(x,t):return add(C,add(mul(u,x),mul(v,t)))
 hmax=4.21;bottom=.239
 def height(a):return bottom+hmax*sqrt(max(0.,1-(sin(a)/sin(da))**2))
 N=48;phi=[asin(-cos(i*pi/N)*sin(da)) for i in range(N+1)]
 for i,(a,b) in enumerate(zip(phi,phi[1:])):
  pa,pb=[add(C,rad(cen+q,R)) for q in (a,b)]
  qa,qb=[on(d-.155,R*sin(q)) for q in (a,b)]
  h0,h1=height(a),height(b)
  m.face([at(pa,h0),at(pb,h1),at(pb,D+.001),at(pa,D+.001)],'horizon')
  m.face([at(qa,h0),at(qb,h1),at(pb,h1),at(pa,h0)],'anthracite')
  m.face([at(qa,bottom-.052),at(qb,bottom-.052),at(qb,h1),at(qa,h0)],'archGlass')
  a0=add(C,rad(cen+a,R+.021));a1=add(C,rad(cen+b,R+.021))
  m.face([at(a0,h0),at(a1,h1),at(a1,h1+.196),at(a0,h0+.196)],'bronzegrey')
  m.face([at(pa,h0),at(pb,h1),at(a1,h1),at(a0,h0)],'anthracite')
  m.pipe(at(qa,h0),at(qb,h1),.074,'anthracite',8,cap=False)
 # Gaskets, fanlight rail, paired door leaves and two fixed sidelights.
 for j in [-3,-2,-1,0,1,2,3]:
  t=j*.973;top=height(asin(t/R))
  m.bar(on(d-.19,t),on(d-.084,t),bottom-.038,top,.076,'anthracite')
 for level in [.278,2.55,3.30]:
  z=w*sqrt(1-((level-bottom)/hmax)**2)
  m.bar(on(d-.12,-z),on(d-.12,z),level-.031,level+.035,.126,'anthracite')
 m.bar(on(d-.42,-w),on(d-.42,w),bottom-.045,4.587,.093,'dusk')
 for j in (-1.91,-.11,.11,1.91):
  p=on(d+.045,j)
  m.cyl(*p,.87,.023,1.12,'brushed',10)
  for y in [.96,1.9]:m.pipe(at(p,y),at(on(d-.142,j),y),.019,'satin',8)
 for side in (-1,1):
  m.bar(on(d-.45,w*side),on(d,w*side),bottom-.044,4.66,.191,'anthracite')
 # From ground to ring deck, then one full-height return above deck.
 def panel(a,b,y0,y1,mat,r0=R-.204,r1=R,n=64):
  q=ring(C,r1,a,b,n)+ring(C,r0,b,a,n)
  m.prism(q,y0,y1,mat)
 panel(cen+da,cen+tau-da,.139,D-.004,'horizon',n=75)
 # Deck edge faces the running ring; not a passage through the blue drum.
 a0=2.789;a1=3.972
 panel(a1,a0+tau,D-.004,D+1.425,'horizon',R-.197,R,103)
 panel(a1,a0+tau,D+.017,D+1.418,'archAqua',R-.211,R-.201,103)
 panel(a1,a0+tau,D+1.425,D+1.446,'psBlue',R-.223,R+.003,103)
 for i in range(1,25):
  a=a1+(a0+tau-a1)*i/25
  p=add(C,rad(a,R+.0015))
  k=(a-cen+pi)%tau-pi
  y0=height(k)+.201 if abs(k)<da else .227
  m.cyl(*p,y0,.0069,D+1.428-y0,'psBlue',5,cap=False)
 for a in (cen+1.28,cen+1.88):
  m.pipe(at(add(C,rad(a,R-.021)),2.55),at(add(C,rad(a,R+.036)),2.55),.12,'bronzegrey',20)
  m.pipe(at(add(C,rad(a,R+.036)),2.55),at(add(C,rad(a,R+.047)),2.55),.093,'seal',20)
 # The round skylight cap is deliberately off centre (0406, 12.87 s).
 q=add(C,(-.92,.58))
 m.cyl(*q,D,1.474,.129,'anthracite',48,1.452)
 m.cyl(*q,D+.126,1.45,1.454,'strata',48,1.163)
 m.cyl(*q,D+1.578,1.216,.095,'bronzegrey',48)
 m.cyl(*q,D+1.673,.958,.034,'nickel',44)
 m.cyl(*q,D+1.707,.569,.045,'dusk',36)
 m.cyl(*q,D+1.752,.461,.051,'gymSkyglass',36,.353)
 m.cyl(*q,D+1.803,.351,.034,'psBlue',36,.316)
 # Real stone threshold / apron follows the reveal rather than a square facade.
 p=Polygon([on(d-.43,-w),on(d+.02,-w)]+arc(C,R+.46,cen-da,cen+da,42)+[on(d-.43,w)])
 m.prism(p,.16,.242,'granite')
 for y in [-1.15,1.15]:
  p=on(d+1.08,y);m.box(*p,.241,1.81,1.66,.008,'mat',cen)
def flights(m):
 m.group('29  花园弧梯 · 双跑与宽座阶')
 def q(a,b,w,v):return [point(a,w),point(b,w),point(b,v),point(a,v)]
 for j in range(33):
  top=h(j+1);bot=h(j)
  # Stair carcass is continuous at the landing. Closed risers and arrises,
  # with the actual top surfaces participating in the walk solver.
  m.prism(q(j,j+1,-2.49,2.49),max(.141,bot-.44),top-.043,'strata')
  m.prism(q(j,j+1,-2.49,2.49),top-.043,top,'granite')
  if j!=16:
   m.prism(q(j-.017,j+.064,-2.503,2.503),top-.039,top+.001,'deck')
   m.sheet(q(j+.146,j+.209,-2.456,2.456),top+.0021,'noslip')
   m.sheet(q(j+.253,j+.284,-2.456,2.456),top+.0022,'noslip')
 for start in [0,17]:
  for j,k in [(0,3),(3,6),(6,9),(9,12),(12,15)]:
   for sign in [-1,1]:
    a=start+j;b=start+k;hi=h(b)
    p=[point(i,sign*2.0) for i in range(a,b+1)]+[point(i,sign*2.504) for i in range(b,a-1,-1)]
    m.prism(p,h(a)-.132,hi+.007,'granite');m.prism(p,hi+.007,hi+.051,'deck')
 # White rainscreen cheeks and narrow vertical balusters track the two radii.
 for s in (-1,1):
  a=s*2.48;b=s*2.683;side=s*2.583
  for j in range(33):
   P=point(j,a);Q=point(j+1,a);S=point(j,b);T=point(j+1,b)
   A=[P,S];B=[Q,T];a0=h(j);a1=h(j+1)
   for low,high,ma in [(-.614,.686,'pearl'),(.686,.739,'chamfer')]:
    y0=max(.139,a0+low);y1=max(.139,a1+low)
    v=[at(P,y0),at(S,y0),at(S,a0+high),at(P,a0+high)]
    w=[at(Q,y1),at(T,y1),at(T,a1+high),at(Q,a1+high)]
    if s>0:v=v[::-1];w=w[::-1]
    m.loft(v,w,ma,caps=False)
    if j==0:m.face(v[::-1],ma)
    if j==32:m.face(w,ma)
   if j%3==0:
    for sign in (2.476,2.687):m.cyl(*point(j,s*sign),max(.17,a0-.58),.006,.655+a0-max(.17,a0-.58),'jointTrim',6,cap=False)
   n=max(1,round(dist(point(j,side),point(j+1,side))/.127))
   for k in range(n):
    t=j+k/n;m.cyl(*point(t,side),h(t)+.737,.013,.452,'satin',7,cap=False)
   m.pipe(at(point(j,side),a0+1.189),at(point(j+1,side),a1+1.189),.035,'brushed',9,cap=False)
   m.pipe(at(point(j,side),a0+.792),at(point(j+1,side),a1+.792),.015,'satin',7,cap=False)
  for j in [1.08,18.08]:
   p=point(j,s*2.465);t=unit(sub(point(j+.2),point(j-.2)))
   m.bar(add(p,mul(t,-.22)),add(p,mul(t,.22)),h(j)+.259,h(j)+.49,.016,'placard')
  for start in [0,17]:
   # Two continuous stainless lines divide the walk into three usable lanes.
   keys=[start+.38]+[start+j for j in range(1,16)]+[start+15.64]
   y=lambda j:h(j)+.984
   rail=[at(point(t,s*.676),y(t)) for t in keys]
   m.tube(rail,.035,'brushed',10)
   for j in [.38,3.48,6.52,9.52,12.55,15.64]:
    t=start+j;p=point(t,s*.676);base=h(start+ceil(j))
    m.cyl(*p,base-.019,.029,y(t)-base+.022,'brushed',10)
    m.cyl(*p,base-.006,.068,.025,'satin',12)
 for j in [12,20,28]:
  p=point(j);k=h(j)-.425
  cpost(m,p,.146,k,.236);m.bar(point(j,-2.41),point(j,2.41),k-.22,k+.05,.344,'strata')
  for s in [-1,1]:
   p=point(j,s*1.62);m.box(*p,k-.23,.154,.377,.018,'portLight')
def landing12(m):
 m.group('09a  博慧楼 · 环道扇形合流平台')
 def rim(a,r=22.66):return wp((r*cos(a),8.25+r*sin(a)),G)
 # Keep the straight sides and west parapets. Open only the south-east
 # arc, along the original 18 segment boundaries (no cut-off rail stubs).
 def sel(p):
  a=np.arctan2(p[:,2]-8.25,p[:,0]);return (a>.87/18*7-.0005)&(a<.871)
 for i in [85,86,89,91,93]:cut(m.s[i],sel,G)
 a=.87*7/18
 start=(-15.7556,-28.231)
 south=cr([start,(-14.25,-28.33),(-12.81,-28.46),point(33,2.586)],8)
 left=cr([(-9.41,-53.035),(-9.58,-48.34),(-9.89,-45.829),(-10.55,-45.17),(-11.53,-45.23),(-12.07,-45.82),rim(a)],7)
 right=cr([(-4.516,-53.035),(-4.265,-51.46),(-4.256,-47.19),(-4.256,-44.58),(-4.066,-43.21),(-3.47,-42.04),(-2.722,-41.011)],6)
 sector=ring(C,R+.022,T1,5.164,70)
 # Union, not two stacked floors. The running ring and fork are the anchors.
 outer=south+[point(33,-2.586)]+sector[:1]+[C,sector[-1]]+right[::-1]+left+[rim(a+(1.29-a)*i/58,22.656) for i in range(1,59)]+[(-15.429,-28.42)]
 main=Polygon(outer).buffer(0).union(Point(C).buffer(R+.006,quad_segs=44)).buffer(0)
 m.prism(main,4.711,D-.061,'pearl',cap=False,sides=False)
 for q in polygons(main):
  p=list(q.exterior.coords)
  for A,B in zip(p,p[1:]):
   if dist(mix(A,B,.5),C)>R+.08:m.face([at(A,4.711),at(B,4.711),at(B,D-.061),at(A,D-.061)],'pearl')
 m.prism(main,D-.061,D,'pond')
 # Close to the stair cheek tangent; no rail across the walking line.
 guard(m,south,D,.882,.242,.212,dense=.162)
 guard(m,left,D,.892,.209,.207,dense=.186)
 guard(m,right,D,.912,.161,.211,dense=.194)
 # Single clean fascia where the podium bears the school lettering.
 m.box(-4.257,-47.165,4.666,.232,7.925,1.752,'pearl')
 for z in [-50.95,-49.31,-44.79,-43.30]:
  m.box(-4.138,z,4.68,.009,.012,1.691,'jointTrim')
 for i in [617,2497]:
  b=m.s[i];b.v[:,2]=(b.v[:,2]+42.575)*1.357-47.128;b.v[:,1]=(b.v[:,1]-5.48)*1.20+5.538;b.v[:,0]+=.158
  b.v[:,8:]=-1
 for x,z in [(-6.49,-51.15),(-6.49,-46.85),(-6.07,-42.67),(-13.56,-31.52)]:
  cpost(m,(x,z),.142,4.728,.261 if x>-10 else .32)
 for z in [-51.38,-47.51,-43.64]:
  for x in [-5.23,-8.31]:
   m.cyl(x,z,4.689,.097,.025,'nickel',14);m.cyl(x,z,4.68,.078,.012,'portLight',14)
 m.stats['bohui']={'centre':C,'radius':R,'from':point(0),'lower_end':point(16),'upper_start':point(17),'top':point(33),'steps':32,'landing':2.06,'plate_m2':round(main.area,3)}

def filter_sprays(s,i,j,kill):
 b=s[i];q=s[j];n=len(b.v)//9
 assert len(q.v)==n*18 and len(kill)==n
 compact(q,~kill[q.t[:,0]//6%n]);compact(b,~kill[b.t[:,0]//9])
def clear(m):
 s=m.s;m.drop(range(169,182),range(374,384))
 p=rect(-14.72,-52.63,15.503,-25.45)
 for i in (240,243,250,251,258):cutpoly(s[i],p)
 # Remove whole trees by branch ownership, including v11's sprig detail.
 bark=s[244].v.reshape(-1,456,10);twigs=s[262].v.reshape(-1,24,24,10)
 tips=np.concatenate([twigs[:,:,-4:,:3].mean(2),bark[:,89:96,:3].mean(1)[:,None,:]],axis=1)
 # 0472 #9840–14040: this corner is not the group of three guessed
 # green islands. Remove each corresponding tree with all of its leaf LODs.
 gone=np.union1d([0,1,2,6,7,22,23,24],np.flatnonzero(bark[:,:,0].mean(1)<-60))
 # 0472 #23280–24960: the turn from the drum to the covered east road
 # has an open centre, not three full-size tree crowns in the paving.
 # Use the same pre-compaction ownership for trunk, twigs and both LODs.
 stems=local(bark[:,:,:3].mean(1),F)
 centre=np.flatnonzero((stems[:,0]>31)&(stems[:,0]<40)&(stems[:,2]>-42)&(stems[:,2]<-27))
 require(len(centre)==3,'unexpected east plaza tree owners')
 gone=np.union1d(gone,centre)
 from scipy.spatial import cKDTree
 tree_idx=cKDTree(tips.reshape(-1,3))
 for i in range(253,257):
  b=s[i];cards=b.v.reshape(-1,9,10)
  roots=(cards[:,0,:3]+cards[:,2,:3])*.5
  ds,owner=tree_idx.query(roots)
  assert ds.max()<.006,(ds.max(),i)
  filter_sprays(s,i,i-253+2619,np.isin(owner//25,gone))
 for i,n in [(244,456),(262,576),(260,72)]:compact(s[i],~np.isin(s[i].t[:,0]//n,gone))
 q=lambda v:((v[:,0]<15.6)&(v[:,0]>-15)&(v[:,2]>-52.8)&(v[:,2]<-25.62))|((v[:,0]>23.32)&(v[:,0]<40.65)&(v[:,2]>-52.68)&(v[:,2]<-40.01))
 for i,j in [(245,2615),(246,2616),(247,2617),(248,2618),(397,2643),(398,2644),(399,2645),(400,2646)]:
  v=s[i].v.reshape(-1,9,10)[:,[0,2],:3].mean(1);filter_sprays(s,i,j,q(v)|((v[:,0]<-60)&(v[:,2]<-42)))
 for i in [239,241,252,257,261,263,*range(2581,2589),*range(2687,2691)]:
  if i==263:cut(s[i],lambda v:q(v)&(v[:,2]<-28))
  else:cut(s[i],q)
 # The south return of the gym now joins green surfacing, without a
 # square white seam through the blue lanes.
 s[88].header[9:12]=[.038,.271,.317]
 # In the old assembly the side facade and rail were flat-lit together.
 # Keep the gym roof & its courts independent from this running ring.
def garden(m):
 m.group('16  博慧楼前 · 曲径和冬草坪')
 rng=planting(407)
 # The promenade runs in front of the cylinder, not under a line of tree props.
 edge=cr([(-11.4,-51.),(-3.0,-51.5),(3.7,-51.2),(10.82,-50.8),(15.503,-49.73)],9)
 lawn=Polygon(loop([(1.74,-44.35),(3.34,-47.03),(8.2,-48.56),(16.62,-48.68),(16.45,-36.33),(12.52,-35.46),(9.18,-35.94),(5.86,-34.41),(3.27,-34.48),(1.99,-35.81),(.82,-39.28)],10)).intersection(rect(-7,-50,15.503,-30))
 strip=LineString(cr([(15.9,-30.97),(11.9,-31.05),(9.14,-30.84),(6.58,-29.97),(3.86,-28.3),(1.15,-27.68),(-4.51,-27.47),(-8.65,-28.66)],10)).buffer(1.602)
 west=Polygon([(-12.3,-47.86),(-9.58,-50.56),(-3.54,-50.49),(1.7,-46.99),(4.11,-43.6),(4.12,-39.95),(6.64,-34.54),(10.74,-32.48),(10.39,-26.26),(6.75,-24.91),(-5.42,-25.2),(-13.61,-28.6)])
 # Extend the walking surface to the trimmed edges of the unmodified path.
 fork=LineString(cr([(-7,-47.21),(1.44,-47.75),(8.04,-48.16),(15.62,-47.48)],11)).buffer(1.15)
 gardenfoot=Polygon(edge+[(15.503,-27.86),(11.1,-27.79),(9.55,-25.42),(-10.29,-25.53),(-10.85,-32.32),(-11.52,-40.21)])
 slab=unary_union([strip,west,fork,gardenfoot]).intersection(rect(-14.8,-52.57,15.503,-24.65))
 verge=Polygon(loop([(8.21,-29.06),(10.05,-29.26),(13.92,-29.55),(15.91,-29.52),(16.49,-27.65),(10.97,-27.76),(9.55,-26.18),(6.33,-26.16)],8)).intersection(gardenfoot)
 near=Polygon(loop([(.57,-33.87),(2.14,-34.15),(3.67,-33.48),(4.92,-32.55),(5.13,-32.15),(4.48,-32.02),(2.22,-32.55),(.66,-32.86)],5))
 beds=(lawn.union(verge).union(near)).difference(fork).intersection(slab)
 walk=slab.difference(beds)
 m.prism(walk,.136,H,'stonepath')
 m.prism(beds,.14,.246,'juniper')
 # Flush, thin kerb instead of a raised continuous guide rail.
 m.sheet(beds.buffer(.057).difference(beds).intersection(walk),H+.002,'jointTrim')
 for p in [[(1.08,-40.19),(4.72,-41.5),(7.13,-41.23),(9.8,-39.06),(12.26,-39.39),(15.43,-41.4)]]:
  l=LineString(cr(p,12))
  for j in range(int(l.length/.724)):
   q=l.interpolate(.38+j*.724);a=l.interpolate(.48+j*.724);dx,dz=a.x-q.x,a.y-q.y
   if beds.buffer(.26).covers(q):m.box(q.x,q.y,.22,.421,1.084,.046,'granite',atan2(dz,dx))
 for x,z,h in [(4.35,-37.204,4.9),(8.03,-36.22,4.21),(12.62,-43.63,4.81),(10.67,-45.98,3.92),(6.76,-44.8,4.54)]:
  tree(m,rng,(x,z),.239,h,.056,False)
 for x,z in [(1.39,-33.55),(1.94,-33.51),(2.49,-33.27),(3.08,-33.096),(3.58,-32.91)]:
  shrub(m,rng,(x,z),.229,.588,1.63,'bush',26)
 for x,z in [(6.14,-36.9),(10.32,-43.93),(12.31,-37.44),(12.67,-37.56),(12.97,-37.78),(3.82,-43.79),(11.9,-28.64)]:
  shrub(m,rng,(x,z),.232,.632,.507,'bush',21)
 for x,z in [(1.55,-45.6),(10.52,-36.22),(14.14,-46.48)]:lamp(m,x,z,.19,2.95,pi/2)
 # Avoid gaps to the existing granite path where it rises 100 mm.
 for z,w,hi in [(-47.51,2.25,.303),(-30.98,3.18,.326)]:
  H2=lambda x,z:H+(hi-H)*(x-14.8)/.706
  m.prism(rect(14.8,z-w*.5,15.506,z+w*.5),.157,H2,'stonepath')
 # A small garden return ramp joins the paving at the classroom arcade.
 m.prism(rect(10.55,-27.88,15.51,-25.45),.143,.222,'basalt')
def edit(m):
 clear(m);garden(m);flights(m);landing12(m);wheel(m)
 print('Bohui controls:',m.stats['bohui'],flush=True)
