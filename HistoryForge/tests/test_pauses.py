import sys
from types import SimpleNamespace
import wave
import pytest
from historyforge import production, speech_worker
from historyforge.research import ValidationError, digest
from historyforge.storage import load, save
from test_production import reviewed


@pytest.mark.parametrize('style,lead,tail,sentence,clause',[
    ('standard',1440,2880,.16,.06),('compact',480,720,.10,.04)])
def test_worker_preserves_speech_and_measures_shorter_spacing(tmp_path,monkeypatch,style,lead,tail,sentence,clause):
    np = pytest.importorskip('numpy')
    # Include very quiet consonant-like samples and natural internal silence:
    # these must survive unchanged, without amplitude trimming or time stretching.
    samples = np.concatenate([np.array([.00001,-.00002,.08,-.1],dtype='float32'),
                              np.zeros(6000,dtype='float32'),np.array([.05,.00001],dtype='float32')])
    calls=[]
    def create(content,**kwargs):
        calls.append((content,kwargs))
        return samples.copy(),24000
    engine=SimpleNamespace(create=create)
    monkeypatch.setitem(sys.modules,'kokoro_onnx',SimpleNamespace(Kokoro=SimpleNamespace(from_session=lambda *a:engine)))
    monkeypatch.setitem(sys.modules,'onnxruntime',SimpleNamespace(SessionOptions=SimpleNamespace,InferenceSession=lambda *a,**kw:None))
    beat={'hi':'Reviewed sentence','spoken_hi':'Reviewed pronunciation','en':'English translation','label':'A beat'}
    save(tmp_path/'script.json',{'scenes':[{'id':'s1','hi':beat['hi'],'en':beat['en'],'title':'Title','beats':[beat,beat]}]})
    monkeypatch.setattr(sys,'argv',['speech_worker',str(tmp_path),str(tmp_path/'script.json'),str(tmp_path),'1.10','hm_psi',style])
    speech_worker.main()
    with wave.open(str(tmp_path/'scene-01.wav'),'rb') as stream:
        assert (stream.getnchannels(),stream.getsampwidth(),stream.getframerate())==(1,2,24000)
        pcm=np.frombuffer(stream.readframes(stream.getnframes()),dtype='<i2')
    expected=(np.concatenate([np.zeros(lead),samples,np.zeros(tail)])*30000).astype('<i2')
    assert np.array_equal(pcm,np.tile(expected,2))
    assert calls==[('Reviewed pronunciation',{'voice':'hm_psi','speed':1.10,'lang':'hi','is_phonemes':False,
                                             'sentence_pause':sentence,'clause_pause':clause})]*2
    timing=load(tmp_path/'speech-timing.json')
    duration=len(expected)/24000
    assert timing.get('pause_style','standard')==style
    assert timing['scenes'][0]['duration']==len(pcm)/24000
    assert [b['start'] for b in timing['scenes'][0]['beats']]==[0,duration]
    assert all(b['duration']==duration for b in timing['scenes'][0]['beats'])


@pytest.mark.parametrize('style',['unknown',None,[],True])
def test_invalid_pause_style_fails_before_creating_output(tmp_path,style):
    with pytest.raises(ValidationError,match='pause style'):
        production.produce(tmp_path,reviewed(),'invalid',pause_style=style)
    assert not (tmp_path/'Output').exists()


@pytest.mark.parametrize('style',['standard','compact'])
def test_pause_identity_preserves_legacy_resume_and_rejects_changed_spacing(tmp_path,style):
    output=tmp_path/'Output/run_fixture'
    output.mkdir(parents=True)
    settings={'speed':1.15,'visuals_digest':None,'voice':'hm_omega'}
    if style=='compact': settings['pause_style']=style
    save(output/'production.json',{'version':1,'pipeline_version':1,'research_digest':digest(reviewed()),
                                  'settings':settings,'status':'complete','artifacts':{}})
    save(output/'qa.json',{'status':'passed','fixture':True})
    assert production.produce(tmp_path,reviewed(),'fixture',resume=True,pause_style=style,voice='hm_omega',speed=1.15)['fixture']
    changed='compact' if style=='standard' else 'standard'
    with pytest.raises(ValidationError,match='pause style'):
        production.produce(tmp_path,reviewed(),'fixture',resume=True,pause_style=changed,voice='hm_omega',speed=1.15)
