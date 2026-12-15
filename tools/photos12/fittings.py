"""Small assemblies with surveyed positions. No raster labels or photos."""
from layout import *
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

class DrawPen(BasePen):
 def __init__(self,glyph):
  super().__init__(glyph);self.rings=[];self.ring=[]
 def _moveTo(self,p):self.ring=[p]
 def _lineTo(self,p):self.ring.append(p)
 def _qCurveToOne(self,c,p):
  a=self.ring[-1]
  for i in range(1,5):
   t=i/4;self.ring.append(mix(mix(a,c,t),mix(c,p,t),t))
 def _curveToOne(self,c,d,p):
  a=self.ring[-1]
  for i in range(1,7):
   t=i/6;self.ring.append(mix(mix(mix(a,c,t),mix(c,d,t),t),mix(mix(c,d,t),mix(d,p,t),t),t))
 def _closePath(self):
  if len(self.ring)>2:self.rings.append(Polygon(self.ring).buffer(0))
  self.ring=[]
@lru_cache(None)
def font(name):
 ft=TTFont(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/name)
 return ft.getGlyphSet(),ft.getBestCmap(),ft['head'].unitsPerEm
@lru_cache(None)
def glyph(c,name):
 gs,fmap,units=font(name);g=gs[fmap[ord(c)]]
 pen=DrawPen(gs);g.draw(pen)
 shape=Polygon()
 for poly in pen.rings:shape=shape.symmetric_difference(poly)
 return affinity.scale(shape,1/units,1/units,origin=(0,0)),g.width/units
def text(m,s,o,u,y,h,mat,depth=.017,spacing=.04,aspect=1,fontfile=None):
 # O: centre of the word. u: rightwards in the view; depth goes into the facade.
 if fontfile is None:fontfile='Dengb.ttf' if any(ord(c)>127 for c in s) else 'arialbd.ttf'
 q=[];x=0
 for c in s:
  shape,w=glyph(c,fontfile)
  if not shape.is_empty:q.append(affinity.translate(shape,x,0))
  x+=w+spacing
 g=unary_union(q);a,b,c,d=g.bounds
 g=affinity.translate(g,-(a+c)/2,-(b+d)/2)
 g=affinity.scale(g,h*aspect/(d-b),h/(d-b),origin=(0,0))
 g=affinity.translate(g,0,y)
 m.wallshape(g,o,u,0,depth,mat)
def catalog(m):
 for name,old,tint,solid in [
 ('brushed','archRail','#b6babc',True),('satin','archRail','#b9bec1',False),
 ('nickel','archRail','#878e94',False),('basalt','archPaving','#74777a',True),
 ('anthracite','archFrame','#3d4148',True),('seal','archReveal','#282d32',False),
 ('alabaster','wall','#dfded8',True),('granite','archStone','#aaa8a5',True),
 ('pearl','archClad','#e8e8e5',True),('paleCap','snow','#e0dfdb',False),
 ('horizon','archAqua','#509bc0',True),('marineblue','archSign','#166597',False),
 ('jointTrim','archReveal','#71797d',False),('openGlass','archGlass',None,False),
 ('bronzegrey','archFrame','#4b5054',False),('placard','archSign','#216575',False),
 ('paperWhite','ivory','#f7f6f1',False),('markerWhite','line','#ebece7',False),
 ('pond','gymSurf','#427867',True),('loam','soil','#5a503b',False),
 ('road','lane','#999a98',True),('stonepath','archPaving','#777977',True),
 ('deck','archStone','#c6c4be',True),('noslip','archReveal','#6d6e70',False),
 ('strata','archSoffit','#a19e99',True),('wellWhite','snow','#dadbdb',True),
 ('lipGrey','archClad','#9eabae',True),('dusk','graphite','#26343b',True),
 ('portLight','lamp','#fff5e3',False),('cutSteel','archRail','#9da6a9',True),
 ('bluePanel','archSign','#1670ab',True),('greenPanel','archSign','#31ad95',True),
 ('honeyPanel','archSign','#e7ca65',True),('juniper','grass','#809354',False),
 ('sedge','grass2','#899350',False),('bush','leafDark','#47744b',False),
 ('wildGrass','leafDark','#819554',False),('cherry','leafDark','#9c5a42',False),
 ('slate','archReveal','#343e49',False),('warmWhite','ivory','#f5f4ed',True),
 ('blackdot','archFrame','#222932',False),('cedarWood','oak','#b09371',True),
 ('fibre','archSoffit','#c2c0b8',False),('creamwall','wall','#e1dfda',False),
 ('mat','archReveal','#52585a',False),('inox','archRail','#a2a6ac',False),
 ('railWhite','ivory','#dddede',False),('psBlue','archSign','#4886a7',False),
 ('ink','archFrame','#292e33',False),('chamfer','snow','#c1bfbb',True)]:
  m.mat(name,old,tint,solid)
 for k in ('bush','wildGrass','cherry'):
  m.lib[k][1]&=~1;m.lib[k][7]=m.lib[k][8]=b''
 m.lib['portLight'][16]=2.84
 m.lib['brushed'][12:14]=[.27,.62];m.lib['satin'][12:14]=[.25,.66]
 m.lib['seal'][1]&=~1024
