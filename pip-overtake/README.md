# 鹈鹕飞车手：超越时间 | PIP • OVERTAKE

07 号车手 Pip 在日出前的海面按响了一声车铃。一分钟后，另一声铃从浪花里传来。

## 观看和逐帧检查

- [下载 MP4 原片](https://github.com/hcycyxx/AI-video/releases/download/v2026.12.12.3/pip-overtake-v2026.12.12.3-1080p60.mp4)。60.000 秒，1920×1080，原生 60 帧/秒，H.264、BT.709、yuv420p，AAC 48 kHz 双声道，无对白。
- 根据下文生成的 **work/PIP-Overtake.html** 是独立的离线 Three.js + WebGL2 版本。用支持 WebGL2 的 Chrome 打开，空格播放或暂停，左右键单帧前进和后退，也可点击章节按钮。使用嵌入的场景、贴图、GLSL 和音轨，完全不需要网络或另外安装播放器。
- HTML 以音频驱动时间轴，设备慢时会跳到当下帧。看完整流畅的作品以离线逐帧生成的 MP4 为准。浏览器与离线光栅器的纹理采样和抗锯齿可能略有区别。

## 镜头笔记

| 时间（秒） | 动作与设计 |
| --- | --- |
| 0.00–6.25 | 先看到 Pip 的眼睛、红色头盔、青色车架和浪尖倒影。相机越过他，抬到半空，水面留下双道尾迹。 |
| 6.25–10.25 | 轮胎抬起，水雾变成推力环，车架转至竖直，穿入云中。 |
| 10.25–14.60 | 离开大气层，弧形地平线缩成地球。 |
| 14.60–24.50 | 肩后看向月球；撞击、裂开、钻入灼热的隧道，从背面破出，再腾空翻转。 |
| 24.50–33.40 | 掠过太阳、木星，穿行土星环、海王星附近，滚转脱离。 |
| 33.40–44.65 | 光线弯折，吸积盘背面越过黑洞的边缘。短暂收声，冲进阴影。 |
| 44.65–49.50 | 速度表越过光速，蓝色的光锥转为暖色。 |
| 49.50–55.30 | 罗马数字表盘倒走，踏板反转；换机位看月球碎屑归位，裂缝愈合。 |
| 55.30–60.00 | 上空俯冲回海面，水花与车铃再次响起，镜头转回出发点。 |

这是虚构动画，不是对现实飞行或超光速、逆时间的科学论证。月球内部、距离、光色、节奏和星体相对大小均为叙事服务。回转段逐帧重新取景与演算，未把前面一段影片简单倒放。

## 工程导览

- src/base.js、rider.js、trajectory.js：Three.js r160 生成鹈鹕与自行车网格、33 组物体变换和摄影机，主体共 71,620 个三角形。15 段运动含俯冲、翻转、相机滚转、腾空展翅及手足关节控制。
- src/sea.glsl、spray.*、stream.*：海面波纹、反射、双轮水花、3,120 个喷溅粒子、离子尾流和星轨。
- src/orbit.glsl、lunar.glsl、crater.glsl、shard.*、planets.glsl：地球与薄光层、破月与反向回收的 495 片岩块、行星和环。
- lens.py、src/hole.glsl：以视界半径为单位，用 RK4 求解史瓦西近似下 3,584 条不同冲量参数光线，缓存光路曲率、逸出方向，再在片元着色器内采样盘面交点与弯曲星空。吸积盘发光、曝光与镜头运动采用美术化处理。
- src/tunnel.glsl、grade.frag：光速表、逆行机械表、色调与泛光。src/player.js、editor.html、build.py 是离线 HTML 播放器源文件和打包入口。
- layout.cjs：逐帧调用 Three.js 的 motion(i/60)，保存投影、网格和每个运动关节的世界矩阵。render.py：在离屏 EGL OpenGL 3.3 中以 ModernGL 逐个读取帧数据、执行与播放器共享的 GLSL。原片使用软件光栅器 Mesa llvmpipe，没有实时录屏、插帧或循环复制。
- score.py：原创器乐曲《Stars Under My Wheels》，120 BPM，和车铃、浪花、升空、月岩冲击、掠过行星、钟表与回卷音效。重建后在 work/ 中可找到立体声配乐、动作音效分轨和最终混音。分轨是混音源素材，最终还经过动态与响度处理。work/sound-events.json 记录关键动作和采样点。
- 此版只保留源代码、地理数据、依赖和许可。用 sha256sum -c SHA256SUMS.txt 检查源码。下列步骤会生成贴图、配乐和播放器，原片校验值见仓库 docs/SHA256SUMS.txt。

## 重建电影

首次构建先安装 fontconfig、Liberation Serif 和 DejaVu Sans Mono 字体，在工程目录运行以下 Linux 命令。只看成片无需构建。测试环境为 Node.js 24、Python 3.12、FFmpeg/ffprobe 7.1（启用 libx264 与 AAC），Mesa EGL 和桌面 OpenGL 3.3。建议留出 2 GB 以上磁盘给渲染及依赖。浏览器验收需 Playwright 和支持 H.264/AAC 的 Chrome。

    python3 -m venv .venv
    source .venv/bin/activate
    python3 -m pip install -r requirements.txt
    npm install
    python3 earth_art.py
    python3 bake.py
    python3 lens.py
    python3 chronograph.py

只想体验互动版，完成上面的步骤后运行：

    mkdir -p work
    node layout.cjs
    python3 score.py
    python3 build.py

要重建完整电影和互动版，执行：

    export CHROME_BIN="/path/to/your/chrome"
    bash make.sh

若只渲染、不执行浏览器检查，可使用 BROWSER_QA=0 bash make.sh。无需下载 Three.js。输出默认位于 work/。渲染阶段 30 个可恢复的两秒分段各 120 帧，FFmpeg 逐帧编码，分段拼接时不再压视频。中断后再次执行 make.sh，会跳过已检查规格的完整分段。改变镜头、着色器或材质后，指定新的工作目录，如 WORK=work-v2 bash make.sh，避免重用旧镜头。

少量定帧检查（不必渲染全片）：

    node layout.cjs
    python3 render.py test 40 440 799 1320 1872 2380 2810 3215 3490
    python3 sheet.py 400 3 40 440 799 1320 1872 2380 2810 3215 3490

手动验收：重建完成后，默认 work/ 中应有 MP4、frames.json、overtake.wav。浏览器检查按本机默认安全设置运行，需环境支持 WebGL2。

    python3 verify.py
    node playcheck.cjs

checks.py 另对 3,600 帧的运动矩阵与抽样顶点做画幅检查；checkhtml.cjs 用浏览器验证 work/PIP-Overtake.html。打包工程时完成所有检查后执行 python3 pack.py。不同驱动或 FFmpeg 版本可产生字节差异。

## 来源和许可

- 角色 Pip 及山地车沿用本系列自制的角色设计。镜头、动画、音轨及效果为本片编写，没有复制旧影片片段、商业配乐、影视镜头或第三方角色。
- Three.js r160 依 MIT 许可证使用，代码和完整许可见 lib/。项目主页：https://threejs.org/ 。
- 地球陆地轮廓使用 Natural Earth 的公共领域地图数据；素材 art/ne50.gz 为 ne_50m_land.geojson 的压缩副本。地表、天气和照明均为程序生成。数据：https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_50m_land.geojson ；条款：https://www.naturalearthdata.com/about/terms-of-use/ 。
- 表盘和数字以系统字体绘制成纹理，不含字体软件。其余贴图由工程内的程序生成。FFmpeg、Mesa、Python 及其包、Playwright、Chrome 和 Node 仅为制作工具，未分发相应程序。
