#pragma once
#include "../build/shader7.inc"
using SR7=ComPtr<ID3D11ShaderResourceView>;
using RT7=ComPtr<ID3D11RenderTargetView>;
using Tex7=ComPtr<ID3D11Texture2D>;
using DS7=ComPtr<ID3D11DepthStencilView>;
using Buf7=ComPtr<ID3D11Buffer>;
using VS7=ComPtr<ID3D11VertexShader>;
using PS7=ComPtr<ID3D11PixelShader>;
inline void check7(HRESULT h,const char* error){
 if(FAILED(h)){std::ostringstream s;s<<error<<" (0x"<<std::hex<<u32(h)<<")";throw std::runtime_error(s.str());}
}
inline string utf7(const std::wstring&w){
 if(w.empty())return {};int n=WideCharToMultiByte(CP_UTF8,0,w.c_str(),int(w.size()),nullptr,0,nullptr,nullptr);string s(n,0);
 WideCharToMultiByte(CP_UTF8,0,w.c_str(),int(w.size()),s.data(),n,nullptr,nullptr);return s;
}
#include "frame_budget.hpp"
struct Buffer7 {Tex7 tex,zTex;RT7 color;SR7 srv;DS7 depth;};
struct GPU7{
 Budget9 budget;
 bool eligible=false;
 ComPtr<ID3D11Device> dev;ComPtr<ID3D11DeviceContext> ctx;ComPtr<IDXGISwapChain> swap;
 ComPtr<ID3D11InputLayout> layout;
 VS7 bladesVS,flatVS,worldVS,shadowVS,movingVS,coverVS,weatherVS;PS7 bladesPS,skyPS,worldPS,bouncePS,shadowPS,finishPS,contactPS,weatherPS,temporalPS,meterPS;
 PS7 scatterPS;
 Buffer7 outdoorViews[5],moving,contactLight,cover,filmHistory[2],meterHistory[2],highlight;
 u32 filmFrames=0;
 ComPtr<ID3D11RasterizerState> raster,sunRaster;
 ComPtr<ID3D11DepthStencilState> zWrite,zRead,zSun,zOff;
 ComPtr<ID3D11BlendState> translucent,coverage;
 ComPtr<ID3D11SamplerState> textile,clamp,compare,panorama;
 Archive7 files;
 Buffer7 frame,hdr,resolved,mirror,shadow,skyline,cubemap,overlay,opaque;
 RT7 cubeFaces[6];
 SR7 white;
 const DXGI_FORMAT fp=DXGI_FORMAT_R16G16B16A16_FLOAT;
 u32 W=0,H=0,backW=0,backH=0,iw=0,ih=0,aa=2,shadowDim=4096,mirrorW=0,mirrorH=0;
 static constexpr u32 coverDim=2048;
 static constexpr u32 cubeDim=256,uiW=1920,uiH=1080;
 string gpuName;size_t dedicated=0;
 void initDevice(HWND hw,u32 w,u32 h){
  ComPtr<IDXGIFactory1> factory;check7(CreateDXGIFactory1(IID_PPV_ARGS(factory.GetAddressOf())),"DXGI factory");
  ComPtr<IDXGIAdapter1> best;SIZE_T mem=0;
  for(UINT n=0;;n++){
   ComPtr<IDXGIAdapter1> a;HRESULT r=factory->EnumAdapters1(n,a.GetAddressOf());if(r==DXGI_ERROR_NOT_FOUND)break;if(FAILED(r))break;
   DXGI_ADAPTER_DESC1 desc{};a->GetDesc1(&desc);
   if(desc.Flags&DXGI_ADAPTER_FLAG_SOFTWARE)continue;
   if(!best||desc.DedicatedVideoMemory>mem){mem=desc.DedicatedVideoMemory;best=a;}
  }
  D3D_FEATURE_LEVEL fl=D3D_FEATURE_LEVEL_11_0,actual;
  auto create=[&](IDXGIAdapter* a){
   return D3D11CreateDevice(a,a?D3D_DRIVER_TYPE_UNKNOWN:D3D_DRIVER_TYPE_HARDWARE,nullptr,D3D11_CREATE_DEVICE_BGRA_SUPPORT,&fl,1,D3D11_SDK_VERSION,dev.ReleaseAndGetAddressOf(),&actual,ctx.ReleaseAndGetAddressOf());};
  if(FAILED(create(best.Get())))check7(create(nullptr),"Direct3D 11 hardware device");
  ComPtr<IDXGIDevice> gd;check7(dev.As(&gd),"DXGI device");ComPtr<IDXGIAdapter> ad;gd->GetAdapter(ad.GetAddressOf());
  DXGI_ADAPTER_DESC desc{};ad->GetDesc(&desc);gpuName=utf7(desc.Description);dedicated=desc.DedicatedVideoMemory;
  budget.init(dev.Get(),ad.Get());
  if(dedicated<3000000000ull||(budget.quota&&budget.quota<2400)){aa=1;shadowDim=2048;}
  eligible=dedicated>=3650ull*1024*1024&&(!budget.quota||budget.quota>=2450);
  ComPtr<IDXGIDevice1> latency;
  if(SUCCEEDED(gd.As(&latency)))latency->SetMaximumFrameLatency(1);
  UINT quality=0;
  while(aa>1){dev->CheckMultisampleQualityLevels(fp,aa,&quality);if(quality>0){dev->CheckMultisampleQualityLevels(DXGI_FORMAT_D32_FLOAT,aa,&quality);if(quality>0)break;}aa/=2;}
  DXGI_SWAP_CHAIN_DESC sc{};sc.BufferDesc.Width=w;sc.BufferDesc.Height=h;sc.BufferDesc.Format=DXGI_FORMAT_R8G8B8A8_UNORM;
  sc.SampleDesc.Count=1;sc.BufferUsage=DXGI_USAGE_RENDER_TARGET_OUTPUT;sc.BufferCount=2;sc.OutputWindow=hw;sc.Windowed=TRUE;sc.SwapEffect=DXGI_SWAP_EFFECT_FLIP_DISCARD;
  HRESULT hr=factory->CreateSwapChain(dev.Get(),&sc,swap.GetAddressOf());
  if(FAILED(hr)){sc.SwapEffect=DXGI_SWAP_EFFECT_DISCARD;check7(factory->CreateSwapChain(dev.Get(),&sc,swap.ReleaseAndGetAddressOf()),"Create screen surface");}
  factory->MakeWindowAssociation(hw,DXGI_MWA_NO_ALT_ENTER);
  std::cout<<"D3D11: "<<gpuName<<" | video RAM "<<(dedicated>>20)<<" MiB, MSAA x"<<aa<<", shadow "<<shadowDim<<"\n";
 }
 void makeStates(){
  #define DXVS(name) check7(dev->CreateVertexShader(shaders7::name,sizeof(shaders7::name),nullptr,name.GetAddressOf()),#name)
  #define DXPS(name) check7(dev->CreatePixelShader(shaders7::name,sizeof(shaders7::name),nullptr,name.GetAddressOf()),#name)
  DXVS(bladesVS);DXPS(bladesPS);DXVS(coverVS);DXVS(weatherVS);DXPS(weatherPS);DXVS(movingVS);DXPS(contactPS);DXVS(flatVS);DXVS(worldVS);DXVS(shadowVS);DXPS(worldPS);DXPS(bouncePS);DXPS(shadowPS);DXPS(skyPS);DXPS(temporalPS);DXPS(meterPS);DXPS(finishPS);
  DXPS(scatterPS);
  #undef DXVS
  #undef DXPS
  D3D11_INPUT_ELEMENT_DESC element[]={{"POSITION",0,DXGI_FORMAT_R32G32B32_FLOAT,0,0,D3D11_INPUT_PER_VERTEX_DATA,0},
   {"NORMAL",0,DXGI_FORMAT_R32G32B32_FLOAT,0,12,D3D11_INPUT_PER_VERTEX_DATA,0},
   {"TEXCOORD",0,DXGI_FORMAT_R32G32_FLOAT,0,24,D3D11_INPUT_PER_VERTEX_DATA,0},
   {"TEXCOORD",1,DXGI_FORMAT_R32G32_FLOAT,0,32,D3D11_INPUT_PER_VERTEX_DATA,0}};
  check7(dev->CreateInputLayout(element,4,shaders7::worldVS,sizeof(shaders7::worldVS),layout.GetAddressOf()),"Input format");
  D3D11_RASTERIZER_DESC rs{};rs.FillMode=D3D11_FILL_SOLID;rs.CullMode=D3D11_CULL_NONE;rs.MultisampleEnable=TRUE;rs.DepthClipEnable=TRUE;
  check7(dev->CreateRasterizerState(&rs,raster.GetAddressOf()),"Multisample rasterizer");
  rs.MultisampleEnable=FALSE;rs.DepthBias=1;rs.SlopeScaledDepthBias=1.09;rs.DepthBiasClamp=.00082f;
  check7(dev->CreateRasterizerState(&rs,sunRaster.GetAddressOf()),"Light rasterizer");
  D3D11_DEPTH_STENCIL_DESC z{};z.DepthEnable=TRUE;z.DepthWriteMask=D3D11_DEPTH_WRITE_MASK_ALL;z.DepthFunc=D3D11_COMPARISON_GREATER_EQUAL;
  check7(dev->CreateDepthStencilState(&z,zWrite.GetAddressOf()),"Depth test");z.DepthWriteMask=D3D11_DEPTH_WRITE_MASK_ZERO;
  check7(dev->CreateDepthStencilState(&z,zRead.GetAddressOf()),"Transparent depth test");z.DepthEnable=FALSE;
  check7(dev->CreateDepthStencilState(&z,zOff.GetAddressOf()),"Screen state");z.DepthEnable=TRUE;z.DepthWriteMask=D3D11_DEPTH_WRITE_MASK_ALL;z.DepthFunc=D3D11_COMPARISON_LESS;
  check7(dev->CreateDepthStencilState(&z,zSun.GetAddressOf()),"Sunlight test");
  D3D11_BLEND_DESC b{};auto& t=b.RenderTarget[0];t.RenderTargetWriteMask=D3D11_COLOR_WRITE_ENABLE_ALL;
  b.AlphaToCoverageEnable=TRUE;check7(dev->CreateBlendState(&b,coverage.GetAddressOf()),"Cutout state");
  b.AlphaToCoverageEnable=FALSE;t.BlendEnable=TRUE;t.SrcBlend=D3D11_BLEND_SRC_ALPHA;t.DestBlend=D3D11_BLEND_INV_SRC_ALPHA;t.BlendOp=D3D11_BLEND_OP_ADD;
  t.SrcBlendAlpha=D3D11_BLEND_ONE;t.DestBlendAlpha=D3D11_BLEND_INV_SRC_ALPHA;t.BlendOpAlpha=D3D11_BLEND_OP_ADD;
  check7(dev->CreateBlendState(&b,translucent.GetAddressOf()),"Glass blend");
  D3D11_SAMPLER_DESC sm{};sm.Filter=D3D11_FILTER_ANISOTROPIC;sm.MaxAnisotropy=8;sm.MaxLOD=D3D11_FLOAT32_MAX;
  sm.AddressU=sm.AddressV=sm.AddressW=D3D11_TEXTURE_ADDRESS_WRAP;sm.ComparisonFunc=D3D11_COMPARISON_NEVER;
  check7(dev->CreateSamplerState(&sm,textile.GetAddressOf()),"Anisotropic sampler");
  sm.Filter=D3D11_FILTER_MIN_MAG_MIP_LINEAR;sm.AddressU=sm.AddressV=sm.AddressW=D3D11_TEXTURE_ADDRESS_CLAMP;
  check7(dev->CreateSamplerState(&sm,clamp.GetAddressOf()),"Bilinear sampler");
  sm.AddressU=D3D11_TEXTURE_ADDRESS_WRAP;
  check7(dev->CreateSamplerState(&sm,panorama.GetAddressOf()),"Sky sampler");
  sm.AddressU=D3D11_TEXTURE_ADDRESS_CLAMP;
  sm.Filter=D3D11_FILTER_COMPARISON_MIN_MAG_LINEAR_MIP_POINT;sm.ComparisonFunc=D3D11_COMPARISON_LESS_EQUAL;
  check7(dev->CreateSamplerState(&sm,compare.GetAddressOf()),"Shadow sampler");
 }
 Buf7 newBuffer(UINT size,UINT bind,const void*p=nullptr,bool dynamic=false){
  D3D11_BUFFER_DESC desc{};desc.ByteWidth=size;desc.BindFlags=bind;
  desc.Usage=dynamic?D3D11_USAGE_DYNAMIC:(p?D3D11_USAGE_IMMUTABLE:D3D11_USAGE_DEFAULT);
  if(dynamic)desc.CPUAccessFlags=D3D11_CPU_ACCESS_WRITE;
  D3D11_SUBRESOURCE_DATA in{};in.pSysMem=p;Buf7 b;check7(dev->CreateBuffer(&desc,p?&in:nullptr,b.GetAddressOf()),"Allocate GPU buffer");return b;
 }
 void update(Buf7 &b,const void* data,size_t n){
  D3D11_MAPPED_SUBRESOURCE m{};check7(ctx->Map(b.Get(),0,D3D11_MAP_WRITE_DISCARD,0,&m),"Map dynamic data");
  std::memcpy(m.pData,data,n);ctx->Unmap(b.Get(),0);
 }
 void makeDepth(Buffer7& b,u32 w,u32 h,u32 sample=1,bool sampled=false){
  D3D11_TEXTURE2D_DESC d{};d.Width=w;d.Height=h;d.ArraySize=1;d.MipLevels=1;d.Format=sampled?DXGI_FORMAT_R32_TYPELESS:DXGI_FORMAT_D32_FLOAT;
  d.SampleDesc.Count=sample;d.BindFlags=D3D11_BIND_DEPTH_STENCIL|(sampled?D3D11_BIND_SHADER_RESOURCE:0);
  Tex7 dep;check7(dev->CreateTexture2D(&d,nullptr,dep.GetAddressOf()),"Depth texture");
  b.zTex=dep;
  D3D11_DEPTH_STENCIL_VIEW_DESC ds{};ds.Format=DXGI_FORMAT_D32_FLOAT;ds.ViewDimension=sample>1?D3D11_DSV_DIMENSION_TEXTURE2DMS:D3D11_DSV_DIMENSION_TEXTURE2D;
  check7(dev->CreateDepthStencilView(dep.Get(),&ds,b.depth.ReleaseAndGetAddressOf()),"Depth view");
  if(sampled){D3D11_SHADER_RESOURCE_VIEW_DESC s{};s.Format=DXGI_FORMAT_R32_FLOAT;s.ViewDimension=sample>1?D3D11_SRV_DIMENSION_TEXTURE2DMS:D3D11_SRV_DIMENSION_TEXTURE2D;if(sample==1)s.Texture2D.MipLevels=1;
   check7(dev->CreateShaderResourceView(dep.Get(),&s,b.srv.GetAddressOf()),"Readable depth");}
 }
 void makeTarget(Buffer7& b,u32 w,u32 h,u32 sample=1,bool mips=false,bool cube=false,u32 levels=0){
  D3D11_TEXTURE2D_DESC d{};d.Width=w;d.Height=h;d.ArraySize=cube?6:1;d.MipLevels=mips?levels:1;d.Format=fp;
  d.SampleDesc.Count=sample;d.BindFlags=D3D11_BIND_RENDER_TARGET|(mips?D3D11_BIND_SHADER_RESOURCE:0);
  d.MiscFlags=(mips?D3D11_RESOURCE_MISC_GENERATE_MIPS:0)|(cube?D3D11_RESOURCE_MISC_TEXTURECUBE:0);
  check7(dev->CreateTexture2D(&d,nullptr,b.tex.ReleaseAndGetAddressOf()),"Linear colour buffer");
  if(cube){
   for(u32 i=0;i<6;i++){
    D3D11_RENDER_TARGET_VIEW_DESC t{};t.Format=d.Format;t.ViewDimension=D3D11_RTV_DIMENSION_TEXTURE2DARRAY;t.Texture2DArray={0,i,1};
    check7(dev->CreateRenderTargetView(b.tex.Get(),&t,cubeFaces[i].ReleaseAndGetAddressOf()),"Probe face");
   }
  }else check7(dev->CreateRenderTargetView(b.tex.Get(),nullptr,b.color.ReleaseAndGetAddressOf()),"Scene view");
  if(mips)check7(dev->CreateShaderResourceView(b.tex.Get(),nullptr,b.srv.ReleaseAndGetAddressOf()),"Scene texture");
 }
 void makeFixed(){
  for(auto& meter:meterHistory)makeTarget(meter,1,1,1,true);
  makeDepth(cover,coverDim,coverDim,1,true);makeDepth(shadow,shadowDim,shadowDim,1,true);makeDepth(moving,768,768,1,true);
  makeDepth(skyline,shadowDim/2,shadowDim/2,1,true);
  makeTarget(cubemap,cubeDim,cubeDim,1,true,true);makeDepth(cubemap,cubeDim,cubeDim);
  D3D11_TEXTURE2D_DESC desc{};cubemap.tex->GetDesc(&desc);
  for(auto& probe:outdoorViews){
   check7(dev->CreateTexture2D(&desc,nullptr,probe.tex.GetAddressOf()),"Reflection storage");
   check7(dev->CreateShaderResourceView(probe.tex.Get(),nullptr,probe.srv.GetAddressOf()),"Reflection sample view");
  }
  D3D11_TEXTURE2D_DESC d{};d.Width=uiW;d.Height=uiH;d.MipLevels=1;d.ArraySize=1;d.Format=DXGI_FORMAT_B8G8R8A8_UNORM;d.SampleDesc.Count=1;d.BindFlags=D3D11_BIND_SHADER_RESOURCE;
  check7(dev->CreateTexture2D(&d,nullptr,overlay.tex.GetAddressOf()),"Interface texture");
  check7(dev->CreateShaderResourceView(overlay.tex.Get(),nullptr,overlay.srv.GetAddressOf()),"Interface view");
  d.Width=d.Height=1;u32 solid=0xffffffff;D3D11_SUBRESOURCE_DATA one{&solid,4,0};Tex7 t;
  check7(dev->CreateTexture2D(&d,&one,t.GetAddressOf()),"Default colour");
  check7(dev->CreateShaderResourceView(t.Get(),nullptr,white.GetAddressOf()),"Default colour view");
 }
 void unbind(){
  ctx->OMSetRenderTargets(0,nullptr,nullptr);ID3D11ShaderResourceView* empty[31]{};ctx->PSSetShaderResources(0,31,empty);ctx->VSSetShaderResources(16,1,empty);
 }
 void resize(u32 w,u32 h){
  if(!w||!h||(w==W&&h==H))return;
  unbind();frame={};hdr={};opaque={};resolved={};mirror={};contactLight={};highlight={};
  filmFrames=0;for(auto& tex:filmHistory)tex={};
  if(W)check7(swap->ResizeBuffers(0,w,h,DXGI_FORMAT_UNKNOWN,0),"Resize player window");
  W=w;H=h;
  // Output and interface track the window. HDR is allocated once at the
  // native size up to a UHD pixel budget, including ultrawide windows.
  // Above that budget keep the aspect ratio and bound VRAM use.
  float cap=std::min(1.f,std::sqrt((3840.f*2160.f)/(float(W)*H)));
  iw=backW=std::max(2u,u32(W*cap+.5f));ih=backH=std::max(2u,u32(H*cap+.5f));
  mirrorW=std::max(2u,u32(backW*.75f+.5f));mirrorH=std::max(2u,u32(backH*.75f+.5f));
  check7(swap->GetBuffer(0,IID_PPV_ARGS(frame.tex.GetAddressOf())),"Screen buffer");
  check7(dev->CreateRenderTargetView(frame.tex.Get(),nullptr,frame.color.GetAddressOf()),"Screen view");
  makeTarget(hdr,backW,backH,aa);makeDepth(hdr,backW,backH,aa,true);makeDepth(opaque,backW,backH,aa,true);makeTarget(resolved,backW,backH,1,true,false,2); // transmission LOD <= 0.615
  for(auto& tex:filmHistory)makeTarget(tex,backW,backH,1,true);
  makeTarget(highlight,(backW+1)/2,(backH+1)/2,1,true);
  makeTarget(mirror,mirrorW,mirrorH,1,true);makeDepth(mirror,mirrorW,mirrorH);
  D3D11_TEXTURE2D_DESC l{};l.Width=(backW+1)/2;l.Height=(backH+1)/2;l.ArraySize=1;l.MipLevels=1;l.Format=DXGI_FORMAT_R16G16_FLOAT;
  l.SampleDesc.Count=1;l.BindFlags=D3D11_BIND_RENDER_TARGET|D3D11_BIND_SHADER_RESOURCE;
  check7(dev->CreateTexture2D(&l,nullptr,contactLight.tex.GetAddressOf()),"Contact visibility");
  check7(dev->CreateRenderTargetView(contactLight.tex.Get(),nullptr,contactLight.color.GetAddressOf()),"Contact target");
  check7(dev->CreateShaderResourceView(contactLight.tex.Get(),nullptr,contactLight.srv.GetAddressOf()),"Contact view");
 }
 void viewport(u32 w,u32 h){D3D11_VIEWPORT v{0,0,(float)w,(float)h,0,1};ctx->RSSetViewports(1,&v);}
 void capture(const fs::path& dst){
  D3D11_TEXTURE2D_DESC d{};frame.tex->GetDesc(&d);d.BindFlags=d.MiscFlags=0;d.Usage=D3D11_USAGE_STAGING;d.CPUAccessFlags=D3D11_CPU_ACCESS_READ;
  Tex7 copy;check7(dev->CreateTexture2D(&d,nullptr,copy.GetAddressOf()),"Screenshot texture");ctx->CopyResource(copy.Get(),frame.tex.Get());
  D3D11_MAPPED_SUBRESOURCE m{};check7(ctx->Map(copy.Get(),0,D3D11_MAP_READ,0,&m),"Read screenshot");
  files.save(dst,m.pData,W,H,m.RowPitch);ctx->Unmap(copy.Get(),0);
 }
};

