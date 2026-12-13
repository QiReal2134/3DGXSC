#pragma once
#include "navdata.hpp"
#include <future>
struct Guide8 {
 path8::Grid grid;path8::Field solution;
 std::future<path8::Field> work;
 int pending=-1;
 void finish(){if(work.valid())work.wait();}
 int target=-1,left=-1,clock=0,level=0;
 double arrival=-1;
 vector<V3> trail;
 void load(Archive7&files){
  grid.read(files.read("footways.bin"));
  std::cout<<"Walk planner: "<<grid.nodes.size()<<" connected floor samples, 0.32 m spacing\n";
 }
 void update(int &requested,const walk7::Body&b,float yaw,bool suspended){
  trail.clear();left=-1;clock=level=0;
  if(work.valid()&&work.wait_for(std::chrono::seconds(0))==std::future_status::ready){
   auto latest=work.get();if(pending==requested){solution=std::move(latest);target=pending;arrival=-1;}pending=-1;
  }
  if(requested<0){target=-1;arrival=-1;return;}
  if(suspended)return;
  if(requested!=target){
   if(work.valid()){left=-3;return;}
   walk7::Body destination;destination.go(requested);
   int goal=grid.nearest(destination.feet,.84f);
   if(goal<0){requested=target=-1;return;}
   pending=requested;left=-3;
   work=std::async(std::launch::async,[this,goal](){path8::Field f;f.plan(grid,goal);return f;});
   return;
  }
  int first=grid.nearest(b.feet,2.41f);
  if(first<0||first>=int(solution.next.size())||solution.next[first]<0){left=-2;return;}
  float remaining=solution.meters[first];
  if(remaining<1.29f){
   left=0;if(arrival<0)arrival=seconds7();
   if(seconds7()-arrival>3.25){requested=target=-1;left=-1;}
   return;
  }
  arrival=-1;left=int(std::ceil(remaining));
  int i=first;for(int k=0;k<115;k++){
   trail.push_back(grid.nodes[i].v);int j=solution.next[i];
   if(j==i||j<0)break;i=j;
  }
  if(trail.size()<2)return;
  V3 q=trail[std::min<size_t>(trail.size()-1,6)]-b.feet;
  float r=std::atan2(-q.x,-q.z);
  clock=(int(std::lround(std::remainder(yaw-r,2*PI7)*24/PI7))+48)%48;
  float h=trail[std::min<size_t>(trail.size()-1,10)].y-b.feet.y;
  level=h>.42f?1:h<-.42f?-1:0;
 }
 // Every arrow belongs to the floor it marks, so a wall or another story
 // occludes it. Sampling is stable as the observer walks down the path.
 template<class Emit>void draw(Emit emit)const{
  if(left<=0||trail.size()<2)return;
  auto pt=[&](int k){return trail[std::clamp(k,0,int(trail.size())-1)];};
  float s=0,previous=-1;
  for(int i=1;i<int(trail.size());i++){
   V3 diff=pt(i)-pt(i-1);s+=len(diff);
   if(s>33.f)break;
   bool steep=std::abs(pt(i+1).y-pt(i-1).y)>.145f;
   if(s<.81f||s-previous<(steep?.727f:1.24f))continue;
   V3 here=pt(i),d=pt(i+2)-pt(i-2);
   float slope=limit7(d.y/std::max(.01f,std::hypot(d.x,d.z)),-.62f,.62f);d.y=0;
   d=unit(d);V3 side(-d.z,0,d.x);d.y=slope;
   if(!steep)here+=(pt(i+1)+pt(i-1)-here*2.f)*.24f;
   here.y+=steep?.146f:.054f;
   auto mark=[&](V3 p,u32 color){emit(p,V3(0,1,0),color);};
   auto band=[&](float w,float l,float tip,float y,u32 color){
    V3 v=here+V3(0,y,0);
    for(float r:{-1.f,1.f}){
     V3 a=v+side*(r*w)-d*l, b=v+d*tip, c=v+d*(tip-.118f*w/.215f),q=v+side*(r*w)-d*(l+.118f*w/.215f);
     mark(a,color);mark(b,color);mark(q,color);mark(q,color);mark(b,color);mark(c,color);
    }
   };
   float w=steep?.177f:.238f;
   band(w+.03f,.027f,.152f,.0f,0x12464B);
   band(w,.036f,.124f,.006f,0x79F7CF);
   previous=s;
  }
 }
};
