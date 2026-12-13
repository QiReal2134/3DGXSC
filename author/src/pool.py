# Built in an isolated copy of campus.py globals by runpy.run_path.
data=collections.defaultdict(lambda:[[],[]])
section='00'
T=(0,0,0)
def group(s):
 global section
 section=s
def loc(x,z,a=0):
 global T
 T=x,z,a
def pt(x,z):
 u,v,a=T
 return u+x*cos(a)+z*sin(a),v-x*sin(a)+z*cos(a)
def vertex(x,z,h):
 x,z=pt(x,z)
 return x,-z,h
def batch(mat,vs,fs):
 v,f=data[(section,mat)]
 n=len(v);v.extend(vs);f.extend(tuple(n+i for i in q) for q in fs)
def area(p):
 return sum(a*d-b*c for (a,b),(c,d) in zip(p,p[1:]+p[:1]))
def prism(p,h,t,m):
 if area(p)>0:p=p[::-1]
 n=len(p)
 vs=[vertex(x,z,y) for y in [h,h+t] for x,z in p]
 fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 batch(m,vs,fs)
def rect(x,z,w,d,a=0):
 c,s=cos(a),sin(a)
 return [(x+u*c+v*s,z-u*s+v*c) for u,v in [(-w/2,-d/2),(-w/2,d/2),(w/2,d/2),(w/2,-d/2)]]
def box(x,z,h,w,d,t,m,a=0):prism(rect(x,z,w,d,a),h,t,m)
def arc(x,z,r,a,b,n=18):return [(x+r*cos(a+(b-a)*i/n),z+r*sin(a+(b-a)*i/n)) for i in range(n+1)]
def circle(x,z,r,n=32):return arc(x,z,r,0,2*pi,n)[:-1]
def cyl(x,z,h,r,t,m,n=20):prism(circle(x,z,r,n),h,t,m)
def stadium(x,z,r,straight,n=48):
 return arc(x,z-straight/2,r,pi,2*pi,n)+arc(x,z+straight/2,r,0,pi,n)
def roundrect(x,z,w,d,r,n=8):
 return sum((arc(x+sx*(w/2-r),z+sz*(d/2-r),r,i*pi/2,(i+1)*pi/2,n) for i,(sx,sz) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])),[])
def bar(p,q,h,w,t,m):
 x,z=p;u,v=q
 if hypot(u-x,v-z)>.0001:box((x+u)/2,(z+v)/2,h,hypot(u-x,v-z),w,t,m,-atan2(v-z,u-x))
def stroke(p,h,w,t,m,closed=False):
 for a,b in zip(p,p[1:]+p[:int(closed)]):bar(a,b,h,w,t,m)
def rim(p,h,w,t,m):stroke(p,h,w,t,m,True)
def beam(a,b,r,m,n=6):
 A,B=Vector(vertex(*a)),Vector(vertex(*b))
 if (A-B).length<.00001:return
 e=(B-A).normalized();u=e.orthogonal().normalized()*r; v=e.cross(u)
 vs=[tuple(p+cos(2*pi*i/n)*u+sin(2*pi*i/n)*v) for p in (A,B) for i in range(n)]
 fs=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))]
 batch(m,vs,fs)
def ell(x,z,h,rx,rz,rh,m,n=8,k=5):
 vs=[vertex(x,z,h-rh)]
 for j in range(1,k):
  a=j*pi/k-pi/2
  vs.extend(vertex(x+rx*cos(a)*cos(2*pi*i/n+j*.36),z-rz*cos(a)*sin(2*pi*i/n+j*.36),h+rh*sin(a)) for i in range(n))
 vs.append(vertex(x,z,h+rh));fs=[]
 for i in range(n):
  b=(i+1)%n
  fs.append((0,b+1,i+1))
  for j in range(k-2):
   l=j*n+1;fs.append((l+i,l+b,l+b+n,l+n+i))
  l=(k-2)*n+1;fs.append((l+i,l+b,len(vs)-1))
 batch(m,vs,fs)

