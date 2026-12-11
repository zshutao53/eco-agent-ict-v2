# 原始文本人工抽检报告 — `lora_v2`

用于答辩核验：直接查看模型面对原始 `.jpg` 航拍切片的真实原始文本输出（不含任何后处理修饰）。

## 一、全量稀有目标样本（rare）（共 10 条）

### `AcumulacionAaron2B_27_75`（分层：`rare`，耗时：`6.799s`）
- **Ground Truth**：
```json
{"dominant_class": "Water bodies", "land_cover_breakdown": {"Water bodies": 0.743, "Bare ground": 0.156, "Mining raft": 0.101}, "rare_small_targets": [{"class_name": "Mining raft", "approx_region": "bottom_center"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Mining raft", "water_present", "bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Water bodies","land_cover_breakdown":{"Water bodies":0.656,"Bare ground":0.344},"rare_small_targets":[{"class_name":"Building","approx_region":"bottom_right"}],"is_pure_forest":false,"disturbance_indicators":["rare_small_targets_present:Building","water_present","bare_ground_present","disturbance_cover:Bare ground"]}
```

### `AcumulacionAaron2B_25_5`（分层：`rare`，耗时：`9.607s`）
- **Ground Truth**：
```json
{"dominant_class": "Gravel mounds", "land_cover_breakdown": {"Gravel mounds": 0.369, "Type 1 natural regeneration": 0.266, "Bare ground": 0.198, "Water bodies": 0.136, "Building": 0.023, "Primary Forest": 0.008}, "rare_small_targets": [{"class_name": "Building", "approx_region": "top_right"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Building", "water_present", "bare_ground_present", "gravel_mounds_present", "disturbance_cover:Gravel mounds", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Bare ground","land_cover_breakdown":{"Bare ground":0.512,"Type 1 natural regeneration":0.254,"Gravel mounds":0.144,"Type 2 natural regeneration":0.089},"rare_small_targets":[{"class_name":"Building","approx_region":"middle_right"}],"is_pure_forest":false,"disturbance_indicators":["rare_small_targets_present:Building","bare_ground_present","gravel_mounds_present","disturbance_cover:Gravel mounds","disturbance_cover:Bare ground"]}
```

### `AcumulacionAaron2B_27_77`（分层：`rare`，耗时：`5.02s`）
- **Ground Truth**：
```json
{"dominant_class": "Bare ground", "land_cover_breakdown": {"Bare ground": 0.579, "Water bodies": 0.397, "Mining raft": 0.023}, "rare_small_targets": [{"class_name": "Mining raft", "approx_region": "bottom_left"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Mining raft", "water_present", "bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Bare ground","land_cover_breakdown":{"Bare ground":0.541,"Water bodies":0.25,"Gravel mounds":0.159,"Type 1 natural regeneration":0.059},"rare_small_targets":[],"is_pure_forest":false,"disturbance_indicators":["water_present","bare_ground_present","gravel_mounds_present","disturbance_cover:Gravel mounds","disturbance_cover:Bare ground"]}
```

### `AcumulacionAaron2B_61_7`（分层：`rare`，耗时：`4.405s`）
- **Ground Truth**：
```json
{"dominant_class": "Bare ground", "land_cover_breakdown": {"Bare ground": 0.475, "Water bodies": 0.322, "Gravel mounds": 0.182, "Type 1 natural regeneration": 0.016}, "rare_small_targets": [{"class_name": "Building", "approx_region": "bottom_center"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Building", "water_present", "bare_ground_present", "gravel_mounds_present", "disturbance_cover:Gravel mounds", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Bare ground","land_cover_breakdown":{"Bare ground":0.561,"Water bodies":0.25,"Gravel mounds":0.189},"rare_small_targets":[],"is_pure_forest":false,"disturbance_indicators":["water_present","bare_ground_present","gravel_mounds_present","disturbance_cover:Gravel mounds","disturbance_cover:Bare ground"]}
```

