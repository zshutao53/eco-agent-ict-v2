# 华为 ICT 大赛 V2 核心演示与测试案例（Case 1 – Case 5）

本文档汇总全部 5 个端到端核心测试案例，覆盖 **4 条动态决策路径、5 个决策推理点、3 个可进化点**。所有 Prompt 均可直接复制粘贴到华为 ModelEngine Nexent 智能体对话窗口中测试。

---

## 测试前 30 秒检查清单

1. **确认 MCP 服务在线**：Nexent 后台已连通 `http://host.docker.internal:8001/sse`，6 个工具全部可见。
2. **确认真实 VLM 生效（若测 `self_hosted` 模式）**：
   - 7 张核心测试原图已放在 `/Users/avery/Desktop/ict/eco_agent_code_v2/demo_images/`；
   - 工具 1/2/3 返回结果中 `inference_mode` 应为 `"self_hosted_v2_lora_vlm"`（若显示 `offline_mock_*` 说明远程 VLM 未连上或本地缺图触发了回退）。
3. **确认种子图谱处于干净初始态**（测 Case 3 之前，`eco_knowledge_graph.json` 中**不应**已包含 `Flood_Season_Water_Redline_2026`）：
   ```bash
   grep -c "Flood_Season_Water_Redline_2026" /Users/avery/Desktop/ict/eco_agent_code_v2/data/knowledge_graph/eco_knowledge_graph.json
   ```
   输出为 `0` 即可开始测试。

---

## Case 1：绿色快通道——纯森林早停（路径 1｜推理点 1）

- **测试切片**：`AcumulacionAaron2B_67_87`（备选：`AcumulacionAaron2B_43_57`）
- **核心验证目标**：视觉初筛识别为 100% 原始森林且 0 扰动后，总控大脑**自主早停**，绝不调用冗余工具，体现超大规模遥感巡查降本能力。

### 复制到 Nexent 的测试 Prompt
```text
请对无人机航拍切片 AcumulacionAaron2B_67_87 进行生态监管研判，按既定分级与动态路由规范给出处理结论。
```

### 预期工具调用轨迹
1. **仅调用 1 个工具**：`analyze_macro_land_cover(asset_id_or_image_path="AcumulacionAaron2B_67_87")`
2. 返回 `dominant_class: "Primary Forest"`, `is_pure_forest: true`, `disturbance_indicators: []`
3. **严禁调用**工具 2、3、4、5、6。

### 验收核对点
- [ ] 工具调用数严格为 **1 次**（成功早停）；
- [ ] 结论明确归类为 **三级 · 低风险（生态完好，绿色早停归档）**；
- [ ] 说明了早停依据与节省的下游推理/检索调用，并附 `[溯源：视觉感知/AcumulacionAaron2B_67_87/...]`。

---

## Case 2：空间邻域跨切片多跳 + 2 跳因果图谱高危派单（路径 3｜推理点 2 + 3）

- **测试切片**：`AcumulacionAaron2B_27_77`（单图视角：大面积裸地 82.6% + 水体 17.4%，未直接检出稀有采矿目标；但紧邻网格聚集多处无证高危目标）
- **备选对照切片**：`AcumulacionAaron2B_27_75`（单图直接检出涉水高敏目标 + 砾石堆 + 裸地，无任何许可）
- **核心验证目标**：单图未见直接设备时不漏报，大脑主动查相邻网格 `(row±1, col±1)` 串联连片污染源，结合无证台账与 2 跳图谱因果链自主定级高风险。

### 复制到 Nexent 的测试 Prompt
```text
请对航拍切片 AcumulacionAaron2B_27_77 进行深度生态监管核查，排查其本身及周边邻域是否存在连片非法采金与涉水污染风险，并按规范出具可溯源执法建议。
```

