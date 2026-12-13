# Built in an isolated copy of campus.py globals by runpy.run_path.
import random as _ran8, json as _json8
_rng8=_ran8.Random(833827);rng=_rng8.uniform;pick=_rng8.choice
palette={'maple': 'd9b78d', 'maple2': 'd4af83', 'maple3': 'c9a57b', 'marine': '1b3454', 'pool': '579da7', 'water': '70b7bf', 'pad': '7b9cb6', 'sky': 'a1bbcd', 'light': 'f6f6f4', 'lamp': 'ecedeb', 'greenwall': '64694a', 'slate': '363941', 'cream': 'e9e6de', 'seat': 'eabd43', 'orchid': 'c83b39', 'courtAsh': 'e2ded7', 'courtBirch': 'dedad2', 'courtMilk': 'e6e2dc', 'courtWheat': 'dcd6cb', 'courtSeam': 'c1b9ad', 'whiteMark': 'f9f9f6', 'floorTrim': '8c7867', 'padIce': '839eba', 'padInk': '6a829b', 'chalk': 'e8e6e6', 'gymDaylight': 'e1e7eb', 'gymSkyglass': 'dde4e8', 'gymTransom': 'b4bfc8', 'frame': '434a54', 'vent': '253846', 'cable': '454954', 'rafter': '48484b', 'baffle': 'c7c4c0', 'baffleEdge': '999895', 'postBlue': '336185', 'postInk': '283d56', 'postBand': '648eaa', 'postSilver': 'b9c2c7', 'glassBoard': 'c2d0d3', 'hoopOrange': 'f16422', 'netCotton': 'eaece9', 'insignia': 'e21c2c', 'starGold': 'ffdf2a', 'venueFrost': 'c1d2dc', 'venueFrame': '53616a', 'venueMullion': '6b7882', 'venuePanel': 'dededa', 'venueStone': 'cbc9c1', 'venueTrim': 'a9aaa6', 'venueSteel': '9ba9ae', 'venueBlue': '486d84', 'venueOak': 'd2ac79', 'poolShell': '72acb3', 'poolDeck': 'cbc9bd', 'poolDrain': 'e2dfd1', 'poolLip': '2b393e', 'poolWall': 'a4b9b9', 'poolTile': 'bad3d1', 'poolDark': '3d6672', 'poolCap': 'dfebe7', 'lifering': 'd64d38', 'poolSeat': '7194b8', 'tealArch': '628f9b', 'barGlass': 'c0d6dc', 'barMetal': 'a0acae', 'canteenLamp': 'c2d0cd', 'warmOak': 'c48f62', 'readingSky': 'a8c7d2', 'archReveal': 'b8d1d7', 'shelfSeat': '456b7e', 'bookNavy': '324b65', 'bookBurgundy': 'a54b42', 'stemOak': 'a07953', 'stemDark': '775235', 'stemLight': 'cea374', 'stemSeat': 'bd9a74', 'stemSoil': '564839', 'archblue': 'a6cbd8', 'oak': 'cfaa7b', 'paper': 'f2f1ed', 'mint': '95b4a9', 'board': '285441', 'desk': '669fca', 'curtain': '425e88', 'ochre': 'd5a83e', 'peach': 'c5907b', 'ivory': 'efe7d7', 'talc': 'efeee9', 'skim': 'f7f6f1', 'vinyl': 'c5c1b9', 'vinylB': 'cac6bd', 'skirt': '99948a', 'putty': 'cfc5b6', 'fleece': 'cec4b6', 'sheet': 'ebeae5', 'silver': 'b5b8b6', 'rubber': '333538', 'vellum': 'd6d9d5', 'stile': '303638', 'sash': '717576', 'day': 'dce9f2', 'blind': '51769a', 'blind2': '648bb0', 'tray': '80b5d1', 'trim': '7cabbf', 'seatBlue': '61a3c6', 'binGray': 'a6a6a1', 'chalkGreen': '225446', 'chalkB': '224f43', 'bakelite': '1d2225', 'clockLight': 'edf8ff', 'yellowDoor': 'e8be39', 'sage': '3c7140', 'jade': '5a8942', 'tile': '9e9c94', 'level': 'cec7b6', 'cork': 'c0a688', 'felt': '536d8a', 'poly': 'aeb9bc', 'frameGray': 'd2d1cb', 'iron': '707e81', 'walnut': 'aa6f48', 'stoneGrey': 'b1b0a9', 'deskCover': '7997c2', 'deskHem': '5e81b0', 'deskPipe': 'c4d4e7', 'schoolTube': 'dbdcd7', 'schoolMetal': 'a8a9a2', 'lockerGrey': 'babbb7', 'lockerSeam': '838782', 'lockerRecess': '646763', 'lockerSide': 'a5a8a4', 'schoolSign': 'c52e2e', 'bronze': '96816b', 'chalkPad': 'e3e3cf', 'classScreen': 'd3e2ec', 'classTransom': 'c5d7dc', 'hallBlue': '6395ac', 'hallStone': 'd1cec4', 'hallFrost': 'b6d3d3', 'hallShade': '8ea9ad', 'hallGreen': '50bd89', 'potClay': '984f48', 'potDark': '413d3a', 'leafMid': '487d3f', 'leafDark': '2a5833', 'schoolGold': 'd4ac55', 'rosePaper': 'dfa395', 'titleOrange': 'db7741', 'ceilingFan': 'c0c7cb', 'classInk': '324459', 'pencil': 'd6b66e', 'schoolBag': '343e50', 'schoolBagB': '697489', 'bottle': '8cbdb6', 'satin': 'eeece7', 'fanShade': '858f9a', 'leafCard0': 'abc698', 'leafCard1': 'c8dbb8', 'leafCard2': '92b793', 'leafCard3': 'dfe4b8', 'bushCard0': 'aabf86', 'bushCard1': '89a978', 'bushCard2': 'ccdcac', 'bushCard3': 'd6dea1', 'bark': '7d6251', 'twig': '6f6143', 'mulch': '746350', 'petal': 'efe9d0', 'rustBloom': 'cb8067', 'skyboxGlass': '64879a', 'windowPanel': 'e5e5de', 'windowSlab': 'bdbdb8', 'windowPave': 'bec4bf', 'windowGreen': '39a37c', 'windowBlue': '3496ba', 'windowGold': 'd9ad3b', 'snow': 'ecece9', 'wall': 'dcdcd9', 'grey': 'a7adae', 'concrete': 'b7bab9', 'edge': '747b7e', 'ink': '242a2b', 'dark': '272d32', 'steel': '58616a', 'glass': '354451', 'glass2': '4b5b6a', 'glass3': '6a7e8c', 'lite': 'c0d1d9', 'stone': 'c7c2bb', 'pale': 'd9d5ce', 'cedar': '876a54', 'wood': 'aa7956', 'wood2': 'ca9f76', 'turq': '507383', 'teal': '427f7b', 'blue': '436d9b', 'yellow': 'd8bb44', 'archClad': 'e7e8e5'}
rooms8=[(4.5, -65, 5.485, -1.5707963267948966), (15.8, -65, 5.485, -1.5707963267948966), (22, -20.5, 5.485, -1.5707963267948966), (33.3, -20.5, 5.485, -1.5707963267948966), (4.5, -65, 9.485, -1.5707963267948966), (15.8, -65, 9.485, -1.5707963267948966), (22, -20.5, 9.485, -1.5707963267948966), (33.3, -20.5, 9.485, -1.5707963267948966)]
numbers8=[201, 202, 203, 204, 301, 302, 303, 304]
sourceIndex8=2
finish8=0.008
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

def auditoriumArc7(x,z,r,y0,top,d,m,inner,n=42):
 # Exact arc soffit. The outer perimeter and both faces share all edge samples.
 vs=[];fs=[];rev=[];inners=[];innerFaces=[]
 for i in range(n+1):
  a=i*pi/n;u=x+r*cos(a);h=y0+r*sin(a)
  vs.extend([vertex(u,z-d/2,h),vertex(u,z+d/2,h),vertex(u,z-d/2,top),vertex(u,z+d/2,top)])
  inners.extend([vertex(u,z-d/2,h),vertex(u,z+d/2,h)])
  if i:
   k=4*(i-1);l=2*(i-1)
   fs.extend([(k,k+4,k+6,k+2),(k+1,k+3,k+7,k+5),(k+2,k+6,k+7,k+3)])
   innerFaces.append((l,l+1,l+3,l+2))
 # The pillars close both vertical ends.
 batch(m,vs,fs);batch(inner,inners,innerFaces)
def ring7(x,z,h,r,width,t,m,n=56):
 vs=[];fs=[]
 for i in range(n):
  a=2*pi*i/n;c=cos(a);s=sin(a)
  for rr,y in [(r-width/2,h),(r+width/2,h),(r+width/2,h+t),(r-width/2,h+t)]:
   vs.append(vertex(x+rr*c,z-rr*s,y))
 for i in range(n):
  a=4*i;b=4*((i+1)%n)
  for k in range(4):fs.append((a+k,b+k,b+(k+1)%4,a+(k+1)%4))
 batch(m,vs,fs)
