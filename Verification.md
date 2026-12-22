# MILE 51　·　Verification / 实测记录

Unpack the project into an empty parent directory. Start in the repository root and keep the sibling name `check` free for test outputs. The main scene opens with script auto-execution disabled. The optional checks use Blender's bundled Python and standard command-line tools.

在空的上级目录中解压，从仓库根目录执行。请将仓库旁的 `check` 留给临时文件。打开主工程和常规渲染无需运行脚本。以下复查使用 Blender 内置 Python 和系统工具。

## What the numbers mean · 如何复查

1. **Contents.** `verify.py` checks the 272 files listed in `SHA256SUMS`, the RGB16 sequence and both H.264 streams. The checksum file excludes itself. No linked libraries or unpacked assets are required.
2. **Motion.** `verify_motion.py` compares the main and baked scenes over 240 frames. It checks the constraints on the three bones, 349 object matrices per frame, a 50 mm moving camera, 3,360 controller samples and the travel table. The case stops at frame 98. The handle is still retracting at that point.
3. **Wheels.** `Measure.py` derives the radius from each tire mesh, unwraps the measured local rotation and compares the resulting signed travel with the center path. Four pairs over 240 frames give 960 readings. The two front pairs follow different arcs around the same hinge.
4. **Clearance.** `MeshCheck.py` compares the two shell assemblies at 91 distinct hinge angles. It uses the first-frame geometry attached to each half and checks wheel spacing separately. See the [limits of this test](MILE51/03_cache/SH01/Wheels.md). The results describe the animation and exclude steering scrub, loads, deformation and subframe contact.
5. **Image and movie.** Only the saved file picker directory and source-path metadata in the PNGs were cleared from the production copies. The decompressed scanlines match the originals in all 240 frames. The commands below render frame 120 from an isolated copy, compare RGB48LE pixel data and re-encode the entire movie. Hardware and encoder versions can affect exact agreement.

可编辑工程的三个控制骨分别驱动中管、手柄和箱盖。逐帧读取 349 个物体、灯光和相机的世界矩阵，与烘焙工程共比较 83,760 组。另按四个轮架的实测半径与转角核对有向行程。开盖时，内轮和外轮分别滚过约 158.0 毫米和 680.2 毫米。轮组使用每组中心轨迹，未模拟两只轮胎之间的侧擦或弹性。壳体检查将两侧首帧几何固定在各自组件上，抽取 91 种铰链角度做三角面相交检查，未检出跨壳体交叉。适用范围见[复核说明](MILE51/03_cache/SH01/Wheels.md)。

核验前已清理两份工程的文件选择器目录和 240 张原帧的 PNG 来源路径。清理前后解压所得图像扫描行一致。以下命令把主工程单独复制到新目录，复渲第 120 帧，按每通道 16 位的 RGB 像素做比较，再从全部原帧复建成片。不同硬件、降噪算法和编码器版本可能造成细微差异。

## Commands used · 实际命令

```bash
#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
uname -sm
git --version
python3 --version
blender --version | grep -E '^Blender|build hash:'
ffmpeg -version | sed -n '1p'
ffprobe -version | sed -n '1p'
python3 -I -B MILE51/verify.py
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 2 -P verify_motion.py | grep -E '^(EDITABLE|CAMERA |RIG |FRAME |BAKE |CSV |LINKS )'
mkdir ../check
blender -b --disable-autoexec MILE51/01_project/MILE51.blend -t 2 --python-exit-code 5 -P MILE51/03_cache/SH01/Measure.py -- ../check/WheelCheck | sed -n '/^{/,/^}/p'
cmp MILE51/03_cache/SH01/Wheels.csv ../check/WheelCheck/Wheels.csv
cmp MILE51/03_cache/SH01/Wheels.json ../check/WheelCheck/Wheels.json
echo 'All 960 wheel readings and summary values reproduced.'
blender -b --disable-autoexec MILE51/01_project/MILE51.blend -t 2 --python-exit-code 5 -P MILE51/03_cache/SH01/MeshCheck.py | grep -E '^(Hull triangles|Tire cross section|Checks )'
cp MILE51/01_project/MILE51.blend ../check/
(cd ../check && blender -b --disable-autoexec MILE51.blend -t 4 --python-exit-code 2 -o //check_#### -f 120 > render.log 2>&1)
for f in MILE51/04_render/SH01/SH01_0120.png ../check/check_0120.png
do
  ffmpeg -nostdin -v error -i "$f" -frames:v 1 -pix_fmt rgb48le -f rawvideo - | sha256sum
done
ffmpeg -nostdin -v error -xerror -filter_threads 1 -threads 2 -framerate 24 -start_number 1 -i MILE51/04_render/SH01/SH01_%04d.png -vf 'scale=1280:720:flags=lanczos:in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709' -an -map_metadata -1 -c:v libx264 -pix_fmt yuv420p -crf 16 -preset medium -color_range tv -color_primaries bt709 -colorspace bt709 -color_trc bt709 -threads 2 -movflags +faststart -frames:v 240 ../check/rebuild.mp4
ffprobe -v error -count_frames -show_entries stream=codec_name,width,height,avg_frame_rate,duration,nb_read_frames -of default=noprint_wrappers=1 ../check/rebuild.mp4
sha256sum MILE51/01_project/MILE51.blend MILE51/07_output/MILE51.mp4 ../check/rebuild.mp4
cmp MILE51/07_output/MILE51.mp4 ../check/rebuild.mp4
echo 'All 240 source frames reproduce the submitted MP4 byte for byte.'
```

