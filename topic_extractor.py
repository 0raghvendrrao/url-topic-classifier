from typing import Optional
from urllib.parse import parse_qs, urlparse

from content_extractor import ContentExtractor
from http_client import DEFAULT_MAX_CONTENT_LENGTH, HTTPClient
from logger_utils import setup_logger
from metadata_extractor import MetadataExtractor
from text_cleaner import TextCleaner
from topic_identifier import TopicIdentifier


class TopicExtractor:
    def __init__(
        self,
        timeout: int = 10,
        max_content_length: int = DEFAULT_MAX_CONTENT_LENGTH,
        http_client: Optional[HTTPClient] = None,
        content_extractor: Optional[ContentExtractor] = None,
        text_cleaner: Optional[TextCleaner] = None,
        metadata_extractor: Optional[MetadataExtractor] = None,
        topic_identifier: Optional[TopicIdentifier] = None,
    ):
        self.http_client = http_client or HTTPClient(
            timeout=timeout, max_content_length=max_content_length
        )
        self.text_cleaner = text_cleaner or TextCleaner()
        self.content_extractor = content_extractor or ContentExtractor()
        self.metadata_extractor = metadata_extractor or MetadataExtractor(
            text_cleaner=self.text_cleaner
        )
        self.topic_identifier = topic_identifier or TopicIdentifier(text_cleaner=self.text_cleaner)
        self.logger = setup_logger(__name__)

    def extract_topics(self, url: str, num_topics: int = 10) -> list[str]:
        html_content = self.http_client.fetch_url(url)
        soup = self.content_extractor.parse_html(html_content)

        # get metadata before removing noise
        metadata_keywords = self.metadata_extractor.extract_metadata_keywords(soup)
        url_topics = self._extract_topics_from_url(url)

        soup = self.content_extractor.remove_noise(soup)
        main_content = self.content_extractor.extract_main_content(soup)
        cleaned_content = self.text_cleaner.clean_text(main_content)

        url_text = " ".join(url_topics) if url_topics else ""
        all_text = " ".join(metadata_keywords) + " " + url_text + " " + cleaned_content
        all_metadata = metadata_keywords + url_topics if url_topics else metadata_keywords

        topics = self.topic_identifier.identify_topics(
            all_text, cleaned_content, num_topics, metadata_keywords=all_metadata, url_topics=url_topics
        )

        if not topics:
            self.logger.warning(f"No topics found for {url}")

        return topics

    def _extract_topics_from_url(self, url: str) -> list[str]:
        parsed = urlparse(url)
        topics = []
        # I have added this list based on my observation of the url patterns in the given examples.
        skip = {"dp", "ref", "sr", "s", "ie", "qid", "keywords", "www", "com", "http", "https"}

        # path segments
        # There can be other separators as well like . and , etc.
        segments = parsed.path.replace("/", " ").replace("-", " ").replace("_", " ").split()
        for seg in segments:
            if seg.lower() in skip:
                continue
            if len(seg) > 3 and not seg.isdigit() and not (seg.isupper() and len(seg) >= 6):
                # filter alphanumeric with <3 letters
                if any(char.isdigit() for char in seg) and len([c for c in seg if c.isalpha()]) < 3:
                    continue
                cleaned = self.text_cleaner.clean_text(seg)
                if cleaned and len(cleaned) > 3:
                    topics.append(cleaned)

        # query params
        params = parse_qs(parsed.query)
        for param in ["keywords", "q", "search", "term", "query"]:
            if param in params:
                words = params[param][0].replace("+", " ").replace(",", " ").replace("-", " ").split()
                for word in words:
                    if word.lower() not in skip and len(word) > 3 and not word.isdigit():
                        # filter alphanumeric with <3 letters
                        if any(char.isdigit() for char in word) and len([c for c in word if c.isalpha()]) < 3:
                            continue
                        cleaned = self.text_cleaner.clean_text(word)
                        if cleaned and len(cleaned) > 3:
                            topics.append(cleaned)

        return list(dict.fromkeys(topics))
