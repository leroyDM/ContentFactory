"""Verify the user-requested offline 2D revision and retain exact evidence."""
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid
from historyforge.storage import load,save,sha

ROOT=Path(__file__).resolve().parents[1]
EVIDENCE=ROOT/'instructions/evidence/offline-2d-v4'


def main():
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')
    report_path=EVIDENCE/('validation-'+stamp+'.json')
    report={'started_at':stamp,'status':'running','steps':[]}
    source_hashes=lambda: {p.relative_to(ROOT).as_posix():sha(p) for folder in ('historyforge','src','tests','scripts')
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
            'import os; assert os.environ["HISTORYFORGE_OFFLINE_GUARD_ACTIVE"]=="1"; print("Python non-loopback connections blocked")'])
        run('all-tests-including-real-ffmpeg',[sys.executable,'-m','pytest','-q','--tb=short','-p','no:cacheprovider'])
        run('original-series-preserved',['git','-c','safe.directory='+ROOT.as_posix(),'diff','--exit-code','af5bf94','--','Series'])
        plan=load(ROOT/'examples/deccan-offline-2d-storyboard-reviewed.json')
        record=load(ROOT/'examples/deccan-offline-2d-storyboard-v2.model.json')
        assert len(record['requests'])==12 and all(r['provider']=='ollama' and r['model']=='qwen3:8b' for r in record['requests'])
        report['live_model_storyboard']={'editorially_checked_plan':plan,'evidence_sha256':sha(ROOT/'examples/deccan-offline-2d-storyboard-v2.model.json'),
                                        'requests':len(record['requests']),'model':record['model']}
        refresh='--refresh' in sys.argv[1:]
        run('verified-speech-video-refresh' if refresh else 'fresh-local-speech-and-animation',[sys.executable,'-m','historyforge','produce','--root',ROOT,
            '--pack','examples/deccan-offline-2d-reviewed.json','--storyboard','examples/deccan-offline-2d-storyboard-reviewed.json',
            '--voice','hm_psi','--speed','1.10','--name','deccan_offline_2d_v4_review',
            *(['--resume','--refresh-video'] if refresh else [])],timeout=1500)
        run('source-and-wheel-build',[sys.executable,'-m','build','--installer','uv'])
        wheel=ROOT/'dist/historyforge-0.1.0-py3-none-any.whl'
        company=ROOT.parent/'AI-Software-Company/dist/ai_software_company-0.1.0-py3-none-any.whl'
        fresh=ROOT/'.tools'/('offline-2d-installed-'+uuid.uuid4().hex[:8])
        run('clean-environment',[sys.executable,'-m','venv','--without-pip',fresh])
        python=fresh/'Scripts/python.exe'
        run('offline-wheel-install',[shutil.which('uv'),'pip','install','--python',python,'--offline','--no-deps',company,wheel])
        run('installed-pack-validation',[python,'-I','-m','historyforge','validate','--pack',ROOT/'examples/deccan-offline-2d-reviewed.json'])
        run('installed-script-command',[python,'-I','-m','historyforge','script','--pack',ROOT/'examples/deccan-offline-2d-reviewed.json','--output',fresh/'script.json'])
        run('installed-storyboard-module',[python,'-I','-c',
            'import sys; from pathlib import Path; import historyforge.storyboard as s; assert Path(s.__file__).is_relative_to(Path(sys.prefix)); print(len(s.ACTION_DESCRIPTIONS),"packaged actions")'])
        report['wheel_sha256']=sha(wheel)
        for name,expected in [('run_deccan_hinglish_animated_v2','2b7e362342d95f5e1415af694e3a1efcb5b4d9552fd1470965f9a85eba49ad8f'),
                              ('run_deccan_modern_hindi_v3','850ef9a8902e98306be8f1e557d33432b1a930dd03a4a3476864a92d1f45bf1a')]:
            assert sha(ROOT/'Output'/name/'documentary.mp4')==expected
        output=ROOT/'Output/run_deccan_offline_2d_v4_review'
        state=load(output/'production.json')
        assert state['status']=='complete' and all(sha(output/name)==value for name,value in state['artifacts'].items())
        assert source_hashes()==report['source_hashes'],'Source changed during verification'
        report.update(status='passed',qa=load(output/'qa.json'),video_sha256=sha(output/'documentary.mp4'),
                      previous_videos_unchanged=True,artifact_hashes_verified=True)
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
