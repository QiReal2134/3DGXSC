#pragma once
// Compact, indexed attributes for hit reconstruction. IDs are per *batch*;
// UV charts and baked visibility are per triangle, including the 7 clones.
struct RayMesh9 {
 struct Attr {u32 normal,material,uv[3];}; // Dynamic avatar has no static light chart.
 struct Tri {u32 normal,surface;u32 uv[3],light[3],smooth[3],tangent;};
 struct Material {V4 color,scan;u32 flags,slice;float emission,metal;V4 bay;};
 static_assert(sizeof(Tri)==48&&sizeof(Material)==64&&sizeof(Attr)==20);
 struct Group {vector<V3> pos;vector<Tri> triangles;};
 Group solid,panes,cutouts;
 // A teaching-space copy differs only in world translation and the
 // offset used to evaluate its window/ceiling emitters. Share the heavy
 // BVH and triangle charts, not the material identity in ray history.
 Group roomSolid,roomPanes,roomCutouts;
 size_t localCount()const{return roomSolid.triangles.size()+roomPanes.triangles.size()+roomCutouts.triangles.size();}
 size_t outdoorCount()const{return solid.triangles.size()+panes.triangles.size()+cutouts.triangles.size();}
 vector<Material> materials;
 static u32 packNormal(V3 n){
  auto p=[](float v){return u32(limit7(v*.5f+.5f)*1023.f+.5f);};
  return p(n.x)|(p(n.y)<<10)|(p(n.z)<<20);
 }
 static u32 packLinearColor(V3 c){
  auto v=[](float x){return u32(255.f*std::sqrt(limit7(x))+.5f);};
  return v(c.x)|(v(c.y)<<8)|(v(c.z)<<16);
 }
 static u32 half(float v){
  // Round to half after subtracting a common integral tile origin. Keep the
  // raster chart's winding, including negative UVs and mirrored classroom trim.
  u32 bits;std::memcpy(&bits,&v,4);
  u32 sign=(bits>>16)&0x8000u,mag=bits&0x7fffffffu;
  if(mag<0x38800000u)return sign; // 0.016 texel at the ray map resolution.
  return sign|std::min(0x7bffu,(mag-0x38000000u+0x1000u)>>13);
 }
 static u32 packLight(V2 uv){
  auto p=[](float v){return u32(limit7(v)*65535.f+.5f);};
  return p(uv.x)|(p(uv.y)<<16);
 }
 void append(const Material7&m,const GPUVertex7*v,const FaceIdx7*f,V4 scan,u32 layer,V4 bay){
  bool glass=m.has(GLASS)&&!m.has(CITY7)&&!m.is("solarCell");
  bool masked=m.has(LEAF|NET);
  if(!m.nt||m.has(WATER|PAINT)||(!glass&&!masked&&m.has(BLEND))||m.is("sc8Letter"))return;
  bool classroom=m.pref("CL8H");
  if(classroom&&(bay.x!=0||bay.y!=0||bay.z!=0))return;
  auto& dst=classroom?(glass?roomPanes:masked?roomCutouts:roomSolid):
                       (glass?panes:masked?cutouts:solid);
  // A 1 mm collar or a turned bottle cap can easily have <10 mm² faces.
  // They are visible in close-ups and must still reject light, unlike true
  // degenerate triangles. Use the coarser limit only on distant structure.
  const float threshold=classroom?1.5e-12f:m.is("botany11")?2.e-11f:1.7e-8f;
  u32 id=u32(materials.size());
  materials.push_back({{m.color,m.rough},scan,m.flags,layer,m.emission,m.metal,bay});
  if(classroom){
   for(auto shift:copy8){
    Material clone=materials[id];clone.bay={shift,bay.w};materials.push_back(clone);
   }
   id|=0x80000000u; // only in the triangle header; not a history flag
  }
  if(materials.size()>65536)throw std::runtime_error("DXR surface identity overflow");
  for(u32 j=0;j<m.nt;j++){
   auto t=f[j];const GPUVertex7* q[]={v+t.a,v+t.b,v+t.c};
   V3 n=cross(q[1]->p-q[0]->p,q[2]->p-q[0]->p);
   float l=dot(n,n);if(l<threshold)continue;
   n=n/std::sqrt(l);
   Tri tri{packNormal(n),id};
   // A packed tangent and three smooth vertex normals allow the ray stage
   // to reconstruct the same shading frame as the visible mesh. Keep the
   // geometric normal separate for offsets and hemisphere tests.
   float du=q[1]->uv.x-q[0]->uv.x,dv=q[1]->uv.y-q[0]->uv.y;
   float eu=q[2]->uv.x-q[0]->uv.x,ev=q[2]->uv.y-q[0]->uv.y;
   float det=du*ev-eu*dv;
   if(std::abs(det)>1.e-11f){
    V3 tangent=unit((q[1]->p-q[0]->p)*ev-(q[2]->p-q[0]->p)*dv);
    tri.tangent=packNormal(det<0?-tangent:tangent)|0x40000000u|(det<0?0x80000000u:0);
   }
   // Apartment charts are already local. Keep the whole tile number so
   // that the pane, curtains and room light agree in the reflection.
   const bool elevation=(m.flags&8388608u)!=0;
   const float x=elevation?0.f:std::floor(q[0]->uv.x),y=elevation?0.f:std::floor(q[0]->uv.y);
   for(int k=0;k<3;k++){
    auto uv=q[k]->uv;
    tri.uv[k]=half(uv.x-x)|(half(uv.y-y)<<16);
    tri.light[k]=packLight(q[k]->atlas);
    V3 ns=q[k]->n;
    if(dot(ns,ns)<.1f)ns=n;
    tri.smooth[k]=packNormal(dot(ns,n)<0?-ns:ns);
    dst.pos.push_back(q[k]->p);
   }
   dst.triangles.push_back(tri);
  }
 }
};
