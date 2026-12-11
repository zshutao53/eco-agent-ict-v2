#!/usr/bin/env python3
"""
Step 4 自动化验收测试脚本：端到端校验 6 个 FastMCP 工具、去剧透红线、
无标注新图即插即用、空间邻域多跳、2跳图谱因果链以及政策动态写入与自动回滚。
"""
from __future__ import annotations

import asyncio
import json
import tempfile
from pathlib import Path

from fastmcp import Client

import mcp_server
from mcp_server import FORBIDDEN_LEAK_KEYS, KG_JSON, mcp


def _unwrap_result(call_result) -> dict:
    """兼容 FastMCP Client 返回结构，提取 JSON dict。"""
    if hasattr(call_result, "data") and isinstance(call_result.data, dict):
        return call_result.data
    if hasattr(call_result, "content") and call_result.content:
        text = getattr(call_result.content[0], "text", "")
        if text:
            return json.loads(text)
    if isinstance(call_result, list) and call_result:
        text = getattr(call_result[0], "text", "")
        if text:
            return json.loads(text)
    raise AssertionError(f"无法解析 MCP 返回结果：{call_result!r}")


def _assert_no_leak(payload: dict, tool_name: str) -> None:
    flat_keys = set(payload.keys())
    for v in payload.values():
        if isinstance(v, dict):
            flat_keys |= set(v.keys())
    leaked = flat_keys & FORBIDDEN_LEAK_KEYS
    assert not leaked, f"工具 {tool_name} 违规输出了剧透字段：{leaked}"


