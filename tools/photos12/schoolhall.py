"""Walkable changes tied to 0417/0418, 0421 and 0454–56.
The bridge is the registration constraint. The south light gallery survives
behind the new wall, accessed at three openings, rather than closing a stair.
x,z: ground plane; h: elevation of the original finish, still the collision floor.
"""
from fittings import *
from entry import artwork
D=5.485
E=-11.182

def prep(m):
 s=m.s
 # Isolate only the cross-hall sign. The second face hangs over the gallery.
 for j in (1731,1732,1733,1734,1735):
  cut(s[j],lambda p:(abs(p[:,0]-16.62)<.136)&(abs(p[:,2]+12.)<2.01)&(p[:,1]>7.96)&(p[:,1]<9.213))
 m.drop(316,2439,2538)
 for dy in [0,19]:
  for j in (1365,1367,1370,1371):cutpoly(s[j+dy],rect(10.53,-16.08,39.02,-9.898))
 # Remove just the old western pair of sidelights and the overwide frame.
 for j in range(1750,1762):cutpoly(s[j],rect(9.871,-15.638,10.650,-9.867))
 m.drop(2440,2509)
 # The second bridge faces 0421's return stair. Retain the two corner grids.
 for j in range(1873,1884):cutpoly(s[j],rect(11.866,17.002,12.648,20.799))
 m.drop(2443,2480)
 # 1F under the bridge landing: keep the sign and frame above the doorway.
 for j in (1862,1864,1866):
  cutpoly(s[j],rect(23.524,12.866,26.476,13.378),(.245,3.17))
 for j in (1620,):
  cutpoly(s[j],rect(12.001,16.625,27.967,21.34))
 # Swapping the running finish to dark polished terrazzo must not create
 # extra walkable walls or make appliances count as fluorescent emitters.
 for name,base,col in [('mortar12','archReveal','#48484b'),('leafDark12','bush','#32553d'),
  ('leafMid12','bush','#4f7547'),('leafTip12','bush','#708c52'),('sill12','archFrame','#716f6b'),
  ('satinWall','lo8Dado','#cbc8c1'),('agate12','archSign','#17636d'),('ext12','archFrame','#934442'),
  ('ash12','archFrame','#989994'),('floorBlue','lo8Polish','#6b9ca8'),('darkWax','lo8Polish','#8d8b89'),
  ('agatePaper','bookpaper','#e9e6de'),('terrazzo12','lo8Polish','#b4b0ac')]:m.mat(name,base,col,False)
 for name in ('floorBlue','darkWax','terrazzo12'):
  m.lib[name][12:14]=[.214,.055]
 m.lib['leafMid12'][1]&=~1

def plant(m,x,z,h,seed=0,tall=False,white=True):
 # Tapered pedestal and irregular arched leaves. All foliage is double-sided;
 # no opaque billboards across the route, only the pot is solid.
 rng=planting(seed);base=.613 if tall else .433;ma='plantPot' if white else 'rustpot'
 m.cyl(x,z,h+.001,.174,.018,'smoke12',20,.181)
 m.cyl(x,z,h+.019,.149,base-.038,ma,20,.207)
 if not white:
  for j in range(6):m.cyl(x,z,h+.089+j*.056,.161+j*.009,.01,'caseTrim',20,.162+j*.009)
 m.cyl(x,z,h+base-.022,.216,.028,ma,20,.213)
 m.cyl(x,z,h+base+.004,.187,.006,'loam',18)
 for k in range(18):
  u=rad(k*2.399+seed*.19);v=ortho(u)
  rh=.36+(k%6)*.073+rng.random()*.143
  out=.135+.185*(1-rh/1.12)+rng.random()*.118
  if tall:out*=.906;rh*=1.24
  def tip(t,d=0):
   p=add((x,z),add(mul(u,.03+out*t*t),mul(v,d*(.012+.044*sin(t*pi))+.04*sin(3*t+k))))
   return at(p,h+base+rh*(1.26*t-.49*t**3))
  ma=['leafDark12','leafMid12','leafMid12','leafTip12'][(k+seed)%4]
  m.pipe(tip(0),tip(.312),.0065,'leafDark12',5)
  for a,b in ((.312,.53),(.53,.826),(.826,.995)):
   L=[tip(a,-1),tip(a,1),tip(b,1),tip(b,-1)]
   m.face(L,ma);m.face(L[::-1],ma)

