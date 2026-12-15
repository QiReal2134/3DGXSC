"""Rebuild the short-end court/TT relationship from 0421 (89–109 s) and 0422.
Local coordinates follow the rotated pitch frame; the pool doors and the
exterior of the second canteen keep their original control points.
"""
from fittings import *
from atrium import east,side,WEST,SPORT
B=SPORT;CX=-8.40;CZ=-14.835;L=-25.327;E=8.581;Z0=-25.046;Z1=-4.59
GRADE=.15;CEIL=4.51;ZONE=INTERIOR|0x400000
def palette(m):
 for key,ref,tint,solid in [
 ('gameFloor','bhFloor','#d6bc88',True),('cove','bhBase','#354657',True),
 ('ceiling12','archSoffit','#50575a',True),('quiet12','archSoffit','#838887',True),
 ('lining12','bhWall','#dededa',True),('skyDado','bhDado','#6ba5bf',True),
 ('shade12','archFrame','#52595b',False),('blueTop','archSign','#264f93',True),
 ('milkTrim','ivory','#ebedeb',False),('wineTube','bhPad','#a53f46',True),
 ('ochreTube','steel','#d6a24b',True),('redLeather','bhPad','#a62c36',True),
 ('redShade','bhPad','#812730',False),('netBlue','sportMesh','#3b6791',False),
 ('dove','bhWall','#d1d1cb',True),('yellowStep','archStone','#d6bc89',True),
 ('cyanBase','bhDado','#77adbc',True),('tawny','archFrame','#b98743',False),
 ('nut','archFrame','#372f2e',False),('whitePipe','archRail','#eeece5',False),
 ('lightbar','b8Glow','#fcfff8',False),('gymPaint','bhWall','#ece9dd',False),
 ('goldPaint','archSign','#edb54f',False),('cobaltPaint','archSign','#214783',False),
 ('fogPaint','bhDado','#b3cdd8',False),('spruce','b8Jade','#3aa894',False),
 ('lectern','archSoffit','#b4b2ae',True),('newRubber','bhBorder','#434f60',True),
 ('clearPanel','archGlass','#9ebcc1',True),('oyster','b8Wall','#e4e3df',True)]:
  m.mat(key,ref,tint,solid)
 m.lib['lightbar'][16]=5.9
 m.mat('exitLens','b8Glow','#2cf895',False,emission=1.42)
 m.lib['blueTop'][12:14]=[.414,.05]
 m.lib['netBlue'][1]&=~SOLID
