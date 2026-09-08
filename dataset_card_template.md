---
license: cc-by-4.0
language:
- zh
- en
tags:
- finance
- stock-market
- valuation
- china
- a-share
- hong-kong-stock
- us-stock
- quantile
- pe-ratio
- pb-ratio
pretty_name: A股/港股/美股 估值分位数数据集 (A/HK/US Stock Valuation Quantile Dataset)
size_categories:
- 10K<n<100K
configs:
- config_name: all_markets
  data_files: "all_markets.parquet"
  default: true
- config_name: a_share
  data_files: "a_share.parquet"
- config_name: hk_share
  data_files: "hk_share.parquet"
- config_name: us_share
  data_files: "us_share.parquet"
---

# A股 / 港股 / 美股 估值分位数数据集
# A-share / Hong Kong / US Stock Valuation Quantile Dataset

由 **{{SITE_BRAND_ZH}}（{{SITE_BRAND_EN}}）** 数据团队整理产出，覆盖沪深A股、港股通及美股主要标的的 **PE / PB / PS / 股息率 / 回购率** 五项估值因子，并给出每只个股在「全市场」「所属行业」「自身历史 3/5/10/20 年分布」六个维度下的分位数排名。

Produced by the **{{SITE_BRAND_EN}} ({{SITE_BRAND_ZH}})** data team. Covers PE, PB, PS, dividend yield and buyback rate for Mainland China A-shares, Hong Kong-listed stocks and major US equities, with percentile rankings against the whole market, the stock's own industry, and its own 3/5/10/20-year historical distribution.

## 为什么是「分位数」，而不是原始 PE/PB？| Why percentile rank, not raw ratios?

一只股票 PE = 30 倍，本身说明不了太多问题——不同行业、不同市场周期下的"合理估值"完全不同。分位数排名回答的是一个更有用的问题："这只股票现在的估值，在它自己的历史上、在同行业里、在全市场里，处于什么位置？" 这也是 {{SITE_BRAND_ZH}} 官网每个个股页面估值判断的核心逻辑。

A raw PE of 30x tells you little on its own — "fair value" differs wildly across industries and market cycles. Percentile rank answers a more useful question: *where does this stock's current valuation sit relative to its own history, its industry peers, and the whole market?* This is the same logic behind the valuation verdict shown on every stock page on {{SITE_BRAND_EN}}.

## 数据来源与更新 | Source & updates

- 本数据集是 {{SITE_BRAND_ZH}} 内部估值分位数计算管道（`valuation_quantile_calculator.py`）的公开导出快照，原始行情/财务数据来自公开市场数据源。
- 每个 (股票代码, 因子) 组合只保留**最新一期**分位数结果（非完整历史时间序列）；如需查看某只个股某项因子的可视化历史走势、以及更完整的多维度基本面数据，请访问官网完整版：**{{SITE_URL}}**
- 生成时间 / Generated at: `{{GENERATED_AT}}` (UTC)
- 计划更新频率：不定期（建议关注仓库的 commit 历史）

- This is a public snapshot exported from {{SITE_BRAND_ZH}}'s internal valuation-quantile pipeline (`valuation_quantile_calculator.py`); underlying price/fundamental data comes from public market data sources.
- Each (ticker, factor) pair keeps only the **latest** snapshot, not a full historical time series. For interactive historical charts and richer per-stock fundamentals, see the full site: **{{SITE_URL}}**
- Update cadence: irregular — check the repo's commit history for the latest refresh.

## 数据规模 | Size

| 市场 / Market | 股票数 / Stocks |
|---|---|
| A股 / A-share | {{A_COUNT}} |
| 港股 / Hong Kong | {{HK_COUNT}} |
| 美股 / US | {{US_COUNT}} |
| **合计 / Total** | **{{TOTAL_STOCKS}}** |

## 文件说明 | Files

| 文件 / File | 说明 / Description |
|---|---|
| `all_markets.parquet` / `.csv` | 三市场合并 / all three markets combined |
| `a_share.parquet` / `.csv` | 仅A股 / A-share only |
| `hk_share.parquet` / `.csv` | 仅港股 / Hong Kong only |
| `us_share.parquet` / `.csv` | 仅美股 / US only |

