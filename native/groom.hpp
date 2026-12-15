#pragma once
namespace studio {
enum class Cut { Crop, Bob, Pearl };
// The three cuts use the same scalp parameterisation. Longitude 0 faces
// forward. The crown and each curved lock have separate shading normals.
template<Cut cut,class Draw,class Select> void groom(Draw& d,Frame F,Select select,float motion){
    constexpr bool shortHair=cut==Cut::Crop,bob=cut==Cut::Bob,pearl=cut==Cut::Pearl;
    constexpr float W=shortHair?.0845f:bob?.107f:.091f;
    constexpr float H=shortHair?.137f:bob?.144f:.130f;
    constexpr float D=shortHair?.1005f:bob?.120f:.107f;
    constexpr unsigned root=shortHair?0x241F27:bob?0x302343:0xB5ADCE;
    constexpr unsigned mass=shortHair?0x383139:bob?0x48386B:0xDFD9EE;
    constexpr unsigned silk=shortHair?0x554741:bob?0x7461A0:0xFFFCFF;
    constexpr unsigned low=shortHair?0x29242D:bob?0x41315F:0xC8C1DE;
    auto scalp=[&](float a,float v,float offset){
        float l=std::min(pi*.5f,v),r=sinf(l),drop=std::max(v-pi*.5f,0.f);
        float taper=shortHair?1-.21f*drop-.49f*drop*drop:bob?1+.032f*sinf(4*drop)-.101f*drop*drop:1+.120f*drop;
        float roll=sinf(a)*r*(W+offset)*taper;
        float lift=(H+offset)*cosf(l)-drop*(shortHair?.114f:.130f);
        float back=.006f-cosf(a)*r*(D+offset)*taper+drop*(shortHair?-.008f:bob?.014f:.038f);
        return F(roll-(shortHair?.012f:.005f)*(1-r),lift,back);
    };
    auto endAt=[&](float a){
        float c=cosf(a),s=sinf(a);
        if(shortHair)return 1.041f+.418f*ease((1-c)/.78f)+.483f*ease((.13f-c)/.83f)+.036f*sinf(4*a+.2f)+.011f*s;
        return 1.045f+(bob?1.349f:1.12f)*ease((1-c)/.56f)+.038f*sinf(6*a);
    };
    select(false);
    sheet<14,56>(d,[&](float t,float u){
        float a=u*2*pi,h=endAt(a)*t;
        V3 p=scalp(a,h,0);
        return Sample{p,p-F.o,tone(mass,root,ease((t-.38f)/.62f))};
    },true,.38f);
    // Sweep the surface away from an off-centre part. The hairline, nape and
    // sideburns have different lengths; no horizontal cut across the back.
    auto lock=[&](float a,float width,float tip,float turn,float seed,float start,float rise,bool bang){
        auto point=[&](float t,float u){
            u=u*2-1;
            float pinch=clip((t-(bang?.59f:.65f))/(bang?.41f:.35f));
            float fall=1-.991f*pinch*pinch*(1.82f-.82f*pinch);
            float ridge=1-u*u,swirl=sinf(t*pi);
            float at=a+turn*(.36f*swirl+.96f*t*t)+width*u*fall;
            at+=swirl*(shortHair?.18f:.103f)*sinf(seed*.7f+.74f)-.065f*swirl;
            if(shortHair)at-=.21f*swirl*(bang?1.f:.68f);
            if(pearl&&bang)at+=.146f*swirl-.065f*t;
            if(bob&&!bang)at+=.087f*sinf(4.3f*t+seed)*swirl;
            float v=start+(tip-start)*t;
            if(bob&&!bang)v-=.072f*pinch*pinch;
            if(shortHair&&!bang)v-=.082f*pinch;
            float offset=.001f+(.002f+.007f*ridge+rise)*(.5f+.5f*swirl)
                        +.0022f*sinf(seed)*swirl+.001f*ridge;
            if(shortHair){
                offset+=.008f*swirl*(.46f+.54f*ridge)+.002f*cosf(seed*4)*t;
                offset-=.0041f*ease((v-1.40f)/.48f);
            }
            offset+=.0008f*sinf(u*5.4f+seed)*swirl;
            if(!bang)offset+=motion*t*t*.005f;
            if(bob&&bang)offset+=.003f*swirl;
            if(pearl&&bang)offset+=.002f*sinf(pi*t);
            V3 p=scalp(at,v,offset);
            if(bob&&!bang)p=p+F.z*(motion*t*t*.017f);
            V3 n=F.x*sinf(at)*sinf(std::min(v,pi*.5f))-F.z*cosf(at)*sinf(std::min(v,pi*.5f))+F.y*cosf(std::min(v,pi*.5f));
            float shine=.25f+.25f*sinf(seed*5.61f);
            float ribbon=expf(-powf((v-.886f+.13f*cosf(2*at)+.025f*sinf(seed))/.141f,2.f));
            unsigned col=tone(low,mass,.16f+.69f*ridge+.12f*sinf(seed));
            col=tone(col,silk,(.14f+.40f*shine+.28f*ribbon)*ridge);
            col=tone(col,root,(shortHair?.45f:.2f)*ease((t-.71f)/.29f));
            if(bob)col=tone(col,0x896FB5,.26f*ease((t-.61f)/.39f)*ridge);
            col=tone(col,silk,.11f*swirl*(.5f+.5f*sinf(8.2f*u+seed))*ridge);
            return Sample{p,n,col};
        };
        sheet<14,6>(d,point,false,shortHair?.53f:.47f);
    };
    int n=shortHair?22:18;
    for(int i=0;i<n;++i){
        float f=(i+.5f)/n,a=1.00f+f*(2*pi-2.00f),s=sinf(a)>0?1.f:-1.f;
        float seed=i*2.39996f+.14f;
        float tip=endAt(a)+(shortHair?.148f:.228f)+(shortHair?.056f:.127f)*sinf(seed);
        if(pearl)tip+=.32f+.13f*cosf(2*seed);
        if(shortHair&&fabsf(cosf(a))<.23f)tip-=.10f;
        lock(a,(shortHair?.185f:.235f)+.021f*cosf(seed),tip,.079f*s+.071f*sinf(seed),seed,.063f,.0027f,false);
    }
    if(shortHair){
        for(int j=0;j<12;++j){
            float a=1.13f+j*.363f,seed=3.84f*j;
            lock(a,.168f,endAt(a)-.066f+.125f*cosf(seed),-.291f+.073f*sinf(seed),seed,.071f,.0088f,false);
        }
    }
    select(true);
    // Hand-placed guide angles make the fringe asymmetrical, with smaller
    // secondary locks over the main part. All tips remain above the pupils.
    struct Guide{float start,width,end,turn,rise;};
    constexpr Guide crop[]={
        {-1.22f,.229f,1.726f,-.045f,.002f},{-.986f,.235f,1.469f,-.183f,.003f},
        {-.800f,.252f,1.411f,-.245f,.005f},{-.588f,.244f,1.367f,-.132f,.005f},
        {-.417f,.244f,1.419f,-.108f,.005f},{-.191f,.276f,1.286f,-.047f,.008f},
        { .010f,.232f,1.360f,-.16f,.009f},{ .244f,.288f,1.435f,-.263f,.007f},
        { .397f,.192f,1.311f,-.061f,.005f},{ .619f,.251f,1.336f,.116f,.005f},
        { .877f,.251f,1.427f,.166f,.008f},{1.16f,.212f,1.686f,.191f,.002f},
        { .163f,.275f,1.354f,-.614f,.012f},{-.301f,.224f,1.384f,-.479f,.009f},
        { .55f,.183f,1.18f,.338f,.008f},
        { .114f,.103f,1.331f,.072f,.014f},{-.176f,.106f,1.409f,-.151f,.012f},
        { .642f,.079f,1.38f,.126f,.012f},{-.319f,.111f,1.403f,-.591f,.011f}};
    constexpr Guide fringe[]={
        {-1.155f,.182f,2.35f,-.054f,.002f},{-.946f,.191f,2.23f,-.16f,.006f},
        {-.756f,.221f,1.787f,-.236f,.003f},{-.556f,.225f,1.411f,-.24f,.003f},
        {-.353f,.218f,1.351f,-.228f,.005f},{-.161f,.189f,1.4f,-.168f,.005f},
        { .035f,.238f,1.464f,-.126f,.007f},{ .193f,.179f,1.357f,.104f,.003f},
        { .370f,.242f,1.341f,.255f,.005f},{.617f,.224f,1.45f,.248f,.005f},
        { .815f,.186f,1.878f,.182f,.007f},{1.042f,.22f,2.436f,.16f,.005f},
        { .016f,.128f,1.314f,-.346f,.010f},{.370f,.131f,1.208f,.39f,.009f}};
    int j=0;
    auto guide=[&](Guide g){
        float t=g.end;
        if(pearl){
            t+=.062f+.063f*sinf(3.8f*j);
            if(j>2&&j<10)g.turn+=.083f;
        }
        if(bob&&j>2&&j<10)g.turn-=.041f;
        lock(g.start,g.width,t,g.turn,j*1.832f+.57f,.059f,g.rise,true);++j;
    };
    if(shortHair)for(auto g:crop)guide(g);else for(auto g:fringe)guide(g);
    if(bob){
        guide({-.39f,.122f,1.436f,-.102f,.010f});
        guide({.25f,.107f,1.395f,.164f,.012f});
        guide({.67f,.117f,1.645f,.195f,.008f});
    }
    if(pearl){
        guide({-.44f,.139f,1.381f,-.286f,.009f});
        guide({.62f,.106f,1.547f,.147f,.009f});
        guide({-.07f,.122f,1.236f,.323f,.012f});
    }
    if(shortHair)for(float s:{-1.f,1.f}){
        auto cowlick=[&](float t){return F(-.013f+s*.058f*t,.132f+.025f*sinf(t*2.64f),.024f+.015f*s-.046f*t);};
        pipe<10,6>(d,cowlick,[](float t){return .0065f*(1-.986f*t);},mass,F.z,.55f);
    }
}
// A bob's ribbon is folded cloth, not a pair of spheres. The two sides
// share a knot, a turned rim and an independently moving swallowtail.
template<class Draw> void ribbon(Draw& d,Frame f,float swing,float lift){
    V3 o=f(.079f,.012f,.101f),x=f.x*.87f-f.z*.493f,y=f.y,z=f.x*.493f+f.z*.87f;
    for(float s:{-1.f,1.f}){
        auto loop=[&](float t,float u){
            float a=pi*2*u,v=sinf(a);
            float fold=.009f*(1-t)*cosf(2*a)+(.009f+.002f*t)*cosf(a);
            V3 p=o+x*(s*t*(.067f-.007f*v*v))+y*(.014f*s*t+(.009f+.025f*t)*v)+z*(fold+.013f*sinf(pi*t));
            V3 n=y*v+z*cosf(a)+x*(s*.27f);
            return Sample{p,n,tone(0xB7294C,0xFF7065,.32f+.40f*cosf(a)+.29f*sinf(t*pi))};
        };
        sheet<8,12>(d,loop,true,.47f);
        // Rounded return around the folded outside edge.
        pipe<18,5>(d,[&](float t){return loop(1,t).p;},[](float){return .00155f;},0xFF9380,x);
        sheet<1,12>(d,[&](float t,float u){auto q=loop(1,u);q.p=lerp(q.p,o+x*(s*.067f)+y*(s*.014f),t);q.n=x*s;q.c=0xAC2747;return q;},true);
        auto tail=[&](float t,float u){
            float v=2*u-1,notch=.015f*(1-fabsf(v))*ease((t-.82f)/.18f);
            V3 p=o+x*(s*.042f*sinf(1.95f*t)+v*(.009f+.008f*t)+.021f*t*t*swing)
                -y*(t*(.135f+s*.021f)-notch)+z*(.012f+.021f*sinf(t*3.31f)+.038f*t*t*lift+.0034f*(1-v*v));
            return Sample{p,z,tone(0xC43151,0xFC625F,.88f-.6f*v*v)};
        };
        sheet<14,6>(d,tail);
        sheet<1,6>(d,[&](float t,float u){auto q=tail(.77f+.036f*t,u);q.p=q.p+z*.0011f;q.c=0xFFD181;return q;});
    }
    d.oval(o+z*.012f,x*.016f,y*.018f,z*.013f,0xBA2B45,12,6);
    d.oval(o+z*.021f,x*.012f,y*.013f,z*.006f,0xFFBC55,12,6);
    d.oval(o+z*.026f,x*.007f,y*.008f,z*.004f,0xFFF1BF,12,5);
}
} // namespace studio