def plane4(p,m): batch(m,[vertex(*v) for v in p],[(0,1,2,3)])
def deck(x,z,w,d,h,m):
 plane4([(a,b,h) for a,b in rect(x,z,w,d)],m)

font7=campus_font('Dengb.ttf')
def glyph7(msg,x,z,h,w,hgt,m,angle=0,depth=.008,font=None):
 cv=bpy.data.curves.new('室内字形临时轮廓','FONT');cv.body=msg;cv.font=font or font7;cv.size=1
 cv.space_character=1.08;cv.align_x='CENTER';cv.align_y='CENTER';cv.extrude=.012;cv.resolution_u=3
 ob=bpy.data.objects.new('排版轮廓',cv);S.collection.objects.link(ob);bpy.context.view_layer.update()
 ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh()
 pts=[tuple(v.co) for v in me.vertices];assert pts, msg
 bounds=[(min(c),max(c)) for c in zip(*pts)]
 def norm(v,j):
  a,b=bounds[j];return (v-(a+b)/2)/max(.00001,b-a)
 A,B=cos(angle),sin(angle);vs=[]
 for p,q,r in pts:
  u=norm(p,0)*w;v=norm(q,1)*hgt;t=norm(r,2)*depth
  vs.append(vertex(x+u*A-t*B,z+u*B+t*A,h+v))
 # Blender's outline fill can include collinear link triangles on CJK contours.
 # Filter in the same Float32 coordinates as the exported GLB before creating the batch.
 vv=[Vector(p) for p in vs];faces7=[];me.calc_loop_triangles()
 for f in me.loop_triangles:
  i,j,k=f.vertices
  if (vv[j]-vv[i]).cross(vv[k]-vv[i]).length_squared>1e-23:faces7.append((i,j,k))
 batch(m,vs,faces7);ev.to_mesh_clear()
 bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(cv)


palette.update(pool='55acb6',water='6ab2bb',marine='264767',poolShell='72acb3',poolDeck='cbc9bd',
 poolDrain='e2dfd1',poolLip='2b393e',poolWall='a4b9b9',poolTile='bad3d1',poolDark='3d6672',
 poolCap='dfebe7',lifering='d64d38',poolSeat='7194b8',venueFrost='c1d2dc',venueFrame='53616a',
 venueMullion='6b7882',venuePanel='dededa',venueStone='cbc9c1',venueTrim='a9aaa6',venueSteel='9ba9ae',
 venueBlue='486d84',poolSign='18516b',poolLagoon='68c5c6',poolWhite='f4fbf7',poolBand='ccdfe0',
 poolExit='227668',poolNavy='254560',poolIvory='edece4',poolGrey='787d7b',poolStart='e9f0ee',
 classTransom='b3d3df',cream='e9e6de',light='f6f6f4')

group('PL8 · 泳池 · 下沉池体与溢水槽')
# The water surface is one upward plane. The lane marks lie at the bottom of the basin,
# rather than on a painted box standing above the surrounding walking surface.
box(0,0,-1.299,21.0,33.0,.188,'base')
box(0,0,-1.114,15.029,25.048,.084,'pool')
for t in (-1,1):
 box(9.00*t,0,-1.116,3.00,33.0,1.393,'poolDeck')
 box(0,14.5*t,-1.116,15.0,4.0,1.393,'poolDeck')
 box(7.513*t,0,-1.031,.038,25.005,1.292,'poolShell')
 box(0,12.512*t,-1.031,14.99,.036,1.292,'poolShell')
 box(7.671*t,0,.265,.341,25.62,.022,'poolLip')
 box(0,12.652*t,.265,15.015,.305,.022,'poolLip')
 box(7.945*t,0,.278,.213,25.991,.013,'poolDrain')
 box(0,12.912*t,.278,15.686,.205,.013,'poolDrain')
 for j in range(127):
  box(7.945*t,-12.847+.204*j,.291,.202,.012,.002,'venueTrim')
 for j in range(77):
  box(-7.767+.204*j,12.912*t,.291,.013,.189,.002,'venueTrim')
 box(8.112*t,0,.278,.036,26.168,.004,'poolDark')
 for j in range(25):
  z=-12+j
  box(9.042*t,z,.277,1.854,.006,.003,'venueTrim')
