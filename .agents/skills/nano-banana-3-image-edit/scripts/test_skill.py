#!/usr/bin/env python3
"""nano-banana-3-image-edit 离线自检（不联网、不花钱）。"""
import importlib.util, sys
from pathlib import Path
from types import SimpleNamespace
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import _shared; _shared.ensure()
import nb3_core as C
spec = importlib.util.spec_from_file_location("nb3_edit", HERE / "nb3_edit.py")
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
passed = failed = 0
def ok(name, cond):
    global passed, failed
    if cond: passed += 1; print(f"  ✅ {name}")
    else: failed += 1; print(f"  ❌ {name}")
def args(**kw):
    base = dict(prompt="Keep the photo unchanged. Add a butterfly.", prompt_file=None, resolution="1K",
                aspect="auto", width=None, height=None, background="auto", thinking="MEDIUM", seed=42,
                modalities="IMAGE", system_prompt=None, prefix="nb3-edit-test")
    base.update(kw); return SimpleNamespace(**base)
g = E.build_edit_graph(args(), ["base.png"])
ok("节点为 GeminiNanoBanana3", g["7"]["class_type"] == "GeminiNanoBanana3")
ok("接 images.image_1", g["7"]["inputs"]["images.image_1"] == ["101", 0])
ok("有 LoadImage base.png", g["101"]["inputs"]["image"] == "base.png")
ok("默认 aspect auto", g["7"]["inputs"]["resolution.aspect_ratio"] == "auto")
g2 = E.build_edit_graph(args(), ["a.png", "b.png", "c.png"])
ok("多图接 image_1..3", g2["7"]["inputs"]["images.image_3"] == ["103", 0] and g2["103"]["inputs"]["image"] == "c.png")
ok("schema 标准无漂移", C.check_schema({C.NODE_CLASS: {"input": {"required": {k: {} for k in ("prompt","resolution","background","thinking_level","seed","response_modalities")}, "optional": {"system_prompt": {}}}}}) == [])
ok("缺参数报漂移", len(C.check_schema({C.NODE_CLASS: {"input": {"required": {}, "optional": {}}}})) >= 6)
for bad, name in [(args(prompt=""), "空指令被拒"), (args(resolution="9K"), "非法 resolution 被拒"),
                  (args(background="red"), "非法 background 被拒"), (args(thinking="ULTRA"), "非法 thinking 被拒")]:
    try: E.build_edit_graph(bad, ["base.png"]); ok(name, False)
    except C.BadParam: ok(name, True)
try:
    E.build_edit_graph(args(), []); ok("无参考图被拒", False)
except C.BadParam: ok("无参考图被拒", True)
try:
    E.build_edit_graph(args(), [f"{i}.png" for i in range(15)]); ok("15 张参考图被拒", False)
except C.BadParam: ok("15 张参考图被拒", True)
ok("custom 尺寸落图", E.build_edit_graph(args(resolution="custom", width=1024, height=1536), ["base.png"])["7"]["inputs"]["resolution.height"] == 1536)
print(f"\n{passed}/{passed+failed} passed")
sys.exit(0 if failed == 0 else 1)
