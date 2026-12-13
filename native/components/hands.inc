inline void Person::hand(float side,V3 wrist,V3 axis){
    piece(side<0?Piece::Palm_L:Piece::Palm_R);
    const V3 d=safe(axis+V3(0,0,-.06f),axis),x=safe(X()-d*d.x,X()),f=cross(x,d);
    auto p=[&](float a,float b,float c0){return wrist+x*(side*a)+d*b+f*c0;};
    const Ring q[]={{p(0,-.010f,0),x*.022f,f*.027f},{p(0,.016f,0),x*.023f,f*.030f},
        {p(.001f,.044f,-.002f),x*.024f,f*.038f},{p(0,.071f,-.002f),x*.022f,f*.039f},
        {p(-.002f,.088f,-.003f),x*.020f,f*.036f},{p(-.004f,.101f,-.003f),x*.016f,f*.032f}};
    basic(6,10,q,[&](int,int){return skin;});
    for(int i=0;i<4;i++){
        const float offset=.023f-i*.0174f,fl=i==3?.038f:i==1?.056f:.051f;
        const float bend=.019f+.012f*run;
        const V3 a=p(-.001f,.086f,offset),b=p(-.005f,.086f+fl*.62f,offset),
                 c0=p(-bend,.086f+fl,offset+.002f);
        const Ring f0[]={{a,x*.012f,f*.010f},{b,x*.010f,f*.0094f},
                         {c0,x*.008f,f*.0085f},{c0+d*.005f,x*.005f,f*.005f}};
        basic(4,6,f0,[&](int,int){return palm;});
    }
    const V3 a=p(-.006f,.032f,.023f),b=p(-.020f,.058f,.038f),c0=p(-.024f,.085f,.036f);
    const Ring thumb[]={section(a,b-a,.014f,.015f),section(b,c0-a,.013f,.014f),
                        section(c0,c0-b,.009f,.011f),section(c0+d*.006f,c0-b,.005f,.0055f)};
    basic(4,7,thumb,[&](int,int){return skin;});
}
// Interlaced six-petal pin. u and v are the local tangent and vertical.