def fresh7(x,z,h,k=1):
 # Folded lancet leaves around a short woody stem, anchored in soil.
 for j in range(15):
  a=2.4*j+x*.52+z*.7;u=cos(a);v=sin(a);L=(.108+.078*cos(j*4.4)**2)*k;H=(.11+.10*sin(a*3.53)**2)*k
  mat=['green1','green2','green5','green2'][j%4]
  tip=(x+u*L,z+v*L,h+.58*H)
  mid=(x+u*L*.62,z+v*L*.62,h+H)
  r=.034*k;start=(x,z,h)
  for t in (-1,1):
   wing=(mid[0]+v*r*t,mid[1]-u*r*t,mid[2]-.031*k)
   batch(mat,[vertex(*p) for p in [start,mid,wing,tip]],[(0,1,2),(2,1,3)] if t>0 else [(0,2,1),(2,3,1)])

def chair(x,z,s,m):
 # Thin polypropylene shell, radiused shoulders and bent steel sled legs (#14).
 prism(roundrect(x,z,.455,.433,.076,3),.474,.031,m)
 pts=[(-.217,.487),(-.218,.796),(-.211,.832),(-.194,.855),(-.166,.867),(-.118,.873),(.118,.873),(.166,.867),(.194,.855),(.211,.832),(.218,.796),(.217,.487)]
 vs=[vertex(x+u,z+s*(.183+(h-.487)*.131-.026*(u/.217)**2+q),h) for q in [0,.024] for u,h in pts]
 n=len(pts);fs=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
 for i in range(n):fs.append((i,(i+1)%n,(i+1)%n+n,i+n))
 batch(m,vs,fs)
 for dx in [-.175,.175]:
  for k in [-1,1]:beam((x+dx,z+.207*k,.012),(x+dx*.899,z+.152*k,.475),.011,'dark',5)
  beam((x+dx,z-.208,.011),(x+dx,z+.208,.011),.011,'dark',5)
 beam((x-.163,z,.471),(x+.163,z,.471),.012,'dark',6)

rp=random.Random(717)
palette.update(talc='efeee9',skim='f7f6f1',vinyl='c5c1b9',vinylB='cac6bd',skirt='99948a',
 putty='cfc5b6',fleece='cec4b6',sheet='ebeae5',silver='b5b8b6',rubber='333538',vellum='d6d9d5',
 stile='303638',sash='717576',day='dce9f2',blind='6289aa',blind2='7093b7',tray='80b5d1',trim='7cabbf',
 seatBlue='6aabc9',binGray='a6a6a1',chalkGreen='215042',chalkB='234c43',bakelite='1d2225',
 clockLight='edf8ff',yellowDoor='eac144',sage='3c7140',jade='5a8942',tile='9e9c94',level='cec7b6',
 cork='c0a688',felt='536d8a',poly='aeb9bc',frameGray='d2d1cb',iron='707e81',walnut='aa6f48',
 stoneGrey='b1b0a9',deskCover='7e9ac6',deskHem='607fb4',deskPipe='c4d4e7',schoolTube='d8d8cf',
 schoolMetal='a8a9a2',lockerGrey='babbb7',lockerSeam='838782',lockerRecess='646763',lockerSide='a5a8a4',
 schoolSign='c52e2e',bronze='96816b',chalkPad='e3e3cf',classScreen='d3e2ec',classTransom='c5d7dc',
 hallBlue='6395ac',hallStone='d1cec4',hallFrost='b6d3d3',hallShade='8ea9ad',hallGreen='50bd89',
 potClay='984f48',potDark='413d3a',leafMid='487d3f',leafDark='2a5833',schoolGold='d4ac55',
 rosePaper='dfa395',titleOrange='db7741',ceilingFan='b9c2cb',classInk='324459',pencil='d6b66e',
 schoolBag='343e50',schoolBagB='697489',bottle='8cbdb6',satin='eeece7',fanShade='858f9a')
def quad7(points,m,flip=False):
 q=tuple(range(len(points)))
 batch(m,[vertex(*v) for v in points],[q[::-1] if flip else q])
def panel7(x,z0,z1,y0,y1,m,flip=False):
 quad7([(x,z0,y0),(x,z1,y0),(x,z1,y1),(x,z0,y1)],m,flip)
def wallpanel7(z,x0,x1,y0,y1,m,flip=False):
 quad7([(x0,z,y0),(x1,z,y0),(x1,z,y1),(x0,z,y1)],m,flip)
def soft7(x,z,h,w,d,t,r,m,n=3,b=.004):
 # Four perimeter lofts, with a real rolled edge rather than a dark hairline.
 b=min(b,t*.42,r*.8)
 vs=[];fs=[]
 for off,y in [(b,h),(0,h+b),(0,h+t-b),(b,h+t)]:
  p=roundrect(x,z,w-2*off,d-2*off,max(.0008,r-off),n)
  if area(p)>0:p=p[::-1]
  vs.extend(vertex(u,v,y) for u,v in p)
 k=len(p);fs=[tuple(reversed(range(k))),tuple(range(3*k,4*k))]
 for layer in range(3):
  for i in range(k):
   a=layer*k+i;d1=layer*k+(i+1)%k
   fs.append((a,d1,d1+k,a+k))
 batch(m,vs,fs)
def tube7(points,r,m,n=6):
 for a,b in zip(points,points[1:]):beam(a,b,r,m,n)
def vase7(x,z,y,k=1,tall=False):
 # Folded leaves follow arched midribs; no opaque 'spheres' passing through the pot.
 def frustum(y0,y1,r0,r1,m,n=12):
  vs=[];fs=[]
  for h,r in [(y0,r0),(y1,r1)]:vs.extend(vertex(x+k*r*cos(2*pi*i/n),z-k*r*sin(2*pi*i/n),y+k*h) for i in range(n))
  for i in range(n):fs.append((i,(i+1)%n,n+(i+1)%n,n+i))
  fs.append(tuple(range(n,2*n)));batch(m,vs,fs)
 pot='potDark' if tall else 'potClay'
 frustum(0,.145,.069,.095,pot);frustum(.134,.155,.099,.102,pot);frustum(.155,.157,.089,.089,'soil')
 if tall:
  for a in [0,2.4,4.8]:beam((x,z,y+.15*k),(x+.035*k*cos(a),z+.035*k*sin(a),y+.56*k),.009*k,'bark',6)
 for i in range(29 if tall else 18):
  a=i*2.39996+rp.random()*.33;u=cos(a);v=sin(a)
  h=(rp.uniform(.24,.57) if tall else .153)+rp.random()*.028
  length=rp.uniform(.115,.215)
  reach=length*(.78 if tall else 1)
  rise=rp.uniform(.095,.21) if not tall else rp.uniform(.095,.214)
  w=rp.uniform(.026,.048)*(.73 if tall else 1)
  t0=rp.uniform(.006,.034);bend=rp.uniform(-.04,.04)
  def tip(t,j=0):
   r=t0+reach*t;trans=bend*t*t+j*w*(max(.02,sin(t*pi)))**.7
   a1=x+k*(u*r-v*trans);b1=z+k*(v*r+u*trans)
   hh=y+k*(h+rise*(1.55*t-.84*t*t)-(.045 if tall else .085)*t**3-.017*abs(j)*sin(pi*t))
   return (a1,b1,hh)
  m=rp.choice(['leafMid','leafDark','sage','jade'])
  if not tall:beam((x,z,y+.155*k),tip(.27),.0027*k,'sage',4)
  for t,t2 in [(.03,.5),(.5,1)]:
   for j in (-1,1):quad7([tip(t),tip(t,j),tip(t2,j),tip(t2)],m,j<0)
# Chinese lettering is tessellated into the corresponding IN6 material batch, not an HTML overlay.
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
group('CL8H · 01 教室 · 连续楼板及两侧墙裙')
# The terrazzo continues through the two door openings at y=.050 with no hidden step.
# Structural floor, corridor and stair are supplied once by the shell.
box(.0215,0,.0426,8.445,11.08,.0012,'tile')
for j in range(14):
 for i in range(11):
  box(-4.29+(i+.5)*8.535/11,-5.2+.8*j,.044,8.535/11-.0018,.798,.006,'vinylB' if (i+3*j)%11 else 'vinyl')
for s in (-1,1):
 box(-.065,s*5.5625,.045,8.624,.175,3.595,'talc')
 box(-.045,s*5.463,.05,8.33,.024,1.25,'fleece')
 box(-.045,s*5.445,.05,8.33,.024,.092,'skirt')
 box(-.045,s*5.444,1.289,8.33,.029,.024,'sheet')
 box(-.06,s*5.338,3.26,8.46,.298,.38,'talc')
box(-4.29,0,.05,.174,10.95,.891,'putty');box(-4.29,0,3.115,.174,10.95,.525,'talc')
box(-4.184,0,.05,.051,10.95,.1,'skirt')
box(-4.135,0,3.145,.37,10.95,.492,'talc')
for z,w in [(-5.15,.65),(-1.725,.70),(1.725,.70),(5.15,.65)]:
 box(-4.195,z,.05,.365,w,3.586,'talc')
 box(-4.002,z,.05,.025,w,1.25,'fleece');box(-3.985,z,.05,.019,w,.095,'skirt')
for z in [-1.725,1.725]:
 for y in [2.05,2.47]:
  box(-3.986,z,y,.032,.153,.083,'sheet')
  for k in [-1,1]:box(-3.969,z+.032*k,y+.019,.012,.025,.042,'sash')
