#pragma once
// One material selection for the visible mesh, its instanced copies, probes and
// DXR. Nothing here depends on a screen coordinate or the active guide stop.
#include <string_view>
#include <unordered_set>
#include "interior_grid.hpp"
struct SkyRadiance11 {
 u32 w=1,h=1; vector<V4> pixels{V4{0,0,0,1}}; SR7 srv;
 V4 calibration{}; // source sun azimuth, altitude, scene radiance scale, valid
 void load(ID3D11Device* dev,ID3D11DeviceContext* ctx,const fs::path& file){
  std::ifstream in(file,std::ios::binary);
  if(!in)return;
  string line;bool rgb=false;
  while(std::getline(in,line)&&!line.empty()&&line!="\r"){
   if(line.find("FORMAT=32-bit_rle_rgbe")!=string::npos)rgb=true;
   if(in.tellg()>4096)throw std::runtime_error("Bad RGBE header");
  }
  unsigned width=0,height=0;
  if(!std::getline(in,line)||!rgb||std::sscanf(line.c_str(),"-Y %u +X %u",&height,&width)!=2||
     width<16||width>4096||height*2ull!=width||height%2)throw std::runtime_error("Invalid sky panorama");
  // Horizon and above only. Never project the photographed ground into the campus.
  const u32 rows=height/2;vector<V4> values(width*rows);vector<u8> scan(width*4);
  float peak=0;u32 sunX=0,sunY=0;
  for(u32 y=0;y<rows;y++){
   u8 start[4];read7(in,start,4);
   if(start[0]!=2||start[1]!=2||u32(start[2])*256+start[3]!=width)throw std::runtime_error("Invalid HDR row");
   for(int channel=0;channel<4;channel++){
    u8* dst=scan.data()+channel*width;
    for(u32 x=0;x<width;){
     u8 n;read7(in,&n,1);u32 count=n>128?n-128:n;
     if(!count||count>width-x)throw std::runtime_error("Invalid HDR run");
     if(n>128){u8 v;read7(in,&v,1);std::memset(dst+x,v,count);}else read7(in,dst+x,count);
     x+=count;
    }
   }
   for(u32 x=0;x<width;x++){
    int e=scan[3*width+x];float k=e?std::ldexp(1.f,e-136):0.f;
    V3 c=V3(scan[x],scan[width+x],scan[2*width+x])*k;
    float l=dot(c,V3(.2126f,.7152f,.0722f));
    if(!std::isfinite(l))throw std::runtime_error("Sky luminance out of range");
    if(l>peak){peak=l;sunX=x;sunY=y;}
    // Sun radiance is integrated separately (finite disk + shadows). Keep
    // broad clouds in HDR, not a second sun or a pinprick in the mip chain.
    values[y*width+x]={c*(1.f/std::max(1.f,l/4.5f)),1};
   }
  }
  D3D11_TEXTURE2D_DESC d{};d.Width=width;d.Height=rows;d.ArraySize=1;d.SampleDesc.Count=1;
  d.Format=DXGI_FORMAT_R32G32B32A32_FLOAT;d.BindFlags=D3D11_BIND_SHADER_RESOURCE|D3D11_BIND_RENDER_TARGET;
  d.MiscFlags=D3D11_RESOURCE_MISC_GENERATE_MIPS;
  Tex7 texture;check7(dev->CreateTexture2D(&d,nullptr,texture.GetAddressOf()),"Sky radiance");
  ctx->UpdateSubresource(texture.Get(),0,nullptr,values.data(),width*sizeof(V4),0);
  check7(dev->CreateShaderResourceView(texture.Get(),nullptr,srv.GetAddressOf()),"Sky SRV");
  ctx->GenerateMips(srv.Get());
  w=width;h=rows;pixels=std::move(values);
  calibration={(sunX+.5f)/width,1-(sunY+.5f)/rows,2.15f,1};
  std::cout<<"HDR sky: "<<w<<"x"<<h<<" hemisphere, source sun "<<calibration.y*90<<" degrees\n";
 }
};

