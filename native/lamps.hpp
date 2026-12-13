#pragma once
// A coarse 3D index of the campus's actual emissive fixtures. Each cell
// keeps three closest lights, not a full-buffer loop over hundreds of bulbs.
// Local irradiance is evaluated per visible surface in world space.
struct Lamps9 {
 static constexpr int X=96,Y=12,Z=96,slots=3;
 static constexpr float cell=2.f,dy=3.f;
 std::vector<V4> emitters;
 SR7 table;
 void collect(const Material7& m,const GPUVertex7*v){
  if(!m.has(LIT)||m.has(INTERIOR8|CITY7)||m.emission<1.35f||
     !(m.is("lamp")||m.is("b8Glow")||m.is("light")))return;
  for(u32 i=0;i+24<=m.nv;i+=24){
   Bounds7 b;for(u32 k=0;k<24;k++)b.add(v[i+k].p);
   auto p=b.center();auto ext=b.halfs();float span=len(ext);
   if(span>4.7f||p.y>25||p.y< -5.5f)continue;
   bool skip=false;
   for(auto& l:emitters){V3 d=l.xyz()-p;if(dot(d,d)<1.32f*1.32f){skip=true;break;}}
   if(skip)continue;
   float power=limit7((.38f+std::sqrt(span)*.9f)*(m.emission/2.85f),.53f,1.47f);
   if(p.y<1.29f&&p.y>0.f)power*=.58f;
   emitters.emplace_back(p,power);
  }
 }
 void upload(ID3D11Device* dev){
  vector<V4> grid(X*Y*Z*slots);
  vector<float> scores(grid.size(),1e8f);
  for(auto& e:emitters){
   V3 p=e.xyz();int tx=int((p.x+96)/cell),tz=int((p.z+96)/cell),ty=int((p.y+6)/dy);
   for(int z=std::max(0,tz-5);z<=std::min(Z-1,tz+5);z++)
   for(int y=std::max(0,ty-3);y<=std::min(Y-1,ty+3);y++)
   for(int x=std::max(0,tx-5);x<=std::min(X-1,tx+5);x++){
    V3 delta=p-V3((x+.5f)*cell-96,(y+.5f)*dy-6,(z+.5f)*cell-96);
    float d2=dot(delta,delta);if(d2>108)continue;
    float cost=(.8f+d2)/e.w;V4 candidate=e;
    int k=(y*Z*X+z*X+x)*slots;
    for(int j=k;j<k+slots;j++)if(cost<scores[j]){
      std::swap(cost,scores[j]);std::swap(candidate,grid[j]);
    }
   }
  }
  D3D11_TEXTURE2D_DESC d{};d.Width=X*slots;d.Height=Z*Y;d.ArraySize=d.MipLevels=d.SampleDesc.Count=1;
  d.Format=DXGI_FORMAT_R32G32B32A32_FLOAT;d.Usage=D3D11_USAGE_IMMUTABLE;d.BindFlags=D3D11_BIND_SHADER_RESOURCE;
  D3D11_SUBRESOURCE_DATA init{grid.data(),UINT(d.Width*sizeof(V4)),0};Tex7 tex;
  check7(dev->CreateTexture2D(&d,&init,tex.GetAddressOf()),"Campus lamp grid");
  check7(dev->CreateShaderResourceView(tex.Get(),nullptr,table.GetAddressOf()),"Campus lamp atlas");
  std::cout<<"Night lighting: "<<emitters.size()<<" fixture clusters; three lights per occupied cell\n";
 }
};
