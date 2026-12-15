#pragma once
// Real Win32 right-button messages and the same relative mouse deltas as
// WM_INPUT. No OS cursor movement or foreground capture.
inline void fixturesQA(Renderer7& r,Control7& c,const fs::path& dir){
 using namespace fixtures12;
 fs::create_directories(dir);c.sky.adaptive=false;c.sky.cycle=false;c.raw=true;
 auto& act=c.fixtures;auto& eraser=act.eraser;int captures=0;
 auto check=[](bool ok,const char* msg){if(!ok)throw std::runtime_error(msg);};
 auto frames=[&](int n){for(int i=0;i<n;i++)c.step(1/60.f);};
 auto button=[&](bool down){SendMessageW(c.hwnd,down?WM_RBUTTONDOWN:WM_RBUTTONUP,down?MK_RBUTTON:0,MAKELPARAM(c.width/2,c.height/2));};
 auto click=[&](){button(true);button(false);};
 auto moveMouse=[&](float dx,float dy,int n=1){
  for(int i=0;i<n;i++){c.look(dx/n,dy/n);frames(1);}
 };
 auto drag=[&](float dx,float dy){button(true);moveMouse(dx,dy);button(false);};
 auto key=[&](int k,bool down){SendMessageW(c.hwnd,down?WM_KEYDOWN:WM_KEYUP,k,down?1:LPARAM(0xc0000001));};
 auto tap=[&](int k){key(k,true);key(k,false);};
 auto undo=[&](){key(VK_CONTROL,true);tap('Z');key(VK_CONTROL,false);frames(1);};
 auto snap=[&](const char* name){
  for(int i=0;i<6;i++){
   r.render(c,6.15f);
   if(i==5)r.capture(dir/(string(name)+".png"));
   check7(r.swap->Present(0,0),"Fixture present");
  }
  ++captures;std::cout<<"CAPTURE "<<name<<" aim="<<act.aim<<" prompt="<<act.prompt()<<" DXR="<<r.usedRays<<"\n";
 };
 auto at=[&](float x,float z,float yaw,float pitch=0.f,int room=0){
  c.visit(13);c.locked=true;c.p.first=true;c.arrived=0;
  c.p.feet=V3(x,5.493f,z)+shift(room);c.p.viewH=c.p.feet.y;
  c.p.yaw=c.p.heading=yaw;c.p.tilt=pitch;c.step(0);
 };
 auto aim=[&](int id){
  if(act.aim!=id){
   std::cout<<"TARGET expected="<<id<<" actual="<<act.aim<<" eye="<<c.eye.x<<","<<c.eye.y<<","<<c.eye.z<<" yaw="<<c.yaw<<" pitch="<<c.tilt<<"\n";
   throw std::runtime_error("Unexpected reticle result");
  }
 };
 // A reticle hit from inside a desk is not evidence of a usable fixture.
 // These work positions lie on the 0454-fitted CL8H floor. Verify against
 // both the actual furniture and the live drapes/doors on every revisit.
 std::array<bool,total> stood{};
 auto standing=[&](int id){
  using B=walk7::Body;
  V3 p=c.p.feet,lo=p+V3(0,B::stepHeight+B::hull,0),hi=p+V3(0,B::stature-B::hull,0);
  constexpr float radius=B::hull+.005f;
  bool clear=true;
  contact9::nearby(0,lo-V3(radius),hi+V3(radius),[&](const Triangle7& tri){
   if(contact9::measure(lo,hi,tri).d2<radius*radius)clear=false;
  });
  if(!clear||!c.p.safe(p)||std::abs(c.p.groundAt(p)-p.y)>.025f){
   std::cout<<"BAD STANCE id="<<id<<" feet="<<p.x<<","<<p.y<<","<<p.z<<" clear="<<clear<<" ground="<<c.p.groundAt(p)<<"\n";
   throw std::runtime_error("Unusable classroom fixture test position");
  }
  stood[id]=true;
 };
 auto sight=[&](float x,float z,V3 target,int room=0){
  V3 to=target-V3(x,5.493f+walk7::Body::eye,z);
  at(x,z,std::atan2(-to.x,-to.z),std::atan2(-to.y,std::hypot(to.x,to.z)),room);
 };
 auto face=[&](int id){
  int k=id%Count,room=id/Count;
  if(k<=BackDoor)at(k==FrontDoor?25.75f:17.87f,-17.8f,PI7,.14f,room);
  else if(k<=WindowC){
   float x=k==WindowA?25.8f:k==WindowB?22.f:18.9f;
   sight(x,k==WindowA?-23.f:-23.9f,{mid(k)+.055f,7.32f,glassZ+.018f},room);
  }
  else if(k==Blackboard)at(25.5f,-19.465f,-PI7/2,-.04f,room);
  else if(k==Mural)at(17.7f,-20.50f,PI7/2,-.04f,room);
  else if(k==Display)at(25.50f,-21.83f,-PI7/2,-.05f,room);
  else if(k>=CurtainAL&&k<=CurtainCR){
   int panel=k-CurtainAL;
   static constexpr float xs[]={24.75f,26.5f,21.3f,22.7f,17.2f,19.4f};
   const auto& edge=drapery[panel].edge[5];
   float t=act.state[id].phase;
   V3 hem=(curtainPose(k,edge[0],0,t)+curtainPose(k,edge[1],1,t))*.5f;
   sight(xs[panel],k==CurtainCL?-21.95f:k==CurtainAR?-23.6f:-23.9f,hem,room);
  }else if(k==Fan)sight(25.3f,-18.f,{24.81f,6.567f,-16.432f},room);
  else throw std::runtime_error("Unmapped QA target");
  aim(id);standing(id);
 };
 auto phase=[&](int id){return act.state[id].phase;};
 auto pose=[&](int id,float target){
  if(std::abs(phase(id)-target)>.001f){
   std::cout<<"POSE id="<<id<<" actual="<<phase(id)<<" expected="<<target<<" held="<<act.held<<"\n";
   throw std::runtime_error("Incorrect fixture position");
  }
 };
 check(c.hidden&&act.enabled,"Hidden fixture test only");
 // Independent of the deliberately forgiving doorway/handle picking
 // rectangles: cast at both apertures and all three actual glazed spans.
 // Compare the visible triangles against physics in both end positions.
 auto apertures=[&](bool toggled){
  r.render(c,6.15f);check7(r.swap->Present(0,0),"Aperture verification present");
  int passed=0;
  for(int room=0;room<rooms;room++)for(int k=FrontDoor;k<=WindowC;k++){
   int id=room*Count+k;bool door=k<=BackDoor,closed=door==toggled;
   V3 start=shift(room)+(door?V3(k==FrontDoor?25.75f:17.87f,6.28f,-17.8f):V3(mid(k)+.22f,7.4f,-23.f));
   V3 dir(0,0,door?1.f:-1.f);
   float hit=ray7(0,start,dir,2.1f),visible=2.1f;
   for(auto& d:r.fittings.draws)if(d.id==id){
    auto* v=r.fittings.live.data()+d.first;
    for(u32 i=0;i<d.n;i+=3){
     V3 a=v[i].p,u=v[i+1].p-a,w=v[i+2].p-a,n=cross(dir,w);
     float det=dot(u,n);if(std::abs(det)<1.e-8f)continue;
     V3 s=start-a;float x=dot(s,n)/det;if(x<0||x>1)continue;
     V3 q=cross(s,u);float y=dot(dir,q)/det;if(y<0||x+y>1)continue;
     float t=dot(w,q)/det;if(t>0)visible=std::min(visible,t);
    }
   }
   bool ok=closed?(hit>1.55f&&hit<1.78f&&std::abs(hit-visible)<.035f):(hit>2.f&&visible>2.f);
   if(!ok)std::cout<<"APERTURE id="<<id<<" closed="<<closed<<" physics="<<hit<<" triangles="<<visible<<"\n";
   check(ok,"Misaligned classroom aperture");++passed;
  }
  std::cout<<"PASS "<<passed<<" physical + visible aperture rays; doors "<<(toggled?"closed, windows open":"open, windows closed")<<"\n";
 };
 apertures(false);
 // Leave every board untouched for the following spatial tests. Other
 // targets are moved in all eight bays, then revisited and moved back.
 for(int id=0;id<total;id++){
  int k=id%Count;if(k>Display)continue;face(id);pose(id,0);
  if(k<=BackDoor)drag(0,300);
  else if(k<=WindowC)drag(260,0);
  else if(k==Display)click();
  else check(eraser.erasedCount(id)==0,"Board not pristine");
 }
 frames(12);
 apertures(true);
 for(int id=0;id<total;id++){
  int k=id%Count;if(k>Display)continue;face(id);
  if(k<=WindowC||k==Display)pose(id,1);
  if(k<=BackDoor)drag(0,-300);
  else if(k<=WindowC)drag(-260,0);
  else if(k==Display)click();
 }
 frames(12);
 for(int id=0;id<total;id++)pose(id,0);
 std::cout<<"PASS "<<(Display+1)*rooms<<" reticle targets / "<<rooms<<" classrooms; independent doors, sashes and displays\n";
 face(FrontDoor);frames(3);aim(FrontDoor);snap("01-door-open");
 button(true);button(true);frames(40);pose(FrontDoor,0);
 check(act.held==FrontDoor,"Door not grabbed");
 moveMouse(0,130,5);pose(FrontDoor,.5f);frames(40);pose(FrontDoor,.5f);
 snap("02-door-swing");button(false);frames(45);pose(FrontDoor,.5f);
 check(act.held<0,"Door not released");
 button(true);moveMouse(0,-65);pose(FrontDoor,.25f);moveMouse(0,300,5);button(false);
 pose(FrontDoor,1);snap("03-door-closed");
 float hit=ray7(0,c.eye,{0,0,1},3);
 check(hit<1.8f&&hit>1.4f,"Closed doorway has no leaf collision");
 key('W',true);frames(60);key('W',false);frames(7);float stop=c.p.feet.z;
 std::cout<<"CLOSED z="<<stop<<" ray="<<hit<<"\n";check(stop< -16.38f&&stop> -16.6f,"Door did not stop walker");
 aim(FrontDoor);drag(0,-300);pose(FrontDoor,0);
 key('W',true);frames(32);key('W',false);frames(10);
 std::cout<<"OPEN z="<<c.p.feet.z<<"\n";check(c.p.feet.z> -15.5f,"Open door not traversable");
 at(25.75f,-15.76f,0);aim(FrontDoor);drag(0,-300);
 float safe=phase(FrontDoor);
 std::cout<<"BLOCKED phase="<<safe<<" notice="<<act.blocked<<"\n";
 check(act.blocked>0&&safe<1,"Door clipped walker");snap("04-clearance");frames(38);pose(FrontDoor,safe);
 face(FrontDoor);drag(0,-300);pose(FrontDoor,0);
 face(BackDoor);drag(0,300);pose(BackDoor,1);pose(FrontDoor,0);snap("05-rear-closed");
 at(17.87f,-14.36f,0,.14f);aim(BackDoor);drag(0,300);pose(BackDoor,0);
 std::cout<<"PASS door grab, half stop, reverse, closed stop, open traversal, blocked sweep, corridor drag\n";
 auto centreRay=[](){return ray7(0,{22.f,7.40f,-23.f},{0,0,-1},3.f);};
 face(WindowB);frames(3);aim(WindowB);snap("06-window-closed");float pane=centreRay();
 click();frames(35);pose(WindowB,0);
 drag(110,0);frames(40);pose(WindowB,.5f);snap("06b-window-half");
 drag(-55,0);pose(WindowB,.25f);drag(260,0);pose(WindowB,1);snap("07-window-open");float gap=centreRay();
 std::cout<<"WINDOW centre closed="<<pane<<" open="<<gap<<"\n";
 check(pane<1.75f&&gap>2.f,"Window centre did not clear");
 pose(WindowA,0);pose(WindowC,0);face(Count+WindowB);pose(Count+WindowB,0);
 face(WindowB);drag(-260,0);pose(WindowB,0);check(centreRay()<1.75f,"Window collision not restored");
 std::cout<<"PASS window half stop, reverse, centre aperture and frame\n";
 // Point the camera at a measured spot on the authored board. Painting
 // itself is always driven by right-button events and relative mouse input.
 auto pointAt=[&](int id,V3 local){
  face(id);
  V3 to=local+shift(id/Count)-c.eye;
  c.p.yaw=c.p.heading=std::atan2(-to.x,-to.z);
  c.p.tilt=std::atan2(-to.y,std::hypot(to.x,to.z));c.step(0);aim(id);
 };
 auto touch=[&](int id,float z,float y){
  pointAt(id,{id%Count==Blackboard?27.1695f:16.6735f,y,z});
  button(true);frames(1);
  check(eraser.contact==id&&act.held==id,"No board contact");
  check(std::hypot(eraser.point.z-z,eraser.point.y-y)<.025f,"Eraser missed aimed point");
  return eraser.point;
 };
 auto cleanAt=[&](int id,V3 p){return eraser.erasure(id,p.z,p.y);};
 auto stroke=[&](int id,V3 a,V3 b){
  check(len(b-a)>.19f,"Relative mouse input did not move eraser");
  for(int i=0;i<=16;++i)
   check(cleanAt(id,a+(b-a)*(i/16.f))>.65f,"Discontinuous stroke");
  button(false);frames(2);
  check(eraser.contact<0&&act.held<0,"Eraser still active after mouse-up");
  auto pixels=eraser.erasedCount(id);frames(60);
  std::cout<<"STROKE id="<<id<<" z,y="<<a.z<<","<<a.y<<" -> "<<b.z<<","<<b.y<<" pixels="<<pixels<<"\n";
  check(pixels>0&&pixels==eraser.erasedCount(id),"Erasure continued after mouse-up");
  return pixels;
 };
 face(Blackboard);frames(3);aim(Blackboard);snap("08-chalk");
 V3 a=touch(Blackboard,-20.12f,7.48f);auto footprint=eraser.erasedCount(Blackboard);
 frames(40);check(footprint>0&&footprint==eraser.erasedCount(Blackboard),"Stationary eraser swept board");
 moveMouse(202,-10,12);frames(4);V3 b=eraser.point;snap("09-wipe");
 auto first=stroke(Blackboard,a,b);
 check(first>footprint&&eraser.erasure(Blackboard,-19.24f,7.48f)<.01f,"Untouched c squared was erased");
 face(Blackboard);snap("10-partial");
 // A separate downstroke cuts the right side of the triangle. The gap
 // between strokes must not be filled by interpolation across mouse-up.
 V3 d=touch(Blackboard,-19.065f,7.265f);moveMouse(0,145);frames(5);
 auto second=stroke(Blackboard,d,eraser.point);
 check(second>first&&cleanAt(Blackboard,a)>.65f&&cleanAt(Blackboard,(b+d)*.5f)<.01f,"Separate strokes lost or joined");
 face(Blackboard);snap("11-second-stroke");
 face(Mural);snap("12-mural");
 V3 m=touch(Mural,-20.66f,7.45f);moveMouse(255,0,8);frames(4);auto rear=stroke(Mural,m,eraser.point);
 check(eraser.erasure(Mural,-19.86f,7.45f)<.01f,"Mural stroke leaked outside brush");
 face(Mural);snap("13-mural-partial");
 for(int room=1;room<rooms;room++)for(int k:{Blackboard,Mural})
  check(eraser.erasedCount(room*Count+k)==0,"Eraser leaked into a different room");
 // A physical eraser can also be lifted straight from the tray. Holding
 // it in midair must not mark the board until the pad touches the slate.
 int other=Count+Blackboard;
 pointAt(other,{27.113f,6.499f,-19.16f});
 check(act.onTray,"Missed eraser on chalk tray");snap("08b-tray");
 button(true);frames(10);
 check(act.held==other&&eraser.contact<0&&eraser.erasedCount(other)==0,"Tray pickup marked the board");
 moveMouse(0,-215,9);check(eraser.contact==other,"Eraser did not reach board from tray");
 button(false);frames(1);aim(other);
 check(eraser.erasedCount(other)>0,"No stroke after tray pickup");
 undo();check(eraser.erasedCount(other)==0,"Tray stroke did not undo as one gesture");
 face(Blackboard);
 check(eraser.erasedCount(Blackboard)==second&&eraser.erasedCount(Mural)==rear,"Board edits lost after visit");
 undo();
 check(eraser.erasedCount(Blackboard)==first&&cleanAt(Blackboard,a)>.65f&&cleanAt(Blackboard,d)<.01f
      &&eraser.erasedCount(Mural)==rear,"Undo changed wrong stroke or board");
 snap("11b-undo");
 std::cout<<"PASS tray pickup to contact; Ctrl+Z restores one stroke on the aimed board only\n";
 std::cout<<"PASS local eraser: press="<<footprint<<" first="<<first<<" second="<<second<<" mural="<<rear<<" independent boards, no idle sweep or connecting line\n";
 face(Display);snap("14-screen");click();frames(10);pose(Display,1);snap("15-screen-off");
 u32 screen=0;for(auto& batch:r.fittings.draws)if(batch.id==Display)screen+=batch.n;
 check(screen==6,"Screen not blanked");click();frames(10);pose(Display,0);
 face(FrontDoor);tap('V');frames(4);aim(FrontDoor);snap("16-third-person");drag(0,300);pose(FrontDoor,1);
 tap('V');frames(2);drag(0,-300);pose(FrontDoor,0);
 {
  // The panels overlap the window target when drawn. Exercise all six
  // panels in each bay separately from the glass behind them, then revisit
  // the room from the other end and use its second wall-mounted regulator.
  auto inward=[](int k){return (k-CurtainAL)%2?-1.f:1.f;};
  auto rearDial=[&](int room){
   sight(18.8f,-17.f,{18.826f,6.567f,-16.432f},room);aim(room*Count+Fan);standing(room*Count+Fan);
  };
  for(int room=0;room<rooms;room++){
   for(int k=CurtainAL;k<=CurtainCR;k++){
    int id=room*Count+k;face(id);pose(id,0);drag(inward(k)*320,0);pose(id,1);
   }
   int fan=room*Count+Fan;face(fan);pose(fan,0);
   drag(0,-240.f*(room+1)/rooms);pose(fan,float(room+1)/rooms);
  }
  for(int room=0;room<rooms;room++){
   int fan=room*Count+Fan;rearDial(room);pose(fan,float(room+1)/rooms);
   drag(0,260);pose(fan,0);
   for(int k=CurtainAL;k<=CurtainCR;k++){
    int id=room*Count+k;face(id);pose(id,1);drag(-inward(k)*320,0);pose(id,0);
   }
  }
  std::cout<<"PASS "<<total<<" reticle targets / "<<rooms<<" classrooms; "<<(CurtainCR-CurtainAL+1)*rooms
           <<" independent curtain panels and "<<rooms<<" fan circuits / two regulators per classroom\n";
  check(std::count(stood.begin(),stood.end(),true)==total,"Unverified fixture position");
  std::cout<<"PASS "<<total<<" actual standing capsule + floor checks at reticle positions\n";
  auto curtainView=[&](){at(22.f,-23.9f,0,-.09f);standing(WindowB);};
  auto clothWidth=[&](int id){
   Bounds7 box;
   for(auto& panel:r.fittings.curtains)if(panel.id==id&&panel.surface.m.is("blind")){
    box.add(panel.surface.b.mn);box.add(panel.surface.b.mx);
   }
   float width=box.mx.x-box.mn.x;
   check(width>0&&width<2.f,"Curtain draw bounds missing");return width;
  };
  curtainView();snap("18-curtains-open");
  float folded=clothWidth(CurtainBL),otherWidth=clothWidth(CurtainBR);
  face(CurtainBL);click();frames(30);pose(CurtainBL,0);
  button(true);check(act.held==CurtainBL,"Left curtain not grabbed");
  moveMouse(150,0,6);pose(CurtainBL,.5f);moveMouse(-75,0,3);pose(CurtainBL,.25f);
  moveMouse(75,0,3);button(false);frames(45);pose(CurtainBL,.5f);pose(CurtainBR,0);
  pose(Count+CurtainBL,0);pose(WindowB,0);curtainView();snap("19-curtain-half");
  float half=clothWidth(CurtainBL);
  check(half>folded+.25f&&std::abs(clothWidth(CurtainBR)-otherWidth)<.005f,"Wrong curtain mesh moved");
  face(CurtainBR);drag(-300,0);pose(CurtainBR,1);pose(CurtainBL,.5f);
  face(CurtainBL);drag(300,0);pose(CurtainBL,1);curtainView();snap("20-curtains-closed");
  float spread=clothWidth(CurtainBL);
  check(spread>half+.25f&&clothWidth(CurtainBR)>otherWidth+.5f,"Curtain draw failed to cover glass");
  std::cout<<"CURTAIN left panel widths (m) folded="<<folded<<" half="<<half<<" spread="<<spread<<"\n";
  for(int k:{CurtainBL,CurtainBR}){
   at(mid(WindowB)-inward(k)*.20f,-23.9f,0,-.12f);aim(k);standing(k);
   pose(WindowB,0);drag(-inward(k)*320,0);pose(k,0);
  }
  face(WindowB);pose(WindowB,0);
  std::cout<<"PASS curtain grab, arbitrary stop, reverse, independent halves, closed fabric intercepts glass\n";
  // Speed is the regulator setting, not an instantaneous angle. Compare
  // actual blade motion after spin-up, braking and a further idle interval.
  auto& fans=r.fittings.fans;
  auto rotorView=[&](){sight(24.f,-21.5f,{23.655f,8.61f,-21.919f});aim(Fan);standing(Fan);};
  auto sample=[&](){r.render(c,6.15f);check7(r.swap->Present(0,0),"Fan present");};
  face(Fan);click();frames(20);pose(Fan,0);snap("21-fan-control");
  check(fans.triangles()==336,"Missing classroom fan blades");
  for(float x:{20.372f,23.655f})for(float z:{-21.919f,-19.093f}){
   sight(x<22?20.3f:24.f,z< -20?-21.5f:-17.1f,{x,8.61f,z});aim(Fan);standing(Fan);
   button(true);moveMouse(0,-60);pose(Fan,.25f);moveMouse(0,60);button(false);pose(Fan,0);
  }
  face(Fan);sample();
  button(true);check(act.held==Fan,"Regulator not grabbed");moveMouse(0,-96,8);
  button(false);frames(48);pose(Fan,.4f);pose(Count+Fan,0);
  rotorView();snap("22-fan-low");
  float slow=fans.speed[0],angle=fans.angle[0];
  check(slow>.05f&&slow<.45f&&fans.speed[1]==0,"Low setting or adjacent room speed incorrect");
  frames(9);sample();check(std::abs(fans.angle[0]-angle)>.01f,"Fan blades never advanced");
  rearDial(0);drag(0,-170);frames(55);pose(Fan,1);rotorView();snap("23-fan-high");
  float fast=fans.speed[0];check(fast>slow+.2f&&fast<=1.001f,"Second regulator failed to accelerate blades");
  face(Fan);drag(0,260);pose(Fan,0);frames(9);rotorView();sample();
  float braking=fans.speed[0];check(braking>0&&braking<fast,"Fan did not coast down");
  frames(144);snap("24-fan-stop");angle=fans.angle[0];frames(15);sample();
  check(fans.speed[0]==0&&fans.angle[0]==angle,"Fan did not come to rest");
  std::cout<<"FAN setting 40% / 100% / off: measured="<<slow<<" / "<<fast<<" / "<<braking
           <<" -> "<<fans.speed[0]<<"; blade triangles="<<fans.triangles()<<"\n";
  std::cout<<"PASS two fan regulators and four hubs share one room; blade rotation, acceleration, coast, rest and bay isolation\n";
 }
 face(FrontDoor);button(true);tap('H');check(act.held<0&&!c.rightHeld,"Menu retained drag");
 click();pose(FrontDoor,0);snap("17-help");tap('H');frames(1);
 tap('G');frames(1);drag(0,300);pose(FrontDoor,0);tap('G');frames(1);
 at(25.75f,-20.75f,PI7);aim(-1);drag(0,300);pose(FrontDoor,0);
 // A ray towards the board from outside its solid wall must not select it.
 at(27.90f,-19.465f,PI7/2);aim(-1);drag(90,0);check(eraser.erasedCount(Blackboard)==first,"Erased through wall");
 face(FrontDoor);button(true);SendMessageW(c.hwnd,WM_KILLFOCUS,0,0);click();pose(FrontDoor,0);
 check(c.menu&&!c.locked&&!c.rightHeld&&act.held<0,"Focus did not release button");
 std::cout<<"PASS display, third person, pause/help, flight, reach, wall, focus release\n";
#include "qa_chalk.inl"
 std::cout<<"PASS FIXTURES room_count="<<rooms<<" interactions="<<total<<" captures="<<captures<<"\n";
}
