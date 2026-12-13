#pragma once
#include <cmath>
#include <initializer_list>

// Third-person draw mesh. Include after the host's V3 and walk7::Body.
// Geometry is in metres. Local +X points right, +Y up, and -Z is forward.
// No buffers are retained per player; rolling and gait are read from Body.
namespace kit7 {
using Sink = void(*)(V3,V3,unsigned);
using Colour = unsigned;
constexpr float pi = 3.14159265358979323846f;
constexpr Colour ice=0xF0F2F1, knit=0xD9E1E4, blue=0x147FA6, trim=0x126889,
    pale=0xB1C6CE, ink=0x334954, skin=0xD7A183, palm=0xD1987C,
    hair=0x242329, shoe=0xE2E6E5, sole=0x38434E;
inline float sat(float x){return std::fmin(1.f,std::fmax(0.f,x));}
inline float smooth(float x){x=sat(x);return x*x*(3.f-2.f*x);}
inline V3 mix(V3 a,V3 b,float w){return a+(b-a)*w;}
inline V3 safe(V3 x,V3 alt){const float l=dot(x,x);return l<1.e-15f?alt:x*(1.f/std::sqrt(l));}
inline V3 X(){return V3(1,0,0);}
inline V3 Y(){return V3(0,1,0);}
inline V3 Z(){return V3(0,0,1);}
inline V3 zero(){return V3(0,0,0);}
struct PV { V3 p{0,0,0}, n{0,0,0}; };
struct Ring { V3 o{0,0,0}, x{1,0,0}, z{0,0,1}; };
struct Dim { float h,w,d,z; };
struct Draw {
    Sink out;
    V3 origin;
    float c,s;
    Draw(Sink emit,V3 centre,float yaw):out(emit),origin(centre),c(std::cos(yaw)),s(std::sin(yaw)){}
    V3 rot(V3 p)const{return V3(p.x*c+p.z*s,p.y,-p.x*s+p.z*c);}
    void put(PV a,Colour m)const{out(origin+rot(a.p),rot(a.n),m);}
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
            const int b=(j+1)%n;
            quad(v[i][j],v[i][b],v[i+1][b],v[i+1][j],paint(i,j));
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
// hexagons. Shared edges, stitches and panels all lie on the SAME sphere.
// Precompute the template once, so the per-frame path only rotates normals.
struct Ball {
    struct Corner{V3 n{0,0,0}; Colour m=0;};
    Corner a[1800*3];
    int used=0;
    void tri(V3 u,V3 v,V3 w,Colour m){
        a[used++]={u,m};
        if(dot(cross(v-u,w-u),u)>0){a[used++]={v,m};a[used++]={w,m};}
        else{a[used++]={w,m};a[used++]={v,m};}
    }
    void face(V3* p,int n,Colour m){
        V3 c=zero();for(int i=0;i<n;i++)c+=p[i];c=unit(c);
        for(int i=0;i<n;i++){
            const V3 u=p[i],v=p[(i+1)%n],mid=unit(u+v);
            for(int j=0;j<2;j++){
                const V3 a0=j?mid:u,b0=j?v:mid;
                const V3 A=unit(a0+c*.019f),B=unit(b0+c*.019f);
                const V3 D=unit(c+A),E=unit(c+B);
                tri(a0,b0,B,0x596369);tri(B,A,a0,0x596369);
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
    void draw(const walk7::Body& b,Sink emit)const{
        const V3 axis=safe(V3(b.shot.z,0,-b.shot.x),V3(-.935896824f,0,.352274233f));
        const float c=std::cos(b.ballRoll),s=std::sin(b.ballRoll);
        for(int j=0;j<used;j++){
            const V3 p=a[j].n;
            const V3 n=p*c+cross(axis,p)*s+axis*((1.f-c)*dot(axis,p));
            emit(b.ball+n*.11f,n,a[j].m);
        }
    }
};

struct Person:Draw {
    float move,run,air,kick,phase,cycle,swing,twist,bob,sway,lean;
    V3 pelvis{0,0,0};
    Person(const walk7::Body& b,Sink emit):Draw(emit,b.feet,b.heading){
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
    const V3 base(side*(.101f+.007f*air)+sway*.18f,lift+roll,-advance);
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
    loft(17,14,r,[&](int i,int j,float x,float z){
        const float fold=std::sin(4.f*j*2*pi/14+.47f*i+side);
        const float fac=1.f+fold*(i>9&&i<14?.045f:.016f);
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
        const float across=side*std::cos(2*pi*(j+.5f)/14);
        if(i>0&&i<4&&across>.68f)return i==3?0x258AB2:0x268AB1;
        if(i>=14)return 0xCAD4D9;
        return i==13?0xD2DBDE:0xE3E8E9;
    });
    sneaker(side,base,pitch,toe);
}
inline void Person::sneaker(float side,V3 base,float pitch,float toe){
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
inline void Person::jacket(){
    const Dim q[]={
        {.847f,.176f,.129f,.002f},{.856f,.179f,.132f,.002f},
        {.886f,.180f,.131f,.002f},{.899f,.184f,.135f,.003f},
        {.931f,.186f,.133f,.003f},{.962f,.181f,.126f,.002f},
        {1.025f,.171f,.118f,.000f},{1.119f,.166f,.115f,-.003f},
        {1.215f,.177f,.120f,-.004f},{1.263f,.181f,.123f,-.002f},
        {1.322f,.190f,.123f,.002f},{1.366f,.203f,.110f,.005f},
        {1.394f,.191f,.087f,.005f},{1.418f,.137f,.076f,.004f},
        {1.431f,.081f,.067f,.004f}};
    Ring r[15];
    for(int i=0;i<15;++i){
        const Dim& t=q[i];
        const V3 c0=trunk(0,t.h,t.z);
        r[i]={c0,trunk(t.w,t.h,t.z)-c0,trunk(0,t.h,t.z+t.d)-c0};
    }
    auto fabric=[&](int i,float a,float b){
        const float w=.015f*std::sin(6*std::atan2(b,a)+.61f*i)*std::fabs(a);
        const float f=1+(i>=3&&i<7?w*1.96f:w*.48f);
        const float slant=(i==9?.039f:i==10?.017f:0.f)*std::fabs(a);
        const float crease=i>2&&i<7?.006f*std::sin(i+a*4+b*2)*std::fabs(a):0.f;
        return r[i].o+(r[i].x*a+r[i].z*b)*f+Y()*(slant+crease);
    };
    loft(15,24,r,[&](int i,int,float a,float b){return fabric(i,a,b);},
        [&](int i,int)->Colour{
            if(i<2)return i==0?0xC1CFD5:knit;
            return ice;
        });
    // The front follows the actual sampled coat, not a floating flat decal.
    auto cloth=[&](float x,float h,float depth=.001f){
        int k=0;while(k<13&&h>q[k+1].h)++k;
        auto get=[&](int i){
            const float a=x/q[i].w;
            const float aa=std::acos(std::fmax(-1.f,std::fmin(1.f,a)))*12/pi;
            const float seg=std::floor(aa),t=aa-seg;
            const float arg=-seg*pi/12,arg1=arg-pi/12;
            return mix(fabric(i,std::cos(arg),std::sin(arg)),fabric(i,std::cos(arg1),std::sin(arg1)),t);
        };
        return mix(get(k),get(k+1),sat((h-q[k].h)/(q[k+1].h-q[k].h)))-Z()*depth;
    };
    const V3 front=Z()*(-1.f);
    for(int i=0;i<14;++i){
        const float h=q[i].h,t=q[i+1].h;
        flat(cloth(-.0032f,h),cloth(.0032f,h),cloth(.0032f,t),cloth(-.0032f,t),front,pale);
    }
    cord(cloth(0,1.309f,.005f),cloth(0,1.343f,.005f),.0041f,ink);
    for(float side:{-1.f,1.f}){
        for(int i=0;i<4;++i){
            float a=(float)i/4,b=(i+1)/4.f;
            V3 A=cloth(side*(.119f+.026f*a),.942f+a*.112f,.002f);
            V3 B=cloth(side*(.119f+.026f*b),.942f+b*.112f,.002f);
            cord(A,B,.00215f,0xABBBC2,5);
        }
    }
    // Two-colour embroidered tab, deliberately without invented tiny text.
    for(int j=0;j<4;++j){
        float x=-.109f+.013f*j,xx=x+.013f;
        flat(cloth(x,1.294f,.0035f),cloth(xx,1.294f,.0035f),cloth(xx,1.324f,.0035f),
             cloth(x,1.324f,.0035f),front,j==0?blue:0xBE4D48);
    }
    for(int i=0;i<3;++i){
        float h=1.301f+i*.006f;
        flat(cloth(-.084f,h,.0047f),cloth(-.069f,h,.0047f),cloth(-.069f,h+.002f,.0047f),
             cloth(-.084f,h+.002f,.0047f),front,0xF4E8DC);
    }
    // A doubled rib collar with fine teal piping along the turned edge.
    const Dim collar[]={{1.397f,.089f,.072f,0},{1.420f,.085f,.071f,0},
        {1.446f,.081f,.068f,0},{1.450f,.082f,.068f,0},{1.456f,.082f,.068f,0},
        {1.460f,.082f,.068f,0},{1.465f,.079f,.066f,0},{1.460f,.065f,.057f,0}};
    Ring cr[8];
    for(int i=0;i<8;++i){
        const Dim &t=collar[i];const V3 o=trunk(0,t.h,0);
        cr[i]={o,trunk(t.w,t.h,0)-o,trunk(0,t.h,t.d)-o};
    }
    loft(8,20,cr,[&](int i,int,float a,float b){
        const float drop=.033f*std::pow(std::fmax(0.f,-b),6.f)*sat(i*.38f);
        return cr[i].o+cr[i].x*a+cr[i].z*b-Y()*drop;
    },[&](int i,int)->Colour{return i==2||i==4?0x428BA4:ice;},false,false);
}
inline void Person::arm(float side,float vy){
    const float rightKick=side>0.f?kick:-kick;
    const float pump=move*swing*side;
    const float a=-.103f-(.456f+.209f*run)*pump-.197f*rightKick-
                  air*(side>.0f?.55f:-.48f);
    const float b=a+.235f+move*(.382f+.559f*run)+.29f*kick+
                  air*(.58f+.28f*sat(vy/6.7f));
    const float out=.149f+.058f*move+.193f*kick+.406f*air;
    const V3 shoulder=trunk(side*.176f,1.350f,.001f);
    const V3 upper=V3(side*std::sin(out),-std::cos(a)*std::cos(out),-std::sin(a)*std::cos(out));
    const V3 lower=safe(V3(side*(.012f-.107f*move+.116f*air),-std::cos(b),-std::sin(b)),upper);
    const V3 elbow=shoulder+upper*.298f,wrist=elbow+lower*.255f;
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
    // The blue insert changes direction at the elbow, leaving a white wedge
    // on each sleeve (0108, 0716 and 0737). Uneven folds break the silhouette.
    loft(17,16,r,[&](int i,int j,float x,float z){
        const float shift[]={0,0,0,0,0,.08f,-.16f,-.47f,-.15f,.08f,.12f,.09f,.06f,.04f,0,0,0};
        const float a0=shift[i]*side,co=std::cos(a0),si=std::sin(a0);
        const float rx=x*co-z*si,rz=x*si+z*co;
        const float along=side*x;
        const float chevron=i==4?.046f*z:(i==6||i==8?.026f*along:0.f);
        const float fold=.028f*std::sin(5.39f*j+1.63f*i+side);
        const float f=1+(i>2&&i<14?fold:0.f);
        return r[i].o+(r[i].x*rx+r[i].z*rz)*f+upper*chevron;
    },[&](int i,int j)->Colour{
        if(i>=13)return i==13?0xCFDBE0:knit;
        const float theta=2*pi*(j+.5f)/16.f,lat=side*std::cos(theta),front=std::sin(theta);
        if(i<4)return ice;
        if(i<6)return blue;
        if(i<13&&lat>0.f&&front<.707f)return blue;
        return ice;
    });
    hand(side,wrist,lower);
}
inline void Person::hand(float side,V3 wrist,V3 axis){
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
    // Generic, non-portrait proportions. Height from the sole to the hair crown
    // is 1.700 m at rest. The upper neck remains inside the jaw at every pose.
    const V3 center=trunk(0,1.551f,-.019f);
    const float nod=.023f*move*std::cos(2*phase)+.059f*air+.049f*kick;
    const V3 right=V3(std::cos(twist*.23f),0,-std::sin(twist*.23f));
    const V3 front=safe(cross(Y(),right),Z()*(-1.f));
    const V3 back=front*(-std::cos(nod))+Y()*std::sin(nod);
    const V3 up=cross(back,right);
    auto at=[&](float x,float h,float z){return center+right*x+up*(h-1.551f)+back*z;};
    const Ring neck[]={{trunk(0,1.384f,.004f),right*.058f,back*.061f},
        {trunk(0,1.430f,.000f),right*.053f,back*.058f},
        {at(0,1.474f,.017f),right*.051f,back*.054f},
        {at(0,1.513f,.008f),right*.055f,back*.054f}};
    basic(4,14,neck,[&](int,int){return 0xC89073;});
    const Dim profile[]={
        {1.466f,.024f,.030f,-.037f},{1.474f,.041f,.049f,-.030f},
        {1.492f,.058f,.067f,-.017f},{1.513f,.067f,.077f,-.008f},
        {1.534f,.073f,.086f,-.002f},{1.552f,.077f,.091f,.001f},
        {1.571f,.078f,.092f,.003f},{1.586f,.078f,.094f,.003f},
        {1.606f,.078f,.095f,.004f},{1.630f,.076f,.091f,.006f},
        {1.650f,.069f,.080f,.007f},{1.669f,.053f,.061f,.007f},
        {1.680f,.028f,.033f,.008f},{1.683f,.010f,.014f,.009f}};
    auto skull=[&](float h){
        int i=0;while(i<12&&profile[i+1].h<h)++i;
        const Dim &a=profile[i],&b=profile[i+1];const float t=sat((h-a.h)/(b.h-a.h));
        return Dim{h,a.w+t*(b.w-a.w),a.d+t*(b.d-a.d),a.z+t*(b.z-a.z)};
    };
    Ring r[14];for(int i=0;i<14;i++){
        const Dim& p=profile[i];r[i]={at(0,p.h,p.z),right*p.w,back*p.d};
    }
    basic(14,24,r,[&](int i,int)->Colour{return i<1?0xCB9379:skin;});
    // Offset from the faceted skin itself, so features cannot float outside
    // the cheek or disappear on a slanted part of the face.
    auto face=[&](float x,float y,float h=.00065f){
        const Dim q=skull(y);
        const float a=std::acos(std::fmax(-1.f,std::fmin(1.f,x/q.w)))*12/pi;
        const float k=std::floor(a),t=a-k;
        const float z=q.z-q.d*(std::sin(k*pi/12)*(1-t)+std::sin((k+1)*pi/12)*t);
        return at(x,y,z-h);
    };
    for(float side:{-1.f,1.f}){
        oval(at(side*.074f,1.548f,.003f),right*.012f,up*.024f,back*.014f,0xCF9377,8,6);
        oval(at(side*.082f,1.548f,.001f),right*.0047f,up*.014f,back*.008f,0xB97962,7,4);
        const float eye=side*.031f;
        for(int i=0;i<6;i++){
            float a=(i-3)/3.f,b=(i-2)/3.f;
            auto lid=[&](float t,float e,float h){return face(eye+t*.013f,1.562f+
                       .0018f*side*t+e*(1-t*t),h);};
            flat(lid(a,.0037f,.0009f),lid(b,.0037f,.0009f),lid(b,-.0026f,.0009f),
                 lid(a,-.0026f,.0009f),front,0xDBC8B7);
            flat(lid(a,.0047f,.0016f),lid(b,.0047f,.0016f),lid(b,.0023f,.0016f),
                 lid(a,.0023f,.0016f),front,0x644237);
            auto brow=[&](float t,float e){return face(eye+t*.018f,1.575f+.0035f*(1-t*t)-
                      .0006f*side*t+e*(1-.32f*std::fabs(t)),.0013f);};
            flat(brow(a,-.0018f),brow(b,-.0018f),brow(b,.0023f),brow(a,.0023f),front,0x4B372E);
        }
        const V3 p=face(eye,1.562f,.0012f);
        oval(p,right*.0043f,up*.0037f,back*.00155f,0x392D28,8,4);
    }
    Ring nose[6];const Dim nq[]={{1.524f,.005f,.003f,0},{1.528f,.012f,.006f,.002f},
        {1.533f,.010f,.010f,.003f},{1.540f,.0075f,.009f,.001f},
        {1.556f,.006f,.005f,0},{1.568f,.004f,.003f,-.001f}};
    for(int i=0;i<6;++i){const Dim &t=nq[i];nose[i]={face(0,t.h,t.z),right*t.w,back*t.d};}
    basic(6,8,nose,[&](int,int){return 0xD69B7D;});
    for(int i=0;i<6;i++){
        const float a=(i-3)/3.f,b=(i-2)/3.f;
        auto lip=[&](float u,float v){return face(u*.018f,1.506f+.00165f*u*u+v*(1-.62f*u*u),.0012f);};
        flat(lip(a,-.0014f),lip(b,-.0014f),lip(b,.0011f),lip(a,.0011f),front,0x905E51);
    }
    // Asymmetric cropped hair follows the skull, not a second hovering sphere.
    Ring hairR[11];for(int i=0;i<11;++i)hairR[i]={at(0,1.544f+i*.015f,.006f),right,back};
    hairR[10].o=at(-.003f,1.700f,.004f);
    loft(11,24,hairR,[&](int i,int j,float x,float z){
        const float f=-z;const float a=2*pi*j/24;
        const float start=1.548f+.063f*f+.017f*f*f+.003f*std::sin(a*5+.43f)+
                          .002f*std::cos(a*9)+.008f*x+.004f*f*std::sin(a*3);
        const float u=(float)i/10.f;
        const float t=1-(1-u)*(1-u);
        const float y=start+(1.699f-start)*t;
        const Dim q=skull(y-.016f*t);
        const float w=.0039f+.005f*std::sin(t*pi)+.0016f*std::sin(8*a+u)*std::sin(t*pi);
        return at((q.w+w)*x-.003f*t,y,(q.d+w)*z+q.z-.003f*t);
    },[&](int i,int j)->Colour{
        if(i==0)return 0x302C2D;
        if((j+3)%7==0&&i<8)return 0x2B292D;
        return hair;
    },false,true);
}
} // namespace kit7

inline void makeAvatar7(const walk7::Body& body, void(*emit)(V3 pos,V3 normal,unsigned rgb)){
    if(!emit)return;
    if(!body.first&&body.lagDist>.92f){kit7::Person avatar(body,emit);(void)avatar;}
    if(body.room==0){static const kit7::Ball ball;ball.draw(body,emit);}
}
