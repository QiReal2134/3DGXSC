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
 return x,-z,h+dnLevel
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

def chair(x,z,s,m):
 # Thin polypropylene shell, radiused shoulders and bent steel sled legs (#14).
 prism(roundrect(x,z,.455,.433,.076,3),.421,.031,m)
 pts=[(-.217,.487),(-.218,.796),(-.211,.832),(-.194,.855),(-.166,.867),(-.118,.873),(.118,.873),(.166,.867),(.194,.855),(.211,.832),(.218,.796),(.217,.487)]
 vs=[vertex(x+u,z+s*(.183+(h-.487)*.131-.026*(u/.217)**2+q),h-.053) for q in [0,.024] for u,h in pts]
 n=len(pts);fs=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
 for i in range(n):fs.append((i,(i+1)%n,(i+1)%n+n,i+n))
 batch(m,vs,fs)
 for dx in [-.175,.175]:
  for k in [-1,1]:beam((x+dx,z+.207*k,.014),(x+dx*.899,z+.152*k,.422),.011,'dark',4)
  beam((x+dx,z-.208,.013),(x+dx,z+.208,.013),.011,'dark',4)
 beam((x-.163,z,.418),(x+.163,z,.418),.012,'dark',6)

# Both canteens use the .236 m finished datum; dimensions below are relative.
dnLevel=.236
dnReport={}
dnRng=random.Random(633811)
palette.update(dnSea='477e84',dnVert='44705f',dnCyan='77abad',dnGold='dc9041',
               dnSage='91b2a0',dnPaprika='c66543',dnHoney='edb850',dnWhite='fbf8ed',
               dnShell='e8e2d4',dnInk='213f4b',dnWarm='754633',dnSand='d1bfa0',
               dnPlate='f8f8ef',dnGlass='adc4c0',dnRest='475355',dnHerb='5e8a53',
               dnKiwi='8caa54',dnRed='af543b',dnCoffee='886b55',dnLinen='efead7',
               dnPine='2f5e51',dnLime='b7c986',dnTangerine='d38a50',dnGrey='879899')
for _key,_colour in dict(venueFrost='c1d2dc',venueFrame='53616a',venueMullion='6b7882',venuePanel='dededa',
 venueStone='cbc9c1',venueTrim='a9aaa6',venueSteel='9ba9ae',venueBlue='486d84',venueOak='d2ac79',
 tealArch='628f9b',barGlass='c0d6dc',barMetal='a0acae',canteenLamp='c2d0cd',warmOak='c48f62',
 greenwall='6a9674',slate='383d49',cream='edf0ea',seat='f8c33d',paper='f4f4ec',
 oak='cfaa7b',maple='dfbd8f',classTransom='abcbd4',light='fffcee',day='c4d9dc',
 chalk='e7e5df',trim='7cabbf',tile='ccc7bf').items():palette.setdefault(_key,_colour)

def dnAt(P,x,z,a=0):
 # Convert a private station (u,v) to its parent building's survey frame.
 X,Z,A=P
 return X+x*cos(A)+z*sin(A),Z-x*sin(A)+z*cos(A),A+a
def dnAxis(P,x,z,a=0):loc(*dnAt(P,x,z,a))
def dnGlaze(p,q,y0,y1,m='classTransom'):
 # A single sheet, not six faces of a translucent box.
 batch(m,[vertex(*p,y0),vertex(*q,y0),vertex(*q,y1),vertex(*p,y1)],[(0,1,2,3)])
def dnRibbon(P,a,b,r0,r1,y,t,m,n=16):
 for i in range(n):
  u=a+(b-a)*i/n;v=a+(b-a)*(i+1)/n
  def p(aa,r):return P[0]+r*cos(aa),P[1]+r*sin(aa)
  prism([p(u,r0),p(u,r1),p(v,r1),p(v,r0)],y,t,m)
def dnPlaque(msg,x,z,h,w,size,m,back=False):
 glyph7(msg,x,z,h,w,size,m,angle=pi if back else 0,depth=.009)
