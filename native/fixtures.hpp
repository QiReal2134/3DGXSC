#pragma once
// v12 classroom coordinates. State is per instance, not per material.
// phase=0 is the authored pose: open door, closed window, writing visible.
namespace fixtures12 {
enum Kind {FrontDoor,BackDoor,WindowA,WindowB,WindowC,Blackboard,Mural,Display,
           CurtainAL,CurtainAR,CurtainBL,CurtainBR,CurtainCL,CurtainCR,Fan,Count};
constexpr int rooms=1+int(copy8.size()),total=Count*rooms;
#include "eraser.hpp"
constexpr float reach=2.85f,slide=.566f,hingeZ=-16.154f,glassZ=-24.693f,leafSpan=1.233f;
constexpr float low=6.4528f,high=7.93f,halfPane=.647f;
inline V3 shift(int room){return room?copy8[room-1]:V3{};}
inline float mid(int kind){return 25.45f-3.45f*(kind-WindowA);}
inline bool isCurtain(int k){return k>=CurtainAL&&k<=CurtainCR;}
inline float curtainSide(int k){return (k-CurtainAL)%2?1.f:-1.f;}
inline float curtainMid(int k){return mid(WindowA+(k-CurtainAL)/2);}
// All six originals have 73 pleat samples per row, outer jamb to seam.
// Unfold the gathered edge, keep the original depth ripples and lower the
// tied, short panels to the sill. Opposite hems overlap by 12 mm at full draw.
inline V3 curtainPose(int k,V3 p,float u,float t){
 float sign=curtainSide(k);
 p.x=mix7(p.x,curtainMid(k)+sign*(1.349f-1.355f*u),t);
 if(k!=CurtainAR&&k!=CurtainCL)p.y-=.249f*t*limit7((8.5535f-p.y)/1.94f);
 p.z+=.006f*sign*u*t;
 return p;
}
// Keep a lightweight physical silhouette for each fabric. Mesh extraction
// fills these from the actual edge vertices, also used for reticle tests.
struct Drapery {
 static constexpr int columns=73,rows=24;
 static constexpr int samples[]={0,5,8,11,14,17,20,23};
 V3 edge[std::size(samples)][2]{};
 bool ready=false;
 template<class F> void triangles(int k,float t,F emit)const{
  if(!ready)return;
  V3 a{},b{};
  for(int i=0;i<int(std::size(samples));++i){
   V3 c=curtainPose(k,edge[i][0],0,t),d=curtainPose(k,edge[i][1],1,t);
   if(i){emit(a,b,c);emit(c,b,d);}
   a=c;b=d;
  }
 }
};
inline std::array<Drapery,CurtainCR-CurtainAL+1> drapery;
inline V3 hinge(int k){return {k==FrontDoor?26.364f:17.256f,0,hingeZ};}
inline float side(int k){return k==FrontDoor?-1.f:1.f;}
struct Leaf {
 V3 axis,normal;
 Leaf(int kind,float phase){
  float a=side(kind)*phase*PI7*.5f;
  axis={std::sin(a),0,std::cos(a)};normal={axis.z,0,-axis.x};
 }
 V3 turn(V3 p)const{return normal*p.x+V3(0,p.y,0)+axis*p.z;}
};
struct State {
 float phase=0;
 bool goal=false,dragged=false;
 bool moving()const{return dragged;}
};
struct RoomActions {
 std::array<State,total> state{};
 Eraser eraser;
 int tool=0,trayTool=-1,nib=1;
 bool boardAim()const{return aim>=0&&(aim%Count==Blackboard||aim%Count==Mural);}
 int shownTool()const{return held<0&&onTray?trayTool:tool;}
 int aim=-1,held=-1;
 V3 hit{},grip{};
 float blocked=0,dragX=0,dragY=0;
 double fanTime=0;
 u32 revision=1;
 bool enabled=false,onTray=false,dirty=false;
 bool mechanical()const{return held>=0&&(held%Count<=WindowC||isCurtain(held%Count)||held%Count==Fan);}
 bool boardHeld()const{return held>=0&&(held%Count==Blackboard||held%Count==Mural);}
 // Presentation and collision use the very same hinge angle and slide.
 void rebuild()const{
  auto& tree=fixturePhysics;tree.tris.clear();
  auto slab=[&](V3 a,V3 along,float height,V3 thickness){
   V3 y(0,height,0);
   auto quad=[&](V3 o,V3 u,V3 v){tree.push(o,o+u,o+u+v);tree.push(o,o+u+v,o+v);};
   quad(a,along,y);quad(a+thickness,along,y);
   quad(a,thickness,y);quad(a+along,thickness,y);
   quad(a,along,thickness);quad(a+y,along,thickness);
  };
  for(int r=0;r<rooms;r++){
   V3 off=shift(r);
   for(int k=FrontDoor;k<=BackDoor;k++){
    Leaf leaf(k,state[r*Count+k].phase);
    V3 base=hinge(k)+off+V3(0,5.505f,0);
    slab(base-leaf.normal*.027f,leaf.axis*leafSpan,2.143f,leaf.normal*.054f);
    slab(base+leaf.axis*.93f-leaf.normal*.105f+V3(0,.90f,0),leaf.axis*.18f,.16f,leaf.normal*.21f);
   }
   for(int k=WindowA;k<=WindowC;k++){
    float opening=slide*state[r*Count+k].phase;
    for(float sign:{-1.f,1.f}){
     V3 bar=off+V3(mid(k)+sign*opening,low,glassZ);
     slab(bar+V3(0,0,.003f),{sign*halfPane,0,0},high-low,{0,0,.008f});
     slab(bar+V3(0,0,-.047f),{sign*.061f,0,0},high-low,{0,0,.126f});
    }
   }
   for(int k=CurtainAL;k<=CurtainCR;k++)
    drapery[k-CurtainAL].triangles(k,state[r*Count+k].phase,[&](V3 a,V3 b,V3 c){
     tree.push(a+off,b+off,c+off);
    });
  }
  tree.build();
 }
 void attach(){enabled=true;rebuild();}
 // A high-polling-rate mouse may deliver many packets in one frame. Test
 // the sweep on each packet, but rebuild the BVH only before a query/tick.
 void flush(){if(dirty){rebuild();dirty=false;}}
 // Refuse a sweep into the player, but allow a flush door to move away.
 static bool obstructs(int id,float a,float b,V3 feet){
  int k=id%Count;V3 p=feet-shift(id/Count)-hinge(k);
  if(p.y>7.65f||p.y+walk7::Body::stature<5.50f)return false;
  p.y=0;
  auto gap=[&](float phase){
   Leaf leaf(k,phase);
   float z=dot(p,leaf.axis),x=std::abs(dot(p,leaf.normal));
   float dz=z-limit7(z,0,leafSpan),handle=z-limit7(z,.93f,1.11f);
   return std::min(std::hypot(dz,std::max(0.f,x-.027f)),std::hypot(handle,std::max(0.f,x-.105f)));
  };
  float end=gap(b);
  return end<walk7::Body::hull+.009f&&end<gap(a)-.000001f;
 }
 void release(){
  if(boardHeld())eraser.lift();
  if(mechanical()&&state[held].dragged){
   state[held].dragged=false;flush();++revision; // finish deferred sun shadows
  }
  held=-1;
 }
 void contact(){
  if(!boardHeld())return;
  if(aim==held&&!onTray)eraser.wipe(held,hit,tool,nib);
  else eraser.lift(); // no joining two strokes across a rail or a different board
 }
 void begin(V3 dir){
  if(!enabled||aim<0||held>=0)return;
  int k=aim%Count;blocked=0;
  if(k==Display){
   auto& s=state[aim];s.goal=!s.goal;s.phase=float(s.goal);++revision;return;
  }
  held=aim;grip=hit+shift(held/Count);
  if(boardHeld()){if(onTray)tool=trayTool;contact();return;}
  if(k<=BackDoor){
   // Project the latch's closing displacement (side,0,-1) onto screen
   // right and towards the walker. Pushing from the hall reverses pulling
   // from inside; front and rear hinges are mirrored.
   V3 f=unit({dir.x,0,dir.z});
   dragX=(-side(k)*f.z-f.x)/260.f;
   dragY=(f.z-side(k)*f.x)/260.f;
  }else if(k==Fan){
   dragX=0;dragY=-1.f/240.f;
  }else if(isCurtain(k)){
   dragX=-curtainSide(k)*(dir.z>0?-1.f:1.f)/300.f;dragY=0;
  }else{
   // Grab either meeting rail; dragging outwards separates the pair.
   float across=(hit.x-mid(k))*(dir.z>0?-1.f:1.f);
   dragX=(across<-.025f?-1.f:1.f)/220.f;dragY=0;
  }
 }
 void drag(float dx,float dy,V3 feet){
  if(!mechanical())return;
  auto& s=state[held];
  float end=limit7(s.phase+dx*dragX+dy*dragY);
  if(end<.00001f)end=0;else if(end>.99999f)end=1;
  if(end==s.phase)return;
  blocked=0;
  if(held%Count<=BackDoor){
   // Adaptively substep even a one-packet flick. Stop at the last safe
   // angle, not at an endpoint; reverse input takes effect immediately.
   int steps=int(std::ceil(std::abs(end-s.phase)*128.f));
   float safe=s.phase;
   for(int i=1;i<=steps;++i){
    float b=mix7(s.phase,end,float(i)/steps);
    if(obstructs(held,safe,b,feet)){
     for(int j=0;j<8;j++){
      float m=(safe+b)*.5f;
      if(obstructs(held,safe,m,feet))b=m;else safe=m;
     }
     end=safe;blocked=1.05f;break;
    }
    safe=b;
   }
  }
  if(end!=s.phase){s.phase=end;s.dragged=true;dirty|=held%Count!=Fan;++revision;}
 }
 void tick(float dt,V3 feet){
  if(!enabled)return;
  fanTime+=dt;
  blocked=std::max(0.f,blocked-dt);
  flush();
  V3 d=feet+V3(0,walk7::Body::eye,0)-grip;
  if(mechanical()&&dot(d,d)>reach*reach)release();
 }
 // Cast through the actual view centre, but measure reach from the walker,
 // never from the end of the third-person boom. Reject obscured targets.
 int pick(V3 eye,V3 head,V3 dir){
  if(!enabled)return -1;
  onTray=false;trayTool=-1;
  float best=len(eye-head)+reach+.01f;int result=-1;
  for(int r=0;r<rooms;r++){
   V3 off=shift(r),h=head-off,o=eye-off;
   if(h.x<13.5f||h.x>30.5f||h.z< -27.7f||h.z> -11.9f||h.y<5.1f||h.y>9.03f)continue;
   auto candidate=[&](int k,float t,float d,float allowance,int pickup=-1){
    if(t<.025f||t>=best)return;
    V3 q=o+dir*t,path=q-h;
    if(dot(path,path)>reach*reach||dot(path,dir)<-.035f)return;
    // Account only for the target's own thickness: lever, rail or trim.
    float pad=std::min(allowance/std::abs(d),allowance*2.5f);
    if(ray7(0,eye,dir,t)<t-pad)return;
    float l=len(path);if(l>.01f&&ray7(0,head,path/l,l)<l-pad)return;
    result=r*Count+k;best=t;hit=q;onTray=pickup>=0;trayTool=pickup;
   };
   auto plane=[&](int k,V3 centre,V3 across,float width,float height,float allowance,int pickup=-1){
    V3 n={across.z,0,-across.x};float d=dot(n,dir);
    if(std::abs(d)<.0001f)return;
    float t=dot(n,centre-o)/d;
    V3 delta=o+dir*t-centre;
    if(std::abs(dot(delta,across))<=width&&std::abs(delta.y)<=height)candidate(k,t,d,allowance,pickup);
   };
   // Look up at a hub, not the full swept disc of the rotating blades.
   if(dir.y>.01f&&h.y<8.57f){
    float t=(8.61f-o.y)/dir.y;
    V3 q=o+dir*t;
    for(float x:{20.372f,23.655f})for(float z:{-21.919f,-19.093f}){
     float dx=q.x-x,dz=q.z-z;
     if(dx*dx+dz*dz<=.18f*.18f)candidate(Fan,t,dir.y,.086f);
    }
   }
   if(h.z> -19.3f&&h.z< -16.43f)
    for(float x:{24.81f,18.826f})plane(Fan,{x,6.567f,-16.432f},{1,0,0},.100f,.097f,.044f);
   if(h.z> -19.1f){
    for(int k=FrontDoor;k<=BackDoor;k++){
     V3 pivot=hinge(k)+V3(0,6.58f,0);
     Leaf leaf(k,state[r*Count+k].phase);
     plane(k,pivot+leaf.axis*(leafSpan*.5f),leaf.axis,leafSpan*.5f+.036f,1.09f,.121f);
     // The open doorway itself remains a convenient close target.
     plane(k,pivot+V3(side(k)*.607f,0,0),{1,0,0},.616f,1.09f,.105f);
    }
   }
   if(h.z< -21.4f&&h.z>glassZ-reach-.05f){
    // The reticle and dynamic BVH share the drape silhouette. Never let
    // the convenient, generous glass target win through the drawn fabric.
    if(h.z>glassZ)for(int k=CurtainAL;k<=CurtainCR;k++){
     drapery[k-CurtainAL].triangles(k,state[r*Count+k].phase,[&](V3 a,V3 b,V3 c){
      V3 u=b-a,v=c-a,n=cross(dir,v);float det=dot(u,n);
      if(std::abs(det)<1.e-8f)return;
      V3 s=o-a;float x=dot(s,n)/det;if(x<-.00001f||x>1.00001f)return;
      V3 e=cross(s,u);float y=dot(dir,e)/det;if(y<-.00001f||x+y>1.00001f)return;
      candidate(k,dot(v,e)/det,1.f,.065f);
     });
    }
    for(int k=WindowA;k<=WindowC;k++)
     plane(k,{mid(k),7.19f,glassZ+.018f},{1,0,0},1.34f,.765f,.34f);
   }
   if(h.x>24.f&&h.x<27.2f){
    plane(Blackboard,{27.1695f,7.1665f,-19.465f},{0,0,1},1.196f,.67f,.055f);
    // Front face of the 15 cm eraser on the tray; allow a small margin
    // around its thin felt edge. Picking it up must not wipe the tray.
    plane(Blackboard,{27.0745f,6.499f,-19.16f},{0,0,1},.111f,.047f,.13f,0);
    for(int i=0;i<4;i++)
     plane(Blackboard,{27.096f,6.49f,Eraser::chalkZ[i]},{0,0,1},.064f,.038f,.12f,i+1);
    plane(Display,{27.224f,7.174f,-21.831f},{0,0,1},1.12f,.625f,.05f);
   }
   if(h.x>16.65f&&h.x<19.55f)
    plane(Mural,{16.6735f,7.198f,-20.497f},{0,0,1},2.245f,.67f,.045f);
  }
  return result;
 }
 int prompt()const{
  int id=held>=0?held:aim;
  if(blocked>0)return 1;
  if(id<0)return 0;
  int k=id%Count;
  if(boardHeld()&&(aim!=held||onTray))return 2+Count*2;
  return 2+k*2+(k==Display?state[id].goal:held>=0);
 }
 int percent()const{
  int id=held>=0?held:aim;
  return id<0?0:int(state[id].phase*100+.5f);
 }
 int uiPrompt()const{
  int id=held>=0?held:aim;
  if(id<0||blocked>0)return prompt();
  int k=id%Count;
  if(k==Blackboard||k==Mural)
   return prompt()+64*(1+shownTool()+5*nib+15*(held<0&&onTray));
  if(isCurtain(k)||k==Fan)return prompt()+64*(1+percent());
  return prompt();
 }
 const wchar_t* label()const{
  static const wchar_t* text[]={
   L"拖动前门",L"上下推拉",L"拖动后门",L"上下推拉",
   L"左右推窗",L"左右推窗",L"左右推窗",L"左右推窗",L"左右推窗",L"左右推窗",
   L"拿起板擦",L"移动擦除",L"拿起板擦",L"移动擦除",L"关闭屏幕",L"打开屏幕",
   L"拖动左帘",L"横拖开合",L"拖动右帘",L"横拖开合",
   L"拖动左帘",L"横拖开合",L"拖动右帘",L"横拖开合",
   L"拖动左帘",L"横拖开合",L"拖动右帘",L"横拖开合",
   L"风扇调速",L"上快下慢",L"对准板面"};
  int id=prompt();return id==1?L"请先让开门口":id?text[id-2]:L"";
 }
};
} // namespace fixtures12
