"""0403 00:05–01:25. Bo Zhi entrance -> foyer, west piano and return stair.
The six glazed door leaves and the two-storey window grids are retained.
"""
from fittings import *
Y=.588;D=5.485;U=9.167;EG=.217;R=1.632;Z=-58.287
def palette(m):
 for name,base,col,solid in [
 ('zinc','archFrame','#464649',True),('nameBlue','archSign','#40accc',False),
 ('lobbyNite','lo8Polish','#6e6968',True),('lobbyIvory','hallStone','#c5c1b9',True),
 ('caseTimber','oak','#d2a57e',True),('caseTrim','maple','#bf916b',False),
 ('veneer','oak','#a97b56',True),('wenge','oak','#6a483d',True),
 ('schrome','lo8Steel','#bac2c3',True),('grainWhite','archClad','#edf0ee',True),
 ('deepRed','bookBurgundy','#bf1830',True),('rope','bookBurgundy','#c51427',True),
 ('notice','sheet','#f6f1e9',False),('noteGold','sc8Gold','#dbaf4d',False),
 ('noteInk','archFrame','#565e63',False),('sax','archRail','#e3b66d',False),
 ('keys','ivory','#ede8da',False),('caseType','archSign','#254364',False),
 ('ebony','lo8Black','#1b191d',True),('pianoblack','graphite','#17191b',True),
 ('soundbox','oak','#62523c',True),('wave12','archGlass','#7c9a9f',True),
 ('tealEdge','hallGreen','#35cfaa',False),('moss12','green2','#47754d',False),
 ('orchid12','ivory','#eae9e6',False),('earth12','soil','#584735',False),
 ('sweep12','archStone','#b5b3ab',True),('wafer12','archSoffit','#e5e1dc',True),
 ('grid12','archSoffit','#b8b7b3',False),('steps12','archPaving','#99979a',True),
 ('decoal','lo8Dado','#c5c0b8',True),('layer12','archPaving','#807f7a',True),
 ('led12','lamp','#fef7df',False),('porch12','archStone','#c4c3bc',True),
 ('loam12','lo8Black','#36302a',False)]:
  m.mat(name,base,col,solid)
 for key,values in [('ebony',[.153,.28]),('pianoblack',[.102,.346]),('lobbyNite',[.156,.068]),('schrome',[.202,.794]),('nameBlue',[.274,.238]),('sax',[.272,.694])]:m.lib[key][12:14]=values
 m.lib['led12'][16]=2.86
 m.lib['nameBlue'][16]=.14
 m.lib['tealEdge'][16]=1.02
def clean(m):
 s=m.s
 m.drop(366,367,372,2437,range(1198,1236),range(1254,1261))
 for j in [364,368,369]:
  cut(s[j],lambda p:(p[:,1]<4.11)&(p[:,0]>20.9)&(p[:,0]<38.212)&(p[:,2]>-53.59))
 # Two obsolete benches stood directly on the new ramp and step returns.
 for j in [395,404,406,410,412]:
  cut(s[j],lambda p:(p[:,0]>21.926)&(p[:,0]<41.1)&(p[:,2]<-48.24))
 apron=rect(23.27,-53.125,40.56,-40.864)
 for i in [240,243,250,251,258]:cutpoly(s[i],apron)
 # Cut only 2F's 318 mm slab, not the 3F soffit or walls. Its new edge
 # and the three sides of the stair well are rebuilt below with returns.
 core=rect(22.732,-67.831,26.786,-61.212)
 notch=rect(22.24,-58.601,41.66,-52.996)
 for i in [1482,1486,1496,1498]:
  for p in [core,notch]:cutpoly(s[i],p,(5.166,5.49))
 for i in [*range(1481,1498),1261,1265,1266]:
  cutpoly(s[i],rect(22.351,-61.111,27.452,-60.318),(5.483,9.193))
 m.drop(2505)
 # Same exit sign moved onto the new mezzanine lintel.
