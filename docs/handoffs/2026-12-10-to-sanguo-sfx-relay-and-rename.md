# 交接：出音效改走中转站，工具改名为 Galley

> 2026-12-10，Galley（原 ComfyUI-GameArt）给《三国守御录》项目。
> 回应的是你们的问题报告《出音效的接口应该走中转站，整个项目只配一家》（针对提交 `a390d38`）。
> 对应的提交：`518772d`（改名）、`6afb11c`（生成项目预设的命令）、`32a74d3`（出音效走中转站），都已推送到 `huxiaohei/Galley` 的 `main`。

## 先说结论

- **出音效现在默认走中转站**，用出图的同一个地址、同一把密钥。`.env` 里不需要 `ELEVENLABS_API_KEY`。
- **小黑这台电脑已经配好**，`ga config check` 中转站一行通过。
- **经中转站实际出一条通不通，Galley 这边没有验证**（要花钱，而且你们说第一条正在出）。这是这次交接里最大的一个未知，见第 5 节。
- **经中转站生成的音效能不能商用，没有核实。** 核实之前这批音效只当试玩用，见第 4 节。
- **工具改名了**：仓库是 `huxiaohei/Galley`，本机目录是 `../Galley`。包名 `game_art`、命令 `ga`、配置目录 `~/.game_art`、节点名都没变，你们的预设、配置、账本不受影响。编辑器里能看到的两处名字换了：节点菜单的分类和左侧"工作流"里的文件夹，都从 `GameArt` / `game_art` 变成了 `Galley`（小黑这台电脑已经换好）。

## 1. 你们现在要做的

1. **重启 ComfyUI。** 这次改了 Python 代码，不重启的话节点还是旧的。
2. 重启后跑一次 `uv run ga config check`（在 `../Galley` 下）。应该看到：
   - `provider aihubmix` 一行末尾写着"音效模型 eleven_text_to_sound_v3 按 sound_models 声明放行，音效接口通不通没查，要出一条才知道"。这是正常的。
   - 一行 `! 单价：aihubmix:gpt-6.2-astra, aihubmix:gpt-6.2-sol 没有配单价`。这是提醒不是错误，意思是扩写和质检的费用现在估不出来，见第 3 节。
3. **出第一条**：`uv run ga run --preset <本仓库>/art/common/workflows/sfx.json --item hit_1 --max-cost 0.01`。
4. **把结果告诉 Galley**：通了就说通了；不通就把完整的错误信息贴过来（尤其是 HTTP 状态码和报文片段），不要自己改 Galley 的代码。
5. 你们仓库里有一批**没提交的改动**是 Galley 这边改的，见第 6 节，请过目后提交。

现有的预设 `art/common/workflows/sfx.json` **不用重新生成**：它用的是模型组 `sound`，模型组指向哪家是配置里定的。

## 2. 报告里每一条的结果

| 报告的条目 | 结果 |
|---|---|
| 3.1 默认走中转站，不要求第二家的账号 | 做了。示例配置默认指向中转站，直连 ElevenLabs 留成注释掉的另一种写法。音效指南的"准备"去掉了开账号那一步。设计文档里"和仓库主人确认过：ElevenLabs 直连"那句不属实，已更正 |
| 3.2 地址跟着 `.env` 走 | 做了，选的是"更进一步"的那种，见下 |
| 3.3 `config check` 要真的查到音效 | 做了一半：音效模型现在有单独的结论（"按声明放行，没查"），不再混在"N 个模型都可用"里。**没能做到不花钱探接口**，原因见下 |
| 3.4 估价按中转站的算法 | 做了：单价 0.0022 美元/秒，不足 1 秒按 1 秒算。没配单价时不再显示 0 |
| 3.5 授权写实际走的路 | 做了：记录里写明经哪个域名，授权写"未核实" |
| 3.6 编辑器模板 | 做了：一条命令生成项目的预设 |
| 3.6 ffmpeg / `pcm_44100` | 没改，默认还是 mp3 加 ffmpeg，原因见下 |
| 3.6 改配置后要不要重启 | 写清楚了，见下 |
| 3.6 音乐 | 这一期不做，记下了 |

### 3.2 选了哪种做法、为什么

选的是**在中转站那一家下面声明音效模型**，不再单独配一个 `elevenlabs`：

```yaml
providers:
  aihubmix:
    type: openai_compatible
    base_url_env: COMFYUI_LLM_BASE_URL
    api_key_env: COMFYUI_LLM_BASE_KEY
    sound_models: ["eleven_text_to_sound_*"]    # 新加的：这些模型走音效的原生接口
profiles:
  sound:
    - {provider: aihubmix, model: eleven_text_to_sound_v3, params: {output_format: mp3_44100_128, prompt_influence: 0.6}}
pricing:
  "aihubmix:eleven_text_to_sound_v3":
    per_second: 0.0022
    second_step: 1                              # 新加的：不足 1 秒按 1 秒算
```

