#pragma once
#include <queue>
#include <limits>
// A navigation graph never moves the player. It describes both directions
// of horizontal steps checked by the real character against the one campus BVH.
namespace path8 {
// Extend 36 columns west and 22 rows south without shifting previous cells.
constexpr float scale=.32f, X0=-91.52f,Z0=-86.f;
constexpr int W=563,H=529,Cells=W*H;
inline int ix(float x){return int(std::lround((x-X0)/scale));}
inline int iz(float z){return int(std::lround((z-Z0)/scale));}
inline float wx(int x){return X0+scale*x;}
inline float wz(int z){return Z0+scale*z;}
struct Node {V3 v;int edge[4]{-1,-1,-1,-1};int margin=0;};
static_assert(sizeof(Node)==32);
struct Grid {
 vector<Node> nodes;
 vector<int> offset;
 void index(){
  offset.assign(Cells+1,0);int last=-1;
  for(const auto&n:nodes){
   if(!std::isfinite(n.v.x)||!std::isfinite(n.v.y)||!std::isfinite(n.v.z))throw std::runtime_error("Invalid path coordinate");
   int x=ix(n.v.x),z=iz(n.v.z);
   if(x<0||x>=W||z<0||z>=H)throw std::runtime_error("Path cell outside campus");
   int cell=x+z*W;
   if(cell<last)throw std::runtime_error("Unordered path cell");
   for(int i:n.edge)if(i< -1||i>=int(nodes.size()))throw std::runtime_error("Invalid walking edge");
   offset[cell+1]++;last=cell;
  }
  for(int k=1;k<=Cells;k++)offset[k]+=offset[k-1];
 }
 void read(const vector<u8>&data){
  u32 count=0;
  if(data.size()<8||std::memcmp("GXW8",data.data(),4)!=0)throw std::runtime_error("Invalid walking map");
  std::memcpy(&count,data.data()+4,4);
  if(count==0||count>Cells*9||data.size()!=sizeof(Node)*size_t(count)+8)throw std::runtime_error("Walking map size");
  nodes.resize(count);std::memcpy(nodes.data(),data.data()+8,nodes.size()*sizeof(Node));index();
 }
 int nearest(V3 p,float radius=1.82f)const{
  const int x=ix(p.x),z=iz(p.z),r=int(std::ceil(radius/scale));
  float best=radius*radius;int found=-1;
  for(int j=std::max(0,z-r);j<=std::min(H-1,z+r);j++){
   int first=std::max(0,x-r),last=std::min(W-1,x+r);
   if(first>last)continue;
   for(int i=offset[first+j*W];i<offset[last+j*W+1];i++){
    V3 d=nodes[i].v-p;d.y*=1.53f;
    float q=dot(d,d);if(q<best){best=q;found=i;}
   }
  }
  return found;
 }
 // Diagonals are allowed only if both orthogonal alternatives exist at this
 // elevation. This forbids slipping through closed door jambs or over railings.
 template<class F>inline void adjacent(int i,F add)const{
  auto&a=nodes[i];
  for(int j=0;j<4;j++){
   int k=a.edge[j];if(k<0)continue;
   add(k,scale);
   int m=(j+1)%4,b=a.edge[m];if(b<0)continue;
   int q=nodes[k].edge[m];
   if(q>=0&&q==nodes[b].edge[j]&&std::abs(nodes[q].v.y-a.v.y)<.36f)add(q,scale*1.41421356f);
  }
 }
};
struct Field {
 vector<float> cost,meters;vector<int> next;
 void plan(const Grid&g,int goal){
  const size_t n=g.nodes.size();
  if(goal<0||goal>=int(n))throw std::runtime_error("No walkable point at destination");
  cost.assign(n,1.e20f);meters.assign(n,1.e20f);next.assign(n,-1);
  using Pair=std::pair<float,int>;std::priority_queue<Pair,vector<Pair>,std::greater<Pair>> open;
  next[goal]=goal;cost[goal]=meters[goal]=0;open.emplace(0,goal);
  while(!open.empty()){
   auto [d,i]=open.top();open.pop();if(d>cost[i])continue;
   g.adjacent(i,[&](int k,float l){
    const auto&a=g.nodes[i];const auto&b=g.nodes[k];
    float dy=std::abs(b.v.y-a.v.y),distance=std::sqrt(l*l+dy*dy);
    int j=std::min(a.margin,b.margin);
    float t=d+distance*(j==0?2.04f:j==1?1.34f:j==2?1.135f:j==3?1.042f:1.f)+.33f*dy;
    if(cost[k]>t){cost[k]=t;meters[k]=meters[i]+distance;next[k]=i;open.emplace(t,k);}
   });
  }
 }
};
}
