"""Resumable, local research-to-video production with measured QA evidence."""
from array import array
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import wave
from .research import ValidationError, compile_script, digest, identifier
from .storage import guarded, load, save, sha
from .subtitles import cues_for, srt
from .visuals import card
from .narration import speech_speed, speech_voice, speech_pauses
from .runtime import media_tool, media_manifest, windows_font


def command(argv, cwd, log, timeout=600):
    with guarded(cwd,log).open('w',encoding='utf-8') as stream:
        result = subprocess.run([str(x) for x in argv],cwd=cwd,stdout=stream,stderr=subprocess.STDOUT,
                                timeout=timeout,shell=False,creationflags=subprocess.CREATE_NO_WINDOW if sys.platform=='win32' else 0)
    if result.returncode:
        raise ValidationError(f'Media command failed with exit {result.returncode}; see {log}.')


def doctor(root):
    root = Path(root).absolute()
    manifest = media_manifest(root)
    required = ['.tools/ffmpeg/ffmpeg.exe','.tools/ffmpeg/ffprobe.exe']
    expected = {str(Path(key)):value for key,value in manifest.get('files',{}).items()}
    for name in required:
        path = media_tool(root, Path(name).name)
        if not path.is_file() or sha(path) != (expected.get(str(Path(name))) or expected.get(Path(name).name)):
            raise ValidationError(f'Media asset missing or changed: {name}. Run the workspace Setup.cmd.')
    import importlib.util
    if not importlib.util.find_spec('PIL'):
        raise ValidationError('Install HistoryForge with the media extra.')
    from .chatterbox_voice import configuration
    config, approval = configuration(root, verify=True)
    if not windows_font().is_file():
        raise ValidationError('V1 graphics require the Windows Arial font.')
    return {'status':'ready','voice':'Aman','language':'hi',
            'assets':{**manifest,'voice_configuration':config,'approved_voice':approval['speaker']}}


def wave_data(path):
    with wave.open(str(path),'rb') as stream:
        if (stream.getnchannels(),stream.getsampwidth(),stream.getframerate()) != (1,2,24000):
            raise ValidationError('Narration must be mono 24 kHz PCM16.')
        data = stream.readframes(stream.getnframes())
    samples = array('h',data)
    if sys.byteorder != 'little':
        samples.byteswap()
    if not samples:
        raise ValidationError('Empty narration.')
    rms = math.sqrt(sum(x*x for x in samples)/len(samples))/32768
    return data, {'duration':len(samples)/24000,'rms':rms,'peak':max(abs(x) for x in samples)/32768,
                  'clipped_samples':sum(abs(x)>=32760 for x in samples)}


def produce(root, pack, name, *, resume=False, refresh_video=False, speed=1.0, visuals=None, voice='Aman', storyboard=None, visual_style='illustrated', pause_style='standard'):
    if refresh_video and not resume:
        raise ValidationError('Refreshing video requires explicit resume of an owned output.')
    from ai_software_company.runtime.lock import exclusive
    root = Path(root).absolute()
    script = compile_script(pack)
    speed = speech_speed(speed)
    voice = speech_voice(voice)
    speech_pauses(pause_style)
    if visual_style not in {'illustrated','motion-comic'}:
        raise ValidationError('Unknown visual style.')
    if visual_style=='motion-comic' and visuals is None:
        raise ValidationError('Motion comic requires a verified reference illustration manifest.')
    if storyboard is not None and visuals is not None:
        raise ValidationError('Choose a storyboard or reference illustrations, not both.')
    if storyboard is not None:
        from .storyboard import validate_storyboard
        storyboard = validate_storyboard(load(guarded(root,storyboard)),script)
    if visuals is not None:
        from .animation import validate_visuals
        visuals = validate_visuals(root,load(guarded(root,visuals)),script)
    lock = guarded(root,Path('Output')/'.locks'/('run_'+identifier(name).lower()+'.lock'))
    with exclusive(lock):
        return _produce_locked(root,pack,name,resume=resume,refresh_video=refresh_video,speed=speed,visuals=visuals,voice=voice,storyboard=storyboard,visual_style=visual_style,pause_style=pause_style)


