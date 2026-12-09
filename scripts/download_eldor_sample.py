#!/usr/bin/env python3
import os
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
from pathlib import Path
from huggingface_hub import snapshot_download

def main():
    out = Path.home() / "Desktop/ict_v2/data/sample/ELDOR-sample"
    print("START", out, flush=True)
    path = snapshot_download(
        repo_id="IRSC/ELDOR-sample",
        repo_type="dataset",
        local_dir=str(out),
        allow_patterns=["patches/**", "sample_manifest.json", "README.md"],
        max_workers=16,
    )
    print("DONE", path, flush=True)
    imgs = list((out / "patches" / "images").glob("*.jpg"))
    labs = list((out / "patches" / "labels").glob("*.png"))
    print(f"images={len(imgs)} labels={len(labs)}", flush=True)

if __name__ == "__main__":
    main()
