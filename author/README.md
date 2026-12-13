# 校园模型工程

这里从几何脚本和 45 张程序绘制的贴图生成一个可编辑的 Blender 场景，以及供播放器构建流程使用的几何与布局数据。无需原始照片、航拍视频或旧版工程。模型按影像估算，**不是实测图纸**。

## 生成并检查

使用 Blender 4.5 LTS 自带的 Python 和 NumPy，已用 Windows 版 4.5.3 验证。中文标牌需要本机的 **等线粗体**（`Dengb.ttf`）和 **楷体**（`simkai.ttf`）。脚本默认查找 Windows 字体目录；仓库不附带字体或 Blender。

在仓库根目录运行 PowerShell。以下命令假设 `blender` 已加入 PATH；也可将开头的 `blender` 换成 `& $Blender`，其中 `$Blender` 是本机可执行文件路径。

```powershell
blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python .\author\campus.py
blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python .\author\verify.py
```

默认写入 `author/build/`，同名文件会被覆盖。请用后台进程构建，不要在有未保存内容的 Blender 窗口中直接运行脚本：生成器会重置当前场景，检查器会重新打开生成的工程。

只需要播放器的输入时，可以省略可编辑场景。项目参数放在 Blender 的 `--` **之后**；自定义目录时，生成和检查要指向同一目录。

```powershell
blender -b --factory-startup --python-exit-code 3 --python .\author\campus.py -- --output .\build\model --raw-only
blender -b --factory-startup --python-exit-code 3 --python .\author\verify.py -- --output .\build\model --raw-only --strict
```

如果字体安装在其他位置，在生成命令的 `--` 后添加 `--font-dir "字体所在目录"`。不要把字体复制到仓库中。

## 输出

| 文件 | 内容 |
| --- | --- |
| `campus-8.blend` | 采用 Cycles 的单场景工程，贴图已打包。后缀 8 表示模型基线，和播放器版号无关。 |
| `campus.gxr` | GXR7 二进制几何，含材质、纹理名和碰撞等标志；不是可直接运行的播放器资源包。 |
| `campus.mat.json`、`campus.stats.json` | 材质属性、贴图映射、几何批次统计与包围盒。 |
| `classroom-instances.json` | 203 教室原型及另外七间教室的位置、前后门和走廊点位。 |
| `dining-layout.json` | 两个独立食堂的入口和用餐区布置。 |
| `washrooms-layout.json` | 16 组洗手间的门、外窗、镜面和通行点位。 |

`verify.py` 会逐批比对 GXR 和 JSON，检查入口、教室实例、窗侧规则；完整模式还会重开工程，核对 45 张贴图的内容、共享网格、32 块镜面和 16 扇外窗。参考几何为 2,586 批、2,077,701 个三角形。`--strict` 还要求 GXR 与参考构建逐字节相同；主动改模或不同字体版本导致轮廓变化时，可去掉该参数。不要用压缩后的 `.blend` 文件哈希判断场景是否等价。

## 修改模型

- [campus.py](campus.py)：楼体、走廊、楼梯、洗手间、场地、灯光、相机和导出逻辑。二层保留蓝跑道和足球场；下沉中庭、半开放的风雨操场和泳池在 B1。第一、第二食堂在一层，各有入口。
- [src/classrooms.py](src/classrooms.py)：教室原型、图书馆和北楼挑空门厅。GXR 仅写一份教室原型；完整工程将七份共享网格的实例放到各自位置。
- [src/dining.py](src/dining.py)、[src/pool.py](src/pool.py)：独立食堂与泳池的局部构造。三个室内模块由主脚本提供几何函数和上下文，不单独运行。
- [src/catalog.py](src/catalog.py)、[textures/](textures/)：材质参数和可平铺贴图。改变贴图名称时，需要同时更新材质映射和主脚本中的必需文件表。

对门布局为女厕靠窗，并排布局为男厕靠窗。各楼层具体采用哪种布局是按可用空间估排的。调整楼层时请同时检查侧窗、门洞和走廊的对应关系。
