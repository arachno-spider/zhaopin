import scrapy

from zhaopin.items import JobItem
from zhaopin.parsers import parse_tencent_detail, parse_tencent_list


class TencentSpider(scrapy.Spider):
    """腾讯招聘：列表页 + 详情页。"""

    name = "tencent"
    allowed_domains = ["tencent.com"]
    start_urls = ["http://hr.tencent.com/position.php?&start=0"]

    def parse(self, response):
        jobs = parse_tencent_list(response.text)
        self.logger.info("tencent: 本页解析到 %d 个职位", len(jobs))
        for job in jobs:
            item = JobItem(source="tencent", **job)
            if job.get("url"):
                yield response.follow(job["url"], callback=self.parse_detail, meta={"item": item})
            else:
                yield item
        next_url = response.css("#next::attr(href)").get()
        if next_url:
            yield response.follow(next_url, callback=self.parse)

    def parse_detail(self, response):
        item = response.meta["item"]
        item.update(parse_tencent_detail(response.text))
        yield item
