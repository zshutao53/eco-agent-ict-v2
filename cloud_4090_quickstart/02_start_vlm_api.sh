#!/usr/bin/env bash
set -euo pipefail

# 自动适配 AutoDL（默认端口 6006）或普通云端 4090（默认端口 8000）
if [ -d "/root/autodl-tmp" ]; then
  export WORK_DIR="/root/autodl-tmp/ict_v2"
  export CACHE_DIR="/root/autodl-tmp/cache"
  export API_PORT="${API_PORT:-6006}"
else
  export WORK_DIR="${HOME}/ict_v2"
  export CACHE_DIR="${HOME}/ict_v2/cache"
  export API_PORT="${API_PORT:-8000}"
fi

export USE_MODELSCOPE_HUB=1
export MODELSCOPE_CACHE="${CACHE_DIR}/modelscope"
export HF_HOME="${CACHE_DIR}/huggingface"
export CUDA_VISIBLE_DEVICES="${CUDA_VISIBLE_DEVICES:-0}"

BASE_MODEL_DIR="${WORK_DIR}/models/Qwen2.5-VL-7B-Instruct"
LORA_DIR="${WORK_DIR}/eco_vlm_lora_v2"
API_YAML="${WORK_DIR}/vlm_api_config.yaml"

if [ ! -f "${BASE_MODEL_DIR}/config.json" ]; then
  echo "错误：未找到基座模型 ${BASE_MODEL_DIR}，请先运行 01_setup_env_and_download.sh"
  exit 1
fi
if [ ! -f "${LORA_DIR}/adapter_model.safetensors" ]; then
  echo "错误：未找到 LoRA 权重 ${LORA_DIR}，请先运行 01_setup_env_and_download.sh"
  exit 1
fi

cat > "${API_YAML}" <<YAML
model_name_or_path: ${BASE_MODEL_DIR}
adapter_name_or_path: ${LORA_DIR}
template: qwen2_vl
finetuning_type: lora
infer_backend: huggingface
image_max_pixels: 262144
trust_remote_code: true
YAML

echo "=========================================="
echo "正在启动 V2 生态解译 VLM OpenAI 兼容 API..."
echo "基座模型：${BASE_MODEL_DIR}"
echo "LoRA权重：${LORA_DIR}"
echo "监听端口：${API_PORT}  (OpenAI base_url: http://localhost:${API_PORT}/v1)"
echo "启动成功后，请新开一个终端运行 03_test_vlm_client.py 测试！"
echo "=========================================="

DISABLE_VERSION_CHECK=1 API_PORT="${API_PORT}" llamafactory-cli api "${API_YAML}"
