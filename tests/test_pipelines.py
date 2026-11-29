"""Pipeline 单测：去重与 JSONL 落盘。"""

import json

import pytest
from scrapy.exceptions import DropItem

from zhaopin.pipelines import DuplicateFilterPipeline, JsonLinesPipeline


class DummySpider:
    name = "dummy"


def test_duplicate_filter():
    pipeline = DuplicateFilterPipeline()
    pipeline.open_spider(DummySpider())
    item = {"url": "https://example.com/job/1", "title": "后端"}
    assert pipeline.process_item(item, DummySpider()) is item
    with pytest.raises(DropItem):
        pipeline.process_item(dict(item), DummySpider())


def test_jsonlines_pipeline(tmp_path, monkeypatch):
    monkeypatch.setenv("ZHAOPIN_OUT_DIR", str(tmp_path))
    pipeline = JsonLinesPipeline()
    pipeline.open_spider(DummySpider())
    pipeline.process_item({"title": "后端", "salary": "20k"}, DummySpider())
    pipeline.close_spider(DummySpider())

    lines = (tmp_path / "dummy.jsonl").read_text(encoding="utf-8").splitlines()
    assert json.loads(lines[0]) == {"title": "后端", "salary": "20k"}
