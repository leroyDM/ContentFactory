from dataclasses import dataclass, field, asdict
from datetime import datetime


@dataclass
class SeriesModel:

    title: str
    slug: str

    language: str = "Hindi"

    subtitle_language: str = "English"

    genre: str = "Historical Documentary"

    status: str = "Planning"

    created_on: str = field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )

    updated_on: str = field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )

    timeline: dict = field(
        default_factory=dict
    )

    characters: list = field(
        default_factory=list
    )

    locations: list = field(
        default_factory=list
    )

    kingdoms: list = field(
        default_factory=list
    )

    historical_sources: list = field(
        default_factory=list
    )

    seasons: list = field(
        default_factory=list
    )

    def to_dict(self):

        return asdict(self)