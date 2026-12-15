#pragma once
#include <map>
#include "lamps.hpp"
// Per-zone luminaires for the larger venues. Gather only downward emissive
// triangles; a glowing text sign is NOT a ceiling light. A two-metre cell
// stores its most important eight emitters, shared by the raster and ray code.
// This is not a pre-rendered lighting texture: positions, surface normals,
// visibility and the reflection lobe are evaluated at the actual world point.
struct InteriorGrid11 {
 static constexpr int X=80,Z=80,Y=16,slots=8;
 // A second range of this same structured buffer describes open-air
 // fixtures, in 4 m XZ cells. The zone table and its ABI do not change.
 static constexpr int airN=112,airSlots=6,firstAir=X*Y*Z*slots;
 vector<V4> outdoor;
 SiteLights11 site;
 unsigned roadLights=0,standLights=0;
 struct Sum { V3 areaMoment;float area=0,power=0; };
 std::map<std::array<int,4>,Sum> measured;
 vector<V4> grid;
 SR7 srv;
 static int room(const Material7& m){
  if(!m.has(INTERIOR8))return 0;
  if(m.pref("CL8H"))return 1;
  if(m.pref("DN8A"))return 2;
  if(m.pref("DN8B"))return 3;
  if(m.pref("GY8C")||m.pref("GY8R")||m.pref("GY8V"))return 4;
  if(m.pref("PL8"))return 5;
  if(m.pref("LIB8"))return 6;
  if(m.pref("LO8"))return 7;
  if(m.pref("SC8-"))return 8;
  if(m.pref("WR8-"))return 9;
  if(m.pref("BH8"))return 10;
  return 0;
 }
 void collect(const Material7& m,const GPUVertex7* v,const FaceIdx7* tri){
  site.collect(m,v,tri);
  bool street=m.has(CITY7)&&m.is("streetLED");
  bool stand=m.pref("05  ")&&m.is("lamp");
  if((street||stand)&&m.has(LIT)&&m.emission>1.35f){
   // One 24-vertex housing lens. Integrate the downward projected area,
   // not its bounding box (the stadium uses a rotated coordinate system).
   if(m.nv%24||m.nt!=m.nv/2)throw std::runtime_error("Outdoor lens layout");
   for(u32 i=0;i<m.nt;i+=12){
    float area=0;V3 moment{};
    for(u32 k=i;k<i+12;k++){
     auto f=tri[k];if(v[f.a].n.y>-.86f)continue;
     V3 a=v[f.a].p,b=v[f.b].p,c=v[f.c].p;
     float s=.5f*std::abs(cross(b-a,c-a).y);
     area+=s;moment+=(a+b+c)*(s/3.f);
    }
    if(area<.001f||area>1.4f)throw std::runtime_error("Missing outdoor diffuser");
    V3 p=moment/area;p.y-=.021f;
    // Signed flux distinguishes the cooler, compact canopy downlights.
    float power=area*m.emission*(street?23.0f:-72.0f);
    outdoor.emplace_back(p,power);
    if(street)roadLights++;else standLights++;
   }
   return;
  }
  int id=room(m);
  if(id<=1||!m.has(LIT)||m.emission<1.35f||!(m.is("light")||m.is("lamp")||m.is("b8Glow")))return;
  for(u32 i=0;i<m.nt;i++){
   auto f=tri[i];if(v[f.a].n.y>-.86f)continue;
   V3 a=v[f.a].p,b=v[f.b].p,c=v[f.c].p,p=(a+b+c)/3.f;
   float area=std::abs(cross(b-a,c-a).y)*.5f;
   if(area<.000001f||area>3.f)continue;
   if(((id==2||id==3)&&p.y<2.3f)||(id==4&&p.y<11))continue;
   std::array<int,4> key={id,int(std::floor(p.x*.76f)),int(std::floor(p.z*.76f)),int(std::round(p.y*3.f))};
   Sum& q=measured[key];q.area+=area;q.areaMoment+=p*area;q.power+=m.emission*area;
  }
 }
 void upload(ID3D11Device* device){
  grid.resize(firstAir+airN*airN*airSlots);vector<float> rank(grid.size(),0);
  size_t sources=0;std::array<unsigned,11> count{};
  for(auto& entry:measured){
   int id=entry.first[0];auto& q=entry.second;
   if(q.area<.0015f)continue;
   V3 p=q.areaMoment/q.area;p.y-=.023f;
   // Apparent radiance increases for compact high-bay spots. Preserve the
   // measured projected area while bounding tiny pin lights and long strips.
   float flux=std::clamp(q.power*((id==4||id==10)?2.85f:id==5?2.26f:1.22f)+std::sqrt(q.area)*.37f,.038f,3.9f);
   float reach=(id==4||id==10)?9.4f:id==7?6.f:id==5?5.8f:4.22f;
   int cx=int((p.x+80)*.5f),cy=int((p.y+6)*.5f),cz=int((p.z+80)*.5f);
   ++sources;count[id]++;
   for(int y=std::max(0,cy-6);y<=std::min(Y-1,cy);y++)
   for(int z=std::max(0,cz-6);z<=std::min(Z-1,cz+6);z++)
   for(int x=std::max(0,cx-6);x<=std::min(X-1,cx+6);x++){
    V3 d=p-V3(2*x-79.f,2*y-5.f,2*z-79.f);
    if(d.y>reach+1||dot(d,d)>166)continue;
    float score=std::sqrt(flux)/(1.f+dot(d,d));
    if(d.y<.2f)score*=.52f;
    V4 candidate{p,16.f*id+flux};
    int k=((y*Z+z)*X+x)*slots;
    for(int j=k;j<k+slots;j++)if(score>rank[j]){
     std::swap(score,rank[j]);std::swap(candidate,grid[j]);
    }
   }
  }
  measured.clear();
  for(auto& lamp:outdoor){
   V3 p=lamp.xyz();
   int cx=int((p.x+224.f)*.25f),cz=int((p.z+224.f)*.25f);
   for(int z=std::max(0,cz-6);z<=std::min(airN-1,cz+6);z++)
   for(int x=std::max(0,cx-6);x<=std::min(airN-1,cx+6);x++){
    float dx=p.x-(x*4.f-222.f),dz=p.z-(z*4.f-222.f);
    float d2=dx*dx+dz*dz;if(d2>24.f*24.f)continue;
    float score=std::abs(lamp.w)/(p.y*p.y+d2+1.f);
    V4 choice=lamp;
    int k=firstAir+(z*airN+x)*airSlots;
    for(int j=k;j<k+airSlots;j++)if(score>rank[j]){
     std::swap(score,rank[j]);std::swap(choice,grid[j]);
    }
   }
  }
  std::cout<<"Outdoor lights: "<<roadLights<<" road + "<<standLights
           <<" stand, actual lens centroids, "<<airSlots<<" per 4 m cell\n";
  outdoor.clear();
  site.append(grid);
  D3D11_BUFFER_DESC d{};d.ByteWidth=UINT(grid.size()*sizeof(V4));d.Usage=D3D11_USAGE_IMMUTABLE;
  d.BindFlags=D3D11_BIND_SHADER_RESOURCE;d.MiscFlags=D3D11_RESOURCE_MISC_BUFFER_STRUCTURED;d.StructureByteStride=sizeof(V4);
  D3D11_SUBRESOURCE_DATA init{grid.data(),0,0};Buf7 buffer;
  check7(device->CreateBuffer(&d,&init,buffer.GetAddressOf()),"Interior light index");
  D3D11_SHADER_RESOURCE_VIEW_DESC view{};view.ViewDimension=D3D11_SRV_DIMENSION_BUFFER;view.Buffer.NumElements=UINT(grid.size());
  check7(device->CreateShaderResourceView(buffer.Get(),&view,srv.GetAddressOf()),"Interior light SRV");
  std::cout<<"Interior lights: "<<sources<<" measured groups; zone counts";
  for(int i=2;i<=10;i++)std::cout<<" "<<i<<":"<<count[i];
  std::cout<<"\n";
 }
};
