// Directly replay filmed routes, independently of the navigation grid.
// A sample may place the body once. Thereafter it only uses walk + look.
#define main embedded_motion_entrypoint
#include "motion.cpp"
#undef main
using Walker=walk7::Body;
static std::string at12(V3 p){std::ostringstream s;s<<std::fixed<<std::setprecision(3)<<p.x<<","<<p.y<<","<<p.z;return s.str();}
int main(int argc,char**argv) try {
 if(argc<3)throw std::runtime_error("survey_walk package.gxp paths.txt [filter]");
 std::setvbuf(stdout,nullptr,_IONBF,0);
 map(argv[1]);std::ifstream routes(fs::u8path(argv[2]));
 if(!routes)throw std::runtime_error("Missing path list");
 std::string line,route;int runs=0,failed=0,seg=0,total=0,steps=0;
 float mileage=0,peak=0,maxH=0,minH=0;bool test=false,ok=false;Walker b;
 auto report=[&](){
  if(!test)return;
  runs++;failed+=!ok;
  std::cout<<(ok?"PASS ":"FAIL ")<<route<<" legs="<<seg<<" ticks="<<steps<<" length="<<mileage<<" m y="<<minH<<".."<<maxH<<" peakStep="<<peak<<" end="<<at12(b.feet)<<"\n";
 };
 while(std::getline(routes,line)){
  if(line.empty()||line.front()=='#')continue;
  std::istringstream stream(line);std::string first;stream>>first;if(first.empty())continue;
  if(first==">"){
   report();stream>>route;test=argc<4||route.find(argv[3])!=std::string::npos;
   ok=true;seg=0;steps=0;mileage=peak=0;maxH=-100;minH=100;b=Walker();continue;
  }
  if(!test||!ok)continue;
  float x,y,z;if(!(stream>>x>>y>>z))throw std::runtime_error("bad waypoint: "+line);
  V3 dest=first=="F"?Walker::world(x,z,y):first=="G"?Walker::world(x,z,y,true):V3(x,y,z);
  auto fail=[&](const char*why){
   std::cout<<"  "<<route<<" leg="<<seg<<" "<<why<<" goal="<<at12(dest)<<" here="<<at12(b.feet)<<" F="<<at12(Walker::local(b.feet))<<" delta="<<len(dest-b.feet)<<"\n";ok=false;
  };
  if(!seg){b.feet=dest;b.feet.y=b.groundAt(dest,.198f,.82f);b.viewH=b.feet.y;b.stop();if(std::abs(dest.y-b.feet.y)>.192f)fail("no floor at start");}
  else{
   float last=1e5;int stalled=0;
   for(int k=0;k<4000&&ok;++k){
    V3 d=dest-b.feet;d.y=0;
    if(len(d)<.056f)break;
    if(len(d)<last-.0008f){last=len(d);stalled=0;}else if(++stalled>118){fail("blocked");break;}
    V3 guide=d-b.velocity*.016f,start=b.feet;
    b.yaw=std::atan2(-guide.x,-guide.z);
    b.step(1.f/120.f,0,limit7(len(d)*4.7f,.25f,1.f),false,false);
    steps++;float moved=len(b.feet-start);
    peak=std::max(peak,std::abs(b.feet.y-start.y));mileage+=moved;
    maxH=std::max(b.feet.y,maxH);minH=std::min(b.feet.y,minH);
    if(moved>.4f||b.room||!b.safe(b.feet))fail("discontinuity");
   }
   if(ok&&len(dest-b.feet)>.202f)fail("missed height or endpoint");
  }
  total++;seg++;
 }
 report();std::cout<<"DIRECT "<<runs-failed<<"/"<<runs<<" routes; "<<total<<" waypoints, "<<failed<<" failures\n";
 return !runs||failed?1:0;
}catch(std::exception&ex){std::cerr<<ex.what()<<"\n";return 2;}
