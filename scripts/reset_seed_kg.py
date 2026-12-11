#!/usr/bin/env python3
"""
重置 V2 生态监管知识图谱至干净的种子状态（13 个基础实体 + 10 条基础因果边）。

用途：
1. 在录制 Demo（Case 1 -> 2 -> 3A -> 3B -> 3C -> 4 -> 5）或答辩现场演示前，
   一键清除上一次演示中通过工具 6 注入的临时红线规则（如 Flood_Season_Water_Redline_2026），
   确保 Case 3A（旧证豁免）-> Case 3B（新规注入）-> Case 3C（反转裁决）完整可复现。
2. 默认在清除前自动备份当前图谱到 eco_knowledge_graph.last_evolved.json，防止误删已验证状态。

用法：
  python scripts/reset_seed_kg.py --check          # 仅查看当前状态，不修改文件
  python scripts/reset_seed_kg.py --reset          # 重置为干净种子状态（自动备份）
  python scripts/reset_seed_kg.py --reset --no-backup
"""

from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
KG_PATH = BASE_DIR / "data" / "knowledge_graph" / "eco_knowledge_graph.json"
BACKUP_PATH = BASE_DIR / "data" / "knowledge_graph" / "eco_knowledge_graph.last_evolved.json"

SEED_ENTITY_NAMES = {
    "Mining raft",
    "Heavy machinery",
    "Sluice",
    "Building",
    "Vehicles",
    "Gravel mounds",
    "Bare ground",
    "Water bodies",
    "Primary Forest",
    "Type 1 natural regeneration",
    "Type 2 natural regeneration",
    "Agricultural crop",
    "Aquatic ecosystem",
}

SEED_RELATION_KEYS = {
    ("Heavy machinery", "strips_vegetation_into", "Bare ground"),
    ("Heavy machinery", "excavates_and_piles", "Gravel mounds"),
    ("Sluice", "generates_tailings", "Gravel mounds"),
    ("Gravel mounds", "threatens_via_erosion", "Water bodies"),
    ("Bare ground", "accelerates_runoff_into", "Water bodies"),
    ("Mining raft", "directly_pollutes", "Water bodies"),
    ("Water bodies", "transports_pollution_to", "Aquatic ecosystem"),
    ("Building", "supports_illegal_site_near", "Bare ground"),
    ("Building", "encroaches_buffer_of", "Water bodies"),
    ("Vehicles", "supplies_operations_for", "Heavy machinery"),
}


def inspect_kg(kg: dict) -> tuple[list[str], list[dict]]:
    entities = kg.get("entities", {})
    relations = kg.get("relations", [])
    extra_entities = [k for k in entities.keys() if k not in SEED_ENTITY_NAMES]
    extra_relations = [
        r for r in relations
        if (r.get("source"), r.get("relation"), r.get("target")) not in SEED_RELATION_KEYS
    ]
    return extra_entities, extra_relations


def main() -> None:
    parser = argparse.ArgumentParser(description="检查或重置 V2 生态监管种子知识图谱")
    parser.add_argument("--check", action="store_true", help="仅检查当前图谱状态，不写回")
    parser.add_argument("--reset", action="store_true", help="将图谱重置为 13 实体 / 10 关系的干净种子状态")
    parser.add_argument("--no-backup", action="store_true", help="重置时不生成 last_evolved 备份文件")
    parser.add_argument("--kg-path", type=Path, default=KG_PATH, help="知识图谱 JSON 路径")
    args = parser.parse_args()

    if not args.check and not args.reset:
        args.check = True

    if not args.kg_path.exists():
        raise FileNotFoundError(f"未找到知识图谱文件: {args.kg_path}")

    kg = json.loads(args.kg_path.read_text(encoding="utf-8"))
    extra_entities, extra_relations = inspect_kg(kg)

    print(f"图谱路径: {args.kg_path}")
    print(f"当前实体数: {len(kg.get('entities', {}))} (种子基准: {len(SEED_ENTITY_NAMES)})")
    print(f"当前关系数: {len(kg.get('relations', []))} (种子基准: {len(SEED_RELATION_KEYS)})")
    print(f"最后更新时间: {kg.get('metadata', {}).get('last_updated', 'unknown')}")

    if not extra_entities and not extra_relations:
        print("状态: [CLEAN] 当前已是干净的种子知识图谱，可直接演示 Case 3A -> 3B -> 3C。")
        return

    print(f"状态: [EVOLVED] 检测到 {len(extra_entities)} 个动态注入实体、{len(extra_relations)} 条动态注入关系：")
    if extra_entities:
        print("  - 注入实体:", ", ".join(extra_entities))
    for r in extra_relations:
        print(f"  - 注入关系: {r.get('source')} --[{r.get('relation')}]--> {r.get('target')}")

    if args.check and not args.reset:
        print("\n提示: 如需恢复干净种子状态，请运行: python scripts/reset_seed_kg.py --reset")
        return

    if not args.no_backup:
        shutil.copy2(args.kg_path, BACKUP_PATH)
        print(f"\n已备份演进态图谱至: {BACKUP_PATH}")

    cleaned_entities = {
        k: v for k, v in kg.get("entities", {}).items() if k in SEED_ENTITY_NAMES
    }
    cleaned_relations = [
        r for r in kg.get("relations", [])
        if (r.get("source"), r.get("relation"), r.get("target")) in SEED_RELATION_KEYS
    ]

    kg["entities"] = cleaned_entities
    kg["relations"] = cleaned_relations
    kg.setdefault("metadata", {})["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    args.kg_path.write_text(json.dumps(kg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"重置完成！当前图谱已恢复至 {len(cleaned_entities)} 个实体 / {len(cleaned_relations)} 条关系。"
    )


if __name__ == "__main__":
    main()
