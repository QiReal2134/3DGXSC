#pragma once
#include <cmath>
#include <initializer_list>
#include "studio.hpp"

// Third-person draw mesh. Include after the host's V3 and walk7::Body.
// Geometry is in metres. Local +X points right, +Y up, and -Z is forward.
// No buffers are retained per player; rolling and gait are read from Body.
namespace kit7 {
using Sink = void(*)(V3,V3,unsigned);
using Colour = unsigned;
constexpr float pi = 3.14159265358979323846f;
constexpr Colour ice=0xF0F2F1, knit=0xD9E1E4, blue=0x147FA6, trim=0x126889,
    pale=0xB1C6CE, ink=0x334954, skin=0xEAB298, palm=0xD89E84,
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
        V3 n=safe(cross(b-a,d-a),up);if(dot(n,up)<0.f)n=n*(-1.f);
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

// The ball is one tessellated, truncated icosahedron: 12 pentagons, 20
// hexagons. Each panel has its own tangent chart and shares a recessed
// seam with its neighbours. The chart rotates with the leather, not world XYZ.
struct Ball {
    struct Corner{V3 n{}; Colour m=0; V2 uv{}; float radius=.11f;};
    V3 along,across; V2 phase;
    Corner a[1800*3];
    int used=0;
    Corner vertex(V3 n,Colour m,float r)const{
        return {n,m,{phase.x+dot(n,along)*.67f,phase.y+dot(n,across)*.67f},r};
    }
    void tri(V3 u,V3 v,V3 w,Colour m,float ru=.11f,float rv=.11f,float rw=.11f){
        a[used++]=vertex(u,m,ru);
        if(dot(cross(v-u,w-u),u)>0){a[used++]=vertex(v,m,rv);a[used++]=vertex(w,m,rw);}
        else{a[used++]=vertex(w,m,rw);a[used++]=vertex(v,m,rv);}
    }
    void face(V3* p,int n,Colour m){
        V3 c=zero();for(int i=0;i<n;i++)c+=p[i];c=unit(c);
        along=unit(p[0]-c*dot(p[0],c));across=cross(c,along);
        phase={.5f+c.y*.73f,.5f+c.z*.88f};
        for(int i=0;i<n;i++){
            const V3 u=p[i],v=p[(i+1)%n],mid=unit(u+v);
            for(int j=0;j<2;j++){
                const V3 a0=j?mid:u,b0=j?v:mid;
                const V3 A=unit(a0+c*.019f),B=unit(b0+c*.019f);
                const V3 D=unit(c+A),E=unit(c+B);
                tri(a0,b0,B,0x555B58,.10934f,.10934f,.11f);
                tri(B,A,a0,0x555B58,.11f,.11f,.10934f);
                tri(c,D,E,m);tri(D,A,B,m);tri(B,E,D,m);
            }
        }
    }
    Ball(){
        const float f=1.61803398875f;
        V3 v[]={{0,1,f},{0,-1,f},{0,1,-f},{0,-1,-f},{1,f,0},{-1,f,0},
                {1,-f,0},{-1,-f,0},{f,0,1},{f,0,-1},{-f,0,1},{-f,0,-1}};
        auto edge=[&](int i,int j){return i!=j&&dot(v[i]-v[j],v[i]-v[j])<4.1f;};
        auto cut=[&](int i,int j){return unit(v[i]*2.f+v[j]);};
        for(int i=0;i<12;i++){
            int order[5]={-1,-1,-1,-1,-1};
            for(int k=0;k<5;k++)for(int j=0;j<12;j++){
                if(!edge(i,j)||(k&&!edge(order[k-1],j)))continue;
                bool ok=true;for(int l=0;l<k;l++)if(order[l]==j)ok=false;
                if(ok){order[k]=j;break;}
            }
            V3 pent[]={cut(i,order[0]),cut(i,order[1]),cut(i,order[2]),cut(i,order[3]),cut(i,order[4])};
            face(pent,5,0x1E2830);
            for(int j=i+1;j<12;j++)if(edge(i,j))
                for(int k=j+1;k<12;k++)if(edge(i,k)&&edge(j,k)){
                    V3 hex[]={cut(i,j),cut(j,i),cut(j,k),cut(k,j),cut(k,i),cut(i,k)};
                    face(hex,6,0xEEEDE5);
                }
        }
    }
    // One additional spherical subdivision in close-up. The stitch radii
    // and UVs are interpolated on each side of the same shared edge.
    template<typename F> void panels(const walk7::Body& b,F emit,bool close=false)const{
        auto put=[&](const Corner& v){
            const V3 n=b.spinPoint(v.n);
            emit(b.ball+n*v.radius,n,v.m,v.uv,24u);
        };
        if(!close){for(int j=0;j<used;j++)put(a[j]);return;}
        auto mid=[](const Corner& u,const Corner& v){
            return Corner{unit(u.n+v.n),u.m,{(u.uv.x+v.uv.x)*.5f,(u.uv.y+v.uv.y)*.5f},(u.radius+v.radius)*.5f};
        };
        for(int j=0;j<used;j+=3){
            const auto& x=a[j];const auto& y=a[j+1];const auto& z=a[j+2];
            auto xy=mid(x,y),yz=mid(y,z),zx=mid(z,x);
            put(x);put(xy);put(zx);put(y);put(yz);put(xy);
            put(z);put(zx);put(yz);put(xy);put(yz);put(zx);
        }
    }
    void draw(const walk7::Body& b,Sink emit)const{
        panels(b,[&](V3 p,V3 n,Colour m,V2,unsigned){emit(p,n,m);});
    }
};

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
        jacket();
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
        if(i>=1&&i<14&&across>.96f)return i==12?0xAACDD6:0x1A7091;
        if(i>0&&i<4&&across>.68f)return 0x298EB2;
        if(i==14)return 0x3F788E;
        if(i>=14)return 0xCAD4D9;
        return i==13?0xD2DBDE:0xE3E8E9;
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
inline void Person::jacket(){studio::jacket(*this,0);}
inline void Person::arm(float side,float vy){
    surface(7);
    const float rightKick=side>0.f?kick:-kick;
    const float pump=move*swing*side;
    const float a=-.114f+.041f*side*(1-move)-(.456f+.209f*run)*pump-.197f*rightKick-
                  air*(side>.0f?.55f:-.48f);
    const float b=a+.292f+move*(.382f+.559f*run)+.29f*kick+
                  air*(.58f+.28f*sat(vy/6.7f));
    const float out=.184f+.058f*move+.193f*kick+.406f*air;
    const V3 shoulder=trunk(side*.176f,1.350f,.001f);
    V3 upper=V3(side*std::sin(out),-std::cos(a)*std::cos(out),-std::sin(a)*std::cos(out));
    V3 lower=safe(V3(side*(.032f-.107f*move+.116f*air),-std::cos(b),-std::sin(b)),upper);
    V3 elbow=shoulder+upper*.298f,wrist=elbow+lower*.255f;
    rig.fitArm(shoulder,elbow,wrist,upper,lower);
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
    studio::sleeve(*this,r,side,0);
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
inline void Person::head(){
    surface(6);
    const V3 center=trunk(0,1.551f,-.019f);
    const float nod=.023f*move*std::cos(2*phase)+.059f*air+.049f*kick;
    const V3 right=V3(std::cos(twist*.23f),0,-std::sin(twist*.23f));
    const V3 front=safe(cross(Y(),right),Z()*(-1.f));
    const V3 back=front*(-std::cos(nod))+Y()*std::sin(nod);
    const V3 up=cross(back,right);
    auto at=[&](float x,float h,float z){return center+right*x+up*(h-1.551f)+back*z;};
    const Ring neck[]={{trunk(0,1.384f,.004f),right*.058f,back*.061f},
        {trunk(0,1.430f,.000f),right*.047f,back*.053f},
        {at(0,1.474f,.017f),right*.045f,back*.051f},
        {at(0,1.513f,.008f),right*.048f,back*.052f}};
    basic(4,14,neck,[&](int,int){return 0xDB9F82;});
    studio::Frame frame{center,right,up,back};
    static const studio::Portrait<false> skinMesh;
    skinMesh.draw(*this,frame);
    studio::groom<studio::Cut::Crop>(*this,frame,[&](bool fringe){surface(fringe?15:14);},0);
}
} // namespace kit7