def firemap(m,o,u,h):
 v=ortho(u)
 def back(w,y,t,z,mt):m.wallshape(rect(-w/2,y-t*.5,w/2,y+t*.5),o,u,z,z+.007,mt)
 back(.84,h,.514,0,'sill12');back(.817,h,.491,.008,'agatePaper')
 back(.814,h+.193,.087,.017,'agate12')
 # Small abstract orientation diagram; no photo or personal information.
 for step in (-1,0,1):
  back(.637,h-.04+.094*step,.008,.018,'peg')
  for j in range(4):
   d=(j-1.5)*.152
   m.wallshape(rect(d-.047,h-.022+.094*step,d+.047,h+.019+.094*step),o,u,.017,.022,'service12' if step or j!=2 else 'jade12')
 text(m,'楼 层 导 览',add(o,mul(v,.025)),u,h+.193,.046,'paperWhite',.005)

def airlock(m,o,u,h,w=2.225,H=2.689,fans=True):
 # u is the width axis, v points into the corridor. Both leaves fold
 # towards the bridge. The narrowest free passage is still > 1.7 m.
 v=ortho(u)
 def Q(a,b):return add(o,add(mul(u,a),mul(v,b)))
 def block(a,b,y,width,dep,high,mat):
  m.box(*Q(a,b),h+y,width,dep,high,mat,atan2(u[1],u[0]))
 block(0,0,H,w+.199,.197,.081,'anthracite')
 block(0,.028,.003,w+.092,.866,.012,'slip12')
 for side in [-1,1]:
  block(side*(w*.5+.045),0,0,.09,.157,H,'anthracite')
  a=Q(side*(w*.5-.025),-.026);b=Q(side*(w*.5-.152),-w*.463)
  m.bar(a,b,h+.06,h+H-.063,.016,'safetyGlass')
  for t in [0,1]:
   p=mix(a,b,t)
   m.box(*p,h+.018,.035,.037,H-.026,'anthracite')
  for s in [.021,H-.071]:m.bar(a,b,h+s,h+s+.048,.036,'anthracite')
  for d in [-1,1]:
   p=mix(a,b,.864);q=add(p,mul(u,.062*d))
   m.cyl(*q,h+.684,.014,.994,'bronzegrey',9)
   for y in (.745,1.618):m.pipe(at(p,h+y),at(q,h+y),.011,'nickel',7)
  for t in [.182,1.385,H-.238]:block(side*(w*.5-.016),-.045,t,.044,.055,.092,'cast12')
  block(side*w*.254,-.044,H-.105,.277,.081,.068,'bronzegrey')
  if not fans:continue
  off=side*(w*.272+.12);W=w*.442
  block(off,.299,H+.181,W,.269,.328,'plastic12')
  block(off,.436,H+.229,W-.061,.009,.163,'sill12')
  for j in range(24):block(off+W*(j-11.5)/26,.444,H+.152,.015,.008,.157,'service12')
  for j in range(3):block(off,.31+j*.04,H+.169,W-.029,.019,.018,'sill12')
 block(0,.208,H+.143,.371,.052,.16,'ink')
 text(m,'安全出口',Q(0,.236),u,h+H+.223,.072,'running12',.007)

def west(m):
 m.group('SC8-C-2F · 12 六号出口与折扇门',WORLD,INTERIOR)
 x=10.226;zc=-12.0;h=D
 # The wall beside the door is deliberately asymmetric. A wall-mounted
 # floor map and a low six-exit plate sit on the right when walking out.
 gap=1.167
 for a,b in [(-15.647,zc-gap),(zc+gap,-9.855)]:
  m.box(x,(a+b)/2,h,.53,b-a,3.682,'paleWall')
  m.box(x+.275,(a+b)/2,h+.02,.029,b-a,1.296,'satinWall')
  m.box(x+.293,(a+b)/2,h,.022,b-a,.074,'kick12')
 m.box(x,zc,h+2.697,.532,gap*2,3.682-2.697,'paleWall')
 airlock(m,(10.279,zc),(0,-1),h,2.189,2.67)
 m.box(9.936,zc,h+2.927,.05,1.728,.387,'agate12')
 text(m,'教学区',(9.902,zc),(0,1),h+3.123,.172,'paperWhite',.009)
 firemap(m,(10.506,-13.926),(0,-1),h+1.649)
 m.box(10.536,-14.147,h+1.069,.038,.717,.21,'agate12')
 text(m,'6号出口',(10.559,-14.147),(0,-1),h+1.176,.124,'paperWhite',.011)
 m.box(10.574,-15.187,h+.089,.152,.691,1.504,'ext12')
 for z in [-15.344,-15.031]:
  m.box(10.661,z,h+.231,.024,.259,1.218,'bookpaper')
  m.box(10.677,z,h+.284,.011,.23,.848,'smoke12')
  m.box(10.68,z,h+1.185,.008,.188,.027,'ext12')
 m.box(10.522,-10.418,h+1.202,.052,.578,.077,'caseTrim')
 text(m,'小心地滑',(10.526,-10.418),(0,-1),h+1.368,.062,'peg',.007)
 # This pair sits flush on the west return, not in the bridge throat.
 plant(m,11.745,-10.394,h,423,True,True)

