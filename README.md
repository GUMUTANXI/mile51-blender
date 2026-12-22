# MILE 51　·　Platform 8　站台 8

**[Watch the film · 播放成片](MILE51/07_output/MILE51.mp4)**　/　[Small preview · 小样](MILE51/08_preview/SH01_Draft.mp4)　/　[Editable scene · 主工程](MILE51/01_project/MILE51.blend)　/　[Verification · 实测记录](Verification.md)

An orange carry-on rolls across a station platform. As the lid swings open, the two wheels underneath it steer independently. The outer wheel travels **4.3 times** as far as the inner one. One continuous shot, ten seconds.

橘色旅行箱沿站台标线滑行。停车后，两组前轮各自转向，跟着箱盖划出两道圆弧。箱盖同样转过 137°，外轮走过的距离却是内轮的 **4.3 倍**。全片 10 秒，一镜到底。

![Frame 165 · Open case with a boarding pass and crossed straps · 第 165 帧，登机牌袋和十字压带](MILE51/04_render/SH01/SH01_0165.png)

## Shot guide · 看动作

| Frame · 帧 | Action | 画面与动作 |
|---|---|---|
| [050](MILE51/04_render/SH01/SH01_0050.png) | The two-stage handle reaches full extension, 234.8 mm above its starting point. | 双节拉杆完全升起，手柄升程 234.8 毫米。 |
| [098](MILE51/04_render/SH01/SH01_0098.png) | The body stops after a 394 mm run. Watch the orange hub details against the lane markings. | 四组双轮直行 394 毫米后停车。对照站台标线观察轮毂。 |
| [120](MILE51/04_render/SH01/SH01_0120.png) | The two lid casters have turned to follow separate arcs. The handle finishes retracting. | 盖侧轮组分别转向，内外轮沿各自的圆弧滚动，拉杆即将收回。 |
| [165](MILE51/04_render/SH01/SH01_0165.png) | The lid holds at 137°. The inside pocket and compression straps face the camera. | 开盖停留，露出登机牌袋和交叉压带。 |
| [222](MILE51/04_render/SH01/SH01_0222.png) | The lid closes. The front casters straighten over the remaining frames. | 盖体合拢，轮架随后转回直行方向。 |

[Contact sheet · 首中尾联系表](MILE51/08_preview/SH01_Contact.png)　/　[Wheel paths · 轮心轨迹](MILE51/08_preview/Wheels.png)　/　[Measurements · 逐帧读数](MILE51/03_cache/SH01/Wheels.csv)　/　[Method and limits · 计算方法及范围](MILE51/03_cache/SH01/Wheels.md)

## Editing in Blender · 编辑工程

Open [MILE51.blend](MILE51/01_project/MILE51.blend) in Blender **4.3.2** with script auto-execution disabled. Switch to the camera with Numpad 0. Keep the relative paths intact. Choose a different output directory for test renders to protect the original frames.

用 Blender **4.3.2** 打开主工程，关闭脚本自动执行即可。小键盘 0 进入相机视图。工程保留原生几何、15 种材质、3 根控制骨、灯光、50 毫米摄影机和可改文字。测试渲染前另设输出目录，以免覆盖原帧。

| Control · 控制器 | Edit · 编辑方式 |
|---|---|
| `PRODUCT • Departures` | Translate the whole case on X · 箱体沿 X 轴直行 |
| `CTRL • Slide` / `CTRL • Grip` | Raise the sleeve and handle on local Z · 局部 Z 控制中管和手柄升程 |
| `CTRL • Hinge` | Rotate around local Z from 0° to −137° · 局部 Z 顺时针开盖 |
| `CTRL • Swivel …` / `CTRL • Tire …` | Steer each fork and spin each wheel pair · 轮架转向和双轮自转 |
| `CAM • hero` / `Look at` | Edit camera position and target · 修改机位与跟踪点 |

Wheel rotation is keyed. If you change the straight run or the opening arc, adjust the wheel curves to match. The [baked copy](MILE51/03_cache/SH01/MILE51_Baked.blend) preserves each frame for playback. No external simulations, textures, fonts, plug-ins or media are required.

轮子自转已按位移与弧长打好关键帧。修改路程或开盖角度时，请同步调整轮子曲线。烘焙副本用于逐帧回放。工程无外部仿真、贴图、字体、插件或媒体依赖。

## Production files · 生产文件

**1280 × 720 · 24 fps · 1–240 · Cycles CPU · 5 samples · OpenImageDenoise · AgX · H.264 · Silent / 静音**

- [240 RGB PNG frames, 16 bits per channel · 全部原帧](MILE51/04_render/SH01/) · [Frame 120 comparison · 第 120 帧渲染核对图](MILE51/08_preview/SH01_Same_Frame.png)
- [Manifest · 工程与授权清单](MILE51/manifest.json) · [Shot list · 镜头表](MILE51/shotlist.csv) · [Scene notes · 使用说明](MILE51/README.md) · [SHA-256](MILE51/SHA256SUMS)
- [Provenance · 权属链](MILE51/09_rights/Provenance.md) · [Asset BOM · 素材清单](MILE51/09_rights/Asset_BOM.csv) · [Scope · 文件范围](MILE51/09_rights/Scope.md) · [DejaVu](MILE51/09_rights/DejaVu_notice.txt) · [Noto CJK](MILE51/09_rights/NotoCJK_notice.txt)

An original, AI-assisted animation by PivotAtelier. The case is a fictional design. Dimensions describe the animation. The order terms and rights documentation govern the use of the files.

PivotAtelier 使用 AI 辅助创作。箱体为虚构设计，尺寸数据仅用于核对动画。文件使用范围以订单约定及随附权利文件为准。
