"""0417–19 / 0421 / 0454–56: the threshold, teaching hall and rear window bay.
The room is a single authored CL8H template; instance offsets must not be baked
into the runtime file. Surveyed handedness: from the rear door facing the window,
the chalk wall and lockers are on the left and chairs face to the right.
"""
from fittings import *
from entry import artwork
H=5.493
def palette(m):
 for key,base,col,solid in [
 ('whiteSteel','archFrame','#ecece7',True),('edgeWhite','archFrame','#e1e2df',False),
 ('porcelain','skim','#e1e3df',True),('bookpaper','sheet','#f8f7ef',False),
 ('ply12','maple','#e2d5b5',True),('endgrain','oak','#d1bd92',False),
 ('mesh12','felt','#27292c',True),('nylon12','graphite','#202428',False),
 ('cast12','lo8Steel','#c5c6c4',False),('peg','graphite','#596068',False),
 ('duckblue','archSign','#42758a',False),('orange12','bookBurgundy','#ec6d3d',False),
 ('week12','archSign','#206caf',False),('gold12','sc8Gold','#daa94e',False),
 ('jade12','archSign','#36846e',False),('wax12','lo8Polish','#807f7e',False),
 ('blueWax','hallBlue','#75acb8',False),('dado12','lo8Dado','#bbb7ae',False),
 ('paleWall','skim','#e8e7e2',True),('kick12','archFrame','#343638',False),
 ('service12','archFrame','#d3d4d1',False),('light12','lamp','#fffdf7',False),
 ('running12','archSign','#26df9f',False),('rustpot','oak','#684836',True),
 ('plantPot','archClad','#e3e1d8',True),('slip12','archPaving','#676864',False),
 ('safetyGlass','classTransom','#d2e5e5',True),('shopGlass','classTransom','#c0d7e7',False),
 ('pipe12','archFrame','#c1c3c3',False),('plastic12','archFrame','#eeeae0',False),
 ('chalkpin','ivory','#edd171',False),('bamboo','grass','#638c45',False),
 ('coolLight','archSign','#b4f4fa',False),('smoke12','archFrame','#544d4b',False)]:
  m.mat(key,base,col,solid)
 for k,r,metal in [('whiteSteel',.365,.14),('cast12',.17,.82),('edgeWhite',.3,.1),('nylon12',.404,.02),('wax12',.249,.049),('blueWax',.271,.058),('porcelain',.32,.051),('ply12',.48,.05),('plastic12',.28,.08),('safetyGlass',.106,.085)]:m.lib[k][12:14]=[r,metal]
 m.lib['running12'][16]=1.6;m.lib['coolLight'][16]=.52;m.lib['light12'][16]=2.01
 m.lib['safetyGlass'][14]=.149;m.lib['shopGlass'][14]=.22

def position(m):
 s=m.s
 # Move the whole window-side run as one, including the covers, pencils,
 # bags, books, flasks and *all* contact feet. No partial triangles.
 count=0;dx=.624
 for j in [*range(744,761),*range(2555,2580)]:
  b=s[j];p=b.v[:,2]<-21.65
  assert b.name.startswith('CL8H')
  assert not np.any(p[b.t].any(1)!=p[b.t].all(1)),(j,b.name)
  count+=int(p.sum())
  shift(b,(dx,0,0),p)
 assert s[747].v[:,0].max()<25.46  # lectern step starts at 25.989
 # Wall split AC in the opposite corner, and the original dispenser bodies.
 # Only their small bounding islands are retired, not the front AV equipment.
 for j in [713,714,718,720,727]:
  cut(s[j],lambda p:(p[:,0]<17.14)&(p[:,2]<-23.5))
 for j in [732,737,739,740]:
  cut(s[j],lambda p:(p[:,0]<17.19)&(p[:,2]>-17.11)&(p[:,2]<-16.63))
 # Retire old ambient-occlusion charts for the rear wall & moved floor
 # furniture, whole quads only. Never interpolate a retired chart id.
 for j in (661,662):
  s[j].v[:,8:]=-1
 for j in (2,3,9):s[659].v[j*24:(j+1)*24,8:]=-1
 m.stats['classroom']={'template':'203','copies':7,'seats_per_room':42,'moved_vertices':count,'window_bank_dx':dx,
 'rear_office_XZ':[18.012,-22.761],'rear_door_XZ':[17.87,-16.25],'entry_axis':'-Z','wall_board':'v11.1 original retained'}

