// Deterministic sub-centimetre details. No camera-facing grass cards: each
// blade has a different world-space bend, soft colour gradient and root.
struct Seed11 {float3 p;uint pigment;};
StructuredBuffer<Seed11> roots:register(t28);
cbuffer RootCell11:register(b4){uint seedOffset;};
struct Blade11 {float4 coord:SV_POSITION;float3 p:TEXCOORD0;float3 tint:COLOR0;};
Blade11 bladesVS(uint id:SV_VertexID,uint layer:SV_InstanceID){
 Blade11 o;
 uint tuft=seedOffset+id/27,blade=(id%27)/3,k=id%3;
 Seed11 root=roots[tuft];uint seed=tuft*3019+blade*509+layer*71339;
 float f=particleRand(seed+72),g=particleRand(seed+639),v=particleRand(seed+311);
 float si,co;sincos(f*6.283185,si,co);
 float3 axis=float3(co,0,si);
 bool pitch=((root.pigment>>24)&1)!=0;
 float margin=(root.pigment>>25)*(1./127.);
 float dist=length(eyeRoom.xyz-root.p);
 float fade=(1-smoothstep(pitch?3.:6.5,pitch?7.6:12.6,dist))*(1-smoothstep(.18,.91,climate.y));
 if(layer>0)fade*=1-smoothstep(1.04+g*.55,3.26,dist);
 float h=(pitch?.008+.011*v:.021+.045*v)*fade;
 float width=(pitch?.00142:.00207)*(.76+.51*g)*fade;
 // Uniformly spread the pile inside each root footprint. Using the
 // blade's own bend angle for placement produces visible radial stars.
 float r=particleRand(seed+241),sn,cs;
 sincos(particleRand(seed+385)*6.283185,sn,cs);
 float3 p=root.p+float3(cs,0,sn)*(sqrt(r)*(pitch?.0585:.0624));
 if(k==2){
  p+=h*(float3(0,1,0)+axis*(.093+.68*g));
  p.x+=h*(pitch?.025:.12)*sin(dot(root.p.xz,float2(.865,.526))+forwardTime.w*1.54);
 }else p+=float3(-si,0,co)*((k==0?1:-1)*width)-float3(0,.0018,0);
 // Stay inside the conservative horizontal clearance at every wind phase.
 p.xz=lerp(root.p.xz,p.xz,margin);
 float3 q=p-eyeRoom.xyz;
 o.coord=float4(dot(q,rightX.xyz)*rightX.w,dot(q,upY.xyz)*upY.w,.034,dot(q,forwardTime.xyz));
 o.coord.xy+=film.xy*float2(2,-2)*o.coord.w;
 if(fade<.01)o.coord=float4(-2,-2,0,1);
 float3 pigment=float3(root.pigment&255,(root.pigment>>8)&255,(root.pigment>>16)&255)/255.;
 float3 tip=lerp(float3(.69,.80,.64),float3(1.23,1.07,.79),v);
 float3 tint=pigment*pigment;
 if(pitch)tint=lerp(tint,float3(.138,.224,.071),.41);
 o.tint=tint*tip*(k==2?1.38:.49)*(.77+.41*g);
 o.p=p;return o;
}
[earlydepthstencil]
float4 bladesPS(Blade11 i):SV_TARGET{
 if(rayGrid.w>.5)return float4(0,0,0,1);
 float3 up=float3(0,1,0);
 float shadow=sunLight(i.p,up,saturate(sunTex.y));
 if(person.w>.5)shadow*=runnerVisibility(i.p);
 float contact=1;
 if(football.w>.5&&i.p.y<football.y){
  float3 r=football.xyz-i.p;
  shadow*=smoothstep(.089,.125+length(r)*.006,length(cross(r,sunTex.xyz)));
  contact=1-.59*exp(-71*dot(r.xz,r.xz)-6*abs(r.y-.11));
 }
 float3 diffuse=ambient.rgb*.77*contact+solar.rgb*saturate(sunTex.y)*shadow*.91;
 return float4(i.tint*diffuse*(1-.23*climate.x),1);
}
