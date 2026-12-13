inline void Person::rosette(V3 o,V3 u,V3 v,float size){
    V3 n=cross(u,v);
    for(int i=0;i<6;i++){
        float a=pi*i/3;V3 d=u*cosf(a)+v*sinf(a),t=cross(n,d);
        auto point=[&](float l){
            return o+(d*(.48f+.43f*cosf(l))+t*(.33f*sinf(l)+.13f*cosf(l))+n*(.065f*sinf(2*l)+.06f))*size;
        };
        for(int j=0;j<12;j++){
            V3 a=point(j*pi/6),b=point((j+1)*pi/6);
            cord(a,b,size*.098f,0x483961,5);
            cord(a+n*(size*.062f),b+n*(size*.062f),size*.061f,0xFFF7F3,5);
        }
    }
}
inline void Person::pack(){
    // Folded wings: a shared shoulder hinge and three scalloped membrane panels.
    for(float s:{-1.f,1.f}){
        piece(s<0?Piece::Fin_L:Piece::Fin_R);
        V3 hinge=trunk(.102f*s,1.298f,.097f);
        model.bind(s<0?17:18,hinge);
        auto wing=[&](float u,float h,float d){
            float wave=(.039f*move*cycle+.087f*air)*u;
            return hinge+V3(s*u*(.314f+.079f*air),h+wave,d+.123f*u+.053f*move*u);
        };
        V3 wrist=wing(.53f,.036f,.12f);
        V3 f[]={wing(.12f,-.201f,.071f),wing(.46f,-.26f,.123f),wing(.77f,-.316f,.114f),wing(1,-.414f,.115f)};
        for(int k=0;k<3;k++){
            auto span=[&](float a,float b){
                V3 edge=mix(f[k],f[k+1],a)+Y()*(.081f*sinf(pi*a));
                return mix(wrist,edge,b)+Z()*(.036f*sinf(pi*a)*sinf(pi*b))+X()*(s*.028f*sinf(pi*b));
            };
            for(int j=0;j<8;j++){
                float a=j/8.f,b=(j+1)/8.f;
                for(int l=0;l<7;l++){
                    float c=l/7.f,d=(l+1)/7.f;
                    V3 A=span(a,c),B=span(b,c),C=span(b,d),D=span(a,d);
                    flat(A,B,C,D,Z(),j==0?0xA69ACB:l<3?0xB8ACD8:0xD4C9EE);
                    flat(A,B,C,D,Z()*(-1),0xC3B8E4);
                }
                cord(span(a,1),span(b,1),.0028f,0x70658E,5);
            }
        }
        V3 elbow=wing(.29f,-.044f,.068f);
        cord(hinge,elbow,.023f,0xA997C9);cord(elbow,wrist,.017f,0xD6CAEE);
        for(int j=0;j<=3;j++){
            V3 prev=wrist;
            for(int i=1;i<=8;i++){
                float t=i/8.f;
                V3 next=mix(wrist,f[j],t)+X()*(s*.028f*sinf(pi*t));
                cord(prev,next,(j==3?.012f:.006f)*(1-.77f*t),j==3?0xE5DDF7:0x9185B5);prev=next;
            }
        }
        oval(wrist,.018f,.019f,.018f,0xE8DEF8);
    }
    piece(Piece::DragonTail);
    // The tail curls behind the running feet instead of crossing the strike leg.
    float roomBehind=1.f;
    for(float h:{.32f,.64f,.91f}){
        float hit=ray7(0,origin+V3(0,h,0),rot(Z()),.82f);
        roomBehind=std::min(roomBehind,std::max(.25f,(hit-.17f)/.64f));
    }
    auto tail=[&](float t){
        float a=pi*t;
        return pelvis+V3((.263f+.09f*(1-roomBehind))*sinf(a*1.35f)+.087f*t*move*cycle,
          .038f-.724f*sinf(a*.695f)+.095f*air*t,
          .092f+roomBehind*(.405f*sinf(a*.72f)+.078f*move*t+.108f*t*t));
    };
    model.bind(19,tail(0));model.bind(20,tail(.32f));model.bind(21,tail(.64f));
    Ring ring[19];
    for(int i=0;i<19;i++){
        float t=i/18.f,r=.071f*powf(1.f-t,.68f)+.002f;
        ring[i]=section(tail(t),tail(t+.01f)-tail(t-.01f),r,r*.93f);
    }
    loft(19,16,ring,[&](int i,int j,float a,float b){
        return ring[i].o+(ring[i].x*a+ring[i].z*b)*(1.f+.021f*cosf(j*pi+i*pi));
    },[&](int i,int j){return j<8?(i%2?0xC1B7DB:0xCBC2E4):0xE3DAF0;});
    // Staggered chevrons follow the local normal around the tapered tail.
    for(int i=1;i<16;i++)for(int j=0;j<10;j++){
        auto pt=[&](float a,float b){
            auto on=[&](int l){return ring[l].o+(ring[l].x*cosf(a)+ring[l].z*sinf(a))*1.027f;};
            return mix(on(i),on(i+1),b);
        };
        float a=(j+.5f*(i%2))*pi*.2f;
        V3 A=pt(a-.31f,.24f),B=pt(a,.84f),C=pt(a+.31f,.24f),N=pt(a,.25f)-ring[i].o;
        flat(A,B,pt(a,.94f),pt(a-.31f,.31f),N,0xABA2CB);
        flat(B,C,pt(a+.31f,.31f),pt(a,.94f),N,0xB9AFD7);
    }
    for(int i=2;i<17;i++){
        float t=i/18.f;V3 r=ring[i].z;
        V3 a=tail(t)-r*.84f,b=tail(t+.051f)-r*.83f,c=tail(t+.066f)-r*1.44f;
        V3 w=ring[i].x*.23f;
        flat(a-w,c,b,a+w,r*(-1),0xADA4CA);
    }
}
