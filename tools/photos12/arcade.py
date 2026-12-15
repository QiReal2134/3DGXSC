"""Under-deck street sequence (0421, 0423 and 0424).
Coordinates in the athletics frame. Preserve the established pool stair,
the B1 entrances and the dining-room centreline. This is not a survey:
the offset along the kerb and the depth of the eaves are inferred.
"""
from fittings import *

# 0424: the arch ends short of the louvred return; the walking route
# turns out at the end of the screen, not through it. Move the entire
# masonry/water/plant assembly, independently of the canopy and panels.
BRIDGE_SHIFT=.818
BRIDGE_Z=-12.514+BRIDGE_SHIFT
ENTRY=-19.0

def post(m,x,z,h=.15,top=4.633,w=.492,d=.493):
 m.box(x,z,h,w,d,top-h,'pier12')
 m.box(x,z,h-.004,w+.019,d+.019,.127,'base12')
 for y in (h+.344,h+1.824,h+3.297):
  if y<top-.03:m.box(x,z,y,w+.005,d+.005,.014,'slot12')

def light(m,x,z,h):
 m.cyl(x,z,h-.039,.103,.041,'bronzegrey',14)
 m.cyl(x,z,h-.046,.068,.011,'portLight',14)

def panel(m,P,x,z,r,colour,h=3.886,lit=True):
 # Slightly recessed dark circular coffers. Make a real aperture and rim,
 # rather than drawing the disc on top of a solid coloured plane.
 q=Point(x,z).buffer(r,quad_segs=15)
 m.prism(P.difference(q),h,h+.109,colour)
 m.prism(q.difference(q.buffer(-.032)).intersection(P),h-.018,h+.134,'slate')
 m.prism(q.intersection(P),h+.128,h+.151,'dusk')
 if lit:
  for i in [-1,1]:light(m,x+1.037,z+i*.86,h)

