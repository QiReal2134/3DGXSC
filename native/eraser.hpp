#pragma once
// Included inside fixtures12, after Kind. Coordinates are metres in the
// authored room, not pixels on the monitor. Each face owns its own history.
struct Eraser {
 static constexpr float halfZ=.0755f,halfY=.0385f;
 // Tool zero is the felt eraser; one through four are separate sticks.
 static constexpr float chalkZ[]={-20.388f,-20.253f,-18.748f,-18.557f};
 static constexpr float radius[]={.005f,.009f,.015f};
 struct Face {
  float z0,y0,width,height;
  int cols,rows;
  V2 uv(float z,float y)const{return {(z-z0)/width,(y-y0)/height};}
 };
 static constexpr Face front{-20.6625f,6.505f,2.395f,1.323f,768,424};
 static constexpr Face rear{-22.7395f,6.533f,4.485f,1.330f,1440,426};
 static constexpr u32 indexMask=(1u<<20)-1;
 static_assert(front.cols*front.rows<=indexMask&&rear.cols*rear.rows<=indexMask);
 static const Face& face(int id){return id%Count==Mural?rear:front;}
 struct Slate {
  vector<u8> mask;
  vector<vector<u32>> history;
  size_t cursor=0;
  u32 version=0,cleared=0;
  void put(u32 i,u8 code){
   if(mask[i]==1)--cleared;
   if(code==1)++cleared;
   mask[i]=code;
  }
 };
 std::array<Slate,total> slate{};
 int contact=-1;
 V3 point{};
 u32 revision=0;
 bool started=false;
 int lastNib=-1;
 u8 valueAt(int id,float z,float y)const{
  auto& m=slate[id].mask;
  if(m.empty())return 0;
  auto& b=face(id);V2 uv=b.uv(z,y);
  int x=int(uv.x*b.cols),row=int(uv.y*b.rows);
  if(uv.x<0||uv.y<0||x>=b.cols||row>=b.rows)return 0;
  return m[row*b.cols+x];
 }
 float erasure(int id,float z,float y)const{return valueAt(id,z,y)==1?1.f:0.f;}
 u32 erasedCount(int id)const{return slate[id].cleared;}
 void lift(){contact=-1;started=false;}
 void restore(int id,bool redo){
  if(contact>=0||id<0||id>=total)return;
  auto& s=slate[id];
  if(redo?s.cursor==s.history.size():!s.cursor)return;
  auto& stroke=s.history[redo?s.cursor++:--s.cursor];
  for(u32 delta:stroke)s.put(delta&indexMask,u8((delta>>(redo?24:20))&15));
  ++s.version;++revision;
 }
 void undo(int id){restore(id,false);}
 void redo(int id){restore(id,true);}
 void wipe(int id,V3 q,int tool=0,int nib=1){
  auto& b=face(id);
  q.z=limit7(q.z,b.z0,b.z0+b.width);q.y=limit7(q.y,b.y0,b.y0+b.height);
  V3 from=contact==id?point:q;
  if(contact!=id){started=false;contact=id;}
  else if(lastNib==nib&&std::abs(from.z-q.z)+std::abs(from.y-q.y)<.00001f)return;
  point=q;lastNib=nib;
  auto& s=slate[id];
  if(s.mask.empty())s.mask.assign(b.cols*b.rows,0);
  const float sx=b.cols/b.width,sy=b.rows/b.height;
  // Both tools stamp in metres, not in screen pixels. For a chalk tip
  // the two box extents equal its corner radius: a circular footprint.
  const float w=tool?radius[nib]:halfZ,h=tool?radius[nib]:halfY,corner=tool?w:.008f;
  const u8 code=u8(1+tool);
  bool changed=false;
  int n=std::max(1,int(std::ceil(len(q-from)/(tool?.0025f:.006f))));
  for(int j=1;j<=n;j++){
   V3 pos=lerp7(from,q,float(j)/n);
   float z=pos.z-b.z0,y=pos.y-b.y0;
   int left=std::max(0,int((z-w)*sx)),right=std::min(b.cols-1,int((z+w)*sx));
   int bot=std::max(0,int((y-h)*sy)),top=std::min(b.rows-1,int((y+h)*sy));
   for(int r=bot;r<=top;r++){
    float dy=std::max(0.f,std::abs((r+.5f)/sy-y)-h+corner);
    for(int c=left;c<=right;c++){
     u32 i=r*b.cols+c;if(s.mask[i]==code)continue;
     float dz=std::max(0.f,std::abs((c+.5f)/sx-z)-w+corner);
     if(dy*dy+dz*dz>corner*corner)continue;
     // A stroke has a constant pigment. Record each changed texel once,
     // including its previous value, so a crossing can be restored exactly.
     if(!started){
      s.history.resize(s.cursor);
      if(s.history.size()==32)s.history.erase(s.history.begin());
      s.history.emplace_back();s.cursor=s.history.size();started=true;
     }
     s.history.back().push_back(i|(u32(s.mask[i])<<20)|(u32(code)<<24));
     s.put(i,code);changed=true;
    }
   }
  }
  if(changed){++s.version;++revision;}
 }
};
