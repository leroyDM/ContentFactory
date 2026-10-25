"""Verify the pause-only revision against the user's accepted V5 motion comic."""
from datetime import datetime,timezone
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid
import wave
from historyforge.storage import load,save,sha

ROOT=Path(__file__).resolve().parents[1]
EVIDENCE=ROOT/'instructions/evidence/compact-pauses-v6'


def quiet_metrics(path, duration):
    import numpy as np
    with wave.open(str(path),'rb') as stream:
        rate=stream.getframerate()
        samples=np.frombuffer(stream.readframes(round(duration*rate)),dtype='<i2').astype(float)/32768
    size=rate//100
    frames=samples[:len(samples)//size*size].reshape(-1,size)
    quiet=(np.sqrt((frames**2).mean(1))<.001)&(np.abs(frames).max(1)<.004)
    edges=np.diff(np.concatenate([[False],quiet,[False]]).astype(int))
    runs=[(int(b)-int(a))*.01 for a,b in zip(np.where(edges==1)[0],np.where(edges==-1)[0])]
    return {'window_seconds':.01,'rms_threshold':.001,'peak_threshold':.004,
            'quiet_seconds':int(quiet.sum())*.01,'longest_quiet_seconds':max(runs,default=0),
            'quiet_runs_at_least_120ms':sum(x>=.12 for x in runs)}


def main():
    EVIDENCE.mkdir(parents=True,exist_ok=True)
    report_path=EVIDENCE/('validation-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'.json')
    report={'status':'running','started_at':datetime.now(timezone.utc).isoformat(),'steps':[]}
    def source_hashes():
        return {p.relative_to(ROOT).as_posix():sha(p) for folder in ('historyforge','src','tests','scripts')
                for p in (ROOT/folder).rglob('*.py')}
    report['source_hashes']=source_hashes()
    env=dict(os.environ,HISTORYFORGE_MEDIA_TEST='1',HISTORYFORGE_OFFLINE_TEST='1',
             PYTHONPATH=str(ROOT/'scripts/offline_guard'),PYTHONDONTWRITEBYTECODE='1',
             UV_CACHE_DIR=str(ROOT/'.tools/uv-cache'),UV_OFFLINE='1')
    def run(name,args,timeout=300):
        print('Running '+name+'...',flush=True)
        result=subprocess.run([str(a) for a in args],cwd=ROOT,env=env,capture_output=True,
                              text=True,encoding='utf-8',errors='replace',timeout=timeout)
        report['steps'].append({'name':name,'command':[str(a) for a in args],
                                'exit_code':result.returncode,'stdout':result.stdout,'stderr':result.stderr})
        save(report_path,report)
        if result.returncode: raise RuntimeError(name+' failed; inspect '+str(report_path))
        return result.stdout
    try:
        run('offline-guard-active',[sys.executable,'-c',
            'import os; assert os.environ["HISTORYFORGE_OFFLINE_GUARD_ACTIVE"]=="1"; print("Python non-loopback sockets blocked")'])
        run('all-tests-with-four-real-encoding-routes',[sys.executable,'-m','pytest','-q','--tb=short','-p','no:cacheprovider'])
        run('original-series-preserved',['git','-c','safe.directory='+ROOT.as_posix(),'diff','--exit-code','af5bf94','--','Series'])
        run('compact-pause-motion-comic',[sys.executable,'-m','historyforge','produce','--root',ROOT,
            '--pack','examples/deccan-offline-2d-reviewed.json','--visuals','assets/deccan-illustrated-v2/manifest-motion-comic-v5.json',
            '--visual-style','motion-comic','--voice','hm_psi','--speed','1.10','--pause-style','compact',
            '--name','deccan_motion_comic_v6',*(['--resume'] if '--resume' in sys.argv[1:] else [])],timeout=1500)
        run('offline-source-and-wheel-build',[sys.executable,'-m','build','--installer','uv'])
        wheel=ROOT/'dist/historyforge-0.1.0-py3-none-any.whl'
        company=ROOT.parent/'AI-Software-Company/dist/ai_software_company-0.1.0-py3-none-any.whl'
        fresh=ROOT/'.tools'/('pauses-installed-'+uuid.uuid4().hex[:8])
        run('clean-environment',[sys.executable,'-m','venv','--without-pip',fresh])
        python=fresh/'Scripts/python.exe'
        run('offline-wheel-install',[shutil.which('uv'),'pip','install','--python',python,'--offline','--no-deps',company,wheel])
        run('installed-pack-validation',[python,'-I','-m','historyforge','validate','--pack',ROOT/'examples/deccan-offline-2d-reviewed.json'])
        help_text=run('installed-pause-cli',[python,'-I','-m','historyforge','produce','--help'])
        assert '--pause-style' in help_text and 'compact' in help_text
        run('installed-pause-settings',[python,'-I','-c',
            'from historyforge.narration import speech_pauses; assert speech_pauses("compact")["tail"]==.03; print("Compact profile packaged")'])
        output=ROOT/'Output/run_deccan_motion_comic_v6'
        baseline=load(EVIDENCE/'previous-narration-baseline.json')
        state=load(output/'production.json')
        assert state['status']=='complete' and all(sha(output/name)==value for name,value in state['artifacts'].items())
        assert baseline['video_sha256']=='62fde7963414fbd6f192645e307173dbdc1b8cb0c40c33907e433ff325572921'
        assert sha(output/'script.json')==baseline['script_sha256']
        assert sha(output/'visuals.json')==baseline['visuals_sha256']
        before,after=baseline['speech_timing'],load(output/'speech-timing.json')
        assert before['speed']==after['speed']==1.10 and before['voice']==after['voice']=='hm_psi'
        assert after['pause_style']=='compact'
        assert len(before['scenes'])==len(after['scenes'])==4
        comparisons=[]
        for a,b in zip(before['scenes'],after['scenes']):
            assert a['scene']==b['scene'] and len(a['beats'])==len(b['beats'])==3
            for x,y in zip(a['beats'],b['beats']):
                assert {k:v for k,v in x.items() if k not in {'start','duration'}}=={k:v for k,v in y.items() if k not in {'start','duration'}}
                assert y['duration']<=x['duration']-.129
                comparisons.append({'scene':a['scene'],'label':x['label'],'before':x['duration'],
                                    'after':y['duration'],'removed_seconds':x['duration']-y['duration']})
        old_duration=sum(s['duration'] for s in before['scenes'])
        new_duration=sum(s['duration'] for s in after['scenes'])
        assert 1.5<old_duration-new_duration<5
        metrics={'before_narration_seconds':old_duration,'after_narration_seconds':new_duration,
                 'removed_seconds':old_duration-new_duration,'beats':comparisons,
                 'before_quiet':baseline['quiet_metrics'],
                 'after_quiet':quiet_metrics(output/'narration.wav',new_duration)}
        assert metrics['after_quiet']['quiet_seconds']<metrics['before_quiet']['quiet_seconds']-1.4
        save(EVIDENCE/'pause-comparison.json',metrics)
        assert source_hashes()==report['source_hashes'],'Implementation changed during verification'
        report.update(status='passed',qa=load(output/'qa.json'),video_sha256=sha(output/'documentary.mp4'),
                      wheel_sha256=sha(wheel),comparison_baseline_sha256=sha(EVIDENCE/'previous-narration-baseline.json'),artifact_hashes_verified=True,
                      same_script_voice_speed_phonemes_and_art=True,pause_comparison=metrics)
        return 0
    except Exception as error:
        report.update(status='failed',error=str(error))
        print(str(error),file=sys.stderr)
        return 1
    finally:
        report['finished_at']=datetime.now(timezone.utc).isoformat()
        save(report_path,report)


if __name__=='__main__':
    raise SystemExit(main())
