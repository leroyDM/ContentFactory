from copy import deepcopy
import json
from pathlib import Path
import pytest
from ai_software_company.providers.base import ChatResponse
from historyforge.research import ValidationError, compile_script
from historyforge.storage import load
from historyforge.storyboard import ACTION_DESCRIPTIONS, plan_storyboard, validate_storyboard

ROOT=Path(__file__).resolve().parents[1]


def pack(): return load(ROOT/'examples/deccan-modern-hindi-reviewed.json')


class FixtureProvider:
    def __init__(self,content=None,finish='stop'):
        self.content,self.finish=content,finish
        self.requests=[]

    def chat(self,request):
        self.requests.append(request)
        assert json.loads(request.json_schema)['properties']['action']['enum']==list(ACTION_DESCRIPTIONS)
        content=self.content if self.content is not None else json.dumps({'action':'walk_landscape'})
        return ChatResponse('fixture','fixture-model',content,finish_reason=self.finish)


def test_local_planner_uses_bounded_schema_and_preserves_reviewed_text():
    source=pack()
    before=deepcopy(source)
    provider=FixtureProvider()
    plan,evidence=plan_storyboard(source,provider=provider)
    assert source==before
    assert len(provider.requests)==sum(len(c['beats']) for c in source['claims'])
    assert all(r.think is False and r.max_output_tokens==128 for r in provider.requests)
    assert validate_storyboard(plan,compile_script(source))==plan
    assert evidence['requests'][0]['model']=='fixture-model'


@pytest.mark.parametrize('content,finish',[
    ('{"action":"run arbitrary code"}','stop'),
    ('{"action":"walk_landscape","action":"walk_landscape"}','stop'),
    ('{"action":"walk_landscape"}','length'),
    ('not json','stop'),
    ('{"action":"walk_landscape","code":"x"}','stop'),
    ('{"action":[]}','stop'),
])
def test_model_errors_never_become_executable_or_partial_plan(content,finish):
    with pytest.raises(ValidationError):
        plan_storyboard(pack(),provider=FixtureProvider(content,finish))


def test_plan_rejects_stale_review_scene_order_and_extra_fields():
    plan,_=plan_storyboard(pack(),provider=FixtureProvider())
    script=compile_script(pack())
    for changed in (dict(plan,research_digest='bad'),dict(plan,scenes=plan['scenes'][::-1]),dict(plan,image='external.png')):
        with pytest.raises(ValidationError): validate_storyboard(changed,script)


@pytest.mark.parametrize('action',list(ACTION_DESCRIPTIONS))
def test_actual_internal_action_motion_with_fixed_camera(action):
    from PIL import ImageChops
    from historyforge.puppet import PuppetScene
    renderer=PuppetScene({'title':'Action regression'},{'actions':[action]},
                         [{'start':0,'duration':5,'label':'Action regression'}],5,1)
    a,b=renderer.frame(.4),renderer.frame(1.1)
    # Excludes captions, progress bars, clouds and upper decorations.
    diff=ImageChops.difference(a.crop((90,315,1170,580)),b.crop((90,315,1170,580)))
    assert diff.getbbox() is not None
    pixels=diff.tobytes()
    assert sum(max(pixels[i:i+3])>15 for i in range(0,len(pixels),3))>1000
    # Keep away from the antialiased header edge (which samples the sky below).
    assert ImageChops.difference(a.crop((0,0,1280,80)),b.crop((0,0,1280,80))).getbbox() is None


def test_articulated_limb_changes_without_actor_translation():
    from PIL import ImageChops
    from historyforge.puppet import Canvas,actor
    a,b=Canvas(),Canvas()
    actor(a,400,540,.1,pose='paint')
    actor(b,400,540,.7,pose='paint')
    diff=ImageChops.difference(a.finish().crop((430,355,490,440)),b.finish().crop((430,355,490,440)))
    assert diff.getbbox()


def test_two_line_subtitle_region_is_reserved_for_encoder():
    from PIL import Image,ImageChops
    from historyforge.puppet import PuppetScene,INK
    renderer=PuppetScene({'title':'Architecture'},{'actions':['build_arch']},
                        [{'start':0,'duration':5,'label':'A long scene label must not overlap subtitles'}],5,1)
    panel=renderer.frame(2).crop((0,604,1280,706))
    assert ImageChops.difference(panel,Image.new('RGB',panel.size,INK)).getbbox() is None


def test_offline_guard_rejects_external_connection_before_network():
    import os,subprocess,sys
    env=dict(os.environ,PYTHONPATH=str(ROOT/'scripts/offline_guard'),HISTORYFORGE_OFFLINE_TEST='1')
    result=subprocess.run([sys.executable,'-c',
        'import os,socket; assert os.environ["HISTORYFORGE_OFFLINE_GUARD_ACTIVE"]=="1"; socket.socket().connect(("203.0.113.1",443))'],
        env=env,capture_output=True,text=True,timeout=10)
    assert result.returncode!=0 and 'blocked a non-loopback connection' in result.stderr
