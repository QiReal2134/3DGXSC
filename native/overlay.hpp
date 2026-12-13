#pragma once
#include <cwchar>
#include <gdiplus.h>
#include "panel_geometry.hpp"
// A full-height sidelight: no central dialog and no low-resolution UI in the
// dynamic scene viewport. Minimal play HUD; richer controls only when paused.
namespace gxpanel7 {
using namespace Gdiplus;
inline constexpr const wchar_t* names[]={
 L"2F  田径场",L"2F  波浪看台",L"1F  花园步梯",L"B1  下沉中庭",L"1F  校门前庭",L"1F  绿荫花园",L"2F  操场连廊",L"屋顶网球场",
 L"2F  体育馆 · 篮球馆",L"B1  游泳馆",L"1F  第一食堂",L"1F  北楼门厅",L"1F  图书馆",L"2F  203 教室",L"2F  体育馆外",
 L"1F  第二食堂",L"1F → B1  体育区楼梯",L"B1  风雨操场",
 L"2F  201 教室",L"2F  202 教室",L"2F  203 教室",L"2F  204 教室",
 L"3F  301 教室",L"3F  302 教室",L"3F  303 教室",L"3F  304 教室",
 L"1F  北教学楼",L"2F  北教学楼",L"3F  北教学楼",L"4F  北教学楼",L"5F  北教学楼",
 L"1F  中庭楼",L"2F  中庭楼",L"3F  中庭楼",L"4F  中庭楼",L"5F  中庭楼",
 L"1F  中庭回廊",L"2F  中庭回廊",L"东侧教学楼",L"B1  体育区通廊",L"游泳馆入口 · 下行梯",
 L"B1  中庭连廊",L"B1  池畔通廊",L"中庭西侧步梯",L"体育馆楼梯",L"体育馆空桥",
 L"1F  南教学楼",L"2F  南教学楼",L"3F  南教学楼",L"4F  南教学楼",L"5F  南教学楼",L"6F  南教学楼",
 L"1F  体育区前庭",L"1F  南庭",L"校园上空",L"校园步道",L"B1  露天侧庭",
 L"2F  北楼挑空走廊",L"2F  北楼洗手间",L"2F  南楼洗手间",L"1F  游泳馆入口",
 L"1F  洗手间",L"2F  洗手间",L"3F  洗手间",L"4F  洗手间",L"5F  洗手间",L"6F  洗手间",L"1F  白桥花园",
#include "restroom_names.inc"
};
static_assert(std::size(names)==84);
inline constexpr int location8(int id){return index8::locations[id];}
inline const wchar_t* destination8(int id){return names[location8(id)];}
inline constexpr int topBand=184,bottomBand=150;
inline constexpr unsigned ink=0xfff4f3eb,soft=0xffc1cbc9,quiet=0xffa7b9b9,mint=0xfff0cd82,
 hoverink=0xff12272b,rule=0x48c9ddd9;
struct Pen7 {
 Graphics& g;
 FontFamily chinese;
 FontFamily number;
 Pen7(Graphics& graphics):g(graphics),chinese(L"Microsoft YaHei"),number(L"Segoe UI"){}
 void line(float x,float y,float u,float v,unsigned colour,float thickness=1.45f){
  Pen pen(Color(colour),thickness);
  pen.SetLineCap(LineCapRound,LineCapRound,DashCapRound);
  g.DrawLine(&pen,x,y,u,v);
 }
 void disk(float x,float y,float r,unsigned c){
  SolidBrush brush{Color(c)};g.FillEllipse(&brush,x-r,y-r,2*r,2*r);
 }
 void ring(float x,float y,float r,unsigned c,float width=1.55f){
  Pen pen(Color(c),width);g.DrawEllipse(&pen,x-r,y-r,2*r,2*r);
 }
 void box(float x,float y,float w,float h,unsigned c,float radius=0,unsigned outline=0,float thickness=1.f){
  SolidBrush brush{Color(c)};
  if(radius<.5f){g.FillRectangle(&brush,x,y,w,h);return;}
  const float d=2*radius;
  GraphicsPath path;
  path.AddArc(x,y,d,d,180,90);path.AddArc(x+w-d,y,d,d,270,90);
  path.AddArc(x+w-d,y+h-d,d,d,0,90);path.AddArc(x,y+h-d,d,d,90,90);path.CloseFigure();
  g.FillPath(&brush,&path);
  if(outline){Pen pen(Color(outline),thickness);g.DrawPath(&pen,&path);}
 }
 void label(const wchar_t* value,float x,float y,float w,float h,float px,unsigned c,bool bold=false,int align=0,bool latin=false){
  Font font(latin?&number:&chinese,px,bold?FontStyleBold:FontStyleRegular,UnitPixel);
  StringFormat fmt(StringFormat::GenericTypographic());
  fmt.SetFormatFlags(StringFormatFlagsNoWrap|StringFormatFlagsNoClip|StringFormatFlagsMeasureTrailingSpaces);
  fmt.SetAlignment(align==1?StringAlignmentCenter:align==2?StringAlignmentFar:StringAlignmentNear);
  fmt.SetLineAlignment(StringAlignmentCenter);
  fmt.SetTrimming(StringTrimmingNone);
  SolidBrush brush{Color(c)};
  g.DrawString(value,-1,&font,RectF(x,y,w,h),&fmt,&brush);
 }
 void key(const wchar_t* s,float x,float cy,float w,bool bright=false,float height=25){
  box(x,cy-height*.5f,w,height,bright?0x237CE2BF:0x1042565F,5,bright?0x8094E7CA:0x637F979E);
  label(s,x,cy-height*.5f-1,w,height,14.5f,bright?mint:0xFFCEDCDD,true,1,true);
 }
 void pin(float x,float y,unsigned c){
  Pen p(Color(c),1.8f);
  GraphicsPath path;
  path.AddArc(x-7.2f,y-9.3f,14.4f,14.4f,142.f,256.f);
  path.AddLine(x+5.68f,y+2.34f,x,y+9.5f);
  path.AddLine(x,y+9.5f,x-5.68f,y+2.34f);path.CloseFigure();
  g.DrawPath(&p,&path);ring(x,y-2.05f,2.26f,c,1.57f);
 }
 void arrow(float x,float y,unsigned c,float d=5){
  line(x-d,y-d,x,y,c,1.7f);line(x,y,x-d,y+d,c,1.7f);
 }
 void icon(int id,float x,float y,unsigned c){
  auto L=[&](float a,float b,float q,float d){line(x+a,y+b,x+q,y+d,c,1.55f);};
  auto B=[&](float a,float b,float q,float d,float rr){box(x+a,y+b,q,d,0,rr,c,1.45f);};
  auto R=[&](float a,float b,float d){ring(x+a,y+b,d,c,1.45f);};
  switch(id){
   case 0:B(-7.4f,-9.5f,14.8f,19,7.4f);B(-4,-6,8,12,4);break;
   case 1:{Pen p(Color(c),1.6f);g.DrawBezier(&p,x-10,y-4,x-2,y-13,x+3,y+2,x+10,y-6);
           L(-8,-4,-8,7);L(8,-4,8,7);L(-9,7,9,7);L(-5,3,5,3);break;}
   case 16:case 2:L(-9,8,-9,3);L(-9,3,-3,3);L(-3,3,-3,-2);L(-3,-2,3,-2);L(3,-2,3,-7);L(3,-7,9,-7);L(-4,8,9,8);break;
   case 3:B(-8.5f,-8.5f,17,17,2);B(-3.8f,-3.8f,7.6f,7.6f,1.6f);L(-8,0,-4,0);L(4,0,8,0);break;
   case 4:L(-9,8,-9,-7);L(-9,-7,9,-7);L(9,-7,9,8);L(-4,8,-4,0);L(4,8,4,0);
           {Pen p(Color(c),1.6f);g.DrawArc(&p,x-4,y-4,8.f,8.f,180.f,180.f);}L(-9,-4,9,-4);break;
   case 23:case 5:{Pen p(Color(c),1.55f);g.DrawBezier(&p,x-5,y+5,x-11,y-7,x+4,y-5,x+7,y-10);
           g.DrawBezier(&p,x+7,y-10,x+10,y+1,x+6,y+8,x-5,y+5);L(-8,9,3,-2);break;}
   case 22:case 18:case 6:L(-10,1,10,1);L(-10,-4,10,-4);L(-7,-6,-7,8);L(7,-6,7,8);L(-2,-4,-2,1);L(2,-4,2,1);break;
   case 7:B(-9,-6.8f,18,13.6f,1);L(0,-8,0,8);L(-9,-4,9,-4);L(-9,4,9,4);L(-6,0,6,0);break;
   case 17:case 8:R(0,0,8.7f);L(-8.5f,0,8.5f,0);L(0,-8.5f,0,8.5f);
           {Pen p(Color(c),1.3f);g.DrawBezier(&p,x-6,y-6,x-1,y-3,x-1,y+3,x-6,y+6);g.DrawBezier(&p,x+6,y-6,x+1,y-3,x+1,y+3,x+6,y+6);}break;
   case 21:case 9:{Pen p(Color(c),1.55f);for(float k:{-4.5f,0.f,4.5f})g.DrawBezier(&p,x-9,y+k,x-3,y+k-5,x+2,y+k+5,x+9,y+k-1);break;}
   case 15:case 10:L(-5,-8,-5,9);L(-8,-8,-8,-2);L(-2,-8,-2,-2);L(-8,-2,-2,-2);L(6,2,6,9);B(3,-8,6,10,3);break;
   case 11:L(-9,8,9,8);L(0,8,0,-7);L(0,1,-8,-7);L(0,1,8,-7);L(-8,-7,8,-7);L(-8,-7,-8,-4);L(8,-7,8,-4);break;
   case 12:L(0,-4,0,8);L(-9,-7,-9,5);L(9,-7,9,5);L(-9,5,0,8);L(0,8,9,5);L(-9,-7,0,-4);L(0,-4,9,-7);break;
   case 19:case 20:R(-5,-7,2);R(5,-7,2);L(-5,-3,-5,8);L(-8,-2,-2,-2);L(2,4,8,4);L(2,4,5,-3);L(8,4,5,-3);L(5,4,5,8);break;
   case 13:B(-9,-7,18,12,1.8f);L(-5,9,5,9);L(0,5,0,9);L(-5,-3,4,-3);L(-5,1,0,1);break;
   default:B(-9,-7,18,14,6);L(-8,0,8,0);L(-7,3,7,3);L(-3,7,-3,3);L(3,3,3,7);break;
  }
 }
 void fade(float x,float y,float w,float h,unsigned c1,unsigned c2,bool vert=false){
  LinearGradientBrush grad(PointF(x,y),PointF(vert?x:x+w,vert?y+h:y),Color(c1),Color(c2));
  grad.SetWrapMode(WrapModeTileFlipXY);g.FillRectangle(&grad,x,y,w,h);
 }
 void sunny(float x,float y,unsigned c,float r,bool moon=false){
  if(moon){
   Pen p(Color(c),1.7f);
   g.DrawArc(&p,x-r*.77f,y-r*.77f,r*1.54f,r*1.54f,15.f,232.f);
   g.DrawBezier(&p,x-r*.3f,y-r*.71f,x-r*.38f,y-r*.035f,x+r*.10f,y+r*.39f,x+r*.753f,y+r*.2f);
   return;
  }
  ring(x,y,r*.50f,c,1.7f);
  for(int k=0;k<8;k++){
   float a=k*PI7*.25f,u=std::cos(a),v=std::sin(a);
   line(x+r*.77f*u,y+r*.77f*v,x+r*u,y+r*v,c,1.6f);
  }
 }
 void atmosphere(int type,float x,float y,float r,unsigned c,bool moon=false){
  if(type==0){sunny(x,y,c,r,moon);return;}
  if(type==1){
   Pen p(Color(c),1.8f);p.SetLineJoin(LineJoinRound);
   GraphicsPath cloud;
   auto pt=[&](float u,float v){return PointF(x+r*u,y+r*v);};
   cloud.AddBezier(pt(-.62f,.14f),pt(-1.03f,.14f),pt(-1.18f,-.57f),pt(-.54f,-.56f));
   cloud.AddBezier(pt(-.54f,-.56f),pt(-.39f,-1.21f),pt(.31f,-1.07f),pt(.46f,-.54f));
   cloud.AddBezier(pt(.46f,-.54f),pt(1.18f,-.6f),pt(1.04f,.15f),pt(.65f,.15f));
   cloud.AddLine(pt(.65f,.15f),pt(-.62f,.14f));g.DrawPath(&p,&cloud);
   for(int k=-1;k<=1;k++)line(x+k*r*.47f+r*.09f,y+r*.41f,x+k*r*.47f-r*.08f,y+r*.84f,c,1.65f);
  }else{
   for(int k=0;k<6;k++){
    float a=k*PI7/3.f+PI7*.5f,u=std::cos(a),v=std::sin(a);
    line(x,y,x+u*r,y+v*r,c,1.6f);
    for(float s:{-1.f,1.f})line(x+u*r*.56f,y+v*r*.56f,x+(u*.77f+v*s*.22f)*r,y+(v*.77f-u*s*.22f)*r,c,1.3f);
   }
  }
 }
 void crest(float x,float y,unsigned c){
  // Three open bays, echoing the curved portico of the school entrance.
  for(int k=0;k<3;k++){
   float r=5.f+k*4.7f;Pen p(Color(c),1.9f);
   g.DrawArc(&p,x-r,y-r,r*2,r*2,180.f,180.f);
   line(x-r,y,x-r,y+10.f,c,1.9f);line(x+r,y,x+r,y+10.f,c,1.9f);
  }
  line(x-19,y+10,x+19,y+10,c,1.7f);
 }
 void serif(const wchar_t* text,float x,float y,float sz,unsigned colour){
  FontFamily family(L"SimSun");Font f(family.IsAvailable()?&family:&chinese,sz,FontStyleRegular,UnitPixel);
  StringFormat fmt(StringFormat::GenericTypographic());fmt.SetFormatFlags(StringFormatFlagsNoWrap|StringFormatFlagsNoClip);
  SolidBrush b{Color(colour)};g.DrawString(text,-1,&f,PointF(x,y),&fmt,&b);
 }
 void shadowLabel(const wchar_t*t,float x,float y,float w,float h,float px,unsigned col,bool bold=false,int align=0,bool latin=false){
  label(t,x+1,y+1.6f,w,h,px,0x9a081317,bold,align,latin);
  label(t,x,y,w,h,px,col,bold,align,latin);
 }
 static std::wstring clockText(int t){
  wchar_t a[12];std::swprintf(a,12,L"%02d:%02d",t/60,t%60);return a;
 }
 static const wchar_t* weatherName(int i){return i==0?L"晴天":i==1?L"雨天":L"雪天";}
 static std::wstring title(int id){
  std::wstring a=names[id];size_t j=a.find(L"  ");return j==std::wstring::npos?a:a.substr(j+2);
 }
 static std::wstring floorName(int id){
  std::wstring a=names[id];size_t j=a.find(L"  ");return j==std::wstring::npos?L"":a.substr(0,j);
 }
 void item(int id,int group,int active,int hover,int route){
  const auto r=placeBox(id,group);
  const int region=location8(id);
  const bool current=region==active,hot=id==hover,goal=id==route;
  unsigned c=hot||current||goal?mint:ink;
  if(group)box(r.x,r.y,r.w,r.h,hot?0x25eacf8b:current?0x19eacf8b:0x0da4c8c4,5,hot?0x60eacf8b:0x1895b5b2);
  else if(hot)fade(r.x+1,r.y+1,r.w-1,r.h-1,0x28eacf8b,0x06eacf8b);
  if(current||hot)line(r.x+1,r.y+9,r.x+1,r.y+r.h-9,c,2.4f);
  const float cy=r.y+r.h*.5f;
  if(group==2){
   const auto& room=index8::facilities[region-68];
   auto floor=std::to_wstring(room.floor)+L"F";
   label(floor.c_str(),r.x+16,r.y-1,44,r.h,18.8f,c,true,0,true);
   line(r.x+56,r.y+13,r.x+56,r.y+r.h-13,rule,1);
   label(room.opposed?L"对门":L"并排",r.x+73,r.y-1,64,r.h,17.4f,c,current);
   if(goal)pin(r.x+r.w-21,cy,mint);else if(hot)arrow(r.x+r.w-17,cy,mint,4);
   return;
  }
  if(goal)pin(r.x+24,cy,mint);
  else icon(group==1?13:id,r.x+23,cy,hot||current?mint:quiet);
  auto t=title(region);if(id==7)t=L"屋顶网球场";if(id==8)t=L"篮球馆";if(id==16)t=L"体育区楼梯";
  label(t.c_str(),r.x+46,r.y-1,175,r.h,group?19.4f:18.3f,c,current);
  if(group==1){
   bool north=region==18||region==19||region==22||region==23;
   label(north?L"北楼":L"中庭楼",r.x+r.w-97,r.y-1,78,r.h,16.4f,current||hot?mint:soft,false,2);
  }else{
   auto floor=floorName(region);if(id==16)floor=L"B1";if(id==7)floor=L"RF";
   if(!hot)label(floor.c_str(),r.x+r.w-51,r.y-1,37,r.h,14.5f,current?mint:quiet,false,2,true);
   else arrow(r.x+r.w-17,cy,mint,4);
  }
 }
 void places(const Control7&c,int active,int hover){
  for(int k=0;k<2;k++){
   auto r=placeBox(index8::teleport+k);bool sel=int(c.guiding)==k;
   if(hover==index8::teleport+k)fade(r.x,r.y,r.w,r.h,0x25dce7df,0x04dce7df);
   ring(r.x+12,r.y+21,6,sel?mint:quiet,1.35f);
   if(sel)disk(r.x+12,r.y+21,3.3f,mint);
   label(k==0?L"直接前往":L"步行引导",r.x+29,r.y-1,107,r.h,17.f,sel?mint:soft,sel);
  }
  label(L"N   切换方式",449,229,179,42,15,quiet,false,2);
  const wchar_t* groups[]={L"校园总览",L"教室",L"洗手间"};
  for(int k=0;k<3;k++){
   auto r=placeBox(index8::category+k);
   bool sel=c.category==k,hot=hover==index8::category+k;
   box(r.x,r.y,r.w,r.h,sel?0x21eacd8b:hot?0x1ccedbd8:0x0e94bcb9,6,sel?0x78eacd8b:0x33859f9b);
   label(groups[k],r.x,r.y-1,r.w,r.h,17.5f,sel?mint:hot?ink:soft,sel,1);
  }
  label(L"A / D   切换分类",440,277,188,40,15,quiet,false,2);
  if(c.category==0)line(346,339,346,753,0x28c0d0cb,1.f);
  else if(c.category==1){
   label(L"二层",68,336,160,44,19,mint,true);
   label(L"三层",366,336,160,44,19,mint,true);
   label(L"方向键选择教室     ·     Enter 确认",68,715,555,43,16.3f,soft);
  }else{
   const wchar_t* blocks[]={L"北楼",L"中庭楼",L"南楼"};
   for(int i=0;i<3;i++)label(blocks[i],68.f+194*i,335,180,44,18.3f,mint,true);
   line(68,718,630,718,rule,1.f);
   label(L"对门：女厕靠窗    /    并排：男厕靠窗",68,720,378,45,16.4f,soft);
   label(L"楼层排布为估算",447,720,181,45,15.8f,quiet,false,2);
  }
  for(int col=0;col<columns(c.category);col++)for(int row=0;row<rows(c.category,col);row++)
   item(cell(c.category,col,row),c.category,active,hover,c.navigate);
 }
 void weather(const Control7&c,int hover,bool used){
  for(int k=0;k<3;k++){
   auto r=placeBox(preset+k);bool sel=k==c.sky.weather,hot=hover==k+preset;
   unsigned col=sel?mint:hot?ink:soft;
   if(sel||hot)fade(r.x,r.y,r.w,r.h,0x1ceec983,0x05eec983,true);
   atmosphere(k,r.x+42,r.y+44,16.2f,col);
   label(weatherName(k),r.x+73,r.y+11,97,63,22,col,sel);
   line(r.x,r.y+r.h,r.x+r.w,r.y+r.h,sel?mint:rule,sel?2.25f:1.f);
  }
  label(clockText(c.sky.clock()).c_str(),68,367,211,63,43.f,ink,false,0,true);
  label(L"校园时间",219,385,133,39,16.4f,soft);
  for(int k=0;k<2;k++){
   auto r=placeBox(earlier+k);unsigned col=hover==earlier+k?mint:ink;
   float x=r.x+r.w/2.f,y=r.y+r.h/2.f;
   line(x-8,y,x+8,y,col,1.9f);if(k)line(x,y-8,x,y+8,col,1.9f);
  }
  auto r=placeBox(slider);float y=r.y+16.f;
  float q=r.x+r.w*c.sky.clock()/1440.f;
  line(r.x,y,r.x+r.w,y,0x64b5ccc8,1.9f);line(r.x,y,q,y,mint,2.f);
  for(int k=0;k<5;k++){
   float u=r.x+k*r.w/4.f;
   line(u,y-4,u,y+4,0x88d7e0dc,1.2f);
   const wchar_t* text[]={L"00",L"06",L"12",L"18",L"24"};
   label(text[k],u-20,y+8,40,26,14.5f,soft,false,1,true);
  }
  disk(q,y,c.scrub||hover==slider?7.8f:5.8f,mint);
  struct Setting{const wchar_t* name;const wchar_t* key;bool on;};
  Setting values[]={{L"自动昼夜",L"P",c.sky.cycle},{L"光追质量",L"F8",used},{L"动态分辨率",L"F9",c.sky.adaptive},{L"锁定 60 帧",L"",c.sky.cap}};
  for(int i=0;i<4;i++){
   auto a=placeBox(autoTime+i);auto& v=values[i];bool hot=hover==autoTime+i;
   if(hot)fade(a.x,a.y,a.w,a.h,0x1ccee4dc,0x03cee4dc);
   label(v.name,a.x+4,a.y-1,208,a.h,19,hot?mint:ink);
   label(v.key,a.x+221,a.y-1,56,a.h,15,quiet,false,0,true);
   bool enabled=i!=1||c.rtAvailable;
   const wchar_t* status=!enabled?L"不可用":(i==1?(used?c.sky.rtName():(c.sky.rt?L"显存保护":L"关闭")):(v.on?L"开启":L"关闭"));
   label(status,a.x+327,a.y-1,167,a.h,17,v.on?mint:soft,false,2);
   float u=a.x+a.w-34,y1=a.y+a.h*.5f;
   if(i==1){
    for(int s=0;s<3;s++){
     bool lit=used&&c.sky.rtQuality>s;
     box(u-20.f+s*15.f,y1-6.f,10.f,12.f,lit?mint:0x44899b9b,2.5f);
    }
   }else{
    line(u-13,y1,u+13,y1,v.on?0xaff4cd7c:0x63899b9b,3.5f);
    disk(u+(v.on?13.f:-13.f),y1,6.7f,v.on?mint:quiet);
   }
   if(i<3)line(a.x+3,a.y+a.h,a.x+a.w,a.y+a.h,0x28b5c2bf,1.f);
  }
 }
 void controls(){
  struct Entry{const wchar_t* title,*key;};
  const Entry e[]={
   {L"移动   /   冲刺",L"W A S D    /    Shift"},{L"跳跃   ·   长按跳得更高",L"Space"},
   {L"环视   /   键盘转向",L"鼠标    /    Q  R"},{L"第三人称   /   调整距离",L"V    /    滚轮"},
   {L"切换角色   /   切换导览分类",L"J    /    A  D"},
   {L"自由飞行   /   升至校园上空",L"G    /    Y"},{L"上升   /   下降",L"Space    /    C"},
   {L"飞行加速   /   精细移动   /   悬停",L"Shift    /    Z    /    X"},
   {L"晴天   /   雨天   /   雪天",L"F5    /    F6    /    F7"},{L"调整时间   /   自动昼夜",L"[    ]    /    P"},
   {L"踢球   /   复位足球",L"F    /    B"},{L"回到起点   /   步行引导",L"T    /    N"},
   {L"隐藏界面   /   性能   /   全屏",L"F1    /    F3    /    F11"},
   {L"导览   /   环境   /   返回",L"M    /    K    /    Esc"}};
  for(int i=0;i<int(std::size(e));i++){
   float y=240+i*37.25f;
   label(e[i].title,69,y,367,37,17.9f,ink);
   label(e[i].key,396,y,227,37,16.1f,i>=5&&i<=9?mint:soft,false,2);
   if(i==4||i==7||i==9)line(68,y+37,627,y+37,0x3abccec7,1);
  }
 }
 void menuScreen(const Control7&c,int active,int hover,bool used,float w,float h){
  float top=(900-h)*.5f;
  box(-2,top-2,w+4,h+4,0x2606171b);
  fade(-2,top-2,640,h+4,0xfa0b1c22,0xee102329);
  fade(637.5f,top-2,341,h+4,0xee102329,0x00102329);
  crest(87,61,mint);
  label(L"校园漫游",122,41,140,36,18,soft);
  line(219,58,258,58,0x9df2d496,1.2f);
  label(L"西安",274,41,120,35,16,quiet);
  serif(L"高新三初",64,93,48,ink);
  const wchar_t* tabs[]={L"校园导览",L"天气与时间",L"操作说明"};
  line(68,220,630,220,rule,1.f);
  for(int i=0;i<3;i++){
   auto r=placeBox(tab+i);bool sel=c.page==i,hot=hover==tab+i;
   label(tabs[i],r.x+2,r.y-2,r.w,r.h,20.5f,sel?mint:hot?ink:soft,sel);
   if(sel)line(r.x+2,220,r.x+(i==1?113:91),220,mint,2.4f);
  }
  if(c.page==0)places(c,active,hover);
  if(c.page==1)weather(c,hover,used);
  if(c.page==2)controls();
  line(68,774,630,774,rule,1.f);
  auto a=placeBox(index8::goOn);unsigned tone=hover==index8::goOn?ink:mint;
  line(a.x+5,a.y+31,a.x+30,a.y+31,tone,1.7f);arrow(a.x+31,a.y+31,tone,6.5f);
  label(L"继续漫游",a.x+52,a.y-2,150,a.h,22,tone,true);
  a=placeBox(index8::exitApp);
  label(L"退出游戏",a.x,a.y-1,a.w-10,a.h,17,hover==index8::exitApp?0xffffb6a5:soft,false,2);
  fade(0,top+h-157,w,157,0x0006161e,0x7906161e,true);
  bool night=c.sky.clock()<360||c.sky.clock()>=1100;
  atmosphere(c.sky.weather,w-187,top+h-100,13,ink,night);
  shadowLabel(clockText(c.sky.clock()).c_str(),w-164,top+h-130,105,56,30.f,ink,false,2,true);
  shadowLabel(names[active],w-433,top+h-79,375,40,19,ink,false,2);
 }
 void hudScreen(const Control7&c,int active,int left,int clock,int level,bool used,int alt,int speed,float w,float h){
  float top=(900-h)*.5f,bottom=top+h;
  const bool expanded=!c.locked||c.arrived>0||c.notice>0||c.avatarNotice>0;
  // No separate floating cards: a subtle corner veil protects white text.
  fade(0,top,w,expanded?127:95,expanded?0x8e071723:0x62071723,0x0009161d,true);
  bool night=c.sky.clock()<360||c.sky.clock()>=1100;
  atmosphere(c.sky.weather,51,top+47,10.4f,mint,night);
  shadowLabel(clockText(c.sky.clock()).c_str(),75,top+28,72,37,19,ink,true,0,true);
  line(146,top+39,146,top+55,0x87eae9dc,1);
  shadowLabel(names[active],165,top+26,358,41,18.6f,ink,true);
  if(c.fly){
   wchar_t t[96];std::swprintf(t,96,L"飞行   %d m     ·     %.1f m/s",alt,speed/10.f);
   shadowLabel(t,43,top+65,410,34,16.8f,ink,true);
  }else if(c.avatarNotice>0){
   auto t=std::wstring(L"当前角色    ")+c.p.avatarName();
   shadowLabel(t.c_str(),42,top+63,490,35,17.f,mint,true);
  }else if(c.notice>0){
   std::wstring rtTag=used?(std::wstring(L"    光追:")+c.sky.rtName()):L"    光栅";
   std::wstring t=std::wstring(weatherName(c.sky.weather))+(c.sky.cycle?L"    时间流逝":L"")+rtTag+(c.sky.adaptive?L"    动态分辨率":L"");
   shadowLabel(t.c_str(),42,top+63,490,35,16.f,ink);
  }
  if(c.locked&&!c.menu&&!c.fly){
   disk(w*.5f,450,2.6f,0x7c09202a);disk(w*.5f,450,1.37f,0xdcfdf8e9);
  }
  if(!c.locked||c.fly||c.p.nearBall||c.navigate>=0||c.arrived>0){
   fade(0,bottom-110,w,110,0x00091c25,0xb8081922,true);
  }
  if(!c.locked){
   shadowLabel(L"单击环视     ·     WASD  移动",43,bottom-77,375,52,18.3f,ink,true);
  }else if(c.fly){
   shadowLabel(L"空格 / C   升降      Shift   加速      Z   微调      X   悬停",43,bottom-74,680,45,16.4f,ink);
  }else if(c.p.nearBall){
   shadowLabel(L"F    踢球",43,bottom-76,304,51,20.f,mint,true);
  }
  if(!c.locked||c.arrived>0||c.fly)
   shadowLabel(c.fly?L"Y    升至上空      G    返回步行":L"M    导览      K    天气      G    飞行      H    操作",w-510,bottom-76,467,50,17.4f,ink,true,2);
  if(c.p.score>0&&(active==0||active==1||active==14)){
   auto t=L"进球  "+std::to_wstring(c.p.score);shadowLabel(t.c_str(),43,top+102,180,37,17.5f,ink,true);
  }
  if(c.navigate>=0&&!c.fly&&c.navigate<walk7::Body::destinations){
   float x=w*.5f,y=bottom-58;
   std::wstring s=gxpanel7::destination8(c.navigate);
   if(left==0)s=L"已到达   "+s;
   else if(left<0)s=left==-3?L"正在规划路线…":L"请回到步道";
   else{
    s+=L"    "+std::to_wstring(left)+L" m";
    if(level)s+=level>0?L"    上楼":L"    下楼";
    float phi=clock*PI7/24.f;
    auto pg=g.Save();g.TranslateTransform(x-188,y);g.RotateTransform(phi*180.f/PI7);
    line(-8,7,0,-8,mint,2.6f);line(0,-8,8,7,mint,2.6f);g.Restore(pg);
   }
   shadowLabel(s.c_str(),x-170,y-25,363,50,19.f,ink,true,1);
  }
 }
};
}
inline void overlay9(unsigned* pixels,int tw,int th,int W,int H,const Control7&c,int active,int hover,int fps,int left,int clock,int level,
                     bool used,int scale,int memory,int ms,int alt,int speed,int bands=0){
 using namespace Gdiplus;
 constexpr int upper=gxpanel7::topBand,lower=gxpanel7::bottomBand;
 if(!bands)std::memset(pixels,0,size_t(tw)*th*4);
 if(bands&1)std::memset(pixels,0,size_t(tw)*upper*4);
 if(bands&2)std::memset(pixels+size_t(tw)*(th-lower),0,size_t(tw)*lower*4);
 if(!c.menu&&!c.hud&&fps<0)return;
 if(active<0||active>=int(std::size(gxpanel7::names)))active=55;
 Bitmap b(tw,th,tw*4,PixelFormat32bppPARGB,reinterpret_cast<BYTE*>(pixels));Graphics g(&b);
 g.SetPageUnit(UnitPixel);g.SetSmoothingMode(SmoothingModeAntiAlias);
 g.SetTextRenderingHint(TextRenderingHintAntiAliasGridFit);g.SetCompositingMode(CompositingModeSourceOver);
 if(bands&1)g.SetClip(Rect(0,0,tw,upper));
 if(bands&2)g.SetClip(Rect(0,th-lower,tw,lower),bands==3?CombineModeUnion:CombineModeReplace);
 float k=std::min(W/1600.f,H/900.f),w=W/k,h=H/k;
 g.ScaleTransform(tw/w,th/h);g.TranslateTransform(0.f,(h-900)*.5f);
 gxpanel7::Pen7 p(g);
 if(c.menu)p.menuScreen(c,active,hover,used,w,h);
 else if(c.hud)p.hudScreen(c,active,left,clock,level,used,alt,speed,w,h);
 if(fps>=0){
  float y=(900-h)*.5f;
  const wchar_t* mode=used?(c.sky.rtQuality==3?L"DXR ULTRA":c.sky.rtQuality==2?L"DXR HIGH":L"DXR STD"):L"RASTER";
  wchar_t msg[184];std::swprintf(msg,184,L"%d FPS     %.1f ms     %d%%     %d MiB     %ls",fps,ms*.1f,scale,memory,mode);
  p.shadowLabel(msg,w-568,y+25,526,44,17.5f,gxpanel7::ink,true,2,true);
 }
 g.Flush(FlushIntentionSync);
}
