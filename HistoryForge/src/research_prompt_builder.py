"""
Research Prompt Builder

Generates and saves the research prompt for an episode.
"""

from pathlib import Path
from historyforge.slugs import slugify
from historyforge.storage import guarded


class ResearchPromptBuilder:

    def __init__(self, project_root: str):

        self.project_root = Path(project_root).absolute()

    def build(
        self,
        series_name: str,
        episode_number: int,
        episode_title: str
    ):

        slug = slugify(series_name)
        if type(episode_number) is not int or not 1 <= episode_number <= 9999:
            raise ValueError('Episode number must be 1–9999.')
        if not isinstance(episode_title,str) or not episode_title.strip():
            raise ValueError('Episode title is required.')

        episode_folder = (
            self.project_root
            / "Series"
            / slug
            / "Research"
            / f"Episode_{episode_number:02d}"
        )

        guarded(self.project_root, episode_folder)
        episode_folder.mkdir(
            parents=True,
            exist_ok=True
        )

        prompt = f"""
# Documentary Research Request

You are an expert historian and documentary researcher.

Prepare research for the following documentary.

Series:
{series_name}

Episode:
{episode_number}

Episode Title:
{episode_title}

## Requirements

Use only trusted historical sources.

Preferred sources:

- Academic Books
- University Publications
- Government Archives
- Museum Publications
- Primary Historical Sources

Separate the research into:

1. Established Facts

2. Disputed Claims

3. Legends / Folklore

Also include:

- Historical Timeline

- Political Background

- Geographical Background

- Cultural Background

- Important Characters

- Important Kingdoms

- Battles

- References

Return the result in Markdown.

Never invent facts.

If evidence is weak,
clearly mention it.
"""

        prompt_path = (
            episode_folder /
            "Research_Prompt.md"
        )

        guarded(self.project_root, prompt_path)
        if prompt_path.exists():
            if prompt_path.read_text(encoding='utf-8') != prompt.strip():
                raise FileExistsError('A different research prompt already exists; use a new episode.')
            return {'prompt_file':str(prompt_path),'research_folder':str(episode_folder)}
        with open(
            prompt_path,
            "x",
            encoding="utf-8"
        ) as file:

            file.write(
                prompt.strip()
            )

        return {
            "prompt_file": str(prompt_path),
            "research_folder": str(episode_folder)
        }
