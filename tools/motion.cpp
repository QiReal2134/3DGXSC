#define UNICODE
#define _UNICODE
#define NOMINMAX
#define _WIN32_WINNT 0x0A00
#include "../native/world.hpp"
#include <windows.h>
#include <windowsx.h>
#include <wrl/client.h>
#include <wincodec.h>
#include <d3d11.h>
using Microsoft::WRL::ComPtr;
#include "../native/archive.hpp"
#include "../native/locomotion.hpp"
#include "../native/places.hpp"
#include "../native/controls.hpp"
#include "../native/walktest.hpp"
using B=walk7::Body;
static void demand(bool ok,const char* m){if(!ok)throw std::runtime_error(m);}
static void plane(V3 a,V3 b,V3 c,V3 d){physics7[0].push(a,b,c);physics7[0].push(a,c,d);}
void physics(){
 plane({-25,0,-25},{25,0,-25},{25,0,25},{-25,0,25});
 plane({2,0,-12},{2,0,12},{2,4,12},{2,4,-12});
 plane({-10,0,5},{-2,0,-3},{-2,4,-3},{-10,4,5});
 plane({-1,1.94f,-1},{1,1.94f,-1},{1,1.94f,1},{-1,1.94f,1});
 physics7[0].build();
 auto at=[](float x=0,float z=0){B b;b.feet={x,0,z};b.viewH=0;b.yaw=0;return b;};
 B p=at();float v0=0,top=0;
 for(int i=0;i<170;i++){p.step(1.f/120,1,1,true,false);if(!i)v0=p.speed;top=std::max(top,p.speed);}
 std::cout<<"wall glide x="<<p.feet.x<<" z="<<p.feet.z<<" start speed="<<v0<<" peak="<<top<<"\n";
 demand(p.feet.x<=2-B::hull+.001f&&p.feet.x>1.70f&&p.feet.z< -4.5f&&v0<.2f,"wall sliding or acceleration");
 for(int i=0;i<50;i++)p.step(1.f/120,0,0,false,false);
 demand(p.speed<.01f,"release braking");
 p=at(-3,2);for(int i=0;i<160;i++)p.step(1.f/120,-1,0,true,false);
 std::cout<<"oblique wall x,z="<<p.feet.x<<","<<p.feet.z<<" clearance="<<(p.feet.x+p.feet.z+5)*.7071f<<"\n";
 demand((p.feet.x+p.feet.z+5)*.7071f>=B::hull-.002f&&p.feet.z>2.4f,"angled wall slide");
 auto jump=[&](float z,int hold){
  B b=at(0,z);float apex=0,landing=0;
  for(int i=0;i<156;i++){b.step(1.f/120,0,0,false,i<hold);apex=std::max(apex,b.feet.y);landing=std::min(landing,b.landDip);}
  demand(b.grounded&&std::abs(b.feet.y)<.002f&&landing<-.011f,"landing response");return apex;
 };
 float low=jump(0,120),tap=jump(-4,2),full=jump(-4,120);
 std::cout<<"jump head limited="<<low<<" tap="<<tap<<" full="<<full<<"\n";
 demand(low<.242f&&tap<full-.10f&&full>.71f&&full<.87f,"head clearance or jump envelope");
 p=at(0,-3);p.grounded=false;p.feet.y=.08f;p.vy=-1;p.grace=0;
 p.step(1.f/120,0,0,false,true);for(int i=0;i<12;i++)p.step(1.f/120,0,0,false,false);
 demand(p.vy>0&&!p.grounded,"buffered jump");
 p=at(0,-3);p.grounded=false;p.grace=.043f;p.feet.y=.2f;p.step(1.f/120,0,0,false,true);
 demand(p.vy>4,"coyote window");
 Flight9 drone;V3 pos(0,1.1f,-2);
 for(int i=0;i<60;i++)drone.tick(pos,0,0,1,0,0,true,false,false,1.f/30.f);
 demand(pos.x<=1.848f&&pos.x>1.8f,"fast drone wall contact");
 for(int i=0;i<60;i++)drone.tick(pos,0,0,0,0,1,false,false,false,1.f/60.f);
 float topY=pos.y;
 for(int i=0;i<155;i++)drone.tick(pos,0,0,0,0,0,false,false,false,1.f/60.f);
 V3 hover=pos;
 for(int i=0;i<120;i++)drone.tick(pos,0,0,0,0,0,false,false,false,1.f/30.f);
 demand(len(pos-hover)==0&&pos.y>topY&&pos.y-topY<.5f,"hover drift or inertial rise");
 drone.tick(pos,0,0,0,1,0,false,true,false,.1f);drone.tick(pos,0,0,0,1,0,true,false,true,.05f);
 demand(len(drone.velocity)==0,"instant brake");
 std::cout<<"drone glide x="<<hover.x<<" lift coast="<<hover.y-topY<<" hover drift=0 m (4s) brake OK\n";
 for(int fps:{30,60,120}){
  B b=at(0,-1.5f);for(int i=0;i<fps;i++)b.step(1.f/fps,0,1,false,false);std::cout<<fps<<" Hz distance="<<-b.feet.z-1.5f<<"\n";
  demand(std::abs((-b.feet.z-1.5f)-2.572f)<.012f,"frame rate independence");
  for(bool run:{false,true}){
   B q=at(0,-1.5f);for(int i=0;i<fps;i++)q.step(1.f/fps,0,1,run,false);
   auto reverse=q;float before=q.feet.z;
   for(int i=0;i<18;i++){q.step(1.f/120,0,0,false,false);reverse.step(1.f/120,0,-1,run,false);}
   float coast=before-q.feet.z;
   std::cout<<"release "<<(run?"run":"walk")<<" coast="<<coast<<" reverse="<<reverse.velocity.z<<"\n";
   demand(q.speed<.001f&&coast>.025f&&coast<(run?.33f:.08f)&&reverse.velocity.z>0,"release and reversal");
  }
 }
 std::cout<<"PASS analytic collision, acceleration, jump, buffered input, lift and precision hover\n";
 physics7[0]={};
}
void closeContact(){
 auto& tree=physics7[0];tree={};
 plane({-4,0,-4},{4,0,-4},{4,0,4},{-4,0,4});
 // A 12x12 mm obstruction between the old camera cross's five rays.
 plane({.055f,1.701f,1.73f},{.067f,1.701f,1.73f},{.067f,1.713f,1.73f},{.055f,1.713f,1.73f});
 plane({-.6f,.172f,-.37f},{.6f,.172f,-.37f},{.6f,.172f,-1},{-.6f,.172f,-1});
 plane({.255f,0,-.95f},{.255f,0,.58f},{.255f,1.6f,.58f},{.255f,1.6f,-.95f});
 tree.build();B p;p.feet={};p.viewH=0;p.yaw=p.heading=p.tilt=0;p.first=false;
 auto camera=p.camera(1.f/60);
 demand(camera.z>1.59f&&camera.z<1.65f,"off-axis camera collision");
 p.yaw=PI7;float prior=p.lagDist;p.camera(.016f);
 demand(p.lagDist>prior&&p.lagDist<prior+1,"unsafe camera boom release");
 V3 foot=p.planted({.1f,0,-.25f},0,0,0),level=p.planted({-.1f,0,.012f},0,0,0);
 demand(std::abs(foot.y-.172f)<.001f&&std::abs(level.y)<.001f,"two-level sole fit");
 V3 elbow(.232f,1.06f,.02f),wrist(.268f,.82f,.058f),u(0,-1,0),l(0,-1,0);
 p.fitArm({.153f,1.35f,.002f},elbow,wrist,u,l);
 demand(elbow.x<=.187f&&wrist.x<=.205f,"wrist or elbow beyond wall");
 std::cout<<"PASS thin camera obstacle z="<<camera.z<<" stepped shoes y="<<foot.y<<"/"<<level.y
          <<" elbow/wrist x="<<elbow.x<<"/"<<wrist.x<<"\n";
 tree={};
}
void ballContact(){
 B spin;const V3 marker{0,1,0};
 spin.rollBy({B::radius*PI7*.5f,0,0});
 V3 quarter=spin.spinPoint(marker);
 demand(len(quarter-V3(1,0,0))<.00001f,"incorrect rolling distance");
 spin.shot={0,0,2};spin.shot={};
 demand(len(quarter-spin.spinPoint(marker))<.00001f,"ball attitude snapped at stop");
 spin.rollBy({0,0,.317f});spin.rollBy({0,0,-.317f});
 spin.rollBy({-B::radius*PI7*.5f,0,0});
 demand(len(spin.spinPoint(marker)-marker)<.00001f,"reversed displacement lost orientation");
 for(int i=0;i<7200;i++)spin.rollBy({.019f,0,i%3?.017f:-.011f});
 demand(std::abs(len(spin.spinPoint(marker))-1.f)<.00001f,"rolling basis drift");
 spin.resetBall();demand(len(spin.spinPoint(marker)-marker)<.00001f,"ball reset orientation");
 std::cout<<"PASS rolling charts: travel, rest, reversal, 7200 rotations and reset\n";
 for(float side:{-1.f,1.f}){
  auto shoot=[&](float x,float height){
   B b;b.ball=B::world(x,24.9f*side,B::floorY+height);
   b.shot=(B::world(0,side)-B::world(0,0))*23.f;
   for(int i=0;i<12;i++)b.simulateBall(1.f/120);
   return b;
  };
  B goal=shoot(0,.5f),post=shoot(2.614f,.5f),bar=shoot(0,2.154f);
  std::cout<<"goal end "<<side<<" score="<<goal.score<<"/"<<post.score<<"/"<<bar.score
           <<" post return="<<B::local(post.ball).z<<" bar return="<<B::local(bar.ball).z<<"\n";
  demand(goal.score==1&&goal.resetIn>0,"unobstructed shot did not score");
  demand(post.score==0&&side*B::local(post.ball).z<25.6f,"ball crossed solid post");
  demand(bar.score==0&&side*B::local(bar.ball).z<25.6f,"ball crossed crossbar");
 }
 std::cout<<"PASS two goals, uprights, crossbars and free shots\n";
}
void map(const char* path){
 Archive7 ar;ar.open(path);auto data=ar.read("campus.mesh");
 auto p=data.data()+4;u32 n=0;std::memcpy(&n,p,4);p+=4;
 for(u32 j=0;j<n;j++){
  Material7 m{};std::memcpy(&m,p,sizeof(m));p+=sizeof(m);
  GPUVertex7* v=(GPUVertex7*)p;p+=sizeof(GPUVertex7)*m.nv;FaceIdx7*f=(FaceIdx7*)p;p+=sizeof(FaceIdx7)*m.nt;
  if(!m.has(SOLID))continue;
  auto add=[&](V3 d){for(u32 k=0;k<m.nt;k++){auto t=f[k];physics7[0].push(v[t.a].p+d,v[t.b].p+d,v[t.c].p+d);}};
  add({});if(m.pref("CL8H"))for(auto shift:copy8)add(shift);
 }
 physics7[0].build();std::cout<<"actual campus contact triangles "<<physics7[0].tris.size()<<"\n";
}
int main(int ac,char**av){
 std::cout.setf(std::ios::unitbuf);
 try{
  physics();closeContact();map(ac>1?av[1]:"build/Campus.gxp");ballContact();Control7 c;c.open(true);
  for(int i=0;i<B::destinations;i++){
   c.visit(i);V3 a=c.p.feet;float floor=c.p.groundAt(a);
   demand(std::abs(floor-a.y)<.05f&&c.p.safe(a),"unsafe station");
   std::cout<<"station "<<i<<" ground="<<floor<<" region="<<place8(a).id<<"\n";
  }
  auto t=seconds7();walktest9(c,[](string){});std::cout<<"Route CPU seconds="<<seconds7()-t<<"\n";
  return 0;
 }catch(const std::exception&e){std::cerr<<"FAIL "<<e.what()<<"\n";return 3;}
}
