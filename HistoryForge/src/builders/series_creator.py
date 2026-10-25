import json
from pathlib import Path

from src.models.series_model import SeriesModel
from historyforge.slugs import slugify
from historyforge.storage import guarded


class SeriesCreator:

    def __init__(self, project_root: str):

        self.project_root = Path(project_root).absolute()

    def create_series(self, config: dict):

        title = config["title"]

        slug = slugify(title)

        series_folder = (
            self.project_root
            / "Series"
            / slug
        )
        guarded(self.project_root, series_folder)

        folders = [
            "Research",
            "Seasons",
            "Assets",
            "Output",
            "Sources"
        ]

        series_folder.mkdir(
            parents=True,
            exist_ok=True
        )

        for folder in folders:
            guarded(self.project_root, series_folder / folder)
            (
                series_folder / folder
            ).mkdir(
                exist_ok=True
            )

        series = SeriesModel(

            title=title,

            slug=slug,

            language=config.get(
                "language",
                "Hindi"
            ),

            subtitle_language=config.get(
                "subtitle_language",
                "English"
            )

        )

        bible_path = (
            series_folder /
            "Series_Bible.json"
        )
        guarded(self.project_root, bible_path)
        if bible_path.exists():
            series = SeriesModel(**json.loads(bible_path.read_text(encoding='utf-8')))
            return {'success': True, 'series_folder': str(series_folder),
                    'series_bible': str(bible_path), 'series': series}

        with open(
            bible_path,
            "x",
            encoding="utf-8"
        ) as file:

            json.dump(
                series.to_dict(),
                file,
                indent=4,
                ensure_ascii=False
            )

        return {
            "success": True,
            "series_folder": str(series_folder),
            "series_bible": str(bible_path),
            "series": series
        }
