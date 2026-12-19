# GeminiNanoBanana3 · 节点事实（文生图侧）

- 节点类：`GeminiNanoBanana3`（分类 `partner/image/Gemini`）
- 模板：`api_nano_banana_pro_3_t2i`（标题 `Nano Banana 3: Text to Image`）
- 输入（实测）：`prompt`、`resolution`（`1K/2K/4K/8K/custom` + `resolution.aspect_ratio` 或 `resolution.width/height`）、`background`（`auto/opaque/transparent`）、`thinking_level`（`MINIMAL/MEDIUM/HIGH`）、`seed`（模型忽略）、`response_modalities`（`IMAGE/IMAGE+TEXT`）、可选 `system_prompt`；`images` 自动扩展口可留空
- 鉴权隐藏键：`api_key_comfy_org` / `auth_token_comfy_org`；无凭据报 `Unauthorized`
- 计费与实测：云端按次；`1K` + `2:3` ≈20–27 s，输出 832×1248