def entry(m):
 m.group('27  博知楼 · 主入口与前场')
 # A single continuous dark stone fan joins the garden walk and the steps.
 bank=rect(23.27,-53.125,40.56,-40.864)
 bed=Polygon(loop([(21.23,-48.64),(22.935,-48.77),(23.991,-47.441),(26.06,-45.726),(28.776,-45.172),(31.418,-44.239),(31.558,-41.327),(30.131,-40.066),(23.045,-39.313)],9))
 bed=bed.intersection(bank)
 back=Polygon([(37.461,-53.143),(40.61,-53.143),(40.61,-50.134),(38.873,-50.53),(37.861,-51.128)])
 bed=bed.union(back.intersection(bank))
 paved=bank.difference(bed)
 m.prism(paved,.144,EG,'layer12');m.prism(bed,.141,.231,'juniper')
 m.sheet(bed.buffer(.066).difference(bed).intersection(paved),EG+.002,'granite')
 # Do not put a raised edge across the angle where the path enters the plaza.
 for x,z,w,h in [(23.31,-47.95,2.53,.303),(40.51,-47.865,2.67,.303)]:
  sign=1 if x<30 else -1
  m.prism([(x,z-w/2),(x+sign*.72,z-w/2),(x+sign*.72,z+w/2),(x,z+w/2)],.16,lambda xx,zz:h-(h-EG)*abs(xx-x)/.72,'layer12')
 rng=planting(403)
 for a,b in [((23.75,-52.48),(23.75,-50.22)),((37.901,-52.5),(40.23,-51.913))]:
  for i in range(6):shrub(m,rng,mix(a,b,i/5),.223,.429,.587,'bush',10)
 tree(m,rng,(26.885,-42.806),.223,4.261,.104,True)
 for j in range(13):
  a=j*tau/13;p=add((26.885,-42.806),rad(a,1.041))
  tussock(m,rng,p,.226,.316,.307,'sedge',8)
 for x,z in [(23.966,-49.568),(39.362,-51.545)]:tree(m,rng,(x,z),.222,3.58,.058,False)
 # Interior ground is 0.588 m. North-facing ramp on the west, broad stair
 # to the east. Both finish on the same level landing in front of all doors.
 top=-50.822;end=-46.038;dx=(Y-EG)/(end-top)
 y=lambda z:Y-(z-top)*dx
 m.box(30.953,-52.022,.142,13.458,2.400,Y-.142,'porch12')
 m.box(31.041,-52.93,.581,9.712,.774,.012,'mat')
 for j in range(4):
  z=top+j*.388;h=Y-j*(Y-EG)/4
  m.box(31.953,z+.194,.151,11.414,.388,h-.151,'porch12')
  m.box(31.953,z+.385,h-.034,11.48,.031,.033,'sweep12')
  for o in [.277,.307,.337]:m.box(31.953,z+o,h,11.288,.012,.002,'noslip')
  for xx in np.arange(26.764+(j%2)*.498,37.528,.996):m.box(xx,z+.194,h,.008,.367,.0015,'jointTrim')
 x0=24.224;x1=26.227
 m.prism(rect(x0,top,x1,end),.149,lambda x,z:y(z),'sweep12')
 for i in range(1,9):
  z=top+(end-top)*i/9
  m.box(25.225,z,y(z),1.981,.009,.001,'jointTrim')
 for x in (x0+.075,x1-.075):
  for z in np.linspace(end-.015,top+.064,6):
   m.cyl(x,z,y(z)-.017,.038,.942,'schrome',12)
   m.cyl(x,z,y(z),.093,.039,'satin',14)
   m.cyl(x,z,y(z)+.925,.039,.017,'satin',12)
  for a in [.235,.452,.685,.936]:
   m.pipe((x,end-.015,y(end-.015)+a),(x,top+.064,y(top+.064)+a),.037 if a>.8 else .016,'schrome',11)
  if x>x0+1:continue
  m.box(x,top-.79,Y,.051,.051,.933,'schrome')
  for h in [.235,.452,.685,.936]:
   m.pipe((x,top+.064,Y+h),(x,top-.79,Y+h),.037 if h>.8 else .016,'schrome',11)
 # The short left return stops before the door. It must be possible to
 # turn right with the same collision capsule used elsewhere in the game.
 m.group('27  博知楼 · 雨篷与双语楼名')
 for x in [26.413,35.659]:
  m.box(x,-52.683,Y,.797,.654,3.27,'zinc')
  m.box(x,-52.338,Y+.022,.837,.073,3.148,'anthracite')
  m.box(x,-52.336,Y+.041,.884,.119,.116,'granite')
  m.box(x,-52.287,1.573,.516,.031,.777,'notice')
  m.box(x,-52.257,2.228,.486,.013,.055,'blueTag')
  for i in range(6):m.box(x,-52.254,2.129-.059*i,.389-(i%3)*.052,.011,.006,'noteInk')
 m.box(31.036,-51.992,3.601,10.733,2.926,.426,'zinc')
 m.box(31.036,-50.508,3.551,10.795,.152,.528,'anthracite')
 m.box(31.036,-50.466,4.079,10.849,.221,.048,'nickel')
 m.box(31.036,-50.478,3.536,10.793,.174,.031,'bronzegrey')
 for j in range(33):m.box(31.036,-50.692-.073*j,3.586,10.29,.037,.026,'bronzegrey')
 for x in [26.371,28.706,31.034,33.36,35.722]:
  m.cyl(x,-50.939,3.548,.089,.046,'ink',14)
  m.cyl(x,-50.939,3.542,.07,.009,'led12',14)
 for x in [29.143,30.4,31.744,32.948]:m.box(x,-51.181,4.01,.042,.071,1.052,'bronzegrey')
 for y0 in [4.204,4.859]:m.box(31.036,-51.143,y0,4.001,.061,.031,'bronzegrey')
 text(m,'博 知 楼',(31.036,-51.108),(1,0),4.925,.773,'nameBlue',.057,.12,1.06)
 text(m,'BO ZHI BUILDING',(31.036,-51.108),(1,0),4.29,.231,'nameBlue',.047,.037,1.112)

