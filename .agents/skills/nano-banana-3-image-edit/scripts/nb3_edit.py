#!/usr/bin/env python3
"""Nano Banana 3 图像编辑（模板 api_nano_banana_pro_3_image_edit · 节点 GeminiNanoBanana3）。

用法：
  python3 nb3_edit.py --check
  python3 nb3_edit.py --image base.png --prompt "Keep the photo unchanged. Add ..." --out-dir out/
  python3 nb3_edit.py --image a.png --image b.png --prompt "..." --out-dir out/
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _shared
_shared.ensure()
import nb3_core as C


def build_edit_graph(args, uploaded: list[str]) -> dict:
    if not uploaded:
        raise C.BadParam("图像编辑至少需要一张 --image")
    prompt = C.validate_common(args)
    if not prompt:
        raise C.BadParam("编辑指令为空")
    return C.make_graph(C.nb_inputs(args, prompt), args.prefix, uploaded)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Nano Banana 3 图像编辑（ComfyUI 云端 partner 节点）")
    ap.add_argument("--server", default=C.DEFAULT_SERVER)
    ap.add_argument("--image", action="append", default=[], help="参考图，可重复，最多 14 张（主图放第一张）")
    ap.add_argument("--prompt"); ap.add_argument("--prompt-file")
    ap.add_argument("--resolution", default="1K", choices=C.RESOLUTIONS)
    ap.add_argument("--aspect", default="auto", choices=C.ASPECTS)
    ap.add_argument("--width", type=int); ap.add_argument("--height", type=int)
    ap.add_argument("--background", default="auto", choices=C.BACKGROUNDS)
    ap.add_argument("--thinking", default="MEDIUM", choices=C.THINKING)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--modalities", default="IMAGE", choices=C.MODALITIES)
    ap.add_argument("--system-prompt", default=None)
    ap.add_argument("--prefix", default="nano-banana-3-edit")
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--api-key"); ap.add_argument("--api-key-file"); ap.add_argument("--auth-token")
    ap.add_argument("--timeout", type=float, default=600.0); ap.add_argument("--poll", type=float, default=2.0)
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--check", action="store_true")
    ap.add_argument("--no-record", action="store_true")
    args = ap.parse_args(argv)
    if args.check: return C.cmd_check(args, "image-edit")
    try:
        if len(args.image) > 14: raise C.BadParam("参考图最多 14 张")
        # dry-run 不上传：用本地文件名占位展示结构
        if args.dry_run:
            names = [Path(p).name for p in args.image] if args.image else ["<image_1>"]
            print(json.dumps({"prompt": build_edit_graph(args, names)}, ensure_ascii=False, indent=2))
            return C.EXIT_OK
        server = args.server.rstrip("/")
        uploaded = [C.upload_image(server, p) for p in args.image] if args.image else []
        graph = build_edit_graph(args, uploaded)
        cred, ch, src = C.resolve_credential(args)
        if not cred:
            print("!! 没有凭据：在 work/comfy_api_key 放 API Key，或传 --api-key / $COMFYUI_API_KEY", file=sys.stderr)
            return C.EXIT_AUTH
        pid = C.submit_prompt(server, graph, cred, ch)
        print(f"prompt_id: {pid}")
        entry, el = C.wait_history(server, pid, timeout=args.timeout, poll=args.poll)
        saved = C.download_outputs(server, entry, Path(args.out_dir))
        print(f"elapsed: {el:.1f}s")
        for p in saved: print("saved:", p)
        if not saved: return C.EXIT_NO_IMAGE
        C.record_run(args, pid, graph, "edit", ch, src, el, saved, bool(uploaded))
        return C.EXIT_OK
    except C.AuthError as e: print(f"!! 鉴权失败（付费节点需要 API Key）: {e}", file=sys.stderr); return C.EXIT_AUTH
    except TimeoutError as e: print(f"!! {e}", file=sys.stderr); return C.EXIT_TIMEOUT
    except C.BadParam as e: print(f"!! 参数错误: {e}", file=sys.stderr); return C.EXIT_BAD_PARAMS
    except C.Rejected as e: print(f"!! 请求被拒: {e}", file=sys.stderr); return C.EXIT_REJECTED
    except C.NodeError as e: print(f"!! 节点执行失败: {e}", file=sys.stderr); return C.EXIT_NODE_ERROR
    except Exception as e:
        print(f"!! {type(e).__name__}: {e}", file=sys.stderr); return 1


if __name__ == "__main__":
    sys.exit(main())
