#!/usr/bin/env python3
"""从 IRSC/ELDOR-sample 仅下载 7 张代表性验证集 .jpg 航拍切片（几秒完成），并附带真值 JSON 方便对照。"""
from __future__ import annotations

import argparse
import json
import os
import shutil
from pathlib import Path

os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

from huggingface_hub import hf_hub_download

# 均来自独立验证集 vlm_eval.json（模型训练时从未见过）
DEMO_CASES = [
    {
        "filename": "AcumulacionAaron2B_27_75.jpg",
        "category": "rare",
        "ground_truth": {
            "dominant_class": "Water bodies",
            "land_cover_breakdown": {
                "Water bodies": 0.743,
                "Bare ground": 0.156,
                "Mining raft": 0.101,
            },
            "rare_small_targets": [
                {"class_name": "Mining raft", "approx_region": "bottom_center"}
            ],
            "is_pure_forest": False,
            "disturbance_indicators": [
                "rare_small_targets_present:Mining raft",
                "water_present",
                "bare_ground_present",
                "disturbance_cover:Bare ground",
            ],
        },
    },
    {
        "filename": "AcumulacionAaron2B_25_5.jpg",
        "category": "rare",
        "ground_truth": {
            "dominant_class": "Gravel mounds",
            "land_cover_breakdown": {
                "Gravel mounds": 0.369,
                "Type 1 natural regeneration": 0.266,
                "Bare ground": 0.198,
                "Water bodies": 0.136,
                "Building": 0.023,
                "Primary Forest": 0.008,
            },
            "rare_small_targets": [
                {"class_name": "Building", "approx_region": "top_right"}
            ],
            "is_pure_forest": False,
            "disturbance_indicators": [
                "rare_small_targets_present:Building",
                "water_present",
                "bare_ground_present",
                "gravel_mounds_present",
                "disturbance_cover:Gravel mounds",
                "disturbance_cover:Bare ground",
            ],
        },
    },
    {
        "filename": "AcumulacionAaron2B_27_77.jpg",
        "category": "rare",
        "ground_truth": {
            "dominant_class": "Bare ground",
            "land_cover_breakdown": {
                "Bare ground": 0.579,
                "Water bodies": 0.397,
                "Mining raft": 0.023,
            },
            "rare_small_targets": [
                {"class_name": "Mining raft", "approx_region": "bottom_left"}
            ],
            "is_pure_forest": False,
            "disturbance_indicators": [
                "rare_small_targets_present:Mining raft",
                "water_present",
                "bare_ground_present",
                "disturbance_cover:Bare ground",
            ],
        },
    },
    {
        "filename": "AcumulacionAaron2B_1_127.jpg",
        "category": "water_or_bare",
        "ground_truth": {
            "dominant_class": "Bare ground",
            "land_cover_breakdown": {
                "Bare ground": 0.906,
                "Type 1 natural regeneration": 0.08,
                "Agricultural crop": 0.009,
            },
            "rare_small_targets": [],
            "is_pure_forest": False,
            "disturbance_indicators": [
                "bare_ground_present",
                "disturbance_cover:Bare ground",
            ],
        },
    },
    {
        "filename": "AcumulacionAaron2B_67_15.jpg",
        "category": "water_or_bare",
        "ground_truth": {
            "dominant_class": "Water bodies",
            "land_cover_breakdown": {
                "Water bodies": 0.876,
                "Type 2 natural regeneration": 0.12,
            },
            "rare_small_targets": [],
            "is_pure_forest": False,
            "disturbance_indicators": ["water_present"],
        },
    },
    {
        "filename": "AcumulacionAaron2B_67_87.jpg",
        "category": "pure_forest",
        "ground_truth": {
            "dominant_class": "Primary Forest",
            "land_cover_breakdown": {"Primary Forest": 1.0},
            "rare_small_targets": [],
            "is_pure_forest": True,
            "disturbance_indicators": [],
        },
    },
    {
        "filename": "AcumulacionAaron2B_43_57.jpg",
        "category": "pure_forest",
        "ground_truth": {
            "dominant_class": "Primary Forest",
            "land_cover_breakdown": {"Primary Forest": 1.0},
            "rare_small_targets": [],
            "is_pure_forest": True,
            "disturbance_indicators": [],
        },
    },
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, default=Path("demo_images"))
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    gt_map = {}
    for item in DEMO_CASES:
        fname = item["filename"]
        dst = args.out_dir / fname
        if not dst.exists():
            print(f"下载测试图：{fname} ({item['category']}) ...")
            cached = hf_hub_download(
                repo_id="IRSC/ELDOR-sample",
                repo_type="dataset",
                filename=f"patches/images/{fname}",
            )
            shutil.copy2(cached, dst)
        else:
            print(f"已存在，跳过：{fname}")
        gt_map[fname] = {
            "category": item["category"],
            "ground_truth": item["ground_truth"],
        }

    gt_path = args.out_dir / "ground_truth.json"
    gt_path.write_text(json.dumps(gt_map, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"完成！共 {len(DEMO_CASES)} 张验证集航拍图已保存至：{args.out_dir}")


if __name__ == "__main__":
    main()
