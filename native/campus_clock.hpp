#pragma once
// The source prototype contains fixed 12:32 numerals. Reuse the measured
// mount in each classroom, but emit the current solar time as actual LED
// segments. The face is in world space, so it is depth tested like the desks.
struct SchoolClocks9 {
 vector<Bounds7> mounts;
 template<class Emit>void draw(const Camera7&cam,int minute,Emit emit)const{
  constexpr unsigned segments[]={0x3f,0x06,0x5b,0x4f,0x66,0x6d,0x7d,0x07,0x7f,0x6f};
  unsigned digits[]={segments[minute/600],segments[minute/60%10],segments[minute%60/10],segments[minute%10]};
  for(auto& box:mounts){
   V3 center=box.center(),e=box.halfs(),to=center-cam.eye.xyz();
   if(dot(to,to)>33.f*33.f||to.x<.002f||!cam.sees(box))continue;
   center.x=box.mn.x-.0009f;
   auto tile=[&](float x,float y,float w,float h){
    auto pt=[&](float u,float v){emit(center+V3(0,v*e.y,u*e.z),V3(-1,0,0),0xe6faf8);};
    pt(x-w,y-h);pt(x+w,y-h);pt(x-w,y+h);
    pt(x-w,y+h);pt(x+w,y-h);pt(x+w,y+h);
   };
   for(int i=0;i<4;i++){
    float x=i*.45f-.675f+(i>=2?.062f:-.062f);unsigned mask=digits[i];
    for(int k=0;k<7;k++){
     if(!(mask&(1u<<k)))continue;
     if(k==0||k==3||k==6)tile(x,k==0?.88f:k==3?-.88f:0.f,.128f,.108f);
     else tile(x+((k==1||k==2)?.143f:-.143f),(k==1||k==5)?.44f:-.44f,.031f,.343f);
    }
   }
   tile(0,.392f,.034f,.117f);tile(0,-.392f,.034f,.117f);
  }
 }
};
