// Refine the source multi-storey graph against the actual swept capsule.
// In particular, remove paths the former sparse rays took through handrails.
#define main importedmotion
#include "motion.cpp"
#undef main
#include "../native/navdata.hpp"
#include <atomic>
using namespace path8;
template<class Fn>void spread(int count,Fn fn){
 std::atomic<int> next=0;vector<std::thread> tasks;
 for(int i=0;i<5;i++)tasks.emplace_back([&]{
  while(true){int first=next.fetch_add(64);if(first>=count)break;
   for(int j=first;j<std::min(count,first+64);j++)fn(j);
  }
 });
 for(auto& t:tasks)t.join();
}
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
int main(int ac,char** av){
 std::cout.setf(std::ios::unitbuf);
 try{
  if(ac!=3)throw std::runtime_error("Expected original Campus.gxp and output path");
  map(av[1]);Archive7 ar;ar.open(fs::u8path(av[1]));Grid g;g.read(ar.read("footways.bin"));
  int total=int(g.nodes.size());std::cout<<"Source nodes="<<total<<"\n";
  vector<u8> valid(total);spread(total,[&](int i){valid[i]=fits(g.nodes[i].v);});
  std::cout<<"Standing clearance passes="<<std::count(valid.begin(),valid.end(),1)<<"\n";
  // Evaluate each undirected edge once, writing only its two owned fields.
  spread(total,[&](int i){
   auto& a=g.nodes[i];
   for(int k=0;k<2;k++){
    int j=a.edge[k];if(j<0)continue;auto&b=g.nodes[j];
    if(!valid[i]||!valid[j]||!link(a.v,b.v)||!link(b.v,a.v)){a.edge[k]=-1;b.edge[2+k]=-1;}
   }
  });
  vector<int> group(total,-1),size;std::queue<int> q;
  for(int i=0;i<total;i++){
   if(!valid[i]||group[i]>=0)continue;
   int n=0,id=int(size.size());q.push(i);group[i]=id;
   while(!q.empty()){
    auto k=q.front();q.pop();n++;
    for(int j:g.nodes[k].edge)if(j>=0&&group[j]<0){group[j]=id;q.push(j);}
   }
   size.push_back(n);
  }
  int largest=int(std::max_element(size.begin(),size.end())-size.begin());
  Grid out;vector<int> ids(total,-1);
  for(int i=0;i<total;i++)if(group[i]==largest){ids[i]=int(out.nodes.size());out.nodes.push_back(g.nodes[i]);}
  int edges=0;
  for(int i=0;i<int(out.nodes.size());i++){
   auto& n=out.nodes[i];n.margin=32;
   for(auto& j:n.edge){if(j>=0){j=ids[j];edges++;}if(j<0)n.margin=0;}
   if(n.margin==0)q.push(i);
  }
  while(!q.empty()){
   int k=q.front();q.pop();auto& n=out.nodes[k];
   for(int j:n.edge)if(j>=0&&out.nodes[j].margin>n.margin+1){out.nodes[j].margin=n.margin+1;q.push(j);}
  }
  out.index();
  std::cout<<"Capsule graph nodes="<<out.nodes.size()<<" links="<<edges/2<<" islands="<<size.size()<<"\n";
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