def balcony(m):
 m.group('LO8 · 博知楼大厅与新挑空',WORLD,INTERIOR)
 # The polished charcoal rectangle ends at the main columns, where the
 # pale circulation floor turns behind the performance bay.
 m.box(32.30,-61.155,.581,21.20,15.69,.006,'lobbyIvory')
 m.box(31.524,-56.478,.584,18.719,6.384,.006,'lobbyNite')
 for i in range(1,17):m.box(22.166+i*1.101,-56.487,.5902,.005,6.329,.001,'jointTrim')
 for i in range(1,6):m.box(31.53,-53.283-i*1.06,.5901,18.67,.005,.001,'jointTrim')
 m.box(31.535,-59.683,.5877,18.765,.036,.005,'satin')
 # Wide two-storey reveal with two tangent returns. No glass across the void.
 a,b=26.061,38.194
 left=arc((a,Z+R),R,pi,pi*1.5,20);right=arc((b,Z+R),R,1.5*pi,2*pi,20)
 p=[(a-R,-53.28)]+left+right+[(b+R,-53.28)]
 void=Polygon(p+[(b+R,-52.966),(a-R,-52.966)])
 beam=rect(22.24,-58.601,41.66,-53.).difference(void)
 m.prism(beam,5.167,D,'grainWhite')
 topglass=LineString(p)
 m.line(p,4.783,5.613,.191,'grainWhite')
 m.line(p,5.61,5.657,.195,'caseTrim')
 m.line(p,5.657,6.577,.027,'wave12')
 m.tube([at(q,6.591) for q in p],.043,'veneer',12)
 m.tube([at(q,5.681) for q in p],.019,'schrome',9)
 for i in range(19):
  x,z=topglass.interpolate(i/18,normalized=True).coords[0]
  m.cyl(x,z,5.64,.019,.957,'schrome',9)
  for h in (5.765,6.454):m.cyl(x,z,h,.037,.045,'schrome',9)
 # Front pair seen in 0403 and matched structural return at the far side.
 for x,z,w,d,top in [(26.417,-58.886,1.189,.952,U),(35.643,-58.886,1.189,.952,U),(27.411,-65.161,.594,.567,5.167),(37.115,-65.161,.594,.567,5.167)]:
  m.box(x,z,Y,w,d,top-Y,'caseTimber')
  m.box(x,z,Y,w+.034,d+.032,.132,'schrome')
  if top==U:
   m.box(x,z,D,w+.017,d+.012,.117,'schrome')
   for q in [-.267,.267]:
    m.box(x+q,z+.5*d,Y+.134,.007,.006,4.072,'caseTrim')
    m.box(x+q,z+.5*d,D+.131,.007,.006,3.541,'caseTrim')
 # Drop-in linear lights and large round ceiling diffusers in the skylit bay.
 m.box(32.305,-55.66,8.671,19.492,4.184,.079,'wafer12')
 for x in [25.29,28.121,31.03,33.957,36.757,39.361]:
  for z in [-57.125,-54.475]:
   m.cyl(x,z,8.633,.086,.041,'satin',14);m.cyl(x,z,8.627,.068,.009,'led12',14)
 for x in [27.925,31.03,34.164]:
  m.cyl(x,-55.916,8.595,.436,.091,'satin',28)
  m.cyl(x,-55.916,8.587,.372,.017,'creamwall',28)
  for k in range(5):
   rr=.121+.047*k;p0=ring((x,-55.916),rr,n=28)
   m.tube([at(p,8.574) for p in p0],.009,'nickel',5)
 # Pale side returns flank the main opening.
 for x,w in [(23.357,1.976),(41.327,2.771)]:
  m.box(x,-56.04,4.803,w,5.031,.288,'wafer12')
  for z in [-54.531,-56.458,-57.588]:
   m.cyl(x,z,4.778,.065,.026,'led12',12)
 # Light strip above the new 2F step head with a visible running exit sign.
 m.box(24.954,-60.531,8.284,.584,.088,.239,'dusk')
 text(m,'安全出口',(24.953,-60.475),(1,0),8.403,.099,'tealEdge',.006)
