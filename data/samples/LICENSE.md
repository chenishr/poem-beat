# TR-505 鼓机采样 · 许可说明

本目录下的 `.wav` 采样取自 Roland TR-505 鼓机的单发采样（one-shot），
经 **oramics/sampled** 开源采样集分发：

- 来源：https://oramics.github.io/sampled/DM/TR-505/
- 原始出处：http://www.progsounds.com/downloads/progsounds-roland-tr-505-samples-pack
- **许可：Public Domain（公有领域）**——可自由使用、修改与再分发，无需署名，不设任何限制
- 转存日期：2026-12-26

本项目的音频引擎在页面启动时尝试加载这些采样（优先使用真实鼓组音色）；
加载失败（如 `file://` 直接打开或网络受限）时自动回退为内置的 Web Audio
合成音色，功能不受影响。

| 文件 | 用途 |
| :-- | :-- |
| `kick.wav` | 底鼓（四拍跺步律动、句首强起） |
| `snare.wav` | 军鼓（2/4 拍锚定、顿点 ghost 音） |
| `clap.wav` | 拍手（军鼓叠层、句首重音） |
| `hihat-closed.wav` | 闭合踩镲（八分/十六分律动） |
| `hihat-open.wav` | 开放踩镲（句尾换气口） |
| `crash.wav` | 碎镲（倒计时“开始！”落点） |
