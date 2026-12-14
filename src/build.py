#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate the checked-in V8 single-file page without rebuilding its UI."""
import json
import os
import sys
from pathlib import Path

SRC = Path(os.environ.get("GK_SRC", os.path.dirname(os.path.abspath(__file__)))).resolve()
ROOT = str(SRC.parent)


def build_html():
    """Return the protected V8 root page unchanged after slot validation."""
    sys.path.insert(0, SRC)
    import sync_ima
    html = sync_ima.HOME.read_text(encoding="utf-8")
    slots = sync_ima.read_slots(html)
    sync_ima.check()
    return html, {"protected_page": True, "slots": sorted(slots), "total_bytes": len(html.encode("utf-8"))}


def build():
    """Validation only; never writes a generated page."""
    html, stats = build_html()
    return os.path.join(ROOT, "index.html"), stats


if __name__ == "__main__":
    try:
        out, stats = build()
        print(json.dumps({"ok": True, "validated": out, "stats": stats}, ensure_ascii=False))
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
