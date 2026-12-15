inline void Person::leg(float side,float vy){
    piece(Piece::Trousers);
    const float step=side*swing,drive=side*cycle,pick=std::fmax(0.f,drive);
    const float strike=side>0.f?kick:0.f;
    const float flight=air*(side>0?.69f+.22f*sat(vy/6.7f):.34f+.16f*sat(-vy/6.7f));
    const float advance=step*move*(.329f+.080f*run)+(.012f+.030f*(1-move))*side+strike*.676f+
                        air*(side>0.f?.227f:-.184f);
    const float liftStep=(.111f+.112f*run)*move;
    const float shared=cycle<0.f?std::fmin(liftStep*cycle*cycle,.265f*kick):0.f;
    const float lift=liftStep*pick*pick+.265f*strike+.251f*flight-shared;
    const float pitch=move*(.146f*step-.32f*pick*(1.f-.47f*step))-
                      .31f*air+.224f*strike;
    const float toe=-side*(.098f-.052f*move+.036f*air);
    const float si=std::sin(pitch),cs=std::cos(pitch);
    // Pivot on the extreme heel or toe of the actual outsole. At least one
    // foot contacts y=0 in all grounded poses, with no below-ground toe boxes.
    const float roll=(si>0.f?.069f:-.187f)*si;
    const V3 base=rig.planted({side*(.101f+.007f*air)+sway*.18f,lift+roll,-advance},pitch,toe,lift);
    const V3 ankle=base+V3(std::sin(toe)*.082f*si,.082f*cs,std::cos(toe)*.082f*si);
    const V3 hip=pelvis+V3(side*.082f,0,side*twist*.055f);
    const V3 delta=ankle-hip,axis=safe(delta,V3(0,-1,0));
    const float L=std::fmax(.01f,len(delta));
    const V3 pole=V3(.069f*side,0,-1);
    const V3 bend=safe(pole-axis*dot(pole,axis),Z()*(-1.f));
    const float d=(L*L+.416f*.416f-.408f*.408f)/(2*L);
    const V3 knee=hip+axis*d+bend*std::sqrt(std::fmax(.00050f,.416f*.416f-d*d));
    const V3 up=safe(knee-hip,axis),dn=safe(ankle-knee,axis);
    const V3 mid=safe(up+dn,axis);
    model.bind(side<0?5:8,hip); model.bind(side<0?6:9,knee); model.bind(side<0?7:10,ankle);
    Ring r[17];
    const V3 down(0,-1,0);
    r[0]=section(hip+Y()*.028f,down,.053f,.065f);
    r[1]=section(hip,mix(down,up,.24f),.071f,.076f);
    r[2]=section(mix(hip,knee,.17f),mix(down,up,.62f),.083f,.090f);
    r[3]=section(mix(hip,knee,.39f),up,.081f,.093f);
    r[4]=section(mix(hip,knee,.62f),up,.075f,.084f);
    r[5]=section(mix(hip,knee,.79f),mix(up,mid,.24f),.073f,.078f);
    r[6]=section(knee+(dn-up)*.013f,mid,.068f,.070f);
    r[7]=section(mix(knee,ankle,.21f),mix(mid,dn,.76f),.067f,.070f);
    r[8]=section(mix(knee,ankle,.33f),dn,.066f,.074f);
    r[9]=section(mix(knee,ankle,.55f),dn,.061f,.064f);
    r[10]=section(mix(knee,ankle,.73f),dn,.056f,.058f);
    r[11]=section(mix(knee,ankle,.802f),dn,.058f,.055f);
    r[12]=section(mix(knee,ankle,.846f),dn,.053f,.052f);
    r[13]=section(mix(knee,ankle,.894f),dn,.061f,.060f);
    r[14]=section(mix(knee,ankle,.933f),dn,.048f,.049f);
    r[15]=section(mix(knee,ankle,.987f),dn,.039f,.041f);
    r[16]=section(ankle+dn*.012f,dn,.035f,.036f);
    const float length[]={0,.028f,.099f,.19f,.286f,.357f,.444f,.53f,.578f,.668f,.742f,.771f,.789f,.809f,.825f,.847f,.864f};
    loft(17,20,r,[&](int i,int j,float x,float z){
        const float fold=std::sin(4.f*j*2*pi/20+.47f*i+side);
        const float fac=(1.f+.089f*smooth((i-2)*.21f))*(1.f+fold*(i>9&&i<14?.058f:.021f));
        const float inset=i==4?.040f*(2*sat((side*x-.78f)*4.54f)-1):0.f;
        const float hem=i>10&&i<14?.006f*std::sin(2.f*j+side):0.f;
        float bendFold=(.012f+.045f*sat(1-dot(up,dn)))*std::max(0.f,1.f-std::abs(i-6)*.37f);
        float kneeFold=bendFold*sinf(2.65f*i+3*x+side*cloth.knee.x);
        float weight=smooth((i-6)*.24f)*(1-smooth((i-11)*.25f));
        V3 v=r[i].o+(r[i].x*x+r[i].z*z)*(fac+kneeFold)+dn*hem+up*inset+Z()*(weight*side*cloth.knee.x*.008f);
        // Keep the waistband beneath the jacket when the thigh rolls up.
        // Fade out the fit down the leg, so a bent knee is never clipped.
        if(i<4){
            const float x0=v.x-sway,r2=x0*x0/(.169f*.169f)+v.z*v.z/(.122f*.122f);
            const float fit=smooth((v.y-bob-.789f)/.054f)*(i==3?.34f:1.f);
            if(r2>1.f){
                const float k=1.f+fit*(1.f/std::sqrt(r2)-1.f);
                v.x=sway+x0*k;v.z*=k;
            }
        }
        return v;
    },[&](int i,int j)->Colour{
        const float across=side*std::cos(2*pi*(j+.5f)/20);
        if(i>=1&&i<14&&across>.94f)return i==12?0xA0CEDA:0x418BA9;
        if(i>=1&&i<=3&&across>.78f)return 0x68B2CF;
        if(i==14)return 0x4F7F9E;
        if(i>=14)return 0xDBE1E4;
        return i==13?0xE4E9EA:0xF5F6F6;
    },true,true,length,6);
    sneaker(side,base,pitch,toe);
}
