# 旁白录制单

《A WORLD BETWEEN PAGES》采用普通话女声。前两句之间给书脊摩擦声留出空间，第三场两句话紧接，进入纸张世界后再放慢。第六、七场之间保留约五秒的旁白空白，让音乐和纸声接过叙事。片尾中文和英文使用同一组声线。

## 交付

- [原稿](../voiceover.zh-CN.txt) 保留十段原文。英文品牌名连写，发音时拆为 Slanted 和 Bookshelf。
- [旁白干声](voiceover.wav) 为本地神经网络合成，未使用真人录音。单声道、48 kHz、16 位整数 PCM、2,880,000 个采样点，共 60 秒。保留场间静音，按时间零点对齐。整轨 RMS 为 −23.43 dBFS，采样峰值为 −3.00 dBFS。没有叠加混响、背景音乐或拟音。
- [字幕](zh-CN.vtt) 逐句匹配合成结果，起点提前 70 毫秒，终点最多延后 250 毫秒。末句保留用户指定的英文标语。已分段试听中英文发音、句间停顿和片尾收音。

## 声源与复现

[Kokoro-82M v1.1-zh 模型卡](https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh) 标注 Apache-2.0。以 ONNX Runtime 在本机 CPU 推理，使用 40% zf_094、35% zf_027 和 25% af_sol 的风格向量。台词没有发送给在线语音服务。试听后手写了整段音素，标注“生长”“重新”“好奇心”等读音。为使音色略低，24 kHz 源音频以 100/49 的倍率重采样并按 48 kHz 播放，约降低 35 音分。

本次环境为 Python 3.13、onnxruntime 1.26.0、numpy 2.4.4 和 scipy 1.18.0。首次复现时，将以下文件放到 `docs/brand-film/.voice/`。该目录仅作本地缓存，未随网站发布。

1. [kokoro-v1.1-zh.onnx](https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/kokoro-v1.1-zh.onnx)
2. [voices-v1.1-zh.bin](https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/voices-v1.1-zh.bin)
3. [config.json](https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh/raw/main/config.json)

从项目根目录运行 `python -X utf8 docs/brand-film/scripts/voice.py`。脚本核对文件的 SHA-256，再离线重建 WAV 和 VTT。模型推理可能产生细微差异。修改文案时，同步修改 [脚本](../scripts/voice.py) 中的音素和入点，重新试听并同步更新网站字幕和成片。
