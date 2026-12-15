"""0472 100–160s • grey return, accessible approach, glazed walk.
The camera constrains the order and sides. The building envelope, heights
and bays are fits. No name, programme or unobserved rooms are asserted.
"""
from fit13 import *
BLOCK=[(-78.4,-70.),(-70.35,-70.),(-70.35,-57.4),(-67.86,-46.60),(-66.2,-41.74),(-77.15,-41.74)]
def wing(m):
 m.group('13S · 内街折墙与腰梁')
 outline=Polygon(BLOCK)
 m.prism(outline,.066,15.886,'lining13')
 cap=outline.buffer(.152,join_style=2)
 m.prism(cap,15.873,16.061,'soffit13')
 m.prism(cap.difference(outline.buffer(-.048)),16.06,16.37,'lining13')
 for h in (3.736,7.694,11.652,15.61):
  m.prism(outline.buffer(.108,join_style=2).difference(outline.buffer(-.012)),h-.288,h+.593,'ivory13')
 for k,(a,b) in enumerate(zip(BLOCK,BLOCK[1:]+BLOCK[:1])):
  L=dist(a,b);u=unit(sub(b,a));v=mul(ortho(u),-1.)
  def p(d,r=.045):return add(a,add(mul(u,d),mul(v,r)))
  for y in (.87,2.87,5.11,6.91,9.068,10.868,13.026,14.826):
   m.bar(p(0,.005),p(L,.005),y,y+.012,.014,'joint13')
  # Narrow dark reveals sit in front of an opaque backing. Avoid adding
  # an entrance in the side alley just because a window is visible.
  n=max(1,round(L/3.155))
  for j in range(n):
   d=(j+.5)*L/n
   for level in range(4):
    if level==0 and k==2:continue
    if level==0 and k==1 and j>=3:continue
    if level==0 and k==5 and j%2:continue
    h=level*3.958+(1.074 if level else 1.135)
    w=min(L/n*.42,1.268) if level else min(L/n*.295,.865)
    m.bar(p(d-w-.065,.024),p(d+w+.065,.024),h-.037,h+2.008,.053,'dark13')
    curtain(m,p(d-w,.074),p(d+w,.074),h,h+1.995,3 if level else 2,1.428)
    m.bar(p(d-w-.075,.085),p(d+w+.075,.085),h-.092,h,.212,'concrete13')
    if level and (j+k)%4==1:
     for i in range(14):
      h0=h+.053+.135*i
      m.bar(p(d+w*.373,.13),p(d+w,.13),h0,h0+.035,.072,'pewter13')
  if k==1:
   m.bar(p(9.653,.049),p(11.872,.049),.427,3.561,.106,'dark13')
   for j in range(23):
    h=.473+j*.132
    m.bar(p(9.706,.139),p(11.82,.139),h,h+.049,.134,'plate13')
   for d in (9.658,11.87):m.bar(p(d-.047,.137),p(d+.047,.137),.397,3.541,.155,'coal13')
   m.cyl(*p(9.428,.218),.228,.055,3.413,'beam13',9)
  if k!=2:continue
  m.group('13S · 百叶旁的门阶与坡道')
  # The entrance landing, the steps and the ramp share one threshold.
  # This is closed scenery: geometry of the inside is not in the film.
  m.bar(p(0,.69),p(6.34,.69),3.41,3.75,1.57,'lining13')
  m.bar(p(.05,1.422),p(6.34,1.422),3.353,3.428,.15,'coal13')
  curtain(m,p(.496,.075),p(2.156,.075),1.146,3.014,2,1.306)
  for d in (2.611,3.544):
   m.bar(p(d-.458,.079),p(d+.458,.079),.612,3.053,.155,'ivory13')
   m.bar(p(d-.374,.165),p(d+.374,.165),2.604,2.961,.026,'coal13')
   for j in range(4):
    h=2.641+.081*j;m.bar(p(d-.399,.19),p(d+.399,.19),h,h+.032,.055,'nickel')
   m.cyl(*p(d+.276,.204),1.413,.023,.318,'brushed',9)
  for d in (.21,4.236,6.12):m.cyl(*p(d,1.318),.503,.065,2.923,'rod13',10)
  m.bar(p(1.912,.725),p(4.756,.725),.131,.678,1.451,'step13')
  ledge(m,p(4.742,1.425),p(1.925,1.425),.17,.678,3,.29,.323)
  for d in (1.924,4.748):
   hand(m,p(d,2.377),p(d,1.431),.215,.681)
   hand(m,p(d,1.387),p(d,.277),.677,.677)
  m.bar(p(1.535,.842),p(1.879,.842),.131,.934,1.766,'lining13')
  # Side return descends along the wall, separate from front steps.
  def top(x,z):
   s=(x-a[0])*u[0]+(z-a[1])*u[1]
   return .678-.498*max(0.,min(1.,(s-4.736)/6.088))
  m.prism([p(4.741,.277),p(10.831,.277),p(10.831,1.662),p(4.741,1.662)],.13,top,'tile13')
  for r in (.306,1.634):
   hand(m,p(4.791,r),p(10.819,r),.678,.18,.031,4)
   for y in (.274,.538):m.pipe(at(p(4.815,r),y+.678),at(p(10.8,r),y+.18),.021,'brushed',8)
  linebed(m,planting(472119),p(5.608,1.996),p(9.873,1.996),.323,.514)
  m.bar(p(5.131,.133),p(5.846,.133),1.487,2.218,.231,'plate13')
  m.bar(p(5.244,.253),p(5.736,.253),1.648,1.993,.026,'night13')
  for d in (1.085,3.612,5.823):sun(m,*p(d,.756),3.389)
  m.group('13S · 内街折墙与腰梁')
 m.stats['inner_shell']={'source':'0472#12000–15480','frame':'W','fit':BLOCK,'fitted_roof':16.37,
  'visible':'recessed glazing, louvre, light bands, stepped entry, handrails, alley',
  'not_observed':'depth and back facade, interior, use, number of bays, exact heights'}
