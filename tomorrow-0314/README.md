# 凌晨 3:14，我电脑里多了一段明天的录屏
原创虚构短片 · 29 秒 · 1280×720 · 16:9 · 30 fps。界面、镜头、光标、环境音全部由 Python 程序自绘或合成，无屏幕录制、无素材、无配音。

## 复现
- Linux / Windows WSL（Ubuntu 路径为默认）；Python 3，Pillow，NumPy，FFmpeg（需包含 H.264 与 AAC 编码器）。
- 使用 Noto Sans CJK SC 和 DejaVu Sans Mono。Ubuntu 中对应 fonts-noto-cjk、fonts-dejavu-core；其他系统可替换 film.py 开头三个字体路径。
- 进入文件夹运行 `python film.py`。输出 MP4 和原创录音混音 WAV。
- 运行 `python film.py stills` 可检查七张关键画面。

## 改片点
- `desktop`：主画面与两个日期不同的时钟；`inside`：录屏里的录屏。
- `livepts` / `recpts`：外层和画面里光标的时刻和坐标。
- `frame`：手持偏移、镜头对焦、扫描线、色散和片尾。
- `audio`：风扇、机箱低频、鼠标声；所有音频为本地生成。