def dnFlute(x,z,y,w,d,h,n,m):
 for i in range(n):
  box(x+w*((i+.5)/n-.5),z,y,.63*w/n,d,h,m)
def dnOpening(label,kind,half,top):
 # Portal chord in its own tangent coordinate frame: public apron is +Z.
 # Door leaves are physically parked at the sides. Not a material-only cut.
 group('DN8'+kind+' · 01 食堂入口与门楣')
 colour='dnPine' if kind=='A' else 'dnWarm'
 accent='dnGold' if kind=='A' else 'dnHoney'
 opening=1.78
 for side in [-1,1]:
  d=side
  p=(opening+.064)*d;end=(half-.126)*d
  dnGlaze((p,0),(end,0),.055,2.738)
  box((p+end)*.5,.005,.001,abs(end-p),.18,.116,'venueFrame')
  for u in [opening+.037,half-.107]:
   box(d*u,0,0,.114,.21,top,'venueFrame')
   box(d*u,.117,.011,.037,.036,2.775,'aluminium')
  for y in [.142,1.051,1.136,2.634]:
   box((p+end)*.5,0,y,abs(end-p),.135,.039,'venueSteel')
  # Slim glass leaf folded inward: it follows the jamb, never the clear axis.
  u=1.706*d
  dnGlaze((u,-1.338),(u,-.058),.071,2.629,'day')
  for k in [-1.34,-.061]:
   box(u,k,.055,.086,.058,2.601,'aluminium')
  for y in [.061,.973,2.576]:
   box(u,-.70,y,.09,1.339,.069,'aluminium')
  for y in [.741,1.41]:beam((u,-1.225,y),(u-.097*d,-1.225,y),.019,'venueFrame',8)
  beam((u-.098*d,-1.225,.739),(u-.098*d,-1.225,1.413),.021,'aluminium',8)
  box(d*(half-.054),-.039,-.08,.179,.499,top+.08,'archClad')
  box(d*(half-.192),.096,.048,.132,.105,2.714,colour)
  box(d*(half-.188),.17,1.443,.047,.061,.532,'lamp')
 # Continuous header, separated from each player head by at least a metre.
 box(0,0,2.699,half*2,.253,.135,'venueFrame')
 dnGlaze((-half+.06,0),(half-.06,0),2.824,top-.017,'glassC')
 for i in range(-3,4):box(i*half/4,0,2.821,.067,.118,top-2.821,'venueFrame')
 for y in [2.814,3.844,top-.109]:box(0,0,y,half*2,.178,.076,'venueFrame')
 box(0,.045,2.978,2*half+.031,.498,.792,colour)
 box(0,.27,2.955,2*half+.071,.139,.063,accent)
 box(0,.181,3.768,2*half+.321,1.431,.085,'archClad')
 box(0,.738,3.752,2*half-.321,.065,.025,'lamp')
 for u in [-2.207,2.207]:
  box(u,.309,3.32,.561,.041,.044,accent)
 dnPlaque(label,0,.315,3.376,2.05,.456,'dnWhite')
 dnPlaque('出 口',0,-.22,3.345,1.044,.359,'dnWhite',True)
 for i in [-1,1]:
  box(1.376*i,-.221,3.32,.391,.035,.038,'dnWhite')
  for a in [-1,1]:box(1.376*i+.144*i,-.222,3.34+.046*a,.147,.024,.021,'dnWhite')
 # Light stone return, bronze strip and ribbed recessed mat inside.
 box(0,-.034,-.082,3.49,.453,.085,'granite')
 for u in [-.129,.139]:box(0,u,.003,3.442,.017,.0028,'venueSteel')
 box(0,-.894,.0002,2.979,1.256,.007,'dnRest')
 for i in range(11):box(0,-1.465+.114*i,.007,2.962,.023,.0017,'venueMullion')
 # Two gentle 86 mm returns reach the existing .15 m granite apron.
 p=[(-1.752,.181,.002),(1.752,.181,.002),(1.752,1.228,-.086),(-1.752,1.228,-.086)]
 batch('granite',[vertex(*v) for v in p],[(0,3,2,1)])
 for d in [-1,1]:
  q=[(1.752*d,.179,-.086),(1.752*d,.179,.002),(1.752*d,1.228,-.086)]
  batch('granite',[vertex(*v) for v in q],[(0,1,2)])

