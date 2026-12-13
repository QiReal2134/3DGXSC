#pragma once
// Loading uses the same portico and typography as the in-game guide, not
// another UI stack or a splash bitmap. Stages correspond to real work.
inline void drawOpening9(Gdiplus::Graphics&g,int width,int height,int phase){
 using namespace Gdiplus;
 using namespace gxpanel7;
 g.SetSmoothingMode(SmoothingModeAntiAlias);
 g.SetTextRenderingHint(TextRenderingHintAntiAliasGridFit);
 g.Clear(Color(255,11,28,34));float k=std::min(width/1600.f,height/900.f);
 float w=width/k,h=height/k;
 g.ScaleTransform(k,k);g.TranslateTransform(0,(h-900)*.5f);
 Pen7 ui(g);float top=(900-h)*.5f;
 ui.fade(-2,top-2,w+4,h+4,0xff0a1b22,0xff224348);
 // A sectional line drawing: the sports stand and the school's arched walk.
 float base=637;
 for(int j=0;j<3;j++){
  float start=709+256.f*j;
  Pen pen(Color(170,188,205,197),1.55f);
  g.DrawBezier(&pen,start,357.f,start+78.f,289.f,start+177.f,356.f,start+256.f,311.f);
  g.DrawBezier(&pen,start,364.f,start+78.f,296.f,start+177.f,363.f,start+256.f,318.f);
  ui.line(start+22,353,start+22,base,0x70cce0d9,1.4f);
  ui.line(start+22,465,start+73,335,0x70cce0d9,1.35f);
  for(int k=0;k<4;k++){
   float x=start+38+52.f*k;
   Pen edge(Color(104,185,208,197),1.25f);
   g.DrawArc(&edge,x,541.f,44.f,49.f,180.f,180.f);
   ui.line(x,565,x,base,0x68b9d0c5,1.25f);ui.line(x+44,565,x+44,base,0x68b9d0c5,1.25f);
  }
 }
 ui.line(668,base,1527,base,0x88d6e4d8,1.8f);
 for(int j=0;j<5;j++)ui.line(702,481+j*9,1488,481+j*9,0x428baaa5,1.2f);
 ui.line(705,468,1488,468,0x7ac5d9c6,1.2f);
 ui.line(705,530,1488,530,0x7ac5d9c6,1.2f);
 ui.disk(1333,245,33,0xffefca7c);
 ui.crest(138,322,mint);ui.label(L"校园漫游",175,300,130,43,20,soft);
 ui.line(289,321,323,321,0xc3ecc37f);ui.label(L"西安",343,299,114,44,18,soft);
 ui.serif(L"高新三初",111,372,74,ink);
 const wchar_t* text[]={L"正在打开校园",L"正在载入建筑与材质",L"正在构建光照",L"正在连接校园步道",L"正在准备第一视角"};
 phase=std::clamp(phase,0,4);
 ui.label(text[phase],119,513,390,43,18.5f,soft);
 ui.line(119,573,467,573,0x55b6cbc2,1.25f);
 ui.line(119,573,119+348*(phase+1)/5.f,573,mint,2.3f);
 g.Flush(FlushIntentionSync);
}
inline void startup7(Control7&c,int phase=0){
 HDC dc=GetDC(c.hwnd);if(!dc)return;
 {
  using namespace Gdiplus;
  Bitmap panel(c.width,c.height,PixelFormat32bppPARGB);
  Graphics draw(&panel);drawOpening9(draw,c.width,c.height,phase);
  Graphics target(dc);target.DrawImage(&panel,0,0,c.width,c.height);
 }
 ReleaseDC(c.hwnd,dc);
}
inline void testOpening9(Archive7&files,const fs::path& path){
 using namespace Gdiplus;
 vector<u32> bgra(1920*1080);
 {Bitmap image(1920,1080,1920*4,PixelFormat32bppPARGB,(BYTE*)bgra.data());Graphics draw(&image);drawOpening9(draw,1920,1080,2);}
 for(auto& c:bgra)c=(c&0xff00ff00)|((c&255)<<16)|((c>>16)&255);
 files.save(path,bgra.data(),1920,1080,1920*4);
}
