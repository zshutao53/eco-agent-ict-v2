# EcoSupervisionAgent V2 — 面向农林与自然资源生态监管的可进化政务决策智能体

> **第 11 届华为 ICT 大赛创新赛 · 赛题 3**：基于华为 ModelEngine Nexent 打造可进化决策智能体  
> **参赛院校**：香港城市大学（东莞） / City University of Hong Kong (Dongguan)  
> **队伍名称**：`OrbitalMind`（队员：张书滔、师晨迪、代乔瑞｜指导教师：崔康宁）  
> **真实数据底座**：`IRSC/ELDOR`（亚马逊雨林非法采金高分辨率无人机航拍数据集，arXiv:2605.15397）

## 一、项目亮点与核心架构（感知与决策彻底解耦）

针对偏远生态监管场景中“海量无异常航拍巡查浪费算力、稀有违建小目标易漏检、监管红线动态更新难以及时生效”三大痛点，本项目在 **ModelEngine Nexent** 之上构建了四层解耦架构：

1. **视觉感知层（小模型专科化）**：基于 `Qwen2.5-VL-7B-Instruct` 在 RTX 4090 上进行 LoRA V2 微调（`rank=16`，2 epochs，352 steps，耗时 1,054.4s，`train_loss=0.2193`，`eval_loss=0.1360`）。
   - **在线推理红线**：100% 读取原始 `.jpg` 航拍切片，绝不触碰像素标注 `label.png`；
   - **零剧透红线**：严禁输出 `risk_level` / `response_priority` / `enforcement_priority` / `alert_level`，仅返回严格 5 字段客观地物事实 JSON。
2. **工具协同层（FastMCP SSE，6 工具）**：
   - `analyze_macro_land_cover`：宏观地物占比与纯森林早停判定；
   - `detect_rare_mining_targets`：采矿筏、重型机械、淘金溜槽、工棚违建等稀有小目标精查；
   - `extract_eco_risk_metrics`：涉水共现、裸地/砾石堆扰动等客观生态指标量化；
   - `query_eco_knowledge_graph`：动态 2 跳因果知识图谱与法条/主责部门映射；
   - `query_spatial_neighbors_and_permits`：空间邻域网格聚集度多跳核查与历史许可台账联查；
   - `update_eco_knowledge_graph`：知识图谱在线热演进（支持 `dry_run` 预览 + `commit` 持久化）。
3. **总控推理层（ModelEngine Nexent + DeepSeek 云端模型）**：负责跨源证据整合、空间邻域串并案、旧许可与新红线冲突仲裁、资源受限执法调度与全链路显式溯源。
4. **策略演进层（3 级动态路由 Skill + NL2Skill）**：`L1 绿色早停分流` → `L2 多跳核验定级` → `L3 冲突仲裁与队伍调度`，并支持通过自然语言沉淀新场景技能包。

## 二、347 张独立验证集定量评测（Base vs. LoRA V2）

在空间无重叠划分的 `vlm_eval.json`（347 张航拍切片）上，微调前后对比如下（完整预测日志见 `outputs_eval/`）：

| 评测指标 | `base_qwen25vl_7b` | `lora_v2` |
| --- | ---: | ---: |
| 严格纯 JSON 遵循率 | 0.00% | **100.00%** |
| 5 字段 Schema 完整率 | 100.00% | 100.00% |
| 风险字段零剧透率 | 100.00% | 100.00% |
| 主导地物分类准确率 | 0.00% | **76.66%** |
| 主导地物 Macro-F1 | 0.00% | **47.90%** |
| 纯森林早停 F1 | 69.90% | **89.56%** |
| 异常地块误早停率（越低越安全） | 56.19% | **12.86%** |
| 稀有违建/采矿目标召回率 | 0.00% | **30.00%** |
| 稀有目标样本级 F1 | 0.00% | **46.15%** |
| 地物占比 MAE（越低越好） | 0.6550 | **0.1737** |

![VLM Benchmark Comparison](outputs_eval/vlm_benchmark_comparison.svg)

## 三、仓库目录结构

