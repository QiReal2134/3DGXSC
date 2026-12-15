#pragma once
// Main translation unit provides Unicode Win32/WindowsX, world.hpp and locomotion.hpp.
#include "daylight.hpp"
#include "panel_geometry.hpp"
#include "fixtures.hpp"

struct Control7 {
    walk7::Body p;
    fixtures12::RoomActions fixtures;
    bool rightHeld=false;
    int toolWheel=0,nibWheel=0;
    Sky9 sky;
    Flight9 drone;
    int page=0,category=0,focus=-1,navigate=-1;
    bool guiding=false,shootPhoto=false,photoFailed=false,focusPhoto=false;
    float photoNotice=0;
    bool scrub=false,rtAvailable=false;
    float pendingX=0,pendingY=0,notice=0,avatarNotice=0,arrived=5;
    float uiScale()const{return std::min(width/1600.f,height/900.f);}
    int hit(int x,int y)const{auto q=gxpanel7::logical(x+.5f,y+.5f,float(width),float(height));return gxpanel7::hit(q.x,q.y,page,category);}
    void timeline(int x){
        auto box=gxpanel7::placeBox(gxpanel7::slider);float f=limit7((x/uiScale()-box.x)/box.w);
        sky.setTime(std::min(1439.f,std::round(f*1440)));notice=3.f;
    }
    void adjustTime(int m){sky.setTime(sky.minutes+m);notice=3.f;}
    void selectWeather(int which){sky.set(which);notice=3.f;}
    void changePage(int v){
        if(scrub&&GetCapture()==hwnd)ReleaseCapture();
        page=(v+3)%3;focus=-1;scrub=false;
    }
    void changeCategory(int v){category=(v+index8::categories)%index8::categories;focus=-1;}
    void action(int id){
        if(id>=0&&id<walk7::Body::destinations){choose(id);return;}
        if(id>=index8::category&&id<index8::category+index8::categories){changeCategory(id-index8::category);return;}
        if(id>=gxpanel7::tab&&id<gxpanel7::tab+3){changePage(id-gxpanel7::tab);return;}
        if(id>=gxpanel7::preset&&id<gxpanel7::preset+3){selectWeather(id-gxpanel7::preset);return;}
        switch(id){
            case index8::goOn:pause(false);break;
            case index8::exitApp:unlock();quit=true;break;
            case index8::teleport:case index8::guide:guiding=id==index8::guide;break;
            case gxpanel7::earlier:adjustTime(-30);break;
            case gxpanel7::later:adjustTime(30);break;
            case gxpanel7::autoTime:sky.cycle=!sky.cycle;break;
            case gxpanel7::trace:if(rtAvailable)sky.cycleRT();break;
            case gxpanel7::adaptive:sky.adaptive=!sky.adaptive;sky.forcedScale=1;break;
            case gxpanel7::frameCap:sky.cap=!sky.cap;break;
        }
    }
    HWND hwnd=nullptr;
    bool quit=false, menu=false, hud=true, locked=false, stats=false, fly=false;
    V3 eye{0,0,0};
    float yaw=0.f, tilt=0.f;
    int width=1280, height=720;

    bool hidden=false, fullscreen=true, minimized=false, raw=false, wasFirst=true;
    bool down[256]={};
    float accumulator=0.f;
    RECT windowed{0,0,1280,720};
    POINT restoreCursor{0,0};

