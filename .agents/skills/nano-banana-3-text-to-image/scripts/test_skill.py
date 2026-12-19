#!/usr/bin/env python3
"""nano-banana-3-text-to-image 离线自检（不联网、不花钱）。"""
import importlib.util, os, sys, tempfile
from pathlib import Path
from types import SimpleNamespace
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("nb3c", HERE / "nb3_core.py")
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
passed = failed = 0
def ok(name, cond):
    global passed, failed
    if cond: passed += 1; print(f"  ✅ {name}")
    else: failed += 1; print(f"  ❌ {name}")
def args(**kw):
    base = dict(prompt="a red fox", prompt_file=None, resolution="1K", aspect="auto",
                width=None, height=None, background="auto", thinking="MEDIUM", seed=42,
                modalities="IMAGE", system_prompt=None, prefix="nb3-t2i-test",
                api_key=None, api_key_file=None, auth_token=None)
    base.update(kw); return SimpleNamespace(**base)
g = C.build_graph(args())
ok("节点为 GeminiNanoBanana3", g["7"]["class_type"] == "GeminiNanoBanana3")
ok("t2i 无 images.* 输入", all(not k.startswith("images.") for k in g["7"]["inputs"]))
ok("默认 1K + auto", g["7"]["inputs"]["resolution"] == "1K" and g["7"]["inputs"]["resolution.aspect_ratio"] == "auto")
ok("SaveImage 接节点 7", g["4"]["inputs"]["images"] == ["7", 0])
gc = C.build_graph(args(resolution="custom", width=1536, height=2304))
ok("custom 写 width/height", gc["7"]["inputs"]["resolution.width"] == 1536 and gc["7"]["inputs"]["resolution.height"] == 2304)
ok("custom 不写 aspect_ratio", "resolution.aspect_ratio" not in gc["7"]["inputs"])
ok("schema 标准无漂移", C.check_schema({C.NODE_CLASS: {"input": {"required": {k: {} for k in ("prompt","resolution","background","thinking_level","seed","response_modalities")}, "optional": {"system_prompt": {}}}}}) == [])
ok("缺参数报漂移", len(C.check_schema({C.NODE_CLASS: {"input": {"required": {}, "optional": {}}}})) >= 6)
with tempfile.TemporaryDirectory() as td:
    f = Path(td)/"k"; f.write_text("key-from-file\n")
    c, ch, _ = C.resolve_credential(args(api_key_file=str(f)))
    ok("--api-key-file 读取", c == "key-from-file" and ch == "api_key")
    orig = (C.REPO_KEY_FILE, os.environ.get("COMFYUI_API_KEY"), os.environ.get("COMFY_API_KEY"), os.environ.get("COMFYUI_API_KEY_FILE"))
    C.REPO_KEY_FILE = Path(td)/"missing"; os.environ.pop("COMFYUI_API_KEY", None); os.environ.pop("COMFY_API_KEY", None); os.environ.pop("COMFYUI_API_KEY_FILE", None)
    ok("无凭据返回 None", C.resolve_credential(args())[0] is None)
    os.environ["COMFYUI_API_KEY"] = "env-key"
    ok("--api-key 优先", C.resolve_credential(args(api_key="arg-key"))[0] == "arg-key")
    ok("环境变量兜底", C.resolve_credential(args())[0] == "env-key")
    C.REPO_KEY_FILE = orig[0]
    if orig[1] is not None: os.environ["COMFYUI_API_KEY"] = orig[1]
for bad, name in [(args(prompt=""), "空 prompt 被拒"), (args(resolution="9K"), "非法 resolution 被拒"),
                  (args(resolution="custom"), "custom 缺宽高被拒"), (args(background="red"), "非法 background 被拒"),
                  (args(thinking="ULTRA"), "非法 thinking 被拒")]:
    try: C.build_graph(bad); ok(name, False)
    except C.BadParam: ok(name, True)
print(f"\n{passed}/{passed+failed} passed")
sys.exit(0 if failed == 0 else 1)
