import scrapy
from scrapy.selector import Selector
import re
from scrapy.exceptions import CloseSpider

class CovidSpider(scrapy.Spider):
    name = "covid2"
    allowed_domains = ["web.archive.org"]
    start_urls = ["https://web.archive.org/web/20210907023426/https://ncov.moh.gov.vn/vi/web/guest/dong-thoi-gian"]

    def parse(self, response):
        if response.status == 404:
            raise CloseSpider("Trang cuoi")
        items = response.xpath("//div[contains(@class, 'timeline-sec')]//div[contains(@class, 'timeline')]//div[contains(@class, 'timeline-detail')]")
        for item in items:
            time = item.xpath(".//div[contains(@class, 'timeline-head')]//h3/text()").get()
            
            data_count = item.xpath(".//div[contains(@class, 'timeline-content')]//p[2]/text()").get()
            data_cases = item.xpath(".//div[contains(@class, 'timeline-content')]//p[3]/text()").get()
            data_count = no_accent_vietnamese(data_count).strip()
            data_cases = no_accent_vietnamese(data_cases).strip()
            new_case = re.findall(r'VE ([0-9\\.]+) CA MAC', data_count)
            if len(new_case) > 0:
                new_case_count = new_case[0]
                matches = re.findall(r'([^\d,(]+)\((\d+)\)', data_cases)
                result_list = []
                for match in matches:
                    city = match[0].strip()
                    for word in ["tai", "va"]:
                        if word in city:
                            city = city.split(word)[1].strip()
                            
                    cases = int(match[1])
                    result_list.append({'city': city, 'case': cases})
                yield{
                    'time': time,
                    'new_case': new_case,
                    'city_case': result_list
                }
                
        next_link = response.xpath("//ul[contains(@class, 'lfr-pagination-buttons pager')]//li[2]//a/@href").get()
        yield response.follow(next_link)

def no_accent_vietnamese(s):
    s = re.sub(r'[àáạảãâầấậẩẫăằắặẳẵ]', 'a', s)
    s = re.sub(r'[ÀÁẠẢÃĂẰẮẶẲẴÂẦẤẬẨẪ]', 'A', s)
    s = re.sub(r'[èéẹẻẽêềếệểễ]', 'e', s)
    s = re.sub(r'[ÈÉẸẺẼÊỀẾỆỂỄ]', 'E', s)
    s = re.sub(r'[òóọỏõôồốộổỗơờớợởỡ]', 'o', s)
    s = re.sub(r'[ÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠ]', 'O', s)
    s = re.sub(r'[ìíịỉĩ]', 'i', s)
    s = re.sub(r'[ÌÍỊỈĨ]', 'I', s)
    s = re.sub(r'[ùúụủũưừứựửữ]', 'u', s)
    s = re.sub(r'[ƯỪỨỰỬỮÙÚỤỦŨ]', 'U', s)
    s = re.sub(r'[ỳýỵỷỹ]', 'y', s)
    s = re.sub(r'[ỲÝỴỶỸ]', 'Y', s)
    s = re.sub(r'[Đ]', 'D', s)
    s = re.sub(r'[đ]', 'd', s)

    marks_list = [u'\u0300', u'\u0301', u'\u0302', u'\u0303', u'\u0306',u'\u0309', u'\u0323']

    for mark in marks_list:
        s = s.replace(mark, '')

    return s