    void releaseRight(){
        fixtures.release();rightHeld=false;nibWheel=0;
    }
    bool boardWheel(int delta){
        if(!fixtures.boardHeld()&&(fixtures.held>=0||!fixtures.boardAim()||fixtures.onTray)){
            toolWheel=0;return false;
        }
        int& wheel=fixtures.boardHeld()?nibWheel:toolWheel;
        wheel+=delta;
        int steps=wheel/WHEEL_DELTA;wheel%=WHEEL_DELTA;
        if(fixtures.boardHeld()){
            if(fixtures.tool&&steps){
                fixtures.nib=std::clamp(fixtures.nib+steps,0,2);
                fixtures.contact();
            }
        }else fixtures.tool=(fixtures.tool+5+steps%5)%5;
        return true;
    }
    void clearKeys(){
        releaseRight();fixtures.aim=-1;fixtures.blocked=0;toolWheel=0;
        std::memset(down,0,sizeof down);
        p.stop();drone.stop();pendingX=pendingY=0;accumulator=0.f;
        if(scrub&&GetCapture()==hwnd)ReleaseCapture();scrub=false;
    }
    void measure(){
        RECT r{};
        if(hwnd&&GetClientRect(hwnd,&r)&&r.right>0&&r.bottom>0){
            width=(int)r.right;height=(int)r.bottom;
        }
    }
    POINT middle()const{
        POINT c{width/2,height/2};
        ClientToScreen(hwnd,&c);return c;
    }
    void confine(){
        if(!locked||!hwnd||hidden)return;
        POINT a{0,0},b{width,height};
        ClientToScreen(hwnd,&a);ClientToScreen(hwnd,&b);
        RECT r{a.x,a.y,b.x,b.y};
        if(r.right>r.left&&r.bottom>r.top)ClipCursor(&r);
    }
    void unlock(){
        if(!locked)return;
        locked=false;
        if(hidden)return;
        ClipCursor(nullptr);
        SetCursor(LoadCursorW(nullptr,IDC_ARROW));
        if(hwnd&&GetForegroundWindow()==hwnd)SetCursorPos(restoreCursor.x,restoreCursor.y);
    }
    void lock(){
        if(locked||menu||hidden||!hwnd||minimized||GetForegroundWindow()!=hwnd)return;
        GetCursorPos(&restoreCursor);
        locked=true;confine();SetCursor(nullptr);
        POINT c=middle();SetCursorPos(c.x,c.y);
    }
    void pause(bool value){
        clearKeys();menu=value;focus=-1;if(!value)guiding=false;
        if(menu)unlock();else lock();
    }
    void turn(float dx,float dy,float sensitivity){
        p.yaw=std::remainder(p.yaw-dx*sensitivity,2.f*PI7);
        p.tilt=limit7(p.tilt+dy*sensitivity,p.first?-1.553f:-.72f,p.first?1.553f:1.12f);
    }
    void look(float dx,float dy){
        if(!dx&&!dy)return;
        if(fixtures.mechanical()){fixtures.drag(dx,dy,p.feet);return;}
        if(fixtures.boardHeld()){
            // Process the actual stroke, including a short press/move/release
            // between frames. No smoothing tail can erase after release.
            int n=std::min(32,1+int(std::max(std::abs(dx),std::abs(dy))/24.f));
            for(int i=0;i<n;++i){
                turn(dx/n,dy/n,.00123f);
                eye=p.camera(0);yaw=p.yaw;tilt=p.tilt;target();
            }
            return;
        }
        pendingX+=dx;pendingY+=dy;
    }
    void filterView(float dt){
        float a=1.f-std::exp(-dt*108.f),dx=pendingX*a,dy=pendingY*a;
        pendingX-=dx;pendingY-=dy;
        turn(dx,dy,.00223f);
    }
    void visit(int i){
        bool resume=menu||locked;
        if(fly){p.first=wasFirst;fly=false;}
        clearKeys();navigate=-1;guiding=false;p.go(i);menu=false;arrived=4.f;filterView(0);
        eye=p.camera(0);yaw=p.yaw;tilt=p.tilt;
        if(resume)lock();
    }
    void freeCamera(){
        clearKeys();
        if(!fly){
            wasFirst=p.first;
            eye=p.camera(0);
            p.first=true;fly=true;p.nearBall=false;
        }else{
            // Return to the saved walker, not an arbitrary roof or unwalkable
            // prop underneath the camera. The view direction is preserved.
            fly=false;p.first=wasFirst;p.lagDist=p.zoom;filterView(0);p.ballPrompt();
            eye=p.camera(0);
        }
    }
    void choose(int i){
        if(!guiding){visit(i);return;}
        if(fly)freeCamera();
        navigate=i;pause(false);
    }
    void highView(){
        if(!fly)freeCamera();
        drone.stop();V3 origin(eye.x,148.f,eye.z);
        float h=ray7(p.room,origin,V3(0,-1,0),158.f);
        eye.y=std::min(150.f,std::max(38.f,origin.y-h+8.f));p.tilt=.58f;
        notice=3;
    }
    void toggleScreen(){
        if(!hwnd||hidden)return;
        const bool relock=locked;unlock();
        MONITORINFO mi{};mi.cbSize=sizeof mi;
        GetMonitorInfoW(MonitorFromWindow(hwnd,MONITOR_DEFAULTTONEAREST),&mi);
        if(!fullscreen){
            if(IsZoomed(hwnd))ShowWindow(hwnd,SW_RESTORE);
            GetWindowRect(hwnd,&windowed);
        }
        fullscreen=!fullscreen;
        RECT r=fullscreen?mi.rcMonitor:windowed;
        SetWindowLongPtrW(hwnd,GWL_STYLE,(fullscreen?WS_POPUP:WS_OVERLAPPEDWINDOW)|WS_VISIBLE);
        SetWindowPos(hwnd,HWND_TOP,r.left,r.top,r.right-r.left,r.bottom-r.top,
                     SWP_NOOWNERZORDER|SWP_FRAMECHANGED|SWP_SHOWWINDOW);
        measure();clearKeys();if(relock)lock();
    }
    void keyDown(int k,bool repeat){
        if(k<0||k>=256||repeat||down[k])return;
        down[k]=true;
        if(k==VK_F11){toggleScreen();return;}
        if(k==VK_F12){
            if(!menu){shootPhoto=true;focusPhoto=down[VK_SHIFT]||down[VK_LSHIFT]||down[VK_RSHIFT];}
            return;
        }
        if(k==VK_ESCAPE){if(!menu)changePage(0);pause(!menu);return;}
        if(k=='M'||k=='K'||k=='H'){
            int next=k=='H'?2:k=='K'?1:0;
            if(menu&&page==next)pause(false);
            else{changePage(next);if(!menu)pause(true);}
            return;
        }
        if(k=='N'){
            if(menu){if(page!=0)changePage(0);guiding=!guiding;}
            else if(navigate>=0)navigate=-1;
            else{changePage(0);pause(true);guiding=true;}
            return;
        }
        if(k>=VK_F5&&k<=VK_F7){selectWeather(k-VK_F5);return;}
        if(k=='P'){sky.cycle=!sky.cycle;notice=3;return;}
        if(k==VK_OEM_4||k==VK_OEM_6){adjustTime((k==VK_OEM_4?-1:1)*(down[VK_SHIFT]?5:30));return;}
        if(k==VK_F8){action(gxpanel7::trace);notice=3;return;}
        if(k==VK_F9){action(gxpanel7::adaptive);notice=3;return;}
        if(k==VK_F1){hud=!hud;return;}
        if(k==VK_F3){stats=!stats;return;}
        if(k>=VK_NUMPAD0&&k<=VK_NUMPAD9)k='0'+k-VK_NUMPAD0;
        if(k>='0'&&k<='9'){choose(k=='0'?13:k-'1');return;}
        if(k==VK_PRIOR||k==VK_NEXT){visit((p.active+(k==VK_PRIOR?walk7::Body::destinations-1:1))%walk7::Body::destinations);return;}
        if(menu){
            if(k==VK_TAB){changePage(page+(down[VK_SHIFT]?-1:1));return;}
            if(page==0&&(k=='A'||k=='D')){changeCategory(category+(k=='A'?-1:1));return;}
            if(k==VK_RETURN){action(focus<0?index8::goOn:focus);return;}
            if(page==1&&(k==VK_LEFT||k==VK_RIGHT)){adjustTime(k==VK_LEFT?-15:15);return;}
            if(page==0&&(k==VK_LEFT||k==VK_RIGHT||k==VK_UP||k==VK_DOWN)){
                focus=gxpanel7::moveFocus(focus,category,(k==VK_RIGHT)-(k==VK_LEFT),(k==VK_DOWN)-(k==VK_UP));
            }
            return;
        }
        if((k=='Z'||k=='Y')&&(down[VK_CONTROL]||down[VK_LCONTROL]||down[VK_RCONTROL])){
            if(!fly&&!rightHeld){
                target();
                if(fixtures.boardAim()&&!fixtures.onTray)fixtures.eraser.restore(fixtures.aim,k=='Y');
            }
            return; // Ctrl+Y never switches to the overhead camera.
        }
        switch(k){
            case 'J':
                if(fly)freeCamera();
                releaseRight();
                p.cycleAvatar();p.first=false;p.lagDist=p.zoom;filterView(0);
                avatarNotice=2.f;break;
            case 'G':freeCamera();notice=3;break;
            case 'Y':highView();break;
            case 'X':if(fly)drone.stop();break;
            case 'V':
                if(!fly){releaseRight();p.first=!p.first;p.lagDist=p.zoom;filterView(0);}
                break;
            case 'T':visit(p.active);break;
            case 'B':if(!p.room)p.resetBall();break;
            case 'F':if(!fly)p.kick();break;
            case VK_SPACE:if(!fly)p.jumpBuffer=walk7::Body::jumpWindow;break;
            default:break;
        }
    }
    V3 sight()const{
        float ct=std::cos(tilt);
        return {-std::sin(yaw)*ct,-std::sin(tilt),-std::cos(yaw)*ct};
    }
    void target(){
        fixtures.aim=-1;
        if(menu||minimized||fly||p.room||!fixtures.enabled){releaseRight();return;}
        fixtures.aim=fixtures.pick(eye,p.feet+V3(0,walk7::Body::eye,0),sight());
        fixtures.contact();
    }
    void rightClick(){
        if(rightHeld||menu||minimized||fly||(!hidden&&GetForegroundWindow()!=hwnd))return;
        rightHeld=true;
        if(!locked)lock();
        target();fixtures.begin(sight());
        if(fixtures.held>=0)pendingX=pendingY=0;
    }
    void click(int x,int y){
        if(menu){
            if(x<0||y<0||x>=width||y>=height)return;
            int id=hit(x,y);focus=-1;
            if(id==gxpanel7::slider){scrub=true;if(!hidden)SetCapture(hwnd);timeline(x);}
            else action(id);
        }else if(!locked)lock();
        else if(!fly)p.kick();
    }
    static LRESULT CALLBACK proc(HWND h,UINT msg,WPARAM wp,LPARAM lp){
        auto* self=reinterpret_cast<Control7*>(GetWindowLongPtrW(h,GWLP_USERDATA));
        if(msg==WM_NCCREATE){
            self=static_cast<Control7*>(reinterpret_cast<CREATESTRUCTW*>(lp)->lpCreateParams);
            self->hwnd=h;SetWindowLongPtrW(h,GWLP_USERDATA,reinterpret_cast<LONG_PTR>(self));
        }
        if(!self)return DefWindowProcW(h,msg,wp,lp);
        Control7& c=*self;
        switch(msg){
            case WM_CLOSE:c.unlock();c.quit=true;return 0;
            case WM_DESTROY:c.unlock();c.quit=true;return 0;
            case WM_NCDESTROY:
                SetWindowLongPtrW(h,GWLP_USERDATA,0);c.hwnd=nullptr;break;
            case WM_ERASEBKGND:return 1;
            case WM_GETMINMAXINFO:{
                auto* m=reinterpret_cast<MINMAXINFO*>(lp);
                m->ptMinTrackSize.x=640;m->ptMinTrackSize.y=400;return 0;
            }
            case WM_SIZE:
                c.minimized=wp==SIZE_MINIMIZED;
                if(c.minimized){c.clearKeys();c.unlock();}
                else{c.measure();c.confine();}
                return 0;
            case WM_MOVE:if(c.locked)c.confine();return 0;
            case WM_DPICHANGED:{
                auto* r=reinterpret_cast<RECT*>(lp);
                if(r&&!c.hidden)SetWindowPos(h,nullptr,r->left,r->top,r->right-r->left,r->bottom-r->top,
                                             SWP_NOZORDER|SWP_NOACTIVATE);
                c.measure();c.confine();return 0;
            }
            case WM_ACTIVATEAPP:if(wp)break;[[fallthrough]];
            case WM_KILLFOCUS:
            case WM_CANCELMODE:
                c.clearKeys();if(c.locked){c.unlock();c.menu=true;}break;
            case WM_SETCURSOR:
                if(c.locked&&LOWORD(lp)==HTCLIENT){SetCursor(nullptr);return TRUE;}break;
            case WM_INPUT:{
                if(c.raw&&c.locked&&!c.menu&&GET_RAWINPUT_CODE_WPARAM(wp)==RIM_INPUT){
                    RAWINPUT input{};UINT bytes=sizeof input;
                    UINT n=GetRawInputData(reinterpret_cast<HRAWINPUT>(lp),RID_INPUT,&input,&bytes,sizeof(RAWINPUTHEADER));
                    if(n!=UINT(-1)&&n>=sizeof(RAWINPUTHEADER)&&input.header.dwType==RIM_TYPEMOUSE){
                        const RAWMOUSE& m=input.data.mouse;
                        if(!(m.usFlags&MOUSE_MOVE_ABSOLUTE))c.look((float)m.lLastX,(float)m.lLastY);
                        else c.raw=false;
                    }
                }
                // DefWindowProc releases foreground raw input packet resources.
                break;
            }
            case WM_MOUSEMOVE:
                if(c.menu){c.focus=-1;if(c.scrub)c.timeline(GET_X_LPARAM(lp));}
                return 0;
            case WM_LBUTTONUP:if(c.scrub){c.timeline(GET_X_LPARAM(lp));c.scrub=false;if(GetCapture()==h)ReleaseCapture();}return 0;
            case WM_CAPTURECHANGED:c.scrub=false;c.releaseRight();break;
            case WM_LBUTTONDOWN:c.click(GET_X_LPARAM(lp),GET_Y_LPARAM(lp));return 0;
            case WM_RBUTTONDOWN:c.rightClick();return 0;
            case WM_RBUTTONUP:c.releaseRight();return 0;
            case WM_CONTEXTMENU:if(HWND(wp)==h)return 0;break;
            case WM_MOUSEWHEEL:
                if(c.menu&&c.page==1)c.adjustTime(5*GET_WHEEL_DELTA_WPARAM(wp)/WHEEL_DELTA);
                else if(c.fly&&!c.menu){c.drone.cruise=limit7(c.drone.cruise*std::pow(1.15f,float(GET_WHEEL_DELTA_WPARAM(wp))/WHEEL_DELTA),2.f,15.f);c.notice=2;}
                else if(!c.menu&&!c.fly&&!c.boardWheel(GET_WHEEL_DELTA_WPARAM(wp))&&!c.p.first)
                    c.p.zoom=limit7(c.p.zoom-(c.p.zoom<2.05f?.18f:.54f)*GET_WHEEL_DELTA_WPARAM(wp)/WHEEL_DELTA,1.02f,9.2f);
                return 0;
            case WM_KEYDOWN:c.keyDown((int)wp,(lp&(LPARAM(1)<<30))!=0);return 0;
            case WM_KEYUP:if(wp<256)c.down[wp]=false;return 0;
            case WM_SYSKEYDOWN:
                if(wp==VK_F4&&(lp&(LPARAM(1)<<29))){c.unlock();c.quit=true;return 0;}
                if(wp==VK_F11){c.keyDown(VK_F11,(lp&(LPARAM(1)<<30))!=0);return 0;}
                break;
            case WM_SYSKEYUP:if(wp<256)c.down[wp]=false;break;
            default:break;
        }
        return DefWindowProcW(h,msg,wp,lp);
    }
    void open(bool hide){
        hidden=hide;fullscreen=!hidden;quit=false;menu=false;
        HINSTANCE instance=GetModuleHandleW(nullptr);
        const wchar_t* name=L"GXSC11.Native.Viewport";
        WNDCLASSEXW wc{};wc.cbSize=sizeof wc;wc.style=CS_HREDRAW|CS_VREDRAW;
        wc.lpfnWndProc=&Control7::proc;wc.hInstance=instance;
        wc.hCursor=LoadCursorW(nullptr,IDC_ARROW);wc.lpszClassName=name;
        wc.hIcon=LoadIconW(instance,MAKEINTRESOURCEW(101));
        if(!wc.hIcon)wc.hIcon=LoadIconW(nullptr,IDI_APPLICATION);
        wc.hIconSm=(HICON)LoadImageW(instance,MAKEINTRESOURCEW(101),IMAGE_ICON,GetSystemMetrics(SM_CXSMICON),GetSystemMetrics(SM_CYSMICON),LR_SHARED);
        if(!wc.hIconSm)wc.hIconSm=wc.hIcon;
        if(!RegisterClassExW(&wc)&&GetLastError()!=ERROR_CLASS_ALREADY_EXISTS)
            throw std::runtime_error("Cannot register campus window");
        MONITORINFO mi{};mi.cbSize=sizeof mi;
        POINT origin{0,0};
        if(!GetMonitorInfoW(MonitorFromPoint(origin,MONITOR_DEFAULTTOPRIMARY),&mi))
            throw std::runtime_error("Cannot query desktop dimensions");
        int w=(int)(mi.rcWork.right-mi.rcWork.left),h=(int)(mi.rcWork.bottom-mi.rcWork.top);
        int ww=std::min(1440,std::max(640,w*4/5)),wh=std::min(900,std::max(400,h*4/5));
        windowed.left=mi.rcWork.left+(w-ww)/2;windowed.top=mi.rcWork.top+(h-wh)/2;
        windowed.right=windowed.left+ww;windowed.bottom=windowed.top+wh;
        RECT r=hidden?RECT{0,0,1280,720}:mi.rcMonitor;
        hwnd=CreateWindowExW(0,name,L"高新三初 · 校园漫游 13",WS_POPUP,
              r.left,r.top,r.right-r.left,r.bottom-r.top,nullptr,nullptr,instance,this);
        if(!hwnd)throw std::runtime_error("Cannot create campus window");
        measure();p.first=true;visit(13);
        if(!hidden){
            RAWINPUTDEVICE device{1,2,0,hwnd};
            raw=RegisterRawInputDevices(&device,1,sizeof device)!=FALSE;
            ShowWindow(hwnd,SW_SHOW);UpdateWindow(hwnd);measure();
        }
    }
    void step(float dt){
        MSG m{};
        while(PeekMessageW(&m,nullptr,0,0,PM_REMOVE)){
            if(m.message==WM_QUIT){quit=true;unlock();break;}
            TranslateMessage(&m);DispatchMessageW(&m);
            if(quit)break;
        }
        if(quit||!hwnd)return;
        dt=limit7(dt,0.f,.10f);
        if(!minimized)sky.tick(dt,menu);
        if(!menu){photoNotice=std::max(0.f,photoNotice-dt);notice=std::max(0.f,notice-dt);avatarNotice=std::max(0.f,avatarNotice-dt);arrived=std::max(0.f,arrived-dt);}
        if(!menu&&!minimized){
            if(locked&&!raw){
                POINT here{},center=middle();
                if(GetCursorPos(&here)&&(here.x!=center.x||here.y!=center.y)){
                    look(float(here.x-center.x),float(here.y-center.y));SetCursorPos(center.x,center.y);
                }
            }
            fixtures.flush();
            filterView(dt);
            float x=float(down['D']||down[VK_RIGHT])-float(down['A']||down[VK_LEFT]);
            float f=float(down['W']||down[VK_UP])-float(down['S']||down[VK_DOWN]);
            bool run=down[VK_SHIFT]||down[VK_LSHIFT]||down[VK_RSHIFT];
            if(!fixtures.mechanical())
                p.yaw=std::remainder(p.yaw+dt*2.16f*(float(down['Q'])-float(down['R'])),2.f*PI7);
            constexpr float fixed=1.f/120.f;
            accumulator+=dt;
            while(accumulator+1e-8f>=fixed){
                fixtures.tick(fixed,p.feet);
                if(!fly)p.step(fixed,x,f,run,down[VK_SPACE]);
                accumulator-=fixed;
            }
            if(fly){
                float up=float(down[VK_SPACE]||down['E'])-float(down['C']||down[VK_CONTROL]);
                drone.tick(eye,p.room,p.yaw,x,f,up,run,down['Z'],down['X'],dt);
                p.simulateBall(dt);p.nearBall=false;
            }else{
                eye=p.camera(dt);
            }
        }else if(!fly)eye=p.camera(0.f);
        yaw=p.yaw;tilt=p.tilt;target();
    }
    ~Control7(){unlock();if(hwnd)DestroyWindow(hwnd);}
};
