#!/usr/bin/env python3
"""Locate the sibling Nano Banana 3 engine (`nano-banana-3-text-to-image/scripts`).

与 `seedream-image-edit` 同一做法：图像编辑与文生图共用同一个云端节点
（`GeminiNanoBanana3`）、同一套凭据通道与校验逻辑，所以不复制引擎，只挂 sys.path。
"""
from __future__ import annotations
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SIBLING = os.path.normpath(os.path.join(HERE, "..", "..", "nano-banana-3-text-to-image", "scripts"))
CANDIDATES = [os.environ.get("NB3_SHARED_SCRIPTS") or "", SIBLING]

def ensure() -> str:
    path = os.environ.get("NB3_SHARED_SCRIPTS") or SIBLING
    if not os.path.isdir(path):
        raise RuntimeError("找不到兄弟技能的 Nano Banana 3 引擎；找过：\n  " +
                           "\n  ".join(p for p in CANDIDATES if p) +
                           "\n预期 .agents/skills/nano-banana-3-text-to-image/scripts 与本技能并列，"
                           "或把 $NB3_SHARED_SCRIPTS 指到它的 scripts/ 目录。")
    if path not in sys.path:
        sys.path.insert(0, path)
    return path
