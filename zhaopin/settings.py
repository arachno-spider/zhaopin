"""Scrapy 配置。

输出由 Scrapy 自带 FEEDS 负责：FreshOutputPipeline 启动时清理旧文件（JOBDIR 续跑时保留），FEEDS 追加写入。
需要断点续跑/跨运行去重时用：scrapy crawl <spider> -s JOBDIR=.scrapy/<spider>
"""

import os

BOT_NAME = "zhaopin"

SPIDER_MODULES = ["zhaopin.spiders"]
NEWSPIDER_MODULE = "zhaopin.spiders"

# 默认不抓 robots.txt；需要合规抓取时设 ROBOTSTXT_OBEY=1
ROBOTSTXT_OBEY = os.environ.get("ROBOTSTXT_OBEY", "0") == "1"

CONCURRENT_REQUESTS = 8
DOWNLOAD_DELAY = 1.0
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_TARGET_CONCURRENCY = 4.0

DOWNLOAD_TIMEOUT = 30
RETRY_TIMES = 3
RETRY_HTTP_CODES = [408, 429, 500, 502, 503, 504, 522, 524]

DEFAULT_REQUEST_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

# 防止站点改版/翻页死循环：超过页数或错误数自动停
CLOSESPIDER_PAGECOUNT = 100
CLOSESPIDER_ERRORCOUNT = 20

ITEM_PIPELINES = {
    "zhaopin.pipelines.FreshOutputPipeline": 50,
    "zhaopin.pipelines.DuplicateItemPipeline": 100,
}

# 开发解析器时可开 HTTP 缓存（.scrapy/ 已在 .gitignore）
HTTPCACHE_ENABLED = os.environ.get("HTTPCACHE_ENABLED", "0") == "1"
HTTPCACHE_DIR = ".scrapy/httpcache"

REMOTE_CONTROL_ENABLED = False
TELNETCONSOLE_ENABLED = False

OUT_DIR = os.environ.get("ZHAOPIN_OUT_DIR", "data")
FEEDS = {
    os.path.join(OUT_DIR, "%(name)s.jsonl"): {
        "format": "jsonlines",
        "encoding": "utf-8",
        "mode": "append",
        "item_export_kwargs": {"ensure_ascii": False},
    }
}

FEED_EXPORT_ENCODING = "utf-8"
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
