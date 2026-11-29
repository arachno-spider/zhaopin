"""Pipeline：单次运行内按 URL 去重。

跨运行去重/断点续跑用 JOBDIR；输出由 FEEDS 负责，FreshOutputPipeline 启动时清理旧文件。
"""

import os

from itemadapter import ItemAdapter
from scrapy.exceptions import DropItem


class DuplicateItemPipeline:
    def open_spider(self, spider=None):
        self.seen: set[str] = set()

    def process_item(self, item, spider=None):
        url = ItemAdapter(item).get("url")
        if url:
            if url in self.seen:
                raise DropItem(f"duplicate item: {url}")
            self.seen.add(url)
        return item


class FreshOutputPipeline:
    """启动时删除本 spider 的上次输出。

    FEEDS 只在第一条 item 到达时才真正打开文件；如果本轮 0 条（被拦截/选择器失效），
    旧文件会原样保留，看起来像一次成功运行。这里先删掉旧文件，让“0 条”更显眼。
    """

    def __init__(self, crawler):
        self.crawler = crawler

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler)

    def open_spider(self, spider=None):
        spider = getattr(self.crawler, "spider", None)
        if spider is None:
            return
        # JOBDIR 用于断点续跑，已有输出要保留，不能删。
        if self.crawler.settings.get("JOBDIR"):
            return
        for uri in self.crawler.settings.getdict("FEEDS"):
            path = str(uri).replace("%(name)s", spider.name)
            if os.path.isfile(path):
                os.remove(path)
