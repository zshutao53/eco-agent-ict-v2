---
name: eco_l2_multihop_verify_and_grading
description: L2 去剧透独立风险定级、空间邻域跨切片多跳溯源与2跳生态知识图谱因果链验证。适用于非纯森林疑似异常地块的深度核查。
version: 2.0.0
---

# Skill 2：客观多跳核查与独立风险定级（L2）

## 1. 去剧透原则（严守客观定级）
底层感知与指标工具（工具 1、2、3）**绝不返回预设的 `risk_level`**。你必须作为总控决策大脑，完全基于视觉客观事实、空间邻域证据、许可台账与法规图谱，自主完成风险定级并给出透明推理依据。

## 2. 标准多跳核查步骤

### 第一步：稀有小目标复核与客观指标提取
- 调用 `detect_rare_mining_targets` 确认是否存在 5 类高敏目标（`Mining raft`、`Heavy machinery`、`Sluice`、`Building`、`Vehicles`）及其九宫格方位（如 `top_right`、`bottom_center`）。
- 调用 `extract_eco_risk_metrics` 获取水体、裸地、砾石堆、森林占比及 `spatial_cooccurrence_facts`（重点关注 `water_and_rare_target_cooccur` 与 `water_and_bare_or_gravel_cooccur`）。

### 第二步：空间邻域跨切片多跳与许可台账联查
- 调用 `query_spatial_neighbors_and_permits(asset_id, radius=1)`：
  - **跨切片串联（防漏报）**：即便当前切片未直接拍到采矿设备（例如仅见裸地与水体），只要 `neighbor_summary.neighbors_with_rare_count > 0`，必须明确指出上游/相邻网格（列出具体网格 ID 与方位，如 `west`、`south`）存在高危采矿或违建活动，将其串联为**同一活跃污染/扰动片区**。
  - **历史许可核验**：检查 `permit_record` 的 `permit_id`、`issue_year`、`permit_status`、`in_water_buffer` 与 `allowed_activity`。

### 第三步：2 跳因果知识图谱与最新政策约束检索
- 将检出的地物与目标列表（如 `["Building", "Water bodies", "Gravel mounds"]`）传入 `query_eco_knowledge_graph(entity_names, max_hops=2)`。
- **重点检查两类输出**：
  1. `two_hop_causal_chains`：提取完整的 2 跳生态损害机理（如 `Heavy machinery → Gravel mounds → Water bodies` 或 `Mining raft → Water bodies → Aquatic ecosystem`）及对应法条；
  2. `incoming_policy_constraints`：检查是否命中经由工具 6 动态写入的最新红线政策（如 `Flood_Season_Water_Redline_2026` 覆盖旧临时许可的强制约束）。

## 3. 自主风险定级矩阵（大脑独立裁决）
- **一级 · 高风险（立即应急派单）**：满足以下任一条件：
  1. 无有效许可却检出水上/临水高危目标（`Mining raft`、`Heavy machinery`、`Sluice`、`Building`）且与 `Water bodies` 共现；
  2. 虽持历史旧临时许可，但命中最新红线禁令（触发 **Skill 3** 冲突裁决，推翻旧证）；
  3. 本切片呈明显裸地/水体扰动，且相邻网格聚集多处无证高危稀有目标（跨切片连片污染）。
- **二级 · 中风险（常规核查/限期复核）**：
  - 存在大面积裸地或工棚但持有有效且**未与现行红线冲突**的合法临时/修复许可；或许可已到期但未见涉水与活跃采矿设备。
- **三级 · 低风险（归档/周期监测）**：
  - 纯森林早停切片，或合规水文监测/自然恢复植被且邻域无异常。