group('PL8 · 五泳道 · 池底标线与出发台')
for i in range(5):
 x=-6+i*3;deck(x,0,.214,23.07,-1.023,'marine')
 for t in (-1,1):
  deck(x,t*11.514,1.166,.148,-1.019,'marine')
  box(x,t*12.484,-1.03,.186,.013,1.209,'marine');box(x,t*12.478,-.368,.864,.013,.119,'marine')
  # Starting blocks only on the end seen beyond the lane flags in the room's reference view.
  if t<0:
   box(x,t*13.284,.278,.635,.665,.396,'poolCap')
   box(x,t*13.287,.673,.661,.701,.039,'venueSteel')
   box(x,t*13.318,.711,.772,.785,.074,'marine')
   box(x,t*13.318,.784,.738,.759,.016,'poolSeat')
   for s in [-1,1]:beam((x+s*.209,t*12.959,.614),(x+s*.209,t*12.772,.614),.019,'venueSteel',7)
   beam((x-.211,t*12.772,.615),(x+.211,t*12.772,.615),.021,'venueSteel',8)
for i in range(1,5):
 x=-7.5+i*3
 beam((x,-12.501,.235),(x,12.501,.235),.014,'venueSteel',5)
 for j in range(100):
  z=-12.375+.25*j
  m='red' if j<11 or j>88 else ['snow','teal','yellow','blue','teal'][i]
  beam((x,z-.115,.246),(x,z+.115,.246),.063,m,8)
group('PL8 · 泳池 · 透光水平面')
deck(0,0,15.002,25.002,.228,'water')
group('PL8 · 侧窗、扶梯与长边休息区')
for s in (-1,1):
 for left,right in ([(-16.36,16.36)] if s<0 else [(-16.36,1.416),(4.584,16.36)]):
  box(10.218*s,(left+right)/2,.276,.244,right-left,5.541,'venuePanel')
  box(10.076*s,(left+right)/2,.279,.074,right-left,.121,'poolDark')
  box(10.361*s,(left+right)/2,.278,.050,right-left,.245,'poolDark')
  box(10.357*s,(left+right)/2,.533,.036,right-left,.792,'poolTile')
  box(10.359*s,(left+right)/2,1.324,.058,right-left,.056,'poolLagoon')
 if s>0:box(10.218,3.,2.877,.244,3.168,2.94,'venuePanel')
 box(10.068*s,0,4.647,.086,32.621,.51,'poolWall')
 if s<0:
  for j in range(6):
   z=-13.2+j*5.28
   if j%3==0:
    box(-10.015,z,.279,.145,1.628,2.479,'venueFrame')
    for t in [-1,1]:
     box(-9.929,z+t*.383,.402,.033,.693,2.26,'poolWall')
     box(-9.898,z+t*.383,1.498,.036,.619,.725,'venueFrost')
   else:
    for k in range(5):
     zz=z+(k-2)*.731
     box(-9.709,zz,.627,.455,.466,.051,'poolSeat')
     box(-9.912,zz,.66,.064,.469,.348,'poolSeat')
     for q in [-1,1]:
      beam((-9.535,zz+.168*q,.277),(-9.579,zz+.158*q,.633),.013,'venueSteel')
      beam((-9.886,zz+.168*q,.277),(-9.824,zz+.158*q,.633),.013,'venueSteel')
    for a in [-.743,0,.743]:
     box(-10.012,z+a,1.868,.1,.523,.782,'venueTrim');box(-9.951,z+a,1.89,.024,.486,.737,'snow')
     box(-9.934,z+a,2.514,.019,.423,.057,'poolSeat')
 else:
  # Reference 21 and 35 are opposing views: only one long side contains the arched glazing.
  for j in range(6):
   z=-13.2+j*5.28
   if j==3:continue  # This arch now serves as the east entrance.
   box(10.043,z,.308,.112,3.384,2.448,'glass')
   for k in range(28):
    a=k*pi/28;b=(k+1)*pi/28;r=1.689
    v=[vertex(9.982,z,2.755),vertex(9.982,z+r*cos(a),2.755+r*sin(a)),vertex(9.982,z+r*cos(b),2.755+r*sin(b))]
    batch('glass2',v,[(0,1,2)])
    beam((9.944,z+r*cos(a),2.755+r*sin(a)),(9.944,z+r*cos(b),2.755+r*sin(b)),.047,'venueFrame',6)
   for n in range(-3,4):
    u=n*.557;limit=2.757+sqrt(1.689**2-u**2)
    box(9.95,z+u,.305,.091,.062,limit-.308,'venueFrame')
   for h in [1.319,2.703,3.487]:
    a=1.688 if h<2.75 else sqrt(1.688**2-(h-2.75)**2)
    box(9.942,z,h,.083,2*a,.074,'venueFrame')
 for z in [-8.48,6.53]:
  for u in [-.294,.294]:
   pts=[(s*(7.739+.407*cos(j*pi/16)),z+u,.688+.489*sin(j*pi/16)) for j in range(17)]
   for a,b in zip(pts,pts[1:]):beam(a,b,.029,'venueSteel',8)
   beam(pts[0],(pts[0][0],z+u,.275),.029,'venueSteel',8)
   beam(pts[-1],(pts[-1][0],z+u,-.862),.029,'venueSteel',8)
   cyl(pts[0][0],z+u,.278,.066,.024,'venueSteel',10)
  for y in [-.76,-.46,-.16,.129]:box(7.332*s,z,y,.095,.617,.041,'venueSteel')
 for z in (-10.4,10.4):
  beam((s*8.485,z,.277),(s*8.485,z,2.55),.027,'venueSteel',8)
  cyl(s*8.485,z,.277,.084,.032,'venueSteel',12)