def grid(m):
 m.group('LO8 · 浅灰格栅吊顶与灯带',WORLD,INTERIOR)
 # Do not put a ceiling through the stair or across the main two-storey void.
 for x0,x1,z0,z1 in [(21.684,42.911,-61.024,-58.665),(27.175,42.911,-68.991,-61.023),(21.684,22.491,-68.991,-61.031)]:
  w=x1-x0;d=z1-z0;cx=(x0+x1)/2;cz=(z0+z1)/2
  m.box(cx,cz,4.943,w,d,.188,'grid12')
  for i in np.arange(x0+.009,x1,.164):m.box(i,cz,4.787,.018,d,.092,'grid12')
  for j in np.arange(z0+.061,z1,.164):m.box(cx,j,4.776,w,.017,.103,'wafer12')
 for x in (23.78,27.829,31.86,35.874,39.92):
  for z in ((-59.965,) if x<27 else (-59.965,-62.768,-66.271)):
   m.box(x,z,4.691,1.343,.231,.116,'wafer12')
   m.box(x,z,4.673,1.217,.158,.024,'led12')
 for x,z in [(25.513,-60.11),(34.128,-62.86),(38.077,-66.373)]:
  m.box(x,z,4.636,.816,.912,.152,'wafer12')
  m.box(x,z,4.615,.698,.739,.029,'slot12')
  for i in range(10):m.box(x-.316+.07*i,z,4.605,.019,.724,.024,'satin')
def flowers(m,p,h,r,rng):
 x,z=p
 for k in range(8):
  u=rad(2.39996*k);v=ortho(u)
  t=add(p,mul(u,r*rng.uniform(.34,.74)));y=h+r*rng.uniform(1.251,2.184)
  mid=at(add(p,mul(u,.151*r)),(h+y)/2)
  m.tube([at(p,h),mid,at(t,y)],.009,'moss12',5)
  for j in range(6):
   q=rad(j*tau/6,.035);m.blob(at(add(t,q),y+.031),(.047,.047,.029),'orchid12',6,3)
  m.blob(at(t,y+.045),(.027,.03,.026),'noteGold',6,3)
  for j in [0,1,2]:
   dot=mix(p,t,(j+1)*.27)
   m.blob(at(add(dot,mul(v,r*.224*(-1)**j)),h+(y-h)*(.16+j*.213)),(.067,.049,.122),'moss12',6,3,.11)