async def run_all_tests() -> None:
    # 备份原始种子图谱，测试完工具 6 后自动恢复，保持仓库干净
    original_kg_backup = KG_JSON.read_text(encoding="utf-8")

    try:
        async with Client(mcp) as client:
            # 0. 检查 6 个工具是否全部注册
            tools = await client.list_tools()
            tool_names = sorted(t.name for t in tools)
            expected = sorted(
                [
                    "analyze_macro_land_cover",
                    "detect_rare_mining_targets",
                    "extract_eco_risk_metrics",
                    "query_eco_knowledge_graph",
                    "query_spatial_neighbors_and_permits",
                    "update_eco_knowledge_graph",
                ]
            )
            assert tool_names == expected, f"工具列表不匹配：{tool_names} != {expected}"
            print(f"[PASS 0/6] 已注册全部 6 个标准工具：{tool_names}")

            # 1. 工具 1：纯森林早停验证（路径 1）
            r1 = _unwrap_result(
                await client.call_tool(
                    "analyze_macro_land_cover",
                    {"asset_id_or_image_path": "AcumulacionAaron2B_67_87"},
                )
            )
            _assert_no_leak(r1, "analyze_macro_land_cover")
            assert r1["is_pure_forest"] is True
            assert r1["dominant_class"] == "Primary Forest"
            print("[PASS 1/6] 工具 1 纯森林早停验证通过（is_pure_forest=True，无剧透）")

            # 2. 工具 2：稀有小目标精查（案例 3 切片 25_5）
            r2 = _unwrap_result(
                await client.call_tool(
                    "detect_rare_mining_targets",
                    {"asset_id_or_image_path": "AcumulacionAaron2B_25_5"},
                )
            )
            _assert_no_leak(r2, "detect_rare_mining_targets")
            assert r2["has_rare_targets"] is True
            assert "Building" in r2["rare_class_names"]
            print(f"[PASS 2/6] 工具 2 稀有目标精查通过：{r2['rare_small_targets']}")

            # 3. 工具 3：客观生态指标与共现事实（严禁 risk_level）
            r3 = _unwrap_result(
                await client.call_tool(
                    "extract_eco_risk_metrics",
                    {"asset_id_or_image_path": "AcumulacionAaron2B_27_75"},
                )
            )
            _assert_no_leak(r3, "extract_eco_risk_metrics")
            assert r3["metrics"]["water_ratio"] > 0.5
            assert "water_and_rare_target_cooccur" in r3["spatial_cooccurrence_facts"]
            print(f"[PASS 3/6] 工具 3 客观生态指标通过：{r3['spatial_cooccurrence_facts']}")

            # 3b. 无标注全新本地图片即插即用闭环验证
            with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tf:
                tf.write(b"\xff\xd8\xff\xe0MOCK_JPEG_BYTES_FOR_UNIT_TEST\xff\xd9")
                tmp_img = Path(tf.name)
            try:
                r_new = _unwrap_result(
                    await client.call_tool(
                        "analyze_macro_land_cover",
                        {"asset_id_or_image_path": str(tmp_img)},
                    )
                )
                _assert_no_leak(r_new, "analyze_macro_land_cover(new_image)")
                assert r_new["site_id"] == "external_unlabeled"
                print(f"[PASS 3b] 无标注新图即插即用闭环通过：{r_new['source_trace']}")
            finally:
                tmp_img.unlink(missing_ok=True)

            # 4. 工具 4：2 跳因果知识图谱检索
            r4 = _unwrap_result(
                await client.call_tool(
                    "query_eco_knowledge_graph",
                    {"entity_names": ["Heavy machinery", "采矿筏"], "max_hops": 2},
                )
            )
            assert "Heavy machinery" in r4["matched_entities"]
            assert "Mining raft" in r4["matched_entities"]
            assert len(r4["two_hop_causal_chains"]) >= 2
            print(
                f"[PASS 4/6] 工具 4 2跳因果图谱检索通过：命中 {len(r4['two_hop_causal_chains'])} 条2跳因果链"
            )

            # 5. 工具 5：空间邻域跨切片多跳（27_77）+ 旧许可台账（25_5）
            r5_nb = _unwrap_result(
                await client.call_tool(
                    "query_spatial_neighbors_and_permits",
                    {"asset_id": "AcumulacionAaron2B_27_77", "radius": 1},
                )
            )
            assert r5_nb["found_in_spatial_grid"] is True
            assert r5_nb["neighbor_summary"]["neighbors_with_rare_count"] >= 3

            r5_permit = _unwrap_result(
                await client.call_tool(
                    "query_spatial_neighbors_and_permits",
                    {"asset_id": "AcumulacionAaron2B_25_5", "radius": 1},
                )
            )
            assert r5_permit["permit_record"]["permit_id"] == "PERMIT-2024-AA2B-025"
            print(
                f"[PASS 5/6] 工具 5 邻域多跳与许可台账通过：27_77邻域稀有数="
                f"{r5_nb['neighbor_summary']['neighbors_with_rare_count']}，25_5命中旧证 PERMIT-2024-AA2B-025"
            )

            # 6. 工具 6：新红线政策半自动预览 -> 写入 -> 工具 4 立刻查到新约束
            policy_payload = {
                "entity_name": "Flood_Season_Water_Redline_2026",
                "entity_data": {
                    "zh_name": "2026年汛期流域生态保护红线补充通知",
                    "category": "policy_rule",
                    "description": "汛期涉水区块全面禁采并暂停2025年前核发的全部临时施工许可",
                    "regulations": ["生态红线办〔2026〕18号"],
                    "lead_department": "自然资源与生态环境联合红线执法专班",
                    "support_departments": ["水利局河道管理处", "林业局"],
                    "standard_actions": ["暂停旧临时许可并立即停工", "48小时内清场并开展水质采样"],
                },
                "relations": [
                    {
                        "source": "Flood_Season_Water_Redline_2026",
                        "relation": "overrides_temporary_permit_in",
                        "target": "Water bodies",
                        "mechanism": "2026汛期红线效力高于2024旧临时施工许可，涉水区块原临时许可自动暂停",
                        "legal_basis": "生态红线办〔2026〕18号",
                    },
                    {
                        "source": "Flood_Season_Water_Redline_2026",
                        "relation": "prohibits_near_water",
                        "target": "Building",
                        "mechanism": "禁止涉水区块内继续保留或使用临水工棚建筑",
                        "legal_basis": "生态红线办〔2026〕18号",
                    },
                ],
                "policy_source": "生态红线办〔2026〕18号",
            }

            r6_prev = _unwrap_result(
                await client.call_tool(
                    "update_eco_knowledge_graph", {"mode": "preview", **policy_payload}
                )
            )
            assert r6_prev["status"] == "draft_preview_ready"

            r6_commit = _unwrap_result(
                await client.call_tool(
                    "update_eco_knowledge_graph", {"mode": "commit", **policy_payload}
                )
            )
            assert r6_commit["status"] == "committed_and_active"
            assert r6_commit["added_relations_count"] == 2

            # 立刻再次查工具 4：验证查 Building / Water bodies 时已能看到新红线约束！
            r4_after = _unwrap_result(
                await client.call_tool(
                    "query_eco_knowledge_graph",
                    {"entity_names": ["Water bodies", "Building"], "max_hops": 2},
                )
            )
            policy_sources = {c["policy_or_source"] for c in r4_after["incoming_policy_constraints"]}
            assert "Flood_Season_Water_Redline_2026" in policy_sources
            print(
                "[PASS 6/6] 工具 6 在线动态进化闭环通过：预览 -> 持久化写入 -> 工具 4 实时命中新红线约束！"
            )

        print("\nALL TESTS PASSED! Step 4 6工具 FastMCP 服务端验收全部通过。")
    finally:
        # 还原初始种子图谱，保证后续演示前处于干净未注入状态
        KG_JSON.write_text(original_kg_backup, encoding="utf-8")
        mcp_server._load_kg(force_reload=True)


if __name__ == "__main__":
    asyncio.run(run_all_tests())