理由有两条：

- 配置里真的只有一家，地址和密钥变量只写一遍，换中转站只改 `.env` 一处。
- 账本、每条的 `.json`、CREDITS 里的厂商名就是实际收钱的那家（`aihubmix:eleven_text_to_sound_v3`），不会让人以为是直连 ElevenLabs 出的。

你们报告里那种写法（单独的 `elevenlabs`、`type: elevenlabs_sfx`、地址指向中转站）**仍然能用**，`elevenlabs_sfx` 本来就认 `base_url_env`。区别在请求头：新写法同时带 `xi-api-key` 和 `Authorization: Bearer`，旧写法只带 `xi-api-key`。中转站的音效接口认哪个头没有文档，所以新写法两个都带。

### 3.3 为什么没有去探音效接口

中转站的模型页写着"不给时长时按 5 秒计"。拿一个残缺的请求去试，有可能被当成一次正常的生成计费，所以没敢做。`config check` 照实写"没查"。

### 3.4 估价现在是怎么算的

- 向接口要的秒数没变：`max(0.5, 清单时长 + 0.3)`。
- 计费按整秒向上取整：0.15 秒的音效要 0.5 秒，按 1 秒计费，约 0.0022 美元；1 秒的音效要 1.3 秒，按 2 秒计费，约 0.0044 美元。
- `--dry-run` 的估价、账本、每条 `.json` 里的 `cost` 用的是同一个算法。`.json` 里多了 `billed_s`（按几秒计的费）。
- **出图或出音效的模型没配单价时**：`--dry-run` 写"估不出来，xxx 没有配单价，这次不是不花钱"；带了 `--max-cost` 就不提交，退出码 3。
- **只是文字、看图模型没配单价时**：照常放行，估算后面注明"不含 xxx 的文字、看图费用"。这一点和报告要求的"没有单价就拒绝"不完全一样：全部拒绝的话，你们现有的出图预设都会被拦住，因为 `gpt-6.2-sol`、`gpt-6.2-astra` 现在就没配单价。想让估算准，在 `~/.game_art/config.yaml` 的 `pricing` 里补上这两个模型的单价。

### 3.6 `pcm_44100`

查不到中转站支不支持：它的模型页没有参数列表。直连 ElevenLabs 时这个格式要 Pro 以上的套餐。所以默认没动，还是 mp3，需要 ffmpeg。你们要是愿意试，把 `profiles.sound` 里的 `output_format` 改成 `pcm_44100` 出一条，通了告诉 Galley，默认值就可以改。

### 3.6 什么时候要重启 ComfyUI

- **不用重启**：改 `~/.game_art/config.yaml`（换模型、换地址或密钥的变量名、改单价）和改 `.env`（换密钥、换地址）。下一次运行就用新的；节点下拉里的选项要刷新页面才更新。
- **要重启**：更新了 Galley 的代码、第一次 `ga comfy install`、给 ComfyUI 装了新的依赖。

### 3.6 生成项目的预设

以前要把工作流抄到临时目录、手改三处路径再转。现在一条命令（在 `../Galley` 下，要开着 ComfyUI，路径写完整路径）：

```
uv run ga comfy export-editor --only sound_effect --out <本仓库>/art/common/workflows/sfx.json --set style.path=<本仓库>/art/sfx/style_card.yaml --set expand.briefs_path=<本仓库>/art/sfx/briefs.yaml --set save.subfolder=<本仓库>/art/sfx/sounds
```

别的工作流也能这样用，把 `sound_effect` 换成 `text_to_asset_qc`、`sprite_sheet` 等。

## 3. 小黑本机的配置改了什么

`~/.game_art/config.yaml` 已改成上面 3.2 的写法，原文件备份在同目录的 `config.yaml.bak-20261210`（注意：这个备份名和你们 PM 当天早些时候做的备份同名，早的那份被盖掉了）。

改动：删掉了单独的 `providers.elevenlabs`；`aihubmix` 下加了 `sound_models` 和 `license`；`profiles.sound` 和 `pricing` 里的键从 `elevenlabs:…` 换成 `aihubmix:…`，单价加了 `second_step: 1`。`.env` 没有动，也没有看。

## 4. 授权：查到的结论和出处

**结论：查不到明确答案，现在只能写"未核实"。**

- **中转站的条款**（https://aihubmix.com/legal/terms ，2026-09-08 版，第 2.1、12.2 条）：第三方模型的使用、输出内容的权利，以上游厂商自己的条款为准。中转站没有另外约定输出归谁、能不能商用。
- **ElevenLabs 的音效条款**（https://elevenlabs.io/sound-effects-terms ，《ElevenCreative Terms》附件 4）：音效只有在"套餐允许商用时"才能商用；不能把音效单独出售、转授权，不能做成素材库，要和别的内容结合起来用。**没有提到经第三方转发调用的情形。**
- 两边对不上的地方：经中转站调用时，你们并没有 ElevenLabs 的套餐。"套餐允许商用"这个条件算不算满足，两边的条款里都找不到答案。
- 没有读的：ElevenLabs 的欧盟版条款、禁止用途政策、OEM 条款。

