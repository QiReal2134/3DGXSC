
// GXSC 09 | scene-linear daylight, moving sun, surface weather and DXR visibility.
cbuffer View:register(b0) {
 float4 eyeRoom, rightX, upY, forwardTime;
 float4 sunTex, sunR, sunU;
 float4 extent, person, football, modes, probeCenter, mirrorPlane;
 float4 solar, ambient, haze, climate, activeRect, rayGrid, sunBasis, sunVertical, sunAxis;
}
cbuffer Surface:register(b1) {
 float4 baseRough, params, details;
}
struct Fiber {float4 pbr;float4 mode;};
cbuffer Wardrobe:register(b2){Fiber palette[25];}
Texture2D albedo:register(t0);
Texture2D normals:register(t1);
Texture2D illumination:register(t2);
Texture2D<float> shadowMap:register(t3);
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
Texture2D<float4> lights:register(t17);
Texture2D jerseyColor:register(t18);
Texture2D jerseyNormal:register(t19);
Texture2D jerseyRough:register(t20);
Texture2D twillColor:register(t21);
Texture2D twillNormal:register(t22);
Texture2D twillRough:register(t23);
SamplerState textile:register(s0);
SamplerState linearClamp:register(s1);
SamplerComparisonState sunSampler:register(s2);
struct Vert {float3 p:POSITION;float3 n:NORMAL;float2 uv:TEXCOORD0;float2 uv2:TEXCOORD1;};
struct Pxl {float4 coord:SV_POSITION;float3 p:TEXCOORD0;float3 n:TEXCOORD1;float2 uv:TEXCOORD2;float2 uvl:TEXCOORD3;float slice:SV_ClipDistance0;float3 tint:TEXCOORD4;nointerpolation uint slot:TEXCOORD5;};
struct Screen {float4 coord:SV_POSITION;float2 uv:TEXCOORD0;};
Screen flatVS(uint i:SV_VertexID) {
 Screen o; o.uv=float2((i<<1)&2,i&2);o.coord=float4(o.uv*float2(2,-2)+float2(-1,1),0,1);return o;
}
float3 sunSpace(float3 p){
 p-=float3(-2,6,-4);
 return float3(dot(sunBasis.xyz,p)*sunBasis.w,dot(sunVertical.xyz,p)*sunBasis.w,.5-dot(sunAxis.xyz,p)/490.);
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
 if(((uint)details.w&256)!=0)o.coord.z*=1.00013;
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
 return lerp(v*.25,1,smoothstep(.97,1,max(abs(q.x),abs(q.y))));
}
float2 rayUV(float2 screen){
 return clamp(screen*rayGrid.xy,.5,rayGrid.xy-.5)*float2(1./2176.,1./612.);
}
float3 hybridLight(float2 uv,float z){
 if(rayGrid.z<.5||z>160)return float3(1,1,0);
 float4 h=raySurface.SampleLevel(linearClamp,rayUV(uv),0);
 // Confidence vanishes at disocclusions, transparent pixels and depth jumps.
 float confidence=saturate(1-abs(h.z-z)/(.065+.028*z))*lerp(.65,1,h.w);
 return float3(h.xy,confidence);
}
float3 rayGloss(float2 uv,float3 fallback,float weight){
 if(weight<.003)return fallback;
 float3 r=raySurface.SampleLevel(linearClamp,rayUV(uv)+float2(.5,0),0).rgb;
 return lerp(fallback,r,weight*saturate(dot(r,float3(44.,46.,45.))));
}
float hash2(float2 v){float3 p=frac(v.xyx*float3(.1031,.103,.0973));p+=dot(p,p.yzx+33.33);return frac((p.x+p.y)*p.z);}
float noise(float2 p){
 float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);
 return lerp(lerp(hash2(i),hash2(i+float2(1,0)),f.x),lerp(hash2(i+float2(0,1)),hash2(i+1),f.x),f.y);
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
 c+=lerp(float3(1.,.92,.77),float3(1.5,.67,.23),warm)*(.22*pow(l,14)+1.13*pow(l,210)+12.5*smoothstep(.99984,.999945,l))*smoothstep(-.07,.065,sunTex.y)*(1-.996*storm);
 return c;
}
float4 skyPS(Screen s):SV_TARGET{
 float2 xy=s.uv*float2(2,-2)+float2(-1,1);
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
float3 reflectedSky(float3 r){
 float rise=sqrt(saturate(r.y));
 float3 top=ambient.rgb*float3(.32,.59,1.);
 return lerp(haze.rgb,top,rise)+solar.rgb*.51*pow(saturate(dot(r,sunTex.xyz)),64.);
}
float3 probeReflection(float3 r,float3 p,float rough){
 if(modes.y<.5) return lerp(float3(.22,.25,.26),reflectedSky(r),smoothstep(-.16,.07,r.y));
 float lod=rough*5.85;
 if(p.x>68 && abs(p.z-41)<31)return streetEnv.SampleLevel(linearClamp,r+.027*(p-float3(82,4.2,41)),lod).rgb;
 if(p.x>25 && p.z>19)return entranceEnv.SampleLevel(linearClamp,r+.025*(p-float3(49,5.3,41)),lod).rgb;
 if(p.x>2 && p.z< -12)return gardenEnv.SampleLevel(linearClamp,r+.028*(p-float3(32,4.2,-36)),lod).rgb;
 if(p.x>4)return schoolEnv.SampleLevel(linearClamp,r+.035*(p-float3(15,6,3)),lod).rgb;
 float3 o=(p-probeCenter.xyz);
 float3 q=r+o*lerp(.010,.024,saturate(r.y+.3));
 return surroundings.SampleLevel(linearClamp,q,rough*5.2).rgb;
}
float3 indirectReflection(float3 r,float3 p,float rough){
 float3 sampleRGB=probeReflection(r,p,rough);
 float3 colour=sampleRGB*lerp(ambient.rgb/float3(.36,.45,.60),float3(1.04,.96,.84),climate.w*.28);
 return lerp(colour,reflectedSky(r),.26*smoothstep(.16,.85,r.y));
}
float ripples(float2 p,float time){
 float2 id=floor(p),delta=frac(p)-.5;
 float phase=frac(hash2(id)+time*1.32);
 float d=length(delta+float2(hash2(id+3.),hash2(id-5.))*.36-.18);
 float r=d-phase*.54;
 return sin(r*82)*saturate(1-abs(r)*10)*(1-phase)*smoothstep(.5,.37,d);
}
float3 fixtureLight(float3 p,float3 n,float3 R,float wet){
 if(any(abs(p.xz)>=95.99)||p.y>=29.99||p.y< -5.99)return 0;
 int3 cell=int3((p.x+96.)*.5,(p.y+6.)/3.,(p.z+96.)*.5);
 int2 base=int2(cell.x*3,cell.y*96+cell.z);
 float energy=0;
 [unroll]for(int k=0;k<3;k++){
  float4 a=lights.Load(int3(base+int2(k,0),0));float3 d=a.xyz-p;
  float d2=dot(d,d);float3 l=d*rsqrt(max(.001,d2));
  float broad=.17+.83*saturate(dot(n,l));
  float spec=wet*1.56*pow(saturate(dot(R,l)),38.);
  float edge=saturate(1.-d2*.017);
  energy+=a.w*(broad+spec)*edge*edge*4.1/(.49+d2);
 }
 return min(energy,2.15)*float3(1.18,.78,.43);
}
float4 worldPS(Pxl i):SV_TARGET{
 uint flags=(uint)details.w;bool leaf=(flags&1)!=0,net=(flags&2)!=0,glass=(flags&8)!=0,water=(flags&32)!=0;
 bool city=(flags&2048)!=0,actor=(flags&524288)!=0,indoor=(flags&1048576)!=0||(actor&&eyeRoom.w>.5);
 float3 p=i.p,P=eyeRoom.xyz-p;float dist=length(P);float3 V=P/max(.001,dist),N=normalize(i.n);
 if(dot(N,V)<0) N=-N;
 float4 t=albedo.Sample(textile,i.uv);
 float3 baseColor=baseRough.rgb*t.rgb;
 if((flags&4)!=0){
  float f=noise(p.xz*.139)*.105+noise(p.xz*.59)*.061+noise(p.xz*4.09)*.052;
  if((flags&16384)!=0){
   baseColor=lerp(baseColor,float3(.088,.207,.081),.20)*float3(.699,.853,.97)*(.90+f);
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
  if(i.uvl.y< -1.5)return float4(baseColor*1.13,1);
 }
 if((flags&2097152)!=0){
  float3 Rw=reflect(-V,N);
  float2 suv=i.coord.xy*extent.zw;
  float3 rtW=hybridLight(suv,rcp(max(.00001,i.coord.w)));
  float3 silver=rayGloss(suv,indirectReflection(Rw,p,.02),rtW.z*.95)*float3(.90,.95,.97);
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
 float3 n0=N;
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
  float2 bump=normals.SampleGrad(textile,uv,du,dv).xy*2-1;
  if(water){
   float tt=forwardTime.w*.015;
   bump=(normals.SampleGrad(textile,uv+float2(tt,0),du,dv).xy+normals.SampleGrad(textile,uv.yx*1.34+float2(-tt*.85,tt*.35),du.yx,dv.yx).yx-1)*1.22;
  }
  N=cotangent(N,px,py,du,dv,bump*details.x);
 }
 float wet=0,ice=0,pond=0;
 // Weather only reaches visible upper surfaces; the top-down roof pass
 // uses actual architecture rather than the camera's indoor/outdoor label.
 if(!indoor&&!actor&&!city&&!water&&!glass&&n0.y>.49&&climate.x+climate.y>.001){
  float exposed=saturate((p.y+.18-roofHeight(p))*9.)*smoothstep(.49,.953,n0.y);
  float patches=noise(p.xz*.84)+.28*noise(p.xz*4.12);
  float road=(flags&4)!=0?.16:1.;
  wet=climate.x*exposed*road;
  ice=climate.y*exposed*smoothstep(.16,.56,patches+.26*climate.y);
  pond=smoothstep(.584,.904,patches)*wet;
  baseColor*=1.-.27*wet;
  rough=lerp(rough,.18,wet*(.53+.44*pond));
  if(pond>.03&&dist<27){
   float h=ripples(p.xz*1.45,forwardTime.w)+.49*ripples(p.xz*2.31+1.82,forwardTime.w);
   N=normalize(lerp(N,n0,.48*pond)+pond*float3(h*.069,0,h*.043));
  }
  float3 powder=float3(.81,.876,.935)*(.91+.105*noise(p.xz*16.));
  baseColor=lerp(baseColor,powder,ice*((flags&256)!=0?.38:.928));
  rough=lerp(rough,.86,ice);
 }
 float3 light;
 if(!actor && i.uvl.x>0) light=illumination.SampleLevel(linearClamp,i.uvl,0).rgb;
 else light=indoor?float3(.93,.32+.43*max(0,N.y),.115):float3(.96,.79,0);
  float aoRaw=saturate(light.r),ndv=saturate(dot(N,V));float3 R=reflect(-V,N);
  float3 L=sunTex.xyz;float nl=saturate(dot(N,L));
  float3 color=0;
  float2 screenUV=i.coord.xy*extent.zw;
  float3 rt=hybridLight(screenUV,rcp(max(.00001,i.coord.w)));
  if((flags&526371u)!=0||modes.x>.5)rt.z=0;
  float rtBoost=saturate(.80+.08*rayGrid.z);
  float ao=pow(aoRaw,indoor?1.32:1.22)*lerp(1.,max(.26,rt.y),.72*rt.z);
 float night=1.-climate.z;
 float shadow=city?1.:sunLight(p,n0,nl);
 // Raster alpha-cut vegetation and small bevels still cast shadows. The
 // traced finite sun disk resolves penumbra width and off-screen blockers.
 float vis=lerp(shadow,rt.x*(.72+.28*shadow),.90*rt.z);
 if(!city&&!actor&&person.w>.5)vis*=runnerVisibility(p);
 if(indoor){
  float g=light.g,b=light.b;
  float3 bounce=lerp(float3(.31,.325,.345),float3(.48,.445,.395),saturate(-N.y*.85+.3));
  float3 amb=bounce*(.22+.78*ao*ao)*lerp(.46,1.,climate.z)
    +lerp(float3(1.09,1.02,.925),float3(1.34,.95,.62),night)*g*(.82+.18*night)
    +ambient.rgb*float3(2.55,2.48,2.28)*b*1.22;
  // The same shot may show an indoor wall, an exterior and an open doorway.
  float daylight=vis*nl;
  amb+=solar.rgb*.62*daylight*(.45+.55*ao);
  amb+=float3(.028,.034,.046)*ao;
  if((flags&4194304)!=0){
   // Lower playground: soft light from the open west bays, in contrast
   // with the unshadowed terrace and the high, enclosed upper gym.
   float fx=dot(p.xz+float2(29,-25),float2(.935896824,-.352274233));
   float side=1-smoothstep(-26.3,-7.1,fx);
   amb*=.612+.253*side;
   amb+=float3(.08,.11,.15)*side*ao;
  }
  color=amb*baseColor*(.83+.17*ao);
  float3 toLamp=normalize(float3(.18,1,-.17)),toWindow=normalize(float3(-1,.31,.05));
  float3 f0=lerp(specular,baseColor,metal);
  color+=ao*(.11*sunGloss(N,toLamp,V,f0,max(rough,.42))*g+.23*sunGloss(N,toWindow,V,f0,max(rough,.36))*b);
  if((flags&128)!=0)color+=baseColor*float3(.235,.28,.32);
  if(glass){
   float3 Ng=normalize(N+float3(sin(p.x*1.7+p.y*2.3),cos(p.y*2.1-p.z*1.9),sin(p.z*1.8+p.x*1.5))*.0035);
   float ndvg=saturate(dot(Ng,V));
   float fres=pow5(1-ndvg);
   float F=lerp(.065,.88,fres);
   float3 envG=indirectReflection(reflect(-V,Ng),p,min(rough,.08));
   float3 reflG=rayGloss(screenUV,envG,rt.z*.95*rtBoost);
   float3 sunSp=sunGloss(Ng,L,V,float3(.05,.05,.05),max(rough,.06))*solar.rgb*vis*.9;
   if(modes.x<.5){
    float3 refr=refract(-V,Ng,1./1.52);
    float3 bend=refr+V;
    float2 shift=float2(dot(bend,rightX.xyz)*rightX.w,-dot(bend,upY.xyz)*upY.w)*clamp(.032/max(.5,dist),.001,.014);
    float2 baseUV=screenUV*activeRect.xy;
    float2 uvR=clamp(baseUV+shift*.94,activeRect.zw,activeRect.xy-activeRect.zw);
    float2 uvG=clamp(baseUV+shift,activeRect.zw,activeRect.xy-activeRect.zw);
    float2 uvB=clamp(baseUV+shift*1.06,activeRect.zw,activeRect.xy-activeRect.zw);
    float3 bg=float3(screenTex.SampleLevel(linearClamp,uvR,.25).r,screenTex.SampleLevel(linearClamp,uvG,.25).g,screenTex.SampleLevel(linearClamp,uvB,.25).b);
    float3 absorb=exp(-float3(.10,.05,.04)/max(.32,ndvg));
    color=bg*absorb*(1.-F)+reflG*float3(.88,.94,.99)*F+sunSp;
    alpha=1.;
   }else{
    color=lerp(color*.45,reflG*float3(.82,.91,.98),F)+sunSp;
    alpha=saturate(alpha+.34*fres);
   }
  }
  if(water&&modes.x<.5){
   float3 refrW=refract(-V,N,1./1.333);
   float3 bendW=refrW+V;
   float2 wShift=float2(dot(bendW,rightX.xyz)*rightX.w,-dot(bendW,upY.xyz)*upY.w)*clamp(.085/max(.6,dist),.003,.032);
   float2 wUV=clamp(screenUV*activeRect.xy+wShift,activeRect.zw,activeRect.xy-activeRect.zw);
   float3 under=screenTex.SampleLevel(linearClamp,wUV,.35).rgb;
   float3 aqua=exp(-float3(.48,.11,.08)/max(.28,ndv));
   color=lerp(under*aqua,float3(.028,.31,.39),.24);
   alpha=1.;
  }else if(water){alpha=.56;color=lerp(float3(.024,.286,.377),color,.3);}
  if(modes.w>.5 && modes.w<1.5 && modes.x<.5 && abs(p.y-sunU.w)<.058 && n0.y>.92 && (water||rough<.55||(flags&65536)!=0)){
   float2 st=i.coord.xy*extent.zw;
   float k=water?.049:.009;st+=k*float2(dot(N-n0,rightX.xyz),dot(N-n0,forwardTime.xyz));
   float3 refl=mirrorTex.SampleLevel(linearClamp,st,water?.45:rough*4.2+smoothstep(1,14,dist)*.75).rgb;
   if(water){
    float fr=.045+.84*pow5(1-ndv);
    alpha=1.;color=lerp(color,refl,saturate(fr));
   }else{
    float fr=(.055+.34*pow5(1-ndv))*saturate(1.55-rough*1.32);
    if(rough<.205)fr=.20+.46*pow5(1-ndv);
    color=lerp(color,refl,fr*ao);
   }
  }
 }else{
  float occ=vis;
  if(!city && !actor && football.w>.5 && p.y<football.y){
   float3 v=football.xyz-p;float3 cr=cross(v,sunTex.xyz);
   occ*=lerp(.12,1,smoothstep(.084,.121+length(v)*.009,length(cr)));
  }
  float skySeen=.14+.86*light.g;
  // Physical hemisphere fill: cool sky zenith above, warm sunlit ground bounce below.
  float3 groundBounce=lerp(ambient.rgb*float3(.68,.56,.44),solar.rgb*float3(.22,.19,.15)+ambient.rgb*float3(.72,.64,.52),climate.z*(1.-ambient.w));
  float3 skyTop=ambient.rgb*float3(.84,.96,1.18);
  float3 cloudLight=lerp(groundBounce,skyTop,saturate(N.y*.55+.52));
  float3 fill=cloudLight*(.34+.66*skySeen)*(.24+.76*ao);
  float3 sun=solar.rgb*float3(1.06,1.02,.96);
  if(city){fill=ambient.rgb*.82;sun*=.82;}
  if(leaf) {
    float frost=smoothstep(.045,.92,n0.y*.59+.47)*climate.y*smoothstep(.31,.77,noise(p.xz*1.72));
    baseColor=lerp(baseColor,float3(.80,.865,.90),frost*.76);
    float edge=saturate(.58+.42*N.y);float back=abs(dot(N,L));
    color=baseColor*(ambient.rgb*edge+sun*occ*(.24+.66*back))*(1+max(0,-dot(V,L))*.25);
  }else{
    float3 direct=sun*occ*(.98*nl+.02)*(.76+.24*ao);
    color=baseColor*(direct+fill);
    float3 f0=lerp(specular,baseColor,metal);
    color+=min(float3(3.2,3.2,3.2),sunGloss(N,L,V,f0,rough))*sun*occ;
    float3 env=0;
    [branch]if(glass || metal>.22 || rough<.35 || wet>.012)env=indirectReflection(R,p,rough);
    if(glass || metal>.22 || rough<.35){
     float3 refl=rayGloss(screenUV,env,rt.z*(glass?.96:.88)*rtBoost);
     float fres=pow5(1-ndv);
     if(glass){
      float3 Ng=normalize(N+float3(sin(p.x*1.7+p.y*2.3),cos(p.y*2.1-p.z*1.9),sin(p.z*1.8+p.x*1.5))*.0038);
      float ndvg=saturate(dot(Ng,V));
      float fg=pow5(1-ndvg);
      float3 tint=float3(.86,.93,.99);
      float3 sunSp=sunGloss(Ng,L,V,float3(.055,.055,.055),max(rough,.05))*sun*occ*1.1;
      if(!city && modes.x<.5){
       // Physical dielectric glass: Snell refraction + RGB dispersion + Beer-Lambert + DXR Fresnel reflection.
       float3 refr=refract(-V,Ng,1./1.52);
       float3 bend=refr+V;
       float2 shift=float2(dot(bend,rightX.xyz)*rightX.w,-dot(bend,upY.xyz)*upY.w)*clamp(.038/max(.6,dist),.0012,.015);
       float2 baseUV=screenUV*activeRect.xy;
       float2 uvR=clamp(baseUV+shift*.93,activeRect.zw,activeRect.xy-activeRect.zw);
       float2 uvG=clamp(baseUV+shift,activeRect.zw,activeRect.xy-activeRect.zw);
       float2 uvB=clamp(baseUV+shift*1.07,activeRect.zw,activeRect.xy-activeRect.zw);
       float3 bg=float3(screenTex.SampleLevel(linearClamp,uvR,.2).r,screenTex.SampleLevel(linearClamp,uvG,.2).g,screenTex.SampleLevel(linearClamp,uvB,.2).b);
       float3 absorb=exp(-float3(.14,.065,.048)/max(.28,ndvg));
       float F=lerp(.09,.92,fg);
       color=bg*absorb*(1.-F)+refl*tint*F+sunSp;
       alpha=1.;
      }else{
       float reflAmt=(.24+.58*fg)*(.55+.45*ao);
       color=lerp(color*.42,refl*tint,reflAmt)+sunSp;
      }
     }else if(metal>.22){
      color+=refl*(.10+.26*fres)*metal*ao;
     }else{
      float glossy=saturate(1.-rough*2.6);
      color=lerp(color,refl,(.06+.26*fres)*glossy*ao);
     }
    }
    if((flags&32768)!=0)color+=baseColor*ambient.rgb*.72*saturate(-N.y);
    if(wet>.012){
     float fr=pow5(1.-ndv);

     float3 reflected=rayGloss(screenUV+float2(N.x,N.z)*.007,env,rt.z*.89);
     color=lerp(color,reflected,saturate((.062+.29*fr)*wet+(.17+.31*fr)*pond));
    }
    if(glass&&night>.002){
     float windowOn=step(.54,hash2(floor(float2((p.x+p.z)*.305,p.y*.25))));
     color+=float3(.87,.568,.288)*night*(.033+.32*windowOn)*(city?1.:.44);
    }
    if(night>.02&&!city){
     // A low, broad wash along the occupied walkways, with the windows
     // and emissive lamps themselves handled at their mesh positions.
     float path=exp(-abs(p.y-.27)*.55)*(.5+.5*saturate(N.y));
     float lit=exp(-abs(p.x-48.)*.106)+exp(-abs(p.z-41.)*.159)+exp(-abs(p.z+32.)*.112);
     color+=baseColor*float3(.135,.093,.058)*night*path*min(lit,1.);
     color+=(baseColor+.035)*fixtureLight(p,N,R,wet)*night*(.35+.65*ao);
    }
  }
  float optical=max(0,dist-lerp(12.,3.,ambient.w))*( (city?.00225:.00143)+climate.x*.0058+climate.y*.0094);
  optical*=1-.48*smoothstep(21,96,eyeRoom.y);
  float fog=1-exp(-pow(max(0.,optical),1.37));
  color=lerp(color,haze.rgb,min(.93,fog));
 }
 if(indoor&&modes.w<.5&&n0.y>.67&&rough<.62&&rt.z>.02){
  float fr=(.06+.30*pow5(1-ndv))*saturate(1.66-rough*1.72);
  float3 reflectLight=rayGloss(screenUV,color,rt.z*rtBoost);
  color=lerp(color,reflectLight,fr*ao);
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
 float glow=emission;
 if(!indoor&&(flags&16)!=0&&(flags&131072)==0){
  glow=lerp(glow*(emission>1.35?.18:.71),max(.17,glow*1.92),night);
  color+=float3(.555,.31,.148)*night*saturate(emission*1.92);
 }
 color+=baseColor*glow;
 return float4(max(0,color),alpha);
}
// For mirror bounces and static probes, keep the same material albedo and
// light atlas but do not evaluate second-order glossy rays, rain, or SSAO.
float4 bouncePS(Pxl i):SV_TARGET {
 uint flags=(uint)details.w;
 bool interior=(flags&1048576)!=0;
 float4 t=albedo.Sample(textile,i.uv);
 if((flags&3)!=0)clip(t.a-((flags&1)!=0?.38:.04));
 bool actor=(flags&524288)!=0;
 float3 base=actor?(i.slot<25u?i.tint:float3(i.uv,i.uvl.x)):t.rgb*baseRough.rgb;
 float3 n=normalize(i.n);float3 rel=eyeRoom.xyz-i.p;
 if(dot(n,rel)<0)n=-n;
 float3 l=(!actor&&i.uvl.x>0)?illumination.SampleLevel(linearClamp,i.uvl,0).rgb:float3(.91,.65,.08);
 float3 sunPoint=sunSpace(i.p+n*.046+sunAxis.xyz*.026);
 float vis=shadowMap.SampleCmpLevelZero(sunSampler,.5+sunPoint.xy*float2(.5,-.5),sunPoint.z);
 float nl=saturate(dot(n,sunTex.xyz));
 float3 fill=ambient.rgb*(.37+.63*l.g)*(.53+.47*l.r);
 if(interior||(actor&&eyeRoom.w>.5))fill=(.245+.16*climate.z)*l.r+float3(1.05,.976,.898)*l.g*.79+ambient.rgb*l.b*2.1;
 float3 c=base*(fill+solar.rgb*vis*nl*(interior?.51:1.)+params.w);
 float alpha=params.y;
 if((flags&8)!=0){c+=haze.rgb*.079;alpha=saturate(alpha+.09);}
 if((flags&2)!=0)alpha*=t.a;
 if(!interior)c=lerp(c,haze.rgb,saturate((length(rel)-18.)*(.001+ambient.w*.004)));
 return float4(max(c,0),alpha);
}
float3 tone(float3 x){
 // Calibrated ACES Filmic tonemapper for realistic architectural contrast and highlight rolloff.
 x=max(x*.92-.002,0);
 return saturate((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14));
}
// Reconstruct local view-space positions before tonemapping; a small band of
// contact darkening joins fine unbaked props to furniture, flooring and walls.
float depthPos(int2 pt){
 return .034/max(.000002,linearDepthSource.Load(clamp(pt,int2(0,0),int2(extent.xy)-1),0));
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
 float a=hash2(v.coord.xy)*6.28318;float2 d=float2(cos(a),sin(a));float total=0;
 [unroll] for(int k=0;k<10;k++){
  float u=(k+.8)/10;int2 q=pos+int2(round(d*(1+rp*u*u)));
  float3 x=eyePos(q,depthPos(q))-p;
  float dist=max(.0015,length(x));
  float cs=max(0,(dot(n,x)-min(.012,.0021*z+.0006))/dist-.066);
  total+=cs*saturate(1-dist*dist/(size*size));
  d=float2(-.737369*d.x-.67549*d.y,.67549*d.x-.737369*d.y);
 }
 float loss=min(.49,total*(rayGrid.z>.5?.092:.146))*(1-smoothstep(18,33,z));
 return float2(1-loss,z);
}
float contact(float2 uv){
 float cur=depthPos(int2(uv*extent.xy));if(cur>=33)return 1;
 float2 pixelCoord=uv*ceil(extent.xy*.5)-.5;float2 t=frac(pixelCoord);
 int2 base=(int2)floor(pixelCoord);float sum=0,w=.0001;
 [unroll]for(int b=0;b<2;b++)[unroll]for(int a=0;a<2;a++){
  float2 v=contactTexture.Load(int3(clamp(base+int2(a,b),int2(0,0),int2(ceil(extent.xy*.5))-1),0));
  float weight=(a==0?1-t.x:t.x)*(b==0?1-t.y:t.y);
  weight*=saturate(1-abs(v.y-cur)/(.045+cur*.041));
  sum+=weight*(1-v.x);w+=weight;
 }
 return 1-sum/w;
}
float4 finishPS(Screen s):SV_TARGET{
 float2 uv=s.uv,st=uv*activeRect.xy;
 float2 upper=activeRect.xy-activeRect.zw*.5;st=min(st,upper);
 float3 c=screenTex.SampleLevel(linearClamp,st,0).rgb;
 float2 a=activeRect.zw*1.05;
 float3 m=(screenTex.SampleLevel(linearClamp,min(upper,st+float2(a.x,0)),0).rgb+screenTex.SampleLevel(linearClamp,st-float2(a.x,0),0).rgb+
   screenTex.SampleLevel(linearClamp,min(upper,st+float2(0,a.y)),0).rgb+screenTex.SampleLevel(linearClamp,st-float2(0,a.y),0).rgb)*.25;
 c+=clamp((c-m)*(.115+.42*(1-activeRect.x)),-.026,.042);
 if(modes.z>.5)c*=contact(uv);
 float3 glow=screenTex.SampleLevel(linearClamp,min(st,upper-9.*activeRect.zw),3.16).rgb*.58+screenTex.SampleLevel(linearClamp,min(st,upper-34.*activeRect.zw),5.16).rgb*.42;
 c+=max(glow-lerp(.58,.99,climate.z),0)*lerp(.135,.068,climate.z);
 float2 xy=uv-.5;c*=(1.035)-.24*dot(xy,xy);
 c=tone(c);
 c=lerp(dot(c,float3(.2126,.7152,.0722)).xxx,c,1.043);
 c=saturate(1.055*pow(max(c,0),1./2.4)-.055);
 c+=(hash2(s.coord.xy)-.5)*.003;
 float4 ui=overlayTex.SampleLevel(linearClamp,uv,0);
 return float4(c*(1-ui.a)+ui.rgb,1);
}

// Finite, world-anchored precipitation. SV_VertexID generates billboards;
// no CPU particle uploads, no rain pasted over walls or indoor ceilings.
struct Drop9 { float4 coord:SV_POSITION; centroid float2 q:TEXCOORD0; float2 a:TEXCOORD1; };
float particleRand(uint h){
 h^=h>>16;h*=0x7feb352d;h^=h>>15;h*=0x846ca68b;h^=h>>16;return (h&0x00ffffff)/16777216.;
}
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
 if(alpha<.005)v.coord=float4(-2,-2,0,1);
 v.a=float2(saturate(alpha),snow);v.q=q;return v;
}
float4 weatherPS(Drop9 d):SV_TARGET{
 float snow=d.a.y,r=dot(d.q,d.q);
 float shape=lerp((1.-abs(d.q.x))*(1.-d.q.y*d.q.y),1.-smoothstep(.08,1.,r),snow);
 float3 c=lerp(float3(.655,.805,.985),float3(1.48,1.62,1.81),snow)*(.45+.63*climate.z);
 return float4(c,saturate(d.a.x*max(0,shape)));
}
