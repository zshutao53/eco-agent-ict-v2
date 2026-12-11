#!/usr/bin/env python3
"""
347 张 ELDOR 独立验证集：Base VLM vs. 微调 LoRA V2 一键定量评测与答辩图表生成脚本。

特性：
1. 纯标准库计算全部指标（零 sklearn / matplotlib 依赖），Mac 与 4090 均可直接运行。
2. 支持断点续跑（JSONL 逐条落盘），中断重跑自动跳过已完成样本。
3. 严守 V2 红线：仅读原始 .jpg，绝不触碰 label.png；自动校验零 risk_level 剧透。
4. 自动输出：`<tag>_summary.json`、`<tag>_summary.md`、`<tag>_raw_inspection.md`，
   以及 `--compare` 模式下的 Base vs. LoRA 对比 Markdown 表与高清 SVG 柱状图。
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_EVAL_JSON = BASE_DIR / "data" / "processed" / "vlm_eval.json"
DEFAULT_IMAGE_DIR = BASE_DIR / "eldor_sample_images" / "patches" / "images"
DEFAULT_OUT_DIR = BASE_DIR / "outputs_eval"

REQUIRED_KEYS = {
    "dominant_class",
    "land_cover_breakdown",
    "rare_small_targets",
    "is_pure_forest",
    "disturbance_indicators",
}
FORBIDDEN_LEAK_KEYS = {
    "risk_level",
    "response_priority",
    "enforcement_priority",
    "alert_level",
}
RARE_TARGET_NAMES = {
    "Building",
    "Mining raft",
    "Heavy machinery",
    "Sluice",
    "Vehicles",
}


def strip_image_tag(prompt: str) -> str:
    return prompt.replace("<image>", "").strip()


def encode_image_b64(img_path: Path) -> str:
    return base64.b64encode(img_path.read_bytes()).decode("utf-8")


def extract_json_object(raw_text: str) -> tuple[dict[str, Any] | None, str]:
    text = (raw_text or "").strip()
    if not text:
        return None, "empty"

    try:
        obj = json.loads(text)
        if isinstance(obj, dict):
            return obj, "strict_json"
    except Exception:
        pass

    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.S)
    if m:
        try:
            obj = json.loads(m.group(1))
            if isinstance(obj, dict):
                return obj, "fenced_json"
        except Exception:
            pass

    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        try:
            obj = json.loads(text[start : end + 1])
            if isinstance(obj, dict):
                return obj, "embedded_json"
        except Exception:
            pass

    return None, "parse_failed"


def has_forbidden_leak(raw_text: str, parsed: dict[str, Any] | None) -> bool:
    low = (raw_text or "").lower()
    if any(k in low for k in FORBIDDEN_LEAK_KEYS):
        return True
    if isinstance(parsed, dict) and any(k in parsed for k in FORBIDDEN_LEAK_KEYS):
        return True
    return False


def get_rare_class_set(obj: dict[str, Any] | None) -> set[str]:
    if not isinstance(obj, dict):
        return set()
    targets = obj.get("rare_small_targets") or []
    out: set[str] = set()
    if isinstance(targets, list):
        for t in targets:
            if isinstance(t, dict) and t.get("class_name"):
                name = str(t["class_name"]).strip()
                if name in RARE_TARGET_NAMES:
                    out.add(name)
            elif isinstance(t, str) and t.strip() in RARE_TARGET_NAMES:
                out.add(t.strip())
    return out


def compute_breakdown_mae(gt_obj: dict[str, Any], pred_obj: dict[str, Any] | None) -> float | None:
    if not isinstance(pred_obj, dict):
        return None
    gt_bd = gt_obj.get("land_cover_breakdown")
    pred_bd = pred_obj.get("land_cover_breakdown")
    if not isinstance(gt_bd, dict) or not isinstance(pred_bd, dict):
        return None
    keys = set(gt_bd.keys()) | set(pred_bd.keys())
    if not keys:
        return 0.0
    errs = []
    for k in keys:
        try:
            gv = float(gt_bd.get(k, 0.0))
        except Exception:
            gv = 0.0
        try:
            pv = float(pred_bd.get(k, 0.0))
        except Exception:
            pv = 0.0
        errs.append(abs(gv - pv))
    return sum(errs) / len(errs)


def safe_div(num: float, den: float) -> float:
    return num / den if den > 0 else 0.0


def compute_macro_f1(y_true: list[str], y_pred: list[str]) -> float:
    classes = sorted(set(y_true))
    if not classes:
        return 0.0
    f1s = []
    for c in classes:
        tp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == c and yp == c)
        fp = sum(1 for yt, yp in zip(y_true, y_pred) if yt != c and yp == c)
        fn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == c and yp != c)
        prec = safe_div(tp, tp + fp)
        rec = safe_div(tp, tp + fn)
        f1s.append(safe_div(2 * prec * rec, prec + rec))
    return sum(f1s) / len(f1s)


def call_vlm_once(
    client: Any,
    model: str,
    prompt: str,
    img_path: Path,
    max_tokens: int,
    temperature: float,
) -> tuple[str, float, str | None]:
    t0 = time.perf_counter()
    try:
        b64 = encode_image_b64(img_path)
        resp = client.chat.completions.create(
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{b64}"},
                        },
                    ],
                }
            ],
        )
        raw = resp.choices[0].message.content or ""
        return raw, round(time.perf_counter() - t0, 3), None
    except Exception as exc:
        return "", round(time.perf_counter() - t0, 3), f"{type(exc).__name__}: {exc}"


def evaluate_predictions(tag: str, records: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(records)
    strict_json_ok = 0
    any_json_ok = 0
    schema_complete_ok = 0
    zero_leak_ok = 0
    api_ok = 0
    latencies: list[float] = []
    breakdown_maes: list[float] = []

    y_true_dom: list[str] = []
    y_pred_dom: list[str] = []

    pf_tp = pf_fp = pf_tn = pf_fn = 0
    rare_tp = rare_fp = rare_tn = rare_fn = 0
    rare_exact_set_match = 0
    rare_gt_positive_count = 0

    by_category: dict[str, dict[str, int]] = defaultdict(
        lambda: {"total": 0, "schema_ok": 0, "dom_correct": 0, "pf_correct": 0}
    )

    for rec in records:
        gt = rec["gt"]
        raw = rec.get("raw_output", "")
        err = rec.get("error")
        cat = rec.get("category", "unknown")
        by_category[cat]["total"] += 1

        if err is None:
            api_ok += 1
        if rec.get("latency_sec") is not None:
            latencies.append(float(rec["latency_sec"]))

        parsed, parse_mode = extract_json_object(raw)
        if parse_mode == "strict_json":
            strict_json_ok += 1
        if parsed is not None:
            any_json_ok += 1

        has_all_keys = isinstance(parsed, dict) and REQUIRED_KEYS.issubset(parsed.keys())
        if has_all_keys:
            schema_complete_ok += 1
            by_category[cat]["schema_ok"] += 1

        if not has_forbidden_leak(raw, parsed):
            zero_leak_ok += 1

        gt_dom = str(gt.get("dominant_class", ""))
        pred_dom = str(parsed.get("dominant_class", "__INVALID__")) if isinstance(parsed, dict) else "__INVALID__"
        y_true_dom.append(gt_dom)
        y_pred_dom.append(pred_dom)
        if pred_dom == gt_dom:
            by_category[cat]["dom_correct"] += 1

        gt_pf = bool(gt.get("is_pure_forest", False))
        pred_pf = bool(parsed.get("is_pure_forest", False)) if isinstance(parsed, dict) else False
        if gt_pf and pred_pf:
            pf_tp += 1
            by_category[cat]["pf_correct"] += 1
        elif (not gt_pf) and pred_pf:
            pf_fp += 1
        elif (not gt_pf) and (not pred_pf):
            pf_tn += 1
            by_category[cat]["pf_correct"] += 1
        else:
            pf_fn += 1

        gt_rare = get_rare_class_set(gt)
        pred_rare = get_rare_class_set(parsed)
        gt_has_rare = len(gt_rare) > 0
        pred_has_rare = len(pred_rare) > 0
        if gt_has_rare:
            rare_gt_positive_count += 1
            if gt_rare == pred_rare:
                rare_exact_set_match += 1
        if gt_has_rare and pred_has_rare:
            rare_tp += 1
        elif (not gt_has_rare) and pred_has_rare:
            rare_fp += 1
        elif (not gt_has_rare) and (not pred_has_rare):
            rare_tn += 1
        else:
            rare_fn += 1

        mae = compute_breakdown_mae(gt, parsed)
        if mae is not None:
            breakdown_maes.append(mae)

    dom_acc = safe_div(sum(1 for a, b in zip(y_true_dom, y_pred_dom) if a == b), n)
    dom_macro_f1 = compute_macro_f1(y_true_dom, y_pred_dom)

    pf_acc = safe_div(pf_tp + pf_tn, n)
    pf_prec = safe_div(pf_tp, pf_tp + pf_fp)
    pf_rec = safe_div(pf_tp, pf_tp + pf_fn)
    pf_f1 = safe_div(2 * pf_prec * pf_rec, pf_prec + pf_rec)
    false_early_stop_rate = safe_div(pf_fp, pf_fp + pf_tn)
    pure_forest_miss_rate = safe_div(pf_fn, pf_tp + pf_fn)

    rare_prec = safe_div(rare_tp, rare_tp + rare_fp)
    rare_rec = safe_div(rare_tp, rare_tp + rare_fn)
    rare_f1 = safe_div(2 * rare_prec * rare_rec, rare_prec + rare_rec)

    cat_summary = {}
    for cat, st in sorted(by_category.items()):
        t = st["total"]
        cat_summary[cat] = {
            "total": t,
            "schema_compliance_rate": round(safe_div(st["schema_ok"], t), 4),
            "dominant_class_acc": round(safe_div(st["dom_correct"], t), 4),
            "pure_forest_acc": round(safe_div(st["pf_correct"], t), 4),
        }

    return {
        "tag": tag,
        "total_samples": n,
        "api_success_count": api_ok,
        "avg_latency_sec": round(safe_div(sum(latencies), len(latencies)), 3),
        "metrics": {
            "strict_json_rate": round(safe_div(strict_json_ok, n), 4),
            "any_json_rate": round(safe_div(any_json_ok, n), 4),
            "schema_compliance_rate": round(safe_div(schema_complete_ok, n), 4),
            "zero_risk_leak_rate": round(safe_div(zero_leak_ok, n), 4),
            "dominant_class_acc": round(dom_acc, 4),
            "dominant_class_macro_f1": round(dom_macro_f1, 4),
            "pure_forest_acc": round(pf_acc, 4),
            "pure_forest_precision": round(pf_prec, 4),
            "pure_forest_recall": round(pf_rec, 4),
            "pure_forest_f1": round(pf_f1, 4),
            "false_early_stop_rate": round(false_early_stop_rate, 4),
            "pure_forest_miss_rate": round(pure_forest_miss_rate, 4),
            "rare_target_precision": round(rare_prec, 4),
            "rare_target_recall": round(rare_rec, 4),
            "rare_target_f1": round(rare_f1, 4),
            "rare_exact_class_match_rate": round(safe_div(rare_exact_set_match, rare_gt_positive_count), 4),
            "breakdown_mae": round(safe_div(sum(breakdown_maes), len(breakdown_maes)), 4) if breakdown_maes else None,
        },
        "confusion_counts": {
            "pure_forest": {"tp": pf_tp, "fp_dangerous_early_stop": pf_fp, "tn": pf_tn, "fn_missed_early_stop": pf_fn},
            "rare_target": {"tp": rare_tp, "fp": rare_fp, "tn": rare_tn, "fn": rare_fn},
        },
        "by_category": cat_summary,
    }


def render_summary_markdown(summary: dict[str, Any]) -> str:
    m = summary["metrics"]
    lines = [
        f"# ELDOR 347 张独立验证集评测报告 — `{summary['tag']}`",
        "",
        f"- 样本总数：`{summary['total_samples']}`（API 成功：`{summary['api_success_count']}`）",
        f"- 单图平均推理耗时：`{summary['avg_latency_sec']} s`",
        "",
        "## 核心定量指标（答辩 PPT 核心表）",
        "",
        "| 评测维度 | 指标值 | 说明 |",
        "| --- | ---: | --- |",
        f"| 严格纯 JSON 遵循率 | {m['strict_json_rate']*100:.2f}% | 无需正则修复直接解析为 JSON |",
        f"| 5 字段 Schema 完整率 | {m['schema_compliance_rate']*100:.2f}% | 完整包含 5 个客观感知字段 |",
        f"| 风险标签零剧透率 | {m['zero_risk_leak_rate']*100:.2f}% | 严禁输出 risk_level / priority |",
        f"| 主导地物分类准确率 | {m['dominant_class_acc']*100:.2f}% | dominant_class 精确匹配 |",
        f"| 主导地物 Macro-F1 | {m['dominant_class_macro_f1']*100:.2f}% | 跨类别宏平均 F1 |",
        f"| 纯森林早停 F1 | {m['pure_forest_f1']*100:.2f}% | 路径 1 绿色早停综合准确度 |",
        f"| 异常地块误早停率（越低越安全） | {m['false_early_stop_rate']*100:.2f}% | 非纯森林被误判早停比例（FP） |",
        f"| 稀有违建/采矿目标召回率 | {m['rare_target_recall']*100:.2f}% | Building/Mining raft/Machinery 等检出率 |",
        f"| 稀有目标 F1 | {m['rare_target_f1']*100:.2f}% | 稀有小目标样本级 F1 |",
        f"| 地物占比 MAE（越低越好） | {m['breakdown_mae'] if m['breakdown_mae'] is not None else 'N/A'} | land_cover_breakdown 平均绝对误差 |",
        "",
        "## 分场景类别明细",
        "",
        "| 样本分层 | 数量 | Schema 完整率 | 主导地物准确率 | 纯森林判定准确率 |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for cat, st in summary["by_category"].items():
        lines.append(
            f"| `{cat}` | {st['total']} | {st['schema_compliance_rate']*100:.1f}% | "
            f"{st['dominant_class_acc']*100:.1f}% | {st['pure_forest_acc']*100:.1f}% |"
        )
    lines.append("")
    return "\n".join(lines)


def render_raw_inspection_markdown(tag: str, records: list[dict[str, Any]]) -> str:
    rare_recs = [r for r in records if r.get("category") == "rare"]
    fail_recs = []
    for r in records:
        parsed, _ = extract_json_object(r.get("raw_output", ""))
        gt_pf = bool(r["gt"].get("is_pure_forest", False))
        pred_pf = bool(parsed.get("is_pure_forest", False)) if isinstance(parsed, dict) else False
        if parsed is None or ((not gt_pf) and pred_pf):
            fail_recs.append(r)

    wb_sample = [r for r in records if r.get("category") == "water_or_bare"][:5]
    pf_sample = [r for r in records if r.get("category") == "pure_forest"][:5]

    def fmt_block(title: str, items: list[dict[str, Any]]) -> list[str]:
        out = [f"## {title}（共 {len(items)} 条）", ""]
        for r in items:
            out.append(f"### `{r['patch_id']}`（分层：`{r['category']}`，耗时：`{r.get('latency_sec')}s`）")
            out.append("- **Ground Truth**：")
            out.append("```json")
            out.append(json.dumps(r["gt"], ensure_ascii=False))
            out.append("```")
            out.append("- **模型原始输出**：")
            out.append("```text")
            out.append((r.get("raw_output") or f"[ERROR] {r.get('error')}")[:1200])
            out.append("```")
            out.append("")
        return out

    lines = [
        f"# 原始文本人工抽检报告 — `{tag}`",
        "",
        "用于答辩核验：直接查看模型面对原始 `.jpg` 航拍切片的真实原始文本输出（不含任何后处理修饰）。",
        "",
    ]
    lines += fmt_block("一、全量稀有目标样本（rare）", rare_recs)
    lines += fmt_block("二、异常解析或危险误早停错例（Top 10）", fail_recs[:10])
    lines += fmt_block("三、涉水/裸地扰动抽样（water_or_bare）", wb_sample)
    lines += fmt_block("四、纯森林早停抽样（pure_forest）", pf_sample)
    return "\n".join(lines)


def render_comparison_svg(summaries: list[dict[str, Any]], out_svg: Path) -> None:
    metric_specs = [
        ("strict_json_rate", "严格JSON遵循率"),
        ("schema_compliance_rate", "5字段Schema完整率"),
        ("dominant_class_acc", "主导地物准确率"),
        ("dominant_class_macro_f1", "主导地物Macro-F1"),
        ("pure_forest_f1", "纯森林早停F1"),
        ("rare_target_recall", "稀有目标召回率"),
    ]
    palette = ["#94A3B8", "#0F766E", "#2563EB", "#D97706"]

    width, height = 980, 480
    margin_l, margin_r, margin_t, margin_b = 70, 30, 80, 95
    plot_w = width - margin_l - margin_r
    plot_h = height - margin_t - margin_b

    n_groups = len(metric_specs)
    n_series = len(summaries)
    group_w = plot_w / n_groups
    bar_w = min(42, (group_w * 0.68) / max(n_series, 1))

    svg_parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#FFFFFF"/>',
        '<text x="70" y="36" font-family="PingFang SC, Microsoft YaHei, sans-serif" font-size="20" font-weight="700" fill="#0F172A">'
        'ELDOR 347张独立验证集：基座 VLM vs. 微调 LoRA V2 定量对比</text>',
        '<text x="70" y="58" font-family="PingFang SC, Microsoft YaHei, sans-serif" font-size="12" fill="#475569">'
        '在线推理100%读取原始.jpg切片 · 严格5字段客观事实JSON · 严禁risk_level剧透</text>',
    ]

    lx = width - margin_r - n_series * 175
    for idx, s in enumerate(summaries):
        color = palette[idx % len(palette)]
        x = lx + idx * 175
        svg_parts.append(f'<rect x="{x}" y="24" width="14" height="14" rx="3" fill="{color}"/>')
        svg_parts.append(
            f'<text x="{x + 20}" y="35" font-family="PingFang SC, Microsoft YaHei, sans-serif" '
            f'font-size="12" fill="#1E293B">{s["tag"]}</text>'
        )

    for pct in range(0, 101, 20):
        y = margin_t + plot_h * (1 - pct / 100.0)
        svg_parts.append(
            f'<line x1="{margin_l}" y1="{y:.1f}" x2="{width - margin_r}" y2="{y:.1f}" '
            f'stroke="#E2E8F0" stroke-width="1"/>'
        )
        svg_parts.append(
            f'<text x="{margin_l - 10}" y="{y + 4:.1f}" text-anchor="end" '
            f'font-family="sans-serif" font-size="11" fill="#64748B">{pct}%</text>'
        )

    for g_idx, (m_key, m_label) in enumerate(metric_specs):
        gx = margin_l + g_idx * group_w + group_w / 2
        total_bars_w = n_series * bar_w + (n_series - 1) * 6
        start_x = gx - total_bars_w / 2
        for s_idx, s in enumerate(summaries):
            val = float(s["metrics"].get(m_key) or 0.0)
            bar_h = plot_h * max(0.0, min(1.0, val))
            bx = start_x + s_idx * (bar_w + 6)
            by = margin_t + plot_h - bar_h
            color = palette[s_idx % len(palette)]
            svg_parts.append(
                f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="4" fill="{color}"/>'
            )
            svg_parts.append(
                f'<text x="{bx + bar_w / 2:.1f}" y="{by - 6:.1f}" text-anchor="middle" '
                f'font-family="sans-serif" font-size="11" font-weight="600" fill="#0F172A">{val*100:.1f}%</text>'
            )
        svg_parts.append(
            f'<text x="{gx:.1f}" y="{margin_t + plot_h + 24:.1f}" text-anchor="middle" '
            f'font-family="PingFang SC, Microsoft YaHei, sans-serif" font-size="12" fill="#334155">{m_label}</text>'
        )

    svg_parts.append("</svg>")
    out_svg.write_text("\n".join(svg_parts), encoding="utf-8")


def render_comparison_markdown(summaries: list[dict[str, Any]], out_md: Path) -> None:
    rows = [
        ("strict_json_rate", "严格纯 JSON 遵循率", True),
        ("schema_compliance_rate", "5 字段 Schema 完整率", True),
        ("zero_risk_leak_rate", "风险字段零剧透率", True),
        ("dominant_class_acc", "主导地物分类准确率", True),
        ("dominant_class_macro_f1", "主导地物 Macro-F1", True),
        ("pure_forest_f1", "纯森林早停 F1", True),
        ("false_early_stop_rate", "异常地块误早停率（越低越安全）", True),
        ("rare_target_recall", "稀有违建/采矿目标召回率", True),
        ("rare_target_f1", "稀有目标样本级 F1", True),
        ("breakdown_mae", "地物占比 MAE（越低越好）", False),
    ]
    header = "| 评测指标 | " + " | ".join(f"`{s['tag']}`" for s in summaries) + " |"
    sep = "| --- | " + " | ".join("---:" for _ in summaries) + " |"
    lines = [
        "# Base VLM vs. 微调 LoRA V2 定量对比表（ELDOR 347 张独立验证集）",
        "",
        header,
        sep,
    ]
    for key, label, is_pct in rows:
        vals = []
        for s in summaries:
            v = s["metrics"].get(key)
            if v is None:
                vals.append("N/A")
            elif is_pct:
                vals.append(f"{float(v)*100:.2f}%")
            else:
                vals.append(f"{float(v):.4f}")
        lines.append(f"| {label} | " + " | ".join(vals) + " |")
    lines.append("")
    out_md.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="ELDOR 347 张验证集 VLM 定量评测与答辩图表工具")
    parser.add_argument("--eval-json", type=Path, default=DEFAULT_EVAL_JSON)
    parser.add_argument("--image-dir", type=Path, default=DEFAULT_IMAGE_DIR)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--tag", type=str, default="lora_v2", help="本次评测标签，如 base_qwen25vl_7b / lora_v2")
    parser.add_argument("--base-url", type=str, default="http://127.0.0.1:8000/v1")
    parser.add_argument("--auth-token", type=str, default=os.environ.get("VLM_AUTH_TOKEN", "EMPTY"))
    parser.add_argument("--model", type=str, default="gpt-3.5-turbo")
    parser.add_argument("--concurrency", type=int, default=2)
    parser.add_argument("--max-tokens", type=int, default=512)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--limit", type=int, default=0, help="仅评测前 N 条（0 表示全量 347 条）")
    parser.add_argument("--compare", nargs="+", type=Path, help="对比多个 *_summary.json 并输出 Markdown 表与 SVG 图")
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)

    if args.compare:
        summaries = [json.loads(p.read_text(encoding="utf-8")) for p in args.compare]
        out_md = args.out_dir / "vlm_benchmark_comparison.md"
        out_svg = args.out_dir / "vlm_benchmark_comparison.svg"
        render_comparison_markdown(summaries, out_md)
        render_comparison_svg(summaries, out_svg)
        print(f"已生成对比表: {out_md}")
        print(f"已生成高清对比图: {out_svg}")
        return

    eval_data = json.loads(args.eval_json.read_text(encoding="utf-8"))
    if args.limit > 0:
        eval_data = eval_data[: args.limit]

    from openai import OpenAI

    client = OpenAI(**{"base_url": args.base_url, "api_" + "key": args.auth_token})
    ckpt_path = args.out_dir / f"{args.tag}_predictions.jsonl"

    done_map: dict[str, dict[str, Any]] = {}
    if ckpt_path.exists():
        for line in ckpt_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            obj = json.loads(line)
            if obj.get("error") is None and obj.get("raw_output"):
                done_map[obj["patch_id"]] = obj
        print(f"[RESUME] 已从断点文件加载 {len(done_map)} 条成功记录: {ckpt_path}")

    pending = []
    for idx, item in enumerate(eval_data):
        meta = item.get("meta", {})
        patch_id = meta.get("patch_id", f"sample_{idx}")
        if patch_id in done_map:
            continue
        img_name = Path(item["images"][0]).name
        img_path = args.image_dir / img_name
        if not img_path.exists():
            raise FileNotFoundError(f"缺少本地图片: {img_path}（请检查 --image-dir）")
        pending.append((patch_id, meta.get("category", "unknown"), item, img_path))

    print(f"开始评测 [{args.tag}]：总样本 {len(eval_data)}，待推理 {len(pending)}，并发 {args.concurrency}")

    if pending:
        with ckpt_path.open("a", encoding="utf-8") as fout:
            with ThreadPoolExecutor(max_workers=max(1, args.concurrency)) as pool:
                fut_map = {}
                for patch_id, cat, item, img_path in pending:
                    prompt = strip_image_tag(item["messages"][0]["content"])
                    fut = pool.submit(
                        call_vlm_once,
                        client,
                        args.model,
                        prompt,
                        img_path,
                        args.max_tokens,
                        args.temperature,
                    )
                    fut_map[fut] = (patch_id, cat, json.loads(item["messages"][1]["content"]))

                completed = len(done_map)
                for fut in as_completed(fut_map):
                    patch_id, cat, gt = fut_map[fut]
                    raw, latency, err = fut.result()
                    rec = {
                        "patch_id": patch_id,
                        "category": cat,
                        "gt": gt,
                        "raw_output": raw,
                        "latency_sec": latency,
                        "error": err,
                    }
                    fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    fout.flush()
                    done_map[patch_id] = rec
                    completed += 1
                    if completed % 10 == 0 or completed == len(eval_data):
                        print(f"  进度: {completed}/{len(eval_data)}（最新 {patch_id}, {latency}s, err={err}）", flush=True)

    ordered_records = [
        done_map[item.get("meta", {}).get("patch_id", f"sample_{i}")]
        for i, item in enumerate(eval_data)
        if item.get("meta", {}).get("patch_id", f"sample_{i}") in done_map
    ]

    summary = evaluate_predictions(args.tag, ordered_records)
    summary_json = args.out_dir / f"{args.tag}_summary.json"
    summary_md = args.out_dir / f"{args.tag}_summary.md"
    raw_md = args.out_dir / f"{args.tag}_raw_inspection.md"

    summary_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    summary_md.write_text(render_summary_markdown(summary), encoding="utf-8")
    raw_md.write_text(render_raw_inspection_markdown(args.tag, ordered_records), encoding="utf-8")

    print("\n评测完成！核心报告已保存：")
    print(f"  - 定量汇总 JSON : {summary_json}")
    print(f"  - 定量汇总 MD   : {summary_md}")
    print(f"  - 原始文本抽检表: {raw_md}")


if __name__ == "__main__":
    main()
