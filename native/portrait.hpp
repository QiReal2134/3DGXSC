#pragma once
namespace studio {
// Chin through crown. Both faces share the topology; the second cut has a
// broader cranium and a shorter midface. Sockets and the nose deform the
// skin itself, so that nothing can detach when viewed from the side.
template<bool Aoi> struct Portrait{
    struct Level{float y,w,d,z;};
    static constexpr Level head[]={
        {-.096f,.002f,.004f,-.052f},{-.093f,.018f,.022f,-.043f},
        {-.086f,.031f,.036f,-.034f},{-.074f,.045f,.055f,-.021f},
        {-.054f,.059f,.071f,-.012f},{-.032f,.069f,.082f,-.005f},
        {-.012f,.075f,.089f,-.001f},{.012f,.077f,.094f,.002f},
        {.037f,.078f,.094f,.004f},{.061f,.076f,.091f,.005f},
        {.084f,.069f,.081f,.007f},{.104f,.052f,.064f,.008f},
        {.119f,.031f,.039f,.009f},{.126f,.001f,.002f,.009f}};
    static constexpr int rows=42,columns=60;
    static constexpr unsigned skin=Aoi?0xFFE1CD:0xEAB298;
    static constexpr float ex=Aoi?.038f:.031f,ey=Aoi?-.012f:.0020f;
    static Level section(float h){
        int i=0;while(i<12&&head[i+1].y<h)++i;
        auto& a=head[i];auto& b=head[i+1];auto& l=head[i?i-1:i];auto& r=head[std::min(13,i+2)];
        float step=b.y-a.y,t=clip((h-a.y)/step);
        auto value=[&](float Level::*m){
            float p=a.*m,q=b.*m;
            float v=(q-l.*m)*step/(b.y-l.y),w=(r.*m-p)*step/(r.y-a.y);
            return p+(q-p)*ease(t)+t*(1-t)*((1-t)*v-t*w);
        };
        return {h,value(&Level::w)*(Aoi?1.19f:1.f),value(&Level::d)*(Aoi?1.07f:1.f),value(&Level::z)};
    }
    static float relief(float x,float h){
        x=fabsf(x);
        auto g=[&](float cx,float cy,float rx,float ry){
            float a=(x-cx)/rx,b=(h-cy)/ry;return expf(-a*a-b*b);
        };
        float tip=Aoi?-.036f:-.031f;
        float nose=.0071f*g(0,tip+.018f,.0105f,.027f)+.0096f*g(0,tip,.010f,.010f)
                  +.0026f*g(.0095f,tip-.004f,.006f,.006f);
        return nose*(Aoi?.47f:1.f)-.0037f*g(ex,ey,.020f,.012f)
            +.0034f*g(ex,ey+.016f,.024f,.012f)+.0046f*g(ex+.004f,ey-.023f,.022f,.015f)
            +.0044f*g(0,-.055f,.025f,.011f)+.0034f*g(0,-.084f,.019f,.011f);
    }
    static V3 local(float a,float h){
        Level l=section(h);float x=l.w*sinf(a),c=cosf(a);
        return {x,h,l.z-l.d*c-(c>0?relief(x,h)*ease(c*3.f):0.f)};
    }
    Sample base[rows+1][columns+1];
    Portrait(){
        for(int i=0;i<=rows;++i)for(int j=0;j<=columns;++j){
            float t=(2.f*j-columns)/columns,a=pi*t*(.42f+.58f*t*t);
            float h=-.096f+.222f*i/rows;
            V3 p=local(a,h);
            V3 u=local(a+.002f,h)-local(a-.002f,h),v=local(a,h+.00075f)-local(a,h-.00075f);
            V3 n=norm(cross(v,u),{0,1,0});
            float l=(fabsf(a)-.64f)/.29f,k=(h-ey+.022f)/.013f;
            unsigned rgb=tone(skin,Aoi?0xFF9B9D:0xCF7E70,(Aoi?.45f:.25f)*expf(-l*l-k*k));
            rgb=tone(rgb,Aoi?0xD29183:0xB77763,.48f*ease((-h-.070f)/.028f)+.27f*ease((h-.035f)/.035f));
            base[i][j]={p,n,rgb};
        }
    }
    template<class Draw> void draw(Draw& d,Frame F)const{
        auto x=F.x,y=F.y,z=F.z;const V3 forward=z*(-1);
        d.surface(5);
        Sample row[2][columns+1];
        for(int i=0;i<=rows;++i){
            auto& now=row[i%2];auto& prev=row[1-i%2];
            for(int j=0;j<=columns;++j){
                const auto& b=base[i][j];
                now[j]={F.o+F.dir(b.p),F.dir(b.n),b.c};
                if(i&&j){
                    facet(d,prev[j-1],now[j-1],now[j]);facet(d,prev[j-1],now[j],prev[j]);
                }
            }
        }
        auto face=[&](float a,float h,float e){
            Level l=section(h);
            return F(a,h,l.z-l.d*sqrtf(clip(1-a*a/(l.w*l.w)))-relief(a,h)-e);
        };
        for(float s:{-1.f,1.f}){
            d.surface(5);
            float ear=Aoi?.087f:.074f;
            d.oval(F(s*ear,-.010f,.001f),x*.013f,y*.0235f,z*.014f,skin,12,7);
            d.oval(F(s*(ear+.008f),-.010f,-.003f),x*.0057f,y*.016f,z*.0095f,Aoi?0xDA9D92:0xC47F6A,10,5);
            seam<9>(d,[&](float t){float a=pi*(1.31f*t-.3f);return F(s*(ear+.012f),-.01f+.012f*sinf(a),-.0063f-.005f*cosf(a));},.00175f,skin);
            if(!Aoi)d.oval(face(s*.0068f,-.0361f,.00022f),x*.0018f,y*.00061f,z*.00042f,0x995E50,8,4);
            d.surface(s<0?0:1);
            float w=Aoi?.0233f:.0167f,H=Aoi?.0172f:.0081f;
            V3 gaze=norm(forward+x*(s*.28f),forward);
            unsigned line=Aoi?0x281C40:0x442D2C;
            auto eye=[&](float u,float v,float offset){
                float bulge=(Aoi?.0042f:.00265f)*(1-.79f*u*u-.38f*v*v);
                return face(s*(ex+u*w),ey+v*H+u*(Aoi?.0027f:.0017f),.001f+bulge+offset);
            };
            auto edge=[](float u){return powf(clip(1-u*u),Aoi?.62f:.81f);};
            auto bound=[&](float u,float v,float e=0.f){return eye(u,v*edge(u),e);};
            for(int j=0;j<24;++j){
                float a=j/12.f-1,b=(j+1)/12.f-1;
                for(int k=0;k<5;++k){
                    float c=-.80f+k*.36f,f=c+.36f;
                    d.quad({bound(a,c),gaze},{bound(b,c),gaze},{bound(b,f),gaze},{bound(a,f),gaze},
                        tone(0xFFFAF7,Aoi?0xB8A8CA:0xD2B4A5,ease((k-2)*.46f)));
                }
                auto top=[&](float u){return bound(u,1,.00055f)+y*((Aoi?.0038f:.0020f)*(.25f+.51f*edge(u)+.42f*u));};
                d.quad({bound(a,1,.00024f),gaze},{bound(b,1,.00024f),gaze},{top(b),gaze},{top(a),gaze},line);
                auto bottom=[&](float u){return bound(u,-.80f,.00014f)-y*((Aoi?.00125f:.00076f)*(.6f+.44f*u));};
                d.quad({bound(a,-.8f),gaze},{bound(b,-.8f),gaze},{bottom(b),gaze},{bottom(a),gaze},Aoi?0x82516A:0x9D6151);
            }
            // Radial tones on the curved cornea, clipped at both lids.
            auto iris=[&](float r,float a){
                float u=-.031f+(Aoi?.622f:.440f)*r*cosf(a),v=.076f+.984f*r*sinf(a);
                v=std::clamp(v,-.79f*edge(u),.99f*edge(u));
                unsigned col=tone(Aoi?0x15234E:0x301F24,Aoi?0x1499BB:0x8C4F32,ease((.73f-v)*1.03f));
                col=tone(col,Aoi?0x69F3E9:0xF2B961,ease((-v+.05f)*1.46f)*(.77f+.19f*sinf(17*a)));
                col=tone(col,Aoi?0x172044:0x2D2024,ease((r-.76f)*5.f));
                col=tone(col,Aoi?0x0D1539:0x1E1520,1-ease((r-.37f)*7.4f));
                return Sample{eye(u,v,.00046f+.00033f*(1-r*r)),gaze,col};
            };
            Sample ring[2][25];
            for(int i=0;i<=7;++i)for(int j=0;j<=24;++j){
                auto& a=ring[i%2];auto& b=ring[1-i%2];a[j]=iris(i/7.f,j*pi/12);
                if(i&&j){facet(d,a[j-1],b[j-1],b[j]);facet(d,a[j-1],b[j],a[j]);}
            }
            auto light=[&](float u,float v,float r){
                for(int j=0;j<12;++j){
                    auto pt=[&](int k){return eye(u+cosf(k*pi/6)*r*H/w,v+sinf(k*pi/6)*r,.00116f);};
                    d.tri({eye(u,v,.00116f),gaze},{pt(j),gaze},{pt(j+1),gaze},0xFFFEFA);
                }
            };
            light(-.066f+.20f*s,.435f,.183f);light(-.05f-.22f*s,-.349f,.079f);
            if(Aoi)for(int k=0;k<2;++k){
                auto lash=[&](float t){return bound(.76f-.15f*k,.99f,.00045f)+x*(s*t*(.008f-.001f*k))+y*(t*(.006f+.003f*k));};
                pipe<4,5>(d,lash,[](float t){return .00168f*(1-.94f*t);},line);
            }
            d.surface(s<0?2:3);
            auto brow=[&](float t,float v){
                float h=ey+(Aoi?.030f:.0185f)+.0047f*sinf(pi*t*.93f)-.0025f*t;
                float width=(Aoi?.00195f:.00243f)*(.38f+.68f*sinf(pi*t))*(1-.94f*ease((t-.61f)/.39f));
                return face(s*(ex+(t-.48f)*w*2.34f),h+v*width,.00123f);
            };
            for(int j=0;j<15;++j){
                float a=j/15.f,b=(j+1)/15.f;
                d.quad({brow(a,-1),gaze},{brow(b,-1),gaze},{brow(b,1),gaze},{brow(a,1),gaze},Aoi?0x533756:0x473032);
            }
        }
        d.surface(4);
        auto lip=[&](float u,float v){
            float a=1-u*u;
            float h=(Aoi?-.058f:-.056f)+.0036f*u*u+.00047f*cosf(u*pi*2);
            return face(u*(Aoi?.0145f:.0187f),h+v*a,.00122f+.00055f*a);
        };
        for(int i=0;i<20;++i){
            float a=i*.1f-1,b=a+.1f;
            auto band=[&](float h,float k,unsigned c){
                d.quad({lip(a,h),forward},{lip(b,h),forward},{lip(b,k),forward},{lip(a,k),forward},c);
            };
            band(-.0034f,-.00076f,Aoi?0xF6ABAC:0xD5897A);
            band(-.00076f,.00077f,Aoi?0x9A435C:0x82423E);
            band(.00077f,.00179f,Aoi?0xDA7684:0xB36A5E);
        }
    }
};
} // namespace studio
