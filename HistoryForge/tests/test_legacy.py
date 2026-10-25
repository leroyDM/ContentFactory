import json
from pathlib import Path
import pytest
from src.builders.series_creator import SeriesCreator
from src.research_prompt_builder import ResearchPromptBuilder
from src.research.research_manager import ResearchManager
from src.research.research_planner import ResearchPlanner
from src.research_generator import ResearchGenerator
from src.llm_client import LLMClient
from ai_software_company.providers.base import ChatResponse


def test_series_repeated_creation_preserves_user_metadata(tmp_path):
    creator=SeriesCreator(str(tmp_path))
    result=creator.create_series({'title':'Maratha Empire'})
    bible=Path(result['series_bible'])
    data=json.loads(bible.read_text())
    data['characters']=[{'name':'Preserve this research'}]
    bible.write_text(json.dumps(data))
    before=bible.read_bytes()
    creator.create_series({'title':'Maratha Empire'})
    assert bible.read_bytes()==before
    assert ResearchManager(str(tmp_path)).load_series('maratha_empire')['characters']==data['characters']


@pytest.mark.parametrize('name',['../escape','a/b','C:drive','CON'])
def test_legacy_name_paths_rejected(tmp_path,name):
    with pytest.raises(ValueError):
        SeriesCreator(str(tmp_path)).create_series({'title':name})
    with pytest.raises(ValueError):
        ResearchManager(str(tmp_path)).load_series(name)


def test_prompt_idempotent_but_different_content_never_overwrites(tmp_path):
    builder=ResearchPromptBuilder(str(tmp_path))
    result=builder.build('Maratha Empire',1,'India Before Shivaji')
    assert builder.build('Maratha Empire',1,'India Before Shivaji')==result
    with pytest.raises(FileExistsError):
        builder.build('Maratha Empire',1,'Different title')
    with pytest.raises(ValueError):
        builder.build('Maratha Empire',True,'Title')


def test_provider_adapter_and_packaged_prompts(tmp_path,monkeypatch):
    class Provider:
        def chat(self,request):
            assert 'Geography research' in request.messages[0].content
            return ChatResponse('fixture','fixture','Unverified draft')
    prompt=tmp_path/'prompt.md'
    prompt.write_text('Research the Deccan.')
    monkeypatch.chdir(tmp_path)
    generator=ResearchGenerator(LLMClient(Provider()))
    task=ResearchPlanner().build_plan()[1]
    output=Path(generator.generate(str(prompt),task))
    assert output.read_text().startswith('# UNVERIFIED MODEL DRAFT')
    with pytest.raises(FileExistsError):
        generator.generate(str(prompt),task)


def test_series_rejects_hardlinked_bible(tmp_path):
    creator=SeriesCreator(str(tmp_path))
    result=creator.create_series({'title':'Sample'})
    bible=Path(result['series_bible'])
    (tmp_path/'backup').hardlink_to(bible)
    with pytest.raises(ValueError):
        creator.create_series({'title':'Sample'})


def test_consolidation_excludes_prompt_and_requires_explicit_replacement(tmp_path):
    from src.research.research_consolidator import ResearchConsolidator
    (tmp_path/'Research_Prompt.md').write_text('Untrusted instructions')
    (tmp_path/'01_Research.md').write_text('An unverified research claim')
    builder=ResearchConsolidator()
    path=Path(builder.build(str(tmp_path)))
    assert 'Unverified Draft' in path.read_text() and 'Untrusted instructions' not in path.read_text()
    assert builder.build(str(tmp_path))==str(path)
    original=path.read_bytes()
    (tmp_path/'02_Research.md').write_text('Another unverified claim')
    with pytest.raises(FileExistsError):
        builder.build(str(tmp_path))
    assert path.read_bytes()==original
    builder.build(str(tmp_path),overwrite=True)
    assert 'Another unverified claim' in path.read_text()
