# 逗号后面

120 秒，1920 × 1080、24 fps。film.py 绘制雨滴、玻璃瓶与演奏场景，sheet.py 保存台词与音乐节奏，score.py 合成配乐和雨声，render.py 在指定时刻重绘画面。render.sh 按原片五段时间范围驱动渲染和封装。

在 Linux 或 WSL2 准备 Python 3、FFmpeg 与 ffprobe，核对 film.py 里的字体目录（Noto CJK、Cormorant Garamond、DM Mono、Caveat、Space Grotesk、Bodoni Moda），然后运行：

    python3 -m pip install numpy scipy pillow skia-python
    bash render.sh

### 声音与重建

dialogue.wv 是本片合成台词按顺序无损压缩的 WavPack 文件。prepare_dialogue.py 使用 FFmpeg 解码，校验原始 PCM 摘要后按样本数还原到各句。台词由本地 Kokoro v1.1-zh 与 sherpa-onnx 合成，未随包分发模型权重、语音引擎或字体。配乐与音效由本片脚本合成。重建会写入同名输出，建议使用全新的工程副本。外部依赖请按各自许可使用。

如需另行配音，请先单独还原台词，替换对应 WAV，再从重建脚本中还原台词的下一步继续。渲染环境、字体及编码器差异可能影响画面和码流。
