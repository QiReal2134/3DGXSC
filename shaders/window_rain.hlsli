// Wind-driven beads on the exterior classroom glazing, in metres.
// xy is the slope of a small water cap in pane axes; z is coverage and
// w is the resolved rim. No screen coordinates, camera-locked noise or
// frame counters: both eyes of an aperture sample see the same glass.
float4 cap11(float2 q,float radius,float height,float pixelWidth,float enabled){
 float2 u=q/float2(radius,height);
 u.x*=1.+.12*clamp(u.y,-1.,1.);
 float d=length(u),a=clamp(pixelWidth*.56/radius,.046,1.14);
 float coverage=(1.-smoothstep(1.-a,1.+a,d))*enabled;
 float rim=smoothstep(.36,.95,d);
 float2 tilt=u*float2(1.,radius/height)*(.44+.51*rim);
 return float4(tilt,coverage,rim);
}
float4 beads11(float2 p,float spacing,float pixelWidth,float seed){
 float2 uv=p/spacing+seed;
 float2 cell=floor(uv);
 float2 rnd=float2(hash2(cell+seed),hash2(cell+9.33));
 float size=hash2(cell+float2(51.7,16.2));
 float2 q=(frac(uv)-.5+(rnd-.5)*.558)*spacing;
 float radius=(.042+.112*size*size)*spacing;
 float enabled=smoothstep(.20,.47,hash2(cell-42.6))*
               (1.-smoothstep(.81,2.48,pixelWidth/radius));
 return cap11(q,radius,radius*(1.04+.39*rnd.y),pixelWidth,enabled);
}
float4 trickle11(float2 p,float t,float pixelWidth){
 // Keep the trail pinned to a meandering path while its tip slides
 // down the pane. Border reserves stop caps being cut by the next lane.
 float lane=floor(p.x/.064);
 float rnd=hash2(float2(lane,78.1));
 float u=(frac(p.x/.064)-.5)*.064+.039*(rnd-.5);
 u+=.0014*sin(38.*p.y+75.*rnd)+.00042*sin(153.*p.y+rnd*10.);
 float travel=t*(.036+.055*rnd);
 float y=(p.y+travel+.0068*sin(t*4.+rnd*9.))/.326+rnd*7.;
 float2 cell=float2(lane,floor(y));
 float v=(frac(y)-.27)*.326;
 float size=hash2(cell+17.63);
 float r=.00119+.00152*size;
 float active=smoothstep(.28,.58,hash2(cell-17.))*(1.-smoothstep(.85,2.4,pixelWidth/r));
 float4 tip=cap11(float2(u,v),r,1.69*r,pixelWidth,active);
 float width=(.00024+.00051*size)*(.9+.24*sin(p.y*470.+rnd));
 float trail=(1.-smoothstep(.60*width,1.29*width+pixelWidth*.64,abs(u)))*
            smoothstep(0.,.004,v)*(1.-smoothstep(.015,.149,v))*active;
 // A draining film is much flatter than the pendant at its leading edge.
 if(trail*.46>tip.z)tip=float4(.235*clamp(u/width,-1.,1.),0,trail*.46,.23);
 return tip;
}
float4 paneRain11(float3 p,float time,float pixelWidth,float rain){
 float2 uv=p.xy+p.z*float2(.317,.211);
 float4 a=beads11(uv,.0215,pixelWidth,35.7);
 float4 b=beads11(uv,.0084,pixelWidth,6.2);
 float4 c=trickle11(uv,time,pixelWidth);
 if(b.z>a.z)a=b;
 if(c.z>a.z)a=c;
 a.z*=rain*(1.-smoothstep(.0024,.0054,pixelWidth));
 return a;
}