def refit_dining(m):
 # Only the rear section yields to the full-height court. Do not scale
 # counters, letters, their equipment, a single table, or the entrance.
 s=m.s
 # The rear wall and wall strips are shortened along the depth, moving
 # the counter return as a unit; x>=21 retains the original door equipment.
 for i in range(880,909):
  b=s[i];v=local(b.v[:,:3]);x=v[:,0];z=v[:,2]
  # End walls, long side trims and soffit have a different depth map
  # from food-service counters and their unbroken fascia.
  side_mask=(z> -7.38)|(z< -25.12)
  dx=np.clip((25.65-x)/25.65,0,1)*8.855
  if i in (885,):dx=x*0+8.855
  else:
   # All kitchen props in the original 0–4 m band are translated rigidly.
   front=(x>4)&(x<20.4)
   dx=np.where(x>20.42,0,dx)
   dx=np.where((x<=4.00)&~side_mask,8.73,dx)
   if i in (901,893,898,889,892,908,903,894,906):
    # anchor the two ends of every long trim; map decorative waves
    # continuously to avoid stretching the counter itself.
    dx=np.where(side_mask,8.855*np.clip((25.65-x)/25.65,0,1),dx)
   dx=np.where(x<.27,8.855,dx)
   if i in (889,892,894,908):
    # The field-facing ends of the counter have been verified to z=-25.28.
    near=(x>2.296)&(x<3.8)&(z<=-7.25)&(z>=-25.264)
    dx=np.where(near,8.73,dx)
  b.v[:,0]+=dx*cos(.36);b.v[:,2]-=dx*sin(.36);b.v[:,8:]=-1
 # Keep three rows of complete six-place sets and the two front short
 # sets. Selection by inter-row gaps avoids cutting chair legs or plates.
 for i in range(909,927):
  b=s[i]
  cut(b,lambda p:p[:,0]<11.78,F)
  if not len(b.t):continue
  v=local(b.v[:,:3]);x=v[:,0];org=np.array([13.344,16.574,19.804,22.788,24.77])
  k=np.abs(x[:,None]-org).argmin(1);dx=np.array([1.064,.565,.137,0.,0.])[k]
  # Far columns and plants were removed with their bases; entrance pots stay.
  b.v[:,0]+=dx*cos(.36);b.v[:,2]-=dx*sin(.36);b.v[:,8:]=-1
 for i in range(927,938):
  b=s[i];v=local(b.v[:,:3]);x=v[:,0]
  if i in (930,935,937):dx=(25.65-x)*8.855/25.65
  else:
   cut(b,lambda p:p[:,0]<9.7,F)
   if not len(b.t):continue
   v=local(b.v[:,:3]);x=v[:,0];dx=np.zeros_like(x)
  b.v[:,0]+=dx*cos(.36);b.v[:,2]-=dx*sin(.36);b.v[:,8:]=-1
 # Keep the 1F street-side opening centred in a continuous glazed wall.
 for i in range(859,866):cutpoly(s[i],rect(25.44,-6.858,26.04,-3.954),frame=F)
 m.group('DN8B · 侧廊门楣与厨房背板',F,INTERIOR)
 m.box(8.771,-16.251,.149,.13,18.499,4.74,'oyster')
 for z in (-6.858,-3.954):
  m.box(25.601,z,.13,.259,.145,4.717,'venueFrame')
 m.box(25.621,-5.406,2.821,.189,2.887,2.017,'venueFrame')
 m.box(25.723,-5.406,3.035,.04,2.887,1.653,'classTransom')
 m.box(25.77,-5.406,2.589,.147,2.851,.368,'b8Bay')
 text(m,'B1  风雨操场',(25.858,-5.406),(0,-1),2.772,.199,'paperWhite',.014)
def clean(m):
 s=m.s
 m.drop(range(596,617),2395,2520,2397,2406,2446,2448,range(637,642),643)
 # Reframe the original marked court and its two baskets, normals included.
 # No rescaling of the 28 x 15 m playing lines or rim elevations.
 for i in range(588,596):
  b=s[i]
  v=local(b.v[:,:3])
  x=CX+(v[:,2]+7.438);z=CZ-(v[:,0]+13.74)
  b.v[:,0]=F[0]+x*cos(.36)+z*sin(.36);b.v[:,2]=F[1]-x*sin(.36)+z*cos(.36)
  b.v[:,3],b.v[:,5]=b.v[:,5].copy(),-b.v[:,3].copy()
  b.v[:,8:]=-1
  if i==590:b.header[9:12]=[.586,.583,.564]
  if i==588:b.header[9:12]=m.lib['gameFloor'][9:12]
  if i==594:b.header[9:12]=m.lib['redLeather'][9:12]
  if i==595:m.drop(i)
 # Strip former 1F soffits, small pillars and edge route lines under the
 # dining room. The slab and lower portal are rebuilt below.
 for i in [618,619,621,622,623,626,630,631,634]:
  b=s[i];v=local(b.v[:,:3]);q=v[b.t].mean(1)
  x,y,z=q.T
  hit=(x>-.15)&(x<25.71)&(z>=-25.672)&(z< -6.987)&(y>-4.008)&(y<.234)
  if i==623:
   # preserve pit bottom and shallow perimeter ribs; replace any rib
   # crossing the open, surveyed sports-porch rectangle.
   hit&=((x<25.422)|(y>-.298))
  if i==630:hit&=(x<25.458)
  if i==634:hit&=(y>-3.906)
  compact(b,~hit)
 # The old retaining wall (two short fixed slots) now opens from the
 # north glass reveal to the pool approach. Do not cut the upper facade.
 for i in [623,624,625,627,629,630,634]:
  cutpoly(s[i],rect(25.431,-21.854,25.731,.942),hs=(-4.031,.164),frame=F)
 # Old direction sign ceiling rods; exterior B1 entrance remains.
 for i in [635,636]:cut(s[i],lambda p:(p[:,2]>-26),F)
 # Exterior structural pier used to pass through the far flight. Relocate it
 # to the unobstructed side of the retaining wall. Leave other columns alone.
 for i in [530,534,535]:
  b=s[i];q=local(b.v[:,:3]);a=(np.abs(q[:,0]+25.65)<.28)&(np.abs(q[:,2]+6.665)<.39)
  shift(b,(*rot((0,2.79),-.36),0),a)
 # Existing lightwell is still reached via its west exit.
 for i in (648,649,650,651,652,653):
  b=s[i];q=local(b.v[:,:3]);a=(np.abs(q[:,0]+33.417)<.38)&(np.abs(q[:,2]+6.692)<.39)
  if np.any(a) and i!=648:shift(b,(*rot((0,2.39),-.36),0),a)
