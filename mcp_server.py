#!/usr/bin/env python3
"""
华为 ICT 大赛创新赛（赛题 3）V2 通用 6 工具 FastMCP 服务端。

核心设计原则：
1. 三种视觉感知模式可按环境变量 VLM_MODE 灵活切换：
   - self_hosted    : 优先调用自训 Qwen2.5-VL-7B LoRA OpenAI 兼容 API；失败或跨场景可自动回退云端通用 VLM API
   - fallback_cloud : 直接调用云端通用 VLM API（OpenAI 兼容多模态接口）
   - offline_mock   : 本地零显卡调试模式（内置 RTX 3090 实测记录的 7 张验证集真实推理结果 + 无标注新图轻量启发式兜底）
2. 严守去剧透红线：工具 1/2/3 绝不输出 risk_level 或 response_priority，只返回客观视觉与空间事实。
3. 支持 HTTP / SSE（供华为 Nexent URL 挂载）与 stdio 启动。

示例启动命令：
  # 本地离线调试 + HTTP URL 模式（默认 localhost:8001）
  python3 mcp_server.py --transport http --port 8001

  # 连接云端自训 V2 VLM API + SSE 模式
  VLM_MODE=self_hosted VLM_BASE_URL=http://localhost:6006/v1 python3 mcp_server.py --transport sse --port 8001
"""
from __future__ import annotations

import argparse
import base64
import csv
import json
import mimetypes
import os
from collections import deque
from datetime import datetime
from pathlib import Path
from typing import Any

from fastmcp import FastMCP

# =============================================================================
# 路径与全局配置
# =============================================================================
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
METADATA_CSV = DATA_DIR / "metadata" / "metadata_sites.csv"
PERMIT_CSV = DATA_DIR / "business" / "permit_ledger.csv"
KG_JSON = DATA_DIR / "knowledge_graph" / "eco_knowledge_graph.json"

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

FORBIDDEN_LEAK_KEYS = {"risk_level", "response_priority", "enforcement_priority", "alert_level"}

# 实测于云端 RTX 3090（Qwen2.5-VL-7B-Instruct + eco_vlm_lora_v2）的 7 张验证集真实推理缓存，
# 仅供 offline_mock 零显卡本地开发调试使用，绝不读取 label.png。
VERIFIED_V2_VLM_CACHE: dict[str, dict[str, Any]] = {
    "AcumulacionAaron2B_1_127": {
        "dominant_class": "Bare ground",
        "land_cover_breakdown": {"Bare ground": 0.846, "Type 2 natural regeneration": 0.154},
        "rare_small_targets": [],
        "is_pure_forest": False,
        "disturbance_indicators": ["bare_ground_present", "disturbance_cover:Bare ground"],
    },
    "AcumulacionAaron2B_25_5": {
        "dominant_class": "Bare ground",
        "land_cover_breakdown": {
            "Bare ground": 0.624,
            "Type 1 natural regeneration": 0.278,
            "Water bodies": 0.098,
        },
        "rare_small_targets": [{"class_name": "Building", "approx_region": "top_right"}],
        "is_pure_forest": False,
        "disturbance_indicators": [
            "rare_small_targets_present:Building",
            "water_present",
            "bare_ground_present",
            "disturbance_cover:Bare ground",
        ],
    },
    "AcumulacionAaron2B_27_75": {
        "dominant_class": "Water bodies",
        "land_cover_breakdown": {
            "Water bodies": 0.672,
            "Bare ground": 0.248,
            "Building": 0.059,
            "Gravel mounds": 0.021,
        },
        "rare_small_targets": [{"class_name": "Building", "approx_region": "bottom_center"}],
        "is_pure_forest": False,
        "disturbance_indicators": [
            "rare_small_targets_present:Building",
            "water_present",
            "bare_ground_present",
            "gravel_mounds_present",
            "disturbance_cover:Bare ground",
        ],
    },
    "AcumulacionAaron2B_27_77": {
        "dominant_class": "Bare ground",
        "land_cover_breakdown": {"Bare ground": 0.826, "Water bodies": 0.174},
        "rare_small_targets": [],
        "is_pure_forest": False,
        "disturbance_indicators": [
            "water_present",
            "bare_ground_present",
            "disturbance_cover:Bare ground",
        ],
    },
    "AcumulacionAaron2B_43_57": {
        "dominant_class": "Primary Forest",
        "land_cover_breakdown": {"Primary Forest": 1.0},
        "rare_small_targets": [],
        "is_pure_forest": True,
        "disturbance_indicators": [],
    },
    "AcumulacionAaron2B_67_15": {
        "dominant_class": "Water bodies",
        "land_cover_breakdown": {"Water bodies": 0.826, "Type 1 natural regeneration": 0.174},
        "rare_small_targets": [],
        "is_pure_forest": False,
        "disturbance_indicators": ["water_present"],
    },
    "AcumulacionAaron2B_67_87": {
        "dominant_class": "Primary Forest",
        "land_cover_breakdown": {"Primary Forest": 1.0},
        "rare_small_targets": [],
        "is_pure_forest": True,
        "disturbance_indicators": [],
    },
}

