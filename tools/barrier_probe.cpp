// Negative route controls. The recorded approach and the expected stop
// plane are independent of the data loaded from Campus.gxp. They are fitted
// model coordinates, not surveyed distances or proof of real-world closure.
// No navigation, scripted response or teleports once a trial has started.
#define main embedded_motion_entrypoint
#include "motion.cpp"
#undef main

namespace {
struct Check {
    std::string name;
    V3 start, face;
    float tolerance;
    // Some walls sit behind a solid sill, or a hedge stands in front of a
    // fence. Independently require the glazing or metal rail above it.
    float rayY=0,rayOffset=0,rayTolerance=.095f;
};
// Quantify actual body/mesh proximity on the same upright capsule used by
// Body::advance. Reject a no-floor stop, bounds clamp, or unrelated obstacle:
// a solid triangle must touch the capsule and oppose the submitted movement.
struct Clearance {
    float any=10.f, facing=10.f;
};
Clearance clearance(V3 feet,V3 dir) {
    const V3 a=feet+V3(0,B::stepHeight+B::hull,0),b=feet+V3(0,B::stature-B::hull,0);
    const V3 margin(B::hull+.035f);
    Clearance out;
    contact9::nearby(0,a-margin,b+margin,[&](const Triangle7&t){
        auto q=contact9::measure(a,b,t);
        float d=std::sqrt(q.d2);
        out.any=std::min(out.any,d);
        if(dot(q.delta,dir)<-.60f*d)out.facing=std::min(out.facing,d);
    });
    return out;
}
std::vector<Check> controls(){
    std::vector<Check> cases;
    auto add=[&](std::string id,char frame,float x,float y,float z,float X,float Z,float tol=.09f,
                 float rayY=0,float rayOffset=0,float rayTolerance=.095f) {
        auto pos=[&](float a,float b){return frame=='W'?V3(a,y,b):B::world(a,b,y,frame=='G');};
        cases.push_back({id,pos(x,z),pos(X,Z),tol,rayY,rayOffset,rayTolerance});
    };
    // 0481: the new doorway interrupts the old guard only between the
    // jambs. Check both non-door stretches and both edges of the new span.
    for(float z:{-20.61f,-15.30f,-10.18f,-7.61f,-4.04f,-1.11f,4.08f,8.32f})
        add("0481/well-rim/"+std::to_string(z),'F',-40.96f,.175f,z,-39.51f,z,.06f);
    for(float x:{-38.24f,-36.48f,-32.64f}){
        add("0481/perforated-wall/"+std::to_string(x),'F',x,.15f,-5.84f,x,-4.56f,.035f,1.594f);
        add("0481/span-rail/"+std::to_string(x),'F',x,.15f,-5.84f,x,-7.07f,.066f);
    }
    // 0472: approach the two sidelights along the actual normal of the
    // oblique entry chord. The centre of the chord is an open positive route.
    for(float s:{-2.71f,-2.32f,2.32f,2.71f}){
        const float x=10.29665f+.8660254f*s,z=23.36480f-.5f*s;
        add("0472/dining-glass/"+std::to_string(s),'G',x+.490f,.238f,z+.84870f,x,z,.092f,1.503f);
    }
    for(float x:{-14.7f,-6.21f,.38f,7.57f,14.87f})
        add("0472/cross-window/"+std::to_string(x),'F',x,.17f,-46.02f,x,-44.524f,.035f,1.577f,.124f);
    for(float z:{-68.78f,-68.26f,-67.74f})
        add("0472/closed-porch/"+std::to_string(z),'W',-15.9f,.58f,z,-14.88f,z,.075f,2.094f);
    for(float x:{-46.48f,-43.26f,-37.87f,-34.27f})
        add("0472/arena-front/"+std::to_string(x),'W',x,.18f,-77.16f,x,-75.25f,.076f,1.63f);
    // The end wall across the service alley is not a second door.
    for(float x:{-73.41f,-69.94f})
        add("0472/alley-return/"+std::to_string(x),'W',x,.17f,-39.23f,x,-41.74f,.046f,1.749f,0,.076f);
    // The stair is not aligned to a global axis. Probe the cheeks from
    // both separated walking lanes on the two flights and on the landing.
    for(auto p:{V3(-69.81529f,.99594f,-77.92479f),V3(-66.01554f,2.813f,-75.82130f),
                V3(-63.54453f,3.96931f,-74.45339f)}) {
        for(int side:{-1,1}){
            V3 across=V3(.484324f,0,-.874889f)*float(side);
            cases.push_back({"0472/blue-cheek/"+std::to_string(p.y)+"/"+std::to_string(side),
                             p+across*.88f,p+across*1.909f,.121f,p.y+.645f});
        }
    }
    // North: below the sight line of the pickets the plinth is solid.
    // South/west: also check the actual planted guard in front of the fence.
    for(float x:{-25.35f,-45.18f,-64.23f,-73.12f})
        add("0481/north-fence/"+std::to_string(x),'W',x,.15f,-83.72f,x,-85.37f,.041f,.842f,.125f);
    // The planted clump ahead of this bay arrests the walker before the
    // plinth. Keep it as a separate check and cast above it at the top rail.
    add("0481/north-planting",'W',-27.11f,.15f,-83.72f,-27.11f,-84.583f,.073f,2.195f,.912f);
    for(float x:{-38.64f,-6.22f,17.56f})
        add("0481/south-guard/"+std::to_string(x),'W',x,.15f,78.36f,x,79.877f,.06f,.842f,1.148f);
    for(float t:{.26f,.57f,.77f}){
        // The verge can be at either the uncovered base (+.020) or the
        // surfaced shoulder (+.155); the last approach is on the asphalt.
        const float y=t<.70f?.0875f:.168f;
        V3 a(-85.46f,y,-84.06f),b(-90.04f,y,-20.f);
        V3 p=a+(b-a)*t,inside=unit(V3(b.z-a.z,0,a.x-b.x));
        cases.push_back({"0481/west-guard/"+std::to_string(t),p+inside*2.88f,p+inside*1.173f,.05f,.842f,1.148f});
    }
    return cases;
}
bool trial(const Check& c,bool sprint,int& ticks) {
    B b; b.feet=c.start;
    const V3 travel=c.face-c.start,dir=unit(travel);
    float floor=b.groundAt(c.start,.18f,.4f),range=len(travel);
    if(std::abs(floor-c.start.y)>.118f){
        std::cout<<"FAIL "<<c.name<<" bad spawn floor="<<floor<<" expected="<<c.start.y<<"\n";
        return false;
    }
    b.feet.y=b.viewH=floor;b.yaw=b.heading=std::atan2(-dir.x,-dir.z);b.stop();
    V3 start=b.feet;
    if(!b.safe(start)||clearance(start,dir).any<B::hull+.005f){
        std::cout<<"FAIL "<<c.name<<" unsafe or obstructed spawn\n";return false;
    }
    float rayError=0;
    if(c.rayY>0){
        V3 origin=start;origin.y=c.rayY;
        const float want=range+c.rayOffset;
        rayError=ray7(0,origin,dir,want+.4f,.0002f)-want;
    }
    float minGap=range,minClear=10.f,peak=0,drift=0,advance=0;
    int held=0;const char* error=nullptr;
    for(int i=0;i<240;++i){
        V3 last=b.feet;
        b.step(1.f/120.f,0,1,sprint,false);++ticks;
        V3 delta=b.feet-start;delta.y=0;
        advance=dot(delta,dir);
        minGap=std::min(minGap,range-advance);
        drift=std::max(drift,len(delta-dir*advance));
        peak=std::max(peak,std::abs(b.feet.y-last.y));
        auto q=clearance(b.feet,dir);
        minClear=std::min(minClear,q.any);
        if(!std::isfinite(len(b.feet))||!b.safe(b.feet)||b.room||!b.grounded||
           std::abs(b.feet.y-b.groundAt(b.feet,.09f,.12f))>.01f||
           peak>B::stepHeight+.002f||std::abs(b.feet.y-floor)>.19f||len(b.feet-last)>.36f)
            error="unsafe/fall/discontinuity";
        else if(minGap<B::hull-c.tolerance)error="passed stop limit";
        else if(minClear<B::hull-.0004f)error="capsule penetration";
        else if(drift>B::hull)error="lateral escape";
        if(error)break;
        // An oblique rail or planting may deflect the player parallel to
        // the edge. Bound that drift to a radius and measure normal motion.
        held=(q.facing<=B::hull+.003f&&std::abs(dot(b.feet-last,dir))<.0005f)?held+1:0;
    }
    if(!error&&(advance<.36f||range-advance>B::hull+c.tolerance))error="stopped too early";
    if(!error&&held<60)error="no sustained opposing mesh contact";
    if(!error&&(!std::isfinite(rayError)||std::abs(rayError)>c.rayTolerance))error="missing or displaced panel/rail";
    std::cout<<(error?"FAIL ":"PASS ")<<c.name<<(sprint?" run":" walk")
             <<" start="<<start.x<<","<<start.y<<","<<start.z
             <<" end="<<b.feet.x<<","<<b.feet.y<<","<<b.feet.z
             <<" advance="<<advance<<" minGap="<<minGap<<" minClear="<<minClear
             <<" drift="<<drift<<" peakStep="<<peak<<" held="<<held;
    if(c.rayY>0)std::cout<<" rayError="<<rayError;
    if(error)std::cout<<" reason="<<error;
    std::cout<<"\n";
    return !error;
}
}
int main(int argc,char**argv) try {
    if(argc!=2)throw std::runtime_error("barrier_probe Campus.gxp");
    map(argv[1]);std::cout<<std::fixed<<std::setprecision(5);
    auto tests=controls();int count=0,pass=0,ticks=0;
    for(auto& c:tests)for(bool sprint:{false,true}){++count;pass+=trial(c,sprint,ticks);}
    std::cout<<"BARRIERS "<<pass<<"/"<<count<<" trials, "<<tests.size()
             <<" independent approaches x walk/run, "<<ticks<<" ticks at 120Hz, "<<count-pass<<" failed\n";
    return pass==count&&count>0?0:1;
}catch(std::exception&ex){std::cerr<<ex.what()<<"\n";return 2;}