def dnPanel(a,b,top,clear,post=True):
 x,z=a;u,v=b;L=hypot(u-x,v-z)
 if L<.023:return
 nx=(v-z)/L;nz=(x-u)/L
 def seg(y,h,depth,m,offset=0):
  bar((x+nx*offset,z+nz*offset),(u+nx*offset,v+nz*offset),y,depth,h,m)
 # Full-height clipped bays. The spandrel is a distinct opaque strip.
 seg(-.086,.265,.17,'venueFrame')
 seg(top-.707,.707,.139,'glassF')
 if clear:
  dnGlaze(a,b,.153,top-.675,'classTransom')
  for y in [.803,.88]:seg(y,.019,.046,'venueTrim')
 else:seg(.166,top-.826,.082,'glassG')
 for y,w in [(.156,.087),(3.103,.059),(top-.751,.082)]:
  seg(y,w,.178,'venueFrame');seg(y+w-.016,.016,.029,'aluminium',.098)
 if post:
  box(x,z,-.082,.092,.176,top+.082,'venueFrame',-atan2(v-z,u-x))
  box(x+.092*nx,z+.092*nz,.005,.038,.031,top-.115,'bronze',-atan2(v-z,u-x))

def dnColumn(x,z,top,kind):
 cyl(x,z,0,.389,top,'snow',24)
 cyl(x,z,.001,.401,.123,'venueTrim',20)
 cyl(x,z,3.344,1.16,.114,'snow',40)
 ring7(x,z,3.334,.933,.066,.018,'light',32)
 for q in range(6):
  a=q*pi/3;cyl(x+.698*cos(a),z+.698*sin(a),3.33,.061,.023,'light',8)
 if kind=='B':
  cyl(x,z,.131,.397,.975,'warmOak',24)
  cyl(x,z,1.103,.428,.059,'dnPine',24)
def dnCeiling(x,z,idx,style=0):
 # Circular baffles taken from the dining footage. The pendants hang from
 # the roof even in the open centre of each luminous ring.
 h=3.575+((idx+2)%3)*.125
 rr=1.112 if style==1 else 1.187
 ring=idx%4==1
 if ring:
  ring7(x,z,h,rr,.059,.059,'light',40)
  ring7(x,z,h+.058,rr,.067,.033,'venueTrim',40)
 else:
  cyl(x,z,h,rr+.221,.089,'snow' if idx%3 else ('dnSage' if style else 'tealArch'),36)
 for k in range(3):
  a=k*2*pi/3+.24;u=x+rr*cos(a);v=z+rr*sin(a)
  beam((u,v,h+.057),(u,v,4.451),.009,'venueFrame',4)
 for k in [-1,1]:
  u=x+.773*k
  cyl(u,z,3.405,.084,.14,'canteenLamp',10)
  cyl(u,z,3.401,.072,.016,'light',10)
  beam((u,z,3.521),(u,z,4.46 if ring else h+.012),.008,'venueFrame',4)

def dnFood(x,z,y,i):
 # Tucked behind the serving rail. Low stainless pans and ceramic lids.
 box(x,z,y,.504,.378,.053,'venueSteel')
 box(x,z,y+.051,.437,.311,.012,'dnRest')
 if i%3:
  box(x,z,y+.062,.401,.29,.016,'dnHoney' if i%3==2 else 'dnHerb')
  for j in range(3):
   box(x+(j-1)*.104,z,.073+y,.061,.204,.011,'dnRed' if (i+j)%2 else 'dnShell',-.24*j)
 else:
  box(x,z,y+.063,.446,.314,.012,'aluminium')
  box(x,z,y+.075,.123,.054,.032,'barMetal')