def _produce_locked(root, pack, name, *, resume=False, refresh_video=False, speed=1.0, visuals=None, voice='Aman', storyboard=None, visual_style='illustrated', pause_style='standard'):
    root = Path(root).absolute()
    script = compile_script(pack)
    output = guarded(root,Path('Output')/('run_'+identifier(name).lower()))
    if output.exists() and not resume:
        raise ValidationError('Output already exists. Choose a new name or explicitly resume it.')
    if resume and not output.exists():
        raise ValidationError('No output exists to resume.')
    output.mkdir(parents=True,exist_ok=resume)
    marker = output/'production.json'
    identity = {'version':1,'research_digest':digest(pack),'pipeline_version':1}
    settings = {'speed':speed,'visuals_digest':digest(visuals) if visuals else None,'voice':voice}
    if voice == 'Aman':
        from .chatterbox_voice import configuration_digest
        settings['voice_configuration_digest'] = configuration_digest(root)
    if pause_style!='standard':
        settings['pause_style'] = pause_style
    if storyboard:
        settings['storyboard_digest'] = digest(storyboard)
    if visual_style!='illustrated':
        settings['visual_style'] = visual_style
    if resume:
        state = load(guarded(output,'production.json'))
        if any(state.get(key) != value for key,value in identity.items()):
            raise ValidationError('Research or pipeline changed; use a new output name.')
        for filename,expected in state.get('artifacts',{}).items():
            if sha(guarded(output,filename)) != expected:
                raise ValidationError(f'Output was externally edited: {filename}. Use a new output name.')
        previous = {'voice':'hm_omega',**state.get('settings',{'speed':0.95,'visuals_digest':None})}
        if previous != settings:
            raise ValidationError('Narration voice, speed or reference illustrations/storyboard/visual style/pause style changed; use a new output name.')
        if state.get('status') == 'complete' and not refresh_video:
            return load(guarded(output,'qa.json'))
    else:
        state = {**identity,'settings':settings,'status':'created','artifacts':{}}
        save(marker,state)
    # A single OS-held writer lock prevents simultaneous resume from racing output files.
    from ai_software_company.runtime.lock import exclusive
    with exclusive(guarded(output,'production.lock')):
        try:
            media = doctor(root)
            for filename in ('script.json','research.json','image-prompts.json','qa.json','narration.wav',
                             'subtitles.srt','frames.txt','documentary.mp4','credits.png','CREDITS.md','timing.json','SCRIPT.md','Knowledge_Base.md',
                             'speech-timing.json','visuals.json','storyboard.json','silent-video.mp4'):
                guarded(output,filename)
            if storyboard:
                save(output/'storyboard.json',storyboard)
            if visuals:
                local_visuals = {**visuals,'scenes':[]}
                for index,entry in enumerate(visuals['scenes'],1):
                    filename = f'reference-{index:02}.png'
                    shutil.copyfile(guarded(root,entry['image']),guarded(output,filename))
                    local_visuals['scenes'].append({**entry,'image':filename})
                save(output/'visuals.json',local_visuals)
            save(output/'script.json',script)
            save(output/'research.json',pack)
            knowledge = '# Reviewed knowledge base\n\n'+''.join(f"## {s['title']} [{s['classification']}]\n\n{s['en']}\n\nSources: {', '.join(s['source_ids'])}\n\n" for s in script['scenes'])
            (output/'Knowledge_Base.md').write_text(knowledge,encoding='utf-8')
            script_text = '# '+script['title']+'\n\n'+''.join(f"## {s['title']}\n\n{s['hi']}\n\nEnglish: {s['en']}\n\n"+
                          (f"Pronunciation text: {s['spoken_hi']}\n\n" if 'spoken_hi' in s else '') for s in script['scenes'])
            (output/'SCRIPT.md').write_text(script_text,encoding='utf-8')
            save(output/'image-prompts.json',{'scenes':[{'id':s['id'],'prompt':s['visual_prompt'],
                'classification':s['classification'],'source_ids':s['source_ids'],
                'usage':'Illustrative only; prompts do not create evidence.'} for s in script['scenes']]})
            state.update(status='narration',error=None)
            save(marker,state)
            for index in range(1,len(script['scenes'])+1):
                guarded(output,f'scene-{index:02}.wav')
                guarded(output,f'scene-{index:02}.png')
            if not state.get('speech_complete'):
                command([sys.executable,'-m','historyforge.speech_worker',root,output/'script.json',output,str(speed),voice,pause_style],
                        output,'speech.log',min(7200,600*sum(len(s.get('beats',[s])) for s in script['scenes'])+180)
                        if voice == 'Aman' else min(2400,180*len(script['scenes'])+120))
                for index in range(1,len(script['scenes'])+1):
                    filename = f'scene-{index:02}.wav'
                    wave_data(output/filename)
                    state['artifacts'][filename] = sha(output/filename)
                state['speech_complete'] = True
                if (output/'speech-timing.json').is_file():
                    state['artifacts']['speech-timing.json'] = sha(output/'speech-timing.json')
                save(marker,state)
            measured = load(output/'speech-timing.json')['scenes'] if (output/'speech-timing.json').is_file() else None
            pcm, cues, frames, audio_checks = [],[],[],[]
            elapsed = 0.0
            for index,scene in enumerate(script['scenes'],1):
                data, stats = wave_data(output/f'scene-{index:02}.wav')
                if not 1 <= stats['duration'] <= 180 or stats['rms'] < 0.005 or stats['clipped_samples']:
                    raise ValidationError(f'Scene {index} failed audio quality checks.')
                pcm.append(data)
                if measured:
                    entry = measured[index-1]
                    if entry['scene'] != scene['id'] or abs(entry['duration']-stats['duration'])>0.002:
                        raise ValidationError('Speech timing does not match the rendered scene audio.')
                    beats = entry['beats']
                else:
                    if 'beats' in scene:
                        raise ValidationError('Beat-based narration requires measured speech timing.')
                    beats = [{'hi':scene['hi'],'en':scene['en'],'label':scene['title'],'start':0,'duration':stats['duration']}]
                audio_checks.append({'scene':scene['id'],'start':elapsed,**stats,'beats':beats})
                for beat in beats:
                    cues += cues_for(beat['en'],elapsed+beat['start'],beat['duration'])
                elapsed += stats['duration']
                filename = f'scene-{index:02}.png'
                if not visuals and not storyboard:
                    card(output/filename,scene['title'],script['series'],index,len(script['scenes']))
                frames += [f"file '{filename}'",f"duration {stats['duration']:.6f}"]
            credit_duration = 7.0
            card(output/'credits.png','Sources',script['series'],0,0,sources=script['sources'])
            frames += ["file 'credits.png'",f'duration {credit_duration}',"file 'credits.png'"]
            cues += cues_for('Sources and review notes are included with this film.',elapsed,credit_duration)
            pcm.append(b'\x00'*int(credit_duration*24000*2))
            elapsed += credit_duration
            with wave.open(str(output/'narration.wav'),'wb') as stream:
                stream.setparams((1,2,24000,0,'NONE','not compressed'))
                for data in pcm:
                    stream.writeframes(data)
            (output/'subtitles.srt').write_text(srt(cues),encoding='utf-8')
            (output/'frames.txt').write_text('\n'.join(frames)+'\n',encoding='utf-8')
            save(output/'timing.json',{'duration':elapsed,'cues':cues,'audio':audio_checks,'speech_speed':speed,
                                      'voice':voice,'pause_style':pause_style,'narration_style':pack['language'],
                                      'visual_mode':'motion-comic' if visual_style=='motion-comic' else 'puppet-2d' if storyboard else 'illustrated-2d' if visuals else 'cards'})
            credits = '# Sources and production\n\n'+script['title']+'\n\n'
            for source in script['sources']:
                credits += f"- {source['id']}: [{source['title']}]({source['url']}). Accessed {source['accessed']}. {source['locator']} {source['notes']}\n"
            credits += ('\nNarration: Resemble AI Chatterbox Hindi, approved Aman reference; local GPU inference with the official engine watermark retained. Original HistoryForge graphics. FFmpeg GPL build performs encoding.\n'
                        if voice == 'Aman' else f'\nNarration: Kokoro-82M (Apache-2.0), {voice}; kokoro-onnx (MIT); phonemization uses eSpeak NG (GPL-3.0). Original HistoryForge graphics. FFmpeg GPL build performs encoding; no source images, music or museum text are reproduced.\n')
            credits += '\nEnglish cues align within measured Hindi scenes; they are translations, not word-level forced alignment. Historical claims require source review; citation presence alone does not prove them.\n'
            if visuals:
                credits += '\nIllustrations: '+visuals['attribution']+'\n'
                credits += ('Animation: local motion-comic compositing with ink/print treatment, independently moving panels, close-ups, beat-timed layouts and graphic effects. Existing images are reused; no new artwork or character animation is generated.\n'
                            if visual_style=='motion-comic' else 'Animation: original HistoryForge 2D camera motion, animated schematic diagrams and narration-timed labels.\n')
            if storyboard:
                credits += '\n'+storyboard['attribution']+'\nJointed characters, moving tools, transferred objects and construction actions align to measured narration beats. No reference image, cloud model or external media service is required.\n'
            credits += f'\nNarration language: {pack["language"]}; synthesis speed: {speed}; pause style: {pause_style}. English subtitles and visual labels use measured narration-beat durations.\n'
            (output/'CREDITS.md').write_text(credits,encoding='utf-8')
            state['status'] = 'encoding'
            save(marker,state)
            if visuals or storyboard:
                command([sys.executable,'-m','historyforge.animation_worker',root,output],output,'animation.log',1200)
            video_input = ['-i','silent-video.mp4'] if visuals or storyboard else ['-f','concat','-safe','1','-i','frames.txt']
            command([media_tool(root, 'ffmpeg.exe'),'-hide_banner','-nostdin','-y',*video_input,
                     '-i','narration.wav','-i','subtitles.srt','-map','0:v:0','-map','1:a:0','-map','2:0',
                     '-vf',"fps=24,subtitles=subtitles.srt:force_style='FontName=Arial,FontSize=16,PrimaryColour=&H00FFFFFF,Outline=1,MarginV=16'",
                     '-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k',
                     '-c:s','mov_text','-metadata:s:a:0','language=hin','-metadata:s:s:0','language=eng',
                     '-movflags','+faststart','-t',f'{elapsed:.6f}','documentary.mp4'],output,'encode.log')
            report = qa(root,output)
            report['media_assets'] = media['assets']
            report['narrator'] = {'voice':voice,'speed':speed,'pause_style':pause_style}
            save(output/'qa.json',report)
            if report['status'] != 'passed':
                raise ValidationError('Production QA failed; inspect qa.json.')
            state['status'] = 'complete'
            state['artifacts'] = {path.name:sha(path) for path in output.iterdir()
                                  if path.is_file() and path.name not in {'production.json','production.lock'} and not path.name.endswith('.log')}
            state['finished_at'] = datetime.now(timezone.utc).isoformat()
            save(marker,state)
            return report
        except Exception as error:
            state.update(status='failed',error=str(error)[:1000])
            save(marker,state)
            raise