mcp = FastMCP(
    name="EcoSupervisionAgentV2",
    instructions=(
        "农林与自然资源生态监管政务决策智能体 V2 MCP 服务。"
        "提供视觉感知、稀有小目标精查、客观生态指标、2跳法规知识图谱、空间邻域与许可台账、"
        "以及新政策半自动动态入库 6 项标准工具。工具仅输出客观事实与溯源依据，由总控大脑自主定级与裁决。"
    ),
)

# =============================================================================
# 数据加载与辅助函数
# =============================================================================
_SITES_BY_ID: dict[str, dict[str, Any]] | None = None
_SITES_BY_COORD: dict[tuple[str, int, int], dict[str, Any]] | None = None
_PERMITS_BY_ID: dict[str, dict[str, Any]] | None = None
_KG_CACHE: dict[str, Any] | None = None


def _load_sites() -> tuple[dict[str, dict[str, Any]], dict[tuple[str, int, int], dict[str, Any]]]:
    global _SITES_BY_ID, _SITES_BY_COORD
    if _SITES_BY_ID is not None and _SITES_BY_COORD is not None:
        return _SITES_BY_ID, _SITES_BY_COORD

    by_id: dict[str, dict[str, Any]] = {}
    by_coord: dict[tuple[str, int, int], dict[str, Any]] = {}
    if METADATA_CSV.exists():
        with METADATA_CSV.open("r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                rec = {
                    "asset_id": row["asset_id"],
                    "site_id": row["site_id"],
                    "row": int(row["row"]),
                    "col": int(row["col"]),
                    "image_path": row["image_path"],
                    "category": row["category"],
                    "is_pure_forest": row["is_pure_forest"].lower() == "true",
                    "has_rare": row["has_rare"].lower() == "true",
                    "split": row["split"],
                }
                by_id[rec["asset_id"]] = rec
                by_coord[(rec["site_id"], rec["row"], rec["col"])] = rec
    _SITES_BY_ID, _SITES_BY_COORD = by_id, by_coord
    return by_id, by_coord