```text
eco-agent-ict-v2/
├── README.md                             # 项目总览、评测指标与复现指南
├── EcoSupervisionAgent_V2_开发设计文档.docx  # 初赛开发设计文档（含架构图、实验图与 Nexent 实测截图）
├── nexent_eco_agent.json                 # ModelEngine Nexent 导出的智能体完整配置（无密钥）
├── nexent_eco_export/                    # Nexent 导出包（agent.json + 3 个 Skill 压缩包）
├── mcp_server.py                         # 6 工具 FastMCP SSE 服务端（支持自训/云端兜底/脱机三模）
├── Dockerfile                            # 轻量化容器镜像（适配本地 Docker / 华为云 CCE）
├── requirements.txt                      # MCP 服务端最小依赖
├── test_mcp_all.py                       # 6 工具 + 零标注新图 + 知识图谱演进自动化验收
├── DEMO_CASES_1_TO_5.md                  # Case 1–5 可直接复制的 Nexent 演示提示词与预期轨迹
├── DEFENSE_PPT_AND_DEMO_SCRIPT.md        # 答辩 PPT 逐页框架与录屏演示脚本
├── skills/                               # 3 级动态路由 Skill 源码（L1 分流 / L2 多跳 / L3 裁决调度）
├── demo_images/                          # Case 1–5 实测航拍切片样本（7 张 .jpg）
├── data/
│   ├── business/permit_ledger.csv        # 历史许可台账
│   ├── knowledge_graph/                  # 动态 2 跳因果知识图谱（默认已重置为干净种子状态）
│   ├── metadata/metadata_sites.csv       # 切片网格元数据
│   ├── processed/                        # 空间无重叠划分的 vlm_train.json(1480) / vlm_eval.json(347)
│   └── regulations/                      # 突发汛期红线通知（刻意不入静态库，用于演示在线热演进）
├── scripts/
│   ├── eval_vlm_benchmark.py             # 347 张验证集 Base vs. LoRA 定量评测与 SVG 图表生成
│   ├── reset_seed_kg.py                  # 一键检查/重置种子知识图谱（演示前 1 秒复原）
│   ├── build_vlm_dataset.py              # VLM 微调数据集构造脚本
│   └── eldor_classes.py                  # ELDOR 14 类标准地物映射
├── train_configs/                        # LLaMA-Factory LoRA 微调配置
├── outputs_meta/                         # 训练与验证 Loss 曲线及指标
├── outputs_eval/                         # 347 张验证集完整推理结果与对比报表
└── cloud_4090_quickstart/                # 云端 4090 一键部署与 VLM API 启动脚本
```

> 演示视频 `EcoSupervisionAgent_V2_演示视频.mp4`（68 MB）未纳入 Git 历史，请在 GitHub **Releases** 或比赛提交压缩包中获取。

## 四、快速启动与复现

### 1. 本地单元测试（零 GPU，10 秒验收 6 工具）
```bash
python3 test_mcp_all.py
```

### 2. 重置种子知识图谱（每次演示 Case 3A→3B→3C 前必跑）
```bash
python3 scripts/reset_seed_kg.py --reset
```

### 3. 启动 FastMCP SSE 服务（对接 ModelEngine Nexent）
```bash
export VLM_MODE=self_hosted
export VLM_BASE_URL="http://localhost:8000/v1"
export VLM_MODEL="gpt-3.5-turbo"
export ELDOR_IMAGE_DIR="./demo_images"
python3 mcp_server.py --transport sse --host 0.0.0.0 --port 8001
```
或在 Nexent 平台导入 `nexent_eco_export/agent.json`（及 `skills/*.zip`），并将 MCP SSE 地址指向 `http://host.docker.internal:8001/sse`。

也支持直接通过 Docker 构建部署：
```bash
docker build -t eco-supervision-mcp:v2 .
docker run -p 8001:8001 -v /path/to/images:/data/eldor_images eco-supervision-mcp:v2
```

### 4. 复现 347 张独立验证集定量评测
```bash
# 评测微调版 LoRA V2
python3 scripts/eval_vlm_benchmark.py --tag lora_v2 --base-url http://localhost:8000/v1 --concurrency 2

# 评测基座版 Qwen2.5-VL-7B（切回无 adapter 模式后）
python3 scripts/eval_vlm_benchmark.py --tag base_qwen25vl_7b --base-url http://localhost:8000/v1 --concurrency 2

# 生成对比 Markdown 表与 SVG 柱状图
python3 scripts/eval_vlm_benchmark.py --compare outputs_eval/base_qwen25vl_7b_summary.json outputs_eval/lora_v2_summary.json
```
