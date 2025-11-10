import re

from logger_utils import setup_logger


class TextCleaner:
    def __init__(self):
        self.logger = setup_logger(__name__)

    def clean_text(self, text: str) -> str:
        text = re.sub(r"http\S+|www\.\S+", "", text)
        text = re.sub(r"\S+@\S+", "", text)
        text = re.sub(r"[^\w\s\.\-,]", " ", text)
        text = re.sub(r"\s+", " ", text)
        text = text.lower()
        return text.strip()
