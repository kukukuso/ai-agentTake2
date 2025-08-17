# AI 抖音弹幕游戏主持人

一个可运行的 AI 抖音弹幕游戏主持人项目，目标环境为 macOS（Apple Silicon / Intel 均可）。

- 核心模型：阿里云通义千问 Qwen（DashScope 在线 API）
- 弹幕采集：`douyin-barrage-grab`
- 语音合成：优先使用 Edge TTS（可按需扩展为 Qwen 直出语音）
- 播放：macOS `afplay`（建议系统输出设置为 BlackHole 多输出设备）

## 项目结构

```
.
├── barrage_listener.py        # 监听抖音直播弹幕/礼物（依赖 douyin-barrage-grab）
├── ai_core.py                 # 调用 Qwen API 生成文本；Edge TTS 合成语音
├── audio_player.py            # 播放音频（macOS + BlackHole）
├── main.py                    # 主流程：事件 -> AI 回复 -> 语音
├── simulator.py               # 模拟事件，便于本地调试
├── config.py                  # 系统提示词、礼物配置、声音风格
├── .env.example               # 环境变量示例（API Key、直播间 URL）
├── requirements.txt           # 依赖清单
└── README.md
```

## 安装与配置

1) 安装依赖

```bash
pip install -r requirements.txt
```

2) 配置环境变量

复制 `.env.example` 为 `.env`，根据注释填写：

- `DASHSCOPE_API_KEY` 或 `ALIYUN_API_KEY`：阿里云 DashScope API Key（两者任填其一）
- `DOUYIN_ROOM_URL`：抖音直播间 URL（如 `https://live.douyin.com/123456789`）
- `EDGE_TTS_VOICE`、`EDGE_TTS_RATE`：可选，Edge TTS 语音与语速

3) 配置 BlackHole（推荐）

- 下载并安装 BlackHole（2ch 版本）：`https://existential.audio/blackhole/`
- 打开「音频 MIDI 设置」，创建“多输出设备”，勾选“内建输出”和“BlackHole 2ch”（启用「漂移校正」）
- 在系统「声音」里，将输出设备切换到“多输出设备”

此后，`afplay` 播放的音频会同时走 BlackHole 与本地扬声器，便于 OBS/推流工具采集系统音频。

## 运行

- 本地调试（模拟弹幕/礼物）：

```bash
python main.py --source sim
```

- 连接抖音直播（需要已配置 `douyin-barrage-grab`）：

```bash
python main.py --source dy
```

> 首次建议使用 `--source sim` 验证完整链路（AI 回复 -> 语音 -> 播放）。

## 常见问题（FAQ）

- TTS 延迟或卡顿
  - Edge TTS 为在线服务，网络质量会影响时延。
  - 可在 `.env` 中调整 `EDGE_TTS_VOICE`，或在 `config.py` 中将 `PREFER_QWEN_TTS` 设为 `True` 后自行扩展直出语音能力。

- DashScope API 报错
  - 请检查 API Key 是否正确、是否有可用额度。
  - 终端可导出 `export DASHSCOPE_API_KEY=...` 临时验证。

- 音频无声或设备不对
  - 请确认 macOS 已将“多输出设备（含 BlackHole）”设为默认输出。
  - 若使用外放或耳机监听，可在“音频 MIDI 设置”中勾选对应设备。

- 抖音事件监听
  - 本项目使用 `douyin-barrage-grab`，其版本与 API 可能更新。如遇不兼容，请根据该库的 README 适配 `barrage_listener.py` 中的对接代码。

## 免责声明

- 请遵守抖音平台及相关服务的使用条款和社区规范。
- 不要输出涉政、涉黄、攻击性或其他违规内容。