# STRATA · 星球解剖台

## 先玩，再看

双击 `STRATA_PLANET_LAB.html`，或将它拖入启用了 WebGL 2 的 Chrome / Edge。打开这个文件就能玩，不用装软件、联网、启动服务或解压素材；右上角资料来源的外部链接需要网络。手机上若系统的文件预览器不执行脚本，请使用浏览器打开网页版。

- 向右拖动地球，地壳、地幔、外核和内核逐层分离；向左合拢。下方滑杆也控制拆合。
- 上下拖动改变朝向。选择底部的层名，观察高亮与尺寸。
- 点「潜入地核」进入外核的运动示意，改用拖动环顾，点外核或内核阅读两者差异。再点「返回全景」。
- 顶部可重置、暂停或查看资料。聚焦模型后，方向键调节，空格暂停，Esc 返回，R 重置。设备开启减弱动态效果时默认暂停自动转动。
- 本体默认静音；配乐和交互音效只在 60 秒影片中播放。影片 `STRATA_PLANET_LAB_1080p60.mp4` 单独交付，不重复打包进工程。

这是一幅结构示意图。地壳和内核的相对大小、层间距、运动速度与颜色为看清结构而夸张；地幔的亮纹不说明它是一整层液体。外核中的光流是艺术性的流动提示，不是磁场测量、流体仿真或实际观测。地表、夜光、云层来自不同时期的 NASA 公开合成影像，不是实时地球。来源、数值口径和授权说明见 `SOURCES.md`。

## 展示片

| 时间 | 画面与动作 |
|---|---|
| 00:00–00:06 | 以半展开的剖面开场，拖动合拢为蓝色地球，再上下改变朝向 |
| 00:06–00:12.5 | 向右拉，看到四层分离与标注 |
| 00:12.5–00:22 | 依次选择地壳、地幔，比较两者厚度 |
| 00:22–00:34 | 选择液态外核与固态内核 |
| 00:34–00:45 | 潜入外核，观察流动示意，让炽热的内核占据视野 |
| 00:45–01:00 | 返回主视图，再用底部滑杆收合与展开，回到可继续操作的角度 |

展示片以网页同一套场景和界面为基础，在独立的演示时间轴上安排镜头推进、角度和指示环。使用 `?render` 进入逐帧模式，不是真人操作的实时录屏。第 i 帧取样于 i/60 秒，i = 0…3599。每一帧独立绘制 WebGL、Canvas 和 HTML 控件。影片仅含原创曲《Four Shells》和交互音效，没有旁白。

## 源码

- `assets/`：原始地表、云图、夜光贴图。Three.js 0.160.1 及三张贴图已内嵌到单文件 HTML。
- `src/page.html`、`src/style.css`：中文控件与响应式界面。
- `src/world.js`、`src/glsl/`：Three.js 正交相机，GLSL 解析射线与四层球壳、剖面的交点，输出深度；日夜、云和海面高光，程序化纹理，外核中的 2,650 个粒子，以及刻度、标注与光晕。
- `src/controls.js`：触控、鼠标、键盘、系统减弱动态与暂停状态。
- `src/director.js` 和 `project.json`：镜头曲线、展示手势、帧率与随机种子（637149）。
- `src/score.mjs`：原生 JS 合成立体声弦乐、分解和弦、钟音、环境与交互音效。运行合成步骤会在默认工作目录生成 `work/STRATA.wav`。
- `src/build.mjs`、`src/render.mjs`、`src/encode.mjs`：打包、逐帧相机、哈希检查、恢复断点和无损拼接已编码片段。
- `src/interaction.mjs`、`src/verify.mjs`、`src/playtest.mjs`：交互、解码、音画与浏览器媒体检查。

## 仅需重新制作时

原始云端制作使用 Linux、Node 24.24.0、Three.js 0.160.1、Playwright 1.62.1、Chrome Headless Shell 159.0.8154.59、WebGL2 / ANGLE SwiftShader、FFmpeg 与 FFprobe 7.1.6、Noto Sans CJK。首次安装开发依赖需要联网。电脑仅用于打开网页和影片时，不用运行以下命令。

1. 准备 Node 22 以上、FFmpeg（带 libx264 和 AAC 编码器）、FFprobe 及能显示中文的系统字体。建议至少预留 1 GB 可用空间。
2. 安装锁定依赖，指定支持 H.264 / AAC 播放与 WebGL 2 的 Chrome，或安装 Playwright Chromium。部分 Chromium 构建没有专有编解码器，末尾播放测试会如实失败，此时可仅为 `npm run verify` 指定 Chrome。
3. 在工程根目录运行：

```bash
npm ci
npx playwright install chromium
# 若使用已安装的 Chrome，可跳过上一行，改为：
# export CHROME_PATH="/absolute/path/to/chrome"
# Windows PowerShell 示例：
# $env:CHROME_PATH="C:\Program Files\Google\Chrome\Application\chrome.exe"
npm run build
npm run interactions
npm run movie
```

`npm run movie` 依次渲染、组装、验收。默认成片位于 `work/dist/STRATA_PLANET_LAB_1080p60.mp4`；如需分段控制，可以分别运行：

```bash
npm run render -- 0:120
npm run render
npm run assemble
npm run verify
```

范围是左闭右开的帧号，边界为 120 的整数倍。索引、源帧与片段哈希保存在 `work/`。重复执行 render 只恢复缺失或损坏的内容。每个 120 帧小段在完整性和时长检查成功后回收临时 JPEG，设 `KEEP_FRAMES=1` 可以保留。分段正常结束后直接拼接 H.264 视频流，AAC 音频统一合入，不对视频二次压缩。中间图采用 JPEG 94，分段采用 x264 CRF 18 / yuv420p / BT.709。

更换 HTML、着色器、字体或渲染环境时应使用新的 `FILM_WORK`；浏览器或 WebGL 设备改变时禁止混接上次断点。可用 `FILM_OUT` 切换交付目录，`FFMPEG`、`FFPROBE` 指定命令路径。默认使用软件渲染方便跨机器运行；在可信硬件上设置 `RENDERER=auto` 可让浏览器自行选择图形设备。不同系统字体、浏览器或 GPU 可能生成不同校验值。

## 验收方法

用 npm run interactions 检查桌面和模拟触屏视口中的按钮、拖动、下潜、复位与动画开关。生成影片之后，npm run verify 检查 3,600 帧的时间戳、重复帧与黑帧、29 个拼接边界、音画同步和浏览器播放。验收记录在本地生成，没有随工程分发。自动检查不能代替视觉判断，关键动作、首尾与过渡还需人工复看。
