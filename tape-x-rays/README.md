# 透明胶带，怎么拍出了一张手指 X 光片？

**首次渲染前**：为减小源码体积，原片的合成音轨以无损 FLAC 保存。先在本目录执行下列命令还原音轨，再按下方步骤渲染：

    ffmpeg -i public/narration.flac public/narration.wav

使用 Remotion 前请核对其现行的个人与企业许可要求。字体子集与原始许可一起放在 public 目录。

原创代码动画短片：1920×1080、24fps、约 58 秒。Remotion / React / SVG 绘制，采用本地 eSpeak NG 通用普通话合成音，逐句对齐中文字幕，并提供独立的 SRT。所有图像为解释用示意，未引用论文插图，也没有使用 anything2explainer 模板或源码。

## 编辑、预览和重渲染

1. 安装 Node.js 20+ 与 npm，进入本目录后运行 npm ci。
2. 预览：npx remotion studio index.jsx
3. 导出：npx remotion render index.jsx TapeXray 透明胶带拍出了X光片.mp4 --codec=h264 --concurrency=4
4. 若浏览器自动下载不可达，指定本机可用浏览器：--browser-executable=/path/to/chrome

主要文件：index.jsx（全部镜头和文字）、phrases.json（普通话原稿）、public/timeline.json（真实语音片段对应起止时间）、public/narration.wav（声音轨）、public/字幕.zh.srt（外挂字幕）。配音有变化时请一并更新时间表和 SRT。中文字幕使用 SCALE 后的原生矢量文字，字体许可见 public/FONT-LICENSE.txt。

## 研究来源

Camara, C. G., Escobar, J. V., Hird, J. R., & Putterman, S. J. (2008). Correlation between nanosecond X-ray flashes and stick–slip friction in peeling tape. Nature 455, 1089–1092. https://doi.org/10.1038/nature07378

研究内容的一般解释：真空装置里的撕胶带实验；带脚注的手指图特意标为原创示意。受众无需复现实验。


可选的 speech.py 为原始配音处理脚本，非渲染依赖。如需重制，需要对应的本地语音环境、NumPy、SciPy、fontTools 和 Noto CJK 字体，或使用 wav-files 模式提供录音，未附带 TTS 引擎和模型。
