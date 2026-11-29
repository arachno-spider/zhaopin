"""解析层：纯函数，便于单测；选择器来自 2017–2019 年的页面结构，改版后需要更新。"""

from __future__ import annotations

from urllib.parse import parse_qs, urljoin, urlparse

from bs4 import BeautifulSoup

LAGOU_BASE = "https://www.lagou.com"
TENCENT_BASE = "https://hr.tencent.com"


def _soup(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "lxml")


def _text(node) -> str:
    return node.get_text(" ", strip=True) if node is not None else ""


def _attr(node, name: str) -> str:
    return (node.get(name) or "").strip() if node is not None else ""


def _join_items(rows, index: int) -> str:
    if index >= len(rows):
        return ""
    return " ".join(_text(li) for li in rows[index].select("ul li"))


def parse_lagou_list(html: str, base: str = LAGOU_BASE) -> list[dict]:
    soup = _soup(html)
    jobs: list[dict] = []
    for li in soup.select("div.s_position_list ul.item_con_list > li"):
        top = li.select_one("div.position div.p_top a")
        href = _attr(top, "href")
        jobs.append(
            {
                "job_id": _attr(li, "data-positionid"),
                "title": _attr(li, "data-positionname") or _text(top),
                "company": _attr(li, "data-companyname"),
                "company_id": _attr(li, "data-companyid"),
                "salary": _attr(li, "data-salary"),
                "url": urljoin(base, href) if href else None,
            }
        )
    return jobs


def parse_lagou_detail(html: str) -> dict:
    soup = _soup(html)
    if soup.select_one("div.position-content") is None:
        return {}
    name = soup.select_one("div.job_name")
    return {
        "title": _attr(name, "title") or _text(name),
        "department": _text(soup.select_one("div.position-content div.company")),
        "posted_at": _text(soup.select_one("p.publish_time")),
        "description": " ".join(_text(div) for div in soup.select("#job_detail .job_bt div")),
    }


def parse_tencent_list(html: str, base: str = TENCENT_BASE) -> list[dict]:
    soup = _soup(html)
    jobs: list[dict] = []
    for tr in soup.select("#position table tr.even, #position table tr.odd"):
        tds = tr.find_all("td")
        if len(tds) < 5:
            continue
        link = tds[0].find("a")
        href = _attr(link, "href")
        job_id = parse_qs(urlparse(href).query).get("id", [""])[0] if href else ""
        jobs.append(
            {
                "job_id": job_id,
                "title": _text(link),
                "url": urljoin(base, href) if href else None,
                "job_type": _text(tds[1]),
                "headcount": _text(tds[2]),
                "location": _text(tds[3]),
                "posted_at": _text(tds[4]),
            }
        )
    return jobs


def _labeled_value(rows, labels: tuple[str, ...], fallback_index: int) -> str:
    """优先按“工作职责/任职要求”标签取，旧页面没有标签时退回固定行号。"""
    for row in rows:
        cells = row.find_all("td")
        if len(cells) < 2:
            continue
        label = _text(cells[0])
        if any(item in label for item in labels):
            items = cells[1].select("ul li")
            return " ".join(_text(li) for li in items) if items else _text(cells[1])
    return _join_items(rows, fallback_index)


def parse_tencent_detail(html: str) -> dict:
    soup = _soup(html)
    table = soup.select_one("#position_detail div table")
    if table is None:
        return {}
    rows = table.find_all("tr")
    return {
        "title": _text(soup.select_one("#sharetitle")),
        "responsibilities": _labeled_value(
            rows, ("工作职责", "岗位职责", "职位职责", "Responsibility"), 2
        ),
        "requirements": _labeled_value(
            rows, ("任职要求", "岗位要求", "职位要求", "Requirement"), 3
        ),
    }
