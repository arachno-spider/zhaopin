"""Pipeline 单测：单次运行内按 URL 去重。"""

import pytest
from scrapy.exceptions import DropItem

from zhaopin.pipelines import DuplicateItemPipeline, FreshOutputPipeline


class DummySpider:
    name = "dummy"


def test_duplicate_filter():
    pipeline = DuplicateItemPipeline()
    pipeline.open_spider(DummySpider())
    item = {"url": "https://example.com/item/1", "title": "x"}
    assert pipeline.process_item(item, DummySpider()) is item
    with pytest.raises(DropItem):
        pipeline.process_item(dict(item), DummySpider())


def test_item_without_url_passes():
    pipeline = DuplicateItemPipeline()
    pipeline.open_spider(DummySpider())
    assert pipeline.process_item({"title": "x"}, DummySpider()) == {"title": "x"}


def test_fresh_output_removes_previous_file(tmp_path):
    target = tmp_path / "dummy.jsonl"
    target.write_text("old", encoding="utf-8")

    class FakeSettings:
        @staticmethod
        def getdict(name):
            return {str(target): {}}

        @staticmethod
        def get(name, default=None):
            return default

    class FakeCrawler:
        spider = DummySpider()
        settings = FakeSettings()

    FreshOutputPipeline.from_crawler(FakeCrawler()).open_spider()
    assert not target.exists()


def test_fresh_output_keeps_file_when_resuming(tmp_path):
    target = tmp_path / "dummy.jsonl"
    target.write_text("old", encoding="utf-8")

    class FakeSettings:
        @staticmethod
        def getdict(name):
            return {str(target): {}}

        @staticmethod
        def get(name, default=None):
            return "jobdir" if name == "JOBDIR" else default

    class FakeCrawler:
        spider = DummySpider()
        settings = FakeSettings()

    FreshOutputPipeline.from_crawler(FakeCrawler()).open_spider()
    assert target.read_text(encoding="utf-8") == "old"
