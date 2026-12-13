// Campus 09 | DXR 1.1 inline rays. Camera, geometry, distances in world metres.
// One visibility ray per cell; no copied colour or screen-space depth as a ray target.
cbuffer Camera : register(b0) {
    float4 eye, rightX, upY, forwardFrame;
    float4 sunDisk, directRain, ambientSnow;
    float4 priorEye, priorRight, priorUp, priorForward;
    float4 grid; // active width, height, row stride, indoor
};
RaytracingAccelerationStructure campus : register(t0);
StructuredBuffer<uint2> attributes : register(t1);
struct Sample9 {
    float4 light; // sun visibility, AO visibility, forward depth, history count
    float4 spec;  // simplified reflected radiance + packed normal bits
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
float occluder(float3 o,float3 d,float farZ) {
    RayDesc r={o,.002,d,farZ};
    RayQuery<RAY_FLAG_FORCE_OPAQUE | RAY_FLAG_SKIP_PROCEDURAL_PRIMITIVES | RAY_FLAG_ACCEPT_FIRST_HIT_AND_END_SEARCH> q;
    q.TraceRayInline(campus,0,255,r);q.Proceed();
    return q.CommittedStatus()==COMMITTED_TRIANGLE_HIT?q.CommittedRayT():farZ+1;
}
float3 reflectScene(float3 origin,float3 dir) {
    RayDesc r={origin,.009,dir,102.};
    RayQuery<RAY_FLAG_FORCE_OPAQUE | RAY_FLAG_SKIP_PROCEDURAL_PRIMITIVES> q;
    q.TraceRayInline(campus,0,255,r);q.Proceed();
    if(q.CommittedStatus()==COMMITTED_TRIANGLE_HIT) {
        uint2 m=attributes[q.CommittedPrimitiveIndex()];
        float3 n=decode(m.x);
        if(dot(n,dir)>0)n=-n;
        float3 fill=ambientSnow.rgb*(.75+.25*n.y);
        if(m.y&0x40000000)fill+=float3(.34,.315,.28);
        float3 lit=fill+.54*directRain.rgb*saturate(dot(n,sunDisk.xyz));
        if(m.y&0x20000000)lit+=1.25;
        return rgb(m.y)*lit;
    }
    float3 sky=ambientSnow.rgb*lerp(2.45,.93,saturate(dir.y));
    return sky+directRain.rgb*pow(saturate(dot(dir,sunDisk.xyz)),128.)*.9;
}
[numthreads(8,8,1)]
void Trace(uint3 id:SV_DispatchThreadID) {
    if(any(id.xy>=uint2(grid.xy)))return;
    uint ix=id.y*uint(grid.z)+id.x, f=uint(forwardFrame.w);
    float2 uv=(float2(id.xy)+.5)/grid.xy, xy=uv*float2(2,-2)+float2(-1,1);
    float3 d=normalize(forwardFrame.xyz+rightX.xyz*xy.x/rightX.w+upY.xyz*xy.y/upY.w);
    RayDesc r={eye.xyz,.035,d,140.};
    RayQuery<RAY_FLAG_FORCE_OPAQUE | RAY_FLAG_SKIP_PROCEDURAL_PRIMITIVES> q;
    q.TraceRayInline(campus,0,255,r);q.Proceed();
    Sample9 outp;
    outp.light=float4(1,1,500,0);outp.spec=0;
    if(q.CommittedStatus()!=COMMITTED_TRIANGLE_HIT){now[ix]=outp;return;}
    float distance=q.CommittedRayT(),z=dot(d,forwardFrame.xyz)*distance;
    float3 p=eye.xyz+d*distance;
    uint2 m=attributes[q.CommittedPrimitiveIndex()];
    float3 n=decode(m.x);
    if(dot(d,n)>0) {n=-n;m.x=(~m.x)&0x3fffffff;}
    float3 o=p+n*(.0035+.000075*distance);
    float vis=1,ao=1;
    if(dot(n,sunDisk.xyz)>.005&&directRain.x>.012) {
        float3 l=disk(seq(ix,f),sunDisk.xyz,sunDisk.w);
        vis=occluder(o,l,156.)>156.?1.:0.;
    }
    if(distance<42.) {
        float3 a=hemisphere(seq(ix+0x50123u,f),n);
        float radius=lerp(1.18,.70,grid.w);
        float h=occluder(o,a,radius);
        ao=1.-saturate(1.-h/radius)*.82;
    }
    float3 refl=0;
    // Low roughness solids, metal, and exterior paving in rain. Water and
    // transparent glazing retain planar / environment reflection passes.
    if(distance<63. && ((m.y&0x80000000u)||((m.y&0x10000000u)&&directRain.w>.015&&n.y>.65))) {
        float3 rr=reflect(d,n);
        float3 l=disk(seq(ix+0x87355u,f),rr,.032);
        refl=reflectScene(o,l);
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
            if(h.light.w>0 && dz<.024+lastZ*.012 && agreement>.925) {
                float count=min(14.,h.light.w+1);
                float w=1-1/count;
                outp.light.xy=lerp(outp.light.xy,h.light.xy,w);
                if(dot(refl,refl)>.000003)outp.spec.rgb=lerp(refl,h.spec.rgb,min(.81,w));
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
    float2 v=center.light.xy; float3 spec=center.spec.rgb; float weight=1;
    float z=center.light.z;
    if(center.light.w>.5){
        float3 n=decode(asuint(center.spec.w));
        float sigmaZ=.018+.014*z;
        [unroll]for(int y=-1;y<=1;y++) [unroll]for(int x=-1;x<=1;x++){
            if(x==0&&y==0)continue;
            int2 t=clamp(u+int2(x,y),int2(0,0),int2(grid.xy)-1);
            Sample9 s=now[t.y*stride+t.x];
            float align=saturate(12.*(dot(n,decode(asuint(s.spec.w)))-.91));
            float w=saturate(1.-abs(s.light.z-z)/sigmaZ)*align*((x*y)==0?.8125:.49);
            v+=s.light.xy*w;spec+=s.spec.rgb*w;weight+=w;
        }
    }
    output9[u]=float4(v/weight,z,saturate(center.light.w*.33));
    output9[u+int2(stride,0)]=float4(spec/weight,1);
}
