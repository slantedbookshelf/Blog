# 《A WORLD BETWEEN PAGES》制作与验收记录

[本地完整版](final/film.mp4) · [15 秒预告](final/teaser.mp4) · [封面](final/poster.webp) · [中文字幕](final/zh-CN.vtt) · [旁白干声](audio/voiceover.wav) · [成片抽帧](contact-sheet.jpg)

## 影片

深绿封面上的四角金星是片头到片尾的识别点。书页的折线在逆光里延伸成峡谷，峡谷再退回创作者手边的一张照片。照片和笔记离开桌面，在空中拼回最初的倾斜书架。合书时星形压印再次出现，随后移到品牌名上方。

制作采用会话内置 ImageGen、分层动画和三维投影合成。检查过当前可用工具和本地 ComfyUI 环境，未找到已授权且可用的图生视频端点或就绪的本地视频模型。内置图像工具未返回底层模型版本。没有调用计费 API、上传私人素材或使用第三方音乐。

- [视觉手册](visual-bible.md) 包含六格参考及四格卡面纹理。共生成 14 个 PNG 文件，包括两张参考图集、八张主关键帧和四张去除前景的背景底图。图像实际像素为 1672 × 941，合成时适配 1920 × 1080。
- [分镜表](storyboard.md) 标明镜头、灯光、剪辑点及声音动作。[提示词](video-prompts.md) 和 [原始指令](scripts/prompts.json) 可用于重新生成。
- [动画程序](scripts/render.py) 在本地逐帧绘制。手和书用手工标注的遮罩分离，纸页按弧长分条，模拟卷曲、透光和前端滞后。照片经过透视投影，按各自的飞行路径收拢成四层书架。近景快速运动使用子帧采样。开场与结尾字标由程序合成。
- [旁白](audio/voice-notes.md) 使用 Kokoro-82M v1.1-zh 本地合成，语气和中英文发音由分句入点、音素和音色组合控制。[配乐与拟音](sound-design.md) 来自本地原创合成。混音中旁白居中，音乐减 2 dB，拟音加 1 dB。最终网站音轨测得 −17.0 LUFS、6.3 LU 响度范围和 −2.2 dBTP。
- [后期程序](scripts/finish.py) 调用 FFmpeg 7.1，按 6、7、7、8、8、8、8、8 秒拼接。纸页进入峡谷和照片归位已在动画阶段处理。输出使用轻微统一调色、H.264 High、YUV 4∶2∶0、BT.709、AAC 和 MP4 faststart。

**画面限制**　这是基于静帧的动画合成版。抽书和移照片时，手与所持物体一同移动，手指没有独立抓放。第三镜从已经摊开的书开始。桌面由俯拍逐渐倾斜，未完整还原 45° 机位；卡片以分块拼合的方式形成书架。快速翻页和遮罩边缘仍能看到合成感。想进一步接近连续摄影，可优先重拍或生成 02、03、05 的动态原片。当前成片可直接播放，不需要补交素材。

## 文件与规格

| 文件 | 技术规格 | 用途 |
| --- | --- | --- |
| [final/film.mp4](final/film.mp4) | 60.000 秒，1440 帧，1080p24，45.11 MB | 独立播放，含可选中文 mov_text 轨 |
| [网站正片](../../public/brand-film/film.mp4) | 60.000 秒，1080p24，23.63 MB | 点击后加载，外置 WebVTT |
| [预告 WebM](final/teaser.webm) / [MP4](final/teaser.mp4) | 15.000 秒，360 帧，960 × 540，24 fps，1.56 / 1.65 MB | VP9 / H.264，均无音轨 |
| [poster.webp](final/poster.webp) | 1920 × 1080，189 KB | 静态回退及播放器封面 |
| [字幕](audio/zh-CN.vtt) / [原文](voiceover.zh-CN.txt) | 十句，最后一句止于 58.617 秒 | 与干声同一时间轴 |
| [干声](audio/voiceover.wav) / [配乐](audio/score.wav) / [拟音](audio/foley.wav) / [混音](audio/mix.wav) | 48 kHz PCM，均为 60 秒 | 单声道干声，立体声伴奏、拟音和混音 |

[资产清单](asset-manifest.json) 包含时长、文件大小、校验值、逐镜路径和相邻帧亮度差最大的时间点。目录中的 raw/01.mp4 至 raw/08.mp4 是逐镜合成文件。raw/loop.mp4 和 raw/master.mp4 是编码中间件。raw、final 内的重复导出和模型缓存已在本目录的忽略规则中排除，保留在本机。对外发布只需要 public/brand-film/ 内五个文件和首页代码。若仅从源码还原，运行下面的程序可重建本地输出。