group('CL8H · 02 三跨钢窗 · 褶帘与窗台')
def drape7(z,s,width,mode):
 # Continuous gathered fabric, tied or loose depending on the bay.
 n=30;profile=[(3.119,1,.005),(2.65,.97,.014),(1.73,.87,.039),(1.12,.58 if mode else 1.05,.143),(.994 if mode else .677,.98 if mode else 1.07,.146 if mode else .157)]
 vs=[];fs=[]
 for j,(y,mult,outward) in enumerate(profile):
  for i in range(n+1):
   t=i/n;u=(t-.5)*width*mult;zz=z+s*(u+.16*width*(j==4 and mode))
   f=sin(t*12*pi+.15*j+.17*sin(17*t));xx=-4.074+outward+.033*f+.007*sin(t*24*pi+j*.3)
   vs.append(vertex(xx,zz,y+(.016*f if j==4 else 0)))
   if j and i:
    a=(j-1)*(n+1)+i-1;face=(a,a+1,a+n+2,a+n+1)
    fs.append(face if s>0 else face[::-1])
 batch('blind2' if width>.39 else 'blind',vs,fs)
 if mode:box(-3.902,z,1.119,.043,width*.64,.043,'blind')
for j,z in enumerate([-3.45,0,3.45]):
 box(-4.196,z,.908,.398,2.772,.052,'skim')
 panel7(-4.295,z-1.378,z+1.378,.952,3.121,'day',True)
 for dz in (-1.347,-.655,.675,1.347):
  box(-4.235,z+dz,.946,.10,.053,2.166,'stile')
 for y in [.951,2.487,3.066]:box(-4.234,z,y,.106,2.745,.06,'stile')
 box(-4.189,z-.015,1.004,.067,.039,1.487,'stile')
 for side in (-1,1):
  q=z+side*.671
  for y in [1.01,2.435]:box(-4.181,q,y,.061,1.297,.038,'sash')
  box(-4.135,q-side*.557,1.60,.041,.035,.148,'sash')
  box(-4.112,q-side*.557,1.717,.046,.035,.041,'silver')
 box(-4.073,z,3.118,.085,2.754,.048,'sheet')
 for k in (-1,1):
  width=[(.42,.33),(.31,.39),(.325,.48)][j][int(k>0)]
  drape7(z+k*(1.357-width/2),k,width,(j==1 or j==2 and k<0))
# Two real walk-through openings and recognisable transoms. No guardrail in an enclosed corridor.
group('CL8H · 03 前后门 · 高窗与双面执手')
for a,b in [(-5.65,-4.46),(-3.04,3.42),(4.84,5.65)]:
 z=(a+b)*.5;d=b-a
 box(4.25,z,.05,.164,d,3.59,'talc');box(4.342,z,.05,.022,d,1.195,'fleece')
 box(4.36,z,.05,.019,d,.108,'skirt');box(4.358,z,1.234,.021,d,.026,'sheet')
 a=max(-5.475,a);b=min(5.475,b)
 if b>a:
  z=(a+b)*.5;d=b-a
  box(4.157,z,.05,.022,d,1.25,'fleece');box(4.142,z,.05,.019,d,.103,'skirt')
  box(4.139,z,1.296,.025,d,.022,'sheet')
for z,sign in [(-3.75,-1),(4.13,1)]:
 box(4.25,z,2.891,.164,1.42,.749,'talc')
 for t in (-1,1):
  box(4.25,z+t*.669,.05,.221,.082,2.842,'sheet')
  box(4.249,z+t*.631,.05,.064,.021,2.224,'frameGray')
 for y in [2.223,2.831]:box(4.25,z,y,.221,1.292,.067,'sheet')
 panel7(4.256,z-.644,z+.644,2.279,2.836,'classTransom')
 # An open leaf with a genuinely cut vision panel, painted return and hinges.
 leaf=z+sign*.614
 for x,w in [(4.458,.229),(5.426,.229)]:box(x,leaf,.062,w,.052,2.143,'sheet')
 for bottom,ht in [(.062,1.104),(1.966,.239)]:box(4.942,leaf,bottom,.744,.052,ht,'sheet')
 for x in [4.578,5.306]:box(x,leaf,1.162,.029,.065,.814,'silver')
 for y in [1.166,1.949]:box(4.942,leaf,y,.744,.065,.025,'silver')
 wallpanel7(leaf,4.584,5.30,1.185,1.962,'classTransom')
 for q in (-1,1):
  box(5.427,leaf+.033*q,.942,.054,.027,.152,'silver')
  beam((5.427,leaf+.034*q,1.035),(5.427,leaf+.09*q,1.035),.016,'silver',8)
  beam((5.427,leaf+.09*q,1.035),(5.289,leaf+.09*q,1.035),.015,'silver',8)
 for h in [.28,1.09,1.9]:cyl(4.346,leaf,.017+h,.018,.115,'silver',8)
 # Projecting enamel plaque above the swing, kept clear of the player.
 box(4.548,z+sign*.794,2.431,.436,.046,.157,'felt')
 box(4.549,z+sign*.794,2.461,.392,.052,.099,'sheet')
 box(4.369,z+sign*.794,2.415,.046,.076,.204,'sash')
 # CL8S supplies independent room numbers on both faces of each plaque.
for z in (-2.81,3.174):
 box(4.13,z,1.384,.039,.356,.555,'sheet');box(4.104,z,1.878,.013,.34,.046,'titleOrange')
 for k in range(7):box(4.105,z,1.451+.053*k,.011,.219+.022*(k%3),.008,'silver')
 box(4.109,z,1.066,.057,.113,.116,'sheet')
 for k in [-1,1]:box(4.076,z+k*.022,1.086,.016,.04,.076,'frameGray')
group('CL8H · 04 教学前墙 · 左屏右板与电教柜')
# Photos #0113 and #0717 show a large display on the left and a sliding panel on the right.
cx=-.16
box(cx,-5.373,1.011,4.916,.159,1.421,'bronze')
box(cx,-5.274,1.058,4.837,.05,1.328,'bakelite')
box(cx-1.171,-5.237,1.111,2.236,.026,1.24,'classScreen')
for x in [cx-2.343,cx-.021]:box(x,-5.23,1.065,.06,.05,1.311,'stile')
box(cx-1.18,-5.225,1.075,2.312,.06,.032,'silver')
for j in range(6):box(cx-.174-.035*j,-5.189,1.087,.011,.017,.008,'bakelite')
box(cx+1.195,-5.202,1.062,2.395,.065,1.323,'chalkGreen')
for x in (cx+.016,cx+2.376):box(x,-5.161,1.056,.041,.043,1.328,'bronze')
for h in [1.017,2.381]:box(cx,-5.206,h,4.905,.149,.049,'bronze')
box(cx,-5.153,1.004,4.914,.17,.034,'silver')
for x in [.112,.247,1.752,1.943]:box(x,-5.107,1.038,.083,.018,.012,'chalkPad',.08)
box(1.34,-5.113,1.038,.151,.077,.036,'felt')
# A neutral geometry sketch, not a captured class roll, portrait or third-party screen texture.
box(cx-1.171,-5.219,2.239,2.213,.009,.083,'felt')
for j in range(4):box(cx-2.181+.057*j,-5.209,2.269,.024,.005,.024,'sheet')
glyph7('∠C = 90°',-1.934,-5.202,1.729,.466,.075,'felt',depth=.002)
glyph7('3² + 4² = 5²',-1.876,-5.202,1.562,.584,.069,'classInk',depth=.002)
for x in [cx-2.171,cx-2.062,cx-1.953,cx-1.844]:box(x,-5.213,1.188,.084,.007,.034,'hallShade')
def frontStroke(points,z,r,m):
 tube7([(x,z,h) for x,h in points],r,m,5)
frontStroke([(-1.265,1.422),(-.468,1.422),(-.468,2.043),(-1.265,1.422)],-5.205,.008,'felt')
frontStroke([(-.568,1.422),(-.568,1.51),(-.468,1.51)],-5.205,.006,'titleOrange')
glyph7('直角三角形',-1.877,-5.202,1.946,.596,.102,'classInk',depth=.002)
glyph7('a² + b² = c²',.854,-5.16,2.036,.99,.117,'chalkPad',depth=.002)
frontStroke([(.586,1.361),(1.429,1.361),(1.429,1.841),(.586,1.361)],-5.16,.0055,'chalkPad')
frontStroke([(1.354,1.361),(1.354,1.436),(1.429,1.436)],-5.161,.005,'chalkPad')
for letter,xx,yy in [('A',.513,1.338),('B',1.482,1.863),('C',1.492,1.337)]:
 glyph7(letter,xx,-5.158,yy,.043,.055,'chalkPad',depth=.002)
