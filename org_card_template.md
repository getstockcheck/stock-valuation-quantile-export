<!--
这不是给 export_dataset.py 用的文件，是手动的。

用途：Hugging Face 的「组织资料卡」本质就是你组织下一个名字必须叫 README 的
Space 仓库里的 README.md，公开后会整块显示在组织主页最上方。
做法（教程里也有）：
  1. 打开 https://huggingface.co/organizations/new 创建一个组织（如果还没有）
  2. 进组织页 → New → Space → Space name 必须精确填 "README"
     → SDK 选 Static → Visibility 选 Public → Create Space
  3. 打开这个 Space 仓库里的 README.md，把下面这段内容整个粘贴进去、保存
  4. 回组织主页刷新，就能看到这张卡片和里面的链接了
-->

<p align="center">
  <img src="https://www.getstockcheck.com/favicon.ico" width="48" alt="{{SITE_BRAND_EN}} logo" />
</p>

<h1 align="center">{{SITE_BRAND_ZH}} · {{SITE_BRAND_EN}}</h1>

<p align="center">
  A股 / 港股 / 美股 估值分位数查询与数据发布主页<br/>
  Valuation-quantile lookup and open-data hub for A-share, Hong Kong and US equities
</p>

<p align="center">
  🌐 官网 / Website：<a href="{{SITE_URL}}">{{SITE_URL}}</a><br/>
  📊 数据集 / Datasets：<a href="https://huggingface.co/{{HF_USERNAME}}">huggingface.co/{{HF_USERNAME}}</a>
</p>

<p>
  {{SITE_BRAND_ZH}}（{{SITE_BRAND_EN}}）是一个覆盖约 27,000 只 A股/港股/美股个股的估值分析网站，
  核心功能是把 PE / PB / PS / 股息率等估值指标换算成「全市场 / 行业内 / 历史 3-20 年」
  多维度分位数排名，帮助判断当前估值处于历史与横向的什么位置。我们也会不定期把部分
  轻量数据集整理后发布在这里，供研究和二次开发使用。
</p>

<p>
  {{SITE_BRAND_EN}} ({{SITE_BRAND_ZH}}) is a valuation-analysis site covering ~27,000 A-share,
  Hong Kong and US stocks. Its core feature converts raw PE / PB / PS / dividend-yield ratios
  into percentile rankings against the whole market, the stock's own industry, and its own
  3-to-20-year history. We periodically publish lightweight derived datasets here for research
  and reuse.
</p>
