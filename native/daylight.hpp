#pragma once
// Game time is in local solar minutes, not the PC clock. Weather blends are
// independent of the simulation step, including edits while taking a photo.
struct Sky9 {
 enum Kind {Clear,Rain,Snow};
 int weather=Clear;
 float minutes=9*60+20,rain=0,snow=0;
 bool cycle=false,rt=false,adaptive=false,cap=true;
 int rtQuality=0; // 0=Off, 1=Standard, 2=High, 3=Ultra
 float forcedScale=1.f;
 void setRT(int q){rtQuality=std::clamp(q,0,3);rt=rtQuality>0;}
 void cycleRT(){setRT((rtQuality+1)%4);}
 const wchar_t* rtName()const{return rtQuality==3?L"极致":rtQuality==2?L"高":rtQuality==1?L"标准":L"关闭";}
 int clock()const{return int(std::floor(minutes+.001f))%1440;}
 void setTime(float m){minutes=std::fmod(m,1440.f);if(minutes<0)minutes+=1440.f;}
 void set(int value,bool snap=false){
  weather=std::clamp(value,0,2);
  if(snap){rain=weather==Rain?1.f:0.f;snow=weather==Snow?1.f:0.f;}
 }
 void tick(float dt,bool paused){
  if(cycle&&!paused)setTime(minutes+dt*2.4f);
  auto blend=[&](float&v,float target){
   v+=(target-v)*(1-std::exp(-dt*2.35f));if(std::abs(v-target)<.003f)v=target;
  };
  blend(rain,float(weather==Rain));blend(snow,float(weather==Snow));
 }
 static float smooth(float a,float b,float x){float t=limit7((x-a)/(b-a));return t*t*(3-2*t);}
 struct Light {
  V3 dir,direct,ambient,haze;
  float day,warm,overcast,altitude;
 };
 Light lighting(float minute=-1)const{
  float t=((minute<0?minutes:minute)-720)*PI7/720.f;
  V3 d=unit({-std::sin(t),.885f*std::cos(t),.478f*std::cos(t)+.105f});
  float day=smooth(-.155f,.205f,d.y);
  float warm=(1-smooth(.04f,.47f,d.y))*smooth(-.24f,.042f,d.y);
  float cloud=limit7(rain*.93f+snow*.76f);
  V3 sun=lerp7({1.59f,1.48f,1.365f},{2.12f,.922f,.401f},warm);
  sun*=smooth(-.02f,.185f,d.y)*(.68f+.32f*limit7(d.y*1.45f))*(1-.958f*cloud);
  V3 fill=lerp7({.039f,.064f,.129f},{.325f,.396f,.503f},day);
  fill=lerp7(fill,{.449f,.312f,.283f},warm*.71f);
  fill=lerp7(fill,lerp7({.035f,.054f,.093f},{.43f,.487f,.547f},day),cloud);
  V3 fog=lerp7({.045f,.073f,.145f},{.819f,.956f,1.142f},day);
  fog=lerp7(fog,{1.19f,.598f,.361f},warm*.76f);
  fog=lerp7(fog,lerp7({.045f,.071f,.115f},{.59f,.697f,.781f},day),cloud);
  return {d,sun,fill,fog,day,warm,cloud,d.y};
 }
};
struct Flight9 {
 V3 velocity{};
 float cruise=7.2f;
 void stop(){velocity={};}
 void tick(V3&eye,int room,float yaw,float x,float f,float up,bool fast,bool fine,bool brake,float dt){
  if(brake){stop();return;}
  float s=std::sin(yaw),c=std::cos(yaw);
  // Translation is level even when the camera is pitched. Only the lift
  // axis changes altitude; no floating-point wind or idle bob while hovering.
  V3 d={c*x-s*f,up,-s*x-c*f};d=d/std::max(1.f,len(d));
  float speed=fine?1.12f:fast?std::min(27.f,cruise*2.95f):cruise;
  V3 desired=d*speed;desired.y*=fine?.72f:.78f;
  int n=std::max(1,int(std::ceil(dt*120.f)));
  float h=dt/n;
  for(int k=0;k<n;k++){
   for(int i=0;i<3;i++){
    float gain=fine?19.f:(std::abs(desired[i])<.001f?(i==1?15.f:10.3f):(i==1?8.1f:6.6f));
    velocity[i]=mix7(velocity[i],desired[i],1-std::exp(-gain*h));
    if(std::abs(velocity[i])<.011f&&std::abs(desired[i])<.001f)velocity[i]=0;
   }
   if(dot(velocity,velocity)>0)contact9::flyStep(room,eye,velocity,h);
  }
 }
};