### `AcumulacionAaron2B_35_49`（分层：`rare`，耗时：`3.724s`）
- **Ground Truth**：
```json
{"dominant_class": "Bare ground", "land_cover_breakdown": {"Bare ground": 0.474, "Type 1 natural regeneration": 0.301, "Building": 0.152, "Type 2 natural regeneration": 0.073}, "rare_small_targets": [{"class_name": "Building", "approx_region": "top_left"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Building", "bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Bare ground","land_cover_breakdown":{"Bare ground":0.514,"Type 1 natural regeneration":0.486},"rare_small_targets":[],"is_pure_forest":false,"disturbance_indicators":["bare_ground_present","disturbance_cover:Bare ground"]}
```

### `AcumulacionAaron2B_35_47`（分层：`rare`，耗时：`4.508s`）
- **Ground Truth**：
```json
{"dominant_class": "Bare ground", "land_cover_breakdown": {"Bare ground": 0.837, "Building": 0.094, "Type 1 natural regeneration": 0.033, "Type 2 natural regeneration": 0.021, "Vehicles": 0.007, "Mining raft": 0.007}, "rare_small_targets": [{"class_name": "Building", "approx_region": "center"}, {"class_name": "Mining raft", "approx_region": "top_center"}, {"class_name": "Vehicles", "approx_region": "center"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Building,Mining raft,Vehicles", "bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Bare ground","land_cover_breakdown":{"Bare ground":0.555,"Building":0.25,"Gravel mounds":0.147,"Type 1 natural regeneration":0.041},"rare_small_targets":[{"class_name":"Car","approx_region":"bottom_center"}],"is_pure_forest":false,"disturbance_indicators":["rare_small_targets_present:Car","bare_ground_present","gravel_mounds_present","disturbance_cover:Gravel mounds","disturbance_cover:Bare ground"]}
```

### `AcumulacionAaron2B_37_63`（分层：`rare`，耗时：`4.441s`）
- **Ground Truth**：
```json
{"dominant_class": "Type 2 natural regeneration", "land_cover_breakdown": {"Type 2 natural regeneration": 0.62, "Bare ground": 0.238, "Type 1 natural regeneration": 0.137}, "rare_small_targets": [{"class_name": "Heavy machinery", "approx_region": "bottom_left"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Heavy machinery", "bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Type 1 natural regeneration","land_cover_breakdown":{"Type 1 natural regeneration":0.511,"Bare ground":0.489},"rare_small_targets":[],"is_pure_forest":false,"disturbance_indicators":["bare_ground_present","disturbance_cover:Bare ground"]}
```

### `AcumulacionAaron2B_29_45`（分层：`rare`，耗时：`3.275s`）
- **Ground Truth**：
```json
{"dominant_class": "Bare ground", "land_cover_breakdown": {"Bare ground": 0.79, "Agricultural crop": 0.132, "Type 1 natural regeneration": 0.06, "Vehicles": 0.016}, "rare_small_targets": [{"class_name": "Vehicles", "approx_region": "bottom_center"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Vehicles", "bare_ground_present", "agricultural_crop_present", "disturbance_cover:Agricultural crop", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Bare ground","land_cover_breakdown":{"Bare ground":0.808,"Type 1 natural regeneration":0.192},"rare_small_targets":[{"class_name":"Car","approx_region":"bottom_center"}],"is_pure_forest":false,"disturbance_indicators":["rare_small_targets_present:Car","bare_ground_present","disturbance_cover:Bare ground"]}
```

### `AcumulacionAaron2B_25_7`（分层：`rare`，耗时：`3.229s`）
- **Ground Truth**：
```json
{"dominant_class": "Bare ground", "land_cover_breakdown": {"Bare ground": 0.567, "Type 1 natural regeneration": 0.38, "Gravel mounds": 0.039, "Building": 0.015}, "rare_small_targets": [{"class_name": "Building", "approx_region": "top_left"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Building", "bare_ground_present", "gravel_mounds_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Bare ground","land_cover_breakdown":{"Bare ground":0.611,"Type 1 natural regeneration":0.389},"rare_small_targets":[],"is_pure_forest":false,"disturbance_indicators":["bare_ground_present","disturbance_cover:Bare ground"]}
```

