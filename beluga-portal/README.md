# 白鲸号：门的另一边

在第 16 秒暂停，门外是地球，环门内是黑洞。前几节车厢已经驶入另一片星空，车尾还在晒太阳。第 34 秒再回头看一次。

![白鲸号正穿过环门，地球和黑洞同时在画面中](../docs/images/beluga-portal.jpg)

**36 秒 · 1920 × 1080 · 60 fps · 2,160 帧**  
GPT-6.3 Astra · Max 制作。配乐《折返光》，D 小调，120 BPM，18 小节，48 kHz 立体声。没有对白。

## 只想看

- 在 [Release](https://github.com/hcycyxx/AI-video/releases/tag/v2026.12.13.1) 下载 MP4，听完整配乐，或者下载独立的 WAV。
- 想换机位，下载工程包并解压，在支持 WebGL 2 的 Chrome 或 Edge 中打开 `index.html`。它把 Three.js、GLSL 与纹理都放在本地，**互动版无声**，默认跟拍；成片还剪入车头、车顶、轮组、观星和后车头视角。
- 鼠标拖动、滚轮缩放，空格暂停，← 和 → 逐帧检查；J 穿越。可从“跟拍”切到“后车头”，观察列车前后两端的灯色和掠过方向。

## 两个世界如何同时出现

1. 车头朝 +Z 前进，近处轨道结构沿反方向掠过。大件与零件采用不同几何层次；车内灯、悬挂机构和舷窗随视点改变遮挡关系。
2. 14 至 18 秒，先将另一侧的天空画到独立的渲染目标，再用摄影机射线与环门平面相交。每个像素比较列车深度和门的深度，车尾不会和车头一起消失。环口用有厚度的内外唇、分段肋骨和两条偏移灯带交代透视。
3. 前进时保留日照与地球，穿过才切到黑洞侧的光照。第二程把门两边对调。GLSL 用偏折角查找表与盘面采样绘制黑洞。这是艺术化科幻镜头，不是天体尺度或相对论数值模拟。
4. 配乐用 D、A、E、F 四个音起笔。画面和音乐共用一条秒表，每拍 30 帧。进入环门时撤掉底鼓，用滑动泛音做出吸入感；第 17、35 秒各有一次落点。沿途掠过声来自列车位移曲线与轨道环位置的交点。

## 在本地重建

需要桌面 Chrome（WebGL 2 可用）、Python 3.12、FFmpeg / FFprobe（有 libx264 和 AAC）和约 11 GB 临时空间。推荐在全新目录内运行：

```sh
python -m pip install -r requirements.txt
python score.py
python render.py
python encode.py
python qa.py
```

- `score.py` 固定种子合成鼓、低音、金属琴、铺底、混响和转场气流，生成 `return.wav`，不需要外部采样。
- `python render.py --smoke` 只在本机验证几个典型帧；正式运行时自动跳过已写好的帧，输出 `frames/00000.png` 至 `02159.png` 及每帧时钟、机位、几何位置记录。**改过场景、帧率或运镜，请换新目录**，避免旧帧混入。渲染器会校验 HTML 的哈希；自改场景请用 `python render.py --edited`。
- `encode.py` 检查所有帧的时间点、机位、尺寸与唯一性，用 FFmpeg 合成 H.264 / AAC MP4。原始 WAV 的电平在混入视频时降低 1.9 dB。
- `qa.py` 解码全片，检查黑帧、冻结、16 处声轨与合成母带的相对偏移。输出 `verify.jpg` 接触表。显卡、驱动、浏览器和编码器版本会影响像素与文件大小。

## 找到想改的地方

`index.html` 体积约 6.3 MiB。搜索 `function draw()`、`horizonFX` 和 `window.rail3` 可以找到双场景时间轴、环门着色器和取帧接口。可在浏览器控制台调用 `rail3.preview(16.35,0)` 查看封面机位；`rail3.play()` 恢复播放。成片的机位切点在 `render.py` 的 `plan`。

## 组件与素材

- 三维引擎 [Three.js](https://github.com/mrdoob/three.js)，MIT 许可全文随 `index.html` 保留。
- 地球的[地表](https://threejs.org/examples/textures/planets/earth_atmos_2048.jpg)、[云](https://threejs.org/examples/textures/planets/earth_clouds_1024.png)、[夜光](https://threejs.org/examples/textures/planets/earth_lights_2048.png)和[海陆遮罩](https://threejs.org/examples/textures/planets/earth_specular_2048.jpg)来自 Three.js 示例库。致谢 NASA Earth Observatory / NASA Goddard、Reto Stöckli、Robert Simmon 及 Three.js 贡献者。
- 列车、轨道、环门、遥远星野、黑洞视觉与音乐由本作程序生成。未使用电影画面、电影原声或录屏片段。