## 首页与部署

分析基于[现有博客](https://slantedbookshelf.github.io/Blog/) 和本地源码。项目安装 Astro 5.18.2。入口 [index.astro](../../src/pages/index.astro) 在内容主栏插入 [BrandFilm.astro](../../src/components/BrandFilm.astro)，上方相片卡组、指标、侧栏和全局布局保留。首页用原有 withBase() 处理静态资源。未修改站点依赖、全局主题、astro.config.mjs 或工作流。

- 本地默认部署根为 /。GitHub Actions 从仓库名生成 BASE_PATH，从所有者生成 SITE_URL。用指定域名和 /Blog 模拟生产构建，dist/index.html 内所有影片资源均为 /Blog/brand-film/ 前缀，构建副本与源文件逐字节相同。
- 预告进入视口才设置源。离开视口、切换到后台或打开正片时暂停。用户可手动暂停。系统要求减少动态时只展示静态图。正片和字幕在点击后设置地址，关闭对话框即卸载。
- 当前 origin 为 `github.com/jiasuxie92-jpg/Blog`，与目标域名对应的所有者不同。远端及工作流未改动。部署前应确认目标仓库归属，本文记录的是本地验证，未提交、推送或发布。

## 验收证据

完整解码两版正片、两种预告，核对帧数、时长、色度格式、音轨、字幕以及 faststart。抽看八镜及关键转场。最大帧差出现在 13、6、52、10.67 秒的剪辑点，随后是从峡谷退出照片的运镜区间。未见额外黑帧或明显异常闪烁。该检查不能排除所有逐帧瑕疵。

项目 `npm run build` 通过，202 页。Astro 检查 77 个文件，0 错误、0 警告、1 条原有的 siteEffects.ts 未使用变量提示。Vite 另有大文件提示，包括约 2.69 MB 的 editor 脚本。影片组件不引入新的前端依赖。

[Chrome](review/chrome.json) 与 [Edge](review/edge.json) 通过桌面、手机模拟、减少动态与断流四组测试。已检查预告暂停和恢复、WebM 加载失败转 MP4、全片点击前无请求、播放和字幕、键盘 Enter 与 Escape、焦点归还、海报回退和照片卡组展开拖动。[补充检查](review/viewport-report.json) 覆盖 320、360、390、600、768、844、1024、1440 像素宽度，验证浅色主题、减少动态、实际点击位置和重复打开。未实测 Safari、Firefox、真实移动设备和公网弱网，性能数据只反映资源大小与加载时机。

另在 360 × 800 触摸模拟中等待预告跨过循环点，打开并关闭聊天浮窗，点按影片播放图标，跳转到全部十个字幕时间段，核对十条不同的字幕并等待正片正常结束。测试后已关闭本地预览服务，以免占用构建目录。

[桌面首页](review/home-desktop.png) · [手机首页](review/home-mobile.png) · [桌面播放器](review/player-desktop.png) · [手机播放器](review/player-mobile.png)

## 在项目根目录复现

本机使用 Windows、Python 3.13、NumPy 2.4、SciPy 1.18、OpenCV 5、Pillow 11.3、imageio-ffmpeg 0.6。渲染字模取自 Windows Fonts 下的 BASKVILL.TTF、GARAIT.TTF、segoeui.ttf。恢复旁白需另按 [配音说明](audio/voice-notes.md) 准备 ONNX 文件和运行时。已有音频时可从 render.py 开始，网站构建本身不需要 Python。

```powershell
python -X utf8 docs/brand-film/scripts/score.py
python -X utf8 docs/brand-film/scripts/voice.py
python -X utf8 docs/brand-film/scripts/render.py
python -X utf8 docs/brand-film/scripts/finish.py
python -X utf8 docs/brand-film/scripts/verify.py
$env:BASE_PATH = '/Blog'
$env:SITE_URL = 'https://slantedbookshelf.github.io'
npm.cmd run build
npm.cmd run preview -- --host 127.0.0.1 --port 4379
```

在另一个终端执行 `python -X utf8 docs/brand-film/scripts/test_home.py http://127.0.0.1:4379/Blog/`。需要 Playwright Python 和已安装的 Chrome，也可传入 `--chrome` 指定浏览器。Windows 下重建前先停止占用 dist 媒体的预览服务。

单镜试渲染可执行 `python docs/brand-film/scripts/render.py --preview 3 4`。移除 --preview 会覆盖指定镜头。替换外部拍摄的镜头时，先备份原文件，按相同帧数和编码参数准备 raw/NN.mp4，保留原有转场和字幕时点，再运行 finish.py 和 verify.py。如果修改镜头长度或剪辑顺序，请同时更新预告的取帧区间。
