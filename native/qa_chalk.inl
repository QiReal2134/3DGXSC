// This file runs only under --qa --fixtures. All edits go through the
// same mouse packets, scrolling, aiming and key chords as normal play.
{
 face(Blackboard);
 auto wheel=[&](int delta){SendMessageW(c.hwnd,WM_MOUSEWHEEL,MAKEWPARAM(0,delta),0);};
 auto redo=[&](){key(VK_CONTROL,true);tap('Y');key(VK_CONTROL,false);frames(1);check(!c.fly,"Ctrl+Y activated aerial view");};
 auto ink=[&](int id,V3 p){return eraser.valueAt(id,p.z,p.y);};
 auto colour=[&](int want){
  check(act.boardAim()&&!act.onTray&&!c.rightHeld,"Cannot select a tool off the board");
  wheel((want-act.tool)*WHEEL_DELTA);check(act.tool==want,"Wrong tool after scrolling");
 };
 auto to=[&](float z,float y){
  int id=act.held;
  V3 dir=V3(id%Count==Blackboard?27.1695f:16.6735f,y,z)+shift(id/Count)-c.eye;
  float yaw=std::atan2(-dir.x,-dir.z),pitch=std::atan2(-dir.y,std::hypot(dir.x,dir.z));
  moveMouse(std::remainder(c.p.yaw-yaw,2*PI7)/.00123f,(pitch-c.p.tilt)/.00123f);
  check(eraser.contact==id&&std::hypot(eraser.point.z-z,eraser.point.y-y)<.015f,"Missed chalk endpoint");
 };
 // Lift each actual stick from the tray, including the closely spaced pair.
 for(int t=1;t<=4;++t){
  pointAt(other,{27.107f,6.491f,Eraser::chalkZ[t-1]});
  check(act.onTray&&act.trayTool==t,"Wrong chalk stick under reticle");
  if(t==2)snap("25-chalk-tray");
  auto rev=eraser.revision;button(true);frames(5);
  check(act.tool==t&&eraser.contact<0&&eraser.revision==rev,"Pickup left a stray mark");
  if(t==2)snap("26-chalk-lift");
  moveMouse(0,-159,6);
  check(eraser.contact==other&&ink(other,eraser.point)==t+1,"Tray-to-board stroke failed");
  button(false);frames(5);undo();check(eraser.slate[other].cursor==0,"Tray stroke was not atomic");
 }
 face(Blackboard);undo();check(!eraser.erasedCount(Blackboard),"Test board was not restored");
 colour(0);wheel(60);check(!act.tool,"Fractional wheel was rounded up");
 wheel(60);check(act.tool==1,"High-resolution wheel steps not accumulated");
 wheel(-2*WHEEL_DELTA);check(act.tool==4,"Tool wrap failed");
 V3 start=touch(Blackboard,-20.45f,6.72f);wheel(-WHEEL_DELTA);check(act.nib==0,"Fine tip unavailable");
 to(-20.05f,6.72f);wheel(2*WHEEL_DELTA);check(act.nib==2,"Broad tip unavailable");
 to(-19.65f,6.72f);button(false);
 auto& sheet=eraser.slate[Blackboard];auto saved=sheet.mask;
 auto atInk=[&](float z,float y){return eraser.valueAt(Blackboard,z,y);};
 for(int j=0;j<=150;++j)check(atInk(start.z+.8f*j/150,6.72f)==5,"Gap in fast stroke");
 check(!atInk(-20.27f,6.73f)&&atInk(-19.88f,6.73f)==5,"Wheel did not change footprint");
 frames(60);check(sheet.mask==saved,"Mouse-up continued drawing");
 colour(3);touch(Blackboard,-20.15f,6.59f);to(-20.15f,6.9f);button(false);
 check(atInk(-20.15f,6.72f)==4,"Overlap not recoloured");
 undo();check(sheet.mask==saved,"Undo lost underlying blue ink");
 redo();check(atInk(-20.15f,6.72f)==4,"Redo failed to restore crossing");
 colour(0);touch(Blackboard,-20.15f,6.72f);button(false);
 check(atInk(-20.15f,6.72f)==1&&atInk(-20.35f,6.72f)==5&&atInk(-20.15f,6.86f)==4,"Eraser escaped footprint");
 undo();check(atInk(-20.15f,6.72f)==4,"Undo did not restore colour under felt");
 undo();undo();check(sheet.cursor==0,"Unexpected board history");
 // A few measured pen gestures beside the actual lesson, then erase a
 // small part and return it. No authored marks in the interactive player.
 auto path=[&](int t,std::initializer_list<V2> points){
  colour(t);auto p=points.begin();touch(Blackboard,p->x,p->y);
  if(act.nib!=1)wheel((1-act.nib)*WHEEL_DELTA);
  while(++p!=points.end())to(p->x,p->y);
  button(false);
 };
 path(4,{{-20.53f,6.87f},{-20.31f,7.16f},{-20.17f,6.98f},{-20.06f,7.09f},{-19.90f,6.87f},{-20.53f,6.87f}});
 auto branch=sheet.mask;redo();check(sheet.mask==branch,"Old redo survived a new stroke");
 path(1,{{-20.40f,7.04f},{-20.35f,7.025f},{-20.31f,7.064f},{-20.27f,7.026f},{-20.22f,7.045f}});
 colour(2);touch(Blackboard,-20.022f,7.225f);
 for(int j=1;j<=36;++j){float t=2*PI7*j/36;to(-20.10f+.078f*std::cos(t),7.225f+.078f*std::sin(t));}
 button(false);
 for(int j=0;j<8;++j){
  float t=PI7*j/4,dx=std::cos(t),dy=std::sin(t);
  path(2,{{-20.10f+.112f*dx,7.225f+.112f*dy},{-20.10f+.147f*dx,7.225f+.147f*dy}});
 }
 path(3,{{-18.94f,7.06f},{-18.81f,6.91f},{-18.51f,7.29f}});
 colour(2);touch(Blackboard,-19.368f,7.40f);to(-19.082f,7.39f);snap("27-chalk-writing");
 button(false);face(Blackboard);snap("28-four-colours");
 saved=sheet.mask;
 for(int code=2;code<=5;++code)
  check(std::count(saved.begin(),saved.end(),code)>25,"Missing colour on front board");
 colour(0);touch(Blackboard,-18.705f,7.043f);button(false);
 check(atInk(-18.705f,7.043f)==1&&atInk(-18.81f,6.91f)==4,"Partial wipe was not local");
 face(Blackboard);snap("29-erase-ink");undo();check(sheet.mask==saved,"Coloured drawing did not recover");
 face(Mural);colour(4);auto before=eraser.slate[Mural].mask;
 V3 origin=touch(Mural,-20.85f,7.44f);to(-20.57f,7.18f);to(-20.19f,7.59f);button(false);
 check(ink(Mural,origin)==5&&sheet.mask==saved,"Rear-board edit leaked");
 face(Mural);snap("30-mural-ink");undo();check(eraser.slate[Mural].mask==before,"Mural undo mismatch");
 for(int room=1;room<rooms;room++)for(int k:{Blackboard,Mural}){
  face(room*Count+k);colour(2);auto spot=touch(room*Count+k,-20.12f,7.21f);button(false);
  check(ink(room*Count+k,spot)==3,"Missing copied classroom ink");undo();
  check(ink(room*Count+k,spot)==0,"Copied classroom undo failed");
 }
 check(sheet.mask==saved&&eraser.slate[Mural].mask==before,"Classrooms shared chalk state");
 colour(0);
 std::cout<<"PASS CHALK four physical sticks, tray lift, wheel wrap, 3 widths, continuous stroke, no idle marks\n";
 std::cout<<"PASS CHALK crossing, local erase, exact undo/redo & branch, 16 independent boards, mask codes";
 for(int code=2;code<=5;++code)std::cout<<" "<<code<<":"<<std::count(saved.begin(),saved.end(),code);
 std::cout<<"\n";
}