for z in (-10.4,10.4):
 beam((-8.485,z,2.506),(8.485,z,2.506),.009,'venueSteel')
 for j in range(29):
  x=-8.092+j*.578
  batch(['yellow','blue','snow'][j%3],[vertex(x-.193,z,2.498),vertex(x+.193,z,2.498),vertex(x,z,2.145)],[(0,2,1)])


group('PL8 · 端墙 · 连续侧光窗与浅蓝马赛克')
# North: actual cutout across all opaque layers, including tile, base,
# framing, marker plate, upper glazing and gasket strips. South: no fake doors.
for s in (-1,1):
 for lo,hi in ([(-10.34,-1.584),(1.584,10.34)] if s<0 else [(-10.34,10.34)]):
  x=(lo+hi)/2;w=hi-lo
  box(x,s*16.22,.276,w,.24,3.427,'venuePanel')
  box(x,s*16.084,.277,w,.047,.128,'poolDark')
  box(x,s*16.36,.278,w,.049,.238,'poolDark')
  box(x,s*16.36,.513,w,.042,.813,'poolTile')
  box(x,s*16.361,1.325,w,.054,.057,'poolLagoon')
  # Discrete deep-set waterproof panels on the starting end.
  cnt=(3 if s<0 else 7)
  for j in range(cnt):
   u=lo+(j+.5)*w/cnt
   box(u,s*16.079,.421,w/cnt-.059,.057,2.433,'poolWall' if s<0 else 'poolTile')
   box(u,s*16.033,2.821,w/cnt-.031,.041,.061,'poolBand')
 if s<0:box(0,-16.22,2.877,3.168,.24,.826,'venuePanel')
 box(0,s*16.199,3.69,20.68,.17,2.118,'venueFrost')
 for y in [3.677,4.017,5.486,5.729]:box(0,s*16.18,y,20.674,.266,.068,'venueMullion')
 box(0,s*16.178,5.731,20.68,.272,.067,'venuePanel')
 for i in range(17):
  x=(i-8)*1.278
  box(x,s*16.19,3.691,.059,.268,2.057,'venueFrame')
 # Diagonal half-bays at each end are not user portals.
 for sg in [-1,1]:box(sg*10.186,s*16.18,.277,.371,.371,5.512,'venuePanel')


