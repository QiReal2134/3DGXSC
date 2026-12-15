// Refine the source multi-storey graph against the actual swept capsule.
// In particular, remove paths the former sparse rays took through handrails.
#define main importedmotion
#include "motion.cpp"
#undef main
#include "../native/navdata.hpp"
#include <atomic>
using Body=B;namespace pn=path8;using pn::Grid;
bool fits(V3 v){
 constexpr float r=B::hull+.005f;V3 a=v+V3(0,B::stepHeight+B::hull,0),b=v+V3(0,B::stature-B::hull,0);
 bool clear=true;
 contact9::nearby(0,a-V3(r),b+V3(r),[&](const Triangle7&t){
  if(!clear)return;
  auto q=contact9::measure(a,b,t);
  if(q.d2<r*r)clear=false;
 });
 return clear;
}
bool link(V3 a,V3 b){
 B body;body.feet=a;body.viewH=a.y;
 V3 d=b-a;d.y=0;
 for(int i=0;i<7;i++)body.advance(d/7.f);
 if(!body.grounded||len(body.feet-b)>.034f)return false;
 return true;
}
const auto started8=seconds7();
static void info8(const string&s){std::cout<<std::fixed<<std::setprecision(2)<<seconds7()-started8<<" s  "<<s<<"\n";}
template<class F>static void parallel8(int n,F body){
 std::atomic<int> next(0);vector<std::thread> threads;
 for(int k=0;k<8;k++)threads.emplace_back([&]{
  for(;;){int from=next.fetch_add(96);if(from>=n)break;
   for(int i=from;i<std::min(from+96,n);++i)body(i);
  }
 });
 for(auto&t:threads)t.join();
}
static Grid build8(){
 vector<vector<float>> columns(pn::Cells);
 for(auto&t:physics7[0].tris){
  V3 v=t.o,e=t.e,f=t.f,normal=cross(e,f);
  if(std::abs(normal.y)<.0026f||normal.y*normal.y<.515f*dot(normal,normal))continue;
  V3 a=min7(v,min7(v+e,v+f)),b=max7(v,max7(v+e,v+f));
  if(b.y<-4.395f||a.y>22.12f)continue;
  int x0=std::max(0,pn::ix(a.x)),x1=std::min(pn::W-1,pn::ix(b.x));
  int z0=std::max(0,pn::iz(a.z)),z1=std::min(pn::H-1,pn::iz(b.z));
  for(int iz=z0;iz<=z1;iz++)for(int ix=x0;ix<=x1;ix++){
   float x=pn::wx(ix)-v.x,z=pn::wz(iz)-v.z;
   float s=(z*f.x-x*f.z)/normal.y,q=(x*e.z-z*e.x)/normal.y;
   if(s<-.00002f||q<-.00002f||s+q>1.00002f)continue;
   float h=v.y+s*e.y+q*f.y;if(h>=-4.395f&&h<=22.12f)columns[ix+iz*pn::W].push_back(h);
  }
 }
 info8("surface rasterised");
 parallel8(pn::Cells,[&](int cell){
  auto&col=columns[cell];if(col.empty())return;
  std::sort(col.begin(),col.end(),std::greater<float>());Body body;
  float prev=1e4f;int n=0;
  for(float y:col){
   if(prev-y<.026f)continue;prev=y;
   V3 v={pn::wx(cell%pn::W),y,pn::wz(cell/pn::W)};
   if(!body.safe(v)||std::abs(body.groundAt(v)-y)>.018f)continue;
   if(ray7(0,v+V3(0,.082f,0),{0,1,0},1.626f)<=1.626f)continue;
   if(fits(v))col[n++]=y;
  }
  col.resize(n);
 });
 Grid g;
 for(int i=0;i<pn::Cells;i++)for(float h:columns[i])g.nodes.push_back({V3{pn::wx(i%pn::W),h,pn::wz(i/pn::W)}});
 columns.clear();g.index();
 info8(std::to_string(g.nodes.size())+" positions with standing clearance");
 parallel8(int(g.nodes.size()),[&](int i){
  auto&n=g.nodes[i];int x=pn::ix(n.v.x),z=pn::iz(n.v.z);
  for(int a=0;a<2;a++){
   if((a==0&&x+1>=pn::W)||(a==1&&z+1>=pn::H))continue;
   int nb=x+z*pn::W+(a==0?1:pn::W);
   for(int j=g.offset[nb];j<g.offset[nb+1];j++){
    auto&o=g.nodes[j];
    if(std::abs(n.v.y-o.v.y)>.376f)continue;
    V3 mid=lerp7(o.v,n.v,.5f);Body b;
    if(std::abs(b.groundAt(mid)-mid.y)>.242f)continue;
    if(ray7(0,mid+V3(0,.363f,0),V3(0,1,0),1.36f)<1.36f)continue;
    if(!link(n.v,o.v)||!link(o.v,n.v))continue;
    // There is only one possible floor within .376 m (1.70 m headroom).
    n.edge[a]=j;o.edge[a+2]=i;break;
   }
  }
 });
 info8("bidirectional Body sweeps done");
 vector<int> comp(g.nodes.size(),-1);vector<int> sizes;
 for(int i=0;i<int(g.nodes.size());i++){
  if(comp[i]>=0)continue;
  std::queue<int> open;open.push(i);int k=sizes.size();comp[i]=k;int count=0;
  while(!open.empty()){
   int v=open.front();open.pop();count++;
   for(int j:g.nodes[v].edge)if(j>=0&&comp[j]<0){comp[j]=k;open.push(j);}
  }
  sizes.push_back(count);
 }
 int chosen=int(std::max_element(sizes.begin(),sizes.end())-sizes.begin());
 for(int j=0;j<int(sizes.size());j++)if(sizes[j]>110){
  int k=int(std::find(comp.begin(),comp.end(),j)-comp.begin());
  std::cout<<"COMPONENT "<<j<<" "<<sizes[j]<<" nodes first="<<g.nodes[k].v.x<<","<<g.nodes[k].v.y<<","<<g.nodes[k].v.z<<"\n";
 }
 Grid main;vector<int> mapping(g.nodes.size(),-1);
 for(int i=0;i<int(g.nodes.size());i++)if(comp[i]==chosen){
  mapping[i]=int(main.nodes.size());main.nodes.push_back(g.nodes[i]);
 }
 size_t edges=0;std::queue<int> open;
 for(int i=0;i<int(main.nodes.size());i++){
  auto&n=main.nodes[i];int degree=0;
  for(int&j:n.edge)if(j>=0){j=mapping[j];if(j<0)throw std::runtime_error("Component leak");edges++;degree++;}
  n.margin=degree==4?32:0;if(n.margin==0)open.push(i);
 }
 while(!open.empty()){
  int i=open.front();open.pop();
  for(int j:main.nodes[i].edge)if(j>=0&&main.nodes[j].margin>main.nodes[i].margin+1){
   main.nodes[j].margin=main.nodes[i].margin+1;open.push(j);
  }
 }
 main.index();
 info8("continuous set: "+std::to_string(main.nodes.size())+" floor samples, "+std::to_string(edges/2)+" two-way links");
 return main;
}
int main(int ac,char** av){
 std::cout.setf(std::ios::unitbuf);
 try{
  if(ac!=3)throw std::runtime_error("Expected original Campus.gxp and output path");
  map(av[1]);Grid out=build8();
  int fail=0;
  for(int i=0;i<B::destinations;i++){
   B b;b.go(i);int p=out.nearest(b.feet,35.f);float d=p<0?1.e6f:len(b.feet-out.nodes[p].v);
   if(d>.71f)fail++;
   std::cout<<"spot="<<i<<" nearest="<<p<<" miss="<<d<<"\n";
  }
  if(fail)throw std::runtime_error("Disconnected starts: "+std::to_string(fail));
  std::ofstream outFile(fs::u8path(av[2]),std::ios::binary);u32 n=u32(out.nodes.size());
  write7(outFile,"GXW8",4);write7(outFile,&n,4);writev7(outFile,out.nodes);
  std::cout<<"PASS capsule traversal graph saved\n";
  return 0;
 }catch(const std::exception&e){std::cerr<<"FAIL "<<e.what()<<"\n";return 2;}
}