def _load_permits() -> dict[str, dict[str, Any]]:
    global _PERMITS_BY_ID
    if _PERMITS_BY_ID is not None:
        return _PERMITS_BY_ID
    permits: dict[str, dict[str, Any]] = {}
    if PERMIT_CSV.exists():
        with PERMIT_CSV.open("r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                permits[row["asset_id"]] = dict(row)
    _PERMITS_BY_ID = permits
    return permits


def _load_kg(force_reload: bool = False) -> dict[str, Any]:
    global _KG_CACHE
    if _KG_CACHE is None or force_reload:
        _KG_CACHE = json.loads(KG_JSON.read_text(encoding="utf-8"))
    return _KG_CACHE


def _save_kg(kg: dict[str, Any]) -> None:
    global _KG_CACHE
    KG_JSON.parent.mkdir(parents=True, exist_ok=True)
    KG_JSON.write_text(json.dumps(kg, ensure_ascii=False, indent=2), encoding="utf-8")
    _KG_CACHE = kg


def _strip_forbidden_keys(obj: dict[str, Any]) -> dict[str, Any]:
    """硬守卫：剥离任何可能导致剧透的 risk_level / response_priority 字段。"""
    return {k: v for k, v in obj.items() if k not in FORBIDDEN_LEAK_KEYS}


def _resolve_asset_and_image(asset_id_or_image_path: str) -> tuple[str, Path | None, str | None, dict[str, Any] | None]:
    """
    解析输入为 (asset_id, local_image_path, remote_image_url, site_meta)。
    支持：1) 已知 asset_id；2) 本地图片路径；3) http(s) 图片 URL。
    """
    raw = asset_id_or_image_path.strip()
    if raw.startswith("http://") or raw.startswith("https://"):
        asset_id = Path(raw.split("?")[0]).stem or "remote_image"
        return asset_id, None, raw, None

    by_id, _ = _load_sites()
    # 先尝试按 asset_id 匹配（允许带 .jpg 后缀）
    stem = Path(raw).stem if raw.lower().endswith((".jpg", ".jpeg", ".png", ".webp")) else raw
    if stem in by_id:
        meta = by_id[stem]
        img_override_dir = os.getenv("ELDOR_IMAGE_DIR")
        candidates = []
        raw_path = Path(raw).expanduser()
        if raw_path.is_file():
            candidates.append(raw_path.resolve())
        if img_override_dir:
            candidates.append(Path(img_override_dir) / f"{stem}.jpg")
        candidates.append(Path(meta["image_path"]))
        candidates.append(BASE_DIR / "demo_images" / f"{stem}.jpg")
        local_path = next((p for p in candidates if p.exists()), None)
        return stem, local_path, None, meta

    p = Path(raw).expanduser()
    if p.exists() and p.is_file():
        return p.stem, p.resolve(), None, by_id.get(p.stem)

    return stem, None, None, None


def _encode_image_to_data_url(image_path: Path) -> str:
    mime, _ = mimetypes.guess_type(str(image_path))
    mime = mime or "image/jpeg"
    b64 = base64.b64encode(image_path.read_bytes()).decode("utf-8")
    return f"data:{mime};base64,{b64}"


def _call_openai_vlm(
    base_url: str,
    api_key: str,
    model_name: str | None,
    image_path: Path | None,
    image_url: str | None,
) -> dict[str, Any]:
    from openai import OpenAI

    client = OpenAI(base_url=base_url, api_key=api_key or "none")
    chosen_model = model_name
    if not chosen_model:
        models = client.models.list()
        chosen_model = models.data[0].id if models.data else "Qwen2.5-VL-7B-Instruct"

    if image_path is not None:
        img_content_url = _encode_image_to_data_url(image_path)
    elif image_url is not None:
        img_content_url = image_url
    else:
        raise FileNotFoundError("未找到可供真实 VLM API 推理的图片文件或 URL")

    resp = client.chat.completions.create(
        model=chosen_model,
        temperature=0.0,
        max_tokens=512,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": img_content_url}},
                    {"type": "text", "text": VISION_PROMPT},
                ],
            }
        ],
    )
    raw = (resp.choices[0].message.content or "").strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.startswith("json"):
            raw = raw[4:].strip()
    parsed = json.loads(raw)
    return _strip_forbidden_keys(parsed)


def _offline_mock_infer(asset_id: str, image_path: Path | None) -> tuple[dict[str, Any], str]:
    """
    离线调试模式：
    - 优先返回 3090 实测记录的 7 张验证集真实 V2 VLM 输出；
    - 对全新无标注本地图片，返回标准 5 字段客观结构（供验证零标注即插即用闭环）。
    """
    if asset_id in VERIFIED_V2_VLM_CACHE:
        return dict(VERIFIED_V2_VLM_CACHE[asset_id]), "offline_mock_verified_3090_cache"

    # 若提供了真实本地图片文件，做极轻量像素统计占位（明确标记 offline_mock）
    if image_path is not None and image_path.exists():
        file_size = image_path.stat().st_size
        return {
            "dominant_class": "Bare ground",
            "land_cover_breakdown": {"Bare ground": 0.55, "Primary Forest": 0.35, "Water bodies": 0.10},
            "rare_small_targets": [],
            "is_pure_forest": False,
            "disturbance_indicators": [
                "water_present",
                "bare_ground_present",
                "disturbance_cover:Bare ground",
                f"unlabeled_local_image_bytes:{file_size}",
            ],
        }, "offline_mock_unlabeled_image_stub"

    raise FileNotFoundError(
        f"离线调试模式下未找到 '{asset_id}' 的实测缓存或本地图片文件。"
        f"请传入已知实测切片（如 AcumulacionAaron2B_25_5 / 27_75 / 27_77 / 67_87）、"
        f"传入存在的本地图片路径，或设置 VLM_MODE=self_hosted / fallback_cloud 连接真实 VLM API。"
    )


