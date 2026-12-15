#pragma once
#include <cmath>
#include "contact.hpp"

// Right-handed campus coordinates, metres, +Y up. Requires the host's V3 and
// double-sided ray7(room, origin, unitDirection, far, near) before this header.
namespace walk7 {
// Independent damped secondary motion for the jacket hem, sleeves and trouser legs.
// Integrated on the walker's fixed substeps. Air drag / footfalls drive cloth, not rigid parts.
struct ClothResponse {
    struct Spring {
        float x=0,v=0;
        void step(float goal,float dt,float rate,float damping) {
            v+=dt*(rate*rate*(goal-x)-2*damping*rate*v);
            x+=dt*v;
        }
    };
    Spring hem,cuff,knee;
    void tick(float dt,float speed,float stride,float vy){
        const float f=std::min(1.f,speed/5.85f);
        const float pulse=std::sin(stride),vertical=std::clamp(vy/6.f,-1.f,1.f);
        hem.step(f*(.65f+.35f*std::cos(2*stride))-.55f*vertical,dt,16.f,.58f);
        cuff.step(f*pulse+.24f*vertical,dt,24.f,.51f);
        knee.step(f*std::cos(stride)-.17f*vertical,dt,31.f,.79f);
    }
};
struct Body {
    static constexpr int destinations=51;
    static constexpr int avatarCount=3;
    int avatar=0;
    ClothResponse cloth{};
    void cycleAvatar(){ avatar=(avatar+1)%avatarCount; }
    const wchar_t* avatarName()const{
        switch(avatar){
        case 1:return L"葵";
        case 2:return L"GPT v3";
        default:return L"原版校服";
        }
    }
    int active=13, room=0, score=0;
    float yaw=-1.57079633f, tilt=.035f, viewH=5.493f, zoom=6.3f, heading=0.f, speed=0.f, stride=0.f;
    bool grounded=true, first=true, nearBall=false;
    V3 feet{17.24f,5.493f,-19.37f}, ball{0.f,0.f,0.f};
    // Persistent ball attitude. Reusing total distance with the *last*
    // velocity axis made all the panels snap on a post rebound or stop.
    V3 spinXYZ{};
    float spinW=1.f;
    void rollBy(V3 travel){
        float distance=std::sqrt(travel.x*travel.x+travel.z*travel.z);
        if(distance<1.e-8f)return;
        float angle=.5f*distance/radius,w=std::cos(angle);
        V3 xyz=V3(travel.z,0,-travel.x)*(std::sin(angle)/distance);
        V3 v=spinXYZ*w+xyz*spinW+cross(xyz,spinXYZ);
        float s=w*spinW-dot(xyz,spinXYZ);
        float inv=1.f/std::sqrt(s*s+dot(v,v));
        spinXYZ=v*inv;spinW=s*inv;
    }
    V3 spinPoint(V3 p)const{
        V3 t=cross(spinXYZ,p)*2.f;
        return p+t*spinW+cross(spinXYZ,t);
    }
    float lagDist=6.3f, vy=0.f, jumpBuffer=0.f, resetIn=0.f, kickDelay=0.f;
    bool jumpHeld=false;
    V3 shot{0.f,0.f,0.f};
    static constexpr float pi=3.14159265359f, fieldAngle=.36f, floorY=5.53f;
    static constexpr float radius=.11f, restY=floorY+radius, eye=1.59f, stature=1.70f;
    // All visual, contact and camera dimensions are in metres.
    static constexpr float hull=.246f,stepHeight=.348f,walkSpeed=2.72f,sprintSpeed=5.82f;
    static constexpr float jumpWindow=.135f;
    V3 velocity{};
    float grace=.085f, landDip=0,landSpeed=0,pace=0,airBlend=0;
    float runBlend=0;
    void stop(){velocity={};speed=pace=jumpBuffer=runBlend=0; jumpHeld=false;}
    static constexpr float C=.935896824f, S=.352274233f;

