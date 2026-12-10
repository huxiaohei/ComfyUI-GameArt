# 出音效

游戏里出手、命中这类 0.1–4 秒的短音效，用 `sound_effect` 工作流，过程和出图一样：选一条 → 运行 → 看质检 → 修 → 定稿。不做音乐、人声和能无缝循环的长段。

**准备（只做一次）**

1. 开通 [ElevenLabs](https://elevenlabs.io) 的**付费套餐**（免费套餐不能商用），把密钥写进 `~/.game_art/.env`：`ELEVENLABS_API_KEY=…`。
2. 配置里加上 `providers.elevenlabs`、模型组 `sound` 和单价，照抄 `config/config.example.yaml` 里那几段。
3. 装 ffmpeg（`brew install ffmpeg`），接口给的 mp3 要靠它解码。从 Dock 启动的 ComfyUI 找不到它时，在配置里写 `ffmpeg: /opt/homebrew/bin/ffmpeg`。
4. 运行 `uv run ga config check`，再重启 ComfyUI。

**在编辑器里**：打开 `sound_effect`，节点依次是 风格卡 → 提示词扩写 → 出音效 → 本机处理 → 保存音效，另接一个「预览音频」可以直接试听。

1. 「提示词扩写」的 `briefs_path` 填清单（格式见 `examples/sfx/briefs.yaml`：每条写 `id`、`brief`、`duration`），点 `item` 选一条，描述和时长都会填好。风格卡写整体的音色要求，见 `examples/sfx/style_card.yaml`。
2. 运行。「本机处理」和「保存音效」上会显示波形加频谱的图：上半是波形（红线是 −1 dB，蓝线是清单写的时长），下半是频谱，底部是时长、开头空当、峰值、响度，不合格的项用红字写出来。
3. **修**：在「本机处理」上改 `trim_start_ms`（截掉开头多少毫秒）、`length`（截到多少秒）、`gain_db`（音量）、`pitch`（变调），再点「保存音效」上的「按处理参数重做这条」。只在本机重算刚保存的那一条，不重新出音效、不花钱，结果存成下一个编号。
4. **定稿**：点「保存为定稿」，存成 `<id>.wav` 和 `<id>.json`，并给出一行可以贴进游戏 `audio/CREDITS.md` 的文字（已复制到剪贴板）。

**在命令行里**：把编辑器里填好的工作流另存进游戏项目当预设，然后：

```bash
ga run --preset <项目>/sfx.json --item hit_1 [--dry-run] [--max-cost 0.01]   # 出一条（要开着 ComfyUI）
ga regen <候选.wav> --note "更闷一点"                                       # 带意见重出，花钱
ga fix   <候选.wav> --length 0.12 --gain -3                                 # 本机修：--start --length --gain --pitch --fade-in --fade-out
ga qc    <候选.wav>                                                         # 本机重新量指标、重画波形频谱图
ga final <候选.wav>                                                         # 定稿，输出 CREDITS 那一行
ga compare <候选1.wav> <候选2.wav>                                          # 几条的波形频谱图拼成一张对照
```

`fix`、`qc`、`final`、`compare` 不花钱，也不用开 ComfyUI。

**每条候选有四个文件**：`<id>_00001.wav`（单声道、44.1 kHz、16 位，游戏里用它）、`.src.wav`（接口给的原始声音；修都从它重新算，改几次都不会越改越差）、`.json`（描述、提示词、模型、参数、处理了什么、质检结果、估算费用、授权）、`.preview.png`（波形频谱图）。

**出完自动做的处理**：去掉头尾低于 −50 dB 的静音；截到清单写的时长（在前后 0.05 秒里找最安静的地方截）；淡入 2 毫秒、淡出 8 毫秒；响度调到 −16，峰值不超过 −1 dB。这些数都是「本机处理」节点上的参数。**质检不合格的条件**：和清单时长差超过 0.1 秒、开头空当超过 5 毫秒、峰值超上限、有削波。前 0.1 秒占了多少能量只记录、不判，用来看够不够干脆。

**费用**：按向模型要的秒数算，约 0.002 美元/秒。模型最短只能出 0.5 秒，所以实际要的是 max(0.5, 清单时长 + 0.3) 秒：0.15 秒的音效一条约 0.001 美元，另加一次扩写的文字费用。另有 ElevenLabs 的月费。

**授权**：ElevenLabs 付费套餐生成的音效可以用在商业发行的游戏里，不要求署名，但不能把音效单独转卖或做成素材包。条款是《ElevenCreative Terms》附件 4（Sound Effects），https://elevenlabs.io/sound-effects-terms，每条的 `.json` 里都记着。

**要知道的**：响度是"短片段近似 LUFS"（0.15 秒的声音没法按标准测），只用来让几条音效彼此对齐，不能和别的软件测出的数直接比。好不好听程序判断不了，要有人听。

[← 回到 README](../../README.md)
