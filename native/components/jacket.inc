inline void Person::jacket(){
    piece(Piece::Jacket);
    const Dim q[]={
        {.847f,.176f,.129f,.002f},{.856f,.179f,.132f,.002f},
        {.886f,.180f,.131f,.002f},{.899f,.184f,.135f,.003f},
        {.931f,.186f,.133f,.003f},{.962f,.181f,.126f,.002f},
        {1.025f,.166f,.115f,.000f},{1.119f,.156f,.109f,-.003f},
        {1.215f,.159f,.111f,-.004f},{1.263f,.166f,.116f,-.002f},
        {1.322f,.170f,.111f,.002f},{1.366f,.173f,.099f,.005f},
        {1.394f,.152f,.083f,.005f},{1.418f,.106f,.071f,.004f},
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
        const float slant=(i==11?-.010f:i==12?-.014f:0.f)*std::fabs(a);
        const float crease=i>2&&i<8?.009f*std::sin(i+a*4+b*2)*std::fabs(a):0.f;
        float motion=cloth.hem.x*(1-smooth(i/7.f));
        float wrinkle=.013f*sinf(4.f*std::atan2(b,a)+.85f*i)*smooth((i-1)/3.f)*(1-smooth((i-5)/4.f));
        return r[i].o+(r[i].x*a+r[i].z*b)*(f+wrinkle+.023f*motion)+Y()*(slant+crease+motion*(.008f+.006f*a))+Z()*(motion*.008f);
    };
    float lines[15];for(int i=0;i<15;i++)lines[i]=q[14].h-q[i].h;
    loft(15,24,r,[&](int i,int,float a,float b){return fabric(i,a,b);},
        [&](int i,int)->Colour{
            return i<2?0xE6EBED:ice;
        },true,true,lines,11);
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
        flat(cloth(-.0032f,h),cloth(.0032f,h),cloth(.0032f,t),cloth(-.0032f,t),front,0xD5DFE1);
    }
    cord(cloth(0,1.315f,.005f),cloth(0,1.352f,.005f),.0029f,ink);
    for(float side:{-1.f,1.f}){
        for(int i=0;i<4;++i){
            float a=(float)i/4,b=(i+1)/4.f;
            V3 A=cloth(side*(.119f+.026f*a),.942f+a*.112f,.002f);
            V3 B=cloth(side*(.119f+.026f*b),.942f+b*.112f,.002f);
            cord(A,B,.00215f,0xABBBC2,5);
        }
    }
    for(float s:{-1.f,1.f}){
        // Turned collar tips and diagonal shoulder seams.
        V3 a=cloth(s*.006f,1.348f,.006f),b=cloth(s*.072f,1.383f,.010f);
        V3 c=cloth(s*.063f,1.407f,.006f),d=cloth(s*.042f,1.423f,.004f);
        flat(a,b,c,d,front,0xF2F5F6);
        cord(a,b,.0013f,0xDFE4E7);
        for(int i=0;i<6;i++){
            auto seam=[&](float t){return cloth(s*(.008f+.131f*t),1.179f+.106f*t+.024f*t*t,.002f);};
            cord(seam(i/6.f),seam((i+1)/6.f),.00079f,0xE0E6EA,5);
        }
    }
    piece(Piece::Badge);
    // Two-colour embroidered tab, deliberately without invented tiny text.
    for(int j=0;j<4;++j){
        float x=-.109f+.013f*j,xx=x+.013f;
        flat(cloth(x,1.294f,.0035f),cloth(xx,1.294f,.0035f),cloth(xx,1.324f,.0035f),
             cloth(x,1.324f,.0035f),front,j==0?blue:0xE04E50);
    }
    for(int i=0;i<3;++i){
        float h=1.301f+i*.006f;
        flat(cloth(-.084f,h,.0047f),cloth(-.069f,h,.0047f),cloth(-.069f,h+.002f,.0047f),
             cloth(-.084f,h+.002f,.0047f),front,0xF4E8DC);
    }
    piece(Piece::Jacket);
    // A doubled rib collar with fine teal piping along the turned edge.
    const Dim collar[]={{1.397f,.089f,.072f,0},{1.420f,.085f,.071f,0},
        {1.446f,.081f,.068f,0},{1.450f,.082f,.068f,0},{1.456f,.082f,.068f,0},
        {1.460f,.082f,.068f,0},{1.465f,.079f,.066f,0},{1.460f,.065f,.057f,0}};
    Ring cr[8];
    for(int i=0;i<8;++i){
        const Dim &t=collar[i];const V3 o=trunk(0,t.h,0);
        cr[i]={o,trunk(t.w,t.h,0)-o,trunk(0,t.h,t.d)-o};
    }
    float rib[8];for(int i=0;i<8;i++)rib[i]=1.465f-collar[i].h;
    loft(8,20,cr,[&](int i,int,float a,float b){
        const float drop=.033f*std::pow(std::fmax(0.f,-b),6.f)*sat(i*.38f);
        return cr[i].o+cr[i].x*a+cr[i].z*b-Y()*drop;
    },[&](int i,int)->Colour{return i==2||i==4?0xA8C8D5:ice;},false,false,rib,6);
}
