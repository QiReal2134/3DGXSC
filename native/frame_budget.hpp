#pragma once
#include <dxgi1_4.h>
// Timestamp queries are consumed asynchronously. Do not benchmark tagged GPU
// work by dividing a counter by a sleep or by the time spent encoding a PNG.
struct Budget9 {
 struct Timer {
  ComPtr<ID3D11Query> disjoint,begin,end;
  bool outstanding=false;
  uint64_t tag=0;
 };
 static constexpr int slots=16;
 Timer ring[slots],*writing=nullptr;
 ComPtr<IDXGIAdapter3> adapter;
 uint64_t issued=0,lastTag=0;
 unsigned usage=0,quota=0,peak=0;
 float average=0,lastMs=0,scale=1.f;
 int overload=0,headroom=0,hold=0,reductions=0;
 bool pressure=false,record=false;
 std::vector<std::pair<uint64_t,float>> samples;
 void memory(){
  if(!adapter)return;
  DXGI_QUERY_VIDEO_MEMORY_INFO info{};
  if(SUCCEEDED(adapter->QueryVideoMemoryInfo(0,DXGI_MEMORY_SEGMENT_GROUP_LOCAL,&info))){
   usage=unsigned(info.CurrentUsage>>20);quota=unsigned(info.Budget>>20);peak=std::max(peak,usage);
   pressure=quota&&(usage>quota*.86f||usage>4550);
  }
 }
 void init(ID3D11Device* d,IDXGIAdapter* a){
  a->QueryInterface(IID_PPV_ARGS(adapter.GetAddressOf()));memory();
  for(auto& q:ring){
   auto create=[&](ComPtr<ID3D11Query>& t,D3D11_QUERY type){
    D3D11_QUERY_DESC desc{type,0};check7(d->CreateQuery(&desc,t.GetAddressOf()),"GPU profiling queries");
   };
   create(q.disjoint,D3D11_QUERY_TIMESTAMP_DISJOINT);create(q.begin,D3D11_QUERY_TIMESTAMP);create(q.end,D3D11_QUERY_TIMESTAMP);
  }
 }
 void observe(float ms){
  if(ms<=0||ms>1000)return;
  lastMs=ms;average=average>0?mix7(average,std::min(35.f,ms),.115f):std::min(25.f,ms);
  if(hold>0)--hold;
  // Aim for the 60 Hz presentation budget, not a 90 Hz upscaler. Ignore
  // isolated spikes and recover native detail once a busy view has passed.
  if(ms>17.05f||average>15.85f){overload+=ms>20.f?2:1;headroom=0;}
  else{overload=std::max(0,overload-1);headroom=average<13.18f?headroom+1:0;}
 }
 void adjust(bool automatic,float fixedScale){
  if(!automatic){scale=limit7(fixedScale,.65f,1.f);overload=headroom=0;return;}
  if(pressure)scale=std::min(scale,.8f);
  if(hold<=0&&overload>=6){
   float step=average>20.f?.10f:.05f;
   if(scale>.655f){scale=std::max(.65f,scale-step);reductions++;}
   hold=14;overload=headroom=0;
  }else if(!pressure&&hold<=0&&headroom>37&&scale<.999f){
   scale=std::min(1.f,scale+.05f);hold=29;overload=headroom=0;
  }
 }
 void poll(ID3D11DeviceContext*c){
  // Read in issue order. Some drivers can complete the disjoint query a
  // tick before exposing the associated timestamps.
  for(int i=0;i<slots;i++){
   Timer* oldest=nullptr;
   for(auto& q:ring)if(q.outstanding&&(!oldest||q.tag<oldest->tag))oldest=&q;
   if(!oldest)break;
   auto&q=*oldest;D3D11_QUERY_DATA_TIMESTAMP_DISJOINT d{};UINT64 a=0,b=0;
   auto ready=[&](ID3D11Query* what,void* p,UINT n){
    HRESULT h=c->GetData(what,p,n,D3D11_ASYNC_GETDATA_DONOTFLUSH);check7(h,"GPU timestamp read");return h==S_OK;
   };
   if(!ready(q.disjoint.Get(),&d,sizeof d)||!ready(q.begin.Get(),&a,sizeof a)||!ready(q.end.Get(),&b,sizeof b))break;
   q.outstanding=false;
   if(!d.Disjoint&&d.Frequency&&b>=a){
    float ms=float((b-a)*1000./d.Frequency);lastTag=q.tag;
    if(record)samples.emplace_back(q.tag,ms);
    if(q.tag>=3)observe(ms);
   }
  }
 }
 void start(ID3D11DeviceContext*c,bool adaptive,float fixedScale){
  poll(c);if((issued%45)==0)memory();adjust(adaptive,fixedScale);
  auto&q=ring[issued%slots];++issued;
  if(q.outstanding)return;
  q.tag=issued;writing=&q;c->Begin(q.disjoint.Get());c->End(q.begin.Get());
 }
 void stop(ID3D11DeviceContext*c){
  if(!writing)return;c->End(writing->end.Get());c->End(writing->disjoint.Get());writing->outstanding=true;writing=nullptr;
 }
 void drain(ID3D11DeviceContext*c){
  c->Flush();double t=seconds7();for(;;){
   poll(c);bool busy=false;for(auto&q:ring)busy|=q.outstanding;
   if(!busy)break;
   if(seconds7()-t>10)throw std::runtime_error("GPU timing drain timeout");
   Sleep(1);
  }
  memory();
 }
};
// The foreground rendering thread is latency-sensitive, not real-time.
// Never raise the entire process; restore the caller's priority on focus loss.
struct PlayThread9 {
 int prior=GetThreadPriority(GetCurrentThread());
 bool boosted=false,period=false;
 void active(bool on){
  if(on==boosted)return;
  boosted=on;
  if(on){
   if(prior!=THREAD_PRIORITY_ERROR_RETURN&&prior<THREAD_PRIORITY_ABOVE_NORMAL)
    SetThreadPriority(GetCurrentThread(),THREAD_PRIORITY_ABOVE_NORMAL);
   period=timeBeginPeriod(1)==TIMERR_NOERROR;
  }else{
   if(period)timeEndPeriod(1);period=false;
   if(prior!=THREAD_PRIORITY_ERROR_RETURN)SetThreadPriority(GetCurrentThread(),prior);
  }
 }
 ~PlayThread9(){active(false);}
};
struct Pacer9 {
 HANDLE timer=nullptr;
 double next=0,lead=.0011;
 int previousRate=0;
 Pacer9(){
  timer=CreateWaitableTimerExW(nullptr,nullptr,0x00000002,TIMER_ALL_ACCESS);
  if(!timer)timer=CreateWaitableTimerW(nullptr,FALSE,nullptr);
 }
 ~Pacer9(){if(timer)CloseHandle(timer);}
 void reset(){next=0;previousRate=0;}
 void wait(double frameStart,int fps){
  if(!fps){reset();return;}
  double dt=1./fps,now=seconds7();
  if(previousRate!=fps||next==0||std::abs(next-frameStart)>1.5*dt)next=frameStart;
  previousRate=fps;
  next+=dt;
  if(now>next+.001){next=now;return;}
  double left=next-now;
  double spare=fps>=55?lead:.00010;
  if(left>spare+.00008&&timer){
   double target=next-spare;
   LARGE_INTEGER delay{};delay.QuadPart=-LONGLONG((left-spare)*1.e7);
   if(SetWaitableTimer(timer,&delay,0,nullptr,nullptr,FALSE)){
    WaitForSingleObject(timer,DWORD(16+1000*left));
    if(fps>=55){
     double late=seconds7()-target;
     lead=std::clamp(std::max(lead*.984,late+.00018),.00065,.00215);
    }
   }else Sleep(DWORD(std::max(0.,left*1000-1)));
  }else if(!timer&&left>.002)Sleep(DWORD(left*1000-1));
  while(seconds7()<next)YieldProcessor();
 }
};
