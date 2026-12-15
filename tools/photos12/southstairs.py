"""The 0421 route from the B-bridge down into the court.
The repeated direction plates around 34.9 s & 49 s, two rail turnarounds,
a white intermediate wall and the final short run indicate four runs, NOT a
single long U. Keep the existing shaft, the sill levels and the upper landings.
Intermediates and tread dimensions are estimates constrained by the storey.
"""
from fittings import *
Z=26.10
W=14.020;B=16.165;A=18.945;E=21.200
h0=.25;h1=5.485;rise=(h1-h0)/32
def surface(m,outline,y,tile='darkWax',pitch=.899):
 # Panels follow the architectural boundary, especially the opening on 2F.
 # A stitched finish, never a second collision floor.
 m.sheet(outline,y+.008,tile)
 xmin,zmin,xmax,zmax=outline.bounds
 for i in np.arange(xmin+pitch,xmax-.026,pitch):
  m.sheet(rect(i-.0032,zmin,i+.0032,zmax).intersection(outline),y+.0095,'greyGrout')
 for i in np.arange(zmin+pitch,zmax-.026,pitch):
  m.sheet(rect(xmin,i-.0032,xmax,i+.0032).intersection(outline),y+.0095,'greyGrout')
def vestibule(m):
 m.mat('greyGrout','archFrame','#686765',False)
 m.mat('darkStep','lo8Polish','#858481',True,rough=.246,metal=.044)
 m.mat('darkRiser','lo8Dado','#747370',True)
 m.mat('steel12','lo8Steel','#d2d4d5',True,rough=.14,metal=.80)
 m.mat('plateBlue12','archSign','#4594b3',False)
 m.mat('stairLining','lo8Dado','#aca89f',False)
 m.mat('treadline','archFrame','#494947',False)
 m.mat('treadCaution','sc8Gold','#dcb451',False)
 for n,(h,j) in enumerate([(h0,1601),(h1,1620)],1):
  m.group('SC8-S-%dF · 12 过厅铺装'%n,WORLD,INTERIOR)
  e=rect(12.198,13.147,27.821,28.718)
  if n==2:e=e.difference(rect(W,24.056,E,28.144))
  cutpoly(m.s[j],e)
  if n==1:
   # 0472 f33360: the blue band follows the closed doors, even across
   # the side opening. Share the same two edges as the new partitions.
   import eastwalk
   strip=rect(*eastwalk.STRIP)
   e=e.difference(strip)
   m.sheet(strip,h+.008,'floorBlue')
  surface(m,e,h)
  for z in (28.689,28.729):
   m.box(24.528,z,h+.008,6.57,.013,.002,'satin')
  # Continuous dark skirting and a ceramic dado along the stairwell return.
  m.box(17.559,23.887,h+.018,7.185,.019,1.272,'satinWall')
  m.box(17.559,23.877,h,7.185,.022,.085,'kick12')
  m.box(17.559,23.872,h+1.285,7.187,.024,.016,'edgeWhite')
  for x in np.arange(14.405,21.09,.908):
   m.box(x,23.875,h+.084,.005,.004,1.193,'ash12')
