#pragma once
// Replay an open campus route using the same Win32 events as interactive play.
// Steering updates only the look direction; the solver integrates every step.
template<class F,class Tick=std::nullptr_t> void walktest9(Control7&c,F capture,Tick observer=nullptr){
   using B=walk7::Body;
   auto Fld=[](float x,float z,float y=-2.36f){return B::world(x,z,y);};
   c.visit(13);c.p.first=true;
   auto ground=[](float x,float z,float y=-3.95f){return V3(x,y,z);};
   const V3 path[]={
    {25.75f,5.493f,-19.37f},{25.75f,5.485f,-12},{14.407f,5.485f,-12},{14.407f,5.485f,-15.76f},
    {14.407f,2.8675f,-22.645f},{12.313f,2.8675f,-22.645f},{12.313f,.25f,-15.76f},{12.313f,.25f,-12},
    {40.8f,.25f,-12},{40.8f,.25f,-5.069f},{45.29f,.25f,-4.73f},{46.987f,.25f,-3.067f},{47.013f,.25f,2.66f},
    {44.24f,.25f,2.66f},ground(28.86f,2.66f,-4.25f),ground(13.8f,2.60f,-4.25f),
    ground(5.97f,2.60f,-4.25f),ground(3.75f,2.60f,-4.25f),
    Fld(36.93f,-12.76f,-4.25f),Fld(34.69f,-13.43f,-3.95f),Fld(26,-13.45f,-3.95f),
    Fld(13,-13.51f,-3.95f),Fld(10,-13.45f,-3.95f),Fld(7.88f,-11.24f,-3.95f),
    Fld(7.85f,-5.50f,-3.95f),Fld(8,-1.655f,-3.95f),Fld(17,-1.655f,-3.95f),
    Fld(17,28.065f,-3.95f),Fld(8.11f,28.065f,-3.95f)};
   int ticks=0;float length=0;PostMessageW(c.hwnd,WM_KEYDOWN,'W',1);
   for(int leg=0;leg<int(std::size(path));leg++){
     V3 dest=path[leg];auto delta=dest-c.p.feet;
     c.p.tilt=std::abs(delta.y)>.7f?.244f:.013f;
     for(int k=0;k<3000;k++){
       delta=dest-c.p.feet;delta.y=0;if(len(delta)<.079f)break;
       c.p.yaw=std::atan2(-delta.x,-delta.z);
       V3 old=c.p.feet;c.step(1/120.f);length+=len(c.p.feet-old);ticks++;
       if constexpr(!std::is_same_v<Tick,std::nullptr_t>)observer(ticks,leg);
       if(c.p.room||len(c.p.feet-old)>.35f)throw std::runtime_error("Unexpected room switch or warp on walk");
     }
     V3 p=c.p.feet;
     std::cout<<"WALK step="<<leg<<" ticks="<<ticks<<" xyz="<<p.x<<","<<p.y<<","<<p.z<<" region="<<place8(p).id<<" missed="<<len(p-dest)<<"\n";
     if(len(p-dest)>.21f)throw std::runtime_error("Continuous walk failed at leg "+std::to_string(leg));
     if(leg==1||leg==3||leg==5||leg==7||leg==12||leg==14||leg==15||leg==18||leg==19||leg==21||leg==23||leg==25||leg==27)capture("walk-"+std::to_string(leg));
   }
   PostMessageW(c.hwnd,WM_KEYUP,'W',0);c.p.yaw=.36f;c.p.tilt=.038f;
   for(int i=0;i<32;i++)c.step(1/120.f);
   if(place8(c.p.feet).id!=9||c.p.active!=13)throw std::runtime_error("Live pool location mismatch");
   std::cout<<"PASS continuous Win32 W input 203 -> 2F corridor -> 1F -> B1 atrium -> TT arcade -> court -> pool, "<<length<<" m, "<<ticks<<" ticks, no visit between legs\n";
}
