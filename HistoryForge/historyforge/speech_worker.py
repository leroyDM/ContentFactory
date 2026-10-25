"""One bounded speech job, launched by the production command in a child process."""
import sys
import wave
from pathlib import Path
from .storage import load, save
from .narration import phonemes_for, reviewed_phonemes, speech_speed, speech_voice, speech_pauses


def main():
    root, job, output = map(Path,sys.argv[1:4])
    speed = speech_speed(float(sys.argv[4])) if len(sys.argv)>4 else 1.0
    voice = speech_voice(sys.argv[5]) if len(sys.argv)>5 else 'Aman'
    pause_style = sys.argv[6] if len(sys.argv)>6 else 'standard'
    if voice == 'Aman':
        import subprocess
        from .chatterbox_voice import configuration
        config, _ = configuration(root)
        if speed != 1.0:
            raise ValueError('Aman keeps the approved pace; use --speed 1.0.')
        subprocess.run([config['python'], '-X', 'utf8', str(Path(__file__).with_name('chatterbox_voice.py')),
                       str(root), str(job), str(output), str(speed), voice, pause_style],
                       check=True, timeout=7200, stdout=sys.stdout, stderr=sys.stderr,
                       creationflags=subprocess.CREATE_NO_WINDOW if sys.platform=='win32' else 0)
        return
    import numpy as np
    import onnxruntime as rt
    from kokoro_onnx import Kokoro
    pauses = speech_pauses(pause_style)
    options = rt.SessionOptions()
    options.intra_op_num_threads = 2
    session = rt.InferenceSession(str(root/'.tools/voices/kokoro-v1.0.onnx'),sess_options=options,providers=['CPUExecutionProvider'])
    engine = Kokoro.from_session(session,str(root/'.tools/voices/voices-v1.0.bin'))
    script = load(job)
    measured = []
    for index,scene in enumerate(script['scenes'],1):
        chunks, beats, offset = [], [], 0.0
        fallback = {'hi':scene['hi'],'en':scene['en'],'label':scene['title']}
        if 'spoken_hi' in scene:
            fallback['spoken_hi'] = scene['spoken_hi']
        for beat in scene.get('beats',[fallback]):
            mixed_phonemes = script.get('language')=='hi-en' and 'spoken_hi' not in beat
            content = beat.get('spoken_hi',beat['hi'])
            overrides = script.get('pronunciation_phonemes')
            if overrides:
                content = reviewed_phonemes(content,overrides,engine.tokenizer)
                mixed_phonemes = True
            elif mixed_phonemes:
                content = phonemes_for(content,engine.tokenizer)
            samples, rate = engine.create(content,voice=voice,speed=speed,lang='hi',
                                          is_phonemes=mixed_phonemes,
                                          sentence_pause=pauses['sentence_pause'],clause_pause=pauses['clause_pause'])
            if rate != 24000 or len(samples) == 0 or not np.isfinite(samples).all():
                raise ValueError('Speech engine returned invalid audio.')
            samples = np.concatenate([np.zeros(round(pauses['lead']*rate)),samples,
                                      np.zeros(round(pauses['tail']*rate))])
            chunks.append((np.clip(samples,-1,1)*30000).astype('<i2').tobytes())
            duration = len(samples)/rate
            beats.append({**beat,'start':offset,'duration':duration,
                          **({'synthesis_phonemes':content} if mixed_phonemes else {})})
            offset += duration
        with wave.open(str(output/f'scene-{index:02}.wav'),'wb') as stream:
            stream.setparams((1,2,24000,0,'NONE','not compressed'))
            for pcm in chunks:
                stream.writeframes(pcm)
        measured.append({'scene':scene['id'],'beats':beats,'duration':offset})
        print(f'Speech scene {index} ready.',flush=True)
    save(output/'speech-timing.json',{'speed':speed,'voice':voice,'scenes':measured,
                                    **({'pause_style':pause_style} if pause_style!='standard' else {})})


if __name__ == '__main__':
    main()
