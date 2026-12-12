# 逆光 · FIRST LIGHT

120 秒，1920 × 1080、60 fps。程序化生成地形、城市、星空、反射镜与全息界面。main.cpp 是画面入口，movie.py 负责绘制及裁切，mix.py 负责混音。render.sh 按实际 14 段时间表串联画面、声音、转码与成片校验。

在 Linux x86-64 或 WSL2 安装 g++（C++17）、Python 3、FFmpeg 和 ffprobe。核对 text.py 与 glyph.py 的字体路径（Noto Sans CJK、DM Mono、Inter），然后运行：

    python3 -m pip install numpy scipy pillow skia-python
    bash render.sh

只保留采用的最终台词版本。4、13、19 三个编号使用 mix.py 中指定的替换配音。

### 声音与重建

dialogue.wv 是本片合成台词按顺序无损压缩的 WavPack 文件。prepare_dialogue.py 使用 FFmpeg 解码，校验原始 PCM 摘要后按样本数还原到各句。台词由本地 Kokoro v1.1-zh 与 sherpa-onnx 合成，未随包分发模型权重、语音引擎或字体。配乐与音效由本片脚本合成。重建会写入同名输出，建议使用全新的工程副本。外部依赖请按各自许可使用。

如需另行配音，请先单独还原台词，替换对应 WAV，再从重建脚本中还原台词的下一步继续。渲染环境、字体及编码器差异可能影响画面和码流。
