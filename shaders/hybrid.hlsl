// Campus 10.2 | DXR 1.1 inline rays with live player BLAS (mask 0x04),
// opaque campus (0x01), glass panes (0x02), crisp reflections showing the player,
// and 3 adjustable quality tiers (1=Standard, 2=High, 3=Ultra).
cbuffer Camera : register(b0) {
    float4 eye, rightX, upY, forwardFrame; // eye.w = quality (1..3)
    float4 sunDisk, directRain, ambientSnow;
    float4 priorEye, priorRight, priorUp, priorForward;
    float4 grid; // active width, height, row stride, indoor
};
RaytracingAccelerationStructure campus : register(t0);
StructuredBuffer<uint2> attributes : register(t1);
StructuredBuffer<uint2> actorAttributes : register(t2);
struct Sample9 {
    float4 light; // sun visibility, AO visibility, forward depth, history count
    float4 spec;  // reflected radiance + packed normal bits
};
RWStructuredBuffer<Sample9> now : register(u0);
RWStructuredBuffer<Sample9> history : register(u1);
RWTexture2D<float4> output9 : register(u2);
uint hash(uint a) {
    a ^= a >> 16; a *= 0x7feb352d; a ^= a >> 15; a *= 0x846ca68b;
    return a ^ (a >> 16);
}
float2 seq(uint i, uint f) {
    uint a=hash(i);
    return frac(float2(a&65535,a>>16)*(1.0/65536.0)+float2(.754877666,.569840296)*float(f%4096));
}
float3 decode(uint n) {
    return normalize(float3(n&1023,(n>>10)&1023,(n>>20)&1023)*(2./1023.)-1);
}
float3 rgb(uint c) {
    float3 s=float3(c&255,(c>>8)&255,(c>>16)&255)/255;
    return s*s;
}
void basis(float3 n, out float3 t, out float3 b) {
    t=normalize(cross(abs(n.y)<.96?float3(0,1,0):float3(1,0,0),n)); b=cross(n,t);
}
float3 disk(float2 u,float3 n,float aperture) {
    float3 t,b;basis(n,t,b);float si,co;sincos(u.y*6.2831853,si,co);
    return normalize(n+aperture*sqrt(u.x)*(co*t+si*b));
}
float3 hemisphere(float2 u,float3 n) {
    float3 t,b;basis(n,t,b);float si,co;sincos(u.y*6.2831853,si,co);
    return n*sqrt(saturate(1-u.x))+sqrt(u.x)*(co*t+si*b);
}
float3 evalSky(float3 dir) {
    float h=saturate(dir.y+.02);
    float3 zenith=ambientSnow.rgb*float3(.26,.68,1.38);
    float3 horizon=ambientSnow.rgb*float3(2.35,2.45,2.55);
    float3 sky=lerp(horizon,zenith,pow(h,.48));
    float l=saturate(dot(dir,sunDisk.xyz));
    sky+=directRain.rgb*(.18*pow(l,10.)+1.65*pow(l,140.));
    return sky;
}
// Opaque campus + live player (mask 0x05): sunlight passes through glass windows,
// while the player casts real shadows.
float occluder(float3 o,float3 d,float farZ,uint mask) {
    RayDesc r={o,.0025,d,farZ};
    RayQuery<RAY_FLAG_FORCE_OPAQUE | RAY_FLAG_SKIP_PROCEDURAL_PRIMITIVES | RAY_FLAG_ACCEPT_FIRST_HIT_AND_END_SEARCH> q;
    q.TraceRayInline(campus,0,mask,r);q.Proceed();
    return q.CommittedStatus()==COMMITTED_TRIANGLE_HIT?q.CommittedRayT():farZ+1;
}
// Reflection ray traces opaque campus (0x01) + live player avatar (0x04) = 0x05!
float3 reflectScene(float3 origin,float3 dir,float maxDist,uint quality,out bool hitActor) {
    hitActor=false;
    RayDesc r={origin,.008,dir,maxDist};
    RayQuery<RAY_FLAG_FORCE_OPAQUE | RAY_FLAG_SKIP_PROCEDURAL_PRIMITIVES> q;
    q.TraceRayInline(campus,0,0x05,r);q.Proceed();
    if(q.CommittedStatus()==COMMITTED_TRIANGLE_HIT) {
        uint instId=q.CommittedInstanceID();
        bool isActor=(instId>=0x800000u);
        hitActor=isActor;
        uint2 m=isActor?actorAttributes[q.CommittedPrimitiveIndex()]:attributes[instId+q.CommittedPrimitiveIndex()];
        float3 n=decode(m.x);
        if(dot(n,dir)>0)n=-n;
        float3 hitP=origin+dir*q.CommittedRayT();
        float3 baseCol=rgb(m.y);
        float3 skyFill=lerp(ambientSnow.rgb*float3(.78,.72,.64),ambientSnow.rgb*float3(.88,.98,1.15),saturate(n.y*.5+.5));
        if(m.y&0x40000000)skyFill+=float3(.38,.36,.33);
        if(isActor&&grid.w>.5)skyFill+=float3(.44,.42,.39);
        float sunVis=1.;
        float ndl=saturate(dot(n,sunDisk.xyz));
        if(quality>=2 && ndl>.01 && directRain.x>.015) {
            sunVis=occluder(hitP+n*.025,sunDisk.xyz,110.,0x01)>110.?1.:.08;
        }
        float3 lit=skyFill+directRain.rgb*(isActor?(.85*ndl+.08):(.78*ndl))*sunVis;
        if(m.y&0x20000000)lit+=1.55;
        return baseCol*lit;
    }
    return evalSky(dir);
}
[numthreads(8,8,1)]
void Trace(uint3 id:SV_DispatchThreadID) {
    if(any(id.xy>=uint2(grid.xy)))return;
    uint ix=id.y*uint(grid.z)+id.x, f=uint(forwardFrame.w);
    uint quality=clamp(uint(round(eye.w)),1u,3u);
    float2 uv=(float2(id.xy)+.5)/grid.xy, xy=uv*float2(2,-2)+float2(-1,1);
    float3 d=normalize(forwardFrame.xyz+rightX.xyz*xy.x/rightX.w+upY.xyz*xy.y/upY.w);
    RayDesc r={eye.xyz,.035,d,165.};
    RayQuery<RAY_FLAG_FORCE_OPAQUE | RAY_FLAG_SKIP_PROCEDURAL_PRIMITIVES> q;
    // Mask 0x03 hits both opaque campus (0x01) and campus glass panes (0x02).
    q.TraceRayInline(campus,0,0x03,r);q.Proceed();
    Sample9 outp;
    outp.light=float4(1,1,500,0);outp.spec=0;
    if(q.CommittedStatus()!=COMMITTED_TRIANGLE_HIT){now[ix]=outp;return;}
    float distance=q.CommittedRayT(),z=dot(d,forwardFrame.xyz)*distance;
    float3 p=eye.xyz+d*distance;
    uint attrIdx=q.CommittedInstanceID()+q.CommittedPrimitiveIndex();
    uint2 m=attributes[attrIdx];
    float3 n=decode(m.x);
    if(dot(d,n)>0) {n=-n;m.x=(~m.x)&0x3fffffff;}
    float3 o=p+n*(.004+.00008*distance);
    bool isGlass=(m.y&0x08000000u)!=0;
    float vis=1,ao=1;
    if(!isGlass) {
        if(dot(n,sunDisk.xyz)>.005&&directRain.x>.012) {
            uint nSun=quality;
            float sumVis=0;
            [loop] for(uint s=0;s<nSun;s++) {
                float3 l=disk(seq(ix+s*0x9e377u,f),sunDisk.xyz,sunDisk.w);
                sumVis+=occluder(o,l,160.,0x05)>160.?1.:0.;
            }
            vis=sumVis/float(nSun);
        }
        float aoMaxDist=quality==3?65.:quality==2?54.:42.;
        if(distance<aoMaxDist) {
            uint nAo=quality;
            float radius=lerp(quality==3?1.95:quality==2?1.58:1.22,quality==3?1.12:.80,grid.w);
            float sumAo=0;
            [loop] for(uint s=0;s<nAo;s++) {
                float3 a=hemisphere(seq(ix+0x50123u+s*0x7f4a7u,f),n);
                float h=occluder(o,a,radius,0x01);
                sumAo+=1.-saturate(1.-h/radius)*.88;
            }
            ao=sumAo/float(nAo);
        }
    }
    float3 refl=0;
    bool hitActor=false;
    float reflMaxDist=quality==3?155.:quality==2?118.:80.;
    bool doRefl=isGlass || (distance<reflMaxDist && ((m.y&0x80000000u)||((m.y&0x10000000u)&&directRain.w>.015&&n.y>.65)));
    if(doRefl && distance<reflMaxDist) {
        float3 rr=reflect(d,n);
        // Razor-sharp mirror reflection on glass panes, subtly softer on matte/glossy solids.
        float aperture=isGlass?(quality==3?.0012:quality==2?.0025:.0055):(quality==3?.010:quality==2?.017:.028);
        uint nRefl=(quality==3&&!isGlass)?2u:1u;
        float3 sumR=0;
        [loop] for(uint s=0;s<nRefl;s++) {
            float3 l=aperture<.002?rr:disk(seq(ix+0x87355u+s*0x632beu,f),rr,aperture);
            bool ha=false;
            sumR+=reflectScene(o,l,reflMaxDist,quality,ha);
            hitActor=hitActor||ha;
        }
        refl=sumR/float(nRefl);
    }
    outp.light=float4(vis,ao,z,1);
    outp.spec=float4(refl,asfloat(m.x));
    if(priorEye.w>.5){
        float3 rel=p-priorEye.xyz;
        float lastZ=dot(priorForward.xyz,rel);
        float2 lastUV=.5+float2(.5,-.5)*float2(dot(priorRight.xyz,rel)*priorRight.w,dot(priorUp.xyz,rel)*priorUp.w)/max(.0001,lastZ);
        if(lastZ>.015&&all(lastUV>=0)&&all(lastUV<1)){
            int2 pt=min((int2)(lastUV*grid.xy),int2(grid.xy)-1);
            Sample9 h=history[pt.y*uint(grid.z)+pt.x];
            float dz=abs(h.light.z-lastZ);
            float agreement=dot(n,decode(asuint(h.spec.w)));
            if(h.light.w>0 && dz<.024+lastZ*.012 && agreement>.93) {
                float maxHist=quality==3?16.:quality==2?14.:11.;
                float count=min(maxHist,h.light.w+1);
                float w=1-1/count;
                outp.light.xy=lerp(outp.light.xy,h.light.xy,w);
                // Keep live player and glass reflections ultra-responsive (no ghosting!).
                float specW=hitActor?.12:(isGlass?min(.45,w):min(.78,w));
                if(dot(refl,refl)>.000003)outp.spec.rgb=lerp(refl,h.spec.rgb,specW);
                outp.light.w=count;
            }
        }
    }
    now[ix]=outp;
}
[numthreads(8,8,1)]
void Filter(uint3 id:SV_DispatchThreadID) {
    if(any(id.xy>=uint2(grid.xy)))return;
    int2 u=id.xy; uint stride=uint(grid.z);
    Sample9 center=now[id.y*stride+id.x];
    float2 v=center.light.xy; float3 spec=center.spec.rgb; float weight=1, specWeight=1;
    float z=center.light.z;
    if(center.light.w>.5){
        float3 n=decode(asuint(center.spec.w));
        float sigmaZ=.016+.012*z;
        float centerLuma=dot(center.spec.rgb,float3(.299,.587,.114));
        [unroll]for(int y=-1;y<=1;y++) [unroll]for(int x=-1;x<=1;x++){
            if(x==0&&y==0)continue;
            int2 t=clamp(u+int2(x,y),int2(0,0),int2(grid.xy)-1);
            Sample9 s=now[t.y*stride+t.x];
            float align=saturate(15.*(dot(n,decode(asuint(s.spec.w)))-.93));
            float w=saturate(1.-abs(s.light.z-z)/sigmaZ)*align*((x*y)==0?.8125:.49);
            v+=s.light.xy*w;weight+=w;
            // Edge-stop specular filtering on luminance jumps so player & building reflections stay crisp!
            float sLuma=dot(s.spec.rgb,float3(.299,.587,.114));
            float edge=exp(-abs(sLuma-centerLuma)*8.5);
            float sw=w*edge*.35;
            spec+=s.spec.rgb*sw;specWeight+=sw;
        }
    }
    output9[u]=float4(v/weight,z,saturate(center.light.w*.33));
    output9[u+int2(stride,0)]=float4(spec/specWeight,1);
}