# Actual wall lettering and the five stars above the board, in the same material space as the room.
group('CL8H · 05 前后墙 · 照片所见立体字与班级展示')
glyph7('好好学习',cx-1.259,-5.459,2.746,1.708,.337,'schoolSign',depth=.026)
glyph7('天天向上',cx+1.259,-5.459,2.746,1.708,.337,'schoolSign',depth=.026)
box(cx,-5.452,2.541,.612,.037,.408,'insignia')
for u,v,r in [(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]:
 unit=.612/30;xx=cx+(u-15)*unit;yy=2.949-v*unit;rot=0 if r==3 else atan2(5-u,v-5)
 vs=[vertex(xx,-5.43,yy)]
 for j in range(10):
  a=rot+j*pi/5;rr=r*unit*(1 if j%2==0 else .381966)
  vs.append(vertex(xx+rr*sin(a),-5.43,yy+rr*cos(a)))
 batch('starGold',vs,[(0,1+(j+1)%10,1+j) for j in range(10)])
box(.003,5.406,1.065,4.537,.101,1.383,'bronze')
box(.003,5.343,1.09,4.485,.033,1.33,'chalkB')
box(.003,5.321,1.057,4.532,.068,.025,'silver')
glyph7('有德性  会合作  敢担当  善创新',0,5.461,2.702,4.231,.274,'schoolSign',angle=pi,depth=.024)
# Rear board shown in its cleaner July state; the winter board had a thematic chalk composition.
def notice7(x,z,h,w,d,barColor,face=1,mode=0):
 box(x,z,h,w,.039,d,'sheet')
 box(x,z+.023*face,h+d-.087,w-.018,.013,.077,barColor)
 if mode==1:
  for i in range(8):
   a=w*.808-i*w*.091;b=a*.93
   for t in (-1,1):
    box(x,z+.03*face,h+d*.61+t*b*.5,a,.006,.005,'jade')
    box(x+t*a*.5,z+.03*face,h+d*.61-b*.5,.005,.006,b,'jade')
  for j in range(4):box(x,z+.03*face,h+d*.099+.042*j,w*.61,.007,.009,'iron')
 else:
  for t in (-1,1):
   for k in range(2):
    xx=x+t*w*.218;yy=h+d*(.098+.403*k)
    box(xx,z+.025*face,yy,w*.389,.008,d*.346,'paper' if k else 'vellum')
    for i in range(4):
     box(xx,z+.031*face,yy+d*(.068+.047*i),w*rp.uniform(.205,.315),.005,.008,'silver' if i!=3 else barColor)
notice7(-3.403,-5.414,1.291,1.097,1.007,'titleOrange')
notice7(-3.019,5.412,1.164,1.201,1.169,'titleOrange',-1)
notice7(2.852,5.412,1.196,.929,1.049,'felt',-1)
notice7(3.687,5.412,1.413,.611,.903,'jade',-1,1)
for i in range(5):
 for j in range(3):
  x=-3.827+.193*i+.018*(j%2);y=.762+j*.146
  box(x,-5.422,y,.161,.012,.115,'rosePaper')
  for k in [0,1]:box(x,-5.413,y+.042+.023*k,.106,.007,.005,'walnut')
group('CL8H · 06 讲台 · 台阶收口与音视频设备')
box(-.19,-4.718,.05,5.362,1.417,.116,'stoneGrey')
box(-.19,-4.718,.166,5.386,1.446,.021,'skim')
box(-.19,-3.999,.16,5.392,.021,.029,'silver')
box(-.633,-4.342,.187,1.182,.549,.646,'frameGray')
box(-.633,-4.342,.833,1.231,.575,.215,'satin')
box(-.633,-4.342,1.048,1.287,.61,.036,'walnut')
box(-.633,-4.041,.878,1.176,.022,.122,'fleece')
box(-.633,-4.048,.809,1.192,.034,.024,'walnut')
for k in range(5):box(-.633,-4.054,.431+k*.032,.716,.019,.009,'schoolMetal')
for x in [-1.254,-.012]:
 box(x,-4.342,1.084,.039,.599,.055,'walnut')
box(-.71,-4.306,1.084,.31,.224,.006,'paper',.04)
cyl(-1.054,-4.304,1.084,.042,.158,'schoolSign',14);cyl(-1.054,-4.304,1.242,.044,.012,'silver',14)
for x in [-2.891,2.561]:
 box(x,-5.359,2.473,.222,.217,.338,'sheet' if x<0 else 'bakelite')
 for k in range(8):box(x,-5.245,2.505+.034*k,.171,.014,.008,'frameGray' if x<0 else 'sash')
box(2.7,-5.364,2.119,.583,.093,.232,'bakelite')
glyph7('12:32',2.699,-5.31,2.232,.473,.132,'clockLight',depth=.004)
# Fold-down document camera and a curved power lead visible at the left end in #0664.
box(-2.751,-5.344,1.133,.244,.139,.453,'frameGray')
box(-2.752,-5.264,1.176,.205,.037,.369,'sheet')
box(-2.75,-5.151,1.134,.249,.294,.024,'sheet')
box(-2.75,-5.168,1.512,.047,.267,.031,'sheet')
cyl(-2.749,-5.049,1.49,.024,.026,'sash',9)
lead=[(-2.748+.374*i/16,-5.29+.034*sin(i*pi/16),1.143-.305*sin(i*pi/16)-.068*i/16) for i in range(17)]
tube7(lead,.005,'bakelite',5)
for x in [3.209,3.597]:
 chars='入座即学' if x<3.5 else '入班即静'
 for j,ch in enumerate(chars):glyph7(ch,x,-5.458,2.924-.207*j,.149,.164,'schoolSign' if j==3 else 'classInk',depth=.01)
# #0107 at 00:14: four two-character calligraphic wall decals above the lockers.
scriptFont7=campus_font('simkai.ttf')
for j,txt in enumerate(['勤奋','拼搏','收获','理想']):
 zz=-1.096+j*.857
 glyph7(txt[0],4.156,zz,2.627,.134,.135,'schoolSign',angle=pi/2,depth=.005,font=scriptFont7)
 glyph7(txt[1],4.156,zz,2.311,.128,.136,'classInk',angle=pi/2,depth=.005,font=scriptFont7)
 vs=[];fs=[]
 for i in range(29):
  a=-pi*.507+i*pi*1.866/28
  r=.124+.003*sin(a*4);th=.004+.027*(.5-.5*cos(2*pi*i/28))**.7
  for d in [0,th]:vs.append(vertex(4.158,zz+(r-d)*cos(a),2.622+(r-d)*sin(a)))
  if i:fs.append((2*i-2,2*i-1,2*i+1,2*i))
 batch('classInk',vs,fs)
bpy.data.fonts.remove(scriptFont7)
for k in (-1,1):
 z=5.302*k;x=-3.52 if k==1 else -3.65
 box(x,z,2.656,.948,.31,.325,'skim')
 box(x,z-.155*k,2.685,.867,.023,.055,'sash')
 box(x,z-.168*k,2.727,.871,.021,.022,'frameGray')
 box(x+.327,z-.165*k,2.866,.095,.024,.019,'hallShade')
 tube7([(x-.477,z,2.754),(-4.092,z,2.754),(-4.092,z,1.986)],.018,'putty')
def shelf7(x,z,w=.816):
 box(x,z-.171,.05,w,.027,1.579,'stoneGrey')
 for t in [-1,1]:box(x+t*(w/2-.012),z,.05,.024,.374,1.613,'sheet')
 for k in range(5):
  yy=.05+k*.397;box(x,z,yy,w-.032,.373,.025,'sheet')
  if k==4:continue
  for j in range(13):
   if rp.random()<.1:continue
   xx=x+(j-6)*.055;ht=rp.uniform(.216,.329);m=rp.choice(['felt','walnut','leafDark','paper','schoolSign','ochre','sage'])
   box(xx,z+.041,yy+.026,.05,.238,ht,m)
   box(xx,z+.163,yy+.078,.037,.009,.024,'sheet')
shelf7(3.382,-5.227)
box(3.418,-5.268,1.667,.616,.067,.312,'walnut')
box(3.418,-5.225,1.683,.581,.023,.276,'schoolGold')
vase7(3.157,-5.118,1.664,.73)
group('CL8H · 07 四层黄灰柜 · 绿植与清洁区')
def doorTag7(z,y,num):
 # Narrow three-digit stencils like 001 / 005 / 009 in #0107 — no names or pupil information.
 segments=['abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg']
 for j,digit in enumerate('%03d'%num):
  c=z+(j-1)*.015
  for kind,(u,v,w,h) in enumerate([(0,.009,.010,.0017),(.005,.0045,.0017,.009),(.005,-.0045,.0017,.009),(0,-.009,.010,.0017),(-.005,-.0045,.0017,.009),(-.005,.0045,.0017,.009),(0,0,.01,.0017)]):
   if 'abcdefg'[kind] in segments[int(digit)]:panel7(-.216,c+u-w/2,c+u+w/2,y+v-h/2,y+v+h/2,'sash')
def lockers7(x,z,cols,rows,rot=0,offset=0):
 old=T;xx,zz=pt(x,z);loc(xx,zz,rot)
 # Grey returns and individually recessed, alternating yellow fronts. In the new images the
 # doors are wider than high and stacked four high; the V5 procurement orientation is not assumed.
 pitch=.398;unit=.312;w=pitch*cols
 box(0,0,.05,.324,w,.066,'lockerSeam')
 box(0,0,.116,.363,w,unit*rows,'lockerSide')
 for i in range(cols):
  q=(i-(cols-1)/2)*pitch
  for j in range(rows):
   y=.117+j*unit
   box(-.192,q,y+.005,.023,.391,.302,'yellowDoor' if (i+j)%2==0 else 'lockerGrey')
   box(-.206,q-.126,y+.113,.011,.053,.091,'schoolMetal')
   box(-.214,q-.127,y+.119,.009,.023,.08,'lockerRecess')
   box(-.207,q+.117,y+.245,.009,.079,.034,'sheet')
   doorTag7(q+.117,y+.262,offset+i*rows+rows-j)
 top=.116+rows*unit
 box(-.008,0,top,.384,w+.02,.024,'binGray')
 for j in (range(cols-1) if cols>4 else [0]):
  q=(j-(cols-1)*.5)*pitch+.084
  vase7(-.021,q,top+.025,rp.uniform(.88,1.13))
 loc(*old)
lockers7(3.949,.924,8,4)
for s in [-1,1]:lockers7(-3.819,1.723*s,2,3,pi,32+(s+1)*3)
# Maintenance bay from #0107, #0114 and #0738 on the classroom side, not across the doorway.
box(3.987,-1.668,.05,.299,.796,.599,'frameGray')
box(3.825,-1.668,.073,.034,.774,.554,'sheet')
box(3.985,-1.668,.649,.341,.817,.027,'skim')
for j,z in enumerate([-1.916,-1.678,-1.426]):
 cyl(3.948,z,.676,.057,.18,['bottle','yellowDoor','teal'][j],10)
 cyl(3.948,z,.856,.031,.041,'sash',8)
 beam((3.948,z,.895),(3.89,z,.895),.009,'sash')
for j,z in enumerate([-2.414,-2.221,-.923]):
 beam((3.748,z,.121),(4.059,z,1.607+.09*j),.013,'silver',8)
 box(3.759,z,.055,.164,.104,.074,'sash')
 box(4.104,z,1.501,.171,.068,.049,'sheet')
# The rear water dispenser and blue stool are inside the wall return and clear of the rear door.
box(3.632,5.181,.05,.375,.396,1.094,'frameGray')
box(3.632,4.974,.512,.317,.043,.466,'sash')
box(3.632,4.917,.5,.307,.175,.032,'silver')
for xx in [3.561,3.699]:box(xx,4.932,.894,.04,.07,.084,'sheet')
group('CL8H · 08 座椅 · 开槽曲面与套管脚')
def chair7(x,z):
 # Continuous double-curved seat back: three staggered banks of five real slots.
 # Central dip, moulded rear ribs, thin vent reveals. No black texture strips.
 q=z
 soft7(x,q,.467,.402,.377,.033,.056,'seatBlue',3,.009)
 xs=[-.196,-.158,-.058,-.05,.05,.058,.158,.196]
 ys=[0,.039,.046,.083,.09,.127,.134,.171,.178,.215,.222,.266]
 def pt7(u,v,back=0):
  vv=v
  if .01<v<.25 and abs(u)<.053:vv-=.011
  if v>.24:
   vv+=.022*math.exp(-((abs(u)-.067)/.056)**2)-.011*(abs(u)/.2)**4-.018*math.exp(-(u/.039)**2)
  return vertex(x+u*(.943+v*.209),q+.192+v*.154-.039*(abs(u)/.196)**2+back,.613+vv)
 glen=len(xs);n=len(xs)*len(ys);vs=[pt7(u,v,b) for b in [0,.012] for v in ys for u in xs];faces=[]
 def solid(i,j):return 0<=i<len(xs)-1 and 0<=j<len(ys)-1 and not(i in [1,3,5] and j%2==1)
 for i in range(len(xs)-1):
  for j in range(len(ys)-1):
   if not solid(i,j):continue
   a=j*glen+i;b=a+1;c=b+glen;d=a+glen
   faces.extend([(a,d,c,b),(a+n,b+n,c+n,d+n)])
   for u,v,ii,jj in [(a,b,i,j-1),(b,c,i+1,j),(c,d,i,j+1),(d,a,i-1,j)]:
    if not solid(ii,jj):faces.append((u,v,v+n,u+n))
 batch('seatBlue',vs,faces)
 for t in (-1,1):
  xx=x+t*.151
  beam((xx,q-.159,.081),(xx,q+.158,.081),.017,'schoolTube',7)
  for j in [-1,1]:
   box(xx,q+.159*j,.05,.047,.065,.044,'rubber')
  beam((xx,q,.083),(xx,q,.46),.02,'schoolTube',8)
  beam((xx,q-.143,.454),(xx,q+.136,.454),.018,'schoolTube',7)
  tube7([(xx,q+.132,.454),(xx,q+.183,.52),(xx,q+.185,.639),(xx,q+.196,.77)],.014,'schoolTube',7)
  beam((xx,q+.174,.623),(xx,q+.204,.813),.019,'seatBlue',7)
 beam((x-.162,q,.15),(x+.162,q,.15),.011,'schoolTube',6)
def cloth7(x,z):
 # Fitted waterproof blue cover with a rounded piping seam and a gathered, irregular hem.
 soft7(x,z,.767,.651,.453,.033,.046,'deskCover',3,.008)
 p=roundrect(x,z,.651,.453,.046,3);p2=roundrect(x,z,.635,.437,.042,3)
 vs=[vertex(u,v,.8012) for u,v in p]+[vertex(u,v,.8012) for u,v in p2];n=len(p)
 batch('deskPipe',vs,[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)])
 # Even spacing around the corners avoids the 'sheet-metal' look of square skirts.
 frame=[];length=0
 for a,b in zip(p,p[1:]+p[:1]):
  dx,dz=b[0]-a[0],b[1]-a[1];L=hypot(dx,dz);k=max(1,round(L/.024))
  for i in range(k):
   t=i/k;frame.append((a[0]+dx*t,a[1]+dz*t,length+t*L,dz/L,-dx/L))
  length+=L
 n=len(frame);vs=[];fs=[];phase=rp.uniform(0,6.28)
 for j in [0,1,2]:
  for i,(u,v,s,nx,nz) in enumerate(frame):
   wave=sin(s*2*pi*23/length+phase+.9*j)+.35*cos(s*2*pi*17/length+phase)
   d=[.001,.004,.008][j]+[.001,.006,.011][j]*wave
   # Paired desks have a fitted side: reduce side flare to keep the folds apart.
   xx=u+nx*d*.54;zz=v+nz*d
   yy=[.779,.735,.692][j]+[.001,.003,.006][j]*wave
   vs.append(vertex(xx,zz,yy))
   if j:
    a=(j-1)*n+i;b=(j-1)*n+(i+1)%n;fs.append((a,a+n,b+n,b))
 batch('deskHem',vs,fs)
