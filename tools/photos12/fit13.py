"""Constraints shared by the two walks. Lengths are model fits, not survey data.
W, G and F are different frames; changing a ground-floor wall does not move
the courts or the athletics deck above it. +z is south in the W frame.
"""
from fittings import *
RETREAT=2.72
CROSS_FACE=-44.40
STAIR_C=wp((0,-8.25),G)
STAIR_A=-2.636
def nw(j,side=0.):
 # station 0..16 (lower), 16..17 (landing), 17..33 (upper).
 t=min(1.,max(0.,j-16))
 r=34.41-(4.86/16)*(j-t)-1.7*t
 return add(STAIR_C,add(rad(STAIR_A,r),rad(STAIR_A+pi/2,side)))
def nw_y(j):
 return .17+(5.456-.17)*(j-min(1.,max(0.,j-16)))/32
INNER=[(-74.74,-81.58),(-74.70,-77.23),(-73.21,-74.30),(-68.55,-71.13),(-65.10,-67.),(-64.5,-55.),
       (-62.2,-46.),(-60.1,-40.),wp((-5.45,-65.25),F),wp((-5.15,-58.9),F),
       wp((-24.38,23.67),G),wp((-22.10,27.92),G)]
CROSS=[(-22.1,27.92),(-16.6,29.23),(-8.1,29.42),(5.60,29.42),(10.24,28.99),
       (14.10,27.97),(17.17,26.25)]
# 0472 at 143–175 s leaves the vehicle lane. Do not use the kerb-line
# turn as a proxy for the camera or run the camera through the planting.
FILM_TURN=[(-5.45,-65.25),(-5.31,-63.81),(-5.23,-61.13),(-3.38,-61.13),
           (-1.65,-61.13),(-1.65,-58.44),(-1.65,-56.07),(-.75,-55.91),
           (.84,-55.711),(2.73,-55.028),(4.693,-54.152),(6.598,-53.168),
           (8.132,-52.238),(9.239,-51.299),(10.423,-50.289),(11.817,-49.511)]
LANE13=LineString(cr(INNER[:-1]+[wp(p,G) for p in CROSS],8))
ROAD13=LANE13.buffer(2.056,cap_style=2,join_style=1)
def to_frame(poly,f):
 return affinity.rotate(affinity.translate(poly,-f[0],-f[1]),f[2],origin=(0,0),use_radians=True)
def grass_turn():
 # Derived in F from the inside (walking) edge, not from the vehicle lane.
 # Round the far tip before the first diagonal brace; keep both paths clear.
 p=Polygon([(-2.62,-54.655),(-.181,-54.655),(2.677,-53.884),(5.403,-52.641),
    (7.062,-51.767),(7.657,-51.035),(7.201,-50.687),(3.006,-50.735),
    (.19,-50.993),(-2.074,-52.59)])
 return p.buffer(-.23,join_style=1).buffer(.355,join_style=1)
SIDE_WALK=[(-61.23,-39.552),(-64.82,-39.491),(-67.71,-39.168),
           (-71.41,-38.993),(-75.45,-38.78),(-78.684,-38.69),(-81.52,-38.641),(-84.15,-38.57)]
NORTH=[wp((-20.85,-5.25),G),(-59.75,-62.8),(-55.5,-69.4),(-49.8,-74.31),
       (-48.4,-75.25),(-33.45,-75.25),(-32.,-75.02),(-30.58,-74.44),
       (-29.50,-73.50),(-23.60,-69.60),wp((20.85,-5.25),G)]
BORDER=[(-10.,-85.52),(-79.8,-85.52),(-85.46,-84.06),(-90.04,-20.0),
        (-57.14,76.48),(-51.65,81.05),(24.72,81.05)]
SPINE=[(-23.,-79.82),(-37.,-79.82),(-52.,-79.82),(-65.6,-81.90),
       (-70.52,-82.27),(-74.74,-81.58),(-77.92,-79.75),(-80.44,-74.3),(-81.78,-59.5),(-83.49,-42.15),
       (-86.58,-25.57),(-86.51,-20.21),wp((-39.41,-58),F),wp((-39.84,-39),F),
       wp((-40.06,-25.44),F),wp((-41.20,-21.69),F),wp((-41.47,-5.84),F),
       wp((-41.57,8.97),F),wp((-40.39,13.27),F),wp((-40.49,32.82),F),
       (-53.39,75.78),(-50.71,77.87),(-40.2,78.08),(-27.,78.08),(-4.,78.08),(24.7,78.08)]