def move_garden(m):
 # The two displays that would land in the door to the yellow flight
 # move to the next bay. Cut by empty gaps in the *source* objects. Keep
 # panels, text, screws, rocks and foliage at their native size.
 s=m.s
 # 0472 f26520 through f30120 shows a continuous walking lane, not a
 # row of fixed benches. Keep the six display footings in the same batch.
 cut(s[1030],lambda p:p[:,0]<11.)
 m.drop(1031)
 ids=[*range(1014,1031),*range(1032,1037),*range(1041,1060),2498,2510,2511,2545,*range(2671,2675)]
 for j in ids:
  b=s[j];v=b.v
  require(len(v) and b.header[0]==0,'Unexpected garden batch '+str(j))
  x=37.849-v[:,0];z=18.257-v[:,2]
  if 1032<=j<=1036 or 1050<=j<=1059 or 2671<=j<=2674:z=z+BRIDGE_SHIFT
  if 1024<=j<=1031 or 1041<=j<=1049 or j in (2498,2510,2511,2545):
   dz=np.select([v[:,2]<26.24,v[:,2]<28.80],[4.448,.654],0.)
   require((np.ptp(dz[b.t],axis=1)<.0001).all(),'split exhibit '+str(j))
   z=z+dz
   # In f27840/29400 the showcases sit ABOVE the freestanding boards.
   # Keep the feet at grade and the single hanging bracket on its soffit.
   if j!=1030:
    mask=((v[:,1]>1.)&(v[:,1]<3.)) if j==1026 else np.ones(len(v),bool)
    v[mask,1]+=.382
  v[:,0]=F[0]+x*cos(.36)+z*sin(.36);v[:,2]=F[1]-x*sin(.36)+z*cos(.36)
  nx=-v[:,3].copy();nz=-v[:,5].copy()
  v[:,3]=nx*cos(.36)+nz*sin(.36);v[:,5]=-nx*sin(.36)+nz*cos(.36)
  v[:,8:]=-1
 m.group('GD8C · 运动场东侧彩檐展廊',F)
 north=-15.671;south=1.543
 # The yellow stair is deliberately left open over its entire width.
 for a,b in [(north,-6.866),(-3.946,south)]:
  m.box(25.941,(a+b)/2,.149,.144,b-a,4.62,'beam12')
  for y in [.334,2.465,3.526]:
   m.box(26.016,(a+b)/2,y,.014,b-a,.013,'jointTrim')
  for z in np.arange(a+.114,b-.02,1.536):
   m.box(26.016,z,.165,.014,.012,3.7,'jointTrim')
 for z in [-15.654,-12.544,-9.434,-6.977,-3.828,1.483]:
  m.box(26.003,z,.149,.324,.149,4.11,'pier12')
  m.box(26.015,z,.159,.34,.159,.134,'base12')
 # Original four bays terminate above the exit. Return into a green and
 # an ochre bay, as seen looking north just after the ascent in 0423.
 edges=(-3.179,-.818,1.543)
 for i,col in enumerate(['archGreen','archAmber']):
  a,b=edges[i:i+2]
  panel(m,rect(25.876,a+.051,28.895,b-.051),27.446,(a+b)/2,.639,col)
  m.box(27.416,b,3.822,3.038,.105,.221,'archSoffit')
 m.box(27.412,(south-3.179)/2,4.04,3.109,south+3.179,.222,'pier12')
 m.box(28.951,(south-3.179)/2,3.824,.119,south+3.179,.452,'pier12')
 # Continuous collar above the recesses, carried by the deck edge.
 m.box(27.312,(south+north)/2,4.254,3.295,south-north,.666,'beam12')
 fascia(m,north,south,28.966,4.286,5.217)
 # Low planting only at the outside shoulder: the narrow bridge connects
 # directly to both landings and is walkable rather than display-only.
 rng=planting(424)
 P=rq(28.647,BRIDGE_Z,.493,3.782,.162)
 m.prism(P,.136,.223,'sedge')
 for z in np.arange(BRIDGE_Z-1.651,BRIDGE_Z+1.681,.285):
  tussock(m,rng,(28.622,z),.202,.235,.227,'wildGrass',9)
 # 0472 f27000/29880: tall white pots with air gaps and a slotted
 # drain, not raised continuous granite planters (see eastwalk.street).
 # Low rockery between the pool's rear edge and the cladding. Vary
 # height and footprint instead of raising the walking plane of the arch.
 for u,v,h,w in [(26.497,-1.272,.339,.29),(26.364,-.966,.741,.342),
                 (26.478,-.758,.546,.245),(26.352,-.502,.348,.259),
                 (28.229,-.978,.432,.239),(28.287,-.595,.327,.298)]:
  base=BRIDGE_Z+v
  for i,(r,k,offset) in enumerate([(1.,.307,0),(.72,.536,.052),(.54,.718,-.031)]):
   m.blob((u+offset,base+.041*i,.205+h*k),(w*.69*r,w*r,h*(.447-.06*i)),'rock12' if i!=1 else 'granite',8,4,.29)
  tussock(m,rng,(u,base+.217),.245,.175,.317,'bush',12)
 m.stats['small_garden']={'white_bridge':wp((27.253,BRIDGE_Z),F),'field_xz':[27.253,BRIDGE_Z],
    'landing_end_z':round(-15.186+BRIDGE_SHIFT,3),'clear_to_jamb_m':round(15.6295-15.186+BRIDGE_SHIFT,3),
    'display_axes_z':[-12.463,-8.547,-2.405,-.057],'passage_z':[-6.858,-3.954],
    'basis':'0423 turn + 0424 bridge at entrance + earlier view 6; linear offset estimated'}

def fascia(m,a,b,x,h,t):
 # Thin panel joints sit just proud of the precast return.
 m.box(x-.077,(a+b)*.5,h,.154,b-a,t-h,'pier12')
 m.box(x-.063,(a+b)*.5,t-.026,.179,b-a,.053,'ledge12')
 for y in np.arange(h+.551,t-.093,.579):
  m.box(x+.003,(a+b)*.5,y,.009,b-a,.013,'jointTrim')
 n=ceil((b-a)/1.667)
 for i in range(1,n):m.box(x+.003,a+(b-a)*i/n,h+.014,.009,.013,t-h-.047,'jointTrim')

