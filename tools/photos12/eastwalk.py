"""0472 return, in reverse order to 0421/23/24.

Position constraints are the existing glass threshold, bridge turn, aisle and
stair mouths. Frame IDs locate visibility/order, not surveyed dimensions.
The inserts do not create a classroom, destination, or fictitious room number.
"""
from fittings import *
from schoolhall import plant,artpanel

STRIP=(23.538,13.595,24.602,23.828)
# Front and back faces of the wall to the right when walking in (+world Z).
R=STRIP[0];L=26.488;Y=.25
# The entrance board looks back at the approach; the remaining boards face
# the centre of the road. Local X,Z are in the athletics frame, not world.
BOARDS=[(28.033,-16.987,1.972,'notice'),(28.983,-13.417,1.932,'blue'),
        (29.001,-10.713,1.528,'notice'),(26.597,-8.547,1.936,'cards'),
        (26.597,-2.405,1.936,'cards'),(26.597,-.057,1.936,'cards')]
POTS=[(27.462,-17.589),(29.012,-8.761),(29.086,-7.171),
      (29.094,-3.607),(29.188,-2.016),(29.282,.479)]

def display(m,x,z,w,kind,seed):
 # Folding tube frame: bottom of the print tilts out towards the viewer.
 # Small rectangles and graphic swatches represent page cadence only.
 u=(-1.,0.) if seed==0 else (0.,-1.);v=ortho(u)
 h=.156;A=w*.5;H=1.388 if kind!='cards' else 1.291
 def P(a,b,d=0):return at(add((x,z),add(mul(u,a),mul(v,d))),h+b)
 def Fp(a,b,d=0):return P(a,b,.208-b*.157+d)
 def rail(p,q,r=.013,ma='edgeWhite'):m.pipe(p,q,r,ma,7)
 def panel(a,b,c,d,depth,ma):
  m.face([Fp(a,d,depth),Fp(c,d,depth),Fp(c,b,depth),Fp(a,b,depth)],ma)
 # This solid sloping panel, rather than a full-depth invisible box,
 # defines collision. Feet terminate on the retained pavement.
 front=[Fp(-A,.176),Fp(-A,H),Fp(A,H),Fp(A,.176)]
 rear=[Fp(-A,.176,-.031),Fp(-A,H,-.031),Fp(A,H,-.031),Fp(A,.176,-.031)]
 m.loft(rear,front,'whiteSteel')
 rail(P(-A-.023,H+.074,-.031),P(A+.023,H+.074,-.031),.016)
 for a in [-A+.015,0.,A-.015]:
  foot=Fp(a,.026);back=P(a,.026,-.19);hinge=P(a,H+.074,-.031)
  for b in (foot,back):
   rail(b,hinge,.014)
   m.cyl(b[0],b[1],h,.025,.036,'nylon12',7,.023)
  rail(foot,back,.012,'cast12')
  rail(P(a-.026,H+.074,-.031),P(a+.026,H+.074,-.031),.022,'peg')
 rail(Fp(-A,.03),Fp(A,.03))
 panel(-A+.022,.199,A-.022,H-.024,.002,'week12' if kind=='blue' else 'agatePaper')
 panel(-A+.033,H-.194,A-.033,H-.035,.005,'duckblue' if kind=='notice' else 'blueWax')
 panel(-A+.034,.211,A-.034,.238,.005,'gold12' if kind=='notice' else 'blueWax')
 palette=['jade12','orange12','gold12','duckblue','blueWax']
 if kind=='cards':
  cols=10;rows=5
  for j in range(cols):
   for i in range(rows):
    step=(w-.119)/cols;t=(H-.496)/rows
    a=-A+.059+j*step;b=.257+i*t
    panel(a,b,a+step-.014,b+t-.011,.005,'ash12')
    panel(a+.004,b+.004,a+step-.018,b+t-.015,.007,'bookpaper')
    wc=.025+.013*((j+i+seed)%3)
    panel(a+.025,b+.051,a+.025+wc,b+.104,.009,palette[(i*7+j*3+seed)%5])
    panel(a+.095,b+.071,a+step-.032,b+.076,.009,'sill12')
  return
 for j in range(3):
  step=(w-.096)/3;a=-A+.051+j*step
  for k in range(2):
   b=.274+k*.447
   panel(a,b,a+step-.024,b+.404,.006,'bookpaper')
   panel(a+.023,b+.325,a+step-.067,b+.362,.009,palette[(seed+k+j)%5])
   for i in range(4):
    panel(a+.036,b+.068+i*.059,a+step*(.61+.071*((i+j)%4)),b+.081+i*.059,.009,'ash12')

