# 瓶中沧海 · 60 帧版

直接打开 **bottle-ocean.html**。这个单文件包含 Three.js r160 离线后备、13 个镜头、交互控制和原创音乐。拖动环视，滚轮缩放，按住空格进入风暴；也可以播放一分钟巡游。

## 重新渲染正片

原片是 1920 × 1080、60 fps、3600 帧。cinema/render-locked.html 是制作电影时锁定的场景，bottle-ocean.html 是同场景的交互发行版。要改变影片，编辑前者和 cinematography 脚本 cam.cjs；tide.py 合成配乐《Tidekeeper》和音效。

在新工作副本运行。Linux x86-64 或相应 WSL2，需 g++、Mesa EGL/GLES（含离屏渲染）、FFmpeg 与 ffprobe、Node.js、Python 3。

    python3 -m pip install numpy scipy pillow
    npm install playwright
    npx playwright install chromium
    bash render.sh

也可以通过 BIN 指向本地 Chromium。程序仅在回环地址上为本片渲染传递画面，使用 Chromium 的 WebGL2 和 Mesa 离屏重放。已存在的完整分段会复用；修改镜头后请另起一个干净工作副本。不同驱动、字体和编码器可能造成像素或码流差异。

Three.js 作者与 MIT 许可见 LICENSE_Three 和两份 HTML 内嵌声明。浏览器、图形驱动和 FFmpeg 不随附。
