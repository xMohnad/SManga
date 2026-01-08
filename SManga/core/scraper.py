from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import urlparse

from rich import print
from scrapy.crawler import CrawlerProcess
from scrapy.settings import Settings
from scrapy.spiderloader import SpiderLoader
from scrapy.utils.project import get_project_settings

from SManga.core.processor import LastChapterManager

if TYPE_CHECKING:
    from SManga.pipelines import SMangaPipeline
    from SManga.themes.base_spider import BaseSpider


# Helper Function
def change_dir():
    """Change the working directory to the project root."""
    project_root = Path(__file__).resolve().parent.parent
    sys.path.append(str(project_root))
    os.chdir(project_root)


class SManga:
    def __init__(
        self,
        url: str | None = None,
        dest_path: Path | None = None,
        file_name: Path | None = None,
        overwrite: bool = False,
        user_agent: str | None = None,
    ) -> None:
        """Initializes the SManga class with the given parameters."""
        self.url: str | None = url
        self.dest_path: Path = dest_path or Path.cwd()
        self.file_name: Path | None = file_name
        self.overwrite: bool = overwrite

        change_dir()
        # Prepare process settings and spider loader
        self.process_settings: Settings = self._prepare_settings(user_agent)
        self.spider_loader: SpiderLoader = SpiderLoader.from_settings(self.process_settings)
        self.list_spiders: list[str] = self.spider_loader.list()
        self.spider_name: str | None = None
        self.json_feed: SMangaPipeline

    def _is_valid_url(self, base_url: str) -> bool:
        """Checks if the provided URL starts with the given base URL."""

        if not self.url:
            return False
        return urlparse(self.url).netloc.endswith(urlparse(base_url).netloc)

    def _validate_spider(self, spider_name: str | None) -> str:
        """Validates the spider name and URL."""
        if not self.url:
            raise ValueError("Error: Missing argument 'URL'.")

        spider_name = spider_name or self.find_spider_by_base_url()
        if not spider_name:
            raise ValueError("The site is not yet supported.")

        if spider_name not in self.list_spiders:
            raise ValueError(f"Spider with name '{spider_name}' not found.")

        return spider_name

    # Settings Preparation
    def _prepare_settings(self, user_agent: str | None) -> Settings:
        """Prepares settings for the crawling process."""
        settings_dict = {**get_project_settings()}

        if user_agent:
            settings_dict["USER_AGENT"] = user_agent

        return Settings(settings_dict)

    # Spider Operations
    def print_spiders(self) -> None:
        """Prints the names of all available spiders."""
        print("[magenta]Available spiders: ")
        for spider_name in self.list_spiders:
            spider_cls: BaseSpider = self.spider_loader.load(spider_name)  # pyright: ignore
            print(f" - [cyan]{spider_name.capitalize():<15}[/] ")
            print(f"[green]{spider_cls.language.capitalize():<5}[/] ")
            print(spider_cls.base_url)

    def find_spider_by_base_url(self) -> str | None:
        """Finds a spider that matches the base URL of the provided URL."""
        for spider_name in self.list_spiders:
            spider_cls: BaseSpider = self.spider_loader.load(spider_name)  # pyright: ignore
            if self._is_valid_url(spider_cls.base_url):
                return spider_name
        return None

    def start(self, spider_name: str | None = None) -> None:
        """Starts the crawling process using the appropriate spider."""
        self.spider_name = self._validate_spider(spider_name)

        process = CrawlerProcess(self.process_settings)

        process.crawl(self.spider_name, url=self.url, smanga=self)
        process.start()

        if hasattr(self, "json_feed") and hasattr(self.json_feed, "last_chapter"):
            manager = LastChapterManager()
            manager.add_or_update_entry(self.json_feed.last_chapter)


# Example usage:
# smanga = SManga(url="https://3asq.org/manga/jujutsu-kaisen/256/")
# smanga.start()