def ceramic(m,x,z,seed):
 # White tapered, faceted planters with a separate tray, as in f27000.
 h=.156;rng=planting(4720+seed)
 m.cyl(x,z,h,.184,.018,'plantPot',16,.194)
 m.cyl(x,z,h+.018,.138,.528,'plantPot',10,.187,False)
 m.cyl(x,z,h+.543,.187,.019,'plantPot',10,.19,False)
 m.cyl(x,z,h+.563,.166,.004,'loam',12)
 base=(x,z,h+.558);crown=(x+.027,z-.028,h+.84)
 m.pipe(base,crown,.027,'bark',7,.018)
 for j in range(4):
  q=at(add((x,z),rad(j*1.573+seed,.128)),h+.927+.092*sin(j*3.03+seed))
  m.pipe(crown,q,.014,'bark',6,.007)
  shrub(m,rng,q[:2],q[2]-.176,.263,.368,'leafMid12' if j%2 else 'leafDark12',6,branch=q)

def street(m):
 m.group('GD8C · 13 校道展板、白盆与排水缝',F)
 for i,item in enumerate(BOARDS):display(m,*item,i)
 for i,p in enumerate(POTS):ceramic(m,*p,i)
 # The bridge exit, the entire yellow stair and the pool return remain
 # open. This inlay has no collision, nor does it raise the walking datum.
 m.mat('streetInlay','archPaving','#828484',False)
 m.mat('stoneInlay','archPaving','#bdb7aa',False)
 m.sheet(rect(28.027,-9.46,29.247,6.77),.159,'streetInlay')
 for a,b in [(-9.46,-6.867),(-3.945,1.49),(1.51,6.77)]:
  m.sheet(rect(26.028,a,28.027,b),.159,'stoneInlay')
  for z in np.arange(a+.33,b,.857):m.sheet(rect(26.031,z,29.247,z+.005),.16,'ash12')
 for z in np.arange(-9.449,6.65,.242):
  m.sheet(rect(28.872,z,28.895,z+.094),.161,'kick12')
 # A dark perforated backing is visible between the mounted boards.
 # The intake beside the yellow steps is never covered.
 for a,b in [(-9.342,-7.012),(-3.731,1.328)]:
  m.box(26.094,(a+b)/2,.161,.165,b-a,1.039,'pier12')
  m.box(26.148,(a+b)/2,1.198,.246,b-a,.158,'jointTrim')
  m.box(26.104,(a+b)/2,1.354,.159,b-a,1.39,'ash12')
  for z in np.arange(a+.043,b-.02,.072):
   for y in np.arange(1.394,2.726,.079):
    # Only the uncovered margins need perforations.
    if y<2.583 and any(abs(z-q)<1.026 for q in (-8.547,-2.405,-.057)):continue
    m.face([(26.185,z+.015,y),(26.185,z,y-.016),(26.185,z-.015,y),(26.185,z,y+.016)],'peg')
 m.stats['east_exhibits']={'frame':'F','display_centres_xz':[list(t[:2]) for t in BOARDS],
  'pots_xz':[list(t) for t in POTS],'fixed_benches_retired':3,'mounted_showcase_lift':.382,
  'basis':'0472 f25320,25800,26520,27000,27840,29400,29880,30120. Order and orientation observed; spacing and print graphics inferred.'}

def door(m,z):
 # Closed leaf with a small reveal. No claim about the unfilmed room beyond.
 for side in [-1,1]:
  m.box(R-.085,z+side*.516,Y,.179,.055,2.254,'whiteSteel')
 m.box(R-.085,z,Y+2.199,.179,.988,.055,'whiteSteel')
 m.box(R-.108,z,Y+.006,.053,.977,2.187,'porcelain')
 m.box(R-.08,z-.355,Y+.871,.022,.058,.206,'cast12')
 m.pipe((R-.073,z-.355,Y+.98),(R+.018,z-.355,Y+.98),.016,'cast12',8)
 m.pipe((R+.018,z-.355,Y+.98),(R+.018,z-.219,Y+.98),.018,'cast12',8)