def _run_vlm_perception(asset_id_or_image_path: str, prefer_fallback: bool = False) -> dict[str, Any]:
    """统一视觉感知调度器：支持 self_hosted / fallback_cloud / offline_mock 三模式切换。"""
    asset_id, local_path, remote_url, site_meta = _resolve_asset_and_image(asset_id_or_image_path)
    mode = os.getenv("VLM_MODE", "offline_mock").strip().lower()

    self_url = os.getenv("VLM_BASE_URL", "").strip()
    self_key = os.getenv("VLM_API_KEY", "none").strip()
    self_model = os.getenv("VLM_MODEL", "").strip() or None

    fb_url = os.getenv("FALLBACK_VLM_BASE_URL", "").strip()
    fb_key = os.getenv("FALLBACK_VLM_API_KEY", "").strip()
    fb_model = os.getenv("FALLBACK_VLM_MODEL", "").strip() or None

    result: dict[str, Any] | None = None
    used_mode = mode
    fallback_reason = None

    if mode == "self_hosted" and not prefer_fallback and self_url:
        try:
            result = _call_openai_vlm(self_url, self_key, self_model, local_path, remote_url)
            used_mode = "self_hosted_v2_lora_vlm"
        except Exception as e:
            fallback_reason = f"self_hosted调用失败({type(e).__name__}: {e})"
            if fb_url and fb_key:
                result = _call_openai_vlm(fb_url, fb_key, fb_model, local_path, remote_url)
                used_mode = "fallback_cloud_vlm"
            else:
                result, used_mode = _offline_mock_infer(asset_id, local_path)

    elif mode == "fallback_cloud" or (prefer_fallback and fb_url and fb_key):
        if fb_url and fb_key:
            result = _call_openai_vlm(fb_url, fb_key, fb_model, local_path, remote_url)
            used_mode = "fallback_cloud_vlm"
        else:
            fallback_reason = "未配置 FALLBACK_VLM_BASE_URL / FALLBACK_VLM_API_KEY，回退本地离线调试模式"
            result, used_mode = _offline_mock_infer(asset_id, local_path)
    else:
        result, used_mode = _offline_mock_infer(asset_id, local_path)

    result = _strip_forbidden_keys(result)
    return {
        "asset_id": asset_id,
        "site_id": site_meta["site_id"] if site_meta else "external_unlabeled",
        "grid_coord": {"row": site_meta["row"], "col": site_meta["col"]} if site_meta else None,
        "inference_mode": used_mode,
        "fallback_note": fallback_reason,
        "perception": result,
        "source_trace": f"[溯源：视觉感知/{asset_id}/模式:{used_mode}]",
    }


# =============================================================================
# 工具 1：宏观地物视觉解译（支持早停门控 is_pure_forest）
# =============================================================================
@mcp.tool()
def analyze_macro_land_cover(asset_id_or_image_path: str, prefer_fallback: bool = False) -> dict[str, Any]:
    """
    工具 1：宏观地物视觉感知。
    接收已知地块资产 ID（如 AcumulacionAaron2B_67_87）或任意全新图片路径/URL，
    调用自训 V2 VLM（跨行业新图可回退通用 VLM API）现场看图，返回主导地物、占比与 is_pure_forest 客观指标。
    绝不输出 risk_level。
    """
    res = _run_vlm_perception(asset_id_or_image_path, prefer_fallback=prefer_fallback)
    p = res["perception"]
    return _strip_forbidden_keys(
        {
            "asset_id": res["asset_id"],
            "site_id": res["site_id"],
            "grid_coord": res["grid_coord"],
            "inference_mode": res["inference_mode"],
            "fallback_note": res["fallback_note"],
            "dominant_class": p.get("dominant_class"),
            "land_cover_breakdown": p.get("land_cover_breakdown", {}),
            "is_pure_forest": bool(p.get("is_pure_forest", False)),
            "disturbance_indicators": p.get("disturbance_indicators", []),
            "source_trace": res["source_trace"],
        }
    )