def landing(m):
 # Replace ONLY the 1F curtain wall.  The original sloping handrails,
 # treads, tactile strips, landing, rear rail and B1 portal stay intact.
 s=m.s
 for i in range(859,866):cutpoly(s[i],rect(25.412,1.512,26.061,19.956),frame=F)
 for i,n,k,l in [(540,80,32,80),(541,1520,1428,1508),(542,36,24,36),
                 (547,252,0,204),(556,26,14,26)]:
  b=s[i]
  require(len(b.t)==n and b.name.startswith('BA8'),'unrecognised pool landing')
  a=np.arange(n);compact(b,(a<k)|(a>=l))
 for i in (545,546):cut(s[i],lambda p:p[:,0]>25.12,F)
 m.drop(549,2519)
 m.group('BA8 · 游泳馆敞廊与梯井栏杆',F)
 # The two horizontal upper rails are distinct from the descending handrails.
 # Exposed corner returns close the gap to the remaining window jamb.
 m.prism(rect(24.487,1.448,25.58,14.603),-.137,.15,'deck')
 guard(m,[(25.624,1.579),(24.565,1.579),(24.565,14.616)],.15,.283,.769,.162,'pier12','granite',.114,'brushed')
 m.prism(rect(18.492,1.397,20.567,14.604),-.138,.15,'pier12')
 guard(m,[(20.485,14.625),(20.485,1.502),(18.529,1.502)],.15,.283,.769,.164,'pier12','granite',.113,'brushed')
 # Interior louvres stop at the original wall. They do not project into
 # the return from the upper landing or close the circulation below it.
 m.box(19.483,8.01,.143,.158,13.223,4.736,'fibre')
 m.box(19.574,8.01,1.177,.047,13.108,3.629,'slate')
 for z in np.linspace(1.49,14.563,10):m.box(19.638,z,1.134,.099,.063,3.714,'anthracite')
 for y in np.arange(1.217,4.76,.109):m.box(19.663,8.01,y,.089,13.139,.053,'bronzeFin')
 m.box(19.619,8.01,.177,.116,13.222,.137,'granite')
 # End planes are behind the balustrades and stop at the lower ceiling.
 m.box(19.515,1.488,.15,2.039,.124,4.722,'pier12')
 m.box(19.545,14.592,.15,2.111,.126,4.722,'pier12')
 # The profile follows the four existing structural beams visible on B1.
 for i,z in enumerate((2.129,4.214,6.3,8.385,10.663,12.94,15.111,17.282,19.452)):
  x=25.523 if i in (0,3,5,8) else 19.593
  m.box((x+28.822)*.5,z,4.348,28.822-x,.238,.452 if x>25 else .544,'beam12')
 m.box(25.634,10.695,4.201,.392,18.439,.672,'beam12')
 for z in (1.53,8.385,13.076,19.95):post(m,25.642,z,.141,4.474,.532,.499)
 for z in (3.212,7.36,11.785,15.988,18.416):light(m,27.204,z,4.748)
 # A narrow suspended sign set back over the landing rather than a
 # solid shopfront blocking the reveal to the street.
 for z in [15.433,17.73]:m.cyl(25.482,z,3.961,.018,.321,'brushed',8)
 m.box(25.482,16.583,3.569,.102,2.924,.451,'b8Bay')
 m.box(25.538,16.583,3.581,.016,2.91,.021,'satin')
 text(m,'游泳馆   /   B1',(25.543,16.583),(0,-1),3.813,.213,'paperWhite',.012)
 # Tiled apron and recessed drain at the stair. Never bridge the stair void.
 for z in np.arange(2.033,19.71,.973):
  m.box(27.512,z,.1561,3.412,.009,.0009,'jointTrim')
 # Terminate in the pavement, before the lamp base and the kerb return.
 drain(m,(29.313,6.844),(29.313,17.539),.157,.132)
 m.stats['pool_stair']={'lower':wp((22.53,4.093),F),'upper':wp((22.53,14.603),F),
   'landing_datum':.15,'rise':4.10,'clear_front_z':[1.512,19.956],'basis':'0423 original swimming stair and open undercroft'}

