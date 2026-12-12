# 洗衣机到底把另一只袜子送哪儿了？

**首次渲染前**：为减小源码体积，原片的合成音轨以无损 FLAC 保存。先在本目录执行下列命令还原音轨，再按下方步骤渲染：

    ffmpeg -i public/original-score.flac public/original-score.wav

使用 Remotion 前请核对其现行的个人与企业许可要求。字体子集与原始许可一起放在 public 目录。

19 秒横屏 Remotion / React 动画，1280×720, 24 fps。人物、场景、转场均由 React/SVG 绘制。没有实拍素材、第三方影片、对白录音或视觉模板。音乐与音效是本项目专门合成的。

## 预览及重渲染

需 Node.js 20 或更新版及 npm。在此目录运行：

npm ci
npx remotion studio index.jsx
npx remotion render index.jsx LostSock "洗衣机失踪案.mp4" --codec=h264 --concurrency=2

如果 Remotion 默认的 Chromium 下载不可达，可使用已安装的 Chrome/Chromium，在渲染命令后追加 --browser-executable=/完整路径。在 Linux x64 上也可以运行 node render.mjs [自选输出路径]，使用 npm 套件中的 Chromium。最终交付 MP4 以真正的 Remotion CLI 渲染，由 React 帧、H.264 视频和 AAC 立体声音轨组成。

## 编辑点

- index.jsx：彩纸风纸纹、洗衣机、旋转转场、袜子角色、对白及片尾。
- public/original-score.wav：原声轨，和 19 秒镜头对齐。
- public/sock-cn.otf：用 SIL OFL 授权的 Noto Sans CJK SC Bold 制作的字幕字体子集，见 FONT-LICENSE.txt。新增汉字可切换系统字体或重新生成子集。
- make-assets.py：仅用于从代码重新制作现有配乐/字体；预览、渲染不需要 Python。重制需要 numpy、scipy、fonttools，及系统 Noto Sans CJK 字体。

