#!/usr/bin/env python3
"""Nano Banana 3（GeminiNanoBanana3）共享引擎：凭据 / HTTP / 构图 / 轮询 / 下载 / 留档。

被 nano-banana-3-text-to-image 与 nano-banana-3-image-edit 共用，避免两份复制。
凭据只进请求体，不写留档；日志只记 credential_channel / credential_source。
"""
from __future__ import annotations

import json, os, time, urllib.error, urllib.parse, urllib.request, uuid
from pathlib import Path

DEFAULT_SERVER = os.environ.get("COMFYUI_SERVER", "http://192.168.3.5:18000")
NODE_CLASS = "GeminiNanoBanana3"
RESOLUTIONS = ("1K", "2K", "4K", "8K", "custom")
ASPECTS = ("auto", "1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9", "1:4", "4:1", "1:8", "8:1")
BACKGROUNDS = ("auto", "opaque", "transparent")
THINKING = ("MINIMAL", "MEDIUM", "HIGH")
MODALITIES = ("IMAGE", "IMAGE+TEXT")
KEY_ENV = ("COMFYUI_API_KEY", "COMFY_API_KEY")
KEY_FILE_ENV = "COMFYUI_API_KEY_FILE"
TOKEN_ENV = ("COMFYUI_AUTH_TOKEN", "COMFY_AUTH_TOKEN")
ROOT = Path(__file__).resolve().parents[4]
REPO_KEY_FILE = ROOT / "work" / "comfy_api_key"
ENGINE = "nano-banana-3"

EXIT_OK, EXIT_NO_IMAGE, EXIT_UNREACHABLE, EXIT_NO_NODE = 0, 1, 2, 3
EXIT_AUTH, EXIT_REJECTED, EXIT_NODE_ERROR, EXIT_TIMEOUT, EXIT_BAD_PARAMS = 4, 5, 6, 7, 8


class BadParam(RuntimeError): pass
class AuthError(RuntimeError): pass
class NodeError(RuntimeError): pass
class Rejected(RuntimeError): pass


def _req(url: str, data: bytes | None = None, headers: dict | None = None, timeout=30.0) -> bytes:
    r = urllib.request.Request(url, data=data)
    for k, v in (headers or {}).items(): r.add_header(k, v)
    if data is not None and not (headers and "Content-Type" in headers):
        r.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(r, timeout=timeout) as resp:
        return resp.read()


def get_json(url: str, timeout=30.0):
    return json.loads(_req(url, timeout=timeout).decode("utf-8"))


def resolve_credential(args) -> tuple[str | None, str, str]:
    if getattr(args, "api_key", None):
        return args.api_key.strip(), "api_key", "--api-key"
    if getattr(args, "api_key_file", None):
        p = Path(args.api_key_file)
        if p.is_file():
            txt = p.read_text().strip()
            if txt: return txt.splitlines()[0].strip(), "api_key", f"--api-key-file:{p}"
    envf = os.environ.get(KEY_FILE_ENV)
    if envf and Path(envf).is_file():
        txt = Path(envf).read_text().strip()
        if txt: return txt.splitlines()[0].strip(), "api_key", f"${KEY_FILE_ENV}:{envf}"
    if REPO_KEY_FILE.is_file():
        txt = REPO_KEY_FILE.read_text().strip()
        if txt: return txt.splitlines()[0].strip(), "api_key", f"repo:{REPO_KEY_FILE.relative_to(ROOT)}"
    for v in KEY_ENV:
        if os.environ.get(v): return os.environ[v].strip(), "api_key", f"${v}"
    if getattr(args, "auth_token", None):
        return args.auth_token.strip(), "auth_token", "--auth-token"
    for v in TOKEN_ENV:
        if os.environ.get(v): return os.environ[v].strip(), "auth_token", f"${v}"
    return None, "", ""