def bridge_corner():
 # F-space arc. The last sample is tangent to the straight bridge at
 # world Z=20.752. The first touches the fascia above the pool stairs.
 x=28.834;radius=2.32
 centre=(x+radius,bridge_edge(x+radius)+radius/cos(F[2]))
 return arc(centre,radius,pi,1.5*pi+F[2],32)

def bridge_edge(x):
 return (20.752-F[1]+x*sin(F[2]))/cos(F[2])

def track_return(m,curve):
 # 0421, frames 1777/1995: the mesh is fixed to the coping, not
 # behind an additional upper path. Keep both end posts and every
 # face of the running track. Replace only the seven straight panels.
 from sport import net, strand, stem
 for j,n in [(39,12),(40,12),(44,12),(48,1044),(49,14)]:
  b=m.s[j];v=local(b.v[:,:3],F)[b.t]
  if j<48:
   kill=(v[:,:,0].min(1)>25.8)&(v[:,:,2].min(1)>5.5793)&(v[:,:,2].max(1)<25.5001)
  else:
   x,y,z=v.mean(1).T;kill=(x>25.83)&(z>5.70)&(z<25.38)
  require(kill.sum()==n,'unexpected straight track panel '+str(j))
  compact(b,~kill)
 m.group('04  田径 · B 桥弧檐上的围网与边梁',F)
 x,top=curve[0];end=(26.05,25.5);p=(26.05,5.5794)
 # A staggered return keeps the end of the parapet flush with the
 # original curved far bridge, clear of the carriageway at grade.
 straight=[(x,top+(19.915-top)*i/4) for i in range(5)]
 tail=[(28.342,21.737),(26.615,23.945),end]
 run=straight+tail
 nodes=[p,(x,bridge_edge(x)+.127)]+run
 # The shoulder and solid edge beam close the area up to the new fence.
 # The turquoise wearing course is just above the old field, never above
 # the lane markings. The wall and its joints follow the SAME centreline.
 field=Polygon(nodes)
 require(field.is_valid and field.area>38,'bad track shoulder')
 m.prism(field,4.802,5.354,'beam12')
 # Re-lay the worn strip all the way to the blue lane, removing the
 # dark baked line at the old parapet. Keep lane edges and markings intact.
 wear=Polygon([*nodes,(24.482,25.5),(24.482,5.5794)])
 require(wear.is_valid and wear.covers(field) and m.s[36].material=='turq','bad track apron')
 cutpoly(m.s[36],rect(24.501,5.58,26.041,25.499),(5.485,5.487),F)
 m.prism(wear,5.353,5.488,'turq')
 m.line(nodes,5.423,6.244,.223,'pier12')
 m.line(nodes,6.244,6.294,.255,'ledge12')
 m.line(run,4.268,5.457,.223,'pier12')
 # A flush cladding skirt, outside the structural joint between two slabs.
 def outside(w):
  return list(LineString(run).offset_curve(-w,join_style=2).coords)
 outer=outside(.1135)
 for y in [4.962,5.619]:m.line(outer,y,y+.012,.009,'jointTrim')
 seam=LineString(outer);n=ceil(seam.length/1.57)
 for i in range(n):
  u,v=seam.interpolate(i*seam.length/n).coords[0]
  m.box(u,v,4.27,.012,.012,1.974,'jointTrim')
 for p in nodes[1:-1]:stem(m,p,6.278,10.386,.037)
 for p,q in zip(nodes,nodes[1:]):
  net(m,p,q,6.313,10.386)
  for y,r in [(6.312,.022),(8.350,.019),(10.386,.025)]:strand(m,p,q,y,r)
 m.stats['b_fence']={'field_xz':nodes,'new_panels':len(nodes)-1,'original_panels':7,
  'relaid_apron_m2':round(wear.area,3),'tangent_on_bridge':wp(curve[-1],F),'shift_x_m':round(x-26.05,3),
  'evidence':'0421 1777 and 1995, 0423 863; arc tangent and depth estimated'}
 return nodes

