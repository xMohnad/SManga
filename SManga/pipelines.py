# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import TYPE_CHECKING, Any

from SManga.core.models import LastChapter
from SManga.items import SMangaItem

if TYPE_CHECKING:
    from scrapy import Item
    from scrapy.crawler import Crawler

    from SManga.core.scraper import SManga
    from SManga.items import ChapterItem, MangaDetails


class SMangaPipeline:
    smanga: SManga

    def __init__(self) -> None:
        self.details: MangaDetails
        self.chapters: list[ChapterItem] = []

    @classmethod
    def from_crawler(cls, crawler: "Crawler"):
        pipeline = cls()
        if crawler.spider and hasattr(crawler.spider, "smanga"):
            pipeline.smanga = crawler.spider.smanga  # pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]
        return pipeline

    async def open_spider(self) -> None:
        self.dest_path = self.smanga.dest_path
        self.file_name = self.smanga.file_name
        self.overwrite = self.smanga.overwrite

    def load_data(self) -> SMangaItem | None:
        if not self.overwrite and self.file_name and self.dest_path:
            file_path = self.dest_path / self.file_name
            if file_path.exists():
                try:
                    with file_path.open() as file:
                        return json.load(file)
                except (json.JSONDecodeError, IOError) as e:
                    print(f"Error loading JSON file: {e}")
        return None

    async def process_item(self, item: Item) -> Any:
        if details := item.get("details"):
            self.details = details
            if not self.file_name:
                self.file_name = self.generate_file_name(details)
        if chapters := item.get("chapters"):
            self.chapters.append(chapters)

        return item

    def generate_file_name(self, details: MangaDetails) -> Path:
        manganame = details.get("title", "unknown")
        sanitized_name = re.sub(r'[<>:"/\\|?*]', "_", manganame.replace(" ", "-"))
        return Path(f"{sanitized_name.lower()}.json")

    async def close_spider(self) -> None:
        if self.file_name and self.dest_path:
            if not self.overwrite:
                if data := self.load_data():
                    self.chapters.extend(data.get("chapters", []))
                    if not self.details:
                        self.details = data.get("details", {})

            self.chapters = self.clean_and_sort_chapters(self.chapters)
            file_path = self.dest_path / self.file_name
            self.save_data_to_file(file_path)

            self.last_chapter = LastChapter(
                site=self.details["source"],
                name=self.details["title"],
                last_chapter=self.chapters[-1]["document_location"],
                file_name=str(self.file_name),
            )
            self.scraped_file_path = self.dest_path / self.file_name
            self.smanga.json_feed = self

    def save_data_to_file(self, file_path: Path) -> None:
        try:
            result = {
                "details": dict(self.details),
                "chapters": [dict(ch) for ch in self.chapters],
            }
            with file_path.open("w", encoding="utf8") as file:
                json.dump(result, file, ensure_ascii=False, indent=4)
        except IOError as e:
            print(f"Error saving JSON file: {e}")

    def clean_and_sort_chapters(self, chapters: list[ChapterItem]) -> list[ChapterItem]:
        unique_chapters = {chapter["title"]: chapter for chapter in chapters if "title" in chapter}.values()

        def extract_chapter_number(chapter: ChapterItem) -> int | float:
            title = chapter["title"]
            match = re.search(r"\d+", title)
            return int(match.group(0)) if match else float("inf")

        return sorted(unique_chapters, key=extract_chapter_number)