def dnCounter(kind,x,z,w,no,label):
 # Wall faces +v. The arched corners are true ruled surfaces, not an image.
 col='tealArch' if kind=='A' else 'dnSage';ink='dnInk' if kind=='A' else 'dnPine'
 wide=w-.738;s=wide*.5;r=.717
 box(x,z,.007,w,.214,4.427,col)
 box(x,z+.16,.813,wide,.112,2.809,'barGlass')
 box(x,z+.243,1.147,wide-.043,.066,1.938,'venueFrost')
 for k in range(6):box(x+(k/5-.5)*(wide-.125),z+.321,.88,.067,.092,2.385,'venueFrame')
 for yy in [1.197,2.495,3.152]:box(x,z+.318,yy,wide-.088,.087,.059,'venueFrame')
 box(x,z+.541,.043,wide-.056,.758,.812,'warmOak')
 box(x,z+.538,.006,wide-.12,.649,.086,'dnWarm')
 box(x,z+.633,.852,wide+.096,.989,.078,'snow')
 for k in range(9):
  xx=x+(k-4)*wide/9.1
  box(xx,z+.926,.081,.011,.019,.736,'cedar')
  if k not in [0,8]:dnFood(xx,z+.667,.931,k+no)
 for k in [-1,1]:
  box(x+k*(w-.37)/2,z+.314,.003,.366,.453,4.433,col)
  box(x+k*(w-.361)/2,z+.55,.001,.368,.032,.126,'dnInk')
  for j in range(10):
   def arcPoint(j):
    a=(pi/2)*j/10
    return x+k*(s-r+r*cos(a)),2.685+r*sin(a)
   p,q=arcPoint(j),arcPoint(j+1)
   vs=[vertex(u,v,h) for v in [z+.113,z+.545] for u,h in [p,q,(q[0],3.494),(p[0],3.494)]]
   batch(col,vs,[(0,1,2,3),(7,6,5,4),(0,4,5,1)])
 box(x,z+.33,3.402,wide-2*r,.428,.092,col)
 box(x,z+.328,3.49,w,.438,.943,col)
 box(x,z+.521,3.585,w-.079,.116,.098,'dnWhite' if kind=='A' else 'maple')
 box(x,z+.395,2.683,3.971,.205,.534,ink)
 box(x,z+.514,2.723,.653,.054,.451,'dnHoney')
 dnPlaque('0'+str(no),x,z+.55,2.951,.378,.246,ink)
 dnPlaque(label,x-1.066,z+.513,2.95,.827,.235,'dnWhite')
 dnPlaque('取餐',x+1.086,z+.513,2.95,.772,.229,'dnShell')
 box(x,z+.603,2.586,wide-1.24,.21,.097,'aluminium')
 box(x,z+.6,2.578,wide-1.28,.144,.019,'lamp')
 for t in [-1,1]:
  xx=x+t*(s-.281)
  box(xx,z+.86,.926,.144,.197,.194,'venueFrame')
  box(xx,z+.898,1.106,.282,.128,.278,'dnInk')
  box(xx,z+.967,1.142,.222,.022,.21,'classTransom')
  box(xx,z+.992,1.191,.118,.012,.061,'light')
def dnTable(kind,x,z,idx,short=False):
 w=1.539 if short else 2.205
 # Single-piece radiused table, gable plates, non-floating sled chairs.
 prism(roundrect(x,z,w,.821,.079,3),.717,.041,'snow' if kind=='A' else 'dnWhite')
 if kind=='B':prism(roundrect(x,z,w-.029,.799,.065,2),.699,.019,'warmOak')
 for k in [-1,1]:
  u=x+k*(w*.5-.365)
  box(u,z,.017,.071,.085,.701,'dark')
  box(u,z,.001,.308,.591,.018,'dark')
  for l in ([-.344,.344] if short else [-.69,0,.69]):
   m=('seat' if (idx+int(l*4)+k)%3 else 'wall') if kind=='A' else (['dnHoney','dnSage','dnSage','dnPine','dnHoney','wall'][(idx+int(l*4)+k)%6])
   chair(x+l,z+k*.635,k,m)
 if idx%7==3:
  box(x,z,.758,.134,.235,.161,'barMetal')
  box(x,z,.919,.057,.171,.007,'paper')
 elif idx%8==1:
  # Trays only on selected tables, not repeated at every place setting.
  xx=x-.424
  prism(roundrect(xx,z+.117,.489,.325,.022,2),.758,.013,'barMetal')
  cyl(xx+.047,z+.133,.771,.122,.017,'dnPlate',12)
  cyl(xx-.129,z+.058,.771,.044,.096,'dnPine',10)
  for a in [-1,1]:box(xx+.048,z+.246+a*.009,.773,.193,.008,.009,'wood')
 elif idx%13==2:
  cyl(x,z,.759,.074,.131,'paper',12);fresh7(x,z,.882,.94)
