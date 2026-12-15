#ifndef UNICODE
#define UNICODE
#endif
#ifndef _UNICODE
#define _UNICODE
#endif
#define NOMINMAX
#define _WIN32_WINNT 0x0A00
#include "world.hpp"
#include <windows.h>
#include <windowsx.h>
#include <mmsystem.h>
#include <shellapi.h>
#include <objidl.h>
#include <wincodec.h>
#include <d3d11.h>
#include <dxgi1_4.h>
#include <wrl/client.h>
using Microsoft::WRL::ComPtr;
using std::min;using std::max;
#include <gdiplus.h>
#include "locomotion.hpp"
#include "places.hpp"
#include "avatar.hpp"
#include "archive.hpp"
#include "controls.hpp"
#include "overlay.hpp"
#include "renderer.hpp"
extern "C" {
 __declspec(dllexport) DWORD NvOptimusEnablement=0x00000001;
 __declspec(dllexport) int AmdPowerXpressRequestHighPerformance=1;
}
#include "opening.hpp"
#include "qa.hpp"
#include "qa_actions.hpp"
#include "qa_fixtures.hpp"
#include "journey.hpp"
int WINAPI wWinMain(HINSTANCE,HINSTANCE,LPWSTR,int){
 SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);
 auto co=CoInitializeEx(nullptr,COINIT_MULTITHREADED);Gdiplus::GdiplusStartupInput gsi;ULONG_PTR token=0;
 Gdiplus::GdiplusStartup(&token,&gsi,nullptr);
 wchar_t fn[32768]{};GetModuleFileNameW(nullptr,fn,32768);fs::path root=fs::path(fn).parent_path(),data=root/L"Campus.gxp",folder,views;
 int ac=0;wchar_t** av=CommandLineToArgvW(GetCommandLineW(),&ac);int count=0,start=13,bench=0,reference=0;bool journey=false,interact=false,hidden=false,disableRT=false,fixed=true,pace=false,uncap=false;u32 qw=1920,qh=1080;
 int settle=0,inspect=0;bool taa=true,singleSample=false,photos=false,focus=false,testFixtures=false;
 int first=0,scenes=16,warm=72,minutes=560,weather=0,rtQuality=0;float scale=1;
 for(int i=1;i<ac;i++){
  std::wstring k=av[i];
  if(k==L"--data"&&i+1<ac)data=av[++i];
  else if(k==L"--qa"&&i+1<ac){folder=av[++i];hidden=true;}
  else if(k==L"--views"&&i+1<ac)views=av[++i];
  else if(k==L"--bench"&&i+1<ac)bench=_wtoi(av[++i]);
  else if(k==L"--journey")journey=true;
  else if(k==L"--interact")interact=true;
  else if(k==L"--fixtures")testFixtures=true;
  else if(k==L"--reference"&&i+1<ac)reference=std::clamp(_wtoi(av[++i]),1,18000);
  else if(k==L"--count"&&i+1<ac)count=_wtoi(av[++i]);
  else if(k==L"--spot"&&i+1<ac)start=_wtoi(av[++i]);
  else if(k==L"--raster"){disableRT=true;rtQuality=0;}
  else if(k==L"--rt"&&i+1<ac){rtQuality=std::clamp(_wtoi(av[++i]),0,3);if(rtQuality==0)disableRT=true;}
  else if(k==L"--pace")pace=true;
  else if(k==L"--uncapped")uncap=true;
  else if(k==L"--first"&&i+1<ac)first=_wtoi(av[++i]);
  else if(k==L"--scenes"&&i+1<ac)scenes=std::clamp(_wtoi(av[++i]),1,16);
  else if(k==L"--warm"&&i+1<ac)warm=std::clamp(_wtoi(av[++i]),4,600);
  else if(k==L"--minutes"&&i+1<ac)minutes=_wtoi(av[++i]);
  else if(k==L"--weather"&&i+1<ac)weather=_wtoi(av[++i]);
  else if(k==L"--scale"&&i+1<ac){fixed=true;scale=limit7(float(_wtof(av[++i]))/100,.65f,1);}
  else if(k==L"--settle"&&i+1<ac)settle=std::clamp(_wtoi(av[++i]),1,128);
  else if(k==L"--no-taa")taa=false;
  else if(k==L"--single-sample")singleSample=true;
  else if(k==L"--photos")photos=true;
  else if(k==L"--lens")focus=true;
  else if(k==L"--inspect-dxr")inspect=1;
  else if(k==L"--inspect-lamps")inspect=2;
  else if(k==L"--inspect-wet")inspect=3;
  else if(k==L"--adaptive")fixed=false;
  else if(k==L"--4k"){qw=3840;qh=2160;}
  else if(k==L"--small"){qw=1280;qh=720;}
 }
 LocalFree(av);
 int code=0;
 try{
  std::cout.setf(std::ios::unitbuf);Control7 c;c.open(hidden);if(!hidden)startup7(c);
  Renderer7 r;r.disableRT=disableRT;r.temporal=taa;r.settleFrames=settle;c.sky.setRT(disableRT?0:rtQuality);c.sky.cap=!uncap;c.sky.adaptive=!fixed;c.sky.forcedScale=scale;
  c.sky.setTime(float(minutes));c.sky.set(weather,true);
  if(singleSample)r.aa=1;
  if(testFixtures&&(!hidden||journey||interact||bench||inspect||photos||!views.empty()))
   throw std::runtime_error("--fixtures needs --qa and a dedicated output folder");
  if(focus&&(!hidden||!photos||views.empty()||journey||interact||bench))
   throw std::runtime_error("--lens needs --qa, --views and --photos");
  c.focusPhoto=focus;
  if(inspect){
   if(!hidden||views.empty()||journey||bench||interact||photos||disableRT)throw std::runtime_error("DXR inspection needs --qa, --views and an enabled DXR tier");
   if(inspect==2&&rtQuality<2)throw std::runtime_error("--inspect-lamps needs --rt 2 or 3");
   if(inspect==3&&weather!=1)throw std::runtime_error("--inspect-wet needs --weather 1");
   r.inspectRays=inspect;
  }
  if(!hidden)r.loading=[&c](int state){startup7(c,state);};
  if(fs::exists(root/L"hide-parts.txt"))gpt10::readParts(root/L"hide-parts.txt");
  else if(fs::exists(data.parent_path()/L"hide-parts.txt"))gpt10::readParts(data.parent_path()/L"hide-parts.txt");
  r.init(c.hwnd,hidden?qw:c.width,hidden?qh:c.height,data);c.fixtures.attach();c.visit(start);
  if(!hidden){startup7(c,4);r.loading={};}
  c.rtAvailable=bool(r.rays);
  if(hidden&&journey)journey9(r,c,folder,warm);
  else if(hidden&&testFixtures)fixturesQA(r,c,folder);
  else if(hidden&&interact)actions9(r,c,folder);
  else if(hidden&&bench>0)Bench9::run(r,c,folder,bench,first,scenes,pace,warm);
  else if(hidden)qa8(r,c,folder,count,views,reference,photos);
  else{
   Pacer9 limiter;PlayThread9 thread;
   double prev=seconds7(),last=prev;int frames=0,rate=0;float time=0;
   while(!c.quit){
    double t=seconds7();float dt=(float)std::min(.07,t-prev);prev=t;
    c.step(dt);if(c.quit)break;
    bool background=GetForegroundWindow()!=c.hwnd;thread.active(!background&&!c.minimized&&!c.menu);
    if(c.minimized){Sleep(80);limiter.reset();prev=seconds7();continue;}
    if(!c.menu||c.page==1)time+=dt;
    r.resize(c.width,c.height);
    if(c.shootPhoto){r.savePhoto(c,time,root);t=prev=last=seconds7();frames=0;limiter.reset();}
    r.render(c,time,rate);r.show();
    limiter.wait(t,background?10:c.menu?30:c.sky.cap?60:0);
    frames++;if(t-last>.54){rate=int(.5+frames/(t-last));last=t;frames=0;}
   }
  }
  r.ctx->ClearState();r.ctx->Flush();
 }catch(const std::exception&e){
  code=3;std::cerr<<"ERROR: "<<e.what()<<"\n";
  if(!hidden){string details=e.what();int n=MultiByteToWideChar(CP_UTF8,0,details.c_str(),-1,nullptr,0);std::wstring message(n,0);MultiByteToWideChar(CP_UTF8,0,details.c_str(),-1,message.data(),n);
  MessageBoxW(nullptr,(L"无法载入校园。请确认 Campus.gxp 与播放器位于同一目录，并使用支持 Direct3D 11 的显卡。\n\n"+message).c_str(),L"高新三初 · 漫游",MB_ICONERROR);}
 }
 Gdiplus::GdiplusShutdown(token);if(SUCCEEDED(co))CoUninitialize();return code;
}

