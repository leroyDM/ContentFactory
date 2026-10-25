"""
Module:
    Research Manager

Purpose:
    Manage the research workflow for a documentary series.

Input:
    Series_Bible.json

Output:
    Research Package (Future Sprint)

Dependencies:
    SeriesModel
"""

import json
from pathlib import Path
from historyforge.slugs import slugify
from historyforge.storage import guarded


class ResearchManager:

    def __init__(self, project_root: str):

        self.project_root = Path(project_root).absolute()

    def load_series(self, slug: str):
        slug = slugify(slug)

        bible_path = (
            self.project_root /
            "Series" /
            slug /
            "Series_Bible.json"
        )

        guarded(self.project_root, bible_path)
        if not bible_path.exists():

            raise FileNotFoundError(

                f"Series Bible not found:\n{bible_path}"

            )

        with open(

            bible_path,

            "r",

            encoding="utf-8"

        ) as file:

            return json.load(file)

    def show_summary(self, slug: str):

        series = self.load_series(slug)

        print("\n===============================")
        print(" HISTORY SERIES")
        print("===============================\n")

        print(f"Title      : {series['title']}")
        print(f"Language   : {series['language']}")
        print(f"Genre      : {series['genre']}")
        print(f"Status     : {series['status']}")

        print("\nTimeline")

        print(series["timeline"])

        print("\nCharacters")

        print(len(series["characters"]))

        print("\nKingdoms")

        print(len(series["kingdoms"]))

        print("\nSeasons")

        print(len(series["seasons"]))

        return series