# Portal coordinates: u = along wall as seen from the corridor, d = inward.
# At d=0 the corridor meets the room. Parked sliding leaves never obstruct
# the central 3.00 m, even where the adjacent courses of mosaic tile end.
for east in [False,True]:
 group('PL8E · 东门 · 拱形亮窗与蓝色门楣' if east else 'PL8N · 北门 · 体育区入口')
 def uv8(u,d):
  return (10.5-d,3-u) if east else (-u,-16.5+d)
 def plate(u,d,y,w,dep,h,m):
  x,z=uv8(u,d)
  if east:box(x,z,y,dep,w,h,m)
  else:box(x,z,y,w,dep,h,m)
 def letter(txt,u,d,y,w,h,m,outer=True):
  x,z=uv8(u,d)
  glyph7(txt,x,z,y,w,h,m,angle=(-pi/2 if east else pi)+(0 if outer else pi),depth=.008)
 def strut(u,v,du,dv,d,r,m):
  beam((*uv8(u,d),v),(*uv8(du,d),dv),r,m,7)
 for t in [-1,1]:
  plate(t*1.542,.225,.277,.084,.381,2.644,'poolNavy')
  plate(t*1.553,.109,.286,.063,.185,2.61,'venueSteel')
  plate(t*1.572,.416,.282,.141,.114,2.628,'venueFrame')
  # Recessed glass leaves seen at the two sides of the opening.
  plate(t*2.327,.083,.326,1.411,.026,2.469,'classTransom')
  for u in [1.619,3.034]:plate(t*u,.082,.293,.044,.082,2.564,'venueMullion')
  for y in [.306,1.273,2.776]:
   plate(t*2.327,.078,y,1.396,.076,.056,'venueSteel' if y<2 else 'venueMullion')
  # Dark pull rail and a pair of modest mounts stay beyond the clear opening.
  plate(t*1.742,.024,1.028,.029,.023,.626,'poolNavy')
  for y in [1.061,1.588]:plate(t*1.742,.046,y,.035,.055,.039,'venueSteel')
  for k in range(8):plate(t*(1.76+.156*k),.061,1.441,.087,.009,.041,'poolWhite')
 plate(0,.225,2.877,3.181,.374,.083,'venueFrame')
 plate(0,.217,.274,2.999,.371,.011,'venueSteel')
 for d in [.081,.137,.196,.255,.314,.373]:
  plate(0,d,.285,2.988,.017,.002,'poolDark')
 # Outside nameplate: enamel with a fine aqua baseline, wave crest and
 # independent English and Chinese cut-metal letters; all real mesh faces.
 plate(0,.113,2.961,6.196,.12,.723,'poolSign')
 plate(0,.048,2.963,6.189,.019,.042,'poolLagoon')
 plate(0,.102,3.683,6.238,.161,.046,'venueSteel')
 plate(0,.108,2.902,3.23,.181,.042,'poolWhite')
 letter('游 泳 馆',.16,.041,3.451,1.485,.278,'poolWhite')
 letter('SWIMMING  POOL',.16,.042,3.151,1.562,.102,'poolWhite')
 letter('B1',2.591,.042,3.341,.409,.263,'poolWhite')
 plate(2.173,.046,3.125,.016,.017,.411,'poolLagoon')
 for row in [-1,0,1]:
  for j in range(16):
   a0=j*pi/4;a1=(j+1)*pi/4
   strut(-1.821+.044*j,3.32+.099*row+.043*sin(a0),-1.821+.044*(j+1),3.32+.099*row+.043*sin(a1),.037,.012,'poolLagoon' if row!=1 else 'poolWhite')
 # The east opening is the sixth glazed arch of the long facade, kept
 # open below the fanlight. Arched mesh uses the same radius as its neighbours.
 if east:
  r=1.689
  for k in range(32):
   a=k*pi/32;b=(k+1)*pi/32
   q=[vertex(9.982,3,2.964),vertex(9.982,3+r*cos(a),2.964+r*sin(a)),vertex(9.982,3+r*cos(b),2.964+r*sin(b))]
   batch('glass2',q,[(0,1,2)])
   beam((9.944,3+r*cos(a),2.964+r*sin(a)),(9.944,3+r*cos(b),2.964+r*sin(b)),.047,'venueFrame',7)
  for j in range(-3,4):
   p=j*.476;h=sqrt(r*r-p*p)
   box(9.95,3+p,2.955,.09,.061,h,'venueFrame')
  box(9.942,3,2.916,.119,3.409,.085,'venueFrame')
  for t in [-1,1]:box(9.942,3+t*1.658,.277,.108,.068,2.698,'venueFrame')
 else:
  plate(0,.459,2.898,3.475,.066,.794,'poolTile')
 # Legible directional signage viewed from inside.
 plate(0,.598,3.031,2.065,.081,.43,'poolExit')
 letter('东侧步梯' if east else '体育区',0,.646,3.255,1.016 if east else .801,.218,'poolWhite',False)
 for sg in [-1,1]:
  plate(sg*.836,.644,3.235,.175,.014,.031,'poolWhite')
  strut(sg*.925,3.25,sg*.849,3.332,.653,.016,'poolWhite')
  strut(sg*.925,3.25,sg*.849,3.17,.653,.016,'poolWhite')


