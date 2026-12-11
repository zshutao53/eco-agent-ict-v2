#!/usr/bin/env python3
"""
测试 V2 生态解译 VLM 的 OpenAI 兼容 API（云端 4090 本机或 Mac 远程隧道均可直接运行）。

用法 1（批量测 7 张验证集 demo 图并自动对照真值）：
  python3 03_test_vlm_client.py --demo-dir /root/autodl-tmp/ict_v2/demo_images

用法 2（测任意单张本地航拍图）：
  python3 03_test_vlm_client.py --image /path/to/any.jpg

用法 3（从 Mac 连接云端 AutoDL 端口，指定 base-url）：
  python3 03_test_vlm_client.py --base-url http://localhost:6006/v1 --image /path/to/any.jpg
"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import time
from pathlib import Path
from typing import Any

from openai import OpenAI

# 必须与 build_vlm_dataset.py 训练时的 Prompt 完全一致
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


def encode_image_data_url(image_path: Path) -> str:
    mime, _ = mimetypes.guess_type(str(image_path))
    if not mime:
        mime = "image/jpeg"
    b64 = base64.b64encode(image_path.read_bytes()).decode("utf-8")
    return f"data:{mime};base64,{b64}"


def detect_model_name(client: OpenAI, explicit_model: str | None) -> str:
    if explicit_model:
        return explicit_model
    models = client.models.list()
    if models.data:
        return models.data[0].id
    return "Qwen2.5-VL-7B-Instruct"


def call_vlm(client: OpenAI, model_name: str, image_path: Path) -> tuple[str, dict[str, Any] | None, float]:
    t0 = time.time()
    resp = client.chat.completions.create(
        model=model_name,
        temperature=0.0,
        max_tokens=512,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": encode_image_data_url(image_path)}},
                    {"type": "text", "text": VISION_PROMPT},
                ],
            }
        ],
    )
    elapsed = time.time() - t0
    raw = (resp.choices[0].message.content or "").strip()
    cleaned = raw
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.startswith("json"):
            cleaned = cleaned[4:].strip()
    try:
        parsed = json.loads(cleaned)
    except Exception:
        parsed = None
    return raw, parsed, elapsed


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://localhost:6006/v1", help="VLM API 地址")
    ap.add_argument("--api-key", default="none")
    ap.add_argument("--model", default=None, help="留空则自动从 /v1/models 获取")
    ap.add_argument("--image", type=Path, default=None, help="单张图片路径")
    ap.add_argument("--demo-dir", type=Path, default=None, help="demo_images 文件夹路径")
    args = ap.parse_args()

    if not args.image and not args.demo_dir:
        default_demo = Path("/root/autodl-tmp/ict_v2/demo_images")
        if default_demo.exists():
            args.demo_dir = default_demo
        else:
            ap.error("请传入 --image <图片路径> 或 --demo-dir <demo_images目录>")

    client = OpenAI(base_url=args.base_url, api_key=args.api_key)
    model_name = detect_model_name(client, args.model)
    print(f"已连接 API：{args.base_url} | 模型名：{model_name}\n")

    if args.image:
        raw, parsed, elapsed = call_vlm(client, model_name, args.image)
        print(f"图片：{args.image}（耗时 {elapsed:.2f}s）")
        print("模型原始输出：\n" + raw)
        if parsed is not None:
            leak = ("risk_level" in parsed) or ("response_priority" in parsed)
            print(f"\nJSON 解析：成功 | 含违规剧透字段：{leak}")
            print(json.dumps(parsed, ensure_ascii=False, indent=2))
        else:
            print("\nJSON 解析：失败，请检查原始输出！")
        return

    gt_path = args.demo_dir / "ground_truth.json"
    gt_map = json.loads(gt_path.read_text(encoding="utf-8")) if gt_path.exists() else {}
    images = sorted(args.demo_dir.glob("*.jpg"))
    if not images:
        raise FileNotFoundError(f"{args.demo_dir} 下未找到 .jpg 文件")

    ok_json = 0
    ok_dom = 0
    ok_forest = 0
    for img in images:
        raw, parsed, elapsed = call_vlm(client, model_name, img)
        gt_entry = gt_map.get(img.name, {})
        gt = gt_entry.get("ground_truth")
        cat = gt_entry.get("category", "unknown")

        print("=" * 72)
        print(f"[{cat}] {img.name}  (耗时 {elapsed:.2f}s)")
        if parsed is None:
            print("  JSON 解析失败！原始输出：", raw)
            continue

        ok_json += 1
        leak = ("risk_level" in parsed) or ("response_priority" in parsed)
        print("  模型预测：", json.dumps(parsed, ensure_ascii=False))
        if gt:
            print("  真实标注：", json.dumps(gt, ensure_ascii=False))
            dom_match = parsed.get("dominant_class") == gt.get("dominant_class")
            forest_match = parsed.get("is_pure_forest") == gt.get("is_pure_forest")
            ok_dom += int(dom_match)
            ok_forest += int(forest_match)
            print(
                f"  核验 -> 主导类一致: {dom_match} | 纯森林一致: {forest_match} | "
                f"无剧透字段: {not leak}"
            )
            print(
                f"  稀有目标 -> 预测: {parsed.get('rare_small_targets')} | "
                f"真值: {gt.get('rare_small_targets')}"
            )

    print("=" * 72)
    print(
        f"汇总（共 {len(images)} 张）：JSON合规 {ok_json}/{len(images)} | "
        f"主导类一致 {ok_dom}/{len(images)} | 纯森林一致 {ok_forest}/{len(images)}"
    )


if __name__ == "__main__":
    main()
