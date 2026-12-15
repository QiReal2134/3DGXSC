// Original examples for the eleven-plus-one classroom papers. The calendar,
// titles and times are illustrative, not an official term schedule.
void noticeWall(){
 const unsigned ink=0x2c3943,sage=0x386858,oxide=0xad4230,navy=0x355573,white=0xfffdf6;
 const unsigned colors[]={oxide,navy,sage,0x397891,0x995732,0x486851};
 const wchar_t* titles[]={L"语文 · 整本书阅读",L"数学 · 错题整理",L"自然笔记",L"读书会 · 第二期",
  L"汉字小课堂",L"校园艺术节",L"本周课程安排",L"班级公约",L"春日运动计划",L"图书角借阅须知",
  L"校园小报",L"社团活动一览"};
 const wchar_t* copy[][4]={
  {L"从目录出发，找到你感兴趣的章节。",L"带着一个问题阅读，用自己的话概括。",L"记录触动你的句子，并写下感受。",L"周五午间，在班级书架旁分享。"},
  {L"读题   圈出已知条件与所求的结论。",L"画图   标出对应关系与关键数据。",L"反思   哪一步出现了偏差？",L"重做   合上笔记，独立完成一次。"},
  {L"今天你在花园里发现了什么？",L"画下叶片轮廓，观察枝条上的新芽。",L"记录日期、天气和光照。",L"一周后在同一地点再次观察。"},
  {L"四月主题  ·  诗歌里的长安",L"请带来一首自己喜欢的诗。",L"用一张小卡片介绍它的来历。",L"周三下午，在二楼阅读角见。"},
  {L"横平竖直，点画呼应。",L"注意字形结构，留心起笔与收笔。",L"观察相同部件在不同字中的变化。",L"读帖一分钟，再提笔书写。"},
  {L"把校园里的春天画给大家看。",L"水彩、素描、摄影作品均可参加。",L"请为你的作品取一个名字。",L"优秀作品将在班级画廊轮展。"},
  {L"晨读  ·  语文与英语交替进行",L"大课间  ·  田径场集合",L"午读  ·  自主阅读与整理笔记",L"课后  ·  社团与综合实践"},
  {L"尊重彼此，认真倾听不同的声音。",L"守时守信，主动承担集体事务。",L"爱护公物，保持桌面与地面整洁。",L"独立思考，也乐于分享自己的发现。"},
  {L"星期一     操场慢跑与热身",L"星期二     跳绳小组练习",L"星期四     篮球基本动作",L"星期五     班级趣味接力"},
  {L"借书前，请在登记本上写下书名。",L"阅读时使用书签，不折角、不涂画。",L"归还时把书放回原来的位置。",L"欢迎为大家推荐你喜欢的图书。"},
  {L"春风拂过操场，枝头又添新绿。",L"花园里的第一朵花已经开放。",L"欢迎用文字和图画记录你的发现。",L"投稿地点  ·  教室后方作品栏"},
  {L"周一     天文与地理      科学教室",L"周二     美术与设计      美术教室",L"周三     合唱与乐器      音乐教室",L"周四     篮球与体能      体育馆"}};
 for(int i=0;i<12;i++){
  g.ResetTransform();g.TranslateTransform(640.f*(i%4),544.f*(i/4));unsigned c=colors[(i*5)%6];
  rect(0,0,640,544,i%3==1?0xf1f3f0:i%3==2?0xf9f3e5:0xfffaf1);
  if(i%4==1)rect(21,20,598,109,c,240);
  else{rect(25,31,12,73,c);rect(42,31,3,73,c);line(25,117,616,117,c,2);}
  text(titles[i],322,74,37,i%4==1?white:c,true);
  for(int k=0;k<4;k++){
   int y=186+k*68;
   if(i%3==1)rect(28,y-32,580,57,(k%2==0)?c:0xefead8,k%2==0?18:48);
   if(i%3==0){oval(36,y-13,26,26,c,248,true);text(std::to_wstring(k+1),49,y,16,white,true);}
   else line(49,y+32,595,y+32,c,1,110);
   text(copy[i][k],329,y,24,ink);
  }
  line(40,451,600,451,c,2,161);
  text(L"高 新 三 初     /     七 年 级",202,487,18,c,false,238);
  text(L"班级资料   "+std::to_wstring(i+1),502,487,17,ink);
  for(int j=0;j<2;j++){oval(29+550*j,18,15,15,ink,78,true);oval(26+550*j,15,15,15,oxide,224,true);}
 }
 const wchar_t* bars[]={L"班 级 公 告 栏",L"书 香 园 地",L"成 长 之 窗",L"一 周 课 程 表"};
 for(int k=0;k<4;k++){
  g.ResetTransform();g.TranslateTransform(0.f,1640.f+k*101);
  unsigned c=k<2?oxide:k==2?navy:sage;
  rect(0,0,1360,101,c);line(34,50,389,50,white,2,179);line(963,50,1327,50,white,2,179);
  text(bars[k],680,48,k==3?42:58,white,true);
 }
 const wchar_t* notes[]={L"记得带书",L"按时还书",L"整理课桌",L"今天值日",L"浇水啦",L"带上画笔",
  L"坚持晨读",L"分享好书",L"认真听讲",L"午间阅读",L"轻声慢步",L"热爱运动",L"多问一句",L"独立思考",L"一起加油"};
 for(int i=0;i<15;i++){
  g.ResetTransform();g.TranslateTransform(1376.f+231*(i%5),1632.f+138*(i/5));
  rect(0,0,231,138,i%4==0?0xffd6be:i%4==1?0xf6e4bb:i%4==2?0xf2c3c3:0xd1e7e5);
  text(notes[i],114,66,28,ink);line(36,103,195,103,oxide,2,149);
  oval(107,6,13,13,oxide,204,true);
 }
 g.ResetTransform();g.TranslateTransform(2580,0);
 rect(0,0,1004,1610,0xfcf9e9);text(L"课程表",502,97,64,sage,true);
 const wchar_t* days[]={L"一",L"二",L"三",L"四",L"五"};
 const wchar_t* courses[]={L"语文",L"数学",L"英语",L"体育",L"历史",L"地理",L"生物",L"美术",L"音乐",L"班会",L"阅读",L"劳动"};
 int lessons[][5]={{0,1,0,2,1},{1,0,2,1,0},{2,5,1,6,2},{3,4,3,0,5},{6,2,4,7,3},{8,3,5,4,9},{10,11,0,10,6}};
 for(int y=0;y<8;y++){
  int by=188+141*y;
  rect(62,by,885,141,!y?sage:y%2?0xe3eee3:0xfbfcf0);
  text(y?std::to_wstring(y):L"周",122,by+71,38,!y?white:ink,true);
  for(int x=0;x<5;x++){
   int column=252+x*154;
   text(!y?days[x]:courses[lessons[y-1][x]],column,by+71,41,!y?white:ink,!y);
   line(column-77,by,column-77,by+141,sage,2,151);
  }
  line(62,by+141,947,by+141,sage,3,181);
 }
 text(L"提前准备好下一节课的学习用品",502,1410,39,ink);
 text(L"周五下午  ·  班会与社团活动",502,1509,37,sage);
}
