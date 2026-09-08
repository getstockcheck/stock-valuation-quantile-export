# export_dataset.py
# -*- coding: utf-8 -*-
"""
从本地 Postgres 导出一份可以公开发布的「A股 / 港股 / 美股 估值分位数」数据集。

数据来源（和你现有管道完全一致，本脚本不改也不碰你的源表）：
    result.valuation_quantile   ← valuation_quantile_calculator.py 产出
    result.company_info         （A股名称/行业）
    result.company_info_hk      （港股名称/行业）
    result.company_info_us      （美股名称/行业）

产出（写到 ./dist，不会动你的数据库）：
    dist/a_share.parquet   + a_share.csv
    dist/hk_share.parquet  + hk_share.csv
    dist/us_share.parquet  + us_share.csv
    dist/all_markets.parquet + all_markets.csv   （三市场合并，方便不用 Python 的人）
    dist/README.md         （由 dataset_card_template.md 渲染出来，就是上传后
                              Hugging Face 数据集主页显示的正文 —— 外链就放在这里）

用法：
    1) cp .env.example .env   然后把 DB_PASSWORD 改成你本地 Postgres 的真实密码
    2) pip install -r requirements.txt
    3) python export_dataset.py
"""
from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

# ============================================================
# 配置
# ============================================================
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "raw_valuation")
DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASSWORD = os.environ.get("DB_PASSWORD")

if not DB_PASSWORD:
    raise SystemExit(
        "没有读取到 DB_PASSWORD。\n"
        "请先执行: cp .env.example .env\n"
        "然后把 .env 里的 DB_PASSWORD 改成你本地 Postgres 的真实密码（和 config.py 里那份一致）。"
    )

SITE_URL = os.environ.get("SITE_URL", "https://www.getstockcheck.com").rstrip("/")
SITE_BRAND_ZH = os.environ.get("SITE_BRAND_ZH", "股查查")
SITE_BRAND_EN = os.environ.get("SITE_BRAND_EN", "StockCheck")

# 这两个只是用来在 README 的用法示例里显示一个像样的 repo 路径，
# 不填也没关系，先用占位符，等你确定了 HF 用户名/组织名再回来改 .env 重新生成一次即可。
_hf_user = os.environ.get("HF_USERNAME", "your-username-or-org")
_hf_name = os.environ.get("HF_DATASET_NAME", "stock-valuation-quantile-cn-hk-us")
HF_REPO_ID = f"{_hf_user}/{_hf_name}"

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "dist"
OUT_DIR.mkdir(exist_ok=True)

PG_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# factor_name -> 短前缀，跟 build_ssg.py 里 DB_FACTOR_KEY_MAP 保持一致，
# 方便你以后对照着自己的建站代码看列名。
FACTOR_PREFIX = {
    "pe": "pe",
    "pb": "pb",
    "ps": "ps",
    "div_yield_1y": "dy",
    "div_buyback_rate_1y": "bb",
}
# (源表列名, 宽表列名后缀)
METRIC_SUFFIXES = [
    ("factor_value", "value"),
    ("pct_market", "pct_market"),
    ("pct_industry", "pct_industry"),
    ("pct_hist_3y", "pct_hist_3y"),
    ("pct_hist_5y", "pct_hist_5y"),
    ("pct_hist_10y", "pct_hist_10y"),
    ("pct_hist_20y", "pct_hist_20y"),
]

MARKET_CONFIG = {
    "A": {
        "company_table": "result.company_info",
        "name_col": "short_name",
        "en_name_col": "english_name",
        "file_stem": "a_share",
        "label_zh": "A股",
    },
    "HK": {
        "company_table": "result.company_info_hk",
        "name_col": "short_name",
        "en_name_col": "en_short_name",
        "file_stem": "hk_share",
        "label_zh": "港股",
    },
    "US": {
        "company_table": "result.company_info_us",
        "name_col": "short_name",
        "en_name_col": "en_short_name",
        "file_stem": "us_share",
        "label_zh": "美股",
    },
}


def stock_url(code: str) -> str:
    """个股详情页链接，和 build_ssg.py 的 /zh/stock/{code}/ 路由保持一致。"""
    return f"{SITE_URL}/zh/stock/{code}/"


