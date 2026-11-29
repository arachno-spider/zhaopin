import scrapy
from scrapy.exceptions import CloseSpider

from zhaopin.items import JobItem
from zhaopin.parsers import parse_lagou_detail, parse_lagou_list


class LagouSpider(scrapy.Spider):
    """拉勾职位列表（可选详情）。

    登录/反爬策略变化后，优先调整 parsers.parse_lagou_list / parse_lagou_detail。
    不想抓详情时用 `-a crawl_details=0`。
    """

    name = "lagou"
    allowed_domains = ["lagou.com"]
    start_urls = ["https://www.lagou.com/zhaopin/"]
    handle_httpstatus_list = [403, 404]

    def __init__(self, crawl_details: str = "1", *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.crawl_details = str(crawl_details).lower() not in {"0", "false", "no", "off"}

    def parse(self, response):
        if response.status in (403, 404):
            raise CloseSpider(f"lagou 列表页被拦截或不存在：HTTP {response.status}")

        jobs = parse_lagou_list(response.text)
        self.logger.info("lagou: 本页解析到 %d 个职位", len(jobs))
        if not jobs and response.meta.get("page", 1) == 1:
            raise CloseSpider("lagou 首页未解析到职位，选择器可能已失效或被反爬拦截")

        for job in jobs:
            item = JobItem(source="lagou", **job)
            if self.crawl_details and job.get("url"):
                yield response.follow(
                    job["url"],
                    callback=self.parse_detail,
                    cb_kwargs={"item": item},
                )
            else:
                yield item

        next_url = response.xpath('//a[contains(text(), "下一页")]/@href').get()
        if next_url:
            yield response.follow(
                next_url,
                callback=self.parse,
                meta={"page": response.meta.get("page", 1) + 1},
            )

    def parse_detail(self, response, item):
        if response.status in (403, 404):
            self.logger.warning("lagou 详情页不可用（HTTP %s）：%s", response.status, response.url)
            yield item
            return
        item.update(parse_lagou_detail(response.text))
        yield item