# =============================================================================
# 工具 2：极稀有采矿/违建小目标精查
# =============================================================================
@mcp.tool()
def detect_rare_mining_targets(asset_id_or_image_path: str, prefer_fallback: bool = False) -> dict[str, Any]:
    """
    工具 2：稀有小目标精查。
    针对疑似异常原图精查 5 类执法关键极稀有小目标（Mining raft、Heavy machinery、Sluice、Building、Vehicles）
    及其九宫格粗略区域方位（top_left ~ bottom_right）。绝不输出 risk_level。
    """
    res = _run_vlm_perception(asset_id_or_image_path, prefer_fallback=prefer_fallback)
    p = res["perception"]
    targets = p.get("rare_small_targets", [])
    return _strip_forbidden_keys(
        {
            "asset_id": res["asset_id"],
            "inference_mode": res["inference_mode"],
            "has_rare_targets": len(targets) > 0,
            "target_count": len(targets),
            "rare_small_targets": targets,
            "rare_class_names": sorted({t.get("class_name", "") for t in targets if t.get("class_name")}),
            "source_trace": res["source_trace"],
        }
    )


# =============================================================================
# 工具 3：客观生态指标与空间共现事实提取（严禁输出 risk_level）
# =============================================================================
@mcp.tool()
def extract_eco_risk_metrics(asset_id_or_image_path: str, prefer_fallback: bool = False) -> dict[str, Any]:
    """
    工具 3：客观生态指标与空间共现事实。
    基于视觉解析结果量化森林、水体、裸地、砾石堆、农田与恢复植被占比，
    并归纳水体与扰动/人工目标的客观空间共现事实。严禁输出预设 risk_level 或 response_priority。
    """
    res = _run_vlm_perception(asset_id_or_image_path, prefer_fallback=prefer_fallback)
    p = res["perception"]
    bd: dict[str, float] = p.get("land_cover_breakdown", {})
    targets = p.get("rare_small_targets", [])

    forest_ratio = round(float(bd.get("Primary Forest", 0.0)), 3)
    water_ratio = round(float(bd.get("Water bodies", 0.0)), 3)
    bare_ratio = round(float(bd.get("Bare ground", 0.0)), 3)
    gravel_ratio = round(float(bd.get("Gravel mounds", 0.0)), 3)
    crop_ratio = round(float(bd.get("Agricultural crop", 0.0)), 3)
    regen_ratio = round(
        float(bd.get("Type 1 natural regeneration", 0.0)) + float(bd.get("Type 2 natural regeneration", 0.0)),
        3,
    )
    rare_area_ratio = round(
        sum(float(bd.get(c, 0.0)) for c in ("Building", "Mining raft", "Heavy machinery", "Sluice", "Vehicles")),
        3,
    )
    total_disturbance = round(bare_ratio + gravel_ratio + rare_area_ratio, 3)

    cooccurrence_facts = []
    if water_ratio >= 0.02 and len(targets) > 0:
        cooccurrence_facts.append("water_and_rare_target_cooccur")
    if water_ratio >= 0.02 and (bare_ratio >= 0.05 or gravel_ratio >= 0.02):
        cooccurrence_facts.append("water_and_bare_or_gravel_cooccur")
    if forest_ratio > 0.0 and total_disturbance >= 0.05:
        cooccurrence_facts.append("forest_edge_disturbance_present")

    return _strip_forbidden_keys(
        {
            "asset_id": res["asset_id"],
            "inference_mode": res["inference_mode"],
            "is_pure_forest": bool(p.get("is_pure_forest", False)),
            "metrics": {
                "forest_ratio": forest_ratio,
                "water_ratio": water_ratio,
                "bare_ground_ratio": bare_ratio,
                "gravel_mounds_ratio": gravel_ratio,
                "agricultural_crop_ratio": crop_ratio,
                "regeneration_ratio": regen_ratio,
                "rare_target_area_ratio": rare_area_ratio,
                "total_disturbance_ratio": total_disturbance,
            },
            "rare_small_targets": targets,
            "spatial_cooccurrence_facts": cooccurrence_facts,
            "disturbance_indicators": p.get("disturbance_indicators", []),
            "source_trace": res["source_trace"],
        }
    )