def guard(m,p,y,body=.79,head=.31,w=.192,fill='pearl',cap='paleCap',dense=.127,rail='brushed',support=True):
 if len(p)<2:return
 if body:
  m.line(p,y-.04,y+body,w,fill)
  m.line(p,y+body,y+body+.044,w+.017,cap)
 h=y+body+.044 if body else y
 if not head:return
 L=LineString(p)
 m.tube([at(k,h+head) for k in p],.033,rail,10)
 if support:m.tube([at(k,h+.047) for k in p],.016,'satin',7)
 n=max(1,ceil(L.length/dense))
 for i in range(n+1):
  x,z=L.interpolate(i*L.length/n).coords[0];strong=(i%8==0 or i==n)
  m.cyl(x,z,h-.005 if strong else h+.035,.022 if strong else .012,head if strong else head-.049,rail if strong else 'satin',7,cap=False)
def louver(m,a,b,h,t,r=.022,interval=.15,mat='brushed'):
 n=max(1,ceil(dist(a,b)/interval))
 for i in range(n+1):
  x,z=mix(a,b,i/n);m.cyl(x,z,h,r,t,mat,8)
 m.pipe(at(a,h+t),at(b,h+t),r*1.32,mat,10)
def cpost(m,p,base,top,r=.3,mat='alabaster'):
 m.cyl(*p,base,r,top-base,mat,24)
 m.cyl(*p,base,.015+r,.126,'strata',24)
 m.cyl(*p,base+.123,.016+r,.012,'nickel',24)
def hand(m,a,b,h,k,r=.031,mid=0):
 # Short independent stainless returns, not a continuous ramp across landings.
 u=unit(sub(b,a));s=dist(a,b)
 e=min(.096,s/4)
 a0=add(a,mul(u,e));b0=add(b,mul(u,-e))
 for p,y in [(a,h),(b,k)]:
  m.cyl(*p,y-.036,r,.865,'brushed',10)
  m.cyl(*p,y-.01,.07,.033,'satin',12)
 p=[at(a,.829+h)]
 for i in range(1,5):
  t=i*pi/8;p.append(at(add(a,mul(u,e*(1-cos(t)))),h+.829+e*sin(t)))
 for i in range(4,-1,-1):
  t=i*pi/8;p.append(at(add(b,mul(u,-e*(1-cos(t)))),k+.829+e*sin(t)))
 m.tube(p,r,'brushed',10)
 for j in range(mid):
  t=(j+1)/(mid+1);q=mix(a,b,t);H=h+(k-h)*t
  m.cyl(*q,H-.17,r*.82,1.09,'brushed',9)
def frameglass(m,a,b,y0,y1,n=4,tr=2.36,mull='anthracite',pane='archGlass',cap=.07):
 u=unit(sub(b,a))
 for i in range(n):
  q=mix(a,b,i/n);p=mix(a,b,(i+1)/n)
  m.bar(q,p,y0,y1,.024,pane)
 for i in range(n+1):
  q=mix(a,b,i/n);m.bar(add(q,mul(u,-cap/2)),add(q,mul(u,cap/2)),y0,y1,.098,mull)
 for h in [y0,y1-cap]+([y0+tr] if tr and y0+tr<y1-cap else []):m.bar(a,b,h,h+cap,.108,mull)
