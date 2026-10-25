from copy import deepcopy
import json
from pathlib import Path
import pytest
from historyforge.research import ValidationError, approve, compile_script, validate
from historyforge.storage import guarded, load
from historyforge.subtitles import cues_for, srt

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def pack():
    return load(ROOT/'examples/deccan-draft.json')


def test_draft_requires_explicit_review_and_changes_invalidate_it(pack):
    validate(pack,require_review=False)
    with pytest.raises(ValidationError,match='Review'):
        validate(pack)
    approved = approve(pack,'Test reviewer','Checked claims and bilingual translations against sources.')
    validate(approved)
    approved['claims'][0]['hi'] += ' बदल गया।'
    with pytest.raises(ValidationError,match='stale'):
        compile_script(approved)


@pytest.mark.parametrize('mutate',[
    lambda p:p['claims'][0].update(source_ids=[]),
    lambda p:p['claims'][0].update(source_ids=['missing']),
    lambda p:p['claims'][0].update(source_ids=['met-art','met-art']),
    lambda p:p['claims'][0].update(classification='fact-ish'),
    lambda p:p['claims'][0].update(hi='English only'),
    lambda p:p['sources'][0].update(url='file:///secrets'),
    lambda p:p['sources'][0].update(url='https://user:pass@example.com'),
    lambda p:p['sources'][0].update(accessed='2099-01-01'),
    lambda p:p['sources'].append(deepcopy(p['sources'][0])),
    lambda p:p['claims'].append(deepcopy(p['claims'][0])),
    lambda p:p.update(version=True),
])
def test_invalid_evidence_is_rejected(pack,mutate):
    mutate(pack)
    with pytest.raises(ValidationError):
        validate(pack,require_review=False)


def test_uncertainty_survives_script_and_translation(pack):
    pack['claims'][0]['classification']='disputed'
    pack['claims'][1]['classification']='legend'
    script=compile_script(approve(pack,'Operator','Reviewed'))
    assert script['scenes'][0]['en'].startswith('Disputed claim:')
    assert script['scenes'][1]['en'].startswith('Legend, not an established fact:')
    assert 'लोककथा' in script['scenes'][1]['hi']
    assert script['scenes'][0]['source_ids']==['met-art']


def test_subtitle_times_cover_audio_without_overlaps():
    cues=cues_for('First sentence with sufficient detail. A second sentence adds a longer explanation that spans several lines.',2.0,12.345)
    assert cues[0]['start']==2.0 and cues[-1]['end']==14.345
    assert all(a['end']==b['start'] for a,b in zip(cues,cues[1:]))
    assert all(len(c['text'].splitlines())<=2 for c in cues)
    assert '00:00:02,000 -->' in srt(cues)


@pytest.mark.parametrize('duration',[0,-1,float('nan'),float('inf')])
def test_invalid_subtitle_durations(duration):
    with pytest.raises(ValidationError):
        cues_for('Text',0,duration)


def test_json_rejects_duplicate_keys_and_nan(tmp_path):
    path=tmp_path/'input.json'
    for value in ('{"a":1,"a":2}','{"a":NaN}'):
        path.write_text(value)
        with pytest.raises(ValidationError):
            load(path)


def test_guard_rejects_escape_and_hardlink(tmp_path):
    with pytest.raises(ValidationError):
        guarded(tmp_path,'../outside')
    original=tmp_path/'original'
    original.write_text('user content')
    (tmp_path/'linked').hardlink_to(original)
    with pytest.raises(ValidationError):
        guarded(tmp_path,'linked')
