"""0472 160–196 s. Separate the 1F façades without translating the 2F rings.
Every displacement is in the local G (+z) direction. The original serving
windows, stair core and both upper footprints are alignment controls.
"""
from fit13 import *
from opening13 import daylight,open_soffit,segments
from scipy.spatial import cKDTree
def retract(z):
 return -RETREAT*np.clip((np.asarray(z)-8.25)/(23.-8.25),0.,1.)
def south(x):
 z=8.25+sqrt(max(0,20.85**2-x*x))
 return z+float(retract(z))
def dormove(b,v,offset):
 # local +Z in world horizontal axes
 q=rot((0.,1.),-G[2]);b.v[:,0]+=offset*q[0];b.v[:,2]+=offset*q[1]
 b.v[np.abs(offset)>1e-6,8:]=-1.
def move_hall(m):
 s=m.s
 # Door, threshold, lettering, kick mat and luminaires are a rigid unit.
 for j in range(776,790):
  shift(s[j],(*rot((0.,-RETREAT),-G[2]),0.))
 # Retain only the envelope south of the existing service partition.
 for j in range(790,800):
  b=s[j];cutpoly(b,rect(-25.,-33.,25.,-5.251),frame=G)
 for j in [*range(790,800),826,854]:
  b=s[j]
  if not len(b.v):continue
  v=local(b.v[:,:3],G);z=v[:,2];dz=retract(z)
  dormove(b,v,dz)
  sel=(z>8.25)&(z<23.)
  if sel.any():
   n=b.v[sel,3:6].copy();d=np.array([sin(G[2]),0.,cos(G[2])])
   n+=np.outer(n@d,d)*(1./(1.-RETREAT/(23.-8.25))-1.)
   b.v[sel,3:6]=n/np.maximum(1e-6,np.linalg.norm(n,axis=1,keepdims=True))
 # Derive object centres from the authoring schedule, NOT a vertex warp.
 # Preserve circular pendants, chairs, table thicknesses and lit stems.
 A=[(x,z) for x in [-16.047,-12.356,-8.662,-4.968,-1.274,2.42,6.114]
    for z in [.552,3.464,6.372,10.953,13.865,16.777,19.689,22.601,25.513]
    if hypot(abs(x)+1.42,max(0,z-8.25)+1.113)<=20.19]
 B=[(x,z) for x in [11.968,15.59,18.992] for z in [11.879,14.802,17.725,20.648]
    if hypot(abs(x)+1.297,z-8.25+1.123)<=20.18 and (x,z)!=(11.968,20.648)]
 allc=np.array(A+B+[(17.635,1.588),(17.635,4.387)]);tab=cKDTree(allc)
 benches=np.array([(19.751*cos(a),8.25+19.751*sin(a)) for a in [1.626,2.162,2.427,2.952]])
 bn=cKDTree(benches)
 ceiling=np.array([-2.097,1.965,6.027,10.089,14.151,18.213,22.275,26.337])
 n=0
 for j in [*range(834,854),855,856,857,858]:
  b=s[j];v=local(b.v[:,:3],G)
  if not len(v):continue
  if j<851:
   z=allc[tab.query(v[:,::2])[1],1]
   if j in (836,838,846,849):
    d,i=bn.query(v[:,::2])
    keep=np.ones(len(v),bool) if j!=836 else (d<1.59)&(v[:,0]<.5)
    z[keep]=benches[i[keep],1]
  elif j==852:continue
  else:z=ceiling[np.abs(v[:,2,None]-ceiling).argmin(axis=1)]
  dz=retract(z)
  assert not np.any(np.ptp(dz[b.t],axis=1)>.0001),('split rigid object',j)
  dormove(b,v,dz);n+=np.count_nonzero(abs(dz)>1e-6)
 m.stats['hall1_fit']={'frame':'G','source':'0472#19560,20160,21000,21480,22080,22440,22800',
  'north_cut':-5.251,'retreat_limit_m':RETREAT,'ramp_z':[8.25,23.0],
  'door_chord_centre':[20.85*cos(pi/20)/2,8.25+20.85*cos(pi/20)*sin(pi/3)-RETREAT],
  'rigid_accessory_vertices':int(n),'rigid_primitive_splits':0,'upper_ring_transform':'identity',
  'service_windows_transform':'identity','second_dining_hall_transform':'identity'}
