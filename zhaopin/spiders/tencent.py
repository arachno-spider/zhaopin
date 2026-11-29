import scrapy
from scrapy.exceptions import CloseSpider

from zhaopin.items import JobItem
from zhaopin.parsers import parse_tencent_detail, parse_tencent_list


class TencentSpider(scrapy.Spider):
    """腾讯招聘：列表页 + 详情页。"""

    name = "tencent"
    allowed_domains = ["tencent.com"]
    start_urls = ["https://hr.tencent.com/position.php?&start=0"]
    handle_httpstatus_list = [403, 404]

    def parse(self, response):
        if response.status in (403, 404):
            raise CloseSpider(f"腾讯招聘列表页被拦截或不存在：HTTP {response.status}")

        jobs = parse_tencent_list(response.text)
        self.logger.info("tencent: 本页解析到 %d 个职位", len(jobs))
        if not jobs and response.meta.get("page", 1) == 1:
            raise CloseSpider("腾讯招聘首页未解析到职位，选择器可能已失效")

        for job in jobs:
            item = JobItem(source="tencent", **job)
            if job.get("url"):
                yield response.follow(
                    job["url"],
                    callback=self.parse_detail,
                    cb_kwargs={"item": item},
                )
            else:
                yield item

        next_url = response.css("#next::attr(href)").get()
        if next_url:
            yield response.follow(
                next_url,
                callback=self.parse,
                meta={"page": response.meta.get("page", 1) + 1},
            )

    def parse_detail(self, response, item):
        if response.status in (403, 404):
            self.logger.warning("tencent 详情页不可用（HTTP %s）：%s", response.status, response.url)
            yield item
            return
        item.update(parse_tencent_detail(response.text))
        yield item
