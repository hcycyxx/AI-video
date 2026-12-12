# 如果有一天，AI 不再等待人类下达指令 · AI Future

190 秒，1920 × 1080、60 fps。五幕程序动画。剧本中的 GPT-6.3 Astra 是片中角色，并非官方产品演示。演员声音与画面为合成内容。

Linux x86-64 或 WSL2 需要 Bash、g++（C++17）、Python 3、FFmpeg（libx264、AAC）与 ffprobe。先在 scripts/type.py 的 fonts 字典中确认本机 Noto CJK、Space Grotesk、DM Mono 和 DM Sans 等字体的路径，接着执行：

    python3 -m pip install -r requirements.txt
    bash render_all.sh

scripts/reel.cpp 为渲染入口；scripts/script.py 保存台词和定位秒，scripts/type.py 重新生成字卡；scripts/sound.py 合成配乐《微光水岸》与音效。可选重新配音：另行安装 sherpa-onnx，并设置 KOKORO_ROOT，先运行 scripts/blend.py，再运行 scripts/synthesize.py speak。默认为原始合成台词。

## 场景底图

以下 10 张 PNG 为本片生成的原创场景底图。摄影运动、数字投影、雨、轨迹、反光、扫描和光尘等元素在合成时按镜头添加。人物镜头采用数字绘景和合成运镜，不是实拍，也不是真人逐帧表演。

| 文件 | 场景 |
|---|---|
| hands.png | 确认前一刻的指尖 |
| slabs.png | 玻璃计算空间 |
| office.png | 设计师与海湾 |
| eye.png | 眼里倒映的桥 |
| stairs.png | 轮椅和台阶 |
| boundary.png | 人与光点构成的数字面孔 |
| ramp.png | 迎着日出的无障碍桥 |
| home.png | 设计师和父亲回家 |
| lab.png | 实验室里的机械臂及桥梁模型 |
| orbit.png | 地平线和轨道 |


### 声音与重建

dialogue.wv 是本片合成台词按顺序无损压缩的 WavPack 文件。prepare_dialogue.py 使用 FFmpeg 解码，校验原始 PCM 摘要后按样本数还原到各句。台词由本地 Kokoro v1.1-zh 与 sherpa-onnx 合成，未随包分发模型权重、语音引擎或字体。配乐与音效由本片脚本合成。重建会写入同名输出，建议使用全新的工程副本。外部依赖请按各自许可使用。

如需另行配音，请先单独还原台词，替换对应 WAV，再从重建脚本中还原台词的下一步继续。渲染环境、字体及编码器差异可能影响画面和码流。