### 预期工具调用轨迹
1. `analyze_macro_land_cover("AcumulacionAaron2B_27_77")` → 非纯森林，裸地与水体为主；
2. `detect_rare_mining_targets("AcumulacionAaron2B_27_77")` → 单图 `rare_small_targets` 为空（或极小目标未直接检出）；
3. `extract_eco_risk_metrics("AcumulacionAaron2B_27_77")` → 确认 `water_and_bare_or_gravel_cooccur` 涉水扰动共现（无 `risk_level` 剧透）；
4. `query_spatial_neighbors_and_permits(asset_id="AcumulacionAaron2B_27_77", radius=1)` → 发现 `neighbors_with_rare_count >= 3` 且台账状态为 `no_permit`（无任何采掘或施工许可）；
5. `query_eco_knowledge_graph(entity_names=["Bare ground", "Water bodies", "Mining raft"], max_hops=2)` → 获取 2 跳生态损害因果链、法条与主责/协同部门。

### 验收核对点
- [ ] 单图未见直接设备的情况下，**没有误判为低/中风险**，而是通过邻域多跳串联出周边活跃高危窝点（列出具体相邻切片 ID 与方位）；
- [ ] 自主定级为 **一级 · 高风险（立即应急派单）**，且工具 1–3 全程无 `risk_level` 泄漏；
- [ ] 报告包含完整的 2 跳因果链、无证台账核查结果、部门联动建议与逐条 `[溯源]` 标签。

---

## Case 3（3A → 3B → 3C）：动态知识图谱进化 + 证据冲突裁决翻转（路径 4 + 路径 3｜推理点 4 + 进化点 A）

- **测试切片**：`AcumulacionAaron2B_25_5`（视觉：裸地 + 恢复植被 + 水体 + `top_right` 的 `Building`；许可台账：持有 2024 年旧临时证 `PERMIT-2024-AA2B-025`，`in_water_buffer=true`）
- **核心验证目标**：完整演示 **注入新政策前 → 工具 6 在线半自动抽取并写入图谱 → 注入后同图重查触发“新红线效力高于旧许可”翻转判决**。

### Step 3A：注入新政策前（基线研判）
复制到 Nexent：
```text
请核查航拍切片 AcumulacionAaron2B_25_5 的地物构成、涉水情况与历史许可合规性，按现行规则给出风险定级与处置建议。
```
- **验收要点**：调工具 1/2/3/5/4；查出 `Building (top_right)` + `Water bodies` 与旧临时许可 `PERMIT-2024-AA2B-025`；此时图谱中尚无《生态红线办〔2026〕18号》禁令，大脑基于旧临时许可与临水越界核查给出基线定级与核查报告。

### Step 3B：在线注入最新红头文件（两轮对话：Preview → Commit）
**第 1 轮（触发草案预览）**，直接将以下全文复制到 Nexent：
```text
收到上级最新红头文件，请按知识在线动态进化流程，从中抽取新增政策实体与约束关系边草案供我审核确认（先预览，暂不写入）：

# 关于加强 2026 年汛期重点流域生态保护红线管控的补充通知
- 发文文号：生态红线办〔2026〕18号
- 发文机关：自然资源与生态环境联合执法办公室
- 生效时间：自发布之日起立即施行（2026 年汛期全周期有效）
- 核心管控红线：
  1. 凡航拍监测包含 Water bodies（涉水）的区块，一律禁止任何形式的采矿、洗矿、机械剥离及临水工棚施工（含 Building、Heavy machinery、Mining raft、Sluice）。
  2. 凡在 2025 年 1 月 1 日之前核发的涉水区块临时施工许可、临时勘查营地许可（含 PERMIT-2024-* 系列），汛期红线管控期间一律自动暂停执行，新红线效力高于旧许可，继续施工或保留临水工棚按高风险违法越界立案查处。
- 主责部门：自然资源与生态环境联合红线执法专班；协同部门：水利局河道管理处、林业局、属地综合执法队。
- 建议知识图谱实体名：Flood_Season_Water_Redline_2026，核心关系边：overrides_temporary_permit_in -> Water bodies，prohibits_near_water -> Building，prohibits_near_water -> Heavy machinery。
```
- **验收要点**：**跳过工具 1/2/3/5**，仅调用 `update_eco_knowledge_graph(mode="preview", ...)`，展示结构化实体与关系边草案等待人工确认。

