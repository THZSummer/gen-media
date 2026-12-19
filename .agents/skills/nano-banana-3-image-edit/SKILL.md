---
name: nano-banana-3-image-edit
description: 图像编辑（Nano Banana 3 · ComfyUI 云端 partner 节点 GeminiNanoBanana3）：给参考图（最多 14 张）加一句编辑指令，**保住原图主体/姿态/构图**只改指定元素（加/减道具、换背景材质、加隐藏涂鸦）；本机零权重、按次计费，无头调用要 ComfyUI 账号 API Key（仓库约定 work/comfy_api_key）。脚本 nb3_edit.py 负责参考图上传 /upload/image、携带凭据提交、轮询 /history、下载并留档（key 不入档）。触发词：Nano Banana 3 图像编辑、nano_banana_pro_3_image_edit、保主体改图、多图参考、局部改图。
whenToUse: 当用户已有图片、要「只改一处 / 保姿态保构图 / 多图参考 / 连续多步编辑」，并想用 Nano Banana 3 云端节点时使用。要从文字生成新图用 nano-banana-3-text-to-image；要 Seedream 改图用 seedream-image-edit；要本机 ControlNet 用 image-edit-comfyui。
---

# Nano Banana 3 · 图像编辑（云端 partner 节点）

**功能**：参考图（1–14 张）+ 编辑指令 → 改后的图片。
**引擎**：ComfyUI 的 `GeminiNanoBanana3`（模板 `api_nano_banana_pro_3_image_edit`，模型在 Google 云端，本机零权重、按次计费）。

- 默认服务器：`http://192.168.3.5:18000`（`--server` 或 `$COMFYUI_SERVER` 覆盖）
- 脚本：`scripts/nb3_edit.py`；共享引擎：`scripts/_shared.py` → 兄弟技能 `nano-banana-3-text-to-image/scripts/nb3_core.py`
- 自检：`scripts/test_skill.py`（离线 14 项）
- 节点事实与实测：`references/node-info.md`

## 何时用 / 何时不用

| 需求 | 用哪个 |
|---|---|
| 保原图主体/姿态，只加/改一处；多图参考；分阶段连续改 | **本技能**（`--image` + 指令） |
| 从零文字生图 | `nano-banana-3-text-to-image` |
| 本机 ControlNet 按结构出图 | `image-edit-comfyui` |
| ByteDance Seedream 云端改图（底图 + RGBA 标注） | `seedream-image-edit` |

## 凭据

读取顺序：`--api-key` > `--api-key-file` > `$COMFYUI_API_KEY_FILE` > 仓库 `work/comfy_api_key` > `$COMFYUI_API_KEY` / `$COMFY_API_KEY` > `--auth-token`。
没有凭据会报 `Unauthorized: Please login first to use this node.`；凭据只进请求体，**不写留档**。

## 前置检查（免费）

```bash
cd .agents/skills/nano-banana-3-image-edit
python3 scripts/nb3_edit.py --check
python3 scripts/test_skill.py
```

## 执行

```bash
# 单图编辑：保留原图，只加一个元素
python3 scripts/nb3_edit.py --image base.png \
  --prompt "Keep the photo unchanged. Add one small glowing blue butterfly near her hand. No other edits." \
  --resolution 1K --aspect auto --prefix nb3-edit --out-dir out/

# 多图参考（按顺序接 image_1..N，最多 14 张）
python3 scripts/nb3_edit.py --image scene.png --image character.png \
  --prompt "Keep the scene unchanged. Place the character from image 2 into image 1, matching the light." \
  --out-dir out/

# 先看逐字 API 图（不上传、不提交、不花钱）
python3 scripts/nb3_edit.py --image base.png --prompt "..." --dry-run
```

## 参数

| 参数 | 取值 / 默认 | 说明 |
|---|---|---|
| `--image` | 可重复（1–14 张） | 必填；主图放第一张，接 `images.image_1..N` |
| `--prompt` / `--prompt-file` | 文本 | 编辑指令；建议开头 `Keep the photo unchanged / Keep everything else unchanged` |
| `--resolution` | `1K`（默认）/`2K`/`4K`/`8K`/`custom` | 2K+ 有输入图时默认跟随第一张图宽高比 |
| `--aspect` | `auto` 及 15 个比例 | 1K–8K 生效 |
| `--background` | `auto`/`opaque`/`transparent` | transparent 返回带 alpha 的 PNG |
| `--thinking` | `MINIMAL`/`MEDIUM`/`HIGH` | 越高越慢越细 |
| `--seed` | 默认 42 | ⚠️ 模型忽略 seed |
| `--modalities` | `IMAGE` / `IMAGE+TEXT` | 要附带文字时选后者 |
| `--prefix` / `--out-dir` | `nano-banana-3-edit` / `out` | 自动写 `.api.json` 与 `requests.jsonl` |
| `--dry-run` / `--check` / `--no-record` | — | 不上传 / 只探活 / 不留档 |

退出码：`0` 成功 ｜ `1` 无图 ｜ `2` 服务器不可达 ｜ `3` 无节点或 schema 漂移 ｜ `4` 未鉴权 ｜ `5` 请求被拒 ｜ `6` 节点执行失败 ｜ `7` 超时 ｜ `8` 参数错误。

## 陷阱

- 多步连续改：把上一步输出当成下一步的 `--image`（官方模板提示：第二阶段改的是第一阶段的结果）。
- 每次只改一处；十处改动塞一句容易顺带改脸/改构图。
- 编辑前后可用 `image-tools` 做像素比对，确认改动确实落在目标区域。

## 实测（2026-08）

- `status: success`，约 30–34 s；原图人物/姿态/构图保持不变，手边只新增指定蓝蝴蝶；上传 `/upload/image` 正常。
- 产物留在本地 `work/verify-nano-banana-3/`（不入库）。
