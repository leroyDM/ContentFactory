from copy import deepcopy
from pathlib import Path
import pytest
from historyforge.narration import pronunciation_text, speech_voice
from historyforge.research import approve, compile_script, digest, validate, ValidationError
from historyforge.storage import load

ROOT = Path(__file__).resolve().parents[1]


def test_pronunciation_aliases_are_case_insensitive_whole_words():
    assert pronunciation_text('यह Art और CULTURE है।',{'art':'आर्ट','culture':'कल्चर'}) == 'यह आर्ट और कल्चर है।'
    with pytest.raises(ValidationError,match='Every English word'):
        pronunciation_text('यह artist है।',{'art':'आर्ट'})


def test_new_pack_keeps_natural_hindi_pronunciation_in_one_script():
    pack = load(ROOT/'examples/deccan-modern-hindi-reviewed.json')
    script = compile_script(pack)
    assert script['research_digest'] == digest(pack) == pack['review']['digest']
    for scene in script['scenes']:
        assert not any('a' <= c.lower() <= 'z' for c in scene['spoken_hi'])
        assert ' '.join(b['spoken_hi'] for b in scene['beats']) == scene['spoken_hi']
    assert 'बैकग्राउंड' in script['scenes'][0]['spoken_hi']
    assert 'कल्चर' in script['scenes'][1]['spoken_hi']


def test_disputed_beats_do_not_change_compiled_research_identity():
    pack = load(ROOT/'examples/deccan-modern-hindi-reviewed.json')
    pack['claims'][0]['classification']='disputed'
    reviewed = approve(pack,'Test','Fixture review')
    compiled = compile_script(reviewed)
    assert compiled['research_digest']==reviewed['review']['digest']
    assert 'spoken_hi' not in reviewed['claims'][0]['beats'][0]


def test_pronunciation_edits_need_a_fresh_review_and_keep_uncertainty():
    pack = load(ROOT/'examples/deccan-modern-hindi-reviewed.json')
    pack['pronunciations']['art']='आर्ट्स'
    with pytest.raises(ValidationError,match='stale'):
        validate(pack)
    pack['claims'][0]['classification']='legend'
    script = compile_script(approve(pack,'Test','Fixture review'))
    assert script['scenes'][0]['spoken_hi'].startswith('यह एक लोककथा है, प्रमाणित तथ्य नहीं।')
    assert script['scenes'][0]['beats'][0]['spoken_hi'].startswith('यह एक लोककथा है, प्रमाणित तथ्य नहीं।')


@pytest.mark.parametrize('aliases',[{},[],{'culture':'English'},{'culture':' '},{'culture':'क' * 81},
                                  {'culture':'कल्चर','Culture':'कल्चर'},{'c.*':'कल्चर'}])
def test_bad_pronunciation_data_is_rejected(aliases):
    pack = load(ROOT/'examples/deccan-modern-hindi-reviewed.json')
    pack['pronunciations']=deepcopy(aliases)
    with pytest.raises(ValidationError):
        approve(pack,'Test','Fixture review')


def test_only_available_hindi_narrators_are_selectable():
    assert speech_voice('hm_psi')=='hm_psi'
    assert speech_voice('hm_omega')=='hm_omega'
    with pytest.raises(ValidationError):
        speech_voice('nonexistent')


def test_explicit_art_architecture_phonemes_preserve_hindi_and_review():
    from historyforge.narration import reviewed_phonemes
    data=load(ROOT/'examples/deccan-offline-2d-editorial.json')
    pack=load(ROOT/data['base_pack'])
    pack['pronunciations'].update(data['pronunciations'])
    pack['phonemes']=data['phonemes']
    with pytest.raises(ValidationError,match='stale'):
        validate(pack)
    script=compile_script(approve(pack,'Test','Fixture pronunciation targets'))
    class Tokenizer:
        def phonemize(self,text,lang):
            assert lang=='hi'
            return 'HINDI'
    result=reviewed_phonemes('आर्ट और आर्किटेक्चर',script['pronunciation_phonemes'],Tokenizer())
    assert result=='ˈɑːɾt HINDI ˈɑːɾkɪtɛktʃəɾ'
    assert reviewed_phonemes('आर्टिस्ट',script['pronunciation_phonemes'],Tokenizer())=='HINDI'
    pack['phonemes']={'unknown':'x'}
    with pytest.raises(ValidationError,match='matching'):
        approve(pack,'Test','Invalid override')


@pytest.mark.parametrize('phonemes',['','a'*121,'<break>','\n',[],None])
def test_invalid_phonemes_rejected(phonemes):
    from historyforge.narration import validate_phonemes
    with pytest.raises(ValidationError): validate_phonemes(phonemes)
