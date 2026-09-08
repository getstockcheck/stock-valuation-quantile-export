# upload_to_hf.py
# -*- coding: utf-8 -*-
"""
把 export_dataset.py 生成的 ./dist 目录，整个上传成一个 Hugging Face Dataset 仓库。
重复运行是安全的：仓库已存在就直接更新文件（增量 commit），不会重建。

用法：
    1) 先运行 export_dataset.py，确认 ./dist 下已经有 parquet / csv / README.md
    2) 打开 https://huggingface.co/settings/tokens，New token → Write 权限
    3) 把 token、用户名（或组织名）、数据集名字填进 .env
    4) python upload_to_hf.py
"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from huggingface_hub import HfApi, create_repo

load_dotenv()

HF_TOKEN = os.environ.get("HF_TOKEN")
HF_USERNAME = os.environ.get("HF_USERNAME")
HF_DATASET_NAME = os.environ.get("HF_DATASET_NAME", "stock-valuation-quantile-cn-hk-us")

if not HF_TOKEN or HF_TOKEN.startswith("hf_xxxx"):
    raise SystemExit(
        "没有读取到有效的 HF_TOKEN。\n"
        "去 https://huggingface.co/settings/tokens 新建一个 Write 权限的 token，填进 .env 里。"
    )
if not HF_USERNAME or HF_USERNAME == "your-username-or-org":
    raise SystemExit("请先在 .env 里把 HF_USERNAME 改成你真实的用户名或组织名。")

DIST_DIR = Path(__file__).resolve().parent / "dist"
if not (DIST_DIR / "README.md").exists():
    raise SystemExit("dist/ 目录下还没有数据 —— 请先运行: python export_dataset.py")

repo_id = f"{HF_USERNAME}/{HF_DATASET_NAME}"
api = HfApi(token=HF_TOKEN)

print(f"确保数据集仓库存在：{repo_id}")
create_repo(repo_id=repo_id, repo_type="dataset", exist_ok=True, private=False, token=HF_TOKEN)

print(f"上传 {DIST_DIR} 下的所有文件 ...")
api.upload_folder(
    folder_path=str(DIST_DIR),
    repo_id=repo_id,
    repo_type="dataset",
    token=HF_TOKEN,
    commit_message="Update valuation quantile dataset",
)

print(f"\n✅ 完成！数据集地址：https://huggingface.co/datasets/{repo_id}")
print("接下来别忘了：去 Files and versions 之外的数据集主页确认 README 渲染正常，")
print("再去个人资料 / 组织资料页补一条到官网的链接（见教程第 4 步）。")
