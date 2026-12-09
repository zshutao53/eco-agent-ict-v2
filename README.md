# 农林与自然资源生态监管政务决策智能体 — 阶段交接说明（v2）

## 一、项目概览与技术路线
- **参赛主题**：华为 ICT 大赛创新赛 · 赛题 3（ModelEngine Nexent 可进化决策智能体）
- **行业场景**：农林与自然资源生态监管政务决策
- **核心架构（V2 彻底重来，废弃 v1 纯文本微调）**：
  - **视觉感知层**：自训 `Qwen2.5-VL-7B-Instruct` LoRA（真看原图 `.jpg`，label 仅用于造数/评测）
  - **总控大脑**：云端强模型 API（Nexent 接入，不微调纯文本输出模型）
  - **数据**：`IRSC/ELDOR-sample` 跑通；全量多站点 `IRSC/ELDOR` 1/3 分层抽样后续补齐
  - **算力**：路径 B · 本地 RTX 4090（`192.168.1.12`）直跑 LLaMA-Factory

## 二、当前已完成进度
1. **环境**：4090 Ubuntu + LLaMA-Factory 0.9.3 + CUDA Torch
2. **数据**：ELDOR-sample 9849 切片下载完成；空间无重叠分层划分；构造 `vlm_train.json`(1480) / `vlm_eval.json`(347)；**禁止 risk_level 剧透**
3. **微调**：Qwen2.5-VL-7B LoRA（rank=16，2 epoch，352 steps，约 17.5 分钟）
   - `train_loss ≈ 0.219`，`eval_loss ≈ 0.136`
4. **待办**：独立测试集人工抽检评测、VLM OpenAI API、6 工具 MCP、Nexent + 3 Skill、5 案例 Demo

## 三、本代码包目录
为方便群内秒传，已剔除 `.venv`、原始航拍大图、基座 16GB 权重；LoRA 权重见单独下载链接。

```text
├── README.md
├── scripts/
│   ├── eldor_classes.py
│   ├── download_eldor_sample.py
│   ├── download_qwen25vl.py
│   └── build_vlm_dataset.py
├── train_configs/
│   └── qwen25vl_lora_sft.yaml
├── data/
│   ├── processed/   # vlm_train/eval + dataset_info + audit
│   └── metadata/    # metadata_sites.csv
└── outputs_meta/    # 训练曲线与指标 JSON
```

## 四、权重获取
- **LoRA 适配器包**（推理所需，约 160MB+）：见同目录发布的下载链接 / 网盘
- **基座模型**：`Qwen/Qwen2.5-VL-7B-Instruct`（ModelScope / HuggingFace）
- 推理时：`model_name_or_path=基座` + `adapter_name_or_path=本 LoRA 目录`

## 五、在 4090 上复现训练（摘要）
```bash
conda activate tool
cd /path/to/ict_v2
# 1) 下载 sample patches
python scripts/download_eldor_sample.py
# 2) 构造数据集
python scripts/build_vlm_dataset.py
# 3) 下载基座
python scripts/download_qwen25vl.py --size 7B
# 4) 微调
DISABLE_VERSION_CHECK=1 llamafactory-cli train train_configs/qwen25vl_lora_sft.yaml
```

## 六、重要约束（答辩口径）
- 上线推理 **100% 读原始 .jpg**，绝不偷看 label.png
- 感知工具 **不得输出 risk_level / response_priority**
- 总控大脑负责定级、邻域多跳、冲突裁决与溯源