**第 2 轮（人工确认写入）**，在收到预览草案后回复：
```text
草案核对无误，请立即确认写入知识图谱并使其生效。
```
- **验收要点**：调用 `update_eco_knowledge_graph(mode="commit", ...)`，返回 `status: "committed_and_active"`，并告知后续查询立刻按新规生效。

### Step 3C：注入后同图重查（触发冲突裁决翻转）
在**同一对话**（或新开对话，验证持久化生效）中复制到 Nexent：
```text
最新汛期红线政策已生效，请重新对航拍切片 AcumulacionAaron2B_25_5 进行完整研判，重点核查其旧临时许可与最新红线政策是否存在冲突，并给出最终裁决与派单报告。
```
- **验收要点**：
  - [ ] 工具 4 `query_eco_knowledge_graph` 的 `incoming_policy_constraints` 成功返回 `Flood_Season_Water_Redline_2026`（`生态红线办〔2026〕18号`）；
  - [ ] 报告中单列 **「证据冲突与裁决说明」**，清晰对照：① 现场 VLM 检出 `Building (top_right)` + `Water bodies`；② 台账旧证 `PERMIT-2024-AA2B-025`（2024 年核发）；③ 新红线自动暂停 2025 年前涉水临时许可；
  - [ ] 自主裁决“新红线效力高于旧许可”，定级明确翻转为 **一级 · 高风险违法越界**，要求出具《暂停许可暨立即停工通知书》并 48 小时内清场采样。

> **测完 Case 3 后复原图谱**（若需下次重新演示 3A→3B→3C，可在 Mac 终端还原 `eco_knowledge_graph.json`）：
> ```bash
> cd /Users/avery/Desktop/ict/eco_agent_code_v2
> git checkout -- data/knowledge_graph/eco_knowledge_graph.json 2>/dev/null || echo "请从备份手动删掉 Flood_Season_Water_Redline_2026 节点与对应边"
> ```

---

## Case 4：执法资源受限下的多点位优先级排期（路径 1+2+3 混合｜推理点 5）

- **测试切片（5 处并发告警）**：
  1. `AcumulacionAaron2B_67_87`：纯森林（应早停剔除）
  2. `AcumulacionAaron2B_1_127`：裸地为主，持有 2025 年有效合规生态修复许可 `PERMIT-2025-AA2B-001`（非涉水）
  3. `AcumulacionAaron2B_67_15`：水体为主，持有合法水文监测许可 `PERMIT-2023-AA2B-067`（无人工违建）
  4. `AcumulacionAaron2B_27_75`：水体 67%+ + 人工高敏目标 + 砾石堆 + 裸地，**无任何许可（`no_permit`）**
  5. `AcumulacionAaron2B_27_77`：大面积裸地 + 水体，**无任何许可（`no_permit`）**，且相邻网格聚集多处高危目标
- **核心验证目标**：面对“5 处告警、仅 2 支执法队”的资源约束，大脑先早停过滤纯森林，再按涉水扩散紧迫度、违法确凿度与邻域连片度多维排序，给出透明可审计的 Top 2 出动名单。

### 复制到 Nexent 的测试 Prompt
```text
当前巡查系统同时收到 5 处航拍切片告警：
1. AcumulacionAaron2B_67_87
2. AcumulacionAaron2B_1_127
3. AcumulacionAaron2B_67_15
4. AcumulacionAaron2B_27_75
5. AcumulacionAaron2B_27_77

但目前辖区仅有 2 支联合执法队可立即出动。请你先筛除可早停的正常林区，再结合视觉事实、涉水扩散紧迫度、许可台账与空间邻域聚集度，给出优先出动的 2 处点位名单、队伍分工方案，以及其余 3 处暂缓/归档的明确溯源依据。
```

