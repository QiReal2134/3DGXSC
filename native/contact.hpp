#pragma once
// Static triangle narrow phase, shared by the walker and the inspection drone.
// Closest segment-to-triangle pair: both end caps, all three edge pairs and
// a possible interior plane crossing. No world-axis wall approximation.
namespace contact9 {
struct Pair {V3 delta;float d2=1.e9f;};
inline V3 closest(V3 p,const Triangle7&t){
 const V3 ab=t.e,ac=t.f,ap=p-t.o;
 const float d1=dot(ab,ap),d2=dot(ac,ap);if(d1<=0&&d2<=0)return t.o;
 const V3 bp=ap-ab;
 const float d3=dot(ab,bp),d4=dot(ac,bp);if(d3>=0&&d4<=d3)return t.o+ab;
 const float vc=d1*d4-d3*d2;
 if(vc<=0&&d1>=0&&d3<=0)return t.o+ab*(d1/std::max(1e-20f,d1-d3));
 const V3 cp=ap-ac;
 const float d5=dot(ab,cp),d6=dot(ac,cp);if(d6>=0&&d5<=d6)return t.o+ac;
 const float vb=d5*d2-d1*d6;
 if(vb<=0&&d2>=0&&d6<=0)return t.o+ac*(d2/std::max(1e-20f,d2-d6));
 const float va=d3*d6-d5*d4;
 if(va<=0&&d4>=d3&&d5>=d6)return t.o+ab+(ac-ab)*((d4-d3)/std::max(1e-20f,(d4-d3)+(d5-d6)));
 float inv=1.f/std::max(1.e-20f,va+vb+vc);
 return t.o+ab*(vb*inv)+ac*(vc*inv);
}
inline Pair measure(V3 a,V3 b,const Triangle7&t){
 Pair r;
 auto take=[&](V3 d){float x=dot(d,d);if(x<r.d2)r={d,x};};
 take(a-closest(a,t));V3 ax=b-a;float ls=dot(ax,ax);if(ls<1.e-13f)return r;
 take(b-closest(b,t));
 V3 normal=cross(t.e,t.f);float h=dot(ax,normal);
 if(std::abs(h)>1.e-11f){
  float s=dot(t.o-a,normal)/h;
  if(s>0.f&&s<1.f){V3 p=a+ax*s;take(p-closest(p,t));}
 }
 auto edge=[&](V3 p,V3 d){
  V3 off=a-p;
  float l=dot(d,d);if(l<1.e-17f)return;
  float db=dot(ax,d),da=dot(ax,off),dc=dot(d,off),det=ls*l-db*db;
  float u=det>1.e-15f?limit7((db*dc-da*l)/det):0.f;
  float v=limit7((db*u+dc)/l);u=limit7((db*v-da)/ls);
  take(off+ax*u-d*v);
 };
 edge(t.o,t.e);edge(t.o,t.f);edge(t.o+t.e,t.f-t.e);return r;
}
template<class Fn> inline void nearbyTree(const RayTree7& tree,V3 lo,V3 hi,Fn fn){
 if(tree.nodes.empty())return;
 int stack[64];int n=1;stack[0]=0;
 while(n){
  auto& node=tree.nodes[stack[--n]];const auto& b=node.b;
  if(b.mn.x>hi.x||b.mn.y>hi.y||b.mn.z>hi.z||b.mx.x<lo.x||b.mx.y<lo.y||b.mx.z<lo.z)continue;
  if(!node.n){stack[n++]=node.start;stack[n++]=node.start+1;continue;}
  for(int i=node.start;i<node.start+node.n;i++)fn(tree.tris[i]);
 }
}
template<class Fn> inline void nearby(int room,V3 lo,V3 hi,Fn fn){
 nearbyTree(physics7[room],lo,hi,fn);
 if(!room)nearbyTree(fixturePhysics,lo,hi,fn);
}
// The swept volume of a sphere is a capsule. A prefix of the centre
// segment intersects the inflated triangle iff its minimum distance is <= r.
// This predicate is monotone even for a thin corner or a grazing edge pair.
struct Impact11 {float fraction=1;V3 normal{};bool hit=false;};
inline Impact11 sweepTree(const RayTree7& tree,V3 start,V3 travel,float radius,float ignoreBelow){
 Impact11 result;
 float length=len(travel);if(length<1.e-7f||tree.nodes.empty())return result;
 V3 inv;for(int i=0;i<3;i++)inv[i]=1.f/(std::abs(travel[i])<1.e-12f?1.e-12f:travel[i]);
 int stack[64],count=1;stack[0]=0;const float rr=radius*radius;
 while(count){
  const auto& node=tree.nodes[stack[--count]];
  Bounds7 box=node.b;box.mn-=V3(radius);box.mx+=V3(radius);
  if(RayTree7::intersectBox(box,start,inv,0,result.fraction)>result.fraction)continue;
  if(!node.n){stack[count++]=node.start;stack[count++]=node.start+1;continue;}
  for(int i=node.start;i<node.start+node.n;i++){
   const auto& t=tree.tris[i];
   if(t.o.y+std::max(0.f,std::max(t.e.y,t.f.y))<=ignoreBelow)continue;
   if(measure(start,start+travel*result.fraction,t).d2>rr)continue;
   float lo=0,hi=result.fraction;
   V3 begin=start-closest(start,t);
   if(dot(begin,begin)<=rr){
    // Never trap a joint, camera or ball which is already separating.
    if(dot(travel,begin)>=-1.e-9f)continue;
    hi=0;
   }else{
    // <= 0.2 mm positional error for normal camera and gameplay sweeps.
    for(int j=0;j<17&&(hi-lo)*length>.00018f;j++){
     float mid=(lo+hi)*.5f;
     if(measure(start,start+travel*mid,t).d2>rr)lo=mid;else hi=mid;
    }
   }
   V3 contact=start+travel*lo;
   V3 delta=contact-closest(contact,t);
   result.normal=dot(delta,delta)>1.e-14f?unit(delta):-travel/length;
   result.fraction=lo;result.hit=true;
   if(hi==0)return result;
  }
 }
 return result;
}
inline Impact11 sweep(int room,V3 start,V3 travel,float radius,float ignoreBelow=-1.e8f){
 auto hit=sweepTree(physics7[room],start,travel,radius,ignoreBelow);
 if(!room&&!fixturePhysics.nodes.empty()){
  auto moving=sweepTree(fixturePhysics,start,travel,radius,ignoreBelow);
  if(moving.hit&&(!hit.hit||moving.fraction<hit.fraction))return moving;
 }
 return hit;
}
// Limit corrections along the incoming motion, so an imperfect spawn or a
// legacy mesh seam cannot eject the player across an aisle. Normal motion
// is removed but the complete tangential component is kept.
inline V3 slide(int room,V3 origin,V3 delta,float low,float high,float radius,bool upright){
 if(dot(delta,delta)<1.e-13f)return origin;
 V3 p=origin+delta;
 const float skin=.0018f,rad=radius+skin;
 for(int it=0;it<4;++it){
  V3 a=p+V3(0,low,0),b=p+V3(0,high,0),move=p-origin,fix{};
  float worst=.000007f;
  nearby(room,a-V3(rad),b+V3(rad),[&](const Triangle7&t){
   auto q=measure(a,b,t);if(q.d2>=rad*rad)return;
   float dist=std::sqrt(std::max(q.d2,0.f));
   V3 n=dist>.00001f?q.delta/dist:unit(cross(t.e,t.f));
   if(dist<=.00001f&&dot(n,move)>0)n=-n;
   float factor=1;
   if(upright){n.y=0;factor=len(n);if(factor<.10f)return;n=n/factor;}
   float towards=-dot(move,n);if(towards<=.000007f)return;
   float depth=std::min(towards,(rad-dist)/factor);
   if(depth>worst){worst=depth;fix=n*depth;}
  });
  if(dot(fix,fix)<1e-12f)break;
  p+=fix;
 }
 return p;
}
inline void flyStep(int room,V3&eye,V3&velocity,float dt){
 constexpr float r=.155f;
 int n=std::max(1,int(std::ceil(len(velocity)*dt/.068f)));
 for(int i=0;i<n;i++){
  V3 delta=velocity*(dt/n),before=eye;
  eye=slide(room,eye,delta,0,0,r,false);
  eye.x=limit7(eye.x,-150.f,153.f);eye.z=limit7(eye.z,-150.f,146.f);eye.y=limit7(eye.y,-5.2f,152.f);
  V3 lost=delta-(eye-before);
  if(dot(lost,lost)>1.e-9f){V3 nrm=unit(lost);velocity-=nrm*std::max(0.f,dot(nrm,velocity));}
 }
}
}