### `AcumulacionAaron2B_39_71`（分层：`rare`，耗时：`3.25s`）
- **Ground Truth**：
```json
{"dominant_class": "Water bodies", "land_cover_breakdown": {"Water bodies": 0.583, "Gravel mounds": 0.174, "Bare ground": 0.096, "Mining raft": 0.083, "Type 1 natural regeneration": 0.048, "Sluice": 0.016}, "rare_small_targets": [{"class_name": "Mining raft", "approx_region": "center"}, {"class_name": "Sluice", "approx_region": "middle_right"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Mining raft,Sluice", "water_present", "bare_ground_present", "gravel_mounds_present", "disturbance_cover:Gravel mounds", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Water bodies","land_cover_breakdown":{"Water bodies":0.551,"Bare ground":0.449},"rare_small_targets":[{"class_name":"Mining raft","approx_region":"center"}],"is_pure_forest":false,"disturbance_indicators":["rare_small_targets_present:Mining raft","water_present","bare_ground_present","disturbance_cover:Bare ground"]}
```

## 二、异常解析或危险误早停错例（Top 10）（共 10 条）

### `AcumulacionAaron2B_63_89`（分层：`water_or_bare`，耗时：`2.293s`）
- **Ground Truth**：
```json
{"dominant_class": "Primary Forest", "land_cover_breakdown": {"Primary Forest": 0.821, "Bare ground": 0.179}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Primary Forest","land_cover_breakdown":{"Primary Forest":0.999},"rare_small_targets":[],"is_pure_forest":true,"disturbance_indicators":[]}
```

### `AcumulacionAaron2B_67_105`（分层：`water_or_bare`，耗时：`2.46s`）
- **Ground Truth**：
```json
{"dominant_class": "Primary Forest", "land_cover_breakdown": {"Primary Forest": 0.942, "Water bodies": 0.058}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["water_present"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Primary Forest","land_cover_breakdown":{"Primary Forest":0.999},"rare_small_targets":[],"is_pure_forest":true,"disturbance_indicators":[]}
```

### `AcumulacionAaron2B_65_15`（分层：`water_or_bare`，耗时：`2.3s`）
- **Ground Truth**：
```json
{"dominant_class": "Type 2 natural regeneration", "land_cover_breakdown": {"Type 2 natural regeneration": 0.816, "Water bodies": 0.101, "Type 1 natural regeneration": 0.083}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["water_present"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Primary Forest","land_cover_breakdown":{"Primary Forest":0.999},"rare_small_targets":[],"is_pure_forest":true,"disturbance_indicators":[]}
```

### `AcumulacionAaron2B_7_33`（分层：`other`，耗时：`1.933s`）
- **Ground Truth**：
```json
{"dominant_class": "Type 2 natural regeneration", "land_cover_breakdown": {"Type 2 natural regeneration": 0.877, "Type 1 natural regeneration": 0.123}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": []}
```
- **模型原始输出**：
```text
{"dominant_class":"Primary Forest","land_cover_breakdown":{"Primary Forest":1.0},"rare_small_targets":[],"is_pure_forest":true,"disturbance_indicators":[]}
```

### `AcumulacionAaron2B_39_3`（分层：`other`，耗时：`1.882s`）
- **Ground Truth**：
```json
{"dominant_class": "Type 2 natural regeneration", "land_cover_breakdown": {"Type 2 natural regeneration": 1.0}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": []}
```
- **模型原始输出**：
```text
{"dominant_class":"Primary Forest","land_cover_breakdown":{"Primary Forest":1.0},"rare_small_targets":[],"is_pure_forest":true,"disturbance_indicators":[]}
```

### `AcumulacionAaron2B_17_63`（分层：`other`，耗时：`1.925s`）
- **Ground Truth**：
```json
{"dominant_class": "Primary Forest", "land_cover_breakdown": {"Primary Forest": 0.926, "Type 1 natural regeneration": 0.074}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": []}
```
- **模型原始输出**：
```text
{"dominant_class":"Primary Forest","land_cover_breakdown":{"Primary Forest":1.0},"rare_small_targets":[],"is_pure_forest":true,"disturbance_indicators":[]}
```

