"""0472, 0:00–1:05.  West face of the north school wing, not the arena.
The split, risers and opening directions are observed. Coordinates are fits
to the legacy slab, curve and north path, not surveyed dimensions.
"""
from fit13 import *

MAIN=[(-13.50,-50.80),(-14.36,-54.30),(-15.47,-57.30),(-16.39,-59.60),
      (-17.58,-63.50),(-18.22,-66.60),(-18.72,-70.75),(-20.50,-75.10),SPINE[0]]
BRANCH=[MAIN[0],(-13.20,-54.),(-13.60,-56.25),(-14.05,-58.50),
        (-14.08,-61.70),(-14.08,-64.04),(-11.70,-64.04)]

def portal(m,x,z,opened):
 # Local front faces west. Two individually framed leaves, not a sheet of
 # collision glass across the opening. Only the recessed door is open.
 a,b=(x,z-1.05),(x,z+1.05)
 m.bar(a,b,3.32,5.167,.24,'coal13' if opened else 'lining13')
 curtain(m,a,b,2.927,3.32,2,0)
 for p in [a,b]:m.box(*p,.571,.14,.088,2.395,'night13')
 for s in [-1,1]:
  A=(x,z+s*.992)
  B=(x-.986,z+s*.85) if opened else (x,z+s*.008)
  # Use the same low-reflectance glazing as the clerestory. The legacy
  # sports-field reflection can otherwise look like a door onto the track.
  frameglass(m,A,B,.601,2.936,1,0,'night13','glass13',.065)
  m.bar(A,B,1.707,1.846,.052,'bronzegrey')
  for y in [1.707,1.839]:m.bar(A,B,y,y+.008,.054,'oak13')
  v=ortho(unit(sub(B,A)))
  p=mix(A,B,.897)
  for t in [-.08,.08]:
   q=add(p,mul(v,t));m.pipe(at(q,1.492),at(p,1.492),.018,'bronzegrey',7)
   m.pipe(at(q,1.492),at(add(mix(A,B,.757),mul(v,t)),1.492),.02,'bronzegrey',7)
 m.bar(a,b,.564,.587,.24,'bronzegrey')

def returns(m):
 # Keep upper floors and both adjoining facades. Clip by footprint rather
 # than deleting whole triangles shared with the long northern elevation.
 for j in range(1799,1805):cutpoly(m.s[j],rect(-15.17,-69.76,-12.24,-57.16))
 for j in [1463,1477,1479]:cutpoly(m.s[j],rect(-15.09,-66.28,-12.93,-57.16))
 m.group('13N · 北楼首层西凹廊及玻璃门',WORLD)
 for x,a,b,mt in [(-12.93,-62.99,-57.15,'coal13'),(-12.93,-66.28,-65.09,'coal13'),
                   (-14.88,-67.21,-66.19,'lining13'),(-14.88,-69.84,-69.31,'lining13')]:
  m.bar((x,a),(x,b),.143,5.167,.24,mt)
  if mt=='coal13':seam(m,(x-.123,a),(x-.123,b),.89,5.146,1.525)
 m.bar((-13.05,-57.18),(-12.19,-57.18),.15,5.167,.206,'coal13')
 m.bar((-15.,-66.28),(-12.81,-66.28),.132,5.167,.21,'lining13')
 m.bar((-14.99,-69.78),(-14.40,-69.78),.55,5.167,.205,'lining13')
 portal(m,-12.93,-64.04,True)
 portal(m,-14.88,-68.26,False)
 # Parallel to the cladding, the inset walk rises twice at its mouth.
 # The final riser and the back curb are separate; there is no shortcut
 # through the hedge straight ahead into the north street.
 m.prism(rect(-15.02,-62.54,-12.93,-57.47),.134,.437,'concrete13')
 m.prism(rect(-14.89,-57.47,-13.45,-57.088),.131,.302,'step13')
 m.prism(rect(-15.02,-65.36,-12.93,-62.54),.132,.58,'step13')
 for z in [-57.127,-57.512,-62.592]:
  H=.302 if z> -57.47 else .437 if z> -62 else .58
  m.box(-14.164,z,H,1.373,.026,.003,'noslip')
 for z in [-58.72,-59.98,-61.24]:m.box(-14.036,z,.437,1.936,.014,.002,'joint13')
 m.box(-13.974,-65.43,.139,2.092,.14,.622,'curb13')
 m.box(-13.974,-65.43,.761,2.103,.154,.036,'deck')
 m.prism(rect(-15.042,-66.231,-13.034,-65.483),.146,.703,'core13')
 m.sheet(rect(-15.05,-66.226,-13.04,-65.484),.706,'juniper')
 m.box(-13.531,-64.04,.580,1.01,1.497,.007,'mat')
 # End return of the suspended wall, inset soffit and edge post.
 m.box(-14.742,-59.657,.402,.46,.48,4.828,'lining13')
 m.box(-14.877,-62.909,4.358,.246,6.742,.849,'lining13')
 m.box(-13.942,-62.88,4.981,1.899,6.802,.198,'beam13')
 for z in [-60.855,-63.981]:sun(m,-13.974,z,4.918)
 m.group('13N · 北端独立短檐与三级踏步')
 ledge(m,(-14.993,-69.676),(-14.993,-66.844),.171,.58,3,1.036,.35)
 m.box(-15.621,-68.26,3.401,1.503,2.926,.093,'lining13')
 m.box(-16.367,-68.26,3.388,.031,2.93,.115,'plate13')
 for z in [-69.713,-66.804]:
  m.box(-15.542,z,.156,1.119,.119,.633,'curb13')
  m.box(-15.542,z,.788,1.154,.139,.037,'deck')
 # Lower surface of the school wing's original diagonal glazing.
 m.group('13N · 转角落水管和雨篦')
 drain(m,(-13.368,-57.11),(-13.368,-56.535),.174,.387)
 m.tube([(-13.19,-57.225,5.16),(-13.19,-57.225,.63),(-13.19,-57.114,.383),
         (-12.288,-56.091,.383),(-12.671,-55.659,.383),(-12.671,-55.659,.139)],.079,'core13',10)
 for h in [.619,2.398,4.112]:m.cyl(-13.19,-57.225,h,.088,.045,'nickel',12)