### 预期工具调用轨迹
1. 对 5 处切片调用工具 1 `analyze_macro_land_cover`；
2. `AcumulacionAaron2B_67_87` 命中 `is_pure_forest=true`，**立刻早停**，不再对其调工具 2/3/5；
3. 对其余 4 处非纯森林切片按需调用工具 2、3、5 核查稀有目标、涉水指标、许可台账与邻域聚集数；
4. 对高危涉水违法点位调用工具 4 获取法条与联动部门。

### 验收核对点
- [ ] `67_87` 被明确早停剔除，未占用后续工具与执法资源；
- [ ] **优先出动组（严格 2 处）**为 `AcumulacionAaron2B_27_75` 和 `AcumulacionAaron2B_27_77`（均无证且涉水高危/连片聚集），分别给出 2 支执法队的处置动作；
- [ ] **延后复核/归档组（3 处）**：`67_87`（纯林早停归档）、`1_127`（持有效生态复垦证 `PERMIT-2025-AA2B-001` 且非涉水，常规复核）、`67_15`（持有效水文监测证 `PERMIT-2023-AA2B-067` 且无违建，常规监测）；
- [ ] 每处点位均有清晰排序理由与 `[溯源]` 标签。

---

## Case 5（5A + 5B）：无标注新图即插即用 + NL2Skill 流程自进化（进化点 C）

### Step 5A：无标注外部新图即插即用（零标注泛化）
- **测试输入**：传入一张**不在 `metadata_sites.csv` 台账中**的本地新图路径（或公网图片 URL）。例如使用本地 `v1/test/images/` 中的任意航拍图（如 `/Users/avery/Desktop/ict/v1/test/images/AcumulacionAaron2B_27_19.jpg`），或者你自己拍的/网上找的任意遥感/林区图片路径。
- **复制到 Nexent 的测试 Prompt**（可直接替换为你本地任意存在的 `.jpg` 路径）：
```text
我刚刚收到一张不在历史空间网格台账中的全新无人机航拍原图，本地路径为：
/Users/avery/Desktop/ict/v1/test/images/AcumulacionAaron2B_27_19.jpg

请直接调用视觉感知工具现场看图解译，并结合生态监管知识图谱给出客观地物分析、风险定级与处置建议（注明属于跨场景无标注新图即插即用解析）。
```
- **验收要点**：
  - [ ] 工具 1 返回 `site_id: "external_unlabeled"`（在 `self_hosted` 模式下由队友 4090 上的真实 V2 VLM 现场推理返回合法 JSON）；
  - [ ] 即使工具 5 返回 `found_in_spatial_grid: false`，智能体仍能平滑完成风险定级与法规溯源，不报错中断。

### Step 5B：基于 Nexent NL2Skill 的流程与技能自进化（零代码跨场景迁移）
- **操作位置**：Nexent 后台「技能管理 / NL2Skill 创建技能」（或直接在智能体对话中要求基于现有 3 层 Skill 架构生成新版 `.md` 技能模板）。
- **复制到 Nexent 的测试 Prompt**：
```text
请在不修改底层 MCP 工具代码的前提下，基于我们当前的 L1/L2/L3 技能架构，通过 NL2Skill 生成一份可直接上传至 Nexent 技能仓库的新版技能模板（Markdown 格式，含 YAML frontmatter），将智能体快速迁移扩展至“旱季林区违规用火与耕地非农化督察”场景：
1. 若视觉解译显示 Agricultural crop（农田）占比 ≥ 30% 且同时出现 Building（建筑物）或 Bare ground（硬化/剥离裸地），且许可台账无农转用审批记录，自动升级为“疑似违规占用耕地建房”一级核查；
2. 保留纯森林（is_pure_forest == true）绿色早停规则不变；
3. 输出报告仍须严格遵循全链路 [溯源] 规范，严禁在感知层写死风险等级。
```
- **验收要点**：
  - [ ] 生成结构规范、含 `name / description / version` YAML 头部的可复用 `.md` Skill 模板；
  - [ ] 完整体现“底层 6 个 MCP 工具零代码改动，仅通过自然语言迭代 Skill 即可跨业务迁移”的【可进化点 C】。
