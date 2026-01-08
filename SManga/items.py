# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class MangaDetails(scrapy.Item):
    source: scrapy.Field = scrapy.Field()
    title: scrapy.Field = scrapy.Field()
    cover: scrapy.Field = scrapy.Field()
    description: scrapy.Field = scrapy.Field()
    genres: scrapy.Field = scrapy.Field()
    author: scrapy.Field = scrapy.Field()
    artist: scrapy.Field = scrapy.Field()


class ChapterItem(scrapy.Item):
    title: scrapy.Field = scrapy.Field()
    images: scrapy.Field = scrapy.Field()
    document_location: scrapy.Field = scrapy.Field()


class SMangaItem(scrapy.Item):
    details: scrapy.Field = scrapy.Field()
    chapters: scrapy.Field = scrapy.Field()
