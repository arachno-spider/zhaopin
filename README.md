# zhaopin

招聘垂直爬虫（Scrapy 2.x），合并了原 [job_search](../job_search)（拉勾、腾讯招聘）
与 [tencent-zhaopin](../tencent-zhaopin) 两个 2017–2019 年的旧项目。

设计原则：**一个垂直一个仓库，一个站点一个 spider**，共用 items / pipeline / 配置。
旧项目代码（Scrapy 1.4 + Python 2 + MySQL/MongoDB）不再兼容，这里按现代 Scrapy 重写，
解析逻辑与字段从旧项目迁移，选择器沿用当时页面结构，目标站点改版后只需改 `zhaopin/parsers.py`。

## 安装

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pip install -e . --no-deps --no-build-isolation
```

## 运行

```bash
scrapy crawl lagou                    # 拉勾职位列表 + 详情
scrapy crawl lagou -a crawl_details=0 # 只要列表，不请求详情页
scrapy crawl tencent                  # 腾讯招聘（列表 + 详情）
scrapy list                           # 查看已注册的 spider
```

结果**每次运行覆盖**写入 `./data/<spider>.jsonl`（可用 `ZHAOPIN_OUT_DIR` 改目录）。
需要断点续跑/跨运行去重时加 JOBDIR（此时保留已有输出并追加）：

```bash
scrapy crawl lagou -s JOBDIR=.scrapy/lagou
```

## 数据字段

`JobItem`（`zhaopin/items.py`）字段并不保证每个 spider 都填满，实际覆盖如下：

| 字段 | lagou | tencent |
| --- | --- | --- |
| `source / job_id / title / url` | ✅ | ✅ |
| `company / company_id / salary` | ✅ | — |
| `job_type / headcount / location` | — | ✅ |
| `posted_at` | 详情页 | ✅ |
| `department / description` | 详情页 | — |
| `responsibilities / requirements` | — | 详情页 |

## 新增一个招聘站点

1. 在 `zhaopin/parsers.py` 加 `parse_<site>_list(html)`（纯函数）；
2. 在 `zhaopin/spiders/<site>.py` 写 spider：列表页 `parse()` 里调用解析函数并 `yield JobItem(source="<site>", ...)`；
3. 在 `tests/test_parsers.py` 用页面 fixture 加单测，在 `tests/test_spiders.py` 加列表 → 详情/翻页测试；
4. 补 `allowed_domains`、起始 URL 和翻页逻辑；
5. 首页 0 条时抛 `CloseSpider`，让 cron 能发现选择器失效。

## 现状说明

- 拉勾、腾讯招聘的页面在 2017 年后均有过改版，现有选择器用于演示结构，跑真实站点前需先核对；
- 拉勾有较强反爬（登录/风控），原项目用 `scrapy-redis` 分布式 + 登录，这里保留最简结构；
- 首页解析到 0 条、或列表页返回 403/404 时会主动 `CloseSpider`，避免“静默成功”；
- 分页上限由 `CLOSESPIDER_PAGECOUNT=100` 兜底，防止站点异常时无限翻页；
- 如需分布式，可加 `scrapy-redis` 的 scheduler/dupefilter，而不改解析层。

## 测试与 CI

```bash
pytest -q      # 解析层 + pipeline + spider
scrapy list    # 校验 spider 能加载
```

CI：`.github/workflows/ci.yml`（Python 3.11/3.12/3.13，`ruff` + `pytest --cov`）。
