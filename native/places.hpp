#pragma once
// Live location is derived from the walker, never from the last menu click.
#include "destinations.hpp"
// index8::locations maps menu IDs to actual zones (including stair lobbies).
struct Place8 {int id; bool inside=false;float reflection=-100.f;};
namespace survey13 {
// Same G-frame profile as the refitted dining wall. Only the lower hall
// retreats; projecting the arena's footprint to grade covers the street.
inline bool dining(const V3& g){
 constexpr float r=20.85f;
 if(g.z< -5.25f||std::abs(g.x)>r+.03f)return false;
 // cross13.glass: three straight bays on the 60° chord, not an arc.
 // At the door centre the circular wall would swallow 26 cm of paving.
 if(.5f*g.x+.8660254f*(g.z-8.25f+2.72f)>r*.98768834f)return false;
 const float depth=std::sqrt(std::max(0.f,r*r-g.x*g.x));
 return g.z<=8.25f+depth-2.72f*std::min(1.f,depth/(23.f-8.25f))+.03f;
}
template<size_t N> inline bool inPlan(const V3& p,const V3 (&wall)[N]){
 bool in=false;
 for(size_t a=0,b=N-1;a<N;b=a++){
  const auto& u=wall[b];const auto& v=wall[a];
  if((u.z>p.z)!=(v.z>p.z)&&p.x<u.x+(p.z-u.z)*(v.x-u.x)/(v.z-u.z))in=!in;
 }
 return in;
}
inline bool northWing(const V3& p){
 // Closed back-of-house outline (fit13.NORTH), not a public destination.
 static const V3 wall[]={
  walk7::Body::world(-20.85f,-5.25f,0,true),{-59.75f,0,-62.8f},{-55.5f,0,-69.4f},
  {-49.8f,0,-74.31f},{-48.4f,0,-75.25f},{-33.45f,0,-75.25f},{-32.f,0,-75.02f},
  {-30.58f,0,-74.44f},{-29.5f,0,-73.5f},{-23.6f,0,-69.6f},walk7::Body::world(20.85f,-5.25f,0,true)};
 return inPlan(p,wall);
}
inline bool westBlock(const V3& p){
 // The inner and outer streets are separated by this closed volume.
 // No use or interior layout is inferred from the exterior footage.
 static const V3 wall[]={{-78.4f,0,-70.f},{-70.35f,0,-70.f},{-70.35f,0,-57.4f},
  {-67.86f,0,-46.60f},{-66.2f,0,-41.74f},{-77.15f,0,-41.74f}};
 return inPlan(p,wall);
}
inline bool diningApron(const V3& g){
 // Outside cross13.paving's door chord, the three treads join the tiled
 // footway. A door crossing must not briefly display the distant forecourt.
 if(g.z<15.27f||g.z>32.21f||g.x< -28.f||g.x>17.61f)return false;
 static const V3 walk[]={{-28,0,16.055f},{-20.81f,0,15.275f},{-18.75f,0,17.68f},
  {-15.28f,0,21.73f},{-11.61f,0,24.3f},{-7.46f,0,25.7f},{-1.23f,0,26.513f},
  {5.311f,0,25.889f},{8.61f,0,24.498f},{12.77f,0,21.908f},{15.291f,0,20.482f},
  {17.61f,0,25.391f},{9.122f,0,29.155f},{1.06f,0,30.91f},{-20.248f,0,32.208f},
  {-26.697f,0,31.935f},{-27.977f,0,23.279f}};
 const float x=g.x-10.296651f,z=g.z-23.364323f,d=.5f*x+.8660254f*z;
 return (d>=0&&d<=1.739f&&std::abs(.8660254f*x-.5f*z)<=3.208f)||inPlan(g,walk);
}
inline bool niche(const V3& p){
 // 0472: west-side path, recess and second porch. All are outdoors,
 // including the raised strip below the original upper-floor overhang.
 // End the caption where the main walk reaches the north road.
 if(p.z< -75.22f||p.z> -50.f||p.x< -23.f||p.x> -12.25f)return false;
 if(p.x>=-15.02f&&p.x< -12.93f&&p.z>=-65.43f&&p.z<=-57.16f)return true;
 if(p.x>=-16.81f&&p.x< -14.88f&&p.z>=-69.71f&&p.z<=-66.80f)return true;
 static const V3 fan[]={{-13.35f,0,-57.523f},{-13.027f,0,-55.822f},{-12.281f,0,-52.07f},
  {-13.177f,0,-50.68f},{-14.316f,0,-51.19f},{-15.38f,0,-56.196f},{-15.92f,0,-57.632f}};
 static const V3 apron[]={{-19.062f,0,-64.03f},{-20.015f,0,-66.404f},{-22.259f,0,-69.53f},
  {-21.286f,0,-72.032f},{-16.96f,0,-71.524f},{-15.016f,0,-69.94f},{-15.016f,0,-66.407f},{-16.646f,0,-65.417f}};
 if(inPlan(p,fan)||inPlan(p,apron))return true;
 static const V3 main[]={{-13.50f,0,-50.80f},{-14.36f,0,-54.30f},{-15.47f,0,-57.30f},
  {-16.39f,0,-59.60f},{-17.58f,0,-63.50f},{-18.22f,0,-66.60f},{-18.72f,0,-70.75f},
  {-20.50f,0,-75.10f},{-23.f,0,-79.82f}};
 for(size_t i=1;i<std::size(main);++i){
  const V3 a=main[i-1],b=main[i],u=b-a,d={p.x-a.x,0,p.z-a.z};
  const V3 n=d-u*std::clamp(dot(d,u)/dot(u,u),0.f,1.f);
  if(dot(n,n)<=.806f*.806f)return true;
 }
 return false;
}
inline bool blueStair(const V3& p){
 // Project onto the actual radial flights, not the axis of the nearby road.
 static const auto c=walk7::Body::world(0,-8.25f,0,true);
 static const float ux=std::cos(-2.636f),uz=std::sin(-2.636f);
 const float dx=p.x-c.x,dz=p.z-c.z,r=dx*ux+dz*uz;
 if(r<22.76f||r>34.41f||std::abs(dx*uz-dz*ux)>1.91f)return false;
 // Two 16-tread flights with a level 1.70 m landing. A walker on
 // the street under the top flight must keep the street caption.
 const float s=34.41f-r;
 const float run=std::clamp(s,0.f,4.86f)+std::clamp(s-6.56f,0.f,4.86f);
 return std::abs(p.y-(.17f+(5.456f-.17f)*run/9.72f))<.35f;
}
inline int street(const V3& p,float fieldZ){
 using B=walk7::Body;
 // fit13.SPINE is in W, except for the facade-aligned run expressed in F.
 // Match the nearest street, including the footway, around both corners.
 if(p.x>25.f||(p.x> -8.f&&p.z<73.f))return -1;
 static const V3 ring[]={
  {-23,0,-79.82f},{-37,0,-79.82f},{-52,0,-79.82f},{-65.6f,0,-81.90f},
  {-70.52f,0,-82.27f},{-74.74f,0,-81.58f},{-77.92f,0,-79.75f},
  {-80.44f,0,-74.3f},{-81.78f,0,-59.5f},{-83.49f,0,-42.15f},
  {-86.58f,0,-25.57f},{-86.51f,0,-20.21f},B::world(-39.41f,-58,0),B::world(-39.84f,-39,0),
  B::world(-40.06f,-25.44f,0),B::world(-41.2f,-21.69f,0),B::world(-41.47f,-5.84f,0),
  B::world(-41.57f,8.97f,0),B::world(-40.39f,13.27f,0),B::world(-40.49f,32.82f,0),
  {-53.39f,0,75.78f},{-50.71f,0,77.87f},{-40.2f,0,78.08f},{-27,0,78.08f},{-4,0,78.08f},{24.7f,0,78.08f}};
 static const V3 inner[]={
  {-74.74f,0,-81.58f},{-74.70f,0,-77.23f},{-73.21f,0,-74.30f},{-68.55f,0,-71.13f},
  {-65.1f,0,-67},{-64.5f,0,-55},{-62.2f,0,-46},{-60.1f,0,-40},B::world(-5.45f,-65.25f,0),
  B::world(-5.15f,-58.9f,0),B::world(-24.38f,23.67f,0,true),B::world(-22.1f,27.92f,0,true)};
 static const V3 cross[]={
  B::world(-22.1f,27.92f,0,true),B::world(-16.6f,29.23f,0,true),B::world(-8.1f,29.42f,0,true),
  B::world(5.6f,29.42f,0,true),B::world(10.24f,28.99f,0,true),B::world(14.1f,27.97f,0,true),
  B::world(17.17f,26.25f,0,true)};
 int id=-1;float closest=4.6f*4.6f;
 auto segment=[&](const V3& a,const V3& b,int tag){
  const float u=b.x-a.x,v=b.z-a.z,x=p.x-a.x,z=p.z-a.z;
  const float t=std::clamp((x*u+z*v)/(u*u+v*v),0.f,1.f);
  const float dx=x-t*u,dz=z-t*v,d=dx*dx+dz*dz;
  if(d<closest){closest=d;id=tag;}
 };
 for(size_t i=1;i<std::size(ring);i++)segment(ring[i-1],ring[i],i<=6?93:i<=20?95:96);
 // The ground-level wall, not the projection of the track, ends the street.
 if(fieldZ< -44.4f)for(size_t i=1;i<std::size(cross);i++)segment(cross[i-1],cross[i],91);
 for(size_t i=1;i<std::size(inner);i++)segment(inner[i-1],inner[i],94);
 return id;
}
}
inline Place8 place8(V3 p,float look=10000.f){
 using B=walk7::Body;
 V3 f=B::local(p),g=B::local(p,true);
 const float x=p.x,z=p.z,y=p.y;
 auto box=[&](float a,float b,float c,float d){return a<=x&&x<=b&&c<=z&&z<=d;};
 auto onF=[&](float a,float b,float c,float d){return a<=f.x&&f.x<=b&&c<=f.z&&f.z<=d;};
 if(y>24.79f)return {54};
 // Separate both footbridges from the roads below. A plan-view box alone
 // mislabels the east stair or the undercroft as part of the track.
 if(y>=5.18f&&y<7.15f){
  const float dx=f.x-8.555f,dzD=f.z+50.107f;
  if(dx*dx+dzD*dzD<5.52f*5.52f&&f.x*f.x+(f.z+25.5f)*(f.z+25.5f)<26.44f*26.44f)return {14};
  if(box(-15.7f,10.279f,-14.12f,-9.88f))return {85};
  // The mesh wall turns outwards at B. The new strip OUTSIDE the old
  // track outline is still on the field side. The corner belongs to the bridge.
  if(onF(26.04f,28.835f,5.57f,25.5f)&&z>21.12f)return {0};
  if(onF(28.83f,32.02f,6.26f,9.68f)&&z>20.74f&&z<23.95f)return {84};
  if(box(-4.4f,12.297f,16.57f,21.2f)&&f.x>26.03f)return {84};
 }
 if(y>-.47f&&y<5.41f&&box(-11.42f,9.72f,-33.59f,-25.21f))return {2};
 if(y>-.47f&&y<3.95f&&box(22.42f,40.84f,-52.92f,-44.14f))return {89};
 // Last three treads and both return landings of the L-shaped bleachers.
 if(y>=-.48f&&y<.51f&&(box(12.37f,43.36f,10.45f,11.62f)||
    box(41.6f,43.46f,-3.2f,11.45f)))return {90};
 if(y<3.85f&&onF(13.79f,28.15f,-34.8f,-29.2f))return {16,y<-.45f};
 if(y<3.8f&&onF(20.26f,25.89f,1.62f,18.12f)&&(y>=-3.35f||f.z<=14.57f))return {40,y<-.48f};
 if(y>=-.48f&&y<4.18f&&onF(-43.46f,-30.71f,-7.11f,-4.53f))return {92};
 if(y>=-.48f&&y<.64f&&(onF(16.6f,25.79f,-6.91f,-4.17f)||
     onF(-30.71f,-29.1f,-7.11f,-4.53f)))return {43};
 if(y<-.48f){
  if(onF(8.65f,25.76f,-6.91f,-4.17f)||onF(-30.71f,-20.75f,-7.11f,-4.53f))return {43,true};
  if(x<48.f&&z>=-6.65f&&z<=14.8f&&f.x>=35.67f)return {3};
  if(onF(8.61f,35.68f,-21.83f,-3.56f))return {41,true};
  if(onF(-25.58f,8.61f,-25.25f,-4.42f))return {17,true};
  if(onF(-2.59f,18.55f,-3.56f,29.6f))return {9,true,-3.999f};
  if(onF(18.51f,25.7f,-3.51f,29.6f))return {42,true,-3.999f};
  if(f.x<=-25.61f&&f.z>=-22.88f&&f.z<=9.56f)return {56};
  return {39,true};
 }
 if(y<3.37f&&onF(24.f,32.5f,-35.66f,-28.31f))return {16};
 if(y<3.93f&&onF(8.72f,25.55f,-25.56f,-7.05f))return {15,true,.236f};
 if(y<3.93f&&onF(25.55f,29.11f,-22.18f,-15.79f))return {87};
 if(y<3.93f&&onF(25.89f,29.20f,-7.005f,12.32f))return {86};
 if(y<3.93f&&box(-3.93f,11.66f,16.93f,20.93f)&&f.x>29.20f)return {88};
 if(y<3.93f&&onF(25.6f,34.32f,12.32f,19.93f))return {60};
 if(y>=.09f&&y<3.85f&&onF(25.835f,31.726f,-15.792f,-7.005f))return {67,false,.227f};
 const float dz=std::max(0.f,std::fabs(g.z)-8.253f);
 const float gymR2=g.x*g.x+dz*dz;
 if(y<6.18f&&survey13::blueStair(p))return {98};
 if(y<4.66f){
  if(g.x>10.68f&&g.z<9.42f&&g.z> -1.36f&&g.x<16.31f)return {44,true};
  if(survey13::dining(g))return {10,true,.236f};
  if(g.z< -5.25f&&survey13::northWing(p))return {97,true};
  if(survey13::westBlock(p))return {99,true};
  if(survey13::niche(p))return {100};
  const int street=survey13::street(p,f.z);if(street>=0)return {street};
  if(survey13::diningApron(g))return {91};
 }
 // The glazing and the four outdoor lanes continue around the entire
 // capsule. The indoor stair takes precedence at the east-side opening.
 if(y>=4.66f&&y<19.74f&&g.x>10.68f&&g.z<9.42f&&g.z> -1.36f&&g.x<16.31f)return {44,true};
 if(y>=5.16f&&y<7.18f&&gymR2>=15.06f*15.06f&&gymR2<22.76f*22.76f)
  return {6};
 if(y>=4.66f&&gymR2<20.88f*20.88f){
  if(y>19.74f)return {7};
  if(y<13.88f)return {8,true,5.491f};
  return {45,true};
 }
 if(y>=4.66f&&y<12.55f){
  float d=std::max(0.f,std::fabs(f.z)-25.5f);
  if(f.x*f.x+d*d<26.4f*26.4f){
   return {f.x< -6.2f&&std::abs(f.z)<22.43f?1:0};
  }
  if(onF(-35.96f,-24.82f,-33.04f,32.64f))return {1};
  // Do not extend the deck's old rectangular fallback beyond the glass
  // threshold into exit 6. Its west jamb shares the wall of SC8-C-2F.
  if(box(-23.5f,10.8f,-53.0f,-8.02f)&&!box(10.279f,10.8f,-25.23f,-8.07f))return {6};
 }
 if(y>13.04f&&box(-27.4f,-11.5f,-59.24f,-47.12f))return {45};
 if(y<4.f&&box(53.f,63.8f,-6.24f,14.27f))return {12,true,.257f};
 if(y<4.6f&&box(21.61f,43.01f,-69.02f,-52.92f))return {11,true,.588f};
 int floor=y<4.15f?1:std::clamp(2+int((y-4.15f)/4.f),2,6);
 if(floor==2&&(box(22.2f,41.7f,-60.79f,-53.f)||box(22.42f,27.32f,-68.32f,-60.75f)))return {57,true};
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
 // The ground-level C-wing slab and glazing (SC8/SX8-C-1F) reach the
 // courtyard at z=29.50. Crossing x=28 through the opening is indoors.
 if(floor==1&&box(28.f,64.6f,14.8f,29.5f))return {31,true};
 if(box(12,28.04f,floor==1?13.13f:12.9f,67.9f)||box(27.92f,67.f,53.81f,70.84f))return {45+floor,true};
 if(box(10.26f,51.92f,-8.1f,15.1f))return {floor==1?36:37};
 if(box(51.92f,64.18f,-8.1f,14.7f))return {38,true};
 if(x>61.5f&&z>30&&z<51)return {4};
 if(box(26.7f,64.8f,15.1f,53.95f))return {53};
 if(z< -25.19f&&x>3)return {x<30?2:5};
 if(x<2.8f&&z<17.6f)return {52};
 return {55};
}

