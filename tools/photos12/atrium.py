"""0417–0423. L-shaped stone steps, daylight wells, west opening and BO YA loggia."""
from fittings import *
from bohui import filter_sprays
B=-4.25;SPORT=-3.95;Y=.25;WEST=35.68;SX=30.79;SY=3.59;ST=11.43;ET=43.348;N=26
def east(z,x=WEST):return (F[0]+x/cos(.36)+(z-F[1])*tan(.36),z)
def side(z,x=WEST):return (x,lp(east(z,x),F)[1])
top=lambda i:B+(Y-B)*i/N
def zed(i):return SY+((ST-SY)-.66)*i/N+(.66 if i>=13.99 else 0)
def exx(i):return SX+((ET-SX)-1.05)*i/N+(1.05 if i>=13.99 else 0)
def meeting(i):return (exx(i),zed(i))
def clean(m):
 s=m.s
 m.drop(range(429,493),range(2647,2655),'TW8',509,2394,2396,2399,2445,2447,2518)
 # Existing 1F garden stair is now part of the open B1 yard. Subtract its
 # exact roof strip and fill only the remainder below the road to the west.
 new_hole=Polygon([east(-6.65),east(12.90),(9.652,12.90),(9.652,-6.65)])
 for i in (1,5,6):cutpoly(s[i],new_hole)
 patch=rect(-.86,7.18,9.65,10.82).difference(new_hole)
 m.group('01  西庭 · 道路下方结构补板')
 m.prism(patch,-.184,.15,'stone')
 # Road-side direction markers and two trees that stood in the new light opening.
 for i in (493,494,495):cut(s[i],lambda v:v[:,2]>0)
 for i,n in [(496,456),(507,576)]:compact(s[i],~np.isin(s[i].t[:,0]//n,[8,9]))
 for i in [501,506]:compact(s[i],s[i].t[:,0]//288!=4)
 for i in [497,498,499,500,502,503,504,505]:
  v=s[i].v.reshape(-1,9,10)[:,:,2].mean(1);filter_sprays(s,i,i+(2655-497 if i<502 else 2659-502),(v>-1)&(v<9.5))
 for i in range(2695,2699):cut(s[i],lambda p:(p[:,2]>-1)&(p[:,2]<10.0))
 for name,ref,col,solid in [('atriumTile','archPaving','#b3aba3',True),('tier','archStone','#969899',True),('tierNose','archStone','#acaead',True),('apron','archPaving','#a5a29c',True),('skyGrey','concrete','#a4aaab',False),('frit','archFrame','#345366',True),('space','archClad','#adbfc4',True),('darkGreen','archFrame','#476459',False),('rock','stone','#9b948a',False),('river','soil','#837968',False),('lightEarth','soil','#837961',False),('skyArch','wall','#e9e7df',True)]:m.mat(name,ref,col,solid)
def lightwell(m,x,z,w,d,a,mat,hi):
 # Teardrop openings on the tiered plinth, not planters on the pool floor.
 # The broad edge is a chord, the far side an asymmetric rounded return.
 q=Polygon(loop([(-.49,-.376),(-.43,-.49),(.46,-.49),(.5,-.249),(.41,.19),(.19,.46),(-.13,.45),(-.406,.224)],8))
 q=affinity.translate(affinity.rotate(affinity.scale(q,w,d,origin=(0,0)),a,origin=(0,0),use_radians=True),x,z)
 m.prism(q,B+.035,hi-.19,mat)
 m.prism(q.difference(q.buffer(-.158)),hi-.19,hi,mat)
 inside=q.buffer(-.163);m.sheet(inside,hi-.184,'frit')
 m.sheet(inside.buffer(-.024),hi-.107,'archGlass')
 u=rad(a);v=ortho(u)
 for b,r,count,l in ((u,v,6,d),(v,u,3,w)):
  for j in range(count):
   c=add((x,z),mul(r,l*((j+1)/(count+1)-.5)))
   line=LineString([add(c,mul(b,-5)),add(c,mul(b,5))]).intersection(inside)
   for t in sh.get_parts(line):
    if t.length<.073:continue
    p=list(t.coords);m.bar(p[0],p[-1],hi-.099,hi-.056,.034,'satin')
 return q
def stairs(m):
 m.group('AT8 · 博雅楼南阶及东侧看台')
 # A shared diagonal boundary joins both stair runs. The two concatenated
 # flights break at the same level so there are no wedges across the corner.
 ctr0=12.39
 for st,end,interval in [(ctr0,15.16,1),(15.16,20.79,2),(20.79,24.93,1),(24.93,28.73,2),(28.73,30.78,1),(30.78,100,2)]:
  for i in range(0,N,interval):
   j=i+interval;x0=min(end,exx(i));x1=min(end,exx(j));z0=zed(i);z1=zed(j);h=top(j)
   p=[(st,z0),(x0,z0),(x1,z1),(st,z1)]
   m.prism(p,B-.026,h-.046,'tier');m.prism(p,h-.046,h,'tierNose')
   if x0-st>.1:
    m.bar((st,z0+.011),(x0,z0+.011),h-.032,h+.001,.047,'tierNose')
    if interval==1:
     for d in [.058,.086]:m.bar((st,z0+d),(x0,z0+d),h+.001,h+.003,.011,'noslip')
 for z0,z1,interval in [(-3.195,-1.128,1),(-1.128,1.602,2),(1.602,3.57,1),(3.57,50,2)]:
  for i in range(0,N,interval):
   j=i+interval;z=min(z1,zed(i));w=min(z1,zed(j));x=exx(i);v=exx(j);h=top(j)
   m.prism([(x,z0),(v,z0),(v,w),(x,z)],B-.032,h-.049,'tier')
   m.prism([(x,z0),(v,z0),(v,w),(x,z)],h-.049,h,'tierNose')
   if z-z0>.09:
    m.bar((x+.007,z0),(x+.007,z),h-.041,h+.001,.043,'tierNose')
    if interval==1:m.bar((x+.079,z0),(x+.079,z),h+.001,h+.004,.023,'noslip')
 # Main walking lanes have repeated four-step stainless return loops.
 for x in (12.51,13.831,15.08,20.85,22.198,23.52,24.846,28.83,30.682):
  for j,k in [(0,3),(4,7),(8,12),(13,16),(17,20),(21,25)]:
   a=(x,(zed(j)+zed(j+1))*.5);b=(x,(zed(k)+zed(k+1))*.5)
   hand(m,a,b,top(j+1),top(k+1),.027)
 for z in (-3.065,-1.22,1.705,3.472):
  for j,k in [(0,5),(6,12),(13,18),(19,25)]:hand(m,(exx(j)+.144,z),(exx(k)+.249,z),top(j+1),top(k+1),.029,1)
 # Smooth structural cheek toward the open apron.
 f=lambda x,z:B+(z-SY)/(ST-SY)*(Y-B)
 p=rect(12.118,SY,12.397,ST)
 m.prism(p,B-.036,lambda x,z:f(x,z)+.532,'pearl')
 m.prism(p,lambda x,z:f(x,z)+.532,lambda x,z:f(x,z)+.581,'chamfer')
 for z in (SY,ST):
  m.box(12.255,z,f(12.26,z)-.02,.265,.093,.601,'pearl')
 # All five shaft locations were checked against the overhead view. Upper
 # edges clear the highest tread the footprint touches.
 wells=[(17.72,8.623,3.25,2.05,-.159,'honeyPanel',.126),
 (26.70,6.383,2.712,1.914,-.09,'greenPanel',-1.07),
 (28.03,9.905,3.772,1.806,.008,'bluePanel',.91),
 (35.728,.226,2.956,2.14,-pi*.5,'bluePanel',-.824),
 (40.893,5.612,2.284,2.713,pi*.473,'honeyPanel',.912)]
 for q in wells:lightwell(m,*q)
 drain(m,(12.28,11.614),(42.94,11.614),Y,.137)
 drain(m,(43.571,-3.17),(43.571,11.49),Y,.131)
 # 0472 f32640/33000: grey mat with a dark edge between threshold and
 # linear drain, not extending sideways underneath both door leaves.
 m.mat('porchMat13','mat','#888985',False)
 m.box(25.,12.218,Y+.0006,2.196,.992,.008,'mat')
 m.box(25.,12.218,Y+.0086,2.153,.949,.002,'porchMat13')
 rng=planting(421)
 for x,z,h in [(18.314,5.36,top(7)),(19.68,10.19,top(22)),(32.17,10.87,top(26)),(34.72,10.98,top(26)),(37.25,10.99,top(26)),(39.64,10.82,top(26)),(42.27,8.28,top(26)),(42.19,-.82,top(24)),(39.47,.381,top(20))]:
  i=next((i for i in range(1,N+1) if exx(i)>=x and zed(i)>=z),26)
  if i%2:i+=1
  h=top(i)
  m.box(x,z,h,.538,.456,.29,'cedarWood');m.box(x,z,h+.286,.561,.474,.046,'bronzegrey')
  shrub(m,rng,(x,z),h+.321,.358,.589,'bush',14)
def loggia(m):
 # U-shaped lower and upper galleries remain connected to each original door.
 m.group('AT8 · 首层敞廊及博雅楼拱窗')
 outer=[(9.65,-6.723),(45.2,-6.723)]+arc((45.2,-3.25),3.473,-pi/2,0,12)[1:]
 outer+=arc((45.2,11.4),3.473,0,pi/2,12)+[(28.058,14.873),(28.058,12.973),(9.65,12.973)]
 for h in (Y,5.485):
  if h==Y:inner=[(9.65,ST),(ET,ST),(ET,-3.195),(9.65,-3.195)]
  else:
   inner=[(9.65,10.335),(25.979,10.335),(27.55,10.475),(29.219,10.931),(30.433,11.47),(31.044,11.637),(42.59,11.637)]+arc((42.59,8.473),3.164,pi/2,0,15)[1:]+arc((42.59,-.036),3.164,0,-pi/2,15)+[(9.65,-3.2)]
  P=Polygon(outer+inner)
  m.prism(P,h-.429,h-.059,'pearl');m.prism(P,h-.059,h,'archStone')
  if h>1:
   guard(m,[(9.702,12.94)]+inner+[(9.702,-6.689)],h,.804,.266,.171,dense=.14)
   guard(m,[(9.702,12.94),(12.052,12.94)],h,.802,.26,.187,dense=.14)
  else:guard(m,[(9.65,ST),(12.24,ST)],h,.723,.391)
 # No freestanding column in the approach to the southern door.
 for x,z in [(11.85,11.853),(18.86,11.915),(29.92,12.304),(36.14,12.46),(42.35,12.47),(45.763,-2.871),(45.76,10.62)]:
  m.box(x,z,.242,.464,.47,4.819,'skyArch');m.box(x,z,.25,.485,.486,.109,'jointTrim')
  m.box(x,z,4.802,.529,.544,.263,'pearl')
 for x in [14.36,20.26,26.67,32.64,38.7]:
  for z in [-5.147,11.879 if x<29 else 13.36]:
   m.box(x,z,4.976,1.984,.19,.083,'nickel');m.box(x,z,4.96,1.925,.153,.018,'portLight')
 for z in [-1.248,4.03,8.89]:m.box(47.118,z,4.976,.19,1.864,.083,'portLight')
 # Segmental arcades and nested black window bars. The wall stands on the
 # courtyard side of the original glass passage; no academic door is blocked.
 P=rect(9.65,.224,43.348,5.066);bays=[(13.08,5.13),(19.53,5.39),(25.94,5.28),(32.39,5.32),(39.81,5.24)]
 for cx,w in bays:
  topcurve=[(cx-w/2*cos(t),2.702+1.406*sin(t)) for t in np.linspace(0,pi,27)]
  A=Polygon([(cx-w/2,1.415),*topcurve,(cx+w/2,1.415)])
  P=P.difference(A)
  # A transparent glazed infill sits 38 cm back from the stone reveal.
  m.wallshape(A,(0,-3.665),(1,0),-.014,.014,'archGlass')
  for j in range(9):
   x=cx+w*(j/8-.5)
   h=2.702+1.406*sqrt(max(0.,1-((x-cx)/(w/2))**2))
   m.box(x,-3.601,1.407,.055,.074,h-1.402,'anthracite')
  for y in [1.425,2.649,3.419]:
   width=w if y<2.71 else w*sqrt(1-((y-2.702)/1.406)**2)
   m.box(cx,-3.591,y,width,.083,.056,'anthracite')
  m.bar((cx-w/2,-3.263),(cx+w/2,-3.263),1.394,1.448,.582,'jointTrim')
  m.tube([(x,-3.598,h) for x,h in topcurve],.039,'anthracite',8)
 m.wallshape(P,(0,-3.43),(1,0),-.173,.302,'skyArch')
 m.box(26.487,-3.171,.18,33.707,.166,.094,'paleCap')
 text(m,'博 雅 楼',(35.951,-3.117),(1,0),3.994,.53,'marineblue',.042,.065)
 text(m,'BO YA BUILDING',(35.951,-3.117),(1,0),3.469,.163,'marineblue',.03,.043)
 # Gallery sign anchored to its lintel.
 m.box(45.51,3.61,3.366,.14,4.50,.535,'b8Ink')
 for z in [1.51,5.72]:m.cyl(45.51,z,3.877,.022,1.196,'brushed',9)
 # B1 arcade and exhibit below the new arched facade.
 for x in [11.87,17.91,23.87,29.84,35.82,42.2]:
  m.box(x,-3.537,B,.421,.478,.194-B,'pearl')
  m.box(x,-3.537,B,.459,.509,.199,'jointTrim')
  m.box(x,-3.537,-.416,.531,.544,.259,'chamfer')
  if x<40:
   m.box(x+2.933,-5.18,-.258,1.71,.184,.093,'bronzegrey')
   m.box(x+2.933,-5.18,-.269,1.658,.139,.018,'portLight')
 # Close the below-grade service edges, not the west end of the public aisle.
 for a,b in [((43.35,-6.67),(43.35,-3.178)),((43.35,ST),(43.35,14.82)),((43.35,14.78),(28.0,14.78)),((28,14.78),(28,12.86)),((28,12.86),(9.65,12.86))]:
  m.bar(a,b,B,-.159,.146,'alabaster')
 m.box(26.5,-6.687,B,33.9,.093,-B-.158,'dusk')
 m.box(27.673,-6.417,B,31.504,.304,.23,'jointTrim')
 m.box(27.607,-6.417,-.82,31.292,.364,.685,'pearl')
 frameglass(m,(9.721,-6.45),(20.073,-6.45),B+.043,-.77,7,2.56)
 # DEEP SPACE STATION: folded white reveal, blue rail and round portlights.
 o=(0,-6.224);main=rect(20.08,B,43.30,-.171)
 port=rq(25.91,-2.873,10.52,3.155,.53,9)
 panel=main.difference(port)
 for x,h,r in [(32.45,-2.05,.32),(34.61,-1.650,.429),(36.013,-2.51,.258),(38.3,-2.2,.46),(40.71,-1.69,.31)]:
  dot=Point(x,h).buffer(r,quad_segs=12);panel=panel.difference(dot)
  m.wallshape(dot,o,(1,0),-.146,-.108,'archGlass')
  m.wallshape(dot.buffer(.051).difference(dot),o,(1,0),.031,.071,'satin')
 m.wallshape(panel,o,(1,0),-.11,.038,'alabaster')
 m.wallshape(port.buffer(.107).difference(port),o,(1,0),.041,.101,'psBlue')
 frameglass(m,(20.67,-6.405),(31.177,-6.405),B+.027,-1.302,8,2.147,'satin')
 for x in (24.60,24.76,27.24,27.40):m.cyl(x,-6.244,B+.66,.02,1.04,'satin',8)
 text(m,'深空驿站  DEEP SPACE STATION',(25.97,-6.142),(1,0),-.923,.238,'ink',.027,.054)
 for a,b in [(31.28,43.27),(10.07,19.96)]:m.bar((a,-6.067),(b,-6.067),B+.35,B+.425,.117,'psBlue')

def garden(m):
 m.group('AT8 · 下沉庭院及砾石花境')
 # Parallel two-step threshold across the oblique western arcade.
 z0,z1=-6.649,12.895
 slab=[east(z0,WEST+.78),(ET,z0),(ET,14.80),(28,14.8),(28,12.9),east(z1,WEST+.78)]
 m.prism(slab,B-.244,B,'atriumTile')
 for j in range(2):
  x=WEST+.78-.39*j
  q=[east(z0,x),east(z1,x),east(z1,x-.39),east(z0,x-.39)]
  m.prism(q,B-.15,B+.15*(j+1),'deck')
  m.bar(east(z0,x),east(z1,x),B+.15*(j+1)-.025,B+.15*(j+1)+.001,.058,'tierNose')
 # Stone joints are split around the rain garden. Nothing runs through a bed.
 shape=Polygon(loop([(10.26,.953),(11.38,-.411),(14.913,-1.41),(22.55,-1.637),(27.23,-1.441),(28.378,-.78),(28.25,.584),(26.842,1.206),(22.44,1.312),(16.635,1.225),(13.39,1.446),(11.28,1.492)],10))
 m.prism(shape,B-.017,B+.069,'lightEarth')
 m.prism(shape.buffer(.082).difference(shape),B-.015,B+.093,'granite')
 m.prism(shape.buffer(.096).difference(shape.buffer(.075)),B+.084,B+.098,'jointTrim')
 clear=Polygon(slab).difference(shape.buffer(.10)).intersection(rect(-7,-6.52,31.32,11.82))
 # Staggered rectangular granite paving (only a 2 mm joint reveal).
 for i in range(-5,11):
  z=1.10+i*1.048;l=LineString([(-4,z),(31.4,z)]).buffer(.005).intersection(clear)
  m.sheet(l,B+.0016,'noslip')
  for j in range(19):
   x=-2.92+j*1.85+.925*(i%2)
   m.sheet(rect(x-.004,z,x+.004,z+1.048).intersection(clear),B+.0017,'noslip')
 # A long planted centre, not five separate raised tubs.
 rng=planting(10073)
 for i in range(244):
  p=(rng.uniform(10.37,28.28),rng.uniform(-1.6,1.46))
  if not shape.buffer(-.173).contains(Point(p)):continue
  if i%19==1:shrub(m,rng,p,B+.071,.474,.695,'bush',12)
  else:tussock(m,rng,p,B+.068,rng.uniform(.178,.384),rng.uniform(.169,.448),'wildGrass' if i%5 else 'bush',rng.integers(10,20))
 for j in range(41):
  p=(rng.uniform(10.69,28.3),rng.uniform(-1.4,1.42))
  if shape.contains(Point(p)):m.blob(at(p,B+.127),(rng.uniform(.134,.52),rng.uniform(.139,.401),rng.uniform(.109,.35)),'rock',8,4,.19)
 for p,h in [((13.98,.192),3.483),((26.73,-.221),3.911),((21.54,-.891),2.91),((11.651,.321),2.667)]:
  tree(m,rng,p,B+.045,h,.067,True)
 for x in [19.774,30.122]:
  m.cyl(x,-4.896,B,.474,.298,'tier',15,.58)
  tree(m,rng,(x,-4.896),B+.256,2.398,.046,True)
 for x,z in [(11.053,1.826),(29.189,1.672)]:
  lamp(m,x,z,B,2.94,pi*.74)
 for x in [5.214,8.26]:
  # open benches along the edge, clear of the two direct walking lines
  for z in [-3.02,9.06]:
   if not Polygon(slab).buffer(-.75).contains(Point(x,z)):continue
   for u in (-.64,.64):m.box(x+u,z,B,.18,.417,.406,'anthracite')
   for j in range(4):m.box(x,z-.204+j*.136,B+.403,1.96,.125,.061,'cedarWood')
 for j,z in enumerate((-1.613,6.346,11.283)):
  p=east(z,WEST+1.953)
  q=rq(*p,1.364,2.207,.511)
  m.prism(q,B,B+.13,'granite');m.sheet(q.buffer(-.085),B+.132,'river')
  for u in (-.631,0,.631):shrub(m,rng,add(p,(0,u)),B+.142,.551,.782,'bush',22)
  if j==1:tree(m,rng,p,B+.131,2.95,.046,False)
 # The west part of the trench runs under the edge of the north and south wings.
 for z in (-6.65,12.896):
  p=east(z,WEST);q=(9.721,z)
  m.bar(p,q,B-.13,-.154,.139,'alabaster')
  a=add(p,(.203,0));c=mix(p,q,.87)
  frameglass(m,a,c,B+.072,-.463,5,2.481,'warmWhite','archGlass',.057)
def westedge(m):
 m.group('AT8 · 雨棚下校道与侧庭栏杆')
 # This line is the actual long side of the 1F blacktop, not the B1 passage.
 def flat(z,x):return east(z,x)
 u=cr([(13.74,11.53),(9.17,11.54),(6.38,11.52),east(11.04),east(8.821),east(2.65),east(-3.948),east(-6.07),(1.84,-6.65),(6.08,-6.66),(9.568,-6.66)],7)
 # Keep a thin edge slab under the whole barrier. The guard is seen obliquely
 # above the table-tennis hall on the walk back from 0423.
 a=east(-6.65);b=east(12.9)
 westline=[(9.662,12.9),b,a,(9.637,-6.65)]
 curb=LineString(westline).buffer(.334,cap_style=2,join_style=1)
 m.prism(curb,-.184,.196,'pearl')
 guard(m,westline,.186,.446,.657,.184,dense=.123)
 m.group('AT8 · 运动场东侧黑色通行道',F)
 # At grade, the street has two curved approaches to the courtyard.
 # Follow the filmed turn between the curved planting margin and the
 # square bridge pier; the former start ran through the raised tree bed.
 road=LineString(cr([(35.183,-45.63),(33.46,-41.13),(32.27,-36.23),(31.89,-31.29),(31.55,-27.34),(31.297,-23.031),(31.449,-14.486),(31.581,-5.04),(31.715,1.36),(31.871,5.512),(33.174,8.6),(34.11,11.42)],13))
 m.prism(road.buffer(2.119,cap_style=2),.141,.165,'road')
 for s in (-1,1):
  p=road.offset_curve(s*2.123)
  if p.geom_type=='LineString':m.prism(p.buffer(.059,cap_style=2),.139,.184,'granite')
 from sport import kerb_lamp
 for z in [-22.507,-9.74]:
  kerb_lamp(m,29.031,z,.151,-.044)
 for z in (-18,-10.69,-3.2):
  m.box(34.328,z,.151,.985,5.016,.092,'granite')
  m.box(34.328,z,.242,.865,4.924,.027,'sedge')
  rng=planting(int(1172+z))
  for j in range(10):shrub(m,rng,(34.391,z-2.242+.496*j),.251,.437,.568,'bush',13)
def edit(m):
 clean(m);stairs(m);loggia(m);garden(m);westedge(m)
 m.stats['atrium']={'floor':B,'wells_in_steps':5,'flights':['south','east'],'rises':26,'portal':[east(-6.65),east(12.9)],'rise_to_hall':SPORT-B}
 print('Courtyard:',m.stats['atrium'],flush=True)