def pavement(m):
 m.group('13S · 内街路面与雨篦')
 # Single strip all the way round the turn. The foreground pavers use
 # exactly this same polygon, in G, as their exclusion boundary.
 P=ROAD13.difference(Polygon(BLOCK)).difference(wpoly(rect(-20,-68.25,-8.679,-44.39),F))
 m.prism(P,.094,.177,'tar13')
 for k in (-1,1):
  L=LineString(list(LANE13.coords)[32:73]).offset_curve(k*2.094)
  for q in sh.get_parts(L):m.line(list(q.coords),.137,.192,.124,'curb13')
 for x,z in [(-65.12,-64.333),(-63.78,-51.288),(-60.672,-41.722),(-58.423,-36.7)]:
  m.cyl(x,z,.154,.367,.023,'dark13',24)
  m.cyl(x,z,.176,.339,.007,'plate13',24)
  for s in (-.196,0.,.196):m.box(x+s,z,.183,.013,.395,.002,'joint13')
 for a,b in [((-63.11,-65.21),(-63.077,-64.514)),((-62.59,-55.166),(-62.547,-54.371)),
  ((-60.659,-47.313),(-60.463,-46.584))]:drain(m,a,b,.177,.294)
 # Right side: narrow grass verge dwindling at the service entrance.
 green(m,Polygon([(-70.286,-69.852),(-68.742,-69.021),(-68.245,-59.322),(-68.168,-57.483),(-70.346,-57.425)]),.211)
 rng=planting(472135)
 for p in [(-76.691,-71.883),(-79.22,-68.31),(-78.986,-60.991)]:tree(m,rng,p,.159,4.91,.107)
 m.group('13S · 内街弧草岛与短臂路灯')
 beds=[[(-63.24,-68.723),(-61.01,-68.78),(-59.947,-64.156),(-60.055,-51.397),
       (-57.018,-43.291),(-55.638,-39.472),(-57.61,-39.589),(-60.266,-46.047),
       (-62.329,-54.69),(-62.853,-63.344)]]
 for q in beds:green(m,Polygon(q).buffer(.271).buffer(-.206),.242)
 for p,r in [((-61.61,-65.313),.873),((-61.333,-61.27),.883),((-60.978,-54.662),.939),
             ((-60.419,-50.342),.789),((-58.793,-45.192),.87),((-57.572,-41.795),.861)]:ball(m,rng,p,.236,r,r*1.472)
 for p in [(-61.657,-67.17),(-61.232,-58.52),(-59.48,-48.348),(-56.754,-40.886)]:
  tree(m,rng,p,.226,4.065,.088)
 for x,z in [(-63.017,-66.182),(-62.014,-54.358),(-59.68,-44.903),(-56.824,-38.65)]:
  lamp(m,x,z,.179,3.084,pi-.224)
 m.stats['inner_walk']={'source':'0472#11880,13080,13920,14640,15840,16680,17520,19080',
  'frame':'W','fitted_centreline':INNER,'visible':'asphalt, lawn on gym side, shrubs, lights, grates and cross canopy',
  'not_measured':'curvature, planting species, heights and counts'}
