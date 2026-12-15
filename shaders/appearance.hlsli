#include "weathering.hlsli"
// Common scene-linear appearance for raster, planar bounces and DXR.
// The photos contain the material pattern, not the authored pigment. Remove
// the mean in linear light; keep variation and a measured amount of chroma.
float3 surfaceTint(float3 pigment,float3 texel,float4 scan){
 if(scan.w<=0)return pigment*texel;
 float3 ratio=texel*scan.xyz;
 float l=dot(ratio,float3(.27,.59,.14));
 ratio=lerp(l.xxx,ratio,.43);
 return pigment*max(.055,1+clamp(ratio-1,-.987,1.72)*scan.w);
}
float2 skyUV(float3 dir,float3 sun,float4 calibration){
 float phi=atan2(dir.z*sun.x-dir.x*sun.z,dot(dir.xz,sun.xz)+1.e-9);
 float h=asin(saturate(dir.y))*.6366197724;
 float solarHeight=clamp(asin(saturate(sun.y))*.6366197724,.175,.91);
 // Piecewise, horizon-preserving fit. Near sunrise the analytic sky fades
 // in; never move the horizon or reveal the captured photographer's ground.
 float src=h<solarHeight ? h*calibration.y/solarHeight :
       calibration.y+(1-calibration.y)*(h-solarHeight)/(1-solarHeight);
 return float2(calibration.x+phi*.1591549431,1-src);
}
float3 daylightSky(float3 dir,float3 sun,float4 skyData,float3 fog,float4 weather,
                   float cloud,float3 panorama,float3 procedural){
 float day=weather.z,warm=weather.w;
 float3 radiance=panorama*skyData.z;
 float gray=dot(radiance,float3(.2126,.7152,.0722));
 float3 hazy=lerp(float3(.32,.41,.55),float3(.95,1.025,1.10),saturate(gray*.51));
 radiance=lerp(radiance,hazy,saturate(cloud*1.10));
 radiance=lerp(radiance,fog,1-smoothstep(-.018,.085,dir.y));
 float blend=skyData.w*smoothstep(.055,.41,sun.y)*day*(1-.43*warm);
 return lerp(procedural,radiance,blend);
}
// Octahedral face normal + one history bit. 1..2048 are *exact* FP16
// integers; 0 is a miss. This stops a floor reflection bleeding onto a rail
// or a sunlit reveal lighting a wall at nearly the same camera distance.
float rayEdgeCode(float3 n,float history){
 float2 v=n.xy/(abs(n.x)+abs(n.y)+abs(n.z));
 if(n.z<0)v=(1-abs(v.yx))*lerp(-1.,1.,step(0.,v));
 float2 code=round(saturate(.5+.5*v)*31.);
 return 1+code.x+32*code.y+(history>1.5?1024:0);
}
float3 rayEdgeNormal(float value){
 uint code=(uint)max(0.,value-1.);
 float2 v=float2(code&31u,(code>>5)&31u)*(2./31.)-1.;
 float3 n=float3(v,1.-abs(v.x)-abs(v.y));
 n.xy-=lerp(-1.,1.,step(0.,n.xy))*saturate(-n.z);
 return normalize(n);
}
// Visibility charts encode near-field occlusion, ceiling light and window
// solid angle for interiors; outside, G is open sky and B is unused.
float3 roomIrradiance(float3 n,float3 lm,float ao,float3 skylight,float day){
 float3 bounce=lerp(float3(.111,.119,.134),float3(.196,.177,.154),saturate(.35-.65*n.y));
 float3 lamps=lerp(float3(1.13,.875,.634),float3(.856,.823,.787),day);
 float3 indirect=bounce*(.26+.74*ao)*(.74+.26*day);
 float3 windowLight=skylight*float3(2.58,2.59,2.53)*lm.b;
 return indirect+(lamps*lm.g+windowLight)*(.52+.48*ao);
}
float3 outsideIrradiance(float3 n,float skyAccess,float ao,float3 ambientValue,
                         float3 sunlight,float day,float cloud){
 float3 ground=ambientValue*float3(.47,.397,.322)+sunlight*float3(.086,.071,.048)*day*(1-cloud);
 float3 upper=ambientValue*float3(.98,1.0,1.025);
 float3 hemi=lerp(ground,upper,saturate(n.y*.48+.52));
 return hemi*(.23+.77*skyAccess)*(.19+.81*ao);
}
// The original 12.4 m city chart contains 4 x 4 apartments. Classify panes
// by their actual dark, blue-grey texel rather than painting a checkerboard
// across the whole building. Keep mullions, rails and air units intact.
float roomHash11(float2 cell){
 float3 p=frac(cell.xyx*float3(.1031,.11369,.13787));
 p+=dot(p,p.yzx+19.19);return frac((p.x+p.y)*p.z);
}
float3 apartments(float3 base,float3 texel,float2 uv,float elevation,float3 n,float3 view,
                  float3 haze,float day,float3 lit,out float3 added){
 // Window charts have a unique, constant elevation ID in the spare
 // light UV and integer bay boundaries, including rotated façades.
 float l=dot(texel,float3(.264,.61,.126));
 float pane=(1-smoothstep(.138,.35,l))*smoothstep(-.022,.034,texel.b-texel.r);
 pane*=1-smoothstep(.16,.75,abs(n.y));
 float2 tangent=float2(n.z,-n.x);
 float2 aperture=frac(uv*4);
 float2 cell=floor(uv*4)+round(max(0,elevation)*1024.)*float2(7.,3.);
 float a=roomHash11(cell),b=roomHash11(cell+3.19),c=roomHash11(cell-7.21);
 float nv=max(.18,abs(dot(n,view)));
 float2 axis=float2(dot(tangent,view.xz),-view.y);
 // A recessed jamb and a second layer of curtains, projected along the
 // viewing ray. Keep the source railings and concrete spandrels on top.
 float2 inside=aperture-axis*(.114/nv);
 float2 edge=min(inside,1.-inside);
 float reveal=smoothstep(.025,.104,min(edge.x,edge.y));
 float2 room=aperture-axis*((.14+.23*c)/nv);
 float draw=smoothstep(.34,.74,b)*(.15+.79*c);
 float drape=1-smoothstep(draw-.025,draw+.025,abs(room.x-.5)*2.);
 drape=lerp(0.,1.-drape,smoothstep(.21,.69,b));
 float sideLight=.76+.24*smoothstep(.09,.7,room.y);
 float3 shade=lerp(float3(.54,.713,.845),float3(1.18,1.047,.84),b);
 float3 lining=lerp(float3(.085,.108,.127),float3(.312,.268,.204),c);
 float fres=pow(1-saturate(nv),5.);
 // Let individual bays carry independent shades; retain the original
 // mullions and sills. A closed blind is lit by the room, not the sun.
 float blinds=roomHash11(cell+float2(31.1,84.7));
 float tilt=smoothstep(.14,.38,blinds)*(1.-smoothstep(.39,.52,blinds));
 float bottom=.15+.61*c;
 float blind=tilt*(1-smoothstep(bottom-.035,bottom+.035,inside.y));
 float3 roomBase=base*shade*(.143+1.02*a)*sideLight;
 roomBase=lerp(roomBase,lining*(.52+.48*a),.92*drape);
 roomBase=lerp(roomBase,lerp(float3(.145,.171,.188),float3(.39,.353,.295),a),.83*blind);
 base=lerp(base,roomBase*(.49+.51*reveal),pane);
 float reflected=smoothstep(-.06,.34,-view.y+.105*(c-.5));
 float3 sky=haze*(.004+.157*fres+(.008+.072*a)*reflected)*day*(.43+.57*reveal);
 float on=smoothstep(.52,.63,a)*(1.-day);
 float3 bulb=lerp(float3(1.,.512,.201),float3(.709,.854,1.),smoothstep(.62,.91,b));
 added=pane*(sky+bulb*on*(.109+.401*b)*(.55+.45*reveal)*(1-.55*drape)+lit*.007*drape);
 return base;
}
// Incoming flux returned by the floor. The white pool coffers pick up
// cyan from the basin, the gym a warm maple return. Do not brighten the
// floor a second time. The angle term integrates a lower hemisphere.
float3 floorReturn(float3 n,float ao,float zone,float day){
 float hemi=saturate(.5-.5*n.y);
 float3 colour=zone==5?float3(.236,.376,.394):
   zone==4?float3(.272,.243,.206):
   (zone==2||zone==3)?float3(.234,.199,.149):
   zone==1?float3(.091,.105,.126):float3(.096,.095,.091);
 return colour*hemi*hemi*(.32+.68*ao)*(.82+.18*day);
}
float luminaireEmission(float e,uint flags){
 // Only the diffusers. A whiteboard, monitor or painted sign is not a bulb.
 return ((flags&1048592u)==1048592u&&(flags&131072u)==0u&&e>2.)?e*1.57:e;
}
// Same emitter in the primary view, planar mirrors and secondary rays.
// Only the CITY7 | LIT lenses are dusk-switched; frosted street glass
// should read as pale material in sunlight, not an overexposed screen.
bool roadLens(uint flags){return (flags&2064u)==2064u;}
float emittedFlux(float e,uint flags,float day){
 // The welcome lettering is a red transmissive face with a rear light,
 // not painted metal lit by a backwards-facing road emitter.
 if((flags&393232u)==393232u)
  return e*(.176+.824*smoothstep(.04,.89,1.-day));
 if(roadLens(flags))return e*smoothstep(.03,.93,1-day);
 float glow=luminaireEmission(e,flags);
 if((flags&1048576u)==0&&(flags&16u)!=0&&(flags&131072u)==0)
  glow=lerp(max(.17,glow*1.92),glow*(e>1.35?.18:.71),day);
 return glow;
}
// Roughness is a filtered quantity. Crossing a specific texel value must
// not toggle the entire reflected environment on or off.
float finishGloss(float rough,float metal,bool deck){
 float coat=1-smoothstep(deck?.443:.322,deck?.639:.505,rough);
 return max(coat,smoothstep(.074,.186,metal));
}
float3 leafPigment(float3 c){
 float y=dot(c,float3(.24,.62,.14));
 return lerp(y.xxx,c,.825)*float3(.83,.803,.76);
}