def back(m):
 m.group('CL8H · 12 后门饮水与双扇文件柜',WORLD,INTERIOR)
 h=H
 # White floor-standing dispenser, twin spouts and catch tray.
 x,z=16.851,-16.849
 m.prism(rq(x,z,.44,.392,.026),h,h+.069,'peg')
 m.prism(rq(x,z,.478,.431,.024),h+.066,h+.582,'porcelain')
 m.box(x-.127,z,h+.567,.221,.424,.359,'porcelain')
 for q in [-.191,.191]:m.box(x+.038,z+q,h+.569,.375,.041,.352,'edgeWhite')
 m.box(x+.002,z,h+.905,.493,.445,.372,'porcelain')
 m.box(x+.257,z,h+.999,.024,.263,.162,'nylon12')
 m.box(x+.271,z,h+1.055,.006,.181,.055,'duckblue')
 for i in range(4):
  m.box(x+.276,z+.057-.038*i,h+1.061,.005,.017,.028,'coolLight')
 m.box(x+.112,z,h+.585,.324,.367,.044,'edgeWhite')
 for i in range(12):
  m.box(x+.135,z-.138+.025*i,h+.629,.187,.012,.002,'peg')
 for q,col in [(-.076,'orange12'),(.076,'week12')]:
  m.cyl(x+.156,z+q,h+.851,.021,.073,'cast12',10)
  m.box(x+.188,z+q,h+.869,.072,.037,.056,'plastic12')
  m.box(x+.226,z+q,h+.887,.009,.03,.019,col)
 m.prism(rq(x+.004,z,.502,.456,.023),h+1.276,h+1.305,'plastic12')
 # Two pairs of doors, vertically aligned pulls, award and loose sheets.
 x=16.838;z=-17.642
 m.box(x-.031,z,h,.39,.863,.076,'peg')
 m.box(x,z,h+.069,.459,.916,1.253,'porcelain')
 for a,b in [(.081,.942),(.953,1.307)]:
  for sign in (-1,1):
   m.box(x+.232,z+sign*.227,h+a,.031,.445,b-a,'whiteSteel')
   y=h+(a+b)*.5;zz=z+sign*.058
   m.box(x+.268,zz,y-.076,.022,.015,.152,'peg')
   for v in (-.064,.064):m.box(x+.255,zz,y+v,.038,.014,.014,'cast12')
 m.box(x,z,h+1.322,.477,.94,.022,'edgeWhite')
 for i in range(4):m.box(x+.052,z-.112,h+1.344+i*.0027,.249,.31,.0026,'bookpaper',-.1+i*.049)
 for a in np.arange(9):
  m.box(x+.058,z-.1,h+1.355,.169-.029*(a%3),.002,.001,'peg',.078)
  z-=.012
 z=-17.538
 # Slightly raked frame with gilt inset and a small red seal.
 def tilted(q,Y,d=0):return (x-.05+d-.216*(Y-1.344),z+q,h+Y)
 def slab(width,lo,hi,d,ma):
  m.face([tilted(-width/2,lo,d),tilted(width/2,lo,d),tilted(width/2,hi,d),tilted(-width/2,hi,d)],ma)
 slab(.458,1.344,1.647,0,'caseTrim');slab(.428,1.36,1.632,.006,'gold12')
 for i in range(5):slab(.267-.02*(i%3),1.562-.026*i,1.568-.026*i,.009,'smoke12')
 m.blob(tilted(-.136,1.412,.011),(.008,.021,.021),'orange12',10,5)
 # A white magnetic strip mounted BELOW the chalk panorama, not over it.
 m.group('CL8H · 12 黑板下展板与贴纸',WORLD,INTERIOR)
 m.box(16.592,-20.361,h+.28,.042,3.934,.678,'edgeWhite')
 m.box(16.619,-20.361,h+.294,.016,3.903,.649,'bookpaper')
 for i,z in enumerate([-18.993,-21.784]):
  x=16.636;yy=h+.613
  m.box(x,z,yy-.285,.01,.481,.551,'notice')
  m.box(x+.009,z,yy+.178,.009,.46,.071,['week12','jade12'][i])
  for j in range(4):
   for k in range(5):
    zz=z-.165+.082*k;hh=yy+.103-.096*j
    c=['gold12','jade12','week12','orange12'][(2*k+j+i)%4]
    m.pipe((x+.014,zz,hh),(x+.019,zz,hh),.022,c,8)
    m.box(x+.019,zz,hh-.037,.004,.044,.006,'peg')
  for az in [-.196,.196]:m.pipe((x+.011,z+az,yy+.237),(x+.023,z+az,yy+.237),.009,'orange12',8)
 m.box(16.637,-21.273,h+.623,.006,.099,.114,'chalkpin')
 m.box(16.611,-21.664,h+.198,.063,.112,.082,'plastic12')
 for zz in (-21.683,-21.646):m.box(16.646,zz,h+.241,.005,.01,.021,'peg')
 m.tube([(16.656,-21.67,h+.248),(16.685,-21.698,h+.109),(16.689,-21.811,h+.018),(16.72,-22.669,h+.009),(16.869,-23.391,h+.024)],.006,'edgeWhite',6)