def planter(m):
 m.group('LO8 · 接待绿植长台与红色隔离带',WORLD,INTERIOR)
 rng=planting(1426)
 x,z=31.03,-60.865
 m.box(x,z,Y,5.412,1.31,.119,'loam12')
 m.box(x,z,Y+.112,5.588,1.432,.899,'wenge')
 m.box(x,z,Y+1.01,5.626,1.475,.067,'sax')
 m.box(x,z,Y+1.067,5.432,1.309,.035,'earth12')
 for j in range(1,9):m.box(x+5.588*(j/9-.5),z+.719,Y+.112,.011,.013,.894,'loam12')
 for i in range(10):
  px=x-2.426+.542*i
  m.cyl(px,z+.37,Y+1.069,.166,.202,'porch12',14,.191)
  shrub(m,rng,(px,z+.37),Y+1.178,.329,.421,'moss12',8)
  if i in [0,2,4,6,8]:flowers(m,(px,z+.37),Y+1.21,.35,rng)
  shrub(m,rng,(px,z-.27),Y+1.074,.509,1.061,'bush',14)
 for i in range(4):
  xx=28.114+1.944*i;zz=-59.714
  m.cyl(xx,zz,Y,.192,.024,'schrome',18,.177)
  m.cyl(xx,zz,Y+.024,.142,.043,'satin',16,.054)
  m.cyl(xx,zz,Y+.059,.026,.889,'schrome',10)
  m.cyl(xx,zz,Y+.901,.052,.109,'schrome',12)
  if i<3:
   for j in range(6):
    h1=lambda k:Y+.933-.057*sin(pi*k/6)
    a=xx+j*.324;b=a+.324
    m.wallshape([(a,h1(j)),(b,h1(j+1)),(b,h1(j+1)+.057),(a,h1(j)+.057)],(0,zz),(1,0),-.01,.01,'rope')
 # Two poster stands, angled toward each wing of the lobby.
 for x0,an in [(26.055,-.088),(36.041,.06)]:
  ux=rad(an);v=ortho(ux)
  def proj(u,w=0):return add((x0,-58.135),add(mul(ux,u),mul(v,w)))
  for dx in [-.44,.44]:
   a=proj(dx-.426);b=proj(dx+.426)
   m.bar(a,b,Y+.182,Y+1.523,.039,'notice')
   for h in [Y+.161,Y+1.522]:m.bar(a,b,h,h+.036,.052,'schrome')
   for k in [-.414,.414]:
    pos=proj(dx+k)
    m.cyl(*pos,Y+.097,.015,1.545,'schrome',9)
    m.cyl(*pos,Y+1.635,.024,.076,'sax',9)
    m.bar(proj(dx+k,-.192),proj(dx+k,.177),Y+.069,Y+.103,.043,'satin')
    for off in [-.144,.144]:m.cyl(*proj(dx+k,off),Y,.035,.073,'ink',8)
   for k in [-.396,.396]:m.bar(proj(dx+k-.013,.027),proj(dx+k+.013,.027),Y+.189,Y+1.52,.011,'deepRed')
   m.bar(proj(dx-.391,.026),proj(dx+.391,.026),Y+.221,Y+.27,.006,'deepRed')
   m.bar(proj(dx-.296,.026),proj(dx+.296,.026),Y+1.397,Y+1.431,.006,'paperWhite' if dx<0 else 'deepRed')
   for j in range(24):
    h=Y+1.261-j*.037
    m.bar(proj(dx-.323,.027),proj(dx+rng.uniform(.17,.337),.027),h,h+.005,.006,'noteInk')
