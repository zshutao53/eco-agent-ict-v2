#!/usr/bin/env python3
"""Download Qwen2.5-VL Instruct weights via ModelScope (fallback HF mirror)."""
from __future__ import annotations

import argparse
import os
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", choices=["7B", "3B"], default="7B")
    ap.add_argument(
        "--out",
        type=Path,
        default=Path.home() / "Desktop/ict_v2/models",
    )
    args = ap.parse_args()

    model_id = f"Qwen/Qwen2.5-VL-{args.size}-Instruct"
    local_dir = args.out / f"Qwen2.5-VL-{args.size}-Instruct"
    local_dir.mkdir(parents=True, exist_ok=True)

    os.environ.setdefault("MODELSCOPE_CACHE", str(Path.home() / "Desktop/ict_v2/cache/modelscope"))
    print(f"Downloading {model_id} -> {local_dir}", flush=True)
    try:
        from modelscope import snapshot_download

        path = snapshot_download(model_id, local_dir=str(local_dir))
        print("DONE modelscope", path, flush=True)
        return
    except Exception as e:
        print("modelscope failed:", e, flush=True)

    os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
    from huggingface_hub import snapshot_download as hf_snap

    path = hf_snap(repo_id=model_id, local_dir=str(local_dir))
    print("DONE hf", path, flush=True)


if __name__ == "__main__":
    main()
