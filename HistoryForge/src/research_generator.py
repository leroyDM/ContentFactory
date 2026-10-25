"""
Research Generator

Builds research prompts and generates
research documents using the configured LLM.
"""

from pathlib import Path
from importlib.resources import files
from historyforge.storage import guarded

from src.llm_client import LLMClient
from src.research.research_planner import ResearchPlanner


class ResearchGenerator:
    def __init__(self, client=None):
        self.client = client or LLMClient()

    def build_prompt(
    self,
    prompt_file: str,
    task: dict,) -> str:
        

        sections = []

        # --------------------------------------------------
        # Base Prompt
        # --------------------------------------------------
        base_prompt = (
            files('Prompts.Research')
            / "base_research_prompt.md"
        )

        if base_prompt.is_file():
            sections.append(base_prompt.read_text(encoding="utf-8"))

        # --------------------------------------------------
        # Task Prompt
        # --------------------------------------------------
        task_prompt = (
            files('Prompts.Research')
            / task["prompt"]
        )

        if Path(task['prompt']).name != task['prompt'] or not task['prompt'].endswith('.md'):
            raise ValueError('Task prompt must be a bundled Markdown filename.')
        if task_prompt.is_file():
            sections.append(task_prompt.read_text(encoding="utf-8"))

        # --------------------------------------------------
        # Runtime Context
        # --------------------------------------------------
        runtime_context = f"""
    # Runtime Context

    Research Task:
    {task['title']}

    Objective:
    {task['objective']}

    Output File:
    {task['filename']}

    ----------------------------------------
    """

        sections.append(runtime_context)

        # --------------------------------------------------
        # User Prompt
        # --------------------------------------------------
        runtime_prompt = Path(prompt_file)

        sections.append(
            runtime_prompt.read_text(
                encoding="utf-8"
            )
        )

        return "\n\n".join(sections)
    
    def generate(
        self,
        prompt_file: str,
        task: dict,
    ):

        prompt = self.build_prompt(
            prompt_file,
            task,
        )

        research = self.client.generate(prompt)

        output_path = (
            Path(prompt_file).parent
            / task["filename"]
        )

        parent = Path(prompt_file).absolute().parent
        if Path(task['filename']).name != task['filename'] or not task['filename'].endswith('.md'):
            raise ValueError('Research output must be a Markdown filename.')
        guarded(parent,output_path.absolute())
        with output_path.open('x',encoding='utf-8') as stream:
            stream.write('# UNVERIFIED MODEL DRAFT\n\nCheck every claim and reference before adding it to a reviewed research pack.\n\n'+research)

        return str(output_path)

    def generate_all(self, prompt_file: str):

        planner = ResearchPlanner()

        generated_files = []


        for task in planner.build_plan():

            print(f"Generating: {task['filename']}")

            output = self.generate(
                prompt_file=prompt_file,
                task=task,
            )

            generated_files.append(output)

        return generated_files
