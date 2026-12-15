"""Align the elevated field and the approach beneath it.
0406 seen from the ring, 0450 from the track (D, not A), 0418/19 at
the central exit, 0421 at B and 0423 looking back up the service lane.
"""
from fittings import *
from bohui import filter_sprays
D=5.486;H=5.485;R=26.05;GZ=8.25;AA=5.047;BB=3.2875
def palette(m):
 for name,ref,color,solid in [
 ('railGreen','sportFrame','#205047',True),('wireGreen','sportMesh','#30564d',True),
 ('oxidised','archFrame','#426457',False),('signNavy','archSign','#264c79',False),
 ('signGold','archSign','#f9dc72',False),('timberSlat','oak','#925c40',True),
 ('beechSeat','standTimber','#945433',True),('base12','concrete','#aaa7a4',True),
 ('slot12','archReveal','#585b60',False),('frosted','archPaving','#898889',True),
 ('pier12','archSoffit','#c4c3bd',True),('beam12','archSoffit','#aeadaa',True),
 ('weather','stone','#686866',False),('deepWindow','glassF','#41555e',True),
 ('gateSheet','archFrame','#454749',True),('matWhite','archStone','#d4d2c9',True),
 ('blueTag','archSign','#21749a',False),('ledge12','archSoffit','#b4b4ae',True)]:
  m.mat(name,ref,color,solid)
 m.lib['wireGreen'][15]=.205
 m.lib['signGold'][16]=.18
def net(m,p,q,y0,y1):
 l=dist(p,q)/.17;y=(y1-y0)/.17
 m.face([at(p,y0),at(q,y0),at(q,y1),at(p,y1)],'wireGreen',[(0,y),(l,y),(l,0),(0,0)])
def strand(m,p,q,y,r=.024,mat='railGreen'):
 m.pipe(at(p,y),at(q,y),r,mat,8,cap=False)
def stem(m,p,h,k,r=.04):
 m.cyl(*p,h,r,k-h,'railGreen',10)
 m.cyl(*p,h,.014+r,.106,'oxidised',10)
 m.cyl(*p,k-.053,.005+r,.079,'oxidised',10)
def badge(m,o,u,letter,y):
 # Readable from the track side, with a separate return face on the bridge.
 for sg in [1,-1]:
  v=mul(u,sg);n=ortho(v)
  a=add(o,mul(n,.058))
  m.wallshape(Point(0,y).buffer(.287,quad_segs=12),a,v,-.012,.013,'paperWhite')
  m.wallshape(Point(0,y).buffer(.272,quad_segs=12),a,v,.012,.021,'signNavy')
  text(m,letter,add(a,mul(n,.022)),v,y,.34,'signGold',.006,aspect=.97)
  if letter=='D' and sg==-1:
   k=add(a,mul(n,.045));m.wallshape(rect(-.34,y-.208,.34,y-.069),k,v,-.015,.003,'dusk')
   text(m,'D 号出口',add(k,mul(n,.005)),v,y-.138,.091,'paperWhite',.006)
