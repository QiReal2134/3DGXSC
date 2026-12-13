#pragma once
namespace gxpanel7 {
struct Rect7{
 float x,y,w,h;
 bool contains(float X,float Y)const{return X>=x&&Y>=y&&X<x+w&&Y<y+h;}
};
inline constexpr int order8[22]={4,5,2,6,0,1,14,7,3,16,21, 13,11,18,12,19,20,8,10,15,17,9};
inline constexpr Rect7 placeBox(int id){
 if(id==22)return {66,793,217,62};
 if(id==23)return {500,800,138,49};
 if(id==24||id==25)return {64.f+(id-24)*143.f,241,137,42};
 if(id>=26&&id<=28){
  if(id==26)return {66,164,128,57};
  if(id==27)return {223,164,157,57};
  return {415,164,135,57};
 }
 if(id>=29&&id<=31)return {67.f+(id-29)*192.f,250,178,99};
 if(id==32)return {82,443,530,51};
 if(id==33)return {486,374,57,53};
 if(id==34)return {562,374,58,53};
 if(id>=35&&id<=38)return {67,522.f+58.f*(id-35),565,55};
 for(int k=0;k<22;k++)if(order8[k]==id)return {k<11?62.f:360.f,300.f+(k%11)*41.45f,277,40};
 return {0,0,0,0};
}
inline int hit(float x,float y,int page){
 for(int id=22;id<=28;id++)if((page==0||(id!=24&&id!=25))&&placeBox(id).contains(x,y))return id;
 if(page==0)for(int i=0;i<22;i++)if(placeBox(i).contains(x,y))return i;
 if(page==1)for(int i=29;i<=38;i++)if(placeBox(i).contains(x,y))return i;
 return -1;
}
inline V2 logical(float x,float y,float w,float h){
 float k=std::min(w/1600.f,h/900.f);return {x/k,(y-.5f*(h-k*900))/k};
}
}
inline int pick7(float u,float v){return gxpanel7::hit(1600*u,900*v,0);}
