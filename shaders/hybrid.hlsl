// Three lighting layers share a depth/normal/material history. Static hits
// reconstruct the same chart and colour as the raster draw, not a flat RGB ID.
#include "appearance.hlsli"
#define PANEL_REGISTER b1
#include "room_light.hlsli"
#define VENUE_REGISTER t7
#include "venues.hlsli"
cbuffer Camera : register(b0) {
 float4 eye,rightX,upY,forwardFrame;
 float4 sunDisk,directRain,ambientSnow;
 float4 priorEye,priorRight,priorUp,priorForward;
 float4 grid,skyData,haze,climate,jitter;
};
struct Triangle11 {uint normal;uint surface;uint3 uv;uint3 light;uint3 vertexN;uint tangent;};
struct Actor11 {uint normal,material;uint3 uv;};
struct Material11 {float4 color,scan;uint flags,slice;float emission,metal;float4 bay;};
RaytracingAccelerationStructure campus : register(t0);
StructuredBuffer<Triangle11> attributes : register(t1);
StructuredBuffer<Actor11> actorAttributes : register(t2);
Texture2DArray<float4> tiles : register(t3);
Texture2D<float4> lightAtlas : register(t4);
Texture2D<float4> skyPhoto : register(t5);
StructuredBuffer<Material11> surfaces : register(t6);
Texture2DArray<float4> rayDetail : register(t8);
SamplerState wrapMap : register(s0);
SamplerState clampMap : register(s1);
SamplerState globe : register(s2);
struct Sample9 {
 float4 light;              // shadow, accessibility, forward depth, history count
 float3 spec;uint normal;    // linear specular radiance, geometric normal
 float3 bounce;uint tag;     // first diffuse bounce, surface plus validity flags
};
static const uint ACTOR=0x800000u, LIVE=0x10000u, GLOSS=0x20000u, DIFFUSE=0x40000u, PANE=0x80000u, BLURRED=0x100000u;
static const uint AIR_TESTED=0x200000u, WET_COAT=0x400000u;
RWStructuredBuffer<Sample9> now : register(u0);
RWStructuredBuffer<Sample9> history : register(u1);
RWTexture2D<float4> output9 : register(u2);
uint hash(uint a) {
 a ^= a >> 16; a *= 0x7feb352d; a ^= a >> 15; a *= 0x846ca68b;
 return a ^ (a >> 16);
}
float2 seq(uint i,uint f) {
 uint a=hash(i);
 return frac(float2(a&65535,a>>16)*(1.0/65536.0)+float2(.754877666,.569840296)*float(f%4096));
}
float3 decode(uint n) {
 return normalize(float3(n&1023,(n>>10)&1023,(n>>20)&1023)*(2./1023.)-1);
}
float2 unpackUV(uint v){return float2(f16tof32(v&65535),f16tof32(v>>16));}
float2 interpolateUV(uint3 v,float2 b){
 return unpackUV(v.x)*(1-b.x-b.y)+unpackUV(v.y)*b.x+unpackUV(v.z)*b.y;
}
float2 chart(uint3 v,float2 b){
 float3 w=float3(1-b.x-b.y,b);
 return float2(dot(float3(v&65535),w),dot(float3(v>>16),w))/65535.;
}
// Barycentric shading normals change the reflection direction, not the
// physical side of the surface from which a visibility ray may be launched.
float3 smoothField(Triangle11 tri,float2 b){
 float3 n=decode(tri.vertexN.x)*(1-b.x-b.y)+decode(tri.vertexN.y)*b.x+decode(tri.vertexN.z)*b.y;
 return dot(n,n)>.0001?normalize(n):decode(tri.normal);
}
float3 finishNormal(Triangle11 tri,Material11 m,float2 b,float2 uv,float lod,
                    float3 geo,inout float rough,out float pore){
 float3 n=smoothField(tri,b);if(dot(n,geo)<0)n=-n;
 uint layer=(m.slice>>8)&255,kind=m.slice>>24;pore=1.;
 if(!layer||(tri.tangent&0x40000000u)==0)return n;
 float4 maps=rayDetail.SampleLevel(wrapMap,float3(uv,layer),lod);
 float amount=kind==7?.088:kind==8?.24:.47;
 rough=clamp(rough+(maps.a-.502)*amount,.048,.978);
 pore=lerp(1.,maps.b,kind==2||kind==3?.78:.54);
 float3 T=decode(tri.tangent);
 float3 B=cross(decode(tri.normal),T)*((tri.tangent&0x80000000u)?-1:1);
 float2 slope=(maps.xy*2-1)*float((m.slice>>16)&255)/255.;
 float3 normal=normalize(n+slope.x*T+slope.y*B);
 return dot(normal,geo)>.16?normal:geo;
}
void basis(float3 n,out float3 t,out float3 b){
 t=normalize(cross(abs(n.y)<.96?float3(0,1,0):float3(1,0,0),n));b=cross(n,t);
}
float3 disk(float2 u,float3 n,float aperture){
 float3 t,b;basis(n,t,b);float si,co;sincos(u.y*6.2831853,si,co);
 return normalize(n+aperture*sqrt(u.x)*(co*t+si*b));
}
float3 hemisphere(float2 u,float3 n){
 float3 t,b;basis(n,t,b);float si,co;sincos(u.y*6.2831853,si,co);
 return n*sqrt(saturate(1-u.x))+sqrt(u.x)*(co*t+si*b);
}
float3 evalSky(float3 d){
 float3 zenith=ambientSnow.rgb*float3(.26,.68,1.38);
 float3 env=lerp(haze.rgb,zenith,pow(saturate(d.y+.02),.48));
 float l=saturate(dot(d,sunDisk.xyz));
 env+=directRain.rgb*(.18*pow(l,10.)+.66*pow(l,140.));
 float3 hdr=skyPhoto.SampleLevel(globe,skyUV(d,sunDisk.xyz,skyData),0).rgb;
 return daylightSky(d,sunDisk.xyz,skyData,haze.rgb,climate,haze.w,hdr,env);
}
// Only non-opaque geometry in the TLAS is a masked triangle. Ray flags do not
// force opaque for these queries: branches, mesh fences and nets have holes.
uint surfaceAt(uint descriptor,uint instance){
 // Shared BLAS descriptors for each teaching space come first, in
 // contiguous groups of eight. Surface indices are unique across rooms.
 return (descriptor&65535u)+((descriptor>>31)!=0?(instance&7u):0u);
}
bool covered(uint id,float2 bary,float dist){
 // The opacity maps are identical in all copies of a batch.
 Triangle11 t=attributes[id];Material11 m=surfaces[t.surface&65535u];
 float lod=clamp(log2(1+dist*.115),0.,3.25);
 float a=tiles.SampleLevel(wrapMap,float3(interpolateUV(t.uv,bary),(m.slice&255u)),lod).a;
 return a>((m.flags&2u)!=0?.17:.355);
}
// The tallest parapet is below +92 m. At low sun a tower behind the
// second street can shadow the campus well beyond the primary ray range.
float sunTravel(float y,float slope){
 return min(475.,max(1.,96.-y)/max(.001,slope));
}
bool blocked(float3 o,float3 d,float farZ,out bool actor){
 RayDesc ray={o,.0017,d,farZ};
 RayQuery<RAY_FLAG_SKIP_PROCEDURAL_PRIMITIVES | RAY_FLAG_ACCEPT_FIRST_HIT_AND_END_SEARCH> q;
 q.TraceRayInline(campus,0,0x0d,ray);
 while(q.Proceed()){
  if(covered(q.CandidateInstanceID()+q.CandidatePrimitiveIndex(),q.CandidateTriangleBarycentrics(),q.CandidateTriangleRayT()))
   q.CommitNonOpaqueTriangleHit();
 }
 bool hit=q.CommittedStatus()==COMMITTED_TRIANGLE_HIT;
 actor=hit&&q.CommittedInstanceID()>=ACTOR;
 return hit;
}
// Pick a panel with projected-solid-angle importance sampling. Only one
// shadow ray per primary point; collect visibility separately from sky AO.
float panelVisibility(float3 origin,float3 n,float3 offset,uint ix,uint f,out bool actor){
 float3 local=origin-offset;
 float sum=0;
 uint pick=0,seed=hash(ix+0xd041u+f*0x25d41u);
 [loop]for(uint k=0;k<14;k++){
  float3 l;
  float w=cardWeight(local,n,cards[k],l)*(k<11?2.28:1.37*climate.z);
  sum+=w;
  seed=seed*1664525u+1013904223u;
  if((seed>>8)*(1./16777216.)*sum<w)pick=k;
 }
 actor=false;
 if(sum<.0002)return 1;
 Rect11 r=cards[pick];
 float2 st=seq(ix+0x1154du,f)*2-1;
 float3 d=r.center.xyz-local+(pick<11?float3(st.x,0,st.y):float3(st.x,st.y,0))*r.extent.xyz*.985;
 float dist=length(d);
 if(dist<.044)return 1;
 return blocked(origin,d/dist,dist-.009,actor)?0:1;
}
// Reservoir sampling chooses one local ceiling cluster, weighted by the
// receiver's solid angle. A finite disk prevents point-light razor edges.
float venueVisibility(float3 origin,float3 n,float zone,uint ix,uint f,out bool actor){
 uint k=luminaireCell(origin),seed=hash(ix+0x99a82u+f*0x84321u);
 float sum=0;float4 pick=0;actor=false;
 [loop]for(uint i=0;i<8;i++){
  float4 q=venues[k+i];float3 l;
  float weight=luminaireWeight(origin,n,zone,q,l);
  seed=seed*1664525u+1013904223u;sum+=weight;
  if((seed>>8)*(1./16777216.)*sum<weight)pick=q;
 }
 if(sum<.001)return 1;
 float2 u=seq(ix+0xa4c2u,f)*2-1;
 float3 d=pick.xyz-origin;
 d.xz+=u*clamp(.16*sqrt(pick.w-zone*16.),.034,.29);
 float dist=length(d);
 if(dist<.061)return 1;
 return blocked(origin,d/dist,dist-.034,actor)?0:1;
}
// One importance-selected, finite-area shadow query for the local street
// luminaires. Sparse bins and upward-facing shields need no extra ray.
float airVisibility(float3 o,float3 n,uint ix,uint f,out bool actor,out bool tested){
 tested=false;
 uint first=airCell(o);
 float sum=0;float4 pick=0,shape=0;
 uint seed=hash(ix+0x19e8u+f*0xc421u);actor=false;
 [loop]for(uint i=0;i<AIR_SLOTS;i++){
  float4 q=venues[first+i];if(q.w==0)break;
  float3 l;float w=airWeight(o,n,q,l);sum+=w;
  seed=1664525u*seed+1013904223u;
  if((seed>>8)*(1./16777216.)*sum<w)pick=q;
 }
 uint2 span=siteSpan(o);
 [loop]for(uint k=0;k<span.y;k++){
  float4 q=venues[span.x+2*k],extent=venues[span.x+2*k+1];
  float3 l;float w=siteWeight(o,n,q,extent,l);sum+=w;
  seed=1664525u*seed+1013904223u;
  if((seed>>8)*(1./16777216.)*sum<w){pick=q;shape=extent;}
 }
 if(sum<.0006)return 1.;
 float3 d=pick.xyz-o;
 float2 xi=seq(ix+0x21fdau,f)*2-1;
 if(shape.x==0)d.xz+=xi*(pick.w>0?.118:.079);
 else if(shape.w==0||shape.w==3){
  // Target the emitting face, NOT the centre inside its own solid.
  d.y+=(shape.w==0?-1.:1.)*(shape.y+.003);
  d.xz+=xi*shape.xz*.64;
 }else{
  float3 dir=d/max(.0001,length(d));
  float3 safe=max(abs(dir),.0001);
  float3 edge=shape.xyz/safe;
  float entry=min(edge.x,min(edge.y,edge.z));
  d-=dir*entry;
  if(shape.w==2)d.y+=xi.y*shape.y*.46;
 }
 float dist=length(d);
 if(dist<.09)return 1.;
 tested=true;
 return blocked(o,d/dist,dist-.028,actor)?0:1;
}
// Rain reaches opaque surfaces through the same openings as the raster
// shelter pass. Include glazed roofs, exclude dynamic actors and branches.
// Start above the small joints and curbs ignored by the 12.5 cm roof map.
bool underCover(float3 p){
 RayDesc ray={p,.124,float3(0,1,0),max(.125,100.-p.y)};
 RayQuery<RAY_FLAG_FORCE_OPAQUE | RAY_FLAG_SKIP_PROCEDURAL_PRIMITIVES |
          RAY_FLAG_ACCEPT_FIRST_HIT_AND_END_SEARCH> q;
 q.TraceRayInline(campus,0,0x03,ray);q.Proceed();
 return q.CommittedStatus()==COMMITTED_TRIANGLE_HIT;
}
float unpackPanel(uint tag){return float(tag>>24)/255.;}
struct Hit11 {float t;uint id;float2 bary;uint instance;};
Hit11 closest(float3 o,float3 d,float farZ){
 RayDesc ray={o,.0017,d,farZ};
 RayQuery<RAY_FLAG_SKIP_PROCEDURAL_PRIMITIVES> q;
 q.TraceRayInline(campus,0,0x0d,ray);
 while(q.Proceed()){
  if(covered(q.CandidateInstanceID()+q.CandidatePrimitiveIndex(),q.CandidateTriangleBarycentrics(),q.CandidateTriangleRayT()))
   q.CommitNonOpaqueTriangleHit();
 }
 Hit11 h=(Hit11)0;h.t=farZ+1;
 if(q.CommittedStatus()==COMMITTED_TRIANGLE_HIT){
  h.t=q.CommittedRayT();h.id=q.CommittedInstanceID()+q.CommittedPrimitiveIndex();
  h.bary=q.CommittedTriangleBarycentrics();h.instance=q.CommittedInstanceIndex();
 }
 return h;
}
float3 hitRadiance(Hit11 hit,float3 origin,float3 dir,float footprint,bool shadowed){
 bool actor=hit.id>=ACTOR,room=false,leaf=false;
 float3 n,face,base,lm;float emit=0;float4 zone=0;float3 windowGlow=0;
 float3 p=origin+dir*hit.t;
 if(actor){
  Actor11 a=actorAttributes[hit.id-ACTOR];face=n=decode(a.normal);
  uint packed=a.material;
  float3 c=float3(packed&255,(packed>>8)&255,(packed>>16)&255)/255.;
  base=(packed&0x80000000u)?lerp(c/12.92,pow((c+.055)/1.055,2.4),step(.04045,c)):c*c;
  uint fabric=(packed>>24)&127;
  if(fabric){
   float3 tx=tiles.SampleLevel(wrapMap,float3(interpolateUV(a.uv,hit.bary),fabric),clamp(log2(max(1.,footprint*256.)),0.,4.)).rgb;
   base=fabric==surfaces[0].slice?surfaceTint(base,tx,surfaces[0].scan):base*tx;
  }
  room=grid.w>.5;
  lm=room?float3(.89,.345,.10):float3(.92,.78,0);
 }else{
  Triangle11 tr=attributes[hit.id];Material11 m=surfaces[surfaceAt(tr.surface,hit.instance)];
  face=decode(tr.normal);
  n=smoothField(tr,hit.bary);room=(m.flags&1048576u)!=0;leaf=(m.flags&1u)!=0;
  float2 uv=interpolateUV(tr.uv,hit.bary);
  float lod=clamp(log2(max(1.,footprint*256.)),0.,4.);
  float3 tx=tiles.SampleLevel(wrapMap,float3(uv,(m.slice&255u)),lod).rgb;
  base=surfaceTint(m.color.rgb,tx,m.scan)*(1.-.54*m.metal);
  uint kind=m.slice>>24;
  if(kind==14u||kind==15u){float r=m.color.w;chalkFace(base,r,p-m.bay.xyz,float(kind));}
  if(kind==11u||kind==12u)base=pavingColour(base,p.xz,kind,saturate(tx.g*m.scan.g*.5));
  if(footprint<.083){
   float micro,roughness=m.color.w;
   n=finishNormal(tr,m,hit.bary,uv,lod,decode(tr.normal),roughness,micro);
   base*=micro;
  }
  if(leaf)base=leafPigment(base);
  // A reflection must not show dry paving in the rain or bare ground
  // through a snow-covered courtyard. Test the actual secondary receiver,
  // not the pane, camera or primary receiver, for overhead shelter.
  [branch]if(!room&&directRain.w+ambientSnow.w>.001){
   float up=dot(face,dir)>0?-face.y:face.y;
   if(leaf)base=branchFrost(base,p.xz,up,ambientSnow.w);
   else if((m.flags&42u)==0&&up>.49){
    [branch]if(!underCover(p)){
     float wet,pond,ice;
     base=dampPigment(base,p.xz,m.flags,kind,float2(directRain.w,ambientSnow.w),
                      smoothstep(.49,.953,up),wet,pond,ice);
    }
   }
  }
  float2 st=chart(tr.light,hit.bary);
  if((m.flags&8388608u)!=0)base=apartments(base,tx,uv,st.y,n,-dir,haze.rgb,climate.z,directRain.rgb,windowGlow);
  if(st.x>0)lm=lightAtlas.SampleLevel(clampMap,st,0).rgb;
  else lm=room?float3(.91,.32,.09):float3(.92,.77,0);
  zone=m.bay;emit=clamp(emittedFlux(m.emission,m.flags,climate.z),0.,9.);
 }
 if(dot(n,dir)>0)n=-n;
 if(dot(face,dir)>0)face=-face;
 float nl=leaf?.14+.60*abs(dot(n,sunDisk.xyz)):saturate(dot(n,sunDisk.xyz));
 if(!leaf&&dot(face,sunDisk.xyz)<=0)nl=0;
 float vis=room?.0:.72;
 if(shadowed&&nl>.008&&directRain.x>.012){
  // Offset along the actual facet, not the bent normal. Leaves can be
  // back-lit, in which case the sun-facing side is the opposite side.
  float3 side=dot(face,sunDisk.xyz)>0?face:-face;
  bool body;vis=blocked(p+side*(.0024+.00003*hit.t),sunDisk.xyz,sunTravel(p.y,sunDisk.y),body)?0:1;
 }
 float3 fill=room?reflectedInterior(p,n,zone,lm,ambientSnow.rgb,climate.z):
           outsideIrradiance(n,lm.g,lm.r,ambientSnow.rgb,directRain.rgb,climate.z,haze.w);
 if(!room&&climate.z<.998){
  float3 ignored;
  fill+=airLight(p,n,n,.71,lm.r,1.,1.-climate.z,ignored);
 }
 float3 result=base*(fill+directRain.rgb*vis*nl*(room?.83:1.)+emit)+windowGlow;
 if(!room)result=lerp(result,haze.rgb,saturate((hit.t-12.)*(.0011+haze.w*.005)));
 return result;
}
[numthreads(8,8,1)]
void Trace(uint3 id:SV_DispatchThreadID){
 if(any(id.xy>=uint2(grid.xy)))return;
 uint ix=id.y*uint(grid.z)+id.x,f=uint(forwardFrame.w),quality=uint(eye.w);
 float2 uv=(float2(id.xy)+.5)/grid.xy-jitter.xy;
 float2 xy=uv*float2(2,-2)+float2(-1,1);
 float3 d=normalize(forwardFrame.xyz+rightX.xyz*xy.x/rightX.w+upY.xyz*xy.y/upY.w);
 RayDesc ray={eye.xyz,.034,d,165.};
 RayQuery<RAY_FLAG_FORCE_OPAQUE | RAY_FLAG_SKIP_PROCEDURAL_PRIMITIVES> q;
 // The camera sees the foremost pane or solid. Secondary sightlines pass
 // through panes to get filtered foliage, real architecture and the avatar.
 q.TraceRayInline(campus,0,0x03,ray);q.Proceed();
 Sample9 cur=(Sample9)0;cur.light=float4(1,1,500,0);
 if(q.CommittedStatus()!=COMMITTED_TRIANGLE_HIT){now[ix]=cur;return;}
 float dist=q.CommittedRayT(),z=dot(d,forwardFrame.xyz)*dist;
 float3 p=eye.xyz+d*dist;
 Triangle11 tri=attributes[q.CommittedInstanceID()+q.CommittedPrimitiveIndex()];
 tri.surface=surfaceAt(tri.surface,q.CommittedInstanceIndex());
 Material11 m=surfaces[tri.surface];
 uint flags=m.flags;
 float3 n=decode(tri.normal);cur.normal=tri.normal;
 if(dot(d,n)>0){n=-n;cur.normal=(~tri.normal)&0x3fffffffu;}
 float3 o=p+n*(.00195+.000042*dist);
 bool glass=(flags&8u)!=0,room=(flags&1048576u)!=0,mirror=(flags&2097152u)!=0;
 float panel=1;
 bool moving=false;cur.tag=tri.surface|(glass?PANE:0u);
 // Back-facing facets cannot receive direct light through an interpolated
 // shading normal, even when their neighbour sees the sun.
 float vis=0,ao=1;
 if(dot(n,sunDisk.xyz)>.001&&directRain.x>.012){
  uint count=(quality==3&&dist<42)?2u:1u;
  float light=0;
  [loop]for(uint s=0;s<count;s++){
   float3 l=disk(seq(ix+s*0x9e377u,f),sunDisk.xyz,sunDisk.w);
   bool dyn;light+=blocked(o,l,sunTravel(o.y,l.y),dyn)?0.:1.;moving=moving||dyn;
  }
  vis=light/count;
 }
 if(!glass&&dist<(quality==3?60.:quality==2?48.:32.)){
  float radius=room?1.23:1.78;
  bool gi=quality>1&&dist<(quality==3?45.:29.);
  if(gi&&!room&&climate.z<.97&&airBounds(o)){
   bool dyn,tested;panel=airVisibility(o,n,ix,f,dyn,tested);moving=moving||dyn;
   if(tested)cur.tag|=AIR_TESTED;
  }else if(gi&&m.bay.w>.5){
   bool dyn=false;
   if(m.bay.w==1){
    if(cards[0].center.w>0)panel=panelVisibility(o,n,m.bay.xyz,ix,f,dyn);
   }else panel=venueVisibility(o,n,m.bay.w,ix,f,dyn);
   moving=moving||dyn;
  }
  uint samples=quality==3?2u:1u;
  float sum=0;
  [loop]for(uint s=0;s<samples;s++){
   float3 dir=hemisphere(seq(ix+0x50123u+s*0x7f4a7u,f),n);
   bool shade=gi&&s==0;
   float farZ=shade?(room?7.5:5.4):radius;
   Hit11 h=closest(o,dir,farZ);
   sum+=1-.91*saturate(1-h.t/radius);
   moving=moving||h.id>=ACTOR;
   if(shade){
    // No hit is not a black wall. The baked hemisphere already covers
    // distant light; this layer adds only local colour transport.
    cur.tag|=DIFFUSE;
    if(h.t<=farZ){
     float3 li=hitRadiance(h,o,dir,.022+.041*h.t,quality>1);
     float luma=dot(li,float3(.2126,.7152,.0722));
     cur.bounce=li*min(1.,(room?1.42:1.15)/max(luma,.001))*(1-smoothstep(.4,farZ,h.t));
    }
   }
  }
  ao=sum/samples;
 }
 float range=quality==3?154.:quality==2?120.:89.;
 bool coat=directRain.w>.01&&!porousGround(flags,m.slice>>24);
 bool exposed=(coat||ambientSnow.w>.001)&&!room&&!glass&&dist<range&&n.y>.49&&(flags&35u)==0;
 [branch]if(exposed)exposed=!underCover(p);
 bool wet=coat&&exposed;
 float rough=m.color.w;float3 shading=n;
 if(!mirror&&dist<54.&&(m.metal>.13||rough<.625||glass||wet)){
  float2 b=q.CommittedTriangleBarycentrics();float micro;
  float lod=clamp(log2(max(1.,dist*256./(grid.y*upY.w))),0.,4.);
  shading=finishNormal(tri,m,b,interpolateUV(tri.uv,b),lod,n,rough,micro);
  if(dot(shading,d)>-.005)shading=n;
 }
 if((m.slice>>24)==14u||(m.slice>>24)==15u){
  float3 unused=0;chalkFace(unused,rough,p-m.bay.xyz,float(m.slice>>24));
 }
 if(wet){
  cur.tag|=WET_COAT;
  float film=directRain.w*smoothstep(.49,.953,n.y);
  float pond=filmBasin(p.xz)*film;
  rough=wetRoughness(rough,film,pond);
  shading=wetNormal(shading,n,p.xz,dist,priorForward.w,film,pond);
 }
 if(exposed&&ambientSnow.w>.001)
  rough=lerp(rough,.86,snowCover(p.xz,ambientSnow.w,smoothstep(.49,.953,n.y)));
 bool shiny=glass||mirror||wet||finishGloss(rough,m.metal,room&&n.y>.66)>.0001;
 if(shiny&&dist<range){
  float3 ideal=reflect(d,shading);
  if(dot(ideal,n)<.001)ideal=reflect(d,n);
  float spread=mirror?.0003:glass?min(.0024,.145*rough*rough):.62*rough*rough;
  float3 r=disk(seq(ix+0x87355u,f),ideal,spread);
  if(dot(r,n)<.0001)r=ideal;
  Hit11 h=closest(o,r,range);
  cur.tag|=GLOSS;moving=moving||h.id>=ACTOR;
  if(h.t<=range){
   float footprint=(dist+h.t)/(grid.y*upY.w)+h.t*spread*.14;
   cur.spec=hitRadiance(h,o,r,footprint,quality>1||glass||mirror);
  }else cur.spec=evalSky(r);
  if(!glass&&!mirror&&rough>.118){
   cur.tag|=BLURRED;
   // A rough lobe integrates a finite light source. A single stochastic
   // ray into a diffuser must not turn into a full-radiance white pixel.
   // The direct analytical panel lobe remains energy- and area-dependent.
   float y=dot(cur.spec,float3(.2126,.7152,.0722));
   float bound=lerp(7.25,room?1.42:2.65,smoothstep(.12,.36,rough));
   cur.spec*=min(1.,bound/max(.001,y));
  }
 }
 if(moving)cur.tag|=LIVE;
 cur.light=float4(vis,ao,z,1);
 if(priorEye.w>.5){
  float3 rel=p-priorEye.xyz;float priorZ=dot(priorForward.xyz,rel);
  float2 lastUV=.5+float2(.5,-.5)*float2(dot(priorRight.xyz,rel)*priorRight.w,dot(priorUp.xyz,rel)*priorUp.w)/max(.0001,priorZ)+jitter.zw;
  if(priorZ>.015&&all(lastUV>=0)&&all(lastUV<1)){
   uint2 pt=min(uint2(lastUV*grid.xy),uint2(grid.xy)-1);
   Sample9 h=history[pt.y*uint(grid.z)+pt.x];
   if(h.light.w>.5&&cur.tag==(h.tag&0x00ffffffu)&&!moving&&abs(h.light.z-priorZ)<.009+priorZ*.007&&dot(n,decode(h.normal))>.938){
    float count=min(quality==3?40.:quality==2?32.:16.,h.light.w+1);
    float w=1-rcp(count);
    cur.light.xy=lerp(cur.light.xy,h.light.xy,w);
    cur.bounce=lerp(cur.bounce,h.bounce,w);panel=lerp(panel,unpackPanel(h.tag),w);
    float motion=saturate(length((lastUV-uv-jitter.zw)*grid.xy)*.28);
    float specW=min(w,lerp(.965,glass||mirror?.13:.63,motion));
    cur.spec=lerp(cur.spec,h.spec,specW);cur.light.w=count;
   }
  }
 }
 cur.tag|=uint(panel*255.+.5)<<24;
 now[ix]=cur;
}
[numthreads(8,8,1)]
void Filter(uint3 id:SV_DispatchThreadID){
 if(any(id.xy>=uint2(grid.xy)))return;
 int2 u=int2(id.xy);uint stride=uint(grid.z);
 Sample9 c=now[id.y*stride+id.x];
 float2 light=c.light.xy;float3 spec=c.spec,bounce=c.bounce;
 float panel=unpackPanel(c.tag);
 float lw=1,aoWeight=1,sw=1,bw=1;float z=c.light.z;
 if(c.light.w>.5){
  float3 n=decode(c.normal);
  // Bilateral projection in metres *along the receiver normal*, not
  // along the camera. This preserves both oblique floors and silhouettes.
  float2 xy=((float2(u)+.5)/grid.xy-jitter.xy)*float2(2,-2)+float2(-1,1);
  float2 slope=float2(dot(n,rightX.xyz)/rightX.w,dot(n,upY.xyz)/upY.w);
  float facing=dot(n,forwardFrame.xyz)+dot(slope,xy);
  float2 grad=slope*float2(2,-2)/grid.xy;
  float falloff=.0075+.0039*z;
  float lum=dot(spec,float3(.27,.59,.14));
  bool blurred=(c.tag&BLURRED)!=0;
  float glossEdge=(c.tag&PANE)!=0?13.:blurred?.18:3.75;
  // Wider support for the low-frequency indirect and rough specular lobes.
  // Only immediate neighbours may contribute to the hard solar penumbra.
  const int2 offsets[16]={int2(-1,-1),int2(0,-1),int2(1,-1),int2(-1,0),
   int2(1,0),int2(-1,1),int2(0,1),int2(1,1),int2(-2,0),int2(0,-2),
   int2(2,0),int2(0,2),int2(-2,-2),int2(2,-2),int2(-2,2),int2(2,2)};
  uint taps=(c.tag&(DIFFUSE|BLURRED))!=0?16u:8u;
  [loop]for(uint k=0;k<taps;k++){
   int2 off=offsets[k],t=clamp(u+off,int2(0,0),int2(grid.xy)-1);

   Sample9 h=now[t.y*stride+t.x];
   float align=saturate(13.*(dot(n,decode(h.normal))-.915));
   float gap=abs((h.light.z-z)*facing+h.light.z*dot(grad,float2(t-u)));
   float w=saturate(1-gap/falloff)*align*(k>=12?.37:k>=8?.56:off.x*off.y==0?.91:.74);
   w*=((c.tag^h.tag)&(PANE|65535u))==0&&h.light.w>.5?1.:0.;
   if(k<8){light.x+=h.light.x*w;lw+=w;}
   light.y+=h.light.y*w;aoWeight+=w;
   float edge=exp2(-abs(dot(h.spec,float3(.27,.59,.14))-lum)*glossEdge);
   float ws=(h.tag&GLOSS)!=0&&((h.tag^c.tag)&WET_COAT)==0&&(k<8||blurred)?w*edge*((c.tag&PANE)!=0?.235:blurred?1.05:.69):0;
   spec+=h.spec*ws;sw+=ws;
   float wb=(h.tag&DIFFUSE)!=0?w*1.26:0;
   bounce+=h.bounce*wb;panel+=unpackPanel(h.tag)*wb;bw+=wb;
  }
 }
 output9[u]=float4(light/float2(lw,aoWeight),z,c.light.w>.5?rayEdgeCode(decode(c.normal),c.light.w):0.);
 // QA requires the actual secondary operation. A dry glossy hit or a
 // valid GI bounce without a local shadow query cannot pass as coverage.
 uint glossy=climate.x==3.?GLOSS|WET_COAT:GLOSS;
 uint diffuse=climate.x==2.?DIFFUSE|AIR_TESTED:DIFFUSE;
 output9[u+int2(stride,0)]=float4(spec/sw,(c.tag&glossy)==glossy?1.:0.);
 output9[u+int2(2*stride,0)]=float4(bounce/bw,(c.tag&diffuse)==diffuse?.001+panel/bw:0.);
}