# Only these paths are painted. The scene, footway builder and walk tests use
# the same elevations. The main slab already supplies a floor at +.150.
def palette13(m):
 for key,ref,color,solid in [
  ('tar13','lane','#656a6d',True),('curb13','archStone','#8b9092',True),
  ('tile13','archPaving','#a6a8a8',True),('coal13','archClad','#585c60',True),
  ('lining13','archClad','#bfbfba',True),('beam13','archSoffit','#c7c7c5',True),
  ('sky13','archClad','#458db9',True),('dark13','archReveal','#373d41',True),
  ('line13','line','#e2b351',False),('paint13','line','#dadede',False),
  ('leaf13','leafDark','#406446',False),('leafLight13','leafDark','#668457',False),
  ('bed13','grass','#77925a',False),('core13','archReveal','#344e3b',True),
  ('veil13','archFrame','#b6b9b9',False),('exit13','b8Glow','#3dd682',False),
  ('pewter13','archReveal','#8c8e8e',False),('oak13','oak','#c2a572',False),
  ('ivory13','wall','#f0eee6',True),('safety13','archSign','#1e669a',False),
  ('shoe13','archSign','#e3b751',True),('plate13','archStone','#777a7b',True),
  ('glass13','classTransom','#9daeb2',True),('tint13','archGlass','#a3b8bf',True),
  ('soffit13','archSoffit','#e2e1dd',True),('font13','archSign','#eaeadd',False)]:
  m.mat(key,ref,color,solid)
 for k in ['leaf13','leafLight13']:
  m.lib[k][1]&=~1;m.lib[k][7]=m.lib[k][8]=b''
 m.lib['exit13'][16]=2.55
 m.mat('concrete13','archStone','#929591',True)
 m.mat('joint13','archReveal','#737779',False)
 m.mat('flute13','archReveal','#555d61',False)
 m.mat('canopy13','archGlass','#cbdbd9',True,alpha=.42)
 m.mat('globe13','lamp','#fff6e2',False,emission=1.72)
 m.mat('flower13','archReveal','#645041',False)
 m.mat('night13','archFrame','#27313b',True)
 m.mat('step13','archStone','#aaaaa6',True)
 m.mat('rod13','archRail','#e1e3e3',True)
def globe(m,p,h=2.55):
 x,z=p
 m.cyl(x,z,h-.051,.137,.102,'bronzegrey',12,r2=.106)
 m.blob((x,z,h+.21),(.197,.197,.208),'globe13',12,7)
def fence13(m,p):
 # Slender see-through pickets between masonry piers, with a solid plinth.
 for a,b in zip(p,p[1:]):
  length=dist(a,b);n=max(1,round(length/5.27))
  m.bar(a,b,-.023,.697,.262,'granite',.02)
  m.bar(a,b,.698,.743,.299,'deck',.021)
  for y in [.82,2.172,2.337]:m.bar(a,b,y,y+.047,.05,'dark13')
  for i in range(n):
   A=mix(a,b,i/n);B=mix(a,b,(i+1)/n)
   u=unit(sub(b,a));ang=atan2(u[1],u[0])
   m.box(*A,.04,.392,.395,2.49,'lining13',ang)
   m.box(*A,2.529,.428,.422,.076,'deck',ang)
   globe(m,A,2.63)
   q=max(3,round(dist(A,B)/.16))
   for j in range(1,q):
    f=mix(A,B,j/q)
    if dist(f,A)>.22 and dist(f,B)>.22:
     m.box(*f,.748,.026,.033,1.706,'dark13' if j%6==0 else 'seal',ang)
 m.box(*p[-1],.02,.4,.4,2.57,'lining13');globe(m,p[-1],2.63)
def paver(m,p,width,h=.172,mt='tar13',base=.023):
 r=LineString(p).buffer(width/2,cap_style=2,join_style=1,quad_segs=8)
 m.prism(r,base,h,mt)
 return r
def wash(m,a,b,y,z=0):
 # suspended linear fixture with a luminous underside
 m.bar(a,b,y,y+.083,.135,'nickel')
 m.bar(a,b,y-.011,y,.096,'portLight')
