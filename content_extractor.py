import html
import re

from bs4 import BeautifulSoup

from logger_utils import setup_logger

# Reference: https://seranking.com/blog/html-tags-in-seo/


class ContentExtractor:
    NOISE_SELECTORS = ["script", "style", "meta", "noscript", "iframe", "link"]

    def __init__(self):
        self.logger = setup_logger(__name__)

    def parse_html(self, html_content: str) -> BeautifulSoup:
        return BeautifulSoup(html_content, "html5lib")

    def remove_noise(self, soup: BeautifulSoup) -> BeautifulSoup:
        for selector in self.NOISE_SELECTORS:
            for elem in soup.find_all(selector):
                elem.decompose()

        return soup

    def extract_main_content(self, soup: BeautifulSoup) -> str:
        text_parts = []

        # try main, article, section first
        priority_tags = [(["main"], 100, True), (["article"], 100, True), (["section"], 100, True)]
        for tags, min_len, stop_first in priority_tags:
            if text_parts and stop_first:
                break
            for elem in soup.find_all(tags):
                text = self._extract_text_from_element(elem)
                if len(text.strip()) > min_len:
                    text_parts.append(text)
                    if stop_first:
                        break
            if text_parts and stop_first:
                break

        # tables and lists
        for tags in [["table"], ["ul", "ol"]]:
            for elem in soup.find_all(tags):
                text = self._extract_text_from_element(elem)
                if len(text.strip()) > 50:
                    text_parts.append(text)

        # image alt text
        for img in soup.find_all("img"):
            alt = img.get("alt", "")
            if alt and len(alt.strip()) > 3:
                text_parts.append(alt)

        # fallback to body
        if not text_parts:
            body = soup.find("body")
            if body:
                body_copy = BeautifulSoup(str(body), "html5lib")
                for tag in ["nav", "header", "footer", "aside"]:
                    for elem in body_copy.find_all(tag):
                        elem.decompose()
                text = self._extract_text_from_element(body_copy)
                if text:
                    text_parts.append(text)

        return " ".join(text_parts)

    def _extract_text_from_element(self, element) -> str:
        if not element:
            return ""
        text = element.get_text(separator=" ", strip=True)
        text = html.unescape(text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()
