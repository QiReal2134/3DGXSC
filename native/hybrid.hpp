#pragma once
// DXR 1.1 compute queue on the same physical adapter as D3D11. A ring of
// shared RGBA16F textures and two one-way GPU fences avoids CPU readbacks.
#include <d3d11_4.h>
#include <d3d12.h>
#include <dxgi1_4.h>
#include "../build/hybrid.inc"
struct RayFrame9 {
 V4 eye,right,up,forward,sun,direct,ambient;
 V4 prevEye,prevRight,prevUp,prevForward,grid;
};
static_assert(sizeof(RayFrame9)==48*4);
struct RayMesh9 {
 struct Attr {u32 normal,material;};
 vector<V3> positions,glassPositions;
 vector<Attr> attrs,glassAttrs;
 void append(const Material7&m,const GPUVertex7*v,const FaceIdx7*f){
  bool isGlass=m.has(GLASS)&&!m.has(CITY7)&&!m.is("solarCell");
  if(!isGlass&&(m.has(WATER|BLEND|LEAF|NET|PAINT)||m.is("sc8Letter")))return;
  auto value=[](float c){return u32(255*std::sqrt(limit7(c))+.5f);};
  u32 mat=value(m.color.x)|(value(m.color.y)<<8)|(value(m.color.z)<<16);
  if(isGlass){
   mat|=0x08000000u|0x80000000u;
  }else{
   if(m.metal>.22f||m.rough<.46f||m.has(2097152u))mat|=0x80000000u;
   if(m.has(INTERIOR8))mat|=0x40000000u;
   if(m.has(LIT)&&m.emission>.02f)mat|=0x20000000u;
   if(!m.has(INTERIOR8|LAWN|CITY7|CLOTH|CANOPY))mat|=0x10000000u;
  }
  auto pack=[](float n){return u32(limit7(n*.5f+.5f)*1023.f+.5f);};
  auto& dstPos=isGlass?glassPositions:positions;
  auto& dstAttr=isGlass?glassAttrs:attrs;
  for(u32 j=0;j<m.nt;j++){
   auto t=f[j];V3 a=v[t.a].p,b=v[t.b].p,c=v[t.c].p,n=cross(b-a,c-a);
   float l=dot(n,n);if(l<.000000017f)continue; // sub-square-centimetre bevels stay raster only
   n=n/std::sqrt(l);u32 surface=mat;
   if(!isGlass&&m.has(INTERIOR8)&&std::abs(n.y)>.78f&&m.rough<.62f)surface|=0x80000000u;
   dstAttr.push_back({pack(n.x)|(pack(n.y)<<10)|(pack(n.z)<<20),surface});
   dstPos.push_back(a);dstPos.push_back(b);dstPos.push_back(c);
  }
 }
};
struct RayBridge9 {
 using Resource=ComPtr<ID3D12Resource>;
 static constexpr u32 maxW=960,maxH=540,slots=3;
 struct Slot {
  ComPtr<ID3D12CommandAllocator> alloc;
  Resource result;
  SR7 view;
  D3D12_GPU_DESCRIPTOR_HANDLE gpu{};
  UINT64 stamp=0;
 };
 Slot ring[slots];
 ComPtr<ID3D12Device5> dev;
 ComPtr<ID3D12CommandQueue> queue;
 ComPtr<ID3D12GraphicsCommandList4> list;
 ComPtr<ID3D12Fence> produced,consumed;
 ComPtr<ID3D11DeviceContext4> ctx;
 ComPtr<ID3D11Fence> ready,finished;
 ComPtr<ID3D12RootSignature> root;
 ComPtr<ID3D12DescriptorHeap> descriptors;
 ComPtr<ID3D12PipelineState> trace,filter;
 Resource blas,glassBlas,tlas,triAttrs,history[2];
 HANDLE event=nullptr;
 UINT64 counter=0,seq=0;
 RayFrame9 last{};
 bool active=false,valid=false;
 size_t memory=0,ntri=0;
 ~RayBridge9(){
  if(ctx)ctx->Flush();
  if(queue&&produced&&event){
   auto n=++counter;
   if(SUCCEEDED(queue->Signal(produced.Get(),n))&&SUCCEEDED(produced->SetEventOnCompletion(n,event)))WaitForSingleObject(event,5000);
  }
  if(event)CloseHandle(event);
 }
 void waitCpu(UINT64 n){
  if(produced->GetCompletedValue()>=n)return;
  check7(produced->SetEventOnCompletion(n,event),"DXR completion notification");
  if(WaitForSingleObject(event,15000)!=WAIT_OBJECT_0)throw std::runtime_error("DXR queue timeout");
  check7(dev->GetDeviceRemovedReason(),"DXR device status");
 }
 Resource buffer(UINT64 size,D3D12_RESOURCE_STATES state,bool upload=false,bool uav=false){
  D3D12_RESOURCE_DESC d{};d.Dimension=D3D12_RESOURCE_DIMENSION_BUFFER;d.Width=(size+255)&~UINT64(255);
  d.Height=d.DepthOrArraySize=d.MipLevels=d.SampleDesc.Count=1;d.Layout=D3D12_TEXTURE_LAYOUT_ROW_MAJOR;
  d.Flags=uav?D3D12_RESOURCE_FLAG_ALLOW_UNORDERED_ACCESS:D3D12_RESOURCE_FLAG_NONE;
  D3D12_HEAP_PROPERTIES props{};props.Type=upload?D3D12_HEAP_TYPE_UPLOAD:D3D12_HEAP_TYPE_DEFAULT;
  props.CreationNodeMask=props.VisibleNodeMask=1;
  Resource res;check7(dev->CreateCommittedResource(&props,D3D12_HEAP_FLAG_NONE,&d,state,nullptr,IID_PPV_ARGS(res.GetAddressOf())),"DXR buffer");return res;
 }
 Resource upload(const void* data,size_t bytes){
  auto r=buffer(bytes,D3D12_RESOURCE_STATE_GENERIC_READ,true);
  void* p=nullptr;D3D12_RANGE empty{0,0};check7(r->Map(0,&empty,&p),"DXR upload");
  std::memcpy(p,data,bytes);r->Unmap(0,nullptr);return r;
 }
 void barrier(Resource& target,D3D12_RESOURCE_STATES before,D3D12_RESOURCE_STATES after){
  D3D12_RESOURCE_BARRIER b{};b.Type=D3D12_RESOURCE_BARRIER_TYPE_TRANSITION;
  b.Transition={target.Get(),D3D12_RESOURCE_BARRIER_ALL_SUBRESOURCES,before,after};list->ResourceBarrier(1,&b);
 }
 void uav(Resource& res){
  D3D12_RESOURCE_BARRIER b{};b.Type=D3D12_RESOURCE_BARRIER_TYPE_UAV;b.UAV.pResource=res.Get();list->ResourceBarrier(1,&b);
 }
 void close(UINT64 stamp){
  check7(list->Close(),"DXR command recording");
  ID3D12CommandList* commands[]={list.Get()};queue->ExecuteCommandLists(1,commands);
  check7(queue->Signal(produced.Get(),stamp),"DXR signal");
 }
 void accel(const RayMesh9& mesh){
  const size_t nOpaque=mesh.attrs.size(),nGlass=mesh.glassAttrs.size();
  ntri=nOpaque+nGlass;
  if(!nOpaque||ntri>6000000||mesh.positions.size()!=3*nOpaque||mesh.glassPositions.size()!=3*nGlass)throw std::runtime_error("DXR geometry bounds");
  vector<RayMesh9::Attr> allAttrs;allAttrs.reserve(ntri);
  allAttrs.insert(allAttrs.end(),mesh.attrs.begin(),mesh.attrs.end());
  allAttrs.insert(allAttrs.end(),mesh.glassAttrs.begin(),mesh.glassAttrs.end());
  const size_t aBytes=ntri*sizeof(RayMesh9::Attr),pBytes=nOpaque*3*sizeof(V3);
  auto st=upload(allAttrs.data(),aBytes),pv=upload(mesh.positions.data(),pBytes);
  auto verts=buffer(pBytes,D3D12_RESOURCE_STATE_COPY_DEST);
  triAttrs=buffer(aBytes,D3D12_RESOURCE_STATE_COPY_DEST);memory+=aBytes;
  list->CopyBufferRegion(verts.Get(),0,pv.Get(),0,pBytes);
  list->CopyBufferRegion(triAttrs.Get(),0,st.Get(),0,aBytes);
  barrier(verts,D3D12_RESOURCE_STATE_COPY_DEST,D3D12_RESOURCE_STATE_NON_PIXEL_SHADER_RESOURCE);
  barrier(triAttrs,D3D12_RESOURCE_STATE_COPY_DEST,D3D12_RESOURCE_STATE_NON_PIXEL_SHADER_RESOURCE);
  Resource gpv,gverts;
  if(nGlass){
   const size_t gpBytes=nGlass*3*sizeof(V3);
   gpv=upload(mesh.glassPositions.data(),gpBytes);
   gverts=buffer(gpBytes,D3D12_RESOURCE_STATE_COPY_DEST);
   list->CopyBufferRegion(gverts.Get(),0,gpv.Get(),0,gpBytes);
   barrier(gverts,D3D12_RESOURCE_STATE_COPY_DEST,D3D12_RESOURCE_STATE_NON_PIXEL_SHADER_RESOURCE);
  }
  auto buildAS=[&](Resource& dst,D3D12_BUILD_RAYTRACING_ACCELERATION_STRUCTURE_INPUTS in){
   D3D12_RAYTRACING_ACCELERATION_STRUCTURE_PREBUILD_INFO sizes{};dev->GetRaytracingAccelerationStructurePrebuildInfo(&in,&sizes);
   if(!sizes.ResultDataMaxSizeInBytes||sizes.ResultDataMaxSizeInBytes>480ull*1024*1024||sizes.ScratchDataSizeInBytes>640ull*1024*1024)throw std::runtime_error("DXR AS budget exceeded");
   dst=buffer(sizes.ResultDataMaxSizeInBytes,D3D12_RESOURCE_STATE_RAYTRACING_ACCELERATION_STRUCTURE,false,true);
   auto scratch=buffer(sizes.ScratchDataSizeInBytes,D3D12_RESOURCE_STATE_UNORDERED_ACCESS,false,true);
   D3D12_BUILD_RAYTRACING_ACCELERATION_STRUCTURE_DESC b{};b.Inputs=in;b.DestAccelerationStructureData=dst->GetGPUVirtualAddress();
   b.ScratchAccelerationStructureData=scratch->GetGPUVirtualAddress();list->BuildRaytracingAccelerationStructure(&b,0,nullptr);uav(dst);
   memory+=sizes.ResultDataMaxSizeInBytes;return scratch;
  };
  D3D12_RAYTRACING_GEOMETRY_DESC geom{};geom.Type=D3D12_RAYTRACING_GEOMETRY_TYPE_TRIANGLES;
  geom.Flags=D3D12_RAYTRACING_GEOMETRY_FLAG_OPAQUE;geom.Triangles.VertexFormat=DXGI_FORMAT_R32G32B32_FLOAT;
  geom.Triangles.VertexCount=UINT(mesh.positions.size());geom.Triangles.VertexBuffer={verts->GetGPUVirtualAddress(),sizeof(V3)};
  D3D12_BUILD_RAYTRACING_ACCELERATION_STRUCTURE_INPUTS in{};
  in.Type=D3D12_RAYTRACING_ACCELERATION_STRUCTURE_TYPE_BOTTOM_LEVEL;in.Flags=D3D12_RAYTRACING_ACCELERATION_STRUCTURE_BUILD_FLAG_PREFER_FAST_TRACE;
  in.NumDescs=1;in.DescsLayout=D3D12_ELEMENTS_LAYOUT_ARRAY;in.pGeometryDescs=&geom;
  auto temp=buildAS(blas,in);
  Resource tempGlass;
  D3D12_RAYTRACING_INSTANCE_DESC instances[2]{};
  instances[0].Transform[0][0]=instances[0].Transform[1][1]=instances[0].Transform[2][2]=1;
  instances[0].InstanceID=0;instances[0].InstanceMask=0x01;instances[0].AccelerationStructure=blas->GetGPUVirtualAddress();
  UINT numInst=1;
  if(nGlass){
   D3D12_RAYTRACING_GEOMETRY_DESC ggeom{};ggeom.Type=D3D12_RAYTRACING_GEOMETRY_TYPE_TRIANGLES;
   ggeom.Flags=D3D12_RAYTRACING_GEOMETRY_FLAG_OPAQUE;ggeom.Triangles.VertexFormat=DXGI_FORMAT_R32G32B32_FLOAT;
   ggeom.Triangles.VertexCount=UINT(mesh.glassPositions.size());ggeom.Triangles.VertexBuffer={gverts->GetGPUVirtualAddress(),sizeof(V3)};
   D3D12_BUILD_RAYTRACING_ACCELERATION_STRUCTURE_INPUTS gin=in;gin.pGeometryDescs=&ggeom;
   tempGlass=buildAS(glassBlas,gin);
   instances[1].Transform[0][0]=instances[1].Transform[1][1]=instances[1].Transform[2][2]=1;
   instances[1].InstanceID=UINT(nOpaque);instances[1].InstanceMask=0x02;instances[1].AccelerationStructure=glassBlas->GetGPUVirtualAddress();
   numInst=2;
  }
  auto inst=upload(instances,numInst*sizeof(D3D12_RAYTRACING_INSTANCE_DESC));
  in.Type=D3D12_RAYTRACING_ACCELERATION_STRUCTURE_TYPE_TOP_LEVEL;in.NumDescs=numInst;in.InstanceDescs=inst->GetGPUVirtualAddress();
  auto temp2=buildAS(tlas,in);
  close(++counter);waitCpu(counter);
 }
 void pipeline(){
  D3D12_DESCRIPTOR_RANGE range{D3D12_DESCRIPTOR_RANGE_TYPE_UAV,1,2,0,0};
  D3D12_ROOT_PARAMETER args[6]{};
  args[0].ParameterType=D3D12_ROOT_PARAMETER_TYPE_32BIT_CONSTANTS;args[0].Constants={0,0,48};
  for(int i=1;i<=4;i++){
   args[i].ParameterType=i<=2?D3D12_ROOT_PARAMETER_TYPE_SRV:D3D12_ROOT_PARAMETER_TYPE_UAV;
   args[i].Descriptor={UINT((i-1)%2),0};
  }
  args[5].ParameterType=D3D12_ROOT_PARAMETER_TYPE_DESCRIPTOR_TABLE;args[5].DescriptorTable={1,&range};
  D3D12_ROOT_SIGNATURE_DESC d{};d.NumParameters=6;d.pParameters=args;
  ComPtr<ID3DBlob> sig,err;
  HRESULT hr=D3D12SerializeRootSignature(&d,D3D_ROOT_SIGNATURE_VERSION_1,sig.GetAddressOf(),err.GetAddressOf());
  if(FAILED(hr)&&err)std::cerr<<(char*)err->GetBufferPointer()<<"\n";
  check7(hr,"DXR signature encoding");
  check7(dev->CreateRootSignature(0,sig->GetBufferPointer(),sig->GetBufferSize(),IID_PPV_ARGS(root.GetAddressOf())),"DXR root signature");
  D3D12_COMPUTE_PIPELINE_STATE_DESC desc{};desc.pRootSignature=root.Get();
  desc.CS={ray9::Trace,sizeof(ray9::Trace)};
  check7(dev->CreateComputePipelineState(&desc,IID_PPV_ARGS(trace.GetAddressOf())),"DXR TraceRayInline shader");
  desc.CS={ray9::Filter,sizeof(ray9::Filter)};
  check7(dev->CreateComputePipelineState(&desc,IID_PPV_ARGS(filter.GetAddressOf())),"DXR bilateral filter");
 }
 void init(ID3D11Device* d,ID3D11DeviceContext* context,const RayMesh9& mesh){
  double start=seconds7();
  ComPtr<IDXGIDevice> gpu;ComPtr<IDXGIAdapter> a;ComPtr<ID3D11Device5> shared;
  check7(d->QueryInterface(IID_PPV_ARGS(gpu.GetAddressOf())),"DXR DXGI device");
  check7(gpu->GetAdapter(a.GetAddressOf()),"DXR adapter");check7(d->QueryInterface(IID_PPV_ARGS(shared.GetAddressOf())),"D3D11.4 shared device");
  check7(context->QueryInterface(IID_PPV_ARGS(ctx.GetAddressOf())),"D3D11 shared fence context");
  check7(D3D12CreateDevice(a.Get(),D3D_FEATURE_LEVEL_12_0,IID_PPV_ARGS(dev.GetAddressOf())),"D3D12 DXR device");
  D3D12_FEATURE_DATA_D3D12_OPTIONS5 opt{};
  check7(dev->CheckFeatureSupport(D3D12_FEATURE_D3D12_OPTIONS5,&opt,sizeof(opt)),"Query DXR tier");
  if(opt.RaytracingTier<D3D12_RAYTRACING_TIER_1_1)throw std::runtime_error("DXR tier 1.1 not supported");
  D3D12_FEATURE_DATA_SHADER_MODEL sm{D3D_SHADER_MODEL_6_5};
  check7(dev->CheckFeatureSupport(D3D12_FEATURE_SHADER_MODEL,&sm,sizeof(sm)),"Query SM6.5");
  if(sm.HighestShaderModel<D3D_SHADER_MODEL_6_5)throw std::runtime_error("DXR shader model < 6.5");
  D3D12_COMMAND_QUEUE_DESC q{};q.Type=D3D12_COMMAND_LIST_TYPE_COMPUTE;
  check7(dev->CreateCommandQueue(&q,IID_PPV_ARGS(queue.GetAddressOf())),"DXR compute queue");
  event=CreateEventW(nullptr,FALSE,FALSE,nullptr);if(!event)throw std::runtime_error("DXR sync event");
  auto share=[&](ID3D12DeviceChild* obj,const char* what,auto open){
   HANDLE h{};check7(dev->CreateSharedHandle(obj,nullptr,GENERIC_ALL,nullptr,&h),"DXR shared handle");
   HRESULT hr=open(h);CloseHandle(h);check7(hr,what);
  };
  check7(dev->CreateFence(0,D3D12_FENCE_FLAG_SHARED,IID_PPV_ARGS(produced.GetAddressOf())),"DXR ready fence");
  check7(dev->CreateFence(0,D3D12_FENCE_FLAG_SHARED,IID_PPV_ARGS(consumed.GetAddressOf())),"DXR consumer fence");
  share(produced.Get(),"DXR11 ready fence",[&](HANDLE h){return shared->OpenSharedFence(h,IID_PPV_ARGS(ready.GetAddressOf()));});
  share(consumed.Get(),"DXR11 done fence",[&](HANDLE h){return shared->OpenSharedFence(h,IID_PPV_ARGS(finished.GetAddressOf()));});
  pipeline();
  D3D12_DESCRIPTOR_HEAP_DESC heap{};heap.Type=D3D12_DESCRIPTOR_HEAP_TYPE_CBV_SRV_UAV;heap.NumDescriptors=slots;
  heap.Flags=D3D12_DESCRIPTOR_HEAP_FLAG_SHADER_VISIBLE;
  check7(dev->CreateDescriptorHeap(&heap,IID_PPV_ARGS(descriptors.GetAddressOf())),"DXR result descriptors");
  auto cpu=descriptors->GetCPUDescriptorHandleForHeapStart();auto gp=descriptors->GetGPUDescriptorHandleForHeapStart();
  auto inc=dev->GetDescriptorHandleIncrementSize(heap.Type);
  for(auto& s:ring){
   check7(dev->CreateCommandAllocator(q.Type,IID_PPV_ARGS(s.alloc.GetAddressOf())),"DXR command allocator");
   D3D12_RESOURCE_DESC r{};r.Dimension=D3D12_RESOURCE_DIMENSION_TEXTURE2D;r.Width=maxW*2;r.Height=maxH;
   r.DepthOrArraySize=r.MipLevels=r.SampleDesc.Count=1;r.Format=DXGI_FORMAT_R16G16B16A16_FLOAT;
   r.Flags=D3D12_RESOURCE_FLAGS(D3D12_RESOURCE_FLAG_ALLOW_RENDER_TARGET|D3D12_RESOURCE_FLAG_ALLOW_UNORDERED_ACCESS|D3D12_RESOURCE_FLAG_ALLOW_SIMULTANEOUS_ACCESS);
   D3D12_HEAP_PROPERTIES props{};props.Type=D3D12_HEAP_TYPE_DEFAULT;props.CreationNodeMask=props.VisibleNodeMask=1;
   check7(dev->CreateCommittedResource(&props,D3D12_HEAP_FLAG_SHARED,&r,D3D12_RESOURCE_STATE_COMMON,nullptr,IID_PPV_ARGS(s.result.GetAddressOf())),"DXR interop target");
   dev->CreateUnorderedAccessView(s.result.Get(),nullptr,nullptr,cpu);s.gpu=gp;cpu.ptr+=inc;gp.ptr+=inc;
   Tex7 tx;share(s.result.Get(),"DXR11 texture",[&](HANDLE h){return shared->OpenSharedResource1(h,IID_PPV_ARGS(tx.GetAddressOf()));});
   check7(d->CreateShaderResourceView(tx.Get(),nullptr,s.view.GetAddressOf()),"DXR sample view");memory+=maxW*maxH*16;
  }
  for(auto& h:history){h=buffer(maxW*maxH*32,D3D12_RESOURCE_STATE_UNORDERED_ACCESS,false,true);memory+=maxW*maxH*32;}
  check7(dev->CreateCommandList(0,q.Type,ring[0].alloc.Get(),nullptr,IID_PPV_ARGS(list.GetAddressOf())),"DXR command list");
  accel(mesh);active=true;
  std::cout<<"DXR tier 1.1 | SM 6.5 inline rays | "<<ntri<<" triangles | AS + attributes + history + shared outputs "<<(memory>>20)<<" MiB | "<<seconds7()-start<<" s\n";
 }
 Slot& submit(RayFrame9 v){
  Slot& s=ring[seq%slots];
  if(s.stamp){
   waitCpu(s.stamp);check7(queue->Wait(consumed.Get(),s.stamp),"DXR wait for recycled surface");
  }
  check7(s.alloc->Reset(),"DXR reset allocator");check7(list->Reset(s.alloc.Get(),trace.Get()),"DXR reset list");
  bool keep=valid&&last.grid.x==v.grid.x&&last.grid.y==v.grid.y&&last.eye.w==v.eye.w&&dot(last.forward.xyz(),v.forward.xyz())>.87f
    &&len(last.eye.xyz()-v.eye.xyz())<2.1f&&dot(last.sun.xyz(),v.sun.xyz())>.99998f&&std::abs(last.direct.w-v.direct.w)<.13f;
  v.prevEye={last.eye.xyz(),keep?1.f:0.f};v.prevRight=last.right;v.prevUp=last.up;v.prevForward=last.forward;v.forward.w=float(seq%4096);
  v.grid.z=float(maxW);last=v;valid=true;
  auto& curr=history[seq%2];auto& prev=history[(seq+1)%2];
  ID3D12DescriptorHeap* heaps[]={descriptors.Get()};list->SetDescriptorHeaps(1,heaps);
  list->SetComputeRootSignature(root.Get());list->SetComputeRoot32BitConstants(0,48,&v,0);
  list->SetComputeRootShaderResourceView(1,tlas->GetGPUVirtualAddress());
  list->SetComputeRootShaderResourceView(2,triAttrs->GetGPUVirtualAddress());
  list->SetComputeRootUnorderedAccessView(3,curr->GetGPUVirtualAddress());
  list->SetComputeRootUnorderedAccessView(4,prev->GetGPUVirtualAddress());
  list->SetComputeRootDescriptorTable(5,s.gpu);
  barrier(s.result,D3D12_RESOURCE_STATE_COMMON,D3D12_RESOURCE_STATE_UNORDERED_ACCESS);
  UINT w=(UINT(v.grid.x)+7)/8,h=(UINT(v.grid.y)+7)/8;
  list->Dispatch(w,h,1);uav(curr);list->SetPipelineState(filter.Get());list->Dispatch(w,h,1);uav(curr);uav(prev);
  barrier(s.result,D3D12_RESOURCE_STATE_UNORDERED_ACCESS,D3D12_RESOURCE_STATE_COMMON);
  close(++counter);s.stamp=counter;seq++;return s;
 }
 void acquire(const Slot&s){check7(ctx->Wait(ready.Get(),s.stamp),"D3D11 wait for DXR lighting");}
 void release(const Slot&s){check7(ctx->Signal(finished.Get(),s.stamp),"D3D11 release DXR lighting");}
};
