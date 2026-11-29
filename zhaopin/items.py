"""招聘岗位数据模型：两个站点共用一套字段。"""

import scrapy


class JobItem(scrapy.Item):
    source = scrapy.Field()  # lagou / tencent
    job_id = scrapy.Field()
    title = scrapy.Field()
    company = scrapy.Field()
    company_id = scrapy.Field()
    location = scrapy.Field()
    salary = scrapy.Field()
    job_type = scrapy.Field()
    headcount = scrapy.Field()
    posted_at = scrapy.Field()
    url = scrapy.Field()
    department = scrapy.Field()
    responsibilities = scrapy.Field()
    requirements = scrapy.Field()
    description = scrapy.Field()
