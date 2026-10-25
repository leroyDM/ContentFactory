import struct
import sys
import wave
import pytest
from historyforge import parler_voice, speech_worker
from historyforge.research import ValidationError
from historyforge.storage import load, save, sha


APPROVAL = {'speech_conventions': {'RBI': {'spoken_text': '\u0906\u0930 \u092c\u0940 \u0906\u0908'}}}


def test_acronym_override_preserves_sentences_and_similar_names():
    text = 'RBI, XRBIX, \u0906\u0930\u092c\u0940\u0906\u0908 \u0917\u0935\u0930\u094d\u0928\u0930\u0964'
    assert parler_voice.spoken_text({'hi': text}, APPROVAL) == '\u0906\u0930 \u092c\u0940 \u0906\u0908, XRBIX, \u0906\u0930 \u092c\u0940 \u0906\u0908 \u0917\u0935\u0930\u094d\u0928\u0930\u0964'
    assert parler_voice.spoken_text({'hi': 'display', 'spoken_hi': 'Reviewed spelling'}, APPROVAL) == 'Reviewed spelling'


def test_measured_beats_preserve_complete_pcm_and_natural_silence(tmp_path):
    pcm1 = struct.pack('<6h', 1, -2, 300, 0, 0, 10)
    pcm2 = struct.pack('<4h', -3, 0, 90, 1)
    outputs = iter([pcm1, pcm2])
    calls = []
    def synthesize(text):
        calls.append(text)
        return next(outputs), {'natural_end': True}
    beat = {'hi': 'Sentence, with a natural clause.', 'en': 'Translation', 'label': 'Label'}
    script = {'scenes': [{'id': 's1', 'title': 'Title', 'hi': beat['hi'], 'en': beat['en'], 'beats': [beat, beat]}]}
    measured = parler_voice.write_scenes(script, tmp_path, APPROVAL, synthesize)
    with wave.open(str(tmp_path/'scene-01.wav')) as f:
        assert (f.getnchannels(), f.getsampwidth(), f.getframerate()) == (1, 2, 24000)
        assert f.readframes(f.getnframes()) == pcm1 + pcm2
    assert calls == [beat['hi'], beat['hi']]
    assert measured[0]['duration'] == 10/24000
    assert measured[0]['beats'][1]['start'] == 6/24000


def test_external_aman_dispatch_does_not_load_kokoro(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(parler_voice, 'configuration', lambda _: ({'python': 'approved-python.exe'}, {}))
    monkeypatch.setattr('subprocess.run', lambda argv, **kw: calls.append((argv, kw)))
    monkeypatch.setattr(sys, 'argv', ['worker', str(tmp_path), str(tmp_path/'script.json'), str(tmp_path), '1.0', 'Aman', 'standard'])
    speech_worker.main()
    assert calls[0][0][0] == 'approved-python.exe'
    assert calls[0][0][-3:] == ['1.0', 'Aman', 'standard']
    assert calls[0][1]['check'] is True
    monkeypatch.setattr(sys, 'argv', ['worker', str(tmp_path), 'script.json', str(tmp_path), '1.1', 'Aman', 'standard'])
    with pytest.raises(ValueError, match='approved pace'):
        speech_worker.main()
    assert len(calls) == 1


def test_changed_model_or_reference_is_rejected_and_bound_to_cache(tmp_path):
    (tmp_path/'config').mkdir()
    model = tmp_path/'model'
    (model/'DescriptionTokenizer').mkdir(parents=True)
    weights = model/'test-weights'
    weights.write_bytes(b'known-model')
    manifest = {'revision': 'pinned', 'assets': [{'file': weights.name, 'bytes': weights.stat().st_size, 'sha256': sha(weights)}]}
    tokenizer = {'assets': []}
    save(model/'manifest.json', manifest)
    save(model/'DescriptionTokenizer/manifest.json', tokenizer)
    ref = tmp_path/'reference.wav'
    ref.write_bytes(b'approved-reference')
    approval = {'speaker': 'Aman', 'voice_approved': True, 'voice_identity': {'model': manifest, 'description_tokenizer': tokenizer, 'runtime': {}}, 'audio_sha256': {ref.name: sha(ref)}}
    save(tmp_path/'approval.json', approval)
    config = {'speaker': 'Aman', 'approval': 'approval.json', 'python': sys.executable, 'model_dir': str(model), 'model_revision': 'pinned', 'runtime': {}}
    save(tmp_path/'config/voice.json', config)
    parler_voice.configuration(tmp_path, verify=True)
    original = parler_voice.configuration_digest(tmp_path)
    config['note'] = 'changed runtime configuration'
    save(tmp_path/'config/voice.json', config)
    assert parler_voice.configuration_digest(tmp_path) != original
    weights.write_bytes(b'corrupt')
    with pytest.raises(ValidationError, match='asset missing or changed'):
        parler_voice.configuration(tmp_path, verify=True)
    weights.write_bytes(b'known-model')
    ref.write_bytes(b'changed reference')
    with pytest.raises(ValidationError, match='reference audio changed'):
        parler_voice.configuration(tmp_path, verify=True)
