# 逐潮号 · 噬轨深渊

车头上方的镜头向后看。最初，黑水里只有两点红光。第二次回头，整列车已经快装进那张嘴里。

**50 秒 · 1920 × 1080 · 原生 60 fps · 3,000 帧**

[看成片](https://github.com/hcycyxx/AI-video/releases/download/v2026.12.13.2/tide-abyss-v2026.12.13.2-1080p60.mp4)　·　[听《潮声未绝》](https://github.com/hcycyxx/AI-video/releases/download/v2026.12.13.2/tide-abyss-v2026.12.13.2-master-48k24.wav)　·　[下载工程](https://github.com/hcycyxx/AI-video/releases/download/v2026.12.13.2/tide-abyss-v2026.12.13.2-source.zip)

![车顶后视，灯光沿列车刺入深海](poster.jpg)

## 换个位置看

解压工程，用支持 WebGL 2 的桌面版 Chrome 或 Edge 打开 `index.html`，点「有声启程」。无需联网。巡航是成片的机位；想检查咬合，换回巡航后拖动时间条。另有车头、侧窗、轮组、俯瞰、远景和后视。拖动旋转，滚轮缩放，空格暂停或继续。

| 时间 | 画面和声音 |
| --- | --- |
| 1.52 秒 | 眼睛睁开。两声相隔半音的探测音，下面是一次双跳。 |
| 4.25 秒 | 从深处上冲，转车顶后视。弓弦短奏从轨道的节拍里钻出来。 |
| 10.58 秒 | 牙齿压住尾厢。连接处仍完好，金属开始弯曲。 |
| 10.98 秒 | 24 帧之后才听到车钩断开的脆响。三节车厢被一口带走。 |
| 17.45 秒 | 头车冲入狭窄的洞口。节拍变密，左右岩壁送回短促的回声。 |
| 27.70 秒 | 水色转亮。开场的 D、降 E、A 变成 D、E、A，由钢琴和长弓接住。 |

## 从代码重新生成

Python 3.12、Google Chrome、带 libx264 和 AAC 的 FFmpeg，以及 ffprobe。把 FFmpeg 和 ffprobe 加入 PATH。建议预留 15 GB，使用独立空目录。安装依赖后再执行以下命令：

```sh
python -m pip install -r requirements.txt
python render.py
python score.py
python encode.py
python finish.py
```

- `render.py`：Playwright 在本地 Chrome 按 `frame / 60` 采样 Three.js 场景，输出 3,000 张 PNG。渲染中断可续跑。改镜头时先换空输出目录，并在脚本中同步 HTML 的 SHA-256 校验值。
- `score.py` 和 `orchestra.py`：用固定随机种子合成弓弦、铜管、钢琴、打击乐、车钩声与鲸鸣。输出 48 kHz / 24 位立体声 WAV。互动版已内嵌同一首作品的 Opus 音轨，重跑脚本不会自动替换 HTML 内的音频。
- `encode.py`：将无损画面按顺序编码为 H.264，片尾收光。若已有同名中间文件会停止，避免误覆盖。
- `finish.py`：封装为 MP4，检查解码帧、时长、黑帧、重复帧和 12 个声音落点。可用 `python finish.py --check` 复查。不同显卡、浏览器和编码器可能产生微小的像素及哈希差异。

画面由程序化几何体、GLSL 水下光照与运动曲线构成。场景、模型、配乐和声音设计均为本片创作。内嵌 Three.js 保留原 MIT 声明。版本 [v2026.12.13.2](https://github.com/hcycyxx/AI-video/releases/tag/v2026.12.13.2)。