def dnWash(x,z,w):
 # Double sink and arched steel mixers. Water is not a solid collision plane.
 box(x,z,.028,w,.593,.773,'warmOak')
 box(x,z,.798,w+.064,.658,.077,'dnWhite')
 box(x,z-.276,.858,w,.109,.413,'venueStone')
 for t in [-1,1]:
  u=x+t*w*.253
  prism(roundrect(u,z+.038,w*.406,.366,.057,4),.875,.017,'barMetal')
  prism(roundrect(u,z+.037,w*.381,.333,.049,4),.892,.007,'venueFrame')
  cyl(u,z+.051,.899,.038,.007,'aluminium',10)
  beam((u,z-.166,.874),(u,z-.166,1.112),.018,'venueSteel',8)
  beam((u,z-.166,1.111),(u,z+.012,1.112),.017,'venueSteel',8)
  beam((u,z+.01,1.11),(u,z+.01,1.071),.018,'venueSteel',8)
  box(u,z-.251,1.334,.847,.049,.875,'glassB')
  box(u,z-.244,2.221,.911,.089,.046,'lamp')
 for i in range(1,4):box(x-w/2+i*w/4,z+.299,.014,.013,.017,.744,'dnWarm')
def dnPlant(x,z,k=1):
 cyl(x,z,.002,.285*k,.454*k,'dnWhite',16)
 cyl(x,z,.454*k,.256*k,.02*k,'soil',16)
 for j in range(3):
  p=x+.115*k*cos(2*pi*j/3);q=z+.115*k*sin(2*pi*j/3)
  beam((x,z,.43*k),(p,q,(.572+.19*j)*k),.013*k,'dnPine',6)
  fresh7(p,q,(.564+.187*j)*k,2.012*k)

# ── Hall 1 / the circular building ─────────────────────────────────────────
R1=20.85;J1=8.25;A1=pi/3;dA=pi/20;topA=4.87-dnLevel
chord=R1*cos(dA);dh=R1*sin(dA);entryA=(chord*cos(A1),J1+chord*sin(A1))
frontA=dnAt(G,*entryA,pi/2-A1)
A0=arc(0,J1,R1,0,A1-dA,12);A1p=arc(0,J1,R1,A1+dA,pi,25)
# Use the *chord* here as well as on the wall. A full disc would leave
# a right-angled 86 mm trip nose just outside the new door.
loc(*G)
group('DN8A · 02 运动馆下弧厅 · 柱廊与外墙')
edgeA=A0+A1p+[(-R1,J1-2*J1*i/11) for i in range(1,11)]+arc(0,-J1,R1,pi,2*pi,42)+[(R1,-J1+2*J1*i/11) for i in range(1,11)]
prism(edgeA,-.086,.086,'venueStone')
for i,(p,q) in enumerate(zip(edgeA,edgeA[1:]+edgeA[:1])):
 if i==len(A0)-1:continue
 dnPanel(p,q,topA,.5*(p[1]+q[1])>-4.83)
 if i%4==2:
  u,v=p
  cyl(u,v,-.086,.267,topA+.086,'concrete',14)
  cyl(u,v,-.084,.288,.181,'venueFrame',12)
  cyl(u,v,topA-.212,.317,.205,'archClad',14)