def porch(m):
 # Top opening follows the camera's path over the two shallow steps.
 m.group('BH8 · 乒乓球廊与下沉庭院交界',F,INTERIOR)
 a=side(-6.65);b=side(12.90)
 c=(25.58,-21.854);d=(25.58,.942)
 p=Polygon([c,a,b,d])
 m.prism(p,B-.205,B,'apron')
 for u,v in [(a,c),(b,d)]:
  m.bar(u,v,B,-.153,.148,'oyster')
  m.bar(u,v,B,B+.96,.168,'cyanBase')
  m.bar(u,v,B,B+.123,.182,'cove')
 # Keep the street-side slab overhead at 1F, exactly on the cut footprint.
 m.prism(p,-.273,-.185,'dove')
 # TT ceiling below the dining room, with the opening at the short end.
 m.box((25.58+8.668)/2,-16.25,-.218,25.58-8.668,18.505,.369,'dove')
 m.box((25.58+8.67)/2,-16.25,-.252,25.58-8.67,18.502,.035,'creamwall')
 m.box((25.58+18.28)/2,-5.265,-.232,25.58-18.28,3.49,.384,'dove')
 m.box(13.435,-6.902,-.23,9.729,.213,.383,'dove')
 m.box(13.434,-3.902,-.23,9.731,.817,.383,'dove')
 # No lip at the sports threshold; the only change in grade is in the yard.
 for x in (8.997,17.821,26.447,35.196):
  for z in [-19.69,-10.361,-1.072]:
   if x<11 and z>-3:continue
   if x>30 and z<-19.4:z=-19.44
   if x<24 and z<-19.3:z=-20.635
   if x<11 and z>-15:z=-8.809
   m.box(x,z,B,.455,.49,3.742,'lectern')
   for h in (B+.125,B+1.726,B+3.28):m.box(x,z,h,.462,.496,.016,'seal')
   m.box(x,z,-.525,.537,.58,.253,'dove')
 # Long white conduits, square cable trays and adjustable circular pendants.
 for x in [12.15,17.82,23.393,29.342,34.836]:
  zmin=-21.02 if x<27 else -19.971
  m.bar((x,zmin),(x,-1.13),-.515,-.292,.286,'dove')
  for zz in [-18.7,-14.72,-10.04,-5.91,-2.453]:
   if x<20 and zz>-7:continue
   m.cyl(x,zz,-.663,.019,.184,'shade12',8)
   m.cyl(x,zz,-.767,.139,.116,'shade12',16,.074)
   m.cyl(x,zz,-.781,.127,.015,'lightbar',16)
 for z in [-18.81,-15.68,-8.87]:
  m.bar((8.84,z),(35.529,z),-.41,-.286,.191,'dove')
  m.pipe((9.0,z+.229,-.418),(35.49,z+.229,-.418),.054,'whitePipe',9)
 for z in [-20.274,-10.768,-3.95]:
  for x in [13.83,20.04,25.36,30.86]:
   if x<20 and z>-7:continue
   m.box(x,z,-.612,1.993,.131,.089,'nickel')
   m.box(x,z,-.628,1.86,.09,.017,'lightbar')
   for j in [-.76,.76]:m.cyl(x+j,z,-.547,.011,.334,'satin',6)
 # Primary pipes and hangers above pool route, behind playing area.
 for x in (-21.3,-15.69,-9.891,-4.71,2.4,6.1):
  for z in (-2.77,5.482,10.21):
   if x>-2 and z>0:continue
   m.box(x,z,4.397,1.99,.295,.062,'nickel')
   m.box(x,z,4.379,1.893,.234,.019,'lightbar')
 # Curtain around the lower edge of the cantilever (no hole or tunnel walls).
 for x in (10.69,17.73,24.61):
  m.box(x,-7.088,-.41,6.91,.209,.221,'dove')
 for z in [-18.41,-8.92]:
  m.box(35.476,z,-.619,.041,1.832,.247,'placard')
  text(m,'乒乓球区',(35.509,z),(0,-1),-.492,.156,'paperWhite',.008)