    static float lo(float a,float b){return a<b?a:b;}
    static float hi(float a,float b){return a>b?a:b;}
    static float approach(float a,float b,float rate,float dt){
        return a+(b-a)*(1.f-std::exp(-dt*rate));
    }
    static V3 world(float x,float z,float y=floorY,bool gym=false){
        return V3((gym?-38.f:-29.f)+x*C+z*S,y,(gym?-54.2f:25.f)-x*S+z*C);
    }
    static V3 local(V3 p,bool gym=false){
        const float x=p.x+(gym?38.f:29.f),z=p.z+(gym?54.2f:-25.f);
        return V3(x*C-z*S,p.y,x*S+z*C);
    }
    bool safe(V3 p)const{
        if(!room){
            // Match the surveyed base instead of cutting off the west road
            // with a rectangular bound. The actual fence and kerb are mesh.
            if(p.x>87.6f||p.z< -85.2f||p.z>(p.x<=25.f?81.4f:74.73f))return false;
            const float west=p.z< -20.f? -91.f-(p.z+20.f)*(5.f/68.f):
                p.z<77.f? -91.f+(p.z+20.f)*(33.f/97.f): -58.f+(p.z-77.f)*1.2f;
            if(p.x<west+.25f)return false;
            // Roof barriers and upper classrooms use the real mesh, not the
            // old tennis-court-only boundary. The wet pool is below 1F.
            if(p.y< -1.5f){
                const V3 q=local(p);
                if(std::fabs(q.x-8.f)<7.82f && std::fabs(q.z-13.f)<12.77f)return false;
            }
            return true;
        }
        static constexpr float bounds[][3]={{0,0,0},{-40,11.42f,18.4f},{0,9.77f,15.29f},
            {40,13.22f,10.95f},{80,10.6f,7.53f},{120,10.29f,13.02f},{162.05f,6.05f,16.1f}};
        if(room<1||room>6||std::fabs(p.x-bounds[room][0])>bounds[room][1]||
            std::fabs(p.z)>bounds[room][2])return false;
        return room!=2||std::fabs(p.x)>=7.82f||std::fabs(p.z)>=12.77f;
    }
    // Foot y is the contact surface itself: render soles at feet.y, not below it.
    float groundAt(V3 p,float up=.481f,float down=3.25f)const{
        const float d=ray7(room,p+V3(0,up,0),V3(0,-1,0),up+down,.0002f);
        return d<=up+down?p.y+up-d:-1.e6f;
    }
    V3 poseToWorld(V3 p)const{
        float c=std::cos(heading),s=std::sin(heading);
        return feet+V3(p.x*c+p.z*s,p.y,-p.x*s+p.z*c);
    }
    // The animation rigs use the same outsole dimensions. Probe the footprint
    // rather than placing both shoes on the floor below the pelvis. Solve the
    // knees only after this adjustment, so the shin follows the raised ankle.
    V3 planted(V3 base,float pitch,float toe,float lift)const{
        if(physics7[room].nodes.empty())return base;
        float ct=std::cos(toe),st=std::sin(toe),cp=std::cos(pitch),sp=std::sin(pitch);
        float floor=-1.e6f;
        if(grounded){
            constexpr float sole[][2]={{0,-.187f},{-.043f,-.115f},{.043f,-.115f},
                                      {-.049f,-.035f},{.049f,-.035f},{0,.069f},{0,0}};
            for(const auto& q:sole){
                V3 off(q[0]*ct+q[1]*cp*st,-sp*q[1],-q[0]*st+q[1]*cp*ct);
                V3 probe=poseToWorld({base.x+off.x,0,base.z+off.z});
                float h=groundAt(probe,stepHeight+.007f,stepHeight+.027f)-feet.y;
                if(h>=-stepHeight-.01f&&h<=stepHeight+.005f)floor=hi(floor,h-off.y);
            }
            if(floor>-.8f){
                float dy=floor-(base.y-lift);
                base.y+=std::clamp(dy,-.115f,stepHeight+.012f)*(dy<0?limit7(1-lift*7.f):1.f);
            }
        }
        // Test the forward and rear extremes of a pitched shoe against the
        // next riser or a wall. An airborne kick still respects that wall.
        for(float tip:{-.137f,.026f}){
            float y=base.y-sp*tip+.057f;
            V3 q(base.x+st*tip*cp,y,base.z+ct*tip*cp);
            V3 start=poseToWorld({0,y,0}),path=poseToWorld(q)-start;
            auto hit=contact9::sweep(room,start,path,.052f,feet.y-.006f);
            if(hit.hit){
                float f=std::max(0.f,hit.fraction-.002f);
                base.x-=q.x*(1-f);base.z-=q.z*(1-f);
            }
        }
        return base;
    }
    void fitArm(V3 shoulder,V3& elbow,V3& wrist,V3& upper,V3& lower)const{
        if(physics7[room].nodes.empty())return;
        auto cap=[&](V3 q,float r){
            V3 origin=poseToWorld({0,q.y,0});
            auto hit=contact9::sweep(room,origin,poseToWorld(q)-origin,r);
            if(hit.hit){q.x*=hit.fraction;q.z*=hit.fraction;}
            return q;
        };
        V3 e=cap(elbow,.069f);
        wrist+=e-elbow;elbow=e;
        V3 finger=wrist+lower*.127f;
        wrist+=cap(finger,.053f)-finger;
        wrist=cap(wrist,.051f);
        if(len(elbow-shoulder)>.001f)upper=unit(elbow-shoulder);
        if(len(wrist-elbow)>.001f)lower=unit(wrist-elbow);
    }
    void ballPrompt(){
        const V3 d=feet-ball;
        nearBall=!room&&resetIn<=0.f&&kickDelay<=0.f&&dot(d,d)<2.07f*2.07f;
    }
    void resetBall(){
        ball=world(.87f,15.45f,restY);shot=V3(0,0,0);
        spinXYZ={};spinW=1.f;resetIn=kickDelay=0.f;ballPrompt();
    }
    Body(){resetBall();}
    void go(int i){
        struct Spot {V3 p;float a,t;int r;};
        static const Spot places[]={
            {world(0,17),fieldAngle,.32f,0}, {world(-8.5f,-4),1.93f,-.095f,0},
            {{8.5f,.227f,-26.70f},1.06f,-.115f,0}, {{17.58f,-4.25f,2.63f},-pi/2,-.045f,0},
            {{84.6f,.174f,41},pi/2,-.145f,0}, {{53,.32f,-37},1.51f,-.068f,0},
            {{-11.71f,5.457f,-35.13f},.95f,-.035f,0}, {world(7.5f,10,20.89f,true),fieldAngle,.104f,0},
            {world(-7.7f,13,5.491f,true),0,-.035f,0}, {world(8.11f,28.05f,-3.95f),fieldAngle,.038f,0},
            {world(9,21.9f,.236f,true),.93f,.06f,0}, {{31.03f,.588f,-55.235f},.006f,-.115f,0},
            {{58.39f,.258f,12.9f},0,.05f,0}, {{17.24f,5.493f,-19.37f},-pi/2,.035f,0},
            {world(8.62f,-45.71f),fieldAngle-.052f,-.094f,0},
            {world(22.3f,-19,.236f),1.74f,.06f,0},
            {world(25.46f,-32,.15f),fieldAngle+pi/2,.405f,0},
            {world(3.76f,-19.10f,-3.911f),fieldAngle+pi/2+.22f,-.088f,0},
            {{40.5f,5.485f,-58.25f},1.558f,.014f,0},
            {{47.993f,5.485f,-57.66f},0,-.048f,0},
            {{25.43f,5.485f,34.3f},pi/2,-.044f,0},
            {world(32.01f,16,.15f),fieldAngle+pi/2,-.046f,0},
            {world(30.885f,-13.83f,.165f),fieldAngle+2.102f,.159f,0}, // small bridge under the sports-deck canopy
            {world(-31.287f,-9.60f,-3.95f),fieldAngle+1.025f,-.142f,0},
#include "extra_stops.inc"
            {world(30.7f,-13.49f,-3.95f),fieldAngle+pi/2,-.056f,0},
            {{3.71f,5.485f,18.9f},pi/2,-.042f,0},
            // 0472: cross street, north road and west service street.
            // 0481: look across the open western approach to the B1 stair.
            {world(-8.f,29.04f,.15f,true),fieldAngle-pi/2,.025f,0},
            {world(-40.7f,-5.32f,.15f),fieldAngle-pi/2,.08f,0},
            {{-42.f,.15f,-79.1f},pi/2,.01f,0},
            {{-63.f,.15f,-48.5f},pi,.02f,0},
        };
        static_assert(sizeof(places)/sizeof(places[0])==destinations);
        active=(i>=0&&i<destinations)?i:13;
        const Spot& p=places[active];room=p.r;feet=p.p;
        const float h=groundAt(feet);
        if(std::fabs(h-feet.y)<.48f)feet.y=h;
        yaw=heading=p.a;tilt=p.t;viewH=feet.y;lagDist=zoom;
        stop();cloth={};stride=vy=0.f;grounded=true;grace=.085f;landDip=landSpeed=airBlend=0;
        if(active==0)resetBall();else ballPrompt();
    }
    void kick(){
        ballPrompt();if(!nearBall)return;
        shot=V3(-std::sin(yaw)*23.f,3.81f,-std::cos(yaw)*23.f);
        ball.y=hi(ball.y,restY+.018f);kickDelay=.51f;nearBall=false;
    }
    void simulateBall(float dt){
        if(room){nearBall=false;return;}
        kickDelay=hi(0.f,kickDelay-dt);
        if(resetIn>0.f){
            resetIn-=dt;
            if(resetIn<=0.f)resetBall();
            return;
        }
        if(dot(shot,shot)>.00005f){
            const V3 prev=local(ball);
            shot.y-=10.3f*dt;
            // Posts, the bar and the mesh behind them are real collision
            // triangles. At 23 m/s a discrete position test can skip a post.
            float remaining=dt;
            for(int i=0;i<3&&remaining>1.e-6f;i++){
                V3 move=shot*remaining;
                auto hit=contact9::sweep(room,ball,move,radius,floorY+.0048f);
                V3 travel=move*hit.fraction;
                ball+=travel;rollBy(travel);
                if(!hit.hit)break;
                ball+=hit.normal*.0006f;
                float vn=dot(shot,hit.normal);
                if(vn<0)shot-=hit.normal*(1.56f*vn);
                remaining*=1-hit.fraction;
            }
            if(ball.y<restY){ball.y=restY;shot.y=shot.y<-.52f?-shot.y*.33f:0.f;}
            const float drag=std::exp(-dt*(ball.y<restY+.009f?.49f:.095f));
            shot.x*=drag;shot.z*=drag;
            const V3 q=local(ball);
            // Credit only the whole ball across the line, inside both posts and
            // under the bar. Interpolate the crossing rather than sampling a frame.
            constexpr float plane=25.78f+radius;
            if(std::fabs(q.z)>=plane&&std::fabs(prev.z)<plane){
                const float t=((q.z>0.f?plane:-plane)-prev.z)/(q.z-prev.z);
                const float x=prev.x+t*(q.x-prev.x),y=prev.y+t*(q.y-prev.y);
                if(std::fabs(x)<=2.56f-radius&&y<=floorY+2.10f-radius){
                    ++score;resetIn=1.30f;
                }
            }
            if(resetIn<=0.f&&(std::fabs(q.x)>19.25f||std::fabs(q.z)>27.72f))resetIn=.85f;
            if(resetIn>0.f||(dot(shot,shot)<.0121f&&ball.y<=restY+.003f))shot=V3(0,0,0);
        }
        ballPrompt();
    }
    // Five parallel head paths cover the crown and both shoulders. Use a
    // smaller gap than the near clip distance to avoid seeing through soffits.
    float headroom(V3 base,float rise)const{
        float d=rise+.023f;
        auto crown=contact9::sweep(room,base+V3(0,stature-.159f,0),V3(0,d,0),.158f);
        if(crown.hit)d*=crown.fraction;
        for(auto offset:{V3{},V3(.158f,0,0),V3(-.158f,0,0),V3(0,0,.158f),V3(0,0,-.158f)}){
            V3 start=base+offset+V3(0,stature-.065f,0);
            float hit=ray7(room,start,{0,1,0},d+.067f,.0002f);
            if(hit<=d+.067f)d=lo(d,hi(0.f,hit-.068f));
        }
        return d;
    }
    bool canStep(V3 next,float&h)const{
        if(!safe(next))return false;
        h=groundAt(next,grounded?stepHeight+.004f:.083f,3.55f);
        if(!grounded)return h>=feet.y-3.15f&&h<=feet.y+.084f;
        if(h-feet.y>stepHeight+.002f||feet.y-h>.619f)return false;
        float rise=h-feet.y;
        if(rise>.039f&&headroom(next,rise)<rise-.001f)return false;
        return true;
    }
    void advance(V3 delta){
        if(dot(delta,delta)<1.e-12f)return;
        V3 prior=feet;
        const float lift=grounded?stepHeight:.034f;
        V3 next=contact9::slide(room,prior,delta,lift+hull,stature-hull,hull,true);
        float floor=0;
        if(!canStep(next,floor)){
            // At the boundary of the navigable mesh, retain lateral movement.
            V3 d=next-prior;
            bool alongX=std::abs(d.x)>=std::abs(d.z);
            V3 a={d.x,0,0},b={0,0,d.z};if(!alongX)std::swap(a,b);
            auto retry=[&](V3 v){
                if(dot(v,v)<1.e-11f)return false;
                next=contact9::slide(room,prior,v,lift+hull,stature-hull,hull,true);
                return canStep(next,floor);
            };
            if(!retry(a)&&!retry(b))return;
        }
        if(grounded){
            if(prior.y-floor>stepHeight+.017f){grounded=false;vy=0.f;}
            else next.y=floor;
        }
        feet=next;
    }
    void moveAxis(float distance,bool xAxis){
        const int n=std::max(1,int(std::ceil(std::abs(distance)/.05f)));
        V3 v=xAxis?V3(distance/n,0,0):V3(0,0,distance/n);
        for(int i=0;i<n;i++)advance(v);
    }
    void tick(float dt,float right,float forward,bool run){
        grace=grounded?.085f:hi(0.f,grace-dt);
        if(jumpBuffer>0&&grace>0){
            vy=5.47f;grounded=false;grace=jumpBuffer=0.f;
            landDip=0.f;landSpeed=.21f;
        }
        jumpBuffer=hi(0.f,jumpBuffer-dt);
        if(!grounded){
            vy-=((vy>0&&!jumpHeld)?25.1f:18.6f)*dt;
            float dy=vy*dt;
            if(dy>0){
                float available=headroom(feet,dy);
                if(available<dy){dy=hi(0,available);vy=0;}
            }
            const float floor=groundAt(feet,.098f,3.55f);
            if(vy<=0&&feet.y+dy<=floor+.0005f){
                landSpeed=-lo(2.62f,std::abs(vy)*.533f);
                feet.y=floor;viewH=floor;vy=0;grounded=true;
            }else feet.y+=dy;
        }
        const float l=hi(1.f,std::sqrt(right*right+forward*forward));
        const float c=std::cos(yaw),s=std::sin(yaw);
        const V3 input={(right*c-forward*s)/l,0,(-right*s-forward*c)/l};
        const bool moving=dot(input,input)>.0001f;
        V3 target=input*(run?sprintSpeed:walkSpeed);
        // Break traction deliberately in air, but plant the feet indoors.
        // A reversal sheds existing momentum faster than a fresh start.
        float accel=moving?8.8f:4.15f;
        if(grounded){
            float v=len(velocity),along=dot(input,velocity);
            if(!moving)accel=42.f+3.f*v;
            else if(along<-.03f)accel=44.f+2.5f*v;
            else if(along>len(target)+.05f)accel=35.f;
            else accel=23.2f+12.f*limit7((v-along)/1.8f);
        }
        V3 change=target-velocity;
        velocity+=change*lo(1.f,accel*dt/hi(.000001f,len(change)));
        const V3 old=feet;
        advance(velocity*dt);
        V3 actual=(feet-old)/dt;actual.y=0;speed=len(actual);
        if(speed+.015f<len(velocity)){
            // Discard only the blocked component. This prevents a spring-like
            // launch when a player holding W reaches the end of a wall.
            V3 lost=velocity-actual;
            if(dot(lost,lost)>.003f)velocity=actual;
        }
        if(moving){
            const float a=std::atan2(-input.x,-input.z)-heading;
            heading=approach(heading,heading+std::atan2(std::sin(a),std::cos(a)),22.f,dt);
        }
        if(grounded&&speed>.026f){
            stride+=dt*lo(14.4f,speed*2.33f+1.68f);
            if(stride>2.f*pi)stride-=2.f*pi;
        }
        if(feet.y< -7.f||!std::isfinite(feet.y)){go(active);return;}
        pace=approach(pace,limit7(speed/3.4f),19.f,dt);
        runBlend=approach(runBlend,limit7((speed-3.1f)/2.7f),13.f,dt);
        airBlend=approach(airBlend,grounded?0.f:1.f,23.f,dt);
        landSpeed+=(-320.f*landDip-29.f*landSpeed)*dt;
        landDip=limit7(landDip+landSpeed*dt,-.075f,.025f);
        viewH=grounded?approach(viewH,feet.y,20.f,dt):feet.y;
        if(std::fabs(viewH-feet.y)<.0001f)viewH=feet.y;
        cloth.tick(dt,speed,stride,vy);
        simulateBall(dt);
    }
    void step(float dt,float right,float forward,bool run,bool jump){
        if(jump&&!jumpHeld)jumpBuffer=jumpWindow;
        jumpHeld=jump;
        if(!(dt>0.f))return;
        dt=lo(dt,.10f);
        const int n=(int)std::ceil(dt*120.f);
        for(int k=0;k<n;++k)tick(dt/(float)n,right,forward,run);
    }
    V3 camera(float dt){
        if(first)return V3(feet.x,viewH+eye+landDip+.0045f*std::sin(stride*2.f)*pace*(1-airBlend),feet.z);
        // Frame the shoulders when the wheel is pulled in for inspection.
        const float portrait=limit7((2.05f-zoom)/1.03f);
        const V3 pivot(feet.x,viewH+eye+.06f+landDip*.46f-.29f*portrait,feet.z);
        const float c=std::cos(yaw),s=std::sin(yaw),ct=std::cos(tilt),st=std::sin(tilt);
        const V3 back(s*ct,st,c*ct);
        const float reach=hi(.04f,st<0.f?lo(zoom,1.16f/-st):zoom);
        // Continuous camera boom, not a centre ray plus four blind strips.
        // Pull in immediately; retain the damped release when a door clears.
        auto obstacle=contact9::sweep(room,pivot,back*reach,.132f);
        float limit=obstacle.hit?hi(.04f,reach*obstacle.fraction-.008f):reach;
        lagDist=limit<lagDist?limit:approach(lagDist,limit,9.f,hi(0.f,dt));
        return pivot+back*hi(.04f,lagDist);
    }
};
} // namespace walk7