def desk7(x,z,ix):
 if ix%10 in [2,9]:soft7(x,z,.768,.65,.45,.032,.041,'desk',3,.007)
 else:cloth7(x,z)
 # Hollow tray, light enamel pedestal and black rubber end caps; all contact the floor.
 box(x,z,.651,.568,.365,.017,'tray');box(x,z-.177,.652,.565,.021,.118,'tray')
 for t in (-1,1):
  xx=x+t*.269
  box(xx,z,.658,.024,.363,.111,'tray')
  beam((xx,z-.187,.078),(xx,z+.187,.078),.018,'schoolTube',7)
  for k in (-1,1):box(xx,z+.181*k,.05,.052,.056,.044,'rubber')
  beam((xx,z,.078),(xx,z,.407),.021,'schoolTube',7)
  beam((xx,z,.405),(xx,z,.657),.017,'schoolMetal',7)
  cyl(xx,z,.379,.024,.023,'rubber',7)
  beam((xx,z-.167,.642),(xx,z+.164,.642),.016,'schoolTube',7)
 beam((x-.27,z-.006,.166),(x+.27,z-.006,.166),.013,'schoolTube',6)
 if ix%4!=0:
  box(x+.021,z+.013,.669,.378,.316,.038,'paper')
  box(x+.021,z+.013,.707,.383,.32,.006,'felt' if ix%3 else 'sage')
 if ix%5 in [0,1]:
  for j in range(1+int(ix%4==0)):
   xx=x+rp.uniform(-.13,.084);zz=z+rp.uniform(-.038,.036);a=rp.uniform(-.24,.185);y=.802+.021*j
   box(xx,zz,y,.196,.26,.018,'paper',a)
   box(xx,zz,y+.018,.199,.264,.003,rp.choice(['felt','sage','paper','rosePaper','ochre']),a)
   box(xx,zz,y+.021,.121,.037,.002,'sheet',a)
 if ix in (3,11,18,27,32,40):
  bx=x+(.24 if ix%2 else -.235);bz=z-.125;bh=.172+.013*(ix%5)
  cyl(bx,bz,.802,.036,bh,['bottle','sheet','felt','bottle','schoolMetal'][ix%5],12)
  cyl(bx,bz,.802+bh,.037,.035,'sash',12)
 if ix%4 in (1,2):beam((x-.232,z-.068,.807),(x-.141,z+.043,.807),.0042,'pencil' if ix%2 else 'classInk',6)
 if ix%7==2:
  u=x+.196;v=z+.259
  soft7(u,v,.052,.184,.133,.341,.041,'schoolBag',2,.009)
  soft7(u,v+.068,.077,.156,.048,.193,.021,'schoolBagB',2,.007)
  tube7([(u-.041,v,.381),(u-.025,v,.432),(u+.027,v,.432),(u+.04,v,.381)],.008,'schoolBag',5)
