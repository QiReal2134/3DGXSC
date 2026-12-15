#pragma once
// Small, root-anchored blades above the scanned grass. Seed only upward
// triangles of the actual lawn batches. The collision BVH and the separate
// edge BVH reject covered roots, kerbs, stepping stones and pitch markings.
// Margin is encoded in the top 7 bits of each seed: the wind-bent tip and
// BOTH lower corners must fit, not just the centre of the tuft.
#include "contact.hpp"
#include <map>
struct Meadow11 {
 struct Seed {V3 p;u32 pigment;};
 struct Cell {Bounds7 bounds;u32 first,count;Buf7 offset;};
 vector<Cell> cells;
 std::map<std::array<int,3>,vector<Seed>> staging;
 RayTree7 edges;
 SR7 srv;
 u32 rng=17427683,lastClusters=0;
 ComPtr<ID3D11Query> coverage;bool queried=false;
 static constexpr UINT verticesPerPatch=27;
 float uniform(){
  rng^=rng<<13;rng^=rng>>17;rng^=rng<<5;
  return float(rng&0xffffff)/16777216.f;
 }
 void collect(const Material7&m,const GPUVertex7*v,const FaceIdx7*ids){
  if(m.has(PAINT|PAVING)||m.is("archPaving")||m.is("archStone")){
   for(u32 i=0;i<m.nt;i++){
    auto f=ids[i];V3 a=v[f.a].p,b=v[f.b].p,c=v[f.c].p;
    if(m.has(PAINT)&&(a.y<5.52f||a.y>5.55f))continue;
    // Only nondegenerate footprints; a slab's vertical faces project to
    // the same contour as its top. Never use this BVH for actor physics.
    if(std::abs(cross(b-a,c-a).y)>1.e-8f)edges.push(a,b,c);
   }
   if(!m.has(LAWN))return;
  }
  if(!m.has(LAWN)||m.has(CITY7|INTERIOR8))return;
  bool turf=m.is("pitch1")||m.is("pitch2");
  if(!turf&&!(m.is("grass")||m.is("grass2")||m.is("grass3")))return;
  u32 tint=RayMesh9::packLinearColor(m.color)|(turf?1u<<24:0);
  for(u32 i=0;i<m.nt;i++){
   auto f=ids[i];const auto& va=v[f.a];if(va.n.y<.85f)continue;
   V3 a=va.p,e=v[f.b].p-a,g=v[f.c].p-a;
   float area=.5f*len(cross(e,g));
   if(!(area>0&&area<4500))continue;
   auto add=[&](V3 p){
    std::array<int,3> id={int(std::floor(p.x*.25f)),int(std::floor(p.y*.25f)),int(std::floor(p.z*.25f))};
    staging[id].push_back({p,tint});
   };
   if(turf){
    // Anchor the mown pile to a single jittered grid. Adjacent triangles
    // agree on the same candidate positions, even across material seams.
    constexpr float step=.078f;
    V3 lo=min7(a,min7(a+e,a+g)),hi=max7(a,max7(a+e,a+g));
    const float det=e.x*g.z-e.z*g.x;
    if(std::abs(det)<1.e-7f)continue;
    auto random=[](u32 h){
     h^=h>>16;h*=0x7feb352du;h^=h>>15;h*=0x846ca68bu;h^=h>>16;
     return float(h>>8)*(1.f/16777216.f);
    };
    for(int iz=int(std::floor(lo.z/step));iz<=int(std::floor(hi.z/step));++iz)
     for(int ix=int(std::floor(lo.x/step));ix<=int(std::floor(hi.x/step));++ix){
      u32 seed=u32(ix)*0x85ebca6bu+u32(iz)*0xc2b2ae35u;
      float x=(ix+.205f+.59f*random(seed))*step-a.x;
      float z=(iz+.205f+.59f*random(seed^0x9e3779b9u))*step-a.z;
      float u=(x*g.z-z*g.x)/det,w=(e.x*z-e.z*x)/det;
      if(u>=0&&w>=0&&u+w<1)add(a+e*u+g*w);
     }
    continue;
   }
   int n=int(area*137.f+uniform());
   for(int j=0;j<n;j++){
    float x=uniform(),y=uniform();if(x+y>1){x=1-x;y=1-y;}
    add(a+e*x+g*y);
   }
  }
 }
 // Horizontal envelope, including maximum wind in meadow.hlsli:
 // garden .0624 + .066*(.773+.12); pitch .0585 + .019*(.773+.025).
 u32 margin(V3 p,bool turf) const {
  const float radius=turf?.076f:.124f,search=radius+.001f;
  float d2=search*search;
  V3 lo=p-V3(search,.0004f,search),hi=p+V3(search,.111f,search);
  contact9::nearbyTree(edges,lo,hi,[&](Triangle7 t){
   if(d2<.000001f)return;
   float y=t.o.y;
   if(y+std::max({0.f,t.e.y,t.f.y})<lo.y||y+std::min({0.f,t.e.y,t.f.y})>hi.y)return;
   t.o.y=p.y;t.e.y=t.f.y=0;
   V3 delta=contact9::closest(p,t)-p;
   d2=std::min(d2,dot(delta,delta));
  });
  if(d2>=search*search)return 127;
  return u32(127.f*limit7((std::sqrt(d2)-.001f)/radius));
 }
 void upload(GPU7& gpu){
  edges.build();vector<Seed> roots;size_t skipped=0,limited[2]={},removed[2]={};
  for(const auto& entry:staging){
   Cell c{};c.first=u32(roots.size());
   for(auto& s:entry.second){
    V3 above=s.p+V3(0,.109f,0);
    float h=ray7(0,above,{0,-1,0},.116f,.0001f);
    if(std::abs(h-.109f)>.001f){skipped++;continue;}
    bool turf=(s.pigment&(1u<<24))!=0;
    u32 scale=margin(s.p,turf);
    if(scale<6){removed[turf]++;continue;}
    if(scale<127)limited[turf]++;
    Seed seed=s;seed.pigment|=scale<<25;
    c.bounds.add(s.p);roots.push_back(seed);
   }
   c.count=u32(roots.size())-c.first;
   if(c.count){
    u32 first[4]={c.first,0,0,0};c.offset=gpu.newBuffer(16,D3D11_BIND_CONSTANT_BUFFER,first);
    c.bounds.mn-=V3(.125f,.003f,.125f);c.bounds.mx+=V3(.125f,.067f,.125f);cells.push_back(c);
   }
  }
  staging.clear();edges={};
  if(roots.empty())return;
  D3D11_BUFFER_DESC desc{};desc.ByteWidth=UINT(roots.size()*sizeof(Seed));desc.Usage=D3D11_USAGE_IMMUTABLE;
  desc.BindFlags=D3D11_BIND_SHADER_RESOURCE;desc.MiscFlags=D3D11_RESOURCE_MISC_BUFFER_STRUCTURED;desc.StructureByteStride=sizeof(Seed);
  D3D11_SUBRESOURCE_DATA init{roots.data(),0,0};Buf7 buffer;
  check7(gpu.dev->CreateBuffer(&desc,&init,buffer.GetAddressOf()),"Ground cover seeds");
  D3D11_SHADER_RESOURCE_VIEW_DESC view{};view.ViewDimension=D3D11_SRV_DIMENSION_BUFFER;view.Buffer.NumElements=UINT(roots.size());
  check7(gpu.dev->CreateShaderResourceView(buffer.Get(),&view,srv.GetAddressOf()),"Ground cover view");
  std::cout<<"Grass: "<<roots.size()<<" clusters in "<<cells.size()<<" cells; "<<skipped<<" buried, "
           <<removed[0]<<"/"<<removed[1]<<" edge roots rejected, "
           <<limited[0]<<"/"<<limited[1]<<" wind envelopes limited (garden/pitch)\n";
 }
 void measure(GPU7& gpu){
  D3D11_QUERY_DESC d{D3D11_QUERY_OCCLUSION,0};
  check7(gpu.dev->CreateQuery(&d,coverage.ReleaseAndGetAddressOf()),"Grass coverage test");
 }
 UINT64 pixels(GPU7& gpu){
  if(!queried)return 0;
  UINT64 n=0;HRESULT result;double start=seconds7();
  do{result=gpu.ctx->GetData(coverage.Get(),&n,sizeof(n),0);
   if(seconds7()-start>5.)throw std::runtime_error("Grass coverage timeout");
  }while(result==S_FALSE);
  check7(result,"Grass sample count");return n;
 }
 void draw(GPU7& gpu,const Camera7& v){
  lastClusters=0;queried=false;
  if(!srv||v.climate.y>.89f)return;
  bool bound=false;
  for(const auto& cell:cells){
   V3 q=max7(abs7(cell.bounds.center()-v.eye.xyz())-cell.bounds.halfs(),V3{});
   if(dot(q,q)>13.f*13.f||!v.sees(cell.bounds))continue;
   if(cell.bounds.mn.y>5.39f&&cell.bounds.mx.y<5.66f&&dot(q,q)>7.7f*7.7f)continue;
   if(!bound){
    if(coverage){gpu.ctx->Begin(coverage.Get());queried=true;}
    gpu.ctx->IASetInputLayout(nullptr);
    gpu.ctx->VSSetShaderResources(28,1,srv.GetAddressOf());
    gpu.ctx->VSSetShader(gpu.bladesVS.Get(),nullptr,0);
    gpu.ctx->PSSetShader(gpu.bladesPS.Get(),nullptr,0);bound=true;
   }
   gpu.ctx->VSSetConstantBuffers(4,1,cell.offset.GetAddressOf());
   // Only near the eye: identical seed and clearance, independent fine
   // blades. Their size reaches zero before the extra instances are culled.
   bool pitch=cell.bounds.mn.y>5.39f&&cell.bounds.mx.y<5.66f;
   UINT layers=dot(q,q)<3.4f*3.4f?(pitch?7u:4u):1u;
   gpu.ctx->DrawInstanced(cell.count*verticesPerPatch,layers,0,0);lastClusters+=cell.count;
  }
  if(bound){
   if(queried)gpu.ctx->End(coverage.Get());
   ID3D11ShaderResourceView* empty=nullptr;gpu.ctx->VSSetShaderResources(28,1,&empty);
   gpu.ctx->IASetInputLayout(gpu.layout.Get());gpu.ctx->VSSetShader(gpu.worldVS.Get(),nullptr,0);
   gpu.ctx->PSSetShader(gpu.worldPS.Get(),nullptr,0);
  }
 }
};
