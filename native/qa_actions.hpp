#pragma once
// Hidden Win32 integration tests. Exercise the real message handler, real
// swap chain, scene depth and runtime options without taking mouse capture.
inline void actions9(Renderer7& r, Control7& c, const fs::path& dir){
 fs::create_directories(dir);testOpening9(r.files,dir/"opening.png");
 using namespace gxpanel7;
 auto require=[](bool x,const char* msg){if(!x)throw std::runtime_error(msg);};
 auto key=[&](int k,bool down){SendMessageW(c.hwnd,down?WM_KEYDOWN:WM_KEYUP,k,down?1:LPARAM(0xc0000001));};
 auto tap=[&](int k){key(k,true);key(k,false);};
 auto frames=[&](int n){for(int i=0;i<n;i++)c.step(1/60.f);};
 auto resize=[&](int w,int h){
  require(SetWindowPos(c.hwnd,nullptr,0,0,w,h,SWP_NOACTIVATE|SWP_NOMOVE|SWP_NOZORDER)!=FALSE,"Test resize");
  c.measure();require(c.width==w&&c.height==h,"Hidden viewport bounds");r.resize(w,h);
 };
 auto physical=[&](int id,float u=.5f){
  auto q=gxpanel7::placeBox(id,c.category);float k=c.uiScale();
  return POINT{LONG(std::round((q.x+u*q.w)*k)),LONG(std::round((q.y+.5f*q.h)*k+(c.height-900*k)*.5f))};
 };
 auto mouse=[&](UINT msg,POINT p){SendMessageW(c.hwnd,msg,msg==WM_LBUTTONUP?0:MK_LBUTTON,MAKELPARAM(p.x,p.y));};
 auto click=[&](int id){auto p=physical(id);require(c.hit(p.x,p.y)==id,"Mismatch between rendered layout and button");mouse(WM_LBUTTONDOWN,p);mouse(WM_LBUTTONUP,p);};
 auto wheel=[&](short steps){SendMessageW(c.hwnd,WM_MOUSEWHEEL,MAKEWPARAM(0,short(steps*WHEEL_DELTA)),0);};
 int captures=0;
 auto snap=[&](const char* label,int settle=7,int hover=-1){
  for(int i=0;i<settle;i++){r.render(c,6.15f,0,hover);check7(r.swap->Present(0,0),"History warmup");}
  r.render(c,6.15f,0,hover);r.capture(dir/(string(label)+".png"));check7(r.swap->Present(0,0),"Test present");
  std::cout<<"CAPTURE "<<label<<" "<<r.W<<"x"<<r.H<<" active="<<r.iw<<"x"<<r.ih<<" minutes="<<c.sky.clock()<<" rain="<<c.sky.rain<<" snow="<<c.sky.snow<<" DXR="<<r.usedRays<<"\n";captures++;
 };
 resize(1920,1080);c.visit(5);c.hud=false;c.sky.set(0,true);c.sky.setTime(560);c.sky.cycle=false;c.sky.adaptive=false;
 snap("sunlit",15);
 // Sample the exact overhead depth field used by the GPU particles.
 {
  ComPtr<ID3D11Resource> res;r.cover.depth->GetResource(res.GetAddressOf());Tex7 src,copy;check7(res.As(&src),"Shelter texture");
  D3D11_TEXTURE2D_DESC d{};src->GetDesc(&d);d.Usage=D3D11_USAGE_STAGING;d.CPUAccessFlags=D3D11_CPU_ACCESS_READ;d.MiscFlags=d.BindFlags=0;
  check7(r.dev->CreateTexture2D(&d,nullptr,copy.GetAddressOf()),"Shelter staging");r.ctx->CopyResource(copy.Get(),src.Get());
  D3D11_MAPPED_SUBRESOURCE m{};check7(r.ctx->Map(copy.Get(),0,D3D11_MAP_READ,0,&m),"Shelter map read");
  auto roof=[&](float x,float z){
   int u=int(((x+2.f)/256.f+.5f)*d.Width),v=int(((z+4.f)/256.f+.5f)*d.Height);
   return 160.f-188.f*((float*)((u8*)m.pData+m.RowPitch*v))[u];
  };
  float room=roof(17.24f,-19.37f),path=roof(53.f,-37.f);
  r.ctx->Unmap(copy.Get(),0);std::cout<<"ROOF above classroom "<<room<<" m; garden "<<path<<" m\n";
  require(room>7.5f&&path<1.75f,"Indoor and outdoor precipitation mask");
 }
 if(r.rays){
  require(r.usedRays&&c.sky.rtQuality==2,"DXR High not active at start");
  tap(VK_F8);snap("hybrid-ultra",15);require(r.usedRays&&c.sky.rtQuality==3,"F8 ultra");
  tap(VK_F8);snap("raster",4);require(!r.usedRays&&!c.sky.rt&&c.sky.rtQuality==0,"F8 off");
  tap(VK_F8);snap("hybrid-std",12);require(r.usedRays&&c.sky.rtQuality==1,"F8 standard");
  tap(VK_F8);snap("hybrid",15);require(r.usedRays&&c.sky.rtQuality==2,"F8 high");
 }else std::cout<<"Light is in raster compatibility mode\n";
 c.hud=true;tap('K');require(c.menu&&c.page==1,"K page");
 c.sky.adaptive=true;click(preset+1);frames(12);require(c.sky.rain>.1f&&c.sky.rain<.9f,"Rain blend");
 frames(190);require(c.sky.rain==1&&c.sky.snow==0,"Rain transition");
 snap("environment",8,preset+1);
 mouse(WM_LBUTTONDOWN,physical(slider,.12f));require(c.scrub,"No slider capture");
 mouse(WM_MOUSEMOVE,physical(slider,.75f));require(std::abs(c.sky.clock()-1080)<=2,"18:00 drag accuracy");
 mouse(WM_LBUTTONUP,physical(slider,1.f));require(!c.scrub&&c.sky.clock()==1439,"23:59 stop");
 click(later);require(c.sky.clock()==29,"Midnight +30");
 click(earlier);require(c.sky.clock()==1439,"Midnight -30");
 wheel(1);require(c.sky.clock()==4,"Wheel +5");key(VK_SHIFT,true);tap(VK_OEM_4);key(VK_SHIFT,false);
 require(c.sky.clock()==1439,"Shift bracket wrap");tap(VK_OEM_6);require(c.sky.clock()==29,"Bracket wrap");
 click(autoTime);float frozen=c.sky.minutes;frames(120);require(c.sky.minutes==frozen,"Paused time advanced");
 click(adaptive);require(!c.sky.adaptive,"DRS option");tap(VK_F9);require(c.sky.adaptive,"DRS shortcut");
 click(frameCap);require(!c.sky.cap,"Unlock option");click(frameCap);require(c.sky.cap,"Lock option");
 if(c.rtAvailable){
  int q0=c.sky.rtQuality;
  click(trace);require(c.sky.rtQuality==(q0+1)%4,"Trace quality step 1");
  click(trace);require(c.sky.rtQuality==(q0+2)%4,"Trace quality step 2");
  click(trace);require(c.sky.rtQuality==(q0+3)%4,"Trace quality step 3");
  click(trace);require(c.sky.rtQuality==q0,"Trace quality wrap");
 }
 click(preset+2);frames(200);require(c.sky.snow==1&&c.sky.rain==0,"Snow transition");
 click(preset);frames(200);require(c.sky.snow==0&&c.sky.rain==0,"Clear transition");
 tap('H');require(c.menu&&c.page==2,"H page");snap("controls",3);
 tap('M');require(c.menu&&c.page==0,"M page");tap(VK_TAB);require(c.page==1,"Tab page");
 tap(VK_ESCAPE);frames(60);require(!c.menu&&c.sky.minutes>frozen+2.36f&&c.sky.minutes<frozen+2.44f,"Cycle rate");
 tap('P');require(!c.sky.cycle,"Pause day cycle");
 std::cout<<"PASS Win32 K/H/M/Tab, three blends, scrub, wheel, +/- and midnight wrap, day cycle, graphics toggles\n";
 c.sky.adaptive=false;c.sky.forcedScale=1;c.sky.setTime(982);tap(VK_F6);frames(195);tap(VK_F1);require(!c.hud,"F1");
 snap("rain",18);tap(VK_F7);frames(195);snap("snow",18);
 c.visit(13);snap("sheltered",12);tap(VK_F5);frames(195);
 if(r.temporal)require(r.filmFrames>=12,"Classroom cannot accumulate TAA");
 const unsigned prior=r.probeCommits;
 auto draw=[&](int frames){for(int i=0;i<frames;i++){r.render(c,6.15f);check7(r.swap->Present(0,0),"Probe test");}};
 c.sky.setTime(1260);draw(1);
 require(!r.temporal||r.filmFrames==1,"Clear all history at a day/night cut");
 draw(35);
 for(const auto& old:r.probeLight)require(!r.staleProbe(r.previous,old),"Environment map did not relight");
 auto commits=r.probeCommits;draw(8);
 require(commits>=prior+5&&r.probeCommits==commits,"Incremental probe refresh must settle");
 std::cout<<"PASS TAA cuts and accumulation, 5/5 complete environment probes refreshed then idle\n";

 c.sky.setTime(560);c.eye={26.24f,7.675f,-17.801f};c.yaw=-PI7/2;c.tilt=0;
 snap("clock-0920",7);c.sky.setTime(1355);snap("clock-2235",7);
 require(r.clocks.mounts.size()==8,"Eight time displays");
 c.visit(5);c.sky.setTime(1050);snap("sunset",36);c.sky.setTime(1280);snap("night",36);
 tap(VK_F6);frames(195);snap("night-rain",36);
 c.sky.setTime(620);tap(VK_F5);frames(195);c.visit(13);
 auto before=c.p.feet;float angle=c.p.yaw;c.look(150,-90);frames(1);float part=angle-c.p.yaw;
 require(part>.08f&&part<.32f,"Mouse filter first step");frames(24);
 require(std::abs((angle-c.p.yaw)-150*.00223f)<.0001f,"Mouse filter conservation");
 tap('G');require(c.fly,"G start");key(VK_SPACE,true);frames(150);key(VK_SPACE,false);frames(30);
 float under=c.eye.y;require(under>7.3f&&under<10.02f,"Ceiling collision");
 tap('Y');frames(1);require(c.fly&&c.eye.y>=38,"Lift to open sky");
 float floor=c.eye.y;key('E',true);frames(30);key('E',false);float moving=c.eye.y;frames(90);
 require(moving>floor+.5f&&c.eye.y>moving&&c.eye.y-moving<.60f,"Lift ease-out");
 float high=c.eye.y;key('C',true);frames(18);key('C',false);frames(85);require(c.eye.y<high-.5f,"C descent");
 wheel(1);require(c.drone.cruise>7.21f,"Cruise wheel");
 float level=c.eye.y;key('W',true);key(VK_SHIFT,true);frames(60);float boost=len(c.drone.velocity);
 require(boost>18&&std::abs(c.eye.y-level)<.0002f,"Level flight and fast travel");
 key(VK_SHIFT,false);key('Z',true);frames(35);float fine=len(c.drone.velocity);require(fine>1&&fine<1.16f,"Precise flight");
 key('X',true);auto hold=c.eye;frames(180);require(len(c.eye-hold)==0&&len(c.drone.velocity)==0,"Brake at speed");
 key('W',false);key('Z',false);key('X',false);frames(240);require(len(c.eye-hold)==0,"Idle hover drift");
 tap(VK_F1);snap("flight-hud",8);tap(VK_F3);require(c.stats,"Stats key");tap(VK_F3);
 tap('G');frames(2);require(!c.fly&&len(before-c.p.feet)<.0001f,"Return to walker");
 std::cout<<"PASS camera response="<<part<<" rad, ceiling stop y="<<under<<", boost="<<boost<<" m/s, fine="<<fine<<" m/s, exact hold for 7s and G return\n";
 c.visit(5);tap('K');
 for(auto dims:{std::pair<int,int>{1280,720},{1024,768},{1600,720}}){
  auto [w,h]=dims;resize(w,h);
  for(int page=0;page<3;page++){
   click(tab+page);require(c.page==page,"Viewport tab");
   auto checkHit=[&](int id){
    auto p=physical(id);require(c.hit(p.x,p.y)==id,"Viewport click bounds");
   };
   for(int id=tab;id<tab+3;id++)checkHit(id);
   checkHit(index8::goOn);checkHit(index8::exitApp);
   if(page==0){
    checkHit(index8::teleport);checkHit(index8::guide);
    for(int group=0;group<index8::categories;group++){
     click(index8::category+group);require(c.category==group,"Category state");
     for(int col=0;col<columns(group);col++)for(int row=0;row<rows(group,col);row++)checkHit(cell(group,col,row));
    }
    tap('D');require(c.category==0,"Category keyboard wrap");
    tap('A');require(c.category==index8::categories-1,"Reverse category keyboard wrap");
    tap(VK_DOWN);require(c.focus==cell(c.category,0,0),"West walk first keyboard selection");
    tap(VK_UP);require(c.focus==cell(c.category,0,rows(c.category,0)-1),"West walk keyboard wrap");
    tap('D');
   }else if(page==1)for(int id=preset;id<=frameCap;id++)checkHit(id);
  }
  click(tab+1);auto label="panel-"+std::to_string(w);snap(label.c_str(),2);
 }
 resize(1920,1080);tap(VK_ESCAPE);c.hud=false;c.sky.adaptive=false;c.sky.forcedScale=.65f;snap("scaled",6);
 require(r.iw==1248&&r.ih==702&&r.W==1920&&r.H==1080,"1080p envelope mismatch");
 tap(VK_F12);require(c.shootPhoto,"Photo hotkey");
 c.shootPhoto=false;auto oldSky=c.sky;bool wasHUD=c.hud;
 r.photograph(c,6.15f,dir/"photograph.png",40);captures++;
 require(c.hud==wasHUD&&c.sky.rtQuality==oldSky.rtQuality&&c.sky.forcedScale==oldSky.forcedScale&&
         c.sky.adaptive==oldSky.adaptive&&!r.photo&&!r.filmFrames,"Photo settings restore");
 require(fs::file_size(dir/"photograph.png")>8192,"Empty photo");
 std::cout<<"PASS F12 + 40 frozen samples + settings restore\n";
 key(VK_SHIFT,true);tap(VK_F12);key(VK_SHIFT,false);
 require(c.shootPhoto&&c.focusPhoto,"Shift-F12 focus latch");
 c.shootPhoto=false;c.focusPhoto=false;
 auto eye=c.eye;float yaw=c.yaw,tilt=c.tilt;
 r.photograph(c,6.15f,dir/"lens.png",64,true);captures++;
 require(!r.photo&&!r.filmFrames&&!r.lensSamples&&!r.focusPlane&&!r.entranceRadius&&
         len(c.eye-eye)==0&&yaw==c.yaw&&tilt==c.tilt&&c.hud==wasHUD&&c.sky.rtQuality==oldSky.rtQuality&&
         c.sky.adaptive==oldSky.adaptive&&c.sky.forcedScale==oldSky.forcedScale,"Lens settings restore");
 require(fs::file_size(dir/"lens.png")>8192,"Empty focused photograph");
 std::cout<<"PASS Shift+F12 + centre meter + 64 pupil samples + pose and settings restore\n";
 Budget9 b;for(int j=0;j<128;j++){b.observe(22);b.adjust(true,1);}
 require(b.scale==.65f,"Dynamic reduction");
 for(int j=0;j<850;j++){b.observe(8);b.adjust(true,1);}require(b.scale>.999f,"DRS recovery");
 b.pressure=true;b.adjust(true,1);require(b.scale<=.8001f,"Local memory pressure");
 std::cout<<"PASS 3 viewport layouts and hit tests; DRS synthetic 22 ms -> 65%, 8 ms -> 100%, pressure -> 80%\n";
 r.budget.drain(r.ctx.Get());std::cout<<"PASS "<<captures<<" integration captures + 1 opening image; peak DXGI process local="<<r.budget.peak<<" MiB\n";
}
