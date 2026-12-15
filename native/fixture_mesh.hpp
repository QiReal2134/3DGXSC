#pragma once
#include "slate_draw.hpp"
#include "fans.hpp"
// Decompose only the annotated CL8H prototype. The campus stays immutable;
// the other seven bays reuse the same triangle templates and their own CBs.
namespace fixtures12 {
struct Mesh {
 using V=GPUVertex7;
 struct Part {int kind,sign;vector<V> verts;};
 struct Batch {
  Piece7 surface;
  int id,sign;
  u32 source,first,capacity,n=0;
  float last=-1;
 };
 vector<V> base,live;
 vector<Batch> draws;
 // Keep the pleated meshes indexed. Each panel and trim has a small
 // independent vertex stream; only the moving cloth needs a new upload.
 struct ClothSource {
  int kind;string material;bool braid;
  vector<V> verts;vector<FaceIdx7> faces;Buf7 ib;
 };
 struct ClothPanel {
  Piece7 surface;int id;u32 source;
  float last=-1;vector<V> posed;Buf7 vb;
 };
 vector<ClothSource> cloth;
 vector<ClothPanel> curtains;
 Fans fans;
 SlateDraw slate;
 Buf7 vb;
 u32 revision=0;
 bool pendingShadow=false;
 static void quad(vector<V>& out,V a,V b,V c,V d){
  out.insert(out.end(),{a,b,c,a,c,d});
 }
 // Split the original pane along the authored meeting rails, preserving
 // UV scale. The fixed surround remains in the static ray and physics mesh.
 static void glass(Piece7& p,vector<V>& verts,vector<FaceIdx7>& idx,vector<Part>& parts){
  auto& m=p.m;
  if(m.nv!=12||m.nt!=6)throw std::runtime_error("Unexpected classroom glazing");
  std::array<V,12> src;std::copy_n(verts.data()+p.offset,12,src.data());
  verts.resize(p.offset);idx.resize(p.start/3);
  for(int i=0;i<3;++i){
   auto a=src[i*4+2],b=src[i*4];float x0=a.p.x,x1=b.p.x,y0=a.p.y,y1=b.p.y;
   float x=(x0+x1)*.5f;int k=WindowA+int(std::lround((25.45f-x)/3.45f));
   if(k<WindowA||k>WindowC||std::abs(mid(k)-x)>.001f)throw std::runtime_error("Classroom sash datum");
   auto at=[&](float u,float v,float inset){
    V t=a;t.p={u,v,a.p.z+inset};
    t.uv={mix7(a.uv.x,b.uv.x,(u-x0)/(x1-x0)),mix7(a.uv.y,b.uv.y,(v-y0)/(y1-y0))};
    return t;
   };
   auto pane=[&](float l,float r,float bot,float top,int sign=0){
    float z=sign?.006f:0;
    V tr=at(r,top,z),tl=at(l,top,z),bl=at(l,bot,z),br=at(r,bot,z);
    if(sign){parts.push_back({k,sign,{}});quad(parts.back().verts,tr,tl,bl,br);}
    else{
     u32 j=u32(verts.size()-p.offset);
     verts.insert(verts.end(),{tr,tl,bl,br});idx.insert(idx.end(),{{j,j+1,j+2},{j,j+2,j+3}});
    }
   };
   pane(x0,x1,high,y1);pane(x0,x1,y0,low);pane(x0,x-halfPane,low,high);pane(x+halfPane,x1,low,high);
   pane(x-halfPane,x,low,high,-1);pane(x,x+halfPane,low,high,1);
  }
  m.nv=u32(verts.size()-p.offset);m.nt=u32(idx.size()-p.start/3);
 }
 void fabric(Piece7& p,const vector<V>& verts,vector<FaceIdx7>& idx){
  auto& m=p.m;bool braid=m.is("curtainBraid");
  constexpr u32 cols=Drapery::columns;
  u32 count=cols*(braid?2:Drapery::rows),first=u32(cloth.size());
  if(m.nv%count||idx.size()!=p.start/3+m.nt)throw std::runtime_error("Classroom curtain range");
  for(u32 i=0;i<m.nv;i+=count){
   auto src=verts.data()+p.offset+i;float x=src->p.x;
   int w=int(std::lround((25.45f-x)/3.45f));
   int k=CurtainAL+2*w+(x>mid(WindowA+w));
   if(!isCurtain(k))throw std::runtime_error("Classroom curtain datum");
   cloth.push_back({k,m.material,braid,{},{},{}});
   cloth.back().verts.assign(src,src+count);
   if(!braid){
    auto& profile=drapery[k-CurtainAL];
    for(size_t j=0;j<std::size(Drapery::samples);j++){
     auto row=src+Drapery::samples[j]*cols;
     profile.edge[j][0]=row[0].p;profile.edge[j][1]=row[cols-1].p;
    }
    profile.ready=true;
   }
  }
  // The woven bands replace some rows of the main sheet. Retain the
  // authored topology rather than assuming equal triangle counts.
  for(u32 i=0;i<m.nt;i++){
   auto f=idx[p.start/3+i];u32 g=f.a/count,base=g*count;
   if(f.b/count!=g||f.c/count!=g)throw std::runtime_error("Joined classroom curtains");
   cloth[first+g].faces.push_back({f.a-base,f.b-base,f.c-base});
  }
  idx.resize(p.start/3);m.nt=0;
 }
 vector<Part> extract(Piece7& p,vector<V>& verts,vector<FaceIdx7>& idx){
  vector<Part> parts;auto& m=p.m;
  if(!m.pref("CL8H"))return parts;
  fans.extract(p,verts,idx);
  bool front=m.pref("CL8H · 04"),window=m.pref("CL8H · 02"),outer=m.pref("CL8H · 12");
  if(window&&(m.is("blind")||m.is("blind2")||m.is("curtainBraid"))){
   fabric(p,verts,idx);return parts;
  }
  if(window&&m.is("day")){glass(p,verts,idx,parts);return parts;}
  // Keep the backing and its contact surface intact. A clean slate runs
  // over the mural; a dark face in front of the raised ink blanks the LCD.
  if(front&&(m.is("chalkGreen")||m.is("bakelite"))){
   bool board=m.is("chalkGreen");int k=board?Mural:Display;
   // The original light chart includes silhouettes of the raised equation.
   // Use the live classroom lighting on this face, otherwise erased letters
   // remain visible as dark shapes even with temporal AA switched off.
   if(board)for(u32 i=0;i<m.nv;i++){
    auto& v=verts[p.offset+i];if(v.n.x<-.99f)v.atlas={-1,-1};
   }
   float x=board?16.677f:27.194f,l=board?-22.7395f:-22.949f,r=board?-18.2545f:-20.713f;
   float bot=board?6.533f:6.554f,top=board?7.863f:7.794f;
   auto at=[&](float z,float y){return V{{x,y,z},{board?1.f:-1.f,0,0},{(z-l)/(r-l),(top-y)/(top-bot)},{-1,-1}};};
   parts.push_back({k,0,{}});
   if(!board)std::swap(l,r);
   quad(parts.back().verts,at(l,bot),at(l,top),at(r,top),at(r,bot));
   if(board){
    // A coplanar pigment layer in front of the raised chalk. Empty texels
    // are discarded, so the original slate and its lighting stay intact.
    auto& f=Eraser::front;
    auto ink=[&](float u,float v){
     return V{{27.166f,f.y0+v*f.height,f.z0+u*f.width},{-1,0,0},{u,1-v},{-1,-1}};
    };
    parts.push_back({Blackboard,2,{}});
    quad(parts.back().verts,ink(1,0),ink(1,1),ink(0,1),ink(0,0));
   }
   return parts;
  }
  bool door=m.pref("CL8H · 03")&&(m.is("sheet")||m.is("silver")||m.is("classTransom"));
  bool bar=(window||outer)&&m.is("stile"),lever=window&&(m.is("silver")||m.is("sash"));
  bool writing=front&&m.is("chalkPad"),pad=front&&m.is("felt");
  if(!door&&!bar&&!lever&&!writing&&!pad)return parts;
  auto* v=verts.data()+p.offset;auto* ids=idx.data()+p.start/3;u32 keep=0;
  auto emit=[&](int k,int sign,V a,V b,V c){
   for(auto& part:parts)if(part.kind==k&&part.sign==sign){
    part.verts.insert(part.verts.end(),{a,b,c});return;
   }
   parts.push_back({k,sign,{a,b,c}});
  };
  for(u32 j=0;j<m.nt;j++){
   auto f=ids[j];V a=v[f.a],b=v[f.b],c=v[f.c];
   auto all=[&](auto test){return test(a.p)&&test(b.p)&&test(c.p);};
   bool taken=false;
   if(door){
    for(int k=FrontDoor;k<=BackDoor;k++)
     if(all([&](V3 q){return std::abs(q.x-hinge(k).x)<.115f&&q.z>=-16.174f&&q.y<7.66f;})){
      // Bring only the latch edge to the jamb; preserve hinge and hardware.
      if(m.is("sheet"))for(auto t:{&a,&b,&c})if(t->p.z> -14.97f)t->p.z=hingeZ+leafSpan;
      emit(k,0,a,b,c);taken=true;break;
     }
   }else if(pad){
    taken=all([](V3 q){return q.y<6.60f&&q.z> -19.6f;});
   }else if(writing){
    if(all([](V3 q){return q.y>6.65f;})){emit(Blackboard,0,a,b,c);taken=true;}
    else if(all([](V3 q){return q.y<6.60f;}))taken=true; // replaced by movable sticks
   }else{
    for(int k=WindowA;k<=WindowC;k++){
     float x=mid(k);
     if(!all([&](V3 q){return std::abs(q.x-x)<(bar?.025f:.10f);}))continue;
     if(bar){
      // Each half keeps a finished edge when the two latches separate.
      for(int s:{-1,1}){
       auto split=[&](V t){t.p.x=x+(t.p.x-x)*.5f+s*.0101f;return t;};
       emit(k,s,split(a),split(b),split(c));
      }
     }else emit(k,a.p.x+b.p.x+c.p.x<3*x?-1:1,a,b,c);
     taken=true;break;
    }
   }
   if(!taken)ids[keep++]=f;
  }
  if(pad&&m.nt-keep!=12)throw std::runtime_error("Classroom tray geometry");
  m.nt=keep;
  return parts;
 }
 void instance(const Piece7& p,int room,const vector<Part>& parts){
  fans.instance(p,room);
  if(p.m.pref("CL8H · 02"))for(u32 i=0;i<cloth.size();i++){
   auto& src=cloth[i];
   if(src.material==p.m.material)curtains.push_back({p,room*Count+src.kind,i,-1,{},{}});
  }
  if(p.m.pref("CL8H · 04")&&p.m.is("felt"))slate.tray[room]=p;
  for(auto& part:parts){
   u32 n=u32(part.verts.size()),src=u32(base.size());
   if(room==0)base.insert(base.end(),part.verts.begin(),part.verts.end());
   else src=draws[draws.size()-parts.size()].source;
   draws.push_back({p,room*Count+part.kind,part.sign,src,u32(live.size()),n});
   live.resize(live.size()+n);
  }
 }
 void create(GPU7& gpu){
  std::array<u32,Count> stats{};
  fans.create(gpu);stats[Fan]=fans.triangles();
  for(auto& src:cloth){
   stats[src.kind]+=u32(src.faces.size());
   src.ib=gpu.newBuffer(u32(src.faces.size()*sizeof(FaceIdx7)),D3D11_BIND_INDEX_BUFFER,src.faces.data());
  }
  for(auto& panel:curtains){
   panel.posed.resize(cloth[panel.source].verts.size());
   panel.vb=gpu.newBuffer(u32(panel.posed.size()*sizeof(V)),D3D11_BIND_VERTEX_BUFFER,nullptr,true);
  }
  for(auto& d:draws)if(d.id<Count)stats[d.id]+=d.capacity/3;
  std::cout<<"Classroom moving triangles per bay:";
  for(auto n:stats){std::cout<<" "<<n;if(!n)throw std::runtime_error("Missing classroom interaction geometry");}
  std::cout<<" / "<<rooms<<" bays, dynamic VB "<<live.size()*sizeof(V)<<" bytes\n";
  vb=gpu.newBuffer(u32(live.size()*sizeof(V)),D3D11_BIND_VERTEX_BUFFER,nullptr,true);
 }
 bool sync(GPU7& gpu,const RoomActions& f,bool& shadowOK,const Camera7& view){
  bool changed=slate.upload(gpu,f.eraser);
  changed=slate.place(gpu,f,view)||changed;
  changed=fans.sync(gpu,f,view)||changed;
  if(f.revision==revision)return changed;
  bool moving=false,updateMain=false;
  for(auto& panel:curtains){
   auto& s=f.state[panel.id];moving|=s.moving();
   if(s.phase==panel.last)continue;
   if(panel.last>=0)pendingShadow=true;
   panel.last=s.phase;panel.surface.b={};
   auto& src=cloth[panel.source].verts;V3 off=shift(panel.id/Count);
   constexpr u32 cols=Drapery::columns;
   for(u32 row=0;row<src.size();row+=cols){
    float width=std::abs(src[row+cols-1].p.x-src[row].p.x);
    float nx=width/mix7(width,1.355f,s.phase);
    for(u32 i=0;i<cols;i++){
     auto v=src[row+i];
     v.p=curtainPose(panel.id%Count,v.p,float(i)/(cols-1),s.phase)+off;
     v.n.x*=nx;v.n=unit(v.n);v.atlas={-1,-1};
     panel.surface.b.add(v.p);panel.posed[row+i]=v;
    }
   }
   gpu.update(panel.vb,panel.posed.data(),panel.posed.size()*sizeof(V));
  }
  for(auto& d:draws){
   auto& s=f.state[d.id];int k=d.id%Count;
   moving|=s.moving()&&k<=WindowC;
   if(s.phase==d.last)continue;
   updateMain=true;
   if(k<=WindowC&&d.last>=0)pendingShadow=true;
   d.last=s.phase;d.n=0;d.surface.b={};
   if(k==Display&&s.phase<.5f)continue;
   V3 off=shift(d.id/Count);float t=s.phase;Leaf leaf(k,s.phase);
   auto append=[&](V v){
    if(k<=BackDoor){v.p=hinge(k)+leaf.turn(v.p-hinge(k));v.n=leaf.turn(v.n);}
    else if(k<=WindowC)v.p.x+=d.sign*slide*t;
    else if(k==Mural||k==Blackboard){
     auto uv=Eraser::face(d.id).uv(v.p.z,v.p.y);
     v.atlas={-(k==Mural?34.f:(d.sign==2?36.f:32.f))-uv.x,uv.y};
    }
    v.p+=off;d.surface.b.add(v.p);live[d.first+d.n++]=v;
   };
   for(u32 i=0;i<d.capacity;i+=3){
    auto p=base.data()+d.source+i;
    append(p[0]);append(p[1]);append(p[2]);
   }
  }
  if(updateMain)gpu.update(vb,live.data(),live.size()*sizeof(V));
  if(!moving&&pendingShadow){shadowOK=false;pendingShadow=false;}
  revision=f.revision;return true;
 }
 void bind(GPU7& gpu){
  UINT stride=sizeof(V),offset=0;gpu.ctx->IASetVertexBuffers(0,1,vb.GetAddressOf(),&stride,&offset);
 }
 void drawPanel(GPU7& gpu,ClothPanel& d){
  auto& src=cloth[d.source];UINT stride=sizeof(V),offset=0;
  gpu.ctx->IASetVertexBuffers(0,1,d.vb.GetAddressOf(),&stride,&offset);
  gpu.ctx->IASetIndexBuffer(src.ib.Get(),DXGI_FORMAT_R32_UINT,0);
  gpu.ctx->DrawIndexed(u32(src.faces.size()*3),0,0);
 }
 void draw(GPU7& gpu,const Camera7& v,bool glassPass){
  auto* ctx=gpu.ctx.Get();
  bind(gpu);
  for(auto& d:draws){
   auto& o=d.surface;
   if(!d.n||o.m.has(GLASS)!=glassPass||!v.sees(o.b))continue;
   V3 delta=o.b.center()-v.eye.xyz();
   float cutoff=d.id%Count>=Blackboard?36.f:95.f;
   if(dot(delta,delta)>cutoff*cutoff)continue;
   int k=d.id%Count;
   if(k==Blackboard||k==Mural){
    auto& mask=slate.layers[d.id].view;
    if((k==Mural||d.sign==2)&&!mask)continue;
    ctx->PSSetShaderResources(31,1,mask.GetAddressOf());
   }
   ID3D11ShaderResourceView* maps[]={o.base.Get(),o.norm.Get()};ctx->PSSetShaderResources(0,2,maps);
   ctx->VSSetConstantBuffers(1,1,o.cb.GetAddressOf());ctx->PSSetConstantBuffers(1,1,o.cb.GetAddressOf());
   ctx->Draw(d.n,d.first);
  }
  if(!glassPass){
   ID3D11ShaderResourceView* none=nullptr;ctx->PSSetShaderResources(31,1,&none);
   slate.draw(gpu,v);
   for(auto& panel:curtains){
    auto& o=panel.surface;V3 delta=o.b.center()-v.eye.xyz();
    if(dot(delta,delta)>95*95||!v.sees(o.b))continue;
    ID3D11ShaderResourceView* maps[]={o.base.Get(),o.norm.Get()};ctx->PSSetShaderResources(0,2,maps);
    ctx->VSSetConstantBuffers(1,1,o.cb.GetAddressOf());ctx->PSSetConstantBuffers(1,1,o.cb.GetAddressOf());
    drawPanel(gpu,panel);
   }
   fans.draw(gpu,v);
  }
 }
 void shadow(GPU7& gpu){
  bind(gpu);
  for(auto& d:draws)if(d.n&&d.id%Count<=WindowC&&!d.surface.m.has(GLASS|NO_SHADOW))
   gpu.ctx->Draw(d.n,d.first);
  for(auto& panel:curtains)if(!panel.surface.m.has(NO_SHADOW))drawPanel(gpu,panel);
 }
 void addRays(vector<V>& out,V3 eye,u32 capacity)const{
  fans.addRays(out,eye,capacity);
  // Coarse strips follow the live pleats without spending the actor ray
  // budget on every thread or the overlapping embroidered trim.
  constexpr int cols=Drapery::columns,step=6;
  constexpr u32 need=(std::size(Drapery::samples)-1)*((cols-1)/step)*6;
  for(int band=0;band<2;band++)for(auto& d:curtains){
   if(cloth[d.source].braid||out.size()+need>capacity)continue;
   V3 q=d.surface.b.center()-eye;float d2=dot(q,q);
   if(d2>18*18||(d2<8*8)!=(band==0))continue;
   auto rgb=d.surface.m.color;
   auto at=[&](int row,int col){
    auto v=d.posed[Drapery::samples[row]*cols+col];
    v.uv={rgb.x,rgb.y};v.atlas={rgb.z,-1};return v;
   };
   for(int row=1;row<int(std::size(Drapery::samples));row++)for(int col=step;col<cols;col+=step)
    quad(out,at(row,col),at(row,col-step),at(row-1,col-step),at(row-1,col));
  }
  // Transparent glazing uses the normal glass pass, not an opaque actor.
  // Budget the nearest room first and never trim an avatar or half a batch.
  for(int band=0;band<2;band++)for(auto& d:draws){
   // Only the intact board backing goes into the ray scene. Opaque
   // triangles without the mask would cast ghosts across cleared writing.
   if(d.id%Count==Blackboard||d.id%Count==Mural)continue;
   auto& m=d.surface.m;
   if(!d.n||m.has(GLASS)||d.n+out.size()>capacity)continue;
   V3 q=d.surface.b.center()-eye;float d2=dot(q,q);
   if(d2>18*18||(d2<8*8)!=(band==0)||(band&&m.is("silver")))continue;
   for(u32 j=0;j<d.n;j++){
    auto t=live[d.first+j];t.uv={m.color.x,m.color.y};t.atlas={m.color.z,-1};out.push_back(t);
   }
  }
 }
};
} // namespace fixtures12
