#pragma once
struct Bench9 {
 struct Scene{int spot,weather,hour;const char*name;bool fly,third,cycle;};
 static constexpr Scene route[]={
  {13,0,560,"classroom"},{0,0,720,"field"},{3,1,985,"rain-atrium"},
  {9,0,870,"pool"},{10,0,1200,"dining"},{15,0,455,"canteen"},
  {17,0,640,"lower-gym"},{6,2,940,"snow-bridge"},
  {5,1,1050,"rain-garden",false,true},{4,0,1110,"twilight-gate",false,false,true},
  {0,2,530,"snow-flight",true},{1,1,1230,"night-flight",true},
  {7,0,1015,"sunset-roof",false,true},{8,0,745,"court"},{12,0,960,"library"},
  {19,0,628,"washroom"}
 };
 struct Frame {uint64_t id;double cpu,wall;int w,h,rw,rh,rt,usage;};
 static double q(vector<double> values,double pct){
  if(values.empty())return -1;std::sort(values.begin(),values.end());
  return values[std::min(values.size()-1,size_t(std::ceil(pct*values.size()))-1)];
 }
 static void run(Renderer7&r,Control7&c,const fs::path& dir,int frames,int first,int scenes,bool pace,int warm){
  if(frames<1||frames>18000||first<0||first>=int(std::size(route)))throw std::runtime_error("Invalid benchmark range");
  fs::create_directories(dir);
  std::ofstream rows(dir/"frames.csv"),summary(dir/"summary.csv");
  if(!rows||!summary)throw std::runtime_error("Cannot create performance CSV");
  rows<<"scene,index,tag,cpu_submit_ms,interval_ms,gpu_ms,internal_w,internal_h,ray_w,ray_h,dxr,process_local_mib\n";
  summary<<"scene,frames,fps,p50_ms,p95_ms,p99_ms,one_pct_fps,gpu_p50,gpu_p95,gpu_p99,over_16p67,over_20,over_25,over_33p33,min_width,max_width,avg_width,dxr_frames,peak_local_mib\n";
  std::cout<<"TIMING output="<<r.W<<"x"<<r.H<<" | "<<r.gpuName<<" | "<<(pace?"60 fps high resolution waitable timer":"uncapped")
   <<" | warmup="<<warm<<" | frames/scene="<<frames<<" | DRS "<<(c.sky.adaptive?"auto":"fixed")<<" | no screenshot readbacks, Present(0), hidden\n";
  c.hud=true;c.stats=false;c.menu=false;c.arrived=0;
  auto& b=r.budget;Pacer9 clock;PlayThread9 thread;thread.active(true);
  auto present=[&](){check7(r.swap->Present(0,0),"Benchmark present");};
  auto camera=[&](const Scene&s,int index){
   float theta=2.f*PI7*index/std::max(2,frames),osc=std::sin(theta);
   c.yaw=c.p.yaw+.41f*osc;c.tilt=c.p.tilt+.057f*std::sin(theta*2);
   if(s.fly){
    c.eye={12.f+72.f*std::sin(theta),45.f+15.f*std::cos(theta*2.f),-4.f+72.f*std::cos(theta)};
    V3 d=unit(V3(-5,4,-4)-c.eye);c.yaw=std::atan2(-d.x,-d.z);c.tilt=-std::asin(d.y);
   }
   if(s.third){float base=c.p.yaw;c.p.yaw=c.yaw;c.eye=c.p.camera(1/60.f);c.p.yaw=base;}
   if(s.cycle)c.sky.setTime(float(s.hour)+index*.040f);
  };
  for(int n=first;n<std::min(int(std::size(route)),first+scenes);n++){
   auto s=route[n];c.visit(s.spot);c.p.first=!s.third;c.arrived=0;c.notice=0;c.sky.set(s.weather,true);c.sky.setTime(float(s.hour));c.sky.cycle=s.cycle;
   if(s.fly)c.freeCamera();
   vector<Frame> measures;measures.reserve(frames);
   b.record=false;
   for(int i=0;i<warm;i++){
    camera(s,i-warm);r.render(c,3.3f+(i-warm)/60.f);present();
   }
   b.drain(r.ctx.Get());b.samples.clear();b.record=true;clock.reset();
   double last=seconds7(),start=last;
   for(int i=0;i<frames;i++){
    double t=seconds7();camera(s,i);r.render(c,3.3f+i/60.f);double enc=seconds7();
    present();if(pace)clock.wait(t,60);
    double now=seconds7();measures.push_back({b.issued,(enc-t)*1000.,(now-last)*1000.,int(r.iw),int(r.ih),int(r.usedRays?r.rayWidth:0),int(r.usedRays?r.rayHeight:0),r.usedRays,int(b.usage)});last=now;
   }
   b.drain(r.ctx.Get());double complete=seconds7();
   b.record=false;
   if(b.samples.size()!=size_t(frames))throw std::runtime_error("Incomplete GPU query set");
   vector<double> wall,gpu;int slow=0,gt20=0,gt25=0,gt33=0,minW=99999,maxW=0,peak=0,rt=0;double sum=0;
   for(int i=0;i<frames;i++){
    auto k=measures[i];auto sample=b.samples[i];if(sample.first!=k.id)throw std::runtime_error("GPU query order");
    double g=sample.second;
    rows<<s.name<<','<<i<<','<<k.id<<','<<k.cpu<<','<<k.wall<<','<<g<<','<<k.w<<','<<k.h<<','<<k.rw<<','<<k.rh<<','<<k.rt<<','<<k.usage<<'\n';
    wall.push_back(k.wall);gpu.push_back(g);slow+=k.wall>16.67;gt20+=k.wall>20;gt25+=k.wall>25;gt33+=k.wall>100./3.;
    minW=std::min(minW,k.w);maxW=std::max(maxW,k.w);peak=std::max(peak,k.usage);sum+=k.w;rt+=k.rt;
   }
   double fps=frames/(last-start);
   summary<<s.name<<','<<frames<<','<<fps<<','<<q(wall,.5)<<','<<q(wall,.95)<<','<<q(wall,.99)<<','<<1000/q(wall,.99)<<','<<q(gpu,.5)<<','<<q(gpu,.95)<<','<<q(gpu,.99)<<','<<slow<<','<<gt20<<','<<gt25<<','<<gt33<<','<<minW<<','<<maxW<<','<<sum/frames<<','<<rt<<','<<peak<<'\n';
   rows.flush();summary.flush();
   std::cout<<"BENCH "<<s.name<<" fps="<<fps<<" drain_fps="<<frames/(complete-start)<<" p95/99="<<q(wall,.95)<<"/"<<q(wall,.99)
    <<" ms GPU 50/95="<<q(gpu,.5)<<"/"<<q(gpu,.95)<<" ms >20="<<gt20<<" width="<<minW<<".."<<maxW<<" DXR="<<rt<<"/"<<frames<<" local="<<peak<<" MiB\n";
  }
  std::cout<<"PASS measured frames, peak process-local memory "<<r.budget.peak<<" MiB, current OS budget "<<r.budget.quota<<" MiB\n";
 }
};
