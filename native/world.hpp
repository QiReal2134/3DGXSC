#pragma once
// Campus 08. Right-handed coordinates, X/Z horizontal, Y vertical. All distances in metres.
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <algorithm>
#include <array>
#include <cmath>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <string>
#include <stdexcept>
#include <vector>
#include <cstring>
#include <chrono>
#include <fstream>
#include <filesystem>
#include <iostream>
#include <unordered_map>
#include <memory>
#include <numeric>
#include <sstream>
#include <iomanip>
#include <functional>
#include <thread>
using u32=uint32_t;
using u16=uint16_t;
using u8=uint8_t;
using std::vector;
using std::string;
namespace fs=std::filesystem;
constexpr float PI7=3.14159265358979323846f;
inline float limit7(float x,float lo=0.f,float hi=1.f){return std::max(lo,std::min(hi,x));}
inline float mix7(float a,float b,float t){return a+(b-a)*t;}
inline double seconds7(){using namespace std::chrono;return duration<double>(steady_clock::now().time_since_epoch()).count();}
struct V2 {float x=0,y=0;};
struct V3 {
 float x,y,z;
 constexpr V3():x(0),y(0),z(0){}
 constexpr V3(float a,float b,float c):x(a),y(b),z(c){}
 constexpr explicit V3(float a):x(a),y(a),z(a){}
 float& operator[](int i){return (&x)[i];}
 float operator[](int i)const{return (&x)[i];}
 V3 operator+(V3 a)const{return {x+a.x,y+a.y,z+a.z};}
 V3 operator-(V3 a)const{return {x-a.x,y-a.y,z-a.z};}
 V3 operator-()const{return {-x,-y,-z};}
 V3 operator*(float a)const{return {x*a,y*a,z*a};}
 V3 operator*(V3 a)const{return {x*a.x,y*a.y,z*a.z};}
 V3 operator/(float a)const{return *this*(1.f/a);}
 V3& operator+=(V3 a){return *this=*this+a;}
 V3& operator-=(V3 a){return *this=*this-a;}
 V3& operator*=(float a){return *this=*this*a;}
};
inline V3 operator*(float a,V3 b){return b*a;}
inline float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V3 cross(V3 a,V3 b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float len(V3 a){return std::sqrt(dot(a,a));}
inline V3 unit(V3 a){return a/std::max(1e-14f,len(a));}
inline V3 min7(V3 a,V3 b){return {std::min(a.x,b.x),std::min(a.y,b.y),std::min(a.z,b.z)};}
inline V3 max7(V3 a,V3 b){return {std::max(a.x,b.x),std::max(a.y,b.y),std::max(a.z,b.z)};}
inline V3 abs7(V3 a){return {std::abs(a.x),std::abs(a.y),std::abs(a.z)};}
inline V3 lerp7(V3 a,V3 b,float f){return a+(b-a)*f;}
struct V4 {
 float x,y,z,w;
 constexpr V4():x(0),y(0),z(0),w(0){}
 constexpr V4(float X,float Y,float Z,float W):x(X),y(Y),z(Z),w(W){}
 constexpr V4(V3 v,float a):x(v.x),y(v.y),z(v.z),w(a){}
 constexpr V3 xyz()const{return {x,y,z};}
};
struct Bounds7 {
 V3 mn{1e30f},mx{-1e30f};
 void add(V3 x){mn=min7(mn,x);mx=max7(mx,x);}
 V3 center()const{return (mn+mx)*.5f;}
 V3 halfs()const{return (mx-mn)*.5f;}
 bool in(V3 p)const{return p.x>=mn.x&&p.x<=mx.x&&p.y>=mn.y&&p.y<=mx.y&&p.z>=mn.z&&p.z<=mx.z;}
};
enum SurfaceFlags7:u32 { LEAF=1u,NET=2u,LAWN=4u,GLASS=8u,LIT=16u,WATER=32u,BLEND=64u,FROSTED=128u,PAINT=256u,CLOTH=512u,PLASTER=1024u,CITY7=2048u,NO_SHADOW=4096u,SOLID=8192u,ATHLETICS=16384u,CANOPY=32768u,PAVING=65536u,SCREEN=131072u,CLADDING=262144u,INTERIOR8=1048576u };
// Templates share geometry, illumination UVs and collision offsets.
inline constexpr std::array<V3,7> copy8{{{-17.5f,0,-44.5f},{-6.2f,0,-44.5f},{11.3f,0,0},
 {-17.5f,4,-44.5f},{-6.2f,4,-44.5f},{0,4,0},{11.3f,4,0}}};
struct Material7 {
 u32 room,flags,nv,nf,nt;
 char name[96],material[40],albedo[36],normal[36];
 V3 color;float rough,metal,alpha,cutoff,emission,spec,nscale;
 bool has(u32 mask)const{return (flags&mask)!=0;}
 bool pref(const char* p)const{return std::strncmp(name,p,std::strlen(p))==0;}
 bool is(const char* p)const{return std::strcmp(material,p)==0;}
};
struct FaceIdx7 {u32 a,b,c;};
struct SrcVertex {V3 p,n;V2 uv;};
struct GPUVertex7 {V3 p,n;V2 uv,atlas;};
static_assert(sizeof(SrcVertex)==32&&sizeof(GPUVertex7)==40&&sizeof(Material7)==268);
struct RawObject7 {
 Material7 mat{}; vector<SrcVertex> v; vector<FaceIdx7> tri; vector<u32> count;vector<V3> norm;vector<V2> atlas;
};
inline void read7(std::istream &in,void* p,size_t n){
 if(n&&(!in.read((char*)p,std::streamsize(n))))throw std::runtime_error("Incomplete data block");
}
inline void write7(std::ostream &out,const void *p,size_t n){out.write((const char*)p,std::streamsize(n));if(!out)throw std::runtime_error("Output file error");}
template<class T> void readv7(std::istream& f,vector<T>& a,u32 n){a.resize(n);read7(f,a.data(),size_t(n)*sizeof(T));}
template<class T> void writev7(std::ostream& f,const vector<T>& a){write7(f,a.data(),a.size()*sizeof(T));}
inline vector<RawObject7> readGeo7(const fs::path& p){
 std::ifstream f(p,std::ios::binary);if(!f)throw std::runtime_error("Cannot open source geometry: "+p.string());
 char magic[4];u32 count;read7(f,magic,4);read7(f,&count,4);
 if(memcmp(magic,"GXR7",4)||count>10000)throw std::runtime_error("Invalid GX geometry");
 vector<RawObject7> all(count);
 for(auto&o:all){
  auto&m=o.mat;read7(f,&m,sizeof(m));
  if(m.room>6||m.nv>9000000||m.nf>4000000||m.nt>5000000||m.nf>m.nv||m.nv==0)throw std::runtime_error("Bad polygon count");
  readv7(f,o.v,m.nv);readv7(f,o.count,m.nf);readv7(f,o.norm,m.nf);readv7(f,o.tri,m.nt);
  o.atlas.resize(m.nv,V2{-1,-1});
  if(std::accumulate(o.count.begin(),o.count.end(),0u)!=m.nv)throw std::runtime_error("Loop topology mismatch");
  for(auto t:o.tri)if(t.a>=m.nv||t.b>=m.nv||t.c>=m.nv)throw std::runtime_error("Invalid triangle");
 }
 return all;
}
struct Triangle7 {V3 o,e,f;};
struct RayTree7 {
 struct Node { Bounds7 b; int start=0,n=0; };
 vector<Node> nodes;vector<Triangle7> tris;
 void push(V3 a,V3 b,V3 c){
  V3 e=b-a,f=c-a,cr=cross(e,f);if(dot(cr,cr)>1e-17f)tris.push_back({a,e,f});
 }
 void add(const RawObject7&o){if(!o.mat.has(SOLID))return;for(auto f:o.tri)push(o.v[f.a].p,o.v[f.b].p,o.v[f.c].p);}
 int buildRec(int ix,int start,int count){
  Bounds7 b,cent;
  for(int i=start;i<start+count;i++){
   auto&t=tris[i];b.add(t.o);b.add(t.o+t.e);b.add(t.o+t.f);cent.add(t.o+(t.e+t.f)*.33333333f);
  }
  b.mn-=V3(.000015f);b.mx+=V3(.000015f);nodes[ix].b=b;
  if(count<=7){nodes[ix].n=count; nodes[ix].start=start;return ix;}
  V3 d=cent.mx-cent.mn;int axis=d.x>d.y?0:1;if(d.z>d[axis])axis=2;
  int cut=count/2;
  auto cmp=[axis](const Triangle7&t,const Triangle7&w){return 3*t.o[axis]+t.e[axis]+t.f[axis]<3*w.o[axis]+w.e[axis]+w.f[axis];};
  std::nth_element(tris.begin()+start,tris.begin()+start+cut,tris.begin()+start+count,cmp);
  int next=(int)nodes.size();nodes[ix].start=next;nodes.resize(next+2);
  buildRec(next,start,cut);buildRec(next+1,start+cut,count-cut);return ix;
 }
 void build(){nodes.clear();if(tris.empty())return;nodes.reserve(tris.size()/2);nodes.resize(1);buildRec(0,0,(int)tris.size());}
 static inline float intersectBox(const Bounds7& b,V3 o,V3 invd,float nearD,float farD){
  V3 a=(b.mn-o)*invd,c=(b.mx-o)*invd;
  V3 mn=min7(a,c),mx=max7(a,c);
  float l=std::max(std::max(mn.x,mn.y),std::max(mn.z,nearD)),h=std::min(std::min(mx.x,mx.y),std::min(mx.z,farD));
  return l<=h?l:1e11f;
 }
 float hit(V3 o,V3 dir,float farD,float nearD=.001f)const{
  if(nodes.empty())return 1e9f;
  V3 inv;for(int i=0;i<3;i++)inv[i]=1.f/(std::abs(dir[i])<1e-12f?1e-12f:dir[i]);
  int stack[64];int top=1;stack[0]=0;float result=1e9f;
  while(top>0){
   int ix=stack[--top];auto& n=nodes[ix];
   if(intersectBox(n.b,o,inv,nearD,farD)>farD)continue;
   if(n.n){
    for(int j=n.start;j<n.start+n.n;j++){
     auto&t=tris[j];V3 h=cross(dir,t.f);float det=dot(t.e,h);
     if(std::abs(det)<1e-11f)continue;
     V3 s=o-t.o;float u=dot(s,h)/det;if(u<-.00001f||u>1.00001f)continue;
     V3 q=cross(s,t.e);float v=dot(dir,q)/det;if(v<-.00001f||u+v>1.00001f)continue;
     float a=dot(t.f,q)/det;
     if(a>=nearD&&a<=farD){result=a;farD=a;}
    }
   }else{stack[top++]=n.start;stack[top++]=n.start+1;}
  }
  return result;
 }
};
inline RayTree7 physics7[7];
// Moving classroom leaves have their own small BVH. Never rebuild the campus
// or leave the original, open leaf in the static collision mesh.
inline RayTree7 fixturePhysics;
inline float ray7(int room,V3 origin,V3 unitDir,float maxDist,float minDist=.001f){
 float t=physics7[room].hit(origin,unitDir,maxDist,minDist);
 if(!room&&!fixturePhysics.nodes.empty())
  t=std::min(t,fixturePhysics.hit(origin,unitDir,std::min(maxDist,t),minDist));
 return t;
}

