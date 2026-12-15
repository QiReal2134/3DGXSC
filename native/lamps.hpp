#pragma once
#include <map>
// Reunite exported triangles at the UV/normal seams of each luminous solid.
// The old 24-vertex assumption described only boxes. It split cylinders
// into invented lamp positions and could span two unrelated fixtures.
// Non-luminous trim, signs, indoor panels and sports canopy are separate.
struct SiteLights11 {
 struct Emitter {V4 source,shape;};
 vector<Emitter> lights;
 enum Form {Ceiling=0,Slanted=1,Lantern=2,InGround=3,Wall=4};
 static constexpr int X=64,Y=12,Z=64;
 void collect(const Material7& m,const GPUVertex7* v,const FaceIdx7* tri){
  // The west link is open to the lightwell. Its canopy lenses use the
  // exterior cells, even though the export groups it with the B1 finish.
  // A green direction plaque clones b8Glow for appearance, not illumination.
  if(!m.has(LIT)||m.has(CITY7)||(m.has(INTERIOR8)&&!m.pref("13W"))||
     m.emission<1.35f||m.pref("05  ")||std::strstr(m.name," · exit13")||
     !(m.is("lamp")||m.is("b8Glow")||m.is("light")))return;
  vector<u32> parent(m.nv);std::iota(parent.begin(),parent.end(),0u);
  auto root=[&](u32 a){
   while(parent[a]!=a){parent[a]=parent[parent[a]];a=parent[a];}
   return a;
  };
  auto merge=[&](u32 a,u32 b){a=root(a);b=root(b);if(a!=b)parent[std::max(a,b)]=std::min(a,b);};
  std::map<std::array<int,3>,u32> vertex;
  for(u32 j=0;j<m.nv;j++){
   auto p=v[j].p;
   std::array<int,3> xyz={int(std::round(p.x*5000)),int(std::round(p.y*5000)),int(std::round(p.z*5000))};
   auto entry=vertex.emplace(xyz,j);if(!entry.second)merge(j,entry.first->second);
  }
  for(u32 j=0;j<m.nt;j++){
   auto t=tri[j];merge(t.a,t.b);merge(t.a,t.c);
  }
  std::map<u32,Bounds7> components;
  for(u32 j=0;j<m.nv;j++)components[root(j)].add(v[j].p);
  for(const auto& node:components){
   auto p=node.second.center(),h=node.second.halfs();
   float span=len(h);
   if(span<.009f||span>4.7f||p.y>25||p.y< -5.5f)continue;
   Form form=h.y<.032f&&std::min(h.x,h.z)>h.y*.7f?(p.y< -3.85f?InGround:Ceiling):
             h.x>.27f&&h.y>.16f&&h.z<.06f?Slanted:
             h.y<.16f&&h.z>.055f?Lantern:Wall;
   // Integrate area for flat strips and luminous span for lanterns.
   // The signed flux also carries the cooler atrium/stair lens family.
   float power=form==Ceiling?1.88f+3.75f*std::sqrt(4*h.x*h.z):
               form==Slanted?3.92f:form==InGround?1.01f:form==Lantern?1.86f:1.25f+1.07f*span;
   power*=m.emission/2.85f;
   lights.push_back({{p,m.is("b8Glow")?-power:power},{h,float(form)}});
  }
 }
 void append(vector<V4>& grid){
  // Sparse lists, not nearest-light substitution: include an emitter in
  // every cell reached by its falloff. No abrupt swap when crossing a bin.
  const size_t start=grid.size();
  grid.resize(start+X*Y*Z);
  vector<vector<u32>> bins(X*Y*Z);
  std::array<u32,5> families{};
  for(u32 i=0;i<lights.size();i++){
   const auto& light=lights[i];
   auto p=light.source.xyz();int form=int(light.shape.w);families[form]++;
   int x0=int((p.x+96)/3),z0=int((p.z+96)/3),y0=int((p.y+6)/3);
   for(int y=std::max(0,y0-4);y<=std::min(Y-1,y0+4);y++)
   for(int z=std::max(0,z0-4);z<=std::min(Z-1,z0+4);z++)
   for(int x=std::max(0,x0-4);x<=std::min(X-1,x0+4);x++){
    V3 d=p-V3(3*x-94.5f,3*y-4.5f,3*z-94.5f);
    if((form==Ceiling&&d.y< -1.5f)||(form==InGround&&d.y>1.5f))continue;
    auto distance=max7(abs7(d)-V3(1.5f),V3());
    if(dot(distance,distance)<(form==Ceiling?105.f:form==Slanted?81.f:42.25f))
     bins[(y*Z+z)*X+x].push_back(i);
   }
  }
  size_t maxCount=0,filled=0;
  for(size_t cell=0;cell<bins.size();cell++){
   const auto& refs=bins[cell];if(refs.empty())continue;
   maxCount=std::max(maxCount,refs.size());++filled;
   grid[start+cell]={float(grid.size()),float(refs.size()),0,0};
   for(auto j:refs){grid.push_back(lights[j].source);grid.push_back(lights[j].shape);}
  }
  if(grid.size()>=16777216u||maxCount>64)throw std::runtime_error("Campus emitter list overflow");
  std::cout<<"Campus area lights: "<<lights.size()<<" connected lenses; ceiling "<<families[0]
           <<", angled "<<families[1]<<", bollard "<<families[2]<<", uplight "<<families[3]
           <<", wall "<<families[4]<<"; "<<filled<<" occupied cells, max "<<maxCount<<" candidates\n";
  vector<Emitter>().swap(lights);
 }
};