def route_cut(m):
 # BA8 was a full cylinder at grade, and the warm-up block was a solid
 # extrusion. Their elevated sport surfaces are NOT entrance walls.
 s=m.s
 for j in [531,532,533,536]:
  cutpoly(s[j],rect(-28,-56,27,CROSS_FACE),frame=F)
 # Preserve all sides above the original concrete soffit.
 old=s[71]
 # hs selects complete faces, not a slab clip: the vertical triangles
 # finish at 4.830, not 4.51. Keep the actual horizontal soffit unchanged.
 Y=old.v[old.t,1]
 keep=Y.min(1)>4.80
 base=Batch(old.header.copy(),old.v.copy(),old.t[~keep].copy())
 compact(old,keep)
 cutpoly(base,rect(-8.728,-70,8,-44.36),frame=F)
 old.t=np.vstack([old.t,base.t+len(old.v)]);old.v=np.vstack([old.v,base.v])
 q=local(old.v[:,:3],F)[old.t]
 assert not np.any((q[:,:,1].min(1)<1)&(q[:,:,1].max(1)>3)&
   (q[:,:,0].max(1)>-8.727)&(q[:,:,2].min(1)<-47.7)), 'old inner wall survives'
 # Complete the two returns against the existing north face.
 m.group('13C · 架空台地内侧退界',F)
 m.bar((-8.757,-68.198),(-8.757,-49.138),.139,4.847,.238,'lining13',.043)
 m.bar((-8.708,-49.138),(-8.708,-44.36),.139,4.847,.283,'lining13',.05)
 m.bar((-8.70,-49.185),(-12.986,-47.786),.138,4.84,.166,'concrete13',.114)
 for i in range(4):
  a=-67.99+i*4.635;b=a+4.471
  curtain(m,(-8.617,a+.127),(-8.617,b-.147),1.418,3.507,4,1.247)
  m.box(-8.54,(a+b)/2,1.277,.217,b-a-.195,.125,'coal13')
  m.box(-8.624,a,.154,.307,.312,4.69,'concrete13')
 for y in (.633,1.174,3.835,4.461):m.box(-8.626,-57.821,y,.048,20.756,.017,'joint13')
 for z in (-67.63,-61.22,-54.70,-48.29):
  m.box(-8.391,z,.16,.271,.313,4.651,'beam13')
  m.box(-8.354,z,.16,.278,.321,.158,'coal13')
 # Long strip of transoms opposite the dining glass, not another entrance.
 m.group('13C · 横街对侧窗带与草沿',F)
 z=CROSS_FACE
 a=-17.587;b=17.563
 m.box((a+b)/2,z+.085,.133,b-a,.227,.731,'lining13')
 m.box((a+b)/2,z+.085,3.787,b-a,.231,1.134,'lining13')
 for j in range(5):
  x0=a+j*(b-a)/5;x1=x0+(b-a)/5;x=(x0+x1)/2
  # 0472 #21000: slender top lights, two intermediate horizontal rails
  # and a dark reveal. A recess instead of a view onto invented rooms.
  curtain(m,(x0+.283,z+.02),(x1-.283,z+.02),.842,3.837,8,1.206)
  m.box(x,z-.018,3.174,x1-x0-.414,.095,.063,'dark13')
  m.box(x,z+.748,.821,x1-x0-.26,.106,3.062,'night13')
  for u in (-2.52,-.868,.868,2.52):
   m.box(x+u,z+.569,3.123,1.098,.068,.052,'portLight')
  for u in (-2.84,-1.218,.404,2.026):
   m.box(x+u,z-.029,3.223,.044,.058,.59,'dark13')
  m.box(x,z-.021,.803,x1-x0-.36,.206,.066,'coal13')
  m.box(x,z+.283,3.938,x1-x0-.41,.266,.242,'beam13')
  for d in (-2.043,0,2.043):
   m.box(x+d,z+1.595,4.058,1.42,.107,.066,'portLight')
 for x in np.linspace(a,b,6):
  m.box(x,z+.031,.121,.611,.846,4.727,'lining13')
  m.box(x,z-.043,.124,.631,.879,.188,'coal13')
  for h in (.81,1.899,2.988,4.077):m.box(x,z-.396,h,.62,.012,.014,'joint13')
 # Do not create a room on the open side: this short return ends at the
 # intersection with the original track-wall curve.
 for p,q in [((17.555,z),(21.082,-42.047)),((21.082,-42.047),(23.308,-36.93))]:
  m.bar(p,q,.128,4.837,.253,'lining13',.047)
  seam(m,add(p,mul(ortho(unit(sub(q,p))),-.128)),add(q,mul(ortho(unit(sub(q,p))),-.128)))
 # The grass and covered columns sit outside the motor/foot lane.
 rng=planting(22080)
 green(m,rq(6.127,-45.616,25.51,2.226,.543),.224)
 for j in range(57):
  x=-6.02+(j%29)*.875;zz=-45.375-(j//29)*.79
  tussock(m,rng,(x,zz),.224,.236,.197,'wildGrass',4)
 for x in [-2.239,4.768,11.833,18.708]:
  m.box(x,-45.876,.154,.479,.623,4.591,'lining13')
  m.box(x,-45.876,.153,.501,.644,.135,'coal13')
  for h in np.arange(.911,4.62,1.061):m.box(x,-45.876,h,.486,.626,.016,'joint13')
 m.stats['cross_street']={'source':'0472#19320–23040','frame':'F','glazing_face':z,
    'old_arc_north':-51.174,'warmup_side':-8.728,'street_centre_G':CROSS,'level_2_retained':True}
def cover(m):
 # Underside only, tucked behind the exposed edges of the original decks.
 m.group('13C · 梁格与斜撑',G)
 roof=Polygon([(-27.928,17.25),(-23.649,18.07),(-18.348,18.98),(-14.73,21.52),
     (-7.,24.92),(1.157,25.81),(6.03,25.55),(11.635,23.21),(13.648,24.097),
     (11.221,27.49),(8.36,29.74),(3.06,31.87),(-3.708,34.27),(-27.93,34.27)])
 roof=open_soffit(roof)
 m.prism(roof,4.667,4.842,'soffit13')
 for x in np.arange(-27.254,12.353,1.59):
  k=roof.intersection(LineString([(x,14.),(x,37.)]))
  for a,b in segments(k):
   if dist(a,b)>.5:m.bar(a,b,4.401,4.68,.146,'beam13')
 for z in (21.524,25.837,29.992,33.901):
  k=roof.intersection(LineString([(-30.,z),(20.,z)]))
  for a,b in segments(k):m.bar(a,b,4.239,4.671,.286,'beam13')
 # The round columns are OUTSIDE the asphalt: the camera crosses the
 # posts, follows the lawn on its right and reaches the diagonal braces.
 posts=[(-19.10,19.15),(-17.214,20.812),(-15.211,24.18)]
 braces=[(-13.233,22.287),(-10.49,24.24),(-3.65,27.055),(5.72,26.512),(14.025,23.37)]
 for x,z in posts+braces:
  # Sloping struts stay on the building side of the walking line.
  if (x,z) in posts:
   assert not ROAD13.buffer(.4).contains(Point(wp((x,z),G)))
   assert roof.contains(Point(x,z)),('post misses soffit',x,z)
   cpost(m,(x,z),.119,4.847,.377,'concrete13')
   if x>-18:
    m.cyl(x+.455,z,.156,.074,4.52,'lining13',12)
    for h in [.226,1.877,3.961]:m.cyl(x+.455,z,h,.086,.037,'nickel',12)
  else:
   X=x+2.366;Z=z+1.568
   m.cyl(x,z,.111,.308,.299,'lining13',18)
   m.pipe((x,z,.229),(X,Z,4.754),.212,'concrete13',16)
   m.cyl(x,z,.315,.279,.04,'coal13',18)
   if x<-5:m.cyl(x-.346,z-.127,.143,.071,4.578,'lining13',10)
 m.stats['canopy_columns']={'source':'0472#18000–21240','frame':'G','round':posts,'inclined':braces,
  'interpretation':'column types and sequence observed, foot positions and count fitted'}
 for x in (-22.7,-17.986,-13.099,-8.363,-3.563,1.144,5.872):
  for z in (27.093,31.084):
   if roof.contains(Point(x,z)):sun(m,x,z,4.639)
def paving(m):
 m.group('13C · 横向通道与食堂台阶',G)
 rng=planting(47216)
 street=to_frame(ROAD13,G)
 walk=Polygon([(-28,16.055),(-20.81,15.275),(-18.75,17.68),(-15.28,21.73),
   (-11.61,24.3),(-7.46,25.7),(-1.23,26.513),(5.311,25.889),(8.61,24.498),
   (12.77,21.908),(15.291,20.482),(17.61,25.391),(9.122,29.155),
   (1.06,30.91),(-20.248,32.208),(-26.697,31.935),(-27.977,23.279)])
 # Cut the actual footprint, not an axis-aligned rectangle at the bend.
 apron=LineString([lp(wp(p,F),G) for p in FILM_TURN[3:]]).buffer(1.216,cap_style=1)
 m.prism(walk.union(apron).difference(street),.118,.189,'tile13')
 # Mark the separation between the curb courses and the road, not across it.
 for h in (-2.087,2.087):
  k=to_frame(LineString(list(LANE13.coords)[72:]),G).offset_curve(h)
  for d in sh.get_parts(k):
   m.line(list(d.coords),.167,.192,.059,'curb13')
 # Opening chord and entrance landing share the same rigid transform.
 a=pi/3;u=rad(a-pi/2);v=rad(a)
 p=(20.85*cos(pi/20)*.5,8.25+20.85*cos(pi/20)*sin(a)-RETREAT)
 def door(s,d):return add(p,add(mul(u,s),mul(v,d)))
 for j in range(3):
  H=.196+j*.021;R=1.739-j*.327
  m.bar(door(-3.208,R*.5),door(3.208,R*.5),.164,H,R,'step13')
  m.bar(door(-3.208,R-.017),door(3.208,R-.017),H,H+.002,.021,'noslip')
 for k in [-1,1]:
  m.bar(door(3.312*k,-.118),door(3.312*k,1.707),.154,.546,.21,'lining13')
  m.bar(door(3.312*k,-.118),door(3.312*k,1.717),.545,.574,.232,'concrete13')
 # Small low beds under the braces. Their shape is bounded by the shifted
 # dining curtain and must never extend into the passing lane.
 for x0,x1 in [(-17.78,-12.55),(-11.63,-5.24),(-4.671,4.21)]:
  e=[(x,south(x)) for x in np.linspace(x0,x1,19)]
  poly=Polygon([(x,z+.286) for x,z in e]+[(x,z+.879) for x,z in reversed(e)])
  green(m,poly,.264)
  for x,z in e[1::2]:tussock(m,rng,(x,z+.566),.257,.236,.317,'wildGrass',7)
 for p in [(-24.11,30.852),(-21.10,31.373),(-18.14,31.842)]:
  m.cyl(*p,.159,.18,.137,'coal13',14)
  m.blob(at(p,.429),(.248,.248,.248),'step13',14,8)
def edit(m):
 move_hall(m);route_cut(m);daylight(m);cover(m);paving(m)
