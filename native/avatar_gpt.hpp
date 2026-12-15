#pragma once
#include <cmath>
#include <initializer_list>
#include "studio.hpp"

// Third-person draw mesh. Include after the host's V3 and walk7::Body.
// Geometry is in metres. Local +X points right, +Y up, and -Z is forward.
// Per-thread mesh buffers are cleared and re-used for each assembled pose.
namespace gpt10 {
using Sink = void(*)(V3,V3,unsigned,V2,unsigned);
using Colour = unsigned;
constexpr float pi = 3.14159265358979323846f;
constexpr Colour ice=0xF7F8FA, knit=0xD9E1E4, blue=0x1785AD, trim=0x233559,
    pale=0xB1C6CE, ink=0x334954, skin=0xFFE1D7, palm=0xFACDC3,
    hair=0x242329, shoe=0xE2E6E5, sole=0x38434E;
inline float sat(float x){return std::fmin(1.f,std::fmax(0.f,x));}
inline float smooth(float x){x=sat(x);return x*x*(3.f-2.f*x);}
inline V3 mix(V3 a,V3 b,float w){return a+(b-a)*w;}
inline V3 safe(V3 x,V3 alt){const float l=dot(x,x);return l<1.e-15f?alt:x*(1.f/std::sqrt(l));}
inline V3 X(){return V3(1,0,0);}
inline V3 Y(){return V3(0,1,0);}
inline V3 Z(){return V3(0,0,1);}
inline V3 zero(){return V3(0,0,0);}
struct PV { V3 p{0,0,0}, n{0,0,0}; V2 tex{0,0}; };
struct Ring { V3 o{0,0,0}, x{1,0,0}, z{0,0,1}; };
struct Dim { float h,w,d,z; };
#include "components/assembly.hpp"
struct Draw {
    Assembly& model;
    std::vector<Corner7>* target=nullptr;
    void surface(unsigned id){piece(static_cast<Piece>(id));}
    void piece(Piece p){target=&model.meshes.at(static_cast<size_t>(p));}
    V3 origin;
    float c,s;
    Draw(Assembly& dest,V3 centre,float yaw):model(dest),origin(centre),c(std::cos(yaw)),s(std::sin(yaw)){}
    V3 rot(V3 p)const{return V3(p.x*c+p.z*s,p.y,-p.x*s+p.z*c);}
    void put(PV a,Colour m)const{assert(target);target->push_back({origin+rot(a.p),rot(a.n),m,model.joint,a.tex});}
    void tri(PV a,PV b,PV d,Colour m)const{
        const V3 f=cross(b.p-a.p,d.p-a.p);
        if(dot(f,f)<1.e-18f)return;
        put(a,m);
        if(dot(f,a.n+b.n+d.n)>0.f){put(b,m);put(d,m);}
        else{put(d,m);put(b,m);}
    }
    void quad(PV a,PV b,PV d,PV e,Colour m)const{tri(a,b,d,m);tri(d,e,a,m);}
    void flat(V3 a,V3 b,V3 d,V3 e,V3 up,Colour m)const{
        // The first two points coincide at a hair fan's crown. Use the
        // surviving triangle rather than an unnormalised radial vector there.
        V3 n=cross(b-a,d-a);
        if(dot(n,n)<1.e-15f)n=cross(e-d,a-d);
        n=safe(n,safe(up,Y()));if(dot(n,up)<0.f)n=n*(-1.f);
        quad({a,n},{b,n},{d,n},{e,n},m);
    }
    // A single closed loft spans the entire sleeve/trouser leg. Normals use
    // the neighbouring rings on each side of the joint, not a cylinder axis.
    template<class Point, class Paint>
    void loft(int k,int n,const Ring* r,Point point,Paint paint,bool capA=true,bool capB=true,const float* lengths=nullptr,float turns=0)const{
        PV v[19][24];
        for(int i=0;i<k;++i)for(int j=0;j<n;++j){
            const float t=2*pi*(float)j/(float)n;
            v[i][j].p=point(i,j,std::cos(t),std::sin(t));
        }
        for(int i=0;i<k;++i)for(int j=0;j<n;++j){
            const V3 u=v[i][(j+1)%n].p-v[i][(j+n-1)%n].p;
            const V3 w=v[i<k-1?i+1:i][j].p-v[i?i-1:i][j].p;
            const V3 side=v[i][j].p-r[i].o;
            V3 nn=safe(cross(u,w),safe(side,X()));
            if(dot(nn,side)<0.f)nn=nn*(-1.f);
            v[i][j].n=nn;
        }
        for(int i=0;i+1<k;++i)for(int j=0;j<n;++j){
            const int b=(j+1)%n;
            // Duplicate the seam at u=turns. Static pattern lengths stay attached when a joint flexes.
            PV a=v[i][j],c=v[i][b],d=v[i+1][b],e=v[i+1][j];
            if(lengths){
                float l=turns*j/n,r=turns*(j+1)/n;
                a.tex={l,lengths[i]*12.5f};c.tex={r,a.tex.y};
                d.tex={r,lengths[i+1]*12.5f};e.tex={l,d.tex.y};
                // Correct for the seam cut, not the animated pose: chevrons shouldn't pull
                // the twill up or stretch a knit loop halfway down the sleeve.
                auto chart=[&](PV& p,int row,int col){
                    float phi=2*pi*(col%n)/n,x=cosf(phi),z=sinf(phi);
                    float side=(model.joint==7||model.joint==13)?-1.f:1.f;
                    if(turns==6&&k==17){
                        if(row==4)p.tex.y+=.50f*(2*sat((side*x-.78f)*4.54f)-1);
                        if(row>10&&row<14)p.tex.y+=.075f*sinf(2.f*(col%n)+side);
                    }else if(turns==5&&k==17){
                        const float twist[]={0,0,0,0,0,.08f,-.16f,-.47f,-.15f,.08f,.12f,.09f,.06f,.04f,0,0,0};
                        p.tex.x+=twist[row]*side*5.f/(2*pi);
                        p.tex.y+=12.5f*(row==4?.025f*z:row==6?-.058f*sat((side*x-.61f)*2.55f):row==8?.019f*side*x:0.f);
                    }else if(k==15&&turns==11){
                        p.tex.y-=12.5f*(row==11?-.010f:row==12?-.014f:0.f)*fabsf(x);
                    }
                };
                chart(a,i,j);chart(c,i,j+1);chart(d,i+1,j+1);chart(e,i+1,j);
            }
            quad(a,c,d,e,paint(i,j));
        }
        for(int h=0;h<2;++h){
            if(h?!capB:!capA)continue;
            const int i=h?k-1:0;
            const V3 t=safe(r[i].o-r[h?k-2:1].o,Y());
            const PV o{r[i].o,t};
            for(int j=0;j<n;++j){
                auto cap=[&](int l){
                    V3 p=v[i][l%n].p;V2 uv{};
                    if(lengths){
                        // Lock the pattern to the undeformed cut, including the underside of the hem.
                        const float theta=2*pi*(l%n)/n;
                        float radius=turns==11?(h?.91f:1.92f):turns==6?(h?.45f:.71f):(h?.39f:.44f);
                        uv={radius*cosf(theta),radius*sinf(theta)};
                    }
                    return PV{p,t,uv};
                };
                tri(o,cap(j),cap(j+1),paint(h?k-2:0,j));
            }
        }
    }
    template<class Paint> void basic(int k,int n,const Ring* r,Paint paint)const{
        loft(k,n,r,[&](int i,int,float x,float z){return r[i].o+r[i].x*x+r[i].z*z;},paint);
    }
    void oval(V3 o,V3 x,V3 y,V3 z,Colour m,int n=8,int k=5)const{
        Ring r[10];
        for(int i=0;i<k;++i){
            const float t=(i+1)*pi/(k+1);
            r[i]={o-y*std::cos(t),x*std::sin(t),z*std::sin(t)};
        }
        basic(k,n,r,[&](int,int){return m;});
    }
    void oval(V3 o,float a,float b,float d,Colour m,int n=8,int k=5)const{
        oval(o,X()*a,Y()*b,Z()*d,m,n,k);
    }
    void cord(V3 a,V3 b,float r,Colour m,int n=6)const{
        const V3 dir=safe(b-a,Y()),x=safe(cross(dir,std::fabs(dir.y)>.90f?X():Y()),Z())*r;
        const V3 z=cross(dir,x);const Ring q[]={{a,x,z},{b,x,z}};
        basic(2,n,q,[&](int,int){return m;});
    }
    // A rounded bend uses a common bisector at each inner joint. The shoulder
    // and hip ends sit inside the garment, not on the outside of its skin.
    static Ring section(V3 o,V3 axis,float w,float depth){
        axis=safe(axis,Y());
        const V3 ex=safe(X()-axis*axis.x,Z());
        return {o,ex*w,cross(ex,axis)*depth};
    }
};

struct Person:Draw {
    const walk7::Body& rig;
    float move,run,air,kick,phase,cycle,swing,twist,bob,sway,lean;
    V3 pelvis{0,0,0};
    walk7::ClothResponse cloth;
    Person(const walk7::Body& b,Assembly& dst):Draw(dst,b.feet,b.heading),rig(b){
        model.begin();cloth=b.cloth;
        phase=b.stride;
        cycle=std::cos(phase);swing=std::sin(phase);
        air=b.airBlend;
        move=smooth(b.pace);
        run=smooth((b.speed-3.5f)/2.25f);
        float t=sat(1.f-b.kickDelay/.51f);
        kick=b.room==0&&b.kickDelay>0.f?std::sin(pi*std::sqrt(t)):0.f;
        move*=1.f-.69f*air;move*=1.f-.87f*kick;
        sway=.017f*cycle*move-.037f*kick+.015f*(1-move)*(1-air)*(1-kick);
        bob=b.landDip*.56f-move*(.015f+.021f*run+(.055f+.030f*run)*swing*swing)-.035f*air-.037f*kick;
        lean=move*(.040f+.059f*run)+.036f*air-.036f*kick;
        twist=-.133f*move*swing+.189f*kick;
        pelvis=V3(sway,.898f+bob,0);
        for(int i:{-1,1})leg((float)i,b.vy);
        model.bind(1,pelvis); model.bind(2,trunk(0,1.15f,0)); jacket(); pack();
        for(int i:{-1,1})arm((float)i,b.vy);
        head();
    }
    // Rotating the upper body in opposition to the pelvis keeps the chest,
    // collar, zipper, badge and shoulder anchors in the same deformed frame.
    V3 trunk(float x,float h,float z)const{
        const float f=sat((h-.887f)/.51f);
        const float theta=twist*(1.51f*f-.51f),c0=std::cos(theta),s0=std::sin(theta);
        return V3(sway*(1-.56f*f)+x*c0+z*s0,h+bob,-f*lean-x*s0+z*c0);
    }
    void leg(float side,float vy);
    void sneaker(float side,V3 base,float pitch,float toe);
    void jacket();
    void arm(float side,float vy);
    void hand(float side,V3 wrist,V3 axis);
    void pack();
    void rosette(V3 o,V3 u,V3 v,float size);
    void head();
};

#include "components/trousers.inc"
#include "components/shoes.inc"
#include "components/jacket.inc"
#include "components/sleeves.inc"
#include "components/hands.inc"
#include "components/dragon.inc"
#include "components/face.inc"
} // namespace gpt10