def canopy(m,a,b,r=1.72,h=3.73,rise=.58,n=12,posts=3):
 # Barrel glazing: actual curved panels and transverse ribs, no solid block.
 u=unit(sub(b,a));v=ortho(u)
 def arc_at(p):
  return [at(add(p,mul(v,r*(2*j/n-1))),h+rise*(1-(2*j/n-1)**2)) for j in range(n+1)]
 A=arc_at(a);B=arc_at(b)
 for i in range(n):m.face([A[i],B[i],B[i+1],A[i+1]],'canopy13')
 for j in range(0,n+1,3):m.pipe(A[j],B[j],.038 if j not in (0,n) else .068,'rod13',7)
 for j in range(posts+1):
  t=mix(a,b,j/posts);m.tube(arc_at(t),.042,'rod13',8,False)
  for k in (-1,1):
   q=add(t,mul(v,k*r));m.cyl(*q,.132,.068,h-.107,'rod13',9)
   m.cyl(*q,.14,.103,.118,'granite',10)
   m.pipe(at(q,h-.46),at(add(q,mul(v,-k*.44)),h+.208),.034,'rod13',7)
def ledge(m,a,b,h=.15,upper=.603,num=3,top=1.04,tread=.345):
 # a->b along front, orthogonal +v towards exterior
 u=unit(sub(b,a));v=ortho(u)
 for j in range(num):
  d=top+(num-j-1)*tread;H=h+(j+1)*(upper-h)/num
  q=add(a,mul(v,d));p=add(b,mul(v,d))
  m.bar(add(a,mul(v,d/2)),add(b,mul(v,d/2)),h-.02,H,d,'step13')
  m.bar(sub(q,mul(v,.046)),sub(p,mul(v,.046)),H,H+.004,.032,'noslip')
  m.bar(q,p,H-.043,H-.011,.012,'bronzegrey')
def seam(m,a,b,h=.76,top=4.82,space=2.95):
 # Light cladding joints on a planar face.
 u=unit(sub(b,a));v=ortho(u)
 for y in np.arange(h,top,1.035):
  m.bar(a,b,y,y+.014,.013,'joint13')
 for i in range(1,max(1,round(dist(a,b)/space))):
  p=mix(a,b,i/round(dist(a,b)/space))
  m.bar(add(p,mul(u,-.008)),add(p,mul(u,.008)),.19,top,.014,'joint13')
def ball(m,rng,p,h=.236,r=.76,H=.97):
 # Rounded mass plus fine shoots, using deterministic seeds for both LODs.
 m.blob(at(p,h+H*.46),(r*.79,r*.78,H*.48),'leaf13',9,5,.19)
 for j in range(10):
  a=2.4*j;k=add(p,rad(a,r*rng.uniform(.26,.68)))
  m.blob(at(k,h+H*rng.uniform(.38,.69)),(r*.362,r*.363,H*.3),
         'leaf13' if j%3 else 'leafLight13',6,4,.21)
 shrub(m,rng,p,h+.05,r,H*.98,'bush',7)
def green(m,p,h=.244):
 m.prism(p,.115,h-.02,'curb13')
 m.sheet(p.buffer(-.069),h,'bed13')
def linebed(m,rng,a,b,r=.66,h=.625):
 u=unit(sub(b,a));m.bar(a,b,.034,.233,r*2,'curb13')
 m.bar(a,b,.23,.256,r*1.86,'bed13');m.bar(a,b,.252,.252+h*.64,r*1.46,'core13')
 n=max(2,ceil(dist(a,b)/.907))
 for j in range(n):
  p=mix(a,b,(j+.5)/n)
  m.blob(at(p,.254+h*.574),(.595,.611,h*.46),'leaf13' if j%4 else 'leafLight13',7,4,.27)
  shrub(m,rng,p,.22,.556,h,'bush',3)
def curtain(m,a,b,h0,h1,n=4,split=1.95):
 frameglass(m,a,b,h0,h1,n,split,'dark13','glass13',.065)
def sun(m,x,z,h):
 m.cyl(x,z,h,.145,.071,'nickel',14);m.cyl(x,z,h-.007,.117,.012,'portLight',14)