def table(m,x,z,red=False,serial=0):
 m.group('BH8 · 乒乓球桌与弧形支腿',F,INTERIOR)
 leg='wineTube' if red else 'ochreTube'
 for side in (-1,1):
  m.box(x,z+side*.688,B+.705,1.525,1.368,.055,'blueTop')
  m.box(x,z+side*.697,B+.676,1.414,1.301,.029,'shade12')
  m.box(x,z+side*1.361,B+.76,1.526,.018,.0026,'milkTrim')
  for dx in [-.753,0,.753]:m.box(x+dx,z+side*.688,B+.76,.0035 if dx==0 else .019,1.365,.0022,'milkTrim')
  m.box(x+side*.781,z,B+.65,.027,.018,.267,'ink')
  m.box(x+side*.759,z,B+.693,.093,.071,.028,'shade12')
  for t in (-1,1):
   xx=x+side*.538
   path=[(xx,z+t*(1.018-2.036*j/18),B+.031+.636*(1-(1-j/9)**2)) for j in range(19)]
   if t==1:path=[(p,q,B+.651-.52*(1-((q-z)/1.018)**2)) for p,q,h in path]
   m.tube(path,.024,leg,8)
  for dz in [-1.018,1.018]:
   m.box(x+side*.538,z+dz,B,.091,.106,.025,leg)
   m.cyl(x+side*.538,z+dz,B+.019,.024,.031,leg,9)
  for dz in (-.29,.29):m.box(x+side*.537,z+dz,B+.66,.061,.282,.042,leg)
 for dz in [-.637,.637]:
  m.pipe((x-.563,z+dz,B+.583),(x+.563,z+dz,B+.583),.027,leg,8)
 m.face([(x-.783,z,B+.754),(x+.783,z,B+.754),(x+.783,z,B+.914),(x-.783,z,B+.914)],'netBlue',[(0,0),(4.1,0),(4.1,.421),(0,.421)])
 m.box(x,z,B+.907,1.584,.014,.013,'milkTrim')
 # fine net double line avoids vanishing edges in oblique views
 m.box(x,z,B+.76,1.584,.009,.009,'bronzegrey')
def figures(m,o,u,h,k,col,kind=0):
 def pt(x,y):return at(add(o,mul(u,k*x)),h+k*y)
 def stroke(p,r):
  m.tube([pt(*q) for q in p],r*k,col,7)
 def dot(x,y,r):
  p=pt(x,y);v=ortho(u);m.pipe(add(p,(*mul(v,-.018),0)),add(p,(*mul(v,.018),0)),r*k,col,12)
 if kind==0:
  dot(.116,.776,.112);stroke([(.064,.624),(-.131,.326)],.088)
  stroke([(.025,.602),(-.21,.643),(-.281,.473)],.053);stroke([(.016,.579),(.215,.446),(.392,.582)],.054)
  stroke([(-.114,.35),(.077,.309),(.294,.039)],.069);stroke([(-.131,.337),(-.248,.2),(-.467,.19)],.066)
 else:
  dot(.052,.769,.101);stroke([(.018,.638),(-.098,.345)],.093)
  stroke([(.035,.587),(.189,.72),(.28,.942)],.044);stroke([(-.005,.593),(-.203,.492),(-.277,.649)],.044)
  stroke([(-.113,.355),(.181,.27),(.342,.366)],.059);stroke([(-.128,.354),(-.119,.189),(-.268,-.007)],.06)
  dot(.362,.954,.086)
