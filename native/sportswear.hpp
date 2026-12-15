#pragma once
namespace studio {
// The underlying arm IK supplies seventeen sections for all three characters.
// Interpolate through them, not between hand and shoulder: the two-colour
// side insert then stays on the outside of the elbow throughout the swing.
template<class Draw, class Ring> void sleeve(Draw& d,const Ring* arm,float s,int cut){
    constexpr int M=32,N=24;
    const unsigned white=cut==2?0xF9FAFB:0xF1F4F4;
    const unsigned blue=cut==0?0x147FA6:cut==1?0x327CC4:0x2786AC;
    const unsigned edge=cut==0?0x185974:cut==1?0x233E70:0x40567F;
    const unsigned trim=cut==1?0x83DFEF:0x95D5E3;
    const float length[]={0,.023f,.054f,.111f,.152f,.206f,.269f,.352f,.420f,.463f,.512f,.541f,.556f,.568f,.571f,.606f,.607f};
    const float gap[]={.75f,.98f,1.02f,.846f,.729f,.56f,.46f,.42f,.48f,.54f,.47f,.42f,.43f,.40f,.4f,.4f,.4f};
    const float flex=d.rig.cloth.cuff.x*s;
    Sample v[M+1][N+1];
    for(int j=0;j<=N;++j){
        float across=(j-N/2)*.25f,u=fabsf(across);
        V3 guide[17];
        for(int k=0;k<=16;++k){
            float width=gap[k];
            float ang=u<=1?width*u:width+(pi-width)*(u-1)*.5f;
            float t=(across<0?-ang:ang)-.18f*ease((k-3)*.25f)+.26f*ease((k-7)*.23f);
            float x=cosf(t)*s,z=sinf(t);
            float bell=ease((k-2)*.25f)*(1-ease((k-10)/4.f));
            float pinch=1-ease(fabsf(k-7.f)*.27f);
            float gather=(.019f+.022f*pinch)*sinf(5*t+1.94f*k+s)+.018f*pinch*sinf(3*t-2.21f*k);
            float f=1+bell*(gather+.025f*flex*z-(cut==2?.012f:.074f));
            if(k==11||k==12)f+=.028f*sinf(4*t-1.71f*k);
            // Let the two stripes round the shoulder, with a sloped seam
            // above the triceps and a small ease pleat at the cuff.
            float cutback=k==2?-.016f:k==3?-.034f:k==4?-.030f:k==5?-.024f:k==6?-.011f:0.f;
            V3 tangent=norm(arm[std::min(k+1,16)].o-arm[std::max(k-1,0)].o,{0,-1,0});
            guide[k]=arm[k].o+(arm[k].x*x+arm[k].z*z)*f+tangent*(cutback*x*s+.011f*bell*z);
        }
        for(int i=0;i<=M;++i){
            int k=i/2;V3 p=guide[k];float l=length[k];
            if(i%2){
                V3 a=guide[std::max(0,k-1)],b=guide[k],c=guide[k+1],e=guide[std::min(k+2,16)];
                p=(b+c)*.5f;
                if(k<13)p=p+((b-a)+(c-e))*.060f;
                l=(l+length[k+1])*.5f;
            }
            v[i][j]={p,{},0,{5.f*j/N,12.5f*l}};
        }
    }
    for(int i=0;i<=M;++i)for(int j=0;j<=N;++j){
        V3 a=v[i][(j+1)%N].p-v[i][(j+N-1)%N].p;
        V3 b=v[std::min(M,i+1)][j].p-v[std::max(0,i-1)][j].p;
        v[i][j].n=norm(cross(b,a)*s,{s,0,0});
    }
    for(int i=0;i<M;++i)for(int j=0;j<N;++j){
        int band=int(fabsf(j+.5f-N*.5f));
        unsigned col=white;
        if(band<4&&i<26)col=band<3?blue:edge;
        if(band==2&&i<26)col=trim;
        if(i==7&&band<4)col=white;
        if(i==8&&band<4)col=edge;
        if(i==25)col=0xDFE8EB;
        if(i>=26)col=i==26||i==30?edge:i==27?blue:i==31?0xC4D6DC:0xE7EFF0;
        auto pt=[&](int r,int l){auto a=v[r][l];a.c=col;return a;};
        facet(d,pt(i,j),pt(i,j+1),pt(i+1,j+1));facet(d,pt(i+1,j+1),pt(i+1,j),pt(i,j));
    }
    for(int i:{0,M}){
        V3 n=norm(arm[i/2].o-arm[i?15:1].o,{0,1,0});
        for(int j=0;j<N;++j)d.tri({arm[i/2].o,n},{v[i][j].p,n},{v[i][j+1].p,n},i?0xAFC5CD:white);
    }
}
} // namespace studio
