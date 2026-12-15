    studio::Frame frame{o,x,y,z};
    studio::groom<studio::Cut::Pearl>(*this,frame,[&](bool fringe){
        piece(fringe?Piece::HairFringe:Piece::HairCrown);
    },cloth.hem.x);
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
    piece(Piece::HairCrown);
    // A small swept crown curl.
    studio::pipe<16,6>(*this,[&](float t){
        return p(.049f*t-.013f*sinf(pi*t),.122f+.039f*sinf(t*2.76f),-.025f*t);
    },[](float t){return .0045f*(1-.96f*t);},0xF4EFFF,x);
    piece(Piece::HairPin);
    V3 pin=p(-.094f,.020f,-.068f);
    rosette(pin,x*(-.55f)+z*.835f,y,.030f);
    cord(pin-y*.018f,pin-y*.071f,.0014f,0x7E7198);
    oval(pin-y*.072f,x*.004f,y*.009f,z*.004f,0x8BA8DF);
    // Stagger the long locks into a broad underlayer and narrower surface
    // waves. A parallel-transport frame keeps the broad face towards the back
    // even when the ends bend sideways. The tips follow the cloth springs.
    auto flow=[&](V3 a,V3 b,V3 c,V3 end,float width,float phase,V3 outward,bool side){
        auto path=[&](float t){
            float w=sinf(t*pi),drift=.038f*cloth.cuff.x+.014f*move*swing;
            return studio::cubic(a,b,c,end,t)
                +x*((.011f+.004f*move)*sinf(phase+7*t)*w+drift*t*t)
                +z*((.074f*move+.052f*air+.034f*cloth.hem.x)*t*t+.009f*sinf(phase+6*t)*w);
        };
        V3 across=x;
        studio::sheet<18,8>(*this,[&](float t,float u){
            V3 dir=safe(path(std::min(1.f,t+.002f))-path(std::max(0.f,t-.002f)),y*(-1));
            if(u==0)across=safe(across-dir*dot(dir,across),x);
            V3 n=safe(cross(dir,across),outward);if(dot(n,outward)<0)n=n*(-1);
            float ca=cosf(2*pi*u),sa=sinf(2*pi*u);
            float turn=.29f*sinf(5*t+phase)+.21f*t;
            V3 flat=across*cosf(turn)+n*sinf(turn),groove=n*cosf(turn)-across*sinf(turn);
            float taper=1-.994f*smooth((t-.55f)/.45f);
            float w=width*(.65f+.35f*sinf(t*pi))*taper;
            float height=w*(side?.535f:.383f);
            V3 radial=flat*(w*ca)+groove*(height*sa);
            float glow=.79f-.62f*ca*ca+.072f*sinf(phase)+.115f*sinf(t*6.3f+phase);
            unsigned rgb=studio::tone(0xB9B1D5,0xFFFDFF,glow);
            rgb=studio::tone(rgb,0xC7C4EA,.50f*smooth((t-.65f)/.35f));
            return studio::Sample{path(t)+radial,flat*(ca*.39f)+groove*sa,rgb};
        },true,.4f);
    };
    piece(Piece::HairLong);model.bind(22,p(0,.017f,.073f));
    for(int i=-4;i<=4;++i){
        float u=i*.25f,f=fabsf(u),l=.576f-.147f*f*f+.037f*cosf(i*3.82f);
        flow(p(.067f*u,.066f,.062f-.035f*f),p(.132f*u,-.131f,.165f-.026f*f),
             p(.207f*u,-.287f,.190f-.034f*f),p(.16f*u+.021f*sinf(i*2.24f),-l,.155f+.039f*cosf(i*1.42f)),
             .035f-.008f*f,.82f*i,z,false);
    }
    for(int i=-3;i<=3;++i){
        float u=i/3.f,f=fabsf(u);
        flow(p(.073f*u,.043f,.090f-.038f*f),p(.11f*u,-.122f,.184f-.021f*f),
             p(.162f*u+.031f,-.277f,.224f-.029f*f),p(.129f*u-.036f,-.516f+.136f*f+.053f*sinf(i*3.73f),.181f+.034f*cosf(i*2.6f)),
             .028f-.004f*f,.73f*i+2.4f,z,false);
    }
    for(float s:{-1.f,1.f}){
        piece(Piece::HairSides);model.bind(s<0?23:24,p(s*.077f,.027f,-.045f));
        flow(p(s*.069f,.06f,-.043f),p(s*.10f,-.06f,-.062f),
             p(s*.059f,-.156f,-.139f),p(s*.122f,-.302f+.026f*s,-.132f),.018f,s,z*(-1),true);
        flow(p(s*.071f,.056f,-.027f),p(s*.124f,-.103f,-.032f),
             p(s*.081f,-.172f,-.111f),p(s*.098f,-.243f,-.137f),.012f,3*s,z*(-1),true);
        flow(p(s*.067f,.052f,.026f),p(s*.128f,-.082f,.045f),
             p(s*.182f,-.181f,.125f),p(s*.139f,-.343f,.160f),.019f,4*s,z,true);
    }