def validate_common(args) -> str:
    if not args.prompt and not args.prompt_file:
        raise BadParam("需要 --prompt 或 --prompt-file")
    prompt = args.prompt if args.prompt else Path(args.prompt_file).read_text(encoding="utf-8").strip()
    if not prompt: raise BadParam("prompt 为空")
    if args.resolution not in RESOLUTIONS: raise BadParam(f"--resolution 只能是 {RESOLUTIONS}")
    if args.background not in BACKGROUNDS: raise BadParam(f"--background 只能是 {BACKGROUNDS}")
    if args.thinking not in THINKING: raise BadParam(f"--thinking 只能是 {THINKING}")
    if args.modalities not in MODALITIES: raise BadParam(f"--modalities 只能是 {MODALITIES}")
    if args.resolution == "custom":
        if not (args.width and args.height): raise BadParam("custom 需要 --width 与 --height")
    else:
        if args.aspect not in ASPECTS: raise BadParam(f"--aspect 只能是 {ASPECTS}")
    return prompt


def nb_inputs(args, prompt: str) -> dict:
    inp = {
        "prompt": prompt, "resolution": args.resolution,
        "background": args.background, "thinking_level": args.thinking,
        "seed": int(args.seed), "response_modalities": args.modalities,
    }
    if args.resolution == "custom":
        inp["resolution.width"] = int(args.width)
        inp["resolution.height"] = int(args.height)
    else:
        inp["resolution.aspect_ratio"] = args.aspect
    if getattr(args, "system_prompt", None):
        inp["system_prompt"] = args.system_prompt
    return inp


def make_graph(nb_inputs_dict: dict, prefix: str, images: list[str] | None = None) -> dict:
    graph: dict = {}
    imgs = images or []
    if len(imgs) > 14: raise BadParam("参考图最多 14 张")
    for i, name in enumerate(imgs, 1):
        nid = str(100 + i)
        graph[nid] = {"class_type": "LoadImage", "inputs": {"image": name}}
        nb_inputs_dict[f"images.image_{i}"] = [nid, 0]
    graph["7"] = {"class_type": NODE_CLASS, "inputs": nb_inputs_dict}
    graph["4"] = {"class_type": "SaveImage", "inputs": {"filename_prefix": prefix, "images": ["7", 0]}}
    return graph


def build_graph(args, uploaded: list[str] | None = None) -> dict:
    prompt = validate_common(args)
    return make_graph(nb_inputs(args, prompt), args.prefix, uploaded)


def check_schema(schema: dict) -> list[str]:
    errs = []
    req = schema.get(NODE_CLASS, {}).get("input", {})
    for k in ("prompt", "resolution", "background", "thinking_level", "seed", "response_modalities"):
        if k not in req.get("required", {}): errs.append(f"缺少参数 {k}")
    if "system_prompt" not in req.get("optional", {}): errs.append("缺少可选参数 system_prompt")
    return errs


def upload_image(server: str, path: str, timeout=120.0) -> str:
    p = Path(path)
    if not p.is_file(): raise BadParam(f"参考图不存在: {path}")
    boundary = "----nb3" + uuid.uuid4().hex
    data = p.read_bytes()
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{p.name}\"\r\n"
            f"Content-Type: application/octet-stream\r\n\r\n").encode() + data + \
           (f"\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n"
            f"--{boundary}--\r\n").encode()
    req = urllib.request.Request(server.rstrip("/") + "/upload/image", data=body,
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp).get("name", p.name)