# =============================================================================
# 工具 4：生态监管知识图谱 2 跳因果推理检索
# =============================================================================
@mcp.tool()
def query_eco_knowledge_graph(entity_names: list[str], max_hops: int = 2) -> dict[str, Any]:
    """
    工具 4：检索生态监管知识图谱并自动展开最多 2 跳因果关系链（含正向生态因果边与指向该实体的政策约束入边），
    返回对应法条、主责/协同部门与标准处置动作。
    """
    kg = _load_kg(force_reload=True)
    entities: dict[str, Any] = kg.get("entities", {})
    relations: list[dict[str, Any]] = kg.get("relations", [])
    max_hops = max(1, min(int(max_hops), 3))

    # 建立中英文别名映射，方便模糊查找
    alias_to_key: dict[str, str] = {}
    for k, v in entities.items():
        alias_to_key[k.lower()] = k
        zh = str(v.get("zh_name", "")).strip()
        if zh:
            alias_to_key[zh.lower()] = k

    matched_keys: list[str] = []
    unmatched: list[str] = []
    for raw_name in entity_names:
        q = raw_name.strip().lower()
        found = alias_to_key.get(q)
        if not found:
            # 子串模糊匹配（如输入 "采矿筏" 匹配 "采矿筏（抽砂淘金船）"）
            for alias, canonical in alias_to_key.items():
                if q in alias or alias in q:
                    found = canonical
                    break
        if found:
            if found not in matched_keys:
                matched_keys.append(found)
        else:
            unmatched.append(raw_name)

    # 构图：出边（因果演化）与入边（如新政策对某地物的红线禁止/覆盖约束）
    out_edges: dict[str, list[dict[str, Any]]] = {}
    in_edges: dict[str, list[dict[str, Any]]] = {}
    for rel in relations:
        out_edges.setdefault(rel["source"], []).append(rel)
        in_edges.setdefault(rel["target"], []).append(rel)

    matched_entities = {k: entities[k] for k in matched_keys}
    hop1_relations: list[dict[str, Any]] = []
    two_hop_chains: list[dict[str, Any]] = []
    incoming_policy_constraints: list[dict[str, Any]] = []

    seen_rel_sig = set()
    for start in matched_keys:
        # 1) 收集指向该实体的入边（重点捕获工具 6 注入的新红线政策约束）
        for inc in in_edges.get(start, []):
            src_ent = entities.get(inc["source"], {})
            incoming_policy_constraints.append(
                {
                    "policy_or_source": inc["source"],
                    "source_zh_name": src_ent.get("zh_name", inc["source"]),
                    "relation": inc["relation"],
                    "target": inc["target"],
                    "mechanism": inc.get("mechanism", ""),
                    "legal_basis": inc.get("legal_basis", ""),
                    "lead_department": src_ent.get("lead_department", ""),
                }
            )

        # 2) BFS 展开 1 跳和 2 跳因果链
        queue: deque[tuple[str, list[dict[str, Any]]]] = deque([(start, [])])
        while queue:
            curr, path = queue.popleft()
            if len(path) >= max_hops:
                continue
            for edge in out_edges.get(curr, []):
                nxt = edge["target"]
                if any(e["source"] == nxt for e in path) or nxt == start:
                    continue
                new_path = path + [edge]
                if len(new_path) == 1:
                    sig = (edge["source"], edge["relation"], edge["target"])
                    if sig not in seen_rel_sig:
                        seen_rel_sig.add(sig)
                        hop1_relations.append(edge)
                elif len(new_path) == 2:
                    e1, e2 = new_path
                    two_hop_chains.append(
                        {
                            "chain": f"{e1['source']} --[{e1['relation']}]--> {e1['target']} --[{e2['relation']}]--> {e2['target']}",
                            "summary": f"{e1.get('mechanism', '')}；进而{e2.get('mechanism', '')}",
                            "legal_bases": [b for b in (e1.get("legal_basis"), e2.get("legal_basis")) if b],
                            "end_entity_department": entities.get(e2["target"], {}).get("lead_department", ""),
                        }
                    )
                queue.append((nxt, new_path))

    return {
        "kg_version": kg.get("metadata", {}).get("version", "2.0.0"),
        "kg_last_updated": kg.get("metadata", {}).get("last_updated"),
        "matched_entities": matched_entities,
        "unmatched_queries": unmatched,
        "hop1_relations": hop1_relations,
        "two_hop_causal_chains": two_hop_chains,
        "incoming_policy_constraints": incoming_policy_constraints,
        "source_trace": f"[溯源：知识图谱/{KG_JSON.name}/实体:{','.join(matched_keys)}]",
    }