### `AcumulacionAaron2B_35_57`（分层：`other`，耗时：`1.968s`）
- **Ground Truth**：
```json
{"dominant_class": "Type 2 natural regeneration", "land_cover_breakdown": {"Type 2 natural regeneration": 0.508, "Primary Forest": 0.421, "Type 1 natural regeneration": 0.071}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": []}
```
- **模型原始输出**：
```text
{"dominant_class":"Primary Forest","land_cover_breakdown":{"Primary Forest":1.0},"rare_small_targets":[],"is_pure_forest":true,"disturbance_indicators":[]}
```

### `AcumulacionAaron2B_11_135`（分层：`other`，耗时：`1.826s`）
- **Ground Truth**：
```json
{"dominant_class": "Type 2 natural regeneration", "land_cover_breakdown": {"Type 2 natural regeneration": 0.493, "Primary Forest": 0.478, "Water bodies": 0.029}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["water_present"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Primary Forest","land_cover_breakdown":{"Primary Forest":1.0},"rare_small_targets":[],"is_pure_forest":true,"disturbance_indicators":[]}
```

### `AcumulacionAaron2B_53_95`（分层：`other`，耗时：`2.083s`）
- **Ground Truth**：
```json
{"dominant_class": "Primary Forest", "land_cover_breakdown": {"Primary Forest": 0.557, "Type 1 natural regeneration": 0.443}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": []}
```
- **模型原始输出**：
```text
{"dominant_class":"Primary Forest","land_cover_breakdown":{"Primary Forest":1.0},"rare_small_targets":[],"is_pure_forest":true,"disturbance_indicators":[]}
```

### `AcumulacionAaron2B_53_81`（分层：`other`，耗时：`2.047s`）
- **Ground Truth**：
```json
{"dominant_class": "Primary Forest", "land_cover_breakdown": {"Primary Forest": 0.854, "Bare ground": 0.091, "Type 1 natural regeneration": 0.055}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Primary Forest","land_cover_breakdown":{"Primary Forest":1.0},"rare_small_targets":[],"is_pure_forest":true,"disturbance_indicators":[]}
```

## 三、涉水/裸地扰动抽样（water_or_bare）（共 5 条）

### `AcumulacionAaron2B_29_83`（分层：`water_or_bare`，耗时：`2.875s`）
- **Ground Truth**：
```json
{"dominant_class": "Type 2 natural regeneration", "land_cover_breakdown": {"Type 2 natural regeneration": 0.831, "Bare ground": 0.165}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Type 2 natural regeneration","land_cover_breakdown":{"Type 2 natural regeneration":0.999},"rare_small_targets":[],"is_pure_forest":false,"disturbance_indicators":[]}
```

### `AcumulacionAaron2B_1_127`（分层：`water_or_bare`，耗时：`2.27s`）
- **Ground Truth**：
```json
{"dominant_class": "Bare ground", "land_cover_breakdown": {"Bare ground": 0.906, "Type 1 natural regeneration": 0.08, "Agricultural crop": 0.009}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Bare ground","land_cover_breakdown":{"Bare ground":0.999},"rare_small_targets":[],"is_pure_forest":false,"disturbance_indicators":["bare_ground_present","disturbance_cover:Bare ground"]}
```

### `AcumulacionAaron2B_67_15`（分层：`water_or_bare`，耗时：`2.562s`）
- **Ground Truth**：
```json
{"dominant_class": "Water bodies", "land_cover_breakdown": {"Water bodies": 0.876, "Type 2 natural regeneration": 0.12}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["water_present"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Water bodies","land_cover_breakdown":{"Water bodies":0.856,"Type 1 natural regeneration":0.144},"rare_small_targets":[],"is_pure_forest":false,"disturbance_indicators":["water_present"]}
```

