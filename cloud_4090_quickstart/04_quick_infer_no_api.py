#!/usr/bin/env python3
"""
备用脚本：不启动 API 服务，直接用 transformers + peft 在云端 4090 上本地推理（单图或整目录）。

用法：
  python3 04_quick_infer_no_api.py --demo-dir /root/autodl-tmp/ict_v2/demo_images
  python3 04_quick_infer_no_api.py --image /path/to/test.jpg
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import torch
from peft import PeftModel
from PIL import Image
from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration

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


def default_work_dir() -> Path:
    if Path("/root/autodl-tmp").exists():
        return Path("/root/autodl-tmp/ict_v2")
    return Path.home() / "ict_v2"


def infer_one(model, processor, image_path: Path) -> tuple[str, float]:
    img = Image.open(image_path).convert("RGB")
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "image", "image": img},
                {"type": "text", "text": VISION_PROMPT},
            ],
        }
    ]
    text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = processor(text=[text], images=[img], return_tensors="pt").to(model.device)

    t0 = time.time()
    with torch.no_grad():
        out_ids = model.generate(
            **inputs,
            max_new_tokens=512,
            do_sample=False,
        )
    elapsed = time.time() - t0
    gen_ids = out_ids[:, inputs.input_ids.shape[1] :]
    raw = processor.batch_decode(gen_ids, skip_special_tokens=True)[0].strip()
    return raw, elapsed


def main() -> None:
    wd = default_work_dir()
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-model", type=Path, default=wd / "models/Qwen2.5-VL-7B-Instruct")
    ap.add_argument("--adapter-dir", type=Path, default=wd / "eco_vlm_lora_v2")
    ap.add_argument("--image", type=Path, default=None)
    ap.add_argument("--demo-dir", type=Path, default=wd / "demo_images")
    args = ap.parse_args()

    print(f"加载基座模型：{args.base_model}")
    processor = AutoProcessor.from_pretrained(
        str(args.base_model),
        max_pixels=262144,
        trust_remote_code=True,
    )
    base_model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
        str(args.base_model),
        torch_dtype=torch.bfloat16,
        device_map="auto",
        use_kernels=False,
        trust_remote_code=True,
    )
    print(f"挂载 LoRA 权重：{args.adapter_dir}")
    model = PeftModel.from_pretrained(base_model, str(args.adapter_dir))
    model.eval()
    print("模型加载完成！\n")

    if args.image:
        raw, elapsed = infer_one(model, processor, args.image)
        print(f"图片：{args.image}（耗时 {elapsed:.2f}s）")
        print("模型输出：\n" + raw)
        return

    gt_path = args.demo_dir / "ground_truth.json"
    gt_map = json.loads(gt_path.read_text(encoding="utf-8")) if gt_path.exists() else {}
    for img_path in sorted(args.demo_dir.glob("*.jpg")):
        raw, elapsed = infer_one(model, processor, img_path)
        print("=" * 72)
        print(f"{img_path.name}（耗时 {elapsed:.2f}s）")
        print("模型预测：", raw)
        if img_path.name in gt_map:
            print("真实标注：", json.dumps(gt_map[img_path.name]["ground_truth"], ensure_ascii=False))


if __name__ == "__main__":
    main()