loc(*frontA)
dnOpening('第 一 食 堂','A',dh,topA)
loc(*G)
group('DN8A · 03 青色弧角取餐窗与备餐间')
# A continuous wall, four arches, a wash alcove and tray return. The remaining
# north cap is back-of-house, screened by the deep tinted exterior glazing.
box(0,-5.31,.001,41.698,.192,topA-.001,'dnSea')
box(0,-5.21,.004,41.7,.082,.155,'venueFrame')
for j,txt in enumerate(['主食','面点','热菜','汤粥']):
 dnCounter('A',-13.749+6.862*j,-5.037,6.86,j+1,txt)
dnWash(-18.915,-4.841,2.65)
dnWash(17.841,-4.841,3.844)
# Join the service return to, but not across, the basketball stair opening.
box(10.777,-2.85,0,.216,4.728,topA,'dnSea')
box(12.687,-.697,0,3.851,.112,topA,'dnSea')
for i in range(8):box(10.638,-4.71+i*.532,.206,.031,.37,2.839,'venueOak')
# A shallow glazed cabinet backs onto the stair core. No collision
# plane is put across the 2.9-metre opening at y=.236,z=6.60.
group('DN8A · 04 通往体育馆的前厅')
box(10.973,3.036,.002,.176,7.114,4.337,'dnShell')
box(10.855,3.036,.011,.067,7.086,.141,'dnPine')
box(10.86,3.032,.159,.063,7.065,1.017,'warmOak')
box(10.801,3.032,1.172,.106,7.081,.073,'dnPine')
box(14.73,3.062,.0,.158,6.98,topA,'dnShell')
for i in [11.21,14.494]:
 box(i,6.645,.005,.195,.205,2.514,'dnPine')
 box(i,6.755,.201,.089,.014,1.898,'warmOak')
box(12.853,6.687,2.582,3.604,.179,.533,'dnPine')
dnPlaque('体育馆  2F',12.853,6.789,2.85,1.921,.298,'dnWhite')
# Only narrow, flush bands trace the way in from the entrance. The long
# aisle x=9 and cross-aisle z=8.65 are intentionally never interrupted.
for u in [7.684,10.335]:
 box(u,9.95,.001,.038,23.47,.002,'dnSea')
for v in [7.369,9.957]:box(-.333,v,.0007,36.478,.037,.0019,'dnSea')
for i in [15.761,19.592]:dnPlant(i,6.119,.957)
group('DN8A · 05 白桌、黄色靠背与窗边座位')
n1=0
u1=[-16.047,-12.356,-8.662,-4.968,-1.274,2.42,6.114]
v1=[.552,3.464,6.372,10.953,13.865,16.777,19.689,22.601,25.513]
colsA=[(-12.356,3.464),(2.42,3.464),(-12.356,13.865),(2.42,13.865),(-4.968,22.601)]
for i,x in enumerate(u1):
 for j,z in enumerate(v1):
  if hypot(abs(x)+1.42,max(0,z-J1)+1.113)>20.19:continue
  if (x,z) in colsA:dnColumn(x,z,4.434,'A');continue
  dnTable('A',x,z,i*12+j);n1+=6
for i,x in enumerate([11.968,15.59,18.992]):
 for j,z in enumerate([11.879,14.802,17.725,20.648]):
  if hypot(abs(x)+1.297,z-J1+1.123)>20.18:continue
  if j==3 and i==0:continue
  dnTable('A',x,z,i*7+j+5,True);n1+=4
for v in [1.588,4.387]:
 dnTable('A',17.635,v,int(v)+3,True);n1+=4
# Edge benches hug the round wall rather than clipping through the glazing.
for idx,a in enumerate([.555,.779,1.626,1.867,2.162,2.427,2.691,2.952]):
 x,z=19.751*cos(a),J1+19.751*sin(a)
 if any(abs(x-u)<2.23 and abs(z-v)<1.727 and hypot(abs(u)+1.42,max(0,v-J1)+1.113)<=20.19 for u in u1 for v in v1):continue
 if x>10.31:continue
 dnAxis(G,x,z,pi/2-a)
 box(0,.092,.031,2.563,.471,.373,'warmOak')
 box(0,.102,.394,2.611,.515,.056,'dnSage')
 box(0,.301,.425,2.557,.081,.459,'dnPine')
 for t in [-1,1]:box(t*1.026,.081,.003,.076,.477,.394,'venueFrame')