def clear(m):
 s=m.s
 # Keep masonry, existing entry lintels, level lettering and the upper
 # lamps. Remove the old inclined soffits as whole islands, not triangles
 # cut off at a height: the soffit of one floor extends into the next.
 m.drop(1708,1709,1710,1711,1712,1714,1715,312)
 b=s[1717]
 assert len(b.v)==41*24
 remove=[2]+[7*k+i for k in range(5) for i in (4,5)]
 # The blank top-level panel, not the face of the lettering, changes sides.
 b.v[39*24:40*24,2]-=2.078
 b.v[39*24:40*24,8:]=-1
 compact(b,~np.isin(b.t[:,0]//24,remove))
 b=s[1716];mask=(np.arange(len(b.v))//24==10)
 shift(b,(0,-2.078,0),mask)
 compact(b,b.t[:,0]//24!=0)
 shift(s[2550],(0,-2.078,0))
 b=s[1713];compact(b,b.t[:,0]//24!=0)
 for j in [1707,1716,1717]:
  b=s[j];b.v[b.v[:,1]<6.15,8:]=-1
def shaft(m):
 m.group('SC8-S-梯1 · 12 首层转台与采光窗',WORLD,INTERIOR)
 # Rebuild the north wall around the daylight strip. The hallway behind
 # the rail is visible through real glazing, not an emissive plane.
 for a,b in [(13.96,16.177),(18.968,21.26)]:m.box((a+b)/2,23.977,.232,b-a,.158,5.245,'snow')
 for y,t in [(.232,1.079),(4.887,.59)]:m.box(17.5725,23.977,y,2.791,.158,t,'snow')
 frameglass(m,(16.169,23.967),(18.976,23.967),1.306,4.904,4,2.676,'smoke12','safetyGlass',.055)
 for x in np.linspace(16.182,18.964,21):m.cyl(x,24.084,1.296,.014,3.58,'satin',7,cap=False)
 for h in (1.346,2.988,4.831):m.pipe((16.146,24.083,h),(19.003,24.083,h),.026,'steel12',9)
 # East landings stack over the lower entry. The intermediate parapet
 # closes the tall slot above the door, keeping 2.40 m clear below it.
 for y in [h0+16*rise,h1]:
  m.box((E+A)*.5,Z,y-.191,E-A,4.09,.191,'darkStep')
  surface(m,rect(A,24.056,E,28.144),y)
 m.box(21.099,Z,h0+16*rise-.17,.199,4.095,2.778,'paleWall')
 m.box(20.99,Z,h0+16*rise,.018,4.055,1.212,'stairLining')
 m.box(20.985,Z,h0+16*rise,.024,4.063,.073,'kick12')
 m.cyl(20.89,27.891,h0+16*rise,.044,2.455,'ext12',10)
 for h in [3.12,4.79]:m.cyl(20.89,27.891,h,.054,.059,'cast12',9)
 # This side of the ground floor is UNDER the second run, not an opening.
 m.box(A-.026,27.13,h0,.143,2.019,2.435,'paleWall')
 m.box(A+.051,27.13,h0,.019,2.019,1.246,'stairLining')
 m.box(A+.061,27.13,h0,.021,2.019,.083,'kick12')
 m.box(17.514,Z,h0,A-B+.136,.127,1.483,'paleWall')
 m.box(20.091,26.101,h0+16*rise,1.112,.01,.009,'satin')
 for y in [h0+8*rise,h0+24*rise]:
  m.box((W+B)/2,Z,y-.183,B-W,4.088,.183,'darkStep')
  surface(m,rect(W,24.056,B,28.144),y)
  m.box(14.046,Z,y,.054,4.082,1.268,'stairLining')
  m.box(14.069,Z,y,.021,4.069,.076,'kick12')
  m.box(14.061,Z,y+1.258,.032,4.064,.022,'sill12')
  for z in [24.069,28.131]:
   m.box((W+B)/2,z,y,B-W,.028,1.268,'stairLining')
   m.box((W+B)/2,z,y,B-W,.034,.077,'kick12')
  # Small wall arrows, repeated at the two turns, as in 0417/0421.
  m.box(14.094,26.791,y+.752,.038,.339,.352,'plateBlue12')
  a=[(-.121,.921),(.011,.921),(.011,.866),(.121,.959),(.011,1.041),(.011,.996),(-.121,.996)]
  m.wallshape([(x,hh+y) for x,hh in a],(14.117,26.791),(0,-1),0,.006,'paperWhite')
  text(m,'靠右通行',(14.116,26.791),(0,-1),y+.821,.047,'paperWhite',.005)
  m.box(14.096,26.371,y+.862,.03,.27,.112,'peg')
  m.box(14.157,Z,y+2.191,.146,1.333,.064,'service12')
  m.box(14.173,Z,y+2.168,.114,1.299,.024,'light12')
 m.box(14.089,26.707,h0+24*rise+1.628,.083,1.116,.464,'sill12')
 m.box(14.141,26.707,h0+24*rise+1.65,.029,1.064,.417,'agatePaper')
 text(m,'1F   /   2F',(14.165,26.707),(0,-1),h0+24*rise+1.849,.146,'agate12',.007)

def run(m,x0,x1,y0,y1,n,detail,first=False):
 # Ascending to the west uses the NORTH lane. The return descends
 # clockwise with the centre rails to the walker's right.
 sgn=1 if x1>x0 else -1
 z=Z+1.047*sgn
 inner=Z+.105*sgn;outer=Z+1.905*sgn
 dx=(x1-x0)/n;up=(y1-y0)/n
 def x(i):return x0+i*dx
 def y(i):return y0+i*up
 def yx(X,D):return y0+(X-x0)*(y1-y0)/(x1-x0)
 a,b=sorted((x0,x1))
 # One sloping underside, fully backed risers and a rounded metal joint.
 m.prism(rect(a,z-.985,b,z+.985),lambda X,D:yx(X,D)-.176,lambda X,D:yx(X,D)-.01,'archSoffit')
 for i in range(n):
  h=y(i+1);qx=x(i+.5)
  m.box(qx,z,h-up-.047,abs(dx),1.97,up+.023,'darkRiser')
  m.box(qx-sgn*.004,z,h-.025,abs(dx)+.008,1.974,.025,'darkStep')
  for d in ((.036,.056,.076) if detail else (.055,)):
   m.sheet(rect(x(i)+sgn*d-.0045,z-.923,x(i)+sgn*d+.0045,z+.923),h+.0017,'treadline')
  if detail:
   m.sheet(rect(x(i+.5)-abs(dx)/2+.004,z-.003,x(i+.5)+abs(dx)/2-.004,z+.003),h+.0014,'greyGrout')
  if first and i==0:m.box(x(i)-.002,z,h,.013,1.927,.002,'treadCaution')
 # Dark stone side lining, except where the lower flight faces a window.
 if sgn>0 or not detail:
  yy=Z+sgn*2.035
  m.prism(rect(a,yy-.013,b,yy+.013),yx,lambda X,D:yx(X,D)+1.26,'stairLining')
  zz=yy-sgn*.009
  m.prism(rect(a,zz-.011,b,zz+.011),yx,lambda X,D:yx(X,D)+.114,'kick12')
  m.pipe((x0,yy-sgn*.026,y0+1.26),(x1,yy-sgn*.026,y1+1.26),.011,'sill12',6)
 for zz in [inner,outer]:
  ra=.035 if zz==inner else .032
  m.pipe((x0,zz,y0+1.009),(x1,zz,y1+1.009),ra,'steel12',12 if detail else 8)
  if zz==inner or (sgn<0 and detail):
   m.pipe((x0,zz,y0+.23),(x1,zz,y1+.23),.019,'steel12',8)
   if detail:m.pipe((x0,zz,y0+.732),(x1,zz,y1+.732),.014,'cast12',7)
   for k in range(2*n+1):
    t=min(n-.09,.129+(n-.22)*k/(2*n))
    post=k%6==0 or k==2*n
    h=y(floor(t)+1) if post else y(t)+.232
    length=y(t)+1.007-h
    m.cyl(x(t),zz,h-.006,.026 if post else .014,length+.006,'steel12' if post else 'cast12',9 if detail else 6,cap=False)
    if post and detail:m.cyl(x(t),zz,h,.053,.026,'cast12',10,.042)
  else:
   for t in np.linspace(.3,n-.3,4):
    m.tube([(x(t),zz+sgn*.14,y(t)+.881),(x(t),zz,y(t)+.881),(x(t),zz,y(t)+1.003)],.016,'cast12',7)
 # No clipping ledges on turns. Centre returns join the adjacent run.
 if sgn<0:
  for h,r in ((1.009,.035),(.23,.019)):
   m.pipe((x1,inner,y1+h),(x1,Z+.105,y1+h),r,'steel12',10)
def edit(m):
 clear(m);vestibule(m);shaft(m)
 m.group('SC8-S-梯1 · 12 B门内四跑下行梯',WORLD,INTERIOR)
 for j in range(4):
  run(m,*( (A,B) if j%2==0 else (B,A) ),h0+j*8*rise,h0+(j+1)*8*rise,8,True,j==0)
 for j in range(4):
  y=h1+4*j
  m.group('SC8-S-梯1 · 12 %d至%d层双跑梯'%(2+j,3+j),WORLD,INTERIOR)
  m.box((W+B)*.5,Z,y+2-.193,B-W,4.088,.193,'darkStep')
  m.box(14.046,Z,y+2,.054,4.081,1.227,'stairLining')
  m.box(14.069,Z,y+2,.021,4.069,.077,'kick12')
  for z in [24.069,28.131]:m.box((W+B)*.5,z,y+2,B-W,.027,1.254,'stairLining')
  run(m,E,B,y,y+2,13,False);run(m,B,E,y+2,y+4,13,False)
 m.stats['south_stair']={'evidence':'0421 33–54 s; repeated turn signs, rail on right, daylight on outer side. Inferred runs and dimensions, not surveyed.',
  'shaft_XZ':[W,24.056,E,28.144],'levels':[round(h0+rise*8*i,6) for i in range(5)],
  'risers':[8,8,8,8],'2F_down_Z':27.147,'1F_out_Z':25.053,'upper_levels_preserved':4}
