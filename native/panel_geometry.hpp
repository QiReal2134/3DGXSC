#pragma once
#include "destinations.hpp"

// A single coordinate system for GDI+, mouse picking, and keyboard traversal.
// Destination IDs are stable across tabs; actions start above the final stop.
namespace gxpanel7 {
struct Rect7{
 float x,y,w,h;
 bool contains(float X,float Y)const{return X>=x&&Y>=y&&X<x+w&&Y<y+h;}
};
inline constexpr int tab=110,preset=113,slider=116,earlier=117,later=118,
                     autoTime=119,trace=120,adaptive=121,frameCap=122;
inline constexpr int order8[]={4,5,22,2,6,0,1,14,46,7,3,16,23, 13,11,18,12,19,20,8,10,15,21,9,45,17};
static_assert(walk7::Body::destinations<=index8::action&&tab>=index8::category+index8::categories);
inline constexpr int columns(int group){return group==3?1:group==2?3:2;}
inline constexpr int rows(int group,int col){return group==0?13:group==1?4:group==3?int(std::size(index8::perimeter)):col==2?6:5;}
inline constexpr int cell(int group,int col,int row){
 if(group==0)return order8[13*col+row];
 if(group==1)return index8::classrooms[4*col+row];
 if(group==3)return index8::perimeter[row];
 return index8::facilities[5*col+row].destination;
}
inline constexpr bool completeMenu(){
 bool found[walk7::Body::destinations]={};
 for(int g=0;g<index8::categories;g++)for(int c=0;c<columns(g);c++)for(int r=0;r<rows(g,c);r++){
  int id=cell(g,c,r);
  if(id<0||id>=walk7::Body::destinations)return false;
  found[id]=true;
 }
 for(bool listed:found)if(!listed)return false;
 return true;
}
static_assert(completeMenu(),"Destination missing from the map");
inline constexpr Rect7 cellBox(int group,int col,int row){
 if(group==0)return {62.f+298*col,330.f+33.55f*row,277,32.8f};
 if(group==1)return {62.f+298*col,390.f+82*row,277,70};
 if(group==3)return {64,347.f+91*row,566,78};
 return {62.f+194*col,385.f+54*row,183,48};
}
inline constexpr Rect7 placeBox(int id,int group=0){
 if(id==index8::goOn)return {66,793,217,62};
 if(id==index8::exitApp)return {500,800,138,49};
 if(id==index8::teleport||id==index8::guide)return {64.f+(id-index8::teleport)*143.f,230,137,42};
 if(id>=index8::category&&id<index8::category+index8::categories)return {64.f+(id-index8::category)*104.f,278,98,40};
 if(id>=tab&&id<tab+3){
  if(id==tab)return {66,164,128,57};
  if(id==tab+1)return {223,164,157,57};
  return {415,164,135,57};
 }
 if(id>=preset&&id<preset+3)return {67.f+(id-preset)*192.f,250,178,99};
 if(id==slider)return {82,443,530,51};
 if(id==earlier)return {486,374,57,53};
 if(id==later)return {562,374,58,53};
 if(id>=autoTime&&id<=frameCap)return {67,522.f+58.f*(id-autoTime),565,55};
 if(group>=0&&group<index8::categories)
  for(int col=0;col<columns(group);col++)for(int row=0;row<rows(group,col);row++)
   if(cell(group,col,row)==id)return cellBox(group,col,row);
 return {0,0,0,0};
}
inline int moveFocus(int id,int group,int dx,int dy){
 const int count=columns(group);
 for(int col=0;col<count;col++)for(int row=0;row<rows(group,col);row++){
  if(cell(group,col,row)!=id)continue;
  const int to=(col+dx+count)%count,n=rows(group,to);
  return cell(group,to,dx?std::min(row,n-1):(row+dy+n)%n);
 }
 return cell(group,0,0);
}
inline int hit(float x,float y,int page,int group=0){
 for(int i=tab;i<tab+3;i++)if(placeBox(i).contains(x,y))return i;
 const int last=page==0?index8::category+index8::categories-1:index8::exitApp;
 for(int i=index8::goOn;i<=last;i++)if(placeBox(i).contains(x,y))return i;
 if(page==0&&group>=0&&group<index8::categories){
  for(int col=0;col<columns(group);col++)for(int row=0;row<rows(group,col);row++)
   if(cellBox(group,col,row).contains(x,y))return cell(group,col,row);
 }
 if(page==1)for(int i=preset;i<=frameCap;i++)if(placeBox(i).contains(x,y))return i;
 return -1;
}
inline V2 logical(float x,float y,float w,float h){
 float k=std::min(w/1600.f,h/900.f);return {x/k,(y-.5f*(h-k*900))/k};
}
}
inline int pick7(float u,float v,int group=0){return gxpanel7::hit(1600*u,900*v,0,group);}
