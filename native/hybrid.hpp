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
 V4 sky,haze,climate,jitter;
};
static_assert(sizeof(RayFrame9)==256);
#include "ray_mesh.hpp"
struct RayBridge9 {
 using Resource=ComPtr<ID3D12Resource>;
 static constexpr u32 maxW=1088,maxH=612,slots=3,maxActorVerts=163842,maxActorTris=maxActorVerts/3;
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
 Resource blas,glassBlas,cutoutBlas,actorBlas,tlas,triAttrs,rayMaterials,history[2];
 std::array<u32,25> wardrobe{};
 Resource rayColor,rayDetail,rayLight,raySky,venueBuffer,panelData,frameCB[slots];
 RayFrame9* framePtr[slots]{};
 D3D12_GPU_DESCRIPTOR_HANDLE textures{};
 static constexpr UINT roomCount=1+UINT(copy8.size()),staticCapacity=3+3*roomCount;
 static_assert(roomCount==8,"DXR material instance stride");
 Resource roomBlas,roomGlass,roomAlpha;
 D3D12_RAYTRACING_INSTANCE_DESC staticInstances[staticCapacity]{};UINT staticCount=0;
 Resource actorVerts[slots],actorAttrs[slots],actorScratch,tlasScratch,tlasInst[slots];
 V3* actorVertPtr[slots]{};
 RayMesh9::Attr* actorAttrPtr[slots]{};
 D3D12_RAYTRACING_INSTANCE_DESC* tlasInstPtr[slots]{};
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
 #include "ray_upload.inl"
 void accel(const RayMesh9& mesh,const vector<V4>& venueData){
  ntri=mesh.localCount()+mesh.outdoorCount();
  if(mesh.solid.triangles.empty()||ntri>6000000||mesh.materials.empty())throw std::runtime_error("DXR geometry bounds");
  std::vector<Resource> initBuffers;
  auto copy=[&](const void* data,size_t bytes){
   auto src=upload(data,bytes),dst=buffer(bytes,D3D12_RESOURCE_STATE_COPY_DEST);
   list->CopyBufferRegion(dst.Get(),0,src.Get(),0,bytes);
   barrier(dst,D3D12_RESOURCE_STATE_COPY_DEST,D3D12_RESOURCE_STATE_NON_PIXEL_SHADER_RESOURCE);
   initBuffers.push_back(src);return dst;
  };
  triAttrs=buffer(ntri*sizeof(RayMesh9::Tri),D3D12_RESOURCE_STATE_COPY_DEST);
  auto mBytes=mesh.materials.size()*sizeof(RayMesh9::Material);
  const size_t venueBytes=venueData.size()*sizeof(V4);
  venueBuffer=copy(venueData.data(),venueBytes);memory+=venueBytes;
  rayMaterials=copy(mesh.materials.data(),mBytes);memory+=mBytes+ntri*sizeof(RayMesh9::Tri);
  auto buildAS=[&](Resource& dst,D3D12_BUILD_RAYTRACING_ACCELERATION_STRUCTURE_INPUTS in){
   D3D12_RAYTRACING_ACCELERATION_STRUCTURE_PREBUILD_INFO sizes{};dev->GetRaytracingAccelerationStructurePrebuildInfo(&in,&sizes);
   if(!sizes.ResultDataMaxSizeInBytes||sizes.ResultDataMaxSizeInBytes>480ull*1024*1024||sizes.ScratchDataSizeInBytes>640ull*1024*1024)throw std::runtime_error("DXR AS budget exceeded");
   dst=buffer(sizes.ResultDataMaxSizeInBytes,D3D12_RESOURCE_STATE_RAYTRACING_ACCELERATION_STRUCTURE,false,true);
   auto scratch=buffer(sizes.ScratchDataSizeInBytes,D3D12_RESOURCE_STATE_UNORDERED_ACCESS,false,true);
   D3D12_BUILD_RAYTRACING_ACCELERATION_STRUCTURE_DESC b{};b.Inputs=in;b.DestAccelerationStructureData=dst->GetGPUVirtualAddress();
   b.ScratchAccelerationStructureData=scratch->GetGPUVirtualAddress();list->BuildRaytracingAccelerationStructure(&b,0,nullptr);uav(dst);
   memory+=sizes.ResultDataMaxSizeInBytes;return scratch;
  };
  UINT base=0;
  auto build=[&](const RayMesh9::Group& group,Resource& target,UINT mask,bool masked,bool classroom=false){
   if(group.triangles.empty())return;
   if(group.pos.size()!=3*group.triangles.size())throw std::runtime_error("DXR triangle stream mismatch");
   size_t bytes=group.triangles.size()*sizeof(RayMesh9::Tri);
   auto st=upload(group.triangles.data(),bytes);initBuffers.push_back(st);
   list->CopyBufferRegion(triAttrs.Get(),size_t(base)*sizeof(RayMesh9::Tri),st.Get(),0,bytes);
   auto vb=copy(group.pos.data(),group.pos.size()*sizeof(V3));initBuffers.push_back(vb);
   D3D12_RAYTRACING_GEOMETRY_DESC geom{};geom.Type=D3D12_RAYTRACING_GEOMETRY_TYPE_TRIANGLES;
   geom.Flags=masked?D3D12_RAYTRACING_GEOMETRY_FLAG_NONE:D3D12_RAYTRACING_GEOMETRY_FLAG_OPAQUE;
   geom.Triangles.VertexFormat=DXGI_FORMAT_R32G32B32_FLOAT;
   geom.Triangles.VertexCount=UINT(group.pos.size());geom.Triangles.VertexBuffer={vb->GetGPUVirtualAddress(),sizeof(V3)};
   D3D12_BUILD_RAYTRACING_ACCELERATION_STRUCTURE_INPUTS in{};
   in.Type=D3D12_RAYTRACING_ACCELERATION_STRUCTURE_TYPE_BOTTOM_LEVEL;in.Flags=D3D12_RAYTRACING_ACCELERATION_STRUCTURE_BUILD_FLAG_PREFER_FAST_TRACE;
   in.NumDescs=1;in.DescsLayout=D3D12_ELEMENTS_LAYOUT_ARRAY;in.pGeometryDescs=&geom;
   initBuffers.push_back(buildAS(target,in));
   // InstanceID addresses a shared triangle chart. The ordinal of the
   // descriptor selects its per-room material, including the emitter offset.
   if(classroom&&staticCount%roomCount)throw std::runtime_error("DXR classroom group alignment");
   for(UINT j=0;j<(classroom?roomCount:1);j++){
    if(staticCount>=staticCapacity)throw std::runtime_error("DXR instance capacity");
    auto& inst=staticInstances[staticCount++];
    auto offset=j?copy8[j-1]:V3{};
    inst.Transform[0][0]=inst.Transform[1][1]=inst.Transform[2][2]=1;
    inst.Transform[0][3]=offset.x;inst.Transform[1][3]=offset.y;inst.Transform[2][3]=offset.z;
    inst.InstanceID=base;inst.InstanceMask=mask;inst.AccelerationStructure=target->GetGPUVirtualAddress();
   }
   base+=UINT(group.triangles.size());
  };
  build(mesh.roomSolid,roomBlas,1,false,true);
  build(mesh.roomPanes,roomGlass,2,false,true);
  build(mesh.roomCutouts,roomAlpha,8,true,true);
  build(mesh.solid,blas,1,false);build(mesh.panes,glassBlas,2,false);build(mesh.cutouts,cutoutBlas,8,true);
  if(base!=ntri)throw std::runtime_error("DXR triangle chart count");
  std::cout<<"DXR classroom instancing: "<<mesh.localCount()<<" local triangles x "<<roomCount
           <<"; "<<staticCount<<" static descriptors; "<<mesh.outdoorCount()+roomCount*mesh.localCount()
           <<" placed triangles\n";
  barrier(triAttrs,D3D12_RESOURCE_STATE_COPY_DEST,D3D12_RESOURCE_STATE_NON_PIXEL_SHADER_RESOURCE);
  std::cout<<"DXR BLAS opaque="<<mesh.solid.triangles.size()+mesh.roomSolid.triangles.size()
           <<" glass="<<mesh.panes.triangles.size()+mesh.roomPanes.triangles.size()
           <<" alpha-tested="<<mesh.cutouts.triangles.size()+mesh.roomCutouts.triangles.size()
           <<" materials="<<mesh.materials.size()<<"\n";
  D3D12_RAYTRACING_GEOMETRY_DESC ageom{};ageom.Type=D3D12_RAYTRACING_GEOMETRY_TYPE_TRIANGLES;
  ageom.Flags=D3D12_RAYTRACING_GEOMETRY_FLAG_OPAQUE;ageom.Triangles.VertexFormat=DXGI_FORMAT_R32G32B32_FLOAT;
  ageom.Triangles.VertexCount=maxActorVerts;ageom.Triangles.VertexBuffer={0,sizeof(V3)};
  D3D12_BUILD_RAYTRACING_ACCELERATION_STRUCTURE_INPUTS ain{};
  ain.Type=D3D12_RAYTRACING_ACCELERATION_STRUCTURE_TYPE_BOTTOM_LEVEL;
  ain.Flags=D3D12_RAYTRACING_ACCELERATION_STRUCTURE_BUILD_FLAG_PREFER_FAST_BUILD;
  ain.NumDescs=1;ain.DescsLayout=D3D12_ELEMENTS_LAYOUT_ARRAY;ain.pGeometryDescs=&ageom;
  D3D12_RAYTRACING_ACCELERATION_STRUCTURE_PREBUILD_INFO asizes{};
  dev->GetRaytracingAccelerationStructurePrebuildInfo(&ain,&asizes);
  actorBlas=buffer(asizes.ResultDataMaxSizeInBytes,D3D12_RESOURCE_STATE_RAYTRACING_ACCELERATION_STRUCTURE,false,true);
  actorScratch=buffer(asizes.ScratchDataSizeInBytes,D3D12_RESOURCE_STATE_UNORDERED_ACCESS,false,true);
  memory+=asizes.ResultDataMaxSizeInBytes+asizes.ScratchDataSizeInBytes;
  for(u32 k=0;k<slots;k++){
   actorVerts[k]=buffer(size_t(maxActorVerts)*sizeof(V3),D3D12_RESOURCE_STATE_GENERIC_READ,true);
   actorAttrs[k]=buffer(size_t(maxActorTris)*sizeof(RayMesh9::Attr),D3D12_RESOURCE_STATE_GENERIC_READ,true);
   tlasInst[k]=buffer((staticCapacity+1)*sizeof(D3D12_RAYTRACING_INSTANCE_DESC),D3D12_RESOURCE_STATE_GENERIC_READ,true);
   D3D12_RANGE empty{0,0};
   frameCB[k]=buffer(sizeof(RayFrame9),D3D12_RESOURCE_STATE_GENERIC_READ,true);
   check7(frameCB[k]->Map(0,&empty,reinterpret_cast<void**>(&framePtr[k])),"Map ray camera");
   check7(actorVerts[k]->Map(0,&empty,reinterpret_cast<void**>(&actorVertPtr[k])),"Map DXR actor verts");
   check7(actorAttrs[k]->Map(0,&empty,reinterpret_cast<void**>(&actorAttrPtr[k])),"Map DXR actor attrs");
   check7(tlasInst[k]->Map(0,&empty,reinterpret_cast<void**>(&tlasInstPtr[k])),"Map DXR TLAS instances");
  }
  D3D12_BUILD_RAYTRACING_ACCELERATION_STRUCTURE_INPUTS tin{};
  tin.Type=D3D12_RAYTRACING_ACCELERATION_STRUCTURE_TYPE_TOP_LEVEL;
  tin.Flags=D3D12_RAYTRACING_ACCELERATION_STRUCTURE_BUILD_FLAG_PREFER_FAST_TRACE;
  tin.NumDescs=staticCapacity+1;tin.DescsLayout=D3D12_ELEMENTS_LAYOUT_ARRAY;
  D3D12_RAYTRACING_ACCELERATION_STRUCTURE_PREBUILD_INFO tsizes{};
  dev->GetRaytracingAccelerationStructurePrebuildInfo(&tin,&tsizes);
  tlas=buffer(tsizes.ResultDataMaxSizeInBytes,D3D12_RESOURCE_STATE_RAYTRACING_ACCELERATION_STRUCTURE,false,true);
  tlasScratch=buffer(tsizes.ScratchDataSizeInBytes,D3D12_RESOURCE_STATE_UNORDERED_ACCESS,false,true);
  memory+=tsizes.ResultDataMaxSizeInBytes+tsizes.ScratchDataSizeInBytes;
  std::memcpy(tlasInstPtr[0],staticInstances,staticCount*sizeof(D3D12_RAYTRACING_INSTANCE_DESC));
  tin.NumDescs=staticCount;tin.InstanceDescs=tlasInst[0]->GetGPUVirtualAddress();
  D3D12_BUILD_RAYTRACING_ACCELERATION_STRUCTURE_DESC tb{};
  tb.Inputs=tin;tb.DestAccelerationStructureData=tlas->GetGPUVirtualAddress();
  tb.ScratchAccelerationStructureData=tlasScratch->GetGPUVirtualAddress();
  list->BuildRaytracingAccelerationStructure(&tb,0,nullptr);uav(tlas);
  close(++counter);waitCpu(counter);
 }
 void pipeline(){
  D3D12_DESCRIPTOR_RANGE range{D3D12_DESCRIPTOR_RANGE_TYPE_UAV,1,2,0,0};
  D3D12_DESCRIPTOR_RANGE images[]={{D3D12_DESCRIPTOR_RANGE_TYPE_SRV,3,3,0,0},
                                    {D3D12_DESCRIPTOR_RANGE_TYPE_SRV,1,8,0,3}};
  D3D12_ROOT_PARAMETER args[11]{};
  args[0].ParameterType=D3D12_ROOT_PARAMETER_TYPE_CBV;args[0].Descriptor={0,0};
  args[1].ParameterType=D3D12_ROOT_PARAMETER_TYPE_SRV;args[1].Descriptor={0,0};
  args[2].ParameterType=D3D12_ROOT_PARAMETER_TYPE_SRV;args[2].Descriptor={1,0};
  args[3].ParameterType=D3D12_ROOT_PARAMETER_TYPE_UAV;args[3].Descriptor={0,0};
  args[4].ParameterType=D3D12_ROOT_PARAMETER_TYPE_UAV;args[4].Descriptor={1,0};
  args[5].ParameterType=D3D12_ROOT_PARAMETER_TYPE_DESCRIPTOR_TABLE;args[5].DescriptorTable={1,&range};
  args[6].ParameterType=D3D12_ROOT_PARAMETER_TYPE_SRV;args[6].Descriptor={2,0};
  args[7].ParameterType=D3D12_ROOT_PARAMETER_TYPE_DESCRIPTOR_TABLE;args[7].DescriptorTable={2,images};
  args[8].ParameterType=D3D12_ROOT_PARAMETER_TYPE_SRV;args[8].Descriptor={6,0};
  args[9].ParameterType=D3D12_ROOT_PARAMETER_TYPE_CBV;args[9].Descriptor={1,0};
  args[10].ParameterType=D3D12_ROOT_PARAMETER_TYPE_SRV;args[10].Descriptor={7,0};
  D3D12_STATIC_SAMPLER_DESC samplers[3]{};
  for(UINT k=0;k<3;++k){
   auto& sm=samplers[k];sm.ShaderRegister=k;sm.MaxLOD=D3D12_FLOAT32_MAX;sm.MaxAnisotropy=1;
   sm.Filter=D3D12_FILTER_MIN_MAG_MIP_LINEAR;sm.ComparisonFunc=D3D12_COMPARISON_FUNC_NEVER;
   sm.AddressU=k==1?D3D12_TEXTURE_ADDRESS_MODE_CLAMP:D3D12_TEXTURE_ADDRESS_MODE_WRAP;
   sm.AddressV=sm.AddressW=k==0?D3D12_TEXTURE_ADDRESS_MODE_WRAP:D3D12_TEXTURE_ADDRESS_MODE_CLAMP;
  }
  D3D12_ROOT_SIGNATURE_DESC d{};d.NumParameters=UINT(std::size(args));d.pParameters=args;
  d.NumStaticSamplers=UINT(std::size(samplers));d.pStaticSamplers=samplers;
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
 void init(ID3D11Device* d,ID3D11DeviceContext* context,const RayMesh9& mesh,const SurfaceBank11& bank,const vector<u8>& light){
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
  D3D12_DESCRIPTOR_HEAP_DESC heap{};heap.Type=D3D12_DESCRIPTOR_HEAP_TYPE_CBV_SRV_UAV;heap.NumDescriptors=slots+4;
  heap.Flags=D3D12_DESCRIPTOR_HEAP_FLAG_SHADER_VISIBLE;
  check7(dev->CreateDescriptorHeap(&heap,IID_PPV_ARGS(descriptors.GetAddressOf())),"DXR result descriptors");
  auto cpu=descriptors->GetCPUDescriptorHandleForHeapStart();auto gp=descriptors->GetGPUDescriptorHandleForHeapStart();
  auto inc=dev->GetDescriptorHandleIncrementSize(heap.Type);
  for(auto& s:ring){
   check7(dev->CreateCommandAllocator(q.Type,IID_PPV_ARGS(s.alloc.GetAddressOf())),"DXR command allocator");
   D3D12_RESOURCE_DESC r{};r.Dimension=D3D12_RESOURCE_DIMENSION_TEXTURE2D;r.Width=maxW*3;r.Height=maxH;
   r.DepthOrArraySize=r.MipLevels=r.SampleDesc.Count=1;r.Format=DXGI_FORMAT_R16G16B16A16_FLOAT;
   r.Flags=D3D12_RESOURCE_FLAGS(D3D12_RESOURCE_FLAG_ALLOW_RENDER_TARGET|D3D12_RESOURCE_FLAG_ALLOW_UNORDERED_ACCESS|D3D12_RESOURCE_FLAG_ALLOW_SIMULTANEOUS_ACCESS);
   D3D12_HEAP_PROPERTIES props{};props.Type=D3D12_HEAP_TYPE_DEFAULT;props.CreationNodeMask=props.VisibleNodeMask=1;
   check7(dev->CreateCommittedResource(&props,D3D12_HEAP_FLAG_SHARED,&r,D3D12_RESOURCE_STATE_COMMON,nullptr,IID_PPV_ARGS(s.result.GetAddressOf())),"DXR interop target");
   dev->CreateUnorderedAccessView(s.result.Get(),nullptr,nullptr,cpu);s.gpu=gp;cpu.ptr+=inc;gp.ptr+=inc;
   Tex7 tx;share(s.result.Get(),"DXR11 texture",[&](HANDLE h){return shared->OpenSharedResource1(h,IID_PPV_ARGS(tx.GetAddressOf()));});
   check7(d->CreateShaderResourceView(tx.Get(),nullptr,s.view.GetAddressOf()),"DXR sample view");memory+=maxW*maxH*24;
  }
  textures=gp;
  for(auto& h:history){h=buffer(maxW*maxH*48,D3D12_RESOURCE_STATE_UNORDERED_ACCESS,false,true);memory+=maxW*maxH*48;}
  check7(dev->CreateCommandList(0,q.Type,ring[0].alloc.Get(),nullptr,IID_PPV_ARGS(list.GetAddressOf())),"DXR command list");
  panelData=upload(bank.room.rects.data(),sizeof(bank.room.rects));
  uploadScene(bank,light);accel(mesh,bank.venues.grid);active=true;
  std::cout<<"DXR tier 1.1 | SM 6.5 inline rays | "<<ntri<<" triangles | AS + attributes + history + shared outputs "<<(memory>>20)<<" MiB | "<<seconds7()-start<<" s\n";
 }
 Slot& submit(RayFrame9 v,const GPUVertex7* actorData=nullptr,u32 actorVertCount=0,bool stillPhoto=false){
  const u32 slotIdx=u32(seq%slots);
  Slot& s=ring[slotIdx];
  if(s.stamp){
   waitCpu(s.stamp);check7(queue->Wait(consumed.Get(),s.stamp),"DXR wait for recycled surface");
  }
  check7(s.alloc->Reset(),"DXR reset allocator");check7(list->Reset(s.alloc.Get(),trace.Get()),"DXR reset list");
  // All visible actors, plus the walker's first-person reflection. Never
  // truncate a dense coat, shoe or the ball at the end of the stream.
  if(actorVertCount>maxActorVerts||actorVertCount%3)throw std::runtime_error("Invalid dynamic ray geometry");
  u32 triCount=actorVertCount/3u;
  u32 usedTris=0;
  if(actorData&&triCount){
   V3* vp=actorVertPtr[slotIdx];
   RayMesh9::Attr* ap=actorAttrPtr[slotIdx];
   for(u32 i=0;i<triCount;i++){
    const GPUVertex7& v0=actorData[i*3],&v1=actorData[i*3+1],&v2=actorData[i*3+2];
    V3 n=cross(v1.p-v0.p,v2.p-v0.p);float l=dot(n,n);if(l<1e-10f)continue;
    n=n/std::sqrt(l);
    u32 col=0,slice=0;
    RayMesh9::Attr attr{};
    if(v0.atlas.y>=0.f){
     u32 c=u32(std::lround(v0.atlas.x));
     col=((c>>16)&255u)|(((c>>8)&255u)<<8)|((c&255u)<<16);
     u32 part=u32(v0.atlas.y);if(part<wardrobe.size())slice=wardrobe[part];
     if(slice){
      const GPUVertex7* face[]={&v0,&v1,&v2};
      float x=std::floor(v0.uv.x),y=std::floor(v0.uv.y);
      for(int k=0;k<3;k++)attr.uv[k]=RayMesh9::half(face[k]->uv.x-x)|(RayMesh9::half(face[k]->uv.y-y)<<16);
     }
    }else{
     col=RayMesh9::packLinearColor({v0.uv.x,v0.uv.y,v0.atlas.x});
    }
    vp[usedTris*3]=v0.p;vp[usedTris*3+1]=v1.p;vp[usedTris*3+2]=v2.p;
    attr.normal=RayMesh9::packNormal(n);attr.material=col|(slice<<24)|(v0.atlas.y>=0?0x80000000u:0u);
    ap[usedTris]=attr;
    usedTris++;
   }
  }
  D3D12_RAYTRACING_INSTANCE_DESC* inst=tlasInstPtr[slotIdx];
  std::memcpy(inst,staticInstances,staticCount*sizeof(D3D12_RAYTRACING_INSTANCE_DESC));
  UINT numInst=staticCount;inst[numInst]={};
  if(usedTris){
   D3D12_RAYTRACING_GEOMETRY_DESC ageom{};ageom.Type=D3D12_RAYTRACING_GEOMETRY_TYPE_TRIANGLES;
   ageom.Flags=D3D12_RAYTRACING_GEOMETRY_FLAG_OPAQUE;ageom.Triangles.VertexFormat=DXGI_FORMAT_R32G32B32_FLOAT;
   ageom.Triangles.VertexCount=usedTris*3;ageom.Triangles.VertexBuffer={actorVerts[slotIdx]->GetGPUVirtualAddress(),sizeof(V3)};
   D3D12_BUILD_RAYTRACING_ACCELERATION_STRUCTURE_INPUTS ain{};
   ain.Type=D3D12_RAYTRACING_ACCELERATION_STRUCTURE_TYPE_BOTTOM_LEVEL;
   ain.Flags=D3D12_RAYTRACING_ACCELERATION_STRUCTURE_BUILD_FLAG_PREFER_FAST_BUILD;
   ain.NumDescs=1;ain.DescsLayout=D3D12_ELEMENTS_LAYOUT_ARRAY;ain.pGeometryDescs=&ageom;
   D3D12_BUILD_RAYTRACING_ACCELERATION_STRUCTURE_DESC ab{};
   ab.Inputs=ain;ab.DestAccelerationStructureData=actorBlas->GetGPUVirtualAddress();
   ab.ScratchAccelerationStructureData=actorScratch->GetGPUVirtualAddress();
   list->BuildRaytracingAccelerationStructure(&ab,0,nullptr);uav(actorBlas);
   inst[numInst].Transform[0][0]=inst[numInst].Transform[1][1]=inst[numInst].Transform[2][2]=1;
   inst[numInst].InstanceID=0x800000u;inst[numInst].InstanceMask=0x04;inst[numInst].AccelerationStructure=actorBlas->GetGPUVirtualAddress();
   numInst++;
  }
  D3D12_BUILD_RAYTRACING_ACCELERATION_STRUCTURE_INPUTS tin{};
  tin.Type=D3D12_RAYTRACING_ACCELERATION_STRUCTURE_TYPE_TOP_LEVEL;
  tin.Flags=D3D12_RAYTRACING_ACCELERATION_STRUCTURE_BUILD_FLAG_PREFER_FAST_TRACE;
  tin.NumDescs=numInst;tin.DescsLayout=D3D12_ELEMENTS_LAYOUT_ARRAY;
  tin.InstanceDescs=tlasInst[slotIdx]->GetGPUVirtualAddress();
  D3D12_BUILD_RAYTRACING_ACCELERATION_STRUCTURE_DESC tb{};
  tb.Inputs=tin;tb.DestAccelerationStructureData=tlas->GetGPUVirtualAddress();
  tb.ScratchAccelerationStructureData=tlasScratch->GetGPUVirtualAddress();
  list->BuildRaytracingAccelerationStructure(&tb,0,nullptr);uav(tlas);

  bool keep=valid&&last.grid.x==v.grid.x&&last.grid.y==v.grid.y&&last.eye.w==v.eye.w&&dot(last.forward.xyz(),v.forward.xyz())>.87f
    &&len(last.eye.xyz()-v.eye.xyz())<1.45f&&dot(last.sun.xyz(),v.sun.xyz())>.99998f&&std::abs(last.direct.w-v.direct.w)<.085f
    &&std::abs(last.ambient.w-v.ambient.w)<.085f&&last.grid.w==v.grid.w&&std::abs(last.right.w-v.right.w)<.04f;
  v.jitter.z=last.jitter.x;v.jitter.w=last.jitter.y;
  v.prevEye={last.eye.xyz(),keep?1.f:0.f};v.prevRight=last.right;v.prevUp=last.up;
  // XYZ are history projection axes. W retains simulation seconds, not
  // the stochastic sequence: rain rings must stay still in a photograph.
  v.prevForward={last.forward.xyz(),v.forward.w};// Repeat a short stratified lighting sequence within the history window.
  // Photos retain the independent long sequence; buffer fences use full seq.
  v.forward.w=float(seq%(stillPhoto?4096u:8u));
  v.grid.z=float(maxW);last=v;valid=true;
  auto& curr=history[seq%2];auto& prev=history[(seq+1)%2];
  ID3D12DescriptorHeap* heaps[]={descriptors.Get()};list->SetDescriptorHeaps(1,heaps);
  *framePtr[slotIdx]=v;
  list->SetComputeRootSignature(root.Get());list->SetComputeRootConstantBufferView(0,frameCB[slotIdx]->GetGPUVirtualAddress());
  list->SetComputeRootDescriptorTable(7,textures);
  list->SetComputeRootConstantBufferView(9,panelData->GetGPUVirtualAddress());
  list->SetComputeRootShaderResourceView(8,rayMaterials->GetGPUVirtualAddress());
  list->SetComputeRootShaderResourceView(10,venueBuffer->GetGPUVirtualAddress());
  list->SetComputeRootShaderResourceView(1,tlas->GetGPUVirtualAddress());
  list->SetComputeRootShaderResourceView(2,triAttrs->GetGPUVirtualAddress());
  list->SetComputeRootUnorderedAccessView(3,curr->GetGPUVirtualAddress());
  list->SetComputeRootUnorderedAccessView(4,prev->GetGPUVirtualAddress());
  list->SetComputeRootDescriptorTable(5,s.gpu);
  list->SetComputeRootShaderResourceView(6,actorAttrs[slotIdx]->GetGPUVirtualAddress());
  barrier(s.result,D3D12_RESOURCE_STATE_COMMON,D3D12_RESOURCE_STATE_UNORDERED_ACCESS);
  UINT w=(UINT(v.grid.x)+7)/8,h=(UINT(v.grid.y)+7)/8;
  list->Dispatch(w,h,1);uav(curr);list->SetPipelineState(filter.Get());list->Dispatch(w,h,1);uav(curr);uav(prev);
  barrier(s.result,D3D12_RESOURCE_STATE_UNORDERED_ACCESS,D3D12_RESOURCE_STATE_COMMON);
  close(++counter);s.stamp=counter;seq++;return s;
 }
 void acquire(const Slot&s){check7(ctx->Wait(ready.Get(),s.stamp),"D3D11 wait for DXR lighting");}
 void release(const Slot&s){check7(ctx->Signal(finished.Get(),s.stamp),"D3D11 release DXR lighting");}
};
