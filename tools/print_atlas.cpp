// Offline original artwork for book bindings and student stationery.
// g++ -O2 -std=c++17 -municode -o build/print-atlas.exe tools/print_atlas.cpp -lgdiplus
// build/print-atlas.exe surfaces/campus_print.jpg
#define NOMINMAX
#include <windows.h>
#include <gdiplus.h>
#include <cmath>
#include <string>
#include <algorithm>
#include <iostream>
#include <random>
using namespace Gdiplus;
using std::wstring;

struct Press {
 Graphics& g;
 static Color ink(unsigned rgb,int a=255){return Color(a,rgb>>16,(rgb>>8)&255,rgb&255);}
 void rect(int x,int y,int w,int h,unsigned c,int a=255){
  SolidBrush wash(ink(c,a));g.FillRectangle(&wash,x,y,w,h);
 }
 void line(int x,int y,int x1,int y1,unsigned c,float w=1,int a=255){
  Pen p(ink(c,a),w);g.DrawLine(&p,x,y,x1,y1);
 }
 void oval(int x,int y,int w,int h,unsigned c,int a=255,bool fill=false){
  if(fill){SolidBrush wash(ink(c,a));g.FillEllipse(&wash,x,y,w,h);}
  else{Pen p(ink(c,a),2.2f);g.DrawEllipse(&p,x,y,w,h);}
 }
 void text(wstring s,int x,int y,int px,unsigned c,bool bold=false,int a=255){
  Font font(L"Microsoft YaHei",float(px),bold?FontStyleBold:FontStyleRegular,UnitPixel);
  StringFormat format;format.SetAlignment(StringAlignmentCenter);
  format.SetLineAlignment(StringAlignmentCenter);format.SetFormatFlags(StringFormatFlagsNoWrap);
  SolidBrush brush(ink(c,a));g.DrawString(s.c_str(),-1,&font,PointF(float(x),float(y)),&format,&brush);
 }
 void spine(int i){
  static const wchar_t* name[]={
   L"中国地理",L"星图",L"昆虫笔记",L"几何学",L"古诗选读",L"自然图鉴",L"万物寻踪",L"词典",
   L"图说历史",L"数理世界",L"校园文集",L"飞鸟集",L"四季",L"科学实验",L"汉字源流",L"山河志",
   L"海洋图志",L"物理学",L"音乐欣赏",L"植物图谱",L"散文选",L"世界地图",L"中国建筑",L"化学",
   L"诗词鉴赏",L"古代文明",L"天文历法",L"书法赏析",L"地质入门",L"几何作图",L"诗经",L"光与色"};
  static const unsigned palette[]={0x344d48,0xe9dcc3,0xc0c8c0,0x3f5874,0x74372c,0xd5bd8b,0xf2ecda,0x88382e,
   0x34404f,0xe1dcd2,0x33596c,0x688c8a,0xefe4ca,0x284e61,0x806c52,0x4b4843,
   0x325769,0xc7a377,0x70544b,0x687e49,0xa55037,0xc9c7b6,0xe3ddd3,0x71928f,
   0x673a35,0xf0d8ae,0x39415a,0xe1decc,0xb56b4e,0xd9d7cd,0x553438,0xd2b66e};
  unsigned bg=palette[i];
  bool light=(((bg>>8)&255)>152);
  unsigned fg=light?0x29353a:0xede4ce;
  unsigned accent=light?0x8a3c2b:0xe0bc7f;
  rect(0,0,128,512,bg);
  if(i%4==1){rect(0,61,128,224,fg,232);std::swap(fg,bg);}
  else if(i%4==2){rect(4,10,120,58,accent,157);rect(2,428,124,73,accent,95);}
  else{line(9,35,119,35,accent,4);line(9,42,119,42,accent,1.7f);}
  wstring title=name[i];
  int pitch=title.size()>3?47:54;
  for(int j=0;j<int(title.size());j++)
   text(title.substr(j,1),64,169+int((j-.5*(title.size()-1))*pitch),pitch-5,fg,i%3==0);
  if(i%4==1)std::swap(fg,bg);
  line(37,292,91,292,accent,2.8f);
  if(i%3)text(L"第 "+std::to_wstring(i%5+1)+L" 卷",64,317,15,fg);
  else oval(51,306,26,26,accent,220);
  if(i%5!=2){
   rect(11,360,106,74,0xe9e4d4,245);rect(12,365,104,6,0xa44736);
   text(wstring(1,L'G'+i%11)+std::to_wstring(128+11*i),64,388,19,0x28343a,true);
   text(L"0"+std::to_wstring(77+i),64,413,15,0x304248);
  }
  text(L"阅 读",64,467,16,fg);
  if(i%3==0)line(11,485,117,485,accent,3);
  // Hinge shadow, foil at the edge of the sewn gutter and a worn cap.
  for(int k=0;k<16;k++){
   rect(k,0,1,512,0x211912,125-k*7);rect(127-k,0,1,512,0x160d08,148-k*8);
  }
  line(18,8,18,501,0xffffff,2.4f,44);rect(2,3,124,4,0x141416,99);rect(0,502,128,6,0,92);
 }
 void kiosk(int i){
  // Original illuminated lending terminal, behind real protective glass.
  const unsigned bg=0x112a37,ivory=0xedf1e8,accent=0xbcded7;
  rect(0,0,512,682,bg);
  rect(0,0,512,75,0x1c4551);
  text(L"校园图书馆",124,38,27,ivory,true);
  text(L"终端  0"+std::to_wstring(i+1),411,38,20,accent);
  oval(198,129,116,116,accent,61,true);
  for(int k=-1;k<2;k+=2){
   int a=256+k*40;
   line(a,166,a,211,ivory,4);
   line(256,173,a,166,ivory,4);line(256,218,a,211,ivory,4);
  }
  line(256,173,256,218,ivory,4);
  text(L"自助借还",256,302,51,ivory,true);
  text(L"请将读者证放在感应区",256,367,24,accent);
  for(int k=0;k<2;k++){
   int x=40+221*k;
   rect(x,437,210,95,k?0x345b68:0xbfdacf);
   text(k?L"还书":L"借书",x+105,485,32,k?ivory:bg,true);
  }
  line(41,593,471,593,accent,2,83);
  text(L"爱护图书   ·   按时归还",256,631,20,accent);
 }
 void display(int i){
  static const wchar_t* title[]={L"星空图志",L"建筑小史",L"光与色",L"山河志",L"植物图谱",L"古诗选读"};
  static const wchar_t* subtitle[]={L"THE NIGHT SKY",L"ARCHITECTURE",L"LIGHT AND COLOUR",
                                    L"RIVERS AND MOUNTAINS",L"BOTANY",L"CHINESE POETRY"};
  unsigned paper[]={0x1e3749,0xdabb85,0xe7e2d7,0x9db2aa,0x254c40,0xccbdab};
  unsigned main[]={0xe5c88b,0x883d29,0x24435b,0x204845,0xddc895,0x753d35};
  unsigned fg=main[i],bg=paper[i];
  rect(0,0,512,682,bg);
  for(int j=0;j<18;j++)rect(j,0,1,682,0x171813,123-j*6);
  line(22,7,22,674,0xffffff,2,57);
  text(L"青 少 年 阅 读 文 库",262,53,18,fg);
  line(85,82,439,82,fg,2.5f,141);
  text(title[i],262,154,63,fg,true);text(subtitle[i],262,218,19,fg);
  if(i==0){
   for(int j=0;j<100;j++)oval(61+(j*187)%385,273+(j*97)%256,3,3,fg,144,true);
   for(int j=0;j<5;j++)oval(224-j*27,369-j*20,80+54*j,61+40*j,fg,145);
   oval(249,386,31,31,fg,252,true);oval(159,327,17,17,fg,239,true);
  }else if(i==1){
   for(int j=0;j<6;j++){
    int x=88+j*56;
    rect(x,359,26,154,fg);rect(x-5,341,36,12,fg);rect(x-5,521,36,12,fg);
   }
   line(65,334,260,265,fg,10);line(260,265,421,334,fg,10);line(60,542,421,542,fg,5);
  }else if(i==2){
   unsigned spectrum[]={0xb2392d,0xc8743a,0xe2be57,0x619877,0x27798a,0x263e65};
   for(int j=0;j<6;j++)oval(62+j*39,300+j*11,183,183,spectrum[j],186,true);
  }else if(i==4){
   for(int j=0;j<10;j++){
    int x=189+68*(j%2),y=283+j*24;
    oval(x-(j%2?0:41),y,105,30,fg,165,true);line(260,y+27,260,y+50,fg,3);
   }
  }else{
   oval(305,284,80,80,0xa24b35,210,true);
   for(int j=0;j<30;++j){
    int py=420;
    for(int x=44;x<470;x+=4){
     int y=425+3*j-int(38*std::sin(x*.016+j*.09)+20*std::sin(x*.035+j*.023));
     if(x>44)line(x-4,py,x,y,fg,2,193);
     py=y;
    }
   }
  }
  line(85,585,439,585,fg,2,145);text(L"典 藏 系 列   /   0"+std::to_wstring(i+1),262,623,20,fg);
 }
 void cover(int i){
  static const wchar_t* labels[]={L"数  学",L"语  文",L"英  语",L"物  理",L"地  理",L"随 笔 本"};
  static const wchar_t* subtitle[]={L"MATHEMATICS",L"CHINESE",L"ENGLISH",L"PHYSICS",L"GEOGRAPHY",L"NOTES"};
  static const unsigned paper[]={0xdba443,0xc57b67,0x426475,0x476256,0x73a6ac,0x303e5e};
  static const unsigned accent[]={0x3f5960,0x5e3943,0xefe6d3,0xe6dbc0,0xf0ebd6,0xd0ae71};
  unsigned col=paper[i],fg=accent[i];
  rect(0,0,512,682,col);
  for(int j=48;j<494;j+=23)line(j,34,j,652,0xf7f2e5,1.4f,18);
  for(int j=38;j<655;j+=23)line(44,j,486,j,0xf7f2e5,1.4f,19);
  line(49,51,481,51,fg,2,192);line(49,620,481,620,fg,2,181);
  text(L"课 程 学 习   /   笔 记",265,90,18,fg);
  text(labels[i],265,171,65,fg,true);
  text(subtitle[i],265,237,18,fg,true,225);
  // The middle 120 px are intentionally reserved for the real paper label.
  if(i%3==0){
   for(int j=0;j<6;++j){
    int d=j*12;
    line(109+d,564-d,244+d,415+d/3,fg,2.1f,157);
    line(244+d,415+d/3,403-d,564,fg,2.1f,157);line(403-d,564,109+d,564-d,fg,2.1f,157);
   }
   oval(213,456,92,92,fg,200);
  }else if(i%3==1){
   oval(319,414,75,75,0xffe6a6,225,true);
   for(int j=0;j<14;++j){
    int px=51,py=530;
    for(int x=55;x<478;x+=4){
     int y=528+j*4-int(47*std::sin(x*.013+j*.087)+21*std::cos(x*.044+j*.13));
     line(px,py,x,y,fg,1.9f,122);px=x;py=y;
    }
   }
  }else{
   for(int j=0;j<4;j++){
    g.TranslateTransform(269,508);g.RotateTransform(45.f*j);
    oval(-122,-38,244,76,fg,160);g.RotateTransform(-45.f*j);g.TranslateTransform(-269,-508);
   }
   oval(257,496,24,24,fg,240,true);
  }
  text(L"中 学 课 堂  ·  "+std::to_wstring(i+1),265,646,15,fg);
  for(int k=0;k<20;k++)rect(38+k,0,1,682,0x120d08,62-3*k);
 }
#include "notice_art.inl"
};

