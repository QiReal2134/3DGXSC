#pragma once
#include <functional>
#include "gpu.hpp"
#include "lamps.hpp"
#include "hybrid.hpp"
#include "guide.hpp"
struct Camera7 {
 V4 eye,right,up,fwd,sun,sunR,sunU,extent,person,ball,modes,probe,plane,solar,ambient,haze,climate,activeRect,rayGrid,sunBasis,sunVertical,sunAxis;
 bool sees(const Bounds7& b)const{
  V3 offset=b.center()-eye.xyz(),half=b.halfs(),d=fwd.xyz();
  auto test=[&](V3 n){return dot(offset,n)+dot(half,abs7(n))>=-.02f;};
  return test(d)&&test(d+right.xyz()*right.w)&&test(d-right.xyz()*right.w)&&test(d+up.xyz()*up.w)&&test(d-up.xyz()*up.w);
 }
};
#include "campus_clock.hpp"
struct Surface7{V4 baseRough,params,details;};
struct Piece7{Material7 m{};Bounds7 b;u32 start=0,offset=0;Buf7 cb;SR7 base,norm;};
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
struct Renderer7:GPU7{
 Buf7 viewCB,actors,actorCB,materialCB;
 SR7 weave[6];
 Set7 outside;
 std::function<void(int)> loading;
 Lamps9 lamps;
 SchoolClocks9 clocks;
 V3 sunDir=unit({.56f,.85f,.42f}),probeAt{-21,10.4f,2};
 std::unordered_map<string,SR7> cache;
 bool shadowOK=false,probeOK=false;
 vector<u32> panel;
 std::array<int,32> lastUI{{-888}};
 std::unique_ptr<RayBridge9> rays;
 Buf7 shadowIB;
 u32 shadowIndices=0;
 int shadowMinute=-1;
 SR7 traced;
 bool usedRays=false;
 u32 rayWidth=0,rayHeight=0;
 uint64_t rendered=0;
 bool disableRT=false;
 static float dist2(const Bounds7& b,V3 p){
  V3 q=max7(abs7(p-b.center())-b.halfs(),V3());return dot(q,q);
 }
 Guide8 guide;
 vector<Bounds7> wallMirrors;
 u32 actorCount=0,guideEnd=0,reflectionEnd=0;
 void load(Set7&s,const string& file){
  auto data=files.read(file+".mesh");size_t cursor=0;
  auto take=[&](size_t n){if(n>data.size()-cursor)throw std::runtime_error("Truncated mesh");auto p=data.data()+cursor;cursor+=n;return p;};
  u32 n;auto mark=take(4);std::memcpy(&n,take(4),4);if(std::memcmp(mark,"GXM7",4)||n>17000)throw std::runtime_error("Unknown mesh version");
  vector<GPUVertex7> verts;vector<FaceIdx7> idx;verts.reserve(data.size()/40);idx.reserve(data.size()/85);
  s.pieces.reserve(size_t(n)*8);
  u32 templates=0;size_t triangles=0;
  auto texture=[&](const string& name,bool color)->SR7{
   if(name.empty())return white;
   auto& result=cache[name];if(!result)result=files.texture(dev.Get(),ctx.Get(),name,color,true);return result;
  };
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
   bool timber=m.is("standTimber")||m.is("standFascia");
   for(u32 k=0;k<m.nv;k++){piece.b.add(v[k].p);
    if(timber){
     V3 p=walk7::Body::local(v[k].p),q=v[k].n;
     if(std::abs(q.y)>.6f)v[k].uv={-p.z/2.30f,1-p.x/1.28f};
     else if(std::abs(q.z*walk7::Body::C+q.x*walk7::Body::S)>.7f)v[k].uv={p.x/2.30f,1-p.y/1.28f};
    }
   }
   for(u32 k=0;k<m.nt;k++){auto t=ids[k];if(t.a>=m.nv||t.b>=m.nv||t.c>=m.nv)throw std::runtime_error("Triangle index out of range");
    if(m.has(SOLID))physics7[m.room].push(v[t.a].p,v[t.b].p,v[t.c].p);
   }
   lamps.collect(m,v);
   if(m.has(2097152u))wallMirrors.push_back(piece.b);
   piece.base=texture(m.albedo,true);piece.norm=texture(m.normal,false);
   // Make campus teaching-building glass semi-translucent with crisp reflections.
   if(m.has(GLASS)&&!m.has(CITY7)&&!m.is("solarCell")&&!m.has(BLEND)){
    m.alpha=.36f;m.rough=std::min(m.rough,.11f);m.flags|=BLEND;
   }
   Surface7 surf{{m.color,m.rough},{m.metal,m.alpha,m.cutoff,m.emission},{m.nscale,m.spec,0,float(m.flags)}};
   piece.cb=newBuffer(sizeof(surf),D3D11_BIND_CONSTANT_BUFFER,&surf);
   triangles+=m.nt;
   if(m.pref("CL8H")){
    templates++;
    // Shift positions only: index data, light charts, UVs, material and maps
    // remain shared. Reacquire vertices after resize; pieces reserved above.
    for(V3 shift:copy8){
     Piece7 clone=piece;clone.offset=(u32)verts.size();
     clone.b.mn+=shift;clone.b.mx+=shift;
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
  if(cursor!=data.size())throw std::runtime_error("Unexpected bytes after meshes");
  s.vb=newBuffer(u32(verts.size()*sizeof(GPUVertex7)),D3D11_BIND_VERTEX_BUFFER,verts.data());
  s.ib=newBuffer(u32(idx.size()*sizeof(FaceIdx7)),D3D11_BIND_INDEX_BUFFER,idx.data());
  // The shadow and overhead shelter passes need positions only. A single
  // merged index stream replaces several thousand state changes per sun step.
  vector<u32> unified;unified.reserve(idx.size()*3);
  for(const auto& o:s.pieces){
   if(o.m.has(NO_SHADOW|LEAF|NET|BLEND|CITY7|WATER|PAINT)||(o.m.has(GLASS)&&!o.m.is("solarCell")))continue;
   auto tri=idx.data()+o.start/3;
   for(u32 k=0;k<o.m.nt;k++){
    auto f=tri[k];f.a+=o.offset;f.b+=o.offset;f.c+=o.offset;
    V3 a=verts[f.a].p,b=verts[f.b].p,c=verts[f.c].p,normal=cross(b-a,c-a);
    if(dot(normal,normal)<.0000025f)continue;
    unified.push_back(f.a);unified.push_back(f.b);unified.push_back(f.c);
   }
  }
  shadowIndices=u32(unified.size());
  shadowIB=newBuffer(shadowIndices*4,D3D11_BIND_INDEX_BUFFER,unified.data());
  vector<u32>().swap(unified);
  if(loading)loading(2);
  budget.memory();
  if(eligible&&!disableRT&&(!budget.quota||budget.usage+1050<budget.quota)){
   try{
    RayMesh9 mesh;mesh.positions.reserve(triangles*3);mesh.attrs.reserve(triangles);
    for(auto& o:s.pieces)mesh.append(o.m,verts.data()+o.offset,idx.data()+o.start/3);
    auto device=std::make_unique<RayBridge9>();
    device->init(dev.Get(),ctx.Get(),mesh);rays=std::move(device);
   }catch(const std::exception& e){std::cout<<"DXR unavailable, raster fallback: "<<e.what()<<"\n";}
  }else std::cout<<"Raster fallback: "<<(disableRT?"requested":"available memory below DXR startup reserve")<<"\n";
  s.light=files.texture(dev.Get(),ctx.Get(),file+".light",false,false);
  std::stable_sort(s.pieces.begin(),s.pieces.end(),[](const Piece7&a,const Piece7&b){return a.m.room==b.m.room?a.m.flags<b.m.flags:a.m.room<b.m.room;});
  std::cout<<file<<" | "<<s.pieces.size()<<" batches, "<<verts.size()<<" vertices, "<<triangles<<" triangles | "<<templates<<" classroom materials x 8, shared physics\n";
 }
 void init(HWND hwnd,u32 w,u32 h,const fs::path& path){
  double t=seconds7();files.open(path);initDevice(hwnd,w,h);makeStates();makeFixed();resize(w,h);
  viewCB=newBuffer(sizeof(Camera7),D3D11_BIND_CONSTANT_BUFFER,nullptr,true);
  actors=newBuffer(163840*sizeof(GPUVertex7),D3D11_BIND_VERTEX_BUFFER,nullptr,true);
  Surface7 actorSurf{{1,1,1,.677f},{0,1,0,0},{0,.31f,0,524288.f}};actorCB=newBuffer(sizeof(Surface7),D3D11_BIND_CONSTANT_BUFFER,&actorSurf);
  materialCB=newBuffer(sizeof(actorParams),D3D11_BIND_CONSTANT_BUFFER,actorParams);
  ctx->PSSetConstantBuffers(2,1,materialCB.GetAddressOf());
  fs::path fabricDir=path.parent_path()/"fabric";
  if(!fs::exists(fabricDir)&&fs::exists("fabric"))fabricDir="fabric";
  if(!fs::exists(fabricDir)&&fs::exists("../fabric"))fabricDir="../fabric";
  int map=0,loadedWeave=0;
  for(string part:{"Jacket","Trousers"})for(string type:{"color","normal","rough"}){
   string file=part+"."+type+".png";
   std::ifstream in(fabricDir/file,std::ios::binary|std::ios::ate);
   if(in&&in.tellg()>=24&&in.tellg()<=8388608){
    vector<u8> pixels(size_t(in.tellg()));in.seekg(0);read7(in,pixels.data(),pixels.size());
    weave[map++]=files.decode(dev.Get(),ctx.Get(),file,type=="color",true,std::move(pixels));
    loadedWeave++;
   }else{
    weave[map++]=white;
   }
  }
  std::cout<<"PBR avatars: 3 styles (Uniform / Aoi / GPT v3), "<<loadedWeave<<"/6 fabric maps loaded\n";
  panel.resize(uiW*uiH);actorVerts.reserve(163840);
  if(loading)loading(1);
  load(outside,"campus");lamps.upload(dev.Get());
  if(loading)loading(3);
  physics7[0].build();guide.load(files);
  budget.memory();std::cout<<"Local segment after load: "<<budget.usage<<" / "<<budget.quota<<" MiB; unified caster triangles "<<shadowIndices/3<<"\n";
  std::cout<<"Polished wall mirrors: "<<wallMirrors.size()<<"\n";
  std::cout<<"Loaded "<<cache.size()<<" tile textures + unified light atlas + physics in "<<(seconds7()-t)<<" seconds\n";
  ID3D11SamplerState* sm[]={textile.Get(),clamp.Get(),compare.Get()};ctx->PSSetSamplers(0,3,sm);
  ctx->IASetPrimitiveTopology(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST);
  ctx->VSSetConstantBuffers(0,1,viewCB.GetAddressOf());ctx->PSSetConstantBuffers(0,1,viewCB.GetAddressOf());
 }
 void setup(Camera7 const&v){update(viewCB,&v,sizeof(v));}
 Camera7 view(Control7&c,float time){
  float yaw=c.yaw,tilt=c.tilt,cy=std::cos(yaw),sy=std::sin(yaw),ct=std::cos(tilt),st=std::sin(tilt);
  float widening=c.fly?limit7(len(c.drone.velocity)/23.f)*3.6f:limit7((c.p.speed-3.1f)/2.7f)*2.0f;
  float foc=1.f/std::tan(((c.p.first?61.f:62.5f)+widening)*PI7/360);
  auto light=c.sky.lighting();sunDir=light.dir;
  Camera7 v{};auto where=place8(c.eye-V3(0,1.59f,0));v.eye={c.eye,where.inside?1.f:0.f};v.right={cy,0,-sy,foc*H/W};
  v.fwd={-sy*ct,-st,-cy*ct,time};v.up={cross(v.right.xyz(),v.fwd.xyz()),foc};
  v.sun={sunDir,1.f/shadowDim};v.sunR={unit(cross(V3(0,1,0),sunDir)),1.f/127.f};
  v.sunU={cross(sunDir,v.sunR.xyz()),where.reflection};v.extent={float(iw),float(ih),1.f/iw,1.f/ih};
  v.activeRect={float(iw)/backW,float(ih)/backH,1.f/backW,1.f/backH};
  v.solar={light.direct,light.direct.x};v.ambient={light.ambient,light.overcast};v.haze={light.haze,0};
  v.climate={c.sky.rain,c.sky.snow,light.day,light.warm};
  // Keep raster projection and lookup exactly paired. DXR uses the smoothly
  // moving finite disk; the auxiliary map is redrawn only at solar intervals.
  int minute=std::clamp(int(c.sky.minutes/5.f+.5f)*5,0,1440);
  if(minute!=shadowMinute&&light.direct.x>.005f){shadowOK=false;shadowMinute=minute;}
  V3 anchor=c.sky.lighting(float(std::max(0,shadowMinute))).dir;
  v.sunAxis={anchor,0};v.sunBasis={unit(cross(V3(0,1,0),anchor)),1.f/127.f};
  v.sunVertical={cross(anchor,v.sunBasis.xyz()),0};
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
  streams(outside);
  ctx->PSSetShader(shadowPS.Get(),nullptr,0);
  for(auto&o:outside.pieces)if(o.m.has(LEAF)&&!o.m.has(CITY7|NO_SHADOW))drawPiece(o);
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
  if(!reflected&&!isProbe)ctx->PSSetShaderResources(17,1,lamps.table.GetAddressOf());
  ID3D11ShaderResourceView* common[]={s.light.Get(),shadow.srv.Get(),v.modes.w>.5f&&!reflected?mirror.srv.Get():nullptr,isProbe?nullptr:cubemap.srv.Get()};
  ctx->PSSetShaderResources(2,4,common);
  if(!isProbe){
   ID3D11ShaderResourceView* surroundings[]={outdoorViews[0].srv.Get(),outdoorViews[1].srv.Get(),outdoorViews[2].srv.Get(),outdoorViews[3].srv.Get(),moving.srv.Get()};
   ctx->PSSetShaderResources(8,5,surroundings);
  }
  if(!isProbe){
   ID3D11ShaderResourceView* aux[]={reflected?nullptr:traced.Get(),cover.srv.Get()};ctx->PSSetShaderResources(15,2,aux);
  }
  static thread_local vector<Piece7*> cutouts,transparent;
  static thread_local std::array<vector<Piece7*>,9> buckets;
  cutouts.clear();transparent.clear();for(auto& bucket:buckets)bucket.clear();
  for(auto&o:s.pieces){
   if(!o.m.nt||!v.sees(o.b))continue;
   float dist=dist2(o.b,v.eye.xyz());
   if(o.m.is("sc8Letter")&&dist>(isProbe?10*10:reflected?14*14:35*35))continue;
   if(o.m.pref("CL8H")){
    // Preserve shell, windows and doors. Desks and teaching aids behind
    // other classrooms need not be submitted to distant low-res passes.
    auto suffix=std::strstr(o.m.name," · ");
    if(suffix&&std::atoi(suffix+4)>=4){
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
  for(auto& bucket:buckets)for(auto* o:bucket)drawPiece(*o);
  if(!cutouts.empty()){
   if(aa>1&&!reflected&&!isProbe)ctx->OMSetBlendState(coverage.Get(),nullptr,~0u);
   for(auto o:cutouts)drawPiece(*o);
   ctx->OMSetBlendState(nullptr,nullptr,~0u);
  }
  if(!isProbe&&reflectionEnd){
   UINT stride=sizeof(GPUVertex7),offset=0;ctx->IASetVertexBuffers(0,1,actors.GetAddressOf(),&stride,&offset);
   ID3D11ShaderResourceView* a[]={white.Get(),white.Get()};ctx->PSSetShaderResources(0,2,a);
   ID3D11ShaderResourceView* maps[6];for(int i=0;i<6;i++)maps[i]=weave[i].Get();
   ctx->PSSetShaderResources(18,6,maps);
   ctx->PSSetConstantBuffers(2,1,materialCB.GetAddressOf());
   ctx->VSSetConstantBuffers(1,1,actorCB.GetAddressOf());ctx->PSSetConstantBuffers(1,1,actorCB.GetAddressOf());
   if(reflected){
    if(actorCount)ctx->Draw(actorCount,0);
    if(reflectionEnd>guideEnd)ctx->Draw(reflectionEnd-guideEnd,guideEnd);
   }else if(guideEnd){
    ctx->Draw(guideEnd,0);
   }
   streams(s);
  }
  // Reverse Z: a sky triangle at depth zero shades only the empty samples.
  ctx->OMSetDepthStencilState(zRead.Get(),0);screen(skyPS);
  if(!transparent.empty()){
   if(!isProbe&&!reflected){
    // Resolve opaque HDR scene for physical Snell refraction through glass & water.
    ctx->OMSetRenderTargets(0,nullptr,nullptr);
    if(aa>1)ctx->ResolveSubresource(resolved.tex.Get(),0,hdr.tex.Get(),0,fp);
    else ctx->CopySubresourceRegion(resolved.tex.Get(),0,0,0,0,hdr.tex.Get(),0,nullptr);
    ctx->GenerateMips(resolved.srv.Get());
    ctx->OMSetRenderTargets(1,target.GetAddressOf(),depth.Get());
    ctx->PSSetShaderResources(6,1,resolved.srv.GetAddressOf());
   }
   streams(s);ctx->VSSetShader(worldVS.Get(),nullptr,0);ctx->PSSetShader(pixel,nullptr,0);
   std::sort(transparent.begin(),transparent.end(),[&](Piece7*a,Piece7*b){return dot(a->b.center()-b->b.center(),v.fwd.xyz())>0;});
   ctx->OMSetDepthStencilState(zRead.Get(),0);ctx->OMSetBlendState(translucent.Get(),nullptr,~0u);
   for(auto o:transparent)drawPiece(*o);
   ctx->OMSetBlendState(nullptr,nullptr,~0u);
  }
  if(!isProbe&&!reflected&&v.climate.x+v.climate.y>.002f){
   ctx->OMSetDepthStencilState(zRead.Get(),0);ctx->OMSetBlendState(translucent.Get(),nullptr,~0u);
   ctx->IASetInputLayout(nullptr);ctx->VSSetShaderResources(16,1,cover.srv.GetAddressOf());
   ctx->VSSetShader(weatherVS.Get(),nullptr,0);ctx->PSSetShader(weatherPS.Get(),nullptr,0);
   ctx->Draw((budget.scale<.79f?7900u:11800u)*6,0);
   ctx->OMSetBlendState(nullptr,nullptr,~0u);
  }
  unbind();
 }
 void probe(Camera7 v){
  v.rayGrid={};v.climate={0,0,1,0};v.solar={1.37f,1.26f,1.10f,1.f};v.ambient={.353f,.453f,.605f,0};
  v.haze={.776f,.937f,1.108f,0};v.sun={unit({.56f,.85f,.42f}),1.f/shadowDim};
  V3 faces[6]={{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}};
  V3 ups[6]={{0,1,0},{0,1,0},{0,0,-1},{0,0,1},{0,1,0},{0,1,0}};
  V3 anchors[]={{32,4.2f,-36},{15,6,3},{82,4.2f,41},{49,5.3f,41},probeAt};
  for(int k=0;k<5;k++){
  v.eye={anchors[k],0};v.person.w=v.ball.w=v.modes.y=v.modes.w=0;
  for(int j=0;j<6;j++){
   v.fwd={faces[j],0};v.up={ups[j],1};v.right={cross(ups[j],faces[j]),1};
   pass(v,cubeFaces[j],cubemap.depth,cubeDim,cubeDim,true);
  }
  ctx->GenerateMips(cubemap.srv.Get());
  if(k<4)ctx->CopyResource(outdoorViews[k].tex.Get(),cubemap.tex.Get());
  }
  probeOK=true;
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
  std::array<int,32> key={zone.id,c.menu,c.hud,c.locked,c.fly,!c.p.first,c.p.nearBall&&!c.fly,c.p.score,c.stats?fps:-1,hover,
   c.guiding,c.navigate,guide.left,guide.clock,guide.level,c.page+4*c.category,c.sky.weather,c.sky.clock(),c.sky.cycle,usedRays?c.sky.rtQuality:0,c.sky.adaptive,c.sky.cap,
   c.stats?statsScale:0,c.stats?statsMemory:0,c.stats?statsMs:0,(c.notice>0)+2*c.p.avatar+8*(c.avatarNotice>0),c.arrived>0,c.fly?statsHeight:0,c.fly?statsSpeed:0,int(W),int(H),c.rtAvailable?(1+c.sky.rtQuality):0};
  if(!c.hud&&!c.menu&&!c.stats){key={};key[0]=-442;}
  if(key==lastUI)return;
  // During play all changing HUD elements fit in two narrow bands. Avoid
  // clearing and uploading a 1080p surface on every compass or clock tick.
  auto changed=[&](std::initializer_list<int> ids){for(int i:ids)if(lastUI[i]!=key[i])return true;return false;};
  int bands=0;
  if(!c.menu&&lastUI[0]!=-888&&!changed({1,2,3,4,29,30})){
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
 void render(Control7& c,float time,int fps=0,int hover=-2){
  budget.start(ctx.Get(),c.sky.adaptive,c.sky.forcedScale);
  iw=std::max(2u,std::min(backW,u32(backW*budget.scale+.5f)));
  ih=std::max(2u,std::min(backH,u32(backH*budget.scale+.5f)));
  Camera7 v=view(c,time);c.rtAvailable=bool(rays);
  if(!rendered)shelter(v);
  if(!shadowOK)sunlight(v);
  if(!probeOK){probe(v);v.modes.y=1;}
  guide.update(c.navigate,c.p,c.yaw,c.fly);
  actorVerts.clear();
  u32 dxrPersonStart=0,dxrPersonCount=0;
  if(!c.p.first&&c.p.lagDist>.92f){
   makePerson10(c.p,avatarEmit7,avatarEmitGPT10);
   dxrPersonCount=(u32)actorVerts.size();
  }
  if(c.p.room==0){
   static const kit7::Ball ball;
   ball.draw(c.p,avatarEmit7);
  }
  actorCount=(u32)actorVerts.size();
  clocks.draw(v,c.sky.clock(),[](V3 p,V3 n,unsigned rgb){
   avatarEmit7(p,n,rgb);actorVerts.back().atlas.y=-2;
  });
  if(c.navigate>=0&&c.hud&&!c.fly&&!c.menu)guide.draw([](V3 p,V3 n,unsigned rgb){
   avatarEmit7(p,n,rgb);actorVerts.back().atlas.y=-2;
  });
  guideEnd=(u32)actorVerts.size();
  if(!c.fly&&v.person.w<.5f){
   dxrPersonStart=guideEnd;
   auto walker=c.p;walker.heading=walker.yaw;makePerson10(walker,avatarEmit7,avatarEmitGPT10);
   dxrPersonCount=(u32)actorVerts.size()-dxrPersonStart;
  }
  reflectionEnd=(u32)actorVerts.size();
  if(reflectionEnd>163840)throw std::runtime_error("Avatar buffer overflow");
  if(reflectionEnd)update(actors,actorVerts.data(),reflectionEnd*sizeof(GPUVertex7));
  RayBridge9::Slot* slot=nullptr;
  traced.Reset();usedRays=false;
  if(rays&&c.sky.rt&&c.sky.rtQuality>0&&!budget.pressure){
   // Secondary visibility and reflections (including live player avatar BLAS)
   // run asynchronously while planar reflections are being rendered.
   int rq=c.sky.rtQuality;
   float baseDensity=rq==3?.56f:rq==2?.42f:.30f;
   float density=budget.scale<.76f?baseDensity*.78f:budget.scale<.91f?baseDensity*.90f:baseDensity;
   rayWidth=std::clamp(u32(backW*density+.5f),2u,RayBridge9::maxW);
   rayHeight=std::clamp(u32(backH*density+.5f),2u,RayBridge9::maxH);
   RayFrame9 params{};params.eye={v.eye.xyz(),float(rq)};params.right=v.right;params.up=v.up;params.forward=v.fwd;
   params.sun={v.sun.xyz(),.0107f+.031f*v.ambient.w};
   params.direct={v.solar.xyz(),v.climate.x};params.ambient={v.ambient.xyz(),v.climate.y};
   params.grid={float(rayWidth),float(rayHeight),0,v.eye.w};
   slot=&rays->submit(params,dxrPersonCount?actorVerts.data()+dxrPersonStart:nullptr,dxrPersonCount);usedRays=true;
   // Static classroom floors use traced reflections. Pool water, actual
   // mirrors and the polished sports floors retain a live planar view.
   if(v.modes.w==1.f&&(std::abs(v.sunU.w-5.493f)<.0006f||std::abs(v.sunU.w-9.493f)<.0006f))v.modes.w=0;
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
   v.rayGrid={float(rayWidth),float(rayHeight),float(c.sky.rtQuality),0};
  }
  pass(v,hdr.color,hdr.depth,iw,ih);
  if(slot){rays->release(*slot);traced.Reset();}
  if(aa>1)ctx->ResolveSubresource(resolved.tex.Get(),0,hdr.tex.Get(),0,fp);
  else ctx->CopySubresourceRegion(resolved.tex.Get(),0,0,0,0,hdr.tex.Get(),0,nullptr);
  ctx->GenerateMips(resolved.srv.Get());ui(c,fps,hover);
  ctx->OMSetDepthStencilState(zOff.Get(),0);
  if(aa>1){
   viewport((iw+1)/2,(ih+1)/2);ctx->OMSetRenderTargets(1,contactLight.color.GetAddressOf(),nullptr);
   ctx->PSSetShaderResources(13,1,hdr.srv.GetAddressOf());screen(contactPS);
   ctx->OMSetRenderTargets(0,nullptr,nullptr);viewport(W,H);
   ctx->PSSetShaderResources(14,1,contactLight.srv.GetAddressOf());
  }
  viewport(W,H);ctx->OMSetRenderTargets(1,frame.color.GetAddressOf(),nullptr);
  ctx->OMSetDepthStencilState(zOff.Get(),0);
  ID3D11ShaderResourceView* maps[]={resolved.srv.Get(),overlay.srv.Get()};ctx->PSSetShaderResources(6,2,maps);
  screen(finishPS);unbind();budget.stop(ctx.Get());rendered++;
 }
 void show(){HRESULT hr=swap->Present(0,0);if(hr==DXGI_STATUS_OCCLUDED)Sleep(25);if(FAILED(hr))check7(hr,"Present rendered view");}
};