def south(m):
 m.group('SC8-S-2F · 12 南翼桥头与楼梯厅',WORLD,INTERIOR)
 h=D;zc=18.9;x=12.218
 for a,b in [(16.998,17.642),(20.158,20.802)]:
  m.box(x,(a+b)/2,h,.53,b-a,3.682,'paleWall')
  m.box(x+.276,(a+b)/2,h+.017,.028,b-a,1.33,'satinWall')
  m.box(x+.293,(a+b)/2,h,.022,b-a,.069,'kick12')
 m.box(x,zc,h+2.704,.53,2.516,.978,'paleWall')
 airlock(m,(x+.079,zc),(0,-1),h,2.368,2.671)
 m.box(11.931,zc,h+2.935,.054,1.628,.382,'agate12')
 text(m,'南教学楼',(11.897,zc),(0,1),h+3.124,.172,'paperWhite',.009)
 import southstairs
 southstairs.edit(m)
 plant(m,13.678,20.301,h,420,False,True)
 plant(m,15.329,20.31,h,421,False,False)
 # Locate the 1F pair on the SAME centreline as the existing header.
 m.group('SC8-S-1F · 12 南门至采光井大阶梯',WORLD,INTERIOR)
 airlock(m,(25.,13.13),(1,0),.25,2.743,2.796,False)
 for h in (.25,5.485):
  m.box(20.672,23.859,h+1.523,.61,.085,.348,'agate12')
  text(m,'1F' if h<1 else '2F',(20.672,23.812),(-1,0),h+1.698,.192,'paperWhite',.012)
 # The floor-number sign above is mounted on the end return, not open air.


def partition(m,a,b,h,n):
 # Recessed doors at the two ends. 160 mm over the centre, 336 at the nibs.
 z=E;x=(a+b)*.5;L=b-a
 m.box(x,z+.114,h,L,.228,3.682,'paleWall')
 for side in [-1,1]:
  face=z+.114+.118*side
  m.box(x,face,h+.018,L,.021,1.385,'satinWall')
  m.box(x,face+side*.011,h,L,.024,.084,'kick12')
  m.box(x,face+side*.01,h+1.381,L,.018,.028,'edgeWhite')
 for k in (a+.204,b-.204):
  m.box(k,z-.078,h,.406,.211,3.677,'paleWall')
  m.box(k,z-.186,h+.016,.41,.031,1.382,'satinWall')
  m.box(k,z-.21,h,.419,.025,.078,'kick12')
  for q in [-.204,.204]:
   m.box(k+q,z-.09,h+.039,.013,.19,1.35,'satinWall')
   m.box(k+q,z-.097,h,.021,.203,.079,'kick12')
  if k==a+.204:
   m.box(k,z-.213,h+.431,.295,.028,.128,'bronzegrey')
   # A compact green directional plate by each return.
   pts=[(-.122,.496),(-.047,.55),(-.047,.522),(.09,.522),(.09,.472),(-.047,.472),(-.047,.442)]
   m.wallshape([(xx,yy+h) for xx,yy in pts],(k,z-.234),(-1,0),0,.004,'running12')
 # Alternating exhibition panels on the open-gallery side.
 if L>4:
  artwork(m,x,z+.246,(1,0),h+2.12,1.398)
  for j in range(2):
   off=(-.24 if j==0 else .245)*L
   if L<5.5 and j==1:break
   artpanel(m,x+off,z-.016,(-1,0),h+2.117,.934 if L<5.5 else 1.043,n*2+j)

