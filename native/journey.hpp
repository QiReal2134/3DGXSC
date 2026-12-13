#pragma once
// A continuous play test: 120 Hz body, two physics ticks per presented
// frame. It includes input pumping, pathfinding, animated weather, sun
// updates, the live HUD, Present and the exact same foreground frame pacer.
inline void journey9(Renderer7&r,Control7&c,const fs::path&dir,int warm){
 fs::create_directories(dir);
 struct Step{uint64_t tag;int leg;double interval,submit;V3 feet;int sky,minute,w,h,rt,mem,shadow,route;};
 vector<Step> out;out.reserve(6000);
 auto& b=r.budget;
 c.visit(13);c.hud=true;c.p.first=true;c.sky.cycle=false;c.sky.setTime(840.f);c.sky.set(0,true);
 PlayThread9 thread;thread.active(true);
 auto present=[&](){check7(r.swap->Present(0,0),"Walkthrough present");};
 for(int i=0;i<warm;i++){r.render(c,-(warm-i)/60.f);present();}
 b.drain(r.ctx.Get());b.samples.clear();b.record=true;
 Pacer9 timer;double t0=seconds7(),last=t0;
 c.sky.cycle=true;
 walktest9(c,[](string){},[&](int tick,int leg){
  if(tick%2)return;
  if(tick==2)c.navigate=9;
  if(tick==1500)c.selectWeather(1);
  if(tick==4500)c.selectWeather(2);
  if(tick==8200)c.selectWeather(0);
  auto s=r.shadowMinute;r.render(c,tick/120.f);double submit=seconds7();present();
  timer.wait(last,60);double now=seconds7();
  out.push_back({b.issued,leg,1000*(now-last),1000*(submit-last),c.p.feet,c.sky.weather,c.sky.clock(),int(r.iw),int(r.ih),
    r.usedRays,int(b.usage),r.shadowMinute!=s,r.guide.left});last=now;
 });
 b.drain(r.ctx.Get());b.record=false;
 if(b.samples.size()!=out.size()||out.size()<5000)throw std::runtime_error("Walk rendering sample count");
 std::ofstream file(dir/"frames.csv");
 if(!file)throw std::runtime_error("Journey trace output");
 file<<"scene,index,tag,cpu_submit_ms,interval_ms,gpu_ms,internal_w,internal_h,dxr,process_local_mib,leg,x,y,z,weather,minute,shadow_update,guide_m\n";
 vector<double> wall,gpu;int gt20=0,gt25=0,gt33=0,rt=0,minW=4096,maxW=0,peak=0,updates=0,planned=0;
 for(size_t i=0;i<out.size();i++){
  auto s=out[i];auto m=b.samples[i];
  if(m.first!=s.tag)throw std::runtime_error("Walk timing order");
  wall.push_back(s.interval);gpu.push_back(m.second);
  gt20+=s.interval>20;gt25+=s.interval>25;gt33+=s.interval>100./3.;rt+=s.rt;updates+=s.shadow;
  minW=std::min(minW,s.w);maxW=std::max(maxW,s.w);peak=std::max(peak,s.mem);planned+=s.route>0;
  file<<"203-to-pool,"<<i<<','<<s.tag<<','<<s.submit<<','<<s.interval<<','<<m.second<<','<<s.w<<','<<s.h<<','<<s.rt<<','<<s.mem<<','
   <<s.leg<<','<<s.feet.x<<','<<s.feet.y<<','<<s.feet.z<<','<<s.sky<<','<<s.minute<<','<<s.shadow<<','<<s.route<<'\n';
 }
 auto q=Bench9::q;
 std::cout<<"JOURNEY rendered "<<out.size()<<" frames in "<<last-t0<<" seconds, "<<out.size()/(last-t0)<<" fps; interval P50/95/99 "
  <<q(wall,.5)<<"/"<<q(wall,.95)<<"/"<<q(wall,.99)<<" ms; GPU P95/99 "<<q(gpu,.95)<<"/"<<q(gpu,.99)
  <<" ms; >20/25/33ms "<<gt20<<"/"<<gt25<<"/"<<gt33<<"; DXR="<<rt<<"; width="<<minW<<".."<<maxW<<"; peak "<<peak
  <<" MiB; sun updates="<<updates<<"; active path frames="<<planned<<"\n";
 if(!updates||planned<1000)throw std::runtime_error("Missing live light or path changes");
 std::cout<<"PASS one uninterrupted input sequence, live navigation, clear -> rain -> snow -> clear, automatic daylight\n";
}
