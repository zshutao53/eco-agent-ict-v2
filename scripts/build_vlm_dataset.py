#!/usr/bin/env python3
"""
Step 1: Scan ELDOR patches -> spatially isolated stratified split -> LLaMA-Factory JSON.

Uses label.png ONLY for train/eval construction. Inference later must read .jpg only.
Never writes risk_level / response_priority into assistant JSON.
"""
from __future__ import annotations

import argparse
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from PIL import Image
from tqdm import tqdm

from eldor_classes import (
    BACKGROUND_ID,
    CLASS_ID_TO_NAME,
    DISTURBANCE_CLASS_IDS,
    FOREST_ID,
    PURE_FOREST_MIN_RATIO,
    RARE_CLASS_IDS,
    WATER_ID,
)

VISION_PROMPT = (
    "你是农林与自然资源生态监管的遥感视觉解译员。请分析这张无人机航拍切片（正射影像），"
    "仅输出客观地物事实，使用严格 JSON（不要 markdown）。字段："
    "dominant_class(string), "
    "land_cover_breakdown(object: 类别名->占比0~1，保留3位小数，忽略占比<0.005的类), "
    "rare_small_targets(array of {class_name, approx_region}，approx_region为九宫格："
    "top_left/top_center/top_right/middle_left/center/middle_right/bottom_left/bottom_center/bottom_right), "
    "is_pure_forest(boolean), "
    "disturbance_indicators(array of string)。"
    "禁止输出 risk_level、response_priority 或任何执法结论。"
)

REGION_NAMES = [
    ["top_left", "top_center", "top_right"],
    ["middle_left", "center", "middle_right"],
    ["bottom_left", "bottom_center", "bottom_right"],
]


def region_name(y: float, x: float, h: int, w: int) -> str:
    ri = min(2, int(y * 3 / h))
    ci = min(2, int(x * 3 / w))
    return REGION_NAMES[ri][ci]


def analyze_label(label_path: Path) -> dict[str, Any]:
    arr = np.asarray(Image.open(label_path))
    if arr.ndim == 3:
        arr = arr[:, :, 0]
    h, w = arr.shape
    total = float(h * w)
    ids, counts = np.unique(arr, return_counts=True)
    ratio = {int(i): float(c) / total for i, c in zip(ids, counts)}

    fg_ratio = {k: v for k, v in ratio.items() if k != BACKGROUND_ID}
    if fg_ratio:
        dominant_id = max(fg_ratio, key=fg_ratio.get)
        dominant_class = CLASS_ID_TO_NAME.get(dominant_id, f"class_{dominant_id}")
    else:
        dominant_id = BACKGROUND_ID
        dominant_class = "Background"

    breakdown: dict[str, float] = {}
    for cid, r in sorted(ratio.items(), key=lambda x: -x[1]):
        if r < 0.005:
            continue
        name = CLASS_ID_TO_NAME.get(cid, f"class_{cid}")
        breakdown[name] = round(r, 3)

    forest_r = ratio.get(FOREST_ID, 0.0)
    bg_r = ratio.get(BACKGROUND_ID, 0.0)
    # Pure forest among non-background pixels (and overall forest high)
    non_bg = max(1e-9, 1.0 - bg_r)
    forest_among_fg = forest_r / non_bg
    is_pure_forest = bool(forest_among_fg >= PURE_FOREST_MIN_RATIO and forest_r >= 0.80)

    rare_targets: list[dict[str, str]] = []
    present_rare: list[str] = []
    for cid in sorted(RARE_CLASS_IDS):
        if ratio.get(cid, 0.0) <= 0:
            continue
        mask = arr == cid
        ys, xs = np.where(mask)
        cy, cx = float(ys.mean()), float(xs.mean())
        name = CLASS_ID_TO_NAME[cid]
        present_rare.append(name)
        rare_targets.append({"class_name": name, "approx_region": region_name(cy, cx, h, w)})

    indicators: list[str] = []
    if present_rare:
        indicators.append("rare_small_targets_present:" + ",".join(present_rare))
    if ratio.get(WATER_ID, 0.0) >= 0.02:
        indicators.append("water_present")
    if ratio.get(12, 0.0) >= 0.05:  # Bare ground
        indicators.append("bare_ground_present")
    if ratio.get(8, 0.0) >= 0.02:  # Gravel mounds
        indicators.append("gravel_mounds_present")
    if ratio.get(6, 0.0) >= 0.05:
        indicators.append("agricultural_crop_present")
    for cid in DISTURBANCE_CLASS_IDS:
        if cid in RARE_CLASS_IDS:
            continue
        if ratio.get(cid, 0.0) >= 0.05:
            indicators.append(f"disturbance_cover:{CLASS_ID_TO_NAME[cid]}")

    # Category for stratification
    if present_rare:
        category = "rare"
    elif is_pure_forest:
        category = "pure_forest"
    elif ratio.get(WATER_ID, 0.0) >= 0.05 or ratio.get(12, 0.0) >= 0.10:
        category = "water_or_bare"
    else:
        category = "other"

    assistant = {
        "dominant_class": dominant_class,
        "land_cover_breakdown": breakdown,
        "rare_small_targets": rare_targets,
        "is_pure_forest": is_pure_forest,
        "disturbance_indicators": indicators,
    }
    # Hard guard: never leak risk fields
    assert "risk_level" not in assistant
    assert "response_priority" not in assistant

    return {
        "category": category,
        "assistant": assistant,
        "has_rare": bool(present_rare),
        "is_pure_forest": is_pure_forest,
        "class_ratio": ratio,
    }