def shelter(m):
 curve=bridge_corner();nodes=track_return(m,curve)
 m.group('BA8 · B 桥下弧形檐口',F)
 a=1.503;b=20.059;x,top=curve[0];start=curve[-1]
 edge=bridge_edge
 q=Polygon([(25.551,a),(x,a),(x,edge(x)-.02),(start[0],edge(start[0])-.034),*curve[::-1],(x,b),(25.551,b)]).buffer(0)
 m.prism(q,4.748,4.88,'beam12')
 m.prism(q,4.872,5.286,'pier12')
 # Turn the actual bridge surface and railing together. No segment links
 # the opposite arc tangent to the far end above the blacktop.
 cheek=Polygon([nodes[1],(x,edge(x)-.042),(start[0],start[1]-.042),*curve[::-1]])
 require(cheek.is_valid and cheek.area>1.,'bad bridge corner')
 m.prism(cheek,5.267,5.408,'pier12')
 m.prism(cheek,5.408,5.484,'frosted')
 m.line(curve,4.588,5.489,.214,'pier12')
 guard(m,curve,5.485,.438,.729,.214,'base12','ledge12',.131,'brushed')
 for y in [4.962,5.619]:
  m.line([(u-.109*cos(a),v-.109*sin(a)) for (u,v),a in zip(curve,np.linspace(pi,1.5*pi+.36,33))],y,y+.012,.009,'jointTrim')
 m.box(27.248,b-.071,4.257,3.129,.143,.567,'beam12')

