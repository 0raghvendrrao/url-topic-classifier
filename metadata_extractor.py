from bs4 import BeautifulSoup

from logger_utils import setup_logger
from text_cleaner import TextCleaner

# Reference: https://seranking.com/blog/html-tags-in-seo/


class MetadataExtractor:
    def __init__(self, text_cleaner: TextCleaner = None):
        self.text_cleaner = text_cleaner or TextCleaner()
        self.logger = setup_logger(__name__)

    def extract_metadata_keywords(self, soup: BeautifulSoup) -> list[str]:
        keywords = []

        # title tag
        title = soup.find("title")
        if title:
            title_text = title.get_text()
            if title_text:
                keywords.append(title_text)
                keywords.extend(title_text.split())

        # meta tags
        meta_keywords = soup.find("meta", attrs={"name": "keywords"})
        if meta_keywords and meta_keywords.get("content"):
            keywords.extend(meta_keywords.get("content").split(","))

        meta_desc = soup.find("meta", attrs={"name": "description"})
        if meta_desc and meta_desc.get("content"):
            keywords.append(meta_desc.get("content"))

        # headings
        for level in range(1, 7):
            for heading in soup.find_all(f"h{level}"):
                if heading:
                    heading_text = heading.get_text()
                    if heading_text:
                        keywords.append(heading_text)
                        if level <= 2:
                            keywords.extend(heading_text.split())

        # clean up
        cleaned = []
        for kw in keywords:
            if kw:
                cleaned_text = self.text_cleaner.clean_text(kw)
                if cleaned_text:
                    cleaned.append(cleaned_text)

        return cleaned