def artpanel(m,x,z,u,h,w,n):
 # Hand-drawn miniatures: a mountain print, an abstract city, a sun and trees.
 if n%3==0:
  artwork(m,x,z,u,h,w);return
 o=(x,z)
 def patch(p,v,mat):
  m.wallshape(p,o,u,v,v+.005,mat)
 patch(rect(-w*.5,h-.387,w*.5,h+.387),-.002,'sill12')
 patch(rect(-w*.476,h-.36,w*.476,h+.36),.005,'agatePaper')
 patch(rect(-w*.39,h-.281,w*.39,h+.277),.011,'duckblue' if n%3==1 else 'gold12')
 patch(Point(w*.198,h+.141).buffer(.068,quad_segs=6),.018,'chalkpin' if n%3==1 else 'orange12')
 if n%3==1:
  for j in range(7):
   r=-.372+j*.108;ht=.208+.095*sin(j*1.39+n)
   patch(rect(w*r,h-.257,w*(r+.092),h-.223+ht),.025,'bookpaper' if j%2 else 'blueWax')
   for k in range(1+int(ht/.112)):
    patch(rect(w*(r+.011),h-.221+k*.076,w*(r+.06),h-.203+k*.076),.031,'duckblue')
 else:
  for j in range(6):
   r=-.308+j*.114;ht=.378+.097*sin(j*1.417+n)
   patch(rect(w*r-.009,h-.256,w*r+.008,h-.263+ht),.02,'rustpot')
   patch([(w*r-.086,h-.087),(w*r+.086,h-.087),(w*r,h-.231+ht)],.027+j*.006,['leafDark12','leafMid12','leafTip12'][j%3])

def services(m,h):
 # Real crossway light bars sit BELOW the long service trays and pipework.
 for k in [-14.626,-12.091,-12.748]:
  w=.318 if k==-12.748 else .188
  m.box(24.829,k,h+3.452,28.302,w,.188,'service12')
  for d in [-1,1]:m.box(24.829,k+d*w*.466,h+3.428,28.304,.019,.042,'cast12')
 for j,k in enumerate([-15.073,-13.027,-12.25,-11.713,-13.954]):
  r=[.04,.024,.024,.05,.043][j]
  m.pipe((10.514,k,h+3.409),(39.795,k,h+3.409),r,'pipe12',9)
  for x in np.arange(11.68,39.,3.235):
   m.pipe((x-.084,k,h+3.409),(x+.084,k,h+3.409),r+.009,'edgeWhite',9)
 for i,x in enumerate(np.arange(12.143,39.,3.176)):
  m.box(x,-13.642,h+3.281,.043,4.547,.042,'pipe12')
  for z in [-15.561,-14.218,-11.716]:m.cyl(x,z,h+3.287,.012,.385,'cast12',6)
  for z in [-14.216,-12.951]:m.cyl(x,z,h+3.091,.011,.213,'cast12',7)
  m.box(x,-13.588,h+3.059,.158,1.635,.062,'service12')
  m.box(x,-13.588,h+3.034,.113,1.611,.029,'light12')
  if i%2:continue
  m.box(x+.927,-14.652,h+3.436,.759,.673,.129,'plastic12')
  for j in range(10):m.box(x+.927,-14.925+.061*j,h+3.43,.683,.029,.011,'sill12')