### `AcumulacionAaron2B_49_23`（分层：`water_or_bare`，耗时：`2.902s`）
- **Ground Truth**：
```json
{"dominant_class": "Bare ground", "land_cover_breakdown": {"Bare ground": 0.87, "Type 1 natural regeneration": 0.13}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Bare ground","land_cover_breakdown":{"Bare ground":0.814,"Type 1 natural regeneration":0.186},"rare_small_targets":[],"is_pure_forest":false,"disturbance_indicators":["bare_ground_present","disturbance_cover:Bare ground"]}
```

### `AcumulacionAaron2B_41_85`（分层：`water_or_bare`，耗时：`2.936s`）
- **Ground Truth**：
```json
{"dominant_class": "Bare ground", "land_cover_breakdown": {"Bare ground": 0.725, "Type 1 natural regeneration": 0.236, "Water bodies": 0.039}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["water_present", "bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
{"dominant_class":"Bare ground","land_cover_breakdown":{"Bare ground":0.999},"rare_small_targets":[],"is_pure_forest":false,"disturbance_indicators":["bare_ground_present","disturbance_cover:Bare ground"]}
```

## 四、纯森林早停抽样（pure_forest）（共 5 条）

### `AcumulacionAaron2B_67_87`（分层：`pure_forest`，耗时：`2.058s`）
- **Ground Truth**：
```json
{"dominant_class": "Primary Forest", "land_cover_breakdown": {"Primary Forest": 1.0}, "rare_small_targets": [], "is_pure_forest": true, "disturbance_indicators": []}
```
- **模型原始输出**：
```text
{"dominant_class":"Primary Forest","land_cover_breakdown":{"Primary Forest":1.0},"rare_small_targets":[],"is_pure_forest":true,"disturbance_indicators":[]}
```

### `AcumulacionAaron2B_43_57`（分层：`pure_forest`，耗时：`1.881s`）
- **Ground Truth**：
```json
{"dominant_class": "Primary Forest", "land_cover_breakdown": {"Primary Forest": 1.0}, "rare_small_targets": [], "is_pure_forest": true, "disturbance_indicators": []}
```
- **模型原始输出**：
```text
{"dominant_class":"Primary Forest","land_cover_breakdown":{"Primary Forest":1.0},"rare_small_targets":[],"is_pure_forest":true,"disturbance_indicators":[]}
```

### `AcumulacionAaron2B_11_101`（分层：`pure_forest`，耗时：`1.934s`）
- **Ground Truth**：
```json
{"dominant_class": "Primary Forest", "land_cover_breakdown": {"Primary Forest": 1.0}, "rare_small_targets": [], "is_pure_forest": true, "disturbance_indicators": []}
```
- **模型原始输出**：
```text
{"dominant_class":"Primary Forest","land_cover_breakdown":{"Primary Forest":1.0},"rare_small_targets":[],"is_pure_forest":true,"disturbance_indicators":[]}
```

### `AcumulacionAaron2B_43_103`（分层：`pure_forest`，耗时：`2.096s`）
- **Ground Truth**：
```json
{"dominant_class": "Primary Forest", "land_cover_breakdown": {"Primary Forest": 1.0}, "rare_small_targets": [], "is_pure_forest": true, "disturbance_indicators": []}
```
- **模型原始输出**：
```text
{"dominant_class":"Primary Forest","land_cover_breakdown":{"Primary Forest":1.0},"rare_small_targets":[],"is_pure_forest":true,"disturbance_indicators":[]}
```

### `AcumulacionAaron2B_21_117`（分层：`pure_forest`，耗时：`2.043s`）
- **Ground Truth**：
```json
{"dominant_class": "Primary Forest", "land_cover_breakdown": {"Primary Forest": 1.0}, "rare_small_targets": [], "is_pure_forest": true, "disturbance_indicators": []}
```
- **模型原始输出**：
```text
{"dominant_class":"Primary Forest","land_cover_breakdown":{"Primary Forest":1.0},"rare_small_targets":[],"is_pure_forest":true,"disturbance_indicators":[]}
```