# The aisle centre remains at local X=1.13. The two side aisles are also walkable.
for j in range(7):
 for b in [-1,0,1]:
  z=-2.55+.961*j+rp.uniform(-.018,.018)
  for a in [-1,1]:
   x=b*2.31+.34*a+rp.uniform(-.002,.002);ix=6*j+2*(b+1)+int(a>0)
   desk7(x,z,ix);chair7(x+rp.uniform(-.042,.042),z+.429+rp.uniform(-.042,.039))
group('CL8H · 09 机电 · 悬吊灯盘与三叶风扇')
box(-.0225,0,3.64,8.709,11.3,.0417,'talc')
# Four three-blade fans in the channels between the suspended classroom lights.
for j in range(3):
 for x in [-2.887,0,2.868]:
  z=-3.12+j*3.22
  box(x,z,3.159,.318,1.269,.045,'schoolMetal')
  box(x,z,3.151,.289,1.239,.019,'light')
  for t in [-1,1]:
   beam((x,z+.505*t,3.197),(x,z+.505*t,3.641),.004,'silver',5)
   cyl(x,z+.505*t,3.625,.023,.016,'frameGray',8)
for x in [-1.419,1.407]:
 for z in [-1.655,1.628]:
  cyl(x,z,3.592,.061,.048,'skirt',12);cyl(x,z,3.256,.015,.353,'schoolMetal',8)
  cyl(x,z,3.211,.057,.093,'ceilingFan',12);cyl(x,z,3.161,.108,.068,'ceilingFan',16)
  cyl(x,z,3.151,.082,.012,'fanShade',12);ell(x,z,3.152,.064,.064,.024,'ceilingFan',12,5)
  ang=rp.random()*2*pi
  for k in range(3):
   a=ang+k*2*pi/3;c=cos(a);s=sin(a)
   pts=[(.067,-.026),(.145,-.043),(.584,-.054),(.608,-.04),(.608,.051),(.589,.072),(.175,.055),(.067,.029)]
   prism([(x+u*c-v*s,z+u*s+v*c) for u,v in pts],3.181,.012,'ceilingFan')
for k in [-1,1]:
 x=-.16+1.057*k;z=-4.814
 box(x,z,3.003,2.087,.092,.083,'frameGray')
 box(x,z,2.992,2.054,.069,.02,'light')
 for t in (-1,1):beam((x+t*.804,z,3.071),(x+t*.804,z,3.633),.005,'silver')
for x in [-1.42,1.42]:
 for z in [-3.81,0,3.81]:
  box(x,z,3.606,.071,1.028,.035,'frameGray')
for z in (-3.93,-.85,2.36):cyl(.874,z,3.597,.068,.044,'skim',12)
# Three window bays: no "view card", sky cuboid or synthetic layer behind the glazing.
group('CL8H · 12 窗外 · 凹口铝框和滴水边')
for s in (-1,1):
 # Continue the outer return all the way to the cross-wall. This avoids a hairline
 # through the exterior at the junction of two adjacent classroom instances.
 box(-4.248,5.5625*s,.043,.258,.175,3.597,'talc')
for j,q in enumerate([-3.45,0,3.45]):
 for off in (-1.372,-.664,.665,1.372):
  box(-4.308,q+off,.939,.071,.059,2.188,'stile')
 for y in [.947,2.491,3.072]:
  box(-4.309,q,y,.076,2.754,.059,'stile')
 box(-4.344,q,.896,.064,2.80,.066,'frameGray')
 box(-4.329,q,3.111,.096,2.789,.068,'sash')
for q,d in ((-5.238,.824),(-1.725,.698),(1.725,.698),(5.238,.824)):
 box(-4.365,q,.0419,.024,d,3.5981,'archClad')
for h,t in ((.0419,.872),(3.139,.501)):
 box(-4.364,0,h,.024,11.30,t,'archClad')
# The opaque wall, frame and projecting sill map to the same exterior datum.
# Keep all interior furniture full size; only the rear reveal is shallower.

palette.update(maple='d9b78d',maple2='d4af83',maple3='c9a57b',marine='1b3454',pool='579da7',water='70b7bf',pad='7b9cb6',sky='a1bbcd',light='f6f6f4',lamp='ecedeb',greenwall='64694a',slate='363941',cream='e9e6de',seat='eabd43',orchid='c83b39',courtAsh='e2ded7',courtBirch='dedad2',courtMilk='e6e2dc',courtWheat='dcd6cb',courtSeam='c1b9ad',whiteMark='f9f9f6',floorTrim='8c7867',padIce='839eba',padInk='6a829b',chalk='e8e6e6',gymDaylight='e1e7eb',gymSkyglass='dde4e8',gymTransom='b4bfc8',frame='434a54',vent='253846',cable='454954',rafter='48484b',baffle='c7c4c0',baffleEdge='999895',postBlue='336185',postInk='283d56',postBand='648eaa',postSilver='b9c2c7',glassBoard='c2d0d3',hoopOrange='f16422',netCotton='eaece9',insignia='e21c2c',starGold='ffdf2a',venueFrost='c1d2dc',venueFrame='53616a',venueMullion='6b7882',venuePanel='dededa',venueStone='cbc9c1',venueTrim='a9aaa6',venueSteel='9ba9ae',venueBlue='486d84',venueOak='d2ac79',poolShell='72acb3',poolDeck='cbc9bd',poolDrain='e2dfd1',poolLip='2b393e',poolWall='a4b9b9',poolTile='bad3d1',poolDark='3d6672',poolCap='dfebe7',lifering='d64d38',poolSeat='7194b8',tealArch='628f9b',barGlass='c0d6dc',barMetal='a0acae',canteenLamp='c2d0cd',warmOak='c48f62',readingSky='a8c7d2',archReveal='b8d1d7',shelfSeat='456b7e',bookNavy='324b65',bookBurgundy='a54b42',stemOak='a07953',stemDark='775235',stemLight='cea374',stemSeat='bd9a74',stemSoil='564839',archblue='a6cbd8',oak='cfaa7b',paper='f2f1ed',mint='95b4a9',board='285441',desk='669fca',curtain='425e88',ochre='d5a83e',peach='c5907b',ivory='efe7d7',talc='efeee9',skim='f7f6f1',vinyl='c5c1b9',vinylB='cac6bd',skirt='99948a',putty='cfc5b6',fleece='cec4b6',sheet='ebeae5',silver='b5b8b6',rubber='333538',vellum='d6d9d5',stile='303638',sash='717576',day='dce9f2',blind='51769a',blind2='648bb0',tray='80b5d1',trim='7cabbf',seatBlue='61a3c6',binGray='a6a6a1',chalkGreen='225446',chalkB='224f43',bakelite='1d2225',clockLight='edf8ff',yellowDoor='e8be39',sage='3c7140',jade='5a8942',tile='9e9c94',level='cec7b6',cork='c0a688',felt='536d8a',poly='aeb9bc',frameGray='d2d1cb',iron='707e81',walnut='aa6f48',stoneGrey='b1b0a9',deskCover='7997c2',deskHem='5e81b0',deskPipe='c4d4e7',schoolTube='dbdcd7',schoolMetal='a8a9a2',lockerGrey='babbb7',lockerSeam='838782',lockerRecess='646763',lockerSide='a5a8a4',schoolSign='c52e2e',bronze='96816b',chalkPad='e3e3cf',classScreen='d3e2ec',classTransom='c5d7dc',hallBlue='6395ac',hallStone='d1cec4',hallFrost='b6d3d3',hallShade='8ea9ad',hallGreen='50bd89',potClay='984f48',potDark='413d3a',leafMid='487d3f',leafDark='2a5833',schoolGold='d4ac55',rosePaper='dfa395',titleOrange='db7741',ceilingFan='c0c7cb',classInk='324459',pencil='d6b66e',schoolBag='343e50',schoolBagB='697489',bottle='8cbdb6',satin='eeece7',fanShade='858f9a',leafCard0='abc698',leafCard1='c8dbb8',leafCard2='92b793',leafCard3='dfe4b8',bushCard0='aabf86',bushCard1='89a978',bushCard2='ccdcac',bushCard3='d6dea1',bark='7d6251',twig='6f6143',mulch='746350',petal='efe9d0',rustBloom='cb8067',skyboxGlass='64879a',windowPanel='e5e5de',windowSlab='bdbdb8',windowPave='bec4bf',windowGreen='39a37c',windowBlue='3496ba',windowGold='d9ad3b',snow='ecece9',wall='dcdcd9',grey='a7adae',concrete='b7bab9',edge='747b7e',ink='242a2b',dark='272d32',steel='58616a',glass='354451',glass2='4b5b6a',glass3='6a7e8c',lite='c0d1d9',stone='c7c2bb',pale='d9d5ce',cedar='876a54',wood='aa7956',wood2='ca9f76',turq='507383',teal='427f7b',blue='436d9b',yellow='d8bb44',archClad='e7e8e5')
# The room number is a separate uninstanced piece, not eight copies of the same plaque.
# Each is a set of very small stamped digits, readable from either corridor direction.
group('CL8S · 实体教室号牌 · 走廊两侧')
def number8(x,z,y,number,front):
 w=.042;h=.075;lw=.008
 for j,digit in enumerate(str(number)):
  xx=x+front*(j-1)*.074
  for c,(u,v,a,b) in enumerate([(0,h*.5,w,lw),(w*.5,h*.25,lw,h*.5),(w*.5,-h*.25,lw,h*.5),
      (0,-h*.5,w,lw),(-w*.5,-h*.25,lw,h*.5),(-w*.5,h*.25,lw,h*.5),(0,0,w,lw)]):
   if 'abcdefg'[c] in ['abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg'][int(digit)]:
    box(xx+front*u,z,y+v-b/2,a,.0035,b,'classInk')