def tablehall(m):
 for j,(x,rows) in enumerate([(32.431,[-17.85,-7.753,-2.37]),(28.499,[-17.85,-7.753,-2.37]),(20.145,[-18.39,-9.61]),(15.612,[-18.39,-9.61])]):
  for k,z in enumerate(rows):table(m,x,z,j%2,j*3+k)
 m.group('BH8 · 运动文化墙与画廊',F,INTERIOR)
 # Banner faces the open aisle. The eastern edge of the pitch is an actual
 # opening, not a solid wall with a decorative picture of the yard.
 for x0,x1,z in [(9.48,25.42,-21.043),(12.42,23.793,-7.19)]:
  m.bar((x0,z),(x1,z),B,-.372,.171,'oyster')
  sg=1 if z<-10 else -1
  for i in range(6):
   x=x0+.93+i*(x1-x0)/8.04
   m.wallshape([(x,B+.003),(x+1.37,B+.003),(x+3.052,-.429),(x+1.7,-.429)],(0,z+sg*.091),(1,0),0,.002,['fogPaint','gymPaint','goldPaint','fogPaint'][i%4])
  y=z+sg*.119
  if z>-10:
   text(m,'文明其精神',((x0+x1)/2+.35,y),(-1,0),-1.702,.494,'cobaltPaint',.035,.048,1.15)
   text(m,'野蛮其体魄',((x0+x1)/2-.479,y),(-1,0),-2.401,.494,'cobaltPaint',.035,.048,1.15)
   figures(m,(x0+1.35,y-.051),(1,0),B+.396,1.793,'goldPaint',0)
   figures(m,(x1-1.366,y-.053),(1,0),B+.373,1.707,'cobaltPaint',1)
  else:
   for i in range(3):
    x=x0+2.83+i*5.12
    figures(m,(x,y+.091),(1,0),B+.45,1.93,['goldPaint','spruce','cobaltPaint'][i],i%2)
  for j in range(3):
   x=x0+1.61+j*(x1-x0)/3.32
   m.bar((x,z),(x,z+sg*2.406),-.741,-.633,.057,'ochreTube')
  for j in range(6):m.bar((x0,z+sg*(.23+.367*j)),(x1,z+sg*(.23+.367*j)),-.692,-.669,.029,'tawny')