def gate(m,curve,st,lo,hi,tag,width=2.984,seat=False,plate=False):
 # arc-length parameters. The original fence terminates at lo and hi.
 a=st-width/2;b=st+width/2;l=curve(a);r=curve(b)
 u=unit(sub(r,l));n=ortho(u);o=mix(l,r,.5)
 z=10.386;beam=D+2.412
 for s,t in [(lo,a),(b,hi)]:
  N=max(1,ceil((t-s)/2.886));pp=[curve(s+(t-s)*i/N) for i in range(N+1)]
  m.line(pp,D-.058,D+.735,.232,'base12')
  m.line(pp,D+.735,D+.794,.251,'pier12')
  for i,v in enumerate(pp):
   if i not in (0,N):stem(m,v,D+.775,z,.034)
  for v,w in zip(pp,pp[1:]):
   net(m,v,w,D+.827,z-.016)
   for y,r0 in [(D+.815,.023),(D+2.913,.018),(z,.025)]:strand(m,v,w,y,r0)
   if seat:
    uv=unit(sub(w,v));nv=ortho(uv)
    def seg(x,y,h,d,ma):
     m.bar(add(v,mul(nv,x)),add(w,mul(nv,x)),y,y+h,d,ma,.016)
    seg(-.334,D-.08,.321,.426,'timberSlat')
    for k0 in range(4):seg(-.154-.118*k0,D+.24,.048,.111,'beechSeat')
    seg(-.546,D+.032,.013,.009,'nut')
 for p in (l,r):stem(m,p,D-.04,z,.047)
 net(m,l,r,beam+.052,z-.01)
 for y,r0 in [(beam,.045),(beam+.134,.021),(D+2.913,.018),(z,.029)]:strand(m,l,r,y,r0)
 for sign,p in [(-1,l),(1,r)]:
  # The leaves fold open on to the green shoulder; they remain collidable.
  p=add(p,add(mul(n,.078),mul(u,-sign*.05)))
  q=add(p,add(mul(n,width*.429),mul(u,sign*width*.228)))
  y0=D+.084;y1=beam-.097
  for j in [p,q]:m.cyl(*j,y0,.023,y1-y0,'railGreen',9)
  net(m,p,q,y0+.023,y1-.016)
  for h in [y0,y0+.965,y1]:strand(m,p,q,h,.022)
  for yy in [y0+.29,y1-.218]:m.cyl(*p,yy,.043,.135,'oxidised',10)
  m.cyl(*q,y0+.915,.032,.208,'nickel',10)
 if tag:badge(m,o,u,tag,D+2.84)
 if plate:
  # Seven chequered covers on the expansion joint on the bridge side.
  for i in range(7):
   p=mix(l,r,i/7+.0016);q=mix(l,r,(i+1)/7-.0016)
   m.bar(add(p,mul(n,-.156)),add(q,mul(n,-.156)),D-.016,D+.039,.343,'gateSheet')
   for k in range(2):
    for j in range(4):
     a=add(mix(p,q,(j+.5)/4),mul(n,-.072-.162*k))
     m.bar(add(a,mul(u,-.021)),add(a,mul(u,.021)),D+.039,D+.042,.02,'nickel')
 if seat:
  for s,t in [(lo+.12,a-.071),(b+.071,hi-.12)]:
   p=curve(s);q=curve(t);nn=ortho(unit(sub(q,p)))
   drain(m,add(p,mul(nn,-.722)),add(q,mul(nn,-.722)),D-.026,.161)
  drain(m,add(l,mul(n,-.725)),add(r,mul(n,-.725)),D-.026,.161)
  # A thin, genuinely supported threshold across the slab height change.
  m.bar(add(l,mul(n,-.015)),add(r,mul(n,-.015)),D-.069,D+.024,.22,'gateSheet')
 return (wp(o,F),wp(l,F),wp(r,F))
def gallery(m):
 m.group('07b  体育馆 · 窗下弧台栏杆',G)
 # Match the gap against both actual door bays; no bars across the mats.
 for aa,bb in [(.049,.405),(.867,1.856),(2.313,3.083)]:
  def pts(r):return ring((0,GZ),r,aa,bb,max(9,round((bb-aa)*36)))
  band=Polygon(pts(15.629)+pts(15.062)[::-1])
  m.prism(band,5.439,5.639,'chamfer')
  m.prism(band,5.639,5.703,'deck')
  pp=pts(15.521)
  guard(m,pp,5.702,0,.901,dense=.125,rail='brushed')
  for a in [aa,bb]:
   p=add((0,GZ),rad(a,15.095));q=add((0,GZ),rad(a,15.521))
   guard(m,[p,q],5.702,0,.9,dense=.127)
  # Four millimetre rebate in the white, raised kerb.
  m.line(pts(15.632),5.56,5.573,.012,'jointTrim')
