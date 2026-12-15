
// GXSC 11.1 | scene-linear, physically textured campus.
#include "appearance.hlsli"
#include "window_rain.hlsli"
#define PANEL_REGISTER b3
#include "room_light.hlsli"
#define VENUE_REGISTER t29
#include "venues.hlsli"
cbuffer View:register(b0) {
 float4 eyeRoom, rightX, upY, forwardTime;
 float4 sunTex, sunR, sunU;
 float4 extent, person, football, modes, probeCenter, mirrorPlane;
 float4 solar, ambient, haze, climate, activeRect, rayGrid, sunBasis, sunVertical, sunAxis, skyData, film;
 float4 oldEye,oldRight,oldUp,oldForward,environmentGain;
}
cbuffer Surface:register(b1) {
 float4 baseRough, params, details, scan, bay;
}
struct Fiber {float4 pbr;float4 mode;};
cbuffer Wardrobe:register(b2){Fiber palette[25];}
Texture2D albedo:register(t0);
Texture2D normals:register(t1);
Texture2D illumination:register(t2);
Texture2D<float> shadowMap:register(t3);
Texture2D<float> skylineMap:register(t30);
// One R8 layer per used board: original, clean, white, gold, pink, blue.
// UV2.x packs a draw tag and horizontal coordinate; UV2.y is up.
Texture2D<float> slateMarks:register(t31);
Texture2D mirrorTex:register(t4);
TextureCube surroundings:register(t5);
Texture2D screenTex:register(t6);
Texture2D overlayTex:register(t7);
TextureCube gardenEnv:register(t8);
TextureCube schoolEnv:register(t9);
TextureCube streetEnv:register(t10);
TextureCube entranceEnv:register(t11);
Texture2D<float> runnerDepth:register(t12);
Texture2DMS<float> linearDepthSource:register(t13);
Texture2D<float2> contactTexture:register(t14);
Texture2D<float4> raySurface:register(t15);
Texture2D<float> roofDepth:register(t16);
Texture2D jerseyColor:register(t18);
Texture2D jerseyNormal:register(t19);
Texture2D jerseyRough:register(t20);
Texture2D twillColor:register(t21);
Texture2D twillNormal:register(t22);
Texture2D twillRough:register(t23);
Texture2D<float4> skyPhoto:register(t24);
Texture2DMS<float> opaqueDepthMS:register(t25);
Texture2D<float> opaqueDepth:register(t26);
Texture2D<float4> priorHDR:register(t27);
Texture2D<float4> brightField:register(t28);
SamplerState panorama:register(s3);
SamplerState textile:register(s0);
SamplerState linearClamp:register(s1);
SamplerComparisonState sunSampler:register(s2);
float testChalk(float2 a){
 float mark=abs(a.x+24.)<.01?a.y+1.:0.;
 [branch]if(a.x< -31.5&&a.x> -37.5){
  bool overlay=a.x< -35.5,mural=a.x< -33.5&&!overlay;
  float2 uv=saturate(float2(-a.x-(overlay?36.:(mural?34.:32.)),a.y));
  uint2 dims=mural?uint2(1440,426):uint2(768,424);
  // Do not interpolate palette indices across the edges of handwriting.
  uint2 xy=min(uint2(uv*dims),dims-1);
  mark=round(slateMarks.Load(int3(xy,0))*255.);
  clip(overlay?mark-1.5:(mural?mark-.5:.5-mark));
 }
 return mark;
}
float3 chalkColour(float code,float3 p){
 float3 tint=code<2.5?float3(.98,.974,.89):code<3.5?float3(1.,.76,.07):
             code<4.5?float3(1.,.245,.39):float3(.145,.675,1.);
 float3 cell=floor(p*635.);
 float grit=frac(dot(cell,float3(.1437,.8193,.5641)));
 return tint*(.86+.14*grit);
}
float3 feltColour(float2 local,float height){
 // Off-white nap, a dark rubber gasket, and the ridged blue grip.
 float grit=noise(local*710.);
 float3 nap=float3(.36,.415,.376)*(.66+.58*grit);
 float ridge=1.-smoothstep(.0007,.0017,abs(abs(local.x)-.047));
 float3 grip=float3(.038,.108,.257)*(.91+.16*grit);
 grip*=1.-.44*ridge;
 return height<.009?nap:height<.012?float3(.011,.02,.031):grip;
}
struct Vert {float3 p:POSITION;float3 n:NORMAL;float2 uv:TEXCOORD0;float2 uv2:TEXCOORD1;};
struct Pxl {float4 coord:SV_POSITION;float3 p:TEXCOORD0;float3 n:TEXCOORD1;float2 uv:TEXCOORD2;float2 uvl:TEXCOORD3;float slice:SV_ClipDistance0;float3 tint:TEXCOORD4;nointerpolation uint slot:TEXCOORD5;};
struct Screen {float4 coord:SV_POSITION;float2 uv:TEXCOORD0;};
Screen flatVS(uint i:SV_VertexID) {
 Screen o; o.uv=float2((i<<1)&2,i&2);o.coord=float4(o.uv*float2(2,-2)+float2(-1,1),0,1);return o;
}
float3 sunSpace(float3 p){
 p-=float3(-2,6,-4);
 return float3(dot(sunBasis.xyz,p)*sunBasis.w,dot(sunVertical.xyz,p)*sunBasis.w,.5-dot(sunAxis.xyz,p)*sunAxis.w);
}
float4 coverVS(Vert v):SV_POSITION {
 return float4((v.p.x+2.)/128.,-(v.p.z+4.)/128.,(160.-v.p.y)/188.,1);
}
float roofHeight(float3 p){
 float2 st=(p.xz+float2(2,4))*(1./256.)+.5;
 if(any(st<=0)||any(st>=1))return -20;
 int2 a=clamp(int2(st*2048.),int2(0,0),int2(2047,2047));
 return 160.-188.*roofDepth.Load(int3(a,0));
}
Pxl worldVS(Vert v) {
 Pxl o; float3 q=v.p-eyeRoom.xyz;float z=dot(q,forwardTime.xyz);
 o.coord=float4(dot(q,rightX.xyz)*rightX.w,dot(q,upY.xyz)*upY.w,.034,z);
 o.coord.xy+=film.xy*float2(2,-2)*z;
 // Sub-millimetre paint bias, not a percentage of the camera distance.
 if(((uint)details.w&256)!=0)o.coord.z*=1+min(.00018,.00065/max(z,.034));
 o.n=v.n;o.p=v.p;o.uv=v.uv;o.uvl=v.uv2;
 o.tint=1;o.slot=255u;
 if(((uint)details.w&524288u)!=0 && v.uv2.y>=0){
  uint c=uint(round(v.uv2.x));float3 rgb=float3((c>>16)&255,(c>>8)&255,c&255)/255.;
  o.tint=lerp(rgb/12.92,pow((rgb+.055)/1.055,2.4),step(.04045,rgb));
  o.slot=min(24u,uint(round(v.uv2.y)));
 }
 o.slice=modes.x>.5?dot(v.p,mirrorPlane.xyz)-mirrorPlane.w-.005:1;return o;
}
struct ShadowPoint {float4 coord:SV_POSITION;float2 uv:TEXCOORD0;};
float3 runnerSpace(float3 p){
 p-=person.xyz+float3(0,.91,0);
 return float3(dot(sunR.xyz,p)/2.52,dot(sunU.xyz,p)/2.52,.5-dot(sunTex.xyz,p)/8.6);
}
ShadowPoint movingVS(Vert v){ShadowPoint s;s.coord=float4(runnerSpace(v.p),1);s.uv=0;return s;}
float runnerVisibility(float3 p){
 float3 q=runnerSpace(p+sunTex.xyz*.008);
 if(any(abs(q.xy)>.994)||q.z<.02||q.z>.99)return 1;
 float2 uv=.5+q.xy*float2(.5,-.5);
 float2 a=float2(.00144,.00144);
 float v=runnerDepth.SampleCmpLevelZero(sunSampler,uv-a,q.z)+runnerDepth.SampleCmpLevelZero(sunSampler,uv+a,q.z);
 a.y=-a.y;
 v+=runnerDepth.SampleCmpLevelZero(sunSampler,uv-a,q.z)+runnerDepth.SampleCmpLevelZero(sunSampler,uv+a,q.z);
 return v*.25;
}
ShadowPoint shadowVS(Vert v){ShadowPoint s;s.coord=float4(sunSpace(v.p),1);s.uv=v.uv;return s;}
void shadowPS(ShadowPoint s){clip(albedo.Sample(textile,s.uv).a-.44);}
// A second footprint anchors the surrounding towers and their street trees.
// Bias is in world metres, not a normalized fraction of the near depth range.
float cascade11(float3 p,float3 n,float nl,float2 sunXY,float local){
 float box=max(abs(sunXY.x),abs(sunXY.y));
 float answer=local;
 [branch]if(box>=.895){
  float3 h=p-float3(-2,6,-4)+n*(.083+.136*(1-nl))+sunAxis.xyz*.066;
  float2 xy=float2(dot(sunBasis.xyz,h),dot(sunVertical.xyz,h))/320.;
  float2 uv=.5+xy*float2(.5,-.5);
  float biased=.5-dot(sunAxis.xyz,h)/820.;
  float2 a=float2(.547,.252)*sunVertical.w;
  float s=skylineMap.SampleCmpLevelZero(sunSampler,uv+a,biased)+skylineMap.SampleCmpLevelZero(sunSampler,uv-a,biased);
  a=float2(-a.y,a.x);
  s+=skylineMap.SampleCmpLevelZero(sunSampler,uv+a,biased)+skylineMap.SampleCmpLevelZero(sunSampler,uv-a,biased);
  float wide=lerp(s*.25,1,smoothstep(.94,1.,max(abs(xy.x),abs(xy.y))));
  answer=lerp(local,wide,smoothstep(.895,.983,box));
 }
 return answer;
}
float sunLight(float3 p,float3 n,float nl) {
 if(solar.w<.01)return 1;
 float3 q=sunSpace(p+n*(.025+.054*(1-nl))+.021*sunAxis.xyz);
 float2 uv=.5+q.xy*float2(.5,-.5);
 // PCSS fallback: estimate separation from the nearest blocker in metres.
 float b0=shadowMap.SampleLevel(linearClamp,uv+sunTex.w*float2(1.52,.64),0);
 float b1=shadowMap.SampleLevel(linearClamp,uv-sunTex.w*float2(1.52,.64),0);
 float b2=shadowMap.SampleLevel(linearClamp,uv+sunTex.w*float2(-.64,1.52),0);
 float blocker=min(b0,min(b1,b2));
 float separation=max(0,q.z-blocker)*490.;
 float radius=min(3.95,.62+separation*.136);
 float2 a=sunTex.w*radius*float2(.92,.38);
 float v=shadowMap.SampleCmpLevelZero(sunSampler,uv-a,q.z)+shadowMap.SampleCmpLevelZero(sunSampler,uv+a,q.z);
 a=float2(-a.y,a.x);
 v+=shadowMap.SampleCmpLevelZero(sunSampler,uv-a,q.z)+shadowMap.SampleCmpLevelZero(sunSampler,uv+a,q.z);
 return cascade11(p,n,nl,q.xy,v*.25);
}
// Resolve four independent depth tests before interpolating. Interpolating Z
// first fabricated a third surface at mullions, rails and desk silhouettes.
struct RaySample11 {float3 visibility;float4 reflection;float4 bounce;};
RaySample11 hybridLight(float2 uv,float z,float2 invZSlope,float3 normal,bool spec,bool diffuse){
 RaySample11 result=(RaySample11)0;
 result.visibility=float3(1,1,0);
 if(rayGrid.z<.5||z>160.||modes.x>.5)return result;
 float2 pixel=uv*rayGrid.xy-.5;
 int2 lo=int2(floor(pixel));float2 f=frac(pixel);
 // Reciprocal forward depth is affine in screen coordinates. Predict the
 // depth at each DXR sample, not the centre of a different raster pixel.
 // Without this, grazing floors and ceilings fade to bands of raster light.
 float2 slope=invZSlope*extent.xy/rayGrid.xy;
 float relWidth=.0046+.0065/z;
 float2 a=0;float sum=0;
 [unroll]for(int y=0;y<2;y++)[unroll]for(int x=0;x<2;x++){
  int2 pos=clamp(lo+int2(x,y),int2(0,0),int2(rayGrid.xy)-1);
  float4 h=raySurface.Load(int3(pos,0));
  float w=(x==0?1-f.x:f.x)*(y==0?1-f.y:f.y);
  float invZ=rcp(z)+dot(slope,float2(x,y)-f);
  float agree=saturate((dot(normal,rayEdgeNormal(h.w))-.52)*3.05);
  w*=saturate(1-abs(h.z*invZ-1.)/relWidth)*agree*(h.w>1024.5?1.:.84)*step(.5,h.w);
  a+=w*h.xy;sum+=w;
  if(spec)result.reflection+=w*raySurface.Load(int3(pos+int2(1088,0),0));
  if(diffuse)result.bounce+=w*raySurface.Load(int3(pos+int2(2176,0),0));
 }
 float inv=rcp(max(sum,.0001));
 result.visibility=float3(a*inv,smoothstep(.008,.77,sum));
 result.reflection*=inv;result.bounce*=inv;
 return result;
}
float3 rayGloss(RaySample11 sampleRT,float3 fallback,float weight){
 float4 r=sampleRT.reflection;
 return lerp(fallback,r.rgb/max(r.w,.0001),saturate(weight*sampleRT.visibility.z*r.w));
}
float opaqueZ(float2 st){
 int2 px=clamp(int2(st*extent.xy),int2(0,0),int2(extent.xy)-1);
 float v=modes.z>.5?opaqueDepthMS.Load(px,0):opaqueDepth.Load(int3(px,0));
 return .034/max(.00004,v);
}
float3 transmitted(float2 st,float2 delta,float z,float lod){
 // Do not refract the player, window jamb or another opaque foreground
 // object across a pane. The depth copy is made before any pane is drawn.
 float2 safe=clamp(st+delta,extent.zw,1-extent.zw);
 float valid=smoothstep(-.012,.053,opaqueZ(safe)-z);
 safe=lerp(st,safe,valid);
 return screenTex.SampleLevel(linearClamp,clamp(safe*activeRect.xy,activeRect.zw,activeRect.xy-activeRect.zw),lod).rgb;
}
float3 sky(float3 d,bool cloud){
 float h=saturate(d.y+.022),l=saturate(dot(d,sunTex.xyz)),day=climate.z,warm=climate.w,storm=ambient.w;
 float3 zenith=lerp(float3(.004,.009,.033),float3(.045,.179,.48),day);
 zenith=lerp(zenith,float3(.103,.158,.31),warm*.65);
 zenith=lerp(zenith,lerp(float3(.018,.035,.068),float3(.245,.326,.433),day),storm);
 float3 horizon=haze.rgb*(1.18-.18*storm);
 float3 c=lerp(horizon,zenith,pow(h,.52));
 float3 halo=lerp(float3(.355,.29,.221),float3(1.37,.42,.128),warm);
 c+=halo*pow(l,6)*day*(1-storm*.93);
 if(cloud&&d.y>.004){
  float2 p=(d.xz/float2(1,1.54))/(d.y+.105)*1.63;
  p+=float2(.0055,.0023)*forwardTime.w;
  float a=noise(p)*.48+noise(p*2.15+2.3)*.25+noise(p*4.95)*.155+noise(p*10.65)*.075+noise(p*21.7)*.04;
  float cloudMask=smoothstep(.5-storm*.27,.742-storm*.25,a)*smoothstep(.005,.125,d.y);
  float3 body=lerp(float3(.057,.08,.134),float3(1.67,1.735,1.845),day);
  body=lerp(body,lerp(float3(.052,.079,.139),float3(.62,.714,.86),day),storm);
  body=lerp(body,float3(1.86,.83,.483),warm*(.31+.69*l)*(1-storm));
  c=lerp(c,body*(1.13-.37*a),cloudMask*(.74+.20*storm));
  if(day<.96){
   float2 starUV=d.xz/(.35+d.y)*263.;
   float star=step(.997,hash2(floor(starUV)))*(1-smoothstep(.02,.24,length(frac(starUV)-.5)));
   float ml=saturate(dot(d,normalize(-sunTex.xyz+float3(.19,.14,-.12))));
   c+=(float3(.6,.75,1)*star+.21*pow(ml,55)+float3(1.17,1.32,1.44)*smoothstep(.99977,.99988,ml))*(1-day)*(1-storm)*(1-cloudMask);
  }
 }
 float3 hdr=skyPhoto.SampleLevel(panorama,skyUV(d,sunTex.xyz,skyData),cloud?0:2.4).rgb;
 c=daylightSky(d,sunTex.xyz,skyData,haze.rgb,climate,storm,hdr,c);
 c+=lerp(float3(1.,.92,.77),float3(1.5,.67,.23),warm)*(.055*pow(l,14)+.37*pow(l,210)+17.5*smoothstep(.999975,.999994,l))*smoothstep(-.04,.075,sunTex.y)*(1-.996*storm);
 return c;
}
float4 skyPS(Screen s):SV_TARGET{
 if(rayGrid.w>.5)return float4(0,0,0,1);
 float2 xy=(s.uv-film.xy)*float2(2,-2)+float2(-1,1);
 float3 d=normalize(forwardTime.xyz+rightX.xyz*xy.x/rightX.w+upY.xyz*xy.y/upY.w);
 return float4(sky(d,true),1);
}
float pow5(float a){return a*a*a*a*a;}
float3 sunGloss(float3 N,float3 L,float3 V,float3 f0,float r){
 float3 H=normalize(V+L);float dh=saturate(dot(N,H)),nl=saturate(dot(N,L)),nv=saturate(dot(N,V));
 float a=max(.025,r*r),a2=a*a,k=.125*(r+1)*(r+1);
 float d=dh*dh*(a2-1)+1;
 float3 F=f0+(1-f0)*pow5(1-saturate(dot(H,V)));
 return F*(a2*nl)/max(.00001,4*d*d*(nl*(1-k)+k)*(nv*(1-k)+k));
}
float3 cotangent(float3 n,float3 dpX,float3 dpY,float2 dx,float2 dy,float2 delta){
 float3 dyN=cross(dpY,n),nX=cross(n,dpX);
 float3 t=dyN*dx.x+nX*dy.x,b=dyN*dx.y+nX*dy.y;
 float inv=rsqrt(max(1e-22,max(dot(t,t),dot(b,b))));
 return normalize(n+(t*delta.x-b*delta.y)*inv);
}
float3 mapNormal(float3 n,float3 dpX,float3 dpY,float2 dx,float2 dy,float2 delta){
 float3 yN=cross(dpY,n),nX=cross(n,dpX);
 float3 t=yN*dx.x+nX*dy.x,b=yN*dx.y+nX*dy.y;
 float inv=rsqrt(max(1.e-22,max(dot(t,t),dot(b,b))));
 float sense=dot(cross(dpX,dpY),n)<0?-1:1;
 return normalize(n+(t*delta.x+b*delta.y)*(inv*sense));
}
float3 reflectedSky(float3 r){
 return sky(r,false);
}
float3 probeReflection(float3 r,float3 p,float rough){
 float3 sampleRGB=float3(.22,.25,.26);
 float lod=rough*5.85;
 if(modes.y<.5)sampleRGB=lerp(sampleRGB,reflectedSky(r),smoothstep(-.16,.07,r.y));
 else if(p.x>68 && abs(p.z-41)<31)sampleRGB=environmentGain.z*streetEnv.SampleLevel(linearClamp,r+.027*(p-float3(82,4.2,41)),lod).rgb;
 else if(p.x>25 && p.z>19)sampleRGB=environmentGain.w*entranceEnv.SampleLevel(linearClamp,r+.025*(p-float3(49,5.3,41)),lod).rgb;
 else if(p.x>2 && p.z< -12)sampleRGB=environmentGain.x*gardenEnv.SampleLevel(linearClamp,r+.028*(p-float3(32,4.2,-36)),lod).rgb;
 else if(p.x>4)sampleRGB=environmentGain.y*schoolEnv.SampleLevel(linearClamp,r+.035*(p-float3(15,6,3)),lod).rgb;
 else{
  float3 q=r+(p-probeCenter.xyz)*lerp(.010,.024,saturate(r.y+.3));
  sampleRGB=probeCenter.w*surroundings.SampleLevel(linearClamp,q,rough*5.2).rgb;
 }
 return sampleRGB;
}
float3 indirectReflection(float3 r,float3 p,float rough){
 float3 sampleRGB=probeReflection(r,p,rough);
 float3 colour=sampleRGB;
 return lerp(colour,reflectedSky(r),.26*smoothstep(.16,.85,r.y));
}
// Moving meshes have no baked visibility chart. Read actual overhead lamps
// from the same world-space cells as the venues, including in wall mirrors.
// Near-field form factors at the chin, sleeves and collar keep uncharted
// cloth from looking like a flat self-illuminated cut-out under a white roof.
float3 actorRoom11(float3 p,float3 n,float3 v,float rough,out float3 glint){
 float3 pos=p-person.xyz;
 float3 toHead=float3(0,1.548,0)-pos,toChest=float3(0,1.194,0)-pos;
 float h2=dot(toHead,toHead)+.0005,c2=dot(toChest,toChest)+.001;
 float head=min(.67,.011/h2)*saturate(.34+.74*dot(n,toHead*rsqrt(h2)));
 float chest=min(.7,.036/c2)*saturate(.32+.79*dot(n,toChest*rsqrt(c2)));
 float access=(1.-head)*(1.-chest)*(.64+.36*smoothstep(-.01,.156,pos.y));
 float hemi=saturate(n.y*.5+.5);
 float3 indirect=lerp(float3(.136,.119,.102),float3(.269,.302,.334),hemi);
 float3 light=0;glint=0;
 uint first=luminaireCell(p);float energy=0;
 [loop]for(uint j=0;j<8;j++){
  float4 q=venues[first+j];float zone=floor(q.w*(1./16.));
  if(zone<2||q.y<p.y+.08)continue;
  float3 d=q.xyz-p;float d2=dot(d,d);
  float dh=q.y-person.y;
  if(dh>((zone==4||zone==10)?12.5:zone==5?8.:5.15)||d2>65.)continue;
  float3 l=d*rsqrt(max(.01,d2));float nl=dot(n,l);
  float e=(q.w-16*zone)*saturate(l.y)/(d2+.48);
  e*=1-smoothstep(28.,65.,d2);
  float3 source=fixtureColour(zone)*e;
  light+=source*saturate(.11+.89*nl);
  float3 h=normalize(l+v);
  glint+=source*saturate(nl)*pow(saturate(dot(n,h)),lerp(76.,8.,rough));
  energy+=e;
 }
 // The teaching template has a separate set of rectangular emitters.
 // When not in a measured venue, use the diffuse ceiling hemisphere.
 float3 ceiling=float3(.95,.935,.916)*(.041+.38*hemi*hemi);
 float3 direct=ceiling+light*(1.39/(1.+.46*energy));
 glint*=access/(1.+energy*.15);
 return (indirect+direct)*access;
}
float4 worldPS(Pxl i):SV_TARGET{
 float mark=testChalk(i.uvl);
 uint flags=(uint)details.w;bool leaf=(flags&1)!=0,net=(flags&2)!=0,glass=(flags&8)!=0,water=(flags&32)!=0;
 bool city=(flags&2048)!=0,actor=(flags&524288)!=0,indoor=(flags&1048576)!=0||(actor&&eyeRoom.w>.5);
 float3 p=i.p,P=eyeRoom.xyz-p;float dist=length(P);float3 V=P/max(.001,dist),N=normalize(i.n);
 // Exactly the same signed, linear forward distance (metres) as DXR Trace.
 // Do NOT derive this from reciprocal SV_Position.w: the previous gather
 // compared ~1/z to z and discarded nearly all hits except at one metre.
 float z=dot(-P,forwardTime.xyz);
 float iz=rcp(max(.0001,z));float2 invZSlope=float2(ddx(iz),ddy(iz));
 if(dot(N,V)<0) N=-N;
 float4 t=albedo.Sample(textile,i.uv);
 float3 baseColor=surfaceTint(baseRough.rgb,t.rgb,scan);
 if(details.z==11||details.z==12)
  baseColor=pavingColour(baseColor,p.xz,details.z,saturate(t.g*scan.g*.5));
 if(leaf)baseColor=leafPigment(baseColor);
 float3 windowGlow=0;
 if((flags&8388608u)!=0)baseColor=apartments(baseColor,t.rgb,i.uv,i.uvl.y,N,V,haze.rgb,climate.z,solar.rgb,windowGlow);
 if((flags&4)!=0){
  float f=noise(p.xz*.139)*.105+noise(p.xz*.59)*.061+noise(p.xz*4.09)*.052;
  if((flags&16384)!=0){
   // Fibre direction and wear vary at metres, centimetres and blade scale.
   // The two pitch batches are the same species, mown in opposite directions.
   float2 turf=float2(dot(p.xz,float2(.935897,-.352274)),dot(p.xz,float2(.352274,.935897)));
   float fibre=noise(turf*float2(1.41,.31))*.34+noise(turf*float2(7.1,1.71))*.24;
   float straw=smoothstep(.42,.86,noise(turf*.45)+noise(turf*4.72)*.28);
   float nap=lerp(.898,1.035,smoothstep(.095,.37,baseRough.g));
   baseColor=lerp(baseColor,float3(.128,.244,.074),.428)*float3(.832,.815,1.025);
   baseColor*=nap*(.685+f+fibre*.61)*lerp(float3(.966,1.,.938),float3(1.24,.983,.863),straw);
  }else baseColor*=float3(.91,.945,.994)*(.90+f);
 }
 if((flags&1024)!=0){
   float2 wt=float2(p.x+p.z*.47,p.y+p.z*.51);
   baseColor*=.961+noise(wt*.48)*.045+noise(wt*.087)*.034;
 }
 float rough=baseRough.w,metal=params.x,alpha=params.y,threshold=params.z,emission=params.w;
 float specular=.085*details.y,sheen=0;uint kind=0;
 bool pbrActor=actor&&i.slot<25u;
 if(pbrActor){
  Fiber part=palette[i.slot];
  baseColor=i.tint;rough=part.pbr.x;metal=part.pbr.y;specular=.04*part.pbr.z;sheen=part.pbr.w;
  kind=uint(part.mode.x);
 }else if(actor){
  baseColor=float3(i.uv.xy,i.uvl.x);
  if(i.uvl.y< -1.5)return float4(rayGrid.w>.5?0:baseColor*1.13,1);
 }
 if((flags&2097152)!=0){
  float3 Rw=reflect(-V,N);
  float2 suv=i.coord.xy*extent.zw;
  RaySample11 rtW=hybridLight(suv,z,invZSlope,N,true,false);
  if(rayGrid.w>.5)return rayGrid.w<1.5?float4(rtW.visibility.z,1,0,1):float4(0,0,0,1);
  float3 silver=rayGloss(rtW,indirectReflection(Rw,p,.02),.98)*float3(.90,.95,.97);
  if(modes.w>1.5&&modes.x<.5&&abs(dot(p,mirrorPlane.xyz)-mirrorPlane.w)<.012){
   float3 scene=mirrorTex.SampleLevel(linearClamp,suv,.01).rgb;
   silver=scene*float3(.93,.968,.982)+float3(.010,.014,.016);
  }
  silver+=float3(.04,.055,.065)*pow5(1-saturate(dot(N,V)));
  return float4(silver,1);
 }
 if(leaf){clip(t.a-.275);alpha=saturate((t.a-.26)*2.24);}
 if(net){clip(t.a-.014);alpha=saturate(t.a*1.17);}
 float2 uv=i.uv;
 float2 du=ddx(uv),dv=ddy(uv);float3 px=ddx(p),py=ddy(p);
 float3 n0=N;float poreAO=1;
 if(actor&&i.slot==24u&&scan.w>0){
  float4 skin=normals.SampleGrad(textile,uv,du,dv);
  baseColor=surfaceTint(baseColor,t.rgb,scan);
  float wear=noise(uv*37.);
  rough=clamp(.467+.56*(skin.a-.5)+.106*wear,.32,.77);
  specular=.041;
  N=mapNormal(N,px,py,du,dv,(skin.xy*2-1)*.77);
 }
 [branch] if(kind==1||kind==2){
  float3 yarn;float2 strand;float grain;
  if(kind==1){
   yarn=jerseyColor.SampleGrad(textile,uv,du,dv).rgb;
   strand=jerseyNormal.SampleGrad(textile,uv,du,dv).rg;
   grain=jerseyRough.SampleGrad(textile,uv,du,dv).g;
  }else{
   yarn=twillColor.SampleGrad(textile,uv,du,dv).rgb;
   strand=twillNormal.SampleGrad(textile,uv,du,dv).rg;
   grain=twillRough.SampleGrad(textile,uv,du,dv).g;
  }
  float usable=step(1e-10,abs(du.x*dv.y-du.y*dv.x));
  baseColor*=lerp(1.,yarn,usable);
  rough*=lerp(1.,grain,usable);
  N=cotangent(N,px,py,du,dv,(strand*2-1)*usable);
 }
 if(details.x>.001){
  float4 detailMap=normals.SampleGrad(textile,uv,du,dv);
  float2 bump=detailMap.xy*2-1;
  if(scan.w>0||details.z>=9){
   float amount=details.z==7?.088:details.z==8?.24:.47;
   rough=clamp(rough+(detailMap.a-.502)*amount,.048,.978);
   poreAO=lerp(1.,detailMap.b,details.z==2||details.z==3?.78:.54);
  }
  if(water){
   float tt=forwardTime.w*.015;
   bump=(normals.SampleGrad(textile,uv+float2(tt,0),du,dv).xy+normals.SampleGrad(textile,uv.yx*1.34+float2(-tt*.85,tt*.35),du.yx,dv.yx).yx-1)*1.22;
  }
  N=(scan.w>0||details.z>=9)?mapNormal(N,px,py,du,dv,bump*details.x):cotangent(N,px,py,du,dv,bump*details.x);
  if(water){
   float2 u=p.xz;float t=forwardTime.w;
   float2 wave=float2(cos(dot(u,float2(5.17,8.16))+t*1.7),sin(dot(u,float2(-12.7,5.4))-t*1.36));
   wave+=.41*float2(sin(dot(u,float2(-17.3,22.1))-t*2.21),cos(dot(u,float2(21.1,13.2))+t*2.46));
   N=normalize(lerp(n0,N,indoor?.76:.62)+float3(wave.x,0,wave.y)*(indoor?.013:.009));
  }
 }
 if(details.z==14||details.z==15)chalkFace(baseColor,rough,p-bay.xyz,details.z);
 if(abs(i.uvl.x+23.)<.01){baseColor=feltColour(i.uv,i.uvl.y);rough=.72;}
 if(mark>1.5){baseColor=chalkColour(mark,p);rough=.92;}
 float wet=0,ice=0,pond=0;
 // Weather only reaches visible upper surfaces; the top-down roof pass
 // uses actual architecture rather than the camera's indoor/outdoor label.
 if(!indoor&&!actor&&!water&&!glass&&!net&&!leaf&&n0.y>.49&&climate.x+climate.y>.001){
  float exposed=saturate((p.y+.18-roofHeight(p))*9.)*smoothstep(.49,.953,n0.y);
  baseColor=dampPigment(baseColor,p.xz,flags,uint(details.z),climate.xy,exposed,wet,pond,ice);
  if(wet>.001){
   rough=wetRoughness(rough,wet,pond);
   N=wetNormal(N,n0,p.xz,dist,forwardTime.w,wet,pond);
  }
  rough=lerp(rough,.86,ice);
 }
 float3 light;
 bool baked=!actor&&i.uvl.x>0;
 if(baked)light=illumination.SampleLevel(linearClamp,i.uvl,0).rgb;
 else light=indoor?float3(.927,.16+.41*saturate(N.y*.74+.26),.067):float3(.93,.75,0);
 float ndv=saturate(dot(N,V));float3 R=reflect(-V,N);
 float3 L=sunTex.xyz;float nl=saturate(dot(N,L));
 float3 color=0;
 float2 screenUV=i.coord.xy*extent.zw;
 float finish=finishGloss(rough,metal,indoor&&n0.y>.66);
 bool shiny=glass||finish>.0001||wet>.01;
 float night=1.-climate.z;
 bool roadReceiver=night>.03&&!indoor&&airBounds(p);
 RaySample11 rays=(RaySample11)0;rays.visibility=float3(1,1,0);
 [branch]if(!leaf&&!net&&!actor&&!water)rays=hybridLight(screenUV,z,invZSlope,n0,shiny&&(!city||wet>.01),rayGrid.z>1.5&&!glass&&(!city||roadReceiver));
 if(city)rays.visibility.z*=1-smoothstep(139.,159.,dist);
 float3 rt=rays.visibility;
 // QA visualises the actual bilateral gather, not the presence of a DXR device.
 // G: eligible visible samples. R: confidence. B: confidence-weighted occlusion.
 if(rayGrid.w>.5){
  if(leaf||net||actor||water||z>160.)return float4(0,0,0,alpha);
  // Eligibility comes from visible geometry / the light list, never from
  // the returned ray weight, so an empty ray buffer cannot pass this test.
  if(rayGrid.w>2.5){
   float range=rayGrid.z>2.5?154.:rayGrid.z>1.5?120.:89.;
   if(wet<.5||glass||dist>min(135.,range-1.))return float4(0,0,0,alpha);
   return float4(rt.z*saturate(rays.reflection.w),1,pond,1);
  }
  if(rayGrid.w>1.5){
   if(!roadReceiver||glass||dist>(rayGrid.z>2.5?40.:24.))return float4(0,0,0,alpha);
   float3 ignored;
   float3 irradiance=airLight(p,N,R,rough,1.,1.,night,ignored);
   if(dot(irradiance,float3(.2126,.7152,.0722))<.01)return float4(0,0,0,alpha);
   float valid=rt.z*step(.0005,rays.bounce.a);
   return float4(valid,1,valid*(1-saturate(rays.bounce.a-.001)),1);
  }
  if(city)return float4(0,0,0,alpha);
  return float4(rt.z,1,rt.z*(1-saturate(rt.y)),1);
 }
 float rtBoost=saturate(.82+.067*rayGrid.z);
 float ao=pow(saturate(light.r),indoor?1.39:1.22);
 // Both estimators see contact occlusion. Combine rather than multiplying
 // two full occlusions together, which turns every edge into a black seam.
 float aoTrace=pow(max(.025,rt.y),1.67);
 ao=lerp(ao,min(ao,aoTrace)*.76+ao*aoTrace*.24,rt.z*(baked?.76:.92));
 ao=saturate(ao*poreAO);
 float shadow=sunLight(p,n0,nl);
 float vis=lerp(shadow,rt.x,rt.z);
 if(!city&&!actor&&person.w>.5)vis*=lerp(runnerVisibility(p),1,rt.z);
 if(!city&&!actor&&football.w>.5&&p.y<football.y){
  float3 v=football.xyz-p;float3 cr=cross(v,sunTex.xyz);
  vis*=lerp(.12,1,max(rt.z,smoothstep(.084,.119+length(v)*.007,length(cr))));
 }
 float3 GI=rays.bounce.rgb*rt.z;
 float3 f0=lerp(clamp(specular,.018,.086),baseColor,metal);
 float3 radiance=solar.rgb*vis;
 if(indoor){
  float3 amb=roomIrradiance(N,light,ao,ambient.rgb,climate.z);
  float3 lampGlint=0;
  float panel=lerp(1.,saturate(rays.bounce.a),rt.z*step(.0005,rays.bounce.a));
  [branch]if(bay.w==1&&cards[0].center.w>0&&dist<38.){
   amb=bayIrradiance(p-bay.xyz,N,R,light,ao,panel,ambient.rgb,climate.z,rough,lampGlint);
   lampGlint*=panel;
  }else if(bay.w>1&&dist<54.){
   float3 local=venueIrradiance(p,N,R,bay.w,ao,panel,rough,lampGlint);
   float nearFade=1-smoothstep(36.,54.,dist);
   amb=lerp(amb,amb*(.74+.17*panel)+local,nearFade);
   lampGlint*=nearFade;
  }
  if(bay.w>.5)amb+=floorReturn(N,ao,bay.w,climate.z);
  if(actor){
   amb=actorRoom11(p,N,V,rough,lampGlint);
   lampGlint*=1.35;
  }
  amb=amb*(1-.081*rt.z*saturate(rays.bounce.a))+GI*(.47+.13*ao);
  if((flags&4194304)!=0){
   float fx=dot(p.xz+float2(29,-25),float2(.935896824,-.352274233));
   float side=smoothstep(-4.,13.,fx);
   amb*=.62+.27*side;
   amb+=ambient.rgb*side*ao*.51;
  }
  float3 incident=amb+radiance*(.83*nl);
  if(leaf)incident+=ambient.rgb*.13+amb*(.15+.28*saturate(-dot(N,L)));
  color=baseColor*incident*(1-metal*.89);
  color+=min(4.,sunGloss(N,L,V,f0,rough))*radiance*.86;
  color+=f0*lampGlint*ao*(1.05-.89*rough);
  if((flags&128)!=0)color+=baseColor*float3(.17,.215,.28)*climate.z;
  float3 roomSpec=amb*(.116+.49*metal);
  if(shiny&&!glass&&!water){
   float3 reflected=rayGloss(rays,roomSpec,rtBoost);
   bool floorView=modes.w>.5&&modes.w<1.5&&abs(p.y-sunU.w)<.017&&n0.y>.92;
   if(floorView){
    float2 st=screenUV+.004*float2(dot(N-n0,rightX.xyz),dot(N-n0,forwardTime.xyz));
    reflected=mirrorTex.SampleLevel(linearClamp,st,rough*4.6+smoothstep(1,16,dist)*.61).rgb;
   }
   float3 fr=f0+(1-f0)*pow5(1-ndv);
   float glossFade=saturate(1.33-1.59*rough);
   color+=reflected*fr*(glossFade+.29*metal)*(.25+.75*ao)*finish;
  }
 }else{
  float3 fill=outsideIrradiance(N,light.g,ao,ambient.rgb,solar.rgb,climate.z,ambient.w);
  fill=fill*(1-.074*rt.z*rays.bounce.a)+GI*.255;
  if(city){
   // Urban canyons admit less sky near street level. Recover the upper
   // hemisphere on roof terraces, but don't turn their parapets into lamps.
   float openness=.66+.34*smoothstep(.5,39.,p.y);
   float tilt=saturate(.48+.5*n0.y);
   fill=ambient.rgb*(.31+.305*tilt)*openness*(.39+.61*ao);
   // A shaded plinth and rain streaks break up large uniform returns.
   if(!leaf&&abs(n0.y)<.17&&p.y>-.1){
    float side=dot(float2(n0.z,-n0.x),p.xz);
    float run=noise(float2(side*1.61,p.y*.066))-.5;
    float grit=noise(float2(side*.27,p.y*.16))-.5;
    baseColor*=(.698+.302*smoothstep(-.1,1.32,p.y))*(.98+.069*run+.115*grit);
   }
   radiance*=.894;
   if((flags&4u)!=0){
    float patches=noise(p.xz*.071)+.58*noise(p.xz*.31);
    baseColor*=lerp(float3(.54,.65,.57),float3(1.18,1.095,.94),saturate(patches*.87));
   }
  }
  float3 streetLobe=0,streetFill=0;
  [branch]if(roadReceiver){
   float farLimit=rayGrid.z>2.5?45.:29.;
   float traced=rt.z*step(.0005,rays.bounce.a)*(1-smoothstep(farLimit-5.,farLimit,dist));
   float access=lerp(1.,saturate(rays.bounce.a-.001),traced);
   streetFill=airLight(p,N,R,rough,ao,access,night,streetLobe);
   fill+=streetFill;
   if(city)fill+=GI*.19;
  }
  if(leaf){
   baseColor=branchFrost(baseColor,p.xz,n0.y,climate.y);
   float back=abs(dot(N,L));
   float trans=.21+.55*back+.31*pow(saturate(dot(-V,L)),4.);
   color=baseColor*(ambient.rgb*(.39+.40*saturate(N.y*.65+.48))+radiance*trans+
                    streetFill*.64);
  }else{
   float3 direct=radiance*nl*(.89+.11*ao);
   color=baseColor*(direct+fill)*(1-.91*metal);
   if(!glass&&!water){
    color+=min(3.9,sunGloss(N,L,V,f0,rough))*radiance;
    [branch]if(shiny){
     float3 env=indirectReflection(R,p,rough);
     float3 refl=rayGloss(rays,env,rtBoost);
     float3 fr=f0+(1-f0)*pow5(1-ndv);
     float glossy=saturate(1.28-1.9*rough);
     color+=refl*fr*(glossy+.27*metal)*(.24+.76*ao)*finish*(1-wet);
     if(wet>.012){
      // One air-water interface instead of adding a second, almost
      // mirror-bright dielectric lobe on top of the dry surface.
      float frWet=.021+.979*pow5(1-ndv);
      float coat=lerp(.42,.958,pond)*frWet+.037+.049*pond;
      color=lerp(color,refl,saturate(coat*wet)*(.31+.69*ao));
     }
    }
   }
   if((flags&32768)!=0)color+=baseColor*ambient.rgb*.64*saturate(-N.y);
   color+=streetLobe*(f0+.097*pow5(1-ndv)*wet)*(.17+.71*wet+.46*metal);
  }
 }
 // Double glazing and optically thin clear interior panes have different
 // transmittance. Keep the complete silhouette, even for nearly black hits.
 if(glass){
  float3 env=indirectReflection(R,p,rough);
  float3 refl=rayGloss(rays,env,rtBoost);
  float fres=pow5(1-ndv);
  float3 highlight=min(8.,sunGloss(N,L,V,.042.xxx,max(rough,.067)))*radiance;
  if(!city&&(flags&64u)!=0){
   bool clearPane=params.y<.30;
   float F=lerp(clearPane?.065:.148,.969,fres);
   float3 refr=refract(-V,N,1./1.517);
   float2 shift=float2(dot(refr+V,rightX.xyz)*rightX.w,-dot(refr+V,upY.xyz)*upY.w)*(.0047/max(.64,dist));
   float3 bg=transmitted(screenUV,shift,z,.045);
   float3 extinction=clearPane?float3(.087,.049,.035):float3(1.41,1.042,.889);
   float3 absorb=exp(-extinction/max(.57,ndv));
   color=bg*absorb*(1-F)+refl*float3(.942,.974,.987)*F+highlight;
   if(!clearPane)color+=baseColor*(.041+.112*climate.z);
   // Only the three surveyed exterior apertures of each classroom.
   // A wet exterior changes transmission, not the clean room-side
   // reflection. OpaqueZ guards the handles and jambs in both samples.
   [branch]if(climate.x>.002&&bay.w==1&&dist<6.2&&abs(n0.z)>.96&&
              abs(p.z-bay.z-cards[11].center.z)<.032){
    float pixelWidth=max(length(px.xy),length(py.xy));
    float4 drop=paneRain11(p,forwardTime.w,pixelWidth,climate.x);
    [branch]if(drop.z>.002){
     float3 cap=normalize(N-float3(drop.xy,0));
     float3 bend=refract(-V,cap,.7502)-refract(-V,N,.7502);
     float2 lensShift=float2(dot(bend,rightX.xyz)*rightX.w,-dot(bend,upY.xyz)*upY.w);
     float3 wetBg=transmitted(screenUV,shift+lensShift*.156,z,.31+.96*drop.w);
     float glancing=pow5(1-saturate(dot(V,cap)));
     float3 m=indirectReflection(reflect(-V,cap),p,.073);
     float sparkle=smoothstep(.31,.81,drop.y)*drop.w;
     float3 bead=lerp(wetBg,m,.023+.55*glancing);
     bead*=1.-.135*drop.w;
     bead+=float3(.89,.95,1.)*(.047+.43*climate.z)*sparkle;
     color+=(bead-bg)*drop.z*absorb*(1-F);
    }
   }
   alpha=1.;
  }else{
   color=lerp(baseColor*(.18+.27*climate.z),refl*float3(.84,.935,1),.235+.62*fres)+highlight;
   if(night>.002){
    float on=step(.54,hash2(floor(float2((p.x+p.z)*.305,p.y*.25))));
    color+=float3(.87,.568,.288)*night*(.033+.32*on);
   }
  }
 }
 if(water){
  float depth=clamp((opaqueZ(screenUV)-z)/max(.18,dot(V,-forwardTime.xyz)),.012,indoor?4.5:1.02);
  float3 bend=refract(-V,N,1./1.333)+V;
  float2 shift=float2(dot(bend,rightX.xyz)*rightX.w,-dot(bend,upY.xyz)*upY.w);
  shift*=min(.043,.23*depth/max(1.,dist));
  float3 under=transmitted(screenUV,shift,z,.12+.11*depth);
  float3 absorption=indoor?float3(.61,.177,.116):float3(1.65,.97,1.11);
  float3 trans=exp(-absorption*depth);
  float3 body=indoor?float3(.025,.26,.295):float3(.059,.147,.121);
  float3 scatter=body*(.26+.74*climate.z)*(.56+.44*vis);
  color=under*trans+scatter*(1.-trans);
  float3 refl=indirectReflection(R,p,.077);
  if(modes.w>.5&&modes.w<1.5&&abs(p.y-sunU.w)<.055){
   float2 st=screenUV+.097*float2(dot(N-n0,rightX.xyz),dot(N-n0,forwardTime.xyz));
   refl=mirrorTex.SampleLevel(linearClamp,st,.46).rgb;
  }
  color=lerp(color,refl,.0204+.975*pow5(1-ndv));
  color+=min(5.,sunGloss(N,L,V,.021.xxx,.119))*radiance;
  alpha=1;
 }
 color+=windowGlow;
 if(!indoor){
  float optical=max(0,dist-lerp(9.,3.,ambient.w))*((city?.00123:.00153)+climate.x*.0058+climate.y*.0094);
  optical*=1-.47*smoothstep(21,96,eyeRoom.y);
  if(city)optical+=.000011*pow(max(0.,dist-167.),2.);
  float fog=1-exp(-pow(max(0.,optical),1.29));
  color=lerp(color,haze.rgb,min(.93,fog));
 }
 if(!actor && n0.y>.42){
  float3 d=p-person.xyz;
  float shade=person.w*exp(-9.4*dot(d.xz,d.xz)-5.6*abs(d.y));
  float3 db=p-football.xyz;shade+=football.w*exp(-71*dot(db.xz,db.xz)-6*abs(db.y+.11));
  color*=1-.64*saturate(shade);
 }
 if(pbrActor){
  float rim=1-ndv;
  if(kind==1||kind==2||kind==7){
   float grazing=rim*rim*(.46+.54*rim);
   color+=sheen*(.018+.24*grazing)*lerp(float3(.94,.96,1),baseColor,.48);
  }else if(kind==3){
   float glint=pow(saturate(dot(N,normalize(V+float3(.25,.65,-.75)))),74);
   color+=float3(.73,.83,1)*(.065*glint+.039*pow5(rim));
  }else if(kind==9){
   float3 H=normalize(V+L);
   float soft=pow(saturate(1-abs(H.y-N.y*dot(H,N))),9);
   color+=float3(.92,.86,1)*sheen*(.16*soft+.28*rim*rim);
  }else if(kind==10&&indoor)color+=metal*.135*baseColor;
  else if(kind==12)color+=.037*baseColor*saturate(dot(-L,N));
  if(kind==5||kind==6)color+=baseColor*(.112+.055*saturate(dot(N,V)));
 }
 float glow=emittedFlux(emission,flags,climate.z);
 if(!indoor&&!roadLens(flags)&&(flags&16)!=0&&(flags&131072)==0){
  color+=float3(.555,.31,.148)*night*saturate(emission*1.92);
 }
 color+=baseColor*glow;
 return float4(max(0,color),alpha);
}
// For mirror bounces and static probes, keep the same material albedo and
// light atlas but do not evaluate second-order glossy rays, rain, or SSAO.
float4 bouncePS(Pxl i):SV_TARGET {
 float mark=testChalk(i.uvl);
 uint flags=(uint)details.w;
 bool interior=(flags&1048576)!=0;
 float4 t=albedo.Sample(textile,i.uv);
 if((flags&3)!=0)clip(t.a-((flags&1)!=0?.38:.04));
 bool actor=(flags&524288)!=0;
 float3 base=actor?(i.slot<25u?i.tint:float3(i.uv,i.uvl.x)):surfaceTint(baseRough.rgb,t.rgb,scan);
 if(details.z==11||details.z==12)
  base=pavingColour(base,i.p.xz,details.z,saturate(t.g*scan.g*.5));
 if(details.z==14||details.z==15){float grit=baseRough.w;chalkFace(base,grit,i.p-bay.xyz,details.z);}
 if(abs(i.uvl.x+23.)<.01)base=feltColour(i.uv,i.uvl.y);
 if(mark>1.5)base=chalkColour(mark,i.p);
 if((flags&1u)!=0)base=leafPigment(base);
 if(actor&&i.slot<25u){
  uint fiber=uint(palette[i.slot].mode.x);
  if(i.slot==24u)base=surfaceTint(base,t.rgb,scan);
  if(fiber==1)base*=jerseyColor.Sample(textile,i.uv).rgb;
  if(fiber==2)base*=twillColor.Sample(textile,i.uv).rgb;
 }
 float3 n=normalize(i.n);float3 rel=eyeRoom.xyz-i.p;
 if(dot(n,rel)<0)n=-n;
 if(!interior&&!actor&&climate.x+climate.y>.001){
  if((flags&1u)!=0)base=branchFrost(base,i.p.xz,n.y,climate.y);
  else if((flags&42u)==0&&n.y>.49){
   float exposed=saturate((i.p.y+.18-roofHeight(i.p))*9.)*smoothstep(.49,.953,n.y);
   float wet,pond,ice;
   base=dampPigment(base,i.p.xz,flags,uint(details.z),climate.xy,exposed,wet,pond,ice);
  }
 }
 float3 l=(!actor&&i.uvl.x>0)?illumination.SampleLevel(linearClamp,i.uvl,0).rgb:float3(.91,.65,.08);
 float3 sunPoint=sunSpace(i.p+n*.046+sunAxis.xyz*.026);
 float vis=shadowMap.SampleCmpLevelZero(sunSampler,.5+sunPoint.xy*float2(.5,-.5),sunPoint.z);
 float nl=saturate(dot(n,sunTex.xyz));
 vis=cascade11(i.p,n,nl,sunPoint.xy,vis);
 float3 fill=outsideIrradiance(n,l.g,l.r,ambient.rgb,solar.rgb,climate.z,ambient.w);
 if(interior)fill=reflectedInterior(i.p,n,bay,l,ambient.rgb,climate.z);
 else if(climate.z<.97){
  float3 ignored;
  fill+=airLight(i.p,n,n,.78,l.r,1.,1.-climate.z,ignored);
 }
 float3 actorGloss=0;
 if(actor&&eyeRoom.w>.5){
  float rough=i.slot<25u?palette[min(i.slot,24u)].pbr.x:.65;
  fill=actorRoom11(i.p,n,normalize(rel),rough,actorGloss);
  actorGloss*=i.slot<25u&&palette[min(i.slot,24u)].mode.x==9?.091:.034;
 }
 float3 windowGlow=0;
 if((flags&8388608u)!=0)base=apartments(base,t.rgb,i.uv,i.uvl.y,n,normalize(rel),haze.rgb,climate.z,solar.rgb,windowGlow);
 float3 c=base*(fill+solar.rgb*vis*nl*(interior?.83:1.)+emittedFlux(params.w,flags,climate.z))*(1.-.45*params.x)+windowGlow+actorGloss;
 float alpha=params.y;
 if((flags&8)!=0){c+=haze.rgb*.079;alpha=saturate(alpha+.09);}
 if((flags&2)!=0)alpha*=t.a;
 if(!interior)c=lerp(c,haze.rgb,saturate((length(rel)-18.)*(.001+ambient.w*.004)));
 return float4(max(c,0),alpha);
}
float3 tone(float3 x){
 // A luminance-dependent shoulder keeps cement and the sunlit facade below
 // clipping, avoiding independent-channel saturation around warm lights.
 x=max(x*.72-.0015,0);
 float3 filmic=(x*(2.42*x+.035))/(x*(2.40*x+.654)+.165);
 float l=dot(x,float3(.2126,.7152,.0722));
 float3 chroma=x/max(.0001,l);
 float L=(l*(2.42*l+.035))/(l*(2.40*l+.654)+.165);
 return saturate(lerp(filmic,L*chroma,.135*(1-smoothstep(.65,2.3,l))));
}
// Reconstruct local view-space positions before tonemapping; a small band of
// contact darkening joins fine unbaked props to furniture, flooring and walls.
float depthPos(int2 pt){
 int2 q=clamp(pt,int2(0,0),int2(extent.xy)-1);
 float d=modes.z>.5?linearDepthSource.Load(q,0):opaqueDepth.Load(int3(q,0));
 return .034/max(.000002,d);
}
float3 eyePos(int2 pt,float z){
 return z*float3(((float2(pt)+.5)*extent.zw*float2(2,-2)+float2(-1,1))/float2(rightX.w,upY.w),1);
}
float2 contactPS(Screen v):SV_TARGET{
 int2 pos=int2(v.uv*extent.xy);float z=depthPos(pos);
 if(z>33 || z<.075) return float2(1,min(z,500));
 float3 p=eyePos(pos,z);
 float zm=depthPos(pos-int2(1,0)),zp=depthPos(pos+int2(1,0));
 float3 dx=abs(zm-z)<abs(zp-z)?p-eyePos(pos-int2(1,0),zm):eyePos(pos+int2(1,0),zp)-p;
 zm=depthPos(pos-int2(0,1));zp=depthPos(pos+int2(0,1));
 float3 dy=abs(zm-z)<abs(zp-z)?p-eyePos(pos-int2(0,1),zm):eyePos(pos+int2(0,1),zp)-p;
 float3 n=normalize(cross(dx,dy));
 float size=lerp(.68,.375,saturate(eyeRoom.w));
 float rp=clamp(.5*size*extent.y*upY.w/z,3.5,107);
 float a=frac(hash2(v.coord.xy)+film.x*extent.x+film.y*extent.y*.618034)*6.28318;float2 d=float2(cos(a),sin(a));float total=0;
 [unroll] for(int k=0;k<16;k++){
  float u=(k+.8)/16;int2 q=pos+int2(round(d*(1+rp*u*u)));
  float3 x=eyePos(q,depthPos(q))-p;
  float dist=max(.0015,length(x));
  float cs=max(0,(dot(n,x)-min(.012,.0021*z+.0006))/dist-.066);
  total+=cs*saturate(1-dist*dist/(size*size));
  d=float2(-.737369*d.x-.67549*d.y,.67549*d.x-.737369*d.y);
 }
 float loss=min(.49,total*(10./16.)*(rayGrid.z>.5?.092:.146))*(1-smoothstep(18,33,z));
 return float2(1-loss,z);
}
float contact(float2 uv){
 float cur=depthPos(int2(uv*extent.xy));if(cur>=33)return 1;
 float2 pixelCoord=uv*ceil(extent.xy*.5)-.5;float2 t=frac(pixelCoord);
 int2 base=(int2)floor(pixelCoord);float sum=0,w=.0001;
 // Smooth half-resolution occlusion, never blend across a depth break.
 [unroll]for(int b=-1;b<=2;b++)[unroll]for(int a=-1;a<=2;a++){
  float2 v=contactTexture.Load(int3(clamp(base+int2(a,b),int2(0,0),int2(ceil(extent.xy*.5))-1),0));
  float2 delta=float2(a,b)-t;float weight=exp2(-1.35*dot(delta,delta));
  weight*=saturate(1-abs(v.y-cur)/(.045+cur*.041));
  sum+=weight*(1-v.x);w+=weight;
 }
 return 1-sum/w;
}
// HDR history (not display sRGB). Clamp on motion in a luma/chroma box;
// moving silhouettes, disocclusions, sky, camera cuts and photo accumulation
// deliberately use different policies. The HUD never enters either history.
float3 toYCoCg(float3 rgb){
 return float3(dot(rgb,float3(.25,.5,.25)),(rgb.r-rgb.b)*.5,(rgb.g-(rgb.r+rgb.b)*.5)*.5);
}
float3 toRGB(float3 y){
 return float3(y.x+y.y-y.z,y.x+y.z,y.x-y.y-y.z);
}
float4 temporalPS(Screen s):SV_TARGET{
 float2 uv=s.uv,st=clamp(uv*activeRect.xy,.5*activeRect.zw,activeRect.xy-.5*activeRect.zw);
 int2 pixel=int2(uv*extent.xy);
 float z=min(500.,depthPos(pixel));
 float3 c=screenTex.SampleLevel(linearClamp,st,0).rgb;
 if(rayGrid.w>.5)return float4(c,z);
 float occ=contact(uv);
 c*=occ;
 if(film.z<=0)return float4(c,z);
 if(oldEye.w>.5){
  float3 previous=priorHDR.SampleLevel(linearClamp,uv,0).rgb;
  return float4(lerp(c,previous,film.z),z);
 }
 float2 xy=uv*float2(2,-2)+float2(-1,1);
 float3 d=forwardTime.xyz+rightX.xyz*xy.x/rightX.w+upY.xyz*xy.y/upY.w;
 float3 rel=d*z+(z>499?0:eyeRoom.xyz-oldEye.xyz);
 float z0=dot(rel,oldForward.xyz);
 float2 puv=.5+float2(.5,-.5)*float2(dot(rel,oldRight.xyz)*oldRight.w,dot(rel,oldUp.xyz)*oldUp.w)/max(.001,z0);
 if(z0<=.02||any(puv<0)||any(puv>1))return float4(c,z);
 float4 h=priorHDR.SampleLevel(linearClamp,puv,0);
 float2 lower=.5*activeRect.zw,upper=activeRect.xy-lower;
 float3 cur=toYCoCg(c),lo=cur,hi=cur;
 [unroll]for(int i=0;i<4;i++){
  float2 off=i<2?float2(i==0?1:-1,0):float2(0,i==2?1:-1);
  float3 v=toYCoCg(screenTex.SampleLevel(linearClamp,clamp(st+off*activeRect.zw,lower,upper),0).rgb*occ);
  lo=min(lo,v);hi=max(hi,v);
 }
 float3 prior=toYCoCg(h.rgb);
 float motion=saturate(length((puv-uv)/activeRect.zw)*.105+film.w*.39);
 float3 bias=(hi-lo)*lerp(.285,.055,motion)+.004+.028*cur.x;
 float3 clipped=clamp(prior,lo-bias,hi+bias);
 float disagreement=abs(h.w-min(z0,500.))/(.011+.019*z);
 float reject=saturate(disagreement-.23)*motion;
 float diff=abs(prior.x-clipped.x)/(.062+max(cur.x,clipped.x));
 // A rapidly moving actor is not a static world point. A change outside the
 // neighbourhood bounds must also reject history with a stationary camera.
 float keep=film.z*(1-.33*motion)*(1-.84*reject)*(1-.8*saturate(diff*1.38));
 float3 rgb=lerp(c,max(0,toRGB(clipped)),keep);
 return float4(rgb,z);
}
// Centre-weighted log luminance, measured before tonemapping. Clipping
// the readings (not the image) stops a small luminaire or a dark door jamb
// from pumping exposure. A camera cut adapts immediately; F12 freezes EV.
float4 meterPS(Screen s):SV_TARGET{
 float sum=0,weight=0;
 [loop]for(int y=0;y<8;++y)[loop]for(int x=0;x<12;++x){
  float2 uv=(float2(x,y)+.5)/float2(12,8);
  float4 hdr=screenTex.SampleLevel(linearClamp,uv,5.29);
  float lum=dot(hdr.rgb,float3(.2126,.7152,.0722));
  float2 d=(uv-.5)*float2(1.47,1.67);
  float w=rcp(1+dot(d,d)*2.25)*lerp(1.,.34,smoothstep(70.,320.,hdr.a));
  sum+=log2(clamp(lum,.022,1.56))*w;weight+=w;
 }
 float avg=exp2(sum/max(.001,weight));
 float target=clamp(pow(.294/max(.044,avg),.353),.78,1.54);
 target=lerp(min(target,lerp(1.394,1.158,eyeRoom.w)),target,climate.z);
 target*=lerp(1.,1.071,eyeRoom.w*climate.z);
 float ev=target;
 if(film.z>0){
  float last=priorHDR.Load(int3(0,0,0)).x;
  float dt=clamp(forwardTime.w-oldForward.w,1./180.,.10);
  float rate=target>last?2.36:4.52;
  ev=oldEye.w>.5?last:lerp(last,target,1-exp(-dt*rate));
 }
 return float4(ev,avg,target,1.);
}
// Soft-knee extraction in exposed linear radiance. Compress *only* the
// scattered component, never the source, and preserve the emitter hue.
float4 scatterPS(Screen s):SV_TARGET{
 float ev=priorHDR.Load(int3(0,0,0)).x;
 int2 pixel=int2(s.coord.xy)*2;
 int2 edge=int2(round(1/activeRect.zw))-1;
 float3 energy=0;
 float threshold=lerp(.37,1.24,climate.z),knee=.43*threshold;
 [unroll]for(int y=0;y<2;y++)[unroll]for(int x=0;x<2;x++){
  float3 c=screenTex.Load(int3(min(pixel+int2(x,y),edge),0)).rgb;
  float L=dot(c,float3(.2126,.7152,.0722))*ev;
  float soft=clamp(L-threshold+knee,0.,2*knee);
  float surplus=max(L-threshold,soft*soft/(4*knee));
  energy+=c*(min(9.,surplus)/max(.0001,L));
 }
 return float4(energy*.25,1.);
}
float3 haloTent(float2 uv,float lod){
 float2 e=exp2(lod)*activeRect.zw;
 float2 a=e*float2(.924,.383),b=e*float2(-.383,.924);
 return (brightField.SampleLevel(linearClamp,uv+a,lod).rgb+
         brightField.SampleLevel(linearClamp,uv-a,lod).rgb+
         brightField.SampleLevel(linearClamp,uv+b,lod).rgb+
         brightField.SampleLevel(linearClamp,uv-b,lod).rgb)*.25;
}
float4 finishPS(Screen s):SV_TARGET{
 float2 uv=s.uv;
 float3 c=screenTex.SampleLevel(linearClamp,uv,0).rgb;
 if(rayGrid.w>.5)return float4(c,1);
 float2 a=activeRect.zw;
 // Range weights in scene-linear RGB suppress fine grain without mixing
 // ink, silhouettes or bright emitters into neighbouring surfaces.
 float3 sum=c;float norm=1;
 float sigma=.006+.085*dot(c,float3(.2126,.7152,.0722));
 [unroll]for(int j=-1;j<=1;++j)[unroll]for(int i=-1;i<=1;++i){
  if(i==0&&j==0)continue;
  float3 tap=screenTex.SampleLevel(linearClamp,uv+float2(i,j)*a,0).rgb;
  float3 delta=(tap-c)/sigma;
  float k=exp2(-.38*dot(delta,delta))*(i*j==0?1.:.63);
  sum+=tap*k;norm+=k;
 }
 c=lerp(c,sum/norm,.78);
 float exposure=priorHDR.Load(int3(0,0,0)).x;
 float radius=clamp(log2(1./(1080.*activeRect.w)),-1.5,0.);
 float3 scatter=.33*haloTent(uv,max(0.,.92+radius))+
                .41*haloTent(uv,2.74+radius)+.26*haloTent(uv,4.63+radius);
 float diffusion=lerp(.133,.039,climate.z)*(1.+.32*ambient.w);
 c+=scatter*diffusion+.0014;
 c*=exposure;
 float2 xy=uv-.5;c*=1.029-.28*dot(xy,xy);
 c=tone(c);
 c=lerp(dot(c,float3(.2126,.7152,.0722)).xxx,c,.948);
 c=saturate(lerp(12.92*c,1.055*pow(max(c,0),1./2.4)-.055,step(.0031308,c)));

 float4 ui=overlayTex.SampleLevel(linearClamp,uv,0);
 return float4(c*(1-ui.a)+ui.rgb,1);
}

