# MILE 51 · 旅行箱与万向轮广告

完整生产包，附全部 240 张 16 位 PNG。

先打开 [MILE51.mp4](07_output/MILE51.mp4) 查看成片。也可查看 [首、中、尾联系表](08_preview/SH01_Contact.png)、[低码率小样](08_preview/SH01_Draft.mp4)和[同帧复渲对照](08_preview/SH01_Same_Frame.png)。

双节拉杆升起，八只轮子带动橘色箱体沿站台标线向前滑行。停稳后收杆，前轮分别转向，前盖绕竖轴打开 137°，显露登机牌收纳袋和十字压带，再缓缓合箱。

## 重新打开工程

用 Blender 4.3.2 打开 01_project/MILE51.blend，按小键盘 0 进入相机视角。工程保存了 1280 × 720、24 fps、0001 至 0240 帧、Cycles CPU、5 采样及 OpenImageDenoise 降噪。色彩管理使用 AgX、AgX - Medium High Contrast、曝光 -0.36、sRGB 显示。画面总长 10 秒。无外部音频和后期。

PRODUCT 控制整箱平移。CTRL 的 Slide 与 Grip 分别设置套管与手柄的升降量，Hinge 的 Z 旋转设置前盖角度。Swivel 各自控制轮架方向，Tire 的 X 旋转对应行进和开合弧长。修改行程时应一并调整相应轮组的自转。字牌和内袋标签保留原生文字，型号为创意设定，未作容量或性能承诺。

368 个对象、15 种材质、42 条控制曲线、8742 个输入关键值。所有资源内置。文字使用 Blender 自带的 Bfont，无需安装字体。模型可禁用脚本自动执行后重开。主工程输出路径为 //../04_render/SH01/SH01_，如需重新渲染请先另设输出目录，保留原始 PNG。

## 复查

1. 运行 python3 verify.py 检查所有文件摘要、工程头与 PNG 序列。若系统已安装 ffprobe，还会逐帧解码并确认两段影片的帧数、尺寸和时长。
2. 将主工程复制到空目录，检查「文件 > 外部数据 > 报告缺失的文件」。本机已在隔离目录打开副本并检查 240 帧的镜位，详见 08_preview/SH01_Source.json 和 SH01_Framing.csv。取景范围为产品包围盒在归一化成像平面上的坐标，横纵轴可见区间均为 −1 到 1。
3. 在解压目录运行下列命令，单独输出第 120 帧。打开 04_render/SH01/SH01_0120.png 对照。本机复渲与原帧的 16 位 RGB 数组逐像素一致。不同 Blender 构建或计算设备可能带来数值差异。

    blender --background --disable-autoexec 01_project/MILE51.blend -o //check_#### -f 120

4. 03_cache/SH01 下逐帧烘焙副本保留层级和约束。对原版与回放版的 83,760 个物体世界矩阵做过比较，最大绝对分量误差为 0。主工程用于编辑，回放版用于检查，修改后应再次采样并检查。
5. 生产包可用以下命令从原序列复建同参数成片。须安装 FFmpeg 和 libx264。请将输出写入新文件。轻量审片包需先补齐全帧序列。

    ffmpeg -nostdin -v error -xerror -filter_threads 1 -threads 2 -framerate 24 -start_number 1 -i 04_render/SH01/SH01_%04d.png -vf 'scale=1280:720:flags=lanczos:in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709' -an -map_metadata -1 -c:v libx264 -pix_fmt yuv420p -crf 16 -preset medium -color_range tv -color_primaries bt709 -colorspace bt709 -color_trc bt709 -threads 2 -movflags +faststart -frames:v 240 check.mp4

## 清单与来源

镜头和时间线见 shotlist.csv 与 manifest.json。文件范围、素材来源、许可依据、署名与权属链见 09_rights。演示设备为原创外观研究，未按实物工程图进行加工验证。


## 拉杆与两组万向轮

08_preview/Wheels.png 以实际轮心位置绘制开盖轨迹，记录手柄升程、直行与开盖角度。03_cache/SH01/Wheels.md 说明 960 次轮组读数复核、91 种开合角的网格检查及两者的适用范围。
