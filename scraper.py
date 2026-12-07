import re
from datetime import date
import scrapy
from scrapy.crawler import CrawlerProcess

class SbiCardFaqSpider(scrapy.Spider):
    name="sbi_card_faq"
    start_urls =[ "https://www.sbicard.com/en/faq/lost-stolen-reissue-replace-cards.page" 
                 , "https://www.sbicard.com/en/faq/reissue-replacement-of-cards.page",
    "https://www.sbicard.com/en/faq/online-application.page"]

    custom_settings={
        "ROBOTSTXT_OBEY": True,"DOWNLOAD_DELAY": 1, "CONCURRENT_REQUESTS_PER_DOMAIN": 1,"FEED_EXPORT_ENCODING": "utf-8"}

    def parse(self, response):
        # find the <li class="question"> elements containing questions
        question_items=response.css("li.question")

        self.logger.info("Found %s question elements", len(question_items))

        for index, item in enumerate(question_items, start=1):
            question = " ".join(text.strip() for text in item.xpath(".//h2//text()").getall()if text.strip())

            #  answer is in the next sibling <li>
            answer_parts = item.xpath(
                "./following-sibling::li[1]"
                "//*[@itemprop='text']//text()"
            ).getall()

            answer=" ".join( text.strip() for text in answer_parts if text.strip())

            # remove Q1., Q2., etc. from the beginning of the questions
            question=re.sub(r"^Q\s*\d+\s*\.\s*", "", question).strip()

            if not question or not answer:
                self.logger.warning("Skipping item %s: missing question or answer", index)
                continue

            yield {
                 "id": f"{response.url}#faq-{index}",
                "question": question,
                "answer": answer,
                "source": response.url,
                "collected_on": date.today().isoformat(),
            }

# to save output - python scraper.py -O scraped_faqs.json

if __name__ == "__main__":
    process = CrawlerProcess(
        settings={
            "FEEDS": {
                "scraped_faqs.json": {
                    "format": "json",
                    "overwrite": True,
                }
            }
        }
    )

    process.crawl(SbiCardFaqSpider)
    process.start()