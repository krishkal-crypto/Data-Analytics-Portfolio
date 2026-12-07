# Data Analytics Portfolio

**Krishna · SQL · Data Modeling · Business Intelligence**

Four independent analytics case studies using public data. Each project includes executable SQL, a published aggregate dataset, validation checks and a standalone interactive dashboard.

| Project | Decision | Public source | Dashboard |
|---|---|---|---|
| [Healthcare Enterprise Analytics](healthcare/) | Identify conditions and states for readmission review | CMS FY 2026 HRRP | [HTML](healthcare/dashboard.html) |
| [Banking and Financial Analytics](finance/) | Compare balance sheets, liquidity and profitability | FDIC BankFind | [HTML](finance/dashboard.html) |
| [E-commerce Business Intelligence](ecommerce/) | Monitor recorded sales, cancellations and markets | UCI Online Retail II | [HTML](ecommerce/dashboard.html) |
| [University of Michigan–Flint Enrollment](university/) | Track undergraduate and graduate enrollment | NCES IPEDS | [HTML](university/dashboard.html) |

Download a dashboard HTML file from GitHub and open it in a browser. It contains its own data and works offline. Keep the corresponding `data` folder next to it to use the CSV download link.

## Reproduce the analysis

From the repository root, use a Python 3.11+ environment.

```bash
python -m pip install -r pipeline/requirements.txt
python pipeline/extract.py
python pipeline/build.py
```

Append a project folder name to either command to run it independently. Extraction caches original publications in `.cache/`. Python handles downloads, container conversion and dashboard export. DuckDB SQL builds the dimensions, facts, aggregations and analytical windows. The build stops when grain, coverage or reconciliation checks fail. FDIC and IPEDS source files may receive revisions, so refreshed results can vary.

The project pages link to BI integration files and explain metric definitions. Earlier synthetic prototypes are preserved in Git history.
