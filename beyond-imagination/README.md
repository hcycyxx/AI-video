# GPT-6.3 Astra · Beyond Imagination
## 让这条线，飞起来。

给一条线以翅膀。这部 60 秒短片从机械虹膜中的一段波形开始，让它长成一只金青色的鸟，再飞进一片刚刚生成的天空。尾声中，它消失在星尘里，散落的点变成署名。它把“介绍自己”这件事，留给了作品本身。

[下载 MP4 原片](https://github.com/hcycyxx/AI-video/releases/download/v2026.12.12.3/beyond-imagination-v2026.12.12.3-1080p60.mp4)。16:9，1920 × 1080，60 秒，60 帧每秒，共 3600 帧。H.264 High、yuv420p、BT.709。AAC 48 kHz 双声道。无配音，已有中文字幕，独立 SRT 只用于二次编辑。

### 从哪里读代码

- `render.cpp`：唯一画面入口。每个时间点直接取第 n 帧的 t = n / 60，用真实位置和变形求值；无实时录屏、插帧、素材视频。
- `flight.cpp`：自写 C++ 透视投影、三角形扫描线、深度缓冲、加法光线、虹膜、曲线、发条鸟、盘环与飞行隧道。每侧机翼四层 20 + 24 + 27 + 30 枚羽片，尾舵 11 枚，合计 213 枚。每枚羽片沿参数路径生成，有羽脊、刻纹与材质高光。翼展位置控制扑动延迟和弯曲，不是流体力学模拟。
- `sky.cpp`：分层山脊、云纹、日轮、楼阁、水面反射、群鸟、结尾字标与独立构图的封面。远景为程序化多平面景深绘制，主体鸟为真正的三维几何。
- `tail.cpp`：多尺度高光扩散、亮部压缩、暗角、抖动与并行有序输出。
- `score.py`：原创器乐《Rémiges》。96 BPM，4/4 拍，24 小节。使用振荡器、包络、滤波噪声与程序生成的混响合成琴声、弦乐、风声、机械声、振翅声，无外接采样或人声。
- `type/`：全部已渲染的字形遮罩（小端宽高各 4 字节，随后是 8 位灰度覆盖率）。无需安装字体即可渲染。若需要改字，可参考 `make-type.cjs`，将本机字体位置填到开头再执行。字形使用 Noto Serif CJK SC、Cormorant Garamond、Jost；不含字体软件。
- `Astra.zh-Hans.srt`：八段中文文案的独立时间码。
- 本版保留重建所需的代码、字幕和字形遮罩。源码校验值见 SHA256SUMS；成片校验值见仓库 docs/SHA256SUMS.txt。

### 在 Linux 上重建

已实跑环境为 x86-64 Linux、G++ 14.2（C++17 + OpenMP）、FFmpeg/ffprobe 7.1.6（含 libx264、AAC 和 h264_metadata）、Python 3.12.16、NumPy 2.3.5、SciPy 1.17.0。未使用 GPU、专有建模软件、外部图片或视频。建议至少 1 GiB 可用磁盘，4 个 CPU 线程。

```bash
sha256sum -c SHA256SUMS
bash segments.sh
OPENBLAS_NUM_THREADS=1 python3 score.py
bash assemble.sh
python3 verify.py
```

交付物重建到 `work/dist/`。每 10 秒一卷，检查到完整 600 帧的缓存会跳过。可选 `bash segments.sh 3 4` 只生成第 30–50 秒。修改渲染代码后请使用新工作目录，或把相应旧卷移出 `work/segments/`，否则会复用缓存。要降低 CPU 并发，可设置 `RENDER_THREADS=2 ENCODE_THREADS=2`。音轨和图像不依赖实时播放速度。不同编译器、CPU 或编码器的逐位文件散列可能不同。

浏览器回放检查可选：使用带 H.264/AAC 支持的 Chromium 与 Playwright；本机实测浏览器 159 和 Playwright 1.62.1。只改文案时另需 @napi-rs/canvas 0.1.100。

```bash
CHROME_PATH=/path/to/chrome node playback.cjs
```

### 时间轴和验收口径

| 时间 | 画面 |
| --- | --- |
| 00–05 秒 | 机械虹膜与波形 |
| 05–10 秒 | 一条发光的线拱成双翼 |
| 10–25 秒 | 骨架、羽片生成、掠过羽脊的特写 |
| 25–30 秒 | 穿越环形光道 |
| 30–50 秒 | 日出、山城、飞行、穿过环门 |
| 50–60 秒 | 星尘收束，ASTRA 署名 |

第 30、50 秒附近的白光是主动设计的转场。三次日出场景内切镜在第 35、40、45 秒。验收通过 FFmpeg 对全长解码，逐个核查帧指纹和时间戳，以 160 × 90 亮度矩阵检查黑帧；并将 AAC 的 20 个片段与源音轨同一采样位置交叉比对。Chromium 实播检查另覆盖 16 个时间点。
