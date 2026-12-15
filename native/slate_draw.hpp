#pragma once
// The immutable classroom remains shared. Allocate just one R8 mask for
// each board actually used, and stream the pad and four movable sticks.
namespace fixtures12 {
struct SlateDraw {
 struct Layer { Tex7 texture;SR7 view;u32 version=0; };
 std::array<Layer,total> layers{};
 std::array<Piece7,rooms> tray{};
 u32 revision=0;
 bool upload(GPU7& gpu,const Eraser& e){
  if(revision==e.revision)return false;
  for(int id=0;id<total;id++){
   const auto& s=e.slate[id];auto& l=layers[id];if(s.version==l.version)continue;
   auto& b=Eraser::face(id);
   if(!l.texture){
    D3D11_TEXTURE2D_DESC desc{};desc.Width=b.cols;desc.Height=b.rows;
    desc.Format=DXGI_FORMAT_R8_UNORM;desc.MipLevels=desc.ArraySize=desc.SampleDesc.Count=1;
    desc.Usage=D3D11_USAGE_DEFAULT;desc.BindFlags=D3D11_BIND_SHADER_RESOURCE;
    check7(gpu.dev->CreateTexture2D(&desc,nullptr,l.texture.GetAddressOf()),"Slate mask");
    check7(gpu.dev->CreateShaderResourceView(l.texture.Get(),nullptr,l.view.GetAddressOf()),"Slate mask view");
   }
   gpu.ctx->UpdateSubresource(l.texture.Get(),0,nullptr,s.mask.data(),b.cols,0);
   l.version=s.version;
  }
  revision=e.revision;return true;
 }
 using V=GPUVertex7;
 vector<V> pad;
 Buf7 vb;
 int previous=-2,previousTool=-1;
 V3 last{};
 static constexpr int ring=20,perPad=ring*6*6;
 static constexpr int sides=12,perStick=sides*6*5,perRoom=perPad+4*perStick;
 // Rounded footprint and bevels match the board-space brush. Height runs
 // from the contact side through felt and rubber to the moulded handle.
 void shape(V3 center,V3 right,V3 up,V3 away,Bounds7& bounds){
  struct Row {float h,inset,slope;};
  constexpr Row row[]={{0,.001f,-.38f},{.003f,0,0},{.009f,0,0},
                       {.012f,.0025f,0},{.031f,.0025f,.16f},{.036f,.007f,.95f}};
  auto vertex=[&](int i,int j,bool cap=false){
   i%=ring;int k=i/5;float a=PI7*.5f*(k+(i%5)*.25f);
   float dx=std::cos(a),dy=std::sin(a),r=.010f-row[j].inset;
   float x=(k==0||k==3?1.f:-1.f)*(Eraser::halfZ-.010f)+r*dx;
   float y=(k<2?1.f:-1.f)*(Eraser::halfY-.010f)+r*dy;
   V3 p=center+right*x+up*y+away*row[j].h;
   V3 n=cap?away*(j?1.f:-1.f):unit(right*dx+up*dy+away*row[j].slope);
   bounds.add(p);return V{p,n,{x,y},{-23.f,row[j].h}};
  };
  for(int i=0;i<ring;i++){
   for(int j=0;j<5;j++){
    auto a=vertex(i,j),b=vertex(i+1,j),c=vertex(i+1,j+1),d=vertex(i,j+1);
    pad.insert(pad.end(),{a,b,c,a,c,d});
   }
   for(int j:{0,5}){
    V centre={center+away*row[j].h,away*(j?1.f:-1.f),{0,0},{-23.f,row[j].h}};
    pad.insert(pad.end(),{centre,vertex(i,j,true),vertex(i+1,j,true)});
   }
  }
 }
 void stick(V3 tip,V3 axis,int tool,Bounds7& bounds){
  // A worn writing tip, straight shaft and small chamfer at the far end.
  struct Section {float along,radius,slope;};
  constexpr Section profile[]={{0,.0045f,-.65f},{.006f,.0087f,-.25f},{.009f,.0095f,0},
                              {.094f,.0095f,0},{.097f,.0075f,.55f}};
  V3 u=unit(cross({0,1,0},axis)),v=cross(axis,u);
  V2 tag={-24.f,float(tool)};
  auto vertex=[&](int i,int j,bool cap=false){
   float a=2*PI7*(i%sides)/sides;auto s=profile[j];
   V3 radial=u*std::cos(a)+v*std::sin(a);
   V3 p=tip+axis*s.along+radial*s.radius;bounds.add(p);
   V3 n=cap?axis*(j?1.f:-1.f):unit(radial+axis*s.slope);
   return V{p,n,{s.along,a},tag};
  };
  for(int i=0;i<sides;i++){
   for(int j=0;j<4;j++){
    auto a=vertex(i,j),b=vertex(i+1,j),c=vertex(i+1,j+1),d=vertex(i,j+1);
    pad.insert(pad.end(),{a,b,c,a,c,d});
   }
   for(int j:{0,4}){
    V centre={tip+axis*profile[j].along,axis*(j?1.f:-1.f),{0,0},tag};
    auto a=vertex(i,j,true),b=vertex(i+1,j,true);
    if(!j)std::swap(a,b);
    pad.insert(pad.end(),{centre,a,b});
   }
  }
 }
 bool place(GPU7& gpu,const RoomActions& f,const Camera7& camera){
  int id=f.boardHeld()?f.held:-1;bool touching=id>=0&&f.eraser.contact==id;
  V3 point=touching?f.eraser.point:V3{};
  if(previous==id&&(id<0||(previousTool==f.tool&&touching&&len(point-last)<.00001f)))return false;
  previous=id;previousTool=f.tool;last=point;
  if(!vb){
   pad.reserve(rooms*perRoom);
   vb=gpu.newBuffer(u32(rooms*perRoom*sizeof(V)),D3D11_BIND_VERTEX_BUFFER,nullptr,true);
  }
  pad.clear();
  for(int r=0;r<rooms;r++){
   auto& b=tray[r].b;b={};
   int heldTool=id>=0&&id/Count==r?f.tool:-1;
   if(heldTool!=0){
    shape(shift(r)+V3(27.113f,6.481f,-19.16f),{0,0,1},{1,0,0},{0,1,0},b);
   }else if(touching){
    float sign=id%Count==Blackboard?-1.f:1.f;
    V3 out={sign,0,0};
    shape(shift(r)+point+out*.004f,{0,0,-sign},{0,1,0},out,b);
   }else{
    // Held clear of the slate: show the picked-up tool near the hand.
    V3 x=camera.right.xyz(),y=camera.up.xyz(),z=camera.fwd.xyz();
    shape(camera.eye.xyz()+z*.67f+x*.14f-y*.112f,x,y,-z,b);
   }
   for(int t=1;t<=4;t++){
    if(t!=heldTool){
     V3 axis=unit({.08f,0,1});
     stick(shift(r)+V3(27.107f,6.491f,Eraser::chalkZ[t-1])-axis*.0485f,axis,t,b);
    }else if(touching){
     float sign=id%Count==Blackboard?-1.f:1.f;
     V3 out={sign,0,0};
     stick(shift(r)+point+out*.005f,unit({sign,-.63f,-sign*.76f}),t,b);
    }else{
     V3 x=camera.right.xyz(),y=camera.up.xyz(),z=camera.fwd.xyz();
     stick(camera.eye.xyz()+z*.50f+x*.064f-y*.046f,unit(x*.81f-y*.69f-z*.43f),t,b);
    }
   }
  }
  assert(pad.size()==rooms*perRoom);
  gpu.update(vb,pad.data(),pad.size()*sizeof(V));return true;
 }
 void draw(GPU7& gpu,const Camera7& camera){
  auto* ctx=gpu.ctx.Get();UINT stride=sizeof(V),offset=0;
  ctx->IASetVertexBuffers(0,1,vb.GetAddressOf(),&stride,&offset);
  for(int r=0;r<rooms;r++){
   auto& s=tray[r];if(!camera.sees(s.b)||len(s.b.center()-camera.eye.xyz())>23.f)continue;
   ID3D11ShaderResourceView* views[]={s.base.Get(),s.norm.Get()};ctx->PSSetShaderResources(0,2,views);
   ctx->VSSetConstantBuffers(1,1,s.cb.GetAddressOf());ctx->PSSetConstantBuffers(1,1,s.cb.GetAddressOf());
   ctx->Draw(perRoom,perRoom*r);
  }
 }
};
} // namespace fixtures12