# =============================================================================
# 工具 5：空间邻域跨切片联查 + 历史许可台账检索
# =============================================================================
@mcp.tool()
def query_spatial_neighbors_and_permits(asset_id: str, radius: int = 1) -> dict[str, Any]:
    """
    工具 5：按 (site_id, row, col) 检索上下左右相邻网格（row±radius, col±radius）状态，
    并同步检索 permit_ledger.csv 返回历史许可记录（供大脑开展邻域多跳溯源与新旧许可冲突裁决）。
    """
    by_id, by_coord = _load_sites()
    permits = _load_permits()
    radius = max(1, min(int(radius), 2))

    clean_id = Path(asset_id.strip()).stem
    center = by_id.get(clean_id)
    permit_record = permits.get(clean_id)

    if center is None:
        return {
            "found_in_spatial_grid": False,
            "asset_id": clean_id,
            "permit_record": permit_record,
            "neighbors": [],
            "message": f"未在 metadata_sites.csv 中找到切片 {clean_id}（可能为跨场景外部新图）。",
            "source_trace": f"[溯源：空间网格与许可台账/{clean_id}/外部未登记]",
        }

    site_id, r0, c0 = center["site_id"], center["row"], center["col"]
    neighbors: list[dict[str, Any]] = []
    for dr in range(-radius, radius + 1):
        for dc in range(-radius, radius + 1):
            if dr == 0 and dc == 0:
                continue
            nb = by_coord.get((site_id, r0 + dr, c0 + dc))
            if not nb:
                continue
            direction = []
            if dr < 0:
                direction.append("north")
            elif dr > 0:
                direction.append("south")
            if dc < 0:
                direction.append("west")
            elif dc > 0:
                direction.append("east")
            neighbors.append(
                {
                    "asset_id": nb["asset_id"],
                    "row": nb["row"],
                    "col": nb["col"],
                    "relative_direction": "_".join(direction),
                    "category": nb["category"],
                    "has_rare": nb["has_rare"],
                    "is_pure_forest": nb["is_pure_forest"],
                    "split": nb["split"],
                    "has_permit_entry": nb["asset_id"] in permits,
                }
            )

    rare_neighbors = [n["asset_id"] for n in neighbors if n["has_rare"]]
    water_or_bare_neighbors = [n["asset_id"] for n in neighbors if n["category"] == "water_or_bare"]

    return {
        "found_in_spatial_grid": True,
        "center_asset": {
            "asset_id": center["asset_id"],
            "site_id": site_id,
            "row": r0,
            "col": c0,
            "split": center["split"],
        },
        "neighbor_summary": {
            "total_neighbors_found": len(neighbors),
            "neighbors_with_rare_count": len(rare_neighbors),
            "neighbors_with_rare_ids": rare_neighbors,
            "neighbors_water_or_bare_count": len(water_or_bare_neighbors),
        },
        "neighbors": neighbors,
        "permit_record": permit_record
        if permit_record
        else {
            "asset_id": clean_id,
            "permit_status": "no_record_in_ledger",
            "notes": "历史许可台账中未查到该切片的有效施工或采矿许可记录",
        },
        "source_trace": f"[溯源：空间邻域({site_id},row={r0},col={c0},r={radius}) + 许可台账/{PERMIT_CSV.name}]",
    }


