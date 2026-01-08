from typing import override

from scrapy.http.response import Response

from SManga.themes.base_spider import BaseSpider


class Madara(BaseSpider):
    name: str = ""
    base_url: str = ""
    language: str = ""

    next_page_selector: str = ".select-pagination .nav-next a:not(.back)::attr(href)"
    home_selector: str = "#chapter-heading > a.back::attr(href), ol.breadcrumb li:nth-child(3) > a::attr(href)"
    title_selector: str = ".c-breadcrumb .active::text"

    chapter_selector: str = "div.page-break img, li.blocks-gallery-item img, .reading-content .text-left:not(:has(.blocks-gallery-item)) img"
    chapter_protector_selector: str = "#chapter-protector-data"

    # Manga Details Selector
    selector_manganame: str = "div.post-title h3, div.post-title h1, #manga-title > h1"
    selector_cover: str = "div.summary_image img"
    selector_genre: str = "div.genres-content a::text"
    selector_tag: str = "div.tags-content::text"
    selector_author: str = "div.author-content > a::text"
    selector_artist: str = "div.artist-content > a::text"
    selector_description: str = (
        "div.description-summary div.summary__content, "
        "div.summary_content div.post-content_item > h5 + div, "
        "div.summary_content div.manga-excerpt, div.manga-summary"
    )

    @override
    def extract_next_page_url(self, response: Response) -> str | None:
        return response.css(self.next_page_selector).get(default="").strip()

    @override
    def extract_home_url(self, response: Response) -> str | None:
        return response.css(self.home_selector).get()

    @override
    def extract_title(self, response: Response) -> str:
        return response.css(self.title_selector).get(default="").strip()

    # Extract chapter images
    @override
    def parse_chapter_image(self, response: Response) -> list[str]:
        images = self.get_images_from_page(response)
        return images

    def get_images_from_page(self, response: Response) -> list[str]:
        images = response.css(self.chapter_selector)
        return (
            [self.image_from_element(img).strip() for img in images] if images else []  # pyright: ignore[reportArgumentType, reportOptionalMemberAccess]
        )

    # Extract manga details

    @override
    def extract_manga_name(self, response: Response) -> str:
        return response.css(self.selector_manganame).xpath(".//text()").get(default="UnknownManga").strip()

    @override
    def extract_cover(self, response: Response) -> str | None:
        cover_element = response.css(self.selector_cover)
        return self.image_from_element(cover_element) if cover_element else None

    @override
    def extract_description(self, response: Response) -> str | None:
        element = response.css(self.selector_description)
        if element.css("p::text").getall():
            description = "\n\n".join(
                p.get().replace("<br>", "\n").strip()
                for p in element.css("p::text")  # pyright: ignore[reportAny]
            )
        else:
            description = element.xpath(".//text()").get(default="").strip()

        return description if description else None

    @override
    def extract_genres(self, response: Response) -> list[str]:
        genres = [
            *response.css(self.selector_genre).getall(),
            response.css(self.selector_tag).get(),
        ]
        return [genre.strip() for genre in genres if genre and genre.strip()]

    @override
    def extract_author(self, response: Response) -> str | None:
        author = response.css(self.selector_author).get()
        return author.strip() if author else None

    @override
    def extract_artist(self, response: Response) -> str | None:
        artist = response.css(self.selector_artist).get()
        return artist.strip() if artist else None
