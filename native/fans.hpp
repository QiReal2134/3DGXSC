#pragma once
// Each classroom has four original, independently oriented three-blade
// rotors on one regulator. The motor bells, shafts and ceiling stay static.
namespace fixtures12 {
struct Fans {
 using V=GPUVertex7;
 static constexpr std::array<V3,4> hubs{{
  {20.372f,8.630f,-21.919f},{20.372f,8.630f,-19.093f},
  {23.655f,8.630f,-21.919f},{23.655f,8.630f,-19.093f}
 }};
 static constexpr float radius=.611f,fullRate=4.2f*PI7; // 126 rpm
 std::array<vector<V>,4> blade;
 struct Bay {Piece7 surface;Buf7 vb;vector<V> verts;};
 std::array<Bay,rooms> bay;
 std::array<float,rooms> speed{},angle{};
 double clock=0;
 static bool motor(const Piece7& p){return p.m.pref("CL8H · 09")&&p.m.is("ceilingFan");}
 u32 triangles()const{
  u32 n=0;for(auto& rotor:blade)n+=u32(rotor.size()/3);return n;
 }
 void extract(Piece7& p,const vector<V>& verts,vector<FaceIdx7>& idx){
  if(!motor(p))return;
  // The 12 mm blade prisms occupy two unique height planes. Test all
  // three corners so the concentric motor caps never enter a rotor.
  if(triangles()||p.start/3+p.m.nt!=idx.size())throw std::runtime_error("Classroom fan range");
  auto* src=verts.data()+p.offset;auto* faces=idx.data()+p.start/3;
  u32 kept=0;
  for(u32 j=0;j<p.m.nt;++j){
   auto f=faces[j];V3 pt=src[f.a].p;
   int k=(pt.x>22.f?2:0)+(pt.z>-20.5f?1:0);
   auto onBlade=[&](u32 i){
    V3 q=src[i].p-hubs[k];
    return std::abs(std::abs(q.y)-.006f)<.0003f&&q.x*q.x+q.z*q.z<radius*radius;
   };
   if(!onBlade(f.a)||!onBlade(f.b)||!onBlade(f.c)){faces[kept++]=f;continue;}
   for(auto i:{f.a,f.b,f.c}){
    V v=src[i];v.p-=hubs[k];v.atlas={-1,-1}; // no baked light from the parked angle
    blade[k].push_back(v);
   }
  }
  for(auto& rotor:blade)if(rotor.size()!=3*28*3)throw std::runtime_error("Incomplete classroom rotor");
  // The renderer builds raster indices, collision and static DXR from the
  // same compacted range. There must be no second set of parked blades.
  p.m.nt=kept;idx.resize(p.start/3+kept);
 }
 void instance(const Piece7& p,int r){
  if(!motor(p))return;
  auto& s=bay[r].surface;s=p;s.b={};
  for(V3 hub:hubs){
   V3 centre=hub+shift(r),span{radius,.007f,radius};
   s.b.add(centre-span);s.b.add(centre+span);
  }
 }
 void pose(int r){
  float c=std::cos(angle[r]),s=std::sin(angle[r]);
  auto rotate=[&](V3 v){return V3(c*v.x-s*v.z,v.y,s*v.x+c*v.z);};
  V* dst=bay[r].verts.data();
  for(int k=0;k<4;k++){
   V3 centre=hubs[k]+shift(r);
   for(auto v:blade[k]){v.p=centre+rotate(v.p);v.n=rotate(v.n);*dst++=v;}
  }
 }
 void create(GPU7& gpu){
  if(!triangles())throw std::runtime_error("Missing classroom fan blades");
  for(int r=0;r<rooms;r++){
   auto& b=bay[r];
   if(!b.surface.cb)throw std::runtime_error("Missing classroom fan instance");
   b.verts.resize(3*triangles());pose(r);
   b.vb=gpu.newBuffer(u32(b.verts.size()*sizeof(V)),D3D11_BIND_VERTEX_BUFFER,b.verts.data(),true);
  }
  std::cout<<"Ceiling fans: "<<rooms<<" groups x 4, "<<triangles()<<" moving triangles per group\n";
 }
 // Integrate angular travel analytically. Motor response is exponential;
 // with power off, bearing drag brings the rotor to an exact, finite stop
 // at its current orientation, never snapping to its authored rest pose.
 bool advance(int r,float setting,double dt){
  double old=speed[r],target=limit7(setting),turns;
  if(dt<=0||(!target&&!old))return false;
  if(target>0){
   double tau=target>old?.31:.38;
   double delta=(target-old)*(-std::expm1(-dt/tau));
   speed[r]=float(old+delta);turns=target*dt-tau*delta;
  }else{
   double stop=old/.62,t=std::min(dt,stop);
   speed[r]=dt>=stop?0.f:float(old-.62*t);
   turns=(old-.31*t)*t;
  }
  angle[r]=float(std::fmod(angle[r]+turns*fullRate,2.*PI7));
  return true;
 }
 bool sync(GPU7& gpu,const RoomActions& f,const Camera7& v){
  // Use the simulation clock, not render count or wall time. Re-rendering
  // a paused menu, capture or a multisample photo must preserve the pose.
  double dt=f.fanTime-clock;clock=f.fanTime;if(dt<=0)return false;
  bool visible=false;
  for(int r=0;r<rooms;r++){
   if(!advance(r,f.state[r*Count+Fan].phase,dt))continue;
   auto& b=bay[r];pose(r);gpu.update(b.vb,b.verts.data(),b.verts.size()*sizeof(V));
   V3 d=b.surface.b.center()-v.eye.xyz();
   if(d.y>-.49f&&d.y<3.3f&&dot(d,d)<11*11&&v.sees(b.surface.b))visible=true;
  }
  return visible;
 }
 void draw(GPU7& gpu,const Camera7& v){
  auto* ctx=gpu.ctx.Get();UINT stride=sizeof(V),offset=0;
  for(auto& b:bay){
   auto& o=b.surface;V3 d=o.b.center()-v.eye.xyz();
   if(dot(d,d)>35*35||!v.sees(o.b))continue;
   ctx->IASetVertexBuffers(0,1,b.vb.GetAddressOf(),&stride,&offset);
   ID3D11ShaderResourceView* maps[]={o.base.Get(),o.norm.Get()};ctx->PSSetShaderResources(0,2,maps);
   ctx->VSSetConstantBuffers(1,1,o.cb.GetAddressOf());ctx->PSSetConstantBuffers(1,1,o.cb.GetAddressOf());
   ctx->Draw(u32(b.verts.size()),0);
  }
 }
 void addRays(vector<V>& out,V3 eye,u32 capacity)const{
  for(auto& b:bay){
   V3 d=b.surface.b.center()-eye;
   if(dot(d,d)>11*11||out.size()+b.verts.size()>capacity)continue;
   V3 rgb=b.surface.m.color;
   for(auto v:b.verts){v.uv={rgb.x,rgb.y};v.atlas={rgb.z,-1};out.push_back(v);}
  }
 }
};
} // namespace fixtures12
