from __future__ import annotations

from dataclasses import Field, asdict, dataclass, fields
from typing import Any, override


@dataclass
class LastChapter:
    site: str
    name: str
    last_chapter: str
    file_name: str

    @property
    def asdict(self):
        def filter_fields(field_list: tuple[Field[object], ...]):
            return {f.name: getattr(self, f.name) for f in field_list if not f.metadata.get("exclude", False)}

        return asdict(self, dict_factory=lambda _: filter_fields(fields(self)))

    @override
    def __eq__(self, other: Any) -> bool:
        if isinstance(other, dict):
            return self.site == other.get("site") and self.name == other.get("name")  # pyright: ignore[reportUnknownVariableType, reportUnknownMemberType]
        elif isinstance(other, self.__class__):
            return self.site == other.site and self.name == other.name

        return False