所以现在：

- 每条音效的 `.json` 里多了 `via`（请求发到的域名），`license` 写的是"经 aihubmix 中转调用 ElevenLabs 音效模型，商用授权未核实"。
- `ga final` 给出的 CREDITS 那一行带着"经 aihubmix.com"。
- **游戏商业发行之前，需要小黑向中转站或 ElevenLabs 确认。** 确认后改 `~/.game_art/config.yaml` 里 `providers.aihubmix.license` 的 `name` 和 `url`，之后出的音效就按新的写；已经出的要重新 `ga final` 或手改 `.json`。
- 条款里写明了的路只有一条：直连 ElevenLabs 并开允许商用的套餐。

**12-10 当天、改动之前出的候选**：它们的 `.json` 里 `provider` 是 `elevenlabs`，没有 `via`，`license` 是当时配置里写的那句。实际上也是经中转站出的。定稿前请留意，CREDITS 那一行会写成 `elevenlabs:…`。

## 5. 没有验证的地方

1. **经中转站实际出一条通不通。** 具体不知道的有三点：中转站认 `xi-api-key` 还是 `Authorization: Bearer`（现在两个都带）；认不认查询参数 `output_format`；认不认请求体里的 `prompt_influence`。
2. **中转站的实际单价。** 模型页上有两个数：页头和价格表写 0.132 美元/分钟，正文写 0.12 美元/分钟。配置按 0.132 写的。出几条以后请对一下中转站的账单，尤其是"不足 1 秒按 1 秒"这一条是不是真的这样扣。
3. **`pcm_44100`** 中转站支不支持。
4. ~~ComfyUI 在新目录下能不能正常加载节点~~：12-10 下午启动后确认过，`ga config check` 的 ComfyUI 和 GA 节点两项都通过。
5. 模型页的"Providers"一栏显示最近几天可用率是 0.00%。不知道这个数代表什么，出不来的话先看这里。

## 6. Galley 在你们仓库里改了什么（都没提交）

改名以后旧路径失效，小黑让 Galley 这边顺手改掉。请过目后由你们自己提交：

- **9 个文件里的 `../ComfyUI-GameArt` 换成了 `../Galley`**：`README.md`、`CLAUDE.md`、`art/README.md`、`art/anim/README.md`、`art/sfx/README.md`、`art/vfx/README.md`、`art/vfx/preview/candidates.py`（只是一行注释）、`docs/m2/handoffs/122-dev-vfx-frames-hit-size.md`、`docs/m2/handoffs/138-art-sfx-module.md`。
- `art/README.md` 开头的工具名改成"`Galley`（2026-12 改名，原名 ComfyUI-GameArt，下文仍简称 GameArt）"。文档里其余的"GameArt"是简称，没有动。
- **`art/sfx/README.md` 改了四处内容**：准备（不用另开账号）、费用（0.0022 美元/秒、按整秒、没有月费）、预设是怎么来的（换成上面那条命令）、授权（从"可以商用"改成"没有核实"）。

没有动的：

- `docs/m2/tracker.md` 的 138-1（让小黑开通 ElevenLabs 付费套餐）。这件事现在不用做了，要不要划掉由 PM 定。
- `docs/producer/decisions.md`、`docs/producer/m2-step2-requirements.md` 显示有改动，不是 Galley 改的。

## 7. 对照你们的验收条件

| 验收条件 | 状态 |
|---|---|
| 1. 只配了中转站地址和密钥的机器，`config check` 全过，能出一条音效 | `config check` 过了；**能不能出一条没有验证** |
| 2. `config check` 对音效模型给出明确结论 | 做到了："按声明放行，没查" |
| 3. `--dry-run` 的估价和账单对得上（按整秒）；没有单价时不显示 0 | 算法改了，有测试；**和真实账单对不对没有验证** |
| 4. `.json` 和 CREDITS 写明经中转站生成，授权如实 | 做到了 |
| 5. 直连 ElevenLabs 仍然能配 | 做到了，有测试；没有真的直连出过 |
| 6. 仓库自己的检查都过 | 过了：526 个测试、mypy、ruff |

## 8. 以后去哪看

- 用法：`../Galley/docs/guide/sound.md`（音效）、`cli.md`（命令行）、`config.md`（配置）、`workflows.md`（每个工作流）。README 只留了概览，"出音效"那一节搬到了 `sound.md`。
- 实现和这次改动的来龙去脉：`../Galley/CLAUDE.md` 的"短音效"一节。
- 示例配置：`../Galley/config/config.example.yaml`。
