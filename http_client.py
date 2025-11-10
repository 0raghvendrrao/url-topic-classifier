import time
from urllib.parse import urlparse

import requests

from logger_utils import setup_logger

DEFAULT_MAX_CONTENT_LENGTH = 5000000


class HTTPClient:
    def __init__(
        self,
        timeout: int = 10,
        max_content_length: int = DEFAULT_MAX_CONTENT_LENGTH,
        max_retries: int = 3,
    ):
        self.timeout = timeout
        self.max_content_length = max_content_length
        self.max_retries = max_retries
        self.logger = setup_logger(__name__)

    def fetch_url(self, url: str) -> str:
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            raise ValueError(f"Invalid URL: {url}")

        for attempt in range(self.max_retries + 1):
            try:
                response = requests.get(url, timeout=self.timeout)
                response.raise_for_status()

                if len(response.content) > self.max_content_length:
                    raise ValueError(
                        f"Content too large: {len(response.content)} bytes (max: {self.max_content_length})"
                    )

                return response.text

            except requests.exceptions.HTTPError as e:
                if e.response and 400 <= e.response.status_code < 500:
                    raise
                if attempt < self.max_retries:
                    time.sleep(1)
                else:
                    raise

            except (
                requests.exceptions.ConnectionError,
                requests.exceptions.Timeout,
                requests.exceptions.ConnectTimeout,
                requests.exceptions.ReadTimeout,
            ):
                if attempt < self.max_retries:
                    time.sleep(1)
                else:
                    raise
