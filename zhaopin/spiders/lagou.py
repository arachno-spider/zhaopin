import scrapy

from zhaopin.items import JobItem
from zhaopin.parsers import parse_lagou_list


class LagouSpider(scrapy.Spider):
    """拉勾职位列表。登录/反爬策略变化后，优先调整 parsers.parse_lagou_list。"""

    name = "lagou"
    allowed_domains = ["lagou.com"]
    start_urls = ["https://www.lagou.com/zhaopin/"]

    def parse(self, response):
        jobs = parse_lagou_list(response.text)
        self.logger.info("lagou: 本页解析到 %d 个职位", len(jobs))
        for job in jobs:
            yield JobItem(source="lagou", **job)
        next_url = response.xpath('//a[contains(text(), "下一页")]/@href').get()
        if next_url:
            yield response.follow(next_url, callback=self.parse)