def office(m):
 h=H;x=18.012;z=-22.761
 m.group('CL8H · 12 窗旁办公桌与走线口',WORLD,INTERIOR)
 # The rectangular tube end, not the long face, is visible from the back door.
 for a in [-1,1]:
  k=z+a*.749
  for u in [-.322,.322]:
   m.box(x+u,k,h+.022,.047,.046,.686,'whiteSteel')
   m.box(x+u,k,h,.046,.048,.012,'nylon12')
  for Y in [.009,.673]:m.box(x,k,h+Y,.694,.048,.043,'whiteSteel')
 for u in [-.316,.316]:m.box(x+u,z,h+.658,.04,1.451,.059,'whiteSteel')
 m.prism(rq(x,z,.738,1.604,.009),h+.718,h+.753,'ply12')
 m.box(x,z+.802,h+.721,.726,.003,.028,'endgrain')
 m.cyl(x+.225,z+.12,h+.753,.036,.002,'peg',24)
 m.cyl(x+.225,z+.12,h+.755,.03,.001,'endgrain',24)
 m.box(x+.238,z+.12,h+.756,.013,.031,.001,'nylon12')
 # Angled black mesh task chair, five casters and the curved nape rest.
 m.group('CL8H · 12 五爪转椅与弧形头枕',WORLD,INTERIOR)
 x,z,a=17.153,-22.585,.031
 def Q(dx,dz,dy):return at(add((x,z),rot((dx,dz),a)),h+dy)
 def rod(i,j,r,key='cast12',r2=None):m.pipe(Q(*i),Q(*j),r,key,10,r2)
 for j in range(5):
  angle=j*tau/5+.11;u=rad(angle);v=ortho(u)
  A=mul(u,.318);B=mul(u,.282)
  rod((0,0,.159),(*B,.114),.022,'cast12',.013)
  rod((*B,.114),(*A,.078),.014)
  rod((*A,.077),(*A,.041),.012,'peg')
  for s in [-1,1]:
   p=add(A,mul(v,.008*s));q=add(A,mul(v,.025*s))
   rod((*p,.032),(*q,.032),.032,'nylon12')
   r=add(q,mul(v,.002*s));rod((*q,.032),(*r,.032),.011,'peg')
 for y,r,t,mt in [(.095,.042,.143,'cast12'),(.231,.029,.121,'cast12'),(.313,.053,.057,'nylon12'),(.359,.122,.037,'peg')]:m.cyl(x,z,h+y,r,t,mt,14)
 m.prism(rq(x+.027,z,.486,.504,.083,7),h+.391,h+.437,'nylon12')
 m.prism(rq(x+.033,z,.498,.511,.081,8),h+.436,h+.482,'mesh12')
 m.blob(Q(.027,0,.478),(.242,.252,.025),'mesh12',16,6)
 for s in [-1,1]:
  rod((.053,s*.11,.395),(.087,s*.269,.417),.022,'nylon12')
  rod((.087,s*.269,.412),(.092,s*.269,.663),.017,'nylon12')
  rod((.088,s*.269,.652),(-.108,s*.264,.651),.016,'nylon12')
  m.prism(rq(x+.039,z+.266*s,.317,.067,.028),h+.654,h+.689,'nylon12')
  rod((-.105,s*.109,.392),(-.207,s*.154,.471),.022,'peg')
  rod((-.207,s*.154,.471),(-.184,s*.146,.728),.02,'nylon12')
 # Sweep lumbar band in two directions; varying the back width avoids a box.
 def surf(d,v):
  k=.205+.02*cos((v-.17)*pi)-.034*v**8
  return Q(-.199-.114*v+.059*sin(v*pi)+.048*d*d,d*k,.477+v*.561-.041*d**4*v**7)
 n=10
 for j in range(n):
  y0=j/n;y1=(j+1)/n
  for i in range(n):
   d=2*i/n-1;e=2*(i+1)/n-1
   m.face([surf(d,y0),surf(e,y0),surf(e,y1),surf(d,y1)],'mesh12')
 for s in [-1,1]:
  m.tube([surf(s,j/n) for j in range(n+1)],.017,'nylon12',8)
  m.tube([surf(2*j/n-1,.5+s*.5) for j in range(n+1)],.018,'nylon12',8)
 rod((-.304,0,1.007),(-.31,0,1.166),.028,'peg')
 m.blob(Q(-.288,0,1.159),(.082,.166,.092),'mesh12',16,8)
 for s in [-1,1]:rod((-.272,s*.131,1.178),(-.233,s*.152,1.2),.025,'nylon12')
