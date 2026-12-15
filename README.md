# 3DGXSC · 高新三初校园漫游 v13 Stable

这是 Windows x64 原生 C++17 实时漫游程序。场景包括 51 个导览站点、跨层步行引导、自由飞行、三款角色、足球、昼夜和晴雨雪天气。校园以参考影像为依据估算、建模；**不是实测图纸、竣工记录或实拍**。洗手间布局等细节为艺术重建。

## 仓库内容

当前源码沿用 v13 的校园、角色与交互，合入 HD 的高分辨率渲染、Clean 的着色降噪和 Stable 的静止画面稳定处理。默认关闭光追，按 F8 可切换。

仓库只包含源码、构建工具、测试机位及必要素材，不含可执行文件、场景包、实拍参考或本地复核记录。仅编译播放器不需要场景包；运行需要完整 v13 资源，重建场景另需 v11.1 的 `Campus.gxp`。参见[从源码构建](#从源码构建)。

## 直接运行

完整解压 `3DGXSC-v13-Stable-Windows-x64.zip`，保留 `3DGXSC.exe`、`Campus.gxp`、`fabric/`、`surfaces/` 和 `hide-parts.txt` 的相对位置。双击 EXE，无需联网。请单独解压，不与旧版混装。请解压到可写目录，以便保存照片。

**先看位置**：按 M，依次选「体育馆北路」「西侧内街」「馆场横街」「风雨操场西口」。按 N 选择目的地并步行，按 0 回 203。位置证据、未核实项及测试口径见下文。

**粉笔和板擦**：按 0 回到 203，单击进入环视。走近前黑板，对准托槽里的白、黄、粉、蓝粉笔或蓝色板擦。看到金色圆环后，按住右键拿起，移到板面自由写、画或擦。离开板面不留痕，松手即停。也可直接对准前黑板或后墙板报，滚动滚轮切换工具，再按住右键起笔。写字时滚动滚轮可调三档粗细。松手后瞄准要修改的板，按 Ctrl + Z 撤销、Ctrl + Y 重做，每块板单独保留最近 32 笔。

**门窗、窗帘和吊扇**：按住右键，对准门扇或门洞前后推拉鼠标；对准窗扇中下部或把手左右拖动。挡住门时先退一步，窗被布挡住时先拉开窗帘。每组窗帘左右两片可分别拖动，门窗和帘子都能反向拉，也能停在一半。对准前门或后门旁的调速开关，也可抬头对准吊扇中心，按住右键上拖加速、下拖减速。松手保留设定，调至 0% 后扇叶会慢慢停下。同一教室的四台吊扇联动。教学屏单击右键开关。支持第一、第三人称，飞行或菜单中不触发。F1 隐藏提示，H 查看按键。

8 间教室各有前后门、3 组推拉窗、6 片窗帘、前后两块板、教学屏和一组吊扇，共 120 个独立交互目标。状态只在本次漫游中保留，重启后复原。判定距离从角色头部计算，最远 2.85 米，不从第三人称摄像机计算。这些交互集中在这 8 间教室，并非校园中所有建筑外观都有可动部件。

沿用 v12.3 的教室交互与 v12.2 的移动手感：缩短地面起步、停步和反向时间，降低走路时的视角起伏，平滑冲刺视野过渡。鼠标跟随更快，总灵敏度和最高步行、冲刺速度不变。

- Windows 10/11 x64、支持 Direct3D 11 的显卡。混合光追还需要 D3D12、DXR 1.1 与 Shader Model 6.5。启动失败可先核对文件；`3DGXSC.exe --raster` 可排查光追设备兼容性。
- **看效果**：进入 203 教室，按 M 到图书馆、门厅或泳池。用 K 调节太阳时间；按 F8 选极致，F12 保存无界面 PNG。稳定版默认关闭光追（F8 可开启）、固定 100% 渲染和 60 帧上限；帧率不足时可按 F9 或用 --adaptive 启动；若设备不支持光追，会使用光栅路径。
- **拍摄**：F12 冻结相机、天气与模拟，暂时关闭自适应分辨率并累积 40 个真实渲染帧，保存到程序旁的 `Photos/`，随后恢复原设置。仅在已启用光追时临时使用极致档。若显存预算不足导致光追降档，丢弃本张已累积的样本，以光栅从头完成整张照片，拍完恢复设置。输出随窗口，内部三维渲染按窗口尺寸，超过 3840 × 2160 的总像素数时等比缩小。不是离线全路径渲染，也不是把照片贴到屏幕上。
- **近拍**：Shift + F12。把杯盖、窗把手或柜门标牌移到正中。先读一帧 HDR 深度的中央小区域，取中位数；再以 36 mm 画幅宽、f/1.4 的虚拟薄透镜，在光圈上采样 64 次。光栅和 DXR 使用同一个偏心投影，焦点以外由视差自然虚化。玻璃和水面在合成时写入深度，可以对焦近处的玻璃雨滴。如果正中是空隙或天空，焦点可能落到更远处。远景变化很小，若要全景清晰请用 F12。

| 操作 | 按键 |
| --- | --- |
| 移动、转向、加速、跳跃 | WASD / 方向键，鼠标 / Q 和 R，Shift，空格 |
| 推拉门、滑窗、拉窗帘、调吊扇 | 按住右键拖动；门前后、窗和帘左右、调速上下 |
| 拿粉笔或板擦、自由写擦 | 按住右键移动；瞄准板面滚轮换工具，书写中滚轮调粗细 |
| 撤销、重做、开关教学屏 | 松手后对准板面按 Ctrl + Z / Ctrl + Y；对准屏幕单击右键 |
| 人称和角色 | V；J 循环校服、葵、GPT v3 并进入第三人称 |
| 飞行和上空观察 | G 进入 / 返回，Y 上空；E 或空格升，C 或 Ctrl 降，Z 精细，X 停 |
| 踢球、复位 | F 或锁定视角后左键，B 重置足球 |
| 导览、步行引导、帮助 | M、N、H；Esc 开关菜单，Tab 在菜单内换页 |
| 切站 | PageUp / PageDown；T 回当前站，0 回 203 |
| 环境和时间 | K；F5 / F6 / F7 晴 / 雨 / 雪；[ 和 ] 调半小时，配合 Shift 调 5 分钟；P 自动昼夜 |
| 画质和界面 | F8 关闭 / 标准 / 高 / 极致，F9 动态分辨率，F3 性能，F1 界面，F11 全屏，F12 全景深照片，Shift + F12 近拍 |

## v13 位置复核

本次按指定的 DJI **0472、0481、0454** 核对局部布局，用转弯顺序、左右关系、门槛、柱列、桥墩和楼层连接约束位置。北向为工程约定，不是地理标定。没有测绘控制点，不将拟合尺寸、植被数量、踏步数或背面补全当作实测。影片和现场照片不进入游戏，也不是运行或重建的依赖。

| 对照位置 | 几何与通行修改 | 依据台账 | 参数源（tools/photos12） |
| --- | --- | --- | --- |
| 北楼凹廊 → 体育馆北路 | 分开主路和上阶支路、两处玻璃门；重排窗带、停车侧、围栏和蓝色外梯 | 0472 · G03/G08/G13 | niche13.py、north13.py |
| 西侧内街 → 白棚 → 草岛 | 分开两处棚及侧巷；改折面楼、台阶坡道、方柱、转角和上方板梁；退热身区一角，不移动主跑道和 D 门 | 0472、0481 · G04/G12/G14 | street13.py、side13.py、opening13.py |
| 馆场横街 → 桥下 | 调整台基、弧形餐厅、对面窗墙、圆柱与斜撑。门组与家具按件移位，未整体挪动上层和后厨 | 0472 · G01/G02/G11/G15 | fit13.py、cross13.py、eastwalk.py |
| 西外圈 → 风雨操场西口 | 沿弧窗、机组、孔板重排外路；栏杆留口、接桥面并下行，井口保留 | 0481 · G05/G06/G07 | west13.py |
| 桥下右转 → 彩檐 → 南翼 | 撤去挡视的推定树与标牌，调整花境与折臂灯；复位展板、盆栽、侧向开口与门侧铺带 | 0472 · G09/G10/G15/T14 | eastwalk.py |
| 中翼教室门厅 | 核对蓝灰带紧邻门与共用墙垛；短片不证明房号、层数和所有重复教室 | 0454 · T01，结合 0417、0455 | schoolhall.py、academy.py |

独立复核包下的 `index.html` 可看前后同机位渲染；`atlas/index.html` 可按位置、站点、分区和来源反查。52 条依据条目中，18 条画面可辨、22 条相对定位、2 条同构外推、8 条模型暂定、2 条程序标签。**全 51 站与 101 个分区均有索引，不表示每件物体都被拍到。** 例如横巷出口处的贯通、桥下及后门的用途、外墙遮挡段均有限制。0454 也是此前资料中的同一文件，不作两次独立佐证。0481 按元数据旋转 180°，遮挡或过暗帧不用于量尺寸。全部帧号从 0 开始。

### 早期影像与保留布局

下表是从 v12 延续的路线与原始修正，不作为本次新发现。室内、操场与入口等仍以较早影像、项目照片和既有建模为基础。

建议按 M 找到起点，再沿下面的路线步行。N 可以选择步行目的地。路径中有些地标不是单独的导览站。

| 路线 | 这次改了哪里 | 主要片段 | 参数源（tools/photos12） |
| --- | --- | --- | --- |
| 博慧楼花园 → 体育馆 → D 门 | 两跑弧梯、园路起点、中间与上层平台、环廊、D 门开口和双层灯杆 | 0396、0404–0406、0450–0451 | bohui.py、sport.py |
| 203 后门 → 内外走廊 → 6 号出口 → 中翼步桥 | 后排窗边办公室家具、三跨窗、柱位、门洞和步桥轴线；另七间同构教室同步 | 0417–0419、0454–0456 | academy.py、schoolhall.py、sport.py |
| 操场 B 门 → 南翼步桥 → 南翼一层 | 将 B 门与中翼出口分开；桥面、桥下通路、支柱、围网和弧形栏杆一起移位；重排二层下一层的折返梯 | 0421、0423 | sport.py、southstairs.py、arcade.py |
| 南翼 → 下沉中庭 → 乒乓球廊 → 风雨操场 | L 形大阶、五处采光井、两排球台、短边入口、球场长轴、篮架和黄边楼梯 | 0421–0422、0460–0461 | atrium.py、basement.py |
| 游泳馆 → 彩檐展廊 → 白桥 → 蓝框门 | 打开封错的梯井；整组移桥、水草与景石，留出绕过格栅的转身空间 | 0423–0424 | arcade.py |
| 博知楼入口 → 门厅 → 二层回廊 | 三樘入口、左侧坡道、钢琴、展台、折返梯与挑空 | 0403 | entry.py |

**仍待确认**：0424 中白桥与蓝框门相邻，但视频不能单独确认门后就是第二食堂。当前沿用原模型的室内连接。八间教室使用同一套原型，并非逐间实测。上层没有对应证据的楼梯、远景街区、部分重复陈设保留旧版设置。

只替换 GXP9 中的 campus.mesh 与 footways.bin，其余 46 个资源块未变，保留原间接光图，未全场重新烘焙。实时人物、足球、昼夜、天气、混合光追和原有材质仍由播放器处理。近景材质来源及许可见 [SOURCES.md](surfaces/SOURCES.md) 和 [manifest.json](surfaces/manifest.json)。重建步行网格，地点识别、碰撞、楼层提示、导览入口及灯光接收区与场景同步调整。

## 从源码构建

在解压后的本目录打开 PowerShell。使用 Windows x64、MinGW-w64 GCC 16（g++ 和 windres）、Windows SDK x64 DXC、D3DCompiler 47、Python 3.11+。本版测试用 Python 3.14.8、NumPy 2.5.4、Pillow 12.3.0、Shapely 2.2.0、mapbox-earcut 2.1.0、fonttools 4.69.1。场景文字从 Windows Fonts 读取 Dengb.ttf、arialbd.ttf，字体和库版本会影响生成结果。

只重建播放器时运行 `python -X utf8 build.py`，将新编译的 Player.exe 放在完整 v13 发行目录的副本里，改名为 3DGXSC.exe。不要用旧版场景包替代 v13。交互射线、窗帘拖动与防夹见 [fixtures.hpp](native/fixtures.hpp)，动态网格与扇叶见 [fixture_mesh.hpp](native/fixture_mesh.hpp)、[fans.hpp](native/fans.hpp)，四色笔迹及逐笔撤销、重做见 [eraser.hpp](native/eraser.hpp)，工具实体和板面贴图见 [slate_draw.hpp](native/slate_draw.hpp)。

若要从头重建 v13 场景，另备 **Roam11.1/Campus.gxp**，与源码目录并列。文件 SHA-256 必须是
a2c255e0a2227e4c2cac031adb9d909a0b858e37c262941331014be06815213d。
它是只读输入，不在源码 ZIP 中。无需视频。不要使用原始 v10、v11.0 或 v12 场景代替。

~~~powershell
python -m pip install numpy pillow shapely mapbox-earcut fonttools scipy
python -X utf8 build.py
python -X utf8 tools/build_tools12.py
python -X utf8 tools/photos12/build_scene.py ..\Roam11.1\Campus.gxp build\Campus.gxp --nav-builder build\build_paths12.exe
python -X utf8 tools/package.py --out ..\Local-v13 --zip ..\Local-v13.zip
& ..\Local-v13\3DGXSC.exe
~~~

- [build.py](build.py) 编译着色器、资源与 Player.exe。[build_tools12.py](tools/build_tools12.py) 编译步行网格生成器、定位和通行测试。裸 Player.exe 不含 fabric、surfaces 与 hide-parts.txt，建议从上面的打包目录启动。
- [build_scene.py](tools/photos12/build_scene.py) 读取 v11.1，按 [layout.py](tools/photos12/layout.py) 的坐标约定修改网格，校验重合面、UV、序列化与解压回读，再用实际角色的碰撞约束生成图。结果在 build/Campus.gxp，构建记录在 build/survey12.json。不要用 --quick 输出发布；该选项只适合看相机，会保留不匹配的旧路网。为保留工具兼容性，photos12、survey12.json、build_paths12 等文件名仍含 12，当前正式版必须有 perimeter 阶段和 verified_navigation=true。
- [package.py](tools/package.py) 校验场景和材质，生成目录、清单和 ZIP 并逐文件回读。目标目录和 ZIP 必须都是新路径。发行场景 SHA-256：
  9ff4e53bb7cb9b2864aba14ec15539ec491d6df0b8a355267d49422c23d6edf4。
- [author/](author/README.md) 和 [prepare_scene.py](tools/prepare_scene.py) 是既有建模与旧版处理工具，不是生成完整 v13 的入口。修改位置时请改 [tools/photos12/](tools/photos12/) 对应参数，必要时同步 native 中的地点和导览、着色器与测试点。主程序与场景应成对使用。

## 验证

先完成上面的构建。以下是不同层面的测试，避免把“能走通”和“符合实地”混在一起：

~~~powershell
$scene = ".\build\Campus.gxp"
python -X utf8 tools/check_survey12.py $scene --out build\verified13.json
python -X utf8 tools/check_surfaces.py $scene --before ..\Roam11.1\Campus.gxp --report build\uv13.json
& .\build\survey_walk.exe $scene tools\photos12\observed-paths.txt
& .\build\survey_walk.exe $scene tools\photos12\edge-paths.txt
& .\build\station_probe.exe $scene tools\photos12\zone-points.txt
& .\build\station_probe.exe $scene tools\photos12\zone-points13.txt
& .\build\barrier_probe.exe $scene
foreach ($name in 'perimeter-paths13','film-paths13','niche-paths13','east-paths13','east-link13') {
  & .\build\survey_walk.exe $scene "tools\photos12\$name.txt"
}
& .\build\motion.exe $scene
& .\build\navwalk.exe $scene 8
$exe = "..\Local-v13\3DGXSC.exe"
& $exe --qa qa\stations --small --count 0
& $exe --qa qa\cross --views tools\qa\film13.txt --raster --small --settle 4
& $exe --qa qa\interaction --interact --small
& $exe --qa qa\fixtures --fixtures --small
& $exe --qa qa\fixtures-raster --fixtures --small --raster
& $exe --qa qa\journey --journey --small
~~~

- 7 套路线共 164 条、1,952 个控制点（含反向、重复端点和多条试走线；不是 164 条拍摄轨迹）。同一测试器与路径表，v12 场景 129 条通过，v13 场景 164 条通过，其中外环与街区 8/32 → 32/32、折线与连接 3/10 → 10/10、凹廊 2/6 → 6/6。其余四组旧版、新版均通过，不把原本就能走的路计作修复。另用 navwalk 验证 51 × 50 个有向站间组合。可通行只证明模型中的碰撞和连通性，不证明真实校园距离或实际通行权限。
- 上述 `--qa` 命令会创建隐藏的 Windows 交换链，实际调用 GPU。每次使用不同输出目录。`--fixtures` 使用 Win32 右键、滚轮和键盘消息，以及游戏实际使用的相对鼠标输入处理，检查 8 间教室的 120 个目标、开合碰撞、窗帘遮挡、吊扇惯性、四色笔迹、局部擦除、逐板撤销与重做，保存 33 张实景截图。示例图案只用于测试，正常漫游不会自动绘制。同机位图出自 tools/qa 下的 perimeter13、niche13、east13、film13；两版均用光栅模式、同一份表和等待帧数。模型机位未与实拍镜头标定。

## 可编辑模型

另附 GXSC-Campus-v13.blend（Blender 4.5.3 LTS）。第 1 帧为全校鸟瞰，第 2 帧为平面，3–28 帧沿用此前 26 个参照机位，29–108 帧依次为四组 80 个核对机位，109–159 帧为 51 个站点。使用时间线定位，数字键盘 0 切到相机。文本编辑器内有机位、依据及分区索引。场景单位是模型米，游戏 (X,Y,Z) 转为 Blender (X,−Z,Y)。保留两套 UV、面索引、材质、法线和碰撞标志；7 间教室使用同一原型的实例。材质为编辑预览，并非游戏中的完整照明、透明和交互。**编辑 .blend 不会自动回写 .gxp**。

以下 Blender 核验另需本地复核资料。先将对应的 ledger.json 放到 audit/ledger.json，再使用新的输出路径：

~~~powershell
blender -b --factory-startup --python-exit-code 3 -P tools/blender_scene12.py -- build/Campus.gxp --out build/editor13.blend --ledger audit/ledger.json
blender -b --factory-startup build/editor13.blend --python-exit-code 3 -P tools/blender_scene12.py -- build/Campus.gxp --check --report build/editor-check.json --ledger audit/ledger.json
~~~