def passage(m):
 # 0472 f33240,33360,33480. The cross-passage just inside the right
 # jamb is OPEN. The corridor continues back to the 0421 stair landing.
 # Retire only the old two-sided hall board in the new low-ceiling run.
 # The upper corridor and the sign at the far cross-passage are separate.
 for j in range(1731,1736):
  cut(m.s[j],lambda p:(abs(p[:,0]-24.82)<2.02)&(abs(p[:,2]-16.49)<.2)&(p[:,1]<5.3))
 m.drop(2455,2516)
 m.group('SC8-S-1F · 13 南门内廊与侧向通口',WORLD,INTERIOR)
 # Keep the original 3.583 m courtyard header and letter tops fully
 # below the ceiling AND the nearest light, in the reverse sight line.
 end=STRIP[3];lintel=3.671
 def wall(x0,x1,a,b):
  m.box((x0+x1)/2,(a+b)/2,Y,x1-x0,b-a,lintel-Y,'paleWall')
  m.box((x0+x1)/2,(a+b)/2,Y+.003,x1-x0+.023,b-a+.017,.079,'kick12')
 wall(L,L+.172,13.201,19.189)
 wall(L+.172,27.771,16.369,16.518)
 wall(22.053,R-.19,15.722,15.894)
 for a,b in [(15.722,16.052),(17.14,18.743),(19.831,end)]:
  wall(R-.19,R,a,b)
 for z in (16.596,19.287):
  door(m,z)
  m.box(R-.095,z,Y+2.254,.19,1.088,lintel-Y-2.254,'paleWall')
 # Each side has a through-route at the far end. The viewing corridor
 # does not annex the stair slab or seal the existing side passage.
 m.box((L+R)/2,(end+13.244)/2,lintel,L-R+.345,end-13.244,.133,'paleWall')
 for i,z in enumerate([14.221,15.986,17.751,19.516,21.281,23.046]):
  m.box(25.013,z,lintel-.055,1.316,.123,.061,'service12')
  m.box(25.013,z,lintel-.068,1.279,.096,.017,'light12')
 for i,z in enumerate([14.321,15.367,16.413,17.459,18.505]):
  artpanel(m,L-.002,z,(0,1),Y+1.988,.647,i+4)
 m.box(L-.052,13.783,Y+1.736,.114,.13,.141,'ext12')
 m.box(L-.113,13.783,Y+1.783,.009,.073,.051,'plastic12')
 m.box(R-.315,15.707,Y+1.436,.414,.042,.157,'agate12')
 for x in [24.801,25.218]:m.cyl(x,22.563,3.069,.01,lintel-3.069+.008,'cast12',7)
 m.box(25.009,22.563,2.948,.47,.046,.173,'ink')
 text(m,'出口',(25.009,22.537),(-1,0),3.035,.092,'running12',.006)
 plant(m,26.996,22.774,Y,472,True,True)
 # f32640/33000: one opaque bay and its downpipe on the approach side.
 # Terminate the replacement at the original window mullion and door jamb.
 m.group('SC8-S-1F · 13 入口实墙与转角落水管',WORLD)
 x0=19.443;x1=R;z0=12.824;z1=13.379
 for j in (1861,1862,1865,1866,1870):
  cutpoly(m.s[j],rect(x0,12.82,23.524,13.38))
 m.box((x0+x1)/2,(z0+z1)/2,Y,x1-x0,z1-z0,5.17-Y,'paleWall')
 m.box((x0+x1)/2,(z0+z1)/2,Y,x1-x0+.015,z1-z0+.025,.09,'kick12')
 artpanel(m,21.659,z0-.002,(-1,0),Y+1.902,1.172,6)
 m.cyl(22.898,12.746,Y,.063,4.818,'edgeWhite',12)
 for y in [.479,1.983,3.493,4.637]:
  m.cyl(22.898,12.746,y,.072,.037,'service12',12)
  m.box(22.898,12.812,y,.053,.114,.031,'service12')
 m.stats['south_entry_corridor']={'frame':'world','glass_xz':[25.,13.13],
  'floor_strip_x0z0x1z1':list(STRIP),'closed_leaves_z':[16.596,19.287],
  'opaque_approach_bay_x0z0x1z1':[x0,z0,x1,z1],'downpipe_xz':[22.898,12.746],
  'soffit_height':lintel,'clear_below_fittings':round(lintel-.068-Y,3),
  'near_right_open_z':[13.375,15.722],'left_return_open_z':[19.189,21.24],
  'basis':'0472 f32640,33000,33240,33360,33480 and 0421 f7016. Side, turn, strip and two shut leaves observed; lengths, jamb depths and lamp pitch estimated.'}

def clear_old_contacts(b):
 # Legacy base slab: dark baked contact at the three retired tree roots
 # and two sign feet. Clip just these five footprints in the original
 # floor triangles; the replacement corners keep grade, normal, facing
 # and tile UV. Sample the same light chart a little further along the
 # paving row instead of the old contact. Never brighten the whole slab.
 require(b.material=='stone','expected original site paving')
 boxes=[]
 for x,z,r in [(31.931,-41.589,.723),(37.586,-37.111,.723),(38.835,-28.323,.723),
               (37.263,-32.870,.362),(40.080,-31.810,.362)]:
  u,v=wp((x,z),F)
  boxes.append(rect(u-r,v-r,u+r,v+r))
 footprint=unary_union(boxes);patches=[];area=0
 for tri in b.v[b.t].astype(float):
  if not np.allclose(tri[:,1],.15,atol=.0001):continue
  q=tri[:,::2][:,:2];poly=Polygon(q)
  if poly.area<1e-7 or not footprint.intersects(poly):continue
  xf=np.linalg.inv(np.c_[q,np.ones(3)])@tri
  shape=poly.intersection(footprint);area+=shape.area
  for xy,t,_ in triang(shape):
   k=np.c_[xy,np.ones(len(xy))]@xf
   k[:,8:]+=1.535*xf[0,8:]
   if not poly.exterior.is_ccw:t=t[:,::-1]
   patches.extend(k[t])
 require(abs(area-footprint.area)<1e-4,'non-flat plaza contacts')
 cutpoly(b,footprint,(.149,.151))
 v=np.array(patches,'<f4').reshape(-1,10);j=len(b.v)
 b.v=np.vstack((b.v,v));b.t=np.vstack((b.t,j+np.arange(len(v),dtype='<u4').reshape(-1,3)))

