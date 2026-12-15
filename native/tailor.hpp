#pragma once
namespace studio {
// A single pattern, graded to the three shoulder widths. The yoke is cut
// into the body, not drawn on a separate plane. Weave coordinates use the
// rest pattern so turning or bending never switches fabric at a joint.
template<class Person> void jacket(Person& d,int cut){
    const unsigned white=cut==2?0xF9FAFB:0xF1F4F4;
    const unsigned sea=cut==0?0x147FA6:cut==1?0x327CC4:0x2786AC;
    const unsigned dark=cut==0?0x185974:cut==1?0x233E70:0x40567F;
    const unsigned ribbon=cut==1?0x7BDEF0:0x8DCED8;
    const float scale=cut==2?.888f:cut==1?.944f:1.f;
    const float motion=d.rig.cloth.hem.x;
    const V3 up(0,1,0),back(0,0,1),front(0,0,-1);
    struct CutRow{float h,w,d,z;};
    const CutRow q[]={
        {.847f,.175f,.128f,.002f},{.852f,.178f,.131f,.002f},
        {.859f,.178f,.131f,.002f},{.864f,.179f,.131f,.002f},
        {.883f,.179f,.131f,.002f},{.893f,.184f,.135f,.002f},
        {.909f,.188f,.137f,.003f},{.932f,.184f,.132f,.003f},
        {.964f,.180f,.125f,.002f},{1.016f,.172f,.118f,.000f},
        {1.078f,.166f,.115f,-.002f},{1.155f,.166f,.115f,-.003f},
        {1.212f,.174f,.119f,-.004f},{1.259f,.181f,.122f,-.002f},
        {1.302f,.186f,.123f,.001f},{1.335f,.190f,.120f,.003f},
        {1.341f,.191f,.119f,.003f},{1.348f,.193f,.117f,.004f},
        {1.353f,.194f,.115f,.004f},{1.369f,.197f,.107f,.005f},
        {1.387f,.190f,.094f,.005f},{1.401f,.173f,.085f,.005f},
        {1.416f,.130f,.076f,.004f},{1.430f,.079f,.066f,.003f}};
    constexpr int M=24,N=48;
    auto cutPoint=[&](int i,float a){
        float x=sinf(a),z=-cosf(a),l=fabsf(x),side=l*l;
        float fit=1+(scale-1)*ease((i-4)/6.f);
        float top=(i>=14&&i<=20)?(i==14?.55f:i==20?.34f:1.f):0.f;
        float yoke=(.018f*side-.004f*(1-l)-.045f*std::max(z,0.f))*top;
        float fall=(.005f+.011f*(1-scale)*8.f)*side*ease((i-16)/4.f);
        float band=ease((i-3)/3.f)*(1-ease((i-7)/5.f));
        float ripple=(.024f*sinf(5*a+.91f*i)+.015f*cosf(8*a-.68f*i+.9f))*band;
        float fold=.008f*cosf(6*a+i*.67f)*ease((i-3)/4.f)+ripple;
        float move=motion*(1-ease(i/10.f));
        float f=1+fold*(.48f+.52f*l)+.021f*move;
        float h=q[i].h+yoke-fall+.0065f*band*sinf(4*a+i)+move*(.008f+.005f*x);
        return d.trunk(q[i].w*fit*x*f,h,q[i].z+q[i].d*(.48f+.52f*fit)*z*f+move*.008f);
    };
    Sample v[M][N+1];
    for(int i=0;i<M;i++)for(int j=0;j<=N;j++){
        float a=2*pi*j/N;
        v[i][j]={cutPoint(i,a),{},0,{11.5f*j/N,12.5f*(q[M-1].h-q[i].h)}};
    }
    for(int i=0;i<M;i++)for(int j=0;j<=N;j++){
        V3 u=v[i][(j+1)%N].p-v[i][(j+N-1)%N].p;
        V3 w=v[std::min(i+1,M-1)][j].p-v[std::max(i-1,0)][j].p;
        v[i][j].n=norm(cross(w,u),front);
    }
    d.surface(7);
    for(int i=0;i<M-1;i++)for(int j=0;j<N;j++){
        float a=2*pi*(j+.5f)/N,side=fabsf(sinf(a));
        unsigned paint=white;
        if(i==0||i==4)paint=0xBACCD3;
        if(i==1||i==3)paint=0xDFE7EA;
        if(i==2)paint=sea;
        if(i>=5&&i<14&&side>.969f)paint=i==5?dark:sea;
        if(i==15)paint=sea;
        if(i==17)paint=dark;
        if(i==18||i==19)paint=sea;
        if(i==20)paint=ribbon;
        if(i==21&&side>.83f)paint=sea;
        auto pt=[&](int k,int l){auto t=v[k][l];t.c=paint;return t;};
        facet(d,pt(i,j),pt(i,j+1),pt(i+1,j+1));facet(d,pt(i+1,j+1),pt(i+1,j),pt(i,j));
    }
    for(int i:{0,M-1})for(int j=0;j<N;++j){
        V3 n=i==0?up*(-1.f):up;
        d.tri({d.trunk(0,q[i].h,q[i].z),n},{v[i][j].p,n},{v[i][j+1].p,n},i==0?0xA6B9C3:0xB1C6D0);
    }
    // Interpolate along the actual deformed cut for the zipper and pockets.
    auto cloth=[&](float x,float h,float depth){
        int k=0;while(k<M-2&&q[k+1].h<h)++k;
        auto row=[&](int i){
            float w=q[i].w*(1+(scale-1)*ease((i-4)/6.f));
            float a=asinf(std::clamp(x/w,-.995f,.995f));
            float u=(a<0?a+2*pi:a)*(N/(2*pi));
            int j=std::min(N-1,int(u));
            return lerp(v[i][j].p,v[i][j+1].p,u-j);
        };
        return lerp(row(k),row(k+1),clip((h-q[k].h)/(q[k+1].h-q[k].h)))+front*depth;
    };
    for(int i=0;i<M-1;++i){
        auto tape=[&](float a,float b,unsigned rgb,float e){
            d.flat(cloth(a,q[i].h,e),cloth(b,q[i].h,e),cloth(b,q[i+1].h,e),cloth(a,q[i+1].h,e),front,rgb);
        };
        tape(-.0075f,-.0025f,0xDEE6E9,.0015f);tape(.0025f,.0075f,0xF4F7F6,.0015f);
        tape(-.0025f,.0025f,0x76919F,.0018f);
        tape(-.0011f,.0011f,0xC3D0D3,.0023f);
    }
    auto slider=cloth(0,1.384f,.006f);
    d.oval(slider,.0076f,.0092f,.0046f,0x415C6A,10,6);
    for(float s:{-1.f,1.f}){
        auto pull=[&](float t){return cloth(s*(.004f-.001f*t)+.004f*t,1.382f-.031f*t,.009f+.003f*t);};
        seam<5>(d,pull,.00145f,0x304958);
        d.cord(pull(1),cloth(.004f,1.35f,.012f),.0022f,dark);
        auto welt=[&](float t,float u,float depth){return cloth(s*scale*(.105f+.034f*t+u),.936f+.126f*t,depth);};
        sheet<12,4>(d,[&](float t,float u){
            return Sample{welt(t,(u-.5f)*.016f,.0018f+.0022f*sinf(u*pi)),front,tone(0xB7C9CF,0xF8FAFA,sinf(pi*u))};
        });
        seam<12>(d,[&](float t){return welt(t,-.007f,.0032f);},.00143f,dark);
        d.oval(welt(.937f,-.005f,.0047f),.0034f,.0086f,.0022f,sea,8,4);
    }
    // Bound badge, with the campus' original three bars.
    d.surface(8);
    for(int j=0;j<12;++j){
        float a=-.106f*scale+.00465f*j,b=a+.00465f;
        auto patch=[&](float h,float k,float off,unsigned color){
            d.flat(cloth(a,h,off),cloth(b,h,off),cloth(b,k,off),cloth(a,k,off),front,color);
        };
        patch(1.285f,1.319f,.0029f,0xF8FAF9);
        patch(1.287f,1.317f,.0039f,j<3?sea:0xCE4348);
        if(j>=5&&j<=9)for(int k=0;k<3;++k)patch(1.294f+k*.006f,1.296f+k*.006f,.0048f,0xFFF5E1);
    }
    d.surface(7);
    // Standing rib collar: inner lining and a rolled, double-striped edge.
    constexpr CutRow collar[]={{1.398f,.089f,.073f,0},{1.423f,.086f,.072f,0},
        {1.444f,.082f,.069f,0},{1.449f,.082f,.069f,0},{1.454f,.082f,.069f,0},
        {1.459f,.082f,.069f,0},{1.463f,.081f,.068f,0},{1.465f,.078f,.065f,0},
        {1.461f,.074f,.061f,0},{1.428f,.069f,.057f,0}};
    auto neck=[&](int i,float a){
        float x=sinf(a),z=-cosf(a);
        float drop=.034f*powf(std::max(0.f,-z),5.f)*clip(i*.41f);
        return d.trunk(x*collar[i].w,collar[i].h-drop,z*collar[i].d);
    };
    for(int j=0;j<40;++j)for(int i=0;i<9;++i){
        auto pt=[&](int row,int col){
            float a=2*pi*col/40;
            V3 p=neck(row,a),n=norm(cross(neck(std::min(9,row+1),a)-neck(std::max(0,row-1),a),neck(row,a+.01f)-neck(row,a-.01f)),up);
            unsigned rgb=i==2?sea:i==4?dark:i==8?0x97B7C6:white;
            return Sample{p,n,rgb,{col*.14f,(collar[row].h-1.398f)*12.5f}};
        };
        facet(d,pt(i,j),pt(i,j+1),pt(i+1,j+1));facet(d,pt(i+1,j+1),pt(i+1,j),pt(i,j));
    }
}
} // namespace studio
