# 校园 v11 · 贴图、环境与植物来源

程序离线读取本目录。下表 23 套表面素材和 1 张天空 HDR 使用 [Poly Haven](https://polyhaven.com/license) 与 [ambientCG](https://docs.ambientcg.com/license/) 提供的 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 资源。作者按资产元数据列出。许可仅针对对应的第三方素材，不代表整个工程都以此许可发布。

| 来源与资产页 | 作者 / 提供方 | 本包使用 |
| --- | --- | --- |
| [Poly Haven · chinese_hackberry_bark](https://polyhaven.com/a/chinese_hackberry_bark) | Charlotte Baglioni | 基础色、DX 法线、AO / 粗糙度打包图 |
| [Poly Haven · clay_plaster](https://polyhaven.com/a/clay_plaster) | Amal Kumar | 基础色、DX 法线、AO / 粗糙度打包图 |
| [Poly Haven · clean_asphalt](https://polyhaven.com/a/clean_asphalt) | Dimitrios Savva | 基础色、DX 法线、AO / 粗糙度打包图 |
| [Poly Haven · concrete_pavement](https://polyhaven.com/a/concrete_pavement) | Charlotte Baglioni | 基础色、DX 法线、AO / 粗糙度打包图 |
| [Poly Haven · concrete_tile_facade](https://polyhaven.com/a/concrete_tile_facade) | Charlotte Baglioni | 基础色、DX 法线、AO / 粗糙度打包图 |
| [Poly Haven · farm_soil](https://polyhaven.com/a/farm_soil) | Amal Kumar | 基础色、DX 法线、AO / 粗糙度打包图 |
| [Poly Haven · granite_tile_03](https://polyhaven.com/a/granite_tile_03) | Charlotte Baglioni | 基础色、DX 法线、AO / 粗糙度打包图 |
| [Poly Haven · grey_tiles](https://polyhaven.com/a/grey_tiles) | Amal Kumar | 基础色、DX 法线、AO / 粗糙度打包图 |
| [Poly Haven · kloofendal_48d_partly_cloudy_puresky](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) | Greg Zaal, Jarod Guest | 2K RGBE 天空，仅读上半球 |
| [Poly Haven · oak_veneer_01](https://polyhaven.com/a/oak_veneer_01) | Jenelle van Heerden | 基础色、DX 法线、AO / 粗糙度打包图 |
| [Poly Haven · periwinkle_plant](https://polyhaven.com/a/periwinkle_plant) | Amal Kumar | 长春花网格、贴图和透明度 |
| [Poly Haven · rough_linen](https://polyhaven.com/a/rough_linen) | colormass, Rico Cilliers | 基础色、DX 法线、AO / 粗糙度打包图 |
| [Poly Haven · rubberized_track](https://polyhaven.com/a/rubberized_track) | Charlotte Baglioni | 基础色、DX 法线、AO / 粗糙度打包图 |
| [Poly Haven · smooth_concrete_floor](https://polyhaven.com/a/smooth_concrete_floor) | Dimitrios Savva | 基础色、DX 法线、AO / 粗糙度打包图 |
| [Poly Haven · terrazzo_tiles](https://polyhaven.com/a/terrazzo_tiles) | Amal Kumar | 基础色、DX 法线、AO / 粗糙度打包图 |
| [Poly Haven · tree_small_02](https://polyhaven.com/a/tree_small_02) | Rico Cilliers | 枝叶贴图、透明度及派生 UV 轮廓 |
| [Poly Haven · white_plaster_02](https://polyhaven.com/a/white_plaster_02) | Rob Tuytel | 基础色、DX 法线、AO / 粗糙度打包图 |
| [Poly Haven · wood_floor](https://polyhaven.com/a/wood_floor) | Dimitrios Savva | 基础色、DX 法线、AO / 粗糙度打包图 |
| [ambientCG · Fingerprints001](https://ambientcg.com/view?id=Fingerprints001) | ambientCG | 颜色、DX 法线、粗糙度 |
| [ambientCG · Grass004](https://ambientcg.com/view?id=Grass004) | ambientCG | 颜色、DX 法线、粗糙度、AO |
| [ambientCG · Grass005](https://ambientcg.com/view?id=Grass005) | ambientCG | 颜色、DX 法线、粗糙度、AO |
| [ambientCG · Metal032](https://ambientcg.com/view?id=Metal032) | ambientCG | 颜色、DX 法线、粗糙度 |
| [ambientCG · Paper001](https://ambientcg.com/view?id=Paper001) | ambientCG | 颜色、DX 法线、粗糙度 |
| [ambientCG · Plastic006](https://ambientcg.com/view?id=Plastic006) | ambientCG | 颜色、DX 法线、粗糙度 |

## 原创内容与核验

- `campus_notices.jpg` 为 `tools/print_atlas.cpp` 的 `--notices` 分支和 `tools/notice_art.inl` 绘制的 32 幅原创纸面。课程安排、分组及文字是示意内容，并非校方通知。

- `changan_chalk.jpg` 是用 `tools/chalk_art.cpp` 绘制的原创黑板报《长安春早》。用 GDI+ 栅格化系统楷体和程序化笔画，不含师生照片、外部插画或字体文件；板面法线取自 GXP 内的原黑板材质。

- `campus_print.jpg` 是本工程的原创程序化图集：32 种书脊、6 种课堂笔记封面、6 种图书馆展书封面与 3 块借阅机面板，由源码 `tools/print_atlas.cpp` 生成。并非外部书影，不分发系统字体文件。
- `manifest.json` 对每个文件记录 SHA-256、长度、来源和用途。Poly Haven 的 source_md5 对照其文件接口；ambientCG 的 archive_sha256 是下载 ZIP 时的本地实测值，不是供应商签名。
- 标为 source 的 3 件仅在源代码包中：`author/nursery/` 是模型作者的原始 glTF 描述和二进制几何，导入器不需要其中引用的预览贴图；`native/botany_uv.inc` 只保存一组树叶 UV 岛，不包含原树模型。
- 播放器在上传时重新打包通道并生成 mip；色图按 sRGB 解码，法线与粗糙度按线性数据读取。未将校园参考照片作为纹理或背景打包。
