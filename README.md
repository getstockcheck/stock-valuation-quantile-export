# Stock Valuation Quantile Exporter

由 [StockCheck](https://www.getstockcheck.com) 开源的一个小工具：把 A股 / 港股 / 美股的 PE / PB / PS / 股息率 / 回购率 估值分位数，从 Postgres 导出成公开可用的 CSV / Parquet 数据集，并一键发布到 Hugging Face 和 Kaggle。

A small open-source tool that exports PE / PB / PS / dividend-yield / buyback-rate valuation percentile rankings for China A-share, Hong Kong and US stocks from Postgres into publicly shareable CSV / Parquet files, and publishes them to Hugging Face and Kaggle with one command.

🌐 **完整可视化查询 / Full interactive lookup**: https://www.getstockcheck.com
📊 **Hugging Face 数据集**: `https://huggingface.co/datasets/stockcheck/stock-valuation-quantile-cn-hk-us`
📊 **Kaggle 数据集**: `https://www.kaggle.com/datasets/getstockcheck/stock-valuation-quantile-cn-hk-us`

## 这个仓库有什么 | What's in here

| 文件/文件夹 | 说明 |
|---|---|
| `export_dataset.py` | 连接 Postgres，导出宽表数据（每只股票一行，35 个估值分位数列）到 `dist/` |
| `dataset_card_template.md` | 数据集说明文档模板（字段字典、用法示例），导出时自动渲染成 `dist/README.md` |
| `upload_to_hf.py` | 把 `dist/` 发布/更新到 Hugging Face Dataset |
| `kaggle/prepare_and_upload.py` | 把 `dist/` 发布/更新到 Kaggle Dataset |
| `org_card_template.md` | Hugging Face 组织资料卡片模板 |

## 快速开始 | Quickstart

```bash
pip install -r requirements.txt
cp .env.example .env        # 填入你自己的数据库连接信息
python export_dataset.py    # 生成 dist/*.csv, dist/*.parquet, dist/README.md

# 可选：发布到 Hugging Face（.env 里补 HF_TOKEN / HF_USERNAME）
python upload_to_hf.py

# 可选：发布到 Kaggle（.env 里补 KAGGLE_USERNAME / KAGGLE_KEY）
python kaggle/prepare_and_upload.py
```

数据字段的详细说明见 [`dataset_card_template.md`](./dataset_card_template.md)（或发布后直接看数据集页面的 README）。

Full column dictionary and usage examples live in [`dataset_card_template.md`](./dataset_card_template.md) (or the rendered README on the published dataset page).

## 相关研究指南与工具 | Related Guides & Live Benchmarks

- [Historical valuation percentile methodology (3Y / 5Y / 10Y / 20Y)](https://www.getstockcheck.com/en/guides/historical-valuation-percentile-explained/)
- [Major market index valuation percentiles (US, HK, China)](https://www.getstockcheck.com/en/index_valuation.html)
- [Altman Z-Score & Beneish M-Score for China & HK stocks](https://www.getstockcheck.com/en/guides/beneish-m-score-altman-z-score-china-hong-kong/)
- [Data sources & scoring methodology (CNINFO, HKEXnews, SEC EDGAR)](https://www.getstockcheck.com/en/guides/stockcheck-methodology-data-sources/)
- [StockCheck vs. Simply Wall St vs. GuruFocus](https://www.getstockcheck.com/en/guides/stockcheck-vs-simply-wall-st-vs-gurufocus/)

## 免责声明 | Disclaimer

本工具及其产出数据仅供研究与信息参考，不构成投资建议。This tool and its output are for research/informational purposes only and do not constitute investment advice.

## License

代码采用 MIT License（见 [`LICENSE`](./LICENSE)）。导出的数据集本身采用 CC BY 4.0（署名），详见数据集页面。

Code is MIT-licensed (see [`LICENSE`](./LICENSE)). The exported dataset itself is CC BY 4.0 (attribution required) — see the dataset page for details.