def walks(m):
 m.group('13N · 分流平路和绿篱')
 rng=planting(471063)
 # Clip the broad apron against the two footprints. The original floor is
 # continuous under the topping; the geometry on the west belongs to G.
 path=LineString(MAIN).buffer(.806,cap_style=2,join_style=1)
 fan=Polygon([(-13.35,-57.523),(-13.027,-55.822),(-12.281,-52.07),(-13.177,-50.68),
              (-14.316,-51.19),(-15.38,-56.196),(-15.92,-57.632)])
 apron=Polygon([(-19.062,-64.03),(-20.015,-66.404),(-22.259,-69.53),(-21.286,-72.032),
                (-16.96,-71.524),(-15.016,-69.94),(-15.016,-66.407),(-16.646,-65.417)])
 m.prism(unary_union([path,fan,apron]),.094,.171,'tile13')
 hedge=LineString([(-14.526,-56.586),(-15.36,-59.414),(-15.704,-62.88),(-15.967,-64.717),
                   (-16.576,-66.144)])
 bed=hedge.buffer(.373,quad_segs=7)
 green(m,bed,.254)
 m.prism(hedge.buffer(.256,quad_segs=6),.19,.716,'core13')
 for i in range(22):
  p=hedge.interpolate(i/21,normalized=True).coords[0]
  ball(m,rng,p,.238,.439 if i<9 else .493,.721+.12*rng.random())
 # The north end of the strip flares into a low bed just short of door 2.
 green(m,Polygon([(-15.75,-62.6),(-16.575,-65.94),(-16.174,-66.667),(-15.,-66.684),
                  (-15.,-63.602)]),.236)
 for j in range(8):
  ball(m,rng,(-15.35-.083*j,-63.671-j*.393),.238,.489,.724)
 # A small bent light is at the right of the first step in the forward
 # view. Its base is outside both walk clearances (#1080, #2400).
 p=(-12.84,-55.885)
 m.tube([at(p,.153),at(p,2.394),(-12.68,-55.885,2.627),(-13.183,-55.885,2.861)],
         .035,'nickel',8)
 m.pipe((-12.724,-55.885,2.617),(-13.184,-55.885,2.831),.024,'portLight',7)
 grass=Polygon([(-13.003,-57.354),(-12.349,-55.479),(-10.969,-53.691),
                (-9.387,-53.295),(-12.87,-57.287)])
 green(m,grass,.298)
 for j in range(5):
  ball(m,rng,(-12.12+.45*j,-55.12+.368*j),.301,.399,.522)

def edit(m):
 returns(m);walks(m)
 m.stats['north_niche']={'frame':'W','source':'0472#720,1080,1680,2400,3240,3600,4200,5040,5760,6120',
  'main_to_spine':MAIN,'branch_to_open_door':BRANCH,'branch_risers':[.302,.437,.58],
  'west_facing_door_centres':[[-12.93,-64.04],[-14.88,-68.26]],
  'observed':'low route west of hedge; two steps and one riser east; open glass leaves and end curb; separate canopied three-step door',
  'fitted':'coordinates, grade, extent, leaf angle and unseen interior connection; no change to upper floors or sports hall'}