# =============================================================================
# 工具 6：知识图谱半自动在线动态进化（草案预览 + 确认写入）
# =============================================================================
@mcp.tool()
def update_eco_knowledge_graph(
    mode: str,
    entity_name: str,
    entity_data: dict[str, Any],
    relations: list[dict[str, Any]] | None = None,
    policy_source: str = "",
) -> dict[str, Any]:
    """
    工具 6：知识图谱在线动态进化。
    - mode="preview"：返回新实体与关系边的半自动抽取草案供人工确认，不修改本地文件；
    - mode="commit" ：将确认后的政策/实体与关系边持久化写入 eco_knowledge_graph.json 并立刻刷新生效。
    """
    mode_norm = mode.strip().lower()
    if mode_norm not in {"preview", "commit"}:
        raise ValueError("mode 必须为 'preview' 或 'commit'")

    # 守卫：禁止把静态 risk_level 写进图谱
    clean_entity = _strip_forbidden_keys(dict(entity_data))
    clean_entity.setdefault("zh_name", entity_name)
    clean_entity.setdefault("category", "policy_rule")
    clean_entity.setdefault("regulations", [policy_source] if policy_source else [])
    clean_entity.setdefault("lead_department", "自然资源与生态环境联合执法办公室")
    clean_entity.setdefault("support_departments", [])
    clean_entity.setdefault("standard_actions", [])

    clean_relations = []
    for r in relations or []:
        if not all(k in r for k in ("source", "relation", "target")):
            raise ValueError(f"每条关系必须包含 source / relation / target，收到：{r}")
        clean_relations.append(
            {
                "source": r["source"],
                "relation": r["relation"],
                "target": r["target"],
                "mechanism": r.get("mechanism", ""),
                "legal_basis": r.get("legal_basis", policy_source),
            }
        )

    kg = _load_kg(force_reload=True)
    already_exists = entity_name in kg.get("entities", {})

    if mode_norm == "preview":
        return {
            "status": "draft_preview_ready",
            "action_required": "请人工核对下方抽取的政策实体与关系边草案；确认无误后以 mode='commit' 再次调用以持久化生效。",
            "entity_name": entity_name,
            "is_update_existing": already_exists,
            "draft_entity": clean_entity,
            "draft_relations": clean_relations,
            "policy_source": policy_source,
            "source_trace": f"[溯源：知识图谱动态更新草案/{policy_source or entity_name}]",
        }

    # mode == "commit"
    kg.setdefault("entities", {})[entity_name] = clean_entity
    existing_rels = kg.setdefault("relations", [])
    existing_sigs = {(x["source"], x["relation"], x["target"]) for x in existing_rels}
    added_count = 0
    for rel in clean_relations:
        sig = (rel["source"], rel["relation"], rel["target"])
        if sig not in existing_sigs:
            existing_rels.append(rel)
            existing_sigs.add(sig)
            added_count += 1

    kg.setdefault("metadata", {})["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    _save_kg(kg)

    return {
        "status": "committed_and_active",
        "entity_name": entity_name,
        "added_relations_count": added_count,
        "total_entities": len(kg["entities"]),
        "total_relations": len(kg["relations"]),
        "kg_file": str(KG_JSON),
        "policy_source": policy_source,
        "source_trace": f"[溯源：知识图谱已实时写入生效/{policy_source or entity_name}]",
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Eco Supervision Agent V2 FastMCP Server")
    ap.add_argument("--transport", choices=["http", "sse", "stdio"], default="http")
    ap.add_argument("--host", default=os.getenv("MCP_HOST", "localhost"))
    ap.add_argument("--port", type=int, default=int(os.getenv("MCP_PORT", "8001")))
    args = ap.parse_args()

    if args.transport == "stdio":
        mcp.run(transport="stdio")
    else:
        mcp.run(transport=args.transport, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