def drain(m,a,b,h,w=.19):
 u=unit(sub(b,a));d=ortho(u)
 m.bar(a,b,h,h+.011,w,'slate');n=max(1,int(dist(a,b)/.138))
 for i in range(n):
  q=mix(a,b,(i+.5)/n);m.bar(add(q,mul(d,-w*.47)),add(q,mul(d,w*.47)),h+.011,h+.014,.057,'nickel')
def lamp(m,x,z,h,t=2.92,a=0):
 m.cyl(x,z,h,.079,.152,'anthracite',10)
 m.box(x,z,h+.12,.084,.084,t-.08,'anthracite',a)
 p=add((x,z),rad(a,-.084));q=add((x,z),rad(a,.59))
 m.bar(p,q,h+t,h+t+.097,.14,'bronzegrey')
 m.bar(add((x,z),rad(a,.091)),q,h+t-.013,h+t,.099,'portLight')
def planting(seed=12):
 return np.random.default_rng(seed)
def tussock(m,rng,p,h,r=.32,height=.44,mat='wildGrass',n=16):
 for i in range(n):
  a=i*2.39996;u=rad(a);v=ortho(u)
  start=add(p,mul(u,r*rng.uniform(.0,.46)));tip=add(p,mul(u,r*rng.uniform(.59,1.2)));d=rng.uniform(.03,.09)
  dy=height*rng.uniform(.61,1.25)
  A=at(add(start,mul(v,-d*.23)),h);B=at(add(start,mul(v,d*.23)),h)
  mid=mix(start,tip,.48);C=at(add(mid,mul(v,d*.53)),h+dy*.78);D=at(add(mid,mul(v,-d*.53)),h+dy*.78)
  m.face([A,B,C,D],mat);m.face([C,D,at(tip,h+dy)],mat)
def shrub(m,rng,p,h,r,hi,mat='bush',n=9,branch=None):
 # Branching shoots; clustered leaves are angular to keep the wide views light.
 for j in range(n):
  ang=j*2.4;offset=rad(ang,r*rng.uniform(.21,.75));k=add(p,offset)
  height=hi*rng.uniform(.58,1.)
  # On a crown, anchor each fine shoot on the supporting twig, not at
  # the 'soil' plane of a suspended bush. Leaves grow from the shoot.
  root=branch if branch is not None else at(add(p,mul(offset,.4)),h-.04)
  end=at(k,h+height)
  m.pipe(root,end,.008 if branch else .012,'bark',5,r2=.0033,cap=False)
  for i in range(12):
   a=ang+i*2.39996;size=r*rng.uniform(0,.34)
   start=mix(root,end,rng.uniform(.46,1))
   q=start[:2];hv=start[2];R=rng.uniform(.096,.164)*min(2,r/.32)+.58*size
   tip=add(q,rad(a,R));v=rad(a+pi/2,R*.35);mid=mix(q,tip,.47);Y=hv+R*rng.uniform(-.18,.6)
   p0=at(q,hv);p1=at(add(mid,v),Y);p2=at(tip,Y+.014);p3=at(sub(mid,v),Y-.022)
   m.face([p0,p1,p2,p3],mat)
def tree(m,rng,p,y,h=4.,r=.066,leaves=True):
 a=rng.uniform(0,2*pi);b=add(p,rad(a,.094));joint=at(b,y+h*.51)
 m.pipe(at(p,y-.038),joint,r,'bark',10,r2=r*.69)
 m.pipe(at(p,y),mix(at(p,y),joint,.54),r+.002,'fibre',10,r2=r*.837)
 for i in range(6):
  ang=a+2.39996*i
  to=add(b,rad(ang,h*rng.uniform(.08,.23)));t=at(to,y+h*rng.uniform(.7,.93));start=mix(at(p,y),joint,rng.uniform(.78,1))
  m.pipe(start,t,r*.51,'bark',7,r2=r*.18,cap=False)
  for j in range(3):
   end=add(to,rad(ang+.4-j*.56,rng.uniform(.13,.62)));f=at(end,t[2]+rng.uniform(.27,.89));mid=mix(start,t,.64+.18*j)
   m.pipe(mid,f,r*.221,'bark',6,r2=.006,cap=False)
   if leaves:shrub(m,rng,end,f[2]-.6,.57,.98,'bush' if j%2 else 'wildGrass',6,branch=mix(mid,f,.78))
   else:
    for k in [-1,1]:m.pipe(mix(mid,f,.6),add(f,(*rad(ang+.87*k,.201),-.04)),.011,'bark',5,.004,cap=False)