loc(*G)
group('DN8A · 06 深色顶棚、白色吊盘与环灯')
# True open stairwell below the original aperture. The remaining ceiling
# follows the same chord at the door so no part projects through the glass.
prism(A0+A1p,4.424,.057,'slate')
box(0,7.432,4.424,41.687,1.636,.057,'slate')
box(-4.897,.731,4.424,31.893,11.766,.057,'slate')
box(17.752,.731,4.424,6.175,11.766,.057,'slate')
box(12.844,-2.889,4.424,3.612,4.521,.057,'slate')
for v in [-3.773,.54,4.853,9.166,13.479,17.792,22.105,26.418]:
 l=sqrt(R1**2-max(0,v-J1+.106)**2)-.175
 if v<6.6 and v>-.6:
  for l0,l1 in [(-l,11.043),(14.655,l)]:box((l0+l1)*.5,v,4.131,l1-l0,.152,.304,'slate')
 else:box(0,v,4.131,2*l,.152,.304,'slate')
for i,x in enumerate([-18.498,-14.795,-11.092,-7.389,-3.686,.017,3.72,7.423,11.126,14.829,18.532]):
 for j,z in enumerate([-2.097,1.965,6.027,10.089,14.151,18.213,22.275,26.337]):
  if hypot(abs(x),max(0,z-J1))>19.026:continue
  if z<8.166 and 9.52<x<16.282:continue
  if any(hypot(u-x,v-z)<2.687 for u,v in colsA):continue
  dnCeiling(x,z,i*3+2*j)
# Small low lights for the two side passages.
for x in [-19.077,9.554,16.824]:
 for j in range(3):box(x,-2.501+j*4.181,4.098,.154,1.105,.033,'lamp')
loc(*G)
dnReport['one']=dict(entrance=list(entryA),front=list(frontA),spotXZHeading=[*dnAt(G,9.,21.9)[:2],.93],seats=n1)

# ── Hall 2 / the long east edge below the track ───────────────────────────
# Opposite the planted island, the door faces +X in the football frame.
floorB=dnAt(F,12.825,-16.25,pi/2)
frontB=dnAt(F,25.65,-19.,pi/2);topB=4.89-dnLevel
loc(*F)
group('DN8B · 01 架空运动场东侧直幕墙')
for start,end,lit in [(-25.5,-22.22,True),(-15.78,-7.,True),(-7.,13.9,False),(18.1,25.5,False)]:
 n=max(1,round((end-start)/1.584))
 for i in range(n):
  v=start+(end-start)*i/n;w=start+(end-start)*(i+1)/n
  dnPanel((25.65,v),(25.65,w),topB,lit,False)
  if i:
   box(25.665,v,-.085,.185,.11,topB+.085,'venueFrame')
   if not i%2:box(25.77,v,-.085,.385,.251,topB+.085,'concrete')
 # No geometry whatsoever (including return lips) in the pool slot.
 for sign,v in [(1,start),(-1,end)]:
  if v in [-22.22,-15.78]:continue
  box(25.722,v+sign*.072,-.086,.266,.141,topB+.086,'venueFrame')
loc(*frontB)
dnOpening('第 二 食 堂','B',3.22,topB)
loc(*floorB)
group('DN8B · 02 水磨石地面与独立厨房')
# Local extents are |u|<=9.25, |v|<=12.825. This slab is independent
# from the high football pitch and from the swimming hall beyond z=-7.
box(0,0,-.086,18.5,25.65,.086,'venueStone')
box(0,-12.727,-.072,18.477,.193,topB+.072,'concrete')
for t in [-1,1]:
 x=t*9.154
 box(x,0,-.086,.185,25.65,topB+.086,'dnShell')
 box(x-t*.094,0,.001,.062,25.646,.156,'venueFrame')
 box(x-t*.099,0,.157,.038,25.635,1.011,'warmOak')
 box(x-t*.106,0,1.167,.072,25.631,.071,'dnPine')
 for i in range(7):
  z=-8.56+i*3.228
  box(x-t*.114,z,1.617,.071,2.91,1.778,'dnSage' if i%2 else 'dnSand')
  for k in range(8):box(x-t*.161,z+(k-3.5)*.334,1.618,.032,.046,1.781,'oak')
  box(x-t*.197,z,3.394,.156,2.921,.114,'dnPine')
  box(x-t*.237,z,3.371,.074,2.768,.024,'lamp')
