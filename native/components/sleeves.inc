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
    V3 upper=V3(side*std::sin(out),-std::cos(a)*std::cos(out),-std::sin(a)*std::cos(out));
    V3 lower=safe(V3(side*(.045f-.107f*move+.116f*air),-std::cos(b),-std::sin(b)),upper);
    V3 elbow=shoulder+upper*.298f,wrist=elbow+lower*.255f;
    rig.fitArm(shoulder,elbow,wrist,upper,lower);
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
    studio::sleeve(*this,r,side,2);
    hand(side,wrist,lower);
}
