import logging
import random
import time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import config

logger = logging.getLogger(__name__)


class NSEHttpClient:
    def __init__(self):
        self.session = self._create_session()
        self.request_count = 0
        self._init_cookies()

    def _create_session(self) -> requests.Session:
        session = requests.Session()
        session.headers.update(config.HEADERS)

        retry_strategy = Retry(
            total=config.MAX_RETRIES,
            backoff_factor=config.BACKOFF_FACTOR,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        return session

    def _init_cookies(self) -> None:
        logger.info("Initializing NSE session cookies...")
        try:
            self.session.get(config.BASE_URL, timeout=config.REQUEST_TIMEOUT)
            time.sleep(1.0)
            self.session.get(config.INIT_COOKIE_URL, timeout=config.REQUEST_TIMEOUT)
            self.request_count = 0
        except requests.RequestException as exc:
            logger.warning("Cookie initialization encountered an error: %s", exc)

    def _sleep_jitter(self) -> None:
        delay = random.uniform(config.MIN_DELAY_SEC, config.MAX_DELAY_SEC)
        time.sleep(delay)

    def fetch_html(self, url: str) -> str:
        """Fetches HTML content with rate-limiting and automatic cookie refresh on 401/403."""
        if not url or not url.startswith("http"):
            raise ValueError(f"Invalid URL: {url}")

        if self.request_count >= config.COOKIE_REFRESH_INTERVAL:
            self._init_cookies()

        self._sleep_jitter()

        for attempt in range(1, 3):
            try:
                response = self.session.get(url, timeout=config.REQUEST_TIMEOUT)
                self.request_count += 1

                if response.status_code in (401, 403) and attempt == 1:
                    logger.warning("Access denied (%s). Refreshing NSE cookies and retrying...", response.status_code)
                    self._init_cookies()
                    self._sleep_jitter()
                    continue

                response.raise_for_status()
                response.encoding = response.apparent_encoding or "utf-8"
                return response.text

            except requests.RequestException as exc:
                if attempt == 2:
                    raise RuntimeError(f"Failed to fetch {url}: {exc}") from exc
                self._init_cookies()

        raise RuntimeError(f"Exhausted retries for {url}")
