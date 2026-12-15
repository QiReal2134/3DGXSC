// Original class mural: dry pastel, a spring branch and a gate of Chang'an.
// Stand-alone, deterministic GDI+ artwork; no photographs or fonts embedded.
// g++ -O2 -std=c++17 -municode -o build/chalk-art.exe tools/chalk_art.cpp -lgdiplus
// build/chalk-art.exe surfaces/changan_chalk.jpg
#define NOMINMAX
#include <windows.h>
#include <gdiplus.h>
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <vector>
#include <string>
#include <random>
#include <iostream>
using namespace Gdiplus;
using U=unsigned;
using P=PointF;
constexpr int W=3456,H=1024;
constexpr float pi=3.141592654f;
constexpr U milk=0xfff5d7, ochre=0xffd477, red=0xf58b69, rose=0xffc4bc,
            pale=0xb4d7da, light=0xbbe0ba, blue=0x739eac, ink=0x193835;
struct Board {
 Graphics& g;
 std::mt19937 rng{83};
 float r(float limit=1){return float(rng()%65536)*(2*limit/65535)-limit;}
 Color color(U c,int a=255){return Color(BYTE(a),BYTE(c>>16),BYTE(c>>8),BYTE(c));}
 void line(P a,P b,U c,float w=4,int alpha=225){
  for(int i=0;i<3;++i){
   Pen pen(color(c,i?alpha/3:alpha*3/4),i?w*.54f:w);
   pen.SetLineCap(LineCapRound,LineCapRound,DashCapRound);
   float v=w*.31f;
   g.DrawLine(&pen,a.X+r(v),a.Y+r(v),b.X+r(v),b.Y+r(v));
  }
 }
 void join(std::vector<P> pts,U c,float w=4,int alpha=214){
  for(size_t k=1;k<pts.size();k++)line(pts[k-1],pts[k],c,w,alpha);
 }
 void wash(std::vector<P> pts,U c,int alpha){
  SolidBrush b(color(c,alpha));g.FillPolygon(&b,pts.data(),int(pts.size()));
 }
 void ellipse(float x,float y,float rx,float ry,U c,int a){
  SolidBrush b(color(c,a));g.FillEllipse(&b,x-rx,y-ry,rx*2,ry*2);
 }
 void curve(P a,P b,P c,P d,U col,float w=4,int alpha=195){
  for(int i=0;i<3;i++){
   Pen pen(color(col,i?alpha/3:alpha*3/4),i?w*.57f:w);
   g.DrawBezier(&pen,a.X+r(1),a.Y+r(1),b.X+r(3),b.Y+r(3),c.X+r(2),c.Y+r(2),d.X+r(1),d.Y+r(1));
  }
 }
 void glyph(wchar_t ch,P p,float size,U col,float rot,int alpha,bool title){
  StringFormat sf;sf.SetAlignment(StringAlignmentCenter);sf.SetLineAlignment(StringAlignmentCenter);
  sf.SetFormatFlags(StringFormatFlagsNoWrap);
  GraphicsState state=g.Save();g.TranslateTransform(p.X,p.Y);g.RotateTransform(rot);
  FontFamily family(L"KaiTi");GraphicsPath path;
  wchar_t s[2]={ch,0};path.AddString(s,1,&family,FontStyleRegular,size,PointF(0.f,0.f),&sf);
  if(title){
   GraphicsState drop=g.Save();g.TranslateTransform(-8,13);
   Pen shadow(color(ink,228),18.f);shadow.SetLineJoin(LineJoinRound);
   g.DrawPath(&shadow,&path);
   Pen tail(color(0xd56548,221),10.f);tail.SetLineJoin(LineJoinRound);g.DrawPath(&tail,&path);
   g.Restore(drop);
   Pen outline(color(0xffefad,231),8);outline.SetLineJoin(LineJoinRound);g.DrawPath(&outline,&path);
   LinearGradientBrush b(PointF(0,-size*.39f),PointF(0,size*.41f),
                         color(0xfff8d6,253),color(col,255));g.FillPath(&b,&path);
  }else{
   Pen pen(color(col,alpha/2),size*.025f);pen.SetLineJoin(LineJoinRound);g.DrawPath(&pen,&path);
   SolidBrush b(color(col,alpha));g.FillPath(&b,&path);
  }
  g.Restore(state);
 }
 void text(std::wstring s,P start,float size,U col,float space=1.09f){
  for(size_t i=0;i<s.size();i++)
   glyph(s[i],P(start.X+size*space*i,start.Y+r(size*.041f)),size*(1+r(.045f)),col,r(4),220,false);
 }
 void bird(float x,float y,float k,U col){
  wash({{x-39*k,y-17*k},{x-20*k,y-15*k},{x,y-5*k},{x+21*k,y-29*k},{x+43*k,y-33*k},
        {x+19*k,y-17*k},{x+5*k,y+3*k},{x+17*k,y+12*k},{x+2*k,y+9*k},{x-7*k,y+14*k},
        {x-3*k,y+3*k},{x-20*k,y-8*k}},col,224);
 }
 void ridges(float y,float amp,U col,int layer){
  std::vector<P> top;
  float a=r(4),b=r(5);
  for(int i=-1;i<124;i++){
   float x=i*29.f;
   float v=std::sin(i*.129f+a)*.51f+std::sin(i*.31f+b)*.29f+std::cos(i*.872f)*.194f+r(.145f);
   float h=y-amp*v;
   top.emplace_back(x,h);
   if(i>0){
    line({x,h+7},{x-39+r(18),h+61+r(39)},milk,3+r(1),layer?63:44);
    line({x+7,h+7},{x-5,h+42},col,8,90);
   }
  }
  auto mass=top;mass.emplace_back(W+30,H);mass.emplace_back(-30,H);
  wash(mass,col,layer?171:125);join(top,layer?light:pale,4,162);
 }
 void branches(){
  curve({-15,67},{210,153},{342,36},{690,99},0x6b4939,27,242);
  curve({-10,61},{198,145},{335,28},{696,97},0xf2c59a,6,174);
  curve({56,99},{288,129},{167,281},{417,325},0xf2c59a,9,186);
  curve({360,67},{467,127},{426,179},{566,201},ochre,6,170);
  for(auto p:std::vector<P>{{71,82},{139,112},{216,78},{252,117},{279,55},{354,83},
                           {427,87},{517,64},{558,101},{619,76},{693,111},{451,142},
                           {506,188},{559,210},{238,221},{272,267},{361,309},{408,330}}){
   float s=12+r(4);float theta=r(3);
   for(int j=0;j<5;j++){
    float a=theta+2*pi*j/5;
    ellipse(p.X+std::cos(a)*s,p.Y+std::sin(a)*s,s,s*.87f,
            j%2?rose:0xfb988d,187+int(r(24)));
   }
   ellipse(p.X,p.Y,s*.39f,s*.39f,ochre,233);
   for(int k=0;k<5;k++)line(p,{p.X+r(12),p.Y+r(12)},milk,1.6f);
  }
  for(int i=0;i<64;i++)ellipse(423+r(420),195+r(169),6+r(3),3+r(2),rose,128);
 }
 void roof(float x,float y,float width,float ht){
  float d=width*.5f;
  std::vector<P> pts={{x-d,y-19},{x-d*.84f,y-11},{x-d*.56f,y-ht*.4f},
   {x-d*.43f,y-ht*.72f},{x-d*.37f,y-ht},{x+d*.37f,y-ht},{x+d*.43f,y-ht*.72f},
   {x+d*.56f,y-ht*.4f},{x+d*.84f,y-11},{x+d,y-19},{x+d*.78f,y+8},{x-d*.78f,y+8},{x-d,y-19}};
  wash(pts,0x25404b,240);join(pts,pale,5,232);
  for(int i=-12;i<=12;i++){
   float f=i/12.f;
   curve({x+f*d*.37f,y-ht+4},{x+f*d*.45f,y-ht*.48f},
         {x+f*d*.66f,y-9},{x+f*d*.84f,y-6},blue,3+r(1),196);
  }
  line({x-d*.39f,y-ht-3},{x+d*.39f,y-ht-3},ochre,6);
  for(float s:{-1.f,1.f}){
   curve({x+s*d*.3f,y-ht-6},{x+s*d*.48f,y-ht+2},{x+s*d*.48f,y-ht-16},
         {x+s*d*.47f,y-ht-23},milk,6);
   line({x+s*d*.8f,y+11},{x+s*d*.8f,y+31},ochre,3);
   ellipse(x+s*d*.8f,y+40,9,15,red,215);
  }
 }
 void gate(){
  float x=2800;
  for(int j=0;j<3;++j){
   float d=330-54*j,base=675-119*j;
   wash({{x-d,base},{x-d,base-88},{x+d,base-88},{x+d,base}},0x8f473d,243);
   for(int i=-5;i<5;i++){
    float a=x+d*i/5;
    float b=a+d*.2f;
    wash({{a+5,base-63},{b-5,base-63},{b-5,base-15},{a+5,base-15}},0x293d3b,225);
    for(int k=1;k<4;k++)
     line({a+(b-a)*k/4,base-61},{a+(b-a)*k/4,base-15},ochre,2,184);
    line({a,base-69},{a,base-5},red,7,235);
   }
   for(int k=0;k<2;k++)line({x-d-9,base-k*12.f},{x+d+9,base-k*12.f},ochre,6,225);
   roof(x,base-80,d*2.66f,j==2?92:69);
  }
  wash({{1980,792},{2362,686},{3259,686},{3460,741},{3460,1027},{1980,1027}},0x3b545b,251);
  for(int row=0;row<11;row++){
   float y=701+row*28.f;
   line({2350-row*6.f,y},{3264+row*6.f,y},pale,2,99);
   for(int j=0;j<18;j++){
    float x0=2360+52*j+row%2*25;
    line({x0,y},{x0,y+26},pale,2,78);
   }
  }
  for(int j=0;j<17;j++){
   float a=2345+55.f*j;
   join({{a,684},{a,655},{a+31,655},{a+31,684},{a+55,684}},milk,4,195);
  }
  join({{1803,817},{2353,682},{3274,682},{3490,752}},milk,6);
  for(int i=-1;i<=1;i++){
   float at=x+239*i,d=i==0?86.f:58.f,base=897.f+std::abs(i)*38.f;
   std::vector<P> gate={{at-d,1016}};
   for(int j=0;j<=18;j++)gate.emplace_back(at-d*std::cos(j*pi/18),base-d*std::sin(j*pi/18));
   gate.emplace_back(at+d,1016);
   wash(gate,ink,250);join(gate,pale,7);line({at-d-9,1014},{at-d-9,base},blue,7);
  }
  wash({{2782,961},{2828,961},{3077,1025},{2517,1025}},ochre,95);
  for(int j=0;j<10;j++)line({2456+r(253),856+r(90)},{2227+r(237),925+r(72)},blue,3,66);
 }
 void paint(){
  g.SetSmoothingMode(SmoothingModeAntiAlias);g.Clear(color(0x20483e));
  // Broad wiped slate; thinner drag marks survive under the new chalk.
  for(int j=0;j<1720;j++){
   float x=1720+r(1770),y=512+r(529),d=170+r(140);
   Pen p(color(j%4?0xa1c2bd:0x000f0a,2+int(r(2))),7+r(6));
   g.DrawBezier(&p,x-d,y+r(22),x-d*.3f,y+10,x+d*.24f,y+16,x+d,y+r(20));
  }
  for(int j=0;j<270;j++){
   float u=r(1),y=420+u*204,dx=206*std::sqrt(std::max(0.f,1-u*u));
   line({2262-dx+r(7),y},{2262+dx+r(7),y+2},j%4?red:ochre,4,117);
  }
  for(int j=0;j<8;j++){
   float x=2270+r(199),y=318+r(192);
   curve({x-133,y},{x-127,y-28},{x-23,y+9},{x-49,y-21},milk,4,164);
   curve({x-49,y-21},{x-64,y-52},{x+40,y-52},{x+32,y-14},milk,4,164);
   curve({x+32,y-14},{x+58,y-37},{x+91,y+5},{x+196,y-3},milk,4,164);
  }
  ridges(691,113,0x709698,0);ridges(786,123,0x4d786f,1);
  for(int i=0;i<2;i++){
   float y=910+76*i;
   curve({-30,y},{613,y-124},{1161,y+146},{2368,y-98},pale,6,167);
  }
  for(int i=0;i<690;i++){
   float x=997+r(1186),y=931+r(117);
   line({x,y},{x+49+r(31),y+r(5)},i%5?0x8db5b1:ochre,2+r(1),91);
  }
  gate();branches();
  for(int j=0;j<8;j++)bird(721+j*163+r(36),108+51*std::sin(j*.72f)+r(22),.72f+r(.33f),pale);
  bird(2456,124,1.21f,milk);bird(2536,86,.71f,milk);
  const wchar_t* title=L"长安春早";
  float y[4]={362,351,396,348};float rot[4]={-7,3,-6,5};
  for(int i=0;i<4;i++)glyph(title[i],{909+i*315.f,y[i]},338+(i%2)*7,
                             i%2?0xffb859:0xffd477,rot[i],251,true);
  curve({797,570},{1224,523},{1571,617},{2046,538},ochre,6,210);
  curve({921,588},{1193,546},{1680,621},{1927,566},rose,2,200);
  text(L"一城春色，写给明天",{1130,657},51,milk,1.30f);
  text(L"花信",{145,388},70,ochre,1.21f);
  line({121,438},{620,431},ochre,2,194);
  text(L"柳梢上，春天刚刚醒来。",{141,496},39,milk);
  text(L"紫燕掠过屋脊，",{143,559},39,milk);
  text(L"捎来一页晴空。",{138,624},39,milk);
  text(L"校园手记",{3017,118},49,light,1.19f);
  line({2973,169},{3234,173},light,3);
  for(int i=0;i<35;i++){
   float x=i<18?47+r(98):3385+r(90),y=527+r(575);
   ellipse(x,y,12+r(8),4+r(2),light,156);
  }
  for(int j=0;j<168;j++){
   float x=840+r(1010),y=1025+r(18),h=53+r(50);
   line({x,y},{x+r(25),y-h},0x91b685,4,176);
   if(j%4==0)ellipse(x,y-h,5+r(2),6+r(3),j%8?rose:ochre,227);
  }
  for(int j=0;j<4;j++)line({40,38.f+j},{3414,39.f+j},light,1.3f,62);
 }
};
int wmain(int argc,wchar_t** argv){
 if(argc!=2)return 2;
 GdiplusStartupInput input;ULONG_PTR token;
 if(GdiplusStartup(&token,&input,nullptr)!=Ok)return 3;
 int code=0;
 {
  FontFamily kai(L"KaiTi");if(!kai.IsAvailable())return 6;
  Bitmap page(W,H,PixelFormat32bppARGB);
  {Graphics g(&page);Board b{g};b.paint();}
  BitmapData data{};Rect rc(0,0,W,H);
  if(page.LockBits(&rc,ImageLockModeRead|ImageLockModeWrite,PixelFormat32bppARGB,&data)!=Ok)return 4;
  std::mt19937 rng(203);
  for(int y=0;y<H;y++){
   BYTE* p=static_cast<BYTE*>(data.Scan0)+y*data.Stride;
   for(int x=0;x<W;x++,p+=4){
    float n=(float(rng()%65536)/65535-.5f),d=(float(rng()%65536)/65535-.5f);
    float f=.91f+.27f*n+.087f*std::sin(x*.019f+y*.254f)*d;
    if((rng()%44)==0)f*=.51f;
    const int chalk[3]={62,72,32};
    for(int i=0;i<3;i++)p[i]=BYTE(std::clamp(int(chalk[i]+(p[i]-chalk[i])*f+11*n+6*d),0,255));
   }
  }
  page.UnlockBits(&data);
  CLSID jpeg{0x557cf401,0x1a04,0x11d3,{0x9a,0x73,0,0,0xf8,0x1e,0xf3,0x2e}};
  ULONG quality=95;EncoderParameters params{};params.Count=1;
  params.Parameter[0]={EncoderQuality,1,EncoderParameterValueTypeLong,&quality};
  code=page.Save(argv[1],&jpeg,&params)==Ok?0:5;
 }
 GdiplusShutdown(token);
 if(!code)std::cout<<"Original slate, 3456 x 1024, chalk lettering and gate panorama\n";
 return code;
}
