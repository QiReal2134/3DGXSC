inline void Person::sneaker(float side,V3 base,float pitch,float toe){
    piece(side<0?Piece::Shoe_L:Piece::Shoe_R);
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
