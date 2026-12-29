# 应用市场调查

本目录是定时任务“每日应用市场调查”的固定输出目录。原工作区中的历史调查文件已整体迁移到这里。

## 目录结构

```text
应用市场调查/
├── README.md                  # 本说明
├── 2026-12-15/               # 基线期
│   ├── 2026年12月移动应用市场调查.pdf
│   ├── 2026年12月移动应用市场调查.html
│   ├── 2026年12月移动应用市场调查.md
│   ├── app_market_data_2026-12-15.xlsx
│   ├── charts/               # 图表 PNG
│   ├── data/raw/             # Apple/小米原始数据
│   ├── data.json             # 整理后的榜单数据
│   └── prepare_data.py / make_charts.py / make_excel.py / build_report.py
├── 2026-12-18/               # 上期日报（对比 2026-12-15）
│   ├── 2026年12月18日应用市场调查.pdf
│   ├── 2026年12月18日应用市场调查.html
│   ├── 2026年12月18日应用市场调查.md
│   ├── app_market_data_2026-12-18.xlsx
│   ├── charts/
│   ├── data/raw/
│   ├── data.json
│   └── prepare_data.py / make_charts.py / make_excel.py / build_report.py
├── 2026-12-27/               # 日报（补跑 12-26；对比 2026-12-18）
│   ├── 2026年12月27日应用市场调查.pdf
│   ├── 2026年12月27日应用市场调查.html
│   ├── 2026年12月27日应用市场调查.md
│   ├── app_market_data_2026-12-27.xlsx
│   ├── charts/
│   ├── data/raw/
│   ├── data.json
│   └── prepare_data.py / make_charts.py / make_excel.py / build_report.py
└── 2026-12-29/               # 本期精简版（手动单次；对比 2026-12-27）
    ├── 2026年12月29日应用市场调查.pdf
    ├── 2026年12月29日应用市场调查.html
    ├── 2026年12月29日应用市场调查.md
    ├── app_market_data_2026-12-29.xlsx
    ├── charts/
    ├── data/raw/
    ├── data.json
    └── prepare_data.py / make_charts.py / make_excel.py / build_report.py
```

## 期数索引

| 日期 | 类型 | 报告 | 数据附表 |
|---|---|---|---|
| 2026-12-15 | 基线（首期） | `2026-12-15/2026年12月移动应用市场调查.pdf` | `2026-12-15/app_market_data_2026-12-15.xlsx` |
| 2026-12-18 | 日报（对比 12-15） | `2026-12-18/2026年12月18日应用市场调查.pdf` | `2026-12-18/app_market_data_2026-12-18.xlsx` |
| 2026-12-27 | 日报（补跑 12-26，对比 12-18） | `2026-12-27/2026年12月27日应用市场调查.pdf` | `2026-12-27/app_market_data_2026-12-27.xlsx` |
| 2026-12-29 | 本期精简版（手动单次，对比 12-27） | `2026-12-29/2026年12月29日应用市场调查.pdf` | `2026-12-29/app_market_data_2026-12-29.xlsx` |

## 每日运行约定

- 新一期统一新建日期目录：`/Users/a1-6/Desktop/应用市场调查/YYYY-MM-DD/`。
- 每期内保留报告 PDF/HTML/MD、数据附表 XLSX、`charts/`、`data/raw/`、`data.json` 和制作脚本。
- 以上一期报告为基线做对比；完成后在本文件“期数索引”中追加本期记录。
- 报告命名：`YYYY年MM月DD日应用市场调查.pdf/html/md`；数据附表命名：`app_market_data_YYYY-MM-DD.xlsx`。
- 不再向 `/Users/a1-6/Documents/deepseek-harness/default-workspace/` 写入本任务的新文件。

## 报告写法约定

- 读者不一定了解这些 App：每提到一个 App，首次出现时用一句话讲清它的具体用途。
- 先归类再举例：按普通用户能懂的类型（设备配套、短剧、AI 助手、AI 办公、购物、支付、政务、旅行等）说明为什么受欢迎，每类列 2-3 个代表 App。
- 正文精简到 5-8 页；Top10 和代表性变化写进正文，完整 Top100 明细放数据附表。
- 用对比上期的方式写变化，避免重复复述整个市场。

## 数据口径

- App Store：Apple Marketing Tools RSS（Top Free）、iTunes RSS（Top Grossing）、iTunes Lookup API（上线日期、类目、评分数）；Top100 为免费应用榜（不含游戏）。
- 国内安卓：小米应用商店实时 Top100；华为 AppGallery 采用年度榜/公开榜单；Google Play 没有公开的实时 Top100 API，采用年度榜、Sensor Tower、AndroidRank 等替代。
- 榜单为时点数据，排名会受买量、活动、算法和地区差异影响；同一 App 的活动名称变化不计入新增 App。

## 复现

在对应日期目录内运行：

```bash
python3 prepare_data.py     # 需要 data/raw 原始文件
python3 make_charts.py
python3 make_excel.py
python3 build_report.py
# 用 Chrome 将 HTML 打印为 PDF
```