for (cx,cz,fy,theta),number in zip(rooms8,numbers8):
 loc(cx,cz,theta)
 for z,sign in [(-3.75,-1),(4.13,1)]:
  for front in (-1,1):
   number8(4.549,z+sign*.794+front*.0272,fy+finish8+2.46,number,front)
loc(0,0)

# East teaching wing, ground floor. Local origin (58.39,4.0); west
# corridor at X=53.00. East facade and structural deck belong to the shell.
group('LIB8 · 01 开放图书馆 · 门厅与木地板')
LW=5.39;LD=10.20
box(-.006,0,-.0075,10.738,20.363,.0064,'maple3')
rngLib8=_ran8.Random(18164)
for i in range(64):
 x=-5.355+(i+.5)*10.71/64;z=-10.155
 while z<10.15:
  b=min(10.155,z+(rngLib8.uniform(.56,2.25) if z< -10.15 else rngLib8.uniform(1.605,2.573)))
  if 10.155-b<.41:b=10.155
  quad7([(u,v,0) for u,v in rect(x,(z+b)*.5,10.71/64-.00135,b-z-.00158)],rngLib8.choice(['maple','maple','maple2','maple3']))
  z=b
for s in (-1,1):
 box(-.002,s*10.12,-.0075,10.774,.16,4.503,'talc')
 box(0,s*10.021,-.002,10.616,.051,.128,'oak')
 # The western front has two transparent bands but no phantom wall through its entrance.
 a,b=(1.638,10.049)
 z=s*(a+b)*.5
 box(-5.314,z,-.0075,.148,b-a,.605,'archblue')
 box(-5.314,z,3.296,.148,b-a,1.202,'talc')
 panel7(-5.314,s*a,s*b,.564,3.325,'classTransom',s<0)
 for h in [.539,1.133,2.858,3.279]:
  box(-5.314,z,h,.151,b-a,.068,'venueFrame')
 for j in range(8):
  box(-5.314,s*(a+(b-a)*j/7),.542,.151,.075,2.812,'venueFrame')
 box(-5.32,s*1.582,-.005,.17,.154,3.429,'oak')
 box(-5.319,s*1.518,-.004,.144,.024,2.858,'venueFrame')
 # Low glazing dots and broad privacy band aligned to the exterior mullions.
 for k in range(21):
  box(-5.399,s*(a+.196+k*(b-a-.392)/20),1.236,.006,.086,.038,'readingSky')
box(-5.314,0,2.859,.164,3.309,1.641,'archblue')
box(-5.317,0,2.802,.203,3.339,.079,'oak')
box(-5.318,0,-.007,.175,3.031,.009,'venueTrim')
glyph7('开 放 图 书 馆',-5.413,0,3.288,2.221,.326,'sheet',angle=pi/2,depth=.021)
for s in (-1,1):
 box(-5.436,s*1.351,3.08,.04,.04,.441,'venueTrim')
# Blue paint in six bays, with a true curved soffit and low seating ledges
# on the east side. No column or bookcase falls across the side entrance.
group('LIB8 · 02 粉蓝拱廊 · 整体弧腹与壁灯')
zArch8=[-8.155,-4.966,-1.794,1.794,4.966,8.155]
for z in zArch8:
 for s in (-1,1):
  box(s*1.769,z,0,.778,.438,4.137,'archblue')
  box(s*1.382,z,.002,.022,.441,2.116,'archReveal')
  box(s*1.38,z,.002,.031,.442,.078,'venueFrame')
  box(s*1.802,z,3.956,.844,.471,.194,'archblue')
  box(s*2.363,z,.002,.409,.443,.37,'oak')
  box(s*2.365,z,.373,.414,.448,.061,'shelfSeat')
 auditoriumArc7(0,z,1.38,2.115,4.134,.438,'archblue','archReveal',42)
 for u in [-.68,.68]:
  cyl(u,z+.517,3.721,.103,.031,'venueFrame',12)
  cyl(u,z+.517,3.718,.086,.014,'light',12)
group('LIB8 · 03 书架 · 分层陈列与新刊')
def books8(x,z,w,k,side):
 # A maple-framed single-sided unit along Z. The books face the aisle.
 h=k*.323+.129
 box(x,z,0,.274,w,.108,'oak')
 box(x-side*.141,z,.089,.031,w,h-.071,'cedar')
 for s in (-1,1):box(x,z+s*(w-.032)*.5,.091,.357,.032,h-.062,'oak')
 for j in range(k+1):
  y=.098+j*.323
  box(x,z,y,.346,w-.029,.032,'maple')
  if j==k:break
  n=max(1,int((w-.12)/.086))
  for i in range(n):
   if rngLib8.random()<.094:continue
   zz=z+(i-(n-1)/2)*.086
   ht=rngLib8.uniform(.211,.281);c=rngLib8.choice(['sky','ochre','mint','teal','ivory','paper','schoolSign','bookNavy','bookBurgundy'])
   box(x+side*.028,zz,y+.032,.223,.077,ht,c)
   if (j+i)%4==0:box(x+side*.141,zz,y+.078,.006,.051,.015,'paper')
for side in (-1,1):
 for z in (2.938,5.795,8.667):
  books8(-5.008,z*side,2.564,5,1)
 for u in [-3.556,.007,3.556]:
  # Narrow, low display cases on the two ends, away from the central aisle.
  if abs(u)<1:continue
  box(u,side*9.801,0,2.34,.414,1.081,'oak')
  for k in range(3):
   yy=.098+k*.319
   box(u,side*9.558,yy,2.179,.107,.281,'cedar')
   for j in range(18):
    if j%8==7:continue
    box(u+(j-8.5)*.1113,side*9.489,yy+.004,.105,.096,rngLib8.uniform(.218,.274),
        rngLib8.choice(['teal','paper','bookNavy','bookBurgundy','ochre','jade']))
for z in zArch8:
 for s in (-1,1):
  # Only the outside face projects; the clear reading and exit axes stay open.
  x=1.77*s;f=1 if z<0 else -1
  box(x,z+f*.247,.067,.749,.066,1.39,'oak')
  for k in range(5):
   h=.068+k*.347
   box(x,z+f*.352,h,.767,.224,.033,'maple')
   if k==4:continue
   for j in (-1,0,1):
    xx=x+.236*j
    box(xx,z+f*.325,h+.034,.204,.073,.283,rngLib8.choice(['jade','paper','schoolSign','ochre','bookNavy','bookBurgundy']))
    box(xx,z+f*.364,h+.231,.173,.009,.033,'sheet')
    box(xx,z+f*.365,h+.073,.135,.011,.108,rngLib8.choice(['peach','sky','classInk','readingSky']))
  for j in (-1,1):box(x+j*.376,z+f*.351,.064,.025,.223,1.429,'oak')
group('LIB8 · 04 靠窗阅览桌 · 绿植与灯带')
for j,z in enumerate([-7.807,-3.906,0,3.906,7.807]):
 x=3.892
 cyl(x,z,0,.271,.028,'venueFrame',16);cyl(x,z,.028,.065,.711,'venueSteel',10)
 cyl(x,z,.737,.831,.052,'maple',24)
 cyl(x,z,.79,.116,.161,'paper',12);fresh7(x,z,.94,1.04)
 for s in (-1,1):
  for k in (-1,1):chair(x+k*.342,z+s*.896,s,'ochre' if (s+j)%2 else 'paper')
 box(x+.342,z+.14,.79,.251,.305,.017,'bookNavy',.122)
 box(x+.339,z+.142,.807,.239,.292,.016,'paper',.122)
 if j%2==0:box(x-.367,z-.107,.79,.285,.33,.018,'bookBurgundy',-.054)
group('LIB8 · 05 拱廊吊顶与连续灯槽')
box(0,0,4.401,10.75,20.265,.097,'cream')
box(0,0,4.128,4.335,20.109,.275,'readingSky')
for i in range(7):
 a=(-10.017 if i==0 else zArch8[i-1]+.219)
 b=(10.017 if i==6 else zArch8[i]-.219)
 box(0,(a+b)/2,3.754,3.013,b-a,.401,'readingSky')
 for side in (-1,1):
  xx=side*3.618;z=(a+b)/2
  box(xx,z,4.024,.188,1.958,.065,'venueFrame')
  box(xx,z,4.019,.159,1.925,.018,'light')
  for k in (-1,1):beam((xx,z+.783*k,4.078),(xx,z+.783*k,4.406),.008,'venueSteel',5)
for s in (-1,1):
 box(s*1.497,0,3.723,.071,20.042,.154,'archblue')
 box(s*1.463,0,3.711,.032,20.042,.012,'light')
# Thin decorative tracks above the reading tables, not a second window wall.
for j in range(6):
 x=4.574+j*.119;box(x,0,4.22,.056,20.065,.181,'oak')

