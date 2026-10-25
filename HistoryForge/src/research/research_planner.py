"""
HistoryForge Research Planner

This module defines the research tasks required
for each documentary episode.

Each task contains enough information for the
Research Generator to create an individual
research document.
"""


class ResearchPlanner:

    def build_plan(self):

        return [

            {
                "id": 1,
                "filename": "01_Political_Background.md",
                "prompt": "political_background.md",
                "title": "Political Background",
                "objective": (
                    "Research the political landscape of India before the birth "
                    "of Shivaji Maharaj. Include major kingdoms, rulers, alliances, "
                    "conflicts and the balance of power."
                )
            },

            {
                "id": 2,
                "filename": "02_Geography.md",
                "prompt": "geography.md",
                "title": "Geography",
                "objective": (
                    "Research the geography of the Indian subcontinent including "
                    "mountains, rivers, forts, trade routes, coastal regions and "
                    "strategic locations."
                )
            },

            {
                "id": 3,
                "filename": "03_Culture.md",
                "prompt": "culture.md",
                "title": "Culture",
                "objective": (
                    "Research religion, traditions, festivals, language, society, "
                    "education, literature and everyday life."
                )
            },

            {
                "id": 4,
                "filename": "04_Economy.md",
                "prompt": "economy.md",
                "title": "Economy",
                "objective": (
                    "Research agriculture, taxation, trade, ports, commerce, "
                    "currency and important economic centers."
                )
            },

            {
                "id": 5,
                "filename": "05_Military.md",
                "prompt": "military.md",
                "title": "Military",
                "objective": (
                    "Research armies, weapons, cavalry, navy, forts, military "
                    "strategy and important battles before Shivaji."
                )
            },

            {
                "id": 6,
                "filename": "06_Timeline.md",
                "prompt": "timeline.md",
                "title": "Timeline",
                "objective": (
                    "Create a chronological timeline of major historical events "
                    "leading up to the birth of Shivaji Maharaj."
                )
            },

            {
                "id": 7,
                "filename": "07_Primary_Sources.md",
                "prompt": "primary_sources.md",
                "title": "Primary Sources",
                "objective": (
                    "List trusted books, inscriptions, historians, manuscripts "
                    "and primary historical references relevant to this episode."
                )
            }

        ]