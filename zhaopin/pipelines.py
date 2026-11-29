"""Pipeline：URL 去重 + JSON Lines 落盘（默认 ./data/<spider>.jsonl）。"""

from __future__ import annotations

import json
import os

from itemadapter import ItemAdapter
from scrapy.exceptions import DropItem


class DuplicateFilterPipeline:
    def open_spider(self, spider):
        self.seen: set[str] = set()

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        url = adapter.get("url")
        if url:
            if url in self.seen:
                raise DropItem(f"duplicate job: {url}")
            self.seen.add(url)
        return item


class JsonLinesPipeline:
    def open_spider(self, spider):
        out_dir = os.environ.get("ZHAOPIN_OUT_DIR", "data")
        os.makedirs(out_dir, exist_ok=True)
        self.path = os.path.join(out_dir, f"{spider.name}.jsonl")
        self.file = open(self.path, "a", encoding="utf-8")

    def close_spider(self, spider):
        if getattr(self, "file", None):
            self.file.close()

    def process_item(self, item, spider):
        self.file.write(json.dumps(dict(ItemAdapter(item)), ensure_ascii=False, default=str) + "\n")
        self.file.flush()
        return item
