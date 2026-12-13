#pragma once
// Live location is derived from the walker, never from the last menu click.
#include "destinations.hpp"
// index8::locations maps menu IDs to actual zones (including stair lobbies).
struct Place8 {int id; bool inside=false;float reflection=-100.f;};
inline Place8 place8(V3 p,float look=10000.f){
 using B=walk7::Body;
 V3 f=B::local(p),g=B::local(p,true);
 const float x=p.x,z=p.z,y=p.y;
 auto box=[&](float a,float b,float c,float d){return a<=x&&x<=b&&c<=z&&z<=d;};
 auto onF=[&](float a,float b,float c,float d){return a<=f.x&&f.x<=b&&c<=f.z&&f.z<=d;};
 if(y>24.79f)return {54};
 if(y<3.85f&&onF(13.79f,28.15f,-34.8f,-29.2f))return {16,y<-.45f};
 if(y<3.8f&&onF(20.26f,26.97f,1.62f,18.12f)&&(y>=-3.35f||f.z<=14.57f))return {40,true};
 if(y<-.48f){
  if(box(9.55f,48,-4.18f,12.52f))return {3};
  if(box(-1.3f,9.55f,6.17f,11.55f))return {43};
  if(box(-10.46f,9.65f,1.02f,6.18f))return {41,true};
  if(onF(-2.59f,18.55f,-3.56f,29.6f))return {9,true,-3.999f};
  if(onF(18.51f,25.7f,-3.51f,29.6f))return {42,true,-3.999f};
  if(f.x<=-25.61f&&f.z>=-22.88f&&f.z<=9.56f)return {56};
  if(f.x<=-3.f&&f.z>=-26.9f&&f.z<=11.63f)return {17,true};
  return {39,true};
 }
 if(y<3.37f&&onF(24.f,32.5f,-35.66f,-28.31f))return {16};
 if(y<3.93f&&onF(-2.68f,25.78f,-26.75f,-7.05f))return {15,true,.236f};
 if(y<3.93f&&onF(25.6f,34.32f,12.32f,19.93f))return {60};
 if(y>=.09f&&y<3.85f&&box(4.8f,12.09f,26.0f,35.25f))return {67,false,.227f};
 const float dz=std::max(0.f,std::fabs(g.z)-8.253f);
 if(g.x*g.x+dz*dz<20.88f*20.88f){
  if(y>19.74f)return {7};
  if(g.x>10.68f&&g.z<9.42f&&g.z> -1.36f&&g.x<16.31f)return {44,true};
  if(y<4.66f)return {10,true,.236f};
  if(y<13.88f)return {8,true,5.491f};
  return {45,true};
 }
 if(y>=4.66f&&y<12.55f){
  float d=std::max(0.f,std::fabs(f.z)-25.5f);
  if(f.x*f.x+d*d<26.4f*26.4f){
   if(f.z< -27.72f)return {14};
   return {f.x< -6.2f&&std::abs(f.z)<22.43f?1:0};
  }
  if(onF(-35.96f,-24.82f,-33.04f,32.64f))return {1};
  if(box(-18.5f,10.8f,-35.12f,-8.02f))return {6};
 }
 if(y>13.04f&&box(-27.4f,-11.5f,-59.24f,-47.12f))return {45};
 if(y<4.f&&box(53.f,63.8f,-6.24f,14.27f))return {12,true,.257f};
 if(y<4.6f&&box(21.61f,43.01f,-69.02f,-53.12f))return {11,true,.588f};
 int floor=y<4.15f?1:std::clamp(2+int((y-4.15f)/4.f),2,6);
 if(floor==2&&box(22.2f,41.7f,-60.79f,-53.f))return {57,true};
 for(const auto&w:index8::facilities){
  if(w.floor!=floor)continue;
  // Approaching a door and simply passing it along the corridor are not
  // the same. Do not flash a restroom caption for a passing walker.
  const bool south=w.place>=78;
  const float across=south?w.z-z:w.x-x,approach=south?w.x-x:w.z-z;
  const float reach=w.opposed?3.09f:4.21f;
  if(std::abs(across)<1.04f&&approach>-.84f&&approach<=reach&&
     (look>9999.f||(south?std::sin(look):std::cos(look))>.52f))return {w.place,true};
 }
 if(floor<=5&&box(43.34f,52.75f,-69.3f,-60.736f))return {67+floor,true};
 if(floor<=5&&(floor==1?box(16.41f,27.59f,-24.62f,-16.237f):box(38.99f,52.925f,-24.62f,-16.237f)))return {72+floor,true};
 if(box(12.34f,21.232f,28.85f,39.75f))return {77+floor,true};
 if(floor==2||floor==3){
  for(int j=0;j<4;j++){
   const float cx[]={4.5f,15.8f,22.f,33.3f};
   if(std::abs(x-cx[j])<5.58f&&std::abs(z-(j<2?-65.f:-20.5f))<4.23f)
    return {floor==2&&j==2?13:18+(floor-2)*4+j,true,floor==2?5.493f:9.493f};
  }
 }
 if(box(-15,64,-70.2f,-53.f))return {25+std::min(5,floor),true};
 if(box(9.6f,64.15f,-25.23f,-8.07f))return {30+std::min(5,floor),true};
 if(box(12,28.04f,12.9f,67.9f)||box(27.92f,67.f,53.81f,70.84f))return {45+floor,true};
 if(box(10.26f,51.92f,-8.1f,15.1f))return {floor==1?36:37};
 if(box(51.92f,64.18f,-8.1f,14.7f))return {38,true};
 if(x>61.5f&&z>30&&z<51)return {4};
 if(box(26.7f,64.8f,15.1f,53.95f))return {53};
 if(z< -25.19f&&x>3)return {x<30?2:5};
 if(x<2.8f&&z<17.6f)return {52};
 return {55};
}

