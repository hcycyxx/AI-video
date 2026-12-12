# 事件视界之外 · BEYOND THE EVENT HORIZON

182 秒原片，1920 × 1080、60 fps。代码以场景单位近似模拟光弯曲、吸积盘与远场星光，飞行、协作系统和具体时差均为虚构。

在 Linux x86-64 或 WSL2 安装 GNU C++17 / OpenMP、Python 3、NumPy、SciPy、Pillow、FFmpeg（libx264）及 ffprobe，配齐 tools/glyphs.py 所列 Noto Sans/Serif CJK SC、Liberation Mono 和 DejaVu Sans ExtraLight 字体，运行：

    bash rebuild.sh

程序会按镜头渲染 10920 帧并生成配乐、字幕和封面。时间表在 edit/，CPU 渲染器在 tools/。默认读取 assets/Lumen07.mesh，这是从原创航天器和座舱模型导出的三角网格。若需改动几何体，安装 Blender 4.3，在工程目录执行：

    mkdir -p work
    blender -b --factory-startup --python-exit-code 1 -P tools/model.py
    cp work/geometry.bin assets/Lumen07.mesh

tools/voices.py 为可选的合成脚本，需单独安装 sherpa-onnx，并将环境变量 KOKORO 指向本地语言模型目录。模型说明：https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh

### 声音与重建

dialogue.wv 是本片合成台词按顺序无损压缩的 WavPack 文件。prepare_dialogue.py 使用 FFmpeg 解码，校验原始 PCM 摘要后按样本数还原到各句。台词由本地 Kokoro v1.1-zh 与 sherpa-onnx 合成，未随包分发模型权重、语音引擎或字体。配乐与音效由本片脚本合成。重建会写入同名输出，建议使用全新的工程副本。外部依赖请按各自许可使用。

如需另行配音，请先单独还原台词，替换对应 WAV，再从重建脚本中还原台词的下一步继续。渲染环境、字体及编码器差异可能影响画面和码流。
