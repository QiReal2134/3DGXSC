#pragma once
// Shared parametric surfaces. All distances are in metres in the actor's local frame.
#include <array>
#include <cmath>
#include <algorithm>
namespace studio {
constexpr float pi=3.14159265359f;
inline float clip(float v){return std::clamp(v,0.f,1.f);}
inline float ease(float v){v=clip(v);return v*v*(3-2*v);}
inline V3 norm(V3 v,V3 alt){float l=dot(v,v);return l>1.e-17f?v*(1/sqrtf(l)):alt;}
inline V3 lerp(V3 a,V3 b,float t){return a+(b-a)*t;}
inline unsigned tone(unsigned a,unsigned b,float w){
    w=clip(w);unsigned rgb=0;
    for(int k:{0,8,16})rgb|=unsigned(((a>>k)&255)*(1-w)+((b>>k)&255)*w+.5f)<<k;
    return rgb;
}
inline V3 cubic(V3 a,V3 b,V3 c,V3 d,float t){
    float q=1-t;
    return a*(q*q*q)+b*(3*q*q*t)+c*(3*t*t*q)+d*(t*t*t);
}
struct Frame{
    V3 o,x,y,z;
    V3 dir(V3 d)const{return x*d.x+y*d.y+z*d.z;}
    V3 operator()(float u,float v,float w)const{return o+x*u+y*v+z*w;}
};
struct Sample { V3 p,n; unsigned c; V2 uv{}; };
// Use vertex colour gradients, not one colour per triangle. Keep face order
// consistent with Draw::tri, even on the mirrored side of the head.
template<class Draw> void facet(Draw& d,const Sample& a,const Sample& b,const Sample& c){
    auto emit=[&](const Sample& v){d.put({v.p,v.n,v.uv},v.c);};
    V3 f=cross(b.p-a.p,c.p-a.p);
    if(dot(f,f)<1.e-18f)return;
    emit(a);
    if(dot(f,a.n+b.n+c.n)>0){emit(b);emit(c);}else{emit(c);emit(b);}
}
template<int M,int N,class Draw,class Point> void sheet(Draw& d,Point point,bool loop=false,float bias=.16f){
    Sample s[M+1][N+1];
    for(int i=0;i<=M;++i)for(int j=0;j<=N;++j)
        s[i][j]=loop&&j==N?s[i][0]:point(float(i)/M,float(j)/N);
    for(int i=0;i<=M;++i)for(int j=0;j<=N;++j){
        auto& v=s[i][j];
        V3 a=s[i][j<N?j+1:loop?1:N].p-s[i][j?j-1:loop?N-1:0].p;
        V3 b=s[i<M?i+1:M][j].p-s[i?i-1:0][j].p;
        V3 guide=norm(v.n,{0,1,0}),n=norm(cross(a,b),guide);
        if(dot(n,guide)<0)n=n*(-1.f);
        v.n=norm(lerp(n,guide,bias),guide);
    }
    for(int i=0;i<M;++i)for(int j=0;j<N;++j){
        facet(d,s[i][j],s[i][j+1],s[i+1][j+1]);
        facet(d,s[i+1][j+1],s[i+1][j],s[i][j]);
    }
}
// One continuous tube around a guide. Parallel transport avoids rotating seams
// on tight curls and does not leave internal end caps at every bend.
template<int M,int N=6,class Draw,class Path,class Radius>
void pipe(Draw& d,Path path,Radius radius,unsigned col,V3 across={1,0,0},float aspect=1){
    Sample row[2][N];
    for(int i=0;i<=M;++i){
        float t=float(i)/M;
        V3 o=path(t),axis=norm(path(clip(t+.003f))-path(clip(t-.003f)),{0,1,0});
        V3 fallback=fabsf(axis.z)<.8f?V3(0,0,1):V3(0,1,0);
        across=norm(across-axis*dot(axis,across),norm(cross(axis,fallback),{1,0,0}));
        V3 side=cross(axis,across);float r=radius(t);
        auto& now=row[i%2];auto& prev=row[1-i%2];
        for(int j=0;j<N;++j){
            float a=2*pi*j/N;V3 u=across*cosf(a),v=side*sinf(a);
            now[j]={o+(u+v*aspect)*r,norm(u+v*(1/aspect),across),col};
        }
        for(int j=0;j<N;++j){
            int k=(j+1)%N;
            if(i){
                facet(d,prev[j],prev[k],now[k]);facet(d,now[k],now[j],prev[j]);
            }
            if(i==0||i==M){
                V3 normal=axis*(i==0?-1.f:1.f);
                d.tri({o,normal},{now[j].p,normal},{now[k].p,normal},col);
            }
        }
    }
}
template<int M,class Draw,class Path> void seam(Draw& d,Path path,float r,unsigned color){
    pipe<M,5>(d,path,[=](float){return r;},color);
}
} // namespace studio
#include "portrait.hpp"
#include "groom.hpp"
#include "tailor.hpp"
#include "sportswear.hpp"
