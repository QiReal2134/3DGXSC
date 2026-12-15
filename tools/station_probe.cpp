// Walk to and read the real zone caption at every menu entry, with geometry loaded.
#define main embedded_motion_entrypoint
#include "motion.cpp"
#undef main
#include <sstream>
// Same capsule and clearance margin as build_paths12.cpp::fits. Centre
// floor rays alone do not detect a station that clips an adjacent wall.
static bool fits13(V3 p){
 constexpr float r=B::hull+.005f;
 const V3 low=p+V3(0,B::stepHeight+B::hull,0),high=p+V3(0,B::stature-B::hull,0);
 bool clear=true;
 contact9::nearby(0,low-V3(r),high+V3(r),[&](const Triangle7& t){
  if(clear&&contact9::measure(low,high,t).d2<r*r)clear=false;
 });
 return clear;
}
// These assertions describe labels only. In particular a point behind an
// opaque window is NOT a new destination or evidence of a walkable room.
static int plan13(){
 int n=0,bad=0;
 auto check=[&](char space,float x,float y,float z,int want,bool indoor){
  V3 p=space=='W'?V3(x,y,z):B::world(x,z,y,space=='G');
  Place8 got=place8(p);++n;
  if(got.id!=want||got.inside!=indoor){
   ++bad;
   std::cout<<"FAIL PLAN "<<space<<" "<<x<<" "<<y<<" "<<z<<" want="<<want<<" inside="<<indoor<<" got="<<got.id<<" inside="<<got.inside<<"\n";
  }
 };
 check('G',0,.236f,26.1f,10,true);
 check('G',0,.17f,26.8f,91,false);
 check('G',0,5.452f,26.8f,6,false);
 check('G',0,.236f,-5,10,true);
 check('G',0,.236f,-5.5f,97,true);
 check('W',-74,.18f,-52,99,true);
 check('W',-64.5f,.17f,-55,94,false);
 check('W',-82,.17f,-55,95,false);
 check('F',-34,.15f,-5.32f,92,false);
 check('F',-34,-3.95f,-5.32f,56,false);
 check('G',0,5.49f,-20,8,true);
 check('G',-19.5f,5.452f,0,6,false);
 check('G',19.5f,5.452f,0,6,false);
 for(int j=0;j<=18;++j){
  const float a=j*PI7/18.f;
  for(int side:{-1,1})check('G',19.5f*std::cos(a),5.452f,side*(8.25f+19.5f*std::sin(a)),6,false);
 }
 std::cout<<"PLAN "<<n-bad<<"/"<<n<<" synthetic footprint checks only (no floor or standability claim)\n";
 return bad;
}
int main(int argc,char**argv) try {
 if(argc<2)throw std::runtime_error("station_probe Campus.gxp [points.txt ...]");
 map(argv[1]);int fail=0;
 auto check=[&](int i,V3 p,float yaw,int expected,float originalY,int expectedInside=-1){
    auto z=place8(p,yaw);B b;b.feet=p;
    const bool street=(expected>=91&&expected<=96)||expected==98;
    const bool exterior=street||expected==6||expected==14||expected==56||expected==85||expected==84||expected==88;
    const bool zone=!exterior||(!z.inside&&z.reflection< -99.f);
    const bool indoor=(expected!=8&&expected!=10&&expected!=11&&expected!=15&&expected!=17&&expected!=41&&expected!=97&&expected!=99)||z.inside;
    const bool clear=fits13(p);
    const bool enclosure=expectedInside<0||int(z.inside)==expectedInside;
    const bool good=zone&&indoor&&enclosure&&z.id==expected&&b.safe(p)&&clear&&std::abs(b.groundAt(p)-p.y)<.051&&std::abs(originalY-p.y)<.125f;
    V3 g=B::local(p,true),f=B::local(p);
    std::cout<<(good?"PASS":"FAIL")<<" "<<i<<" want="<<expected<<" got="<<z.id
       <<" world="<<p.x<<","<<p.y<<","<<p.z<<" G="<<g.x<<","<<g.z<<" F="<<f.x<<","<<f.z<<" inside="<<z.inside<<" reflect="<<z.reflection<<" safe="<<b.safe(p)<<" capsule="<<clear<<" floor="<<b.groundAt(p)<<"\n";
    if(!good)fail++;
 };
 for(int i=0;i<B::destinations;i++){B b;b.go(i);check(i,b.feet,b.yaw,index8::locations[i],b.feet.y);}
 std::cout<<"MENU "<<B::destinations-fail<<"/"<<B::destinations<<" labels + standability\n";
 fail+=plan13();
 // Test real walkable approaches on both sides of thresholds. These are
 // independent of the 51 plan-only checks and the two control files.
 int edges=0,oldFail=fail;
 auto approach=[&](char frame,float x,float y,float z,int label,bool indoor){
  V3 p=frame=='W'?V3(x,y,z):B::world(x,z,y,frame=='G');B b;b.feet=p;
  float h=b.groundAt(p,.205,.535);if(h> -100)p.y=h;
  check(500+edges++,p,0,label,y,indoor);
 };
 // 0454: two neighbouring rooms opening on the same passage.
 approach('W',25.75f,5.493f,-18.02f,13,true);
 approach('W',25.75f,5.485f,-13.974f,32,true);
 approach('W',27.61f,5.485f,-13.905f,32,true);
 approach('W',29.17f,5.485f,-13.944f,32,true);
 approach('W',29.17f,5.493f,-17.838f,21,true);
 // 0472: split, raised branch and doorway. The upper slab is not a room at grade.
 approach('W',-13.5f,.171f,-50.80f,100,false);
 approach('W',-14.36f,.171f,-54.3f,100,false);
 approach('W',-13.20f,.171f,-54.f,100,false);
 approach('W',-13.60f,.171f,-56.25f,100,false);
 approach('W',-13.97f,.302f,-57.27f,100,false);
 approach('W',-14.05f,.437f,-58.5f,100,false);
 approach('W',-14.08f,.437f,-61.7f,100,false);
 approach('W',-14.08f,.580f,-64.04f,100,false);
 approach('W',-13.08f,.580f,-64.04f,100,false);
 approach('W',-12.79f,.580f,-64.04f,26,true);
 approach('W',-11.7f,.580f,-64.04f,26,true);
 approach('W',-15.47f,.171f,-57.3f,100,false);
 approach('W',-16.39f,.171f,-59.60f,100,false);
 approach('W',-17.58f,.171f,-63.50f,100,false);
 approach('W',-18.22f,.171f,-66.60f,100,false);
 approach('W',-16.56f,.307f,-68.26f,100,false);
 approach('W',-16.19f,.444f,-68.26f,100,false);
 approach('W',-15.57f,.580f,-68.26f,100,false);
 approach('W',-18.72f,.171f,-70.75f,100,false);
 approach('W',-20.50f,.171f,-75.10f,100,false);
 approach('W',-23.f,.172f,-79.82f,93,false);
 // 0472: south vestibule, cross-passage and the landings of the two upper bridges.
 approach('W',24.351f,.25f,11.536f,90,false);
 approach('W',25.f,.25f,13.03f,36,false);
 approach('W',25.037f,.25f,13.201f,46,true);
 approach('W',21.812f,.25f,14.513f,46,true);
 approach('W',24.85f,.25f,19.32f,46,true);
 approach('W',29.28f,.25f,20.047f,31,true);
 approach('W',10.218f,5.485f,-12.f,85,false);
 approach('W',10.349f,5.485f,-12.f,32,true);
 approach('W',12.201f,5.485f,18.9f,84,false);
 approach('W',12.381f,5.485f,18.9f,47,true);
 // 0472: the entry is on the chord, not the rounded perimeter.
 approach('G',10.23665f,.236f,23.26088f,10,true);
 approach('G',10.35665f,.238f,23.46872f,91,false);
 std::cout<<"THRESHOLDS "<<edges-(fail-oldFail)<<"/"<<edges<<" caption + enclosure + floor + capsule\n";
 int number=100;
 for(int file=2;file<argc;++file){
    std::ifstream in(fs::u8path(argv[file])); if(!in)throw std::runtime_error(std::string("Cannot open point file: ")+argv[file]);
    int expected,n=0,k=fail,line=0;char a;float x,y,z,angle;std::string raw;
    while(std::getline(in,raw)){
      ++line;
      std::istringstream row(raw.substr(0,raw.find('#')));
      if(!(row>>a))continue;
      if((a!='W'&&a!='F'&&a!='G')||!(row>>x>>y>>z>>angle>>expected)||!(row>>std::ws).eof()||
         !std::isfinite(x)||!std::isfinite(y)||!std::isfinite(z)||!std::isfinite(angle))
        throw std::runtime_error(std::string("Malformed point: ")+argv[file]+":"+std::to_string(line));
      V3 p=a=='W'?V3(x,y,z):B::world(x,z,y,a=='G');B b;b.feet=p;
      p.y=b.groundAt(p,.205,.535);if(p.y< -100)p.y=y;
      check(number++,p,angle,expected,y);++n;
    }
    if(!in.eof()||!n)throw std::runtime_error(std::string("Unreadable or empty point file: ")+argv[file]);
    std::cout<<"POINTS "<<n-(fail-k)<<"/"<<n<<" additional points: "<<argv[file]<<"\n";
 }
 return fail?1:0;
}catch(std::exception&ex){std::cerr<<ex.what()<<"\n";return 2;}
