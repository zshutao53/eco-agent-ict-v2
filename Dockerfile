# 农林与自然资源生态监管政务决策智能体 V2 — FastMCP 工具服务端容器镜像
# 适用于本地 Docker Desktop / 华为云 CCE (Cloud Container Engine) 生产部署
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MCP_HOST=0.0.0.0 \
    MCP_PORT=8001 \
    VLM_MODE=self_hosted

WORKDIR /app

# 仅安装运行时最小依赖
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# 拷贝 V2 服务端核心代码与业务数据（不含大模型权重与原始航拍大图，大图通过卷挂载）
COPY mcp_server.py /app/mcp_server.py
COPY scripts/eldor_classes.py /app/scripts/eldor_classes.py
COPY scripts/reset_seed_kg.py /app/scripts/reset_seed_kg.py
COPY data/business /app/data/business
COPY data/knowledge_graph /app/data/knowledge_graph
COPY data/metadata /app/data/metadata
COPY data/regulations /app/data/regulations
COPY skills /app/skills

# 预留航拍切片挂载目录
RUN mkdir -p /data/eldor_images
ENV ELDOR_IMAGE_DIR=/data/eldor_images

EXPOSE 8001

CMD ["python", "mcp_server.py"]
