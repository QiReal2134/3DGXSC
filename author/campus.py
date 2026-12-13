# 西安高新三初 | 2023 航拍外景复原 · Blender 4.5 · 单位米（估算）
import bpy, os, sys, random, math, collections
from math import sin, cos, pi, hypot, atan2, sqrt, radians as rad
from mathutils import Vector
from pathlib import Path
import argparse
import runpy

# Blender passes its own options before "--"; only parse the project arguments.
ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "src"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE))
parser = argparse.ArgumentParser(description="Build the 3DGXSC campus in Blender 4.5")
parser.add_argument("--output", type=Path, default=ROOT / "build", help="Output directory")
parser.add_argument("--font-dir", type=Path, help="Folder containing Dengb.ttf and simkai.ttf")
parser.add_argument("--raw-only", action="store_true", help="Skip the editable Blender scene")
options = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
out = options.output.expanduser().resolve()
if out in (ROOT, SOURCE, ROOT / "textures"):
    raise ValueError("Choose a build directory separate from the model sources.")

font_dir = options.font_dir
if font_dir is None:
    system_root = os.environ.get("WINDIR") or os.environ.get("SystemRoot")
    if not system_root:
        raise FileNotFoundError("Use --font-dir to select a folder with Dengb.ttf and simkai.ttf")
    font_dir = Path(system_root) / "Fonts"
font_dir = font_dir.expanduser().resolve()
font_files = {p.name.lower(): p for p in font_dir.glob("*") if p.is_file()}
missing_fonts = [fn for fn in ("Dengb.ttf", "simkai.ttf") if fn.lower() not in font_files]
if missing_fonts:
    raise FileNotFoundError(f"Missing fonts: {', '.join(missing_fonts)}. Check --font-dir.")

def campus_font(filename):
    return bpy.data.fonts.load(str(font_files[filename.lower()]))

# The catalogue can fall back to solid colours; fail early on incomplete checkouts.
surface_files = """
ash.png bark.jpg bark_n.jpg blacktop.jpg blacktop_n.jpg caustic.jpg
chalk.jpg chalk_n.jpg epdm.jpg epdm_n.jpg goal.png granite.jpg
granite_n.jpg grass.jpg grass_n.jpg linen.jpg linen_n.jpg maple.jpg
maple_n.jpg mesh.png mosaic.jpg mosaic_n.jpg oak.jpg oak_n.jpg
panel.jpg panel_n.jpg pavers.jpg pavers_n.jpg plaster.jpg plaster_n.jpg
render.jpg render_n.jpg satin.jpg satin_n.jpg shrub.png stone.jpg
stone_n.jpg tile.jpg tile_n.jpg turf.jpg turf_n.jpg wallBalcony.jpg
wallFlat.jpg wallSide.jpg water_n.jpg
""".split()
missing_textures = [name for name in surface_files if not (ROOT / "textures" / name).is_file()]
if missing_textures:
    raise FileNotFoundError("Missing textures: " + ", ".join(missing_textures))

IS_INDOOR=False
out.mkdir(exist_ok=True, parents=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.unit_settings.system='METRIC'
random.seed(3904)
rng=random.uniform
pick=random.choice
palette=dict(snow='faf9f1',wall='e7e8e1',concrete='bdc6c7',grey='a0b1b3',edge='788d94',glass='365365',
 glass2='456d80',glass3='648896',lite='94b4be',dark='263e4e',ink='1e3743',steel='57727e',teal='1ca698',blue='2797c6',yellow='f6c551',
 track='4eabc8',turq='52bdb8',aqua='2a9ed2',seagreen='5db7a0',pitch1='5ba148',pitch2='82b951',tennis='3dae87',
 clay='db6c51',sea='469fc7',red='d34839',wood='b58055',cedar='956747',wood2='dbac77',fabric='fff6de',
 stone='d0d0c2',pale='e2e1d4',pave='a7b1ae',lane='78888d',soil='736453',grass='89ae65',grass2='779a5b',grass3='acc776',
 green1='45795c',green2='659a62',green3='92b65e',green4='b8c96d',green5='327665',flower='ca7555',bark='745944',
 rim='eeeee6',base='536e76',glassnet='456b78',line='fffcf0')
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
def rail(p,h,H=1.1,ds=2.2,m='steel',mesh=False,closed=False):
 for a,b in zip(p,p[1:]+p[:int(closed)]):
  x,z=a;u,v=b;L=hypot(x-u,z-v);n=max(1,math.ceil(L/ds))
  for i in range(n):
   box(x+(u-x)*i/n,z+(v-z)*i/n,h,.068,.068,H,m)
  bar(a,b,h+H-.06,.085,.075,m)
  if mesh:
   for j in range(1,8):bar(a,b,h+H*j/8,.019,.019,m)
   for j in range(1,n*5):
    if j%5:box(x+(u-x)*j/n/5,z+(v-z)*j/n/5,h,.018,.018,H,m)
  else:bar(a,b,h+.41*H,.04,.042,m)
 if not closed:box(*p[-1],h,.07,.07,H,m)
def line(x,z,u,v,h,w=.11,m='line'):bar((x,z),(u,v),h,w,.014,m)
def path(p,h,w,m):
 for i,(a,b) in enumerate(zip(p,p[1:])):bar(a,b,h+i*.002,w,.055,m)
 for x,z in p[1:-1]:cyl(x,z,h+.018,w/2,.04,m,14)
def tree(x,z,k=1,h=.15):
 m=pick(['green1','green2','green2','green3','green5','green4'])
 cyl(x,z,h,.16*k,3.35*k,'bark',7)
 for j in range(3):
  a=2*pi*j/3+rng(-.32,.32);s=k*rng(.5,.95)
  u,v=x+cos(a)*s,z+sin(a)*s
  beam((x,z,h+1.65*k),(u,v,h+3.55*k),.083*k,'bark')
  ell(u,v,h+rng(3.2,4.1)*k,1.32*k,1.24*k,1.53*k,m,7,4)
 ell(x,z,h+4.55*k,1.56*k,1.55*k,1.59*k,m,8,5)
def bush(x,z,h,k=1):ell(x,z,h+.36*k,.68*k,.6*k,.61*k,pick(['green1','green2','green3','green4']),7,4)
def hvac(x,z,h,w=2.2,d=1.6):
 box(x,z,h,w+.18,d+.18,.19,'edge');box(x,z,h+.19,w,d,1.08,'concrete')
 box(x,z,h+1.27,w+.06,d+.06,.07,'wall')
 for i in [-1,1]:
  cyl(x+i*w*.235,z,h+1.34,min(w*.2,d*.39),.036,'steel',14)
  cyl(x+i*w*.235,z,h+1.38,.11,.05,'grey',10)
 for j in range(4):box(x,z+d/2+.012,h+.41+j*.16,w*.82,.032,.07,'steel')
def parapet(p,h):rim(p,h,.22,.77,'wall');rim(p,h+.77,.29,.075,'snow')
# V7 · Metre-scale broadleaf planting. Branches have real roots and a taper.
palette.update(leafCard0='abc698',leafCard1='c8dbb8',leafCard2='92b793',leafCard3='dfe4b8',
               bushCard0='aabf86',bushCard1='89a978',bushCard2='ccdcac',bushCard3='d6dea1',
               bark='7d6251',twig='6f6143',mulch='746350',petal='efe9d0',rustBloom='cb8067')
vr7=random.Random(82674)
vr=vr7.uniform
leaf_ids=['leafCard'+str(j) for j in range(4)]
bush_ids=['bushCard'+str(j) for j in range(4)]
def branch7(a,b,r1,r2,m='bark',n=6):
 A,B=Vector(vertex(*a)),Vector(vertex(*b))
 if (A-B).length<.0001:return
 e=(B-A).normalized();u=e.orthogonal().normalized();v=e.cross(u)
 vs=[tuple(p+(cos(2*pi*i/n)*u+sin(2*pi*i/n)*v)*r) for p,r in [(A,r1),(B,r2)] for i in range(n)]
 fs=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))]
 batch(m,vs,fs)
def spray7(x,z,h,a,length,width,dip,m):
 # The base of every spray coincides with the end of a twig.
 dx=cos(a);dz=sin(a);l=length*sin(dip);dh=length*cos(dip);tw=vr(-.18,.18)*width
 ex=x+dx*l;ez=z+dz*l;w=width/2;v=.73*w
 vs=[vertex(x+dz*w,z-dx*w,h-tw),vertex(x-dz*w,z+dx*w,h+tw),
     vertex(ex-dz*v,ez+dx*v,h+dh+tw),vertex(ex+dz*v,ez-dx*v,h+dh-tw)]
 batch(m,vs,[(0,1,2,3)])
def shrub7(x,z,h,k,clr=0,count=16):
 for j in range(count):
  a=2*pi*(j*.618+vr(-.05,.05));r=vr(.04,.23)*k;length=k*vr(.53,.96)
  dip=vr(.12,1.26)
  spray7(x+r*cos(a),z+r*sin(a),h-.018*k,a+vr(-.43,.43),length,k*vr(.61,1.02),dip,bush_ids[clr if vr7.random()<.67 else vr7.randrange(4)])
def tree7(x,z,k=1,h=.15,distant=False):
 # Lower, pruned street trees alternate with more open garden crowns.
 k*=vr(.88,1.08)
 a=vr(0,2*pi);cx=vr(-.1,.1)*k;cz=vr(-.105,.105)*k
 i=vr7.choice([0,0,1,2,2,3]);base=vr(1.54,2.06);rise=vr(1.77,2.34)
 def point(u,v,y):return (x+u*k,z+v*k,h+y*k)
 A=point(0,0,-.046);B=point(cx/k,cz/k,base)
 C=point(cx/k+vr(-.16,.16),cz/k+vr(-.16,.16),base+rise*.86)
 branch7(A,B,.132*k,.094*k,'bark',9 if not distant else 5)
 branch7(B,C,.092*k,.041*k,'bark',7 if not distant else 5)
 if not distant:
  for j in range(4):
   ang=a+1.571*j
   branch7(point(0,0,.23),point(.29*cos(ang),.29*sin(ang),.002),.071*k,.026*k,'bark',5)
 count=6 if distant else 8
 for j in range(count):
  t=(j+.5)/count;ang=a+2.4*j+vr(-.19,.19);d=vr(.88,1.19)
  a0=(B[0]+(C[0]-B[0])*t*.77,B[1]+(C[1]-B[1])*t*.77,B[2]+(C[2]-B[2])*t*.77)
  mid=(a0[0]+.54*d*k*cos(ang),a0[1]+.54*d*k*sin(ang),a0[2]+k*vr(.45,.75))
  branch7(a0,mid,.053*k,.036*k,'bark',5)
  for s in ([-1,1] if distant else [-1,0,1]):
   a1=ang+vr(-.25,.25)+.93*s;d1=k*vr(.31,.77)*(1-.34*t)
   tip=(mid[0]+cos(a1)*d1,mid[1]+sin(a1)*d1,mid[2]+k*vr(.28,.8))
   branch7(mid,tip,.027*k,.01*k,'twig',4)
   for n in range(3 if distant else 5):
    aa=a1+2.4*n+vr(-.62,.62);u=k*vr(.99,1.81)*(1.25 if distant else 1)
    pitch=vr(.2,1.58) if t<.8 else vr(.1,1.17)
    shade=i if vr7.random()<.69 else vr7.randrange(4)
    spray7(*tip,aa,u,u*vr(.83,1.08),pitch,leaf_ids[shade])
 for m in range(7):
  spray7(*C,2.4*m,vr(1.04,1.89)*k,vr(.91,1.45)*k,vr(.04,1.24),leaf_ids[i])
def tree(x,z,k=1,h=.15):
 # Consume precisely the V5 layout RNG, keeping all other placements reproducible.
 pick(['green1','green2','green2','green3','green5','green4'])
 for j in range(3):rng(-.32,.32);rng(.5,.95);rng(3.2,4.1)
 tree7(x,z,k,h,section.startswith(('02','ENV')))
def bush(x,z,h,k=1):
 m=pick(['green1','green2','green3','green4'])
 shrub7(x,z,h,k,{'green1':1,'green2':0,'green3':2,'green4':3}[m],11 if section.startswith(('02','ENV')) else 16)
_ell7=ell
def ell(x,z,h,rx,rz,rh,m,n=8,k=5):
 if m in ('green1','green2','green3','green4','green5') and rx>.19:
  shrub7(x,z,h-rh*.88,max(rx,rz)*1.37,vr7.choice([0,1,2,3]),14)
 elif m=='flower' and rx>.25:
  for j in range(27):
   a=j*2.4;r=vr(.16,1);yy=h+rh*vr(.22,.8)
   u=x+cos(a)*rx*r;v=z+sin(a)*rz*r;d=vr(.015,.044)
   _ell7(u,v,yy,d,d,d*.73,vr7.choice(['petal','petal','rustBloom','flower']),5,3)
 else:_ell7(x,z,h,rx,rz,rh,m,n,k)


# 浅色模型台座 / 道路与街树
group('01  场地 · 切边底座')
site=[(-86,-88),(-83,-93),(71,-93),(78,-79),(78,77),(73,82),(-52,82),(-58,77),(-91,-20)]
# 08: right-of-way and school slab are cut separately below.
inner=[(-80,-86),(68,-86),(71,-74),(71,72),(68,75),(-51,75),(-84,-21)]
# GXSC 08 — topographic cuts, all design coordinates in metres.
# A perimeter slab is not allowed to seal any stairwell: the terrain, road,
# background plane and B1 hall floor are triangulated *around* the openings.
B8=-3.95
R8=.25
F8=(-29,25,.36)
def field8(x,z):
 x0,z0,a=F8
 return x0+x*cos(a)+z*sin(a),z0-x*sin(a)+z*cos(a)
def fside8(z,x=25.58):
 return (-29+(x+(z-25)*sin(.36))/cos(.36),z)
def hquad8(P,y,m,up=True):
 q=[]
 for a in P:
  if not q or hypot(a[0]-q[-1][0],a[1]-q[-1][1])>1e-6:q.append(a)
 if len(q)>2 and hypot(q[0][0]-q[-1][0],q[0][1]-q[-1][1])<1e-6:q.pop()
 if len(q)<3 or abs(area(q))<1e-7:return
 if (area(q)>0)==up:q=q[::-1]
 batch(m,[vertex(*a,y) for a in q],[tuple(range(len(q)))])
def plate8(P,y,top,holes=(),th=.22,edge='archSoffit',bottom='snow'):
 # Pair crossings over each horizontal strip, even for rotated or concave
 # loops. A real bottom face and a return at every cut close the slab.
 loops=[P,*holes];edges=[(a,b) for p in loops for a,b in zip(p,p[1:]+p[:1])]
 levels=sorted({round(a[1],7) for a,b in edges})
 for z0,z1 in zip(levels,levels[1:]):
  if z1-z0<.00001:continue
  mid=.5*(z0+z1);xs=[]
  for (x,z),(u,v) in edges:
   if min(z,v)<mid<max(z,v):xs.append(tuple(x+(u-x)*(q-z)/(v-z) for q in (mid,z0,z1)))
  xs.sort()
  if len(xs)%2:raise ValueError(('Open slab polygon',mid,xs))
  for i in range(0,len(xs),2):
   a,b=xs[i:i+2]
   if b[0]-a[0]<1e-6:continue
   Q=[(a[1],z0),(b[1],z0),(b[2],z1),(a[2],z1)]
   hquad8(Q,y,top)
   if th and bottom:hquad8(Q,y-th,bottom,False)
 if th and edge:
  for (x,z),(u,v) in edges:
   batch(edge,[vertex(x,z,y-th),vertex(u,v,y-th),vertex(u,v,y),vertex(x,z,y)],[(0,1,2,3)])
def ex8(a,b,c,d):return [(a,c),(b,c),(b,d),(a,d)]
# 1F stairs across the east curved end of the running track. A second,
# narrow slot at the west brings outdoor light below the grandstand.
foot8=[(-25.58,-25.5),(-22.74,-36.15),(22.47,-36.15),(24.3,-34.23),
 (24.3,-29.77),(25.58,-25.5),(25.58,25.12),(21.15,30.18),(-3.14,30.18),
 (-3.14,11.84),(-25.58,11.84),(-25.58,9.51),(-35.88,9.51),(-35.88,-22.84),(-25.58,-22.84)]
atrium8=[(9.65,-6.65),(43.348,-6.65),(43.348,14.8),(28,14.8),(28,12.9),(9.65,12.9),
         (9.65,10.82),(-.86,10.82),(-.86,7.18),(9.65,7.18)]
# The west side opens at B1 onto an open-air terrace. Trim BOTH the campus
# pavement and its adjacent verge to their shared boundary, preserving the road.
def local8(x,z):
 return ((x+29)*cos(.36)-(z-25)*sin(.36),(x+29)*sin(.36)+(z-25)*cos(.36))
def verge8(z):
 a,b=local8(-84,-21);c,d=local8(-51,75)
 return (a+(z-b)*(c-a)/(d-b),z)
bevel8=foot8.copy();west8=-39.512
for index in [12,13]:
 zz=foot8[index][1]
 bevel8[index]=verge8(zz);foot8[index]=(west8,zz)
cutSide8=[field8(*q) for q in [bevel8[12],foot8[12],foot8[13],bevel8[13]]]
excavations8=[[field8(*q) for q in bevel8],atrium8]
palette.update(b8Ink='224553',b8Bay='206579',b8Aqua='59c1b3',b8Gold='efba42',b8Blue='267ead',
 b8White='eef1ea',b8Mat='304450',b8Dark='293940',b8Silver='99aaaa',b8Jade='0a998b',
 b8Pave='c9ccc9',b8Wall='d5dad8',b8Sill='83969b',b8Entry='337a80',b8Paper='f5f3ed',
 b8Court='3b9d9e',b8Paint='246d93',b8Key='65b9c5',b8Brick='ce8055',b8Run='5387ae',
 bhFloor='c0a575',bhBorder='384e6d',bhStripe='5779a3',bhWall='e3e1d9',bhDado='7daed5',
 bhBase='455a6f',bhSky='b9d5e5',bhRice='eeeadd',bhRim='eae7db',bhSteel='a5b2b6',bhPad='aa4c3e',bhLetter='34506a',
 b8Mark='f8c544',b8Lane='f9f7ef',b8Wood='bc9163',b8Beam='506777',b8Glow='e8fbff',b8Rubber='476881')
# Retain the perimeter street and replace the buried infill with an actual
# foundation. No invisible floor remains at 0, -0.13 or -3.65 inside B1.
prism(site,-6.34,.36,'base')
for a,b in zip(site,site[1:]+site[:1]):bar(a,b,-6.03,.08,5.975,'rim')
plate8(site,.02,'lane',[inner,cutSide8],.2,'rim','base')
plate8(inner,.15,'stone',excavations8,.334,'concrete','snow')

for _a,_b in zip(inner,inner[1:]+inner[:1]):
 if _a[0]==_b[0]==71:
  bar(_a,(71,35.77),.15,.24,.10,'pale');bar((71,46.23),_b,.15,.24,.10,'pale')
 elif _a==(-51,75) and _b==(-84,-21):
  bar(_a,field8(*verge8(9.51)),.15,.24,.10,'pale')
  bar(field8(*verge8(-22.84)),_b,.15,.24,.10,'pale')
 else:bar(_a,_b,.15,.24,.10,'pale')
for a,b in zip(site,site[1:]+site[:1]):
 x,z=a;u,v=b;L=hypot(x-u,z-v)
 if L<22:continue
 for i in range(int(L/5)):
  t=(i+.3)*5/L
  X=x+(u-x)*t+3.1*(z-v)/L;Z=z+(v-z)*t+3.1*(u-x)/L
  box(X,Z,.028,2.35,.105,.014,'pale',-atan2(v-z,u-x))
for z in [-38,2,55]:
 for j in range(8):box(74.6,z+j*.65,.04,5.5,.32,.02,'pale')
# The gate is approached from the opposite pavement, not a hidden free camera.
# Existing roadway finishes at x=78, y=.02; this footway seats against it.
group('01a  门前街道 · 对侧铺地与缘石')
box(83,-1.45,-3.65,10.0,156.9,3.67,'base')
box(83.657,-1.45,.02,8.686,156.9,.142,'pave')
for z0,z1 in [(-79.9,35.9),(46.12,77.0)]:
 box(78.657,(z0+z1)/2,.009,1.318,z1-z0,.153,'pave')
 box(78.112,(z0+z1)/2,.019,.232,z1-z0,.165,'pale')
 for i in range(1,math.ceil((z1-z0)/1.29)):
  box(78.113,z0+i*1.29,.182,.224,.014,.004,'grey')
# Flush apron at the street crossing, with a continuously rising kerb cut.
v=[vertex(x,z,h) for x,h in [(78.003,.022),(79.314,.165)] for z in [35.9,46.12]]
batch('archStone',v,[(0,1,3,2)])
for z in [35.786,46.234]:box(78.73,z,.154,1.475,.141,.035,'pale')
for z in [-67,-46,-25,-4,17,29.2,53.832,69]:
 box(79.629,z,.162,1.684,1.683,.021,'steel')
 box(79.629,z,.183,1.526,1.522,.016,'soil')
 tree(79.629,z,1.257,.172)
for z in [34.696,47.366]:
 cyl(78.86,z,.146,.091,.721,'steel',12)
 for y in [.63,.751]:cyl(78.86,z,y,.094,.051,'yellow',12)
group('02  乔木 · 街道与绿带')
for x,z,u,v,n in [(68,-73,68,-45,7),(68,-29,68,8,9),(68,17,68,27,4),(-77,-74,-78,-45,7),(-85.17,-20,-53.10,72,23),(-44.1,74.31,-34.1,74.31,3),(1,71,8,71,2),(-73,-75,-61,-75,3),(-16,-75,60,-75,18)]:
 if x< -84.4:
  bar((x,z),field8(-37.46,-23.81),.155,2.37,.075,'grass2')
  bar(field8(-38.44,10.48),(u,v),.155,2.17,.075,'grass2')
 else:bar((x,z),(u,v),.155,3.1,.075,'grass2')
 for i in range(n):
  t=(i+.5)/n;X=x+t*(u-x);Z=z+t*(v-z)
  if x< -84.4 and -24.1<local8(X,Z)[1]<10.78:
   X,Z=field8(-41.839,local8(X,Z)[1])
  tree(X+rng(-.51,.51),Z+rng(-.47,.47),rng(.83,1.42),.24)
  bush(X+1,Z+.9,.23,1.25)
for x,z in [(66,-67),(68.83,-51.07),(66,-26),(66,-11),(66,6),(66,16),(66,53),(8,70),(-44,68)]:
 cyl(x,z,.15,.09,4.6,'steel',8);cyl(x,z,4.75,.34,.12,'snow',10);cyl(x,z,4.87,.38,.12,'steel',10)

# 场地对位：00:28 俯拍 / 00:34 / 00:36，看台反向 0829–31；尺度为摄影估算。
F=(-29,25,.36)
loc(*F)
group('03  架空操场 · 台基与侧向收口')
H=5.35
surfaceY=5.486
trackY=5.507
turfY=5.530
standY=5.490
palette.update(sportFrame='325553',sportMesh='314c49',goalMesh='e5e8e1',sportRail='a8b1b2',
  sportGold='f0c64b',sidelineDrain='46595c',standTimber='be804e',standFascia='b57142',
  screenBlack='25252a',gymCharcoal='5e6267',standInlay='e9e5dc',trimWhite='ecece6',
  stageRed='9d323b',gymRibbon='e9e5d9',gymSlot='344147',trackRim='789da1',gymDrain='52676b',
  goalPaint='edf0ec',standShade='835034',standStep='b8b0a7')
def spQuad(m,a,b,c,d):
 batch(m,[vertex(*p) for p in (a,b,c,d)],[(0,1,2,3)])
def spLine(p,q,y,w,m='line'):
 x,z=p;u,v=q;L=hypot(x-u,z-v)
 if L<1e-6:return
 a=(v-z)*w/(2*L);b=(x-u)*w/(2*L)
 spQuad(m,(x-a,z-b,y),(u-a,v-b,y),(u+a,v+b,y),(x+a,z+b,y))
def spRibbon(A,B,y,m='line',closed=False):
 # Adjacent strips share their angular stations: no pinhole gaps or faceted ends.
 for i in range(len(A)-1+int(closed)):
  j=(i+1)%len(A)
  q=[A[i],B[i],B[j],A[j]]
  if area(q)>0:q.reverse()
  spQuad(m,*[(x,z,y) for x,z in q])
def spArc(x,z,r,a,b,y,w,m='line',n=48):
 spRibbon(arc(x,z,r-w/2,a,b,n),arc(x,z,r+w/2,a,b,n),y,m)
def spStrip(p,y,w,m='line'):
 for a,b in zip(p,p[1:]):spLine(a,b,y,w,m)
def spPost(x,z,y,h,rad=.036,m='sportFrame'):
 cyl(x,z,y,rad,h,m,10)
def spMembers(p,rad,m,n=8):
 for a,b in zip(p,p[1:]):beam(a,b,rad,m,n)
def spFence(P,y,height=4.9,kerb=.78,railM='sportFrame',wire='sportMesh',spacing=2.95):
 # A single alpha-masked sheet per bay. Foot plates, collars and welds in the frame.
 path=[P[0]]
 for a,b in zip(P,P[1:]):
  x,z=a;u,v=b;L=hypot(u-x,v-z)
  if L<1e-4:continue
  cnt=max(1,math.ceil(L/spacing-.0001))
  path.extend([(x+(u-x)*i/cnt,z+(v-z)*i/cnt) for i in range(1,cnt+1)])
 lo=y+kerb+.047;hi=y+height
 if kerb:
  stroke(P,y-.041,.223,kerb+.019,'concrete')
  stroke(P,y+kerb-.022,.255,.05,'pale')
  stroke(P,y+kerb*.35,.231,.024,'edge')
 for x,z in path:
  spPost(x,z,y+kerb-.01,height-kerb+.035,.036,railM)
  spPost(x,z,y+kerb+.025,.126,.053,railM)
  spPost(x,z,hi-.055,.10,.042,railM)
 for (x,z),(u,v) in zip(path,path[1:]):
  spQuad(wire,(x,z,lo),(x,z,hi),(u,v,hi),(u,v,lo))
  for l,r in [(lo,.019),((lo+hi)/2,.019),(hi,.029)]:
   beam((x,z,l),(u,v,l),r,railM,6)
def spWalkRail(P,y,h=1.08,m='sportRail',pitch=.14):
 # Closely spaced stanchions and a continuous round handrail.
 for a,b in zip(P,P[1:]):
  x,z=a;u,v=b;L=hypot(x-u,z-v)
  for dy,r in [(.09,.017),(h,.031)]:beam((x,z,y+dy),(u,v,y+dy),r,m,8)
  N=max(1,math.ceil(L/pitch))
  for i in range(N):
   t=i/N;rad=.022 if i%8==0 else .009
   box(x+t*(u-x),z+t*(v-z),y+(0 if i%8==0 else .085),2*rad,2*rad,h-(0 if i%8==0 else .085),m)
 box(*P[-1],y,.055,.055,h,m)
# The hall and pitch share the same azimuth. The old full oval overlapped the
# outer lane of the hall; trim only the raised turf apron to the actual tangent.
GYMCAP=(-9*cos(.36)+79.2*sin(.36),-9*sin(.36)-79.2*cos(.36)+8.25)
def spApron(r,n=144):
 u,v=GYMCAP;v+=25.5
 P=[]
 for i in range(n+1):
  a=pi+i*pi/n;s=sin(a);c=cos(a);d=(u*c+v*s);disc=d*d-(u*u+v*v-22.32**2)
  k=min(r,d-sqrt(disc)) if disc>0 and d>0 else r
  P.append((k*c,-25.5+k*s))
 return P+arc(0,25.5,r,0,pi,n)
# B1 sports hall, pool and new canteen occupy the open volume below the original track slab.
prism(stadium(0,0,26.37,51,128),H-.46,.46,'wall')
prism(spApron(26.35),H,surfaceY-H,'turq')
# DN8B supplies +X, including the slot from z=13.90 to z=18.10.
# BA8 supplies both arcs and the west perimeter, including the G6 entry.
for r,hw,y,m in [(26.335,.065,H-.37,'concrete'),(26.352,.053,H-.09,'pale')]:
 rim(stadium(0,0,r,51,88),y,hw,.069,m)
# The western sprint straight continues past both bends across the warm-up platform.
prism([(-26.97,-65.23),(-19.93,-65.23),(-19.93,32.64),(-26.97,32.64)],H-.47,.464,'wall')
box(-23.45,-16.295,H-.006,7.04,97.87,.136,'turq')
group('04  田径 · 四道环跑与六道冲刺直道')
prism(stadium(0,0,24.52,51,144),surfaceY-.012,trackY-surfaceY+.012,'track')
# Sprint apron and 4-lane circuit are independent but share their straight linework.
box(-23.323,-16.268,trackY-.027,6.75,97.576,.025,'track')
for j in range(5):
 r=20.02+1.1*j
 spArc(0,-25.5,r,pi,2*pi,trackY+.004,.052,n=144)
 spArc(0, 25.5,r,0,pi,trackY+.004,.052,n=144)
 spLine((r,-25.5),(r,25.5),trackY+.004,.052)
for i in range(7):
 x=-20.02-1.1*i
 spLine((x,-25.5),(x,25.5),trackY+.004,.052)
 for s,e in [(-1,65.03),(1,32.43)]:
  if i>=5:
   spLine((x,s*25.5),(x,s*e),trackY+.003,.052)
  else:
   for j in range(13):
    z=25.5+j*.53
    if z<e:spLine((x,s*z),(x,s*min(e,z+.296)),trackY+.003,.052)
   if e>32.45:spLine((x,s*32.39),(x,s*e),trackY+.003,.052)
# Low, slotted edge drain rather than a raised kerb around the grass.
for side in [-1,1]:
 x=side*19.895
 spLine((x,-25.5),(x,25.5),trackY+.002,.145,'trackRim')
 for j in range(106):
  z=-25.5+(j+.5)*51/106
  spLine((x,z-.052),(x,z+.052),trackY+.0045,.039,'sidelineDrain')
 for j in range(152):
  a=(j+.5)*pi/152;u=19.90*cos(a);v=side*(25.5+19.90*sin(a))
  spLine((u+.049*sin(a),v-side*.049*cos(a)),(u-.049*sin(a),v+side*.049*cos(a)),trackY+.004,.038,'sidelineDrain')
# 16 transverse nap strips and competition lines, rectified from the aerial cover.
for i in range(16):
 box(0,(i-7.5)*3.45,trackY-.003,39.58,3.45,turfY-trackY+.003,'pitch1' if i%2==0 else 'pitch2')
Y=turfY+.004
for s in [-1,1]:
 spLine((-18.55,s*25.78),(18.55,s*25.78),Y,.10)
 spLine((s*18.5,-25.78),(s*18.5,25.78),Y,.10)
spLine((-18.50,0),(18.50,0),Y,.101)
spArc(0,0,5.46,0,2*pi,Y,.10,n=112)
cyl(0,0,turfY,.125,.0043,'line',24)
for s in [-1,1]:
 for a,b in [(12.16,10.88),(6.33,3.62)]:
  spStrip([(-a,25.78*s),(-a,(25.78-b)*s),(a,(25.78-b)*s),(a,25.78*s)],Y,.096)
 # Penalty arc meets the front of the box exactly (formerly broken).
 zspot=18.12;radius=5.30;theta=math.asin((zspot-(25.78-10.88))/radius)
 spArc(0,zspot*s,radius,theta*(-s), (pi-theta)*(-s),Y,.096,n=48)
 cyl(0,zspot*s,turfY,.119,.0044,'line',24)
 for t in [-1,1]:
  a=atan2(-s,-t)-pi/4
  spArc(t*18.5,s*25.78,.47,a,a+pi/2,Y+.0002,.088,n=15)
# White posts with folded return, back tension spine and a single net skin.
def sportGoal(x,z,y,angle=0,width=5.12,height=2.10,net=True):
 old=T;X,Z=pt(x,z);loc(X,Z,old[2]+angle)
 r=.054 if width>4 else .043;w=width/2+r;h=height+r;d=1.42 if width>4 else 1.05
 for a in [-w,w]:
  spPost(a,0,y,h,r,'goalPaint')
  beam((a,0,y+h),(a,d*.37,y+h-.04),r*.58,'goalPaint',8)
  beam((a,d*.37,y+h-.04),(a,d,y+.025),r*.56,'goalPaint',8)
  beam((a,0,y+.025),(a,d,y+.025),r*.58,'goalPaint',8)
  if net:spQuad('goalMesh',(a,0,y+.025),(a,0,y+h),(a,d*.37,y+h-.04),(a,d,y+.025))
  cyl(a,0,y,.076,.036,'aluminium',10)
 for z0,h0,r0 in [(0,h,r),(.37*d,h-.04,r*.44),(d,.025,r*.58)]:
  beam((-w,z0,y+h0),(w,z0,y+h0),r0,'goalPaint',12)
 if net:
  # Each panel spans the full width; the middle drops slightly under its own weight.
  for i in range(10):
   def node(k,j):
    u=k/10;v=sin(pi*u)
    return (-w+2*w*u,[0,.37*d+v*.053,d][j],y+[h,h-.04-.079*v,.025][j])
   for j in [0,1]:spQuad('goalMesh',node(i,j),node(i+1,j),node(i+1,j+1),node(i,j+1))
 loc(*old)
sportGoal(0,25.78,turfY)
sportGoal(0,-25.78,turfY,pi)
# Apertures are the actual intersections of 09 bridge guard centre-lines with
# R=26.05 m; angle stationing stops both the curb and welded mesh at each gate.
rf=26.05
def spFenceArc(z,a,b,steps):
 return arc(0,z,rf,a,b,steps)
spFence(spFenceArc(-25.5,5.35230617898,5.49814,2),surfaceY)
spFence(spFenceArc(-25.5,5.71309,5.99850174019,3),surfaceY)
spFence(spFenceArc(-25.5,6.22350173470,2*pi,1)+[(rf,.99560)],surfaceY)
spFence([(rf,5.57940),(rf,25.5)]+spFenceArc(25.5,0,.175251458365,2)[1:],surfaceY)
spFence(spFenceArc(25.5,.323701468088,pi*.786,22),surfaceY)
# The last arc turns into a rectangular overspill for two movable practice goals.
tCorr=pi*.786
xTip,zTip=rf*cos(tCorr),25.5+rf*sin(tCorr)
endZone=[(xTip,zTip),(-27.7,39.1),(-33.8,37.6),(-34.42,36.8),(-34.42,32.48)]
endDeck=endZone+[(-24.73,32.48),(-23.6,35.7),(-21.15,39.4)]
prism(endDeck,H-.47,.465,'wall');prism(endDeck,H-.005,.135,'turq')
spFence(endZone,surfaceY-.006,4.8)
sportGoal(-25.55,37.88,5.480,.10,3.04,1.86,False)
sportGoal(-30.14,36.55,5.480,.18,3.04,1.86,False)


group('05  风雨看台 · 分区踏步与三片波浪膜')
# Seven wood-finished sitting tiers, each resolved into two independent stair risers.
# The 00:36 frontal frame and 0623 show a central interruption, not a continuous
# flight through the rostrum. The 0111 side view resolves the silver stair noses.
sf=-26.99
rise=.372
run=.888
rowCount=7
topY=standY+rowCount*rise
rear=sf-run*rowCount
# Western lightwell below the stand. The finished seating and pitch have not moved.
for za,zb in [(-32.53,-22.84),(9.51,32.53)]:
 box(-30.72,(za+zb)/2,.147,7.68,zb-za,H-.377,'concrete')

box(-30.70,0,H-.23,7.91,65.12,standY-H+.23,'pale')
box((rear-34.55)/2,0,standY,34.55+rear,64.99,topY-standY,'standStep')
box((rear-34.55)/2,0,topY-.022,34.55+rear,64.99,.024,'pale')
aisles=[-31.82,-18.05,-4.39,4.39,18.05,31.82]
for i in [0,1,3,4]:
 a=aisles[i]+.614;b=aisles[i+1]-.614
 for k in range(rowCount):
  x=sf-run*k;z=(a+b)*.5;h=standY+(k+1)*rise
  width=b-a
  box(x-run*.5,z,standY,run,width,h-standY-.055,'standFascia')
  box(x-run*.5,z,h-.055,run+.002,width,.055,'standTimber')
  box(x-.002,z,h-.061,.034,width+.002,.068,'sportRail')
  for j in (1,2):box(x+.001,z,h-rise+j*(rise-.063)/3,.006,width,.007,'standShade')
  for j in (1,2,3,4):
   spLine((x-j*.172,a),(x-j*.172,b),h+.002,.006,'standShade')
  for j in range(1,5):
   xx=x
   zz=a+width*j/5
   box(xx+.003,zz,h-rise+.004,.008,.007,rise-.068,'standShade')
for idx,z in enumerate(aisles):
 for k in range(2*rowCount):
  x=sf-k*run/2;h=standY+(k+1)*rise*.5
  box(x-run/4,z,standY,run/2,1.228,h-standY-.037,'standFascia')
  box(x-run/4,z,h-.037,run/2+.002,1.226,.037,'standStep')
  box(x-.002,z,h-.048,.029,1.228,.05,'sportRail')
  spLine((x-.064,z-.58),(x-.064,z+.58),h+.002,.025,'standShade')
 # A single side handrail leaves a full metre clear in every stair aisle.
 side=1 if z>0 else -1
 edge=z+side*.559
 p=[]
 for j in [0,3,6,9,12,13]:
  x=sf-(j+.5)*run/2;h=standY+(j+1)*rise*.5
  spPost(x,edge,h,.892,.022,'sportRail')
  cyl(x,edge,h,.056,.029,'sportRail',10)
  p.append((x,edge,h+.897))
 spMembers(p,.028,'sportRail')
 # Rounded cap at each termination; the vertical itself is already a post.
 for x,z0,h in [p[0],p[-1]]:ell(x,z0,h,.029,.029,.029,'sportRail',8,4)
for side in [-1,1]:
 z=32.534*side
 # Extruded raking cheek wall, not a row of stair-shaped blocks.
 shape=[(sf+.09,standY-.12),(sf+.09,standY+.42),(rear,topY+.36),(-34.46,topY+.36),(-34.46,standY-.12)]
 vs=[vertex(x,z+u,y) for u in (-.088,.088) for x,y in shape]
 n=len(shape)
 batch('concrete',vs,[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)])
 for i in range(26):
  f=i/25;x=sf+.09+(rear-sf-.09)*f
  spPost(x,z,standY+.410+f*(topY-standY-.06),.673,.013,'sportRail')
 beam((sf+.09,z,standY+1.076),(rear,z,topY+1.016),.031,'sportRail',8)
 spWalkRail([(rear,z),(-34.45,z)],topY+.36,.656)
box(-34.456,0,topY,.185,65.25,.545,'concrete')
box(-34.456,0,topY+.545,.213,65.25,.056,'pale')
spWalkRail([(-34.456,-32.52),(-34.456,32.52)],topY+.601,.691,pitch=.156)
# Fabric is a continuous sampled surface per wing. Every support, tie, spotlight
# and speaker is positioned from that very same surface, including the underside.
def spSkin(z,t,main=False):
 q=abs(z)
 if main:
  f=z/9.23
  h=8.71-.52*cos(pi*z/5.38)-.73*f**4
  front=-24.54+.56*cos(pi*z/5.87)+.23*f*f
  rearY=7.81-.31*cos(pi*z/5.38)-.47*f**4
 else:
  f=(q-8.12)/(32.30-8.12)
  h=6.915+.305*cos(4*pi*f)-.975*sin(4*pi*f)+.14*cos(pi*f)
  front=-25.34+.78*sin(4*pi*f)-.18*cos(2*pi*f)
  rearY=6.83-.56*sin(4*pi*f)+.06*cos(pi*f)
 x=-34.87+t*(front+34.87)
 y=standY+rearY*(1-t)+h*t-.399*sin(pi*t)+.08*sin(2*pi*t)
 return x,z,y
def spHead(z,t,main=False,sink=.047):
 x,z,y=spSkin(z,t,main);return x,z,y-sink
def spRoof(a,b,main=False):
 nx=18;nz=64 if not main else 56
 vs=[vertex(*spSkin(a+(b-a)*j/nz,k/nx,main)) for j in range(nz+1) for k in range(nx+1)]
 fs=[]
 for j in range(nz):
  for k in range(nx):
   i=j*(nx+1)+k;fs.append((i,i+nx+1,i+nx+2,i+1))
 batch('fabric',vs,fs)
 for t in [0,.11,.43,.732,1]:
  spMembers([spHead(a+(b-a)*i/nz,t,main,.022 if t in [0,1] else .033) for i in range(nz+1)],.056 if t in [0,1] else .032,'trimWhite',8)
 for z in [a,b]:
  spMembers([spHead(z,k/nx,main,.029) for k in range(nx+1)],.053,'trimWhite')
 # Membrane welds and catenary battens in between the primary trusses.
 for i in range(1,10 if main else 13):
  z=a+(b-a)*i/(10 if main else 13)
  spMembers([spHead(z,k/8,main,.009) for k in range(9)],.013,'ivory',5)
spRoof(-32.30,-8.12);spRoof(-9.23,9.23,True);spRoof(8.12,32.30)
def spTruss(z,main):
 k=12
 def upper(i):return spHead(z,i/k,main,.065)
 def lower(i):return spHead(z,i/k,main,.094+.48*max(0,1-i/k)**.63)
 spMembers([upper(i) for i in range(k+1)],.054,'trimWhite')
 spMembers([lower(i) for i in range(k+1)],.068,'trimWhite')
 for i in range(k):
  if i%2:beam(upper(i),lower(i+1),.024,'trimWhite',6)
  else:beam(lower(i),upper(i+1),.024,'trimWhite',6)
 x=-33.94
 u=(x+34.87)/(spSkin(z,1,main)[0]+34.87)
 footing=spHead(z,u,main,.104)[2]
 cyl(x,z,topY,.146,footing-topY,'trimWhite',16)
 cyl(x,z,topY,.205,.122,'sportRail',12)
 cyl(x,z,footing-1.014,.171,.14,'trimWhite',12)
 for t in [-1,1]:
  off=z+1.35*t
  if (main and abs(off)>9.23) or (not main and not 8.12<=abs(off)<=32.30):continue
  beam((x,z,footing-.984),spHead(off,u,main,.06),.057,'trimWhite',8)
 beam((x,z,footing-.925),lower(4),.071,'trimWhite',8)
 # The short mast clears the roof by the amount seen on the aerial, rather
 # than crossing the front of the grandstand or the scoreboard.
 peak=(x-.13,z,footing+1.39)
 beam((x,z,footing-.45),peak,.058,'trimWhite',8)
 beam(peak,spHead(z,.68,main,-.012),.036,'trimWhite',8)
 beam(peak,spHead(z,.008,main,-.012),.033,'trimWhite',8)
 # Under-eave floodlight in a dark cast bracket.
 if abs(z)>8.3:
  xq,zq,yq=lower(9)
  beam((xq,zq,yq),(xq,zq,yq-.174),.022,'steel')
  box(xq,zq,yq-.244,.281,.233,.134,'dark')
  box(xq,zq,yq-.251,.234,.195,.013,'lamp')
for side in [-1,1]:
 for q in [8.91,14.3,20.39,26.1,31.73]:spTruss(q*side,False)
 spTruss(5.81*side,True)
# A single transom and two lightly curved, suspended black speaker arrays.
for t in [-1,1]:
 z=5.81*t;x,_,y=spHead(z,.82,True,.19)
 beam((x,z,y+.205),(x,z,y-.44),.032,'graphite')
 for i in range(5):
  box(x+.006*i*i,z,y-.634-i*.189,.262,.193,.183,'screenBlack')
  box(x+.134+.006*i*i,z,y-.616-i*.189,.014,.169,.148,'graphite')
 beam((-31.15,z,standY+6.997),spHead(z,.38,True,.025),.039,'graphite')
box(-31.15,0,standY+6.63,.213,11.74,.385,'screenBlack')


group('06  热身区 · 直跑道、跳远与三色采光亭')
# The western extension is aligned to the athletics frame, not the world axes.
# A narrow green apron surrounds the far end of the sprint straight.
warmEdge=[(-34.42,-32.48),(-34.42,-42.9),(-32.15,-54.8),(-28.12,-66.65),
          (-26.62,-68.2),(-4.47,-68.2),(-3.58,-67.15),(-3.42,-63.1),(-1.19,-57.4),
          (1.41,-53.68),(5.316,-51.33)]
warmFoot=warmEdge+[(-3.6,-50.7),(-13.15,-47.82),(-18.55,-43.68),(-23.2,-37.34),(-25.08,-32.48)]
prism(warmFoot,.16,H-.68,'concrete')
prism(warmFoot,H-.52,.512,'wall')
prism(warmFoot,H-.008,.137,'turq')
spFence(warmEdge,surfaceY-.007,4.46,.715)
# Tall scoops with a deep-set, split clerestory. Review against the aerial and
# the yellow/blue/green sequence immediately left of the gym in the field photo.
for j,m in enumerate(['yellow','blue','teal']):
 x=-12.91;z=-50.11-j*3.05;y=5.474
 box(x,z,y,7.33,1.90,1.265,m)
 box(x,z,y+1.24,7.33,1.408,1.437,m)
 for side in [-1,1]:
  box(x+side*3.387,z,y+1.26,.556,1.9,1.43,m)
  box(x,z+.811*side,y+1.287,6.26,.059,1.294,'graphite')
  for k in range(6):
   box(x+(k-2.5)*1.033,z+.842*side,y+1.318,.985,.035,1.225,'glassB' if k%4 else 'glassC')
  box(x,z+.902*side,y+1.237,6.29,.11,.079,'aluminium')
 box(x,z,y+2.567,7.34,1.91,.249,m)
 box(x,z,y+2.816,7.39,1.969,.06,m)
 box(x,z,y+2.873,7.07,1.59,.018,'pale')
loc(0,0)
def tennis(x,z,h,cross=False):
 global T
 old=T;X,Z=pt(x,z);loc(X,Z,old[2]+(pi/2 if cross else 0))
 box(0,0,h,11.15,23.94,.036,'tennis')
 y=h+.044
 rim(rect(0,0,10.96,23.77),y,.098,.012,'line')
 for i in [-1,1]:
  line(4.11*i,-11.89,4.11*i,11.89,y,.085)
  line(-4.11,6.4*i,4.11,6.4*i,y,.09)

  cyl(5.76*i,0,y,.05,1.087,'sportFrame',10);cyl(5.76*i,0,y,.117,.036,'meshgreen',10)
 spLine((0,-6.4),(0,6.4),y+.015,.063)
 # A gently sagging 0.914 m centre-band, not a rigid ladder.
 for j in range(16):
  def top(j):
   t=j/8-1;return (5.76*t,0,y+.918+.155*t*t)
  a=top(j);b=top(j+1)
  spQuad('sportMesh',(a[0],0,y+.035),a,b,(b[0],0,y+.035))
  beam(a,b,.022,'snow',6)
 box(0,0,y,.052,.034,.923,'snow')
 loc(*old)
# 07–08 篮球馆 | 采用实拍正向立面的分带；剖面以架空操场地坪为基准。
# 立面比例参考：外包宽约 497 px，依次为顶边 13 / 栅 22 / 上墙 81 / 窗 17 / 下墙 30 / 柱廊约 79 px。
# 航拍封面：双网球场、绿顶缓冲区、架空层弧形玻璃、四条蓝色环道（以 0665、0712 近景的五根白线校正）。
G=(-38,-54.2,.36)
loc(*G)
palette.update(ivory='fff9e9',shell='faf5e9',shellB='f7f2e6',joint='d7d2c7',lip='eee9db',soffit='c8c6bc',aluminium='d5d7d1',graphite='44545d',bronze='838b86',gymBlue='247fb9',gymSurf='528d82',gymMat='a34f41',glassA='4f6878',glassB='617e8e',glassC='405c6b',glassD='78909a',glassE='324e5f',glassF='2d4452',glassG='436172',glassH='587282',lamp='fff3ca',gymTeal='21645f',meshBlue='286677')
R=18.0
J=8.25
D=5.44
# 统一放样：弧段和直段有独立的采样密度，全周连续闭合，无开口。
def circuit(r,n=80,k=24):
 return (arc(0,J,r,0,pi,n)[:-1]+[(-r,J-2*J*i/k) for i in range(k)]+
         arc(0,-J,r,pi,2*pi,n)[:-1]+[(r,-J+2*J*i/k) for i in range(k)])
def profile(rows,mat,n=80,k=16):
 rings=[circuit(r,n,k) for r,y in rows]
 v=[vertex(x,z,rows[i][1]) for i,row in enumerate(rings) for x,z in row]
 N=len(rings[0]);f=[]
 for b in range(len(rows)):
  lo=b*N;hi=(b+1)%len(rows)*N
  for i in range(N):
   j=(i+1)%N;f.append((lo+i,hi+i,hi+j,lo+j))
 batch(mat,v,f)
def band(r,y,h,w,m,n=80,k=16):profile([(r,y),(r,y+h),(r-w,y+h),(r-w,y)],m,n,k)
def bays(r,n=36,k=12):
 p=circuit(r,n,k)
 for i,(a,b) in enumerate(zip(p,p[1:]+p[:1])):
  x,z=a;u,v=b;lng=hypot(u-x,v-z)
  yield i,a,b,((v-z)/lng,(x-u)/lng),lng
def glazing(r,y,h,upper=False):
 # 每个单元使用实玻璃面、两道埋框和错落的冷色反光，屋檐下另设深色上亮子。
 n,k=(40,12) if upper else (36,12)
 colors=['glassA','glassA','glassB','glassA','glassC','glassB','glassA','glassB','glassD','glassB','glassA','glassC','glassC','glassB','glassA'] if upper else ['glassE','glassG','glassF','glassG','glassE','glassH','glassG','glassE','glassG','glassG','glassH','glassF','glassG']
 for i,a,b,(nx,nz),L in bays(r,n,k):
  x,z=a;u,v=b
  def sample(s,t,e=.0):return vertex(x+(u-x)*s+nx*e,z+(v-z)*s+nz*e,y+h*t)
  def plane(m,q,e):batch(m,[sample(s,t,e) for s,t in q],[(0,1,2,3)])
  if not upper and g8doorBay(i,n):continue
  c=colors[(i+int(i/9))%len(colors)]
  plane(c,[(0,0),(0,1),(1,1),(1,0)],0)

  # Glass colour and reflection come from the material, not painted diagonals.
  if upper:
   plane('glassC',[(0,.924),(0,1),(1,1),(1,.924)],.009)
  else:
   plane('glassF',[(0,.796),(0,1),(1,1),(1,.796)],.008)
   plane('glassE',[(0,0),(0,.084),(1,.084),(1,0)],.009)
   for s in [.202,.225]:
    plane('aluminium',[(0,s),(0,s+.0044),(1,s+.0044),(1,s)],.012)
   # Casement inserts and upper crossbars in 0612.
   if i%4==1:
    for s in [.035,.512,.965]:
     plane('graphite',[(s-.016,.094),(s-.016,.564),(s+.016,.564),(s+.016,.094)],.023)
    for t in [.095,.558]:
     plane('graphite',[(.028,t-.007),(.028,t+.007),(.98,t+.007),(.98,t-.007)],.024)
  ang=atan2(nx,nz);w=.065 if i%3 else .101
  box(x+nx*.03,z+nz*.03,y,w,.12,h,'graphite',ang)
  if not upper:box(x+nx*.098,z+nz*.098,y,.037,.026,h,'bronze',ang)

# --- G8: lower hall, stair and two suspended circulation levels ---
palette.setdefault('classTransom','b3d3df')
def g8slab(r,y,h,m,cut,n=80):
 # Split the structural plate around a real rectangular stair opening.
 # Both circular ends run the very same sampled tangent as the V7 shell.
 x0,x1,z0,z1=cut
 assert -r<x0<x1<r and -J<z0<z1<J
 prism(arc(0,-J,r,pi,2*pi,n)+[(r,z0),(-r,z0)],y,h,m)
 prism(arc(0,J,r,0,pi,n)+[(-r,z1),(r,z1)],y,h,m)
 for a,b in [(-r,x0),(x1,r)]:box((a+b)/2,(z0+z1)/2,y,b-a,z1-z0,h,m)
def g8doorBay(i,n):
 return i<n and any(abs((i+.5)*pi/n-a)<.20 for a in [.63,2.085])
def g8frame(x,z,y,w,h,ang,m='graphite'):
 old=T;cx,cz=pt(x,z);loc(cx,cz,old[2]+ang)
 for side in [-1,1]:
  box(side*(w/2+.043),0,y,.086,.167,h+.076,m)
  box(side*(w/2+.044),.094,y+.04,.052,.029,h-.065,'aluminium')
 box(0,0,y+h,w+.172,.167,.081,m)
 box(0,.096,y+h+.012,w+.086,.031,.057,'aluminium')
 loc(*old)

group('07a  篮球馆 · 场地下层与支承')
# DN8A supplies this lower curtain wall with an open south-east chord.
g8slab(22.83,H-.48,.5,'ivory',(11.05,14.65,-.60,6.60),88)
g8slab(22.76,H+.02,.069,'gymSurf',(11.05,14.65,-.60,6.60),88)

group('07b  篮球馆 · 四道环廊、泄水沟与双层扶手')
# 0665 and 0712 clearly show five continuous white stripes and four lanes.
# The dark expansion joint and round rail are both visible in 0713.
band(22.06,D-.002,.018,4.37,'gymBlue',120,12)
for i in range(5):
 r=17.736+1.070*i
 spRibbon(circuit(r-.026,128,12),circuit(r+.026,128,12),D+.0205,'line',True)
spRibbon(circuit(22.122,128,12),circuit(22.326,128,12),D+.0022,'trackRim',True)
for i,a,b,(nx,nz),length in bays(22.22,112,24):
 x,z=a;u,v=b
 # Slit pairs at fixed dimensions, not scaled along faceted return segments.
 for j in range(5):
  t=(j+.5)/5;x0=x+(u-x)*t;z0=z+(v-z)*t
  spLine((x0-.074*nx,z0-.074*nz),(x0+.074*nx,z0+.074*nz),D+.0045,.024,'gymDrain')
def parapetGym(P):
 # Double profile with an inset shadow joint and upper stainless tube.
 stroke(P,D-.039,.222,.407,'concrete')
 stroke(P,D+.37,.226,.079,'gymSlot')
 stroke(P,D+.449,.239,.455,'wall')
 stroke(P,D+.904,.252,.05,'ivory')
 for a,b in zip(P,P[1:]):
  x,z=a;u,v=b;L=hypot(u-x,v-z);n=max(1,math.ceil(L/1.78))
  beam((x,z,D+1.108),(u,v,D+1.108),.038,'sportRail',10)
  for i in range(n):
   t=i/n;spPost(x+t*(u-x),z+t*(v-z),D+.95,.162,.021,'sportRail')
 spPost(*P[-1],D+.95,.162,.021,'sportRail')
parapetGym(arc(0,J,22.66,0,.87,18))
parapetGym(arc(0,J,22.66,1.235,1.735,11))
parapetGym(arc(0,J,22.66,2.245,pi,20)+arc(0,-J,22.66,pi,2*pi,76)+[(22.66,J)])
group('07c  篮球馆 · 下沉玻璃和架空柱廊')
glazing(15.05,D,5.11)
for yy,hh,rr,w,mat in [(D,.18,15.17,.25,'graphite'),(D+.18,.044,15.19,.23,'aluminium'),(D+2.99,.093,15.13,.21,'graphite'),(D+3.10,.041,15.14,.2,'bronze'),(D+4.56,.13,15.13,.19,'graphite')]:
 if yy>D+.23:band(rr,yy,hh,w,mat)
 else:
  for it,a,b,(nx,nz),length in bays(rr-w/2,36,12):
   if not g8doorBay(it,36):bar(a,b,yy,w,hh,mat)
doors=[.63,2.085]
for i,(x,z),q,(nx,nz),L in bays(16.55,40,12):
 if i%4:continue
 if z>J and any(abs(atan2(z-J,x)-a)<.19 for a in doors):continue
 cyl(x,z,D,.287,5.14,'concrete',20)
 cyl(x,z,D,.318,.145,'edge',20)
 cyl(x,z,D+.15,.304,.036,'grey',20)
 cyl(x,z,10.246,.317,.28,'soffit',20)
 cyl(x,z,10.471,.397,.073,'aluminium',20)

# The 0612 frame resolves a continuous, folded white fascia over the court
# glazing and a recessed band of horizontal shade fins above it. Open at doors.
def gymInsideDoor(i,n=96):
 return i<n and any(abs((i+.5)*pi/n-a)<.198 for a in doors)
def gymArcTrim(points,m,n=96,k=16,skip=True):
 rings=[circuit(r,n,k) for r,y in points];L=len(rings[0])
 pts=[vertex(*p,y) for (r,y),row in zip(points,rings) for p in row];faces=[]
 for i in range(L):
  if skip and gymInsideDoor(i,n):continue
  j=(i+1)%L
  for b in range(len(points)-1):
   faces.append((b*L+i,(b+1)*L+i,(b+1)*L+j,b*L+j))
  if skip:
   if gymInsideDoor((i-1)%L,n):faces.append(tuple(b*L+i for b in range(len(points))))
   if gymInsideDoor(j,n):faces.append(tuple(b*L+j for b in reversed(range(len(points)))))
 batch(m,pts,faces)
gymArcTrim([(16.96,8.239),(16.96,8.87),(16.1,8.87),(16.1,8.24)],'gymRibbon')
gymArcTrim([(16.10,8.24),(16.27,8.206),(16.92,8.206),(16.96,8.239)],'ivory')
gymArcTrim([(16.965,8.807),(16.994,8.833),(16.994,8.878),(16.86,8.878)],'lip')
gymArcTrim([(16.49,8.87),(16.49,10.54)],'gymSlot',skip=False)
for yy in [8.962,9.212,9.462,9.712]:
 band(16.95,yy,.09,.317,'graphite',96,16)
 band(16.962,yy+.027,.061,.074,'bronze',96,16)
for i,(x,z),b,(nx,nz),L in bays(16.71,40,12):
 if i%2==0:box(x,z,8.872,.047,.219,1.664,'graphite',atan2(nx,nz))
# Straight on the academic building side. Distinctive recessed circular ports,
# dark service bays, vertical guard bars and rainwater pipes seen in 0665/0712.
for side in [-1,1]:
 z0=6.271*side
 box(16.13,z0,D,1.653,3.924,2.841,'gymCharcoal')
 box(16.978,z0,D,.068,3.924,.386,'edge')
 for y in [D+.41,D+1.69]:box(16.965,z0,y,.021,3.92,.012,'graphite')
 for dz in [-1.391,0,1.391]:box(16.965,z0+dz,D+.383,.026,.013,2.395,'graphite')
 for dz in [-.71,.71]:
  for y in [D+1.019,D+2.24]:
   z=z0+dz
   # Raised edge around a dark recessed centre.
   beam((16.956,z,y),(16.995,z,y),.202,'edge',18)
   beam((16.997,z,y),(17.001,z,y),.165,'gymSlot',18)
 z=z0+side*1.29
 spPost(17.035,z,D,2.766,.042,'bronze')
 for j in [.37,1.675,2.70]:
  box(16.995,z,D+j,.163,.104,.046,'graphite')
 x=16.859;z=z0-side*1.39
 box(x+.141,z,D+2.671,.31,.243,.113,'steel')
 box(x+.153,z,D+2.655,.252,.211,.02,'lamp')
box(16.028,0,D,1.74,8.62,.234,'gymCharcoal')
box(16.37,0,D+.234,1.041,8.62,.069,'concrete')
for z in [-4.2,0,4.2]:
 box(16.33,z,D,.977,.413,2.803,'gymCharcoal')
spWalkRail([(16.639,-4.13),(16.639,4.13)],D+.30,1.057,'sportRail',.133)
# Soffit joists are lifted clear of the service lane. An overhead enclosed
# passage connects to the north wing; sit on the floor band, not the windows.
for z in [-7.77,-5.19,-2.61,0,2.61,5.19,7.77]:
 box(17.35,z,10.244,1.21,.128,.28,'soffit')
# 入口位于蓝色环道内侧。门楣字号按人尺度处理；第二扇为可玩性补足的场地侧出入口。
gymTitles=[]
group('GX8A · 馆外双门与柱廊收口')
for j,a in enumerate(doors):
 # Curtain wall bays end at the nearest actual mullions. Return both ends of
 # the curved wall to a flush straight vestibule, leaving a 3.35 m clear opening.
 cut=[i for i in range(36) if abs((i+.5)*pi/36-a)<.20]
 for side,k in [(-1,max(cut)+1),(1,min(cut))]:
  aa=k*pi/36
  p=15.05*cos(aa),J+15.05*sin(aa)
  q=15.14*cos(a)+side*2.768*sin(a),J+15.14*sin(a)-side*2.768*cos(a)
  bar(p,q,D,.109,3.44,'glassF')
  bar(p,q,D,.152,.217,'graphite')
  bar(p,q,D+3.41,.123,1.69,'glassG')
  spPost(*p,D,5.093,.051,'graphite')
 x,z=pt(15.14*cos(a),J+15.14*sin(a));angle=G[2]+pi/2-a
 loc(x,z,angle)
 for t in [-1,1]:
  # Fixed sidelights and the two open leaves folded back inside each jamb.
  box(t*2.237,.061,D+.023,.968,.09,2.642,'glassB')
  for u in [1.716,2.704]:
   box(t*u,.087,D,.072,.186,2.751,'graphite')
   box(t*u,.19,D,.039,.032,2.696,'aluminium')
  for y in [.026,1.058,1.137,2.59]:
   box(t*2.214,.124,D+y,.989,.081,.049,'aluminium')
  box(t*1.643,-.688,D+.065,.069,1.414,2.503,'glassA')
  for zz in [-1.385,-.003]:
   box(t*1.64,zz,D+.048,.098,.063,2.552,'aluminium')
  for y in [.067,1.038,2.502]:
   box(t*1.638,-.69,D+y,.109,1.42,.076,'aluminium')
  for h in [.76,1.55]:
   beam((t*1.62,-1.25,D+h),(t*1.514,-1.25,D+h),.018,'aluminium',8)
  spPost(t*1.514,-1.25,D+.747,.824,.023,'ivory')
  box(t*2.814,.087,D,.184,.54,3.717,'ivory')
  box(t*2.814,.38,D+1.71,.084,.07,.441,'lamp')
 box(0,.017,D+2.608,5.65,.17,.653,'glassC')
 for k in range(7):box((k-3)*.891,.136,D+2.607,.049,.11,.637,'aluminium')
 for h in [2.591,3.173]:box(0,.136,D+h,5.62,.159,.075,'aluminium')
 box(0,.017,D+3.25,5.655,.268,1.867,'gymSlot')
 box(0,.17,D+3.26,5.87,.513,.57,'gymTeal')
 box(0,.483,D+3.833,6.14,1.224,.117,'ivory')
 for t in [-2.1,-1.4,1.4,2.1]:cyl(t,.791,D+3.81,.096,.031,'lamp',12)
 tx,tz=pt(0,.438);gymTitles.append(('篮 球 馆',(tx,-tz,D+3.558),angle,.348,'snow'))
 box(0,.83,D+.004,3.63,1.12,.022,'gymMat' if not j else 'edge')
 for l in range(6):box(0,.4+.17*l,D+.026,3.54,.016,.003,'bronze' if not j else 'grey')
 loc(*G)
group('08a  篮球馆 · 象牙白折边幕墙')
# 檐底内凹，沿弧面收边；下白墙厚度减至约 2.05m，取消旧壳体上的深色实线。
band(17.81,10.55,.209,2.94,'soffit',80,16)
profile([(17.77,10.54),(17.95,10.61),(18,10.676),(18,10.94),(17.61,10.94),(17.61,10.54)],'shell')
for r,y,w in [(17.53,10.526,.071),(16.19,10.519,.045),(15.48,10.519,.033)]:band(r,y,.037,w,'bronze')
for i,(x,z),q,(nx,nz),L in bays(17.28,40,12):
 if i%2==0:cyl(x,z,10.511,.079,.048,'lamp',10)
def cladding(y0,y1,layers,r=18.0):
 # 湿接缝：接缝位置采用内收、反边和浅色缝底；竖缝沿面板模数分布。
 n=80;k=24
 for layer in range(layers):
  h=(y1-y0)/layers;y=y0+layer*h
  band(r-.069,y,h,.083,'joint',n,k)
  for i,a,b,(nx,nz),L in bays(r,n,k):
   x,z=a;u,v=b
   cut=.009 if (i+1)%2==0 else 0;cut2=.009 if i%2==0 else 0
   p=(x+(u-x)*cut2/L,z+(v-z)*cut2/L);q=(u-(u-x)*cut/L,v-(v-z)*cut/L)
   spec='shellB' if (i//2+layer*2)%11 in [1,6] else 'shell'
   q0=(p[0]-nx*.082,p[1]-nz*.082);q1=(q[0]-nx*.082,q[1]-nz*.082)
   prism([p,q,q1,q0],y+.0075,h-.015,spec)
cladding(10.89,12.59,1)
profile([(18.004,12.569),(18.004,12.625),(17.943,12.676),(17.68,12.676),(17.68,12.569)],'lip')
band(17.837,12.677,.061,.194,'graphite')
glazing(17.801,12.716,1.247,True)
band(17.879,13.935,.063,.221,'graphite')
profile([(17.68,13.986),(17.964,13.986),(18,14.041),(18,14.10),(17.68,14.10)],'lip')
cladding(14.063,19.786,3)
band(17.994,19.78,.093,.23,'lip')
profile([(18.018,19.862),(18.018,19.94),(17.958,19.99),(17.61,19.99),(17.61,19.862)],'ivory')
group('08b  篮球馆 · 开缝铝格栅和上冠')
band(17.96,19.97,.323,.306,'shell')
band(18.026,20.278,.066,.443,'ivory')
g8slab(17.532,19.93,.742,'soffit',(14.91,16.42,-.82,5.37),80)
g8slab(17.51,20.672,.088,'gymSurf',(14.91,16.42,-.82,5.37),80)
for i in range(5):
 yy=20.498+.302*i
 band(17.951,yy,.051,.163,'aluminium')
 band(17.966,yy+.025,.026,.053,'ivory')
for i,(x,z),q,(nx,nz),L in bays(17.79,40,12):
 if i%2:continue
 for off in [-.133,.133]:
  box(x+nz*off,z-nx*off,20.338,.077,.21,1.624,'bronze',atan2(nx,nz))
  box(x+nz*off+.105*nx,z-nx*off+.105*nz,20.338,.053,.023,1.624,'ivory',atan2(nx,nz))
 bandH=21.902
band(18.013,21.901,.074,.516,'lip')
band(17.989,21.975,.779,.429,'shell')
profile([(18.036,22.752),(18.036,22.802),(17.984,22.847),(17.496,22.847),(17.496,22.752)],'ivory')

group('08c  篮球馆 · 双网球场、分段遮棚与机房')
box(0,-1,20.755,29.28,31.58,.062,'gymBlue')
for x in [-7.48,7.48]:tennis(x,-1,20.82)
# Genuine dark mesh above the low windscreen. Panel edges match the surround.
for P in [[(-14.7,14.8),(-14.7,-16.8),(14.7,-16.8),(14.7,-4.94)],[(14.7,-2.57),(14.7,14.8),(1.31,14.8)],
          [(-14.7,14.8),(-1.31,14.8)]]:
 spFence(P,20.808,3.815,0,'sportFrame','sportMesh',2.63)
for s in [-1,1]:
 for z0,z1 in ([(-16.785,14.785)] if s<0 else [(-16.785,-4.94),(-2.57,14.785)]):
  box(s*14.68,(z0+z1)/2,20.806,.023,z1-z0,1.52,'meshgreen')
  box(s*14.68,(z0+z1)/2,22.325,.049,z1-z0,.039,'sportFrame')
 box(s*7.978,14.78,20.806,13.336,.024,1.52,'meshgreen')
 box(s*7.978,14.78,22.325,13.336,.049,.039,'sportFrame')
box(0,-16.792,20.806,29.34,.025,1.52,'meshgreen')
box(0,-16.792,22.325,29.34,.042,.037,'sportFrame')
# The airborne cover resolves a double row of benches under bent translucent
# covers down the centre; the 04/04 ground view confirms the seat profile.
def spBench(x,z,side,y,roof=True):
 for t in [-.826,.826]:
  box(x,z+t,y,.436,.067,.427,'sportFrame')
  box(x-.207*side,z+t,y,.058,.067,.846,'sportFrame')
  if roof:
   box(x-.28*side,z+t,y,.059,.061,1.819,'sportRail')
   beam((x-.28*side,z+t,y+1.784),(x+.29*side,z+t,y+1.894),.025,'sportRail')
 for i in range(4):
  box(x+(.055+i*.112-.212)*side,z,y+.426,.098,1.927,.041,'sportFrame')
  box(x-.183*side,z,y+.505+.103*i,.044,1.927,.086,'sportFrame')
 if roof:
  def edgeP(k,zz):
   t=k/12;return (x+side*(-.32+t*.994),z+zz,y+1.809+.144*sin(pi*t)+.023*t)
  for k in range(12):
   spQuad('snow',edgeP(k,-.987),edgeP(k,.987),edgeP(k+1,.987),edgeP(k+1,-.987))
  for t in [-.987,.987]:spMembers([edgeP(i,t) for i in range(13)],.018,'aluminium',6)
  for k in [0,12]:beam(edgeP(k,-.987),edgeP(k,.987),.023,'sportRail')
for z in [-3.1,-1,1.1]:
 for side in [-1,1]:spBench(.313*side,z,side,20.822,True)
# Service parapet, condenser cabinets and off-white return panels.
box(-15.404,-1.71,20.759,1.391,21.67,2.697,'wall')
box(-15.40,-1.71,23.456,1.478,21.75,.077,'pale')
for z in [-10,-7.55,-5.1,-2.65,-.2,2.25,4.7,7.15]:hvac(-15.404,z,23.533,1.201,1.919)
for i in [-1,1]:
 box(i*6.91,-19.18,20.759,10.54,2.887,2.681,'wall')
 box(i*6.91,-19.18,23.44,10.76,2.98,.085,'pale')
 for j in range(4):hvac(i*6.91+(j-1.5)*2.39,-19.31,23.525,1.76,1.51)
 box(i*5.434,-17.729,20.791,1.418,.051,2.318,'graphite')
 for k in range(14):box(i*5.434,-17.696,21.03+.131*k,1.265,.053,.049,'steel')
box(0,-19.18,23.12,3.39,2.86,.37,'wall')
cyl(0,-22.84,20.76,1.565,2.699,'yellow',48)
# Overhead link on the straight (0665 / 0712); stop at the west face of the
# northern teaching wing instead of leaving either end of the floor cantilevered.
group('08d  北楼连接桥 · 环廊上空')
loc(0,0)
def spHighBridge():
 # The two glazed bridges connect to real floor faces of the north wing.
 # Clip the actual metal lining, joint backing and high glazing; a decorative
 # frame alone would leave an invisible barrier at the mouth of each bridge.
 def left(z,x=17.72):return G[0]+(x+(z-G[1])*sin(.36))/cos(.36)
 def split(poly,axis,edge,sign):
  a=[];b=[]
  for p,q in zip(poly,poly[1:]+poly[:1]):
   u=(p[axis]-edge)*sign;v=(q[axis]-edge)*sign
   (a if u>=0 else b).append(p)
   if u*v<0:
    t=u/(u-v);w=tuple(p[k]+(q[k]-p[k])*t for k in range(3));a.append(w);b.append(w)
  return a,b
 def trim(poly,lo,hi):
  other=[];inside=poly
  for axis,edge,sign in [(1,62.12,1),(1,66.38,-1),(2,lo,1),(2,hi,-1)]:
   inside,out=split(inside,axis,edge,sign)
   if len(out)>2:other.append(out)
   if len(inside)<3:break
  return other
 for key,(vs,faces) in list(data.items()):
  if not key[0].startswith('08a '):continue
  out=[];extra=[]
  for face in faces:
   poly=[vs[i] for i in face]
   if max(p[0] for p in poly)<-26 or min(p[1] for p in poly)>=66.38 or max(p[1] for p in poly)<=62.12:
    out.append(face);continue
   ps=[poly]
   for elev in [13.485,17.485]:
    if min(p[2] for p in poly)>=elev+2.354 or max(p[2] for p in poly)<=elev-.034:continue
    ps=[c for p in ps for c in trim(p,elev-.034,elev+2.354)]
   if len(ps)==1 and ps[0] is poly:out.append(face);continue
   for p in ps:
    if len(p)<3:continue
    j=len(vs)+len(extra);extra.extend(p);out.append(tuple(range(j,j+len(p))))
  vs.extend(extra);faces[:]=out
 P=[(left(-66.7),-66.7),(-14.85,-66.7),(-14.85,-61.78),(left(-61.78),-61.78)]
 for y in [13.485,17.485,21.485]:
  prism(P,y-.398,.354,'wall');prism(P,y-.044,.044,'pale')
  for a,b in [(P[0],P[1]),(P[2],P[3])]:bar(a,b,y-.41,.145,.067,'pale')
  if y>20:continue
  for z in [-66.7,-61.78]:
   x0=left(z);lng=-14.85-x0;c=x0+lng/2
   box(c,z,y,lng,.21,1.004,'wall')
   box(c,z,y+3.296,lng,.21,.362,'wall')
   box(c,z,y+.997,lng,.053,2.312,'classTransom')
   for i in range(6):
    xx=x0+i*lng/5
    box(xx,z,y+.986,.07,.192,2.344,'graphite')
   box(c,z,y+2.642,lng,.192,.061,'aluminium')
   box(c,z,y+.984,lng,.286,.047,'pale')
  for z in [-66.405,-62.095]:
   bar((left(z,17.56),z),(left(z,18.10),z),y-.018,.095,2.407,'aluminium')
  for xg in [17.62,18.04]:
   bar((left(-66.42,xg),-66.42),(left(-62.08,xg),-62.08),y+2.315,.108,.117,'aluminium')
  for x in [-19.87,-16.915]:
   box(x,-64.24,y+3.545,.308,2.175,.068,'aluminium')
   box(x,-64.24,y+3.539,.258,2.128,.012,'lamp')
 for t in [0,.23,.48,.73,1]:
  z=-66.66+4.84*t
  bar((left(z),z),(-14.87,z),12.726,.15,.396,'soffit')
 for x in [-19.39,-16.92]:box(x,-64.24,12.69,.28,4.883,.395,'soffit')
spHighBridge()
loc(*G)


group('GY8S · 食堂至球馆及两层高桥的回转梯')
palette.update(g8Stone='c4c7c5',g8Nose='78858b',g8Wall='e0e4e3',g8Kicker='8b9da3',g8Sign='247597',g8Glass='87b4c4')
def g8sidePrism(x0,x1,q,m):
 # Sloping soffit, not solid boxes down to a common ground plane: the
 # flights below are walkable along their complete length.
 n=len(q)
 vs=[vertex(x,z,y) for x in [x0,x1] for z,y in q]
 fs=[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
 batch(m,vs,fs)
def g8flight(x0,x1,z0,z1,h0,h1,n):
 step=(h1-h0)/n;d=(z1-z0)/n;y0=h0-.206;y1=h1-.206
 g8sidePrism(x0,x1,[(z0,y0),(z1,y1),(z1,h1-.037),(z0,h0-.037)],'g8Wall')
 for i in range(n):
  z=z0+(i+.5)*d;h=h0+(i+1)*step
  box((x0+x1)/2,z,h-step-.041,x1-x0,abs(d),step+.012,'g8Stone')
  box((x0+x1)/2,z,h-.029,x1-x0,abs(d),.029,'pale')
  box((x0+x1)/2,z-.384*d,h+.0005,x1-x0-.031,.028,.0017,'g8Nose')
 for side,x in enumerate([x0+.056,x1-.056]):
  P=[]
  for k in range(5):
   t=(.44+(n-.88)*k/4)/n;z=z0+(z1-z0)*t;h=h0+(h1-h0)*t
   H=h0+(int(t*n)+1)*step
   spPost(x,z,H-.015,h+.997-H,.021,'sportRail')
   spPost(x,z,H-.002,.042,.039,'g8Nose')
   P.append((x,z,h+.98))
  for u,v in zip(P,P[1:]):
   beam(u,v,.032,'sportRail',8)
   for dy in [.39,.69]:
    beam((u[0],u[1],u[2]-dy),(v[0],v[1],v[2]-dy),.014,'sportRail',6)
  for u in [P[0],P[-1]]:ell(*u,.032,.032,.032,'sportRail',8,4)
def g8landing(x0,x1,z0,z1,y):
 box((x0+x1)/2,(z0+z1)/2,y-.223,x1-x0,z1-z0,.179,'g8Wall')
 box((x0+x1)/2,(z0+z1)/2,y-.044,x1-x0,z1-z0,.044,'pale')
def g8light(x,z,h,w=.38,d=1.28):
 box(x,z,h-.059,w+.047,d+.041,.059,'aluminium')
 box(x,z,h-.065,w,d,.012,'light')
def g8indicator(x,z,y,sign=1):
 box(x,z,y+.01,.635,.058,.207,'g8Sign')
 for j in [-1,1]:box(x+j*.177,z+.034*sign,y+.071,.129,.016,.076,'light')
box(11.116,3,.236,.132,7.2,19.694,'g8Wall')
box(14.584,3,.236,.132,7.2,19.694,'g8Wall')
box(12.85,-.532,.236,3.345,.136,19.694,'g8Wall')
# The two side walls are continuous above the flights. At the south end
# the lower dining room, sports floor and both enclosed bridges are open.
levels=[.236,5.439,9.462,13.485,17.485]
for j,y in enumerate(levels):
 nextY=levels[j+1] if j<4 else 19.93
 if j:
  g8landing(11.182,14.518,5.034,6.60,y)
 if j!=2:
  for x in [11.272,14.428]:box(x,6.531,y,.18,.137,2.33,'g8Wall')
  box(12.85,6.531,y+2.33,3.335,.137,nextY-y-2.33,'g8Wall')
  g8frame(12.85,6.532,y,2.905,2.294,0)
  if j<4:g8indicator(12.85,6.621,y+2.421,1)
 else:box(12.85,6.531,y,3.335,.137,nextY-y,'g8Wall')
 if j<4:
  mid=(y+nextY)/2;n=15 if j==0 else 12
  g8flight(11.182,12.798,5.034,1.036,y,mid,n)
  g8flight(12.902,14.518,1.036,5.034,mid,nextY,n)
  g8landing(11.182,14.518,-.464,1.036,mid)
  g8light(12.85,5.82,nextY-.223,1.24,.21)
  if j<3:g8light(12.85,.244,(nextY+levels[j+2])/2-.223,1.24,.21)
  else:g8light(12.85,.244,19.929,1.24,.21)
for yy in [5.439,9.462,13.485,17.485]:
 box(12.85,-.451,yy-1.19,1.09,.031,.38,'g8Sign')
 for j in range(1 if yy<6 else 2 if yy<11 else 3 if yy<15 else 4):
  box(12.52+.18*j,-.428,yy-1.125,.079,.02,.229,'ivory')
g8light(12.85,5.016,19.93,1.22,.24)
group('GY8B · 北楼空桥接驳廊')
for y in [13.485,17.485]:
 g8landing(14.65,17.825,-7.934,8.207,y)
 g8landing(11.05,14.65,6.6,8.207,y)
 # The gallery faces the gym, above the lower glazed shell.
 for u,v in [((14.733,-7.84),(17.737,-7.84)),((14.733,-7.84),(14.733,-.528)),
             ((11.136,6.57),(11.136,8.123)),((11.136,8.123),(17.73,8.123))]:
  bar(u,v,y,.141,.298,'g8Wall');rail([u,v],y+.292,.875,1.42,'sportRail',True)
 for zz in [-5.38,-1.09,2.43,7.32]:
  if y<15:g8light(16.22,zz,17.26,.26,1.31)
  else:g8light(17.038,zz,19.929,.212,1.09)
 # Edge below each mezzanine, visible from the entry level.
 bar((11.083,8.154),(17.72,8.154),y-.348,.141,.166,'soffit')
 bar((14.703,-7.899),(17.72,-7.899),y-.348,.141,.166,'soffit')
group('GX8T · 屋面东侧疏散梯与球场入口')
g8flight(14.957,16.376,5.293,-.82,17.485,20.760,19)
# The roof hatch lies wholly outside the double playing rectangle. The return
# path joins an opening in the existing east fence, not a sideline teleport.
for x in [14.945,16.385]:
 box(x,2.275,20.754,.070,6.177,1.028,'wall')
 box(x,2.275,21.782,.103,6.222,.052,'aluminium')
 for z in [-.792,1.249,3.292,5.322]:
  box(x,z,21.834,.081,.084,1.283,'aluminium')
 for z in [.229,2.27,4.311]:
  box(x,z,21.834,.041,1.967,1.257,'classTransom')
box(15.665,5.34,20.76,1.46,.06,2.353,'wall')
box(15.665,2.075,23.106,1.79,6.815,.123,'pale')
box(15.665,2.075,23.229,1.81,6.83,.039,'aluminium')
g8light(15.665,.204,23.106,.216,1.03)
g8light(15.665,4.016,23.106,.216,1.03)


# Original draw order, hoop dimensions and net stitching retained
def g8court():

 # The court stays on the estimated athletic axis, not the axis of the city grid.
 loc(*G)
 palette.update(sky='adc8d8',light='fffcef',slate='383d49',orchid='b53f43',
                courtWall='e1e0db',g8Jamb='426a7c')
 group('GY8C · 运动木地板')
 palette.update(
  courtAsh='ead6b9', courtBirch='e8d1b1', courtMilk='efdbc0', courtWheat='e3cba9',
  courtSeam='c2aa8f',whiteMark='fffefa',floorTrim='8c7867',padIce='91aac6',padInk='728fac',
  chalk='f9f8f4',gymDaylight='d4e8f5',gymSkyglass='c3deef',gymTransom='abc9d7',frame='344451',
  vent='253846',cable='454954',rafter='474955',baffle='e8e7e3',baffleEdge='a4a5a8',
  postBlue='206089',postInk='183e60',postBand='44a2c6',postSilver='bfcdd6',
  glassBoard='c7edf6',hoopOrange='f16422',netCotton='fffff4',insignia='e21c2c',starGold='ffdf2a')

 def plane4(p,m):batch(m,[vertex(*v) for v in p],[(0,1,2,3)])
 def deck(x,z,w,d,h,m):plane4([(a,b,h) for a,b in rect(x,z,w,d)],m)
 def zLimit(x):return min(18.55,J+(11.96-x*cos(.63))/sin(.63))
 def xLimit(z):return min(10.65,(11.96-(z-J)*sin(.63))/cos(.63))
 outline=[(-10.65,-18.55),(10.65,-18.55),(10.65,zLimit(10.65)),(xLimit(18.55),18.55),(-10.65,18.55)]
 prism(outline,-.001,.050,'courtSeam')
 wood_rng=random.Random(412)
 for i in range(142):
  a=-10.65+.15*i+.0004;b=a+.1492
  z=-18.55
  while z<zLimit(a)-.002:
   zz=z+(wood_rng.uniform(.55,2.85) if z==-18.55 else wood_rng.uniform(2.2,3.1))
   if zLimit(a)-zz<.32:zz=zLimit(a)
   m=wood_rng.choice(['courtBirch','courtAsh','courtAsh','courtMilk','courtWheat','courtBirch','courtAsh'])
   v0=z+.0009;v1=min(zLimit(b),zz)-.0009;v2=min(zLimit(a),zz)-.0009
   if v0<v1:plane4([(a,v0,.051),(a,v2,.051),(b,v1,.051),(b,v0,.051)],m)
   z=zz
 # 球线：球场净尺寸以内缘计，圆弧按外缘计；避免在木地板上形成碰撞台阶。
 group('GY8C · 28×15 比赛划线')
 def mark(p,q,y=.055,w=.05):
  x,z=p;u,v=q
  pp=rect((x+u)/2,(z+v)/2,hypot(u-x,v-z)+.001,w,-atan2(v-z,u-x))
  plane4([(a,b,y) for a,b in pp],'whiteMark')
 def bend(x,z,r,a,b,n=48,y=.055,w=.05):
  outer=arc(x,z,r+w/2,a,b,n);inner=arc(x,z,r-w/2,a,b,n)
  for i in range(n):
   plane4([(u,v,y) for u,v in [inner[i],inner[i+1],outer[i+1],outer[i]]],'whiteMark')
 for a,b in zip(rect(0,0,15.05,28.05),rect(0,0,15.05,28.05)[1:]+rect(0,0,15.05,28.05)[:1]):mark(a,b)
 mark((-7.65,0),(7.65,0),.056)
 bend(0,0,1.775,0,2*pi,96)
 for s in [-1,1]:
  # 下方篮架朝 -Z；上方篮架反向
  z=s*12.425
  mid=-s*pi/2
  # 罚球区外边线及抢篮板站位
  for k in [-1,1]:
   mark((2.425*k,s*14),(2.425*k,s*8.225))
   for d in [1.75,2.6,2.98,3.83,4.68]:
    mark((2.45*k,s*(14-d)),(2.55*k,s*(14-d)))
   deck(2.5*k,s*11.21,.1,.38,.056,'whiteMark')
   mark((7.55*k,s*8.325),(7.7*k,s*8.325))
  mark((-2.45,s*8.225),(2.45,s*8.225))
  bend(0,s*8.225,1.775,mid-pi/2,mid+pi/2)
  # 三分线直段与圆弧精确相交，篮圈在端线内 1.575m
  aa=math.asin(6.575/6.725)
  bend(0,z,6.725,mid-aa,mid+aa,96)
  for k in [-1,1]:
   mark((6.575*k,z-s*sqrt(6.725**2-6.575**2)),(6.575*k,s*14))
   mark((1.275*k,z),(1.275*k,z+s*.375))
  bend(0,z,1.275,mid-pi/2,mid+pi/2,44)
 # 两端器材。透明钢化板、标志线、缓冲包、实心钢圈和交错编织球网
 def goal(s):
  old=T;loc(G[0],G[1],G[2]+(0 if s>0 else pi))
  h=.051
  group('GY8C · 移动底座与悬臂')
  box(0,17.125,h+.095,1.56,2.16,.46,'postInk')
  box(0,17.17,h+.51,1.48,2,.14,'postBlue')
  for k in [-1,1]:
   box(k*.753,17.12,h+.24,.06,2.1,.095,'postBand')
   for zz in [16.31,17.91]:
    beam((k*.59,zz,h+.11),(k*.78,zz,h+.11),.11,'vent',14)
    beam((k*.775,zz,h+.11),(k*.789,zz,h+.11),.049,'postSilver',12)
   # 伸缩拉杆与台架
   beam((k*.48,17.85,h+.57),(k*.48,16.12,h+2.65),.062,'postSilver',8)
   beam((k*.48,17.85,h+.57),(k*.48,16.95,h+1.66),.088,'postBlue',8)
   beam((k*.46,16.62,h+.61),(k*.46,15.83,h+2.9),.089,'postBlue',8)
   beam((k*.42,15.93,h+2.72),(k*.2,13.01,h+3.43),.061,'postSilver',8)
   beam((k*.45,16.01,h+3.16),(k*.54,12.91,h+3.18),.05,'postBlue',8)
   beam((k*.12,13.67,h+3.24),(k*.61,12.9,h+3.87),.041,'postSilver',8)
  box(0,16.22,h+.1,1.32,.36,1.99,'postBlue')
  box(0,16.029,h+.24,1.32,.028,.097,'postBand')
  box(0,16.029,h+1.94,1.32,.029,.054,'postBand')
  box(0,16.21,h+2.09,1.27,.32,.13,'postInk')
  box(0,15.98,h+2.21,.61,.37,1,'postBlue')
  box(0,14.5,h+3.08,.39,3.22,.22,'postBlue')
  group('GY8C · 透明篮板与缓冲条')
  # 正面距端线 1.20m。篮板 1.80 × 1.05m，板下沿 2.90 m。
  plane4([(-.9,12.807,h+2.9),(.9,12.807,h+2.9),(.9,12.807,h+3.95),(-.9,12.807,h+3.95)],'glassBoard')
  for k in [-1,1]:
   box(k*.884,12.85,h+2.9,.033,.08,1.05,'postSilver')
   box(k*.85,12.798,h+2.92,.05,.012,1,'whiteMark')
   box(k*.27,12.797,h+3.0,.05,.014,.45,'whiteMark')
   box(k*.88,12.82,h+2.87,.08,.12,.39,'postBlue')
  for y in [2.92,3.875]:box(0,12.797,h+y,1.75,.012,.05,'whiteMark')
  for y in [3.,3.4]:box(0,12.796,h+y,.59,.015,.05,'whiteMark')
  box(0,12.85,h+3.92,1.82,.08,.038,'postSilver')
  box(0,12.827,h+2.848,1.84,.143,.095,'postBlue')
  box(0,12.761,h+2.948,.179,.085,.148,'hoopOrange')
  box(0,12.684,h+3.013,.148,.185,.029,'hoopOrange')
  group('GY8C · 3.05m 篮圈与十二扣网')
  # 钢圈上沿距完成地面 3.05 m，内径 45 cm。
  def ringmesh(r,y,thick,m,n=48,k=8):
   pts=[];fs=[]
   for i in range(n):
    a=2*pi*i/n
    for j in range(k):
     b=2*pi*j/k;rr=r+thick*cos(b)
     pts.append(vertex(rr*cos(a),12.425+rr*sin(a),h+y+thick*sin(b)))
     f=i*k+j;g=((i+1)%n)*k+j
     fs.append((f,i*k+(j+1)%k,(i+1)%n*k+(j+1)%k,g))
   batch(m,pts,fs)
  ringmesh(.235,3.04,.01,'hoopOrange')
  def knot(i,row):
   a=(i+row*.5)*2*pi/12;r=[.229,.218,.179,.143,.135,.141][row]
   return r*cos(a),12.425+r*sin(a),h+3.031-[0,.06,.145,.245,.341,.411][row]
  for i in range(12):
   for row in range(5):
    for j in [i,i-1]:beam(knot(i,row),knot(j,row+1),.0045,'netCotton',4)
  ringmesh(.141,2.62,.004,'netCotton',24,4)
  loc(*old)
 goal(-1);goal(1)

 group('GY8V · 低位软包、窗墙与比赛场入口')
 def shellEdge(p,q,door=False,window=False):
  a,b=p;c,d=q;L=hypot(c-a,d-b)
  if L<.1:return
  dx=(c-a)/L;dz=(d-b)/L
  def piece(u,v,h,w,t,m,depth=.10):
   # Counter-clockwise boundary in plan; the interior is to the left.
   box(a+u*dx-v*dz,b+u*dz+v*dx,h,w,depth,t,m,-atan2(dz,dx))
  if not door:
   piece(L/2,-.045,.006,L,.339,'chalk',.115)
   n=math.ceil(L/1.05)
   for k in range(n):
    along=(k+.5)*L/n
    piece(along,.004,.053,L/n-.007,2.265,'padIce',.128)
    if k%4==2:piece(along,.081,.236,.121,.055,'concrete',.027)
   for h in [.056,2.307]:piece(L/2,.059,h,L,.063,'padInk',.059)
   piece(L/2,-.055,.324,L,2.071,'courtWall')
   cap=2.367
  else:
   cap=2.697
   piece(L/2,-.089,cap-.132,L,.151,'frame',.21)
   piece(L/2,.027,cap-.088,L,.087,'aluminium',.042)
   for x in [.047,L-.047]:
    piece(x,-.037,.041,.094,cap-.037,'g8Jamb',.183)
    piece(x,.068,.048,.045,cap-.096,'aluminium',.046)
   piece(L/2,.042,cap+.057,.628,.197,'teal',.12)
   for t in [-1,1]:piece(L/2+t*.131,.111,cap+.103,.138,.085,'light',.025)
  if window:
   n=max(1,math.ceil(L/1.2))
   levels=[cap,4.694,6.359,7.951]
   for k in range(n):
    u=(k+.5)*L/n
    for i in range(3):
     m='gymTransom' if i==2 else ('gymSkyglass' if (i+2*k)%5==2 else 'gymDaylight')
     piece(u,-.055,levels[i],L/n,levels[i+1]-levels[i],m,.048)
     if k%4==2:
      piece(u,.029,levels[i],.044,levels[i+1]-levels[i],'frame',.043)
      piece(u,.026,levels[i+1]-.091,L/n,.059,'frame',.039)
   for i in range(n+1):piece(i*L/n,.026,cap,.119 if i%6==2 else .062,7.97-cap,'frame',.139)
   for h in levels:piece(L/2,.022,h,L,.062,'frame',.146)
   for i in range(5):piece(L/2,.068,6.562+i*.239,L,.038,'frame',.124)
   piece(L/2,-.013,7.946,L,.618,'slate',.153)
  else:
   piece(L/2,-.04,cap,L,8.524-cap,'courtWall',.121)
   piece(L/2,.031,7.662,L,.329,'rafter',.124)
   if L>=2.2:
    n=max(1,int(L/4.2))
    for i in range(n+1):
     u=i*L/n
     piece(u,.058,2.387,.213,5.32,'chalk',.167)
     if not door:
      piece(u,.099,.057,.235,2.27,'padIce',.213)
      piece(u,.145,.059,.243,.057,'padInk',.136)
   if L>=4.1:
    for i in range(max(1,int(L/4.3))):
     u=(i+.5)*L/max(1,int(L/4.3))
     for h in ([3.451,6.379] if i%2==0 else [4.91]):
      if abs(a-10.65)<.001 and abs(b+u+.91)<2.76:continue
      def point(v):return (a+u*dx-v*dz,b+u*dz+v*dx,h)
      beam(point(.023),point(.097),.221,'steel',16)
      beam(point(.097),point(.109),.18,'vent',16)
      for j in [-1,0,1]:piece(u,.123,h+j*.078-.008,.276,.015,'steel',.02)
 # The chamfer follows the bearing of the main door. The second entrance, off
 # the field, has a direct sight line to the far window behind the opposite hoop.
 A,B,C,E,F0=outline
 shellEdge(A,B,window=True)
 p=(10.65,7.213);q=(10.65,10.229)
 shellEdge(B,p);shellEdge(p,q,True);shellEdge(q,C)
 ca,sa=cos(.63),sin(.63)
 def cutAt(t):return (11.96*ca+t*sa,J+11.96*sa-t*ca)
 p=cutAt(1.36);q=cutAt(-1.36)
 shellEdge(C,p);shellEdge(p,q,True,True);shellEdge(q,E,window=True)
 sx=(18.55-J)*cos(2.085)/sin(2.085)
 p=(sx+1.576,18.55);q=(sx-1.576,18.55)
 shellEdge(E,p,window=True);shellEdge(p,q,True,True);shellEdge(q,F0,window=True)
 shellEdge(F0,A)
 # A level threshold on the varnished floor with a 51 mm tapered transition.
 def sill(u,v,depth):
  x,z=u;a,b=v;L=hypot(a-x,b-z)
  dx=(b-z)*depth/L;dz=(x-a)*depth/L
  plane4([(x,z,.050),(a,b,.050),(a+dx,b+dz,.001),(x+dx,z+dz,.001)],'pale')
 sill((10.65,7.213),(10.65,10.229),.355)
 sill(cutAt(1.36),cutAt(-1.36),.355)
 sill(p,q,.355)
 # Check windows, lower kick guards and the support strip carrying the flag.
 for x in [-10.65,10.65]:
  s=1 if x>0 else -1
  for z in ([-14.9,5.25] if s>0 else [-14.9,4.48,14.2]):
   box(x-s*.111,z,2.41,.19,1.911,5.197,'frame')
   for i in range(3):
    for y in [2.491,4.187,5.88]:
     box(x-s*.226,z+(i-1)*.601,y,.042,.555,1.581,'glass' if i!=1 else 'glass2')
   for y in [3.38,5.13,6.817]:box(x-s*.255,z,y,.025,1.83,.051,'steel')
 box(10.507,-.91,3.291,.133,5.055,3.444,'chalk')
 box(10.481,-.84,.992,.161,1.105,1.184,'frame')
 for k in [-1,1]:box(10.387,-.84+k*.254,1.045,.034,.473,1.067,'glass3')
 box(10.404,-.84,.96,.203,1.193,.058,'concrete')
 box(10.451,6.017,2.397,.071,.049,4.965,'orchid')
 group('GY8C · 旗帜')
 flagZ=-.91;flagTop=6.65;U=.163
 box(10.434,flagZ,flagTop-20*U,.035,30*U,20*U,'insignia')
 for u,v,r in [(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]:
  z=flagZ+(u-15)*U;h=flagTop-v*U;rot=0 if r==3 else atan2(5-u,v-5)
  vs=[vertex(10.408,z,h)]
  for j in range(10):
   a=rot+j*pi/5;rr=r*U*(1 if j%2==0 else .381966)
   vs.append(vertex(10.408,z+rr*sin(a),h+rr*cos(a)))
  batch('starGold',vs,[(0,1+(j+1)%10,1+j) for j in range(10)])
 group('GY8R · 外露钢梁与屋面')
 prism(outline,8.52,.22,'rafter')
 for i in range(10):
  z=-17.91+3.98*i
  rx=min(10.65,(11.96-(z-J)*sin(.63))/cos(.63))
  box((rx-10.65)/2,z,7.83,rx+10.65,.156,.725,'slate')
  for h in [7.81,8.44]:box((rx-10.65)/2,z,h,rx+10.65,.36,.064,'rafter')
 for i in range(7):
  x=-10.22+3.407*i
  ze=min(18.46,zLimit(x)-.12)
  box(x,(ze-18.46)/2,7.92,.186,ze+18.46,.53,'rafter')
  box(x,(ze-18.46)/2,7.883,.25,ze+18.46,.049,'slate')
 for s in [-1,1]:
  for i in range(3):
   x=s*(9.58+.22*i)
   beam((x,-18.4,7.64),(x,min(18.4,zLimit(x)-.10),7.64),.058,'steel',8)
 group('GY8R · 吸声吊片与灯阵')
 for j in range(9):
  z=(j-4)*3.94
  for i in range(5):
   x=(i-2)*3.96
   if j==8 and i==4:x-=1.18
   box(x,z+.29,7.365,3.13,1.298,.098,'baffleEdge')
   box(x,z+.29,7.329,3.096,1.266,.052,'baffle')
   for k in [-1,1]:
    for a in [-1,1]:
     u=x+1.26*k;v=z+.29+a*.476
     beam((u,v,7.46),(u,v,8.52),.015,'cable',5)
    beam((x+1.26*k,z-.15,7.469),(x+1.26*k,z+.765,8.52),.018,'cable',5)
   # 黑色吊灯支架与白色发光面
   z0=z-1.094
   for k in [-1,1]:beam((x,z0,7.56),(x+k*.37,z0,8.5),.023,'cable',6)
   cyl(x,z0,7.531,.102,.175,'slate',12)
   cyl(x,z0,7.43,.196,.122,'cable',16)
   cyl(x,z0,7.4,.159,.039,'light',16)
  for i in range(6):
   x=(i-2.5)*3.872
   if j==8 and i==5:continue
   box(x,z,7.198,.109,3.864,.079,'slate')
   box(x,z,7.152,.071,3.79,.049,'light')
   for k in [-1,1]:beam((x,z+1.45*k,7.27),(x,z+1.45*k,8.51),.014,'cable',5)


g8court()
# Translate only the hall fit-out; the existing track, bridges and service
# stair geometry are already in campus coordinates. No object origin offsets.
for (_g8name,_g8m),(_g8vs,_g8fs) in data.items():
 if _g8name.startswith(('GY8C ','GY8V ','GY8R ')):
  _g8vs[:]=[(x,y,z+5.44) for x,y,z in _g8vs]
loc(*G)

loc(*G)
group('07d  篮球馆 · 场地通口与边缘交接')
loc(*F)
# Circular platforms just graze near the south door of the hall. The structural
# closure is below both finished surfaces. Caps follow the arc, no lip across a lane.
u,v=GYMCAP
def spGH(a,r=22.66):return u+r*cos(a),v+r*sin(a)
def spFH(a,r=26.05):return r*cos(a),-25.5+r*sin(a)
A=spGH(2.245);B=spGH(1.735)
C=spFH(5.35230617898);Q=spFH(4.91583054746)
# Underdeck width and curb returns are independent of the travel mesh.
P=[spGH(2.25,22.03),spGH(1.729,22.03),spFH(5.37,25.65),spFH(4.90,25.65)]
prism(P,4.917,.523,'gymSurf')
for a,b in [(B,C),(A,Q)]:
 if hypot(a[0]-b[0],a[1]-b[1])>.044:
  bar(a,b,5.369,.228,.856,'concrete');bar(a,b,6.225,.242,.064,'pale')
# Seated relief by the ball-stop fence, visible in the snow day shot 0612.
for a,b in [(1.397,1.535),(1.555,1.686)]:
 for r,h,w,m in [(22.393,.375,.383,'standStep'),(22.384,.054,.404,'standTimber')]:
  P0=[spGH(a+(b-a)*i/6,r) for i in range(7)]
  stroke(P0,D+(.375 if m=='standTimber' else 0),w,h,m)
loc(0,0)
# Bridgehead below the lifted surface, never on top of a blue ring lane.
loc(*G)
a0=.870;a1=1.235
sill=arc(0,J,22.435,a0,a1,16)+arc(0,J,23.032,a1,a0,16)
prism(sill,4.937,.506,'gymSurf')
loc(0,0)
prism([(-15.33,-35.428),(-16.25,-33.852),(-16.38,-33.582),(-17.458,-33.288),(-16.794,-34.153)],4.937,.506,'gymSurf')
# 由曲面挑台连到教学区 · V7
# Survey axis is X / Z in plan; the final component of vertex() is elevation.
# Colours are separate bindings so glass, stainless and folded panels can be
# tuned independently of the existing gym and running track palette.
palette.update(archClad='e2e3e0',archReveal='656b6d',archFrame='30383d',
 archBlue='2998ca',archGreen='22ab82',archAmber='efbc29',archGlass='405766',
 archPane='567080',archRail='b5bbbd',archPaving='9da3a5',archStone='cccac2',
 archSign='20789c',archBronze='b49a6b',archLED='362a30',archAqua='4ebcd8',
 archSoffit='bfc2bf')
loc(0,0)
def arch_lerp(a,b,t):return tuple(u+(v-u)*t for u,v in zip(a,b))
def arch_basis(a,b):
 x,z=a;u,v=b;L=hypot(u-x,v-z)
 return (u-x)/L,(v-z)/L,L
def arch_edge(a,b,at=0,r=0):
 dx,dz,L=arch_basis(a,b)
 return a[0]+at*dx+r*dz,a[1]+at*dz-r*dx
def arch_plane(a,b,h,t,m,offset=0):
 # One continuous outward-facing elevation skin; a and b run clockwise on the
 # site plan. Quads avoid the internal double-walls of 1000+ separate panes.
 if t<.0001:return
 dx,dz,L=arch_basis(a,b); xx=dz*offset;zz=-dx*offset
 A=vertex(a[0]+xx,a[1]+zz,h);B=vertex(b[0]+xx,b[1]+zz,h)
 batch(m,[A,(A[0],A[1],A[2]+t),(B[0],B[1],B[2]+t),B],[(0,1,2,3)])
def arch_sweep(A,B,lo,hi,m,caps=True):
 # Closed, stitched ribbon with independent soffit and top profiles. The four
 # points of each cross-section are shared, including through slope changes.
 v=[];f=[]
 for i,(a,b,l,r) in enumerate(zip(A,B,lo,hi)):
  v.extend((vertex(*a,l),vertex(*b,l),vertex(*b,r),vertex(*a,r)))
  if not i:continue
  p=(i-1)*4
  for j in range(4):
   k=(j+1)%4;f.append((p+j,p+4+j,p+4+k,p+k))
 if caps:
  n=len(v);f.extend([(0,1,2,3),(n-1,n-2,n-3,n-4)])
 # Orient each strip from the sign of its plan footprint. Required for
 # correct exterior normals on the two sides of courts and stepped ramps.
 if area([A[0],A[1],B[1],B[0]])<0:f=[tuple(reversed(z)) for z in f]
 batch(m,v,f)
def arch_header(a,b,y0,y1,top,w,kind='arch',radius=1.,m='archClad',steps=36):
 # Form the actual intrados from one continuous arch/round-corner profile,
 # not blocks of diminishing height. Foot and crown are absolute datums.
 dx,dz,L=arch_basis(a,b);A=[];B=[];Y=[]
 for j in range(steps+1):
  s=j/steps
  if kind=='arch':
   t=(1-cos(pi*s))/2;v=sin(pi*s)
  else:
   t=s
   if kind=='left':d=t*L
   elif kind=='right':d=(1-t)*L
   else:d=min(t,1-t)*L
   v=sqrt(max(0,1-max(0,1-d/radius)**2))
  A.append(arch_edge(a,b,t*L,-w/2));B.append(arch_edge(a,b,t*L,w/2));Y.append(y0+(y1-y0)*v)
 arch_sweep(A,B,Y,[top]*len(Y),m)
def arch_bal(a,b,base,h=.31,pitch=.149,mat='archRail',solid=False):
 # Slender powder-coated vertical pickets over the opaque guard, as in the
 # court close views. Distant rails use intersecting fins instead of cubes.
 dx,dz,L=arch_basis(a,b);n=max(1,math.ceil(L/pitch))
 if L<.05:return
 bar(a,b,base+h-.038,.058,.048,mat)
 if h>.4:bar(a,b,base+.067,.033,.036,mat)
 for j in range(n+1):
  x,z=arch_lerp(a,b,j/n)
  if solid:
   box(x,z,base,.022,.022,h-.031,mat);continue
  r=.012 if j%9 else .021
  arch_plane((x-r,z),(x+r,z),base,h-.03,mat)
  arch_plane((x,z-r),(x,z+r),base,h-.03,mat)
def arch_guard(a,b,y,wall='archClad',body=.82,head=.29):
 bar(a,b,y-.025,.186,body+.025,wall);bar(a,b,y+body,.228,.049,'snow')
 arch_bal(a,b,y+body+.046,head,.154)
def arch_lowglass(a,b,h,high,nx,ny=3,m='archGlass',direction=1,wr8Frame=None):
 # Steel mullions stand proud of the panes, no coplanar pane outlines.
 l=arch_basis(a,b)[2]
 if not wr8Frame or not wr8Pane(*wr8Frame,a,b,h,h+high,.096,l/nx,nx,m,True):
  bar(a,b,h,.096,high,m)
 for i in range(nx+1):
  x,z=arch_lerp(a,b,i/nx);box(x,z,h,.074,.121,high,'archFrame',-atan2(b[1]-a[1],b[0]-a[0]))
 for j in range(ny+1):
  H=h+(high-.061)*j/ny
  bar(a,b,H,.143,.061,'archFrame')
 for i in range(nx):
  if (i+nx)%5==0:
   arch_plane(arch_lerp(a,b,(i+.04)/nx),arch_lerp(a,b,(i+.96)/nx),h+high/ny+.064,high/ny-.10,'archPane',direction*.052)
def arch_portal(a,b,y,high=2.42):
 # Recessed paired doors at the ends of the elevated walks. Closed here;
 # they do not imply a connection to any of the independent indoor samples.
 dx,dz,L=arch_basis(a,b);n=2 if L<2.4 else 4
 bar(a,b,y-.035,.26,high+.041,'archFrame')
 for j in range(n):
  u=L/n
  def g(t,r=.15):return arch_edge(a,b,(j+t)*u,r)
  A,B=g(.037),g(.963)
  bar(A,B,y+.142,.052,high-.218,'archGlass' if j%3 else 'archPane')
  bar(g(.015,.18),g(.985,.18),y+1.965,.043,.063,'archFrame')
  bar(g(.02,.183),g(.98,.183),y+.874,.018,.043,'archRail')
  if j in [n//2-1,n//2]:
   x,z=g(.887 if j==n//2-1 else .113,.223)
   cyl(x,z,y+.695,.017,.656,'archRail',8)
   for hh in [.733,1.31]:beam((x,z,y+hh),(x-.057*dz,z+.057*dx,y+hh),.013,'archRail',6)
 bar(a,b,y-.012,.44,.035,'archStone')
 bar(a,b,y+high+.015,.57,.127,'archClad')
def arch_col(x,z,y,rr=.282):
 # Extend to the stone datum, through the top of the concrete soffit.
 cyl(x,z,.133,rr,y-.116,'concrete',18)
 cyl(x,z,.135,rr+.048,.20,'archReveal',18)
 cyl(x,z,.335,rr+.031,.044,'archRail',18)
 cyl(x,z,y-.18,rr+.056,.18,'archClad',18)
 cyl(x,z,y-.045,rr+.148,.073,'archSoffit',18)
def arch_lamp(x,z,h=.15,sgn=1):
 # Folded grey pole and recessed strip from on-site clips 0090 and 0624.
 cyl(x,z,h-.03,.108,.196,'archFrame',8)
 box(x,z,h,.087,.087,2.89,'steel')
 beam((x,z,h+2.87),(x+.264*sgn,z,h+3.152),.061,'steel',4)
 beam((x+.264*sgn,z,h+3.152),(x-.463*sgn,z,h+3.636),.073,'steel',4)
 beam((x+.18*sgn,z,h+3.106),(x-.446*sgn,z,h+3.528),.044,'lamp',4)

group('09  架空连廊 · 钢栏护墙和平台承托')
def arch_gym_rim(t,r=22.56):
 # Use the centre of the gym's south cap in its rotated plan frame.
 return G[0]+8.25*sin(G[2])+r*cos(t-G[2]),G[1]+8.25*cos(G[2])+r*sin(t-G[2])
def arch_join(a,b,w,station,kind):
 # Offset the rail lines first, then intersect each independently with the
 # 26.05 m fence. No perpendicular bar can protrude onto a curved lane.
 dx,dz,L=arch_basis(a,b);elev=5.485
 def point(v):
  x,z=arch_edge(a,b,0,v);A,B=x-F[0],z-F[1];c,s=cos(F[2]),sin(F[2])
  X,Z=A*c-B*s,A*s+B*c;u,v=dx*c-dz*s,dx*s+dz*c
  if kind=='line':d=(26.05-X)/u
  else:
   Z-=station;dot=X*u+Z*v
   d=-dot+sqrt(max(0,dot*dot-X*X-Z*Z+26.05**2))
  return x+d*dx,z+d*dz
 A=[];B=[]
 for sg in [-1,1]:
  r=sg*(w/2-.13)
  u=point(r);v=arch_edge(a,b,L,r)
  if kind=='fork':
   # The west wall must stop at the first intersection with the gym arc.
   # A square-cut endpoint would extend straight through the outer lane.
   v=arch_gym_rim(1.41770,22.66) if sg>0 else (-15.7556,-28.231)
  arch_guard(u,v,elev)
  A.append(arch_edge(point(sg*w/2),v,-.33));B.append(arch_edge(a,b,L+.145,sg*w/2))
  # Faint regular panel joints on the underside, not broad horizontal stripes.
  for i in range(1,math.floor(hypot(u[0]-v[0],u[1]-v[1])/1.52)):
   x,z=arch_lerp(u,v,i*1.52/hypot(u[0]-v[0],u[1]-v[1]))
   box(x+sg*dz*.094,z-sg*dx*.094,elev-.56,.012,.011,1.37,'concrete',-atan2(dz,dx))
 q=[A[0],B[0],B[1],A[1]]
 if kind=='fork':
  q=[A[0],(-15.429,-28.42)]+[arch_gym_rim(1.29+.144*i/10) for i in range(11)]+[A[1]]
 prism(q,elev-.674,.612,'archClad');prism(q,elev-.062,.062,'archStone')
 bar(arch_lerp(A[0],A[1],.5),b,elev-.83,.56,.226,'archSoffit')
 start=point(0)
 span=math.ceil(hypot(b[0]-start[0],b[1]-start[1])/7.35)
 for i in range(1,span):
  x,z=arch_lerp(start,b,i/span);arch_col(x,z,elev-.66)
  bar((x+dz*(w*.39),z-dx*(w*.39)),(x-dz*(w*.39),z+dx*(w*.39)),elev-.855,.57,.24,'archSoffit')
for z,w,x0,x1,st,k in [(-12,5.3,-18,10,-25.5,'cap'),(18.9,4.55,-4.5,12,0,'line'),(46,4.1,3.6,12,25.5,'cap')]:
 arch_join((x0,z),(x1,z),w,st,k)
 # No second door here. The full-height opening is built with the teaching wing.
# The fourth link fans out to a Y-junction on the gym landing.
ap=(-25.5,-20.3);aq=(-17.3,-30.75);dx,dz,L=arch_basis(ap,aq)
arch_join(ap,arch_lerp(ap,aq,(-28.22-ap[1])/(aq[1]-ap[1])),5.80,-25.5,'fork')
# Shallow round rotunda, three genuine openings. No intersecting spiral stairs
# under the walkable disc; the access stair comes in from the garden.
group('09a  环廊 · 蓝色弧墙与三向平台')
arcCentre=(-7,-31)
def arcp(a,r=5.265):return -7+r*cos(a),-31+r*sin(a)
prism(circle(*arcCentre,5.309,80),4.764,.605,'archClad')
prism(circle(*arcCentre,5.304,80),5.369,.088,'gymSurf')
cyl(*arcCentre,.141,3.828,4.635,'archGlass',64)
for j in range(30):
 a=2*pi*j/30;x,z=arcp(a,3.863)
 box(x,z,.145,.117,.073,4.632,'archFrame',-a)
for a0,a1 in [(.406,pi-.525),(pi+.525,1.5*pi-.48),(1.5*pi+.48,2*pi-.406)]:
 A=arc(*arcCentre,5.368,a0,a1,math.ceil((a1-a0)*17))
 B=arc(*arcCentre,5.142,a0,a1,len(A)-1)
 for lo,hi,mat in [(4.631,6.374,'archAqua'),(6.374,6.443,'archRail')]:
  arch_sweep(A,B,[lo]*len(A),[hi]*len(A),mat)
 for j in range(0,len(A)-1,4):
  aa=a0+(a1-a0)*j/(len(A)-1);x,z=arcp(aa,5.371)
  box(x,z,4.694,.008,.012,1.68,'archPane',-aa)
 A=arc(*arcCentre,5.138,a0,a1,len(A)-1)
 B=arc(*arcCentre,5.134,a0,a1,len(A)-1)
 arch_sweep(A,B,[5.466]*len(A),[6.37]*len(A),'teal')
for a in [.95,2.11,3.89,5.62]:arch_col(*arcp(a,4.187),4.79,.202)
# West connection terminates inside the gym opening; leave the south branch
# uncluttered. North connection closes against a framed glazed pair of doors.
arcLanding=[(-10.89,-28.1),(-10.89,-33.94),(-16.085,-33.94),(-15.209,-35.442)]+[arch_gym_rim(.87+.449*j/30) for j in range(31)]
prism(arcLanding,4.784,.6,'archClad')
prism(arcLanding,5.384,.066,'archStone')
arch_guard((-16.25,-33.811),arcp(pi+.525),5.45)
arch_guard((-15.317,-35.417),(-16.25,-33.811),5.443)
arch_guard((-15.7556,-28.231),arcp(pi-.525),5.45)
arch_col(-13.94,-31,4.812)
box(-7,-44.025,4.793,5.3,18.37,.595,'archClad');box(-7,-44.025,5.388,5.3,18.37,.065,'archStone')
for s in [-1,1]:
 arch_guard(arcp(1.5*pi+s*.48),(-7+2.52*s,-53.04),5.453)
for z in [-38.7,-45.8,-51.36]:
 arch_col(-7,z,4.814);box(-7,z,4.564,4.68,.63,.244,'archSoffit')
 # North entrance is open to the second-floor internal gallery.

# 教学楼：连续外廊、包角白色腰线及内退玻璃
def offset(P,d):
 Q=[]
 for i,(x,z) in enumerate(P):
  a,b=P[i-1];u,v=P[(i+1)%len(P)]
  l=hypot(x-a,z-b);r=hypot(u-x,v-z)
  e,f=(z-b)/l,(a-x)/l;g,k=(v-z)/r,(x-u)/r
  t=d/(1+e*g+f*k)
  Q.append((x+(e+g)*t,z+(f+k)*t))
 return Q

# -------- V8 / continuous academic circulation --------
# Storeys: 1F, pitch/gallery 2F, then a 4 m structural grid. The classroom
# insert owns both its doors and its outer wall, never a second skin.
palette.setdefault('classTransom','b3d3df')
palette.setdefault('granite','cdc9c4')
palette.setdefault('tile','d5d4ce')
palette.setdefault('oak','bf976b')
palette.setdefault('warmOak','c39261')
palette.setdefault('hallStone','d7d8d5')
palette.setdefault('hallBlue','769da8')
palette.setdefault('yellowDoor','e0a939')
palette.setdefault('day','abc6d4')
palette.setdefault('aluminium','bac1c2')
palette.setdefault('lamp','f2f4e9')
palette.update(sc8Jade='549a92',sc8Red='a84642',sc8Aqua='bed7d6',sc8Ink='294b59',sc8Gold='f4bc4c',sc8White='f0f1e9',sc8Letter='edf4ed')
palette.update(lo8Polish='939691',lo8Dado='cbbfae',lo8Blue='628ca9',lo8Steel='adb1ae',lo8Black='292c2d')
palette.setdefault('hallGreen','50bd89')
palette.setdefault('board','285441')
palette.setdefault('bookBurgundy','824139')
sc8Titles=[]
LO8CUT=(22.24,41.66,-56.32,-53.)
SC8CORES={'N':[(-4.,-61.25,0.),(55.23,-61.25,0.)],
          'C':[(13.36,-16.62,0.),(55.4,-16.72,0.)],
          'S':[(21.2,26.1,pi/2),(51.4,59.13,pi)]}
SC8LEVEL={'N':[.58,5.485,9.485,13.485,17.485],
          'C':[.25,5.485,9.485,13.485,17.485],
          'S':[.25,5.485,9.485,13.485,17.485,21.485]}
SC8COLOR={'N':'archGreen','C':'archBlue','S':'archAmber'}
SC8NAME={'N':'北楼','C':'中庭楼','S':'南楼'}
SC8SW=2.044
SC8DEPTH=7.18
SC8RUN=5.08
def sc8Note(text,x,z,h,a,size=.25,m='sc8Letter'):
 sc8Titles.append((text,(x,-z,h),a,size,m))
def sc8Xform(x,z,a,u,v):
 return (x+u*cos(a)+v*sin(a),z-u*sin(a)+v*cos(a))
def sc8Void(x,z,a):
 pts=[sc8Xform(x,z,a,u,v) for u in [-SC8SW,SC8SW] for v in [-SC8DEPTH,0.]]
 return tuple(round(t,5) for t in (min(p[0] for p in pts),max(p[0] for p in pts),min(p[1] for p in pts),max(p[1] for p in pts)))
def sc8Slab(P,y,holes,roof=False):
 # Horizontal scan-strip decomposition. Every open stairwell is removed before
 # meshing. No hidden collision plane or invisible teleporter at landings.
 edges=list(zip(P,P[1:]+P[:1]))
 levels=sorted(set([round(z,7) for x,z in P]+[round(v,7) for r in holes for v in r[2:]]))
 thick=.318 if not roof else .345
 def skin(Q,Y,M,up):
  if abs(area(Q))<.000001:return
  if (area(Q)>0)==up:Q=Q[::-1]
  V=[]
  for p in Q:
   if not V or hypot(p[0]-V[-1][0],p[1]-V[-1][1])>.000001:V.append(p)
  if len(V)>2 and hypot(V[0][0]-V[-1][0],V[0][1]-V[-1][1])<.000001:V.pop()
  if len(V)>=3:batch(M,[vertex(x,z,Y) for x,z in V],[tuple(range(len(V)))])
 for z0,z1 in zip(levels,levels[1:]):
  if z1-z0<.000001:continue
  mid=(z1+z0)*.5;hits=[]
  for (x,z),(u,v) in edges:
   if not min(z,v)<mid<max(z,v):continue
   hits.append(tuple(x+(u-x)*(k-z)/(v-z) for k in (mid,z0,z1)))
  hits.sort()
  if len(hits)%2:raise ValueError(('unpaired teaching floor',y,z0,z1,hits))
  for k in range(0,len(hits),2):
   lo,hi=hits[k:k+2];cuts=sorted((l,r) for l,r,s,t in holes if s<mid<t and lo[0]<l<r<hi[0])
   for left,right in cuts+[(None,None)]:
    end=hi if left is None else (left,left,left)
    q=[(lo[1],z0),(end[1],z0),(end[2],z1),(lo[2],z1)]
    skin(q,y,'stone' if roof else 'tile',True)
    skin(q,y-thick,'snow',False)
    if right is not None:lo=(right,right,right)
 for a,b in edges:
  if LO8CUT in holes and a[1]==b[1]==LO8CUT[3]:
   arch_plane(a,(LO8CUT[1],-53.),y-thick,thick,'archClad')
   arch_plane((LO8CUT[0],-53.),b,y-thick,thick,'archClad')
  else:arch_plane(a,b,y-thick,thick,'archClad')
 for l,r,s,t in holes:
  path=[(l,s),(l,t),(r,t),(r,s)]
  for a,b in zip(path,path[1:]+path[:1]):
   if (l,r,s,t)==LO8CUT and a[1]==b[1]==t:continue
   arch_plane(a,b,y-thick,thick,'archSoffit')

def sc8Rail(x,va,vb,y0,y1,posts,outer=False):
 # Smooth wall handrail or returned timber handrail above vertical balusters.
 off=.901 if not outer else .929
 beam((x,va,y0+off),(x,vb,y1+off),.037,'lo8Steel',10)
 if not outer:beam((x,va,y0+.134),(x,vb,y1+.134),.018,'lo8Steel',6)
 for j in range(posts+1):
  t=j/posts;v=va+(vb-va)*t;y=y0+(y1-y0)*t
  if outer:beam((x,v,y+off-.031),(x+(.115 if x>0 else -.115),v,y+off-.114),.015,'archRail',5)
  else:
   rr=.012 if j%6 else .022
   # Two perpendicular flat blades read as a slim steel section without the
   # triangle count of a solid tube at every 130 mm.
   arch_plane((x-rr,v),(x+rr,v),y-.078,off+.073,'lo8Steel')
   arch_plane((x,v-rr),(x,v+rr),y-.078,off+.073,'lo8Steel')

def sc8Stair(kind,i,core,levels):
 x,z,a=core;c=SC8COLOR[kind];w=SC8SW;r=SC8RUN;d=SC8DEPTH
 loc(x,z,a)
 group('SC8-'+kind+'-梯'+str(i+1)+' 双跑楼梯、平台、栏杆')
 for j,y in enumerate(levels):
  top=levels[j+1] if j+1<len(levels) else y+4.
  height=top-y
  for sg in [-1,1]:
   box(sg*(w+.079),-d*.5,y-.018,.158,d+.119,height+.01,'snow')
   box(sg*(w+.095),.025,y,.199,.246,height-.289,'snow')
   box(sg*(w+.095),.155,y+.133,.213,.022,1.054,'lo8Dado')
   box(sg*(w+.095),.155,y+1.187,.215,.029,.027,'lo8Steel')
   box(sg*(w+.095),.16,y,.216,.042,.13,'archReveal')
  box(0,-d-.082,y,w*2+.306,.164,height,'archClad')
  # The back wall is finished once, above its actual landing.
  # A full depth half-landing, not a solid column hiding the return flight.
  if j+1<len(levels):
   mid=(top+y)/2;stairs=16 if not j else 13;run=r/stairs;rise=(mid-y)/stairs
   box(0,-(d+r)/2,mid-.207,w*2,d-r,.184,'concrete')
   box(0,-(d+r)/2,mid-.023,w*2,d-r,.023,'hallStone')
   for side in [-1,1]:
    u=side*1.047;bottom=y if side<0 else mid
    for k in range(stairs):
     v0=-k*run if side<0 else -r+k*run
     v1=v0+run*side
     tread=bottom+(k+1)*rise
     box(u,(v0+v1)*.5,tread-rise-.084,1.966,run,rise+.059,'archSoffit')
     box(u,(v0+v1)*.5-side*.006,tread-.026,1.969,run+.012,.026,'hallStone')
     box(u,v0+side*.046,tread-.001,1.892,.032,.003,'archReveal')
    v0,v1=(0.,-r) if side<0 else (-r,0.)
    A=[(u-.973,v0),(u-.973,v1)];B=[(u+.973,v0),(u+.973,v1)]
    arch_sweep(A,B,[bottom-.207,bottom+height/2-.207],[bottom+.016,bottom+height/2+.016],'snow')
    # The profile is measured up from the sloping flight rather than the storey.
    xa=side*(w-.004);xb=side*(w-.021)
    def skirt8(za,zb,ya,yb):
     for dy,dz,mat,depth in [(-.028,.205,'archReveal',.005),(.177,1.082,'lo8Dado',0),(1.259,.031,'lo8Steel',.003)]:
      arch_sweep([(xa,za),(xa,zb)],[(xb-side*depth,za),(xb-side*depth,zb)],[ya+dy,yb+dy],[ya+dy+dz,yb+dy+dz],mat)
    skirt8(v0,v1,bottom,bottom+height/2)
    skirt8(-r,-d,mid-.094,mid-.094)
    # Rolled wall return brackets use the same axis as the cap below.
    sc8Rail(side*.092,v0,v1,bottom+.07,bottom+height/2+.07,37)
    sc8Rail(side*1.923,v0,v1,bottom+.07,bottom+height/2+.07,5,True)
   beam((-.092,-r,mid+.971),(.092,-r,mid+.971),.037,'lo8Steel',10)
   # Colored marker and a rear light box line up with the turn.
   box(0,-d+.025,mid,4.058,.054,1.183,'lo8Dado')
   box(0,-d+.031,mid+.006,4.062,.074,.096,'archReveal')
   box(0,-d+.029,mid+1.183,4.062,.067,.025,'lo8Steel')
   box(0,-d+.083,mid+1.38,1.617,.082,.412,'sc8Ink')
   X,Z=pt(0,-d+.138);sc8Note(str(j+1)+'F   /   '+str(j+2)+'F',X,Z,mid+1.586,a,.228)
   box(0,-d+.164,top-.326,2.17,.163,.077,'lamp')
  else:
   # At the last floor this half is a closed, naturally sized return alcove.
   box(-1.039,-.17,y,2.065,.326,3.687,'snow')
   box(-1.039,.003,y+.126,2.032,.042,1.058,'lo8Dado')
   box(-1.039,.036,y+1.585,1.428,.046,.505,'sc8Ink')
   X,Z=pt(-1.039,.073);sc8Note('顶层',X,Z,y+1.84,a,.276)
   # No transverse guard over the last returning flight: the upper floor
   # is open above it, and the preceding flight already has two handrails.
   # A horizontal rail at this height intersected the head on descent.
  if j>0:
   # The previous upper flight actually meets the front edge; a rail closes
   # only the tiny central well, not the returning aisle.
   beam((-.083,0,y+.969),(.083,0,y+.969),.036,'lo8Steel',10)
  box(0,.055,y+2.938,4.336,.234,max(.18,height-3.251),'snow')
  box(0,.196,y+2.565,2.155,.119,.438,'sc8Ink')
  for u in [-.787,.787]:box(u,.19,y+2.993,.028,.023,.111,'steel')
  X,Z=pt(0,.269);sc8Note(SC8NAME[kind]+'   '+str(j+1)+'F',X,Z,y+2.783,a,.245)
  for side in [-1,1]:
   box(side*1.04,.384,y+.001,1.988,.091,.003,'archReveal')
 loc(0,0)

def sc8Entry(A,B,y,h,label,side=0):
 dx,dz,L=arch_basis(A,B);ang=-atan2(dz,dx)
 def p(t,off):return arch_edge(A,B,t,off)
 def f(t,off,z,w,d,hei,m):box(*p(t,off),y+z,w,d,hei,m,ang)
 wide=L>5.6
 clear=2.689 if wide else min(2.815,h-.63)
 for sg in [-1,1]:
  t=.112 if sg<0 else L-.112
  f(t,-.19,.001,.224,.442,h-.002,'archClad')
  f(t-sg*.131,-.158,.002,.052,.238,clear-.002,'archFrame')
  if not wide and L>=3.32:
   f(t-sg*.303,-.174,.049,.29,.048,clear-.081,'classTransom')
   f(t-sg*.456,-.166,.012,.045,.087,clear-.013,'archFrame')
   f(t-sg*.285,-.166,.823,.317,.093,.029,'archRail')
  elif wide:
   # Twin leaves parked back into a deep masonry reveal.
   f(t-sg*.196,-.681,.028,.046,1.192,clear-.071,'classTransom')
   f(t-sg*.196,-1.254,.039,.067,.046,clear-.065,'archFrame')
   f(t-sg*.196,-.695,.873,.077,1.152,.037,'aluminium')
 f(L/2,-.16,clear,L,.265,.12,'archFrame')
 if h>clear+.14:
  f(L/2,-.234,clear+.117,L,.205,h-clear-.114,'archClad')
 if label:
  label,inside=label if isinstance(label,tuple) else (label,label)
  width=min(L-.3,max(1.55,max(len(label),len(inside))*.279+.65))
  f(L/2,.012,clear+.113,width,.134,.427,'sc8Ink')
  X,Z=p(L/2,.093);sc8Note(label,X,Z,y+clear+.328,atan2(dz,-dx),.255)
  f(L/2,-.421,clear+.121,width,.113,.397,'sc8Jade')
  X,Z=p(L/2,-.491);sc8Note(inside,X,Z,y+clear+.314,atan2(-dz,dx),.232)
 # Zero raised threshold. The bridge slabs end just inside their doorways.
 f(L/2,-.114,.001,L-.17,.429,.009,'granite')
def sc8Panel(A,B,y,h,j,k,edge,indoor=False):
 dx,dz,L=arch_basis(A,B);ang=-atan2(dz,dx)
 def p(t,d=0):return arch_edge(A,B,t,d)
 def f(t,d,H,W,D,Ht,m):
  if W>.0001 and Ht>.0001:box(*p(t,d),y+H,W,D,Ht,m,ang)
 if L<.98:
  f(L/2,-.099,0,L+.006,.216,h,'archClad')
  if L>.21:f(L/2,.022,.683,L,.061,.052,'snow')
  return
 corridor=(k,edge) in [('N',3),('C',22),('C',13),('C',4),('C',3),('S',1),('S',0),('S',10)]
 front=k=='N' and edge==3
 low=(.863 if j else .247) if corridor else (.923 if j else .321)
 high=h-.322
 inset=.695 if front else (.358 if corridor else .469)
 if L<2.8:inset=.218
 # Continuous white spandrel; the slab is full depth but the outside face
 # is recessed only at the panes. At ground no artificial step above paving.
 f(L/2,-inset*.53,0,L+.002,inset+(.107 if front else .093),low,'archClad')
 f(L/2,-inset*.54,low-.002,L+.029,inset+.145,.061,'snow')
 f(L/2,-inset*.493,high,L+.001,inset+.10,h-high+.001,'archClad')
 f(L/2,-inset*.53,high-.047,L+.017,inset+.112,.05,'archSoffit')
 if j and corridor and L>3.1:arch_bal(p(.08,-.071),p(L-.08,-.071),y+low+.064,.279,.184)
 for t in [.144,L-.144]:f(t,-inset*.577,.002,.291,inset+.178,h-.004,'archClad')
 inner=L-.54
 if inner<.304:return
 n=max(1,round(inner/1.659));pitch=inner/n
 # End windows look out over the real garden and bridges. Retain dark
 # reflective glazing only on bays behind enclosed service rooms.
 end_window=(k=='C' and edge in (1,23)) or (k=='N' and (edge in (2,5) or (not j and edge==0))) or (k=='S' and edge==len(south)-1)
 glass='classTransom' if corridor or indoor or end_window else 'archGlass'
 # No opaque core behind the windows. The glazed galleries look out over
 # actual campus; backing is only provided by the service-room partitions.
 if not wr8Pane(k,j,edge,p(.27,-inset),p(L-.27,-inset),y+low+.041,y+high-.027,.046,pitch,n,glass):
  f(L/2,-inset,low+.041,inner,.046,high-low-.068,glass)
 f(L/2,-inset-.004,high-.559,inner,.105,.058,'archFrame')
 f(L/2,-inset,low+.034,inner,.114,.069,'archFrame')
 f(L/2,-inset,high-.091,inner,.132,.066,'archFrame')
 for n0 in range(n+1):
  t=.27+pitch*n0;isPier=n0%4==0 and n0 not in (0,n)
  f(t,-inset+.032,low+.044,.154 if isPier else .072,.158,high-low-.071,'archFrame')
  if n0>=n:continue
  if (n0+j+edge)%3==0:f(t+pitch/2,-inset+.019,high-.517,.041,.081,.437,'archFrame')
  if not j and n0%3!=2:f(t+pitch/2,-inset+.027,1.211,pitch,.087,.048,'archFrame')
  if j and L>5. and ((front and (n0+j*3+edge)%8 in [1,2,3]) or (not front and (n0+2*j+edge)%6==2)):
   m=['archBlue','archGreen','archAmber','archBlue','archGreen'][(n0//(8 if front else 6)+j+edge)%5]
   w=.227 if front else .382
   f(t+w*.32,-inset*.45,low+.039,w,inset*.89,high-low-.065,m)
   if front:f(t+pitch*.5,-inset*.451,high-.125,pitch+.003,inset*.901,.087,m)
  elif isPier:f(t,-inset*.48,low+.049,.239,inset*.973,high-low-.087,'archSoffit')
  if j and isPier:f(t,.025,.065,.015,.012,low-.071,'archSoffit')
 if not j and L>5.4:
  n2=max(1,round(L/6.64))
  for t in [i*L/n2 for i in range(1,n2)]:f(t,-.175,.002,.372,.424,h-.004,'archSoffit')

def sc8Edge(k,j,idx,A,B,y,h):
 dx,dz,L=arch_basis(A,B);pieces=[]
 def add(a,b,kind='door',txt=''):
  if abs(dx)>.99999:t0,t1=(a-A[0])/dx,(b-A[0])/dx
  elif abs(dz)>.99999:t0,t1=(a-A[1])/dz,(b-A[1])/dz
  else:return
  lo,hi=sorted((t0,t1))
  if hi<.001 or lo>L-.001:return
  pieces.append((max(0.,lo),min(L,hi),kind,txt))
 def door(c,w,label=''):add(c-w*.5,c+w*.5,'door',label)
 if k=='N':
  if idx==0 and j in (1,2):add(-1.15,21.45,'window')
  if idx==3:
   if j<2:add(LO8CUT[0],LO8CUT[1],'foyer')
   if j==1:door(-7,3.665,('北教学楼','操场连廊'))
   if j:door(46.971,3.254,('北教学楼','观景廊'))
  if idx==5 and j in (3,4):add(-66.5,-62.,'door',('北教学楼','体育馆连廊'))
 elif k=='C':
  if idx==0:
   if not j:add(17.55,40.61,'arches');door(45.04,3.826,('中庭楼','花园'))
   if j in (1,2):add(16.35,38.95,'window')
  elif idx==23 and j==1:door(-12.,3.735,('教学区','二层操场'))
  elif idx==22 and j<2:
   door(15.,3.344,('中庭楼','中庭' if not j else '中庭回廊'));door(40.8,3.23,('中庭楼','中庭' if not j else '中庭回廊'))
  elif idx==13 and j<2:door(4.,3.664,('图书馆','中庭大阶梯') if j==0 else ('东廊','中庭回廊'))
  elif idx==4 and j<2:door(39.8,3.596,('中庭楼','中庭' if not j else '中庭回廊'))
  elif idx==3:
   # Party wall where the south wing meets the return: neither of the two
   # wall systems may put a second, uncut facade in the doorway.
   add(14.8,29.5,'party')
  elif idx==2 and j==0:door(48.2,3.84,('中庭楼','校门'))
 elif k=='S':
  if idx==0 and j<2:door(25.,3.4,('南教学楼','中庭' if not j else '中庭回廊'))
  if idx==1:
   if j<5:add(14.8,29.5,'skip')
   if j==0:door(41.,5.122,('南教学楼','校门'))
  if idx==len(south)-1:
   if j==1:
    door(18.9,3.681,('南教学楼','二层操场'));door(46,3.56,('南教学楼','二层操场'))
   if j==0:door(46.,3.453,('南教学楼','西庭'))
 T=0.
 for lo,hi,action,label in sorted(pieces)+[(L,L,'end','')]:
  if lo-T>.0001:
   sc8Panel(arch_edge(A,B,T),arch_edge(A,B,lo),y,h,j,k,idx,k=='C' and idx==1 and not j)
  if hi-lo<.001:continue
  a,b=arch_edge(A,B,lo),arch_edge(A,B,hi)
  if action=='door':sc8Entry(a,b,y,h,label)
  if action=='window':
   # The module provides the 8.5 m classroom's window wall. Keep only the
   # horizontal concrete drip and two deep returns at the exposed jambs.
   bar(arch_edge(A,B,lo,-.339),arch_edge(A,B,hi,-.339),y+.001,.736,.154,'archClad')
   bar(arch_edge(A,B,lo,-.349),arch_edge(A,B,hi,-.349),y+h-.252,.788,.252,'archClad')
   for t in [lo+.055,hi-.055]:
    p=arch_edge(A,B,t,-.41);box(*p,y,.112,.824,h,'archClad')
  if action=='arches':
   for q in range(3):
    x0=lo+7.95*q;x1=x0+7.16
    l,r=arch_edge(A,B,x0,-.126),arch_edge(A,B,x1,-.126)
    arch_header(l,r,y+.736,y+3.939,y+h,.39,'arch',steps=28)
    arch_lowglass(arch_edge(A,B,x0,-.674),arch_edge(A,B,x1,-.674),y+.016,h-.049,5,3,wr8Frame=(k,j,idx))
    if q!=2:bar(arch_edge(A,B,x1,-.312),arch_edge(A,B,x0+7.95,-.312),y,.719,h,'archClad')
    for t in [x0+.063,x1-.063]:
     p=arch_edge(A,B,t,-.365);box(*p,y,.134,.795,h,'archClad')
  if action=='party':
   # Two generous link openings preserve both the through-route and a
   # shortcut from the courtyard. A low skirting never crosses either.
   for l,r in [(14.8,16.56),(21.24,24.78),(27.51,29.5)]:
    box(28.,(l+r)*.5,y,.259,r-l,h,'snow')
    box(28.,(l+r)*.5,y+.002,.296,r-l,.147,'archReveal')
   for l,r in [(16.56,21.24),(24.78,27.51)]:
    box(28.,(l+r)*.5,y+2.923,.288,r-l,h-2.923,'archClad')
    for z0 in [l,r]:box(28.,z0,y,.34,.119,2.953,'archRail')
  T=hi

# WR8: one pair of usable washrooms per teaching storey. The source material
# establishes the finishes and both arrangements; the floor assignment is an
# estimate based on the available service bays, never a claim of survey data.
palette.update(wrTile='f4f3ef',wrFloor='cfceca',wrChina='faf9f4',wrMetal='a1aaab',wrChrome='dce4e5',
 wrMirror='eef3f3',wrDrape='285996',wrCubicle='b5cdcf',wrEdge='627d82',wrSign='145860',
 wrLetter='fafaf6',wrOrange='ff9c52',wrCyan='8cdfff',wrInk='1a2a42',wrRed='c51e30',wrGold='fbd54f')
palette.setdefault('lo8Dado','cbbfae')
palette.setdefault('lo8Steel','adb1ae')
wr8Layout=[]
wr8Glyphs={}
wr8Font=campus_font('Dengb.ttf')
def wr8Text(msg,x,z,h,w,H,m='wrLetter'):
 # One flat outline per legend. Thin lettering is not a box or a collider.
 if msg not in wr8Glyphs:
  cv=bpy.data.curves.new('WR8 type','FONT')
  cv.body=msg;cv.font=wr8Font;cv.size=1.;cv.space_character=1.08
  cv.align_x='CENTER';cv.align_y='CENTER';cv.extrude=0;cv.resolution_u=1
  ob=bpy.data.objects.new('WR8 type',cv);S.collection.objects.link(ob)
  bpy.context.view_layer.update();ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
  me=ev.to_mesh();me.calc_loop_triangles()
  v=[(p.co.x,p.co.y) for p in me.vertices]
  lo=[min(q) for q in zip(*v)];hi=[max(q) for q in zip(*v)]
  v=[tuple((p[i]-lo[i])/(hi[i]-lo[i])-.5 for i in [0,1]) for p in v]
  F=[]
  for t in me.loop_triangles:
   i,j,k=t.vertices;a,b=v[i];c,d=v[j];e,f=v[k]
   area2=(c-a)*(f-b)-(e-a)*(d-b)
   if abs(area2)>2e-8:F.append((i,j,k) if area2>0 else (i,k,j))
  wr8Glyphs[msg]=(v,F)
  ev.to_mesh_clear();bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(cv)
 v,F=wr8Glyphs[msg]
 batch(m,[vertex(x+a*w,z,h+b*H) for a,b in v],F)
def wr8Face(points,z,m):
 # Flat graphic in a local +Z-facing elevation, not an alpha billboard.
 if area(points)<0:points=points[::-1]
 batch(m,[vertex(x,z,h) for x,h in points],[tuple(range(len(points)))])
def wr8Rect(x,z,h,w,height,m):
 wr8Face([(x-w/2,h-height/2),(x+w/2,h-height/2),(x+w/2,h+height/2),(x-w/2,h+height/2)],z,m)
def wr8Icon(female,x,z,y,size,m):
 def shape(P):wr8Face([(x+a*size,y+b*size) for a,b in P],z,m)
 shape(circle(0,.404,.096,12))
 if female:
  shape([(-.089,.279),(.089,.279),(.135,.249),(.251,-.041),(.201,-.068),(.094,.145),(.184,-.213),(.087,-.213),(.087,-.5),(.019,-.5),(.007,-.213),(-.007,-.213),(-.019,-.5),(-.087,-.5),(-.087,-.213),(-.184,-.213),(-.094,.145),(-.201,-.068),(-.251,-.041),(-.135,.249)])
 else:
  shape([(-.139,.275),(.139,.275),(.192,.225),(.192,-.093),(.135,-.093),(.122,.172),(.11,-.5),(.025,-.5),(.014,-.087),(-.014,-.087),(-.025,-.5),(-.11,-.5),(-.122,.172),(-.135,-.093),(-.192,-.093),(-.192,.225)])
def wr8Plate(female,u,v,H):
 mat='wrOrange' if female else 'wrCyan'
 box(u,v,H-.175,1.105,.043,.35,'wrSign')
 wr8Icon(female,u-.398,v+.024,H,.245,mat)
 wr8Rect(u-.252,v+.025,H,.009,.201,'wrLetter')
 wr8Text('女卫生间' if female else '男卫生间',u+.112,v+.025,H,.606,.142)
def wr8Water(y):
 # Blue and yellow conservation sticker, including the small tap pictogram.
 v=.170;H=y+.955
 box(0,v,H-.068,.344,.008,.136,'wrChina')
 wr8Rect(0,v+.005,H+.046,.343,.039,'wrSign')
 wr8Face([(.064,H+.027),(.171,H+.027),(.171,H+.067),(.138,H+.067)],v+.006,'wrGold')
 wr8Rect(-.133,v+.006,H+.051,.055,.012,'wrGold')
 wr8Text('请节约用水',.045,v+.006,H+.001,.214,.04,'wrInk')
 wr8Text('Please Save Water',.046,v+.006,H-.04,.185,.015,'wrInk')
 wr8Face([(-.157,H-.019),(-.13,H-.019),(-.123,H-.028),(-.108,H-.028),(-.1,H-.019),(-.086,H-.019),(-.086,H-.034),(-.075,H-.034),(-.075,H-.013),(-.083,H-.004),(-.109,H-.004),(-.109,H+.007),(-.096,H+.007),(-.096,H+.014),(-.135,H+.014),(-.135,H+.007),(-.121,H+.007),(-.121,H-.004),(-.157,H-.004)],v+.006,'wrRed')
 wr8Face([(-.08,H-.038),(-.087,H-.049),(-.084,H-.054),(-.076,H-.054),(-.073,H-.049)],v+.006,'wrRed')
def wr8Sink(y,layer,side):
 # Local +Z is the viewable side; local x follows the length of the basin.
 # The mirror has exactly one planar polygon and is not tagged as a window.
 L=2.786;M=2.726
 box(0,.021,y+1.004,L,.042,1.498,'wrMetal')
 owner=section;group('WR8-'+layer+('-F' if side<0 else '-M')+'-Mirror')
 wr8Rect(0,.047,y+1.755,M,1.43,'wrMirror')
 group(owner)
 for x in [-1,1]:box(x*(M/2+.011),.048,y+1.027,.019,.022,1.458,'wrChrome')
 for Y in [1.024,2.471]:box(0,.048,y+Y,L,.028,.016,'wrChrome')
 # A hollow recessed trough with metal liner, pale composite edges and kick.
 box(0,.29,y+.077,L-.194,.398,.56,'wrTile')
 box(0,.052,y+.664,L,.095,.365,'wrMetal')
 box(0,.132,y+.766,L,.069,.263,'wrMetal')
 box(0,.355,y+.604,L,.52,.038,'wrMetal')
 box(0,.568,y+.638,L,.033,.177,'wrMetal')
 box(0,.606,y+.557,L,.07,.269,'wrChina')
 box(0,.179,y+.786,L,.047,.044,'wrChrome')
 for x in [-1,1]:
  box(x*(L/2-.03),.382,y+.621,.061,.50,.204,'wrChina')
  box(x*(L/2-.07),.366,y+.642,.017,.392,.163,'wrMetal')
 box(0,.524,y+.661,L-.124,.024,.046,'wrChrome')
 for u in [-.91,0,.91]:
  # Silver pillar tap: flared foot, barrel, flat lever, angled nose, aerator.
  cyl(u,.194,y+.801,.037,.034,'wrChrome',8)
  cyl(u,.194,y+.834,.026,.098,'wrChrome',8)
  beam((u,.194,y+.915),(u,.343,y+.888),.023,'wrChrome',6)
  cyl(u,.343,y+.865,.020,.024,'wrMetal',6)
  box(u,.229,y+.934,.036,.112,.011,'wrChrome')
  cyl(u,.345,y+.642,.033,.003,'wrEdge',8)
  cyl(u,.345,y+.645,.018,.003,'wrMetal',8)
 # The small conservation notice is on the splashback between two taps.
 ox,oz,a=T;px,pz=pt(-.456,0)
 loc(px,pz,a);wr8Water(y);loc(ox,oz,a)
def wr8Drape(y,width,female):
 # Installed across one side of a *real* screened turn. The adjacent clear
 # opening continues past the fabric; no pass-through triangle or trigger.
 w=width;n=2*max(6,round(w/.147));V=[]
 for i in range(n+1):
  x=w*(i/n-.5);z=.018+.038*(i%2)
  V.extend([vertex(x,z,y+.177+.014*sin(i*.71)),vertex(x*.986,z*.54,y+2.232)])
 batch('wrDrape',V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)])
 box(0,.006,y+2.225,w+.055,.104,.063,'wrMetal')
 box(0,-.017,y+2.285,w+.055,.145,.028,'wrChrome')
 # Screen print held slightly proud of the folds; two-tone icon on each door.
 wr8Icon(female,0,.061,y+1.495,min(.87,.49*w),'wrOrange' if female else 'wrCyan')
def wr8Cubicles(y,side,W,end,aisle):
 # Back-to-front local frame: +z faces the washroom aisle, -z the cubicles.
 # Sightlines turn at the curtain. Two doors are folded back, one is closed.
 # The turning bay in front of the first cubicle stays unobstructed.
 start=4.176;pitch=(end-start)/3;length=1.723
 centre=(start+end)/2
 box(0,.017,y+2.021,end-start+.04,.07,.066,'wrMetal')
 for i in range(4):
  u=(i-1.5)*pitch
  box(u,-length/2,y+.143,.045,length,1.883,'wrCubicle')
  box(u,.018,y+.115,.065,.061,1.911,'wrEdge')
  cyl(u,-.123,y+.01,.022,.135,'wrMetal',6)
  for q in [-1.,1.]:
   if i==0 and q<0 or i==3 and q>0:continue
   w=.5*(pitch-.925)
   box(u+q*w/2,.012,y+.155,w,.038,1.856,'wrCubicle')
 for i in range(3):
  u=(i-1)*pitch
  if i==1:
   box(u,.015,y+.193,.907,.035,1.762,'wrCubicle')
   box(u+.355,.041,y+.987,.08,.025,.103,'wrMetal')
   wr8Rect(u+.355,.056,y+1.044,.054,.022,'wrRed')
  else:
   box(u-.456,-.465,y+.193,.036,.918,1.762,'wrCubicle')
   box(u-.431,-.782,y+1.,.045,.147,.033,'wrMetal')
  # Flush-to-floor ceramic pan and two non-slip foot pads. A low crown
  # leaves space in front for an actual player; no body enters a solid box.
  prism(roundrect(u,-1.03,.563,.729,.098,2),y+.01,.026,'wrChina')
  prism(roundrect(u,-1.044,.231,.585,.087,2),y+.036,.004,'wrMetal')
  prism(roundrect(u,-1.053,.192,.536,.086,2),y+.040,.003,'wrTile')
  cyl(u,-1.213,y+.043,.072,.004,'wrEdge',8)
  for t in [-1,1]:
   box(u+t*.195,-1.041,y+.036,.112,.464,.012,'wrTile')
   for k in [-1,0,1]:box(u+t*.195,-1.041+.109*k,y+.048,.103,.016,.005,'wrChina')
  box(u,-1.655,y+.782,.298,.075,.298,'wrChina')
  box(u,-1.609,y+.876,.116,.03,.077,'wrMetal')
  cyl(u,-1.618,y+.018,.02,.796,'wrChrome',6)
def wr8Urinals(y):
 # Wall-hung ceramics against the central partition, never in the doorway.
 for u in [-.704,.704]:
  box(u,.067,y+.415,.42,.13,.671,'wrChina')
  prism(roundrect(u,.193,.429,.38,.116,2),y+.419,.129,'wrChina')
  prism(roundrect(u,.226,.278,.218,.08,2),y+.549,.007,'wrTile')
  cyl(u,.249,y+.556,.035,.004,'wrMetal',6)
  box(u,.1,y+1.122,.128,.06,.143,'wrMetal')
  cyl(u,.092,y+1.057,.015,.113,'wrChrome',6)
 box(0,.271,y+.311,.042,.54,1.204,'wrCubicle')
 box(0,.532,y+.304,.051,.032,1.218,'wrEdge')
# The high window is cut out of the original exterior glazing, not placed
# against a wall. Keep the existing mullions and the arched C1 intrados.
palette.update(wrFrost='dbe9e7')
wr8Pending={}
def wr8Pane(k,j,edge,a,b,base,top,t,pitch,n,glass,arch=False):
 # a--b are the endpoints on the actual plane of the original glass.
 key=(k,j)
 if key not in wr8Pending or edge!=(len(south)-1 if k=='S' else 0):return False
 rec=wr8Pending[key]
 x,z,ang,W,y,h,D,indoor,entry=rec
 if arch and (k!='C' or j):return False
 L=hypot(b[0]-a[0],b[1]-a[1])
 # Tangent runs along the façade. The rear opening must fall in the aisle,
 # not over the stalls, not behind a pier or straddling an existing fin.
 def u(p):return (p[0]-x)*cos(ang)-(p[1]-z)*sin(ang)
 def d(p):return -(p[0]-x)*sin(ang)-(p[1]-z)*cos(ang)
 if abs(d(a)-8.7)>.43 or abs(d(b)-d(a))>.001:return False
 s=entry['sideSign'];u0=u(a);u1=u(b)
 if abs(u1-u0)<.9:return False
 r=1 if u1>u0 else -1
 q0,q1=sorted(((s*.222-u0)*r,(s*(W-1.899)-u0)*r))
 if arch:q1=min(q1,23.226-a[0])
 choices=[]
 for index in range(n):
  lo=max(q0,index*pitch+(.105 if arch else .341))
  hi=min(q1,(index+1)*pitch-(.105 if arch else .176))
  if not j and not arch:
   # Existing ground floor pilasters continue across the window band.
   span=L+.54;nx=max(1,round(span/6.64))
   for ii in range(1,nx):
    t0=ii*span/nx-.27
    if lo-.22<t0<hi+.22:
     if t0<(lo+hi)/2:lo=t0+.22
     else:hi=t0-.22
  if hi-lo>.64:
   choices.append((min(1.292,hi-lo),-abs(abs(u0+r*(lo+hi)/2)-1.69),(lo+hi)/2,index))
 if not choices:return False
 w,_,mid,index=max(choices);c=u0+r*mid
 lo=mid-w/2;hi=mid+w/2
 sill=y+1.858;head=y+2.686
 assert base<sill<head<top,(key,base,sill,head,top)
 def panel(i,n,bottom,upper):
  if n-i<.0005:return
  bar(arch_edge(a,b,i),arch_edge(a,b,n),bottom,t,upper-bottom,glass)
 panel(0,lo,base,top);panel(hi,L,base,top)
 panel(lo,hi,base,sill);panel(lo,hi,head,top)
 owner=section;loc(x,z,ang);group('WR8-'+k+str(j+1)+'-Window')
 rear=d(a);half=s*W/2
 # Fitted inner leaf: full ceramic wall either side and bonded courses under
 # and above the opening; no substrate crosses the glass or blocks the shaft.
 p0,p1=sorted((s*.048,s*(W-.086)))
 def wall(i,n,bottom,upper):
  if n>i:box((i+n)/2,-D,bottom,n-i,.121,upper-bottom,'wrTile')
 wall(p0,c-w/2,y,y+h);wall(c+w/2,p1,y,y+h)
 wall(c-w/2,c+w/2,y,sill);wall(c-w/2,c+w/2,head,y+h)
 depth=rear-D+.104;ctr=(D+rear)/2-.032
 for sg in [-1,1]:
  box(c+sg*(w/2-.029),-ctr,sill,.058,depth,head-sill,'wrMetal')
 box(c,-ctr,sill-.017,w+.093,depth+.085,.072,'wrChina')
 box(c,-ctr,head-.04,w,depth,.041,'wrMetal')
 box(c,-rear,sill+.046,w-.089,.047,head-sill-.079,'wrFrost')
 for H in [sill+.05,head-.06]:
  box(c,-rear,H-.029,w-.058,.096,.058,'wrEdge')
 for sg in [-1,1]:
  box(c+sg*(w/2-.055),-rear,sill+.059,.033,.089,head-sill-.112,'wrEdge')
 box(c,-rear,sill+.082,.029,.075,head-sill-.153,'wrMetal')
 # A sash catch against the inner frame, safely above eye level.
 box(c+.056,-rear+.062,sill+.112,.128,.039,.026,'wrChrome')
 def world(u,d,Y):
  ax,az=sc8Xform(x,z,ang,u,-d)
  return [round(v,5) for v in (ax,Y,az)]
 nrm=[round(-sin(ang),5),0,round(-cos(ang),5)]
 entry['window']=dict(exterior='west' if k=='S' else 'north',sex=entry['sex'],side=entry['side'],
  material='wrFrost',retainedFrame='C1 north arch' if arch else 'original facade',
  centre=world(c,rear,(sill+head)/2),outwardNormal=nrm,wallCentre=world(c,D,(sill+head)/2),
  width=round(w,5),sill=round(sill,5),head=round(head,5),bay=index,
  probes=[world(c+sg*w*.239,rear,(sill+head)/2) for sg in [-1,1]])
 indoor['window']=entry['window']
 del wr8Pending[key]
 loc(0,0);group(owner)
 return True

def wr8Room(x,z,angle,breadth,depth,y,h,j):
 # Accept only these five source call sites. Nearby classrooms, both stairs
 # and the complete 1F/2F north entrance remain under their original owners.
 k=None
 if abs(z+60.737)<.003 and (abs(x-47.794)<.002 or abs(x-48.14)<.002):k='N'
 elif abs(z+16.237)<.003 and ((not j and abs(x-22)<.002) or (j and abs(x-45.96)<.002)):k='C'
 elif abs(z-34.3)<.002 and abs(x-21.23)<.002:k='S'
 if not k:return False
 assert 'SC8-'+k+'-' in section and abs(y-SC8LEVEL[k][j])<.001
 owner=section;layer=k+str(j+1);label='WR8-'+layer
 group(label);opposed=j in {'N':(0,1),'C':(1,2),'S':(2,3)}[k]
 ob=1.156;half=.838
 W=breadth/2;raw=x
 if k=='N':
  left=43.287;right=min(52.985,x+W);x=(left+right)/2;W=(right-left)/2
  # Close just the seam against the existing service wall. The LO8 2F
  # ceiling, terrace, stair openings and through-route are untouched.
  if j and left>raw-breadth/2:
   l=raw-breadth/2
   loc(0,0)
   box((l+left)/2,z-.056,y,left-l,.125,h,'snow')
   box((l+left)/2,z+.014,y+.131,left-l,.021,1.053,'lo8Dado')
   box((l+left)/2,z+.032,y+1.179,left-l,.054,.027,'lo8Steel')
   box((l+left)/2,z+.023,y,left-l,.046,.135,'archReveal')
 D=8.364;end=D-.119;C=3.935-y if not j else 3.165
 assert W>4.65 and depth>D and h>C+.075
 def pose(u=0,d=0,alpha=0):
  xp,zp=sc8Xform(x,z,angle,u,-d);loc(xp,zp,angle+alpha)
 def vec(u,d,H=0):
  xp,zp=sc8Xform(x,z,angle,u,-d)
  return [round(v,5) for v in (xp,y+H,zp)]
 def axis(a):return [round(sin(a+angle),6),0,round(cos(a+angle),6)]
 def block(u,d,H,L,B,Ht,m):box(u,-d,y+H,L,B,Ht,m)
 def face(a,b):
  m=(a+b)/2;w=b-a
  if w<.005:return
  block(m,.06,0,w,.137,h,'wrTile')
  block(m,-.023,0,w,.046,.135,'archReveal')
  block(m,-.016,.131,w,.021,1.053,'lo8Dado')
  block(m,-.032,1.179,w,.054,.027,'lo8Steel')
 def frame(w,top=2.336):
  for sg in [-1,1]:box(sg*(w/2-.036),0,y,.072,.184,top,'wrMetal')
  box(0,0,y+top-.048,w,.184,.054,'wrMetal')
  box(0,.0,y+.009,w-.143,.199,.006,'wrEdge')
 def lamp(u,d,sz=.644):
  block(u,d,C-.056,sz+.07,sz+.07,.057,'wrMetal')
  block(u,d,C-.073,sz,sz,.019,'lamp')
 def sticker(female,U,V,H):
  box(U,V,H-.234,.306,.04,.468,'wrSign')
  wr8Icon(female,U,V+.023,H,.318,'wrOrange' if female else 'wrCyan')
 def duct(u,d):
  block(u,d,C-.027,.452,.439,.027,'wrMetal')
  for i in range(-3,4):block(u,d+.048*i,C-.035,.39,.024,.011,'wrEdge')
 def roomRecord(side):
  female=side<0
  return dict(id='F' if female else 'M',sex='female' if female else 'male',
              side='left' if female else 'right',sideSign=side,window=None)
 pose()
 # A flush tile finish within the host slab, not a raised portal threshold.
 block(0,D/2,.0015,W*2-.148,D,.007,'wrFloor')
 block(0,D/2,C,W*2-.154,D+.035,.068,'snow')
 for sg in [-1,1]:block(sg*(W-.06),D/2,0,.12,D+.04,h,'wrTile')
 wall=.521 if opposed else .0
 stair={'N':'east','C':'east' if j else 'west','S':'west'}[k]
 report=dict(id=layer,building=k,floor=j+1,layout='opposed' if opposed else 'parallel',
  nearbyStair=stair,windowSex='female' if opposed else 'male',window=None,
  frontCentre=vec(0,0),corridorNormal=axis(0),rooms=[])
 wr8Layout.append(report)
 uDoor=min(3.709,W*.59)
 if opposed:
  # A fan-out recess: the doors are opposite one another with a slight
  # offset and enough space to turn or to walk straight across the landing.
  face(-W,-ob);face(ob,W);block(0,.06,2.493,ob*2,.137,h-2.493,'wrTile')
  pose(0,.058);frame(ob*2,2.493)
  pose()
  block(0,3.516,0,2*ob+.133,.135,h,'wrTile')
  block(0,3.432,.131,2*ob,.023,1.053,'lo8Dado')
  block(0,3.415,1.179,2*ob,.035,.027,'lo8Steel')
  block(0,3.415,0,2*ob,.044,.131,'archReveal')
  lamp(0,1.775,.539)
  block(0,(D+3.516)/2,0,.13,D-3.516,h,'wrTile')
  for sg in [-1,1]:
   pose(sg*(ob+.347),-.054);sticker(sg<0,0,0,y+1.605)
  pose(0,-.061)
  box(0,0,y+2.59,1.684,.061,.381,'wrSign')
  wr8Icon(True,-.645,.034,y+2.78,.273,'wrOrange')
  wr8Icon(False,.645,.034,y+2.78,.273,'wrCyan')
  wr8Text('卫生间',0,.034,y+2.78,.602,.175)
 else:
  face(-W,-uDoor-half);face(-uDoor+half,uDoor-half);face(uDoor+half,W)
  block(0,D/2,0,.13,D,h,'wrTile')
 # A perpendicular WC blade can be read from *both* stair directions.
 # The sign is offset from the shared opening, not suspended in the doorway.
 blade=ob+.169 if opposed else 0.
 pose(blade,-.418,pi/2)
 box(0,0,y+2.303,.744,.058,.432,'wrSign')
 box(0,0,y+2.294,.741,.063,.025,'lo8Steel')
 for turn in [1,-1]:
  pose(blade,-.418,turn*pi/2)
  wr8Text('WC',0,.032,y+2.532,.438,.191)
 for side in [-1,1]:
  female=side<0;win=(female==opposed)
  entry=roomRecord(side);report['rooms'].append(entry)
  if win:wr8Pending[k,j]=(x,z,angle,W,y,h,D,report,entry)
  else:
   pose();block(side*W/2,D,0,W-.081,.121,h,'wrTile')
  doorDepth=1.527 if female else 1.888
  if opposed:
   pose()
   for l,r in [(0,doorDepth-half),(doorDepth+half,3.516)]:
    block(side*ob,(l+r)/2,0,.133,r-l,h,'wrTile')
    block(side*(ob-.074),(l+r)/2,.131,.023,r-l,1.053,'lo8Dado')
    block(side*(ob-.083),(l+r)/2,1.179,.032,r-l,.027,'lo8Steel')
    block(side*(ob-.078),(l+r)/2,0,.037,r-l,.131,'archReveal')
   block(side*ob,doorDepth,2.336,.133,half*2,h-2.336,'wrTile')
   pose(side*ob,doorDepth,-side*pi/2);frame(half*2)
   wr8Plate(female,0,.097,y+2.604)
   sticker(female,-side*(half+.281),.098,y+1.667)
   entry.update(door=vec(side*ob,doorDepth),doorNormal=axis(-side*pi/2),publicEntrance=vec(0,.058))
  else:
   pose();block(side*uDoor,.06,2.336,half*2,.137,h-2.336,'wrTile')
   pose(side*uDoor,.056);frame(half*2)
   wr8Plate(female,0,.101,y+2.608)
   sticker(female,side*(half+.276),.105,y+1.658)
   entry.update(door=vec(side*uDoor,.056),doorNormal=axis(0),publicEntrance=vec(side*uDoor,.056))
  # Orient mirrors into the actual basin alcoves. A viewer at the female
  # basin sees the cross-door on the left and the blue drape to the right.
  mirrorD=1.866;mirrorA=-side*pi/2;mirrorX=side*(W-.167)
  pose(side*(W-.12),mirrorD,mirrorA);wr8Sink(y,layer,side)
  entry.update(mirror=dict(centre=vec(mirrorX,mirrorD,1.755),normal=axis(mirrorA),width=2.726,height=1.43,
     batch=label+'-'+entry['id']+'-Mirror'),
     look=dict(feet=vec(side*(W-1.369),1.807,.0085),yaw=round(angle+mirrorA,7),tilt=.087),
     exitLook=dict(feet=vec(side*(W-1.496),2.41,.0085),yaw=round(angle+mirrorA+pi+.244*side,7),tilt=.027))
  pose()
  # Inner screen, folded blue privacy curtain, and an unblocked side return.
  path=1.964+.19*(W-4.7);cut=path+.713;inner=path-.714;curtain=(W-.139-cut)
  block(side*(inner+.04)/2,3.516,0,inner-.04,.131,h,'wrTile')
  block(side*(W+inner-.119)/2,3.516,2.313,W-.119-inner,.143,h-2.313,'wrTile')
  for u in [inner,W-.157]:block(side*u,3.516,0,.068,.163,2.314,'wrMetal')
  block(side*(inner+W-.122)/2,3.516,2.264,W-.122-inner,.144,.061,'wrMetal')
  pose(side*(cut+curtain/2),3.516);wr8Drape(y,curtain,female)
  # Rear cubicles face the aisle. Two open doors, including the first,
  # allow continuous walking without going through a door or a privacy panel.
  front=W-1.845;mid=(4.176+end)/2
  pose(side*front,mid,mirrorA);wr8Cubicles(y,side,W,end,path)
  if not female:
   pose(.065,6.044,pi/2);wr8Urinals(y)
  else:
   pose(-.065,6.044,-pi/2)
   # Slim wall rail and covered tissue dispenser opposite the cubicles.
   box(0,.063,y+.767,1.446,.055,.045,'wrMetal')
   for q in [-.633,.633]:box(q,.039,y+.742,.036,.078,.065,'wrMetal')
   box(.934,.096,y+1.105,.283,.192,.344,'wrChina')
   box(.934,.188,y+1.129,.219,.019,.036,'wrEdge')
  pose()
  # Panel lights, return grille and a continuous ceiling at the bake datum.
  washLight=(W+ob)/2 if opposed else (W-.12)*.596
  lamp(side*washLight,1.874,.685);lamp(side*(front-.716),5.367,.586)
  lamp(side*(front-.716),7.411,.558)
  duct(side*(W-.726),6.103)
  entry.update(lightTargets=[vec(side*u,d,C-.124) for u,d in [(washLight,1.874),(front-.716,5.367),(front-.716,7.411)]])
  # These are *walking* points in the single physical model, not teleports.
  # Test the opening in both directions and directly across the opposing pair.
  route=([vec(0,-2.296),vec(0,doorDepth),vec(side*1.844,doorDepth)] if opposed else
         [vec(side*uDoor,-2.296),vec(side*uDoor,1.716)])
  route.extend([vec(side*(W-1.367),mirrorD),vec(side*path,2.383),vec(side*path,4.91)])
  d1=mid-(end-4.176)/3
  route.extend([vec(side*path,d1+.049),vec(side*(front+.453),d1+.049)])
  entry.update(route=route,turn=vec(side*path,3.514),doorClearWidth=round(2*half-.144,3),
               curtains=vec(side*(cut+curtain/2),3.516,1.495),
               rearAisle=vec(side*path,7.635),stallFront=vec(side*front,d1+.049),stallCount=3)
 group(owner);loc(0,0)
 return True

def sc8Service(x,z,angle,breadth,depth,y,h,j,number=0):
 if wr8Room(x,z,angle,breadth,depth,y,h,j):return
 # Unassigned teaching/support rooms are bounded by real internal partitions.
 # Only their closed leaf is solid; no primitive fills the entire building.
 loc(x,z,angle)
 w=breadth*.5;c='lo8Dado'
 box(0,-.056,y,w*2,.127,h,'snow')
 box(0,.023,y,w*2,.046,.135,'archReveal')
 box(0,.014,y+.131,w*2,.021,1.053,c)
 box(0,.032,y+1.179,w*2,.054,.027,'lo8Steel')
 for side in [-1,1]:box(side*(w-.057),-depth/2,y,.115,depth,h,'snow')
 # Brushed-metal transom, fanlight, twin wood reveals and a glazed inset.
 u=-w+1.55
 box(u,.057,y,1.561,.102,2.674,'archFrame')
 box(u,.119,y+.031,1.397,.041,2.146,'oak')
 box(u,.154,y+.931,1.029,.032,1.072,'archFrame')
 box(u,.18,y+.987,.936,.032,.957,'glass2')
 box(u,.125,y+2.254,1.397,.056,.348,'glass3')
 box(u+.606,.196,y+.829,.039,.068,.282,'aluminium')
 box(u+.529,.226,y+.978,.179,.056,.044,'archRail')
 box(u+1.222,.09,y+1.643,.652,.078,.321,'sc8Ink')
 box(u+1.222,.135,y+1.649,.649,.023,.052,'sc8Gold')
 if breadth>6.:
  dx=1.109;span=min(breadth-4.71,4.9)
  box(dx,.043,y+1.397,span,.084,1.154,'archFrame')
  box(dx,.088,y+1.452,span-.127,.026,1.044,'glass2')
  for g in [-.251,0,.251]:box(dx+span*g,.113,y+1.438,.036,.051,1.083,'steel')
  box(dx,.103,y+2.261,span-.068,.046,.034,'steel')
 loc(0,0)

def sc8Line(a,b,y,h,w=3.07):
 dx,dz,L=arch_basis(a,b);cnt=max(1,round(L/4.53))
 for d in [-1,1]:
  A=arch_edge(a,b,.021,d*w*.5);B=arch_edge(a,b,L-.021,d*w*.5)
  bar(A,B,y+.0004,.061,.0035,'hallBlue')
  bar(A,B,y+h-.044,.053,.051,'archSoffit')
 for k in range(cnt):
  t=(k+.5)*L/cnt
  a1=arch_edge(a,b,t-.696);b1=arch_edge(a,b,t+.696)
  bar(a1,b1,y+h-.095,.269,.103,'archRail')
  bar(arch_edge(a,b,t-.629),arch_edge(a,b,t+.629),y+h-.111,.195,.019,'lamp')

def sc8Seat(x,z,y,a=0):
 loc(x,z,a)
 for t in [-.926,.926]:box(t,0,y,.123,.493,.419,'steel')
 for t in [-.17,0,.17]:box(0,t,y+.418,2.339,.147,.051,'warmOak')
 for t in [-.938,.938]:box(t,-.214,y+.418,.056,.081,.347,'steel')
 box(0,-.214,y+.641,2.344,.06,.143,'oak')
 loc(0,0)
def sc8Guide(x,z,y,h,a,w,face,back):
 # Each face uses its own right-handed frame. Lettering is never mirrored;
 # arrow directions are specified as seen by someone approaching that face.
 # The slot above the door and the entire 2.52 m walking envelope stay clear.
 owner=section;group('SC8-W 教学区 · 双面吊牌与悬杆')
 loc(x,z,a);H=y+2.766
 box(0,0,H-.237,w,.094,.474,'sc8Ink')
 box(0,0,H-.237,w,.099,.023,'sc8Jade')
 box(0,0,H+.236,w,.091,.023,'archRail')
 for s in [-1,1]:
  u=s*(w/2-.294)
  cyl(u,0,H+.251,.014,y+h-H-.232,'archFrame',8)
  cyl(u,0,y+h-.058,.048,.058,'archFrame',10)
 for side,parts in enumerate([face,back]):
  angle=a+side*pi;loc(x,z,angle)
  if len(parts)==2:box(0,.05,H-.144,.012,.012,.295,'sc8Jade')
  for j,(label,direction) in enumerate(parts):
   cell=w/len(parts);u=(j+.5)*cell-w/2
   right=direction in ('R','FR')
   cx=u+(.5*cell-.225)*(1 if right else -1);tx=u+(-.16 if right else .16)
   # The small arrow is actual geometry, not a potentially missing font glyph.
   if direction in ('FR','FL'):
    pts=[(-.086,-.101),(-.04,-.101),(-.04,.026),(.025,.026),(.025,-.014),(.112,.049),(.025,.119),(.025,.072),(-.086,.072)]
    if direction=='FL':pts=[(-u,v) for u,v in pts][::-1]
   else:
    pts=[(-.114,-.022),(.015,-.022),(.015,-.083),(.113,0),(.015,.083),(.015,.022),(-.114,.022)]
    r={'F':pi/2,'L':pi,'R':0}[direction]
    pts=[(p*cos(r)-q*sin(r),p*sin(r)+q*cos(r)) for p,q in pts]
   batch('sc8Gold',[vertex(cx+p,.057,H+q) for p,q in pts],[tuple(range(len(pts)))])
   X,Z=pt(tx,.061)
   em=sum(.36 if c==' ' else .59 if ord(c)<128 or c=='·' else 1 for c in label)
   sc8Note(label,X,Z,H,angle,min(.251,(cell-.547)/(em*1.15)))
 loc(0,0);group(owner)
def sc8Pot(x,z,y,seed):
 # A handful of glazed planters sit outside the walking band. Preserve the
 # established garden random stream; the interior has its own seed.
 owner=section;group('SC8-P 教学区 · 廊角盆栽')
 state=vr7.getstate();vr7.seed(seed)
 cyl(x,z,y,.234,.058,'archReveal',20)
 branch7((x,z,y+.056),(x,z,y+.498),.238,.307,'archClad',24)
 cyl(x,z,y+.478,.319,.042,'sc8Jade',24)
 cyl(x,z,y+.519,.291,.014,'mulch',24)
 shrub7(x,z,y+.53,.634,seed%3,19)
 for k in range(5):
  a=2.4*k+.2*seed
  spray7(x+.072*cos(a),z+.072*sin(a),y+.528,a,.687+.086*(k%3),.393,.108+.12*(k%4),leaf_ids[k%4])
 vr7.setstate(state);group(owner)
def sc8Wayfinding(k,j,y,h):
 def sign(x,z,a,w,front,reverse):sc8Guide(x,z,y,h,a,w,front,reverse)
 if k=='N':
  if j==0:
   for x in [26.42,35.64]:sc8Pot(x,-54.10,y,round(x*10))
  if j in (1,2):
   sign(-.46,-57.443,pi/2,3.38,
        [('操场连廊','FL'),('西梯','F')] if j==1 else [('西梯','F')],
        [('201  ·  202 教室' if j==1 else '301  ·  302 教室','F')])
   sc8Pot(-8.85,-55.61,y,810+j)
  if j in (3,4):
   sign(-7.42,-57.96,pi/2,2.89,[('体育馆连廊','FR')],[('观景廊  ·  东梯','F')])
   sign(-19.36,-64.24,pi/2,3.24,[('体育馆楼梯','FL')],[('北教学楼   '+str(j+1)+'F','F')])
 elif k=='C':
  if j==0:
   sign(14.96,-10.28,pi,3.94,[('图书馆','L'),('下沉中庭','FL')],[('西梯','F'),('东廊','R')])
   sign(50.76,-8.65,pi,3.04,[('图书馆  ·  南楼','F')],[('花园','FL'),('东梯','FR')])
   sc8Pot(49.72,-7.85,y,827)
  if j==1:
   # Viewed while leaving either door of 203: west is on the right. The
   # second sign, head-on down the corridor, separates stairs from bridge.
   sign(21.72,-9.43,pi,4.68,[('二层操场','R'),('西梯 · 下沉中庭','R')],[('203  ·  204 教室','F')])
   sign(16.62,-12,pi/2,3.82,[('二层操场','F'),('西梯下楼','R')],[('203  ·  204 教室','F')])
  if j in (1,2):
   sign(44.84,-12,-pi/2,3.26,[('东梯','F'),('南楼','FR')],[('203  ·  204 教室' if j==1 else '303  ·  304 教室','F')])
   sc8Pot(11.48,-8.03,y,833+j)
 elif k=='S':
  if j==0:
   # From the gate, turn right (north), then bear right again after the
   # courtyard door. The grand stair descends westward at the eastern end.
   sign(22.62,41,pi/2,3.96,[('南楼西门','L'),('下沉中庭','R')],[('校门','F')])
   sign(24.76,28.78,0,3.33,[('西梯','L'),('中庭','F')],[('校门','FL')])
   sign(24.82,16.49,0,3.16,[('出门右转 · 中庭大阶梯','FR')],[('校门方向','F')])
   for z in [37.18,44.63]:sc8Pot(26.86,z,y,round(z*10))
  if j==1:
   sign(24.76,22.68,0,3.38,[('二层操场','FL'),('中庭楼','FR')],[('南楼楼梯','F')])
def sc8Rooms(k,j,y,h):
 sc8Wayfinding(k,j,y,h)
 if k=='N':
  if j<2:
   sc8Line((-8.7,-57.443),(21.665,-57.443),y,h,3.54)
   sc8Line((42.946,-57.443),(61.56,-57.443),y,h,3.54)
  else:sc8Line((-8.7,-57.443),(61.56,-57.443),y,h,3.54)
  if j not in (1,2):
   for idx,x in enumerate([4.5,15.8]):sc8Service(x,-60.738,0,11.3,8.666,y,h,j,idx)
  if j:
   for idx,x in enumerate([26.81,37.53,47.794]):sc8Service(x,-60.738,0,10.72 if idx<2 else 9.81,8.649,y,h,j,2+idx)
  else:sc8Service(48.14,-60.737,0,9.885,8.649,y,h,j,3)
  for x in [2.95,13.91,23.18,42.54,54.11]:
   if j<=1 and 21.45<x<43.32:continue
   sc8Seat(x,-54.572,y,pi)
 elif k=='C':
  sc8Line((10.87,-12),(60.798,-12),y,h,3.66)
  sc8Line((50.72,-10.89),(50.72,23.994),y,h,3.32)
  sc8Line((28.01,18.9),(50.11,18.9),y,h,3.24)
  if j not in (1,2):
   for idx,x in enumerate([22.,33.3]):sc8Service(x,-16.236,0,11.3,8.666,y,h,j,idx)
  if j:sc8Service(45.96,-16.238,0,13.97,8.678,y,h,j,2)
  if j:
   for idx,z in enumerate([-.88,9.25]):sc8Service(53.0,z,-pi/2,10.13,10.814,y,h,j,idx)
  for idx,x in enumerate([34.59,43.82,56.18]):
   if idx==1 and not j:continue
   if idx==2 and not j:continue
   sc8Service(x,21.714,pi,8.96 if idx<2 else 11.1,7.12,y,h,j,idx)
  if j:
   # In the central block the second passage crosses z=26. Keep a short
   # transverse vestibule between that opening and the service rooms.
   pass
  for x in [21.08,30.81,35.6]:sc8Seat(x,-7.69,y,pi)
  for x in [32.41,44.83]:sc8Seat(x,15.88,y)
 elif k=='S':
  sc8Line((24.737,13.674),(24.737,60.428),y,h,3.263)
  sc8Line((14.731,57.265),(60.613,57.265),y,h,3.161)
  sc8Line((12.876,18.9),(27.83,18.9),y,h,3.263)
  sc8Line((12.725,46.0),(22.766,46.0),y,h,3.0)
  for idx,(z,breadth) in enumerate([(34.3,10.9),(51.63,6.34),(62.704,8.353)]):
   sc8Service(21.23,z,pi/2,breadth,8.676,y,h,j,idx)
  for idx,x in enumerate([29.4,39.98]):
   sc8Service(x,59.98,pi,10.57,7.08,y,h,j,3+idx)
  if j:
   for z in [34.1,40.25,48.25]:sc8Seat(26.978,z,y,-pi/2)
  for x in [35.21,44.07]:sc8Seat(x,54.971,y)
def house(P,n,accent=False,walk=(),brise=()):
 if area(P)<0:P.reverse()
 original=section;k={'10':'N','12':'C','14':'S'}[original[:2]]
 levels=SC8LEVEL[k];cores=SC8CORES[k]
 assert len(levels)==n
 roof=levels[-1]+4.
 for j,y in enumerate(levels):
  h=(levels[j+1] if j<n-1 else roof)-y-(.318 if j<n-1 else .345)
  group('SC8-'+k+'-'+str(j+1)+'F 楼板、走廊与内隔墙')
  voids=[sc8Void(*s) for s in cores] if j else []
  if k=='N' and j==1:voids.append(LO8CUT)
  sc8Slab(P,y,voids)
  sc8Rooms(k,j,y,h)
  group('SX8-'+k+'-'+str(j+1)+'F 连续窗墙与开敞门洞')
  for idx,(A,B) in enumerate(zip(P,P[1:]+P[:1])):sc8Edge(k,j,idx,A,B,y,h)
 for i,s in enumerate(cores):sc8Stair(k,i,s,levels)
 group('SX8-'+k+'-屋面 檐口与女儿墙')
 sc8Slab(P,roof,[],True)
 rim(P,roof-.237,.331,.248,'archClad')
 parapet(P,roof+.008)
 loc(0.,0.);group(original)
 return roof
def tower(x,z,w,d,h,m='wall'):
 # Rooftop mechanical overrun only. Stair floors below are no longer filled
 # by the original 20-metre blind concrete volume.
 box(x,z,h,w,d,2.356,m)
 box(x,z,h+2.35,w+.24,d+.24,.2,'snow')
 box(x,z,h+2.55,w-.31,d-.31,.09,'grey')
 parapet(rect(x,z,w-.1,d-.1),h+2.58)
 for i in [-1,1]:
  box(x+i*w*.27,z+d/2+.03,h+.322,.46,.08,1.697,'glass')
  box(x-w/2-.035,z+i*d*.23,h+.322,.08,.44,1.697,'glass2')
# -------- End of V8 / continuous academic circulation --------

def roofbed(x,z,w,d,h,m='grass2'):
 box(x,z,h,w,d,.15,'concrete');box(x,z,h+.15,w-.32,d-.32,.12,m)
def shade(x,z,w,d,h,vertical=False):
 box(x,z,h,w,d,.15,'edge');box(x,z,h+.15,w-.33,d-.33,.04,'glass')
 n=round((d if vertical else w)/1.17)
 for i in range(n):
  r=(i+.5)/n-.5
  box(x+(0 if vertical else r*w),z+(r*d if vertical else 0),h+.18,w if vertical else .29,.29 if vertical else d,.52,'wall')
 rim(rect(x,z,w,d),h+.16,.25,.58,'snow')
def gardens(x,z,w,d,h):
 roofbed(x,z,w,d,h,'grass2')
 for i in range(int(w/3)):
  box(x-w/2+1.6+i*3,z,h+.27,2.37,d-.74,.052,'green1' if i%3 else 'grass')
  for j in range(4):box(x-w/2+.76+i*3+j*.55,z,h+.323,.09,d-.8,.046,'grass3')
group('10  北侧长楼 · 彩色外廊')
north=[(-15,-70),(61,-70),(64,-67),(64,-53),(-9,-53),(-15,-59.45)]
N=house(north,5,True,[3,4],[1,5])
tower(-11.1,-64.5,5.4,8.3,N);tower(60.4,-57.2,5.3,6.4,N)
group('11  长楼屋顶 · 条形种植田')
gardens(23.5,-58.25,58,8.32,N)
gardens(24,-66.45,56,5.3,N)
for j in range(3):
 x=-4+26*j;box(x,-66,N,5,4,2.17,'concrete');box(x,-66,N+2.17,5.3,4.3,.27,'snow')
 for k in range(2):hvac(x-1.18+k*2.36,-66,N+2.44)
group('12  中庭教学楼 · 环抱式外廊')
court=[(10,-25.5),(64.6,-25.5),(64.6,29.5),(28,29.5),(28,14.8)]
court+=arc(45.2,11.4,3.4,pi/2,0,8)
court+=arc(45.2,-3.25,3.4,0,-pi/2,8)
court+=[(10,-6.65)]
C=house(court,5,True,[3,4,13,22],[1,23])
tower(12.97,-21.24,5.76,7.26,C);tower(61.04,24.3,6.65,7.75,C)
group('13  中庭屋顶 · 红色单网球场')
box(33.25,-16,C,33.3,17.41,.065,'clay')
tennis(33.25,-16,C+.08,True)
rail(rect(33.25,-16,33.5,17.48),C+.06,3.44,2.72,'steel',True,True)
box(33.25,-23.7,C+.06,5,.92,1.9,'glass3');box(33.25,-23.7,C+1.96,5.45,1.37,.13,'snow')
roofbed(56.5,-3.9,12.65,38.65,C,'grass2');roofbed(43,22.25,27.5,12.79,C,'grass')
path([(55,-21),(55,-5),(58,-5),(58,18.35),(51,18.35),(51,23),(30,23)],C+.28,1.96,'pale')
for i in range(15):
 bush(62,rng(-22,16),C+.29,.94)
 bush(rng(30,54),27.2,C+.29,1.13)
for j in range(4):hvac(59.9,-19+2.54*j,C+.29,3.05,1.97)
for j in range(5):box(37+j*3.26,18.4,C+.28,2.7,3.67,.065,'grass2')
group('14  南侧教学楼 · 折角长翼')
south=[(12,12.9),(28,12.9)]+arc(31.3,50.6,3.3,pi,pi/2,8)+[(54,53.9),(66.8,59.25),(62.2,70.8),(52,67.7),(12,67.7)]
L=house(south,6,True,[1,10,11],[12,14,15])
tower(18.35,17.79,8.67,7.83,L)
group('15  南楼屋顶 · 格栅天窗与露台')
shade(22.6,39.08,7.16,28.6,L,True)
shade(39.78,58.75,29.3,7.12,L)
for x,z,ang in [(15.9,31,pi/2),(15.9,46,pi/2),(35.4,64.6,0),(48,64.6,0)]:
 P=[(x+c*cos(ang)-s*sin(ang),z+c*sin(ang)+s*cos(ang)) for c,s in arc(0,0,3.22,.16*pi,.84*pi,15)]
 prism(P,L,.19,'glass');rim(P,L+.19,.14,.19,'concrete')
for i in range(3):hvac(25.5,16+i*2.31,L)
box(33.5,69.75,.145,42.4,4.05,16.105,'archClad');box(33.5,69.75,16.25,42.47,4.1,.19,'wood')
for i in range(7):roofbed(15.7+i*6.01,69.75,5.75,3.22,16.45,'grass' if i%2 else 'soil')
parapet(rect(33.5,69.75,42.3,4.05),16.4)
for j in range(4):
 box(33.5,71.8,1.32+j*4,41.25,.08,2.26,'glass2')
 for k in range(26):box(13.25+k*1.61,71.88,1.32+j*4,.11,.18,2.26,'concrete')




# 庭院铺装和景观
def curve(points,n=8):
 q=[points[0]]+points+[points[-1]];result=[]
 for a,b,c,d in zip(q,q[1:],q[2:],q[3:]):
  for j in range(n):
   t=j/n;result.append(tuple(.5*(2*B+(C-A)*t+(2*A-5*B+4*C-D)*t*t+(-A+3*B-3*C+D)*t*t*t) for A,B,C,D in zip(a,b,c,d)))
 return result+[points[-1]]
def ribbon(p,w,h,m,t=.048):
 l=[];r=[]
 for i,(x,z) in enumerate(p):
  a,b=p[max(i-1,0)];u,v=p[min(i+1,len(p)-1)]
  k=w*.5/max(.001,hypot(u-a,v-b))
  l.append((x+(v-b)*k,z-(u-a)*k));r.append((x-(v-b)*k,z+(u-a)*k))
 prism(l+r[::-1],h,t,m)
def plantbed(x,z,w,d,seed=0):
 p=roundrect(x,z,w,d,min(w,d)*.35,7)
 prism(p,.155,.22,'pale');prism(roundrect(x,z,w-.48,d-.48,min(w,d)*.32),.375,.086,'grass' if seed%2 else 'grass2')
 for j in range(int(w*d/4)):
  u=x+rng(-.407,.407)*w;v=z+rng(-.386,.386)*d
  bush(u,v,.42,rng(.77,1.38))
  if j%6==0:ell(u+.33,v+.29,1.02,.46,.43,.36,'flower',7,4)
def seat(x,z,a=0):
 for i in [-1,1]:box(x+i*.91*cos(a),z-i*.91*sin(a),.17,.19,.52,.4,'edge',a)
 for j in [-1,0,1]:box(x+j*.21*sin(a),z+j*.21*cos(a),.56,2.39,.174,.078,'wood',a)
group('16  花园 · 草地、曲径、嵌石和折角庭照')
# Keep a continuous 3.1 m pedestrian band up to the stair. The previous
# rectangular grid planted a tree and several shrubs through the first riser.
prism(roundrect(24.83,-39.15,58.5,22.9,4.249,15),.148,.082,'grass')
mainWalk=curve([(59.8,-34.6),(53.4,-36.83),(46,-37.82),(37.25,-36.73),(29,-35.31),(22,-32.57),(18,-31.04),(13.05,-31.0)],11)
def arch_near_walk(x,z,gap=1.0):
 return x<15.87 and -34.46<z<-27.57 or any((x-u)**2+(z-v)**2<(1.615+gap)**2 for u,v in mainWalk)
def arch_planter(x,z,w,d,k):
 P=roundrect(x,z,w,d,min(w,d)*.43,9)
 prism(P,.202,.061,'grass2' if k%2 else 'grass')
for x,z,w,d in [(5.76,-42.32,17.33,10.71),(25.76,-41.84,16.1,10.2),(43.3,-43.39,17.36,7.67),(38.7,-30.98,18.2,5.01),(49.82,-31.47,7.6,6.21)]:
 arch_planter(x,z,w,d,int(x))
# The paths in the reference are individual light stone setts, flush with
# lawn. Even arc-length resampling keeps spacing independent of curvature.
def arch_setts(points,width=1.17,pitch=.624):
 q=curve(points,21);cum=[0]
 for a,b in zip(q,q[1:]):cum.append(cum[-1]+hypot(b[0]-a[0],b[1]-a[1]))
 n=max(2,round(cum[-1]/pitch));index=1
 for j in range(n):
  d0=(j+.5)*cum[-1]/n
  while cum[index]<d0 and index<len(q)-1:index+=1
  a,b=q[index-1],q[index]
  x,z=arch_lerp(a,b,(d0-cum[index-1])/(cum[index]-cum[index-1]))
  if arch_near_walk(x,z,-.27):continue
  if -2.8<x<14.1 and -35.75<z<-27.98:continue
  box(x,z,.194,width,min(.461,pitch*.73),.095,'archStone',atan2(b[0]-a[0],b[1]-a[1]))
for xx in [3.27,14.83,26.72,38.82,49.22]:
 arch_setts([(xx-1.33,-48.42),(xx+1.52,-44.37),(xx-1.17,-39.61),(xx+.53,-35.5),(xx+.7,-28.08)])
for i,(x,z) in enumerate([(0.67,-43),(8.56,-40.25),(11.22,-44.8),(16.88,-40.29),(21.85,-44.62),(23.7,-38.59),(31.45,-41.26),(33.64,-44.69),(38.66,-40.53),(43.75,-45.95),(47.11,-41.77),(50.54,-44.98),(39.62,-32.04),(35.34,-30.43),(51.66,-31.14),(26.81,-29.22)]):
 if arch_near_walk(x,z,1.57):continue
 tree(x,z,rng(.832,1.225),.218)
 cyl(x,z,.224,.544,.041,'soil',12)
 # Three discreet stakes and one short binding rather than an unsupported
 # tree in the pavement. Only used on the newly planted garden row.
 if i%3==1:
  for a in [0,2*pi/3,4*pi/3]:
   beam((x+.702*cos(a),z+.702*sin(a),.23),(x+.106*cos(a),z+.106*sin(a),1.84),.031,'wood',6)
  cyl(x,z,1.78,.169,.094,'meshgreen',10)
for j in range(113):
 u=rng(-1.11,52.77);v=rng(-46.9,-28.5)
 if arch_near_walk(u,v,.94) or (u<15.4 and v>-35.2):continue
 if any(abs(u-r)<1.04 and abs(v-s)<.67 for r,s in [(18,-41),(31,-44.46),(13,-43.3)]):continue
 bush(u,v,.229,rng(.566,1.159))
 if j%8==0:ell(u+.21,v+.31,.634,.37,.36,.19,'flower',8,5)
# Broad flush granite apron runs below all three arched openings and the
# seating/mullion line; a low drain marks the edge of the approach.
box(35.68,-26.66,.137,50.5,2.5,.078,'archPaving')
box(35.68,-27.887,.209,50.4,.099,.016,'archReveal')
for x in [16.67,25.99,36.1,46.1,55.56]:arch_lamp(x,-28.061,.147,1)
for x,z in [(53.4,-39.21),(43.7,-39.95),(32.36,-33.42),(23.5,-35.26),(-2.6,-38.3)]:
 arch_lamp(x,z,.216,-1)
for j in range(5):seat(13.11+9.76*j,-26.192)
ribbon(curve([(-2.4,-48.07),(7.79,-48.17),(16.33,-47.4),(22.86,-47.47),(30.24,-46.96),(42.08,-47.89),(52.1,-47.97),(56.89,-44.79)],12),2.31,.207,'archPaving',.097)
ribbon(mainWalk,3.17,.211,'archPaving',.116)
# Soft curved borders follow the walking edge with very little reveal.
def arch_curb(q,width,base,high,m):
 C=[[],[]]
 for i,a in enumerate(q):
  b=q[min(i+1,len(q)-1)];p=q[max(i-1,0)];dx,dz,_=arch_basis(p,b)
  for j,s in enumerate([-1,1]):C[j].append((a[0]+s*width*.5*dz,a[1]-s*width*.5*dx))
 for a in C:ribbon(a,.134,base,m,high)
arch_curb(mainWalk,3.14,.213,.12,'archStone')
for x,z in [(-5.16,-41.17),(-2.35,-43.62),(3.48,-39.82),(10.53,-41.43),(15.12,-45.3),(22.85,-43.78),(29.6,-41.72),(46.2,-41.61),(39.34,-32.79),(44.51,-31.3),(52.39,-30.4)]:
 if arch_near_walk(x,z,.77):continue
 cyl(x,z,.152,.079,.62,'archFrame',8);cyl(x,z,.772,.086,.207,'lamp',8)
 cyl(x,z,.979,.096,.046,'archRail',8)

for i in range(3):
 plantbed(-72,-69.6+8.55*i,11.3,6.66,i)
 for dx in [-3,1.5]:tree(-72+dx,-69.6+8.55*i,1.12,.44)
for j in range(5):
 bar((-78+j*3.8,-78),(-75+j*3.8,-75.2),.16,.115,.03,'snow')
for x,z in [(-11,-42),(-11.6,-38),(-11.5,-49),(-13.8,-25.1),(-7,-23),(-2.72,-15.1),(4,-20),(6,-24),(57.5,-48.15),(60.75,-49.26),(57,-29),(60,-30)]:
 tree(x,z,rng(.68,1.09))
for x,z,w,d in [(6.3,56.66,4.25,13.5)]:
 plantbed(x,z,w,d)
 for k in [-.32,0,.32]:tree(x,z+d*k,.87,.43)
# The actual sunken garden is built after the school entrances.
group('18  南庭 · 校门中轴与花园')
# One continuous forecourt instead of a white ribbon ending just before the
# door. Side planting flanks a clear view from the street through to the lobby.
prism(roundrect(44.09,41.62,32.2,21.48,3.28,12),.141,.092,'grass2')
approach=curve([(27.9,40.85),(32.8,40.85),(39.34,40.49),(47.94,41.53),(54.43,41.18),(61.15,41.0),(68.88,41.0)],12)
ribbon(approach,5.81,.142,'archPaving',.112)
arch_curb(approach,5.77,.145,.121,'archStone')
for i,(x,z,w,d) in enumerate([(35.79,34.01,11.55,4.17),(54.33,34.23,8.06,4.35),(38.97,48.37,14.14,5.68),(54.11,48.77,10.47,4.78)]):
 plantbed(x,z,w,d,i)
 for j in range(3):tree(x+(j-1)*w*.312,z+rng(-.393,.393),rng(.874,1.18),.424)
box(48.2,34.317,.14,3.264,9.716,.106,'archPaving')
for x in [46.54,49.86]:
 box(x,34.30,.149,.084,9.67,.098,'archStone')
for z in [37.52,44.93]:
 for x in [33.74,45.066,55.738]:arch_lamp(x,z,.194,1 if z<40 else -1)
# Secondary garden forecourt, granite school tablet and planted verge.
# Unlike the former draft the pavilion no longer intersects the name stone.
group('18a  北庭 · 花岗岩校名石与侧门')
prism(roundrect(62.57,-44.23,10.33,13.03,2.2,10),.137,.092,'grass')
box(64.61,-44.13,.191,1.39,11.436,.236,'archReveal')
box(64.61,-44.13,.381,.922,11.238,1.715,'granite')
box(64.61,-44.13,2.095,.935,11.246,.039,'archStone')
for x,z in [(61.26,-39.81),(59.67,-45.13),(65.86,-49.91)]:
 tree(x,z,.766,.222)
 for j in range(4):bush(x+.783*cos(j*1.57),z+.718*sin(j*1.57),.209,.696)
for z in [-49.7,-48.7,-47.71,-46.8,-39.12,-38.4]:bush(65.69,z,.217,.659)
busz=-28.66
box(65.946,busz,.133,4.55,3.757,.182,'archReveal')
box(65.946,busz,.315,4.3,3.62,2.832,'archGlass')
for z in [busz-1.81,busz+1.81]:
 arch_lowglass((63.77,z),(68.122,z),.386,2.74,4,2)
for x in [63.796,68.096]:
 arch_lowglass((x,busz-1.81),(x,busz+1.81),.386,2.74,3,2)
box(65.946,busz,3.135,4.847,4.131,.268,'archClad')
for i in range(4):seat(56+i*2.45,-50.3)
for z1,z2 in [(-72,-51.8),(-24,9),(11,29),(53,57),(65,72)]:
 arch_bal((69.98,z1),(69.98,z2),.194,1.42,.146,'steel')
 bar((69.98,z1),(69.98,z2),.138,.231,.174,'concrete')
 for j in range(math.ceil((z2-z1)/2.55)+1):
  z=z1+(z2-z1)*j/math.ceil((z2-z1)/2.55)
  box(69.98,z,.144,.093,.093,1.495,'steel')
for i in range(5):
 x=-8+i*3.95
 box(x,-80.62,.157,.087,4.08,.021,'pale')
titles=[('西安高新区第三初级中学',(65.091,44.13,1.597),pi/2,.691,'gold'),
        ('西安高新一中分校',(65.091,44.13,.871),pi/2,.657,'gold')]

titles.extend(sc8Titles)
# V2 · 补充照片 03–13、17–21：校门、阶梯、看台和运动设施
palette.update(granite='b7a9a0',gold='c08b32',sand='d9b375',led='8e1e29',meshgreen='166a60',tracklight='69bfca')
group('21  校门 · 双圆角门洞、金属校名与天井')
# Front-on photographs 02/01, 02/11 and 02/12; from inside, 03/07.
# 9.58 m clear drive, about 4.95 m to the soffit. The side lights and the
# outer arch operate in different planes, giving a real reveal in raking light.
gateX=68.975;gx0=59.96;gz=41;gw=4.79;gateHead=5.215;gateRoof=6.364
for side in [-1,1]:
 a=41+side*gw;b=41+side*11.52
 mid=(a+b)/2
 box(64.446,mid,.146,8.774,abs(b-a),.25,'archReveal')
 box(64.462,mid,.396,7.856,abs(b-a)-.534,4.86,'archGlass')
 # Interior cement plaster with daylight-recessed return lights.
 for x in [gx0+.031,gateX-.12]:
  for z,w in [(a+.309*side,.619),(b-1.569*side,3.138)]:
   box(x,z,.139,.36,w,gateHead-.139,'archClad')
  A=(x,a+side*.618);B=(x,b-side*3.137)
  arch_header(A,B,3.637,gateHead-.068,gateHead+.065,.36,'right',1.578,steps=56)
  offset=(-.359 if x>64 else .359)
  arch_lowglass((x+offset,A[1]),(x+offset,B[1]),.358,4.794,3,5)
  # Tidy expansion joints in the stone/aluminium end panel.
  for zz in [b-1.62*side,b-.147*side]:
   xx=x+(.184 if x>64 else -.184)
   box(xx,zz,.26,.009,.014,5.99,'archSoffit')
  for hhh in [1.761,3.272,4.846]:
   box(x+(.184 if x>64 else -.184),b-1.57*side,hhh,.012,3.132,.018,'archSoffit')
 # Recessed black-framed glass returns, not empty side boxes.
 gateC,gateD=(gx0+.282,a+side*.157),(gateX-.331,a+side*.157)
 arch_lowglass(gateC,gateD,.337,4.896,8,4)
 for x in [60.34,62.972,66.162,68.485]:box(x,a+.061*side,.164,.291,.235,5.084,'archClad')
 arch_header((60.39,a+.045*side),(68.58,a+.045*side),3.546,5.172,gateHead+.036,.31,'fillet',1.475,steps=80)
 # The outboard arch faces the street trees at right angles.
 z=b-.042*side
 arch_lowglass((gx0+.166,z-side*.223),(gateX-.236,z-side*.223),.336,4.873,8,4)
 arch_header((60.16,z),(68.747,z),2.41,5.044,gateHead+.024,.319,'arch',steps=44)
 for xx in [60.05,68.84]:box(xx,z,.162,.45,.335,5.056,'archClad')
# Front + rear gateways have nested quarter-round corners. The upper band
# overlaps the guard-room returns but not the top reveal of the LED panel.
for x in [gx0+.025,gateX-.115]:
 arch_header((x,41-gw),(x,41+gw),3.662,gateHead,gateHead+.088,.37,'fillet',1.583,steps=112)
 for s in [-1,1]:box(x,41+s*(gw+.081),.155,.37,.177,5.13,'archClad')
# Actually open roof — a rounded light-well lofted to the rectangular fascia.
# Non-overlapping radial strips replace the old false half-disc on a solid slab.
def arch_rect_ring(cx,cz,xr,zr,rx,rz,h,t,mat,rnd,segments=76):
 P=[];Q=[]
 ang=[2*pi*i/segments for i in range(segments)]
 ang+= [atan2(s*rz,t0*rx)%(2*pi) for s in [-1,1] for t0 in [-1,1]]
 for a in sorted(ang):
  xx,zz=cos(a),sin(a)
  k=min(rx/max(1e-8,abs(xx)),rz/max(1e-8,abs(zz)))
  pk=1/((abs(xx/xr))**rnd+(abs(zz/zr))**rnd)**(1/rnd)
  P.append((cx+k*xx,cz+k*zz));Q.append((cx+pk*xx,cz+pk*zz))
 arch_sweep(P+[P[0]],Q+[Q[0]],[h]*(len(P)+1),[h+t]*(len(P)+1),mat,False)
 return Q
Q=arch_rect_ring(64.405,41,2.713,4.151,4.638,11.597,gateHead,gateRoof-gateHead,'archClad',3.66)
rim(Q,gateRoof-.005,.122,.099,'archRail')
rim(rect(64.405,41,9.214,23.147),gateRoof,.137,.119,'archStone')
# Soffit lights in the front and return lintels; deliberately leave the sky open.
for xx in [60.79,68.16]:
 for zz in [37.31,39.12,41,42.88,44.69]:
  cyl(xx,zz,5.165,.085,.054,'archRail',14);cyl(xx,zz,5.158,.068,.015,'lamp',14)
# Street-facing dark sign board with metal perimeter and mounted, legible letters.
box(69.109,41,5.177,.165,9.713,1.155,'archFrame')
box(69.206,41,5.222,.056,9.603,1.045,'archLED')
titles.append(('高新三初欢迎您',(69.248,-41,5.744),pi/2,.678,'red'))
# Stone namepost facing the street. Characters are upright as in the reference,
# not a horizontal text object placed on the hidden side of the façade.
def arch_vertical(msg,x,z,cy,scale,mat):
 # Blender multiline text centres the entire string about cy.
 titles.append(('\n'.join(msg),(x,-z,cy),pi/2,scale,mat))
arch_vertical('西安高新区第三初级中学',69.071,31.738,3.197,.395,'archBronze')
arch_vertical('西安高新一中分校',69.071,30.562,3.793,.395,'archBronze')
# Metal side joint and address plate, set into the left reveal.
box(69.076,46.121,1.886,.091,.476,.624,'archSign')
box(69.078,46.121,2.538,.087,.474,.137,'archClad')
titles.append(('30',(69.138,-46.121,2.178),pi/2,.262,'snow'))
for k in range(2):
 side=-1 if k==0 else 1
 # Accordion gate parks against the jambs. Keep the gate axis unobstructed.
 z0=gz+side*4.62
 for j in range(8):
  zz=z0-side*.128*j
  box(68.703,zz,.243,.084,.035,1.502,'archFrame')
  if j:
   beam((68.738,zz+side*.128,.32),(68.738,zz,1.643),.019,'archRail',5)
   beam((68.749,zz+side*.128,1.643),(68.749,zz,.32),.019,'archRail',5)
  if j%3==0:cyl(68.703,zz,.169,.049,.128,'archFrame',8)
 box(68.75,z0-side*.932,.194,.215,.104,1.68,'archFrame')
 for z in [41+side*5.83,41+side*8.71]:
  cyl(70.43,z,.129,.085,.508,'archFrame',12)
  for h in [.392,.514]:cyl(70.43,z,h,.087,.046,'archAmber',12)
 # Dense low hedge outside the glazed wing.
 box(69.789,41+side*8.472,.154,1.057,6.449,.186,'archPaving')
 box(69.789,41+side*8.472,.339,.958,6.35,.068,'soil')
 for j in range(13):bush(69.828,41+side*(5.68+j*.482),.396,.637)
# Road and threshold distinct levels; no floating yellow bars on the street.
box(67.786,41,.138,6.366,10.182,.079,'archPaving')
box(65.111,41,.142,11.623,10.105,.099,'archPaving')
for x in [60.11,68.662,70.528]:
 box(x,41,.234,.092,9.914,.019,'archReveal')
 for j in range(22):
  box(x,36.3+.44*j,.253,.081,.024,.006,'archSoffit')
def arch_hatch(x0,x1,z0,z1,y):
 bar((x0,z0),(x0,z1),y,.103,.014,'archAmber')
 bar((x1,z0),(x1,z1),y,.103,.014,'archAmber')
 for zz in [z0,z1]:bar((x0,zz),(x1,zz),y,.103,.014,'archAmber')
 for side in [-1,1]:
  for i in range(-6,16):
   t=z0+i*1.376
   lo=max(x0,min(x0+(z0-t)*side,x0+(z1-t)*side))
   hi=min(x1,max(x0+(z0-t)*side,x0+(z1-t)*side))
   if hi-lo>.166:bar((lo,t+(lo-x0)*side),(hi,t+(hi-x0)*side),y,.078,.014,'archAmber')
arch_sweep([(70.849,35.793),(72.952,35.793)],[(70.849,46.207),(72.952,46.207)],[.012,.012],[.243,.022],'archPaving')
arch_hatch(72.977,77.916,35.89,46.11,.035)
# White open-frame roof linking the two gate wings; prominent in the
# 00:03 aerial view as well as the photograph facing through the gate.
group('21a  南庭 · 顶层镂空构架与楼名竖牌')
for xx in [49.99,55.28]:
 box(xx,41.55,23.003,.489,25.01,1.032,'archClad')
 box(xx,41.55,24.035,.562,25.12,.072,'snow')
 box(xx,29.26,21.247,.595,.724,2.651,'archClad')
 box(xx,53.999,22.256,.626,.734,1.671,'archClad')
for j in range(26):
 zz=29.945+.936*j
 box(52.637,zz,23.392,5.027,.208,.345,'archSoffit')
 box(52.637,zz,23.737,5.027,.221,.044,'archClad')
box(64.47,19.936,.15,1.421,4.58,22.476,'archClad')
box(64.471,19.938,22.61,1.479,4.645,.143,'snow')
for j in range(1,10):box(65.181,19.936,.218+j*2.15,.012,4.5,.017,'archSoffit')
arch_vertical('西安高新区第三初级中学',65.204,20.804,13.598,.862,'archSign')
arch_vertical('西安高新一中分校',65.204,19.177,14.92,.862,'archSign')

# Small reusable detailing for the physical entrances and changes of level.
# The local front is +Z; T is preserved, so no room offset is required.
def direction8(x,z,h,a,w,msg,cl='b8Ink',font=.247,side='b8Aqua',height=.53,arrow=0):
 old=T;X,Z=pt(x,z);loc(X,Z,a+old[2])
 box(0,0,h-height/2,w,.113,height,cl)
 box(-w/2+.043,0,h-height/2,.082,.126,height,side)
 box(0,.061,h-height/2+.019,w-.116,.019,.022,'archRail')
 if arrow:
  # A geometric arrow on the actual face; clockwise is the viewer's right.
  t=min(.99,height*.96)
  pts=[(-.34,-.057),(.043,-.057),(.043,-.20),(.31,0),(.043,.20),(.043,.057),(-.34,.057)]
  if arrow<0:pts=[(-u,v) for u,v in pts][::-1]
  batch('sc8Gold',[vertex(arrow*(w/2-t*.56)+u*t,.081,h+v*t) for u,v in pts],[tuple(range(len(pts)))])
 X,Z=pt(.031-arrow*height*.29,.082)
 titles.append((msg,(X,-Z,h+.013),T[2],font,'b8White'))
 loc(*old)
def hang8(x,z,h,a,w,msg,ceiling,mat='b8Ink',font=.25):
 direction8(x,z,h,a,w,msg,mat,font)
 for s in [-1,1]:
  u,v=x+s*w*.367*cos(a),z-s*w*.367*sin(a)
  if ceiling>h+.24:box(u,v,h+.24,.029,.029,ceiling-h-.24,'archFrame')
def strip8(x,z,y,w=1.92,d=.173):
 box(x,z,y-.065,w+.061,d+.057,.065,'aluminium')
 box(x,z,y-.078,w,d,.019,'b8Glow')
def piers8(x,z,y,top,r=.245,m='concrete'):
 cyl(x,z,y,r,top-y,m,20)
 cyl(x,z,y,.038+r,.128,'archReveal',20)
 cyl(x,z,y+.125,r+.023,.043,'archRail',20)
 cyl(x,z,top-.239,r+.04,.175,'archSoffit',20)
 cyl(x,z,top-.068,r+.081,.068,'archClad',20)
def stairs8(a,b,width,high,low,n=26,landing=1.72,openSide=False):
 # Two flights with a full rest landing, pedestrian-scale nosings, and
 # continuously falling handrails with a level section over the landing.
 dx,dz,L=arch_basis(a,b);sgn=-atan2(dz,dx);step=(L-landing)/n
 rise=(high-low)/n
 assert .27<step<.5 and .114<rise<.187
 def edge(t,u=0):return arch_edge(a,b,t,u)
 def stairH(t):
  run=(L-landing)/2
  return high-rise/step*(min(t,run)+max(0,t-run-landing))
 dist=0
 for i in range(n+1):
  length=landing if i==n//2 else step
  j=i-int(i>=n//2);y=high-(j+1)*rise
  p=edge(dist+length/2)
  box(*p,low-.23,length,width,max(.02,y-low+.183),'concrete',sgn)
  box(*p,y-.047,length,width,.047,'archStone',sgn)
  if i!=n//2:
   bar(edge(dist+length-.056,-width*.476),edge(dist+length-.056,width*.476),y-.001,.029,.004,'b8Sill')
   bar(edge(dist+length-.011,-width*.495),edge(dist+length-.011,width*.495),y-.043,.026,.041,'pale')
  else:
   for a0 in [-.58,-.49,.49,.58]:
    bar(edge(dist+length/2+a0,-width*.47),edge(dist+length/2+a0,width*.47),y+.001,.02,.002,'b8Aqua')
  dist+=length
 for side in [-1,1]:
  off=side*(width*.5-.151)
  for j,k in [(0,step*n*.5),(step*n*.5,step*n*.5+landing),(step*n*.5+landing,L)]:
   for h,rad0,m in [(.913,.037,'archRail'),(.526,.016,'steel')]:
    beam((*edge(j,off),stairH(j)+h),(*edge(k,off),stairH(k)+h),rad0,m,9)
   cnt=math.ceil((k-j)/1.047)
   for u in range(cnt):
    t=j+(k-j)*u/cnt
    cyl(*edge(t,off),stairH(t)-.218,.022,1.129,'archRail',8)
  cyl(*edge(L,off),low,.024,.914,'archRail',8)
  for t in [0,L]:ell(*edge(t,off),stairH(t)+.913,.038,.038,.038,'archRail',8,4)
  # On open sides, an inclined reveal and a lower return follow the steps.
  if openSide:
   ts=[0,n*.5*step,n*.5*step+landing,L]
   A=[edge(i,side*(width/2-.055)) for i in ts];B=[edge(i,side*(width/2+.055)) for i in ts]
   arch_sweep(A,B,[low-.229]*4,[stairH(i)+.098 for i in ts],'archSoffit')
   arch_sweep(A,B,[stairH(i)+.098 for i in ts],[stairH(i)+.154 for i in ts],'b8White')
def panel8(A,B,y,top,gap=2.31,mat='archGlass',head=True):
 dx,dz,L=arch_basis(A,B);n=max(1,round(L/gap))
 bar(A,B,y,.178,.183,'archReveal');bar(A,B,top-.211,.21,.211,'archClad')
 for j in range(n):
  a=arch_lerp(A,B,j/n);b=arch_lerp(A,B,(j+1)/n)
  bar(a,b,y+.179,.067,top-y-.389,mat)
  if head:
   for z0 in [y+.933,top-.712]:bar(a,b,z0,.098,.048,'archFrame')
 for j in range(n+1):
  p=arch_lerp(A,B,j/n);box(*p,y,.085,.136,top-y,'archFrame',-atan2(dz,dx))
def bed8(x,z,y,w,d,a=0,treeSize=.82,style=0):
 old=T;cx,cz=pt(x,z);loc(cx,cz,a+old[2])
 prism(roundrect(0,0,w,d,min(w,d)*.445,11),y,.182,'pale')
 prism(roundrect(0,0,w-.21,d-.21,min(w,d)*.406,11),y+.181,.069,'grass2')
 for j in range(2 if w>4.7 else 1):
  u=(j-.5)*w*.48 if w>4.7 else 0.
  if treeSize:tree7(u,0,treeSize,y+.231)
 for j in range(max(4,round(w*d*1.4))):
  xx=vr(-.394,.394)*w;zz=vr(-.336,.336)*d
  shrub7(xx,zz,y+.236,vr(.362,.661),vr7.randrange(4),12)
  if j%5==1:ell(xx+.081,zz+.077,y+.587,.254,.286,.113,'flower',6,4)
 loc(*old)
# The old 4.427 m gallery has become the first-floor landing. At the
# entrance it meets the library floor to within several mm. The paving at
# the foot of the steps really is one level below the campus datum.
loc(0,0)
group('AT8 · 下沉中庭 B1 · 石材铺面和地灯')
plate8(atrium8[:6],B8,'b8Pave',(),.235,'concrete','concrete')
# Paving strip with gently swerving inlaid metal joints and paired flush lights.
for u in [-1,1]:
 p=curve([(9.63,3.61+1.68*u),(14.27,3.6+1.59*u),(22.23,3.8+1.83*u),
  (26.99,3.65+1.57*u),(30.7,3.6+1.56*u)],9)
 ribbon(p,.081,B8+.0004,'b8Sill',.0026)
 ribbon([(x,z+.051*u) for x,z in p],.014,B8+.0004,'archRail',.0031)
 for x in [11.36,15.37,19.39,23.40,27.41,30.18]:
  z=3.6+u*2.374
  cyl(x,z,B8-.01,.106,.013,'archRail',16);cyl(x,z,B8+.003,.079,.004,'b8Glow',16)
for z in [-2.81,10.264]:
 bar((10.01,z),(30.5,z),B8,.114,.003,'archReveal')
 for off in [-.031,.009,.039]:bar((10.01,z+off),(30.5,z+off),B8+.003,.012,.002,'archRail')
# West: a pair of real connections. At B1 the covered gallery heads directly
# to the sports zone. To the south a second staircase rises into the garden.
group('AT8 · 西侧花园下行梯与洞口')
stairs8((-.86,9.),(9.65,9.),3.64,.15,B8)
for zz in [7.18,10.82]:
 bar((-.86,zz),(9.65,zz),B8-.18,.158,.33-B8,'archClad')
 arch_guard((-.93,zz),(9.72,zz),.15,body=.71,head=.323)
 for j in range(5):
  x=.021+j*2.24;y=.15-(x+.86)/10.51*4.10+.29
  box(x,zz+(.091 if zz<9 else -.091),y,.277,.035,.11,'b8Ink')
  box(x,zz+(.113 if zz<9 else -.113),y+.026,.23,.018,.058,'b8Glow')
for z0,z1 in [(-6.65,1.08),(6.12,7.18),(10.82,12.9)]:
 box(9.578,(z0+z1)*.5,B8,.174,z1-z0,.151-B8,'archClad')
 box(9.681,(z0+z1)*.5,B8,.049,z1-z0,.263,'archReveal')
for a,b in [(-6.71,7.18),(10.82,12.98)]:
 arch_guard((9.586,a),(9.586,b),.15,body=.757,head=.298)
bar((9.64,1.08),(9.64,6.12),-.499,.215,.329,'archClad')
direction8(9.79,3.6,-.864,pi/2,4.32,'B1    体育操场   /   游泳馆','b8Bay',.265)
for zz in [1.08,6.12]:box(9.741,zz,B8,.284,.292,3.82,'archClad')
# Lower curtain-wall reveals under the first-floor galleries.
group('AT8 · 中庭下层四周窗墙与退台柱列')
for A,B in [((9.64,-6.604),(43.348,-6.604)),((9.64,12.841),(28.,12.841)),((28.,12.841),(28.,14.75)),((28.,14.75),(43.348,14.75))]:
 panel8(A,B,B8,-.164,1.785,'archGlass')
for z0,z1 in [(-6.65,-3.19),(11.63,14.8)]:
 bar((43.349,z0),(43.349,z1),B8,.16,4.163,'archClad')
for x,z in [(11.86,-3.515),(17.81,-3.515),(23.87,-3.515),(29.84,-3.515),
 (11.85,10.736),(17.81,10.736),(23.87,10.736),(29.85,11.567)]:
 box(x,z,B8,.435,.485,3.796,'archSoffit')
 box(x,z,B8,.477,.521,.165,'archReveal')
 box(x,z,-.445,.545,.583,.265,'archClad')
for x in [14.8,20.78,26.78]:
 for z in [-5.25,11.7]:strip8(x,z,-.186,1.41,.155)
# The planters are rounded triangular shells, not floating ellipsoids.
group('AT8 · 蓝绿黄水滴花池与沿墙长椅')
for k,(x,z,a,r,col,hasTree) in enumerate([(13.36,-.43,-.71,.93,'archGreen',True),
 (19.91,-.29,-.93,.91,'archBlue',False),(26.81,-.47,-1.22,.96,'archGreen',True),
 (15.62,8.033,2.453,.95,'archAmber',True),(24.82,8.263,1.95,.82,'archAmber',False)]):
 loc(x,z,a)
 P=[(0,-2.084*r)]+arc(0,.328*r,1.373*r,-.484,pi+.484,26)
 def scaled(s):return [(u*s,v*s) for u,v in P]
 prism(P,B8,.44,col);prism(scaled(.967),B8+.44,.056,'archStone')
 prism(scaled(.802),B8+.496,.019,'soil')
 for j in range(8):
  u=vr(-.581,.58);v=vr(-.383,.664)
  shrub7(u,v,B8+.505,vr(.348,.661),vr7.randrange(4),13)
 if hasTree:tree7(.059,.297,.732,B8+.49)
 loc(0,0)
for x in [13.87,17.19,21.48,26.92]:
 sc8Seat(x,9.842,B8,pi)
# Keep the iconic sweeping divider, stepped seating, three finer pedestrian
# aisles and coloured ventilation covers. Dimensions are taken from V7 but
# lowered together, so the last riser terminates at the real entrance.
group('AT8 · 下沉台阶 / 剧场坐席 / 三道步梯')
tierY=B8;stageY=R8;tierN=13;tierRise=(stageY-tierY)/tierN
def tierX(u,z):return 31.602+(43.348-31.602)*u/tierN-(1-u/tierN)*(1.078*max(0,1-((z-1.31)/11.21)**2))
def tier_edge(u,z0,z1,dx=0):
 n=max(2,math.ceil((z1-z0)/.46));return [(tierX(u,z)+dx,z) for z in (z0+(z1-z0)*j/n for j in range(n+1))]
for z0,z1,split in [(-3.20,-1.414,2),(-1.414,2.36,1),(2.36,4.89,2),(4.89,9.126,1),(9.126,11.64,2)]:
 for i in range(tierN*split):
  u=i/split;v=(i+1)/split;y=tierY+tierRise*v
  Q=tier_edge(u,z0,z1)+tier_edge(v,z0,z1)[::-1]
  prism(Q,B8-.048,y-B8+.048-.053,'archPaving');prism(Q,y-.053,.053,'archStone')
  # Slight stone nosing, cut back from each tread. A pair of grit inserts
  # distinguishes the pedestrian aisles without printing artificial marks.
  P=tier_edge(u,z0,z1,-.018)+tier_edge(u,z0,z1,.028)[::-1]
  prism(P,y-.064,.062,'pale')
  if split==2:
   P=tier_edge(u,z0,z1,.061)+tier_edge(u,z0,z1,.09)[::-1]
   prism(P,y-.002,.006,'archReveal')
for z in [-3.057,-1.364]:
 A=(tierX(0,z)+.112,z,tierY+.242);B=(tierX(13,z),z,stageY)
 for j in range(53):
  x,u,h=arch_lerp(A,B,j/52)
  cyl(x,z,h-.217,.016 if j%4 else .025,1.183,'archRail',6)
 for phase,rr in [(.147,.018),(.94,.034)]:
  beam((A[0],z,A[2]+phase),(B[0],z,B[2]+phase),rr,'archRail',8)
# Sweeping pale ramp sidewall in the right-hand half of the grand stair.
def stageRamp(u):
 z=5.327+1.404*sin(pi*u/13)-.281*sin(2*pi*u/13)
 return tierX(u,z),z,tierY+tierRise*u
A=[];B=[];lo=[];hi=[]
for k in range(53):
 x,z,y=stageRamp(k/4);A.append((x,z-.107));B.append((x,z+.107))
 lo.append(max(B8-.028,y-.394));hi.append(y+.948)
arch_sweep(A,B,lo,hi,'archClad');arch_sweep(A,B,hi,[q+.045 for q in hi],'pale')
A0=arc(43.35,6.994,1.668,-pi/2,pi/2,28)
B0=arc(43.35,6.994,1.466,-pi/2,pi/2,28)
arch_sweep(A0,B0,[R8-.032]*len(A0),[R8+.949]*len(A0),'archClad')
arch_sweep(A0,B0,[R8+.949]*len(A0),[R8+.993]*len(A0),'pale')
for x,z,w,d,m,h in [(36.092,.474,3.084,2.938,'archBlue',R8-.816),(41.012,7.881,2.604,2.151,'archAmber',R8+.547)]:
 P=roundrect(x,z,w,d,min(w,d)*.263,12)
 prism(P,B8-.022,h-B8+.022,m)
 prism(P,h,.064,'archRail')
 prism(roundrect(x,z,w-.205,d-.205,min(w,d)*.202,12),h+.062,.026,'archGlass')
 for k in [-1,0,1]:box(x+k*.582,z,h+.088,.045,d-.324,.028,'archRail')
 for k in [-1,0,1]:box(x,z+k*.534,h+.105,w-.279,.048,.023,'archRail')

# U-shaped galleries connect all ten doorways; the central 1F approach to
# the steps is open. The upper gallery has a continuous waist-high guard.
group('AT8 · 双层回廊及挑檐')
def gallery8(y,upper):
 outer=[(9.65,-6.723),(45.2,-6.723)]+arc(45.2,-3.25,3.473,-pi/2,0,12)[1:]
 outer+=arc(45.2,11.4,3.473,0,pi/2,12)+[(28.058,14.873),(28.058,12.973),(9.65,12.973)]
 south=[(9.65,10.335),(25.979,10.335),(27.55,10.475),(29.219,10.931),(30.433,11.47),(31.044,11.637)]
 north=[(9.65,-3.2)]
 if upper:
  mid=south+[(42.59,11.637)]+arc(42.59,8.473,3.164,pi/2,0,15)[1:]+arc(42.59,-.036,3.164,0,-pi/2,15)+north
 else:mid=south+[(43.348,11.637),(43.348,-3.20)]+north
 P=outer+mid
 plate8(P,y,'archStone',(),.429,'archClad','snow')
 for a,b in zip(mid,mid[1:]):
  if not upper and abs(a[0]-43.348)<.02 and abs(b[0]-43.348)<.02:continue
  arch_guard(a,b,y,body=.785,head=.306)
 # Close the free ends against the building, not across a 1F path.
 if upper:
  arch_guard((9.69,-3.23),(9.69,-6.72),y)
  arch_guard((9.69,10.35),(9.69,12.98),y)
  arch_guard((9.69,-6.72),(10.04,-6.72),y)
  arch_guard((9.69,12.97),(12.06,12.97),y)
 for a,b in zip(mid,mid[1:]):bar(a,b,y-.371,.072,.062,'archSoffit')
gallery8(.25,False);gallery8(5.485,True)
for x in [11.852,17.811,23.865,29.84,35.798,42.211]:
 for s in [-1,1]:
  z=(-3.542 if s<0 else (10.683 if x<26 else 11.905 if x>30 else 11.543))
  box(x,z,.25,.403,.413,4.811,'archClad')
  box(x,z,.25,.427,.437,.116,'archReveal')
  box(x,z,4.81,.422,.511,.252,'archSoffit')
for z in [-2.917,10.96]:piers8(45.53,z,.25,5.064,.228,'archClad')
for x in [14.81,20.74,26.77,32.817,39.18]:
 for z in [-5.086,11.843 if x<29 else 13.36]:strip8(x,z,5.054,1.877,.163)
for z in [-1.36,4.0,9.27]:strip8(47.177,z,5.05,.16,1.685)
# Wayfinding seen just before turning down from the library.
for x0,z0,a,msg in [(45.51,3.61,pi/2,'B1    下沉中庭   /   体育区'),(45.51,3.61,-pi/2,'1F    图书馆   /   教学区')]:
 hang8(x0+sin(a)*.041,z0,3.63,a,4.491,msg,5.069,'b8Ink',.255)
loc(0,0)
titles.extend(gymTitles)
loc(*F)

group('24  看台 · 主席台与遮阳下的熄屏记分牌')
# Measured in the frontal photo as about one tenth of the stand width. The
# screen is switched off, not a permanent red board with raised false text.
stageW=7.552
box(-30.098,0,standY,6.216,stageW,rise*4-.067,'standFascia')
box(-30.098,0,standY+rise*4-.067,6.216,stageW,.067,'standTimber')
for k in range(3):
 x=sf-4*run-run*(k+.5);h=standY+rise*(k+5)
 box(x,0,standY+rise*4,run,stageW,h-standY-rise*4-.063,'standFascia')
 box(x,0,h-.063,run,stageW,.063,'standTimber')
 box(x+run/2,0,h-.064,.038,stageW,.061,'sportRail')
# White/yellow inlaid apron in 00:36; no invented slogan or event dressing.
box(sf+.018,0,standY+.045,.067,stageW,1.386,'standInlay')
for q,col in [([(1.7,0),(3.775,0),(3.775,1.38),(2.68,1.38)],'sportGold'),
              ([(1.47,0),(1.65,0),(2.63,1.38),(2.45,1.38)],'blue'),
              ([(-3.775,0),(.3,0),(-.23,.205),(-3.775,.205)],'sportGold')]:
 spQuad(col,*[(sf+.055,z,standY+.046+h) for z,h in q])
for z in [-2.57,0,2.57]:
 box(-32.997,z,topY-.05,.236,.155,3.264,'graphite')
 box(-32.997,z,topY-.05,.375,.256,.123,'aluminium')
box(-32.846,0,topY+.054,.246,6.71,3.77,'screenBlack')
box(-32.719,0,topY+.172,.027,6.475,3.531,'dark')
box(-32.7,0,topY+.181,.018,6.442,3.51,'screenBlack')
for h in [topY+.067,topY+3.768]:
 box(-32.71,0,h,.097,6.72,.041,'graphite')
# Low flag dais on the opposite touchline (00:34 and 0829), clear of the
# centre of the academic gate. Folded red cloth with a proportioned five-star field.
group('24b  东侧升旗台')
for dx,w,dy,h in [(25.29,1.381,0,.128),(25.397,1.155,.128,.132)]:
 box(dx,-3.41,surfaceY+dy,w,6.81,h,'stageRed')
poleX=25.623;poleZ=-3.41;flagY=surfaceY+10.26
spPost(poleX,poleZ,surfaceY+.25,10.022,.061,'sportRail')
spPost(poleX,poleZ,surfaceY+.26,.384,.134,'aluminium')
ell(poleX,poleZ,flagY+.037,.089,.089,.106,'sportRail',10,6)
def flagPoint(u,v,dx=0):
 return (poleX-.062-.184*sin(7.3*u+.42*v)*u-.218*u+dx,poleZ-2.103*u,flagY-.15-1.403*v-.201*u+.068*u*sin(8.1*u+v*.93))
w=28;h=14
points=[vertex(*flagPoint(i/w,j/h)) for j in range(h+1) for i in range(w+1)]
cells=[(n,n+1,n+w+2,n+w+1) for j in range(h) for i in range(w) for n in [j*(w+1)+i]]
batch('red',points,cells)
for i,(x,y,r) in enumerate([(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]):
 a=-pi/2 if not i else atan2(5-y,5-x)
 for dx in [-.007,.007]:
  ct=vertex(*flagPoint(x/30,y/20,dx));P=[ct]
  for k in range(10):
   ar=a+pi*.2*k;rr=r*(.382 if k%2 else 1)
   P.append(vertex(*flagPoint((x+rr*cos(ar))/30,(y+rr*sin(ar))/20,dx)))
  batch('sportGold',P,[(0,k+1,(k+1)%10+1) for k in range(10)])
loc(0,0)


group('25  西北热身区 · 沙坑与小场地')
loc(*F)
box(-16.57,-62.64,5.475,3.391,8.91,.051,'pale')
box(-16.57,-62.64,5.520,3.12,8.61,.019,'sand')
# Keep the original number and order of random draws for unrelated greenery.
for j in range(69):
 x,z=rng(-1.413,1.413),rng(-3.88,3.88)
 ell(-16.57+x,-62.64+z,5.535,.091,.069,.009,'standTimber',5,3)
box(-16.57,-57.244,5.478,2.061,.202,.013,'snow')
loc(0,0)
def basket(x,z,h,ang,outside=True):
 old=T;u,v=pt(x,z);loc(u,v,old[2]+ang)
 m='teal' if outside else 'green5'
 box(0,0,h,1.39,1.5,.36,m)
 beam((0,0,h+.24),(0,0,h+2.82),.103,m)
 beam((0,.63,h+.33),(0,-.36,h+2.71),.054,m)
 beam((0,0,h+2.71),(0,-1.8,h+3.32),.082,m)
 box(0,-1.81,h+2.94,1.81,.06,1.13,'lite')
 for X in [-.89,.89]:box(X,-1.863,h+2.94,.045,.05,1.13,'snow')
 for Y in [2.94,4.04]:box(0,-1.863,h+Y,1.82,.05,.044,'snow')
 rim(circle(0,-2.11,.245,20),h+3.05,.037,.039,'red')
 for i in range(10):
  a=2*pi*i/10;beam((.235*cos(a),-2.11+.235*sin(a),h+3.05),(.144*cos(a+.42),-2.11+.144*sin(a+.42),h+2.69),.009,'snow',4)
 loc(*old)

loc(*F)
basket(-10.1,-66.41,5.479,pi)
basket(-10.1,-58.67,5.479,0)
loc(0,0)
group('26  屋顶网球 · 青绿风挡')
rim(rect(33.25,-16,33.48,17.45),C+.13,.039,1.24,'meshgreen')
for i in range(8):rim(rect(33.25,-16,33.48,17.45),C+1.43+i*.11,.022,.04,'teal')


# 2022 宣传片 00:08–00:18，02:08–02:10
group('27  主楼圆弧外廊 · 庭院显示屏与雨篷')
# The semicircular stacked balcony is layered over the east return, with
# exposed crossbeams, a thin drip edge and a powder-coated railing.
balcony=[(44.8,-49.805)]+arc(58.86,-56.215,6.41,pi/2,0,28)+[(65.27,-59.01)]
balconyInset=[(44.8,-50.047)]+arc(58.86,-56.215,6.168,pi/2,0,28)+[(65.028,-59.01)]
balconySolid=[(44.8,-53.259),(63.851,-53.259),(63.851,-59.01)]+balconyInset[::-1]
for j in range(1,6):
 y=4*j+1.240
 prism(balconySolid,y-.306,.551,'archSoffit')
 arch_sweep(balcony,balconyInset,[y-.334]*len(balcony),[y+1.079]*len(balcony),'archClad')
 arch_sweep(balcony,balconyInset,[y+1.079]*len(balcony),[y+1.126]*len(balcony),'snow')
 for a,b in zip(balcony,balcony[1:]):arch_bal(a,b,y+1.126,.276,.145)
 arch_guard((44.91,-53.08),(44.91,-49.937),y+.245,body=.834,head=.276)
 arch_guard((63.92,-58.90),(65.145,-58.90),y+.245,body=.834,head=.276)
 for x in [45.11,49.796,54.502,58.779]:
  box(x,-51.534,y-.55,.312,3.397,.25,'archSoffit')
 for angle in [.372,1.129]:
  bar((58.87+2.1*cos(angle),-56.218+2.1*sin(angle)),(58.87+6.144*cos(angle),-56.218+6.144*sin(angle)),y-.556,.334,.264,'archSoffit')
for z in [-62.19,-65.237]:
 box(64.37,z,.155,1.282,.883,21.66,'archClad')
box(64.347,-61.992,.168,1.42,5.985,21.55,'archClad')
box(65.062,-64.42,.44,.054,.412,19.04,'archGlass')
arch_vertical('为时创新',65.072,-60.753,14.22,.89,'archRail')
arch_vertical('人尽其才',65.072,-62.118,11.47,.89,'archRail')
box(54.75,-49.763,5.453,8.6,.27,4.447,'archFrame')
box(54.75,-49.606,5.653,8.24,.072,4.046,'archSign')
titles.append(('高新三初',(54.75,49.546,7.776),0,1.058,'snow'))
# Tall lobby glazing and a sheltered stair/ramp pair. The canopy returns
# flush to the building rather than stopping short of the entry wall.
# LO8 | Daylit garden entrance. World plan X/Z, absolute Y. The exposed
# edges of the second storey are guarded on all THREE sides of the notch.
def lo8Build():
 L,R,Z,T=LO8CUT
 y=.588;deck=5.485;top=9.167;g=-53.323;owner=section
 loc(0,0)
 def col(x,z,w,d,bot,hi,base=1.185):
  box(x,z,bot,w,d,hi-bot,'snow')
  box(x,z,bot,w+.021,d+.021,.106,'archReveal')
  box(x,z,bot+.106,w+.018,d+.018,base-.106,'lo8Dado')
  box(x,z,bot+base,w+.024,d+.024,.021,'lo8Steel')
 def win(a,b,y0,y1,grid,rows):
  # One sheet per bay, rather than two overlapping glass volumes.
  arch_plane((a,g),(b,g),y0,y1-y0,'classTransom')
  for j in range(grid+1):
   x=a+(b-a)*j/grid
   box(x,g,y0,.084 if j in (0,grid) else .058,.116,y1-y0,'lo8Black')
  for k in [y0,*rows,y1-.068]:
   box((a+b)/2,g,k,b-a,.128,.069,'lo8Black')
 def text(txt,x,z,Y,sz,mat='sc8Letter',ang=pi):
  titles.append((txt,(x,-z,Y),ang,sz,mat))
 def exitmark(x,z,Y):
  box(x,z,Y-.087,.438,.036,.174,'lo8Black')
  box(x,z-.021,Y-.075,.402,.009,.15,'board')
  text('安全出口',x,z-.032,Y,.083,'hallGreen')
 group('LO8 · 05 花园侧通高钢窗与白色柱廊')
 # Shared piers through both levels, deep punched reveals and a real beam.
 for x,w in [(L+.137,.283),(26.417,.716),(35.643,.716),(R-.137,.283)]:col(x,-53.361,w,.752,y-.008,top)
 for a,b,n in [(L+.251,26.102,3),(35.958,R-.251,4)]:
  box((a+b)/2,-53.337,.58,b-a,.679,.233,'archClad')
  box((a+b)/2,-53.373,.812,b-a,.765,.041,'hallStone')
  win(a,b,.85,3.569,n,[1.441,2.872])
  # Small black opening casements with offset latch, visible from inside.
  for j in range(n):
   cx=a+(j+.5)*(b-a)/n;w=(b-a)/n-.104
   for t in [-1,1]:box(cx+t*w/2,g-.052,1.511,.031,.061,1.362,'lo8Black')
   for k in [1.513,2.831]:box(cx,g-.052,k,w,.063,.034,'lo8Black')
   box(cx+.5*w-.047,g-.112,2.011,.021,.059,.151,'lo8Steel')
 for a,b,n in [(L+.251,26.102,3),(26.741,35.319,7),(35.958,R-.251,4)]:
  box((a+b)/2,-53.337,3.567,b-a,.663,.738,'snow')
  box((a+b)/2,-53.337,4.301,b-a,.73,.042,'hallStone')
  win(a,b,4.342,8.779,n,[5.862,7.311])
  box((a+b)/2,-53.337,8.775,b-a,.683,.392,'snow')
 group('LO8 · 06 主门 · 六扇开启玻璃门与高侧窗')
 # Retain all three original centre lines, including the west ramp route.
 for x in [26.803,29.657,32.403,35.257]:
  box(x,g,y,.106,.171,2.982,'lo8Black')
 box(31.03,g,2.952,8.471,.182,.103,'lo8Black')
 for a,b in [(26.803,29.657),(29.657,32.403),(32.403,35.257)]:
  centre=(a+b)/2
  win(a,b,3.05,3.572,2,[])
  for side in [-1,1]:
   # Small fixed sidelights between each pair of open leaves. The leaf is
   # parked 82 degrees inwards, showing both its black edge and the silver pull.
   u=centre+side*1.11;edge=a if side<0 else b
   win(min(u,edge),max(u,edge),y,2.968,1,[1.346])
   hinge=(u,g-.069);tip=(u-side*.143,g-1.130)
   dirX,dirZ,wd=arch_basis(hinge,tip)
   def doorpt(s,d=0):return arch_edge(hinge,tip,s,d)
   for p0 in [hinge,tip]:
    box(*p0,y+.015,.068,.068,2.297,'lo8Black')
   for height,deep in [(y+.018,.098),(2.813,.089)]:
    bar(hinge,tip,height,.081,deep,'lo8Black')
   arch_plane(hinge,tip,y+.082,2.17,'classTransom')
   for Y,H,mat in [(1.608,.084,'ivory'),(1.702,.016,'sc8Gold'),(1.58,.01,'ivory')]:
    bar(doorpt(.035),doorpt(wd-.035),Y,.007,H,mat)
   for k in range(4):
    u0=.109+.207*k
    bar(doorpt(u0),doorpt(u0+.075),1.627,.011,.043,'sc8Gold')
   for hand in [-1,1]:
    v=wd-.135
    P=doorpt(v,.083*hand)
    cyl(*P,1.165,.016,.876,'lo8Steel',10)
    for h0 in [1.244,1.961]:
     beam((*doorpt(v,0.),h0),(*P,h0),.014,'lo8Steel',7)
   for Y in [.826,1.955,2.583]:cyl(*hinge,Y,.043,.113,'lo8Steel',9)
  # Segmented overhead air curtains, slot grille, end caps and exit lights.
  box(centre,-53.766,3.63,2.557,.268,.213,'snow')
  box(centre,-53.891,3.665,2.394,.037,.124,'lo8Dado')
  for k in range(5):box(centre,-53.912,3.671+.026*k,2.393,.016,.011,'archReveal')
  box(centre,-53.814,3.617,2.351,.107,.021,'archReveal')
  for s in [-1,1]:box(centre+s*1.21,-53.78,3.622,.041,.265,.209,'hallStone')
  exitmark(centre,-53.688,4.027)
 group('LO8 · 07 二楼挑空回廊 · 立杆、扶手与蓝色楼面')
 # The walking strip turns around both ends of the notch.  No floor skin,
 # corridor light, or false line remains above the entrance on the open side.
 box(31.95,-57.161,deck+.0003,20.606,1.682,.0051,'lo8Blue')
 box(31.95,-58.036,deck+.0005,20.606,.071,.0047,'lo8Steel')
 box(31.95,-59.347,deck+.0003,20.606,2.548,.0044,'hallStone')
 for x in [22.225,26.417,35.643,41.675]:
  col(x,-56.366,.314,.359,y,top)
  box(x,-56.366,deck,.338,.383,1.173,'lo8Dado')
  box(x,-56.366,deck+.003,.342,.389,.112,'archReveal')
  box(x,-56.366,deck+1.173,.346,.391,.021,'lo8Steel')
 def guard(a,b):
  dx,dz,length=arch_basis(a,b)
  bar(a,b,deck+.002,.104,.112,'archReveal')
  bar(a,b,deck+.105,.092,.028,'lo8Steel')
  count=round(length/.119)
  for j in range(count+1):
   xx,zz=arch_edge(a,b,j*length/count)
   if j%10==0:
    cyl(xx,zz,deck+.122,.023,1.004,'lo8Steel',8)
    cyl(xx,zz,deck+.122,.047,.029,'lo8Steel',10)
   else:box(xx,zz,deck+.125,.022,.022,.859,'lo8Steel')
  for dy,radius in [(.982,.022),(1.122,.032)]:beam((*a,deck+dy),(*b,deck+dy),radius,'lo8Steel',10)
 guard((22.175,-56.404),(41.725,-56.404))
 for x in [22.175,41.725]:guard((x,-56.404),(x,-53.343))
 box(31.95,-56.377,5.091,19.427,.207,.325,'snow')
 box(31.95,-56.257,5.386,19.427,.063,.076,'lo8Steel')
 box(31.95,-56.376,8.545,19.509,.432,.622,'snow')
 box(31.95,-56.129,8.526,19.509,.091,.065,'archSoffit')
 # White reveals under the gallery, dark shadow breaks, recessed pin lights.
 group('LO8 · 08 二楼吊顶设备带与走道照明')
 box(31.95,-54.82,8.997,19.403,3.067,.171,'snow')
 for i in range(8):
  x=23.52+i*2.403
  cyl(x,-54.918,8.971,.092,.028,'lo8Steel',14)
  cyl(x,-54.918,8.966,.068,.011,'lamp',14)
 box(32.3,-58.666,9.029,21.29,4.151,.138,'snow')
 # Painted service trays and pipe brackets along the wall, above the clear
 # corridor. Thin dark breaks between segments keep this legible at eye level.
 for k in range(3):
  z=-60.32+.262*k
  box(32.3,z,8.724,21.28,.199,.151,'snow')
  box(32.3,z-.091,8.716,21.28,.033,.029,'lo8Steel')
 for z in [-59.414,-59.27]:beam((21.686,z,8.841),(42.929,z,8.841),.041,'hallStone',9)
 for i in range(8):
  x=21.966+2.962*i
  for z in [-60.49,-59.148]:cyl(x,z,8.647,.012,.395,'lo8Steel',7)
  box(x,-59.818,8.627,.056,1.396,.047,'lo8Steel')
 for i in range(7):
  x=23.30+i*2.993
  box(x,-58.01,8.978,1.432,.204,.059,'lo8Steel')
  box(x,-58.01,8.96,1.392,.169,.019,'lamp')
  cyl(x+.878,-57.265,9.007,.059,.028,'lo8Steel',10)
  cyl(x+.878,-57.265,8.997,.045,.013,'lamp',10)
 # Flush red hose cabinet and small floor-level guide in the service wall.
 x=31.402;z=-60.621
 box(x,z,deck+.159,1.068,.161,1.808,'lo8Steel')
 for i in range(2):
  yy=deck+.198+i*.865
  box(x,z+.089,yy,.989,.027,.831,'sc8Red')
  box(x,z+.107,yy+.077,.824,.017,.632,'bookBurgundy')
  box(x+.376,z+.121,yy+.283,.032,.036,.186,'lo8Steel')
 text('消 火 栓',x,z+.134,deck+1.452,.117,'sc8Letter',0)
 for x in [24.16,38.809]:
  box(x,-60.666,deck+.347,.397,.053,.141,'lo8Black')
  box(x,-60.636,deck+.361,.374,.011,.113,'board')
  text('安全出口',x,-60.622,deck+.418,.071,'hallGreen',0)
 loc(0,0);group(owner)
lo8Build()
box(31.03,-51.542,3.524,12.613,3.992,.39,'archFrame')
box(31.03,-51.539,3.921,12.648,4.043,.047,'archRail')
box(31.03,-49.659,3.445,12.661,.134,.26,'archFrame')
for xx in [25.222,36.856]:
 box(xx,-49.9,.149,.226,.293,3.519,'archFrame')
 box(xx,-49.9,.155,.299,.354,.201,'archReveal')
box(31.02,-52.201,2.918,10.679,.305,.626,'archLED')
titles.append(('为时创新　人尽其才',(31.02,52.024,3.249),0,.422,'red'))
# Actual open leaves and transoms are one storey-spanning assembly (LO8).
box(30.998,-52.181,.143,10.132,1.73,.437,'archStone')
for j in range(3):
 z=-50.537-.345*j
 box(31.01,z,.147,9.816,.35,.144*(j+1),'archPaving')
 box(31.01,z+.023,.261+.144*j,9.846,.383,.038,'archStone')
box(25.623,-52.163,.14,.707,1.737,.441,'archStone')
# Side ramp in the same sloped plane as its handrails.
arch_sweep([(21.11,-51.06),(26.03,-51.06)],[(21.11,-52.526),(26.03,-52.526)],[.148,.148],[.226,.58],'archStone')
for z in [-51.081,-52.479]:
 for j in range(6):cyl(21.15+4.846*j/5,z,.184+.348*j/5,.022,.956,'archRail',8)
 for h in [.589,1.137]:beam((21.15,z,h),(25.991,z,h+.347),.023,'archRail',7)
# Bind the original lending bay label to a real lintel.
box(15.2,-52.404,.146,9.065,1.041,.159,'archReveal')
box(15.2,-52.303,2.533,9.052,1.106,.429,'archClad')
# Replaced by the connected 1F and 2F galleries, see AT8.
group('29  活动平台 · 双跑曲线步梯与休息坪')
# Side elevation from the stair photos and the 00:07 aerial frame. Plane
# tread width 0.412 m, two flights of 16 with an intermediate 1.95 m landing.
# The two guard faces and soffit are lofted through the same station points.
stairTop=5.455;stairBase=.327;rise=(stairTop-stairBase)/32
startX=13.291;lastX=-2.224;run=.423;landing=(startX-lastX)-32*run
def arch_stair_centre(x):
 u=(startX-x)/(startX-lastX)
 return -31+.728*sin(pi*u)**2-.087*sin(2*pi*u)
def stairbound(x,d):return (x,arch_stair_centre(x)+d)
stages=[(startX,stairBase)];x=startX
for step in range(32):
 x-=run;stages.append((x,stairBase+(step+1)*rise))
 if step==15:
  x-=landing;stages.append((x,stairBase+(step+1)*rise))
for i,((x,h0),(u,h1)) in enumerate(zip(stages,stages[1:])):
 p=[stairbound(x,-2.012),stairbound(x,2.012),stairbound(u,2.012),stairbound(u,-2.012)]
 prism(p,max(.143,h0-.344),h1-.046-max(.143,h0-.344),'archSoffit')
 prism(p,h1-.046,.046,'archStone')
 if h1>h0:
  bar(stairbound(x-.017,-1.97),stairbound(x-.017,1.97),h1-.058,.072,.058,'pale')
  bar(stairbound(x-.088,-1.97),stairbound(x-.088,1.97),h1-.002,.031,.005,'archReveal')
# Landing returns close against the circular platform without projecting
# through its opening. The first tread is not covered by a grass tuft.
box(-2.731,-31,4.813,1.092,4.186,.636,'archStone')
for s in [-1,1]:
 A=[stairbound(x,s*2.105) for x,h in stages];B=[stairbound(x,s*1.894) for x,h in stages]
 hi=[h+.912 for x,h in stages];lo=[max(.145,h-.577) for x,h in stages]
 arch_sweep(A,B,lo,hi,'archClad')
 arch_sweep(A,B,hi,[h+.046 for h in hi],'snow')
 for j,((x,h),(u,k)) in enumerate(zip(stages,stages[1:])):
  beam((*stairbound(x,s*1.853),h+1.023),(*stairbound(u,s*1.853),k+1.023),.029,'archRail',8)
  if j%2==0 or j==17:
   p=stairbound(x,s*1.891)
   beam((*p,h+.899),(*stairbound(x,s*1.853),h+1.034),.023,'archRail',6)
 p=stairbound(lastX,s*2.007);v=arcp(s*.406)
 bar(p,v,4.863,.213,1.484,'archClad');bar(p,v,6.347,.23,.053,'snow')
 beam((*stairbound(lastX,s*1.853),6.48),(*v,6.451),.031,'archRail',8)
A=[stairbound(x,2.022) for x,h in stages];B=[stairbound(x,-2.022) for x,h in stages]
arch_sweep(A,B,[max(.14,h-.548) for x,h in stages],[max(.171,h-.246) for x,h in stages],'archSoffit')
for j in [8,16,24,31]:
 x,h=stages[j];z=arch_stair_centre(x)
 arch_col(x,z,h-.403,.246)
 box(x,z,h-.703,.501,3.775,.306,'archSoffit')
# Real horizontal landing and matching granite return. Footing touches the
# garden route on one side, while the upper path laps onto the rotunda.
prism([(13.283,-33.105),(13.283,-28.895),(14.84,-29.408),(14.84,-32.592)],.142,.18,'archPaving')
# Contact recesses and small paired strip lights under the upper treads.
for j in [18,23,29]:
 x,h=stages[j]
 for s in [-1,1]:
  z=arch_stair_centre(x)+1.52*s
  box(x,z,h-.586,.129,.454,.043,'archRail')
  box(x,z,h-.597,.086,.389,.015,'lamp')
# The canopy board in front of the gym approach bears on the longer bridge.
box(-4.384,-42.575,4.816,.179,5.235,1.336,'archClad')
titles.append(('博 慧 楼',(-4.277,42.575,5.637),pi/2,.65,'archSign'))
titles.append(('BO HUI BUILDING',(-4.277,42.575,5.129),pi/2,.219,'archSign'))


# 运动会照片与体育艺术节：校正实拍冲刺道次和终点位置
# Sprint finish opposite the southwest stair, start at the far side of the
# canopy. Painted numbers are scaled to their lane, not raised 3-D blocks.
group('30  田径场 · 直道道次和短起点线')
loc(*F)
def runDigit(x,z,d,dir=1):
 S=[((-.173,-.352),(.173,-.352)),((.173,-.352),(.173,0)),((.173,0),(.173,.352)),((.173,.352),(-.173,.352)),((-.173,.352),(-.173,0)),((-.173,0),(-.173,-.352)),((-.173,0),(.173,0))]
 parts=['','12','01643','01623','5612','05623','056234'][d]
 for j in parts:
  a,b=S[int(j)];spLine((x+dir*a[0],z+dir*a[1]),(x+dir*b[0],z+dir*b[1]),trackY+.005,.084)
for j in range(6):
 x=-20.57-1.10*j
 for z in [20.24,-63.18]:runDigit(x,z,j+1,-1)
 for z in (-59.04,-39.04,-19.04,.96):
  spLine((x-.503,z),(x-.503,z+.361),trackY+.006,.051,'sportGold')
for z in [20.91,-64.06]:spLine((-26.65,z),(-19.985,z),trackY+.0055,.070)
for j in range(4):
 x=20.57+1.10*j
 for z in [-23.66,-13.66,-3.66,6.34,16.34]:spLine((x-.49,z),(x-.49,z+.362),trackY+.005,.052,'sportGold')
 den=20.02+1.1*j;theta=-.021-.239*j
 spLine((den*cos(theta),-25.5+den*sin(theta)),((den+1.1)*cos(theta),-25.5+(den+1.1)*sin(theta)),trackY+.005,.053)
# Preserve V5 RNG outside the sporting grounds; no unsourced event flowers.
for i in range(24):
 for t in range(3):
  rng(-.13,.13);rng(-.13,.13);pick(['clay','red','led'])
loc(0,0)
group('31  一楼阅读角 · 自助书柜')
for x in [12.2,15.2,18.2]:
 box(x,-52.45,.23,2.94,.92,2.35,'snow')
 box(x,-51.94,.39,2.67,.12,1.97,'glass')
 for i in range(5):
  box(x,-51.866,.46+i*.38,2.62,.12,.046,'pale')
  for j in range(11):
   box(x+(j-5)*.219,-51.832,.51+i*.38,.188,.06,rng(.19,.314),pick(['wood2','yellow','teal','blue','clay','concrete']))
 box(x+.04,-51.757,1.13,.57,.086,.76,'dark')
 box(x+.04,-51.698,1.25,.48,.07,.53,'lite')
titles.append(('自助借阅',(15.2,51.77,2.739),0,.36,'steel'))
seat(23.5,-50.318)
for x in [39.5,46.5]:
 seat(x,-51.4)
for x in [9.65,19.35,39.75,49.9]:arch_lamp(x,-49.26,.16,1)
for x,z in [(8,-23.2),(50,-29.3),(53.5,-43.5),(3,-36.2),(31,-44.46),(13,-43.3),(38,-41.3)]:
 for k in range(8):
  a=pi*k/4;bush(x+.83*cos(a),z+.73*sin(a),.34,.56)
 cyl(x,z,.27,.48,.46,'wood',12)
 for i in range(10):ell(x+rng(-.45,.45),z+rng(-.44,.44),.93,.188,.19,.17,pick(['yellow','clay','red']),6,3)

# A single mesh in the campus frame. From the sunken plaza, a five-metre
# opening runs below the garden to the field. The tunnel is sheared where
# it meets the rotated east retaining wall: no steps or opposing faces.
loc(0,0)
group('TW8 · B1 中庭至体育区 · 采光连廊')
tA,tB=fside8(1.08),fside8(6.12)
tplan=[(9.65,1.08),tA,tB,(9.65,6.12)]
plate8(tplan,B8,'b8Pave')
for z,(x,w),side in [(1.08,tA,1),(6.12,tB,-1)]:
 a,b=(x,z),(9.65,z)
 for yy,hh,w0,mat in [(B8,.169,.19,'b8Sill'),(B8+.169,.89,.173,'b8Aqua'),(B8+1.059,.053,.181,'b8Ink'),(B8+1.112,2.667,.148,'b8Wall')]:
  bar(a,b,yy,w0,hh,mat)
 for i in range(1,9):
  xx=x+(9.65-x)*i/9
  box(xx,z+side*.08,B8+1.111,.011,.022,2.614,'archSoffit')
 for x0 in [-6.87,-2.49,1.87,6.14]:
  box(x0,z+side*.152,B8,.268,.323,3.796,'archClad')
  box(x0,z+side*.32,B8+.289,.047,.037,.764,'b8Glow')
 for zz in [z+.38*side,z+.47*side]:
  bar(fside8(zz),(9.65,zz),B8+.0003,.042,.003,'b8Sill')
# Aligned with the court paving. Subtle breaks in the terrazzo guide both
# directions without unintentionally painting a line through the steps.
for sg in [-1,1]:
 z=3.60+sg*1.68
 bar(fside8(z),(9.65,z),B8+.0004,.081,.0026,'b8Sill')
 box(.121,z,-.324,18.934,.129,.141,'b8Silver')
 box(.121,z,-.333,18.907,.067,.013,'b8Glow')
for x in [-7.82,-4.08,-.28,3.49,7.27]:
 box(x,3.6,-.423,.234,4.954,.24,'archSoffit')
 strip8(x,3.6,-.427,.15,1.693)
 for s in [-1,1]:
  cyl(x,3.6+s*1.431,B8,.078,.004,'b8Glow',16)
# A sequence of flush competition-colour wall panels, with a continuous cap.
for i,(xx,c0,label) in enumerate([(-4.736,'b8Blue','游泳馆'),(-.31,'b8Jade','体育操场'),(4.024,'b8Bay','下沉中庭')]):
 z=1.191
 box(xx,z,B8+.944,3.349,.092,1.761,c0)
 for k in [-1,1]:box(xx+1.596*k,z+.053,B8+1.057,.023,.021,1.556,'b8White')
 titles.append((label,(xx,-z-.079,B8+1.907),0,.416,'b8White'))
 for j in range(7):box(xx-.689+j*.227,z+.055,B8+1.315,.166,.027,.039,'b8White')
for x,a,msg in [(7.57,-pi/2,'下沉中庭   /   教学楼'),(-6.98,pi/2,'体育操场   /   游泳馆')]:
 hang8(x,3.6,-1.069,a,3.917,msg,-.196,'b8Ink',.249)
# Upper approach. Portal in the north-east curved end, between the two
# dining rooms, is on the ground, not on the 2F running lanes.
loc(*F)
group('BA8 · 1F 体育区下行梯 · 图6入口')
stairs8((24.30,-32),(13.79,-32),4.46,.15,B8,openSide=True)
for j,u in enumerate([-1,1]):
 z=-32+u*2.23
 box(24.447,z,.139,.653,.403,4.75,'archClad')
 box(24.799,z,.17,.061,.294,3.39,'b8Ink')
 box(24.84,z,1.095,.029,.116,1.38,'b8Glow')
 # A solid retaining side only at the top. Below, the rail overlooks
 # the full height of the semi-open warm-up area.
 for x in [14.39,16.25,18.27,20.03,21.99,23.916]:
  y=.15-(24.3-x)*.39
  box(x,z,y+.08,.082,.112,.944,'archRail')
 for x in [17.0,21.72]:
  box(x,z,B8,.24,.21,8.83,'archClad')
  box(x,z,B8+.079,.263,.24,1.11,'b8Jade')
  box(x,z,B8+1.19,.263,.24,.075,'b8Ink')
 # Floor-level piers and reveals sit outside both clear paths.
 qx=math.sqrt(25.65**2-(z+25.5)**2)
 bar((24.358,z),(qx,z),.149,.21,4.69,'archClad')
box(24.464,-32,3.279,.539,4.526,1.612,'archClad')
box(24.742,-32,3.202,.164,4.31,.761,'b8Bay')
direction8(24.828,-32,3.583,pi/2,4.29,'B1   体育操场   /   游泳馆','b8Bay',.283,'b8Gold',.712)
box(25.107,-32,4.022,1.449,5.277,.143,'archClad')
box(25.12,-32,4.164,1.488,5.307,.041,'archRail')
for z in [-33.364,-32.,-30.636]:cyl(25.16,z,3.997,.108,.03,'b8Glow',16)
for k in range(3):box(24.74+.083*k,-32,.15,.039,4.029,.006,'b8Gold')
for x in [15.974,19.323,22.682]:strip8(x,-32,4.875,.202,2.039)
# The long curved panels on both ends of the pitch are hollow. Skip the
# same entrance in *every* mullion and sill layer.
group('BA8 · 架空层弧形分格 · 开口、格栅与通廊')
for z0,angles in [(-25.5,[(pi,2*pi-math.asin(8.73/25.65)),(2*pi-math.asin(4.27/25.65),2*pi)]),(25.5,[(0,pi)])]:
 for a0,a1 in angles:
  n=math.ceil((a1-a0)*25.65/2.998)
  pts=arc(0,z0,25.65,a0,a1,n)
  for j,(a,b) in enumerate(zip(pts,pts[1:])):
   m='archGlass' if z0<0 else ('glassE' if j%3 else 'glassG')
   bar(a,b,.145,.132,4.726,m)
   bar(a,b,.167,.19,.235,'archReveal')
   for y in [1.087,3.766,4.651]:bar(a,b,y,.173,.061,'archFrame')
   cyl(*a,.15,.129,4.725,'concrete',12)
   cyl(*a,.15,.146,.208,'archReveal',12)
# Window into the undercroft between the pool stair and sports entrance.
# The open west face continues *under* the grandstand. Open-air hedge
# and an outside lightwell sit behind the columns rather than a painted sky.
for z0,z1 in [(-25.5,-22.84),(9.51,25.5)]:panel8((-25.65,z0),(-25.65,z1),.15,4.89,2.59,'archGlass')
# The B1 openings are full spans. Only the deck's load piers touch the ground.
for i in range(5):
 z=-22.84+i*32.35/4
 box(-25.65,z,B8,.447,.49,4.89-B8,'archClad')
 box(-25.65,z,B8,.47,.508,1.293,'bhDado')
 box(-25.65,z,B8,.481,.52,.116,'bhBase')
# Pool entry at grade: stairs turn into a lower promenade, rather than a
# teleporter. One can instead turn north on B1 and return via the other door.
group('BA8 · 游泳馆1F门庭与下降楼梯')
plate8(ex8(20.594,25.58,14.603,20.09),.15,'archStone',(),.291,'archClad','snow')
stairs8((22.53,14.603),(22.53,4.093),3.794,.15,B8,openSide=True)
for x in [20.633,24.427]:
 arch_guard((x,14.626),(x,20.002 if x<22 else 18.066),.15,body=.672,head=.38) if x<22 else None
 bar((x,4.113),(x,14.598),B8,.139,.077,'archReveal')
bar((20.633,20.004),(25.628,20.004),.15,.174,.737,'archClad')
arch_bal((20.633,20.004),(25.628,20.004),.87,.378,.139)
arch_guard((24.449,14.712),(25.723,13.947),.15,body=.724,head=.358)
for z in [13.941,18.06]:
 box(25.648,z,.141,.45,.276,4.749,'archClad')
 box(25.886,z,.164,.035,.127,2.933,'b8Ink')
 box(25.914,z,1.183,.025,.051,1.021,'b8Glow')
box(25.595,16,3.023,.364,4.333,1.859,'archReveal')
direction8(25.848,16,3.448,pi/2,4.345,'游泳馆    /    B1','b8Bay',.341,'b8Aqua',.856)
box(25.888,16,3.923,1.593,4.848,.133,'archClad')
box(25.901,16,4.049,1.609,4.914,.033,'archRail')
for z in [14.71,16,17.29]:cyl(26.42,z,3.894,.079,.031,'b8Glow',16)
for z in [14.934,15.023,15.112]:box(22.512,z,.151,3.532,.043,.004,'b8Gold')
box(20.619,17.063,.156,.144,4.812,4.719,'b8Wall')
direction8(20.708,16.536,1.938,pi/2,2.77,'B1    沿梯下行','b8Bay',.279,arrow=1)
for z in [6.05,10.69,14.11,17.74]:strip8(22.484,z,4.883,1.845,.221)
# Carefully leave the sightline into each dining entrance unobstructed.
loc(0,0)
group('AT8 · 门前树池、遮阴庭院和地面指示')
bed8(*field8(32.78,-23.71),.15,5.178,2.767,pi/2+.36,.74)
bed8(-14.896,-20.87,.15,4.986,2.509,pi/2+.3,.697)
bed8(5.671,24.99,.15,5.45,2.49,pi/2,.8)
bed8(5.293,36.36,.15,6.158,2.621,pi/2,.771)
bed8(3.914,3.833,.15,6.431,2.13,.068,.719)
bed8(4.07,14.505,.15,5.132,1.974,.098,.686)
for x,z,a,w,msg in [(1.273,6.963,pi,'2.38','下沉中庭    B1'),(-4.2,-18.89,pi,'3.51','食堂  /  体育区')]:
 w=float(w)
 for u in [-1,1]:box(x+u*(w/2-.25),z,.15,.075,.106,1.833,'archRail')
 direction8(x,z,1.669,a,w,msg,'b8Ink',.235)

# GD8 — two different bridges: an existing 2F link and a low garden arch.
# This infill only occupies the west side of the south teaching wing (x < 12).
def garden8():
 old=T;oldGroup=section;state=vr7.getstate();vr7.seed(82061)
 rd=random.Random(61038)
 loc(0,0)
 group('GD8A · 南楼西径与桥下汀步')
 # One continuous paving strip. Neither the patio junction nor the spur
 # from the pool has a kerb across the walking line. The tree beds stay put.
 rows=[(13.13,7.31,9.54),(16.04,7.31,9.72),(20.31,7.31,9.72),
       (22.21,7.31,9.72),(26.54,7.10,9.64),(28.19,6.96,9.30),
       (29.08,6.96,9.30),(32.29,6.96,9.30),(33.60,6.96,9.30),
       (35.30,7.09,9.72),(40.23,7.48,10.08),(43.82,8.19,10.82)]
 for (z,a,b),(v,c,d) in zip(rows,rows[1:]):
  hquad8([(a,z),(b,z),(d,v),(c,v)],.178,'lane')
  # Continuous small vertical returns close the pavement over the .15 slab.
  for x,u,sign in ((a,c,-1),(b,d,1)):
   if sign<0 and z in (20.31,29.08):continue
   bar((x,z),(u,v),.145,.073,.047,'archStone')
   bar((x+.053*sign,z),(u+.053*sign,v),.147,.017,.034,'archReveal')
 for z,a,b in (rows[0],rows[-1]):
  bar((a,z),(b,z),.147,.074,.035,'archStone')
 # Pool threshold is west of the start of this apron; no overlay in its slot.
 for p in ([(.28,20.31),(7.31,20.31),(7.31,22.21),(.28,22.21)],
           [(1.94,29.08),(6.96,29.08),(6.96,32.29),(2.45,32.29)]):
  hquad8(p,.178,'lane')
  for a,b in [(p[0],p[1]),(p[2],p[3]),(p[3],p[0])]:bar(a,b,.145,.071,.045,'archStone')
 # Light pavers on the near side of the transverse walk, and a short drain.
 box(2.32,23.83,.147,3.90,3.15,.026,'pale')
 for j in range(6):
  for k in range(4):
   box(.861+k*.971,22.529+j*.521,.168,.962,.513,.016,'archStone' if (k+2*j)%7 else 'stone')
 box(2.48,22.409,.184,.773,.203,.012,'archReveal')
 for i in range(16):box(2.129+.0468*i,22.409,.196,.016,.189,.005,'steel')
 # Leave a clear strip between the northern tree island and the last sett.
 lawn=roundrect(3.87,18.383,6.58,3.705,.523,7)
 prism(lawn,.146,.059,'grass')
 for i in range(7):
  z=20.005-.533*i
  prism(roundrect(3.978,z,1.143,.427,.027,3),.19,.045,'pale' if i%3 else 'archStone')
 # Jacket the two *existing* round supports. Derive the centres from the same
 # fence line and span division as arch_join; never invent a third pier.
 x0=fside8(18.9,26.05)[0]
 for i in (1,2):
  x=x0+(12.-x0)*i/3
  box(x,18.9,.175,.695,.713,4.435,'grey')
  box(x,18.9,.173,.739,.755,.238,'archReveal')
  box(x,18.9,4.554,.817,.842,.118,'concrete')
  for z in (18.535,19.265):box(x,z,.418,.587,.023,4.135,'concrete')
 for x,z in [(7.20,21.88),(6.974,27.998),(6.921,33.427)]:arch_lamp(x,z,.167,1)
 group('GD8D · 桥畔绿篱')
 for i in range(21):
  x=rd.choice([rd.uniform(.99,2.89),rd.uniform(5.17,6.56)])
  z=rd.choice([rd.uniform(16.94,17.81),rd.uniform(19.38,19.88)])
  shrub7(x,z,.203,rd.uniform(.28,.59),rd.randrange(4),9)
 # The only exterior door on this wall is further south at z=46.
 group('GD8C · 三色挑檐与凹圆灯槽')
 x0,x1=8.882,11.995;za=21.436;bay=3.11
 box((x0+x1)/2,za+bay*2,4.040,x1-x0,bay*4,.222,'archClad')
 box(x0+.018,za+bay*2,3.824,.122,bay*4+.046,.451,'archClad')
 box(x0+.054,za+bay*2,4.263,.23,bay*4+.05,.036,'archRail')
 for i in range(5):
  za0=za+i*bay
  box(10.471,za0,3.822,3.038,.105,.221,'archSoffit')
  box(11.811,za0,2.938,.186,.126,.935,'archRail')
  beam((11.811,za0,3.025),(10.83,za0,3.84),.065,'archRail',4)
 for i,col in enumerate(('archAmber','archGreen','archBlue','archBlue')):
  z=za+(i+.5)*bay;r=.625 if i!=3 else .842
  plate8(ex8(x0+.073,x1-.018,z-bay/2+.051,z+bay/2-.051),4.012,'archSoffit',
         [circle(10.403,z,r,36)],.126,'archFrame',col)
  cyl(10.403,z,4.013,r+.012,.022,'graphite',36)
  for u in (-1,1):
   cyl(9.393,z+u*1.087,3.867,.084,.027,'steel',14)
   cyl(9.393,z+u*1.087,3.861,.058,.011,'lamp',14)
 # Low freestanding display cases in front of the windows. Their little
 # paper-cut landscapes are geometry, with no photographs or student names.
 group('GD8C · 檐下展廊')
 for j,(z,label,accent) in enumerate(((22.762,'校园风光','archBlue'),(25.11,'阅读时光','archGreen'),(27.458,'校园运动','archBlue'),(30.72,'四季花园','archGreen'))):
  for u in (-1,1):
   if j==3: # hang from the canopy instead of planting posts in the water
    box(11.636,z+u*.82,2.132,.056,.051,1.812,'archRail')
   else:
    box(11.636,z+u*.82,.157,.103,.097,1.997,'archRail')
    box(11.636,z+u*.82,.15,.23,.198,.097,'concrete')
  box(11.632,z,.852,.131,2.175,1.288,'archSoffit')
  box(11.558,z,.917,.052,2.062,1.165,'b8Paper')
  box(11.516,z,1.871,.035,2.073,.203,'b8Gold')
  box(11.514,z-1.009,.901,.042,.109,1.19,accent)
  box(11.621,z,2.123,.259,2.21,.052,'archRail')
  titles.append((label,(11.479,-z,1.969),-pi/2,.142,'b8Ink'))
  # Landscape panel occupies the left leaf; two neat paper exhibits to its right.
  group('GD8D · 窗内图版')
  def picture(P,x,m):
   V=[vertex(x,z+u,h) for u,h in P]
   batch(m,V,[tuple(range(len(V)))])
  picture([(-.875,1.075),(.101,1.075),(.101,1.765),(-.875,1.765)],11.515,'bhSky')
  picture([(-.872,1.075),(.10,1.075),(.10,1.45),(-.08,1.55),(-.32,1.382),(-.56,1.601),(-.872,1.352)],11.505,'b8Bay')
  picture([(-.872,1.075),(.10,1.075),(.10,1.286),(-.187,1.429),(-.486,1.246),(-.872,1.382)],11.497,accent)
  picture(circle(-.19,1.601,.076,16),11.492,'b8Gold')
  if j==1:
   for side in (-1,1):
    P=[(-.385+side*u,h) for u,h in ((.009,1.18),(.307,1.248),(.307,1.473),(.012,1.403))]
    picture(P if side>0 else P[::-1],11.482,'b8Paper')
  elif j==2:
   for r,m in ((.174,'b8Paper'),(.149,'bhBase'),(.125,'b8Paper'),(.105,'archGreen')):
    picture([(-.39+1.61*u,1.355+h) for u,h in circle(0,0,r,20)],11.446+r*.16,m)
  for u in (.36,.755):
   box(11.515,z+u,1.559,.018,.318,.207,accent if u<.5 else 'b8Aqua')
   for k in range(4):box(11.515,z+u,1.419-.073*k,.018,.217 if k==3 else .312,.018,'archSoffit')
  group('GD8C · 檐下展廊')
 for z in (22.703,24.99,27.257):
  prism(roundrect(10.315,z,.547,1.19,.097,4),.148,.304,'concrete')
  prism(roundrect(10.315,z,.61,1.238,.094,4),.45,.071,'pale')
 # A separate, walkable white garden bridge. This is not a second high link.
 group('GD8W · 浅池与白石拱桥')
 cx,cz=10.596,30.771
 pool=roundrect(10.568,cz,2.306,3.69,.763,10)
 verge=roundrect(10.565,cz,2.44,4.97,.521,8)
 plate8(verge,.252,'grass2',[pool],.116,'archStone',None)
 prism(pool,.149,.024,'b8Dark')
 hquad8(pool,.227,'water')
 for sg in (-1,1):
  z=cz+sg*2.221
  prism(roundrect(cx-.213,z,1.794,.901,.077,5),.146,.122,'pale')
  box(cx,cz+sg*1.813,.151,1.359,.214,.132,'archSoffit')
  box(cx-.888,z,.156,.492,.657,.059,'archStone')
 def archY(t):return .268+.342*(1-t*t)
 def span(x,w,t0,t1,low,hi,m,n=26):
  ts=[t0+(t1-t0)*j/n for j in range(n+1)]
  A=[(x-w/2,cz+1.842*t) for t in ts];B=[(x+w/2,cz+1.842*t) for t in ts]
  arch_sweep(A,B,[archY(t)+low for t in ts],[archY(t)+hi for t in ts],m)
 span(cx,1.306,-1,1,-.154,-.031,'wall')
 span(cx,1.325,-1,1,-.032,0,'pale')
 for sg in (-1,1):
  x=cx+sg*.595
  span(x,.118,-1,1,-.007,.086,'snow')
  span(x,.087,-1,1,.212,.308,'wall')
  span(x,.118,-1,1,.418,.487,'snow')
  for j in range(7):
   t=j/3-1;y=archY(t);z=cz+1.842*t
   box(x,z,y-.031,.128,.132,.579,'snow')
   box(x,z,y+.528,.146,.143,.051,'pale')
   box(x,z,y+.579,.112,.109,.049,'snow')
   if j in (0,6):box(x,z,y,.177,.191,.148,'wall')
 for j in range(1,13):
  t=j/6.5-1
  box(cx,cz+t*1.842,archY(t)-.003,1.066,.009,.005,'archSoffit')
 # Irregular stones break the water line. Stone tops, rails and deck are solid;
 # emergent reeds, leaves and the single transparent water surface are not.
 def rock(x,z,a,b,h,m):
  n=8;off=rd.random()*pi;v=[];f=[]
  scale=[rd.uniform(.83,1.07) for _ in range(n)]
  for j,(k,y) in enumerate(((.84,.142),(1.,.23),(.68,.201+h))):
   for i,r in enumerate(scale):
    u=off+i*2*pi/n+.076*j
    v.append(vertex(x+a*r*k*cos(u)+.052*j*a,z-b*r*k*sin(u),y+rd.uniform(-.025,.025)))
  for j in range(2):
   for i in range(n):
    p=j*n+i;q=j*n+(i+1)%n
    f.extend([(p,q,q+n),(p,q+n,p+n)])
  f.extend([tuple(reversed(range(n))),tuple(range(2*n,3*n))])
  batch(m,v,f)
 for i in range(16):
  z=cz+rd.uniform(-1.51,1.51)
  x=rd.choice((rd.uniform(9.49,9.658),rd.uniform(11.492,11.646)))
  rock(x,z,rd.uniform(.117,.215),rd.uniform(.144,.309),rd.uniform(.10,.256),rd.choice(('granite','grey','archSoffit')))
 for x,z,a,b,h in ((9.692,29.351,.271,.327,.32),(9.576,31.957,.237,.339,.299),(11.473,32.134,.223,.292,.276)):
  rock(x,z,a,b,h,'granite')
 group('GD8D · 岸边菖蒲与细叶')
 for x,z in [(9.63,29.07),(9.54,29.872),(9.49,31.60),(9.64,32.38),(11.59,29.43),(11.63,30.616),(11.48,32.34)]:
  shrub7(x,z,.209,.425,rd.randrange(3),11)
  for j in range(9):
   a=rd.uniform(0,2*pi);l=rd.uniform(.19,.38)
   spray7(x+.044*cos(a),z+.044*sin(a),.204,a,l,.09,rd.uniform(.39,1.10),'bushCard2')
 for j in range(8):
  x=rd.uniform(9.67,9.97);z=rd.uniform(29.94,31.41)
  cyl(x,z,.228+.001*j,rd.uniform(.042,.088),.003,'green2',10)
 vr7.setstate(state);loc(*old);group(oldGroup)
garden8()

# GXSC 08 | two completely different sports levels: the 2F pitch and
# the open-sided B1 multi-sport court below it. F is the same rotation.
loc(*F)
group('BS8 · B1 体育区基坑与干区通道')
waterHall=ex8(-2.50,18.5,-3.5,29.5)
plate8(foot8,B8,'b8Pave',[waterHall],.255,'concrete','archSoffit')
# The stair and tunnel openings are part of the perimeter; do not place a
# retaining wall across a portal just because its plan coordinates intersect.
zA=(1.08-25+25.58*sin(.36))/cos(.36)
zB=(6.12-25+25.58*sin(.36))/cos(.36)
for j,(a,b) in enumerate(zip(foot8,foot8[1:]+foot8[:1])):
 P=[(a,b)]
 if j==13:
  # At the top of the outdoor stair the verge is road level (.020), not
  # the raised school slab (.150). Interrupt the wall capping at both rails.
  P=[(a,(-39.02,-22.84)),((-36.22,-22.84),b)]
  bar((-39.02,-22.84),(-36.22,-22.84),B8-.04,.144,.060-B8,'bhWall')
 if a[0]==b[0]==25.58:P=[(a,(25.58,zA)),((25.58,zB),b)]
 for a0,b0 in P:
  bar(a0,b0,B8-.043,.139,.173-B8,'b8Wall')
  bar(a0,b0,B8,.182,.19,'b8Sill')
  bar(a0,b0,B8+.192,.154,.968,'b8Aqua' if j in [0,1,4,5] else 'b8Entry')
  bar(a0,b0,B8+1.161,.187,.052,'b8Ink')
  n=max(1,round(hypot(b0[0]-a0[0],b0[1]-a0[1])/2.58))
  for k in range(1,n):
   box(*arch_lerp(a0,b0,k/n),B8+1.214,.036,.111,2.671,'archSoffit',-atan2(b0[1]-a0[1],b0[0]-a0[0]))
# All non-stairwork floor plates at grade stop here. Over dining room 2
# the acoustic ceiling belongs to the passage below, not to the upper field.
box(12.799,-16.25,-.213,25.598,18.498,.365,'archSoffit')
box(12.789,-16.25,-.249,25.568,18.462,.038,'b8White')
# Lower foyer and gallery geometry. Alternating tubular columns give a
# visible, human scale to the 8.8 m shed; the west flank stays open.
for x in [.297,6.349,13.52,19.793,25.288]:
 for z in [-25.27,-20.57,-7.384]:
  if x<1 and z in [-25.27,-7.384]:continue
  piers8(x,z,B8,-.226,.214,'concrete')
for z in [-24.9,-20.61,-17.037,-11.453,-7.353]:
 box(12.787,z,-.513,25.123,.351,.279,'b8Wall')
for x in [2.71,8.61,14.65,20.903]:
 for z in [-22.67,-18.53,-14.388,-9.566]:strip8(x,z,-.251,1.524,.203)
for z in [-31.4,-28.281,-5.218,1.299]:
 for x in [2.42,7.32,12.22,17.12,22.016]:
  if z< -26. and x>13:continue
  strip8(x,z,4.887,1.648,.376)
for z in [2.13,8.384,12.94,19.452,24.21]:
 box(22,z,4.33,7.189,.303,.578,'archSoffit')
 for x in [19.645,24.84]:
  if z not in (12.94,19.452):strip8(x,z,4.328,1.16,.226)
for x in [-18.53,-8.84,-.516,6.093,12.869,18.884]:
 piers8(x,-35.921,B8,4.891,.261)
for x in [-20.69,-16.59,-12.49,-8.39,-4.29,-.19,3.91,8.01,12.11,16.21,20.31]:
 box(x,-36.043,.022,4.1,.265,4.874,'archClad')
 box(x,-35.869,.653,3.862,.142,2.743,'archFrame')
 for k in range(3):box(x+(k-1)*1.242,-35.777,.737,1.173,.054,2.575,'classTransom')
 for h in [.773,1.965,3.197]:box(x,-35.717,h,3.71,.065,.056,'archRail')
for i in [0,2,4,6,7]:
 a,b=foot8[i],foot8[i+1];bar(a,b,.109,.167,4.786,'archSoffit')
# Dry routes along the pool shell are finished, and have no collision
# apron across either opening. Seal the tiny service zone behind its far end.
bar((-2.68,29.57),(18.638,29.57),B8,.139,8.837,'b8Wall')
bar((-2.59,11.6),(-2.59,29.66),B8,.146,8.837,'b8Wall')
bar((-25.598,11.84),(-2.58,11.84),.09,.131,4.822,'archClad')
for x in [-19.28,-13.64,-7.31,-2.8]:
 piers8(x,11.564,B8,4.926,.301)
# Provide the viewing ledge and daylight reveal above the planted strip.
group('BS8 · 风雨操场开放侧 · 看台架空与采光花园')
# Supplement photograph 7. Low white structural bays; unbroken view at
# ground level through the west arcade to a real outdoor terrace and stairs.
for z in [-22.84,9.51]:
 # End of the covered apron: no wall or glass spans the long west elevation.
 bar((-34.61,z),(-25.58,z),.116,.175,4.77,'bhWall')
for j in range(5):
 z=-22.58+j*7.944
 box(-33.417,z,B8,.452,.425,5.178-B8,'bhWall')
 box(-33.417,z,B8,.46,.442,1.257,'bhDado')
 box(-33.417,z,B8,.472,.457,.129,'bhBase')
 box(-30.216,z,4.474,8.805,.392,.666,'archSoffit')
 if j<4:strip8(-30.792,z+3.94,5.11,2.256,.189)
# West side is not a textured wall: a true planting court, exposed to the
# sky, is a continuation of the playing floor. Its short stair climbs to 1F.
group('BA8 · 露天侧庭、地面排水沟及西侧步梯')
for z in [9.51,-22.84]:
 if z>0:arch_guard((west8,z),(-34.63,z),.15,'pale',.411,.657)
 else:
  arch_guard((west8,z),(-39.01,z),.036,'pale',.411,.657)
  arch_guard((-36.23,z),(-34.61,z),.15,'pale',.411,.657)
# No handrail or curb across either landing.
stairs8((-37.62,-22.84),(-37.62,-12.33),2.796,.02,B8,openSide=True)
arch_guard((west8,-22.84),(west8,9.51),.039,'pale',.407,.65)
for u in [-38.981,-36.251]:
 # A continuous outside stair cheek is finished to the pitch of the handrail.
 for t in [-19.873,-15.191]:
  box(u,t,B8,.101,.106,(-22.84-t)*.38+.921-B8,'bhSteel')
for j in range(4):
 z=-9.069+5.067*j
 bed8(-38.25,z,B8,4.81,1.962,pi/2,.681 if j%2==0 else .468)
for z in [-9.414,-4.08,.963,6.041]:
 sc8Seat(*field8(-36.984,z),B8,-pi/2+.36);loc(*F)
for z in [-17.281,-9.17,-1.13,6.83]:
 box(-35.039,z,B8,.146,7.92,.006,'archRail')
 for k in range(53):box(-35.039,z-3.861+k*.1484,B8+.005,.108,.044,.004,'bhBase')
for a,b in [((-39.312,-11.653),(-39.312,9.044)),((-35.409,9.316),(-39.266,9.316))]:
 bar(a,b,B8+.384,.364,.687,'b8Pave')
direction8(-36.344,-19.167,B8+3.362,pi/2,2.92,'1F    室外步道','b8Bay',.268,'b8Gold',.568,arrow=1)
for z in [-20.439,-17.895]:box(-36.369,z,B8,.071,.071,3.136,'archFrame')
# Court ceiling and beams. These are low rectangular concrete beams, not the
# high steel trusses or ceiling of the separate, second-floor basketball gym.
group('BH8 · 风雨操场 · 白色混凝土梁架与侧向敞口')
under8=B8+4.942
box(-12.715,-7.072,under8,25.532,37.774,.215,'bhRice')
box(-12.741,-25.914,under8,25.514,.142,4.899-under8,'bhWall')
box(-25.501,-6.666,under8,.157,37.075,4.893-under8,'archClad')
box(-.079,-17.437,under8,.155,16.947,4.896-under8,'bhWall')
box(-12.718,11.724,under8,25.392,.196,4.881-under8,'bhWall')
# The clean, nearly flush lights alternate with the narrow beams.
for k in range(7):
 z=-25.806+k*6.23
 box(-12.684,z,under8-.434,25.579,.39,.463,'bhRice')
 if k<6:
  for x in [-20.941,-13.095,-5.587]:
   strip8(x,z+3.115,under8,1.743,.176)
for x in [-25.394,-1.32]:
 box(x,-7.011,under8-.584,.493,37.658,.603,'bhRice')
for z in [-24.95,-18.22,-11.136,-4.45,2.42,9.9]:
 x=-1.309 if z< -3.5 else -2.96
 box(x,z,B8,.393,.398,4.976,'bhWall')
 box(x,z,B8,.419,.424,1.301,'bhDado')
 box(x,z,B8,.432,.435,.148,'bhBase')
# End wall has the continuous blue dado seen on the supplied lower-level photo.
group('BH8 · 风雨操场 · 浅蓝墙裙与运动图形')
box(-14.031,11.207,B8,23.309,.204,4.943,'bhWall')
box(-14.031,11.081,B8,23.311,.072,1.412,'bhDado')
box(-14.031,11.052,B8,23.32,.151,.167,'bhBase')
box(-14.031,11.039,B8+1.391,23.311,.032,.022,'bhSky')
# Seven small original sport pictograms set just above the band.
def mural8(x,y,i):
 m=['bhLetter','bhStripe','b8Sill'][i%3]
 def line8(a,b,r=.016):
  beam((x+a[0],11.074,y+a[1]),(x+b[0],11.074,y+b[1]),r,m,7)
 def dot8(a,b,r=.035):ell(x+a,11.074,y+b,r,.02,r,m,9,5)
 off=(i%3-1)*.036
 dot8(.049+off,.307,.042)
 line8((.042+off,.236),(-.04,.123),.03)
 line8((-.039,.122),(-.153,.106));line8((-.153,.106),(-.19,.031))
 line8((-.037,.121),(.083+off,.113));line8((.083+off,.113),(.126+off,.012))
 line8((.037+off,.219),(.149,.187+off));line8((.149,.187+off),(.201,.257+off))
 line8((.031+off,.217),(-.107,.255-off));line8((-.107,.255-off),(-.177,.195-off))
 if i%2:dot8(.212,.347,.046)
for j in range(8):mural8(-23.892+j*2.842,B8+1.493,j)
for x in [-24.191,-5.012]:
 box(x,11.004,B8+.68,.4,.069,.181,'archFrame')
 box(x,10.964,B8+.711,.293,.019,.113,'b8Jade')
 box(x,10.953,B8+.754,.181,.015,.027,'b8Glow')
# Upper band along the east side of the court, leaving the way to the pool open.
box(-.138,-16.317,B8+3.651,.147,18.45,1.295,'bhWall')
direction8(-.294,-11.281,B8+4.199,-pi/2,4.719,'游泳馆   /   B1','b8Bay',.342,'b8Aqua',.785,arrow=1)
direction8(-.294,-21.393,B8+4.199,-pi/2,4.719,'下沉中庭   /   B1','b8Bay',.309,'b8Aqua',.785,arrow=1)
# Warm buff resilient floor, understated white paint, navy edge. The upper
# blue track has separate immutable geometry and is never lowered here.
group('BH8 · 运动地胶 · 沙金场心、深蓝缓冲带与白色场线')
bx8,bz8=field8(-13.74,-7.438);loc(bx8,bz8,.36)
ys=B8+.039
prism(roundrect(0,0,22.69,36.715,.432,7),B8+.002,.018,'bhBorder')
prism(roundrect(0,0,19.64,33.604,.21,5),B8+.019,.02,'bhFloor')
for s in [-1,1]:
 for u in [-2.449,2.449]:spLine((u,s*14),(u,s*8.201),ys+.0026,.054,'bhRim')
 spLine((-2.45,s*8.201),(2.45,s*8.201),ys+.0026,.054,'bhRim')
 spArc(0,8.201*s,1.801,0,2*pi,ys+.0026,.054,'bhRim',72)
 spArc(0,12.425*s,1.278,pi*(s>0),pi*(s>0)+pi,ys+.0026,.052,'bhRim',43)
 spArc(0,12.425*s,6.66,pi*(s>0),pi*(s>0)+pi,ys+.0026,.059,'bhRim',88)
 for u in [-6.66,6.66]:spLine((u,s*12.425),(u,s*14.006),ys+.0026,.059,'bhRim')
 spLine((-7.51,14*s),(7.51,14*s),ys+.0026,.062,'bhRim')
 spLine((7.51*s,-14),(7.51*s,14),ys+.0026,.062,'bhRim')
 basket(0,14.648*s,ys,0 if s>0 else pi)
 # Red padded stand, with the structural tube and diagonal braces behind it.
 box(0,s*14.771,ys+.028,1.447,1.651,.373,'bhPad')
 for k in range(6):
  box(0,s*(14.61-k*.041),ys+.39+k*.327,.501,.464,.341,'bhPad')
 for u in [-.21,.21]:beam((u,s*14.776,ys+.47),(u,s*14.436,ys+2.321),.021,'bhPad',8)
spLine((-7.51,0),(7.51,0),ys+.0026,.058,'bhRim')
spArc(0,0,1.802,0,2*pi,ys+.0026,.054,'bhRim',72)
loc(*F)

group('BS8 · 体育区分流牌、等候坐凳与导向线')
# Direction changes can be read in both directions without opening the menu.
for z,msg,a in [(-24.69,'下沉中庭   /   游泳馆',pi),(-24.94,'体育操场   /   1F 食堂',0)]:
 hang8(9.21,z,B8+2.86,a,4.76,msg,-.35,'b8Bay',.275)
for x,msg,a in [(1.21,'体育操场',pi/2),(.98,'中庭    /    游泳馆',-pi/2)]:
 hang8(x,-13.311,B8+2.857,a,3.94,msg,-.23,'b8Ink',.28)
hang8(11.837,-32.,B8+3.195,-pi/2,4.16,'1F    食堂   /   教学楼',4.879,'b8Bay',.255)
hang8(11.916,-32.,B8+3.195,pi/2,4.16,'B1   体育操场',4.879,'b8Bay',.338)
for x in [-16.34,-10.54,-4.74,2.59,8.41]:
 X,Z=pt(x,-34.674);sc8Seat(X,Z,B8,.36);loc(*F)
for z in [-18.635,-11.392]:
 for x in [3.091,6.952,10.813,14.674,18.535,22.396]:
  cyl(x,z,B8,.079,.005,'archSoffit',12);cyl(x,z,B8+.005,.056,.006,'b8Glow',12)
for x in [5.741,10.259]:
 for z0,z1 in [(-28.68,-18.97),(-11.06,-4.559)]:
  bar((x,z0),(x,z1),B8+.001,.061,.003,'b8Aqua')
for x0,x1 in [(1.355,5.33),(10.72,24.22)]:
 for z in [-16.934,-11.918]:bar((x0,z),(x1,z),B8+.001,.058,.003,'b8Blue')
# Timber and white-lit reveal to the right of the G6 landing.
for j in range(13):
 box(14.14+j*.684,-35.579,B8+.141,.156,.107,3.932,'b8Wood')
direction8(18.129,-35.482,B8+2.569,0,5.97,'B1    风雨操场    /    游泳馆','b8Ink',.338,'b8Gold',.891)
loc(0,0)

# V7 | Diagonal sports axis, framed by the buff apartments visible on aerial
# frames 00:12–00:16 and DJI 0056/0074/0113. Context is deliberately schematic.
loc(0,0)
palette.update(cityBalcony='eee5dc',cityBalconyCool='dde4e9',cityBalconySand='eccfb0',
 cityFlat='efebe5',cityFlatSand='eac9ac',cityFlatGrey='c1c8cf',
 citySide='eee8df',citySideSand='e9ccb1',citySideGrey='bec7d0',
 cityTan='c8a388',cityCream='e5ded1',cityGrey='a8a9ab',cityStone='d4c7b9',
 cityGlass='45505a',cityDark='77777a',cityStoneDark='a59a90',cityPale='e4dfd8',
 artClad='dacbb7',artRed='b36145',artGlass='3a4752',artCast='b8aa98',
 verge='839568',cityLawn='72866a',asphalt='656b6e',concreteCurb='c3c3be',
 solarCell='324556',solarFrame='8f9291',gardenFrame='766352')
group('ENV 01 · 地平线与街廓')
plate8(rect(0,0,1350,1350),-.052,'cityLawn',[site],0)
for x,z,w,d in [(0,78.55,148,7.61),(0,-89.55,207,8.21),(74.671,-2.5,7.05,192),(-85.41,-52,8.64,90)]:
 box(x,z,-.094,w,d,.084,'asphalt')
for x,z,w,d in [(-116,-16,42,191),(0,131,298,92),(0,-130,306,56),(137,0,97,236)]:
 box(x,z,-.134,w,d,.128,'verge')
for x,z,w,d in [(103,0,7.4,349),(-162,5,9.8,374),(-3,121.3,358,7.3),(-9,-142,371,9.1)]:
 box(x,z,-.024,w,d,.032,'asphalt')
 count=int(max(w,d)//6)
 for j in range(count):
  b=-count*3+(j+.5)*6
  box(x+(b if w>d else 0),z+(b if d>w else 0),.009,2.95 if w>d else .108,.108 if w>d else 2.95,.006,'concreteCurb')
# A low, cream coloured venue with vertical red shading fins is visible beyond the south bend.
group('ENV 02 · 运动场南侧的浅米色邻楼')
loc(-14.4,92.64,.052)
box(0,0,-.065,48.1,16.85,16.65,'artClad')
box(0,-8.49,.0,48.19,.34,.47,'artCast')
for j in range(4):
 h=.41+j*3.99
 for i in range(10):
  x=(i-4.5)*4.572
  box(x,-8.451,h+.69,3.95,.125,2.368,'artGlass')
  for u in (-1.956,-.65,.65,1.956):box(x+u,-8.545,h+.68,.074,.095,2.376,'dark')
  for t in (.69,1.57,2.38,3.01):box(x,-8.567,h+t,3.94,.071,.066,'dark')
  box(x,-8.488,h+.622,3.98,.298,.087,'artCast')
  if i%2==0 and j>=1:
   for k in range(6):box(x+1.96+(k-2.5)*.218,-8.632,h+.475,.125,.41,2.711,'artRed',.274)
 for x in (-23.24,23.24):box(x,-8.611,h-.12,.46,.58,4.02,'artClad')
 box(0,-8.452,h+3.52,47.94,.256,.105,'artCast')
box(0,0,16.585,48.45,17.155,.18,'artClad')
parapet(rect(0,0,48,16.8),16.765)
for j in range(7):hvac((j-3)*5.91,4.12,16.77)
loc(0,0)
# Three families of residential block: a stepped slab, a tower with projecting
# corners, and a quieter, grey end wall. Full-depth cores, not camera billboards.
cityR=random.Random(71236)
def resident7(x,z,ang,n,modules,depth,style,distant=False):
 loc(x,z,ang)
 w=modules*3.1;h=n*3.1
 base=['cityTan','cityCream','cityGrey','cityStone'][style%4]
 wall=['cityFlatSand','cityFlat','cityFlatGrey','cityFlat'][style%4]
 balcony=['cityBalconySand','cityBalcony','cityBalconyCool','cityBalcony'][style%4]
 side=['citySideSand','citySide','citySideGrey','citySide'][style%4]
 box(0,0,-.042,w,depth,h+.042,base)
 for s in [-1,1]:
  box(0,s*(depth/2+.034),0,w-.139,.095,h,wall if s<0 or n<10 else balcony)
  box(s*(w/2+.034),0,0,.095,depth-.137,h,side)
  for a in [-1,1]:
   box(s*(w/2-.17),a*(depth/2+.056),0,.46,.341,h+.477,'cityCream')
  if not distant:
   for a in [-1,1]:
    xx=(w*.5-3.29)*a
    box(xx,s*(depth/2+.697),0,6.17,1.39,h-.24,balcony)
    for sign in [-1,1]:
     box(xx+3.103*sign,s*(depth/2+.668),0,.224,1.465,h+.406,base)
    box(xx,s*(depth/2+.69),h-.24,6.49,1.65,.43,'cityCream')
    for j in range(1,n,2 if n>20 else 1):
     box(xx,s*(depth/2+1.408),j*3.1-.143,6.31,.269,.16,'cityPale')
   if modules>=8:
    box(0,s*(depth/2+.37),0,2.15,.99,h+.56,base)
    box(0,s*(depth/2+.886),-.04,.69,.06,h-.54,'citySideGrey')
  if n>10:box(s*w*.495,0,h-6.145,.46,depth+.411,.19,'cityPale')
 box(0,0,h-.08,w+.71,depth+.67,.384,'cityPale')
 box(0,0,h+.27,w-.187,depth-.18,.47,base)
 box(0,.85,h+.7,w*.419,depth*.46,cityR.uniform(1.85,3.33),base)
 if style%3==0 and not distant:
  for i in [-1,1]:
   for j in [-1,1]:
    box(i*(w/2-.43),j*(depth/2-.46),h+.43,.55,.55,2.93,'cityPale')
   box(i*(w/2-.43),0,h+3.15,.54,depth-.43,.42,'cityPale')
   box(0,i*(depth/2-.46),h+3.14,w-.47,.59,.44,'cityPale')
 if n>7 and not distant:
  for j in [-1,1]:
   box(j*w*.274,-depth*.185,h+.71,2.13,2.5,1.411,'cityDark')
   box(j*w*.274,-depth*.185,h+2.12,2.34,2.68,.18,'cityPale')
 loc(0,0)
# The stand is backed by closer, staggered tan residential blocks; the east
# boulevard is lower and more open. This geometry is not part of collision.
group('ENV 03 · 看台西侧住宅')
for args in [(-110,-65,.03,19,8,16,0),(-111,-26,1.57,20,10,16,1),(-109,14,1.56,16,9,14,3),
 (-85,42,1.22,14,7,14,0),(-81,76,1.22,18,10,17,3),(-52,104,.0,12,9,15,1),
 (-147,60,1.51,25,13,17,2),(-149,4,1.57,24,9,18,0),(-142,-59,1.58,24,10,15,3)]:
 resident7(*args)
group('ENV 04 · 东侧街廊与北侧背景')
for args in [(122,-77,1.57,10,10,15,3),(124,-34,1.57,11,11,16,1),(121,15,1.57,8,10,15,3),
 (120,60,1.57,12,9,15,0),(124,98,1.57,11,8,14,1),(-80,-113,.0,9,10,15,3),
 (-38,-111,.0,11,11,15,1),(5,-114,.0,14,8,16,3),(47,-117,.0,21,11,17,0),
 (84,-116,.0,16,7,14,1),(39,101,.0,6,13,18,1),(82,102,.0,10,9,15,0)]:
 resident7(*args)
group('ENV 05 · 第二排城市天际线')
for side in range(4):
 for j in range(10):
  h=cityR.choice([13,16,18,20,23,25,28])
  pos=(j-4.5)*40+cityR.uniform(-2,2);dist=cityR.uniform(168,216)
  x,z,a=[(pos,-dist,0),(pos,dist,0),(dist,pos,pi/2),(-dist,pos,pi/2)][side]
  resident7(x,z,a+cityR.uniform(-.03,.03),h,cityR.choice([7,9,11]),cityR.uniform(13,17),cityR.randrange(4),True)
# Tree belt off school property: far fewer branches here than in walkable spaces.
group('ENV 06 · 街心绿带与路灯')
for x,z,u,v,n in [(91,-87,91,96,31),(-85,-98,94,-98,27),(-98,-78,-98,13,16),(-91,-14,-57,83,16),(-47,84,-42,105,4),(18,89,93,89,11),(108,-86,108,100,25)]:
 bar((x,z),(u,v),-.098,4.67,.158,'cityLawn')
 for i in range(n):
  t=(i+.51)/n
  X=x+t*(u-x)+vr(-.42,.42);Z=z+t*(v-z)+vr(-.545,.545)
  tree7(X,Z,vr(1.16,1.69),.033,True)
for s in range(2):
 for j in range(9):
  x=89.2 if not s else 69.97;z=-82+j*19.8
  if 30<z<52 or -45<z<-21:continue
  cyl(x,z,.015,.104,7.11,'cityDark',9)
  beam((x,z,7.08),(x+(1 if s else -1)*2.13,z,7.85),.074,'cityDark',6)
  box(x+(1 if s else -1)*2.04,z,7.81,.985,.336,.156,'cityDark')
  box(x+(1 if s else -1)*2.04,z,7.798,.842,.246,.029,'ivory')
loc(0,0)


# V8 indoor fit-out. Keep it scoped: no global loc, RNG or palette side effects.
def _fitout_build8():
 ctx=dict(globals())
 ctx=runpy.run_path(str(SOURCE/'classrooms.py'),init_globals=ctx)
 for key,geom in ctx['data'].items():
  if key in data:raise ValueError('Duplicate classroom batch '+repr(key))
  data[key]=geom
  if key[1] not in palette:palette[key[1]]=ctx['palette'][key[1]]
 return ctx['manifest8']
classroom_layout8=_fitout_build8()
def spawn_in_blender8():
 """Call after write_geo(); add linked copies only to the editable .blend.
    The runtime GXR intentionally stores one CL8H template at its real coordinates."""
 import mathutils
 if S.get('GXSC_CL8_LINKED',False):return
 src=classroom_layout8['source'];origin8=mathutils.Vector((src[0],-src[1],src[2]))
 base=[ob for ob in S.objects if ob.type=='MESH' and ob.name.startswith('CL8H')]
 if not base:raise RuntimeError('Missing CL8H prototype')
 for j,t in enumerate(classroom_layout8['copies']):
  no=classroom_layout8['copyRooms'][j]
  dest=mathutils.Vector((t[0],-t[1],t[2]))
  xf=mathutils.Matrix.Translation(dest) @ mathutils.Matrix.Rotation(t[3]-src[3],4,'Z') @ mathutils.Matrix.Translation(-origin8)
  coll8=bpy.data.collections.new('CL8H · %03d · 关联教室'%no)
  S.collection.children.link(coll8)
  for ob in base:
   ref=ob.copy();ref.data=ob.data;ref.name='CL8H.%03d '%no+ob.name[5:]
   coll8.objects.link(ref);ref.matrix_world=xf@ob.matrix_world
 S['GXSC_CL8_LINKED']=True
 S['GXSC_CL8_SOURCE']=classroom_layout8['sourceRoom']
 S['GXSC_CL8_CLASS_COUNT']=len(classroom_layout8['copies'])+1
 # Camera objects and small diffuse ceiling sources are Blender-only; the
 # native engine has its own lights. All positions here are in Y-up metres.
 def to_bl(p):return mathutils.Vector((p[0],-p[1],p[2]))
 lighting=bpy.data.collections.new('CL8 · 低眩光照明与室内视点')
 S.collection.children.link(lighting)
 def lamp8(name,p,power,w,d,kelvin=(1.,.965,.915)):
  l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=w;l.size_y=d
  l.energy=power;l.color=kelvin
  obj=bpy.data.objects.new(name,l);lighting.objects.link(obj);obj.location=to_bl(p)
 def view8(name,p,target,lens):
  cam=bpy.data.cameras.new(name);cam.type='PERSP';cam.clip_start=.045;cam.clip_end=700.;cam.lens=lens
  obj=bpy.data.objects.new(name,cam);lighting.objects.link(obj)
  obj.location=to_bl(p);obj.rotation_euler=(to_bl(target)-obj.location).to_track_quat('-Z','Y').to_euler()
 for room in classroom_layout8['rooms']:
  x,z,h,a=room['pose']
  for k in (-1,0,1):
   for j in (-1,0,1):
    u=2.877*k;v=.1+3.22*j
    lamp8('CL8 · %s 顶面柔光'%room['number'],(x+u*cos(a)+v*sin(a),z-u*sin(a)+v*cos(a),h+3.079),27.,1.209,.305)
 for x in [54.89,58.39,61.96]:
  for z in [-2.792,.526,4.,7.474,10.792]:
   lamp8('LIB8 · 阅览柔光',(x,z,3.922 if x==58.39 else 4.209),47.,1.704,.676)
 for x in [23.4,27.54,31.,35.4,40.18]:
  for z in [-67.2,-64.21,-60.21,-56.527]:
   lamp8('LO8 · 大堂暖光',(x,z,4.606),51.,.749,.749,(1.,.917,.786))
 px,pz,py,a=classroom_layout8['spawn']
 view8('CL8 · 教室与北侧窗景',(px,pz,py+1.59),(px+9.2,pz-.919,py+1.391),19.8)
 view8('CL8 · 走廊与双门',(18.34,-13.794,7.075),(29.53,-16.312,7.04),22.8)
 view8('LIB8 · 图书馆拱廊',(58.39,12.9,1.848),(58.39,-3.406,1.767),20.)
 view8('LO8 · 树形门厅',(31.,-55.4,2.178),(32.39,-66.181,2.442),18.6)
 bpy.context.view_layer.update()
 print('CL8 linked prototype meshes',len(base),'linked rooms',len(classroom_layout8['copies']),flush=True)


# DN8 / dining halls in world metres.
def _dining_build8():
 ctx=dict(globals())
 ctx['palette']=dict(palette)
 ctx=runpy.run_path(str(SOURCE/'dining.py'),init_globals=ctx)
 for (label,m),mesh in ctx['data'].items():
  if not label.startswith('DN8') or (label,m) in data:raise RuntimeError(('DN8 duplicate batch',label,m))
  if m not in palette:palette[m]=ctx['palette'][m]
  data[(label,m)]=mesh
 return ctx['dnReport']
dining_layout8=_dining_build8()

# PL8 / swimming pool.
def _pool_world8():
 context=dict(globals());context['palette']=dict(palette)
 context=runpy.run_path(str(SOURCE/'pool.py'),init_globals=context)
 # Convert only the new room. Blender stores X, -Z, Y.
 x0,z0,a=(-29.,25.,.36);c=cos(a);s=sin(a)
 for (name,m),(vs,fs) in context['data'].items():
  if not name.startswith('PL8') or (name,m) in data or not vs or not fs:
   raise ValueError(('Bad pool batch',name,m))
  if m not in palette:palette[m]=context['palette'][m]
  data[(name,m)]=[[(x0+(x+8)*c+(13-z)*s, -z0+(x+8)*s-(13-z)*c, h-4.227) for x,z,h in vs],fs]
 print('PL8: 25 m, 5 lanes, water -3.999, deck -3.950, N + E walk-through portals',flush=True)
_pool_world8()

import time
def srgb(i):
 c=int(i,16)/255
 return c/12.92 if c<.04045 else ((c+.055)/1.055)**2.4
# Base colours are visual estimates.
# The facade overlays stay geometrically unchanged but use their supporting pane's colour.
palette.update(
 snow='e7e8e7',wall='d2d6db',concrete='b9bfc3',grey='999e9f',edge='737d83',
 glass='344551',glass2='465d6e',glass3='677e8f',lite='93a6b1',dark='283137',ink='273137',
 steel='525f68',teal='4fb99a',blue='439ccc',yellow='e5d128',track='638fab',turq='7faeae',
 aqua='638eae',seagreen='709991',pitch1='829d5f',pitch2='9eb36c',tennis='91b588',
 clay='bb7460',sea='558fab',wood='aa805f',cedar='885c43',wood2='c7a180',
 fabric='e8e5db',stone='c7c9c9',pale='dcdddb',pave='b9bfc5',lane='787d7e',
 grass='769550',grass2='69834b',grass3='96ae62',green1='496748',green2='617f4c',
 green3='819950',green4='9bab5e',green5='365f49',line='f1f1ed',rim='dcdedc',
 ivory='dbd8ca',shell='cdc9b8',shellB='cbc7b6',joint='b4b1a6',lip='cecabb',soffit='bcb9b1',
 aluminium='bfbeb5',graphite='454d50',bronze='888981',gymBlue='497fa1',gymSurf='68918b',
 gymMat='875449',glassA='5a6b73',glassB='5a6b73',glassC='5a6b73',glassD='5a6b73',
 glassE='424d50',glassF='424d50',glassG='424d50',glassH='424d50',
 lamp='ededeb',gymTeal='355d59',meshBlue='3d676c',meshgreen='267780',tracklight='739cac')
mats={}
for m,hexcode in palette.items():
 col=tuple(srgb(hexcode[i:i+2]) for i in [0,2,4])+(1,)
 M=bpy.data.materials.new(m);M.diffuse_color=col;M.use_nodes=True
 bs=M.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=col
 bs.inputs['Roughness'].default_value=.76 if m.startswith('glass') else .88
 bs.inputs['Specular IOR Level'].default_value=.12
 mats[m]=M
coll={}
def collection(name):
 if name not in coll:
  coll[name]=bpy.data.collections.new(name);S.collection.children.link(coll[name])
 return coll[name]
for (name,m),(vs,fs) in data.items():
 mesh=bpy.data.meshes.new(name+' · '+m)
 mesh.from_pydata(vs,[],fs);mesh.materials.append(mats[m]);mesh.update()
 obj=bpy.data.objects.new(mesh.name,mesh);collection(name).objects.link(obj)
print('mesh',len(data),'faces',sum(len(f) for v,f in data.values()),flush=True)
if 'titles' in globals():
 font=campus_font('Dengb.ttf')
 for msg,pos,angle,size,m in titles:
  cv=bpy.data.curves.new(msg,'FONT');cv.body=msg;cv.font=font;cv.size=size;cv.space_character=1.15;cv.align_x='CENTER';cv.align_y='CENTER';cv.extrude=.006 if m=='sc8Letter' else .031;cv.resolution_u=4
  obj=bpy.data.objects.new(msg,cv);collection('19  校名标识').objects.link(obj)
  obj.location=pos;obj.rotation_euler=(pi/2,0,angle);cv.materials.append(mats[m])
  obj.select_set(True)
 bpy.context.view_layer.objects.active=obj
 bpy.ops.object.convert(target='MESH')
 bpy.ops.object.select_all(action='DESELECT')
def view(eye,tar):
 return (Vector(tar)-Vector(eye)).to_track_quat('-Z','Y')
target=(-4,2,6)
eye=(126,-182,246)
def camera(label,eye,tar,sc):
 cam=bpy.data.cameras.new(label);cam.type='ORTHO';cam.ortho_scale=sc;cam.clip_end=1200
 ob=bpy.data.objects.new(label,cam);collection('20  摄影与日光').objects.link(ob);ob.location=eye;ob.rotation_euler=view(eye,tar).to_euler();return ob
S.camera=camera('01 · 鸟瞰',eye,target,256)
camera('02 · 总平面',(-4,5,320),(-4,5,0),235)
camera('03 · 篮球馆',(-140,93,126),(-31,39,10),110)
camera('04 · 庭院',(125,-123,132),(32,-16,10),142)

# Shared blender and run-time export. Y-up right-handed in player; Z-up here.
import numpy as np,struct,json,hashlib
from catalog import describe,TEX
S=bpy.context.scene
base_name='rooms' if IS_INDOOR else 'campus'
matspec={k:describe(k,v,IS_INDOOR) for k,v in palette.items()}

# Keep the estimate and camera/QA points with the generated model, never
# inferred from the rendered minimap. A mirror has its own plane and batch.
assert not wr8Pending,('missing WC exterior opening',list(wr8Pending))
assert all(q['window']['sex']==('female' if q['layout']=='opposed' else 'male') for q in wr8Layout)
assert len(wr8Layout)==16 and len({q['id'] for q in wr8Layout})==16
(out/'washrooms-layout.json').write_text(json.dumps(dict(
 units='metres; player [x,y,z], Y up, yaw radians; feet unless labelled eye',
 provenance='Photo-estimated fit-out in former service bays; layout by floor inferred, not surveyed.',
 pairs=wr8Layout),ensure_ascii=False,indent=1),'utf8')
for _key,_template,_rough,_normal,_scale in [
 ('wrTile','tile',.29,.245,(2.40,1.20)),('wrFloor','tile',.34,.26,(1.80,1.80)),
 ('wrDrape','fabric',.79,.24,(.47,.47)),('wrCubicle','satin',.40,.14,(.83,.83))]:
 _w=matspec[_key];_donor=describe(_template,palette[_key],True)
 if _key=='wrCubicle':_donor=describe('poly',palette[_key],True)
 _w.update(tex=_donor['tex'],maps=_donor['maps'],scale=_scale,normal=_normal,rough=_rough)
matspec['wrMirror'].update(rough=.055,spec=.5,metal=.99,alpha=1.)
matspec['wrChrome'].update(rough=.196,spec=.49,metal=.91)
matspec['wrMetal'].update(rough=.273,spec=.42,metal=.72)
matspec['wrFrost'].update(rough=.36,spec=.42,emission=.47)
matspec['wrChina'].update(rough=.231,spec=.42)
for _key in ('wrLetter','wrOrange','wrCyan','wrInk','wrRed','wrGold'):
 matspec[_key].update(rough=.56,emission=.11 if _key in ('wrInk','wrRed') else .27)
(out/(base_name+'.mat.json')).write_text(json.dumps(matspec,ensure_ascii=False,indent=1),'utf8')
def tag(name,m,spec):
 flag=0
 if m.startswith(('leafCard','bushCard')):flag|=1 # two-sided cutout
 if m in ('sportMesh','goalMesh'):flag|=2
 if m in ('pitch1','pitch2','grass','grass2','grass3','green1','green2','green3','green4','green5','cityLawn','verge'):flag|=4
 if m in ('archPane','archGlass','glass','glass2','glass3','lite','artGlass','cityGlass','solarCell','gymGlass','skyboxGlass','glassBoard','day','classTransom') or m in ['glass'+i for i in 'ABCDEFGH']:flag|=8
 if spec['emission']>0:flag|=16
 if m=='water':flag|=32
 if spec['alpha']<.99:flag|=64
 if m in ('gymDaylight','gymSkyglass','gymTransom','venueFrost','hallFrost','readingSky'):flag|=128
 if m in ('line','whiteMark','sportGold','sidelineDrain','gymDrain','letterMark','laneMark'):flag|=256
 if m in ('blind','blind2','deskCover','deskHem','fabric','linen','chalkGreen','chalkB','seatBlue','padIce','padInk'):flag|=512
 if spec['tex'] in ('panel','render','plaster','granite'):flag|=1024
 if name.startswith('ENV') or 'IN6ENV' in name:flag|=2048
 if m in ('sc8Letter','day','water','classTransom','glassBoard','light','lamp','line','sportGold','whiteMark','goalMesh','sportMesh','clockLight') or flag&256:flag|=4096
 # Play-space collision does not include alpha vegetation, lettering or city context.
 if not flag&(1|2048|256) and m not in ('twig','grass3','flower','petal','rustBloom','light','lamp','water') and not (m.startswith('green') and not IS_INDOOR) and (IS_INDOOR or (name[0:2].isdigit() and name[:2] not in ('19','30'))):
  flag|=8192
 if m in ('turf','pitch1','pitch2','track','turq','gymSurf','tracklight','trackRim','archAqua','tennis','gymBlue','clay'):flag|=16384
 if m in ('fabric','standCanopy'):flag|=32768
 if m in ('courtAsh','courtMilk','courtBirch','courtWheat','maple','maple2','maple3','hallStone','hallBlue','vinyl','vinylB','water','poolDeck','venueStone','archPaving','stone','pale','pave','archStone'):flag|=65536
 if m in ('screenBlack','archLED','classScreen','led','clockLight','clockRed'):flag|=131072
 if m in ('shell','shellB','lip','joint','ivory','soffit','gymRibbon','archClad','windowPanel'):flag|=262144
 # One physics surface set, in room zero. Avoid including the crown alpha
 # planes, bulbs or lettering as invisible barriers; never exempt whole door zones.
 if name.startswith(('SC8','SX8','CL8','LIB8','LO8','GY8','GX8','PL8','DN8','AT8','BS8','BA8','TW8','BH8')):
  if not flag&(1|256) and m not in ('twig','flower','petal','rustBloom','light','lamp','clockLight','water','b8Glow','b8Lane','b8Mark','schoolSign','chalkPad','classInk'):flag|=8192
 if name.startswith(('SC8','CL8','LIB8','LO8','GY8','DN8','PL8','BS8','TW8','BH8')) and not flag&1:flag|=1048576
 if name.startswith('BH8'):flag|=4194304
 if m in ('b8Lane','b8Mark','bhRim'):flag=(flag|256|4096)&~8192
 if m in ('bhFloor','bhBorder'):flag|=65536
 if m in ('b8Glow',):flag|=4096
 if m.startswith('b8') and m in ('b8Pave','b8Court','b8Run','b8Key','b8Paint'):flag|=65536
 if name.startswith('WR8-'):
  flag|=1048576
  if m=='wrMirror':flag|=2097152|4096|8192
  elif m in ('wrLetter','wrOrange','wrCyan','wrInk','wrRed','wrGold','lamp'):flag|=4096
  else:flag|=8192
  if m=='wrFrost':flag|=128|4096
  if m=='wrDrape':flag|=512
  if m=='wrFloor':flag|=65536
 if name.startswith('GD8') and not name.startswith('GD8D'):
  if not flag&(1|256) and m not in ('water','lamp','light','twig','flower','petal','rustBloom'):flag|=8192
 return flag
def arr(seq,prop,n,dtype,cols=1):
 a=np.empty(n*cols,dtype=dtype);seq.foreach_get(prop,a)
 return a.reshape((-1,cols)) if cols>1 else a
def to_player(a):
 return np.ascontiguousarray(np.column_stack([a[:,0],a[:,2],-a[:,1]]),dtype='<f4')
def word(s,n):
 b=s.encode('utf-8')[:n-1];return b+b'\0'*(n-len(b))
def write_geo():
 objs=sorted([o for o in S.objects if o.type=='MESH' and o.data.polygons and o.data.materials],key=lambda o:o.name)
 stat={};num=0;ff=0;tot=0;nv=0
 with (out/(base_name+'.gxr')).open('wb') as f:
  f.write(struct.pack('<4sI',b'GXR7',len(objs)))
  for ob in objs:
   name=ob.name;mesh=ob.data;m=mesh.materials[0].name;spec=matspec[m];flags=tag(name,m,spec)
   room=int(name[2]) if name.startswith('IN') and name[2].isdigit() else 0
   if IS_INDOOR:assert room in range(1,7),(name,m)
   mesh.calc_loop_triangles()
   n=len(mesh.loops);k=len(mesh.polygons);l=len(mesh.loop_triangles)
   idx=arr(mesh.loops,'vertex_index',n,np.int32);coords=arr(mesh.vertices,'co',len(mesh.vertices),np.float32,3)
   mat=np.asarray(ob.matrix_world,dtype=np.float32);normals=arr(mesh.polygons,'normal',k,np.float32,3)
   co=to_player(coords[idx]@mat[:3,:3].T+mat[:3,3])
   normal=to_player(normals@mat[:3,:3].T)
   cnt=arr(mesh.polygons,'loop_total',k,np.int32)
   tri=arr(mesh.loop_triangles,'loops',l,np.int32,3)
   if not np.all(np.isfinite(co)):raise ValueError(name)
   ns=np.repeat(normal,cnt,axis=0);nsurf=ns
   if m in ('fabric','bark','twig'):
    mesh.polygons.foreach_set('use_smooth',np.ones(k,dtype=bool));mesh.update()
    nsurf=to_player(arr(mesh.vertices,'normal',len(mesh.vertices),np.float32,3)[idx]@mat[:3,:3].T)
   # Orthogonal world-metre projection; field stripes, facade panels and wood use local grain axes.
   dx=np.abs(ns);maj=dx.argmax(axis=1)
   x,y,z=co.T
   if name.startswith(('03 ','04 ','05 ','06 ','07','08','24 ','25 ','26 ','30 ','DN8','PL8','GY8','GX8','BA8','BS8','BH8')):
    a=.36;x,z=x*cos(a)-z*sin(a),x*sin(a)+z*cos(a)
   uv=np.stack([np.where(maj==0,-z,x),np.where(maj==1,-z,y)],axis=1).astype('<f4')
   if flags&2:
    tangent=np.stack((ns[:,2],np.zeros(n,np.float32),-ns[:,0]),1)
    tangent/=np.maximum(.00001,np.linalg.norm(tangent,axis=1))[:,None]
    uv[:,0]=np.where(maj==1,co[:,0],np.sum(tangent*co,axis=1))
    uv[:,1]=np.where(maj==1,-co[:,2],co[:,1])
   if flags&1:
    assert n%4==0 and (cnt==4).all()
    uv=np.tile(np.array([[0,0],[1,0],[1,1],[0,1]],dtype='<f4'),(n//4,1))
   if m in ('maple','maple2','maple3','courtAsh','courtMilk','courtWheat','courtBirch'):
    uv[maj==1,:]=uv[maj==1,::-1].copy()
   if m in ('standTimber','standFascia'):uv[:,0]=-z
   uv/=np.array(spec['scale'],dtype='f4')
   if not mesh.uv_layers:mesh.uv_layers.new(name='Material_metres')
   mesh.uv_layers[0].data.foreach_set('uv',uv.reshape(-1))
   # DirectX's texture origin is at the upper left.
   uv[:,1]=1-uv[:,1]
   vert=np.concatenate((co,nsurf,uv),1).astype('<f4')
   f.write(struct.pack('<5I',room,flags,n,k,l))
   f.write(word(name,96)+word(m,40)+word(spec['maps'].get('base',''),36)+word(spec['maps'].get('normal',''),36))
   f.write(struct.pack('<10f',*spec['color'],spec['rough'],spec['metal'],spec['alpha'],spec['cutoff'],spec['emission'],spec['spec'],spec['normal']))
   f.write(vert.tobytes());f.write(cnt.tobytes());f.write(normal.tobytes());f.write(tri.tobytes())
   ff+=k;tot+=l;nv+=n;num+=1
   stat[name]=dict(material=m,room=room,flags=flags,faces=k,triangles=l,vertices=n,min=co.min(axis=0).tolist(),max=co.max(axis=0).tolist())
 print('GEOMETRY',base_name,dict(objects=num,polygons=ff,triangles=tot,loops=nv),flush=True)
 (out/(base_name+'.stats.json')).write_text(json.dumps(stat,ensure_ascii=False,indent=1),'utf8')
bpy.context.view_layer.update()
write_geo()
print('Exported runtime geometry',flush=True)
# Editable Cycles project uses the same meter-scale textures; no absolute dependencies.
if not options.raw_only:
 spawn_in_blender8()
 images={}
 def tex_image(fn,linear=False):
  if fn not in images:
   image=bpy.data.images.load(str(TEX/fn),check_existing=False)
   if linear:image.colorspace_settings.name='Non-Color'
   image.pack();image.filepath='//surfaces/'+fn;images[fn]=image
  return images[fn]
 for key,mat in mats.items():
  spec=matspec[key]
  if mat.users<1:continue
  nodes=mat.node_tree.nodes;link=mat.node_tree.links.new;bs=nodes.get('Principled BSDF')
  col=tuple(spec['color'])+(1.,);mat.diffuse_color=col
  bs.inputs['Base Color'].default_value=col;bs.inputs['Roughness'].default_value=spec['rough']
  bs.inputs['Metallic'].default_value=spec['metal'];bs.inputs['Specular IOR Level'].default_value=spec['spec']
  bs.inputs['Alpha'].default_value=spec['alpha']
  if spec['emission']:
   bs.inputs['Emission Color'].default_value=col;bs.inputs['Emission Strength'].default_value=spec['emission']*(2.18 if key=='light' else 1.)
  if spec['alpha']<1 or spec['cutoff']:mat.surface_render_method='DITHERED'
  if 'base' in spec['maps']:
   tex=nodes.new('ShaderNodeTexImage');tex.location=(-785,300);tex.image=tex_image(spec['maps']['base'])
   mult=nodes.new('ShaderNodeMixRGB');mult.location=(-351,301);mult.blend_type='MULTIPLY'
   mult.inputs[0].default_value=1;mult.inputs[1].default_value=col;link(tex.outputs[0],mult.inputs[2]);link(mult.outputs[0],bs.inputs['Base Color'])
   if spec['cutoff']:link(tex.outputs['Alpha'],bs.inputs['Alpha'])
  if 'normal' in spec['maps']:
   tex=nodes.new('ShaderNodeTexImage');tex.location=(-784,-86);tex.image=tex_image(spec['maps']['normal'],True)
   bmp=nodes.new('ShaderNodeNormalMap');bmp.location=(-365,-76);bmp.inputs['Strength'].default_value=spec['normal']
   link(tex.outputs[0],bmp.inputs['Color']);link(bmp.outputs[0],bs.inputs['Normal'])
 world=bpy.data.worlds.new('晴日 · 天空散射');S.world=world;world.use_nodes=True
 nodes=world.node_tree.nodes;link=world.node_tree.links.new;bg=nodes.get('Background')
 sky=nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=rad(40);sky.sun_rotation=rad(122);sky.sun_disc=False;sky.air_density=1.14;sky.dust_density=1.2;sky.location=(-360,0)
 link(sky.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.32 if IS_INDOOR else .24
 def addlight(label,kind,p,t,energy,size,color=(1.,.953,.878)):
  d=bpy.data.lights.new(label,kind);d.energy=energy;d.color=color
  if kind=='SUN':d.angle=rad(size)
  else:d.shape='DISK';d.size=size
  obj=bpy.data.objects.new(label,d);collection('SUN  日光与照明').objects.link(obj);obj.location=p;obj.rotation_euler=view(p,t).to_euler()
 addlight('冬日校园 · 日光','SUN',(-49 if IS_INDOOR else 61,-34,77),(0,0,0),1.84 if IS_INDOOR else 2.87,1.75)
 if IS_INDOOR:
  for i,(x,y,h,nx,ny,dx,dy,power,r) in enumerate([(-40,0,6.76,3,5,7.7,7.1,303,3.77),(0,0,4.78,3,5,6,6,193,3.4),(40,0,3.51,4,4,6.16,5.61,121,2.92),(80,0,5.23,3,3,6.64,5.33,202,3.7),(120,0,4.01,3,6,6.5,4.19,97,2.87),(159.89,0,3.072,3,3,2.64,3.12,46,1.49),(166.11,0,2.837,1,9,1.0,3.68,26,1.03)]):
   for ix in range(nx):
    for iy in range(ny):
     X=x+(ix-(nx-1)*.5)*dx;Y=y+(iy-(ny-1)*.5)*dy
     addlight('顶面漫射 %d.%d.%d'%(i,ix,iy),'AREA',(X,Y,h),(X,Y,0),power,r,(1,.962,.914))
  for j in (-3.45,0,3.45):addlight('教室 · 侧窗天光','AREA',(155.834,j,2.1),(159.68,j,.75),106,2.2,(.82,.9,1))
  S.camera=bpy.data.objects['06 - Classroom'];S.camera.data.lens=21.75
 else:
  for label,P,Q,lens in [('05 · 运动场与校舍',(-14.3,-46.2,8.75),(-37,11,10),29),('06 · 中庭', (12.96,-3.67,-2.36),(37,-3.5,.41),18.5),('07 · 校门正立面',(85,-41,1.78),(64.8,-41,4.42),22),('08 · 全校透视',(137.,-190.,114.),(-4.2,2.8,7.2),36),('09 · 看台',(-34,-24,7.17),(-56,-35,10.88),21.5)]:
   c=camera(label,P,Q,32);c.data.type='PERSP';c.data.lens=lens
  S.camera=bpy.data.objects['08 · 全校透视']
 S.name='高新三初 · 08 ｜ 连通校园'
 S['说明']='一体校园模型 · B1下沉中庭／风雨操场／游泳馆，1F双食堂，2F架空田径场。由照片估算，非实测。'
 # Only the editable project uses these area sources: the player integrates
 # its own static visibility, local luminaire and window illumination.
 def fill8(prefix,axis,xs,zs,y,energy,w=3.69):
  for i,x in enumerate(xs):
   for j,z in enumerate(zs):
    if axis:X,Z=sc8Xform(*axis,x,z)
    else:X,Z=x,z
    addlight('%s · %02d.%02d'%(prefix,i,j),'AREA',(X,-Z,y),(X,-Z,y-3),energy,w)
 fill8('五泳道采光',F,[1.,8.,15.],[1,7,13,19,25],.46,161)
 fill8('风雨操场',F,[-21.5,-14.,-6.5],[-24,-18,-11,-5,1,7],.574,76,4.1)
 fill8('体育区干廊',F,[3.,10.,17.,23.],[-22.,-15.,-9.],-.714,93,3.8)
 fill8('连廊照明',None,[-7.,-3.,1.,5.,9.],[3.61],-.84,71,2.91)
 fill8('池畔上行',F,[22.5],[2.5,8.,14.,20.],3.92,182)
 fill8('篮球馆',G,[-7,0,7],[-14,-7,0,7,14],12.42,381,5.74)
 fill8('食堂一',G,[-13,-6.5,0,6.5,13],[-13,-6.5,0,6.5,13],3.61,165,4.77)
 fill8('食堂一 · 入口',G,[-7,0,7],[19.,24.],3.61,129,3.93)
 fill8('食堂二',F,[3.5,9.5,15.5,21.5],[-22,-16.5,-11],3.79,164,4.44)
 for yy in [3.72,8.54,12.54,16.54,20.54]:
  fill8('北楼通廊',None,[-7,1,9,17,25,33,41,49,57],[-57.59],yy,73,3.)
  fill8('中庭楼通廊',None,[14,22,30,38,46,54],[-12.07],yy,74,3.)
  fill8('南楼通廊',None,[24.74],[17,25,33,41,49,57],yy,72,3.)
 for _pair in wr8Layout:
  for _wc in _pair['rooms']:
   for _idx,(_x,_y,_z) in enumerate(_wc['lightTargets']):
    addlight('盥洗间 · %s-%s.%s'%(_pair['id'],_wc['id'],_idx+1),'AREA',
             (_x,-_z,_y),(_x,-_z,_y-2.4),76 if not _idx else 58,1.85,(1.,.986,.965))
 def cam8(label,eye8,look,lens):
  c=camera(label,(eye8[0],-eye8[1],eye8[2]),(look[0],-look[1],look[2]),32);c.data.type='PERSP';c.data.lens=lens
 cam8('10 · 庭院下沉关系',(10.9,3.56,6.84),(33.06,3.58,-2.57),21)
 cam8('11 · 体育区楼梯',(*field8(30.17,-32.),1.76),(*field8(18.,-32.),-.87),18)
 cam8('12 · B1 风雨操场',(*field8(-5.02,-23.97),-2.35),(*field8(-15.,4.),-1.95),18)
 cam8('13 · B1 游泳馆',(*field8(8.11,28.05),-2.36),(*field8(8.11,-1.),-2.95),19)
 cam8('14 · 一食堂',(*sc8Xform(*G,9.,21.9),1.817),(*sc8Xform(*G,1.,8.),1.12),18.3)
 cam8('15 · 二食堂',(*field8(22.3,-19),1.826),(*field8(5.56,-15.67),1.01),18.3)

 S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.max_bounces=6;S.cycles.use_denoising=True
 S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
 S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.38
 for scr in bpy.data.screens:
  for ar in scr.areas:
   if ar.type=='VIEW_3D':
    sp=ar.spaces.active;sp.clip_end=3000;sp.overlay.show_overlays=False
    sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.light='STUDIO'
    rv=sp.region_3d;rv.view_distance=24 if IS_INDOOR else 215;rv.view_location=(160,0,1.62) if IS_INDOOR else (-4,2,5)
    rv.view_rotation=S.camera.rotation_euler.to_quaternion();rv.view_perspective='CAMERA'
 bpy.context.preferences.filepaths.save_version=0
 file=out/(base_name+'-8.blend');bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True)
 print('PACKED',file,len(images),'maps',flush=True)