def game(m):
 m.group('BH8 · 风雨操场 · 端部开口与高顶',F,ZONE)
 rim=rect(L-.01,Z0,E+.286,Z1)
 m.prism(rim,B+.0015,B+.018,'newRubber')
 # The camera enters from +x. Right-hand padded wall is on the north
 # side (-local Z); two independent stairs sit on the opposite side.
 for a,b,normal in [((L,Z0),(E,Z0),(0,1)),((L,-7.19),(L,Z0),(1,0)),((E-4.114,Z1),(L+4.13,Z1),(0,-1))]:
  u=unit(sub(b,a));o=add(a,mul(normal,-.083));q=add(b,mul(normal,-.083))
  m.bar(o,q,B,CEIL+.088,.168,'lining12')
  def panel(off,y0,y1,t,mat):
   m.bar(add(a,mul(normal,off)),add(b,mul(normal,off)),y0,y1,t,mat)
  panel(.031,B+.023,B+1.405,.058,'skyDado')
  panel(.064,B+.012,B+.147,.07,'cove')
  panel(.054,B+1.391,B+1.423,.05,'skyGrey')
  panel(.052,B+3.212,CEIL-.097,.094,'quiet12')
  panel(.076,B+3.184,B+3.241,.086,'jointTrim')
  # Aligned acoustic panel reveals; small-scale rib detail comes from the
  # PBR layer, not thousands of bright unshaded lines.
  n=ceil(dist(a,b)/1.354)
  for j in range(1,n):
   v=add(mix(a,b,j/n),mul(normal,.1014))
   m.cyl(*v,B+3.224,.0064,CEIL-.14-B-3.224,'shade12',6,cap=False)
  for h in [B+4.3,B+5.41,B+6.52,B+7.63]:panel(.103,h,h+.012,.009,'shade12')
  for j in range(1,1+int(dist(a,b)//2.88)):
   t=(j-.34)/(dist(a,b)//2.88+.35);v=add(mix(a,b,t),mul(normal,.052))
   if normal==(0,1):
    # small ball marks above the blue stripe in 0422
    for k in range(3):
     A=k*tau/3;cent=at(v,B+1.777)
     p=[add(cent,(*mul(u,.153*cos(A+i*.157)),.153*sin(A+i*.157))) for i in range(10)]
     m.tube(p,.014,'cobaltPaint',6)
     p=[add(cent,(*mul(u,.162*t*cos(A+t*.75)),.162*t*sin(A+t*.75))) for t in np.linspace(0,1,6)]
     m.tube(p,.011,'cobaltPaint',6)
   elif normal==(0,-1):
    mat=['wineTube','bluePanel','greenPanel','honeyPanel'][j%4]
    m.bar(add(v,mul(u,-.356)),add(v,mul(u,.356)),B+1.77,B+3.059,.051,mat)
    figures(m,add(v,mul(normal,.043)),u,B+1.971,.846,'milkTrim',j%2)
  for t in (.18,.855):
   v=add(mix(a,b,t),mul(normal,.088))
   m.bar(add(v,mul(u,-.156)),add(v,mul(u,.156)),B+.583,B+.745,.066,'shade12')
   # 0460 and 0461: separate low green markers along the padded wall.
   front=add(v,mul(normal,.035))
   m.bar(add(front,mul(u,-.133)),add(front,mul(u,.133)),B+.6,B+.723,.012,'nut')
   sign=-1 if t<.5 or normal==(1,0) else 1
   arrow=[(-.072,-.009),(.056,-.009),(.033,-.033),(.051,-.041),(.095,0),(.051,.041),(.033,.033),(.056,.009),(-.072,.009)]
   m.wallshape([(s*sign,B+.661+h) for s,h in arrow],front,u,.0065,.009,'exitLens')
 # West alcove for the return stair and separate side entrance at the east.
 m.box((L+E)*.5,(Z0+Z1)*.5,CEIL, E-L+.31,Z1-Z0+.39,.186,'ceiling12')
 m.box(E+.16,(Z0+Z1)*.5,-.308,.277,Z1-Z0,CEIL+.39,'oyster')
 m.box(E+.16,-23.428,B,.278,3.31,4.22,'lining12')
 m.box(E+.191,-23.428,B,.314,3.31,1.411,'skyDado')
 # A balcony-edge facade over the opening and a short return on each side.
 m.box(E-.153,-14.471,-.49,.647,14.497,.513,'dove')
 for i in range(5):
  z=-22.392+4.165*i
  m.box(E-.015,z,2.465,.057,3.73,1.991,'quiet12')
 for i in range(9):
  z=-24.18+2.316*i;m.box(E-.065,z,2.465,.026,.021,1.99,'shade12')
 # Dark acoustic bays and long, segmented luminaires match the camera axis.
 for j in range(24):
  x=L+.581+1.397*j
  m.box(x,CZ,4.156,.224,20.526,.36,'shade12')
  if j%2==0:
   for k in [-1,0,1]:
    z=CZ+k*6.305
    m.box(x+.469,z,4.231,.168,5.825,.222,'ink')
    m.box(x+.469,z,4.209,.117,5.801,.026,'lightbar')
    for dz in (-2.33,2.33):m.cyl(x+.469,z+dz,4.443,.018,.081,'satin',6)
  else:
   for k in (-1,0,1):
    z=CZ+k*6.305;m.cyl(x+.391,z,4.311,.181,.211,'shade12',15)
    m.cyl(x+.391,z,4.299,.151,.016,'lightbar',15)
 # Padded backstand wraps and bracing, not just a red label on the wall.
 for sign in (-1,1):
  x=CX+sign*14.721
  m.box(x,CZ,B+.1,1.766,1.526,.426,'redLeather')
  m.box(x-sign*.496,CZ,B+.125,.63,1.019,.448,'redShade')
  for sd in (-1,1):
   z=CZ+sd*.504
   m.pipe((x+sign*.492,z,B+.483),(x-sign*.323,CZ+sd*.206,B+2.789),.048,'warmWhite',8)
   m.pipe((x+sign*.452,z,B+.447),(x-sign*.345,CZ+sd*.217,B+1.763),.035,'cutSteel',8)
   m.cyl(x+sign*.393,CZ+sd*.674,B+.017,.071,.115,'nut',9)
  for i in range(8):
   x1=x-sign*(.144+.044*i)
   m.box(x1,CZ,B+.478+i*.246,.483,.864-i*.064,.25,'redLeather')
  # Nets taper away from the rim and are attached to its real centre.
  b=m.s[593];v=local(b.v[:,:3]);r=v[(v[:,0]-CX)*sign>0]
  centre=(r[:,0].min()+r[:,0].max())*.5;hmin=float(r[:,1].min())
  for j in range(12):
   A=tau*j/12
   for d in (-1,1):
    m.tube([(centre+rad(A+d*.39*k,.226-k*.032)[0],CZ+rad(A+d*.39*k,.226-k*.032)[1],hmin-.131*k) for k in range(4)],.0049,'milkTrim',5,cap=False)
def stairs12(m):
 # Near yellow run: a true way back to the street between the canteen
 # and the pool. The far stair rises to the open grandstand lightwell.
 m.group('BH8 · 两端黄石阶与开放廊',F,INTERIOR)
 for start,end,z,width in [(8.857,18.279,-5.516,2.577),(-20.968,-30.71,-5.828,2.342)]:
  steps=24;dx=(end-start)/steps
  X=lambda i:start+i*dx
  H=lambda i:B+(GRADE-B)*i/steps
  for j in range(steps):
   h=H(j+1);x=X(j+.5)
   m.box(x,z,max(B-.034,h-.369),abs(dx)+.001,width,h-max(B-.034,h-.369),'yellowStep')
   m.box(X(j+.128),z,h,.041,width-.04,.004,'noslip')
   m.box(X(j+.22),z,h,.024,width-.04,.004,'noslip')
  for u in [-1,0,1]:
   v=z+u*(width/2-.076);r=.026 if u==0 else .029
   for j in range(0,24,3):
    x=X(j+.5);y=H(j+1)
    m.cyl(x,v,y+.002,.026,.943,'brushed',9)
    m.cyl(x,v,y,.061,.031,'satin',10)
   m.pipe((X(.5),v,H(1)+.93),(end,v,.15+.978),r,'brushed',10)
   if u:
    m.pipe((X(.5),v,H(1)+.53),(end,v,.15+.578),.015,'satin',8)
    # Opaque stair cheeks screen the void below. Both ends stay open.
    w=z+u*(width/2+.069)
    m.prism(rect(min(start,end),w-.072,max(start,end),w+.072),B-.047,lambda x,z:H((x-start)/dx)+.472,'dove')
    m.pipe((start,w,B+.369),(end,w,.15+.369),.026,'whitePipe',10)
  for v in [z-width/2-.07,z+width/2+.07]:
   m.box(end,v,B,.181,.241,5.062,'oyster')
  for i in (5,12,19):
   y=H(i+1);m.box(X(i),z,B,.223,width-.14,y-B-.32,'strata')
 # End walls and a finished corridor from the new 1F door to its landing.
 m.box(21.924,-4.127,.15,7.326,.251,4.713,'oyster')
 for x in (10.251,14.914,19.626,23.82):
  m.box(x,-5.551,4.34,.169,1.601,.123,'nickel')
  m.box(x,-5.551,4.32,.122,1.515,.024,'lightbar')
 m.box(21.934,-5.487,.15,7.316,2.832,.029,'deck')
 # 0481 #23640–25200: the west end continues to the outside path.
 # A single open left edge; perimeter.west_link completes the lightwell span.
 m.box(-25.53,-5.812,2.674,.304,2.511,2.18,'oyster')
 for zz in (-7.145,-4.492):m.box(-25.53,zz,-.972,.304,.219,5.854,'oyster')
 m.box(-32.83,-5.842,-.168,4.28,2.562,.318,'deck')
 guard(m,[(-30.711,-7.065),(-39.512,-7.065)],.15,.101,1.005,.112,dense=.121)
 for x in [-31.458,-34.483]:
  m.box(x,-5.863,B,.298,.501,-.148-B,'oyster')
def edit(m):
 palette(m);clean(m);refit_dining(m);porch(m);game(m);stairs12(m);tablehall(m)
 m.stats['raincourt']={'localF_centre':[CX,CZ],'rim_direction':'+/- field X','door':'east short end','clear_height':round(CEIL-B,3),'table_count':10,'tables':'open double rows','stairs_to_grade':2,'outdoor_exit':'F(25.65,-5.41)','west_exit_F':[-39.51,-5.828],'canteen_axis_retained':True}
 print('Indoor sports:',m.stats['raincourt'],flush=True)