def showcase(m):
 m.group('LO8 · 创意创新中心圆角展窗',WORLD,INTERIOR)
 # When entering from the garden the piano and the large rounded display
 # are to the left and the existing corridor passes behind the rounded end.
 U0=(0,-1);w0=-56.335;o=(22.388,w0)
 window=rq(.037,2.633,3.894,2.129,.731,11)
 wall=rect(-2.825,Y,2.948,4.904)
 m.wallshape(wall.difference(window),o,U0,-.258,.008,'caseTimber')
 for d,th,ma,ex in [(.144,.022,'paperWhite',.023),(.023,.087,'grainWhite',.022),(-.064,.022,'zinc',-.021)]:
  m.wallshape(window.buffer(d).difference(window.buffer(d-th)),o,U0,ex-.023,ex,ma)
 m.wallshape(window.buffer(-.068),o,U0,-.189,-.156,'wave12')
 m.wallshape(window.buffer(-.062),o,U0,-.244,-.223,'slate')
 # Recessed models and spot illumination, inside rather than pasted decals.
 for k in range(10):
  z=-54.87-.328*k;h=.217+(k*47%13)*.038
  m.box(22.199,z,1.917,.117,.226,h,'granite' if k%2 else 'caseTrim')
  for y in np.arange(1.994,1.907+h,.079):
   m.box(22.261,z,y,.009,.207,.019,'satin')
 for z in [-55.23,-56.31,-57.40]:
  m.box(22.215,z,3.568,.062,.546,.022,'led12')
 m.box(22.348,-56.418,Y,.135,5.617,.127,'schrome')
 # Tall blue lettering, small vertical English line as in 0403.
 for j,c in enumerate('创意创新中心'):
  text(m,c,(22.417,-58.754),U0,3.671-.391*j,.327,'caseType',.032,aspect=.997)
 cx=0;words=[]
 for c in 'CREATIVE INNOVATION CENTER':
  shape,w=glyph(c,'arialbd.ttf')
  if not shape.is_empty:words.append(affinity.translate(shape,cx,0))
  cx+=w+.109
 q=unary_union(words);q=affinity.rotate(q,-90,origin=(0,0))
 sx,sy,tx,ty=q.bounds
 q=affinity.translate(q,-(tx+sx)/2,-(sy+ty)/2)
 q=affinity.scale(q,.156,2.265/(ty-sy),origin=(0,0))
 m.wallshape(affinity.translate(q,0,2.706),(22.414,-59.018),U0,.001,.019,'caseType')
 m.cyl(22.056,-59.207,Y,.379,4.275,'wafer12',22)
 m.cyl(22.056,-59.207,Y,.383,1.472,'decoal',22)
 m.cyl(22.056,-59.207,Y,.388,.113,'schrome',22)
 m.box(22.017,-56.175,5.494,.414,5.72,3.615,'caseTimber')
 # Opposite end of the hall: the glazed wall and two slim poster frames.
 for z in [-54.583,-57.337]:
  m.box(41.784,z,Y,.159,2.649,4.442,'caseTimber')
  m.box(41.691,z,1.562,.053,2.133,1.637,'zinc')
  m.box(41.651,z,1.656,.019,1.948,1.451,'notice')
  m.box(41.636,z,2.813,.01,1.856,.147,'blueTag')
  for i in range(8):m.box(41.634,z,2.588-.096*i,.012,1.723-.151*(i%3),.016,'noteInk')
 for x in [23.482,38.293,40.685]:
  z=-54.214;rng=planting(int(93*x));m.cyl(x,z,Y,.217,.623,'porch12',20,.325)
  m.cyl(x,z,Y+.598,.339,.055,'paperWhite',20,.343)
  m.cyl(x,z,Y+.645,.292,.016,'earth12',22)
  shrub(m,rng,(x,z),Y+.618,.54,.932,'moss12',17)
def piano(m):
 m.group('LO8 · 三角钢琴与琴凳',WORLD,INTERIOR)
 # X is the long axis. 88 keyed notes, curved tail toward the window.
 x,z=24.654,-56.427
 y=Y+.005
 outline=[(x-.029,z-.754),(x-.029,z+.743),(x-.913,z+.74),
 (x-1.287,z+.707),(x-1.526,z+.644),(x-1.65,z+.498),(x-1.709,z+.296),(x-1.681,z+.102),
 (x-1.565,z-.067),(x-1.335,z-.181),(x-1.002,z-.305),(x-.846,z-.462),(x-.778,z-.681),(x-.694,z-.746)]
 shape=Polygon(cr(outline[2:],4)+[outline[0],outline[1]]).buffer(0)
 m.prism(shape,y+.643,y+.732,'ebony')
 m.prism(shape.difference(shape.buffer(-.042)),y+.715,y+.951,'pianoblack')
 m.prism(shape.buffer(-.051),y+.717,y+.743,'soundbox')
 for i in range(28):
  zz=z+.607-i*.041
  l=max(.23,1.397-i*.032);m.pipe((x-.126,zz,y+.749),(x-l,zz,y+.752),.0025,'sax',5)
 def lid(u,v):return y+.953+.154*(z+.745-v)
 m.prism(shape.buffer(.012),lid,lambda u,v:lid(u,v)+.032,'pianoblack')
 m.pipe((x-.584,z-.638,y+.745),(x-.49,z-.577,lid(x,z-.577)),.013,'ebony',8)
 for a,b in [(x+.041,z+.672),(x+.041,z-.672),(x-1.434,z+.301)]:
  m.box(a,b,y+.053,.062,.076,.574,'ebony')
  m.box(a,b,y+.478,.103,.118,.176,'pianoblack')
  m.cyl(a,b,y+.026,.052,.063,'sax',10)
  m.pipe((a,b-.022,y+.034),(a,b+.024,y+.034),.036,'ink',9)
 m.box(x+.107,z,y+.643,.356,1.501,.051,'ebony')
 for k in [-1,1]:m.box(x+.109,z+k*.689,y+.69,.329,.103,.137,'pianoblack')
 m.box(x-.012,z,y+.686,.094,1.348,.207,'pianoblack')
 for i in range(52):
  zz=z+.618-i*.02425
  m.box(x+.151,zz,y+.698,.194,.0234,.029,'keys')
  if i<51 and (i+5)%7 not in [2,6]:
   m.box(x+.109,zz-.0121,y+.725,.113,.0139,.023,'pianoblack')
 m.box(x+.06,z,y+.793,.015,.192,.018,'sax')
 for dz in [-.112,.112]:m.box(x-.075,z+dz,y+.143,.038,.026,.509,'ebony')
 m.box(x-.065,z,y+.109,.144,.331,.049,'pianoblack')
 for k in [-1,0,1]:m.box(x+.018,z+k*.063,y+.101,.146,.032,.028,'sax')
 # Upholstered bench, feet, brass adjusters and six inset buttons.
 for dx in [-.111,.111]:
  for dz in [-.256,.256]:
   m.box(x+.782+dx,z+dz,y,.047,.052,.407,'ebony')
   m.box(x+.782+dx,z+dz,y,.051,.056,.029,'sax')
 m.box(x+.782,z,y+.395,.352,.63,.066,'pianoblack')
 m.prism(rq(x+.782,z,.337,.627,.048),y+.454,y+.505,'ebony')
 for dx in [-.081,.081]:
  for dz in [-.176,0,.176]:m.cyl(x+.782+dx,z+dz,y+.504,.012,.003,'loam12',8)