def glass_turn(m):
 # #17160 shows rectilinear white posts, a high glass return and an
 # open walking slot. Do not stack two barrel-roof end posts at the T.
 m.mat('post13','archClad','#f3f4f2',True,rough=.56,metal=.02)
 m.mat('palePane13','archGlass','#d6e4e5',True,alpha=.30,metal=.025,rough=.21)
 A,B,C=-7.177,-2.837,-.423
 q,r,t,u=-62.59,-59.628,-57.381,-55.137
 axis=LineString(FILM_TURN)
 nodes=[(x,z) for x in (A,B,C) for z in (q,r)]+[(x,z) for x in (B,C) for z in (t,u)]
 for x,z in nodes:
  assert axis.distance(Point(x,z))>.66
  m.box(x,z,.139,.101,.101,3.613,'post13')
  m.box(x,z,.145,.133,.133,.132,'ivory13')
 # Span the side aisle, glazed eaves and adjoining turn with shared end
 # support and two different bays. A 5 mm separation avoids Z conflict.
 for x1,x2,z1,z2,n in [(A,B,q,r,3),(B,C,q,r,2),(B,C,r,t,2),(B,C,t,u,2)]:
  m.bar((x1,z1),(x1,z2),3.642,3.765,.094,'post13')
  m.bar((x1,z1),(x2,z1),3.627,3.758,.082,'post13')
  if x2==C:m.bar((x2,z1),(x2,z2),3.642,3.765,.094,'post13')
  if z2==u or x1==A:m.bar((x1,z2),(x2,z2),3.627,3.758,.082,'post13')
  for j in range(n):
   a=x1+(x2-x1)*j/n;b=x1+(x2-x1)*(j+1)/n
   if j:m.bar((a,z1),(a,z2),3.697,3.765,.047,'post13')
   for k in (0,1):
    c=z1+k*(z2-z1)*.5;d=c+(z2-z1)*.5
    m.face([(a+.003,c+.003,3.771),(b-.003,c+.003,3.771),(b-.003,d-.003,3.771),(a+.003,d-.003,3.771)],'palePane13')
    for x in (a+.084,b-.084):m.cyl(x,c+.08,3.742,.029,.047,'nickel',8)
  m.bar((x1,(z1+z2)*.5),(x2,(z1+z2)*.5),3.697,3.765,.042,'post13')
 for a,b in [(B,C),(A,B)]:
  m.bar((a,r),(b,r),2.545,2.639,.087,'post13')
  for j in range(2):
   x=a+j*(b-a)/2;X=x+(b-a)/2
   m.face([(x+.012,r-.021,2.633),(X-.012,r-.021,2.633),(X-.012,r-.021,3.634),(x+.012,r-.021,3.634)],'palePane13')
   for y in (2.703,3.561):
    for X1 in (x+.092,X-.092):m.pipe((X1,r-.046,y),(X1,r+.051,y),.026,'brushed',7)
 return nodes
def shelter(m):
 m.group('13S · 高窗坡道与短挑檐',F)
 # Long side ramp along the elevated sports plinth, not across the lane.
 def ht(x,z):return .735-.558*max(0.,min(1.,(z+66.33)/7.83))
 m.prism(rect(-8.604,-67.222,-7.284,-58.48),.121,ht,'tile13')
 m.bar((-7.345,-67.136),(-7.345,-58.523),.133,.216,.147,'step13')
 for x in (-8.239,-7.342):
  hand(m,(x,-66.338),(x,-58.518),.732,.185,.031,6)
  for h in (.276,.511,.788):
   m.pipe((x,-66.333,.734+h),(x,-58.521,.186+h),.021,'brushed',9)
 m.box(-8.53,-66.34,.642,.088,1.91,2.814,'dark13')
 curtain(m,(-8.46,-67.179),(-8.46,-65.491),.726,3.442,2,2.054)
 m.box(-7.926,-66.34,3.619,1.721,2.817,.126,'beam13')
 for z in (-67.48,-65.238):
  m.pipe((-8.427,z,4.189),(-7.163,z,3.674),.027,'brushed',9)
  m.cyl(-8.501,z,.15,.062,4.58,'beam13',10)
 for z in (-58.084,-55.902,-53.188,-50.324):
  green(m,rq(-8.041,z,.846,1.928,.169),.254)
  tussock(m,planting(int(-z*100)),(-7.967,z),.259,.659,.586,'wildGrass',19)
 m.group('13S · 白柱透明连廊',F)
 nodes=glass_turn(m)
 # The lawn runs between the canopy return and the dining forecourt.
 m.group('13S · 连廊后草坪与树列',F)
 lawn=grass_turn()
 camera=LineString(FILM_TURN)
 clear=lawn.distance(camera)
 assert clear>.76,('paving lost at the grass turn',clear)
 green(m,lawn,.258)
 rng=planting(472155)
 for p in [(-1.763,-53.724),(.48,-53.405),(3.131,-52.156),(5.876,-51.578)]:
  ball(m,rng,p,.256,.727,1.156)
 for p,h in [((-.676,-54.012),3.46),((1.974,-52.836),3.12),((5.112,-51.977),2.93)]:tree(m,rng,p,.257,h,.072)
 for a,b in [((-.815,-55.127),(-.09,-55.08)),((2.572,-54.445),(3.182,-54.177))]:
  drain(m,a,b,.19,.284)
 m.stats['film_turn']={'source':'0472#16800,17280,17880,18120,19440,20160,21000',
  'frame':'F','path':FILM_TURN,'min_axis_to_grass_m':round(clear,4),
  'interpretation':'lawn on right; estimated camera corridor, not tracked poses'}
 m.stats['cross_canopy']={'source':'0472#15120–19200','frame':'F','fitted_cross_axis':[[-7.177,-61.109],[-1.630,-61.109]],
  'square_post_centres':nodes,'crossbeam_clearance_m':2.545-.189,
  'visible':'white thin posts with transparent roof; turn along grass; wall-side ramp',
  'uncertain':'span, post spacing, camber, exact ramp rise'}
def edit(m):
 wing(m);pavement(m);shelter(m)
 from side13 import side_link
 side_link(m)
