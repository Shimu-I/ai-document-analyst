"""Finished conversions kept on disk so that a result can be opened again later (from the Dashboard history).

One folder per history record, next to the history database::

    ~/.ai_document_analyst/history_results/<id>/result.json    the result (text, summary, numbers)
                                              /assets/...      the saved pictures
                                              /original.<ext>  a copy of the uploaded file (up to 30 MB)

Everything stays on this computer. ``clear()`` and ``delete()`` remove it; clearing the history does both.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from src import history

MAX_ORIGINAL = 30 * 1024 * 1024


def root() -> Path:
    db = history.db_path()
    return db.parent / f"{db.stem}_results"


def _dir(run_id: int) -> Path:
    return root() / str(int(run_id))


def save(run_id: int, result: dict[str, Any], original: bytes | None = None) -> bool:
    """Write one result. Returns False (and leaves nothing half-written) when the disk refuses."""
    d = _dir(run_id)
    try:
        d.mkdir(parents=True, exist_ok=True)
        public = {k: v for k, v in result.items() if not k.startswith("_")}
        (d / "result.json").write_text(json.dumps(public, ensure_ascii=False), encoding="utf-8")
        assets = result.get("_assets") or {}
        if assets:
            (d / "assets").mkdir(exist_ok=True)
            for name, blob in assets.items():
                (d / "assets" / Path(name).name).write_bytes(blob)
        if original is not None and len(original) <= MAX_ORIGINAL:
            (d / ("original" + Path(result["filename"]).suffix.lower())).write_bytes(original)
        return True
    except (OSError, TypeError, ValueError):
        shutil.rmtree(d, ignore_errors=True)
        return False


def load(run_id: int) -> dict[str, Any] | None:
    d = _dir(run_id)
    try:
        r = json.loads((d / "result.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    r["_assets"] = {p.name: p.read_bytes() for p in sorted((d / "assets").glob("*"))} if (d / "assets").is_dir() else {}
    orig = next(iter(d.glob("original.*")), None)
    if orig is not None:
        r["_orig"] = orig.read_bytes()
    r["_id"] = int(run_id)
    return r


def ids() -> set[int]:
    try:
        return {int(p.name) for p in root().iterdir() if p.is_dir() and (p / "result.json").exists()}
    except OSError:
        return set()


def delete(run_id: int) -> None:
    shutil.rmtree(_dir(run_id), ignore_errors=True)


def clear() -> int:
    n = len(ids())
    shutil.rmtree(root(), ignore_errors=True)
    return n