def overlaps(a_row: int, a_col: int, b_row: int, b_col: int) -> bool:
    """512 patches with stride 256 overlap if |dr|<2 and |dc|<2."""
    return abs(a_row - b_row) < 2 and abs(a_col - b_col) < 2


def non_overlapping_subset(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Keep odd-odd grid so 512 patches with stride 256 do not overlap each other."""
    return [r for r in records if (r["row"] % 2 == 1 and r["col"] % 2 == 1)]


def spatially_isolated_split(
    records: list[dict[str, Any]],
    eval_ratio: float,
    seed: int,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """
    1) Reduce to non-overlapping grid (fixes stride-256 leakage).
    2) Stratified split; force rare into BOTH train and eval.
    """
    rng = random.Random(seed)
    pool = non_overlapping_subset(records)
    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in pool:
        by_cat[r["category"]].append(r)

    train_set: list[dict[str, Any]] = []
    eval_set: list[dict[str, Any]] = []

    # Rare first: keep majority in train for learning, enough in eval for recall
    rare_items = by_cat.get("rare", [])[:]
    rng.shuffle(rare_items)
    if rare_items:
        n_eval_rare = max(1, int(round(len(rare_items) * max(eval_ratio, 0.25))))
        n_eval_rare = min(n_eval_rare, max(1, len(rare_items) - 1))  # leave ≥1 for train
        eval_set.extend(rare_items[:n_eval_rare])
        train_set.extend(rare_items[n_eval_rare:])

    target_frac = {
        "water_or_bare": eval_ratio,
        "other": eval_ratio,
        "pure_forest": min(eval_ratio, 0.12),
    }
    for cat, frac in target_frac.items():
        items = by_cat.get(cat, [])[:]
        rng.shuffle(items)
        n_eval = int(round(len(items) * frac))
        eval_set.extend(items[:n_eval])
        train_set.extend(items[n_eval:])

    return train_set, eval_set


def rebalance_train(
    train: list[dict[str, Any]],
    rare_upsample: int,
    pure_forest_keep_ratio: float,
    seed: int,
) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    rare = [r for r in train if r["category"] == "rare"]
    pure = [r for r in train if r["category"] == "pure_forest"]
    other = [r for r in train if r["category"] not in {"rare", "pure_forest"}]

    # Keep all rare, optionally duplicate
    out = list(rare)
    for _ in range(max(0, rare_upsample - 1)):
        out.extend(rare)

    keep_n = max(len(rare), int(len(pure) * pure_forest_keep_ratio))
    if pure:
        out.extend(rng.sample(pure, min(keep_n, len(pure))))
    out.extend(other)
    rng.shuffle(out)
    return out


def to_llamafactory_row(rec: dict[str, Any], image_rel: str) -> dict[str, Any]:
    return {
        "messages": [
            {"role": "user", "content": f"<image>{VISION_PROMPT}"},
            {
                "role": "assistant",
                "content": json.dumps(rec["assistant"], ensure_ascii=False, separators=(",", ":")),
            },
        ],
        "images": [image_rel],
        # bookkeeping (ignored by LLaMA-Factory if not in columns; useful for audit)
        "meta": {
            "patch_id": rec["patch_id"],
            "site_id": rec["site_id"],
            "row": rec["row"],
            "col": rec["col"],
            "category": rec["category"],
        },
    }


def write_dataset_info(path: Path) -> None:
    info = {
        "eldor_vlm_train": {
            "file_name": "vlm_train.json",
            "formatting": "sharegpt",
            "columns": {"messages": "messages", "images": "images"},
            "tags": {
                "role_tag": "role",
                "content_tag": "content",
                "user_tag": "user",
                "assistant_tag": "assistant",
            },
        },
        "eldor_vlm_eval": {
            "file_name": "vlm_eval.json",
            "formatting": "sharegpt",
            "columns": {"messages": "messages", "images": "images"},
            "tags": {
                "role_tag": "role",
                "content_tag": "content",
                "user_tag": "user",
                "assistant_tag": "assistant",
            },
        },
    }
    path.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--sample-root",
        type=Path,
        default=Path.home() / "Desktop/ict_v2/data/sample/ELDOR-sample",
    )
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=Path.home() / "Desktop/ict_v2/data/processed",
    )
    ap.add_argument("--eval-ratio", type=float, default=0.15)
    ap.add_argument("--rare-upsample", type=int, default=3)
    ap.add_argument("--pure-forest-keep-ratio", type=float, default=0.25)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--max-patches", type=int, default=0, help="0=all; >0 for smoke test")
    args = ap.parse_args()

    patches = args.sample_root / "patches"
    meta = pd.read_csv(patches / "metadata.csv")
    if args.max_patches > 0:
        meta = meta.sample(n=min(args.max_patches, len(meta)), random_state=args.seed)

    records: list[dict[str, Any]] = []
    for _, row in tqdm(meta.iterrows(), total=len(meta), desc="scan_labels"):
        img_name = Path(row["image_file_name"]).name
        lab_name = Path(row["label_file_name"]).name
        lab_path = patches / "labels" / lab_name
        img_path = patches / "images" / img_name
        if not lab_path.exists() or not img_path.exists():
            continue
        ana = analyze_label(lab_path)
        patch_id = f"{row['site_id']}_{int(row['row_index_1based'])}_{int(row['col_index_1based'])}"
        records.append(
            {
                "patch_id": patch_id,
                "site_id": row["site_id"],
                "row": int(row["row_index_1based"]),
                "col": int(row["col_index_1based"]),
                "image_path": str(img_path.resolve()),
                "label_path": str(lab_path.resolve()),
                **ana,
            }
        )

    cat_counts = Counter(r["category"] for r in records)
    print("category_counts:", dict(cat_counts))

    train_raw, eval_raw = spatially_isolated_split(records, args.eval_ratio, args.seed)
    print(f"after_spatial_split train={len(train_raw)} eval={len(eval_raw)}")
    print(
        "rare train/eval:",
        sum(1 for r in train_raw if r["category"] == "rare"),
        sum(1 for r in eval_raw if r["category"] == "rare"),
    )

    # Verify zero overlap leakage on selected sets
    leaks = 0
    for t in train_raw:
        for e in eval_raw:
            if overlaps(t["row"], t["col"], e["row"], e["col"]):
                leaks += 1
    assert leaks == 0, f"spatial leakage={leaks}"
    assert not ({r["patch_id"] for r in train_raw} & {r["patch_id"] for r in eval_raw})
    assert sum(1 for r in train_raw if r["category"] == "rare") > 0, "train has no rare patches"
    assert sum(1 for r in eval_raw if r["category"] == "rare") > 0, "eval has no rare patches"

    train_bal = rebalance_train(
        train_raw, args.rare_upsample, args.pure_forest_keep_ratio, args.seed
    )
    print(
        "rebalanced_train:",
        len(train_bal),
        "rare_in_train_raw:",
        sum(1 for r in train_raw if r["category"] == "rare"),
        "rare_in_train_bal:",
        sum(1 for r in train_bal if r["category"] == "rare"),
        "pure_forest_kept:",
        sum(1 for r in train_bal if r["category"] == "pure_forest"),
    )

    args.out_dir.mkdir(parents=True, exist_ok=True)
    meta_dir = Path.home() / "Desktop/ict_v2/data/metadata"
    meta_dir.mkdir(parents=True, exist_ok=True)

    train_ids = {x["patch_id"] for x in train_raw}
    eval_ids = {x["patch_id"] for x in eval_raw}
    # metadata_sites.csv for MCP tool 5 (all patches indexed; split marks usable sets)
    sites_rows = []
    for r in records:
        if r["patch_id"] in eval_ids:
            split = "eval"
        elif r["patch_id"] in train_ids:
            split = "train"
        elif r["row"] % 2 == 1 and r["col"] % 2 == 1:
            split = "unused_in_split"
        else:
            split = "overlap_grid_dropped"
        sites_rows.append(
            {
                "asset_id": r["patch_id"],
                "site_id": r["site_id"],
                "row": r["row"],
                "col": r["col"],
                "image_path": r["image_path"],
                "label_path": r["label_path"],  # construction/eval only; never online inference
                "category": r["category"],
                "is_pure_forest": r["is_pure_forest"],
                "has_rare": r["has_rare"],
                "split": split,
            }
        )
    sites_df = pd.DataFrame(sites_rows)
    sites_csv = meta_dir / "metadata_sites.csv"
    sites_df.to_csv(sites_csv, index=False)

    train_json = [to_llamafactory_row(r, r["image_path"]) for r in train_bal]
    eval_json = [to_llamafactory_row(r, r["image_path"]) for r in eval_raw]

    train_path = args.out_dir / "vlm_train.json"
    eval_path = args.out_dir / "vlm_eval.json"
    info_path = args.out_dir / "dataset_info.json"
    train_path.write_text(json.dumps(train_json, ensure_ascii=False, indent=2), encoding="utf-8")
    eval_path.write_text(json.dumps(eval_json, ensure_ascii=False, indent=2), encoding="utf-8")
    write_dataset_info(info_path)

    # Audit sample
    audit = []
    rng = random.Random(args.seed)
    for split_name, pool in [("train", train_json), ("eval", eval_json)]:
        for item in rng.sample(pool, min(5, len(pool))):
            content = item["messages"][1]["content"]
            obj = json.loads(content)
            assert "risk_level" not in obj
            audit.append(
                {
                    "split": split_name,
                    "images": item["images"],
                    "image_exists": Path(item["images"][0]).exists(),
                    "assistant": obj,
                }
            )
    audit_path = args.out_dir / "audit_sample5.json"
    audit_path.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")

    summary = {
        "n_scanned": len(records),
        "category_counts": dict(cat_counts),
        "n_train_raw": len(train_raw),
        "n_train_rebalanced": len(train_bal),
        "n_eval": len(eval_raw),
        "n_overlap_grid_dropped": int((sites_df["split"] == "overlap_grid_dropped").sum()),
        "spatial_leaks": leaks,
        "rare_train": sum(1 for r in train_raw if r["category"] == "rare"),
        "rare_eval": sum(1 for r in eval_raw if r["category"] == "rare"),
        "rare_train_rebalanced": sum(1 for r in train_bal if r["category"] == "rare"),
        "outputs": {
            "vlm_train.json": str(train_path),
            "vlm_eval.json": str(eval_path),
            "dataset_info.json": str(info_path),
            "metadata_sites.csv": str(sites_csv),
            "audit_sample5.json": str(audit_path),
        },
        "note": (
            "Current corpus is IRSC/ELDOR-sample (single site AcumulacionAaron2B). "
            "Multi-site 1/3 stratified sampling from full IRSC/ELDOR mosaics is next "
            "after this pipeline is validated."
        ),
    }
    (args.out_dir / "build_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
