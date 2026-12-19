# GeminiNanoBanana3 · 节点事实（图像编辑侧）

- 节点类：`GeminiNanoBanana3`（分类 `partner/image/Gemini`）
- 模板：`api_nano_banana_pro_3_image_edit`（标题 `Nano Banana 3: Image Edit`）
- 输入：与文生图相同；差别是参考图接 `images.image_1..image_14`（`LoadImage` → 该输入）
- 官方模板链：`LoadImage` → `GeminiNanoBanana3` → `SaveImage`，另可接 `ImageCompare` 对比
- 计费与实测：云端按次；1536×2304 参考图上传后 ≈30–34 s，`1K` + `auto` 输出 832×1248；原构图保持，仅新增指定元素
