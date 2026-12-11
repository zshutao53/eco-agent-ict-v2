#!/usr/bin/env bash
set -euo pipefail

# 自动适配 AutoDL（/root/autodl-tmp）或普通云端 4090（$HOME/ict_v2）
if [ -d "/root/autodl-tmp" ]; then
  export WORK_DIR="/root/autodl-tmp/ict_v2"
  export CACHE_DIR="/root/autodl-tmp/cache"
else
  export WORK_DIR="${HOME}/ict_v2"
  export CACHE_DIR="${HOME}/ict_v2/cache"
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

export USE_MODELSCOPE_HUB=1
export MODELSCOPE_CACHE="${CACHE_DIR}/modelscope"
export HF_HOME="${CACHE_DIR}/huggingface"
export HF_ENDPOINT="https://hf-mirror.com"

mkdir -p "${WORK_DIR}/models" "${WORK_DIR}/demo_images" "${MODELSCOPE_CACHE}" "${HF_HOME}"

echo "=========================================="
echo "1) 检查 GPU 与基础环境"
echo "=========================================="
nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv
python3 --version
if command -v llamafactory-cli >/dev/null 2>&1; then
  echo "已检测到 llamafactory-cli: $(command -v llamafactory-cli)"
else
  echo "警告：未检测到 llamafactory-cli（如果只用 04_quick_infer_no_api.py 可忽略；如果要启 API 请先激活带 LLaMA-Factory 的环境）"
fi

echo ""
echo "=========================================="
echo "2) 安装轻量依赖（modelscope / huggingface_hub / openai / pillow）"
echo "=========================================="
python3 -m pip install -q --upgrade modelscope huggingface_hub openai pillow

echo ""
echo "=========================================="
echo "3) 解压队友的 LoRA 权重包 eco_vlm_lora_v2.zip"
echo "=========================================="
LORA_DIR="${WORK_DIR}/eco_vlm_lora_v2"
if [ -f "${LORA_DIR}/adapter_model.safetensors" ]; then
  echo "已存在解压好的 LoRA 权重：${LORA_DIR}"
else
  ZIP_PATH=""
  for candidate in \
    "${WORK_DIR}/eco_vlm_lora_v2.zip" \
    "${SCRIPT_DIR}/eco_vlm_lora_v2.zip" \
    "${SCRIPT_DIR}/../eco_vlm_lora_v2.zip" \
    "${SCRIPT_DIR}/../../eco_vlm_lora_v2.zip" \
    "/root/autodl-tmp/eco_vlm_lora_v2.zip"
  do
    if [ -f "${candidate}" ]; then
      ZIP_PATH="${candidate}"
      break
    fi
  done

  if [ -z "${ZIP_PATH}" ]; then
    echo "错误：未找到 eco_vlm_lora_v2.zip！"
    echo "请先将本地的 eco_vlm_lora_v2.zip 上传到 ${WORK_DIR}/ 后再重新运行本脚本。"
    exit 1
  fi

  echo "找到压缩包：${ZIP_PATH}，正在解压到 ${WORK_DIR}/ ..."
  unzip -o -q "${ZIP_PATH}" -d "${WORK_DIR}"
  if [ ! -f "${LORA_DIR}/adapter_model.safetensors" ]; then
    echo "错误：解压后未找到 ${LORA_DIR}/adapter_model.safetensors，请检查压缩包结构。"
    exit 1
  fi
  echo "LoRA 权重解压完成：${LORA_DIR}"
fi

echo ""
echo "=========================================="
echo "4) 下载基座模型 Qwen/Qwen2.5-VL-7B-Instruct（约 16GB，国内源很快）"
echo "=========================================="
BASE_MODEL_DIR="${WORK_DIR}/models/Qwen2.5-VL-7B-Instruct"
if [ -f "${BASE_MODEL_DIR}/config.json" ] && ls "${BASE_MODEL_DIR}"/*.safetensors >/dev/null 2>&1; then
  echo "已检测到基座模型：${BASE_MODEL_DIR}，跳过下载。"
else
  python3 - <<PY
import os
from pathlib import Path

local_dir = "${BASE_MODEL_DIR}"
Path(local_dir).mkdir(parents=True, exist_ok=True)
model_id = "Qwen/Qwen2.5-VL-7B-Instruct"

try:
    from modelscope import snapshot_download
    print(f"正在通过 ModelScope 下载 {model_id} -> {local_dir} ...")
    snapshot_download(model_id, local_dir=local_dir)
    print("ModelScope 下载完成！")
except Exception as e:
    print("ModelScope 下载失败，尝试 hf-mirror：", e)
    os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
    from huggingface_hub import snapshot_download as hf_download
    hf_download(repo_id=model_id, local_dir=local_dir)
    print("hf-mirror 下载完成！")
PY
fi

echo ""
echo "=========================================="
echo "5) 下载 7 张验证集真实航拍图（含纯森林、裸地水体、采矿筏与建筑）"
echo "=========================================="
python3 "${SCRIPT_DIR}/download_demo_images.py" --out-dir "${WORK_DIR}/demo_images"

echo ""
echo "=========================================="
echo "全部准备就绪！下一步请运行："
echo "  bash ${SCRIPT_DIR}/02_start_vlm_api.sh"
echo "=========================================="
