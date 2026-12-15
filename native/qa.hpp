#pragma once
// In-process capture and verification. No images are used as stand-ins for 3D.
#include "walktest.hpp"
#include "bench.hpp"
inline void qa8(Renderer7 &r,Control7 &c,fs::path folder,int count,const fs::path &views,int bench,bool photos=false){
 using B=walk7::Body;
 fs::create_directories(folder);c.hud=false;c.sky.adaptive=false;c.p.first=true;int number=0;
 auto save=[&](string label,int hover=-1){
  // Only deterministic verification waits. The real-time renderer polls
  // the planner without blocking a frame, including after retargeting.
  if(c.navigate>=0&&!c.fly){
   for(int i=0;i<3;i++){
    r.guide.update(c.navigate,c.p,c.yaw,false);
    if(c.navigate<0||r.guide.target==c.navigate)break;
    r.guide.finish();
   }
  }
  if(photos&&!views.empty()){
   std::cout<<"PHOTO VIEW "<<label<<" eye "<<c.eye.x<<","<<c.eye.y<<","<<c.eye.z<<" yaw "<<c.yaw<<" tilt "<<c.tilt<<"\n";
   r.photograph(c,3.3f,folder/fs::u8path(label+".png"),c.focusPhoto?64:40,c.focusPhoto);number++;return;
  }
  for(int n=0;n<(r.settleFrames?r.settleFrames:count>0?2:6);n++){r.render(c,3.3f,0,hover);check7(r.swap->Present(0,0),"QA settle");}
  r.render(c,3.3f,0,hover);r.capture(folder/fs::u8path(label+".png"));
  std::cout<<"VIEW "<<label<<" scene="<<c.p.room<<" region="<<place8(c.eye-V3(0,1.59f,0)).id<<" eye "<<c.eye.x<<","<<c.eye.y<<","<<c.eye.z<<" yaw "<<c.yaw<<" tilt "<<c.tilt<<" DXR="<<r.usedRays<<" tier="<<r.previous.rayGrid.z<<" history="<<r.filmFrames<<"\n";
  if(r.reflectionEnd<r.actorCount||r.reflectionEnd%3||r.guideEnd<r.reflectionEnd)throw std::runtime_error("Actor draw ranges: "+label);
  if(!c.p.first||label=="mirror"||label=="field")std::cout<<"DYNAMIC "<<label<<" visible="<<r.actorCount/3<<" reflected="<<r.reflectionEnd/3<<" helper="<<(r.guideEnd-r.reflectionEnd)/3<<" triangles\n";
  if(!views.empty()&&r.temporal&&r.filmFrames<2)throw std::runtime_error("Static camera discarded TAA: "+label);
  if(r.meadow.coverage)std::cout<<"GROUND "<<label<<" clusters="<<r.meadow.lastClusters<<" covered_samples="<<r.meadow.pixels(r)<<"\n";
  check7(r.swap->Present(0,0),"QA present");number++;
 };
 auto photo=[&](string name,V3 cam,float a,float t){
  c.eye=cam;c.yaw=a;c.tilt=t;save(name);
 };
 auto focus=[&](string name,V3 cam,V3 at){
  auto d=unit(at-cam);photo(name,cam,std::atan2(-d.x,-d.z),-std::asin(d.y));
 };
 auto F=[](float x,float z,float y=-2.36f){return B::world(x,z,y);};
 if(!views.empty()){
  if(!photos)r.meadow.measure(r);
  std::ifstream v(views);if(!v)throw std::runtime_error("Cannot read view list");
  string ln;while(std::getline(v,ln)){
   if(ln.empty()||ln[0]=='#')continue;
   std::istringstream in(ln);string name;int space=0;float x,y,z,a,t,b;
   if(!(in>>name>>space>>x>>y>>z>>a>>t)||name.find_first_not_of("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_")!=string::npos)throw std::runtime_error("Invalid QA view");
   auto frame=[&](float x,float y,float z){return space==1||space==2?B::world(x,z,y,space==2):V3(x,y,z);};
   // Avatar views: 4..6, local eye XYZ, aim height, heading, [pose, station, aim XZ].
   // Only the camera is detached. Use the same draw list, light and depth as in play.
   if(space>=4&&space<4+B::avatarCount){
    int pose=0,station=0;float aimX=0,aimZ=0;
    in>>pose>>station>>aimX>>aimZ;
    if(station<0||station>=B::destinations||pose<0||pose>3)throw std::runtime_error("Bad avatar view");
    auto prior=c.p;
    c.fly=false;c.p.go(station);c.p.avatar=space-4;c.p.first=false;c.p.heading=c.p.yaw=t;
    if(pose==1){c.p.speed=B::sprintSpeed;c.p.pace=1;c.p.stride=1.04f;}
    if(pose==2){c.p.kickDelay=.3825f;}
    if(pose==3){c.p.grounded=false;c.p.airBlend=1;c.p.feet.y+=.4f;}
    focus(name,c.p.poseToWorld({x,y,z}),c.p.poseToWorld({aimX,a,aimZ}));
    c.p=prior;continue;
   }
   c.fly=space!=3; // No invisible walker left at the previous camera or spawn.
   if(space==3){
    c.p.feet={x,y,z};c.p.viewH=y;c.p.yaw=c.p.heading=a;c.p.tilt=t;c.eye=c.p.camera(0);c.yaw=a;c.tilt=t;
    std::cout<<"WALLMIRROR "<<name<<" state="<<r.view(c,0).modes.w<<"\n";save(name);
   }else if(in>>b)focus(name,frame(x,y,z),frame(a,t,b));else photo(name,frame(x,y,z),a+(space?.36f:0.f),t);
  }
 }else if(bench){
  std::cout<<"REFERENCE eight v8 cameras, fixed internal resolution, clear sky, screenshot readback included\n";
  for(int id:{13,0,3,9,10,15,17,6}){
   c.visit(id);save("perf-"+std::to_string(id));auto start=seconds7();
   for(int i=0;i<bench;i++){
    c.yaw=c.p.yaw+.41f*std::sin(2.f*PI7*i/bench);r.render(c,3.3f+i/60.f,0);
    check7(r.swap->Present(0,0),"Timing present");
   }
   r.capture(folder/fs::u8path("perf-"+std::to_string(id)+"-end.png"));
   std::cout<<"BENCH id="<<id<<" "<<bench<<" frames, backbuffer readback included, hidden swap chain: "<<bench/(seconds7()-start)<<" fps\n";
  }
 }else{
  c.visit(13);save("13-class");c.hud=true;save("00-start");c.menu=true;save("00-menu",17);c.menu=false;c.hud=false;
  for(int i=0;i<B::destinations;i++){
   if(i==13)continue;
   c.visit(i);save((i<10?string("0"):string())+std::to_string(i)+"-spot");
   if(count>0&&number>=count)break;
  }
  if(count==0){
   c.visit(0);c.p.first=false;c.p.tilt=.241f;c.p.avatar=0;c.step(.0166f);save("18-player");
   c.p.avatar=1;c.step(.0166f);save("18-player-aoi");
   c.p.avatar=2;c.step(.0166f);save("18-player-gpt");
   c.p.avatar=0;c.p.first=true;c.visit(13);
   focus("19-air",{97,105,126},{-4,3,0});
   focus("20-atrium",{12.9f,7.24f,11.88f},{27.06f,-2.57f,2.28f});
   photo("21-hall",{22.8f,7.075f,-14.7f},2.72f,-.125f);
   photo("22-south",{28.99f,1.84f,41},PI7/2,-.08f);
   photo("23-one",{-13.8354f,1.74f,-29.0333f},.883599f,-.071f);
   photo("24-two",{-4.91157f,1.74f,-4.36834f},1.9308f,-.109f);
   photo("25-gym-stair",{-22.4112f,1.826f,-49.262f},.36f,-.132f);
   photo("26-swim-north",F(8,-7),-2.781593f,-.095f);
   photo("27-swim-east",F(22.6f,16),1.930796f,-.08f);
   photo("28-swim-1F",F(31.5f,16,1.74f),1.930796f,-.05f);
   focus("29-walkway",F(28.44f,-13.59f),F(5.16f,-14.36f,-2.06f));
   focus("30-sports",F(-21.24f,-22.17f),F(1,-12,-.81f));
   focus("31-atrium-stairs",{46.93f,1.84f,2.66f},{21.12f,-2.66f,2.52f});
   photo("32-high-field",F(0,17,7.12f),.345f,.015f);
   photo("33-stands",{-7,15.6f,52.1f},.7f,.244f);
   photo("34-gate",{85.5f,1.795f,43},1.44f,-.235f);
   photo("35-grove",{51.2f,1.73f,-38.71f},1.69f,-.089f);
   photo("36-class301",{-0.26f,11.083f,-63.87f},-PI7/2,.035f);
   photo("37-class304",{28.54f,11.083f,-19.37f},-PI7/2,.035f);
   photo("38-court-door",{25.75f,7.079f,-11.84f},0,-.032f);
   focus("39-stair6-below",F(10,-32),F(24,-32,1.44f));
   focus("40-balcony",{44.215f,7.076f,13.07f},{20,-2,3.4f});
   focus("41-garden",{9.48f,1.82f,-25.74f},{-2.43f,3.03f,-32.55f});
   {
    using namespace gxpanel7;
    std::array<bool,B::destinations> seen{};
    int clicks=0;
    for(int group=0;group<index8::categories;group++){
     if(group==3)c.visit(index8::perimeter[0]);
     c.pause(true);c.changePage(0);c.action(index8::category+group);
     save("map-"+std::to_string(group));
     for(int col=0;col<columns(group);col++)for(int row=0;row<rows(group,col);row++){
      int i=cell(group,col,row);
      auto a=placeBox(i,group);
      float x=a.x+.5f*a.w,y=a.y+.5f*a.h;
      if(pick7(x/1600.f,y/900.f,group)!=i)throw std::runtime_error("Menu hit test failed");
      float k=c.uiScale();
      c.pause(true);c.click(int(x*k),int(y*k+.5f*(c.height-900*k)));
      if(c.menu||c.p.active!=i||c.p.room!=0||!c.p.safe(c.p.feet))throw std::runtime_error("Invalid arrival");
      int region=place8(c.p.feet,c.p.yaw).id;
      std::cout<<"START "<<i<<" group="<<group<<" liveRegion="<<region<<" floor="<<c.p.feet.y<<"\n";
      if(region!=index8::locations[i])throw std::runtime_error("Destination zone mismatch: "+std::to_string(i));
      seen.at(i)=true;clicks++;
     }
    }
    if(std::count(seen.begin(),seen.end(),true)!=B::destinations)throw std::runtime_error("Missing destination");
    std::cout<<"PASS "<<B::destinations<<" unique destinations from "<<clicks<<" map entries across "<<index8::categories<<" categories\n";
    c.changeCategory(0);
   }
   c.visit(13);c.hud=true;
   {
    V3 old=c.p.feet;
    auto click=[&](int id){auto q=gxpanel7::placeBox(id,c.category);float k=c.uiScale();c.click(int((q.x+.5f*q.w)*k),int((q.y+.5f*q.h)*k+.5f*(c.height-900*k)));};
    c.pause(true);click(index8::guide);save("42-path-menu",9);click(9);
    if(c.navigate!=9||c.menu||len(c.p.feet-old)>.001f||c.p.active!=13)throw std::runtime_error("Guidance must not teleport");
    save("43-path");if(r.guide.left<12||r.guide.trail.empty())throw std::runtime_error("No route from the classroom");
    std::cout<<"PASS route to pool starts on classroom floor; estimate "<<r.guide.left<<" m\n";
    c.keyDown('N',false);c.down['N']=false;
    if(c.navigate!=-1)throw std::runtime_error("Guidance cancel failed");
    c.keyDown('N',false);c.down['N']=false;
    if(!c.menu||!c.guiding)throw std::runtime_error("N menu unavailable");click(9);
    c.visit(3);c.p.yaw=PI7/2;c.p.tilt=.11f;c.navigate=9;c.step(.01f);save("44-atria-navigation");
    c.visit(16);c.navigate=17;save("45-G6-navigation");
    c.visit(18);c.navigate=19;save("46-north-navigation");
    c.visit(9);c.navigate=9;save("47-arrived");
    if(r.guide.left!=0)throw std::runtime_error("Arrival test failed");
   }
   c.hud=false;c.visit(13);
   walktest9(c,[&](string name){save(name);});
   c.hud=true;save("walk-end");
  }
 }
 r.budget.drain(r.ctx.Get());
 std::cout<<"PASS "<<number<<" D3D11 backbuffer captures, "<<r.W<<"x"<<r.H<<" | hidden Win32 swap chain | peak local="<<r.budget.peak<<" MiB\n";
}
