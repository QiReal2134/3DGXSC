inline void Person::head(){
    const float nod=-.016f+.023f*move*cosf(phase*2)+.061f*air+.046f*kick;
    V3 o=trunk(0,1.573f,-.024f),x(cosf(.29f*twist),0,-sinf(.29f*twist));
    V3 z=cross(x,Y())*cosf(nod)+Y()*sinf(nod),y=cross(z,x);
    auto p=[&](float a,float h,float b){return o+x*a+y*h+z*b;};
    model.bind(3,trunk(0,1.41f,0));
    piece(Piece::NeckSkin);
    Ring neck[]={
        {trunk(0,1.399f,0),x*.066f,z*.054f},
        {trunk(0,1.427f,0),x*.047f,z*.043f},
        {trunk(0,1.447f,-.003f),x*.037f,z*.036f},
        {trunk(0,1.475f,-.006f),x*.034f,z*.034f},
        {p(0,-.072f,.017f),x*.038f,z*.038f},
        {p(0,-.045f,.009f),x*.045f,z*.042f}};
    basic(6,20,neck,[&](int i,int){return i==3?0xF7D7CA:skin;});
    model.bind(4,p(0,-.086f,0));
    piece(Piece::FaceSkin);
    // Soft tissue profile: chin, jaw, cheekbone, temple and cranium.
    const Dim q[]={{-.100f,.003f,.006f,-.058f},{-.098f,.0155f,.019f,-.047f},
      {-.093f,.0255f,.033f,-.036f},{-.083f,.0375f,.05f,-.0225f},
      {-.066f,.052f,.067f,-.010f},{-.047f,.064f,.080f,-.0025f},
      {-.026f,.071f,.087f,.001f},{-.008f,.073f,.091f,.002f},{.011f,.074f,.093f,.003f},
      {.032f,.075f,.092f,.004f},{.055f,.073f,.089f,.005f},{.078f,.065f,.078f,.007f},
      {.093f,.052f,.066f,.008f},{.108f,.031f,.04f,.011f},{.114f,.003f,.004f,.01f}};
    auto profile=[&](float h){
        int i=0;while(i<13&&h>q[i+1].h)i++;
        float step=q[i+1].h-q[i].h,t=sat((h-q[i].h)/step);
        auto curve=[&](float Dim::*member){
            int l=i?i-1:0,r=std::min(i+2,14);
            float a=q[i].*member,b=q[i+1].*member;
            float d=(b-q[l].*member)*step/(q[i+1].h-q[l].h);
            float e=(q[r].*member-a)*step/(q[r].h-q[i].h);
            return a+(b-a)*smooth(t)+t*(1-t)*((1-t)*d-t*e);
        };
        return Dim{h,curve(&Dim::w),curve(&Dim::d),curve(&Dim::z)};
    };
    auto relief=[](float a,float h){
        float u=fabsf(a);
        auto g=[&](float cx,float cy,float w,float v){
            float r=(u-cx)/w,t=(h-cy)/v;return expf(-r*r-t*t);
        };
        return .0067f*g(0,-.020f,.0105f,.027f)+.0089f*g(0,-.038f,.010f,.009f)
            +.0027f*g(.008f,-.043f,.006f,.005f)+.0031f*g(.036f,-.034f,.019f,.017f)
            -.0035f*g(.033f,-.008f,.020f,.014f)+.003f*g(.03f,.012f,.026f,.01f)
            +.0037f*g(0,-.062f,.024f,.012f)+.0037f*g(0,-.092f,.017f,.01f);
    };
    auto face=[&](float a,float h,float d){
        Dim r=profile(h);float t=a/r.w;
        return p(a,h,r.z-r.d*sqrtf(sat(1-t*t))-relief(a,h)-d);
    };
    auto skull=[&](float a,float h){
        Dim r=profile(h);float u=r.w*sinf(a);
        return V3(u,h,r.z-r.d*cosf(a)-(cosf(a)>0?relief(u,h):0.f));
    };
    // Nonuniform sampling concentrates vertices around the nose and eyelids.
    // Sculpt once in local coordinates. The cached data never captures a
    // pose, camera or world origin, so reflections use the same surface.
    struct Face {PV pos[51][65]; Colour rgb[51][65];};
    static const Face rest=[&](){
    Face cache;auto& grid=cache.pos;auto& tones=cache.rgb;
    for(int i=0;i<=50;i++)for(int k=0;k<=64;k++){
        float h=-.100f+.214f*i/50, t=(k-32)/32.f,a=pi*t*(.43f+.57f*t*t);
        V3 u=skull(a+.002f,h)-skull(a-.002f,h),v=skull(a,h+.001f)-skull(a,h-.001f);
        grid[i][k]={skull(a,h),safe(cross(v,u),V3(0,0,-1))};
        float cheek=expf(-powf((fabsf(a)-.66f)/.29f,2)-powf((h+.033f)/.012f,2));
        float lip=expf(-powf(a/.41f,2)-powf((h+.062f)/.009f,2));
        tones[i][k]=0xFF0000u|(unsigned(227-17*cheek-11*lip)<<8)|unsigned(217-10*cheek-6*lip);

    }
    return cache;}();
    PV grid[51][65];auto& tones=rest.rgb;
    auto direction=[&](V3 a){return x*a.x+y*a.y+z*a.z;};
    for(int i=0;i<=50;i++)for(int k=0;k<=64;k++){
        const auto& v=rest.pos[i][k];grid[i][k]={o+direction(v.p),direction(v.n)};
    }
    for(int i=0;i<50;i++)for(int k=0;k<64;k++){
        auto putFace=[&](int l,int j){put(grid[l][j],tones[l][j]);};
        putFace(i,k);putFace(i+1,k);putFace(i+1,k+1);
        putFace(i,k);putFace(i+1,k+1);putFace(i,k+1);
    }
    const Colour line=0x392F4D;
    for(float s:{-1.f,1.f}){
        piece(Piece::FaceSkin);
        oval(p(s*.071f,-.029f,.002f),x*.012f,y*.025f,z*.014f,skin);
#include "eye.inc"
#include "brow.inc"
        piece(Piece::FaceSkin);
        cord(face(s*.0045f,-.044f,.0005f),face(s*.007f,-.043f,.00055f),.00035f,0xDA9E95,5);
#include "mouth.inc"
    }
#include "hair.inc"
}