// Finite, world-anchored precipitation. SV_VertexID generates billboards;
// no CPU particle uploads, no rain pasted over walls or indoor ceilings.
struct Drop9 { float4 coord:SV_POSITION; centroid float2 q:TEXCOORD0; float2 a:TEXCOORD1; };
float particleRand(uint h){
 h^=h>>16;h*=0x7feb352d;h^=h>>15;h*=0x846ca68b;h^=h>>16;return (h&0x00ffffff)/16777216.;
}
#include "meadow.hlsli"
Drop9 weatherVS(uint vertex:SV_VertexID){
 Drop9 v;
 uint j=vertex/6,tri=vertex%6;
 float2 q=float2((tri==1||tri==4||tri==5)?1:-1,(tri==2||tri==3||tri==5)?1:-1);
 float3 random=float3(particleRand(j*7+311),particleRand(j*7+57),particleRand(j*7+1569));
 float seed=particleRand(j*7+981);
 float snow=particleRand(j*7+436)<climate.y/max(.001,climate.x+climate.y)?1.:0.;
 float time=forwardTime.w;
 float3 volume=lerp(float3(32,18,32),float3(27,16,27),snow);
 float3 speed=lerp(float3(1.85,-14.-seed*6.4,.94),float3(.82,-1.04-seed*1.21,.39),snow);
 float3 p=random*volume+time*speed;
 p.x+=snow*.42*sin(time*1.5+seed*21.);p.z+=snow*.36*cos(time*1.66+random.y*28.);
 p=eyeRoom.xyz+volume*(frac((p-eyeRoom.xyz)/volume+.5)-.5);
 float h=roofHeight(p);float3 delta=p-eyeRoom.xyz;float z=dot(delta,forwardTime.xyz);
 float alpha=saturate((p.y-h)*9.)*smoothstep(.46,1.6,z)*(1-smoothstep(9.,15.,length(delta)));
 alpha*=saturate(climate.x+climate.y)*lerp(.34+.28*seed,.86,snow);
 float width=lerp(.0033+seed*.0026,.0075+seed*.017,snow);
 float3 streak=lerp(-normalize(speed)*(.073+.070*seed),upY.xyz*width,snow);
 float3 pos=delta+rightX.xyz*(q.x*width)+q.y*streak;
 v.coord=float4(dot(pos,rightX.xyz)*rightX.w,dot(pos,upY.xyz)*upY.w,.034,dot(pos,forwardTime.xyz));
 v.coord.xy+=film.xy*float2(2,-2)*v.coord.w;
 if(alpha<.005)v.coord=float4(-2,-2,0,1);
 v.a=float2(saturate(alpha),snow);v.q=q;return v;
}
float4 weatherPS(Drop9 d):SV_TARGET{
 float snow=d.a.y,r=dot(d.q,d.q);
 float shape=lerp((1.-abs(d.q.x))*(1.-d.q.y*d.q.y),1.-smoothstep(.08,1.,r),snow);
 float3 c=lerp(float3(.655,.805,.985),float3(1.48,1.62,1.81),snow)*(.45+.63*climate.z);
 return float4(c,saturate(d.a.x*max(0,shape)));
}