def window(m):
 m.group('CL8H · 12 窗边矮书柜与落地机',WORLD,INTERIOR)
 h=H;x=16.801;z=-23.404
 m.box(x-.161,z,h,.028,.719,1.477,'porcelain')
 for zz in [z-.349,z+.349]:m.box(x,zz,h,.361,.029,1.477,'whiteSteel')
 for j in range(6):m.box(x,z,h+.035+j*.282,.36,.686,.026,'whiteSteel')
 m.box(x+.187,z,h+.013,.025,.673,.846,'porcelain')
 m.box(x+.203,z-.166,h+.746,.019,.093,.014,'peg')
 for j in range(6):
  zz=z-.252+.048*j
  m.box(x+.01,zz,h+.909,.202,.042,.175+.019*(j%4),['smoke12','jade12','creamwall','week12'][j%4])
  m.box(x+.112,zz,h+.955,.004,.029,.051,'bookpaper')
 m.box(x-.016,z+.041,h+1.472,.278,.373,.238,'caseTrim')
 m.box(x+.126,z+.041,h+1.534,.005,.21,.089,'notice')
 x,z=16.981,-24.178
 m.cyl(x,z,h,.242,.049,'peg',24)
 m.cyl(x,z,h+.047,.226,1.077,'porcelain',32,.212)
 m.cyl(x,z,h+1.122,.213,.014,'satin',32)
 m.cyl(x,z,h+1.134,.211,.674,'porcelain',32,.218)
 m.cyl(x,z,h+1.805,.22,.027,'plastic12',32)
 # Rotated vertical outlet facing the centre of the room.
 a=.357;u=rad(a);v=ortho(u);o=add((x,z),mul(u,.211))
 m.box(*o,h+.297,.017,.152,1.287,'peg',a)
 for j in range(3):
  p=add(add(o,mul(u,.012)),mul(v,.046*(j-1)))
  m.box(*p,h+.312,.011,.009,1.25,'plastic12',a)
 for j in range(29):
  p=add(o,mul(u,.018));m.box(*p,h+.32+.0438*j,.009,.148,.007,'edgeWhite',a)
 m.pipe(at(add((x,z),mul(u,.211)),h+1.689),at(add((x,z),mul(u,.221)),h+1.689),.038,'coolLight',16)
 m.group('CL8H · 12 三段窗内白色护栏',WORLD,INTERIOR)
 for cx in (18.55,22.,25.45):
  # Rails sit just inside the sash/handle line and behind the tied drapes.
  z=-24.492
  for y in (6.449,7.065):
   m.pipe((cx-1.38,z,y),(cx+1.38,z,y),.016 if y<7 else .023,'edgeWhite',9)
  for j in range(17):
   x=cx-1.309+j*2.618/16
   m.cyl(x,z,6.447,.0092 if j%4 else .013,.618,'edgeWhite',7)
  for x in (cx-1.322,cx+1.322):
   m.cyl(x,z,6.401,.016,.682,'whiteSteel',9)
   m.cyl(x,z,6.405,.033,.021,'cast12',9)


def edit(m):
 palette(m);position(m);back(m);office(m);window(m)
 import schoolhall
 schoolhall.edit(m)
 import eastwalk
 eastwalk.edit(m)
 print('Academy:',m.stats['classroom'],flush=True)
