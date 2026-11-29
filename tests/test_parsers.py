"""解析层单测：fixture 按旧的拉勾 / 腾讯招聘页面结构编写。"""

from zhaopin.parsers import (
    parse_lagou_detail,
    parse_lagou_list,
    parse_tencent_detail,
    parse_tencent_list,
)

LAGOU_LIST = """
<div class="s_position_list">
  <ul class="item_con_list">
    <li data-positionid="1001" data-positionname="Python 后端工程师"
        data-companyid="c-1" data-companyname="某某科技" data-salary="20k-40k">
      <div class="position">
        <div class="p_top">
          <a href="/jobs/1001.html">Python 后端工程师</a>
        </div>
      </div>
    </li>
    <li data-positionid="1002" data-positionname="数据工程师"
        data-companyid="c-2" data-companyname="另一家公司" data-salary="25k-45k">
      <div class="position">
        <div class="p_top"><a href="/jobs/1002.html">数据工程师</a></div>
      </div>
    </li>
  </ul>
</div>
"""

LAGOU_DETAIL = """
<div class="position-content">
  <div class="job_name" title="Python 后端工程师">Python 后端工程师</div>
  <div class="company">平台研发部</div>
  <p class="publish_time">2026-01-01 10:00</p>
  <div id="job_detail">
    <div class="job_bt"><div>负责服务端开发</div><div>参与架构设计</div></div>
  </div>
</div>
"""

TENCENT_LIST = """
<div id="position">
  <div>
    <table>
      <tr class="even">
        <td><a href="position_detail.php?id=1">后台开发工程师</a></td>
        <td>技术类</td><td>2</td><td>深圳</td><td>2026-01-01</td>
      </tr>
      <tr class="odd">
        <td><a href="position_detail.php?id=2">产品经理</a></td>
        <td>产品类</td><td>1</td><td>北京</td><td>2026-01-02</td>
      </tr>
    </table>
  </div>
</div>
"""

TENCENT_DETAIL = """
<div id="sharetitle">后台开发工程师</div>
<div id="position_detail">
  <div>
    <table>
      <tr><td>岗位信息</td></tr>
      <tr><td>工作地点</td></tr>
      <tr><td><ul><li>负责后台服务开发</li><li>负责性能优化</li></ul></td></tr>
      <tr><td><ul><li>熟悉 Python</li><li>熟悉 MySQL</li></ul></td></tr>
    </table>
  </div>
</div>
"""


def test_parse_lagou_list():
    jobs = parse_lagou_list(LAGOU_LIST, base="https://www.lagou.com")
    assert len(jobs) == 2
    assert jobs[0] == {
        "job_id": "1001",
        "title": "Python 后端工程师",
        "company": "某某科技",
        "company_id": "c-1",
        "salary": "20k-40k",
        "url": "https://www.lagou.com/jobs/1001.html",
    }


def test_parse_lagou_list_empty():
    assert parse_lagou_list("<html></html>") == []


def test_parse_lagou_detail():
    detail = parse_lagou_detail(LAGOU_DETAIL)
    assert detail["title"] == "Python 后端工程师"
    assert detail["department"] == "平台研发部"
    assert "负责服务端开发" in detail["description"]


def test_parse_tencent_list():
    jobs = parse_tencent_list(TENCENT_LIST, base="http://hr.tencent.com")
    assert len(jobs) == 2
    assert jobs[1] == {
        "job_id": "2",
        "title": "产品经理",
        "url": "http://hr.tencent.com/position_detail.php?id=2",
        "job_type": "产品类",
        "headcount": "1",
        "location": "北京",
        "posted_at": "2026-01-02",
    }


def test_parse_tencent_detail():
    detail = parse_tencent_detail(TENCENT_DETAIL)
    assert detail["title"] == "后台开发工程师"
    assert detail["responsibilities"] == "负责后台服务开发 负责性能优化"
    assert detail["requirements"] == "熟悉 Python 熟悉 MySQL"


TENCENT_DETAIL_LABELED = """
<div id="sharetitle">后台开发工程师</div>
<div id="position_detail">
  <div>
    <table>
      <tr><td>工作职责</td><td><ul><li>负责后台服务开发</li></ul></td></tr>
      <tr><td>任职要求</td><td><ul><li>熟悉 Python</li></ul></td></tr>
    </table>
  </div>
</div>
"""


def test_parse_tencent_detail_prefers_labels():
    detail = parse_tencent_detail(TENCENT_DETAIL_LABELED)
    assert detail["responsibilities"] == "负责后台服务开发"
    assert detail["requirements"] == "熟悉 Python"