def deck(m,centre,north,south,xmax,half,piers):
 # Keep the measured axes of the original building openings. Set the rail
 # starts directly on the mesh ends, including the oblique one at B.
 h=H
 def edge(p,sg):
  z=centre+sg*half
  return cr([p,(p[0]+.48,p[1]-sg*.13),(p[0]+1.39,z),(p[0]+2.49,z)],6)+[(xmax,z)]
 n=edge(north,-1);s=edge(south,1)
 border=Polygon(n+s[::-1]).buffer(0);p=border.buffer(.116,join_style=1,quad_segs=6)
 m.prism(p,h-.683,h-.075,'pier12')
 m.prism(p,h-.075,h,'frosted')
 # Underbeams run underneath the portal. Keep the road between piers.
 m.box((north[0]+south[0]+2*xmax)/4,centre,h-.841,xmax-(north[0]+south[0])/2,.495,.173,'beam12')
 supports=[(x,centre) for x in piers]
 if centre>0:
  # 0423: looking back from the stair landing, the two far columns
  # straddle the short opening above the verge, beyond the kerb.
  supports=[(piers[0],centre),(5.666,centre-1.437),(7.058,centre+1.437)]
  for sign,x in [(-1,5.666),(1,7.058)]:
   m.box((x+piers[0])/2,centre+sign*1.437,h-.878,x-piers[0]+.535,.405,.241,'beam12')
 for x,zc in supports:
  m.box(x,zc,.135,.659,.711,4.483,'pier12')
  m.box(x,zc,.139,.675,.725,.239,'base12')
  m.box(x,zc,4.535,.805,.855,.182,'beam12')
  m.box(x,zc,h-.892,.546,half*1.7 if zc==centre else .722,.252,'beam12')
  for y in [.487,2.404,4.398]:m.box(x,zc,y,.662,.715,.014,'jointTrim')
 for pp,sg in [(n,-1),(s,1)]:
  if sg==1 and centre>0:
   # The curved cheek continues the south railing up to the mesh.
   # Do not run another straight rail across the new walking surface.
   from arcade import bridge_corner
   tangent=wp(bridge_corner()[-1],F)
   require(abs(tangent[1]-centre-half)<.00001,'wrong B bridge tangent')
   pp=[tangent,pp[-1]]
  guard(m,pp,h,.438,.729,.214,'base12','ledge12',.131,'brushed')
  m.line([(x,z-.109*sg)for x,z in pp],h+.178,h+.195,.012,'slot12')
  for x in np.arange(pp[0][0]+2.42,xmax-.137,1.52):
   for t in [-.114,.114]:m.box(x,centre+sg*half+t,h-.674,.012,.012,1.11,'jointTrim')
  # Soft water stains and seams along the coping interrupted by the uprights.
  for k in range(1,ceil((xmax-pp[0][0])/1.57)):
   x=pp[0][0]+1.54*k
   if x<xmax:m.box(x,centre+sg*half,h+.44,.016,.243,.037,'jointTrim')
 for k in range(1,int((xmax-max(north[0],south[0]))/.963)):
  x=xmax-.963*k
  m.box(x,centre,h+.0004,.006,2*half-.222,.001,'noslip')
 for r in [-1,1]:
  for k in range(2):
   x=xmax-.264-.155*k
   m.box(x,centre+r*half*.51,h+.002,.041,half-.239,.006,'satin')
def floodlight(m):
 # 0406 #3920: beyond the right gate jamb when leaving the gym.
 # 0450 #6: two stacked heads and a low utility box as seen from the field.
 m.group('04  D 门 · 弧网内侧双层场灯',F)
 angle=AA-3.052/R
 u=ortho(rad(angle));n=ortho(u)
 root=add((0,-25.5),rad(angle,R-.204))
 def p(s=0,d=0):return add(root,add(mul(u,s),mul(n,d)))
 m.mat('caseD','archFrame','#303336',True)
 m.mat('lensD','b8Glow','#f4ffff',False,emission=4.6)
 m.mat('wireD','archSoffit','#c4c3b6',False)
 m.cyl(*root,D+.27,.058,3.302,'caseD',14,.038)
 for y in [.403,.687,2.853,3.407]:
  m.cyl(*root,D+y,.067,.047,'caseD',14)
  if y<1:m.bar(p(0,-.126),p(0,.021),D+y,D+y+.055,.142,'caseD')
 m.bar(p(-.414,-.032),p(-.171,-.032),D+.145,D+.422,.111,'wireD')
 m.bar(p(-.397,.029),p(-.19,.029),D+.164,D+.4,.015,'matWhite')
 m.cyl(*p(-.291,-.031),D+.42,.012,2.421,'wireD',9)
 m.pipe(at(p(-.291,-.031),D+2.84),at(p(0,-.031),D+2.84),.012,'wireD')
 # Tilt the lenses down and inwards, not towards the windows of the gym.
 for i,hh in enumerate([2.864,3.439]):
  y=D+hh;ang=.454 if i else .658
  def q(s,t,d):
   return at(p(s,.165+d*cos(ang)+t*sin(ang)),y+t*cos(ang)-d*sin(ang))
  for side in [-1,1]:
   m.pipe(at(p(.035*side),y-.086),q(side*.145,0,-.031),.021,'caseD')
   m.pipe(q(.138*side,0,0),q(.171*side,0,0),.022,'satin')
  def panel(w,h,d):return [q(s*w,t*h,d) for s,t in [(-1,-1),(-1,1),(1,1),(1,-1)]]
  m.loft(panel(.139,.093,-.069),panel(.157,.119,.001),'caseD')
  m.loft(panel(.14,.101,.0015),panel(.14,.101,.0095),'lensD')
  for k in range(-3,4):m.pipe(q(.033*k,-.08,-.07),q(.033*k,.08,-.07),.006,'caseD',6,cap=False)
 m.stats['D_lamp']={'xz':wp(root,F),'heads':2,'arc_offset_m':-3.052,'est_from':'0406:3920,0450:6,0451:12'}
