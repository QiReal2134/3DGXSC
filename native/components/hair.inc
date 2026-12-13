    piece(Piece::HairCrown);
    // Pearl-white cap. Long sections have separate roots so the ends can lag the torso.
    auto scalp=[&](float a,float t,float d){
        float h=std::min(pi*.5f,t),r=sinf(h),l=std::max(0.f,t-pi*.5f);
        return p(sinf(a)*r*(.093f+d+.006f*l),.125f*cosf(h)-l*.118f,
                 .008f-cosf(a)*r*(.109f+d)+l*.023f);
    };
    for(int j=0;j<48;j++){
        auto cap=[&](int k,int i){
            float a=k*pi/24,tip=.99f+1.15f*smooth((1-cosf(a))/.64f);
            return scalp(a,tip*i/13,0);
        };
        for(int i=0;i<13;i++)flat(cap(j,i),cap(j+1,i),cap(j+1,i+1),cap(j,i+1),cap(j,i+1)-o,0xDBD5EC);
    }
    // Ribbed horn sheaths curve away from the hair, then narrow inwards.
    for(float s:{-1.f,1.f}){
        piece(s<0?Piece::Horn_L:Piece::Horn_R);
        auto horn=[&](float t){
            return p(s*(.071f+.035f*sinf(t*2.55f)-.009f*t),.058f+.152f*t,.012f+.046f*t-.032f*t*t);
        };
        Ring r[19];
        for(int i=0;i<=18;i++){
            float t=i/18.f,w=(.030f*powf(1-t,.78f)+.0009f)*(i%2?1.f:.867f);
            r[i]=section(horn(t),horn(t+.01f)-horn(t-.01f),w,w*.83f);
        }
        basic(19,12,r,[&](int i,int j){return i<2?0x77688B:i%2?0xD5CDE5:0xF4F0FD;});
    }
    for(int j=-12;j<12;j++){
        float a=(j+.5f)*pi/12,sg=a<0?-1.f:1.f;
        bool bang=fabsf(a)<.92f;
        piece(bang?Piece::HairFringe:Piece::HairCrown);
        float tip=bang?1.483f+.059f*cosf(j*3.77f)+.023f*sg:2.99f+.29f*sinf(j*3.9f);
        if(j==0)tip=1.647f; if(j==-1)tip=1.507f;
        auto at=[&](float t,float u){
            float w=(1-.993f*smooth((t-.57f)/.43f))*.198f;
            float b=a+u*w+.105f*sinf(t*3.3f)-.12f*t+(bang?.08f*sinf(4*t+j):.08f*sg*t);
            return scalp(b,.105f+t*(tip-.105f),.002f+(.006f+.008f*(1-fabsf(u)))*t);
        };
        for(int i=0;i<13;i++)for(int k=-2;k<2;k++){
            float l=i/13.f,r=(i+1)/13.f,u=k*.5f,v=u+.5f;
            Colour col=k==-2?0xC7BFDF:k==-1?0xF8F6FF:k==0?0xFFFDFE:0xE6E0F5;
            flat(at(l,u),at(l,v),at(r,v),at(r,u),at(r,u)-o,col);
        }
    }
    piece(Piece::HairCrown);
    // A small swept crown curl.
    V3 prev=p(0,.12f,0);
    for(int i=1;i<=14;i++){
        float t=i/14.f;V3 b=p(.045f*t-.012f*sinf(pi*t),.122f+.035f*sinf(t*2.55f),-.02f*t);
        cord(prev,b,.0045f*(1-.93f*t),0xE6DFF7,6);prev=b;
    }
    piece(Piece::HairPin);
    V3 pin=p(-.085f,.018f,-.066f);
    rosette(pin,x*(-.55f)+z*.835f,y,.030f);
    cord(pin-y*.018f,pin-y*.071f,.0014f,0x7E7198);
    oval(pin-y*.072f,x*.004f,y*.009f,z*.004f,0x8BA8DF);
    // Swept locks follow cubic guides. Their axes turn with the centreline.
    auto curl=[&](V3 a,V3 b,V3 c,V3 d,float width,float freq,int id){
        auto path=[&](float t){
            float u=1-t;
            return a*(u*u*u)+b*(3*u*u*t)+c*(3*t*t*u)+d*(t*t*t)
                +x*(.011f*sinf(freq+t*8.f)*sinf(t*pi)+.043f*move*swing*t*t)
                +z*((.093f*move+.055f*air)*t*t+.012f*sinf(t*7+freq)*sinf(pi*t));
        };
        Ring r[16];for(int i=0;i<16;i++){
            float t=i/15.f,w=width*(.47f+.53f*sinf(pi*t))*(1-.99f*smooth((t-.54f)/.46f));
            r[i]=section(path(t),path(t+.01f)-path(t-.01f),w,w*.48f);
        }
        basic(16,8,r,[&](int i,int j){
            if(j==0||j==4)return 0xC2B9DF;
            if(i>12)return 0xD1C7EA;
            return j==2||j==6?0xFEFCFF:id%3==0?0xE1DCF3:0xEDE9FC;
        });
    };
    piece(Piece::HairLong);
    model.bind(22,p(0,.017f,.073f));
    for(int i=-5;i<=5;i++){
        float t=i/5.f,f=std::abs(t),l=.598f-.126f*f+.041f*cosf(i*4.3f);
        curl(p(t*.069f,.048f,.063f-.044f*f),p(t*.119f,-.158f,.149f),
             p(t*.24f,-.22f,.192f-.054f*f),p(t*.128f+.038f*sinf(2*i),-l,.17f+.066f*cosf(i*1.36f)),.035f,i*1.1f,i);
    }
    for(float s:{-1.f,1.f}){
        piece(Piece::HairSides);
        model.bind(s<0?23:24,p(s*.077f,.027f,-.045f));
        curl(p(s*.055f,.048f,-.043f),p(s*.077f,-.077f,-.066f),
             p(s*.065f,-.141f,-.104f),p(s*.123f,-.295f,-.129f),.015f,s,2);
        curl(p(s*.058f,.035f,-.039f),p(s*.103f,-.084f,-.060f),
             p(s*.099f,-.121f,-.036f),p(s*.143f,-.239f,-.081f),.013f,3*s,0);
        curl(p(s*.065f,.038f,.02f),p(s*.112f,-.066f,.01f),
             p(s*.176f,-.141f,.103f),p(s*.16f,-.33f,.152f),.017f,4*s,1);
    }
