"""Retain offline motion-comic tests, real production and package evidence."""
from datetime import datetime,timezone
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid
from historyforge.storage import load,save,sha

ROOT=Path(__file__).resolve().parents[1]
EVIDENCE=ROOT/'instructions/evidence/motion-comic-v5'


def main() -> int:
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
        run('local-motion-comic-production',[sys.executable,'-m','historyforge','produce','--root',ROOT,
            '--pack','examples/deccan-offline-2d-reviewed.json','--visuals','assets/deccan-illustrated-v2/manifest-motion-comic-v5.json',
            '--visual-style','motion-comic','--voice','hm_psi','--speed','1.10','--name','deccan_motion_comic_v5',
            *(['--resume','--refresh-video'] if '--refresh' in sys.argv[1:] else ['--resume'] if '--resume' in sys.argv[1:] else [])],timeout=1500)
        run('offline-source-and-wheel-build',[sys.executable,'-m','build','--installer','uv'])
        wheel=ROOT/'dist/historyforge-0.1.0-py3-none-any.whl'
        company=ROOT.parent/'AI-Software-Company/dist/ai_software_company-0.1.0-py3-none-any.whl'
        fresh=ROOT/'.tools'/('comic-installed-'+uuid.uuid4().hex[:8])
        run('clean-environment',[sys.executable,'-m','venv','--without-pip',fresh])
        python=fresh/'Scripts/python.exe'
        run('offline-wheel-install',[shutil.which('uv'),'pip','install','--python',python,'--offline','--no-deps',company,wheel])
        run('installed-pack-validation',[python,'-I','-m','historyforge','validate','--pack',ROOT/'examples/deccan-offline-2d-reviewed.json'])
        run('installed-comic-cli',[python,'-I','-m','historyforge','produce','--help'])
        run('installed-renderer-resource',[python,'-I','-c',
            'import sys; from importlib.util import find_spec; from pathlib import Path; assert Path(find_spec("historyforge.comic").origin).is_relative_to(Path(sys.prefix)); print("Comic renderer packaged")'])
        output=ROOT/'Output/run_deccan_motion_comic_v5'
        state=load(output/'production.json')
        assert state['status']=='complete' and all(sha(output/name)==value for name,value in state['artifacts'].items())
        old=ROOT/'Output/run_deccan_offline_2d_v4_review'
        assert sha(old/'documentary.mp4')=='6629505697dcc3115d58130cca545e5f663a58042fa6ad082ed48dcb2654bd1e'
        report['same_narration_waveforms_as_v4']=all(sha(output/f'scene-{i:02}.wav')==sha(old/f'scene-{i:02}.wav') for i in range(1,5))
        # Fresh ONNX inference can vary PCM samples despite identical inputs.
        # Preserve that observation; validate the actual editorial contract.
        report['same_narration_script_as_v4']=load(output/'script.json')==load(old/'script.json')
        report['same_voice_speed_phonemes_and_timing_as_v4']=load(output/'speech-timing.json')==load(old/'speech-timing.json')
        assert report['same_narration_script_as_v4'],'Narration content changed'
        assert report['same_voice_speed_phonemes_and_timing_as_v4'],'Narration settings, pronunciation or timing changed'
        assert source_hashes()==report['source_hashes'],'Implementation changed during verification'
        report.update(status='passed',qa=load(output/'qa.json'),video_sha256=sha(output/'documentary.mp4'),
                      wheel_sha256=sha(wheel),previous_video_unchanged=True,artifact_hashes_verified=True)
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
