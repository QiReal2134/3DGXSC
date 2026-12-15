"""v12 survey geometry. Author-facing XYZ = east, south, elevation (metres).
The GXM7 scene is right handed and Y-up. Convert only in emit().
No original triangles or lighting UVs are regenerated outside the work strips.
"""
from math import *
import sys, os, json, hashlib, struct, time
from collections import defaultdict, Counter
from pathlib import Path
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, Point, LineString, box as rect, MultiPolygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity
import mapbox_earcut as ear
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prepare_scene import Batch,parse,encode,blocks,xpress,duplicates,require,file_sha,sha
SOLID=8192; INTERIOR=1048576
F=(-29.,25.,.36); G=(-38.,-54.2,.36); WORLD=(0.,0.,0.)
def rot(p,a):
 x,z=p;return (x*cos(a)-z*sin(a),x*sin(a)+z*cos(a))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(p,s):return tuple(x*s for x in p)
def mix(a,b,t):return tuple(x+t*(y-x) for x,y in zip(a,b))
def unit(a):return mul(a,1./hypot(*a))
def ortho(p):return (-p[1],p[0])
def rad(a,r=1):return (cos(a)*r,sin(a)*r)
def ring(c,r,a=0,b=2*pi,n=72):return [add(c,rad(a+(b-a)*i/n,r)) for i in range(n+1)]
def arc(c,r,a=0,b=2*pi,n=72):return ring(c,r,a,b,n)
def wp(p,f):return add(f[:2],rot(p,-f[2]))
def lp(p,f):return rot(sub(p,f),f[2])
def at(p,h):return p[0],p[1],h
def local(v,f=F):
 x,z,a=f
 p=v.copy()
 p[...,0]=(v[...,0]-x)*cos(a)-(v[...,2]-z)*sin(a)
 p[...,2]=(v[...,0]-x)*sin(a)+(v[...,2]-z)*cos(a)
 return p
def wpoly(p,f):
 return affinity.translate(affinity.rotate(p,-f[2],origin=(0,0),use_radians=True),*f[:2])
def cr(points,n=12):
 # Cardinal spline with fixed endpoints, not a grid approximation.
 a=np.array([points[0],*points,points[-1]],float);q=[]
 for i in range(len(points)-1):
  A,B,C,D=a[i:i+4]
  for t in np.arange(n)/n:
   q.append(tuple(B+.5*t*(C-A+t*(2*A-5*B+4*C-D+t*(-A+3*B-3*C+D)))))
 return q+[points[-1]]
def loop(points,n=8):return cr([points[-1]]+points+points[:2],n)[n:-(n+1)]
def rq(x,z,w,d,r=.2,n=6):
 r=min(r,w/2-.00001,d/2-.00001)
 return rect(x-w/2+r,z-d/2+r,x+w/2-r,z+d/2-r).buffer(r,quad_segs=n)
def polygons(p):
 if isinstance(p,Polygon):
  if not p.is_empty and p.area>1.e-8:yield orient(p,sign=1.)
 elif hasattr(p,'geoms'):
  for q in p.geoms:yield from polygons(q)
def triang(p):
 for q in polygons(p):
  rings=[np.array(r.coords[:-1],float) for r in [q.exterior,*q.interiors]]
  pts=np.vstack(rings);ends=np.cumsum([len(r) for r in rings],dtype='uint32')
  t=ear.triangulate_float64(pts,ends).reshape((-1,3))
  yield pts,t,rings
def compact(b,keep):
 t=b.t[keep]
 if len(t)==len(b.t):return
 if not len(t):b.v=b.v[:0];b.t=t;return
 u,v=np.unique(t.ravel(),return_inverse=True);b.v=b.v[u];b.t=v.reshape(t.shape).astype('<u4')
