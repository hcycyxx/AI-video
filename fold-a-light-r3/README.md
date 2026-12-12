# 折一盏光 · R3

18 秒原创折纸灯概念片，1920 × 1080、30 fps。film/scene.js 定义场景，sound/score.py 和 sound/master.py 合成原声。此版本保留 R3 的完整重渲染链路，不需要旧视频。

准备 Node 24、Chromium、Python 3、FFmpeg 与 ffprobe 7.x。先在 toolchain 下执行：

    npm ci --ignore-scripts --no-audit --no-fund

返回工程根目录，传入本机 Chromium 路径与一个新的输出位置：

    python build.py --chromium /path/to/chromium --out build/FoldLight.mp4 --workers 2

改动素材后，安装 NumPy、Pillow、SciPy，可按需使用 --rebuild-assets 或 --rebuild-audio。默认使用原版已合成声音和制作时的场景资产。各输入素材及依赖的原始授权声明见 licenses、art 与 sound 目录。GSAP 由用户安装的依赖提供，不随本源码分发。
