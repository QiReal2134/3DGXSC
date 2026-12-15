#pragma once
#include <functional>
#include "gpu.hpp"
#include "materials.hpp"
#include "hybrid.hpp"
#include "guide.hpp"
struct Camera7 {
 V4 eye,right,up,fwd,sun,sunR,sunU,extent,person,ball,modes,probe,plane,solar,ambient,haze,climate,activeRect,rayGrid,sunBasis,sunVertical,sunAxis,skyData,film,oldEye,oldRight,oldUp,oldForward,environmentGain;
 bool sees(const Bounds7& b)const{
  V3 offset=b.center()-eye.xyz(),half=b.halfs(),d=fwd.xyz();
  auto test=[&](V3 n){return dot(offset,n)+dot(half,abs7(n))>=-.02f;};
  return test(d)&&test(d+right.xyz()*right.w)&&test(d-right.xyz()*right.w)&&test(d+up.xyz()*up.w)&&test(d-up.xyz()*up.w);
 }
};
#include "campus_clock.hpp"
#include "meadow.hpp"
struct Surface7{V4 baseRough,params,details,scan,bay;};
struct Piece7{Material7 m{};Bounds7 b;u32 start=0,offset=0;Buf7 cb;SR7 base,norm;V4 scan{},bay{};u32 layer=0;};
#include "fixture_mesh.hpp"
struct Set7{Buf7 vb,ib;SR7 light;vector<Piece7> pieces;};
inline vector<GPUVertex7> actorVerts;
#include "avatar_materials.inc"
static_assert(std::size(actorParams)==gpt10::pieceCount+1);
inline void avatarEmit7(V3 p,V3 n,unsigned rgb){
 static auto lut=[](){std::array<float,256> l;for(int k=0;k<256;k++){float u=k/255.f;l[k]=u<=.04045f?u/12.92f:std::pow((u+.055f)/1.055f,2.4f);}return l;}();
 actorVerts.push_back({p,n,{lut[(rgb>>16)&255],lut[(rgb>>8)&255]},{lut[rgb&255],-1}});
}
inline void avatarEmitGPT10(V3 p,V3 n,unsigned rgb,V2 tex,unsigned part){
 actorVerts.push_back({p,n,tex,{float(rgb),float(part)}});
}
// All three meshes now submit explicit material IDs and rest-space charts.
// RGB is paint, never a part ID. A lifted leg keeps its trouser material.
inline void drawPerson11(const walk7::Body& body){
 makePerson10(body,nullptr,avatarEmitGPT10);
}
struct Renderer7:GPU7{
 fixtures12::Mesh fittings;
 Buf7 viewCB,actors,actorCB,materialCB,panelCB;
 SR7 weave[6],ballBase,ballNormal;
 Set7 outside;
 std::function<void(int)> loading;
 Meadow11 meadow;
 SchoolClocks9 clocks;
 V3 sunDir=unit({.56f,.85f,.42f}),probeAt{-21,10.4f,2};
 SurfaceBank11 bank;
 bool shadowOK=false,probeOK=false;
 vector<u32> panel;
 std::array<int,33> lastUI{{-888}};
 std::unique_ptr<RayBridge9> rays;
 Buf7 shadowIB;
 u32 shadowIndices=0,skylineIndices=0;
 int shadowMinute=-1;
 SR7 traced;
 bool usedRays=false;
 u32 rayWidth=0,rayHeight=0;
 uint64_t rendered=0;
 bool disableRT=false;int inspectRays=0;
 static float dist2(const Bounds7& b,V3 p){
  V3 q=max7(abs7(p-b.center())-b.halfs(),V3());return dot(q,q);
 }
 Guide8 guide;
 vector<Bounds7> wallMirrors;
 // Dynamic geometry: [visible player and ball] [reflection-only body]
 // [clock and guide]. Only the first two ranges may be seen in reflections.
 u32 actorCount=0,reflectionEnd=0,guideEnd=0;
 static constexpr u32 actorCapacity=RayBridge9::maxActorVerts;
 void load(Set7&s,const string& file){
  auto data=files.read(file+".mesh");size_t cursor=0;
  auto take=[&](size_t n){if(n>data.size()-cursor)throw std::runtime_error("Truncated mesh");auto p=data.data()+cursor;cursor+=n;return p;};
  u32 n;auto mark=take(4);std::memcpy(&n,take(4),4);if(std::memcmp(mark,"GXM7",4)||n>17000)throw std::runtime_error("Unknown mesh version");
  vector<GPUVertex7> verts;vector<FaceIdx7> idx;verts.reserve(data.size()/40);idx.reserve(data.size()/85);
  s.pieces.reserve(size_t(n)*8);
  u32 templates=0;size_t triangles=0;
  for(u32 j=0;j<n;++j){
   auto& piece=s.pieces.emplace_back();auto& m=piece.m;
   std::memcpy(&m,take(sizeof(m)),sizeof(m));
   if(m.room!=0||m.nv>8500000||m.nt>5500000)throw std::runtime_error("Invalid mesh bounds");
   m.material[39]=m.albedo[35]=m.normal[35]=m.name[95]=0;
   piece.offset=(u32)verts.size();piece.start=(u32)idx.size()*3;
   auto vdata=take(size_t(m.nv)*sizeof(GPUVertex7));auto idata=take(size_t(m.nt)*sizeof(FaceIdx7));
   verts.resize(verts.size()+m.nv);idx.resize(idx.size()+m.nt);
   GPUVertex7* v=verts.data()+piece.offset;FaceIdx7* ids=idx.data()+piece.start/3;
   std::memcpy(v,vdata,m.nv*sizeof(GPUVertex7));std::memcpy(ids,idata,m.nt*sizeof(FaceIdx7));
   for(u32 k=0;k<m.nv;k++)piece.b.add(v[k].p);
   for(u32 k=0;k<m.nt;k++){auto t=ids[k];if(t.a>=m.nv||t.b>=m.nv||t.c>=m.nv)throw std::runtime_error("Triangle index out of range");
   }
   meadow.collect(m,v,ids);bank.venues.collect(m,v,ids);
   if(m.has(2097152u))wallMirrors.push_back(piece.b);
   int kind=0;bank.apply(*this,m,v,piece.base,piece.norm,piece.scan,kind,piece.layer);
   // Make campus teaching-building glass semi-translucent with crisp reflections.
   if(m.has(GLASS)&&!m.has(CITY7)&&!m.is("solarCell")&&!m.has(BLEND)){
    m.alpha=.36f;m.rough=std::min(m.rough,.11f);m.flags|=BLEND;
   }
   piece.bay.w=float(InteriorGrid11::room(m));
   Surface7 surf{{m.color,m.rough},{m.metal,m.alpha,m.cutoff,m.emission},{m.nscale,m.spec,float(kind),float(m.flags)},piece.scan,piece.bay};
   piece.cb=newBuffer(sizeof(surf),D3D11_BIND_CONSTANT_BUFFER,&surf);
   auto parts=fittings.extract(piece,verts,idx);
   // Splitting a window can grow both arrays. Reacquire before collision.
   v=verts.data()+piece.offset;ids=idx.data()+piece.start/3;
   if(m.has(SOLID))for(u32 k=0;k<m.nt;k++){
    auto t=ids[k];physics7[m.room].push(v[t.a].p,v[t.b].p,v[t.c].p);
   }
   // Preserve the 24-vertex inspection charts in the GXP. Only partition
   // their index ranges at load: short returns and roof/basement caps are
   // plaster, never one stretched window texel. Both paths see the split.
   if((m.flags&8388608u)!=0){
    auto begins=std::stable_partition(ids,ids+m.nt,[&](const FaceIdx7& f){
     bool a=v[f.a].atlas.x< -1.5f;
     if(a!=(v[f.b].atlas.x< -1.5f)||a!=(v[f.c].atlas.x< -1.5f))
      throw std::runtime_error("Mixed return and elevation chart");
     return !a;
    });
    u32 faces=UINT(begins-ids);
    if(faces<m.nt){
     Piece7 wall=piece;
     auto& w=wall.m;w.nt=m.nt-faces;w.flags&=~8388608u;
     std::strcpy(w.material,"castReturn");std::strcpy(w.albedo,"plaster.jpg");w.normal[0]=0;
     w.rough=.774f;w.metal=0;w.color=w.color*.78f;w.nscale=.25f;
     wall.start+=3*faces;wall.layer=0;wall.scan={};int returnKind=0;
     bank.apply(*this,w,v,wall.base,wall.norm,wall.scan,returnKind,wall.layer);
     Surface7 spec{{w.color,w.rough},{w.metal,w.alpha,w.cutoff,w.emission},
                   {w.nscale,w.spec,float(returnKind),float(w.flags)},wall.scan,wall.bay};
     wall.cb=newBuffer(sizeof(spec),D3D11_BIND_CONSTANT_BUFFER,&spec);
     m.nt=faces;triangles+=w.nt;
     s.pieces.push_back(std::move(wall));
    }
   }
   triangles+=m.nt;
   if(m.pref("CL8H")){
    templates++;
    int bayIndex=0;fittings.instance(piece,bayIndex,parts);
    // Shift positions only: index data, light charts, UVs, material and maps
    // remain shared. Reacquire vertices after resize; pieces reserved above.
    for(V3 shift:copy8){
     Piece7 clone=piece;clone.offset=(u32)verts.size();
     clone.b.mn+=shift;clone.b.mx+=shift;
     clone.bay={shift,piece.bay.w};surf.bay=clone.bay;
     clone.cb=newBuffer(sizeof(surf),D3D11_BIND_CONSTANT_BUFFER,&surf);
     fittings.instance(clone,++bayIndex,parts);
     verts.resize(verts.size()+m.nv);
     auto src=verts.data()+piece.offset,dst=verts.data()+clone.offset;
     for(u32 k=0;k<m.nv;k++){dst[k]=src[k];dst[k].p+=shift;}
     if(m.has(SOLID))for(u32 k=0;k<m.nt;k++){
      auto t=ids[k];physics7[0].push(dst[t.a].p,dst[t.b].p,dst[t.c].p);
     }
     s.pieces.push_back(std::move(clone));triangles+=m.nt;
    }
   }
  }
  for(auto& piece:s.pieces)if(piece.m.is("clockLight")&&piece.m.pref("CL8H")){
   clocks.mounts.push_back(piece.b);piece.m.nt=0;
  }
  std::cout<<"Solar-time wall clocks: "<<clocks.mounts.size()<<"\n";
  if(!templates)throw std::runtime_error("Missing 203 classroom prototype");
  fittings.create(*this);
  if(cursor!=data.size())throw std::runtime_error("Unexpected bytes after meshes");
  s.vb=newBuffer(u32(verts.size()*sizeof(GPUVertex7)),D3D11_BIND_VERTEX_BUFFER,verts.data());
  s.ib=newBuffer(u32(idx.size()*sizeof(FaceIdx7)),D3D11_BIND_INDEX_BUFFER,idx.data());
  // The shadow and overhead shelter passes need positions only. A single
  // merged index stream replaces several thousand state changes per sun step.
  vector<u32> unified,wide;unified.reserve(idx.size()*3);
  for(const auto& o:s.pieces){
   if(o.m.has(NO_SHADOW|LEAF|NET|BLEND|WATER|PAINT)||(o.m.has(GLASS)&&!o.m.is("solarCell")))continue;
   auto tri=idx.data()+o.start/3;
   for(u32 k=0;k<o.m.nt;k++){
    auto f=tri[k];f.a+=o.offset;f.b+=o.offset;f.c+=o.offset;
    V3 a=verts[f.a].p,b=verts[f.b].p,c=verts[f.c].p,normal=cross(b-a,c-a);
    float twiceArea2=dot(normal,normal);
    if(twiceArea2<.0000025f)continue;
    unified.push_back(f.a);unified.push_back(f.b);unified.push_back(f.c);
    // At 31 cm per texel retain the full skyline but omit sub-texel
    // interior detail from the far pass. Both ranges reuse the same VB.
    if(o.m.has(CITY7)||twiceArea2>.36f){
     wide.push_back(f.a);wide.push_back(f.b);wide.push_back(f.c);
    }
   }
  }
  shadowIndices=u32(unified.size());
  skylineIndices=u32(wide.size());
  unified.insert(unified.end(),wide.begin(),wide.end());
  shadowIB=newBuffer(u32(unified.size())*4,D3D11_BIND_INDEX_BUFFER,unified.data());
  std::cout<<"Sun shadow triangles (near / wide): "<<shadowIndices/3<<" / "<<skylineIndices/3<<"\n";
  vector<u32>().swap(wide);vector<u32>().swap(unified);
  bank.venues.upload(dev.Get());bank.report();
  // Use the same scanned polymer on the ball, mirrors and DXR hits.
  // Slot 24 has a local panel chart instead of the old RGB-in-UV path.
  V4 ballScan{};u32 ballLayer=0;
  ballBase=ballNormal=white;
  auto ballPage=bank.pages.find("Plastic006");
  if(ballPage!=bank.pages.end()&&ballPage->second.base){
   const auto& p=ballPage->second;
   ballBase=p.base;ballNormal=p.norm;ballScan={p.inverseMean,.227f};ballLayer=p.rayLayer&255u;
   std::cout<<"Football: 32 rolling panel charts, recessed seams, scanned polymer\n";
  }
  Surface7 actorSurf{{1,1,1,.677f},{0,1,0,0},{0,.31f,0,524288.f},ballScan,{}};
  actorCB=newBuffer(sizeof(actorSurf),D3D11_BIND_CONSTANT_BUFFER,&actorSurf);
  if(!bank.room.ready())bank.room.rects={};
  panelCB=newBuffer(sizeof(bank.room.rects),D3D11_BIND_CONSTANT_BUFFER,bank.room.rects.data());
  ctx->PSSetConstantBuffers(3,1,panelCB.GetAddressOf());
  auto lightBytes=files.read(file+".light");
  if(loading)loading(2);
  budget.memory();
  if(eligible&&!disableRT&&(!budget.quota||budget.usage+1460<budget.quota)){
   try{
    RayMesh9 mesh;
    std::array<size_t,6> capacity{};
    for(auto& o:s.pieces){
     bool local=o.m.pref("CL8H");
     if(local&&(o.bay.x!=0||o.bay.y!=0||o.bay.z!=0))continue;
     capacity[(local?3:0)+(o.m.has(LEAF|NET)?2:o.m.has(GLASS)?1:0)]+=o.m.nt;
    }
    size_t group=0;
    for(auto* b:{&mesh.solid,&mesh.panes,&mesh.cutouts,&mesh.roomSolid,&mesh.roomPanes,&mesh.roomCutouts}){
     size_t n=capacity[group++];b->pos.reserve(n*3);b->triangles.reserve(n);
    }
    // Reserve surface zero for dynamic panel calibration. All static
    // triangle material IDs are assigned after this entry.
    mesh.materials.push_back({{},ballScan,0,ballLayer,0,0,{}});
    for(auto& o:s.pieces)mesh.append(o.m,verts.data()+o.offset,idx.data()+o.start/3,o.scan,o.layer,o.bay);
    auto device=std::make_unique<RayBridge9>();
    device->init(dev.Get(),ctx.Get(),mesh,bank,lightBytes);
    for(size_t j=0;j<std::size(actorParams);++j)
     device->wardrobe[j]=actorParams[j][4]==1?bank.jacketLayer:actorParams[j][4]==2?bank.pantsLayer:0;
    device->wardrobe[24]=ballLayer;
    rays=std::move(device);
   }catch(const std::exception& e){std::cout<<"DXR unavailable, raster fallback: "<<e.what()<<"\n";}
  }else std::cout<<"Raster fallback: "<<(disableRT?"requested":"available memory below DXR startup reserve")<<"\n";
  s.light=files.decode(dev.Get(),ctx.Get(),file+".light",false,false,std::move(lightBytes));
  bank.rays={};bank.details={};vector<V4>().swap(bank.sky.pixels);vector<V4>().swap(bank.venues.grid);
  std::stable_sort(s.pieces.begin(),s.pieces.end(),[](const Piece7&a,const Piece7&b){return a.m.room==b.m.room?a.m.flags<b.m.flags:a.m.room<b.m.room;});
  std::cout<<file<<" | "<<s.pieces.size()<<" batches, "<<verts.size()<<" vertices, "<<triangles<<" triangles | "<<templates<<" classroom materials x 8, shared physics\n";
 }
 void init(HWND hwnd,u32 w,u32 h,const fs::path& path){
  double t=seconds7();files.open(path);initDevice(hwnd,w,h);makeStates();makeFixed();resize(w,h);
  viewCB=newBuffer(sizeof(Camera7),D3D11_BIND_CONSTANT_BUFFER,nullptr,true);
  actors=newBuffer(actorCapacity*sizeof(GPUVertex7),D3D11_BIND_VERTEX_BUFFER,nullptr,true);
  materialCB=newBuffer(sizeof(actorParams),D3D11_BIND_CONSTANT_BUFFER,actorParams);
  ctx->PSSetConstantBuffers(2,1,materialCB.GetAddressOf());
  fs::path surfaces=path.parent_path()/"surfaces";
  if(!fs::exists(surfaces)&&fs::exists("surfaces"))surfaces="surfaces";
  if(!fs::exists(surfaces)&&fs::exists("../surfaces"))surfaces="../surfaces";
  bank.start(*this,surfaces,eligible&&!disableRT);
  fs::path fabricDir=path.parent_path()/"fabric";
  if(!fs::exists(fabricDir)&&fs::exists("fabric"))fabricDir="fabric";
  if(!fs::exists(fabricDir)&&fs::exists("../fabric"))fabricDir="../fabric";
  int map=0,loadedWeave=0;
  for(string part:{"Jacket","Trousers"})for(string type:{"color","normal","rough"}){
   string file=part+"."+type+".png";
   std::ifstream in(fabricDir/file,std::ios::binary|std::ios::ate);
   if(in&&in.tellg()>=24&&in.tellg()<=8388608){
    vector<u8> pixels(size_t(in.tellg()));in.seekg(0);read7(in,pixels.data(),pixels.size());
    auto bitmap=files.pixels(file,pixels);
    if(bank.wantRays&&type=="color"){
     auto layer=bank.rays.add(bitmap);
     if(part=="Jacket")bank.jacketLayer=layer;else bank.pantsLayer=layer;
    }
    weave[map++]=files.uploadPixels(dev.Get(),ctx.Get(),bitmap,type=="color");
    loadedWeave++;
   }else{
    weave[map++]=white;
   }
  }
  std::cout<<"PBR avatars: 3 styles (Uniform / Aoi / GPT v3), "<<loadedWeave<<"/6 fabric maps loaded\n";
  panel.resize(uiW*uiH);actorVerts.reserve(actorCapacity);
  if(loading)loading(1);
  load(outside,"campus");
  if(loading)loading(3);
  physics7[0].build();meadow.upload(*this);guide.load(files);
  budget.memory();std::cout<<"Local segment after load: "<<budget.usage<<" / "<<budget.quota<<" MiB; unified caster triangles "<<shadowIndices/3<<"\n";
  std::cout<<"Polished wall mirrors: "<<wallMirrors.size()<<"\n";
  std::cout<<"Loaded "<<bank.pages.size()<<" tile textures + unified light atlas + physics in "<<(seconds7()-t)<<" seconds\n";
  ID3D11SamplerState* sm[]={textile.Get(),clamp.Get(),compare.Get(),panorama.Get()};ctx->PSSetSamplers(0,4,sm);
  ctx->IASetPrimitiveTopology(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST);
  ctx->VSSetConstantBuffers(0,1,viewCB.GetAddressOf());ctx->PSSetConstantBuffers(0,1,viewCB.GetAddressOf());
 }
 void setup(Camera7 const&v){update(viewCB,&v,sizeof(v));}
 Camera7 view(Control7&c,float time){
  float yaw=c.yaw,tilt=c.tilt,cy=std::cos(yaw),sy=std::sin(yaw),ct=std::cos(tilt),st=std::sin(tilt);
  float widening=c.fly?limit7(len(c.drone.velocity)/23.f)*3.6f:c.p.runBlend*2.0f;
  float foc=1.f/std::tan(((c.p.first?61.f:62.5f)+widening)*PI7/360);
  auto light=c.sky.lighting();sunDir=light.dir;
  Camera7 v{};auto where=place8(c.eye-V3(0,1.59f,0));v.eye={c.eye,where.inside?1.f:0.f};v.right={cy,0,-sy,foc*H/W};
  v.fwd={-sy*ct,-st,-cy*ct,time};v.up={cross(v.right.xyz(),v.fwd.xyz()),foc};
  v.sun={sunDir,1.f/shadowDim};v.sunR={unit(cross(V3(0,1,0),sunDir)),1.f/127.f};
  v.sunU={cross(sunDir,v.sunR.xyz()),where.reflection};v.extent={float(iw),float(ih),1.f/iw,1.f/ih};
  v.activeRect={float(iw)/backW,float(ih)/backH,1.f/backW,1.f/backH};
  v.skyData=bank.sky.calibration;
  v.solar={light.direct,light.direct.x};v.ambient={light.ambient,light.overcast};v.haze={light.haze,0};
  v.climate={c.sky.rain,c.sky.snow,light.day,light.warm};
  // Keep raster projection and lookup exactly paired. DXR uses the smoothly
  // moving finite disk; the auxiliary map is redrawn only at solar intervals.
  int minute=std::clamp(int(c.sky.minutes/5.f+.5f)*5,0,1440);
  if(minute!=shadowMinute&&light.direct.x>.005f){shadowOK=false;shadowMinute=minute;}
  V3 anchor=c.sky.lighting(float(std::max(0,shadowMinute))).dir;
  v.sunAxis={anchor,1.f/490.f};v.sunBasis={unit(cross(V3(0,1,0),anchor)),1.f/127.f};
  v.sunVertical={cross(anchor,v.sunBasis.xyz()),2.f/shadowDim};
  v.person={c.p.feet,(!c.p.first&&c.p.lagDist>.92f)?1.f:0.f};v.ball={c.p.ball,c.p.room?0.f:1.f};
  v.probe={probeAt,0};v.modes={0,probeOK?1.f:0.f,aa>1?1.f:0.f,where.reflection> -99.f&&c.eye.y>where.reflection+.055f?1.f:0.f};
  v.plane={0,1,0,v.sunU.w};
  float closest=10.5f;
  for(const auto&wall:wallMirrors){
   V3 mid=wall.center(),delta=c.eye-mid;
   if(std::abs(delta.y)>1.94f||!v.sees(wall))continue;
   float d=len(delta);if(d>=closest||d<.08f)continue;
   V3 n=wall.halfs().x<wall.halfs().z?V3(1,0,0):V3(0,0,1);
   if(dot(delta,n)<0)n=-n;
   if(dot(delta,n)<.077f)continue;
   if(ray7(0,c.eye,-delta/d,d-.09f)<d-.09f)continue;
   closest=d;v.plane={n,dot(n,mid)};v.modes.w=2;v.eye.w=1;
  }
  return v;
 }
 void streams(Set7&s){
  UINT stride=sizeof(GPUVertex7),offset=0;ctx->IASetInputLayout(layout.Get());ctx->IASetVertexBuffers(0,1,s.vb.GetAddressOf(),&stride,&offset);ctx->IASetIndexBuffer(s.ib.Get(),DXGI_FORMAT_R32_UINT,0);
 }
 void drawPiece(Piece7& o){
  ID3D11ShaderResourceView* maps[]={o.base.Get(),o.norm.Get()};ctx->PSSetShaderResources(0,2,maps);
  ctx->VSSetConstantBuffers(1,1,o.cb.GetAddressOf());ctx->PSSetConstantBuffers(1,1,o.cb.GetAddressOf());
  ctx->DrawIndexed(o.m.nt*3,o.start,o.offset);
 }
 void shelter(const Camera7& v){
  unbind();setup(v);viewport(coverDim,coverDim);ctx->RSSetState(raster.Get());
  ctx->OMSetRenderTargets(0,nullptr,cover.depth.Get());ctx->ClearDepthStencilView(cover.depth.Get(),D3D11_CLEAR_DEPTH,1,0);
  ctx->OMSetDepthStencilState(zSun.Get(),0);ctx->OMSetBlendState(nullptr,nullptr,~0u);
  streams(outside);ctx->VSSetShader(coverVS.Get(),nullptr,0);ctx->PSSetShader(nullptr,nullptr,0);
  ctx->IASetIndexBuffer(shadowIB.Get(),DXGI_FORMAT_R32_UINT,0);ctx->DrawIndexed(shadowIndices,0,0);
  streams(outside);for(auto&o:outside.pieces)if(o.m.has(GLASS)&&!o.m.has(CITY7))ctx->DrawIndexed(o.m.nt*3,o.start,o.offset);
  unbind();
 }
 void sunlight(const Camera7& v){
  unbind();setup(v);viewport(shadowDim,shadowDim);ctx->RSSetState(sunRaster.Get());
  ctx->OMSetRenderTargets(0,nullptr,shadow.depth.Get());ctx->ClearDepthStencilView(shadow.depth.Get(),D3D11_CLEAR_DEPTH,1,0);
  ctx->OMSetDepthStencilState(zSun.Get(),0);ctx->OMSetBlendState(nullptr,nullptr,~0u);
  streams(outside);ctx->VSSetShader(shadowVS.Get(),nullptr,0);ctx->PSSetShader(nullptr,nullptr,0);
  ctx->IASetIndexBuffer(shadowIB.Get(),DXGI_FORMAT_R32_UINT,0);ctx->DrawIndexed(shadowIndices,0,0);
  fittings.shadow(*this);
  streams(outside);
  ctx->PSSetShader(shadowPS.Get(),nullptr,0);
  for(auto&o:outside.pieces)if(o.m.has(LEAF)&&!o.m.has(NO_SHADOW))drawPiece(o);
  // The outer pass shares the exact cached sun orientation. Keep the fine
  // campus map and blend to a second footprint rather than stretching it.
  Camera7 farView=v;farView.sunBasis.w=1.f/320.f;farView.sunAxis.w=1.f/820.f;
  setup(farView);viewport(shadowDim/2,shadowDim/2);
  ctx->OMSetRenderTargets(0,nullptr,skyline.depth.Get());
  ctx->ClearDepthStencilView(skyline.depth.Get(),D3D11_CLEAR_DEPTH,1,0);
  ctx->PSSetShader(nullptr,nullptr,0);
  ctx->IASetIndexBuffer(shadowIB.Get(),DXGI_FORMAT_R32_UINT,0);ctx->DrawIndexed(skylineIndices,shadowIndices,0);
  streams(outside);ctx->PSSetShader(shadowPS.Get(),nullptr,0);
  for(auto&o:outside.pieces)if(o.m.has(LEAF)&&o.m.has(CITY7)&&!o.m.has(NO_SHADOW))drawPiece(o);
  unbind();shadowOK=true;
 }
 void avatarShadow(const Camera7&v){
  unbind();setup(v);viewport(768,768);ctx->RSSetState(sunRaster.Get());
  ctx->OMSetRenderTargets(0,nullptr,moving.depth.Get());ctx->ClearDepthStencilView(moving.depth.Get(),D3D11_CLEAR_DEPTH,1,0);
  ctx->OMSetDepthStencilState(zSun.Get(),0);ctx->OMSetBlendState(nullptr,nullptr,~0u);ctx->IASetInputLayout(layout.Get());
  UINT stride=sizeof(GPUVertex7),offset=0;ctx->IASetVertexBuffers(0,1,actors.GetAddressOf(),&stride,&offset);
  ctx->VSSetShader(movingVS.Get(),nullptr,0);ctx->PSSetShader(nullptr,nullptr,0);ctx->Draw(actorCount,0);unbind();
 }
 void screen(PS7& ps){ctx->IASetInputLayout(nullptr);ctx->VSSetShader(flatVS.Get(),nullptr,0);ctx->PSSetShader(ps.Get(),nullptr,0);ctx->Draw(3,0);}
 void pass(const Camera7& v,RT7& target,DS7& depth,u32 w,u32 h,bool isProbe=false){
  auto& s=outside;
  const bool reflected=v.modes.x>.5f;
  unbind();setup(v);viewport(w,h);ctx->RSSetState(raster.Get());
  ctx->OMSetRenderTargets(1,target.GetAddressOf(),depth.Get());ctx->ClearDepthStencilView(depth.Get(),D3D11_CLEAR_DEPTH,0,0);
  auto pixel=(reflected||isProbe)?bouncePS.Get():worldPS.Get();
  ctx->OMSetBlendState(nullptr,nullptr,~0u);
  ctx->OMSetDepthStencilState(zWrite.Get(),0);streams(s);
  ctx->VSSetShader(worldVS.Get(),nullptr,0);ctx->PSSetShader(pixel,nullptr,0);
  ID3D11ShaderResourceView* common[]={s.light.Get(),shadow.srv.Get(),v.modes.w>.5f&&!reflected?mirror.srv.Get():nullptr,isProbe?nullptr:outdoorViews[4].srv.Get()};
  ctx->PSSetShaderResources(2,4,common);
  ctx->PSSetShaderResources(24,1,bank.sky.srv.GetAddressOf());
  ctx->PSSetShaderResources(29,1,bank.venues.srv.GetAddressOf());
  ctx->PSSetShaderResources(30,1,skyline.srv.GetAddressOf());
  if(!isProbe){
   ID3D11ShaderResourceView* surroundings[]={outdoorViews[0].srv.Get(),outdoorViews[1].srv.Get(),outdoorViews[2].srv.Get(),outdoorViews[3].srv.Get(),moving.srv.Get()};
   ctx->PSSetShaderResources(8,5,surroundings);
  }
  // Reflected views and irradiance probes need the same rain shelter as
  // the eye. They must not read the eye's screen-space ray result.
  ID3D11ShaderResourceView* aux[]={reflected||isProbe?nullptr:traced.Get(),cover.srv.Get()};
  ctx->PSSetShaderResources(15,2,aux);
  static thread_local vector<Piece7*> cutouts,transparent;
  static thread_local std::array<vector<Piece7*>,9> buckets;
  cutouts.clear();transparent.clear();for(auto& bucket:buckets)bucket.clear();
  // The classrooms in one row have the same window and door planes,
  // closed side walls and full floor slabs. A straight segment between
  // two room interiors cannot exit through Z and come back through Z.
  // Keep the shells, apertures, other rows and ray scene intact.
  V3 ownShift{};
  auto insideBay=[&](V3 shift){
   V3 p=v.eye.xyz()-shift;
   return p.x>16.54f&&p.x<27.46f&&p.y>5.506f&&p.y<9.01f&&p.z>-24.61f&&p.z< -16.40f;
  };
  bool ownRoom=insideBay(ownShift);
  if(!ownRoom)for(auto shift:copy8)if(insideBay(shift)){ownShift=shift;ownRoom=true;break;}
  for(auto&o:s.pieces){
   if(!o.m.nt||!v.sees(o.b))continue;
   float dist=dist2(o.b,v.eye.xyz());
   if(o.m.is("sc8Letter")&&dist>(isProbe?10*10:reflected?14*14:35*35))continue;
   if(o.m.pref("CL8H")){
    // Preserve shell, windows and doors. Desks and teaching aids behind
    // other classrooms need not be submitted to distant low-res passes.
    auto suffix=std::strstr(o.m.name," · ");
    int section=suffix?std::atoi(suffix+4):0;
    if(section>=4){
     if(ownRoom&&section<=9&&o.bay.z==ownShift.z&&
        (o.bay.x!=ownShift.x||o.bay.y!=ownShift.y))continue;
     if(dist>(isProbe?11*11:reflected?17*17:33*33))continue;
    }
   }
   if(reflected){
    auto n=v.plane.xyz();
    if(dot(n,o.b.center())+dot(abs7(n),o.b.halfs())<=v.plane.w+.005f||o.m.has(WATER|2097152u))continue;
   }
   if(o.m.has(INTERIOR8)){
    auto half=o.b.halfs();
    if(dist>90*90||(dist>(reflected?25*25:46*46)&&std::max({half.x,half.y,half.z})<2.35f))continue;
    if(reflected&&dist>45*45)continue;
   }
   if(isProbe&&dist>63*63&&!o.m.has(CITY7))continue;
   if(o.m.has(BLEND|NET)){transparent.push_back(&o);continue;}
   if(o.m.has(LEAF)){cutouts.push_back(&o);continue;}
   int bin=dist<4?0:dist<24?1:dist<100?2:dist<260?3:dist<570?4:dist<1160?5:dist<2500?6:dist<6500?7:8;
   buckets[bin].push_back(&o);
  }
  // Reject hidden finish, lighting and DXR gathers before the expensive
  // forward pass. Use the *same* VS, jitter, paint bias and draw ranges,
  // never the reduced shadow mesh (which would put invisible walls in Z).
  if(!isProbe&&!reflected){
   ctx->OMSetRenderTargets(0,nullptr,depth.Get());ctx->PSSetShader(nullptr,nullptr,0);
   for(auto& bucket:buckets)for(auto* o:bucket){
    ctx->VSSetConstantBuffers(1,1,o->cb.GetAddressOf());
    ctx->DrawIndexed(o->m.nt*3,o->start,o->offset);
   }
   ctx->OMSetRenderTargets(1,target.GetAddressOf(),depth.Get());
   ctx->OMSetDepthStencilState(zRead.Get(),0);
   ctx->PSSetShader(pixel,nullptr,0);
  }
  for(auto& bucket:buckets)for(auto* o:bucket)drawPiece(*o);
  if(!isProbe&&!reflected)ctx->OMSetDepthStencilState(zWrite.Get(),0);
  fittings.draw(*this,v,false);streams(s);
  if(!cutouts.empty()){
   if(aa>1&&!reflected&&!isProbe)ctx->OMSetBlendState(coverage.Get(),nullptr,~0u);
   for(auto o:cutouts)drawPiece(*o);
   ctx->OMSetBlendState(nullptr,nullptr,~0u);
  }
  if(!isProbe&&!reflected)meadow.draw(*this,v);
  if(!isProbe&&guideEnd){
   UINT stride=sizeof(GPUVertex7),offset=0;ctx->IASetVertexBuffers(0,1,actors.GetAddressOf(),&stride,&offset);
   ID3D11ShaderResourceView* a[]={ballBase.Get(),ballNormal.Get()};ctx->PSSetShaderResources(0,2,a);
   ID3D11ShaderResourceView* maps[6];for(int i=0;i<6;i++)maps[i]=weave[i].Get();
   ctx->PSSetShaderResources(18,6,maps);
   ctx->PSSetConstantBuffers(2,1,materialCB.GetAddressOf());
   ctx->VSSetConstantBuffers(1,1,actorCB.GetAddressOf());ctx->PSSetConstantBuffers(1,1,actorCB.GetAddressOf());
   if(reflected){
    if(reflectionEnd)ctx->Draw(reflectionEnd,0);
   }else{
    if(actorCount)ctx->Draw(actorCount,0);
    if(guideEnd>reflectionEnd)ctx->Draw(guideEnd-reflectionEnd,reflectionEnd);
   }
   streams(s);
  }
  // Reverse Z: a sky triangle at depth zero shades only the empty samples.
  ctx->OMSetDepthStencilState(zRead.Get(),0);screen(skyPS);
  if(!transparent.empty()||!fittings.draws.empty()){
   streams(s);ctx->VSSetShader(worldVS.Get(),nullptr,0);ctx->PSSetShader(pixel,nullptr,0);
   std::sort(transparent.begin(),transparent.end(),[&](Piece7*a,Piece7*b){return dot(a->b.center()-b->b.center(),v.fwd.xyz())>0;});
   ctx->OMSetDepthStencilState(zRead.Get(),0);ctx->OMSetBlendState(translucent.Get(),nullptr,~0u);
   if(reflected||isProbe){
    for(auto o:transparent)drawPiece(*o);
   }else{
    // Include netting and thin blended layers in what can be seen *through*
    // a pane. Resolving opaque colour first used to erase them behind glass.
    for(auto o:transparent)if(!o->m.has(GLASS|WATER))drawPiece(*o);
    ctx->OMSetRenderTargets(0,nullptr,nullptr);
    if(aa>1)ctx->ResolveSubresource(resolved.tex.Get(),0,hdr.tex.Get(),0,fp);
    else ctx->CopySubresourceRegion(resolved.tex.Get(),0,0,0,0,hdr.tex.Get(),0,nullptr);
    ctx->CopyResource(opaque.zTex.Get(),hdr.zTex.Get());
    ctx->PSSetShaderResources(aa>1?25:26,1,opaque.srv.GetAddressOf());
    ctx->GenerateMips(resolved.srv.Get());
    ctx->OMSetRenderTargets(1,target.GetAddressOf(),depth.Get());
    ctx->PSSetShaderResources(6,1,resolved.srv.GetAddressOf());
    // The pane has already composited the background. Write reverse-Z to
    // choose the nearest pane even across large, unsorted facade batches.
    ctx->OMSetDepthStencilState(zWrite.Get(),0);ctx->OMSetBlendState(nullptr,nullptr,~0u);
    for(auto o:transparent)if(o->m.has(GLASS|WATER))drawPiece(*o);
   }
   fittings.draw(*this,v,true);streams(s);
   ctx->OMSetBlendState(nullptr,nullptr,~0u);
  }
  if(!isProbe&&!reflected&&!inspectRays&&v.climate.x+v.climate.y>.002f){
   ctx->OMSetDepthStencilState(zRead.Get(),0);ctx->OMSetBlendState(translucent.Get(),nullptr,~0u);
   ctx->IASetInputLayout(nullptr);ctx->VSSetShaderResources(16,1,cover.srv.GetAddressOf());
   ctx->VSSetShader(weatherVS.Get(),nullptr,0);ctx->PSSetShader(weatherPS.Get(),nullptr,0);
   ctx->Draw((budget.scale<.79f?7900u:11800u)*6,0);
   ctx->OMSetBlendState(nullptr,nullptr,~0u);
  }
  unbind();
 }
 // Only complete cubemaps become visible. Use one scratch cube, publish
 // one six-face capture at a time, and give each location its own timestamp.
 // Normal play amortises relighting; a photograph starts with a settled sky.
 std::array<Camera7,5> probeLight{};
 Camera7 pendingLight{};
 int nextProbe=0,nextFace=0;
 u32 probeCommits=0;
 static bool staleProbe(const Camera7&a,const Camera7&b){
  return dot(a.sun.xyz(),b.sun.xyz())<.99855f||
     std::abs(a.climate.x-b.climate.x)>.11f||std::abs(a.climate.y-b.climate.y)>.11f||
     std::abs(a.climate.z-b.climate.z)>.073f||std::abs(a.climate.w-b.climate.w)>.12f;
 }
 void refreshProbes(Camera7& view){
  V3 faces[6]={{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}};
  V3 ups[6]={{0,1,0},{0,1,0},{0,0,-1},{0,0,1},{0,1,0},{0,1,0}};
  V3 anchors[]={{32,4.2f,-36},{15,6,3},{82,4.2f,41},{49,5.3f,41},probeAt};
  bool settle=!probeOK||(photo&&!filmFrames);
  if(settle){nextFace=0;nextProbe=0;}
  for(int step=0;step<(settle?30:1);step++){
   if(!nextFace){
    if(probeOK){
     int skipped=0;
     while(skipped<5&&!staleProbe(view,probeLight[nextProbe])){nextProbe=(nextProbe+1)%5;++skipped;}
     if(skipped==5)break;
    }
    pendingLight=view;
   }
   auto v=pendingLight;v.rayGrid={};v.film={};
   // The cached map is in the current raster sun basis, even if the user
   // scrubs the simulation clock halfway through a refresh.
   v.sunBasis=view.sunBasis;v.sunAxis=view.sunAxis;v.sunVertical=view.sunVertical;
   int j=nextFace,k=nextProbe;
   v.eye={anchors[k],0};v.person.w=v.ball.w=v.modes.y=v.modes.w=0;
   v.fwd={faces[j],0};v.up={ups[j],1};v.right={cross(ups[j],faces[j]),1};
   pass(v,cubeFaces[j],cubemap.depth,cubeDim,cubeDim,true);
   if(++nextFace==6){
    ctx->GenerateMips(cubemap.srv.Get());
    ctx->CopyResource(outdoorViews[k].tex.Get(),cubemap.tex.Get());
    probeLight[k]=pendingLight;++probeCommits;
    nextProbe=(nextProbe+1)%5;nextFace=0;
   }
  }
  probeOK=true;view.modes.y=1;
  // Compensate the last fully rendered environment during abrupt day/night
  // jumps. Do not flash a noon sky until all 30 new faces have been drawn.
  auto level=[](const Camera7& v){return .019f+v.ambient.y+.27f*v.solar.y;};
  auto gain=[&](int k){return std::clamp(level(view)/level(probeLight[k]),.072f,3.6f);};
  view.environmentGain={gain(0),gain(1),gain(2),gain(3)};view.probe.w=gain(4);
 }
 double statsAt=0;
 int statsScale=0,statsMemory=0,statsMs=0,statsSpeed=0,statsHeight=0;
 void ui(Control7&c,int fps,int forcedHover=-2){
  int hover=-1;
  if(c.menu){
   POINT pt{};GetCursorPos(&pt);ScreenToClient(c.hwnd,&pt);
   hover=forcedHover!=-2?forcedHover:(c.focus>=0?c.focus:c.hit(pt.x,pt.y));
  }
  const auto zone=place8(c.fly?c.eye-V3(0,walk7::Body::eye,0):c.p.feet,c.yaw);
  double now=seconds7();
  if(now>statsAt){
   statsScale=int(budget.scale*100+.5f);statsMemory=int(budget.usage);statsMs=int(budget.average*10+.5f);
   statsSpeed=int(len(c.drone.velocity)*10+.5f);statsHeight=int(std::lround(c.eye.y));statsAt=now+.40;
  }
  std::array<int,33> key={zone.id,c.menu,c.hud,c.locked,c.fly,!c.p.first,c.p.nearBall&&!c.fly,c.p.score,c.stats?fps:-1,hover,
   c.guiding,c.navigate,guide.left,guide.clock,guide.level,c.page+4*c.category,c.sky.weather,c.sky.clock(),c.sky.cycle,usedRays?c.sky.rtQuality:0,c.sky.adaptive,c.sky.cap,
   c.stats?statsScale:0,c.stats?statsMemory:0,c.stats?statsMs:0,(c.notice>0)+2*c.p.avatar+8*(c.avatarNotice>0)+(c.photoNotice>0?(c.photoFailed?32:16):0),c.arrived>0,c.fly?statsHeight:0,c.fly?statsSpeed:0,int(W),int(H),c.rtAvailable?(1+c.sky.rtQuality):0,c.fixtures.uiPrompt()};
  if(!c.hud&&!c.menu&&!c.stats){key={};key[0]=-442;}
  if(key==lastUI)return;
  // During play all changing HUD elements fit in two narrow bands. Avoid
  // clearing and uploading a 1080p surface on every compass or clock tick.
  auto changed=[&](std::initializer_list<int> ids){for(int i:ids)if(lastUI[i]!=key[i])return true;return false;};
  int bands=0;
  if(!c.menu&&lastUI[0]!=-888&&!changed({1,2,3,4,29,30,32})){
   if(changed({0,7,8,16,17,18,19,20,21,22,23,24,25,26,27,28,31}))bands|=1;
   if(changed({6,11,12,13,14,26}))bands|=2;
   if(!bands){lastUI=key;return;}
  }
  overlay9(panel.data(),uiW,uiH,W,H,c,zone.id,hover,c.stats?fps:-1,guide.left,guide.clock,guide.level,
           usedRays,statsScale,statsMemory,statsMs,statsHeight,statsSpeed,bands);
  auto upload=[&](u32 top,u32 end){
   D3D11_BOX box{0,top,0,uiW,end,1};
   ctx->UpdateSubresource(overlay.tex.Get(),0,&box,panel.data()+uiW*top,uiW*4,0);
  };
  if(!bands)upload(0,uiH);
  if(bands&1)upload(0,gxpanel7::topBand);
  if(bands&2)upload(uiH-gxpanel7::bottomBand,uiH);
  lastUI=key;
 }
 Camera7 previous{};
 bool photo=false,temporal=true;
 float jitterGain=1.f;
 float focusPlane=0,entranceRadius=0;
 u32 lensSamples=0;
 // The alpha of the resolved HDR history is linear forward depth. A tiny
 // readback is performed once on a Shift+F12 shutter press, never during
 // live navigation. The median rejects isolated pen edges and thin wires.
 float centreFocus(){
  const UINT side=std::min({13u,backW,backH}),x=(backW-side)/2,y=(backH-side)/2;
  if(!side||!filmFrames)throw std::runtime_error("No focus frame");
  D3D11_TEXTURE2D_DESC d{};d.Width=d.Height=side;d.MipLevels=d.ArraySize=1;
  d.Format=fp;d.SampleDesc.Count=1;d.Usage=D3D11_USAGE_STAGING;d.CPUAccessFlags=D3D11_CPU_ACCESS_READ;
  Tex7 tile;check7(dev->CreateTexture2D(&d,nullptr,tile.GetAddressOf()),"Sensor readback tile");
  D3D11_BOX region{x,y,0,x+side,y+side,1};
  ctx->CopySubresourceRegion(tile.Get(),0,0,0,0,filmHistory[(filmFrames-1)%2].tex.Get(),0,&region);
  D3D11_MAPPED_SUBRESOURCE pixels{};
  check7(ctx->Map(tile.Get(),0,D3D11_MAP_READ,0,&pixels),"Meter focus depth");
  std::array<float,169> z{};size_t n=0;
  for(u32 row=0;row<side;row++){
   auto src=reinterpret_cast<const uint16_t*>(static_cast<const u8*>(pixels.pData)+row*pixels.RowPitch);
   for(u32 col=0;col<side;col++){
    unsigned h=src[col*4+3];
    if(h<0x0400u||h>=0x7c00u)continue;
    float m=std::ldexp(1.f+float(h&1023u)/1024.f,int(h>>10)-15);
    if(m>=.034f&&m<=501.f)z[n++]=m;
   }
  }
  ctx->Unmap(tile.Get(),0);
  if(!n)throw std::runtime_error("Invalid focus depth");
  std::nth_element(z.begin(),z.begin()+n/2,z.begin()+n);
  return std::clamp(z[n/2],.145f,500.f);
 }
 int settleFrames=0;
 static float radical(unsigned n,unsigned base){
  float x=0,scale=1.f;
  for(;n;n/=base){scale/=base;x+=float(n%base)*scale;}
  return x;
 }
 void prepareFilm(Camera7&v,const Control7& c){
  // History represents the UNJITTERED display grid. Only the current view and
  // its primary rays receive the lens offset. Never sample outside active DRS.
  float delta=len(v.eye.xyz()-previous.eye.xyz());
  float turn=len(v.fwd.xyz()-previous.fwd.xyz());
  bool useDXR=rays&&c.sky.rt&&c.sky.rtQuality>0&&!budget.pressure;
  bool cut=!filmFrames||delta>1.14f||turn>.225f||previous.modes.w!=v.modes.w||
     std::abs(previous.right.w-v.right.w)>.06f||std::abs(previous.activeRect.x-v.activeRect.x)>.11f||
     previous.person.w!=v.person.w||previous.eye.w!=v.eye.w||
     previous.rayGrid.z!=float(useDXR?c.sky.rtQuality:0)||dot(v.sun.xyz(),previous.sun.xyz())<.9996f||
     std::abs(previous.climate.x-v.climate.x)>.125f||std::abs(previous.climate.y-v.climate.y)>.125f;
  if(cut||!temporal)filmFrames=0;
  unsigned h=(filmFrames%(photo?64u:16u))+1;
  float w=filmFrames?float(filmFrames)/(filmFrames+1.f):0.f;
  float motion=limit7(delta*9.7f+turn*24.f+std::abs(previous.up.w-v.up.w)*10.f);
  // Let the projection settle at pixel centres when the camera rests.
  // Keep temporal history active: live lighting and actors still update.
  if(!photo){
   if(cut)jitterGain=1.f;
   else if(motion<.0001f)jitterGain=std::max(0.f,jitterGain-.0625f);
   else jitterGain=std::min(1.f,jitterGain+.25f);
  }
  float amp=temporal?(photo?1.f:.94f*jitterGain):0;
  v.film={(radical(h,2)-.5f)*amp/iw,(radical(h,3)-.5f)*amp/ih,photo?w:std::min(w,.925f),motion};
  if(photo&&focusPlane>0&&lensSamples){
   // Stratified sunflower pupil, constant optical axis. Shift the
   // projection centre by the opposite parallax at the focus distance.
   // DXR uses this very same origin and off-axis film in its primary ray.
   float a=2.39996323f*float(filmFrames),rad=entranceRadius*std::sqrt((filmFrames+.5f)/lensSamples);
   float u=std::cos(a)*rad,t=std::sin(a)*rad;
   v.eye={v.eye.xyz()+v.right.xyz()*u+v.up.xyz()*t,v.eye.w};
   v.film.x+=.5f*u*v.right.w/focusPlane;
   v.film.y-=.5f*t*v.up.w/focusPlane;
  }
  v.oldEye={previous.eye.xyz(),photo?1.f:0.f};v.oldRight=previous.right;v.oldUp=previous.up;v.oldForward=previous.fwd;
 }
 void render(Control7& c,float time,int fps=0,int hover=-2){
  budget.start(ctx.Get(),c.sky.adaptive,c.sky.forcedScale);
  iw=std::max(2u,std::min(backW,u32(backW*budget.scale+.5f)));
  ih=std::max(2u,std::min(backH,u32(backH*budget.scale+.5f)));
  Camera7 v=view(c,time);c.rtAvailable=bool(rays);
  // Select the final reflection path BEFORE testing history validity. Doing
  // it later makes a classroom look like a fresh camera cut on every frame.
  bool trace=rays&&c.sky.rt&&c.sky.rtQuality>0&&!budget.pressure;
  if(trace&&v.modes.w==1.f&&(std::abs(v.sunU.w-5.493f)<.0006f||std::abs(v.sunU.w-9.493f)<.0006f))v.modes.w=0;
  bool moved=fittings.sync(*this,c.fixtures,shadowOK,v);
  prepareFilm(v,c);
  if(moved&&!photo){v.film.z=std::min(v.film.z,.38f);v.film.w=1.f;}
  if(!rendered)shelter(v);
  if(!shadowOK)sunlight(v);
  refreshProbes(v);
  guide.update(c.navigate,c.p,c.yaw,c.fly);
  actorVerts.clear();
  if(!c.p.first&&c.p.lagDist>.92f){
   drawPerson11(c.p);
  }
  if(c.p.room==0){
   static const kit7::Ball ball;
   ball.panels(c.p,avatarEmitGPT10,len(c.eye-c.p.ball)<3.8f);
  }
  actorCount=(u32)actorVerts.size();
  if(!c.fly&&v.person.w<.5f&&(trace||v.modes.w>.5f)){
   auto walker=c.p;walker.heading=walker.yaw;drawPerson11(walker);
  }
  reflectionEnd=(u32)actorVerts.size();
  clocks.draw(v,c.sky.clock(),[](V3 p,V3 n,unsigned rgb){
   avatarEmit7(p,n,rgb);actorVerts.back().atlas.y=-2;
  });
  if(c.navigate>=0&&c.hud&&!c.fly&&!c.menu)guide.draw([](V3 p,V3 n,unsigned rgb){
   avatarEmit7(p,n,rgb);actorVerts.back().atlas.y=-2;
  });
  guideEnd=(u32)actorVerts.size();
  if(guideEnd>actorCapacity)throw std::runtime_error("Avatar buffer overflow");
  if(guideEnd)update(actors,actorVerts.data(),guideEnd*sizeof(GPUVertex7));
  RayBridge9::Slot* slot=nullptr;
  traced.Reset();usedRays=false;
  if(trace){
   // Secondary visibility and reflections (including live player avatar BLAS)
   // run asynchronously while planar reflections are being rendered.
   int rq=c.sky.rtQuality;
   float baseDensity=rq==3?.56f:rq==2?.42f:.30f;
   float density=budget.scale<.76f?baseDensity*.78f:budget.scale<.91f?baseDensity*.90f:baseDensity;
   rayWidth=std::clamp(u32(backW*density+.5f),2u,RayBridge9::maxW);
   rayHeight=std::clamp(u32(backH*density+.5f),2u,RayBridge9::maxH);
   RayFrame9 params{};params.eye={v.eye.xyz(),float(rq)};params.right=v.right;params.up=v.up;params.forward=v.fwd;
   params.sun={v.sun.xyz(),.0051f+.024f*v.ambient.w};
   params.sky=v.skyData;params.haze={v.haze.xyz(),v.ambient.w};params.climate=v.climate;
   // Precipitation already travels in direct.w / ambient.w. The ray
   // diagnostic uses this otherwise redundant lane, keeping the 256 B ABI.
   params.climate.x=float(inspectRays);
   params.jitter={v.film.x,v.film.y,0,0};
   params.direct={v.solar.xyz(),v.climate.x};params.ambient={v.ambient.xyz(),v.climate.y};
   params.grid={float(rayWidth),float(rayHeight),0,v.eye.w};
   actorVerts.resize(reflectionEnd);
   fittings.addRays(actorVerts,c.eye,RayBridge9::maxActorVerts);
   slot=&rays->submit(params,actorVerts.data(),u32(actorVerts.size()),photo);usedRays=true;
  }else if(rays)rays->valid=false;
  if(v.person.w>.5f&&actorCount)avatarShadow(v);
  if(v.modes.w>.5f){
   Camera7 r=v;r.modes.x=1;auto n=v.plane.xyz();
   r.eye={v.eye.xyz()-n*(2*(dot(n,v.eye.xyz())-v.plane.w)),v.eye.w};
   for(auto dir:{&r.right,&r.fwd,&r.up})*dir=V4(dir->xyz()-n*(2*dot(n,dir->xyz())),dir->w);
   pass(r,mirror.color,mirror.depth,mirrorW,mirrorH);ctx->GenerateMips(mirror.srv.Get());
  }
  if(slot){
   rays->acquire(*slot);traced=slot->view;
   v.rayGrid={float(rayWidth),float(rayHeight),float(c.sky.rtQuality),float(inspectRays)};
  }
  if(inspectRays&&!usedRays)throw std::runtime_error("Requested shader inspection but DXR is inactive");
  pass(v,hdr.color,hdr.depth,iw,ih);
  if(slot){rays->release(*slot);traced.Reset();}
  if(aa>1)ctx->ResolveSubresource(resolved.tex.Get(),0,hdr.tex.Get(),0,fp);
  else ctx->CopySubresourceRegion(resolved.tex.Get(),0,0,0,0,hdr.tex.Get(),0,nullptr);
  ui(c,fps,hover);
  ctx->OMSetDepthStencilState(zOff.Get(),0);
  viewport((iw+1)/2,(ih+1)/2);ctx->OMSetRenderTargets(1,contactLight.color.GetAddressOf(),nullptr);
  ctx->PSSetShaderResources(aa>1?13:26,1,hdr.srv.GetAddressOf());screen(contactPS);
  ctx->OMSetRenderTargets(0,nullptr,nullptr);
  ctx->PSSetShaderResources(14,1,contactLight.srv.GetAddressOf());
  auto& current=filmHistory[filmFrames%2];auto& prior=filmHistory[1-filmFrames%2];
  viewport(backW,backH);ctx->OMSetRenderTargets(1,current.color.GetAddressOf(),nullptr);
  ctx->PSSetShaderResources(6,1,resolved.srv.GetAddressOf());
  ctx->PSSetShaderResources(27,1,prior.srv.GetAddressOf());
  screen(temporalPS);unbind();ctx->GenerateMips(current.srv.Get());
  // Meter the finished, scene-linear history without a CPU readback. A
  // ping-pong 1x1 target keeps eye adaptation outside the temporal filter.
  auto& meter=meterHistory[filmFrames%2];auto& last=meterHistory[1-filmFrames%2];
  viewport(1,1);ctx->OMSetRenderTargets(1,meter.color.GetAddressOf(),nullptr);
  ctx->PSSetShaderResources(6,1,current.srv.GetAddressOf());ctx->PSSetShaderResources(27,1,last.srv.GetAddressOf());
  screen(meterPS);unbind();
  // Isolate radiance before building the scattering pyramid. Averaging
  // first loses the highlight from sub-pixel lamps on dark backgrounds.
  // Keep this optical stage out of the exposure meter, history and HUD.
  if(!inspectRays){
   viewport((backW+1)/2,(backH+1)/2);
   ctx->OMSetRenderTargets(1,highlight.color.GetAddressOf(),nullptr);
   ctx->PSSetShaderResources(6,1,current.srv.GetAddressOf());
   ctx->PSSetShaderResources(27,1,meter.srv.GetAddressOf());
   screen(scatterPS);unbind();ctx->GenerateMips(highlight.srv.Get());
  }
  previous=v;filmFrames++;
  viewport(W,H);ctx->OMSetRenderTargets(1,frame.color.GetAddressOf(),nullptr);
  ctx->OMSetDepthStencilState(zOff.Get(),0);
  ID3D11ShaderResourceView* maps[]={current.srv.Get(),overlay.srv.Get()};ctx->PSSetShaderResources(6,2,maps);
  ctx->PSSetShaderResources(27,1,meter.srv.GetAddressOf());
  if(!inspectRays)ctx->PSSetShaderResources(28,1,highlight.srv.GetAddressOf());
  screen(finishPS);unbind();budget.stop(ctx.Get());rendered++;
 }
 // A photo is an accumulation of real frames, never an external image or a
 // screenshot filter. Freeze simulation, clock, precipitation and camera pose.
 void photograph(Control7& c,float time,const fs::path& path,int frames=40,bool focus=false){
  auto state=c.sky;bool hud=c.hud,stats=c.stats,wasTemporal=temporal;
  auto finish=[&](){
   photo=false;focusPlane=entranceRadius=0;lensSamples=0;
   temporal=wasTemporal;filmFrames=0;c.sky=state;c.hud=hud;c.stats=stats;
   if(rays)rays->valid=false;
  };
  try{
   c.hud=false;c.stats=false;c.sky.adaptive=false;c.sky.forcedScale=1.f;
   if(c.sky.rt&&rays)c.sky.setRT(3);
   photo=true;temporal=true;filmFrames=0;
   if(focus){
    if(rays)rays->valid=false;
    render(c,time,0);
    focusPlane=centreFocus();lensSamples=u32(frames);
    // A 36 mm wide virtual sensor at f/1.4. Use the actual projection
    // (including the current FOV) rather than a pixel blur radius.
    entranceRadius=.018f*previous.right.w/(2.f*1.4f);
    std::cout<<"LENS centre="<<focusPlane<<" m pupil="<<2000.f*entranceRadius<<" mm f/1.4 samples="<<frames<<"\n";
    filmFrames=0;
   }
   for(int i=0;i<frames;i++){
    // The film already integrates HDR radiance. Do not average an
    // already averaged DXR history (which favours the first samples).
    // Keep the sequence counter: each frame traces fresh directions.
    if(rays)rays->valid=false;
    render(c,time,0);ctx->Flush();
    // A DXGI budget change can switch DXR off halfway through an exposure.
    // Lock raster for the remainder of THIS photo, even if memory recovers.
    // Discard partial DXR history and restart the entire pupil/film sequence
    // at most once. finish() restores the live settings on every exit.
    if(c.sky.rt&&rays&&!usedRays&&budget.pressure){
     std::cout<<"PHOTO raster lock: DXGI local="<<budget.usage<<"/"<<budget.quota
              <<" MiB; discard="<<i<<" prior samples; history="<<filmFrames<<"\n";
     c.sky.setRT(0);
     if(i>0){filmFrames=0;i=-1;}
    }
   }
   if(filmFrames!=u32(frames))throw std::runtime_error("Photo accumulation interrupted");
   fs::create_directories(path.parent_path());capture(path);
   std::cout<<"PHOTO "<<W<<"x"<<H<<" samples="<<filmFrames<<" DXR="<<usedRays<<" path="<<path.u8string()<<"\n";
   finish();
  }catch(...){finish();throw;}
 }
 void savePhoto(Control7& c,float time,const fs::path& root){
  c.shootPhoto=false;c.photoFailed=false;
  SYSTEMTIME now;GetLocalTime(&now);wchar_t name[96];
  std::swprintf(name,96,L"Campus-%04d%02d%02d-%02d%02d%02d-%03d.png",
      now.wYear,now.wMonth,now.wDay,now.wHour,now.wMinute,now.wSecond,now.wMilliseconds);
  bool focus=c.focusPhoto;c.focusPhoto=false;
  try{photograph(c,time,root/L"Photos"/name,focus?64:40,focus);}
  catch(const std::exception& err){
   check7(dev->GetDeviceRemovedReason(),"Photo device");c.photoFailed=true;
   std::cerr<<"Photo output: "<<err.what()<<"\n";
  }
  c.photoNotice=3;
 }
 void show(){HRESULT hr=swap->Present(0,0);if(hr==DXGI_STATUS_OCCLUDED)Sleep(25);if(FAILED(hr))check7(hr,"Present rendered view");}
};

