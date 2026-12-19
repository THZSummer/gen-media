#!/usr/bin/env python3
"""Nano Banana 3 文生图（模板 api_nano_banana_pro_3_t2i · 节点 GeminiNanoBanana3）。"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nb3_core as C

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Nano Banana 3 文生图（ComfyUI 云端 partner 节点）")
    ap.add_argument("--server", default=C.DEFAULT_SERVER)
    ap.add_argument("--prompt"); ap.add_argument("--prompt-file")
    ap.add_argument("--resolution", default="1K", choices=C.RESOLUTIONS)
    ap.add_argument("--aspect", default="auto", choices=C.ASPECTS)
    ap.add_argument("--width", type=int); ap.add_argument("--height", type=int)
    ap.add_argument("--background", default="auto", choices=C.BACKGROUNDS)
    ap.add_argument("--thinking", default="MEDIUM", choices=C.THINKING)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--modalities", default="IMAGE", choices=C.MODALITIES)
    ap.add_argument("--system-prompt", default=None)
    ap.add_argument("--prefix", default="nano-banana-3-t2i")
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--api-key"); ap.add_argument("--api-key-file"); ap.add_argument("--auth-token")
    ap.add_argument("--timeout", type=float, default=600.0); ap.add_argument("--poll", type=float, default=2.0)
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--check", action="store_true")
    ap.add_argument("--no-record", action="store_true")
    args = ap.parse_args(argv)
    if args.check: return C.cmd_check(args, "text-to-image")
    try:
        graph = C.build_graph(args)
        if args.dry_run:
            print(json.dumps({"prompt": graph}, ensure_ascii=False, indent=2)); return C.EXIT_OK
        server = args.server.rstrip("/")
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
        C.record_run(args, pid, graph, "t2i", ch, src, el, saved, False)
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
