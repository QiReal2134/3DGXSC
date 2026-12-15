"""0472#14880,15360,16080 and 0481#10080–10440.
Two views along and across the same gap. The apparent low roof near the
outer walk is NOT the white-post crossing on the dining side. The visible
service return is modelled as a closed shallow shell, with no assumed use.
"""
from fit13 import *
def side_link(m):
 m.group('13S · 折楼南侧横巷及外路短棚')
 lane=LineString(cr(SIDE_WALK,7)).buffer(1.475,cap_style=2,join_style=1)
 lane=lane.difference(ROAD13).difference(LineString(SPINE).buffer(2.066,cap_style=2,join_style=1))
 m.prism(lane,.067,.181,'tile13')
 for x in [-66.95,-71.207,-76.765]:
  drain(m,(x,-40.21),(x-.572,-40.168),.182,.194)
 # Open both ends: reject an inferred gate. Keep the transverse roof out
 # of the inner street view and outside the window and slab footprints.
 canopy(m,(-78.906,-41.514),(-78.906,-34.411),1.505,3.071,.361,12,1)
 for z in [-40.043,-37.962,-35.881]:
  m.tube([(-78.906+1.505*u,z,3.071+.361*(1-u*u)) for u in np.linspace(-1.,1.,13)],.034,'rod13',7,False)
 # A low planting edge, not a second parallel road through the middle.
 green(m,Polygon([(-61.961,-36.097),(-64.831,-37.817),(-68.041,-37.557),(-68.219,-36.73),
                 (-66.819,-34.318),(-64.417,-35.15)]).buffer(.162).buffer(-.079),.246)
 rng=planting(472128)
 for p,r in [((-63.446,-36.406),.81),((-67.029,-36.845),.632),((-68.024,-36.896),.478),
              ((-75.604,-36.287),.783),((-76.931,-35.618),.622)]:
  ball(m,rng,p,.216,r,1.295*r)
 m.group('13S · 围网台地侧面与低附体',F)
 # The datum is slot 71's surviving return at z = -68.200. Dress this
 # face rather than inserting a second wall across the side lane.
 seam(m,(-26.572,-68.217),(-8.895,-68.217),.822,4.819,2.565)
 m.box(-17.705,-68.289,4.52,17.83,.233,.321,'lining13')
 for x in [-11.948,-12.811,-22.287,-23.121,-23.955]:
  m.box(x,-68.267,1.603,.671,.112,2.295,'night13')
  curtain(m,(x-.299,-68.337),(x+.299,-68.337),1.675,3.827,1,1.627)
 for x in [-10.862,-13.556,-24.996]:
  m.cyl(x,-68.411,.145,.066,4.615,'brushed',10)
  for h in [.314,1.699,3.795]:m.cyl(x,-68.411,h,.076,.052,'nickel',10)
  m.pipe((x,-68.411,4.688),(x,-68.19,4.81),.066,'brushed',9)
 # Slim fascia pipe returns around the actual exposed corner.
 m.pipe((-11.31,-68.445,4.079),(-8.438,-68.445,4.079),.045,'nickel',9)
 m.pipe((-8.438,-68.445,4.079),(-8.438,-49.682,4.079),.045,'nickel',9)
 for z in np.arange(-67.811,-49.3,2.511):
  m.pipe((-8.403,z,4.077),(-8.633,z,4.33),.024,'brushed',7)
 for x in [-10.77,-9.421]:
  m.pipe((x,-68.445,4.079),(x,-68.197,4.323),.024,'brushed',7)
 m.box(-9.791,-68.334,1.019,.763,.266,.664,'plate13')
 m.box(-9.791,-68.481,1.054,.702,.038,.591,'concrete13')
 for x in [-9.964,-9.69]:
  m.pipe((x,-68.341,.188),(x,-68.341,1.079),.027,'nickel',8)
 for j in range(6):
  m.box(-9.813,-68.51,1.192+j*.044,.317,.017,.014,'joint13')
 # Recessed grille and unlabelled glazing as seen end-on. Its back,
 # dimensions and junction with the elevated plinth are calibrated fits.
 x,z=-17.566,-70.025
 m.box(x,z,.126,7.133,3.719,4.286,'lining13')
 m.box(x,z,4.4,7.247,3.86,.194,'concrete13')
 m.box(x,-71.925,1.174,6.683,.116,2.629,'night13')
 curtain(m,(x-3.301,-72.002),(x+3.301,-72.002),1.205,3.765,7,1.792)
 m.box(-13.964,-70.336,1.042,.103,2.568,.603,'coal13')
 for h in np.arange(1.075,1.607,.056):m.box(-13.883,-70.336,h,.074,2.523,.028,'plate13')
 for z0 in (-69.6,-70.988):
  m.cyl(-16.274,z0,4.575,.153,1.766,'brushed',13)
  m.cyl(-16.274,z0,6.337,.237,.12,'plate13',13)
 # A solid gap behind the grilles; no implied passage into the support.
 m.stats['side_alley']={'source':'0472#14880,15360,16080; 0481#10080,10440',
    'frame':'W','model_path':SIDE_WALK,'outer_canopy_axis':[[-78.906,-41.514],[-78.906,-34.411]],
    'observed':'gap, pavers, fenced plinth, side glazing and utilities; separate low roof near outer end',
    'fit_only':'shell depth, alignment of opposite views, continuous pedestrian connection, roof length and post count'}
