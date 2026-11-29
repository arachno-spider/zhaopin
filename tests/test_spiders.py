"""Spider 级测试：列表 -> 详情、翻页、首页 0 条保护。"""

import pytest
from scrapy.exceptions import CloseSpider
from scrapy.http import HtmlResponse, Request
from test_parsers import LAGOU_DETAIL, LAGOU_LIST, TENCENT_DETAIL, TENCENT_LIST

from zhaopin.items import JobItem
from zhaopin.spiders.lagou import LagouSpider
from zhaopin.spiders.tencent import TencentSpider


def make_response(url: str, body: str, status: int = 200) -> HtmlResponse:
    return HtmlResponse(
        url=url,
        body=body.encode("utf-8"),
        encoding="utf-8",
        status=status,
        request=Request(url),
    )


def test_lagou_parse_follows_detail():
    spider = LagouSpider()
    out = list(spider.parse(make_response("https://www.lagou.com/zhaopin/", LAGOU_LIST)))

    requests = [item for item in out if isinstance(item, Request)]
    assert len(requests) == 2
    assert all(request.callback == spider.parse_detail for request in requests)
    assert requests[0].cb_kwargs["item"]["job_id"] == "1001"


def test_lagou_parse_can_skip_details():
    spider = LagouSpider(crawl_details="0")
    out = list(spider.parse(make_response("https://www.lagou.com/zhaopin/", LAGOU_LIST)))

    assert len(out) == 2
    assert all(isinstance(item, JobItem) for item in out)
    assert out[0]["title"] == "Python 后端工程师"


def test_lagou_detail_is_merged():
    spider = LagouSpider()
    item = JobItem(source="lagou", title="Python 后端工程师", url="https://www.lagou.com/jobs/1001.html")
    out = list(spider.parse_detail(make_response("https://www.lagou.com/jobs/1001.html", LAGOU_DETAIL), item))

    assert out[0]["description"] == "负责服务端开发 参与架构设计"
    assert out[0]["department"] == "平台研发部"


def test_lagou_empty_first_page_closes():
    spider = LagouSpider()
    with pytest.raises(CloseSpider):
        list(spider.parse(make_response("https://www.lagou.com/zhaopin/", "<html></html>")))


def test_lagou_blocked_page_closes():
    spider = LagouSpider()
    with pytest.raises(CloseSpider):
        list(spider.parse(make_response("https://www.lagou.com/zhaopin/", "", status=403)))


def test_tencent_parse_follows_detail():
    spider = TencentSpider()
    out = list(spider.parse(make_response("https://hr.tencent.com/position.php?&start=0", TENCENT_LIST)))

    requests = [item for item in out if isinstance(item, Request)]
    assert len(requests) == 2
    assert all(request.callback == spider.parse_detail for request in requests)
    assert requests[0].cb_kwargs["item"]["job_id"] == "1"


def test_tencent_detail_is_merged():
    spider = TencentSpider()
    item = JobItem(source="tencent", title="后台开发工程师", url="https://hr.tencent.com/position_detail.php?id=1")
    out = list(
        spider.parse_detail(
            make_response("https://hr.tencent.com/position_detail.php?id=1", TENCENT_DETAIL),
            item,
        )
    )

    assert out[0]["responsibilities"] == "负责后台服务开发 负责性能优化"
    assert out[0]["requirements"] == "熟悉 Python 熟悉 MySQL"


def test_tencent_empty_first_page_closes():
    spider = TencentSpider()
    with pytest.raises(CloseSpider):
        list(spider.parse(make_response("https://hr.tencent.com/position.php?&start=0", "<html></html>")))
