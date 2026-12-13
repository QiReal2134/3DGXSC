inline void Person::arm(float side,float vy){
    piece(Piece::Jacket);
    const float rightKick=side>0.f?kick:-kick;
    const float pump=move*swing*side;
    const float a=-.126f+.083f*side*(1-move)-(.456f+.209f*run)*pump-.197f*rightKick-
                  air*(side>.0f?.55f:-.48f);
    const float b=a+.312f+.044f*(1-move)*side+move*(.382f+.559f*run)+.29f*kick+
                  air*(.58f+.28f*sat(vy/6.7f));
    const float out=.192f+.058f*move+.193f*kick+.406f*air;
    const V3 shoulder=trunk(side*.156f,1.336f,.002f);
    const V3 upper=V3(side*std::sin(out),-std::cos(a)*std::cos(out),-std::sin(a)*std::cos(out));
    const V3 lower=safe(V3(side*(.045f-.107f*move+.116f*air),-std::cos(b),-std::sin(b)),upper);
    const V3 elbow=shoulder+upper*.298f,wrist=elbow+lower*.255f;
    model.bind(side<0?11:14,shoulder); model.bind(side<0?12:15,elbow); model.bind(side<0?13:16,wrist);
    const V3 mid=safe(upper+lower,upper);
    Ring r[17];
    r[0]=section(shoulder-upper*.054f-X()*(side*.018f),upper,.028f,.037f);
    r[1]=section(shoulder-upper*.031f-X()*(side*.012f),upper,.050f,.056f);
    r[2]=section(shoulder,upper,.059f,.064f);
    r[3]=section(mix(shoulder,elbow,.19f),upper,.062f,.069f);
    r[4]=section(mix(shoulder,elbow,.33f),upper,.062f,.066f);
    r[5]=section(mix(shoulder,elbow,.51f),upper,.061f,.065f);
    r[6]=section(mix(shoulder,elbow,.72f),mix(upper,mid,.18f),.061f,.063f);
    r[7]=section(elbow+(lower-upper)*.011f,mid,.059f,.061f);
    r[8]=section(mix(elbow,wrist,.267f),mix(mid,lower,.81f),.059f,.059f);
    r[9]=section(mix(elbow,wrist,.434f),lower,.056f,.056f);
    r[10]=section(mix(elbow,wrist,.628f),lower,.050f,.054f);
    r[11]=section(mix(elbow,wrist,.74f),lower,.052f,.050f);
    r[12]=section(mix(elbow,wrist,.80f),lower,.049f,.049f);
    r[13]=section(mix(elbow,wrist,.846f),lower,.040f,.042f);
    r[14]=section(mix(elbow,wrist,.86f),lower,.037f,.038f);
    r[15]=section(mix(elbow,wrist,.994f),lower,.034f,.036f);
    r[16]=section(wrist,lower,.029f,.032f);
    // The blue insert changes direction at the elbow, leaving a white wedge
    // on each sleeve (0108, 0716 and 0737). Uneven folds break the silhouette.
    const float length[]={0,.023f,.054f,.111f,.152f,.206f,.269f,.352f,.420f,.463f,.512f,.541f,.556f,.568f,.571f,.606f,.607f};
    loft(17,16,r,[&](int i,int j,float x,float z){
        const float shift[]={0,0,0,0,0,.08f,-.16f,-.47f,-.15f,.08f,.12f,.09f,.06f,.04f,0,0,0};
        const float a0=shift[i]*side,co=std::cos(a0),si=std::sin(a0);
        const float rx=x*co-z*si,rz=x*si+z*co;
        const float along=side*x;
        const float chevron=i==4?.025f*z:(i==6?-.058f*sat((along-.61f)*2.55f):i==8?.019f*along:0.f);
        const float fold=.028f*std::sin(5.39f*j+1.63f*i+side);
        float compression=.32f+.68f*sat(1.f-dot(upper,lower));
        const float gather=std::max(0.f,1-std::abs(i-7)*.31f);
        const float wave=side*cloth.cuff.x;
        const float f=1+(i>2&&i<14?fold:0.f)+gather*(.048f*compression*sinf(3*j+2.5f*i)+.036f*wave*rz);
        return r[i].o+(r[i].x*rx+r[i].z*rz)*f+upper*chevron;
    },[&](int i,int j)->Colour{
        if(i>=13)return i==13?0xCFDBE0:knit;
        const float theta=2*pi*(j+.5f)/16.f,lat=side*std::cos(theta),front=std::sin(theta);
        if(i<4)return ice;
        if(i<6)return blue;
        if(i<13&&lat>.02f&&front<.76f)return blue;
        return ice;
    },true,true,length,5);
    hand(side,wrist,lower);
}
