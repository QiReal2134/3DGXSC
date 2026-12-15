"""0481: outer walk, high windows, west landing and the return to the south.
The west span crosses ONLY the width of the observed path: it does not roof
the lower courtyard. The surveyed well edge comes from the original mesh.
"""
from fit13 import *
from bohui import filter_sprays
def clear13(m):
 s=m.s
 # Whole planted islands, their underside, and both detail densities.
 for i in (250,251,258):cut(s[i],lambda v:v[:,0]<-60)
 m.drop(259)
 # Unit ownership in this pack is 480/576 vertices per tree. Bundles at
 # X<-50 are isolated by a >10 m gap, including branch-card roots.
 roots=s[21].v.reshape(-1,480,10)[:,:,0].mean(1)
 killed=np.flatnonzero(roots<-50)
 assert len(roots)==38 and len(killed)==16
 for i,n in [(21,480),(33,576)]:
  assert np.all(s[i].t[:,0]//n==s[i].t[:,2]//n)
  compact(s[i],~np.isin(s[i].t[:,0]//n,killed))
 for i in [22,23,24,25,27,28,29,30]:
  b=s[i];p=b.v.reshape(-1,9,10)[:,[0,2],:3].mean(1)
  mask=(p[:,0]<-50)
  filter_sprays(s,i,i+2581 if i<26 else i+2580,mask)
 cut(s[26],lambda v:v[:,0]<-50,group=24)
 # Remove the old model's broken inside curb only in the rebuilt west
 # and south strips. The east gate, crossing and northern kerb survive.
 cutpoly(s[3],Polygon([(-89.,-85.49),(-79.,-85.49),(-49.,72.21),
                        (24.7,74.39),(24.7,76.02),(-56.,76.02),(-89.,-18.42)]))
 # The old outside lane is lower than this loop. Its dashed road paint
 # was visible along the shoulder, even through the foot of the west wing.
 paint=s[2728]
 assert paint.material=='schoolPaint'
 before=len(paint.t)
 cutpoly(paint,rect(-90.71,-85.51,24.70,81.06))
 assert before-len(paint.t)==96 and len(paint.t)==174
 m.stats['garden_reconciliation']={'old_north_islands_removed':3,'old_outer_trees_replaced':len(killed),'paired_leaf_lods':True}
def grille(m,xmin,xmax,z,ymin,ymax,step=.116,face=1):
 # Offset shadow apertures on a solid acoustic backing, no texture asset.
 # Staggered short fields prevent huge tessellation and crawling from afar.
 L=xmax-xmin;H=ymax-ymin
 cols=max(1,round(L/step));rows=max(1,round(H/step))
 for i in range(cols):
  x=xmin+(i+.5)*L/cols
  for j in range(rows):
   h=ymin+(j+.5)*H/rows
   r=.0188 if step<.14 else .023
   p=[(x-r,z,h-r*.54),(x+r,z,h-r*.54),(x+r,z,h+r*.54),(x-r,z,h+r*.54)]
   m.face(p if face>0 else p[::-1],'flute13')
def west_link(m):
 s=m.s
 # Cut existing edge protection at both real jambs, with subgrade beam
 # and both adjacent guard lengths intact.
 for i in (559,582,584):
  cutpoly(s[i],rect(-39.86,-7.01,-39.29,-4.6),hs=(-.12,1.35),frame=F)
 m.group('13W · 西通廊与采光井上口',F,INTERIOR)
 m.box(-37.385,-5.842,-.157,4.83,2.562,.307,'tile13')
 m.box(-39.54,-5.842,.093,.476,2.593,.074,'tile13')
 # Metal cladding covers only the right side. The other side has a
 # continuous view across the balustrade, followed by the yellow stairs.
 m.box(-35.12,-4.468,.12,9.07,.18,4.294,'ivory13')
 m.box(-35.12,-4.57,.135,9.07,.032,.099,'bronzegrey')
 m.box(-35.10,-5.828,4.368,9.19,2.971,.103,'soffit13')
 for j in range(9):
  a=-39.625+j*1.0
  m.box(a,-4.564,.218,.013,.016,4.12,'pewter13')
  grille(m,a+.044,a+.956,-4.577,.285,4.275,.103)
 for y in (1.475,2.784):m.box(-35.124,-4.565,y,9.02,.018,.011,'pewter13')
 for x in (-38.967,-34.717,-31.748):
  m.box(x,-4.589,.579,.321,.035,.144,'shade12')
  m.box(x,-4.611,.594,.278,.015,.113,'exit13')
  text(m,'←',(x,-4.626),(-1,0),.649,.081,'paperWhite',.005,fontfile='Dengb.ttf')
 for j in range(11):
  x=-39.36+j*1.285
  m.box(x,-5.868,4.157,.16,2.74,.227,'shade12')
  if j%2:
   m.box(x+.361,-5.828,4.195,.115,2.283,.14,'nickel')
   m.box(x+.361,-5.828,4.172,.084,2.248,.028,'lightbar')
  else:
   for z in (-6.61,-5.066):sun(m,x+.401,z,4.18)
 for x in (-39.49,-34.96,-30.76):
  m.box(x,-7.076,.137,.145,.145,4.24,'lining13')
 # Break the span into stone courses; do not introduce additional steps.
 for x in np.arange(-39.44,-30.79,.67):m.box(x,-5.83,.1504,.006,2.387,.0015,'pewter13')
 for z in (-6.42,-5.806,-5.19):m.box(-35.132,z,.1505,8.74,.006,.0014,'pewter13')
 m.group('13W · 透光孔板与入口外沿',F)
 m.box(-39.557,-5.824,3.938,.236,3.055,.555,'lining13')
 m.box(-39.667,-5.824,3.895,.146,3.12,.059,'joint13')
 for z in [-7.138,-4.482]:m.box(-39.533,z,.114,.209,.167,3.91,'lining13')
 # Frames of the side screen stop before the mouth. Low masonry and
 # vertical bars south of the mouth remain the original overlook.
 for j in range(6):
  z=-21.04+j*2.31
  m.box(-39.469,z,.506,.078,2.302,3.451,'veil13')
  m.box(-39.477,z-1.156,.362,.128,.063,3.61,'lining13')
  for x in np.arange(z-1.07,z+1.1,.119):m.box(-39.532,x,.719,.024,.025,3.186,'joint13')
  for h in np.arange(.797,3.88,.194):m.box(-39.531,z,h,.018,2.196,.024,'pewter13')
 m.box(-39.462,-14.922,3.949,.269,14.287,.202,'lining13')
 m.stats['west_access']={'source':'0481#23640,24240,24600,24840,25200','frame':'F',
  'opening_X':-39.51,'clear_Z':[-7.01,-4.60],'stair_top':[-30.71,-5.828,.15],
  'stair_foot':[-20.968,-5.828,-3.911],'lightwell_preserved':True,'side_door_destination':None}
def condenser(m,z,n=0):
 # Fan face vertical and clear of the road. Visual fittings stay within
 # the curbside service strip, never in the treadable lane.
 x=-35.353
 for d in (-.426,.426):
  m.box(x,z+d,.219,.549,.097,.194,'brushed')
 m.box(x,z,.403,.511,1.202,.987,'lining13')
 m.box(x-.267,z,.444,.035,1.118,.901,'deck')
 for side in (-1,1):
  p=(x-.306,z+side*.268,.903)
  m.pipe(p,(x-.271,p[1],p[2]),.233,'flute13',16)
  m.pipe((x-.325,p[1],p[2]),(x-.303,p[1],p[2]),.055,'bronzegrey',10)
  for r in (.116,.185,.229):
   m.tube([(x-.319,p[1]+r*cos(j*pi/8),p[2]+r*sin(j*pi/8)) for j in range(17)],.007,'satin',5,False)
  for j in range(4):
   a=pi/4*j
   m.pipe((x-.321,p[1]+.226*cos(a),.903+.226*sin(a)),(x-.321,p[1]-.226*cos(a),.903-.226*sin(a)),.006,'nickel',5)
 m.box(x-.282,z+.34,1.212,.013,.255,.044,'safety13')
 m.pipe((x+.236,z,.692),(-34.408,z,.692),.041,'shade12',7)
def western_wall(m):
 m.group('13W · 运动台地西侧高窗与设备带',F)
 # The northern end turns with the actual, nonrectangular upper deck.
 # Long facade runs along the inner edge; never across the outer walk.
 rng=planting(48113)
 # Arc-head glazing at the folded north end, in front of the lower hall.
 for i in range(4):
  z=-53.19+i*2.674;x=-34.604
  m.box(x,z,.153,.354,2.682,4.69,'coal13')
  P=[(-1.099,1.189),(1.099,1.189),(1.099,2.84)]
  P.extend([(1.099*cos(j*pi/20),2.84+1.038*sin(j*pi/20)) for j in range(1,21)])
  m.wallshape(Polygon(P),(-34.798,z),(0,1),-.023,.004,'night13')
  P2=[(p*.909,2.54+(q-2.54)*.915) for p,q in P]
  m.wallshape(Polygon(P2),(-34.838,z),(0,1),-.001,.009,'tint13')
  for a in (-.49,0,.49):
   m.box(-34.862,z+a,1.221,.048,.039,1.521+sqrt(1-a*a)*.991,'dark13')
  m.box(-34.862,z,2.78,.047,2.013,.046,'dark13')
  if i%2==0:
   green(m,rect(-36.54,z-1.54,-34.923,z+1.15),.353);ball(m,rng,(-35.745,z),.352,.714,1.13)
 # Recessed glazing at the change in rhythm. No claim it is an entrance
 # into any specific unfilmed room, so the leaves remain closed.
 m.box(-34.737,-42.413,.153,.384,2.943,4.69,'coal13')
 curtain(m,(-34.971,-43.613),(-34.971,-41.213),.328,3.465,4,2.343)
 for v in (-42.481,-42.345):m.cyl(-35.042,v,1.02,.019,.953,'brushed',8)
 ledge(m,(-34.97,-43.724),(-34.97,-41.093),.173,.345,1,.748)
 for a,b in [(-40.927,-32.516),(-32.516,-22.899)]:
  m.box(-34.622,(a+b)/2,.135,.298,b-a,4.713,'coal13')
  m.box(-34.793,(a+b)/2,.282,.115,b-a,1.832,'concrete13')
  m.box(-34.822,(a+b)/2,3.737,.135,b-a,1.099,'concrete13')
  curtain(m,(-34.872,a+.179),(-34.872,b-.179),2.134,3.717,max(3,round((b-a)/1.081)),1.119)
  # reveal backing inside the high windows and lit sill
  for j in range(4):
   z=a+(b-a)*(j+.5)/4
   m.box(-34.836,z,3.452,.015,1.179,.079,'globe13')
  m.box(-35.07,(a+b)/2,.153,1.025,b-a-.031,.085,'step13')
 for i,z in enumerate([-39.04,-37.134,-35.228,-33.322,-31.416,-29.51,-27.604,-25.698,-23.792]):condenser(m,z,i)
 for z in (-40.61,-31.99,-26.32,-22.74):
  ball(m,rng,(-36.167,z),.198,.612,.987)
 for z in (10.91,15.28,19.67,24.08,28.45,32.11):
  m.box(-34.61,z,.141,.312,.384,4.972,'lining13')
  m.box(-34.625,z,4.446,.56,3.994,.541,'soffit13')
  green(m,rect(-36.87,z-1.81,-34.89,z+1.74),.28);ball(m,rng,(-35.661,z),.28,.88,1.12)
 m.stats['west_platform']={'source':'0481#14160,15600,17280,19080,21480','frame':'F',
  'evidence':'sequence of arches, glazing, high windows, condenser bank and screen',
  'counts_fitted':True,'entrance_destination':None}
def outer_loop(m):
 m.group('13W · 西北与南外环路',WORLD)
 # Continuous new tarmac bridges the former 13 cm hard level break.
 # Clip the street at the surveyed lightwell edge so nothing hangs in it.
 road=LineString(SPINE).buffer(2.066,cap_style=2,join_style=1,quad_segs=8)
 well=wpoly(rect(-39.507,-22.84,-34.561,9.51),F)
 road=road.difference(well)
 # Pave the exposed strip on *both* sides, clipped to the fitted fence
 # and the well. Never bridge the court cut-out or cover the entrance.
 boundary=Polygon(BORDER+[(61.,81.05),(61.,-85.52)])
 shoulder=LineString(SPINE).buffer(4.09,cap_style=2,join_style=1,quad_segs=8)
 shoulder=shoulder.union(Polygon([(-85.47,-84.23),(-77.71,-85.52),(-73.7,-81.52),(-82.,-73.33),(-85.6,-74.04)]))
 shoulder=shoulder.intersection(boundary).difference(well).difference(road)
 assert shoulder.is_valid and shoulder.intersection(well).area<1.e-6
 m.prism(shoulder,.084,.155,'tile13')
 m.prism(road,.019,.168,'tar13')
 # Short sidewalk between the edge of the asphalt and the existing railing.
 p=wpoly(Polygon([(-41.57,-22.84),(-39.514,-22.84),(-39.514,9.51),(-41.57,9.51)]),F)
 m.prism(p,.018,.175,'tile13')
 # North, west and the visible southern return. Do not close a gate outside
 # the two camera walks. This is a scenery boundary, not a property survey.
 m.group('13W · 镂空围栏与球灯',WORLD);fence13(m,BORDER)
 m.group('13W · 沿围栏的灌木与路缘',WORLD)
 rng=planting(481)
 for k,(a,b) in enumerate(zip(BORDER,BORDER[1:])):
  u=unit(sub(b,a));inside=mul(ortho(u),-.76 if k<2 else -.782)
  # BORDER is clockwise in Y-up coordinates: inside to the right.
  A=add(add(a,inside),mul(u,.24));B=add(add(b,inside),mul(u,-.24))
  if k==0:
   for j in range(10):
    p=mix(A,B,j/10+.04);ball(m,rng,p,.153,.498,.702)
  else:linebed(m,rng,A,B,.535,.61 if k>2 else .777)
 for z in (-42.845,-20.213,-8.21,8.1,16.4,28.38):
  p=wp((-42.21-.026*(z+10),z),F)
  lamp(m,*p,.156,3.07,-.36)
 m.group('13W · 南段柱廊边带',WORLD)
 for j in range(9):
  x=-36.84+j*6.36
  # planting is on the campus side of the walking line
  if x<-5 or x>6:
   linebed(m,rng,(x-2.39,75.445),(x+2.31,75.445),.426,.612)
 m.stats['outer_walk']={'frame':'W','fitted_centreline':SPINE,'fitted_boundary':BORDER,
                         'shoulder_m2':round(shoulder.area,3),'old_dashes_removed':48,
                         'source':'0481#4320–10080,11520–23040,26400–35760','not_a_property_line':True}
def edit(m):
 clear13(m);west_link(m);western_wall(m);outer_loop(m)
