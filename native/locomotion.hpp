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
    static constexpr int destinations=45;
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
    float ballRoll=0.f;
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
    void stop(){velocity={};speed=pace=jumpBuffer=0; jumpHeld=false;}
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
            if(p.x>87.6f||p.x< -79.45f||p.z>74.73f||p.z< -85.2f)return false;
            if(p.z> -21.f&&p.x< -84.5f+.344f*(p.z+21.f)){
                // The open-air B1 terrace and its 1F stair extend to the west verge.
                V3 f=local(p);
                if(f.x< -39.34f||f.z< -26.65f||f.z>9.5f)return false;
            }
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
    void ballPrompt(){
        const V3 d=feet-ball;
        nearBall=!room&&resetIn<=0.f&&kickDelay<=0.f&&dot(d,d)<2.07f*2.07f;
    }
    void resetBall(){
        ball=world(.87f,15.45f,restY);shot=V3(0,0,0);
        ballRoll=resetIn=kickDelay=0.f;ballPrompt();
    }
    Body(){resetBall();}
    void go(int i){
        struct Spot {V3 p;float a,t;int r;};
        static const Spot places[]={
            {world(0,17),fieldAngle,.32f,0}, {world(-8.5f,-4),1.93f,-.095f,0},
            {{18,.35f,-31},pi/2,-.05f,0}, {{13.8f,-3.95f,3.6f},-pi/2,-.115f,0},
            {{84.6f,.174f,41},pi/2,-.145f,0}, {{53,.32f,-37},1.51f,-.068f,0},
            {{-7,5.46f,-31},1.54f,-.03f,0}, {world(7.5f,10,20.89f,true),fieldAngle,.104f,0},
            {world(-7.7f,13,5.491f,true),0,-.035f,0}, {world(8.11f,28.05f,-3.95f),fieldAngle,.038f,0},
            {world(9,21.9f,.236f,true),.93f,.06f,0}, {{35.01f,.588f,-58.72f},2.41552f,-.1383f,0},
            {{58.39f,.258f,12.9f},0,.05f,0}, {{17.24f,5.493f,-19.37f},-pi/2,.035f,0},
            {world(9,-32),.25f,-.125f,0},
            {world(22.3f,-19,.236f),1.74f,.06f,0},
            {world(25.46f,-32,.15f),fieldAngle+pi/2,.405f,0},
            {world(-10.741f,.58f,-3.91f),2.276f,.082f,0},
            {{40.5f,5.485f,-58.25f},1.558f,.014f,0},
            {{47.993f,5.485f,-57.66f},0,-.048f,0},
            {{25.43f,5.485f,34.3f},pi/2,-.044f,0},
            {world(32.01f,16,.15f),fieldAngle+pi/2,-.046f,0},
            {{7.38f,.15f,34.22f},-0.454995f,.067f,0}, // garden bridge
            {world(-31.287f,-9.60f,-3.95f),fieldAngle+1.025f,-.142f,0},
#include "extra_stops.inc"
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
            shot.y-=10.3f*dt;ball+=shot*dt;
            if(ball.y<restY){ball.y=restY;shot.y=shot.y<-.52f?-shot.y*.33f:0.f;}
            const float drag=std::exp(-dt*(ball.y<restY+.009f?.49f:.095f));
            ballRoll+=dt*std::sqrt(shot.x*shot.x+shot.z*shot.z)/radius;
            if(ballRoll>2.f*pi)ballRoll-=2.f*pi;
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
        float accel=grounded?(moving?(dot(target,velocity)<-.03f?29.f:18.8f):25.6f):(moving?8.8f:4.15f);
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
            heading=approach(heading,heading+std::atan2(std::sin(a),std::cos(a)),17.f,dt);
        }
        if(grounded&&speed>.026f){
            stride+=dt*lo(14.4f,speed*2.33f+1.68f);
            if(stride>2.f*pi)stride-=2.f*pi;
        }
        if(feet.y< -7.f||!std::isfinite(feet.y)){go(active);return;}
        pace=approach(pace,limit7(speed/3.4f),16.f,dt);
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
        if(first)return V3(feet.x,viewH+eye+landDip+.007f*std::sin(stride*2.f)*pace*(1-airBlend),feet.z);
        const V3 pivot(feet.x,viewH+eye+.06f+landDip*.46f,feet.z);
        const float c=std::cos(yaw),s=std::sin(yaw),ct=std::cos(tilt),st=std::sin(tilt);
        const V3 back(s*ct,st,c*ct),side(c*.082f,0,-s*.082f),up(-s*st*.065f,ct*.065f,-c*st*.065f);
        const float reach=hi(.04f,st<0.f?lo(zoom,1.16f/-st):zoom);
        float limit=reach;
        const V3 samples[]={pivot,pivot+side,pivot-side,pivot+up,pivot-up};
        for(const V3& p:samples){
            const float hit=ray7(room,p,back,limit+.17f,.0002f);
            limit=lo(limit,hi(.04f,hit-.17f));
        }
        lagDist=limit<lagDist?limit:approach(lagDist,limit,9.f,hi(0.f,dt));
        return pivot+back*hi(.04f,lagDist);
    }
};
} // namespace walk7