int wmain(int ac,wchar_t** av){
 bool notices=ac==3 && wstring(av[2])==L"--notices";
 if(ac!=2&&!notices)return 2;
 GdiplusStartupInput input;ULONG_PTR token=0;
 if(GdiplusStartup(&token,&input,nullptr)!=Ok)return 3;
 int result=0;
 {
  Bitmap page(3584,2048,PixelFormat32bppARGB);
  {
   Graphics g(&page);g.SetSmoothingMode(SmoothingModeAntiAlias);g.SetTextRenderingHint(TextRenderingHintAntiAliasGridFit);
   g.Clear(Color(255,235,221,198));Press press{g};
   if(notices)press.noticeWall();else{
   for(int i=0;i<32;i++){g.ResetTransform();g.TranslateTransform((i%8)*128.f,(i/8)*512.f);press.spine(i);}
   for(int i=0;i<6;i++){g.ResetTransform();g.TranslateTransform(1024.f+(i%2)*512,(i/2)*682.f);press.cover(i);}
   for(int i=0;i<6;i++){g.ResetTransform();g.TranslateTransform(2048.f+(i%2)*512,(i/2)*682.f);press.display(i);}
   for(int i=0;i<3;i++){g.ResetTransform();g.TranslateTransform(3072.f,i*682.f);press.kiosk(i);}
   }
  }
  BitmapData data{};Rect rc(0,0,3584,2048);
  if(page.LockBits(&rc,ImageLockModeRead|ImageLockModeWrite,PixelFormat32bppARGB,&data)!=Ok)return 4;
  std::mt19937 rng(200811);
  for(int y=0;y<2048;y++){
   auto p=static_cast<BYTE*>(data.Scan0)+y*data.Stride;
   for(int x=0;x<3584;x++,p+=4){
    int grain=int(rng()%11)-5;
    for(int c=0;c<3;c++)p[c]=BYTE(std::clamp(int(p[c])+grain,0,255));
   }
  }
  page.UnlockBits(&data);
  CLSID jpeg{0x557cf401,0x1a04,0x11d3,{0x9a,0x73,0,0,0xf8,0x1e,0xf3,0x2e}};
  ULONG quality=96;EncoderParameters params{};params.Count=1;
  params.Parameter[0]={EncoderQuality,1,EncoderParameterValueTypeLong,&quality};
  result=page.Save(av[1],&jpeg,&params)==Ok?0:5;
  if(!result)std::cout<<(notices?"3584 x 2048: 12 notices, 4 titles, 15 note cards, 1 timetable\n":
      "3584 x 2048: 32 spines, 6 exercise book covers, 6 reading editions, 3 kiosks, GDI+ JPEG\n");
 }
 GdiplusShutdown(token);return result;
}
