// Rectangular light measurements gathered from the authored meshes. Area
// is stored in square metres. Windows face +Z; fixtures face down.
struct Rect11 {float4 center,extent;};
cbuffer PanelData11 : register(PANEL_REGISTER){ Rect11 cards[14]; };
float cardWeight(float3 p,float3 n,Rect11 card,out float3 l){
 float3 d=card.center.xyz-p;
 float r2=max(.0001,dot(d,d));l=d*rsqrt(r2);
 float emitter=card.extent.w>.5?saturate(-l.z):saturate(l.y);
 float projected=emitter*saturate(dot(n,l));
 return card.center.w*projected/(r2+.315*card.center.w);
}
// Use the visible solid angle of each actual window and diffuser rather than
// identical front lighting on every desk. A diffuse visibility ray in DXR
// further limits these terms. Preserve baked small-scale visibility as well.
float3 bayIrradiance(float3 p,float3 n,float3 R,float3 lm,float ao,float visibility,
                     float3 sky,float day,float rough,out float3 glint){
 float ceiling=0,window=0;glint=0;
 float3 ceilingColor=lerp(float3(1.048,.976,.901),float3(1.036,1.,.971),day);
 float3 apertureColor=sky*float3(1.105,1.126,1.154)*(.16+.84*day);
 [loop]for(int i=0;i<14;i++){
  Rect11 q=cards[i];float3 l;
  float w=cardWeight(p,n,q,l);
  bool aperture=i>=11;
  if(aperture)window+=w;else ceiling+=w;
  float3 delta=q.center.xyz-p;float r2=dot(delta,delta);
  // Representative point on the diffuser closest to the reflection
  // ray. A long ceiling panel should give an elongated sheen, not a dot.
  float3 separation=delta-R*max(0.,dot(delta,R));
  float3 closest=delta-clamp(separation,-q.extent.xyz,q.extent.xyz);
  float cone=max(.001,rough*rough*rough*rough+.047*q.center.w/(r2+.001));
  float h=saturate(dot(R,closest)*rsqrt(max(.0001,dot(closest,closest))));
  float lobe=cone/max(.0001,(cone+1-h)*(cone+1-h));
  float3 light=aperture?apertureColor*1.33:1.23*ceilingColor;
  glint+=light*w*min(11.,lobe)*.655;
 }
 float3 lamp=ceilingColor*((2.97-.34*day)*ceiling)*(.69+.31*lm.g);
 // Retain side-light near the aperture; let the indirect term supply a
 // lower, warmer hemisphere rather than an identical fill on both sides.
 float3 daylight=apertureColor*3.88*window*(.69+.31*lm.b);
 float3 ambientLight=lerp(float3(.074,.08,.089),float3(.178,.157,.132),saturate(.32-.68*n.y));
 ambientLight*=.72+.28*day;
 float3 fill=(ambientLight+.092*lm.g*ceilingColor+sky*lm.b*.32)*(.19+.81*ao);
 return fill+(lamp+daylight)*(.141+.859*visibility)*(.244+.756*ao);
}