def artwork(m,x,z,u,y=2.779,w=1.069):
 # Graphic miniature landscapes; no photographs or faces are embedded.
 v=ortho(u);o=(x,z);p0=rect(-w*.5,y-.364,w*.5,y+.364)
 m.wallshape(p0,o,u,-.016,.022,'caseTrim')
 m.wallshape(p0.buffer(-.036),o,u,.022,.037,'notice')
 m.wallshape(rect(-w*.391,y-.269,w*.391,y+.245),o,u,.036,.044,'psBlue')
 m.wallshape(Point(.205*w,y+.129).buffer(.069,quad_segs=6),o,u,.043,.052,'noteGold')
 for j,ma in enumerate(['creamwall','placard','bush']):
  pts=[(-w*.391,y-.269),(w*.391,y-.269)]
  for i in range(8,-1,-1):pts.append((w*.391*(i/4-1),y+.016+sin(i*2.05+j*.928)*.066-.084*j))
  m.wallshape(pts,o,u,.053+.005*j,.057+.005*j,ma)

def side_stair(m):
 m.group('LO8 · 大厅西侧双跑梯与候梯廊',WORLD,INTERIOR)
 # 0403, c.80s: to the right of the display, not through its glass.
 # This return stair occupies previously empty service space, outside 202.
 left=22.732;right=26.786;middle=(left+right)*.5
 entry=-61.212;run=4.621;mid=entry-run;rear=-67.831
 half=(Y+D)*.5;rise=(D-Y)/30;step=run/15
 for x in [left-.078,right+.078]:
  m.box(x,(entry+rear)/2,Y,.15,entry-rear,8.574,'wafer12')
  m.box(x,(entry+rear)/2,Y,.201,entry-rear,1.38,'decoal')
  m.box(x,(entry+rear)/2,Y,.213,entry-rear,.096,'schrome')
 m.box((left+right)/2,rear-.095,Y,right-left+.44,.184,half-Y-.1,'decoal')
 m.box((left+right)/2,rear-.095,half+3.116,right-left+.44,.184,2.966,'wafer12')
 frameglass(m,(left,rear-.068),(right,rear-.068),half-.11,half+3.12,6,2.742,'anthracite','classTransom',.064)
 m.box(middle,mid-1,half-.197,right-left,2.001,.197,'steps12')
 for j in range(2):
  start,end=(entry,mid) if j==0 else (mid,entry)
  x0,x1=(left,middle-.039) if j==0 else (middle+.039,right)
  x=(x0+x1)*.5;w=x1-x0
  base=Y+j*(D-Y)/2
  ZL=lambda i:start+(end-start)*i/15
  for i in range(15):
   yy=base+rise*(i+1)
   m.box(x,ZL(i+.5),yy-.296,w,step+.0007,.296,'steps12')
   m.box(x,ZL(i+.014),yy-.032,w+.004,.039,.031,'sweep12')
   for l in [.184,.272]:m.box(x,ZL(i+l),yy,w-.094,.011,.002,'noslip')
  for xx in [x0+.073,x1-.073]:
   m.pipe((xx,start,base+1.008),(xx,end,base+rise*15+1.008),.033,'schrome',10)
   m.pipe((xx,start,base+.231),(xx,end,base+rise*15+.231),.014,'satin',8)
   for k in range(31):
    i=min(14.99,.126+.491*k)
    hh=base+rise*(int(i)+1)
    m.cyl(xx,ZL(i),hh,.014 if k%5 else .024,base+rise*i+1.008-hh,'schrome' if k%5==0 else 'satin',8,cap=False)
 # Solid riser plate below the second leaf on 1F, and a full-height
 # guard at the 2F return edge. There is no invisible plane across either landing.
 m.box((middle+right)*.5,entry+.068,Y,right-middle+.188,.163,4.582,'wafer12')
 m.box((middle+right)*.5,entry+.163,Y,right-middle+.193,.063,1.367,'decoal')
 m.box((middle+right)*.5,entry+.206,Y,right-middle+.211,.043,.109,'schrome')
 m.box(middle,entry-2.242,Y,.116,4.415,1.462,'decoal')
 artwork(m,25.777,entry+.201,(1,0),2.891,.983)
 m.box(25.791,entry+.246,2.161,.59,.025,.189,'placard')
 text(m,'博知楼  1F',(25.791,entry+.266),(1,0),2.251,.078,'paperWhite',.008)
 m.box(25.096,entry+.249,.985,.263,.028,.106,'tealEdge')
 guard(m,[(left,entry+.025),(middle,entry+.025),(middle,entry-.619)],D,.096,1.003,.124,'decoal','grainWhite',.123,'schrome')
 m.box(middle,entry+.121,4.284,4.423,.233,.861,'wafer12')
 m.box(middle,entry+.247,4.347,4.06,.046,.493,'slot12')
 for j in range(12):m.box(middle,entry+.281,4.36+.039*j,4.008,.034,.017,'satin')
 m.box(middle,entry+.069,8.317,4.519,.301,.851,'wafer12')
 # Floor returns and soffit over the half-landing.
 m.box(middle,entry+.014,5.154,right-left+.108,.041,.322,'decoal')
 for x in (23.728,25.893):
  for z in (-66.73,-62.642):
   m.box(x,z,8.873,.147,1.286,.128,'wafer12')
   m.box(x,z,8.863,.127,1.257,.019,'led12')
 # North-facing rooms and stair corridor in the background of the shot.
 m.box(27.276,-65.963,Y,.171,6.045,4.577,'wafer12')
 m.box(27.276,-65.963,Y,.205,6.045,1.343,'decoal')
 for x in [33.364,38.673]:
  m.box(x,-65.781,Y,.169,6.346,4.577,'wafer12')
  m.box(x,-65.781,Y,.198,6.348,1.345,'decoal')
  m.box(x,-65.781,Y,.203,6.348,.104,'schrome')
 for x in [29.13,32.485,34.247,37.828,39.637,42.341]:
  m.box(x,-63.781,Y,1.583,.146,4.577,'wafer12')
  m.box(x,-63.694,Y,1.58,.038,1.382,'decoal')
  m.box(x,-63.671,Y,1.58,.033,.108,'schrome')
 for a,b in [(29.919,31.705),(35.037,37.048),(40.435,41.546)]:
  m.box((a+b)/2,-63.726,3.178,b-a,.157,1.985,'wafer12')
  for x in (a,b):m.box(x,-63.74,Y,.064,.154,2.741,'anthracite')
  m.box((a+b)/2,-63.726,3.086,b-a,.126,.119,'anthracite')
 for x in [28.85,34.24,37.69,42.281]:artwork(m,x,-63.687,(1,0),2.643,.925)
def edit(m):
 palette(m);clean(m);entry(m);balcony(m);grid(m);showcase(m);piano(m);planter(m);side_stair(m)
 m.stats['bozhi']={'doors':[[x,-53.323] for x in [28.23,31.03,33.83]],'ramp_axis':'-Z','ramp_x':25.225,'plaza':EG,'stone':Y,'balcony':D,'piano':[24.654,-56.427],'display':[22.388,-56.335],'new_stair':[[23.725,-61.212],[23.725,-66.776],[25.799,-66.776],[25.799,-61.212]]}
 print('Bo Zhi:',m.stats['bozhi'],flush=True)
