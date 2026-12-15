#pragma once
#include <cmath>
#include <initializer_list>
#include "studio.hpp"

// Third-person draw mesh. Include after the host's V3 and walk7::Body.
// Geometry is in metres. Local +X points right, +Y up, and -Z is forward.
// No buffers are retained per player; rolling and gait are read from Body.
namespace aoi10 {
using Sink = void(*)(V3,V3,unsigned);
using Colour = unsigned;
constexpr float pi = 3.14159265358979323846f;
constexpr Colour ice=0xF0F2F1, knit=0xD9E1E4, blue=0x317DCD, trim=0x233559,
    pale=0xB1C6CE, ink=0x334954, skin=0xFFE1CD, palm=0xF9CDBB,
    hair=0x242329, shoe=0xE2E6E5, sole=0x38434E;
inline float sat(float x){return std::fmin(1.f,std::fmax(0.f,x));}
inline float smooth(float x){x=sat(x);return x*x*(3.f-2.f*x);}
inline V3 mix(V3 a,V3 b,float w){return a+(b-a)*w;}
inline V3 safe(V3 x,V3 alt){const float l=dot(x,x);return l<1.e-15f?alt:x*(1.f/std::sqrt(l));}
inline V3 X(){return V3(1,0,0);}
inline V3 Y(){return V3(0,1,0);}
inline V3 Z(){return V3(0,0,1);}
inline V3 zero(){return V3(0,0,0);}
struct PV { V3 p{0,0,0}, n{0,0,0}; V2 tex{}; };
struct Ring { V3 o{0,0,0}, x{1,0,0}, z{0,0,1}; };
struct Dim { float h,w,d,z; };
struct Draw {
    using SurfaceSink=void(*)(V3,V3,unsigned,V2,unsigned);
    Sink out;
    SurfaceSink detailed=nullptr;
    unsigned slot=7;
    void surface(unsigned id){slot=id;}
    V3 origin;
    float c,s;
    Draw(Sink emit,V3 centre,float yaw):out(emit),origin(centre),c(std::cos(yaw)),s(std::sin(yaw)){}
    V3 rot(V3 p)const{return V3(p.x*c+p.z*s,p.y,-p.x*s+p.z*c);}
    void put(PV a,Colour m)const{
        if(detailed)detailed(origin+rot(a.p),rot(a.n),m,a.tex,slot);
        else out(origin+rot(a.p),rot(a.n),m);
    }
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
    void loft(int k,int n,const Ring* r,Point point,Paint paint,bool capA=true,bool capB=true)const{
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
            // Rest-space charts for trouser twill and sleeve knit. Duplicate the U seam.
            auto pt=[&](int row,int col){
                PV a=v[row][col%n];
                if(k==17&&(slot==7||slot==9)){
                    constexpr float legV[]={0,.028f,.098f,.189f,.284f,.356f,.444f,.530f,.579f,.668f,.742f,.771f,.789f,.809f,.825f,.847f,.863f};
                    constexpr float armV[]={0,.023f,.054f,.111f,.152f,.206f,.269f,.352f,.420f,.463f,.512f,.541f,.556f,.568f,.571f,.606f,.607f};
                    float turn=slot==9?6.f:5.f;
                    a.tex={turn*col/n,12.5f*(slot==9?legV[row]:armV[row])};
                }
                return a;
            };
            quad(pt(i,j),pt(i,j+1),pt(i+1,j+1),pt(i+1,j),paint(i,j));
        }
        for(int h=0;h<2;++h){
            if(h?!capB:!capA)continue;
            const int i=h?k-1:0;
            const V3 t=safe(r[i].o-r[h?k-2:1].o,Y());
            const PV o{r[i].o,t};
            for(int j=0;j<n;++j)tri(o,{v[i][j].p,t},{v[i][(j+1)%n].p,t},paint(h?k-2:0,j));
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

#ifndef BIND_NODE
#define BIND_NODE(id,p)
#define AOI10_LOCAL_BIND
#endif
struct Person:Draw {
    const walk7::Body& rig;
    float move,run,air,kick,phase,cycle,swing,twist,bob,sway,lean;
    V3 pelvis{0,0,0};
    Person(const walk7::Body& b,Sink emit,SurfaceSink material=nullptr):Draw(emit,b.feet,b.heading),rig(b){
        detailed=material;
        phase=b.stride;
        cycle=std::cos(phase);swing=std::sin(phase);
        air=b.airBlend;
        move=smooth(b.pace);
        run=smooth((b.speed-3.5f)/2.25f);
        float t=sat(1.f-b.kickDelay/.51f);
        kick=b.room==0&&b.kickDelay>0.f?std::sin(pi*std::sqrt(t)):0.f;
        move*=1.f-.69f*air;move*=1.f-.87f*kick;
        sway=.017f*cycle*move-.037f*kick;
        bob=b.landDip*.56f-move*(.015f+.021f*run+(.055f+.030f*run)*swing*swing)-.035f*air-.037f*kick;
        lean=move*(.040f+.059f*run)+.036f*air-.036f*kick;
        twist=-.133f*move*swing+.189f*kick;
        pelvis=V3(sway,.898f+bob,0);
        for(int i:{-1,1})leg((float)i,b.vy);
        BIND_NODE(1,pelvis); BIND_NODE(2,trunk(0,1.15f,0)); jacket(); pack();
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
    void head();
};

inline void Person::leg(float side,float vy){
    surface(9);
    const float step=side*swing,drive=side*cycle,pick=std::fmax(0.f,drive);
    const float strike=side>0.f?kick:0.f;
    const float flight=air*(side>0?.69f+.22f*sat(vy/6.7f):.34f+.16f*sat(-vy/6.7f));
    const float advance=step*move*(.329f+.080f*run)+.012f*side+strike*.676f+
                        air*(side>0.f?.227f:-.184f);
    const float liftStep=(.111f+.112f*run)*move;
    const float shared=cycle<0.f?std::fmin(liftStep*cycle*cycle,.265f*kick):0.f;
    const float lift=liftStep*pick*pick+.265f*strike+.251f*flight-shared;
    const float pitch=move*(.146f*step-.32f*pick*(1.f-.47f*step))-
                      .31f*air+.224f*strike;
    const float toe=-side*(.098f-.052f*move+.036f*air);
    const float si=std::sin(pitch),cs=std::cos(pitch);
    // Pivot on the extreme heel or toe of the actual outsole. At least one
    // foot contacts y=0 in all grounded poses, with no below-ground toe boxes.
    const float roll=(si>0.f?.069f:-.187f)*si;
    const V3 base=rig.planted({side*(.101f+.007f*air)+sway*.18f,lift+roll,-advance},pitch,toe,lift);
    const V3 ankle=base+V3(std::sin(toe)*.082f*si,.082f*cs,std::cos(toe)*.082f*si);
    const V3 hip=pelvis+V3(side*.082f,0,side*twist*.055f);
    const V3 delta=ankle-hip,axis=safe(delta,V3(0,-1,0));
    const float L=std::fmax(.01f,len(delta));
    const V3 pole=V3(.069f*side,0,-1);
    const V3 bend=safe(pole-axis*dot(pole,axis),Z()*(-1.f));
    const float d=(L*L+.416f*.416f-.408f*.408f)/(2*L);
    const V3 knee=hip+axis*d+bend*std::sqrt(std::fmax(.00050f,.416f*.416f-d*d));
    const V3 up=safe(knee-hip,axis),dn=safe(ankle-knee,axis);
    const V3 mid=safe(up+dn,axis);
    BIND_NODE(side<0?5:8,hip); BIND_NODE(side<0?6:9,knee); BIND_NODE(side<0?7:10,ankle);
    Ring r[17];
    const V3 down(0,-1,0);
    r[0]=section(hip+Y()*.028f,down,.053f,.065f);
    r[1]=section(hip,mix(down,up,.24f),.071f,.076f);
    r[2]=section(mix(hip,knee,.17f),mix(down,up,.62f),.083f,.090f);
    r[3]=section(mix(hip,knee,.39f),up,.081f,.093f);
    r[4]=section(mix(hip,knee,.62f),up,.075f,.084f);
    r[5]=section(mix(hip,knee,.79f),mix(up,mid,.24f),.073f,.078f);
    r[6]=section(knee+(dn-up)*.013f,mid,.068f,.070f);
    r[7]=section(mix(knee,ankle,.21f),mix(mid,dn,.76f),.067f,.070f);
    r[8]=section(mix(knee,ankle,.33f),dn,.066f,.074f);
    r[9]=section(mix(knee,ankle,.55f),dn,.061f,.064f);
    r[10]=section(mix(knee,ankle,.73f),dn,.056f,.058f);
    r[11]=section(mix(knee,ankle,.802f),dn,.058f,.055f);
    r[12]=section(mix(knee,ankle,.846f),dn,.053f,.052f);
    r[13]=section(mix(knee,ankle,.894f),dn,.057f,.058f);
    r[14]=section(mix(knee,ankle,.933f),dn,.041f,.043f);
    r[15]=section(mix(knee,ankle,.987f),dn,.039f,.041f);
    r[16]=section(ankle+dn*.012f,dn,.035f,.036f);
    loft(17,24,r,[&](int i,int j,float x,float z){
        const float fold=std::sin(4.f*j*2*pi/24+.47f*i+side);
        const float kneeFold=(.011f+.038f*sat(1-dot(up,dn)))*std::max(0.f,1.f-std::abs(i-6)*.39f);
        const float fac=1.f+fold*(i>9&&i<14?.045f:.016f)+kneeFold*sinf(2.78f*i+3*x+side*rig.cloth.knee.x);
        const float inset=i==4?.056f*sat((side*x-.62f)*2.64f):0.f;
        const float hem=i>10&&i<14?.006f*std::sin(2.f*j+side):0.f;
        V3 v=r[i].o+(r[i].x*x+r[i].z*z)*fac+dn*hem+up*inset;
        // Keep the waistband beneath the jacket when the thigh rolls up.
        // Fade out the fit down the leg, so a bent knee is never clipped.
        if(i<4){
            const float x0=v.x-sway,r2=x0*x0/(.169f*.169f)+v.z*v.z/(.122f*.122f);
            const float fit=smooth((v.y-bob-.789f)/.054f)*(i==3?.34f:1.f);
            if(r2>1.f){
                const float k=1.f+fit*(1.f/std::sqrt(r2)-1.f);
                v.x=sway+x0*k;v.z*=k;
            }
        }
        return v;
    },[&](int i,int j)->Colour{
        const float across=side*std::cos(2*pi*(j+.5f)/24);
        if(i<14&&across>.96f)return i==11?0xF5BE62:0x4989CE;
        if(i<14&&across>.86f)return 0x1D4275;
        if(i==14)return 0x4077A9;
        if(i>=14)return 0xCAD4D9;
        return i==13?0x152345:0x263457;
    });
    sneaker(side,base,pitch,toe);
}
inline void Person::sneaker(float side,V3 base,float pitch,float toe){
    surface(side<0?10:11);
    const float a=std::cos(toe),b=std::sin(toe),c0=std::cos(pitch),d=std::sin(pitch);
    const V3 x(a,0,-b),y(b*d,c0,a*d),z(b*c0,-d,a*c0);
    auto pt=[&](float u,float h,float w){return base+x*u+y*h+z*w;};
    const Dim q[]={
        {0,.050f,.128f,-.059f},{.009f,.053f,.130f,-.059f},
        {.024f,.054f,.130f,-.059f},{.030f,.053f,.128f,-.059f},
        {.046f,.052f,.124f,-.059f},{.056f,.051f,.115f,-.053f},
        {.072f,.048f,.085f,-.029f},{.092f,.044f,.061f,-.005f},
        {.102f,.042f,.047f,.000f},{.105f,.035f,.041f,.000f}};
    Ring r[10];for(int i=0;i<10;i++)r[i]={pt(0,q[i].h,q[i].z),x*q[i].w,z*q[i].d};
    loft(10,16,r,[&](int i,int,float a0,float b0){
        const float w=1.f-b0*(i<7?.075f:.015f);
        return r[i].o+r[i].x*(a0*w)+r[i].z*b0;
    },[&](int i,int j)->Colour{
        if(i==0)return sole;
        if(i<3)return i==1?0xCFD6D6:0xF4F3EF;
        if(i==8)return 0x657784;
        const float s0=std::sin(2*pi*(j+.5f)/16);
        if(s0>.68f)return i<5?trim:blue;
        if(i==3||s0<-.86f)return 0xCED9DB;
        if(i>=4&&i<=6&&std::fabs(s0+.31f*(i-5))<.24f)return side>0?0x4388A6:0x4189A5;
        return shoe;
    });
    // Lace tape drapes over the vamp instead of passing through its crown.
    auto vamp=[&](float u,float w){
        auto fore=[&](int i){const float t=u/q[i].w;return q[i].z-q[i].d*std::sqrt(1-t*t);};
        int k=4;while(k<8&&fore(k+1)<w)++k;
        float t=sat((w-fore(k))/(fore(k+1)-fore(k)));
        float h=q[k].h+(q[k+1].h-q[k].h)*t+.0015f;
        return pt(u,h,w);
    };
    for(int i=0;i<4;i++){
        const float w=-.124f+i*.019f;
        for(int j=0;j<4;j++){
            const float a0=(j-2)*.0115f,b0=a0+.0115f;
            flat(vamp(a0,w-.0024f),vamp(b0,w-.0024f),vamp(b0,w+.0024f),vamp(a0,w+.0024f),y,0xFAFAF5);
        }
    }
}
inline void Person::jacket(){studio::jacket(*this,1);}
inline void Person::arm(float side,float vy){
    surface(7);
    const float rightKick=side>0.f?kick:-kick;
    const float pump=move*swing*side;
    const float a=-.114f+.041f*side*(1-move)-(.456f+.209f*run)*pump-.197f*rightKick-
                  air*(side>.0f?.55f:-.48f);
    const float b=a+.292f+move*(.382f+.559f*run)+.29f*kick+
                  air*(.58f+.28f*sat(vy/6.7f));
    const float out=.184f+.058f*move+.193f*kick+.406f*air;
    const V3 shoulder=trunk(side*.165f,1.344f,.001f);
    V3 upper=V3(side*std::sin(out),-std::cos(a)*std::cos(out),-std::sin(a)*std::cos(out));
    V3 lower=safe(V3(side*(.032f-.107f*move+.116f*air),-std::cos(b),-std::sin(b)),upper);
    V3 elbow=shoulder+upper*.298f,wrist=elbow+lower*.255f;
    rig.fitArm(shoulder,elbow,wrist,upper,lower);
    BIND_NODE(side<0?11:14,shoulder); BIND_NODE(side<0?12:15,elbow); BIND_NODE(side<0?13:16,wrist);
    const V3 mid=safe(upper+lower,upper);
    Ring r[17];
    r[0]=section(shoulder-upper*.052f-X()*(side*.018f),upper,.028f,.037f);
    r[1]=section(shoulder-upper*.031f-X()*(side*.012f),upper,.059f,.064f);
    r[2]=section(shoulder,upper,.068f,.073f);
    r[3]=section(mix(shoulder,elbow,.19f),upper,.070f,.074f);
    r[4]=section(mix(shoulder,elbow,.33f),upper,.069f,.070f);
    r[5]=section(mix(shoulder,elbow,.51f),upper,.067f,.067f);
    r[6]=section(mix(shoulder,elbow,.72f),mix(upper,mid,.18f),.061f,.063f);
    r[7]=section(elbow+(lower-upper)*.011f,mid,.059f,.061f);
    r[8]=section(mix(elbow,wrist,.267f),mix(mid,lower,.81f),.059f,.059f);
    r[9]=section(mix(elbow,wrist,.434f),lower,.056f,.056f);
    r[10]=section(mix(elbow,wrist,.628f),lower,.050f,.054f);
    r[11]=section(mix(elbow,wrist,.74f),lower,.052f,.050f);
    r[12]=section(mix(elbow,wrist,.80f),lower,.049f,.049f);
    r[13]=section(mix(elbow,wrist,.846f),lower,.040f,.042f);
    r[14]=section(mix(elbow,wrist,.86f),lower,.037f,.038f);
    r[15]=section(mix(elbow,wrist,.994f),lower,.034f,.036f);
    r[16]=section(wrist,lower,.029f,.032f);
    studio::sleeve(*this,r,side,1);
    hand(side,wrist,lower);
}
inline void Person::hand(float side,V3 wrist,V3 axis){
    surface(side<0?12:13);
    const V3 d=safe(axis+V3(0,0,-.06f),axis),x=safe(X()-d*d.x,X()),f=cross(x,d);
    auto p=[&](float a,float b,float c0){return wrist+x*(side*a)+d*b+f*c0;};
    const Ring q[]={{p(0,-.010f,0),x*.022f,f*.027f},{p(0,.016f,0),x*.023f,f*.030f},
        {p(.001f,.044f,-.002f),x*.024f,f*.038f},{p(0,.071f,-.002f),x*.022f,f*.039f},
        {p(-.002f,.088f,-.003f),x*.020f,f*.036f},{p(-.004f,.101f,-.003f),x*.016f,f*.032f}};
    basic(6,10,q,[&](int,int){return skin;});
    for(int i=0;i<4;i++){
        const float offset=.023f-i*.0174f,fl=i==3?.038f:i==1?.056f:.051f;
        const float bend=.013f+.012f*run;
        const V3 a=p(-.001f,.086f,offset),b=p(-.005f,.086f+fl*.62f,offset),
                 c0=p(-bend,.086f+fl,offset+.002f);
        const Ring f0[]={{a,x*.012f,f*.010f},{b,x*.010f,f*.0094f},
                         {c0,x*.008f,f*.0085f},{c0+d*.005f,x*.005f,f*.005f}};
        basic(4,6,f0,[&](int,int){return palm;});
    }
    const V3 a=p(-.006f,.032f,.023f),b=p(-.020f,.058f,.038f),c0=p(-.024f,.085f,.036f);
    const Ring thumb[]={section(a,b-a,.014f,.015f),section(b,c0-a,.013f,.014f),
                        section(c0,c0-b,.009f,.011f),section(c0+d*.006f,c0-b,.005f,.0055f)};
    basic(4,7,thumb,[&](int,int){return skin;});
}
inline void Person::pack(){
    surface(8);
    const Colour navy=0x1C304E, canvas=0x24528A, gold=0xF6B955, cyan=0x77DDDF;
    // A continuous padded strap with a flatter webbing section under the arm.
    for(float s:{-1.f,1.f}){
        V3 guide[]={trunk(.118f*s,1.036f,.147f),trunk(.158f*s,1.073f,.041f),
            trunk(.159f*s,1.105f,-.040f),trunk(.132f*s,1.185f,-.086f),
            trunk(.120f*s,1.268f,-.103f),trunk(.128f*s,1.343f,-.092f),
            trunk(.126f*s,1.391f,-.065f),trunk(.119f*s,1.414f,-.024f),
            trunk(.118f*s,1.414f,.024f),trunk(.121f*s,1.383f,.076f),trunk(.111f*s,1.294f,.15f)};
        auto path=[&](float t){
            float u=sat(t)*10;int i=std::min(9,int(u));u-=i;
            V3 a=guide[i],b=guide[i+1],p=guide[std::max(0,i-1)],q=guide[std::min(10,i+2)];
            return studio::cubic(a,a+(b-p)*(1/6.f),b-(q-a)*(1/6.f),b,u);
        };
        auto strap=[&](float t,float v,float thickness){
            V3 axis=safe(path(t+.002f)-path(t-.002f),Y()),across=safe(X()-axis*axis.x,X());
            float w=.012f+.010f*smooth((t-.25f)/.13f);
            V3 n=cross(axis,across);
            return path(t)+across*(v*w)+n*(thickness+.002f*(1-v*v));
        };
        studio::sheet<30,10>(*this,[&](float t,float u){
            float a=2*pi*u,v=cosf(a),w=sinf(a);
            V3 P=strap(t,v,.0065f*w);
            return studio::Sample{P,P-path(t),studio::tone(navy,canvas,smooth((t-.26f)/.16f)*sat(w))};
        },true);
        for(float k:{-1.f,1.f})studio::seam<18>(*this,[&](float t){return strap(.31f+.62f*t,k*.78f,.0049f);},.0011f,0x5E91BD);
        studio::seam<4>(*this,[&](float t){return strap(.341f,t*2.18f-1.09f,.009f);},.0033f,gold);
        studio::seam<4>(*this,[&](float t){return strap(.57f,t*1.72f-.86f,.007f);},.0025f,cyan);
    }
    auto pouch=[&](float x,float h,float z,float w,float height,float depth,Colour c){
        const float level[]={-1,-.985f,-.92f,-.76f,-.45f,.1f,.58f,.78f,.92f,.982f,1};
        const float width[]={.72f,.85f,.95f,.998f,1,1,.993f,.965f,.89f,.773f,.644f};
        Ring r[11];
        for(int i=0;i<11;++i){
            float l=h+height*level[i],f=width[i];
            V3 o=trunk(x,l,z);
            r[i]={o,trunk(x+w*f,l,z)-o,trunk(x,l,z+depth*f)-o};
        }
        loft(11,24,r,[&](int i,int,float a,float b){
            auto round=[](float t){return std::copysign(powf(fabsf(t),.52f),t);};
            return r[i].o+r[i].x*round(a)+r[i].z*round(b);
        },[&](int i,int){return i==0?navy:c;});
    };
    pouch(0,1.16f,.157f,.154f,.198f,.078f,navy);
    pouch(0,1.164f,.181f,.150f,.189f,.069f,canvas);
    pouch(0,1.254f,.196f,.149f,.097f,.060f,blue);
    pouch(0,1.072f,.223f,.130f,.076f,.052f,0x305E96);
    for(float s:{-1.f,1.f}){
        pouch(.142f*s,1.068f,.161f,.031f,.087f,.057f,0x213F6F);
        studio::seam<12>(*this,[&](float t){float a=(t-.5f)*pi;return trunk(s*(.143f+.027f*cosf(a)),1.13f,.16f+.051f*sinf(a));},.0046f,blue);
        // Adjustable tabs and the small brass loops over the flap.
        studio::sheet<8,4>(*this,[&](float t,float u){
            return studio::Sample{trunk(s*.094f+(u-.5f)*.022f,1.219f-.078f*t,.259f-.008f*t+.002f*sinf(u*pi)),Z(),navy};
        });
        for(float k:{-1.f,1.f}){
            auto a=trunk(s*.094f+k*.013f,1.162f,.259f),b=trunk(s*.094f+k*.013f,1.184f,.259f);
            cord(a,b,.0028f,gold);cord(a,a-X()*(k*.013f),.0028f,gold);cord(b,b-X()*(k*.013f),.0028f,gold);
        }
        studio::seam<10>(*this,[&](float t){return trunk(s*(.112f*t),1.191f+.009f*t*t,.256f-.006f*t*t);},.0014f,0x87C6E7);
    }
    studio::pipe<16,8>(*this,[&](float t){return trunk(.057f*cosf(pi*t),1.34f+.05f*sinf(pi*t),.160f);},
        [](float){return .012f;},navy,Z(),.49f);
    // Paper-plane insignia folded from three triangular facets.
    V3 a=trunk(-.050f,1.266f,.258f),b=trunk(.051f,1.298f,.259f),c=trunk(.019f,1.229f,.260f);
    V3 m=trunk(-.011f,1.252f,.266f),n=trunk(-.007f,1.229f,.258f);
    tri({a,Z()},{b,Z()},{m,Z()},0xF6FCFF);tri({m,Z()},{b,Z()},{n,Z()},0x65CADC);
    tri({n,Z()},{b,Z()},{c,Z()},0xBAF3F0);
    auto zip=[&](float t){float u=t*2-1;return trunk(.112f*u,1.091f+.014f*(1-u*u),.277f-.008f*u*u*u*u);};
    studio::seam<20>(*this,zip,.0037f,navy);
    studio::seam<20>(*this,[&](float t){return zip(t)+Y()*.0044f;},.00136f,cyan);
    for(float s:{-1.f,1.f}){
        V3 u=zip(.72f+s*.039f)+Z()*.004f;
        oval(u,.0065f,.005f,.004f,gold,8,5);
        studio::seam<12>(*this,[&](float t){return u+V3(.0045f*cosf(2*pi*t)+s*.005f*t,-.018f+.015f*sinf(2*pi*t),.005f);},.00161f,gold);
    }
}

inline void Person::head(){
    surface(6);
    const float nod=.025f*move*std::cos(2*phase)+.064f*air+.045f*kick;
    V3 o=trunk(0,1.552f,-.014f),x(std::cos(.29f*twist),0,-std::sin(.29f*twist));
    V3 z=cross(x,Y())*std::cos(nod)+Y()*std::sin(nod),y=cross(z,x);
    auto p=[&](float a,float h,float b){return o+x*a+y*h+z*b;};
    BIND_NODE(3,trunk(0,1.41f,0));
    cord(trunk(0,1.405f,0),p(0,-.044f,0),.042f,skin,14);
    BIND_NODE(4,p(0,-.092f,0));
    studio::Frame frame{o,x,y,z};
    static const studio::Portrait<true> skinMesh;
    skinMesh.draw(*this,frame);
    studio::groom<studio::Cut::Bob>(*this,frame,[&](bool fringe){surface(fringe?15:14);},rig.cloth.hem.x);
    // Crossed enamel barrettes, curved to the left temple.
    surface(18);
    for(int j=0;j<2;++j){
        auto pin=[&](float t){
            float a=-.878f-.388f*t,h=.052f-.012f*j+(j?.009f:-.012f)*t;
            float w=sqrtf(1-h*h/(.158f*.158f));
            return p(.124f*w*sinf(a),h,.006f-.139f*w*cosf(a));
        };
        studio::seam<8>(*this,pin,.0033f,j?0xFDC258:0x74E2E9);
    }
    surface(8);studio::ribbon(*this,frame,rig.cloth.cuff.x,rig.cloth.hem.x);
}

} // namespace aoi10
#ifdef AOI10_LOCAL_BIND
#undef BIND_NODE
#undef AOI10_LOCAL_BIND
#endif