// Compact mip pyramid for secondary rays. A ray footprint is normally much
// larger than a raster pixel. Keep alpha as well: a twig is not a solid quad.
struct RayTiles11 {
 static constexpr UINT dim=256,levels=5;
 struct Level {vector<u8> data;};
 vector<Level> subresources;
 u32 count()const{return u32(subresources.size()/levels);}
 u32 add(const Archive7::Pixels& src,bool linearData=false){
  u32 slice=count();
  for(u32 level=0;level<levels;level++){
   const u32 dst=dim>>level;
   auto& bytes=subresources.emplace_back().data;bytes.resize(dst*dst*4);
   u32 w=level?dst*2:src.w,h=level?dst*2:src.h;
   const u8* in=level?subresources[subresources.size()-2].data.data():src.rgba.data();
   for(u32 y=0;y<dst;y++)for(u32 x=0;x<dst;x++){
    u32 x0=x*w/dst,x1=std::max(x0+1,(x+1)*w/dst),y0=y*h/dst,y1=std::max(y0+1,(y+1)*h/dst);
    u32 sum[4]{};
    for(u32 iy=y0;iy<y1;iy++)for(u32 ix=x0;ix<x1;ix++){
     const u8* p=in+(iy*w+ix)*4;
     for(int c=0;c<3;c++)sum[c]+=linearData?u32(p[c]):u32(p[c])*p[c];
     sum[3]+=p[3];
    }
    float inv=1.f/((x1-x0)*(y1-y0));
    auto p=bytes.data()+(y*dst+x)*4;
    for(int c=0;c<3;c++)p[c]=u8((linearData?sum[c]*inv:std::sqrt(sum[c]*inv))+.5f);
    p[3]=u8(sum[3]*inv+.5f);
   }
  }
  return slice;
 }
};
struct Finish11 {
 // uvScale converts the author's metre-based UV charts to the physical repeat
 // of the new scan. Gain modifies *variation*, not the artist's average tint.
 const char* key=nullptr;float uvScale=1,gain=0,bump=0;int kind=0;
};
inline Finish11 finishFor11(const Material7& m){
 using S=std::string_view;S id=m.material,map=m.albedo;
 auto one=[&](std::initializer_list<S> keys){return std::find(keys.begin(),keys.end(),id)!=keys.end();};
 if(one({"pencilWood11"}))return {"oak_veneer_01",3.62f,.78f,.14f,5};
 if(id=="schoolTube")return {"Metal032",1.77f,.235f,.142f,6};
 if(id=="seatBlue")return {"Plastic006",1.72f,.068f,.103f,8};
 if(id=="lineTurf")return {"Grass005",1.30f,.454f,.441f,13};
 if(id=="castReturn")return {"white_plaster_02",1.f,.51f,.27f,1};
 if(id=="noticePaper11")return {"Paper001",1.14f,.61f,.15f,1};
 if(id=="gateLegend")return {"Plastic006",2.22f,.11f,.09f,16};
 if(one({"yellowDoor","lockerGrey","lockerSeam","lockerSide","binGray"}))
  return {"Metal032",1.32f,.183f,.16f,6};
 if(one({"deskCover","deskHem","deskPipe"}))return {"rough_linen",.744f,.693f,.268f,4};
 if(id=="windowSeal"||id=="keySlot11")return {"rubberized_track",1.45f,.32f,.175f,1};
 if(id=="cityKerb")return {"smooth_concrete_floor",.97f,.65f,.33f,1};
 if(one({"lanePaint","concreteCurb","laneAmber","schoolPaint","schoolBox"}))return {"clean_asphalt",1.21f,.71f,.34f,12};
 if(id=="cityMast"||id=="streetCase")return {"Metal032",1.3f,.35f,.22f,6};
 if(one({"pencil","classInk","pencilLead11","pencilEraser11","vesselSeal","vesselLid","vesselMint","vesselIndigo","vesselIvory","seat"}))return {"Plastic006",2.22f,.087f,.121f,8};
 if(one({"binding11","bookRule11","edgeInk11"}))return {"Paper001",4.32f,.66f,.19f,1};
 if(one({"botany11","roseVinca11","ivoryVinca11","coralVinca11"}))return {"periwinkle_plant",1,-1,.41f,9};
 if(id=="leafSpray11")return {"tree_small_02_leaves",1,-1,.45f,9};
 if(m.has(LEAF|NET|WATER|SCREEN|2097152u)||m.is("clockLight")||m.is("sc8Letter")||m.emission>1.25f)return {};
 if(m.has(GLASS))return {"Fingerprints001",.82f,.026f,.012f,7};
 if(map=="turf.jpg")return {"Grass005",1.30f,1.04f,.63f,3};
 if(m.has(LAWN)&&!one({"green1","green2","green3","green4","green5"}))
  return {"Grass004",map.empty()?.38f:1.12f,1.03f,.54f,2};
 if(id=="pedicel11")return {"chinese_hackberry_bark",.77f,.25f,.16f,1};
 if(id=="soil"||id=="stemSoil"||id=="mulch")return {"farm_soil",map.empty()?1.34f:1.95f,1.02f,.65f,1};
 if(one({"potClay","potDark","terracotta11","bisque11"}))return {"clay_plaster",2.35f,.73f,.24f,1};
 if(id=="bagPull"||id=="bagTape")return {"Plastic006",3.7f,.39f,.23f,8};
 if(id=="schoolBag"||id=="schoolBagB"||(id.substr(0,3)=="bag"&&id!="bagZip"))
  return {"rough_linen",m.albedo[0]?.89f:1.53f,1.09f,.48f,4};
 if(one({"desk","bottle","tray","trim"}))return {"Plastic006",2.55f,.093f,.13f,8};
 if(id=="sheet"&&m.pref("CL8H"))return {"Paper001",2.15f,.72f,.14f,1};
 if(map=="epdm.jpg"||id=="rubber")return {"rubberized_track",map.empty()?1.52f:1.12f,1.08f,.54f,1};
 if(map=="blacktop.jpg")return {"clean_asphalt",1.37f,1.18f,.62f,11};
 if(map=="pavers.jpg")return {"concrete_pavement",1.35f,.92f,.54f,1};
 if(id=="vinyl"||id=="vinylB")return {"terrazzo_tiles",1.77f,.42f,.17f,1};
 if(map=="tile.jpg"||id=="lo8Polish")return {"terrazzo_tiles",id=="lo8Polish"?1.48f:1.28f,.52f,.18f,1};
 if(map=="stone.jpg"||id=="g8Stone")return {"grey_tiles",map.empty()?.45f:1.48f,1.02f,.54f,1};
 if(map=="granite.jpg")return {"granite_tile_03",.54f,.89f,.36f,1};
 if(map=="panel.jpg"&&!m.has(INTERIOR8))return {"concrete_tile_facade",1.09f,.36f,.18f,1};
 if(map=="plaster.jpg"&&one({"concrete","base","grey","rim","soffit","archSoffit","archReveal","cement","artCast"}))
  return {"smooth_concrete_floor",1.05f,.38f,.28f,1};
 if(map=="render.jpg"||map=="plaster.jpg"||map=="panel.jpg"||one({"g8Wall","courtWall","b8White","venuePanel","joint","dnShell","concreteCurb"}))
  return {"white_plaster_02",map.empty()?.42f:1.34f,m.has(INTERIOR8)?.182f:.315f,.14f,1};
 if(map=="oak.jpg"||id=="shelfSeat"||id=="standStep")return {"oak_veneer_01",map.empty()?.69f:1.13f,.97f,.38f,5};
 if(map=="maple.jpg"||id=="courtSeam")return {"wood_floor",map.empty()?.5f:1.23f,.73f,.24f,5};
 if(map=="bark.jpg"||id=="twig")return {"chinese_hackberry_bark",map.empty()?.95f:1.51f,1.f,.73f,1};
 if(map=="linen.jpg"||one({"wrDrape","netCotton","felt","baffle","padInk","padIce","bhPad"}))return {"rough_linen",map.empty()?2.4f:.83f,1.04f,.49f,4};
 if(m.metal>.15f||one({"archFrame","sash","stile","venueSteel","venueTrim","venueMullion","rafter","trimWhite","poolDrain","b8Silver","barMetal","g8Nose","lockerSeam","lockerSide","schoolTube","lo8Steel","silver","steel","schoolMetal","aluminium","graphite","dark","lampFrame","skirt","gymSlot","frameGray","archRail","iron","ceilingFan"}))
  return {"Metal032",1.57f,1.17f,.46f,6};
 if(one({"sheet","paper","rosePaper","vellum","chalkPad","bookNavy","bookBurgundy","ochre","peach","sage","mint"}))
  return {"Paper001",2.01f,1.12f,.27f,1};
 // Preserve specialist authored maps (mosaics, chalk, city windows, etc.).
 if(!map.empty()&&map!="satin.jpg")return {};
 if(m.has(CITY7))return {"white_plaster_02",.11f,.55f,.18f,1};
 if(m.has(PAINT))return {"rubberized_track",1.04f,.42f,.18f,1};
 return {"Plastic006",1.63f,.19f,.36f,8};
}
// Read diffuser dimensions and clear apertures from the teaching template.
// Clones have their own world transform, never a second set of measurements.
struct RoomEmitters11 {
 struct Rect {V4 center,half;};
 std::array<Rect,14> rects{};
 bool lamps=false,windows=false;
 void collect(const Material7& m,const GPUVertex7* v){
  if(!m.pref("CL8H"))return;
  bool window=m.is("day")&&m.has(GLASS);
  if(!window&&!(m.is("light")&&m.has(LIT)))return;
  u32 count=window?3:11,stride=window?4:24;
  if(m.nv!=count*stride)return;
  for(u32 i=0;i<count;i++){
   Bounds7 b;for(u32 j=0;j<stride;j++)b.add(v[i*stride+j].p);
   V3 h=b.halfs(),mid=b.center();
   float area=4*h.x*(window?h.y:h.z);
   if(area<.04f||area>10)return;
   // Sample just in front of the emitting face. Avoid intersecting the
   // fixture's top cap or a glass pane at the very end of a shadow ray.
   if(window)mid.z=b.mx.z+.018f;else mid.y=b.mn.y-.008f;
   rects[i+(window?11:0)]={{mid,area},{h,window?1.f:0.f}};
  }
  if(window)windows=true;else lamps=true;
 }
 bool ready()const{return lamps&&windows;}
};
struct SurfaceBank11 {
 RoomEmitters11 room;
 InteriorGrid11 venues;
 struct Page {SR7 base,norm;V3 inverseMean{1};u32 rayLayer=0;};
 fs::path dir;
 std::unordered_map<string,Page> pages;
 std::unordered_map<string,SR7> normals;
 std::unordered_set<string> profiles,originalFlat,upgraded,unmapped;
 SkyRadiance11 sky; RayTiles11 rays,details;
 u32 jacketLayer=0,pantsLayer=0;
 bool enhanced=false,wantRays=false;
 static vector<u8> read(const fs::path& p){
  std::ifstream f(p,std::ios::binary|std::ios::ate);auto n=f.tellg();
  if(!f||n<24||n>32*1024*1024)throw std::runtime_error("Missing/invalid PBR map: "+p.filename().u8string());
  vector<u8> bytes(static_cast<size_t>(n));f.seekg(0);read7(f,bytes.data(),bytes.size());return bytes;
 }
 void start(GPU7& gpu,const fs::path& directory,bool dxr){
  dir=directory;wantRays=dxr;enhanced=fs::is_directory(dir);
  if(wantRays){rays.add({1,1,{255,255,255,255}});details.add({1,1,{128,128,255,128}},true);}
  if(!enhanced){std::cout<<"No surfaces/ pack: using legacy GXP charts\n";return;}
  try{sky.load(gpu.dev.Get(),gpu.ctx.Get(),dir/"kloofendal_48d_partly_cloudy_puresky_2k.hdr");}
  catch(const std::exception& error){std::cout<<"Analytic sky fallback: "<<error.what()<<"\n";}
 }
 // Discard atlas gutters OUTSIDE the vendor mesh. The JPEG opacity image
 // contains dilation into adjacent UV islands for filtered 3D leaves; a
 // rectangular branchlet must not expose those unrelated strips or texels.
 static void restrictLeafIsland(Archive7::Pixels& alpha){
  #include "botany_uv.inc"
  if(alpha.w!=1024||alpha.h!=1024)throw std::runtime_error("Leaf UV chart mismatch");
  vector<u8> covered(1024*1024);
  for(const auto& face:leafTriangles){
   V2 p[3];
   for(int k=0;k<3;k++)p[k]={leafUV[face[k]][0]/16.f,leafUV[face[k]][1]/16.f};
   int top=int(std::min({p[0].y,p[1].y,p[2].y})),bottom=int(std::max({p[0].y,p[1].y,p[2].y}));
   int left=int(std::min({p[0].x,p[1].x,p[2].x})),right=int(std::max({p[0].x,p[1].x,p[2].x}));
   for(int y=top;y<=bottom;++y)for(int x=left;x<=right;++x){
    bool plus=false,minus=false;
    for(int i=0;i<3;++i){
     auto a=p[i],b=p[(i+1)%3];
     float d=(b.x-a.x)*(y+.5f-a.y)-(b.y-a.y)*(x+.5f-a.x);
     plus|=d>.001f;minus|=d<-.001f;
    }
    if(!(plus&&minus))covered[y*1024+x]=1;
   }
  }
  for(size_t i=0;i<covered.size();++i)if(!covered[i])alpha.rgba[4*i]=0;
 }
 Page scan(GPU7& gpu,const string& id){
  bool ambient=id[0]>='A'&&id[0]<='Z';
  auto load=[&](string suffix){
   string name=id+suffix+".jpg";
   return gpu.files.pixels(name,read(dir/name));
  };
  auto color=load(ambient?"_1K-JPG_Color":"_diff_1k");
  auto normal=load(ambient?"_1K-JPG_NormalDX":"_nor_dx_1k");
  auto arm=load(ambient?"_1K-JPG_Roughness":"_arm_1k");
  Archive7::Pixels ao,alpha;
  if(id=="periwinkle_plant")alpha=load("_opacity_1k");
  if(id=="tree_small_02_leaves"){alpha=load("_alpha_1k");restrictLeafIsland(alpha);}
  if(ambient&&id.compare(0,5,"Grass")==0)ao=load("_1K-JPG_AmbientOcclusion");
  auto checkSize=[&](const Archive7::Pixels& p){
   if(p.w!=color.w||p.h!=color.h)throw std::runtime_error("Mismatched PBR channels: "+id);
  };
  checkSize(normal);checkSize(arm);if(ao.w)checkSize(ao);if(alpha.w)checkSize(alpha);
  static const auto linear=[](){
   std::array<double,256> a{};
   for(int k=0;k<256;k++){double x=k/255.;a[k]=x<=.04045?x/12.92:std::pow((x+.055)/1.055,2.4);}
   return a;
  }();
  double sums[4]{};size_t size=color.rgba.size();
  for(size_t i=0;i<size;i+=4){
   for(int c=0;c<3;c++)sums[c]+=linear[color.rgba[i+c]];
   sums[3]+=arm.rgba[i+1];
  }
  Page p;
  for(int c=0;c<3;c++)p.inverseMean[c]=float((size/4)/std::max(1.,sums[c]));
  // XY DirectX normals, occlusion in B and centred roughness in A. The
  // underlying finish sets the mean; scratches and pores vary it locally.
  int mid=int(sums[3]/(size/4)+.5);
  for(size_t i=0;i<size;i+=4){
   if(alpha.w)color.rgba[i+3]=alpha.rgba[i];
   normal.rgba[i+2]=ambient?(ao.w?ao.rgba[i]:255):arm.rgba[i];
   normal.rgba[i+3]=u8(std::clamp(128+2*(int(arm.rgba[i+1])-mid),0,255));
  }
  p.base=gpu.files.uploadPixels(gpu.dev.Get(),gpu.ctx.Get(),color,true);
  p.norm=gpu.files.uploadPixels(gpu.dev.Get(),gpu.ctx.Get(),normal,false);
  if(wantRays)p.rayLayer=rays.add(color)|(details.add(normal,true)<<8);
  profiles.insert(id);return p;
 }
 void apply(GPU7& gpu,Material7& m,GPUVertex7* v,SR7& base,SR7& normal,V4& scanInfo,int& kind,u32& layer){
  room.collect(m,v);
  // Rigid sky-blue polypropylene and periwinkle woven covers are
  // separate finishes, not two copies of the same blue fabric.
  if(m.pref("CL8H · 08")){
   if(m.is("seatBlue")){m.color={.138f,.391f,.66f};m.rough=.352f;}
   if(m.is("desk")){m.color={.112f,.371f,.689f};m.rough=.291f;m.spec=.482f;}
  }
  if(m.has(CITY7)&&std::strncmp(m.albedo,"wall",4)==0)m.flags|=8388608u; // residential window charts
  if(!m.albedo[0])originalFlat.insert(m.material);
  if(enhanced&&(m.is("slateArt11")||m.is("chalkGreen"))){
   // Keep pigment, chalk residue, roughness and normal information in
   // both the primary BRDF and its image in mirrors and traced surfaces.
   bool mural=m.is("slateArt11");
   const string key=mural?"changan_chalk.jpg":"chalk.jpg";
   auto& board=pages[key+"#slate"];
   if(!board.base){
    auto rgb=gpu.files.pixels(key,mural?read(dir/"changan_chalk.jpg"):gpu.files.read(key));
    auto bump=gpu.files.pixels("chalk_n.jpg",gpu.files.read("chalk_n.jpg"));
    for(size_t i=0;i<bump.rgba.size();i+=4){
     int grit=int(bump.rgba[i])-127;
     bump.rgba[i+2]=255;bump.rgba[i+3]=u8(std::clamp(128+grit*4,0,255));
    }
    board.base=gpu.files.uploadPixels(gpu.dev.Get(),gpu.ctx.Get(),rgb,true);
    board.norm=gpu.files.uploadPixels(gpu.dev.Get(),gpu.ctx.Get(),bump,false);
    if(wantRays)board.rayLayer=rays.add(rgb)|(details.add(bump,true)<<8);
    if(mural)std::cout<<"Classroom mural: original chalk panorama "<<rgb.w<<"x"<<rgb.h<<", 8 writing faces\n";
   }
   m.color=mural?V3(.94f,.944f,.911f):V3(.022f,.114f,.083f);
   m.nscale=mural?.192f:.415f;m.rough=mural?.437f:.341f;m.spec=.46f;
   base=board.base;normal=board.norm;kind=mural?15:14;
   layer=board.rayLayer|(u32(255*m.nscale+.5f)<<16)|(u32(kind)<<24);
   scanInfo={1,1,1,-1};upgraded.insert(m.material);return;
  }
  if(enhanced&&(m.is("coverPrint11")||m.is("spinePrint11")||m.is("kioskPrint11")||m.is("noticePrint11"))){
   // Original printed art, modulated by the scanned paper microstructure.
   // Preserve the print UVs and use the identical page for secondary rays.
   auto& paper=pages["Paper001"];
   bool notice=m.is("noticePrint11");
   string printName=notice?"campus_notices.jpg":"campus_print.jpg";
   auto& print=pages[printName];
   try{
    if(!paper.base)paper=scan(gpu,"Paper001");
    if(!print.base){
     auto pixels=gpu.files.pixels(printName,read(dir/printName));
     print.base=gpu.files.uploadPixels(gpu.dev.Get(),gpu.ctx.Get(),pixels,true);
     if(wantRays)print.rayLayer=rays.add(pixels);
     if(notice)std::cout<<"Printed notices: 12 classroom sheets, 4 headers, 15 notes and 1 timetable\n";
     else std::cout<<"Printed artwork: 32 library spines + 6 notebook jackets + 6 reading covers + 3 terminals\n";
    }
    base=print.base;normal=paper.norm;kind=10;m.nscale=.162f;
    layer=print.rayLayer|(paper.rayLayer&0xff00u)|(41u<<16)|(10u<<24);
    scanInfo={1,1,1,-1};upgraded.insert(m.material);return;
   }catch(const std::exception& e){std::cout<<"Printed paper fallback: "<<e.what()<<"\n";}
  }
  Finish11 f=enhanced?finishFor11(m):Finish11{};
  if(f.key){
   string key=f.key;auto [it,fresh]=pages.try_emplace(key);Page& p=it->second;
   if(fresh){
    try{p=scan(gpu,key);}catch(const std::exception& e){std::cout<<"GXP fallback: "<<e.what()<<"\n";}
   }
   if(p.base){
    base=p.base;normal=p.norm;kind=f.kind;
    layer=p.rayLayer|(u32(limit7(f.bump)*255+.5f)<<16)|(u32(kind)<<24);
    scanInfo={p.inverseMean,f.gain};m.nscale=f.bump;
    // Re-use the chart orientation (including rotated gym, pool and stands).
    for(u32 k=0;f.uvScale!=1.f&&k<m.nv;k++){
     v[k].uv.x*=f.uvScale;v[k].uv.y=(v[k].uv.y-1)*f.uvScale+1;
    }
    upgraded.insert(m.material);return;
   }
  }
  base=normal=gpu.white;
  if(m.albedo[0]){
   auto& p=pages[m.albedo];
   if(!p.base){
    auto bitmap=gpu.files.pixels(m.albedo,gpu.files.read(m.albedo));
    p.base=gpu.files.uploadPixels(gpu.dev.Get(),gpu.ctx.Get(),bitmap,true);
    if(wantRays)p.rayLayer=rays.add(bitmap);
   }
   base=p.base;layer=p.rayLayer;
  }else if(!m.has(LIT|WATER|2097152u))unmapped.insert(m.material);
  if(m.normal[0]){
   auto& texture=normals[m.normal];
   if(!texture)texture=gpu.files.texture(gpu.dev.Get(),gpu.ctx.Get(),m.normal,false,true);
   normal=texture;
  }
 }
 void report()const{
  int count=0;for(const auto& id:originalFlat)count+=int(upgraded.count(id));
  if(room.ready())std::cout<<"Measured classroom lights: 11 LED panels and 3 glazed bays x 8 rooms\n";
  std::cout<<"Surface library: "<<profiles.size()<<" PBR sets, "<<upgraded.size()<<" material IDs, "
           <<count<<"/"<<originalFlat.size()<<" formerly flat IDs upgraded, "<<unmapped.size()
           <<" unmapped non-emissive solids, "<<rays.count()<<" DXR colour, "<<details.count()<<" DXR detail layers\n";
 }
};