def bridges(m):
 # Erase each of the two old straight-rail links in its own z strip.
 for j in range(162,169):
  cut(m.s[j],lambda p:((p[:,2]>14)&(p[:,2]<23))|((p[:,2]>-15.45)&(p[:,2]<-8.74)&(p[:,0]>-18.1)))
 m.group('04  场门 · D 与体育馆相对',F)
 ca=lambda a:add((0,-25.5),rad(a/R,R))
 A,u,v=gate(m,ca,AA*R,4.91583054746*R,5.35230617898*R,'D',2.974,True)
 floodlight(m)
 m.group('04  场门 · B 对南翼步桥',F)
 B,l,r=gate(m,lambda z:(R,z),BB,.9956,5.5794,'B',2.902,plate=True)
 m.group('04  场门 · 中翼连廊口',F)
 C,c,d=gate(m,ca,6.1115966*R,5.99850174019*R,6.22350173470*R,None,3.093,plate=True)
 m.group('04  场门 · 南端连廊口',F)
 gate(m,lambda t:add((0,25.5),rad(t/R,R)),.24948*R,.175251458365*R,.323701468088*R,None,2.727,plate=True)
 m.group('09  南翼 · B 门外曲接步桥')
 deck(m,18.9,wp((R,.9956),F),wp((R,5.5794),F),12.092,1.852,[-3.844,5.996])
 m.group('09  中翼 · 6 号出口步桥')
 deck(m,-12,wp(ca(5.99850174019*R),F),wp(ca(6.22350173470*R),F),10.083,2.103,[-10.126,-3.758,3.739])
 m.stats['track_portals']={'D':A,'B':B,'central_exit':C,'B_link_axis':18.9,'central_link_axis':-12}
 gallery(m)

def kerb_lamp(m,x,z,h,a=0):
 # 0423: one kinked, upswept head at the road edge, not a row of
 # horizontal lights across the turning space below the arch.
 def q(r,y):return at(add((x,z),rad(a,r)),h+y)
 m.cyl(x,z,h,.073,.122,'anthracite',12)
 m.box(x,z,h+.10,.081,.078,2.715,'anthracite',a)
 m.pipe(q(0,2.774),q(-.127,2.999),.052,'anthracite',4)
 m.pipe(q(-.138,2.976),q(.571,3.421),.067,'bronzegrey',4)
 m.pipe(q(.017,3.026),q(.553,3.366),.032,'portLight',6)
def kerb_pot(m,x,z):
 h=.153
 m.cyl(x,z,h,.121,.419,'matWhite',22,.163)
 m.cyl(x,z,h+.406,.166,.041,'ledge12',22)
 m.cyl(x,z,h+.445,.146,.009,'loam',22)
 rng=planting(421)
 m.cyl(x,z,h+.449,.015,.434,'bark',8,.008)
 shrub(m,rng,(x,z),h+.809,.242,.389,'bush',11,(x,z,h+.776))