def qa(root,output):
    root,output = Path(root),Path(output)
    timing = load(guarded(output,'timing.json'))
    script = load(guarded(output,'script.json'))
    raw = subprocess.run([str(media_tool(root, 'ffprobe.exe')),'-v','error','-show_streams','-show_format','-of','json',
                          str(guarded(output,'documentary.mp4'))],capture_output=True,text=True,timeout=30,check=True)
    probe = json.loads(raw.stdout)
    streams = probe['streams']
    video = next((s for s in streams if s['codec_type']=='video'),{})
    audio = next((s for s in streams if s['codec_type']=='audio'),{})
    subtitle = next((s for s in streams if s['codec_type']=='subtitle'),{})
    duration = float(probe['format']['duration'])
    _, stats = wave_data(guarded(output,'narration.wav'))
    cues = timing['cues']
    checks = {
        'video_720p_h264': video.get('codec_name')=='h264' and video.get('width')==1280 and video.get('height')==720,
        'audio_aac_hindi': audio.get('codec_name')=='aac' and audio.get('tags',{}).get('language')=='hin',
        'english_subtitle_track': subtitle.get('codec_name')=='mov_text' and subtitle.get('tags',{}).get('language')=='eng',
        'duration_matches_narration': abs(duration-stats['duration'])<0.15,
        'audible_without_pcm_clipping': stats['rms']>=0.005 and stats['clipped_samples']==0,
        'subtitle_coverage': bool(cues) and cues[0]['start']==0 and abs(cues[-1]['end']-stats['duration'])<0.02
            and all(0<=c['start']<c['end']<=stats['duration']+0.01 for c in cues)
            and all(abs(a['end']-b['start'])<=0.002 for a,b in zip(cues,cues[1:])),
        'every_scene_has_sources': all(s['source_ids'] for s in script['scenes']),
        'review_matches_research': script==compile_script(load(guarded(output,'research.json'))),
    }
    if timing.get('visual_mode') == 'puppet-2d':
        from .storyboard import validate_storyboard
        validate_storyboard(load(guarded(output,'storyboard.json')),script)
        checks['storyboard_matches_reviewed_beats'] = True
    if timing.get('visual_mode') in {'illustrated-2d','motion-comic'}:
        from .animation import validate_visuals
        manifest = load(guarded(output,'visuals.json'))
        validate_visuals(output,manifest,script)
        checks['reference_illustrations_verified'] = True
    if timing.get('visual_mode') in {'illustrated-2d','puppet-2d','motion-comic'}:
        checks['narration_beats_cover_scenes'] = all(
            abs(a['beats'][0]['start'])<0.001 and
            abs(a['beats'][-1]['start']+a['beats'][-1]['duration']-a['duration'])<0.002 and
            all(b['duration']>0 for b in a['beats']) and
            all(abs(b['start']+b['duration']-c['start'])<0.002 for b,c in zip(a['beats'],a['beats'][1:]))
            for a in timing['audio'])
    command([media_tool(root, 'ffmpeg.exe'),'-v','error','-nostdin','-i','documentary.mp4','-map','0:v:0','-map','0:a:0','-f','null','-'],output,'decode.log')
    checks['full_video_audio_decode'] = True
    return {'status':'passed' if all(checks.values()) else 'failed','checks':checks,'duration_seconds':duration,
            'scene_count':len(script['scenes']),'audio':stats,'output':str(output/'documentary.mp4'),
            'visual_review':'Automated checks only; inspect rendered frames and listen before release.'}