group('PL8D · 赛道号码、救生圈和地坪嵌条')
# The end faces of the five blocks are visible from the water.
for j in range(5):
 x=-6+3*j
 box(x,-12.942,.393,.376,.016,.252,'poolNavy')
 glyph7(str(j+1),x,-12.928,.525,.116,.172,'poolWhite',depth=.006)
# Low-contrast expansion joints along the wider pool surrounds.
for t in [-1,1]:
 for i in range(3):
  box(0,t*(13.566+.751*i),.277,18.641,.013,.00184,'venueTrim')
 for i in range(13):box((i-6)*1.498,t*14.639,.277,.012,3.119,.0018,'venueTrim')
 for z in [-10.4,.254,10.4]:
  # Metal case with rope and quarter-banded rescue buoy, mounted on solid
  # piers between furniture bays. No loose props across the deck.
  if t==1 and z>0 and z<2:continue
  u=t*9.95
  box(u,z,1.079,.142,.834,.957,'poolIvory')
  box(t*9.872,z,1.128,.033,.758,.852,'poolNavy')
  # Ring of revolution in the Z/Y plane; curved segments share cross sections.
  for k in range(40):
   mesh=[];polys=[]
   for j in [k,k+1]:
    a=j*2*pi/40
    for h in range(8):
     b=h*pi/4;rr=.271+.053*cos(b)
     mesh.append(vertex(t*(9.768+.056*sin(b)),z+rr*cos(a),1.547+rr*sin(a)))
   for h in range(8):polys.append((h,8+h,8+(h+1)%8,(h+1)%8))
   batch('poolWhite' if (k+1)%10<3 else 'lifering',mesh,polys)
  for k in range(4):
   a=k*pi/2
   poly=[(t*9.763,z+.336*cos(a+j*pi/20),1.547+.336*sin(a+j*pi/20)) for j in range(11)]
   for p,q in zip(poly,poly[1:]):beam(p,q,.009,'poolIvory',5)
# A central strip light follows the warm white ceiling rhythm, clear of flags.
for j in range(7):
 z=-13.196+j*4.404
 for x in (-4.138,4.138):
  box(x,z,5.067,2.055,.202,.057,'venueTrim')
  box(x,z,5.055,1.981,.136,.014,'light')

group('PL8R · 泳池 · 连续密肋梁与下翻檐口')
for i in range(15):
 z=-15.41+2.202*i
 box(0,z,5.122,20.87,.415,.683,'snow');box(0,z+.221,5.269,16.37,.046,.052,'poolWall')
 for x in [-8.318,8.318]:
  cyl(x,z,5.061,.124,.08,'venueSteel',14);cyl(x,z,5.056,.096,.017,'light',14)
for s in (-1,1):
 box(s*9.006,0,4.844,2.345,32.62,.329,'poolWall')
 for j in range(24):cyl(8.456*s,-15.25+j*1.325,4.826,.064,.023,'light',12)
box(0,0,5.79,21,33,.14,'cream')


bpy.data.fonts.remove(font7)
