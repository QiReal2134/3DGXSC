// All frequencies are in metres. Use the same random field in the
// forward, probe and ray stages; camera jitter must not move a wet edge.
float hash2(float2 v){
 float3 p=frac(v.xyx*float3(.1031,.103,.0973));
 p+=dot(p,p.yzx+33.33);return frac((p.x+p.y)*p.z);
}
float noise(float2 p){
 float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);
 return lerp(lerp(hash2(i),hash2(i+float2(1,0)),f.x),
             lerp(hash2(i+float2(0,1)),hash2(i+1),f.x),f.y);
}
// A wiped writing surface retains broad strokes, interrupted by finer
// streaks of chalk. The powder settles into the actual pen tray edge.
void chalkFace(inout float3 c,inout float rough,float3 p,float kind){
 float2 uv=p.zy;
 float trail=uv.y+.044*sin(uv.x*3.7)+.013*sin(uv.x*8.3+uv.y*6.4);
 float broad=noise(float2(uv.x*1.84,trail*7.25));
 float drag=noise(float2(uv.x*3.5,trail*92.));
 float dust=saturate((.71*broad+.29*drag-.327)*1.36);
 float bottom=1.-smoothstep(.0,.078,uv.y-(kind==14?6.505:6.533));
 c+=float3(.73,.808,.773)*(.021*dust*dust+.019*bottom*drag)*(kind==14?1.:.53);
 rough=clamp(rough+.091*(dust-.17)+.034*drag,.23,.689);
}
// Keep the photographed grit at the material UV scale, with broader
// oxidation, sealed patches and a finer textured binder in between.
// Paint loses pigment over the same grit, without punching holes in Z.
float3 pavingColour(float3 c,float2 pos,float kind,float grain){
 float2 r=float2(dot(pos,float2(.864,.5035)),dot(pos,float2(-.5035,.864)));
 float broad=noise(r*.233+6.2), medium=noise(pos*1.87+.93);
 float wear=noise(r*7.27+.29);
 float exposed=smoothstep(.37,.8,.52*broad+.28*medium+.2*wear);
 float patina=.83+.23*broad+.136*(medium-.5)+.098*(wear-.5);
 if(kind==12.){
  float worn=saturate(.14*exposed+.65*smoothstep(.67,.91,.59*wear+.41*medium));
  return lerp(c,float3(.119,.128,.133),worn)*(.965+.061*grain);
 }
 return c*patina*lerp(float3(.899,.932,.97),float3(1.16,1.12,1.035),exposed);
}
float filmBasin(float2 xz){
 float2 r=float2(dot(xz,float2(.64,.768375)),dot(xz,float2(-.768375,.64)));
 float v=.51*noise(xz*.601)+.294*noise(r*1.43+2.7)+.147*noise(r*4.66)+.049*noise(xz*15.14);
 return smoothstep(.493,.681,v);
}
// Separate white field paint is still a bed of fibres. Unlike the running
// track it cannot support a smooth water film, including in a ray hit.
bool porousGround(uint flags,uint kind){return (flags&4u)!=0||kind==13u;}
float snowCover(float2 xz,float amount,float exposed){
 float patches=noise(xz*.84)+.28*noise(xz*4.12);
 return amount*exposed*smoothstep(.16,.56,patches+.26*amount);
}
float3 branchFrost(float3 c,float2 xz,float up,float snow){
 float frost=smoothstep(.045,.92,up*.59+.47)*snow*smoothstep(.31,.77,noise(xz*1.72));
 return lerp(c,float3(.80,.865,.90),frost*.76);
}
// Resolve pigment once in world space, for primary, planar, environment
// and DXR secondary hits alike. Return the same film/ice to the BRDF.
float3 dampPigment(float3 c,float2 xz,uint flags,uint kind,float2 weather,float exposed,
                   out float wet,out float pond,out float ice){
 bool absorbs=porousGround(flags,kind);
 float rain=weather.x*exposed;
 wet=absorbs?0.:rain;pond=ice=0;
 if(absorbs)c*=1.-.109*rain;
 if(wet>.001){
  pond=filmBasin(xz)*wet;
  c*=1.-(.28+.078*pond)*wet;
 }
 if(weather.y>.001){
  ice=snowCover(xz,weather.y,exposed);
  float3 powder=float3(.81,.876,.935)*(.91+.105*noise(xz*16.));
  c=lerp(c,powder,ice*((flags&256u)!=0?.38:.928));
 }
 return c;
}
float2 dropRings(float2 xy,float time){
 float2 cell=floor(xy),v=frac(xy)-.5;
 float2 offset=float2(hash2(cell+3.),hash2(cell-5.))-.5;
 float2 delta=v+.29*offset;
 float radius=length(delta);
 float phase=frac(hash2(cell)+time*1.32);
 float d=radius-phase*.44;
 float slope=sin(d*85.)*saturate(1-abs(d)*11.)*(1-phase)*(1-smoothstep(.265,.35,radius));
 return delta*(slope/max(.002,radius));
}
float wetRoughness(float rough,float wet,float pond){
 // Porous plateaus diffuse reflections even when darkened by water;
 // only depressions fill to a level, specular air/water boundary.
 float coat=lerp(.19+.23*rough,.082,pond);
 return lerp(rough,min(rough,coat),wet);
}
float3 wetNormal(float3 micro,float3 face,float2 xz,float dist,float t,float wet,float pond){
 float2 slope=0;
 [branch]if(pond>.013&&dist<26.){
  slope=dropRings(xz*1.63,t)+.63*dropRings(xz*2.43+1.82,t+.41);
  slope*=.104*pond*(1-smoothstep(10.,26.,dist));
 }
 float level=wet*(.16+.81*pond);
 return normalize(lerp(micro,face,level)+float3(slope.x,0,slope.y));
}