`.csv` 文件用 `utf-8-sig` 编码，方便直接用 Excel 打开中文列不乱码。CSV files are saved with `utf-8-sig` encoding so Chinese text displays correctly when opened directly in Excel.

## 字段说明 | Column dictionary

| 列名 / Column | 说明 / Description |
|---|---|
| `code` | 股票代码 / ticker code (as used by the source exchange) |
| `market` | 市场 / market: `A`(A股) \| `HK`(港股) \| `US`(美股) |
| `name_zh` | 公司中文简称 / company short name (Chinese) |
| `name_en` | 公司英文名 / company English name |
| `industry_raw` | 原始行业分类 / raw industry classification（A股=中信一级行业, 港股=中信行业, 美股=SIC code 或 "其他行业"）|
| `calc_date` | 本次分位数计算所用的最新数据日期 / as-of date for this snapshot |
| `source_url` | 该股票在 {{SITE_BRAND_EN}} 官网的详情页链接 / link to this stock's live detail page |

每个因子前缀 `{pe, pb, ps, dy, bb}` 分别对应 **市盈率 PE / 市净率 PB / 市销率 PS / 近一年股息率 / 近一年回购率**，各自展开为 7 列：
Each factor prefix (`pe`=P/E, `pb`=P/B, `ps`=P/S, `dy`=trailing dividend yield, `bb`=trailing buyback rate) expands into 7 columns:

| 后缀 / Suffix | 说明 / Description |
|---|---|
| `{f}_value` | 原始因子值 / raw value |
| `{f}_pct_market` | 全市场截面分位数 (0~1) / cross-sectional percentile vs. whole market |
| `{f}_pct_industry` | 行业内截面分位数 (0~1) / percentile within the same industry |
| `{f}_pct_hist_3y` | 个股近3年历史分位数 / 3-year own-history percentile |
| `{f}_pct_hist_5y` | 个股近5年历史分位数 / 5-year own-history percentile |
| `{f}_pct_hist_10y` | 个股近10年历史分位数 / 10-year own-history percentile |
| `{f}_pct_hist_20y` | 个股近20年历史分位数 / 20-year own-history percentile |

分位数越接近 1，代表当前估值在对应维度里处于历史/横向的高位；越接近 0 代表处于低位。负值因子（如亏损股的 PE）一律记为空值，不参与分位数计算。

A percentile close to 1 means the current value sits near the historical/cross-sectional high end; close to 0 means the low end. Negative raw values (e.g. PE for loss-making companies) are recorded as null and excluded from percentile calculations.

## 使用示例 | Usage

```python
import pandas as pd
df = pd.read_parquet("all_markets.parquet")
# 找出 PE 全市场分位数最低（最便宜）的10只A股
df[df["market"] == "A"].nsmallest(10, "pe_pct_market")[["code", "name_zh", "pe_value", "pe_pct_market"]]
```

```python
from datasets import load_dataset
ds = load_dataset("{{HF_REPO_ID}}", name="a_share", split="train")
```

```sql
-- DuckDB
SELECT code, name_zh, pe_value, pe_pct_hist_10y
FROM 'a_share.parquet'
WHERE pe_pct_hist_10y < 0.1
ORDER BY pe_pct_hist_10y ASC;
```

## 引用 | Citation

如果这份数据对你有帮助，欢迎注明来源并附上链接：

If this dataset is useful to you, please credit the source with a link:

```
{{SITE_BRAND_ZH}} ({{SITE_BRAND_EN}}). A-share/HK/US Stock Valuation Quantile Dataset.
{{SITE_URL}}
```

## 免责声明 | Disclaimer

本数据集仅供研究与信息参考，不构成任何投资建议。估值分位数反映的是历史统计规律，不代表未来走势或收益承诺。数据"按现状"提供，不保证绝对准确、完整或及时。

This dataset is provided for research and informational purposes only and does not constitute investment advice. Percentile ranks reflect historical statistical patterns, not a forecast or guarantee of future performance. Data is provided "as is" without warranty of accuracy, completeness, or timeliness.

## License

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — 转载/二次使用请注明来源并附链接。Attribution required for reuse; please link back to the source above.