def cut(b,selection,frame=WORLD,group=0):
 if not len(b.t):return
 v=b.v[:,:3] if frame==WORLD else local(b.v[:,:3],frame)
 if group:
  assert len(v)%group==0,(b.name,len(v),group)
  mask=selection(v.reshape((-1,group,3)).mean(1))
  compact(b,~mask[b.t[:,0]//group])
 else:compact(b,~selection(v[b.t].mean(1)))
def shift(b,d,mask=None):
 if mask is None:mask=slice(None)
 b.v[mask,:3]+=np.array([d[0],d[2],d[1]])
 b.v[mask,8:]=-1
def split(p,n):return [mix(a,b,i/n) for a,b in zip(p,p[1:]) for i in range(n)]+[p[-1]]
def cutpoly(b,shape,hs=(-1.e5,1.e5),frame=WORLD):
 # Subtract an exact vertical footprint, interpolating the original UV,
 # normal and lightmap barycentrically, including the vertical side faces.
 if not len(b.t):return
 shape=wpoly(shape,frame)
 xs,zs,xe,ze=shape.bounds
 T=b.v[b.t,:3];mi=T.min(1);ma=T.max(1)
 nearby=(ma[:,0]>=xs)&(mi[:,0]<=xe)&(ma[:,2]>=zs)&(mi[:,2]<=ze)&(mi[:,1]>=hs[0]-.0001)&(ma[:,1]<=hs[1]+.0001)
 ids=np.flatnonzero(nearby);pts=[]
 for i in ids:
  q=T[i,:,::2].astype(float);poly=Polygon(q);vt=b.v[b.t[i]].astype(float)
  if poly.area>1.e-7:
   if not poly.intersects(shape):nearby[i]=False;continue
   R=poly.difference(shape)
   if R.is_empty:continue
   inv=np.linalg.inv(np.c_[q,np.ones(3)])
   for xy,t,_ in triang(R):
    w=np.c_[xy,np.ones(len(xy))]@inv
    uv=w@vt
    if not poly.exterior.is_ccw:t=t[:,::-1]
    pts.extend(uv[t])
  else:
   u=q.max(0)-q.min(0);k=int(np.argmax(u))
   if u[k]<1e-6:nearby[i]=bool(shape.covers(Point(q[0])));continue
   a=q[q[:,k].argmin()];c=q[q[:,k].argmax()];line=LineString([a,c])
   if not line.intersects(shape):nearby[i]=False;continue
   parts=line.difference(shape)
   if parts.is_empty:continue
   uv=np.c_[q[:,k],vt[:,1]];poly=Polygon(uv)
   if poly.area<1e-10:continue
   inv=np.linalg.inv(np.c_[uv,np.ones(3)])
   for l in sh.get_parts(parts):
    t0=min(p[k] for p in l.coords);t1=max(p[k] for p in l.coords)
    for xy,t,_ in triang(poly.intersection(rect(t0,-200,t1,200))):
     v=(np.c_[xy,np.ones(len(xy))]@inv)@vt
     if not poly.exterior.is_ccw:t=t[:,::-1]
     pts.extend(v[t])
 compact(b,~nearby)
 if pts:
  q=np.array(pts,'<f4').reshape(-1,10);j=len(b.v)
  b.v=np.vstack([b.v,q]);b.t=np.vstack([b.t,j+np.arange(len(q),dtype='<u4').reshape(-1,3)])
def uvscale(m):
 return {'grass':1.45,'grass2':1.45,'archStone':2.45,'stone':2.8,'archPaving':2.82,'lo8Polish':3.1,'b8Pave':2.5,'archClad':2.95,'sportMesh':1.,'archSoffit':3.2,'oak':1.94,'maple':1.8,'wood':2.4}.get(m,2.5)

class Model:
 def __init__(self,s):
  self.s=s;self.removed=set();self.lib={};self.layers=defaultdict(list);self.added=[];self.stats={}
  for b in s:
   if b.header[0]==0:self.lib.setdefault(b.material,b.header[:])
  self.group('12  现场校正')
 def group(self,n,frame=WORLD,zone=0):
  self.label=n;self.frame=frame;self.zone=zone;return self
 def mat(self,key,ref,color=None,solid=None,flags=0,clear=0,**kwargs):
  h=self.lib[ref].copy()
  if color:
   if type(color)==str:
    vals=[int(color.lstrip('#')[i:i+2],16)/255 for i in (0,2,4)]
    color=[v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in vals]
   h[9:12]=color
  if solid is not None:h[1]=(h[1]&~SOLID)|(SOLID if solid else 0)
  h[1]=(h[1]|flags)&~clear
  for k,v in kwargs.items():h[{'rough':12,'metal':13,'alpha':14,'cutoff':15,'emission':16,'spec':17,'nscale':18}[k]]=v
  self.lib[key]=h
 def drop(self,*args):
  for x in args:
   if type(x)==str:self.removed.update(i for i,b in enumerate(self.s) if b.name.startswith(x))
   elif type(x)==int:self.removed.add(x)
   else:self.removed.update(x)
 def face(self,p,m,uv=None,norm=None):
  if len(p)<3:return
  self.layers[(self.label,self.frame,self.zone,m,len(p))].append((p,uv,norm))
 def loft(self,p,q,m,ends=True,caps=True,closed=True):
  # First section p counterclockwise viewed from the second section q.
  n=len(p)
  for i in range(n if closed else n-1):
   j=(i+1)%n;self.face([p[i],p[j],q[j],q[i]],m)
  if caps:
   for face in (p[::-1],q):
    for i in range(2,n):self.face([face[0],face[i-1],face[i]],m)
 def prism(self,p,y0,y1,m,cap=True,base=True,sides=True):
  if not hasattr(p,'geom_type'):p=Polygon(p)
  if p.is_empty:return
  if not p.is_valid:p=sh.make_valid(p)
  top=y1 if callable(y1) else lambda x,z:y1
  bot=y0 if callable(y0) else lambda x,z:y0
  for pts,t,rings in triang(p):
   v=[at(k,top(*k)) for k in pts];u=[at(k,bot(*k)) for k in pts]
   for a,b,c in t:
    if cap:self.face([v[a],v[b],v[c]],m)
    if base:self.face([u[c],u[b],u[a]],m)
   if sides:
    for r in rings:
     for a,b in zip(r,np.roll(r,-1,axis=0)):self.face([at(a,bot(*a)),at(b,bot(*b)),at(b,top(*b)),at(a,top(*a))],m)
 def sheet(self,p,h,m):self.prism(p,h,h,m,base=False,sides=False)
 def wallshape(self,p,o,u,d0,d1,m):
  # Extrude a local drawing (u, elevation), +depth to the right-hand normal.
  d=ortho(u)
  def xyz(k,y):return at(add(o,add(mul(u,k[0]),mul(d,y))),k[1])
  if not hasattr(p,'geom_type'):p=Polygon(p)
  if not p.is_valid:p=sh.make_valid(p)
  for pts,t,rings in triang(p):
   a=[xyz(k,d0) for k in pts];b=[xyz(k,d1) for k in pts]
   for i,j,k in t:
    self.face([a[i],a[j],a[k]],m)
    if d0!=d1:self.face([b[k],b[j],b[i]],m)
   if d0!=d1:
    for r in rings:
     for k,l in zip(r,np.roll(r,-1,axis=0)):self.face([xyz(k,d1),xyz(l,d1),xyz(l,d0),xyz(k,d0)],m)
 def box(self,x,z,h,w,d,t,m,a=0):
  assert w>0 and t>0 and d>0,(x,z,h,w,d,t,m)
  p=[(x+u*w*cos(a)-v*d*sin(a),z+u*w*sin(a)+v*d*cos(a)) for u,v in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
  A=[at(k,h) for k in p];B=[at(k,h+t) for k in p];self.face(A[::-1],m);self.face(B,m);self.loft(A,B,m,caps=False)
 def bar(self,a,b,y0,y1,w,m,ext=0):
  p=mix(a,b,.5);self.box(*p,y0,dist(a,b)+ext,w,y1-y0,m,atan2(b[1]-a[1],b[0]-a[0]))
 def cyl(self,x,z,h,r,t,m,n=20,r2=None,smooth=True,cap=True):
  self.pipe((x,z,h),(x,z,h+t),r,m,n,r2,smooth,cap)
 def pipe(self,a,b,r,m,n=9,r2=None,smooth=True,cap=True):
  if dist(a,b)<1.e-6:return
  if r2 is None:r2=r
  dx,dz,dy=w=unit(sub(b,a))
  if abs(dy)>.999:u=(1.,0.,0.)
  else:u=unit((-dz,dx,0.))
  def cross3(a,b):
   x,y,z=a;X,Y,Z=b;return (y*Z-z*Y,z*X-x*Z,x*Y-y*X)
  v=unit(cross3(w,u));u=cross3(v,w)
  V=[add(mul(u,cos(i*tau/n)),mul(v,sin(i*tau/n))) for i in range(n)]
  p=[add(a,mul(q,r)) for q in V];q=[add(b,mul(k,r2)) for k in V]
  d=(r-r2)/dist(a,b);N=[unit(add(k,mul(w,d))) for k in V]
  for i in range(n):
   j=(i+1)%n
   self.face([p[i],p[j],q[j],q[i]],m,norm=[N[i],N[j],N[j],N[i]] if smooth else None)
  if cap:
   for face in (p[::-1],q):
    for i in range(2,n):self.face([face[0],face[i-1],face[i]],m)
 def tube(self,p,r,m,n=9,cap=True):
  for i,(a,b) in enumerate(zip(p,p[1:])):
   if dist(a,b)>.00001:
    self.pipe(a,b,r,m,n,cap=cap and (i==0 or i==len(p)-2))
 def line(self,p,y0,y1,w,m):
  self.prism(LineString(p).buffer(w/2,cap_style=2,join_style=2),y0,y1,m)
 def fillet(self,p,r,m,n=10):
  self.tube(p,r,m,n)
 def blob(self,o,d,m,n=10,levels=5,twist=.0):
  q=[]
  for i in range(levels+1):
   a=-pi/2+i*pi/levels
   p=[add(o,(d[0]*cos(a)*cos(tau*j/n+i*twist),d[1]*cos(a)*sin(tau*j/n+i*twist),d[2]*sin(a))) for j in range(n)]
   if i:
    for j in range(n):
     k=(j+1)%n
     if i!=1:self.face([q[j],q[k],p[k]],m)
     if i!=levels:self.face([q[j],p[k],p[j]],m)
   q=p
 def object(self,b,name=None):
  if name:b.header[5]=name.encode()
  self.added.append(b)
 def emit(self):
  prepared=defaultdict(list)
  for (label,(x,z,a),zone,key,n),faces in self.layers.items():
   points,uv,norm=zip(*faces)
   p=np.asarray(points,float)
   require(n in [3,4],f'non planar fan {key} {label} {n}')
   N=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);N/=np.maximum(1.e-18,np.linalg.norm(N,axis=1)[:,None])
   N=np.repeat(N[:,None,:],n,axis=1)
   scl=uvscale(self.lib[key][6].split(b'\0',1)[0].decode())
   # Drop the dominant normal axis as a single decision. Independent
   # thresholds lose one dimension on sloped extruded letter outlines.
   axis=np.argmax(np.abs(N),axis=-1)
   uu=np.where(axis==0,p[:,:,1],p[:,:,0])
   vv=np.where(axis==2,p[:,:,1],-p[:,:,2])
   UV=np.stack([uu,vv],-1)/scl
   for i,v in enumerate(uv):
    if v is not None:UV[i]=v
   for i,v in enumerate(norm):
    if v is not None:N[i]=v
   p=p.reshape(-1,3);N=N.reshape(-1,3)
   v=np.full((len(p),10),-1.,'<f4')
   v[:,0]=x+p[:,0]*cos(a)+p[:,1]*sin(a);v[:,1]=p[:,2];v[:,2]=z+p[:,1]*cos(a)-p[:,0]*sin(a)
   v[:,3]=N[:,0]*cos(a)+N[:,1]*sin(a);v[:,4]=N[:,2];v[:,5]=N[:,1]*cos(a)-N[:,0]*sin(a)
   v[:,6:8]=UV.reshape(-1,2)
   cells=np.array([(0,2,1),(0,3,2)][:n-2],'<u4')
   t=(np.arange(len(faces),dtype='<u4')[:,None,None]*n+cells).reshape(-1,3)
   prepared[(label,key,zone)].append((v,t))
  out=[]
  for (name,m,zone),batches in prepared.items():
   h=self.lib[m].copy()
   h[0]=0;h[1]=(h[1]&~(INTERIOR|0x400000))|zone
   nm=name+' · '+m
   assert len(nm.encode('utf8'))<=95,nm
   h[5]=nm.encode('utf8')
   vv=[];tt=[];j=0
   for v,t in batches:vv.append(v);tt.append(t+j);j+=len(v)
   b=Batch(h,np.vstack(vv),np.vstack(tt))
   p=b.v[b.t,:3];A=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);ok=np.linalg.norm(A,axis=1)>1e-9
   compact(b,ok)
   if not len(b.t):continue
   assert np.isfinite(b.v).all()
   h[2:5]=[len(b.v),len(b.t),len(b.t)];out.append(b)
  self.stats.update(removed_groups=len(self.removed),new_groups=len(out)+len(self.added),new_triangles=sum(len(b.t) for b in out+self.added))
  return [b for j,b in enumerate(self.s) if j not in self.removed and len(b.t)]+self.added+out


def restore_cut_charts(scene):
 # Opening a passage can leave micron-wide slivers at an old boundary.
 # At map-scale float32 precision their interpolated UVs may quantise
 # to a line. Split just those face corners and map in a local tangent
 # frame. No points, triangle winding, lightmap corners or flags change.
 counts={}
 for b in scene:
  if b.flags & (1|2|8|16|32|131072) or not b.t.size:continue
  q=b.v[b.t].astype('f8')
  d=q[:,1:]-q[:,:1]
  n=np.cross(d[:,0,:3],d[:,1,:3])
  a=np.linalg.norm(n,axis=-1)
  jac=np.abs(d[:,0,6]*d[:,1,7]-d[:,1,6]*d[:,0,7])
  ids=np.flatnonzero((a>1.5e-10)&(jac<np.maximum(2.0e-10,8e-6*a)))
  if not len(ids):continue
  counts[b.name]=len(ids)
  corners=q[ids].copy()
  # Pivot at the corner opposite the longest edge. Put that edge along
  # the U axis; the third height is measured in double precision.
  for k,i in enumerate(ids):
   p=q[i,:,:3]
   j=int(np.argmax(np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=-1)))
   e=p[(j+1)%3]-p[j]
   length=np.linalg.norm(e)
   other=(j+2)%3
   scale=max(1./uvscale(b.material),np.sqrt(1.e-8/a[i]))
   corners[k,j,6:8]=[0.,0.]
   corners[k,(j+1)%3,6:8]=[length*scale,0.]
   corners[k,other,6:8]=[np.dot(p[other]-p[j],e)/length*scale,a[i]/length*scale]
  start=len(b.v)
  b.v=np.vstack((b.v,corners.reshape(-1,10).astype('<f4')))
  b.t=b.t.copy()
  b.t[ids]=np.arange(start,len(b.v),dtype='<u4').reshape(-1,3)
 return counts
