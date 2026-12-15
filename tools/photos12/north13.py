"""0472: the north street, stair cheek and glazed returns.
W coordinates here are fits to the existing ring, NOT survey control points.
"""
from fit13 import *
def north_stair(m):
 m.group('13N · 北侧蓝梯与环道开口')
 # The upper deck stays in its original frame. Cut only the rail that
 # overlaps the clear stair width; the ring and its floor are untouched.
 strip=Polygon([nw(32,-1.954),nw(36.2,-1.954),nw(36.2,1.954),nw(32,1.954)])
 for i in (85,86,89,91,93):cutpoly(m.s[i],strip)
 # Width, rise and step count are constrained by a fixed existing deck.
 # Model the visible underside as two slopes, with air below the landing.
 for j in range(33):
  h=nw_y(j+1);a=nw(j,-1.962);b=nw(j,1.962);c=nw(j+1,1.962);d=nw(j+1,-1.962)
  m.prism([a,b,c,d],nw_y(j)-.106,h,'step13')
  m.bar(nw(j+.076,-1.924),nw(j+.076,1.924),h+.0005,h+.0035,.037,'noslip')
  m.bar(nw(j+.206,-1.935),nw(j+.206,1.935),h+.0005,h+.0035,.014,'pewter13')
  if j!=16:m.bar(a,b,h-.048,h-.016,.013,'bronzegrey')
 for a,b in [(0,16),(16,17),(17,33),(33,35.19)]:
  h=nw_y(a);k=nw_y(b) if b<=33 else h
  def span(l,r,H,K,dh,mt):
   p,q=nw(a,l),nw(b,l);u=unit(sub(q,p))
   m.wallshape([(0,H),(dist(p,q),K),(dist(p,q),K+dh),(0,H+dh)],p,u,-(r-l),0,mt)
  if a<33:span(-1.973,1.973,h-.324,k-.324,.292,'beam13')
  else:
   m.prism([nw(a,-1.957),nw(b,-1.957),nw(b,1.957),nw(a,1.957)],h-.411,h,'step13')
  for side in [-2.015,2.015]:
   span(side-.106,side+.106,h-.386,k-.386,1.602,'sky13')
   span(side-.117,side+.117,h+1.216,k+1.216,.064,'ivory13')
   span(side-.111,side+.111,h+.855,k+.855,.028,'rod13')
   if a<33:
    p=nw(a,side*.912);q=nw(b,side*.912)
    m.pipe(at(p,h+.893),at(q,k+.893),.028,'brushed',9)
    for j in range(a,b,4):
     l=min(j+.3,b);H=nw_y(l)+.893
     m.pipe(at(nw(l,side*.912),H),at(nw(l,side*.982),H-.127),.017,'satin',7)
  if a<33:
   m.pipe(at(nw(a),h+1.012),at(nw(b),k+1.012),.037,'brushed',12)
   m.pipe(at(nw(a),h+.546),at(nw(b),k+.546),.022,'satin',9)
 for j in [0,3,6,9,12,15,16,17,20,23,26,29,32,33]:
  h=nw_y(j);m.cyl(*nw(j),h-.046,.031,1.057,'brushed',10)
  m.cyl(*nw(j),h-.006,.069,.034,'nickel',10)
 for v in (-1.623,1.623):cpost(m,nw(16.44,v),.142,nw_y(16)-.295,.203,'sky13')
 for v in (-1.774,1.774):cpost(m,nw(32.04,v),.142,nw_y(32)-.241,.207,'concrete13')
 # Small return noses on the two sides at ground level. Keep entry free.
 for v in (-2.015,2.015):
  a=nw(-.64,v);b=nw(.012,v)
  m.bar(a,b,.123,1.384,.212,'sky13');m.bar(a,b,1.384,1.452,.234,'ivory13')
  m.bar(a,b,1.025,1.053,.222,'rod13')
 m.group('13N · 梯下灌木与转角挡边')
 rng=planting(913)
 bed=Polygon([nw(.95,-2.62),nw(6,-3.328),nw(24,-3.385),nw(29,-2.517),nw(29,2.745),nw(4.,2.368)]).buffer(.11)
 green(m,bed,.231)
 for j,side in [(4,-2.49),(8,-2.548),(12,-2.52),(16,-2.67),(20,-2.58),(24,-2.48),(10,2.31),(15,2.21),(20,2.13),(24,2.18)]:
  ball(m,rng,nw(j,side),.236,.589 if side>0 else .77,1.034 if j>=7 else .703)
 m.stats['north_flight']={'frame':'W','source':'0472#9600–11340','centre':STAIR_C,'azimuth_rad':STAIR_A,
   'toe':nw(0),'landing':[nw(16),nw(17)],'join':nw(33),'rises_fitted':[16,16],
   'centre_handrail':True,'cheek_centres':[-2.015,2.015],'floor_links':[.170,5.456],
   'uncertainty':'visible toe, direction, blue cheeks and rail; hidden upper connection and dimensions fitted'}
