// Methods of RayBridge9. Textures are uploaded once; there is no GPU-to-CPU
// readback or JPG decode in the game loop. Only compute queue states are used.
struct UploadView { const void* bytes; size_t pitch; };
Resource uploadImage(Resource& dst,UINT slot,DXGI_FORMAT format,UINT w,UINT h,UINT layers,UINT levels,const vector<UploadView>& data){
 if(data.size()!=size_t(layers)*levels||!layers||layers>128)throw std::runtime_error("DXR image dimensions");
 D3D12_RESOURCE_DESC d{};d.Dimension=D3D12_RESOURCE_DIMENSION_TEXTURE2D;d.Width=w;d.Height=h;
 d.DepthOrArraySize=UINT16(layers);d.MipLevels=UINT16(levels);d.SampleDesc.Count=1;d.Format=format;
 D3D12_HEAP_PROPERTIES heap{};heap.Type=D3D12_HEAP_TYPE_DEFAULT;heap.CreationNodeMask=heap.VisibleNodeMask=1;
 check7(dev->CreateCommittedResource(&heap,D3D12_HEAP_FLAG_NONE,&d,D3D12_RESOURCE_STATE_COPY_DEST,nullptr,IID_PPV_ARGS(dst.GetAddressOf())),"DXR image");
 vector<D3D12_PLACED_SUBRESOURCE_FOOTPRINT> layouts(data.size());
 vector<UINT> rows(data.size());vector<UINT64> strides(data.size());UINT64 bytes=0;
 dev->GetCopyableFootprints(&d,0,UINT(data.size()),0,layouts.data(),rows.data(),strides.data(),&bytes);
 if(!bytes||bytes>512ull*1024*1024)throw std::runtime_error("DXR image budget");
 auto st=buffer(bytes,D3D12_RESOURCE_STATE_GENERIC_READ,true);memory+=bytes;
 void* mapped=nullptr;D3D12_RANGE none{};check7(st->Map(0,&none,&mapped),"Map ray image");
 for(UINT sub=0;sub<data.size();++sub){
  auto l=layouts[sub];
  if(strides[sub]!=data[sub].pitch)throw std::runtime_error("DXR source stride mismatch");
  for(UINT y=0;y<rows[sub];y++)
   std::memcpy(static_cast<u8*>(mapped)+l.Offset+y*l.Footprint.RowPitch,static_cast<const u8*>(data[sub].bytes)+y*data[sub].pitch,data[sub].pitch);
 }
 st->Unmap(0,nullptr);
 for(UINT sub=0;sub<data.size();sub++){
  D3D12_TEXTURE_COPY_LOCATION src{},dest{};
  src.pResource=st.Get();src.Type=D3D12_TEXTURE_COPY_TYPE_PLACED_FOOTPRINT;src.PlacedFootprint=layouts[sub];
  dest.pResource=dst.Get();dest.Type=D3D12_TEXTURE_COPY_TYPE_SUBRESOURCE_INDEX;dest.SubresourceIndex=sub;
  list->CopyTextureRegion(&dest,0,0,0,&src,nullptr);
 }
 barrier(dst,D3D12_RESOURCE_STATE_COPY_DEST,D3D12_RESOURCE_STATE_NON_PIXEL_SHADER_RESOURCE);
 auto cpu=descriptors->GetCPUDescriptorHandleForHeapStart();
 cpu.ptr+=SIZE_T(slots+slot)*dev->GetDescriptorHandleIncrementSize(D3D12_DESCRIPTOR_HEAP_TYPE_CBV_SRV_UAV);
 D3D12_SHADER_RESOURCE_VIEW_DESC view{};view.Format=format;view.Shader4ComponentMapping=D3D12_DEFAULT_SHADER_4_COMPONENT_MAPPING;
 if(slot==0||slot==3){
  view.ViewDimension=D3D12_SRV_DIMENSION_TEXTURE2DARRAY;
  view.Texture2DArray.ArraySize=layers;view.Texture2DArray.MipLevels=levels;
 }else{view.ViewDimension=D3D12_SRV_DIMENSION_TEXTURE2D;view.Texture2D.MipLevels=levels;}
 dev->CreateShaderResourceView(dst.Get(),&view,cpu);
 return st;
}
void uploadScene(const SurfaceBank11& bank,const vector<u8>& light){
 vector<UploadView> tiles;
 for(size_t k=0;k<bank.rays.subresources.size();k++){
  const auto& image=bank.rays.subresources[k];u32 dim=RayTiles11::dim>>(k%RayTiles11::levels);
  tiles.push_back({image.data.data(),dim*4});
 }
 auto colorUpload=uploadImage(rayColor,0,DXGI_FORMAT_R8G8B8A8_UNORM_SRGB,RayTiles11::dim,RayTiles11::dim,bank.rays.count(),RayTiles11::levels,tiles);
 vector<UploadView> normals;
 for(size_t k=0;k<bank.details.subresources.size();k++){
  const auto& image=bank.details.subresources[k];u32 dim=RayTiles11::dim>>(k%RayTiles11::levels);
  normals.push_back({image.data.data(),dim*4});
 }
 auto detailUpload=uploadImage(rayDetail,3,DXGI_FORMAT_R8G8B8A8_UNORM,RayTiles11::dim,RayTiles11::dim,bank.details.count(),RayTiles11::levels,normals);
 Resource lightUpload;
 if(light.size()>=8&&!std::memcmp(light.data(),"GXBC",4)){
  u32 n;std::memcpy(&n,light.data()+4,4);
  if(n<4||n>16384||n%4||light.size()!=8+size_t(n)*n)throw std::runtime_error("Ray light atlas dimensions");
  lightUpload=uploadImage(rayLight,1,DXGI_FORMAT_BC7_UNORM,n,n,1,1,{{light.data()+8,n*4u}});
 }else{
  // Compatibility with GXP8 JPEG lightmaps: primary lighting still uses WIC.
  u32 neutral=0xff1890df;
  lightUpload=uploadImage(rayLight,1,DXGI_FORMAT_R8G8B8A8_UNORM,1,1,1,1,{{&neutral,4}});
 }
 auto& sky=bank.sky;
 auto skyUpload=uploadImage(raySky,2,DXGI_FORMAT_R32G32B32A32_FLOAT,sky.w,sky.h,1,1,{{sky.pixels.data(),sky.w*sizeof(V4)}});
 close(++counter);waitCpu(counter);
 check7(ring[0].alloc->Reset(),"Reset image allocator");
 check7(list->Reset(ring[0].alloc.Get(),nullptr),"Reset image commands");
 std::cout<<"DXR hit shading: "<<bank.rays.count()<<" colour + "<<bank.details.count()<<" normal/AO/roughness mip chains / light atlas / RGBE sky\n";
}