def hall(m,h):
 floor=2 if h<7 else 3
 m.group(f'SC8-C-{floor}F · 12 教学内廊与外廊通口',WORLD,INTERIOR)
 # The body stays on the .485 surface below; finishes repair the old two
 # narrow guide lines without extruding phantom collision steps.
 a=10.397 if floor==2 else 10.507
 end=39.012
 # 0454, frames 117–225: the cool strip continues beyond the door jamb
 # on the teaching side. Its width is fitted to the threshold, not surveyed.
 seam=-14.902
 m.sheet(rect(a,-16.206,end,seam),h+.008,'floorBlue')
 m.sheet(rect(a,seam,end,E+.12),h+.008,'darkWax')
 m.sheet(rect(a,-16.44,16.273,-16.206),h+.008,'floorBlue')
 m.box((a+end)/2,seam,h+.008,end-a,.012,.0018,'sill12')
 for x in [16.306,27.649,38.977]:
  m.box(x,-13.807,h+.0083,.006,4.876,.001,'sill12')
 # 14.99 aligns with the court-side outer gallery spur. Keep the opposite
 # end equally open, and never seal the 1F stair below.
 bays=[(12.021,13.788),(16.136,22.897),(25.374,31.872),(34.365,38.684)]
 for j,(a,b) in enumerate(bays):partition(m,a,b,h,j)
 for a,b in [(13.788,16.136),(22.897,25.374),(31.872,34.365)]:
  x=(a+b)/2
  m.box(x,E+.114,h+2.555,b-a,.228,1.127,'paleWall')
  m.box(x,E+.105,h+2.518,b-a+.021,.279,.041,'edgeWhite')
  for k in [a,b]:m.box(k,E+.111,h,.062,.292,2.523,'edgeWhite')
  m.sheet(rect(a,E+.12,b,E+.604),h+.008,'darkWax')
 # The reference has a dark skirting, much higher stone lining than v11.
 # Keep the actual door gaps and all eight authorable classroom instances.
 for j in [0,1]:
  dx=11.3*j
  for a,b in [(16.351,17.154),(18.585,25.033),(26.468,27.649)]:
   x=(a+b)*.5+dx
   m.box(x,-16.122,h+.018,b-a,.028,1.384,'satinWall')
   m.box(x,-16.092,h,b-a,.036,.076,'kick12')
   m.box(x,-16.102,h+1.39,b-a,.016,.022,'edgeWhite')
  # 0454:24/120/216. The doorway is recessed relative to the picture
  # wall. Stop the facing short of both jambs and the room-number flags.
  reveal(m,18.811+dx,24.803+dx,h)
  for k in [20.149,23.411]:artpanel(m,k+dx,-15.646,(1,0),h+1.962,.744,int(k)+j)
 # The shared return between the two outward-opening leaves carries
 # the LOW escape marker. Moving the marker alone left it behind a pot.
 reveal(m,26.987,28.114,h)
 m.box(27.55,-15.61,h+.437,.419,.044,.158,'bronzegrey')
 text(m,'EXIT  →',(27.55,-15.586),(1,0),h+.516,.081,'running12',.004)
 m.box(27.55,-15.631,h+1.597,.594,.036,.207,'agatePaper')
 m.box(27.55,-15.605,h+1.595,.601,.026,.044,'endgrain')
 m.group(f'SC8-C-{floor}F · 12 明敷管线与横灯',WORLD,INTERIOR)
 services(m,h)
 m.group(f'SC8-C-{floor}F · 12 沿墙盆栽',WORLD,INTERIOR)
 for j,x in enumerate([13.003,17.079,18.881,20.966,22.086,26.383,28.497,30.883,35.489,37.72]):
  plant(m,x,E-.477,h,417+j,j%3==1,j%3!=2)
 for j,x in enumerate([19.361,23.955,30.672,31.661,32.577,35.17]):
  plant(m,x,-15.291,h,454+j,j%2==1,True)

def reveal(m,a,b,h):
 # The half-metre return is a fit to the open leaf depth, not a measured
 # plan dimension. It is behind the running strip and clear of the services.
 x=(a+b)*.5;z=-15.648
 m.box(x,-15.912,h,b-a,.528,3.583,'paleWall')
 m.box(x,z-.247,h+.016,b-a+.024,.533,1.386,'satinWall')
 m.box(x,z-.243,h,b-a+.032,.544,.077,'kick12')
 m.box(x,z-.247,h+1.397,b-a+.025,.536,.015,'edgeWhite')

def edit(m):
 prep(m);west(m);south(m)
 for h in [5.485,9.485]:hall(m,h)
 m.stats['teaching_hall']={'exit6_XZ':[10.279,-12.0],'exit_B_lobby_XZ':[12.297,18.9],
  'south_ground_XZ':[25.,13.13],'clear_width':4.926,'upper_gallery_connections_per_floor':3,
  'continuous_classroom_strip_Z':[-16.206,-14.902],
  'paired_jamb_X':[26.987,28.114],'escape_marker_XZ':[27.55,-15.586],
  'recess_basis':'0454 f24/120/216: shared pier, low sign and adjacent plant wall; depth and floor repetition inferred',
  'clues':['0417:229,442','0418:1180,1410','0421:3960,4615','0454:117,225','0456:250,691']}