def north_front(m):
 m.group('13N · 北侧折面高窗与侧廊')
 # NORTH runs clockwise. Its left normal points into the building.
 floor=Polygon(NORTH)
 assert floor.is_valid
 m.prism(floor,.101,.236,'plate13')
 rng=planting(47213)
 def panel(a,b,k):
  u=unit(sub(b,a));v=ortho(u)
  def edge(off):return add(a,mul(v,off)),add(b,mul(v,off))
  L=dist(a,b);n=max(1,round(L/1.391))
  m.bar(*edge(.08),.193,.704,.197,'concrete13',.027)
  m.bar(*edge(.079),3.871,4.881,.214,'lining13',.022)
  m.bar(*edge(.04),.684,.738,.195,'coal13')
  curtain(m,a,b,.731,3.882,n,2.48)
  # An opaque liner is recessed behind the windows, rather than
  # inventing an open entrance into the unfilmed service spaces.
  m.bar(*edge(.795),.216,4.836,.092,'night13',.079)
  m.bar(*edge(-.033),1.526,1.557,.047,'veil13')
  for j in range(n):
   p=mix(a,b,(j+.5)/n)
   if (j+k)%3==1:
    a0=add(p,mul(u,-L/n*.426));b0=add(p,mul(u,L/n*.426))
    m.bar(a0,b0,2.639,2.706,.098,'dark13')
    for s in (-1,1):
     c=add(p,mul(u,L/n*.43*s))
     m.pipe(at(add(c,mul(v,-.127)),2.663),at(c,3.156),.024,'dark13',6)
  for j in range(ceil(L/4.8)):
   p=mix(a,b,j/max(1,ceil(L/4.8)));cpost(m,add(p,mul(v,.198)),.168,4.873,.232,'concrete13')
 for k,(a,b) in enumerate(zip(NORTH,NORTH[1:])):
  panel(a,b,k)
 # At the western curve the paving steps out to the ground floor glazing.
 curb=LineString(NORTH[:6]).buffer(1.133,cap_style=2,join_style=1).difference(floor)
 m.prism(curb,.105,.258,'tile13')
 for i in range(1,6):
  a,b=NORTH[i-1:i+1];v=ortho(unit(sub(b,a)))
  for j in range(ceil(dist(a,b)/1.342)):
   p=mix(a,b,j/ceil(dist(a,b)/1.342))
   m.bar(add(p,mul(v,-1.12)),p,.258,.261,.014,'joint13')
 for x in (-48.015,-45.83):
  m.box(x,-75.986,.157,1.937,1.926,.083,'tile13')
  m.box(x,-76.492,.167,1.936,1.713,.035,'step13')
 # Recessed parking edge, paint and a pictogram. No fabricated room names.
 m.group('13N · 北沿黄框与非机动车位')
 for i in range(10):
  x=-40.516+i*1.775
  z=-76.493 if x<-31.5 else -76.493+(x+31.5)*.33
  m.box(x,z,.176,.067,2.731,.006,'line13')
  if i<9:
   a=(x,z-1.342);b=(x+1.775,(-76.493 if x+1.775<-31.5 else -76.493+(x+1.775+31.5)*.33)-1.342)
   m.bar(a,b,.176,.182,.069,'line13')
 mat=Polygon([(-41.17,-78.38),(-31.5,-78.38),(-23.17,-75.66),(-22.65,-71.963),(-29.55,-74.66),(-32.03,-75.309),(-41.17,-75.309)])
 m.prism(mat,.11,.175,'tile13')
 x,z=-27.5,-75.36
 m.cyl(x,z,.126,.042,2.548,'brushed',9)
 m.box(x,z,2.292,.531,.067,.568,'safety13')
 text(m,'P',(x,z-.04),(-1,0),2.573,.374,'paperWhite',.005,fontfile='Dengb.ttf')
 # 0472 #8040: radial ribs JOIN the perimeter fascia and service rail.
 # Keep the stair clear. The original slab underside is +4.870.
 m.group('13N · 环檐肋架与立管')
 prev=None
 for i in range(23):
  a=-2.982+i*.124
  p=add(STAIR_C,rad(a,22.744));q=add(STAIR_C,rad(a,18.835))
  if -2.77<a<-2.49:
   prev=None;continue
  m.bar(p,q,4.613,4.907,.174,'beam13')
  mid=add(STAIR_C,rad(a,20.676))
  if prev is not None:
   m.bar(prev[0],p,4.512,4.904,.154,'lining13',.012)
   m.bar(prev[1],mid,4.495,4.628,.201,'concrete13',.018)
  prev=p,mid
  if i%2==1:
   q=add(STAIR_C,rad(a,21.33));sun(m,*q,4.626)
 for p in [(-52.97,-73.731),(-41.918,-78.057),(-31.11,-76.014),(-23.703,-71.06)]:
  m.cyl(*p,.152,.074,4.278,'brushed',10)
  q=add(p,(.408,.351));m.pipe(at(p,4.418),at(q,4.916),.074,'brushed',10)
  for h in [.492,2.393,4.274]:m.cyl(*p,h,.085,.031,'nickel',10)
 m.stats['north_envelope']={'source':'0472#5280–10440; 0481#4320–8640',
     'frame':'W','fitted_outline':NORTH,'visible':'glazed frontage, parking bays, exposed ceiling, downpipes',
     'not_measured':'angles, bays, counts, depths; no claim about room behind glazing'}
def edit(m):
 north_stair(m);north_front(m)