def load_market(engine, market: str) -> pd.DataFrame:
    cfg = MARKET_CONFIG[market]

    quant = pd.read_sql(
        text(
            "SELECT code, factor_name, calc_date, factor_value, pct_market, "
            "pct_industry, pct_hist_3y, pct_hist_5y, pct_hist_10y, pct_hist_20y, industry "
            "FROM result.valuation_quantile WHERE market = :market"
        ),
        engine,
        params={"market": market},
    )
    if quant.empty:
        print(f"  ⚠  {market} 市场在 result.valuation_quantile 里没有数据，跳过。")
        return pd.DataFrame()

    quant["calc_date"] = pd.to_datetime(quant["calc_date"]).dt.strftime("%Y-%m-%d")

    names = pd.read_sql(
        text(
            f"SELECT code, {cfg['name_col']} AS name_zh, {cfg['en_name_col']} AS name_en "
            f"FROM {cfg['company_table']}"
        ),
        engine,
    )

    # ---- 长表 -> 宽表：每个 factor_name 展开成一组列（pe_value, pe_pct_market, ...）----
    wide = quant[["code"]].drop_duplicates().set_index("code").sort_index()
    wide["calc_date"] = quant.groupby("code")["calc_date"].max()
    wide["industry_raw"] = quant.groupby("code")["industry"].first()

    for factor_name, prefix in FACTOR_PREFIX.items():
        sub = quant[quant["factor_name"] == factor_name].set_index("code")
        for src_col, suffix in METRIC_SUFFIXES:
            wide[f"{prefix}_{suffix}"] = sub[src_col]

    wide = wide.reset_index()
    wide.insert(1, "market", market)
    wide = wide.merge(names, on="code", how="left")
    wide["source_url"] = wide["code"].map(stock_url)

    id_cols = ["code", "market", "name_zh", "name_en", "industry_raw", "calc_date", "source_url"]
    factor_cols = [f"{p}_{s}" for p in FACTOR_PREFIX.values() for _, s in METRIC_SUFFIXES]
    wide = wide[id_cols + factor_cols].sort_values("code").reset_index(drop=True)
    return wide


def render_dataset_card(stats: dict) -> str:
    template_path = BASE_DIR / "dataset_card_template.md"
    template = template_path.read_text(encoding="utf-8")
    for key, value in stats.items():
        template = template.replace("{{" + key + "}}", str(value))
    return template


def main():
    print(f"连接数据库 {DB_HOST}:{DB_PORT}/{DB_NAME} ...")
    engine = create_engine(PG_URL, pool_pre_ping=True)

    frames: dict[str, pd.DataFrame] = {}
    for market, cfg in MARKET_CONFIG.items():
        print(f"读取 {cfg['label_zh']}（{market}）...")
        df = load_market(engine, market)
        frames[market] = df
        if df.empty:
            continue
        parquet_path = OUT_DIR / f"{cfg['file_stem']}.parquet"
        csv_path = OUT_DIR / f"{cfg['file_stem']}.csv"
        df.to_parquet(parquet_path, index=False)
        df.to_csv(csv_path, index=False, encoding="utf-8-sig")
        print(f"  ✅ {len(df):,} 只股票 → {parquet_path.name} / {csv_path.name}")

    non_empty = [df for df in frames.values() if not df.empty]
    if not non_empty:
        raise SystemExit(
            "三个市场都没有导出到数据 —— 请检查 result.valuation_quantile 是否已经跑过、"
            "以及 .env 里的数据库连接信息是否正确。"
        )

    combined = pd.concat(non_empty, ignore_index=True)
    combined.to_csv(OUT_DIR / "all_markets.csv", index=False, encoding="utf-8-sig")
    combined.to_parquet(OUT_DIR / "all_markets.parquet", index=False)
    print(f"  ✅ 合并文件 all_markets.csv / .parquet：共 {len(combined):,} 行")

    stats = {
        "GENERATED_AT": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "TOTAL_STOCKS": f"{len(combined):,}",
        "A_COUNT": f"{len(frames['A']):,}",
        "HK_COUNT": f"{len(frames['HK']):,}",
        "US_COUNT": f"{len(frames['US']):,}",
        "SITE_URL": SITE_URL,
        "SITE_BRAND_ZH": SITE_BRAND_ZH,
        "SITE_BRAND_EN": SITE_BRAND_EN,
        "HF_REPO_ID": HF_REPO_ID,
    }
    readme = render_dataset_card(stats)
    (OUT_DIR / "README.md").write_text(readme, encoding="utf-8")
    print("  ✅ 数据集卡片已生成：dist/README.md")

    print("\n全部完成！检查一下 dist/ 目录，确认数据和 README 都没问题，然后运行:")
    print("    python upload_to_hf.py")


if __name__ == "__main__":
    main()