def plaza(m):
 # The two AT8 islands are all that remain of this component after
 # atrium.clean and sport.sidegarden. Guard the bounds before retiring
 # their old sign, kerbs, stems, cards, sprig LODs and flower detail.
 from sport import kerb_lamp
 ids=[*range(493,508),2552,*range(2655,2663),*range(2695,2699)]
 for j in ids:
  v=local(m.s[j].v[:,:3],F)
  require(len(v) and v[:,0].min()>27 and v[:,0].max()<41 and
          v[:,2].min()>-42 and v[:,2].max()<-20,('AT8 bounds',j))
 require(len(m.s[496].v)==4*456,'unexpected AT8 trees')
 clear_old_contacts(m.s[6])
 m.drop(ids)
 m.group('GD8C · 13 桥前弧绿化与校道视轴',F)
 rng=planting(47223280)
 # #23280 and #23760: a pair of inward-facing kinked lights, low
 # rounded planting on the right and a screen near the drum on the left.
 right=[(27.75,-40.49),(29.57,-42.04),(31.03,-41.98),(31.28,-40.42),
        (30.66,-38.21),(29.98,-36.38),(28.06,-35.88),(27.19,-37.89)]
 blue=[(38.33,-44.64),(40.21,-44.89),(41.27,-43.36),(41.11,-40.69),
       (39.71,-39.82),(37.57,-40.28),(37.41,-42.15)]
 # #24720 and #25320: the side of the low planting tongue closest to
 # the road follows a straight line, and stops before the guard return.
 verge=[(33.69,-25.20),(34.38,-25.67),(35.26,-24.72),(35.26,-21.65),
        (34.99,-20.98),(33.79,-20.87),(33.55,-21.28),(33.52,-24.64)]
 for k,points in enumerate((right,blue,verge)):
  bed=Polygon(loop(points,7))
  require(bed.is_valid,'curved east verge')
  # The old drum apron is at .227, above the .150 plaza. Its planting
  # border must emerge from that apron as well as the adjacent pavement.
  lift=.068 if k==1 else 0.
  m.prism(bed,.142,.202+lift,'granite')
  m.prism(bed.buffer(-.059),.201+lift,.219+lift,'sedge' if k==2 else 'loam')
  line=bed.buffer(-.238).exterior
  for i in range(round(line.length/.29)):
   p=line.interpolate(i*.29).coords[0]
   tussock(m,rng,p,.213+lift,.272,.203 if k==2 else .322,'leafMid12',12)
  for i in range(16 if k!=2 else 7):
   p=line.interpolate((i+.34)/ (16 if k!=2 else 7),normalized=True).coords[0]
   size=(.775+.467*rng.random()) if k!=2 else .372
   shrub(m,rng,p,.212+lift,.55 if k!=2 else .337,size,('leafDark12','leafMid12')[i%2],16)
 for x,z,h in [(28.37,-39.76,1.62),(29.38,-37.94,1.28),(30.36,-40.42,.86),
               (39.66,-42.08,1.98),(40.04,-41.04,1.63),(38.75,-41.85,1.77)]:
  shrub(m,rng,(x,z),.281 if x>37 else .213,.815,h,'bush',31)
 for p,h in [((38.46,-43.21),1.73),((34.45,-24.48),1.36),((34.54,-22.21),1.29)]:
  tree(m,rng,p,.283 if p[0]>37 else .215,h,.032,False)
 lights=[(31.012,-39.636,.215,.226),(37.851,-41.348,.283,pi+.226)]
 for p in lights:kerb_lamp(m,*p)
 m.stats['east_plaza']={'frame':'F','retired_high_trees':7,'retired_direction_signs':1,
  'outline_controls':[right,blue,verge],'lamp_xz':[p[:2] for p in lights],
  'basis':'0472 f23280,23760,24240,24720,24960,25320. Facing lights, curved shrub edge, open turn and low planting seen; footprints, stem counts and heights fitted, not surveyed.'}

def edit(m):
 plaza(m);street(m);passage(m)
