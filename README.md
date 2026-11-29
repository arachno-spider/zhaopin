# zhaopin

招聘垂直爬虫（Scrapy 2.x），合并了原 [job_search](../job_search)（拉勾、腾讯招聘）
与 [tencent-zhaopin](../tencent-zhaopin) 两个 2017–2019 年的旧项目。

设计原则：**一个垂直一个仓库，一个站点一个 spider**，共用 items / pipeline / 配置。
旧项目代码（Scrapy 1.4 + Python 2 + MySQL/MongoDB）不再兼容，这里按现代 Scrapy 重写，
解析逻辑与字段从旧项目迁移，选择器沿用当时页面结构，目标站点改版后只需改 `zhaopin/parsers.py`。

## 安装

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

## 运行

```bash
scrapy crawl lagou      # 拉勾职位列表
scrapy crawl tencent    # 腾讯招聘（列表 + 详情）
scrapy list             # 查看已注册的 spider
```

结果默认追加写入 `./data/<spider>.jsonl`（可用 `ZHAOPIN_OUT_DIR` 改目录）。

## 数据字段

`JobItem`（`zhaopin/items.py`）：`source, job_id, title, company, company_id, location,
salary, job_type, headcount, posted_at, url, department, responsibilities,
requirements, description`。

## 新增一个招聘站点

1. 在 `zhaopin/parsers.py` 加 `parse_<site>_list(html)`（纯函数）；
2. 在 `zhaopin/spiders/<site>.py` 写 spider：列表页 `parse()` 里调用解析函数并 `yield JobItem(source="<site>", ...)`；
3. 在 `tests/test_parsers.py` 用页面 fixture 加单测；
4. 补 `allowed_domains`、起始 URL 和翻页逻辑。

## 现状说明

- 拉勾、腾讯招聘的页面在 2017 年后均有过改版，现有选择器用于演示结构，跑真实站点前需先核对；
- 拉勾有较强反爬（登录/风控），原项目用 `scrapy-redis` 分布式 + 登录，这里保留最简结构；
- 如需分布式，可加 `scrapy-redis` 的 scheduler/dupefilter，而不改解析层。

## 测试与 CI

```bash
pytest -q      # 解析层 + pipeline
scrapy list    # 校验 spider 能加载
```

CI：`.github/workflows/ci.yml`（Python 3.11/3.12）。