def submit_prompt(server: str, graph: dict, cred: str | None, channel: str) -> str:
    body = {"prompt": graph}
    if cred:
        field = "api_key_comfy_org" if channel == "api_key" else "auth_token_comfy_org"
        body["extra_data"] = {field: cred}
    req = urllib.request.Request(server.rstrip("/") + "/prompt",
                                 data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            res = json.load(r)
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", "replace")
        raise Rejected(f"HTTP {e.code}: {msg[:600]}")
    if res.get("node_errors"):
        raise Rejected(json.dumps(res["node_errors"], ensure_ascii=False)[:800])
    return res["prompt_id"]


def wait_history(server: str, pid: str, timeout=600.0, poll=2.0) -> tuple[dict, float]:
    t0 = time.time()
    while time.time() - t0 < timeout:
        h = get_json(f"{server.rstrip('/')}/history/{pid}", timeout=30)
        if h:
            entry = h[pid]
            st = entry.get("status", {})
            errs = [m[1] for m in st.get("messages", []) if m and m[0] == "execution_error"]
            if errs:
                msg = (errs[0].get("exception_message", "") or "node error").strip()
                if "Unauthorized" in msg or "login first" in msg: raise AuthError(msg[:300])
                raise NodeError(msg[:500])
            if st.get("status_str") == "success": return entry, time.time() - t0
            if st.get("status_str") == "error": raise NodeError("执行失败（无详细信息）")
        time.sleep(poll)
    raise TimeoutError(f"等待 {pid} 超时（{timeout}s）")


def download_outputs(server: str, entry: dict, out_dir: Path) -> list[str]:
    saved = []
    out_dir.mkdir(parents=True, exist_ok=True)
    for _nid, out in entry.get("outputs", {}).items():
        for im in out.get("images", []):
            q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im.get("subfolder", ""),
                                        "type": im.get("type", "output")})
            data = _req(f"{server.rstrip('/')}/view?{q}", timeout=180)
            p = out_dir / im["filename"]
            p.write_bytes(data)
            saved.append(str(p))
    return saved


def record_run(args, pid: str, graph: dict, mode: str, channel: str, source: str,
               elapsed: float, saved: list[str], uploaded: bool) -> None:
    if args.no_record: return
    od = Path(args.out_dir); od.mkdir(parents=True, exist_ok=True)
    (od / f"{args.prefix}_{pid}.api.json").write_text(json.dumps({
        "prompt_id": pid, "engine": ENGINE, "node": NODE_CLASS, "mode": mode,
        "graph": graph, "credential_channel": channel, "credential_source": source,
        "elapsed_s": round(elapsed, 1), "saved": saved,
    }, ensure_ascii=False, indent=2) + "\n")
    with open(od / "requests.jsonl", "a") as f:
        f.write(json.dumps({"prompt_id": pid, "mode": mode, "uploaded_refs": uploaded,
                            "resolution": args.resolution, "aspect": args.aspect,
                            "background": args.background, "thinking": args.thinking,
                            "seed": args.seed, "elapsed_s": round(elapsed, 1),
                            "credential_channel": channel, "credential_source": source,
                            "saved": saved}, ensure_ascii=False) + "\n")


def cmd_check(args, mode: str) -> int:
    server = args.server.rstrip("/")
    print(f"server: {server}  mode: {mode}")
    try:
        st = get_json(server + "/system_stats")
    except Exception as e:
        print(f"!! 服务器不可达: {e}", file=sys.stderr); return EXIT_UNREACHABLE
    print(f"comfyui: {st.get('system', {}).get('comfyui_version', '?')}")
    try:
        oi = get_json(server + "/api/object_info/" + NODE_CLASS)
    except urllib.error.HTTPError as e:
        print(f"!! 没有节点 {NODE_CLASS} (HTTP {e.code})", file=sys.stderr); return EXIT_NO_NODE
    if NODE_CLASS not in oi:
        print(f"!! 没有节点 {NODE_CLASS}", file=sys.stderr); return EXIT_NO_NODE
    errs = check_schema(oi)
    print(f"node: {NODE_CLASS} {'schema ok' if not errs else 'schema drift: ' + '; '.join(errs)}")
    cred, ch, src = resolve_credential(args)
    print(f"credential: {'present' if cred else 'MISSING'} ({ch or '-'} / {src or '-'})")
    print("billing: 云端按次计费；不带凭据会在执行阶段报 Unauthorized")
    return EXIT_OK if not errs else EXIT_NO_NODE


import sys  # noqa: E402