def portal(m):
 s=m.s
 m.drop(range(866,880))
 m.group('DN8B · 运动场东侧蓝框退台入口',F)
 x=25.54;c=ENTRY;left=-15.846;right=-22.154
 # Ramp is flush with the original terrazzo floor and runs out before
 # the road, no grated threshold across the player path.
 m.prism(rect(25.517,-22.159,28.968,-15.841),.14,lambda u,v:.2362-.0795*(u-25.517)/3.451,'apron')
 m.box(25.236,c,.2362,.602,3.17,.007,'mat')
 for z in np.arange(-20.41,-17.54,.114):m.box(25.237,z,.243,.587,.02,.002,'nickel')
 for z,sg in [(right,-1),(left,1)]:
  m.box(x,z,.151,.283,.243,4.724,'pier12')
  post(m,28.699,z,.152,4.271,.504,.433)
  # Return walls run back to the existing lintel with a deep jamb.
  if sg==1:
   m.box(27.16,z,.139,3.247,.168,.975,'pier12')
   m.box(27.16,z,2.864,3.247,.168,1.395,'pier12')
   for u in (25.591,28.585):m.box(u,z,1.106,.229,.168,1.765,'pier12')
  else:m.box(27.16,z,.139,3.247,.168,4.12,'pier12')
  for y in (.36,1.248,2.779,3.73):
   m.box(27.14,z,y,3.17,.178,.014,'jointTrim')
  for u in [26.506,27.636]:m.box(u,z,.162,.009,.179,3.663,'jointTrim')
 for sg in [-1,1]:
  z0=c+sg*1.428;z1=c+sg*3.068
  frameglass(m,(x,z0),(x,z1),.239,2.823,2,None,'doorBlue','entryGlass',.074)
  # Both door leaves are folded open. Keep clear of the middle 2.5 m.
  p=(x+.015,z0);q=(x+1.225,z0+sg*.637)
  frameglass(m,p,q,.259,2.804,1,None,'doorBlue','entryGlass',.071)
  knob=add(mix(p,q,.877),(-.074,sg*.053))
  m.cyl(*knob,.41,.018,2.18,'brushed',9)
  for h in [.478,2.51]:m.bar(knob,mix(p,q,.877),h,h+.026,.03,'satin')
  m.box(25.536,c+sg*1.392,.208,.274,.231,.038,'satin')
 m.box(x,c,2.761,.153,6.178,.228,'doorBlue')
 frameglass(m,(x,right+.041),(x,left-.041),2.965,3.891,4,None,'doorBlue','entryGlass',.066)
 m.box(x,c,3.89,.234,6.236,.994,'pier12')
 for j in range(5):
  z=c+(j-2)*1.208
  p=[(x+.075,z+.592*cos(t),2.996+.532*sin(t)) for t in np.linspace(0,pi,20)]
  m.tube(p,.019,'doorBlue',7)
 # Shutter along the left side and thin handrail / drip lip.
 # Real louvres with narrow air gaps: the adjacent bay is visible
 # through the grille as in 0424, but the sill prevents a crossing.
 for u in (25.714,26.641,27.572,28.446):
  m.box(u,-15.882,1.101,.027,.053,1.797,'screenMetal')
 for y in np.arange(1.17,2.862,.051):
  m.box(27.092,-15.928,y,2.808,.089,.039,'screenMetal')
 m.box(27.04,-16.005,1.032,2.886,.194,.123,'brushed')
 m.box(27.042,-15.989,2.869,2.888,.17,.198,'base12')
 # Double blue recess like the turn at the start of 0424.
 m.box(27.227,c,4.037,3.503,6.692,.82,'beam12')
 fascia(m,-22.34,-15.67,28.974,4.031,5.216)
 P=rect(25.558,-22.201,28.935,-15.753)
 Q=P
 for z,r in [(-20.697,1.031),(-17.298,1.021)]:
  hole=Point(27.473,z).buffer(r,quad_segs=16)
  Q=Q.difference(hole)
  m.prism(hole.difference(hole.buffer(-.037)),3.865,4.023,'doorBlue')
  m.prism(hole,4.015,4.042,'dusk')
  for u in (26.162,28.63):
   for k in [-1,1]:light(m,u,z+.904*k,3.887)
 m.prism(Q,3.887,4.018,'canopyBlue')
 # Circular foyer light, legible from both the threshold and the inside.
 m.cyl(24.485,c,3.661,.839,.087,'doorBlue',40)
 m.cyl(24.485,c,3.645,.792,.023,'portLight',40)
 for u in [23.977,24.926]:m.cyl(u,c,3.724,.016,1.14,'satin',7)
 # Sign stand seen behind the left leaf. The notices use plain paper
 # geometry, never photographic cutouts or copied names.
 for z in (-17.306,-16.278):
  for dx in (-.302,.302):m.pipe((24.644+dx,z,.235),(24.644,z,1.672),.026,'brushed',8)
 m.box(24.756,-16.794,.422,.07,1.184,1.126,'brushed')
 m.box(24.801,-16.794,.459,.026,1.123,1.05,'paperWhite')
 m.box(24.824,-16.794,1.371,.024,1.101,.109,'honeyPanel')
 for i in range(5):
  for j in range(7):
   m.box(24.819,-17.21+i*.201,.537+j*.118,.012,.161-.018*((i*j)%3),.022,'jointTrim')
 for z in (right+.245,left-.245):
  m.box(26.263,z,.194,.084,.087,.029,'granite')
 rng=planting(2424);P=rq(27.473,-22.936,3.011,1.078,.237)
 m.prism(P,.141,.196,'sedge')
 for i in range(28):tussock(m,rng,(rng.uniform(26.204,28.774),rng.uniform(-23.275,-22.583)),.185,.148,.148,'wildGrass',6)
 m.stats['blue_portal']={'axis':wp((x,c),F),'field_xz':[x,c],'leaf_clear_width':2.76,
  'basis':'0424: recessed blue frames, grille, blue coffers, grass and white bridge; identity at original dining bay inferred'}

def build(m):
 for k,ref,col,solid in [('rock12','archStone','#797571',True),('doorBlue','archFrame','#397b99',True),('canopyBlue','archBlue','#4397b0',True),('entryGlass','day',None,True),('screenMetal','archRail','#8b8c88',False),('bronzeFin','archFrame','#434546',True)]:
  m.mat(k,ref,col,solid)
 move_garden(m);landing(m);shelter(m);portal(m)
