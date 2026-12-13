// Exercise the paths suggested by the actual runtime's distance field.
// Only the initial position is placed. No jump, teleport, bypass or fallback.
#define main imported_qa
#include "motion.cpp"
#undef main
#include "../native/navdata.hpp"
#include <atomic>
#include <mutex>
using namespace path8;
using Body=walk7::Body;
std::string vec(V3 a){std::ostringstream s;s<<std::fixed<<std::setprecision(3)<<a.x<<","<<a.y<<","<<a.z;return s.str();}
struct Metric8{int routes=0,fail=0,ticks=0,segments=0;double length=0;float peak=0;};
static std::mutex console8;
static int failures8=0;
static void follow8(const Grid&grid,const Field&field,int source,int to,Metric8&stats){
 Body b;b.go(source);int i=grid.nearest(b.feet,.72f),from=-1;int n=0;
 auto stop=[&](const char *why){
  std::lock_guard<std::mutex> lock(console8);
  if(failures8++<500)
   std::printf("FAIL source=%02d goal=%02d leg=%d edge=%d>%d %s feet=%s point=%s selected=%d\n",source,to,n,from,i,why,vec(b.feet).c_str(),i>=0?vec(grid.nodes[i].v).c_str():"?",b.active);
  stats.fail++;
 };
 while(i>=0&&n<3000){
  auto dest=grid.nodes[i].v;bool arrived=false;
  n++;
  for(int k=0;k<75;k++){
   auto delta=dest-b.feet;delta.y=0;
   if(len(delta)<.054f){arrived=true;break;}
   V3 prev=b.feet;auto steer=delta-b.velocity*.021f;
   b.yaw=std::atan2(-steer.x,-steer.z);
   b.step(1.f/120.f,0,limit7(len(delta)*3.4f,.18f,1.f),false,false);
   stats.ticks++;
   float moved=len(b.feet-prev);stats.length+=moved;
   stats.peak=std::max(stats.peak,std::abs(b.feet.y-prev.y));
   if(moved>.45f||b.active!=source||b.room!=0){stop("discontinuity");return;}
  }
  stats.segments++;
  if(!arrived||std::abs(b.feet.y-dest.y)>.244f){stop(arrived?"wrong height":"blocked");return;}
  if(field.next[i]==i){stats.routes++;return;}
  from=i;i=field.next[i];
 }
 stop("unreachable");
}
int main(int argc,char**argv)try{
 std::setvbuf(stdout,nullptr,_IONBF,0);
 if(argc<2)throw std::runtime_error("navwalk <Campus.gxp> [threads]");
 map(argv[1]);Grid g;
 Archive7 ar;ar.open(fs::u8path(argv[1]));g.read(ar.read("footways.bin"));
 int count=Body::destinations,nth=argc>2?std::clamp(std::stoi(argv[2]),1,8):4;
 std::atomic<int> next{0};vector<Metric8> stats(count);vector<std::thread> pool;
 for(int q=0;q<nth;q++)pool.emplace_back([&]{
  for(;;){
   int goal=next.fetch_add(1);if(goal>=count)break;
   Body target;target.go(goal);Field solution;solution.plan(g,g.nearest(target.feet,.72f));
   for(int source=0;source<count;source++)if(source!=goal)follow8(g,solution,source,goal,stats[goal]);
   const auto&m=stats[goal];std::lock_guard<std::mutex> lock(console8);
   std::printf("DEST %02d passed=%d failed=%d steps=%d length=%.2f m\n",goal,m.routes,m.fail,m.ticks,m.length);
  }
 });
 for(auto&t:pool)t.join();
 Metric8 sum;
 for(auto&m:stats){sum.routes+=m.routes;sum.fail+=m.fail;sum.ticks+=m.ticks;sum.segments+=m.segments;sum.length+=m.length;sum.peak=std::max(sum.peak,m.peak);}
 std::printf("NAV WALK actual Body: %d stations, %d/%d directed routes, %d segments, %d ticks, %.2f m, peak rise=%.4f m, %d failures\n",count,sum.routes,count*(count-1),sum.segments,sum.ticks,sum.length,sum.peak,sum.fail);
 return sum.fail||sum.routes!=count*(count-1)?1:0;
}catch(std::exception&e){std::cerr<<e.what()<<"\n";return 2;}
