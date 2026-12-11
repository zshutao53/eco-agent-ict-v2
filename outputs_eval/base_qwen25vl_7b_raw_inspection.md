# 原始文本人工抽检报告 — `base_qwen25vl_7b`

用于答辩核验：直接查看模型面对原始 `.jpg` 航拍切片的真实原始文本输出（不含任何后处理修饰）。

## 一、全量稀有目标样本（rare）（共 10 条）

### `AcumulacionAaron2B_27_75`（分层：`rare`，耗时：`4.923s`）
- **Ground Truth**：
```json
{"dominant_class": "Water bodies", "land_cover_breakdown": {"Water bodies": 0.743, "Bare ground": 0.156, "Mining raft": 0.101}, "rare_small_targets": [{"class_name": "Mining raft", "approx_region": "bottom_center"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Mining raft", "water_present", "bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "土地",
  "land_cover_breakdown": {
    "土地": 1.000,
    "枯枝落叶": 0.000,
    "建筑物": 0.000,
    "植被": 0.000,
    "水体": 0.000,
    "其他": 0.000
  },
  "rare_small_targets": [
    {
      "class_name": "建筑物",
      "approx_region": "bottom_right"
    }
  ],
  "is_pure_forest": false,
  "disturbance_indicators": [
    "枯枝落叶覆盖",
    "建筑物存在"
  ]
}
```
```

### `AcumulacionAaron2B_25_5`（分层：`rare`，耗时：`7.812s`）
- **Ground Truth**：
```json
{"dominant_class": "Gravel mounds", "land_cover_breakdown": {"Gravel mounds": 0.369, "Type 1 natural regeneration": 0.266, "Bare ground": 0.198, "Water bodies": 0.136, "Building": 0.023, "Primary Forest": 0.008}, "rare_small_targets": [{"class_name": "Building", "approx_region": "top_right"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Building", "water_present", "bare_ground_present", "gravel_mounds_present", "disturbance_cover:Gravel mounds", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "forest",
  "land_cover_breakdown": {
    "forest": 0.850,
    "bare_soil": 0.100,
    "water": 0.050
  },
  "rare_small_targets": [
    {
      "class_name": "tent",
      "approx_region": ["bottom_right"]
    },
    {
      "class_name": "tent",
      "approx_region": ["center"]
    }
  ],
  "is_pure_forest": true,
  "disturbance_indicators": [
    "tent",
    "bare_soil"
  ]
}
```
```

### `AcumulacionAaron2B_27_77`（分层：`rare`，耗时：`6.449s`）
- **Ground Truth**：
```json
{"dominant_class": "Bare ground", "land_cover_breakdown": {"Bare ground": 0.579, "Water bodies": 0.397, "Mining raft": 0.023}, "rare_small_targets": [{"class_name": "Mining raft", "approx_region": "bottom_left"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Mining raft", "water_present", "bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "裸地",
  "land_cover_breakdown": {
    "裸地": 0.950,
    "枯枝落叶": 0.040,
    "其他": 0.010
  },
  "rare_small_targets": [
    {
      "class_name": "枯枝落叶",
      "approx_region": [
        "top_left",
        "top_center",
        "top_right",
        "middle_left",
        "center",
        "middle_right",
        "bottom_left",
        "bottom_center",
        "bottom_right"
      ]
    }
  ],
  "is_pure_forest": false,
  "disturbance_indicators": [
    "裸地",
    "枯枝落叶"
  ]
}
```
```

### `AcumulacionAaron2B_61_7`（分层：`rare`，耗时：`6.327s`）
- **Ground Truth**：
```json
{"dominant_class": "Bare ground", "land_cover_breakdown": {"Bare ground": 0.475, "Water bodies": 0.322, "Gravel mounds": 0.182, "Type 1 natural regeneration": 0.016}, "rare_small_targets": [{"class_name": "Building", "approx_region": "bottom_center"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Building", "water_present", "bare_ground_present", "gravel_mounds_present", "disturbance_cover:Gravel mounds", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "水体",
  "land_cover_breakdown": {
    "水体": 0.995,
    "土地": 0.005
  },
  "rare_small_targets": [
    {
      "class_name": "植被",
      "approx_region": "top_left"
    },
    {
      "class_name": "植被",
      "approx_region": "bottom_right"
    }
  ],
  "is_pure_forest": false,
  "disturbance_indicators": [
    "水体边缘植被稀疏",
    "水体内部有少量植被"
  ]
}
```
```

### `AcumulacionAaron2B_35_49`（分层：`rare`，耗时：`6.117s`）
- **Ground Truth**：
```json
{"dominant_class": "Bare ground", "land_cover_breakdown": {"Bare ground": 0.474, "Type 1 natural regeneration": 0.301, "Building": 0.152, "Type 2 natural regeneration": 0.073}, "rare_small_targets": [{"class_name": "Building", "approx_region": "top_left"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Building", "bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "building",
  "land_cover_breakdown": {
    "building": 0.5,
    "vegetation": 0.3,
    "bare_ground": 0.2
  },
  "rare_small_targets": [
    {
      "class_name": "vegetation",
      "approx_region": "bottom_left"
    },
    {
      "class_name": "vegetation",
      "approx_region": "bottom_center"
    },
    {
      "class_name": "vegetation",
      "approx_region": "bottom_right"
    }
  ],
  "is_pure_forest": false,
  "disturbance_indicators": [
    "building",
    "vegetation"
  ]
}
```
```

### `AcumulacionAaron2B_35_47`（分层：`rare`，耗时：`5.764s`）
- **Ground Truth**：
```json
{"dominant_class": "Bare ground", "land_cover_breakdown": {"Bare ground": 0.837, "Building": 0.094, "Type 1 natural regeneration": 0.033, "Type 2 natural regeneration": 0.021, "Vehicles": 0.007, "Mining raft": 0.007}, "rare_small_targets": [{"class_name": "Building", "approx_region": "center"}, {"class_name": "Mining raft", "approx_region": "top_center"}, {"class_name": "Vehicles", "approx_region": "center"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Building,Mining raft,Vehicles", "bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "building",
  "land_cover_breakdown": {
    "building": 0.5,
    "bare_ground": 0.4,
    "vegetation": 0.1
  },
  "rare_small_targets": [
    {
      "class_name": "car",
      "approx_region": "bottom_center"
    }
  ],
  "is_pure_forest": false,
  "disturbance_indicators": [
    "building",
    "bare_ground",
    "vegetation"
  ]
}
```
```

### `AcumulacionAaron2B_37_63`（分层：`rare`，耗时：`5.147s`）
- **Ground Truth**：
```json
{"dominant_class": "Type 2 natural regeneration", "land_cover_breakdown": {"Type 2 natural regeneration": 0.62, "Bare ground": 0.238, "Type 1 natural regeneration": 0.137}, "rare_small_targets": [{"class_name": "Heavy machinery", "approx_region": "bottom_left"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Heavy machinery", "bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "forest",
  "land_cover_breakdown": {
    "forest": 0.950,
    "bare_soil": 0.050
  },
  "rare_small_targets": [
    {
      "class_name": "tree_stump",
      "approx_region": "bottom_left"
    },
    {
      "class_name": "tree_stump",
      "approx_region": "bottom_center"
    }
  ],
  "is_pure_forest": true,
  "disturbance_indicators": [
    "tree_stump",
    "bare_soil"
  ]
}
```
```

### `AcumulacionAaron2B_29_45`（分层：`rare`，耗时：`5.059s`）
- **Ground Truth**：
```json
{"dominant_class": "Bare ground", "land_cover_breakdown": {"Bare ground": 0.79, "Agricultural crop": 0.132, "Type 1 natural regeneration": 0.06, "Vehicles": 0.016}, "rare_small_targets": [{"class_name": "Vehicles", "approx_region": "bottom_center"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Vehicles", "bare_ground_present", "agricultural_crop_present", "disturbance_cover:Agricultural crop", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "sand",
  "land_cover_breakdown": {
    "sand": 0.995,
    "vegetation": 0.005
  },
  "rare_small_targets": [
    {
      "class_name": "car",
      "approx_region": "bottom_center"
    }
  ],
  "is_pure_forest": false,
  "disturbance_indicators": [
    "vehicle_tracks",
    "vegetation_spots"
  ]
}
```
```

### `AcumulacionAaron2B_25_7`（分层：`rare`，耗时：`5.085s`）
- **Ground Truth**：
```json
{"dominant_class": "Bare ground", "land_cover_breakdown": {"Bare ground": 0.567, "Type 1 natural regeneration": 0.38, "Gravel mounds": 0.039, "Building": 0.015}, "rare_small_targets": [{"class_name": "Building", "approx_region": "top_left"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Building", "bare_ground_present", "gravel_mounds_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "bare_soil",
  "land_cover_breakdown": {
    "bare_soil": 0.850,
    "vegetation": 0.150
  },
  "rare_small_targets": [
    {
      "class_name": "tent",
      "approx_region": "top_left"
    }
  ],
  "is_pure_forest": false,
  "disturbance_indicators": [
    "bare_soil",
    "vegetation"
  ]
}
```
```

### `AcumulacionAaron2B_39_71`（分层：`rare`，耗时：`5.562s`）
- **Ground Truth**：
```json
{"dominant_class": "Water bodies", "land_cover_breakdown": {"Water bodies": 0.583, "Gravel mounds": 0.174, "Bare ground": 0.096, "Mining raft": 0.083, "Type 1 natural regeneration": 0.048, "Sluice": 0.016}, "rare_small_targets": [{"class_name": "Mining raft", "approx_region": "center"}, {"class_name": "Sluice", "approx_region": "middle_right"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Mining raft,Sluice", "water_present", "bare_ground_present", "gravel_mounds_present", "disturbance_cover:Gravel mounds", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "土地",
  "land_cover_breakdown": {
    "土地": 1.000,
    "植被": 0.000,
    "水体": 0.000,
    "建筑": 0.000,
    "道路": 0.000,
    "其他": 0.000
  },
  "rare_small_targets": [
    {
      "class_name": "建筑",
      "approx_region": "center"
    }
  ],
  "is_pure_forest": false,
  "disturbance_indicators": [
    "建筑"
  ]
}
```
```

## 二、异常解析或危险误早停错例（Top 10）（共 10 条）

### `AcumulacionAaron2B_25_5`（分层：`rare`，耗时：`7.812s`）
- **Ground Truth**：
```json
{"dominant_class": "Gravel mounds", "land_cover_breakdown": {"Gravel mounds": 0.369, "Type 1 natural regeneration": 0.266, "Bare ground": 0.198, "Water bodies": 0.136, "Building": 0.023, "Primary Forest": 0.008}, "rare_small_targets": [{"class_name": "Building", "approx_region": "top_right"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Building", "water_present", "bare_ground_present", "gravel_mounds_present", "disturbance_cover:Gravel mounds", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "forest",
  "land_cover_breakdown": {
    "forest": 0.850,
    "bare_soil": 0.100,
    "water": 0.050
  },
  "rare_small_targets": [
    {
      "class_name": "tent",
      "approx_region": ["bottom_right"]
    },
    {
      "class_name": "tent",
      "approx_region": ["center"]
    }
  ],
  "is_pure_forest": true,
  "disturbance_indicators": [
    "tent",
    "bare_soil"
  ]
}
```
```

### `AcumulacionAaron2B_37_63`（分层：`rare`，耗时：`5.147s`）
- **Ground Truth**：
```json
{"dominant_class": "Type 2 natural regeneration", "land_cover_breakdown": {"Type 2 natural regeneration": 0.62, "Bare ground": 0.238, "Type 1 natural regeneration": 0.137}, "rare_small_targets": [{"class_name": "Heavy machinery", "approx_region": "bottom_left"}], "is_pure_forest": false, "disturbance_indicators": ["rare_small_targets_present:Heavy machinery", "bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "forest",
  "land_cover_breakdown": {
    "forest": 0.950,
    "bare_soil": 0.050
  },
  "rare_small_targets": [
    {
      "class_name": "tree_stump",
      "approx_region": "bottom_left"
    },
    {
      "class_name": "tree_stump",
      "approx_region": "bottom_center"
    }
  ],
  "is_pure_forest": true,
  "disturbance_indicators": [
    "tree_stump",
    "bare_soil"
  ]
}
```
```

### `AcumulacionAaron2B_29_83`（分层：`water_or_bare`，耗时：`5.051s`）
- **Ground Truth**：
```json
{"dominant_class": "Type 2 natural regeneration", "land_cover_breakdown": {"Type 2 natural regeneration": 0.831, "Bare ground": 0.165}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "forest",
  "land_cover_breakdown": {
    "forest": 0.995,
    "bare_soil": 0.005
  },
  "rare_small_targets": [
    {
      "class_name": "dead_tree",
      "approx_region": "bottom_left"
    }
  ],
  "is_pure_forest": true,
  "disturbance_indicators": [
    "dead_tree"
  ]
}
```
```

### `AcumulacionAaron2B_33_135`（分层：`water_or_bare`，耗时：`3.586s`）
- **Ground Truth**：
```json
{"dominant_class": "Primary Forest", "land_cover_breakdown": {"Primary Forest": 0.866, "Water bodies": 0.076, "Bare ground": 0.041, "Type 1 natural regeneration": 0.018}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["water_present"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "forest",
  "land_cover_breakdown": {
    "forest": 1.000
  },
  "rare_small_targets": [],
  "is_pure_forest": true,
  "disturbance_indicators": []
}
```
```

### `AcumulacionAaron2B_57_55`（分层：`water_or_bare`，耗时：`2.971s`）
- **Ground Truth**：
```json
{"dominant_class": "Primary Forest", "land_cover_breakdown": {"Primary Forest": 0.465, "Type 1 natural regeneration": 0.379, "Bare ground": 0.137, "Gravel mounds": 0.019}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "forest",
  "land_cover_breakdown": {
    "forest": 0.950,
    "snow": 0.050
  },
  "rare_small_targets": [],
  "is_pure_forest": true,
  "disturbance_indicators": []
}
```
```

### `AcumulacionAaron2B_59_61`（分层：`water_or_bare`，耗时：`3.479s`）
- **Ground Truth**：
```json
{"dominant_class": "Primary Forest", "land_cover_breakdown": {"Primary Forest": 0.801, "Water bodies": 0.199}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["water_present"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "forest",
  "land_cover_breakdown": {
    "forest": 0.995,
    "water": 0.005
  },
  "rare_small_targets": [
    {
      "class_name": "water",
      "approx_region": "top_left"
    }
  ],
  "is_pure_forest": true,
  "disturbance_indicators": []
}
```
```

### `AcumulacionAaron2B_37_51`（分层：`water_or_bare`，耗时：`3.854s`）
- **Ground Truth**：
```json
{"dominant_class": "Type 1 natural regeneration", "land_cover_breakdown": {"Type 1 natural regeneration": 0.53, "Water bodies": 0.452, "Type 2 natural regeneration": 0.018}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["water_present"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "forest",
  "land_cover_breakdown": {
    "forest": 0.995,
    "other": 0.005
  },
  "rare_small_targets": [],
  "is_pure_forest": true,
  "disturbance_indicators": []
}
```
```

### `AcumulacionAaron2B_21_9`（分层：`water_or_bare`，耗时：`5.776s`）
- **Ground Truth**：
```json
{"dominant_class": "Type 1 natural regeneration", "land_cover_breakdown": {"Type 1 natural regeneration": 0.626, "Bare ground": 0.335, "Gravel mounds": 0.039}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["bare_ground_present", "gravel_mounds_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "森林",
  "land_cover_breakdown": {
    "森林": 0.950,
    "草地": 0.040,
    "裸地": 0.010
  },
  "rare_small_targets": [
    {
      "class_name": "树木",
      "approx_region": ["top_left", "top_center", "top_right", "middle_left", "middle_right", "bottom_left", "bottom_center", "bottom_right"]
    }
  ],
  "is_pure_forest": true,
  "disturbance_indicators": [
    "树木稀疏",
    "草地分布"
  ]
}
```
```

### `AcumulacionAaron2B_27_69`（分层：`water_or_bare`，耗时：`4.818s`）
- **Ground Truth**：
```json
{"dominant_class": "Type 2 natural regeneration", "land_cover_breakdown": {"Type 2 natural regeneration": 0.707, "Bare ground": 0.177, "Water bodies": 0.116}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["water_present", "bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "forest",
  "land_cover_breakdown": {
    "forest": 0.950,
    "bare_soil": 0.040
  },
  "rare_small_targets": [
    {
      "class_name": "dead_tree",
      "approx_region": "bottom_right"
    },
    {
      "class_name": "dead_tree",
      "approx_region": "bottom_left"
    }
  ],
  "is_pure_forest": true,
  "disturbance_indicators": [
    "dead_tree",
    "bare_soil"
  ]
}
```
```

### `AcumulacionAaron2B_25_81`（分层：`water_or_bare`，耗时：`7.418s`）
- **Ground Truth**：
```json
{"dominant_class": "Type 1 natural regeneration", "land_cover_breakdown": {"Type 1 natural regeneration": 0.593, "Bare ground": 0.407}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "forest",
  "land_cover_breakdown": {
    "forest": 0.950,
    "bare_soil": 0.040
  },
  "rare_small_targets": [
    {
      "class_name": "tree_stump",
      "approx_region": "top_left"
    },
    {
      "class_name": "tree_stump",
      "approx_region": "top_center"
    },
    {
      "class_name": "tree_stump",
      "approx_region": "top_right"
    },
    {
      "class_name": "tree_stump",
      "approx_region": "middle_left"
    },
    {
      "class_name": "tree_stump",
      "approx_region": "middle_right"
    },
    {
      "class_name": "tree_stump",
      "approx_region": "bottom_left"
    },
    {
      "class_name": "tree_stump",
      "approx_region": "bottom_center"
    },
    {
      "class_name": "tree_stump",
      "approx_region": "bottom_right"
    }
  ],
  "is_pure_forest": true,
  "disturbance_indicators": [
    "tree_stump"
  ]
}
```
```

## 三、涉水/裸地扰动抽样（water_or_bare）（共 5 条）

### `AcumulacionAaron2B_29_83`（分层：`water_or_bare`，耗时：`5.051s`）
- **Ground Truth**：
```json
{"dominant_class": "Type 2 natural regeneration", "land_cover_breakdown": {"Type 2 natural regeneration": 0.831, "Bare ground": 0.165}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "forest",
  "land_cover_breakdown": {
    "forest": 0.995,
    "bare_soil": 0.005
  },
  "rare_small_targets": [
    {
      "class_name": "dead_tree",
      "approx_region": "bottom_left"
    }
  ],
  "is_pure_forest": true,
  "disturbance_indicators": [
    "dead_tree"
  ]
}
```
```

### `AcumulacionAaron2B_1_127`（分层：`water_or_bare`，耗时：`3.545s`）
- **Ground Truth**：
```json
{"dominant_class": "Bare ground", "land_cover_breakdown": {"Bare ground": 0.906, "Type 1 natural regeneration": 0.08, "Agricultural crop": 0.009}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "水体",
  "land_cover_breakdown": {
    "水体": 1.000
  },
  "rare_small_targets": [],
  "is_pure_forest": false,
  "disturbance_indicators": []
}
```
```

### `AcumulacionAaron2B_67_15`（分层：`water_or_bare`，耗时：`2.872s`）
- **Ground Truth**：
```json
{"dominant_class": "Water bodies", "land_cover_breakdown": {"Water bodies": 0.876, "Type 2 natural regeneration": 0.12}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["water_present"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "农田",
  "land_cover_breakdown": {
    "农田": 0.995,
    "植被": 0.005
  },
  "rare_small_targets": [],
  "is_pure_forest": false,
  "disturbance_indicators": []
}
```
```

### `AcumulacionAaron2B_49_23`（分层：`water_or_bare`，耗时：`5.924s`）
- **Ground Truth**：
```json
{"dominant_class": "Bare ground", "land_cover_breakdown": {"Bare ground": 0.87, "Type 1 natural regeneration": 0.13}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "sand",
  "land_cover_breakdown": {
    "sand": 0.950,
    "vegetation": 0.040
  },
  "rare_small_targets": [
    {
      "class_name": "tree_stump",
      "approx_region": "top_left"
    },
    {
      "class_name": "tree_stump",
      "approx_region": "top_center"
    },
    {
      "class_name": "tree_stump",
      "approx_region": "top_right"
    },
    {
      "class_name": "tree_stump",
      "approx_region": "bottom_left"
    },
    {
      "class_name": "tree_stump",
      "approx_region": "bottom_center"
    }
  ],
  "is_pure_forest": false,
  "disturbance_indicators": [
    "tree_stumps",
    "sparse_vegetation"
  ]
}
```
```

### `AcumulacionAaron2B_41_85`（分层：`water_or_bare`，耗时：`6.653s`）
- **Ground Truth**：
```json
{"dominant_class": "Bare ground", "land_cover_breakdown": {"Bare ground": 0.725, "Type 1 natural regeneration": 0.236, "Water bodies": 0.039}, "rare_small_targets": [], "is_pure_forest": false, "disturbance_indicators": ["water_present", "bare_ground_present", "disturbance_cover:Bare ground"]}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "snow",
  "land_cover_breakdown": {
    "snow": 1.000,
    "bare_soil": 0.000,
    "vegetation": 0.000,
    "water": 0.000,
    "other": 0.000
  },
  "rare_small_targets": [],
  "is_pure_forest": false,
  "disturbance_indicators": []
}
```
```

## 四、纯森林早停抽样（pure_forest）（共 5 条）

### `AcumulacionAaron2B_67_87`（分层：`pure_forest`，耗时：`2.517s`）
- **Ground Truth**：
```json
{"dominant_class": "Primary Forest", "land_cover_breakdown": {"Primary Forest": 1.0}, "rare_small_targets": [], "is_pure_forest": true, "disturbance_indicators": []}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "forest",
  "land_cover_breakdown": {
    "forest": 1.000
  },
  "rare_small_targets": [],
  "is_pure_forest": true,
  "disturbance_indicators": []
}
```
```

### `AcumulacionAaron2B_43_57`（分层：`pure_forest`，耗时：`2.616s`）
- **Ground Truth**：
```json
{"dominant_class": "Primary Forest", "land_cover_breakdown": {"Primary Forest": 1.0}, "rare_small_targets": [], "is_pure_forest": true, "disturbance_indicators": []}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "forest",
  "land_cover_breakdown": {
    "forest": 1.000
  },
  "rare_small_targets": [],
  "is_pure_forest": true,
  "disturbance_indicators": []
}
```
```

### `AcumulacionAaron2B_11_101`（分层：`pure_forest`，耗时：`2.657s`）
- **Ground Truth**：
```json
{"dominant_class": "Primary Forest", "land_cover_breakdown": {"Primary Forest": 1.0}, "rare_small_targets": [], "is_pure_forest": true, "disturbance_indicators": []}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "forest",
  "land_cover_breakdown": {
    "forest": 1.000
  },
  "rare_small_targets": [],
  "is_pure_forest": true,
  "disturbance_indicators": []
}
```
```

### `AcumulacionAaron2B_43_103`（分层：`pure_forest`，耗时：`2.915s`）
- **Ground Truth**：
```json
{"dominant_class": "Primary Forest", "land_cover_breakdown": {"Primary Forest": 1.0}, "rare_small_targets": [], "is_pure_forest": true, "disturbance_indicators": []}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "forest",
  "land_cover_breakdown": {
    "forest": 0.995,
    "bare_soil": 0.005
  },
  "rare_small_targets": [],
  "is_pure_forest": true,
  "disturbance_indicators": []
}
```
```

### `AcumulacionAaron2B_21_117`（分层：`pure_forest`，耗时：`2.931s`）
- **Ground Truth**：
```json
{"dominant_class": "Primary Forest", "land_cover_breakdown": {"Primary Forest": 1.0}, "rare_small_targets": [], "is_pure_forest": true, "disturbance_indicators": []}
```
- **模型原始输出**：
```text
```json
{
  "dominant_class": "forest",
  "land_cover_breakdown": {
    "forest": 1.000
  },
  "rare_small_targets": [],
  "is_pure_forest": true,
  "disturbance_indicators": []
}
```
```
