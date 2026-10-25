"""
HistoryForge

Main Entry Point
"""

from src.builders.series_creator import SeriesCreator
from src.research_prompt_builder import ResearchPromptBuilder


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

SERIES_NAME = "Maratha Empire"

LANGUAGE = "Hindi"

SUBTITLE_LANGUAGE = "English"


# ==========================================
# MAIN
# ==========================================

def main():

    print("=" * 60)
    print("               HISTORYFORGE")
    print("=" * 60)
    print()

    creator = SeriesCreator(
        r"G:\ContentFactory\HistoryForge"
    )

    result = creator.create_series({

        "title": SERIES_NAME,

        "language": LANGUAGE,

        "subtitle_language": SUBTITLE_LANGUAGE

    })

    print("✓ Series Created Successfully")
    print(result["series_folder"])
    print()


if __name__ == "__main__":
    main()