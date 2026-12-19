---
name: nano-banana-3-text-to-image
description: 文生图（Nano Banana 3 · ComfyUI 云端 partner 节点 GeminiNanoBanana3）：给文字 prompt 出静态图，强项是画面内清晰文字排版（海报/招牌/包装）、复杂场景构图、透明底 PNG；本机零权重、按次计费，无头调用要 ComfyUI 账号 API Key（仓库约定 work/comfy_api_key）。脚本 nb3_gen.py 负责参数校验、携带凭据提交、轮询 /history、下载并留档（key 不入档）。触发词：Nano Banana 3 文生图、nano_banana_pro_3_t2i、GeminiNanoBanana3、带文字海报、透明底图。
whenToUse: 当用户要「从文字生成一张新图」，并想用 Nano Banana 3（云端模型、画内文字好、不用装权重）时使用。要基于已有图改图用 nano-banana-3-image-edit；要本机免费批量出图用 text-to-image-comfyui；要 ByteDance Seedream 云端出图用 seedream-text-to-image。
---

# Nano Banana 3 · 文生图（云端 partner 节点）

**功能**：文字 prompt → 图片文件。
**引擎**：ComfyUI 的 `GeminiNanoBanana3`（模板 `api_nano_banana_pro_3_t2i`，模型在 Google 云端，本机零权重、按次计费）。

- 默认服务器：`http://192.168.3.5:18000`（`--server` 或 `$COMFYUI_SERVER` 覆盖）
- 脚本：`scripts/nb3_gen.py`；引擎：`scripts/nb3_core.py`（与图像编辑技能共用）
- 自检：`scripts/test_skill.py`（离线 17 项）
- 节点事实与实测：`references/node-info.md`

## 何时用 / 何时不用

| 需求 | 用哪个 |
|---|---|
| 文字 → 新图；要画内文字（标题/招牌/包装）、复杂场景、透明底 | **本技能** |
| 已有图 → 保主体/姿态只改一处、多图参考 | `nano-banana-3-image-edit` |
| 本机权重、免费、可无限重跑 | `text-to-image-comfyui` |
| ByteDance Seedream 云端 | `seedream-text-to-image` |

## 凭据

读取顺序：`--api-key` > `--api-key-file` > `$COMFYUI_API_KEY_FILE` > 仓库 `work/comfy_api_key` > `$COMFYUI_API_KEY` / `$COMFY_API_KEY` > `--auth-token`。
没有凭据时执行阶段会报 `Unauthorized: Please login first to use this node.`；凭据只进请求体，**不写留档**。

## 前置检查（免费）

```bash
cd .agents/skills/nano-banana-3-text-to-image
python3 scripts/nb3_gen.py --check     # 探活 + 节点在位 + schema 对账 + 凭据
python3 scripts/test_skill.py          # 离线自检
```

## 执行

```bash
# 竖版带文字海报
python3 scripts/nb3_gen.py --prompt 'A premium vertical poster ... lettering "BOTANICAL"' \
  --resolution 1K --aspect 2:3 --prefix nb3-poster --out-dir out/

# 先看逐字 API 图（不提交、不花钱）
python3 scripts/nb3_gen.py --prompt "..." --dry-run

# 自定义尺寸
python3 scripts/nb3_gen.py --prompt "..." --resolution custom --width 1536 --height 2304 --out-dir out/
```

## 参数

| 参数 | 取值 / 默认 | 说明 |
|---|---|---|
| `--prompt` / `--prompt-file` | 文本 | 生图描述 |
| `--resolution` | `1K` / `2K` / `4K` / `8K` / `custom` | 1K–8K 配 `--aspect`；custom 配 `--width --height`（512–5632，步长 32） |
| `--aspect` | `auto` 及 15 个比例 | 宽高比上限 8:1 |
| `--background` | `auto` / `opaque` / `transparent` | transparent 返回带 alpha 的 PNG |
| `--thinking` | `MINIMAL` / `MEDIUM` / `HIGH` | 越高越慢越细 |
| `--seed` | 默认 42 | ⚠️ 模型忽略 seed，只用于同参数强制重跑 |
| `--modalities` | `IMAGE` / `IMAGE+TEXT` | 要附带文字时选后者 |
| `--prefix` / `--out-dir` | `nano-banana-3-t2i` / `out` | 输出自动写 `.api.json` 与 `requests.jsonl` |
| `--dry-run` / `--check` / `--no-record` | — | 不提交 / 只探活 / 不留档 |

退出码：`0` 成功 ｜ `1` 无图 ｜ `2` 服务器不可达 ｜ `3` 无节点或 schema 漂移 ｜ `4` 未鉴权 ｜ `5` 请求被拒 ｜ `6` 节点执行失败 ｜ `7` 超时 ｜ `8` 参数错误。

## 实测（2026-08）

- `status: success`，约 20–27 s；`1K` + `2:3` 输出 832×1248，画面文字 "BOTANICAL" / "METAMORPHOSIS" 拼写正确。
- 产物留在本地 `work/verify-nano-banana-3/`（不入库）。
