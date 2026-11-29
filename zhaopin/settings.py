BOT_NAME = "zhaopin"

SPIDER_MODULES = ["zhaopin.spiders"]
NEWSPIDER_MODULE = "zhaopin.spiders"

ROBOTSTXT_OBEY = False

CONCURRENT_REQUESTS = 8
DOWNLOAD_DELAY = 1.0
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_TARGET_CONCURRENCY = 4.0

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

ITEM_PIPELINES = {
    "zhaopin.pipelines.DuplicateFilterPipeline": 100,
    "zhaopin.pipelines.JsonLinesPipeline": 300,
}

FEED_EXPORT_ENCODING = "utf-8"
LOG_LEVEL = "INFO"
