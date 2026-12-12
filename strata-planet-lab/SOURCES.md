# 影像、科学资料与署名

## 地球资料

- [NASA · Facts About Earth / Structure](https://science.nasa.gov/earth/facts/)：洋壳典型厚度约 5 km、地幔厚约 2,900 km、外核厚约 2,300 km、内核半径约 1,221 km。均为近似值，洋壳厚度与大陆地壳厚度不同。
- [NASA JPL · Planetary Physical Parameters](https://ssd.jpl.nasa.gov/planets/phys_par.html)：地球平均半径取近似值 6,371 km。
- [USGS · Are the tectonic plates floating on magma?](https://www.usgs.gov/faqs/are-tectonic-plates-floating-magma) 与 [USGS · The Interior of the Earth](https://pubs.usgs.gov/gip/interior/index.html)：地幔主要是固态岩石，但在地质时间尺度上可以流动；外核液态，内核固态。内外核效应由程序绘制，非现场影像。

## 地表贴图

原始影像来源：NASA Earth Observatory。动态日夜、色调、旋转、剖切与图形合成为本项目演绎。

- `assets/earth.jpg`：[Blue Marble: Next Generation](https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-topography-bathymetry/)，2004 年 8 月，5,400×2,700，[原始文件](https://assets.science.nasa.gov/content/dam/science/esd/eo/images/bmng/bmng-topography-bathymetry/august/world.topo.bathy.200408.3x5400x2700.jpg)。
- `assets/cloud.jpg`：[The Blue Marble](https://science.nasa.gov/earth/earth-observatory/the-blue-marble-true-color-global-imagery-at-1km-resolution/)，2002 年云层合成图，Reto Stöckli / NASA Earth Observatory，2,048×1,024，[原始文件](https://assets.science.nasa.gov/content/dam/science/esd/eo/content-feature/bluemarble/images/cloud_combined_2048.jpg)。
- `assets/night.jpg`：[Earth at Night / Black Marble](https://science.nasa.gov/earth/earth-observatory/earth-at-night/maps/)，2016 年夜光图，3,600×1,800，[原始文件](https://assets.science.nasa.gov/content/dam/science/esd/eo/images/imagerecords/144000/144898/BlackMarble_2016_01deg.jpg)。

使用 NASA 影像不表示 NASA 对本作品的认可、赞助或合作。[NASA 影像使用指南](https://www.nasa.gov/nasa-brand-center/images-and-media/)。

## 软件与声音

Three.js 0.160.1 以 MIT 许可证提供，见 `THREE-LICENSE.txt`，许可文本同时保留在离线网页中。浏览器字体采用设备自带字体，未分发字体文件。其余运行时开发依赖和版本见 `package-lock.json`；未捆绑浏览器和 FFmpeg 二进制。配乐《Four Shells》及操作音效全部由 `src/score.mjs` 合成，无外部采样或人声。