def sidegarden(m):
 s=m.s
 # The square piers below the B bridge have been re-sited astride the
 # street. Remove their old jackets, paving and attached hedge cards.
 m.drop(range(1003,1014),range(1037,1041),range(2675,2679))
 # Clear the four raised beds formerly placed across the new road. The
 # linked cards have the original ordering after the atrium cut.
 for i,n in [(496,456),(507,576),(501,288),(506,288)]:
  b=s[i];mask=b.v.reshape(-1,n,10)[:,:,2].mean(1)>8.1;compact(b,~mask[b.t[:,0]//n])
 for i in [497,498,499,500,502,503,504,505]:
  v=s[i].v.reshape(-1,9,10)[:,:,2].mean(1);filter_sprays(s,i,i+(2655-497 if i<502 else 2659-502),v>8.1)
 for i in range(2695,2699):cut(s[i],lambda p:p[:,2]>8.1)
 import arcade
 arcade.build(m)
 # A single line of lights follows the outer edge of the walkway.
 m.group('01  操场东侧 · 校道灯',F)
 kerb_lamp(m,29.342,1.061,.154,.036)
 kerb_pot(m,29.413,-.687)
 # The south pair follows the *world* kerb, not the oblique field grid.
 m.group('01  南翼拱廊 · 校道灯与陶盆')
 kerb_lamp(m,4.826,31.431,.153,.067)
 kerb_pot(m,4.901,29.874)
def streets(m):
 m.group('01  操场东侧 · 地面顶板与一层新步道')
 # The original cutouts carried a separate indirect light map. A single new
 # thin landing removes the baked silhouettes of the relocated structures.
 oldpad=Polygon([wp(q,F) for q in [(25.72,-25.32),(35.38,-25.32),(35.38,11.33),(25.72,11.33)]])
 foot=rect(-2.17,20.84,11.69,44.05).difference(wpoly(rect(-65,-80,25.859,52),F))
 surf=oldpad.union(foot).union(rect(4.49,12.986,11.70,21.19)).difference(rect(9.57,-26,26,13.047))
 m.prism(surf,.144,.156,'apron')
 m.group('SX8-S · 南翼面操场拱廊')
 # The arched openings look out across the blacktop, not on to a second line
 # of display boards. The original glazing stays behind the deep reveals.
 bounds=[20.85,26.97,32.91,38.94,44.06]
 A=rect(20.85,.141,44.06,5.394)
 u=(0,1);o=(11.639,0)
 for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
  c=(a+b)*.5;r=(b-a)*.5-.444;lower=1.022
  P=Polygon([(c-r,lower),(c+r,lower)]+[(c+r*cos(t),2.659+1.681*sin(t)) for t in np.linspace(0,pi,29)])
  A=A.difference(P)
  m.wallshape(P,(12.285,0),u,-.011,.012,'deepWindow')
  m.wallshape(P.difference(P.buffer(-.058)),(12.248,0),u,-.043,.041,'anthracite')
  m.box(11.924,c,.974,.776,2*r+.096,.076,'granite')
  for j in range(-3,4):
   z=c+j*r/3.52;top=2.656+1.672*sqrt(1-((z-c)/r)**2)
   m.box(12.220,z,lower,.099,.048,top-lower,'anthracite')
  m.box(12.224,c,2.58,.096,2*r,.056,'anthracite')
  for j in [-1,1]:
   m.box(11.561,c+j*r,.928,.033,.047,.111,'bronzegrey')
 m.wallshape(A,o,u,-.531,.046,'skyArch')
 m.box(11.642,32.453,.151,.154,23.21,.235,'granite')
 m.box(11.636,32.453,4.831,.119,23.21,.012,'jointTrim')
 # Follow the same curve used for the first part below the atrium parapet.
 p0=wp((34.11,11.42),F)
 points=cr([p0,(7.644,25.286),(7.476,28.083),(7.026,31.165),(6.981,34.92),(7.877,38.48),(8.467,41.464),(8.539,43.462),(8.958,46.714),(9.938,49.342)],9)
 street=LineString(points);edges=street.buffer(1.945,cap_style=2)
 # Join the two curved segments by a 12cm overlap of the return only.
 p=wp((34.108,11.06),F)
 join=Polygon([wp((34.11-2.119,11.29),F),wp((34.11+2.119,11.29),F),add(points[5],(1.929,0)),add(points[5],(-1.929,0))])
 m.prism(edges.union(join),.14,.166,'road')
 for sign in [-1,1]:
  line=street.offset_curve(sign*1.951)
  m.prism(line.buffer(.067,cap_style=2),.138,.191,'granite')
 # Continuous grass verge. There is no tree canopy between the bridge
 # rail and the road in the 0421 downward view.
 bank=rect(7.74,21.45,11.572,43.966).difference(edges.buffer(.13)).difference(wpoly(LineString([(31.871,5.512),(33.174,8.6),(34.11,11.42)]).buffer(2.246),F))
 bank=bank.intersection(rect(8.427,21.45,11.575,44.0))
 m.prism(bank,.141,.211,'sedge')
 rng=planting(421)
 for z in np.arange(22.09,43.4,.435):
  x=rng.uniform(9.41,11.47)
  if bank.buffer(-.18).covers(Point(x,z)):tussock(m,rng,(x,z),.21,.22,.196,'wildGrass',7)
 # Street lamps and dark grating stay at the west kerb, clear of pool door.
 for x,z in [(5.287,39.77)]:lamp(m,x,z,.151,3.311,.09)
 m.box(11.33,43.96,.153,1.904,.785,.173,'granite')
 m.box(11.474,44.422,.153,1.62,.24,.078,'basalt')
 for x in [10.89,11.948]:hand(m,(x,44.536),(x,43.791),.222,.317)
 # Narrow rounded planter at the shoulder next to the atrium.
 plantingbed=rq(6.816,13.485,5.039,.896,.426)
 m.prism(plantingbed,.132,.228,'granite');m.prism(plantingbed.buffer(-.086),.22,.243,'loam')
 for i in range(11):tussock(m,rng,(4.794+i*.399,13.521),.238,.27,.42,'bush',10)
def edit(m):
 palette(m);bridges(m);sidegarden(m);streets(m)
 print('Field:',m.stats['track_portals'],'Exhibits:',m.stats['small_garden'],flush=True)
