# 云端 RTX 4090（AutoDL）一键体验 V2 生态解译 VLM 小白教程

本文件夹已为你准备好所有脚本，不需要改任何代码路径，照着下面 5 步复制粘贴即可跑通。

## 第 1 步：开机并上传 2 个东西到云端
1. 打开 AutoDL，开机你的 RTX 4090 24GB 实例（自带 llamafactory 环境）。
2. 在 AutoDL 的 JupyterLab 文件管理进入数据盘 `/root/autodl-tmp/`，新建文件夹 `ict_v2`，把你 Mac 本地这 2 个东西传进去：
   - `/Users/avery/Desktop/ict/eco_vlm_lora_v2.zip`（153 MB，队友训好的 LoRA 权重）
   - 整个 `/Users/avery/Desktop/ict/eco_agent_code_v2/cloud_4090_quickstart/` 文件夹

上传后，云端目录结构如下：
```text
/root/autodl-tmp/ict_v2/
├── eco_vlm_lora_v2.zip
└── cloud_4090_quickstart/
    ├── 01_setup_env_and_download.sh
    ├── 02_start_vlm_api.sh
    ├── 03_test_vlm_client.py
    ├── 04_quick_infer_no_api.py
    └── download_demo_images.py
```

## 第 2 步：一键解压 LoRA、下载基座与 7 张验证集测试图
在云端打开终端（Terminal），复制粘贴运行：

```bash
cd /root/autodl-tmp/ict_v2/cloud_4090_quickstart
bash 01_setup_env_and_download.sh
```

脚本会自动完成：
1. 配置 AutoDL 数据盘缓存，防止系统盘爆满；
2. 解压 `eco_vlm_lora_v2.zip`；
3. 从国内 ModelScope 下载 `Qwen2.5-VL-7B-Instruct` 基座（约 16GB，通常 2 到 4 分钟）；
4. 从 `IRSC/ELDOR-sample` 下载 7 张验证集航拍图（含采矿筏、建筑、裸地、水体、纯森林）和真值 `ground_truth.json`。

## 第 3 步：一键启动 VLM 多模态 API 服务
保持当前终端不变，运行：

```bash
bash 02_start_vlm_api.sh
```

等待约 20 到 40 秒加载显存，看到终端提示服务已在 6006 端口运行即可（不要关闭这个终端）。

## 第 4 步：新开一个终端，一键跑通 7 张图并对照真值
点 JupyterLab 左上角加号新开一个终端，运行：

```bash
cd /root/autodl-tmp/ict_v2/cloud_4090_quickstart
python3 03_test_vlm_client.py --demo-dir /root/autodl-tmp/ict_v2/demo_images
```

终端会逐张打印推理耗时、模型预测 JSON、真实标注 JSON，并核验 JSON 合规率、主导地物、纯森林早停及采矿筏/建筑等稀有目标。

- 测任意单张航拍图：`python3 03_test_vlm_client.py --image /你的图片路径.jpg`
- 若 `llamafactory-cli api` 报错，直接跑免 API 备用脚本：`python3 04_quick_infer_no_api.py --demo-dir /root/autodl-tmp/ict_v2/demo_images`

## 第 5 步：（可选）在 Mac 上远程调用云端 4090 的 API
通过 AutoDL 控制台「自定义服务」或 SSH 隧道将云端 6006 端口映射到本地 6006 后，在 Mac 终端运行：

```bash
cd /Users/avery/Desktop/ict
source .venv/bin/activate
python3 eco_agent_code_v2/cloud_4090_quickstart/03_test_vlm_client.py \
  --base-url http://localhost:6006/v1 \
  --image /你Mac上的任意图片.jpg
```

## 测完务必关机省钱
在 API 终端按 `Ctrl + C` 停止服务，回到 AutoDL 控制台点击关机。下次开机基座模型和测试图都在数据盘 `/root/autodl-tmp/ict_v2/` 中，直接跑 `bash 02_start_vlm_api.sh` 即可启动。
