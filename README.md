# 3DGXSC — 高新三初 3D 校园漫游（v10 合并版）

基于原生 C++17 / Direct3D 11（可选 DXR 混合光线追踪）与 Blender 4.5 参数化建模管线构建的 3D 校园实时漫游程序。

> **说明**：本项目校园场景基于公开/参考影像进行空间估算与艺术重建，**并非实测图纸或竣工图**；洗手间各楼层对门/并排布局系按空间条件估排。仓库仅包含源码、程序化贴图与必要构建脚本，不包含任何真实校内照片、视频或本机个人路径。

## 主要特性

- **连通校园与 45 处导览点位**：涵盖校园总览（24）、教室（8）、洗手间（16，去重后共 45 个独立落点），支持跨楼层连续步行（2F 蓝跑道与足球场、1F 门厅与双食堂、B1 下沉中庭/风雨操场/游泳馆）及实时步行路径引导。
- **动态天气、太阳光照与可调光追质量**：支持晴/雨/雪实时天气、时间轴与太阳高度角变化、教室太阳时钟同步、增强型镜面/平面反射、半透明带反射的教学楼玻璃幕墙，以及 4 档可调 DXR 混合光追质量（`关闭 / 标准 / 高 / 极致`，不支持 DXR 的显卡自动回退光栅管线）。
- **三款可切换角色**：游戏内按 `J` 键实时循环切换：
  1. **原版校服**（经典轻量化校服角色）
  2. **葵（Aoi）**（二次元校服角色）
  3. **GPT v3**（24 分件骨骼、布料形变与 6 张 PBR 织物贴图，支持通过 `hide-parts.txt` 自定义隐藏饰件）
- **独立 Blender 4.5 建模工程**：`author/` 目录可离线独立重建完整 `.blend` 与 `.gxr` 几何数据，详见 [`author/README.md`](author/README.md)。

## 操作说明

| 按键 | 功能 |
| --- | --- |
| `W / A / S / D` | 移动 |
| `Shift` | 奔跑 |
| `Space` | 跳跃（自由飞行模式下上升） |
| `鼠标` | 视角旋转 |
| `V` | 切换第一/第三人称 |
| `J` | 循环切换角色（原校服 / 葵 / GPT v3，自动切至第三人称） |
| `F` | 自由飞行视角 |
| `E` | 踢足球（靠近操场足球时） |
| `Tab` / `Esc` | 打开或关闭主菜单（校园导览 / 天气与时间 / 操作说明） |
| `N` | 快捷切换「步行引导」或取消当前导航 |
| `H` | 隐藏/显示 HUD |
| `F8` | 循环切换光追质量（关闭 / 标准 / 高 / 极致） |
| `F3` | 显示/隐藏性能与分辨率统计 |

## 运行预编译发行版

从本仓库的 [Releases](../../releases) 下载 `3DGXSC-v10-Windows-x64.zip`，解压后保持 `3DGXSC.exe`、`Campus.gxp`、`fabric/` 与 `hide-parts.txt` 位于同一目录，双击 `3DGXSC.exe` 即可运行（需 Windows 10/11 x64 及支持 Direct3D 11 的显卡）。

## 从源码构建

### 环境要求

- Windows 10/11 x64
- MinGW-w64 GCC（C++17，已使用 WinLibs GCC 16 验证）
- Windows 10/11 SDK（含 `x64/dxc.exe` 与 `d3dcompiler_47`）
- Python 3.11+

### 编译播放器

```powershell
python -X utf8 build.py
```

生成的程序位于 `build/Player.exe`。运行时需配合发行包中的 `Campus.gxp`（以及仓库内的 `fabric/` 和 `hide-parts.txt`）：

```powershell
.\build\Player.exe --data .\Campus.gxp
```

### 无头验证与基准测试

```powershell
.\build\Player.exe --data .\Campus.gxp --qa .\qa-out --small --count 0
.\build\Player.exe --data .\Campus.gxp --qa .\qa-out --raster --small --count 5
```

## 目录结构

- `native/`：C++17 渲染器、物理/碰撞、导航、UI 面板、三角色系统与 QA 模块
- `shaders/`：`scene.hlsl`（D3D11 主着色器与 PBR 角色织物着色）及 `hybrid.hlsl`（DXR 计算着色器）
- `fabric/`、`hide-parts.txt`：GPT v3 角色的 6 张织物 PBR 贴图与部件显隐配置
- `author/`：独立 Blender 4.5 校园建模工程、材质目录与 45 张程序化贴图
- `tools/`：图标生成、导航图细化（`refine_paths.cpp`）与运动/路径回归工具
- `build.py`：离线构建脚本