## Recorded stdout · 实际标准输出

```text
Linux x86_64
git version 2.56.1
Python 3.12.14
Blender 4.3.2
	build hash: 32f5fdce0a0a
ffmpeg version 7.1.5-0+deb13u1 Copyright (c) 2000-2026 the FFmpeg developers
ffprobe version 7.1.5-0+deb13u1 Copyright (c) 2007-2026 the FFmpeg developers
File checksums match: 272
Verified original source identity, action replay and PNG headers: 240
Edition: production
Verified both H.264 streams: 240 frames at 24 fps, 10 seconds.
EDITABLE 368 objects, 15 materials, 42 F-curves
FRAME 1 roll/slide/grip (mm) and lid (deg) 0.00 0.00 0.00 -0.00
FRAME 50 roll/slide/grip (mm) and lid (deg) 71.93 113.90 234.80 -0.00
FRAME 98 roll/slide/grip (mm) and lid (deg) 394.00 36.04 156.33 -0.00
FRAME 165 roll/slide/grip (mm) and lid (deg) 394.00 0.00 0.00 137.00
FRAME 222 roll/slide/grip (mm) and lid (deg) 394.00 0.00 0.00 -0.00
FRAME 240 roll/slide/grip (mm) and lid (deg) 394.00 0.00 0.00 -0.00
RIG 3 constrained bones, 240 sampled poses matched the exported motion table
CAMERA 50 mm, 240 distinct positions
BAKE 83760 world matrices compared, max error 0.0
CSV 3360 controller samples, max error 5.000000058430487e-08
LINKS 0 missing or unpacked dependencies across both Blender files
{
  "frames": 240,
  "wheel_groups": 4,
  "measurements": 960,
  "unit_mm_per_blender_unit": 100.00000149011612,
  "max_grip_lift_mm": 234.80000845789917,
  "straight_mm": 394.0000115931035,
  "open_deg": 137.00000426626235,
  "tire_radii_mm": [
    22.100003092221968,
    22.100003092221968,
    22.100003092221968,
    22.100003092221968
  ],
  "cover_orbit_radii_mm": [
    66.07889706676787,
    284.4557359819753
  ],
  "cover_arcs_mm": [
    158.0013267467647,
    680.1624373431433
  ],
  "max_axle_alignment_vector_error": 3.47551816394645e-07,
  "max_abs_gap_mm": 2.679459802327311e-06,
  "max_abs_rolling_error_mm": 6.687293932827743e-05
}
All 960 wheel readings and summary values reproduced.
Hull triangles 85348 71976
Tire cross section [(0.22100003487378317, 0.21650001406669617)]
Checks 240 frames 960 rolling groups tire bottom 3.403931814194294e-08 min wheel envelope gap 0.3152488203325626 pivot drift 2.384185791015625e-07 sampled angles 91 crossing pairs 0
db9c7f872efeb027e79474a4b7e6d98b40abe6e64ae45af5f558a9d5229ad9a5  -
db9c7f872efeb027e79474a4b7e6d98b40abe6e64ae45af5f558a9d5229ad9a5  -
codec_name=h264
width=1280
height=720
avg_frame_rate=24/1
duration=10.000000
nb_read_frames=240
da6622af325d457b5acfe3ef3e42740d2a932805135d876eeec27f129a69ceb4  MILE51/01_project/MILE51.blend
57de6f39c1ad28af02dde126bc4bcd281b8f50bf94f32217b36d16d5d620e708  MILE51/07_output/MILE51.mp4
57de6f39c1ad28af02dde126bc4bcd281b8f50bf94f32217b36d16d5d620e708  ../check/rebuild.mp4
All 240 source frames reproduce the submitted MP4 byte for byte.
```

Exit status 0. The matching RGB48LE hashes identify the original frame and its isolated rerender. The last two hashes identify the master movie and the re-encoded copy. The `cmp` checks also confirm that the wheel table and summary reproduced byte for byte.

退出码为 0。两行相同的 RGB48LE 摘要对应第 120 帧原图和隔离复渲图。最后两条摘要对应成片与重编结果。轮组读数表与统计文件也逐字节相符。
