import math
import os
from pathlib import Path
import struct
import wave
import pytest
from historyforge.research import ValidationError, approve
from historyforge.storage import load
from historyforge import production

ROOT=Path(__file__).resolve().parents[1]


def reviewed():
    pack=load(ROOT/'examples/deccan-draft.json')
    pack['claims']=pack['claims'][:1]
    return approve(pack,'Test operator','Fixture source review')


def test_unreviewed_production_does_not_create_output(tmp_path):
    with pytest.raises(ValidationError,match='Review'):
        production.produce(tmp_path,load(ROOT/'examples/deccan-draft.json'),'test')
    assert not (tmp_path/'Output').exists()


def test_invalid_run_id_cannot_escape(tmp_path):
    with pytest.raises(ValidationError):
        production.produce(tmp_path,reviewed(),'../outside')
    assert not (tmp_path/'Output').exists()


def test_failure_checkpoint_is_resumable_and_rejects_changed_research(tmp_path,monkeypatch):
    monkeypatch.setattr(production,'doctor',lambda _: (_ for _ in ()).throw(ValidationError('Fixture missing tool')))
    with pytest.raises(ValidationError,match='missing tool'):
        production.produce(tmp_path,reviewed(),'fixture')
    state=load(tmp_path/'Output/run_fixture/production.json')
    assert state['status']=='failed' and state['error']=='Fixture missing tool'
    with pytest.raises(ValidationError,match='already exists'):
        production.produce(tmp_path,reviewed(),'fixture')
    other=reviewed()
    other['title']='A changed title'
    other=approve(other,'Test operator','Reviewed change')
    with pytest.raises(ValidationError,match='changed'):
        production.produce(tmp_path,other,'fixture',resume=True)


def test_resume_rejects_modified_artifact_before_commands(tmp_path):
    from historyforge.storage import save
    from historyforge.research import digest
    output=tmp_path/'Output/run_fixture'
    output.mkdir(parents=True)
    (output/'owned.txt').write_text('Externally changed')
    save(output/'production.json',{'version':1,'pipeline_version':1,'research_digest':digest(reviewed()),
        'status':'failed','artifacts':{'owned.txt':'0'*64}})
    with pytest.raises(ValidationError,match='externally edited'):
        production.produce(tmp_path,reviewed(),'fixture',resume=True)


@pytest.mark.media
@pytest.mark.skipif(os.getenv('HISTORYFORGE_MEDIA_TEST')!='1',reason='Explicit actual FFmpeg integration test')
@pytest.mark.parametrize('animated',[False,True,'puppet','comic'])
def test_actual_encoder_subtitles_qa_and_idempotent_resume(tmp_path,monkeypatch,animated):
    # Speech is a labelled synthetic PCM fixture here; the separate shipped
    # validation episode exercises the real Hindi model.
    original=production.command
    def fixture_command(argv,cwd,log,timeout=600):
        if 'historyforge.speech_worker' in [str(x) for x in argv]:
            data=b''.join(struct.pack('<h',int(8000*math.sin(2*math.pi*440*i/24000))) for i in range(120000))
            with wave.open(str(cwd/'scene-01.wav'),'wb') as stream:
                stream.setparams((1,2,24000,0,'NONE','not compressed'))
                stream.writeframes(data)
        else:
            return original(argv,cwd,log,timeout)
    monkeypatch.setattr(production,'command',fixture_command)
    # Tools remain at the explicit repository root; generated artifacts use a
    # unique test name and are retained as integration evidence.
    import uuid
    name='test_'+uuid.uuid4().hex[:12]
    options = {}
    if animated=='puppet':
        from historyforge.storage import save
        from historyforge.research import digest
        assets=ROOT/'Output'/('assets_'+name)
        assets.mkdir(parents=True)
        plan=assets/'storyboard.json'
        save(plan,{'version':1,'research_digest':digest(reviewed()),'attribution':'Synthetic action fixture',
                   'scenes':[{'id':reviewed()['claims'][0]['id'],'actions':['walk_landscape']}]})
        options['storyboard']=plan.relative_to(ROOT)
    elif animated:
        from PIL import Image
        from historyforge.storage import save,sha
        from historyforge.research import digest
        assets = ROOT/'Output'/('assets_'+name)
        assets.mkdir(parents=True)
        Image.new('RGB',(1280,720),'#334455').save(assets/'fixture.png')
        manifest = assets/'manifest.json'
        save(manifest,{'version':1,'research_digest':digest(reviewed()),'attribution':'Synthetic test fixture',
                       'scenes':[{'id':reviewed()['claims'][0]['id'],'image':(assets/'fixture.png').relative_to(ROOT).as_posix(),
                                  'sha256':sha(assets/'fixture.png'),'animation':'landscape'}]})
        options['visuals'] = manifest.relative_to(ROOT)
        if animated=='comic':
            options['visual_style']='motion-comic'
    result=production.produce(ROOT,reviewed(),name,**options)
    assert result['status']=='passed' and all(result['checks'].values())
    assert abs(result['duration_seconds']-12)<0.15
    assert production.produce(ROOT,reviewed(),name,resume=True,**options)==result
    with pytest.raises(ValidationError,match='speed or reference'):
        production.produce(ROOT,reviewed(),name,resume=True,speed=1.3,**options)
    with pytest.raises(ValidationError,match='voice'):
        production.produce(ROOT,reviewed(),name,resume=True,voice='hm_psi',**options)
    if animated=='comic':
        with pytest.raises(ValidationError,match='visual style'):
            production.produce(ROOT,reviewed(),name,resume=True,**{**options,'visual_style':'illustrated'})
