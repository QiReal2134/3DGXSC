// C++ InteriorGrid11 uses exactly the same origin, two-metre voxels and
// eight entries per bin. Zone / height gates prevent a cafeteria diffuser
// below the court or a washroom one storey up from shining through a slab.
StructuredBuffer<float4> venues : register(VENUE_REGISTER);
uint luminaireCell(float3 p){
 int3 c=clamp(int3((p+float3(80,6,80))*.5),0,int3(79,15,79));
 return (c.y*6400+c.z*80+c.x)*8;
}
float luminaireWeight(float3 p,float3 n,float zone,float4 q,out float3 l){
 float3 d=q.xyz-p;
 float flux=q.w-zone*16.;
 float reach=(zone==4||zone==10)?9.4:zone==7?6.:zone==5?5.8:4.22;
 float r2=dot(d,d);
 l=d*rsqrt(max(.00001,r2));
 float k=max(0.,l.y)*saturate(dot(n,l));
 float falloff=1-smoothstep(reach-.52,reach,d.y);
 falloff*=1-smoothstep((zone==4||zone==10)?76.:27.,(zone==4||zone==10)?150.:74.,r2);
 return (flux>0&&flux<4.)?min(.81,flux*k*falloff/(.49+r2)):0.;
}
float3 fixtureColour(float zone){
 if(zone==5)return float3(.929,1.01,1.078);
 if((zone==4||zone==10))return float3(1.,1.012,1.035);
 if(zone==3||zone==6)return float3(1.105,.932,.752);
 return float3(1.046,.978,.908);
}
float3 venueIrradiance(float3 p,float3 n,float3 r,float zone,float ao,float visibility,
                       float rough,out float3 glint){
 uint first=luminaireCell(p);
 float light=0,spec=0;
 float cone=.008+rough*rough*rough*rough;
 [loop]for(uint i=0;i<8;i++){
  float4 q=venues[first+i];float3 l;
  float w=luminaireWeight(p,n,zone,q,l);
  float nl=1-saturate(dot(r,l));
  spec+=w*min(10.,cone/((nl+cone)*(nl+cone)));
  light+=w;
 }
 float3 hue=fixtureColour(zone)*(.27+.73*visibility);
 glint=hue*min(2.4,spec)*(.15+.85*ao);
 return hue*(.29+.71*ao)*(light/(1+.61*light));
}

// Secondary hits use the same physical fixture index and classroom
// translation as the surface in the primary view. Do not recursively
// estimate visibility; the chart still supplies the local accessibility.
float3 reflectedInterior(float3 p,float3 n,float4 zone,float3 lm,float3 sky,float day){
 float3 v=roomIrradiance(n,lm,lm.r,sky,day),ignored;
 if(zone.w==1&&cards[0].center.w>0)
  v=bayIrradiance(p-zone.xyz,n,n,lm,lm.r,1.,sky,day,.77,ignored);
 else if(zone.w>1)
  v=v*.91+venueIrradiance(p,n,n,zone.w,lm.r,1.,.77,ignored);
 if(zone.w>.5)v+=floorReturn(n,lm.r,zone.w,day);
 return v;
}

// Open-air range in InteriorGrid11. Four-metre bins start immediately
// after the 80 x 16 x 80 x 8 indoor elements. Six measured candidates,
// no lamp positions in the shader or in a screen-space lighting decal.
static const uint AIR_SLOTS=6u;
bool airBounds(float3 p){
 return (p.y>-.58&&p.y<12.1&&all(abs(p.xz)<224.))||
        (p.y>-6.&&p.y<30.&&all(abs(p.xz)<96.));
}
// The sparse 3-D campus list follows both fixed tables. Each entry is
// (world centre, signed flux) + (actual half-extents, luminaire type).
uint2 siteSpan(float3 p){
 if(p.y<=-6.||p.y>=30.||any(abs(p.xz)>=96.))return 0;
 uint3 c=min(uint3((p+float3(96,6,96))*(1./3.)),uint3(63,11,63));
 uint header=819200u+112u*112u*AIR_SLOTS+(c.y*64u+c.z)*64u+c.x;
 return (uint2)venues[header].xy;
}
float siteWeight(float3 p,float3 n,float4 lamp,float4 shape,out float3 l){
 float3 v=lamp.xyz-p;
 float r2=max(.0001,dot(v,v));l=v*rsqrt(r2);
 float cone=1.;
 if(shape.w==0)cone=smoothstep(.015,.26,l.y)*(.42+.58*saturate(l.y));
 if(shape.w==1)cone=smoothstep(-.28,.44,l.y);
 if(shape.w==2)cone=.21+.79*(1.-abs(l.y)*.58);
 if(shape.w==3)cone=smoothstep(.016,.29,-l.y);
 if(shape.w==4)cone=.8-.43*abs(l.y);
 float rmax=shape.w==0?105.:shape.w==1?81.:42.25;
 float fade=saturate(1-r2/rmax);
 float nl=saturate(dot(n,l));
 return min(2.55,abs(lamp.w)*cone*nl*fade*fade/(.36+r2+.26*dot(shape.xyz,shape.xyz)));
}
uint airCell(float3 p){
 uint2 c=(uint2)clamp(floor((p.xz+224.)*.25),0.,111.);
 return 819200u+(c.y*112u+c.x)*AIR_SLOTS;
}
float airWeight(float3 p,float3 n,float4 lamp,out float3 l){
 float3 v=lamp.xyz-p;
 float r2=max(.0001,dot(v,v));l=v*rsqrt(r2);
 // An extended batwing luminaire: wide on the road, shielded above the
 // cut-off. The stadium lights have a narrower, more vertical throw.
 float c=saturate(l.y);
 float cone=lamp.w>0?(.86+.58*(1-c))*smoothstep(.15,.53,c):c;
 float falloff=(1-smoothstep(235.,444.,r2))*smoothstep(.045,.41,v.y);
 return p.y>-.58?min(1.56,abs(lamp.w)*cone*saturate(dot(n,l))*falloff/(.78+r2)):0.;
}
float3 airLight(float3 p,float3 n,float3 dir,float rough,float ao,
                float visibility,float night,out float3 sheen){
 sheen=0;
 if(night<.002||!airBounds(p))return 0;
 uint first=airCell(p);
 float3 energy=0;
 float width=.0021+.33*rough*rough*rough*rough;
 [loop]for(uint i=0;i<AIR_SLOTS;i++){
  float4 lamp=venues[first+i];if(lamp.w==0)break;
  float3 l;float w=airWeight(p,n,lamp,l);
  float3 c=w*(lamp.w>0?float3(1.081,.873,.652):float3(.943,.996,1.055));
  energy+=c;
  float t=1-saturate(dot(l,dir))+width;
  sheen+=c*min(31.,width/(t*t));
 }
 uint2 span=siteSpan(p);
 [loop]for(uint k=0;k<span.y;k++){
  float4 lamp=venues[span.x+2*k],shape=venues[span.x+2*k+1];
  float3 l;float w=siteWeight(p,n,lamp,shape,l);
  float3 c=w*(lamp.w>0?float3(1.154,.857,.598):float3(.815,1.004,1.117));
  energy+=c;
  float3 delta=lamp.xyz-p;
  float spread=width+min(.047,.155*dot(shape.xyz,shape.xyz)/(.19+dot(delta,delta)));
  float t=1-saturate(dot(l,dir))+spread;
  sheen+=c*min(19.,spread/(t*t));
 }
 float power=smoothstep(.03,.93,night)*(.17+.83*ao)*(.063+.937*visibility);
 sheen*=power;
 return energy*power;
}