for x in [1.862,3.638]:box(x,.845,.0004,.036,21.321,.0028,'dnWarm')
box(0,-10.389,.0,18.308,.209,4.433,'dnSage')
for j,txt in enumerate(['米饭','面食','时蔬']):dnCounter('B',-6.021+j*6.021,-10.164,6.019,j+1,txt)
# Counter return and drop-off stand beside, not across, the main aisle.
dnAxis(floorB,-8.539,9.582,pi/2)
dnWash(0,0,3.787)
dnAxis(floorB,8.529,9.788,-pi/2)
box(0,.011,.0,3.557,.866,.799,'warmOak')
box(0,.011,.801,3.641,.904,.067,'venueSteel')
for k in [-1,0,1]:
 box(k*1.091,.018,.876,.943,.588,.046,'venueTrim')
 box(k*1.091,.031,.921,.802,.465,.023,'venueFrame')
 box(k*1.091,.462,.266,.669,.041,.282,'dnPine')
for k in [-1,1]:box(k*1.357,-.274,.853,.063,.065,1.709,'venueFrame')
box(0,-.275,2.107,2.851,.093,.494,'dnPine')
dnPlaque('餐盘回收',0,-.208,2.349,1.574,.308,'dnWhite')
loc(*floorB)
group('DN8B · 03 木饰面柱、米白桌与绿黄座席')
n2=0
u2=[-6.823,-3.142,.531,5.226]
v2=[-5.941,-2.711,.519,3.749,6.979]
colsB=[(-3.142,-2.711),(5.226,-2.711),(-3.142,6.979),(5.226,6.979)]
for i,x in enumerate(u2):
 for j,z in enumerate(v2):
  if (x,z) in colsB:dnColumn(x,z,4.424,'B');continue
  dnTable('B',x,z,i*9+j);n2+=6
for i,x in enumerate([-5.407,-1.854]):
 dnTable('B',x,9.963,2+4*i,True);n2+=4
for u,v,k in [(-7.682,11.844,1.14),(7.363,11.867,1.145),(-8.207,-6.988,.93),(8.249,-6.998,1.021),(-.871,12.013,1.075)]:dnPlant(u,v,k)
group('DN8B · 04 原木条板与暖色吸声吊盘')
box(0,0,4.431,18.127,25.568,.059,'dnWarm')
for k in range(57):
 x=(k-28)*.319
 box(x,.117,4.26,.107,25.309,.177,'venueOak' if k%3 else 'warmOak')
for j in range(7):
 v=-10.914+j*3.633;box(0,v,4.183,18.101,.156,.092,'dnPine')
 for x in [-7.08,-2.36,2.36,7.08]:box(x,v,4.161,1.896,.066,.027,'lamp')
for i,x in enumerate([-6.871,-3.44,-.009,3.422,6.853]):
 for j,z in enumerate([-7.374,-3.756,-.138,3.48,7.098,10.716]):
  if any(hypot(u-x,v-z)<2.616 for u,v in colsB):continue
  dnCeiling(x,z,(j*3+i*5+1),1)
dnReport['two']=dict(entrance=[25.65,-19.],front=list(frontB),spotXZHeading=[*dnAt(F,22.3,-19.)[:2],1.74],seats=n2)
dnReport.update(datum=dnLevel,netDoorHalfWidth=1.558,poolGap=[13.9,18.1])
import json as _dnjson
(out/'dining-layout.json').write_text(_dnjson.dumps(dnReport,ensure_ascii=False,indent=2),'utf8')
print('DN8 real floor and entrance frames:',dnReport,flush=True)
bpy.data.fonts.remove(font7)
