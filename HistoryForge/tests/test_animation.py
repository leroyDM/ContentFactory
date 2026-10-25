from copy import deepcopy
from pathlib import Path
import pytest
from historyforge.narration import phonemes_for, speech_speed
from historyforge.research import approve, compile_script, ValidationError
from historyforge.storage import load, sha

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('speed',[True,0.7,1.5,float('nan'),float('inf'),'1.15'])
def test_bad_pace_is_rejected(speed):
    with pytest.raises(ValidationError):
        speech_speed(speed)


def test_hinglish_switches_phoneme_languages_without_changing_voice():
    calls = []
    class Tokenizer:
        def phonemize(self, text, lang):
            calls.append((text,lang))
            return text
    result = phonemes_for('यह court culture की story है।',Tokenizer())
    assert result
    assert calls == [('यह','hi'),('court culture','en-us'),('की','hi'),('story','en-us'),('है।','hi')]


def test_beat_text_cannot_bypass_review_or_uncertainty_prefix():
    pack = load(ROOT/'examples/deccan-hinglish-reviewed.json')
    pack['claims'][0]['beats'][0]['hi'] += ' बदल गया।'
    with pytest.raises(ValidationError,match='exactly match'):
        approve(pack,'Test','Fixture review')
    pack = load(ROOT/'examples/deccan-hinglish-reviewed.json')
    pack['claims'][0]['classification'] = 'disputed'
    script = compile_script(approve(pack,'Test','Fixture review'))
    assert script['scenes'][0]['beats'][0]['hi'].startswith('यह दावा विवादित है।')
    assert script['scenes'][0]['beats'][0]['en'].startswith('Disputed claim:')
    assert ' '.join(b['hi'] for b in script['scenes'][0]['beats']) == script['scenes'][0]['hi']


def test_visual_manifest_rejects_changed_assets_and_escape(tmp_path):
    Image = pytest.importorskip('PIL.Image')
    from historyforge.animation import validate_visuals
    script = compile_script(load(ROOT/'examples/deccan-hinglish-reviewed.json'))
    image = tmp_path/'fixture.png'
    Image.new('RGB',(1280,720),'#234567').save(image)
    manifest = {'version':1,'research_digest':script['research_digest'],'attribution':'Synthetic test fixture',
                'scenes':[{'id':s['id'],'image':'fixture.png','sha256':sha(image),'animation':'landscape'} for s in script['scenes']]}
    validate_visuals(tmp_path,manifest,script)
    changed = deepcopy(manifest)
    changed['scenes'][0]['sha256'] = '0'*64
    with pytest.raises(ValidationError,match='checksum'):
        validate_visuals(tmp_path,changed,script)
    changed['scenes'][0]['image'] = '../outside.png'
    with pytest.raises(ValidationError,match='escapes'):
        validate_visuals(tmp_path,changed,script)
    changed = deepcopy(manifest)
    changed['scenes'].pop()
    with pytest.raises(ValidationError,match='Every scene'):
        validate_visuals(tmp_path,changed,script)


@pytest.mark.parametrize('kind',['landscape','locations','connections','crafts'])
def test_animation_changes_diagram_and_tracks_active_narration_beat(kind):
    Image = pytest.importorskip('PIL.Image')
    from historyforge.animation import AnimatedScene
    renderer = AnimatedScene(Image.new('RGB',(1280,720),'#334455'),{'title':'Fixture scene'},
                             {'animation':kind},[{'start':0,'label':'First beat'},{'start':2,'label':'Second beat'}],5,1)
    first, second = renderer.frame(0.3),renderer.frame(2.8)
    assert first.size == second.size == (1280,720)
    # Exclude camera/background, captions and progress bar: diagram itself moves.
    assert first.crop((0,125,1280,500)).tobytes() != second.crop((0,125,1280,500)).tobytes()
    assert first.crop((0,535,1280,600)).tobytes() != second.crop((0,535,1280,600)).tobytes()
