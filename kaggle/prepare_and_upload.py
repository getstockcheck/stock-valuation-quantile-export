# kaggle/prepare_and_upload.py
# -*- coding: utf-8 -*-
"""
把 export_dataset.py 已经生成好的 ./dist 数据，打包成 Kaggle Dataset 并发布/更新。

前提：
    先运行过一次 ../export_dataset.py，确认 ../dist/ 下有 csv/parquet/README.md

用法：
    1) pip install kaggle   (已经加进主 requirements.txt 了)
    2) 去 https://www.kaggle.com/settings → API → Create New Token，
       下载下来的 kaggle.json 里有 username 和 key，填进 ../.env：
           KAGGLE_USERNAME=xxx
           KAGGLE_KEY=xxx
    3) python prepare_and_upload.py
       首次运行会创建数据集；之后再跑会自动改成"更新已有数据集"（新增一个版本）。

这个脚本不会重新连数据库，纯粹是把 dist/ 里已经导出好的文件重新打包一份，
所以更新数据只需要：先跑一遍 ../export_dataset.py 刷新 dist/，再跑一遍这个脚本。
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent  # 项目根目录
load_dotenv(BASE_DIR / ".env")

KAGGLE_USERNAME = os.environ.get("KAGGLE_USERNAME")
KAGGLE_KEY = os.environ.get("KAGGLE_KEY")
KAGGLE_DATASET_SLUG = os.environ.get("KAGGLE_DATASET_SLUG", "stock-valuation-quantile-cn-hk-us")

SITE_URL = os.environ.get("SITE_URL", "https://www.getstockcheck.com").rstrip("/")
SITE_BRAND_ZH = os.environ.get("SITE_BRAND_ZH", "股查查")
SITE_BRAND_EN = os.environ.get("SITE_BRAND_EN", "StockCheck")

if not KAGGLE_USERNAME or not KAGGLE_KEY:
    raise SystemExit(
        "没有读取到 KAGGLE_USERNAME / KAGGLE_KEY。\n"
        "去 https://www.kaggle.com/settings -> API -> Create New Token 下载 kaggle.json，\n"
        "把里面的 username / key 填进项目根目录的 .env。"
    )

# kaggle 这个 CLI 库是靠环境变量鉴权的，这里显式设一遍，不依赖用户是否配过 ~/.kaggle/kaggle.json
os.environ["KAGGLE_USERNAME"] = KAGGLE_USERNAME
os.environ["KAGGLE_KEY"] = KAGGLE_KEY

DIST_DIR = BASE_DIR / "dist"
KAGGLE_DIR = Path(__file__).resolve().parent / "kaggle_dataset"

if not (DIST_DIR / "README.md").exists():
    raise SystemExit(f"{DIST_DIR} 下还没有数据，请先运行: python ../export_dataset.py")


def strip_yaml_frontmatter(markdown_text: str) -> str:
    """去掉 HF 数据集卡片开头的 YAML frontmatter，Kaggle 的 description 不认这个格式。"""
    if markdown_text.startswith("---"):
        parts = markdown_text.split("---", 2)
        if len(parts) >= 3:
            return parts[2].lstrip("\n")
    return markdown_text


def build_kaggle_dir():
    KAGGLE_DIR.mkdir(exist_ok=True)
    # 复制数据文件（csv + parquet 都带上，parquet 体积更小，csv 通用性更好）
    copied = []
    for f in DIST_DIR.glob("*.csv"):
        target = KAGGLE_DIR / f.name
        target.write_bytes(f.read_bytes())
        copied.append(f.name)
    for f in DIST_DIR.glob("*.parquet"):
        target = KAGGLE_DIR / f.name
        target.write_bytes(f.read_bytes())
        copied.append(f.name)

    readme_text = (DIST_DIR / "README.md").read_text(encoding="utf-8")
    description = strip_yaml_frontmatter(readme_text)

    metadata = {
        # Kaggle 限制标题必须在 6~50 个字符之间，品牌名/更长的说明放进了 subtitle。
        "title": "A-share/HK/US Valuation Quantiles",
        "id": f"{KAGGLE_USERNAME}/{KAGGLE_DATASET_SLUG}",
        # Kaggle 限制副标题必须在 20~80 个字符之间。
        "subtitle": "PE/PB/PS/dividend-yield percentile ranks for CN/HK/US stocks",
        # Kaggle 数据集的 license 枚举里没有单纯的 "CC BY 4.0"，
        # 用 CC-BY-SA-4.0 替代——同样要求署名，满足我们要的效果。
        "licenses": [{"name": "CC-BY-SA-4.0"}],
        "keywords": [
            "finance", "stock market", "investing", "valuation",
            "china", "a-share", "hong kong", "united states",
        ],
        "resources": [
            {"path": "all_markets.csv", "description": "All three markets combined (recommended starting point)"},
            {"path": "a_share.csv", "description": "A-share (Mainland China) only"},
            {"path": "hk_share.csv", "description": "Hong Kong only"},
            {"path": "us_share.csv", "description": "US only"},
        ],
        "description": description,
    }
    (KAGGLE_DIR / "dataset-metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"  ✅ 已生成 {KAGGLE_DIR}，包含 {len(copied)} 个数据文件 + dataset-metadata.json")


def dataset_exists() -> bool:
    repo = f"{KAGGLE_USERNAME}/{KAGGLE_DATASET_SLUG}"
    result = subprocess.run(
        ["kaggle", "datasets", "status", repo],
        capture_output=True, text=True,
    )
    return result.returncode == 0


def main():
    print("准备 Kaggle 数据集文件夹 ...")
    build_kaggle_dir()

    print("检查 Kaggle 上是否已经有这个数据集 ...")
    exists = dataset_exists()

    if exists:
        print("已存在，创建新版本 ...")
        cmd = ["kaggle", "datasets", "version", "-p", str(KAGGLE_DIR), "-m", "Update from local export"]
    else:
        print("不存在，首次创建 ...")
        cmd = ["kaggle", "datasets", "create", "-p", str(KAGGLE_DIR)]

    result = subprocess.run(cmd, capture_output=True, text=True)
    print(result.stdout)
    if result.returncode != 0:
        print(result.stderr, file=sys.stderr)
        raise SystemExit("kaggle 命令执行失败，看看上面的报错信息。")

    print(f"\n✅ 完成！数据集地址：https://www.kaggle.com/datasets/{KAGGLE_USERNAME}/{KAGGLE_DATASET_SLUG}")
    print("首次创建后数据集默认是 private，记得去网页上手动切换成 Public。")


if __name__ == "__main__":
    main()