# North wing 1F. Lobby origin (32.3,-61.5), southern door on X=31,
# clear cross-corridor through Z=-57.5. No independent glass box or false doors.
group('LO8 · 01 树形门厅 · 通廊石材与嵌条')
# Cut stone tiles continue flush across the door approach. All coordinates
# in this module are relative to (32.3,-61.5,.588), including the finish.
for i in range(18):
 for j in range(14):
  box(-10.624+(i+.5)*21.248/18,-7.496+(j+.5)*15.707/14,-.0072,
      21.248/18-.002,15.707/14-.002,.0072,'lo8Polish')
for z in (2.344,5.656):
 box(0,z,.0004,21.245,.037,.0013,'venueTrim')
for x in (-5.805,3.265):
 box(x,6.915,.0004,.059,2.511,.0013,'venueFrame')
for z in (7.955,8.085):
 box(-1.27,z,.0004,8.918,.023,.0011,'venueTrim')
# An accessible open hall, with a short stepped reading dais along the back
# rather than the old full-width flight ending at sealed decals.
group('LO8 · 02 北侧书台 · 叠级坐阶与阅读墙')
for j in range(3):
 h=.159*(j+1);z=-4.874-.454*j
 box(-1.3,z,0,12.066,.454,h-.034,'stone')
 box(-1.3,z-.001,h-.034,12.114,.456,.034,'venueStone')
 box(-1.3,z+.192,h,11.996,.015,.0017,'venueTrim')
box(-1.3,-6.712,0,12.114,1.409,.477,'venueStone')
for s in (-1,1):
 x=-1.30+s*4.26
 # The warm layered seats flank the 3.2 m wide central access and tie to the dais.
 box(x,-5.429,.159,3.505,1.289,.358,'cedar')
 box(x,-5.432,.512,3.546,1.316,.063,'stemSeat')
 box(x,-5.914,.567,3.524,.357,.337,'stemOak')
 box(x,-5.915,.902,3.542,.371,.051,'stemLight')
 for k in range(4):
  xx=x+(k-1.5)*.764;box(xx,-5.217,.575,.683,.571,.042,'shelfSeat' if k%2 else 'felt')
# Central oak-backed sign and facing bookcases are surface-mounted; the wall
# behind, north windows and structural slab remain the architect's geometry.
box(-1.299,-7.262,.477,4.111,.123,2.421,'stemOak')
for j in range(26):
 x=-1.299+(j-12.5)*.154
 box(x,-7.181,.494,.111,.062,2.391,'stemLight' if j%4 else 'stemSeat')
box(-1.299,-7.116,1.115,3.664,.074,1.171,'archblue')
glyph7('阅 读 空 间',-1.299,-7.052,1.806,2.652,.375,'sheet',depth=.024)
for s in (-1,1):
 x=-1.299+s*4.101
 box(x,-7.19,.477,3.972,.372,2.142,'oak')
 for k in range(5):
  yy=.599+.374*k
  box(x,-6.995,yy,3.873,.054,.321,'cedar')
  for j in range(34):
   if j%9==2:continue
   xx=x+(j-16.5)*.109
   box(xx,-6.901,yy+.007,.093,.191,rngLib8.uniform(.21,.31),rngLib8.choice(['paper','mint','teal','ochre','bookBurgundy','bookNavy']))
  box(x,-6.95,yy-.018,3.917,.337,.027,'maple')
# The through-route and unobstructed front door axis are modelled, not exception zones.
group('LO8 · 03 木构树柱 · 连续弧形木条与坐凳')
trees8=[(-6.57,.316),(1.68,-1.876),(6.591,.112)]
for x,z in trees8:
 cyl(x,z,0,.498,4.366,'stemDark',28)
 for j in range(32):
  a=2*pi*j/32;u=cos(a);v=sin(a)
  m=['stemOak','stemLight','stemLight','stemSeat','stemOak'][j%5]
  vs=[];fs=[];shape=[(.594,.334),(.594,2.457)]
  for k in range(1,15):
   b=k*pi/28
   shape.append((.594+1.786*(1-cos(b)),2.457+1.765*sin(b)))
  shape.append((2.408,4.251))
  for k,(r,h) in enumerate(shape):
   dr=shape[min(k+1,len(shape)-1)][0]-shape[max(k-1,0)][0]
   dh=shape[min(k+1,len(shape)-1)][1]-shape[max(k-1,0)][1]
   ll=hypot(dr,dh);dr/=ll;dh/=ll;w=.034+.012*min(1,k/6)
   for t,f in [(-w,-.072),(w,-.072),(w,.072),(-w,.072)]:
    vs.append(vertex(x+(r+f*dh)*u-v*t,z+(r+f*dh)*v+u*t,h-f*dr))
   if k:
    for p in range(4):
     q=4*(k-1)+p;d=4*(k-1)+(p+1)%4
     fs.append((q,d,d+4,q+4))
  fs.extend([(3,2,1,0),tuple(range(len(vs)-4,len(vs)))])
  batch(m,vs,fs)
 ring7(x,z,0,.859,.237,.31,'venueStone',44);cyl(x,z,.001,.912,.302,'stemSoil',40)
 ring7(x,z,.307,.924,.248,.063,'stemSeat',44)
 for j in range(17):
  a=j*2*pi/17;fresh7(x+.779*cos(a),z+.779*sin(a),.308,.935)
group('LO8 · 04 树冠上方格栅 · 暖光与天花')
# The slatted grid now ends over the timber trees. Nothing above the
# former front 4.6 m of this grid crosses the high entrance hall.
box(0,-2.302,4.424,21.278,10.404,.069,'slate')
for j in range(45):box(-10.521+j*.4782,-2.31,4.226,.044,10.378,.207,'dark')
for j in range(22):box(0,-7.41+j*.478,4.224,21.194,.044,.206,'dark')
box(0,2.86,4.217,21.276,.083,.327,'stemSeat')
for j in range(7):
 for k in range(4):
  x=-9.439+j*3.113;z=-6.258+k*2.844
  if any(hypot(x-xx,z-zz)<2.47 for xx,zz in trees8):continue
  cyl(x,z,4.084,.126,.077,'venueFrame',12)
  cyl(x,z,4.079,.101,.017,'light',12)
  beam((x,z,4.139),(x,z,4.434),.027,'venueFrame',7)
box(0,4.016,4.303,21.264,2.315,.263,'snow')
for z in (2.96,4.932):
 box(0,z,4.291,21.171,.074,.033,'venueFrame')
 box(0,z,4.286,21.168,.043,.011,'lamp')
for j in range(9):
 x=-9.44+j*2.362
 cyl(x,3.953,4.287,.097,.02,'venueFrame',16)
 cyl(x,3.953,4.283,.082,.013,'lamp',16)
# Join the three fit-outs to the existing school grid. vertex() stores (X,-Z,Y).
bpy.data.fonts.remove(font7)
source8=rooms8[sourceIndex8]
def xz8(x,z,slot):
 px,pz,fy,a=slot
 return px+x*cos(a)+z*sin(a),pz-x*sin(a)+z*cos(a)
def world8(v,slot,dy=0,cls=False):
 x,z,h=v[0],-v[1],v[2]
 if cls and x< -3.96:x=-3.96+(x+3.96)*(.29/.417)
 u,w=xz8(x,z,slot)
 return (u,-w,h+slot[2]+dy)
for (name,m),(vs,fs) in data.items():
 if name.startswith('CL8H'):
  vs[:]=[world8(v,source8,finish8-.05,True) for v in vs]
 elif name.startswith('CL8S'):pass
 elif name.startswith('LIB8'):
  vs[:]=[world8(v,(58.39,4.,.25,0),finish8) for v in vs]
 elif name.startswith('LO8'):
  vs[:]=[world8(v,(32.3,-61.5,.58,0),finish8) for v in vs]
 else:raise ValueError('Unscoped fitout object: '+name)
 assert len(vs) and len(fs),(name,m)
def locView8(x,z,h,slot):
 u,w=xz8(x,z,slot)
 return [round(u,6),round(w,6),round(h+slot[2]+finish8,6),slot[3]]
def class8metadata(slot,no):
 return dict(number=no,pose=list(slot),doorFront=locView8(4.25,-3.75,0,slot)[:3],
    doorRear=locView8(4.25,4.13,0,slot)[:3],aisle=locView8(1.13,4.76,0,slot),
    hallway=locView8(6.505,0,-finish8,slot)[:3],viewWindow=locView8(-3.395,0,0,slot)[:3])
manifest8=dict(source=source8,copies=[p for j,p in enumerate(rooms8) if j!=sourceIndex8],
    spawn=locView8(1.13,4.76,0,source8),sourceRoom=numbers8[sourceIndex8],
    copyRooms=[n for j,n in enumerate(numbers8) if j!=sourceIndex8],
    rooms=[class8metadata(slot,no) for slot,no in zip(rooms8,numbers8)],
    lobby=[31.,-55.4,.588,0.],library=[58.39,12.9,.258,0.],
    libraryEntrance=[53.,4.,.258],lobbyAxis=[31.,-57.5,.588],
    templatePrefix='CL8H',labelPrefix='CL8S',finishMetres=finish8)
(out/'classroom-instances.json').write_text(_json8.dumps(manifest8,indent=2,ensure_ascii=False),'utf8')
print('Classroom seats 42; prototype',numbers8[sourceIndex8],'placements',len(rooms8),'spawn',manifest8['spawn'],flush=True)
